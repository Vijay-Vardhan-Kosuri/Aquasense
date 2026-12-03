from data_engineering.airflow.dag_config import AIRFLOW_DAG_CONFIG
import data_engineering.airflow.dags.aquasense_medallion_dag as dag_mod

def test_airflow_dag_config():
    assert AIRFLOW_DAG_CONFIG["dag_id"] == "aquasense_medallion_etl"
    assert callable(dag_mod.task_run_medallion_etl)
