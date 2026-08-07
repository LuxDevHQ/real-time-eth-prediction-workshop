import io
class Repository:
    COLUMNS=("symbol","open_time","close_time","open_price","high_price","low_price","close_price","volume","quote_volume","trade_count","taker_buy_base_volume","taker_buy_quote_volume","source")
    def __init__(self,conn): self.conn=conn
    @staticmethod
    def event_to_candle(e):
        return {"symbol":e["symbol"],"open_time":e["open_time"],"close_time":e["close_time"],"open_price":e.get("open_price",e.get("open")),"high_price":e.get("high_price",e.get("high")),"low_price":e.get("low_price",e.get("low")),"close_price":e.get("close_price",e.get("close")),"volume":e["volume"],"quote_volume":e["quote_volume"],"trade_count":e["trade_count"],"taker_buy_base_volume":e["taker_buy_base_volume"],"taker_buy_quote_volume":e["taker_buy_quote_volume"],"source":e["source"]}
    def upsert_candle(self,event):
        c=self.event_to_candle(event); cols=self.COLUMNS
        sql=f"INSERT INTO market_candles_1m ({','.join(cols)}) VALUES ({','.join(['%s']*len(cols))}) ON CONFLICT(symbol,open_time) DO UPDATE SET close_price=EXCLUDED.close_price, high_price=EXCLUDED.high_price, low_price=EXCLUDED.low_price, volume=EXCLUDED.volume, source=EXCLUDED.source"
        with self.conn.cursor() as cur: cur.execute(sql,[c[x] for x in cols])
        self.conn.commit()
    def bulk_upsert(self,candles):
        with self.conn.cursor() as cur:
            cur.execute("CREATE TEMP TABLE candle_stage (LIKE market_candles_1m INCLUDING DEFAULTS) ON COMMIT DROP")
            with cur.copy(f"COPY candle_stage ({','.join(self.COLUMNS)}) FROM STDIN") as cp:
                for event in candles:
                    c=self.event_to_candle(event); cp.write_row([c[x] for x in self.COLUMNS])
            cur.execute(f"INSERT INTO market_candles_1m ({','.join(self.COLUMNS)}) SELECT {','.join(self.COLUMNS)} FROM candle_stage ON CONFLICT(symbol,open_time) DO UPDATE SET close_price=EXCLUDED.close_price, volume=EXCLUDED.volume, source=EXCLUDED.source")
        self.conn.commit()
