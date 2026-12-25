#!/bin/sh
set -e

if [ -z "$DJANGO_SECRET_KEY" ] && [ ! -s "$DJANGO_SECRET_KEY_FILE" ]; then
    umask 077
    python -c "import secrets; print(secrets.token_urlsafe(64))" > "$DJANGO_SECRET_KEY_FILE"
fi

python manage.py migrate_roles_to_groups
python manage.py makemigrations accounts categories --noinput
python manage.py migrate --noinput
python manage.py createcachetable
python manage.py collectstatic --noinput --verbosity 0
python manage.py seed_initial_data

exec "$@"
