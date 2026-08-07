import json
from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, Field, field_serializer
class CandleEvent(BaseModel):
    model_config=ConfigDict(extra="forbid")
    schema_version: int = Field(1, ge=1, le=1)
    event_type: str = "market.candle.closed"
    source: str; symbol: str; interval: str
    open_time: datetime; close_time: datetime
    open: float; high: float; low: float; close: float; volume: float
    quote_volume: float; trade_count: int; taker_buy_base_volume: float; taker_buy_quote_volume: float
    produced_at: datetime
    @field_serializer("open_time","close_time","produced_at")
    def utc(self,v): return v.astimezone(timezone.utc).isoformat().replace("+00:00","Z")
    def to_bytes(self): return self.model_dump_json().encode()
    @classmethod
    def from_bytes(cls,b): return cls.model_validate_json(b)

