"""Clip free DEMs over greater Butwal into dl/<source>/<name>.tif (EPSG:4326, native grid).

Sources (all open, no key):
  cop30   Copernicus GLO-30 DSM (AWS open data, COG)            (c) DLR/Airbus, ESA licence (free use w/ attribution)
  alos    ALOS AW3D30 (JAXA) via Microsoft Planetary Computer     JAXA free licence
  nasadem NASADEM HGT via Microsoft Planetary Computer            public domain
  terrarium AWS terrain tiles z14 (Mapzen/Tilezen mix, SRTM-based here)
Run: .venv/Scripts/python.exe -I fetch_dem.py
"""
import io, json, math, os, urllib.request
import numpy as np
import rasterio
from rasterio.windows import from_bounds
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(HERE, "dl")
S, W, N, E = 27.650, 83.395, 27.750, 83.510
UA = {"User-Agent": "galli-butwal-research/1.0"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()


def clip(href, name, band=1):
    os.makedirs(os.path.join(DL, name), exist_ok=True)
    out = os.path.join(DL, name, name + "_butwal.tif")
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.TIF,.hgt,.zip"):
        with rasterio.open(href) as src:
            win = from_bounds(W, S, E, N, src.transform).round_offsets().round_lengths()
            a = src.read(band, window=win).astype("float32")
            tr = src.window_transform(win)
            prof = dict(driver="GTiff", height=a.shape[0], width=a.shape[1], count=1, dtype="float32",
                        crs=src.crs, transform=tr, compress="deflate")
    with rasterio.open(out, "w", **prof) as dst:
        dst.write(a, 1)
    print(name, a.shape, "min", float(a.min()), "max", float(a.max()), "->", out)


def pc_item_href(collection, asset):
    q = f"https://planetarycomputer.microsoft.com/api/stac/v1/collections/{collection}/items?bbox={W},{S},{E},{N}&limit=5"
    feats = json.loads(get(q))["features"]
    if not feats:
        raise RuntimeError("no items " + collection)
    href = feats[0]["assets"][asset]["href"]
    tok = json.loads(get(f"https://planetarycomputer.microsoft.com/api/sas/v1/token/{collection}"))["token"]
    return "/vsicurl/" + href + "?" + tok, [f["id"] for f in feats]


def terrarium(z=14):
    def tile(lat, lon):
        n = 2 ** z
        x = (lon + 180) / 360 * n
        y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
        return x, y
    x0, y0 = tile(N, W)
    x1, y1 = tile(S, E)
    xs, ys = range(int(x0), int(x1) + 1), range(int(y0), int(y1) + 1)
    mosaic = np.zeros((len(ys) * 256, len(xs) * 256), "float32")
    d = os.path.join(DL, "terrarium")
    os.makedirs(d, exist_ok=True)
    for j, ty in enumerate(ys):
        for i, tx in enumerate(xs):
            p = os.path.join(d, f"{z}_{tx}_{ty}.png")
            if not os.path.exists(p):
                open(p, "wb").write(get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{tx}/{ty}.png"))
            im = np.asarray(Image.open(p).convert("RGB")).astype("float32")
            mosaic[j*256:(j+1)*256, i*256:(i+1)*256] = im[..., 0]*256 + im[..., 1] + im[..., 2]/256 - 32768
    # save as web-mercator GeoTIFF
    def m(lon, lat):
        return lon * 20037508.34 / 180, math.log(math.tan((90 + lat) * math.pi / 360)) * 6378137
    n = 2 ** z
    def tl(tx, ty):
        lon = tx / n * 360 - 180
        lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * ty / n))))
        return m(lon, lat)
    mx0, my0 = tl(xs[0], ys[0])
    mx1, my1 = tl(xs[-1] + 1, ys[-1] + 1)
    from rasterio.transform import from_bounds as fb
    tr = fb(mx0, my1, mx1, my0, mosaic.shape[1], mosaic.shape[0])
    out = os.path.join(d, "terrarium_z%d_butwal.tif" % z)
    with rasterio.open(out, "w", driver="GTiff", height=mosaic.shape[0], width=mosaic.shape[1], count=1,
                       dtype="float32", crs="EPSG:3857", transform=tr, compress="deflate") as dst:
        dst.write(mosaic, 1)
    print("terrarium", mosaic.shape, float(mosaic.min()), float(mosaic.max()), "->", out)


if __name__ == "__main__":
    try:
        clip("/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N27_00_E083_00_DEM/"
             "Copernicus_DSM_COG_10_N27_00_E083_00_DEM.tif", "cop30")
    except Exception as e:
        print("cop30 fail", e)
    for coll, asset, name in (("alos-dem", "data", "alos"), ("nasadem", "elevation", "nasadem")):
        try:
            href, ids = pc_item_href(coll, asset)
            print(coll, ids)
            clip(href, name)
        except Exception as e:
            print(name, "fail", e)
    try:
        terrarium(14)
    except Exception as e:
        print("terrarium fail", e)
