"""R222 仅 studyQ 网格末段。扇面按 T0063，旧接秀三室为可撤的室内示意。"""
CASES=[('fuhai','东溪扇形廊屋',3287,1895),
       ('fuhai','琴趣轩、怡然书屋及安隐幢',3255,1646)]
# 第一窗包斜廊。第二窗包七间排房中三个独立的展示段。原有室内与柱网不拆。
WEST=[3284,3284,3285,3285,3285,3286,3286,3287,3288]
EAST=[3289,3289,3289,3289,3290,3290,3289,3288,3288]
FRONT=((3288,1884),(3285,1889),(3285,1895),(3288,1900))
BACK=((3290,1887),(3289,1890),(3289,1894),(3290,1897))
# 屋架四榀，廊口从南端外柱西边折接，既有石径从东边入榭。
WALK={1899:(3287,3289),1900:(3286,3288),1901:(3286,3288),
      1902:(3286,3288),1903:(3287,3289),1904:(3288,3290),
      1905:(3289,3291),1906:(3290,3292),1907:(3291,3294),1908:(3291,3294)}
BENTS=((3286,1902,67),(3289,1902,67),(3288,1905,67),(3292,1906,68),(3290,1907,68))
BX,BZ=148,150
TILE,CAP=23274,23358

def fan():
    p={}
    def put(x,y,z,b):p[x,y,z]=b
    # 以四组柱脚和有厚度的弧形台面代替平直横屋。排梁下只在柱线落木。
    floor=set()
    for z in range(1884,1901):
        j=abs(z-1892)
        for x in range(WEST[j],EAST[j]+1):
            floor.add((x,z))
            if x<3290:
                put(x,66,z,BX if j in (2,3,7,8) else BZ)
            else:
                put(x,66,z,1)
            put(x,67,z,16)
        x=WEST[j]
        if z not in (1899,1900):put(x,68,z,11060)
    # 水中七根落桩，Y64全是实底。东南角直接落岸。
    for x,z in FRONT+BACK:
        if (x,z)!=(3290,1897):put(x,65,z,149)
        put(x,66,z,149 if (x,z)!=(3290,1897) else 6)
        put(x,67,z,21)
        for y in range(68,73):put(x,y,z,163 if y<72 else 10324)
    for z in (1891,1892,1893):
        if z!=1892:put(3290,66,z,6)
        put(3290,67,z,13998)
    # 南肩斜廊。旧石步保留，第一踏上木地，第二踏上原折廊。
    for z,(l,r) in WALK.items():
        for x in range(l,r+1):
            if (x,z) in floor:continue
            if z<=1902 and x<=3288:
                if z<1902 and (x,z)!=(3288,1901):
                    put(x,66,z,BZ)
                elif x==3287:put(x,66,z,6)
                if (x,z)!=(3288,1902):put(x,67,z,16)
            elif z==1903 and x<=3288:put(x,67,z,16)
    for x,z in ((3289,1903),(3289,1904),(3288,1904)):put(x,67,z,6)
    put(3290,68,1904,13998)
    for x,z in ((3289,1905),(3290,1905),(3291,1905)):
        put(x,67,z,10)
        put(x,68,z,6)
    for x,z in ((3291,1906),(3291,1907),(3292,1907),(3291,1908),(3292,1908)):
        put(x,68,z,6)
    put(3295,69,1907,7180)
    put(3295,70,1907,0)
    for x,z,y in BENTS:
        if (x,z)==(3286,1902):put(x,66,z,6)
        if (x,z)==(3288,1905):put(x,67,z,6)
        put(x,y,z,7)
        for i in range(y+1,75):put(x,i,z,163 if i<73 else 10324 if i==73 else BX)
    # 瓦面收分。先起穿枋和贴檐挑木，再逐层压瓦。内外弧与两端斜收共用同一扇心。
    for z,(l,r) in WALK.items():
        if z<1900:continue
        for x in range(l,r+1):
            put(x,74,z,BX if z>=1905 else BZ)
            put(x,75,z,TILE)
            if (x==(l+r)//2 if z<1907 else z==1907):put(x,76,z,CAP)
        if z<1907:
            for x in (l-1,r+1):
                if x<3295:put(x,75,z,CAP)
    for x in range(3291,3295):
        put(x,75,1909,CAP)
        if x<=3292:put(x,75,1906,TILE)
    for x,z,y in BENTS:
        put(x,75,z,TILE)
    for x,z in ((3287,1902),(3291,1906)):
        put(x,73,z,18363)
    for x,z in sorted(floor):
        j=abs(z-1892)
        if x in (WEST[j],EAST[j]) or j in (2,3,5,6,7,8):
            put(x,73,z,BX if j in (2,3,6,7,8) else BZ)
        if j in (2,3,6,7,8) and (x,z)not in FRONT+BACK and (x,z) not in ((3287,1899),(3288,1899)):
            if j in (3,7):put(x,72,z,BX)
    for x,z in FRONT+BACK:
        put(x,73,z,BX)
        # 两端斜梁至内弧，留两格外摆。
        put(x,74,z,BZ)
    for x,z in ((3287,1889),(3287,1895)):put(x,71,z,18363)
    # 统一坐标高程，避免斜廊接扇面处留下孤瓦。
    for z in range(1883,1902):
        j=abs(z-1892)
        l=WEST[max(0,j-1)]-1
        r=EAST[min(j,8)]+1 if j<=7 else 3290 if j==8 else 3289
        if j==9:l=3287
        spine=3287+(j>=5)+(j>=7)
        for x in range(l,r+1):
            if (x,74,z)not in p:
                put(x,74,z,BZ if (x,z) in floor else BX)
            h=min(x-l,r-x,9-j,3)
            put(x,75,z,TILE if h>0 or z>=1900 or j==9 else CAP)
            if h>=1:put(x,76,z,TILE if h>1 or x==spine else CAP)
            if h>=2:put(x,77,z,TILE if x==spine else CAP)
            if h>=2 and x==spine:put(x,78,z,CAP)
    return p

def rooms():
    p={}
    def put(x,y,z,t):p[x,y,z]=t
    # 安隐幢。北间东侧，深色龛沿、浅色雕座和两盏案灯。与观澜堂后卷原佛堂分开。
    for z in range(1634,1639):
        put(3255,70,z,21)
        put(3255,71,z,150)
        if z==1636:
            put(3255,72,z,536);put(3255,73,z,11102)

    for z in range(1635,1638):
        put(3254,70,z,178 if z!=1636 else 11058)
        put(3254,71,z,18365 if z!=1636 else 11060)
    # 琴趣轩。琴案严格限在两个横穿门口之间，深色无弦琴身，前留矮凳。
    for z in range(1643,1646):
        put(3255,70,z,163 if z in (1643,1645) else 11028)
        put(3255,71,z,11060)
    put(3254,70,1644,11030)
    # 怡然书屋。南间书格、读架、靠墙榻与浅色铺面。保留中间通行。
    for z in range(1652,1657):
        for y in range(70,72):put(3255,y,z,178 if z in (1652,1656) else 2096)
        if z==1652:
            put(3255,72,z,178)
            put(3255,73,z,18365)
        if z==1654:
            put(3255,72,z,2096)
            put(3255,73,z,11060)
    put(3255,70,1658,18320)
    for z in range(1658,1662):
        put(3251,70,z,21 if z in (1658,1661) else 16)
        put(3251,71,z,11030 if z in (1658,1661) else 10595)
    return p

def plan(A,low,ox=0,oz=0):
    rows=[]
    for p in (fan(),rooms()):
        for (x,y,z),v in p.items():
            old=int(A[z-oz,y-low,x-ox])
            if old!=v:rows.append([x,y,z,old,v])
    return sorted(rows)

def apply(A,low,ox=0,oz=0):
    from hashlib import sha256
    import numpy as np
    changes=plan(A,low,ox,oz)
    if not changes:return 0
    if sha256(np.asarray(changes,dtype='<i4').tobytes()).hexdigest()!='35da4bcd7d87d367b6fec0afee5d6b788c4b8d571a8f924b79dfe88b799dd1f7':
        raise ValueError('R222 请按 cells.json 复查两处原格')
    for x,y,z,_,v in changes:A[z-oz,y-low,x-ox]=v
    return len(changes)
