import json
import sys
from pathlib import Path

import pandas as pd


def validate(score, threshold):
    return threshold <= score <= 1.0


def main():
    config = json.loads(
        Path('configs/quality.json').read_text()
    )

    metrics = pd.read_csv('artifacts/metrics.csv')
    model_name = sys.argv[1]

    score = float(
        metrics.loc[
            metrics['model'] == model_name,
            'f1_macro'
        ].iloc[0]
    )

    threshold = config['threshold']

    passed = validate(score, threshold)
    metrics.loc[
        metrics['model'] == model_name, 'quality_gate'
    ] = 'PASSED' if passed else 'BLOCKED'
    metrics.to_csv('artifacts/metrics.csv', index=False)

    print(f'Model: {model_name}')
    print(f'F1-macro: {score:.4f}')
    print(f'Threshold: {threshold}')
    print('PASSED' if passed else 'BLOCKED')

    sys.exit(0 if passed else 1)


if __name__ == '__main__':
    main()
