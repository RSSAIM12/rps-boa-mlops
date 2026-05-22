FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir --upgrade pip setuptools wheel
RUN pip install --no-cache-dir --default-timeout=100 --retries=5 \
    mlflow==2.16.2 \
    psycopg2-binary==2.9.9 \
    boto3==1.35.19 \
    sqlalchemy==2.0.35

EXPOSE 5000
