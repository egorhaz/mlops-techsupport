import sys
from pathlib import Path

import pandas as pd
import joblib

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)


def evaluate(model_name):
    model = joblib.load(f'models/{model_name}.joblib')

    eval_df = pd.read_json(
        'eval/eval_v1.jsonl',
        lines=True
    )

    valid = eval_df[
        eval_df['category'] != 'invalid'
    ].copy()

    y_true = valid['expected']
    y_pred = model.predict(valid['text'])

    metrics = {
        'model': model_name,
        'accuracy': accuracy_score(y_true, y_pred),
        'precision_macro': precision_score(
            y_true, y_pred, average='macro', zero_division=0
        ),
        'recall_macro': recall_score(
            y_true, y_pred, average='macro', zero_division=0
        ),
        'f1_macro': f1_score(
            y_true, y_pred, average='macro', zero_division=0
        )
    }

    Path('artifacts').mkdir(exist_ok=True)
    metrics_path = Path('artifacts/metrics.csv')

    if metrics_path.exists():
        previous = pd.read_csv(metrics_path)
        previous = previous[previous['model'] != model_name]

        results = pd.concat(
            [previous, pd.DataFrame([metrics])],
            ignore_index=True
        )
    else:
        results = pd.DataFrame([metrics])

    results.to_csv(metrics_path, index=False)

    valid['prediction'] = y_pred
    valid['correct'] = y_true == y_pred

    valid.to_csv(
        f'artifacts/{model_name}_predictions.csv',
        index=False
    )

    print(f'Model: {model_name}')

    for key, value in metrics.items():
        if key != 'model':
            print(f'{key}: {value:.4f}')

    print('EVALUATE COMPLETED')


if __name__ == '__main__':
    evaluate(sys.argv[1])
