from datetime import timezone
from decimal import Decimal
import numpy as np, pandas as pd
from eth_pipeline.binance.historical import normalize_binance_timestamp,validate_ohlcv,archive_plan
from eth_pipeline.binance.rest import BinanceRESTClient,parse_kline
from eth_pipeline.kafka.schemas import CandleEvent
from eth_pipeline.features.build_features import build_features
from eth_pipeline.ml.labels import classify_return,build_labels
from eth_pipeline.ml.train import chronological_split,train_model
from eth_pipeline.ml.backtest import strategy_return,backtest
from eth_pipeline.ml.resolve import resolution_values
from eth_pipeline.db.repository import Repository

def row(n=1704067200000): return [n,'100','110','90','105','12',n+59999,'1200',20,'6','600','0']
def test_timestamp_magnitudes():
 for value in (1704067200,1704067200000,1735689600000000,1767225600000000000):
  d=normalize_binance_timestamp(value); assert d.year in (2024,2025,2026) and d.tzinfo==timezone.utc
def test_kline_and_ohlc():
 c=parse_kline(row()); assert c['close_price']==Decimal('105') and validate_ohlcv(c)
 bad=c|{'high_price':99}; assert not validate_ohlcv(bad)
def test_ticker_mock():
 class R:
  def raise_for_status(self): pass
  def json(self): return {'symbol':'ETHUSDT','price':'3917.8'}
 class S:
  def mount(self,*a): pass
  def get(self,*a,**k): return R()
 assert BinanceRESTClient(session=S()).get_latest_price('ethusdt')['price']==Decimal('3917.8')
def test_schema_roundtrip():
 e=CandleEvent(schema_version=1,source='binance',symbol='ETHUSDT',interval='1m',open_time=normalize_binance_timestamp(1704067200000),close_time=normalize_binance_timestamp(1704067259999),open=1,high=2,low=.5,close=1.5,volume=2,quote_volume=3,trade_count=4,taker_buy_base_volume=1,taker_buy_quote_volume=2,produced_at=normalize_binance_timestamp(1704067260000)); assert CandleEvent.from_bytes(e.to_bytes())==e
def frame(n=180):
 t=pd.date_range('2024-01-01',periods=n,freq='min',tz='UTC'); close=100+np.arange(n)*.02+np.sin(np.arange(n)/4)
 return pd.DataFrame({'open_time':t,'close_time':t+pd.Timedelta(seconds=59),'open_price':close-.1,'high_price':close+.5,'low_price':close-.5,'close_price':close,'volume':10+np.arange(n)%5,'quote_volume':1000,'trade_count':100+np.arange(n),'taker_buy_base_volume':5,'taker_buy_quote_volume':500,'symbol':'ETHUSDT','source':'test'})
def test_features_and_no_leakage():
 f=frame(); a=build_features(f); f.loc[150:,'close_price']*=10; b=build_features(f); pd.testing.assert_series_equal(a.loc[:149,'sma_20'],b.loc[:149,'sma_20'])
 assert {'return_60m','rsi_14','macd','atr_14','hour_sin','taker_buy_ratio'}<=set(a)
def test_label_boundaries_and_tail():
 assert classify_return(.1)=='UP' and classify_return(-.1)=='DOWN' and classify_return(0)=='NEUTRAL'; x=build_labels(frame(20),15,.1); assert x.target.tail(15).isna().all()
def test_split_training_probability():
 x=build_labels(build_features(frame(300)),15,.01); features=['return_1m','sma_5','rsi_14']; m,metrics,s=train_model(x,features); assert list(map(len,s))==[199,43,43]; assert np.isclose(m.predict_proba(x[features].tail(1)).sum(),1); assert 'balanced_accuracy' in metrics
def test_backtest_and_resolution():
 assert strategy_return('UP',1,10,5)==.85 and strategy_return('DOWN',-1,10,5)==.85
 p=pd.DataFrame({'predicted_class':['UP','DOWN','NEUTRAL'],'raw_return_pct':[1,-1,5]}); r=backtest(p); assert r['trade_count']==2 and r['draw_no_position_count']==1
 v=resolution_values('UP',100,101); assert v['actual_class']=='UP' and v['is_correct']
def test_database_mapping():
 e={'symbol':'ETHUSDT','open_time':1,'close_time':2,'open':1,'high':2,'low':.5,'close':1.5,'volume':3,'quote_volume':4,'trade_count':5,'taker_buy_base_volume':1,'taker_buy_quote_volume':2,'source':'binance'}; assert Repository.event_to_candle(e)['close_price']==1.5
def test_archive_plan_prefers_months():
 from datetime import date
 p=archive_plan('https://x','ETHUSDT','1m',date(2024,1,1),date(2024,2,2)); assert len(p)==2 and '/monthly/' in p[0].url
