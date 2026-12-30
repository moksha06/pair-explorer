"""Fetch 5 years of prices, test all 300 pairs, build output/pairs.html."""
import json, sys
sys.path.insert(0, ".")
import numpy as np
from pairs.universe import UNIVERSE
from pairs.fetch import prices
from pairs.stats import find_pairs

names = {t: n for sec in UNIVERSE.values() for t, n in sec.items()}
sector = {t: s for s, sec in UNIVERSE.items() for t in sec}
px = prices(list(names))
px = px.dropna(axis=0, how="any")            # common history (PLTR listed Sep 2020)
allp, good = find_pairs(px)
# Honest check: discover on the first 3 years, test on the last 2
cut = px.index[int(len(px) * 0.6)]
_, disc = find_pairs(px.loc[:cut], min_corr=0.4)
from pairs.stats import pair_stats
oos = []
for r in disc.head(10).itertuples():
    t = pair_stats(px.loc[cut:, r.a], px.loc[cut:, r.b])
    oos.append({"a": r.a, "b": r.b, "p_in": round(r.coint_p, 4), "p_out": round(t["coint_p"], 4), "held": t["coint_p"] < 0.05})
rets = np.log(px).diff().dropna()
corr = rets.corr()

def rnd(x, n=4):
    return None if x is None or (isinstance(x, float) and not np.isfinite(x)) else round(float(x), n)

data = {"start": str(px.index[0].date()), "end": str(px.index[-1].date()),
        "tickers": [{"t": t, "name": names[t], "sector": sector[t]} for t in px.columns],
        "sectors": list(UNIVERSE),
        "dates": [d.strftime("%Y-%m-%d") for d in px.index],
        "px": {t: [round(float(v), 4) for v in px[t]] for t in px.columns},
        "corr": [[round(float(v), 3) for v in row] for row in corr.values],
        "pairs": {f"{r.a}|{r.b}": {k: rnd(getattr(r, k)) for k in ("corr", "beta", "coint_p", "half_life", "z_now", "corr_min", "corr_max")} for r in allp.itertuples()},
        "cut": str(cut.date()), "oos": oos, "found": [{"a": r.a, "b": r.b, "p": rnd(r.coint_p), "corr": rnd(r[4], 3), "hl": rnd(r.half_life, 1), "z": rnd(r.z_now, 2)} for r in allp[allp["corr"] >= 0.4].sort_values("coint_p").head(10).itertuples()]}
json.dump(data, open("output/pairs.json", "w"))
open("output/pairs.html", "w").write(open("web/template.html").read().replace("__DATA__", json.dumps(data)))
print(f"{len(px)} days {data['start']}..{data['end']}; {len(allp)} pairs tested; {len(good)} pass")
print(oos)
print(good.head(12)[["a","b","corr","coint_p","half_life","z_now"]].round(3).to_string(index=False))
for a,b in [("KO","PEP"),("JPM","BAC"),("JPM","GLD"),("NVDA","AVGO"),("COST","WMT"),("ED","DUK")]:
    k = f"{a}|{b}" if f"{a}|{b}" in data["pairs"] else f"{b}|{a}"
    print(a,b,data["pairs"][k])
