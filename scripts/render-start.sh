#!/usr/bin/env bash
set -o errexit

if [ -n "${SQLITE_PATH:-}" ]; then
  mkdir -p "$(dirname "$SQLITE_PATH")"
fi

python manage.py migrate --noinput
python manage.py seed_products
exec gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-10000}"
