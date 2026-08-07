#!/usr/bin/env python
from eth_pipeline.config import get_settings
from eth_pipeline.db.connection import connect
from eth_pipeline.fx.usd_kes import fetch_rate
def main():
 s=get_settings(); rate=fetch_rate(s.fx_api_url,s.fx_quote)
 with connect(s) as c: c.execute("INSERT INTO fx_rates(base,quote,rate,source,observed_at) VALUES(%s,%s,%s,'open.er-api.com',now())",(s.fx_base,s.fx_quote,rate)); c.commit()
 print("Stored fresh FX rate")
if __name__=="__main__": main()
