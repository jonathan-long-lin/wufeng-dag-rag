# 📊 Data Pipeline (Dagster)

This directory contains the Dagster-based data processing pipeline for the Wufeng Lin Family semantic search system.

## 🏗️ Architecture

- **Assets**: Text processing and vector embedding generation
- **Jobs**: ETL workflows for multilingual content
- **Schedules**: Automated pipeline execution

## 🚀 Quick Start

```bash
# Start the pipeline
./start.sh

# Or manually:
source ../.venv/bin/activate
dagster dev --port 3000
```

## 📂 Structure

- `dagster_project/` - Main pipeline code
  - `assets/` - Data assets (text processing, embeddings)
  - `jobs/` - Job definitions
  - `schedules/` - Scheduling configurations
- `dagster_home/` - Dagster instance storage
- `dagster.yaml` - Dagster configuration

## 🌐 Access

- **Web UI**: http://localhost:3000
- Monitor pipeline runs and asset lineage
- View execution logs and dependencies
