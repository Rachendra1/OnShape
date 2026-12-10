"""Back view + cross-sections of the two-insert base with the Board_Attachment ridge overlaid."""
import numpy as np, trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, box
from shapely.affinity import translate
from shapely.ops import unary_union
plate=trimesh.load('battery_cradle_v2.stl'); ins=trimesh.load('board_attachment.stl')
def solid_at(m,y):
    s=m.section(plane_origin=[0,y,0],plane_normal=[0,1,0])
    polys=[Polygon(e[:,[0,2]]).buffer(0) for e in s.discrete if len(e)>3]
    polys=sorted(polys,key=lambda p:-p.area); g=polys[0]
    for p in polys[1:]: g=g.difference(p) if g.contains(p) else g.union(p)
    return g
def cavity_at(y):
    g=solid_at(plate,y); return box(-14,0,14,9).difference(g).intersection(box(-12,-0.01,12,6.8))
# ridge envelope: widest x-extent of the insert at each height z>=4 (conservative; the folded insert is not modelled)
zs=np.arange(4.0,10.4,0.25); half=[]
for z in zs:
    sc=ins.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); P=np.vstack([e[:,:2] for e in sc.discrete]); half.append(np.abs(P[:,0]).max())
ridge=Polygon([(-h,z) for h,z in zip(half,zs)]+[(h,z) for h,z in zip(half[::-1],zs[::-1])]).buffer(0)
print('ridge envelope half-widths',[(round(z,1),round(h,1)) for z,h in zip(zs[::4],half[::4])])
ys={'window (drop-in)':16.0,'lock zone start':30.0,'lock zone middle':48.0,'lock zone end':64.0}
# depth s = plate-z of the ridge tip; find the deepest s (<= 6.7, under the front skin) before the cavity pinches the ridge
def smax(y):
    sol=solid_at(plate,y)
    for sv in np.arange(6.7,-6.0,-0.05):
        rr=translate(ridge,0,sv-10.4)
        if rr.intersection(sol).area<0.05: return round(float(sv),2)
    return None
SM={lab:smax(y) for lab,y in ys.items()}; print('max ridge depth (tip z) per section',SM)
fig=plt.figure(figsize=(15,9)); gs=fig.add_gridspec(2,4,height_ratios=[1.35,1])
# back view: slice at z=0.3
ax=fig.add_subplot(gs[0,:2]); s=plate.section(plane_origin=[0,0,0.3],plane_normal=[0,0,1])
for e in s.discrete: ax.fill(e[:,0],e[:,1],color='#c8d0e8',ec='#333',lw=.8)
ax.set_aspect('equal'); ax.set_title('Back (pegboard side): slots and drop-in windows\ndark = open to the pegboard'); ax.set_xlabel('x (mm)'); ax.set_ylabel('y (up the board)')
for lab,y0 in (('lower insert',6+10),('upper insert',6+10+76.2)):
    ax.plot([0],[y0],'o',color='crimson',ms=8); ax.annotate(lab+'\n(drops in here)',(0,y0),xytext=(24,y0),color='crimson',fontsize=9,va='center',arrowprops=dict(arrowstyle='-',color='crimson'))
# long section x=0 (y,z)
ax=fig.add_subplot(gs[0,2:]); s=plate.section(plane_origin=[0,0,0],plane_normal=[1,0,0])
for e in s.discrete:
    ax.fill(e[:,1],e[:,2],color='#c8d0e8',ec='#333',lw=.6)
ax.set_xlim(-2,152); ax.set_ylim(-6,22); ax.set_aspect(3); ax.set_title('Side cut down the centre: channel runs under the flat front skin'); ax.set_xlabel('y'); ax.set_ylabel('z')
for i,(lab,y) in enumerate(ys.items()):
    ax=fig.add_subplot(gs[1,i]); cav=cavity_at(y); sol=box(-18,-0.5,18,9.5).difference(cav)
    g=solid_at(plate,y)
    for p in ([g] if g.geom_type=='Polygon' else g.geoms): ax.fill(*p.exterior.xy,color='#c8d0e8',ec='#333',lw=.8)
    sv=SM[lab]
    if sv is not None:
        rr=translate(ridge,0,sv-10.4); ax.fill(*rr.exterior.xy,color='crimson',alpha=.8,ec='darkred'); ax.set_title(f'{lab}  (y={y:.0f})\nridge tip depth {sv} mm of 6.7',fontsize=9)
    ax.set_xlim(-18,18); ax.set_ylim(-1.5,10); ax.set_aspect('equal'); ax.invert_yaxis() if False else None; ax.set_xlabel('x');
fig.suptitle('Board_Attachment ridge (red) in the channel cross-section; back face at z=0, flat front at z=9',fontsize=12)
plt.tight_layout(); plt.savefig('fit_check.png',dpi=110)
