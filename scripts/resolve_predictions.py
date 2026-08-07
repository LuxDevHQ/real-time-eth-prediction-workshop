#!/usr/bin/env python
from datetime import datetime,timezone
from eth_pipeline.config import get_settings
from eth_pipeline.db.connection import connect
from eth_pipeline.ml.resolve import resolution_values
def main():
 s=get_settings()
 with connect(s) as c:
  rows=c.execute("SELECT p.id,p.predicted_class,p.reference_price,c.close_price FROM predictions p JOIN LATERAL(SELECT close_price FROM market_candles_1m WHERE symbol=p.symbol AND open_time>=p.target_time ORDER BY open_time LIMIT 1)c ON true WHERE p.resolved_at IS NULL AND p.target_time<=now()").fetchall()
  for id,pred,ref,actual in rows:
   v=resolution_values(pred,float(ref),float(actual),s.neutral_threshold_pct,s.backtest_fee_bps,s.backtest_slippage_bps); c.execute("UPDATE predictions SET actual_price=%s,actual_class=%s,is_correct=%s,raw_return_pct=%s,strategy_return_pct=%s,resolved_at=now() WHERE id=%s AND resolved_at IS NULL",(v["actual_price"],v["actual_class"],v["is_correct"],v["raw_return_pct"],v["strategy_return_pct"],id))
  c.commit(); print(f"Resolved {len(rows)} predictions")
if __name__=="__main__": main()
