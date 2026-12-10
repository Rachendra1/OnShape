"""Back view + centre cut of the v3 base with the folded insert shown at start and locked positions."""
import numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pose_search import halves
plate=trimesh.load('tool_mount_v3.stl')
TX,TZ=-3.1,-3.25
def ins_poly_long(cy):   # side profile (y,z) of folded insert, cut through the ridge (x = hinge edge + 1.5)
    out=[]
    for h in halves:
        hh=h.copy(); hh.apply_translation([TX,cy,TZ]); s=hh.section(plane_origin=[TX+1.5,0,0],plane_normal=[1,0,0])
        if s is not None: out+= [e[:,1:3] for e in s.discrete]
    return out
fig,axs=plt.subplots(1,2,figsize=(17,7),gridspec_kw={'width_ratios':[1,3.2]})
ax=axs[0]; s=plate.section(plane_origin=[0,0,0.3],plane_normal=[0,0,1])
for e in s.discrete: ax.fill(e[:,0],e[:,1],color='#c8d0e8',ec='#333',lw=.8)
col={'lower start':'#f4a6a0','lower locked':'crimson','upper drop-in':'#a6c4f4','upper locked':'navy'}
pos={'lower start':-4.0,'lower locked':36.0,'upper drop-in':97.6,'upper locked':137.6}
for lab,cy in pos.items():
    ax.add_patch(plt.Rectangle((TX+0.3,cy-23.8),5.9,35.5,fill=False,ec=col[lab],lw=2,label=lab))
ax.set_aspect('equal'); ax.set_title('Back (pegboard side): folded-insert footprint\nat each stage'); ax.legend(fontsize=8,loc='center right'); ax.set_xlabel('x'); ax.set_ylabel('y up the board')
ax=axs[1]; s=plate.section(plane_origin=[TX+1.5,0,0],plane_normal=[1,0,0])
for e in s.discrete: ax.fill(e[:,1],e[:,2],color='#c8d0e8',ec='#333',lw=.6)
for lab,cy in pos.items():
    for e in ins_poly_long(cy): ax.fill(e[:,0],e[:,1],color=col[lab],alpha=.85,ec='k',lw=.4)
ax.set_aspect(2.2); ax.set_xlim(-30,170); ax.set_ylim(-9,12); ax.set_title('Side cut through the channel: the insert ridge (colour) at start and locked positions\n(plate back at z=0, flat front at z=9; the part of the insert behind z=0 is the hinge/arms sitting on the pegboard)'); ax.set_xlabel('y'); ax.set_ylabel('z')
plt.tight_layout(); plt.savefig('fit_check_v3.png',dpi=95)
