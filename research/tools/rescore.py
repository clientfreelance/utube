"""Rank-based 1-5 ratings for demand, momentum and opportunity; other factors stay editorial."""
import csv
from pathlib import Path
root = Path(__file__).resolve().parents[1]
stats = {r["niche"]: r for r in csv.DictReader(open(root/"niche_search_stats.csv"))}
def rank(key, sign=1):
    order = sorted(stats, key=lambda n: sign*float(stats[n][key]))
    return {n: 1 + i*5//len(order) for i, n in enumerate(order)}
D, M, O = rank("median_views"), rank("recent_median_views_per_day"), rank("top3_channel_share_pct", -1)
rows = list(csv.DictReader(open(root/"niches.csv")))
W = dict(demand=25, momentum=15, opportunity=20, repeatability=15, feasibility=10, benefit=10, economics=5)
for r in rows:
    n = r["niche"]
    r.update(demand=D[n], momentum=M[n], opportunity=O[n], confidence="medium (0.8)")
    r["raw_score"] = round(sum(w*int(r[k])/5 for k, w in W.items()), 1)
    r["adjusted_score"] = round(r["raw_score"]*.8, 1)
    r["evidence_links"] = "research/niche_search_stats.csv"
rows.sort(key=lambda r: -r["adjusted_score"])
for i, r in enumerate(rows): r["decision"] = "top score" if i == 0 else "shortlist" if i < 3 else "not selected"
with open(root/"niches.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
for r in rows[:6]: print(r["niche"], r["demand"], r["momentum"], r["opportunity"], r["adjusted_score"])
