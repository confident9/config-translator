#!/usr/bin/env bash
set -euo pipefail

MODE="${1:-test}"

if [ "${MODE}" = "test" ]; then
    python3 -m unittest discover -s tests -v
elif [ "${MODE}" = "demo" ]; then
    echo "=== Пример 1: Облачный кластер ==="
    python3 main.py < examples/cloud_service.txt
    echo "=== Пример 2: Сеть IoT-датчиков ==="
    python3 main.py < examples/sensor_network.txt
    echo "=== Пример 3: Финансовый бюджет ==="
    python3 main.py < examples/finance_budget.txt
else
    echo "Использование: ./run.sh [test|demo]" >&2
    exit 1
fi
