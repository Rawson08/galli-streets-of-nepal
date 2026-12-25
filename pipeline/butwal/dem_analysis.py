"""Compare DEMs over Butwal, draw hillshade + cross-sections + road/stream profiles for the dossier.

Inputs : dl/{cop30,alos,nasadem,terrarium}/*.tif, dl/overpass/butwal_all.json
Outputs: _bmad-output/v6/butwal_dossier/elevation/*  (png, tif, npy, json)
Run    : .venv/Scripts/python.exe -I dem_analysis.py
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json, math, os, heapq, collections
import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = os.path.dirname(os.path.abspath(__file__))
OUT = gp("@ws/_bmad-output/v6/butwal_dossier/elevation")
os.makedirs(OUT, exist_ok=True)
KX = 111320 * math.cos(math.radians(27.70))
KY = 110950

# ---------- DEMs on the Copernicus grid ----------
ref = rasterio.open(os.path.join(H, "dl", "cop30", "cop30_butwal.tif"))
TR, SHAPE, CRS = ref.transform, (ref.height, ref.width), ref.crs
dems = {"cop30": ref.read(1)}
for name, p in (("alos", "alos/alos_butwal.tif"), ("nasadem", "nasadem/nasadem_butwal.tif"),
                ("terrarium", "terrarium/terrarium_z14_butwal.tif")):
    with rasterio.open(os.path.join(H, "dl", p)) as s:
        dst = np.zeros(SHAPE, "float32")
        reproject(s.read(1), dst, src_transform=s.transform, src_crs=s.crs, dst_transform=TR, dst_crs=CRS,
                  resampling=Resampling.bilinear)
        dems[name] = dst
NAMES = list(dems)
COL = {"cop30": "#1f77b4", "alos": "#d62728", "nasadem": "#2ca02c", "terrarium": "#9467bd"}


def samp(a, lat, lon):
    c, r = ~TR * (lon, lat)
    c -= 0.5; r -= 0.5
    c0, r0 = int(math.floor(c)), int(math.floor(r))
    if r0 < 0 or c0 < 0 or r0 + 1 >= a.shape[0] or c0 + 1 >= a.shape[1]:
        return float("nan")
    fx, fy = c - c0, r - r0
    return float(a[r0, c0] * (1 - fx) * (1 - fy) + a[r0, c0 + 1] * fx * (1 - fy) + a[r0 + 1, c0] * (1 - fx) * fy + a[r0 + 1, c0 + 1] * fx * fy)


def xy(lat, lon):
    return (lon - 83.4620) * KX, (lat - 27.6950) * KY


def ll(x, y):
    return 27.6950 + y / KY, 83.4620 + x / KX


# ---------- OSM ----------
D = json.load(open(os.path.join(H, "dl", "overpass", "butwal_all.json"), encoding="utf-8"))["elements"]
ways = [e for e in D if e["type"] == "way" and "geometry" in e]
res = {"dem_compare": {}, "sections": {}, "profiles": {}, "khola": []}

# ---------- DEM comparison ----------
def box(s, w, n, e):
    c0, r1 = ~TR * (w, s)
    c1, r0 = ~TR * (e, n)
    return slice(int(r0), int(r1)), slice(int(c0), int(c1))

BOXES = {"plain_core (27.675-27.700, 83.445-83.480)": (27.675, 83.445, 27.700, 83.480),
         "chure_front (27.712-27.735, 83.440-83.490)": (27.712, 83.440, 27.735, 83.490),
         "whole_clip": (27.651, 83.396, 27.749, 83.509)}
for bn, b in BOXES.items():
    rs, cs = box(*b)
    base = dems["cop30"][rs, cs]
    d = {}
    for n in NAMES:
        a = dems[n][rs, cs]
        diff = a - base
        # roughness: residual from a fitted plane (plain only meaningful)
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        A = np.c_[xx.ravel(), yy.ravel(), np.ones(xx.size)]
        coef, *_ = np.linalg.lstsq(A, a.ravel(), rcond=None)
        resid = a.ravel() - A @ coef
        # local noise: std of laplacian
        lap = a[1:-1, 1:-1] * 4 - a[:-2, 1:-1] - a[2:, 1:-1] - a[1:-1, :-2] - a[1:-1, 2:]
        d[n] = {"mean": round(float(a.mean()), 1), "min": round(float(a.min()), 1), "max": round(float(a.max()), 1),
                "bias_vs_cop30": round(float(diff.mean()), 2), "rmsd_vs_cop30": round(float(np.sqrt((diff ** 2).mean())), 2),
                "plane_resid_std": round(float(resid.std()), 2), "laplacian_std": round(float(lap.std()), 2),
                "plain_slope_pct": round(float(math.hypot(coef[0] / 27.4, coef[1] / 30.8) * 100), 3) if bn.startswith("plain") else None,
                # downhill bearing (deg clockwise from north); +col = east, +row = south
                "downhill_bearing_deg": round(float(math.degrees(math.atan2(-coef[0] / 27.4, coef[1] / 30.8)) % 360 if False else (math.degrees(math.atan2(-coef[0] / 27.4, coef[1] / 30.8)) + 360) % 360), 1) if bn.startswith("plain") else None}
    res["dem_compare"][bn] = d

# ---------- Tinau ----------
tinau = {}
for w in ways:
    t = w.get("tags", {})
    if t.get("waterway") == "river" and ("तिनाउ" in t.get("name", "") or "Tinau" in t.get("name", "")):
        tinau[w["id"]] = [(p["lat"], p["lon"]) for p in w["geometry"] if p]

# riverbank polygons (natural=water water=river) help find real channel width
river_polys = []
for w in ways:
    t = w.get("tags", {})
    if (t.get("natural") == "water" and t.get("water") == "river") or t.get("waterway") == "riverbank":
        river_polys.append(w["id"])


def nearest_on(lines, lat, lon):
    best = None
    for wid, pts in lines.items():
        for i in range(len(pts) - 1):
            ax, ay = xy(*pts[i]); bx, by = xy(*pts[i + 1]); px, py = xy(lat, lon)
            vx, vy = bx - ax, by - ay
            L2 = vx * vx + vy * vy or 1e-9
            u = max(0, min(1, ((px - ax) * vx + (py - ay) * vy) / L2))
            qx, qy = ax + u * vx, ay + u * vy
            dd = math.hypot(px - qx, py - qy)
            if best is None or dd < best[0]:
                best = (dd, wid, qx, qy, vx / math.sqrt(L2), vy / math.sqrt(L2))
    return best


def section(cx, cy, dx, dy, half=700, step=5):
    nx, ny = -dy, dx  # perpendicular
    s = np.arange(-half, half + step, step)
    prof = {n: [] for n in NAMES}
    for d in s:
        la, lo = ll(cx + nx * d, cy + ny * d)
        for n in NAMES:
            prof[n].append(samp(dems[n], la, lo))
    return s, {n: np.array(v) for n, v in prof.items()}, (nx, ny)


# section anchors: (label, lat, lon guess on the river)
ANCH = [("A_siddhababa_gorge", 27.7290, 83.4640), ("B_gorge_mouth_north_bridge", 27.7140, 83.4627),
        ("C_mahendra_hwy_bridge", 27.7040, 83.4613), ("D_devinagar_bridge", 27.6856, 83.4540),
        ("E_sima_marg_bridge", 27.6666, 83.4513)]
fig, axs = plt.subplots(len(ANCH), 1, figsize=(10, 3.2 * len(ANCH)))
for ax, (lab, la, lo) in zip(axs, ANCH):
    dd, wid, qx, qy, dx, dy = nearest_on(tinau, la, lo)
    s, prof, (nx, ny) = section(qx, qy, dx, dy)
    for n in NAMES:
        ax.plot(s, prof[n], color=COL[n], lw=1.2, label=n)
    # roads crossing the section line (mark with the road name)
    c = prof["cop30"]
    mid = len(s) // 2
    win = slice(mid - 30, mid + 31)  # +-150 m
    bed_i = int(np.argmin(c[win])) + mid - 30
    res["sections"][lab] = {"river_way": wid, "centre": [round(ll(qx, qy)[0], 5), round(ll(qx, qy)[1], 5)],
                            "dir_W_to_E": "section runs " + ("W->E" if nx > 0 else "E->W") + " (approx; perpendicular to flow)",
                            "min_within_150m": {n: round(float(np.nanmin(prof[n][win])), 1) for n in NAMES},
                            "left_bank_max_150_400m": {n: round(float(np.nanmax(prof[n][mid - 80:mid - 30])), 1) for n in NAMES},
                            "right_bank_max_150_400m": {n: round(float(np.nanmax(prof[n][mid + 30:mid + 80])), 1) for n in NAMES},
                            "relief_bank_minus_bed_cop30": round(float(min(np.nanmedian(c[mid - 80:mid - 30]), np.nanmedian(c[mid + 30:mid + 80])) - c[bed_i]), 1)}
    ax.set_title(f"{lab}  (centre {ll(qx, qy)[0]:.4f}N {ll(qx, qy)[1]:.4f}E; x = metres across the Tinau, + = {'east' if nx > 0 else 'west'}ish)", fontsize=9)
    ax.set_ylabel("m a.s.l.")
    ax.grid(alpha=.3)
axs[0].legend(fontsize=8)
axs[-1].set_xlabel("distance across river (m)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "tinau_cross_sections.png"), dpi=110)
plt.close(fig)

# ---------- road graph paths ----------
def path_for(pred, start_key, end_key):
    G = collections.defaultdict(list)
    pos = {}
    for w in ways:
        t = w.get("tags", {})
        if t.get("highway") not in ("trunk", "trunk_link", "primary", "secondary", "tertiary"):
            continue
        pen = 1.0 if pred(t) else (4.0 if t["highway"].startswith("trunk") else 20.0)  # prefer the named route
        ns, g = w.get("nodes", []), w["geometry"]
        for a, b, pa, pb in zip(ns, ns[1:], g, g[1:]):
            if not pa or not pb:
                continue
            pos[a] = (pa["lat"], pa["lon"]); pos[b] = (pb["lat"], pb["lon"])
            dd = math.dist(xy(*pos[a]), xy(*pos[b])) * pen
            br = 1 if t.get("bridge") else 0
            G[a].append((b, dd, br)); G[b].append((a, dd, br))
    named = set()
    for w in ways:
        t = w.get("tags", {})
        if "highway" in t and pred(t):
            named.update(w.get("nodes", []))
    inbox = [n for n in pos if n in named and 27.655 < pos[n][0] < 27.745 and 83.40 < pos[n][1] < 83.505]
    s = min(inbox, key=lambda n: start_key(pos[n])); e = min(inbox, key=lambda n: end_key(pos[n]))
    dist = {s: 0}; prev = {}; pq = [(0, s)]
    while pq:
        d0, u = heapq.heappop(pq)
        if u == e:
            break
        if d0 > dist.get(u, 1e18):
            continue
        for v, w_, br in G[u]:
            nd = d0 + w_
            if nd < dist.get(v, 1e18):
                dist[v] = nd; prev[v] = (u, br); heapq.heappush(pq, (nd, v))
    chain, brs, u = [e], [], e
    while u in prev:
        u, br = prev[u]; chain.append(u); brs.append(br)
    chain.reverse(); brs.reverse()
    return [pos[n] for n in chain], brs


def profile(pts, brs, step=10):
    out = {"s": [], "lat": [], "lon": [], "bridge": []}
    acc = 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        L = math.dist(xy(*a), xy(*b))
        k = max(1, int(L // step))
        for j in range(k):
            f = j / k
            out["s"].append(acc + L * f); out["lat"].append(a[0] + (b[0] - a[0]) * f); out["lon"].append(a[1] + (b[1] - a[1]) * f)
            out["bridge"].append(brs[i])
        acc += L
    for n in NAMES:
        out[n] = [samp(dems[n], la, lo) for la, lo in zip(out["lat"], out["lon"])]
    return out


def is_mahendra(t):
    nm = t.get("name", "") + t.get("ref", "")
    return t.get("highway") in ("trunk", "trunk_link") and ("महेन्द्र" in nm or "Mahendra" in nm or "NH01" in nm or "H01" in nm)


def is_siddhartha(t):
    nm = t.get("name", "") + t.get("ref", "")
    return t.get("highway") in ("trunk", "trunk_link") and ("सिद्धार्थ" in nm or "Siddhartha" in nm or "Sidhartha" in nm or "NH10" in nm or "H10" in nm)


ROUTES = {"mahendra_hwy_W_to_E": (is_mahendra, lambda p: p[1], lambda p: -p[1]),
          "siddhartha_hwy_N_to_S": (is_siddhartha, lambda p: -p[0], lambda p: p[0])}
for rn, (pred, sk, ek) in ROUTES.items():
    pts, brs = path_for(pred, sk, ek)
    pr = profile(pts, brs)
    fig, ax = plt.subplots(figsize=(13, 4))
    for n in NAMES:
        ax.plot(np.array(pr["s"]) / 1000, pr[n], color=COL[n], lw=1, label=n)
    bs = [s / 1000 for s, b in zip(pr["s"], pr["bridge"]) if b]
    ax.scatter(bs, [pr["cop30"][i] for i, b in enumerate(pr["bridge"]) if b], s=6, c="k", zorder=5, label="OSM bridge=yes")
    # annotate key landmarks near the route
    for nm, la, lo in (("Belbas", 27.6854, 83.4185), ("Tinau bridge", 27.70396, 83.46148), ("Mahendra Chowk", 27.69842, 83.46533),
                       ("Traffic Chowk", 27.7010, 83.4662), ("Milan Chowk", 27.6860, 83.4652), ("Golpark", 27.7120, 83.4668),
                       ("Siddhababa", 27.7211, 83.4693), ("Bus Park", 27.6943, 83.4644), ("Danab Khola br.", 27.70168, 83.45917),
                       ("Horizon Chowk", 27.6795, 83.4649)):
        dd = [math.dist(xy(la, lo), xy(a, b)) for a, b in zip(pr["lat"], pr["lon"])]
        i = int(np.argmin(dd))
        if dd[i] < 120:
            ax.annotate(nm, (pr["s"][i] / 1000, pr["cop30"][i]), xytext=(0, 18), textcoords="offset points", fontsize=7,
                        ha="center", arrowprops=dict(arrowstyle="-", lw=.5))
    ax.set_title(f"{rn}: {pr['s'][-1] / 1000:.2f} km along OSM trunk ways (DEM surface along the centreline)", fontsize=9)
    ax.set_xlabel("km"); ax.set_ylabel("m a.s.l."); ax.grid(alpha=.3); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, rn + ".png"), dpi=110); plt.close(fig)
    c = np.array(pr["cop30"])
    res["profiles"][rn] = {"length_km": round(pr["s"][-1] / 1000, 2), "start": [round(pr["lat"][0], 4), round(pr["lon"][0], 4)],
                           "end": [round(pr["lat"][-1], 4), round(pr["lon"][-1], 4)],
                           "cop30_min": round(float(c.min()), 1), "cop30_max": round(float(c.max()), 1),
                           "every_500m": [[round(pr["s"][i]), round(pr["lat"][i], 4), round(pr["lon"][i], 4), {n: round(pr[n][i], 1) for n in NAMES}]
                                          for i in range(0, len(c), 50)]}

# ---------- Chure-front N-S transects ----------
fig, ax = plt.subplots(figsize=(11, 4))
for lab, lo, cc in (("83.4500E (W of Mainabagar)", 83.4500, "#8c564b"), ("83.4570E (Mainabagar)", 83.4570, "#e377c2"),
                    ("83.4680E (Golpark-Siddhababa)", 83.4680, "#17becf"), ("83.4800E (Butwal-4/6 east)", 83.4800, "#bcbd22")):
    lats = np.linspace(27.675, 27.735, 400)
    ax.plot((lats - 27.675) * KY / 1000, [samp(dems["cop30"], la, lo) for la in lats], label=lab, color=cc)
ax.set_xlabel("km north of 27.675N"); ax.set_ylabel("m (cop30)"); ax.grid(alpha=.3); ax.legend(fontsize=8)
ax.set_title("N-S transects: plain -> Chure (Siwalik) front", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "chure_transects.png"), dpi=110); plt.close(fig)

# ---------- khola beds vs nearby streets ----------
roads = []
for w in ways:
    t = w.get("tags", {})
    if t.get("highway") in ("trunk", "primary", "secondary", "tertiary", "residential", "unclassified", "service", "living_street"):
        roads += [(p["lat"], p["lon"]) for p in w["geometry"] if p]
roads = np.array(roads)
RX = (roads[:, 1] - 83.4620) * KX; RY = (roads[:, 0] - 27.6950) * KY
for w in ways:
    t = w.get("tags", {})
    if t.get("waterway") not in ("stream", "canal", "ditch", "drain") and not (t.get("waterway") == "river" and "Sukhaura" in t.get("name", "")):
        continue
    pts = [(p["lat"], p["lon"]) for p in w["geometry"] if p]
    if not any(27.668 < a < 27.715 and 83.440 < b < 83.485 for a, b in pts):
        continue
    dif = {n: [] for n in NAMES}
    for la, lo in pts:
        x, y = xy(la, lo)
        d = np.hypot(RX - x, RY - y)
        m = (d > 15) & (d < 60)
        if m.sum() < 2:
            continue
        for n in NAMES:
            road_h = np.median([samp(dems[n], a, b) for a, b in roads[m][:12]])
            dif[n].append(samp(dems[n], la, lo) - road_h)
    if not dif["cop30"]:
        continue
    L = sum(math.dist(xy(*a), xy(*b)) for a, b in zip(pts, pts[1:]))
    res["khola"].append({"id": w["id"], "ww": t.get("waterway"), "name": t.get("name"), "int": t.get("intermittent"), "len_m": round(L),
                         "from": [round(pts[0][0], 4), round(pts[0][1], 4)], "to": [round(pts[-1][0], 4), round(pts[-1][1], 4)],
                         "drop_m_cop30": round(samp(dems["cop30"], *pts[0]) - samp(dems["cop30"], *pts[-1]), 1),
                         "bed_minus_street_median": {n: round(float(np.median(v)), 2) for n, v in dif.items() if v}, "n": len(dif["cop30"])})

# ---------- hillshade + overlay ----------
def hillshade(a, az=315, alt=45):
    gy, gx = np.gradient(a, 30.8, 27.4)
    slope = np.pi / 2 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    azr, altr = math.radians(az), math.radians(alt)
    return np.sin(altr) * np.sin(slope) + np.cos(altr) * np.cos(slope) * np.cos(azr - aspect)

a = dems["cop30"]
ext = (TR.c, TR.c + TR.a * a.shape[1], TR.f + TR.e * a.shape[0], TR.f)
for tag, hs_only in (("hillshade_cop30.png", True), ("hillshade_cop30_osm.png", False)):
    fig, ax = plt.subplots(figsize=(13, 11.3))
    ax.imshow(hillshade(a), cmap="gray", extent=ext, vmin=-0.2, vmax=1)
    im = ax.imshow(a, cmap="terrain", alpha=.45, extent=ext, vmin=110, vmax=700)
    cs = ax.contour(np.linspace(ext[0], ext[1], a.shape[1]), np.linspace(ext[3], ext[2], a.shape[0]), a,
                    levels=list(range(110, 200, 5)) + list(range(200, 1200, 25)), colors="k", linewidths=.25, alpha=.5)
    ax.clabel(cs, cs.levels[::4], fontsize=5)
    if not hs_only:
        for w in ways:
            t = w.get("tags", {})
            g = [(p["lon"], p["lat"]) for p in w["geometry"] if p]
            if not g:
                continue
            xs, ys = zip(*g)
            h, ww = t.get("highway"), t.get("waterway")
            if h in ("trunk", "trunk_link"):
                ax.plot(xs, ys, color="#b00", lw=1.6)
            elif h in ("secondary", "tertiary"):
                ax.plot(xs, ys, color="#e07000", lw=.9)
            elif h in ("residential", "unclassified", "living_street", "service"):
                ax.plot(xs, ys, color="#555", lw=.3)
            elif h in ("track", "path", "footway", "steps"):
                ax.plot(xs, ys, color="#777", lw=.25, ls=":")
            if ww in ("river",):
                ax.plot(xs, ys, color="#0050ff", lw=1.4)
            elif ww in ("stream", "canal", "ditch", "drain"):
                ax.plot(xs, ys, color="#2a8cff", lw=.7)
        for nm, la, lo in (("Siddhababa", 27.7211, 83.4693), ("Golpark", 27.7120, 83.4668), ("Sano Fulbari", 27.71143, 83.46121),
                           ("Jitgadhi", 27.70344, 83.45955), ("Tinau bridge", 27.70396, 83.46148), ("Traffic Chowk", 27.7010, 83.4662),
                           ("Mahendra Chowk", 27.69842, 83.46533), ("Bus Park", 27.6943, 83.4644), ("Milan Chowk", 27.6860, 83.4652),
                           ("Horizon Chowk", 27.6795, 83.4649), ("Kalikanagar", 27.6778, 83.4609), ("Devinagar", 27.6775, 83.4543),
                           ("Sukkhanagar", 27.6905, 83.4687), ("Belbas", 27.6854, 83.4185), ("Mainabagar (Kamana bank)", 27.7044, 83.4585),
                           ("Hatbazar Line", 27.70792, 83.46401), ("Deepnagar", 27.6892, 83.4757), ("Jogikuti", 27.6682, 83.4650),
                           ("Manakamana", 27.70133, 83.45283), ("Hill Park", 27.69618, 83.47138), ("Nuwakot / viewpoint", 27.7271, 83.4555)):
            ax.plot(lo, la, "o", ms=3, color="k")
            ax.annotate(nm, (lo, la), xytext=(3, 3), textcoords="offset points", fontsize=7,
                        bbox=dict(boxstyle="round,pad=0.1", fc="white", alpha=.7, lw=0))
        # proposed extent (see extent.md)
        for (s, w_, n, e), c, lab in (((27.664, 83.440, 27.722, 83.486), "#ff00ff", "core 1:1"), ((27.655, 83.412, 27.740, 83.495), "#00aa00", "outer ring")):
            ax.plot([w_, e, e, w_, w_], [s, s, n, n, s], color=c, lw=1.5, ls="--")
            ax.annotate(lab, (w_, n), xytext=(2, -10), textcoords="offset points", color=c, fontsize=8)
    fig.colorbar(im, ax=ax, shrink=.6, label="m a.s.l. (Copernicus GLO-30 DSM)")
    ax.set_title("Butwal - Copernicus GLO-30 hillshade" + ("" if hs_only else " + OSM roads/waterways (ODbL) + proposed extent"), fontsize=10)
    ax.set_aspect(1 / math.cos(math.radians(27.7)))
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3])
    fig.tight_layout(); fig.savefig(os.path.join(OUT, tag), dpi=120); plt.close(fig)

# difference maps
fig, axs = plt.subplots(1, 3, figsize=(18, 6.5))
for ax, n in zip(axs, ["alos", "nasadem", "terrarium"]):
    im = ax.imshow(dems[n] - a, cmap="RdBu_r", vmin=-15, vmax=15, extent=ext)
    ax.set_title(f"{n} - cop30 (m)", fontsize=9); ax.set_aspect(1 / math.cos(math.radians(27.7)))
fig.colorbar(im, ax=axs, shrink=.7)
fig.savefig(os.path.join(OUT, "dem_differences.png"), dpi=100); plt.close(fig)

# ---------- write data ----------
with rasterio.open(os.path.join(OUT, "butwal_cop30_dsm.tif"), "w", driver="GTiff", height=a.shape[0], width=a.shape[1], count=1,
                   dtype="float32", crs=CRS, transform=TR, compress="deflate") as dst:
    dst.write(a, 1)
np.save(os.path.join(OUT, "butwal_cop30_dsm.npy"), a)
np.save(os.path.join(OUT, "butwal_alos_aligned.npy"), dems["alos"])
meta = {"grid": "EPSG:4326, Copernicus GLO-30 native 1 arcsec", "transform_gdal": list(TR.to_gdal()), "shape": list(a.shape),
        "row0_is_north": True, "units": "metres above EGM2008 geoid (cop30)", "sources": {
            "cop30": "Copernicus DEM GLO-30 (c) DLR e.V. 2010-2014 and (c) Airbus 2014-2018, provided under COPERNICUS by the EU and ESA",
            "alos": "ALOS World 3D-30m (AW3D30) (c) JAXA", "nasadem": "NASADEM (NASA JPL), public domain",
            "terrarium": "AWS Terrain Tiles (Mapzen/Tilezen; SRTM-derived here)"}}
json.dump(meta, open(os.path.join(OUT, "butwal_cop30_dsm.meta.json"), "w"), indent=1)
json.dump(res, open(os.path.join(OUT, "elevation_numbers.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res["dem_compare"], indent=0))
print(json.dumps(res["sections"], ensure_ascii=False))
for k, v in res["profiles"].items():
    print(k, v["length_km"], v["start"], v["end"], v["cop30_min"], v["cop30_max"])
print("khola", len(res["khola"]))
print("river polys", len(river_polys))
