import trimesh,numpy as np,time,sys
from trimesh.transformations import translation_matrix as T
E='manifold'
m=trimesh.load('board_attachment.stl')
right=m.slice_plane([0,0,0],[1,0,0],cap=True); left=m.slice_plane([0,0,0],[-1,0,0],cap=True)
left.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[0,1,0],point=[0,0,0]))
halves=[right,left]
def interf(plate,tx,ty,tz):
    v=0.0
    for h in halves:
        hh=h.copy(); hh.apply_translation([tx,ty,tz])
        try: v+=plate.intersection(hh,engine=E).volume
        except Exception: v+=1e9
    return v
if __name__=='__main__':
    plate=trimesh.load(sys.argv[1]); y0=float(sys.argv[2])   # y0 = insert centre y positions to test, comma list
    ys=[float(a) for a in sys.argv[3].split(',')]
    t0=time.time(); res=[]
    for tx in np.arange(-6.0,6.01,1.0):
        for tz in np.arange(-8.0,4.01,1.0):
            vs=[interf(plate,tx,y,tz) for y in ys]
            res.append((tx,tz,vs))
    ok=[r for r in res if max(r[2])<1.0]
    print('time',round(time.time()-t0),'s; poses free of interference at all test y:',len(ok))
    for r in ok[:60]: print(r[0],r[1],[round(v,1) for v in r[2]])
