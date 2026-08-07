from .labels import classify_return
from .backtest import strategy_return
def resolution_values(predicted,reference_price,actual_price,threshold=.1,fee_bps=10,slippage_bps=5):
    raw=(actual_price/reference_price-1)*100; actual=classify_return(raw,threshold); return {"actual_price":actual_price,"actual_class":actual,"is_correct":predicted==actual,"raw_return_pct":raw,"strategy_return_pct":strategy_return(predicted,raw,fee_bps,slippage_bps)}
