import csv, statistics as st, collections
from pathlib import Path
root = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(root/"searches_youtube.csv")))
by = collections.defaultdict(dict)
for r in rows: by[r["niche"]].setdefault(r["video_id"], r)
med = lambda x: round(st.median(x)) if x else 0
out = []
for n, d in by.items():
    v = [r for r in d.values() if r["views"] and r["age_days_approx"] and r["duration_s"] and int(r["duration_s"]) > 60]
    rec = [r for r in v if float(r["age_days_approx"]) < 365]
    ch = collections.Counter(r["channel"] for r in v)
    out.append([n, len(v), len(ch), med([int(r["views"]) for r in v]), len(rec), med([float(r["views_per_day"]) for r in rec]),
                round(100*sum(c for _, c in ch.most_common(3))/len(v)), sum(int(r["views"]) < 100000 for r in rec),
                med([int(r["duration_s"]) for r in v])])
out.sort(key=lambda r: -r[5])
head = "niche,videos_over_60s,channels,median_views,recent_under_1y,recent_median_views_per_day,top3_channel_share_pct,recent_under_100k_views,median_duration_s"
w = csv.writer(open(root/"niche_search_stats.csv", "w", newline="")); w.writerow(head.split(",")); w.writerows(out)
print(head); [print(*r, sep=" | ") for r in out]
