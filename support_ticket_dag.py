import os
from datetime import datetime

from airflow import DAG
from airflow.models.param import Param
from airflow.providers.standard.operators.bash import BashOperator


PROJECT_DIR = os.environ.get(
    'PROJECT_DIR',
    '/content/support-ticket-mlops'
)


with DAG(
    dag_id='support_ticket_mlops',
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    params={
        'model_name': Param(
            'candidate',
            type='string',
            enum=['baseline', 'candidate', 'degraded']
        )
    },
    tags=['mlops', 'classification']
) as dag:

    prepare = BashOperator(
        task_id='prepare',
        bash_command='python -m pipeline.prepare "$MODEL_NAME"',
        cwd=PROJECT_DIR,
        env={'MODEL_NAME': '{{ params.model_name }}'},
        append_env=True
    )

    evaluate = BashOperator(
        task_id='evaluate',
        bash_command='python -m pipeline.evaluate "$MODEL_NAME"',
        cwd=PROJECT_DIR,
        env={'MODEL_NAME': '{{ params.model_name }}'},
        append_env=True
    )

    validate = BashOperator(
        task_id='validate',
        bash_command='python -m pipeline.validate "$MODEL_NAME"',
        cwd=PROJECT_DIR,
        env={'MODEL_NAME': '{{ params.model_name }}'},
        append_env=True
    )

    publish = BashOperator(
        task_id='publish',
        bash_command='python -m pipeline.publish "$MODEL_NAME"',
        cwd=PROJECT_DIR,
        env={'MODEL_NAME': '{{ params.model_name }}'},
        append_env=True
    )

    prepare >> evaluate >> validate >> publish
