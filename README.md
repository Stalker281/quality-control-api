# Quality Control API

API анализа изображений с линии контроля качества: детекция дефектов (царапины, пятна) и правила классификации.

## Стек
- Python 3.12, FastAPI, OpenCV, SQLAlchemy, SQLite
- Docker / Docker Compose
- 1С:Предприятие 8.3 (обмен по HTTP/JSON)

## Запуск

### Через Docker (рекомендуется)
```bash
docker compose up -d

## Проверка работоспособности

После запуска сервис доступен по адресу http://localhost:8000.

Проверка:
```bash
curl http://localhost:8000/health