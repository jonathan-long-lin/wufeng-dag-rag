# 🏛️ Wufeng Lin Family (霧峰林家) Semantic Search System

A comprehensive multilingual RAG (Retrieval-Augmented Generation) system for exploring the historical content about the Wufeng Lin Family across Chinese, English, and Japanese sources.

## 🏗️ Project Structure

```
dagster-chroma-bigquery/
├── pipeline/          # 📊 Data Pipeline (Dagster)
│   ├── dagster_project/   # Pipeline assets and jobs
│   ├── dagster_home/      # Instance storage
│   ├── start.sh           # Quick start script
│   └── README.md          # Pipeline documentation
├── backend/           # 🚀 API Backend (FastAPI)
│   ├── web_interface.py   # FastAPI application
│   ├── start.sh           # Quick start script
│   └── README.md          # Backend documentation
├── frontend/          # ⚡ Web Frontend (Next.js)
│   ├── app/               # Next.js app router
│   ├── start.sh           # Quick start script
│   └── README.md          # Frontend documentation
├── data/              # 📚 Source Data
│   ├── wufeng_lin_family.txt    # Chinese text
│   ├── wufeng_lin_family_en.txt # English text
│   └── wufeng_lin_family_ja.txt # Japanese text
├── scripts/           # 🛠️ Utility Scripts
│   ├── inspect_chroma.py        # Database inspection
│   ├── semantic_search_demo.py  # CLI search demo
│   └── test_*.py               # Testing scripts
└── shared/            # 🔧 Shared Configurations
    ├── docker-compose.yml      # Container orchestration
    ├── Dockerfile              # Container definition
    └── .env.example           # Environment template
```

## 🚀 Quick Start

### 1. Start All Services

```bash
# Start Pipeline (Dagster)
cd pipeline && ./start.sh &

# Start Backend (FastAPI)
cd backend && ./start.sh &

# Start Frontend (Next.js)
cd frontend && ./start.sh &
```

### 2. Access Points

- **📊 Pipeline UI**: http://localhost:3000 (Dagster)
- **🚀 API Backend**: http://localhost:8080 (FastAPI)
- **⚡ Web Frontend**: http://localhost:3002 (Next.js)

## 🌟 Features

- **🌍 Multilingual Search**: Chinese (中文), English, Japanese (日本語)
- **🔍 Semantic Search**: Context-aware search using vector embeddings
- **📊 Pipeline Monitoring**: Real-time asset and job monitoring
- **🚀 RESTful API**: Clean API for integration
- **⚡ Modern UI**: Responsive React interface

## 🛠️ Development

Each component can be developed independently:

- **Pipeline**: Modify assets in `pipeline/dagster_project/`
- **Backend**: Update API in `backend/web_interface.py`
- **Frontend**: Develop UI in `frontend/app/`

## 📋 System Requirements

- Python 3.10+
- Node.js 18+
- uv or pip for Python packages
- npm for Node.js packages

## 🔄 Data Flow

1. **Pipeline** processes historical texts into vector embeddings
2. **ChromaDB** stores multilingual vector collections
3. **Backend** serves search API with similarity scoring
4. **Frontend** provides user-friendly search interface
│   ├── jobs
│   │   ├── __init__.py
│   │   └── etl_job.py
│   └── schedules
│       ├── __init__.py
│       └── daily_schedule.py
├── setup.py
├── pyproject.toml
├── requirements.txt
├── dagster.yaml
└── README.md
```

## Setup Instructions

1. Clone the repository:
   ```
   git clone <repository-url>
   cd dagster-chroma-bigquery
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Configure your BigQuery and ChromaDB credentials in the appropriate resource files located in `dagster_project/resources/`.

4. Run the Dagster UI to monitor your jobs:
   ```
   dagster dev
   ```

## Usage

- The ETL job can be found in `dagster_project/jobs/etl_job.py`. You can run the job manually or set it to run on a schedule defined in `dagster_project/schedules/daily_schedule.py`.

- The assets for fetching data from BigQuery and inserting data into ChromaDB are defined in `dagster_project/assets/bigquery_assets.py` and `dagster_project/assets/chroma_assets.py`, respectively.

## Contributing

Feel free to submit issues or pull requests for improvements or bug fixes. 

## License

This project is licensed under the MIT License.


┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Raw Data      │───▶│    BigQuery      │───▶│    Dagster      │
│   Sources       │    │  Landing Zone    │    │ Orchestration   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Next.js       │◀───│   Analytics      │◀───│    BigQuery     │
│   Dashboard     │    │   API Gateway    │    │ Processed Data  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Reports &     │    │   AI Analytics   │    │   Data Marts &  │
│   Alerts        │    │   Engine         │    │  Feature Store  │
└─────────────────┘    └──────────────────┘    └─────────────────┘

