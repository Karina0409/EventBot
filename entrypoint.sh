#!/bin/bash
set -e

# Ждём PostgreSQL
until pg_isready -h $DB_HOST -p $DB_PORT -U $DB_USER; do
  echo "Waiting for PostgreSQL..."
  sleep 2
done

# Запускаем миграции
alembic upgrade head

# Запускаем бота
python -m app.main