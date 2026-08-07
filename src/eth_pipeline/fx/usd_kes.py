import requests
def fetch_rate(url,quote="KES",timeout=15):
    r=requests.get(url,timeout=timeout); r.raise_for_status(); value=float(r.json()["rates"][quote]);
    if value<=0: raise ValueError("FX rate must be positive")
    return value
