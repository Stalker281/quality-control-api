FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /srv

# зависимости — отдельным слоем (кэш Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# код — после зависимостей
COPY src ./src
COPY tests ./tests
COPY scripts ./scripts
COPY pytest.ini .

ENV PYTHONPATH=/srv/src
EXPOSE 8000

CMD ["uvicorn", "qc_api.main:app", "--host", "0.0.0.0", "--port", "8000"]