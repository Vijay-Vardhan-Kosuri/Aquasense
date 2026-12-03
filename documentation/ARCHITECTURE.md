# AquaSense System Architecture

## 1. Layered Platform Architecture
- **Presentation Tier (`frontend/`)**: React 18 SPA styled with Tailwind CSS using an environmental stewardship palette (deep forest green `#1B4332`, fresh water green `#2D6A4F`, warm cream `#FAF8F2`, soft beige `#F1EDE2`). Uses Recharts for analytics/forecast charts and Leaflet + OpenStreetMap for geospatial distribution maps.
- **Application & API Tier (`backend/`)**: Django + Django REST Framework exposing versioned `/api/v1/` endpoints protected by SimpleJWT and hierarchical RBAC across 8 roles.
- **Asynchronous Task Tier (`backend/config/celery.py`)**: Celery + Redis handling scheduled ingestion, ETL transformations, ML anomaly scans, and email alerts.
- **Data Engineering Tier (`data_engineering/`)**: Medallion Lakehouse pattern inside relational storage (`BronzeMeterReading` → `SilverMeterReading` → `GoldConsumptionAggregate`) orchestrated by Apache Airflow (`aquasense_medallion_dag.py`) with Kafka/MQTT streaming gateway contracts.
- **Data Science Tier (`data_science/`)**: Scikit-learn `IsolationForest` leakage anomaly detection and `GradientBoostingRegressor` time-series demand forecasting.
