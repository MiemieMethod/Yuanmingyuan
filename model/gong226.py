"""R226 大宫门两横沟上的短跨。门前小水工与宫内御河石桥分计。另在御道以南暂置平安园茶楼。"""
NAMES=('西转角朝房南横沟平跨','东转角朝房南横沟平跨','挂甲屯平安园茶楼')
CASES=[('palace',n,x,2851) for n,x in zip(NAMES,(1172,1420))]+[('palace',NAMES[2],1507,3645)]

def plan(A,low,ox=0,oz=0):
    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    rows=[]
    for _,name,c,z0 in CASES[:2]:
        for x in range(c-3,c+4):
            # 两岸原压顶通长承板，既有沟墙不换，桥板与岸等高。
            for z in (z0-3,z0+3):
                if at(x,68,z) not in (7,11165) or at(x,67,z) in (0,80):
                    raise ValueError((name,x,z,'复核压顶'))
            for z in range(z0-2,z0+3):
                if [at(x,y,z) for y in range(65,68)]!=[80,0,0]:
                    raise ValueError((name,x,z,'复核原沟'))
                t=7 if abs(x-c)==3 else 11165 if abs(x-c)%2==0 else 6
                b=at(x,68,z)
                if b==t:
                    continue
                if b or any(at(x,y,z) for y in (69,70)):
                    raise ValueError((name,x,z,'复核净空'))
                rows.append([x,68,z,b,t])
    # 挂甲屯御道南侧。仅复有文献说明的三楹茶楼，不延造整街。
    cx,cz=1507,3645
    design={}
    def t(x,h,z,k):
        design[cx+x,h,cz+z]=k
    for x in range(-10,11):
        for z in range(-6,7):
            t(x,68,z,6538)
            t(x,69,z,7 if abs(x)==10 or abs(z)==6 else 16)
            if abs(x)<=9 and abs(z)<=5 and not (x in (6,7) and -2<=z<=1):
                t(x,74,z,16)
    for x in range(-2,3):
        t(x,68,-7,6)
        t(x,69,-7,13998)
    for base in (70,75):
        for z in range(-5,6):
            for x in (-9,9):
                for y in range(4):
                    t(x,base+y,z,6538 if y==0 else 6)
        for x in range(-9,10):
            for z in (-5,5):
                for y in range(4):
                    if z<0 and not base==75 and abs(x)<=2 and y<3:
                        continue
                    if y==0:
                        t(x,base,z,21 if z<0 else 6538)
                    elif y==3:
                        t(x,base+y,z,148)
                    elif z==5 and (abs(x)<=3 or abs(x)>=8):
                        t(x,base+y,z,16)
                    elif abs(x) in (4,8):
                        t(x,base+y,z,178)
        for x in (-9,-3,3,9):
            for z in range(-5,6):
                t(x,base+3,z,150)
            for z in (-5,5):
                for y in range(4):
                    t(x,base+y,z,178)
        # 西间看水茶座，后间长案，挂灯落于梁底。
        for x in (-7,-6,-5):
            t(x,base,0,21)
            for z in (-2,2):
                t(x,base,z,11030)
        for x in range(-2,3):
            t(x,base,4,21)
        for x in (-3,3):
            t(x,base+2,-3,18363)
        t(-2,base+1,4,18365)
    # 明间向北，东次间双列梯步上楼，梯口旁设木护边。
    for z in range(-3,2):
        for x in (6,7):
            for y in range(70,73+z):
                t(x,y,z,16)
            t(x,73+z,z,7140)
    for x in (5,8):
        for z in range(-2,2):
            t(x,75,z,21)
    for x in (6,7):
        t(x,75,-3,21)
    for x in range(-10,11):
        for z in range(-6,7):
            if abs(z)==5 or x in (-9,-3,3,9):
                t(x,79,z,148 if abs(z)==5 else 150)
    # 双坡瓦顶。偶数退台处补整瓦，檐至脊连续面接。
    for x in range(-11,12):
        for z in range(-7,8):
            d=7-abs(z)
            h=79+(d+1)//2
            if d%2:
                t(x,h-1,z,23274)
            t(x,h,z,23274 if not d%2 else 23358)
            if z==0:
                t(x,h,z,23274)
                t(x,h+1,z,23274 if abs(x)>9 else 23358)
            if abs(x)==9:
                for y in range(80,h):
                    t(x,y,z,6538 if y<h-1 else 23274)
    for (x,y,z),v in design.items():
        b=at(x,y,z)
        if b==v:
            continue
        if not (y==68 and b==9 or y>=69 and b in (0,2005,2006,2075,2085,2078,2088,2083)):
            raise ValueError(('R226 茶肆原位校核',x,y,z,b))
        rows.append([x,y,z,b,v])
    return sorted(rows)

def apply(A,low,ox=0,oz=0):
    rows=plan(A,low,ox,oz)
    if len(rows) not in (0,1939):
        raise ValueError('R226 已有局部改格，先核对两端')
    for x,y,z,b,t in rows:
        A[z-oz,y-low,x-ox]=t
    return len(rows)
