"""Atlas 1b: real Nepal country outline, never the extract clipping polygon."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bootstrap
import json
import numpy as np
from shapely.geometry import shape, LineString, MultiLineString
from build_corridors import xy

def outline():
    features = json.loads((bootstrap.OUT/'boundaries_real.json').read_text(encoding='utf8'))['data']['features']
    candidates = [b for b in features if b['properties'].get('admin_level') == '2'
                  and b.get('geometry') and (b['properties'].get('ISO3166-1') == 'NP'
                  or b['properties'].get('name:en', b['properties'].get('name')) == 'Nepal')]
    if not candidates:
        raise ValueError('Complete OSM Nepal country boundary is required')
    geom = max((shape(b['geometry']) for b in candidates), key=lambda g:g.area)
    polys = list(geom.geoms) if geom.geom_type == 'MultiPolygon' else [geom]
    return [np.array([xy([la,lo]) for lo,la in p.exterior.coords]) for p in polys]

def densify(ring, spacing=250.):
    parts = []
    for a,b in zip(ring[:-1], ring[1:]):
        n = max(1, int(np.ceil(np.linalg.norm(b-a)/spacing)))
        parts.append(a+(b-a)*np.arange(n)[:,None]/n)
    return np.vstack([*parts, ring[-1:]])

def boundary_line():
    return MultiLineString([LineString(r) for r in outline()])
