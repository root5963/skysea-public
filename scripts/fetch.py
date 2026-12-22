import json, sys, time, urllib.request
# 中心=名古屋付近、半径250海里(約460km)。1回の取得で本州中心を覆う。
URL = "https://api.adsb.lol/v2/point/35.2/136.9/250"
out = sys.argv[1]
try:
    req = urllib.request.Request(URL, headers={"User-Agent": "skysea-public-nonprofit-map"})
    j = json.load(urllib.request.urlopen(req, timeout=30))
    ac = []
    for a in j.get("ac", []):
        if a.get("lat") is None or a.get("lon") is None:
            continue
        ac.append({"f": (a.get("flight") or "").strip(), "t": a.get("t") or "",
                   "lat": a["lat"], "lon": a["lon"],
                   "alt": a.get("alt_baro") if isinstance(a.get("alt_baro"), (int, float)) else 0,
                   "trk": a.get("track")})
    data = {"time": int(time.time()), "ac": ac}
    json.dump(data, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
    print("ok", len(ac))
except Exception as e:
    # 失敗したら公開中の前回データを使い続ける（なければ空）
    print("fetch failed:", e)
    try:
        prev = urllib.request.urlopen("https://root5963.github.io/skysea-public/aircraft.json", timeout=20).read()
        json.loads(prev); open(out, "wb").write(prev)
    except Exception:
        json.dump({"time": 0, "ac": []}, open(out, "w"))
