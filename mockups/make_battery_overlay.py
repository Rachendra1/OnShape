"""Battery (from Trevor's Ryobi_Single_Holder_vert_tools_2, rotated so the tower is +z) placed on the braced 8 deg mount
where the tool would seat. Outputs battery_on_mount.glb (mount blue, battery orange), battery_ghost.stl and a render."""
import trimesh,numpy as np
from shapely.geometry import Polygon
E='manifold'
H=trimesh.load('holder_vert_tools_2_aligned.stl')       # tower along +z, round end toward +y
import sys
DEG=sys.argv[1] if len(sys.argv)>1 else '8'
M=trimesh.load(f'tool_variants/tool_mount_v4_{DEG}deg_braced.stl')
XC,YC,Z_T2,Z_T1=44.25,102.2,46.4,55.3                    # tower centre, tier-2 top, tier-1 top (measured)
def sect(z):
    s=H.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); return max((Polygon(e[:,:2]) for e in s.discrete),key=lambda q:q.area)
t2=sect(42.0); t2=t2.intersection(Polygon([(0,0),(100,0),(100,150),(0,150)]))   # drop wall flange
body=trimesh.creation.extrude_polygon(t2,height=60.0); body.apply_translation([0,0,Z_T2-60.0])
top=H.slice_plane([0,0,Z_T2],[0,0,1],cap=True)           # real tier-1 platform + tower
top=top.slice_plane([0,150,0],[0,-1,0],cap=True)
bat=body.union(top,engine=E)
# mount frame: shaft axis a, up-the-board perpendicular p
c=[M.section(plane_origin=[0,0,z],plane_normal=[0,0,1]) for z in (34,47)]
c=[np.r_[np.array(max((Polygon(e[:,:2]) for e in q.discrete),key=lambda g:g.area).centroid.coords[0]),z] for q,z in zip(c,(34,47))]
a=(c[1]-c[0]); a[0]=0; a/=np.linalg.norm(a)
p=np.array([0,a[2],-a[1]]); x=np.array([1.,0,0])
V=M.vertices[M.vertices[:,2]>12]; tip=(V@a).max()
s=M.section(plane_origin=[0,0,40],plane_normal=[0,0,1]); P=max(s.discrete,key=len); u=P@p; uc=(u.min()+u.max())/2
xc=(P[:,0].min()+P[:,0].max())/2
Pl=M.vertices[(M.vertices[:,2]<9.01)&(M.vertices[:,1]>150)]
t_seat=max(tip-43.7-8.9,(Pl@a).max()); print("a",a.round(3),"tip",round(tip,1),"plate",round((Pl@a).max(),1),"t_seat",round(t_seat,1))
v=bat.vertices; bat.vertices=np.outer(v[:,0]-XC+xc,x)+np.outer(uc+(v[:,1]-YC),p)+np.outer(t_seat+(v[:,2]-Z_T2),a)
bat.export(f'tool_variants/battery_ghost_{DEG}deg.stl')
print('battery/mount overlap (cm3, tower vs shaft expected):',round(bat.intersection(M,engine=E).volume/1000,1))
M.visual.face_colors=[90,130,200,255]; bat.visual.face_colors=[235,140,40,110]
sc=trimesh.Scene(); sc.add_geometry(M,node_name='mount'); sc.add_geometry(bat,node_name='battery'); sc.export(f'tool_variants/battery_on_mount_{DEG}deg.glb')
