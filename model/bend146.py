"""夹堤石路南折。依次在第59版地面与 south145 之后施作。
只认两头已知铺面和中间薄草下的原土。不跨水，不改东向旧路。
"""
from math import ceil

def interpolate(knots):
    return {x:round(z+(w-z)*(x-u)/(v-u)) for (u,z),(v,w) in zip(knots,knots[1:])
            for x in range(u,v+1)}

def axes():
    # 竖向键 Z，横向键 X。坡上随原土和树间空隙，平坡在弯下分开。
    slant=interpolate([(3596,1744),(3601,1747),(3602,1748),(3603,1748),
                       (3625,1761),(3650,1774),(3667,1782),(3672,1784),
                       (3674,1785),(3675,1785),(3677,1787),(3685,1794),
                       (3704,1806),(3724,1817),(3733,1823),(3738,1827)])
    south=interpolate([(1827,3738),(1830,3741),(1834,3743),(1841,3745),
                       (1852,3746),(1895,3748),(1936,3751),(1966,3754),
                       (1992,3756),(2026,3757),(2054,3758),(2061,3758)])
    return slant,south

def level(x,z):
    for n,s in enumerate((3651,3664,3676,3689)):
        if z<s:return 69-n
        if z==s:return 68.5-n
    if x<1844:return 65
    return 64.5 if x==1844 else 64

def plan():
    a,b=axes()
    full={(x,z)for z,c in a.items()for x in range(c-3,c+4)}
    full.update((x,z)for x,c in b.items()for z in range(c-3,c+4))
    # 转弯处按路心补圆，避免按行、列相交时外角窄缩。
    for u,v in [(a[z],z)for z in range(3727,3739)]+[(x,b[x])for x in range(1827,1837)]:
        full.update((u+dx,v+dz)for dx in range(-3,4)for dz in range(-3,4)if dx*dx+dz*dz<=12)
    ties={(x,z)for x,z in full if x==2061 or z<=3599 or
          z==3600 and x>=1745 or z==3601 and x>=1748 or z==3602 and x>=1750}
    return full,ties

def apply(A,low,ox=0,oz=0,sid=None):
    if sid is None:
        from blockstates import sid
    air,grass,dirt,stone,rough,dress,pale,brick,slab=map(sid,(
        'air','grass_block','dirt','stone','andesite','polished_andesite',
        'smooth_stone','stone_bricks','andesite_slab'))
    herbs={2005,2006,2075,2077,2078,2083,2085,2088}
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def fail(x,z):
        raise ValueError(('夹堤或南石路接石、原土及净空有变',x,z))
    full,ties=plan()
    for x,z in sorted(ties):
        top=level(x,z)-1
        valid=(pale,brick) if x==2061 else (stone,rough,dress,pale,brick)
        if get(x,top,z) not in valid or any(get(x,k,z)!=air for k in range(top+1,top+4)):
            fail(x,z)
    todo={}
    for x,z in sorted(full-ties):
        h=level(x,z)
        top=ceil(h)-1
        old=next((j for j in (top,top-1,top+1) if get(x,j,z)==grass),None)
        if old is None or not 63<=old<=68 or get(x,old-1,z)!=dirt or get(x,old-2,z)!=dirt:
            fail(x,z)
        for y in range(old+1,top+4):
            v=get(x,y,z)
            if v==air:continue
            if v not in herbs:fail(x,z)
            todo[x,y,z]=air
        if old>top:todo[x,old,z]=air
        if old<top:todo[x,old,z]=dirt
        edge=any(p not in full for p in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)))
        course=z if z<3737 else x
        todo[x,top,z]=slab if h%1 else brick if edge else dress if course%6==0 else pale
    for (x,y,z),v in todo.items():
        A[z-oz,y-low,x-ox]=v
    return len(todo)
