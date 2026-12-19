#!/usr/bin/env sh
set -e
cd "$(dirname "$0")"
printf 'FoodPulse AI: acesse http://127.0.0.1:5000 no navegador. Para sair, Ctrl+C.\n'
python3 server.py
