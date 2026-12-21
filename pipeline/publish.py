import json
import sys
import hashlib
from pathlib import Path

import pandas as pd
import joblib
import mlflow
import mlflow.sklearn

from mlflow import MlflowClient
from mlflow.models import infer_signature
from pipeline.validate import validate


def publish(model_name):
    root = Path.cwd()

    config = json.loads(
        Path('configs/quality.json').read_text()
    )

    metrics = pd.read_csv('artifacts/metrics.csv')
    row = metrics.loc[metrics['model'] == model_name].iloc[0]

    score = float(row['f1_macro'])

    if not validate(score, config['threshold']):
        print('PUBLISH BLOCKED')
        sys.exit(1)

    model_path = Path(f'models/{model_name}.joblib')

    model_hash = hashlib.sha256(
        model_path.read_bytes()
    ).hexdigest()

    mlflow.set_tracking_uri(f"sqlite:///{root / 'mlflow.db'}")
    mlflow.set_registry_uri(f"sqlite:///{root / 'mlflow.db'}")
    mlflow.set_experiment('support-ticket-classification')

    client = MlflowClient()
    registry_name = 'support-ticket-classifier'

    versions = client.search_model_versions(
        f"name='{registry_name}'"
    )

    for version in versions:
        if version.tags.get('model_hash') == model_hash:
            print(f'Already published: version {version.version}')
            print('PUBLISH COMPLETED')
            return

    model = joblib.load(model_path)
    train = pd.read_csv('data/train.csv')
    example = train['text'].head(3).tolist()

    signature = infer_signature(
        example,
        model.predict(example)
    )

    with mlflow.start_run(run_name=f'pipeline-{model_name}') as run:
        mlflow.log_param('model', model_name)
        mlflow.log_param('threshold', config['threshold'])

        for metric in [
            'accuracy',
            'precision_macro',
            'recall_macro',
            'f1_macro'
        ]:
            mlflow.log_metric(metric, float(row[metric]))

        mlflow.set_tag('quality_gate', 'PASSED')
        mlflow.set_tag('model_hash', model_hash)

        mlflow.log_artifact('configs/quality.json')
        mlflow.log_artifact(f'configs/{model_name}.json')
        mlflow.log_artifact('requirements.txt')
        mlflow.log_artifact(
            f'artifacts/{model_name}_predictions.csv'
        )

        model_info = mlflow.sklearn.log_model(
            sk_model=model,
            name=model_name,
            signature=signature,
            input_example=example
        )

        registered = mlflow.register_model(
            model_info.model_uri,
            registry_name
        )

        client.set_model_version_tag(
            registry_name,
            registered.version,
            'model_hash',
            model_hash
        )

        if model_name == 'candidate':
            client.set_registered_model_alias(
                registry_name,
                'challenger',
                registered.version
            )

        print(f'Run ID: {run.info.run_id}')
        print(f'Model version: {registered.version}')
        print('PUBLISH COMPLETED')


if __name__ == '__main__':
    publish(sys.argv[1])
