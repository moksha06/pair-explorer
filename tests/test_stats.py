import numpy as np, pandas as pd
from pairs.stats import pair_stats

def test_cointegrated_pair_is_found():
    rng = np.random.default_rng(0)
    x = np.cumsum(rng.normal(0, .01, 1500)) + 4
    y = 0.8 * x + rng.normal(0, .02, 1500)          # stationary spread
    s = pair_stats(pd.Series(np.exp(y)), pd.Series(np.exp(x)))
    assert s["coint_p"] < 0.01 and abs(s["beta"] - .8) < .05 and s["half_life"] < 10

def test_independent_walks_are_not():
    rng = np.random.default_rng(1)
    ps = [pd.Series(np.exp(np.cumsum(rng.normal(0, .01, 1500)) + 4)) for _ in range(2)]
    s = pair_stats(*ps)
    assert s["coint_p"] > 0.05 and abs(s["corr"]) < .1
