#!/usr/bin/env python
import asyncio
from eth_pipeline.config import get_settings
from eth_pipeline.binance.websocket import BinanceKlineStream
from eth_pipeline.kafka.producer import MarketProducer
async def run():
 s=get_settings(); producer=MarketProducer(s); stream=BinanceKlineStream(s.binance_ws_base_url,s.symbol,s.candle_interval)
 try: await stream.run(lambda e: asyncio.to_thread(producer.publish,e))
 finally: producer.close()
if __name__=="__main__": asyncio.run(run())
