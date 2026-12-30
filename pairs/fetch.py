"""Daily adjusted closes from Yahoo's chart API, cached in data/."""
import json, os, subprocess, time
import pandas as pd

def _get(url):
    for i in range(4):
        r = subprocess.run(["curl", "-s", "--http1.1", "-m", "30", "-A", "Mozilla/5.0", url], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.startswith("{"):
            return json.loads(r.stdout)
        time.sleep(2 * (i + 1))
    raise RuntimeError(f"fetch failed: {url}")

def prices(tickers, years=5, cache="data"):
    os.makedirs(cache, exist_ok=True)
    out = {}
    for t in tickers:
        path = f"{cache}/{t}.json"
        if not os.path.exists(path) or time.time() - os.path.getmtime(path) > 86400:
            j = _get(f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?range={years}y&interval=1d&events=div,splits")
            json.dump(j, open(path, "w"))
        r = json.load(open(path))["chart"]["result"][0]
        idx = pd.to_datetime(r["timestamp"], unit="s").normalize()
        out[t] = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], index=idx)
    df = pd.DataFrame(out)
    df = df[~df.index.duplicated()].sort_index()
    # Bitcoin trades weekends; keep stock-market days only
    stock_days = df.drop(columns=[c for c in df if c.endswith("-USD")]).dropna(how="all").index
    return df.loc[stock_days].ffill()
