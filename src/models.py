"""Forecasting methods. Each takes a history list and a horizon, returns a list of forecasts."""
import statistics


def naive(h, n):
    return [h[-1]] * n


def seasonal_naive(h, n, season=52):
    if len(h) < season:
        return naive(h, n)
    return [h[-season + (i % season)] for i in range(n)]


def moving_average(h, n, window=8):
    return [statistics.fmean(h[-window:])] * n


def exp_smoothing(h, n, alpha=0.3):
    level = h[0]
    for x in h[1:]:
        level = alpha * x + (1 - alpha) * level
    return [level] * n


def holt_winters(h, n, season=52, alpha=0.3, beta=0.05, gamma=0.2):
    """Additive Holt-Winters. Needs two full seasons; otherwise falls back to exponential smoothing."""
    if len(h) < 2 * season:
        return exp_smoothing(h, n)
    level = statistics.fmean(h[:season])
    trend = (statistics.fmean(h[season:2 * season]) - level) / season
    seas = [h[i] - level for i in range(season)]
    for t in range(season, len(h)):
        s = seas[t % season]
        last = level
        level = alpha * (h[t] - s) + (1 - alpha) * (level + trend)
        trend = beta * (level - last) + (1 - beta) * trend
        seas[t % season] = gamma * (h[t] - level) + (1 - gamma) * s
    return [max(0.0, level + (i + 1) * trend + seas[(len(h) + i) % season]) for i in range(n)]


METHODS = {"naive": naive, "seasonal naive": seasonal_naive, "moving average": moving_average,
           "exp smoothing": exp_smoothing, "holt-winters": holt_winters}
