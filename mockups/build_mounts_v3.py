"""v2: parametric two-insert pegboard mounts, flat front.
Channel profile is taken from Trevor's Template_Plate.stl (proven fit). Everything else is built here.
Frame: x = width, y = up the board, z = out from the board (z=0 is the pegboard face, z=T is the flat front).
Run: python3 build_mounts_v2.py
"""
import trimesh, numpy as np, cadquery as cq
from shapely.geometry import Polygon
from trimesh.transformations import translation_matrix as T_, rotation_matrix as Rm
E='manifold'
# ---------------- parameters ----------------
W   = 36.0      # plate width
TH  = 9.0       # plate thickness (donor plate was 7.5; extra gives a 1.5 mm skin over the channel)
DY  = 101.6     # distance between the two inserts = 4 pegboard holes (min ~86 with ~40 mm windows)
WIN = 40.0      # drop-in window for the upper insert (folded ridge is ~36 mm long)
LEAD= 9.0       # wide lead-in at the open bottom end of the lower channel
LOCK= 40.0      # lock zone length (= donor channel from y=-29 to y=11)
ROOF= 7.5       # channel roof height for the ridge peak (donor lets the peak reach ~7.4)
TILT_ADD = 9.0  # extra upward cradle tilt (deg), on top of the ~16 deg already in Battery2
# ---------------- plate ----------------
sA = LEAD+LOCK-40+0          # shift: donor y=-29-LEAD -> plate y=0
sA = 29+LEAD                 # donor y -(29+LEAD) -> plate 0
sB = sA+DY
Lp = 11+sB+8.0
def cq_mesh(s,tol=0.02):
    import tempfile,os
    f=tempfile.mktemp(suffix='.stl'); cq.exporters.export(s,f,tolerance=tol,angularTolerance=0.05)
    m=trimesh.load(f); os.remove(f); return m
plate=(cq.Workplane('XY').box(W,Lp,TH,centered=(True,False,False))
       .edges('|Z').fillet(4.0).faces('>Z').edges().chamfer(1.6).faces('<Z').edges().chamfer(1.0))
plate=cq_mesh(plate)
# ---------------- channel cavity from donor ----------------
donor=trimesh.load('template_plate.stl')
def donor_cav(y0,y1):
    box=trimesh.creation.box(extents=[24,y1-y0,TH+2],transform=T_([0,(y0+y1)/2,TH/2]))
    c=box.difference(donor,engine=E)
    c=c.intersection(trimesh.creation.box(extents=[24,y1-y0+2,7.7],transform=T_([0,(y0+y1)/2,(6.7-1.0)/2])),engine=E)   # keep what is below the 6.7 roof
    strip=trimesh.creation.box(extents=[4.4,y1-y0,ROOF+1.0],transform=T_([0,(y0+y1)/2,(ROOF-1.0)/2]))               # ridge-peak clearance up to ROOF
    return c.union(strip,engine=E)
cavA=donor_cav(-(29+LEAD)-1.0,11.0)                      # open at the bottom end (plate y<0)
cavB=donor_cav(-29.0,11.0)
win=trimesh.creation.box(extents=[23.0,WIN,6.7+1.0],transform=T_([0,-29-WIN/2,(6.7-1.0)/2]))
winstrip=trimesh.creation.box(extents=[4.4,WIN,ROOF+1.0],transform=T_([0,-29-WIN/2,(ROOF-1.0)/2]))
cavB=cavB.union(win,engine=E).union(winstrip,engine=E)
cavities=[cavA.copy().apply_transform(T_([0,sA,0])), cavB.copy().apply_transform(T_([0,sB,0]))]
print('plate',plate.extents.round(1),'channel A y',cavities[0].bounds[:,1].round(1).tolist(),'channel B y',cavities[1].bounds[:,1].round(1).tolist())
def finish(solid,name):
    for c in cavities: solid=solid.difference(c,engine=E)
    solid=solid.intersection(trimesh.creation.box(extents=[200,500,200],transform=T_([0,200,100])),engine=E)
    solid.export(name); print(name,'watertight',solid.is_watertight,solid.extents.round(1),round(solid.volume/1000,1),'cm3'); return solid
def prism(pts_yz,x0,t):
    m=trimesh.creation.extrude_polygon(Polygon(pts_yz),height=t)
    m.apply_transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0],[0,0,0,1.]])); return m
# ---------------- tool mount ----------------
a=trimesh.load('assembly1_export.stl'); sh,pl=sorted(a.split(only_watertight=False),key=lambda p:-p.volume)
f=np.array([0,-0.077,0.997]); f/=np.linalg.norm(f); x_=np.array([1,0,0.]); y_=np.cross(f,x_); R=np.vstack([x_,y_,f])
def tf(m): m=m.copy(); m.vertices=m.vertices@R.T; return m
sh2=tf(sh); sh2.apply_translation([-sh2.centroid[0], (Lp-8-20)-sh2.centroid[1], TH-0.3-sh2.bounds[0][2]])
# collar: stepped chamfer (0.25 mm steps) around the shaft base
sec=sh2.section(plane_origin=[0,0,TH+0.8],plane_normal=[0,0,1])
poly=max((Polygon(e[:,:2]) for e in sec.discrete),key=lambda q:q.area)
collar=None; n=12; CH=3.0; OFF=3.0
for k in range(n):
    d=OFF*(1-(k+1)/n); layer=trimesh.creation.extrude_polygon(poly.buffer(d,resolution=16),height=CH/n+0.01)
    layer.apply_translation([0,0,TH-0.3+k*CH/n]); collar=layer if collar is None else collar.union(layer,engine=E)
tool=plate.union(collar,engine=E).union(sh2,engine=E)
finish(tool,'tool_mount_v3.stl')
# ---------------- battery cradle ----------------
c=trimesh.load('battery2_cradle_repaired.stl'); c.apply_translation([-16.0,0,0])
c.apply_translation([0,(Lp-3.0)-c.bounds[1][1]-0,TH-7.3])
piv=np.array([0,c.bounds[0][1],TH]); c.apply_transform(T_(piv)@Rm(np.radians(-TILT_ADD),[1,0,0])@T_(-piv))
# keep top of cradle inside the plate end
over=c.bounds[1][1]-(Lp-1.0)
if over>0: c.apply_translation([0,-over,0])
print('cradle',c.bounds.round(1).tolist())
# gusset ribs follow the cradle's underside: base on plate, apex at the far underside corner
V=c.vertices; zs=np.linspace(TH+1.5,c.bounds[1][2]*0.85,12)
low=np.array([[V[(V[:,2]>=z-1.5)&(V[:,2]<z+1.5)][:,1].min(),z] for z in zs])
B=low[0]; C=low[-1]; A=np.array([B[0]-30.0,TH])
g=[prism([tuple(A),(B[0]+0.5,TH),tuple(C+np.array([0.5,0.0]))],x0,4) for x0 in (-17,13)]
cr=plate.union(c,engine=E)
for gg in g: cr=cr.union(gg,engine=E)
finish(cr,'battery_cradle_v3.stl')
# ---------------- test pieces (print these first) ----------------
def test_piece(cav,y_lo,y_hi,name):
    L=y_hi-y_lo
    p=(cq.Workplane('XY').box(W,L,TH,centered=(True,False,False)).edges('|Z').fillet(4.0).faces('>Z').edges().chamfer(1.6).faces('<Z').edges().chamfer(1.0))
    p=cq_mesh(p); p.apply_translation([0,y_lo,0])
    p=p.difference(cav,engine=E); p.export(name); print(name,'watertight',p.is_watertight,p.extents.round(1),round(p.volume/1000,1),'cm3'); return p
cA=cavities[0]; cB=cavities[1]
test_piece(cA,0.0,sA+11+8,'test_piece_A_open_end.stl')       # open bottom end + lock zone (about 57 mm)
test_piece(cB,sB-29-WIN-6,sB+11+8,'test_piece_B_window.stl')  # drop-in window + lock zone (about 91 mm)
