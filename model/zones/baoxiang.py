"""宝相寺。以样069-1定位，历史说明与推拟边界见 notes/baoxiang27.md。
局部东向坐标以中路 X=4018 为零，南向仍用总装 Z，Y 为 Java 方块高程。
"""
from timber import _Frame, _brackets, _roof
from voxel import B

AX = 4018
D = (-1, 1)
RED = 'stripped_mangrove_log'
JADE = 'dark_prismarine'
MAL = 'warped_planks'
INK = 'dark_oak_planks'
LAC = 'mangrove_planks'
SOLE = 'polished_diorite'
BASE = 'polished_andesite'
ASH = 'smooth_stone'
PAPER = 'white_terracotta'
SHADOW = 'stone_bricks'
XBEAM = 'stripped_mangrove_log[axis=x]'
ZBEAM = 'stripped_mangrove_log[axis=z]'
LACX = 'dark_oak_log[axis=x]'
LACZ = 'dark_oak_log[axis=z]'
GOLD = 'gold_block'
LIGHT = 'shroomlight'
TILE = 'deepslate_tiles'

class Frame:
    def __init__(self,b):
        self.b=b

    def set(self,u,y,z,t):
        self.b.set(AX+u,y,z,t)

    def box(self,u,y,z,U,Y,Z,t):
        self.b.fill(AX+u,y,z,AX+U,Y,Z,t)

    def panel(self,u,y,z,txt,mat='blue_terracotta',r=2,face='south'):
        dx,dz={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}[face]
        self.box(u-r*dz,y,z-r*dx,u+r*dz,y,z+r*dx,mat)
        self.box(u+dx-r*dz,y,z+dz-r*dx,u+dx+r*dz,y,z+dz+r*dx,'air')
        self.b.plaque(AX+u+dx,y,z+dz,txt,facing=face)

    def post(self,u,f,z,e,up=False):
        self.set(u,f,z,INK if up else SOLE)
        self.box(u,f+1,z,u,e-3,z,RED)
        self.set(u,e-2,z,JADE)
        self.set(u,e-1,z,RED)

    def roof(self,u,z,w,d,h,cols,o=2,kind='xie',faces=D,cut=False):
        frame=_Frame(self.b,AX+u,z,'s')
        half=d//2
        for i in faces:
            _brackets(frame,cols,i*half,i,h-8,h,'temple',o)
        if not cut:
            for k in cols:
                self.box(u+k,h-1,z-half,u+k,h-1,z+half,ZBEAM)
            for i in D:
                self.box(u-w//2,h-1,z+i*half,u+w//2,h-1,z+i*half,XBEAM)
        _roof(frame,h,w,d,o,kind,'gray','temple',cols)

    def light(self,u,top,z,reach=1):
        self.box(u,top-reach,z,u,top-1,z,'chain')
        self.set(u,top-reach-1,z,'lantern[hanging=true]')

    def paired_glass(self,u,z,f,h,w,green=False):
        # 对扇槛窗。用浅玻璃取透光，横框和窗棂只表现主分格。
        wood=JADE if green else LAC
        self.box(u-w,f,z,u+w,f,z,wood)
        self.box(u-w,f+1,z,u+w,f+h-1,z,'white_stained_glass_pane')
        self.box(u,f,z,u,f+h,z,wood)
        self.box(u-w,f+h,z,u+w,f+h,z,wood)
        if h>=5:
            self.box(u-w,f+3,z,u+w,f+3,z,'warped_fence' if green else 'mangrove_fence')

    def edge(self,s,z,y,n,a=3,r=1,up='north',mat='stone_brick'):
        # 明间和边阶的踏步均向高处；逐级填实。
        for j in range(n):
            c=z+(1 if up=='north' else -1)*j
            if j<n-1:
                self.box(s-a,y-n+1,c,s+a,y-j-1,c,SHADOW)
            self.box(s-a,y-j,c,s+a,y-j,c,mat+'_stairs[facing='+up+']')
            for d in D:
                self.box(s+(a+1)*d,y-n+1,c,s+(a+r)*d,y-j,c,SOLE)

def _sidewall(t,u,z,Z,f,e):
    t.box(u,f,z,u,f,Z,SHADOW)
    t.box(u,f+1,z,u,e-2,Z,PAPER)
    t.box(u,e-1,z,u,e-1,Z,ZBEAM)

def _moon(t,u,z,f):
    # 下檐洞窗，各留通口。削去四角，仅取孔洞，不主张原样为圆。
    t.box(u-3,f,z,u+3,f+5,z,PAPER)
    t.box(u-3,f,z,u+3,f,z,SHADOW)
    for k,w in enumerate((1,2,2,1)):
        t.box(u-w-1,f+1+k,z,u+w+1,f+1+k,z,'polished_deepslate')
        t.box(u-w,f+1+k,z,u+w,f+1+k,z,'air')

def _loft(t):
    # 五间，单檐；中间保留通穿。以小木梯登楼，上层和下层均能东西横行。
    P=(-19,-12,-4,4,12,19)
    t.box(-21,72,795,21,98,811,'air')
    t.box(-20,69,796,20,70,810,SHADOW)
    t.box(-20,71,796,20,71,810,ASH)
    t.box(-19,71,797,19,71,809,BASE)
    t.box(-19,78,797,19,78,809,'spruce_planks')
    t.box(-18,85,798,18,85,808,'spruce_planks')
    for u in P:
        t.box(u,78,797,u,78,809,LACZ)
        t.box(u,85,797,u,85,809,ZBEAM)
    for i in D:
        _sidewall(t,i*19,797,809,72,79)
        _sidewall(t,i*19,797,809,79,86)
        t.box(i*19,78,797,i*19,78,809,INK)
        z=803+i*6
        for u in (-15,-8,8,15):
            _moon(t,u,z,72)
            t.paired_glass(u,z,79,5,3,True)
        t.paired_glass(0,z,79,5,3,True)
        for u in P:
            t.post(u,72,z,79)
            t.post(u,79,z,86,True)
        t.box(-19,77,z,19,77,z,JADE)
        t.box(-19,78,z,19,78,z,XBEAM)
        t.box(-19,84,z,19,84,z,JADE)
        t.box(-19,85,z,19,85,z,XBEAM)
        t.box(-19,78,z+i,19,78,z+i,'dark_oak_slab[type=top]')
        t.box(-2,78,z+i,2,78,z+i,'air')
        for u in (-4,4):
            t.box(u,72,z,u,77,z,RED)
            t.set(u,72,z,SOLE)
            t.set(u,76,z+i,'chiseled_sandstone')
            t.set(u,75,z+i,'lantern[hanging=true]')
        for u in (-3,3):
            t.box(u,72,z,u,75,z,LAC)
            t.set(u,74,z,'chiseled_red_sandstone')
        for a in (2,5):
            t.box(a*i,72,798,a*i,73,808,'air')
        # 后门与院心之间只有三格进深落三阶。
        if i==1:
            t.edge(0,811,71,3,3)
        else:
            t.edge(0,795,71,3,3,up='south')
        for u in (-12,-4,4,12):
            t.set(u,83,z+i,'dark_oak_stairs[half=top,facing='+('north' if i>0 else 'south')+']')
        for u in (i*4,i*12):
            for c in (800,806):
                t.post(u,72,c,79)
                t.post(u,79,c,86,True)
                for y in (77,84):
                    t.set(u,y,c,JADE)
                    t.set(u,y-1,c+1,'dark_oak_stairs[half=top,facing=north]')
                    t.set(u,y-1,c-1,'dark_oak_stairs[half=top,facing=south]')
        # 巴掌大的梯口占两端梢间内侧，向北上；两头各留两格转身。
        a=i*16
        for j in range(7):
            c=806-j
            t.box(a-1,72+j,c,a+1,78,c,'air')
            if j:
                t.box(a-1,71+j,c,a+1,71+j,c,'spruce_stairs[half=top,facing=south]')
            t.box(a-1,72+j,c,a+1,72+j,c,'spruce_stairs[facing=north]')
            t.box(a-1,72+j+1,c,a+1,72+j+3,c,'air')
        # 防坠栏避开上下梯通路，上端可走向内檐。
        t.box(i*14,79,800,i*14,79,807,'dark_oak_fence')
        t.box(i*18,79,800,i*18,79,807,'dark_oak_fence')
        t.box(a-1,79,807,a+1,79,807,'dark_oak_fence')
        t.box(a-1,78,807,a+1,78,807,LACX)
        t.box(i*13,72,798,i*13,76,808,LAC)
        t.box(i*13,72,806,i*13,75,808,'air')
        t.box(i*13,79,800,i*13,83,808,LAC)
        t.box(i*13,80,802,i*13,82,806,'white_stained_glass_pane')
        # 精舍里设两进小屏、格架、矮案和坐垫。位置均为游戏推拟。
        for u in (i*6,i*10):
            t.box(u,79,798,u,81,798,'bookshelf')
            t.set(u,82,798,'dark_oak_slab')
        t.box(i*10,79,801,i*6,79,801,'dark_oak_slab[type=top]')
        t.set(i*6,80,801,'flower_pot')
        t.set(i*10,80,801,'lantern')
        t.set(i*8,79,803,'spruce_stairs[facing=south]')
        t.box(i*5,79,805,i*11,79,805,'cyan_carpet')
        for u in (i*7,i*8,i*9):
            t.set(u,72,799,'spruce_slab')
        t.light(i*8,78,804)
        t.light(i*8,85,804)
        t.light(i*3,85,803)
    t.box(-2,71,796,2,71,810,ASH)
    t.box(-2,72,796,2,76,810,'air')
    t.box(-2,79,800,2,79,805,'red_carpet')
    t.roof(0,803,39,13,86,P,2)
    t.panel(0,79,809,'澄光閣')
    _altar_up(t)

def _altar_up(t):
    # 图137所述阁内之供。楼层失考，置精舍内背南朝北。
    t.box(-2,79,806,2,79,807,'chiseled_sandstone')
    t.box(-2,80,807,2,82,807,LAC)
    t.box(-1,80,806,1,80,806,'red_nether_brick_slab')
    t.set(0,80,806,RED)
    t.set(0,81,806,GOLD)
    t.set(0,82,806,'yellow_terracotta')
    t.set(0,83,806,'polished_blackstone_slab')
    t.box(-1,83,807,1,83,807,'gilded_blackstone')
    t.box(-2,84,805,2,84,807,'dark_oak_slab[type=top]')
    for i in D:
        t.set(i,81,806,'sandstone_stairs[facing='+('east' if i>0 else 'west')+']')
        t.set(i*2,80,806,'lantern')
    t.box(-1,79,804,1,79,804,'dark_oak_slab[type=top]')
    t.set(0,80,804,'flower_pot')

def _tower(t,x,z):
    # 楠木扫金塔，数目依资料 152、570。以乌木色与轻楠色的腰檐衬金。
    # 木作小塔每座独立台座，檐角只向殿心及山墙展开，留一格看塔缝。
    t.box(x-1,74,z,x+1,74,z,LACX)
    t.set(x,75,z,'chiseled_sandstone')
    t.set(x,76,z,'stripped_oak_log')
    for k in D:
        t.set(x+k,75,z,'spruce_stairs[facing='+('east' if k<0 else 'west')+']')
        t.set(x,74,z+k,'spruce_slab')
        t.set(x,75,z+k,'cut_sandstone_slab')
    for j,h in enumerate((77,79,81)):
        t.set(x,h,z,GOLD if j==1 else 'yellow_terracotta')
        for k in D:
            t.set(x+k,h,z,'dark_oak_slab[type=top]' if j==0 else 'spruce_slab')
            t.set(x,h,z+k,'oak_slab[type=top]' if j==0 else 'oak_slab')
        if j<2:t.set(x,h+1,z,'oak_fence')
    t.set(x,82,z,'lightning_rod')
    t.set(x,83,z,'cut_sandstone_slab')

def _niche(t,u,y,z):
    # 上下两排小龛。原件的姿势、题名、顺序与尊数不明。
    t.box(u-1,y,z,u+1,y,z,LACX)
    t.box(u-1,y+3,z,u+1,y+3,z,JADE)
    t.set(u,y+1,z,'chiseled_sandstone')
    t.set(u,y+2,z,GOLD)
    for k in D:
        t.set(u+k,y+1,z,'cut_sandstone_slab')
        t.set(u+k,y+2,z,'dark_oak_stairs[half=top,facing='+('east' if k>0 else 'west')+']')

def _animal(t,x,z,kind):
    # 坐骑统一向南，造型以相对大小、鬃毛、象鼻和耳角区分。
    if kind=='象':
        hide,leg,trim,fur='polished_diorite','diorite_wall','smooth_quartz','smooth_stone'
    elif kind=='狮':
        hide,leg,trim,fur='oxidized_copper','prismarine_wall','cut_sandstone','dark_prismarine'
    else:
        hide,leg,trim,fur='cut_red_sandstone','red_sandstone_wall','chiseled_sandstone','mangrove_planks'
    t.box(x-2,74,z-2,x+2,74,z+3,'smooth_stone')
    t.box(x-2,75,z-2,x+2,75,z+3,'red_nether_brick_slab')
    for k in D:
        for j in D:
            t.set(x+k,75,z+j,hide)
            t.set(x+k,76,z+j,leg)
    t.box(x-1,77,z-1,x+1,77,z+1,hide)
    t.box(x-1,78,z-1,x+1,78,z+1,'red_nether_bricks')
    t.set(x,77,z-2,fur)
    t.set(x,76,z-2,leg)
    t.set(x,77,z+2,hide)
    t.set(x,78,z+2,hide)
    t.set(x,79,z+2,trim)
    for k in D:
        t.set(x+k,77,z+2,fur)
        t.set(x+k,78,z+2,fur)
        t.set(x+k,78,z+1,GOLD)
        t.set(x+k,79,z,'cut_sandstone_slab')
    if kind=='象':
        for k in D:
            t.set(x+k,79,z+2,'diorite_slab')
            t.set(x+k,77,z+3,'end_rod[facing=south]')
        t.box(x,76,z+3,x,78,z+3,'diorite_wall')
        t.set(x,76,z+4,'polished_diorite_slab')
    elif kind=='狮':
        for k in D:
            t.set(x+k,79,z+2,fur)
            t.set(x+k,78,z+3,'polished_blackstone_button[face=wall,facing=south]')
            t.set(x+k,79,z+1,'warped_slab')
        t.set(x,78,z+3,'cut_sandstone_slab')
        t.set(x,77,z+3,'warped_slab[type=top]')
    else:
        t.set(x,78,z+3,'red_sandstone_stairs[facing=north]')
        t.set(x,77,z+3,'red_sandstone_slab[type=top]')
        for k in D:
            t.set(x+k,79,z+2,'red_sandstone_wall')
            t.set(x+k,78,z+3,'polished_blackstone_button[face=wall,facing=south]')

def _figure(t,x,z,kind):
    _animal(t,x,z,kind)
    # 藏于骑后侧的圆光用淡金环带，未套用别处佛像影像。
    for j,r in enumerate((1,2,2,2,1)):
        t.box(x-r,80+j,z-2,x+r,80+j,z-2,'yellow_terracotta')
        if r==2:t.box(x-1,80+j,z-2,x+1,80+j,z-2,'ochre_froglight')
    t.box(x-1,79,z-1,x+1,79,z+1,'cut_sandstone')
    t.box(x-1,80,z-1,x+1,80,z,'yellow_terracotta')
    t.set(x,80,z+1,GOLD)
    t.set(x,81,z,'chiseled_sandstone')
    t.set(x,81,z-1,GOLD)
    t.set(x,82,z,'smooth_sandstone')
    t.set(x,82,z-1,'yellow_terracotta')
    t.set(x,83,z,GOLD)
    t.set(x,84,z,'cut_sandstone_slab')
    for k in D:
        t.set(x+k,79,z+1,GOLD)
        t.set(x+k,80,z+1,'cut_sandstone_slab')
        t.set(x+k,81,z,'sandstone_stairs[facing='+('west' if k>0 else 'east')+']')
        t.set(x+k,81,z-1,'cut_sandstone_slab')
        t.set(x+k,82,z-1,'cut_sandstone_slab')
        t.set(x+2*k,75,z+3,LAC)
        t.set(x+2*k,76,z+3,'lantern')
    t.box(x-2,85,z-2,x+2,85,z+2,'dark_oak_slab[type=top]')
    t.box(x-1,85,z-1,x+1,85,z+1,JADE)
    t.set(x,85,z,LIGHT)
    t.set(x,86,z,INK)
    for i in D:
        for j in D:
            t.set(x+i*2,85,z+j*2,'chiseled_sandstone')
            t.set(x+i*2,84,z+j*2,'mangrove_fence')
def _main(t):
    # 主殿五间，抱厦三间。半通透廊不做无出处的二层。扫除旧殿的回廊与上屋。
    P=(-21,-13,-4,4,13,21)
    t.box(-24,69,747,24,100,769,'air')
    t.box(-16,69,770,16,92,776,'air')
    t.box(-22,69,749,22,72,767,SHADOW)
    t.box(-22,73,749,22,73,767,SOLE)
    t.box(-21,73,750,21,73,766,'spruce_planks')
    for i in D:
        t.box(-22,72,758+9*i,22,72,758+9*i,ASH)
        _sidewall(t,i*21,750,766,74,87)
        t.box(i*21,74,750,i*21,75,766,SHADOW)
        for c in (750,758,766):
            t.post(i*21,74,c,87)
        t.box(i*21,83,751,i*21,84,765,JADE)
        for c in (754,762):
            t.box(i*21,78,c-2,i*21,81,c+2,'white_stained_glass_pane')
            t.box(i*21,78,c,i*21,81,c,LAC)
        t.box(i*14,74,766,i*20,75,766,SHADOW)
        t.paired_glass(i*17,766,76,6,3,False)
        t.box(i*14,83,766,i*20,84,766,JADE)
        for off in (4,13):
            t.post(i*off,74,766,87)
        for c in (753,758,763):
            t.post(i*13,74,c,87)
            for j in D:
                t.set(i*13+j,85,c,'dark_oak_stairs[half=top,facing='+('east' if j<0 else 'west')+']')
        t.box(i*13,85,750,i*13,85,766,LACZ)
        # 东西各置五塔，成对对望；同一侧留一条窄道从正面绕入。
        for a,c in ((18,753),(15,755),(18,758),(15,761),(18,763)):
            _tower(t,i*a,c)
        t.box(i*5,74,766,i*12,75,766,SHADOW)
        t.paired_glass(i*8,766,76,6,3)
        t.box(i*12,76,766,i*12,82,766,LAC)
        t.box(i*5,83,766,i*12,85,766,LAC)
        for a in (6,10,15,19):
            t.light(i*a,85,759 if a in (6,10) else 756,2)
    t.box(-20,74,750,20,84,750,LAC)
    for u in P:
        t.post(u,74,750,87)
        t.box(u,86,750,u,86,766,ZBEAM)
    for u in (-19,-15,-12,-9,-6,-3,0,3,6,9,12,15,19):
        for y in (75,79):_niche(t,u,y,751)
    for c in (750,766):
        t.box(-21,85,c,21,85,c,JADE)
        t.box(-21,86,c,21,86,c,XBEAM)
    t.box(-20,85,751,20,85,765,'spruce_planks')
    for c in (752,758,764):
        t.box(-20,85,c,20,85,c,LACX)
        for u in P[1:-1]:
            t.set(u,84,c,'chiseled_sandstone')
    for u in P[1:-1]:
        t.box(u,85,751,u,85,765,ZBEAM)
    t.box(-3,83,766,3,84,766,LACX)
    t.roof(0,758,43,17,87,P,3)
    # 玉石台座上的象、犼、狮。名称据资料5，次序、尺度和供器为游戏拟排。
    for u,kind in ((-8,'狮'),(0,'犼'),(8,'象')):
        _figure(t,u,755,kind)
        t.box(u-2,75,761,u+2,75,761,'dark_oak_slab[type=top]')
        t.set(u,76,761,'flower_pot')
        for i in D:
            t.set(u+2*i,74,761,RED)
            t.set(u+2*i,75,761,INK)
            t.set(u+2*i,76,761,'lantern')
            t.set(u+i,76,761,'yellow_carpet')
        t.box(u-1,74,763,u+1,74,764,'red_carpet')
        t.set(u,74,763,'yellow_carpet')
    # 抱厦南接月台。后坡入正殿，与檐交处收成一体，去掉朝内垂脊。
    Q=(-13,-4,4,13)
    t.box(-14,69,767,14,72,773,SHADOW)
    t.box(-14,73,767,14,73,773,SOLE)
    t.box(-13,73,767,13,73,773,BASE)
    for i in D:
        _sidewall(t,13*i,767,773,74,84)
        t.box(i*13,76,768,i*13,80,771,'white_stained_glass_pane')
        t.box(i*5,74,773,i*12,74,773,LAC)
        t.paired_glass(i*8,773,75,5,3,False)
        t.box(i*12,74,773,i*12,81,773,RED)
        t.box(i*5,81,773,i*12,81,773,LAC)
        t.box(i*3,74,773,i*3,79,773,LAC)
        t.set(i*3,77,773,'chiseled_sandstone')
        t.light(i*8,83,770)
    for k in Q:t.post(k,74,773,84)
    t.box(-13,82,773,13,82,773,JADE)
    t.box(-13,83,773,13,83,773,XBEAM)
    t.box(-4,81,773,4,81,773,LACX)
    t.box(-13,83,767,13,83,772,'spruce_planks')
    for u in Q:t.box(u,83,766,u,83,773,ZBEAM)
    t.roof(0,770,27,7,84,Q,2,'xie',faces=(1,),cut=True)
    t.panel(0,80,773,'現大圓鏡')
    for u in (-8,8):
        t.box(u-2,74,767,u+2,74,767,'dark_oak_slab[type=top]')
        for s in D:
            t.set(u+2*s,75,767,'flower_pot')
        t.set(u,75,767,'lantern')
    t.box(-19,69,774,19,72,777,SHADOW)
    t.box(-19,73,774,19,73,777,ASH)
    t.box(-2,73,767,2,73,777,BASE)
    for i in D:
        t.box(i*19,74,774,i*19,74,777,'diorite_wall')
        t.box(i*19,74,777,i*8,74,777,'diorite_wall')
        for u in (8,13,19):
            t.set(i*u,74,777,SOLE)
            t.set(i*u,75,777,'quartz_slab')
        # 月台南角留通路往两侧配屋。
        t.box(i*15,74,774,i*17,74,774,'diorite_wall')
        for j in range(4):
            t.box(i*14,69,778+j,i*17,73-j,778+j,SHADOW)
            t.box(i*14,73-j,778+j,i*17,73-j,778+j,'stone_brick_stairs[facing=north]')
        t.box(i*14,69,782,i*17,69,782,'stone_brick_stairs[facing=north]')
        t.box(i*14,74,777,i*17,75,777,'air')

def _middle(t):
    # 样069-1 西合翠，东平远，题签在两个小方形轮廓的内侧。
    # 平面能确定左右关系。取为穿廊门，开向、起脊与挂额位置皆为推拟。
    for i in D:
        u=i*23
        t.box(i*20,69,790,i*27,83,795,'air')
        for c in (788,796):
            t.box(i*21,69,c,i*23,69,792,SHADOW)
        t.box(i*20,68,790,i*34,68,794,BASE)
        t.box(i*21,69,789,i*25,69,795,ASH)
        t.box(i*20,69,791,i*20,69,793,'stone_brick_stairs[facing='+('east' if i>0 else 'west')+']')
        t.box(i*26,69,791,i*26,69,793,'stone_brick_stairs[facing='+('east' if i<0 else 'west')+']')
        for j in D:
            for a in (21,25):
                t.post(i*a,70,792+3*j,77)
                t.box(i*a,70,792+2*j,i*a,74,792+2*j,LAC)
            t.box(i*21,75,792+j*3,i*25,75,792+j*3,JADE)
            t.box(i*21,76,792+j*3,i*25,76,792+j*3,XBEAM)
            t.box(i*23,70,792+j*3,i*25,70,792+j*3,'dark_oak_fence')
        for a in (21,25):
            t.box(i*a,74,789,i*a,74,795,LACZ)
            t.box(i*a,75,789,i*a,75,795,JADE)
            t.box(i*a,76,789,i*a,76,795,ZBEAM)
        facing='east' if i<0 else 'west'
        _roof(_Frame(t.b,AX+u,792,facing),77,7,5,1,'juan','gray','garden',(-3,3))
        t.light(i*23,77,792,1)
        t.panel(i*21,74,792,'合翠' if i<0 else '平遠',JADE,1,facing)
        t.box(i*21,69,794,i*21,69,799,SHADOW)
        t.box(i*21,70,795,i*21,73,798,PAPER)
        t.box(i*21,74,795,i*21,74,798,ZBEAM)
        # 还原昙霏穿廊和两侧短阶交汇处的口部。保留中路正殿到配殿的进路。
        t.box(i*20,70,785,i*23,73,787,'air')
        t.box(i*21,70,786,i*22,73,791,'air')
        t.box(i*21,69,786,i*23,69,790,SHADOW)
        t.box(i*19,68,790,i*3,68,794,BASE)
        t.box(i*18,69,789,i*19,69,789,'stone_brick_stairs[facing=north]')
        t.box(i*18,69,783,i*19,69,783,'stone_brick_stairs[facing=south]')
        t.box(i*16,70,784,i*19,73,788,'air')
        # 四方门将以洞壁小画表现。后续装入 Java 锁定地图，初始方块本身开门可过。
        for z in (784,788):
            t.box(i*3,69,z-1,i*3,72,z+1,'red_terracotta')
            t.box(i*2,69,z-1,i*2,72,z+1,'air')
        t.box(i*3,69,786,i*3,72,786,SOLE)
        t.set(i*3,72,786,'ochre_froglight')
        for c in (783,790):
            t.set(i*2,73,c,'chiseled_quartz_block')
        # 敞厅灰瓦，重做南北三间楣。上头木地板延伸至两侧栏内。
        t.box(i*7,75,783,i*7,75,790,ASH)
        t.box(i*6,75,784,i*6,75,788,LACZ)
        t.box(i*6,76,784,i*6,76,788,'dark_oak_fence')
        t.box(i*4,76,783,i*5,79,783,'air')
    t.box(-8,82,781,8,91,791,'air')
    for c in (783,789):
        t.box(-6,81,c,6,81,c,XBEAM)
        for u in (-6,-2,2,6):
            t.set(u,80,c,JADE)
    t.box(-5,81,784,5,81,788,'spruce_planks')
    t.roof(0,786,13,7,82,(-6,-2,2,6),2,'juan_xie')
    t.panel(0,81,789,'曇霏閣',JADE,1)
    for i in D:
        t.light(i*4,81,786,1)
        t.set(i*2,80,790,'chiseled_sandstone')
        t.set(i*2,79,790,'lantern[hanging=true]')
    t.box(-2,69,783,2,72,792,'air')
    t.box(-2,68,783,2,68,792,ASH)
    t.box(-1,72,783,1,73,790,'air')

def _south(t):
    # 以样069-1平面横向约115图元对37格，三间中门23格，台宽约37格。
    # 门槛取在首阶之上，横向两跑落地。门扇后留空，便于从门内回望两道窗。
    t.box(-38,69,819,38,86,831,'air')
    t.box(-16,69,817,16,86,819,'air')
    t.box(-38,69,817,-21,84,818,'air')
    t.box(21,69,817,38,84,818,'air')
    t.box(-18,68,818,18,68,832,BASE)
    t.box(-12,69,818,12,69,829,SOLE)
    t.box(-11,69,818,11,69,828,ASH)
    t.box(-11,70,829,11,70,829,'diorite_wall')
    P=(-11,-4,4,11)
    for i in D:
        # 三间山门。明间开扇，次间留红色窗框。
        z=821+i*3
        _sidewall(t,11*i,818,824,70,78)
        for u in P:
            t.post(u,70,z,78)
        for a in (-8,8):
            t.box(5 if a>0 else -10,70,z,10 if a>0 else -5,70,z,SHADOW)
            t.paired_glass(a,z,71,4,2,False)
            t.box((5 if a>0 else -5),71,z,(5 if a>0 else -5),75,z,RED)
            t.box(a-2,74,z,a+2,74,z,'mangrove_fence')
        t.box(-11,76,z,11,76,z,JADE)
        t.box(-11,77,z,11,77,z,XBEAM)
        t.box(-4,75,z,4,75,z,LACX)
        t.box(i*3,70,819,i*3,74,821,LAC)
        t.box(i*3,70,818,i*3,74,818,RED)
        t.set(i*3,72,822,'polished_blackstone_button[face=wall,facing=south]')
        t.light(i*6,77,821)
        t.box(i*11,70,829,i*11,71,829,SOLE)
        t.set(i*11,72,829,'quartz_slab')
        t.box(i*12,69,824,i*18,69,824,SHADOW)
        t.box(i*12,69,829,i*18,69,829,SHADOW)
        t.box(i*12,69,825,i*12,69,828,'stone_brick_stairs[facing='+('west' if i>0 else 'east')+']')
        t.box(i*13,68,825,i*18,68,828,ASH)
        # 旧图未画山门两侧通廊，以红垣、下碱和灰瓦墙帽收口。
        t.box(i*12,69,824,i*37,69,824,SHADOW)
        t.box(i*12,70,824,i*37,72,824,'red_terracotta')
        t.box(i*12,73,824,i*37,73,824,TILE)
        t.box(i*12,74,824,i*37,74,824,'polished_deepslate_slab')
        for z0,orient in ((823,'south'),(825,'north')):
            t.box(i*12,73,z0,i*37,73,z0,'deepslate_tile_stairs[facing='+orient+']')
        t.box(i*37,69,805,i*37,69,823,SHADOW)
        t.box(i*37,70,805,i*37,72,823,'red_terracotta')
        t.box(i*37,73,805,i*37,73,823,TILE)
        t.box(i*37,74,805,i*37,74,823,'polished_deepslate_slab')
        t.box(i*20,69,817,i*20,72,823,PAPER)
        t.box(i*20,73,817,i*20,73,823,SHADOW)
        t.box(i*20,74,817,i*20,74,823,'deepslate_tile_slab')
        t.box(i*20,69,814,i*20,72,816,'air')
        t.box(i*20,73,813,i*20,73,817,LACZ)
        t.box(i*26,68,809,i*26,68,817,ASH)
    t.box(-3,69,817,3,69,817,'stone_brick_stairs[facing=south]')
    t.box(-10,77,819,10,77,823,'spruce_planks')
    t.roof(0,821,23,7,78,P,2,'gable')
    t.panel(0,75,824,'寶相寺',JADE,1)
    # 殿门正南容人回转，中央不设下行直梯。
    for z in (818,824):
        for i in D:t.set(8*i,74,z,RED)
    for i in D:
        t.box(i*4,69,817,i*9,69,817,SOLE)
        t.box(i*12,69,829,i*14,69,829,SOLE)
        t.box(i*15,69,829,i*18,69,829,'stone_brick_slab')
    # 旧版步行点从 X3992 至 X4044，前后均留余量。
    t.box(-26,68,815,26,68,815,BASE)
    t.box(-26,69,815,26,71,815,'air')

def _two_rooms(t,i):
    # 样069-1正殿两端有二间短排。按相连小屋处理，开口向南，室内无实指。
    c=i*29
    cols=(-6,0,6)
    t.box(i*23,69,752,i*35,70,760,SHADOW)
    t.box(i*22,71,751,i*36,71,761,ASH)
    t.box(i*23,71,752,i*35,71,760,'spruce_planks')
    _sidewall(t,c+6,752,760,72,79)
    _sidewall(t,c-6,752,760,72,79)
    t.box(c-5,72,752,c+5,76,752,PAPER)
    t.box(c-5,72,752,c+5,72,752,SHADOW)
    t.paired_glass(c+3*i,760,72,4,2)
    t.paired_glass(c-3*i,760,72,4,2)
    t.box(c-2*i,72,760,c-4*i,75,760,'air')
    t.box(c+2*i,72,754,c+4*i,72,754,'dark_oak_slab[type=top]')
    t.set(c+3*i,73,754,'lantern')
    t.box(c-1,72,753,c+1,74,753,'bookshelf')
    for z in (752,760):
        for a in cols:t.post(c+a,72,z,79)
        t.box(c-6,77,z,c+6,77,z,JADE)
        t.box(c-6,78,z,c+6,78,z,XBEAM)
    t.roof(c,756,13,9,79,cols,1,'gable')
    t.edge(c-3*i,762,71,3,1)
    # 背靠短垣，不把北侧墙误画作步廊。
    t.box(i*35,69,761,i*35,69,768,SHADOW)
    t.box(i*35,70,761,i*35,73,768,PAPER)
    t.box(i*35,74,761,i*35,74,768,'deepslate_tile_slab')
    t.box(i*35,69,764,i*35,71,765,'air')
    t.box(i*35,72,763,i*35,72,766,LACZ)
    t.box(i*23,69,761,i*23,71,768,SHADOW)
    t.box(i*23,72,762,i*23,73,768,PAPER)
    t.box(i*23,74,762,i*23,74,768,'deepslate_tile_slab')
    t.box(i*23,69,763,i*23,71,765,'air')
    t.box(i*23,72,762,i*23,72,766,LACZ)

def _outer(t):
    from timber import hall
    for i in D:
        t.box(i*24,69,749,i*37,89,768,'air')
        t.box(i*23,69,752,i*23,84,763,'air')
        _two_rooms(t,i)
        # 上院三间配殿。正对中轴，前阶不与新建月台冲突。
        t.box(i*21,69,769,i*38,87,783,'air')
        hall(t.b,AX+i*29,69,777,17,11,bays=3,style='temple',tile='gray',
             facing='w' if i>0 else 'e',base=2,roof='juan',overhang=1,interior=False)
        t.box(i*28,71,769,i*31,75,769,'air')
        t.box(i*28,70,768,i*31,70,768,ASH)
        for j in range(2):
            t.box(i*28,70-j,767-j,i*31,70-j,767-j,'stone_brick_stairs[facing=south]')
        for k in D:
            t.box(i*30,71,777+4*k,i*30,71,777+6*k,'spruce_slab[type=top]')
            t.set(i*30,72,777+5*k,'lantern')
            t.box(i*33,71,777+3*k,i*33,73,777+6*k,'bookshelf')
        # 立面留净的通廊段在下院两侧。收屋山避免外廊穿进配殿。
        t.box(i*37,69,785,i*37,73,809,PAPER)
        t.box(i*37,74,785,i*37,74,809,ZBEAM)
        t.box(i*37,75,785,i*37,75,809,'deepslate_tile_slab')
        t.box(i*34,70,786,i*34,73,807,'air')
        t.box(i*34,69,808,i*34,69,808,'stone_brick_stairs[facing=north]')
        # 保护旧匾额位置和云窦东西两组槛窗；三间侧屋加木案和案头小灯。
        x=i*26
        for k in D:
            t.box(x+2*k,70,800,x+4*k,70,800,'spruce_slab[type=top]')
            t.set(x+3*k,71,800,'flower_pot' if k==-1 else 'lantern')
            t.box(x+2*k,70,802,x+4*k,70,802,'red_carpet')
        t.panel(x,75,807,'雲竇' if i<0 else '松關',JADE,1)
    _south(t)
    _pines(t)

# 资料 570 文件页 127 记寺周多松。按现有院界和两寺间通道留出净边，
# 主殿后和两侧成列，门前疏置。株数、疏密和每株形态为园景推拟。
PINES=((-43,742,1),(-30,740,3),(-19,737,8),(-7,741,4),(7,739,3),(22,742,5),(36,737,11),
       (-45,758,0),(-48,767,4),(-46,799,8),(45,755,3),(46,778,10),(46,805,4),
       (-32,831,0),(-23,833,8),(26,831,2))
def _pines(t):
    from grove import tree
    from blockstates import string
    for off,z,k in PINES:
        x=AX+off
        t.b.land(x-1,z-1,x+1,z+1)
        t.set(off,68,z,'podzol')
        for dx,y,dz,id_ in zip(*tree(0,k)):
            a,h,c=x+int(dx),68+int(y),z+int(dz)
            if t.b.get(a,h,c) in ('air',None):
                t.b.set(a,h,c,string(int(id_),compact=True))

def apply(b):
    frame=Frame(b)
    _loft(frame)
    _main(frame)
    _middle(frame)
    _outer(frame)
