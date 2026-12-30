"""泽兰堂、爱山楼、环碧亭与南山四座。以样071-1、076-3及长春园总平面放线。"""
from math import sin,cos,hypot,ceil,exp,sqrt
from timber import _Frame, _roof, pavilion, hall
from voxel import P
from zones.fahui import _panel

X,Z,A,C=4212,742,781,859
COL=(-19,-11,-4,4,11,19)
LOU=(-16,-10,-4,4,10,16)
SIG=(-1,1)
AIR='air'
S='stone_bricks'
PL='polished_andesite'
TR='polished_andesite_slab'
WH='smooth_stone'
PD='polished_diorite'
G='grass_block'
RAIL='dark_oak_fence'
DARK='dark_oak_planks'
WOOD='spruce_planks'
WALL='white_terracotta'
RED='stripped_mangrove_log'
NAN='stripped_spruce_log'
LAC='mangrove_planks'
GLASS='white_stained_glass_pane'
BLUE='light_blue_stained_glass_pane'
ST='spruce_stairs'
ROCK=('stone','tuff','andesite','stone','tuff','andesite','cobblestone','stone')
def stone(x,y,z):
    return ROCK[(x*199+z*133+y*61+((x*z+y*y)//8))%len(ROCK)]

def path(b,pts,r=1,mat=PL,y=68):
    for (x,z),(a,c) in zip(pts,pts[1:]):
        n=max(1,abs(x-a),abs(z-c))
        for k in range(n+1):
            i=round(x+(a-x)*k/n)
            j=round(z+(c-z)*k/n)
            b.fill(i-r,y,j-r,i+r,y,j+r,mat)
            b.fill(i-r,y+1,j-r,i+r,y+3,j+r,AIR)

def base(t,l,r,u,v,f,material=WH):
    t.f(l,68,u,r,f-2,v,S)
    t.f(l,f-1,u,r,f-1,v,material)
    if material!=WH:
        for a in (l,r):t.f(a,f-1,u,a,f-1,v,WH)
        for b in (u,v):t.f(l,f-1,b,r,f-1,b,WH)

def stair(t,u,v,top,h,dir,width,lower=69,edge=True):
    """从近台第一格下行。每级降半格，dir 为局部下行方向。"""
    x,z=((0,1),(-1,0),(0,-1),(1,0))[dir]
    for n in range(h*2):
        a=u+n*x;c=v+n*z
        y=top-1-(n+1)//2
        if y>lower:t.f(a-z*width,lower,c+x*width,a+z*width,y-1,c-x*width,S)
        t.f(a-z*width,y,c+x*width,a+z*width,y,c-x*width,TR if n%2==0 else PL)
        if edge:
            for i in SIG:
                l=a+i*z*(width+1);k=c-i*x*(width+1)
                t.f(l,min(y,lower),k,l,y,k,PD)
                if n%2:t.s(l,y+1,k,'polished_diorite_slab')

def lit(t,u,y,v):
    t.s(u,y,v,'chain')
    t.s(u,y-1,v,'lantern[hanging=true]')

def post(t,u,v,f,e,nan=False,up=False):
    t.s(u,f,v,DARK if up else PD)
    t.f(u,f+1,v,u,e-1,v,NAN if nan else RED)

def grid(t,cols,r,f,e,nan=False):
    for u in cols:t.f(u,e-1,-r,u,e-1,r,t.beam(NAN if nan else 'dark_oak_log',1))
    for s in SIG:
        t.f(cols[0],e-1,s*r,cols[-1],e-1,s*r,t.beam(NAN if nan else RED))
        for u in cols:
            t.s(u,e-1,s*(r+1),t.stairs('spruce' if nan else 'dark_oak',0 if s>0 else 2,True))
        for l,h in zip(cols,cols[1:]):
            m=(l+h)//2
            if h-l>4:
                t.f(l+1,e-2,s*r,h-1,e-2,s*r,WOOD if nan else DARK)
                t.s(m,e-2,s*r,'stripped_oak_wood'if nan else 'chiseled_sandstone')
    # 短椽和梁底油饰止于两山以内。
    for v in (-r+2,0,r-2):
        t.f(cols[0]+1,e,v,cols[-1]-1,e,v,t.beam(NAN if nan else 'dark_oak_log'))
    for a,c in zip(cols,cols[1:]):
        if c-a>=5 and a<0<c:lit(t,0,e-1,0)

def facade(t,cols,v,f,e,door,nan=False,up=False):
    wood='spruce' if nan else 'mangrove'
    timber=WOOD if nan else LAC
    for n,(a,c)in enumerate(zip(cols,cols[1:])):
        if n in door:
            t.f(a+1,f,v,c-1,e-2,v,AIR)
            t.f(a+1,e-2,v,c-1,e-2,v,timber)
            for k in (a+1,c-1):
                t.f(k,f,v,k,e-2,v,timber)
                t.f(k,f+2,v,k,e-4,v,wood+'_fence')
            t.f(a+2,e-3,v,c-2,e-3,v,wood+'_fence')
        else:
            t.f(a+1,f,v,c-1,f+1,v,DARK if up else 'polished_basalt')
            t.f(a+1,f+2,v,c-1,e-2,v,GLASS)
            t.f(a+1,f+2,v,c-1,f+2,v,timber)
            t.f(a+1,e-2,v,c-1,e-2,v,timber)
            for u in range(a+2,c,2):
                t.f(u,f+3,v,u,e-3,v,wood+'_fence')
            if e-f>=8:
                t.f(a+1,e-4,v,c-1,e-4,v,wood+'_fence')
    for u in cols:post(t,u,v,f,e,nan,up)

def chair(t,u,f,v,side=0):
    t.s(u,f,v,t.stairs('dark_oak',side))
    for a in SIG:
        if side%2:t.s(u,f,v+a,'dark_oak_slab')
        else:t.s(u+a,f,v,'dark_oak_slab')

def screen(t,u,f,v,w=3):
    """侧向碧纱橱，中间三格通行。"""
    for i in SIG:
        t.f(u,f,v+2*i,u,f+5,v+w*i,'lime_stained_glass_pane')
        t.f(u,f,v+2*i,u,f+5,v+2*i,NAN)
        t.f(u,f,v+w*i,u,f+5,v+w*i,NAN)
        t.f(u,f+1,v+2*i,u,f+1,v+w*i,'spruce_fence')
    t.f(u,f+5,v-w,u,f+5,v+w,t.beam(NAN,1))
    t.f(u,f+4,v-1,u,f+4,v+1,'spruce_fence')

def zuo(t,u,f,v,m=0):
    # 明黄褥、靠背和扶手。两侧有低几。
    dx,dz=((0,1),(-1,0),(0,-1),(1,0))[m]
    for i in range(-3,4):
        for j in (0,1,2):
            a=u+i*dz+j*dx;c=v-i*dx+j*dz
            t.s(a,f,c,DARK)
            if abs(i)<3:t.s(a,f+1,c,'yellow_carpet')
            else:t.s(a,f+1,c,'dark_oak_slab')
        t.f(u+i*dz,f+1,v-i*dx,u+i*dz,f+2,v-i*dx,'stripped_dark_oak_log')
        if abs(i)<3:t.s(u+i*dz,f+3,v-i*dx,'chiseled_sandstone')
    t.s(u,f+4,v,'cut_sandstone_slab')

def tea(t,u,v,f):
    # 紫檀茶架。书中照片为清代茶具参照，原物在屋内的具体位置无从复核。
    for i in (-2,2):t.f(u+i,f,v,u+i,f+3,v,RAIL)
    for y in (f,f+2):
        t.f(u-1,y,v,u+1,y,v,'dark_oak_slab[type=top]')
        for i in (-1,1):t.s(u+i,y+1,v,'flower_pot')
    t.f(u-2,f+4,v,u+2,f+4,v,'dark_oak_slab')
    t.s(u,f+3,v,'potted_crimson_fungus')
    t.s(u,f+1,v,'potted_brown_mushroom')

def north_steps(t,i):
    # 样076-3两图均见西十七格、东十六格。柱心尺度下每跑约十五格长，
    # 两个或一个楼梯方块在半格处再分面。高程沿用地形，顶面与夹门地坪差五格。
    # 最外一格接平路，两侧踏面都要到69。末段折级前移一格，台顶与台脚保持平。
    split=(6,13) if i<0 else (13,)
    for n in range(15):
        r=i*(5+n);d=8 if n==13 else (2*n+2)//3
        h=73-d//2
        if h>68:t.f(r,68,-17,r,h-1,-13,S)
        skin=TR if d%2 else WH if n%3==0 else PL
        if n in split:skin=t.stairs('polished_andesite',3 if i<0 else 1)
        t.f(r,h,-17,r,h,-13,skin)
        for v in (-18,-12):
            t.f(r,68,v,r,h,v,PD)
            if d%2==0:t.s(r,h+1,v,'polished_diorite_slab')
        # 北侧为落差，余下沿阶条石只高半格。南边原地坪留后檐横路。
        if n>3:
            t.s(r,h+1,-18,'diorite_wall')
            if n in (4,9,14):t.s(r,h+2,-18,'polished_diorite_slab')
def north_apron(t):
    # 以中轴和后檐柱心放样。北沿内弧两翼短平，中央收进约二格。
    base(t,-4,4,-18,-12,74,PL)
    for u in range(-8,9):
        edge=-24 if abs(u)>=7 else -23 if abs(u)>=5 else -22
        t.f(u,68,edge,u,72,-19,S)
        t.f(u,73,edge,u,73,-19,PL)
        t.f(u,68,edge,u,73,edge,PD)
        t.s(u,74,edge,'diorite_wall')
        if abs(u) in (0,4,8):t.s(u,75,edge,'polished_diorite_slab')
        if abs(u) in (5,7):
            t.s(u,74,edge+1,'diorite_wall')
        if abs(u)==8:
            t.f(u,68,edge,u,73,-19,PD)
            t.f(u,74,edge,u,74,-19,'diorite_wall')
    for i in SIG:
        t.f(5*i,74,-19,8*i,74,-19,'diorite_wall')
        t.f(4*i,74,-18,4*i,74,-18,PD)
        t.s(4*i,75,-18,'polished_diorite_slab')
        t.s(4*i,74,-19,'diorite_wall')
        t.f(4*i,74,-12,4*i,74,-12,PD)
        t.s(4*i,75,-12,'polished_diorite_slab')
        t.f(8*i,68,-19,8*i,73,-19,PD)
def outside(b):
    t=_Frame(b,X,Z,'s')
    # 北檐柱在 Z-9，内柱在 Z-6。两阶贴廊外沿，和堂后内柱之间仍有檐廊。
    fore=_Frame(b,X,Z+2,'s')
    north_apron(fore)
    for i in SIG:
        # 东西门接石路。同一块落地石由两路共用，夹道沿墙走到内折处，再南行。
        t.f(5*i,68,-10,20*i,74,-10,AIR)
        path(b,[(X+22*i,729),(X+22*i,716),(X+25*i,714),(X+25*i,710)],1)
        t.f(19*i,68,-17,24*i,68,-10,PL)
        t.f(20*i,68,-16,23*i,68,-11,WH)
        t.f(22*i,68,-19,22*i,68,-14,PL)
        t.f(19*i,68,-14,22*i,68,-14,PL)
        north_steps(fore,i)
        # 靠堂一侧，石帮接檐廊台明，栏在石帮上，以免从后檐跌下。
        t.f(5*i,68,-10,20*i,73,-10,PD)
        t.f(5*i,74,-10,19*i,74,-10,'spruce_fence')
        t.s(20*i,74,-10,NAN)
        t.s(20*i,75,-10,'spruce_slab')
    # 前月台，宽约三间，四级下院。巡杖栏杆只在落差边。
    base(t,-11,11,10,15,74)
    for i in SIG:
        t.f(11*i,74,10,11*i,74,15,RAIL)
        t.f(5*i,74,15,11*i,74,15,RAIL)
        t.f(12*i,74,10,19*i,74,10,RAIL)
        for k in [5,8,11]:
            t.s(k*i,74,15,DARK)
            t.s(k*i,75,15,'dark_oak_slab')
        for v in (10,12):
            t.s(11*i,74,v,DARK)
    stair(t,0,16,74,2,0,3,72)

def ancillary(b):
    # 西耳房两间，东间竹室内一方架，身后另有可用门户。
    for i in SIG:
        t=_Frame(b,X+i*26,Z-1,'s')
        base(t,-7,7,-8,8,74)
        t.f(-6,74,-7,6,80,7,WALL)
        t.f(-5,74,-6,5,80,6,AIR)
        t.f(-5,73,-6,5,73,6,WOOD)
        for v in (-7,7):facade(t,(-6,0,6),v,74,81,[0,1]if v>0 else [],True)
        for v in (-5,0,5):
            post(t,i*6,v,74,81,True)
        t.f(i*6,76,-4,i*6,79,-1,BLUE)
        t.f(i*6,76,1,i*6,79,4,GLASS)
        t.f(-6*i,74,-3,-6*i,79,-1,AIR)
        for v in (-4,0):t.f(-6*i,74,v,-6*i,79,v,NAN)
        grid(t,(-6,0,6),7,74,81,True)
        _roof(t,81,13,15,1,'juan','gray','garden',(-6,0,6))
        if i==1:
            # 平面内方形围合。两小方格在东，不假定床或座的确切用途。
            for d in SIG:
                t.f(d*3,74,-3,d*3,78,-3,'bamboo_block')
                t.f(d*3,74,3,d*3,78,3,'bamboo_block')
                t.f(d*3,79,-3,d*3,79,3,'bamboo_planks')
                t.f(-3,79,d*3,3,79,d*3,'bamboo_planks')
                t.s(4,74,2*d,'bamboo_mosaic')
                t.s(4,75,2*d,'potted_bamboo')
            t.f(-2,74,-1,2,74,1,'green_carpet')
            t.f(-1,74,-2,1,74,-2,'bamboo_slab')
        else:
            # 木架与书匣留在西耳房，供检索两套藏本。小架和匣位推定。
            t.f(-5,74,-5,-5,79,5,DARK)
            t.f(-4,75,-4,-4,79,4,AIR)
            for v in (-5,5):
                t.f(-4,74,v,-4,79,v,NAN)
                t.f(-3,74,v,-2,77,v,'bookshelf')
                t.f(-3,78,v,-2,78,v,WOOD)
                t.s(-3,79,v,'lantern')
            t.f(-3,80,-6,-3,80,6,t.beam(NAN,1))
            for v in (-3,0,3):
                t.s(-3,80,v,'ochre_froglight')
                t.s(-3,79,v,'dark_oak_trapdoor[half=top]')
            t.f(-4,74,-4,-4,74,4,'dark_oak_slab[type=top]')
            t.f(1,74,-5,4,75,-5,DARK)
            t.s(2,76,-5,'lectern[facing=south]')
            t.s(4,76,-5,'spruce_slab')
            t.f(1,74,4,4,74,4,'dark_oak_slab[type=top]')
            t.s(1,75,4,'flower_pot')
            t.s(3,75,4,'lectern[facing=north]')

def zelan(b):
    # 五间各十二尺，柱高十一尺五。柱心通宽取三十八格，前后檐廊各约三格。
    t=_Frame(b,X,Z,'s')
    base(t,-20,20,-10,10,74)
    t.f(-18,73,-5,18,73,5,WOOD)
    for i in SIG:
        t.f(19*i,74,-6,19*i,81,6,WALL)
        t.f(19*i,74,-4,20*i,78,-2,AIR)
        t.f(19*i,73,-4,20*i,73,-2,WOOD)
        # 西山宝座在墙内，侧门贴北，东间穿过开关床罩到竹室。
        if i==-1:
            t.f(19*i,74,-4,20*i,78,-2,WALL)
            t.f(20*i,74,-4,20*i,78,-2,NAN)
    for v in (-6,6):facade(t,COL,v,74,82,[2],True)
    for i in SIG:
        for u in COL:
            post(t,u,9*i,74,82,True)
        for u in (-15,15):lit(t,u,80,i*8)
    grid(t,COL,9,74,82,True)
    _roof(t,82,39,19,2,'xie','gray','garden',COL)
    # 明间前天然罩，后圆光门。两侧碧纱橱呈不同开口。
    for i in SIG:
        screen(t,4*i,74,0,5)
        t.f(i*3,74,4,i*3,79,4,'stripped_dark_oak_log')
        t.s(i*2,78,4,RAIL)
        t.s(i*2,79,4,DARK)
        t.f(i,79,4,0,79,4,'dark_oak_fence')
        t.f(i*3,80,4,0,80,4,'dark_oak_log[axis=x]')
    for h,k in enumerate((1,2,2,2,1,0)):
        for a in range(-3,4):
            if abs(a)>k or not k:t.s(a,74+h,-4,DARK if abs(a)<=k+1 else 'spruce_fence')
    # 西次间和梢间相通，落地罩临近外墙宝座。
    for i in SIG:
        t.f(-11,74,3*i,-11,79,5*i,DARK)
        t.f(-11,75,4*i,-11,78,4*i,'spruce_fence')
    t.f(-11,79,-4,-11,79,4,t.beam('dark_oak_log',1))
    t.s(-11,78,2,RAIL);t.s(-11,78,-2,RAIL)
    zuo(t,-18,74,0,3)
    # 东次间前、后金柱内各一槽隔扇，东梢间两架宝座床。
    for v in (-3,3):
        t.f(5,74,v,10,78,v,'lime_stained_glass_pane')
        for a in (5,10):t.f(a,74,v,a,79,v,NAN)
        t.f(5,79,v,10,79,v,t.beam(NAN))
        t.f(5,75,v,10,75,v,'spruce_fence')
    for i in SIG:
        t.f(11,74,3*i,11,79,5*i,NAN)
        t.f(12,74,4*i,17,74,5*i,DARK)
        t.f(13,75,4*i,16,75,5*i,'light_blue_carpet')
        if i>0:
            t.f(13,74,3,16,74,3,DARK)
            t.f(13,75,3,16,75,3,'light_blue_carpet')
        for a in (12,17):t.f(a,75,4*i,a,77,4*i,RAIL)
        t.f(12,78,4*i,17,78,4*i,t.beam('dark_oak_log'))
        t.s(12,75,5*i,'dark_oak_slab')
        t.f(11,81,3*i,18,81,3*i,t.beam(NAN))
        lit(t,14,80,3*i)
    t.f(17,74,-3,20,78,-2,AIR)
    t.f(18,74,-4,18,79,-4,NAN)
    t.f(18,74,-1,18,79,-1,NAN)
    t.f(18,79,-4,18,79,-1,t.beam(NAN,1))
    tea(t,-8,4,74)
    t.s(-8,74,3,'bamboo_mosaic')
    t.s(-8,75,3,'flower_pot')
    t.s(-7,74,3,'bamboo_slab')
    t.f(-9,74,-5,-6,76,-5,'bookshelf')
    t.f(-9,77,-5,-6,77,-5,'dark_oak_slab')
    for u in (-14,8):
        t.f(u-1,74,-1,u+1,74,-1,'dark_oak_slab[type=top]')
        t.s(u,75,-1,'flower_pot')
    # 楠木本色，不施丹青。旧牌号228保留。
    _panel(b,X,80,Z+9,'澤蘭堂','south',DARK)
    outside(b)

def court(b):
    t=_Frame(b,X,Z,'s')
    base(t,-26,26,10,32,72,'grass_block')
    t.f(-20,71,16,20,71,20,'smooth_stone')
    for i in SIG:
        t.f(18*i,71,11,22*i,71,31,PL)
        for v in (12,18,24,29):
            x=24*i
            if v!=29:
                for k in (-2,2):
                    base(t,x+k, x+k, v, v,74)
            else:
                t.f(x-2,72,v,x+2,73,v,DARK)
        # 游廊由耳房旁柱下起，西侧按道光十五年改图回入，兼在北端留通室口。
        base(t,22*i,26*i,8,32,74,WOOD)
        t.f(19*i,73,8,26*i,73,10,WOOD)
        t.f(17*i,74,8,25*i,78,9,AIR)
        post(t,19*i,9,74,82,True)
        t.f(17*i,74,10,24*i,78,10,AIR)
        for k in (22,26):
            x=k*i
            t.f(x,74,11,x,74,31,'spruce_fence')
            t.f(x,79,8,x,79,32,t.beam(NAN,1))
            for v in (11,16,21,26,31):
                post(t,x,v,74,80,True)
                t.f(22*i,79,v,26*i,79,v,t.beam(NAN))
            if k==22:
                t.f(x,74,17,x,77,19,AIR)
                for j in range(2):
                    a=x-i*(j+1)
                    t.f(a,72,17,a,73-j,19,PD)
                    t.f(a,73-j,17,a,73-j,19,t.stairs('polished_diorite',3 if i>0 else 1))
        for v in (13,23):lit(t,24*i,79,v)
        _roof(_Frame(b,X+24*i,Z+20,'e'),80,25,5,1,'juan','gray','garden',(-12,-6,0,6,12))
        l,h=sorted((12*i,24*i))
        base(t,l-2,h+2,29,33,74,WOOD)
        for v in (29,33):
            t.f(l,74,v,h,74,v,'spruce_fence')
            for x in range(l,h+1,6):post(t,x,v,74,80,True)
            t.f(l,79,v,h,79,v,t.beam(NAN))
        _roof(_Frame(b,X+18*i,Z+31,'s'),80,17,5,1,'juan','gray','garden',(-8,0,8))
        t.f(23*i,74,29,25*i,78,29,AIR)
        t.f(22*i,74,30,22*i,78,32,AIR)
        # 游廊外墙与屏门。
        t.f(27*i,69,10,27*i,78,33,WALL)
        t.f(27*i,69,10,27*i,72,33,S)
        t.f(14*i,69,34,27*i,78,34,WALL)
        t.f(14*i,69,34,27*i,72,34,S)
        t.f(27*i,79,10,27*i,79,34,'deepslate_tile_slab')
        t.f(14*i,79,34,27*i,79,34,'deepslate_tile_slab')
        t.f(13*i,74,31,16*i,78,34,AIR)
        t.f(13*i,73,31,16*i,73,34,WOOD)
        t.f(13*i,79,33,16*i,79,33,t.beam('dark_oak_log'))
        # 山墙外，以青石掩去齐直的台明脚。
        for z in range(10,34):
            for x in range(28,33):
                h=round(3.7-(x-28)*.86+.98*cos((z+i*7)*.61)+.53*sin(x+z))
                if h>0:t.f(x*i,69,z,x*i,68+h,z,stone(x,h,z))
    # 爱山楼北侧山靠廊而不触前台，绕廊能到达，院心留空。
    for x in range(-17,16):
        for v in range(22,30):
            h=round(4.2-(29-v)*.52-((x+1)/13)**2+sin(x*.75)*1.8+.67*sin(3*v+x*.8))
            if h<=0 or (x<-10 and v>26) or x>12:continue
            t.f(x,72,v,x,71+h,v,stone(x,h,v))
            if (x*7+v)%9==2:t.s(x,72+h,v,'andesite_slab')
    for x,v in [(-15,14),(-12,22),(15,22),(12,12),(-14,24),(13,11)]:
        if t.b.get(*_coord(t,x,72,v)) not in (None,AIR):continue
        t.s(x,72,v,'flowering_azalea_leaves[persistent=true]')
        t.s(x,73,v,'azalea_leaves[persistent=true]')

def _coord(t,u,y,v):
    x,z=t.pt(u,v)
    return x,y,z

def upstairs(t):
    # 西梢间的室内转梯，先西折后上北。最西段两格宽。
    for k in range(3):
        a=-12-k
        t.f(a,74,2,a,74+k,3,WOOD)
        t.f(a,74+k,2,a,74+k,3,t.stairs('spruce',1))
    t.f(-15,74,2,-15,76,3,WOOD)
    # 顶面在西侧留二格平台。
    for k in range(5):
        v=1-k
        t.f(-15,76+k,v,-14,76+k,v,t.stairs('dark_oak',0,True))
        t.f(-15,77+k,v,-14,77+k,v,t.stairs('spruce',2))
        t.f(-15,78+k,v,-14,80+k,v,AIR)
    t.f(-15,82,1,-14,82,1,RAIL)
    t.f(-13,82,-3,-13,82,1,RAIL)
    t.f(-15,82,-4,-12,85,-4,AIR)
    # 图35北廊东侧单跑，从室外廊向西上行，落在上层北廊。
    for k in range(8):
        a=11-k
        if k:t.f(a,73+k,-8,a,73+k,-7,t.stairs('dark_oak',3,True))
        t.f(a,74+k,-8,a,74+k,-7,t.stairs('spruce',1))
        t.f(a,75+k,-8,a,77+k,-7,AIR)
        t.s(a,75+k,-9,RAIL)
        t.s(a,74+k,-9,DARK)
        t.s(a,73+k,-9,t.stairs('dark_oak',3,True))
        if k%3==0:t.f(a,74,-9,a,74+k,-9,NAN)
    t.f(3,82,-8,3,85,-7,AIR)
    t.f(8,82,-8,8,82,-7,RAIL)
    t.f(2,82,-8,2,85,-4,AIR)
    t.f(12,74,-8,15,78,-7,AIR)
    t.f(12,73,-8,15,73,-7,WOOD)

def aishan(b):
    t=_Frame(b,X,A,'s')
    base(t,-17,17,-9,8,74,PL)
    for f in (74,82):
        e=f+8
        up=f>74
        t.f(-16,f-1,-9,16,f-1,7,WOOD)
        for i in SIG:
            t.f(i*16,f,-5,i*16,e-1,5,WALL)
            t.f(i*16,f+2,-3,i*16,f+5,3,GLASS)
            t.f(i*16,f+4,-3,i*16,f+4,3,RAIL)
            facade(t,LOU,5*i,f,e,[2]if i==1 else ([0,2]if up else [0,4]),False,up)
            v=7 if i>0 else -9
            for u in LOU:post(t,u,v,f,e,False,up)
            if up:
                t.f(-15,f,v,15,f,v,'mangrove_fence')
                for u in LOU:t.s(u,f,v,DARK)
            for u in (-13,13):lit(t,u,e-1,4*i)
        grid(t,LOU,7,f,e)
        t.f(-16,e-1,-9,16,e-1,-9,t.beam('dark_oak_log'))
        for u in LOU:t.f(u,e-1,-9,u,e-1,-7,t.beam('dark_oak_log',1))
        t.f(4,f,-2,4,e-2,-1,LAC)
        t.f(4,f,3,4,e-2,4,LAC)
        t.f(4,e-2,-4,4,e-2,4,t.beam('dark_oak_log',1))
        for v in (-3,3):
            t.f(6,f,v,9,f,v,'dark_oak_slab[type=top]')
            t.s(8,f+1,v,'flower_pot')
        if up:
            for i in SIG:
                chair(t,0,f,i*2,0 if i<0 else 2)
                t.f(-8,f,i*3,-6,f+1,i*3,'bookshelf')
            t.f(-2,f,0,2,f,0,'dark_oak_slab[type=top]')
            t.s(1,f+1,0,'potted_azalea_bush')
        else:
            # 下层当心间北侧设靠背。后墙留实，外面贴山。
            zuo(t,0,f,-4,0)
            t.f(-16,f,-6,-16,e-2,-5,WALL)
            t.f(-16,f,-9,-13,f+4,-7,AIR)
            t.f(13,f,-9,15,f+4,-9,AIR)
            t.f(-15,f,-4,-11,f+4,-4,AIR)
    _roof(_Frame(b,X,A-1,'s'),90,33,17,2,'xie','gray','garden',LOU)
    stair(t,0,9,74,5,0,3)
    for i in SIG:
        t.f(5*i,74,8,16*i,74,8,RAIL)
        for a in (5,10,16):
            t.s(a*i,74,8,DARK);t.s(a*i,75,8,'dark_oak_slab')
        # 檐下窄出披。
        t.f(16*i,80,-5,17*i,80,5,t.stairs('dark_oak',1 if i>0 else 3,True))
    for k in (7,8):t.f(-17,81,k,17,81,k,'polished_deepslate_slab[type=top]')
    upstairs(t)
    _panel(b,X,87,A+7,'愛山樓','south','black_terracotta')

def knoll(b,x,z,rx,rz,h,tag=0,limit=68):
    for i in range(-rx,rx+1):
        for j in range(-rz,rz+1):
            v=1-(i/rx)**2-(j/rz)**2
            if v<=0:continue
            k=round((v**.8)*h+.76*sin(i*.75+tag)+.49*cos(j*1.13+i*.46))
            if k<1:continue
            a=x+i;c=z+j
            if b.get(a,limit+k,c) not in (None,AIR):continue
            b.fill(a,limit,c,a,limit+k-1,c,'dirt')
            b.set(a,limit+k,c,'grass_block' if (a*3+c)%7 else 'moss_block')
            if (a*11+c*3)%23==1:b.set(a,limit+k+1,c,'fern')

def rock(b,x,z,rx,rz,h,tag=0,base=68):
    for i in range(-rx,rx+1):
        for j in range(-rz,rz+1):
            f=1-(i/rx)**2-(j/rz)**2+.12*sin(i*1.71-tag*.9)*sin(j*1.42+.6*tag)
            if f<=0:continue
            k=round((f**.51)*h+.55*cos(i*1.13+j*.34+tag)+.73*sin(j*1.4+tag))
            a=x+i;c=z+j
            if k<1 or b.get(a,base+k,c)not in (None,AIR,'fern','grass'):continue
            for y in range(base,base+k+1):
                if y>base and b.get(a,y,c)in ('dirt',S):continue
                b.set(a,y,c,stone(a,y//2,c))
            if k>1 and (i*11+j*3+tag)%5==2:b.set(a,base+k+1,c,'andesite_slab')

def pine(b,x,z,k,tag=0):
    from grove import tree
    from blockstates import string
    y=68
    while b.get(x,y+1,z)not in (None,AIR,'fern','grass'):y+=1
    if y>79:return
    b.land(x-1,z-1,x+1,z+1)
    b.set(x,y,z,'podzol')
    for dx,dy,dz,t in zip(*tree(tag%3,k%12)):
        p=(x+int(dx),y+int(dy),z+int(dz))
        if b.get(*p)in (None,AIR,'fern','grass'):
            b.set(*p,string(int(t),compact=True))

def east_room_apron174(b):
    # 图91的三间在山石之间。只退掉旧冈压到成屋砖地和散水上的土，不动门阶和外坡。
    for x in range(4261,4266):
        for z in range(788,795):
            if b.get(x,69,z) not in (S,WH):
                continue
            for y in range(70,74):
                if b.get(x,y,z) in ('dirt',G,'moss_block','fern'):
                    b.set(x,y,z,AIR)
    # 图33跨页的山石及复原鸟瞰仅供取意。沿坡脚露石，保留土顶、蕨和错落的覆苔。
    edge=[(x,787) for x in range(4262,4267)]+[(4266,z) for z in range(788,796)]
    for x,z in edge:
        for y in range(70,74):
            if b.get(x,y,z)=='dirt':
                b.set(x,y,z,stone(x,y//2,z))

def passgate(b):
    # 泽兰堂总平面图33把石关放在自西而东的狭道上。邻近宫墙无足够证据，山脊止于两肩。
    u,z=4132,800
    for n,(x,c,rx,rz,h)in enumerate(((4083,792,16,11,6),(4097,784,17,11,8),(4116,783,19,13,10),
                                     (4126,782,12,16,10),(4147,777,17,14,7),(4162,770,11,9,5),
                                     (4081,825,13,10,4),(4102,818,15,10,7),(4118,816,11,10,7),
                                     (4131,816,10,13,10),(4148,821,11,9,7),(4161,819,10,8,6),
                                     (4275,789,15,11,7),(4263,763,10,13,5))):
        knoll(b,x,c,rx,rz,h,n)
    for n,(x,c,rx,rz,h)in enumerate(((4122,789,8,5,7),(4135,788,8,7,11),(4138,810,7,6,10),
                (4120,810,7,4,8),(4105,789,6,4,8),(4131,818,5,6,7),(4147,791,4,4,5),
                (4155,810,4,4,6),(4161,811,3,2,3),(4170,788,4,5,5),(4180,790,3,3,3),
                (4238,806,3,3,7),(4242,804,2,3,4),(4280,795,6,6,8))):
        rock(b,x,c,rx,rz,h,n+2)
    # 保持宝相寺南山门原踏道。向东绕过寺东松，再趋北入两冈之间。
    path(b,[(4024,838),(4054,838),(4062,835),(4070,826),(4070,813),(4077,807),
            (4085,806),(4094,801),(4104,799),(4116,800),(4149,800),(4157,804),(4170,804),
            (4180,800),(4190,795),(4197,795),(4203,800),(4212,801)],2)
    path(b,[(4212,801),(4226,798),(4240,798),(4252,804),(4264,809),(4281,805),
            (4296,796),(4304,784),(4310,770),(4322,770)],1)
    path(b,[(4157,804),(4157,797),(4165,794),(4170,797),(4170,804)],1,WH)
    b.land(4126,791,4138,809)
    b.fill(u-4,68,z-7,u+4,77,z+7,S)
    b.fill(u-4,78,z-7,u+4,78,z+7,PL)
    for i in SIG:
        # 券脸和牙子，垛墙按身高推拟，顶上不增关楼。
        b.fill(u+i*4,69,z-7,u+i*4,69,z+7,'polished_basalt')
        for v in (-6,-3,3,6):
            b.fill(u+i*4,70,z+v,u+i*4,76,z+v,'andesite')
        for v in range(-7,8):
            a=u+i*4
            b.set(a,77,z+v,'stone_bricks')
            b.set(u+5*i,78,z+v,'polished_andesite_slab[type=top]')
            b.set(a,79,z+v,S)
            if (v+1)%4<2:
                b.set(a,80,z+v,S);b.set(a,81,z+v,'stone_brick_slab')
        for k in range(-4,5):
            b.set(u+k,79,z+7*i,S)
            if k%4<2:b.set(u+k,80,z+7*i,S)
    for j in range(-2,3):
        top=75-(0,1,2)[abs(j)]
        b.fill(u-4,69,z+j,u+4,top-1,z+j,AIR)
        b.fill(u-4,top,z+j,u+4,top,z+j,PL)
        b.fill(u-4,68,z+j,u+4,68,z+j,WH)
        if j!=0:
            b.fill(u-4,top-1,z+j,u+4,top-1,z+j,'polished_andesite_stairs[facing='+('south'if j>0 else'north')+',half=top]')
    b.fill(u-4,75,z-1,u+4,75,z+1,PD)
    for i in SIG:
        for j in SIG:
            b.fill(u+4*i,69,z+j*3,u+4*i,73,z+j*3,PD)
            b.set(u+4*i,74,z+j*3,'chiseled_stone_bricks')
        b.set(u+4*i,75,z,'chiseled_stone_bricks')
    _panel(b,4128,76,800,'天關','west',PD)
    # 环碧亭是单独的方亭。亭东出径去爱山楼。
    pavilion(b,4157,69,800,11,sides=4,h=8,base=1)
    for i in SIG:
        a=4157+5*i
        b.fill(a-i,70,799,a,72,801,AIR)
        b.fill(a+i,69,799,a+i,69,801,'polished_andesite_stairs[facing='+('west'if i>0 else'east')+']')
        b.fill(a+2*i,68,799,a+2*i,68,801,PL)
        b.fill(a+2*i,69,799,a+2*i,71,801,AIR)
    # 其余小路分流到山腰。松石间意据晚图保留三间，题额挂法无据。
    b.land(4243,787,4266,802)
    hall(b,4255,69,794,19,11,bays=3,levels=1,roof='juan_xie',tile='gray',style='garden',base=1,h=7)
    east_room_apron174(b)
    for j,(x,z) in enumerate(((4077,797),(4096,777),(4115,786),(4119,823),(4129,781),(4141,819),
                    (4148,782),(4168,779),(4171,815),(4107,822),(4264,774),(4274,792),(4290,813),
                    (4171,740),(4183,719),(4254,730),(4258,758),(4179,804))):
        pine(b,x,z,3*j+1,0 if j%4 else 1)

def massif(b):
    # 资料3第71页图33的山腰石路和正中洞。资料152第186页约十米取十九格落差。
    for u in range(-25,26):
        for v in range(-28,27):
            x=X+u;z=C+v
            # 以六片斜向峰体围住台地，朝南裂成两肩。洞门由山腹开出。
            r=max(0,1-((u-2*sin(.31*v))/23.)**2-(v/25.)**2)
            if r<=0:continue
            k=(r**.66)*18.5+1.45*sin(v*.64+u*.25)+1.10*cos(u*.80+v*.23)+.32*sin(v*1.7-u*1.4)
            h=round(k+1.4*exp(-((u+17)**2+(v-2)**2)/20))
            h=min(h,19)
            if h<=0:continue
            for y in range(68,68+h+1):
                a=x+(1 if (y%8>4 and u>0)else 0)
                b.set(x,y,z,stone(a,y//2,z))
            if (x*3+z*7)%13==0 and h<16:b.set(x,69+h,z,'andesite_slab')
    # 青石山口的外峰与斜叠的板状挑石。
    for j,(u,v,rx,rz,h)in enumerate(((-8,17,9,8,14),(9,17,9,8,13),(-5,19,7,7,12),(5,20,7,6,12),
            (-12,13,7,7,16),(13,11,6,8,17),(-6,-16,7,8,13),(6,-15,7,9,14),
            (11,-11,6,6,18),(-17,-6,6,6,15),(-20,6,5,6,14),(21,2,4,6,15),
            (21,-13,5,6,9),(-22,-9,5,9,9),(-11,21,6,4,9),(9,24,5,4,8),
            (-19,18,4,5,5),(17,20,6,4,6),(-8,-23,6,5,5),(5,-22,6,4,7))):
        rock(b,X+u,C+v,rx,rz,h,j+4)
    # 上部四面围廊必须落在连续基岩上。
    b.fill(X-14,68,C-9,X+14,86,C+9,'tuff')
    b.fill(X-14,87,C-9,X+14,87,C+9,PL)
    b.fill(X-4,84,C+10,X+4,86,C+11,'stone')
    b.fill(X-4,87,C+10,X+4,87,C+11,PL)
    b.fill(X-4,88,C+11,X+4,88,C+11,RAIL)
    for i in SIG:
        b.fill(X+4*i,88,C+10,X+4*i,88,C+11,RAIL)
        # 两侧陡岩留露缝。石缝与岩台只在墙外作浅眼。
        for j in (-7,1,9):
            for k in range(5):
                x=X+i*(15+k)
                z=C+j+(k//2)
                for v in (-1,0,1):
                    y=77+((k+j)%4)//2
                    b.fill(x,75+abs(v),z+v,x,y,z+v,AIR)
        for u,v,r,h in ((19,-5,2,82),(18,6,2,81),(10,17,2,81),(7,-17,3,77)):
            x=X+i*u;z=C+v
            for k in range(-r,r+1):
                a=x+k
                for m in (-1,0,1):
                    y=h-int(abs(k)+abs(m)>2)
                    # 每片挑石的后段都嵌入山体。
                    b.fill(a,y-1,z+m,a,y,z+m,stone(a,y,z))
    # 南部桥在洞前，东西两桥从西浮玉、东素怀檐下对接山径。
    water=set()
    for i in SIG:
        for z in range(858,888):
            m=(z-858)/29
            a=X+i*(23+round(1.4*sin(.34*(z-876))))
            half=1+int(.13<m<.94)
            for x in range(a-half,a+half+1):
                if abs(x-X)<=20 or abs(x-X)>=26:continue
                water.add((x,z))
        for n in range(2,24):
            c=888-round(1.25*sin((n-2)*.31))
            for z in range(c-2,c+3):
                if n<21 or z>=885:water.add((X+i*n,z))
    for z in range(886,891):
        for x in range(X-2,X+3):water.add((x,z))
    for x,z in water:
        b.water(x,z,x,z)
        # 河面以下交由地形生成湿泥、砂砾床及水层。桥下只留水上净空。
        for h in range(62,66):b.blocks.pop((x,h,z),None)
        b.fill(x,66,z,x,68,z,AIR)
        # 低近沟脚保留岩壁的浅挑檐，沟心露水。
        if z>884 or abs(x-X)>20:
            b.fill(x,69,z,x,73,z,AIR)
    for i in SIG:
        t=_Frame(b,X+23*i,876,'w' if i>0 else 'e')
        for v in range(-5,6):
            # 独石短桥，端头压在沟岸。
            t.f(-2,69,v,2,69,v,PD)
            if abs(v)==3:t.f(-2,68,v,2,68,v,S)
            if abs(v)==2:t.f(-2,68,v,2,68,v,t.stairs('stone_brick',0 if v>0 else 2,True))
            for u in (-2,2):
                if abs(v)<4:t.s(u,70,v,'polished_diorite_slab')
                if abs(v)==3:t.s(u,70,v,'chiseled_stone_bricks')
        t.f(-1,70,-5,1,73,6,AIR)
    # 洞门前一跨。两端起半格，上有青石抹边。洞内板石从近端通到北口。
    b.fill(X-2,69,885,X+2,69,891,PL)
    for x in (-2,2):b.fill(X+x,70,885,X+x,70,891,'stone_brick_slab')
    for z,side in [(884,'south'),(892,'north')]:
        b.fill(X-2,69,z,X+2,69,z,'polished_andesite_stairs[facing='+side+']')
    path(b,[(X,895),(X,899)],2,'andesite')

def grotto(b):
    def way(a,c,r=2):
        ux=round(1.9*sin((c-841)*.257)) if 841<c<872 else 0
        return (X+ux,c,r)
    # 视线略偏而不断。两处窄天井在石台以外导入日光。
    for z in range(829,884):
        x,z,r=way(X,z)
        if z in range(874,880):r=3
        for i in range(-r,r+1):
            a=x+i
            b.set(a,68,z,PL if i==0 else 'andesite')
            h=round(6.4+sin(z*.73)*.6)-int(abs(i)==r)
            if z>877:h=7-(0,0,1,2)[abs(i)]
            b.fill(a,69,z,a,h+68,z,AIR)
            if z>=841 and z<=880 and abs(i)==r and z%3:
                b.set(a,h+68,z,'andesite_stairs[facing='+('east'if i>0 else'west')+',half=top]')
    # 东西支洞与谷地相接，两口略错开。
    for i in SIG:
        for d in range(0,21):
            x=X+i*d;z=864+round(sin(d*.35)*1.5)+i
            for j in range(-1,2):
                b.set(x,68,z,'andesite')
                b.fill(x,69,z+j,x,72+(j==0),z+j,AIR)
                if j:b.set(x,68,z+j,PL)
        for z in (842,874):
            a=X+i*5
            b.fill(a,70,z-1,a+i*3,74,z+1,AIR)
            b.fill(a,72,z,a-i*4,73,z,AIR)
            if i<0 and z==842 or i>0 and z==874:
                b.fill(a+i*2,73,z,a+i*3,91,z+1,AIR)
    # 资料570第130页。额上叠石，额下各退半格。书迹残缺，不添印章。
    for x in range(-5,6):
        for z in (879,880,881):
            y=76-min(2,(abs(x)+1)//2)
            b.fill(X+x,y,z,X+x,78,z,stone(X+x,77,z))
            if abs(x)in (2,3):b.set(X+x,y-1,z,'andesite_stairs[facing='+('east'if x>0 else'west')+',half=top]')
    for d in SIG:
        b.fill(X+4*d,68,880,X+5*d,77,881,'tuff')
        b.fill(X+4*d,70,882,X+6*d,75,882,'stone')
        b.fill(X+4*d,68,882,X+6*d,69,882,'andesite')
    b.fill(X-3,78,882,X+4,78,882,'andesite_slab')
    _panel(b,X,77,881,'熙春洞','south',PD)
    # 洞中暗处嵌少量暖光，避免指示灯露在洞外。
    for dist,z in ((-2,851),(2,867)):
        u=way(X,z)[0]+dist
        b.set(u,74,z,'ochre_froglight')
        b.set(u,73,z,'andesite_slab[type=top]')

def flats(b,y,u,v,r=1):
    x=X+u
    b.fill(x-r,68,v-r,x+r,y-2,v+r,'tuff')
    b.fill(x-r,y-1,v-r,x+r,y-1,v+r,PL)
    b.fill(x-r,y,v-r,x+r,y+3,v+r,AIR)

def run(b,u,v,feet,n,dir,width=1):
    for k in range(n):
        x=X+u;z=v+k*dir
        y=feet+k
        if y>68:b.fill(x-width,68,z,x+width,y-1,z,'tuff')
        b.fill(x-width,y,z,x+width,y,z,'andesite_stairs[facing='+('north' if dir<0 else 'south')+']')
        b.fill(x-width,y+1,z,x+width,y+6,z,AIR)

def ridge(b):
    for i in SIG:
        # 过侧桥，向北沿山腰两折登轩。南侧共十八格。
        b.fill(X+17*i,68,875,X+20*i,69,878,'tuff')
        b.fill(X+17*i,69,875,X+20*i,69,878,PL)
        b.fill(X+17*i,70,875,X+20*i,78,878,AIR)
        run(b,18*i,874,70,6,-1)
        b.fill(X+15*i,68,868,X+19*i,75,868,PL)
        b.fill(X+15*i,76,868,X+19*i,81,868,AIR)
        run(b,16*i,867,76,6,-1)
        b.fill(X+15*i,68,861,X+18*i,81,861,'tuff')
        b.fill(X+15*i,82,861,X+18*i,87,861,AIR)
        run(b,17*i,860,82,6,-1)
        b.fill(X+13*i,68,853,X+18*i,87,854,'tuff')
        b.fill(X+13*i,87,853,X+18*i,87,854,WH)
        b.fill(X+14*i,88,853,X+18*i,92,854,AIR)
        # 背面由山脚分头登北廊。两线绕开中部熙春洞。
        path(b,[(X+17*i,825),(X+17*i,828)],1,'andesite')
        run(b,17*i,829,69,6,1)
        b.fill(X+14*i,68,835,X+18*i,74,835,'tuff')
        b.fill(X+14*i,75,835,X+18*i,80,835,AIR)
        run(b,15*i,836,75,7,1)
        b.fill(X+10*i,68,843,X+16*i,81,843,'andesite')
        b.fill(X+10*i,82,843,X+16*i,88,843,AIR)
        run(b,11*i,844,82,6,1)
        b.fill(X+9*i,87,850,X+13*i,87,851,WH)
        b.fill(X+10*i,88,850,X+12*i,92,851,AIR)
        # 山侧支洞绕出水石之间。
        for z in range(864,876):
            x=X+i*20
            if z<874:
                b.fill(x,68,z,x,68,z,'gravel')
                b.fill(x,69,z,x,74,z,AIR)
        # 支洞出山落在石桥山侧的北角。上步处不再砌望柱。
        b.set(X+20*i,69,874,'stone_brick_stairs[facing=south]')
        b.fill(X+20*i,70,874,X+20*i,74,874,AIR)
def banksouth(z):
    # 以《长春园全图准底》北轴外轮廓折算。半岛横宽的取点是左右岸距中轴的格数。
    samples=((819,65,68),(840,73,75),(850,78,78),(862,75,73),(877,70,67),
             (894,62,60),(906,54,50),(923,41,39),(938,34,32),(949,23,21),
             (954,15,15),(957,6,7),(958,2,3))
    for (c,a,b),(d,e,f) in zip(samples,samples[1:]):
        if c<=z<=d:
            w=(z-c)/(d-c)
            t=min(1,(958-z)/10)
            return X-round(a+w*(e-a)+t*(1.5*sin(z*.32)+sin(z*.83))), X+round(b+w*(f-b)+t*(sin(z*.49)+1.5*cos(z*.28)))
    raise ValueError(z)

def southland(b):
    # 以堂正心为零，南崖最低一叠下抵180格处。岸边约在216格，保留坡脚至水线的余地。
    for z in range(819,959):
        a,c=banksouth(z)
        b.land(a,z,c,z)
        if z>=838:b.fill(a,68,z,c,68,z,G)
    # 正路空敞。石峰错开，不遮爱山楼楼下望向南山的视线。
    b.land(4176,799,4248,829)
    b.fill(4178,68,803,4246,68,828,G)
    path(b,[(X,801),(X,832)],2)  # 最北只铺至799，保留798行原台阶的半级。
    for i in SIG:
        # 爱山楼台阶前分开的两条登山路，分别切入石脊北面。
        path(b,[(X,803),(X+5*i,803),(X+10*i,805),(X+14*i,809),
                (X+17*i,816),(X+17*i,828)],1,'andesite')
        for j,(a,c,rx,rz,h) in enumerate(((8,814,4,3,3),(10,821,4,5,4),
                            (23,814,4,5,3),(29,811,4,2,3),(24,823,7,3,4),
                            (36,820,6,3,4),(43,832,8,3,5))):
            rock(b,X+i*a,c+(0 if i>0 else 2),rx,rz,h,3*j+i)
    # 隔南沟再出石梁。三组岩石与左右碎石坡之间围出一条曲径，南行可以回望上、下两层。
    for j,(a,c,rx,rz,h) in enumerate(((-52,865,10,12,6),(-56,881,7,8,5),(55,867,7,14,7),
                   (53,884,6,9,5),(-45,895,10,7,6),(-38,904,9,9,6),(-29,913,11,8,5),
                   (43,896,10,9,7),(34,904,10,8,6),(26,912,11,7,5),
                   (-16,913,11,7,5),(1,913,13,9,5),(15,914,9,6,4),
                   (-26,926,8,6,3),(24,927,8,5,3),(-11,942,10,7,3),(7,945,11,6,3))):
        knoll(b,X+a,c,rx,rz,h,3*j)
    for j,(a,c,rx,rz,h) in enumerate(((-48,893,7,9,5),(-39,899,8,5,7),(-23,904,9,5,6),
                  (48,891,5,8,7),(40,901,6,7,6),(25,902,9,4,5),
                  (-16,911,7,5,6),(-3,912,5,6,8),(6,913,9,6,7),(2,918,7,5,5),
                  (14,918,5,3,3),(23,911,8,4,5),(24,930,6,4,4),
                  (-20,927,8,5,5),(-6,942,8,4,4),(4,943,6,3,3),(12,946,5,3,3))):
        rock(b,X+a,c,rx,rz,h,5*j)
    # 末级岩脚的剖面，以内收两格的腰线和几处探出的板石压住坡面。
    for u in range(-5,9):
        z=922-abs(u)//3
        h=3+(1 if u%4<2 else 0)
        for r in range(4):
            a=X+u
            for y in range(68,69+h+r):
                if r==0 and y==70 and -3<u<4:continue
                b.set(a,y,z-r,stone(a,y//2,z-r))
        if abs(u)<3:b.set(a,68,z,'mossy_cobblestone')
    # 沿坡脚偏西折入山峡。保持两条微弯的南北视廊，可在石缝中窥见远处水面。
    way=[(X,899),(X-3,902),(X-9,905),(X-10,910),(X-10,918),
         (X-8,922),(X-3,925),(X+5,925),(X+10,928),(X+14,932),(X+17,938),
         (X+17,942),(X+11,949),(X+6,951),(X,951)]
    def contour(pts):
        path(b,pts,1,'andesite')
        for (u,v),(a,c) in zip(pts,pts[1:]):
            n=max(1,abs(u-a),abs(v-c))
            for k in range(n+1):
                x=round(u+k*(a-u)/n);z=round(v+k*(c-v)/n)
                b.fill(x-1,69,z-1,x+1,78,z+1,AIR)
    contour(way)
    # 散石小路保留通往两侧的分岔，避免把南崖石排切成一条笔直的堑道。
    contour([(X-8,922),(X-13,921),(X-17,919),(X-22,919),(X-26,921),
            (X-31,921),(X-36,917),(X-40,912),(X-45,907),(X-50,903)])
    for j,(u,v) in enumerate(((-42,817),(34,822),(58,835),(-48,846),
                 (65,857),(-63,868),(53,878),(-54,887),(46,896),(-33,904),
                 (18,914),(-22,915),(-5,915),(7,916),(-23,929),(27,927),
                 (-12,939),(1,943),(7,941))):
        pine(b,X+u,v,7*j+3,1 if j%5==3 else 0)


def cuijiao(b):
    t=_Frame(b,X,C,'s')
    cols=(-10,-4,4,10)
    t.f(-10,87,-5,10,87,5,WOOD)
    for i in SIG:
        t.f(i*10,88,-5,i*10,95,5,WALL)
        facade(t,cols,i*5,88,96,[1])
        for u in cols:post(t,u,8*i,88,96)
        for v in (-8,-5,0,5,8):
            post(t,13*i,v,88,96)
            t.f(i*10,95,v,i*13,95,v,t.beam('dark_oak_log'))
        # 四围廊。两侧山道从北半段入廊。
        t.f(13*i,88,-3,13*i,88,7,RAIL)
        t.f(13*i,95,-8,13*i,95,8,t.beam(RED,1))
        t.f(i*5,88,8,i*13,88,8,RAIL)
        t.f(i*13,88,-6,i*13,91,-4,AIR)
        t.f(i*11,87,-6,i*14,87,-4,WH)
        t.f(i*10,88,-8,i*12,91,-8,AIR)
        post(t,10*i,-8,88,96)
        t.f(10*i,95,6,13*i,95,6,t.beam(RED))
        lit(t,11*i,94,6)
        # 东壁预留挂画，西壁置靠屏。供案和座次依游戏尺度布置。
        t.f(6*i,88,-3,8*i,88,-3,'dark_oak_slab[type=top]')
        t.s(7*i,89,-3,'potted_blue_orchid' if i>0 else 'potted_bamboo')
        chair(t,6*i,88,1,2)
    grid(t,(-13,*cols,13),8,88,96)
    _roof(t,96,27,17,2,'xie','gray','garden',(-13,*cols,13))
    for v in (-3,3):
        t.f(-9,88,v,-9,92,v,RAIL)
        t.f(10,89,v,10,93,v,'dark_oak_log')
    t.f(-9,93,-3,-9,93,3,t.beam('dark_oak_log',1))
    t.f(-10,89,-2,-10,93,2,'birch_planks')
    t.f(-10,90,-1,-10,92,1,'bamboo_mosaic')
    # 资料152页186记东壁有徐扬《老少年》。横向尺寸参照中贸圣佳二〇二三年秋拍第682号。
    t.f(10,89,-2,10,93,2,'birch_planks')
    t.f(10,88,-3,10,88,3,t.beam('dark_oak_log',1))
    t.f(10,94,-3,10,94,3,t.beam('dark_oak_log',1))
    t.f(10,89,-2,10,93,-2,'stripped_birch_log')
    t.f(10,89,2,10,93,2,'stripped_birch_log')
    t.f(10,89,-1,10,93,1,'birch_planks')
    t.f(10,90,-1,10,91,1,'smooth_sandstone')
    t.f(9,90,-1,9,91,1,AIR)
    _panel(b,X,94,C+8,'翠交軒','south','polished_blackstone')
    _panel(b,X,93,C-5,'履信思順','south','blue_terracotta')

def flanks(b):
    # 西浮玉和东素怀，各明间十尺，两次间九尺，折为三间各六格。
    for i in SIG:
        x=X+i*32
        f='e'if i<0 else'w'
        t=_Frame(b,x,876,f)
        col=(-9,-3,3,9)
        base(t,-10,10,-6,6,70)
        t.f(-9,69,-4,9,69,3,WOOD)
        for s in SIG:
            t.f(9*s,70,-5,9*s,77,5,WALL)
            t.f(9*s,72,-3,9*s,75,1,GLASS)
            t.f(9*s,74,-3,9*s,74,1,RAIL)
            t.f(5*s,70,-3,8*s,70,-2,DARK)
            t.f(5*s,71,-3,8*s,71,-2,'cyan_carpet')
            t.f(7*s,70,0,7*s,72,0,'bookshelf')
            t.s(7*s,73,0,'potted_fern')
        facade(t,col,-5,70,78,[])
        facade(t,col,2,70,78,[1])
        for u in col:post(t,u,5,70,78)
        grid(t,col,5,70,78)
        _roof(t,78,19,11,2,'juan_xie','gray','garden',col)
        t.f(-2,70,-3,2,70,-2,'dark_oak_slab[type=top]')
        t.s(-1,71,-3,'flower_pot')
        t.s(2,71,-3,'potted_bamboo')
        for k in SIG:
            t.f(3*k,70,6,9*k,70,6,RAIL)
            t.f(6*k,69,7,8*k,69,7,t.stairs('stone_brick',2))
        t.f(-1,69,6,1,69,7,PD)
        _panel(b,*_coord(t,0,76,5),'浮玉'if i<0 else'素懷','east'if i<0 else 'west','blue_terracotta')

def south(g):
    b=g.b
    southland(b)
    b.land(4177,827,4247,855)
    b.land(4164,862,4228,886)
    b.land(4228,862,4260,886)
    b.land(4203,880,4221,900)
    b.fill(4178,68,828,4246,68,885,G)
    path(b,[(X,825),(X,849),(X,876)],2)
    for x,z,rx,rz,h in ((4183,838,8,8,5),(4178,852,8,8,7),(4249,850,7,11,6),
                        (4196,882,4,4,4),(4228,881,4,4,5),(4185,828,3,4,3)):
        rock(b,x,z,rx,rz,h)
    massif(b)
    ridge(b)
    grotto(b)
    cuijiao(b)
    flanks(b)
    for j,(x,z) in enumerate(((4167,848),(4172,859),(4180,842),(4174,830),(4256,836),(4268,853),
            (4254,859),(4259,884),(4200,893),(4223,896),(4181,832),(4245,841),(4246,860))):
        pine(b,x,z,7*j,0 if j%2 else 1)
    b.fill(X-3,70,883,X+3,83,885,AIR)
    b.fill(X-4,78,883,X+4,91,885,AIR)
    b.fill(X-3,71,886,X+3,89,894,AIR)
    # 南沟桥东、西的挑石收在券口两翼。
    for i in SIG:
        for dx in range(2,5):
            top=77-dx
            b.fill(X+i*dx,top,882,X+i*dx,76,882,'andesite')
        for a in range(5,8):
            b.fill(X+a*i,69,882,X+a*i,77-(a-5)*2,883,stone(X+a*i,70,882))
    b.fill(X-2,76,882,X+2,76,882,AIR)
    # 收合山壁。石根向沟内踏出，腰部留多层嵌石与蔓草。
    for i in SIG:
        for v in range(-9,10):
            for a in (13,14):
                for y in range(77,87):
                    x=X+i*a;z=C+v
                    if b.get(x,y,z)=='tuff':b.set(x,y,z,stone(x,y//3,z//2))
        for v in range(-8,10):
            if -7<=v<=-4:continue
            x=X+i*15;z=C+v
            y=84+round(1.8*sin(v*.61+i))
            if v>=2:y=min(y,78+v%3)
            b.fill(x,y-1,z,x,y,z,stone(x,y,z))
            if (v-i)%5==0:b.set(x,y+1,z,'moss_carpet')
        for v in (11,12):
            for a in range(6,14):
                x=X+i*a;z=C+v
                k=round(85+sin(v+a*.64))
                b.fill(x,k-1,C+9,x,k,z,stone(x,k,z))
        for u,v in [(7,15),(12,11),(15,-1),(19,10),(10,-18),(16,-8),(7,19)]:
            x=X+i*u;z=C+v
            y=next((a for a in range(87,71,-1) if b.get(x,a,z)in ROCK),None)
            if y and b.get(x,y+1,z)in (None,AIR):
                b.set(x,y,z,'moss_block')
                b.set(x,y+1,z,'azalea'if u%2 else 'flowering_azalea')
    g.visit('翠交轩',1117,505,87)

def apply(g):
    b=g.b
    b.land(4176,724,4248,800)
    b.fill(4176,68,724,4248,68,800,G)
    path(b,[(X,793),(X,801)],2)
    passgate(b)
    ancillary(b)
    zelan(b)
    court(b)
    aishan(b)
    south(g)
    g.visit('泽兰堂',1117,477,73)
