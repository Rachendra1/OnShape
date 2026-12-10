import trimesh,numpy as np,sys
from pose_search import interf
def profile(plate,ys,tx=-3.1,tzs=np.arange(2.0,-9.01,-0.25),tol=0.3):
    out=[]
    for y in ys:
        best=None
        for tz in tzs:
            if interf(plate,tx,y,tz)<tol: best=float(tz); break
        out.append(best)
    return out
if __name__=='__main__':
    donor=trimesh.load('template_plate.stl')
    ys=np.arange(-70,12,6.0)
    p=profile(donor,ys); print('DONOR Template_Plate: deepest engagement tz (ridge peak z = 10.4+tz) by insert centre y')
    for y,t in zip(ys,p): print(f'  y={y:6.1f}  tz={t}  peak z={None if t is None else round(10.4+t,1)}')
