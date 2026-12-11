"""Render mount (blue) + battery ghost (orange, see-through) from three angles, plus a side cut."""
import trimesh,numpy as np,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import LightSource
DEG=sys.argv[1]
M=trimesh.load(f'tool_variants/tool_mount_v4_{DEG}deg_braced.stl'); B=trimesh.load(f'tool_variants/battery_ghost_{DEG}deg.stl')
def shade(m,base,alpha):
    l=np.array([0.4,-0.5,0.75]); l/=np.linalg.norm(l); k=0.45+0.55*np.clip(m.face_normals@l,0,1)
    c=np.array(base)[None,:]*k[:,None]; return np.c_[c,np.full(len(c),alpha)]
fig=plt.figure(figsize=(21,8.5))
views=[(20,-60,'front-side'),(5,-5,'side (board on the left)'),(25,-130,'from below')]
for i,(el,az,t) in enumerate(views):
    ax=fig.add_subplot(1,4,i+1,projection='3d')
    for m,col,al in ((M,(0.33,0.5,0.82),1.0),(B,(0.95,0.55,0.15),0.28)):
        pc=Poly3DCollection(m.vertices[m.faces],facecolors=shade(m,col,al),edgecolor='none'); ax.add_collection3d(pc)
    allv=np.r_[M.vertices,B.vertices]; c=(allv.max(0)+allv.min(0))/2; r=(allv.max(0)-allv.min(0)).max()/2
    ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r)
    ax.view_init(elev=el,azim=az,vertical_axis='y'); ax.set_axis_off(); ax.set_title(t)
ax=fig.add_subplot(1,4,4)
for m,col,al in ((B,'#f0a050',0.45),(M,'#5580d0',1.0)):
    for e in m.section(plane_origin=[0,0,0],plane_normal=[1,0,0]).discrete: ax.fill(e[:,2],e[:,1],color=col,alpha=al,ec='k',lw=.4)
ax.axvline(0,color='#b08850',lw=4); ax.set_aspect('equal'); ax.set_title('centre cut (board on the left)'); ax.set_xlabel('out from board (mm)'); ax.set_ylabel('up the board (mm)')
fig.suptitle(f'{DEG}° braced mount (blue) with the Ryobi battery from your holder (orange, see-through), seated where the tool would sit',fontsize=14)
plt.tight_layout(); plt.savefig(f'tool_variants/battery_on_mount_{DEG}deg.png',dpi=75)
