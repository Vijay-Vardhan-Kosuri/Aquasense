"""
Apache Airflow DAG for AquaSense Medallion ETL, Anomaly Detection, and Demand Forecasting.
Scheduled every 1 hour for incremental ingestion, quality audits, and ML refresh.
"""

from datetime import datetime, timedelta

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
except ImportError:  # Allows importing/testing outside an Airflow runtime
    DAG = None
    PythonOperator = None


def task_run_medallion_etl(**context):
    import os
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[3]
    sys.path.insert(0, str(root / "backend"))
    sys.path.insert(0, str(root))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    django.setup()
    from data_engineering.etl.medallion_pipeline import run_medallion_etl

    exec_rec = run_medallion_etl(run_mode="scheduled_incremental")
    return {"pipeline_execution_id": exec_rec.id, "silver_rows": exec_rec.silver_rows}


def task_run_leakage_detection(**context):
    from data_science.anomaly_detection.isolation_forest_detector import run_isolation_forest_scan
    return run_isolation_forest_scan()


def task_run_demand_forecasting(**context):
    from data_science.forecasting.demand_forecaster import generate_demand_forecasts
    return generate_demand_forecasts()


default_args = {
    "owner": "aquasense-data-engineering",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

if DAG is not None:
    with DAG(
        dag_id="aquasense_medallion_etl",
        default_args=default_args,
        description="Incremental Bronze -> Silver -> Gold ETL + IsolationForest + Demand Forecasting",
        schedule_interval="@hourly",
        start_date=datetime(2026, 1, 1),
        catchup=False,
        tags=["aquasense", "etl", "ml", "water-intelligence"],
    ) as dag:
        etl_op = PythonOperator(task_id="run_medallion_etl", python_callable=task_run_medallion_etl)
        anomaly_op = PythonOperator(task_id="run_isolation_forest_scan", python_callable=task_run_leakage_detection)
        forecast_op = PythonOperator(task_id="generate_demand_forecasts", python_callable=task_run_demand_forecasting)

        etl_op >> anomaly_op >> forecast_op
