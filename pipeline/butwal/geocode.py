"""Nominatim (OSM) lookups for Butwal place names + admin boundaries summary. Polite: 1 req/s."""
import json, os, sys, time, urllib.request, urllib.parse
H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, "dl", "nominatim")
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "galli-butwal-research/1.0 (game research)"}
names = sys.argv[1:] or ["Pakhapani Butwal", "Buddhanagar Butwal", "Jama Masjid Butwal", "Butwal Multiple Campus",
                         "Mainabagar", "Traffic Chowk Butwal", "Milan Chowk Butwal", "Belbas Butwal", "Kalikanagar Butwal",
                         "Golpark Butwal", "Jitgadhi", "Tinau suspension bridge", "Bhatbhateni Butwal", "Pari Butwal",
                         "Deepnagar Butwal", "Ramnagar Butwal", "Shankarnagar Butwal", "Tamnagar Butwal", "Yogikuti",
                         "Siddhababa Butwal", "Manakamana Butwal", "Nayagaun Butwal", "Butwal Industrial Area"]
res = {}
for n in names:
    q = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": n, "format": "jsonv2", "limit": 5, "viewbox": "83.38,27.76,83.53,27.64", "bounded": 1})
    try:
        r = json.loads(urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=30).read())
    except Exception as e:
        r = [{"error": str(e)}]
    res[n] = [{"name": x.get("display_name", "")[:90], "lat": x.get("lat"), "lon": x.get("lon"), "type": x.get("type"),
               "cat": x.get("category"), "osm": (x.get("osm_type") or "")[:1] + str(x.get("osm_id"))} for x in r]
    time.sleep(1.1)
json.dump(res, open(os.path.join(OUT, "lookups.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n, r in res.items():
    print("##", n)
    for x in r[:4]:
        print("  ", x)
