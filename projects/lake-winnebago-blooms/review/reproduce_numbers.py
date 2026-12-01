"""Reproduce the wind-test numbers for Lake Winnebago from Space, then stress them.

Standard library only (Python 3.9+). Run from this folder:
    python reproduce_numbers.py
It reads ../data/winnebago_daily.csv and prints to the screen. reproduce_numbers_output.txt is a saved run.

Part 1 reproduces what the page states. Part 2 are extra checks written for this review on December 1, 2026;
none of Part 2 is on the page yet.
"""
import csv, math, os, random, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "..", "data", "winnebago_daily.csv"))))
def f(x): return float(x) if x not in ("", None) else None
for r in rows:
    for k in ("clear_frac", "chl_median", "chl_p90", "chl_west", "chl_east", "wind_u", "wind_v"): r[k] = f(r[k])

def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); rk = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): rk[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return rk
def pearson(a, b):
    ma, mb = st.mean(a), st.mean(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
def spearman(a, b): return pearson(ranks(a), ranks(b))
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return 100 * (c - h) / d, 100 * (c + h) / d
NAMES = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

def prep(min_clear):
    out = []
    for r in rows:
        if r["clear_frac"] is None or r["clear_frac"] < min_clear or r["chl_east"] is None or r["chl_west"] is None or r["wind_u"] is None: continue
        d = dict(r); d["gap"] = r["chl_east"] - r["chl_west"]; d["ratio"] = math.log(r["chl_east"] / r["chl_west"]) if r["chl_west"] > 0 and r["chl_east"] > 0 else None
        d["from"] = math.degrees(math.atan2(-r["wind_u"], -r["wind_v"])) % 360; d["sector"] = int((d["from"] + 22.5) // 45) % 8
        d["speed"] = math.hypot(r["wind_u"], r["wind_v"]); out.append(d)
    return out
def share(g): return 100 * sum(r["gap"] > 0 for r in g) / len(g)

clear = prep(0.5)
print("=" * 78); print("PART 1. WHAT THE PAGE STATES"); print("=" * 78)
print(f"Rows in file: {len(rows)}.  Clear days used (clear_frac >= 0.5, both strips present): {len(clear)}")
print(f"Date range: {clear[0]['date']} to {clear[-1]['date']}")
print("\nBy the direction the wind came from (3-day mean wind, 45-degree sectors):")
print(f"  {'from':4} {'days':>4} {'east higher':>12} {'95% interval':>14} {'mean gap':>9} {'median gap':>10}")
for i in [6, 5, 4, 7, 0, 3, 2, 1]:
    g = [r for r in clear if r["sector"] == i]; k = sum(r["gap"] > 0 for r in g); lo, hi = wilson(k, len(g))
    print(f"  {NAMES[i]:4} {len(g):4d} {share(g):11.0f}% {lo:6.0f}-{hi:.0f}%   {st.mean(r['gap'] for r in g):+8.1f} {st.median(r['gap'] for r in g):+9.1f}")
print("\nBias check (east-west wind component u, m/s; u > 0 blows toward the east shore):")
for name, test in [("u >= 1 (from the west side)", lambda u: u >= 1), ("|u| < 0.5 (almost none)", lambda u: abs(u) < 0.5), ("u <= -1 (from the east side)", lambda u: u <= -1), ("all clear days", lambda u: True)]:
    g = [r for r in clear if test(r["wind_u"])]; k = sum(r["gap"] > 0 for r in g); lo, hi = wilson(k, len(g))
    print(f"  {name:30} n={len(g):3d}  east higher {share(g):3.0f}%  (95% {lo:.0f}-{hi:.0f}%)  median gap {st.median(r['gap'] for r in g):+5.1f}")
U = [r["wind_u"] for r in clear]; G = [r["gap"] for r in clear]
print(f"\nSpearman(u, east minus west) = {spearman(U, G):.2f};  linear r^2 = {pearson(U, G) ** 2:.2f}")
print(f"Median east strip {st.median(r['chl_east'] for r in clear):.1f}, west strip {st.median(r['chl_west'] for r in clear):.1f} mg/m3")

print("\n" + "=" * 78); print("PART 2. EXTRA CHECKS FOR THIS REVIEW (not on the page)"); print("=" * 78)

print("\n2a. Is the gap just bigger when the whole lake is greener?  Use log(east/west) instead of east minus west.")
k = [r for r in clear if r["ratio"] is not None]
print(f"  Spearman(u, log ratio) = {spearman([r['wind_u'] for r in k], [r['ratio'] for r in k]):.2f}  (n={len(k)})")
print(f"  Spearman(lake median, east minus west) = {spearman([r['chl_median'] for r in clear], G):.2f}")
print(f"  Spearman(lake median, u) = {spearman([r['chl_median'] for r in clear], U):.2f}")

print("\n2b. Season. Month by month: days, share with a westerly component, share east higher, Spearman(u, gap).")
for m in ("06", "07", "08", "09"):
    g = [r for r in clear if r["date"][5:7] == m]
    print(f"  month {m}: n={len(g):3d}  westerly {100 * sum(r['wind_u'] > 0 for r in g) / len(g):3.0f}%  east higher {share(g):3.0f}%  Spearman {spearman([r['wind_u'] for r in g], [r['gap'] for r in g]):+.2f}")

print("\n2c. Year by year: does the relationship hold in each summer, or is it carried by one or two?")
for y in sorted({r["date"][:4] for r in clear}):
    g = [r for r in clear if r["date"][:4] == y]; w = [r for r in g if r["wind_u"] >= 1]; e = [r for r in g if r["wind_u"] <= -1]
    rho = spearman([r["wind_u"] for r in g], [r["gap"] for r in g]) if len(g) > 4 else float("nan")
    print(f"  {y}: n={len(g):3d}  Spearman {rho:+.2f}   west-side wind: {len(w):2d} days, east higher {share(w) if w else float('nan'):3.0f}%   east-side wind: {len(e):2d} days, east higher {share(e) if e else float('nan'):3.0f}%")
print("  Leave one year out, Spearman(u, gap):", ", ".join(f"{y} {spearman([r['wind_u'] for r in clear if r['date'][:4] != y], [r['gap'] for r in clear if r['date'][:4] != y]):.2f}" for y in sorted({r['date'][:4] for r in clear})))

print("\n2d. Cloud threshold. Same test with stricter 'clear' definitions.")
for t in (0.5, 0.65, 0.8, 0.95):
    c = prep(t); w = [r for r in c if r["sector"] == 6]; ne = [r for r in c if r["sector"] == 1]
    print(f"  clear_frac >= {t:.2f}: n={len(c):3d}  all days east higher {share(c):3.0f}%  W wind {len(w):2d} days {share(w):3.0f}%  NE wind {len(ne):2d} days {share(ne):3.0f}%  Spearman {spearman([r['wind_u'] for r in c], [r['gap'] for r in c]):.2f}")

print("\n2e. Independence. Images are 2 to 5 days apart and the wind is a 3-day mean, so neighbouring days share wind and water.")
import datetime
D = [datetime.date.fromisoformat(r["date"]) for r in clear]
pairs = [(clear[i]["gap"], clear[i + 1]["gap"], (D[i + 1] - D[i]).days) for i in range(len(clear) - 1) if (D[i + 1] - D[i]).days <= 5]
print(f"  Consecutive clear days within 5 days of each other: {len(pairs)} pairs. Correlation of the gap from one to the next: {pearson([p[0] for p in pairs], [p[1] for p in pairs]):.2f}")
ov = sum(1 for p in pairs if p[2] <= 2)
print(f"  Pairs 2 days apart or less (their 3-day wind windows overlap): {ov}")
# thin to one image per 6-day block so wind windows never overlap
thin, last = [], None
for r, d in zip(clear, D):
    if last is None or (d - last).days >= 6: thin.append(r); last = d
w = [r for r in thin if r["wind_u"] >= 1]; e = [r for r in thin if r["wind_u"] <= -1]
print(f"  Thinned to days at least 6 apart: n={len(thin)}  Spearman {spearman([r['wind_u'] for r in thin], [r['gap'] for r in thin]):.2f}  west-side wind {len(w)} days east higher {share(w):.0f}%  east-side wind {len(e)} days east higher {share(e):.0f}%")

print("\n2f. Permutation test that respects years: shuffle the wind among days within the same year and month, 5000 times.")
random.seed(1); obs = spearman(U, G); cnt = 0; keys = {}
for i, r in enumerate(clear): keys.setdefault(r["date"][:7], []).append(i)
for _ in range(5000):
    u2 = U[:]
    for idx in keys.values():
        vals = [U[i] for i in idx]; random.shuffle(vals)
        for i, v in zip(idx, vals): u2[i] = v
    if spearman(u2, G) >= obs: cnt += 1
print(f"  Observed Spearman {obs:.2f}. Shuffles that reached it: {cnt} of 5000 (p about {max(cnt, 1) / 5000:.4f}{' or less' if cnt == 0 else ''})")

print("\n2g. Wind speed. Does a stronger east-west wind give a bigger effect? (dose-response)")
for lo, hi in [(-9, -2), (-2, -1), (-1, 0), (0, 1), (1, 2), (2, 9)]:
    g = [r for r in clear if lo <= r["wind_u"] < hi]
    if g: print(f"  u from {lo:+d} to {hi:+d} m/s: n={len(g):3d}  east higher {share(g):3.0f}%  median gap {st.median(r['gap'] for r in g):+5.1f}")

print("\n2h. Data oddities worth a look.")
print(f"  clear_frac above 1.0 on {sum(1 for r in rows if r['clear_frac'] and r['clear_frac'] > 1)} days (max {max(r['clear_frac'] for r in rows if r['clear_frac']):.3f}); the numerator and the water count use slightly different pixel grids.")
print(f"  Days with a lake median but a missing strip: {sum(1 for r in rows if r['chl_median'] is not None and (r['chl_east'] is None or r['chl_west'] is None))}")
print(f"  Clear days per year: " + ", ".join(f"{y} {sum(1 for r in clear if r['date'][:4] == y)}" for y in sorted({r['date'][:4] for r in clear})))
