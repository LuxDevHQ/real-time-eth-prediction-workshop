#!/usr/bin/env python
import json
import pandas as pd
from eth_pipeline.config import get_settings
from eth_pipeline.db.connection import connect
from eth_pipeline.health.checks import validate_frame
def main():
 s=get_settings()
 with connect(s) as c: df=pd.read_sql("SELECT * FROM market_candles_1m WHERE symbol=%s ORDER BY open_time",c,params=(s.symbol,))
 print(json.dumps(validate_frame(df),default=str,indent=2))
if __name__=="__main__": main()
