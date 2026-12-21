import pytest

from unittest.mock import patch
from subprocess import CompletedProcess

from pipeline.run import run_pipeline


def test_successful_pipeline():
    with patch('pipeline.run.subprocess.run') as mocked_run:
        mocked_run.return_value = CompletedProcess([], 0)

        run_pipeline('candidate')

        stages = [
            call.args[0][2]
            for call in mocked_run.call_args_list
        ]

        assert stages == [
            'pipeline.prepare',
            'pipeline.evaluate',
            'pipeline.validate',
            'pipeline.publish'
        ]


def test_blocked_pipeline():
    with patch('pipeline.run.subprocess.run') as mocked_run:
        mocked_run.side_effect = [
            CompletedProcess([], 0),
            CompletedProcess([], 0),
            CompletedProcess([], 1)
        ]

        with pytest.raises(SystemExit) as error:
            run_pipeline('degraded')

        assert error.value.code == 1

        stages = [
            call.args[0][2]
            for call in mocked_run.call_args_list
        ]

        assert stages == [
            'pipeline.prepare',
            'pipeline.evaluate',
            'pipeline.validate'
        ]

        assert 'pipeline.publish' not in stages
