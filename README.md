# AquaSense – Smart Water Supply & Leakage Intelligence Platform

AquaSense is a full-stack municipal water supply, consumption analytics, medallion ETL data engineering, leakage anomaly detection, and demand forecasting platform.

## Architecture Overview

- **Frontend (`/frontend`)**: React 18, Vite, Tailwind CSS (WHOlives-inspired forest green & warm cream theme), Recharts, Lucide React, Leaflet + OpenStreetMap, Axios.
- **Backend (`/backend`)**: Python, Django, Django REST Framework, SimpleJWT, Celery + Redis, PyMySQL (MySQL 8.0 primary, SQLite fallback for isolated local testing).
- **Data Engineering (`/data_engineering`)**: Medallion ETL (`BronzeMeterReading` → `SilverMeterReading` → `GoldConsumptionAggregate`), Apache Airflow DAG (`aquasense_medallion_dag.py`), CSV/Excel/REST/Simulated IoT ingestion, Kafka & MQTT gateway adapter contracts.
- **Data Science (`/data_science`)**: Scikit-learn `IsolationForest` leakage anomaly detection and `GradientBoostingRegressor` multi-horizon demand forecasting (next-day, next-week, next-month).

## Quick Start

### 1. Environment Setup
Copy `.env.example` to `.env` and configure `DB_ENGINE=mysql` (after running `scripts/mysql_setup.sql`) or `DB_ENGINE=sqlite` for local evaluation.

### 2. Backend Setup
```bash
pip install -r requirements.txt
cd backend
python manage.py migrate
python manage.py bootstrap_aquasense --with-demo-data
python manage.py runserver
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 4. Run Automated Tests
```bash
pytest tests/ -v
```

### 5. GitHub Collaboration & Contribution Plan
- Permanent branch: `main`
- Task manifest: `scripts/pr_tasks.json` (105 tasks across 3 developers)
- Validation: `python scripts/validate_pr_tasks.py`
- Contribution report: `python scripts/contribution_report.py`
- Documentation: [team-contribution-plan.md](docs/team-contribution-plan.md) & [DEVELOPER_PRS_AND_COMMITS_TABLES.md](docs/DEVELOPER_PRS_AND_COMMITS_TABLES.md)
