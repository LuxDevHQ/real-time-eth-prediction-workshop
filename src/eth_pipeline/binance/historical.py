"""Archive planning, verification, parsing and validation."""
import csv, hashlib, io, zipfile
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import requests

def normalize_binance_timestamp(value: int) -> datetime:
    """Infer seconds/ms/us/ns by magnitude and return aware UTC."""
    n=abs(int(value))
    divisor = 1 if n < 100_000_000_000 else 1_000 if n < 100_000_000_000_000 else 1_000_000 if n < 100_000_000_000_000_000 else 1_000_000_000
    return datetime.fromtimestamp(value/divisor, tz=timezone.utc)

def validate_ohlcv(c):
    o,h,l,cl,v=(Decimal(str(c[k])) for k in ("open_price","high_price","low_price","close_price","volume"))
    return h>=max(o,cl,l) and l<=min(o,cl,h) and v>=0

@dataclass(frozen=True)
class ArchiveFile:
    period: str; url: str

def archive_plan(base_url,symbol,interval,start: date,end: date,prefer_daily=False):
    files=[]; today=datetime.now(timezone.utc).date(); cursor=start
    while cursor<=end:
        completed = date(cursor.year + (cursor.month==12), cursor.month%12+1, 1) <= today
        if completed and not prefer_daily:
            period=f"{cursor:%Y-%m}"; name=f"{symbol}-{interval}-{period}.zip"
            files.append(ArchiveFile(period,f"{base_url}/data/spot/monthly/klines/{symbol}/{interval}/{name}"))
            cursor=date(cursor.year+(cursor.month==12),cursor.month%12+1,1)
        else:
            period=f"{cursor:%Y-%m-%d}"; name=f"{symbol}-{interval}-{period}.zip"
            files.append(ArchiveFile(period,f"{base_url}/data/spot/daily/klines/{symbol}/{interval}/{name}")); cursor+=timedelta(days=1)
    return files

class ArchiveDownloader:
    def __init__(self, cache=Path("data/cache"), timeout=60): self.cache=Path(cache); self.timeout=timeout; self.cache.mkdir(parents=True,exist_ok=True)
    def download(self,url,verify=False):
        path=self.cache/url.rsplit("/",1)[-1]
        if not path.exists():
            with requests.get(url,timeout=self.timeout,stream=True) as r:
                r.raise_for_status()
                with path.open("wb") as f:
                    for chunk in r.iter_content(1024*1024): f.write(chunk)
        if verify:
            expected=requests.get(url+".CHECKSUM",timeout=self.timeout).text.split()[0]
            actual=hashlib.sha256(path.read_bytes()).hexdigest()
            if actual.lower()!=expected.lower(): path.unlink(missing_ok=True); raise ValueError("Archive checksum mismatch")
        return path

def parse_archive(path,symbol):
    from .rest import parse_kline
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            with z.open(name) as raw:
                for row in csv.reader(io.TextIOWrapper(raw)):
                    if row and row[0].isdigit():
                        candle=parse_kline(row,symbol)
                        if not validate_ohlcv(candle): raise ValueError(f"Invalid OHLCV at {candle['open_time']}")
                        candle["source"]="binance_archive"; yield candle
