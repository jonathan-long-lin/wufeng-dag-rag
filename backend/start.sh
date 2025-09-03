#!/bin/bash
# Start FastAPI Backend
echo "🚀 Starting FastAPI Backend..."
cd "$(dirname "$0")"
source ../.venv/bin/activate
python web_interface.py
