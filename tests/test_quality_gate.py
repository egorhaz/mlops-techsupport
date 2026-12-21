import pytest

from pipeline.validate import validate


@pytest.mark.parametrize(
    'score, threshold, expected',
    [
        (0.9314, 0.8, True),
        (0.0667, 0.8, False),
        (0.8, 0.8, True),
        (0.7999, 0.8, False),
        (1.0, 0.8, True),
        (1.01, 0.8, False),
        (-0.1, 0.8, False),
        (float('nan'), 0.8, False)
    ]
)
def test_quality_gate(score, threshold, expected):
    assert validate(score, threshold) == expected
