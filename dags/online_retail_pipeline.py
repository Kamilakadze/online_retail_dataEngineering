from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator


with DAG(
    dag_id="online_retail_pipeline",
    description="Online Retail ETL pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["online-retail", "etl", "data-engineering"],
) as dag:

    inspect_data = BashOperator(
        task_id="inspect_data",
        bash_command="python /opt/airflow/scripts/inspect_data.py",
    )

    data_quality = BashOperator(
        task_id="data_quality",
        bash_command="python /opt/airflow/scripts/data_quality.py",
    )

    silver_transform = BashOperator(
        task_id="silver_transform",
        bash_command="python /opt/airflow/scripts/silver_transform.py",
    )

    validate_silver = BashOperator(
        task_id="validate_silver",
        bash_command="python /opt/airflow/scripts/validate_silver.py",
    )

    gold_transform = BashOperator(
        task_id="gold_transform",
        bash_command="python /opt/airflow/scripts/gold_transform.py",
    )

    validate_gold = BashOperator(
        task_id="validate_gold",
        bash_command="python /opt/airflow/scripts/validate_gold.py",
    )

    load_to_postgres = BashOperator(
        task_id="load_to_postgres",
        bash_command="python /opt/airflow/scripts/load_to_postgres.py",
    )

    (
        inspect_data
        >> data_quality
        >> silver_transform
        >> validate_silver
        >> gold_transform
        >> validate_gold
        >> load_to_postgres
    )