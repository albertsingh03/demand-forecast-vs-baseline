import sys, csv, html
sys.path.insert(0, "src")
from data import series
from evaluate import evaluate_all, choose
from models import METHODS

S = series()
R = evaluate_all(S)
rows = []
for name, sc in R.items():
    pick = choose(sc)
    rows.append((name, pick, {m: v[0] for m, v in sc.items()}, sc[pick][1]))
with open("output/backtest.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["product", "chosen"] + [f"wape_{m}" for m in METHODS] + ["chosen_bias"])
    for n, p, wp, b in rows:
        w.writerow([n, p] + [round(wp[m], 3) for m in METHODS] + [round(b, 3)])
wins = sum(1 for _, p, _, _ in rows if p != "seasonal naive")
cells = "".join(
    "<tr><td>{}</td>{}<td><b>{}</b></td></tr>".format(
        html.escape(n),
        "".join(f"<td{' class=best' if wp[m]==min(wp.values()) else ''}>{wp[m]:.0%}</td>" for m in METHODS),
        html.escape(p)) for n, p, wp, _ in rows)
head = "".join(f"<th>{m}</th>" for m in METHODS)
open("output/report.html", "w").write(f"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Forecast backtest (synthetic)</title><style>body{{font:15px system-ui;max-width:900px;margin:24px auto;padding:0 16px;color:#1b1f24}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ddd;padding:6px;text-align:left}}.best{{background:#e6f2e6}}.n{{color:#555;font-size:13px}}</style>
<h1>Forecast backtest</h1><p class=n>Invented weekly demand, 12 products, 156 weeks. Error = WAPE over rolling 4-week-ahead forecasts from week 104 on (lower is better). Green = lowest error.</p>
<table><tr><th>Product</th>{head}<th>Used</th></tr>{cells}</table>
<p>A different method replaced the seasonal-naive baseline for {wins} of {len(rows)} products; it had to beat the baseline by at least 5% to do so. Intermittent items (P09, P10) have errors above 100% for every method: no method here forecasts them well, and they need a different approach.</p>
<p class=n>Limits: one generated history per product, no promotions or stockouts, results show the method rather than real accuracy.</p>""")
print(wins, "of", len(rows))
for n, p, wp, b in rows:
    print(f"{n:24s} {p:15s} " + " ".join(f"{wp[m]:.2f}" for m in METHODS))
