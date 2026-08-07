import numpy as np, pandas as pd
def classify_return(value,threshold=.10):
    if pd.isna(value): return None
    return "UP" if value>=threshold else "DOWN" if value<=-threshold else "NEUTRAL"
def build_labels(df,horizon=15,threshold=.10):
    out=df.copy(); out["future_return_pct"]=(out.close_price.shift(-horizon)/out.close_price-1)*100; out["target"]=out.future_return_pct.map(lambda x: classify_return(x,threshold)); return out

