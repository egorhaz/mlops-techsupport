import json
import sys
from pathlib import Path

import pandas as pd
import joblib

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier


def prepare(model_name):
    train = pd.read_csv('data/train.csv')

    if train.empty or train[['text', 'label']].isna().any().any():
        raise ValueError('Invalid training data')

    X = train['text']
    y = train['label']

    if model_name == 'degraded':
        model = DummyClassifier(strategy='most_frequent')
    else:
        config = json.loads(
            Path(f'configs/{model_name}.json').read_text()
        )

        if model_name == 'baseline':
            classifier = MultinomialNB(
                alpha=config['alpha']
            )
        elif model_name == 'candidate':
            classifier = LogisticRegression(
                C=config['C'],
                max_iter=config['max_iter'],
                random_state=config['seed']
            )
        else:
            raise ValueError('Unknown model')

        model = Pipeline([
            ('tfidf', TfidfVectorizer(
                analyzer=config.get('analyzer', 'word'),
                ngram_range=tuple(config['ngram_range'])
            )),
            ('classifier', classifier)
        ])

    model.fit(X, y)

    Path('models').mkdir(exist_ok=True)
    joblib.dump(model, f'models/{model_name}.joblib')

    print(f'Model: {model_name}')
    print(f'Training samples: {len(train)}')
    print(f'Classes: {y.nunique()}')
    print('PREPARE COMPLETED')


if __name__ == '__main__':
    prepare(sys.argv[1])
