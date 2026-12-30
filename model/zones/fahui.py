"""长春园法慧寺。地盘见样069-1，塔用样069-3-2立面。详见 notes/fahui29.md。
X 向东，Z 向南，建筑中线 X3844，庭地面 Y69。以柱心间距计间，不以屋檐计。
"""
from math import hypot, sin, cos, ceil, pi
from timber import _Frame, _roof, _brackets
from voxel import P
from random import Random

X = 3844
SIGNS = (-1, 1)
COLS = (-20,-12,-4,4,12,20)
WC = (-28,-21,-15,-9,-3,3,9,15,21,28)
STONE = 'stone_bricks'
BASE = 'polished_andesite'
STEP = 'polished_andesite_slab'
WHITE = 'polished_diorite'
RED = 'stripped_mangrove_log'
LAC = 'mangrove_planks'
JADE = 'dark_prismarine'
BLUE = 'warped_planks'
DARK = 'dark_oak_planks'
PLANK = 'spruce_planks'
PAPER = 'white_terracotta'
GLASS = 'white_stained_glass_pane'
GILT = 'gold_block'
AIR = 'air'


def _panel(b,x,y,z,txt,face='south',back='blue_terracotta'):
    dx,dz={'north':(0,-1),'south':(0,1),'west':(-1,0),'east':(1,0)}[face]
    b.fill(x-dz*2,y,z-dx*2,x+dz*2,y,z+dx*2,back)
    b.fill(x+dx-dz*2,y,z+dz-dx*2,x+dx+dz*2,y,z+dz+dx*2,AIR)
    b.plaque(x+dx,y,z+dz,txt,facing=face)


def _lit(t,u,y,v,n=1):
    t.f(u,y-n,v,u,y-1,v,'chain')
    t.s(u,y-n-1,v,'lantern[hanging=true]')


def _post(t,u,v,f,e,up=False):
    t.s(u,f,v,DARK if up else WHITE)
    t.f(u,f+1,v,u,e-3,v,RED)
    t.s(u,e-2,v,JADE)
    t.s(u,e-1,v,t.beam(RED))


def _flight(t,n,r,span=3):
    """奏销档青砂石踏跺，各起半格。n 为实级数，r 为台面正缘。"""
    for i in range(1,n+1):
        v=r+n-i
        y=68+(i+1)//2
        if y>69:
            t.f(-span,69,v,span,y-1,v,STONE)
        t.f(-span,y,v,span,y,v,STEP if i%2 else BASE)
        for k in SIGNS:
            a=k*(span+1)
            t.f(a,69,v,a,y,v,WHITE)
            if not i%2:t.s(a,y+1,v,'polished_diorite_slab')


def _stair(t,u,v,f,n,advance=0):
    # 一跑二格宽的木梯，取背面角间。上端两侧留栏。
    dx,dz=((0,1),(-1,0),(0,-1),(1,0))[advance]
    for k in range(n):
        a=u+dx*k;c=v+dz*k
        y=f+k
        for i in (0,1):
            t.s(a+i*dz,y,c-i*dx,t.stairs('spruce',advance))
            if k:t.s(a+i*dz,y-1,c-i*dx,t.stairs('dark_oak',(advance+2)%4,True))
            t.f(a+i*dz,y+1,c-i*dx,a+i*dz,y+3,c-i*dx,AIR)
        if k>=n-4:
            for j in (-1,2):
                t.s(a+j*dz,f+n,c-j*dx,'dark_oak_fence')
    for k in range(2):
        a=u+dx*(n-5)+k*dz;c=v+dz*(n-5)-k*dx
        t.s(a,f+n,c,'dark_oak_fence')


def _screen(t,u,v,f,e,door=0,black=True):
    """两横掐栏，槛墙、糊纸棂扇和可通行门心。"""
    half=3
    for i in range(-half,half+1):
        k=abs(i)
        t.f(u+i,f,v,u+i,e-2,v,GLASS)
        t.f(u+i,f,v,u+i,f+1,v,('polished_blackstone' if black else DARK) if not door else LAC)
        t.s(u+i,e-2,v,t.beam(RED))
        if k==0 or k==half:
            t.f(u+i,f+1,v,u+i,e-3,v,LAC)
        elif e-f>=7:t.s(u+i,f+3,v,'mangrove_fence')
        if door:
            if k<=door-1:
                t.f(u+i,f,v,u+i,e-3,v,AIR)
            elif k==door:
                t.f(u+i,f,v,u+i,e-2,v,RED)
    if door:
        t.f(u-door,f+5,v,u+door,f+5,v,t.beam(RED))


def _cap(t,cols,r,y,kind='xie',o=2,faces=SIGNS):
    for i in faces:_brackets(t,cols,i*r,i,y-7,y,'temple',o)
    for u in cols:t.f(u,y-1,-r,u,y-1,r,t.beam(RED,1))
    for i in SIGNS:t.f(cols[0],y-1,i*r,cols[-1],y-1,i*r,t.beam(RED))
    _roof(t,y,cols[-1]-cols[0]+1,r*2+1,o,kind,'gray','temple',cols)


def _shell(b,z,r,f,upper,top,kind):
    """三座五间同柱距。倒座北向，前后殿同轴，后殿依台。"""
    t=_Frame(b,X,z,'n' if kind=='south' else 's')
    low=f-1
    podium=STEP if kind=='south' else BASE
    t.f(-21,69,-r-1,21,low-1,r+1,STONE)
    t.f(-21,low,-r-1,21,low,r+1,podium)
    t.f(-20,upper-1,-r,20,upper-1,r,PLANK)
    t.f(-20,top-1,-r,20,top-1,r,PLANK)
    vback=-r if kind=='back' else -r+3
    vfront=r-3
    for h,e in [(f,upper),(upper,top)]:
        up=h==upper
        for sign in SIGNS:
            line=vfront if sign==1 else vback
            # 影壁式厚山墙。上层挑廊和转角立柱相接。
            t.f(20*sign,h,-r,20*sign,e-2,r,PAPER)
            t.f(20*sign,h,-r,20*sign,h,r,STONE if not up else DARK)
            for a in (-16,-8,0,8,16):
                door=0
                if not a:
                    if not up and (sign==1 or kind=='main'):door=3
                    if up and (sign==1 or kind=='main'):door=2
                if not up and kind=='main' and sign==1 and abs(a)==8:door=2
                _screen(t,a,line,h,e,door)
            for u in COLS:
                _post(t,u,line,h,e,up)
                _post(t,u,r*sign,h,e,up)
            # 檐前穿枋小楣，青绿底上交替嵌金。楼层之间用暗挑枋。
            t.f(-20,e-1,r*sign,20,e-1,r*sign,t.beam(RED))
            t.f(-19,e-2,r*sign,19,e-2,r*sign,JADE)
            for a in (-16,-8,0,8,16):
                t.f(a-1,e-2,r*sign,a+1,e-2,r*sign,BLUE)
                t.s(a,e-2,r*sign,'chiseled_sandstone')
            if up and line!=r*sign:
                t.f(-19,h,r*sign,19,h,r*sign,'dark_oak_fence')
                for a in COLS[1:-1]:t.s(a,h,r*sign,RED)
                if (sign<0 and kind=='main') or (sign>0 and kind=='back'):
                    t.f(-2,h,r*sign,2,h,r*sign,AIR)
        for u in COLS:
            t.f(u,e-1,-r,u,e-1,r,t.beam('dark_oak_log',1))
        for a in (-16,-8,8,16):
            t.f(a,e-1,-r+1,a,e-1,r-1,t.beam('spruce_log',1))
            _lit(t,a,e-1,3 if kind=='main' else 1)
        if not up:
            for sign in SIGNS:
                t.f(-20,e-1,sign*(r+1),20,e-1,sign*(r+1),'dark_oak_slab[type=top]')
    _cap(t,COLS,r,top,'xie' if kind=='main' else 'gable',o=3 if kind=='main' else 2)
    # 楼梯设在次梢间，主殿东侧、两侧楼反向。
    if kind=='main':
        _stair(t,8,3,f,upper-f,3)
    elif kind=='south':
        _stair(t,10,-1,f,upper-f,3)
        # 倒座下层的踏面在半格，不能在首步再起一整格。
        t.f(9,72,-2,9,72,-1,BASE)
        for sign in SIGNS:
            t.f(-20,72,sign*(r-3),20,72,sign*(r-3),BASE)
            if sign==1:t.f(-2,72,sign*(r-3),2,72,sign*(r-3),STEP)
            for a in COLS:t.s(a,72,sign*r,WHITE)
            t.f(sign*20,72,-r,sign*20,72,r,STONE)
        # 挂笔匾后是倒座连续落地扇。南面不再另开山门。
    else:
        _stair(t,-16,0,f,upper-f,3)
    return t


def _small_stupa(t,u,v):
    """资料570、152所记楠木扫金二层塔，原位置与样式未明，两侧对设。"""
    t.f(u-2,73,v-1,u+2,73,v+1,DARK)
    t.f(u-1,74,v-1,u+1,74,v+1,'stripped_spruce_log')
    t.s(u,74,v+1,GILT)
    for i in SIGNS:
        t.s(u+2*i,74,v,'chiseled_sandstone')
    for y,r in [(75,2),(77,1)]:
        for a in range(-r,r+1):
            for c in range(-r,r+1):
                if max(abs(a),abs(c))<r:m='cut_sandstone'
                elif abs(a)==abs(c):m='oak_slab[type=top]'
                else:m='oak_slab'
                t.s(u+a,y,v+c,m)
    t.s(u,76,v,'chiseled_sandstone')
    for i in SIGNS:t.s(u+i,76,v,'spruce_fence')
    t.s(u,78,v,GILT)
    t.s(u,79,v,'lightning_rod')


def _furniture(b):
    t=_Frame(b,X,785,'s')
    for i in SIGNS:
        _small_stupa(t,8*i,-1)
        # 楼上两壁图案与香架。下层中路不断。
        if i<0:
            t.f(16*i,81,-3,18*i,81,2,DARK)
            t.f(18*i,82,-3,18*i,84,2,'bookshelf')
            t.f(18*i,85,-3,18*i,85,2,'dark_oak_slab')
            t.s(i*16,82,-2,'flower_pot')
            t.s(i*16,82,1,'lantern')
        t.f(i*8,81,-3,i*8,81,1,'red_carpet')
        t.s(i*6,81,0,'polished_blackstone')
        t.s(i*6,82,0,'chiseled_sandstone')
        t.s(i*6,83,0,'shroomlight')
        t.s(i*6,84,0,'dark_oak_slab')
    t=_Frame(b,X,759,'s')
    # 后殿悬额在后金柱，殿下须能看清全额，御书用楷体代排。
    t.f(-4,73,-4,4,79,-4,DARK)
    t.f(-3,74,-3,3,78,-3,'brown_terracotta')
    t.f(-2,74,-2,2,77,-2,RED)
    t.f(-1,74,-1,1,74,-1,'chiseled_sandstone')
    t.s(0,75,-1,'cut_sandstone')
    for i in SIGNS:
        t.s(i,75,-1,t.stairs('sandstone',1 if i>0 else 3))
        t.s(i,76,-2,'shroomlight')
    t.s(0,76,-1,GILT)
    t.f(-1,77,-2,1,77,-2,'chiseled_sandstone')
    for i in SIGNS:
        t.f(4*i,73,-4,4*i,79,-4,RED)
        t.f(2*i,73,-1,2*i,74,-1,DARK)
        t.s(2*i,75,-1,'lantern')
        t.f(7*i,73,-4,10*i,73,-4,'dark_oak_slab[type=top]')
        t.f(7*i,73,-5,10*i,77,-5,'bookshelf')
        t.f(7*i,78,-5,10*i,78,-5,'dark_oak_slab')
    t.f(-3,73,0,3,73,0,'dark_oak_slab[type=top]')
    for a in (-3,-1,1,3):
        t.s(a,73,0,DARK)
        t.s(a,74,0,'flower_pot' if abs(a)==1 else 'lantern')
    t.f(-2,73,2,2,73,2,'red_carpet')
    _panel(b,X,78,757,'光明性海',back='polished_blackstone')
    for t,f in ((_Frame(b,X,759,'s'),81),(_Frame(b,X,836,'n'),80)):
        for sign in SIGNS:
            t.f(12*sign,f,-3,17*sign,f,-3,DARK)
            t.f(13*sign,f+1,-3,16*sign,f+3,-3,'bookshelf')
            t.f(12*sign,f+4,-3,17*sign,f+4,-3,'dark_oak_slab')
            t.s(12*sign,f+1,-3,'lantern')
            for v in (-1,1):
                t.f(5*sign,f,v,9*sign,f,v,'dark_oak_slab[type=top]')
                t.s(8*sign,f,v,DARK)
                t.s(5*sign,f,v,DARK)
                t.s(5*sign,f+1,v,'flower_pot')
        t.f(-2,f,-1,2,f,1,'red_carpet')


def _link(b):
    # 两道廊房。明间同轴，端柱分别与正后殿檐柱相交。
    t=_Frame(b,X,771,'s')
    t.f(-4,69,-5,4,71,5,STONE)
    t.f(-4,72,-5,4,72,5,BASE)
    t.f(-4,80,-5,4,80,5,PLANK)
    t.f(-4,87,-5,4,87,5,PLANK)
    for f in (73,81):
        for i in SIGNS:
            u=i*4
            t.f(u,f,-5,u,f,5,DARK)
            t.f(u,f+1,-5,u,f+4,5,GLASS)
            t.f(u,f+5,-5,u,f+5,5,LAC)
            for v in (-6,0,6):
                _post(t,u,v,f,f+7,f>80)
                t.f(-4,f+6,v,4,f+6,v,t.beam(RED))
            for v in (-3,3):
                t.s(u,f+3,v,LAC)
            t.f(u,f+6,-6,u,f+6,6,t.beam(RED,1))
        t.f(-1,f,-5,1,f,5,'red_carpet')
        for v in (-3,3):_lit(t,v,f+6,v)
    # 勾连搭顶压住两端低檐，采用纵脊，侧边开窗。
    tr=_Frame(b,X,771,'e')
    _roof(tr,88,17,9,1,'gable','gray','temple',(-8,0,8))


def _wings(b):
    """东西纵向配楼。中部前檐收进，在前后两端各转回四格。"""
    for i in SIGNS:
        t=_Frame(b,X+i*30,810,'w' if i>0 else 'e')
        t.f(-29,69,-6,29,70,6,STONE)
        t.f(-29,71,-6,29,71,6,BASE)
        t.f(-28,79,-5,28,79,5,PLANK)
        t.f(-28,86,-5,28,86,5,PLANK)
        for side in SIGNS:
            t.f(side*18,69,5,side*28,70,9,STONE)
            t.f(side*18,71,5,side*28,71,9,BASE)
            t.f(side*18,79,5,side*28,79,9,PLANK)
            t.f(side*18,86,5,side*28,86,9,PLANK)
            for f in (72,80):
                t.f(28*side,f,-5,28*side,f+6,9,PAPER)
                t.f(28*side,f,-5,28*side,f,9,STONE)
                t.f(18*side,f,5,18*side,f+6,9,PAPER)
                t.f(21*side,f,9,28*side,f+6,9,PAPER)
                t.f(18*side,f,9,21*side,f+6,9,RED)
                for q in (18,21,28):_post(t,q*side,9,f,f+7,f==80)
            _roof(_Frame(b,*t.pt(side*23,5),'s'),87,11,11,1,'hip','gray','temple',(-5,0,5))
        for f in (72,80):
            e=f+7
            for v in (-5,2):
                for a,c in zip(WC,WC[1:]):
                    t.f(a+1,f,v,c-1,f+1,v,'polished_blackstone')
                    t.f(a+1,f+2,v,c-1,e-2,v,GLASS)
                    t.f(a+1,f+3,v,c-1,f+3,v,'mangrove_fence')
                    t.f(a+1,e-2,v,c-1,e-2,v,LAC)
                    if (a+c)%2==0:
                        t.f((a+c)//2,f+1,v,(a+c)//2,e-2,v,LAC)
                if v==2 or (f==72 and i<0):
                    # 只有西配楼下层穿堂通往山门。图上的南楼为倒座。
                    t.f(-2,f,v,2,e-3,v,AIR)
                    for k in SIGNS:t.f(k*2,f,v,k*2,e-2,v,RED)
            if f>72:t.f(-17,f,5,17,f,5,'dark_oak_fence')
            for a in WC:
                for v in (-5,2,5):_post(t,a,v,f,e,f>72)
                t.f(a,e-1,-5,a,e-1,5,t.beam('dark_oak_log',1))
            for v in (-5,5):
                t.f(-28,e-2,v,28,e-2,v,JADE)
                t.f(-28,e-1,v,28,e-1,v,t.beam(RED))
                for k in (-24,-18,-12,-6,0,6,12,18,24):t.s(k,e-2,v,BLUE if k else 'chiseled_sandstone')
            for a in (-18,-6,6,18):
                t.f(a,e-1,-5,a,e-1,2,t.beam('spruce_log',1))
                _lit(t,a,e-1,0)
            for a in (-18,-12,-6,6,12):
                # 两翼分设柜格、低案与坐具。回转区保持空净。
                t.f(a-1,f,-4,a+1,f+2,-4,'bookshelf' if (a//6+f)%3 else DARK)
                t.f(a-1,f+3,-4,a+1,f+3,-4,'dark_oak_slab')
                t.f(a-1,f,-3,a+1,f,-3,'dark_oak_slab[type=top]')
                t.s(a,f+1,-3,'flower_pot')
        _cap(t,WC,5,87,kind='hip',o=2)
        _stair(t,14,-1,72,8,3)
        _flight(t,6,6,2)
        # 转角两楼层标高不同，立面只在交接处开通道。
        for z in (787,833):
            u=X+i*21
            for f in (72,80):
                b.fill(u-1,f+1,z-1,u+1,f+5,z+1,AIR)
                b.fill(u,f,z-1,u,f,z+1,'polished_andesite_stairs[facing='+('west' if i>0 else 'east')+']' if z==787 else STEP)
                if z==833 and f==80:
                    b.fill(u,f,z-1,u,f,z+1,AIR)
                    b.fill(u,79,z-1,u,79,z+1,PLANK)
                if z==833 and f==72:b.fill(X+i*20,f,z-1,X+i*20,f,z+1,STEP)
    # 西口背面的登台不作前檐踏跺，三格石梯接山路。
    for n in range(3):
        x=X-39+n
        if n:b.fill(x,69,808,x,68+n,812,STONE)
        b.fill(x,69+n,808,x,69+n,812,'polished_andesite_stairs[facing=east]')


# 由下往上。正、背与左右四面同制。G 为龛内像，K 为深底，C 为券和边框。
SHRINE=('RCKGKCR','RCKGKCR','RCKGKCR','RCCGCCR','RDKCKDR','RDKDKDR')
FILLS=dict(R='chiseled_red_sandstone',C='cut_sandstone',G='yellow_terracotta',
           K='black_terracotta',D='chiseled_sandstone')
def _tower(b,x,z,f):
    """三层七檐。b 为总缓冲，f 是塔院台面脚位。全高 2+14+11+14+6 格。"""
    def put(a,h,c,m):b.set(x+a,f+h,z+c,m)
    def inside(a,c,r,s):
        if max(abs(a),abs(c))>r:return False
        if s==8:return abs(a)+abs(c)<=round(r*1.4142)
        if s==0:return hypot(a,c)<=r+.32
        return True
    def layer(h,r,s,mat):
        for a in range(-r,r+1):
            for c in range(-r,r+1):
                if inside(a,c,r,s):put(a,h,c,mat)
    def four(a,h,c,mat):
        for j in range(4):
            put(a,h,c,mat(j) if callable(mat) else mat)
            a,c=-c,a
    def toward(material,dir=0,top=False):
        return lambda j:material+'_stairs[facing='+('north','east','south','west')[(j+dir)%4]+',half='+('top' if top else 'bottom')+']'
    def eaves(y,r,s,tile,slab,trim):
        # 瓦垄分三圈抬高。方与八角檐收头微挑，圆檐整圈顺势收分。
        for a in range(-r,r+1):
            for c in range(-r,r+1):
                if not inside(a,c,r,s):continue
                A,C=abs(a),abs(c)
                outer=not inside(a,c,r-1,s)
                inner=inside(a,c,r-2,s)
                if s==8:corner=(max(A,C)==r and A+C==round(r*1.4142))
                else:corner=s==4 and A==C==r
                if outer:
                    put(a,y,c,tile if corner else slab+'_slab')
                    if corner:put(a,y+1,c,slab+'_slab')
                elif inner:
                    put(a,y,c,trim)
                    put(a,y+1,c,tile)
                else:
                    put(a,y,c,tile)
                    if max(A,C)==r-1 and min(A,C) in (0,r-1) and s:
                        put(a,y+1,c,slab+'_slab')
                    if not (a*c) or (s==4 and A==C):
                        put(a,y-1,c,'chiseled_sandstone')
        # 檐下跺、翘和昂从中轴与转角出，不能占住龛首。
        for k in range(-r+2,r-1,2):
            if inside(k,r-1,r-1,s):
                four(k,y-1,r-1,toward('dark_prismarine',0,True))
    # 石雕须弥座和汉白玉栏。正面留出小踏跺。
    layer(0,5,4,WHITE);layer(1,5,4,'smooth_quartz')
    for k in range(-5,5):
        four(k,1,5,'quartz_pillar' if k%2 else 'chiseled_quartz_block')
        four(k,2,5,'diorite_wall')
        if k in (-5,-2,2):four(k,2,5,WHITE)
        if k==-5:four(k,3,5,'quartz_slab')
    for h in range(2):
        for a in range(-1,2):
            put(a,h,7-h,'quartz_stairs[facing=north]')
            if h:put(a,0,6,'smooth_quartz')
            put(a,h+2,5,AIR)
    # 方层。柱与竖边框各一道，两侧点龛，以灰金块代釉龛内像。
    layer(2,4,4,'cut_sandstone')
    for h in range(3,10):
        layer(h,4,4,'terracotta')
        for k in range(-4,4):
            if k==-4:m=RED if h<9 else JADE
            elif h==9:m=JADE if k%2 else 'chiseled_sandstone'
            elif abs(k)==3:m='chiseled_red_sandstone' if h%2==0 else 'cut_sandstone'
            else:m='chiseled_red_sandstone' if (k+h)%2 else 'chiseled_polished_blackstone'
            four(k,h,4,m)
    # Java 在七格宽的完整承托面上另覆细纹。Archivox 内保留能独立辨认的方块龛。
    for h,row in enumerate(SHRINE,3):
        for k,key in enumerate(row,-3):four(k,h,4,FILLS[key])
    # 先翡翠色，再黄色。两檐中间另承五踩斗栱的格数示意。
    eaves(10,6,4,JADE,'dark_prismarine',JADE)
    layer(12,4,4,'cut_red_sandstone')
    for k in (-4,-2,0,2):
        four(k,12,4,BLUE)
        four(k,12,5,toward('sandstone',0,True))
    eaves(13,6,4,'cut_sandstone','cut_sandstone','yellow_terracotta')
    layer(15,4,8,'red_terracotta')
    # 八方层。八面做龛，八条转角用竖向界柱。
    layer(16,4,8,'cut_sandstone')
    for h in range(17,23):
        layer(h,3,8,'bricks')
        for k in (-1,1):
            four(k,h,3,'cut_sandstone' if h<22 else JADE)
        mat=['cut_red_sandstone','black_terracotta','yellow_terracotta',
             'chiseled_sandstone','chiseled_red_sandstone',JADE][h-17]
        four(0,h,3,mat)
        four(2,h,2,mat)
    eaves(23,5,8,'blue_terracotta','prismarine_brick',BLUE)
    layer(25,3,8,JADE)
    for k in (-1,1):four(k,25,3,'chiseled_sandstone')
    eaves(26,4,8,'purple_terracotta','purpur','purpur_block')
    # 圆层起收分。样069-3-2所见上部三檐为绿、黄、青。
    layer(27,3,8,'cut_sandstone')
    layer(28,3,8,'red_sandstone')
    for h in range(29,34):
        layer(h,2,0,'bricks')
        for k in (-1,1):four(k,h,2,'cut_sandstone' if h!=33 else JADE)
        four(0,h,2,['cut_red_sandstone','black_terracotta','yellow_terracotta','chiseled_sandstone',JADE][h-29])
    eaves(34,4,0,JADE,'dark_prismarine',JADE)
    layer(36,2,0,'cut_red_sandstone')
    eaves(37,3,0,'cut_sandstone','cut_sandstone','yellow_terracotta')
    layer(39,2,0,JADE)
    eaves(40,3,0,'blue_terracotta','prismarine_brick',BLUE)
    # 铜包金覆钟刹。九尺六寸取六格，顶部标高 f+47。
    layer(41,1,0,'waxed_cut_copper')
    layer(42,1,0,'waxed_exposed_cut_copper')
    for j in range(4):
        a,c=((1,0),(0,-1),(-1,0),(0,1))[j]
        put(a,43,c,'waxed_cut_copper_slab')
    put(0,43,0,GILT)
    put(0,44,0,'waxed_cut_copper')
    put(0,45,0,GILT)
    put(0,46,0,'lightning_rod')


def _tower_court(b):
    x=3796;z=769
    # 模型庭院 29×29。环廊架在高台，南面正中留入塔院的口。
    b.fill(x-14,69,z-14,x+14,70,z+14,STONE)
    b.fill(x-14,71,z-14,x+14,71,z+14,BASE)
    b.fill(x-9,71,z-9,x+9,71,z+9,'smooth_stone')
    for d in ('s','e','n','w'):
        t=_Frame(b,x,z,d)
        t.f(-14,72,14,14,76,14,PAPER)
        t.f(-14,72,14,14,72,14,STONE)
        t.f(-14,77,10,14,77,14,PLANK)
        for a in (-14,-10,-6,-2,2,6,10,14):
            _post(t,a,14,72,78)
            _post(t,a,10,72,78)
            t.f(a,77,10,a,77,14,t.beam('dark_oak_log',1))
        t.f(-14,76,10,14,76,10,JADE)
        t.f(-14,77,10,14,77,10,t.beam(RED))
        for u in (-8,8):_lit(t,u,77,12)
        for a in (-8,0,8):
            if d in ('s','e') and a==0:
                t.f(-1,72,14,1,76,14,AIR)
                t.f(-1,76,14,1,76,14,t.beam(RED))
            else:
                t.f(a-1,74,14,a+1,75,14,'dark_oak_fence')
        _roof(_Frame(b,*t.pt(0,12),d),78,29,5,1,'hip','gray','temple',(-14,-10,-6,-2,2,6,10,14))
    # 南口与东侧书屋小院各以三级短踏连接。
    for d in ('s','e'):
        t=_Frame(b,x,z,d)
        for k in range(3):
            v=17-k
            if k:t.f(-1,69,v,1,68+k,v,STONE)
            t.f(-1,69+k,v,1,69+k,v,t.stairs('polished_andesite',2))
            for i in SIGNS:t.f(2*i,69,v,2*i,69+k,v,WHITE)
    _tower(b,x,z,72)


def _study(b):
    # 西书屋前后两卷共用一道承檩，隔断只合后部。东侧图中另有两间无名屋。
    for i in SIGNS:
        west=i<0
        x=X+i*26
        r=6
        cols=(-6,0,6)
        t=_Frame(b,x,759,'s')
        n=-12 if west else -5
        t.f(-6,69,n,6,69,4,BASE)
        for a in (-6,6):
            t.f(a,70,n,a,75,4,PAPER)
            t.f(a,70,n,a,70,4,STONE)
        for v in ((n,-4,4) if west else (n,4)):
            t.f(-6,75,v,6,75,v,t.beam(RED))
            for a in cols:_post(t,a,v,70,76)
            if v==-4 and west:
                for k in SIGNS:
                    t.f(5*k,70,v,4*k,74,v,'dark_oak_fence')
                    t.f(k,74,v,5*k,74,v,LAC)
                continue
            for a in (-3,3):
                t.f(a-2,70,v,a+2,71,v,DARK)
                t.f(a-2,72,v,a+2,74,v,GLASS)
                t.f(a-2,74,v,a+2,74,v,LAC)
                t.f(a,71,v,a,74,v,LAC)
            if v==4:
                a=3 if west else -3
                t.f(a-1,70,4,a+1,73,4,AIR)
                for k in SIGNS:t.f(a+2*k,70,4,a+2*k,74,4,RED)
                t.f(a-1,69,5,a+1,69,5,t.stairs('polished_andesite',2))
            else:
                t.f(-4,70,n+1,4,72,n+1,'bookshelf' if west else DARK)
                t.f(-4,73,n+1,4,73,n+1,'dark_oak_slab')
        for v in ((-8,0) if west else (0,)):
            u=_Frame(b,x,759+v,'s')
            _cap(u,cols,4,76,kind='juan' if west else 'gable',o=1)
            u.f(-5,75,-3,5,75,3,PLANK)
            for a in (-3,3):_lit(u,a,75,0)
        # 两卷相交处檐口不悬灯，立柱跨层牢靠。
        if west:
            t.f(-5,70,-9,-5,73,-5,'bookshelf')
            t.f(-5,74,-9,-5,74,-5,'dark_oak_slab')
            t.f(4,70,-9,5,70,-5,'dark_oak_slab[type=top]')
            t.f(4,71,-8,5,71,-5,'light_gray_carpet')
            t.f(-4,70,0,0,70,0,'dark_oak_slab[type=top]')
            for u in (-4,0):t.s(u,70,0,DARK)
            t.s(-2,71,0,'flower_pot');t.s(-3,71,0,'stone_pressure_plate')
            t.s(-2,70,-2,t.stairs('dark_oak',2))
            # 石秀松苍；小景只以书屋外盆架表意。
            for u,v in [(-5,2),(5,2)]:
                t.s(u,70,v,'dark_oak_planks')
                t.s(u,71,v,'potted_bamboo')
            _panel(b,x+3,74,763,'靜娛書屋',back=DARK)
        else:
            t.f(2,70,-3,4,70,1,'dark_oak_slab[type=top]')
            t.f(2,71,0,4,71,1,'green_carpet')
            t.f(4,71,-3,4,72,-3,PLANK)
            t.s(4,73,-3,'lantern')
    # 西北角两座小院通过正殿前后两侧的门相通，穿墙开口按同图折线。
    for sign in SIGNS:
        a=X+sign*20
        b.fill(a,69,766,a,73,776,PAPER)
        b.fill(a,74,766,a,74,776,'deepslate_tiles')
        b.fill(a,69,769,a,72,773,AIR)
        for j in (-1,1):
            b.fill(a,69,771+3*j,a,73,771+3*j,STONE)
            b.set(a,72,771+2*j,'polished_andesite_stairs[facing='+('south' if j>0 else 'north')+',half=top]')
        b.fill(a,73,769,a,73,773,'polished_deepslate')
    b.fill(X+33,69,753,X+33,73,782,PAPER)
    b.fill(X+33,74,753,X+33,74,782,'deepslate_tiles')
    b.fill(X+33,69,770,X+33,72,772,AIR)
    # 书屋前半院矮廊接塔院东南角。
    b.fill(3811,69,780,3823,69,782,BASE)
    b.fill(3811,75,780,3823,75,782,PLANK)
    for u in (3811,3815,3819,3823):
        for v in (780,782):
            b.fill(u,70,v,u,74,v,RED)
    b.fill(3811,76,779,3823,76,783,'deepslate_tile_slab')
    b.fill(3811,76,780,3823,76,782,'deepslate_tiles')
    b.fill(3811,77,781,3823,77,781,'polished_deepslate_slab')
    for u in (3813,3817,3821):
        b.fill(u-1,69,779,u+1,69,779,'polished_andesite_stairs[facing=south]')


def _gate(b,g):
    # 两张地盘的独立西向门在山口。旧版的两道口只留这里一道。
    x=3712;z=804
    g.paving((971,489),(996,489),(1004,486.25),(1013,485.5),(1013,482))
    g.paving((1004,486.25),(1009,490.5),(1016.75,490.5))
    g.paving((992,489),(993,482),(994,475))
    g.house(994,474,23,9,5,style='service',roof='gable')
    b.land(3703,788,3720,818)
    t=_Frame(b,x,z,'w')
    # 一间西向，小城关的墙厚与高程从图上宽度和原石比例推演。
    for i in SIGNS:
        for u in range(5,18):
            height=6 if u<12 else 5 if u<15 else 4
            t.f(i*u,69,0,i*u,70,0,STONE)
            t.f(i*u,71,0,i*u,68+height,0,'red_terracotta')
            t.f(i*u,69+height,-1,i*u,69+height,1,'deepslate_tile_slab')
            t.s(i*u,69+height,0,'deepslate_tiles')
        t.f(i*3,69,-3,i*5,76,3,STONE)
        t.f(i*3,69,3,i*3,74,3,WHITE)
        t.f(i*3,69,-3,i*3,74,-3,WHITE)
        for v in (-3,3):
            t.f(i*5,70,v,i*5,76,v,'red_terracotta')
            t.f(i*4,70,v,i*4,75,v,'polished_andesite')
        t.f(i*2,72,-3,i*2,72,3,t.stairs('polished_andesite',3 if i>0 else 1,True))
        t.f(i*2,73,-3,i*2,74,3,BASE)
        t.f(i,73,-3,i,73,3,t.stairs('polished_andesite',3 if i>0 else 1,True))
        t.f(i*2,69,0,i*2,71,0,RED)
    t.f(-2,74,-3,2,75,3,BASE)
    t.f(-5,76,-3,5,76,3,LAC)
    t.f(-4,77,-3,4,77,3,PLANK)
    t.f(-2,73,-1,2,73,-1,t.beam(RED))
    _cap(t,(-5,5),3,78,'xie',o=2)
    _panel(b,3709,75,804,'普香界','west','smooth_stone')
    # 近山的墙脚爬坡收进岗石，避开西向门口。
    for sign in SIGNS:
        for u in range(13,23):
            for k in range(-4,5):
                h=max(0,6-(abs(18-u)+abs(k))//2)
                if h<1 or (u<=17 and abs(k)<=1):continue
                v=804+sign*u
                a=x+k
                b.fill(a,69,v,a,68+h,v,'stone' if (k+u)%5 else 'andesite')
                b.set(a,h+69,v,'grass_block' if (u+k)%4 else 'tuff')


def _garden(b):
    from grove import tree
    from blockstates import string
    # 两厢之间不补大树。苍松、花木和冈石只落在山门外、静娱院与南岸。
    for j,(x,z,kind) in enumerate(((3705,782,0),(3720,824,0),(3744,790,0),(3742,819,2),
            (3765,806,2),(3768,792,2),(3786,812,0),(3801,830,2),
            (3815,773,0),(3872,776,2),(3886,802,0),(3895,829,0),(3808,852,0))):
        b.land(x-1,z-1,x+1,z+1)
        b.set(x,68,z,'podzol')
        for dx,y,dz,key in zip(*tree(kind,8+j)):
            p=(x+int(dx),68+int(y),z+int(dz))
            if b.get(*p) in (None,AIR):
                b.set(*p,string(int(key),compact=True))


def apply(g):
    b=g.b
    b.land(3782,747,3880,844)
    b.fill(3782,68,747,3880,68,844,'grass_block')
    b.fill(3809,68,753,3879,68,841,'stone')
    b.fill(3817,68,790,3871,68,831,STONE)
    b.fill(3820,68,794,3868,68,828,'stone')
    b.fill(3841,68,754,3847,68,842,BASE)
    b.fill(3802,68,808,3870,68,812,BASE)
    b.fill(3795,68,772,3797,68,794,BASE)
    b.fill(3808,68,768,3885,68,772,BASE)
    b.fill(3819,68,762,3822,68,773,BASE)
    b.fill(3791,68,790,3798,68,790,BASE)
    b.fill(3852,68,770,3856,68,773,BASE)
    _gate(b,g)
    _tower_court(b)
    _study(b)
    main=_shell(b,785,8,73,81,89,'main')
    back=_shell(b,759,6,73,81,88,'back')
    south=_shell(b,836,7,73,80,87,'south')
    _link(b)
    _wings(b)
    _flight(main,8,9)
    _flight(south,7,8)
    _furniture(b)
    _panel(b,X,79,793,'法慧寺')
    _panel(b,X,78,829,'福佑大千','north')
    _garden(b)
    g.visit('法慧寺',1025,492)
    g.visit('多宝琉璃塔',1013,482.5,71)
