"""R196 流香渚南内池东北横桥。只在东堍外两翼原干岸落石，保留桥洞与原水群。"""
AIR, STONE, ROCK, GRASS, EARTH, GRIT = 0, 1, 6, 9, 10, 118
MOSS, TUFF, SLAB = 22388, 20940, 13998

# 每组从西向东。原坡顶、低坡面、收坡后的露头。两岸按各自山脚错开。
BANKS = (
    (1537,3559,(9,9,TUFF,GRIT,9,MOSS),
               (ROCK,GRIT,STONE,TUFF,STONE,ROCK),
               (AIR,AIR,AIR,AIR,AIR,SLAB)),
    (1538,3560,(MOSS,9,9,MOSS,9,9,9,9,11,9,9,MOSS,MOSS,9),
               (TUFF,STONE,ROCK,GRIT,STONE,TUFF,ROCK,STONE,TUFF,EARTH,EARTH,STONE,ROCK,STONE),
               (AIR,AIR,AIR,AIR,AIR,AIR,AIR,AIR,SLAB,ROCK,9,MOSS,TUFF,STONE)),
    (1546,3561,(9,11,9,9,9,9,9,9,9,9,9,9,9),
               (STONE,GRIT,ROCK,TUFF,STONE,ROCK,STONE,TUFF,EARTH,EARTH,ROCK,TUFF,STONE),
               (AIR,AIR,AIR,AIR,AIR,AIR,SLAB,ROCK,9,MOSS,STONE,ROCK,TUFF)),
    (1547,3561,(9,9,9,9),(ROCK,TUFF,STONE,ROCK),(AIR,AIR,AIR,SLAB)),
)
# 以干侧原有实土为底。水平方向靠向石肩，不在水中增设桥墩。
TOES = ((1538,3560,(STONE,10,ROCK,10,10,STONE,10,10,10,10,10,TUFF,STONE)),
        (1546,3561,(10,STONE,10,10,ROCK,10,10,10,10,10,STONE,ROCK)))
UPPER = ((3573,1538,STONE),(3573,1537,TUFF),(3573,1546,TUFF),(3572,1547,GRASS))


def edits():
    for z,start,old,low,top in BANKS:
        for x,(a,b,c) in enumerate(zip(old,low,top,strict=True),start):
            if b!=EARTH:
                yield x,66,z,EARTH,b
            if c!=a:
                yield x,67,z,a,c
    for z,start,row in TOES:
        for x,b in enumerate(row,start):
            if b!=EARTH:
                yield x,65,z,EARTH,b
    for x,z,_ in UPPER:
        if (x,z)==(3572,1547):
            yield x,67,z,GRASS,ROCK
        yield x,68,z,AIR,SLAB


def apply(A,low,ox=0,oz=0):
    def test(x,y,z,*ok):
        k = z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(k,A.shape)):
            raise IndexError(('R196 裁框',x,y,z))
        b = int(A[k])
        if b not in ok:
            raise ValueError(('R196 东堍异动',x,y,z,b,ok))
        return b

    # 两侧水唇与东端桥脚先查，任一不符整组停写。
    for z in (1539,1545):
        for x in range(3558,3573):
            test(x,65,z,80)
        test(3573,65,z,7)
        test(3573,66,z,6538)
    for x,z,b in UPPER:
        test(x,67,z,*((b,ROCK) if b==GRASS else (b,GRASS)))
        test(x+1,68,z,GRASS,11,GRIT)
    plan=list(edits())
    count=0
    for x,y,z,old,new in plan:
        count+=test(x,y,z,old,new)==new
        test(x,64,z,EARTH)
        test(x,65,z,EARTH,TUFF,ROCK,STONE)
        for j in (69,70,71):
            test(x,j,z,AIR)
    if count==len(plan):
        return 0
    if count:
        raise ValueError('R196 东堍仅部分符合，请核实合稿')
    for x,y,z,_,new in plan:
        A[z-oz,y-low,x-ox]=new
    return len(plan)
