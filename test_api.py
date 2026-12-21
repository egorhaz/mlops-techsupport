import pytest

from unittest.mock import patch
from uuid import UUID
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope='module')
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get('/health')

    assert response.status_code == 200
    assert response.json()['status'] == 'ok'


def test_version(client):
    response = client.get('/version')

    assert response.status_code == 200

    data = response.json()

    assert data['model_name'] == 'support-ticket-classifier'
    assert data['model_version']
    assert data['run_id']
    assert data['app_version']


def test_predict(client):
    response = client.post(
        '/predict',
        json={'text': 'Не могу войти в личный кабинет'}
    )

    assert response.status_code == 200

    data = response.json()

    assert data['prediction'] == 'account'
    assert data['model_version']
    assert UUID(data['request_id'])


@pytest.mark.parametrize(
    'value',
    ['', '   ', None, 123, 'а' * 2001]
)
def test_invalid_input(client, value):
    with patch.object(
        app.state.model_service,
        'predict'
    ) as mocked_predict:

        response = client.post(
            '/predict',
            json={'text': value}
        )

        assert response.status_code == 422
        mocked_predict.assert_not_called()
