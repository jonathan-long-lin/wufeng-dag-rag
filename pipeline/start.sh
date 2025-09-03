#!/bin/bash
# Start Dagster Pipeline
echo "🚀 Starting Dagster Pipeline..."
cd "$(dirname "$0")"
source ../.venv/bin/activate
dagster dev --port 3000
