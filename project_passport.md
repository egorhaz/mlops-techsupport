# Паспорт проекта

## 1. Общие сведения

Название: Support Ticket MLOps.

Версия проекта: 1.0.0.

Вариант В — классическая ML-модель.

Задача: классификация русскоязычных обращений
в службу поддержки.

Пользователь: сотрудник службы поддержки.

Репозиторий: будет указан после публикации.

Git commit/tag: будет указан после публикации.

## 2. Данные и воспроизводимость

- Python: 3.13.18
- Обучающая выборка: 100 синтетических примеров.
- Версия обучающих данных: train.csv.
- Версия eval: v1.
- Eval: 15 корректных и 5 некорректных примеров.
- Random seed: 42
- Train SHA256: aa13e631cda99c5c2ab3915bb8fcb89fa501f57fa3c2ba01e3e427a7ca4b1546
- Eval SHA256: 6d445fe5b5c3504ed4ecabae4b31a07ed32621f64a0df0e1bee730d63ad47fe9

Зависимости зафиксированы в requirements.txt.
Конфигурации моделей находятся в configs/.

## 3. Качество моделей

Основная метрика: F1-macro.
Порог: 0.8

Model: Baseline; F1-macro =  0.9314, Quality Gate:  PASSED 
Model: Initial candidate; F1-macro =  0.9314; Quality Gate: PASSED 
Model: Improved candidate; F1-macro =  1.0000; Quality Gate: PASSED 
Model: Degraded; F1-macro =  0.0667; Quality Gate = BLOCKED 

Прирост F1-macro: 6.86 процентного пункта.

Baseline: словесный TF-IDF и MultinomialNB.

Улучшенный кандидат: символьный TF-IDF
с n-граммами (3, 5) и Logistic Regression.

## 4. Анализ ошибок

1. Подскажите адрес вашего офиса.
   Ожидалось other, получено account.
   Возможная причина: неоднозначность слова адрес.
   Улучшенная модель исправила ошибку.

2. Пришло уведомление о неизвестном входе.
   Ожидалось security, получено account.
   Возможная причина: ассоциация входа с учетной записью.
   Ошибка обнаружена при кросс-валидации baseline.

## 5. MLflow

Experiment: support-ticket-classification.

Experiment ID: 1

Registered model: support-ticket-classifier

### Champion

- Registry version: 1
- Run ID: 723357ffa04749738a806de9c78d7cce
- F1-macro: 0.9314

### Challenger

- Registry version: 5
- Run ID: 01e8a2f3f33c450998d651d2bf2e2892
- F1-macro: 1.0000

Артефакты экспериментов находятся в artifacts/.
Подробные метаданные: artifacts/release.json.

## 6. Pipeline и Airflow

Этапы: Prepare -> Evaluate -> Validate -> Publish.

DAG: support_ticket_mlops.

Успешный запуск пайплайна: подтвержден.
Блокировка деградировавшей модели: подтверждена.
Повторный запуск: подтвержден.

Дублирование идентичной модели предотвращается
посредством проверки контрольной суммы артефакта.

Фактическое выполнение Airflow: ожидает проверки CI.

## 7. API, Docker и CI

Эндпоинты:

- GET /health
- GET /version
- POST /predict
- GET /metrics

Docker image: support-ticket-api.

Автоматические тесты: 18 из 18 пройдены в Colab.

CI: .github/workflows/ci.yml.

Docker smoke-test и GitHub Actions:
ожидают фактической проверки.

## 8. Мониторинг

Обработано 12 запросов:
10 успешных и 2 некорректных.

- Mean latency: 3.10 ms.
- P95 latency: 4.86 ms.
- Error rate: 16.67%.
- Server error rate: 0%.

Пороги мониторинга:

- P95 latency: 100 ms.
- Error rate: 20%.
- Server error rate: 5%.

Обнаружение имитированной деградации проверено.

## 9. Rollback

Откат выполняется посредством переключения
alias champion в MLflow Model Registry.

Перед переключением проверяется сохраненная
метрика качества целевой версии.

После переключения необходимо перезапустить API.

Подтвержден сценарий 1 -> 3 -> 1.

## 10. Ресурсы и безопасность

Вычисления выполняются на CPU.
Платные API и GPU не требуются.
Прямые расходы в эксперименте отсутствовали.

Максимальная длина входа: 2000 символов.
Размер окна мониторинга: 1000 запросов.

Данные синтетические.
Исходные тексты обращений не записываются
в структурированные логи.

Некорректные запросы отклоняются с HTTP 422.

## 11. Ограничения

Небольшой объем синтетических данных.
Повторное использование оценочной выборки.
Отсутствие полноценного нагрузочного тестирования.

Результат F1-macro = 1.0 не гарантирует
аналогичное качество на реальных данных.

Для дальнейшего развития необходимы независимая
тестовая выборка и обратная связь сотрудников поддержки.

**Результаты интеграционного тестирования**

- Дата проверки: 21.12.2026.
- CI: GitHub Actions, MLOps CI, запуск №24 — успешно.
- Автоматические тесты: 18 из 18 успешно.
- Docker-образ: support-ticket-api:latest.
- Docker smoke-test: успешно.
- Airflow DAG: support_ticket_mlops.
- Задание Airflow в CI: успешно.
- Подтверждающие скриншоты и журналы выполнения находятся в директории artifacts/.
- Репозиторий: https://github.com/egorhaz/mlops-techsupport
- CI: https://github.com/egorhaz/mlops-techsupport/actions
