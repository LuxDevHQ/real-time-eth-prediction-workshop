#!/usr/bin/env python
from eth_pipeline.config import get_settings
from eth_pipeline.db.connection import connect
from eth_pipeline.db.repository import Repository
from eth_pipeline.kafka.consumer import MarketConsumer
def main():
 s=get_settings()
 with connect(s) as c: MarketConsumer(s,Repository(c)).run()
if __name__=="__main__": main()
