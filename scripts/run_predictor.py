#!/usr/bin/env python
"""Poll closed candles and persist unique predictions."""
import time, pandas as pd
from pathlib import Path
from eth_pipeline.config import get_settings
from eth_pipeline.db.connection import connect
from eth_pipeline.features.build_features import build_features
from eth_pipeline.ml.predict import load_artifact,predict_probabilities
def main():
 s=get_settings(); artifacts=sorted(s.model_dir.glob("eth-direction-*.joblib"))
 if not artifacts: raise SystemExit("No model artifact; run train_model.py")
 model,meta=load_artifact(artifacts[-1])
 while True:
  with connect(s) as c:
   df=pd.read_sql("SELECT * FROM market_candles_1m WHERE symbol=%s ORDER BY open_time DESC LIMIT 120",c,params=(s.symbol,)).sort_values("open_time"); row=build_features(df).iloc[[-1]]; probs=predict_probabilities(model,row[meta["features"]]); ref=row.iloc[0]
   c.execute("INSERT INTO predictions(symbol,reference_candle_time,reference_price,horizon_minutes,predicted_class,probability_up,probability_neutral,probability_down,model_version,target_time) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s+make_interval(mins=>%s)) ON CONFLICT DO NOTHING",(s.symbol,ref.open_time,ref.close_price,meta["horizon"],max(probs,key=probs.get),probs.get("UP",0),probs.get("NEUTRAL",0),probs.get("DOWN",0),meta["model_version"],ref.open_time,meta["horizon"])); c.commit()
  time.sleep(30)
if __name__=="__main__": main()
