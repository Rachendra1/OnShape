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
W   = 36.0      # plate width (fits the 35.7 mm cradle)
TH  = 9.0       # plate thickness (original 7.5; extra gives a solid skin over the channel)
DY  = 76.2      # distance between the two inserts (3 pegboard holes). 50.8 also possible if you shrink WIN
WIN = 20.0      # drop-in window length for each insert
LOCK_START, LOCK_END = -29.0, 11.0   # lock zone of the donor channel (donor y coordinates)
Y0  = 6.0       # plate bottom edge to first window
TILT_ADD = 9.0  # extra upward cradle tilt (deg), on top of the ~16 deg already in Battery2
# ---------------- plate ----------------
lock_len = LOCK_END-LOCK_START
chan = WIN+lock_len
Lp = Y0+chan+DY+8.0
def cq_mesh(s,tol=0.02):
    import tempfile,os
    f=tempfile.mktemp(suffix='.stl'); cq.exporters.export(s,f,tolerance=tol,angularTolerance=0.05)
    m=trimesh.load(f); os.remove(f); return m
plate=(cq.Workplane('XY').box(W,Lp,TH,centered=(True,False,False))
       .edges('|Z').fillet(4.0).faces('>Z').edges().chamfer(1.6).faces('<Z').edges().chamfer(1.0))
plate=cq_mesh(plate)
# ---------------- channel cavity from donor ----------------
donor=trimesh.load('template_plate.stl')
box=trimesh.creation.box(extents=[24,LOCK_END+1-LOCK_START,TH+2],transform=T_([0,(LOCK_START+LOCK_END+1)/2,TH/2]))
lock=box.difference(donor,engine=E)
lock=lock.intersection(trimesh.creation.box(extents=[24,60,6.7+1.0],transform=T_([0,0,(6.7-1.0)/2])),engine=E) # keep cavity only below the skin
win=trimesh.creation.box(extents=[23.0,WIN,7.7],transform=T_([0,LOCK_START-WIN/2,(6.7-1.0)/2]))
cav=lock.union(win,engine=E)
def cav_at(s): return cav.copy().apply_transform(T_([0,Y0+WIN-LOCK_START+s,0]))
cavities=[cav_at(0),cav_at(DY)]
print('plate',plate.extents.round(1),'channels',[c.bounds[:,1].round(1).tolist() for c in cavities])
def finish(solid,name):
    for c in cavities: solid=solid.difference(c,engine=E)
    solid=solid.intersection(trimesh.creation.box(extents=[200,500,200],transform=T_([0,200,100])),engine=E)   # nothing behind z=0
    solid.export(name); print(name,'watertight',solid.is_watertight,solid.extents.round(1),round(solid.volume/1000,1),'cm3'); return solid
def prism(pts_yz,x0,t):
    m=trimesh.creation.extrude_polygon(Polygon(pts_yz),height=t)
    m.apply_transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0],[0,0,0,1.]])); return m
# ---------------- tool mount ----------------
a=trimesh.load('assembly1_export.stl'); sh,pl=sorted(a.split(only_watertight=False),key=lambda p:-p.volume)
f=np.array([0,-0.077,0.997]); f/=np.linalg.norm(f); x_=np.array([1,0,0.]); y_=np.cross(f,x_); R=np.vstack([x_,y_,f])
def tf(m): m=m.copy(); m.vertices=m.vertices@R.T; return m
sh2=tf(sh); sh2.apply_translation([-sh2.centroid[0], (Y0+chan+DY-20)-sh2.centroid[1], TH-0.3-sh2.bounds[0][2]])
# collar: stepped chamfer (0.25 mm steps) around the shaft base
sec=sh2.section(plane_origin=[0,0,TH+0.8],plane_normal=[0,0,1])
poly=max((Polygon(e[:,:2]) for e in sec.discrete),key=lambda q:q.area)
collar=None; n=12; CH=3.0; OFF=3.0
for k in range(n):
    d=OFF*(1-(k+1)/n); layer=trimesh.creation.extrude_polygon(poly.buffer(d,resolution=16),height=CH/n+0.01)
    layer.apply_translation([0,0,TH-0.3+k*CH/n]); collar=layer if collar is None else collar.union(layer,engine=E)
tool=plate.union(collar,engine=E).union(sh2,engine=E)
finish(tool,'tool_mount_v2.stl')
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
finish(cr,'battery_cradle_v2.stl')
