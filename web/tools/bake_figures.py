"""The two brass figures for the dashboard shrine. python -I tools/bake_figures.py <folder>, then tools/bake_parts.mjs packs <folder>/out."""
import json
import struct
import sys
from math import cos, sin, pi, tau
from pathlib import Path

import bpy
from mathutils import Vector


# Workshop coordinates in mm. Viewed from +X, the figure's left is +Y.
X, Y, Z = map(Vector, ((1, 0, 0), (0, 1, 0), (0, 0, 1)))


def linear(code):
    def channel(i):
        v = int(code[i:i+2], 16) / 255
        return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
    return tuple(channel(i) for i in (0, 2, 4)) + (1.,)


patina = dict(b=linear('975220'), g=linear('d99a39'), h=linear('ffda77'))


def ellipse(center, a, b, n, phase=0):
    return [Vector(center) + a*cos(t) + b*sin(t)
            for t in (phase + tau*i/n for i in range(n))]


class Mesh:
    def __init__(self, name):
        self.name = name
        self.points, self.faces, self.colors = [], [], []
        self.sharp = set()

    def row(self, coords):
        start = len(self.points)
        self.points.extend(Vector(p) for p in coords)
        return list(range(start, len(self.points)))

    def face(self, ids, ink):
        self.faces.append(list(ids))
        self.colors.append(ink*len(ids) if len(ink) == 1 else ink)

    def crease(self, a, b):
        self.sharp.add(tuple(sorted((a, b))))

    def loft(self, sections, tones='g', *, loop=False, edges=(), ribs=()):
        # A tone per ring gives a continuous wash between burnished ridges.
        rows = [self.row(r) for r in sections]
        if len(tones) == 1:
            tones *= len(rows)
        if len(tones) != len(rows):
            raise ValueError((self.name, len(rows), tones))
        for k in edges:
            for i, v in enumerate(rows[k]):
                self.crease(rows[k][i-1], v)
        for k in range(len(rows) if loop else len(rows)-1):
            j = (k+1) % len(rows)
            a, b = rows[k], rows[j]
            for i in range(len(a)):
                self.face([a[i-1], a[i], b[i], b[i-1]], tones[k]*2 + tones[j]*2)
            for i in ribs:
                self.crease(a[i], b[i])
        if not loop:
            self.face(rows[0], tones[0])
            self.face(rows[-1], tones[-1])

    def body(self, sections, n, tones='g', **kw):
        # Height, fore/aft displacement, sagittal and transverse radii.
        self.loft([ellipse((x, 0, z), X*d, Y*w, n)
                   for z, x, d, w in sections], tones, **kw)

    def turn(self, center, axis, profile, n, tones='g', **kw):
        v = Vector(axis).normalized()
        a = v.cross(Z if abs(v.z) < .9 else Y).normalized()
        b = v.cross(a)
        self.loft([ellipse(Vector(center)+v*t, a*r, b*r, n)
                   for t, r in profile], tones, **kw)

    def sweep(self, path, n, tones='g', guide=X, **kw):
        # Transport the wide axis by the smallest rotation between successive
        # tangent bisectors. This keeps the sections aligned through a bend.
        pts = [Vector(p[:3]) for p in path]
        directions = [(b-a).normalized() for a, b in zip(pts, pts[1:])]
        tangents = [directions[0]] + [(a+b).normalized()
                    for a, b in zip(directions, directions[1:])] + [directions[-1]]
        rows = []
        prev = tangents[0]
        u = (guide - prev*prev.dot(guide)).normalized()
        for p, args, t in zip(pts, path, tangents):
            u = prev.rotation_difference(t) @ u
            rows.append(ellipse(p, u*args[3], t.cross(u)*args[-1], n))
            prev = t
        self.loft(rows, tones, **kw)

    def plate(self, outline, back, front, tones='g'):
        self.loft([[(x, y, z) for y, z in outline] for x in (back, front)], tones)

    def orient(self):
        # Check each shell independently, including intersecting cast details.
        edges = {}
        for i, f in enumerate(self.faces):
            for a, b in zip(f, f[1:]+f[:1]):
                edges.setdefault(tuple(sorted((a, b))), []).append((i, a < b))
        adj = [[] for f in self.faces]
        for pair in edges.values():
            if len(pair) != 2:
                raise ValueError((self.name, 'open or nonmanifold edge', pair))
            (i, a), (j, b) = pair
            adj[i].append((j, a == b))
            adj[j].append((i, a == b))
        flip = {}
        for i in range(len(adj)):
            if i in flip:
                continue
            group = [i]
            flip[i] = False
            for j in group:
                for k, same in adj[j]:
                    rev = flip[j] ^ same
                    if k in flip:
                        if flip[k] != rev:
                            raise ValueError('Inconsistent shell')
                    else:
                        flip[k] = rev
                        group.append(k)
            volume = 0
            origin = self.points[self.faces[i][0]]
            for j in group:
                if flip[j]:
                    self.faces[j].reverse()
                    self.colors[j] = self.colors[j][::-1]
                pts = [self.points[k]-origin for k in self.faces[j]]
                volume += sum(pts[0].dot(a.cross(b)) for a, b in zip(pts[1:], pts[2:]))
            if abs(volume) < 1e-6:
                raise ValueError((self.name, 'zero volume'))
            if volume < 0:
                for j in group:
                    self.faces[j].reverse()
                    self.colors[j] = self.colors[j][::-1]

    def build(self):
        self.orient()
        lo, hi = [Vector([fn(p[i] for p in self.points) for i in range(3)])
                  for fn in (min, max)]
        offset = -(lo+hi)*.5
        offset.z = -lo.z
        data = bpy.data.meshes.new(self.name)
        data.from_pydata([(p+offset)*.001 for p in self.points], [], self.faces)
        data.update()
        if data.validate(verbose=True):
            raise ValueError(self.name+' invalid mesh')
        data.color_attributes.new(name='Col', type='FLOAT_COLOR', domain='CORNER')
        data.color_attributes.active_color_index = 0
        col = data.color_attributes['Col']
        for f, codes in zip(data.polygons, self.colors):
            f.use_smooth = True
            for index, c in zip(f.loop_indices, codes):
                col.data[index].color = patina[c]
        for e in data.edges:
            e.use_edge_sharp = e.key in self.sharp
        data.update()
        data.calc_loop_triangles()
        if any(t.area < 1e-13 for t in data.loop_triangles):
            raise ValueError(self.name+' degenerate triangle')
        ob = bpy.data.objects.new(self.name, data)
        bpy.context.scene.collection.objects.link(ob)
        return ob, [round((hi-lo)[i]*.001, 7) for i in (0, 2, 1)]


def lotus(m, depth, width):
    # Two opposed rows of repousse petals. A keel runs from each point
    # into the swell, with the flanks returning into the shadow of the seat.
    n = 14

    def at(t, r, z):
        return (depth*r*cos(t), width*r*sin(t), z)

    profile = [(0, .98), (2.8, 1.015), (4.7, .99), (14.6, .871),
               (17.4, .871), (27.3, .99), (29.2, 1.015), (32, .965)]
    m.loft([[at(tau*i/n, r, z) for i in range(n)] for z, r in profile],
           'ghgbbghg', edges=(1, 2, 3, 4, 5, 6))
    for sign in (-1, 1):
        for i in range(n):
            def petal(u, r, h):
                return at((2*i+u)*pi/n, r, 16+sign*h)
            rim = m.row([petal(0, 1.015, 12.5), petal(.96, .943, 6.6),
                         petal(.63, .887, 1.05), petal(-.63, .887, 1.05),
                         petal(-.96, .943, 6.6)])
            crest, back = m.row([petal(0, 1.046, 5.9), petal(0, .8, 6)])
            for j in range(5):
                a, b = rim[j-1], rim[j]
                m.face([back, a, b], 'b')
                m.face([crest, a, b], ('hgh', 'hhg', 'hgb', 'gbb', 'hbg')[j])
                m.crease(a, b)
            m.crease(crest, rim[0])


def bead(m, center, a, b, c, tones='gh'):
    # Small chased lozenge with a high central facet.
    p = Vector(center)
    ring = m.row([p+a, p+b, p-a, p-b])
    ends = m.row([p-c, p+c])
    for i in range(4):
        for j, k in enumerate(ends):
            m.face([ring[i-1], ring[i], k], tones[0]*2+tones[j])


def line(m, path, tones='g', **kw):
    m.sweep(path, 3, tones, **kw)


def eyelid(m, side, path):
    # The lower face of the narrow relief is a dark cut under the lid.
    rows = []
    for x, y, z, r in path:
        rows.append(m.row([(x-.72, side*y, z-.68*r),
                           (x+.68*r, side*y, z),
                           (x-.48, side*y, z+1.45*r)]))
    m.face(rows[0], 'g')
    m.face(rows[-1], 'g')
    for a, b in zip(rows, rows[1:]):
        for i, color in enumerate(('b', 'g', 'g')):
            j = (i+1) % 3
            m.face([a[i], a[j], b[j], b[i]], color)


def hand(m, sections, up):
    # From the little finger across to the index finger. In the lower
    # sections the same vertices trace the smooth heel of the hand.
    contour = [(-1, 0), (-.81, .61), (-.58, .53), (-.33, .94),
               (-.07, .71), (.2, 1), (.46, .62), (.72, .81),
               (1, 0), (.5, -.87), (-.5, -.87)]
    shortfall = [5, 3.8, 4.5, 1.45, 2.6, 0, 2.3, 1.25, 3, 1.9, 2.8]
    rows = []
    for x, y, z, width, depth, relief in sections:
        row = []
        for i, (u, v) in enumerate(contour):
            arch = (1-u*u)**.5 if v >= 0 else v
            d = arch*(1-relief) + v*relief
            tip = shortfall[i] if len(rows) == len(sections)-1 else 0
            row.append((x+depth*d, y+width*u, z-up*tip))
        rows.append(m.row(row))
    m.face(rows[0], 'g')
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        def tint(i, level):
            return 'b' if i in (2, 4, 6) and level >= len(rows)-2 else 'g'
        for i in range(len(a)):
            m.face([a[i-1], a[i], b[i], b[i-1]],
                   tint(i-1, k)+tint(i, k)+tint(i, k+1)+tint(i-1, k+1))
    # Close the scalloped tips with a fan across the pads.
    x, y, z = sections[-1][:3]
    center = m.row([(x, y, z-up*1.8)])[0]
    for i, p in enumerate(rows[-1]):
        m.face([rows[-1][i-1], p, center], 'g')


def buddha_head(m):
    # Tuck the chin in over the neck. The brow projects a little beyond
    # the temples, with a full cheek below the recessed eye line.
    m.body([(138, 6, 7, 7), (141, 3, 13, 12), (146, 1, 16, 16.2),
            (153, 0, 18, 19), (159, -1, 18.4, 19), (164, -1, 19, 19.8),
            (171, -2, 19.6, 20), (177, -3, 16, 17)], 16)
    for s in (-1, 1):
        m.sweep([(-1, s*17, 161, 3.5, 2.8), (-1, s*20, 159, 5, 3.4),
                 (-2, s*21, 153, 4.4, 2.7), (-1, s*20.8, 144, 3.15, 2.35),
                 (1, s*20.2, 138, 1.9, 1.55)], 6, 'gghgg')
        line(m, [(3, s*19.8, 159, .55), (2.2, s*21.8, 154, 1.12),
                 (1.5, s*20.9, 145, .43)], 'gbb', guide=Y)
        eyelid(m, s, [(16.95, 2.8, 157.6, .29), (16.4, 6, 156.7, 1.22),
                      (15.15, 9.3, 156.85, 1.05), (12.45, 13.2, 158.15, .26)])
        line(m, [(17.4, s*1.7, 160, .37), (16.9, s*5.8, 162, .83),
                 (15, s*10.1, 162.5, .76), (11.7, s*14.3, 161, .22)], 'gbbg')
    m.body([(150.1, 17.5, 1.6, 2.7), (151.4, 18.9, 2.75, 3.12),
            (153.3, 18.7, 2.35, 2.02), (161.4, 16.55, 1.45, 1.95)], 5, 'bggg')
    # Two fine arcs meet at the corners of the mouth.
    line(m, [(16.3, -5, 147.7, .29), (17, -1.8, 147.35, .96),
             (17.24, 0, 147, .82), (17, 1.8, 147.35, .96),
             (16.3, 5, 147.7, .29)], 'ggggg')
    line(m, [(16.4, -4.8, 147.4, .18), (17, 0, 145.95, 1.06),
             (16.4, 4.8, 147.4, .18)], 'bhb')
    bead(m, (17.88, 0, 164.2), Y*1.06, Z*1.27, X*.94)

    # Stagger the lobes between courses. The hairline descends at the
    # temples and then wraps low around the back of the head.
    cap = []
    for k, (z, r, slope) in enumerate([(163, 20.1, 6.1), (168.4, 21.4, 4.4),
                                       (175, 20.6, 2.3), (182, 15.2, .7)]):
        ring = []
        for i in range(24):
            t = i*tau/24
            step = (i+k) % 2
            radius = r+1.24*step
            ring.append((-2+radius*cos(t), radius*sin(t),
                         z+slope*cos(t)-.91*step))
        cap.append(ring)
    m.loft(cap, 'bgbg')
    m.turn((-2, 0, 0), Z, [(180, 14.8), (187, 9.2), (193, 9.55), (198, 5.7)],
           10, 'gbgg')
    bead(m, (-2, 0, 197.2), X*4.3, Y*4.3, Z*2.8)


def buddha_legs(m):
    # Both soles face upwards on the opposite thighs. The nearer shin rises
    # across its partner, so their contours stay distinct at the crossing.
    for s in (-1, 1):
        m.sweep([(-12, s*9, 47, 18, 21), (-9, s*32, 48, 19.8, 22),
                 (1, s*49, 48, 18.7, 19), (14, s*59, 47, 16.5, 16),
                 (23, s*62, 46, 11, 10.5)], 7, guide=Z)
        front = s < 0
        x, h = (42, 52) if front else (29, 46)
        m.sweep([(13, s*61, 47, 12.5, 12), (25, s*55, 46, 15.7, 15),
                 (33, s*36, 45, 15.2, 14.3), (x, s*14, h-3, 12.3, 12.4),
                 (x-1, -s*6, h+2, 10, 10), (29, -s*22, 62, 7, 8),
                 (21, -s*35, 65, 6.5, 10.7), (17, -s*46, 64, 3.7, 7)],
                8, 'ggggbggg', guide=Z)
        line(m, [(32, s*58, 41, .7), (45.9, s*36, 40, 1.45),
                 (x+10.5, s*14, h-8, .75)], 'bgb')


def buddha_arms(m):
    # Bare right shoulder, elbow well back, wrist rolling over the knee.
    m.sweep([(-7, -22, 118, 10, 10), (-6, -31, 114, 13, 12),
             (-4, -37, 102, 12.6, 10.9), (0, -42, 84, 9.6, 9.1),
             (7, -46, 76, 9.45, 8.7), (19, -49, 70, 9.1, 8.4),
             (31, -50, 64, 6.25, 6.8), (37, -50, 59, 5, 6.25)], 8)
    hand(m, [(35, -50, 61, 5.7, 5.1, 0), (40, -50, 55, 7.65, 4.65, 0),
             (42, -50, 49, 7.6, 4.1, .15), (42.6, -50, 41, 6.5, 3.12, 1),
             (38.45, -49.5, 31.45, 5.5, 1.86, 1)], -1)
    m.sweep([(39, -45, 56, 2.2), (42, -42.4, 51, 2.6),
             (43, -41.1, 46, 1.3)], 4)

    # Full sleeve on the left, with the hand relaxed palm up at centre.
    m.sweep([(-6, 20, 119, 11.8, 10), (-6, 30, 115, 15, 13.4),
             (-5, 38, 103, 14, 12), (-3, 43, 88, 13, 11.8),
             (3, 44, 77, 11.5, 11), (12, 39, 72, 10.4, 10.1),
             (19, 30, 70, 9.4, 9), (24, 19, 69, 7.3, 6.4),
             (26, 13, 69, 6.3, 4.7)], 8, 'gggggggbg')
    m.sweep([(25, 16, 69, 6.8, 4.75), (27, 9, 69, 8.8, 4.65),
             (28, 2, 68.5, 8.7, 4), (28, -6, 69, 7.45, 3),
             (27, -14, 70.4, 4.45, 1.9)], 6)
    line(m, [(32, 11, 70, 2.8), (35, 5, 72, 2.67), (35, -1, 73, 1.35)])


def buddha():
    m = Mesh('buddha')
    lotus(m, 57, 79)
    m.body([(30, -7, 21, 28), (49, -8, 29, 36), (66, -6, 25, 27),
            (80, -5, 21, 23), (94, -5, 22, 25), (110, -6, 24, 32),
            (120, -7, 21, 35), (126, -7, 16, 28), (130, -6, 12, 14),
            (145, -4, 11, 11)], 12)
    buddha_head(m)
    buddha_legs(m)
    buddha_arms(m)
    # Continuous selvedge, swept up from under the right arm, over the left
    # trapezius, and back down the shoulder blade.
    m.sweep([(-2, -26, 100, 1.5), (9, -20, 99, 2.2), (15.4, -11, 101, 2.35),
             (17.65, 0, 106, 2.45), (15.8, 10, 114, 2.5), (10.4, 16, 122, 2.6),
             (3, 18, 127, 2.8), (-7, 18, 129, 2.8), (-18, 16, 126, 2.5),
             (-26, 10, 119, 2.3), (-29.3, -4, 110, 2.2),
             (-23, -18, 103, 2), (-8, -26, 99, 1.55)], 4, 'g'+'h'*11+'g',
            guide=Z, ribs=(0, 2))
    line(m, [(6, -22, 95, 1), (15, -10, 95, 1.62), (17.6, 2, 98, 1.78),
             (15, 14, 105, 1.9), (10, 23, 116, 2.2),
             (5, 27, 124, 1.85), (-5, 28, 127, 1)], 'gbggggg')
    line(m, [(12, -13, 86, .75), (16.4, 0, 86, 1.45), (13.6, 12, 90, 1.6),
             (8, 21, 99, 1.8), (6, 29, 112, 1.1)], 'bgggg')
    return m


def ganesh_ear(m, s):
    # Fold the outer edge towards the viewer and sink the inner concha.
    outline = [(1, 16, 140), (4, 30, 150), (6, 44, 151), (4, 51, 145),
               (0, 52, 135), (-3, 48, 125), (-3, 46, 115),
               (0, 38, 104), (4, 29, 107), (7, 17, 120)]
    rows = []
    for scale, dx in ((.91, -8), (1, 0), (.78, 1.25)):
        rows.append(m.row([((x*.4 if dx < 0 else x)+dx,
                            s*(32+(y-32)*scale), 128+(z-128)*scale)
                           for x, y, z in outline]))
    center = m.row([(-2, s*30, 127)])[0]
    m.face(rows[0], 'g')
    a, b, c = rows
    for i in range(len(a)):
        m.face([a[i-1], a[i], b[i], b[i-1]], 'gghh')
        m.face([b[i-1], b[i], c[i], c[i-1]], 'hhgg')
        m.face([c[i-1], c[i], center], 'ggb')


def crown(m):
    # Broad diadem, fluted taper and a lotus-bud finial.
    m.turn((0, 0, 0), Z, [(149, 22), (152, 26.3), (155, 26.3), (158, 23),
                           (163, 24.2), (168, 20.5), (181, 12.6),
                           (184, 14), (187, 9)], 12, 'bhhbgghhg',
           edges=(1, 2, 3, 4, 6, 7))
    m.turn((0, 0, 0), Z, [(185, 7.2), (192, 8.5), (200, 1.8)], 8, 'bgh')
    for i in (-1, 0, 1):
        angle = i*pi/6
        out = X*cos(angle)+Y*sin(angle)
        bead(m, out*23.3+Z*161, Z*(10 if not i else 6.7),
             Z.cross(out)*5.7, out*(5.3 if not i else 4.2))


def ganesh_head(m):
    m.body([(103, 3, 13, 15), (111, 5, 18.5, 21), (121, 5, 22.5, 25),
            (132, 3, 24, 26.5), (141, 2, 25.3, 27.1), (149, 1, 23, 24.4),
            (155, 0, 19, 21)], 12)
    for s in (-1, 1):
        ganesh_ear(m, s)
        eyelid(m, s, [(24.4, 9.7, 132, .5), (23.77, 13, 131.15, 1.7),
                      (19.85, 17.2, 131.6, 1.45), (16, 21, 134, .41)])
        line(m, [(25.2, s*8, 135.5, .55), (23.45, s*14, 138.3, 1.23),
                 (15.5, s*22, 136.2, .42)], 'gbb')
    bead(m, (26.9, 0, 142), Z*4.6, Y*2.1, X*1.35)
    # The broken right tusk ends in a bevel, the whole one turns back up.
    m.sweep([(19, -12, 121, 5.3), (29, -15.5, 115, 4.18),
             (35, -17, 113.6, 3.1)], 6, 'ghh', guide=Z)
    m.sweep([(19, 12, 121, 5.45), (29, 15.5, 115, 4.45),
             (38, 17.6, 112.8, 2.96), (47, 18.5, 116.1, .69)], 6, 'ghhh', guide=Z)
    # A gentle S in profile, then an upward hook towards the modak.
    m.sweep([(18, 0, 135, 10.5, 8), (26, 0, 128, 12.2, 10.6),
             (31, -1, 119, 11.1, 10.6), (35, -2.5, 108, 9.85, 9.75),
             (39, -3, 97, 8.5, 8.7), (42, -1, 87, 7.9, 8),
             (44, 5, 80, 7.4, 7.6), (45, 13, 78, 6.85, 6.9),
             (45, 21, 81, 6.2, 6.35), (45, 25.5, 88, 5.25, 5.45),
             (45, 28, 95, 4.3, 4.75), (45, 34, 98.2, 4.7, 4.6)],
            8, 'g'*10+'bh', guide=Y)
    crown(m)


def ganesh_legs(m):
    # Right leg folded low along the seat, the left knee above the anklet.
    m.sweep([(-15, -9, 47, 17, 22), (-9, -29, 47, 18.4, 21),
             (0, -46, 47, 18, 18.6), (12, -54, 46, 16.8, 15.9),
             (23, -51, 45, 12.6, 12)], 7, guide=Z)
    m.sweep([(10, -53, 46, 12, 13), (23, -48, 46, 15.7, 15),
             (32, -34, 45, 14.6, 14), (38, -15, 43, 11.4, 12),
             (39, 4, 41, 8.6, 9), (37, 16, 41, 7.5, 10.8),
             (32, 28, 40.5, 4.6, 7.8)], 7, 'ggggbgg', guide=Z)
    m.sweep([(-14, 11, 46, 17, 21), (-9, 29, 49, 20.3, 19.6),
             (-1, 45, 55, 20, 18), (11, 51, 61, 17.75, 16.9),
             (20, 49, 61, 13.8, 13)], 7, guide=Z)
    m.sweep([(11, 51, 62, 13.9, 13), (21, 49, 59, 15.2, 14),
             (27, 42, 50, 12.3, 13), (27, 31, 42, 9.2, 10.7),
             (23, 23, 39, 8.2, 8), (16, 14, 38, 7, 10.9),
             (12, 4, 38, 4.6, 8)], 7, 'ggggbgg', guide=Z)


def bracelet(m, p, axis, r):
    m.turn(p, axis, [(-2.5, r), (0, r+1.8), (2.5, r)], 5, 'ghg', edges=(0, 2))


def attributes(m):
    # A flared crescent blade on the short haft, outside the right ear.
    m.turn((-3, -64, 103), (0, -.18, 1), [(0, 2.35), (42, 1.82)], 5, 'gh')
    m.plate([(-68, 133), (-73, 131), (-81, 125), (-84, 133), (-83, 141),
             (-79, 148), (-76, 143), (-71, 141), (-68, 141)], -5.9, .25, 'gh')
    # The eye of the rope stays open in silhouette, with the tail leaving
    # the fist below the little finger.
    rope = []
    for i in range(11):
        t = i*tau/11
        v = 1-cos(t)
        rope.append(ellipse((-3, 66+2*v+9.3*sin(t)*(.9-.26*cos(t)), 121+14*v),
                            X*2.04, (Y*sin(t)-Z*cos(t))*2.04, 3))
    m.loft(rope, 'h', loop=True)
    line(m, [(-3, 66, 125, 2), (-3, 66, 111, 2.45),
             (0, 70, 103, 1.25)], 'ghg')
    m.turn((44, 41, 0), Z, [(82, 6), (88, 8), (98, 1.4)], 7, 'bgh')


def ganesh_arms(m):
    for s in (-1, 1):
        m.sweep([(-10, s*21, 102, 11), (-13, s*35, 99, 11.7),
                 (-14, s*48, 91, 10), (-13, s*57, 90, 8.9),
                 (-9, s*63, 97, 8.1), (-5, s*66, 106, 6.7),
                 (-3, s*66, 114, 5.6)], 7)
        bracelet(m, (-5, s*66, 106), (.35, s*.14, 1), 7.05)
        m.sweep([(-4, s*66, 110, 6, 6), (-3, s*66, 116, 7.4, 8.1),
                 (-3, s*66, 122, 5.1, 6.1)], 6)
        line(m, [(0, s*61, 114, 2.65), (3, s*62, 118, 3.1),
                 (2, s*67, 120, 2.1)])
    # Foreground right hand in abhaya, fingers together, thumb apart.
    m.sweep([(0, -23, 102, 10), (6, -34, 98, 11.55), (11, -41, 86, 10.4),
             (17, -44, 77, 9.5), (26, -45, 76, 8.7), (34, -45, 82, 8.25),
             (39, -45, 92, 6.15)], 7)
    bracelet(m, (37, -45, 88), (.48, 0, 1), 7.5)
    hand(m, [(38, -45, 89, 6, 5.7, 0), (41, -45, 98, 9, 5.35, 0),
             (41.5, -45, 106, 8, 4.2, 1), (40, -44.6, 117, 6.7, 2.2, 1)], 1)
    m.sweep([(41, -39, 95, 3.25), (43, -35.9, 100, 3.35),
             (42, -33, 105, 1.59)], 4)
    # Upturned left hand cradles the sweet.
    m.sweep([(0, 23, 102, 10), (5, 34, 97, 11.6), (10, 41, 86, 10.5),
             (16, 47, 76, 9.58), (24, 49, 73, 9), (32, 48, 75, 8.42),
             (39, 45, 79, 6.4)], 7)
    bracelet(m, (35, 47, 77), (1, -.35, .55), 7.75)
    m.sweep([(36, 46, 78, 6.6, 5.6), (43, 42, 79, 9, 5.2),
             (50, 40, 81, 8.4, 4.5), (54, 40, 86, 6.45, 2.7)], 6, guide=Y)
    line(m, [(39, 48, 80, 2.5), (44, 49, 84, 3.2), (47, 48, 88, 1.9)])
    attributes(m)


def ganesh():
    m = Mesh('ganesh')
    lotus(m, 56, 75)
    m.body([(30, -6, 23, 29), (43, -5, 29, 35), (55, -1, 34, 38),
            (70, 2, 36, 39), (81, 2, 34.3, 36), (92, -1, 28, 31.7),
            (102, -4, 23.4, 32.3), (110, -5, 19, 27), (119, -4, 15, 18)], 12)
    ganesh_legs(m)
    ganesh_arms(m)
    ganesh_head(m)
    m.sweep([(1, -24, 110, 1.4), (14, -21, 102, 2.2), (23, -16, 93, 2.35),
             (31.6, -9, 85, 2.4), (35, 0, 82, 2.5), (31.6, 9, 85, 2.4),
             (23, 16, 93, 2.35), (14, 21, 102, 2.2), (1, 24, 110, 1.4)],
            3, 'h', ribs=(0,))
    bead(m, (36.8, 0, 78), Z*6.2, Y*5, X*3)
    return m


def export(m, limit, out):
    ob, dims = m.build()
    count = len(ob.data.loop_triangles)
    if dims[1] != .2 or count > limit:
        raise ValueError((m.name, dims, count, limit))
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.context.view_layer.update()
    path = out / (m.name+'.glb')
    options = dict(export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                   export_active_vertex_color_when_no_material=True, export_colors=True)
    props = bpy.ops.export_scene.gltf.get_rna_type().properties
    result = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format='GLB', use_selection=True,
        export_yup=True, export_materials='NONE', export_normals=True,
        export_texcoords=False, export_animations=False, export_cameras=False,
        export_lights=False, **{k: v for k, v in options.items() if k in props})
    if 'FINISHED' not in result:
        raise RuntimeError(m.name)

    # Check the actual GLB accessors as well as the Blender mesh.
    with path.open('rb') as stream:
        stream.seek(12)
        length, kind = struct.unpack('<I4s', stream.read(8))
        if kind != b'JSON':
            raise ValueError('Bad GLB header')
        doc = json.loads(stream.read(length))
    exported = 0
    low, high = [float('inf')]*3, [float('-inf')]*3
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            attrs = prim['attributes']
            if 'COLOR_0' not in attrs or 'NORMAL' not in attrs:
                raise ValueError(m.name+' missing colours or normals')
            exported += doc['accessors'][prim['indices']]['count']//3
            pos = doc['accessors'][attrs['POSITION']]
            low = list(map(min, low, pos['min']))
            high = list(map(max, high, pos['max']))
    if exported != count or doc.get('textures'):
        raise ValueError((m.name, exported, count))
    if max(abs(low[0]+high[0]), abs(low[2]+high[2]), abs(low[1]), abs(high[1]-.2)) > 1e-6:
        raise ValueError((m.name, 'exported bounds', low, high))
    return ob, dict(size_m=dims, triangles=count)


def sheet(scene, models, path):
    # All shading and placement below are for the contact sheet only.
    brass = bpy.data.materials.new('Satin brass')
    brass.use_nodes = True
    nodes = brass.node_tree.nodes
    shader = nodes.get('Principled BSDF')
    attr = nodes.new('ShaderNodeVertexColor')
    attr.layer_name = 'Col'
    brass.node_tree.links.new(attr.outputs['Color'], shader.inputs['Base Color'])
    shader.inputs['Metallic'].default_value = .81
    shader.inputs['Roughness'].default_value = .32

    for row, original in enumerate(models):
        original.data.materials.append(brass)
        for col, yaw in enumerate((0, pi/4, pi/2)):
            obj = original
            if col:
                obj = bpy.data.objects.new(original.name+'_view', original.data)
                scene.collection.objects.link(obj)
            pitch = pi/48
            direction = Vector((cos(yaw)*cos(pitch), -sin(yaw)*cos(pitch), sin(pitch)))
            rotation = direction.to_track_quat('Z', 'Y').inverted()
            points = [rotation @ v.co for v in obj.data.vertices]
            lo, hi = [Vector([fn(p[i] for p in points) for i in range(3)])
                      for fn in (min, max)]
            obj.rotation_mode = 'QUATERNION'
            obj.rotation_quaternion = rotation
            obj.scale = (10,)*3
            obj.location = Vector(((col-1)*2, 1.115-2.23*row, 0)) - (lo+hi)*5

    camera = bpy.data.cameras.new('Overview')
    scene.camera = bpy.data.objects.new('Overview', camera)
    scene.collection.objects.link(scene.camera)
    scene.camera.location = (0, 0, 18)
    camera.type = 'ORTHO'
    camera.ortho_scale = 6
    scene.world = bpy.data.worlds.new('Grey')
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get('Background')
    background.inputs['Color'].default_value = (.215, .215, .215, 1)
    scene.view_settings.view_transform = 'AgX'
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 40
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    for i, (position, power, w, h) in enumerate([
            ((-3.4, 4.6, 5.2), 680, 5.6, 3.2), ((4.3, 1, 3.6), 370, 1.7, 6),
            ((-.7, -4, 3.8), 170, 5, 1.1), ((1, 4, -2.8), 540, 6.2, 1.7)]):
        lamp = bpy.data.lights.new('Softbox'+str(i), 'AREA')
        lamp.energy = power
        lamp.shape = 'RECTANGLE'
        lamp.size, lamp.size_y = w, h
        obj = bpy.data.objects.new(lamp.name, lamp)
        scene.collection.objects.link(obj)
        obj.location = position
        obj.rotation_euler = (-Vector(position)).to_track_quat('-Z', 'Y').to_euler()
    scene.render.resolution_x = 3000
    scene.render.resolution_y = 2230
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main():
    root = Path(sys.argv[-1]).resolve()
    out = root / 'out'
    out.mkdir(exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.
    models, sizes = [], {}
    for make, limit in ((buddha, 2600), (ganesh, 2900)):
        mesh = make()
        obj, sizes[mesh.name] = export(mesh, limit, out)
        models.append(obj)
        print(mesh.name, sizes[mesh.name])
    with (root / 'sizes.json').open('w', encoding='utf8') as f:
        json.dump(sizes, f, indent=2)
        f.write('\n')
    sheet(scene, models, root / 'sheet.png')


if __name__ == '__main__':
    main()
