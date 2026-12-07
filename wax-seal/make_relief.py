"""Turn a 3D skull (or any) mesh into a deep wax-seal stamp head.

The front part of the model is sliced off and becomes a cavity in the stamp
face, so the wax comes out as a 3D half-skull. The cavity is built as a
height field (one depth per point of the face), so it has no undercuts and
the wax can always pull out.

    python3 make_relief.py skull.stl --front -y --up +z --depth 5 --out build/skull

Writes <out>_head.stl (print face-up), <out>_wax.png (simulated impression)
and <out>_height.npy (the relief, in mm).
"""
import argparse, os, re
import numpy as np
import trimesh
import manifold3d as mf
from PIL import Image, ImageDraw
from scipy import ndimage

AX = {"+x": [1, 0, 0], "-x": [-1, 0, 0], "+y": [0, 1, 0], "-y": [0, -1, 0],
      "+z": [0, 0, 1], "-z": [0, 0, -1]}

p = argparse.ArgumentParser()
p.add_argument("mesh")
p.add_argument("--front", default="-y", help="direction the face looks in the source model")
p.add_argument("--up", default="+z", help="direction of the top of the head in the source model")
p.add_argument("--face_d", type=float, default=30.0, help="seal face diameter, mm")
p.add_argument("--fill", type=float, default=0.95, help="skull height as a fraction of the area inside the border")
p.add_argument("--keep", type=float, default=0.35, help="fraction of the skull's depth kept (0.5 = front half)")
p.add_argument("--depth", type=float, default=7.0, help="deepest point of the cavity, mm")
p.add_argument("--head_h", type=float, default=20.0)
p.add_argument("--rim_w", type=float, default=1.6, help="raised rim in the wax, mm (0 for none)")
p.add_argument("--rim_depth", type=float, default=1.2)
p.add_argument("--pin_d", type=float, default=8.0)
p.add_argument("--pin_depth", type=float, default=8.0)
p.add_argument("--fit", type=float, default=0.25)
p.add_argument("--res", type=float, default=0.06, help="grid spacing, mm")
p.add_argument("--smooth", type=float, default=0.06, help="blur radius, mm (softens print-hostile spikes)")
p.add_argument("--draft", type=float, default=7.0,
               help="minimum wall taper in degrees from vertical (0 = off); eases wax release")
p.add_argument("--out", default="build/relief")
a = p.parse_args()
os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)

# ---- load and orient: face looks +Z, top of head is +Y ----
m = trimesh.load(a.mesh, force="mesh")
f, u = np.array(AX[a.front], float), np.array(AX[a.up], float)
x = np.cross(u, f)
R = np.eye(4); R[:3, :3] = np.vstack([x, u, f])
m.apply_transform(R)
lo, hi = m.bounds
m.apply_translation([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -hi[2]])  # front at z=0

inner_r = a.face_d / 2 - 0.4 - a.rim_w - 0.8           # room inside the rim
ext = m.extents
scale = (2 * inner_r * a.fill) / max(ext[0], ext[1])
m.apply_scale(scale)
print(f"skull scaled x{scale:.3f}: {m.extents[0]:.1f} wide, {m.extents[1]:.1f} tall, "
      f"{m.extents[2]:.1f} deep (mm)")

# ---- height field of the front surface ----
R0 = a.face_d / 2
n = int(round(a.face_d / a.res)) + 1
g = np.linspace(-R0, R0, n)
X, Y = np.meshgrid(g, g)                                # rows = y, cols = x
orig = np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, 1.0)])
dirs = np.tile([0, 0, -1.0], (X.size, 1))
loc, idx, _ = m.ray.intersects_location(orig, dirs, multiple_hits=False)
z = np.full(X.size, -np.inf); z[idx] = loc[:, 2]
z = z.reshape(X.shape)
zcut = -a.keep * m.extents[2]
h = np.clip(z - zcut, 0, None)
h[~np.isfinite(h)] = 0
if a.smooth > 0:
    h = ndimage.gaussian_filter(h, a.smooth / a.res)
h *= a.depth / h.max()
r = np.hypot(X, Y)
h[r > inner_r + 0.6] = 0

def add_draft(h, deg):
    """Slope every wall at least `deg` from vertical: the relief becomes
    k-Lipschitz (k = 1/tan(deg)) by widening each wall at its foot, so no
    detail is cut away from the top of the relief."""
    if deg <= 0: return h
    k = 1 / np.tan(np.radians(deg))
    rad = int(np.ceil(h.max() / k / a.res)) + 1
    yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]
    cone = -k * np.hypot(xx, yy) * a.res
    return ndimage.grey_dilation(h, structure=cone)

def steepest(h):
    gy, gx = np.gradient(h, a.res); return np.degrees(np.arctan(1 / max(np.hypot(gx, gy).max(), 1e-9)))
print(f"steepest wall before taper: {steepest(h):.1f} deg from vertical")
h = add_draft(h, a.draft)
print(f"steepest wall after taper:  {steepest(h):.1f} deg from vertical")
np.save(a.out + "_height.npy", h)

# rim + dotted ring, as cavities (raised in the wax)
rim = np.zeros_like(h)
if a.rim_w > 0:
    ro = R0 - 0.4
    rim[(r <= ro) & (r >= ro - a.rim_w)] = a.rim_depth
    rim = add_draft(rim, a.draft)
wax_h = np.maximum(h, rim)                              # relief as seen in the wax

# ---- build the head: cylinder ∩ height-field block, minus pin hole ----
top = a.head_h - wax_h[:, ::-1]                         # mirror x for the stamp
def heightfield_solid(xs, ys, top, z0):
    ny, nx = top.shape
    XX, YY = np.meshgrid(xs, ys)
    vt = np.column_stack([XX.ravel(), YY.ravel(), top.ravel()])
    vb = np.column_stack([XX.ravel(), YY.ravel(), np.full(top.size, z0)])
    V = np.vstack([vt, vb]); off = top.size
    I = np.arange(top.size).reshape(ny, nx)
    a_, b_, c_, d_ = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    F = [np.column_stack([a_, b_, c_]), np.column_stack([a_, c_, d_]),          # top (+z)
         np.column_stack([a_, c_, b_]) + off, np.column_stack([a_, d_, c_]) + off]  # bottom
    ring = np.concatenate([I[0, :], I[1:, -1], I[-1, -2::-1], I[-2:0:-1, 0]])   # CCW from above
    nxt = np.roll(ring, -1)
    F += [np.column_stack([ring, ring + off, nxt]), np.column_stack([nxt, ring + off, nxt + off])]
    return V, np.vstack(F)

V, F = heightfield_solid(g, g, top, -1.0)
hf = mf.Manifold(mf.Mesh(vert_properties=V.astype(np.float32), tri_verts=F.astype(np.uint32)))
assert hf.status() == mf.Error.NoError, hf.status()
seg = 192
body = mf.Manifold.cylinder(a.head_h - 0.8, R0, R0, seg) + \
       mf.Manifold.cylinder(0.8, R0, R0 - 0.8, seg).translate([0, 0, a.head_h - 0.8])
head = body ^ hf
head = head - mf.Manifold.cylinder(a.pin_depth + 0.01, a.pin_d / 2 + a.fit, a.pin_d / 2 + a.fit, 64).translate([0, 0, -0.01])
mesh = head.to_mesh()
out = trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts)
out.export(a.out + "_head.stl")
print(f"head: {len(out.faces)} triangles, watertight={out.is_watertight}, -> {a.out}_head.stl")

# ---- simulated wax impression ----
px_mm = 1 / a.res
W = n + int(16 * px_mm); pad = (W - n) // 2
H = np.zeros((W, W)); H[pad:pad + n, pad:pad + n] = wax_h
yy, xx = np.mgrid[0:W, 0:W]
rr = np.hypot(xx - W / 2, yy - W / 2) / px_mm
ang = np.arctan2(yy - W / 2, xx - W / 2)
edge = R0 + 3.5 + 0.9 * np.sin(5 * ang + 1) + 0.6 * np.sin(9 * ang + 2) + 0.4 * np.sin(13 * ang)
base = np.where(rr < R0, 2.0, np.clip((edge - rr) * 0.8, 0, 2.0) + np.clip(R0 + 0.6 - rr, 0, 1) * 0.6)
Hs = ndimage.gaussian_filter(base, 1.5) + H
Hs = Hs[::-1, :]                                        # image rows run top-down
gy, gx = np.gradient(Hs * px_mm)
nrm = np.dstack([-gx, -gy, np.ones_like(Hs)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
L = np.array([-0.5, 0.6, 0.62]); L /= np.linalg.norm(L)
Hv = (L + [0, 0, 1]); Hv /= np.linalg.norm(Hv)
diff = np.clip((nrm * L).sum(2), 0, 1); spec = np.clip((nrm * Hv).sum(2), 0, 1) ** 40
ao = np.clip(1 - 0.35 * (ndimage.gaussian_filter(Hs, 8) - Hs), 0.4, 1)   # darken crevices
img = np.array([128, 14, 22]) / 255 * ((0.2 + 0.85 * diff) * ao)[..., None] + 0.45 * spec[..., None]
inside = (edge - rr)[::-1, :] > 0
paper = np.array([245, 238, 220]) / 255
img = np.where(inside[..., None], img, paper * (1 - 0.25 * np.exp(-np.clip(rr - edge, 0, 9)[::-1, :] / 1.5))[..., None])
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((900, 900), Image.LANCZOS).save(a.out + "_wax.png")
print("wax preview ->", a.out + "_wax.png")
