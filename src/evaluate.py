"""Rolling-origin backtest and the use-the-model-or-not rule."""
from models import METHODS


def wape(actual, fc):
    """Weighted absolute percentage error: sum|error| / sum(actual). Safe when some actuals are zero."""
    tot = sum(actual)
    return None if tot == 0 else sum(abs(a - f) for a, f in zip(actual, fc)) / tot


def bias(actual, fc):
    """Mean error as a share of mean actual. Positive = over-forecast."""
    tot = sum(actual)
    return None if tot == 0 else sum(f - a for a, f in zip(actual, fc)) / tot


def backtest(history, method, first_origin=104, horizon=4, step=4):
    """Forecast `horizon` weeks ahead from each origin, using only data before the origin."""
    acts, fcs = [], []
    for o in range(first_origin, len(history) - horizon + 1, step):
        fcs += method(history[:o], horizon)
        acts += history[o:o + horizon]
    return acts, fcs


def evaluate_all(series, **kw):
    res = {}
    for name, h in series.items():
        res[name] = {}
        for m, fn in METHODS.items():
            a, f = backtest(h, fn, **kw)
            res[name][m] = (wape(a, f), bias(a, f))
    return res


def choose(scores, baseline="seasonal naive", margin=0.05):
    """Use the best non-baseline method only if it beats the baseline WAPE by at least `margin` (relative).
    Otherwise keep the baseline. A model that cannot clearly beat a simple one is not worth its complexity."""
    base = scores[baseline][0]
    cand = min(((v[0], m) for m, v in scores.items() if m != baseline and v[0] is not None), default=None)
    if base is None or cand is None:
        return baseline
    return cand[1] if cand[0] <= base * (1 - margin) else baseline
