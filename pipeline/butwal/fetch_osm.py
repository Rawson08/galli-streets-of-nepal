"""Fetch all OSM data over greater Butwal from Overpass (ODbL) into dl/overpass/.

Run: .venv/Scripts/python.exe -I fetch_osm.py
The raw file is untrusted data; it is only parsed as JSON by analyse_osm.py.
"""
import json, os, sys, time, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "dl", "overpass")
os.makedirs(OUT, exist_ok=True)
# S, W, N, E  -- generous box around the proposed play area
BBOX = (27.655, 83.400, 27.745, 83.505)
Q = f"""[out:json][timeout:300][maxsize:1073741824];
(nwr({BBOX[0]},{BBOX[1]},{BBOX[2]},{BBOX[3]}););
out body geom;"""
EPS = ["https://overpass-api.de/api/interpreter",
       "https://overpass.kumi.systems/api/interpreter",
       "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
for ep in EPS:
    try:
        req = urllib.request.Request(ep, data=urllib.parse.urlencode({"data": Q}).encode(),
                                     headers={"User-Agent": "galli-butwal-research/1.0"})
        t = time.time()
        raw = urllib.request.urlopen(req, timeout=400).read()
        d = json.loads(raw)
        p = os.path.join(OUT, "butwal_all.json")
        open(p, "wb").write(raw)
        print("ok", ep, len(raw), "bytes", len(d.get("elements", [])), "elements", round(time.time() - t), "s")
        sys.exit(0)
    except Exception as e:
        print("fail", ep, e)
sys.exit(1)
