#!/usr/bin/env python
import argparse
from datetime import date,datetime,timezone,timedelta
from eth_pipeline.config import get_settings
from eth_pipeline.binance.historical import ArchiveDownloader,archive_plan,parse_archive
from eth_pipeline.db.connection import connect
from eth_pipeline.db.repository import Repository
def main():
    s=get_settings(); p=argparse.ArgumentParser(); p.add_argument("--symbol",default=s.historical_symbol); p.add_argument("--interval",default=s.historical_interval); p.add_argument("--start",type=date.fromisoformat); p.add_argument("--end",type=date.fromisoformat,default=datetime.now(timezone.utc).date()); p.add_argument("--years",type=int,default=s.historical_years); p.add_argument("--batch-size",type=int,default=100000); p.add_argument("--verify-checksum",action="store_true"); p.add_argument("--resume",action="store_true"); p.add_argument("--dry-run",action="store_true"); p.add_argument("--prefer-daily",action="store_true"); a=p.parse_args(); start=a.start or a.end-timedelta(days=365*a.years); plan=archive_plan(s.binance_archive_base_url,a.symbol,a.interval,start,a.end,a.prefer_daily)
    if a.dry_run:
        print("\n".join(x.url for x in plan)); return
    dl=ArchiveDownloader()
    with connect(s) as conn:
        repo=Repository(conn)
        for item in plan:
            try: repo.bulk_upsert(parse_archive(dl.download(item.url,a.verify_checksum),a.symbol)); print(f"loaded {item.period}")
            except Exception as exc:
                if a.resume: print(f"skipped {item.period}: {type(exc).__name__}")
                else: raise
if __name__=="__main__": main()
