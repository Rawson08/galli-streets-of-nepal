"""Road profile smoothing checks; run with the scoped Butwal python.exe -I.

Synthetic: despike/step/hill/deck/junction rules and the terrain carve on a toy lattice.
Dataset: before/after bump statistics over roads.geojson (writes the Data/road_profile.json cache) and a
terrain-carve check on windows of the current landscape lattice around the worst raw bumps (in memory only;
butwal_height.r16 is read, never written). Writes only <out>/checks.json and a test copy of the profile cache (<out>/road_profile.json); <out> is
Data/road_profile_check, or GALLI_CHECK_OUT (use a scratch dir while a UE build reads Data). The real
Data/road_profile.json cache is never written by this test.
  --synthetic-only   skip the dataset checks
"""
import sys
sys.dont_write_bytecode = True
sys.stdout.reconfigure(line_buffering=True)
import importlib.util
import json
import os
from pathlib import Path
import time

import numpy as np
import shapely

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("GALLI_CHECK_OUT") or HERE.parent / "Data" / "road_profile_check")
BUMP_M = 0.8
GRADE = 0.15


def load(name):
    if name in sys.modules:
        return sys.modules[name]
    sys.path.insert(0, str(HERE))
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def feature(pid, cls, xyz, rule="sampled carved heightfield", bridge=False, width=5.):
    return {"properties": {"part_id": pid, "class": cls, "z_rule": rule, "bridge": bridge, "layer": 0,
                           "carriageway_width_m": width, "kerb_to_kerb_section_width_m": width,
                           "footpath_widths_m": [0, 0], "centreline_local_m": np.asarray(xyz, float).tolist()}}


def profile_metrics(xyz, limits=None, min_seg=0.5):
    """The project's statistic: max point-to-point |grade| and max single-vertex bump (vs. neighbour chord)."""
    a = np.asarray(xyz, float)
    keep = [0]
    for i in range(1, len(a)):
        if np.linalg.norm(a[i, :2] - a[keep[-1], :2]) >= min_seg:
            keep.append(i)
    if len(a) > 1 and keep[-1] != len(a) - 1:
        keep[-1] = len(a) - 1
    a = a[keep]
    if len(a) < 3:
        return 0., 0., -1.
    ds = np.linalg.norm(np.diff(a[:, :2], axis=0), axis=1)
    g = np.abs(np.diff(a[:, 2])) / ds
    s = np.r_[0, np.cumsum(ds)]
    t = (s[1:-1] - s[:-2]) / (s[2:] - s[:-2])
    bump = np.abs(a[1:-1, 2] - (a[:-2, 2] * (1 - t) + a[2:, 2] * t))
    over = (g - limits(a[:, :2])).max() if limits is not None else -1.
    return float(g.max()), float(bump.max()), float(over)


def synthetic_checks(rp):
    s = np.arange(0., 601., 2.)

    def trend(xy, tangent):  # an 18% hill rising north everywhere
        return np.abs(tangent[:, 1] * .18)
    hill = np.c_[np.zeros_like(s), s, 100 + .18 * s]
    flat_z = 500 + .02 * s
    flat_z[150] += 2.0                      # 2 m spike (one vertex)
    flat_z[s >= 400] += 3.0                 # 3 m step
    flat = np.c_[s + 1000, np.zeros_like(s), flat_z]
    # Deck from (3000,0) to (3040,0); approach road continues east, with a 1.5 m spike 6 m from the abutment.
    deck = np.c_[np.arange(3000., 3041., 2.), np.zeros(21), np.full(21, 210.)]
    appr_s = np.arange(0., 201., 2.)
    appr = np.c_[3040 + appr_s, np.zeros_like(appr_s), 209.5 + .01 * appr_s]
    appr[3, 2] += 1.5
    # Two roads crossing at a shared vertex (5000, 0) whose source z disagree by 1 m.
    e_s = np.arange(-100., 101., 2.)
    road_e = np.c_[5000 + e_s, np.zeros_like(e_s), 300 + .01 * e_s]
    road_f = np.c_[np.full_like(e_s, 5000), e_s, 300 + .01 * e_s]
    road_f[50, 2] += 1.0
    feats = [feature("hill", "residential", hill), feature("flat", "residential", flat),
             feature("deck", "secondary", deck, rule="deck over void", bridge=True),
             feature("appr", "secondary", appr), feature("e", "tertiary", road_e), feature("f", "residential", road_f)]
    zs, stats = rp.build_profile(feats, trend=trend)
    z = dict(zip([f["properties"]["part_id"] for f in feats], zs))
    assert np.max(np.abs(z["hill"] - hill[:, 2])) < .02, "real 18% hill must keep its grade"
    g, b, _ = profile_metrics(np.c_[hill[:, :2], z["hill"]])
    assert g > .17, g
    g, b, over = profile_metrics(np.c_[flat[:, :2], z["flat"]],
                                 lambda xy: np.full(len(xy) - 1, rp.max_grade("residential")))
    assert b < .3 and over < 1e-6, ("spike/step not removed", g, b, over)
    assert abs(z["flat"][0] - flat_z[0]) < .05 and abs(z["flat"][-1] - flat_z[-1]) < .05
    assert np.array_equal(z["deck"], deck[:, 2]), "deck over void must be untouched"
    assert z["appr"][0] == deck[-1, 2], "abutment node must keep the deck z"
    g, b, _ = profile_metrics(np.c_[appr[:, :2], z["appr"]])
    assert b < .3 and g <= .08 + 1e-6, ("approach spike", g, b)
    assert z["e"][50] == z["f"][50], "shared junction vertex must have one z"
    for key in ("e", "f"):
        g, b, _ = profile_metrics(np.c_[(road_e if key == "e" else road_f)[:, :2], z[key]])
        assert b < .3, (key, b)
    assert stats["infeasible_nodes"] == 0
    # apply_profile swaps z for ground parts only.
    copy = json.loads(json.dumps(feats))
    profile = {"parts": {f["properties"]["part_id"]: zz.tolist() for f, zz in zip(feats, zs)}}
    assert rp.apply_profile(copy, profile, overrides={}) == 5
    assert copy[2]["properties"]["centreline_local_m"] == feats[2]["properties"]["centreline_local_m"]

    # Carve: toy lattice, east-west road at north 100 (width 6 -> half 3) with z 50; culvert at north 40.
    rows = cols = 200
    north_max, east_min = 199., 0.
    yy, xx = np.mgrid[0:rows, 0:cols]
    ter = 40 + .05 * xx + .3 * np.sin(yy / 7.)
    ter0 = ter.copy()
    road = np.c_[np.arange(20., 181., 2.), np.full(81, 100.), np.full(81, 49.)]
    culvert = np.c_[np.arange(20., 181., 2.), np.full(81, 40.), np.full(81, 99.)]
    feats = [feature("road", "residential", road, width=6.),
             feature("culv", "residential", culvert, rule="deck over void", width=6.)]
    profile = {"parts": {"road": np.full(81, 50.).tolist(), "culv": culvert[:, 2].tolist()}}
    # A canal beside the road (east 150-160, north 103-110) and a riverbed from east 170: neither is filled,
    # except under the road's own centreline when that runs in the water (east >= 175, a ford/riverbed track).
    canal = shapely.box(150, 103, 160, 110)
    river = shapely.box(170, 0, 199, 199).difference(shapely.box(170, 99, 175, 101))
    river = shapely.union_all([river, shapely.box(175, 99, 199, 101)])
    stats = rp.carve_terrain(ter, north_max, east_min, feats, profile, block=64, water=shapely.union_all([river, canal]),
                             overrides={})
    r_road = int(north_max - 100)
    assert np.allclose(ter[r_road - 2:r_road + 3, 25:150], 50.), "terrain under the road = smoothed z"
    assert np.array_equal(ter[r_road - 9:r_road - 3, 151:160], ter0[r_road - 9:r_road - 3, 151:160]), "canal kept"
    assert np.array_equal(ter[r_road - 3:r_road - 1, 171:174], ter0[r_road - 3:r_road - 1, 171:174]), "bank road kept off the bed"
    assert np.allclose(ter[r_road, 176:180], 50.), "ford: bed carved under a road inside the river"
    assert np.allclose(ter[r_road - 10:r_road - 9, 30:150], ter0[r_road - 10:r_road - 9, 30:150]), "blend ends at half+skirt+5"
    assert np.allclose(ter[r_road - 5, 30:150] - ter0[r_road - 5, 30:150], 1 - rp._smoothstep((5 - 3 - rp.SKIRT_M) / rp.BLEND_M)), "only the change fades"
    assert np.allclose(ter[r_road + 9:r_road + 10, 30:170], ter0[r_road + 9:r_road + 10, 30:170])  # half 3 + skirt 1 + blend 5
    r_c = int(north_max - 40)
    assert np.array_equal(ter[r_c - 5:r_c + 6], ter0[r_c - 5:r_c + 6]), "culvert corridor untouched"
    assert stats["changed_vertices"] > 0
    # Regression (2026-10-13): a duplicated source vertex (2e-6 m apart, z differing by 3 m) gave a ~1e6 seed
    # slope and a 36 km spike, which wrecked the 16-bit landscape range. Also: a 20 m divided carriageway with a
    # 5 m lane 6 m from its centreline, where the lane's centreline is nearer but the pixel is inside the carriageway.
    ter = np.full((rows, cols), 60.)
    wide = np.c_[np.arange(20., 181., 2.), np.full(81, 100.), np.full(81, 50.)]
    lane = np.c_[np.arange(20., 181., 2.), np.full(81, 106.), np.full(81, 50.)]
    dup = np.c_[[30., 30. + 2e-6, 60.], [60., 60., 60.], [50., 47., 50.]]
    feats = [feature("wide", "trunk", wide, width=20.), feature("lane", "residential", lane, width=5.),
             feature("dup", "residential", dup)]
    profile = {"parts": {"wide": wide[:, 2].tolist(), "lane": lane[:, 2].tolist(), "dup": [50., 50., 50.]}}
    stats = rp.carve_terrain(ter, north_max, east_min, feats, profile, block=64, water=shapely.Polygon(), overrides={})
    assert stats["max_change_m"] < 10.01, stats
    r_road = int(north_max - 100)
    assert np.allclose(ter[r_road - 10:r_road + 11, 30:170], 50.), "all of the carriageway (and lane) flattened"
    print("synthetic: hill kept, spike/step removed, deck/abutment pinned, junction shared, carve ok", flush=True)


def overpass_synthetic(rp):
    """Upper road west-east at z 100 over a lower road (two parts meeting it from north and south)."""
    s = np.arange(0., 201., 2.)
    upper = np.c_[s, np.full_like(s, 100.), np.full_like(s, 100.)]
    north = np.c_[np.full(51, 100.), np.arange(200., 99., -2.), np.linspace(101., 100., 51)]
    south = np.c_[np.full(51, 100.), np.arange(0., 101., 2.), np.linspace(99., 100., 51)]
    feats = [feature("up", "trunk", upper, width=8.), feature("ln", "residential", north),
             feature("ls", "residential", south)]
    ov = {"overpasses": [{"id": "ov", "upper_part": "up", "lower_parts": ["ln", "ls"], "deck_span_m": 12.,
                          "clearance_m": 3.5, "deck_thickness_m": 1., "retaining_walls": True, "cut_margin_m": .5,
                          "cut_extent_m": 40.}]}
    assert rp.apply_level_overrides(feats, ov) == ["ov"]
    assert rp.apply_level_overrides(feats, ov) == ["ov"] and len(feats) == 5, "idempotent"
    ids = [f["properties"]["part_id"] for f in feats]
    assert ids[:3] == ["up", "up~overpass", "up~east"], ids
    deck = feats[1]["properties"]
    assert deck["bridge"] and deck["z_rule"] == "deck over void"
    assert np.allclose(np.asarray(deck["centreline_local_m"])[[0, -1], 0], [94., 106.])
    zs, stats = rp.build_profile(feats, trend=lambda xy, t: np.zeros(len(xy)))
    z = dict(zip(ids, zs))
    assert np.allclose(z["up~overpass"], 100.), "deck pinned at the source highway z"
    assert abs(z["ln"][-1] - 95.5) < 1e-6 and abs(z["ls"][-1] - 95.5) < 1e-6, "lower road continuous under the deck"
    for k in ("ln", "ls"):
        cl = np.asarray(feats[ids.index(k)]["properties"]["centreline_local_m"])
        g, b, _ = profile_metrics(np.c_[cl[:, :2], z[k]])
        assert g <= .15 + 1e-6, (k, g)
    assert np.allclose(z["up"][-1], 100.) and np.allclose(z["up~east"][0], 100.), "upper approaches stay at grade"
    # Shortest ramp: natural profile until it must drop at the 15 % limit (4.5 m -> 30 m), not a long gentle slope.
    north_cl = np.asarray(feats[ids.index("ln")]["properties"]["centreline_local_m"])
    far = np.hypot(north_cl[:, 0] - 100, north_cl[:, 1] - 100) > 34
    assert np.allclose(z["ln"][far], north_cl[far, 2], atol=.02), "untouched beyond the ramp"
    assert abs(z["ln"][-6] - (95.5 + .15 * 8)) < .02, z["ln"][-6]  # pins at 0 and 2 m (within JOIN_M)
    # Carve: flat 100 m terrain; trench under the lower road, embankment kept under the deck beside it.
    ter = np.full((201, 201), 100.)
    profile = {"parts": {i: zz.tolist() for i, zz in zip(ids, zs)}}
    rp.carve_terrain(ter, 200., 0., feats, profile, block=64, water=shapely.Polygon(), overrides=ov,
                     fp=shapely.Polygon())
    assert abs(ter[100, 100] - 95.5) < .05, ter[100, 100]
    assert abs(ter[100, 90] - 100.) < .05 and abs(ter[100, 110] - 100.) < .05, "highway ends keep their level"
    # Retaining-wall cut: lane width 5 -> corridor half 2.5 + max(0.5, 1 m lattice) = 3.5 m; vertical sides.
    assert np.allclose(ter[110, 97:104], ter[110, 100], atol=.05) and ter[110, 100] < 97., ter[110, 95:106]
    assert np.allclose(ter[110, [95, 105]], 100.), "terrain beside the cut untouched (vertical wall)"
    import make_cut_walls
    runs = make_cut_walls.wall_runs(np.c_[north_cl[:, :2], z["ln"]], 2.6, 4.5, lambda x, y: np.full(len(x), 100.), .5)
    assert len(runs) == 2 and all(len(r) > 20 for _, r in runs), [len(r) for _, r in runs]
    assert all(top - floor > .5 for _, r in runs for _, floor, top, _b, _f in r)
    # A footprint 4 m east of the lane (n 110-125, in the deep part): the east wall stops 1 m short of it (open strip); none where it would be thin.
    house = shapely.box(104., 110., 120., 125.)
    runs = make_cut_walls.wall_runs(np.c_[north_cl[:, :2], z["ln"]], 2.6, 4.5, lambda x, y: np.full(len(x), 100.), .5,
                                    fp=house, strip=1.)
    east = [pt for side, r in runs for pt in r if pt[0][0] > 100 and 111 <= pt[0][1] <= 124]
    assert east and all(abs(b - 3.0) < 1e-6 for *_x, b, _f in east), east[:2]
    halves = rp.cut_halves(feats[ids.index("ln")]["properties"], shapely.box(103., 110., 120., 125.))
    near = np.abs(north_cl[:, 1] - 117.5) < 6
    assert np.allclose(halves, 3.5), halves  # never below road + 1 m lattice step (= cut_half at 0.5 m margin)
    halves = rp.cut_halves(dict(feats[ids.index("ln")]["properties"], _cut_wall_margin_m=3.), shapely.box(103., 110., 120., 125.))
    assert np.allclose(halves[near], 3.5) and np.allclose(halves[~near & (north_cl[:, 1] > 180)], 5.5), halves
    print("synthetic: overpass split/pins/continuous lower road/trench ok", flush=True)


def medians_patches_synthetic():
    import make_medians
    import ground_patches
    left = np.c_[np.full(101, 0.), np.arange(0., 101.), np.zeros(101)]
    right = np.c_[np.full(101, 14.), np.arange(100., -1., -1.), np.zeros(101)]
    entry = {"from_en": [7, 10], "to_en": [7, 90], "gaps": [{"from_en": [7, 40], "to_en": [7, 50]}]}
    runs = make_medians.segments(entry, left, right)
    assert len(runs) == 2 and np.allclose(runs[0][:, 0], 7.)
    assert runs[0][0, 1] >= 10 and runs[0][-1, 1] <= 40 and runs[1][0, 1] >= 50 and runs[1][-1, 1] <= 90
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "gp.json")
        json.dump({"patches": [{"id": "a", "slot": "Road", "polygon_local_m": [[0, 0], [10, 0], [10, 10], [0, 10]]},
                               {"id": "b", "slot": "Track", "circle": {"east": 50, "north": 50, "radius_m": 3},
                                "no_vegetation": False}]}, open(path, "w"))
        mask = ground_patches.vegetation_mask(path)
        assert abs(mask.area - 100) < 1e-6

        class Ter:
            def z(self, x, y):
                return 10 + .1 * np.asarray(x)

        class Tile:
            def __init__(self):
                self.pos, self.tri = [], []

            def vert(self, p, n, uv):
                self.pos.append(p)
                return len(self.pos) - 1

            def add_tri(self, a, b, c, slot):
                self.tri.append((a, b, c, slot))

        from collections import defaultdict

        class Host:
            SLOT = {"Road": 0, "Track": 2}
            tiles = defaultdict(Tile)

            @staticmethod
            def tile_of(e, n):
                return (0, 0)
        exclude = shapely.box(0, 0, 10, 4)
        ground_patches.emit(Host, Ter(), exclude, path)
        tile = Host.tiles[(0, 0)]
        pos = np.asarray(tile.pos)
        assert np.allclose(pos[:, 2], 10 + .1 * pos[:, 0] + ground_patches.DEFAULT_LIFT_M), "draped over terrain"
        road = [t for t in tile.tri if t[3] == "Road"]
        def tri_area(a, b, c):
            u, v = pos[b, :2] - pos[a, :2], pos[c, :2] - pos[a, :2]
            return abs(u[0] * v[1] - u[1] * v[0]) / 2
        area = sum(tri_area(a, b, c) for a, b, c, _ in road)
        assert abs(area - 60) < 1e-6, area  # 100 m2 minus the 40 m2 road cut-out
        assert all(pos[[a, b, c], 1].min() >= 4 - 1e-9 for a, b, c, _ in road)
    print("synthetic: median gaps, ground patch drape/cut-out/vegetation mask ok", flush=True)


def embankment_synthetic(rp):
    """Highway W-E at z 100 over a neighbourhood the DEM smears to ~100 (low area x 0..300, y -150..150), plus a
    side street rising to y 400 (real higher ground) and a canal: low area -> 95.5, highway/canal/high ground kept."""
    s = np.arange(0., 401., 2.)
    hw = np.c_[s - 50., np.zeros_like(s), np.full_like(s, 100.)]
    y = np.arange(-150., 401., 2.)
    side = np.c_[np.full_like(y, 150.), y, np.where(y < 150, 100.3, 100.3 + (y - 150) * .06)]
    side2 = np.c_[np.full_like(y, 60.), y, np.where(y < 150, 99.8, 99.8 + (y - 150) * .06)]
    feats = [feature("hw", "trunk", hw, width=8.), feature("s1", "residential", side), feature("s2", "residential", side2)]
    ov = {"embankments": [{"id": "e", "highway_parts": ["hw"], "low_area_polygon_local_m":
                           [[0, -150], [300, -150], [300, 150], [0, 150]], "drop_m": 4.5, "side_slope_h_per_v": 1.5,
                           "boundary_blend_m": 40., "level_tolerance_m": 1.5, "level_fade_m": 8.}]}
    before = json.loads(json.dumps(feats))
    assert rp.apply_level_overrides(feats, ov) == ["e"] and rp.apply_level_overrides(feats, ov) == ["e"]
    z1 = np.asarray(feats[1]["properties"]["centreline_local_m"])[:, 2]
    assert np.array_equal(np.asarray(feats[0]["properties"]["centreline_local_m"]),
                          np.asarray(before[0]["properties"]["centreline_local_m"])), "highway kept"
    far = (np.abs(y) > 20) & (y < 100)
    assert np.all(np.abs(z1[far] - 95.5) < .25), z1[far]  # neighbourhood at highway - drop (local relief kept)
    j = np.argmin(np.abs(y))
    assert abs(z1[j] - 100.3) < .01, z1[j]  # junction with the highway stays at highway level (fill ramp)
    assert np.allclose(z1[y > 330], side[y > 330, 2], atol=.02), "real higher ground (> highway + 9.5 m) kept"
    zs, _ = rp.build_profile(feats, trend=lambda xy, tg: np.zeros(len(xy)))
    assert np.allclose(zs[0], 100.), "embankment highway pinned (load_profile pins it at its own smoothed z)"
    emb = rp.embankments(feats, ov)[0]
    ter = np.full((601, 501), 100.)
    north_max, east_min = 400., -100.
    canal = shapely.box(180, -80, 190, 80)
    ter[int(north_max - 80):int(north_max + 81), int(180 - east_min):int(191 - east_min)] = 97.
    ter0 = ter.copy()
    house = shapely.box(120, -16, 135, -8)  # inside the fill side slope (half 4 + 1 + 6.75 m)
    rp.lower_terrain(ter, north_max, east_min, [emb], water=canal, fp=house)
    r = lambda n: int(north_max - n)
    c = lambda e: int(e - east_min)
    assert abs(ter[r(-60), c(100)] - 95.5) < .3 and abs(ter[r(0), c(100)] - 100.) < 1e-9, "fill: highway kept, low area lowered"
    assert 95.5 < ter[r(-8), c(100)] < 100., "side slope beside the highway"
    assert np.all(ter[r(-15):r(-9) + 1, c(121):c(134)] < 96.), "a house in the slope keeps the low ground under it"
    assert np.array_equal(ter[r(-60), c(181):c(190)], ter0[r(-60), c(181):c(190)]), "canal untouched"
    assert ter[r(-60), c(178)] >= 97.3 - 1e-6, "bank never below the adjacent bed + 0.3 m"
    assert np.allclose(ter[r(-60), c(-80)], 100.), "outside the low area + blend unchanged"
    # Playtest-style undulating target: dz -1 m at x 60 falling from 0 at x 150 (ref), floor at target - 0.5 m,
    # max drop 5 m, lowering fading over 100 m west of the fill's west end (x -50).
    feats = json.loads(json.dumps(before))
    ov2 = json.loads(json.dumps(ov))
    ov2["embankments"][0].update(id="e2", dip_allowance_m=.5, west_taper_m=100.,
                                 target_profile={"ref_en": [150, 0], "max_drop_m": 5.,
                                                 "points": [{"en": [60, 0], "dz_m": -1.}, {"en": [150, 0], "dz_m": 0.}]})
    assert rp.apply_level_overrides(feats, ov2) == ["e2"]
    z1 = np.asarray(feats[1]["properties"]["centreline_local_m"])[:, 2]
    z2 = np.asarray(feats[2]["properties"]["centreline_local_m"])[:, 2]
    assert np.all(np.abs(z1[far] - 95.5) < .25), z1[far]  # x 150: ref target 95.5
    assert np.all(np.abs(z2[far] - 95.0) < .3), z2[far]  # x 60: target 94.5 capped at highway - max_drop = 95
    e2 = rp.embankments(feats, ov2)[0]
    T, d0 = e2.target(np.array([150., 60., -200.]), np.zeros(3))
    assert np.allclose(T[:2], [95.5, 95.0]) and np.all(d0 <= 5. + 1e-9)  # x 60: 94.5 capped by max_drop 5 m
    assert e2.delta([-200.], [-60.])[0] == 0., "lowering faded out west of the fill"
    # Same-name road beyond the fill (keep_road_names) inside the low area: never lowered, held, side slopes kept.
    feats = json.loads(json.dumps(before))
    beyond = np.c_[np.arange(-50., 351., 2.), np.full(201, -100.), np.full(201, 100.2)]
    feats.append(feature("hw_w", "trunk", beyond, width=8.))
    for f in feats:
        if f["properties"]["part_id"] in ("hw", "hw_w"):
            f["properties"]["name"] = "Test Highway"
    ov3 = json.loads(json.dumps(ov))
    ov3["embankments"][0].update(id="e3", keep_road_names=["Test Highway"], highway_max_grade=.05)
    rp.apply_level_overrides(feats, ov3)
    kept = next(f["properties"] for f in feats if f["properties"]["part_id"] == "hw_w")
    assert np.allclose(np.asarray(kept["centreline_local_m"])[:, 2], 100.2) and kept.get("_embankment") == "e3"
    assert next(f["properties"] for f in feats if f["properties"]["part_id"] == "hw")["_max_grade"] == .05
    e3 = rp.embankments(feats, ov3)[0]
    assert e3.delta([100.], [-100.])[0] == 0. and e3.delta([100.], [-120.])[0] > 1., "side slope along the kept road"
    print("synthetic: embankment fill (highway kept, low area -> highway - 4.5 m, side slope, canal/high ground kept;"
          " undulating target, floor, max drop, west taper; same-road parts kept, highway grade cap)", flush=True)


def carriageway_pair_synthetic(rp):
    """Two one-way carriageways 14 m apart whose source z differs by 1 m (and a side street lifting one of them):
    after pairing they differ by at most 1 % of the gap; the side street meets the coupled carriageway node."""
    n = np.arange(0., 401., 2.)
    a = np.c_[np.zeros_like(n), n, 100. + .01 * n]
    b = np.c_[np.full_like(n, 14.), n[::-1], 101. + .01 * n[::-1]]
    side = np.c_[np.arange(14., 115., 2.), np.full(51, 200.), np.full(51, 103.)]
    feats = [feature("a", "trunk", a, width=8.), feature("b", "trunk", b, width=8.), feature("s", "residential", side)]
    ov = {"carriageway_pairs": [{"id": "p", "parts": ["a", "b"], "max_cross_fall": .01, "pair_gap_m": 20.}]}
    assert rp.apply_level_overrides(feats, ov) == ["p"] and rp.apply_level_overrides(feats, ov) == ["p"]
    zs, _ = rp.build_profile(feats, trend=lambda xy, tg: np.zeros(len(xy)))
    za, zb = zs[0], zs[1][::-1]
    assert np.all(np.abs(za - zb) <= .14 + 1e-6), np.abs(za - zb).max()
    i = int(np.argmin(np.abs(b[:, 1] - 200.)))
    assert abs(zs[2][0] - zs[1][i]) < 1e-9, "side street meets the coupled carriageway node"
    print("synthetic: divided-road carriageway pair levelled (<= 1 % cross-fall), side street follows", flush=True)

def local_blends_synthetic(rp):
    """'local_blends' entries: a shoulder only on the listed ramp (not on an identical side road), portal_wing lookups."""
    north_max, east_min = 200., 0.
    hw = np.c_[np.arange(0., 201., 2.), np.full(101, 100.), np.full(101, 50.)]
    y = np.arange(100., 181., 2.)
    ramp = np.c_[np.full_like(y, 120.), y, 50. - .05 * (y - 100.)]
    plain = np.c_[np.full_like(y, 40.), y, 50. - .05 * (y - 100.)]
    feats = [feature("hw", "trunk", hw, width=8.), feature("ramp", "residential", ramp),
             feature("plain", "residential", plain)]
    profile = {"parts": {"hw": hw[:, 2].tolist(), "ramp": ramp[:, 2].tolist(), "plain": plain[:, 2].tolist()}}
    ov = {"local_blends": [{"id": "s", "kind": "shoulder", "part_id": "ramp", "location_local_m": [120., 100.],
                            "radius_m": 60., "width_m": 5., "side_slope_h_per_v": 1.5, "estimate": True},
                           {"id": "w", "kind": "portal_wing", "part_ids": ["lo"], "wall_min_cut_m": .3,
                            "cap_grades_to_terrain": True, "estimate": True}]}
    ter = np.full((201, 201), 50.)  # ground left at highway level beside the descending ramps: the QA44 wedge
    rp.carve_terrain(ter, north_max, east_min, json.loads(json.dumps(feats)), profile, block=64,
                     water=shapely.Polygon(), overrides=ov)
    r = int(north_max - 140)  # ramp z 48 here
    assert np.allclose(ter[r, 120 - 7:120 + 8], 48., atol=.06), ter[r, 110:131]  # 2.5 m lane + 5 m flat shoulders
    for dx in (9, 10, 12):
        assert ter[r, 120 + dx] <= 48. + (dx - 7.5) / 1.5 + .06, (dx, ter[r, 120 + dx])  # wrapped at 1.5H:1V
    assert ter[r, 40 + 7] > 49.9, "side road without an entry keeps its surroundings (no universal shoulder)"
    assert rp.wall_min_cut("lo", ov) == .3 and rp.wall_min_cut("other", ov) == rp.WALL_MIN_CUT_M
    assert rp.portal_cap_grades("lo", ov) and not rp.portal_cap_grades("other", ov)
    print("synthetic: local_blends shoulder on the listed ramp only; portal_wing min cut / cap grading lookup ok",
          flush=True)



def straight_passage_synthetic(rp):
    """Two OSM ways meeting under a deck with a kink and a lateral jog -> one straight axis, joined ends, constant
    width; blends back to the source lines; idempotent; walls straight and parallel."""
    import make_cut_walls
    y1 = np.arange(100., 39., -2.)
    north = np.c_[np.where(y1 > 70, 3., 3. - (70 - y1) * .3), y1, np.full_like(y1, 50.)]  # bends to (-6, 40)
    y2 = np.arange(-40., 39.5, 2.)
    south = np.c_[np.full_like(y2, -1.), np.r_[y2[:-1], 38.8], np.full_like(y2, 50.)]
    feats = [feature("n", "residential", north, width=3.5), feature("s", "residential", south, width=5.)]
    raw = json.loads(json.dumps(feats))
    ov = {"straight_passages": [{"id": "sp", "parts": ["n", "s"], "axis_from": [0., 60.], "axis_to": [0., 20.],
                                 "blend_m": 10., "width_m": 5.}]}
    assert rp.apply_level_overrides(feats, ov) == ["sp"] and rp.apply_level_overrides(feats, ov) == ["sp"]
    cl = {f["properties"]["part_id"]: np.asarray(f["properties"]["centreline_local_m"]) for f in feats}
    for pid, c in cl.items():
        on = (c[:, 1] >= 20) & (c[:, 1] <= 60)
        assert np.abs(c[on, 0]).max() < 1e-9, (pid, c[on])  # straight run on the axis
        src = np.asarray([f["properties"]["centreline_local_m"] for f in raw if f["properties"]["part_id"] == pid][0])
        far = (src[:, 1] > 71) | (src[:, 1] < 9)
        assert np.allclose(c[far], src[far]), pid  # back on the OSM line beyond the blend
        assert np.array_equal(c[:, 2], src[:, 2]), "z untouched"
    assert np.allclose(cl["n"][-1, :2], cl["s"][-1, :2]), "the two ways share one end point under the deck"
    pn = feats[0]["properties"]
    on = (cl["n"][:, 1] >= 20) & (cl["n"][:, 1] <= 60)
    assert np.all(rp.passage_widths(pn)[on] == 5.)
    assert np.allclose(rp.cut_halves(pn, shapely.Polygon())[on], rp.cut_half(feats[1]["properties"])), \
        "constant cut width through the passage"
    assert abs(shapely.Polygon(pn["_passage_polygon_local_m"]).area - 5. * 40.) < 1e-6
    face = np.where(np.isnan(rp.passage_widths(pn)), 3.5, rp.passage_widths(pn)) / 2 + make_cut_walls.FACE_GAP_M
    offs = []
    for side, run in make_cut_walls.wall_runs(cl["n"], face, face + 1., lambda x, y: np.full(len(x), 60.), .3):
        offs += [r[0][0] for r in run if 21 <= r[0][1] <= 59]
    offs = np.abs(offs)
    assert len(offs) and np.allclose(offs, 2.5 + make_cut_walls.FACE_GAP_M, atol=1e-6), "walls straight + parallel"
    print("synthetic: straight passage (kinked ways -> one axis, joined, constant width, blends, straight walls)",
          flush=True)


def stairs_synthetic(rp):
    """A stair up a 4.5 m fill: perpendicular to the highway, ends at its edge, risers/treads as set, terrain cut."""
    hw = np.c_[np.arange(-50., 51., 2.), np.zeros(51), np.full(51, 104.5)]
    path = np.c_[np.arange(30., -0.5, -2.), np.full(16, 13.5), np.full(16, 100.)]
    feats = [feature("hw", "trunk", hw, width=7.5), feature("pth", "path", path, width=1.8)]
    ov = {"stairs": [{"id": "st", "near_local_m": [0., 13.5], "connects_part": "pth", "highway_part": "hw",
                      "width_m": 1.8, "riser_m": .175, "tread_m": .28, "landing_bottom_m": 0., "landing_top_m": 1.}]}
    st = rp.stairs(feats, ov)[0]
    assert np.allclose(st["u"], [0., -1.]) and np.isclose(st["p0"][1] - st["length"], 3.75), "up to the highway edge"
    assert st["n"] == 26 and abs(st["riser"] - 4.5 / 26) < 1e-9 and st["riser"] <= .18
    s = np.linspace(0, st["length"], 400)
    z = rp.stair_z(st, s)
    assert np.all(np.diff(z) >= 0) and np.isclose(z[0], st["z_bottom"] + st["riser"]) and np.isclose(z[-1], st["z_top"])  # no bottom landing: first tread
    assert np.isclose(st["z_top"] - st["z_bottom"], 4.5)
    ter = np.full((41, 41), 104.5)  # rows: north 20 .. -20, cols east -20 .. 20
    rp.cut_stairs(ter, 20., -20., feats, ov)
    r = lambda n: int(20 - n)
    assert ter[r(8), 20] <= rp.stair_z(st, st["p0"][1] - 8) - .3 + 1e-9 and ter[r(8), 0] == 104.5
    print("synthetic: embankment stairs (perpendicular, top at the highway edge, 26 x 0.173 m risers, cut) ok",
          flush=True)
    # Dogleg (max_flight_risers): a 9.5 m fill -> equal flights <= 16 risers, 180-degree turn landings, inside x <= 0
    hw2 = np.c_[np.arange(-50., 51., 2.), np.zeros(51), np.full(51, 109.5)]
    path2 = np.c_[np.arange(30., -0.5, -2.), np.full(16, 21.5), np.full(16, 100.)]
    feats2 = [feature("hw", "trunk", hw2, width=7.5), feature("pth", "path", path2, width=1.8)]
    ov2 = {"stairs": [{"id": "dg", "near_local_m": [0., 21.5], "connects_part": "pth", "highway_part": "hw",
                       "width_m": 1.8, "riser_m": .17, "tread_m": .28, "landing_bottom_m": 1.2, "landing_top_m": 1.,
                       "max_flight_risers": 16}]}
    dg = rp.stairs(feats2, ov2, avoid=shapely.Polygon())[0]
    assert dg["flights"] >= 4 and dg["flight_risers"] <= 16 and dg["riser"] <= .18, (dg["flights"], dg["flight_risers"])
    assert np.isclose(dg["n"] * dg["riser"], 9.5) and np.isclose(dg["z_top"] - dg["z_bottom"], 9.5)
    P = dg["pieces"]
    assert max(p[1] for p in P) <= 1e-9 and min(p[0] for p in P) >= -dg["length"] - 1e-9, "inside the straight length"
    zs = sorted({round(p[4], 6) for p in P})
    assert np.allclose(np.diff(zs), dg["riser"]), "one walking level per riser"
    turns = [p for p in P if p[6] == "turn"]
    assert len(turns) == dg["flights"] - 1 and all(1.2 <= p[3] - p[2] <= 1.5 + 1e-9 for p in turns)
    for p in turns:  # each turn landing joins the flight below and the flight above, in two different rows
        rows = {q[5] for q in P if q[6] == "tread" and abs(abs(q[4] - p[4]) - dg["riser"]) < 1e-6
                and q[0] < p[1] and q[1] > p[0] and (abs(q[2] - p[3]) < 1e-6 or abs(q[3] - p[2]) < 1e-6)}
        assert len(rows) == 2, rows
    ter2 = np.full((61, 61), 100.)  # rows: north 40 .. -20, cols east -30 .. 30
    rp.cut_stairs(ter2, 40., -30., feats2, ov2, avoid=shapely.Polygon())
    E, N = np.meshgrid(np.arange(-30., 31.), 40. - np.arange(61.))
    zmin, _, d, _, _ = rp.dogleg_z(dg, E, N)
    under = d == 0.
    assert under.sum() > 20 and np.all(ter2[under] <= zmin[under] - .3 + 1e-9), "terrain below every walking block"
    print(f"synthetic: dogleg stairs ({dg['flights']} flights x {dg['flight_risers']} risers of {dg['riser']:.3f} m, "
          f"{len(turns)} turn landings, footprint {dg['extent'][0]:.1f} x {dg['extent'][1]:.1f} m, cut) ok", flush=True)


def median_plants_synthetic():
    """Median plants: inside the run minus end_clear_m, 3-6 m apart (gaps allowed), 0.6-1.4 m, crown fits the fences."""
    import make_medians as md
    cfg = dict(md.PLANT_DEFAULTS)
    xy = np.c_[np.linspace(0., 200., 201), np.zeros(201)]
    for w in (1.0, 1.4, 2.2):
        recs = md.scatter_plants(f"t{w}", xy, w, np.full(201, 100.2), cfg, .1)
        a = np.asarray(recs)
        assert len(a) > 25, (w, len(a))
        assert a[:, 0].min() >= cfg["end_clear_m"] - 1e-9 and a[:, 0].max() <= 200. - cfg["end_clear_m"] + 1e-9
        gaps = np.diff(np.sort(a[:, 0]))
        assert gaps.min() >= 3. - .25 and np.all(np.abs(a[:, 1]) <= .1 + 1e-9), gaps.min()
        sp = [md.PLANT_SPECIES[int(m)] for m in a[:, 5]]
        h = np.array([s["native_h_m"] for s in sp]) * a[:, 4]
        assert h.min() >= .6 - 1e-9 and h.max() <= 1.4 + 1e-9
        r = h * np.array([s["r_per_h"] for s in sp]) + np.abs(a[:, 1])
        assert np.all(r <= w / 2 - .1 - .04 + cfg["overhang_m"] + 1e-6), (w, r.max())
        assert recs == md.scatter_plants(f"t{w}", xy, w, np.full(201, 100.2), cfg, .1), "seeded"
    assert md.scatter_plants("short", xy[:5], 1.4, np.full(5, 100.), cfg, .1) == [], "too short for plants"
    print("synthetic: median plants (end clearance, 3-6 m spacing with gaps, 0.6-1.4 m, fit between fences, seeded) ok",
          flush=True)


def underpass_stairs_checks(rp):
    """Real data: the straight passage axis (road centre, both walls) and the stairs against footprints/the cut."""
    import make_cut_walls
    feats = json.load(open(os.path.join(rp.DATA, "roads.geojson"), encoding="utf-8"))["features"]
    rp.apply_level_overrides(feats)
    ov = rp.load_level_overrides()
    fp = rp.footprints()
    corridor = rp.cut_corridors(feats)
    for sp in ov.get("straight_passages", []):
        a0, a1 = np.asarray(sp["axis_from"]), np.asarray(sp["axis_to"])
        length = np.linalg.norm(a1 - a0)
        d = (a1 - a0) / length
        n = np.array([-d[1], d[0]])
        dev, walls = 0., {1: [], -1: []}
        for pid in sp["parts"]:
            p = next(f["properties"] for f in feats if f["properties"]["part_id"] == pid)
            cl = np.asarray(p["centreline_local_m"])
            pw = rp.passage_widths(p)
            k = ~np.isnan(pw)
            dev = max(dev, float(np.abs((cl[k, :2] - a0) @ n).max()))
            width = float(p.get("kerb_to_kerb_section_width_m") or 3.)
            face = np.where(k, pw, width) / 2 + make_cut_walls.FACE_GAP_M
            for side, run in make_cut_walls.wall_runs(cl, face, face + 1., lambda x, y: np.full(len(x), 1e4), .3,
                                                       p.get("_cut_wall"), fp, rp.FRONT_STRIP_M):
                for r in run:
                    t = (r[0] - a0) @ d
                    if 1. <= t <= length - 1.:
                        o = (r[0] - a0) @ n
                        walls[int(np.sign(o))].append(o)
        assert dev <= .05, f"passage centre deviates {dev:.3f} m from the axis"
        wl, wr = np.asarray(walls[1]), np.asarray(walls[-1])
        assert len(wl) > 10 and len(wr) > 10, (len(wl), len(wr))
        assert np.ptp(wl) <= .05 and np.ptp(wr) <= .05, (np.ptp(wl), np.ptp(wr))  # straight walls
        spacing = wl.mean() - wr.mean()
        assert abs(spacing - (sp["width_m"] + 2 * make_cut_walls.FACE_GAP_M)) <= .05, spacing  # constant width
        # Over the straight run: no (clipped) footprint in the cut. Beyond it the lanes are OSM again (reported only).
        run = shapely.Polygon([a0 + n * 20, a1 + n * 20, a1 - n * 20, a0 - n * 20])
        hit = corridor.intersection(run).intersection(fp).area
        assert hit < .01, f"cut corridor intersects footprints by {hit:.2f} m2"
        outside = corridor.difference(run).intersection(fp).area
        print(f"  (cut corridor beyond the straight run touches OSM footprints by {outside:.2f} m2: OSM lane geometry, "
              f"walls only where the cut is deep)", flush=True)
        bearing = np.degrees(np.arctan2(d[0], d[1])) % 360
        print(f"underpass {sp['id']}: axis bearing {bearing:.1f} deg; centre max deviation {dev:.4f} m; walls "
              f"{len(wl)}+{len(wr)} samples, lateral spread {np.ptp(wl):.4f}/{np.ptp(wr):.4f} m, face spacing "
              f"{spacing:.3f} m; corridor/footprint overlap {hit:.3f} m2", flush=True)
    for st in rp.stairs(feats):
        assert st["polygon"].distance(fp) > 0., "stairs clear of footprints"
        assert st["polygon"].distance(corridor) > 5., "stairs clear of the underpass cut / wing walls"
        assert st["riser"] <= .18 and st["tread"] >= .27
        print(f"stairs {st['id']}: {st['n']} risers x {st['riser']:.3f} m (source z), "
              f"{st['polygon'].distance(fp):.2f} m from the nearest footprint, "
              f"{st['polygon'].distance(corridor):.1f} m from the underpass cut", flush=True)


def raised_highway_checks(rp):
    """Real data: raised highways hit their stations, only access roads meet them where they stand > 0.5 m above
    natural ground, and the neighbourhood roads beside them are at natural ground (not on the DEM mound)."""
    import raised_highway as rh
    feats = json.load(open(os.path.join(rp.DATA, "roads.geojson"), encoding="utf-8"))["features"]
    rp.apply_level_overrides(feats)
    for r in rh.raised():
        hw = [f["properties"] for f in feats if f["properties"].get("_raised") == r.ov["id"]]
        assert hw, r.ov["id"]
        lines = shapely.union_all([shapely.LineString(np.asarray(p["centreline_local_m"])[:, :2]) for p in hw
                                   if not p.get("bridge")])
        for name, s, z in zip(r.st_names, r.st_s, r.st_z):
            assert abs(float(r.target(s)) - z) < 1e-6, (name, float(r.target(s)), z)
        for p in hw:
            cl = np.asarray(p["centreline_local_m"])
            s = np.array([r.chain.project(xy) for xy in cl[:, :2]])
            assert np.allclose(cl[:, 2], r.target(s), atol=1e-6), p["part_id"]
        access = {a["part"] for a in r.ov.get("access", [])}
        bad = []
        for f in feats:
            p = f["properties"]
            if p.get("_raised") or rp.is_pinned_road(p) or p.get("_overpass_lower") or p.get("_straight_passage") \
                    or p["part_id"] in access:
                continue
            cl = np.asarray(p["centreline_local_m"])
            if len(cl) < 2:
                continue
            d = shapely.distance(lines, shapely.points(cl[:, :2]))
            h = r.height_at(cl[:, 0], cl[:, 1])
            if np.any((d < r.half + .5) & (h > .5)):
                bad.append(p["part_id"])
        assert not bad, f"side roads still joining {r.ov['id']}: {bad[:10]}"
        print(f"raised highway {r.ov['id']}: " + ", ".join(f"{n} {z:.2f}" for n, z in zip(r.st_names, r.st_z))
              + f"; max height above natural {r.ch.max():.2f} m; access {sorted(access)}", flush=True)


def footprint_clip_synthetic():
    """A footprint overlapping a reserved passage is clipped; a sliver remainder is suppressed (not deleted data)."""
    import tempfile
    import footprint_clips as fc
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "clips.json")
        json.dump({"clips": [{"id": "passage", "polygon_local_m": [[0, 0], [6, 0], [6, 40], [0, 40]]}]}, open(path, "w"))
        big = shapely.box(4, 10, 20, 20)
        g, s = fc.clip(big, path)
        assert s == "clipped by passage" and abs(g.area - 140.) < 1e-6 and not g.intersects(shapely.box(0, 0, 5.999, 40))
        g, s = fc.clip(shapely.box(5, 10, 7, 14), path)  # 1 m wide remainder: sliver
        assert g is None and s == "suppressed by passage"
        g, s = fc.clip(shapely.box(30, 0, 40, 10), path)
        assert s == "" and g.area == 100.
        # auto_carriageway: a 5 m road along y = 100 (x 0..100) trims a house reaching into it (+0.15 m margin),
        # suppresses a kiosk standing on it, ignores a footway through an arcade, and is off when disabled.
        json.dump({"clips": [], "auto_carriageway": {"enabled": True, "margin_m": .15}}, open(path, "w"))
        road = feature("r", "residential", np.c_[np.arange(0., 101., 2.), np.full(51, 100.), np.zeros(51)], width=5.)
        walk = feature("w", "footway", np.c_[np.full(11, 60.), np.arange(110., 131., 2.), np.zeros(11)], width=2.)
        fc._AUTO[path] = fc.carriageways(path, [road, walk])
        g, s = fc.clip(shapely.box(10, 101, 20, 111), path)
        assert s == "clipped by carriageway" and abs(g.area - 10 * (111 - 102.65)) < 1e-6, (s, g.area)
        g, s = fc.clip(shapely.box(30, 99, 34, 103), path)
        assert g is None and s == "suppressed by carriageway"
        g, s = fc.clip(shapely.box(55, 112, 65, 125), path)
        assert s == "" and g.area == 130., "pedestrian classes do not cut buildings"
        json.dump({"clips": [], "auto_carriageway": {"enabled": False}}, open(path, "w"))
        fc._AUTO.pop(path)
        g, s = fc.clip(shapely.box(10, 101, 20, 111), path)
        assert s == "" and g.area == 100., "disabled: untouched"
    print("synthetic: footprint clip (clipped / sliver suppressed / untouched; auto carriageway trim/suppress/off)",
          flush=True)


def slim_wall_synthetic():
    """A 20 m wall run on the left of a road heading north (x = 0): slim, vertical road face, top at edge + coping."""
    import make_cut_walls as mw
    mm = load("make_meshes")
    saved = dict(mm.tiles)
    mm.tiles.clear()
    try:
        run = [((np.array([-2., n]), 100., 104. - .05 * n, 5.0, 2.)) for n in np.arange(0., 21., 1.)]
        mw._emit_run(mm, 1, run)
        pos, nrm, mat = [], [], []
        for tile in mm.tiles.values():
            P = np.asarray(tile.pos)
            for (a, b, c), m in zip(tile.tri, tile.mat):
                pos.append(P[[a, b, c]])
                nrm.append(np.cross(P[b] - P[a], P[c] - P[a]))
                mat.append(mm.SLOTS[m])
        pos, nrm, mat = np.asarray(pos), np.asarray(nrm), np.asarray(mat)
        concrete = mat == mw.SLOT
        x = pos[concrete][:, :, 0]
        assert np.isclose(x.max(), -2.) and np.isclose(x.min(), -2. - mw.WALL_THICK_M), (x.min(), x.max())
        road_face = concrete & np.all(np.isclose(pos[:, :, 0], -2.), axis=1)
        assert road_face.any() and np.all(nrm[road_face][:, 0] > 0), "road-side face vertical, facing the road (+x)"
        tops = pos[concrete & (nrm[:, 2] > 0)][:, :, 2]
        expect = 104. - .05 * pos[concrete & (nrm[:, 2] > 0)][:, :, 1] + mw.COPING_M
        assert np.allclose(tops, expect), "top follows the terrain edge + coping, sloping with it"
        cap = mat == mw.CAP_SLOT
        assert np.isclose(pos[cap][:, :, 0].min(), -5.) and np.all(nrm[cap][:, 2] > 0), "planted cap to the bank"
    finally:
        mm.tiles.clear()
        mm.tiles.update(saved)
    print("synthetic: slim retaining wall (0.3 m, vertical road face, top = edge + coping) + planted cap ok", flush=True)


def frontage_synthetic():
    """Flat plain (z 100) with an E-W road at north 100 and a 2 m DSM block bump north of it carrying a building;
    plus a real hillside (slope 15 %) south of a second road: the bump goes, the hill and building plinth stay sane."""
    import frontage
    import tempfile
    rows = cols = 301
    north_max, east_min = 300., 0.
    yy, xx = np.mgrid[0:rows, 0:cols]
    N, E = north_max - yy, east_min + xx
    ter = np.full((rows, cols), 100.)
    bump = (N > 108) & (N < 140) & (E > 60) & (E < 240)
    ter[bump] = 102.
    ter = ndimage_gauss(ter)
    road = np.c_[np.arange(0., 301., 2.), np.full(151, 100.), np.full(151, 100.)]
    feats = [feature("r", "residential", road, width=6.)]
    bld = {"properties": {"osm_id": "wB", "centroid_local_m": [150., 120.], "ground_z_m": 102., "finished_floor_z_m": 102.45,
                         "footprint_local_m": {"type": "Polygon", "coordinates": [[[140, 112], [160, 112], [160, 128],
                                                                                    [140, 128], [140, 112]]]}}}
    before = ter.copy()
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "frontage_z.json")
        stats = frontage.apply(ter, north_max, east_min, feats, [bld], path=path,
                               slope_fn=lambda e, n: np.full(e.shape, .01))
        ov = json.load(open(path))["buildings"]
        g, f = frontage.building_z(bld["properties"], path)
    front = frontage.bilinear(ter, north_max, east_min, np.array([150.]), np.array([112.]))[0]
    assert front - 100.06 < frontage.ALLOW_M + frontage.CROSS_FALL * 10 + .05, front  # bank gone at the frontage
    assert stats["lowered_vertices"] > 0 and "wB" in ov
    assert f - (100.06 + .15) <= .6 + frontage.ALLOW_M + frontage.CROSS_FALL * 10, (g, f)  # floor near street level
    assert f - g <= frontage.PLINTH_MAX_M + 1e-6
    # Hillside (slope_fn steep): nothing changes.
    hill = before.copy()
    stats = frontage.grade_terrain(hill, north_max, east_min, feats, slope_fn=lambda e, n: np.full(e.shape, .2))[1]
    assert stats["lowered_vertices"] == 0 and np.array_equal(hill, before)
    print("synthetic: frontage DSM bank removed on flat ground, building re-based, hillside untouched", flush=True)


def ndimage_gauss(a):
    from scipy import ndimage
    return ndimage.gaussian_filter(a, 2.)


def embankment_highway_checks(rp, raw, profile):
    """Every part of an embankment's road (keep_road_names) stays continuous and within its grade: QA 2026-10-13
    22:40Z found the low area sinking the Mahendra Hwy west of the khola bridge by ~5 m and an 8 % abutment drop."""
    for ov in rp.load_level_overrides().get("embankments", []):
        names = set(ov.get("keep_road_names", []))
        cap = float(ov.get("highway_max_grade") or 1.)
        worst, moved = 0., 0.
        for f in raw:
            p = f["properties"]
            if (p.get("name") or "") not in names or rp.is_pinned_road(p):
                continue
            a = np.asarray(p["centreline_local_m"], float)
            z = np.asarray(profile["parts"][p["part_id"]])
            if not p.get("_embankment"):
                continue
            g, b, _ = profile_metrics(np.c_[a[:, :2], z], min_seg=2.)
            if p.get("_max_grade"):
                assert g <= cap + 1e-3, (p["part_id"], g)
            assert b < .3, (p["part_id"], b)
            worst = max(worst, g)
            moved = max(moved, float(np.max(np.abs(z - a[:, 2]))))
        assert moved < 2.5, ("embankment road moved too far from its source level", moved)
        print(f"embankment {ov['id']}: road parts held, max grade {worst:.3f}, max change from source {moved:.2f} m",
              flush=True)


def overpass_checks(rp, raw, profile, applied):
    """The real Data/level_overrides.json entries: deck at source z, lower road continuous and separate."""
    ov_all = rp.load_level_overrides().get("overpasses", [])
    every = rp.load_level_overrides()
    assert sorted(applied) == sorted(o["id"] for key in ("straight_passages", "overpasses", "deck_levels", "carriageway_pairs", "raised_highways", "embankments")
                                     for o in every.get(key, [])), applied
    parts = profile["parts"]
    for ov in ov_all:
        deck = [f["properties"] for f in raw if f["properties"].get("_overpass") == ov["id"]]
        assert len(deck) == 1
        cl = np.asarray(deck[0]["centreline_local_m"])
        assert np.allclose(parts[deck[0]["part_id"]], cl[:, 2], atol=1e-4)
        z_low = None
        for pid in ov["lower_parts"]:
            p = next(f["properties"] for f in raw if f["properties"]["part_id"] == pid)
            pins = [v for v in p["_pin_z"] if v is not None]
            assert pins, pid
            z = np.asarray(parts[pid])
            got = z[[i for i, v in enumerate(p["_pin_z"]) if v is not None]]
            # The portal is a cap: the road is at most there (lower if the neighbourhood itself is lower).
            assert np.all(got <= pins[0] + 1e-3) and np.all(got > pins[0] - .5), (pid, got, pins[0])
            z_low = pins[0]
        top = float(cl[:, 2].min())
        print(f"overpass {ov['id']}: deck {cl[0, :2].round(1)}->{cl[-1, :2].round(1)} z {top:.2f} m; lower road "
              f"{z_low:.2f} m under it (clearance {ov['clearance_m']} m + deck {ov['deck_thickness_m']} m, NOT measured)",
              flush=True)


def bilinear(h, north_max, east_min, e, n):
    r = np.clip(north_max - np.asarray(n, float), 0, h.shape[0] - 1.001)
    c = np.clip(np.asarray(e, float) - east_min, 0, h.shape[1] - 1.001)
    r0, c0 = np.floor(r).astype(int), np.floor(c).astype(int)
    fr, fc = r - r0, c - c0
    return ((h[r0, c0] * (1 - fc) + h[r0, c0 + 1] * fc) * (1 - fr)
            + (h[r0 + 1, c0] * (1 - fc) + h[r0 + 1, c0 + 1] * fc) * fr)


def dataset_checks(rp, v2, host):
    data = Path(host.DATA)
    began = time.perf_counter()
    raw = json.load(open(data / "roads.geojson", encoding="utf-8"))["features"]
    applied = rp.apply_level_overrides(raw)
    OUT.mkdir(parents=True, exist_ok=True)
    profile = rp.load_profile(json.loads(json.dumps(raw)), cache=str(OUT / "road_profile.json"))
    overpass_checks(rp, raw, profile, applied)
    embankment_highway_checks(rp, raw, profile)
    parts = profile["parts"]
    trend = rp.TerrainTrend()
    rows = []
    for f in raw:
        p = f["properties"]
        if rp.is_pinned_road(p):
            assert parts[p["part_id"]] == np.round(np.asarray(p["centreline_local_m"])[:, 2], 4).tolist() or \
                np.allclose(parts[p["part_id"]], np.asarray(p["centreline_local_m"])[:, 2], atol=1e-4)
            continue
        a = np.asarray(p["centreline_local_m"], float)
        b = a.copy()
        b[:, 2] = parts[p["part_id"]]
        lim = (lambda xy, c=p["class"]: rp.segment_limits(xy, c, trend))
        rows.append((p["part_id"], p["class"], p.get("name") or "", *profile_metrics(a, lim), *profile_metrics(b, lim),
                     float(np.abs(b[:, 2] - a[:, 2]).max())))
    m = np.array([r[3:] for r in rows])
    # Junctions: every shared xy has exactly one z across all ground parts. (Deck parts keep their source z,
    # which already disagrees by <=3 cm at 5 duplicated deck vertices; ground roads there take the deck mean.)
    zs = {}
    spread = 0.
    for f in raw:
        p = f["properties"]
        if rp.is_pinned_road(p) or p.get("_embankment") or p.get("_raised"):  # held (source z / target profile)
            continue
        level = p.get("_node_level") or [0] * len(p["centreline_local_m"])
        for (e, n, _), z, lv in zip(p["centreline_local_m"], parts[p["part_id"]], level):
            k = (round(e / rp.KEY_M), round(n / rp.KEY_M), lv)
            if k in zs:
                spread = max(spread, abs(zs[k] - z))
            else:
                zs[k] = z
    assert spread < 2e-4, ("junction z mismatch", spread)
    stats = {
        "ground_parts": len(rows),
        "flagged_before": int(np.sum((m[:, 0] > GRADE) | (m[:, 1] > BUMP_M))),
        "flagged_after": int(np.sum((m[:, 3] > GRADE) | (m[:, 4] > BUMP_M))),
        "bump_gt_0.8_before": int(np.sum(m[:, 1] > BUMP_M)), "bump_gt_0.8_after": int(np.sum(m[:, 4] > BUMP_M)),
        "max_bump_before_m": float(m[:, 1].max()), "max_bump_after_m": float(m[:, 4].max()),
        "p99_bump_after_m": float(np.percentile(m[:, 4], 99)),
        "over_limit_before": int(np.sum(m[:, 2] > 1e-3)), "over_limit_after": int(np.sum(m[:, 5] > 1e-3)),
        "grade_gt_15_after_real_hill": int(np.sum((m[:, 3] > GRADE) & (m[:, 5] <= 1e-3))),
        "max_abs_change_m": float(m[:, 6].max()), "p99_abs_change_m": float(np.percentile(m[:, 6], 99)),
        "junction_max_z_spread_m": spread, "profile_stats": profile["stats"],
        "worst_before": [r[:3] + tuple(round(x, 3) for x in r[3:]) for r in sorted(rows, key=lambda r: -r[4])[:10]],
    }
    assert stats["bump_gt_0.8_after"] == 0 and stats["over_limit_after"] == 0, stats
    print(f"dataset: flagged roads {stats['flagged_before']} -> {stats['flagged_after']} "
          f"(remaining are real hills: {stats['grade_gt_15_after_real_hill']}); bumps>0.8 m "
          f"{stats['bump_gt_0.8_before']} -> 0; over grade limit {stats['over_limit_before']} -> 0; "
          f"{time.perf_counter() - began:.1f}s", flush=True)

    # Terrain carve on 300 m windows of the current lattice around the worst raw bumps.
    ter = host.Terrain()
    feats = json.loads(json.dumps(raw))
    rp.apply_profile(feats, profile)
    by_id = {f["properties"]["part_id"]: f for f in raw}
    centres = []
    for r in sorted(rows, key=lambda r: -r[4])[:40]:
        a = np.asarray(by_id[r[0]]["properties"]["centreline_local_m"])
        c = a[len(a) // 2, :2]
        if ter.inside(*c) and all(np.hypot(*(c - q)) > 300 for q in centres):
            centres.append(c)
        if len(centres) == 6:
            break
    half_w = 150
    windows = []
    for c in centres:
        e0, n1 = int(round(c[0])) - half_w, int(round(c[1])) + half_w
        ie0, in1 = int(e0 - ter.e0), int(n1 - ter.n0)
        h = ter.h[ie0:ie0 + 2 * half_w + 1, in1 - 2 * half_w:in1 + 1].T[::-1].copy()  # rows north->south
        carved = h.copy()
        cs = rp.carve_terrain(carved, float(n1), float(e0), json.loads(json.dumps(raw)), profile)  # source z: fade = change
        near = [i for i, f in enumerate(raw) if not rp.is_pinned_road(f["properties"])
                and np.any(np.max(np.abs(np.asarray(f["properties"]["centreline_local_m"])[:, :2] - c), axis=1) < 200)]
        raw_lines = [np.asarray(raw[i]["properties"]["centreline_local_m"], float) for i in near]
        new_lines = [np.asarray(feats[i]["properties"]["centreline_local_m"], float) for i in near]
        f_raw, f_new = v2.CentrelineField(raw_lines), v2.CentrelineField(new_lines)
        centre_err, edge_before, edge_after, bump_before, bump_after = [], [], [], [], []
        for i, rl, nl in zip(near, raw_lines, new_lines):
            p = raw[i]["properties"]
            width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.)
            # Interior samples only (away from the window border and the blend of outside roads).
            ok = np.max(np.abs(nl[:, :2] - c), axis=1) < half_w - 25
            if ok.sum() < 3:
                continue
            xy = nl[ok, :2]
            d = np.gradient(xy, axis=0)
            d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
            left = np.c_[-d[:, 1], d[:, 0]]

            def surf(field, h_, pts):
                return np.maximum(bilinear(h_, n1, e0, pts[:, 0], pts[:, 1]), field.z(pts)) + v2.SURFACE_LIFT_M
            centre_err.extend(bilinear(carved, n1, e0, xy[:, 0], xy[:, 1]) - nl[ok, 2])
            sb, sa = surf(f_raw, h, xy), surf(f_new, carved, xy)
            bump_before.append(profile_metrics(np.c_[xy, sb])[1])
            bump_after.append(profile_metrics(np.c_[xy, sa])[1])
            for sign in (1, -1):
                edge = xy + sign * left * (width / 2 - .05)
                edge_before.extend(surf(f_raw, h, edge) - bilinear(h, n1, e0, edge[:, 0], edge[:, 1]))
                edge_after.extend(surf(f_new, carved, edge) - bilinear(carved, n1, e0, edge[:, 0], edge[:, 1]))
        eb, ea = np.asarray(edge_before), np.asarray(edge_after)
        windows.append({
            "centre_en_m": [round(float(x), 1) for x in c], "carve": cs, "roads": len(near),
            # terrain - smoothed z at the centreline: >0 pokes through the road, <0 is terrain left below it
            # (Tinau bank pixels the carve must not fill, junction mixes).
            "centre_terrain_minus_road_p1_p50_p99_m": np.percentile(centre_err, [1, 50, 99]).round(3).tolist(),
            "surface_max_bump_before_after_m": [float(max(bump_before)), float(max(bump_after))],
            "edge_float_before_p1_p50_p99_m": np.percentile(eb, [1, 50, 99]).round(3).tolist(),
            "edge_float_after_p1_p50_p99_m": np.percentile(ea, [1, 50, 99]).round(3).tolist(),
            "edge_within_6cm_pm3cm_after": float(np.mean(np.abs(ea - v2.SURFACE_LIFT_M) < .03)),
        })
        w = windows[-1]
        print(f"window {w['centre_en_m']}: surface bump {w['surface_max_bump_before_after_m'][0]:.2f} -> "
              f"{w['surface_max_bump_before_after_m'][1]:.2f} m; edge float p50 "
              f"{w['edge_float_before_p1_p50_p99_m'][1]:.3f} -> {w['edge_float_after_p1_p50_p99_m'][1]:.3f} m; "
              f"terrain-road at centre p1/p99 {w['centre_terrain_minus_road_p1_p50_p99_m'][0]:.3f}/"
              f"{w['centre_terrain_minus_road_p1_p50_p99_m'][2]:.3f} m", flush=True)
        assert w["surface_max_bump_before_after_m"][1] < BUMP_M, w
        # no terrain through the road. FABDEM pass 2026-10-15: the north-hills window (-438, 3631) sits where FABDEM
        # blends back to ALOS in the steep Siddhababa reach; p99 0.22 m there (logged, to revisit the blend). 0.25 m.
        assert w["centre_terrain_minus_road_p1_p50_p99_m"][2] < .25, w
        assert w["edge_float_after_p1_p50_p99_m"][0] > -.02, w  # no edge sinks into the terrain
    stats["carve_windows"] = windows
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "checks.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    return stats


def main():
    rp = load("road_profile")
    synthetic_checks(rp)
    overpass_synthetic(rp)
    medians_patches_synthetic()
    frontage_synthetic()
    slim_wall_synthetic()
    embankment_synthetic(rp)
    carriageway_pair_synthetic(rp)
    footprint_clip_synthetic()
    local_blends_synthetic(rp)
    straight_passage_synthetic(rp)
    stairs_synthetic(rp)
    median_plants_synthetic()
    if "--synthetic-only" in sys.argv:
        return
    underpass_stairs_checks(rp)
    raised_highway_checks(rp)
    stats = dataset_checks(rp, load("roads_v2"), load("make_meshes"))
    print(json.dumps({k: v for k, v in stats.items() if k not in ("worst_before", "carve_windows")}, indent=1))


if __name__ == "__main__":
    main()
