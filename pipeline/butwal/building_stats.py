"""Building coverage stats per Butwal district from out/buildings.json (made by analyse_osm.py)."""
import json, math, os, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(H, "out", "buildings.json"), encoding="utf-8"))
KX = 111320 * math.cos(math.radians(27.70)); KY = 110950
DIST = {"Traffic Chowk / Amarpath bazaar": (27.7020, 83.4655), "Hatbazar Line / Butwal-5": (27.7075, 83.4645),
        "Golpark": (27.7115, 83.4672), "Mahendra Chowk / Hospital Line / LPH": (27.6975, 83.4650),
        "Bus Park / QFX": (27.6940, 83.4660), "Sukkhanagar": (27.6900, 83.4710), "Milan Chowk": (27.6860, 83.4655),
        "Deepnagar (Butwal-7)": (27.6895, 83.4765), "Kalikanagar / Horizon Chowk": (27.6790, 83.4625),
        "Devinagar": (27.6800, 83.4550), "Buddhanagar? (Butwal-11 interior)": (27.6900, 83.4580),
        "Pari Butwal / Mainabagar (Kamana bank, Jitgadhi)": (27.7040, 83.4580),
        "Fulbari (Manimukunda Sen Park) / Mahendra Hwy W": (27.7055, 83.4540),
        "Manakamana / Chure foot W": (27.7000, 83.4520), "Belbas": (27.6860, 83.4250),
        "Jogikuti / Shankarnagar (Butwal-10 S)": (27.6700, 83.4660), "Butwal-4/6 east (Lumbini cable car base)": (27.7040, 83.4760)}
R = 350
pts = np.array([[b["ll"][0], b["ll"][1]] if b["ll"] else [0, 0] for b in B])
X = (pts[:, 1] - 83.4620) * KX; Y = (pts[:, 0] - 27.6950) * KY
areas = np.array([b["a"] or 0 for b in B], dtype=float)
lv = [b["lv"] for b in B]
out = {"total": len(B), "with_levels": sum(1 for v in lv if v), "with_height": sum(1 for b in B if b["h"]),
       "with_name": sum(1 for b in B if b["name"]), "types": collections.Counter(b["b"] for b in B).most_common(15),
       "levels_values": collections.Counter(v for v in lv if v).most_common(15),
       "roof": collections.Counter(b["roof"] for b in B if b["roof"]).most_common(5),
       "material": collections.Counter(b["mat"] for b in B if b["mat"]).most_common(5)}
for box, (s, w, n, e) in {"core": (27.664, 83.440, 27.722, 83.486), "outer": (27.655, 83.412, 27.740, 83.495)}.items():
    m = (pts[:, 0] > s) & (pts[:, 0] < n) & (pts[:, 1] > w) & (pts[:, 1] < e)
    out[box] = {"n": int(m.sum()), "footprint_km2": round(float(areas[m].sum() / 1e6), 3),
                "median_area": round(float(np.median(areas[m])), 1), "p90_area": round(float(np.percentile(areas[m], 90)), 1)}
d = {}
for nm, (la, lo) in DIST.items():
    x, y = (lo - 83.4620) * KX, (la - 27.6950) * KY
    m = np.hypot(X - x, Y - y) < R
    a = areas[m]
    lvv = [float(v) for v, k in zip(lv, m) if k and v and v.replace(".", "").isdigit()]
    d[nm] = {"n": int(m.sum()), "per_ha": round(m.sum() / (math.pi * R * R / 1e4), 1),
             "coverage_pct": round(float(a.sum() / (math.pi * R * R) * 100), 1),
             "median_m2": round(float(np.median(a)), 0) if len(a) else None, "p25_m2": round(float(np.percentile(a, 25)), 0) if len(a) else None,
             "p75_m2": round(float(np.percentile(a, 75)), 0) if len(a) else None, "levels_tagged": len(lvv),
             "levels_mean": round(sum(lvv) / len(lvv), 1) if lvv else None}
out["districts_r350m"] = d
# 250 m grid density over core (for the build agent's procedural fill)
s, w, n, e = 27.664, 83.440, 27.722, 83.486
gx = int((e - w) * KX // 250) + 1; gy = int((n - s) * KY // 250) + 1
G = np.zeros((gy, gx), int)
for (la, lo) in pts:
    if s < la < n and w < lo < e:
        G[int((n - la) * KY // 250), int((lo - w) * KX // 250)] += 1
out["grid250_core_rowN_to_S"] = G.tolist()
json.dump(out, open(os.path.join(H, "out", "building_stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: v for k, v in out.items() if k not in ("districts_r350m", "grid250_core_rowN_to_S")})
for k, v in d.items():
    print(k, v)
