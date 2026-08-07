import pandas as pd
def validate_frame(df,interval_minutes=1):
    t=pd.to_datetime(df.open_time,utc=True).sort_values(); gaps=t.diff().dropna(); invalid=((df.high_price<df[["open_price","close_price","low_price"]].max(axis=1))|(df.low_price>df[["open_price","close_price","high_price"]].min(axis=1))|(df.volume<0)).sum()
    return {"row_count":len(df),"first_candle":t.min(),"last_candle":t.max(),"duplicates":int(t.duplicated().sum()),"missing_intervals":int(((gaps.dt.total_seconds()/60)-interval_minutes).clip(lower=0).sum()),"null_values":int(df.isna().sum().sum()),"negative_volumes":int((df.volume<0).sum()),"invalid_ohlc":int(invalid),"largest_gap":gaps.max() if len(gaps) else pd.Timedelta(0)}

