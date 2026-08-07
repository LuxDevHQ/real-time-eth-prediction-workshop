from datetime import datetime, timezone
from decimal import Decimal
from requests import Session
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from .historical import normalize_binance_timestamp

class BinanceError(RuntimeError): pass
class BinanceRESTClient:
    def __init__(self, base_url="https://data-api.binance.vision", timeout=15, session=None):
        self.base_url=base_url.rstrip("/"); self.timeout=timeout; self.session=session or Session()
        retry=Retry(total=4, backoff_factor=.5, status_forcelist=(429,500,502,503,504), allowed_methods=("GET",))
        self.session.mount("https://", HTTPAdapter(max_retries=retry))
    def _get(self,path,params=None):
        try:
            r=self.session.get(self.base_url+path,params=params,timeout=self.timeout); r.raise_for_status(); return r.json()
        except Exception as exc: raise BinanceError(f"Binance public request failed for {path}") from exc
    def ping(self): self._get("/api/v3/ping"); return True
    def get_server_time(self): return normalize_binance_timestamp(int(self._get("/api/v3/time")["serverTime"]))
    def get_latest_price(self,symbol):
        x=self._get("/api/v3/ticker/price",{"symbol":symbol.upper()}); return {"symbol":x["symbol"],"price":Decimal(x["price"])}
    def get_24h_ticker(self,symbol): return self._get("/api/v3/ticker/24hr",{"symbol":symbol.upper()})
    def get_klines(self,symbol,interval,start_time=None,end_time=None,limit=None):
        p={"symbol":symbol.upper(),"interval":interval}
        if start_time is not None: p["startTime"]=int(start_time)
        if end_time is not None: p["endTime"]=int(end_time)
        if limit is not None: p["limit"]=min(int(limit),1000)
        return [parse_kline(x,symbol) for x in self._get("/api/v3/klines",p)]
def parse_kline(row,symbol="ETHUSDT"):
    return {"symbol":symbol.upper(),"open_time":normalize_binance_timestamp(int(row[0])),"open_price":Decimal(row[1]),"high_price":Decimal(row[2]),"low_price":Decimal(row[3]),"close_price":Decimal(row[4]),"volume":Decimal(row[5]),"close_time":normalize_binance_timestamp(int(row[6])),"quote_volume":Decimal(row[7]),"trade_count":int(row[8]),"taker_buy_base_volume":Decimal(row[9]),"taker_buy_quote_volume":Decimal(row[10]),"source":"binance_rest"}

