import sys
import json

import mlflow

from mlflow import MlflowClient
from app.config import (
    MODEL_NAME,
    MLFLOW_TRACKING_URI,
    MLFLOW_REGISTRY_URI,
    ROOT
)
from pipeline.validate import validate


def rollback(target_version):
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    mlflow.set_registry_uri(MLFLOW_REGISTRY_URI)

    client = MlflowClient()

    current = client.get_model_version_by_alias(
        MODEL_NAME, 'champion'
    )

    target = client.get_model_version(
        MODEL_NAME, str(target_version)
    )

    run = client.get_run(target.run_id)

    config = json.loads(
        (ROOT / 'configs/quality.json').read_text()
    )

    score = run.data.metrics.get('f1_macro')

    if score is None or not validate(score, config['threshold']):
        raise ValueError('Target model failed quality gate')

    client.set_registered_model_alias(
        MODEL_NAME,
        'champion',
        target.version
    )

    print(json.dumps({
        'event': 'model_switch',
        'previous_version': str(current.version),
        'target_version': str(target.version),
        'run_id': target.run_id,
        'f1_macro': score,
        'status': 'SUCCESS'
    }, indent=2))


if __name__ == '__main__':
    rollback(sys.argv[1])
