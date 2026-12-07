# Demand Forecast vs Baseline

When is a forecasting model worth using? This project tests five simple methods against a seasonal-naive baseline on invented weekly demand, and applies a rule that keeps the baseline unless a method beats it clearly.

All data is generated (`src/data.py`, fixed seed): 12 products over 156 weeks with steady, trending, seasonal, noisy and intermittent patterns. No real company, product or customer is involved.

## The business problem

Supply planners are often offered a "better" forecast. The useful question is whether it beats something simple, on data it has not seen, and by enough to justify the extra complexity. A forecast that looks good in-sample proves nothing.

## Approach

- **Methods** (`src/models.py`): naive, seasonal naive (same week last year), 8-week moving average, exponential smoothing, additive Holt-Winters.
- **Backtest** (`src/evaluate.py`): rolling origin. From week 104 on, forecast 4 weeks ahead using only earlier data, then step forward. A test confirms the forecaster never sees the future.
- **Metrics:** WAPE (total absolute error divided by total demand, safe when some weeks are zero) and bias (over- or under-forecasting).
- **Decision rule:** use the best non-baseline method only if it cuts baseline WAPE by at least 5%; otherwise keep the baseline.

## Run it

Python 3.9+, standard library only.

```
python3 run.py                                # writes output/backtest.csv and output/report.html
python3 -B -m unittest discover -s tests -q   # 9 tests
```

## What the sample run shows

- Smooth demand: simple smoothing or moving averages beat seasonal naive, because last year's noise is copied forward.
- Strongly seasonal, low-noise demand (P06): the seasonal baseline stays best, and the rule keeps it.
- Holt-Winters wins only on the seasonal series with growth (P05), and by a small margin.
- Intermittent items have errors above 100% for every method. WAPE is not the right lens there; they need a method built for intermittent demand.

These findings describe invented series and show how to test, not how real demand behaves.

## Limits

- One generated history per product; no promotions, stockouts or price changes.
- Fixed method settings, not tuned. Holt-Winters is a plain implementation, not a library-grade one.
- A 4-week horizon only. Longer horizons would change the ranking.
