from datetime import datetime
try:
 from airflow import DAG
 from airflow.operators.bash import BashOperator
 with DAG('eth_prediction_resolution_dag',start_date=datetime(2024,1,1),schedule='*/5 * * * *',catchup=False) as dag:
  a=BashOperator(task_id='find_due_predictions',bash_command='echo find'); b=BashOperator(task_id='resolve_predictions',bash_command='python scripts/resolve_predictions.py'); c=BashOperator(task_id='update_metrics',bash_command='echo update'); a>>b>>c
except ImportError: dag=None
