import numpy as np, pandas as pd
def strategy_return(predicted,raw_return_pct,fee_bps=10,slippage_bps=5):
    if predicted=="NEUTRAL": return 0.0
    gross=raw_return_pct if predicted=="UP" else -raw_return_pct
    return gross-(fee_bps+slippage_bps)/100
def backtest(predictions,fee_bps=10,slippage_bps=5):
    r=np.array([strategy_return(p,a,fee_bps,slippage_bps) for p,a in zip(predictions.predicted_class,predictions.raw_return_pct)])
    equity=np.cumprod(1+r/100); peak=np.maximum.accumulate(equity); trades=predictions.predicted_class.ne("NEUTRAL").to_numpy()
    return {"cumulative_strategy_return_pct":float((equity[-1]-1)*100) if len(r) else 0,"win_rate":float((r[trades]>0).mean()) if trades.any() else 0,"loss_rate":float((r[trades]<0).mean()) if trades.any() else 0,"draw_no_position_count":int((~trades).sum()),"maximum_drawdown_pct":float(((equity/peak-1)*100).min()) if len(r) else 0,"average_trade_return_pct":float(r[trades].mean()) if trades.any() else 0,"trade_count":int(trades.sum())}

