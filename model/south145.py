"""南垣外横石路西段。只补各图同向的东西路，不入园、不跨沟。
东接渠外丁字路，西到运料门所在经线。断面与五道半踏据实际干坡推拟。
R136 的东段已接外桥与短屋。保留该段，西段在 X2272 与之衔接。
"""
from math import ceil

def road():
    return {x:(round(3758+(x-2061)/49)if x<=2110 else round(3759-11*(x-2110)/162)if x<=2272
            else round(3748+(x-2272)*12/363)if x<=2635 else 3760)for x in range(2061,2641)}
def sites():
    for x,c in road().items():
        if x<=2287:
            for z in range(c-3,c+4):yield x,z,c

def level(x):
    h=64
    for u in (2117,2204,2229,2246,2259):
        if x==u:return h+.5
        h+=int(x>u)
    return h

def apply(A,low,ox=0,oz=0,sid=None):
    if sid is None:
        from blockstates import sid
    air,grass,dirt,stone,rough,dress,pale,brick,slab=map(sid,(
        'air','grass_block','dirt','stone','andesite','polished_andesite',
        'smooth_stone','stone_bricks','andesite_slab'))
    herbs={2005,2006,2075,2077,2078,2083,2085,2088}
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def fail(x,z):
        raise ValueError(('南垣外横石路与旧铺面、干坡或上部冲突',x,z))
    todo={}
    for z in range(3757,3764):
        if get(2636,68,z) not in (stone,rough,dress,pale,brick) or any(get(2636,y,z)!=air for y in (69,70)):
            fail(2636,z)
    for x,z,c in sites():
        h=level(x)
        top=ceil(h)-1
        old=next((j for j in (top+1,top,top-1) if get(x,j,z)==grass),None)
        if x>=2272 and old is None:
            if get(x,top,z)not in (stone,rough,dress,pale,brick,sid('gravel'),sid('coarse_dirt')):fail(x,z)
            if any(get(x,h,z)!=air for h in (69,70)):fail(x,z)
            todo[x,top,z]=brick if abs(z-c)==3 else dress if x%6==0 else pale
            continue
        if old is None or not 63<=old<=68 or get(x,old-1,z)!=dirt or get(x,old-2,z)!=dirt:
            fail(x,z)
        for y in range(old+1,top+4):
            v=get(x,y,z)
            if v==air:continue
            if v not in herbs:fail(x,z)
            todo[x,y,z]=air
        if old>top:todo[x,old,z]=air
        if old<top:todo[x,old,z]=dirt
        todo[x,top,z]=slab if h!=int(h) else brick if abs(z-c)==3 else dress if x%6==0 else pale
    for (x,y,z),v in todo.items():
        A[z-oz,y-low,x-ox]=v
    return len(todo)
