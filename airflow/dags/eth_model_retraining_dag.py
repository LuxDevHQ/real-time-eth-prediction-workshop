from datetime import datetime
try:
 from airflow import DAG
 from airflow.operators.bash import BashOperator
 with DAG('eth_model_retraining_dag',start_date=datetime(2024,1,1),schedule='@daily',catchup=False) as dag:
  names=['verify_minimum_history','build_training_dataset','train_candidate','evaluate_candidate','compare_to_current','register_candidate','activate_if_acceptable']; tasks=[BashOperator(task_id=n,bash_command='python scripts/train_model.py' if n=='train_candidate' else 'echo '+n) for n in names]
  for a,b in zip(tasks,tasks[1:]): a >> b
except ImportError: dag=None
