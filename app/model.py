import mlflow
import mlflow.sklearn

from mlflow import MlflowClient

from app.config import (
    MODEL_NAME,
    MODEL_ALIAS,
    MLFLOW_TRACKING_URI,
    MLFLOW_REGISTRY_URI
)


class ModelService:

    def __init__(self):
        mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
        mlflow.set_registry_uri(MLFLOW_REGISTRY_URI)

        self.client = MlflowClient()

        version = self.client.get_model_version_by_alias(
            MODEL_NAME,
            MODEL_ALIAS
        )

        self.model_name = MODEL_NAME
        self.model_alias = MODEL_ALIAS
        self.model_version = str(version.version)
        self.run_id = version.run_id

        self.model = mlflow.sklearn.load_model(
            f'models:/{MODEL_NAME}/{self.model_version}'
        )

    def predict(self, text):
        prediction = self.model.predict([text])[0]
        return str(prediction)

    def get_version(self):
        return {
            'model_name': self.model_name,
            'model_alias': self.model_alias,
            'model_version': self.model_version,
            'run_id': self.run_id
        }
