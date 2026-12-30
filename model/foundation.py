"""A soil bank of flat earth on the low interior of the gardens.
Archivox Site uses its public built-in terrain op for these constant strata.
Every visible terrain position is still supplied from the exact same grid as Anvil.
"""
import numpy as np
from blockstates import DIRT,GRASS,STONE
from voxel import P
from anvil import LOW,HIGH,NY
# Rectangles use an exclusive right and lower endpoint, in source-map pixels.
# They deliberately stop short of the outer descending earth slope.
RANGES=[
    ('圆明北岸',82,328,961,418),
    ('圆明园与长春园',82,418,1330,791),
    ('前朝与校场',82,791,593,911),
    ('宫门前广场',336,911,445,1016),
    ('长春园南界',832,791,1330,840),
    ('绮春园北岸',768,840,1224,923),
    ('绮春园中部',651,923,1100,954),
    ('绮春园湖区',604,954,1109,1057),
    ('绮春园南部',649,1057,1108,1132),
    ('绮春园西南',652,1132,780,1217)]
def parcels():
    for j,(name,u,v,U,V) in enumerate(RANGES):
        x,z=P(u,v)
        X,Z=P(U,V)
        yield dict(id=f'base{j:02}',name=name+' · 园基地层',priority=10,
            rect=dict(minX=x,minZ=z,maxX=X-1,maxZ=Z-1),
            ground=dict(y=dict(absolute=65),margin=0,maxSlope=1,foundation='fill',kitId='earth'))
def coverage(x,z,w,l):
    result=np.zeros((l,w),bool)
    for row in parcels():
        r=row['rect']
        u=max(0,r['minX']-x);v=max(0,r['minZ']-z)
        U=min(w,r['maxX']+1-x);V=min(l,r['maxZ']+1-z)
        if u<U and v<V:result[v:V,u:U]=True
    return result
def add_ops(plan):
    plan['parcels']=list(parcels())
    plan['terrain']['ops']=[dict(kind='parcel-grade',id='grade_'+r['id'],parcelId=r['id'])for r in plan['parcels']]
    plan['kits']=[dict(id='earth',roles=dict(fill='minecraft:dirt',surface='minecraft:dirt'))]
    return plan
def soil_profile(A,g):
    # Retain deep stone, keep the original two dirt courses where the flat world had them,
    # then use compacted earth under the finished garden surface. Water, quays and the bed are untouched.
    h=g['height']
    for y in range(61,66):
        layer=A[:,y-LOW,:]
        change=(h>y)&(layer==STONE)
        # Retain the thicker stone substrate beneath the palace forecourt.
        change[2560:3072,1024:1536]=False
        layer[change]=DIRT
def diff(A,x,z,base):
    out=A.copy()
    inside=coverage(x,z,A.shape[2],A.shape[0])
    for y in range(LOW,66):
        j=y-LOW
        v=base[j] if y<63 else np.where(inside,DIRT,base[j])
        mask=out[:,j,:]==v
        missing=(~mask)&(out[:,j,:]==0)
        if missing.any():
            r,c=np.argwhere(missing)[0]
            raise ValueError(('地形比铺底低，更新铺底范围',x+int(c),y,z+int(r),int(missing.sum())))
        out[:,j,:][mask]=0
    return out
