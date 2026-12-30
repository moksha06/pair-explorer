"""Pair statistics: correlation, hedge ratio, cointegration, spread and half-life."""
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import coint

def pair_stats(a: pd.Series, b: pd.Series) -> dict:
    df = pd.concat([a, b], axis=1).dropna()
    la, lb = np.log(df.iloc[:, 0]), np.log(df.iloc[:, 1])
    ra, rb = la.diff().dropna(), lb.diff().dropna()
    beta = np.polyfit(lb, la, 1)[0]                      # hedge ratio on log prices
    spread = la - beta * lb
    z = (spread - spread.mean()) / spread.std()
    # half-life of mean reversion from an AR(1) on the spread
    ds, lag = spread.diff().dropna(), spread.shift(1).dropna().loc[spread.diff().dropna().index]
    k = np.polyfit(lag, ds, 1)[0]
    half = float(-np.log(2) / k) if k < 0 else float("inf")
    p = float(coint(la, lb)[1])
    roll = ra.rolling(90).corr(rb).dropna()
    return {"days": len(df), "corr": float(ra.corr(rb)), "beta": float(beta), "coint_p": p,
            "half_life": half, "z_now": float(z.iloc[-1]),
            "corr_min": float(roll.min()), "corr_max": float(roll.max())}

def find_pairs(px: pd.DataFrame, min_corr=0.5, max_p=0.05):
    rows = []
    cols = list(px.columns)
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            s = pair_stats(px[a], px[b])
            rows.append({"a": a, "b": b, **s})
    allp = pd.DataFrame(rows)
    good = allp[(allp["corr"] >= min_corr) & (allp["coint_p"] <= max_p) & (allp["half_life"] < 120)]
    return allp, good.sort_values("coint_p")
