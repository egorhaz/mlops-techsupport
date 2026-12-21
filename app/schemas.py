from pydantic import BaseModel, Field, field_validator

from app.config import MAX_TEXT_LENGTH


class PredictRequest(BaseModel):
    text: str = Field(
        min_length=1,
        max_length=MAX_TEXT_LENGTH,
        strict=True
    )

    @field_validator('text')
    @classmethod
    def validate_text(cls, value):
        value = value.strip()

        if not value:
            raise ValueError('Text must not be empty')

        return value


class PredictResponse(BaseModel):
    request_id: str
    prediction: str
    model_version: str


class HealthResponse(BaseModel):
    status: str


class VersionResponse(BaseModel):
    app_version: str
    model_name: str
    model_version: str
    model_alias: str
    run_id: str
