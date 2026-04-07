FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD sh -c "until pg_isready -h db -p 5432 -U ${DB_USER}; do echo 'Waiting for postgres...'; sleep 2; done && python -m app.main"