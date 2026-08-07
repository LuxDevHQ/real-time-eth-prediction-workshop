import numpy as np, pandas as pd
FEATURE_COLUMNS=[]
def build_features(frame: pd.DataFrame) -> pd.DataFrame:
    df=frame.sort_values("open_time").copy(); c=df["close_price"].astype(float); h=df["high_price"].astype(float); l=df["low_price"].astype(float); v=df["volume"].astype(float)
    for n in (1,3,5,15,30,60): df[f"return_{n}m"]=c.pct_change(n)
    for n in (5,10,20,50): df[f"sma_{n}"]=c.rolling(n).mean()
    for n in (5,12,26): df[f"ema_{n}"]=c.ewm(span=n,adjust=False).mean()
    delta=c.diff(); gain=delta.clip(lower=0).rolling(14).mean(); loss=(-delta.clip(upper=0)).rolling(14).mean(); df["rsi_14"]=100-(100/(1+gain/loss))
    df["macd"]=df.ema_12-df.ema_26; df["macd_signal"]=df.macd.ewm(span=9,adjust=False).mean()
    for n in (5,15,30): df[f"rolling_std_{n}"]=c.pct_change().rolling(n).std()
    prev=c.shift(); tr=pd.concat([h-l,(h-prev).abs(),(l-prev).abs()],axis=1).max(axis=1); df["atr_14"]=tr.rolling(14).mean()
    df["high_low_range_pct"]=(h-l)/c*100; mid=c.rolling(20).mean(); sd=c.rolling(20).std(); df["bollinger_width"]=(4*sd)/mid
    df["volume_change_1m"]=v.pct_change(); df["volume_sma_5"]=v.rolling(5).mean(); df["volume_sma_20"]=v.rolling(20).mean(); df["volume_zscore_20"]=(v-df.volume_sma_20)/v.rolling(20).std()
    df["trade_count_change"]=df["trade_count"].astype(float).pct_change(); df["taker_buy_ratio"]=df["taker_buy_base_volume"].astype(float)/v.replace(0,np.nan)
    t=pd.to_datetime(df.open_time,utc=True); df["hour_utc"]=t.dt.hour; df["day_of_week"]=t.dt.dayofweek; df["minute"]=t.dt.minute
    df["hour_sin"]=np.sin(2*np.pi*df.hour_utc/24); df["hour_cos"]=np.cos(2*np.pi*df.hour_utc/24); df["dow_sin"]=np.sin(2*np.pi*df.day_of_week/7); df["dow_cos"]=np.cos(2*np.pi*df.day_of_week/7)
    global FEATURE_COLUMNS
    FEATURE_COLUMNS=[x for x in df.columns if x not in frame.columns]
    return df

