import json
import logging
import time
from uuid import uuid4
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException

from app.config import APP_VERSION
from app.model import ModelService
from app.schemas import (
    PredictRequest,
    PredictResponse,
    HealthResponse,
    VersionResponse
)


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('support-ticket-api')


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model_service = ModelService()
    yield


app = FastAPI(
    title='Support Ticket Classification API',
    version=APP_VERSION,
    lifespan=lifespan
)


@app.get('/health', response_model=HealthResponse)
def health():
    return {'status': 'ok'}


@app.get('/version', response_model=VersionResponse)
def version(request: Request):
    service = request.app.state.model_service

    return {
        'app_version': APP_VERSION,
        **service.get_version()
    }


@app.post('/predict', response_model=PredictResponse)
def predict(payload: PredictRequest, request: Request):
    request_id = str(uuid4())
    service = request.app.state.model_service
    started = time.perf_counter()

    try:
        prediction = service.predict(payload.text)

    except Exception:
        logger.exception(json.dumps({
            'event': 'prediction_error',
            'request_id': request_id,
            'model_version': service.model_version,
            'latency_ms': round(
                (time.perf_counter() - started) * 1000, 2
            )
        }))

        raise HTTPException(
            status_code=500,
            detail={
                'message': 'Prediction failed',
                'request_id': request_id
            }
        )

    latency_ms = round(
        (time.perf_counter() - started) * 1000, 2
    )

    logger.info(json.dumps({
        'event': 'prediction',
        'request_id': request_id,
        'model_version': service.model_version,
        'prediction': prediction,
        'latency_ms': latency_ms,
        'status': 'success'
    }))

    return {
        'request_id': request_id,
        'prediction': prediction,
        'model_version': service.model_version
    }


from app.monitoring import metrics


@app.middleware('http')
async def collect_metrics(request: Request, call_next):
    started = time.perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response

    finally:
        if request.url.path != '/metrics':
            latency_ms = (
                time.perf_counter() - started
            ) * 1000

            metrics.record(latency_ms, status_code)


@app.get('/metrics')
def get_metrics():
    return metrics.snapshot()
