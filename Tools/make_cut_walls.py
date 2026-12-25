"""Slim concrete retaining walls along lower roads cut below the terrain (Data/level_overrides.json overpasses with
"retaining_walls": true), plus a simple rectangular portal frame where the lower road passes under the deck.

road_profile.carve_terrain cuts such a road within road_profile.cut_half (section + footpaths + margin >= one 1 m
lattice step). Each side gets a WALL_THICK_M wall whose face is vertical on the road side (FACE_GAP_M outside the
road/footpath edge), bottom 0.5 m below the road surface, top following the uncut terrain edge + COPING_M (so it slopes
down with the ramp and ends where the cut is < WALL_MIN_CUT_M). The 1 m lattice step between the cut floor and the
bank behind the wall is hidden by a planted cap at the terrain-edge level (the embankment the wall retains), not by
wall thickness. Walls and caps stop FRONT_STRIP_M short of building footprints (open access strip). All dimensions are
nominal design values (NOT measured).
"""
import json
import os

import numpy as np
import shapely

from make_bridge import Frame, box

STEP_M = 1.0
FACE_GAP_M = 0.1   # wall face this far outside the road/footpath edge (nominal)
OVERLAP_M = 1.0    # planted cap continues this far past the terrain cut edge, covering the lattice step
WALL_THICK_M = 0.3  # nominal (NOT measured)
COPING_M = 0.1      # wall top above the adjacent terrain edge (nominal)
CAP_SLOT = "IslandGrass"  # planted embankment cap behind the wall
PORTAL_COL_M = 0.4  # portal jamb section (nominal)
MIN_THICK_M = 0.3  # minimum wall thickness: the wall may take the access strip, never a footprint
SLOT = "BridgeSide"  # weathered concrete, same as the overpass deck sides


def wall_runs(cl, face, back, ter_z, min_cut, flag=None, fp=None, strip=0.):
    """[(side, [(face_xy, floor_z, top_z, back_offset, face_offset), ...]), ...] contiguous runs of wall-worthy samples
    per side.

    face/back: wall face and back offsets from the centreline, scalars or per centreline vertex (a straight passage
    keeps a constant width); top = terrain 0.5 m beyond the back.
    flag: optional per-vertex bools limiting walls to the overpass approaches.
    fp: building footprints; the cap behind the wall stops `strip` short of them (an open access strip stays between
    frontages and walls); the wall itself keeps MIN_THICK_M where that fits outside the footprint, else none is drawn."""
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1))]
    if s[-1] <= 0:
        return []
    ss = np.unique(np.r_[np.arange(0., s[-1], STEP_M), s[-1]])
    xy = np.c_[np.interp(ss, s, cl[:, 0]), np.interp(ss, s, cl[:, 1])]
    z = np.interp(ss, s, cl[:, 2]) + 0.06
    d = np.gradient(xy, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    left = np.c_[-d[:, 1], d[:, 0]]
    face = np.interp(ss, s, np.broadcast_to(np.asarray(face, float), s.shape))
    back = np.interp(ss, s, np.broadcast_to(np.asarray(back, float), s.shape))
    runs = []
    for side in (1, -1):
        edge = xy + side * left * face[:, None]
        backs = back.copy()
        room = np.full(len(ss), np.inf)  # distance to the nearest footprint along the normal
        if fp is not None and not fp.is_empty:
            for i in range(len(ss)):
                ray = shapely.LineString([xy[i], xy[i] + side * left[i] * (back[i] + strip + 1.)])
                hit = ray.intersection(fp)
                if not hit.is_empty:
                    room[i] = shapely.Point(xy[i]).distance(hit)
                    backs[i] = min(back[i], room[i] - strip)
        # Top: the uncut terrain edge just beyond the cut (the bank the wall retains).
        top = ter_z(*(xy + side * left * (backs + 0.5)[:, None]).T)
        # Do not drop a wall beside a vertical cut (QA46: bare grass face beside the portal frame) just because the
        # access strip is narrow: it keeps MIN_THICK_M where that still stays outside the footprint.
        fits = room >= face + MIN_THICK_M
        backs = np.where(fits, np.maximum(backs, face + MIN_THICK_M), backs)
        ok = (top - z > min_cut) & fits
        if flag is not None:
            ok &= np.interp(ss, s, np.asarray(flag, float)) > .5
        cur = []
        for i in range(len(ss)):
            if ok[i]:
                cur.append((edge[i], z[i], top[i], backs[i], face[i]))
            elif cur:
                runs.append((side, cur))
                cur = []
        if cur:
            runs.append((side, cur))
    return [r for r in runs if len(r[1]) > 1]


def _emit_run(mm, side, run, ter_z=None):
    """Slim wall + planted cap for one run [(face_xy, floor_z, edge_z, back_offset_from_face_line...)]."""
    face = np.asarray([r[0] for r in run])
    floor = np.asarray([r[1] for r in run])
    edge = np.asarray([r[2] for r in run])
    reach = np.asarray([r[3] for r in run])  # cap extent from the centreline
    face_off = np.asarray([r[4] for r in run])
    _, left = mm.offset_line(face, 0.)
    out = left * side  # away from the road
    top = edge + COPING_M
    bottom = floor - 0.5
    back = face + out * WALL_THICK_M
    cap_far = face + out * np.maximum(reach - face_off, WALL_THICK_M)[:, None]
    dist = np.r_[0., np.cumsum(np.linalg.norm(np.diff(face, axis=0), axis=1))]
    mm.side_wall(face, top, bottom, dist, SLOT, side < 0)          # road-side face, vertical
    mm.side_wall(back, top, edge - 0.5, dist, SLOT, side > 0)      # back face, down into the cap/bank
    a, b = (back, face) if side > 0 else (face, back)                # ribbon: a = left polyline
    mm.ribbon(None, a, b, top, top, dist, WALL_THICK_M, SLOT)       # wall top
    # Planted cap over the lattice step: from the wall top level down to the terrain at its far edge, so it grades
    # into the fill instead of leaving a flat shelf (QA46).
    # Bridge the artificial carved lattice skirt behind the retaining wall.
    # Seat the far edge on the bank, without sampling the cut floor underneath.
    far_z = np.minimum(edge, ter_z(cap_far[:, 0], cap_far[:, 1])) if ter_z is not None else edge
    width = np.linalg.norm(cap_far - back, axis=1)
    subdivisions = max(1, int(np.ceil(width.max() / .5))) if ter_z is not None else 1
    surface_dist = np.r_[0., np.cumsum(np.linalg.norm(np.diff(np.column_stack([back, edge]), axis=0), axis=1))]
    lateral_length = np.sqrt(width ** 2 + (far_z - edge) ** 2)
    previous_lateral = np.zeros_like(edge)
    cap_refs = []
    previous_xy, previous_z = back, edge
    for fraction in np.linspace(0., 1., subdivisions + 1)[1:]:
        current_xy = back + (cap_far - back) * fraction
        current_z = edge + fraction * (far_z - edge)
        current_lateral = fraction * lateral_length
        a, b = (current_xy, previous_xy) if side > 0 else (previous_xy, current_xy)
        za, zb = (current_z, previous_z) if side > 0 else (previous_z, current_z)
        la, lb = (current_lateral, previous_lateral) if side > 0 else (previous_lateral, current_lateral)
        for i in range(len(a) - 1):
            pts = [(b[i, 0], b[i, 1], zb[i]), (b[i + 1, 0], b[i + 1, 1], zb[i + 1]),
                   (a[i + 1, 0], a[i + 1, 1], za[i + 1]), (a[i, 0], a[i, 1], za[i])]
            normal = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[3], pts[0]))
            weight = np.linalg.norm(normal)
            normal /= max(weight, 1e-12)
            tile = mm.tiles[mm.tile_of(pts[0][0], pts[0][1])]
            first = len(tile.pos)
            uv = [(surface_dist[i] / 4., lb[i] / 4.), (surface_dist[i + 1] / 4., lb[i + 1] / 4.),
                  (surface_dist[i + 1] / 4., la[i + 1] / 4.), (surface_dist[i] / 4., la[i] / 4.)]
            tile.quad(*pts, tuple(normal), uv, CAP_SLOT)
            cap_refs.append((tile, range(first, first + 4), normal * weight))
        previous_xy, previous_z = current_xy, current_z
        previous_lateral = current_lateral
    # Smooth only the cap's shared rendering normals; retain every geometry point.
    summed = {}
    for tile, ids, normal in cap_refs:
        for i in ids:
            key = tuple(np.rint(np.asarray(tile.pos[i]) * 10000).astype(int))
            summed[key] = summed.get(key, np.zeros(3)) + normal
    for tile, ids, _ in cap_refs:
        for i in ids:
            key = tuple(np.rint(np.asarray(tile.pos[i]) * 10000).astype(int))
            normal = summed[key]
            tile.nrm[i] = tuple(normal / max(np.linalg.norm(normal), 1e-12))
    for k, sgn in ((0, -1), (-1, 1)):  # end caps, facing back (start) / forward (end) along the road
        p0, p1 = face[k], back[k]
        mm.side_wall(np.array([p0, p1]) if (sgn < 0) == (side > 0) else np.array([p1, p0]),
                     np.array([top[k], top[k]]), np.array([bottom[k], bottom[k]]),
                     np.array([0., WALL_THICK_M]), SLOT, True)
    return float(dist[-1])


def build_portals(mm, features):
    """Rectangular portal frame (two jambs + lintel band) where each lower road crosses the deck's side lines."""
    import road_profile
    decks = {f["properties"]["_overpass"]: np.asarray(f["properties"]["centreline_local_m"], float)
             for f in features if f["properties"].get("_overpass")}
    count = 0
    for f in features:
        p = f["properties"]
        ov = p.get("_overpass_lower")
        if ov not in decks:
            continue
        deck_p = next(g["properties"] for g in features if g["properties"].get("_overpass") == ov)
        dcl = decks[ov]
        dhalf = float(deck_p.get("kerb_to_kerb_section_width_m") or deck_p.get("carriageway_width_m") or 7.) / 2
        thick = float(deck_p.get("deck_thickness_m") or 1.0)
        cl = np.asarray(p["centreline_local_m"], float)
        lane = shapely.LineString(cl[:, :2])
        width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.)
        foot = max([float(w or 0) for w in (p.get("footpath_widths_m") or [0])] + [0.])
        s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(cl[:, :2], axis=0), axis=1))]
        pw = road_profile.passage_widths(p)
        widths = np.where(np.isnan(pw), width, pw)  # straight passage: the constant passage width
        for sign in (1, -1):
            side_line, _ = mm.offset_line(dcl[:, :2], sign * dhalf)
            hit = lane.intersection(shapely.LineString(side_line))
            if hit.is_empty or hit.geom_type != "Point":
                continue
            d = lane.project(hit)
            jamb = float(np.interp(d, s, widths)) / 2 + foot + FACE_GAP_M
            c = np.array([hit.x, hit.y])
            q = np.array(lane.interpolate(min(d + 1., lane.length)).coords[0]) - np.array(lane.interpolate(max(d - 1., 0.)).coords[0])
            fr = Frame(c - q / np.linalg.norm(q) * PORTAL_COL_M / 2, c + q / np.linalg.norm(q) * PORTAL_COL_M / 2)
            floor = float(np.interp(d, s, cl[:, 2])) + 0.06
            under = float(np.interp(shapely.LineString(dcl[:, :2]).project(hit),
                                    np.r_[0., np.cumsum(np.linalg.norm(np.diff(dcl[:, :2], axis=0), axis=1))],
                                    dcl[:, 2])) + 0.02 - thick
            for t0 in (-jamb - PORTAL_COL_M, jamb):
                box(mm, fr, 0, fr.length, t0, t0 + PORTAL_COL_M, floor - 0.3, under, SLOT)
            box(mm, fr, 0, fr.length, -jamb - PORTAL_COL_M, jamb + PORTAL_COL_M, under - 0.4, under, SLOT)  # lintel
            count += 1
    print(f"portal frames: {count}", flush=True)
    return count


def build_cut_walls(mm, ter, features=None):
    """Emit slim walls (+ caps) and portal frames into mm.tiles for every 'retaining_walls' lower road."""
    import road_profile
    if features is None:
        features = json.load(open(os.path.join(mm.DATA, "roads.geojson"), encoding="utf-8"))["features"]
        road_profile.apply_profile(features)
    total = 0.
    fp = road_profile.footprints()
    for f in features:
        p = f["properties"]
        if p.get("_cut_wall_margin_m") is None:
            continue
        cl = np.asarray(p["centreline_local_m"], float)
        width = float(p.get("kerb_to_kerb_section_width_m") or p.get("carriageway_width_m") or 3.)
        foot = max([float(w or 0) for w in (p.get("footpath_widths_m") or [0])] + [0.])
        pw = road_profile.passage_widths(p)
        face = np.where(np.isnan(pw), width, pw) / 2 + foot + FACE_GAP_M  # straight passage: constant width
        back = road_profile.cut_half(p) + (face - width / 2 - foot - FACE_GAP_M) + OVERLAP_M  # cap past the cut edge
        # level_overrides 'local_blends' portal_wing entries (ESTIMATE): wing walls down to a smaller cut, caps
        # graded into the terrain instead of a flat shelf (QA46).
        min_cut = road_profile.wall_min_cut(p["part_id"])
        grade = ter.z if road_profile.portal_cap_grades(p["part_id"]) else None
        for side, run in wall_runs(cl, face, back, ter.z, min_cut, p.get("_cut_wall"), fp, road_profile.FRONT_STRIP_M):
            total += _emit_run(mm, side, run, grade)
        print(f"cut walls {p['part_id']}: face {face.min():.2f}-{face.max():.2f} m, cap to {back.max():.2f} m from the "
              f"centreline", flush=True)
    print(f"cut walls: {total:.0f} m of wall", flush=True)
    build_portals(mm, features)
    return total
