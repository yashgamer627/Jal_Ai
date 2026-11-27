#!/bin/sh
set -eu

cd /app/ml-service
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 &
ml_pid=$!

java -jar /app/backend.jar &
java_pid=$!

cleanup() {
  kill "$java_pid" "$ml_pid" 2>/dev/null || true
  wait "$java_pid" "$ml_pid" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

wait "$java_pid"
