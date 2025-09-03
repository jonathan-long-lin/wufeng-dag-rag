#!/bin/bash
# Start Dagster Pipeline
echo "🚀 Starting Dagster Pipeline..."
cd "$(dirname "$0")"
uv run dagster dev --port 3000
