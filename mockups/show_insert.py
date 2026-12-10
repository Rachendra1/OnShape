"""Render Board_Attachment flat and folded (left half rotated 180 deg about the centre hinge)."""
import trimesh, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
m=trimesh.load('board_attachment.stl')
right=m.slice_plane([0,0,0],[1,0,0],cap=True); left=m.slice_plane([0,0,0],[-1,0,0],cap=True)
R=trimesh.transformations.rotation_matrix(np.pi,[0,1,0],point=[0,0,0.0])    # fold about the hinge line (x=0, z=0)
left_f=left.copy(); left_f.apply_transform(R)
folded=trimesh.util.concatenate([right,left_f])
def rot(ax,a):
    a=np.radians(a);c,s=np.cos(a),np.sin(a)
    return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]])}[ax]
def draw(ax,meshes,colors,R,title):
    polys=[];cols=[];depth=[]
    for mesh,col in zip(meshes,colors):
        t=mesh.triangles@R.T; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        light=np.array([0.3,-0.5,0.8]); sh=0.45+0.55*np.abs(n@light/np.linalg.norm(light))
        for i in range(len(t)): polys.append(t[i,:,:2]); cols.append(np.array(col)*sh[i]); depth.append(t[i,:,2].mean())
    o=np.argsort(depth); ax.add_collection(PolyCollection([polys[i] for i in o],facecolors=[cols[i] for i in o],edgecolors='none'))
    ax.autoscale(); ax.set_aspect('equal'); ax.set_title(title,fontsize=10); ax.axis('off')
blue=(0.45,0.6,0.95); red=(0.95,0.4,0.35)
Rtop=np.eye(3); Riso=rot('x',-55)@rot('z',-30); Rend=rot('y',90)@rot('z',90)
fig,axs=plt.subplots(2,3,figsize=(15,10))
draw(axs[0,0],[m],[blue],Rtop,'FLAT as printed: top view'); draw(axs[0,1],[m],[blue],Riso,'FLAT: angled view')
draw(axs[0,2],[m],[blue],rot('y',-90)@rot('x',0),'FLAT: end view (hinge slit down the middle)')
draw(axs[1,0],[right,left_f],[blue,red],Rtop,'FOLDED (blue = right half, red = left half flipped over): top view')
draw(axs[1,1],[right,left_f],[blue,red],Riso,'FOLDED: angled view')
draw(axs[1,2],[right,left_f],[blue,red],rot('y',-90),'FOLDED: end view')
plt.tight_layout(); plt.savefig('insert_flat_vs_folded.png',dpi=85)
print('flat bounds',m.bounds.round(1).tolist()); print('folded bounds',folded.bounds.round(1).tolist())
