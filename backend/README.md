# 🚀 API Backend (FastAPI)

This directory contains the FastAPI-based backend for the Wufeng Lin Family semantic search system.

## 🏗️ Architecture

- **FastAPI** - Modern, fast web framework
- **ChromaDB Integration** - Vector database queries
- **Multilingual Search** - Chinese, English, Japanese support

## 🚀 Quick Start

```bash
# Start the backend
./start.sh

# Or manually:
source ../.venv/bin/activate
python web_interface.py
```

## 📚 API Endpoints

- `GET /` - Welcome message
- `POST /search` - Semantic search
- `GET /health` - Health check
- `GET /collections` - Database statistics

## 🌐 Access

- **API Base**: http://localhost:8080
- **Docs**: http://localhost:8080/docs
- **ReDoc**: http://localhost:8080/redoc

## 📋 Request Examples

```bash
# Search across all languages
curl -X POST "http://localhost:8080/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "霧峰林家歷史", "language": "all", "limit": 5}'

# Search in specific language
curl -X POST "http://localhost:8080/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "political influence", "language": "english", "limit": 5}'
```
