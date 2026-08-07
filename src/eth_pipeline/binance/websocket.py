import asyncio, json, signal
from datetime import datetime, timezone
from .historical import normalize_binance_timestamp
class BinanceKlineStream:
    def __init__(self,base_url,symbol="ETHUSDT",interval="1m"): self.url=f"{base_url.rstrip('/')}/{symbol.lower()}@kline_{interval}"; self.stop=False; self.last=None
    def close(self): self.stop=True
    async def run(self,callback):
        import websockets
        backoff=1
        while not self.stop:
            try:
                async with websockets.connect(self.url,ping_interval=20,ping_timeout=20) as ws:
                    backoff=1
                    async for raw in ws:
                        event=json.loads(raw); k=event.get("k",{})
                        if not k.get("x"): continue
                        key=(k["s"],k["t"])
                        if key==self.last: continue
                        self.last=key; await callback(normalize_ws_event(event))
            except (OSError, websockets.ConnectionClosed): await asyncio.sleep(backoff); backoff=min(backoff*2,60)
def normalize_ws_event(e):
    k=e["k"]
    return {"schema_version":1,"event_type":"market.candle.closed","source":"binance","symbol":k["s"],"interval":k["i"],"open_time":normalize_binance_timestamp(k["t"]),"close_time":normalize_binance_timestamp(k["T"]),"open":float(k["o"]),"high":float(k["h"]),"low":float(k["l"]),"close":float(k["c"]),"volume":float(k["v"]),"quote_volume":float(k["q"]),"trade_count":int(k["n"]),"taker_buy_base_volume":float(k["V"]),"taker_buy_quote_volume":float(k["Q"]),"produced_at":datetime.now(timezone.utc)}
