"""别有洞天东溪。守住两道石带间原草隙，只在旧岸内收两处石脚。

在地形、分区、历次岸石与铺地合成后，生成登记站位之前调用。
样1203和书00005462给石带伸向。半级、石材与逐层搭接推拟。
"""
from blockstates import sid, string

# 每行记录 X、Z、最低改格 Y 及从下往上的替换。只允许既有干坡。
_D = 'dirt'
_G = 'grass_block'
_A = 'andesite'
_T = 'tuff'
_H = 'andesite_slab'
_L = 'mossy_cobblestone_slab'
_C = 'cobblestone'
_M = 'mossy_cobblestone'

_RUNS = (
    # 北带接原低石，向南逐格收窄。G551 原站及向东通路均保持。
    (3294,1879,66,(_G,),(_T,)),
    (3295,1880,66,(_D,'coarse_dirt'),(_T,_A)),
    (3296,1880,67,(_D,_G),(_A,_H)),
    (3294,1881,66,('moss_block','air'),(_T,_L)),
    (3295,1881,66,(_D,_G),(_A,_T)),
    (3296,1881,67,(_G,),(_C,)),
    (3295,1882,67,(_G,),(_M,)),
    (3297,1881,67,(_D,_G),(_T,_H)),
    (3298,1881,67,(_D,_G),(_T,_A)),
    (3299,1881,68,(_G,'air'),(_T,_H)),
    (3298,1882,67,(_G,'air'),(_T,_L)),
    (3299,1882,68,(_G,),(_A,)),
    (3298,1883,67,(_G,),(_T,)),
    # 窄处不闭合。保留临溪苔地、草和蕨，散石错开一列再起。
    (3293,1884,66,(_G,'air'),(_A,_H)),
    (3292,1885,66,(_G,'air'),(_T,_L)),
    (3293,1885,66,(_D,_G),(_T,_M)),
    # 南带向西下折，低脊只靠山一面收向既有露石。
    (3292,1886,67,('moss_block',),(_M,)),
    (3293,1886,67,(_G,),(_A,)),
    (3291,1887,67,(_G,),(_T,)),
    (3292,1887,67,(_D,_G),(_T,_A)),
    (3293,1887,67,(_D,_G),(_T,_H)),
    (3294,1887,67,(_D,_G),(_A,_T)),
    (3295,1887,68,(_G,),(_C,)),
    (3294,1888,67,(_G,),(_M,)),
    (3295,1888,67,(_G,'air'),(_A,_H)),
)

def apply(A, low, x0=0, z0=0):
    hits = []
    for x,z,y,was,now in _RUNS:
        col = A[z-z0,:,x-x0]
        if col[65-low] == sid('water') or col[y-1-low] not in (sid('dirt'),sid('tuff'),sid('stone')):
            raise ValueError(('东溪岸脚基础已变',x,y,z))
        for j,(src,dst) in enumerate(zip(was,now,strict=True)):
            value = int(col[y+j-low])
            if value != sid(src):
                raise ValueError(('东溪岸脚原格已变',x,y+j,z,string(value),src))
            hits.append((x,y+j,z,sid(dst)))
    for x,y,z,new in hits:
        A[z-z0,y-low,x-x0] = new
    return len(hits)
