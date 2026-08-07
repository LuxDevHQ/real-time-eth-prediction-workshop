#!/usr/bin/env python
import pandas as pd
from eth_pipeline.config import get_settings
from eth_pipeline.db.connection import connect
from eth_pipeline.features.build_features import build_features
from eth_pipeline.ml.labels import build_labels
from eth_pipeline.ml.train import train_model,save_artifact
def main():
 s=get_settings()
 with connect(s) as c: raw=pd.read_sql("SELECT * FROM market_candles_1m WHERE symbol=%s ORDER BY open_time",c,params=(s.symbol,))
 data=build_labels(build_features(raw),s.prediction_horizon_minutes,s.neutral_threshold_pct); features=[x for x in data if x not in raw and x not in ("future_return_pct","target")]; model,metrics,splits=train_model(data,features,s.model_type); path,meta=save_artifact(model,features,metrics,s,splits[0].open_time.min(),splits[0].open_time.max()); print(path); print(metrics)
if __name__=="__main__": main()
