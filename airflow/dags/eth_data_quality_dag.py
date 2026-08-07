from datetime import datetime
try:
 from airflow import DAG
 from airflow.operators.bash import BashOperator
 with DAG('eth_data_quality_dag',start_date=datetime(2024,1,1),schedule='@hourly',catchup=False) as dag:
  tasks=[BashOperator(task_id=n,bash_command='python scripts/validate_history.py') for n in ['check_database','check_latest_candle_freshness','check_missing_intervals','check_duplicates','check_nulls','check_ohlc_rules','record_quality_result']]
  for a,b in zip(tasks,tasks[1:]): a >> b
except ImportError: dag=None
