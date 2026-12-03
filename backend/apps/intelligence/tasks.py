from celery import shared_task

from data_engineering.etl.medallion_pipeline import run_medallion_etl
from data_science.anomaly_detection.isolation_forest_detector import run_isolation_forest_scan
from data_science.forecasting.demand_forecaster import generate_demand_forecasts


@shared_task
def async_run_etl_pipeline(run_mode: str = "incremental"):
    exec_obj = run_medallion_etl(run_mode=run_mode)
    return {"execution_id": exec_obj.id, "status": exec_obj.status}


@shared_task
def async_run_anomaly_detection():
    return run_isolation_forest_scan()


@shared_task
def async_generate_forecasts():
    return generate_demand_forecasts()
