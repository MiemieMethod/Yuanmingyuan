"""含经堂东西凹楼，建筑尺度以样式房图档研究第四册表二、样021-23与发掘释读为据。"""
from timber import _rise2
S='smooth_stone'
A='air'
WOOD='stripped_mangrove_log'
POST='stripped_dark_oak_log'
JADE='dark_prismarine'
BRASS='chiseled_sandstone'
BLUE='blue_terracotta'
OAK='dark_oak_planks'
XLOG='stripped_dark_oak_log[axis=x]'
ZLOG='stripped_dark_oak_log[axis=z]'
PLASTER='white_terracotta'
floorboard='spruce_planks'
SL='dark_oak_slab'
def shelves():
    """层、组、序号及款位。绘制与验收由两套独立程序核对。"""
    for i in range(32):
        # 经史在入楼左侧，子集在右。上下分贮、次序与室内朝向皆推拟。
        k=-1 if i<16 else 1
        f=70 if i%16<8 else 78
        j=i%8
        home,part=('經',i+1)if i<6 else ('史',i-5)if i<16 else ('子',i-15)if i<22 else ('集',i-21)
        if j<6:x,z,side=4316,1532+k*(5+j*4),'west'
        elif k<0:x,z,side=4300-4*(j-6),1500,'south'
        else:x,z,side=4300-4*(j-6),1564,'north'
        yield i,home,part,x,f,z,side
def places(x,z,side,t):
    if side=='west':return x,z+t
    return x+(t if side=='south'else -t),z
def mount(x,z,side,t):
    u,v=places(x,z,side,t)
    return (u-1,v)if side=='west'else(u,v+(1 if side=='south'else -1))
class Wing:
    # 以东翼实坐标画两侧。只将对称的构件反射，南北开间、室内布置分别处理。
    def __init__(self,b,side):
        self.b=b;self.dir=side
        self.n=1498 if side==1 else 1499
        self.s=1566
        self.bays=[self.n,self.n+3,self.n+13,1516,1522,1528,1536,1542,1548,1553,1563,self.s]
        self.mid=self.bays[2:-2]
    def world(self,x):return 4232+self.dir*(x-4232)
    def mat(self,m):
        if self.dir<0 and 'facing='in m:
            if 'facing=east'in m:return m.replace('facing=east','facing=west')
            if 'facing=west'in m:return m.replace('facing=west','facing=east')
        return m
    def p(self,x,y,z,m):
        self.b.set(self.world(x),y,z,self.mat(m))
    def a(self,x,y,z,X,Y,Z,m):
        self.b.fill(self.world(x),y,z,self.world(X),Y,Z,self.mat(m))
    def plates(self):
        p,a,n,s=self.p,self.a,self.n,self.s
        # 高台覆石，楼上沿凹面设平座。背面止于外墙。上层整板与端头折廊连续。
        for x,z,X,Z in [(4304,n,4317,s),(4291,n,4304,n+13),(4291,s-13,4304,s)]:
            a(x-1,69,z-1,X+1,69,Z+1,S)
            a(x,70,z,X,85,Z,A)
            a(x,69,z,X,69,Z,floorboard)
            a(x,77,z,X,77,Z,OAK)
            a(x,85,z,X,85,Z,'spruce_planks')
            a(x,69,z,x,69,Z,'polished_andesite')
            a(x,77,z,x,77,Z,'polished_andesite')
        a(4303,77,n+13,4304,77,s-13,'polished_andesite')
        a(4303,78,n+13,4303,78,s-13,'mangrove_fence')
        a(4303,69,1529,4303,69,1535,'smooth_stone' if self.dir>0 else 'stone_brick_stairs[facing=east]')
        for q,k in ((n+13,1),(s-13,-1)):
            a(4291,77,q+k,4303,77,q+k,'polished_andesite')
            a(4291,78,q+k,4303,78,q+k,'mangrove_fence')
            a(4291,69,q,4303,69,q,'polished_andesite')
            d='north' if k>0 else 'south'
            a(4297,69,q+k,4300,69,q+k,'stone_brick_stairs[facing='+d+']')
            a(4290,76,q,4303,76,q, XLOG)
            a(4290,84,q,4303,84,q, XLOG)
        # 与北向直廊和南边外道连接。翼墙保留短径，门向为通行推拟。
        for z,face in ((n-1,'south'),(s+1,'north')):
            a(4313,69,z,4315,69,z,'stone_brick_stairs[facing='+face+']')
            a(4313,70,z,4315,73,z,A)
    def pillar(self,x,f,z,inner=False):
        p,a=self.p,self.a
        p(x,f,z,S if f==70 else POST)
        a(x,f+1,z,x,f+4,z,POST if inner else WOOD)
        p(x,f+5,z,'warped_planks' if not inner else POST)
        p(x,f+6,z,POST)
    def window(self,f,point,lo,hi,door=False,outer=False):
        p=self.p
        for t in range(lo+1,hi):
            x,z=point(t)
            if door and (hi-lo<=6 or abs(2*t-hi-lo)<=5):
                for y in range(f,f+5):p(x,y,z,A)
                if abs(2*t-hi-lo)>2:
                    p(x,f+4,z,'dark_oak_slab[type=top]')
            else:
                p(x,f,z,'stone_bricks' if f==70 else OAK)
                p(x,f+1,z,'stripped_spruce_log')
                mid=t==(hi+lo)//2
                for y in range(f+2,f+4):
                    p(x,y,z,POST if mid else ('white_stained_glass_pane'if outer else 'light_gray_stained_glass_pane'))
                p(x,f+4,z,POST if mid else 'mangrove_fence')
            p(x,f+5,z,BLUE if outer else 'warped_planks')
    def envelope(self):
        a,p,n,s=self.a,self.p,self.n,self.s
        for f in (70,78):
            a(4317,f,n,4317,f+5,s,PLASTER)
            a(4317,f,n,4317,f,s,'stone_bricks'if f==70 else OAK)
            for x in (4304,4307,4317):
                a(x,f+6,n,x,f+6,s,ZLOG)
            # 北、南外壁。两端小门接至廊道，楼上安纸窗。
            for z,k in ((n,1),(s,-1)):
                a(4291,f,z,4317,f+5,z,PLASTER)
                a(4291,f,z,4317,f,z,'stone_bricks'if f==70 else OAK)
                a(4290,f+6,z,4318,f+6,z,XLOG)
                if f==70:
                    a(4313,f,z,4315,f+3,z,A)
                    a(4313,f+4,z,4315,f+4,z,'mangrove_fence')
                    a(4313,f+5,z,4315,f+5,z,BLUE)
                else:
                    self.window(f,lambda t:(t,z),4312,4316,outer=True)
                for x in (4291,4294,4302,4307,4312,4316,4317):
                    self.pillar(x,f,z,inner=(x==4312 or x==4316))
                a(4291,f+6,z+3*k,4317,f+6,z+3*k,XLOG)
                a(4291,f+6,z+10*k,4317,f+6,z+10*k,XLOG)
                a(4291,f+6,z+13*k,4317,f+6,z+13*k,XLOG)
                a(4291,f+6,z,4291,f+6,z+13*k,ZLOG)
                for col in (4294,4302):
                    a(col,f+6,z,col,f+6,z+k*13,ZLOG)
                for zz in (z+k*3,z+k*10,z+k*13):self.pillar(4291,f,zz)
                for l,r in ((0,3),(3,10),(10,13)):
                    self.window(f,lambda t:(4291,z+t*k),l,r,outer=True)
                # 两山向中庭伸出，各有三间，内侧以低栏收口。
                for x in (4291,4295,4302,4307):
                    self.pillar(x,f,z+k*10)
                    if x!=4307:self.pillar(x,f,z+k*13)
                for l,r in [(4291,4295),(4295,4302),(4302,4307)]:
                    self.window(f,lambda t:(t,z+10*k),l,r,door=l==4295 and f==70)
                for x in (4292,4293,4294,4303):
                    p(x,f,z+13*k,'mangrove_fence')
                for xx in (4291,4295,4302):
                    p(xx,f+5,z+k*14,'dark_oak_stairs[facing='+('north' if k==1 else 'south')+',half=top]')
                    p(xx,f+6,z+k*14,ZLOG)
            for z in self.bays:
                a(4304,f+6,z,4317,f+6,z,XLOG)
                self.pillar(4317,f,z,True)
            for z in self.mid:
                for x in (4304,4307):self.pillar(x,f,z)
                p(4303,f+5,z,'dark_oak_stairs[facing=east,half=top]')
                p(4303,f+6,z,XLOG)
                for k in (-1,1):
                    p(4304,f+5,z+k,'dark_prismarine_stairs[half=top,facing='+('north' if k==1 else 'south')+']')
                if f==78 or not (1522<=z<=1542 and self.dir>0):
                    p(4302,f+6,z,'spruce_stairs[facing=east,half=top]')
            for l,r in zip(self.mid,self.mid[1:]):
                self.window(f,lambda t:(4307,t),l,r,door=l==1528,outer=True)
                for z in range(l+1,r):
                    p(4304,f+5,z,BLUE if z in (l+1,r-1)else JADE)
            # 明间设两扇向内折收的隔扇，西廊与横向穿堂保持畅通。
            for z in (1529,1535):
                a(4307,f,z,4308,f+1,z,OAK)
                a(4307,f+2,z,4308,f+4,z,'dark_oak_fence')
                a(4307,f+5,z,4308,f+5,z,JADE)
            for x in (4306,4313):
                for z in (1517,1547):
                    p(x,f+6,z,POST)
                    p(x,f+5,z,'lantern[hanging=true]')
            for z in (n+6,s-6):
                p(4298,f+6,z,XLOG)
                p(4298,f+5,z,'lantern[hanging=true]')
            # 小额枋、垫板与彩枋，不把面阔方向的梁画成隔墙。
            for x in (4311,4314):
                a(x,f+6,n,x,f+6,s,ZLOG)

    def stair(self):
        # 西、东楼各保留两跑折梯。三间小厅只接下层。
        p,a=self.p,self.a
        a(4311,70,1561,4316,82,1564,A)
        for j in range(4):
            for z in (1563,1564):
                if j:a(4311+j,70,z,4311+j,69+j,z,OAK)
                p(4311+j,70+j,z,'spruce_stairs[facing=east]')
            for z in (1561,1562):
                a(4314-j,70,z,4314-j,73+j,z,OAK)
                p(4314-j,74+j,z,'spruce_stairs[facing=west]')
        a(4315,70,1561,4316,73,1564,OAK)
        a(4315,73,1561,4316,73,1564,floorboard)
        a(4311,78,1560,4316,78,1560,'mangrove_fence')
        a(4311,78,1565,4316,78,1565,'mangrove_fence')
        a(4310,78,1563,4310,78,1564,'mangrove_fence')
        for x,z in ((4311,1560),(4311,1565),(4310,1563),(4316,1560),(4316,1565)):
            p(x,78,z,POST);p(x,79,z,'dark_oak_slab')
        for x,z in ((4312,1565),(4316,1560)):
            p(x,76,z,POST);p(x,75,z,'lantern[hanging=true]')
        # 南墙临梯窗台收小，东边仅托一段短平台。
        a(4316,70,1560,4316,73,1560,ZLOG)
        a(4316,74,1560,4316,75,1560,'dark_oak_fence')
    def rooms(self):
        p,a,n,s=self.p,self.a,self.n,self.s
        for f in (70,78):
            # 翼室靠近檐口放读书案和临窗坐床，近折梯端让开。
            for j,k in ((n,1),(s,-1)):
                a(4292,f,j+k*4,4293,f,j+k*9,'dark_oak_slab[type=top]')
                for z in (j+k*4,j+k*9):
                    a(4292,f,z,4293,f,z,OAK)
                    a(4292,f+1,z,4293,f+1,z,'spruce_slab')
                a(4292,f+1,j+k*5,4293,f+1,j+k*8,'cyan_carpet' if self.dir>0 else 'brown_carpet')
                a(4296,f,j+k*6,4300,f,j+k*7,'spruce_slab[type=top]')
                for x in (4296,4300):
                    a(x,f,j+k*6,x,f,j+k*7,'dark_oak_log')
                p(4296,f+1,j+6*k,'lantern')
                p(4299,f+1,j+6*k,'birch_pressure_plate')
                p(4300,f+1,j+7*k,'flower_pot')
                p(4298,f,j+k*8,'dark_oak_stairs[facing='+('south' if k>0 else 'north')+']')
            # 靠窗横几与折屏，楼内留出连续的南北通道。
            for z in (1519,1545):
                a(4308,f,z-1,4308,f,z+1,'dark_oak_slab[type=top]')
                p(4308,f,z,POST)
                p(4308,f+1,z,'potted_bamboo' if self.dir>0 else 'potted_red_tulip')
                p(4309,f,z,'spruce_stairs[facing=east]')
        if self.dir>0:self.library()
        else:self.pagodas()
    def library(self):
        p,a=self.p,self.a
        for idx,group,number,x,f,z,side in shelves():
            u,v=places(x,z,side,-1);U,V=places(x,z,side,1)
            a(u,f,v,U,f+4,V,'bookshelf')
            a(u,f+5,v,U,f+5,V,XLOG if side!='west' else ZLOG)
            for m in (-2,2):
                X,Z=places(x,z,side,m)
                a(X,f,Z,X,f+4,Z,POST)
                p(X,f+5,Z,'stripped_mangrove_log')
            for m in (-1,0,1):
                X,Z=mount(x,z,side,m)
                a(X,f,Z,X,f+4,Z,A)
            if side!='west':
                q=z-1 if side=='south'else z+1
                a(x-1,f,q,x+1,f+4,q,'dark_oak_planks')
        # 在两个系列之间留出明间。通长木罩下面是看书案，屏背收住西向匾额。
        a(4314,70,1530,4316,75,1534,'dark_oak_planks')
        a(4314,71,1531,4314,73,1533,'light_gray_terracotta')
        a(4314,74,1530,4314,74,1534,BLUE)
        a(4313,74,1530,4313,74,1534,A)
        self.b.plaque(4313,74,1532,'味腴書屋',facing='west')
        for f in (70,78):
            if f==78:
                a(4316,78,1530,4316,82,1534,'dark_oak_planks')
                a(4316,79,1531,4316,81,1533,BLUE)
                a(4315,78,1530,4315,78,1534,'dark_oak_slab[type=top]')
                p(4315,78,1530,OAK);p(4315,78,1534,OAK)
                p(4315,79,1530,'lantern');p(4315,79,1534,'potted_bamboo')
            a(4312,f,1530,4313,f,1534,'dark_oak_slab[type=top]')
            for z in (1530,1534):
                a(4312,f,z,4313,f,z,POST)
            p(4313,f+1,1530,'lantern')
            p(4312,f+1,1534,'flower_pot')
            p(4312,f+1,1532,'birch_pressure_plate')
            p(4312,f+1,1531,'birch_pressure_plate')
            p(4313,f+1,1533,'red_carpet')
            a(4311,f,1531,4311,f,1533,'dark_oak_stairs[facing=west]')
    def pagodas(self):
        p,a=self.p,self.a
        # 据《昔日的夏宫圆明园》页116，仅定供物类别。屏后与小塔座按尺度拟排。
        for f in (70,78):
            for z in (1507,1515,1522,1542,1549,1556):
                a(4316,f,z-2,4316,f+5,z+2,'stripped_mangrove_log')
                a(4316,f+1,z-1,4316,f+4,z+1,BLUE)
                a(4313,f,z-2,4315,f,z+2,POST)
                a(4313,f+1,z-1,4315,f+1,z+1,'chiseled_sandstone')
                p(4314,f+2,z,'gold_block' if z%3 else 'iron_block')
                a(4313,f+3,z-1,4315,f+3,z+1,'dark_prismarine_slab')
                p(4314,f+3,z,'dark_prismarine')
                p(4314,f+4,z,'cut_sandstone_slab')
                p(4313,f+1,z+2,'lantern')
            # 三组供塔相距五格，檐缘留出两格亮隙。塔座在长案上，屏心与器物分离。
            a(4316,f,1525,4316,f+5,1539,POST)
            a(4313,f,1525,4315,f,1539,OAK)
            for z in (1525,1527,1530,1534,1537,1539):
                p(4312,f,z,'dark_oak_stairs[half=top,facing=east]')
            for z,mat,edge,cap in [(1527,POST,'dark_oak','dark_oak_fence'),(1532,'gold_block','cut_sandstone','yellow_stained_glass_pane'),(1537,'iron_block','smooth_quartz','end_rod')]:
                a(4316,f+1,z-1,4316,f+5,z+1,'red_terracotta'if z==1532 else BLUE)
                p(4316,f+5,z,'chiseled_sandstone')
                p(4314,f+1,z,'chiseled_sandstone')
                for x,k in ((4313,0),(4315,0),(4314,-1),(4314,1)):
                    p(x,f+1,z+k,edge+'_slab')
                p(4314,f+2,z,mat)
                p(4314,f+3,z,mat)
                for k in (-1,1):
                    p(4314+k,f+3,z,'dark_prismarine_slab[type=top]')
                    p(4314,f+3,z+k,'dark_prismarine_slab[type=top]')
                if z==1532:
                    p(4314,f+4,z,'sandstone_wall')
                    p(4314,f+5,z,'cut_sandstone_slab')
                else:
                    p(4314,f+4,z,cap)
            # 一对灯移到塔间，读图时保留左右轮廓。
            for z in (1529,1535):
                p(4313,f+1,z,'lantern')
                p(4315,f+1,z,'red_carpet')
            a(4311,f,1528,4311,f,1536,'red_carpet')
    def roof(self):
        # 主脊在转角楼两端折向院落。两路坡面按同一条起翘曲线计算，谷线下有抹角梁。
        a,p,n,s=self.a,self.p,self.n,self.s
        ceilings={}
        for x in range(4289,4320):
            for z in range(n-2,s+3):
                u=min(x-4302,4319-x)
                v=min(4319-x,x-4289)
                north=min(z-n+2,n+15-z)
                south=min(s-z+2,z-s+15)
                if x<4302 and max(north,south)<0:continue
                tower=min(z-n+2,s-z+2,8)
                main=min(tower,u)
                # 两山西端两格起翘，缓台以上退成山花。
                peak=max(north,south)
                wing=min(peak, v if v<3 else (min(8,(v-2)*2+2)if x<4302 else v))
                d=max(main,wing)
                if d<0:continue
                short=min(z-n+2,s+2-z)
                corner=min(max(4319-x,short),max(x-4289,abs(min(short,17-short))))
                lift=max(0,3-corner)
                rise=_rise2(d,8,False)+lift
                top=86+rise//2
                mat='dark_prismarine'if rise%2 else 'dark_prismarine_slab'
                arris=(d==8 or (peak==v and peak>=0)or (main==wing and main>0 and x<=4310))
                if arris:mat='prismarine_bricks' if rise%2 else 'prismarine_brick_slab'
                if d>0:a(x,85,z,x,top-1,z,POST if d<=2 else 'spruce_planks')
                elif lift:p(x,top-1,z,'dark_oak_planks')
                elif x==4289 or x==4319:p(x,85,z,ZLOG)
                else:p(x,85,z,XLOG)
                p(x,top,z,mat)
                if d==8 and ((main==8 and x==4310)or(wing==8 and z in (n+6,s-6))):
                    p(x,top,z,'prismarine_bricks')
                    p(x,top+1,z,'dark_prismarine_slab')
                if x==4294 and z in (n+6,s-6):
                    p(x,top+1,z,'dark_prismarine')
                    p(x,top+2,z,'dark_prismarine_stairs[facing=east]')
                ceilings[x,z]=top
        for z,k in ((n,1),(s,-1)):
            for i in range(12):
                v=z+k*i
                for x in (4291,4292):
                    e=ceilings[x,v]
                    if e>86:a(x,86,v,x,e-1,v,PLASTER)
            for x in range(4291,4318):
                p(x,85,z,XLOG)
            for x in range(4291,4304):
                p(x,85,z+13*k,XLOG)
                p(x,84,z+14*k,XLOG)
        for z in range(n,s+1):
            p(4317,85,z,ZLOG)
    def construct(self):
        self.plates()
        self.envelope()
        self.stair()
        self.rooms()
        self.roof()
def build(b):
    for side in (-1,1):Wing(b,side).construct()
