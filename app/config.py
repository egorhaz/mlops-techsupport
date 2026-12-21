import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MODEL_NAME = os.getenv(
    'MODEL_NAME',
    'support-ticket-classifier'
)

MODEL_ALIAS = os.getenv(
    'MODEL_ALIAS',
    'champion'
)

MLFLOW_TRACKING_URI = os.getenv(
    'MLFLOW_TRACKING_URI',
    f"sqlite:///{ROOT / 'mlflow.db'}"
)

MLFLOW_REGISTRY_URI = os.getenv(
    'MLFLOW_REGISTRY_URI',
    MLFLOW_TRACKING_URI
)

MAX_TEXT_LENGTH = int(
    os.getenv('MAX_TEXT_LENGTH', '2000')
)

APP_VERSION = os.getenv(
    'APP_VERSION',
    '1.0.0'
)
