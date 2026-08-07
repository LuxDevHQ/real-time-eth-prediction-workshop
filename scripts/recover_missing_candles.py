#!/usr/bin/env python
"""Recover DB gaps through bounded Binance REST requests."""
from eth_pipeline.config import get_settings
from eth_pipeline.binance.rest import BinanceRESTClient
from eth_pipeline.db.connection import connect
from eth_pipeline.db.repository import Repository
def main():
 s=get_settings(); client=BinanceRESTClient(s.binance_rest_base_url)
 with connect(s) as c:
  gaps=c.execute("SELECT open_time+interval '1 minute' s,lead(open_time) over(order by open_time) e FROM market_candles_1m WHERE symbol=%s",(s.symbol,)).fetchall(); repo=Repository(c)
  for start,end in gaps:
   if end and end-start.total_seconds()>60: repo.bulk_upsert(client.get_klines(s.symbol,"1m",int(start.timestamp()*1000),int(end.timestamp()*1000)-1,1000))
if __name__=="__main__": main()
