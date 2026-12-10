"""Builds two-insert pegboard mounts from Trevor's exported meshes.
Run:  python3 build_mounts.py   (needs trimesh, manifold3d, numpy, shapely, scipy)
Frame: plate x=width, y=length (up the board, channel opens at y=-30), z=0 pegboard side, z=7.5 front face.
"""
import trimesh, numpy as np
from shapely.geometry import Polygon
from trimesh.transformations import translation_matrix as T, rotation_matrix as Rm
PITCH=25.4; DY=2*PITCH            # distance between the two inserts
TILT_ADD=9.0                      # extra upward tilt for the cradle (was ~16 deg -> ~25)
E='manifold'
hook=trimesh.load('thin_hook_base.stl')

def keep(m,lo,hi):
    return m.intersection(trimesh.creation.box(extents=[40,hi-lo,40],transform=T([0,(lo+hi)/2,10])),engine=E)
def base():
    low=keep(hook,-100,16); up=hook.copy().apply_transform(T([0,DY,0]))
    fill=trimesh.creation.box(extents=[30,DY-46+0.2,7.5],transform=T([0,(16-30+DY)/2,3.75]))
    b=low.union(fill,engine=E).union(up,engine=E)
    win=trimesh.creation.box(extents=[14,16,8.5],transform=T([0,-30+DY+8,3.75]))
    return b.difference(win,engine=E)
def prism(pts_yz,x0,t):
    m=trimesh.creation.extrude_polygon(Polygon(pts_yz),height=t)   # xy plane, extruded in z
    M=np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0],[0,0,0,1.]])         # (px,py,pz)->(x=pz+x0,y=px,z=py)
    m.apply_transform(M); return m
def clip_back(m):                 # nothing may poke behind the pegboard face
    return m.intersection(trimesh.creation.box(extents=[200,400,200],transform=T([0,100,100])),engine=E)
B=base()
# ---------- tool mount: shaft from Assembly 1 on the new base ----------
a=trimesh.load('assembly1_export.stl'); sh,pl=sorted(a.split(only_watertight=False),key=lambda p:-p.volume)
f=np.array([0,-0.077,0.997]); f/=np.linalg.norm(f); x_=np.array([1,0,0.]); y_=np.cross(f,x_)
R=np.vstack([x_,y_,f])
def tf(m):
    m=m.copy(); m.vertices=m.vertices@R.T; return m
sh2,pl2=tf(sh),tf(pl)
dz=7.5-pl2.bounds[1][2]; dy=-30-pl2.bounds[0][1]; dx=-pl2.centroid[0]
sh2.apply_translation([dx,dy,dz])
print('shaft bounds',sh2.bounds.round(1).tolist())
ylo=sh2.bounds[0][1]
g=[prism([(ylo-22,7.5),(ylo+1,7.5),(ylo+1,7.5+30)],x0,4) for x0 in (-9,5)]
tool=B.union(sh2,engine=E)
for gg in g: tool=tool.union(gg,engine=E)
tool.export('tool_mount_v1.stl'); print('tool',tool.is_watertight,tool.extents.round(1),round(tool.volume/1000,1),'cm3')
# ---------- battery cradle: repaired Battery2 cradle, tilted up, on the new base ----------
c=trimesh.load('battery2_cradle_repaired.stl')
c.apply_translation([-16.0,15.3,0])                   # same spot on the plate as before
piv=np.array([0,c.bounds[0][1],7.3])
c.apply_transform(T(piv)@Rm(np.radians(-TILT_ADD),[1,0,0])@T(-piv))
cb=c.bounds; print('cradle bounds',cb.round(1).tolist())
yl=cb[0][1]
g2=[prism([(yl-22,7.5),(yl+1,7.5),(yl+1,7.5+26)],x0,4) for x0 in (-13,9)]
cr=B.union(c,engine=E)
for gg in g2: cr=cr.union(gg,engine=E)
cr=clip_back(cr)
cr.export('battery_cradle_v1.stl'); print('cradle',cr.is_watertight,cr.extents.round(1),round(cr.volume/1000,1),'cm3')
