from datetime import datetime
try:
 from airflow import DAG
 from airflow.operators.bash import BashOperator
 with DAG('eth_fx_refresh_dag',start_date=datetime(2024,1,1),schedule='@daily',catchup=False) as dag:
  a=BashOperator(task_id='fetch_rate',bash_command='python scripts/fetch_fx_rate.py'); b=BashOperator(task_id='validate_rate',bash_command='echo validate'); c=BashOperator(task_id='store_rate',bash_command='echo stored-by-fetch'); a>>b>>c
except ImportError: dag=None
