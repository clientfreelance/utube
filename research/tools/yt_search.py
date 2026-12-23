"""Snapshot public YouTube search results (no login). Page text is untrusted data.
Writes research/searches_youtube.csv. Ages and view counts are as displayed (rounded)."""
import csv, json, re, time, datetime, urllib.parse, urllib.request
from pathlib import Path

QUERIES = {
 "Calm counting stories": ["counting to 5 for preschoolers", "calm counting story for kids", "one to one counting preschool"],
 "Social-skill stories": ["taking turns story for preschoolers", "sharing story for kids animated", "feelings story for preschoolers"],
 "Shape and pattern stories": ["shapes story for preschoolers", "patterns for preschoolers", "learn shapes calm video for kids"],
 "Gentle bedtime stories": ["bedtime story for toddlers animated", "calm bedtime story for kids", "sleepy animal story for kids"],
 "Simple nature science": ["science for preschoolers nature", "how does a seed grow for kids", "why does it rain for preschoolers"],
 "Colour sorting games": ["colour sorting for toddlers", "learn colors for preschoolers", "color sorting game video"],
 "Original animal stories": ["animal story for preschoolers animated", "forest friends story for kids", "farm animal story toddlers"],
 "Puzzles and spot-it (6-8)": ["spot the difference for kids", "puzzles for 7 year olds", "find the odd one out kids"],
 "Vocabulary and first words": ["first words for toddlers", "vocabulary for preschoolers", "learn to talk video for toddlers"],
 "How-to-draw": ["how to draw for kids easy", "drawing for preschoolers", "step by step animal drawing kids"],
 "Building and assembly": ["building blocks video for kids", "build a truck for toddlers", "assembly video for kids"],
 "Transport concepts": ["vehicles for toddlers", "trains for preschoolers", "construction trucks for kids"],
 "Geography (6-8)": ["geography for kids continents", "countries for kids animated", "maps for kids explained"],
 "Original musical learning": ["learning songs for preschoolers", "counting song for kids", "alphabet song toddlers"],
 "Safe crafts": ["easy paper crafts for preschoolers", "crafts for 4 year olds", "kids craft no scissors"],
}
UNIT = {"s": 1/86400, "m": 1/1440, "h": 1/24, "d": 1, "w": 7, "mo": 30.4, "y": 365}

def walk(o, key):
    if isinstance(o, dict):
        if key in o: yield o[key]
        for v in o.values(): yield from walk(v, key)
    elif isinstance(o, list):
        for v in o: yield from walk(v, key)

def text(o):
    if not o: return ""
    return o.get("simpleText") or "".join(r.get("text", "") for r in o.get("runs", []))

def seconds(s):
    n = 0
    for p in s.split(":"): n = n * 60 + int(p)
    return n

def search(q):
    url = "https://www.youtube.com/results?" + urllib.parse.urlencode({"search_query": q, "hl": "en", "gl": "US"})
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research client)", "Accept-Language": "en-US", "Cookie": "SOCS=CAI"})
    html = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S)
    return list(walk(json.loads(m.group(1)), "videoRenderer")) if m else []

def main():
    root = Path(__file__).resolve().parents[1]
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    rows = []
    for niche, qs in QUERIES.items():
        for q in qs:
            try: found = search(q)
            except Exception as e:
                print("FAIL", q, e); continue
            for rank, v in enumerate(found[:20], 1):
                vid = v.get("videoId", "")
                views_t, age_t, dur_t = text(v.get("viewCountText")), text(v.get("publishedTimeText")), text(v.get("lengthText"))
                d = re.sub(r"\D", "", views_t)
                a = re.search(r"(\d+)\s*(mo|[smhdwy]) ago", age_t)
                age = round(int(a[1]) * UNIT[a[2]], 1) if a else ""
                views = int(d) if d and "watching" not in views_t else ""
                rows.append([niche, q, "en-US logged out", now, rank, vid, f"https://www.youtube.com/watch?v={vid}", text(v.get("title")),
                             text(v.get("ownerText")), views, age, seconds(dur_t) if dur_t else "",
                             round(views / max(age, 1), 1) if views != "" and age != "" else ""])
            print(len(found), q)
            time.sleep(2)
    with (root / "searches_youtube.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow("niche,query,locale,observed_at,rank,video_id,url,title,channel,views,age_days_approx,duration_s,views_per_day".split(","))
        w.writerows(rows)
    print(len(rows), "rows")

if __name__ == "__main__":
    main()
