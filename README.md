# Pair explorer 🔗

**Do two stocks really move together?** Pick any two of 25 tickers across five sectors and see their correlation, cointegration, hedge ratio, spread and mean-reversion half-life. The code also tests all 300 pairs on its own, then checks whether what it found actually holds up.

![Pair explorer](output/pairs_preview.png)

> **Why I built this.** Everyone's first pairs trade is Coke vs Pepsi. I wanted to test that classic properly, then see what happens when you mix sectors: food against tech, banks against gold, utilities against Costco.

## What I found (5 years, Dec 2021 to Dec 2026)

**The classic pair broke.** Coke and Pepsi still move together day to day (correlation 0.67), but over five years Coke returned 86% and Pepsi lost 3%. The gap never came back, so they aren't cointegrated (p = 0.56). Correlation and cointegration are different questions.

**Same-industry pairs aren't safe either.**

| Pair | Daily correlation | Cointegration p | Verdict |
|---|---|---|---|
| Coke / Pepsi | 0.67 | 0.56 | drifted apart |
| JPMorgan / Bank of America | 0.80 | 0.47 | drifted apart |
| Nvidia / Broadcom | 0.63 | 0.62 | drifted apart |
| Costco / Walmart | 0.58 | 0.54 | drifted apart |
| Con Ed / Duke | 0.84 | 0.16 | closest of the classics, still not significant |
| JPMorgan / gold | 0.09 | 0.22 | barely related |

**The pairs the code found mostly cross sectors,** like Coke / Con Ed (p = 0.005) and Pepsi / Duke. Defensive stocks that react to interest rates in similar ways turn out to track each other better than direct competitors do.

**But found pairs didn't last.** With 300 tests, about 15 will pass at the 5% level by pure luck. So I ran the honest check: search the first three years, then test the winners on the last two. **0 of 4 held up.** That's the most useful lesson here: a backtested pair is a hypothesis, not an edge.

## How it works

```
pairs/universe.py  25 tickers in 5 sectors (food, tech + media, staples + utilities, healthcare, banks + safe havens)
pairs/fetch.py     5 years of daily adjusted closes (Yahoo Finance), cached
pairs/stats.py     correlation, hedge ratio, Engle-Granger cointegration, spread z-score, half-life
scripts/build.py   tests all 300 pairs, runs the out-of-sample check, builds output/pairs.html
tests/             a synthetic cointegrated pair is caught; two random walks are not
```

- **Hedge ratio:** least squares of log A on log B
- **Spread:** log A − β·log B, shown in standard deviations from its mean
- **Half-life:** from an AR(1) fit on the spread; how many days for half of a gap to close
- **Rolling correlation:** 90 trading days, computed live in the page

## Run it

```bash
pip install pandas statsmodels
python3 -m pytest -q tests
python3 scripts/build.py      # -> output/pairs.html (open in a browser)
```

## Next

- Simulate an actual trade: enter at ±2σ, exit at 0, with costs
- Rolling cointegration, to see when a pair starts and stops working
- Kalman filter hedge ratio that updates over time

Learning project, not investment advice.
