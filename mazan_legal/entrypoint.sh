#!/bin/sh
set -e

# Run migrations and collectstatic, then start the default command
python manage.py migrate --noinput
python manage.py collectstatic --noinput || true

exec "$@"
