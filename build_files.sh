#!/usr/bin/env bash
set -euo pipefail

echo "Creating temporary build virtualenv for collectstatic..."
python3 -m venv /tmp/build-venv
/tmp/build-venv/bin/pip install --upgrade pip
/tmp/build-venv/bin/pip install -r requirements.txt

echo "Collecting static files..."
/tmp/build-venv/bin/python manage.py collectstatic --noinput --clear

echo "Static collection complete."
