"""按最终格网确定总装地基。保持原地形函数不变，只给低岸、低水面让出空间。"""
import numpy as np
from blockstates import DIRT
from foundation import parcels as original
from anvil import LOW
def parcels():
    out=[]
    for p in original():
        if p["id"]=="base05":
            assert list(p["rect"].values())==[2816,2208,4639,2539]
            p['rect']['maxX']=4463
        out.append(p)
    for n,title,x,z,X,Z,h in [
        ('base10','绮春园北岸东段北肩',4464,2208,4639,2239,65),
        ('base11','绮春园北岸东段南肩',4464,2352,4639,2539,65),
        ('base12','绮春园北岸东段',4512,2240,4639,2351,65),
        ('base13','近春园东邻水渠',5376,2880,5631,3407,62)]:
        out.append(dict(id=n,name=title+' · 园基地层',priority=10,rect=dict(minX=x,minZ=z,maxX=X,maxZ=Z),ground=dict(y=dict(absolute=h),margin=0,maxSlope=1,foundation='fill',kitId='earth',clear=['surface'])))
    return out
def bake(plan):
    assert plan['terrain']['base']=={'kind':'flat','preset':'raised63'}
    assert plan['parcels']==list(original())or plan['parcels']==parcels()
    plan['parcels']=parcels()
    plan['terrain']['ops']=[dict(kind='parcel-grade',id='grade_'+r['id'],parcelId=r['id'])for r in plan['parcels']]
    return plan
def surface(x,z,w,l):
    y=np.full((l,w),63,'i1')
    for p in parcels():
        r=p['rect'];l0=max(r['minX']-x,0);r0=min(w,r['maxX']+1-x);u=max(0,r['minZ']-z);v=min(l,r['maxZ']+1-z)
        if l0>=r0 or u>=v:continue
        assert (y[u:v,l0:r0]==63).all()
        y[u:v,l0:r0]=p['ground']['y']['absolute']
    return y
def diff(A,x,z,base):
    out=A.copy()
    ytop=surface(x,z,A.shape[2],A.shape[0])
    for y in range(LOW,66):
        v=base[y-LOW]if y<63 else np.where(ytop==63,base[y-LOW],np.where(ytop>=y,DIRT,0))
        row=out[:,y-LOW,:];mask=row==v
        missing=(~mask)&(row==0)
        if missing.any():
            r,c=np.argwhere(missing)[0]
            raise ValueError(('总装底高高于实际面',x+int(c),y,z+int(r),int(missing.sum())))
        row[mask]=0
    return out
