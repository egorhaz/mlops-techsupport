# Support Ticket MLOps

## 1. Описание проекта

Автоматическая классификация русскоязычных обращений
в службу технической поддержки.

Целевой пользователь — сотрудник службы поддержки.

Категории:
- account — учетная запись;
- payment — платежи;
- technical — технические проблемы;
- security — информационная безопасность;
- other — прочие обращения.

## 2. Архитектура

Data -> Prepare -> Evaluate -> Validate -> Publish
-> MLflow Model Registry -> FastAPI -> Monitoring

Оркестрация: Apache Airflow.
Автоматизация проверок: GitHub Actions.

## 3. Данные

- Обучающая выборка: 100 синтетических обращений.
- Оценочная выборка: 20 примеров.
- 15 корректных и 5 некорректных запросов.
- Random seed: 42.

## 4. Результаты

Model: Baseline: TF-IDF + MultinomialNB; Accuracy = 0.9333; F1-macro = 0.9314; Quality Gate: PASSED 
Model: Initial candidate: Logistic Regression; Accuracy =  0.9333; F1-macro =  0.9314; Quality Gate: PASSED 
Model: Improved candidate: Character TF-IDF + LR; Accuracy =  1.0000; F1-macro =  1.0000; Quality Gate: PASSED 
Model: Degraded: DummyClassifier; Accuracy =  0.2000; F1-marco =  0.0667; Quality Gate: BLOCKED

Основная метрика: F1-macro.
Порог публикации: 0.80.
Прирост качества: 6.86 процентного пункта.

Baseline: TF-IDF + MultinomialNB.
Initial candidate: TF-IDF + Logistic Regression.
Improved candidate: Character TF-IDF + Logistic Regression.
Degraded: DummyClassifier.

### Кросс-валидация


Model: Baseline; Mean F1-macro =  0.6429; Std =  0.0785 
Model: Initial candidate; Mean F1-macro =  0.6313; Std =  0.0758 
Model: Improved candidate; Mean F1-macro =  0.7390; Std =  0.1183 

## 5. Анализ ошибок

### Ошибка 1

Текст: Подскажите адрес вашего офиса.
Ожидаемый класс: other.
Предсказание baseline: account.

Возможная причина: неоднозначность слова "адрес".
Улучшенная модель исправила ошибку.

### Ошибка 2

Текст: Пришло уведомление о неизвестном входе.
Ожидаемый класс: security.
Предсказание baseline: account.

Возможная причина: ассоциация входа с учетной записью.
Ошибка обнаружена при кросс-валидации.

## 6. Установка и запуск

    pip install -r requirements.txt
    python -m pipeline.bootstrap
    python -m pipeline.run candidate

Проверка блокировки деградировавшей модели:

    python -m pipeline.run degraded

Ожидается ненулевой код завершения на этапе Validate.

Запуск API:

    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

## 7. API

- GET /health — состояние сервиса.
- GET /version — версия модели и run ID.
- POST /predict — классификация обращения.
- GET /metrics — показатели мониторинга.

Пример запроса:

    {"text": "Не могу войти в личный кабинет"}

Некорректные запросы возвращают HTTP 422
без обращения к модели.

Swagger UI: http://localhost:8000/docs

## 8. MLflow

Experiment: support-ticket-classification.
Registered model: support-ticket-classifier.

Исходный эксперимент:
- champion: версия 1;
- challenger: версия 5.

При воспроизведении номера версий могут отличаться.
Паспорт эксперимента: artifacts/release.json.

## 9. Мониторинг

- P95 latency: не более 100 мс.
- Error rate: не более 20%.
- Server error rate: не более 5%.
- Минимальная выборка: 10 запросов.
- Размер окна: 1000 запросов.

Состояния: HEALTHY, DEGRADED, INSUFFICIENT_DATA.
Проверка порогов: app/alerts.py.

Метрики хранятся в памяти процесса.
Пороги являются демонстрационными.

## 10. Rollback

    python -m pipeline.rollback 1

Номер версии выбирается по текущему реестру.
После переключения champion требуется перезапуск API.
Проверено переключение версий 1 -> 3 -> 1.

## 11. Тестирование и CI/CD

    python -m pytest tests/ -v

GitHub Actions предусматривает:
- автоматические тесты;
- сборку Docker-образа;
- smoke-тест API;
- запуск Airflow DAG;
- блокировку деградировавшей модели;
- повторный запуск пайплайна.

Фактические результаты CI фиксируются после запуска
workflow на GitHub.

## 12. Ограничения

Данные синтетические, объем выборки небольшой.
Оценочная выборка ранее использовалась для анализа ошибок.
F1-macro = 1.0 не гарантирует аналогичное качество
на реальных пользовательских обращениях.

Необходимы независимая оценочная выборка,
реальные данные и нагрузочное тестирование.

## 13. Результаты интеграционного тестирования

21 декабря 2026 года проведена автоматизированная проверка проекта в GitHub Actions (MLOps CI, запуск №24).

| Компонент | Результат |
|---|---|
| Автоматические тесты pytest | 18/18 успешно |
| Инициализация MLflow Model Registry | Успешно |
| Сборка Docker-образа support-ticket-api | Успешно |
| Запуск Docker-контейнера | Успешно |
| Smoke-test API | Успешно |
| Проверка Airflow DAG | Успешно |
| GitHub Actions CI | Успешно |

### Обнаруженная проблема и её решение

При первоначальном запуске Docker smoke-test возникала ошибка `curl (56): Connection reset by peer`. Предполагаемая причина — обращение к API до завершения инициализации сервиса.

Для устранения проблемы в сценарий CI добавлен повтор HTTP-запросов при ошибках соединения с ограничением времени отдельного запроса. После внесения исправления сценарий CI успешно завершился.

### Подтверждение результатов

![Успешное выполнение CI](artifacts/ci_success.png)

![Результаты автоматических тестов](artifacts/pytest_success.png)

![Docker smoke-test](artifacts/docker_success.png)

![Результаты проверки Airflow](artifacts/airflow_success.png)

Полные журналы выполнения:

- [Логи тестирования и Docker](artifacts/ci_test.log)

Подтверждающие материалы (скриншоты успешности выполнения логов и сами логи) лежат в папке artifacts
- [Логи Airflow](artifacts/ci_airflow.log)

История запусков доступна в разделе [GitHub Actions](https://github.com/egorhaz/mlops-techsupport/actions).

Для повторного запуска необходимо выбрать MLOps CI → Run workflow → main. Проверки выполняются автоматически, без GPU и платных API.

Скриншоты успешных логов можно найти в папке artifacts под именами ci_success-1 и ci_success-2
