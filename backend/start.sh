#!/bin/bash
# Start FastAPI Backend with UV
echo "🚀 Starting FastAPI Backend..."
cd "$(dirname "$0")"
uv run python web_interface.py
