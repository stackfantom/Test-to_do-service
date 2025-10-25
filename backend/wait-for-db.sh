#!/bin/sh
set -e

echo "Waiting for Postgres..."

until python -c "from sqlalchemy import create_engine; import os; from dotenv import load_dotenv; load_dotenv(); engine = create_engine(os.getenv('DATABASE_URL')); engine.connect()"; do
  echo "Postgres is unavailable - sleeping"
  sleep 2
done

echo "Postgres is up!"
exec "$@"
