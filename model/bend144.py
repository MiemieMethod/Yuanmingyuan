"""正觉寺外横石路西南弯。Y007 石路签，Y001 及展品3续至南垣外。
X3178 交给 R142，X2644 及其西保留南夹门原铺面。两沟和墙脚不动。
"""
def road():
    knots=[(2645,3760),(2683,3761),(2706,3765),(2720,3767),(2780,3767),
           (2832,3766),(2857,3765),(2870,3764),(2885,3761),(2898,3754),
           (2916,3738),(2958,3696),(2994,3660),(3018,3634),(3030,3620),
           (3046,3599),(3058,3587),(3076,3572),(3086,3553),(3104,3526),
           (3124,3504),(3142,3488),(3154,3479),(3163,3476),(3178,3468)]
    return {x:round(z+(w-z)*(x-s)/(t-s)) for (s,z),(t,w) in zip(knots,knots[1:])
            for x in range(s,t+1)}

def sites():
    for x,mid in road().items():
        w=4 if 2888<=x<=3168 else 3
        if x==3178:continue
        for z in range(mid-w,mid+w+1):
            yield x,z,mid,w

def level(x):
    if x in (2693,2841):return 68.5
    return 68 if 2694<=x<=2840 else 69


def apply(A,low,ox=0,oz=0,sid=None,book=None):
    if sid is None:
        from blockstates import sid
    air,grass,dirt,stone,rough,dress,pale,brick,slab=map(sid,(
        'air','grass_block','dirt','stone','andesite','polished_andesite',
        'smooth_stone','stone_bricks','andesite_slab'))
    herbs={2005,2006,2075,2077,2078,2083,2085,2088}
    todo={}
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def put(x,y,z,v):
        if get(x,y,z)!=v:
            todo[x,y,z]=v
    def fail(x,z):
        raise ValueError(('横石路西南弯与原铺面、地形或上部冲突',x,z))
    for z in range(3757,3764):
        if get(2644,68,z) not in (stone,rough,dress,pale,brick) or any(get(2644,y,z)!=air for y in (69,70)):
            fail(2644,z)
    for x,z,c,w in sites():
        # 仅收一层草皮或填一层下承土。下伏土和既有建材均先验后写。
        old=next((j for j in (69,68,67) if get(x,j,z)==grass),None)
        if old is None or get(x,65,z)!=dirt or get(x,66,z)!=(stone if old==69 else dirt) or any(get(x,j,z)!=dirt for j in range(67,old)):
            fail(x,z)
        h=level(x);top=68 if h>68 else 67
        if abs(old-top)>1:fail(x,z)
        for y in range(old+1,top+4):
            v=get(x,y,z)
            if v!=air:
                if v not in herbs and not (v in (238,266) and 70<=y<=71 and (2723<=x<=2725 or 2920<=x<=3137)):
                    fail(x,z)
                put(x,y,z,air)
        if old>top:put(x,old,z,air)
        if old<top:put(x,old,z,dirt)
        coat=slab if h==68.5 else brick if abs(z-c)==w else dress if x%6==0 else pale
        put(x,top,z,coat)
    for (x,y,z),v in todo.items():
        A[z-oz,y-low,x-ox]=v
        if book is not None:book.append([x,y,z,int(v)])
    return len(todo)
