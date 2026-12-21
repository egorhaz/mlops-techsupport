import sys
import subprocess
from pathlib import Path

import mlflow

from mlflow import MlflowClient


def bootstrap():
    root = Path.cwd()
    uri = f"sqlite:///{root / 'mlflow.db'}"

    mlflow.set_tracking_uri(uri)
    mlflow.set_registry_uri(uri)

    subprocess.run(
        [sys.executable, '-m', 'pipeline.run', 'baseline'],
        check=True
    )

    client = MlflowClient()
    model_name = 'support-ticket-classifier'

    aliases = client.get_registered_model(model_name).aliases

    if 'champion' in aliases:
        print('Champion already exists')
        return

    versions = client.search_model_versions(
        f"name='{model_name}'"
    )

    version = max(versions, key=lambda v: int(v.version))

    client.set_registered_model_alias(
        model_name,
        'champion',
        version.version
    )

    print(f'Champion initialized: version {version.version}')


if __name__ == '__main__':
    bootstrap()
