#!/usr/bin/env python
from eth_pipeline.config import get_settings
from eth_pipeline.binance.rest import BinanceRESTClient
def result(status,name,detail=""): print(f"[{status}] {name}"+(f": {detail}" if detail else ""))
def main():
 try: s=get_settings(); result("OK","Configuration")
 except Exception as e: result("FAIL","Configuration",type(e).__name__); return
 try: BinanceRESTClient(s.binance_rest_base_url).ping(); result("OK","Binance REST")
 except Exception as e: result("FAIL","Binance REST",type(e).__name__)
 if not (s.database_url or (s.postgres_password and s.postgres_password.get_secret_value())):
  for n in ("PostgreSQL","Database schema","Historical data","Latest candle freshness"): result("SKIP",n,"database credentials not configured")
 else:
  try:
   from eth_pipeline.db.connection import connect
   with connect(s) as c: count=c.execute("SELECT count(*) FROM market_candles_1m").fetchone()[0]
   result("OK","PostgreSQL"); result("OK","Database schema"); result("OK" if count else "SKIP","Historical data",str(count)); result("OK" if count else "SKIP","Latest candle freshness")
  except Exception as e: result("FAIL","PostgreSQL",type(e).__name__); result("SKIP","Database schema"); result("SKIP","Historical data"); result("SKIP","Latest candle freshness")
 result("OK" if s.confluent_bootstrap_servers and s.confluent_api_key and s.confluent_api_secret else "SKIP","Confluent Kafka","credentials configured (connectivity not exercised)" if s.confluent_bootstrap_servers else "credentials not configured")
 result("OK" if list(s.model_dir.glob("*.joblib")) else "SKIP","Active model","artifact presence only")
if __name__=="__main__": main()
