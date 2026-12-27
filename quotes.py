"""Free quote feed (Yahoo chart, no key). Bot supplies its own market data per venue docs."""
import json, urllib.request

def last_price(symbol, timeout=15):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1m&range=1d"
    req = urllib.request.Request(url, headers={"user-agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode())
    meta = data["chart"]["result"][0]["meta"]
    price = meta.get("regularMarketPrice")
    if not price:
        raise ValueError(f"no price for {symbol}")
    return float(price)

def momentum(symbol, timeout=15):
    """Intraday return vs previous close; simple trend filter."""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range=10d"
    req = urllib.request.Request(url, headers={"user-agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode())
    closes = [c for c in data["chart"]["result"][0]["indicators"]["quote"][0]["close"] if c]
    if len(closes) < 6:
        return 0.0
    return closes[-1] / closes[-6] - 1.0   # 5-day momentum
