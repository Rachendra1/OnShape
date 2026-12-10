"""Birdie bird HEAD from the logo: the logo's own side-profile outline is extruded, domed
(intersected with a big sphere, mirrored front/back), and the logo's WHITE areas are cut away
as deep recesses (a thin web stays so nothing floats); RED areas are a shallow recess.
Beak points +X, up is +Z. Units mm.  python3 models/birdie_head.py models/birdie_logo.png <outdir>"""
import sys, cv2, numpy as np
from build123d import *

img_path, out = sys.argv[1], sys.argv[2]
img = cv2.imread(img_path); H, W = img.shape[:2]
b, g, r = [img[..., i].astype(int) for i in range(3)]
lum = (b + g + r) / 3
white = lum > 200
red = (r > 90) & (r - g > 45) & (r - b > 45)
n, lab = cv2.connectedComponents(white.astype(np.uint8), connectivity=4)
border = {*lab[0, :], *lab[-1, :], *lab[:, 0], *lab[:, -1]} - {0}
fg = ~np.isin(lab, list(border))
fg[640:, :] = False                                   # drop the BIRDIE banner
nc, cl, st, _ = cv2.connectedComponentsWithStats(fg.astype(np.uint8), connectivity=8)
big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); head_mask = cl == big     # head only (drops "LET'S GO")
ys, xs = np.where(head_mask)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
SC = 80.0 / (x1 - x0)                                 # head ~80 mm long
cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
def P(x, y): return Vector((x - cx) * SC, (cy - y) * SC, 0)

def clean(m, k=3):
    m = m.astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))

def faces(mask, eps=1.6, minarea=60):
    cs, hier = cv2.findContours(clean(mask), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    res = []
    if hier is None: return res
    for i, c in enumerate(cs):
        if hier[0][i][3] != -1 or cv2.contourArea(c) < minarea: continue
        wire = lambda cc: Wire.make_polygon([P(*p) for p in cv2.approxPolyDP(cc, eps, True)[:, 0, :]], close=True)
        holes, j = [], hier[0][i][2]
        while j != -1:
            if cv2.contourArea(cs[j]) >= minarea: holes.append(wire(cs[j]))
            j = hier[0][j][0]
        try: res.append(Face(wire(c), holes))
        except Exception as e: print("skip face", e)
    return res

def prism(mask, z0, z1):
    return [Solid.extrude(Pos(0, 0, z0) * f, Vector(0, 0, z1 - z0)) for f in faces(mask)]

T = 20.0                                              # half-thickness at the centre
Lx = (x1 - x0) * SC / 2
R = (Lx ** 2 + (T) ** 2) / (2 * T) * 0.95            # dome sphere: height T at centre, ~0 at the ends
dome = Pos(0, 0, T - R) * Sphere(R) & Pos(0, 0, R - T) * Sphere(R)   # lens, thickness 2T
body = None
for s in prism(head_mask, -T - 1, T + 1):
    body = s if body is None else body + s
body = body & dome

whiteI = white & head_mask & ~red
redI = red & head_mask
# remove the thin anti-aliased fringe: only keep sizeable white/red regions
for s in prism(whiteI, 5.0, T + 2): body = body - s
for s in prism(whiteI, -T - 2, -5.0): body = body - s
for s in prism(redI, 11.0, T + 2): body = body - s
for s in prism(redI, -T - 2, -11.0): body = body - s

stand = Pos(0, 0, 0) * Cylinder(14, 16, align=(Align.CENTER, Align.CENTER, Align.MIN))
head = Rot(90, 0, 0) * body                            # profile -> XZ plane, thickness along Y
zmin = head.bounding_box().min.Z
head = Pos(0, 0, 14 - zmin) * head
plinth = Pos(0, 0, 0) * Cylinder(30, 4, align=(Align.CENTER, Align.CENTER, Align.MIN)) + \
         Pos(0, 0, 0) * Cylinder(10, 18, align=(Align.CENTER, Align.CENTER, Align.MIN))
result = head + plinth
export_step(result, f"{out}/birdie_head.step"); export_stl(result, f"{out}/birdie_head.stl")
bb = result.bounding_box(); print("bbox", bb.min, bb.max, "valid", result.is_valid, "solids", len(result.solids()))
