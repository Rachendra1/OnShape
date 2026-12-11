"""v4: parametric two-insert pegboard mounts, flat front.
v4 changes (Trevor, after slicing v3): every channel roof is one height, ROOF = 6.65 (same as the Template_Plate lock zone),
so the window no longer finishes a layer after the lock zone; and the 4.4 mm centre groove up to 7.5 mm is removed (not in his models).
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
ROOF= 6.65      # single channel roof height everywhere = Template_Plate lock-zone roof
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
    return c.intersection(trimesh.creation.box(extents=[24,y1-y0+2,ROOF+1.0],transform=T_([0,(y0+y1)/2,(ROOF-1.0)/2])),engine=E)   # one flat roof at ROOF
cavA=donor_cav(-(29+LEAD)-1.0,11.0)                      # open at the bottom end (plate y<0)
cavB=donor_cav(-29.0,11.0)
win=trimesh.creation.box(extents=[23.0,WIN,ROOF+1.0],transform=T_([0,-29-WIN/2,(ROOF-1.0)/2]))
cavB=cavB.union(win,engine=E)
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
finish(tool,'tool_mount_v4.stl')
# ---------------- tool mount angle / flip variants (Trevor 2026-12-10) ----------------
# Base shaft tilts about 8 deg up from square to the plate. Variants add 0/3/6/9 deg more upward tilt,
# and 'flip' turns the shaft 180 deg about its own axis (for tools whose battery goes in the other way).
import os
def shaft_variant(add_deg,flip):
    s=sh2.copy()
    base=s.section(plane_origin=[0,0,TH+1.0],plane_normal=[0,0,1])
    bp=max((Polygon(e[:,:2]) for e in base.discrete),key=lambda q:q.area)
    root=trimesh.creation.extrude_polygon(bp,height=TH+1.5-3.0); root.apply_translation([0,0,3.0])   # root into plate so tilting leaves no gap
    s=s.union(root,engine=E)
    cs=[s.section(plane_origin=[0,0,z],plane_normal=[0,0,1]).centroid for z in (TH+5,TH+40)]
    piv=np.array([cs[0][0],cs[0][1]-5*(cs[1][1]-cs[0][1])/35,TH]); ax=(cs[1]-cs[0])/np.linalg.norm(cs[1]-cs[0])
    if flip: s.apply_transform(Rm(np.pi,ax,piv))
    s.apply_transform(Rm(np.radians(-add_deg),[1,0,0],piv))
    s=s.intersection(trimesh.creation.box(extents=[200,500,200],transform=T_([0,200,100+2.0])),engine=E)  # nothing below z=2
    sec=s.section(plane_origin=[0,0,TH+0.8],plane_normal=[0,0,1]); pg=max((Polygon(e[:,:2]) for e in sec.discrete),key=lambda q:q.area)
    col=None
    for k in range(n):
        d=OFF*(1-(k+1)/n); L=trimesh.creation.extrude_polygon(pg.buffer(d,resolution=16),height=CH/n+0.01)
        L.apply_translation([0,0,TH-0.3+k*CH/n]); col=L if col is None else col.union(L,engine=E)
    return s.union(col,engine=E)
os.makedirs('tool_variants',exist_ok=True)
for flip in (False,True):
    for add in (0,):   # 11/14/17 deg dropped (Trevor 2026-12-11: brace solves it)
        nm=f"tool_variants/tool_mount_v4_{round(8+add)}deg{'_flipped' if flip else ''}.stl"
        finish(plate.union(shaft_variant(add,flip),engine=E),nm)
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
finish(cr,'battery_cradle_v4.stl')
# ---------------- test pieces (print these first) ----------------
def test_piece(cav,y_lo,y_hi,name):
    L=y_hi-y_lo
    p=(cq.Workplane('XY').box(W,L,TH,centered=(True,False,False)).edges('|Z').fillet(4.0).faces('>Z').edges().chamfer(1.6).faces('<Z').edges().chamfer(1.0))
    p=cq_mesh(p); p.apply_translation([0,y_lo,0])
    p=p.difference(cav,engine=E); p.export(name); print(name,'watertight',p.is_watertight,p.extents.round(1),round(p.volume/1000,1),'cm3'); return p
cA=cavities[0]; cB=cavities[1]
test_piece(cA,0.0,sA+11+8,'test_piece_A_open_end_v4.stl')       # open bottom end + lock zone (about 57 mm)
test_piece(cB,sB-29-WIN-6,sB+11+8,'test_piece_B_window_v4.stl')  # drop-in window + lock zone (about 91 mm)
# ---------------- braced 8 deg tool mount (Trevor 2026-12-11) ----------------
# Battery geometry measured from Trevor's Ryobi_Single_Holder_vert_tools_2 / _with_logo holders:
#   tower sticks up 43.7 mm above the raised platform (tier 1, 61.4 x 58.9, flush with the tower's round end);
#   the battery-body top (tier 2, 74.6 wide) is 8.9 mm lower and runs 78.7 mm past the tower's flat end.
# The tool's foot rim sits on tier 2, so the brace top follows that plane (square to the shaft), extended
# down to the bottom end of the plate.
TOWER, TIER_STEP = 43.7, 8.9
BR_Y0, BR_Y1 = 0.0, 55.0     # block span up the plate (bottom end of plate to 55 mm; tool foot ends near y=34)
BR_CLR = 0.5                 # gap under the foot plane so the tool seats on the shaft first
def braced_plate(zf):
    """Plate and brace built as ONE solid with the same edge treatment all round, so the brace blends into the
    plate (v1 of the brace was a separate block with its own fillets, which is why the bevels didn't line up)."""
    prof=[(0,0),(Lp,0),(Lp,TH),(BR_Y1,TH),(BR_Y1,zf(BR_Y1)),(0,zf(0))]
    b=cq.Workplane('YZ').polyline(prof).close().extrude(W/2,both=True)
    b=b.edges('|Z').fillet(4.0)                                   # same rounded corners as the plate
    b=b.edges(cq.selectors.BoxSelector((-W,BR_Y1-0.1,TH-0.1),(W,BR_Y1+0.1,TH+0.1))).fillet(3.0)   # cove where brace meets plate face
    b=b.faces('<Z').edges().chamfer(1.0)                          # back edge chamfer as on the plate
    return b.newObject([e for e in b.edges().vals() if e.Center().z>0.8]).fillet(1.6)   # 1.6 round on every front edge
def braced_tool(add_deg=0.0,name='tool_variants/tool_mount_v4_8deg_braced.stl'):
    sh=shaft_variant(add_deg,False)
    c=[sh.section(plane_origin=[0,0,z],plane_normal=[0,0,1]).centroid for z in (TH+5,TH+40)]
    ax=(c[1]-c[0])/np.linalg.norm(c[1]-c[0])
    V=sh.vertices[sh.vertices[:,2]>TH+3]; tip=(V@ax).max()
    # The foot seats at battery depth (tier 2 = tip - 52.6) unless something stops it sooner. Tier 2 runs
    # 23.5 mm past the tower's round end, which is past the top of the plate, so the foot rim lands on the
    # plate's top front edge first. Take whichever stop is hit first (largest axial position).
    t_depth=tip-TOWER-TIER_STEP; t_plate=(plate.vertices[:,1:]@ax[1:]).max()
    t2=max(t_depth,t_plate)-BR_CLR
    print('foot rim stop: battery depth',round(t_depth,1),' plate top edge',round(t_plate,1))
    zf=lambda y: (t2-y*ax[1])/ax[2]
    bp=cq_mesh(braced_plate(zf)); bp.merge_vertices(); bp.update_faces(bp.nondegenerate_faces()); bp.fill_holes(); trimesh.repair.fix_normals(bp)
    print('brace: tilt',round(np.degrees(np.arcsin(ax[1])),1),'deg; top z at y=55:',round(zf(BR_Y1),1),' at y=0:',round(zf(0),1))
    return finish(bp.union(sh,engine=E),name)
braced_tool()
braced_tool(-4.0,'tool_variants/tool_mount_v4_4deg_braced.stl')   # Trevor 2026-12-11: try 4 deg with the brace
