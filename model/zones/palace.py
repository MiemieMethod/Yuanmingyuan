"""圆明园宫门内外。地盘以道光后期、咸丰为主。图档、折算见 notes/palace.md。"""
from math import cos, sin
from random import Random

from voxel import P
from timber import hall, pavilion, gallery


STONE = 'smooth_stone'
BRICK = 'stone_bricks'
PALE = 'polished_diorite'
SLATE = 'deepslate_tiles'
SLAB = 'deepslate_tile_slab'
RED = 'stripped_mangrove_log'
WOOD = 'dark_oak_planks'
FRAME = 'dark_oak_log'
GREEN = 'dark_prismarine'
GLASS = 'white_stained_glass_pane'
GILT = 'gold_block'
RAIL = 'mangrove_fence'
PLASTER = 'white_terracotta'

# 外围旧总墙在两处罩门前横穿桥轴。待总控按 palace.court.md 收两翼墙后再打开。
LINK_HOOD_BRIDGES = True


class Site:
    """只平移。每个院组的原点直接落在总图像素上，尺寸用格。"""
    def __init__(self, b, u, v):
        self.b = b
        self.x, self.z = P(u, v)

    def put(self, x, y, z, state):
        self.b.set(self.x+x, y, self.z+z, state)

    def f(self, x, y, z, X, Y, Z, state):
        self.b.fill(self.x+x, y, self.z+z, self.x+X, Y, self.z+Z, state)

    def flat(self, x, z, X, Z, mat=BRICK, y=68):
        self.f(x, y, z, X, y, Z, mat)

    def land(self, x, z, X, Z):
        self.b.land(self.x+x, self.z+z, self.x+X, self.z+Z)

    def mark(self, name, x, z, y=69):
        self.b.mark(name, self.x+x, y, self.z+z)

    def room(self, x, z, w, d, n=3, face='s', style='study', roof='juan',
             h=6, floors=1, furniture=True, eave=2):
        hall(self.b, self.x+x, 69, self.z+z, w, d, bays=n, levels=floors,
             roof=roof, style=style, facing=face, base=1, h=h,
             overhang=eave, interior=furniture)

    def walk(self, x, z, X, Z, w=5):
        gallery(self.b, self.x+x, 69, self.z+z, self.x+X, self.z+Z, width=w)

    def wall(self, x, z, X, Z, openings=(), h=5, main=False):
        """砖墙、虎皮石墙裙、花瓦顶及有门楣的小门。开口用绝对局部坐标。"""
        assert x == X or z == Z
        v = x == X
        lo, hi = sorted((z,Z) if v else (x,X))
        def seg(k, l, y, Y, mat, side=0):
            if v:
                self.f(x+side, y, k, x+side, Y, l, mat)
            else:
                self.f(k, y, z+side, l, Y, z+side, mat)
        seg(lo,hi,69,70,'cobblestone' if not main else 'tuff')
        seg(lo,hi,71,68+h,'red_terracotta' if main else PLASTER)
        seg(lo,hi,69+h,69+h,SLATE)
        for sign in (-1,1):
            seg(lo,hi,69+h,69+h,SLAB,sign)
        for a in openings:
            seg(a-2,a+2,69,68+h,'air')
            for off in (-3,3):
                seg(a+off,a+off,69,69+h,RED)
            seg(a-3,a+3,68+h,68+h,FRAME)
            seg(a-4,a+4,69+h,69+h,GREEN)
            # 过门小脊下的檩与两侧檐枋，连到门楣并承住低一层的滴水瓦。
            for i in (-1,0,1):
                seg(a-3,a+3,70+h,70+h,FRAME,i)
            for i in range(-2,3):
                seg(a-4,a+4,71+h-abs(i)//2,71+h-abs(i)//2,SLATE,i)
            if v:
                self.flat(x-2,a-2,x+2,a+2,STONE)
            else:
                self.flat(a-2,z-2,a+2,z+2,STONE)

    def tree(self, x, z, seed, flower=False, tall=9, pale=False):
        """弯干、平展的枝簇。所有叶片持久，避免散叶衰减。"""
        r = Random(seed)
        log = 'cherry_log' if flower else 'spruce_log'
        leaves = ('cherry_leaves' if flower else 'spruce_leaves')+'[persistent=true]'
        height = tall+r.randrange(-1,3)
        limbs=[]
        for i in range(6):
            if pale:
                # 梨与玉兰只取疏叶群的明暗，避免将无桃签的整院画成粉花。
                leaves=('flowering_azalea_leaves' if i%3==1 else 'birch_leaves')+'[persistent=true]'
            a = i*2.4+seed
            radius = 0 if i==5 else r.randint(2,4)
            dx,dz = round(radius*cos(a)), round(radius*sin(a))
            y = max(73,68+height-(5-i)*(1 if flower else 2)//2)
            for j in range(-2,3):
                q=3-abs(j)//2
                for u in range(x+dx-q,x+dx+q+1):
                    if self.b.get(self.x+u,y+1,self.z+z+dz+j) in (None,'air'):
                        self.put(u,y+1,z+dz+j,leaves)
            for u in range(x+dx-1,x+dx+2):
                for v in range(z+dz-1,z+dz+2):
                    if self.b.get(self.x+u,y+2,self.z+v) in (None,'air'):
                        self.put(u,y+2,v,leaves)
            limbs.append((dx,y,dz))
        # 先排叶片再安枝，防止后画的叶层截断早先的枝梢。
        self.f(x,69,z,x,68+height,z,log)
        for dx,y,dz in limbs:
            self.b.branch(self.x+x,y-2,self.z+z,self.x+x+dx,y,self.z+z+dz,log)
        self.put(x,68,z,'grass_block')

    def rock(self, x, z, h, seed):
        r=Random(seed)
        for i in range(9):
            u=x+r.randrange(-3,4)
            v=z+r.randrange(-2,3)
            ht=r.randrange(max(1,h//3),h+1)
            self.f(u,69,v,u,68+ht,v,r.choice(('andesite','stone','tuff')))
            self.flat(u-1,v,u+1,v,'cobblestone',68+ht)
        self.f(x,69,z,x,68+h,z,'andesite')
        self.put(x,69+h,z,'mossy_cobblestone_slab')


def plaque(s, x, y, z, label, width=3, reverse=False):
    """木匾上的题字以原版墙牌承载，与 anvil.entity 的 labels 坐标一致。"""
    s.f(x-width,y-1,z,x+width,y+1,z,'brown_terracotta')
    s.f(x-width+1,y,z,x+width-1,y,z,'blue_terracotta')
    for i in (-width,width):
        s.put(x+i,y,z,'yellow_terracotta')
    back=1 if reverse else -1
    s.flat(x-1,z+back,x+1,z+2*back,FRAME,y+1)
    v=z+(-1 if reverse else 1)
    direction='north' if reverse else 'south'
    s.b.plaque(s.x+x,y,s.z+v,label,facing=direction)


def stair(s, x, z, half, sign, steps, y=69):
    facing='north' if sign==1 else 'south'
    for i in range(steps):
        for dx in (-half-1,half+1):
            s.f(x+dx,y,z+i*sign,x+dx,y+steps-i-1,z+i*sign,PALE)
        if i<steps-1:
            s.f(x-half,y,z+i*sign,x+half,y+steps-i-2,z+i*sign,BRICK)
        s.flat(x-half,z+i*sign,x+half,z+i*sign,
               f'polished_diorite_stairs[facing={facing}]',y+steps-i-1)


def flagging(s,x,z,X,Z,y=68,stone=STONE,joint='polished_andesite',pitch=4):
    """以相近石色示大方砖、错缝条石。仅用于原图可辨的铺砌面。"""
    s.flat(x,z,X,Z,stone,y)
    for j in range(z,Z+1,pitch):
        s.flat(x,j,X,j,joint,y)
        for i in range(x+((j-z)//pitch%2)*pitch,X+1,2*pitch):
            s.flat(i,j,i,min(Z,j+pitch-1),joint,y)


def eave(s,x,z,cols,y):
    """额枋下的雀替和找头，尽量不以整块金色遮住彩枋。"""
    for u,v in zip(cols,cols[1:]):
        s.flat(x+u+1,z,x+v-1,z,'cyan_terracotta',y)
        s.flat(x+u+1,z,x+v-1,z,'mangrove_planks',y+1)
        for i,side in ((u+1,'west'),(v-1,'east')):
            s.put(x+i,y-1,z,'dark_prismarine_stairs[half=top,facing='+side+']')
            s.put(x+i,y,z,'warped_planks')
        if v-u>5:
            mid=(u+v)//2
            s.put(x+mid,y,z,'blue_terracotta')
            s.put(x+mid,y,z+1,'birch_button[face=wall,facing=south]')


def red_doors(s,x,z,d,col,foot,e):
    """门扇在后金柱线内开。用贴面的钮件表示小门钉，保持横向净宽。"""
    # 大宫门后廊八尺，二宫门七尺，分别折五格、四格。
    v=z-d+(5 if d==9 else 4)
    s.f(x+col[0],foot,v,x+col[-1],e-2,v,'red_terracotta')
    for u in col:
        s.f(x+u,foot,v,x+u,e-2,v,RED)
    for i,j in zip(col[1:-2],col[2:-1]):
        s.f(x+i+1,foot,v,x+j-1,e-3,v,'air')
        s.flat(x+i+1,v,x+j-1,v,WOOD,foot-1)
        s.flat(x+i+1,v,x+j-1,v,FRAME,e-2)
        for a,step,side in ((i+1,1,'east'),(j-1,-1,'west')):
            s.f(x+a,foot,v-2,x+a,e-3,v,'mangrove_planks')
            for dy in range(1,e-foot-2,2):
                for dz in (0,-2):
                    s.put(x+a+step,foot+dy,v+dz,'birch_button[face=wall,facing='+side+']')
            s.put(x+a+step,foot+2,v-1,'tripwire_hook[facing='+side+']')
            s.put(x+a,e-3,v+1,'dark_oak_button[face=wall,facing=south]')
        s.flat(x+i,v+1,x+j,v+1,'mangrove_planks',e-2)
    # 山墙下砌青砖，上施斜方纹。檐下三跨与梁架青绿彩画。
    for sign in (-1,1):
        u=x+col[-1]*sign
        s.f(u,foot,z-d+1,u,foot+1,z+d-1,BRICK)
        for j in range(-d+1,d):
            for h in range(2,e-foot-2):
                if (j+h)%4==0 or (j-h)%4==0:
                    s.put(u,foot+h,z+j,'calcite')
        for i in range(1,d-3,3):
            s.flat(x+sign*2,z+i,x+sign*(col[-1]-1),z+i,WOOD,e-1)
        # 样001-2晚期两梢间封在后金柱线，前檐不添早期的支摘窗。
        # 池子心边框退在朱柱内，青砖下碱承墙心。
        a,b=sorted((x+sign*(col[-2]+1),x+sign*(col[-1]-1)))
        s.f(a,foot,v,b,foot+1,v,BRICK)
        s.f(a,foot+2,v,b,e-3,v,'mangrove_planks')
        s.f(a+1,foot+3,v,b-1,e-4,v,'red_terracotta')
        s.flat(a,v,b,v,GREEN,e-2)
    for u in col[1:-1]:
        s.flat(x+u,v+1,x+u,z+d-1,GREEN,e-2)
        for j in range(v+2,z+d,4):
            s.put(x+u,e-2,j,'yellow_terracotta')
    eave(s,x,z+d,col,e-2)
    flagging(s,x+col[0]+1,v+1,x+col[-1]-1,z+d-1,foot-1,
             'polished_andesite','stone',3)


def roof(s,x,z,a,d,y,o=3,hips=True,*,east=False,formal=False,gable=PLASTER,clip=None):
    """前后卷棚，山面收梢。举折以半砖离散，歇山两端再生起。"""
    A,D = a+o,d+o
    for i in range(-A,A+1):
        edge=A-abs(i)
        hip=hips is True or (hips=='west' and i<0)
        turn=o+max(1,d//4) if hip else 0
        for j in range(-D,D+1):
            if clip and not clip[0]<=z+j<=clip[1]:
                continue
            p=D-abs(j)
            k=min(edge,p) if edge<turn else p
            rise=round(k*(.67+.49*k/D)-max(0,k-D+2)*.7)
            if hip:
                rise+=round(4*(max(0,1-(edge+p)/8)**2))
            ridge=hip and edge==p and p<=turn
            if formal:
                # 卷棚正中以相邻三列瓦圆转，山梢沿博脊起翘，不立直脊或高耸墙桩。
                if abs(j)<=1 and edge>=turn:
                    rise=round(D*1.16-1.65)
                if hip and edge==turn and p>turn:
                    rise+=1
                    ridge=True
            if ridge:
                rise+=1
            u,v=(x+j,z+i) if east else (x+i,z+j)
            top=y+rise//2
            if rise>=2 or abs(i)<=a:
                s.put(u,top-1,v,SLATE)
            s.put(u,top,v,('polished_deepslate' if ridge else SLATE)
                  if rise%2 else SLAB)
            if edge==(turn if hip else o) and top>y:
                s.f(u,y,v,u,top-1,v,gable)
                s.put(u,top-1,v,FRAME)
    if hips and not formal:
        for sg in (-1,1):
            for q in (-1,1):
                s.put(x+sg*A,y+3,z+q*D,'polished_blackstone_brick_wall')


def major(s,x,z,a,d,bays,height,base=1,kind='hall',title=None,
          columns=None,portico=2):
    """专用大木。a,d 是外檐柱网半幅。前廊、前金柱槅扇、后廊分开。"""
    foot=69+base
    e=foot+height
    doors=kind=='gate'
    open_hall=kind=='porch'
    col=columns or [round(-a+2*a*i/bays) for i in range(bays+1)]
    s.f(x-a-1,69,z-d-1,x+a+1,foot-1,z+d+1,PALE)
    s.flat(x-a,z-d,x+a,z+d,'polished_andesite',foot-1)
    for sign in (-1,1):
        front=z+sign*d
        s.f(x-a, e-2, front, x+a, e-1, front,GREEN)
        s.flat(x-a,front,x+a,front,'warped_planks',e-1)
        for i in col:
            u=x+i
            s.f(u,foot,front,u,e-3,front,RED)
            s.put(u,foot,front,PALE)
            s.flat(u-1,front,u+1,front+sign,GREEN,e-3)
            s.put(u,e-2,front+sign,'yellow_terracotta')
            s.flat(u,front+sign,u,front+2*sign,FRAME,e-1)
            s.flat(u,z-d,u,z+d,FRAME,e-1)
        if not doors and not open_hall:
            s.f(x-a,foot,front-portico*sign,x+a,e-2,front-portico*sign,WOOD)
            for left,right in zip(col,col[1:]):
                v=front-portico*sign
                center=abs(left+right) < (2*a/bays*2.7 if bays>=7 and sign==1 else 1.5)
                for i in range(left+1,right):
                    if center and left+1<i<right-1:
                        s.f(x+i,foot,v,x+i,e-4,v,'air')
                    else:
                        s.f(x+i,foot+1,v,x+i,e-4,v,
                            GLASS if (i-left)%3 else 'mangrove_fence')
                    s.put(x+i,e-3,v,'warped_planks')
                s.f(x+left,foot,v,x+left,e-2,v,RED)
                if sign==1 and (left==col[0] or right==col[-1]):
                    u=x+(left+right)//2
                    s.put(u,e-3,front,'chain')
                    s.put(u,e-4,front,'lantern[hanging=true]')
        if not open_hall:
            u=x+a*sign
            s.f(u,foot,z-d+1,u,e-2,z+d-1,PLASTER)
            s.flat(u,z-d,u,z+d,BRICK,foot)
            s.flat(u,z-d,u,z+d,FRAME,e-1)
        for offset in ((-8,0,8) if doors else (0,)):
            stair(s,x+offset,front+2*sign,3 if doors else min(5,a//3),sign,base)
    if doors:
        red_doors(s,x,z,d,col,foot,e)
    if doors:
        roof(s,x,z,a,d,e,2,formal=True,gable='dark_oak_planks')
    elif bays==7 and a==36:
        roof(s,x,z,a,d,e+1,3,formal=True)
    else:
        roof(s,x,z,a,d,e,3 if d>6 else 2)
    if title:
        plaque(s,x,e-3,z+d+2,title)
    return foot


def throne(s,x,z,y,w=5):
    """八字漆屏、三面出陛地平、座、案与香几。z 为靠背所在横线。"""
    s.flat(x-w,z-2,x+w,z+5,WOOD,y)
    s.flat(x-w+1,z-1,x+w-1,z+4,'red_carpet',y+1)
    s.flat(x-2,z+6,x+2,z+6,'dark_oak_stairs[facing=north]',y)
    s.f(x-w+2,y+1,z-2,x+w-2,y+5,z-2,'red_terracotta')
    for i in range(-w+2,w-1,2):
        s.f(x+i,y+1,z-2,x+i,y+5,z-2,'mangrove_planks')
        s.put(x+i,y+4,z-2,'yellow_terracotta')
    for k in (-1,1):
        for i in (1,2):
            s.f(x+k*(w-2+i),y+1,z-2+i,x+k*(w-2+i),y+5,z-2+i,RED)
        s.put(x+k*(w+1),y,z+3,'dark_oak_stairs[facing='+('west' if k==1 else 'east')+']')
        s.put(x+3*k,y+1,z+3,'dark_oak_fence')
        s.put(x+3*k,y+2,z+3,'flower_pot')
        s.put(x+k,y+2,z+1,'dark_oak_slab')
    s.f(x-1,y+1,z,x+1,y+3,z,WOOD)
    s.put(x,y+3,z,GILT)
    s.flat(x-1,z+1,x+1,z+1,'yellow_wool',y+1)
    s.flat(x-2,z+3,x+2,z+3,'dark_oak_slab[type=top]',y+1)
    s.flat(x-1,z+3,x+1,z+3,'yellow_carpet',y+2)
    # 宽座独立的立柱、朱漆嵌金座屏、踏脚与案腿。小座留给勤政殿单独处理。
    if w>=5:
        for q in (-1,1):
            s.f(x+q*(w-2),y+1,z-2,x+q*(w-2),y+5,z-2,FRAME)
            s.f(x+q*2,y+1,z,x+q*2,y+3,z,WOOD)
            s.put(x+q*2,y+4,z,'dark_oak_slab')
            s.put(x+q*2,y+2,z+1,'dark_oak_stairs[half=top,facing=north]')
            s.put(x+q*2,y+1,z+3,WOOD)
            s.put(x+q*3,y+2,z+3,'flower_pot')
            # 香几与烛台不占用两边的踏跺。
            u=x+q*(w-1)
            s.put(u,y+1,z+4,'dark_oak_fence')
            s.put(u,y+2,z+4,'polished_blackstone_slab[type=top]')
            s.put(u,y+3,z+4,'yellow_candle[candles=3,lit=true]')
        s.flat(x-w+2,z-2,x+w-2,z-2,FRAME,y+5)
        s.flat(x-1,z,x+1,z,WOOD,y+4)
        s.put(x,y+4,z,'yellow_terracotta')
        s.flat(x-1,z+2,x+1,z+2,'dark_oak_slab',y+1)
        s.flat(x-1,z+3,x+1,z+3,'yellow_wool',y+1)


def sash(s,x,z,y,columns,height,opened,green=False):
    """步步锦的横披、裙板与隔心。用错置木条取其疏密，避免通窗一片玻璃。"""
    trim='dark_prismarine' if green else 'mangrove_planks'
    top=y+height-1
    for i,j in zip(columns,columns[1:]):
        mid=abs((i+j)/2)
        for k in range(i+1,j):
            u=x+k
            if mid<opened and i+1<k<j-1:
                s.f(u,y,z,u,top-1,z,'air')
            else:
                s.f(u,y,z,u,top,z,trim)
                if k not in (i+1,j-1) or j-i<6:
                    s.f(u,y+2,z,u,top-1,z,GLASS)
                    if k%3==1:
                        s.f(u,y+2,z,u,top-1,z,'dark_oak_fence')
                    if height>=7:
                        s.put(u,top-2,z,WOOD)
                    s.put(u,y+1,z,'stripped_dark_oak_log')
            s.put(u,top,z,FRAME)
        s.f(x+i,y,z,x+i,top,z,RED)
    s.f(x+columns[-1],y,z,x+columns[-1],top,z,RED)


def pebble(s,x,z,X,Z):
    """石子地用明度相近的碎石，青灰嵌边。边界按原图，不用重力方块。"""
    for u in range(min(x,X),max(x,X)+1):
        for v in range(min(z,Z),max(z,Z)+1):
            j=(u*37+v*73+u*v*3)%17
            mat='cobblestone' if j<4 else 'stone' if j<8 else 'andesite'
            s.put(u,68,v,mat)


def drip_apron(s):
    """569 第 41 页。五尺约三格，裂纹取不等大的多边石片，色彩不指认为原色。"""
    colors=('polished_andesite','stone','andesite','polished_diorite',
            'light_gray_terracotta','polished_andesite','granite')
    def strip(n,k,coords):
        # 每两至四格一片，片界沿三行错动。面内无台阶。
        p=n
        while p<=k:
            width=2+((p*p+3*p+1)%7)%3
            for depth in range(3):
                def boundary(t):
                    if t<=n:return n
                    if t>k:return k+1
                    return t+(1-depth if t%2 else 0)
                for j,t in enumerate(range(boundary(p),boundary(p+width))):
                    u,v=coords(t,depth)
                    if s.b.get(s.x+u,69,s.z+v) not in (None,'air'):continue
                    # 近台三行只在五格甬路和两道阶帮处让开，散水贴至夹边。
                    if -58<=v<=-54 and 38<=abs(u)<=40:continue
                    if v in (-59,-53) and abs(u)==38:continue
                    if -32<=v<=-30 and any(abs(u-a)<=4 for a in (-10,0,10)):continue
                    mat=colors[(p//3+p%2)%len(colors)]
                    if j==0 and depth!=p%3:mat='stone_bricks'
                    s.put(u,68,v,mat)
            p+=width
    strip(-37,37,lambda u,d:(u,-32+d))
    # 正殿北台明伸至 -101。五尺散水从台明外缘起，不把藏在台明下的一排算进去。
    strip(-37,37,lambda u,d:(u,-102-d))
    for q in (-1,1):
        strip(-103,-30,lambda v,d:(q*(38+d),v))
    # 爬山折廊取一格卵石散水，洞明堂前取一格砖散水。
    # 北边沿转角至洞明堂台帮，东边随配殿北山前最后一跨台明向外错一格。
    edges=[(u,v) for u in range(41,78) for v in (-101,-95)]
    edges.extend((u,-101) for u in range(78,81))
    edges.extend((u,v) for u in (76,82) for v in range(-95,-75))
    edges.extend((83,v) for v in (-78,-77,-76))
    for u,v in edges:
        if s.b.get(s.x+u,69,s.z+v) in ('air',None):
            pebble(s,u,v,u,v)
    s.flat(83,-97,106,-97,BRICK)
    # 东西踏跺与两配殿穿堂前各留一格夹边。
    for q in (-1,1):
        for v in (-59,-53):
            s.flat(39*q,v,60*q,v,'polished_andesite')


def court_paving(s):
    # 新铺砖海墁与五间御路。两侧用规整错缝划出排班空地，中央石路独立。
    for sign in (-1,1):
        start,stop=sorted((sign*18,sign*48))
        flagging(s,start,-30,stop,-11,68,'stone','andesite',4)
        s.flat(sign*18,-32,sign*18,-11,BRICK)
        s.flat(sign*37,-32,sign*37,-11,BRICK)
        # 甬路砖面止于配殿阶口，留出里侧四格的浅石。
        s.flat(sign*57,-58,sign*40,-54,BRICK)
        # 原来散落在绿地上的两块方坪不见于图20，改用连续的台边散水。
        for z in (-63,-42):
            s.flat(sign*42,z-1,sign*44,z+1,'grass_block')
    drip_apron(s)
    xianliang_crossing_stones(s)
    for z,Z in [(-30,-8),(15,41),(55,154),(194,453)]:
        # 门外样001-1注一丈，白石净七格。两侧灰砖夹道仍归旧地盘。
        half=3 if z==194 else 4
        if z==194:
            s.flat(-4,z,4,Z,BRICK)
        s.flat(-half,z,half,Z,PALE)
        for j in range(z+2,Z,4):
            s.flat(-half,j,half,j,STONE)
        for q in (-1,1):
            s.flat(5*q,z,5*q,Z,'polished_andesite')
            for j in range(z,Z,8):
                s.flat(6*q,j,10*q,j,'stone')


def xianliang_crossing_stones(s):
    """样001-2、样1203与588页106–108。三平桥台口、门山接脚及台南横甬路。"""
    # 569页25–26，中路旧券已改。三跨均沿原水面留通，桥面下两层石台与岸石咬接。
    # 进出两头在栏柱下留整角石。石色和拼缝推拟，不把中桥外撇套到小桥上。
    for u,half in ((0,5),(-30,3),(30,3)):
        for v in (43,53):
            s.flat(u-half,v,u+half,v,'polished_andesite',66)
            s.flat(u-half,v,u+half,v,STONE,67)
            for edge in (u-half,u+half):
                s.put(edge,66,v,'andesite')
                s.put(edge,67,v,PALE)
    for q in (-1,1):
        # 短墙与顺山值房共墙脚。台明下原来露草，转角不向两旁散水加宽。
        s.flat(q*23,-4,q*24,5,BRICK)
        for v in (-4,5):
            s.put(q*23,69,v,'polished_andesite')
        s.put(q*23,70,-3,'andesite')
        # 588页107–108凯宴图、569图20。续回被排班地盖断的五格横路。
        # 错缝砖地止在两边，不盖中央石路，也不改变门洞两端的踏步或高程。
        s.flat(q*19,-19,q*48,-15,BRICK)


def zhengda_yuetai(s):
    """样001-2、569 图20、21。前庭、月台、殿廊依次上升一格。"""
    # 图21台心为浅色密缝，以石块自身边界分缝，不设一格宽的深灰格带。
    s.flat(-37,-66,37,-33,PALE,69)
    s.flat(-36,-66,36,-34,STONE,69)
    # 569 图21台明三路之间见灰色石面，端头和梯旁亮色。图25下图参校。
    s.flat(-37,-67,37,-67,PALE,70)
    for q in (-1,1):
        for a,b in ((6,13),(23,34)):
            s.flat(q*a,-67,q*b,-67,'andesite',70)
        # 去掉通用台阶在中路垂带旁多出的一块，保留明间九格原踏面。
        s.put(q*6,70,-66,'air')
    # 5 图13柱距折三路 7、9、7 格，垂带出约四格。用半高石和齐地石收脚。
    # 落脚高差与主路踏步不变，不据图中细线另增整层、栏杆或望柱。
    for x in (-18,0,18):
        half=3 if x else 4
        stair(s,x,-66,half,1,1,70)
        s.flat(x-half,-65,x+half,-63,PALE,69)
        for u in (x-half-1,x+half+1):
            s.put(u,70,-66,'smooth_quartz')
            s.flat(u,-65,u,-64,'smooth_quartz_slab',70)
            s.put(u,69,-63,'smooth_quartz')
    stair(s,0,-32,4,1,1)
    s.flat(-4,-31,4,-31,PALE)
    for q in (-1,1):
        s.flat(q*38,-59,q*38,-53,PALE,69)
        face='west' if q>0 else 'east'
        s.flat(q*38,-58,q*38,-54,'polished_diorite_stairs[facing='+face+']',69)
        s.flat(q*39,-58,q*39,-54,PALE)
        # 样001-2各取邻跨柱心配准，参图21两两折中，不把手绘偏差落实为错列。
        for dx in (10,28):
            zhengda_luding(s,q*dx,-37)


def zhengda_luding(s,x,z):
    """本殿月台四炉。石座收腰、鼓腹、透空上身和小钮取569图21与图25下图。"""
    def ring(y,mat,half='bottom',corners=True):
        s.put(x,y,z,mat)
        for i,j,face in ((1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')):
            w=abs(i) if corners else 0
            s.flat(x+i,z+j-w,x+i,z+j+w,mat+'_stairs[facing='+face+',half='+half+']',y)
    # 浅色座上下两层相对削角，保留压边与底足。三足沿旧推定，无铭文依据。
    ring(70,PALE)
    ring(71,PALE,'top')
    for dx,dz in ((-1,1),(1,1),(0,-1)):
        s.put(x+dx,72,z+dz,'mud_brick_wall')
    ring(73,'waxed_exposed_cut_copper','top')
    for i in (-1,1):
        s.flat(x+i, z-1, x+i, z+1,'nether_brick_fence',74)
        s.put(x,74,z+i,'nether_brick_fence')
    ring(75,'polished_blackstone',corners=False)
    # 只借小陶器的短轮廓作盖钮。金属色和开孔纹样均为推定。
    s.put(x,76,z,'flower_pot')


def censer(s,x,z,y):
    """月台炉，白石座、三足、鼓腹、双耳和盖钮。"""
    s.flat(x-2,z-2,x+2,z+2,PALE,y)
    for i,j in ((-1,1),(1,1),(0,-1)):
        s.put(x+i,y+1,z+j,'polished_blackstone_brick_wall')
    s.flat(x-1,z-1,x+1,z+1,'weathered_cut_copper',y+2)
    for q in (-1,1):
        s.put(x+q*2,y+2,z,'weathered_cut_copper_stairs[facing='+('west' if q>0 else 'east')+']')
    s.flat(x-1,z-1,x+1,z+1,'weathered_cut_copper_slab',y+3)
    s.put(x,y+3,z,'weathered_copper')
    s.put(x,y+4,z,'polished_blackstone_brick_wall')


def lion_stone(s,x,z):
    """南向石座。上下两枋出沿，束腰内收，外沿不另围栏。"""
    # 569 图31为复原，571 所见现址石座也非宫门原位，线脚只取层次。
    s.f(x-1,69,z-2,x+1,70,z+2,PALE)
    for y,half in ((69,'bottom'),(70,'top')):
        for side,face,end in ((-1,'east','south'),(1,'west','north')):
            rim='polished_diorite_stairs[half='+half+',facing='
            s.flat(x+2*side,z-2,x+2*side,z+2,rim+face+']',y)
            s.flat(x-1,z+3*side,x+1,z+3*side,rim+end+']',y)
            for q in (-1,1):
                # 四角翻沿下各留一道短托。白石线脚的逐格雕纹从略。
                s.put(x+2*side,y,z+3*q,rim+face+']')
                s.put(x+2*side,y,z+2*q,'chiseled_quartz_block')


def lion(s,x,z,sign):
    """乾隆二十八年以后。铜座和像合高五格，自石面 y71 起，不计石台。"""
    # 571 页64上图。铜座长侧和前短侧皆有中垂，箱面边梃和下口翻出。
    bronze='polished_blackstone'
    curl='chiseled_polished_blackstone'
    s.flat(x-1,z-2,x+1,z+2,bronze,71)
    for q,face in ((-1,'west'),(1,'east')):
        for k in (-2,2):
            s.put(x+q,71,z+k,curl)
        s.put(x+2*q,71,z,'dark_oak_trapdoor[open=true,half=top,facing='+face+']')
    s.put(x,71,z+3,'dark_oak_trapdoor[open=true,half=top,facing=south]')

    # 蹲踞。后胯低于双肩，后爪收在臀前。尾贴身，不越过座后。
    s.flat(x-1,z-1,x+1,z,'blackstone',72)
    s.flat(x-1,z,x+1,z+1,bronze,73)
    s.put(x,73,z-1,'blackstone_stairs[facing=south]')
    s.put(x,72,z-2,'blackstone')
    s.put(x,73,z-2,'blackstone_stairs[facing=south]')
    for q in (-1,1):
        s.put(x+q,72,z-2,'polished_blackstone_stairs[facing=south]')
        s.put(x+q,73,z-1,bronze)
        s.put(x+q,72,z+1,bronze)
    # 御路一侧的爪抬高。东西分置参570页17和569图31，非旧照原方位。
    inner=x-sign
    s.put(x+sign,72,z+2,'polished_blackstone_stairs[facing=north]')
    s.put(inner,72,z+2,'dark_prismarine' if sign>0 else 'polished_deepslate')
    s.put(inner,73,z+2,'blackstone_slab')
    if sign<0:
        s.put(x,72,z+2,'deepslate_tile_stairs[facing=east]')
        s.put(inner,72,z+3,'spruce_button[face=wall,facing=south]')
    # 卷鬃、垂铃和口吻。后脑从上鬃到肩部逐级放宽。
    s.flat(x-1,z,x+1,z+1,'blackstone',74)
    s.put(x,73,z+2,'birch_button[face=wall,facing=south]')
    s.put(x,74,z+2,'blackstone_stairs[half=top,facing=north]')
    s.flat(x,z,x,z+1,bronze,75)
    for q in (-1,1):
        s.put(x+q,74,z,curl)
        s.put(x+q,73,z,'deepslate_tiles')
        s.put(x+q,74,z-1,'polished_blackstone_stairs[facing=south]')
        s.put(x+q,74,z+1,'deepslate_tile_stairs[facing=north,half=top]')
        s.put(x+q,75,z,'polished_blackstone_stairs[facing=south]')
        s.put(x+q,75,z+1,bronze)
        s.put(x+q,75,z+2,'spruce_button[face=wall,facing=south]')
        s.put(x+2*q,74,z,'dark_oak_button[face=wall,facing='+('east' if q>0 else 'west')+']')


def palace_river_finish(s):
    """只做门内河心三平桥。两罩门前的桥另由 side_crossings 处理。"""
    # 样1203的中桥约为二宫门宽的四分之一。桥腰栏心距十格，四角在干岸外撇。
    # 上下桥白石中路不断，桥腰两边收边石。小桥照原位置接甬道。
    # 样1203、样001-2。两座小桥上下端齐岸，不把中桥外撇移给旁桥。
    cap='polished_blackstone_slab'
    def post(u,v):
        s.put(u,69,v,RED)
        s.put(u,70,v,cap)

    for x,half in ((0,5),(-30,3),(30,3)):
        if x:
            s.flat(x-2,44,x+2,52,'polished_andesite')
            for v in (42,43,53,54):
                s.flat(x-2,v,x+2,v,STONE)
            for v0,v1 in ((21,41),(55,58)):
                s.flat(x-2,v0,x+2,v1,'air',69)
                s.flat(x-2,v0,x+2,v1,BRICK)
                for k in (-2,2):
                    s.flat(x+k,v0,x+k,v1,'polished_andesite')
        else:
            for v in (38,39,40,41,55,56,57,58):
                s.flat(-10,v,10,v,BRICK)
            s.flat(-4,38,4,58,PALE)
            for v in (41,45,49,53,57):
                s.flat(-4,v,4,v,STONE)
        for q in (-1,1):
            edge=x+q*half
            for z in (43,48,53):
                post(edge,z)
            if x:
                # 栏下白条与两岸压顶交接。门外木面桥在更远处，另有踏步。
                for j in (-1,1):
                    v=48+5*j
                    s.put(edge,68,v,STONE)
                    s.put(edge,68,v+2*j,'polished_andesite')
                continue
            for j in (-1,1):
                bank=48+5*j
                for i in range(5):
                    v=bank+j*(i+1)
                    a=edge+q*i
                    # 岸面压边逐层收窄，桥台不占溪内净空。
                    s.flat(a-q,v,a+q,v,PALE)
                    s.flat(a,v,a+q,v,RAIL,69)
                # 白石铺到雁翅里沿，角内不留灰砖窄条。折段中部再置望柱，色、间距取画意。
                for d in range(2,6):
                    s.flat(q*5,bank+j*d,q*(3+d),bank+j*d,STONE if bank+j*d in (41,57) else PALE)
                post(q*8,bank+j*3)
                post(q*10,bank+j*5)
    # 朱栏折角原来仅斜接，用临岸干石上的一格补直。两岸各收至直段。
    for q in (-1,1):
        last=48
        for a in range(14,86):
            t=max(0,min(1,(85-a)/38))
            z=32+round(16*(t*t*(3-2*t)))
            for j in (-1,1):
                if z<last:
                    u,v=(a-1,z-5) if j<0 else (a,last+5)
                    s.put(u*q,69,v,RAIL)
            # 北岸原地形紧贴栏后局部跌一级。只收平两格干岸，避开桥口。
            if 35<=a<=84:
                s.flat(q*a,z-8,q*a,z-7,'andesite')
                s.flat(q*a,z-8,q*a,z-7,'air',69)
            # 横路南缘至栏前已有石边。只指定这段干地的标高，免生平行于弓河的深沟。
            if a>=49:
                s.land(q*a,21,q*a,z-9)
            last=z
        s.land(q*86,21,q*92,24)
        s.land(q*25,40,q*25,40)
    # 卵石横道前接顺山值房的明间踏跺。保留两侧罩门前既有铺地。
    for q in (-1,1):
        # 两肩由值房明间走至近桥的干岸，不将陡坎接到侧桥台口。
        s.flat(q*35,36,q*47,39,'andesite')
        s.flat(q*35,36,q*47,39,'air',69)
        s.flat(q*26,39,q*34,39,STONE)
        for u,U in ((24,27),(33,47)):
            s.flat(q*u,55,q*U,56,'andesite')
        s.flat(q*24,55,q*47,56,'air',69)
        s.flat(q*26,57,q*34,57,STONE)
        # 北岸石子横道断在两侧桥口及值房前，只补已有两股铺地间的干岸。
        s.flat(q*24,39,q*25,39,STONE)
        pebble(s,q*24,40,q*27,40)
        pebble(s,q*33,40,q*34,40)
        # 569图12与文件26的北岸石子路。桥口原收边石不动，两旁窄条在压顶前接齐。
        # 只平接路肩和岸头之间的缺格，保留罩门方向横路，南岸不照抄。
        for i,j in ((24,26),(34,34)):
            pebble(s,q*i,41,q*j,41)
        s.flat(q*48,39,q*51,39,'andesite')
    gonghe_lattice(s)


def gonghe_lattice(s):
    """样001-2。南岸两座三间房的明间、内转角朝房横翼的两组长格。"""
    def leaf(x,v,face):
        suffix='[facing='+face+',open=true]'
        s.put(x,70,v,'dark_oak_trapdoor'+suffix)
        s.f(x,71,v,x,72,v,'oak_trapdoor'+suffix)

    def folds(x,v,inward,office=False):
        # 只在既有五格门框与内收梃齐备时作扇。内侧亮子与柱外檐步仍照旧。
        at=lambda i,j:s.b.get(s.x+x+i,71,s.z+v+j)
        if any(at(i,0)!=FRAME for i in (-3,3)):
            return
        for i in (-2,2):
            if office:
                if any(not (at(i,j) or '').startswith('spruce_trapdoor') for j in (0,inward)):
                    return
            elif any(at(i,j)!='spruce_planks' for j in (0,inward)):
                return
        for sign in (-1,1):
            # 两边平留，内两扇收至边梃。窗格、裙板和收扇方向均属推配。
            a=x+2*sign
            s.f(a,70,v+inward,a,72,v+inward,'air')
            leaf(a,v,'north' if inward>0 else 'south')
            leaf(x+sign,v,'east' if sign<0 else 'west')

    for q in (-1,1):
        for u in (99,111):
            folds(q*u,54,1,True)
        # 收扇随三间柱轴，西明间距墙多三格。
        axis=south_bank_room(s,q).x-s.x+q*176
        folds(axis,50,1)
        folds(axis,56,-1)
    # 东三间西垣见短口，西三间东山后仍是一道短墙。
    if (s.b.get(s.x+163,73,s.z+48)=='dark_oak_log[axis=x]'
            and all(s.b.get(s.x+i,71,s.z+48)==FRAME for i in (161,165))):
        for u,face in ((162,'east'),(164,'west')):
            s.f(u,69,48,u,72,48,'spruce_trapdoor[facing='+face+',open=true]')
        # 东端草坡封住原踏步的下口。只整干岸折回的两格宽落脚地。
        # 合成时 y=68 的空气不能退土，故给出地面高程。水线和岸石保留。
        s.b.land(s.x+187,s.z+41,s.x+192,s.z+42,67)
        s.b.land(s.x+191,s.z+39,s.x+192,s.z+40,67)
        s.flat(187,41,188,42,'andesite',67)


def waiting_bays(s,q):
    """样001-2，五间值房后檐落在通墙上。南檐退入门前檐以内。"""
    x=40*q
    # 五间总宽三十二格，进深八格。后排封严，梢间朝外的一面仍落在山墙内。
    s.f(x-16,70,-3,x+16,73,-3,PLASTER)
    s.flat(x-16,-3,x+16,-3,BRICK,70)
    s.flat(x-3,-5,x+3,-5,'air',69)
    for i in (-16,-10,-4,4,10,16):
        s.f(x+i,70,-3,x+i,73,-3,'stripped_spruce_log')
        s.put(x+i,70,-3,'andesite')
        s.flat(x+i,-3,x+i,5,'dark_oak_log[axis=z]',74)
        s.put(x+i,73,6,'spruce_stairs[facing=north,half=top]')
    # 南向中间一门。板门的平留和收折、槛窗中梃按画面概括，不给两梢加穿堂。
    s.flat(x-3,5,x+3,5,'air',70)
    s.f(x-3,71,5,x+3,72,5,'air')
    s.flat(x-1,5,x+1,5,STONE,69)
    s.flat(x-3,6,x+3,6,'polished_andesite',69)
    for j in (-1,1):
        for d in (2,3):
            s.put(x+j*d,70,5,BRICK)
            s.f(x+j*d,71,5,x+j*d,72,5,GLASS if d==3 else RED)
        for d in (6,7,8,12,13,14):
            s.put(x+j*d,72,5,GLASS)
        for v in (4,5):
            suffix='[open=true,facing='+('west' if j>0 else 'east')+']'
            s.put(x+j,70,v,'dark_oak_trapdoor'+suffix)
            s.f(x+j,71,v,x+j,72,v,'mangrove_trapdoor'+suffix)
        # 室内按入直候值推拟。书格、矮案和条凳沿墙安置，中间横向留通路。
        u=x+j*10
        for v in (-2,4):
            s.put(u,70,v,WOOD)
            s.f(u,71,v,u,72,v,GLASS)
            s.put(u,73,v,FRAME)
        for v in (-1,3):
            s.f(u,70,v,u,73,v,FRAME)
        u=x+j*13
        s.flat(u-2,-2,u+2,-2,WOOD,70)
        s.flat(u-1,-2,u+1,-2,'bookshelf',71)
        s.flat(u-2,-2,u+2,-2,'dark_oak_slab',72)
        for d in (-2,2):
            s.put(u+d,71,-2,FRAME)
            s.put(u+d//2,70,3,'dark_oak_stairs[half=top,facing='+('east' if d>0 else 'west')+']')
        s.put(u,70,3,'dark_oak_slab[type=top]')
        s.put(u,71,3,'white_carpet')
        s.put(u+j,71,3,'black_carpet')
        s.put(u,70,2,'spruce_slab')
        for k in (4,10):
            s.put(x+j*k,73,1,'lantern[hanging=true]')
        s.flat(x+j*5,-2,x+j*9,-2,'spruce_stairs[facing=north]',70)
        s.flat(x+j*5,4,x+j*9,4,'spruce_slab',70)
        # 槛外前阶收齐台口，边石仅在两侧。路至卵石横道，南面的留地不改。
        s.put(x+j*3,69,7,'polished_andesite_slab')
    s.flat(x-18,11,x+18,11,BRICK)
    s.flat(x-3,8,x+3,8,PALE)
    s.flat(x-3,9,x+3,15,BRICK)


def stone_river(s):
    # 弓形内河沿宫墙转折。用连续等位岸线，转折处补实护岸。
    # 绢本和《蓬壶春永》均见转折立柱与双横栏。按沿栏距离分段，折线两头收在切点。
    # 柱位为格网近似。主桥和旁桥交点由 palace_river_finish 立柱，岸外旧段不动。
    stations=(11,16,22,39,45,51,56,60,64,68,72,76,81,88)
    for x in range(-188,189):
        t=max(0,min(1,(85-abs(x))/38))
        z=32+round(16*(t*t*(3-2*t)))
        s.b.water(s.x+x,s.z+z-4,s.x+x,s.z+z+4)
        for q in (-1,1):
            bank=z+q*5
            s.f(x,61,bank,x,67,bank+q,BRICK)
            s.flat(x,bank,x,bank+q,PALE)
            # 绢本《正大光明》岸墙在白压顶下露出两道浅石。仅换临水面，保留原桥台和水线。
            if (6<=abs(x)<=26 or 34<=abs(x)<=94):
                s.put(x,66,bank,'polished_andesite')
                s.put(x,67,bank,STONE)
            if 6<=abs(x)<=26 or abs(x)>=34:
                s.put(x,69,bank,RAIL)
                if abs(x) in stations:
                    s.put(x,69,bank,RED)
                    s.put(x,70,bank,'polished_blackstone_slab')
                elif abs(x)>94 and not x%6:
                    s.put(x,69,bank,RED)
                    s.put(x,70,bank,'polished_diorite_slab')
    for x,half in ((0,5),(-30,3),(30,3)):
        # 仅铺 y=68 的桥面。较低的实心砖在总装时会按桥脚向下延长。
        s.flat(x-half,42,x+half,54,PALE)
        for sign in (-1,1):
            s.f(x-half,61,43+10*(sign>0),x+half,67,43+10*(sign>0),BRICK)
            s.flat(x+sign*half,43,x+sign*half,53,RAIL,69)
            # 栏柱和柱帽随两侧雁翅一起安放。
    s.flat(-4,42,4,54,STONE)
    for x in (-188,188):
        s.f(x,61,26,x,67,38,BRICK)


def duty_wing(s, sign):
    """样001-2。十九间和角间朝御路，七间横屋面南。前廊内折，两翼不开穿堂。"""
    def rect(a,z,b,Z,y,h,material):
        s.f(sign*a,y,z,sign*b,h,Z,material)

    # 绘样纵列从北起、短翼从外山墙往角间数。南檐接南檐，后墙围住背院。
    for a,z,b,Z in ((86,21,96,165),(96,155,145,165)):
        rect(a-1,z-1,b+1,Z+1,69,69,BRICK)
        rect(a,z,b,Z,69,69,'polished_andesite')
        rect(a,z,b,Z,75,75,'spruce_planks')
    for a,z,b,Z in ((86,21,96,21),(96,21,96,155),
                    (96,155,145,155),(145,155,145,165)):
        rect(a,z,b,Z,70,70,BRICK)
        rect(a,z,b,Z,71,74,PLASTER)
    # 分隔顺三间成组，仅推拟稳妥的隔间位置。角间与北邻末间相通。
    for v in range(42,148,21):
        rect(90,v,95,v,70,73,'spruce_planks')
    for u in (96,117):
        rect(u,156,u,161,70,73,'spruce_planks')

    def bay(a,b,door,turn=False):
        along='dark_oak_log[axis='+('x' if turn else 'z')+']'
        cross='spruce_log[axis='+('z' if turn else 'x')+']'
        def run(i,j,y,h,t,depth=0):
            if turn:
                rect(i,165-depth,j,165-depth,y,h,t)
            else:
                rect(86+depth,i,86+depth,j,y,h,t)
        c=(a+b)//2
        # 外柱、内槛分开。转角一柱共用，外沿留两格通行。
        for i in (a,b):
            if not (i==162 and not turn or i==89 and turn):
                run(i,i,70,70,STONE)
                run(i,i,71,73,RED)
                if turn:
                    rect(i,155,i,165,74,74,cross)
                else:
                    rect(86,i,96,i,74,74,cross)
            run(i,i,70,70,BRICK,3)
            run(i,i,71,73,FRAME,3)
        run(a,b,74,74,along)
        run(a,b,74,74,along,3)
        for pos,d in ((a+1,-1),(b-1,1)):
            # 转角的外檐柱在两檐相交处，内槛的交点不是第二根外柱。
            if turn and a==89 and d<0 or not turn and b==162 and d>0:
                continue
            if turn:
                face='east' if sign*d>0 else 'west'
            else:
                face='south' if d>0 else 'north'
            run(pos,pos,73,73,'spruce_stairs[half=top,facing='+face+']')
        if door:
            # 两两收扇，槛内外各露一边，上格心、下裙板。台阶不越过檐沟边。
            for i in (a+1,b-1):
                for k in (3,4):
                    # 两扇收在同侧，竖边和上下槛沿过门方向露出扇缝。
                    run(i,i,70,70,WOOD if k==3 else 'spruce_planks',k)
                    run(i,i,71,71,along,k)
                    run(i,i,72,73,'brown_stained_glass_pane' if k==3 else GLASS,k)
                    run(i,i,74,74,cross,k)
            face='north' if turn else ('east' if sign>0 else 'west')
            # 角间内槛与常间同宽。阶口按两边收扇之间的净空居中。
            run(a+2,b-2,69,69,'stone_brick_stairs[facing='+face+']',-2)
            for k in range(3,6):
                run(a+2,b-2,68,68,STONE if k==3 else BRICK,-k)
            if turn or c in (31,94,158):
                run(c,c,73,73,'lantern[hanging=true]')
        else:
            # 样001-2，两翼每个无门间都是四扇。两明梃间的合缝另用薄边。
            # 六格净宽按一、梃、一、一、梃、一排窗心。扇梃落内槛承板上，外廊净空。
            run(a+1,b-1,70,70,BRICK,3)
            run(a+1,b-1,71,71,along,3)
            run(a+1,b-1,72,73,GLASS,3)
            for i in (a+2,b-2):
                run(i,i,72,73,'stripped_spruce_log',3)
            face=('west' if sign>0 else 'east') if turn else 'north'
            if b-a==8:
                run(c,c,72,73,FRAME,3)
            else:
                run(a+3,a+3,72,73,'dark_oak_trapdoor[open=true,facing='+face+']',4)
            run(a+1,b-1,71,71,'spruce_slab[type=top]',4)

    # 样001-2，两翼角间北缝随横屋后墙，东、西缝随纵屋后墙。
    # 末窗多收一格，角间顺两路的内槛皆七格，外柱到外柱皆十格。
    axes=(*range(21,148,7),155,162)
    for j,(a,b) in enumerate(zip(axes,axes[1:])):
        bay(a,b,j%3==1)
    # 两道街面格扇拐到同一角间。檐角外柱单列，柱后不封板。
    rect(86,165,86,165,70,70,STONE)
    rect(86,165,86,165,71,73,RED)
    rect(86,162,86,165,74,74,'dark_oak_log[axis=z]')
    rect(86,165,89,165,74,74,'dark_oak_log[axis=x]')
    # 角间外列沿七间的山墙数第三、第六开门。门槛在南，背面只余散水。
    for j in range(8):
        a=89+j*7
        bay(a,a+7,j in (2,5),turn=True)
    duty_eaves(s,sign)
    # 檐下长条铺地与两道弯沟之间留出平路，不移桥、水口或挡众木。
    rect(82,21,83,168,68,68,'polished_andesite')
    rect(82,168,145,169,68,68,'polished_andesite')
    rect(84,167,145,167,68,68,BRICK)
    for v in (*axes[:-1],165):
        rect(83,v,83,v,68,68,STONE)
    for u in range(89,146,7):
        rect(u,168,u,168,68,68,STONE)
    rect(98,21,98,153,68,68,'andesite')
    rect(98,153,145,153,68,68,'andesite')
    # 背院到散水仍为素土，不在朝南开门的两间后面另铺直道。
    for u in (111,129):
        rect(u-1,149,u+1,152,68,68,'grass_block')
    # 候直条案靠窗侧，后壁设浅架。留开中道，不按署名分配各间。
    for j in range(7):
        z=21+j*21
        for k in (-1,1):
            rect(91,z+4+2*k,91,z+4+2*k,70,70,
                 'dark_oak_stairs[half=top,facing='+('south' if k>0 else 'north')+']')
        rect(91,z+3,91,z+5,70,70,'dark_oak_slab[type=top]')
        rect(91,z+3,91,z+3,71,71,'spruce_slab')
        rect(91,z+5,91,z+5,71,71,'polished_blackstone_slab')
        rect(92,z+4,92,z+4,70,70,'spruce_stairs[facing='+('east' if sign>0 else 'west')+']')
        if j<6:
            rect(95,z+15,95,z+19,70,70,'spruce_planks')
            rect(95,z+15,95,z+19,72,72,'dark_oak_slab[type=top]')
            for i in (15,19):
                rect(95,z+i,95,z+i,71,71,FRAME)
            if j%2==0:
                rect(95,z+16,95,z+17,71,71,'oak_slab')
    for u in (100,121,140):
        rect(u-2,156,u+2,156,70,70,'spruce_planks')
        rect(u,156,u+1,156,71,71,'dark_oak_slab')
        rect(u-1,159,u+1,159,70,70,'dark_oak_slab[type=top]')
        for i in (-2,2):
            rect(u+i,159,u+i,159,70,70,WOOD)
    # 两列檐线在角间相交，外角斜脊与内角排水沟不断瓦。
    for z in range(21,167):
        for a in range(85,146 if z>=154 else 98):
            u,v=a-91,z-160
            if u>=0 and v<=0:
                d=min(u,-v)
            elif u<=0 and v>=0:
                d=max(-u,v)
            else:
                d=abs(u) if v<0 else v
            top=79-d//2
            rect(a,z,a,z,75 if z==21 or a==145 else top-1,top-1,
                 BRICK if z==21 or a==145 else SLATE)
            rect(a,z,a,z,top,top,SLAB if d%2 else SLATE)
            if not d:
                rect(a,z,a,z,80,80,'polished_deepslate_slab')


def duty_eaves(s,q):
    """图7角间共用一外柱，两段内槛在柱后相遇。檐下木作及墙身线脚推拟。"""
    along='dark_oak_log[axis=z]'
    cross='dark_oak_log[axis=x]'
    side='east' if q>0 else 'west'
    street='west' if q>0 else 'east'
    # 后墙通长不添后门。檐外两侧出头对柱，山面到墙止步。
    for v in range(22,165):
        if v<155:
            frame=(v-21)%7==0 and v<154
            s.put(q*96,74,v,cross if frame else along)
            s.put(q*97,74,v,cross if frame else 'spruce_slab[type=top]')
        frame=v==155 or (v<154 and (v-21)%7==0)
        s.put(q*85,74,v,cross if frame else 'spruce_slab[type=top]')
    for u in range(87,145):
        frame=u>=96 and (u-96)%7==0
        s.put(q*u,74,166,along if frame else 'spruce_slab[type=top]')
        if u>=97:
            s.put(q*u,74,155,along if frame else cross)
            s.put(q*u,74,154,along if frame else 'spruce_slab[type=top]')
    # v155横梁与后墙合缝，转角收在一柱上。
    s.put(q*96,74,155,FRAME)
    s.put(q*97,74,154,FRAME)
    # 一柱兼承两路檐枋，短斜撑从外角向内转。下净空三格。
    s.put(q*86,73,164,'spruce_stairs[half=top,facing=south]')
    s.put(q*87,73,165,'spruce_stairs[half=top,facing='+street+']')
    s.flat(q*85,165,q*86,165,cross,74)
    s.put(q*86,74,166,along)
    s.put(q*85,74,166,'spruce_slab[type=top]')
    for k in (1,2,3):
        s.put(q*(86+k),74,166-k,cross)
        s.put(q*(86+k),74,165-k,along)
    # 角间两边檐口较常间长，挑头附于原外柱和两头，不在折廊正中加柱。
    s.put(q*85,73,165,'dark_oak_stairs[facing='+side+',half=top]')
    s.put(q*86,73,166,'dark_oak_stairs[facing=north,half=top]')


def outer_waiting_room(s,sign):
    """样001-1的前后三间装修与样001-2后檐分格互校。明间宽于次间。"""
    face='w' if sign>0 else 'e'
    s.room(sign*62,58,33,15,5,face,'service','juan',h=7,furniture=False)
    def rect(a,z,b,Z,y,h,material):
        s.f(sign*a,y,z,sign*b,h,Z,material)
    # 留原屋面及台明。两山之间重新按样001-2的开间和前后廊进深落柱。
    rect(55,42,69,74,70,75,'air')
    axes=(42,47,53,63,69,74)
    # 图7两山的双线由前檐收到后檐。明间背窗外仍可从后阶上廊。
    for z in (42,74):
        rect(55,z,69,z,70,70,BRICK)
        rect(55,z,69,z,71,74,PLASTER)
    for z in axes:
        rect(55,z,69,z,75,75,'dark_oak_log[axis=x]')
        for i in (55,58,66,69):
            rect(i,z,i,z,70,70,STONE)
            rect(i,z,i,z,71,74,RED if i in (55,69) else FRAME)
        for i in (55,69):
            for k in (-1,1):
                if 42<z+k<74:
                    rect(i,z+k,i,z+k,74,74,'spruce_stairs[half=top,facing='+('north' if k>0 else 'south')+']')
    for i in (55,58,66,69):
        rect(i,42,i,74,75,75,'dark_oak_log[axis=z]')
    # 原小式屋架的瓜柱、短梁同正身柱线移动，瓦面和两山不变。
    for i in (54,70):
        rect(i,42,i,74,75,75,'air')
        for v in axes:
            rect(i,v,i,v,75,75,'spruce_planks')
            for k in (-1,1):
                if 42<v+k<74:
                    rect(i,v+k,i,v+k,75,75,'spruce_stairs[half=top,facing='+('north' if k>0 else 'south')+']')
    for old,new in zip((48,54,62,68),axes[1:-1]):
        for z,wood in ((old,False),(new,True)):
            for i in (58,66):
                rect(i,z,i,z,76,76,FRAME if wood else 'air')
            for i in (59,64):
                rect(i,z,i+1,z,77,77,'dark_oak_log[axis=x]' if wood else 'air')
            for i in (61,63):
                rect(i,z,i,z,78,78,'dark_oak_log[axis=x]' if wood else 'air')
            rect(62,z,62,z,76,77,'stripped_spruce_log' if wood else 'air')
    # 样001-2的前阶只对明间，次间从廊下横入。沟旁不见后阶外伸，
    # 保留旧后廊通法，在台边以内收三格踏口。垂带和铺面取意。
    rect(53,47,53,69,69,69,'air')
    rect(71,55,71,61,69,69,'air')
    rect(51,54,52,62,68,68,STONE)
    rect(53,54,53,62,69,69,'stone_brick_stairs[facing='+('east' if sign>0 else 'west')+']')
    # 明间两边沿柱缝收垂带。低头与踏跺下口齐，高头贴台沿，净踏九格不收窄。
    for v in (53,63):
        rect(52,v,52,v,69,69,'polished_andesite_slab')
        rect(53,v,53,v,69,69,'polished_andesite')
        rect(54,v,54,v,69,69,STONE)
    rect(70,57,70,59,69,69,'stone_brick_stairs[facing='+('west' if sign>0 else 'east')+']')
    rect(71,57,71,59,68,68,STONE)
    # 小木朱色参图6、图8复原。金柱背后的扇梃不要推入廊心。
    for v in axes[1:-1]:
        for u in (58,66):
            rect(u,v,u,v,71,74,RED)
    for j,(a,b) in enumerate(zip(axes,axes[1:])):
        for i in (58,66):
            rect(i,a+1,i,b-1,74,74,'dark_oak_log[axis=z]')
            if i==58 and j in (1,2,3):
                z=(a+b)//2
                d=2 if j==2 else 1
                # 四扇各成两对。外两扇仍在槛线上，里两扇向内转，保留中缝。
                rect(58,z-d,58,z+d,69,69,'stripped_mangrove_log[axis=z]')
                for k in (-1,1):
                    v=z+k*(d+1)
                    end=a+1 if k<0 else b-1
                    rect(58,v,58,end,70,71,'mangrove_planks')
                    rect(58,v,58,end,72,73,GLASS)
                    rect(58,v,58,end,74,74,'mangrove_log[axis=z]')
                    rect(59,v,58+d,v,70,71,RED)
                    # 折扇的薄心不到边梃。末格填足进深接住转角，仍留收扇缝。
                    if d==2:
                        rect(59,v,59,v,72,73,'brown_stained_glass_pane')
                    rect(58+d,v,58+d,v,72,73,'brown_stained_glass')
                    rect(59,v,58+d,v,74,74,'mangrove_log[axis=x]')
                    # 立边与门裙在同一扇上，不占门心。明间每扇二格，次间一格。
                    inward='south' if k<0 else 'north'
                    rect(58+d,v-k,58+d,v-k,70,73,
                         'mangrove_trapdoor[facing='+inward+',open=true]')
            else:
                rect(i,a+1,i,b-1,70,70,BRICK)
                rect(i,a+1,i,b-1,71,71,'stripped_mangrove_log[axis=z]')
                # 里侧薄梃要贴到窗心。只在有贴梃的窗樘改用整格借色，明间仍留薄心。
                rect(i,a+1,i,b-1,72,73,GLASS if j==2 else 'white_stained_glass')
                # 图7梢间与后檐每樘三处短划。明间可落三道实梃，窄处以薄木分扇。
                face=i+(1 if i==58 else -1)
                if j==2:
                    for k in (-2,0,2):
                        rect(i,58+k,i,58+k,72,73,RED if k==0 else 'stripped_mangrove_log')
                else:
                    if b-a==6:
                        rect(i,a+3,i,a+3,72,73,RED)
                    rect(face,a+1,face,b-1,71,71,'mangrove_slab[type=top]')
                    offsets=(1,2,3) if b-a==5 else (1,4)
                    for k in offsets:
                        rect(face,a+k,face,a+k,72,73,'mangrove_trapdoor[open=true,facing=north]')
    # 前后廊各以一线石承柱，保留原班房砖地及三道木槛。
    for i in (55,69):
        for a,b in zip(axes,axes[1:]):
            rect(i,a,i,a,69,69,STONE)
            rect(i,a+1,i,b-1,69,69,'polished_andesite')
        rect(i,axes[-1],i,axes[-1],69,69,STONE)
    for z in (53,63):
        rect(62,z,62,z,74,74,'chain')
        rect(62,z,62,z,73,73,'lantern[hanging=true]')
    # 衙署名录在朝房之后。这里仅示候直，一梢留案，一梢留坐，不分派文移、宿铺。
    # 窗下低柜止在梢间，不越次间柱缝。原廊灯不作宫门的常设门灯。
    for mid in (45,71):
        lo,hi=(43,46) if mid==45 else (70,73)
        rect(65,lo,65,hi,70,70,'spruce_planks')
        # 梢间柜背贴槛，柜沿下收半格。顶面托梃，不把柜前人行处填高。
        rect(65,lo,65,hi,71,71,'dark_oak_stairs[half=top,facing='+('east' if sign>0 else 'west')+']')
    rect(60,44,60,46,70,70,'dark_oak_slab')
    rect(62,44,62,46,70,70,'dark_oak_slab[type=top]')
    for v in (44,46):
        rect(62,v,62,v,70,70,'dark_oak_stairs[facing='+('north' if v==44 else 'south')+',half=top]')
    rect(62,44,62,44,71,71,'white_carpet')
    rect(62,46,62,46,71,71,'polished_blackstone_slab')
    rect(64,45,64,45,70,70,'spruce_stairs[facing='+('east' if sign>0 else 'west')+']')
    rect(60,70,60,72,70,70,'dark_oak_slab')
    rect(62,73,64,73,70,70,'spruce_stairs[facing=south]')
    rect(61,73,61,73,70,70,FRAME)


def west_corner_joinery(s):
    '''西转角房。顺样1203的斜笔接角间上架，不以斜线拦断房心。'''
    # 北墙院口短框向南。框内铺薄板托瓦，两端垫枕，门槛上三乘三不侵入。
    for u in (-143,-139):
        s.put(u,69,18,'polished_andesite')
        s.put(u,72,15,'dark_oak_stairs[half=top,facing=south]')
    s.flat(-142,17,-140,17,'spruce_slab[type=top]',72)

    # 北山和西山的墙脚都收在原院墙，后檐散水向山面折，不沿横巷接街。
    s.flat(-98,19,-98,20,'andesite',68)
    s.flat(-97,19,-92,19,'andesite',68)
    s.flat(-147,153,-146,153,'andesite',68)
    s.flat(-147,154,-147,163,'andesite',68)
    for x,z in ((-98,19),(-92,19),(-147,153),(-147,163)):
        s.put(x,68,z,STONE)
    # 砖收边贴原山墙，接墙处收竖边。北端短墙和西南横墙均不开偏门。
    for x,z,dx,dz in ((-91,21,0,-1),(-145,164,-1,0)):
        s.f(x,70,z,x,73,z,BRICK)
        s.f(x+dx,70,z+dz,x+dx,73,z+dz,BRICK)
    for x,z in ((-96,21),(-96,155),(-145,155)):
        s.f(x,71,z,x,73,z,BRICK)

    # 角间内槛交点至后檐阴角。接原外廊斜撑，梁下两处出托，木向分段取意。
    for i in range(1,7):
        u,v=-96+i,155+i
        s.put(u,74,v,'dark_oak_log[axis=x]')
        if i<6:
            s.put(u,74,v+1,'spruce_log[axis=z]')
    s.put(-95,73,156,'dark_oak_stairs[half=top,facing=west]')
    s.put(-91,73,160,'dark_oak_stairs[half=top,facing=east]')

    # 纵列第二间起每三间一门、角间朝东，短翼西数三六朝南。两对槅扇间嵌上槛和短托。
    # 不压地槛，不补后门。四格通口，转角朝南一面仍为窗。
    # 第十一间原站仰望后梁，仍只用原通枋。
    for a in (30,51,72,114,135,157):
        s.flat(-89,a,-89,a+3,'dark_oak_slab[type=top]',73)
        s.put(-89,73,a,'spruce_stairs[half=top,facing=north]')
        s.put(-89,73,a+3,'spruce_stairs[half=top,facing=south]')
    for a in (105,126):
        s.flat(-a,162,-a-3,162,'dark_oak_slab[type=top]',73)
        s.put(-a,73,162,'spruce_stairs[half=top,facing=east]')
        s.put(-a-3,73,162,'spruce_stairs[half=top,facing=west]')

    # 横屋靠北的三组旧矮柜保留原位。只分端框和朝南的板心，不定各署陈设。
    for a in (100,121,140):
        for i in (-2,2):
            s.put(-a+i,70,156,'stripped_dark_oak_log')
        s.flat(-a-1,156,-a+1,156,'stripped_spruce_log[axis=x]',70)
    for a in (96,117):
        for v in (156,161):
            s.f(-a,70,v,-a,73,v,FRAME)
        s.flat(-a,157,-a,160,'spruce_log[axis=z]',73)


def west_row_wicket(s):
    """西夹道南座隔横巷相对的墙口。样001-2画小口，样1203短笔向南折。"""
    # 图上是墙口，沿墙覆瓦，不另起门楼。与东侧错开的墙门有别。
    # 门心在夹道正中，槛口三格。院内两扇收在短垛里，北面门枕留在口外。
    x=-141
    s.flat(x-2,16,x+2,41,BRICK,68)
    s.flat(x-1,13,x+1,20,STONE,68)
    s.flat(x-1,16,x+1,16,'polished_andesite',68)
    s.f(x-1,69,16,x+1,71,16,'air')
    s.flat(x-2,16,x+2,16,'dark_oak_log[axis=x]',72)
    s.flat(x-2,16,x+2,16,BRICK,73)
    for d in (-1,1):
        u=x+2*d
        s.put(u,69,16,'polished_andesite')
        s.f(u,70,16,u,71,16,FRAME)
        s.put(u,69,15,'polished_andesite_slab')
        s.put(u,72,15,'spruce_stairs[half=top,facing=south]')
        s.f(u,69,17,u,71,17,WOOD)
        s.f(u,69,18,u,71,18,'stripped_dark_oak_log')
        s.flat(u,17,u,18,'dark_oak_log[axis=z]',72)
        # 侧帮随折线入院，墙外不加门洞。只取收扇、短垛的进深，铺地取意。
        j=u+d
        s.f(j,69,17,j,70,18,'cobblestone')
        s.f(j,71,17,j,72,18,PLASTER)
        s.flat(j,17,j,18,SLAB,73)
        s.flat(j,14,j,15,'andesite',68)
        s.flat(j,19,j,20,'andesite',68)
    # 样1203西口短框在南，后沿有横笔。借原两垛收一条内楣，瓦披仿东口。
    s.flat(x-2,18,x+2,18,'dark_oak_log[axis=x]',72)
    s.flat(x-3,17,x+3,17,SLATE,73)
    s.flat(x-2,18,x+2,18,SLAB,73)


def east_row_wicket(s):
    """样1203，东转角朝房后院北界向内折的小口。与夹道对门错开。"""
    # 以近邻门与东墙间的分距内插。门扇向内收，借北墙瓦顶，不另起过街门楼。
    s.flat(139,16,143,16,BRICK)
    s.flat(145,11,147,29,BRICK)
    s.flat(144,11,147,13,BRICK)
    s.flat(144,12,146,12,'andesite')
    s.flat(146,12,146,29,'andesite')
    s.flat(139,14,147,15,STONE)
    s.flat(144,15,148,17,STONE)
    s.flat(145,16,147,16,'polished_andesite')
    s.f(145,69,16,147,71,16,'air')
    s.flat(144,16,148,16,'dark_oak_log[axis=x]',72)
    s.flat(145,16,147,16,BRICK,73)
    for u in (144,148):
        s.put(u,69,16,'polished_andesite')
        s.f(u,70,16,u,71,16,FRAME)
        s.f(u,69,17,u,71,18,'spruce_planks')
        s.flat(u,17,u,18,'dark_oak_log[axis=z]',72)
        s.put(u,72,15,'spruce_stairs[facing=south,half=top]')
        s.put(u,69,15,'stone_brick_slab')
    # 样1203放大，北墙短框向院内折约两格，内沿闭笔。落短垛、内楣，不再开一道门。
    # 瓦披、门轴和两侧收扇推定。罩在墙内，不伸入门外横巷。
    for q in (-1,1):
        x=146+q*2
        s.f(x,69,18,x,71,18,FRAME)
        s.put(x,69,18,'polished_andesite')
        s.f(x+q,69,17,x+q,70,18,'cobblestone')
        s.f(x+q,71,17,x+q,72,18,PLASTER)
        s.put(x,72,19,'spruce_stairs[facing=north,half=top]')
    s.flat(144,18,148,18,'dark_oak_log[axis=x]',72)
    s.flat(143,17,149,17,SLATE,73)
    s.flat(143,18,149,18,SLAB,73)
    s.flat(145,18,147,18,STONE)
    # 门内转接三间的檐前横路，北墙外窄巷不断。
    s.flat(146,30,160,30,'andesite')


def forecourt_head(s,q):
    """五间朝房后沟首。留晚图的齐头，按样001-1上窄下宽的轮廓收低石。"""
    # 两沟均不凿穿河道。不把早样的墨线读作特定兽首或水口。
    for k in range(-3,4):
        u=(76+k)*q
        s.put(u,67,54,'andesite')
        s.put(u,68,54,STONE)
        if abs(k)==3:
            s.flat(u,55,u,57,STONE,68)
            s.put(u,69,54,'stone_brick_slab')
            s.put(u,69,55,'andesite_slab')
        else:
            s.put(u,69,54,'andesite' if k else BRICK)
    s.flat(75*q,53,77*q,53,'andesite',68)
    s.put(76*q,69,53,'stone_brick_stairs[facing=south]')
    s.put(76*q,70,54,'stone_brick_slab')
    for j in (-1,1):
        s.put((76+j)*q,69,53,'andesite_slab')
        s.put((76+2*j)*q,69,54,'andesite_stairs[facing='+('west' if j*q>0 else 'east')+']')
        s.put((76+2*j)*q,68,53,'polished_andesite')


def east_back_row(s):
    "样001-2，东后院北墙下三间。样1203同处未能读出房线，仍作概括。"
    # 以同图宫门柱线校尺，正身约十五至十六格，深约五格。取五、六、五以保明间轴。
    # 墙在 v16，后柱贴在内沿，南墙退至 v22。背后不另设阶、门或跨巷后檐。
    lines=(153,158,164,169)
    s.flat(152,17,170,23,'polished_andesite',69)
    s.flat(153,17,169,22,BRICK,69)
    s.flat(159,24,163,24,'polished_andesite',69)
    s.flat(153,24,169,24,'andesite')
    s.flat(151,25,171,25,'andesite')
    s.flat(160,25,162,25,'stone_brick_stairs[facing=north]',69)
    s.flat(141,29,163,31,BRICK)
    s.flat(152,26,170,26,'polished_andesite')
    s.flat(160,25,162,28,STONE)
    for u in lines:
        s.put(u,68,26,BRICK)
    for u in (153,169):
        s.flat(u,17,u,22,BRICK,70)
        s.f(u,71,17,u,73,22,PLASTER)
    s.flat(153,17,169,17,BRICK,70)
    s.f(153,71,17,169,73,17,PLASTER)
    for v in (17,22):
        s.flat(153,v,169,v,'dark_oak_log[axis=x]',74)
        for u in lines:
            s.put(u,70,v,'polished_andesite')
            s.f(u,71,v,u,73,v,'stripped_spruce_log')
    # 图中四缝抵前后边。檐下保留通长横道，梁上双檩承短坡。瓦、雀替与脊做法推拟。
    for v in (19,20):
        s.flat(153,v,169,v,'dark_oak_log[axis=x]',75)
    for u in lines:
        s.flat(u,18,u,21,'dark_oak_log[axis=z]',74)
        s.flat(u,19,u,20,'stripped_spruce_log',75)
        s.put(u,74,23,'stripped_spruce_log[axis=z]')
        s.put(u,73,23,'spruce_stairs[half=top,facing=north]')
    for v,d in ((16,1),(23,-1)):
        # 后坡止于墙顶，山面起边瓦。脊在前后檐正中两格间，屋面不跨到墙外。
        s.flat(153,v,169,v,SLAB,75)
        s.flat(153,v+d,169,v+2*d,SLATE,75)
        s.flat(153,v+2*d,169,v+2*d,SLAB,76)
        s.flat(153,v+3*d,169,v+3*d,SLATE,76)
        s.flat(153,v+3*d,169,v+3*d,'deepslate_tile_stairs[facing='+('south' if d>0 else 'north')+']',77)
        for u in (153,169):
            s.put(u,75,v,SLATE)
            s.put(u,76,v+d,SLAB)
            s.put(u,76,v+2*d,SLATE)
            s.put(u,77,v+3*d,'polished_deepslate')
    # 门窗、短隔、案架均只作空间示意。窗下坐槛缩一格，保留梁下双向走道。
    for q in (-1,1):
        x=161+q*2
        s.flat(x,21,x,22,WOOD,70)
        s.f(x,71,21,x,72,22,'brown_stained_glass_pane')
        s.put(x,73,21,'stripped_spruce_log[axis=z]')
        l,r=(154,157) if q<0 else (165,168)
        s.flat(l,22,r,22,BRICK,70)
        s.f(l,71,22,r,72,22,GLASS)
        s.flat(l,22,r,22,'dark_oak_log[axis=x]',73)
        s.flat(l,23,r,23,'spruce_slab[type=top]',74)
        s.flat(l,21,r,21,'spruce_slab[type=top]',70)
        for u in (l,r):
            s.put(u,73,23,'spruce_stairs[facing=north,half=top]')
        a=161+q*3
        s.f(a,70,19,a,73,19,FRAME)
        s.put(a,70,18,WOOD)
        s.f(a,71,18,a,72,18,GLASS)
        s.put(a,73,18,'dark_oak_log[axis=z]')
        s.flat(l,18,r,18,WOOD,70)
        if q<0:
            s.flat(l,18,r,18,'spruce_slab[type=top]',72)
            for u in (l,r):
                s.put(u,71,18,FRAME)
            s.put(l+1,71,18,'spruce_slab')
        else:
            s.flat(l+1,18,r-1,18,'spruce_slab',71)
    s.flat(159,22,163,22,'dark_oak_log[axis=x]',73)
    s.flat(159,23,163,23,'spruce_log[axis=x]',74)
    s.put(161,73,23,'lantern[hanging=true]')
    # 样1203门在巷底横墙之北，与外折院门对开。以南北墙为尺，门距北墙约四十格。
    # 门洞收在院内侧，两扇贴墙收起。门槛平过，扇、墩及檐下木作推定。
    s.f(191,69,55,191,71,57,'air')
    s.flat(191,54,191,58,'dark_oak_log[axis=z]',72)
    for v in (54,58):
        s.f(191,69,v,191,71,v,BRICK)
        s.put(191,69,v,'polished_andesite')
        s.f(190,69,v,190,71,v,FRAME)
        s.put(190,69,v,STONE)
        s.flat(189,v,190,v,'dark_oak_log[axis=x]',72)
        # 样1203，隔巷两小口各向本院折入。沿本口收扇外缘立边梃。
        s.put(189,69,v,'polished_andesite')
        s.f(189,70,v,189,71,v,'stripped_dark_oak_log')
        face='south' if v==54 else 'north'
        j=v+(1 if v==54 else -1)
        s.f(189,69,j,190,71,j,'spruce_trapdoor[open=true,facing='+face+']')
    s.flat(188,55,192,57,STONE)
    # 短框西缘和两臂相接。内楣、石脚与压瓦推拟，不移门心。
    s.flat(189,54,189,58,'dark_oak_log[axis=z]',72)
    s.flat(190,54,190,58,SLATE,73)
    s.flat(189,54,189,58,SLAB,73)
    s.flat(188,39,192,41,'grass_block')


def palace_ditch_plan():
    """样001-1、样1203及《数字再现》图20。局部南为正，线位以沟中计。"""
    water=set()
    def bend(q,x,z,r,dx,dz):
        # 整圆的一个象限。内外沿同心，含两端直段衔接的一排。
        for i in range(r+3):
            for j in range(r+3):
                if (r-2.5)**2<=i*i+j*j<(r+2.5)**2:
                    water.add((q*(x+i*dx),z+j*dz))
    # 影壁前中央大弯，两边各一小回曲。横街与影壁相距十八丈。
    # 样001-1与《数字再现》图20折取沟心。以两侧长沟和影壁中心对位，
    # 大弯中段趋平，肩头两次回折。西侧接南支处仍从原有转角。
    turn=((0,396),(7,396),(12,395),(17,394),(22,393),(28,390),
          (34,387),(40,384),(46,382),(52,381),(58,380),(64,381),
          (74,382),(82,381),(88,378),(94,375),(102,373),(109,373),
          (117,374),(123,373),(127,372))
    for q in (-1,1):
        for k in range(-2,3):
            water.update((q*(76+k),z) for z in range(55,171))
            water.update((q*x,181+k) for x in range(87,137))
            water.update((q*(147+k),z) for z in range(192,353))
        bend(q,87,170,11,-1,1)
        bend(q,136,192,11,1,-1)
        bend(q,127,352,20,1,1)
        for (a,v),(b,w) in zip(turn,turn[1:]):
            for x in range(a,b):
                t=(x-a)/(b-a)
                z=round(v+(w-v)*t)
                water.update((q*x,z+j) for j in range(-2,3))
    # 西端有南支，东端无。南栅未断，由木栅下接扇面湖北岸，不指定水流方向。
    bend(-1,137,382,10,1,-1)
    water.update((-x,z) for x in range(127,145) for z in range(352,373)
                 if (x-127)**2+(z-352)**2>=17.5**2)
    water.update((-x,z) for x in range(127,138) for z in (373,374))
    water.update((-x,z) for x in range(145,150) for z in range(352,596))
    return water


def court_flag_bridge(s,q,c,v,street=False):
    """横石路上的平跨与朝房外的窄盖。石端、桥翼和水沿收踏为推拟。"""
    w=5 if street else 3
    def put(j,y,k,mat):
        s.put(q*(c+j),y,v+k,mat)
    for k in range(-w,w+1):
        a=abs(k)
        for j in range(-5,6):
            if (abs(j)==5 and a>w-2) or (not street and abs(j)==4 and a==w):
                continue
            if street:
                # 沟口平盖的七格正路为整石，原两翼石踏、桥下净空不变。
                mat=STONE if a<4 else 'polished_andesite' if a==w else 'andesite'
                if abs(j)==4 and a>3:
                    mat=STONE
            else:
                # 短盖外沿两道与岸石咬合，中心五格平穿。
                mat=BRICK if abs(j)>=3 else STONE if a<w else 'polished_andesite'
                if abs(j)==3 and a in (0,w):
                    mat='andesite'
            put(j,68,k,mat)
            if abs(j)==2:
                face='west' if j*q<0 else 'east'
                put(j,67,k,'stone_brick_stairs[half=top,facing='+face+']')
            if abs(j)==3:
                put(j,67,k,'andesite' if a==w else BRICK)
    if street:
        # 端石下部沿两岸逐级退收。原横街下的托石和水口不变。
        for d in (-1,1):
            step='stone_brick_stairs[facing='+('north' if d>0 else 'south')+']'
            for j in (-2,2):
                put(j,66,d*(w+3),step)
                put(j,66,d*(w+2),BRICK)
                put(j,67,d*(w+2),step)
                put(j,66,d*(w+1),BRICK)
                put(j,67,d*(w+1),BRICK)
            # 横街平盖与岸肩。样001-1两岸断线间约为正路二倍半。
            # 收踏藏于两边翼下，中三格仍悬空。面层两端压到岸石外一格，正路宽度不变。
            for k in (6,7,8):
                for j in range(-4,5):
                    edge=abs(j)==4
                    mat=STONE if edge else 'polished_andesite' if k==8 else 'andesite'
                    put(j,68,d*k,mat)


def square_ditch(s):
    """朝房沟、横街桥踏及影壁前曲水。沟面五格，岸上踏面同街。"""
    water=palace_ditch_plan()
    # 图8的朝房间平地及挡众木内沿。压平护岸外的自然落坡，免沿砌沟
    # 再生成一圈低槽。水面仍以实沟为准，南栅外的自然湖岸不铺地。
    s.land(-157,173,-137,588)
    s.land(137,173,157,382)
    for q in (-1,1):
        s.land(q*35,363,q*137,390)
    s.land(-41,374,41,402)
    # 栅外两格收住砌石，余四格顺原湖岸落坡。曲岸转角不留对角缝。
    rim=set()
    rows={}
    for x,z in sorted(water):
        rows.setdefault(z,[]).append(x)
        if z!=589:
            s.f(x,68,z,x,70,z,'air')
        for i in range(x-1,x+2):
            for j in range(z-1,z+2):
                if j<=591 and (i,j) not in water:
                    rim.add((i,j))
    for z,xs in rows.items():
        a=last=xs[0]
        for x in xs[1:]+[xs[-1]+2]:
            if x>last+1:
                s.b.water(s.x+a,s.z+z,s.x+last,s.z+z)
                a=x
            last=x
    # 只在直缝下挑出压顶。下层沿水线用素石，转弯处避开对角悬挑。
    shoulder=set()
    for x,z in sorted(rim):
        s.f(x,61,z,x,65,z,BRICK)
        s.put(x,66,z,'andesite')
        edge=[(dx,dz) for dx,dz in ((1,0),(-1,0),(0,1),(0,-1))
              if (x+dx,z+dz) in water]
        face=None
        if len(edge)==1:
            dx,dz=edge[0]
            if (x+dz,z-dx) in rim and (x-dz,z+dx) in rim:
                face=('north' if dz>0 else 'south') if dz else (
                    'west' if dx>0 else 'east')
        if face:
            s.put(x,67,z,'stone_brick_stairs[facing='+face+',half=top]')
            mat=STONE if z>170 and (x if dz else z)%6!=3 else 'polished_andesite'
        else:
            s.put(x,67,z,BRICK)
            mat='polished_andesite'
        s.put(x,68,z,mat)
        if z<=588:
            for i,j in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
                if j<=588 and (i,j) not in water and (i,j) not in rim:
                    shoulder.add((i,j))
    # 护岸后排与广场铺地齐平，西沟南段退为夯土边。
    for x,z in sorted(shoulder):
        s.put(x,68,z,'coarse_dirt' if z>380 and x<-139 else 'andesite')
    # 西沟从挡众木下穿过，栅柱仍立在两岸。承栅横木不供行人通过。
    s.flat(-150,589,-144,589,'dark_oak_log[axis=x]')
    s.flat(-2,389,2,392,'andesite')
    for q in (-1,1):
        forecourt_head(s,q)
        # 前檐仅明间一阶。次间门下沿原散水铺到头，不留两组引向高台的横石。
        # 沟边五间的两道纵路贴前、后廊走，后廊仍从明间登。
        s.flat(q*51,54,q*53,62,STONE,68)
        for i in (52,72):
            s.flat(q*i,41,q*i,75,'polished_andesite',68)
            for z in (42,47,53,63,69,74):
                s.put(q*i,68,z,STONE)
        # 样001-2东西五间北山与转角房间的短双笔止在两台边。
        # 样1203未明示高墙。只作齐地石带，沟头和两条人行缝不封。
        s.flat(q*71,42,q*84,42,'polished_andesite',68)
        for i in (71,75,79,84):
            s.put(q*i,68,42,STONE)
        # 纵向散水行至踏口即止，阶下两列石面连成一片。
        s.flat(q*52,54,q*52,62,STONE,68)
        s.flat(q*71,57,q*72,59,STONE,68)
        # 样1203，五间屋后至断口两岸窄带，沟沿不高于地面。露沟和过盖处转缝。
        # 西、东两翼同位，宽岸仍留给转角朝房。沟头低石、两树、后廊踏口均不移。
        for a in (73,79):
            s.flat(q*a,58,q*a,86,STONE,68)
            s.flat(q*a,94,q*a,99,STONE,68)
            for v in (60,66,72,78,84,96):
                s.put(q*a,68,v,'polished_andesite')
        s.flat(q*72,76,q*72,86,'polished_andesite',68)
        # 样1203纵沟断口在五间朝房南山外不远，折向东西的沟段连续。
        # 取两翼朝房中心及折沟定位，短盖向南错接转角房第四道门阶。
        court_flag_bridge(s,q,76,90)
        s.flat(q*80,88,q*82,92,BRICK)
        s.flat(q*81,90,q*83,96,BRICK)
        s.flat(q*81,90,q*81,94,STONE)
        s.flat(q*81,94,q*83,94,STONE)
        # 七格盖板两端不设栏，收口石跨到岸头，与门前阶路齐平。横缝界开石盖与露沟。
        for z in (87,93):
            s.flat(q*73,z,q*79,z,'andesite',68)
            for a in (73,79):
                s.put(q*a,68,z,STONE)
        s.flat(q*72,88,q*72,92,'polished_andesite',68)
        s.flat(q*73,88,q*73,92,STONE,68)
        s.flat(q*79,88,q*79,92,STONE,68)
        court_flag_bridge(s,q,147,291,street=True)


def dagongmen_liangjia(s):
    """样001-2五间大门。檩位据卷棚瓦底推配，未见大宫门原剖面。"""
    # red_doors 的两排横木在明间断开，改随屋面起伏布桁。
    for v in (1,4):
        for u in range(-18,19):
            if s.b.get(s.x+u,78,s.z+v)==WOOD:
                s.put(u,78,v,'air')

    along='dark_oak_log[axis=x]'
    across='dark_oak_log[axis=z]'
    for q in (-1,1):
        # 两梢间承山花下脚。两侧短坡的板底收至山墙。
        for v in (-4,4):
            s.flat(q*13,v,q*18,v,along,78)
        s.flat(q*17,-6,q*17,6,across,78)
        for v in range(-6,7):
            if abs(v)!=4:
                s.put(q*18,78,v,'spruce_slab[type=top]')
        # 连原前后檐取八道，参同形制的出入贤良门复原研究。
        for j,y in ((6,79),(4,80),(1,82)):
            s.flat(-16,j*q,16,j*q,along,y)

    # 殿门内四缝。后金柱以北五格为短梁，南面十三格为主跨。
    # 彩梁分段参考《数字再现圆明园》页22复原图，不拟具体纹样。
    for u in (-12,-4,4,12):
        s.flat(u,-8,u,-5,GREEN,78)
        s.flat(u,-7,u,-6,'blue_terracotta',78)
        s.put(u,78,-4,across)
        s.flat(u,-3,u,8,'blue_terracotta',78)
        s.flat(u,-1,u,6,'air',77)
        for v,dv in ((-3,1),(8,-1)):
            s.flat(u,v,u,v+dv,GREEN,78)
            s.put(u,78,v+2*dv,'yellow_terracotta')
            s.put(u,77,v+dv,'dark_prismarine_slab[type=top]')
        for q in (-1,1):
            s.flat(u,q*3,u,q*4,across,79)
        s.flat(u,-3,u,3,across,80)
        s.flat(u,-1,u,1,across,81)

    # 以倒阶和上半板合写椽望，顺两坡转至顶心，不另封天花。
    for j,y in ((0,82),(2,82),(3,81),(5,80),(7,78),(8,78)):
        a=18 if y==78 else 16
        for v in ((j,-j) if j else (0,)):
            m='spruce_slab[type=top]'
            if j in (2,3,5):
                m='spruce_stairs[half=top,facing='+('south' if v>0 else 'north')+']'
            for u in range(-a,a+1):
                if s.b.get(s.x+u,y,s.z+v) in (None,'air'):
                    s.put(u,y,v,m)


def dagongmen_detail(s):
    """只校大宫门本体。以正中为原点，前檐 +9，后金柱 -4。"""
    # 样001-2 两梢间砌墙。569 页22复原插图中的浅色斜方墙心转入两梢，
    # 颜色和接纹属推定。山墙在后金柱线亦不断，保留下碱及端柱。
    for q in (-1,1):
        s.put(q*19,71,9,PALE)
        for y in range(73,78):
            s.put(q*19,y,-4,'calcite' if y%4==3 else PLASTER)
        for i in range(13,19):
            for y in range(73,77):
                along=19-i-4
                cross=(along+y-71)%4==0 or (along-y+71)%4==0
                s.put(q*i,y,-4,'calcite' if cross else PLASTER)
    # 仍为三道双扇内开。楣上四簪参569页22，门钉疏写，铺首靠合缝边。
    for c in (-8,0,8):
        s.flat(c-3,-4,c+3,-4,'dark_oak_log[axis=x]',77)
        s.flat(c-3,-4,c+3,-4,'red_terracotta',78)
        for dx in (-3,-1,1,3):
            s.put(c+dx,77,-2,'birch_button[face=wall,facing=south]')
        for q,face in ((-1,'east'),(1,'west')):
            u=c+3*q
            s.put(u,76,-3,'air')
            s.put(u-q,73,-5,'air')
            s.put(u-q,73,-6,'tripwire_hook[facing='+face+']')
            for y in (72,74,76):
                s.put(u-q,y,-5,'birch_button[face=wall,facing='+face+']')
            # 后金柱以北，板扇内开三格。北端立边与后金柱边齐高，
            # 板心仍为朱木。上带、轴头属构造推意，不重排正面门钉或添门灯。
            s.f(u,72,-6,u,75,-6,RED)
            s.f(u,72,-4,u,75,-4,RED)
            s.flat(u,-6,u,-4,'stripped_mangrove_log[axis=z]',71)
            s.flat(u,-6,u,-4,'stripped_mangrove_log[axis=z]',76)
            s.put(u,77,-5,'mangrove_trapdoor[half=bottom,facing=north]')
    # 样001-2 前檐柱额相交处雀替。外伸肩块退去，露出原枋下两边的雀替。
    # 569 页16瓦沿下朱线只用上半板，保留上覆整行瓦面及两端角梁。
    for u in (-19,-12,-4,4,12,19):
        for dx in (-1,1):
            s.put(u+dx,76,10,'air')
        s.put(u,76,10,'dark_prismarine_stairs[half=top,facing=north]')
        s.put(u,77,10,'warped_planks')
    for u in range(-16,17):
        if s.b.get(s.x+u,78,s.z+11)==SLATE:
            s.put(u,78,11,'mangrove_slab[type=top]')
    # 样001-2的前山端抹八字。止于山墙内侧一角，不将两梢向前封窗。
    for q in (-1,1):
        u=q*18
        s.put(u,71,8,'polished_andesite_stairs[facing='+('east' if q>0 else 'west')+']')
        s.put(u,72,8,'andesite_wall')
        s.f(u,73,8,u,75,8,'diorite_wall')
        s.put(u,76,8,'polished_diorite_stairs[half=top,facing='+('east' if q>0 else 'west')+']')
        s.put(q*19,72,8,'polished_andesite')
    # 569 页22所示楣边与四簪。木端沿南北出头，只在金柱以南做门上缘。
    for c in (-8,0,8):
        for dx in (-3,-1,1,3):
            s.put(c+dx,77,-3,'stripped_mangrove_log[axis=z]')
        s.flat(c-2,-3,c+2,-3,'mangrove_trapdoor[half=top,facing=south]',76)
    dagongmen_liangjia(s)
    # 样001-2 后金柱线接两翼看墙。台明占到±20，只自台面接墙身，不改台石。
    # 588页106图1的两座随墙门另在外侧。墙帽沿用相邻墙段的出瓦。
    for q in (-1,1):
        u=q*20
        s.f(u,71,-4,u,74,-4,PLASTER)
        s.put(u,75,-4,SLATE)
        for v in (-5,-3):
            s.put(u,75,v,SLAB)
        # 前檐五跨内的雀替照旧。尽端外侧没有额枋，撤去通用柱头多出的方肩。
        s.put(u,76,9,'air')
        # 贴山横材由后檐至前挑头，顺进深连续出木纹。四缝前檐的端木同向。
        s.flat(q*19,-9,q*19,11,'dark_oak_log[axis=z]',78)
        for x in (4,12):
            s.put(q*x,78,9,'dark_oak_log[axis=z]')


def dagongmen_apron(s):
    """样001-2，横向通连三路。保留御路轴与狮心，月台收至前檐以南十四格。"""
    # 两边和南沿双线，正中只有一条石路接入。下一级与坪面同高。
    flagging(s,-20,11,20,21,68,PALE,STONE)
    for q in (-1,1):
        s.flat(21*q,10,21*q,23,STONE)
        s.flat(20*q,11,20*q,22,PALE)
    s.flat(-20,22,20,22,PALE)
    s.flat(-20,23,20,23,STONE)
    for u in (-12,-4,4,12):
        # 三道踏跺之间不立栏杆。按前檐柱位各放一道象眼、垂带，南端收低。
        s.put(u,69,11,'polished_andesite')
        s.put(u,70,11,'smooth_quartz')
        s.put(u,69,12,'smooth_quartz')
        s.put(u,69,13,'polished_diorite_slab')
    for u in (-8,0,8):
        s.flat(u-3,13,u+3,13,'polished_andesite')
    # 续接外段方石路及两旁海墁，不改横石路、挡众木或两翼的门口。
    for v in range(23,28):
        s.flat(-3,v,3,v,STONE if v%4==2 else PALE)
        for q in (-1,1):
            s.put(q*4,68,v,BRICK)
            s.put(q*5,68,v,'polished_andesite')
            if v==24:
                s.flat(q*6,v,q*10,v,'stone')
    for sign in (-1,1):
        lion_stone(s,16*sign,19)
        lion(s,16*sign,19,sign)


def dagongmen_canopy(s,q):
    """八字看墙上的左、右门。样001-1、001-2门罩在墙南，和朝房北侧砖门分开。"""
    x=q*47
    # 对准墙北石路。门线在后，罩前缘离墙八格，两面敞开。柱脚和门扇收法推拟。
    s.flat(x-4,-4,x+4,4,STONE)
    s.flat(x-2,-6,x+2,-5,STONE)
    s.flat(x-2,-4,x+2,-4,'stripped_dark_oak_log[axis=x]')
    s.f(x-2,69,-4,x+2,73,-4,'air')
    s.flat(x-3,-4,x+3,-4,'stripped_mangrove_log[axis=x]',74)
    for j in (-1,1):
        a=x+4*j
        b=x+3*j
        # 门枕、抱框及向北收的门扇。门内仍通原五格砖路。
        s.f(b,69,-6,b,73,-5,'mangrove_planks')
        s.f(b,69,-4,b,73,-4,RED)
        s.flat(b,-5,b,-3,PALE,69)
        s.put(b,70,-3,'polished_andesite_slab')
        s.put(b,73,-3,'stripped_mangrove_log[axis=z]')
        s.put(a,69,4,PALE)
        s.f(a,70,4,a,74,4,RED)
        s.f(a,69,-4,a,74,-4,FRAME)
        s.flat(a,-4,a,4,'dark_oak_log[axis=z]',74)
        s.put(a,73,-3,'spruce_stairs[half=top,facing=north]')
        s.put(a,73,3,'spruce_stairs[half=top,facing=south]')
        s.put(b,73,4,'spruce_stairs[half=top,facing='+('east' if j>0 else 'west')+']')
    # 复原图6可见独立出檐与山面。檩枋、垂脊与坡度依小门尺度拟作。
    s.flat(x-4,4,x+4,4,'stripped_mangrove_log[axis=x]',74)
    for v in (-4,-2,0,2,4):
        y=75+(4-abs(v))//2
        s.flat(x-4,v,x+4,v,'dark_oak_log[axis=x]',y)
        if y>75:
            for j in (-4,4):
                s.f(x+j,75,v,x+j,y-1,v,'spruce_planks')
    for v in range(-5,6):
        y=78-abs(v)//2
        s.flat(x-5,v,x+5,v,SLAB if v%2 else SLATE,y)
        if v%2:
            s.flat(x-4,v,x+4,v,'spruce_slab[type=top]',y-1)
        for a in (x-5,x+5):
            s.put(a,y,v,SLATE)
            if not v%2:
                s.put(a,y+1,v,'polished_deepslate_slab')
            if abs(v)<=3:
                s.f(a,75,v,a,y-1,v,PLASTER)
    s.flat(x-4,0,x+4,0,'polished_deepslate_slab',79)


def palace_screen(s):
    """样001-1，影壁长十三丈。座的凹凸和歇山收头参照同组遗物与复原图。"""
    import math
    # 场地到壁根以平土相接，沿座只留窄散水。墙北弯沟、南栅均不动。
    # 旧稿十六格宽的整块石坪无据。沿墙留素土，入草边线随土色缓折。
    s.flat(-43,402,43,417,'coarse_dirt')
    for x in range(-43,44):
        for z in range(402,418):
            if abs(z-410)<=2 and abs(x)<=42:
                continue
            d=abs(z-410)
            edge=5+round(0.72*math.sin(x/4+z//410)+0.38*math.cos(x/2))
            if d>edge or (abs(x)==43 and d>=4):
                s.put(x,68,z,'grass_block')
            elif (19*x+23*z+17*x*z)%37==0:
                s.put(x,68,z,'gravel')
    s.flat(-42,408,42,412,'polished_andesite')
    s.flat(-41,409,41,411,STONE)
    # 图上约五六尺。座宽三格，束腰内收半格，上下枋保持影壁全长。
    s.f(-41,69,410,41,70,410,STONE)
    for q,face in ((-1,'south'),(1,'north')):
        for h,half in ((69,'bottom'),(70,'top')):
            s.flat(-40,410+q,40,410+q,'polished_andesite_stairs[facing='+face+',half='+half+']',h)
            # 两端也收束，用同向梯级在转角与两面交接。
            turn='west' if q>0 else 'east'
            s.flat(q*41,409,q*41,411,'polished_andesite_stairs[facing='+turn+',half='+half+']',h)
    # 通红灰面，不加邻园影壁上的花角。端框用素石压住两面的红灰。
    s.f(-40,71,409,40,75,411,'red_terracotta')
    for q in (-1,1):
        s.f(q*41,71,409,q*41,75,411,'polished_andesite')
    s.flat(-41,409,41,411,'polished_deepslate',76)
    # 坡脚出檐，上段两端各收两格见山。长春园遗物只存下段，瓦样参照图27至29。
    s.flat(-42,408,42,412,SLATE,77)
    s.flat(-40,409,40,411,SLATE,78)
    s.flat(-39,410,39,410,'polished_deepslate_slab',79)
    for q,face in ((-1,'south'),(1,'north')):
        s.flat(-42,410+2*q,42,410+2*q,SLAB+'[type=top]',76)
        s.flat(-41,410+2*q,41,410+2*q,'deepslate_tile_stairs[facing='+face+']',77)
        s.flat(-39,410+q,39,410+q,'deepslate_tile_stairs[facing='+face+']',78)
        # 两端山尖与斜脊相接，檐角较平檐起半格，不设兽件。
        s.put(q*40,79,410,'polished_deepslate')
        s.flat(q*41,409,q*41,411,SLAB,78)
        s.flat(q*42,408,q*42,412,SLAB,78)
        s.flat(q*43,408,q*43,412,SLAB+'[type=top]',77)
        for j in (-1,1):
            s.put(q*42,77,410+3*j,SLAB+'[type=top]')
            s.put(q*43,77,410+3*j,SLAB+'[type=top]')


def south_barrier_lattice(s):
    """朝房以南、横街两边的三面挡众木。样001-1交叉记号，形意参蒋溥画，尺度与木色酌取。"""
    def run(x,z,dx,dz,length,count):
        # 每组两脚，腰间穿横木。叉距取约一丈，调节落在组间。
        across='z' if dx else 'x'
        ends=(('east','west'),('west','east')) if dx else (('south','north'),('north','south'))
        def put(i,h,block):
            s.put(x+i*dx,h,z+i*dz,block)
        for i in range(1,length):
            put(i,70,'mangrove_slab')
        for j in range(count):
            mid=round(length*(2*j+1)/(2*count))
            put(mid,70,'stripped_mangrove_log[axis='+across+']')
            for q,(inner,outer) in zip((-1,1),ends):
                put(mid+q,69,'mangrove_stairs[facing='+outer+',half=top]')
                put(mid+q,70,'mangrove_stairs[facing='+inner+']')
                put(mid+q,71,'mangrove_stairs[facing='+outer+']')
                put(mid+q*2,69,'mangrove_slab')
                put(mid+q*2,71,'mangrove_slab[type=top]')
    for side in (-163,163):
        # 样001-1叉纹走到转角房翼墙。街北约十八组，按晚期房列和既有街口调距。
        # 北端承在墙脚，南端腰木抵街桩。前后两段在路口断开。
        run(side,164,0,1,123,18)
        for v,face in ((165,'north'),(286,'south')):
            s.put(side,70,v,'dark_oak_log[axis=z]')
            s.put(side,69,v,'dark_oak_stairs[facing='+face+']')
        # 西侧第三组骑支沟，旧横梁两头各补一木座。不下水立桩。
        if side<0:
            for v in (178,184):
                s.put(side,69,v,'dark_oak_log[axis=z]')
                s.put(side,70,v,'stripped_mangrove_log[axis=z]')
        run(side,295,0,1,294,46)
    # 西沟两岸分别为 -150 和 -144。按石岸放木脚，横木只跨沟口，不增步桥。
    for end in (-150,-144):
        s.f(end,69,589,end,71,589,FRAME)
    run(-163,589,1,0,13,2)
    run(-150,589,1,0,6,1)
    # 样001-1南边不计角折约五十二叉。西短段两叉、跨沟一叉，中桩及栅脚仍在旧位。
    # 西段末叉压在中桩上，东段补足一叉。段间只续腰木。
    run(-144,589,1,0,147,23)
    s.put(3,70,589,'mangrove_slab')
    run(3,589,1,0,160,26)
    # 南栅正中，保留旧中桩下节托住横木，仍见原登记点瞄准的木脚。
    s.put(0,69,589,FRAME)


def south_square(s):
    """以大宫门为原点。样 001-1 御路四十五丈、横道一丈，至影壁再十八丈。"""
    s.land(-73,16,73,167)
    s.land(-144,184,144,362)
    s.land(-100,401,100,419)
    s.flat(-91,16,91,168,'andesite')
    s.flat(-145,169,145,287,'andesite')
    s.flat(-11,16,11,288,BRICK)
    s.flat(-4,16,4,288,STONE)
    # 样001-1横道一丈，过两栅仍为石路。纵向来路在此收住，不隔一线青砖。
    s.flat(-193,288,193,294,PALE)
    for u in range(-192,193,4):
        s.flat(u,288,u,294,STONE)
    palace_screen(s)
    # 挡众木距宫门九十二丈，两翼宽五十一丈。南端是直栅，影壁前曲线为水道。
    s.flat(-163,589,163,589,'coarse_dirt')
    south_barrier_lattice(s)
    for sign in (-1,1):
        a=163*sign
        for start,stop in ((164,287),(295,589)):
            s.flat(a,start,a,stop,'coarse_dirt')
            # 只落各段端桩。北端稍后并入两翼既有院墙。
            for z in (start,stop):
                s.f(a,69,z,a,71,z,FRAME)
                if z in (287,295,589):
                    s.put(a,69,z,'polished_andesite')
                    feet=((-1,0),(1,0)) if z!=589 else ((sign,0),(0,1))
                    for i,k in feet:
                        d='south' if k else ('west' if i<0 else 'east')
                        s.put(a+i,69,z+k,'polished_andesite_slab')
                        s.put(a+i,70,z+k,'dark_oak_trapdoor[open=true,facing='+d+']')
        for j in range(8):
            s.tree(sign*(62+(j%3)*5),308+j*8,501+j+sign,tall=11)
        for z in (89,110,131,152):
            s.tree(sign*57,z,(z+150)*sign,tall=11)
        # 晚图东西朝房和转角朝房。各署具体分配不题签。
        u=sign*91
        s.land(min(u,sign*191),16,max(u,sign*191),166)
        s.wall(sign*191,16,sign*191,164)
        s.wall(sign*145,164,sign*191,164)
        s.wall(u,16,sign*191,16)
        duty_wing(s,sign)
        # 样001-2与样1203两端横墙均抵北山，院口另在横巷。接台边，不削山面。
        s.wall(u,17,u,20)
        if sign>0:
            east_back_row(s)
            east_row_wicket(s)
        else:
            west_row_wicket(s)
            west_corner_joinery(s)
        s.flat(0,55,sign*63,61,BRICK)
        outer_waiting_room(s,sign)
        s.tree(sign*76,44,194+sign,tall=10)
        s.tree(sign*69,81,222+sign,tall=10)
        s.wall(sign*21,-4,sign*74,-4,h=6)
        dagongmen_canopy(s,sign)
        outer_lane_entry(s,sign)
    major(s,0,0,19,9,5,8,2,'gate','圓明園',[-19,-12,-4,4,12,19])
    dagongmen_detail(s)
    dagongmen_apron(s)
    s.flat(-8,382,8,388,'andesite')
    s.flat(-2,360,2,362,'grass_block')
    square_ditch(s)
    fan_lake_sill(s)
    qianhu_west_stone(s)
    s.mark('圆明园大宫门',0,46)
    s.mark('宫前大影壁',0,361)
    s.mark('东朝房',34,58)
    s.mark('西朝房',-34,63)


def qianhu_west_stone(s):
    """前湖刻石。资料152文件15、资料570文件16记西岸。取西岸北段原有干地，位置与形制概括。"""
    # 两片湖间为斜堤，此石在整个湖的西岸。长面朝湖和岸路，通景留在南北。
    x,z=-264,656
    s.flat(x-1,z-2,x+1,z+2,'andesite')
    for end in (-1,1):
        j=z+end*2
        face='north' if end>0 else 'south'
        s.put(x,69,j,'polished_diorite_stairs[facing='+face+']')
        for side in (-1,1):
            s.put(x+side,69,j,'polished_andesite_slab')
            s.put(x+side,69,z+end,'diorite_slab')
            s.put(x+side,69,z,'polished_diorite_stairs[facing='+('west' if side>0 else 'east')+']')
        s.put(x,69,z+end,'polished_diorite')
        s.f(x,70,z+end,x,72,z+end,'diorite')
        s.put(x,73,z+end,'polished_diorite_stairs[facing='+face+']')
    # 它处同类石仅供辨竖身、宽趺。此处不拟刻字、回纹和凹槽。
    s.put(x,69,z,'polished_diorite')
    s.f(x,70,z,x,73,z,'calcite')
    s.put(x,74,z,'polished_diorite_slab')


def fan_lake_sill(s):
    """西沟入扇面湖。样001-1南栅不断，图19、20沟接北岸。石脚、收坡推拟。"""
    # 西南、东南两角交搭腰木，封头朝外。保持两翼竖栅和横街原口。
    for side in (-1,1):
        u=163*side
        s.put(u,70,589,'stripped_dark_oak_log')
        s.put(u,71,589,'dark_oak_log[axis=x]')
        s.put(u,70,588,'dark_oak_log[axis=z]')
        s.put(u-side,70,589,'dark_oak_log[axis=x]')
    # 承栅横木的两端落在实岸。内用长条石，外露糙石，不伸进五格水槽。
    for sign in (-1,1):
        x=-147+3*sign
        for v in (588,589,590):
            s.put(x,65,v,'andesite')
            s.put(x,66,v,'stone_bricks' if v!=589 else 'polished_andesite')
            s.put(x,67,v,'polished_andesite')
            if v!=589:
                s.put(x,68,v,'polished_andesite')
        # 栅外第二格收半级。其外保留原土肩和自然坡脚。
        s.put(x,68,591,'polished_andesite_slab')
        s.put(x,67,591,'smooth_stone')
        s.put(x,66,591,'stone_bricks')
        s.put(x,65,591,'tuff')


def outer_lane_entry(s,q):
    """样001-2。八字墙东、西尽端各折接一座砖门。原点在大宫门。"""
    # 只重收两翼末段。墙中另外两座左、右门与门外朝房皆仍原位。
    for j in range(17):
        x=q*(75+j)
        a=-4+(j+1)//4
        b=-4+(j+2)//4
        s.f(x,69,a,x,70,b,'tuff')
        s.f(x,71,a,x,74,b,PLASTER)
        s.flat(x,a-1,x,b+1,SLATE,75)
    u=91*q
    s.wall(u,-5,u,16,h=5)
    # 样001-2两砖门，转角房北山以北均另留短墙。按相邻开间校口，不拿早图贴山的砖门代替。
    # 门膀外缘相距约十格，框心八格。扇向横巷贴收，北接看墙，南面止于山墙前。
    s.flat(85*q,3,97*q,9,BRICK)
    s.flat(88*q,3,94*q,9,STONE)
    s.f(u,69,3,u,73,9,'air')
    for r in (-1,1):
        z=6+r*4
        edge=z+r
        s.f(u-2*q,69,z,u+2*q,73,edge,BRICK)
        s.flat(u-2*q,z,u+2*q,edge,'andesite',69)
        # 临广场一面石门枕与抱框，下口齐地。夹道一面门板延至门垛后身。
        s.f(u,70,z,u,73,z,FRAME)
        s.f(u+q,70,z,u+3*q,73,z,WOOD)
        s.f(u+3*q,70,z,u+3*q,73,z,'stripped_dark_oak_log')
        s.put(u+3*q,69,z,'polished_andesite')
        s.put(u-2*q,69,z,PALE)
        s.put(u-3*q,69,z,'polished_andesite_slab')
        s.put(u-2*q,72,z,'polished_andesite')
        s.flat(u-2*q,z,u+3*q,z,'dark_oak_log[axis=x]',73)
        s.put(u+4*q,71,z,'dark_oak_button[face=wall,facing='+('east' if q>0 else 'west')+']')
        s.f(u-2*q,73,z-r,u+2*q,73,z-r,'stone_brick_stairs[half=top,facing='+('south' if r>0 else 'north')+']')
        # 砖腿收分与横楣相交。边脚不占七格门路。
        for i in (-1,1):
            s.put(u+3*i,73,edge,'stone_brick_stairs[half=top,facing='+('west' if i>0 else 'east')+']')
    s.f(u-2,74,1,u+2,74,11,BRICK)
    s.flat(u,2,u,10,'dark_oak_log[axis=z]',74)
    for i in (-2,2):
        s.flat(u+i,3,u+i,9,'polished_andesite',74)
        for z in (2,10):
            s.put(u+i,74,z,'chiseled_stone_bricks')
    s.flat(u-2,1,u+2,11,'stone_bricks',75)
    for i in (-3,3):
        face='west' if i>0 else 'east'
        s.flat(u+i,1,u+i,11,'stone_brick_stairs[half=top,facing='+face+']',75)
        s.flat(u+i,0,u+i,12,SLAB,76)
    s.flat(u-2,0,u+2,12,SLATE,76)
    s.flat(u-1,0,u+1,12,SLAB,77)
    s.flat(u,0,u,12,SLATE,77)


def river_side_gate(s,q):
    """样001-2的两座如意门。门线在短墙上，墙外另有较宽的罩口。"""
    u=189*q
    # 门心与北岸横路相齐。东罩北端近墙角，西罩南端让开外垣台脚。
    first,last=(2,13) if q>0 else (3,11)
    edge=u+4*q
    s.flat(u,first,edge,last,BRICK)
    s.flat(u-q,7,edge,9,'polished_andesite')
    s.f(u,69,7,u,72,9,'air')
    for z in (6,10):
        s.f(u-q,69,z,u+2*q,69,z,'polished_andesite')
        s.f(u-q,70,z,u+q,72,z,'mangrove_planks')
        s.f(u+2*q,70,z,u+2*q,73,z,RED)
        s.f(u,70,z,u,72,z,FRAME)
        s.flat(u, z, u+2*q, z, 'stripped_spruce_log[axis=x]',73)
    s.flat(u-q,6,u+2*q,10,'dark_oak_log[axis=z]',73)
    # 两头向外短折，罩下留空。门钉数目无据，收扇仍贴框，不排钉。
    for z in (first,last):
        s.f(u+q,69,z,edge,70,z,BRICK)
        s.f(u+q,71,z,edge,73,z,'red_terracotta')
        s.put(edge,69,z,'polished_andesite')
        s.f(edge,70,z,edge,73,z,RED)
        s.flat(u+q,z,edge,z,'dark_oak_log[axis=x]',74)
        s.put(edge,74,z,'stripped_mangrove_log[axis=x]')
    s.flat(edge,first+1,edge,last-1,'dark_oak_log[axis=z]',74)
    for z in (first+1,last-1):
        s.put(edge,73,z,'spruce_stairs[half=top,facing='+('north' if z==first+1 else 'south')+']')
    if q>0:
        # 东座北返与总墙同起，贴到原墙帽下，不留一格的假夹巷。
        s.flat(u+1,1,edge,1,BRICK)
        s.f(u+1,69,1,edge,70,1,'tuff')
        s.f(u+1,71,1,edge,74,1,'red_terracotta')
    # 灰瓦横披止于外墙面，内侧留原墙帽，外侧挑一格。高度、梁枋与铺面为推拟。
    s.flat(u,5,u+2*q,11,BRICK,74)
    s.flat(u+q,6,u+q,10,'mangrove_log[axis=z]',74)
    s.flat(u-q,5,u-q,11,SLAB,75)
    s.flat(u,first,edge,last,SLATE,75)
    s.flat(u+q,first,u+3*q,last,SLAB,76)
    s.flat(edge+q,first,edge+q,last if q>0 else last-1,SLAB,75)
    if q<0:
        # 向西只收过罩口，砾石散至草地。止于未定的外路前，不延铺穿过登记点。
        s.flat(-196,7,-194,9,'andesite')
        s.flat(-198,7,-197,9,'gravel')
        s.put(-199,68,8,'gravel')


def south_bank_room(s,q):
    """样001-2两山外侧留地。东墙到柱六格，西墙到柱九格，外墙轴不动。"""
    if q>0:
        return s
    # 西座按东座的柱距另起局部坐标，轴线内退三格。勿平移外垣、夹道、河口。
    from copy import copy
    room=copy(s)
    room.x+=3
    return room


def bankside_yard(s,q):
    """样001-2两端临河北向三间。东院西侧另有墙门，西院东山外止于后墙。"""
    # 同一条横巷与两翼的北门、三间房相连。远端小院收在南岸，后路不穿夹道。
    s.flat(q*139,44,q*177,46,BRICK)
    # 样001-2西屋外墙至西山约半屋，东端约三分之一屋。后墙墨线均止于小院。
    edge=185 if q>0 else 182
    s.wall(q*191,48,q*191,60)
    s.wall(q*edge,48,q*191,48)
    s.flat(q*(edge-18),58,q*190,60,BRICK)
    s.flat(q*(edge+2),49,q*190,57,BRICK)
    s.flat(q*(edge+2),49,q*190,57,'air',69)
    if q>0:
        s.flat(161,49,165,60,BRICK)
        s.flat(161,49,165,60,'air',69)
        s.flat(165,58,166,60,BRICK)
        s.wall(160,48,160,60)
        s.wall(160,48,167,48)
        s.flat(162,46,164,49,STONE)
        s.f(162,69,48,164,72,48,'air')
        for u in (161,165):
            s.f(u,69,48,u,73,48,FRAME)
            s.put(u,69,48,STONE)
            s.f(u,70,49,u,72,49,WOOD)
        s.flat(161,48,165,48,'dark_oak_log[axis=x]',73)
        s.flat(160,48,166,48,SLAB,75)
    else:
        s.wall(-164,56,-164,60)
    s=south_bank_room(s,q)
    # 南岸在屋前画连续陆地，北廊不到水上。衔接两段高地，止于干岸，短划不作新桥。
    s.flat(q*174,39,q*178,43,'andesite')
    s.flat(q*175,39,q*177,43,STONE)
    s.flat(q*174,39,q*178,43,'air',69)
    # 内外两面仅明间开口，北面一架前廊。硬山屋沿用同组灰瓦与石台。
    s.room(q*176,52,19,9,3,'n','service','gable',furniture=False,eave=1)
    s.f(q*168,70,48,q*184,73,56,'air')
    s.flat(q*167,48,q*185,50,'polished_andesite',69)
    for u in (167,173,179,185):
        for z in (48,50,56):
            s.f(q*u,70,z,q*u,74,z,FRAME)
        s.put(q*u,70,48,'polished_andesite')
        s.flat(q*u,48,q*u,56,'dark_oak_log[axis=z]',74)
    for z in (48,50,56):
        s.flat(q*167,z,q*185,z,'dark_oak_log[axis=x]',74)
        if z==48:
            continue
        s.flat(q*168,z,q*184,z,'spruce_planks',73)
        for u in (170,182):
            s.flat(q*(u-2),z,q*(u+2),z,BRICK,70)
            s.f(q*(u-2),71,z,q*(u+2),72,z,GLASS if z==50 else PLASTER)
            s.f(q*u,71,z,q*u,72,z,FRAME)
        for u in (174,178):
            s.f(q*u,70,z,q*u,73,z,WOOD)
            s.f(q*u,71,z,q*u,72,z+(1 if z==50 else -1),'spruce_planks')
            s.put(q*u,70,z+(1 if z==50 else -1),WOOD)
    # 两梢分置小案与木格。器类表示日常周转，图中未题某署。
    if q<0:
        service_table(s)
        return
    for u in (173,179):
        s.f(u,70,55,u,73,55,'stripped_spruce_log')
    for z in (51,55):
        s.f(184,70,z,184,73,z,FRAME)
    for h in (70,72):
        s.flat(184,52,184,54,'spruce_planks' if h==70 else 'spruce_slab[type=top]',h)
    s.put(184,71,52,'flower_pot')
    s.put(184,71,54,'dark_oak_slab')
    s.flat(168,55,172,55,'spruce_slab[type=top]',71)
    for u in (168,172):
        s.put(u,70,55,FRAME)
        s.put(u,71,55,'spruce_planks')
    s.flat(169,55,170,55,'light_gray_carpet',72)
    s.put(172,72,55,'flower_pot')
    s.flat(169,51,171,51,'spruce_slab',70)


def east_outer_north_return(s):
    """样1203，东夹道外北院。两短笔朝院内，南墙不另出门楼。"""
    u,v=273,151
    for d,face in ((-1,'east'),(1,'west')):
        j=u+3*d
        # 落脚从墙外一格移至内披下。门边垛、五格口与旧踏石不动。
        s.f(j,69,v+1,j,72,v+1,'air')
        s.put(j,72,v+1,'spruce_stairs[half=top,facing=north]')
        s.put(j,69,v-2,'polished_andesite')
        s.f(j,70,v-2,j,72,v-2,FRAME)
        s.f(j,70,v-1,j,71,v-1,'spruce_planks')
        s.put(j,72,v-1,'dark_oak_log[axis=z]')
        # 收扇顺两侧延至内柱，扇头与枋间留空。柱头下挑短托，未添横栏。
        s.f(u+2*d,69,v-2,u+2*d,71,v-2,'spruce_trapdoor[open=true,facing='+face+']')
        s.put(u+2*d,72,v-2,'spruce_stairs[half=top,facing='+('west' if d<0 else 'east')+']')
    # 门额中央仍留四格净高，保留原登记视线。
    east_outer_hollow(s)
    north_court_coping154(s)


def north_court_coping154(s):
    """样1203北院独框，南口内收。书00003892只认院签，三园图纵线不贯墙。
    既有墙心、门框、收扇和踏石仍在原位。墙脚咬砌和单脊两坡是构造推拟。
    """
    # 四角石脚转入墙身。只在原檐下收边，外侧窄巷、内侧低地不加级。
    for x,dx in ((219,1),(315,-1)):
        for z,dz in ((82,1),(151,-1)):
            s.put(x,68,z,STONE)
            s.put(x,69,z,'polished_andesite')
            s.put(x,70,z,BRICK)
            for i in (1,2):
                for a,b,j,k in ((x+dx*i,z,0,-dz),(x,z+dz*i,-dx,0)):
                    s.put(a,68,b,BRICK)
                    s.put(a+j,68,b+k,'andesite')
                    s.put(a,68+i,b,BRICK)
            s.put(x-dx,68,z-dz,'polished_andesite')
            s.put(x-dx,68,z,'andesite')
            s.put(x,68,z-dz,'andesite')

    # 北面内披深二，南面一。中脊不动，瓦口落到旧披下的横枋与两端短托。
    u,v=273,151
    for dz,face in ((-1,'south'),(1,'north')):
        s.flat(u-4,v+dz,u+4,v+dz,'deepslate_tile_stairs[facing='+face+']',74)
    for side,face in ((-1,'east'),(1,'west')):
        j=u+4*side
        for dz in (-2,-1,1):
            s.put(j,73,v+dz,'dark_oak_log[axis=x]')
        # 门垛贴南墙，短收于内柱一侧。外口保持通透。
        s.put(j,69,v,'polished_andesite')
        s.f(j,70,v,j,72,v,BRICK)
        s.put(j,68,v,STONE)
        s.put(j,68,v-1,STONE)
        s.put(j,68,v+1,STONE)
        s.put(j,69,v-1,'polished_andesite')
        s.f(j,70,v-1,j,71,v-1,BRICK)
        s.put(j,72,v-1,'dark_oak_log[axis=z]')
        s.put(j,72,v-2,'dark_oak_stairs[half=top,facing=south]')
        s.put(j,72,v+1,'stone_brick_stairs[half=top,facing=north]')
        s.put(j+side,72,v,'stone_bricks')
        s.put(j+side,73,v,'stone_bricks')
        s.put(j+side,73,v-1,'stone_brick_stairs[half=top,facing='+face+']')
        s.put(j+side,73,v+1,'stone_brick_stairs[half=top,facing='+face+']')


def east_outer_hollow(s):
    """第54版原有干洼的土坎。保留原底，不把程序低地认作史载明沟。"""
    # 本院在园墙外。单加踏步会令地势生成器按占地距离把两端抬平。
    # 只锁回原有67层的逐行轮廓，左右不等宽。坐标相对宫区原点。
    for a,b,left,right in ((104,106,285,293),(107,107,286,293),(108,109,286,294),
                           (110,111,285,294),(112,114,285,295),(115,116,286,295),
                           (117,126,285,295),(127,127,286,295),(128,128,287,296),
                           (129,129,288,296),(130,131,289,296),(132,132,290,296),
                           (133,133,296,297)):
        s.b.land(s.x+left,s.z+a,s.x+right,s.z+b,67)
    for x,z in ((287,104),(291,132)):
        s.flat(x,z,x+1,z,'mud_brick_slab[type=bottom]')
    # 明确地面会使 grove 的八格退距剔除这五株，复用试装原树形及遮挡次序。
    # 仅去洼底朝下的六片低叶，避免 Y69 的叶被当作建筑基础再填一格。
    from grove import tree
    from blockstates import string,LEAVES
    keep={}
    for x,h,z,k,i in ((294,67,123,0,9),(300,68,107,0,9),(303,68,118,1,8),
                      (305,68,97,5,8),(293,67,104,6,8)):
        for dx,dy,dz,mat in zip(*tree(k,i)):
            pt=x+int(dx),h+int(dy),z+int(dz)
            if pt[1]==69 and LEAVES[mat] and pt[0]<=293 and 104<=pt[2]<=106:
                continue
            if pt not in keep or LEAVES[keep[pt]]:
                keep[pt]=int(mat)
    for pt,mat in keep.items():
        s.put(*pt,string(mat,compact=True))


def west_forecourt_boundary(s):
    """大宫门为原点。样1203西院外线越过南墙，图89至横路为止。"""
    # 两端横墙压低了转角处的一片脊。后院北口、东巷两门和折院北三间均从原位。
    for side in (-1,1):
        s.put(side*191,74,17,SLATE)
        s.put(side*192,74,15,SLAB)
        s.put(side*92,74,16,SLATE)
        s.put(side*191,74,163,SLATE)
    # 东折院南墙与两纵墙交角。同东夹道外北院，外角连滴水，内角不叠墙。
    for u,dx in ((191,-1),(257,1)):
        s.put(u,74,176,SLATE)
        s.put(u+dx,74,178,SLAB)
    # 西南角单垣续南。东面挡众木另行，不作双排砖墙。横街北缘留空。
    s.wall(-191,165,-191,287)
    s.put(-192,74,164,SLAB)

    # 588文件10、12：西院外窄水北止，南端折东接转角沟，转前短支向西。
    # 参邻沟水面，止点、宽深、坡岸和过墙做法推拟，不向西强接别水。
    u=-202
    old=palace_ditch_plan()
    wet={(i,v) for i in range(u-2,u+3) for v in range(54,176)}
    wet.update((u+i,53) for i in (-1,0,1))
    wet.update((i,v) for i in range(-220,u) for v in range(158,161))
    wet.add((-221,159))
    wet.update((u-3,v) for v in (157,161))
    # 以半径六格的四分之一圆接入原沟北边直线；东端各行只到旧水第一格前。
    for v in range(176,184):
        for i in range(u-2,u+6):
            if 3.5**2 <= (i-u-6)**2+(v-175)**2 < 8.5**2:
                wet.add((i,v))
    for v in range(179,184):
        wet.update((i,v) for i in range(u+6,min(x for x,z in old if z==v)))
    # 用分区水面及岸高交给地势合成。只收原弯口被横沟穿过的一段石岸。
    def strips(cells):
        rows={}
        for i,v in sorted(cells):
            rows.setdefault(v,[]).append(i)
        for v,xs in sorted(rows.items()):
            a=b=xs[0]
            for x in xs[1:]:
                if x!=b+1:
                    yield a,b,v
                    a=x
                b=x
            yield a,b,v
    for a,b,v in strips(wet):
        s.b.water(s.x+a,s.z+v,s.x+b,s.z+v)
        s.f(a,66,v,b,68,v,'air')
    for i,v in sorted(wet):
        if i>=-149:
            s.f(i,61,v,i,63,v,'dirt')
        s.put(i,64,v,('clay','gravel','dirt','clay','stone')[(i*i+v*7+i*v)%5])
        s.put(i,65,v,'water')
    # 岸脚两落，近墙、栅和老石沟缩为短直岸。短支和北头收圆。
    border=wet
    used=wet|old
    for step in (1,2):
        border={(i+di,v+dv) for i,v in border for di in (-1,0,1) for dv in (-1,0,1)}-used
        used=used|border
        slope=set()
        for i,v in sorted(border):
            if i>=-151 or abs(i+191)<=1 or abs(i+163)<=1:
                if step==1:
                    s.f(i,64,v,i,66,v,'andesite')
                    s.put(i,67,v,BRICK)
                    s.put(i,68,v,'polished_andesite')
                continue
            slope.add((i,v))
            toe=('gravel','andesite','tuff','clay','tuff','cobblestone')
            turf=('grass_block','grass_block','coarse_dirt','moss_block','grass_block','tuff')
            s.put(i,65+step,v,(toe if step==1 else turf)[(3*i+i*v+v*v)%6])
        for a,b,v in strips(slope):
            s.b.land(s.x+a,s.z+v,s.x+b,s.z+v,65+step)
    # 距水三至五格仍是原草岸。保持原高，免自动落坡在干岸外再压出一道槽。
    outer={(i+di,v+dv)for i,v in wet for di in range(-5,6) for dv in range(-5,6)
           if i+di < -151} - used
    for a,b,v in strips(outer):
        s.land(a,v,b,v)
    # 沟上只承单墙、栅列，不开行人洞。沿用南栅下横木，柱距、栅身不变。
    s.flat(-163,178,-163,184,'dark_oak_log[axis=z]',68)
    s.flat(-191,178,-191,184,BRICK,68)
    for v in (179,183):
        s.put(-191,67,v,'andesite')

    _west_corner_foot145(s.b)


def _west_corner_foot145(b):
    """单垣南交、栅脚与西沟。取样001-2、样1203和书00005462的墙线，过水做法推拟。"""
    # 南横墙在西山和西垣之间。西垣继续向南，原栅另在东边，
    # 不将墙角短横误读为开门。条石只垫墙底，两侧原路不加高。
    b.fill(1105,68,2834,1150,68,2834,BRICK)
    b.fill(1105,68,2828,1105,68,2847,'andesite')
    b.fill(1105,68,2855,1105,68,2860,'andesite')
    for dx,dz,n in ((0,-1,5),(0,1,5),(1,0,6)):
        for k in range(1,n+1):
            x,z=1105+dx*k,2834+dz*k
            b.set(x,69,z,'polished_andesite')
            b.set(x,70,z,BRICK)
            if k==1:
                b.fill(x,71,z,x,73,z,'andesite')
            for q in (-1,1):
                b.set(x+dz*q,68,z+dx*q,'polished_andesite' if k<=2 else 'gravel')
    b.set(1105,68,2834,STONE)
    b.fill(1105,69,2834,1105,73,2834,BRICK)
    b.set(1105,74,2834,SLATE)
    b.set(1105,75,2834,'polished_deepslate_slab')
    # 挡众木止于横墙，接头收在砖脚。屋山下旧砖收边原位保留。
    b.fill(1132,69,2834,1134,69,2834,'polished_andesite')
    b.fill(1133,70,2834,1133,72,2834,BRICK)
    b.fill(1147,69,2834,1149,69,2834,'polished_andesite')

    # 墙承石、栅承木。沿两道实岸收肩，不占水格，不跨沟另搭横桥。
    b.fill(1105,68,2848,1105,68,2854,STONE)
    for sign,face in ((-1,'north'),(1,'south')):
        bank=2851+sign*3
        b.set(1105,67,2851+sign*2,'stone_brick_stairs[half=top,facing='+face+']')
        for axis in (1105,1133):
            b.fill(axis-1,67,bank,axis+1,67,bank,'polished_andesite')
            if axis==1105:
                b.set(axis,69,bank,'polished_andesite')
                b.set(axis,69,bank+sign,BRICK)
            for side in (-1,1):
                # 原三格直岸的边头陡落两格。石翼沿水退半级，转背坡接回旧土面。
                x=axis+side*2
                b.set(x,67,bank,BRICK)
                b.set(x,68,bank,'polished_andesite_slab[type=bottom]')
                b.set(x+side,67,bank,'andesite')
                b.set(x+2*side,67,bank,'andesite_slab[type=bottom]')
                for u in (x,x+side):
                    b.set(u,67,bank+sign,'andesite')
                    b.set(u,68,bank+sign,'andesite_slab[type=bottom]')
                b.set(x+2*side,67,bank+sign,'tuff')
                b.set(x+2*side,68,bank+2*sign,'andesite_slab[type=bottom]')


def eastern_edges(s):
    """样1203。东夹道外另有一门、北方院与南折院。只认墙线，不据模糊图签指署。"""
    def wicket(u,v,side=False,span=2):
        def rib(i,j,y,h,t,k=0):
            if side:
                s.f(u+k,y,v+i,u+k,h,v+j,t)
            else:
                s.f(u+i,y,v+k,u+j,h,v+k,t)
        # 同组墙内低门，门扇贴两边内收。墙帽略高于院墙。
        rib(1-span,span-1,69,72,'air')
        for k in (-1,0,1):
            rib(1-span,span-1,68,68,STONE,k)
            for i in (-span,span):
                rib(i,i,69,69,'polished_andesite',k)
                rib(i,i,70,72,BRICK if not k else WOOD,k)
            rib(-span,span,73,73,'dark_oak_log[axis='+('z' if side else 'x')+']',k)
            rib(-span-1,span+1,74,74,SLATE if not k else SLAB,k)
        rib(-span-1,span+1,75,75,SLAB)

    # 清茶房一侧南墙小口，见晚年总图，早一层样001-2未细画。
    s.flat(180,153,182,171,BRICK)
    s.flat(141,169,205,171,BRICK)
    wicket(181,161)
    # 晚图东侧小门靠东，北沿两短笔。小披与内收扇推拟，三格口不加横挡。
    s.flat(180,158,182,159,STONE)
    s.flat(180,161,182,161,'polished_andesite')
    for r,face in ((-1,'east'),(1,'west')):
        s.f(181+r,69,159,181+r,71,160,'spruce_trapdoor[open=true,facing='+face+']')
        s.put(181+2*r,72,159,'spruce_stairs[half=top,facing=south]')
    s.flat(179,159,183,159,'dark_oak_log[axis=x]',73)
    s.flat(178,159,184,159,SLAB,74)

    # 样1203墙外横巷，南侧三间与北院门不对轴。三段尽头之间只搭便道，
    # 以砂土和碎石区别原有砖引道。稍向北收，让出北院前原驻足处。
    for a,b,c,d in ((203,167,205,168),(206,167,274,169),
                    (227,170,229,180),(272,159,274,166)):
        s.flat(a,b,c,d,'gravel')
        s.flat(a,b,c,d,'air',69)
        for i in range(a,c+1):
            for j in range(b,d+1):
                edge=(j in (167,169) if 167<=j<=169 else i in (a,c))
                fleck=(i*i+7*i*j+11*j*j+3*i)%29
                if edge and fleck in (1,4,6,12):
                    s.put(i,68,j,'coarse_dirt')
                elif fleck in (5,8,9,13,22):
                    s.put(i,68,j,'andesite')
    # 方院内签字不足以确认住用，保留独立围墙、少量门前铺地与原地貌。
    # 样1203：北院两墙分立于西侧院界之外，按相邻百格纵墙校北、南界。
    # 东西两端只收向本院，西留夹道，南与三间之间保留横巷。
    north,south=82,151
    for z in (north,south):
        s.wall(219,z,315,z)
    for u,d in ((219,-1),(315,1)):
        s.wall(u,north,u,south)
        # 转角后砌一段的披瓦会遮掉前一段正脊。四隅合脊，外转一片滴水。
        for z,f in ((north,-1),(south,1)):
            s.put(u-d,74,z,SLATE)
            s.put(u+d,74,z+f,SLAB)
    # 样1203，方院门偏东。两处南门小墨口向院内凸，内披、收扇和脚下石是转译。
    def inner_wicket(u,v):
        s.flat(u-1,v-7,u+1,v+6,BRICK)
        s.flat(u-1,v-7,u+1,v+6,'air',69)
        # 两处门点心距按图约五、六格，取五格口，左右扇各占十六分之三格。
        wicket(u,v,span=3)
        for d,face in ((-1,'east'),(1,'west')):
            s.f(u+2*d,69,v-1,u+2*d,71,v,'spruce_trapdoor[open=true,facing='+face+']')
            s.put(u+3*d,72,v-2,'spruce_stairs[facing=south,half=top]')
        s.flat(u-3,v-2,u+3,v-2,'dark_oak_log[axis=x]',73)
        s.flat(u-4,v-2,u+4,v-2,SLAB,74)
        s.flat(u-2,v-3,u+2,v-2,STONE)
    s.flat(266,141,268,158,'grass_block')
    # 门内收扇与门外两脚各有承石。五格口渐收为三格引道，保留横巷前的脚位。
    s.flat(272,141,274,158,BRICK)
    s.flat(272,141,274,158,'air',69)
    s.flat(271,south-6,275,south+2,BRICK)
    s.flat(271,south-6,275,south+2,'air',69)
    for d in (-1,1):
        s.flat(273+d*3,south-2,273+d*3,south+1,'polished_andesite')
    inner_wicket(273,south)
    east_outer_north_return(s)
    # 东转角房后院东墙既有小门外，一对墨口中间夹巷向北，南端横墙收住。
    s.land(193,188,204,212)
    s.land(204,187,258,201)
    s.land(191,330,258,344)
    s.wall(203,190,257,190)
    s.wall(203,190,203,230)
    s.wall(192,230,203,230)
    s.wall(257,190,257,343)
    # 北三间两翼及夹巷折处同样合脊。西南横墙仍止于相向两门以南。
    for u,z in ((204,190),(256,190),(203,229)):
        s.put(u,74,z,SLATE)
    for u,z in ((202,189),(258,189),(204,231)):
        s.put(u,74,z,SLAB)
    s.wall(191,331,191,343)
    s.wall(191,343,257,343)
    # 两口同在北墙以南四十格。保留巷尾八格回身，条石仅铺到门前。
    s.flat(192,205,221,207,'grass_block')
    s.flat(196,208,198,222,'air',69)
    s.flat(193,221,226,223,'air',69)
    s.flat(222,208,226,220,'air',69)
    s.flat(196,168,198,222,BRICK)
    s.flat(193,221,210,223,BRICK)
    s.flat(207,337,207,349,'grass_block')
    s.flat(208,337,208,349,BRICK)
    wicket(203,222,True)
    for v,d in ((221,'south'),(223,'north')):
        s.f(204,69,v,205,71,v,'spruce_trapdoor[open=true,facing='+d+']')
        s.put(205,72,v,'spruce_stairs[facing=west,half=top]')
    inner_wicket(210,343)
    # 北墙骑墙三格，格数取图中四道短线。明间作过门，两侧作值候小间。
    # 宽深、硬山和门窗做法比照同片门房，不据此断定三格原来各作何用。
    s.room(228,190,19,7,3,'s','service','gable',furniture=False,eave=1)
    s.f(220,70,187,236,74,193,'air')
    for u in (219,225,231,237):
        for v in (187,193):
            s.f(u,70,v,u,74,v,FRAME)
            s.put(u,70,v,'polished_andesite')
        s.flat(u,187,u,193,'dark_oak_log[axis=z]',74)
    for v in (187,193):
        s.flat(219,v,237,v,'dark_oak_log[axis=x]',74)
        s.flat(220,v,236,v,WOOD,73)
        for u in (222,234):
            s.flat(u-2,v,u+2,v,BRICK,70)
            s.f(u-2,71,v,u+2,72,v,PLASTER if v==187 else GLASS)
            s.f(u,71,v,u,72,v,FRAME)
    for r in (-1,1):
        u=228+r*3
        s.f(u,70,188,u,73,192,'spruce_planks')
        s.f(u,70,190,u,72,191,'air')
        s.f(u-r,70,188,u-r,72,189,WOOD)
        s.flat(u-r,188,u-r,189,'dark_oak_log[axis=z]',73)
        s.flat(u+r*2,188,u+r*4,188,'spruce_slab',70)
        s.flat(u+r*5,190,u+r*5,192,'spruce_slab[type=top]',71)
        for v in (190,192):
            s.put(u+r*5,70,v,FRAME)
            s.put(u+r*5,71,v,'spruce_planks')
    # 三间在北墙西折与东角之间略偏西，不应与南墙全长的中点对正。
    # 北闭南窗仍从旧稿。中缝借通，内收扇避开两稍间出入口。
    s.flat(226,187,230,193,STONE,69)
    for d,face in ((-1,'east'),(1,'west')):
        s.f(228+2*d,70,192,228+2*d,72,193,'spruce_trapdoor[open=true,facing='+face+']')
        s.put(228+2*d,72,187,'spruce_stairs[half=top,facing='+('west' if d<0 else 'east')+']')
    s.flat(226,190,230,190,'spruce_log[axis=x]',74)
    s.flat(222,181,225,185,'grass_block')
    s.flat(222,195,225,202,'grass_block')
    s.flat(226,181,230,185,BRICK)
    s.flat(226,195,230,205,BRICK)
    s.flat(222,203,230,205,BRICK)
    s.flat(222,206,226,223,BRICK)
    s.flat(224,204,228,204,STONE)
    s.flat(228,195,228,203,STONE)
    s.flat(228,181,228,185,STONE)
    s.flat(226,181,230,184,'air',69)
    s.flat(226,196,230,205,'air',69)
    s.flat(209,221,222,223,BRICK)
    east_forecourt_pool(s)
    east_lane_four_rows(s)
    east_lane_aprons(s)
    east_lane_gable_edges(s)


def east_lane_gable_edges(s):
    """夹道东侧。样001-2双折、书00003892对门与道咸画样三道山墙。
    只收旧门及既有粉墙。硬山压砖、薄扇、散水均为转译，不据署签派房。
    """
    b=s.b
    # 两扇贴院侧门肩，扇面与门枕同边，仍在原木厚内。横巷净口不缩。
    for x,d in ((1431,-1),(1443,1)):
        for q,face in ((-1,'north'),(1,'south')):
            jamb=2598+2*q
            b.fill(x+d,70,jamb,x+d,72,jamb,'spruce_trapdoor[open=true,facing='+face+']')
            # 扇背中带压住门肩，避免背后留出一格假站位。
            rail='south' if q<0 else 'north'
            b.set(x+d,71,jamb,'dark_oak_stairs[half=top,facing='+rail+']')
            # 肩下补基，东门北肩保留原砖底。
            if x==1431:
                b.fill(x-1,68,jamb+q,x+1,68,jamb+q,'cobblestone')
            elif q>0:
                b.fill(x-1,68,jamb+q,x,68,jamb+q,'cobblestone')

    # 东门里两道短折从墙身起，短折下补同宽墙脚。留圈笔的两块矮石。
    for z,end in ((2594,2598),(2603,2607)):
        b.fill(1443,68,z,1448,68,z,'cobblestone')
        b.fill(1448,68,z+1,1448,68,end,'cobblestone')
    # 与东院小横墙咬接。只在接缝两侧压石，保持东端原有绕行口。
    for z in (2613,2615):
        b.set(1443,68,z,'cobblestone')
        b.set(1443,69,z,'polished_andesite')
    b.set(1443,69,2614,'polished_andesite')

    # 三排西山错开，临巷空隙不接成穿堂。两山和后檐的散水与前檐齐地搭接。
    for z,l,r in ((2623,1447,1464),(2637,1448,1463),(2650,1447,1462)):
        b.fill(l,68,z-3,r,68,z-3,'cobblestone')
        b.fill(l,68,z-4,r,68,z-4,BRICK)
        for x,d in ((l,-1),(r,1)):
            b.fill(x,68,z-2,x,68,z+2,'cobblestone')
            b.fill(x+d,68,z-4,x+d,68,z+4,BRICK)
            # 硬山白灰面收到瓦下，原檩仍通到墙内皮。两头各出一格砖挑托住檐口。
            b.fill(x,75,z-2,x,75,z+2,PLASTER)
            b.fill(x,76,z-1,x,76,z+1,PLASTER)
            b.fill(x,77,z-1,x,77,z+1,BRICK)
            b.set(x,78,z,BRICK)
            for q,face in ((-1,'south'),(1,'north')):
                b.set(x,76,z+2*q,BRICK)
                b.set(x,75,z+4*q,BRICK)
                b.set(x,74,z+4*q,'stone_brick_stairs[half=top,facing='+face+']')
                b.set(x+d,68,z+4*q,'andesite')
    east_lane_returns147(s)


def east_lane_returns147(s):
    """东夹道。书00003892两小框朝院内凸出，样001-2只以墙身门线定位。"""
    # 以墙心间十二格比，向西院收二格，向清茶院收三格。以出枋和门内短披表达，
    # 不把图上短框当成两道落地横墙。门心、三格净口和原折扇照旧。
    b=s.b
    for wall,d,reach in ((1431,-1,2),(1443,1,3)):
        inner=wall+d*reach
        for t in (-1,1):
            jamb=2598+t*2
            edge=jamb+t
            # 门肩下原有草皮或横铺砖，改用通长毛石承砖肩。原过门铺地不抬高。
            b.fill(wall-1,68,edge,wall+1,68,edge,'andesite')
            b.set(wall,68,edge,'cobblestone')
            b.set(wall+d,68,jamb,PALE)
            b.set(wall-d,68,jamb,'polished_andesite')
            # 短托自院内转入门框，端挑在路面以上。南北两侧巷都不落柱。
            face='west' if d>0 else 'east'
            b.set(wall+2*d,72,jamb,'dark_oak_stairs[facing='+face+',half=top]')
            for j in range(2,reach+1):
                x=wall+j*d
                b.set(x,73,jamb,'dark_oak_log[axis=x]')
        if reach==3:
            b.fill(wall+2*d,74,2596,wall+2*d,74,2600,SLATE)
        b.fill(inner,73,2597,inner,73,2599,'spruce_log[axis=z]')
        b.fill(inner,74,2596,inner,74,2600,SLAB)
        for t in (-1,1):
            b.set(inner,72,2598+t,'spruce_stairs[half=top,facing='+('south' if t>0 else 'north')+']')
    # 画样下方短记仅现于西壁，晚图未证另有门。两面护脚分收，不跨中间三格。
    b.fill(1431,68,2625,1431,68,2631,'cobblestone')
    for z in (2626,2630):
        for x in (1430,1432):
            b.fill(x,68,z-1,x,68,z+1,'andesite')
            b.set(x,68,z,'polished_andesite')
            b.set(x,74,z,'deepslate_tile_stairs[facing='+('east' if x<1431 else 'west')+']')
        b.set(1431,69,z,BRICK)
        b.set(1431,70,z,BRICK)
        b.set(1431,75,z,'polished_deepslate_slab')


def east_lane_aprons(s):
    """东夹道内侧。道咸画样七座房，故宫书00003892与样1203核东院南口。
    仅整旧屋阶下及门墙收头。图中的院签不能逐排定位，院内不添井或新门。
    """
    b=s.b
    # 西院第二排压住了旧横道及其南折，台下改夯土垫层，东山外仍循原口。
    b.fill(1407,68,2596,1425,68,2600,'packed_mud')
    b.fill(1407,68,2601,1410,68,2603,'packed_mud')
    # 道咸宫门画样 588/106。依现有山墙和阶身铺一道墙脚与檐下散水。
    # 两侧以阶条石夹踏跺。下脚与院坪齐，明间当中仍两次半级入屋。
    def landing(x,X,z,L,R):
        b.fill(x,68,z,X,68,z,'cobblestone')
        b.fill(x,68,z+1,X,68,z+1,'andesite')
        b.fill(L,68,z,R,68,z+1,'polished_andesite')
        b.fill(L,68,z+2,R,68,z+2,STONE)
        for u in (L,R):
            b.set(u,69,z+1,'polished_andesite_stairs[facing=north]')
            b.set(u,68,z+2,'polished_andesite')
        for u in (x,X):
            b.set(u,68,z+1,BRICK)
    for z in (2580,2603,2624,2645):
        landing(1399,1425,z,1410,1414)
    for x,X,z,L in ((1447,1464,2626,1453),(1448,1463,2640,1454),(1447,1462,2653,1454)):
        landing(x,X,z,L,1457)
    # 西院东山来路绕到阶前，去掉斜出的旧路尾，收为五格宽的落脚处。
    b.fill(1407,68,2605,1409,68,2611,'grass_block')
    b.fill(1410,68,2607,1410,68,2611,'grass_block')
    b.fill(1410,68,2606,1414,68,2606,BRICK)
    b.fill(1410,68,2607,1414,68,2607,'andesite')

    # 东院北短墙搭巷壁，东头在画幅裁口附近，原墩止步，不补跨路纵墙。
    b.fill(1443,68,2614,1464,68,2614,'cobblestone')
    b.fill(1444,69,2614,1464,69,2614,'polished_andesite')
    for z in (2613,2615):
        b.fill(1444,68,z,1464,68,z,'andesite')
        b.set(1464,74,z,'deepslate_tile_stairs[facing='+('south' if z==2613 else 'north')+']')
    b.set(1464,75,2614,SLAB)
    b.set(1465,74,2614,SLAB)
    b.set(1465,68,2614,'polished_andesite')

    # 两图南墙小口均在东段。内向浅披下两扇背后落短柱，内肩顺南墙咬砌。
    # 门前原直口不变。将院内东西二格与南北三格转角铺齐，不改横巷。
    b.fill(1476,68,2655,1478,68,2656,BRICK)
    b.fill(1475,68,2662,1479,68,2662,STONE)
    for side in (-1,1):
        x=1477+2*side
        b.fill(x,68,2663,x,68,2665,'stone_bricks')
        b.set(x,69,2663,'polished_andesite')
        b.fill(x,70,2663,x,71,2663,FRAME)
        b.set(x,72,2663,'stripped_spruce_log')
        b.fill(x,73,2663,x,73,2665,'dark_oak_log[axis=z]')
        b.set(x+side,68,2664,'andesite')
        b.fill(x+side,69,2664,x+side,72,2664,BRICK)
        b.set(x+side,73,2664,'dark_oak_stairs[half=top,facing=south]')
        b.set(x+side,74,2664,SLATE)
        b.set(x,74,2662,SLAB)
    b.fill(1476,74,2662,1478,74,2662,SLAB)
    east_bent_yard_fittings(s)


def east_bent_yard_fittings(s):
    """样1203。隔巷两口各收向本院，南口向北。北三间不题署名。"""
    # 相对东院的西口，外框在巷内，东面原有收扇而末端未立框。
    # 依短折接内楣、托瓦。对面的东墙门保持低一格，只在巷面两楣角间接封檐木。
    for sign in (-1,1):
        v=222+2*sign
        s.put(205,69,v,'polished_andesite')
        s.f(205,70,v,205,72,v,'stripped_dark_oak_log')
        s.flat(204,v,205,v,'spruce_log[axis=x]',73)
        s.put(206,72,v,'spruce_stairs[half=top,facing=west]')
        s.put(192,72,v,'dark_oak_stairs[half=top,facing=west]')
        s.put(192,73,v,'spruce_log[axis=x]')
        s.put(191,73,v,BRICK)
        # 南口内披已在，按图内框短臂在北檐柱底收住，不在院外起第二门。
        x=210+3*sign
        s.put(x,69,341,'polished_andesite')
        s.f(x,70,341,x,72,341,'stripped_dark_oak_log')
        s.flat(x,341,x,342,'spruce_log[axis=z]',73)
        s.put(x,72,340,'spruce_stairs[half=top,facing=south]')
    s.flat(192,221,192,223,'dark_oak_log[axis=z]',73)
    s.flat(205,220,205,224,'dark_oak_log[axis=z]',73)
    s.flat(204,220,204,224,SLATE,74)
    s.flat(205,220,205,224,SLAB,74)
    s.flat(207,342,213,342,SLATE,74)
    s.flat(207,341,213,341,'dark_oak_log[axis=x]',73)
    # 压在墙中的三间，四缝与两翼短墙沿用。脊下通檩接进两山，内隔上悬横楣。
    # 窗记未见，仍依既有南窗加上棂。开扇方向、伏木和明间借道均推拟。
    s.flat(220,190,236,190,'spruce_log[axis=x]',75)
    for u in (219,225,231,237):
        if u in (225,231):
            s.put(u,75,190,'stripped_spruce_log')
            s.flat(u,189,u,192,'dark_oak_log[axis=z]',73)
        for v in (187,193):
            s.put(u,73,v,FRAME)
            if u in (225,231):
                s.put(u,73,v+(1 if v==187 else -1),'dark_oak_log[axis=z]')
            for j in (-1,1):
                if 219<u+j<237 and not 226<=u+j<=230:
                    s.put(u+j,73,v,'dark_oak_log[axis=x]')
    for middle in (222,234):
        for j in (-2,-1,1,2):
            s.put(middle+j,72,194,'oak_trapdoor[open=true,facing=south]')
        s.put(middle,73,194,'spruce_stairs[half=top,facing=north]')
        s.put(middle,74,194,'spruce_log[axis=z]')
    for v in (187,193):
        s.flat(226,v,230,v,'dark_oak_log[axis=x]',73)


def east_row_corner_apron(s):
    """样1704、样1203与故宫全图的独立纵屋。北山齐短排，南略出。"""
    # 原北阶面对实山，登阶后至东巷直落一格。只在台帮轮廓内收半步，不占巷。
    for x,z in ((51,13),(51,14),(51,26),(46,26)):
        s.put(x,69,z,'polished_andesite_slab')
    # 前后檐收至实山，四缝作挑头。中门沿原口，梢间窄窗上棂为推拟。
    for v in (15,18,22,25):
        for u,face in ((46,'east'),(52,'west')):
            s.put(u,73,v,'spruce_stairs[half=top,facing='+face+']')
    for v in (16,17,23,24):
        s.put(46,72,v,'oak_trapdoor[open=true,facing=west]')
    for v in (18,22):
        s.flat(48,v,50,v,'dark_oak_log[axis=x]',73)
        s.put(50,72,v,'stripped_spruce_log')
    s.put(47,73,14,'deepslate_tiles')


def east_forecourt_pool(s):
    """大宫门东外。样1203跨页缺口以吉美本、图89校形。卷首蓝面不与弓河凿通。"""
    b=s.b
    # 左右界由西、东两侧转曲控制。南岸在北墙退折处留陆唇，东南角按晚图收回。
    banks=((2609,1654,1770),(2610,1649,1776),(2612,1644,1781),
           (2616,1640,1785),(2622,1637,1789),(2631,1635,1791),
           (2650,1636,1792),(2667,1638,1792),(2680,1638,1791),
           (2696,1637,1791),(2707,1638,1790),(2716,1641,1789),
           (2723,1646,1786),(2726,1654,1784),(2727,1659,1782),
           (2728,1662,1780),(2730,1665,1776),(2731,1669,1769))
    wet=set()
    for (v,l,r),(end,L,R) in zip(banks,banks[1:]):
        for z in range(v,end):
            f=(z-v)/(end-v)
            x=round(l+(L-l)*f)
            u=round(r+(R-r)*f)
            b.water(x,z,u,z)
            wet.update((i,z) for i in range(x,u+1))
    # 只压岸唇三皮，湖床、泥砂及水深由合成器随离岸距离计算。未放水下墩。
    # 踏面单列控制，防止普通岸唇的泥块叠在踏石上。
    falls={z:min(i for i,j in wet if j==z) for v in (2643,2692) for z in range(v,v+3)}
    edge=wet.copy()
    fill=wet.copy()
    for step in (1,2,3):
        fringe={(x+i,z+j) for x,z in edge for i,j in ((1,0),(-1,0),(0,1),(0,-1))}
        fringe-=fill
        for x,z in sorted(fringe):
            if z in falls and 1<=falls[z]-x<=6:
                continue
            h=64+step
            b.land(x,z,x,z,h)
            seed=(x*17+z*11+x*z*3)%37
            if step==1 or seed<10:
                b.set(x,h,z,('gravel','gravel','clay','dirt','andesite','coarse_dirt','moss_block')[seed%7])
        fill.update(fringe)
        edge=fringe
    # 西岸缓坡上保留两处窄的碎石踏面。不据此命名码头，不向池中延长。
    for z in (2643,2692):
        for v in range(z,z+3):
            x=falls[v]
            for k in range(1,7):
                h=65+(k-1)//2
                b.land(x-k,v,x-k,v,h)
                b.set(x-k,h,v,'gravel' if k%3 else 'andesite')
                if not k%2:
                    b.set(x-k,h+1,v,'andesite_slab[type=bottom]' if (v+k)%3 else 'stone_slab[type=bottom]')

    # 单墙西北端挑出，傍池折回。样1203西门在下一断口，续段按书00005462收合。
    for x,z,u,v in ((1606,2744,1606,2829),(1606,2744,1658,2744),
                    (1658,2744,1658,2751),(1658,2751,1795,2751),
                    (1795,2751,1795,2829)):
        s.wall(x-s.x,z-s.z,u-s.x,v-s.z,h=4)
    for x,z,i,j in ((1606,2744,1,1),(1658,2744,-1,1),
                    (1658,2751,1,-1),(1795,2751,-1,1)):
        b.set(x,73,z,SLATE)
        b.set(x,73,z+j,SLATE)
        b.set(x+i,73,z,SLATE)
        b.set(x-i,73,z-j,SLAB)

    # 墙外两细线弯向北墙前。保留第一处断笔的素土横口。未证常水，按土带示形。
    road=set()
    for z in range(2748,2830):
        if not 2780<=z<=2785:
            road.update((x,z) for x in range(1589,1594))
    for x,z in ((1591,2748),(1592,2745),(1594,2742),(1596,2740),
                (1599,2738),(1602,2737),(1605,2736)):
        road.update((x+i,z+j) for i in range(-3,4) for j in range(-3,4) if i*i+j*j<=9)
    road.update((x,z) for x in range(1605,1639) for z in range(2734,2739))
    for x,z in sorted(road):
        side=any((x+i,z+j) not in road for i,j in ((1,0),(-1,0),(0,1),(0,-1)))
        k=(x*x+5*z+3*z*x)%19
        mat=('grass_block' if k<6 else 'gravel') if side else (
            'andesite' if k==2 else 'dirt' if k<6 else 'coarse_dirt')
        b.set(x,68,z,mat)

    _east_pond_returns144(b)


def _east_pond_returns144(b):
    """故宫书00005462对样1203。西门对第二道断笔，横界以南另从南面进。"""
    # 仍用池北段的墙身断面。墙心四邻连成一笔，帽瓦另包进退角，交点不留洞。
    # 院内高程交给原地势程序，仅墙根、路带及门口落地。
    wall=set()
    for z in range(2830,2844):
        wall.add((1606,z))
    wall.update((x,2843) for x in range(1606,1796))
    def join(points):
        for (x,z),(u,v) in zip(points,points[1:]):
            n=max(abs(u-x),abs(v-z))
            for i in range(n+1):
                yield (x+round(i*(u-x)/n),z+round(i*(v-z)/n))
    last=(1606,2843)
    for x,z in join(((1606,2843),(1609,2848),(1621,2870),(1632,2894),
                     (1636,2898),(1789,2898),(1795,2892),(1795,2830))):
        wall.add((last[0],z))
        wall.add((x,z))
        last=x,z
    for x,z in sorted(wall):
        b.set(x,68,z,BRICK)
        b.fill(x,69,z,x,70,z,'cobblestone')
        b.fill(x,71,z,x,72,z,PLASTER)
        b.set(x,73,z,SLATE)
        for dx,dz in ((-1,0),(1,0),(0,-1),(0,1)):
            a,c=x+dx,z+dz
            if (a,c) not in wall and c>=2830:
                b.set(a,73,c,SLAB)

    # 西、南、东外细双线随墙折回。东止于图上起笔，隔开更东的福园门赭路。
    # 尺度接旧带，弯处圆收。没有从池中引出明水的证据。
    strip=set()
    for x,z in join(((1591,2830),(1591,2840),(1593,2851),(1618,2897),
                     (1625,2905),(1632,2908),(1786,2908),(1796,2906),
                     (1803,2901),(1807,2893),(1807,2758))):
        strip.update((x+i,z+j) for i in range(-2,3) for j in range(-2,3)
                     if i*i+j*j<=6 and z+j>= (2830 if x<1595 else 2756))
    for x,z in sorted(strip):
        side=any((x+i,z+j) not in strip for i,j in ((1,0),(-1,0),(0,1),(0,-1)))
        k=(x*x+5*z+3*z*x)%19
        b.set(x,68,z,('grass_block' if k<6 else 'gravel') if side else
              ('andesite' if k==2 else 'dirt' if k<6 else 'coarse_dirt'))

    # 西门外断开细线，以素土地过口。南面两个小框按附墙门处理，门宽、扇、檐为推拟。
    for x in range(1589,1594):
        for z in range(2809,2818):
            b.set(x,68,z,'grass_block' if abs(z-2813)>2 else 'dirt')
    for cx,cz,west in ((1606,2813,True),(1674,2898,False),(1739,2898,False)):
        def course(t,r,y,h,mat):
            x,z=(cx-r,cz+t) if west else (cx+t,cz+r)
            b.fill(x,y,z,x,h,z,mat)
        # r 向院外。净口五格，山面不再外伸占道。
        for t in range(-2,3):
            for r in range(-3,13 if west else 8):
                course(t,r,68,68,STONE if abs(r)<=1 else
                       'dirt' if abs(t)==2 else 'coarse_dirt')
            course(t,0,69,72,'air')
        for t in (-3,3):
            for r in (-1,0,1):
                course(t,r,68,69,BRICK)
                course(t,r,70,72,RED if r==0 else WOOD)
            course(t,-2,68,68,STONE)
            course(t,-2,69,71,WOOD)
            course(t,-2,72,72,FRAME)
            course(t,2,68,69,STONE)
        for t in range(-5,6):
            course(t,0,73,73,FRAME+'[axis='+('z' if west else 'x')+']')
            for sign in (-1,1):
                if abs(t)<=4:
                    course(t,sign,73,73,WOOD)
                course(t,sign,74,74,SLATE)
                course(t,2*sign,74,74,SLAB)
            course(t,0,74,74,SLATE)
            course(t,0,75,75,SLATE if abs(t)==5 else SLAB)


def east_lane_four_rows(s):
    """588 图1，东夹道西侧四列横房。仅复原图中房格，库署和毁前使用未定。"""
    b=s.b
    # 图样以转角房后身和西巷墙为准，东西山都退。第二列山外留侧路接旧墙门。
    columns=(1399,1404,1409,1415,1420,1425)
    for z in (2576,2599,2620,2641):
        north,south=z-4,z+4
        b.fill(1399,69,north,1425,69,south,BRICK)
        b.fill(1400,69,north+1,1424,69,south-1,'polished_andesite')
        for x in (1399,1425):
            b.fill(x,70,north,x,71,south,BRICK)
            b.fill(x,72,north,x,75,south,PLASTER)
            for r in range(1,8):
                b.set(x,76,north+r,PLASTER)
                if 2<=r<=6:b.set(x,77,north+r,PLASTER)
            b.fill(x,78,z-1,x,78,z+1,FRAME)
        for x in columns:
            for v in (north,south):
                b.set(x,70,v,STONE)
                b.fill(x,71,v,x,74,v,FRAME)
            # 梁架照柱对排。断面与灰瓦硬山据相邻值房推拟，室内不排库架。
            b.fill(x,75,north-1,x,75,south+1,'dark_oak_log[axis=z]')
            for k in (-2,2):
                b.set(x,76,z+k,'stripped_spruce_log')
            b.fill(x,77,z-2,x,77,z+2,'spruce_log[axis=z]')
            b.set(x,78,z,'stripped_spruce_log')
        for v,h in ((north,75),(south,75),(z-2,77),(z+2,77),(z,79)):
            b.fill(1399,h,v,1425,h,v,'dark_oak_log[axis=x]')
        for a,c in zip(columns,columns[1:]):
            l,r=a+1,c-1
            b.fill(l,70,north,r,71,north,BRICK)
            b.fill(l,72,north,r,74,north,PLASTER)
            # 后墙只留高亮子，借光不借路。南面收扇留口，前后均未据图指定窗式。
            b.fill(l+1,73,north,r-1,73,north,GLASS)
            if a==1409:
                b.fill(l,69,south,r,69,south,STONE)
                b.fill(l,69,south+1,r,69,south+1,'smooth_stone_slab')
                b.fill(l,68,south+2,r,68,south+2,STONE)
                for i,f in ((l,'east'),(r,'west')):
                    b.fill(i,70,south,i,73,south,WOOD)
                    b.fill(i,70,south-1,i,73,south-1,'spruce_trapdoor[open=true,facing='+f+']')
                b.fill(l,74,south,r,74,south,'spruce_log[axis=x]')
            else:
                b.fill(l,70,south,r,70,south,BRICK)
                b.fill(l,71,south,r,71,south,'stripped_spruce_log[axis=x]')
                b.fill(l,72,south,r,73,south,GLASS)
                b.fill(l,74,south,r,74,south,WOOD)
                for i in (l,r):
                    b.fill(i,72,south,i,73,south,'stripped_spruce_log')
            for i in (l,r):
                b.set(i,74,south+1,'spruce_stairs[half=top,facing=north]')
        # 檐、坡瓦和脊，檩下悬空。两端包山瓦止于本列，不压巷墙或相邻朝房。
        for k,h in enumerate((79,79,78,77,77,76)):
            for v in ({z-k,z+k}):
                b.fill(1398,h,v,1426,h,v,SLAB if k in (1,3) else SLATE)
                for x in (1399,1425):
                    b.set(x,h,v,SLATE)
                    b.set(x,h+1,v,SLAB)
                if k in (1,3):
                    b.fill(1399,h-1,v,1425,h-1,v,SLATE)
        b.fill(1398,80,z,1426,80,z,'polished_deepslate_slab')
    # 侧门前直铺原止于院中。第二排坐落其上，只从山外顺旧口转折。
    b.fill(1426,68,2596,1429,68,2606,BRICK)
    b.fill(1412,68,2605,1428,68,2606,BRICK)


def river_waiting_room(s,q):
    """二宫门前五间。样001-2前排三门、后排三窗与明间踏跺。"""
    # 门外朝房的门窗作旁证。两侧次间借廊通行，踏跺只取正面一处。
    s.room(q*62,91,33,15,5,'w' if q>0 else 'e','service','juan',h=7,furniture=False)
    s.flat(q*71,87,q*71,95,'air',69)
    s.flat(q*55,75,q*58,107,'polished_andesite',69)
    s.flat(q*67,75,q*69,107,'polished_andesite',69)
    cols=(75,81,87,95,101,107)
    for u,v in ((55,58),(69,67)):
        for a,b in zip(cols,cols[1:]):
            s.f(q*u,70,a+1,q*u,73,b-1,'air')
            s.f(q*v,70,a+1,q*v,74,b-1,'spruce_planks')
            s.flat(q*v,a,q*v,b,'dark_oak_log[axis=z]',75)
            for z in (a,b):
                s.f(q*v,70,z,q*v,74,z,FRAME)
                s.put(q*u,70,z,STONE)
                s.flat(q*u,z,q*v,z,'dark_oak_log[axis=x]',75)
            if u==55 and 81<=a<101:
                # 面向中庭，次间收扇后净宽三格，明间五格。
                s.f(q*v,70,a+2,q*v,73,b-2,'air')
                for z in (a+1,b-1):
                    for x in (v,v+1):
                        s.f(q*x,70,z,q*x,71,z,WOOD)
                        s.f(q*x,72,z,q*x,73,z,'brown_stained_glass_pane')
                        s.put(q*x,74,z,'dark_oak_log[axis=x]')
            elif u==55 or 81<=a<101:
                s.f(q*v,71,a+1,q*v,73,b-1,GLASS)
                s.f(q*v,71,(a+b)//2,q*v,73,(a+b)//2,FRAME)
                s.flat(q*v,a+1,q*v,b-1,'dark_oak_log[axis=z]',74)
            else:
                s.flat(q*v,a+1,q*v,b-1,BRICK,70)
                s.f(q*v,71,a+1,q*v,73,b-1,PLASTER)
    # 两山外露梁头之间收砖，保留旧卷棚、通梁和原有柱网。
    for z in (75,107):
        for dx,y in ((-5,76),(5,76),(-4,77),(4,77),(-2,78),(2,78),(0,79)):
            s.put((62+dx)*q,y,z,SLATE)
    # 东西各有值候、递事需求。靠梢间窗置案和坐具，明间与两条廊的直路不占用。
    # 清茶、茶膳及办事处的记法有别，这里不按间题名。
    for v in (78,104):
        s.flat(59*q,v-1,59*q,v+1,'spruce_slab',70)
        s.flat(62*q,v-1,62*q,v+1,'dark_oak_slab[type=top]',70)
        for z,d in ((v-2,'north'),(v+2,'south')):
            s.put(62*q,70,z,'dark_oak_stairs[facing='+d+',half=top]')
        if (q==1)==(v==78):
            s.flat(62*q,v-1,62*q,v,'white_carpet',71)
            s.put(62*q,71,v+1,'spruce_slab')
        else:
            s.put(62*q,71,v,'flower_pot')
        s.flat(66*q,v-2,66*q,v+2,WOOD,70)
        s.flat(66*q,v-2,66*q,v+2,'spruce_slab',71)
    for v in (84,98):
        s.flat(65*q,v-1,65*q,v+1,'spruce_slab',70)
    # 图7明间有踏跺。台口与砖路相接，两边收条石。原台明与东西甬路保持原高。
    for i in (54,70):
        s.flat(i*q,75,i*q,107,'smooth_stone',69)
    for k in (-1,1):
        s.flat(53*q,91+4*k,54*q,91+4*k,PALE,69)
        s.put(53*q,70,91+4*k,'polished_diorite_slab')
        s.flat(49*q,91+3*k,52*q,91+3*k,'polished_andesite')
    # 样001-2明间一踏跺。出三格至庭，最外两列踏石接砖路，垂带随台口起落。
    s.flat(51*q,88,52*q,94,STONE)
    s.flat(53*q,88,53*q,94,'polished_diorite_stairs[facing='+('east' if q>0 else 'west')+']',69)
    for v in (87,95):
        s.flat(51*q,v,52*q,v,'polished_andesite')
        s.flat(51*q,v,52*q,v,'polished_diorite_slab',69)
        s.put(q*53,70,v,'air')
    # 乾隆绢本西朝房的柱、枋、槛墙取其相对色阶。东屋同色推配，门窗位置从晚样。
    for v,edge in ((75,74),(107,108)):
        s.f(q*56,70,v,q*68,71,v,BRICK)
        for u in (58,67):
            s.f(q*u,72,v,q*u,74,v,PLASTER)
        s.flat(54*q,edge,70*q,edge,STONE,69)
    for i in cols:
        s.f(q*55,71,i,q*55,73,i,'dark_prismarine')
        if i not in (75,107):
            s.f(q*58,71,i,q*58,73,i,'dark_prismarine')
    for a,b in zip(cols,cols[1:]):
        for u in (55,69):
            v=u+(1 if u==55 else -1)
            for i in (a,b):
                s.put(v*q,74,i,'spruce_log[axis=x]')
                s.put((u*2-v)*q,75,i,'dark_oak_stairs[facing='+('east' if (u==55)==(q>0) else 'west')+',half=top]')
            for i,d in ((a+1,'north'),(b-1,'south')):
                s.put(u*q,73,i,'spruce_stairs[facing='+d+',half=top]')
        s.flat(55*q,a+1,55*q,b-1,'cyan_terracotta',74)
        for i in (a,b):
            s.put(55*q,74,i,'dark_prismarine')
            s.put(55*q,75,i,'warped_planks')
        if 81<=a<101:
            # 中三间各四扇。两扇留在檐面，两扇沿边梃折进，明间仍留五列脚位。
            s.flat(58*q,a+1,58*q,b-1,'brown_stained_glass_pane',73)
            s.flat(58*q,a+2,58*q,b-2,STONE,69)
            for i,k,d in ((a+1,1,'south'),(b-1,-1,'north')):
                s.f(59*q,70,i,59*q,73,i,'air')
                for z,face in ((i,'east' if q>0 else 'west'),(i+k,d)):
                    leaf='[facing='+face+',open=true]'
                    s.put(58*q,70,z,'mangrove_trapdoor'+leaf)
                    s.f(58*q,71,z,58*q,72,z,'oak_trapdoor'+leaf)
                s.put(58*q,73,i,RED)
                s.put(58*q,74,i,'mangrove_log[axis=x]')
        u=(67 if 81<=a<101 else 58)*q
        s.flat(u,a+1,u,b-1,BRICK,70)
        s.f(u,71,(a+b)//2,u,73,(a+b)//2,RED)
        for i in range(a+1,b):
            if i!=(a+b)//2:
                s.put(u,73,i,'brown_stained_glass_pane')
        if a in (75,87,101):
            v=(a+b)//2
            s.flat(58*q,v,67*q,v,'spruce_log[axis=x]',75)
            s.put(63*q,74,v,'lantern[hanging=true]')
    # 两端各留一侧室。门所在的中三间互通，梢间向里退两小段木隔。
    # 图上可定开间，木隔长短依值候及通行需要推定。
    for v in (81,101):
        for u in (59,60,65,66):
            s.put(u*q,70,v,WOOD)
            s.f(u*q,71,v,u*q,73,v,FRAME if u in (60,65) else 'brown_stained_glass_pane')
        s.flat(59*q,v,66*q,v,'dark_oak_log[axis=x]',74)
        s.flat(61*q,v,64*q,v,'spruce_slab[type=top]',73)
    for v in (87,95):
        s.flat(58*q,v,67*q,v,'dark_oak_log[axis=x]',75)
        for u in (59,66):
            s.put(u*q,74,v,'spruce_log[axis=x]')


def inner_court_returns(s,q):
    """样001-2。内朝房后檐、转角北廊及两屋间的庭地，不改外朝房和门前御路。"""
    def strip(u,v,U,V,y,t):
        s.flat(q*u,v,q*U,V,t,y)

    # 西房南山。据绢本的浅壁、灰砖下碱、山尖横木。东面取同法，不另开山门。
    # 两檐口跟随原有卷棚，接山处用短枋收边，墙上不露屋内脊下的石块。
    for v in (75,107):
        strip(56,v,68,v,75,GREEN)
        strip(58,v,66,v,76,PLASTER)
        strip(59,v,65,v,77,'stripped_spruce_log[axis=x]')
        strip(61,v,63,v,78,PLASTER)
        for u in (56,57,67,68):
            s.put(q*u,75,v,'warped_planks' if u in (56,68) else GREEN)
        for u in (58,66):
            s.put(q*u,76,v,'dark_prismarine')
        for u in (60,64):
            s.put(q*u,77,v,'warped_planks')
        s.put(q*62,78,v,'stripped_spruce_log[axis=z]')

    # 转角房横翼山脚和纵翼南山。灰砖下碱、山尖浅壁参五间朝房，不把檐廊封成小间。
    # 两山都留原灰脊，檩端在墙线以上，院墙在后檐下接砖脚。
    for along in (False,True):
        def gable(a,b,h,t):
            if along:
                strip(125,56+a,125,56+b,h,t)
            else:
                strip(91+a,121,91+b,121,h,t)
        gable(-5,5,75,'dark_oak_log[axis='+('z' if along else 'x')+']')
        gable(-4,4,76,PLASTER)
        gable(-3,3,77,'stripped_spruce_log[axis='+('z' if along else 'x')+']')
        gable(-1,1,78,PLASTER)
        gable(0,0,78,'spruce_log[axis='+('x' if along else 'z')+']')
    s.put(q*94,70,122,BRICK)
    s.put(q*94,73,122,BRICK)
    # 横翼北檐前散水原至第四间，末间沿台脚接到山侧，贴墙收回。原两门踏道不移。
    strip(120,49,127,49,68,'andesite')
    strip(127,50,127,60,68,'andesite')
    s.put(q*126,70,61,BRICK)
    s.put(q*126,73,61,BRICK)
    # 图7背面三段各有三笔，端间无。保留实槛和彩玻璃借色，只取三梃四格的上部节奏。
    # 新梃贴在窗内侧，落在平槛上。门仍向中庭，后廊不加台阶或门洞。
    for a,b in ((81,87),(87,95),(95,101)):
        mid=(a+b)//2
        strip(67,a+1,67,b-1,70,'stripped_spruce_log[axis=z]')
        for z in range(a+1,b):
            if z!=mid:
                s.put(q*67,71,z,'brown_stained_glass_pane')
                s.put(q*67,73,z,GLASS)
        for z in (a+2,b-2):
            face='west' if q>0 else 'east'
            s.f(66*q,70,z,66*q,73,z,'spruce_trapdoor[open=true,facing='+face+']')
        strip(66,a,66,b,74,'stripped_spruce_log[axis=z]')
        for z in (a,b):
            strip(67,z,69,z,74,'dark_oak_log[axis=x]')

    # 台根贴一格砖散水。夹庭沿用旧地坪，方心为灰砖海墁的推配，保留树穴、甬路与原站承面。
    strip(71,74,71,108,68,BRICK)
    for v in (73,109):
        strip(54,v,71,v,68,BRICK)
    for v in range(74,109):
        for u in range(72,82):
            if u in (72,81) or v in (74,108):
                s.put(u*q,68,v,'polished_andesite')
            elif (u+2*(v//2))%5!=1:
                s.put(u*q,68,v,BRICK)

    # 图7同一廊连续折转。角间临庭两面各一短笔，原中梃偏在一侧。
    # 令每面两边亮子等宽，灰砖窗下墙和深色窗头随廊转角。北门、纵排门及门限一概不覆写。
    for horizontal in (True,False):
        def p(i,y,t):
            u,v=(89+i,54) if horizontal else (89,54+i)
            s.put(q*u,y,v,t)
        for i in range(1,7):
            p(i,70,BRICK)
            p(i,71,'brown_stained_glass_pane')
            p(i,72,GLASS)
            p(i,73,GLASS)
        # 角柱两侧各让出一格作抱框，其余五格中设一梃。两窗向内外均不侵占廊下。
        for h in (71,72,73):
            p(1,h,'stripped_spruce_log')
            p(4,h,'stripped_dark_oak_log')
        s.put(q*(90 if horizontal else 89),74,54 if horizontal else 55,'stripped_spruce_log')

    # 转角斜脊依相同坡深落在45度线上。斜向收至纵横脊相交处，内侧瓦沟不另起脊。
    # 外角只在平坡处补半级压瓦，脊面每格抬半级。不添吻兽。
    for i in range(6):
        u,v=85+i,50+i
        y=76+(i+1)//2
        s.put(q*u,y,v,'polished_deepslate')
        if i%2==0:
            s.put(q*u,y+1,v,'polished_deepslate_slab')
        for x,z in ((u+1,v),(u,v+1)):
            s.put(q*x,y,z,'polished_deepslate' if i%2==0 else 'polished_deepslate_slab')
    for k in range(1,6):
        u,v=91+k,56+k
        s.put(q*u,79-k//2,v,'deepslate_brick_slab' if k%2 else 'deepslate_bricks')
    # 两檐下部的梁端和角梁承在转角柱上。角柱两旁各留两格转身。
    for u,v in ((85,50),(86,51),(87,52),(88,53),(89,54)):
        s.put(q*u,75,v,'stripped_spruce_log')
    for u in (86,89):
        strip(u,50,u,51,74,'dark_oak_log[axis=z]')
    for v in (51,54):
        strip(85,v,86,v,74,'dark_oak_log[axis=x]')
    for x,z,d in ((87,51,'west' if q>0 else 'east'),(88,51,'east' if q>0 else 'west'),
                  (86,52,'north'),(86,53,'south')):
        s.put(q*x,73,z,'spruce_stairs[half=top,facing='+d+']')


def inner_offices(s,q):
    """样001-2。十二间纵排，转角一间，再横五间。前廊循柱网转向临河。"""
    def box(a,z,b,Z,y,h,t):
        s.f(q*a,y,z,q*b,h,Z,t)

    # 与夹道北墙共线的后檐不再保留穿堂。两列平台在角间相合。
    s.flat(86*q,44,141*q,46,BRICK)
    s.flat(97*q,47,119*q,51,'andesite')
    s.flat(82*q,45,84*q,118,'air',69)
    box(91,60,95,62,70,74,'air')
    box(96,60,125,60,74,74,'dark_oak_log[axis=x]')
    s.flat(82*q,45,84*q,118,BRICK)
    s.flat(83*q,45,86*q,46,BRICK)
    for u,v,U,V in ((86,51,96,121),(96,51,125,61)):
        box(u-1,v-1,U+1,V+1,69,69,'andesite')
        box(u,v,U,V,69,69,BRICK)
        box(u,v,U,V,75,75,'spruce_planks')
    box(86,51,88,121,69,69,'polished_andesite')
    box(86,51,125,53,69,69,'polished_andesite')
    for u,v,U,V in ((96,61,125,61),(96,61,96,121),(89,121,96,121),(125,54,125,61)):
        box(u,v,U,V,70,70,BRICK)
        box(u,v,U,V,71,74,PLASTER)

    def bay(a,b,door,cross=False):
        def run(i,j,y,h,t,k=0):
            if cross:
                box(i,51+k,j,51+k,y,h,t)
            else:
                box(86+k,i,86+k,j,y,h,t)
        # 图上柱列与装修线分离，廊中连续留两格。门扇贴墙内收。
        for i in (a,b):
            run(i,i,70,70,'polished_andesite')
            run(i,i,71,74,FRAME)
            run(i,i,70,74,FRAME,3)
        run(a,b,74,74,'dark_oak_log[axis='+('x' if cross else 'z')+']')
        run(a,b,74,74,WOOD,3)
        c=(a+b)//2
        if door:
            for k in (3,4):
                for i in (a+1,b-1):
                    run(i,i,70,73,'spruce_planks',k)
                    run(i,i,71,72,WOOD,k)
            f='south' if cross else ('east' if q>0 else 'west')
            run(a+2,b-2,69,69,'stone_brick_stairs[facing='+f+']',-2)
            if cross:
                run(a+2,b-2,68,68,BRICK,-3)
                run(a+2,b-2,68,68,BRICK,-4)
        else:
            run(a+1,b-1,70,70,WOOD,3)
            run(a+1,b-1,71,73,GLASS,3)
            run(c,c,71,73,'spruce_planks',3)
    # 转角间两面窗。只有角柱与内檐柱之间的方格作廊角。
    for cross,a,b in ((False,54,61),(True,89,96)):
        bay(a,b,False,cross)
    box(86,51,86,51,70,70,'polished_andesite')
    box(86,51,86,51,71,74,FRAME)
    box(86,51,89,51,74,74,'dark_oak_log[axis=x]')
    box(86,51,86,54,74,74,'dark_oak_log[axis=z]')
    for j in range(12):
        v=61+5*j
        bay(v,v+5,j%2==0)
        box(86,v,96,v,74,74,'dark_oak_log[axis=x]')
        if j and not j%2:
            box(90,v,95,v,70,73,'spruce_planks')
    for j in range(5):
        u=96+6*j
        bay(u,min(u+6,125),j in (0,2),True)
        box(u,51,u,61,74,74,'dark_oak_log[axis=z]')
    # 横翼第二、三间之间立板，角间另隔。两门户从北檐各入。
    box(108,55,108,60,70,73,'spruce_planks')
    # 屋面同外转角朝房的灰瓦做法。外角斜脊随两坡转折，内侧留窝角。
    for v in range(50,122):
        for u in range(85,126 if v<=62 else 98):
            d=abs(min(u-91,v-56))
            top=79-d//2
            end=v==121 or u==125
            box(u,v,u,v,75 if end else top-1,top-1,BRICK if end else SLATE)
            box(u,v,u,v,top,top,SLAB if d%2 else SLATE)
            if not d:
                s.put(u*q,80,v,'polished_deepslate_slab')
            elif u-91==v-56 and u<91:
                s.put(u*q,top,v,SLATE)
    # 案、凳、卷格作值候办公示意，不借家具种类给各间分署。
    def table(u,v,U,V,ink):
        box(u,v,U,V,71,71,'spruce_slab[type=top]')
        for i,j in ((u,v),(U,V)):
            box(i,j,i,j,70,70,FRAME)
            s.put(i*q,71,j,'spruce_planks')
        if ink:
            s.put(u*q,72,v,'dark_oak_slab')
            dx,dz=int(u<U),int(v<V)
            box(u+dx,v+dz,U-dx,V-dz,72,72,'white_carpet')
    for j in range(6):
        z=61+j*10
        if (j+q)%3==0:
            table(91,z+8,94,z+8,False)
            box(92,z+5,94,z+5,70,70,'spruce_slab')
        else:
            table(91,z+6,94,z+6,True)
            s.put(93*q,70,z+8,'dark_oak_slab')
        if j%2:
            for v in (z+1,z+4):
                box(95,v,95,v,70,73,FRAME)
            for h in (70,72):
                box(95,z+2,95,z+3,h,h,'spruce_planks')
            s.put(95*q,71,z+2,'bookshelf')
    for u in (99,111):
        table(u-2,59,u+2,59,u==99)
        box(u+5,56,u+7,56,70,70,'spruce_slab')
    table(123,56,123,59,True)
    s.put(q*121,70,58,'dark_oak_slab')
    # 横翼从角间向外数，首、三间有四格门线，二、四、五间只见短划。
    # 角间的两面仍是窗。屋内与纵排首组并用，廊下循柱列自由转向。
    box(96,55,96,60,70,73,WOOD)
    box(96,55,96,60,74,74,'dark_oak_log[axis=z]')
    for u in (96,108):
        for v in (55,60):
            box(u,v,u,v,70,73,FRAME)
        box(u,56,u,59,73,73,'spruce_planks')
    for u in (96,102,108,114,120,125):
        box(u,51,u,60,74,74,'dark_oak_log[axis=z]')
        box(u,50,u,50,74,74,'spruce_stairs[facing=south,half=top]')
    # 分室隔扇、门侧梃与望板分开。后檐朝夹道内院，不在墙上添通门。
    box(96,60,125,60,74,74,'dark_oak_log[axis=x]')
    box(96,61,125,61,74,74,'stripped_spruce_log[axis=x]')
    box(96,61,96,121,74,74,'stripped_spruce_log[axis=z]')
    for v in range(61,122,5):
        box(96,v,96,v,70,73,FRAME)
        box(96,v,96,v,70,70,BRICK)
        box(85,v,85,v,74,74,'spruce_stairs[facing='+('east' if q>0 else 'west')+',half=top]')
        box(97,v,97,v,74,74,'spruce_stairs[facing='+('west' if q>0 else 'east')+',half=top]')
    for u in (96,102,108,114,120,125):
        box(u,61,u,61,70,73,FRAME)
        box(u,61,u,61,70,70,BRICK)
        box(u,62,u,62,74,74,'spruce_stairs[facing=north,half=top]')
    for v in (61,71,81,91,101,111):
        for a,d in ((v+1,'south'),(v+4,'north')):
            for u in (89,90):
                box(u,a,u,a,70,70,WOOD)
                box(u,a,u,a,71,72,'spruce_trapdoor[facing='+d+',open=true]')
                box(u,a,u,a,73,73,'spruce_log[axis=x]')
        box(89,v+2,89,v+3,69,69,STONE)
        box(89,v+2,89,v+3,73,73,'brown_stained_glass_pane')
        box(86,v+2,89,v+2,74,74,'spruce_log[axis=x]')
        box(92,v+4,92,v+4,74,74,'spruce_log[axis=z]')
        box(92,v+4,92,v+4,73,73,'lantern[hanging=true]')
        for t in (v,v+5):
            box(86,t,86,t,71,73,'stripped_spruce_log')
            box(86,t+1,86,t+1,74,74,'spruce_stairs[facing=north,half=top]')
            box(86,t+4,86,t+4,74,74,'spruce_stairs[facing=south,half=top]')
    for u in (99,111):
        for a,d in ((u-2,'east' if q>0 else 'west'),(u+2,'west' if q>0 else 'east')):
            box(a,54,a,55,70,70,WOOD)
            box(a,54,a,55,71,72,'spruce_trapdoor[facing='+d+',open=true]')
            box(a,54,a,55,73,73,'spruce_log[axis=z]')
        box(u-1,54,u+1,54,73,73,'brown_stained_glass_pane')
        box(u-1,54,u+1,54,69,69,STONE)
        box(u,51,u,54,74,74,'spruce_log[axis=z]')
        box(u,57,u,57,74,74,'spruce_log[axis=x]')
        box(u,57,u,57,73,73,'lantern[hanging=true]')
    for u,U in ((89,96),(96,102),(102,108),(108,114),(114,120),(120,125)):
        for i,d in ((u+1,'west' if q>0 else 'east'),(U-1,'east' if q>0 else 'west')):
            box(i,51,i,51,73,73,'spruce_stairs[facing='+d+',half=top]')
        box(u,51,u,51,71,73,'stripped_spruce_log')
    # 内转角上露出交接梁，两条望板合成一个转折，不以板壁穿过游廊。
    box(86,51,96,51,74,74,'dark_oak_log[axis=x]')
    box(86,51,86,61,74,74,'dark_oak_log[axis=z]')
    for u,v in ((87,52),(88,53),(89,54)):
        box(u,v,u,v,74,74,'stripped_spruce_log')
    # 拐角收一组低格，门前坐具移到两旁窗下。
    box(91,55,94,55,70,70,WOOD)
    box(91,55,94,55,71,71,'spruce_slab')
    box(92,55,93,55,71,71,'spruce_planks')
    s.put(92*q,72,55,'light_gray_carpet')
    s.put(93*q,72,55,'dark_oak_slab')
    box(95,58,95,60,70,70,'dark_oak_slab')
    box(89,55,89,60,73,73,'brown_stained_glass_pane')


def west_hood_flatbeam181(s, x):
    """西罩门前单孔石平桥。569第25页记木面石承，1第27页核桥口。"""
    # 木面与原栏不动。以半格石板表示平承，沿岸压顶处作面接。
    # 梁腹距水面两格半。无中墩，两侧同高，不把中路旧券移来。
    s.flat(x-1, 28, x+1, 36, 'smooth_stone_slab[type=top]', 68)
    for u in (x-2, x+2):
        s.flat(u, 28, u, 36, 'polished_diorite_slab[type=top]', 68)
        s.flat(u, 28, u, 36, STONE, 69)
    # 岸内两皮接原岸石，端石、台阶和木板仍在原位。分层及石色推拟。
    for v in (27, 37):
        s.flat(x-2, v, x+2, v, 'polished_andesite', 66)
        s.flat(x-2, v, x+2, v, STONE, 67)


def side_crossings(s):
    """样001-2、569 第25页与图20。罩门外两座木铺面单孔石平桥另计。"""
    for q in (-1,1):
        # 两段短墙应与总墙的保留端贴合。收小挑檐，不跨出本段。
        u=189*q
        start,stop=(3,14) if q<0 else (0,22)
        s.wall(u,start,u,stop-3,h=6,main=True)
        s.f(u,69,stop-2,u,70,stop,'tuff')
        s.f(u,71,stop-2,u,74,stop,'red_terracotta')
        s.flat(u,stop-2,u,stop,SLATE,75)
        s.flat(u-q,stop-2,u-q,stop,SLAB,75)
        x=q*97
        # 左右门向南，北岸横向石子路与两门出路相交。旧横砖道保留。
        pebble(s,x-2,0,x+2,26)
        pebble(s,7*q,17,x,19)
        for j in (-3,3):
            s.flat(x+j,0,x+j,26,'polished_andesite')
        for v in (16,20):
            s.flat(7*q,v,94*q,v,'polished_andesite')
        # 《蓬壶春永》北岸横路接罩门前甬路，留通三格，青灰嵌边在转弯处收住。
        pebble(s,94*q,17,94*q,19)
        # 两桥各留三格行道，台肩在岸。西桥在这里补平承，东桥见 east_ruyi_approach。
        for v,direction in ((27,'south'),(37,'north')):
            s.f(x-2,69,v,x+2,70,v,'air')
            s.flat(x-2,v,x+2,v,PALE)
            s.flat(x-1,v,x+1,v,'stone_brick_stairs[facing='+direction+']',69)
            for j in (-2,2):
                s.put(x+j,69,v,'polished_andesite')
        s.flat(x-1,28,x+1,36,'spruce_planks',69)
        # 木面与踏步保留。按《蓬壶春永》木面桥两侧红栏及深色柱头配色。
        for j in (-2,2):
            s.flat(x+j,28,x+j,36,BRICK,69)
            s.flat(x+j,28,x+j,36,RAIL,70)
            for v in (27,32,37):
                s.put(x+j,70,v,RED)
                s.put(x+j,71,v,'polished_blackstone_slab')
        if q < 0:
            west_hood_flatbeam181(s, x)
        # 南桥口到内转角房北侧。远离弓形河弯再接东西交通。
        pebble(s,x-2,38,x+2,46)
        for v in (26,38):
            s.flat(x-2,v,x+2,v,STONE)
        s.flat(76*q,44,139*q,46,BRICK)
        s.flat(139*q,47,143*q,48,BRICK)
        s.mark('西罩门前平桥' if q<0 else '东罩门前平桥',x,44)


def service_table(s):
    """西河岸既有三间，局部取承盘、案与器架，未定其为膳房。"""
    for v in (51,55):
        s.flat(-183,v,-180,v,'spruce_slab[type=top]',71)
        for u in (-183,-180):
            s.put(u,70,v,FRAME)
            s.put(u,71,v,'spruce_planks')
    s.put(-183,72,51,'flower_pot')
    s.flat(-182,51,-181,51,'white_carpet',72)
    s.put(-180,72,51,'dark_oak_slab')
    s.put(-182,72,55,'spruce_slab')
    s.put(-181,72,55,'light_gray_carpet')
    s.put(-180,72,55,'flower_pot')
    s.put(-184,70,52,'water_cauldron[level=2]')
    s.put(-184,70,53,'cauldron')
    for v in (51,55):
        s.f(-168,70,v,-168,73,v,FRAME)
    for y in (70,72):
        s.flat(-168,52,-168,54,'spruce_planks' if y==70 else 'spruce_slab[type=top]',y)
    for v in (52,54):
        s.put(-168,71,v,'flower_pot')
    s.put(-168,71,53,'dark_oak_slab')
    s.put(-168,73,53,'spruce_slab')
    for u in (-173,-179):
        s.f(u,70,55,u,73,55,'stripped_spruce_log')


def service_hood(s,q):
    """样001-2两罩门。南面出罩，内侧短墙背门转折，西长东短。"""
    front=2 if q>0 else 1
    end=99 if q>0 else 101
    # 夹道北行过平桥，入门后东门向东出、西门向西出，旧门柱心不动。
    s.flat(q*95,-3,q*99,front,STONE)
    s.flat(q*95,-7,q*104,-4,BRICK)
    s.flat(q*(end+1),-12,q*104,-8,BRICK)
    s.flat(q*99,-13,q*104,-10,BRICK)
    s.flat(q*95,-6,q*100,-5,STONE)
    for u in (94,100):
        a=q*u
        s.flat(a,-3,a,front+1,'polished_andesite')
        s.flat(a,-3,a,front,STONE,69)
        s.f(a,70,front,a,74,front,RED)
        s.put(a,69,front+1,'smooth_stone_slab')
        s.flat(a,-3,a,front,'mangrove_log[axis=z]',74)
        # 绢本西罩门两侧砌矮墙，朱木压顶。蓬壶春永亦见两侧灰白槛墙。
        # 按样001-2墙上的门线，把开扇收到内沿，四个边柱间仍见天光。
        s.flat(a,-2,a,front-1,BRICK,69)
        s.flat(a,-2,a,front-1,'mangrove_slab',70)
        leaf=a+(q if u==94 else -q)
        direction='east' if leaf>a else 'west'
        for v in (-3,-2):
            s.f(leaf,69,v,leaf,73,v,'mangrove_trapdoor[facing='+direction+',open=true]')
    s.flat(q*94,front,q*100,front,'stripped_mangrove_log[axis=x]',74)
    s.flat(q*94,-3,q*100,-3,'mangrove_log[axis=x]',74)
    # 原门墙瓦帽处收成一进两坡。灰瓦脊和进深据画样比例折算。
    s.f(q*93,75,-5,q*101,77,-1,'air')
    for v in (-3,front):
        s.flat(q*94,v,q*100,v,'dark_oak_log[axis=x]',75)
    for u in (94,100):
        s.flat(q*u,-3,q*u,front,'mangrove_planks',75)
        s.flat(q*u,-2,q*u,front-1,'mangrove_log[axis=z]',76)
    for v in range(-4,front+2):
        d=min(v+4,front+1-v)
        if d<=1:
            mat=SLAB if d==0 else SLATE
            s.flat(q*93,v,q*101,v,mat,76)
        else:
            s.flat(q*94,v,q*100,v,'spruce_log[axis=x]',76)
            s.flat(q*93,v,q*101,v,SLATE if d==3 else SLAB,77)
            if v==-1:
                s.flat(q*93,v,q*101,v,'polished_deepslate_slab',78)
    for a in (94,97,100):
        s.put(q*a,75,front+1,'mangrove_stairs[half=top,facing=north]')
        s.put(q*a,75,-4,'mangrove_stairs[half=top,facing=south]')
    # 横折线读作有顶短墙。东西两端墨头不同，不接到旁房，也不封死北行。
    for a,v,b,V in ((94,-4,94,-8),(94,-8,end,-8)):
        s.flat(q*a,v,q*b,V,BRICK)
        s.f(q*a,69,v,q*b,70,V,BRICK)
        s.f(q*a,71,v,q*b,73,V,PLASTER)
        s.flat(q*a,v,q*b,V,SLATE,74)
        s.flat(q*a,v,q*b,V,SLAB,75)
    for u in (94,end):
        s.f(q*u,70,-8,q*u,73,-8,BRICK)
    for v in (-7,-9):
        s.flat(q*94,v,q*end,v,SLAB,74)
    for u in (93,95):
        s.flat(q*u,-7,q*u,-4,SLAB,74)
    s.flat(q*94,-7,q*94,-4,SLATE,74)


def service_side_rooms(s,q):
    """弓河南岸三间的两道隔缝。明间通前后，次间由中缝相通，器具仅示周转。"""
    s=south_bank_room(s,q)
    # 样001-2，岸线到三间北檐的空地，东宽西窄。保留水沿、原下岸踏步与明间踏道。
    # 东补齐原地形凹入的两肩，西只沿阶前做窄条。石面材质与分缝取意。
    for lo,hi in ((167,173),(179,185)):
        if q>0:
            s.flat(lo,40,hi,40,'grass_block')
            s.flat(lo,41,hi,43,'andesite')
            s.flat(lo,41,hi,41,'polished_andesite')
            s.flat(lo,46,hi,46,STONE)
        else:
            s.flat(-hi,44,-lo,45,BRICK)
            s.flat(-hi,46,-lo,46,STONE)
    # 原柱心每六格一间。分缝按北面墨线退至廊后，保留柱外通廊。
    for u in (173,179):
        a=q*u
        for v in (51,55):
            s.put(a,70,v,'polished_andesite')
            s.f(a,71,v,a,73,v,'stripped_spruce_log')
        s.flat(a,52,a,54,WOOD,69)
        s.flat(a,52,a,54,'spruce_log[axis=z]',73)
    for v in (50,56):
        s.flat(q*175,v,q*177,v,STONE,69)
        s.flat(q*175,v,q*177,v,'mangrove_log[axis=x]',73)
    # 后槛的窄亮子、檐下挂枋与踏步旁的垂带。院墙止于山墙，不从背墙开向夹道。
    for u in (170,182):
        # 前后槛口按短墨点对中，后槛仍取高窗。窗下槛与北廊两翼短撑为示意。
        s.flat(q*(u-1),56,q*(u+1),56,'stripped_spruce_log[axis=x]',71)
        for d in (-1,1):
            s.put(q*(u+2*d),71,56,FRAME)
            s.put(q*(u+2*d),73,48,'spruce_stairs[half=top,facing='+('west' if q*d<0 else 'east')+']')
        s.flat(q*(u-2),56,q*(u+2),56,WOOD,72)
        for t in (-1,1):
            s.put(q*(u+t),72,56,GLASS)
    for u in (167,173,179,185):
        s.put(q*u,73,57,'spruce_stairs[half=top,facing=north]')
        s.put(q*u,73,49,'spruce_stairs[half=top,facing=north]')
    for u in (173,179):
        s.put(q*u,69,58,'smooth_stone_slab')
        s.put(q*u,69,46,'smooth_stone_slab')
    s.flat(q*174,59,q*178,60,STONE)
    if q>0:
        # 东三间院前横巷与东侧干岸相差一格。只在坎南踏实两格踏步，不动水沿。
        # 从原下岸站位西行至旧踏步前。留一级平地，防止自然土坎盖住阶脚。
        s.flat(187,41,192,41,'andesite',67)
        s.flat(187,41,192,41,'air',68)
        s.flat(187,42,188,42,'andesite',67)
        s.flat(187,42,188,42,'air',68)
        s.flat(187,43,188,43,'andesite',67)
        s.flat(187,43,188,43,'stone_brick_stairs[facing=south]')
        # 东三间下岸，折北再接三格干岸。顺原落脚地接到干岸，避开河沿。
        s.b.land(s.x+191,s.z+38,s.x+192,s.z+40,67)
        s.flat(191,38,192,40,'andesite',67)
        s.flat(191,38,192,40,'air',68)
        s.flat(178,44,188,45,'andesite')
        s.flat(178,44,188,45,'air',69)
        # 东院西旁另有门。门内回身向东可至后阶。西院东山后只有短墙。
        for u in (161,165):
            s.put(u,69,47,'smooth_stone_slab')
            s.put(u,69,49,STONE)
            s.put(u,73,47,'spruce_stairs[half=top,facing=south]')
            # 门座在横墙内侧。靠院立半披护口，门内让开落脚，两山旁不另穿门。
            s.f(u,70,49,u,72,49,FRAME)
            s.put(u,73,49,'spruce_stairs[facing=north,half=top]')
        s.flat(161,49,165,49,'spruce_log[axis=x]',74)
        s.flat(161,49,165,49,SLATE,75)
        s.flat(161,50,165,50,SLAB,75)
        s.flat(162,49,164,49,STONE)
        s.flat(162,50,164,58,STONE)
        s.flat(162,59,173,60,STONE)
        # 西次间留坐具，靠东山木格内添一只浅盘，案下收板箱。
        s.flat(169,55,170,55,'stripped_spruce_log[axis=x]',70)
        s.put(184,71,53,'smooth_quartz_slab')
        s.put(184,73,54,'spruce_slab')
    else:
        # 西端缸旁砌小承台，釜下不点火。用房名与灶式均未见题记。
        # 北案转至山墙，不在缸和案腿后留一格封闭窄缝。
        s.put(-184,70,51,BRICK)
        s.put(-184,71,51,STONE)
        s.put(-184,70,54,'polished_blackstone_stairs[facing=west,half=top]')
        s.put(-184,71,54,'cauldron')
        s.put(-184,70,55,BRICK)
        s.put(-184,71,55,STONE)
        s.put(-184,72,55,'smooth_quartz_slab')
        s.flat(-182,51,-181,51,'stripped_spruce_log[axis=x]',70)
        s.flat(-184,52,-183,54,'polished_andesite',69)


def service_courts(s):
    """东夹道横屋背面及西院墙脚。图上无门处不通院，散水、案柜据使用推补。"""
    # 样001-2两处成对深墨仅用来择高窗的位置。余间不再排满同式玻璃窗。
    # 台下横道在北口外通至两山，院北墙连贯，与临河三间有墙相隔。
    for a,b in ((148,152),(152,155),(155,159),(159,162),(162,166),
                (173,178),(178,182),(182,186),(186,190)):
        s.f(a+1,71,70,b-1,73,70,PLASTER)
        s.flat(a+1,70,b-1,70,'spruce_log[axis=x]',74)
        if a in (148,182):
            s.flat(a+1,70,b-1,70,'dark_oak_log[axis=x]',72)
            s.flat(a+1,70,b-1,70,GLASS,73)
            s.put(a+2,73,70,'stripped_spruce_log')
        for u in (a,b):
            s.put(u,74,69,'spruce_stairs[half=top,facing=south]')
    for u in (166,172):
        s.put(u,69,69,STONE)
        s.put(u,69,68,'smooth_stone_slab')
    s.flat(168,70,170,70,STONE,69)
    s.flat(167,70,171,70,'dark_oak_log[axis=x]',74)
    # 北侧是狭长后院。沿屋檐和隔墙各收一线，主墙、门间均不另凿小口。
    s.flat(148,69,190,69,'polished_andesite')
    s.flat(149,68,189,68,BRICK)
    s.flat(149,67,189,67,BRICK)
    s.flat(167,66,171,68,STONE)
    s.flat(148,62,190,62,'andesite')
    for a in (148,190):
        s.flat(a,63,a,68,'andesite')
    # 依已有长案收放器用，中段留出案下空间。底柜按木板折算，均不用储物实体。
    for a,b in ((150,151),(157,158),(162,162),(181,182)):
        s.flat(a,71,b,71,'stripped_spruce_log[axis=x]',70)
    for u in (180,183):
        s.f(u,72,71,u,74,71,FRAME)
    s.flat(181,71,182,71,'spruce_slab[type=top]',73)
    s.put(181,72,71,'flower_pot')
    s.put(182,72,71,'smooth_quartz_slab')
    s.put(181,74,71,'spruce_slab')
    s.put(151,72,71,'dark_oak_slab')
    s.put(151,71,71,'spruce_planks')
    for u in (157,163):
        s.put(u,74,71,'spruce_stairs[half=top,facing=north]')
    tea_recess(s)
    # 西夹道东侧“膳房”只据签名定院。沿朝房后檐接两面散水，中间不添屋。
    s.flat(-126,63,-98,63,'polished_andesite')
    s.flat(-98,64,-98,122,'polished_andesite')
    s.flat(-127,64,-99,64,'andesite')
    s.flat(-99,65,-99,122,'andesite')
    s.flat(-120,104,-114,108,BRICK)
    s.flat(-118,105,-116,107,STONE)
    s.flat(-114,105,-100,107,BRICK)
    # 清茶院西侧折入的短路，留柱间和门边净空。
    s.flat(153,96,157,98,STONE)
    s.flat(158,96,159,98,BRICK)
    # 顺新踏步收接原来横道。门前短铺取阶宽，材质与边线均为推拟。
    s.flat(162,79,164,81,BRICK)
    s.flat(160,88,163,91,STONE)
    s.flat(160,98,163,101,BRICK)


def tea_service_route(s):
    for q in (-1,1):
        service_side_rooms(s,q)
        service_hood(s,q)
    service_courts(s)
    lane_wall_crowns(s)
    east_ruyi_approach(s)
    west_lane_joinery(s)


def west_lane_joinery(s):
    "大宫门西夹道。样001-2取三间分线、山墙短折、南门西耳与北门两肩，木件开合及铺面推拟。"
    b=s.b
    # 北墙后三间。贴既有进深柱缝收扇，留中线和南北两个正口，不向前廊扩间。
    for x in (1120,1126):
        for z,leaf,brace in ((2556,'south','north'),(2558,'north','south')):
            b.set(x,70,z,'dark_oak_trapdoor[facing='+leaf+',open=true]')
            b.set(x,71,z,'oak_trapdoor[facing='+leaf+',open=true]')
            b.set(x,72,z,'dark_oak_stairs[half=top,facing='+brace+']')
        b.set(x,72,2557,'spruce_slab[type=top]')
    # 东山接南横墙，老斜托改满木穿头。墙脊只随原短垣折回，前檐和河岸不动。
    b.set(1132,73,2561,'dark_oak_log[axis=z]')
    b.fill(1132,75,2562,1132,75,2565,'deepslate_tile_slab')
    for x in (1131,1133):
        b.set(x,75,2565,'deepslate_tile_slab')
    # 西夹道北口。两条靠墙窄地仍为盲端，按两山滴水与垣根分铺，原高不动。
    for x,dx,side in ((1149,1,'west'),(1161,-1,'east')):
        b.fill(x+dx,68,2566,x+dx,68,2572,'gravel')
        b.fill(x+2*dx,68,2566,x+2*dx,68,2572,'andesite')
        b.set(x+dx,75,2565,'deepslate_tile_slab')
        b.fill(x,75,2565,x,75,2566,'deepslate_tile_slab')
        b.set(x+4*dx,73,2568,'spruce_stairs[half=top,facing='+side+']')
        b.set(x+4*dx,75,2568,'dark_oak_planks')
    b.fill(1153,74,2568,1157,74,2568,'dark_oak_log[axis=x]')
    # 南口西耳南端的小折。就原低台收短背，保留进耳的口，东耳不镜造。
    b.set(1150,71,2666,'dark_oak_trapdoor[facing=north,open=true]')
    b.set(1150,72,2666,'oak_trapdoor[facing=north,open=true]')
    b.set(1151,73,2666,'spruce_stairs[facing=west,half=top]')


def east_ruyi_approach(s):
    """样001-2东端至清茶院，样1203核门名。仅整既有东桥与陆路，不另跨水。"""
    # 东如意门的石枕在后铺横路之下，罩内两道穿枋也被顺枋盖去。北返接齐墙帽。
    s.flat(188,7,193,9,'polished_andesite')
    s.flat(189,7,189,9,STONE)
    for v in (6,10):
        s.flat(189,v,191,v,'stripped_spruce_log[axis=x]',73)
        s.put(192,73,v,'dark_oak_stairs[half=top,facing=west]')
    s.flat(189,1,193,1,SLATE,75)

    # 569页25记左右门前单孔石平桥上铺木板。东罩门旧木面下补石梁层。
    # 石边与两岸台肩同高。腹薄边厚仅为示意，水上至少留两格，桥下不添墩。
    s.flat(95,28,99,36,'smooth_stone_slab[type=top]',68)
    for u in (95,99):
        s.flat(u,28,u,36,PALE)
    for v in (27,37):
        s.flat(95,v,99,v,'polished_andesite',66)
        s.flat(95,v,99,v,STONE,67)

    # 桥南沿岸向东至夹道北门正轴。保留岸后低带，仅在三格通行面内随坡下上。
    # 给低带锁回原地面 67。若只锁三格，自动整地会把两旁各抬一格，反截东西低路。
    # 该标记还会取消近岸的零散露石，故照原格留住原有两道石色。无新驳岸或水线。
    s.b.land(s.x+101,s.z+40,s.x+165,s.z+42,67)
    stones = dict(t='tuff', s='stone', a='andesite', c='cobblestone',
                  g='mossy_cobblestone', m='moss_block')
    for v, row in (
        (40, 'mggcttaasgsctcstgtttccssmsatcsgaataatataactcsttmssattsaamtgsamtcm'),
        (41, 'ttcacasassssaatgsctmsmastctacsscmaasssscsasgstgasataacamcttsssasm'),
    ):
        for u, key in enumerate(row,101):
            if not 140 <= u <= 142:
                s.put(u,67,v,stones[key])
    s.flat(140,40,142,42,'andesite',67)
    for v,d in ((40,'north'),(42,'south')):
        s.flat(140,v,142,v,'stone_brick_stairs[facing='+d+']')
    for v in (39,43):
        s.flat(140,v,142,v,'polished_andesite')

    # 清茶院门。错口横街后铺，门枕间留一整道石，东西仍走原门。
    # 两道短折在夹墙处咬住墙脚，在灰瓦下接脊，不封墙头间的三格。
    s.flat(145,93,148,95,STONE)
    s.flat(147,93,147,95,'polished_andesite')
    for v in (90,99):
        s.put(147,69,v,'polished_andesite')
        s.put(147,70,v,BRICK)
        s.put(147,75,v,SLAB)


def lane_wall_crowns(s):
    # 样001-2两院四角及门垣。两向墙相遇处，后铺的檐瓦不能吃掉先铺的脊。
    # 只合墙心，保留两侧挑檐、门洞和西南回墙的错位。
    for q in (-1,1):
        for v in (62,160):
            s.put(q*191,74,v,SLATE)
        for u in (134,136,146,148):
            s.put(q*u,74,61,SLATE)
    for u in (-148,-134):
        s.put(u,74,161,SLATE)


def tea_turn(s):
    """样001-2。夹道东壁一门，墙内两短折皆向南，错口可由西向东绕进。"""
    # 北口西来，折向南走三格，从两道短墙之间向东出。
    s.flat(144,91,151,95,BRICK)
    s.flat(149,95,159,98,BRICK)
    s.flat(154,91,164,93,BRICK)
    s.flat(154,94,157,95,BRICK)
    s.flat(148,96,149,98,BRICK)
    s.flat(147,93,151,95,STONE)
    s.flat(149,96,151,98,STONE)
    s.flat(152,96,157,98,STONE)
    for v,end in ((90,95),(99,103)):
        for x,z,X,Z in ((148,v,152,v),(152,v,152,end)):
            s.f(x,69,z,X,70,Z,BRICK)
            s.f(x,71,z,X,73,Z,PLASTER)
            s.flat(x,z,X,Z,SLATE,74)
            s.flat(x,z,X,Z,SLAB,75)
        s.f(152,69,end,152,73,end,BRICK)
        s.flat(151,v+1,151,end,SLAB,74)
        s.flat(153,v,153,end,SLAB,74)
        s.flat(149,v-1,151,v-1,SLAB,74)

    # 折墙的横段各约五格，南下收头一长一短。墙根压石，与入门横街接合。
    for start,end in ((90,95),(99,103)):
        s.flat(148,start,152,start,'polished_andesite',69)
        s.flat(152,start,152,end,'polished_andesite',69)
        s.flat(153,start,153,end,'andesite')
        s.flat(151,start+1,151,end,STONE)
        s.put(152,70,end,'andesite')
        s.put(152,73,end,'polished_andesite')
        s.put(152,74,end+1,SLAB)
        s.put(151,74,end,'deepslate_tile_stairs[facing=east,half=bottom]')
        s.put(153,74,end,'deepslate_tile_stairs[facing=west,half=bottom]')
    s.flat(148,98,151,98,'polished_andesite')
    s.flat(149,97,154,97,BRICK)
    # 北面沿墙，东面南转。两道墙头之间仅此三格通过。
    s.flat(150,94,150,97,BRICK)
    s.flat(145,94,150,94,BRICK)

    # 样001-2东院。南折横段背面近墙根有一小圈线，取约二格宽、一格深的低脚。
    # 两次刊图均无可认的用途签。保留三格错口，不把圈线套成井栏或火座。
    s.flat(148,100,150,100,'andesite')
    s.flat(148,100,149,100,'polished_andesite_slab',69)
    # 两个转角仍各向南收。横段南檐和纵段西檐共用内角一格，墙顶不封过道。
    for v in (90,99):
        s.flat(149,v+1,150,v+1,SLAB,74)
        s.put(152,74,v-1,SLAB)
        s.put(153,74,v-1,SLAB)
        s.put(152,75,v,'deepslate_tiles')
        s.put(152,75,v+1,'deepslate_tile_stairs[facing=north,half=bottom]')
        s.put(151,75,v,'deepslate_tile_stairs[facing=east,half=bottom]')


def lane_wicket(s,q,a,v):
    """样001-2夹道两侧横门。框内净三格，门扇折入院里。"""
    u=q*a
    d=q if a==147 else -q
    # 旧墙门石铺覆至两边门枕下，过门仍净三格。
    s.flat(u-2,v-2,u+2,v+2,STONE)
    s.f(u,69,v-1,u,72,v+1,'air')
    for t in (-1,1):
        edge=v+2*t
        s.f(u,69,edge,u,72,edge,FRAME)
        s.f(u,69,edge+t,u,72,edge+t,BRICK)
        s.f(u+d,69,edge,u+d,72,edge,WOOD)
        s.f(u,69,edge,u+d,69,edge,PALE)
        s.put(u-d,71,edge,'dark_oak_button[face=wall,facing='+('west' if d>0 else 'east')+']')
    # 侧门收在巷墙内，短挑檐不与丁字房或院内两道短折相交。
    s.flat(u,v-3,u,v+3,'dark_oak_log[axis=z]',73)
    s.flat(u+d,v-2,u+d,v+2,'spruce_log[axis=z]',73)
    s.flat(u,v-3,u,v+3,BRICK,74)
    s.flat(u,v-3,u,v+3,SLATE,75)
    s.flat(u,v-2,u,v+2,SLAB,76)
    # 横门落在墙身，肩进出一格。折扇贴院里，门前浅枕不侵三格净口。
    toward='east' if d>0 else 'west'
    for k in (-1,1):
        t=v+2*k
        s.put(u-d,69,t,'polished_andesite')
        s.put(u-d,70,t,'polished_andesite_stairs[facing='+toward+']')
        s.put(u-d,72,t,'dark_oak_stairs[half=top,facing='+toward+']')
        s.put(u+d,71,t,'stripped_spruce_log')
        s.put(u-d,73,v+k,'dark_oak_slab[type=top]')
        s.flat(u-1,t,u+1,t,'dark_oak_log[axis=x]',73)
        for x in (u-1,u+1):
            s.put(x,69,t+k,'polished_andesite')
            s.f(x,70,t+k,x,72,t+k,BRICK)
            s.put(x,73,t+k,'dark_oak_log[axis=x]')
    for side in (-1,1):
        x=u+side
        face='west' if side>0 else 'east'
        s.flat(x,v-3,x,v+3,'spruce_log[axis=z]',74)
        s.flat(x,v-3,x,v+3,'deepslate_tile_stairs[facing='+face+']',75)
        # 出檐至门框两端为止，避开东院原有折墙。
        s.flat(u+2*side,v-2,u+2*side,v+2,SLAB,74)


def east_lane_pier_pair(s):
    # 588 图1西墙南段两处深笔，三、四排房之间。样1203未见通口，仍留原墙。
    for v in (122,126):
        for x in (134,136):
            s.put(x,69,v,'polished_andesite')
            s.f(x,70,v,x,72,v,BRICK)
            s.put(x,73,v,'polished_andesite')
            s.put(x,74,v,SLAB)
        s.put(135,73,v,'polished_andesite')
        s.put(135,74,v,SLATE)
        s.put(135,75,v,SLAB)


def service_gate_cap(s,x,a,b,r,frame):
    """小式门座前后檩压在山墙上，深浅分别起坡，屋面不伸入侧屋。"""
    rail='dark_oak_log[axis=x]'
    for v in range(a-1,b+2):
        rise=min(v-a+1,b+1-v)
        top=75+rise//2
        # 石墙两梢止瓦。半格分层，奇数进深用两列顶瓦收圆。
        s.flat(x-r-1,v,x+r+1,v,SLATE if rise%2 else SLAB,top)
        if rise>=2:
            s.flat(x-r-1,v,x+r+1,v,SLATE,top-1)
        if a<=v<=b:
            for u in (x-r,x+r):
                if top>75:s.f(u,75,v,u,top-1,v,BRICK)
                s.put(u,74,v,'spruce_log[axis=z]')
            if rise in (2,4):
                s.flat(x-r+1,v,x+r-1,v,rail,top-1)
    for side in (-1,1):
        z=a if side<0 else b
        s.flat(x-r,z,x+r,z,rail,74)
        for j in range(-r,r+1):
            face='south' if side<0 else 'north'
            s.put(x+j,74,z+side,'spruce_stairs[facing='+face+',half=top]' if j in frame else 'spruce_slab[type=top]')
    for j in frame:
        s.flat(x+j,a,x+j,b,'spruce_log[axis=z]',74)
    for v in (a,b):
        s.flat(x-2,v,x+2,v,rail,73)


def service_gate_opening(s,x,v):
    """门扇收在开口两侧。中路净宽三格，门枕外收。"""
    s.flat(x-2,v-1,x+2,v+2,STONE)
    s.flat(x-1,v,x+1,v,'polished_andesite')
    for j in (-2,2):
        u=x+j
        s.f(u,69,v,u,72,v+1,WOOD)
        s.put(u,69,v,PALE)
        s.put(u,69,v+1,BRICK)
        s.put(u,71,v-1,'dark_oak_button[face=wall,facing=north]')
        s.put(u,71,v+2,'dark_oak_button[face=wall,facing=south]')
        s.put(u,69,v-1,'polished_andesite_slab')
        s.put(u,69,v+2,'polished_andesite_slab')
        s.flat(u,v,u,v+1,'dark_oak_log[axis=z]',73)
    s.flat(x-2,v,x+2,v,'dark_oak_log[axis=x]',73)


def service_gate_cap(s,x,a,b,r,frame):
    """小式门座前后檩压在山墙上，深浅分别起坡，屋面不伸入侧屋。"""
    rail='dark_oak_log[axis=x]'
    for v in range(a-1,b+2):
        rise=min(v-a+1,b+1-v)
        top=75+rise//2
        # 石墙两梢止瓦。半格分层，奇数进深用两列顶瓦收圆。
        s.flat(x-r-1,v,x+r+1,v,SLATE if rise%2 else SLAB,top)
        if rise>=2:
            s.flat(x-r-1,v,x+r+1,v,SLATE,top-1)
        if a<=v<=b:
            for u in (x-r,x+r):
                if top>75:s.f(u,75,v,u,top-1,v,BRICK)
                s.put(u,74,v,'spruce_log[axis=z]')
            if rise in (2,4):
                s.flat(x-r+1,v,x+r-1,v,rail,top-1)
    for side in (-1,1):
        z=a if side<0 else b
        s.flat(x-r,z,x+r,z,rail,74)
        for j in range(-r,r+1):
            face='south' if side<0 else 'north'
            s.put(x+j,74,z+side,'spruce_stairs[facing='+face+',half=top]' if j in frame else 'spruce_slab[type=top]')
    for j in frame:
        s.flat(x+j,a,x+j,b,'spruce_log[axis=z]',74)
    for v in (a,b):
        s.flat(x-2,v,x+2,v,rail,73)


def service_gate_opening(s,x,v):
    """门扇收在开口两侧。中路净宽三格，门枕外收。"""
    s.flat(x-2,v-1,x+2,v+2,STONE)
    s.flat(x-1,v,x+1,v,'polished_andesite')
    for j in (-2,2):
        u=x+j
        s.f(u,69,v,u,72,v+1,WOOD)
        s.put(u,69,v,PALE)
        s.put(u,69,v+1,BRICK)
        s.put(u,71,v-1,'dark_oak_button[face=wall,facing=north]')
        s.put(u,71,v+2,'dark_oak_button[face=wall,facing=south]')
        s.put(u,69,v-1,'polished_andesite_slab')
        s.put(u,69,v+2,'polished_andesite_slab')
        s.flat(u,v,u,v+1,'dark_oak_log[axis=z]',73)
    s.flat(x-2,v,x+2,v,'dark_oak_log[axis=x]',73)


def lane_south_gate(s,q):
    """样001-2南座。取山墙、檐边双线中线比量，院墙为界，向北四格，向南东二西三。"""
    x=q*141
    r=7 if q>0 else 6
    a,b=157,(163 if q>0 else 164)
    rail='dark_oak_log[axis=x]'
    # 短台口顺横巷落平，不据空院图签另造衙署。入口中路与耳间均不增门槛高度。
    s.flat(x-r,a,x+r,b,BRICK)
    s.f(x-r+1,69,a,x+r-1,74,b,'air')
    s.flat(x-2,a-1,x+2,b+1,'polished_andesite')
    for v,step in ((a,-1),(b,1)):
        s.flat(x-r,v+step,x+r,v+step,'andesite')
        s.flat(x-2,v+step,x+2,v+step,STONE)
        s.flat(x-1,v+2*step,x+1,v+2*step,STONE)
    # 东侧座比巷墙各多一格，西侧座的两山延续巷墙。
    for side in (-1,1):
        u=x+side*r
        if q>0:
            s.f(u-side,69,a,u-side,73,a,BRICK)
        s.f(u,69,a,u,73,b,PLASTER)
        s.f(u,69,a,u,70,b,BRICK)
        i=x+3*side
        s.f(i,69,a,i,73,b,'spruce_planks')
        s.flat(i,a,i,b,BRICK,69)
        for v in (a,b,158):
            for j in (i,u):
                s.f(j,70,v,j,73,v,FRAME)
                s.put(j,69,v,'polished_andesite')
        for v in range(159,b):
            if v!=161:
                s.put(i,72,v,GLASS)
        s.flat(i,a,i,b,'dark_oak_log[axis=z]',73)
        # 两耳向北入，南面下槛、棂扇。值坐为旧稿意象，随南檐收进，不添物件。
        for j in range(4,r):
            h=x+j*side
            s.put(h,69,b,BRICK)
            s.f(h,70,b,h,72,b,'mangrove_fence')
            s.put(h,73,b,rail)
            s.put(h,69,161,'spruce_slab')
            s.flat(h,162,h,b-1,'spruce_planks',69)
            s.put(h,70,b-1,'spruce_planks')
            s.put(h,71,b-1,'spruce_slab[type=top]')
            s.put(h,73,a,'spruce_log[axis=x]')
            if q>0 and side>0 and j>=5:
                s.put(h,69,161,BRICK)
                s.f(h,70,161,h,71,161,'spruce_planks')
                s.put(h,72,161,GLASS)
                s.put(h,73,161,rail)
        s.put(x+5*side,72,b-1,'flower_pot' if q>0 else 'light_gray_carpet')
        s.put(x+4*side,72,b-1,'spruce_slab' if q>0 else 'dark_oak_slab')
    service_gate_opening(s,x,158)
    service_gate_cap(s,x,a,b,r,(-r,-3,3,r))
    # 门线在北，檐下不加第二道门。用通梁承托，南北望板下收封檐木，转角短挑接山。
    for v in (158,161):
        s.flat(x-r,v,x+r,v,rail,74)
    for v,step,face in ((a,-1,'south'),(b,1,'north')):
        e=v+step
        for j in range(-r,r+1):
            if abs(j) in (3,r):
                s.put(x+j,73,e,'dark_oak_stairs[half=top,facing='+face+']')
            else:
                s.put(x+j,74,e,'dark_oak_slab[type=top]')
        for side in (-1,1):
            s.put(x+side*r,74,e,'spruce_log[axis=z]')
            s.put(x+side*r,73,v,'dark_oak_log[axis=z]')
            s.put(x+side*2,73,e,'spruce_slab[type=top]')
    if q>0:
        # 东座中口横笔自西至约七成处，东留缺，东耳另有短横。只以齐地石带和短枋示线。
        s.flat(x-2,161,x+1,161,PALE)
        s.flat(x-2,161,x+1,161,rail,73)
        s.put(x-2,72,161,'spruce_stairs[half=top,facing=west]')
        s.put(x+2,73,161,'spruce_stairs[half=top,facing=east]')
        s.put(x+2,68,161,'polished_andesite')
    else:
        # 西座西耳南端另见小折，不按东座贯通。借一块矮槛和边框表意。
        s.put(x-5,69,b-2,BRICK)
        s.put(x-5,70,b-2,'spruce_slab')
        s.put(x-5,73,b-2,'spruce_log[axis=x]')
        s.put(x-5,73,b-1,'spruce_log[axis=z]')


def lane_gates(s,q):
    """样001-2。北门墙南出进深，南门横跨夹道，两耳与中口分开。"""
    x=q*141
    # 北门自墙心起向巷内出，东稍宽浅，西窄而深。北边不再吃掉横路两格。
    r,b=(4,66) if q>0 else (3,68)
    s.f(x-r+1,69,61,x+r-1,74,62,'air')
    s.flat(x-r,59,x+r,b,BRICK)
    s.flat(x-2,60,x+2,b+1,'polished_andesite')
    for side in (-1,1):
        u=x+side*r
        s.f(u,69,61,u,73,b,PLASTER)
        s.flat(u,61,u,b,BRICK,69)
        for v in (61,b):
            s.f(u,70,v,u,73,v,FRAME)
            s.put(u,69,v,'polished_andesite')
        if r==4:
            s.f(x+side*3,69,61,x+side*3,73,61,BRICK)
            s.f(x+side*3,69,b,x+side*3,73,b,FRAME)
        for v in range(62,b):
            s.put(u,70,v,BRICK)
    # 样001-2两座北门的分扇短线都在临河横墙内，门屋全部往巷内伸。
    # 以墙身为门线，门枕向北，双扇南折。两处柱间净五格，框内三格。
    service_gate_cap(s,x,61,b,r,(-r,r))
    service_gate_opening(s,x,61)
    for side in (-1,1):
        u=x+side*2
        s.f(u,70,61,u,72,61,FRAME)
        s.put(u,70,62,'stripped_spruce_log')
        s.put(u,72,62,'stripped_spruce_log')
        s.put(u,71,62,WOOD)
        # 山墙沿下压砖、垫石。进门后西门内侧通长，不在正中另设第二道收口。
        w=x+side*r
        s.flat(w,62,w,b-1,'andesite',69)
        s.flat(w,62,w,b-1,'dark_oak_log[axis=z]',73)
        for j in (61,b):
            s.put(x+side*(r-1),73,j+(-1 if j==61 else 1),
                  'spruce_stairs[half=top,facing='+('south' if j==61 else 'north')+']')
        s.put(w,69,b+1,'polished_andesite_slab')
    if q>0:
        # 东座两道纵边之间另见横笔，仅取架下横枋，不能据一横添门。
        s.flat(x-3,63,x+3,63,'dark_oak_log[axis=x]',74)
        for j in (-3,3):
            s.f(x+j,69,63,x+j,73,63,FRAME)
            s.put(x+j,69,63,'polished_andesite')
    else:
        # 西座两侧夹墙拉至南檐，长门道的纵枋接前后山柱。
        for j in (-3,3):
            s.f(x+j,70,64,x+j,73,64,FRAME)
            s.put(x+j,69,64,'polished_andesite')

    lane_south_gate(s,q)
    if q<0:
        # 西耳与院南墙相接的短折。只做退进墙，不另派一间房。
        s.f(-150,69,156,-148,73,156,PLASTER)
        s.f(-150,69,156,-150,73,157,PLASTER)
        s.f(-150,69,156,-148,70,156,BRICK)
        s.f(-150,69,156,-150,70,157,BRICK)
        s.flat(-150,156,-148,156,SLATE,74)
        s.flat(-150,156,-150,157,SLATE,74)
        s.flat(-149,157,-149,160,'andesite')
        s.flat(-150,158,-148,160,BRICK)
        # 样001-2西夹道南座的西耳外。细线从北折头一直抵南墙。末三格只续低脚，
        # 让短折内侧仍可跨出，线内不盖房、不打通门耳。压檐和槛高为方块推拟。
        s.flat(-150,156,-148,156,'polished_andesite',69)
        s.flat(-150,156,-150,157,'polished_andesite',69)
        s.flat(-150,158,-150,160,'polished_andesite_slab',69)
        s.flat(-151,156,-151,157,SLAB,74)
        s.flat(-150,155,-149,155,SLAB,74)
        s.put(-150,74,158,SLAB)
        s.put(-150,75,156,SLAB)
        s.put(-149,75,156,SLAB)
        s.put(-150,75,157,SLAB)
        # 西院南墙有独立小门，不把东院做成镜像。
        # 样001-2由西南角量至夹道墙，口心约在全长的0.45，较旧位偏西一格。
        u,z=-171,161
        s.flat(u+2,z-9,u+2,z+7,'grass_block')
        s.flat(u-1,z-9,u-1,z+10,'air',69)
        s.flat(u-1,z-9,u+1,z+8,BRICK)
        s.flat(u-1,z+8,-141,z+10,BRICK)
        s.flat(u-2,z-1,u+2,z+1,STONE)
        s.f(u-1,69,z,u+1,72,z,'air')
        for r in (-2,2):
            s.f(u+r,69,z-1,u+r,73,z+1,BRICK)
            s.put(u+r,69,z+1,'polished_andesite')
        s.flat(u-2,z,u+2,z,'dark_oak_log[axis=x]',73)
        s.flat(u-2,z-1,u+2,z+1,BRICK,74)
        s.flat(u-3,z-1,u+3,z+1,SLATE,75)
        s.flat(u-3,z,u+3,z,SLAB,76)

        # 南口两侧笔距约为本段墙长一成。三格净口仍兼通旧门线，门内两扇北折。
        s.flat(u-1,z-2,u+1,z+2,STONE)
        s.flat(u-1,z,u+1,z,'polished_andesite')
        for off in (-2,2):
            i=u+off
            s.f(i,70,z-1,i,72,z,WOOD)
            s.f(i,70,z,i,72,z,FRAME)
            s.put(i,69,z,PALE)
            s.flat(i,z-2,i,z+1,'dark_oak_log[axis=z]',73)
            s.put(i,72,z+1,'polished_andesite')
            s.put(i,69,z-2,'polished_andesite_slab')
            s.put(i,71,z-2,'dark_oak_button[face=wall,facing=north]')
        s.flat(u-1,z-1,u+1,z-1,'spruce_log[axis=x]',73)
        s.flat(u-1,z+1,u+1,z+1,'spruce_log[axis=x]',73)


def tea_recess(s):
    '''样001-2丁字交接东侧。以横房双线隔出一退间，夹道在其南，纵屋东墙稍内收。'''
    beam='dark_oak_log[axis=x]'
    tie='spruce_log[axis=z]'
    pillar='stripped_spruce_log'
    # 南边厚线向北收一短步，东、西两道墙落在柱中。邻室不再直穿西壁。
    s.flat(173,71,173,76,BRICK,70)
    s.f(173,71,71,173,73,76,PLASTER)
    s.flat(173,70,173,76,tie,74)
    s.flat(173,76,178,76,BRICK,70)
    s.f(174,71,76,177,73,76,PLASTER)
    s.flat(173,76,178,76,beam,74)
    for u in (173,178):
        s.put(u,70,76,'andesite')
        s.f(u,71,76,u,74,76,pillar)
    # 北沿单线与三面厚线有别。小间从后夹院进属推拟，不以此断定用途。
    s.flat(174,70,177,70,STONE,69)
    s.flat(175,69,176,69,'stone_brick_stairs[facing=south]',69)
    for u in (174,177):
        s.put(u,69,69,'polished_andesite_slab')
        s.put(u,70,70,'polished_andesite')
        s.f(u,71,70,u,73,70,FRAME)
        side='east' if u==174 else 'west'
        s.f(u,70,71,u,72,71,'spruce_trapdoor[open=true,facing='+side+']')
        s.put(u,73,71,tie)
    s.f(175,70,70,176,72,70,'air')
    s.flat(174,70,177,70,beam,73)
    s.flat(174,70,177,70,'brown_stained_glass_pane',74)
    # 门外南行到丁字口只通一格侧步。小间南面的退进承接两排正檐。
    s.flat(172,77,177,77,STONE,69)
    s.flat(174,78,177,78,'polished_andesite',69)
    s.put(173,69,78,STONE)
    s.put(173,70,78,'polished_andesite')
    s.f(173,71,78,173,74,78,FRAME)
    s.flat(173,78,178,78,beam,74)
    s.flat(173,77,173,78,tie,74)
    for u in (174,177):
        s.put(u,73,78,'spruce_stairs[half=top,facing='+('west' if u==174 else 'east')+']')
    s.flat(172,77,173,77,beam,73)
    # 中间三格净通。门扇按两翼内收，门枕、槛和窄亮子为格网表达。
    for v,q in ((70,1),(78,-1)):
        s.flat(167,v,172,v,STONE,69)
        s.f(168,70,v,170,72,v,'air')
        s.flat(168,v,170,v,'brown_stained_glass_pane',73)
        s.flat(167,v,172,v,beam,74)
        for u,side in ((167,'east'),(171,'west')):
            s.put(u,70,v,'polished_andesite')
            s.f(u,71,v,u,73,v,FRAME)
            for w in (v+q,v+2*q):
                if u==171 and w==77:continue  # 东扇收入一节，转出南廊留侧步
                a='[open=true,facing='+side+']'
                s.put(u,70,w,'dark_oak_trapdoor'+a)
                s.f(u,71,w,u,72,w,'spruce_trapdoor'+a)
                s.put(u,73,w,tie)
    # 丁字口纵屋在 v78 内收一格，斜接由两列短枋代替。
    s.f(172,70,78,172,73,78,FRAME)
    s.flat(172,78,173,78,beam,74)
    # 北间西面门扇靠北收，南边留给过道。西偏一线不作隔断。
    s.f(166,70,79,166,72,79,'spruce_trapdoor[facing=south,open=true]')
    s.flat(166,79,166,81,tie,73)
    s.flat(166,79,166,81,'brown_stained_glass_pane',74)
    s.flat(166,78,166,82,tie,75)
    # 南四间的后沿只有梢间两处点画显著。开窄窗，移去遮窗高架，内侧仅留矮柜。
    for v in (98,101):
        s.put(172,71,v,'spruce_log[axis=z]')
        s.f(172,72,v,172,73,v,GLASS)
        s.put(172,74,v,tie)
        s.put(173,74,v,'spruce_trapdoor[half=top,facing=east]')
    s.f(172,72,99,172,73,100,PLASTER)
    for v in (98,101):
        s.put(171,70,v,FRAME)
    s.flat(171,99,171,100,'spruce_planks',70)
    s.flat(171,98,171,101,'spruce_slab',71)
    s.put(171,71,100,'spruce_planks')
    s.put(171,72,100,'flower_pot')
    # 两翼前沿双线齐出，至退间收住。横檐承边，原踏步居中不改。
    for a,b,openings in ((148,165,(153,154,160,161,165)),(178,190,(183,184,185))):
        for u in range(a,b+1):
            if u not in openings:s.put(u,69,79,'polished_andesite')
    for u in (152,155,159,162,182,186):
        s.put(u,69,79,'polished_diorite_slab')


def tea_roof(s):
    """依样001-2的丁字轮廓收相交的两坡。脊高、出檐按附房尺度推算。"""
    # 西面廊柱在纵屋檐线以内一格。横翼南坡与纵屋共用一处窝角。
    # 每列只取较高一面，转角下不再叠压两层瓦。
    for v in range(69,103):
        for u in (range(148,191) if v<=79 else range(164,174)):
            cross=5-abs(v-74)
            stem=min(u-164,173-u) if v>=74 else -1
            t=max(cross,stem)
            y=76+t//2
            if t>=2:
                s.put(u,y-1,v,SLATE if t%2==0 else 'spruce_log[axis='+('x' if cross>=stem else 'z')+']')
                if u in (148,190) or v==102:
                    s.f(u,75,v,u,y-1,v,BRICK)
            s.put(u,y,v,SLATE if t%2 else SLAB)
            if cross==5:
                s.put(u,79,v,'polished_deepslate_slab')
            elif stem==4 and cross<4:
                s.put(u,y,v,SLATE)
    # 檐檩、正脊托木和转角抹梁。两组开间较窄的房端收砖山尖。
    for z in (70,78):
        s.flat(148,z,190,z,'spruce_log[axis=x]',75)
    for u in (165,172):
        s.flat(u,78,u,102,'spruce_log[axis=z]',75)
    for u in (148,152,155,159,162,166,173,178,182,186,190):
        s.flat(u,70,u,78,'dark_oak_log[axis=z]',75)
        for z in (69,79):
            if z==79 and u in (166,172):continue
            s.put(u,75,z,'spruce_stairs[half=top,facing='+('south' if z==69 else 'north')+']')
    # 样001-2以北墙、南墙折算。纵屋南山止于折门南墙头以北一格。
    for z in (78,82,87,92,97,102):
        s.flat(165,z,172,z,'dark_oak_log[axis=x]',75)
        for u in (164,173):
            if z==78:continue
            s.put(u,75,z,'spruce_stairs[half=top,facing='+('east' if u==164 else 'west')+']')
    s.flat(169,74,169,101,'spruce_log[axis=z]',76)
    s.flat(148,74,190,74,'spruce_log[axis=x]',76)
    # 图中断线随横房贯通。用脊下纵向木枋连各榀，退间、丁字口不断。
    s.flat(149,74,189,74,'spruce_log[axis=x]',75)
    # 纵屋以一线灰脊接横脊，交点补实，转角不露破口。
    s.put(169,78,75,SLATE)
    s.flat(169,75,169,102,'polished_deepslate_slab',79)


def east_lane_south_rows(s):
    """道咸宫门地盘局部右缘。东墙外，丁字屋以南另有三座小横屋，不题署。"""
    b=s.b
    # 以夹道墙为起点。图止于第三间附近，墙在图边收砖墩，向东留旧土路。
    b.fill(1444,69,2614,1464,70,2614,'cobblestone')
    b.fill(1444,71,2614,1464,73,2614,PLASTER)
    b.fill(1444,74,2614,1464,74,2614,SLATE)
    for v in (2613,2615):
        b.fill(1445,74,v,1464,74,v,SLAB)
    b.fill(1464,69,2614,1464,73,2614,BRICK)
    # 三座各依所见分格取山线。明间向南、灰瓦硬山、槛窗和小踏步为同组推拟。
    for z,cols in ((2623,(1447,1452,1458,1464)),(2637,(1448,1453,1458,1463)),
                   (2650,(1447,1453,1458,1462))):
        x0,x1=cols[0],cols[-1]
        n,f=z-3,z+3
        b.fill(x0,69,n,x1,69,f,BRICK)
        b.fill(x0+1,69,n+1,x1-1,69,f-1,'polished_andesite')
        for x in (x0,x1):
            b.fill(x,70,n,x,71,f,BRICK)
            b.fill(x,72,n,x,75,f,PLASTER)
            b.fill(x,76,n+1,x,76,f-1,PLASTER)
            b.fill(x,77,z-1,x,77,z+1,PLASTER)
        for x in cols:
            for v in (n,f):
                b.set(x,70,v,STONE)
                b.fill(x,71,v,x,74,v,FRAME)
            b.fill(x,75,n-1,x,75,f+1,'dark_oak_log[axis=z]')
            for off in (-1,1):
                b.set(x,76,z+off,'stripped_spruce_log')
            b.fill(x,77,z-1,x,77,z+1,'spruce_log[axis=z]')
        for v,h in ((n,75),(f,75),(z-1,77),(z+1,77),(z,78)):
            b.fill(x0,h,v,x1,h,v,'dark_oak_log[axis=x]')
        for a,c in zip(cols,cols[1:]):
            l,r=a+1,c-1
            b.fill(l,70,n,r,71,n,BRICK)
            b.fill(l,72,n,r,74,n,PLASTER)
            b.fill(l+1,73,n,r-1,73,n,GLASS)
            if a==cols[1]:
                b.fill(l,69,f,r,69,f,STONE)
                b.fill(l,69,f+1,r,69,f+1,'smooth_stone_slab')
                for i,face in ((l,'east'),(r,'west')):
                    b.fill(i,70,f,i,73,f,WOOD)
                    b.fill(i,70,f-1,i,73,f-1,'spruce_trapdoor[open=true,facing='+face+']')
                b.fill(l,74,f,r,74,f,'spruce_log[axis=x]')
            else:
                b.fill(l,70,f,r,70,f,BRICK)
                b.fill(l,71,f,r,71,f,'stripped_spruce_log[axis=x]')
                b.fill(l,72,f,r,73,f,GLASS)
                b.fill(l,74,f,r,74,f,WOOD)
                for i in (l,r):
                    b.fill(i,72,f,i,73,f,'stripped_spruce_log')
            for i in (l,r):
                b.set(i,74,f+1,'spruce_stairs[half=top,facing=north]')
        # 硬山包瓦，梁端搭檐。脊檩不与顶皮占同格。
        for off,h in enumerate((79,78,77,76,76)):
            for v in sorted({z-off,z+off}):
                b.fill(x0,h,v,x1,h,v,SLATE)
                for x in (x0,x1):
                    b.set(x,h+1,v,SLAB)
                if off in (2,3):
                    b.fill(x0+1,h+1,v,x1-1,h+1,v,SLAB)
        b.fill(x0,80,z,x1,80,z,'polished_deepslate_slab')
        b.fill(1454,68,f+2,1470,68,f+3,BRICK)
        b.fill(1454,68,f+2,1457,68,f+2,STONE)
    # 院内绕东山，北接原茶房门前空地，南止于晚图小门前。保留东侧旧线的地面。
    b.fill(1468,68,2613,1470,68,2656,BRICK)
    b.fill(1471,68,2655,1476,68,2656,BRICK)


def west_hood_return(s):
    """样001-2西罩门南至西三间院。单道垣在弓河西端干地微折，水线不变。"""
    b=s.b
    for x,a,c in ((1105,2520,2544),(1106,2544,2551)):
        for v in range(a,c+1):
            b.fill(x,70 if v==2520 else 68,v,x,70,v,'cobblestone')
            b.fill(x,71,v,x,73,v,PLASTER)
            b.set(x,74,v,SLATE)
            for i in (x-1,x+1):
                if v==2544 and i in (1105,1106):continue
                if v==2551:continue
                b.set(i,74,v,SLAB)
    # 仅钉住 studyF 已有低地原高。否则墙帽的投影会把旁边的低肩自动抬高。
    b.land(1106,2525,1106,2543,67)
    for v in (2526,2544):
        b.land(1107,v,1108,v+2,67)
    # 干岸比门内、院外及两侧栏脚低一格。以四小段半级踏石收差，非图示石阶。
    for v in (2525,2547):
        b.fill(1107,68,v,1108,68,v,'andesite_slab')
    for v in (2529,2543):
        b.set(1107,68,v,'stone_slab')


def east_workrooms(s):
    """样001-2东夹道丁字房。图签据清茶房，西侧廊进与案架据图意推拟。"""
    columns=(148,152,155,159,162,166,173,178,182,186,190)
    s.flat(148,70,190,70,'polished_andesite')
    s.flat(148,70,190,78,BRICK,69)
    s.flat(166,78,172,102,BRICK,69)
    for u in (148,190):
        s.f(u,70,70,u,75,78,PLASTER)
        s.flat(u,70,u,78,BRICK,70)
    def post(u,v):
        s.put(u,70,v,'polished_andesite')
        s.f(u,71,v,u,74,v,FRAME)
    def panel(a,c,z,door=False,along=False):
        # 窗下砖槛。开门间留中二至三格，门旁上部仍为窗心。
        def lay(i,y,m):
            u,v=(z,i) if along else (i,z)
            s.put(u,y,v,m)
        for i in range(a,c+1):
            for h in range(70,76):
                if i in (a,c):
                    mat=FRAME if h>70 else 'polished_andesite'
                elif h==75:mat=FRAME
                elif h==74:mat=WOOD
                elif door and abs(2*i-a-c)<=2:mat='air'
                elif h==70:mat=BRICK
                elif door:mat='spruce_planks'
                elif c-a>=4 and i==(a+c)//2:mat='stripped_spruce_log'
                else:mat=GLASS
                lay(i,h,mat)
    # 横排西五小间、转接宽间、东首收进和东三间。南门不再对着隔板。
    for i,(a,c) in enumerate(zip(columns,columns[1:])):
        panel(a,c,70,i==5)
        panel(a,c,76 if i==6 else 78,i in (1,3,5,8))
        s.flat(a,70,a,78,'dark_oak_log[axis=z]',75)
    # 西向纵屋北一间收短一格，南四间廊下内收。西两线的间隔按柱心二格取整。
    axes=(78,82,87,92,97,102)
    for j,(v,end) in enumerate(zip(axes,axes[1:])):
        u=167 if j else 166
        panel(v,end,u,j in (0,2,4),True)
        # 东侧柱线接横屋，墙身另收。
        post(172,v)
        s.flat(165 if j else 166,v,172,v,'dark_oak_log[axis=x]',75)
        if j:
            post(165,v)
            s.flat(165,v,166,end,'polished_andesite',69)
            s.flat(165,v,165,end,'dark_oak_log[axis=z]',74)
    # 东檐先做连续墙。南端一间的两处窗记另按样图处理。
    for v in range(79,102):
        if v in axes:continue
        s.put(172,70,v,BRICK)
        s.f(172,71,v,172,74,v,PLASTER)
    # 南梢间以横隔收口，开两格，可通廊下。
    for v in (97,):
        s.flat(169,v,170,v,STONE,69)
        for u in (168,171):
            s.put(u,70,v,'polished_andesite')
            s.f(u,71,v,u,74,v,FRAME)
        s.flat(169,v,170,v,'dark_oak_log[axis=x]',73)
        s.flat(169,v,170,v,GLASS,74)
    post(165,102)
    s.flat(165,79,165,81,'stone_brick_stairs[facing=east]',69)
    s.flat(164,88,164,91,'stone_brick_stairs[facing=east]',69)
    s.flat(164,98,164,101,'stone_brick_stairs[facing=east]',69)
    s.put(166,69,103,'stone_brick_stairs[facing=north]')
    s.f(167,70,102,172,75,102,PLASTER)
    s.flat(167,102,172,102,BRICK,70)
    # 南山墙收在两角柱之间，保留檐柱与西廊外柱的错进。
    for u in (167,172):
        post(u,102)
    s.flat(165,102,172,102,'dark_oak_log[axis=x]',75)

    # 在西侧错进端收住槛头。北一间西面单开，南四间西廊连续。
    s.flat(166,79,166,81,STONE,69)
    s.flat(166,79,166,81,'brown_stained_glass_pane',73)
    s.flat(166,79,166,81,FRAME,74)
    s.f(166,71,82,166,73,82,PLASTER)
    s.put(166,70,82,BRICK)
    # 案上小器、承盘、贮水缸及板架均为清茶房使用情景，不作原物定位。
    def table(a,c,v):
        s.flat(a,v,c,v,'spruce_slab[type=top]',71)
        for u in (a,c):
            s.put(u,70,v,FRAME)
            s.put(u,71,v,'spruce_planks')
    table(149,153,71)
    table(157,163,71)
    table(180,183,71)
    s.put(149,72,71,'flower_pot')
    s.put(153,72,71,'smooth_quartz_slab')
    s.flat(157,71,159,71,'spruce_planks',71)
    s.flat(157,71,159,71,'light_gray_carpet',72)
    s.put(161,71,71,'spruce_planks')
    for u in (161,163):s.put(u,72,71,'flower_pot')
    s.put(183,72,71,'spruce_slab')
    s.flat(189,71,189,75,'spruce_planks',70)
    for v in (71,75):
        s.f(189,71,v,189,73,v,FRAME)
    for y in (71,73):s.flat(189,72,189,74,'spruce_slab[type=top]',y)
    s.put(189,72,73,'spruce_planks')
    # 循廊入内，近北接水，腰间设长案，南端置格。中留两格净通道。
    s.flat(171,79,171,80,'polished_andesite',69)
    s.put(171,70,79,'water_cauldron[level=3]')
    s.put(171,70,80,'cauldron')
    s.flat(171,86,171,93,'spruce_slab[type=top]',71)
    for v in (86,89,91,93):
        s.put(171,70,v,FRAME)
        s.put(171,71,v,'spruce_planks')
    for v in (86,91):s.put(171,72,v,'flower_pot')
    for v in (89,93):s.put(171,72,v,'white_carpet')
    tea_roof(s)
    s.flat(167,69,171,69,'stone_brick_stairs[facing=south]',69)
    for a,c in ((153,154),(160,161),(183,185)):
        s.flat(a,79,c,79,'stone_brick_stairs[facing=north]',69)
    for a,c in ((153,161),(179,185)):
        s.flat(a,79,c,82,BRICK)
    for a in (158,180):
        s.flat(a-1,80,a+1,107,BRICK)
    s.flat(157,106,181,108,BRICK)
    s.flat(165,103,166,105,BRICK)
    # 横屋退进处原有一格侧口，檐内可从转角出院。踏步与砖路据台沿推补。
    # 样001-2东侧退间。两柱间净四格，阶面随开口止于东柱前，踏级据台差推补。
    s.flat(174,79,177,79,BRICK)
    s.flat(174,79,177,79,'stone_brick_stairs[facing=north]',69)
    s.flat(174,80,179,82,BRICK)
    s.flat(167,67,171,68,BRICK)
    # 东墙下不立炉灶。横隔以南至长案前留空，缸、盘、木案只表备茶之意。
    # 南隔横楣保留完整，吊灯随梁退至中三间内。
    for v in (87,92):
        s.put(170,74,v,'lantern[hanging=true]')
    for u in (152,162,182):
        s.put(u,74,74,'lantern[hanging=true]')
    for v in (93,96):
        s.put(168,70,v,'dark_oak_planks')
        s.put(168,71,v,'spruce_planks')
    s.flat(168,94,168,95,'spruce_slab[type=top]',71)
    s.put(168,72,94,'flower_pot')
    s.put(168,72,95,'white_carpet')
    # 图7横屋西五间分为二与三，东三间靠一退间。重墨双线以整道灰墙转译。
    # 门都能由院里单独进，北口仍在丁字交接处，不能据图定所贮何物。
    for u in (155,166,178):
        s.flat(u,71,u,77,BRICK,70)
        s.f(u,71,71,u,73,77,PLASTER)
        s.flat(u,71,u,77,'spruce_log[axis=z]',74)
        for v in (72,76):
            s.f(u,71,v,u,74,v,'stripped_spruce_log')
    # 横屋后檐的两处深墨只取高口，下设窗槛。没有足够依据再凿落地门。
    for a,b in ((149,151),(183,185)):
        s.flat(a,70,b,70,GLASS,73)
        s.flat(a,70,b,70,'dark_oak_log[axis=x]',72)
        for u in range(a,b+1):
            s.put(u,73,69,'spruce_trapdoor[half=top,facing=north]')
    # 北一间与南四间交接，纵房前檐在这里向外错出一列短廊。
    # 北一间由西侧及丁字口进，南四间从廊下两门进。梢间旁的轻隔保留。
    s.flat(167,82,171,82,BRICK,70)
    s.f(167,71,82,171,73,82,PLASTER)
    s.flat(167,82,171,82,'spruce_log[axis=x]',74)
    for u in (168,171):
        s.f(u,71,82,u,74,82,'stripped_spruce_log')
    for v in (82,87,92,97,102):
        s.flat(165,v,167,v,'spruce_log[axis=x]',74)
        s.put(165,73,v+1 if v!=102 else 101,'dark_oak_stairs[half=top,facing='+('north' if v!=102 else 'south')+']')
    for v in (87,97):
        for i,side in ((v+1,'south'),(v+4,'north')):
            s.put(167,70,i,WOOD)
            s.f(167,71,i,167,73,i,'spruce_trapdoor[facing='+side+',open=true]')
        s.flat(167,v+2,167,v+3,STONE,69)
        s.flat(167,v+2,167,v+3,'brown_stained_glass_pane',73)
    # 各南口上槛、门枕和开扇。西五间的案柜都靠北，桌前留路。
    for a,b in ((153,154),(160,161),(183,185)):
        s.flat(a,78,b,78,STONE,69)
        s.flat(a,78,b,78,'brown_stained_glass_pane',73)
        for u,side in ((a-1,'east'),(b+1,'west')):
            s.put(u,70,77,WOOD)
            s.f(u,71,77,u,72,77,'spruce_trapdoor[facing='+side+',open=true]')
            s.put(u,73,77,'spruce_log[axis=z]')
    # 合檐处顺梁补枋，抹去原直穿后墙的板路痕迹。
    s.flat(166,78,172,78,'dark_oak_log[axis=x]',74)
    s.flat(167,78,171,78,'polished_andesite',69)
    for u in (155,166,178):
        s.flat(u,73,u,75,BRICK,69)
    s.flat(169,82,170,82,BRICK,69)
    for u in (169,175):
        s.flat(u,70,u,76,'spruce_log[axis=z]',75)
        s.put(u,74,74,'lantern[hanging=true]')
    s.flat(166,80,172,80,'spruce_log[axis=x]',75)
    s.put(169,74,80,'lantern[hanging=true]')

    tea_turn(s)


def west_outer_precinct(b):
    """西南门东、转角房西。样1203的外路、短房和三处单线，水口另对样043-2、1196与588卷首。"""
    # 以既有园墙外皮、旧横水和宫前两院为控制。水底只用泥砂，浅岸随折线收尖。
    wet=set()
    def waterstrip(x,z,u,v):
        b.water(x,z,u,v)
        wet.update((i,k) for i in range(x,u+1) for k in range(z,v+1))
    for x in range(699,1075):
        z=2529+(x-699)//56
        d=min(4,2+(x-699)//2,(1079-x)//2+1)
        waterstrip(x,z-d,x,z+d)
    # 东口短段单列，长沟西端与南沟错开。保留晚图弯头外的干隙。
    waterstrip(1085,2532,1099,2539)
    for z in range(2546,2898):
        x=684+min(10,(z-2546)//5)+max(0,z-2732)//64
        d=3+int(z>=2572)-max(0,z-2892)//2
        waterstrip(x-d,z,x+d,z)
    # 西来的横沟仍用原床。只保护墙线过水处与南下的合口，勿让自动压岸把水封死。
    for a,c,z,v in ((654,668,2574,2584),(678,687,2575,2585),(688,689,2574,2585),
                    (690,700,2574,2586),(701,701,2574,2585),(702,703,2575,2584),
                    (704,704,2576,2583),(705,705,2578,2581)):
        waterstrip(a,z,c,v)
    banks={}
    for x,z in sorted(wet):
        if 2572<=z<=2588 and x<678:continue
        for i,k in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            for dist in (1,2,3):
                q=x+i*dist,z+k*dist
                if q in wet or (q[0]<654 and 2569<=q[1]<=2590):continue
                if 655<=q[0]<678 and 2573<=q[1]<=2585:continue
                banks[q]=min(banks.get(q,68),65+dist)
    for (x,z),h in sorted(banks.items()):
        b.land(x,z,x,z,h)
        tile=(x*37+z*71+x*z)%13
        b.set(x,h,z,('gravel','tuff','andesite','coarse_dirt','moss_block')[tile%5] if h==66 else
              ('grass_block' if tile>3 else 'coarse_dirt'))
    for x,z in sorted(wet):
        # 转水处原先在 Y63 的沟床上又铺了一层泥，截断横沟第二层水。
        # 接回两头旧水，只在原湿格内将深槽向南北逐层收窄。地表与墙下覆土不变。
        if 2574<=z<=2586:
            if 686<=x<700:
                b.set(x,64,z,'water')
            continue
        if ((2569<=z<=2573 and abs(x-688)<=z-2569) or
                (2587<=z<=2591 and abs(x-692)<=2591-z)):
            b.set(x,64,z,'water')
            continue
        b.set(x,64,z,'gravel' if (x+3*z)%9<2 else 'clay')
    # 大墙外通曲路，南折后从两长界之西绕出。夹巷沿空地留土面。
    def track(points,r):
        shape=set()
        for (x,z),(u,v) in zip(points,points[1:]):
            length=max(abs(u-x),abs(v-z))
            for j in range(length+1):
                a=x+round((u-x)*j/length)
                c=z+round((v-z)*j/length)
                shape.update((a+i,c+k) for i in range(-r,r+1) for k in range(-r,r+1) if i*i+k*k<=r*r+1)
        for x,z in sorted(shape):
            assert (x,z) not in wet
            tile=((x*73856093)^(z*19349663)^((x+z)*83492791>>5))%19
            b.set(x,68,z,'coarse_dirt' if tile<5 else 'gravel' if tile<8 else 'packed_mud')
    track([(633,2519),(667,2519),(678,2523),(691,2531),(702,2544),(710,2561),
           (710,2694),(721,2758),(721,2809),(725,2852),(730,2866),(740,2874),(755,2876),
           (997,2876),(1016,2879),(1030,2886),(1040,2897)],3)
    # 移走原通用土径在三处围地内外的死头。仅改这条旧路的表层，东绕接回南端。
    for z in range(2523,2896):
        x=976+round((2652-z)*24/140 if z<=2652 else (z-2652)*24/316)
        for i in range(x-4,x+5):
            if (i,z) not in wet and (i,z) not in banks and not b.get(i,68,z):
                b.set(i,68,z,'grass_block')
    track([(997,2897),(997,2876),(1016,2879),(1038,2876),(1059,2859),(1059,2591),(1079,2551),(1079,2524)],2)
    track([(1059,2676),(1094,2676)],2)
    track([(721,2764),(1059,2764)],2)
    def single(x,z,u,v):
        b.fill(x,68,z,u,68,v,'andesite')
        b.fill(x,69,z,u,69,v,BRICK)
        b.fill(x,70,z,u,72,v,PLASTER)
        b.fill(x,73,z,u,73,v,SLAB+'[type=bottom]')
    # 一线一墙。两大框未据后人复原线加署房。曲尺形南边两处短墨，简作窄口。
    for z,v,u in ((2661,2756,1046),(2773,2852,1050)):
        single(741,z,u,z);single(741,v,u,v)
        single(741,z,741,v);single(u,z,u,v)
    for x,z,u,v in ((855,2573,974,2573),(974,2555,974,2573),(974,2555,1036,2555),
                    (1036,2555,1036,2591),(855,2573,855,2591),(855,2591,1036,2591),
                    (661,2510,661,2899)):
        single(x,z,u,v)
    # 样043-2、1196与1203均在这一处收岸，墙线居中。按断口留墙脚窄土埂。
    # 地下是否暗通不可考。保留试装水线和一格净空，石盖埋在土下，不伸柱入水。
    for x in range(657,666):
        b.fill(x,67,2573,x,67,2585,'andesite')
        b.fill(x,68,2572,x,68,2586,BRICK if x==661 else 'coarse_dirt' if abs(x-661)==2 else 'grass_block')
    for z in (2573,2585):
        b.fill(657,65,z,665,67,z,BRICK)
    # 沟边至房前留自然土肩，不打开这道南北界墙。
    track([(658,2521),(658,2571)],1)
    track([(658,2587),(658,2622),(640,2622)],1)
    track([(640,2622),(634,2622),(634,2665)],1)
    def door(x,z,along):
        def at(i,j,h):return (x+i,h,z+j) if along else (x+j,h,z+i)
        for i in range(-3,4):
            b.set(*at(i,0,68),STONE)
            if abs(i)<2:
                b.fill(*at(i,0,69),*at(i,0,72),'air')
            elif abs(i)==2:
                b.fill(*at(i,0,69),*at(i,0,72),FRAME)
                b.set(*at(i,1,69),BRICK)
                b.set(*at(i,-1,69),BRICK)
            b.set(*at(i,0,73),'dark_oak_log[axis='+('x' if along else 'z')+']')
            b.set(*at(i,0,74),SLATE)
            b.set(*at(i,0,75),SLAB+'[type=bottom]')
            for j in (-1,1):
                b.set(*at(i,j,74),SLAB+'[type=bottom]')
    door(661,2519,False)
    for x in (910,1011):door(x,2591,True)
    # 贴墙三道短格和西侧一列。按开间线落柱，借东墙为山。门窗、低硬山和微坡皆推拟。
    b.land(636,2623,660,2705)
    def row(x,z,across,bays,face,pitch=6):
        def at(i,h,j):return (x+i,h,z+j) if across else (x+j,h,z+i)
        def line(i,h,j,k,m,v,material):b.fill(*at(i,h,j),*at(k,m,v),material)
        w=pitch*bays
        line(0,68,0,w,68,10,'stone_bricks')
        line(1,68,1,w-1,68,9,'spruce_planks')
        front,back=(10,0) if face>0 else (0,10)
        line(0,69,back,w,73,back,PLASTER)
        line(0,69,front,w,73,front,BRICK)
        for i in (0,w):line(i,69,0,i,74,10,BRICK)
        for i in range(0,w+1,pitch):
            for j in (front,back):line(i,69,j,i,73,j,'stripped_spruce_log')
            line(i,74,0,i,74,10,'dark_oak_log[axis='+('z' if across else 'x')+']')
        for i in range(pitch//2,w,pitch):
            if abs(i-w//2)<=pitch//2:
                line(i-1,69,front,i+1,72,front,'air')
                for k in (-2,2):line(i+k,69,front,i+k,72,front,WOOD)
            else:
                line(i-1,71,front,i+1,72,front,'spruce_fence')
                line(i-1,70,front,i+1,70,front,WOOD)
        for j in range(-1,12):
            h=75+(min(j+1,11-j)//2)
            if j in (0,10):
                line(0,74,j,w,74,j,'spruce_log[axis='+('x' if across else 'z')+']')
            if 1<=j<=9:
                line(0,h-1,j,w,h-1,j,'spruce_planks')
            for i in (0,w):
                if 0<=j<=10:line(i,75,j,i,h,j,BRICK)
            line(0,h,j,w,h,j,SLATE if j%2==0 or j==5 else SLAB+'[type=bottom]')
        line(0,79,5,w,79,5,SLAB+'[type=bottom]')
        for j in (0,10):line(0,73,j,w,73,j,'dark_oak_log[axis='+('x' if across else 'z')+']')
    # 西侧小院从两山之间走土口，不穿东界。南排西端另留绕行余地。
    track([(631,2665),(651,2665),(651,2648),(651,2638)],1)
    track([(647,2654),(651,2654)],1)
    track([(640,2665),(640,2682),(652,2682),(652,2685)],1)
    row(642,2627,True,3,1)
    row(636,2639,False,4,1)
    row(642,2667,True,3,-1)
    row(645,2686,True,3,-1,5)
    # 西缘两道不规则土脊，控制在分区以内。南段仍让开东侧墙根。
    for z in range(2609,2898):
        if 2752<=z<=2758 or 2664<=z<=2666:continue
        x0=635 if z<2700 else 641+round(4*cos(z*.047))
        r=max(1,min(10,(z-2607)//2,abs(z-2755)//2,(2900-z)//2))
        if 2620<=z<=2666:r=2;x0=630
        elif 2667<=z<=2703:r=5;x0=634
        for x in range(max(630,x0-r),x0+r+1):
            if x>=636 and 2623<=z<=2705:continue
            if 2619<=z<=2666 and x>=633:continue
            h=max(0,round((1-abs(x-x0)/(r+1))*(1.6+cos(.083*z)+.8*cos(.22*z))))
            if h<1:continue
            b.fill(x,68,z,x,67+h,z,'dirt')
            b.set(x,68+h,z,'grass_block' if (x*z)%17>2 else 'tuff')

    west_ditch_passages(b)
    west_ditch_court153(b)


def west_ditch_court153(b):
    """宫前西横沟南曲尺院。样1203南界的两段短墨，西较重，东较淡。
    沿既有门轴补墙脚和檐下承托。垛式、收砖及薄石均为推拟，不作另排房屋。
    """
    # 依西窄东深的六处转折，沿原墙心收砖。西端两头压重，凹角仍守单墙。
    for x,z,dx,dz in ((855,2573,1,1),(855,2591,1,-1),(974,2573,-1,-1),
                       (974,2555,1,1),(1036,2555,-1,1),(1036,2591,-1,-1)):
        b.set(x,68,z,STONE)
        b.set(x,69,z,'polished_andesite')
        b.fill(x,70,z,x,72,z,BRICK)
        b.set(x,73,z,SLATE)
        for i,j in ((dx,0),(0,dz)):
            b.set(x+i,69,z+j,'andesite')
            if x==855:
                b.set(x+i,70,z+j,BRICK)
        # 转角内侧一块齐地压脚，不在出墙处横起新垛。
        b.set(x+dx,68,z+dz,BRICK)

    for cx,depth in ((910,2),(1011,1)):
        # 门洞仍为三格。硬地只到出檐下，不从两门延出臆设的长路。
        for d in range(1,depth+1):
            for side in (-1,1):
                z=2591+side*d
                for i in (-1,0,1):
                    b.set(cx+i,68,z,'polished_andesite' if d==depth else BRICK)
                for i in (-2,2):
                    b.set(cx+i,68,z,STONE)
        for side in (-1,1):
            x=cx+side*2
            b.set(x,69,2591,'polished_andesite')
            cheek=cx+side*3
            b.fill(cheek,70,2591,cheek,72,2591,BRICK)
            if cx==910:
                # 西口内侧两短垛承北枋。两侧原柱与门心、原有通枋均保留。
                b.set(cheek,68,2590,STONE)
                b.set(cheek,69,2590,'polished_andesite')
                b.fill(cheek,70,2590,cheek,72,2590,BRICK)
                for z,face in ((2589,'south'),(2593,'north')):
                    b.set(x,73,z,'dark_oak_stairs[half=top,facing='+face+']')
                b.set(cx+side*4,72,2590,'stone_brick_stairs[half=top,facing=south]')
            else:
                # 东口只用原七格檐。内侧短肩贴木框，外侧低石收至墙根。
                b.set(x,69,2590,'polished_andesite')
                b.fill(x,70,2590,x,72,2590,BRICK)
                b.set(x,70,2592,'stone_brick_stairs[facing=north]')
                b.set(x,73,2592,'dark_oak_stairs[half=top,facing=north]')
                b.set(cheek,73,2590,'stone_brick_stairs[half=top,facing=south]')
    b.fill(1009,73,2590,1013,73,2590,'dark_oak_log[axis=x]')


def west_ditch_passages(b):
    """西南门东单墙的门屋和曲尺院西口。两门轴、原门洞及沟口盖板均不动。"""
    # 样1704、1196和故宫书00005462的墙头连着南垣。
    # 旧墙脚到 Z2509，墙身止于 Z2508。仅续粉墙与瓦帽，不改垣脚、垣顶。
    b.fill(661,70,2509,661,72,2509,PLASTER)
    b.set(661,73,2509,SLAB+'[type=bottom]')

    # 南行线上一小框，东接双线弯路。取一座低门屋，未据签旁模糊小字添加署名。
    # 横向保留三格净道，两面柱列离墙四格，檐下可沿墙转南。
    post='stripped_spruce_log'
    tie='dark_oak_log[axis=x]'
    rail='dark_oak_log[axis=z]'
    for x in (657,665):
        for z in (2515,2523):
            b.set(x,68,z,STONE)
            b.set(x,69,z,'polished_andesite')
            b.fill(x,70,z,x,72,z,post)
        b.fill(x,73,2514,x,73,2524,rail)
    for z in (2515,2523):
        b.fill(658,73,z,664,73,z,tie)
        for x in (657,665):
            b.set(x,72,z+1 if z==2515 else z-1,
                  'spruce_stairs[half=top,facing='+('north' if z==2515 else 'south')+']')
    # 山面收在梁上，外柱间不添实墙。原门框内肩承通枋。
    for z in (2517,2521):
        for x in (660,662):
            b.set(x,69,z,'polished_andesite')
            b.fill(x,70,z,x,72,z,FRAME)
        b.fill(658,73,z,664,73,z,tie)
    for x in range(656,667):
        r=abs(x-661)
        h=76-r//2
        b.fill(x,h,2514,x,h,2524,SLATE if r%2==0 else SLAB+'[type=bottom]')
        if r<4:
            b.fill(x,74,2515,x,h-1,2523,'spruce_planks')
            for z in (2514,2524):
                b.fill(x,74,z,x,h-1,z,BRICK)
    b.fill(661,77,2514,661,77,2524,SLAB+'[type=bottom]')
    # 门西土径原在覆土的两端中断。接续一格脚道，沿用墙下水口的宽度。
    for z in range(2573,2586):
        b.set(658,68,z,'coarse_dirt' if z in (2574,2579,2583) else 'packed_mud')

    # 样1203曲尺南边西处短墨较墙宽，故宫图同处略凸。
    # 按墙门加垛及短披檐，不照搬北侧门屋，不占院内用地另立房座。
    for x in (906,914):
        b.fill(x,69,2591,x,72,2591,BRICK)
    for x in (908,912):
        for z in (2590,2592):
            b.set(x,68,z,STONE)
            b.set(x,69,z,'polished_andesite')
            b.fill(x,70,z,x,72,z,post)
        b.fill(x,73,2590,x,73,2592,rail)
    for z in (2590,2592):
        b.fill(906,73,z,914,73,z,tie)
        b.fill(905,74,z,915,74,z,SLATE)
    for z in (2589,2593):
        b.fill(905,74,z,915,74,z,SLAB+'[type=bottom]')
    for x in (906,914):
        b.set(x,73,2591,BRICK)
    b.fill(905,74,2591,915,74,2591,SLATE)
    b.fill(905,75,2591,915,75,2591,SLAB+'[type=bottom]')


def outer(s):
    west_outer_precinct(s.b)
    # 内廷桥位按总图不动。北两院的南墙随大宫门南移，夹道延长。
    s.land(-94,55,94,182)
    s.flat(-91,57,91,182,'andesite')
    s.flat(-23,13,23,41,BRICK)
    s.flat(-23,55,23,165,BRICK)
    s.flat(-5,13,5,41,PALE)
    s.flat(-5,55,5,165,PALE)
    for sign in (-1,1):
        u=sign*91
        s.land(min(u,sign*191),60,max(u,sign*191),182)
        s.wall(sign*191,61,sign*191,161)
        for z in (61,161):
            s.wall(u,z,sign*191,z)
        # 样001-2与样1203：东侧一组对门在全巷约北三分之一，
        # 西夹道两侧墨口略错开。西门口位置按图势取整。
        s.flat(sign*111,104,sign*159,108,'grass_block')
        if sign>0:
            s.flat(144,91,164,95,'grass_block')
            s.flat(160,104,164,108,'grass_block')
        for a in (135,147):
            s.wall(sign*a,61,sign*a,161)
        s.flat(sign*139,48,sign*143,182,BRICK)
        if sign>0:
            s.flat(111,92,144,96,BRICK)
            s.flat(111,95,114,107,BRICK)
        else:
            s.flat(-141,87,-115,91,BRICK)
            s.flat(-159,91,-141,95,BRICK)
            s.flat(-119,90,-115,108,BRICK)
            s.flat(-159,94,-157,106,BRICK)
        for a in (135,147):
            v=94 if sign>0 else (89 if a==135 else 93)
            lane_wicket(s,sign,a,v)
        if sign>0:
            east_lane_pier_pair(s)
        # 西夹道门口侧向相错，收束两道条石，保留南北行带。
        if sign<0:
            for side,v in ((-135,89),(-147,93)):
                s.flat(min(side,-141),v-1,max(side,-141),v+1,STONE)
            s.flat(-142,88,-140,94,'polished_andesite')
        s.flat(sign*92,168,sign*141,172,BRICK)
        # 样001-2及样1203，内转角南山外的墙贴后檐。到南横墙处错开，不能直对砖门。
        # 南山内收两格。墙脚下仍用原灰石地坪，山侧只收一线散水，不把夹道院子铺满。
        edge=sign*94
        s.flat(sign*92,122,edge,160,'andesite')
        s.flat(sign*93,123,sign*93,160,BRICK)
        s.flat(sign*85,123,sign*92,123,'andesite')
        s.flat(sign*95,123,sign*97,123,'andesite')
        s.wall(edge,122,edge,160)
        inner_offices(s,sign)
        # 弓河岸旁两小屋，屋下退离河槽。样 001-2 的丁字房只在东院。
        bankside_yard(s,sign)
        lane_gates(s,sign)
        if sign>0:
            east_workrooms(s)
            east_lane_south_rows(s)
        else:
            west_hood_return(s)
        s.flat(0,88,sign*63,94,BRICK)
        river_waiting_room(s,sign)
        inner_court_returns(s,sign)
        for z in (67,116):
            s.tree(sign*76,z,z+sign,tall=10)
        s.flat(sign*45,91,sign*49,182,BRICK)
    stone_river(s)
    palace_river_finish(s)
    if LINK_HOOD_BRIDGES:
        side_crossings(s)
        for sign in (-1,1):
            river_side_gate(s,sign)
    south_square(Site(s.b,388,955.5))
    # 看墙端砖门的短墙压在南横墙上。从此处向两院各横过三格才接南山墙。
    for q in (-1,1):
        s.flat(q*91,161,q*95,161,SLATE,74)
        s.put(q*94,74,160,SLATE)
    eastern_edges(s)
    west_forecourt_boundary(Site(s.b,388,955.5))
    east_bank_mouth(s)
    east_bank_return(s)
    east_bank_wall_feet(s)
    west_yard_leaves(s)
    west_side_passage(s)
    west_brick_gate_foot(s)
    west_bank_five(Site(s.b,487,854.75))
    s.mark('宫门内三平桥',-3,50)
    s.mark('出入贤良门',0,36)


def east_bank_wall_feet(s):
    # 东如意门以南。样001-2、样043-2所见水头相向，未画墙下孔口，保留原干岸。
    # 纵墙接北横垣的石裙，南回至旧墙头。沿单垣压一皮砖脚，端部砖缝、披水推拟。
    s.flat(200,25,200,45,BRICK,68)
    s.flat(191,45,199,45,BRICK,68)
    for u,v in ((200,24),(200,45),(191,45),(191,46)):
        s.f(u,71,v,u,73,v,BRICK)
    for u,v in ((199,24),(201,24),(199,46)):
        s.put(u,74,v,SLAB)
    # 北岸原土坎换成朝北上的两块踏步。与南面原石步分设，均为通行推拟。
    s.flat(190,27,191,27,'stone_brick_stairs[facing=north]',68)


def east_bank_return(s):
    """样001-2东头单垣接三间东山。外让干岸，折回接旧墙头；不动河线和罩门。"""
    # 旧墙南、北头 x1487/1485；旧岸路绕河端经 x1495,z2530..2548。
    # 北头正东已有横墙。北端只在它的石裙上起砌。南端跨九格收回旧轴。
    s.put(200,70,24,'andesite')
    s.f(200,71,24,200,73,24,PLASTER)
    s.wall(200,25,200,45)
    s.f(191,69,45,199,70,45,'cobblestone')
    s.f(191,71,45,199,73,45,PLASTER)
    s.flat(191,44,198,44,SLAB,74)
    s.flat(193,46,198,46,SLAB,74)
    # 两段披水在外折处交圈。抬高的整瓦瓦脊不断，邻接原墙瓦不拆。
    s.flat(191,45,200,45,SLATE,74)
    s.put(190,74,45,SLAB)
    s.put(200,74,46,SLAB)
    s.put(200,74,24,'polished_deepslate')
    for u in (191,200):
        s.put(u,69,45,'polished_andesite')
        s.put(u,70,45,'andesite')
        s.put(u,74,45,'polished_deepslate')
    # 由高岸下至东三间东北的低岸。以原土阶一格换两级，不挪岸石。
    s.flat(193,41,193,42,'stone_brick_stairs[facing=east]')


def west_brick_gate_foot(s):
    """样001-2西夹道门。两短墙分接院角。收门脚、滴水推拟，巷面和墙线不动。"""
    b=s.b
    # 巷内原砖带北宽南窄。南收扇下仍接砖，砖腿北、南两外脚顺东面石底。
    b.fill(1201,68,2680,1204,68,2680,'stone_bricks')
    for z,step in ((2671,-1),(2681,1)):
        b.fill(1203,68,z,1204,68,z,'andesite')
        b.set(1202,68,z,'polished_andesite')
        b.fill(1202,68,z+step,1203,68,z+step,'andesite')
    # 两侧退墙长短不同。墙根石向里各收三格，外缘沿瓦挑止于砖脚。
    for z in (2665,2686):
        b.fill(1202,68,z,1204,68,z,'andesite')
    b.fill(1204,68,2666,1204,68,2670,'andesite')
    b.fill(1204,68,2682,1204,68,2685,'andesite')


def west_side_passage(s):
    """西夹道西院两口和墙外横巷。样001-2与样1203取围合，路面、收边从旧铺地推拟。"""
    b=s.b
    # 沟外既有土路止于1096。巷内砖地从1124起，西侧两角间原图敞开，保持原高。
    # 砂土到石路由宽转窄，压住南门口已有砖路南缘，东止于夹道正路之前。
    for x in range(1096,1124):
        center=2676 if x<1111 else 2675
        for dz in range(-2,3):
            z=center+dz
            if (x==1096 and abs(dz)<2) or (x,z)==(1100,2674):
                continue
            if abs(dz)==2 and 1105<x<1120 and (x+z)%5==0:
                continue
            seed=(x*17+z*29+x*z)%19
            if x<1113+dz%2:
                tile='gravel' if seed<4 else 'coarse_dirt' if seed<8 else 'packed_mud'
            elif x<1120:
                tile='gravel' if abs(dz)==2 or seed<8 else 'andesite' if seed<13 else 'packed_mud'
            elif x==1123:
                tile='polished_andesite'
            else:
                tile='andesite' if abs(dz)==2 or seed<8 else BRICK
            b.set(x,68,z,tile)
    b.fill(1124,68,2676,1152,68,2676,'andesite')
    b.fill(1124,68,2677,1126,68,2677,'andesite')
    # 两角各自随单墙转向。只包墙脚，补齐外角滴水，巷口不立新柱。
    for z,sign in ((2665,1),(2686,-1)):
        for i in range(6):
            for u,v in ((1105+i,z),(1105,z-sign*i)):
                b.set(u,68,v,'andesite')
                b.set(u,69,v,'polished_andesite')
                b.set(u,70,v,BRICK)
                if i<2:
                    b.fill(u,71,v,u,73,v,'stone_bricks' if i==0 else 'andesite')
                    b.set(u,75,v,SLAB)
            for u,v in ((1105+i,z+sign),(1104,z-sign*i)):
                b.set(u,68,v,'polished_andesite' if i<2 else 'gravel')
        b.set(1104,68,z+sign,'andesite')
        b.set(1104,74,z+sign,SLAB)
        b.set(1106,74,z-sign,SLATE)
        b.set(1105,75,z,'polished_deepslate_slab')
    # 两路头在同一院内，草地原就可通。只接三格宽的踩实土径，不按署名分房。
    # 斜转保留草肩，换石止在南门旧砖前与北端旧路的转折处。
    for z in range(2611,2656):
        mid=1138-min(13,max(0,z-2623))
        for x in range(mid-1,mid+(3 if 2624<=z<=2636 else 2)):
            m=(x*29+z*11+x*z)%17
            tile='gravel' if m<3 else 'coarse_dirt' if m<7 else 'packed_mud'
            if z in (2611,2655):
                tile='andesite'
            b.set(x,68,z,tile)


def west_yard_leaves(s):
    """样001-2西院南口。沿门枕内折，仍取三格净口。"""
    for sign,side in ((-1,'west'),(1,'east')):
        u=-171+2*sign
        s.put(u,69,159,'polished_andesite')
        s.f(u,70,159,u,72,159,'spruce_planks')
        s.put(u+sign,71,159,'dark_oak_button[face=wall,facing='+side+']')
    # 样001-2西院南口，样1203在南墙北面另收一短框。原扇北折，
    # 两条搭在扇顶的纵木出墙两格，端部还缺横向联系。内楣与瓦披取意，
    # 不把短框延作穿廊。外檐止于巷缘，三格槛石及原通行高度不变。
    b=s.b
    for dx,face in ((-1,'east'),(1,'west')):
        leaf,cheek=1125+2*dx,1125+3*dx
        b.set(leaf,68,2663,'andesite')
        b.fill(cheek,68,2664,cheek,68,2665,BRICK)
        b.fill(cheek,69,2664,cheek,69,2665,'polished_andesite')
        b.fill(cheek,70,2664,cheek,72,2664,BRICK)
        b.set(cheek,73,2664,'dark_oak_stairs[half=top,facing='+face+']')
        b.set(cheek,74,2664,SLATE)
        b.set(cheek,74,2663,'deepslate_tile_stairs[facing=south]')
    b.fill(1124,73,2663,1126,73,2663,'spruce_log[axis=x]')
    b.fill(1123,74,2663,1127,74,2663,SLATE)
    b.fill(1123,74,2662,1127,74,2662,SLAB)
    b.fill(1122,75,2664,1128,75,2664,'deepslate_tile_stairs[facing=south]')
    b.fill(1122,75,2666,1128,75,2666,'deepslate_tile_stairs[facing=north]')


def east_bank_mouth(s):
    """样1203、样001-2。弓河东头，北门南翼和三间东山以外的两段收墙。"""
    # 墙端各留两格以上的岸路，水口不封。顺原端头各续两格，接既有墙心。
    for u,v,w in ((189,23,24),(191,46,47)):
        s.flat(u,v,u,w,BRICK)
        if u==189:
            # 总墙在东侧盖过第一格，檐瓦只伸到墙面。
            s.f(u,69,v,u,70,w,'tuff')
            s.f(u,71,v,u,74,w,'red_terracotta')
            s.flat(u,v,u,w,SLATE,75)
            s.flat(u-1,v,u-1,w,SLAB,75)
            s.put(u+1,75,w,SLAB)
        else:
            s.wall(u,v,u,w)
        end=w if u==189 else v
        s.put(u,69,end,'polished_andesite')
        s.put(u,70,end,'andesite')
        s.put(u,75 if u==189 else 74,end,'polished_deepslate')
    # 东三间西山外的小门。沿旧门楣添前后檩、托木与两坡瓦，门洞不下压。
    for q in (-1,1):
        face='north' if q==1 else 'south'
        s.flat(161,48+q,165,48+q,'spruce_log[axis=x]',74)
        s.flat(161,48+2*q,165,48+2*q,'deepslate_tile_stairs[facing='+face+']',75)
        s.flat(161,48+q,165,48+q,SLATE,75)
        for u in (161,165):
            s.flat(u,46,u,50,'dark_oak_log[axis=z]',74)
            s.put(u,73,48+q,'spruce_stairs[facing='+face+',half=top]')
            s.put(u,75,48+q,'polished_deepslate')
    s.flat(161,48,165,48,SLATE,75)
    s.flat(161,48,165,48,SLAB,76)


def west_bank_five(s):
    """样017-4-2。吉祥所墙东、后天不老隔水西岸的纵屋，南北两段窄于屋身。"""
    # 狭岸随现有土坡收进。台面不迈入水，东柱脚下仅托至岸石，不垫河底。
    axes=(-12,-7,-2,2,7,12)
    s.f(-3,70,-12,3,80,12,'air')
    s.flat(-3,-12,3,12,BRICK,68)
    s.flat(1,-8,3,12,'andesite',67)
    s.flat(-3,-12,3,12,'spruce_planks',69)
    for q in (-1,1):
        u=3*q
        s.flat(u,-12,u,12,'polished_andesite',69)
        s.flat(u,-12,u,12,'dark_oak_log[axis=z]',74)
        s.flat(2*q,-12,2*q,12,'spruce_log[axis=z]',75)
        for v in axes:
            s.put(u,70,v,'polished_andesite')
            s.f(u,71,v,u,73,v,FRAME)
            s.put(2*q,73,v,'spruce_stairs[facing='+('east' if q>0 else 'west')+',half=top]')
        # 两侧窄分格只表现柱、低槛和横枋，不指定墙门、匾名或用途。
        for a,b in zip(axes,axes[1:]):
            s.flat(u,a+1,u,b-1,'spruce_slab',70)
            if a in (-12,7):
                s.flat(u,a+1,u,b-1,'dark_oak_fence',71)
                s.flat(u,a+1,u,b-1,'spruce_slab[type=top]',70)
    for v in axes:
        s.flat(-3,v,3,v,'dark_oak_log[axis=x]',74)
        s.flat(-3,v,3,v,'polished_andesite',69)
        for u in (-1,1):
            s.put(u,75,v,FRAME)
            s.put(u,76,v,WOOD)
    for v in (-12,12):
        for u in (-2,2):
            s.f(u,70,v,u,73,v,FRAME)
        s.flat(-2,v,2,v,WOOD,75)
        s.flat(-1,v,1,v,PLASTER,76)
        s.put(0,77,v,WOOD)
    # 西檐越过墙筒外侧的压顶，南端与原门罩留缝。横梁上设檩托。
    for u in range(-4,5):
        h=78-(abs(u)+1)//2
        s.flat(u,-13,u,13,SLAB if abs(u) in (2,4) else SLATE,h)
        if abs(u) in (1,3):
            s.flat(u,-13,u,13,'spruce_log[axis=z]',h-1)
    s.flat(0,-13,0,13,'dark_oak_log[axis=z]',77)
    s.flat(0,-13,0,13,SLAB,79)
    # 南端三小段向西错入旧门外，北端按冻存山脚的三个高差各嵌一步。
    for v in (-13,-16,-19):
        y=70+(-13-v)//3
        s.flat(-1,v,1,v,BRICK,y-1)
        s.flat(-1,v,1,v-(1 if v==-19 else 2),'air',y+1)
        s.flat(-1,v,1,v,'stone_brick_stairs[facing=north]',y)
        s.flat(-1,v-1,1,v-1,STONE,y)
        if v!=-19:
            s.flat(-1,v-2,1,v-2,'andesite',y)
    s.flat(-1,13,1,13,BRICK)
    s.flat(-1,13,1,13,'stone_brick_stairs[facing=north]',69)
    for v,x in ((14,0),(16,-1),(18,-1)):
        s.flat(x-1,v,x+1,v,STONE)
        s.flat(x-1,v+1,x+1,v+1,'andesite')
    s.flat(-2,20,0,20,STONE)
    west_bank_short_bays(s)


def west_bank_short_bays(s):
    """样017-4-2与故宫书00003892。五间南北各接三小格，南段偏西。"""
    # 北面三折踏步沿原脚位。试装地面比上层平台低四格，填实阶下直至原岸土。
    # 小格取开敞廊架，瓦顶、柱础、阶高与转下方式均为推配。北止于原横墙以前。
    hx,hz='spruce_log[axis=x]','spruce_log[axis=z]'
    post='stripped_spruce_log'
    rock='andesite'
    for v,h in ((-14,70),(-15,70),(-16,70),(-17,71),(-18,71),(-19,71),(-20,72)):
        s.f(-1,69,v,1,h-1,v,rock)
        s.flat(-1,v,1,v,BRICK,h-1)
    for v in range(-21,-12):
        h=72 if v<=-19 else 71 if v<=-16 else 70
        for u in (-2,2):
            if u==2 and v in (-19,-20):
                continue
            s.f(u,69,v,u,h-1,v,BRICK)
            s.put(u,h,v,'polished_andesite')
        if v==-21:
            s.f(-1,69,v,1,71,v,BRICK)
            s.flat(-1,v,1,v,STONE,72)
            s.flat(-1,v,1,v,'spruce_fence',73)
        if v not in (-21,-18,-15):
            s.put(-2,h+1,v,'spruce_fence')
            if v>-19:
                s.put(2,h+1,v,'spruce_fence')
    # 东侧利用现有高岸收三级，东出两格宽。只触干地，不推定与北面墙线有门。
    for v in (-20,-19):
        for u in (2,3,4):
            h=74-u
            s.f(u,69,v,u,h-1,v,rock)
            s.put(u,h,v,'stone_brick_stairs[facing=west]')
    for v in (-21,-18):
        for u in (3,4):
            h=74-u
            s.f(u,69,v,u,h-1,v,BRICK)
            s.put(u,h,v,STONE)
            s.put(u,h+1,v,'stone_brick_slab')
    for v in (-21,-18,-15):
        h=73 if v==-21 else 72 if v==-18 else 71
        for u in (-2,2):
            s.f(u,h,v,u,75,v,post)
            s.put(u,76,v,hz)
        s.flat(-1,v,1,v,hx,76)
    for v in range(-21,-12):
        for u in (-2,2):
            if v not in (-21,-18,-15):
                s.put(u,76,v,hz)
            if v<-13:
                s.put(u,77,v,SLAB)
                s.put(u//2,77,v,SLATE)
        if v<-13:
            s.put(0,77,v,hz)
            s.put(0,78,v,SLAB)
    # 南三跨在旧门前西偏。第三跨错脊，西边小檐止于门罩下，门前仍有横向通口。
    for v in (15,18,21):
        c=0 if v<21 else -1
        for u in (-2,c+2):  # 西檐挑一格，收柱让出墙东旧巷
            if v==18 and u==2:
                s.put(u,68,v,rock)
            s.put(u,69,v,STONE)
            s.f(u,70,v,u,72,v,post)
        s.flat(c-2,v,c+2,v,hx,73)
    for v in range(13,22):
        c=0 if v<19 else -1
        for u in (c-2,c+2):
            if v not in (15,18,21):
                s.put(u,73,v,hz)
            s.put(u,74,v,SLAB)
            s.put((u+c)//2,74,v,SLATE)
        s.put(c,74,v,hz)
        s.put(c,75,v,SLAB)
    s.flat(-3,18,2,18,hx,73)
    s.put(-1,75,18,SLAB)
    # 补南口砖面。两边入口的半级踏石随坡落在原干岸上，避水下、岸缘与旧门基。
    for v in (19,20):
        s.put(1,68,v,rock if v%2 else STONE)
    s.flat(-1,21,0,21,BRICK)
    for u,v,h in ((5,-16,69),(7,-13,68),(6,-11,68),(3,15,68),(2,19,68)):
        s.put(u,h,v,'andesite_slab')
    for v in range(-11,15):
        if v in (-6,-1,3):
            continue
        s.put(4,68,v,('gravel','andesite','coarse_dirt')[(v+v//5)%3])
    for u,v in ((5,-15),(5,-14),(5,-13),(6,-13),(5,-11),(3,14)):
        s.put(u,68,v,rock)


def shoushan_return(s):
    """寿山南口转入后门。图20取道咸复原线，台明仍用样001-2的高差。"""
    # 569页33图20北面通阶对明间和两次间。资料5页26图13的一间阶为另一复原意见。
    # 净宽从两侧次间外柱各收半柱，垂带压在柱线。沿用原阶朝南上、两格高，门扇不移。
    stair(s,0,-102,13,-1,2)
    s.flat(-14,-103,14,-102,BRICK,68)
    for q in (-1,1):
        # 阶后压沿和两旁整石，外翼仍有三格冰裂纹散水，踏下不再叠一级。
        s.flat(q*6,-101,q*13,-101,STONE,70)
        for i in (5,14):
            s.put(q*i,70,-101,PALE)
        s.put(q*14,68,-104,PALE)
        s.put(q*15,68,-102,'polished_andesite')
        s.put(q*15,68,-103,'polished_andesite')
        s.put(q*15,68,-104,'andesite')
    # 旧蹬道南口止在后金柱最西一缝以北，向东折到后阶的西头。
    # 一线由散水外侧走，错缝灰石与砖交接，既有山脚不削，未证水渠处不作沟。
    for u in range(-28,-13):
        s.put(u,68,-106,'stone' if u in (-28,-22,-21,-16) else 'andesite')
        s.put(u,68,-105,STONE if u in (-24,-23,-19,-18) else 'polished_andesite')
        if u<-15:
            s.put(u,68,-107,BRICK if u not in (-25,-21,-17) else 'stone')
    for u in range(-13,-9):
        s.put(u,68,-105,'andesite')
        s.put(u,68,-104,STONE if u in (-13,-10) else 'polished_andesite')
    # 两口平石止在卵石路、散水的边上。南口中央保留旧登记脚位。
    for u in (-52,-44):
        s.put(u,68,-148,'tuff')
        s.put(u,68,-149,'stone')
    for u in (-36,-28):
        s.put(u,68,-106,'andesite')
        s.put(u,68,-105,'stone')


def shoushan_west_spurs(s,face):
    """样1203、故宫书00005462。西山口东肩的散石分四处，不接成石墙。"""
    # 在原有山体格内嵌入石根。每个数为石面高出原土面的半格数，0 只露石皮。
    # 取北条、腰石、南侧两小组的相对位置，外轮廓与石理推拟。
    beds=(
        (-79,-142,'north',(
          '     00110',
          '  01122332100    0',
          ' 01244422321112321',
          '0022233124444211',
          '   01    22331',
          '          00')),
        (-78,-134,'west',(
          '        0  1',
          '    01112232110',
          '  012244433211',
          '011345533100',
          '012333210',
          '   110')),
        (-86,-128,'east',(
          '  0   00',
          '  111 211',
          '01232114520',
          '01144225421',
          '022211  10',
          ' 1010')),
        (-74,-122,'south',(
          '       011',
          '    0123431',
          '  012334320',
          ' 12343210',
          '  11110',
          '  0')))
    for u,v,side,rows in beds:
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c==' ':continue
                x,z=u+i,v+j
                if (x,z) not in face:continue
                h=68+face[x,z]
                def block(y):return s.b.get(s.x+x,y,s.z+z)
                lift=int(c)
                if block(h) not in ('grass_block','coarse_dirt'):continue
                if any(block(y) for y in range(h+1,h+2+lift//2)):continue
                # 在土中最多咬入一层。上冒的薄层错开半格，石脸留凹处和青苔斑。
                if h>=70 and block(h-1)=='dirt':s.put(x,h-1,z,'tuff')
                seam=(x//3-z//2)%7
                low='mossy_cobblestone' if h<=70 and seam==3 else 'tuff' if seam in (0,1,4) else 'andesite'
                s.put(x,h,z,low)
                for dy in range(1,lift//2+1):
                    rock=('stone','stone','andesite','tuff','andesite')[(x//2+z//3+dy)%5]
                    if dy==1 and lift>=4 and (x+2*z)%3==0:
                        rock='andesite_stairs[facing='+side+',half=top]'
                    s.put(x,h+dy,z,rock)
                if lift%2:
                    cap='andesite_slab' if seam<=2 else 'stone_slab'
                    if lift==1 and low=='mossy_cobblestone':cap='mossy_cobblestone_slab'
                    s.put(x,h+1+lift//2,z,cap)


def shoushan_east_rocks146(s,face):
    """书00003892、样001-2。廊北两段低石，东段沿山脚斜收至洞明堂西北，石层推拟。"""
    # 原土面上选石皮、半级和整块挑头。两丛之间留草坡，旧石笋、松根与石蹬道不动。
    # 坐标从正大光明原点起算。空格保土，0 露石，余数是高出原坡的半格数。
    beds=(
        (37,-115,(
         '        00',
         '    0011210',
         '  012211100',
         ' 01 222321',
         '  010 00121',
         '    0122110',
         '       000')),
        (53,-116,(
         '         00',
         '        0011',
         '       011210',
         '    0 0123321',
         '   001 22110',
         '  012321 0',
         ' 0 1210',
         ' 00100')),
        (61,-121,(
         '              00',
         '          0112100',
         '        0011 0120',
         '      01122101210',
         '     12221  01220',
         '   01210  012210',
         '   00  0111 00',
         '     011220',
         '     001  0')))
    for x0,z0,rows in beds:
        for j,row in enumerate(rows):
            for i,t in enumerate(row):
                if t==' ':continue
                u,v=x0+i,z0+j
                if (u,v) not in face:continue
                y=68+face[u,v]
                def get(h):return s.b.get(s.x+u,h,s.z+v)
                if get(y) not in ('grass_block','coarse_dirt'):continue
                if any(get(h) not in (None,'air') for h in (y+1,y+2)):continue
                # 根石顺山层咬入，露面作低卧横石。尖端用倒阶收半格，不悬挑越路。
                k=(u//3+v//2)%6
                if y>=70 and get(y-1)=='dirt':
                    s.put(u,y-1,v,'tuff' if k%2 else 'andesite')
                mat=('stone','tuff','andesite','andesite','stone','tuff')[k]
                if y<=70 and (u-2*v)%7==1:mat='mossy_cobblestone'
                s.put(u,y,v,mat)
                n=int(t)
                if n>=2:
                    block='stone' if k in (1,2,5) else 'andesite'
                    if n==2 and j+1<len(rows) and not rows[j+1][i:i+1].strip():
                        block+='_stairs[half=top,facing=north]'
                    s.put(u,y+1,v,block)
                if n%2:
                    cap='stone_slab' if k%3 else 'andesite_slab'
                    if n==1 and mat=='mossy_cobblestone':cap='mossy_cobblestone_slab'
                    s.put(u,y+1+n//2,v,cap)
    # 考古记洞明堂砖散水、爬山廊卵石散水各一尺八寸。转角随台明推一格，
    # 北至堂后原砖带，南止在廊北原卵石，不推作暗渠，不移堂后阶。
    s.flat(80,-112,80,-102,BRICK,68)
    s.flat(81,-111,81,-100,'andesite',68)
    # 廊北台沿下按柱线坐石。地上一级的柱脚、踏面保留。
    s.flat(37,-100,80,-100,'andesite',68)
    for u in (42,48,53,60,66,72,77):
        s.put(u,68,-100,'polished_andesite')


def shoushan(s):
    """样001-2的殿后山脚、1933年测图的中段叠石、2004年勘探分段。西口和石蹬道分列。"""
    # 横坐标、北趾、脊线、南趾、土脊离地格高。脚面69，土脊取中部约6.3米，
    # 东约1.5至2米。西北折峰在本区外，仅接前湖南岸一段。北凹处留望山石肩。
    sections=(
        (-87,-138,-131,-121,1),(-82,-141,-132,-120,3.5),
        (-73,-144,-131,-119,4),(-65,-144,-129,-117,3.5),
        (-57,-143,-128,-116,4.5),(-50,-144,-127,-114,4),
        (-42,-145,-126,-111,6),(-35,-145,-124,-109,8),
        (-26,-145,-122,-108,9),(-16,-144,-122,-108,11.5),
        (-7,-145,-125,-107,12),(3,-145,-125,-107,12.7),
        (10,-145,-126,-107,12),(17,-145,-127,-108,11),
        (25,-143,-127,-109,10),(32,-141,-125,-109,8),
        (42,-134,-121,-108,6),(50,-128,-118,-108,5),
        (57,-122,-116,-110,4),(62,-121,-116,-110,4),
        (69,-120,-115,-109,3),(74,-120,-115,-109,3.5),
        (77,-121,-116,-110,2))
    def section(u):
        for a,b in zip(sections,sections[1:]):
            if a[0]<=u<=b[0]:
                t=(u-a[0])/(b[0]-a[0])
                return tuple(i+(j-i)*t for i,j in zip(a[1:],b[1:]))
    face={}
    for x in range(-87,78):
        north,mid,south,ht=section(x)
        for z in range(round(north),round(south)+1):
            p=(z-mid)/((south-mid if z>mid else mid-north)+1)
            h=ht*(1-abs(p)**1.20)
            h+=.30*sin(x*.69+z*.34)+.22*sin(x*.27-z*.53)
            # 北坡两壁夹浅凹。西肩能平视石笋根脚，峰背仍然封住殿门。
            if -38<=x<1 and z<mid+4:
                cut=abs(z-(-138+(x+28)*.46))
                h=min(h,6.2+.27*cut+.52*max(0,cut-2)+max(0,x+5)*1.24)
            face[x,z]=max(1,min(13,round(h)))
    # 晚图中贴殿后廊的石面西密东疏。南看横石压脚，上层有断有续。
    def bank(u,v,a,b,ht,fall):
        for i in range(-a,a+1):
            for j in range(-b,b+1):
                x,z=u+i,v+j+i//fall
                if (x,z) not in face:continue
                k=(i/(a+1))**2+(j/(b+1))**2
                if k>1:continue
                face[x,z]=max(face[x,z],ht-round(k*ht*.52))
    for row in ((-32,-115,5,3,6,5),(-24,-114,6,3,7,5),(-16,-116,6,4,9,-5),
                (-7,-113,7,3,8,6),(1,-114,6,4,9,-4),(8,-115,5,3,8,-5),
                (14,-116,4,2,7,4),(23,-116,6,3,7,5),(29,-115,4,3,6,-4),
                (38,-115,5,2,5,-6),(47,-116,5,2,4,-6)):
        bank(*row)
    # 在土脊上收出石蹬道两壁。保有前后原阶，东肩的浅鞍接原有观山处。
    def ramp(z):
        return -32-round((-105-z)*16/44),min(z+149,-105-z)
    for z in range(-147,-105):
        x,j=ramp(z)
        rise=min(6,j//3)
        for i in range(-3,4):
            face.pop((x+i,z),None)
        for q in (-1,1):
            for k in range(4,9):
                u=x+q*k
                d=min(j//2,round(2.5+sin((z+3*q)/3)+.65*q))
                top=rise+max(0,d-k+4)
                if top:face[u,z]=max(face.get((u,z),0),top)
    for v,a,b in ((-140,-31,-29),(-139,-33,-27),(-138,-33,-27),(-137,-34,-27),
                  (-136,-35,-29),(-135,-35,-30),(-134,-36,-30),(-133,-38,-31),
                  (-132,-37,-33)):
        for u in range(a,b+1):
            h=5 if u<=-36 or v==-140 else 6
            if u in (a,b) and v not in (-139,-138,-137,-133):h-=1
            face[u,v]=h
    # 蹬道退身处以两肩接地，不在山里另挖隧洞。
    for u,v in ((-38,-134),(-37,-134),(-38,-132),(-37,-132)):
        face[u,v]=5
    def stone(x,y,z):
        # 横薄层在肩部断开，石脚以暗色为主。
        a=(y+x//6-z//4)%7
        if y<=70 and a==1:return 'mossy_cobblestone'
        return ('stone','andesite','tuff','andesite','stone','stone','tuff')[a]
    for (x,z),h in face.items():
        edge=-147<=z<=-106 and abs(x-ramp(z)[0])<=6
        rock=(edge and x>=ramp(z)[0]-4) or (
            -36<=x<43 and -130<z<-107 and
            (h>=5 or h>=2 and sin(x/4-z/5)>.03))
        if -38<=x<=-27 and -140<=z<=-131:rock=True
        y=h+68
        if h>=2:s.f(x,69,z,x,y-1,z,'dirt')
        if rock:
            for k in range(max(69,y-4),y+1):
                s.put(x,k,z,stone(x,k,z) if k<y or x>-27 else 'andesite')
        else:
            s.put(x,y,z,'grass_block' if sin((x+z)/3)+sin(z*.82)<1.48 else 'coarse_dirt')
    s.put(-36,74,-133,'andesite_slab')
    # 东尾退向爬山廊，北侧缓地让出湖畔旧甬路。山脚外归平地，防止自动起坡。
    for u in range(42,78):
        for v in range(-142,-106):
            if (u,v)not in face:
                s.put(u,68,v,'grass_block' if (u*3+v)%17 else 'coarse_dirt')
    # 1933 年测绘将石蹬道画成斜列露天踏步，2004 年探长24.3、宽约3.3米。
    # 南北相差44格，东西16格，斜向垂宽约6.58格。层级与收边推拟。
    for z in range(-147,-105):
        x,j=ramp(z)
        rise=min(6,j//3)
        y=68+rise
        for i in range(-3,4):
            u=x+i
            if rise:s.f(u,68,z,u,y-1,z,'tuff')
            if rise and j%3==0 and j<=18:
                facing='north' if z>-127 else 'south'
                # 踏面同宽，石色分段。借1933年图上两侧点石收边，不设扶栏或拱顶。
                base='stone' if abs(i)==3 else 'polished_andesite' if (i+j//3)%5==0 else 'andesite'
                mat=base+'_stairs[facing='+facing+']'
            else:
                mat='stone' if abs(i)==3 else 'andesite' if (i+z)%4 else 'polished_andesite'
            s.put(u,y,z,mat)
        # 两沿以山体原高度分出碎石咬合的边。北坡东侧去观山处的豁口不占。
        for q in (-1,1):
            u=x+q*4
            if (u,z) not in face or (q==1 and -135<=z<=-131):
                continue
            top=68+face[u,z]
            for k in range(y+1,top+1):
                sty=stone(u,k,z)
                if k==top:
                    sty='tuff' if (z+q)%4 in (0,1) else 'stone'
                elif (k+z//3+q)%5==1:
                    sty='cobblestone' if k>70 else 'mossy_cobblestone'
                s.put(u,k,z,sty)
    # 样001-2殿后密石、1933年测图石脚及绢本石笋。只据画面取主次，
    # 不由写意高峰反推绝对高度。每笋逐层在石脚上偏移，底部咬入山面。
    def pinnacle(x,z,top,lean,side):
        base=68+face[x,z]
        for y in range(base-2,top+1):
            t=max(0,y-base)/max(top-base,1)
            a=x+round(t*lean)
            b=z+round(t*side)
            r=2 if t<.36 else 1
            for i in range(-r,r+1):
                for j in range(-r,r+1):
                    u,v=a+i,b+j
                    if (u,v)not in face or abs(i)+abs(j)>r+1:continue
                    if t>.72 and abs(i)+abs(j)>1:continue
                    if t>.90 and (i or j):continue
                    if y<=68+face[u,v]:continue
                    # 石筋随石笋纵起，内凹部压暗。
                    m=('andesite','stone','andesite','tuff','stone')[(i*2+j+x)%5]
                    if y==base+2 and j>0:m=stone(u,y,v)
                    s.put(u,y,v,m)
        s.put(x+lean,top+1,z+side,'andesite_slab')
    for row in ((-50,-127,76,-1,0),(-31,-121,79,0,-1),(-25,-119,80,1,0),
                (-17,-123,84,1,0),(-11,-121,82,0,-1),(-6,-124,87,0,-1),
                (0,-121,91,-1,0),(5,-123,83,0,-1),(12,-122,84,1,0),
                (19,-124,87,-1,0),(23,-122,83,0,1),(31,-121,82,0,-1),
                (38,-120,79,-1,0),(45,-118,77,0,0),(54,-117,75,1,0)):
        pinnacle(*row)
    # 后廊近看的一层层卧石。石皮止于山脚，留足两道门前净地。
    for x,z,n in ((-33,-113,3),(-26,-110,4),(-23,-113,5),(-18,-110,4),
                  (-12,-112,4),(-8,-110,5),(-4,-109,3),(1,-109,4),
                  (6,-111,4),(10,-113,3),(17,-112,3),(22,-111,6),
                  (26,-114,4),(34,-111,4),(42,-113,4)):
        for i in range(n):
            u=x+i
            if (u,z) not in face:continue
            y=69+face[u,z]
            s.put(u,y,z,'andesite_slab' if i not in (0,n-1) else 'stone_slab')
    # 遗址南坡露石呈横向短层，突起处压着窄缝。随坡生根，前唇错出半层。
    for u,v,n,k in ((-29,-113,4,2),(-23,-111,4,1),(-16,-113,6,2),(-10,-111,5,2),
                    (-6,-110,4,2),(-5,-110,3,4),(1,-111,4,2),(4,-112,3,3),
                    (11,-112,5,2),(17,-114,4,1),(25,-112,4,2),(34,-114,3,1)):
        for j in range(n):
            a=u+j
            lo=face.get((a,v+1),0)+68
            hi=face[a,v]+68
            if hi<=lo:continue
            y=min(hi,lo+k)
            t='andesite' if (a+y)%3 else 'stone'
            if y>=lo+2 and j%3:
                s.put(a,y-1,v+1,'tuff')
            if y<hi and (y>lo+1 or j==n-1):
                s.put(a,y,v+1,t+'_slab[type=top]')
            else:
                s.put(a,y,v+1,t)
    # 疏落石根接土趾。后檐一线和北侧眺望口不植高木。
    for u,v,n in ((-26,-108,4),(-18,-108,2),(-13,-108,3),(-10,-109,3),
                  (-4,-108,3),(1,-108,3),(6,-109,5),(15,-110,3),
                  (17,-111,4),(23,-110,4),(29,-112,3),(35,-112,4),
                  (-18,-132,4),(-12,-134,2),(1,-136,4),(15,-139,3),
                  (-68,-140,3),(-60,-130,4),(-51,-139,3),(55,-113,3)):
        for j in range(n):
            a=u+j
            y=face.get((a,v),0)+68
            if y<=68 or s.b.get(s.x+a,y+1,s.z+v) is not None:continue
            if j==0 or (a+v)%7==1:
                s.put(a,y,v,'moss_block')
                if j==0:s.put(a,y+1,v,'moss_carpet')
            else:
                t=('mossy_cobblestone_slab','andesite_slab','stone_slab')[(u+v+j)%3]
                s.put(a,y+1,v,t)
    # 画本与道光御驾图中的疏松。错开树冠，保留后门向上的山石视线。
    def pine(u,v,h,d,e):
        floor=69+face[u,v]
        def limb(a,y,b,i,Y,j):
            s.b.branch(s.x+a,y,s.z+b,s.x+i,Y,s.z+j,'spruce_wood')
        limb(u,floor,v,u,floor+h//2,v)
        limb(u,floor+h//2,v,u+d,floor+h-2,v+e)
        for a,b,dy,r in ((-3,0,-4,3),(2,1,-3,3),(-1,-2,-2,2),(d,e,0,2)):
            x=u+a;z=v+b;y=floor+h+dy
            limb(u+d,floor+h-2,v+e,x,y,z)
            for i in range(-r,r+1):
                for j in range(-r,r+1):
                    if i*i+j*j>r*r+1:continue
                    for k in range(2 if abs(i)+abs(j)<r else 1):
                        if s.b.get(s.x+x+i,y+k,s.z+z+j) in (None,'air'):
                            s.put(x+i,y+k,z+j,'spruce_leaves[persistent=true]')
    for row in ((-80,-133,8,1,0),(-71,-126,9,-1,1),(-61,-134,8,1,0),
                (-59,-122,9,-1,0),(4,-135,7,-1,1),(29,-133,8,-1,0),
                (-25,-114,8,1,0),(-13,-115,8,1,-1),
                (8,-115,8,-1,0),(16,-116,9,1,0),(32,-116,8,1,-1),
                (49,-119,8,-1,0),(63,-115,7,1,0),(70,-116,9,-1,1)):
        pine(*row)
    # 卵石路西宽东窄。西口土路约五米，在山口内宽十格，南端接原路。
    s.flat(-95,-150,92,-149,'gravel')
    for u in range(-95,93):
        w=6 if u<-32 else 4 if u<31 else 2
        edge=(u+95)%10<w or -51<=u<=-45
        s.put(u,68,-148,'gravel' if edge else 'coarse_dirt')
    s.flat(-95,-147,-93,-96,'gravel')
    for v in range(-147,-105):
        n=min(7,(-106-v)//2+1)
        for i in range(-min(2,n),3+max(0,n-2)):
            u=i-95
            mat='coarse_dirt' if (v//4+i*2+u//3)%9 in (0,1,2) else 'packed_mud'
            if i in (-2,7) or (u+3*v)%19==3:mat='rooted_dirt'
            if i in (-1,6) and (v+i)%5<2:mat='coarse_dirt'
            s.put(u,68,v,mat)
    # 沿山的横路与五尺散水平接。北阶两侧保留三排错缝，阶下仍以整砖承托。
    for v in (-105,-104,-103):
        for u in range(-94,42):
            if v==-105 or abs(u)>37 or s.b.get(s.x+u,69,s.z+v) not in (None,'air'):
                s.put(u,68,v,BRICK)
    # 569图32。含两端缓步，南北投影46格，东西错16格。口外保留贴岸横向卵石路。
    # 中间七列保持原面，南端搭接后檐散水，两端平接不另加台阶。
    for z in (-149,-148,-105,-104):
        x,_=ramp(z)
        for i in range(-3,4):
            if z==-105 and i in (-2,0,2):
                continue  # 南口石块咬入横路，错缝保留原站脚
            mat='stone' if abs(i)==3 else 'andesite'
            if i==(z%3)-1:mat='polished_andesite'
            s.put(x+i,68,z,mat)
    # 图32的1933年测图中，蹬道西侧为贴坡一列点石，东边与成片叠石相接。
    # 将西壁几段外肩露出的土顶换成石，石唇顺坡向里落半格。路面七列不占。
    for z in range(-147,-105):
        x,j=ramp(z)
        if -144<=z<=-141 or -135<=z<=-130 or -125<=z<=-122 or -118<=z<=-115 or -111<=z<=-109:
            u=x-5
            top=68+face[u,z]
            tile='andesite' if z in (-144,-141,-134,-132,-124,-122,-116,-110) else 'stone'
            s.put(u,top,z,tile)
            if z in (-143,-135,-131,-124,-117,-111):
                s.put(u,top+1,z,tile+'_slab')
        # 夹壁下截保留整石，口内收肩，北坡向东上望山石肩的缺口不封。
        for q,ends in ((-1,(-145,-142,-141,-139,-134,-130,-125,-123,-120,-119,-111)),
                       (1,(-144,-140,-138,-136,-130,-129,-126,-123,-119,-116,-115,-111,-109))):
            if z not in ends:continue
            u=x+4*q
            top=68+face[u,z]
            if top<=69+min(6,j//3) or s.b.get(s.x+u,top+1,s.z+z) not in (None,'air'):continue
            mat='andesite' if z in (-142,-141,-136,-129,-125,-116,-111) else 'stone'
            s.put(u,top,z,mat+'_stairs[facing='+('west' if q<0 else 'east')+']')
            if top>=71+min(6,j//3):
                s.put(u,top-1,z,'tuff' if z%3 else 'cobblestone')
    # 遗址南面有水平短石层。壁心内凹半格，坡面石趾仍齐原净宽。
    # 沿石的分缝、口旁低石均为转译，不把测图上的横笔当作级数。
    for q,v,V,h in ((-1,-143,-141,72),(-1,-126,-124,76),(-1,-122,-122,75),
                    (1,-137,-136,74),(1,-131,-129,76),(1,-128,-127,77),
                    (1,-120,-120,75),(1,-118,-117,74),(1,-115,-114,73),(1,-113,-112,72)):
        faceout='east' if q==1 else 'west'
        for z in range(v,V+1):
            u=ramp(z)[0]+4*q
            s.put(u,h,z,'andesite_stairs[half=top,facing='+faceout+']')
    for u,v in ((-52,-148),(-36,-106),(-28,-106)):
        s.put(u,69,v,'andesite_slab' if u in (-52,-28) else 'stone_slab')
    shoushan_west_spurs(s,face)
    shoushan_east_rocks146(s,face)
    shoushan_return(s)
    s.mark('寿山石洞',-32,-105)


def zhengda_tiao(s):
    """正大光明殿檐口。蓝格本页29挑簷桁、页63角科。
    只在既有柱头与平身承托之间接通木色，保留上层整瓦、角起与原有金色。
    """
    def at(i,h,j):
        return s.b.get(s.x+i,h,s.z-84+j)
    for q in (-1,1):
        # 山墙已退入四格，廊外柱线上方只留额枋。沿用南檐枋色，避开原雀替。
        for j in range(-15,16):
            if at(36*q,80,j)==PLASTER:
                s.put(36*q,80,-84+j,'cyan_terracotta')
        for j in (-16,-12,-6,0,6,12,16):
            for i in range(32,37):
                if at(i*q,80,j)==FRAME:
                    s.put(i*q,80,-84+j,'dark_oak_log[axis=x]')
        for i in range(-36,37):
            if at(i,82,18*q)==SLATE and at(i,83,18*q)==SLATE:
                s.put(i,82,-84+18*q,'stripped_warped_stem[axis=x]')
        for j in range(-16,17):
            if at(38*q,82,j) in (None,'air') and at(38*q,83,j)==SLATE:
                s.put(38*q,82,-84+j,'stripped_warped_stem[axis=z]')
        for t in (-1,1):
            # 两列承檐枋在角科上会合，翼角仍比平直段高。
            if at(37*q,82,17*t) in (None,'air') and at(37*q,81,17*t)=='warped_planks':
                s.put(37*q,82,-84+17*t,'mangrove_planks')
            if at(38*q,83,18*t) in (None,'air') and at(38*q,84,18*t)==SLATE:
                s.put(38*q,83,-84+18*t,'dark_prismarine_slab[type=top]')


def zhengda_gong(s,cols):
    """正殿柱头和平身科。数量、出跳取近似，不套同治清册斗口。"""
    def course(side,k,sign,axes):
        def at(u,v,y,mat):
            a,b=(k+sign*v,u) if side else (u,k+sign*v)
            s.put(a,y,b,mat)
        # 青绿额枋上设栱眼壁，起承檐枋。小金饰限制在铺作内部。
        for i in range(axes[0],axes[-1]+1):
            at(i,0,81,'warped_planks')
            at(i,1,82,'mangrove_planks')
        for a,b in zip(axes,axes[1:]):
            m=(a+b)//2
            for i in range(a+2,b-1):
                at(i,0,81,'cyan_terracotta')
            if b-a>=6:
                at(m,0,81,'blue_terracotta')
                at(m,1,81,GREEN)
                for n in (-1,1):
                    at(m+n,1,81,'dark_prismarine_slab[type=top]')
                at(m,2,82,'warped_planks')
        for u in axes:
            at(u,0,80,RED)
            at(u,1,80,GREEN)
            for i in (-1,0,1):
                at(u+i,1,81,'warped_planks' if i else 'yellow_terracotta')
                at(u+i,2,82,GREEN)
            at(u,2,81,'dark_prismarine_slab[type=top]')
    for q in (-1,1):
        course(False,-84+16*q,q,(-36,*cols,36))
        course(True,q*36,q,(-100,-96,-90,-84,-78,-72,-68))


def xianliang_bays(s):
    """二宫门檐下。样001-2、569图22及25。八檩用书中复原方案，细色推拟。"""
    # 抬高原先两道中断的横木，随卷棚逐层收进，尽端抵木山花。
    ax=FRAME+'[axis=x]'
    az=FRAME+'[axis=z]'
    for u in (-11,-4,4,11):
        s.flat(u,-5,u,11,az,78)
        for v in (-1,7):s.put(u,79,v,FRAME)
        s.flat(u,-1,u,7,az,80)
        for v in (2,4):s.put(u,81,v,FRAME)
        s.flat(u,2,u,4,az,82)
    for a,b in ((-15,-12),(-10,-5),(-3,3),(5,10),(12,15)):
        for v in (4,7):s.flat(a,v,b,v,'air',78)
    for v,y in ((-5,78),(-3,78),(-1,80),(2,82),(4,82),(7,80),(9,78),(11,78)):
        s.flat(-15,v,15,v,ax,y)
    # 后金柱处上槛封至檩下，两端固接山墙。上层两条红板收住原有断口。
    for q in (-1,1):
        s.flat(q*12,-1,q*17,-1,ax,78)
    s.flat(-15,-1,15,-1,'mangrove_planks',79)
    # 后檐按前檐同一柱线收小原整块。柱旁雀替与檐枋分色，不加斗栱。
    cols=(-18,-11,-4,4,11,18)
    for u in cols:
        s.put(u,76,-5,RED)
        s.put(u,76,-6,'dark_prismarine_stairs[half=top,facing=south]')
        s.put(u,77,-6,'warped_planks')
        for dx in (-1,1):s.put(u+dx,76,-6,'air')
    for q in (-1,1):
        s.put(q*19,76,-5,'air')
        s.put(q*19,76,11,'air')
    for i,(a,b) in enumerate(zip(cols,cols[1:])):
        for v in (-5,11):
            if v==11 and i==2:continue  # 正面明间保留匾框和背枋
            for u in range(a+1,b):
                j=min(u-a,b-u)
                color=('warped_planks' if j==1 else 'cyan_terracotta' if j==2 else
                       'blue_terracotta' if i==2 else 'brown_terracotta')
                s.put(u,77,v,color)
            for u,side in ((a+1,'west'),(b-1,'east')):
                s.put(u,76,v,'dark_prismarine_stairs[half=top,facing='+side+']')
    for q in (-1,1):
        for u in (4,11):
            # 梁端压深，原满格黄色改作青蓝间色。
            for v in (1,5,9):
                s.put(u*q,77,v,'blue_terracotta')
            for v in (2,8):
                s.put(u*q,77,v,'warped_planks')
            s.put(u*q,77,-1,RED)
        # 梢间封墙额枋两端起色。
        for u in (12,17):
            s.put(q*u,77,-1,'warped_planks')
        for u in (14,15):s.put(q*u,77,-1,'brown_terracotta')
    for left,right in ((-11,-4),(-4,4),(4,11)):
        for u,dx in ((left+1,1),(right-1,-1)):
            # 敞扇外缘与上抹头，门钉及铺首均不动。
            s.f(u,72,-3,u,75,-3,RED)
            s.flat(u,-3,u,-1,'stripped_mangrove_log[axis=z]',76)
            s.flat(u,-3,u,-2,az,77)
    # 样001-2与绢本。明间四扇，正中两扇内折，槛窗上下分格。色取同书图21。
    for x in (-40,40):
        s.flat(x-16,5,x+16,5,'stripped_mangrove_log[axis=x]',73)
        for u in (-16,-10,-4,4,10,16):
            s.f(x+u,71,5,x+u,73,5,'dark_prismarine')
        for u in (-13,-7,7,13):
            s.f(x+u-2,71,5,x+u+2,72,5,GLASS)
            s.f(x+u,71,5,x+u,72,5,'mangrove_planks')
            for j in (-2,-1,1,2):
                s.put(x+u+j,72,5,'brown_stained_glass_pane')
        for j in (-1,1):
            s.f(x+3*j,70,5,x+3*j,72,5,RED)
            s.f(x+2*j,70,5,x+2*j,72,5,'air')
            s.f(x+j,70,4,x+j,72,4,'air')
            for i,face in ((2*j,'north'),(j,'west' if j>0 else 'east')):
                leaf='[open=true,facing='+face+']'
                s.put(x+i,70,5,'mangrove_trapdoor'+leaf)
                s.f(x+i,71,5,x+i,72,5,'oak_trapdoor'+leaf)
    # 569文件41页，附房砖散水据同区做法推定。只收地面，不抬高路口。
    for q in (-1,1):
        s.flat(q*23,-5,q*58,-5,BRICK)
        for a,b in ((22,36),(44,58)):s.flat(q*a,7,q*b,7,BRICK)
        # 散水在墙南通到前檐。夹隙中央仅取一格素土，参绢本庭地，分带推拟。
        s.flat(q*20,-6,q*20,5,BRICK)
        s.flat(q*21,-2,q*21,5,'coarse_dirt')
        s.flat(q*22,-4,q*22,5,BRICK)
        s.put(q*58,68,-4,BRICK)
        s.flat(q*58,-2,q*58,5,BRICK)
        s.flat(q*18,-7,q*20,-7,BRICK)
        s.flat(q*20,11,q*20,12,BRICK)
        # 两侧短墙各接门台与值房。填实墙基下的草皮，内外散水分别止于墙脚。
        s.flat(q*18,-6,q*19,12,BRICK)
        s.flat(q*20,-3,q*23,-3,BRICK)
        s.flat(q*21,-5,q*22,-5,BRICK)
        for v in (-4,-2):
            s.put(q*21,68,v,'polished_andesite')


def xianliang_finish(s):
    """仅出入贤良门。样001-2、569 文件35–36、38。门心在本区 (0,3)。"""
    # 檐柱以内灰砖通铺。保留后金柱线的墙脚、柱脚和三道木槛。
    for lo,hi in ((-4,-2),(0,10)):
        s.flat(-17,lo,17,hi,BRICK,70)
    for q in (-1,1):
        # 两山下碱仍用砖，墙身刷红灰。墙的端部不露后金柱断头。
        s.f(q*18,73,-4,q*18,77,10,'red_terracotta')
        for z in (-5,11):
            s.put(q*18,71,z,PALE)
        # 梢间封墙上身留池子心。不同于早期窗或槅扇，前檐仍然敞开。
        s.f(q*12,73,-1,q*17,76,-1,'brown_terracotta')
        s.f(q*13,74,-1,q*16,75,-1,'red_terracotta')
        # 正面两端的台帮用杂色石带示虎皮石，不改阶边和台明盖面。
        for x,mat in enumerate(('andesite','tuff','cobblestone','andesite','tuff','andesite'),13):
            s.put(q*x,69,12,mat)
        # 569图12、图25及文件36。两端角石和上沿仍白，台帮杂色带随门山折至短墙。
        # 两侧各在短墙前后分段，不在墙上另贴石皮。背面仅作同料推配。
        field=('tuff','andesite','cobblestone','andesite','tuff','cobblestone','andesite')
        for v in (-5,-4,*range(-2,12)):
            s.put(q*19,69,v,field[(v+q)%7])
        for x in range(13,19):
            s.put(q*x,69,-6,field[(x-q)%7])
    # 三道双扇各随本跨宽度对齐。门钉仅以三行示意，保留中部铺首和门轴。
    for left,right in ((-11,-4),(-4,4),(4,11)):
        s.flat(left+1,-1,right-1,-1,'dark_oak_log[axis=x]',77)
        s.flat(left+1,-1,right-1,-1,'red_terracotta',78)
        for u,dx,face in ((left+1,1,'east'),(right-1,-1,'west')):
            s.flat(u,-3,u,-1,'stripped_mangrove_log[axis=z]',71)
            for y in (72,74,76):
                s.put(u+dx,y,-2,'birch_button[face=wall,facing='+face+']')
            # 挪回楣上，四簪仅据同区复原插图推定。
            s.put(u,76,0,'air')
            for x in (u,u+dx):
                s.put(x,77,1,'birch_button[face=wall,facing=south]')
    # 撤去前檐突出的整块，显出原有雀替。卷棚灰瓦、山花和题字均不变。
    for u in (-18,-11,-4,4,11,18):
        for dx in (-1,1):
            s.put(u+dx,76,12,'air')
        s.put(u,76,12,'dark_prismarine_stairs[half=top,facing=north]')
        s.put(u,77,12,'warped_planks')


def west_cross(s):
    """西北跨院。样001-2、样1203。以原院心分北房五间、两端各二小间及三间厢。
    图20参照十字路。前廊、靠内开门照底样取，隔扇、家具、屋高为推拟。
    """
    # 厢房与正房共用灰瓦和素木做法。仅在此院内改门窗，背墙不开穿堂。
    def bays(x,z,side,cols,d,h,door=0,porch=2):
        def run(a,y,v,b,Y,w,mat):
            if side:
                s.f(x-side*v,y,z+a,x-side*w,Y,z+b,mat)
            else:
                s.f(x+a,y,z+v,x+b,Y,z+w,mat)
        def line(a,v,b,y,mat):
            run(a,y,v,b,y,v,mat)
        def post(u,v):
            line(u,v,u,70,'andesite')
            run(u,71,v,u,69+h-2,v,'stripped_spruce_log')
        A=cols[-1]
        s.room(x,z,A*2+1,2*d+1,len(cols)-1,'w' if side>0 else 'e' if side else 's',
               'service','gable',h=h,eave=1,furniture=False)
        frame='dark_oak_log[axis='+('z' if side else 'x')+']'
        cross='dark_oak_log[axis='+('x' if side else 'z')+']'
        v=d-porch
        cap=68+h
        # 撤掉模板的背阶，封后窗。两间耳房另分中柱，门偏向正房。
        # 厢背侧的原阶横跨七格。东厢最北一格已是横墙收头，不能清去墙脚。
        if side==1:
            line(-2,-d-2,3,69,'air')
            line(-3,-d-2,-3,69,BRICK)
        else:
            line(-3,-d-2,3,69,'air')
        run(-A,70,-d,A,cap-1,-d,PLASTER)
        line(-A,-d,A,70,BRICK)
        run(-A+1,70,d,A-1,cap-1,d,'air')
        line(-A,v,A,cap,frame)
        line(-A,d,A,cap-1,'spruce_planks')
        for u in cols:
            post(u,-d)
            post(u,v)
            if porch:
                post(u,d)
            run(u,cap,-d,u,cap,d,cross)
        # 腰槛下砌砖，透光格扇。门两旁留抱框，明间三格净宽。
        for l,r in zip(cols,cols[1:]):
            if l<door<r:
                run(l+1,70,v,r-1,cap-1,v,WOOD)
                run(door-1,70,v,door+1,72,v,'air')
                line(door-1,v,door+1,73,frame)
                continue
            line(l+1,v,r-1,70,BRICK)
            line(l+1,v,r-1,cap-1,'spruce_planks')
            run(l+1,71,v,r-1,cap-2,v,GLASS)
            if r-l>=5:
                u=(l+r)//2
                run(u,71,v,u,cap-2,v,FRAME)
        if door:
            line(-3,d+2,3,69,'air')
            line(door-1,d+2,door+1,69,'stone_brick_stairs[facing=north]')
            line(0,d+1,0,cap,'spruce_planks')
            # 小间仅配矮木格，保留横向通道。
            j=-door
            line(j-1,-d+1,j+1,70,WOOD)
            line(j-1,-d+1,j+1,71,'spruce_slab')
            return
        # 两壁短隔扇只到侧案，灯链对梁，不据陈设指定官署用途。
        for q in (-1,1):
            u=q*(A-3)
            line(u-1,-d+1,u+1,70,'spruce_planks')
            line(u-1,-d+1,u+1,71,'dark_oak_slab')
            m=q*(7 if not side else 3)
            run(m,70,-d+1,m,70,-d+2,WOOD)
            run(m,71,-d+1,m,72,-d+2,GLASS)
            line(m,-d+3,m,70,FRAME)
            run(m,71,-d+3,m,73,-d+3,FRAME)
            run(m,73,-d+1,m,73,-d+2,cross)
            j=q*3
            line(j,0,j,cap-1,'chain')
            line(j,0,j,cap-2,'lantern[hanging=true]')
        if not side:
            for q in (-1,1):
                u=q*5
                line(u-1,-2,u-1,70,'dark_oak_stairs[facing=west,half=top]')
                line(u+1,-2,u+1,70,'dark_oak_stairs[facing=east,half=top]')
                line(u,-2,u,70,'dark_oak_slab[type=top]')
                line(u,-2,u,71,'birch_slab')
                line(u,0,u,70,'spruce_slab')

    # 样001-2，正房与耳房背齐。依两厢所定院宽，收浅两格，前檐仍相差四格。
    for u in (-159,-144):s.flat(u,-77,u+9,-76,'grass_block')
    s.flat(-159,-75,-135,-71,BRICK)
    for q in (-1,1):
        x=-147+18*q
        bays(x,-96,0,(-5,0,5),2,5,-2*q,0)
        bays(x,-73,q,(-8,-3,3,8),4,6)
        west_wing_return(s,q)
        # 短散水承两耳房台明，支道接到正房前。
        u=x-2*q
        s.flat(u-1,-92,u+1,-85,BRICK)
        s.flat(-147,-86,u,-84,BRICK)
    bays(-147,-94,0,(-12,-7,-3,3,7,12),4,7)
    # 样001-2，前廊明间两侧各两道窗记。次间原缺分梃，槛下仍接原砖脚。
    # 只借木色分出开间，保留原洞口及落扇宽。廊前不另开边门。
    for side in (-1,1):
        s.f(-147+5*side,71,-92,-147+5*side,73,-92,FRAME)
        for n,m in ((8,11),(4,6)):
            a,b=-147+n*side,-147+m*side
            s.flat(a,-92,b,-92,'stripped_spruce_log[axis=x]',74)
        # 耳房山端沿外墙收砖，下承台明，浅壁接到墙帽下。
        end=-147+23*side
        s.put(end,70,-93,BRICK)
        s.put(end,73,-93,BRICK)
        s.put(end,74,-93,SLATE)
        s.put(end,74,-82,SLATE)
    # 北排与两耳背齐，墙外只沿台脚留一格散水。东端转至厢背横墙止。
    # 不向北铺穿山脚砾道，不在墙上开后门。散水用料和宽度推拟。
    s.flat(-170,-100,-122,-100,'andesite')
    # 从耳房台明外绕行。到南端才折回墙下，不钻进台明底下。
    s.flat(-122,-99,-122,-92,'andesite')
    s.flat(-123,-92,-123,-77,'andesite')
    s.flat(-122,-77,-116,-77,'andesite')
    s.flat(-123,-75,-116,-75,'andesite')


def west_small_court(s):
    """样001-2西小院。墙接两山，正房前出廊，倒座不照搬廊步。"""
    # 两墙止于两山，各让出正房或倒座的三间。东端接配殿西檐两角。
    # 样001-2倒座前墙在北檐门窗线上。东头接配殿山墙，西头接直墙，避开两山檩口。
    for v in (-76,-38):
        s.wall(-115 if v==-76 else -114,v,-107,v)
        s.wall(-91,v,-83,v)
        if v==-76:
            s.f(-83,69,v,-83,70,v+1,'cobblestone')
            s.f(-83,71,v,-83,73,v+1,PLASTER)
    # 南横墙直抵西殿山面，纵墙仍从山墙外侧起。西端不绕台帮另砌平行短垣。
    # 门面两侧接檐下砖脚。台明前沿不抬高。
    for x,X in ((-114,-108),(-90,-84)):
        s.flat(x,-39,X,-39,BRICK)
        s.flat(x,-37,X,-37,BRICK)
        s.flat(x,-38,X,-38,BRICK,70)
    s.flat(-101,-72,-97,-40,BRICK)
    for q,z in ((1,-77),(-1,-35)):
        x=-99
        front=z+3*q
        door=front-2 if q==1 else front
        back=z-3*q
        # 样001-2西小院两屋三间近等。保留十四格通面阔，按柱心取最近的对称网。
        cols=(-7,-2,2,7)
        s.room(x,z,15,7,3,'s' if q==1 else 'n','study','juan',h=6,eave=1,
               furniture=False)
        s.flat(x-3,back-2*q,x+3,back-2*q,'air',69)
        s.f(x-7,70,back,x+7,70,back,BRICK)
        s.f(x-7,71,back,x+7,73,back,PLASTER)
        s.f(x-6,70,front,x+6,73,front,'air')
        if q==1:
            # 前廊一格净步。檐墙、外檐柱之间不夹模板的侧墙。
            s.f(x-7,70,front-1,x+7,73,front-1,'air')
            s.flat(x-7,front,x+7,front,'spruce_planks',73)
        for j in (-1,1):
            # 撤模板两条旧缝，按新柱位移回原式梁头和雀替。
            old=x+3*j
            new=x+2*j
            s.flat(old,back,old,front,'air',74)
            s.flat(new,z,old,z,'spruce_log[axis=x]',74)
            if q==1:
                s.f(old,70,front,old,72,front,'air')
                s.put(old,73,front,'spruce_planks')
            for v,face in ((z-4,'south'),(z+4,'north')):
                s.put(old,73,v,'air')
                s.put(old+j,74,v,'air')
                s.put(new,73,v,'dark_oak_stairs[facing='+face+',half=top]')
                s.put(new,74,v,GREEN)
                for step,direction in ((-1,'east'),(1,'west')):
                    s.put(new+step,74,v,'dark_oak_stairs[facing='+direction+',half=top]')
        for u in cols:
            for v in (back,door,front):
                s.put(x+u,70,v,STONE)
                s.f(x+u,71,v,x+u,73,v,FRAME)
            s.flat(x+u,back,x+u,front,'spruce_log[axis=z]',74)
        for v in (back,door,front):
            s.flat(x-7,v,x+7,v,'spruce_log[axis=x]',74)
        s.flat(x-1,door,x+1,door,'dark_oak_log[axis=x]',69)
        s.flat(x-1,door,x+1,door,'dark_oak_log[axis=x]',73)
        for j in (-1,1):
            u=x+j*5
            s.flat(u-1,door,u+1,door,BRICK,70)
            s.f(u-1,71,door,u+1,72,door,GLASS)
            s.flat(u-1,door,u+1,door,WOOD,73)
            s.f(u,71,door,u,72,door,'spruce_planks')
            # 槛窗旁随柱收小边框，立扇贴内侧。槛与地板齐平，不缩明间三格通道。
            s.f(x+j*3,70,door,x+j*3,73,door,WOOD)
            face='east' if j==1 else 'west'
            s.put(x+j*2,70,door-q,'dark_oak_trapdoor[facing='+face+',open=true]')
            s.f(x+j*2,71,door-q,x+j*2,72,door-q,'spruce_trapdoor[facing='+face+',open=true]')
            # 靠背墙低案。两侧灯链各承在一道梁下。
            s.flat(u-1,back+q,u+1,back+q,WOOD,70)
            s.flat(u-1,back+q,u+1,back+q,'spruce_slab',71)
            s.put(x+3*j,73,z,'chain')
            s.put(x+3*j,72,z,'lantern[hanging=true]')
        if q<0:
            # 样001-2倒座背面两短画。只取次间小窗，靠案起槛，不凿作穿堂。
            for u in (x-5,x+5):
                s.flat(u-1,back,u+1,back,'spruce_planks',71)
                s.flat(u-1,back,u+1,back,GLASS,72)
                s.put(u,72,back,'stripped_spruce_log')
                s.flat(u-1,back,u+1,back,'spruce_log[axis=x]',73)
        # 正房明间与倒座北面各一处脚踏，沿院内十字路相对。
        s.flat(x-2,front+2*q,x+2,front+2*q,'air',69)
        stair='north' if q==1 else 'south'
        s.flat(x-1,front+2*q,x+1,front+2*q,'stone_brick_stairs[facing='+stair+']',69)


def west_wing_return(s,side):
    """样001-2。两厢南山与门墙相接，东厢背后接西小院北墙。"""
    x=-147+18*side
    back=x+5*side
    # 通用房架在后墙留了门洞与踏跺位置。此处是实墙，封至檐底，接住横墙。
    s.f(back,69,-81,back,70,-65,BRICK)
    s.f(back,71,-81,back,73,-65,PLASTER)
    for v in (-81,-76,-70,-65):
        s.put(back,70,v,'andesite')
    # 迎门两山与门墙同线。前檐端部止在透廊柱，不占廊下。
    s.flat(x-5,-64,x+5,-64,'air',69)
    s.flat(x-5,-64,x+5,-64,'andesite')
    s.flat(x-4,-65,x+4,-65,BRICK,69)
    s.flat(x-4,-65,x+4,-65,BRICK,70)
    s.f(x-4,71,-65,x+4,73,-65,PLASTER)
    s.flat(x+4*side,-65,x-4*side,-65,'dark_oak_log[axis=x]',74)
    s.f(x-4*side,70,-65,x-4*side,73,-65,'stripped_spruce_log')
    s.put(x-4*side,70,-65,'andesite')
    # 山墙外沿有半格披水。前廊门扇向内收，窗上留横楣。
    s.flat(x-4,-64,x+4,-64,SLAB,74)
    for v in (-81,-76,-70,-65):
        s.flat(x-4*side,v,x-2*side,v,'dark_oak_log[axis=x]',74)
        s.put(x-5*side,74,v,'spruce_stairs[facing='+('east' if side>0 else 'west')+',half=top]')
    for direction in (-1,1):
        z=-73+direction*2
        s.f(x-side,70,z,x-side,72,z,'spruce_trapdoor[open=true,facing='+('north' if direction<0 else 'south')+']')
        s.f(x-2*side,70,z,x-2*side,72,z,'stripped_spruce_log')
        s.flat(x-side,z,x-2*side,z,'dark_oak_log[axis=x]',73)
        for u in (-1,1):
            s.put(x-2*side,73,-73+5*direction+u,'spruce_slab[type=top]')
    s.flat(x-2*side,-74,x-2*side,-72,'dark_oak_log[axis=z]',73)
    s.flat(x-6*side,-74,x-6*side,-72,'stone_brick_stairs[facing='+('east' if side>0 else 'west')+']',69)
    for v in (-75,-71):
        s.put(x-6*side,69,v,'polished_andesite_slab')
    # 厢与耳房间石地只沿台阶旁铺，不新开后门。
    # 两耳房前小路在北山外收成一股，齐平接到厢阶。只补散水转角，后墙不开门。
    s.flat(x+4*side,-83,x-6*side,-83,'andesite')
    s.flat(x-7*side,-83,x-7*side,-70,BRICK)


def west_wall_opening(s,x,z,along_z,inside):
    """墙门三格净口，朱框灰帽。仅按图取横向位置与出入，抱框、收扇拟配。"""
    def put(a,h,d,mat):
        u,v=(x+d,z+a) if along_z else (x+a,z+d)
        s.put(u,h,v,mat)
    rail='dark_oak_log[axis='+('z' if along_z else 'x')+']'
    joist='spruce_log[axis='+('x' if along_z else 'z')+']'
    for a in range(-3,4):
        if abs(a)<=1:
            for d in (-2,-1,0,1,2):
                put(a,68,d,'polished_andesite' if d==0 else STONE)
            for y in range(69,73):
                put(a,y,0,'air')
        if abs(a)==2:
            for y in range(70,73):
                put(a,y,0,RED)
                put(a,y,inside,'mangrove_planks')
            put(a,69,0,'polished_andesite')
            put(a,69,inside,BRICK)
            put(a,73,inside,joist)
            put(a,73,-inside,joist)
        put(a,73,0,rail)
        put(a,74,0,SLATE)
        for d in (-1,1):
            put(a,74,d,SLAB)
    for a in range(-1,2):
        put(a,73,inside,'spruce_slab[type=top]')


def west_wickets(s):
    # 样001-2，西小院的西门略偏南。门南折通值房院，横墙西端另有短框。
    # 横墙东头接原墙门的北抱框，不另从正中穿墙。
    s.wall(-115,-20,-79,-20)
    # 自倒座南折向西，贴原有散铺石的南边，顺接偏门。
    s.flat(-110,-24,-97,-22,BRICK)
    s.flat(-113,-23,-110,-16,BRICK)
    s.flat(-113,-17,-96,-15,BRICK)
    west_wall_opening(s,-111,-20,False,-1)
    west_wall_opening(s,-115,-14,True,-1)
    west_wall_opening(s,-115,-55,True,1)
    # 样001-2南墙门色段约占墙长十分之一。样1203略偏西，照旧抱框向西退开。
    # 净口折五格，两侧收扇贴边。内留验看旧脚位的整排通路，帽口跨接墙顶。
    s.f(-150,69,-65,-146,72,-65,'air')
    for u in (-151,-145):
        s.put(u,69,-65,'polished_andesite')
        s.f(u,70,-65,u,72,-65,RED)
        s.put(u,69,-66,BRICK)
        s.f(u,70,-66,u,72,-66,'mangrove_planks')
        s.flat(u,-66,u,-64,'spruce_log[axis=z]',73)
    for u,face in ((-150,'east'),(-146,'west')):
        s.f(u,69,-65,u,72,-64,'spruce_trapdoor[open=true,facing='+face+']')
    s.flat(-152,-65,-144,-65,'dark_oak_log[axis=x]',73)
    s.flat(-152,-65,-144,-65,SLATE,74)
    for v in (-66,-64):
        s.flat(-150,v,-146,v,'spruce_slab[type=top]',73)
        s.flat(-152,v,-144,v,SLAB,74)
    # 东厢背墙至西小院西北隅是连续短墙，末端不凿门。
    s.flat(-124,-76,-115,-76,BRICK,70)
    s.flat(-123,-76,-116,-76,SLATE,74)
    for u in (-123,-116):
        s.f(u,71,-76,u,73,-76,BRICK)
    s.flat(-119,-57,-112,-54,BRICK)
    s.flat(-116,-56,-114,-54,'polished_andesite')
    s.flat(-150,-67,-145,-67,BRICK)
    s.flat(-150,-66,-146,-63,STONE)
    s.flat(-150,-65,-146,-65,'polished_andesite')
    s.flat(-150,-62,-150,-61,BRICK)


def west_flank_rooms(s):
    """样001-2，西罩门西一东二。门口朝内院。后墙与值房院倒座在同一直线上。"""
    rail='spruce_log[axis=x]'
    beam='dark_oak_log[axis=z]'
    for l,r,f,door in ((-115,-109,-9,-112),(-89,-79,-8,-87)):
        # 东二间缩进一格，前面西一间启扇，东一间有窗。两房之间留罩门折路。
        axes=(l,r) if l==-115 else (l,l+5,r)
        s.flat(l,f-1,r,-4,'polished_andesite',69)
        s.flat(l+1,f+1,r-1,-4,'spruce_planks',69)
        s.flat(l,f,r,f,BRICK,70)
        s.f(l,71,f,r,73,f,PLASTER)
        for u in (l,r):
            s.flat(u,f,u,-4,BRICK,70)
            s.f(u,71,f,u,74,-4,PLASTER)
            s.flat(u,-8,u,-4,BRICK,75)
            s.flat(u,-7,u,-5,BRICK,76)
        for u in axes:
            s.put(u,70,f,'andesite')
            s.f(u,71,f,u,73,f,'stripped_spruce_log')
            s.flat(u,-10,u,-4,beam,74)
            s.put(u,73,f-1,'spruce_stairs[facing=south,half=top]')
        s.flat(l,f,r,f,rail,74)
        s.flat(l+1,-6,r-1,-6,rail,74)
        s.flat(l,f-1,r,f-1,rail,74)
        s.flat(door-1,f,door+1,f,'spruce_planks',69)
        s.f(door-1,70,f,door+1,72,f,'air')
        s.flat(door-1,f-2,door+1,f-2,'stone_brick_stairs[facing=south]',69)
        s.flat(door-1,f-3,door+1,f-3,'polished_andesite')
        for j,d in ((-2,'west'),(2,'east')):
            s.f(door+j,70,f,door+j,72,f,FRAME)
            s.f(door+j,70,f+1,door+j,72,f+1,'spruce_trapdoor[open=true,facing='+d+']')
            s.flat(door+j,f,door+j,f+1,beam,73)
        s.flat(door-1,f,door+1,f,rail,73)
        if len(axes)==3:
            s.f(r-4,71,f,r-1,72,f,GLASS)
            s.f(r-3,71,f,r-3,72,f,'stripped_spruce_log')
            s.flat(r-4,f,r-1,f,rail,73)
        # 矮案、灯和山面砖缝为同类小屋的示意，未定值役、铺位。
        u=r-3
        s.flat(u-1,-4,u+1,-4,WOOD,70)
        s.flat(u-1,-4,u+1,-4,'spruce_slab',71)
        s.put(u,73,-6,'lantern[hanging=true]')
        # 山头压墙，南边借横墙瓦帽收坡脚。
        for v in range(-10,-1):
            d=abs(v+6)
            h=77-d//2
            s.flat(l,v,r,v,SLAB if d in (1,3,4) else SLATE,h)
            if d in (1,3):
                s.flat(l,v,l,v,SLATE,h-1)
                s.flat(r,v,r,v,SLATE,h-1)
            if d==0:
                s.flat(l,v,r,v,'polished_deepslate_slab',h+1)


def west_row_front(s,x,z,q,cols,doors):
    """七间与五间均以图中朝院一条短线安槛，保留通长前路。"""
    face,edge=z+3*q,z+4*q
    a=cols[-1]
    rail='spruce_log[axis=x]'
    beam='dark_oak_log[axis=z]'
    s.flat(x-a,edge,x+a,edge,'polished_andesite',69)
    s.flat(x-a,face,x+a,face,rail,74)
    for j in cols:
        s.put(x+j,73,edge,'spruce_stairs[facing='+('north' if q>0 else 'south')+',half=top]')
        s.flat(x+j,edge,x+j,face-q,beam,74)
    for l,r in zip(cols,cols[1:]):
        c=(l+r)//2
        u=x+c
        if c in doors:
            # 次间开口只占三格，收扇靠抱框；内侧前路一格不截断。
            s.flat(u-1,face,u+1,face,rail,73)
            for t in (-2,2):
                s.f(u+t,70,face,u+t,72,face,'stripped_spruce_log')
                s.f(u+t,70,face-q,u+t,72,face-q,'spruce_trapdoor[open=true,facing='+('west' if t<0 else 'east')+']')
                s.flat(u+t,face,u+t,face-q,beam,73)
                s.put(u+t,69,edge,'andesite')
            s.flat(u-1,face,u+1,face,'spruce_planks',69)
            s.flat(u-1,edge+2*q,u+1,edge+2*q,'polished_andesite')
        else:
            # 竖梃靠开间中部，槛下实、槛上透光；器物无名，不照搬茶具。
            s.flat(x+l+1,face,x+r-1,face,BRICK,70)
            s.flat(x+l+1,face,x+r-1,face,rail,73)
            s.f(u,71,face,u,72,face,'stripped_spruce_log')
            s.flat(x+l+1,edge,x+r-1,edge,'spruce_slab[type=top]',73)
    for l,r in zip(cols,cols[1:]):
        s.flat(x+l+1,z,x+r-1,z,rail,74)
    # 南房山墙东接院界，北房山墙外留西端一间宽的短巷。
    for v in range(z-3,z+4):
        s.f(-116,70,v,-116,73,v,PLASTER)
        s.put(-116,70,v,BRICK)
        s.put(-116,74,v,SLATE)
    if q>0:
        s.flat(x-a-4,z-2,x-a-2,edge,'andesite')
        s.flat(x-a-3,edge,x-a-2,edge+3,BRICK)


def west_rows(s):
    """西罩门外两排房。按样001-2西端留窄道，南列再收两间，入口仍用东墙门。"""
    s.wall(-156,-24,-156,-4)
    s.wall(-156,-24,-152,-24)
    # 北排东山接到门北墙。南排少西二间，东五间柱缝相对，后檐紧抵横墙。
    s.f(-116,69,-24,-116,70,-24,'cobblestone')
    s.f(-116,71,-24,-116,73,-24,PLASTER)
    s.put(-116,74,-24,SLATE)
    for x,z,q,cols,doors in (
        (-134,-21,1,(-17,-12,-7,-2,3,8,12,17),(-10,0,10)),
        (-129,-6,-1,(-12,-7,-2,3,7,12),(0,))):
        a=cols[-1]
        s.room(x,z,2*a+1,7,len(cols)-1,'s' if q>0 else 'n',
               'service','gable',eave=1,furniture=False)
        back=z-3*q
        front=z+3*q
        # 穿枋、前檐垫头均随新柱缝，清掉等分模板的错缝。
        for v in (front+q,back-q):
            s.f(x-a,73,v,x+a,74,v,'air')
            if q<0 and v==back-q:
                continue
            for u in cols:
                s.put(x+u,74,v,'dark_oak_log[axis=z]')
                inward='north' if v>z else 'south'
                s.put(x+u,73,v,'spruce_stairs[facing='+inward+',half=top]')
                for sign,inward in ((-1,'east'),(1,'west')):
                    if -a<=u+sign<=a:
                        s.put(x+u+sign,74,v,'dark_oak_stairs[facing='+inward+',half=top]')
        s.flat(x-a,back,x+a,front,'air',74)
        s.flat(x-a,back,x+a,back,'spruce_log[axis=x]',74)
        for v in (z-5*q,z+5*q):
            s.flat(x-2,v,x+2,v,'air',69)
        s.f(x-a,70,back,x+a,73,back,PLASTER)
        s.flat(x-a,back,x+a,back,BRICK,70)
        # 依柱心分开间，正面相间的短画作槛窗。穿枋收住灯链和短隔。
        for u in cols:
            for v in (front,back):
                s.put(x+u,70,v,'andesite')
                s.f(x+u,71,v,x+u,73,v,'stripped_spruce_log')
            s.flat(x+u,back,x+u,front,'dark_oak_log[axis=z]',74)
        for l,r in zip(cols,cols[1:]):
            c=x+(l+r)//2
            L,R=x+l+1,x+r-1
            if c-x in doors:
                s.f(L,70,front,R,72,front,WOOD)
                s.f(c-1,70,front,c+1,72,front,'air')
                s.flat(L,front,R,front,'dark_oak_log[axis=x]',73)
                stair='north' if q>0 else 'south'
                s.flat(c-1,z+5*q,c+1,z+5*q,'stone_brick_stairs[facing='+stair+']',69)
            else:
                s.flat(L,front,R,front,BRICK,70)
                s.f(L,71,front,R,72,front,GLASS)
                s.f(c,71,front,c,72,front,FRAME)
                s.flat(L,front,R,front,'spruce_planks',73)
                s.flat(c-1,back+q,c+1,back+q,WOOD,70)
                s.flat(c-1,back+q,c+1,back+q,'spruce_slab',71)
        # 靠背墙的矮案和半截隔断为陈设推拟。前面两格不作隔断。
        for i in (cols[2],cols[-3]) if q>0 else (cols[1],cols[-2]):
            u=x+i
            s.f(u,70,back+q,u,70,back+2*q,WOOD)
            s.f(u,71,back+q,u,72,back+2*q,GLASS)
            s.f(u,70,z,u,73,z,FRAME)
            s.flat(u,back+q,u,z,'dark_oak_log[axis=z]',73)
        for i in (-3,3):
            s.put(x+i,73,z,'chain')
            s.put(x+i,72,z,'lantern[hanging=true]')
        west_row_front(s,x,z,q,cols,doors)
    # 保留整段宫墙的外皮，封住倒座背面模板踏步，收口在西如意门北端。
    s.wall(-156,-3,-115,-3,h=6,main=True)
    s.flat(-142,-2,-116,-2,'air',69)
    s.flat(-142,-2,-116,-2,'andesite')
    s.wall(-79,-3,-77,-3,h=6,main=True)
    s.flat(-130,-10,-128,-10,'polished_andesite')
    s.flat(-141,-17,-137,-10,BRICK)
    s.flat(-153,-16,-124,-11,BRICK)
    s.flat(-124,-15,-118,-13,BRICK)
    # 南排东山外一间以及罩门东二间，台阶错开。接住已有门前整石，保留偏门槛。
    s.flat(-112,-14,-111,-13,BRICK)
    s.flat(-88,-14,-86,-12,BRICK)


def dongming_hall(s):
    """样001-2与002-12。五间，前后明间分扇，南廊接西廊。以图上比例定柱距。"""
    from voxel import B
    x,z=94,-103
    cols=(-13,-8,-3,3,8,13)
    def put(i,y,j,mat):
        s.put(x+i,y,z+j,mat)
    def run(i,y,j,I,Y,J,mat):
        s.f(x+i,y,z+j,x+I,Y,z+J,mat)
    frame='spruce_log[axis=x]'
    post='stripped_warped_stem'
    # 仅取通用卷棚的瓦坡和山尖。齐山墙收口，不越东侧既有院墙。
    roof=B()
    hall(roof,0,69,0,27,17,bays=5,roof='juan',style='study',base=1,
         h=7,overhang=0,interior=False)
    for (i,y,j),mat in roof.blocks.items():
        if y>=76:
            put(i,y,j,mat)
    # 保留南台垫砖及原散水，南阶两旁接甬路。北侧沿台明外沿一格补砖。
    run(-12,68,8,12,68,9,BRICK)
    run(-2,68,10,-2,68,14,BRICK)
    run(-3,68,10,3,68,10,BRICK)
    run(-13,68,-9,13,68,-9,BRICK)
    run(-13,69,-8,13,69,8,STONE)
    # 原院墙的内侧瓦挑收回山墙，院外一面不动。
    for j in range(-6,8):
        if s.b.get(s.x+x+12,74,s.z+z+j)==SLAB:
            put(12,74,j,'air')
    run(-12,69,-3,12,69,3,'spruce_planks')
    # 西山墙止于内柱缝，西南角接折廊中线。东侧仍依原工程院界收止。
    for i in (-13,13):
        run(i,70,-4,i,70,4,BRICK)
        run(i,71,-4,i,74,4,PLASTER)
    for q in (-1,1):
        # 对读两样，檐柱总深取十二格，内柱八格。外柱内收，台沿瓦口仍在原处。
        outer,inner=6*q,4*q
        run(-13,69,inner,13,69,inner,'stripped_spruce_log[axis=x]')
        for j in (outer,inner):
            run(-13,75,j,13,75,j,frame)
            run(-13,74,j,13,74,j,GREEN)
            for i in cols:
                put(i,70,j,STONE)
                run(i,71,j,i,73,j,post)
                for a in (-1,1):
                    if j==outer and abs(i+a)<=13:
                        side='east' if a<0 else 'west'
                        put(i+a,73,j,'dark_oak_stairs[half=top,facing='+side+']')
        # 样002-12南北明间各见四格。两边平扇与中间两扇在边梃交接。
        # 绢本南面有朱柱、青绿门裙，下碱以上两扇窗心之间另有细梃。
        for i in cols[1:-1]:
            run(i,71,inner,i,73,inner,RED)
            run(i,71,outer,i,73,outer,RED)
        for j in (-1,1):
            for i,face in ((2*j,'north' if q>0 else 'south'),(j,'west' if j>0 else 'east')):
                orient='[facing='+face+',half=bottom,open=true]'
                put(i,70,inner,'warped_trapdoor'+orient)
                put(i,71,inner,'warped_trapdoor'+orient)
                for y in (72,73):
                    put(i,y,inner,'oak_trapdoor'+orient)
        run(-2,74,inner,2,74,inner,frame)
        run(-1,74,inner,1,74,inner,'blue_terracotta')  # 保留底本明间枋心配色，不题字。
        for a,b in zip(cols,cols[1:]):
            if a<0<b:
                continue
            run(a+1,70,inner,b-1,70,inner,BRICK)
            run(a+1,71,inner,b-1,71,inner,'mangrove_slab')
            run(a+1,72,inner,b-1,72,inner,GLASS)
            run(a+1,73,inner,b-1,73,inner,'brown_stained_glass_pane')
            mid=(a+b)//2 if b<0 else (a+b+1)//2
            put(mid,71,inner,RED)
            run(mid,72,inner,mid,73,inner,'dark_oak_fence')
        run(-13,75,8*q,13,75,8*q,frame)
        for i in (-8,8):
            put(i,74,7*q,WOOD)
            put(i,73,7*q,'lantern[hanging=true]')
    # 两块伸入前廊的瓦边改收在堂的檐桁下。
    run(-12,75,5,-12,75,6,'spruce_log[axis=z]')
    for i in cols:
        run(i,75,-8,i,75,8,'spruce_log[axis=z]')
        if abs(i)<13:
            put(i,74,0,'lantern[hanging=true]')
    # 南面明间踏跺外出，北面沿原有出入线在台沿内收一级。
    # 南阶同明间宽，取六格轴距，两边以柱中线为界。踏步仍净五格。
    for i in (-3,3):
        put(i,69,9,'smooth_stone_slab')
        put(i,69,8,PALE)
    run(-2,69,9,2,69,9,'stone_brick_stairs[facing=north]')
    run(-2,69,-8,2,69,-8,'stone_brick_stairs[facing=south]')
    # 承用旧模型西侧书格、小案，不以使用记载指定座次。
    run(-12,70,-3,-12,72,0,'bookshelf')
    put(-11,70,1,'lectern[facing=south]')
    run(-10,70,0,-8,70,0,'dark_oak_slab[type=top]')
    put(-10,71,0,'flower_pot')
    put(-9,70,-1,'spruce_stairs[facing=south]')


def dongming_bend(s):
    """沿用东折廊轴线与瓦坡，接堂前廊，南折一段依样001-2分七跨。"""
    s.walk(37,-98,79,-98)
    s.walk(79,-98,79,-75)
    s.walk(79,-98,81,-98)
    # 样001-2。横段到折角外皮读作八跨，末间即转角，不能接一截二格的通例残跨。
    # 保留正殿东山第一架及下降一级的踏跺。以两端为准，按原样各架相对距离取整。
    s.f(39,70,-100,81,74,-96,'air')
    for v in (-100,-96):
        s.flat(38,v,80,v,'dark_oak_log[axis=x]',74)
    axes=(37,42,48,53,60,66,72,77,81)
    for u in axes[1:-1]:
        s.flat(u,-100,u,-96,'dark_oak_log[axis=z]',74)
        for v,f in ((-100,'north'),(-96,'south')):
            if u==77 and v==-96:
                continue  # 内转角让出斜向的路口，梁头在上相交。
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,72,v,RED)
            s.put(u,73,v,GREEN)
            s.put(u,73,v+(1 if v==-100 else -1),'dark_oak_stairs[half=top,facing='+f+']')
        if u!=77:
            s.put(u,73,-98,'lantern[hanging=true]')
    # 乾隆画与道咸研究复原都表现南侧朱木装修。仅在直段枋下示薄格，不认定晚期整排封窗。
    for a,b in zip(axes,axes[1:-1]):
        s.flat(a+1,-96,b-1,-96,'mangrove_trapdoor[facing=south,half=top,open=true]',73)
    # 末跨在洞明堂西梢柱侧接入。堂前檐柱比廊外柱内收一格，两柱线间仍有过道。
    s.flat(78,-98,80,-98,'dark_oak_log[axis=x]',74)
    s.flat(81,-98,81,-96,'dark_oak_log[axis=z]',74)
    # 正向东入堂或折南入配殿，北口不另立中柱。
    s.f(77,70,-95,81,74,-75,'air')
    for u in (77,81):
        s.f(u,74,-96,u,74,-75,'dark_oak_log[axis=z]')
    # 样001-2 南折七跨，末跨落在北山。保留东院原阶及配殿廊台的标高。
    s.f(82,68,-77,82,69,-76,BRICK)
    # 前六跨与末端相接，北山上的两根现柱承担最后一架，山前不再另立一对柱。
    for n,v in enumerate((-96,-94,-90,-87,-83,-79,-76)):
        s.flat(77,v,81,v,'dark_oak_log[axis=x]',74)
        for u,face in ((77,'west'),(81,'east')):
            # 转角沿用横廊原有敞口，西角由交梁接住，东用堂柱与短枋，不叠柱。
            if n==0:
                continue
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,72,v,RED)
            s.put(u,73,v,GREEN)
            s.put(78 if u==77 else 80,73,v,'dark_oak_stairs[half=top,facing='+face+']')
        if n in (2,4,6):
            s.put(79,73,v,'lantern[hanging=true]')


    # 图7、图14。转到东配殿后廊时东边对柱，西边由交梁收至后金柱。
    # 廊的西边枋比后金柱偏西一格，末跨内用短枋接住。保留北梢门前两列脚位。
    for u in (77,81):
        s.put(u,74,-74,'dark_oak_log[axis=z]')
        s.put(u,73,-75,'dark_oak_stairs[facing=north,half=top]')
    s.flat(77,-74,78,-74,'dark_oak_log[axis=x]',74)
    s.put(78,73,-74,'spruce_stairs[facing=south,half=top]')
    s.put(81,73,-74,'spruce_stairs[facing=south,half=top]')
    s.flat(79,-73,80,-73,'dark_oak_log[axis=x]',75)
    for u,side in ((79,'west'),(80,'east')):
        s.put(u,74,-73,'dark_oak_stairs[half=top,facing='+side+']')
    # 一层低廊入高山，灰瓦延至山面，瓦口靠原大檐收住。
    s.flat(77,-74,81,-74,SLATE,75)
    s.flat(78,-74,80,-74,SLAB,76)
    s.put(79,76,-74,'polished_deepslate')
    for u in (76,82):
        s.put(u,75,-74,SLAB)
    # 绢本正大光明及图21的爬山廊南面。自殿山前的下阶让出一跨，
    # 只在完整柱间安槛墙和窗，东角留通道，转南诸间仍敞。
    posts=[u for u in range(41,76) if s.b.get(s.x+u,71,s.z-96)==RED]
    for a,b in zip(posts,posts[1:]):
        s.flat(a+1,-96,b-1,-96,BRICK,70)
        s.flat(a+1,-96,b-1,-96,'mangrove_slab',71)
        s.flat(a+1,-96,b-1,-96,GLASS,72)
        s.flat(a+1,-96,b-1,-96,'brown_stained_glass_pane',73)
        # 两边窗梃与中间小格。按跨宽取整，不另立廊柱。
        for u in {a+1,b-1,(a+b)//2}:
            s.put(u,71,-96,RED)
            s.f(u,72,-96,u,73,-96,'mangrove_fence')


def audience_gable_returns(s,q):
    """样001-2，569图14。两山包前后廊，东配殿北端留接折廊的小跨。"""
    # 用台明内一线包住端柱，内侧原柱、梁、撑仍可见。山尖内板和两重连檐仍用旧位。
    for v in (-74,-38):
        bend=q>0 and v==-74
        end=78 if bend else 81
        s.f(65*q,70,v,end*q,71,v,BRICK)
        s.f(65*q,72,v,end*q,72,v,PLASTER)
        # 留东北廊头檩枋及东南短墙搭进的青瓦。
        s.f(65*q,73,v,(77 if bend else 78 if q>0 else 81)*q,73,v,PLASTER)
        s.f(65*q,74,v,(76 if bend else 81)*q,74,v,PLASTER)
        s.f(65*q,75,v,(75 if bend else 81)*q,75,v,PLASTER)
        s.f(65*q,76,v,(77 if bend else 81)*q,76,v,'stripped_warped_stem[axis=x]')
        # 绢本南山见短横木与竖向分段。借旧内撑对位，外露至下枋同面，北山比照。
        # 东北下枋止在接廊前，短横木收在挑檐之上，不改瓦口。
        s.f(70*q,78,v,76*q,78,v,'stripped_warped_stem[axis=x]')
        for u in (70,76):
            s.put(u*q,77,v,'dark_prismarine')
        s.put(73*q,77,v,'warped_planks')
        s.put(73*q,79,v,'dark_prismarine')
        for u in (69,77):
            s.put(u*q,78,v,'dark_prismarine_slab')
    # 东南角院墙与山墙相咬，内侧补柱间一皮，瓦头不露进廊内。
    if q>0:
        s.f(79,70,-39,80,71,-39,BRICK)
        s.f(79,72,-39,80,74,-39,PLASTER)
        s.f(79,75,-39,80,75,-39,'dark_oak_log[axis=x]')
    # 明间两面与后梢两小门。槛嵌地面，折扇脚下不断，侧枕与台面齐。
    for u,z,r in ((69,-56,3),(78,-56,3),(78,-70,1),(78,-42,1)):
        s.f(u*q,69,z-r,u*q,69,z+r,'stripped_mangrove_log[axis=z]')
        for j in (-1,1):
            s.put(u*q,69,z+j*(r+1),PALE)
    # 以后廊柱为界，进深较前廊少一格。下承短梁，两头用半阶收肩。
    for v in (-67,-60,-52,-45):
        s.f(79*q,75,v,80*q,75,v,'dark_oak_log[axis=x]')
        for u,side in ((79,'west' if q>0 else 'east'),(80,'east' if q>0 else 'west')):
            s.put(u*q,74,v,'spruce_stairs[half=top,facing='+side+']')
    for a,b in ((-73,-67),(-67,-60),(-60,-52),(-52,-45),(-45,-39)):
        for v,side in ((a+1,'north'),(b-1,'south')):
            s.put(81*q,74,v,'dark_oak_stairs[half=top,facing='+side+']')
        # 图样窗记定位置，前期画本仅参照开窗外观。下碱暂取一格，上接窗心，边抹落到槛面。
        if a<-56<b:
            continue
        mid={(a+b)//2,(a+b+1)//2}
        for u in ((69,) if a==-73 or b==-39 else (69,78)):
            for v in range(a+1,b):
                s.put(u*q,71,v,RED if v in mid else GLASS)


def audience_wing(s,q):
    """正大光明东西配殿。样001-2分五间，569图20校柱距，穿堂连横甬路。"""
    # u 从正殿朝各小院增加，v 从明间往南。保留原台沿、阶位及两院连墙。
    def box(u,y,v,U,Y,V,mat):
        s.f(q*u,y,v-56,q*U,Y,V-56,mat)
    def line(u,y,v,U,V,mat):
        box(u,y,v,U,y,V,mat)
    def post(u,v):
        line(u,70,v,u,v,PALE)
        box(u,71,v,u,74,v,RED)
        line(u,75,v,u,v,GREEN)
    # 样001-2。分开量前檐、装修线和后檐四列。总深仍十六格，向月台一面出廊四格。
    # 前廊柱内可并行三列，室内九格，背院廊三格。后柱仍接东折廊及院墙。
    front=69
    s.room(73*q,-56,35,17,5,'w' if q>0 else 'e','palace','juan',h=8,furniture=False)
    line(62,69,-19,84,19,'smooth_quartz')
    line(63,69,-18,83,18,'polished_andesite')
    # 两配殿临月台的一面。图7和图14出阶约台明宽的六分之一。
    # 外口三行石面与横甬路接平，最里一级抬高，垂带不挤占七列步道。
    side='east' if q>0 else 'west'
    line(58,68,-3,60,3,STONE)
    line(61,69,-3,61,3,'polished_diorite_stairs[facing='+side+']')
    line(85,69,-3,85,3,'stone_brick_stairs[facing='+('west' if q>0 else 'east')+']')
    for v in (-4,4):
        line(58,68,v,60,v,PALE)
        line(61,69,v,65,v,PALE)
    line(62,69,-3,62,3,STONE)
    line(front,69,-3,front,3,STONE)
    box(65,70,-17,81,75,17,'air')
    cols=(-17,-11,-4,4,11,17)
    lintel='stripped_mangrove_log[axis=z]'
    tie='stripped_mangrove_log[axis=x]'
    for v in (-17,17):
        box(front,70,v,78,71,v,BRICK)
        box(front,72,v,78,75,v,PLASTER)
    for u in (65,front,78,81):
        line(u,75,-17,u,17,GREEN if u in (65,81) else lintel)
        line(u,76,-17,u,17,lintel)
        for v in cols:
            post(u,v)
    for v in cols:
        line(65,76,v,81,v,tie)
        # 檐柱与前金柱用短梁扣合，梁下两端收半斜撑。柱间不添立扇。
        line(66,75,v,front-1,v,'dark_oak_log[axis=x]')
        for x,east in ((66,q<0),(front-1,q>0)):
            face='east' if east else 'west'
            line(x,74,v,x,v,'spruce_stairs[half=top,facing='+face+']')
    for a,b in zip(cols,cols[1:]):
        for z,face in ((a+1,'north'),(b-1,'south')):
            line(65,74,z,65,z,'dark_oak_stairs[half=top,facing='+face+']')
        # 保留檐廊通透，开间两端有木替，柱上额外侧压一线青绿。
        line(65,75,a+1,65,b-1,'stripped_warped_stem[axis=z]')
    # 两山统一下碱，上部沿原卷棚的两道横木分色，保留灰瓦不加脊饰。
    for v in (-17,17):
        line(69,76,v,78,v,'stripped_warped_stem[axis=x]')
        line(69,77,v,77,v,'cyan_terracotta')
        line(71,78,v,75,v,'stripped_warped_stem[axis=x]')
        for u in (70,76):
            line(u,77,v,u,v,GREEN)
        line(73,77,v,73,v,'warped_planks')
    # 样001-2明间两面均画四扇，外扇留平，中扇折进，
    # 边梃间开口小于明间柱距。后梢短记仅作小门，并非又一穿堂。
    def opened(u,v,r,fold):
        line(u,74,v-r,u,v+r,lintel)
        for j in (-1,1):
            if not fold:
                box(u,70,v+2*j,u,73,v+2*j,RED)
            lateral='north' if j>0 else 'south'
            face='east' if (u==front)==(q>0) else 'west'
            leaves=((v+3*j,face),(v+2*j,lateral)) if fold else ((v+j,lateral),)
            for z,d in leaves:
                orient='[facing='+d+',half=bottom,open=true]'
                line(u,70,z,u,z,'mangrove_trapdoor'+orient)
                line(u,71,z,u,z,'mangrove_trapdoor'+orient)
                box(u,72,z,u,73,z,'oak_trapdoor'+orient)
    for u in (front,78):
        opened(u,0,3,True)
        for a,b in zip(cols,cols[1:]):
            if a<0<b:
                continue
            if u==78 and (a==-17 or b==17):
                opened(u,(a+b)//2,2,False)
                continue
            line(u,70,a+1,u,b-1,BRICK)
            line(u,71,a+1,u,b-1,lintel)
            box(u,72,a+1,u,74,b-1,GLASS)
            # 下槛以上分格，上部借透空折板收楣。仅示木格分层，不照搬早期花纹。
            m=u-1 if u==front else u+1
            side='east' if (m>u)==(q>0) else 'west'
            line(m,75,a+1,m,b-1,lintel)
            line(m,74,a+1,m,b-1,'mangrove_trapdoor[facing='+side+',half=top,open=true]')
            for j in sorted({(a+b)//2,(a+b+1)//2}):
                box(u,72,j,u,74,j,RED)
    # 明间门楣上透格。仅作前檐收扇和小木分层，不指认格心花样。
    side='east' if q>0 else 'west'
    line(front-1,75,-3,front-1,3,lintel)
    line(front-1,74,-3,front-1,3,'oak_trapdoor[facing='+side+',half=top,open=true]')
    for v in (-3,3):
        line(front-1,74,v,front-1,v,tie)
    # 梢、次间连用。穿堂两边的内门及短台沿用原作意拟，不指为专室。
    for sign in (-1,1):
        v=4*sign
        for a,b in ((front+1,70),(74,77)):
            line(a,70,v,b,v,BRICK)
            box(a,71,v,b,74,v,PLASTER)
        for u in (70,74):
            box(u,70,v,u,74,v,RED)
        line(71,74,v,73,v,tie)
        line(front+1,75,v,77,v,FRAME+'[axis=x]')
        z=sign*7
        line(77,70,z-sign,77,z+2*sign,'spruce_planks')
        line(77,71,z,77,z+sign,'spruce_slab')
        line(front,76,z,78,z,tie)
        line(74,75,z,74,z,'lantern[hanging=true]')


def east_passage_rear(s):
    """东穿堂后檐。样001-2核三处门记，图20核明间后阶对横路。"""
    # 后阶原宽七格，两端踏在草地上。保留七列原踏面、五格横路及门内外脚高。
    # 取前阶下三格的进深，在后阶两侧收带，侧石、束边和材质按院内台明推拟。
    for side in (-1,1):
        end=-56+3*side
        rim=end+side
        s.flat(85,end,88,end,STONE)
        s.flat(85,rim,87,rim,PALE)
        s.flat(82,rim,84,rim,PALE,69)
        s.put(85,69,rim,'polished_diorite_stairs[facing=west]')
    # 后廊柱头原有横梁。续齐明间及两梢上枋，让次间的窗楣各止于本间。
    # 明间外侧薄格与前檐相应，内侧接短托。梢门窄，只作两边框和收肩。
    # 门扇、通行宽度和内隔沿用旧位。未见图注匾额或专室陈设。
    for z,r in ((-70,2),(-56,3),(-42,2)):
        s.flat(79,z-r,79,z+r,RED+'[axis=z]',75)
        s.flat(77,z-r,77,z+r,FRAME+'[axis=z]',75)
        for side,face in ((-1,'north'),(1,'south')):
            v=z+side*r
            s.put(79,74,v,RED+'[axis=x]')
            s.put(77,74,v,'spruce_stairs[half=top,facing='+face+']')
        if z==-56:
            s.flat(79,z-2,79,z+2,'oak_trapdoor[facing=west,half=top,open=true]',74)
            s.flat(77,z-2,77,z+2,'dark_oak_trapdoor[facing=east,half=top,open=true]',74)


def east_court_rows(s):
    '''样001-2东配殿后院。三间各出一面廊，北房前出、倒座南出。'''
    hx,hz='dark_oak_log[axis=x]','spruce_log[axis=z]'
    post='stripped_spruce_log'
    # 小院西北沿原折廊至正房山墙，东界留给勤政路。门内短横墙不穿过房身。
    # 两山短墙到转角檐柱、倒座西耳之后。下沿让出原配殿台明。
    for a,b,v in ((82,87,-73),(79,83,-37)):
        s.flat(a,v,b,v,BRICK,70)
        s.f(a,71,v,b,72,v,PLASTER)
        s.flat(a,v,b,v,SLATE,73)
        for w in (v-1,v+1):
            s.flat(a,w,b,w,SLAB,73)
    s.flat(85,-73,86,-73,BRICK,69)
    for z in (-77,-35):
        north=z-4
        south=z+4
        # 前后两列门均有简画隔扇。北排北檐次间只有一格短记，不照搬南面的通窗。
        s.room(95,z,15,9,3,'s' if z==-77 else 'n','study','juan',h=6,eave=1,furniture=False)
        s.f(88,70,north,102,74,south,'air')
        for u in (88,102):
            s.flat(u,north,u,south,BRICK,70)
            s.f(u,71,north,u,73,south,PLASTER)
        for u in (88,92,98,102):
            s.flat(u,north,u,south,hz,74)
            for v in (north,south-2,south):
                s.put(u,70,v,STONE)
                s.f(u,71,v,u,73,v,post)
        for v in (north,south-2,south):
            s.flat(88,v,102,v,hx,74)
            if v==south:
                for u in (89,93,97,101):
                    face='east' if u in (89,93) else 'west'
                    s.put(u,73,v,'spruce_stairs[half=top,facing='+face+']')
                continue
            for u in (90,100):
                s.flat(u-1,v,u+1,v,BRICK,70)
                s.flat(u-1,v,u+1,v,hx,73)
                if z==-77 and v==north:
                    s.f(u-1,71,v,u+1,72,v,PLASTER)
                    s.f(u,71,v,u,72,v,GLASS)
                else:
                    s.f(u-1,71,v,u+1,72,v,GLASS)
                    s.f(u,71,v,u,72,v,FRAME)
            s.flat(93,v,97,v,hx,73)
            s.flat(93,v,97,v,STONE,69)
            for u,face in ((93,'east'),(97,'west')):
                for w in (v,v+(1 if v==north else -1)):
                    a='[open=true,facing='+face+']'
                    s.put(u,70,w,'dark_oak_trapdoor'+a)
                    s.f(u,71,w,u,72,w,'spruce_trapdoor'+a)
        # 两梢留矮案，空出中间走道。无器物原签。
        s.flat(88,z-1,102,z-1,hx,74)
        for u in (89,101):
            s.flat(u,z-2,u,z,'spruce_planks',70)
            s.flat(u,z-2,u,z,'dark_oak_slab',71)
        for u in (91,99):
            s.put(u,73,z-1,'chain')
            s.put(u,72,z-1,'lantern[hanging=true]')
        for v,face in ((north-2,'south'),(south+2,'north')):
            s.flat(92,v,98,v,'air',69)
            s.flat(93,v,97,v,'stone_brick_stairs[facing='+face+',half=bottom]',69)
            for u in (92,98):
                s.put(u,69,v,'polished_andesite_slab')
    # 北屋东侧偏后的一格，倒座西侧同北沿，东侧偏南。依小格门线开向各自的窄院。
    east_court_ear(s,102,106,-81,-78,1)
    east_court_ear(s,84,88,-37,-33,1)
    east_court_ear(s,102,106,-35,-31,-1)
    for v in (-73,-38):
        # 两次过门位于东山与院墙之间，地平相接。门框内两格，收扇不挡进小间。
        s.flat(103,v,106,v,STONE)
        for u in (103,106):
            s.put(u,69,v,'andesite')
            s.f(u,70,v,u,72,v,post)
        s.flat(103,v,106,v,hx,72)
        s.flat(103,v,106,v,SLATE,73)
        for w in (v-1,v+1):
            s.flat(103,w,106,w,SLAB,73)
        for u,f in ((104,'east'),(105,'west')):
            s.f(u,69,v,u,71,v,'dark_oak_trapdoor[open=true,facing='+f+']')
    s.flat(104,-77,105,-70,BRICK)
    # 正房东山过门南端随阶前横折。样001-2可见过门和踏跺，铺面宽度依既有夹道推拟。
    s.flat(98,-70,103,-70,BRICK)
    s.flat(104,-40,105,-36,BRICK)
    s.flat(85,-32,86,-28,BRICK)
    for v in (-73,-38):
        s.flat(104,v,105,v,STONE)
    s.flat(94,-30,96,-22,BRICK)
    s.flat(94,-43,96,-40,BRICK)


def east_court_ear(s,a,b,n,k,q):
    '''正倒座身旁小格。单间面窄，不与大屋凿通，不据耳房称谓指定用途。'''
    wall=b if a==102 else a
    front,back=(k,n) if q==1 else (n,k)
    s.flat(a+1,n,b-1,k,BRICK)
    s.flat(wall,n,wall,k,BRICK,69)
    s.f(wall,70,n,wall,72,k,PLASTER)
    for v in (front,back):
        for u in (a+1,b-1):
            s.put(u,69,v,STONE)
            s.f(u,70,v,u,72,v,'stripped_spruce_log')
        s.flat(a,v,b,v,'spruce_log[axis=x]',72)
        s.f(wall,69,v,wall,71,v,'stripped_spruce_log')
    s.put(a+2,69,back,BRICK)
    s.f(a+2,70,back,a+2,71,back,PLASTER)
    s.flat(a+1,front,b-1,front,STONE)
    # 一侧借大屋山墙。门在中线，净高三格。
    lo,hi=(a+1,b) if a==102 else (a,b-1)
    for v in range(n,k+1):
        d=min(v-n,k-v)
        s.flat(lo,v,hi,v,SLATE if d==0 else 'spruce_log[axis=x]',73)
        if d:s.flat(lo,v,hi,v,SLAB if d==1 else SLATE,74)
    s.flat(lo,front+q,hi,front+q,SLAB,73)


def west_mountain_court_finish(s):
    """样001-2西跨院北房、配殿后西小院。柱缝与接墙取地盘，托木和台沿材料为推拟。"""
    b=s.b
    # 西殿后廊包山，两端的长墙在台明上接山，不把南梢旁一格深缝当作门。
    for z in (2430,2466):
        b.fill(1214,70,z,1214,71,z,BRICK)
        b.fill(1214,72,z,1214,73,z,PLASTER)
        b.set(1214,74,z,SLATE)
    b.set(1214,74,2429,SLAB)
    b.fill(1214,74,2467,1217,74,2467,SLAB)
    b.set(1218,74,2467,SLATE)
    # 只清原先向南多绕的砌体和悬瓦。南台边仍用白石，纵墙足下另起。
    b.fill(1213,70,2467,1213,73,2467,'air')
    b.fill(1213,69,2468,1217,73,2468,'air')
    b.fill(1213,74,2468,1216,74,2469,'air')
    # 封山外原整格石带与廊内分离，改半高压面，只供沿墙下行，不作穿门踏跺。
    b.fill(1212,69,2467,1217,69,2467,'smooth_quartz_slab')
    b.fill(1213,68,2468,1217,68,2468,'andesite')
    # 西小院正、倒座台沿。石阶和十字旧道不断，收石止于正房后檐，不另铺上山新路。
    for wall,front,back in ((2428,2432,2422),(2466,2464,2474)):
        for lo,hi in ((1189,1194),(1200,1205)):
            b.fill(lo,68,front,hi,68,front,'andesite')
        for x in range(1189,1206):
            if b.get(x,68,back)!=BRICK:b.set(x,68,back,'andesite')
        for x in (1188,1206):
            for lo,hi in ((min(front,back),wall-1),(wall+1,max(front,back))):
                for z in range(lo,hi+1):
                    if b.get(x,68,z)!=BRICK:b.set(x,68,z,'andesite')
        for x in (1189,1205):
            b.set(x,73,wall,'dark_oak_log[axis=x]')
    # 北屋进深线与前廊柱缝相交，托在廊枋下。背墙前只收短边，原案和收扇保留。
    for x in (1190,1195,1199,1204):
        b.set(x,73,2429,'spruce_log[axis=z]')
    for x in (1195,1199):
        b.set(x,73,2425,'dark_oak_stairs[half=top,facing=north]')
        b.set(x,73,2427,'dark_oak_stairs[half=top,facing=south]')
        b.set(x,73,2426,'spruce_slab[type=top]')
    # 西跨院两间耳屋按原中柱补一缝。隔心收在柱边，不堵到外间的横行口。
    for x in (1131,1167):
        for z,side,end in ((2407,'south','north'),(2409,'north','south')):
            b.set(x,70,z,'dark_oak_trapdoor[open=true,facing='+side+']')
            b.set(x,71,z,'oak_trapdoor[open=true,facing='+side+']')
            b.set(x,72,z,'spruce_stairs[half=top,facing='+end+']')
        b.set(x,72,2408,'dark_oak_slab[type=top]')
    # 正房两次间原短隔顶与梁间有一格空带。上接横楣，正中仍沿旧灯和柱列留空。
    for x in (1142,1156):
        b.fill(x,74,2407,x,74,2409,'stripped_spruce_log[axis=z]')
        b.set(x,74,2410,'spruce_stairs[half=top,facing=north]')
        b.set(x,74,2411,'spruce_stairs[half=top,facing=south]')
    for x in (1146,1152):
        b.fill(x,74,2407,x,74,2409,'spruce_log[axis=z]')
        b.set(x,73,2407,'dark_oak_stairs[half=top,facing=north]')
        b.set(x,74,2411,'dark_oak_stairs[half=top,facing=south]')
    for x in (1137,1142,1146,1152,1156,1161):
        b.set(x,74,2413,'dark_oak_log[axis=z]')


def west_cross_screens(s):
    '''样001-2北房明间门格较多，两旁二间小屋各在近中间的一间开窄门。'''
    # 明间原有通路宽三。左右各收两节扇，通向院内的步位仍在柱中。
    for u,d in ((-149,'east'),(-145,'west')):
        for v in (-92,-93):
            edge='[open=true,facing='+d+']'
            s.put(u,70,v,'dark_oak_trapdoor'+edge)
            s.f(u,71,v,u,72,v,'spruce_trapdoor'+edge)
        s.put(u,73,-93,'dark_oak_log[axis=z]')
    s.flat(-149,-92,-145,-92,STONE,69)
    # 两耳房门符各在靠近正房的一间。过门收一对木扇，维持台阶与旧走位。
    for u in (-163,-131):
        s.flat(u-1,-94,u+1,-94,STONE,69)
        for x,d in ((u-1,'east'),(u+1,'west')):
            s.f(x,70,-94,x,72,-94,'spruce_trapdoor[open=true,facing='+d+']')
        s.flat(u-1,-94,u+1,-94,'dark_oak_log[axis=x]',73)
    # 厢房明间门记在廊内柱线。将旧靠框两节改为成对收扇，北南各靠一边，保留中间三格。
    for q in (-1,1):
        front=-147+16*q
        s.flat(front,-75,front,-71,STONE,69)
        for v,d in ((-75,'south'),(-71,'north')):
            for x in (front,front+q):
                t='[open=true,facing='+d+']'
                s.put(x,70,v,'dark_oak_trapdoor'+t)
                s.f(x,71,v,x,72,v,'spruce_trapdoor'+t)
            s.flat(front+q,v,front,v,'spruce_log[axis=x]',73)


def west_court_edges(s):
    """样001-2、样1203。两厢廊前到南门墙、七间西山与门旁墙折。"""
    # 只沿现有台明收一格。南北接原散水，横甬路、阶侧低石和院内露地保留。
    # 铺料和宽度属推拟，北边不沿山另起后屋或台阶。
    for u in (-159,-135):
        s.flat(u,-82,u,-76,'andesite')
        s.flat(u,-70,u,-67,'andesite')
    # 门偏西，西抱框下原留一格草。顺两厢南山的散水贴到门石，不推移槛口。
    for u in (-151,-145):
        s.put(u,68,-64,'andesite')
    s.put(-151,68,-66,BRICK)
    # 两侧收扇占去墙内一步，砖脚在抱框旁退一格相接。外侧西行让开收扇末端。
    s.flat(-152,-67,-151,-67,BRICK)
    s.put(-144,68,-67,BRICK)
    s.put(-151,68,-63,'andesite')
    # 七间北排西山退开一间。小巷南端在原石铺与横砖道之间补一格，站位仍在草地。
    s.put(-155,68,-16,'polished_andesite')
    # 西端折墙、东山旁门墙及北院东厢背后横墙止点。后画的檐瓦不能覆盖墙心。
    for u,v in ((-156,-23),(-115,-21),(-115,-19),(-115,-75)):
        s.put(u,74,v,SLATE)


def west_cross_eaves_and_apron(s):
    """G037 样001-2、样1203。两厢南山与门墙连成一线，西墙贴山脚，不开后门。"""
    # 通用屋身的两层倒挂木在墙端留半格透缝。顺原梁头外侧贴木收口，
    # 上承披水，原柱头、伸臂和两片收扇均保留。外露木色与挑出量推拟。
    for q in (-1,1):
        x=-147+13*q
        s.put(x,73,-64,'spruce_log[axis=z]')
        s.put(x+q,73,-64,'spruce_slab[type=top]')
    # 厢房南山已有一格散水，接到南门两抱框外。门墙里侧只收至柱边。
    for a,b in ((-159,-152),(-144,-135)):
        s.flat(a,-64,b,-64,'andesite')
        s.flat(a,-66,b,-66,BRICK)
    # 对齐南山与墙垛下碱，不翻到门槛上。墙身及门内原砖路不变。
    for a,b in ((-160,-151),(-144,-134)):
        s.flat(a,-65,b,-65,BRICK)
    # 两耳山端到厢房北山之间，墙脚和前后两段台沿在角上搭接。
    for u,inside in ((-170,-169),(-124,-125)):
        s.flat(u,-93,u,-82,BRICK)
        s.flat(inside,-92,inside,-84,'andesite')
    # 西边随墙转北，耳房台明外突一格。只沿原地面绕过，不填岸、不平坡。
    # 东厢后已有横墙和两面收石，仅补南侧至南山。
    s.flat(-171,-92,-171,-64,'andesite')
    s.flat(-172,-100,-172,-92,'andesite')
    s.put(-171,68,-100,'andesite')
    s.flat(-123,-74,-123,-64,'andesite')


def audience_wall_turns(s):
    """样001-2。院口依墙开，东小院两道横墙各有一门，北排西山外留短夹院。"""
    # 横墙与两座配殿的后廊外柱相接。台石上折一格就近前一缝，不堵后廊。
    # 东折头保留柱外原灯，西接头从原短垛南折后转东。均不动原柱、额枋及台边。
    for u,v in ((82,-44),(82,-45),(-83,-74),(-83,-73),(-82,-73)):
        s.put(u,70,v,BRICK)
        s.f(u,71,v,u,72,v,PLASTER)
        s.put(u,73,v,PLASTER if v!=-45 else BRICK)
        if v!=-45:
            s.put(u,74,v,SLATE)
    s.put(-83,74,-75,SLATE)
    for u,v in ((-84,-74),(-84,-73),(-83,-72),(-82,-72),(82,-43)):
        s.put(u,74,v,SLAB)

    # 图中横墙两门各约三间屋宽的七分之一。门头随墙帽，朱框、低槛参早绢本。
    # 门内收扇倚门框，行人走中间三格。墙脚的砖和路口整石齐平。
    for v in (-44,-21):
        s.f(94,69,v,96,72,v,'air')
        s.flat(93,v-1,97,v+1,STONE)
        s.flat(94,v,96,v,'mangrove_planks')
        s.flat(93,v,97,v,'stripped_mangrove_log[axis=x]',73)
        s.flat(92,v,98,v,SLATE,74)
        for u in (93,97):
            s.put(u,69,v,'polished_andesite')
            s.f(u,70,v,u,72,v,RED)
            s.put(u,69,v-1,BRICK)
            s.f(u,70,v-1,u,72,v-1,'mangrove_planks')
            s.put(u,73,v-1,'dark_oak_log[axis=z]')
        for side in (-1,1):
            s.flat(93,v+side,97,v+side,SLAB,74)
            s.flat(94,v+side,96,v+side,'mangrove_slab[type=top]',73)
            for u in (92,98):
                s.put(u,69,v,BRICK)
                s.put(u,70,v,BRICK)
                s.put(u,68,v+side,BRICK)
        # 墙脚收至门旁，按院内同色砖处理，未据此凿水沟。
        for u,U in ((84,91),(99,105)):
            s.flat(u,v-1,U,v-1,BRICK)
            s.flat(u,v+1,U,v+1,BRICK)
    # 倒座东侧小门外，贴院中横墙的砖脚折入两格宽的夹道，接原门石。
    s.flat(104,-42,105,-41,BRICK)
    # 正房东山。贴建小间靠北，过门偏南。露出的墙身以砖为下碱，顺槛折回。
    for v in (-73,-38):
        s.flat(103,v-1,106,v-1,BRICK)
        s.flat(103,v+1,106,v+1,BRICK)
        s.flat(104,v,105,v,'mangrove_planks')
        s.flat(103,v,106,v,'stripped_mangrove_log[axis=x]',72)
        for u in (103,106):
            s.f(u,70,v,u,71,v,RED)
    for v in (-77,-76,-75,-74):
        s.put(103,69,v,BRICK)
    for u in (88,102):
        s.flat(u,-80,u,-76,BRICK,71)
        s.flat(u,-80,u,-76,'stripped_spruce_log[axis=z]',73)
    # 山面穿枋露端，厅屋上部依旧不贯窗，承东耳房的檩头照旧。
    s.put(102,73,-78,'spruce_log[axis=x]')
    s.put(88,73,-78,'spruce_log[axis=x]')

    # 西院两处墙门有别于罩门。保留向西出和折向南的三格净口，不另加独立屋顶。
    for x,z,along in ((-115,-55,True),(-111,-20,False)):
        dx,dz=(0,1) if along else (1,0)
        s.flat(x-dx,z-dz,x+dx,z+dz,'mangrove_planks')
        axis='z' if along else 'x'
        s.flat(x-2*dx,z-2*dz,x+2*dx,z+2*dz,'stripped_mangrove_log[axis='+axis+']',73)
        for d in (-1,1):
            u=x+d*3*dx
            v=z+d*3*dz
            s.f(u,69,v,u,70,v,BRICK)
            s.put(u,73,v,PLASTER)

    # 值房院七间北排退开西墙约一间，五间南排再收两间。西端留天井，不填一间房。
    # 只做墙根、山墙下碱与短路转角。两山间的露地和原站位不抬高。
    s.flat(-155,-23,-153,-23,BRICK)
    s.flat(-153,-22,-153,-17,BRICK)
    s.flat(-155,-22,-155,-17,'polished_andesite')
    s.flat(-154,-17,-153,-17,'polished_andesite')
    s.flat(-155,-24,-152,-24,BRICK,70)
    s.flat(-156,-24,-156,-17,BRICK,70)
    s.put(-156,74,-24,SLATE)
    for u,v in ((-151,-21),(-141,-6)):
        s.flat(u,v-2,u,v+2,BRICK,71)
        s.flat(u,v-2,u,v+2,'stripped_spruce_log[axis=z]',73)
        s.put(u,74,v,'stripped_spruce_log[axis=x]')
    # 倒座西山外贴台一步小路，北折朝向偏西两间的北排，不通宫墙背面。
    s.flat(-143,-10,-143,-4,BRICK)
    s.flat(-142,-11,-141,-11,'polished_andesite')


def audience_wings(s):
    """样001-2，图20。明间穿堂对月台侧阶，两院门路不作镜像。"""
    s.flat(-148,-58,137,-54,BRICK)
    s.flat(-149,-19,109,-15,BRICK)
    # 两小院前的夹道横路接上绕墙砖路。西侧折墙比东侧多伸两格。
    for side in (-1,1):
        s.flat(side*100,-14,side*104,-14,BRICK)
    s.flat(-101,-9,-100,-9,BRICK)
    s.flat(-188,6,190,10,BRICK)
    # 东西罩门与二宫门值房。罩门旁的小房分别横置、纵置。
    # 顺山值房南临弓河，两罩门墙在二宫门中线以北。
    # 西如意门短墙接北岸通墙。样001-2与样1203均无值房院南侧向岸外的凸折。
    s.wall(-189,-3,-189,3,h=6,main=True)
    s.wall(-189,-3,-116,-3,h=6,main=True)
    s.wall(-116,-3,-57,-3,(-97,),h=6,main=True)
    s.wall(57,-3,111,-3,(97,),h=6,main=True)
    s.wall(111,-3,111,0,h=6,main=True)
    for q in (-1,1):
        # 样001-2、001-3两山的短墙与值房后墙同线。接到门台边上，不能从台帮绕进后院。
        # 墙脚避开既有的两层台石。两外梢的通墙在后檐收头，不顺山包到南面。
        s.wall(20*q,-3,23*q,-3,h=6,main=True)
        s.f(19*q,71,-3,19*q,74,-3,'red_terracotta')
        s.put(19*q,75,-3,SLATE)
        for v in (-4,-2):
            s.put(19*q,75,v,SLAB)
        s.room(40*q,1,33,9,5,'s','service','juan',h=6,furniture=False)
        waiting_bays(s,q)
        s.flat(93*q,-31,99*q,5,BRICK)
        s.wall(78*q,-37,78*q,-3,(-17,))
        if q>0:s.wall(78,-21,110,-21)
        audience_wing(s,q)
        audience_gable_returns(s,q)
    # 样图西小院西墙有门，北边通山，西南门户另通外排房。
    s.wall(-115,-76,-115,-4)
    west_small_court(s)
    west_flank_rooms(s)
    # 东北洞明堂五间、其南新添的三间正房、南头倒座，廊转角接东配殿。
    # 东小院与勤政前廊共界，正倒座较图20轴线西收约四格，洞明堂西收约五格。
    s.wall(107,-109,107,-3,(-56,-17))
    s.wall(83,-44,107,-44)
    s.flat(93,-99,97,-36,BRICK)
    dongming_bend(s)
    dongming_hall(s)
    east_court_rows(s)
    east_passage_rear(s)
    s.room(83,-9,11,7,2,'e','service','gable',h=5,eave=1)
    # 横甬路东端止于勤政殿西侧。两院后路在东廊、北院间相通。
    s.flat(76,-89,88,-85,BRICK)
    s.flat(82,-84,88,-84,BRICK)
    s.flat(82,-86,82,-84,'stone_brick_stairs[facing=west]',69)
    s.flat(38,-99,38,-97,'polished_diorite_stairs[facing=west]',70)
    # 西跨院前列东西厢房。北沿留长春仙馆过桥去寿山的路。
    s.wall(-170,-94,-170,-65)
    s.wall(-124,-94,-124,-65)
    s.wall(-170,-65,-124,-65)
    s.wall(-124,-76,-115,-76)
    # 图20，跨院南门外的竖路到西小院横路即东折。两列房各向院内开门。
    # 南北旧通铺穿过北房后墙，墙外及南列西山外两段无出口，恢复露地。
    s.flat(-149,-96,-145,-54,BRICK)
    s.flat(-149,-53,-145,-26,'grass_block')
    s.flat(-149,-25,-145,-11,BRICK)
    s.flat(-149,-10,-145,-6,'grass_block')
    west_cross(s)
    west_cross_screens(s)
    west_rows(s)
    west_wickets(s)
    audience_wall_turns(s)
    west_cross_eaves_and_apron(s)
    west_court_edges(s)
    west_mountain_court_finish(s)
    for x,z,seed in ((-108,-49,169),(-89,-63,171),(86,-88,299),(103,-63,301)):
        s.tree(x,z,seed,True,7)


def zhengda_beam_joints(s):
    """G1043。分清金柱、顺进深的梁与天花横木。榫在柱内，只露肩口。
    样001-2、001-4定柱线。资料150页14、15、18、26、42借用材等级，
    570页19只取檐下青蓝层次。未按同治重修的斗口定咸丰内檐。
    """
    def at(i,h,j):
        return s.b.get(s.x+i,h,s.z-84+j)
    def put(i,h,j,m):
        s.put(i,h,j-84,m)
    def shoulder(face,wood='dark_oak'):
        return wood+'_stairs[half=top,facing='+face+']'
    across='dark_oak_log[axis=x]'
    along='dark_oak_log[axis=z]'
    axes=(-23,-14,-5,5,14,23)

    # 内外柱间原有穿廊的上梁。在梁下补较细的穿插枋，坐到柱身，不另叠一攒斗栱。
    # 两尽端也有廊柱。沿用两端原转角木，不切断山面来枋。
    for i in (-32,*axes,32):
        for j,m in ((13,shoulder('north','dark_prismarine')),
                    (14,'warped_slab[type=top]'),(15,shoulder('south','dark_prismarine'))):
            if at(i,81,j)==along and at(i,80,j) in (None,'air'):
                put(i,80,j,m)
    # 让前后金柱在额枋处通身。梁下靠柱收肩，避开门扇和书格。
    for i in axes:
        for q in (-1,1):
            j=12*q
            if at(i,79,j)==across and at(i,78,j)==at(i,80,j)==RED:
                put(i,79,j,RED)
            if at(i,78,j-q) in (None,'air') and at(i,79,j-q)==along:
                put(i,78,j-q,shoulder('north' if q<0 else 'south'))

    # 细横木按天花帽儿梁径八九寸的量级取上半格。梁下让出半格，
    # 梁身顺进深贯通。山墙画框、御座上方彩心及下方原有边枋留在原位。
    for j in (-6,0,6):
        for i in range(-29,30):
            u=abs(i)
            if (j<=0 and u<=6) or at(i,79,j)!=across:
                continue
            if i in axes:
                m=along
            elif j<=0 and u==7:
                m=shoulder('west' if i>0 else 'east')
            elif u==29:
                m=shoulder('east' if i>0 else 'west')
            else:
                m='dark_oak_slab[type=top]'
            put(i,79,j,m)


def zhengda_return180(s):
    """正大光明。两山画框顶收贴木，殿内井心内退。刻法取意，未见仰样。"""
    def at(i, h, j):
        return s.b.get(s.x+i, h, s.z-84+j)

    # 样001-4两列金柱之间，框顶占左右尽间外沿各一格。
    # 不切框。末两井收窄，留出沿山的贴木，跨过框端直到两金柱间。
    for q in (-1, 1):
        for j in range(-11, 12):
            h = j % 6
            if h in (0, 3):
                continue  # 原横木从上越过
            s.put(31*q, 80, j-84, 'stripped_dark_oak_log[axis=z]')
            s.put(29*q, 80, j-84, 'stripped_spruce_log[axis=z]')
            for u in (28, 30):
                if h in (1, 5):
                    side = 'north' if h == 1 else 'south'
                    s.put(u*q, 80, j-84, 'spruce_stairs[half=top,facing='+side+']')
                else:
                    s.put(u*q, 80, j-84, 'oak_slab[type=top]')

    # 6/135 咸丰十年见木天花深雕，150/367、370 区分贴梁支条、天花板刀作。
    # 借木面板和深色实衬做凹凸，不留透见瓦底的孔。避开御座彩心、后廊及灯链。
    for i in range(-30, 31):
        for j in range(-11, 12):
            if at(i, 80, j) != 'oak_slab[type=top]':
                continue
            if at(i, 81, j) in (None, 'air') and at(i, 79, j) in (None, 'air'):
                side = 'west' if i > 0 else 'east'
                s.put(i, 81, j-84, 'dark_oak_slab[type=bottom]')
                s.put(i, 80, j-84, 'oak_trapdoor[half=top,facing='+side+']')


def zhengda_rear_ties(s):
    """样001-2后廊柱缝。六尺廊压成四格，梁下退半格，横门仍从原口通行。"""
    along='dark_oak_log[axis=z]'
    def at(i,h,v):
        return s.b.get(s.x+i,h,s.z+v)

    for q in (-1,1):
        # 原进深梁上层沿用通用竖纹。只顺回原材，不加梁，不碰南北两道檐枋。
        for u in (5,14,23):
            for v in range(-99,-72):
                if at(q*u,81,v)==FRAME:
                    s.put(q*u,81,v,along)

        # 后廊两条横门轴原已有下枋。余四轴在原梁下接柱，梁肩朝柱收。
        # 只露倒阶和半板，天花井、两次间透格与明间扇头均保留。
        for u in (5,23):
            for v,side in ((-99,'north'),(-98,None),(-97,'south')):
                if at(q*u,80,v)==along and at(q*u,79,v) in (None,'air'):
                    mat='dark_oak_stairs[facing='+side+',half=top]' if side else 'dark_oak_slab[type=top]'
                    s.put(q*u,79,v,mat)

        # 梢、尽间实墙的内沿。依天花原青绿贴梁向下收半格，不给实墙加窗。
        for u in range(15,32):
            if at(q*u,79,-100)==PLASTER and at(q*u,79,-99) in (None,'air'):
                s.put(q*u,79,-99,'warped_slab[type=top]')

        # 两山后金柱原在横枋处隔断一格。与内六柱用同一收法，画框止于更南两格。
        u=q*32
        if at(u,78,-96)==at(u,80,-96)==RED and at(u,79,-96)=='dark_oak_log[axis=x]':
            s.put(u,79,-96,RED)

        # 样001-4未署年，只标识模型已有的两处横门。木槛嵌平，不给旧线添一级。
        for v in (-99,-98,-97):
            if at(q*14,70,v)==STONE and at(q*14,76,v)==along:
                s.put(q*14,70,v,'stripped_dark_oak_log[axis=z]')


def zhengda_ceiling(s):
    """正大光明殿内木天花。资料6页135咸丰十年见闻，150页42、68、367、368、561、562。
    依现梁线留凹面，不推定原雕纹、井数。北廊已入室，南檐廊与两山廊不封。
    """
    axes=(-32,-23,-14,-5,5,14,23,32)
    rows=(-12,-6,0,6,12)
    def at(i,h,j):
        return s.b.get(s.x+i,h,s.z-84+j)
    # 模型中原为竖纹原木。按承托方向顺纹，避让柱头、匾托和灯链。
    for i in range(-32,33):
        for j in range(-12,13):
            if (i in axes or j in rows) and at(i,79,j)==FRAME:
                axis='x' if j in rows else 'z'
                s.put(i,79,-84+j,'dark_oak_log[axis='+axis+']')
    # 资料150页68有每井见方二尺四寸至二尺二寸一档。借其尺度分井，不据此定本殿纹样。
    # 倒阶的半格转角须在邻接修复后取形。阶、板围成一格半方口。
    def inset(side):
        return 'spruce_stairs[half=top,facing='+side+']' if side else 'oak_slab[type=top]'
    def well(i,j):
        u=abs(i)
        out,inward=('east','west') if i>0 else ('west','east')
        if u in (0,6,13):
            return 'stripped_dark_oak_log[axis=z]'
        if u<5:
            side=out if u==2 else inward if u==3 else ''
            if 0<=j<6:  # 明间前部，先避让彩心，余四格进深
                edge='south' if j==3 else 'north' if j==4 else ''
                return inset((edge or side) if (u,j) in ((2,3),(3,4)) else (side or edge))
        elif u<14:  # 次间两边收窄
            side=inward if u%2 else ''
        else:  # 梢、尽间
            n=(u-15)%9
            side=out if n in (1,3) else inward if n in (4,6) else ''
        k=j%6-3
        if not k:
            return 'stripped_dark_oak_log[axis=x]'
        edge='north' if k==-2 else 'south' if k==2 else ''
        return inset(side or edge)
    # 只填梁上空处，原有御座上方青绿彩心完整保留。
    for i in range(-31,32):
        for j in range(-15,12):
            if at(i,80,j) not in (None,'air'):
                continue
            # 北廊已封入。贴北上槛一格收口，另两格按本间木天花分井。
            # 样001-2、001-4均无仰样，二十六井是模型排布，不作原数。
            if j < -12:
                if i in axes:
                    state='dark_oak_log[axis=z]'
                elif j==-15:
                    state='stripped_warped_stem[axis=x]'
                else:
                    state=well(i,j)
            elif i in axes or j in rows:
                # 贴梁青绿取资料150页561工例。仅在纵梁上沿和明间收边露半格侧面，
                # 不加厚井间支条，也不将金线、银朱、龙凤等套入本殿。
                if i in axes and j not in rows:
                    state='stripped_warped_stem[axis=z]'
                elif j==6 and 0<abs(i)<5:
                    state='stripped_warped_stem[axis=x]'
                else:
                    state=WOOD
            else:
                state=well(i,j)
            s.put(i,80,-84+j,state)

    # 北檐隔断上口，横门顺进深，槛随面阔。把次间通格上薄边收到贴梁，
    # 靠北半格竖实，南半格留退口。书格、下部收扇、通格及北廊门洞不动。
    for i in range(-13,14):
        if at(i,79,-16)==FRAME:
            s.put(i,79,-100,'dark_oak_log[axis=x]')
        if 6<=abs(i)<=13:
            s.put(i,79,-99,'dark_oak_stairs[half=bottom,facing=north]')
    for i in (-14,14):
        s.f(i,79,-99,i,79,-97,'dark_oak_log[axis=z]')

    # 三面敞廊留明露椽望。贴既有瓦坡合并表现桁、枋和椽望，外檐不越柱心。
    def fill(i,j,h,mat):
        if at(i,h,j) in (None,'air'):
            s.put(i,h,-84+j,mat)
    # 先接柱头上沿与瓦底，北面不翻改封入室内的平顶。
    for q in (-1,1):
        for i in range(-36,37):
            fill(i,16*q,82,'stripped_dark_oak_log[axis=x]')
        for j in range(-15,16):
            fill(36*q,j,82,'stripped_dark_oak_log[axis=z]')
            fill(32*q,j,82,'dark_oak_log[axis=z]')
            if j<12:  # 封实两山墙顶与天花的接缝，避开南廊转角和既有横梁。
                fill(32*q,j,80,'dark_oak_log[axis=z]')
    for i in range(-31,32):
        fill(i,12,81,'dark_oak_log[axis=x]')
        fill(i,12,82,'dark_oak_log[axis=x]')
        fill(i,12,83,'stripped_dark_oak_log[axis=x]')
    for i in axes:
        for j in range(-15 if abs(i)==32 else 13,16):
            if at(i,81,j)==FRAME:
                s.put(i,81,-84+j,'dark_oak_log[axis=z]')
    # 椽望顺着瓦坡降一格，山面靠墙处以倒阶收边。
    def slope(i,j,span,face,rib):
        axis='x' if face in ('east','west') else 'z'
        board='stripped_spruce_log[axis='+axis+']' if rib else 'spruce_slab[type=top]'
        if span==1:
            if not rib and axis=='x':
                inward='west' if i>0 else 'east'
                board='spruce_stairs[half=top,facing='+inward+']'
            fill(i,j,83,board)
        elif span==2:
            fill(i,j,83,'spruce_planks')
            fill(i,j,82,'dark_oak_stairs[half=top,facing='+face+']' if rib else 'spruce_slab[type=top]')
        else:
            fill(i,j,82,board)
    for i in range(-31,32):
        for n in (1,2,3):
            slope(i,12+n,n,'south',i%2==0)
    for q in (-1,1):
        for j in range(-15,16):
            for n in (1,2,3):
                # 角部依两坡相交线转向，沿转角补齐木底。
                m=abs(j)-12
                if n==m:
                    fill(q*(32+n),j,83,'dark_oak_log[axis=z]')
                    if n>=2:
                        fill(q*(32+n),j,82,'dark_oak_log[axis=x]')
                elif n>m:
                    slope(q*(32+n),j,n,'east' if q>0 else 'west',j%2==0)
                else:
                    slope(q*(32+n),j,m,'north' if j<0 else 'south',n%2==0)


def zhengda_daguan(s):
    """西山墙《大观图》。卷569文件页29转述样003-13及移挂年代。
    通高一丈四尺合九格，上框避开穿梁。十八樘各取一格，竖纹浅木借代柏心。
    画心非摹本。借样1704九洲与福海水陆关系作示意，不定原画朝向、设色。
    """
    # 横梁从上框穿过，保留原位供 zhengda_ceiling 顺纹。
    rim='stripped_mangrove_log[axis=z]'
    s.flat(-31,-94,-31,-75,rim,71)
    for z in range(-94,-74):
        if s.b.get(s.x-31,79,s.z+z) in (None,'air'):
            s.put(-31,79,z,rim)
    for z in (-94,-75):
        s.f(-31,71,z,-31,78,z,'stripped_mangrove_log')
    # 朝西观画，从南向北读作画中由西至东。左取夹湖殿宇，右取水中台榭。
    plate=(
        'GMTWGMTGTMGTMWGMGT',
        'TWHSWSTWMGWWWWWWMG',
        'MCGWWWWTGWWWUHUWCT',
        'GWTUHHHUTMWWLRSWCG',
        'MGWLSRSLGCWWWPGWGT',
        'TMCWWWWWTGMCWWMSTG',
    )
    ink={'C':'cyan_terracotta','W':'prismarine_bricks','M':'green_terracotta','G':'smooth_sandstone',
         'T':'dark_prismarine','S':'white_terracotta','H':'deepslate_tiles',
         # 挂画背板取整块。原屋瓦和山石借同色块，图幅、编号及挂载面不变。
         'P':'smooth_sandstone','U':'deepslate_tiles',
         'L':'smooth_sandstone','R':'red_terracotta'}
    for j in range(18):
        z=-76-j
        s.put(-31,78,z,'stripped_birch_log' if j%2 else 'birch_stairs[facing=west,half=top]')
        for i,line in enumerate(plate):
            s.put(-31,77-i,z,ink[line[j]])


def zhengda_south_leaves(s,cols):
    """南金柱七间。样001-2与569页27每间取四扇。收扇位置从旧模型留三路。"""
    z=-72
    rail='stripped_mangrove_log[axis=x]'
    jamb='stripped_mangrove_log'
    for u in cols:
        s.f(u,71,z,u,79,z,RED)
    for a,b in zip(cols,cols[1:]):
        s.flat(a+1,z,b-1,z,FRAME,79)
        if a>=-14 and b<=14:
            # 明、次间。两两贴收于殿内一侧，框边承住靠柱的扇根。
            # 门面薄边只入洞口三分之十六格，不移旧门中线。
            s.flat(a+1,z,b-1,z,'dark_oak_slab[type=top]',78)
            for end,sign in ((a,1),(b,-1)):
                inner='west' if sign==1 else 'east'
                outer='east' if sign==1 else 'west'
                k=end+sign
                s.f(k,71,z,k,77,z,jamb)
                s.put(k,78,z,'dark_oak_stairs[half=top,facing='+inner+']')
                for y,wood in enumerate(('dark_oak','mangrove','mangrove','birch','birch','birch','mangrove'),71):
                    leaf=wood+'_trapdoor[half=bottom,open=true,facing='
                    s.put(k,y,z-1,leaf+inner+']')
                    s.flat(k+sign,z-1,k+sign,z,leaf+outer+']',y)
            continue
        # 两梢、两尽每间净八格。每扇两格，木裙板内退，向南留浅槽。
        # 室内借浅片表糊纸，隔心、上抹和透格按构件层次表达，不定花样。
        assert b-a==9
        for k in range(a+1,b,2):
            edge=k if a<0 else k+1
            panel=2*k+1-edge
            s.flat(k,z,k+1,z,rail,71)
            s.f(edge,72,z,edge,76,z,jamb)
            for y,half in ((72,'bottom'),(73,'top')):
                s.put(panel,y,z,'mangrove_stairs[half='+half+',facing=north]')
            s.f(panel,74,z,panel,76,z,GLASS)
            for u,face in ((k,'west'),(k+1,'east')):
                s.put(u,77,z,'mangrove_stairs[half=top,facing='+face+']')
            s.flat(k,z,k+1,z,'mangrove_fence',78)


def zhengda_north_leaves(s):
    """样001-2北檐三缝各四扇。明间收在两旁，另两间合扇。"""
    z=-100
    rail='dark_oak_log[axis=x]'
    # 两次间净八格，每扇两格，在上抹下留分扇的窄格。用原柱线，不移两端书格门。
    for a in (-14,5):
        for n in range(4):
            k=a+1+2*n
            s.flat(k,z,k+1,z,rail,71)
            s.f(k,74,z,k+1,75,z,GLASS)
            # 两格一扇，取一格作框、一格作退半格的实裙板。板心向殿中错半格，东西相对。
            # 进退只限门厚，保留两道横门收扇面与后廊原宽。
            panel=k+int(a<0)
            s.f(2*k+1-panel,72,z,2*k+1-panel,73,z,'mangrove_planks')
            s.put(panel,72,z,'mangrove_stairs[half=bottom,facing=south]')
            s.put(panel,73,z,'mangrove_stairs[half=top,facing=south]')
            for u,side in ((k,'west'),(k+1,'east')):
                s.put(u,76,z,'mangrove_stairs[half=top,facing='+side+']')
            s.f(k,77,z,k+1,78,z,'dark_oak_fence')
    # 样001-2的两次间各四扇。每扇在内侧贴薄格和裙板，错开收起的两樘横门。
    # 一叶占两格，隔心仍能近观山脚，不照搬早画的花纹。
    for q in (-1,1):
        for i in (6,8,10,12):
            u=i*q
            s.f(u,72,-99,u,73,-99,'dark_oak_trapdoor[facing=south,open=true]')
            s.f(u,74,-99,u,75,-99,'mangrove_trapdoor[facing=south,open=true]')
    # 明间四扇分两双，成对贴收，扇的折收姿态、木色与格心皆为推拟。
    s.flat(-4,z,4,z,rail,78)
    for q in (-1,1):
        for u,face in ((3,'east'),(4,'west')):
            if q>0:
                face='west' if face=='east' else 'east'
            part='_trapdoor[facing='+face+',open=true]'
            for y,mat in enumerate(('dark_oak','mangrove','mangrove','birch','birch','mangrove','oak'),71):
                # 原门框包住靠柱一叶的根部，门边不留能侧穿的缝。
                s.flat(u*q,z if u==3 else z+1,u*q,z+1,mat+part,y)


def zhengda_books(s,q):
    # 样001-4。书格前梃在后金柱线上，后身向廊内。四对各占本间约五成半至六成。
    # 图上“书格”仅作标注。留空格，不指定册名、屉数和外贴题签。板、屉、门参蓝格本329页。
    for l in (16,25):
        s.f(q*(l-1),71,-96,q*(l+6),78,-96,'air')
        for start,t in ((l,1),(l+5,-1)):
            a,b,c=q*start,q*(start+t),q*(start+2*t)
            # 端梃贴金柱轴，后身整块封板。下层沿边收，落地处内退半格。
            side='west' if q*t>0 else 'east'
            s.f(a,71,-96,a,72,-96,'dark_oak_trapdoor[facing='+side+',open=true]')
            # 侧板下实上有透口。只取定例所列的两山开洞，不摹具体洞式。
            s.put(a,73,-96,'oak_trapdoor[facing='+side+',open=true]')
            # 图9。肩下按双座约占柱距五成半收五格。柱脚一侧不加厚，留原横路。
            inward='east' if q*t>0 else 'west'
            s.put(a,74,-96,'dark_oak_stairs[facing='+inward+',half=top]')
            for u in (b,c):
                # 满背板接到腰枨。色带只示横向分件，不增柜后厚度。
                for h in range(71,75):
                    wood='spruce' if h==73 or (h==74 and u==b) else 'dark_oak'
                    s.put(u,h,-97,wood+'_trapdoor[facing=north,open=true]')
            s.put(b,71,-96,'dark_oak_stairs[facing=north,half=top]')
            s.put(c,71,-96,'stripped_dark_oak_log')
            s.put(b,72,-96,'dark_oak_trapdoor[facing=north,open=true]')
            s.put(c,72,-96,'spruce_trapdoor[facing=north,open=true]')
            # 下层双门上置一屉。空格留暗背，横板层数只是示意。
            s.put(c,73,-96,'stripped_spruce_log[axis=x]')
            s.put(c,73,-95,'spruce_button[face=wall,facing=south]')
            s.put(b,73,-96,'spruce_trapdoor[facing=north,half=bottom]')
            # 上格层板由外山抵至中缝，各自起立梃。留空，不放指定经册。
            s.put(b,74,-96,'spruce_slab')
            s.put(c,74,-96,'spruce_stairs[facing='+inward+']')
            s.flat(a,-96,c,-96,'dark_oak_slab',75)
    # 北檐两次间。白色薄片仍在门线，内贴木格，两道薄板收边。
    # 窗口糊纸有记，分格、木色及衬的具体范围推定。
    s.f(q*6,77,-100,q*13,78,-100,GLASS)
    s.f(q*6,77,-99,q*13,78,-99,'dark_oak_fence')
    s.f(q*5,77,-99,q*5,78,-99,WOOD)
    s.flat(q*6,-99,q*13,-99,'mangrove_trapdoor[facing=south,half=top]',76)
    s.flat(q*6,-99,q*13,-99,'dark_oak_trapdoor[facing=south,half=bottom]',79)
    # 图9。横门均在次、梢间交柱，北叶收在墙侧，南叶仍收在次间一侧。
    # 南叶让开书格端部的通路，北叶不遮次间最外一扇。开向与扇心细部为推定。
    s.f(q*14,76,-99,q*14,76,-97,'dark_oak_log[axis=z]')
    # 上亮下层三格相连，上层两梢短木承枋。退回门扇上抹的外端接扇根。
    s.flat(q*14,-99,q*14,-97,'dark_oak_fence',77)
    s.put(q*14,78,-98,'dark_oak_fence')
    for v in (-99,-97):
        s.put(q*14,78,v,'dark_oak_log[axis=z]')
    for v,face,tip in ((-99,'south',15),(-97,'north',13)):
        m='_trapdoor[facing='+face+',open=true]'
        for h,wood in enumerate(('dark_oak','mangrove','birch','birch','dark_oak'),71):
            s.flat(q*14,v,q*tip,v,wood+m,h)
        s.put(q*tip,76,v,'dark_oak'+m)


def zhengda_screen(s):
    """正殿内檐。坐处、案、屏、羽扇及木陛收口。
    资料6页135绣垫及三级。资料569页27、29分读乾隆座屏与咸丰两侧高屏。
    资料5页32图17仅取屏顶高下和中阶两旁收头。屏扇分段、色材和留用皆推拟。
    """
    across='dark_oak_log[axis=x]'
    # 后廊望见整幅屏背。上下横材嵌五段漆心，格心向殿内退半格。
    # 不将样001-4的八字墙和门口接到前金柱。座屏背线不加厚，北侧三列全空。
    s.flat(-5,-92,5,-92,across,72)
    for i in (-4,-2,0,2,4):
        s.put(i,73,-92,'mangrove_stairs[facing=south]')
        s.put(i,74,-92,'stripped_mangrove_log[axis=y]')
        s.put(i,75,-92,'mangrove_stairs[half=top,facing=south]')
    for q in (-1,1):
        for u in (1,3,5):
            s.f(u*q,73,-92,u*q,75,-92,'stripped_dark_oak_log')
        # 正中托住斗方和横额，次段矮半格，外端再落半格。
        side='west' if q>0 else 'east'
        s.put(q*2,76,-92,'dark_oak_stairs[facing='+side+']')
        s.flat(q*3,-92,q*4,-92,'dark_oak_slab',76)
        s.put(q*5,76,-92,'air')
        s.put(q*5,75,-92,'dark_oak_stairs[facing='+side+']')
        # 折翼仍在地平上，侧屏各以双脚和上下枨托住。红钮不动。
        i=q*6
        s.f(5*q,72,-91,5*q,75,-91,'dark_oak_trapdoor[facing=north,open=true]')
        s.f(i,72,-91,i,74,-91,'stripped_dark_oak_log')
        s.put(i,75,-91,'dark_oak_stairs[facing='+side+']')
        s.put(i,74,-90,'warped_planks')
        s.put(i,75,-90,'light_blue_glazed_terracotta')
        s.put(i,75,-89,'mangrove_button[face=wall,facing=south]')
        s.put(i,76,-90,'cyan_terracotta')
        s.put(i,77,-90,'dark_prismarine_slab')
        s.flat(i-1,-90,i+1,-90,across,73)
        for dx in (-1,1):
            x=i+dx
            s.put(x,72,-90,'dark_oak_fence')
            s.put(x,74,-90,'dark_prismarine_stairs[half=top,facing='+('west' if dx>0 else 'east')+']')
            s.put(x,75,-90,'stripped_warped_stem')
            s.put(x,76,-90,'dark_prismarine_stairs[facing='+('west' if dx>0 else 'east')+']')
        # 早图中阶两侧有成对的收头。沿两道侧栏各落一条木帮，留原阶面和看匾脚位。
        s.put(q*3,71,-84,'dark_oak_stairs[facing=north]')
        s.put(q*3,71,-83,'dark_oak_slab')
        s.put(q*3,72,-85,'stripped_mangrove_log')
        # 两面短木陛仍从东西各向中登。栏端收向踏口，原一级木阶和上口均保留。
        for z,face in ((-88,'north'),(-86,'south')):
            s.put(q*7,72,z,'mangrove_stairs[facing='+face+']')
        # 乾隆五十八年所记大圆扇，图17在屏旁，乌木以深色木柄代。晚期确位不详。
        u=10*q
        s.f(u,71,-88,u,74,-88,'dark_oak_fence')
        s.f(u,75,-88,u,76,-88,'stripped_birch_log')
        s.put(u,77,-88,'birch_slab')
        for d,face in ((-1,'east'),(1,'west')):
            s.put(u+d,75,-88,'birch_stairs[half=top,facing='+face+']')
            s.put(u+d,76,-88,'birch_stairs[facing='+face+']')
        # 缩回扶手侧面。保留椅背正中，给绣垫留出连续坐面。
        s.put(q,73,-89,'yellow_carpet')
        s.put(q*2,73,-89,'dark_oak_stairs[half=top,facing=north]')
        s.put(q*2,72,-89,FRAME)
        s.put(q*2,72,-87,'dark_oak_stairs[half=top,facing='+side+']')
    # 座垫、案面、脚踏各在一线。供案只留薄面和两端支脚，透出案后脚踏。
    s.put(0,73,-89,'yellow_carpet')
    s.flat(-1,-89,1,-89,'orange_wool',72)
    s.flat(-1,-87,1,-87,'dark_oak_slab[type=top]',72)
    s.flat(-1,-87,1,-87,'yellow_carpet',73)


def zhengda_dais(s):
    # 乾隆记载三面出陛，咸丰十年见登台三级。中路用薄木、半格、整格，
    # 两侧仍留短阶。五格中阶对正明间，顶级取原木台沿，保持读匾点脚高。
    s.flat(-2,-83,2,-83,'dark_oak_trapdoor[facing=north,half=bottom]',71)
    s.flat(-2,-84,2,-84,'dark_oak_slab',71)
    # 据红漆木栏记述补南缘与两翼，转角和分段推拟。北沿遇座屏止。
    for q in (-1,1):
        s.flat(q*3,-85,q*7,-85,'mangrove_fence',72)
        s.put(q*7,72,-86,'mangrove_fence')
        s.flat(q*7,-89,q*7,-88,'mangrove_fence',72)
        # 修正旧烛盘下半格空隙。窄足不与木栏横接，倒阶托盘仍在原高。
        s.put(q*6,72,-86,'polished_blackstone_wall')
        s.put(q*6,73,-86,'polished_blackstone_stairs[half=top,facing=north]')


def zhengda(s):
    s.land(-114,-106,106,14)
    s.land(-178,-81,-114,10)
    s.land(-171,-106,-114,-81)
    s.land(-90,-148,72,-107)
    s.flat(-17,-62,17,13,BRICK)
    s.flat(-4,-62,4,13,PALE)
    audience_wings(s)
    major(s,0,3,18,8,5,8,2,'gate','出入賢良',[-18,-11,-4,4,11,18])
    xianliang_finish(s)
    xianliang_bays(s)
    # 大殿及月台。柱网面阔约 73，进深 32，七间，晚图三面开廊。
    major(s,0,-84,36,16,7,11,2,title='正大光明',
          columns=[-32,-23,-14,-5,5,14,23,32],portico=4)
    sashes=(-32,-23,-14,-5,5,14,23,32)
    zhengda_south_leaves(s,sashes)
    eave(s,0,-68,sashes,80)
    zhengda_gong(s,sashes)
    # 样001-2、001-4：北檐封入室内。明间开扇，两次间合扇，
    # 梢间及尽间封墙。保留金柱后书格通道，后门直抵寿山。
    s.f(-13,71,-96,13,78,-96,'air')
    s.flat(-32,-100,32,-97,STONE,70)
    sash(s,0,-100,71,(-14,-5,5,14),9,3)
    zhengda_north_leaves(s)
    for q in (-1,1):
        # 两山实墙在金柱线上。把通用山墙退进四格，檐柱之间留出敞廊。
        s.f(q*36,71,-99,q*36,79,-69,'air')
        for v in (-96,-72):
            s.f(q*33,71,v,q*35,79,v,'air')
        s.f(q*32,71,-99,q*32,79,-73,PLASTER)
        s.flat(q*32,-99,q*32,-73,BRICK,71)
        for v in (-100,-96,-90,-84,-78,-72,-68):
            s.f(q*36,71,v,q*36,79,v,RED)
            s.put(q*36,71,v,PALE)
            s.flat(q*36,v-1,q*36,v+1,GREEN,79)
            s.flat(q*32,v,q*36,v,FRAME,80)
        for a,b in ((15,22),(24,31)):
            s.f(q*a,71,-100,q*b,72,-100,BRICK)
            s.f(q*a,73,-100,q*b,79,-100,PLASTER)
        s.f(q*14,71,-99,q*14,79,-97,WOOD)
        s.f(q*14,71,-99,q*14,75,-98,'air')
        s.flat(q*14,-99,q*14,-97,FRAME,76)
    court_paving(s)
    zhengda_tiao(s)
    zhengda_yuetai(s)
    s.flat(-32,-96,32,-72,STONE,70)
    # 资料5页28–29、32图17。座前中阶宽约相当于三块铺石，按既有五格中阶收为二、一、二。
    # 两侧以二格见方相间。石种、排缝和沿用至咸丰均推拟，不将席或宴毡铺进全殿。
    # 两山墙衬、前后金柱线、北廊及御座木地平下的原基面不换。
    for j in range(-95,-72):
        for i in range(-30,31):
            if (-92<=j<=-85 and abs(i)<=8) or (j in (-84,-83) and abs(i)<=2):
                continue
            if ((abs(i)+1)//2+(j+82)//2)%2==0:
                s.put(i,70,j,'polished_andesite')
    # 梁架、木天花与既有平面彩心。藻井构造未详。
    # 样001-4图9及资料5页26图13均只见前后金柱。两翼不在跨内另立偏柱，灯链上接进深梁。
    for i in (-32,-23,-14,-5,5,14,23,32):
        for z in (-96,-72):
            s.f(i,71,z,i,80,z,RED)
        s.flat(i,-96,i,-72,FRAME,79)
    for z in (-96,-90,-84,-78,-72):
        s.flat(-32,z,32,z,FRAME,79)
    for x in (-23,-14,14,23):
        for z in (-90,-78):
            s.f(x,77,z,x,78,z,'chain')
            s.put(x,76,z,'lantern[hanging=true]')
    for i,mat in enumerate((GREEN,'warped_planks','yellow_terracotta',GREEN)):
        a=6-i
        s.flat(-a,-89-a,a,-89+a,mat,80)
    # 西洋玻璃挂灯未见中轴定位，明间只留天花纹心，悬灯退至两侧。
    s.put(0,80,-89,'yellow_terracotta')
    throne(s,0,-90,71,7)
    zhengda_dais(s)
    plaque(s,0,78,-92,'正大光明')
    # 乾隆五十八年所记御座上匾下斗方。福字低于匾心一格，背板接入座屏。
    s.put(0,77,-92,'red_terracotta')
    s.b.plaque(s.x,77,s.z-91,'福')
    for q in (-1,1):
        zhengda_books(s,q)
        # 两对蓝瓷瓶仍在原位，不混同咸丰十年景泰蓝大瓶。
        for u in (16,27):
            s.put(u*q,71,-87,'dark_oak_planks')
            s.put(u*q,72,-87,'blue_glazed_terracotta')
            s.put(u*q,73,-87,'flower_pot')
        # 侧案离墙留出观画空间。一侧钟形座，一侧砚匣和卷帙。
        for u in (25,29):
            s.put(u*q,71,-78,'dark_oak_fence')
        s.flat(25*q,-78,29*q,-78,'dark_oak_slab[type=top]',72)
        if q<0:
            s.f(-28,73,-78,-26,73,-78,WOOD)
            s.put(-27,74,-78,'chiseled_quartz_block')
            s.put(-27,74,-77,'polished_blackstone_button[face=wall,facing=south]')
            s.put(-27,75,-78,'dark_oak_slab')
        else:
            s.put(26,73,-78,'blackstone_slab')
            s.put(28,73,-78,'birch_log[axis=x]')
            s.put(29,73,-78,'spruce_slab')
    # 东壁两段低柜与瓶、册。钟的具体位置、尺度和结构为意拟。
    for v in (-93,-84):
        s.flat(29,v,29,v+4,WOOD,71)
        s.flat(29,v,29,v+4,'dark_oak_slab[type=top]',72)
        for j in (1,3):
            s.put(28,71,v+j,'dark_oak_button[face=wall,facing=west]')
    s.put(29,73,-93,'white_glazed_terracotta')
    s.put(29,74,-93,'flower_pot')
    s.flat(29,-91,29,-90,'birch_slab',73)
    s.put(29,73,-89,'bookshelf')
    s.f(29,73,-84,29,74,-82,'stripped_spruce_log')
    s.put(29,73,-83,'yellow_terracotta')
    s.put(29,74,-83,'chiseled_quartz_block')
    s.put(28,74,-83,'polished_blackstone_button[face=wall,facing=west]')
    s.put(29,75,-83,'dark_oak_slab')
    s.put(29,73,-80,'light_blue_glazed_terracotta')
    s.put(29,74,-80,'flower_pot')
    zhengda_screen(s)
    zhengda_daguan(s)
    # 东壁据569页29、570页18为《无逸》书迹，未见摹本。去无据凸棂，只留通面浅木衬心。
    s.f(31,71,-94,31,72,-75,WOOD)
    s.flat(31,-94,31,-75,FRAME,79)
    s.f(31,73,-93,31,78,-76,'stripped_birch_log')
    for z in (-94,-75):
        s.f(31,72,z,31,79,z,FRAME)
    zhengda_ceiling(s)
    zhengda_beam_joints(s)
    zhengda_rear_ties(s)
    zhengda_return180(s)
    s.mark('正大光明',0,-35,70)
    s.mark('正大光明殿御座',0,-76,71)
    shoushan(s)


def couch(s,x,z,y=70):
    s.flat(x-2,z-1,x+2,z+1,WOOD,y)
    s.flat(x-2,z-1,x+2,z+1,'light_blue_carpet',y+1)
    s.flat(x-2,z-1,x-2,z+1,'birch_slab',y+1)


def desk(s,x,z,y=70):
    for i in (-2,2):
        s.put(x+i,y,z,'dark_oak_fence')
    s.flat(x-2,z,x+2,z,'dark_oak_slab',y+1)
    s.put(x,y,z-1,'dark_oak_stairs[facing=north]')
    s.put(x+1,y,z+1,'lectern[facing=south]')


def screen(s,x,z,r,h,y=70,gaps=()):
    for i in range(-r,r+1):
        if any(abs(i-u)<=1 for u in gaps):
            s.put(x+i,y+h,z,FRAME)
            continue
        s.f(x+i,y,z,x+i,y+h,z,RED if abs(i)%3==0 else WOOD)
        if i%3:
            s.f(x+i,y+1,z,x+i,y+h-1,z,'brown_stained_glass_pane')


def pierced(s,x,z,X,Z):
    """青砖包边、白灰墙心的漏窗。只在无门、无柱的连续墙上开窗。"""
    vertical=x==X
    n=abs(Z-z) if vertical else abs(X-x)
    for i in range(n+1):
        u=x if vertical else min(x,X)+i
        v=min(z,Z)+i if vertical else z
        s.f(u,70,v,u,73,v,'polished_andesite')
        if 0<i<n:
            s.f(u,71,v,u,72,v,'iron_bars' if i%2 else 'air')
            if i%2==0:
                s.put(u,71+(i//2)%2,v,'polished_andesite_slab'+('[type=top]' if (i//2)%2 else ''))


def stone_group(s,x,z,h,seed):
    """洞石主峰及欹侧陪石，腰间留洞，碎壑中植小灌木。"""
    rng=Random(seed)
    q=rng.choice((-1,1))
    for i in range(-5,6):
        for j in range(-4,5):
            r=(i/5)**2+(j/4)**2
            if r>rng.uniform(.7,1.3): continue
            a,c=x+i,z+j
            m=rng.choice(('stone','andesite','tuff','mossy_cobblestone'))
            if r<.47:
                s.f(a,69,c,a,69+rng.randrange(2),c,m)
            elif rng.random()<.55:
                s.put(a,69,c,rng.choice(('andesite_slab','mossy_cobblestone_slab','cobblestone_slab')))
            else:
                s.put(a,68,c,'grass_block')
                s.put(a,69,c,rng.choice(('azalea','flowering_azalea','fern')))
    for y in range(h):
        k=y+69
        for dx in (-2,2):
            u=x+q*dx
            if dx<0 and y>h-3: continue
            s.flat(u,z-1,u,z+1,rng.choice(('andesite','stone','tuff')),k)
            s.put(u+q,k,z,'stone')
        if y<=1 or h-4<=y<h-2:
            s.flat(x-2,z,x+2,z,'andesite',k)
        if y in (2,h-3):
            s.put(x-1,k,z,'stone')
            s.put(x+1,k,z,'stone')
    s.put(x+q*2,69+h,z,'andesite_slab')
    s.put(x-2*q,67+h,z,'mossy_cobblestone_slab')


def path_stones(s,x,z,Z):
    """正中浅色方砖与两缘石子路，保留主路的平整行走面。"""
    flagging(s,x-2,z,x+2,Z,68,STONE,'polished_andesite',3)
    for q in (-3,3):
        for j in range(z,Z+1):
            s.put(x+q,68,j,'granite' if j%3 else 'polished_granite')


def qin_lights(s,x,z,transom):
    """后檐，三扇支摘窗。两边窗上部外支，格心与上下横枋分层。"""
    # 红柱红装，三樘上下分层。正殿上有横披，东书房后窗不加。
    s.flat(x-3,z,x+3,z,'mangrove_planks',70)
    s.flat(x-3,z,x+3,z,'stripped_mangrove_log[axis=x]',71)
    s.flat(x-3,z,x+3,z,'stripped_mangrove_log[axis=x]',74)
    for d in range(-3,4):
        s.f(x+d,72,z,x+d,73,z,GLASS if d%2==0 else RED)
        s.put(x+d,75,z,GLASS if transom and abs(d)<3 and d else RED)
    for d in (-2,2):
        s.put(x+d,73,z,'air')
        s.put(x+d,73,z-1,'mangrove_slab[type=top]')
        s.put(x+d,74,z-1,'mangrove_slab')
        s.put(x+d,72,z-1,'mangrove_fence')
        s.put(x+d,71,z-1,'mangrove_slab[type=top]')


def qin_shell(s,x,z):
    """样002-2、002-5。隔扇为进深零线，前卷十四格外接三格廊，后卷十格。"""
    cols=(-12,-4,4,12)
    s.flat(x-13,z-11,x+13,z+15,PALE,69)
    s.flat(x+12,z-11,x+21,z+11,PALE,69)
    s.flat(x-21,z-3,x-12,z+11,PALE,69)
    s.flat(x-13,z+15,x+13,z+18,STONE,69)
    s.flat(x-11,z-10,x+11,z-1,BRICK,69)
    flagging(s,x-11,z+1,x+11,z+14,69,'polished_granite','granite',3)
    for q in (-1,1):
        u=x+q*12
        s.f(u,70,z-10,u,76,z+14,PLASTER)
        s.flat(u,z-10,u,z+17,FRAME,77)
    for i in cols:
        for j in (-10,0,14,17):
            s.f(x+i,70,z+j,x+i,76,z+j,RED)
            s.put(x+i,70,z+j,PALE)
        s.flat(x+i,z-10,x+i,z+17,FRAME,77)
    for j in (-10,0,14,17):
        s.flat(x-12,z+j,x+12,z+j,GREEN,76)
        s.flat(x-12,z+j,x+12,z+j,FRAME,77)
    eave(s,x,z+17,cols,76)
    sash(s,x,z+14,70,cols,6,9)
    sash(s,x,z-10,70,cols,6,0)
    for i in (-8,0,8):
        # 前金柱隔扇，四叶收在两侧。横披只在外面。
        for d in (-3,-2,2,3):
            u=x+i+d
            s.f(u,70,z+14,u,71,z+14,'mangrove_planks')
            s.f(u,72,z+14,u,74,z+14,GLASS if abs(d)==2 else 'mangrove_fence')
            s.put(u,75,z+14,FRAME)
        s.flat(x+i-3,z+15,x+i+3,z+15,GLASS,75)
        for d in (-3,0,3):
            s.put(x+i+d,75,z+15,WOOD)
        stair(s,x+i,z+19,1 if i else 3,1,1)
    # 样 002-2 正殿北窗上设横披，东书房无横披。
    for u in (x-8,x,x+8):
        qin_lights(s,u,z-10,True)
    # 北檐为窗，云步在西书房后廊外，接后卷西门。
    s.flat(x-20,z-5,x-13,z-2,STONE,69)
    # 东门从踏勘记录取假门，旧样两侧同位，未把朱签改拨浪门当作已完工。
    s.f(x+12,70,z-4,x+12,75,z-1,WOOD)
    for j in (-3,-2):
        s.f(x+12,70,z+j,x+12,74,z+j,'mangrove_planks')
        s.put(x+11,72,z+j,'dark_oak_button[face=wall,facing=west]')
    # 两书房各一丈二尺。西书房后廊开敞。东书房山墙上为装饰性假窗。
    for q in (-1,1):
        u=x+q*20
        start=z-10 if q>0 else z
        s.f(u,70,start,u,75,z+10,PLASTER)
        for j in (start,z+10):
            s.f(x+q*12,70,j,u,75,j,RED)
            s.f(x+q*13,72,j,x+q*19,74,j,GLASS)
            for a in (14,16,18):
                s.f(x+q*a,72,j,x+q*a,74,j,'mangrove_fence')
        s.flat(x+q*12,start,u,z+10,FRAME,76)
    qin_lights(s,x+16,z-10,False)
    for d in (13,15,17,19):
        s.f(x+d,72,z+10,x+d,74,z+10,GLASS)
    for d in (14,16,18):
        s.f(x+d,72,z+10,x+d,74,z+10,'mangrove_fence')
    s.flat(x+13,z+10,x+19,z+10,GLASS,75)
    for d in (13,16,19):
        s.put(x+d,75,z+10,FRAME)
    # 样002-2、002-3、002-5。西书房面阔十二尺，室深十五尺，敞廊四尺。
    # 南窗与东书房齐，后廊檐柱向南收一格。原门口的石面不随柱移动。
    s.flat(x-20,z-4,x-20,z-1,STONE,69)
    s.flat(x-12,z-2,x-12,z-1,'air',74)
    for u in (-20,-12):
        s.f(x+u,70,z-3,x+u,74,z-3,RED)
        s.f(x+u,70,z+7,x+u,75,z+7,RED)

    # 后廊西端单扇，东端双扇通正殿。入书房另有朝南开启的单扇，门内设影壁。
    # 门扇按格直收。东端两扇留在门框内，避免紧贴次间隔扇按钮的承托。
    def leaf(u,v,facing):
        for y in range(70,74):
            mat='birch_trapdoor' if y==72 else 'mangrove_trapdoor'
            s.put(x+u,y,z+v,mat+'[half=bottom,open=true,facing='+facing+']')
    for u in (-20,-19):
        leaf(u,-1,'north')
    for v in (1,2):
        leaf(-13,v,'west')
    leaf(-12,-2,'south')
    leaf(-12,-1,'north')
    s.f(x-15,70,z,x-14,73,z,'air')
    for u in (-16,-13):
        s.f(x+u,70,z,x+u,74,z,RED)
    s.f(x-15,70,z+3,x-13,74,z+3,WOOD)
    s.f(x-15,71,z+3,x-14,73,z+3,'stripped_spruce_log')
    s.flat(x-15,z,x-14,z,'stripped_mangrove_log[axis=x]',74)
    # 前檐一槽支摘窗，后金柱为带门支摘窗。红色槛框分开窗心上下扇。
    for v,end in ((10,-13),(0,-17)):
        for h in (72,74):
            s.flat(x-19,z+v,x+end,z+v,GLASS,h)
        s.flat(x-19,z+v,x+end,z+v,'mangrove_planks',71)
        s.flat(x-19,z+v,x+end,z+v,'mangrove_trapdoor[half=bottom,facing=south]',73)
    s.f(x-16,71,z+10,x-16,74,z+10,RED)
    # 后廊五堂二进，青绿枝条略低于井心。定例页368、559、561只作构件参照。
    s.flat(x-20,z-3,x-12,z-3,'stripped_mangrove_log[axis=x]',75)
    for j in (-2,-1):
        for i in range(5):
            s.put(x-20+2*i,76,z+j,'blue_terracotta' if (i+j)%2 else 'prismarine_bricks')
        for i in (-19,-17,-15,-13):
            s.put(x+i,76,z+j,GREEN)
            s.put(x+i,75,z+j,'warped_trapdoor[half=top,facing=south]')
        for i,facing in ((-20,'east'),(-12,'west')):
            s.put(x+i,75,z+j,'mangrove_trapdoor[open=true,facing='+facing+']')
    for i in (-18,-16,-14):
        s.put(x+i,75,z-2,'warped_trapdoor[open=true,facing=north]')
    s.f(x+20,71,z+3,x+20,74,z+7,WOOD)
    s.f(x+20,72,z+4,x+20,73,z+6,'light_gray_terracotta')
    # 图18东书房插屏门。上部压枋，南北框不挤门洞。
    s.f(x+20,70,z-4,x+20,73,z-3,'air')
    for j in (-5,-2):
        s.f(x+20,70,z+j,x+20,74,z+j,WOOD)
        s.put(x+20,72,z+j,'stripped_spruce_log')
    s.flat(x+20,z-5,x+20,z-2,FRAME,74)
    s.flat(x+20,z-4,x+26,z-3,STONE,69)
    s.flat(x+13,z-9,x+19,z+9,'spruce_planks',77)
    s.flat(x-19,z+1,x-13,z+9,'spruce_planks',76)
    # 前卷主殿歇山，东书房前卷、西书房悬山。后卷东伸至书房，
    # 共用一条卷棚，西端落歇山，东端挑出。相接处不叠留旧屋面。
    # 西书房南北檐柱差十三格。仅北坡收一格，卷棚顶取相邻两列，南坡原位。
    roof(s,x-16,z+4,4,7,77,1,False,formal=True,gable=WOOD,clip=(z-4,z+3))
    roof(s,x-16,z+3,4,7,77,1,False,formal=True,gable=WOOD,clip=(z+4,z+11))
    roof(s,x+16,z+5,4,5,78,1,False,formal=True,gable=WOOD,clip=(z+1,z+11))
    roof(s,x+4,z-5,16,5,78,2,'west',formal=True,gable=WOOD,clip=(z-12,z))
    roof(s,x,z+8,12,9,79,2,formal=True,gable=WOOD,clip=(z+1,z+19))
    plaque(s,x,75,z+19,'勤政殿')


def qin_room(s,x,z):
    """样002-3、002-5。前卷按召见用五格宽地平，后卷用临窗坐床。"""
    # 样002-3、002-5。前后卷间碧纱橱十八扇，明间六扇合拢，次间中两扇北收。
    # 页44图19只借深色边框、浅色扇心和腰部小格。板与绦环参定例页587。
    cross='dark_oak_log[axis=x]'
    paper='birch_trapdoor[facing=north,open=true,half=bottom]'

    def stile(u,side):
        face='east' if side<0 else 'west'
        s.f(x+u,72,z,x+u,73,z,'dark_oak_trapdoor[facing='+face+',open=true,half=bottom]')

    def panel(u,v=0):
        s.put(x+u,70,z+v,WOOD)
        s.put(x+u,71,z+v,'stripped_dark_oak_log[axis='+('x' if v else 'z')+']')
        s.put(x+u,74,z+v,'stripped_dark_oak_log[axis='+('z' if v else 'x')+']')
        s.put(x+u,75,z+v,'dark_oak_log[axis=z]' if v else cross)

    # 中缝收实。六片扇心靠后额下沿，竖框仍在原隔断线，避开两面题额。
    s.f(x,70,z,x,75,z,FRAME)
    for q in (-1,1):
        for i in (1,2,3):
            u=q*i
            panel(u)
            s.f(x+u,72,z-1,x+u,73,z-1,paper)
            if i<3:
                stile(u,q)
            else:
                s.f(x+u,72,z,x+u,73,z,'air')

    # 次间两侧各留两扇，最内一扇折到后卷，按方格直折。通道仍宽三格。
    for mid in (-8,8):
        s.f(x+mid-1,70,z,x+mid+1,73,z,'air')
        s.flat(x+mid-1,z,x+mid+1,z,cross,74)
        s.flat(x+mid-1,z,x+mid+1,z,'spruce_planks',75)
        for q in (-1,1):
            a,b=mid+3*q,mid+2*q
            panel(a)
            s.f(x+a,72,z,x+a,73,z,'birch_planks')
            s.put(x+a,71,z+1,'spruce_button[face=wall,facing=south]')
            panel(b)
            stile(b,q)
            panel(b,-1)
            s.f(x+b,72,z-1,x+b,73,z-1,'birch_planks')
    # 楠木抱柱以暖木色内包，柱脚以下仍用石。前卷花斑石，后卷尺七方砖。
    for dx in (-4,4):
        for j in (0,14):
            s.f(x+dx,71,z+j,x+dx,75,z+j,'stripped_spruce_log')
        s.f(x+dx,70,z-9,x+dx,76,z-9,RED)
    s.flat(x-11,z-9,x+11,z-1,'polished_andesite',69)
    for i in range(-10,11,3):
        for j in range(-9,-1,3):
            s.put(x+i,69,z+j+(i%2),'smooth_stone')
    s.flat(x-2,z+1,x+2,z+4,WOOD,70)
    # 地平两面安足踏，供案前留空。
    for q in (-1,1):
        side='east' if q<0 else 'west'
        s.flat(x+3*q,z+3,x+3*q,z+4,'dark_oak_stairs[facing='+side+']',70)
    s.flat(x-2,z+1,x+2,z+4,'red_carpet',71)
    # 图19为研究复原，从中取低座、案衣、成对边几的层次。颜色及器形均推拟。
    # 让座后隔扇透出，明间北侧不加通高座屏。宝座地平及其足踏依图20。
    s.f(x-1,71,z+1,x+1,72,z+1,WOOD)
    s.put(x,72,z+1,'stripped_dark_oak_log')
    s.flat(x-1,z+2,x+1,z+2,'yellow_wool',71)
    for q in (-1,1):
        s.put(x+q,72,z+2,'dark_oak_slab')
        s.put(x+q*2,71,z+1,'dark_oak_planks')
        s.put(x+q*2,72,z+1,'flower_pot')
        s.put(x+q*2,71,z+2,'dark_oak_stairs[facing=north]')
    for i in (-1,0,1):
        s.put(x+i,71,z+3,'yellow_terracotta' if i else 'yellow_wool')
        s.put(x+i,72,z+3,'dark_oak_slab')
    # 井口格天花，前卷青绿枋，后卷木色。屋顶交接处避开题额。
    s.flat(x-11,z+1,x+11,z+13,'spruce_planks',77)
    for i in range(-10,11,2):
        s.flat(x+i,z+1,x+i,z+13,FRAME,77)
    for j in (2,4,6,8,10,12):
        s.flat(x-11,z+j,x+11,z+j,FRAME,77)
    s.flat(x-11,z-9,x+11,z-1,'spruce_planks',77)
    plaque(s,x,75,z+1,'勤政親賢')
    plaque(s,x,75,z-1,'為君難',reverse=True)
    # 沿用咸丰三月改修签增设的八尺乘五尺床，向北靠到窗下。
    s.flat(x-2,z-9,x+2,z-7,WOOD,70)
    s.flat(x-1,z-9,x+1,z-7,'light_blue_carpet',71)
    for i in (-2,2):
        s.flat(x+i,z-9,x+i,z-7,'dark_oak_slab',71)
        s.put(x+i,71,z-9,WOOD)
    # 第54页第4项为添安抱柱二根。保留东次间通行的空地。
    for i in (-4,4):
        s.f(x+i,70,z-9,x+i,75,z-9,'stripped_spruce_log')
    # 明间西缝八扇碧纱橱，图21画两叶向里收。后窗床与案中间留一步。
    for j in (-8,-7,-3,-2,-1):
        s.f(x-4,70,z+j,x-4,71,z+j,'mangrove_planks')
        s.f(x-4,72,z+j,x-4,74,z+j,'brown_stained_glass_pane' if j%2 else WOOD)
    # 样002-5西缝两端内折扇在 qin_screens 做薄扇。
    s.flat(x-4,z-8,x-4,z-1,FRAME,75)
    s.flat(x-4,z-6,x-4,z-4,WOOD,74)
    # 低案为推拟，移去堵在西缝两扇之间的案西头，留通窗床的两步。
    for i in (-1,1):
        s.put(x+i,70,z-5,'dark_oak_fence')
    s.flat(x-1,z-5,x+1,z-5,'dark_oak_slab[type=top]',71)
    s.put(x-1,72,z-5,'birch_slab')
    s.put(x,72,z-5,'white_carpet')
    s.put(x+1,72,z-5,'mangrove_button[face=floor,facing=south]')


def scholar_stones(s,x,z,h,hand):
    """偏峰、透孔、次峰。三条连续石脊从墙根向庭内伸出。"""
    rng=Random(x*83+z)
    def rock(i,y,j):
        u=x+hand*i
        v=z+j
        mat=rng.choice(('stone','stone','andesite','tuff','andesite'))
        if y==0 and (i+j)%3==0:mat='mossy_cobblestone'
        s.put(u,69+y,v,mat)
    # 露出一片伸向前方的低石脚，背后凹沟里露出白墙。
    for i in range(-3,4):
        for j in range(-2,3):
            if i*i+2*j*j<=10:
                rock(i,0,j)
                if i*i+2*j*j<=4:rock(i,1,j)
            elif i*i+2*j*j<=13:
                s.put(x+hand*i,69,z+j,'andesite_slab')
    # 主峰上收。下部透洞在中腰偏一侧，上部石唇探出。
    for k in range(1,h):
        foot=-2 if k<h-2 else -1
        for i in range(foot,foot+2):
            for j in (-1,0):
                rock(i,k,j)
        if k not in (2,3,h-1):
            rock(foot,k,1)
        if k in (1,h-3,h-2):rock(foot-1,k,-1)
    for k in range(1,h-2):
        for i in (1,2):
            for j in range(-1 if k==1 else 0,2):
                rock(i,k,j)
        if k==2:rock(2,k,2)
    # 横石接住次峰，次峰比主峰低。洞上保留通长承托。
    for j in (0,1):
        for i in range(-1,3):
            rock(i,h-3,j)
    rock(1,h-2,0)
    if h in (6,8):
        # 较矮的石组以层叠横石压住一侧，透孔偏到侧面。
        rock(0,2,0)
        for i in (-3,-2,-1):rock(i,h-2,-1)
        rock(-2,h-1,-1)
        s.put(x-2*hand,69+h,z-1,'stone_slab')
        if h==6:
            rock(0,3,0)
            rock(1,4,1)
    else:
        # 高峰下收束孔口，近前侧再出一片低石。
        rock(0,2,-1)
        for k in range(1,h-4):rock(-2,k,2)
        s.put(x-2*hand,69+h-4,z+2,'andesite_slab')
        if h>=9:
            rock(-1,h,-1)
            rock(-2,h,-1)
            s.put(x-hand,70+h,z-1,'andesite_slab')
    s.put(x-hand,69+h,z,'andesite_slab')
    s.put(x+hand,68+h,z,'stone_slab')
    s.put(x+2*hand,67+h,z+1,'andesite_slab')


def qin_court(s,x,z):
    """样002-2、002-5及样002-12。前院海墁，后院石子地，湖石偏北。"""
    # 修去通用花色轴路。浅色矩形靠三路踏步，中心夹道收边，与侧廊衔接。
    s.flat(x-19,z+20,x+19,z+41,BRICK)
    for i in (-19,19):
        s.flat(x+i,z+20,x+i,z+41,'polished_andesite')
    for v in (20,41):
        s.flat(x-19,z+v,x+19,z+v,'polished_andesite')
    for q in (-1,1):
        s.flat(x+q*3,z+21,x+q*3,z+40,'andesite')
        # 书房前小院深三尺八寸。两格深低花墙，漏格只在两翼。
        s.flat(x+q*13,z+11,x+q*19,z+13,STONE,69)
        for k in (13,19):
            u=x+q*k
            s.f(u,70,z+11,u,71,z+12,'mossy_stone_bricks')
            s.f(u,72,z+11,u,73,z+12,PLASTER)
            s.flat(u,z+11,u,z+12,'deepslate_tile_slab',74)
            s.f(u,70,z+13,u,74,z+13,FRAME)
        s.flat(x+q*13,z+13,x+q*19,z+13,FRAME,75)
        # 眉子格在两端木框之间相连，人物通高仍保留四格。
        s.flat(x+q*14,z+13,x+q*18,z+13,'dark_oak_fence[east=true,west=true]',74)
    # 后院地面。后檐挑口、云步台阶、套殿和北墙前不另立花池。
    pebble(s,111,-102,156,-74)
    for j in (-102,-74):
        s.flat(111,j,156,j,'polished_andesite')
    for u in (111,156):
        s.flat(u,-102,u,-74,'polished_andesite')
    # 样002-12两角压墙，中部三处突出。样002-5分绘更多小石。
    # 沿北墙布低石脚，西口、东口前仍能横向往来。
    for u in range(112,156):
        for k in range(1+(u*u+7*u+5)%11%3):
            mat=('tuff','andesite','stone_slab','mossy_cobblestone')[(u*9+u//3+k)%4]
            s.put(u,69,-102+k,mat)
            if k==0 and mat!='stone_slab' and u%5<=2:s.put(u,70,-102,'andesite_slab')
    for u,v,h,q in ((115,-98,6,1),(122,-99,7,-1),(132,-96,9,1),(143,-99,6,1),(152,-98,8,-1)):
        scholar_stones(s,u,v,h,q)
    for u,v in ((112,-94),(115,-94),(121,-95),(126,-98),(134,-92),
                (141,-95),(146,-96),(151,-94),(154,-94)):
        s.put(u,68,v,'grass_block')
        s.put(u,69,v,'fern' if u%3 else 'azalea')
    # 虎皮石下碱二尺九寸，白心八尺八寸，上花瓦七寸。总高近八格。
    for u in range(109,160):
        for y in (69,70):
            s.put(u,y,-103,('tuff','cobblestone','andesite','stone','mossy_cobblestone')[(u+3*y+u//4)%5])
        s.f(u,71,-103,u,75,-103,PLASTER)
        s.put(u,76,-103,'deepslate_tile_slab[type=top]' if u%2 else 'chiseled_stone_bricks')


def qin_ceiling(s,x,z):
    """样002-2。板底实高从地板量，保留周边梁和匾框。"""
    for i in range(-11,12):
        for j in range(1,14):
            if (i,j)==(-11,11):continue
            at=lambda y:s.b.get(s.x+x+i,y,s.z+z+j)
            if at(77)=='spruce_planks' and at(76) in (None,'air'):
                s.put(x+i,77,z+j,'spruce_slab[type=top]')
    for i in range(14,19):
        for j in range(-8,9):
            if j in (0,1,7):continue
            at=lambda y:s.b.get(s.x+x+i,y,s.z+z+j)
            if at(76)==FRAME and at(77)=='spruce_planks' and at(75) in (None,'air'):
                s.put(x+i,76,z+j,'air')
                s.put(x+i,77,z+j,'spruce_slab[type=top]')


def qin_west_fittings(s,x,z):
    """样002-2、002-3、002-5。西书房床贴南窗，门内影壁贴东山。"""
    # 后金柱至前檐十五尺。图上南端床深约占四成，独立于东书房后窗下三尺的床。
    s.flat(x-19,z+7,x-13,z+7,WOOD,70)
    s.flat(x-18,z+7,x-14,z+7,'light_blue_carpet',71)
    for a in (-19,-13):
        s.put(x+a,71,z+7,'dark_oak_slab')
        s.put(x+a,70,z+6,'stripped_dark_oak_log')
    s.flat(x-18,z+6,x-14,z+6,'dark_oak_stairs[half=top,facing=south]',70)
    # 门内一字短屏，贴东山向西伸。按图收薄，迎门面距后金柱轴两格半。
    for a in (-15,-14,-13):
        for y in range(70,75):
            mat='dark_oak' if y in (70,74) else ('birch' if a==-14 else 'spruce')
            s.put(x+a,y,z+3,mat+'_trapdoor[open=true,facing=south]')
    # 南面一槽支摘窗。留正中竖框与下扇，向小院支起上扇。开度、支杆与床饰均推拟。
    for a in (-18,-17,-15,-14):
        s.put(x+a,74,z+10,'mangrove_trapdoor[half=bottom,facing=south]')
        s.put(x+a,74,z+11,'mangrove_trapdoor[half=bottom,facing=south]')
    for a in (-18,-14):
        s.put(x+a,73,z+11,'mangrove_stairs[facing=north,half=top]')
    # 西折廊两向柱线在角上围出方间。只在叠落廊已经落位后接回西北角。
    at=lambda a,h,b:s.b.get(s.x+x+a,h,s.z+z+b)
    if (at(-25,75,15)=='dark_oak_log[axis=z]' and at(-23,75,15)==GREEN
            and at(-25,77,17)==SLATE and at(-23,77,15)==SLATE):
        # 廊台下出一尺六寸。柱线北沿接回小院眉子格下，东端原殿台明不动。
        for a in range(-19,-13):
            if not at(a,69,14) and at(a,69,13)==STONE and at(a,69,15)=='polished_andesite':
                s.put(x+a,69,z+14,'polished_andesite')
        for a in (-25,-24):
            for b in (15,16):
                s.put(x+a,69,z+b,BRICK if (a,b)==(-24,16) else 'polished_andesite')
        s.put(x-25,70,z+15,'polished_andesite')
        s.f(x-25,71,z+15,x-25,73,z+15,'stripped_warped_stem')
        s.put(x-25,74,z+15,'warped_planks')
        s.flat(x-25,z+15,x-24,z+15,GREEN,75)
        for a in (-26,-25,-24):
            for b in (14,15,16):
                k=max(-23-a,17-b)
                h=78 if k==1 else 77
                s.put(x+a,h-1,z+b,SLATE)
                s.put(x+a,h,z+b,SLATE if k==2 else SLAB)
        # 近高檐一步，压住两端短枋上方的空缝，枋底留白，不另加横眉或坐凳。
        for b in (15,19):
            for a in range(-16,-12):
                if at(a,75,b)==GREEN and not at(a,76,b) and at(a,77,b)==SLATE:
                    s.put(x+a,76,z+b,'stripped_warped_stem[axis=x]')
                    if a in (-15,-14):
                        s.put(x+a,75,z+b,'smooth_sandstone_slab[type=top]')


def qin_east_rolls(s,x,z):
    """样002-2东书房东山。前卷较高，后卷与殿共脊。瓦面高差和檩位按小样折格。"""
    def at(i,h,j):
        return s.b.get(s.x+x+i,h,s.z+z+j) or 'air'
    def put(i,h,j,m):
        s.put(x+i,h,z+j,m)
    beam='dark_oak_log[axis=x]'
    tie='dark_oak_log[axis=z]'
    # 保留正殿的后卷与东侧原北坡。槽底收在飞罩以北一格，和梁架接点错开。
    # 从槽南起到前檐柱内一格，从 Y78 起按半格记屋面上缘。正殿东山外两列与接屋侧坡相压。
    for j,level in enumerate((5,7,8,9,10,9,8,7,5,4)):
        h=78+(level-1)//2
        for i in range(13,22):
            for k in range(78,h-1):
                if at(i,k,j) in (SLATE,SLAB):
                    put(i,k,j,'air')
            put(i,h,j,SLAB if level%2 else SLATE)
            put(i,h-1,j,SLATE)
            if i==20:
                for k in range(78,h-1):
                    put(i,k,j,WOOD)
                put(i,h-1,j,tie)
    # 两卷各六道，共用沟下一道。挑山檩头落在山面瓦下，不伸进套殿西侧夹院。
    for j,h in ((-10,78),(-8,79),(-6,80),(-5,80),(-3,79),(-1,78),
                (1,80),(3,81),(5,81),(7,80),(10,77)):
        s.flat(x+13,z+j,x+20,z+j,beam,h)
    for i in (13,19):
        for j in range(-9,8):
            if at(i,78,j)=='air':
                put(i,78,j,tie)
        # 前架两支承之间接短梁。后架贴前架北端，檩下用短木托起。
        for j in (-6,-5,-3,1,7):
            if at(i,79,j)=='air':
                put(i,79,j,FRAME)
        for j in range(2,7):
            if at(i,80,j)=='air':
                put(i,80,j,tie)
    # 北檐窗上无横披，梁上封口。东山点砌窗不穿墙，山尖以下板缝接到额枋。
    for i in range(13,20):
        if at(i,77,-10)=='air':
            put(i,77,-10,beam)
    for j in range(-9,10):
        if at(20,77,j)=='air':
            put(20,77,j,WOOD if j<-4 else tie)
    # 飞罩及门窗罩两端的承木。保留匾心、三横披、前后槛窗和门上净高。
    for i in (13,19):
        for j in range(-8,9):
            if at(i,76,j)==FRAME and j not in (0,1,7):
                put(i,76,j,tie)
        for j,face in ((-1,'south'),(1,'north'),(6,'south'),(8,'north')):
            if at(i,75,j)=='air' and at(i,76,j) in (tie,FRAME):
                put(i,75,j,'dark_oak_stairs[facing='+face+',half=top]')
    for j in (1,7):
        for i in range(13,20):
            if at(i,76,j)==FRAME:
                put(i,76,j,beam)


def qin_screens(s,x,z):
    """样002-2实测、002-3贴样、002-5呈样。x,z 在勤政殿两卷交界。"""
    def folded(a,b,side,skins):
        for h,wood in enumerate(skins,70):
            s.put(x+a,h,z+b,wood+'_trapdoor[open=true,facing='+side+']')

    # 前金柱每间四扇，外横披。外两扇仍在原线上，中间两扇向廊侧折。
    # 只作开启瞬间，朝向推拟。框的净口不设高门槛。
    for mid in (-8,0,8):
        for side,face in ((-1,'east'),(1,'west')):
            a=mid+side
            for b in (14,15):
                folded(a,b,face,('mangrove','mangrove','birch' if b==14 else 'mangrove','birch','mangrove'))
            s.put(x+mid+side*2,71,z+14,'stripped_mangrove_log[axis=x]')
    # 后卷明间西缝。图21所见三扇平列再一折，两组相向。
    # 末扇沿东西向折入明间，案边两列留空。折角取正交。
    for a,b,face in ((-4,-6,'south'),(-3,-6,'south'),(-3,-3,'north')):
        folded(a,b,face,('mangrove','dark_oak','birch','mangrove'))
    s.put(x-3,74,z-3,'stripped_spruce_log[axis=x]')
    # 东书房。插屏门在后卷东墙，图20、21均画出单扇向走道收。
    for a in (20,21):
        folded(a,-3,'north',('dark_oak','spruce','birch','dark_oak'))
    # 图18飞罩三横披下的收肩，两边托木向当心递减，不改额面。
    for a in (15,17):
        s.put(x+a,72,z,'dark_oak_trapdoor[half=top,facing=south]')
    # 前檐门窗罩。中口四尺，左右各三尺三寸五分，腰槛分出上下扇。
    for a,side in ((15,'east'),(17,'west')):
        folded(a,7,side,('dark_oak','spruce','birch','dark_oak'))
    for a in (13,14,18,19):
        s.put(x+a,71,z+7,'stripped_spruce_log[axis=x]')
        s.put(x+a,72,z+7,GLASS)
        s.put(x+a,73,z+7,GLASS)
        s.put(x+a,74,z+7,'dark_oak_log[axis=x]')
    # 图22东墙点砌，仍为实墙。内侧浅框不穿墙。原记五尺五寸乘四尺，向上收半格。
    for v in (3,7):
        s.f(x+20,71,z+v,x+20,74,z+v,'polished_andesite')
    s.flat(x+20,z+4,x+20,z+6,'polished_andesite',71)
    s.flat(x+20,z+4,x+20,z+6,'polished_andesite_stairs[half=top,facing=east]',74)


def qin_annex(s):
    """飞云轩套殿，样002-2、002-3、002-5。原点同 west_route，北为负 Z。"""
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    # 套殿屋内板底高七尺五寸。补原梁空缺，保留横过室内的梁与隔扇上槛。
    for v in (-74,-73,-72,-71,-70,-68,-67):
        for u in range(157,164):
            if s.b.get(s.x+u,74,s.z+v) in (None,'air'):
                s.put(u,74,v,'spruce_trapdoor[half=top,facing=south]')
    # 北檐大玻璃方窗。原两根整格中梃取消，西山两处小窗不动。
    for u in (159,161):
        s.f(u,71,-75,u,73,-75,'light_gray_stained_glass')
    # 西列四扇，东端一扇靠边、一扇向里收。床前仍留两列通道。
    for u in (157,158,159,160,163):
        s.put(u,70,-69,'stripped_spruce_log[axis=x]')
        s.put(u,72,-69,'brown_stained_glass_pane' if u!=159 else 'stripped_spruce_log')
        s.put(u,73,-69,'dark_oak_fence')
    for y,wood in enumerate(('dark_oak','spruce','birch','dark_oak'),70):
        s.put(162,y,-70,wood+'_trapdoor[facing=west,open=true]')
    # 栏杆罩中空三尺六寸。两端各收一根立边，罩楣内缘上提。
    for u,face in ((159,'east'),(161,'west')):
        s.f(u,70,-66,u,72,-66,'dark_oak_trapdoor[open=true,facing='+face+']')
        s.put(u,73,-66,'dark_oak_stairs[half=top,facing='+('west' if u==159 else 'east')+']')
    s.put(160,73,-66,'dark_oak_slab[type=top]')
    for u in (157,158,162,163):
        s.put(u,71,-66,'dark_oak_fence')
        s.put(u,72,-66,'dark_oak_fence')
    # 东走道北段。北端短框作高处窗格，保留原来的通行口。
    for u in (165,168):
        s.f(u,70,-75,u,74,-75,FRAME)
    s.flat(166,-75,167,-75,GLASS,73)
    s.flat(166,-75,167,-75,hx,74)
    # 单坡下收住西山墙面。西口与玻璃方窗相对，入飞云轩时向南错一格。
    # 斜门桶宽三尺、高七尺七寸。三列顺次为二、三、二格，东南角保留原柱。
    s.f(168,70,-74,168,74,-72,PLASTER)
    for u,lo,hi in ((167,-69,-68),(168,-69,-67),(169,-68,-67)):
        s.f(u,70,lo,u,74,hi,'air')
        s.flat(u,lo,u,hi,STONE,69)
        for v in (lo-1,hi+1):
            if (u,v)==(169,-66):
                continue
            s.f(u,70,v,u,74,v,FRAME)
            s.put(u,70,v,PALE)
        s.flat(u,lo-1,u,hi if u==169 else hi+1,hz,75)
    s.f(168,70,-71,168,74,-71,PLASTER)
    s.f(169,70,-71,169,74,-70,PLASTER)
    s.f(167,70,-66,167,74,-66,FRAME)
    s.put(167,70,-66,PALE)


def qin_watch(s):
    """倒座北向出廊。样002-12两耳各二间，样1203与书00003892取各三跨。"""
    # 倒座南沿是连续院墙。保留南侧夹道，取消原本正中的穿堂。
    s.wall(110,0,160,0,h=6,main=True)
    s.flat(108,-14,159,-9,BRICK)
    s.flat(109,-13,159,-11,STONE)
    s.flat(111,-8,159,-1,BRICK,69)
    s.flat(120,-10,148,-9,PALE,69)
    # 垂花门至倒座中门在紧凑的夹道内共用石面。横路从两侧登一阶。
    s.flat(133,-14,135,-9,PALE,69)
    for u,t in ((132,'east'),(136,'west')):
        s.flat(u,-14,u,-11,'polished_andesite_stairs[facing='+t+']',69)
    # 侧门以图上小框连东西横路。西边仍借原有配院墙门，留转弯的窄道。
    s.flat(108,-14,108,-11,STONE)
    s.wall(157,-15,159,-15)
    for u,d in ((109,1),(159,-1)):
        s.wall(u,-15,u,-8)
        s.f(u,69,-13,u,72,-11,'air')
        s.flat(u+d,-13,u,-11,STONE)
        for v in (-14,-10):
            s.f(u,69,v,u,72,v,FRAME)
            s.put(u,69,v,PALE)
            s.f(u+d,70,v,u+d,72,v,'spruce_planks')
        s.flat(u,-14,u,-10,'dark_oak_log[axis=z]',73)
        for i in (-1,1):
            s.flat(u+i,-14,u+i,-9,SLAB,74)
    s.wall(109,-8,111,-8)

    # 西耳房让出既有红墙折角，保留其西山最外一开间略窄。
    corner=[s.b.get(s.x+111,h,s.z-1) for h in range(70,75)]
    # 三段同后墙，正房檐柱北出两格。隔墙不断口，耳房从靠正房的一间进。
    tie='spruce_log[axis=z]'
    rail='dark_oak_log[axis=x]'
    # 晚图两翼各见四道分界。西端让墙，临门一跨稍宽，不据分格添隔断。
    for cols,entry in (((111,113,116,121),118),((147,152,155,159),150),
                       ((121,126,131,137,142,147),134)):
        main=entry==134
        l,r=cols[0],cols[-1]
        h=75 if main else 74
        for u in (l,r):
            s.f(u,70,-7,u,h,-1,PLASTER)
            s.flat(u,-7,u,-1,BRICK,70)
        s.f(l,70,-1,r,h,-1,PLASTER)
        s.flat(l,-1,r,-1,BRICK,70)
        for u in cols:
            for v in (-7,-1):
                s.f(u,71,v,u,h,v,'stripped_spruce_log')
                s.put(u,70,v,'andesite')
            if main:
                s.f(u,71,-9,u,h,-9,RED)
                s.put(u,70,-9,PALE)
                s.put(u,74,-8,'spruce_stairs[half=top,facing=north]')
            s.flat(u,-9 if main else -7,u,-1,tie,h)
        for v in ((-9,-7,-4,-1) if main else (-7,-4,-1)):
            s.flat(l,v,r,v,rail,h)
        for a,b in zip(cols,cols[1:]):
            mid=(a+b)//2
            if a<entry<b:
                mid=entry  # 保留旧口对踏石。靠耳房外侧的一根檐柱兼抱框。
                for side in (-1,1):
                    u=mid+side*2
                    if u not in cols:
                        s.f(u,70,-7,u,73,-7,FRAME)
                    face='east' if side<0 else 'west'
                    for y in range(70,74):
                        wood='birch' if y==72 else 'spruce'
                        s.put(u,y,-6,wood+'_trapdoor[open=true,facing='+face+']')
                s.flat(mid-2,-7,mid+2,-7,rail,74)
                s.flat(mid-1,-7,mid+1,-7,'spruce_planks',69)
                if not main:
                    s.flat(mid-1,-9,mid+1,-9,'stone_brick_stairs[facing=south]',69)
            else:
                s.flat(a+1,-7,b-1,-7,BRICK,70)
                s.f(a+1,71,-7,b-1,73,-7,GLASS)
                s.flat(a+1,-7,b-1,-7,'spruce_trapdoor[facing=south,half=bottom]',72)
                if b-a>=4:  # 窄跨保留窗心，不让一根整柱顶满
                    s.f(mid,71,-7,mid,73,-7,'stripped_spruce_log')
                s.flat(a+1,-7,b-1,-7,rail,74)
        # 后檐隔墙与穿枋接住两坡。图内无名物与座次，不拟派司员。
        if main:
            roof(s,134,-5,13,4,77,1,False,gable=PLASTER)
        else:
            roof(s,(l+r)//2,-4,(r-l)//2,3,76,1,False,gable=PLASTER)


    # 只借原倒座的两盏灯引路。扇面、灯位和木色皆为近观推拟。
    for u in (128,140):
        s.put(u,74,-9,'lantern[hanging=true]')
    for u in (118,134,150):
        # 隔扇过梁下的横木，折到门框内侧，不占三格净口。
        for j in (-2,2):
            s.put(u+j,73,-6,'spruce_stairs[half=top,facing=south]')
    for y,mat in enumerate(corner,70):
        if mat and mat!='air':s.put(111,y,-1,mat)


def qin_green_walk(s):
    """样002-12 分段。样002-2 殿廊交接大样及释文，青绿柱枋，不设横眉坐凳。"""
    # 北折廊从檐下穿入，两路纵廊向南低半级。转角共用一块台面。
    # 纵向与南折廊分别取贴院一侧的十一段和六段。压缩院深，不照搬通用廊步。
    tiles={}
    def walk(a,b,end,along,axis):
        for p in range(a,b+1):
            for k in range(-3,4):
                u,v=(p,axis+k) if along else (axis+k,p)
                if abs(k)<=2:
                    if not (u==157 and not along):
                        s.put(u,69,v,BRICK if abs(k)<2 else 'polished_andesite')
                # 简廊压入正殿两侧高檐。仅在转弯取瓦面较高的一支。
                step=end(p)
                level=step+(0,0,-1,-2)[abs(k)]
                tiles[u,v]=max(tiles.get((u,v),0),level)
    def post(u,v,h):
        s.put(u,70,v,'polished_andesite')
        s.f(u,71,v,u,h-1,v,'stripped_warped_stem')
        s.put(u,h-1,v,'warped_planks')
        s.put(u,h,v,GREEN)
    def paint(u,v,h):
        s.put(u,h,v,'warped_planks')
        s.put(u,h-1,v,'smooth_sandstone_slab[type=top]')
    # 沿墙在廊折处立绿柱。原有东墙小门、透空及两端袖墙保持。
    for axis,edge,sg in ((111,113,1),(155,153,-1)):
        walk(-45,-17,lambda v:157 if v<=-43 else 155,False,axis)
        for v in range(-45,-16):
            top=75 if v<=-43 else 74
            for u in (axis-2,axis+2):
                s.put(u,top,v,GREEN)
        if sg==1:
            s.f(109,70,-43,109,73,-22,PLASTER)
            s.flat(109,-43,109,-22,BRICK,70)
        for v in (-43,-41,-39,-37,-35,-33,-30,-28,-26,-24,-22,-19):
            h=75 if v==-43 else 74
            s.flat(axis if sg==1 and v==-22 else axis-2,v,axis+2,v,'dark_oak_log[axis=x]',h)
            post(edge,v,h)
            if sg==1 or v in (-39,-30,-19):
                post(axis-2*sg,v,h)
        for v in (-42,-36,-32,-27,-21):
            paint(edge,v,74)
        # 两书房前各三步折向殿廊，近高檐的一步最宽。
        a,b=(111,122) if sg==1 else (146,155)
        walk(a,b,lambda p:158 if abs(p-134)<=16 else 157,True,-45)
        for v in (-47,-43):
            s.flat(a,v,b,v,GREEN,75)
        for u in ((109,113,117) if sg==1 else (151,153,157)):
            s.flat(u,-47,u,-43,'dark_oak_log[axis=z]',75)
            if u not in (109,157):
                post(u,-47,75)
            if u not in (109,157,113,153):
                post(u,-43,75)
        for u in (axis,axis+4*sg):
            paint(u,-43,75)
        # 南廊水平分间。转角和门口不立冲路柱。
        stops=(113,116,119,122,125,128,131) if sg==1 else (137,140,143,146,148,151,153)
        walk(min(axis,stops[0]),max(axis,stops[-1]),lambda p:155,True,-17)
        for v in (-19,-15):
            s.flat(stops[0],v,stops[-1],v,GREEN,74)
        for u in stops:
            s.flat(u,-19,u,-15,'dark_oak_log[axis=z]',74)
            post(u,-19,74)
            post(u,-15,74)
        for a,b in zip(stops,stops[1:]):
            paint((a+b)//2,-19,74)
        # 原有廊灯只在连廊间留少数，不挂在转角和罩门正中。
        for u,v in ((axis,-35),(axis,-24),(122 if sg==1 else 146,-17)):
            s.put(u,73,v,'lantern[hanging=true]')
    # 西院借门与东墙门的原门槛各低一格，落阶后才接地面横路。
    s.flat(109,-18,109,-17,'polished_andesite_stairs[facing=east]',69)
    s.flat(157,-43,157,-41,'polished_andesite_stairs[facing=west]',69)
    for (u,v),level in sorted(tiles.items()):
        if u==108 and -21<=v<=-15:continue
        top=(level-1)//2
        s.put(u,top-1,v,SLATE)
        s.put(u,top,v,SLAB if level%2 else SLATE)


def qin_drop_gate(s):
    """垂花门。样002-12 门屋北出，门设近南端。两侧廊低一层接入。"""
    # 门框与垂柱分开，门扇向北靠边收。南向两根短柱止于悬花。
    s.f(132,69,-15,136,74,-15,'air')
    s.flat(130,-20,138,-14,PALE,69)
    s.flat(132,-20,136,-14,'polished_andesite',69)
    stair(s,134,-21,1,-1,1)
    for v in (-20,-16,-15):
        s.flat(131,v,137,v,'dark_oak_log[axis=x]',76)
        s.flat(131,v,137,v,GREEN,75)
    s.flat(132,-15,136,-15,'air',74)
    for q in (-1,1):
        x=134+3*q
        for v in (-20,-15):
            s.f(x,70,v,x,74,v,RED)
            s.put(x,70,v,PALE)
        s.flat(x,-21,x,-13,'dark_oak_log[axis=z]',76)
        s.flat(x,-21,x,-13,'warped_planks',75)
        s.put(x,74,-13,RED)
        s.put(x,73,-13,'chiseled_sandstone')
        s.put(x,72,-13,'sandstone_wall')
        s.put(x,74,-14,'dark_prismarine_stairs[half=top,facing=north]')
        # 框与扇迹在南廊线南侧。两廊口净通，两叶贴框收。
        s.f(x-q,70,-15,x-q,73,-15,RED)
        s.put(x-q,70,-15,PALE)
        s.f(x-q,70,-16,x-q,73,-16,'mangrove_planks')
        s.put(x-q,72,-16,'stripped_mangrove_log')
        s.put(x-q,74,-20,'warped_stairs[half=top,facing='+('west' if q<0 else 'east')+']')
        s.flat(x,-16,x,-14,'andesite',69)
        s.put(x,75,-13,'yellow_terracotta')
    s.flat(131,-15,137,-15,'stripped_mangrove_log[axis=x]',74)
    s.flat(131,-13,137,-13,GREEN,75)
    s.flat(132,-13,136,-13,'warped_trapdoor[half=top,facing=south]',74)
    s.flat(131,-13,137,-13,'dark_oak_log[axis=x]',76)
    roof(s,134,-17,3,3,78,1,False,formal=True,gable=FRAME)


def qin_study_light(s,x,z):
    """样002-2，东书房南面四扇隔扇窗带横披。北面支摘窗无横披。"""
    # 东书房前廊已封入，原四扇与里面门窗罩留出两格。不要把改修东墙的红签落成。
    j=z+10
    for d in (13,15,17,19):
        s.put(x+d,71,j,'stripped_mangrove_log[axis=x]')
        s.f(x+d,72,j,x+d,74,j,GLASS)
    for d in (14,16,18):
        s.f(x+d,71,j,x+d,74,j,RED)
    for d in (13,14,15,17,18,19):
        s.put(x+d,75,j,'white_stained_glass_pane')
    s.put(x+16,75,j,RED)
    s.flat(x+13,j,x+19,j,'stripped_mangrove_log[axis=x]',76)
    # 《竹叶亭杂记》所记道光十七年冬东书房御座偏炕西头。
    # 北窗床按咸丰五年踏勘，坐面偏西只取此前用法，靠垫低于窗槛。
    s.flat(x+14,z-9,x+18,z-8,'light_gray_carpet',71)
    s.flat(x+14,z-8,x+15,z-8,'yellow_carpet',71)
    s.flat(x+14,z-9,x+15,z-9,'birch_slab',71)
    # 西书房后檐有门有窗，门内影壁不移。南窗下的宝座床不加高屏。
    # 影壁向北面门，明边以浅色小板与红框分开。
    for u in (-15,-14):
        s.put(x+u,71,z+3,'stripped_spruce_log[axis=x]')
        s.put(x+u,72,z+3,'stripped_birch_log[axis=x]')
        s.put(x+u,73,z+3,'stripped_spruce_log[axis=x]')
    s.flat(x-15,z+3,x-13,z+3,'dark_oak_log[axis=x]',74)
    # 假门仍封闭，前卷两次间仅通后卷。不以东书房宝座床代替东次间家具。
    for d in (-4,-1):
        s.f(x+12,70,z+d,x+12,74,z+d,'stripped_spruce_log')
    s.flat(x+12,z-4,x+12,z-1,'dark_oak_log[axis=z]',75)
    for d in (-3,-2):
        s.put(x+12,71,z+d,'stripped_mangrove_log[axis=z]')
        s.put(x+12,74,z+d,'stripped_mangrove_log[axis=z]')


def qin_rear(s,x,z):
    """后卷与两书房。样002-2实测尺度，云步、折扇和西山柱位参样002-3、002-5。"""
    # 殿北台明下出三尺，转过西山至后廊。图20、21西山比原来多见一柱。
    # 西廊前沿距后檐柱约二格，与墙外院口的旧石面相接。
    s.flat(x-14,z-12,x+20,z-12,PALE,69)
    s.flat(x-14,z-11,x-14,z-5,PALE,69)
    s.flat(x-20,z-5,x-14,z-5,PALE,69)
    s.put(x-12,70,z-7,PALE)
    s.f(x-12,71,z-7,x-12,76,z-7,RED)
    s.flat(x-12,z-10,x-12,z-3,GREEN,76)
    # 两处云步只据图取位置和展宽，石形取半阶、错缝和少量石侧。
    # 半阶背靠台明，上台即可沿北窗通行，额下不另开门。
    for i,m in enumerate(('cobblestone','andesite_slab','stone_slab','andesite_slab','cobblestone_slab')):
        s.put(x-2+i,69,z-13,m)
    s.put(x+2,69,z-14,'stone_slab')
    s.put(x-2,70,z-13,'andesite_slab')
    s.put(x-2,69,z-14,'cobblestone_slab')
    s.put(x-1,69,z-14,'stone_slab')
    s.put(x+3,69,z-13,'tuff')
    # 西书房后廊外云步偏西，不复制正殿一处的峰脚。
    for i,m in enumerate(('stone_slab','andesite_slab','stone_slab','cobblestone_slab','tuff')):
        s.put(x-19+i,69,z-6,m)
    s.put(x-19,69,z-7,'cobblestone_slab')
    s.put(x-18,69,z-7,'stone_slab')
    s.put(x-15,70,z-6,'stone_slab')
    # 样002-12西书房后廊西单门外至洞明堂前廊。共界西端随西院既有廊口错位，
    # 仅按直廊东头一跨补至台下，西余各跨不虚接，半级石步在本侧解决高差。
    s.flat(x-24,z-3,x-22,z,PALE,69)
    s.flat(x-24,z-2,x-22,z-1,STONE,69)
    s.flat(x-25,z-2,x-25,z-1,'stone_slab',69)
    for j in (-3,0):
        s.put(x-24,70,z+j,STONE)
        s.f(x-24,71,z+j,x-24,73,z+j,RED)
        s.flat(x-24,z+j,x-21,z+j,GREEN,74)
        s.put(x-23,73,z+j,'dark_oak_stairs[half=top,facing=west]')
    s.flat(x-24,z-2,x-21,z-1,'dark_oak_log[axis=x]',74)
    s.flat(x-24,z-2,x-24,z-1,'dark_oak_log[axis=z]',74)
    for j in (-4,1):
        s.flat(x-25,z+j,x-21,z+j,SLAB,75)
    s.flat(x-25,z-3,x-21,z,SLATE,75)
    s.flat(x-24,z-2,x-21,z-1,SLAB,76)
    # 样002-2后卷系楠木素板顶格，堂数未记。沿前卷的二格间隔，格心比枝条高半格。
    # 后卷板底沿用原梁高，避开后额顶上的原木和中缝。
    for i in range(-11,12):
        for j in range(-9,0):
            if s.b.get(s.x+x+i,77,s.z+z+j)!='spruce_planks':continue
            if i%2==0:
                wood='stripped_dark_oak_log[axis=z]'
            elif j%2==0:
                wood='stripped_dark_oak_log[axis=x]'
            elif s.b.get(s.x+x+i,76,s.z+z+j) in (None,'air'):
                wood='spruce_slab[type=top]'
            else:
                continue
            s.put(x+i,77,z+j,wood)
    # 书房与套殿西山间是狭院，曲尺走道在套殿东部。两版地盘南头均见短横界。
    # 旧檐相撞处仅收一格露天，保留套殿原西窗。北口以额枋界定，留出入窄院的地方。
    s.f(x+21,76,z-11,x+21,82,z-6,'air')
    s.flat(x+20,z-10,x+20,z-5,'dark_oak_planks',77)
    s.flat(x+21,z-11,x+21,z-6,'andesite',69)
    s.put(x+21,74,z-12,'stripped_spruce_log[axis=x]')
    s.put(x+21,73,z-12,'spruce_slab[type=top]')
    # 南头作槛窗，门窗样式是推拟。插屏门原扇朝东收，净通道不减。
    s.put(x+21,70,z-5,BRICK)
    s.put(x+21,71,z-5,'stripped_spruce_log[axis=x]')
    s.put(x+21,72,z-5,GLASS)
    s.put(x+21,74,z-5,FRAME)
    s.put(x+21,75,z-5,'spruce_planks')


def qinzheng(s):
    # 偏在西南的勤政殿，背后有小山，与飞云轩间夹套殿。
    x,z=134,-62
    s.land(110,-104,166,-5)
    s.flat(110,-48,157,-12,BRICK)
    s.flat(132,-52,136,0,STONE)
    s.flat(132,1,136,4,'grass_block')
    # 两幅样图北墙均不破口，原门外踏石止于坡草，去之。
    s.flat(134,-105,138,-104,'grass_block')
    s.flat(109,-103,159,-103,BRICK)
    s.wall(108,-103,160,-103,h=7)
    s.wall(109,-15,157,-15)
    s.wall(157,-16,157,-48,(-42,))
    s.wall(157,-79,157,-103,(-84,))
    # 后院由东侧过墙入廊，补一级至原廊地面。
    s.flat(158,-85,158,-83,'stone_brick_stairs[facing=east]',69)
    for v in (-36,-27):
        pierced(s,157,v,157,v+5)
    # 第 53 页记墙身白灰心，北墙原有的两组无据条窗移除。
    qin_watch(s)
    qin_green_walk(s)
    qin_drop_gate(s)
    qin_shell(s,x,z)
    qin_room(s,x,z)
    # 样 002-2 东书房连三飞罩及北窗下七格宽、二格深的宝座床。
    for a in (13,19):
        s.f(x+a,70,z,x+a,76,z,FRAME)
        s.f(x+a,70,z+7,x+a,75,z+7,WOOD)
    for a in (14,18):
        s.put(x+a,72,z,'dark_oak_stairs[half=top,facing='+('west' if a==14 else 'east')+']')
        s.f(x+a,71,z+7,x+a,74,z+7,GLASS)
    # 东书房前檐门窗罩居中四尺，邻扇分腰。连三飞罩取三段横披。
    s.flat(x+13,z+7,x+19,z+7,FRAME,75)
    for i in (14,18):
        s.f(x+i,70,z+7,x+i,71,z+7,WOOD)
        s.put(x+i,74,z+7,WOOD)
    s.flat(x+15,z+7,x+17,z+7,WOOD,74)
    s.flat(x+13,z,x+19,z,FRAME,74)
    s.flat(x+13,z,x+19,z,WOOD,75)
    plaque(s,x+16,75,z,'剛健中正',width=2)
    for i in (14,16,18):s.put(x+i,73,z,'brown_stained_glass_pane')
    for i in (15,17):s.put(x+i,73,z,'stripped_spruce_log')
    # 踏勘床宽一丈零八寸，深三尺，高一尺四寸五分，北窗下不增高背屏。
    s.flat(x+13,z-9,x+19,z-8,WOOD,70)
    s.flat(x+14,z-9,x+18,z-8,'yellow_carpet',71)
    # 西书房影壁后置床。两室两头以矮扶手、靠枕和坐垫分出座床。
    s.flat(x-19,z+8,x-13,z+9,WOOD,70)
    s.flat(x-18,z+8,x-14,z+9,'light_blue_carpet',71)
    for q in (-1,1):
        for i in (13,19):
            s.put(x+q*i,71,z-q*9,WOOD)
            s.put(x+q*i,71,z-q*8,'dark_oak_slab')
        for i in (14,18):
            s.put(x+q*i,71,z-q*9,'spruce_slab')
    s.flat(x-15,z+3,x-13,z+3,FRAME,74)
    s.f(x-15,71,z+3,x-14,73,z+3,'brown_terracotta')
    s.flat(x-15,z+3,x-14,z+3,'stripped_spruce_log',72)
    # 旧图未指实这两角有成对书柜，留清两侧窗下。
    qin_study_light(s,x,z)
    qin_ceiling(s,x,z)
    qin_screens(s,x,z)
    qin_east_rolls(s,x,z)
    qin_court(s,x,z)
    qin_west_fittings(s,x,z)
    for q in (-1,1):
        u=134+q*13
        s.flat(u-2,-44,u+2,-41,'polished_andesite')
        s.flat(u-1,-43,u+1,-42,'grass_block')
        s.put(u,69,-42,'flowering_azalea')
        s.put(u+1,69,-43,'azalea')
        s.put(u-1,69,-43,'fern')
    s.tree(119,-36,201,True,7)
    s.tree(149,-29,202,tall=8)
    s.mark('勤政亲贤',134,-24)
    s.mark('勤政殿后卷',136,-67,70)
    # 样002-5 东书房外为套殿。沿原图缩写厢内走道，不令先前院墙截断房间。
    s.flat(155,-64,165,-49,'coarse_dirt')
    s.wall(165,-77,165,-48,h=6)
    s.wall(155,-48,165,-48)
    s.room(160,-70,9,11,1,'s','study','juan',furniture=False,eave=1)
    s.f(155,70,-66,160,73,-65,'air')
    s.flat(154,-66,161,-65,STONE,69)
    # 瓶门东向，长颈窄而下部放宽。砖收口仅表达轮廓。
    for y,r in enumerate((1,2,2,2,1,1),69):
        s.f(165,y,-54-r-1,165,y,-54+r+1,'polished_andesite')
        s.f(165,y,-54-r,165,y,-54+r,'air')
    s.flat(165,-56,165,-52,STONE,75)
    s.flat(165,-55,166,-53,STONE)
    s.flat(167,-55,184,-53,'gravel')
    s.flat(159,-64,161,-54,'dirt_path')
    s.flat(161,-55,164,-53,'dirt_path')
    qin_rear(s,x,z)
    qin_east_apron(s,x,z)
    qin_outer_corners(s)


def qin_outer_corners(s):
    """样002-12 与书00003892。横巷两头门框朝里，低于折廊。
    沿用原有值房与侧口。石枕、贴枋、护瓦和转角铺法按原构架比拟。
    """
    # 倒座内侧四片木肩下原空一格。两头朝巷内各收入一格，柱下落石、柱上贯枋。
    for u,d in ((109,1),(159,-1)):
        inner=u+d
        for v,face in ((-14,'north'),(-10,'south')):
            s.put(inner,69,v,PALE)
            s.put(inner,70,v,'stripped_spruce_log')
            s.put(inner,72,v,'dark_oak_log[axis=x]')
            s.put(inner,73,v,'dark_oak_log[axis=x]')
            s.put(inner,72,v+(1 if v==-14 else -1),
                  'spruce_stairs[half=top,facing='+face+']')
        s.flat(inner,-13,inner,-11,'dark_oak_log[axis=z]',73)
        # 低门小脊顺侧墙止于两山前，不向巷中再推一重门。
        # 西口北两格有借门的旧整瓦，保留接头原高。
        s.flat(u,-12 if d==1 else -14,u,-10,SLAB,75)
    # 东短墙折回接门，西南墙贴值房山面。仅在已有墙身下换基础。
    s.flat(158,-15,159,-15,'cobblestone')
    s.flat(109,-8,111,-8,'cobblestone')
    s.put(159,68,-8,'cobblestone')

    # 纵廊与南折廊的算法各止在轴线。补齐两个外角，西侧止于借门屋面之前。
    s.put(109,69,-16,'polished_andesite_stairs[facing=east]')
    for u,d in ((111,-1),(155,1)):
        end=u+2*d
        s.put(u+d,69,-16,BRICK)
        s.f(end,69,-15,end,70,-15,'polished_andesite')
        s.f(end,71,-15,end,72,-15,'stripped_warped_stem')
        s.put(end,73,-15,'warped_planks')
        s.flat(end,-19,end,-15,GREEN,74)
        s.flat(min(u,end),-15,max(u,end),-15,GREEN,74)
        s.flat(u,-19,u,-15,'dark_oak_log[axis=z]',74)
        s.put(u+d,74,-17,'dark_oak_log[axis=x]')
        s.put(u+d,74,-16,'air')
        s.put(u+d,74,-19,GREEN)
        s.put(u+d,74,-18,'warped_stairs[half=top,facing=north]')
        # 延两列低檐到转角枋，斜脊按离两轴较远者收坡。
        for i in range(1,3 if d<0 else 4):
            for j in range(1,4):
                r=max(i,j)
                h=77 if r==1 else 76
                if (d,i)!=(-1,2):  # 西界借门已有这一列整瓦
                    s.put(u+i*d,h-1,-17+j,SLATE)
                s.put(u+i*d,h,-17+j,SLATE if r==2 else SLAB)


def qin_east_apron(s,x,z):
    """勤政殿东书房前小院、土院西南角。样002-2、3、5共线处接回东折廊。"""
    # 眉子格南边至廊北柱之间原空一格，回折的廊边又缺两格。沿原台明收口。
    s.flat(x+14,z+14,x+19,z+14,'polished_andesite',69)
    s.put(x+22,69,z+15,'polished_andesite')
    s.put(x+22,69,z+16,BRICK)
    # 东书房前花墙下碱二尺七寸，墙身五尺，上覆七寸花瓦边。
    # 留旧二层下碱，墙心由两层增至三层。眉下仍净四格。
    for u in (x+13,x+19):
        s.flat(u,z+11,u,z+12,PLASTER,74)
        s.flat(u,z+11,u,z+12,'deepslate_tile_slab',75)
    # 土院南垣西折收东山。东墙瓶式门、侧路及套殿插屏门不动。
    u=x+20
    s.flat(u,z+12,u,z+13,BRICK)
    s.flat(u,z+12,u,z+14,'cobblestone',69)
    s.flat(u,z+11,u,z+14,'cobblestone',70)
    s.f(u,71,z+11,u,73,z+14,PLASTER)
    s.flat(u,z+11,u,z+14,SLATE,74)
    # 廊折角压墙处续枋、叠瓦。只收两向屋面之间的缺口。
    s.put(x+22,75,z+15,GREEN)
    s.flat(x+22,z+14,x+22,z+15,SLATE,76)
    s.flat(x+22,z+15,x+22,z+16,SLATE,77)


def feiyun_fit(s):
    """样002-2，飞云轩前进五间与北抱厦。保留西山门桶和套殿的独立工序。"""
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    pale='stripped_spruce_log'
    def fan(x,z,d):
        # 明间隔扇收在两旁，左右次间、梢间作支摘窗和横披。
        for u in range(x-2,x+3):
            s.put(u,70,z,BRICK)
            s.put(u,71,z,GLASS)
            s.put(u,72,z,GLASS)
            s.put(u,73,z,'spruce_fence')
            s.put(u,74,z,'brown_stained_glass_pane')
        s.f(x,71,z,x,74,z,pale)
        s.flat(x-2,z,x+2,z,hx,75)
        for a in (-2,2):
            s.put(x+a,73,z+d,'spruce_trapdoor[half=top,facing='+('north' if d>0 else 'south')+']')
    for x in (172,178,192,198):fan(x,-66,1)
    for x in (178,192):fan(x,-87,-1)
    for v in (-66,-87):
        for u,q in ((182,'east'),(188,'west')):
            s.f(u,70,v,u,71,v,WOOD)
            s.f(u,72,v,u,74,v,GLASS)
            # 北抱厦的门扇齐框收拢，勿将缝口堵在两座之间。
            if v==-66:s.f(u,70,v-1,u,73,v-1,'spruce_trapdoor[open=true,facing='+q+']')
        s.flat(183,v,187,v,'brown_stained_glass_pane',74)
        s.flat(182,v,188,v,hx,75)
    # 前后座背靠，旧通口内的踏步改为平地。后座在抱厦明间，背立八字屏。
    s.flat(178,-79,192,-77,STONE,69)
    s.flat(182,-79,188,-77,'spruce_planks',69)
    for z,sign in ((-73,1),(-81,-1)):
        for u in (183,187):
            s.f(u,71,z,u,73,z,FRAME)
            s.put(u,71,z+2*sign,'spruce_slab')
            s.put(u,71,z+sign,WOOD)
        s.flat(183,z,187,z,hx,74)
        s.flat(184,z,186,z,'red_terracotta',72)
        for u in (182,188):
            s.put(u,73,z+sign,pale)
            s.put(u,74,z+sign,'dark_oak_slab')
        s.flat(184,z+3*sign,186,z+3*sign,'spruce_slab',70)
    for v in (-77,-79):
        s.f(182,70,v,188,74,v,WOOD)
        s.flat(182,v,188,v,hx,74)
        for x in (178,192):
            s.f(x-1,70,v,x+1,73,v,'air')
            for u in (x-2,x+2):
                s.f(u,70,v,u,73,v,FRAME)
            s.flat(x-2,v,x+2,v,hx,74)
    # 明间和两次间通阔。后进两侧短隔，避免把前后抱厦读成穿堂。
    for u in (181,189):
        s.f(u,70,-85,u,73,-81,WOOD)
        s.f(u,71,-84,u,72,-82,'brown_stained_glass_pane')
        s.flat(u,-86,u,-79,hz,74)
        for v in (-85,-81):s.f(u,70,v,u,74,v,FRAME)
    # 踏勘底样标两缝各一樘嵌扇，高六尺六寸宽三尺八寸。
    for u in (175,195):
        s.flat(u,-77,u,-66,hz,75)
        s.f(u,70,-76,u,74,-67,WOOD)
        # 样002-2两缝嵌扇都在两罩之间。两格宽、四格高，顶横木接梁。
        # 西侧保留斜门桶过路。东侧在原柱间将通口与嵌扇对调。薄边朝扇收，透光块接边。
        v=-69 if u==175 else -70
        s.f(u,70,v,u,73,v+1,'air')
        for j in ((-76,-70,-67) if u==175 else (-76,-73,-68)):
            s.f(u,70,j,u,74,j,FRAME)
        s.flat(u,-72,u,-71,'spruce_planks',70)
        s.f(u,71,-72,u,73,-71,'brown_stained_glass')
        s.flat(u,-72,u,-71,'stripped_spruce_log[axis=z]',74)
        if u==195:
            s.f(u,70,-70,u,73,-70,'spruce_trapdoor[open=true,facing=south]')
    # 西梢后窗床、前落地罩。东梢相反，飞罩在临窗床前。
    for m,back,d in ((172,-76,1),(198,-67,-1)):
        a,b=m-2,m+2
        s.flat(a,back,b,back+d,'spruce_planks',70)
        s.flat(a+1,back,b-1,back+d,'light_blue_carpet',71)
        for u in (a,b):
            s.put(u,71,back,WOOD)
            s.put(u,71,back+d,'spruce_slab')
        j=back+2*d
        s.flat(a,j,b,j,hx,74)
        s.flat(a,j,b,j,'dark_oak_slab[type=top]',73)
        for u in (a,b):
            s.put(u,73,j,WOOD)
            s.put(u,72,j,'dark_oak_stairs[half=top,facing='+('west' if u==a else 'east')+']')
        j=-69 if m==172 else -74
        s.flat(a,j,b,j,hx,74)
        for u in (a,b):
            s.f(u,70,j,u,73,j,pale)
            s.put(u+(1 if u==a else -1),73,j,'dark_oak_stairs[half=top,facing='+('west' if u==a else 'east')+']')
        s.put(m,73,j,'spruce_slab[type=top]')
    # 原门桶向东偏南的末段、通往西梢的入口保持可过。
    s.f(170,70,-69,170,73,-69,'air')
    s.f(171,70,-69,171,73,-69,pale)
    for x in (172,198):
        s.f(x-2,70,-77,x+2,70,-77,BRICK)
        s.f(x-2,71,-77,x+2,73,-77,GLASS)
        s.f(x,71,-77,x,74,-77,pale)
        s.flat(x-2,-77,x+2,-77,'brown_stained_glass_pane',74)
    # 两卷相接处压一条木枋，檐下过路不挂灯。
    for u in (175,181,189,195):
        s.flat(u,-79,u,-77,hz,75)
    s.flat(175,-78,195,-78,hx,76)


def side_tang(s):
    """图18和第52至53页。梢间封后廊，东次间背后另有一处高低床。"""
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    # 后檐五间都是槛窗。过院从横廊两端绕，不能把宝座背后当作正门。
    for m in (172,178,185,192,198):
        for v in ((-126,) if m in (172,198)else (-124,)):
            a,b=(182,188) if m==185 else (m-2,m+2)
            s.flat(a,v,b,v,BRICK,70)
            s.f(a,71,v,b,73,v,GLASS)
            s.flat(a,v,b,v,hx,74)
            s.f(m,71,v,m,73,v,FRAME)
        if m in (178,185,192):
            a,b=(182,188) if m==185 else (m-2,m+2)
            s.f(a,70,-126,b,73,-126,'air')
        if m!=185:
            s.flat(m-2,-115,m+2,-115,BRICK,70)
            s.f(m-2,71,-115,m+2,73,-115,GLASS)
            s.f(m,71,-115,m,73,-115,FRAME)
    # 座床紧贴明间后金柱前，前罩留在后内柱缝。
    s.f(183,70,-125,187,73,-123,'air')
    s.flat(182,-124,188,-124,BRICK,70)
    s.f(182,71,-124,188,73,-124,GLASS)
    s.f(185,71,-124,185,73,-124,FRAME)
    s.flat(183,-123,187,-123,WOOD,70)
    s.flat(184,-123,186,-123,'yellow_carpet',71)
    for u in (183,187):s.put(u,71,-123,'spruce_slab')
    # 后廊保持一列净宽，两梢各有缝内隔断。
    for u in (175,181,189,195):
        s.f(u,70,-126,u,74,-126,FRAME)
        s.f(u,70,-124,u,74,-124,FRAME)
        s.flat(u,-126,u,-124,hz,75)
    for u in (175,195):
        s.f(u,70,-125,u,74,-125,WOOD)
    # 西梢近窗为床，中为飞罩，后部假仙楼只做单层上格，不添可登楼层。
    s.f(175,70,-121,175,74,-116,WOOD)
    s.f(175,70,-119,175,73,-118,'air')
    s.flat(170,-117,174,-116,WOOD,70)
    s.flat(171,-117,173,-116,'gray_carpet',71)
    for u in (170,174):
        s.put(u,71,-116,'spruce_slab')
        s.put(u,73,-119,'dark_oak_stairs[half=top,facing='+('west' if u==170 else 'east')+']')
    s.flat(170,-119,174,-119,hx,74)
    s.flat(170,-122,174,-122,WOOD,73)
    s.flat(170,-122,174,-122,'spruce_fence',74)
    for u in (170,174):s.f(u,70,-122,u,73,-122,FRAME)
    # 东次间东缝方门及真假门窗。门内转北到东梢后床。
    s.f(195,70,-121,195,74,-116,WOOD)
    s.f(195,70,-120,195,73,-119,'air')
    s.f(195,71,-117,195,73,-116,'brown_stained_glass_pane')
    s.flat(196,-125,200,-123,WOOD,70)
    s.flat(196,-125,200,-124,'spruce_slab',71)
    s.flat(197,-123,199,-123,'light_gray_carpet',71)
    # 明间东缝碧纱橱，以南部两扇收开入次间。
    s.f(188,70,-119,188,73,-118,'air')
    for i,face in ((-120,'north'),(-117,'south')):
        s.f(189,70,i,189,73,i,'spruce_trapdoor[open=true,facing='+face+']')
    # 东次间圆光窗后小床沿北壁，给方口留出横向净空。
    s.f(192,70,-125,194,71,-124,'air')
    s.f(192,70,-124,194,73,-124,GLASS)
    s.flat(192,-124,194,-124,BRICK,70)
    s.f(192,71,-124,192,73,-124,FRAME)
    s.flat(192,-123,194,-123,WOOD,70)
    s.flat(193,-123,194,-123,'spruce_slab',71)
    # 后廊中段接院，阶位保留。跨院动线走两山外的原有复廊。
    s.flat(182,-126,188,-125,STONE,69)
    s.flat(181,-127,189,-127,STONE,69)
    s.flat(183,-128,187,-128,'stone_brick_stairs[facing=south]',69)


def xiumu_frame(s):
    """图12，三间四排柱、向南接抱厦，第三四排之间西出至游廊。"""
    xline=(175,181,189,195)
    zline=(-161,-159,-151,-149)
    hx,hz='stripped_spruce_log[axis=x]','stripped_spruce_log[axis=z]'
    # 中院铺地不架空。西端上廊设一段低阶。
    s.flat(164,-151,195,-149,STONE)
    s.flat(182,-161,188,-140,BRICK)
    s.flat(184,-161,186,-140,STONE)
    s.flat(164,-151,164,-149,'stone_brick_stairs[facing=west]',69)
    def post(u,v,h=74):
        s.put(u,69,v,PALE)
        s.f(u,70,v,u,h,v,'stripped_spruce_log')
    for u in xline:
        for v in zline:post(u,v)
        s.flat(u,-162,u,-148,hz,75)
    for v in zline:
        s.flat(174,v,196,v,hx,75 if v<=-159 else 74)
        for u in xline:
            # 后廊两梁搁在纵枋高度，给殿前匾面留完整视线。
            if v<=-159:
                for a in (-1,1):s.put(u+a,74,v,'spruce_stairs[half=top,facing='+('west' if a>0 else 'east')+']')
    for v in (-151,-149):
        for u in (166,170):post(u,v,73)
        s.flat(163,v,175,v,hx,74)
    for u in (181,189):
        for v in (-147,-141):post(u,v,73)
        s.flat(u,-149,u,-140,hz,74)
    for v in (-147,-141):s.flat(181,v,189,v,hx,73)
    # 西接处用木柱、短雀替和浅石础，空出梁下直道。
    for u in (166,170,175):
        for v in (-151,-149):
            for q in (-1,1):s.put(u+q,73,v,'spruce_stairs[half=top,facing='+('west' if q>0 else 'east')+']')
    # 小木方与局部藤荫。主梁之间留透空，抱厦低一层。
    for v in range(-162,-147,2):
        s.flat(174,v,196,v,'spruce_slab',76)
    for u in range(164,175,2):s.flat(u,-152,u,-148,'spruce_slab',75)
    for v in range(-148,-139,2):s.flat(180,v,190,v,'spruce_slab',75)
    for u,v,w,h in ((175,-160,6,77),(175,-158,5,77),(177,-156,6,77),(188,-152,6,77),
                    (190,-150,5,77),(164,-151,1,76),(166,-151,1,76),(183,-144,5,76)):
        s.flat(u,v,u+w-1,v,'azalea_leaves[persistent=true]',h)
    for u,v in ((175,-159),(195,-151),(181,-141)):
        for x,z in ((u-1,v),(u,v-1)):
            s.f(x,72,z,x,74,z,'azalea_leaves[persistent=true]')
            s.put(x,71,z,'flowering_azalea_leaves[persistent=true]')
    # 近抱厦南面有一列矮石，东西留步。东壁另有纵列山石。
    for x,v,h in ((176,-139,2),(180,-137,3),(189,-138,3),(193,-137,2),
                  (202,-145,3),(203,-152,4),(201,-155,2),(168,-156,3)):
        feiyun_stone(s,x,v,h)
    # 西梢短檐连西廊，原东西游廊仍可南北直行。
    for u in (166,170):
        s.flat(u,-151,u,-149,hz,74)


def shengqiu_west_elbow(s):
    """样002-12。横廊对正房前廊，首跨转南，续到西厢背廊的第一架。"""
    # 西头沿用背廊宽。横段取正房前金柱至檐柱的三格，东头接现成台边。
    s.flat(159,-219,163,-208,BRICK,69)
    s.flat(164,-219,172,-217,BRICK,69)
    hx='dark_oak_log[axis=x]'
    hz='dark_oak_log[axis=z]'
    # 图上外沿连线不断，取矮脚，不定是否满高封墙。内沿留空看石。
    s.flat(159,-219,173,-219,BRICK,70)
    s.flat(159,-219,159,-208,BRICK,70)
    for u in (159,163,166,170):
        turn=u<=163
        s.flat(u,-219,u,-208 if turn else -217,hz,74)
        for v in ((-219,-217,-212) if turn else (-219,-217)):
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,72,v,RED)
            s.put(u,73,v,'dark_prismarine')
            if turn:
                side='west' if u==159 else 'east'
                s.put(160 if u==159 else 162,73,v,
                      'dark_oak_stairs[facing='+side+',half=top]')
    for v in (-219,-217,-212):
        s.flat(159,v,163 if v==-212 else 173,v,hx,74)
    s.put(161,73,-217,'lantern[hanging=true]')
    s.put(170,73,-218,'lantern[hanging=true]')

    # 西厢背廊的脊与横脊齐高，转角共用一架。横廊东端止于正房挑檐下。
    s.flat(158,-220,164,-208,SLAB,75)
    s.flat(159,-219,163,-208,SLATE,75)
    s.flat(164,-220,173,-216,SLAB,75)
    s.flat(164,-219,173,-217,SLATE,75)
    for u in (160,162):
        s.flat(u,-219,u,-208,SLAB,76)
    s.flat(161,-219,161,-208,'polished_deepslate',76)
    s.flat(162,-218,172,-218,'polished_deepslate',76)


def shengqiu_path(s):
    """样002-12生秋庭石位，西厢横路参照《数字再现》图48。"""
    # 西厢在第三、第四进之间偏西。横路接上旧三列台阶，东端止于南北甬路。
    s.flat(174,-200,183,-198,'smooth_stone')
    for x,z,h in ((169,-212,2),(176,-207,2),(180,-209,3),(178,-194,2),
                  (182,-189,2),(173,-186,3),(169,-186,2),
                  (191,-210,2),(195,-208,3),(201,-210,3),(203,-207,2),
                  (199,-202,2),(202,-199,3),(194,-191,2),(198,-192,3),(204,-187,2)):
        feiyun_stone(s,x,z,h)
    # 御诗可证竹、松、枫并见。现代研究平面仅用来选择群落位置，数量与浓淡推定。
    for x,z in ((179,-199),(200,-201)):
        s.put(x,68,z,'grass_block')
    for x,z in ((177,-204),(180,-193),(190,-193),(195,-186),(201,-204)):
        for i,j,h in ((-1,0,4),(0,-1,6),(1,1,5),(1,-1,3)):
            u,v=x+i,z+j
            s.put(u,68,v,'grass_block')
            for n in range(h):
                leaves='none' if n<h-2 else 'small' if n==h-2 else 'large'
                s.put(u,69+n,v,'bamboo[age=1,leaves='+leaves+',stage='+str(int(n==h-1))+']')
    s.tree(176,-211,282,False,tall=7)
    s.tree(203,-194,277,False,tall=7)
    # 小枫用木枝和疏叶，保留穿向西厢、北门的两条视线。
    for x,z,d in ((193,-200,-1),(193,-207,1)):
        s.put(x,68,z,'grass_block')
        s.f(x,69,z,x,74,z,'oak_log')
        for i,j,h in ((2,1,74),(-2,-1,75),(0,2,76),(0,-1,77)):
            u=x+i*d;v=z+j*d
            s.b.branch(s.x+x,h-2,s.z+z,s.x+u,h,s.z+v,'oak_log')
            for k in range(-2,3):
                w=2 if abs(k)<2 else 1
                for a in range(-w,w+1):
                    if s.b.get(s.x+u+a,h+1,s.z+v+k) in (None,'air'):
                        s.put(u+a,h+1,v+k,'oak_leaves[persistent=true]')

def feiyun_front(s):
    """样002-2瓶式门立面与样002-12轩前两片假山。土院不铺整院石板。"""
    # 瓶足、腹、肩、颈及外撇口。原洞口上方瓦顶在 h75，校高两格收花瓦檐。
    for h,r in enumerate((1,2,2,2,1,0,1),69):
        s.f(165,h,-58,165,h,-50,PLASTER if h>=71 else BRICK)
        s.f(165,h,-55-r,165,h,-53+r,'polished_andesite')
        s.f(165,h,-54-r,165,h,-54+r,'air')
    s.flat(165,-58,165,-50,SLATE,76)
    for u in (164,166):
        s.flat(u,-58,u,-50,SLAB,76)
    for v in (-58,-50):
        s.put(165,75,v,SLATE)
    s.flat(165,-56,165,-52,STONE,76)
    # 门外南侧散置湖石。两座山包向院心错开，瓶门水平视线与明间路留空。
    for x,z,h in ((168,-49,3),(172,-46,5),(175,-44,6),(177,-48,4),(180,-45,3),
                  (171,-41,3),(175,-40,4),(179,-42,2),(190,-47,3),(195,-46,5),
                  (197,-43,4),(201,-45,5),(202,-49,4),(191,-42,4),(196,-40,3),(199,-39,2)):
        feiyun_stone(s,x,z,h)
    # 肩石之间相接，山脚错落，院心不铺滿。
    for u,v,h in ((174,-46,2),(177,-46,2),(173,-42,2),(192,-46,2),(197,-44,2),(200,-45,2)):
        s.f(u,69,v,u,68+h,v,'tuff')
        s.put(u,69+h,v,'mossy_cobblestone_slab')
    # 过山的踏石仅取游览宽度，不在图上未标房基的位置配建。
    s.flat(184,-49,186,-38,STONE)
    s.flat(187,-38,206,-38,BRICK)
    s.flat(205,-41,206,-39,BRICK)
    s.flat(205,-42,207,-42,STONE)


def feiyun_stone(s,x,z,h):
    """小块相叠，侧面出挑并留石隙。四周半格边缘不封紧。"""
    k=1 if (x+z)%2 else -1
    s.flat(x-1,z-1,x+1,z+1,'grass_block')
    s.f(x-1,69,z,x+1,69,z,'andesite')
    s.f(x,69,z-1,x,69,z+1,'tuff')
    for j in range(1,h):
        u=x+k if j in (2,3) and h>3 else x
        s.put(u,69+j,z,'tuff' if j%2 else 'andesite')
        s.put(u,69+j,z+k,'mossy_cobblestone' if j%3==1 else 'stone')
        if j not in (2,3):
            s.put(x+k,69+j,z,'andesite')
        if j in (1,3) or j==h-1:
            s.put(x-k,69+j,z,'tuff')
            s.put(x,69+j,z,'stone')
    s.put(x,69+h,z,'andesite_slab')
    s.put(x-k,69,z+k,'moss_carpet')
    # 两条石棱的短端用半步落地，避免每块石脚都长成一格高的齐台。
    s.put(x,69,z-k,'andesite_slab')
    if h>2:s.put(x-k,69,z-k,'mossy_cobblestone_slab')


def jingjian(s):
    """样002-12东廊南段，北起轩前横廊。楼下三间，楼上二间，南留青石平台。"""
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    # 东山外廊框出小天井，北口贯通复廊。台面不在两屋间断开。
    s.walk(209,-80,209,-63,3)
    s.walk(202,-63,209,-63,3)
    s.flat(201,-64,210,-62,STONE,69)
    s.put(206,69,-79,'stone_brick_stairs[facing=south]')
    s.put(207,69,-79,BRICK)
    s.flat(203,-75,207,-66,'coarse_dirt')
    s.flat(206,-76,207,-66,BRICK)
    s.flat(203,-65,207,-65,'stone_brick_stairs[facing=south]',69)
    s.flat(202,-62,210,-50,STONE,69)
    s.flat(203,-61,209,-51,WOOD,69)
    s.f(202,70,-62,202,75,-50,PLASTER)
    for j in (-62,-50):
        s.f(202,70,j,210,75,j,PLASTER)
        s.flat(202,j,210,j,BRICK,70)
    for j in (-62,-58,-54,-50):
        for u in (202,210):
            s.f(u,70,j,u,75,j,RED)
            s.put(u,70,j,PALE)
        s.flat(202,j,210,j,hx,75)
        s.put(209,74,j,'dark_oak_stairs[half=top,facing=east]')
    for j in (-60,-52):
        s.f(210,70,j-1,210,74,j+1,'mangrove_planks')
        s.f(210,72,j-1,210,73,j+1,GLASS)
        s.f(210,72,j,210,73,j,'dark_oak_fence')
        s.flat(211,j-1,211,j+1,'spruce_trapdoor[half=top,facing=east]',73)
        s.flat(203,j-1,203,j+1,'spruce_slab[type=top]',70)
        s.flat(203,j-1,209,j-1,hx,75)
    s.flat(210,-62,210,-50,hz,75)
    s.flat(210,-57,210,-55,'blue_terracotta',74)
    s.b.plaque(s.x+211,74,s.z-56,'靜鑑',facing='east')
    for j in (-58,-54):
        s.f(209,70,j,209,73,j,'spruce_trapdoor[facing=east,open=true]')
    # 数字再现第62页记带前廊。沿东檐留整道净空，北接轩前横廊。
    s.flat(211,-64,212,-50,STONE,69)
    s.flat(210,-64,212,-64,hx,75)
    s.flat(211,-64,212,-64,SLAB,76)
    s.put(212,70,-64,PALE)
    s.f(212,71,-64,212,74,-64,RED)
    s.flat(213,-57,213,-55,'polished_andesite_stairs[facing=west]',69)
    for j in (-62,-58,-54,-50):
        s.put(212,70,j,PALE)
        s.f(212,71,j,212,74,j,RED)
        s.flat(210,j,212,j,hx,75)
        s.put(211,74,j,'dark_oak_stairs[half=top,facing=east]')
    s.flat(212,-62,212,-50,hz,75)
    s.flat(211,-63,211,-49,SLATE,76)
    s.flat(212,-63,212,-49,'deepslate_tile_stairs[facing=west]',76)
    s.flat(213,-63,213,-49,SLAB,76)
    # 下层东西梁下留一盏照明，避开站立视线与额背。
    s.flat(203,-56,209,-56,hx,75)
    s.put(207,74,-56,'lantern[hanging=true]')
    # 敞厅、露台连平铺设，东西两边栏杆退在柱缝。楼顶用卷棚歇山，山花砌灰砖。
    s.flat(202,-62,210,-54,WOOD,76)
    s.flat(202,-53,210,-50,'polished_andesite',76)
    for u in (202,210):
        s.flat(u,-62,u,-50,RAIL,77)
        for j in (-62,-58,-54):
            s.f(u,77,j,u,81,j,RED)
            s.flat(202,j,210,j,hx,81)
            s.put(u,80,j,'mangrove_planks')
        s.flat(u,-62,u,-54,GREEN,80)
        s.flat(u,-62,u,-54,hz,81)
        for j in (-60,-56,-52):s.put(u,77,j,'stripped_mangrove_log')
    s.flat(203,-62,209,-62,RAIL,77)
    for u in (202,208):
        s.flat(u,-50,u+2,-50,RAIL,77)
    roof(s,206,-58,4,4,82,2,east=True,formal=True,gable=BRICK)
    # 从山脚步登，不把台基挖成贯通地道。北端最上一级与平台齐。
    for i in range(8):
        v=-43-i
        s.f(205,69,v,207,69+i,v,'andesite')
        for q in (-1,1):
            s.f(206+q*2,69,v,206+q*2,69+i-i%2,v,
                'tuff' if (i+q)%3 else 'mossy_cobblestone')
    for x,v,h in ((209,-48,5),(210,-47,3),(203,-48,5),(202,-46,3),(203,-44,2)):
        s.f(x,69,v-1,x,68+h,v+1,'andesite')
        s.put(x,69+h,v,'tuff')
    s.f(203,69,-46,203,71,-46,'andesite')
    for i in range(8):
        s.flat(205,-43-i,207,-43-i,'andesite_stairs[facing=north]',69+i)
    s.mark('静鉴阁',206,-51,77)


def feiyun_double(s):
    """样002-12与样002-2。内外廊接在同一条柱线上，东边内外分段错位。"""
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    # 两端取堂前廊和轩后廊的内檐。西中段跨数以地盘为主，踏勘底图有一笔省略。
    line=(-112,-107,-102,-96,-91,-86,-82,-77)
    def column(x,z):
        s.put(x,70,z,PALE)
        s.f(x,71,z,x,72,z,RED)
        s.put(x,73,z,GREEN)
    for edge,mid,d in ((167,163,-1),(203,207,1)):
        center=mid-2*d
        # 西边远端接套殿北窗。北、南过廊先铺齐，中段不设隔墙。
        s.flat(edge,-115,mid,-77,BRICK,69)
        s.flat(mid,-115,mid,-77,'polished_andesite',69)
        for x in (edge,mid):
            s.flat(x,-115,x,-77,hz,74)
        for x in range(center-2,center+3):
            s.flat(x,-115,x,-77,SLATE,75)
            if abs(x-center)<2:
                s.flat(x,-115,x,-77,SLAB if x!=center else 'polished_deepslate',76)
        s.flat(edge-d,-115,edge-d,-77,SLAB,75)
        for v in line:
            # 共缝借外廊旧梁，不动东外侧另一院的檐柱。
            column(edge,v)
            if d<0:
                column(mid,v)
            elif all(s.b.get(s.x+mid,71,s.z+v+i) in ('air',None) for i in (-1,0,1)):
                column(mid,v)
            s.flat(edge,v,mid,v,hx,74)
            for x in (edge+d,mid-d):
                s.put(x,73,v,'dark_oak_stairs[half=top,facing='+('east' if x<center else 'west')+']')
        for v in (-107,-96,-86):
            s.put(center,73,v,'lantern[hanging=true]')
        # 四得堂两端横廊归前檐。北侧过道为原游线留出散水，不把横廊接进山墙中部。
        wall=185+16*d
        s.flat(wall+d,-119,mid,-116,STONE,69)
        s.flat(wall+d,-115,mid,-112,BRICK,69)
        for v in (-115,-112):
            s.flat(wall+d,v,mid,v,hx,74)
            column(edge,v)
            column(mid,v)
        for v in range(-116,-110):
            s.flat(wall+d,v,mid,v,SLAB if v in (-116,-111) else SLATE,75)
        for v in (-114,-113):
            s.flat(wall+d,v,mid,v,SLAB,76)
        # 与飞云轩后檐折接，收至抱厦两山外一步。东端在小天井以北。
        s.flat(mid,-79,185+11*d,-78,STONE,69)
        for v in (-79,-77):
            s.flat(mid,v,185+17*d,v,hx,74)
        for v in (-80,-79,-78,-77):
            s.flat(mid,v,185+17*d,v,SLAB if v==-80 else SLATE,75)
        s.flat(mid,-78,185+17*d,-78,SLAB,76)
    # 小天井北侧接横廊。靠院的东内廊在这里折向西，南面边枋贴着天井。
    s.flat(204,-76,209,-76,BRICK,69)
    s.flat(204,-76,209,-76,hx,74)
    s.flat(204,-76,209,-76,SLATE,75)
    s.flat(203,-75,207,-75,SLAB,75)
    column(205,-76)
    # 西面旧外廊原柱隔六格，按同缝换柱。院墙折入处及原灯让出。
    for v in (-111,-105,-99,-93,-87,-81):
        for x in (159,163):
            s.f(x,70,v,x,73,v,'air')
        s.flat(160,v,162,v,'air',73)
        s.flat(160,v,162,v,'air',74)
        s.put(161,74,v,hz)
    s.flat(159,-80,162,-77,BRICK,69)
    for x in (159,163):
        s.flat(x,-81,x,-77,hz,74)
    for x in range(158,164):
        s.flat(x,-80,x,-77,SLAB if x==158 else SLATE,75)
        if abs(x-161)<=1:s.flat(x,-80,x,-77,'polished_deepslate' if x==161 else SLAB,76)
    for v in line:
        column(159,v)
        s.flat(159,v,163,v,hx,74)
        s.put(160,73,v,'dark_oak_stairs[half=top,facing=east]')
        s.put(162,73,v,'dark_oak_stairs[half=top,facing=west]')
    for v in (-102,-91,-82):s.put(161,73,v,'lantern[hanging=true]')


def feiyun_back(s):
    """样002-2北抱厦。门窗在金柱缝，两山亦有支摘窗，檐下三面可绕。"""
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    # 北出一廊。已有中路阶面在两柱之间，留旧台阶。
    for a,b in ((173,181),(189,197)):
        s.flat(a,-89,b,-88,STONE,69)
    for x in (173,175,181,189,195,197):
        s.put(x,70,-89,PALE)
        s.f(x,71,-89,x,73,-89,RED)
        s.flat(x,-89,x,-87,hz,74)
    s.flat(173,-89,197,-89,hx,74)
    s.flat(173,-89,197,-88,SLATE,75)
    s.flat(172,-90,198,-90,SLAB,75)
    s.flat(173,-88,197,-88,SLAB,76)
    for d in (-1,1):
        wall=185+10*d
        eave=wall+2*d
        s.flat(eave,-88,wall+d,-78,STONE,69)
        s.flat(eave,-89,eave,-78,hz,74)
        s.flat(eave,-89,wall+d,-79,SLATE,75)
        s.flat(eave+d,-89,eave+d,-79,SLAB,75)
        for v in (-87,-79):
            s.put(eave,70,v,PALE)
            s.f(eave,71,v,eave,73,v,RED)
            s.flat(eave,v,wall,v,hx,74)
        # 侧窗两樘，补支摘窗上横披。前进与后座之间保留两侧门道。
        s.flat(wall,-86,wall,-80,BRICK,70)
        s.f(wall,71,-86,wall,73,-80,GLASS)
        s.flat(wall,-86,wall,-80,'brown_stained_glass_pane',74)
        s.f(wall,71,-83,wall,74,-83,FRAME)
        for v in (-85,-81):
            s.put(wall+d,73,v,'spruce_trapdoor[half=top,facing='+('west' if d<0 else 'east')+']')
        # 图上两次间通向中间北座，只在座背转出屏风，撤除原来两片额外隔断。
        s.f(185+4*d,70,-85,185+4*d,73,-81,'air')
        x=185+3*d
        s.f(x,70,-81,x,73,-81,'mangrove_planks')
        s.f(x,71,-81,x,72,-81,'red_terracotta')
        s.f(x,70,-80,x,73,-80,FRAME)
        s.flat(x,-81,x,-80,hz,74)
        s.flat(x,-80,185+2*d,-80,hx,73)
        s.put(185+2*d,72,-80,'red_terracotta')
    s.flat(183,-80,187,-80,'mangrove_planks',71)
    s.flat(183,-80,187,-80,'red_terracotta',72)
    s.flat(183,-80,187,-80,hx,73)
    # 一樘背屏与两短翼相接。墙身与板面的薄厚按半格近似。
    for x in (182,188):s.put(x,73,-81,'dark_oak_slab[type=top]')


def side_tang_doors(s):
    """样002-2 四得堂东西次间与梢间。后内柱线分方口和圆光，西室前后分入。"""
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    # 明间座前落地罩，短挂落从两端收。两侧方口各两格。
    s.flat(182,-122,188,-122,hx,74)
    for u in (176,177,180,181,189,192,194):
        s.f(u,70,-122,u,73,-122,FRAME)
        if u in (176,177):
            s.put(u,71,-122,'brown_stained_glass_pane')
            s.put(u,72,-122,'brown_stained_glass_pane')
    for u in (178,190):
        s.f(u,70,-122,u+1,73,-122,'air')
        s.flat(u,-122,u+1,-122,hx,74)
    # 圆光嵌在东次间方口的东边，台沿下低、上槛收两角，后面高低床。
    s.f(192,71,-122,194,72,-122,GLASS)
    for h in (70,73):
        s.put(193,h,-122,GLASS)
        for u in (192,194):
            s.put(u,h,-122,'spruce_stairs[half='+('top' if h==73 else 'bottom')+
                  ',facing='+('west' if u==192 else 'east')+']')
    s.flat(193,-123,194,-123,'spruce_slab[type=top]',71)
    # 右侧线在后部并无第二过口。高低床隔壁相靠，去除早稿从床侧穿入的后口。
    s.f(195,70,-123,195,74,-121,WOOD)
    s.flat(195,-125,195,-115,hz,74)
    s.f(195,71,-122,195,72,-121,'brown_stained_glass_pane')
    s.flat(195,-122,195,-121,'stripped_spruce_log[axis=z]',73)
    s.f(195,70,-120,195,73,-119,'air')
    # 真口之南另作假门。门板无过人孔，方窗与假门分开。
    s.f(195,70,-118,195,73,-116,FRAME)
    s.f(195,70,-117,195,73,-116,'spruce_planks')
    s.flat(195,-117,195,-116,hz,71)
    s.flat(195,-117,195,-116,hz,73)
    s.flat(196,-120,200,-120,hx,74)
    for u in (196,200):
        s.put(u,73,-120,'dark_oak_stairs[half=top,facing='+('west' if u==196 else 'east')+']')
    # 明间东缝补下裙板，折扇按既有过道收开。明间与西次间不架隔墙。
    for v in (-121,-120,-117,-116):
        s.put(188,70,v,'stripped_spruce_log')
        s.put(188,71,v,'spruce_planks')
        s.put(188,72,v,'brown_stained_glass_pane')
        s.put(188,73,v,'spruce_fence')
    # 西梢后段上格为假仙楼，只添上格和栏板，不置楼梯。前后方门分开。
    for v in (-123,-122,-119,-118):
        s.f(175,70,v,175,73,v,'air')
    s.flat(170,-125,174,-123,'spruce_slab[type=top]',73)
    s.flat(170,-122,174,-122,hx,73)
    for u in (171,173):
        s.put(u,74,-122,'spruce_fence')
        s.put(u,72,-122,'dark_oak_stairs[half=top,facing='+('east' if u==171 else 'west')+']')
    s.flat(175,-125,175,-116,hz,74)
    # 样002-2明间座前落地罩。留原两侧立柱和五格口，眉条接两头挂落。
    s.flat(184,-122,186,-122,'dark_oak_trapdoor[half=top,facing=north]',73)
    # 西梢窗下床与假仙楼间为飞罩。两肩向下收，中部通透，不落柱。
    for u,face in ((170,'west'),(174,'east')):
        s.put(u,73,-119,WOOD)
        s.put(u,72,-119,'dark_oak_stairs[half=top,facing='+face+']')
    s.flat(171,-119,173,-119,'dark_oak_slab[type=top]',73)


def xiumu_west_frames(s):
    """样002-12。秀木佳荫西廊，两横廊内缘之间十五跨，花架接入第七跨。"""
    # 从北横廊南枋至南横廊北枋。为保留花架的两根接柱，第七跨取六格，
    # 北六跨合二十二格，南八跨末两跨取三、五格，留出两条旧线并肩转向的踏面。横廊内的角跨均不重计。
    rows=(-175,-171,-167,-164,-160,-156,-153,-147,-143,-139,-135,-131,-127,-123,-120,-115)
    beam='dark_oak_log[axis=x]'
    # 只退本段旧六格排架。两侧通长顺枋、屋面和框口踏步均留原。
    for v in range(-171,-116,6):
        if v in rows:
            continue
        for u in (159,163):
            s.f(u,70,v,u,73,v,'air')
        s.f(160,73,v,162,74,v,'air')

    for index,v in enumerate(rows):
        for u,side in ((159,'west'),(163,'east')):
            # 南端东柱借复廊原柱，连同柱础、柱头保留。
            if not (u==163 and v==-115):
                s.put(u,70,v,STONE)
                s.f(u,71,v,u,72,v,RED)
                s.put(u,73,v,GREEN)
            s.put(160 if u==159 else 162,73,v,'dark_oak_stairs[half=top,facing='+side+']')
        s.flat(160,v,162,v,beam,74)
        # 沿用旧段十灯，分置在新横枋下。灯位仅为夜游安排。
        if index in (1,3,4,6,7,9,10,12,13,14):
            s.put(161,73,v,'lantern[hanging=true]')


def xiumu_porch(s):
    """样002-12。北檐是接两条边廊的横廊，前后明间相通。"""
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    cols=(169,175,181,189,195,201)
    # 檐廊留一列净空，内金柱缝朝南、北。南檐原额和两端的过廊各自独立。
    s.f(169,70,-177,201,74,-176,'air')
    s.flat(169,-177,201,-176,BRICK,69)
    for u in cols:
        s.put(u,70,-177,PALE)
        s.f(u,71,-177,u,74,-177,RED)
        s.flat(u,-177,u,-175,hz,75)
        s.f(u,70,-175,u,74,-175,RED)
    s.flat(169,-177,201,-177,hx,75)
    s.flat(169,-175,201,-175,hx,75)
    for v in (-175,-168):
        d=-1 if v==-175 else 1
        for a,b in zip(cols,cols[1:]):
            mid=(a+b)//2
            if mid==185:
                # 同图前、后两明间均有短扇画。收扇留出中路五格过口。
                for x in (182,188):
                    s.f(x,70,v,x,73,v,FRAME)
                    s.f(x,71,v,x,72,v,'brown_stained_glass_pane')
                    s.f(x,70,v-d,x,73,v-d,'spruce_trapdoor[open=true,facing='+
                        ('east' if x==182 else 'west')+']')
                s.f(183,70,v,187,73,v,'air')
                s.flat(183,v,187,v,'brown_stained_glass_pane',74)
            else:
                s.flat(a+1,v,b-1,v,BRICK,70)
                s.f(a+1,71,v,b-1,73,v,GLASS)
                s.f(mid,71,v,mid,73,v,FRAME)
                s.flat(a+1,v,b-1,v,hx,74)
                for x in (a+1,b-1):
                    s.put(x,73,v+d,'spruce_trapdoor[half=top,facing='+('north' if d<0 else 'south')+']')
    for u in (169,201):
        s.f(u,70,-174,u,74,-169,PLASTER)
        s.flat(u,-174,u,-169,BRICK,70)
    for x in (165,205):
        for v in (-175,-177):
            s.put(x,70,v,PALE)
            s.f(x,71,v,x,73,v,RED)
            s.put(x,74,v,hx)
        s.flat(x,-177,x,-175,hz,74)
    # 前后廊方向从图。书案靠东、短榻在西是从旧稿保留的示意，均不在后廊。
    couch(s,173,-172)
    desk(s,197,-171)


def feiyun_annex_windows(s):
    """套殿西山后方窗二扇，前支摘窗两樘。外间东侧一格玻璃对长床。"""
    # 西山两处框线，外侧各有支起的小扇。槛下为长床，床面不改。
    for v in (-68,-67):
        s.put(156,71,v,'stripped_spruce_log[axis=z]')
        s.put(155,73,v,'spruce_trapdoor[half=top,facing=east]')
        s.put(156,73,v,'spruce_fence')
    for v in (-73,-71):
        s.put(156,71,v,'stripped_spruce_log[axis=z]')
        s.put(156,74,v,'stripped_spruce_log[axis=z]')
    for v in (-68,-67):
        s.put(164,70,v,'stripped_spruce_log[axis=z]')
        s.put(164,73,v,'stripped_spruce_log[axis=z]')
    # 北檐大方窗无中竖梃。扇边、里间及栏杆罩仍用原有踏勘位置。
    s.flat(158,-75,162,-75,'stripped_spruce_log[axis=x]',70)
    s.flat(158,-75,162,-75,'stripped_spruce_log[axis=x]',74)


def west_route(s):
    # 飞云轩、四得堂、秀木佳荫、生秋庭。按样002-12，东西复廊止于四得堂。
    s.land(161,-249,213,-21)
    s.walk(161,-207,161,-81)
    s.walk(209,-207,209,-80)
    s.flat(183,-240,187,-38,STONE)
    for z,w,d,name in [(-70,33,15,'飛雲軒'),(-119,33,15,'四得堂'),
                       (-171,33,13,'秀木佳蔭'),(-224,23,15,'生秋庭')]:
        for q in (-1,1):
            if z==-171:
                s.walk(185+q*16,-176,185+q*24,-176,3)
            elif (z==-224 and q>0) or (z==-70 and q<0):
                s.walk(185+q*(w//2),z,185+q*24,z)
        s.room(185,z,w,d,5 if w>23 else 3,'s','garden','juan',h=7,furniture=False)
        plaque(s,185,74,z+d//2+1,name)
        if z==-224:
            couch(s,176,z-3)
            desk(s,192,z+1)
    # 北抱厦、静鉴阁的敞开上层，叠石踏步
    s.room(185,-83,21,9,3,'n','garden','juan',h=6,furniture=False,eave=1)
    s.f(183,70,-79,187,74,-77,'air')
    # 样002-2套殿中间九尺四寸，贴飞云轩山墙的四尺走道南折入书房。
    # 斜门桶三尺，按两格净宽、转一格处理，廊顶不截断西山第一根柱。
    s.flat(164,-76,169,-64,STONE,69)
    s.f(164,70,-76,168,74,-65,'air')
    s.flat(164,-76,168,-64,WOOD,75)
    s.flat(164,-76,168,-64,SLATE,76)
    # 样002-2、002-3。套殿西侧为狭院，东走廊南折，内外间各自用床。
    # 屋里西起157，东至163。北端大玻璃方窗，里间床进深四尺五寸。
    s.flat(157,-74,163,-66,'spruce_planks',69)
    s.f(157,70,-75,163,74,-75,WOOD)
    s.f(158,71,-75,162,73,-75,'light_gray_stained_glass')
    for u in (159,161):s.f(u,71,-75,u,73,-75,'stripped_spruce_log')
    s.flat(157,-74,163,-72,WOOD,70)
    s.flat(158,-74,162,-72,'gray_carpet',71)
    for u in (157,163):
        s.flat(u,-74,u,-72,'spruce_slab',71)
        s.put(u,71,-74,WOOD)
    # 里外间西山墙后设两玻璃方窗，前作两樘支摘窗。
    s.f(156,70,-74,156,74,-67,WOOD)
    for v in (-73,-71):
        s.f(156,71,v,156,73,v,'light_gray_stained_glass')
    for v in (-68,-67):
        s.f(156,72,v,156,73,v,GLASS)
        s.put(155,73,v,'spruce_slab[type=top]')
    # 六扇碧纱橱，贴样东侧开口，不居中。床前两格横道可至两侧。
    s.f(157,70,-69,163,74,-69,WOOD)
    for u in (158,160,163):
        s.f(u,71,-69,u,73,-69,'brown_stained_glass_pane')
    s.f(161,70,-69,162,73,-69,'air')
    # 外间沿西壁通长设床，深二尺九寸，玻璃小方窗对床。
    s.flat(157,-68,158,-66,WOOD,70)
    s.flat(157,-68,157,-66,'spruce_slab',71)
    s.flat(158,-68,158,-66,'light_gray_carpet',71)
    s.f(164,70,-75,164,74,-67,PLASTER)
    s.f(164,70,-69,164,74,-67,WOOD)
    s.f(164,71,-68,164,72,-67,'light_gray_stained_glass')
    # 南面栏杆罩，留三格空当。东廊南端折进小门，通东书房。
    s.flat(156,-66,164,-66,FRAME,74)
    for x in (156,164):s.f(x,70,-66,x,73,-66,FRAME)
    for x in (157,158,162,163):
        s.put(x,73,-66,'dark_oak_slab[type=top]')
        if x>160:s.put(x,70,-66,'dark_oak_fence')
        else:s.put(x,71,-66,'dark_oak_fence')
    # 斜门桶通飞云轩。正对玻璃小窗，向南错一格，净宽两格。
    s.flat(154,-65,164,-64,STONE,69)
    s.f(156,70,-65,164,73,-64,'air')
    s.flat(156,-65,164,-64,FRAME,74)
    s.f(165,70,-64,165,74,-64,PLASTER)
    # 南口取踏勘图横向窗线，保留中部三格接土院。宽度按游览通行推定。
    for u in (156,157,158,162,163,164):
        s.f(u,70,-64,u,73,-64,WOOD)
        if u in (157,158,162,163):
            s.f(u,71,-64,u,73,-64,GLASS)
    s.f(165,70,-69,168,73,-68,'air')
    s.f(167,70,-70,170,73,-69,'air')
    qin_annex(s)
    # 套殿北卷、前平台和东侧单坡披檐。平台宽度由里外间隔断推定。
    s.f(156,76,-70,164,82,-64,'air')
    s.flat(156,-70,164,-64,'polished_andesite',76)
    for u in (156,164):
        s.flat(u,-70,u,-64,BRICK,77)
    s.flat(156,-64,164,-64,BRICK,77)
    for u in (165,166,167,168):
        s.flat(u,-76,u,-64,SLATE,76+(u-165)//2)
    # 前进设座，北抱厦中另朝北设座与围屏。仅示意座向与八字转折。
    for v,q in ((-73,1),(-81,-1)):
        s.flat(183,v,187,v+2*q,WOOD,70)
        s.flat(184,v+q,186,v+2*q,'yellow_carpet',71)
        s.f(183,71,v,187,73,v,'mangrove_planks')
        for u in (182,188):
            s.f(u,70,v+q,u,73,v+q,WOOD)
            s.put(u,72,v+q,'red_terracotta')
    # 座两旁往后抱厦转身，勿把中央摆设当穿堂路。
    for u in (179,189):
        s.f(u,70,-79,u+2,73,-77,'air')
        s.flat(u,-79,u+2,-77,STONE,69)
    # 四得堂后内柱缝。中央落地罩与宝座床，东次间分方门、圆光窗。
    # 梢间后廊封入室内，座前两边留后廊的过道。
    for q in (-1,1):
        s.f(185+q*10,70,-126,185+q*10,74,-121,WOOD)
        s.f(185+q*10,70,-123,185+q*10,73,-122,'air')
        s.flat(185+q*3,-122,185+q*10,-122,FRAME,74)
        s.f(185+q*3,70,-122,185+q*3,74,-122,FRAME)
        s.put(185+q*2,73,-122,'dark_oak_stairs[half=top,facing='+('west' if q<0 else 'east')+']')
    s.f(178,70,-122,180,73,-122,'air')
    s.f(190,70,-122,191,73,-122,'air')
    for u in (178,180,189,192):
        s.f(u,70,-122,u,74,-122,FRAME)
    s.f(192,70,-122,194,73,-122,WOOD)
    s.f(192,71,-122,194,72,-122,GLASS)
    s.put(193,73,-122,GLASS)
    s.put(193,70,-122,GLASS)
    s.f(188,70,-121,188,74,-116,WOOD)
    s.f(188,72,-120,188,73,-117,'brown_stained_glass_pane')
    s.flat(183,-124,187,-123,WOOD,70)
    s.flat(184,-124,186,-123,'yellow_carpet',71)
    s.f(183,71,-125,187,73,-125,WOOD)
    s.flat(192,-125,194,-124,'spruce_planks',70)
    s.flat(193,-125,194,-124,'spruce_slab',71)
    feiyun_fit(s)
    side_tang(s)
    jingjian(s)
    feiyun_front(s)
    feiyun_double(s)
    feiyun_back(s)
    feiyun_annex_windows(s)
    side_tang_doors(s)
    xiumu_porch(s)
    xiumu_frame(s)
    s.wall(161,-237,210,-237,(185,))
    shengqiu_west_elbow(s)
    s.walk(209,-224,209,-204)
    s.room(168,-199,17,9,3,'e','garden')
    shengqiu_path(s)
    xiumu_west_frames(s)


def fangbi_west_rocks(s,x):
    """样002-12西边三组。贴西墙一组借图14遗石卧势与偏洞，不能给遗照定东西朝向。"""
    def bed(a,v,h,m):
        for i in range(h):
            stone=('tuff','andesite','stone','cobblestone','andesite')[(m+2*i)%5]
            if not i and m%4==0:stone='mossy_cobblestone'
            s.put(x+a,69+i,v,stone)
    # 左低、偏右有一孔，脚下不架空。向北回折，山脚截在过门口之前。
    for j,heights in enumerate(((0,0,1,2,2,1,0,0,1,0),(1,1,2,2,3,4,0,0,3,1),
                                (1,2,1,2,2,3,0,0,4,1),(0,1,0,1,1,1,0,0,1,0))):
        for i,h in enumerate(heights):
            bed(i-39,j-51,h,i+3*j)
    for i in (-34,-33,-32,-31):
        for j in (-50,-49):
            s.put(x+i,72,j,'andesite' if (i+j)%2 else 'stone')
    # 洞肩彼此错开。下垫散石，不把山孔砌成直线方门。
    s.put(x-33,71,-49,'stone_stairs[half=top,facing=west]')
    s.put(x-32,71,-50,'andesite_stairs[half=top,facing=east]')
    s.put(x-31,71,-48,'cobblestone_stairs[half=top,facing=north]')
    s.put(x-31,70,-48,'tuff')
    s.put(x-33,69,-49,'andesite_slab')
    s.put(x-34,69,-48,'cobblestone_slab')
    s.put(x-33,72,-48,'andesite_slab')
    for i,j in ((-38,-49),(-36,-50),(-35,-50),(-34,-49),(-31,-49),(-30,-49)):
        h=next(k for k in range(69,76)if s.b.get(s.x+x+i,k,s.z+j) in (None,'air'))
        s.put(x+i,h,j,'andesite_slab')
    for v,i,h in ((-54,-37,1),(-53,-37,2),(-53,-36,2),(-52,-36,3),(-51,-36,2),
                  (-47,-37,1),(-47,-38,2),(-46,-37,2),(-45,-37,1)):
        bed(i,v,h,i-v)
    s.put(x-37,69,-48,'andesite_slab')
    # 另两群错开，与西墙下偏洞之间各留素地。
    scholar_stones(s,x-25,-51,6,1)
    scholar_stones(s,x-26,-42,5,-1)
    for a,v,h in ((-25,-39,2),(-24,-39,3),(-24,-38,2),(-23,-38,2),(-22,-38,1),
                  (-27,-45,1),(-28,-45,2),(-29,-45,1)):
        bed(a,v,h,a+v)
    s.put(x-24,69,-37,'andesite_slab')
    s.put(x-23,69,-37,'cobblestone_slab')


def fangbi_veranda(s,x):
    """样002-12五间外加两端廊步。南檐数八柱，边廊接山面，不截去周围廊。"""
    cols=(-22,-19,-11,-4,4,11,19,22)
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    for q in (-1,1):
        v=-72+8*q
        # 外檐漏空矮栏和柱上短替。两侧廊步宽三格，栏止于明间。
        for a,b in zip(cols,cols[1:]):
            for i in range(a+1,b):
                if a!=-4:
                    s.put(x+i,70,v,'dark_oak_fence')
                s.put(x+i,75,v,'warped_planks')
            for u,face in ((a+1,'west'),(b-1,'east')):
                s.put(x+u,74,v,'dark_prismarine_stairs[half=top,facing='+face+']')
            if b-a>=7:
                s.put(x+(a+b)//2,75,v,'cyan_terracotta')
        # 两端原横廊穿入周廊一格，柱移至两廊相交处。仍可沿山面南北直通。
        a=x+22*q
        s.flat(a,-80,a,-64,hz,75)
        for z in (-77,-74,-70,-67):
            if z in (-74,-70):
                s.f(a-q,70,z,a-q,74,z,'air')
                s.flat(a,z,a+3*q,z,hx,74)
            s.put(a,70,z,PALE)
            s.f(a,71,z,a,74,z,RED)
            s.flat(a,z,a-3*q,z,hx,75)
            s.put(a,74,z,GREEN)
        for z in (-79,-78,-76,-75,-69,-68,-66,-65):
            s.put(a,70,z,'dark_oak_fence')
        # 南北登阶同甬路石边。书图能定收分，踏道宽度取整。
        z=v+2*q
        for i in (-6,-5,-4,4,5,6):s.put(x+i,69,z,'air')
        for i in (-3,3):s.put(x+i,69,z,PALE)
        for j in (-1,1):
            u=x+15*j
            s.flat(u,v-q,u,v-2*q,hz,75)
            s.put(u,74,v-q,'lantern[hanging=true]')
    # 绢本横榻在明间偏东。依旧图取小榻与矮凳轮廓，退到东次间让出南北中路。
    s.flat(x+6,-74,x+9,-73,'dark_oak_planks',70)
    s.flat(x+6,-74,x+9,-74,'spruce_trapdoor[half=bottom,open=true,facing=south]',71)
    for a in (6,9):s.put(x+a,71,-73,'dark_oak_slab')
    s.flat(x+7,-73,x+8,-73,'yellow_carpet',71)
    for u in (-8,-6):s.put(x+u,70,-72,'spruce_slab')


def fangbi_bamboo(s,x):
    """样002-12厅前西侧叠石。依芳碧丛歌，在甬路两旁分簇，竹下点花。"""
    # 靠西墙三组错动，避开北侧厅阶和东西向横道。
    fangbi_west_rocks(s,x)
    rng=Random(180302)
    centers=[(-34,-54),(-29,-47),(-16,-53),(-12,-50),(-15,-44),(-9,-43),
             (-13,-39),(-23,-36),(-8,-37),(-26,-39),(9,-54),(12,-50),
             (17,-48),(8,-46),(20,-43),(14,-40),(11,-36),(25,-51),(30,-46),(28,-38)]
    for i,(u,v) in enumerate(centers):
        height=6+(i*3)%5
        for j,(a,c) in enumerate([(0,0),(1,-1),(-1,-1),(2,1),(-1,2)]):
            X=x+u+a
            Z=v+c
            if s.b.get(s.x+X,69,s.z+Z) not in (None,'air'):continue
            top=68+height-rng.randrange(3)
            s.put(X,68,Z,'grass_block')
            for y in range(69,top+1):
                mat=('bamboo[age=1,leaves=large,stage=1]' if y==top else
                     'bamboo[age=1,leaves=small]' if y>=top-2 else 'bamboo[age=1]')
                s.put(X,y,Z,mat)
        X=x+u-2
        if s.b.get(s.x+X,69,s.z+v) in (None,'air'):
            s.put(X,68,v,'grass_block')
            s.put(X,69,v,('fern','oxeye_daisy','azure_bluet','flowering_azalea')[i%4])


def fangbi_interior(s,x):
    """样002-12，芳碧丛五间带周围廊。以夏日敞厅表现，不封闭两翼游廊。"""
    cols=(-19,-11,-4,4,11,19)
    # 里槽柱与外檐各留三格柱跨，向外游廊处仍从中间穿过。
    for q in (-1,1):
        z=-72+5*q
        s.flat(x-19,z,x+19,z,'dark_oak_log[axis=x]',75)
        s.flat(x-19,z,x+19,z,'warped_planks',74)
        for u in cols:
            a=x+u
            s.put(a,70,z,PALE)
            s.f(a,71,z,a,74,z,RED)
            s.flat(a,-80,a,-64,'spruce_log[axis=z]',76)
            s.flat(a-1,z,a+1,z,GREEN,74)
        for left,right in zip(cols,cols[1:]):
            # 夏季向柱边折收，留下通往南竹院、北花园的视廊。
            for u in (left+1,right-1):
                s.f(x+u,70,z,x+u,71,z,'mangrove_planks')
                s.f(x+u,72,z,x+u,73,z,'dark_oak_fence')
            s.flat(x+left+1,z,x+right-1,z,'dark_oak_fence',73)
        a=x+19*q
        s.flat(a,-77,a,-67,'dark_oak_log[axis=z]',75)
        s.flat(a,-77,a,-67,GREEN,74)
        for j in (-1,1):
            v=-72+4*j
            s.f(a,70,v,a,73,v,FRAME)
            s.flat(a,v,a,v-j,WOOD,70)
            s.f(a,71,v-j,a,73,v-j,'dark_oak_fence')
        for u in (11,19):
            s.flat(x+u*q,-76,x+u*q,-68,'dark_oak_log[axis=z]',75)
    # 《芳碧丛》诗注有阅折批章、传膳。分置两梢，各自保留来往的空地。
    for a in (-17,-13):
        s.f(x+a,70,-76,x+a,70,-75,FRAME)
    s.flat(x-16,-76,x-14,-76,'dark_oak_slab[type=top]',70)
    for u in range(-16,-13):
        s.put(x+u,70,-75,'dark_oak_stairs[facing=north,half=top]')
    s.flat(x-16,-75,x-15,-75,'white_carpet',71)
    s.put(x-14,71,-75,'black_carpet')
    s.put(x-16,71,-76,'birch_slab')
    s.put(x-15,71,-76,'spruce_slab')
    for u in (-16,-15,-14):
        s.put(x+u,70,-74,'spruce_stairs[facing=south]')
        s.put(x+u,70,-73,'dark_oak_trapdoor[facing=south,open=true,half=bottom]')
    # 暂置膳桌与一张窄几，用浅色薄板表现托盘，器类不作确指。
    s.flat(x+13,-70,x+16,-69,WOOD,70)
    for u in (14,15):
        s.put(x+u,70,-70,'dark_oak_stairs[facing=south,half=top]')
    s.put(x+15,71,-69,'flower_pot')
    s.flat(x+13,-69,x+14,-69,'birch_pressure_plate',71)
    s.put(x+14,71,-70,'white_carpet')
    s.flat(x+13,-76,x+16,-76,'spruce_planks',70)
    s.flat(x+14,-76,x+15,-76,'birch_slab',71)
    s.put(x+15,70,-71,'spruce_stairs[facing=north]')


def baohe_display(s,x):
    """样002-14-3按甬路两端分置。石盆不用铁釜，石碣不虚刻题文。"""
    for q in (-1,1):
        censer(s,x+q*23,-140,69)
        u=x+q*5
        for z in (-126,-88):
            # 石盆的足、槽底、四周石唇。向上翻的四片石阶留出盆心。
            s.flat(u-1,z-1,u+1,z+1,'polished_andesite')
            s.put(u,69,z,'chiseled_stone_bricks')
            for i in (-1,1):
                for j in (-1,1):
                    s.put(u+i,69,z+j,'polished_andesite_stairs[half=top,facing='+('west' if i==1 else 'east')+']')
            s.put(u,70,z,'polished_diorite_slab')
            for dx,dz,face in ((-1,0,'west'),(1,0,'east'),(0,-1,'north'),(0,1,'south')):
                s.put(u+dx,69,z+dz,'polished_andesite')
                s.put(u+dx,70,z+dz,'polished_diorite_stairs[facing='+face+']')
            for i in (-1,1):
                for j in (-1,1):
                    s.put(u+i,70,z+j,PALE)
    # 铜瓶在西，矮石座上收足鼓腹，窄颈盘口。
    a=x-12
    s.flat(a-1,-127,a+1,-125,STONE)
    s.put(a,69,-126,'chiseled_stone_bricks')
    s.put(a,70,-126,'waxed_weathered_copper')
    s.put(a,71,-126,'prismarine_wall')
    s.put(a,72,-126,'waxed_weathered_cut_copper_slab')
    for q in (-1,1):
        s.put(a+q,70,-126,'waxed_weathered_cut_copper_stairs[facing='+('east' if q<0 else 'west')+']')
    # 东晷，晷面向南高起，表针用深色细杆。
    a=x+12
    s.flat(a-1,-127,a+1,-125,STONE)
    s.flat(a-1,-126,a+1,-126,'chiseled_stone_bricks',69)
    for j in range(-1,2):
        s.put(a+j,70,-127,'polished_diorite_slab')
        s.put(a+j,70,-126,'polished_diorite_stairs[facing=south]')
        s.put(a+j,70,-125,PALE)
        s.put(a+j,71,-125,'polished_diorite_slab')
    s.put(a,70,-126,PALE)
    s.put(a,71,-126,'chain[axis=y]')
    # 石碣长边东西向，素面留白。
    s.flat(x-29,-124,x-25,-124,STONE,69)
    s.flat(x-28,-124,x-26,-124,PALE,70)
    s.flat(x-28,-124,x-26,-124,'polished_diorite_slab',71)


def baohe_rocks(s,x):
    """道咸样002-12，西部错置，东部三处石圈。图上的点石转为叠石、矮峰和花丛。"""
    def get(a,h,b):
        return s.b.get(s.x+x+a,h,s.z+b)
    def free(a,h,b):
        return get(a,h,b) in (None,'air')
    def turf(a,b,m='grass_block'):
        s.put(x+a,68,b,m)
    def low(a,b,k):
        if not free(a,69,b):
            return
        # 西廊留两格。临廊与西南角用半高低脚，免将石后两面兜成死穴。
        if a<=-38:return
        if a<=-30 and b>=-108:
            s.put(x+a,69,b,'andesite_slab' if k%2 else 'stone_slab')
            return
        base=('andesite','stone','tuff','cobblestone','mossy_cobblestone')[k%5]
        if k%4==1:
            s.put(x+a,69,b,'andesite_slab')
        else:
            s.put(x+a,69,b,base)
            if k%4==2:
                s.put(x+a,70,b,'mossy_cobblestone_slab')
    def bed(a,b,w,d,k):
        # 四边取错落小石，不围同心圆。圈内留地，花色集中在坡脚。
        r=Random(k)
        for u in range(-w-1,w+2):
            for v in range(-d-1,d+2):
                p,z=a+u,b+v
                # 西峰近抱厦让出通向前阶的缺口。日晷南侧可绕行。
                if (-16<=p<=-13 and -131<=z<=-126) or (10<=p<=13 and -124<=z<=-116):continue
                val=((u+v*.24)/w)**2+((v-.12*u)/d)**2
                if val>1.38 or not free(p,69,z):continue
                if .72<val<1.2 and r.randrange(8):
                    low(p,z,r.randrange(30))
                elif val<.86:
                    turf(p,z,'moss_block' if r.randrange(3) else 'grass_block')
                    if r.randrange(6)==0:
                        s.put(x+p,69,z,r.choice(('azalea','flowering_azalea','fern','oxeye_daisy')))
    def peak(a,b,profile,q=1,turn=False):
        # 逐层切出瘦腰、穿眼与挑峰。在同一层前后错一格，避免平片。
        profiles=(
            ('12345','01345','01345','0134','01234','2345','245','234','23','3'),
            ('012345','12345','1245','124','1234','012','01'),
            ('12345','012345','0234','0123','123','13'),
            ('01234','1234','234','34'))
        for k,line in enumerate(profiles[profile]):
            for letter in line:
                i=int(letter)
                u,v=(i-2)*q,0
                shape=[(u,v)]
                if k<2 or (i+k)%4==0:shape.append((u,-1))
                if k==0 or (i-k)%5==0:shape.append((u,1))
                for da,db in shape:
                    if turn:da,db=db,da
                    mat=('andesite','stone','stone','tuff','andesite','diorite','stone')[(a+da+db*2+k)%7]
                    px,pz=x+a+da,b+db
                    s.put(px,69+k,pz,mat)
        u=(int(line[-1])-2)*q
        s.put(x+a+(0 if turn else u),70+k,b+(u if turn else 0),'andesite_slab')

    # 西侧两处主石分开，石碣在两松以北，内侧依山缀花。
    for a,b,w,d in ((-26,-141,5,3),(-36,-125,2,2),(-20,-123,7,5),
                     (-23,-104,8,4),(-10,-111,3,2),(-34,-96,2,2),
                     (-25,-89,5,2),(-34,-84,3,2)):
        bed(a,b,w,d,a*b)
    peak(-28,-142,3,-1)
    peak(-19,-123,0,-1)
    peak(-24,-120,3)
    peak(-21,-106,2,1,True)
    peak(-26,-103,1,-1)
    peak(-11,-111,3)
    peak(-32,-84,3)
    # 样002-12临路西南还有一组小点石，在南对松的西北，不能并入西南一带坡脚。
    def shoulder(a,b,n):
        # 取同一层里穿插的片状湖石。台面与探出的石尖各错半格，根部入土。
        dx,dz=((1,0),(0,1),(-1,0),(0,-1))[n%4]
        def piece(i,j,h,m):
            p,z=a+i*dx-j*dz,b+i*dz+j*dx
            if free(p,h,z):
                s.put(x+p,h,z,m)
        piece(0,0,69,'tuff')
        piece(1,0,69,'andesite')
        piece(-1,0,69,'mossy_cobblestone_slab' if n%3==0 else 'stone_slab')
        piece(0,1,69,'andesite_slab')
        if n%3:
            piece(1,-1,69,'stone')
            piece(2,0,69,'andesite_stairs[facing='+('west','north','east','south')[n%4]+']')
            piece(0,0,70,'stone' if n%3==1 else 'andesite_slab')
            piece(1,0,70,'andesite_slab')
    shoulder(-11,-94,2)
    # 书图西峰下的层石与凌霄花。六角轮廓只借作根际六点，不立高架或亭。
    for i,(u,v) in enumerate(((-19,-127),(-17,-126),(-17,-124),(-19,-123),(-21,-124),(-21,-126))):
        if free(u,69,v):
            turf(u,v,'rooted_dirt')
            if i not in (0,5):
                s.put(x+u,69,v,'flowering_azalea' if i%2 else 'azalea')
    # 藤干顺石脊翻到明面，空出峰腰穿眼，花与叶均取小簇。
    for u,v,h in ((-18,-125,69),(-18,-125,70),(-18,-124,70),(-18,-124,71),
                  (-18,-124,72),(-18,-123,72),(-18,-122,72),(-18,-122,73),
                  (-18,-122,74),(-19,-122,74),(-19,-122,75),(-19,-122,76)):
        if free(u,h,v):
            s.put(x+u,h,v,'mangrove_roots')
    for u,v,h in ((-19,-125,70),(-18,-125,71),(-17,-124,71),(-17,-124,72),
                  (-17,-122,73),(-18,-121,73),(-17,-122,74),
                  (-20,-122,74),(-20,-122,76),(-20,-122,77),
                  (-19,-122,77),(-18,-122,76)):
        if free(u,h,v):
            mat='azalea' if (u+h)%3==0 else 'flowering_azalea'
            s.put(x+u,h,v,mat+'_leaves[persistent=true]')

    # 样002-12东三围。北围偏东，中围横阔，南围收腰而南北分作两头。圈内小点另收。
    for a,b,w,d in ((26,-142,4,2),(18,-86,5,2),(31,-89,3,2),(34,-83,2,2)):
        bed(a,b,w,d,a*b)
    peak(25,-134,1,1,True)
    peak(30,-135,3)
    peak(21,-119,2)
    peak(16,-121,3,-1,True)
    peak(25,-117,1,-1,True)
    peak(22,-110,0)
    peak(29,-104,3,-1)
    peak(14,-104,3,-1,True)
    peak(22,-97,2,-1)
    peak(19,-86,3)
    for a,b,n in (
            (21,-137,1),(30,-134,3),(31,-130,1),(25,-127,2),(18,-128,4),
            (16,-133,0),(20,-131,9),(25,-131,6),
            (21,-124,2),(27,-122,4),(29,-118,2),(24,-115,4),(14,-115,2),
            (10,-118,0),(12,-123,4),(16,-119,3),(20,-121,0),
            (20,-110,4),(27,-109,2),(16,-107,3),(22,-106,0),(23,-102,6),
            (30,-104,2),(13,-104,0),(21,-99,3),(24,-97,2),
            (-27,-104,2),(-20,-102,4),(-24,-102,3),(-24,-122,4),(-25,-121,2)):
        shoulder(a,b,n)
    # 南围北头、甬路西侧孤石在两向均可见。沿原孔肩续出半层石舌。
    for u,v,h,f in ((20,-111,71,'south'),(21,-111,73,'south'),(22,-111,74,'south'),
                    (24,-111,74,'south'),(23,-111,76,'south'),(22,-111,77,'south'),
                    (23,-109,71,'north'),(24,-109,72,'north'),(23,-109,74,'north'),
                    (24,-109,76,'north'),(21,-109,72,'north'),
                    (-10,-110,71,'north'),(-10,-112,71,'south'),
                    (-9,-110,70,'north'),(-12,-112,70,'south')):
        if free(u,h,v):
            s.put(x+u,h,v,'andesite_stairs[facing='+f+',half='+('top' if h in (71,74) else 'bottom')+']')
    # 疏断的矮石脚接各丛。与两侧出路有别，绝不把图上连线做成均高石墙。
    for a,b,n in ((18,-136,3),(17,-131,9),(21,-127,0),(28,-128,6),
                  (28,-137,4),(31,-132,0),(25,-124,0),(17,-123,0),
                  (11,-121,3),(12,-116,0),(18,-114,6),(26,-116,3),
                  (29,-120,3),(18,-109,6),(26,-110,0),(29,-107,9),
                  (17,-101,5),(18,-99,1),(27,-100,3),(26,-98,3),
                  (25,-107,3),(-23,-118,3),(-20,-118,6),(-26,-106,2)):
        shoulder(a,b,n)
    # 尖脚小石间留松土。只在石腹内栽花，不连作整圈矮篱。
    for u,v in ((19,-135),(20,-134),(27,-130),(24,-129),(18,-117),
                (19,-117),(23,-120),(24,-121),(21,-107),(17,-104),
                (18,-103),(25,-100),(24,-100),(-23,-101),(-22,-101)):
        if free(u,69,v):
            turf(u,v,'moss_block')
            s.put(x+u,69,v,'flowering_azalea' if u%3 else 'fern')
    baohe_grove(s,x)


def baohe_grove(s,x):
    """样002-14-3树签取位。松分层横出，玉兰多上举，梨从石肩旁出。"""
    def get(a,h,b):
        return s.b.get(s.x+x+a,h,s.z+b)
    def tree(a,b,h,kind,arms):
        # 叶簇留出边廊檐沟。短枝从分杈处分段伸出，不以叶片连干。
        pine=kind=='松'
        log='spruce_log' if pine else 'dark_oak_log'
        s.put(x+a,68,b,'rooted_dirt')
        s.f(x+a,69,b,x+a,h-1,b,log)
        def link(u,y,v,U,Y,V):
            s.b.branch(s.x+x+a+u,y,s.z+b+v,s.x+x+a+U,Y,s.z+b+V,log)
        for i,(u,d,v) in enumerate(arms+((0,0,0),)):
            y=h+d
            j,k=round(u*.47),round(v*.47)
            rise=1 if pine else 2
            link(0,y-rise-1,0,j,y-rise,k)
            link(j,y-rise,k,u,y,v)
            # 叶团间留天光，松梢为扁展的不等片，梨冠略圆。
            for r in range(-3,4):
                for t in range(-3,4):
                    m=a+u+r
                    n=b+v+t
                    if abs(m)>37 or not -147<=n<=-84:continue
                    if abs(m)<=12 and n<=-135:continue
                    edge=r*r+t*t
                    if pine:
                        edge-=.35*(r*r if abs(u)>abs(v) else t*t)
                    width=(6.3 if i%2 else 5.2) if pine else (5 if kind=='梨' else 3.6)
                    if edge>width:continue
                    leaf='spruce' if pine else ('flowering_azalea' if (r==t==0 or (r+t+i)%5==0) else 'birch')
                    lower=y-1 if 2<=edge<=4.4 and (i+r-t)%3==0 else y
                    for jh in range(lower,y+(2 if edge<3.4 or not pine else 1)):
                        if get(m,jh,n) in (None,'air'):
                            s.put(x+m,jh,n,leaf+'_leaves[persistent=true]')
                    if not pine and (r==t==0 or edge==1 and (i+t+r)%4==0):
                        if get(m,y+2,n) in (None,'air') and 'leaves' in str(get(m,y+1,n)):
                            s.put(x+m,y+2,n,'white_carpet')
    # 沿东廊的松签在梨树以北。南两松退在盆列北侧，中间为甬路。
    tree(-35,-121,81,'松',((4,-5,-1),(1,-4,-4),(2,-2,2),(-1,-1,1)))
    tree(-26,-117,80,'松',((-3,-4,-1),(3,-3,2),(1,-1,-3)))
    tree(10,-133,80,'松',((-3,-4,1),(4,-3,1),(1,-1,3)))
    tree(32,-142,79,'松',((2,-4,2),(-4,-3,1),(-1,-2,-2)))
    tree(35,-113,81,'松',((-4,-5,-1),(-1,-3,4),(1,-2,-3),(-3,-1,0)))
    tree(-12,-96,80,'松',((-4,-4,1),(3,-3,1),(0,-2,-3)))
    tree(12,-96,81,'松',((3,-5,1),(-3,-4,-1),(0,-2,3),(2,-1,-1)))
    tree(29,-87,78,'松',((-4,-3,-1),(2,-2,1),(-1,-1,-3)))
    tree(-33,-130,77,'梨',((-3,-2,-1),(1,-2,3),(3,-1,-1)))
    tree(32,-96,78,'梨',((3,-3,-1),(-1,-2,-3),(-3,-1,1)))
    tree(-32,-117,77,'玉兰',((2,-2,1),(-2,-1,2),(0,-1,-2)))
    # 北围玉兰较签点西让一格，保留原图两笔石脚的前后关系。
    tree(23,-131,80,'玉兰',((2,-2,2),(-2,-2,-1),(0,-1,3)))
    tree(16,-105,79,'玉兰',((1,-3,-3),(3,-2,0),(-1,-1,2)))


def baohe_soil(s,x):
    """甬路与石盆的接地。泥土、石隙青苔与盆台边线据庭院复原图意会。"""
    def get(a,h,b):
        return s.b.get(s.x+x+a,h,s.z+b)
    rocks=('tuff','andesite','stone','cobblestone','mossy_cobblestone')
    for a in range(-39,40):
        for b in range(-148,-81):
            if (abs(a)<=12 and b<=-136) or (abs(a)<=23 and b>=-82):continue
            if abs(a)<=2 or get(a,68,b) not in (None,'grass_block'):continue
            code=(a*7+3*b+a*b)%11
            i=get(a,69,b)
            if i not in (None,'air') and i not in rocks:continue
            if i in rocks or any(get(a+da,69,b+dz) in rocks for da,dz in ((-1,0),(0,1),(1,0),(0,-1))):
                mat='moss_block' if code<7 else 'rooted_dirt'
            elif any(get(a+da,69,b+dz) in ('spruce_log','dark_oak_log')
                     for da,dz in ((-1,0),(0,1),(1,0),(0,-1),(-1,1),(1,-1))):
                mat='podzol' if code%2 else 'rooted_dirt'
            elif abs(a)>=38 and code<3:
                mat='moss_block'
            else:
                # 图47明路外的大片土庭，保留阶沿、四周廊脚和树下苔地。
                mat='coarse_dirt'
            s.put(x+a,68,b,mat)
    # 盆口内收，基足四角让出半层。盆外散水齐平，不缩减甬路宽度。
    for q in (-1,1):
        for b in (-126,-88):
            for i in (-1,0,1):
                for j in (-2,2):
                    s.put(x+q*5+i,68,b+j,'andesite' if i else STONE)
                    s.put(x+q*5+j,68,b+i,'andesite' if i else STONE)


def baohe_garden(s):
    """样002-12定晚期庭石、散厅。样002-14-3补甬路与庭陈。"""
    x=255
    # 甬路中铺浅砖，两边窄石子带。保留两端原台阶和院中明路。
    flagging(s,x-1,-135,x+1,-83,68,STONE,'polished_andesite',3)
    for q in (-1,1):
        s.flat(x+3*q,-135,x+3*q,-83,'grass_block')
        s.flat(x+7*q,-89,x+7*q,-87,'grass_block')
        for a in (5,11):
            s.flat(x+q*a,-125,x+q*(a+2),-121,'grass_block')
        s.flat(x+2*q,-135,x+2*q,-83,'gravel')
        for v in range(-135,-82,4):
            s.put(x+2*q,68,v,'andesite')
    for v in (-135,-84):
        s.flat(x-4,v,x+4,v+1,'polished_andesite')
        s.flat(x-2,v,x+2,v+1,STONE)
    baohe_display(s,x)
    baohe_rocks(s,x)
    baohe_soil(s,x)
    fangbi_interior(s,x)
    fangbi_veranda(s,x)
    path_stones(s,x,-61,-34)
    fangbi_bamboo(s,x)


def baohe_rooms(s,x,z):
    """样002-17。南为正面，东西次间从各自板壁南部的真门进入。"""
    cols=(-32,-26,-17,-11,-5,5,11,17,26,32)
    major(s,x,z+19,11,7,3,8,2,'porch',columns=(-11,-5,5,11))
    major(s,x,z,32,12,9,10,2,'hall','保和太和',cols,portico=0)
    def f(a,y,v,c,h,w,m=WOOD):
        s.f(x+a,y,z+v,x+c,h,z+w,m)
    def row(a,v,c,w,y,m):
        f(a,y,v,c,y,w,m)
    def aperture(a,v,c,w,top=75):
        f(a,71,v,c,top,w,'air')
        row(a,v,c,w,top+1,FRAME)
    def sashrow(a,c,v,sill,head,posts):
        f(a,sill,v,c,head,v,GLASS)
        for k in posts:
            f(k,sill,v,k,head,v,WOOD)
        for y in (sill-1,head+1):
            row(a,v,c,v,y,FRAME)
    # 抱厦北缘与大殿相接，收去重入室内的檐瓦和挑头。
    f(-14,76,9,14,79,11,'air')
    # 门窗随外柱网，次间中间两樘，两翼各一。后檐东梢间单做方窗。
    for v in (-12,12):
        for i,j in zip(cols,cols[1:]):
            a,c=i+1,j-1
            f(a,71,v,c,78,v,'mangrove_planks')
            if i>=11 or j<=-11:
                if v==-12 and j==32:
                    sashrow(28,30,v,73,75,())
                else:
                    sashrow(a,c,v,73,76,((a+c)//2,) if j-i>6 else ())
                    row(a,v,c,v,74,'mangrove_planks')
            elif i==-5 or v>0:
                # 当中隔扇四扇，南面两小间各两扇，靠框折收。
                for k in (a,c):
                    for d in range(2 if i==-5 else 1):
                        t=v+(1 if v<0 else -1)*d
                        f(k,71,t,k,72,t,'mangrove_planks')
                        f(k,73,t,k,75,t,GLASS)
                        row(k,t,k,t,76,FRAME)
                aperture(a+1,v,c-1,v)
            for u in (i,j):
                f(u,71,v,u,77,v,RED)
                row(u,v,u,v,71,PALE)
            row(a,v,c,v,78,'warped_planks')
    # 抱厦敞口，保持三路入殿。北面平台下的廊随地坪降两级。
    row(-2,13,2,27,70,'polished_andesite')
    # 样002-12：殿前廊从敞抱厦两边通院廊，山墙外的侧廊北折至平台游廊。
    # 不在次间加穿山门。院廊高出庭地一级，前廊与抱厦再升一级。
    for q in (-1,1):
        u=35*q
        f(33*q,69,-15,u,70,15,PALE)
        row(33*q,-14,34*q,14,70,'polished_andesite')
        for d,start in ((1,12),(-1,5)):
            v=15*d
            f(q*start,69,v,u,70,13*d,PALE)
            row(q*start,13*d,34*q,14*d,70,'polished_andesite')
            first=11 if v>0 else 6
            row(q*first,v,u,v,79,GREEN)
            row(q*first,v,u,v,80,FRAME)
            for i in (11,17,26,32):
                f(q*i,71,v,q*i,78,v,RED)
                row(q*i,v,q*i,v,71,PALE)
                row(q*i,v,q*i,12*d,79,'dark_oak_log[axis=z]')
            edge=16 if v>0 else -16
            row((15 if v>0 else 6)*q,edge,u,edge,80,SLAB)
        row(u,-15,u,15,79,GREEN)
        row(u,-15,u,15,80,FRAME)
        row(36*q,-15,36*q,15,80,SLAB)
        for v in (-15,-12,-7,-2,3,8,12,15):
            f(u,71,v,u,78,v,RED)
            row(u,v,u,v,71,PALE)
            row(u,v,32*q,v,79,'dark_oak_log[axis=x]')
        # 两端落到既有院廊，下穿廊檐，留中间两格并行。
        f(36*q,69,12,39*q,69,15,BRICK)
        row(36*q,12,37*q,15,70,PALE)
        side='east' if q<0 else 'west'
        row(38*q,13,38*q,14,70,'polished_diorite_stairs[facing='+side+']')
        for v in (12,15):
            row(38*q,v,38*q,v,70,PALE)
            row(35*q,v,40*q,v,74,'dark_oak_log[axis=x]')
            row(35*q,v,38*q,v,75,SLATE)
        row(u,13,38*q,14,75,SLATE)
        row(u,13,39*q,14,76,SLAB)
    row(-6,14,6,15,69,PALE)
    row(-4,-15,4,-15,69,BRICK)
    row(-3,-14,3,-14,70,'polished_diorite_stairs[facing=south]')
    # 横枋之上素板闭合，不将明间天花照搬自勤政殿。
    row(-31,-11,31,11,80,'spruce_planks')
    for u in cols[1:-1]:
        row(u,-11,u,11,80,'dark_oak_log[axis=z]')
    for u in (-11,11):
        f(u,71,-11,u,79,11)
        aperture(u,4,u,6)
        for v in (3,7):
            f(u,71,v,u,76,v,FRAME)
    # 北夹道独立，背屏后不开中门。隔子与门沿板墙分列。
    f(-10,71,-8,10,79,-8)
    for q in (-1,1):
        f(q*3,72,-8,q*10,76,-8,'bookshelf')
        aperture(q*6,-8,q*7,-8)
        for i in (5,8):
            f(q*i,71,-8,q*i,76,-8,FRAME)
    # 八字屏风与三面出陛，按平面居中退到夹道前。南缘止于殿中线稍南。
    row(-4,-7,4,1,71,WOOD)
    row(-3,-6,3,0,72,'red_carpet')
    row(-1,2,1,2,71,'dark_oak_stairs[facing=north]')
    f(-3,72,-6,3,76,-6,'red_terracotta')
    for u in (-3,-1,1,3):
        f(u,72,-6,u,76,-6,'mangrove_planks')
    row(-3,-6,3,-6,76,FRAME)
    for q in (-1,1):
        side='east' if q<0 else 'west'
        row(q*5,-2,q*5,-1,71,'dark_oak_stairs[facing='+side+']')
        f(q*3,72,-5,q*4,75,-5,'red_terracotta')
        f(q*4,72,-4,q*4,75,-4,FRAME)
        row(q*3,-5,q*4,-5,76,FRAME)
        f(q,72,-5,q,74,-5,WOOD)
        row(q,-4,q,-3,73,'dark_oak_slab')
        row(q*2,-5,q*2,-5,74,'dark_oak_stairs[half=top,facing='+side+']')
    row(-1,-5,1,-5,75,'dark_oak_slab')
    f(0,72,-5,0,74,-5,'yellow_terracotta')
    row(-1,-4,1,-3,72,'yellow_wool')
    row(-1,-2,1,-2,72,'dark_oak_slab')
    # 坐床均以各处的平面轮廓落位，三面围子随朝向转。高低床分两层写。
    def seat(a,v,c,w,back,mat='light_blue_carpet',y=71):
        row(a,v,c,w,y,WOOD)
        row(a,v,c,w,y+1,mat)
        if back in 'ns':
            k=v if back=='n' else w
            row(a,k,c,k,y+1,'spruce_planks')
            for u in (a,c):
                row(u,v,u,w,y+1,'dark_oak_slab')
        else:
            u=a if back=='w' else c
            row(u,v,u,w,y+1,'spruce_planks')
            for k in (v,w):
                row(a,k,c,k,y+1,'dark_oak_slab')
    # 西次间。由南端花门罩折入。高低床北侧拐两道真门才进后书房。
    f(-17,71,1,-17,79,11)
    aperture(-17,8,-17,10)
    for v in (7,11):
        f(-17,71,v,-17,77,v,FRAME)
        k=8 if v==7 else 10
        side='north' if v==7 else 'south'
        row(-17,k,-17,k,75,'mangrove_planks')
        row(-17,k,-17,k,74,'dark_oak_stairs[half=top,facing='+side+']')
    f(-26,71,1,-26,79,11)
    aperture(-26,2,-26,4)
    f(-31,71,1,-12,79,1)
    aperture(-30,1,-28,1)
    sashrow(-23,-20,1,73,76,())
    seat(-24,2,-19,4,'n','yellow_carpet')
    row(-31,6,-27,11,71,WOOD)
    row(-31,6,-27,8,72,'light_gray_carpet')
    seat(-31,9,-27,11,'s','light_blue_carpet',72)
    for u in (-31,-12):
        f(u,71,-11,u,76,0,'bookshelf')
        # 先满铺格身。分段与隔墙边挺由 baohe_panels 同时落位。
        for y in (71,74,77):
            row(u,-11,u,0,y,WOOD)
    seat(-26,-8,-22,-6,'n')
    # 样002-17 两床斜角相接，北床南缘退一格，不让两床共用一排。
    seat(-21,-10,-17,-9,'n','gray_carpet')
    seat(-17,-2,-13,0,'s','yellow_carpet')
    f(-17,72,-2,-17,73,0,FRAME)
    # 东次间南半通高，东壁、南窗及楼梯前各一床。
    seat(29,2,31,9,'e','yellow_carpet')
    # 南窗下一席前有短隔，东侧开口。以木框转出，签字不清处不补门名。
    f(12,71,7,17,76,7)
    sashrow(13,16,7,73,75,())
    f(17,71,8,17,76,11)
    aperture(17,8,17,10)
    seat(12,8,14,11,'w')
    seat(13,-1,16,0,'n','gray_carpet')
    # 东北仙楼下，西为楼梯，东为寝宫，中间两面宝座床。仅以素栏收楼口。
    row(12,-11,31,-2,76,'spruce_planks')
    row(12,-2,31,-2,77,RAIL)
    f(12,71,-2,31,75,-2)
    f(17,71,-11,17,75,-3)
    f(26,71,-11,26,75,-3)
    f(12,71,-8,31,75,-8)
    # 样002-17。由北到南分别是北间真门、床侧曲口、梯脚真门。中口与南口之间止住隔墙。
    for v in (-11,-7,-4):
        aperture(17,v,17,v+1,74)
    aperture(26,-6,26,-5,74)
    aperture(14,-8,16,-8,74)
    seat(12,-7,13,-6,'w')
    # 飞罩悬而不落，两小门分通左右。床后槛窗和北面落地罩。
    for u in (18,24):
        aperture(u,-2,u+1,-2,74)
    aperture(20,-2,23,-2,74)
    for u in (20,23):
        side='west' if u==20 else 'east'
        row(u,-2,u,-2,74,'mangrove_planks')
        row(u,-2,u,-2,73,'dark_oak_stairs[half=top,facing='+side+']')
        f(u,71,-8,u,75,-8,FRAME)
    sashrow(20,23,-5,73,74,())
    f(20,71,-5,23,71,-5)
    aperture(21,-8,22,-8,74)
    seat(20,-7,23,-6,'s')
    seat(20,-4,23,-3,'n','yellow_carpet')
    # 寝宫方窗前设落地罩床。两窗在同一南北轴。
    sashrow(28,30,-2,73,75,())
    aperture(28,-8,30,-8,74)
    seat(27,-11,31,-9,'n')
    # 图30及图26。梯东端有独立小门。第一段向西，末级向北出楼口，是依墙界与净高所取的走法。
    f(12,71,-5,16,75,-5)
    row(12,-5,16,-5,75,'dark_oak_log[axis=x]')
    row(12,-4,14,-3,76,'air')
    row(13,-5,15,-5,77,RAIL)
    row(15,-4,15,-3,77,RAIL)
    for i in range(5):
        u=16-i
        if i:
            f(u,71,-4,u,70+i,-3,WOOD)
        row(u,-4,u,-3,71+i,'spruce_stairs[facing=west]')
    s.put(x+12,75,z-4,WOOD)
    s.put(x+12,76,z-4,'spruce_stairs[facing=north]')


def baohe_threshold_timbers(s,x,z):
    """样002-17三间敞口、002-12楼前平台。梁端挑出、托木及梯帮为按既有高程的推配。"""
    def at(u,h,v):
        return s.b.get(s.x+x+u,h,s.z+z+v) or 'air'
    def put(u,h,v,m):
        s.put(x+u,h,z+v,m)
    hz='dark_oak_log[axis=z]'
    for q,face in ((-1,'east'),(1,'west')):
        # 抱厦后三间分别落在四道柱线上。沿进深接殿柱，不把侧跨隔扇上部封死。
        for u in (5*q,11*q):
            if at(u,78,13) in (hz,GREEN) and at(u,77,12)==RED and at(u,77,13)=='air':
                put(u,77,13,hz)
                if at(u,76,13)=='air':
                    put(u,76,13,'dark_oak_stairs[half=top,facing=north]')
                if at(u,77,14)=='air':
                    put(u,77,14,hz if abs(u)==11 else 'dark_oak_stairs[half=top,facing=north]')
        # 两端跨的短画在跨中，南北各一处窗记。按一樘连槛处理，不在窗心另立整格实柱。
        a=4*q
        for v in (-42,-21):
            for h in (71,72):
                if at(a,h,v)==WOOD and at(a,h,v-1)==at(a,h,v+1)==GLASS:
                    put(a,h,v,GLASS)
        # 平台上沿不动。下沿按三跨柱头和跨中梁头出挑，承起两边外伸的石条。
        u=q*5
        for v in range(-47,-13):
            if at(u,77,v)!='smooth_quartz':
                continue
            if v in (-47,-36,-26,-15,-42,-31,-20):
                beam=at(q*4,75,v)
                if beam in ('dark_oak_log[axis=x]','spruce_log[axis=x]') and at(u,75,v)=='air':
                    put(u,75,v,beam)
                    put(u,76,v,hz)
                    if beam.startswith('dark_oak') and at(u,74,v)=='air':
                        put(u,74,v,'dark_oak_stairs[half=top,facing='+face+']')
            elif at(u,76,v)=='air':
                put(u,76,v,'spruce_slab[type=top]')
        # 殿后两金柱前续一格承托，不侵下层登殿的石阶和上层栏口。
        if at(u,77,-14)=='smooth_quartz' and at(u,77,-13)=='air' and at(u,77,-12)==RED:
            put(u,77,-13,hz)
            if at(u,76,-13)=='air':
                put(u,76,-13,'dark_oak_stairs[half=top,facing=south]')
    # 东尽间只让两列踏步对准楼板梯井。西侧原踏步下的斜木保留，上沿作梯帮。
    if at(29,71,-60)==FRAME and at(29,72,-60)=='air':
        put(29,72,-60,FRAME)
        put(29,73,-60,'dark_oak_slab')
    for j in range(1,8):
        v=-60+j
        h=70+j
        if at(29,h,v)=='spruce_stairs[facing=south]' and at(29,h-1,v).startswith('dark_oak_stairs'):
            put(29,h,v,'dark_oak_planks')
            if h<76 and at(29,h+1,v)=='air':
                put(29,h+1,v,'dark_oak_stairs[facing=south]')


def baohe_porch_fit(s,x,z):
    """样002-12前廊西折、三间抱厦。样002-14-3中路两端石磴，保留中间的直踏步。"""
    def get(u,h,v):
        return s.b.get(s.x+x+u,h,s.z+z+v) or 'air'
    def put(u,h,v,m):
        s.put(x+u,h,z+v,m)
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    # 西折共柱之间，北条断三格，补枋向东接原有低廊。西侧复廊的外柱不动。
    if get(-44,74,12)==hz and get(-40,74,12)==hx and all(
            get(u,74,12)=='air' for u in (-43,-42,-41)):
        s.flat(x-43,z+12,x-41,z+12,hx,74)
        for u,face in ((-43,'west'),(-41,'east')):
            if get(u,73,12)=='air':
                put(u,73,12,'dark_oak_stairs[half=top,facing='+face+']')
    for q,face in ((-1,'west'),(1,'east')):
        # 高廊折枋沿木长走纹，保留柱头断面。
        for a in range(13,35):
            if get(q*a,80,15)==FRAME:
                put(q*a,80,15,hx)
        for v in (13,14):
            if get(q*35,80,v)==FRAME:
                put(q*35,80,v,hz)
        # 外挑一格的瓦口在角柱斜上接成直角，不向下侵入低廊。
        if (get(q*36,80,15)==get(q*35,80,16)==SLAB and
                get(q*36,80,16)=='air'):
            put(q*36,80,16,SLAB)
        # 两山较檐柱内退一格。补墙脚下沿枋，在两道原抬梁处断开，留出灯和门额。
        u=q*10
        for v in range(14,26):
            if v in (16,21):
                continue  # 留给两道横梁
            if get(u,79,v)==PLASTER and get(u,78,v)=='air':
                put(u,78,v,hz)
        for v in (16,21,25):
            if (get(u,78,v) in (hz,'spruce_log[axis=x]') and
                    get(q*11,77,v)==hz and get(u,77,v)=='air'):
                put(u,77,v,'dark_oak_stairs[half=top,facing='+face+']')
        # 台明上口与下部石身分读，廊上四柱仍用原础，中央两级不动。
        for v in range(16,28):
            if get(q*12,69,v)==get(q*12,70,v)==PALE:
                put(q*12,69,v,'polished_andesite')
        for u in range(4,12):
            if get(q*u,69,27)==get(q*u,70,27)==PALE:
                put(q*u,69,27,'polished_andesite')
        # 图27甬路两头画叠石，图12散厅南亦见收分。只做两肩低石，留五格踏面。
        for v,approach in ((29,1),(83,-1),(103,1)):
            if (get(q*3,69,v)!=PALE or get(q*4,69,v)!='air'
                    or not get(q*2,69,v).startswith(PALE+'_stairs')):
                continue
            put(q*3,69,v,'andesite' if q<0 else 'stone')
            if get(q*4,68,v) in ('air','grass_block','coarse_dirt',BRICK):
                put(q*4,69,v,'stone_slab' if q<0 else 'andesite_slab')
            if (get(q*3,69,v+approach)=='air' and
                    get(q*3,68,v+approach) in ('polished_andesite','granite')):
                put(q*3,69,v+approach,'andesite_slab' if (q<0)==(v==83) else 'stone_slab')


def baohe_garden_walks(s,x,z,shared):
    """样002-12。抱厦两旁前廊降至院廊，临园一列各十六跨。西边保留原复廊共柱。"""
    def get(a,h,v):
        return s.b.get(s.x+x+a,h,s.z+v) or 'air'

    def put(a,h,v,m):
        s.put(x+a,h,v,m)

    def pier(a,v,on):
        for h,m in enumerate(('smooth_stone',RED,RED,GREEN),70):
            put(a,h,v,m if on else 'air')
        posts=getattr(s.b,'_timber_posts',None)
        if posts is not None:
            key=(s.x+x+a,69,s.z+v)
            if on:
                posts.add(key)
            else:
                posts.discard(key)

    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    # 原位校验。只抽换本院廊生成的间柱和横木。西侧外排在另一道廊之后搭入。
    old=(-149,-144,-138,-132,-126,-120,-114,-108,-102,-96,-90,-84,-78)
    # 图12分段独立量，两折端落在实际横廊枋下。靠芳碧丛不塞交叉口。
    west=(-150,-146,-141,-137,-132,-127,-123,-118,-113,-108,-102,-97,-92,-87,-83,-78,-74)
    east=(-150,-146,-142,-137,-132,-127,-122,-117,-113,-107,-101,-96,-91,-87,-83,-79,-74)
    for q,axes in ((-1,west),(1,east)):
        u=40*q
        if not all(get(u,71,v)==RED and get(u,70,v)=='smooth_stone'
                   and get(42*q,73,v)=='lantern[hanging=true]' for v in old):
            continue
        if not all(get(u,h,v)=='air' for v in (-153,)+axes if v not in old for h in range(70,74)):
            continue
        # 旧横梁在梁下挂灯。数量沿用，随重排的柱缝挪到新梁，不增加光源。
        for v in old:
            if v not in axes:
                pier(u,v,False)
                for a in (41*q,42*q):
                    put(a,73,v,'air')
                    put(a,74,v,'air')
            if q<0:
                # 复廊西列借邻廊的原柱。仅收去重复穿插、且确为本次外加的柱。
                if v not in shared and v!=-144 and shared:
                    pier(-44,v,False)
                put(-43,73,v,'air')
                put(-43,74,v,'air')
        if q<0 and shared:
            for v in (-150,-76):
                if v not in shared and get(-44,71,v)=='air':
                    pier(-44,v,True)
        tip='east' if q<0 else 'west'
        for i,v in enumerate(axes):
            pier(u,v,True)
            for a in (41*q,42*q):
                put(a,74,v,hx)
            put(41*q,73,v,'dark_oak_stairs[half=top,facing='+tip+']')
            if q<0:
                put(-43,74,v,hx)
                put(-43,73,v,'dark_oak_stairs[half=top,facing=west]')
            put(42*q,73,v,'air' if i in (3,7,11,16) else 'lantern[hanging=true]')
            if i:
                put(u,73,v-1,'dark_oak_stairs[half=top,facing=south]')
            if i<16:
                put(u,73,v+1,'dark_oak_stairs[half=top,facing=north]')
            if 0<i<16:
                put(u,74,v,hz)
        # 两端廊交接。北端殿前檐在高台上，短廊下行一级，原两格并行。
        pier(u,-153,True)
        for v in (-153,-150):
            # 低廊檩、瓦止在高柱侧，不横穿上半截柱身。
            if (get(35*q,74,v),get(35*q,75,v),get(35*q,76,v))==(hx,SLATE,RED):
                for h in (74,75):
                    put(35*q,h,v,RED)
            put(39*q,73,v,'dark_oak_stairs[half=top,facing='+('east' if q>0 else 'west')+']')
            for a in range(36,40):
                put(a*q,74,v,hx)
        for v in (-152,-151):
            put(u,74,v,hz)
        # 抱厦左右高低两道枋相接。短替止于柱旁，檐下仍保持全敞。
        for a,v,side in ((11,16,'north'),(11,25,'south'),(35,11,'south'),(35,-11,'north')):
            y=76 if a==11 else 78
            if get(a*q,y,z+v)=='air':
                put(a*q,y,z+v,'dark_prismarine_stairs[half=top,facing='+side+']')
        for a,b in ((11,17),(17,26),(26,32)):
            for j,side in ((a+1,'west'),(b-1,'east')):
                if get(j*q,78,z+15)=='air':
                    if q<0:
                        side='west' if side=='east' else 'east'
                    put(j*q,78,z+15,'dark_prismarine_stairs[half=top,facing='+side+']')

    baohe_south_returns(s,x)
    baohe_east_outlines(s,x)

    # 图12东北隅有横石独立于三圈以北。只托起既有低脚，留鼎后通道和松根。
    if get(26,69,-144)!='tuff' or get(32,69,-142)!='spruce_log':
        return
    rocks=('stone','andesite','tuff','mossy_cobblestone','cobblestone')
    def chip(a,v,h,mat):
        if get(a,h,v)=='air' and get(a,h-1,v) in rocks+('rooted_dirt','moss_block','grass_block','coarse_dirt'):
            put(a,h,v,mat)
    for v,row in ((-145,((25,1),(26,1),(27,2),(28,1))),
                  (-144,((24,1),(26,2),(28,3),(29,2),(30,1))),
                  (-143,((23,1),(24,1),(25,2),(27,2),(28,1),(29,1))),
                  (-142,((27,1),(28,1)))):
        for a,n in row:
            for j in range(n):
                chip(a,v,69+j,rocks[(a+v+j)%5])
            chip(a,v,69+n,'stone_slab' if (a+v)%2 else 'andesite_slab')


def baohe_south_returns(s,x):
    """样002-12。由芳碧丛两山回接院廊，各三跨。西边邻廊与东边墙脚均保留。"""
    def at(u,h,v):
        return s.b.get(s.x+x+u,h,s.z+v) or 'air'

    def put(u,h,v,m):
        s.put(x+u,h,v,m)

    def posts(u,on):
        for v in (-74,-70):
            for h,m in enumerate(('smooth_stone',RED,RED,GREEN),70):
                put(u,h,v,m if on else 'air')
            placed=getattr(s.b,'_timber_posts',None)
            if placed is not None:
                key=(s.x+x+u,69,s.z+v)
                if on:
                    placed.add(key)
                else:
                    placed.discard(key)
        for v,m in ((-73,'dark_oak_stairs[facing=north,half=top]'),
                    (-72,'lantern[hanging=true]'),(-71,'dark_oak_stairs[facing=south,half=top]')):
            put(u,73,v,m if on else 'air')
            put(u,74,v,FRAME+'[axis=z]' if on else 'air')

    for q,old in ((-1,(26,32,37)),(1,(26,31,37))):
        # 两道横刻对应两对间柱，山面与纵廊交柱不移。仅替换原廊生成的柱架。
        if not all(at(q*i,71,v)==RED and at(q*i,70,v)=='smooth_stone'
                   and at(q*i,73,-72)=='lantern[hanging=true]' for i in old for v in (-74,-70)):
            continue
        if not all(at(q*i,h,v)=='air' for i in (28,34) for v in range(-74,-69) for h in range(70,74)):
            continue
        for i in old:
            posts(i*q,False)
        for i in (28,34):
            posts(i*q,True)
            for v in (-74,-70):
                for j,face in ((-1,'east'),(1,'west')):
                    put(i*q+j,73,v,'dark_oak_stairs[half=top,facing='+face+']')
        # 角上原来少半段穿枋。南排仍落在原廊尽头，不在岔口重立一柱。
        if at(q*40,74,-71)=='air':
            put(q*40,74,-71,FRAME+'[axis=z]')
        if at(q*40,73,-71)=='air':
            put(q*40,73,-71,'dark_oak_stairs[facing=south,half=top]')


def fangbi_wall_gate(s,x):
    """样002-12。敞厅前庭西墙的垂花门朝东，隔墙正对西路山脚。"""
    # 墙线 x-43，门心在西山外沿以南。两侧留檐下，墙到门柱即收。
    wall=x-43
    z=-42
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    def wing(a,v):
        s.f(a,69,v,a,70,v,BRICK)
        s.f(a,71,v,a,73,v,PLASTER)
        s.put(a,74,v,SLATE)
        s.put(a,75,v,SLAB)
    for v in range(-49,-45):
        wing(wall,v)
    for v in range(-38,-32):
        wing(wall,v)
    # 接南排房前原铺地向西错两格，门前原五格路面不缩。
    for a,v in ((wall-1,-33),(wall-2,-33),(wall-2,-32),(wall-2,-31)):
        wing(a,v)
    # 地平无另高起实据。两道门线偏东，后枋顺墙，里扇收在框内侧。
    s.flat(wall-1,z-3,wall+5,z+3,BRICK)
    s.flat(wall-1,z-2,wall+5,z+2,'polished_andesite')
    s.flat(wall,z-2,wall,z+2,STONE)
    for a in (wall,wall+4):
        s.flat(a,z-3,a,z+3,hz,74)
        for v in (z-3,z+3):
            s.put(a,69,v,PALE)
            s.f(a,70,v,a,73,v,RED)
    for q in (-1,1):
        v=z+3*q
        s.flat(wall-1,v,wall+6,v,hx,74)
        s.flat(wall+1,v,wall+3,v,hx,73)
        s.put(wall+5,73,v,'dark_oak_stairs[half=top,facing=west]')
        s.f(wall+6,72,v,wall+6,73,v,RED)
        s.put(wall+6,71,v,'dark_prismarine_slab[type=top]')
        side='north' if q>0 else 'south'
        for j in (0,1):
            s.f(wall+j,69,z+q*2,wall+j,72,z+q*2,'dark_oak_trapdoor[open=true,facing='+side+']')
        s.put(wall,73,z+q*2,'mangrove_planks')
        s.put(wall+4,73,z+q*2,'dark_oak_stairs[half=top,facing='+side+']')
    for a in (wall-1,wall+2,wall+6):
        s.flat(a,z-3,a,z+3,hz,75)
    s.flat(wall,z-1,wall,z+1,hz,73)
    # 按一间小门推灰瓦卷棚，垂头在东，未据平面添门额、花饰或灯。
    for j in range(-4,5):
        a=wall+2+j
        h=(78,78,77,76,75)[abs(j)]
        if abs(j)<4:
            s.flat(a,z-3,a,z+3,hx if j==0 else WOOD,75)
        if h>76:
            s.flat(a,z-3,a,z+3,SLATE,h-1)
        for v in (z-3,z+3):
            if h>76:
                s.f(a,76,v,a,h-1,v,PLASTER)
                s.put(a,h-1,v,hx)
        s.flat(a,z-4,a,z+4,SLATE,h)
        if abs(j) in (0,2,3):
            s.flat(a,z-4,a,z+4,SLAB,h+1)
        elif abs(j)==4:
            s.flat(a,z-4,a,z+4,'deepslate_tile_stairs[facing='+('west' if j>0 else 'east')+']',h+1)


def fangbi_turn(s,x):
    """研究复原图40、53。西门东行到厅阶中线北折。让开原石，仅侧移压住路口的竹丛。"""
    def at(a,h,v):
        return s.b.get(s.x+x+a,h,s.z+v) or 'air'
    # 三处叠石与早版两处简峰的石隙在不同位置，各从现有石脚间穿过。
    late=at(-29,69,-42) in ('stone','andesite','tuff','mossy_cobblestone','cobblestone')
    turns=((-38,-42),(-33,-42),(-33,-46),(-20,-46),(-20,-42),(-3,-42)) if late else (
           (-38,-42),(-32,-42),(-32,-48),(-14,-48),(-14,-42),(-3,-42))
    mid=set()
    for (a,b),(c,e) in zip(turns,turns[1:]):
        mid.update((u,v) for u in range(min(a,c),max(a,c)+1) for v in range(min(b,e),max(b,e)+1))
    paved={(a+i,b+j) for a,b in mid for i in (-1,0,1) for j in (-1,0,1) if a+i>=-37}
    for a,v in sorted(paved):
        mat=at(a,69,v)
        if mat.startswith('bamboo[') or mat in ('oxeye_daisy','azure_bluet','fern','flowering_azalea'):
            # 整根随移，不截留半枝。相邻空地才接收。
            for n in range(1,6):
                found=False
                for i in range(-n,n+1):
                    j=n-abs(i)
                    for b in (v-j,v+j):
                        u=a+i
                        if (u,b) in paved or u>=-3 or u<=-37:continue
                        if at(u,68,b) not in ('air','grass_block'):continue
                        if any(at(u,h,b)!='air' for h in range(69,80)):continue
                        s.put(x+u,68,b,'grass_block')
                        for h in range(69,80):
                            part=at(a,h,v)
                            if h>69 and not part.startswith('bamboo['):break
                            s.put(x+u,h,b,part)
                            s.put(x+a,h,v,'air')
                        found=True
                        break
                    if found:break
                if found:break
        if at(a,69,v)!='air':continue
        if at(a,68,v) not in ('air','grass_block','granite','polished_granite'):continue
        m=(STONE if (a+v)%3 else 'polished_andesite') if (a,v) in mid else ('gravel' if (a-v)%4 else 'andesite')
        s.put(x+a,68,v,m)


def baohe_inner_stones(s,x,ring):
    """东三围里面另有点石。只在轮廓内收土色，保留所有原有石脚、树根及甬路。"""
    def at(a,h,v):
        return s.b.get(s.x+x+a,h,s.z+v) or 'air'
    # 原样线内与线外有别。用低苔面表示可栽地，未定何花，不造池水和连续高沿。
    for v in range(min(p[1] for p in ring)+1,max(p[1] for p in ring)):
        cuts=sorted(a+(v-b)*(c-a)/(e-b) for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]) if min(b,e)<=v<max(b,e))
        for lo,hi in zip(cuts[::2],cuts[1::2]):
            for a in range(int(lo)+1,int(hi)+1):
                if a<hi and at(a,68,v)=='coarse_dirt' and at(a,69,v)=='air':
                    s.put(x+a,68,v,'moss_block' if (a-v)%4 else 'rooted_dirt')


def baohe_east_outlines(s,x):
    """样002-12。取三围的细线，连过置石间的空处。齐地压脚，局部有低石，不挖水池。"""
    # 北围扁圆、中围横展、南围腰窄。沿既有石足取整，朝晷外通路不抬起。
    outlines=(
        ((15,-134),(16,-136),(19,-138),(21,-139),(24,-140),(27,-139),
         (29,-137),(32,-135),(30,-133),(29,-131),(27,-130),(24,-129),
         (21,-129),(18,-130),(16,-132)),
        ((10,-123),(12,-124),(15,-125),(18,-126),(22,-126),(26,-124),
         (30,-122),(31,-119),(29,-118),(26,-116),(23,-115),(18,-114),
         (14,-116),(12,-117),(9,-119)),
        ((14,-107),(17,-108),(19,-110),(22,-111),(26,-109),(29,-108),
         (30,-107),(29,-104),(26,-102),(26,-100),(24,-98),(20,-98),
         (17,-99),(15,-101),(15,-104)))
    knees={(16,-136),(28,-130),(14,-125),(31,-119),(22,-115),(17,-108),(28,-108),(26,-101)}
    for ring in outlines:
        for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
            steps=max(abs(c-a),abs(e-b))
            for i in range(steps):
                u,v=round(a+(c-a)*i/steps),round(b+(e-b)*i/steps)
                p=s.x+x+u
                if s.b.get(p,69,s.z+v) not in ('air',None):
                    continue
                if s.b.get(p,68,s.z+v) not in (None,'moss_block','grass_block','coarse_dirt','rooted_dirt'):
                    continue
                s.put(x+u,68,v,('andesite','tuff','mossy_cobblestone','andesite')[(u+v)%4])
                if (u,v) in knees:
                    s.put(x+u,69,v,'stone_slab' if u%2 else 'andesite_slab')
        baohe_inner_stones(s,x,ring)
    # 北、中、南三围中八处小记。现有峰石已压到的四处不重复竖石。
    for a,v in ((23,-136),(20,-133),(20,-122),(22,-101)):
        for i,j in ((0,0),(-1,0),(1,0),(0,1)):
            if s.b.get(s.x+x+a+i,69,s.z+v+j) not in (None,'air'):continue
            m='tuff' if not i and not j else ('stone_slab' if i<0 else 'andesite_slab')
            s.put(x+a+i,69,v+j,m)


def baohe_screen_doors(s,x,z):
    """样002-17。明间板壁两真门在地平背宽以内，隔子分列在外。"""
    for q in (-1,1):
        # 座屏、地平、后檐四扇及北夹道原位。隔子转移到门框外侧。
        for i in range(1,11):
            u=x+q*i
            if i in (2,3):
                s.put(u,71,z-8,'dark_oak_stairs[facing=south]')
                s.f(u,72,z-8,u,75,z-8,'air')
                s.put(u,76,z-8,FRAME+'[axis=x]')
            elif i in (1,4,10):
                s.f(u,71,z-8,u,76,z-8,'stripped_dark_oak_log')
            else:
                for h,m in enumerate((WOOD,'bookshelf','bookshelf',WOOD,'bookshelf','spruce_planks'),71):
                    s.put(u,h,z-8,m)
            s.put(u,77,z-7,'dark_oak_slab[type=top]' if 5<=i<=9 else
                  (FRAME if i in (1,4,10) else 'air'))
        # 背角一格收为踏步，以免从两翼绕入时必须跳上地平。只为行走，非另据图增设踏跺。
        side='east' if q<0 else 'west'
        s.put(x+4*q,71,z-7,'dark_oak_stairs[facing='+side+']')
        # 背门向夹道两边收，推定一樘一扇。高差用一步承接，不另起台面。
        for i in (4,5):
            s.f(x+q*i,71,z-9,x+q*i,75,z-9,'dark_oak_trapdoor[open=true,facing=north]')
        s.flat(x+q,z-8,x+10*q,z-8,FRAME+'[axis=x]',77)


def baohe_joinery(s,x,z):
    """保和太和殿与富春楼。z 为正殿中线。按平面辨门、窗，折收方向及上下分格推配。"""
    def leaf(u,v,h,side,height):
        # 竖起薄片，裙板靠下，格眼向上。四扇每边收两片，两扇每边收一片。
        cut=h+(2 if height==5 else 1)
        m='[facing='+side+',open=true]'
        s.f(x+u,h,z+v,x+u,cut-1,z+v,'dark_oak_trapdoor'+m)
        s.f(x+u,cut,z+v,x+u,h+height-1,z+v,'oak_trapdoor'+m)
    # 西次间两道纵墙真门，照暖阁北门取贴边收扇。扇向及花眼推配，原平槛、门顶均留。
    for u,v in ((-11,4),(-26,2)):
        leaf(u,v,71,'south',4)
        leaf(u,v+2,71,'north',4)
    for q in (-1,1):
        face='west' if q>0 else 'east'
        # 样002-17。前檐二、四、二扇，后檐只有当中四扇。旧实方收边改为贴框薄扇。
        for v in (-12,-11,11,12):
            leaf(4*q,v,71,face,5)
        leaf(6*q,12,71,'east' if q>0 else 'west',5)
        leaf(10*q,12,71,face,5)
        # 样002-12。平台下三跨，中跨向天井各开一门，南北跨留窗点。
        a=x+4*q
        for v in (-47,-26):
            s.flat(a,z+v+1,a,z+v+10,'mangrove_planks',70)
            s.f(a,71,z+v+1,a,72,z+v+10,GLASS)
            s.flat(a,z+v+2,a,z+v+9,'dark_oak_log[axis=z]',73)
            for i in (1,5,10):
                s.f(a,71,z+v+i,a,72,z+v+i,WOOD)
        for v in (-35,-27):
            s.f(a,70,z+v,a,72,z+v,'stripped_mangrove_log')
        s.flat(a,z-34,a,z-28,'dark_oak_log[axis=z]',73)
        for u in (3,4):
            leaf(u*q,-34,70,'south',3)
            leaf(u*q,-28,70,'north',3)
        # 既有三道踏面向南接两道，正对门心。沿庭仍可绕行。
        side='west' if q>0 else 'east'
        s.flat(a+q,z-30,a+q,z-29,'stone_brick_stairs[facing='+side+']',69)
        # 廊接楼，北雀替原来横切下层檐柱。前后挑台的西侧望柱原被末次补栏覆盖。
        s.put(a,73,z-48,'red_terracotta')
        for v in (-65,-47):
            for i in (4,11,18,25,32):
                s.put(x+q*i,78,z+v,GREEN)
        # 楼北明间分扇，南面保留通台净口。上下开窗随两翼柱间，竖梃到底。
        for h in (70,78):
            for v in (-62,-61):
                leaf(q*3,v,h,face,4)
            for v in (-62,-51):
                for j in range(4):
                    u=x+q*(7*j+7)
                    s.f(u,h+1,z+v,u,h+4,z+v,'mangrove_planks')
                    s.f(u+q,h+1,z+v,u+q,h+3,z+v,GLASS)
                    s.put(u+q,h+4,z+v,'mangrove_fence')
        # 早图仅参照南面上层的横带与上亮，七间尺度及格心纹样不移植。
        for j in range(4):
            for i in (5,6,8,9,10):
                u=x+q*(7*j+i)
                s.put(u,81,z-51,'dark_oak_trapdoor[facing=south,half=bottom]')
                s.put(u,82,z-51,GLASS)
    baohe_screen_doors(s,x,z)


def baohe_flank_stones(s,x):
    """样002-12。三个小石组只在图示原低石脚内叠片，不接成围墙。"""
    def stack(a,b,shape):
        for i,(v,n,cap) in enumerate(shape):
            u=x+a+i
            w=b+v
            for k in range(n+1):
                # 留原树干、花丛、石和土。遇空隙外的异物，止于该层。
                old=s.b.get(s.x+u,69+k,s.z+w)
                if old in ('tuff','stone','andesite','cobblestone','mossy_cobblestone'):
                    continue
                if old not in (None,'air'):
                    break
                mat=('stone','andesite','tuff')[(i+k)%3] if k<n else cap
                s.put(u,69+k,w,mat)
    low='andesite_slab'
    edge='stone_slab'
    # 西峰和西廊之间的横石，西南独石，东南小石。按既有南北庭宽分别配准。
    stack(-37,-125,((0,0,edge),(0,1,low),(-1,1,edge),(-1,1,low),(0,1,edge),(0,0,low)))
    stack(-27,-89,((0,0,low),(-1,1,edge),(0,1,low),(0,2,edge),(-1,2,low),(-1,1,edge)))
    stack(29,-89,((0,0,low),(0,1,edge),(0,2,low),(1,1,low),(0,0,edge)))


def baohe_panels(s,x,z):
    """样002-17。书格的额枋、围子及花罩均顺已定板壁添设。"""
    def put(u,h,v,m):
        s.put(x+u,h,z+v,m)
    def beam(u,v,U,V,y):
        s.flat(x+u,z+v,x+U,z+V,'dark_oak_log[axis='+('z' if u==U else 'x')+']',y)
    def jamb(u,v,y):
        s.f(x+u,71,z+v,x+u,y,z+v,'stripped_dark_oak_log')
    def scroll(u,v,y,d):
        put(u,y,v,'dark_oak_stairs[half=top,facing='+d+']')
    # 北壁两扇真门。书格上枋朝明间出挑，门后内廊不收窄。
    for q in (-1,1):
        beam(q*2,-8,q*10,-8,77)
        for a in (3,4,9,10):
            put(q*a,74,-8,WOOD)
            put(q*a,76,-8,'spruce_planks')
            put(q*a,75,-8,'bookshelf')
            put(q*a,77,-7,'dark_oak_slab[type=top]')
        for a in (5,8):
            jamb(q*a,-8,76)
            put(q*a,77,-7,FRAME)
        # 屏扇上楣及曲折的座屏边框，无据不加供器或题字。
        put(q*4,76,-4,'dark_oak_slab')
        put(q*3,77,-6,'dark_oak_slab')
        put(q*2,76,-5,'dark_oak_slab[type=top]')
    beam(-2,-6,2,-6,77)
    # 样002-17。两壁各四格，南端边挺嵌入隔墙，格上小檐止于墙前，不伸进北门。
    for a,d in ((-31,1),(-12,-1)):
        for t in (-11,-8,-5,-2):
            jamb(a,t,76)
            put(a+d,77,t,FRAME)
            for k in (1,2):
                put(a+d,77,t+k,'dark_oak_slab[type=top]')
        jamb(a,1,76)
        beam(a,-11,a,1,77)
    # 图30。明间西真门以南另见短框。薄挺靠实墙，南脚与槛窗留隙。框高与挑头推配。
    for t in (8,10):
        for h in range(71,74):
            put(-12,h,t,'spruce_trapdoor[open=true,facing=west]')
        put(-12,74,t,'dark_oak_stairs[half=top,facing=east]')
    put(-12,71,9,'dark_oak_trapdoor[open=true,facing=west]')
    beam(-12,8,-12,10,75)
    # 西书房另两道短框，东南床西侧贴边一段，另一段横在暖阁北门以北。只取框位，未作陈设名。
    beam(-17,-2,-17,0,75)
    for t in (-2,0):
        jamb(-17,t,74)
    for t in (-2,0):
        put(-18,75,t,'dark_oak_slab[type=top]')
    # 真门的框、门扇和进门后独立的短框不合并。短框向北退两格，与东南床西侧一段等长。
    for a,face in ((-30,'east'),(-28,'west')):
        for h in (71,72,73):
            put(a,h,-1,'dark_oak_fence')
        put(a,74,-1,FRAME)
        put(a,74,0,'dark_oak_stairs[half=top,facing=north]')
        for h in range(71,75):
            put(a,h,1,('dark_oak' if h<73 else 'oak')+'_trapdoor[open=true,facing='+face+']')
        put(a,75,1,FRAME)
    beam(-30,-1,-28,-1,75)
    beam(-30,1,-28,1,76)
    put(-29,74,-1,'spruce_slab[type=top]')
    # 样002-17。北真门西梃已嵌入格端，东梃收在门口，不与东向真门混作一根。
    jamb(-27,1,76)
    # 两处槛面沿用脚下齐平的做法。以整块深木板表达可踏槛面，保留门口和上枋。
    for a in (-30,-29,-28):
        put(a,70,1,WOOD)
    for t in (2,3,4):
        put(-26,70,t,WOOD)
    # 床背与四扇槛窗对中。两旁薄围各贴坐面一侧，不向暖阁东门多占整格。
    # 平面定位依图30，窗芯、上亮、围子厚薄和槛面均按方块尺度推配。
    for a,face in ((-24,'west'),(-19,'east')):
        jamb(a,1,77)
        for t in (2,3,4):
            for h in (71,72):
                put(a,h,t,'dark_oak_trapdoor[open=true,facing='+face+']')
    for a in range(-23,-19):
        put(a,76,1,'oak_trapdoor[open=true,facing=south]')
    beam(-23,1,-20,1,77)
    beam(-23,1,-20,1,72)
    # 东边与花门罩相接的板墙收头仍保留原梃。
    jamb(-17,1,77)
    # 暖阁东口原位，南端托头不跨到门心。
    for t in (1,5):
        jamb(-26,t,75)
    beam(-26,2,-26,4,76)
    put(-26,75,4,'dark_oak_stairs[half=top,facing=south]')
    # 暖阁高低床北缘及西次间花门，两侧收牙，上留透格。
    for a,d in ((-31,'west'),(-27,'east')):
        jamb(a,6,75)
        scroll(a+(1 if a<-29 else -1),6,74,d)
    beam(-31,6,-27,6,75)
    for a in (-30,-28):
        put(a,73,11,'spruce_slab')
    for t,d in ((7,'north'),(11,'south')):
        jamb(-17,t,77)
        scroll(-17,t+(1 if t==7 else -1),73,d)
    beam(-17,7,-17,11,77)
    for t in (8,9,10):
        put(-17,76,t,GLASS if t!=9 else WOOD)
    # 东次间南窗前的小间，照图中向东开的一道弧形门口收边。
    for t,d in ((7,'north'),(11,'south')):
        jamb(17,t,76)
        scroll(17,t+(1 if t==7 else -1),74,d)
    beam(17,7,17,11,75)
    # 飞罩悬空，朝床两端折下，左右各有真门分往楼梯、寝宫。
    for a,d in ((20,'west'),(23,'east')):
        put(a,74,-2,WOOD)
        put(a,73,-2,'dark_oak_slab[type=top]')
        scroll(21 if a==20 else 22,-2,74,d)
        jamb(a,-8,74)
    beam(18,-2,25,-2,75)
    beam(20,-8,23,-8,75)
    # 两面床的南罩悬起，北罩有立框。小门各向本侧的板壁收，罩下不用立柱。
    for a,face in ((18,'east'),(25,'west')):
        rule='[open=true,facing='+face+']'
        put(a,71,-2,'dark_oak_trapdoor'+rule)
        for h in (72,73):
            put(a,h,-2,'oak_trapdoor'+rule)
        beam(a,-2,19 if a==18 else 24,-2,74)
        beam(a,-2,19 if a==18 else 24,-2,70)
    for a in (20,23):
        put(a,74,-8,'stripped_spruce_log')
        put(a,75,-8,FRAME)
        put(a,73,-5,'spruce_fence')
    beam(21,-8,22,-8,74)
    beam(20,-5,23,-5,72)
    beam(20,-5,23,-5,75)
    # 梯脚和坐床分口。前者随直框，后者两肩起弧。北侧真门通后室，再向东可看北面的落地罩。
    for t in (-9,-8,-5):
        jamb(17,t,74)
    for t in (-11,-7,-4):
        beam(17,t,17,t+1,70)
        beam(17,t,17,t+1,74)
    for t,d in ((-7,'north'),(-6,'south')):
        scroll(17,t,74,d)
    for t in (-7,-4):
        jamb(26,t,74)
    beam(26,-6,26,-5,70)
    beam(26,-6,26,-5,74)
    # 门后和书房高处各一灯供夜间通行。灯位今拟，均避开对窗视轴。
    put(18,75,-4,'lantern[hanging=true]')
    put(-26,79,-3,'lantern[hanging=true]')
    # 寝宫前后两方窗相对。下槛居床围板以上，横梃不从窗心横过。
    for t in (-12,-2):
        if t==-2:
            for a in (27,31):
                jamb(a,t,75)
        for h in (72,76):
            beam(28,t,30,t,h)
    # 落地罩床前两边的立框朝南，仍从前方正对内外两道方窗。
    for a,d in ((27,'west'),(31,'east')):
        jamb(a,-8,74)
        scroll(a+(1 if a==27 else -1),-8,74,d)
    beam(27,-8,31,-8,75)
    put(28,72,-11,'spruce_slab')
    put(30,72,-11,'spruce_slab')
    # 东壁、楼梯前及暖阁槛窗下坐床，围子随背面取厚薄。
    for v in (3,8):
        put(31,72,v,WOOD)
        put(31,73,v,'spruce_slab')
    for a in (14,15):
        put(a,72,-1,'spruce_slab')
    for a in (-23,-20):
        put(a,72,2,WOOD)
        put(a,73,2,'spruce_slab')


def baohe_courts(s,x,z):
    """样002-12，富春楼前、平台游廊两边的天井。只沿廊脚与阶前铺石。"""
    # 廊下柱位 v=-36、-26，中跨向两侧下阶，沿墙和沿台留路。
    for q in (-1,1):
        s.put(x+17*q,68,z-30,'grass_block')
        # 两道栏原先封到人眼。只在对应底层柱位上加短望柱，柱间仍留整段栏杆。
        for v in (-47,-36,-26,-15):
            s.put(x+5*q,78,z+v,RED)
            s.put(x+5*q,79,z+v,'dark_oak_slab')
        for a,b in ((5,6),(38,39)):
            s.flat(x+a*q,z-46,x+b*q,z-16,'polished_andesite')
        for v in (-46,-17):
            s.flat(x+5*q,z+v,x+39*q,z+v+1,'polished_andesite')
        for v in range(-45,-16,4):
            for a in (6,38):
                s.put(x+q*a,68,z+v,STONE)
        for v in (-45,-17):
            for a in range(9,38,4):
                s.put(x+q*a,68,z+v,STONE)
        s.flat(x+5*q,z-33,x+8*q,z-31,STONE)
        s.flat(x+5*q,z-33,x+5*q,z-31,'stone_brick_stairs[facing='+('west' if q>0 else 'east')+']',69)
    # 坐标按两座天井各自内沿量取，平面由北到南。点石大小、峰高、缝间叶丛推配。
    def group(a,b,profile,tip=0):
        # 横向石脚屈伸，立峰前后错肩。每一柱自地面起，孔洞另用上石搭接。
        for i,(t,h) in enumerate(profile):
            u=x+a+i
            v=z+b+t
            s.flat(u,v-1,u,v+1,'andesite')
            for j in (-1,0,1):
                y=max(1,h-abs(j)*(1+i%2))
                for k in range(y):
                    m=('tuff','andesite','stone','andesite','cobblestone')[(2*i+k+j)%5]
                    s.put(u,69+k,v+j,m)
                if (i+j+t)%3:
                    s.put(u,69+y,v+j,'andesite_slab' if (i+j)%3 else 'cobblestone_slab')
            if i%2:
                s.put(u,69,v+2,'mossy_cobblestone_slab')
        if tip:
            t,h=profile[tip]
            u=x+a+tip
            v=z+b+t
            s.f(u,70,v-1,u,70,v+1,'air')
            s.put(u,69+h,v,'andesite')
            s.put(u-1,69+h,v,'andesite_slab')
    group(-19,-42,((0,1),(0,2),(0,3),(-1,2),(-1,1)))
    group(-35,-37,((1,1),(1,2),(0,2),(-1,4),(-1,3),(0,2),(0,2),(0,1)),3)
    group(-20,-32,((0,1),(0,2),(0,3),(0,5),(1,4),(1,2),(1,1)),3)
    group(-31,-23,((1,1),(1,2),(1,3),(0,3),(0,3),(-1,4),(-1,2),(0,1)),5)
    group(-13,-21,((0,1),(0,2),(0,1)))
    group(8,-42,((0,1),(0,2),(0,1)))
    group(28,-41,((1,1),(0,2),(0,3),(0,2),(-1,1)))
    group(15,-35,((0,1),(0,3),(1,4),(1,3),(1,2),(0,1)),2)
    group(23,-25,((0,1),(0,2),(-1,4),(0,5),(0,3),(1,3),(1,1)),3)
    group(8,-22,((0,1),(-1,2),(0,2),(0,2),(1,1),(1,1)))
    for u,v in ((-34,-34),(-20,-30),(-12,-23),(14,-35),(25,-22),(32,-39)):
        s.flat(x+u,z+v,x+u+1,z+v,'moss_block')
        s.flat(x+u,z+v,x+u+1,z+v,'azalea_leaves[persistent=true]',69)


def fuchun_back(s,x,z):
    """样002-12上边界与中缝，楼后隔墙，北面只接山路，不添水面。"""
    s.wall(x-43,z-22,x+43,z-22,(x,),h=4)
    s.wall(x-43,z-22,x-43,z-4,h=4)
    s.wall(x+43,z-22,x+43,z-20,h=4)
    for q in (-1,1):
        s.flat(x+q*2,z-23,x+q*2,z-12,'polished_andesite')
    s.flat(x-1,z-24,x+1,z-12,STONE)
    # 图上楼后西密东疏。以矮石错步表现墨线，不封楼梯正北的窄道。
    def ledge(a,b,profile):
        for j,(t,h) in enumerate(profile):
            u,v=x+a+j,z+b+t
            s.flat(u,v-1,u,v+1,'andesite')
            for k in (-1,0,1):
                for i in range(max(1,h-abs(k))):
                    s.put(u,69+i,v+k,('tuff','andesite','cobblestone','stone')[(i+j-k)%4])
            if (a+j)%2:
                s.put(u,69+h,v,'andesite_slab')
            if j%4==2:
                s.put(u,69,v+2,'mossy_cobblestone_slab')
    ledge(-41,-15,((1,1),(0,2),(0,3),(-1,2),(0,2),(1,1),(1,3),(1,4),(1,2),(2,1)))
    ledge(-31,-12,((0,2),(0,1),(0,1)))
    ledge(-20,-12,((0,1),(0,2),(0,1)))
    ledge(-13,-16,((0,2),(0,3),(-1,2),(0,1)))
    ledge(34,-14,((1,1),(0,2),(0,3),(0,2),(-1,3),(-1,1)))


def fuchun_eave_details(s):
    """样002-12，附屋东南侧开口、跨院南北两屋与北檐当心石脚。"""
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v)
    # 只在东接两间与五间正屋的接口已形成时施工，避开旧版的单屋。
    if at(303,72,-219)!=PLASTER or at(303,72,-213)!=PLASTER:
        return
    # 西口的半圆记在接房南檐与横墙之间偏北处。口宽按符号约三格，
    # 平阶给人横穿，顶角仅作折肩，不据平面臆定瓶门或满月。
    s.put(303,68,-218,BRICK)
    s.put(303,69,-218,'air')
    s.put(303,72,-216,'stone_brick_stairs[half=top,facing=south]')
    for v in (-215,-214):
        s.put(303,69,v,BRICK)
        s.f(303,70,v,303,72,v,PLASTER)
    # 楼前廊端两柱间向南下东天井，原来高差一整格。踏面用两格宽，位置推配。
    for u in (292,293):
        if at(u,69,-213)==BRICK and at(u,69,-212) in (None,'air'):
            s.put(u,69,-212,'stone_brick_stairs[facing=north]')
    # 北五、南三，明间各两面分四段，旁间仅见窗点。
    # 半扇进柱，半扇内折，扇向、格心及裙板为比例处理。外阶不动。
    x=319
    for v,inside in ((-235,1),(-227,-1),(-209,1),(-201,-1)):
        if not all(at(x+q*2,71,v)==FRAME and at(x+q*3,71,v)=='stripped_spruce_log'
                   for q in (-1,1)):
            continue
        for q in (-1,1):
            for k,face in ((0,'north' if inside==1 else 'south'),
                           (inside,'east' if q<0 else 'west')):
                hold='[facing='+face+',open=true]'
                s.put(x+q*2,70,v+k,'dark_oak_trapdoor'+hold)
                s.f(x+q*2,71,v+k,x+q*2,73,v+k,'oak_trapdoor'+hold)
    # 只取图上北墙内侧的低石脚，不穿墙造山路。留一道东西横步和正阶。
    if at(x,71,-245)!=PLASTER or at(x,69,-240)!='stone_brick_stairs[facing=south]':
        return
    # 每行从北向南，按起点写进退的小块石。顶层半石收边，左肩留孔。
    rock={'a':'andesite','t':'tuff','c':'cobblestone','s':'stone',
          'm':'mossy_cobblestone','h':'andesite_slab','b':'cobblestone_slab'}
    rows=((69,-244,-4,'mctsatcta'),(69,-243,-5,'cstcatmstc'),
          (69,-242,-3,'hmttcabh'),(70,-244,-4,'tastctah'),
          (70,-243,-5,'bta cstac'),(70,-242,-2,'hcsb'),
          (71,-244,-3,'ctsaatch'),(71,-243,-3,'atstch'),
          (72,-244,-3,'hbctash'),(72,-243,-2,'hcab'),
          (73,-244,-1,'bh'))
    cells=[(x+a+i,y,v,rock[c]) for y,v,a,row in rows for i,c in enumerate(row) if c!=' ']
    if all(at(u,h,v) in (None,'air') for u,h,v,_ in cells):
        for u,h,v,block in cells:
            s.put(u,h,v,block)
    zhulin_east_bays(s)


def zhulin_east_bays(s):
    """样002-12、故宫书00003892。竹林清响南三间东山接两格，北通折廊。"""
    b=s.b
    put,fill=b.set,b.fill
    post='stripped_spruce_log'
    def seat(x,z):
        if b.get(x,69,z) in (None,'air'):
            put(x,69,z,'polished_andesite')
        fill(x,70,z,x,73,z,post)
    # 使用旧廊下两级踏步及现成的横行石路，不抬高过间。
    for z in range(2296,2308):
        for x in range(1626,1633):
            if b.get(x,68,z) in (None,'air'):
                put(x,68,z,BRICK if x in (1626,1632) else STONE)
    for x in (1626,1632):
        for z in (2296,2301,2307):
            seat(x,z)
        fill(x,73,2296,x,73,2307,FRAME)
    # 西侧贴旧屋，南端收实，腰枋下保留末跨横穿。北格东边小弧只取开口。
    # 台脚沿用南房外露的安山岩，东口前铺到值房旧纵路。
    for x in range(1633,1643):
        for z in (2298,2299):
            if b.get(x,68,z) in (None,'air'):
                put(x,68,z,'andesite' if (x+z)%4==0 else BRICK)
    fill(1626,70,2297,1626,72,2300,PLASTER)
    fill(1626,70,2302,1626,72,2303,PLASTER)
    fill(1627,69,2307,1631,69,2307,BRICK)
    fill(1627,70,2307,1631,72,2307,PLASTER)
    fill(1632,69,2300,1632,72,2300,FRAME)
    fill(1632,72,2297,1632,72,2299,WOOD)
    put(1632,71,2297,'dark_oak_stairs[half=top,facing=north]')
    put(1632,71,2299,'dark_oak_stairs[half=top,facing=south]')
    for z in (2296,2301,2307):
        fill(1626,73,z,1632,73,z,FRAME)
        fill(1627,74,z,1631,74,z,WOOD)
        if z!=2296:
            put(1629,75,z,PLASTER if z==2307 else FRAME)
    # 瓦垄在南房山面内侧起坡，北端贴廊原檐，南檐接旧耳房但不占它的山柱。
    for x in range(1625,1634):
        d=abs(x-1629)
        y=76-(d+1)//2
        for z in range(2296,2308):
            if x==1625 and z<=2304:
                continue
            if b.get(x,y,z) in (None,'air'):
                put(x,y,z,SLAB if d%2==0 and d else SLATE)
            if d==0:
                put(x,77,z,SLAB)
                if z not in (2296,2301,2307):
                    put(x,75,z,FRAME)
    for x in (1627,1631):
        fill(x,74,2297,x,74,2306,WOOD)
    for z,side in ((2302,'north'),(2306,'south')):
        put(1632,72,z,'spruce_stairs[half=top,facing='+side+']')
    # 南界单线。西端小短框位置依样，东段在既有横巷转南处只续檐枋，
    # 不把这处游戏留步也做成一座门楼。与吉祥所后山西端相咬。
    for x in range(1595,1629):
        if 1617<=x<=1619:
            put(x,72,2308,FRAME)
        elif 1597<=x<=1599:
            put(x,68,2308,STONE)
            put(x,72,2308,FRAME)
        elif x in (1596,1600):
            fill(x,69,2308,x,72,2308,post)
        else:
            fill(x,70 if x==1595 else 69,2308,x,70,2308,'cobblestone')
            fill(x,71,2308,x,72,2308,PLASTER)
        put(x,73,2308,SLATE)
        for z in (2307,2309):
            if b.get(x,73,z) in (None,'air'):
                put(x,73,z,SLAB)
    fill(1597,68,2309,1599,68,2309,'polished_andesite')
    for x in range(1595,1602):
        put(x,74,2308,SLAB)
        for z in (2307,2309):
            if x!=1595:
                put(x,73,z,SLATE)
    # 楼后小门出外接溪南岸石路。碎石路靠西绕过自然坡脚，保留既有路面与坡高。
    for z,x in enumerate((1548,1548,1548,1548,1548,1548,1548,
                          1549,1549,1550,1550,1551,1551,1551,1551),2244):
        for k in range(-1,2):
            if (z>=2245 or z==2244 and k==1) and b.get(x+k,68,z) is None:
                put(x+k,68,z,('andesite','stone','gravel','andesite','cobblestone')[(x+2*k+3*z)%5])
    # 西侧石脚短促，北五间东山另有成簇墨迹。均在旧岸路、外巷以外落石。
    for x,z,profile in (
            (1542,2247,((1,1),(1,2),(0,3),(0,3),(-1,2))),
            (1634,2267,((0,1),(0,2),(1,3),(1,3),(0,2),(1,1),(0,1)))):
        for j,(a,h) in enumerate(profile):
            for t in (0,1):
                u,v=(x+j,z+a+t) if x<1600 else (x+a+t,z+j)
                for k in range(h-t):
                    put(u,69+k,v,('stone','tuff','mossy_cobblestone','andesite')[(j-t+k)%4])
                if (j+t)%2==1:
                    put(u,69+h-t,v,'andesite_slab')


def fuchun_west_return(s,x,z):
    """样002-12。楼西山外短接，西边双线收住中段，南北端各留横口。"""
    a,b=x-39,x-33
    # 南接西廊，北折生秋庭。山墙、楼板挑沿及二层栏杆均留原位。
    s.flat(a,z-5,b-1,z+8,BRICK,69)
    # 样图北横廊贯通。院墙只退末格，余墙连同瓦帽在北柱线收住。
    s.flat(a-6,z-5,a-1,z-3,BRICK,69)
    s.flat(a-4,z-2,a-4,z-1,BRICK,69)
    s.f(a-4,70,z-4,a-4,72,z-4,'air')
    s.flat(a-5,z-4,a-3,z-4,'air',73)
    for v,face in ((-6,'south'),(9,'north')):
        s.flat(a+2,z+v,a+4,z+v,'stone_brick_stairs[facing='+face+']',69)
    # 双线无门窗记。上部、石脚材色和高低推配。保持原中柱与悬灯。
    s.flat(a,z-1,a,z+5,BRICK,70)
    s.f(a,71,z-1,a,73,z+5,PLASTER)
    for u in (a,b):
        s.flat(u,z-5,u,z+8,'dark_oak_log[axis=z]',74)
        # 南端借原有楼角柱和西廊檐枋，生秋庭旧读点的斜视线从通口穿过。
        for v in ((-5,-2) if u==a else (-5,-2,6)):
            s.put(u,70,z+v,'smooth_stone')
            s.f(u,71,z+v,u,72,z+v,'stripped_mangrove_log')
            s.put(u,73,z+v,'dark_prismarine')
    for v in (-5,-2,6,8):
        s.flat(a-7 if v<0 else a,z+v,b,z+v,'dark_oak_log[axis=x]',74)
    # 旧横坡止于廊侧，补接处压低一层，脊不越楼板。地盘未给屋脊式。
    s.flat(a+3,z-5,a+3,z+8,'dark_oak_log[axis=z]',74)
    for u in range(a,b+1):
        e=abs(u-a-3)
        s.flat(u,z-6,u,z+9,'deepslate_tile_slab' if e==3 else 'deepslate_tiles',75)
        s.flat(u,z-6,u,z+9,('polished_deepslate','deepslate_tile_slab','air','air')[e],76)

    # 与西来横廊原坡合头。两侧卡在各自的脊线上。
    s.flat(a-6,z-6,a-1,z-6,'deepslate_tile_slab',75)
    s.flat(a-6,z-5,a,z-2,'deepslate_tiles',75)
    for i in (-4,-3,-2):
        s.flat(a-6,z+i,a+1,z+i,'polished_deepslate' if i==-3 else 'deepslate_tile_slab',76)


def qianchui_gallery_ends(s):
    """样017-4-4。两侧接殿处北段分格对踏步，南段短画按槛窗。"""
    for q in (-1,1):
        u=17*q
        # 两列扇分收柱边，仍可从外台阶穿入。两格窗宽不强作三整扇。
        for v,face in ((19,'south'),(20,'north')):
            leaf='[open=true,facing='+face+']'
            s.put(u,70,v,'dark_oak_trapdoor'+leaf)
            s.f(u,71,v,u,72,v,'spruce_trapdoor'+leaf)
            s.put(u,73,v,'dark_oak_slab[type=top]')
        s.flat(u,22,u,23,'polished_andesite',70)
        s.f(u,71,22,u,72,23,GLASS)
        s.put(u,73,22,'spruce_trapdoor[open=true,facing='+('west' if q<0 else 'east')+']')


def fuchun_tower(s,x,z):
    """照样002-12，明间偏阔，两边各四间。楼内梯、隔扇与案榻为推配。"""
    # 早图可见弧顶伸出山墙，晚图未定脊式，暂沿用卷棚出际一格。
    s.room(x,z,65,17,9,'s','palace','juan',h=8,floors=2,furniture=False)
    for q in (-1,1):
        # 山端横廊止于外檐。南北檐廊的两头仍可绕到廊下。
        s.f(x+q*32,70,z-2,x+q*32,74,z+2,PLASTER)
        s.flat(x+q*32,z-2,x+q*32,z+2,BRICK,70)
        s.flat(x+q*33,z-2,x+q*33,z+2,'smooth_quartz',69)
        # 楼板挑沿、矮槛、绿栏与柱位分开。后廊亦留北望的一线。
        for v in (-9,9):
            s.flat(x-32,z+v,x+32,z+v,'smooth_quartz',77)
            s.flat(x-32,z+v,x+32,z+v,'warped_fence',78)
            for a in (4,11,18,25,32):
                s.put(x+q*a,78,z+v,GREEN)
        s.flat(x+q*33,z-9,x+q*33,z+9,'warped_fence',78)
        for h in (70,78):
            for line in (-6,5):
                # 明间两边留梃，落地扇作开启状。让出五格净口。
                s.f(x+q*3,h,z+line,x+q*3,h+3,z+line,RED)
                s.put(x+q*3,h+4,z+line,WOOD)
                s.flat(x-2,z+line,x+2,z+line,WOOD,h+4)
                side='east' if q<0 else 'west'
                t=z+line+(1 if line<0 else -1)
                s.put(x+q*3,h,t,WOOD)
                s.f(x+q*3,h+1,t,x+q*3,h+3,t,'spruce_trapdoor[facing='+side+',open=true]')
                s.put(x+q*3,h+4,t,'dark_oak_slab[type=top]')
                # 槛窗下保留绦环，开窗降一格，坐下、站立都见前后庭。
                for j in range(4):
                    for a in (5,6,9,10):
                        s.f(x+q*(7*j+a),h+1,z+line,x+q*(7*j+a),h+3,z+line,GLASS)
            # 内槽横架与前后双檐柱相应。东尽间整跨留给直梯。
            for a in (4,11,18,25):
                u=x+q*a
                s.flat(u,z-8,u,z+8,'dark_oak_log[axis=z]',h+6)
                for v in (-5,4):
                    s.put(u,h+5,z+v,'stripped_mangrove_log[axis=z]')
            u=x+q*18
            for k in (-1,1):
                a=z+(-5 if k<0 else 4)
                b=z+3*k
                s.f(u,h,a,u,h+4,b,WOOD)
                s.f(u,h+1,a,u,h+3,b,'brown_stained_glass_pane')
                s.f(u,h,b,u,h+4,b,FRAME)
                s.put(u,h+4,z+2*k,WOOD)
            s.flat(u,z-5,u,z+4,FRAME,h+5)
            # 近檐小灯为夜间辨向，左右灯位不作清档陈设。
            u=x+q*14
            s.flat(x+q*11,z+1,x+q*18,z+1,'spruce_log[axis=x]',h+6)
            s.put(u,h+5,z+1,'lantern[hanging=true]')
    # 东尽间两格宽直梯，北起南升。上口挡西、北两面，南面让出转身处。
    s.flat(x+30,z-2,x+31,z+2,'air',77)
    s.flat(x+29,z-3,x+29,z+2,RAIL,78)
    s.flat(x+30,z-3,x+31,z-3,RAIL,78)
    s.f(x+29,70,z-4,x+29,71,z-4,FRAME)
    for j in range(1,8):
        u,v=x+29,z-4+j
        s.put(u,69+j,v,'dark_oak_stairs[facing=north,half=top]')
        s.put(u,70+j,v,'spruce_stairs[facing=south]')
    s.put(x+29,78,z+3,FRAME)
    s.put(x+28,77,z-4,WOOD)
    s.put(x+28,76,z-4,'lantern[hanging=true]')
    # 上下两层不重复布书房。只取南窗小案和北窗矮榻，不指定咸丰末用途。
    desk(s,x-14,z+3,78)
    s.flat(x+19,z-5,x+24,z-4,'spruce_planks',70)
    s.flat(x+20,z-5,x+23,z-4,'light_gray_carpet',71)
    for a in (19,24):
        s.flat(x+a,z-5,x+a,z-4,'dark_oak_slab',71)
    s.flat(x-24,z-5,x-20,z-5,WOOD,70)
    s.put(x-21,71,z-5,'flower_pot')
    # 二楼南檐过口与平台齐平。
    s.f(x-3,78,z+9,x+3,80,z+9,'air')
    plaque(s,x,82,z+10,'富春樓')
    fuchun_back(s,x,z)
    fuchun_west_return(s,x,z)


def fuchun_walk(s,x,z):
    """富春楼伸出的平台，楼下三跨，中间两边下阶。南端收在正殿北檐前。"""
    s.flat(x-4,z+10,x+4,z+43,BRICK,69)
    s.flat(x-2,z+10,x+2,z+42,'polished_andesite',69)
    # 平台以下用木梁承托，廊顶不再另穿一重坡瓦。
    s.flat(x-4,z+9,x+4,z+43,'spruce_planks',76)
    s.flat(x-5,z+10,x+5,z+42,BRICK,77)
    s.flat(x-3,z+10,x+3,z+42,STONE,77)
    for q in (-1,1):
        a=x+q*4
        s.flat(a,z+9,a,z+43,'stripped_mangrove_log[axis=z]',75)
        s.flat(a,z+9,a,z+43,'cyan_terracotta',74)
        s.flat(a+q,z+10,a+q,z+42,'smooth_quartz',77)
        s.flat(a+q,z+10,a+q,z+41,'warped_fence',78)
        for v in (9,20,30,41):
            b=z+v
            s.put(a,70,b,PALE)
            s.f(a,71,b,a,73,b,'red_terracotta')
            for j in (-1,1):
                s.put(a,73,b+j,'dark_oak_stairs[facing='+('south' if j<0 else 'north')+',half=top]')
            s.put(a-q,74,b,GREEN)
            s.put(a+q,76,b,'dark_oak_slab[type=top]')
            s.flat(x-4,b,x+4,b,'dark_oak_log[axis=x]',75)
        for v in (14,25,36):
            s.flat(x-4,z+v,x+4,z+v,'spruce_log[axis=x]',75)
            s.put(a-q,74,z+v,WOOD)
            s.put(a-q,73,z+v,'lantern[hanging=true]')
        s.put(a+q,78,z+42,GREEN)
    # 两侧栏收到檐下，中央平接原殿后檐枋。不到殿内仙楼。
    s.flat(x-4,z+43,x+4,z+43,BRICK,77)


def baohe_open_steps(s,x,z):
    """图30前出三间。抱厦和正厅在同一台面，只在院内登临的一面设踏步。"""
    # 去除大木通用模板的两段向北短阶，金柱前不挖低。门内外各留平地。
    s.flat(x-10,z+13,x+10,z+14,'polished_andesite',70)
    s.flat(x-10,z+13,x+10,z+14,PALE,69)
    for q in (-1,1):
        # 取中路宽五格，垂带在明间两前柱内侧。侧条石不压入柱础。
        a=x+3*q
        s.f(a,69,z+28,a,70,z+28,PALE)
        s.put(a,69,z+29,PALE)
        s.f(a+q,69,z+28,a+q,70,z+29,'air')
        s.flat(x+11*q,z+16,x+11*q,z+25,PALE,70)
        s.flat(x+11*q,z+16,x+11*q,z+25,'dark_oak_log[axis=z]',77)
    # 额枋下的短替及前檐柱，早绢本取形。东边、西边均不封花墙。
    for a,b in ((-11,-5),(-5,5),(5,11)):
        s.flat(x+a+1,z+26,x+b-1,z+26,'cyan_terracotta',77)
        for i,face in ((a+1,'west'),(b-1,'east')):
            s.put(x+i,76,z+26,'dark_prismarine_stairs[half=top,facing='+face+']')
            s.put(x+i,77,z+26,GREEN)
        for i in range(a+2,b-1):
            s.put(x+i,78,z+26,'dark_oak_log[axis=x]')
    for a in (-11,-5,5,11):
        s.put(x+a,71,z+26,PALE)
        s.f(x+a,72,z+26,x+a,76,z+26,RED)
        s.put(x+a,77,z+26,GREEN)
        s.flat(x+a,z+13,x+a,z+26,'dark_oak_log[axis=z]',78)
    for v in (16,21):
        # 中跨抬梁在两木枋之上，庭中仍能越过外檐看见正额。
        s.flat(x-5,z+v,x+5,z+v,'spruce_log[axis=x]',79)
        for q in (-1,1):
            s.flat(x+q*6,z+v,x+q*10,z+v,'spruce_log[axis=x]',78)
            a=x+q*8
            s.put(a,77,z+v,FRAME)
            s.put(a,76,z+v,'lantern[hanging=true]')


def fuchun_leaves(s,x,z):
    """依地盘留南、北过道。早图上层为横带之上开亮、下有裙板，格心缩写。"""
    for h in (74,82):
        s.flat(x-2,z+4,x+2,z+4,'spruce_stairs[half=top,facing=south]',h)
    for q in (-1,1):
        for h in (70,78):
            # 隔扇收在柱边。南向上下层开口都让五格，中跨不加槛。
            for v in (4,5):
                a=x+3*q
                hold='[open=true,facing='+('west' if q>0 else 'east')+']'
                s.put(a,h,z+v,'dark_oak_trapdoor'+hold)
                s.f(a,h+1,z+v,a,h+3,z+v,'oak_trapdoor'+hold)
                s.put(a,h+4,z+v,WOOD if v==5 else 'dark_oak_slab[type=top]')
        # 上层南向仅取卷中上下分格。短横枋分出上亮，中梃贯到上槛。
        for j in range(4):
            u=x+(j*7+7)*q
            s.f(u,79,z+5,u,82,z+5,FRAME)
            for i in (5,6,8,9,10):
                u=x+q*(j*7+i)
                s.put(u,81,z+5,'spruce_slab')
                s.put(u,82,z+5,GLASS)
        # 檐下横枋分明，守住外廊横过的净宽。
        for i in (4,11,18,25,32):
            for j in (-1,1):
                if 3<i+j<32:
                    s.put(x+q*(i+j),82,z+8,'dark_prismarine_stairs[half=top,facing='+
                          ('west' if j==q else 'east')+']')


def baohe(s):
    # 中路：散厅、抱厦、九间外观的正殿、平台游廊、富春楼。
    x,z=255,-165
    s.land(212,-244,299,-19)
    shared={v for v in range(-153,-71) if s.b.get(s.x+x-44,71,s.z+v)==RED}
    s.flat(x-2,-239,x+2,-30,PALE)
    for q in (-1,1):
        s.walk(x+q*42,-221,x+q*42,-72)
        s.walk(x+q*42,-72,x+q*21,-72)
        s.walk(x+q*42,-221,x+q*31,-221)
        # 原通用的两排竹墩与东侧镜像假山退去，保留地表和完整的厅前轴线。
        s.flat(x+q*11,-56,x+q*36,-35,'grass_block')
    major(s,x,-72,22,8,5,7,1,'porch','芳碧叢',columns=(-22,-19,-11,-4,4,11,19,22))
    baohe_garden(s)
    s.mark('芳碧丛',255,-50)
    fuchun_tower(s,x,-221)
    fuchun_walk(s,x,-221)
    s.mark('富春楼',255,-217,78)
    # 前出三间敞抱厦。内殿三大间，北面夹道。
    baohe_rooms(s,x,z)
    baohe_panels(s,x,z)
    baohe_courts(s,x,z)
    baohe_joinery(s,x,z)
    baohe_open_steps(s,x,z)
    fuchun_leaves(s,x,-221)
    baohe_flank_stones(s,x)
    baohe_garden_walks(s,x,z,shared)
    baohe_porch_fit(s,x,z)
    baohe_threshold_timbers(s,x,z)
    fangbi_wall_gate(s,x)
    fangbi_turn(s,x)
    s.mark('保和太和',255,-117)


def jixiang_store_north(s):
    """样002-12，库北两道短界。西线也见故宫书00003892，不添库间。
    两端顺原北墙、库山原柱收头。旧路过境处按通行留空，图未注门制。
    """
    # 北界 -196，库北山 -183。两墙均在既有长库墙轴上，不沿背巷续筑。
    for u in (305,313):
        s.f(u,69,-195,u,70,-188,'cobblestone')
        s.f(u,71,-195,u,72,-188,PLASTER)
        # -195 上方借北墙原出沿，不重画北墙瓦口。
        s.flat(u,-194,u,-184,SLATE,73)
        s.flat(u,-194,u,-184,SLAB,74)
        # 墙头砖收。南端借原山脚条石，跨过 Z2317..2319 三格旧土路。
        s.f(u,69,-188,u,72,-188,BRICK)
        s.f(u,70,-184,u,72,-184,BRICK)
        s.flat(u,-188,u,-184,'dark_oak_log[axis=z]',72)
        for v,face in ((-187,'north'),(-185,'south')):
            s.put(u,71,v,'dark_oak_stairs[half=top,facing='+face+']')


def jixiang_store(s):
    """样002-12西侧一列十八间。两山不移，按逐线比例分格。"""
    x=309
    def fill(a,h,v,b,H,V,m):
        s.f(x+a,h,v,x+b,H,V,m)
    # 南北102格，图上十八间共约778像素，进深约63像素。西起檐柱305，背檐313。
    # 第四门南柱在图线取整范围内让一格，避免挡住原有西阶双向过道。
    axes=(-183,-177,-172,-166,-160,-155,-150,-144,-139,-133,
          -128,-122,-117,-111,-105,-99,-93,-87,-81)
    spans=axes[::3]
    a,b=axes[0],axes[-1]
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    fill(-5,69,a-1,5,69,b+1,'andesite')
    fill(-4,69,a,4,69,b,BRICK)
    for u in (-4,4):
        fill(u,70,a,u,70,b,BRICK)
        fill(u,71,a,u,73,b,PLASTER)
        fill(u,74,a,u,74,b,'spruce_planks')
        fill(u,75,a,u,75,b,hz)
        for v in axes:
            fill(u,70,v,u,70,v,STONE)
            fill(u,71,v,u,74,v,'stripped_spruce_log')
            s.put(x+u*5//4,74,v,'dark_oak_stairs[half=top,facing='+('east' if u<0 else 'west')+']')
    for v in axes:
        fill(-4,75,v,4,75,v,hx)
    for v in spans:
        fill(-3,70,v,3,70,v,BRICK)
        fill(-3,71,v,3,74,v,PLASTER if v in (a,b) else 'spruce_planks')
        for j in (-2,2):fill(j,70,v,j,74,v,'stripped_spruce_log')
    # 西面三间一门，东西两侧沿用通气小窗及槛下板的推拟。背面无门。
    for i in range(0,18,3):
        v,p,q,r=axes[i:i+4]
        for start,end in ((v,p),(q,r)):
            l,h=start+1,end-1
            fill(-4,71,l,-4,71,h,'spruce_planks')
            fill(-5,71,l+1,-5,71,h-1,'dark_oak_trapdoor[open=true,facing=west,half=top]')
            fill(-4,72,l,-4,73,h,GLASS)
            fill(4,73,l+1,4,73,h-1,'dark_oak_fence')
            for t in (l,h):
                fill(-4,71,t,-4,73,t,FRAME)
                s.put(x+4,73,t,'spruce_planks')
        fill(-4,70,p+1,-4,73,q-1,'air')
        fill(-7,69,p+1,-7,69,q-1,'stone_brick_stairs[facing=east]')
        fill(-6,69,p+1,-4,69,q-1,STONE)
        for t in (p,q):
            fill(-3,70,t,-3,72,t,'spruce_planks')
            s.put(x-3,73,t,'dark_oak_slab[type=top]')
            s.put(x-7,69,t,'andesite_slab')
            s.put(x-6,69,t,'andesite')
        fill(-4,74,p+1,-4,74,q-1,hz)
        # 后壁架和包件从旧稿挪入。六组分隔和储物方式为功能示意。
        for start,end in ((v+1,p),(q,r-1)):
            for t in (start,end):fill(2,70,t,2,74,t,'stripped_dark_oak_log')
            for k in (70,72,74):
                fill(2,k,start+1,2,k,end-1,'spruce_slab[type=top]')
            if start==v+1 or i%2:
                fill(2,71,start+1,2,71,start+2,'stripped_oak_log[axis=z]')
            if start==q or i%9==0:
                s.put(x+2,73,end-2,'brown_wool')
                s.put(x+2,73,end-1,'oak_slab')
        # 门居三间之中，门内不另架半截横梁。示意灯收至北柱缝梁下。
        s.put(x-1,74,p,'lantern[hanging=true]')
        for t in (v+1,r-1):
            for j in (-2,1):s.put(x+j,70,t,'dark_oak_fence')
            fill(-2,71,t,1,71,t,'spruce_slab[type=top]')
    # 硬山顶收一格。两坡整瓦出至挑檐，屋架仍按十九道横梁。
    for j in range(-5,6):
        h=76+(5-abs(j))//2
        for v in (a,b):
            if h>76:fill(j,76,v,j,h-1,v,BRICK)
        if j%2:fill(j,h-1,a,j,h-1,b,'spruce_log[axis=z]')
        fill(j,h,a,j,h,b,SLATE if j%2 else SLAB+'[type=top]')
    fill(0,79,a,0,79,b,'deepslate_tile_slab')
    for v in (a,b):s.put(x,79,v,'chiseled_deepslate')
    # 样002-12西檐六处门记，十八间共用十九道轴线。梁头对柱，
    # 内十七缝上层收至两道下檩之间，短柱承脊。层高、挑头与门上木枋为推拟。
    for v in axes:
        for j in (-5,5):
            s.put(x+j,75,v,hx)
        if a<v<b:
            fill(-2,76,v,2,76,v,'spruce_log[axis=x]')
            s.put(x,77,v,'stripped_spruce_log')
    # 两坡最上行与脊瓦内侧原留半格空隙。通檩藏在脊瓦下，两山仍以原瓦收头。
    fill(0,78,a+1,0,78,b-1,'spruce_log[axis=z]')
    for i,(p,q) in enumerate(zip(axes,axes[1:])):
        if i%3==1:
            # 六口朝西，檐下另收一层薄枋，不下压原门头。
            fill(-5,74,p+1,-5,74,q-1,'dark_oak_slab[type=top]')
        else:
            for v,f in ((p+1,'north'),(q-1,'south')):
                s.put(x-5,74,v,'spruce_stairs[half=top,facing='+f+']')
        for v,f in ((p+1,'north'),(q-1,'south')):
            s.put(x+5,74,v,'spruce_stairs[half=top,facing='+f+']')
    # 廊和长库之间留出连续的西夹道。南山脚可往返厢房一边。
    s.flat(x-9,a-2,x-8,b+5,BRICK)
    s.flat(x-9,b+4,x+14,b+5,BRICK)
    s.flat(x+8,b+4,x+10,-48,BRICK)
    # 北山墙和背巷保留土面。回到西厢背后，从山墙旁上阶，不开穿堂。
    s.flat(x-9,a-4,x+13,a-3,'coarse_dirt')
    s.flat(x+12,a-2,x+13,b+3,'coarse_dirt')


def jixiang_lanes(s):
    '''样002-12。垂花门南四座三间，分两条窄巷。西巷前柱相距三格，东巷五格。'''
    # 以外门柱距折算两排相向的檐柱。南端留横道，北端有阶，两道均可转至厢后。
    for q in (-1,1):
        s.flat(353+31*q,-51,353+31*q,-29,BRICK)
    for rear,front in ((319,326),(336,329),(370,377),(389,382)):
        jixiang_lane_house(s,rear,front)
    for a,b in ((326,329),(377,382)):
        s.flat(a+1,-47,b-1,-33,'andesite',69)
        for v,face in ((-48,'south'),(-32,'north')):
            s.flat(a+1,v,b-1,v,'stone_brick_stairs[facing='+face+']',69)
        for v in (-49,-31):
            s.flat(316 if a==326 else 370,v,336 if a==326 else 390,v,BRICK)
    # 西巷两端的短记按窄门口收边，开叶贴柱。东巷长线与两边柱同缝，只作地面分界。
    for v in (-48,-33):
        s.flat(326,v,329,v,'spruce_log[axis=x]',74)
        for u,d in ((327,'east'),(328,'west')):
            s.f(u,70,v,u,72,v,'spruce_trapdoor[open=true,facing='+d+']')
            s.put(u,73,v,'dark_oak_stairs[half=top,facing='+('west' if u==327 else 'east')+']')
    s.flat(378,-38,381,-38,STONE,69)
    # 北面沿原有西厢后巷转至库南小院。石铺止于墙外，不穿四院的后檐。
    s.flat(317,-50,328,-50,BRICK)
    s.flat(317,-56,318,-50,BRICK)
    for a,b in ((327,328),(378,381)):
        s.flat(a,-56,b,-50,BRICK)
    jixiang_lane_annex(s)


def jixiang_lane_house(s,rear,front):
    '''头层对房。三间各五格，朝巷当心开门，次间槛窗。背面按实线封闭。'''
    f=s.f
    direction=1 if front>rear else -1
    a,b=sorted((rear,front))
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    post='stripped_spruce_log'
    lines=(-48,-43,-38,-33)
    s.flat(a,-48,b,-33,'polished_andesite',69)
    s.flat(a+1,-47,b-1,-34,BRICK,69)
    # 柱、梁与山墙对应四道墨线。中间两道仅立进深梁，两梢不据此断为独立住室。
    for v in lines:
        if v in (-48,-33):
            s.flat(a,v,b,v,BRICK,70)
            f(a,71,v,b,73,v,PLASTER)
        s.flat(a,v,b,v,hx,74)
    for u in (rear,front):
        s.flat(u,-48,u,-33,BRICK,70)
        f(u,71,-48,u,73,-33,PLASTER)
        s.flat(u,-48,u,-33,hz,74)
        for v in lines:
            s.put(u,70,v,STONE)
            f(u,71,v,u,74,v,post)
    for v in (-47,-37):
        s.flat(front,v,front,v+3,hz,71)
        s.flat(front,v,front,v+3,GLASS,72)
        s.flat(front,v,front,v+3,'spruce_planks',73)
        for n in (v,v+3):
            f(front,71,n,front,73,n,FRAME)
        # 短画只取窗位，贴内扇不侵窄巷。
        s.flat(front-direction,v+1,front-direction,v+2,
               'dark_oak_trapdoor[open=true,facing='+('west' if direction>0 else 'east')+']',71)
    s.flat(front,-42,front,-39,STONE,69)
    f(front,70,-42,front,72,-39,'air')
    s.flat(front,-42,front,-39,hz,73)
    for v,d in ((-42,'south'),(-39,'north')):
        for u in (front,front-direction):
            leaf='[open=true,facing='+d+']'
            s.put(u,70,v,'dark_oak_trapdoor'+leaf)
            f(u,71,v,u,72,v,'spruce_trapdoor'+leaf)
        s.put(front-direction,73,v,hx)
    # 灰瓦排山。西巷两坡的出檐在柱上收口，让两列屋脊之间仍见天光。
    for u in range(a-1,b+2):
        dist=min(u-a,b-u)
        if dist<0 and u==front+direction and front in (326,329):
            continue
        y=75+(dist+1)//2
        if dist<0:
            for v in lines:
                s.put(u,74,v,'spruce_stairs[facing='+('east' if u<a else 'west')+',half=top]')
        if y>75:
            for v in (-48,-33):
                f(u,75,v,u,y-1,v,PLASTER)
        if dist in (1,3):
            s.flat(u,-48,u,-33,'spruce_log[axis=z]',y-1)
        s.flat(u,-48,u,-33,SLAB if dist in (-1,1) else SLATE,y)
        if dist==3:
            s.flat(u,-48,u,-33,SLAB,78)
    # 保留简架和一盏照明。未定值宿者，不设库签、床炕或库货。
    leg=rear+direction
    for v in (-47,-43,-38,-34):
        f(leg,70,v,leg,72,v,FRAME)
    for v in (-46,-37):
        for y in (70,72):
            s.flat(leg,v,leg,v+2,'spruce_slab[type=top]',y)
    s.flat(a+1,-40,b-1,-40,hx,74)
    s.put(front-3*direction,73,-40,'lantern[hanging=true]')


def east_ear_returns(s):
    """两处小间独立核位。样001-2正房东耳外留空，样002-12东夹道小间西开。"""
    hx,hz='spruce_log[axis=x]','spruce_log[axis=z]'
    # 正房东山至外墙相距五格。故宫书00003892及样001-2中耳房只占近三分之二。
    # 外山从106退到105，北头短墙仍接到107。余一格止于墙根，不开北门。
    s.f(106,69,-80,106,72,-78,'air')
    s.flat(106,-80,106,-77,BRICK)
    s.flat(105,-80,105,-79,BRICK,69)
    s.f(105,70,-80,105,72,-79,PLASTER)
    s.flat(105,-81,105,-78,hz,73)
    s.put(106,69,-81,BRICK)
    s.f(106,70,-81,106,72,-81,PLASTER)
    s.put(106,73,-81,SLATE)
    s.flat(106,-80,106,-78,SLAB,73)
    s.put(106,73,-77,'air')
    s.put(105,72,-78,hx)
    s.flat(104,-79,104,-78,STONE)
    # 山门与小间不共门扇。三间窄门各收向一边，东耳的北口、南口相反。
    # 开向取地盘，木色、抹头、挑檐与扇数为格网表达。
    for u,v,q,face in ((104,-78,1,'east'),(104,-35,-1,'west'),(86,-33,1,'west')):
        leaf='[facing='+face+',open=true]'
        s.put(u,69,v,'dark_oak_trapdoor'+leaf)
        s.f(u,70,v,u,71,v,'spruce_trapdoor'+leaf)
        s.flat(u-1,v,u+1,v,'dark_oak_log[axis=x]',72)
        for x in (u-1,u+1):
            s.put(x,72,v+q,'spruce_stairs[half=top,facing='+('north' if q>0 else 'south')+']')
        s.put(u,72,v+q,'spruce_slab[type=top]')
        s.flat(u-1,v-q,u+1,v-q,hx,72)
    # 明间各存两组收扇，不改柱线、门净宽、踏步和次间槛窗。
    for v,d in ((-81,1),(-75,-1),(-39,1),(-33,-1)):
        for u in (93,97):
            s.put(u,73,v+d,hz)
            s.put(u,72,v+d,'oak_trapdoor[open=true,facing='+('east' if u==93 else 'west')+']')
        s.flat(94,v+d,96,v+d,'spruce_slab[type=top]',73)

    # 吉祥所，北端仅东外列出一小格。原门柱在西面偏南，勒脚与三间房北山相抵。
    # 两道山边墨线只作墙身与收头，北侧窄路与南侧既有门口均不落柱。
    s.flat(384,-53,384,-49,SLAB,74)
    s.flat(385,-53,385,-49,'dark_oak_log[axis=z]',73)
    for v in (-53,-51,-49):
        s.put(384,73,v,'spruce_stairs[half=top,facing=east]')
    for v in (-52,-50):
        s.put(384,73,v,'spruce_slab[type=top]')
    s.flat(385,-51,385,-49,'dark_oak_log[axis=z]',72)
    # 挑檐不及北墙口，小间山内一架，南沿共用三间房山墙。未定床柜，无另造陈设。
    s.flat(386,-52,388,-52,hx,72)
    s.flat(386,-51,388,-50,'spruce_slab[type=top]',73)
    for u in (386,388):
        s.put(u,72,-51,'spruce_stairs[half=top,facing=north]')
        s.put(u,72,-50,'spruce_stairs[half=top,facing=south]')


def jixiang_lane_annex(s):
    '''图12东外列北山接一小格，西面短口。取西向单室，不据值房名目定职守。'''
    f=s.f
    s.flat(385,-53,389,-49,BRICK)
    for u in (385,389):
        s.flat(u,-53,u,-49,BRICK,69)
        f(u,70,-53,u,72,-49,PLASTER)
        s.flat(u,-53,u,-49,'spruce_log[axis=z]',73)
    for v in (-53,-49):
        if v==-53:
            s.flat(386,v,388,v,BRICK,69)
            f(386,70,v,388,72,v,PLASTER)
        for u in (385,389):
            s.put(u,69,v,STONE)
            f(u,70,v,u,72,v,'stripped_spruce_log')
        s.flat(385,v,389,v,'spruce_log[axis=x]',73)
    # 小间偏南开门，门口通东厢后巷。南面借三间房的山墙，东端旧墙门仍可通。
    s.flat(385,-50,385,-49,STONE)
    s.put(385,72,-49,'spruce_log[axis=z]')
    s.put(385,72,-50,'spruce_log[axis=z]')
    for v,d in ((-50,'south'),(-49,'north')):
        f(385,69,v,385,71,v,'dark_oak_trapdoor[facing='+d+',open=true]')
    for u in range(385,390):
        k=abs(u-387)
        s.flat(u,-53,u,-49,'spruce_log[axis=z]' if k==0 else SLATE,74)
        if k<2:
            s.flat(u,-53,u,-49,SLATE if not k else SLAB,75)
    s.flat(387,-53,387,-49,SLAB,76)
    s.flat(378,-49,384,-49,BRICK)
    s.flat(383,-50,384,-50,STONE)


def jixiang_court_wicket(s):
    '''库南小院东墙的门线朝里收，西侧旧口不动。仅在两排短屋和东墙已就位时落扇。'''
    if not all(s.b.get(s.x+311,71,s.z+v)=='stripped_spruce_log' for v in (-68,-64)):
        return
    for v,d in ((-67,'south'),(-65,'north')):
        s.f(310,69,v,310,71,v,'spruce_trapdoor[facing='+d+',open=true]')
        s.put(311,68,v,STONE)
    for v in (-68,-64):
        s.put(310,69,v,STONE)
        s.f(310,70,v,310,71,v,FRAME)
        s.put(312,69,v,'smooth_stone_slab')
    s.flat(310,-67,310,-65,'dark_oak_log[axis=z]',72)
    s.put(311,68,-66,STONE)


def jixiang_inner_gate(s):
    """一间垂花门，门两翼接横廊。以门柱承挑枋，反垂的端柱下不落地。"""
    x=353
    for q in (-1,1):
        s.flat(x+18*q,-52,x+5*q,-50,BRICK)
        # 样002-12横廊止于转角。两端山外通夹道，墙不横越巷口。
        # 垂花门两侧的单廊。南沿有墙，北沿向院内开敞。
        s.walk(x+18*q,-51,x+4*q,-51,3)
        s.f(x+4*q,70,-50,x+19*q,70,-50,BRICK)
        s.f(x+4*q,71,-50,x+19*q,73,-50,PLASTER)
        for j in (5,10,15,19):
            s.f(x+q*j,70,-50,x+q*j,73,-50,RED)
        # 西、东厢一侧可下台。保证转角两边均能从廊下走。
        s.flat(x+17*q,-58,x+19*q,-53,BRICK,69)
        s.flat(x+20*q,-58,x+20*q,-56,'stone_brick_stairs[facing='+('east' if q<0 else 'west')+']',69)
        s.f(x+19*q,70,-58,x+19*q,72,-56,'air')
        s.flat(x+20*q,-58,x+(35 if q<0 else 31)*q,-56,BRICK)
    major(s,x,-51,4,3,1,6,1,'porch')
    for q in (-1,1):
        a=x+q*3
        s.flat(a,-53,a,-47,FRAME+'[axis=z]',75)
        s.f(a,73,-47,a,74,-47,RED)
        s.put(a,72,-47,'dark_prismarine_slab[type=top]')
        s.put(a,74,-46,'dark_oak_stairs[facing=north,half=top]')
        s.put(a,75,-46,GREEN)
        s.f(a,70,-53,a,73,-53,RED)
        s.f(a,70,-52,a,72,-52,'mangrove_planks')
        s.put(x+q*2,75,-48,FRAME)
        s.put(x+q*2,74,-48,'lantern[hanging=true]')
        s.flat(x+q*6,-52,x+q*4,-50,STONE,69)
        s.f(x+q*6,70,-51,x+q*4,73,-51,'air')
    s.flat(x-3,-53,x+3,-53,GREEN,74)
    s.flat(x-2,-46,x+2,-46,'polished_diorite_stairs[facing=north]',69)
    s.flat(x-2,-56,x+2,-56,'polished_diorite_stairs[facing=south]',69)


def jixiang_paving(s,z):
    """厢门在前廊中间一间。十字甬路仅取复原图40所示走向。"""
    x=353
    s.flat(x-15,z-1,x+15,z+1,BRICK)
    for q in (-1,1):
        rear=x+q*27
        s.f(rear,70,z-6,rear,70,z+6,BRICK)
        s.f(rear,71,z-6,rear,73,z+6,PLASTER)
        s.flat(rear,z-6,rear,z+6,'spruce_planks',74)
        for d in (-3,3):
            s.f(rear,70,z+d,rear,74,z+d,'stripped_spruce_log')
        for d in (-5,5):
            s.flat(rear,z+d-1,rear,z+d+1,GLASS,73)
            s.flat(x+q*19,z+d-1,x+q*19,z+d+1,'spruce_planks',71)
        s.flat(x+q*29,z-2,x+q*29,z+2,'air',69)
        # 山脚小阶沿山墙进出，与厢门正面入院的方向分开。
        if q<0:
            s.flat(rear-1,z+9,rear+1,z+9,'stone_brick_stairs[facing=north]',69)
        s.flat(x+q*16,z-1,x+q*16,z+1,'stone_brick_stairs[facing='+('east' if q>0 else 'west')+']',69)
        s.f(x+q*17,70,z-1,x+q*17,73,z+1,'air')
        s.flat(x+q*17,z-1,x+q*19,z+1,STONE,69)
        s.flat(x+q*3,z-1,x+q*3,z+1,STONE)


def fuchun_east_link(s):
    """样002-12楼东与竹林清响之间。两间贴建，南面东间留口，西边留一窄步。"""
    x=255
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    # 原横廊止在这里。北墙平楼后檐，南墙抵跨院西口以北，不让园墙穿堂。
    s.f(x+34,69,-229,x+47,76,-220,'air')
    s.flat(x+33,-229,x+47,-219,BRICK,69)
    s.flat(x+48,-222,x+48,-220,BRICK,69)
    s.flat(x+37,-228,x+47,-221,'spruce_planks',69)
    for v in (-229,-220):
        s.f(x+36,70,v,x+47,73,v,PLASTER)
        s.flat(x+36,v,x+47,v,BRICK,70)
        s.flat(x+36,v,x+48,v,hx,74)
        for a in (36,42,48):
            s.put(x+a,70,v,PALE)
            s.f(x+a,71,v,x+a,74,v,RED)
    for u in (36,48):
        s.f(x+u,70,-228,x+u,74,-221,PLASTER)
        s.flat(x+u,-228,x+u,-221,BRICK,70)
    for u in (36,42,48):
        s.flat(x+u,-229,x+u,-220,hz,74)
    # 两间内通，无据不作寝处或另立题额。后檐沿北侧两段短画留高窗。
    for a in (39,45):
        s.flat(x+a-1,-229,x+a+1,-229,hx,71)
        s.f(x+a-1,72,-229,x+a+1,73,-229,GLASS)
        s.put(x+a,73,-229,'spruce_fence')
        s.flat(x+a-2,-229,x+a+2,-229,hx,74)
    # 图12门线以西还有短画，与两间后墙的单点相似。依窗处理，低处仍封，不在西间另开门。
    s.flat(x+38,-220,x+40,-220,hx,71)
    s.f(x+38,72,-220,x+40,73,-220,GLASS)
    s.put(x+39,73,-220,'spruce_fence')
    # 东格短分扇南开向夹院，西格未见同样门迹。
    s.f(x+44,70,-220,x+46,73,-220,'air')
    for d in (-1,1):
        u=x+45+2*d
        side='[open=true,facing='+('west' if d>0 else 'east')+']'
        for v in (-221,-220):
            s.put(u,70,v,'dark_oak_trapdoor'+side)
            s.f(u,71,v,u,73,v,'oak_trapdoor'+side)
    s.flat(x+43,-220,x+47,-220,hx,74)
    s.flat(x+37,-228,x+47,-221,'spruce_planks',75)
    s.flat(x+36,-225,x+48,-225,hx,74)
    s.put(x+42,73,-225,'lantern[hanging=true]')
    # 山面压在两屋交缝内。九格檐距，双脊瓦线，东山借正房西梢墙收头。
    for v in range(-230,-218):
        k=min(v+230,-219-v)
        h=75+k//2
        s.flat(x+35,v,x+47,v,SLATE,h-1 if k==0 else h)
        if k==0:
            s.flat(x+35,v,x+47,v,SLAB,h)
        elif k>=2:
            s.flat(x+35,v,x+47,v,SLATE,h-1)
        if k%2:s.flat(x+35,v,x+47,v,'polished_deepslate' if k==5 else SLAB,h+1)
        for u in (36,47):
            if k>=2:s.f(x+u,75,v,x+u,h-1,v,BRICK)
            if k>=1:s.put(x+u,h,v,'polished_deepslate')
    # 西窄步尽端北收，保留楼东山前廊折进西口的路径。
    s.f(x+33,70,-229,x+35,73,-229,PLASTER)
    s.flat(x+33,-229,x+35,-229,hx,74)
    s.flat(x+33,-229,x+35,-220,'spruce_planks',75)
    s.flat(x+33,-229,x+34,-220,SLATE,76)
    for i in (-225,-220):s.flat(x+33,i,x+36,i,hx,74)
    for i in (-219,-218,-217,-216):
        s.flat(x+33,i,x+42,i,BRICK,69)
    s.flat(x+32,-219,x+42,-219,hx,74)
    s.flat(x+33,-219,x+42,-219,SLATE,75)
    s.flat(x+33,-218,x+42,-218,SLAB,75)
    s.put(x+37,70,-219,STONE)
    s.f(x+37,71,-219,x+37,73,-219,FRAME)
    # 楼前廊往东到图中折口，木柱收在南沿。两步窄院往北与附屋错开。
    s.flat(x+33,-215,x+39,-213,BRICK,69)
    s.flat(x+32,-213,x+40,-213,hx,74)
    s.flat(x+32,-216,x+40,-216,hx,74)
    s.flat(x+33,-216,x+39,-213,SLATE,75)
    s.flat(x+33,-215,x+39,-214,SLAB,76)
    s.flat(x+33,-217,x+39,-217,SLAB,75)
    s.flat(x+33,-212,x+39,-212,SLAB,75)
    for a in (36,40):
        s.put(x+a,70,-213,STONE)
        s.f(x+a,71,-213,x+a,73,-213,FRAME)
        s.flat(x+a,-216,x+a,-213,hz,74)
    s.put(x+35,73,-216,'lantern[hanging=true]')
    s.flat(x+33,-218,x+43,-217,'polished_andesite',69)
    s.flat(x+44,-219,x+46,-219,STONE,69)
    s.flat(x+45,-218,x+46,-218,'stone_brick_stairs[facing=north]',69)
    s.put(x+44,69,-218,BRICK)
    # 西口原阶仍通。图上只标半圆，东端折肩为缩写的门洞，门顶轮廓推拟。
    for v in (-219,-213):
        s.f(x+48,70,v,x+48,72,v,PLASTER)
        s.put(x+48,69,v,BRICK)
    s.flat(x+48,-219,x+48,-213,BRICK,73)
    s.flat(x+48,-219,x+48,-213,SLAB,74)
    for v in (-218,-214):
        s.put(x+48,72,v,'stone_brick_stairs[half=top,facing='+('north' if v==-218 else 'south')+']')
        s.put(x+48,69,v,BRICK)
    s.f(x+48,69,-212,x+48,72,-212,PLASTER)
    s.put(x+48,73,-212,SLATE)
    s.flat(x+48,-217,x+52,-215,BRICK,68)


def zhulin_court(s):
    """样002-12。富春楼东出跨院，五间前后廊，院南三间，东侧曲折相接。"""
    x=319
    timber='stripped_spruce_log'
    across='spruce_log[axis=x]'
    along='spruce_log[axis=z]'
    # 图12两座明间在同一条线上。南屋朝北一面退进一檩，两面均有槅扇符号。
    for big,z,r,cols in ((True,-231,7,(-16,-10,-3,3,10,16)),
                         (False,-206,5,(-10,-3,3,10))):
        edge=cols[-1]
        north=z-r
        south=z+r
        back=north+(3 if big else 2)
        front=south-(3 if big else 0)
        s.room(x,z,2*edge+1,2*r+1,len(cols)-1,'s','garden' if big else 'service',
               'juan' if big else 'gable',h=6,furniture=False,eave=2 if big else 1)
        s.f(x-edge,70,north,x+edge,74,south,'air')
        for u in cols:
            s.flat(x+u,north,x+u,south,along,75)
        for line in dict.fromkeys((north,back,front,south)):
            s.flat(x-edge,line,x+edge,line,across,75)
            s.flat(x-edge,line,x+edge,line,'spruce_planks',74)
            for u in cols:
                a=x+u
                s.put(a,70,line,STONE)
                s.f(a,71,line,a,74,line,RED if big and line in (north,south) else timber)
                for q in (-1,1):
                    if abs(u+q)<edge:
                        face='west' if q>0 else 'east'
                        s.put(a+q,74,line,'spruce_stairs[half=top,facing='+face+']')
        for q in (-1,1):
            a=x+edge*q
            s.flat(a,back+1,a,front-1,BRICK,70)
            s.f(a,71,back+1,a,74,front-1,PLASTER)
            s.f(a,70,z,a,74,z,timber)
            for line in (back,front):
                for u in range(2,edge):
                    if u in cols:continue
                    a=x+u*q
                    if u==2:
                        s.f(a,70,line,a,73,line,FRAME)
                        # 楣下靠扇框，一侧内折。北屋开三格直贯南北。
                        s.f(a,70,line+(1 if line==back else -1),a,73,line+(1 if line==back else -1),
                            'spruce_trapdoor[open=true,facing='+('west' if q>0 else 'east')+']')
                    else:
                        s.put(a,70,line,BRICK)
                        s.put(a,71,line,'spruce_planks')
                        s.f(a,72,line,a,73,line,FRAME if u in (6,13) else GLASS)
            # 围合槛墙，不将梢间当作寝间。两头沿山置一张低案。
            u=x+q*(edge-2)
            s.put(u,70,z-1,timber)
            s.put(u,70,z+1,timber)
            s.put(u,70,z,'spruce_slab[type=top]')
            if big:
                s.put(u,71,z,'flower_pot' if q>0 else 'birch_slab')
                s.put(x+q*6,74,south-1,across)
                s.flat(x+q*6,south-2,x+q*6,south,along,75)
                s.put(x+q*6,73,south-1,'lantern[hanging=true]')
            line=z+q*(r+2)
            s.flat(x-3,line,x+3,line,'air',69)
            s.flat(x-2,line,x+2,line,'stone_brick_stairs[facing='+('north' if q>0 else 'south')+']',69)
            if big or q>0:s.flat(x-2,line+q,x+2,line+q,STONE)
        if big:
            # 保留原匾与衬枋的位置。
            s.flat(317,-223,321,-223,FRAME,75)
            plaque(s,319,75,-222,'竹林清響')
    # 东廊由五间南廊往南，转西抵三间北廊。北、南各留一道入院石阶。
    s.walk(337,-225,337,-210,3)
    s.walk(330,-210,337,-210,3)
    s.flat(335,-225,338,-225,BRICK,69)
    s.f(335,70,-225,337,73,-225,'air')
    s.f(329,70,-210,337,73,-210,'air')
    s.f(336,70,-225,338,73,-209,'air')
    s.f(330,70,-211,335,73,-209,'air')
    s.flat(338,-225,338,-209,'spruce_log[axis=z]',74)
    s.flat(336,-225,336,-212,'spruce_log[axis=z]',74)
    for v in (-224,-221,-217,-213,-211,-209):
        for u in (336,338):
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,73,v,timber)
            s.put(u,74,v,across)
    for v in (-225,-210):
        s.flat(335 if v==-225 else 329,v,337,v,across,74)
    for u in (331,334):
        for v in (-211,-209):
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,73,v,timber)
        s.flat(u,-211,u,-209,along,74)
    for v in (-219,-215):
        s.flat(335,v-1,335,v+1,'stone_brick_stairs[facing=east]',69)
        s.flat(334,v-1,334,v+1,STONE)
    s.flat(332,-208,333,-208,'stone_brick_stairs[facing=north]',69)
    s.flat(330,-207,333,-207,BRICK)
    # 富春楼侧沿用西口。三间西边短墙的门缝只按小院出入留设。
    s.wall(299,-211,308,-211,(304,),h=4)
    s.flat(300,-217,305,-215,BRICK)
    s.flat(300,-217,300,-215,'stone_brick_stairs[facing=west]',69)
    s.flat(298,-217,298,-215,STONE,69)
    s.flat(303,-215,305,-207,BRICK)
    # 两阶错缝的散水止于檐下，庭心照图留空。
    for u in range(301,334):
        for v in (-222,-213):
            if abs(u-x)>3 and (v==-222 or abs(u-x)<12):
                s.put(u,68,v,'andesite' if u%4 else STONE)
    for v in range(-221,-212):
        s.put(334,68,v,'polished_andesite' if v%3==0 else 'andesite')


def jixiang_hill_rooms(s):
    """样002-12，东山坳西一东三，西北另有一小间。东厢后仍留巷。"""
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'

    def house(axes,ridge,depth,head,doors):
        # 后檐无门记，前檐开口按西起各间。前窗、板扇色及脊高推配。
        lo,hi=axes[0],axes[-1]
        back,front=ridge-depth,ridge+depth
        s.flat(lo-1,back-1,hi+1,front+1,'andesite',69)
        s.flat(lo,back,hi,front,BRICK,69)
        s.f(lo,70,back,hi,head-1,back,PLASTER)
        for u in [lo,hi]+([axes[1]] if len(axes)>2 else []):
            s.f(u,70,back,u,head-1,front,BRICK)
            s.flat(u,back,u,front,hz,head)
        s.f(lo,70,front,hi,70,front,BRICK)
        s.f(lo,71,front,hi,head-2,front,'brown_stained_glass_pane')
        s.flat(lo,front,hi,front,hx,head-1)
        for u in axes:
            for z in (front,back):
                s.put(u,70,z,STONE)
                s.f(u,71,z,u,head-1,z,'stripped_spruce_log')
            s.flat(u,back-1,u,front+1,hz,head)
        for a,b in zip(axes,axes[1:]):
            if any(a<left<b for left,right in doors):
                continue
            # 槛窗随间分，不把跨数读成窗扇数。半格收檐，挑头落在柱中。
            s.flat(a+1,front,b-1,front,'spruce_log[axis=x]',71)
            s.f((a+b)//2,72,front,(a+b)//2,head-2,front,'stripped_spruce_log')
        for u in axes:
            for v,face in ((front+1,'north'),(back-1,'south')):
                s.put(u,head-1,v,'dark_oak_stairs[facing='+face+',half=top]')
        for u in range(lo+1,hi,2):
            for v in (front+1,back-1):
                s.put(u,head-1,v,'spruce_slab[type=top]')
        for a,b in doors:
            for u in (a-1,b+1):
                s.f(u,70,front,u,head-2,front,FRAME)
            s.f(a,70,front,b,head-2,front,'air')
            s.flat(a,front,b,front,'stripped_dark_oak_log[axis=x]',69)
            s.flat(a,front+1,b,front+1,STONE,69)
            s.flat(a,front+2,b,front+2,'stone_brick_stairs[facing=north]',69)
            s.flat(a,front,b,front,hx,head-1)
            # 板扇贴里，敞开的净口不置假门。
            for u,face in ((a-1,'east'),(b+1,'west')):
                s.f(u,70,front-1,u,head-2,front-1,
                    'spruce_trapdoor[facing='+face+',half=bottom,open=true]')
        for z in (back,front):
            s.flat(lo,z,hi,z,hx,head)
        for u in axes[1:-1]:
            s.flat(u,back+1,u,front-1,hz,head)
            for v,face in ((back+1,'north'),(front-1,'south')):
                s.put(u,head-1,v,'dark_oak_stairs[half=top,facing='+face+']')
        for side in (-1,1):
            face='north' if side>0 else 'south'
            for d in range(1,depth+2):
                z=ridge+side*d
                rise=depth+1-d
                h=head+1+rise//2
                if rise%2:
                    mat='deepslate_tile_stairs[facing='+face+']'
                else:
                    mat=SLAB
                s.flat(lo-1,z,hi+1,z,mat,h)
                if d<=depth:
                    s.flat(lo,z,hi,z,hx,h-1)
                    for u in (lo,hi):
                        if h>head+1:s.f(u,head,z,u,h-2,z,BRICK)
                        s.put(u,h-1,z,SLATE)
                        s.put(u+(-1 if u==lo else 1),h-1,z,'dark_oak_slab[type=top]')
            s.flat(lo-1,ridge+side*(depth+1),hi+1,ridge+side*(depth+1),hx,head)
        h=head+1+(depth+1)//2
        for u in (lo,hi):
            s.f(u,head,ridge,u,h-1,ridge,BRICK)
        s.flat(lo-1,ridge,hi+1,ridge,hx,h-1)
        s.flat(lo-1,ridge,hi+1,ridge,'polished_deepslate',h)
        for u in (lo-1,hi+1):
            s.put(u,h+1,ridge,SLAB)
        for a,b in doors:
            s.put((a+b)//2,head,ridge+depth-1,hz)
            s.put((a+b)//2,head-1,ridge+depth-1,'lantern[hanging=true]')

    house((351,357,363,369,375),-211,4,75,((354,355),(365,367)))
    house((344,349),-225,2,74,((346,347),))

    # 小横屋西南有短隔，南抵后罩檐柱。西让两格，避开既有后阶和背巷横路。
    for u,v in [(350,-207)]+[(349,z) for z in range(-207,-196)]:
        if -201<=v<=-199:
            continue
        s.f(u,69,v,u,70,v,'cobblestone')
        s.f(u,71,v,u,72,v,BRICK if v in(-202,-198) else PLASTER)
        s.put(u,73,v,SLATE)
        s.put(u,74,v,SLAB)
    for v in (-202,-198):
        s.put(349,69,v,STONE)
        s.f(349,70,v,349,72,v,FRAME)
    s.flat(349,-201,349,-199,STONE)
    s.flat(349,-202,349,-198,hz,73)
    for u,face in ((348,'east'),(350,'west')):
        s.flat(u,-202,u,-198,'dark_oak_slab[type=top]',73)
        s.flat(u,-202,u,-198,'deepslate_tile_stairs[facing='+face+']',74)
    s.flat(349,-202,349,-198,SLATE,74)
    s.flat(349,-202,349,-198,SLAB,75)

    # 图35、40的山嘴沿西北至东南收细。只叠院界内现成平地，桥头、外河与陡坎不移。
    for i,(left,right) in enumerate(((370,374),(369,376),(369,378),(368,379),(369,380),
            (369,381),(369,381),(368,382),(369,383),(370,384),(370,384),(371,385),
            (371,385),(372,385),(372,384),(374,384),(375,383),(376,383),(377,383),
            (379,382),(380,382))):
        v=-241+i
        for u in range(left,right+1):
            thick=min(u-left+1,right-u+1,i+1,21-i)
            h=69+min(4,(thick*2+i%3-1)//3)
            if h>69:s.f(u,69,v,u,h-1,v,'dirt')
            s.put(u,h,v,'grass_block')
    for u,v in [(369,-237),(370,-236),(369,-235),(370,-235),(369,-234),(368,-233),
                (372,-228),(373,-228),(373,-227),(373,-226),(377,-223),(378,-223)]:
        for h in range(69,74):
            if s.b.get(s.x+u,h,s.z+v)=='grass_block':
                s.put(u,h,v,'andesite' if (u+v)%3 else 'tuff')
                if (u-v)%3:s.put(u,h+1,v,'andesite_slab')
                break

    # 沿后房上侧的山嘴收脚，零散石块止于既有过道东沿。坡脚圆折不下临水面。
    for u,v,top in [(368,-239,69),(367,-237,69),(368,-238,69),(368,-237,70),
                    (368,-236,70),(367,-236,69),(367,-235,69),(368,-235,69),
                    (368,-234,69),(369,-231,69),(370,-229,69),(372,-226,69),
                    (374,-223,69),(375,-222,69),(376,-222,69),(376,-221,69)]:
        if not s.b.get(s.x+u,69,s.z+v):
            s.f(u,69,v,u,top,v,'tuff' if (u+v)%3 else 'andesite')
            if (u-v)%2:s.put(u,top+1,v,'andesite_slab')

    # 从旧北门绕开山脚，接入单间和竹林清响东廊。只铺脚下，门槛、过门横路不提级。
    def pave(x,z,X,Z,edge=False):
        for u in range(x,X+1):
            for v in range(z,Z+1):
                if not s.b.get(s.x+u,68,s.z+v) and not s.b.get(s.x+u,69,s.z+v):
                    t=('gravel','coarse_dirt','andesite')[(u+2*v+u*v)%3] if edge else BRICK
                    s.put(u,68,v,t)
    pave(351,-242,359,-241,True)
    pave(341,-232,358,-231,True)
    pave(340,-230,341,-221,True)
    pave(342,-222,343,-221,True)
    pave(350,-224,356,-223,True)
    pave(350,-222,351,-221,True)
    pave(348,-222,349,-221,True)
    pave(346,-219,347,-203)
    pave(339,-214,345,-213)
    pave(337,-215,338,-214)
    pave(345,-204,348,-201)
    pave(349,-201,367,-200)
    pave(354,-204,355,-202)
    pave(365,-204,367,-202)
    jixiang_hill_side(s)


def jixiang_hill_side(s):
    """样017-4-2、故宫书00003892。山口短纵屋在山坳横屋以北、河西五间以西。"""
    # 西靠现成山脚。东壁与原院墙间留两格，北面一格落水，南侧下到旧墙口。
    b=s.b
    put,fill=b.set,b.fill
    def vacant(x,h,z):
        return b.get(x,h,z) in (None,'air')
    post='stripped_spruce_log'
    beam='spruce_log[axis=x]'
    rail='dark_oak_log[axis=z]'
    rows=(2262,2266,2269,2273)
    for x in range(1679,1685):
        for z in range(2262,2274):
            if vacant(x,69,z):
                put(x,69,z,'cobblestone' if x in (1679,1684) else BRICK)
            if vacant(x,70,z):
                put(x,70,z,BRICK if x in (1679,1684) or z in (2262,2273) else 'spruce_planks')
    for z in (2262,2273):
        fill(1680,71,z,1683,71,z,BRICK)
        fill(1680,72,z,1683,74,z,PLASTER)
        fill(1680,76,z,1683,76,z,WOOD)
        fill(1681,77,z,1682,77,z,BRICK)
    fill(1679,71,2263,1679,71,2272,BRICK)
    fill(1679,72,2263,1679,74,2272,PLASTER)
    for x in (1679,1684):
        fill(x,75,2262,x,75,2273,rail)
        for z in rows:
            if vacant(x,70,z):
                put(x,70,z,'andesite')
            put(x,71,z,'polished_andesite')
            fill(x,72,z,x,74,z,post)
    for z in rows:
        fill(1678,75,z,1685,75,z,beam)
        if z not in (2262,2273):
            for x in (1680,1683):
                put(x,76,z,WOOD)
        for x,f in ((1678,'east'),(1685,'west')):
            put(x,74,z,'spruce_stairs[facing='+f+',half=top]')
    # 三格间界清楚。朝东中间留口及次间窗槛为避山的推配，不在背面凿门。
    for z in (2263,2270):
        fill(1684,71,z,1684,71,z+2,BRICK)
        fill(1684,72,z,1684,73,z+2,'brown_stained_glass_pane')
        fill(1684,72,z+1,1684,73,z+1,post)
        fill(1684,74,z,1684,74,z+2,rail)
    fill(1684,70,2267,1684,70,2268,rail)
    fill(1684,74,2267,1684,74,2268,rail)
    for z,f in ((2266,'south'),(2269,'north')):
        fill(1683,71,z,1683,73,z,'spruce_trapdoor[half=bottom,open=true,facing='+f+']')
    # 两坡小灰瓦，南北出挑一格。半级小脊与后山、纵屋分开。
    for x in range(1678,1686):
        d=min(x-1678,1685-x)
        y=76+d//2
        fill(x,y,2261,x,y,2274,SLATE if d%2 else SLAB)
        if d==3:
            fill(x,y+1,2261,x,y+1,2274,SLAB)
            fill(x,76,2261,x,76,2274,rail)
        if d==2:
            fill(x,76,2261,x,76,2274,rail)
    # 阶台沿墙，南北两向均下到原高，不挑入西岸溪床。
    for x in (1685,1686):
        fill(x,69,2265,x,69,2270,BRICK)
        fill(x,70,2266,x,70,2269,STONE)
        for z,h,f in ((2264,69,'south'),(2265,70,'south'),
                      (2270,70,'north'),(2271,69,'north')):
            put(x,h,z,'stone_brick_stairs[facing='+f+']')
    # 样图东边线在南山外有一短折，依贴山短墙接至石脚，不延成夹墙。
    for z in range(2274,2278):
        fill(1684,69,z,1684,70,z,BRICK)
        fill(1684,71,z,1684,72,z,PLASTER if z!=2277 else 'andesite')
        put(1684,73,z,SLATE)
        put(1684,74,z,SLAB)
    for x,z,h in ((1682,2275,1),(1683,2275,2),(1683,2276,2),(1682,2276,1),
                  (1683,2277,1),(1682,2278,1),(1684,2278,1)):
        fill(x,69,z,x,68+h,z,'tuff' if (x+z)%2 else 'andesite')
        if z%2:put(x,69+h,z,'andesite_slab')
    # 厢后旧土路止于后房。接至北横门与三间的阶下。外坡只收门前两段。
    for z in range(2272,2284):
        for x in (1685,1686):
            put(x,68,z,STONE if z<=2273 else ('andesite' if (z+x)%3 else 'gravel'))
    for z in range(2286,2305):
        for x in (1679,1680):
            put(x,68,z,'gravel' if z%5==x%3 else 'coarse_dirt')
    for x in range(1681,1685):
        fill(x,68,2286,x,68,2287,'andesite')
    for z in range(2289,2296):
        put(1689,68,z,'gravel' if z<2292 else 'coarse_dirt')
    for z in range(2408,2416):
        put(1689,68,z,'gravel' if z>2412 else 'coarse_dirt')


def jixiang(s):
    # 东路吉祥所。四院一门，长库房隔开中路。北有林清响跨院。
    s.land(297,-246,391,-22)
    s.wall(298,-240,298,-32,(-216,-69,-39))
    s.wall(303,-245,391,-245,(352,))
    s.wall(391,-245,391,-24,(-52,-85,-218))
    zhulin_court(s)
    fuchun_east_link(s)
    jixiang_hill_rooms(s)
    jixiang_store(s)
    jixiang_store_north(s)
    s.flat(351,-215,355,-21,BRICK)
    for i in range(4):
        z=-191+i*35
        s.room(353,z,31,11,5,'s','study','juan',furniture=False)
        for q in (-1,1):
            u=353+q*23
            s.room(u,z+17,15,9,3,'w' if q>0 else 'e','service','gable',eave=1)
            # 每院由两侧抄手游廊接厢房前檐。图12南门在第四院轴上。
            a=353+q*18
            end=z+35 if i<3 else -51
            s.walk(u,z,353+q*16,z,3)
            s.walk(a,z,a,end,3)
            s.flat(a,z+16,u-q*4,z+18,STONE,69)
            # 样002-12未载室内器用。皇子、妃嫔暂厝之处不配成日常起居室。
            s.flat(353+q*3,z,353+q*15,z,FRAME,74)
        jixiang_paving(s,z+17)
        if i%2:
            # 厢房明间相对。原示意树两株恰压在横甬路南缘。
            # 同种同形退入本院草地，不向西库或东厢后巷增路。
            s.tree(363,z+21,429+i,True,6)
    jixiang_inner_gate(s)
    jixiang_lanes(s)
    s.mark('吉祥所',353,-68)
    for x,w,n in [(207,89,15),(291,73,13),(378,29,5),(336,15,3)]:
        s.room(x,-24,w,9,n,'n','service','gable',eave=1)
    major(s,353,-24,9,4,3,6,1,'porch')
    s.wall(160,0,391,0,(213,353),h=6,main=True)
    s.flat(160,-13,390,-10,BRICK)
    s.flat(351,-36,355,5,BRICK)
    s.flat(211,-31,215,5,BRICK)
    s.f(211,69,-30,215,74,-18,'air')
    s.flat(211,-32,215,-17,BRICK)
    for x in range(177,384,37):
        if min(abs(x-213),abs(x-353))>8:
            s.tree(x,-7,x,tall=8)
    jixiang_south_detail(s)
    jixiang_wing_joinery(s)
    jixiang_court_wicket(s)
    jixiang_gate_returns(s)
    jixiang_north_saddle148(s)
    feiyun_crosswall(s)
    qinzheng_south_bays(s)
    jixiang_east_foot161(s)


def jixiang_east_foot161(s):
    """吉祥所外门以东五间。书00003892校贴山，样002-12校中格两面短框。"""
    b = s.b
    # 外门东山与倒座西山间不穿巷。收在两道檐线以内，南北檐下仍通。
    b.fill(1659,70,2476,1659,70,2484,BRICK)
    b.fill(1659,71,2476,1659,73,2484,PLASTER)
    b.fill(1659,74,2476,1659,74,2484,'dark_oak_log[axis=z]')
    b.fill(1659,75,2477,1659,75,2483,SLATE)
    # 原纵墙及两侧瓦挑穿到室内。墙止北檐，东折接山柱，保留贴山木器和屋顶。
    b.fill(1686,74,2477,1687,74,2480,'air')
    b.fill(1687,71,2477,1687,73,2480,'air')
    b.fill(1687,70,2477,1687,70,2478,'air')
    b.set(1688,70,2475,BRICK)
    b.fill(1688,71,2475,1688,72,2475,PLASTER)
    # 以中格内收门框示短记。南面照旧阶宽度的一部分接横路，平铺不加级。
    for z in (2476,2484):
        for x in (1672,1676):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,72,z,'stripped_spruce_log')
        b.fill(1672,73,z,1676,73,z,'dark_oak_log[axis=x]')
    b.fill(1673,68,2487,1675,68,2490,BRICK)


def feiyun_crosswall(s):
    """故宫书00003892及样002-12。飞云轩前山南界与长排背墙分立。"""
    b=s.b
    def lay(x,y,z,m):
        if (b.get(x,y,z) or 'air')=='air':
            b.set(x,y,z,m)
    def wall(x,z):
        for y,m in enumerate(('cobblestone',BRICK,PLASTER,PLASTER,PLASTER,SLATE,SLAB),69):
            lay(x,y,z,m)
    # 北段贴石脚。东头让出原蹬道和宽三格的旧转角，墙脚收进东山肩。
    for x in range(1454,1500):
        if not 1478<=x<=1484:
            wall(x,2466)
    for z in range(2462,2466):
        wall(1499,z)
    for x in (1506,1507):
        wall(x,2458)
    # 书00003892南墙西端另有一笔矮石，主石组仍留北侧的空隙。
    a,t,m='andesite','tuff','mossy_cobblestone'
    cap,lip='andesite_slab','mossy_cobblestone_slab'
    for x,z,stack in ((1458,2465,(cap,)),(1459,2465,(t,cap)),
                      (1460,2465,(a,m,cap)),(1461,2465,(m,t)),(1462,2465,(lip,)),
                      (1463,2465,(a,)),(1459,2464,(lip,)),(1460,2464,(t,)),
                      (1461,2464,(a,cap)),(1462,2464,(t,))):
        for y,mat in enumerate(stack,69):
            lay(x,y,z,mat)
    # 样002-12门符南北压短，作单间小墙门。中三格通，瓦额两边各挑一格。
    axis=1481
    hx='dark_oak_log[axis=x]'
    for x in range(axis-3,axis+4):
        r=abs(x-axis)
        if r>=2:
            for y,m in enumerate((PALE,FRAME,FRAME,FRAME) if r==2 else (BRICK,BRICK,PLASTER,PLASTER),69):
                lay(x,y,2466,m)
        for y in (73,74):
            lay(x,y,2466,hx)
        for z,face in ((2465,'south'),(2467,'north')):
            lay(x,75,z,'deepslate_tile_stairs[facing='+face+']')
            if r in (2,3):
                lay(x,74,z,'dark_oak_stairs[half=top,facing='+face+']')
        lay(x,75,2466,SLATE)
        lay(x,76,2466,'polished_deepslate' if r==3 else 'polished_deepslate_slab')
    for dx,f in ((-1,'east'),(1,'west')):
        lay(axis+dx,72,2466,'dark_oak_stairs[half=top,facing='+f+']')
        for y in range(69,73):
            lay(axis+dx*2,y,2465,'dark_oak_trapdoor[facing='+f+',open=true]')
    # 原踏石向东转入垂花门，保留全部原脚位。窄路外缘补齐一列。
    for x in range(1480,1503):
        b.set(x,68,2467,BRICK if x>1482 else STONE)
    for z in range(2462,2467):
        b.set(1503,68,z,BRICK)
    for x in (1505,1506):
        b.set(x,68,2462,STONE)
    # 房北另见一条横界。折入旧东西界墙，沿垂花门南墙原末格向东错一格。
    for x in range(1454,1595):
        wall(x,2472 if x<=1506 else 2473)
    # 图40甬道西支止于旧廊窗下，依现有门口标高保留玻璃和下槛。
    for x in range(1454,1483):
        for z in (2469,2470):
            lay(x,68,z,BRICK)
    for x in range(1480,1483):
        lay(x,68,2468,BRICK)


def qinzheng_south_bays(s):
    """书00003892与样1203校南排跨数，南面短框据样002-12分段换算。"""
    b=s.b
    put=b.set
    beam='dark_oak_log[axis=x]'
    tie='dark_oak_log[axis=z]'
    # 现有西头 X1459，垂花门墙南折约X1506，库西墙X1594，吉祥所外门西山X1640。
    axes=(1459,1467,1475,1483,1490,1498,1506,1514,1522,1530,1538,1546,
          1554,1562,1570,1578,1586,1594,1603,1612,1621,1630,1639)
    openings=(1471,1486,1518,1550,1574,1616)
    # 用相邻普通房瓦面接两处山缝，旧屋梁下陈设和灯位全留。
    for x in (1547,1548,1549,1550,1551,1623,1624,1625):
        for z in range(2475,2486):
            for y in range(75,80):
                m=b.get(1462,y,z) or 'air'
                if m!='air' or b.get(x,y,z):
                    put(x,y,z,m)
    for x in (1547,1551,1623,1625):
        b.fill(x,70,2477,x,74,2483,'air')
    for x in range(1459,1640):
        for z in range(2475,2486):
            if (b.get(x,69,z) or 'air')=='air' or x in (1548,1550,1624):
                put(x,69,z,'andesite' if z in (2475,2485) else BRICK)
        # 收起通用房原中门踏步，南面六口各对石阶。
        for z in (2474,2486):
            if (b.get(x,69,z) or '').startswith('stone_brick_stairs'):
                put(x,69,z,'air')
        for z in (2476,2484):
            put(x,74,z,beam)
            if x in axes:
                put(x,70,z,PALE)
                b.fill(x,71,z,x,73,z,'stripped_spruce_log')
            else:
                put(x,70,z,BRICK)
                b.fill(x,71,z,x,73,z,PLASTER)
        if x in axes:
            b.fill(x,74,2477,x,74,2483,tie)
            put(x,75,2480,'stripped_spruce_log')
    # 南侧各小路在前横路汇合，入口处接原路，不切原南墙或动外树。
    for mid in openings:
        for x in range(mid-1,mid+2):
            for z in range(2487,2491):
                if (b.get(x,68,z) or 'air')=='air':
                    put(x,68,z,BRICK)
    # 门前西长列在库墙处与五间小列分界。东五间中央南北各有短框。
    for x in (1459,1594):
        for z in range(2477,2484):
            put(x,70,z,BRICK)
            b.fill(x,71,z,x,73,z,PLASTER)
            put(x,74,z,tie)
    for a,c in zip(axes,axes[1:]):
        mid=(a+c)//2
        if mid not in openings:
            for x in range(mid-1,mid+2):
                put(x,71,2484,'white_stained_glass_pane')
                put(x,72,2484,'spruce_planks' if x==mid else 'white_stained_glass_pane')
                put(x,73,2484,beam)
            continue
        for z,face in ((2484,'north'),(2476,'south')) if mid==1616 else ((2484,'north'),):
            sign=1 if z==2484 else -1
            for x in range(mid-2,mid+3):
                if abs(x-mid)==2:
                    b.fill(x,70,z,x,73,z,FRAME)
                    continue
                b.fill(x,70,z,x,72,z,'air')
                put(x,73,z,beam)
                put(x,69,z+sign,'polished_andesite')
                put(x,69,z+sign*2,'stone_brick_stairs[facing='+face+']')
            for dx,f in ((-2,'east'),(2,'west')):
                b.fill(mid+dx,70,z-sign,mid+dx,72,z-sign,'dark_oak_trapdoor[open=true,facing='+f+']')


def jixiang_gate_returns(s):
    """样002-12。小院南面的相向夹房，内列北山接垂花门两翼，东外列背贴东墙。"""
    # 夹房后柱和廊南柱同轴，间隔一格。接在挑瓦下，不侵横廊和对房正面的巷口。
    for u in (336,370):
        s.put(u,69,-49,BRICK)
        s.put(u,70,-49,'andesite')
        s.f(u,71,-49,u,73,-49,PLASTER)
        s.put(u,74,-49,FRAME+'[axis=z]')

    # 样图东墙折到外列南山为止，北小间西向开口。三间的背面没有第二条通巷。
    # 只收后柱到墙身的一格，原北端侧口和南山外的横道均留。瓦下承接原四道挑头。
    s.flat(390,-49,390,-33,BRICK,69)
    s.flat(390,-49,390,-33,'cobblestone',70)
    s.f(390,71,-49,390,73,-33,PLASTER)
    for v in (-49,-33):
        s.put(390,70,v,'andesite')
        s.f(390,71,v,390,73,v,BRICK)
    for a,b in ((-47,-44),(-42,-39),(-37,-34)):
        s.flat(390,a,390,b,'spruce_log[axis=z]',74)


def jixiang_north_saddle148(s):
    """吉祥所后山口。样017-4-2见夹径两面石记，样002-12山脚绕横房。
    横屋和两处原口不移。南舌贴后檐与东山之间的空地收坡，分层和石材推拟。
    """
    b=s.b
    # 北出口在三间山侧，横房以北原横径从这里切过。土坡低于北山，
    # 西端散开，东头折向南；檐下留一格散水，背巷两格原土路不收窄。
    # 下列坐标取冻结格的绝对位置，止于房东 X1677。Z2284 仍为横径。
    rows=((2285,1663,1666),(2285,1674,1675),
          (2286,1656,1660),(2286,1662,1676),
          (2287,1654,1676),(2288,1674,1677),
          (2289,1674,1677),(2290,1675,1677),(2291,1675,1677),
          (2292,1675,1677),(2293,1675,1676),(2294,1676,1676))
    raised={(1664,2286),(1665,2286),(1670,2286),(1671,2286),
            (1672,2286),(1673,2286),(1673,2287),(1674,2287),
            (1675,2287),(1675,2288),(1676,2288),(1676,2289)}
    rock={(1656,2286),(1657,2286),(1663,2285),(1664,2285),(1665,2286),
          (1671,2286),(1672,2286),(1673,2286),(1674,2287),(1676,2288)}
    for z,left,right in rows:
        for x in range(left,right+1):
            top=70 if (x,z) in raised else 69
            if any(b.get(x,y,z) not in (None,'air') for y in range(69,top+1)):
                continue
            if b.get(x,68,z) in (None,'air','grass_block'):
                b.set(x,68,z,'dirt')
            if top==70:
                b.set(x,69,z,'tuff' if (x,z) in rock else 'dirt')
            cap='grass_block'
            if (x,z) in rock:
                cap='tuff' if x%3 else 'andesite'
            b.set(x,top,z,cap)
    for x,z,h in ((1654,2286,69),(1658,2285,69),(1662,2285,69),
                  (1665,2285,70),(1666,2285,70),(1668,2286,70),
                  (1674,2285,70),(1676,2287,70),(1677,2288,70),
                  (1677,2292,69),(1676,2295,69)):
        if b.get(x,h,z) in (None,'air'):
            b.set(x,h,z,'andesite_slab')

    # 两图的西南小框均朝东挑。南脚紧贴后阶，保留三格通口与旧踏，
    # 只托门内一面，不拿它作另立的影壁或夹墙门楼。
    for z in (2302,2306):
        b.set(1646,72,z,'dark_oak_stairs[half=top,facing=west]')
        b.set(1646,73,z,'spruce_log[axis=x]')
    b.fill(1646,73,2303,1646,73,2305,'dark_oak_log[axis=z]')
    # 砌到两端，不在旧通口脚下加槛。东厢后短横界据样002-12，
    # 末院北墙、小门、东厢北山与外墙各自落脚，不另起库房。
    for z in range(2297,2308):
        if not 2303<=z<=2305:
            b.set(1645,68,z,'polished_andesite' if z in (2302,2306) else 'cobblestone')
    b.set(1646,68,2297,'cobblestone')
    for x in range(1666,1677):
        b.set(x,68,2308,'cobblestone')
    for z in range(2309,2322):
        b.set(1676,68,z,'cobblestone')
    for x in range(1677,1688):
        if not 1679<=x<=1681:
            b.set(x,68,2320,'polished_andesite' if x in (1678,1682) else 'cobblestone')
    for x,z in ((1676,2308),(1676,2320),(1687,2320)):
        b.set(x,69,z,'polished_andesite')
    for z in (2319,2321):
        for x in (1677,1678,1682,1683,1684,1685,1686):
            if z==2321 and x<1679:  # 1091 线沿东厢外阶下转弯，保留原草肩。
                continue
            if b.get(x,68,z) in (None,'air','grass_block'):
                b.set(x,68,z,'andesite' if x in (1677,1686) else 'gravel')


def jixiang_side_returns(s):
    """样002-12吉祥所五间正房旁的短格。以南为首，第三院东侧仅折廊。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    def fill(u,h,v,material):
        if at(u,h,v)=='air':
            s.put(u,h,v,material)

    hx='dark_oak_log[axis=x]'
    hz='dark_oak_log[axis=z]'
    post='stripped_mangrove_log'

    # 转廊中线现比地坪高一格，端柱中间留一格半踏，东边落在夹院内，不凿厢后墙。
    for i,c in enumerate((-86,-121,-156,-191),1):
        for q in (-1,1):
            foot=353+q*24
            if at(foot-q,69,c)!=BRICK or at(foot-q,71,c-1)!=post:
                continue
            face='east' if q<0 else 'west'
            fill(foot,69,c,'polished_andesite_stairs[facing='+face+']')
            for v in (c-1,c+1):
                fill(foot,69,v,'smooth_stone_slab')
            for v in (c-1,c,c+1):
                fill(foot+q,68,v,'andesite')
            # 后檐处廊线折入院内。北院以外，靠山的一面留侧踏，西侧另接库后巷。
            if i<4:
                for v in (c-8,c-7):
                    fill(353+q*16,69,v,'stone_brick_stairs[facing='+('west' if q<0 else 'east')+']')
                    if q<0:
                        fill(333,69,v,'stone_brick_stairs[facing=east]')
            if i==3 and q>0:
                continue

            # 七处与五间正房共山。前缘收在旧横廊后枋，北院东侧借既有横墙。
            gable=353+q*15
            outer=gable+q*5
            front=c-1
            back=c-(6 if i<=2 else 5)
            through=(q>0 and i<=2)
            if at(gable+q,71,front)!=post or at(gable,71,c-3)!=PLASTER:
                continue
            for v in range(back,front+1):
                for j in range(1,6):
                    u=gable+q*j
                    fill(u,69,v,BRICK)
                    # 跨旧廊瓦与正房山面间的小缝，保留原檐、梁头及廊柱。
                    fill(u,75,v,SLATE)
                fill(outer+q,75,v,SLAB)
                fill(outer,74,v,hz)
                if v in (back,front):
                    for j in range(1,6):
                        fill(gable+q*j,74,v,hx)
                # 图40东边两处表达较简，依图12收框，留通廊，不推成封闭间。
                if through and back+1<v<front:
                    fill(outer,73,v,'spruce_slab[type=top]')
                    continue
                if v in (front,back):
                    fill(outer,70,v,PALE)
                    for h in range(71,74):
                        fill(outer,h,v,post)
                else:
                    fill(outer,70,v,'cobblestone')
                    for h in range(71,74):
                        fill(outer,h,v,PLASTER)
            if back==c-6 and not through:
                for h in (70,71,72):
                    fill(gable,h,back,PLASTER if h>70 else BRICK)
            for j in range(1,5):
                u=gable+q*j
                if through:
                    fill(u,73,back,hx)
                else:
                    fill(u,70,back,'cobblestone')
                    for h in range(71,74):
                        fill(u,h,back,PLASTER)
                # 南边短记只定向南开口。贴山窄框，外侧两格入内，槛与砖面齐平。
                fill(u,73,front,hx)
                if j==2:
                    for h in range(70,73):
                        fill(u,h,front,'stripped_spruce_log')
                if j in (3,4) and at(u,69,front)==BRICK:
                    s.put(u,69,front,'stripped_dark_oak_log[axis=x]')


def jixiang_thresholds(s):
    """样002-12。吉祥所横廊四段、巷内窄门与西库分间。门高及架枋细部推拟。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    # 垂花门到两侧折廊，每侧四段。内檐与外墙木柱同轴，留折向厢前的通路。
    for q in (-1,1):
        if at(353+4*q,71,-52)==RED and at(353+11*q,71,-52)==RED:
            for j in (5,10,15):
                u=353+j*q
                s.put(u,70,-50,BRICK)
                s.f(u,71,-50,u,73,-50,PLASTER)
            for j in (4,7,11,14,17):
                u=353+j*q
                for v in (-52,-50):
                    s.put(u,70,v,STONE)
                    s.f(u,71,v,u,72,v,RED)
                    s.put(u,73,v,GREEN if v==-52 else RED)
                s.put(u,74,-51,hz)
            u=353+19*q
            # 南沿转角的旧红柱底下原空一格，上端接回檐下。
            s.put(u,69,-50,BRICK)
            s.put(u,70,-50,STONE)
            s.put(u,74,-50,hz)
            s.put(u,75,-50,SLAB)

    # 厢前三间。旧通廊分段在柱间多留四截短梁，只按廊柱、门柱同缝的四轴收梁头。
    for u in (335,371):
        for m in (-174,-139,-104,-69):
            if not all(at(u,74,m+i)==hx for i in (-8,-3,3,8)):
                continue
            for i in (-5,1,6):
                if at(u,74,m+i)==hx:
                    s.put(u,74,m+i,'air')
            if at(u,74,m-6).startswith('dark_oak_stairs'):
                s.put(u,74,m-6,'air')
            for i,f in ((-7,'north'),(-4,'south'),(-2,'north'),(2,'south'),(4,'north'),(7,'south')):
                s.put(u,74,m+i,'dark_oak_stairs[facing='+f+',half=top]')

    # 两条夹道各有相向的三间房。明间的短门记仅在中段，门外两侧固定木框。
    for u,d in ((326,-1),(329,1),(377,-1),(382,1)):
        if not all(at(u,71,z)=='stripped_spruce_log' for z in (-43,-38)):
            continue
        for v,k,face in ((-42,-41,'south'),(-39,-40,'north')):
            if not at(u,70,v).startswith('dark_oak_trapdoor') or at(u,70,k)!='air':
                continue
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,72,v,'stripped_dark_oak_log')
            s.f(u+d,70,v,u+d,72,v,'air')
            leaf='[open=true,facing='+face+']'
            s.put(u,70,k,'dark_oak_trapdoor'+leaf)
            s.f(u,71,k,u,72,k,'spruce_trapdoor'+leaf)
            s.put(u,69,k,'stripped_dark_oak_log[axis=z]')
            s.put(u+d,73,v,'spruce_stairs[half=top,facing='+('east' if d<0 else 'west')+']')

    # 东外列北端小格西边两短画，门在南半，北半不凭短画擅开窗。
    if at(385,71,-53)=='stripped_spruce_log' and at(385,70,-50).startswith('dark_oak_trapdoor'):
        s.put(385,69,-51,STONE)
        s.f(385,70,-51,385,71,-51,'stripped_spruce_log')
        s.put(385,72,-51,'spruce_log[axis=z]')
        s.flat(386,-49,388,-49,'spruce_log[axis=x]',72)

    # 长库西面六处门记，三间一组。保留旧隔板的分组，侧边对梁收枋，架脚不挤后巷。
    # 西列通气窗、架及隔板均属推拟。去掉架上不能定名和定位的包件。
    if all(at(313,71,v)=='stripped_spruce_log' for v in (-183,-166,-150,-133,-117,-99,-81)):
        for v in (-166,-150,-133,-117,-99):
            for u in (306,308,309,310,312):
                s.put(u,74,v,'spruce_log[axis=x]')
                s.put(u,71,v,'stripped_spruce_log[axis=x]')
        for v in range(-182,-81):
            if at(311,74,v)=='stripped_dark_oak_log' and at(312,74,v)=='air':
                s.flat(311,v,312,v,hx,74)
            if at(311,72,v)=='spruce_slab[type=top]':
                for h in (71,73):
                    if at(311,h,v) in ('stripped_oak_log[axis=z]','brown_wool','oak_slab'):
                        s.put(311,h,v,'air')


def jixiang_east_turn(s):
    """样002-12东厢背后。北山外有短横界，接东界，南口通夹巷。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    # 以末院正房东山、东厢北山、院外长墙为锚。小院外沿至山端前两格折出。
    if (at(368,71,-196)=='stripped_warped_stem' and at(380,71,-182)=='stripped_spruce_log'
            and at(391,71,-184)==PLASTER):
        line=([(u,-196) for u in range(369,381)]
              +[(380,v) for v in range(-195,-182)]
              +[(u,-184) for u in range(381,391)])
        for u,v in line:
            if v==-184 and 383<=u<=385:
                continue
            if at(u,69,v)=='air':
                s.put(u,69,v,BRICK)
            s.put(u,70,v,'cobblestone')
            s.f(u,71,v,u,72,v,PLASTER)
            if (u,v) in ((380,-196),(380,-184)):
                s.f(u,70,v,u,72,v,BRICK)
            s.put(u,73,v,SLATE)
            s.put(u,74,v,SLAB)
        # 原图这道横线没有画门记。第515线穿过此处，保留三格无扇通口，
        # 过口只在脚下和上方延续原界，不立门楼。两侧卡墙，梁下净三格。
        for u in (382,386):
            s.put(u,69,-184,STONE)
            s.f(u,70,-184,u,72,-184,FRAME)
            for v,face in ((-185,'north'),(-183,'south')):
                s.put(u,72,v,'dark_oak_stairs[half=top,facing='+face+']')
        for v in (-185,-183):
            s.flat(382,v,386,v,'spruce_log[axis=x]',73)
        s.flat(382,-184,386,-184,'dark_oak_log[axis=x]',72)
        s.flat(383,-184,385,-184,SLATE,73)
        s.flat(383,-184,385,-184,SLAB,74)
        for u in range(382,387):
            for v in (-185,-183):
                s.put(u,74,v,'deepslate_tile_stairs[facing='+('south' if v==-185 else 'north')+']')
        # 走向按既有脚位，地面只做踩实的窄土路。北接背巷，南接短房与夹道，保留两侧草肩。
        def tread(u,v,finish='coarse_dirt'):
            if at(u,68,v)==at(u,69,v)=='air':
                s.put(u,68,v,finish)
        for u in range(322,385):
            tread(u,-199)
            if u%9 in (2,3,4,5) and abs(u-353)>4:
                tread(u,-198)
        for v in range(-198,-187):
            tread(322,v)
        for v in range(-198,-58):
            if -185<=v<=-183:
                s.flat(383,v,385,v,STONE if v==-184 else 'andesite')
            else:
                tread(384,v,'gravel' if v in (-187,-186,-182,-181,-86,-85,-60,-59) else 'coarse_dirt')
                if v%17 in (2,3,4,5,6,10,11,12):
                    tread(383 if v%17<7 else 385,v)
        for u in range(385,389):
            for v in (-86,-85):
                tread(u,v,'gravel')
        for u in (382,383,384):
            for v in range(-55,-49):
                tread(u,v,'gravel')
        # 南端抄手游廊下阶到原墙口之间，绕小间北山，不从小间穿过。
        for u in range(373,389):
            for v in (-55,-54):
                tread(u,v,'gravel' if u in (373,374,387,388) else 'coarse_dirt')
        # 侧巷原通口照旧，不由门的存在反推另一列库房。

    # 西库每三间一口。外阶至木槛齐平，门内短石面接架前横道。
    # 仅改变原砖地面材质。图上无器物名与隔间清单，架后不再凿门。
    for a,b in ((-177,-172),(-160,-155),(-144,-139),(-128,-122),(-111,-105),(-93,-87)):
        if not all(at(305,71,v)=='stripped_spruce_log' for v in (a,b)):
            continue
        for v in range(a+1,b):
            for u in (306,307,308):
                if at(u,69,v)==BRICK and at(u,70,v)=='air':
                    s.put(u,69,v,'andesite' if v in (a+1,b-1) else STONE)
            if at(304,69,v)==STONE:
                s.put(304,69,v,'polished_andesite')
        for v in range(a-3,b+4):
            if at(309,69,v)==BRICK and at(309,70,v)=='air':
                s.put(309,69,v,'andesite')
        for v in (a,b):
            if at(307,72,v)=='air' and at(306,72,v)=='stripped_dark_oak_log':
                s.put(307,72,v,'spruce_stairs[facing=west,half=top]')


def fuyuan_lane_ends(s,east):
    """样017-1-2。中进两翼的横隔各止在边墙，南北夹道至倒座南皮敞口。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    # 中进厢南耳的山面与边墙相接，共四处。旧分支的南耳退一格，随其山面收头。
    for q in (-1,1):
        if at(q*38,71,26)!=PLASTER:
            continue
        if at(30*q,71,26)=='air' and at(30*q,71,25)=='stripped_warped_stem':
            if not all(at(i*q,71,26)=='air' for i in range(30,38)):
                continue
            for i in range(30,38):
                s.put(i*q,69,26,BRICK)
                s.f(i*q,70,26,i*q,72,26,PLASTER)
        if all(at(i*q,71,26)==PLASTER for i in range(30,38)):
            for i in range(30,38):
                u=i*q
                s.put(u,70,26,'andesite')
                s.put(u,73,26,SLATE)
                if at(u,74,26)=='air':
                    s.put(u,74,26,SLAB)
            for i in (30,37):
                s.f(i*q,70,26,i*q,72,26,BRICK)

    # 夹道侧只补齐至倒座后山柱，横道旁不砌合门。台脚已在，不能把它立成重墙。
    a=-1 if east else 1
    u=a*38
    if (at(u,71,85)==PLASTER and at(37*a,71,88)=='stripped_spruce_log'
            and all(at(u,69,v)=='andesite' and at(u,71,v)=='air' for v in (86,87,88))):
        for v in (86,87,88):
            s.put(u,70,v,'cobblestone')
            s.f(u,71,v,u,73,v,BRICK if v==88 else PLASTER)
            s.put(u,74,v,SLATE)
            s.put(u+a,74,v,SLAB)
        s.put(u,74,89,SLAB)
        s.put(u,73,89,'dark_oak_stairs[half=top,facing=north]')
        s.put(u,70,88,'polished_andesite')
        for i in range(36,39):
            if at(i*a,68,90)==at(i*a,69,90)=='air':
                s.put(i*a,68,90,'gravel')

    # 西边倒座后墙上的短截止在横道内。南端原两格走线不动。
    if east and at(-114,71,88)=='stripped_spruce_log':
        if all(at(-114,71,v)=='air' for v in range(89,96)):
            s.flat(-114,89,-114,95,BRICK,69)
            s.f(-114,70,89,-114,72,94,PLASTER)
            s.f(-114,70,95,-114,72,95,BRICK)
            s.flat(-114,89,-114,95,SLAB,73)
        if at(-114,71,95)!=BRICK:
            return
        for v in range(89,96):
            if at(-114,73,v)==SLAB:
                s.put(-114,73,v,SLATE)
                if at(-114,74,v)=='air':
                    s.put(-114,74,v,SLAB)
        s.put(-114,70,95,'polished_andesite')


def jixiang_wing_joinery(s):
    """样002-12。四院八厢，门线退入前檐，东西相向。只在东排背线补三段院墙。"""
    post='stripped_spruce_log'
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'
    for z in (-174,-139,-104,-69):
        for q in (-1,1):
            face=353+19*q
            edge=face-2*q
            rear=face+8*q
            # 保持原屋脊举折与廊顶不动。两山及封檐随两次间各外移一格。
            for n in (-1,1):
                for i in range(-1,10):
                    u=face+i*q
                    for h in range(70,80):
                        s.put(u,h,z+n*8,at(u,h,z+n*7))
                        s.put(u,h,z+n*7,at(u,h,z+n*6))
                s.flat(face,z+n*8,rear,z+n*8,BRICK,69)
            # 室内保留原灯，撤通用服务房自带的炉灶、桶和工作台。
            s.f(face+q,70,z-7,rear-q,72,z+7,'air')
            # 门前三间木柱落在同一组四条梁线上，过廊无中柱。
            s.f(edge,70,z-8,edge,73,z+8,'air')
            s.flat(edge,z-8,edge,z+8,BRICK,69)
            s.flat(edge,z-8,edge,z+8,hz,74)
            s.flat(face,z-8,face,z+8,hz,74)
            for a in (-8,-3,3,8):
                t=z+a
                for u,mat in ((edge,RED),(face,post),(rear,post)):
                    s.put(u,70,t,STONE)
                    s.f(u,71,t,u,73,t,mat)
                s.flat(edge,t,rear,t,hx,74)
                s.put(edge+q,73,t,'dark_oak_stairs[half=top,facing='+('east' if q<0 else 'west')+']')
                if abs(a)==3:
                    s.put(face+4*q,73,t,'lantern[hanging=true]')
                    s.put(face+q,73,t,'spruce_stairs[half=top,facing='+('east' if q<0 else 'west')+']')
            # 分间图能读出内向门口和邻间短画。收扇、透格与后高窗形制推配。
            for n in (-1,1):
                side='north' if n>0 else 'south'
                a,b=sorted((z+n*4,z+n*7))
                s.flat(face,a,face,b,BRICK,70)
                s.flat(face,a,face,b,'spruce_log[axis=z]',71)
                s.flat(face,a,face,b,GLASS,72)
                s.flat(face,a,face,b,'spruce_fence',73)
                s.flat(rear,a,rear,b,BRICK,70)
                s.f(rear,71,a,rear,73,b,PLASTER)
                s.flat(rear,a+1,rear,b-1,GLASS,73)
                # 四格门记。两边各收两片，内外叶之间不再占一道柱位。
                for u in (face,face+q):
                    f='[facing='+side+',open=true]'
                    s.f(u,70,z+2*n,u,71,z+2*n,'dark_oak_trapdoor'+f)
                    s.put(u,72,z+2*n,'spruce_trapdoor'+f)
                    s.put(u,73,z+2*n,hx)
            s.flat(face,z-2,face,z+2,'spruce_log[axis=z]',73)
            s.flat(face,z-2,face,z+2,STONE,69)
            s.flat(edge,z-1,face,z+1,STONE,69)
            # 后界不开对穿门。原模板的炊具与桶不作暂厝用物，室内留空。
            s.f(rear,70,z-2,rear,70,z+2,BRICK)
            s.f(rear,71,z-2,rear,73,z+2,PLASTER)
            s.flat(rear,z-7,rear,z+7,hz,74)
    # 图12东厢后沿只见一线连续相接，图40亦为墙。保留南北绕行，无据不排第二列库。
    for a in (-174,-139,-104):
        s.f(380,69,a+9,380,70,a+26,BRICK)
        s.f(380,71,a+9,380,72,a+26,PLASTER)
        s.flat(380,a+9,380,a+26,SLATE,73)
        s.flat(380,a+9,380,a+26,SLAB,74)
        # 后巷隔开后，东西高差一格。各夹院沿前廊近山墙处用短阶收地平。
        for v,last in ((a+9,a+11),(a+25,a+26)):
            s.flat(373,v,373,last,'stone_brick_stairs[facing=west]',69)

    # 墙与台明相交后，东厢背后原有的窄沿仍可从两端上去。
    for a in (-174,-139,-104,-69):
        s.put(381,69,a-8,'stone_brick_stairs[facing=south]')
        s.put(381,69,a+8,'stone_brick_stairs[facing=north]')

    # 正式合稿的长库六门西开。仅在已落柱的库房收内枋和阶肩，维持旧门口全部通宽。
    if all(at(u,71,v)==post for u in (305,313) for v in (-183,-81)):
        for a,b in ((-177,-172),(-160,-155),(-144,-139),(-128,-122),(-111,-105),(-93,-87)):
            s.flat(305,a+1,305,b-1,'stripped_dark_oak_log[axis=z]',69)
            s.flat(306,a+1,306,b-1,'spruce_log[axis=z]',73)
            for v in (a,b):
                s.flat(303,v,304,v,'polished_andesite',69)
                s.f(306,70,v,306,72,v,'stripped_dark_oak_log')
                s.put(306,73,v,hx)
                s.put(307,73,v,'dark_oak_stairs[facing=west,half=top]')
                s.flat(305,v,307,v,hx,74)
                s.put(304,73,v,'spruce_stairs[facing=east,half=top]')
    jixiang_east_turn(s)
    jixiang_side_returns(s)

    # 垂花门内侧两抱框，原五列阶及背后通廊不动。
    if at(353,73,-50)==hx and at(350,71,-50)==RED:
        for u in (351,355):
            s.put(u,70,-50,PALE)
            s.f(u,71,-50,u,72,-50,'mangrove_log')
            s.put(u,73,-50,hz)
        s.flat(352,-50,354,-50,'stripped_dark_oak_log[axis=x]',69)


def jixiang_south_detail(s):
    """样002-12。外门三间有前后深浅之别，垂花门与横廊相交。"""
    X=353
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v)
    hx,hz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    # 外门柱线与图中左右房排分开。北退三格为短廊，门装在靠北的一道横线上。
    # 收回旧歇山伸进邻房的上层角瓦，循本排相邻瓦坡接至两山。
    for q in (-1,1):
        for v in range(-30,-17):
            for y in range(75,80):
                edge=at(X+q*12,y,v) or 'air'
                if v in (-30,-18):
                    edge='air'
                for j in (10,11):
                    if y>75 or v in (-30,-29,-19,-18):
                        s.put(X+q*j,y,v,edge)
    s.f(X-9,69,-30,X+9,79,-17,'air')
    s.flat(X-9,-30,X+9,-17,PALE,69)
    s.flat(X-8,-29,X+8,-18,'polished_andesite',69)
    for v,f in ((-30,'south'),(-17,'north')):
        s.flat(X-3,v,X+3,v,'polished_diorite_stairs[facing='+f+']',69)
        s.flat(X-2,v,X+2,v,BRICK)
    for q in (-1,1):
        u=X+q*9
        s.flat(u,-29,u,-18,BRICK,70)
        s.f(u,71,-29,u,75,-18,PLASTER)
        # 后槽横隔的两翼只到正门山面。外面仍可从横路折入对房。
        s.flat(X+q*4,-26,X+q*8,-26,BRICK,70)
        s.f(X+q*4,71,-26,X+q*8,73,-26,PLASTER)
        s.flat(X+q*4,-26,X+q*8,-26,hx,74)
    for v in (-29,-26,-18):
        s.flat(X-9,v,X+9,v,hx,75)
        if v!=-26:
            s.flat(X-9,v,X+9,v,'warped_planks',74)
        for i in (-9,-3,3,9):
            s.put(X+i,70,v,PALE)
            s.f(X+i,71,v,X+i,74,v,RED)
            if v==-26:continue
            j=-1 if v==-29 else 1
            s.flat(X+i,v+j,X+i,v+2*j,hz,75)
            s.put(X+i,74,v+j,'dark_oak_stairs[facing='+('south' if j<0 else 'north')+',half=top]')
            for k in (-1,1):
                if abs(i+k)<9:
                    s.put(X+i+k,73,v,'dark_oak_stairs[facing='+('east' if k<0 else 'west')+',half=top]')
    for i in (-9,-3,3,9):
        s.flat(X+i,-29,X+i,-18,hz,75)
    s.flat(X-2,-26,X+2,-26,hx,74)
    for q in (-1,1):
        leaf='[open=true,facing='+('east' if q<0 else 'west')+']'
        for v in (-26,-27):
            s.put(X+q*2,70,v,'dark_oak_trapdoor'+leaf)
            s.f(X+q*2,71,v,X+q*2,73,v,'mangrove_trapdoor'+leaf)
        s.put(X+q*2,74,-27,hz)
    # 图25、图39见灰瓦两坡。按两侧门房尺度作素排山，中央两列缓合。
    for q in (-1,1):
        for j in range(8):
            v=(-24 if q<0 else -23)+j*q
            top=79-j//2
            s.flat(X-9,v,X+9,v,SLATE if j%2==0 else SLAB,top)
            s.flat(X-9,v,X+9,v,SLATE if j%2 else 'spruce_log[axis=x]',top-1)
            for h in (-9,9):
                if top>76:
                    s.f(X+h,76,v,X+h,top-1,v,PLASTER)
                    s.put(X+h,top-1,v,hz)
                s.put(X+h,top,v,'polished_deepslate' if not j%2 else SLAB)
            if j in (0,3):
                for i in (-3,3):
                    s.f(X+i,76,v,X+i,top-1,v,'stripped_spruce_log')
            if j>=6:
                for i in (-9,-3,3,9):s.put(X+i,75,v,hz)
    # 祖本未必含已合并的垂花门和十八间库。对旧柱位不叠第二套构件。
    if all(at(X+q*3,73,-47)==RED for q in (-1,1)):
        # 门扇收向外檐，横廊过门线 -51 仍全宽。挑端不作落地柱。
        for q in (-1,1):
            a=X+q*3
            s.f(X+q*4,70,-48,X+q*4,73,-48,'air')
            s.flat(a,-53,a,-47,hz,75)
            s.f(a,70,-50,a,74,-50,RED)
            s.put(a,70,-50,PALE)
            s.flat(a,-49,a,-48,hz,74)
            f='[open=true,facing='+('east' if q<0 else 'west')+']'
            for v in (-50,-49):
                s.put(X+q*2,70,v,'dark_oak_trapdoor'+f)
                s.f(X+q*2,71,v,X+q*2,72,v,'mangrove_trapdoor'+f)
            s.put(X+q*2,73,-49,hz)
            s.put(a,73,-49,'dark_oak_stairs[facing=north,half=top]')
            s.put(a,74,-46,'dark_oak_stairs[facing=north,half=top]')
        s.flat(X-3,-50,X+3,-50,hx,74)
        s.flat(X-2,-50,X+2,-50,hx,73)
    if all(at(u,71,v)=='stripped_spruce_log' for u in (305,313) for v in (-183,-81)):
        jixiang_south_store(s)


def jixiang_south_store(s):
    """十八间库的门扇与南端折院。两排短屋同见样002-12和样1704，图上没有用途签。"""
    hx,hz='spruce_log[axis=x]','spruce_log[axis=z]'
    post='stripped_spruce_log'
    # 长列西面三间一组，六处四格门记。分收于柱间两端，不遮原门前高阶。
    for p,r in ((-177,-172),(-160,-155),(-144,-139),(-128,-122),(-111,-105),(-93,-87)):
        for v,face in ((p+1,'south'),(r-1,'north')):
            for u in (305,306):
                f='[open=true,facing='+face+']'
                s.f(u,70,v,u,71,v,'dark_oak_trapdoor'+f)
                s.put(u,72,v,'spruce_trapdoor'+f)
                s.put(u,73,v,hz)
        s.flat(305,p+1,305,r-1,hz,73)
    # 西夹道 x300/301 转向东的旧脚位在 -77。退一条过道，短屋北檐压巷不堵巷。
    # 西端靠现有界墙，南面稍短。北面两间加一间，南面两间，房门相向。
    for a,b,v,n in ((301,316,-71,-1),(301,311,-60,1)):
        z=v+5*n
        axes=tuple(range(a,b+1,5))
        s.flat(a,v,b,z,BRICK)
        for i in (a,b):
            s.flat(i,v,i,z,BRICK,69)
            s.f(i,70,v,i,72,z,PLASTER)
        for u in (v,z):
            s.flat(a,u,b,u,BRICK,69)
            s.f(a,70,u,b,72,u,PLASTER)
            s.flat(a,u,b,u,hx,73)
            for i in axes:
                s.put(i,69,u,STONE)
                s.f(i,70,u,i,72,u,post)
                s.put(i,73,u,hz)
        for i in axes:s.flat(i,v,i,z,hz,73)
        if n<0:
            s.f(311,69,z+1,311,72,v-1,'spruce_planks')
        for i in ((308,313) if n<0 else (303,)):
            s.f(i,69,v,i+1,71,v,'air')
            s.flat(i,v,i+1,v,STONE)
            s.flat(i,v,i+1,v,hx,72)
            for k,f in ((i,'east'),(i+1,'west')):
                s.f(k,69,v,k,71,v,'spruce_trapdoor[open=true,facing='+f+']')
        window=303 if n<0 else 308
        s.f(window,70,v,window+1,71,v,GLASS)
        s.flat(window,v,window+1,v,hx,72)
        # 只按复原鸟瞰取两坡瓦屋，矮屋不跨库山。无库具和暂厝器物的假设。
        for j in range(-1,7):
            r=v+j*n
            h=74+min(j+1,6-j)//2
            s.flat(a,r,b,r,SLATE if j in (0,2,3,5) else SLAB,h)
            if h>74:
                s.flat(a,r,b,r,hx,h-1)
            if j in (-1,6):
                for i in axes:s.put(i,73,r,'dark_oak_stairs[half=top,facing='+('north' if (j<0)==(n<0) else 'south')+']')
    # 邻区长廊的端瓦出至 300。顺两山各用两格短墙接原墙，不挤掉旧巷。
    for v in (-71,-60):
        s.flat(299,v,300,v,BRICK,69)
        s.f(299,70,v,300,72,v,PLASTER)
        s.flat(299,v,300,v,SLAB,73)
    # 小院向东开门，通第一院西厢外的后巷。西边原有穿墙门原位保留。
    s.flat(311,-70,311,-61,BRICK,69)
    s.f(311,70,-70,311,72,-61,PLASTER)
    s.flat(311,-70,311,-61,SLAB,73)
    s.f(311,69,-67,311,71,-65,'air')
    for v in (-68,-64):s.f(311,69,v,311,72,v,post)
    s.flat(311,-68,311,-64,hz,72)
    for u in (310,312):
        s.flat(u,-68,u,-64,SLAB,73)
        s.put(u,72,-68,hx)
        s.put(u,72,-64,hx)
    s.flat(299,-70,310,-61,'gravel')
    s.flat(299,-67,317,-65,BRICK)
    s.flat(307,-70,310,-68,STONE)
    s.flat(302,-64,305,-61,STONE)
    jixiang_south_junction155(s)


def jixiang_south_junction155(s):
    """样002-12库南，北排两间与东边一间分界，隔线对南屋东山。
    两道门外边线止于分界，两面台沿各自收口。材料、梁托和落脚深度推拟。
    """
    hx,hz='spruce_log[axis=x]','spruce_log[axis=z]'
    # 北屋双笔隔断顺院东墙，不把墙外开口并入两间内院。
    s.flat(311,-75,311,-72,BRICK,69)
    s.f(311,70,-75,311,72,-72,PLASTER)
    s.flat(311,-75,311,-72,hz,72)
    # 墙端两处原下半砖瓦顶与檐瓦间各空半格。横向接枋不过屋山。
    for z,a in ((-70,316),(-61,311)):
        s.put(311,68,z,'andesite')
        s.put(311,70,z,BRICK)
        s.put(311,72,z,hx)
        s.put(311,73,z,hz)
        for u in range(301,a,5):
            s.flat(u+1,z,u+4,z,'spruce_slab[type=top]',73)
            for i in (u+1,u+4):
                s.put(i,73,z,hx)
    # 北屋西段院内出沿略深，东段止在巷内。保留旧踏石与门下净空。
    s.flat(301,-70,306,-70,BRICK)
    s.flat(301,-69,306,-69,'andesite')
    s.flat(312,-70,316,-70,BRICK)
    s.flat(313,-70,314,-70,STONE)
    s.flat(313,-69,314,-69,'andesite')
    # 南排东梢与北排西段对看，西间门向北，不在东山另开口。
    s.put(301,68,-61,BRICK)
    s.flat(306,-61,310,-61,BRICK)


def xianguan_front_court(s):
    """样016-3与016-1。长春仙馆南院两配殿、门节和五间殿正面。"""
    put,f=s.b.set,s.b.fill
    X,Z='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    def leaf(x,z,top):
        # 四节门向两边折，一对一前一后。格心和裙板配色拟意。
        put(x,70,z,WOOD)
        put(x,71,z,'stripped_spruce_log')
        f(x,72,z,x,top,z,GLASS)
        put(x,73,z,'dark_oak_fence')

    for q in (-1,1):
        # 进深十二尺、廊四尺。沿原后皮分作七格与三格，端山廊口不断。
        def u(i):return 1025+q*i
        face='east' if q>0 else 'west'
        f(u(13),69,2354,u(15),69,2373,STONE)
        f(u(16),69,2355,u(16),69,2373,BRICK)
        f(u(17),69,2356,u(22),69,2372,'spruce_planks')
        f(u(13),70,2355,u(15),74,2373,'air')
        f(u(16),70,2356,u(22),74,2372,'air')
        f(u(12),69,2363,u(12),69,2365,'stone_brick_stairs[facing='+face+']')
        # 保留西配北段与库院共用的花墙。背面无贯通明间的门。
        f(u(23),70,2364 if q<0 else 2362,u(23),72,2366,PLASTER)
        f(u(23),70,2364 if q<0 else 2362,u(23),70,2366,BRICK)
        for j in (13,16,20):
            f(u(j),74,2355,u(j),74,2373,Z)
        f(u(13),75,2354,u(14),75,2374,SLATE)
        f(u(12),75,2354,u(12),75,2374,SLAB)
        for v in (2355,2361,2367,2373):
            f(u(13),74,v,u(23),74,v,X)
            for j in (13,16):
                put(u(j),70,v,PALE)
                f(u(j),71,v,u(j),73,v,RED)
            for k in (-1,1):
                if 2355<v+k<2373:
                    put(u(13),73,v+k,'dark_oak_stairs[half=top,facing='+('north' if k>0 else 'south')+']')
        for v in (2362,2366):
            leaf(u(16),v,73)
            # 第二扇贴边收起，避免厚板截去两侧小门的半个过道。
            state='[open=true,facing='+face+']'
            f(u(17),70,v,u(17),71,v,'dark_oak_trapdoor'+state)
            f(u(17),72,v,u(17),73,v,'birch_trapdoor'+state)
        f(u(16),69,2363,u(16),69,2365,'stripped_dark_oak_log[axis=z]')
        for k in (-1,1):
            v=2364+k*6
            f(u(16),70,v-2,u(16),70,v+2,BRICK)
            f(u(16),71,v-2,u(16),72,v+2,GLASS)
            f(u(16),71,v,u(16),72,v,'stripped_spruce_log')
            f(u(16),73,v-2,u(16),73,v+2,Z)
            # 明次间相通的小口靠前。东配两次间各有靠山窄格，后部小隔反向收。
            h=v-3*k
            f(u(19),70,h,u(22),73,h,PLASTER)
            f(u(19),70,h,u(19),73,h,FRAME)
            f(u(17),73,h,u(18),73,h,X)
            if q>0:
                f(u(20),70,v+k,u(20),73,v+2*k,FRAME)
                f(u(20),70,v-k,u(20),73,v-2*k,FRAME)
                f(u(20),72,v+k,u(20),72,v+2*k,GLASS)
                f(u(20),71,v-2*k,u(20),72,v-2*k,GLASS)
                put(u(20),73,v,Z)
                f(u(17),70,v+2*k,u(19),70,v+2*k,WOOD)
                f(u(21),70,v-2*k,u(22),70,v-2*k,WOOD)
            else:
                # 西配仅作低隔，未按道光借住改样添置茶具。
                f(u(20),70,v+k,u(20),70,v+2*k,WOOD)
                f(u(20),70,v-k,u(20),70,v-2*k,WOOD)
            put(u(20),73,2364+k,'lantern[hanging=true]')
        # 南端短廊折回原抄手廊，北端与正殿台面相接。
        toe=20 if q<0 else 21
        f(u(13),69,2374,u(toe),69,2376,STONE)
        f(u(13),70,2374,u(toe-1),73,2376,'air')
        for i in range(14,toe):
            for v in (2374,2375):
                if '_leaves' in (s.b.get(u(i),74,v) or ''):
                    put(u(i),74,v,'air')
        f(u(13),74,2374,u(13),74,2376,Z)
        f(u(13),74,2376,u(toe),74,2376,X)
        f(u(13),75,2374,u(toe),75,2376,SLATE)
        f(u(13),76,2375,u(toe),76,2375,SLAB)
        f(u(12),75,2375,u(12),75,2376,SLAB)
        f(u(13),75,2377,u(toe-2),75,2377,SLAB)
        for i in (13,toe-1):
            put(u(i),70,2376,PALE)
            f(u(i),71,2376,u(i),73,2376,RED)

    # 东配檐步截断了斜伸的小枝，连同瓦上游离的两格枝梢一并收回。
    for x in (1038,1039):
        if (s.b.get(x,76,2364) or '').startswith('cherry_log'):
            put(x,76,2364,'air')

    # 图117、张颖图152。正殿明次三门与绿荫轩明间，各以两侧收四节。
    for z,doors in ((2350,((1015,1022),(1022,1028),(1028,1035))),
                     (2317,((1022,1028),))):
        for a,c in doors:
            f(a+2,70,z,c-2,74,z,'air')
            if z==2350:
                f(a+2,69,z,c-2,69,z,'stripped_dark_oak_log[axis=x]')
            for x in (a+1,c-1):
                for j in (z,z-1):leaf(x,j,74)
    # 图153剖到正殿偏南的内隔门。绿荫轩按图117保留西部通间。
    for x,v in ((1015,2346),(1035,2346),(1022,2312),(1028,2312),(1035,2312)):
        for z,side in ((v-1,'south'),(v+1,'north')):
            state='[open=true,facing='+side+']'
            f(x,70,z,x,71,z,'dark_oak_trapdoor'+state)
            f(x,72,z,x,73,z,'birch_trapdoor'+state)

    # 图117宫门门线在两檐之间偏北约两成，八格深内退两格。
    # 宫门南面三间敞口。垂花门南口一对，北口四节。
    f(1020,74,2408,1030,74,2408,X)
    f(1023,73,2408,1027,73,2408,X)
    for i in (1020,1024,1028):
        f(i,75,2408,i+2,75,2408,WOOD)
    for q in (-1,1):
        i=1025+q
        j=1025+q*2
        f(1025+3*q,70,2409,1025+5*q,72,2411,'air')
        f(1025+3*q,70,2414,1025+5*q,72,2414,'air')
        f(1025+3*q,70,2406,1025+5*q,72,2406,'air')
        f(1025+3*q,70,2408,1025+5*q,73,2408,WOOD)
        f(j,70,2408,j,73,2408,FRAME)
        state='[open=true,facing='+('west' if q>0 else 'east')+']'
        f(i,70,2408,i,72,2409,'dark_oak_trapdoor'+state)
        for z in (2383,2389):
            put(j,70,z,PALE)
            f(j,71,z,j,73,z,RED)
            f(i,70,z,i,73,z,'spruce_trapdoor'+state)
        f(i,70,2384,i,73,2384,'dark_oak_trapdoor'+state)


def lvyin_inside(s):
    '''样016-3，图117。西边折格跨两间，东梢沿山一窄格。短线的高低采用坐具和木格表达。'''
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    thin='brown_stained_glass_pane'
    post='stripped_spruce_log'
    # 西间墙内一长格，短边约占梢间三分之一。向南折到西次间东柱前。
    s.flat(30,-44,31,-36,WOOD,70)
    s.flat(32,-36,41,-36,WOOD,70)
    s.flat(30,-44,30,-36,'spruce_slab',71)
    s.flat(31,-43,31,-37,'light_blue_carpet',71)
    s.flat(31,-36,40,-36,'light_blue_carpet',71)
    s.put(31,71,-44,'dark_oak_slab')
    s.put(41,71,-36,'dark_oak_slab')
    s.flat(32,-37,33,-37,'spruce_slab',70)
    # 图上西次间后檐和东梢间后檐各有一条短纵隔，由后柱向里约四分之一开间。
    for u,side in ((36,'west'),(56,'east')):
        s.flat(u,-47,u,-46,WOOD,70)
        s.f(u,71,-47,u,73,-47,thin)
        s.f(u,71,-46,u,74,-46,post)
        s.flat(u,-48,u,-45,hz,74)
        s.put(u,73,-45,'spruce_stairs[half=top,facing='+side+']')
    # 西梢、西次后沿各一短记，留两道过口。与明间北扇、匾背分开。
    for a,b in ((30,34),(36,41)):
        s.flat(a,-45,b,-45,hx,74)
        for u in (a,b):
            s.f(u,70,-45,u,73,-45,post)
        s.flat(a+1,-45,b-1,-45,thin,73)
        s.flat(a,-45,b,-45,'stripped_dark_oak_log[axis=x]',69)
    for u in (31,39,40):
        s.put(u,70,-45,WOOD)
        s.f(u,71,-45,u,72,-45,thin)
    # 东次后檐两格并列，南边另有横线。以浅台和分梃收口，明间、两次间门扇原位保留。
    for u in (49,54):
        s.f(u,70,-45,u,73,-45,post)
        s.put(u,71,-46,'dark_oak_slab')
    s.flat(49,-47,54,-46,WOOD,70)
    for a in (50,52):
        s.flat(a,-47,a+1,-47,'spruce_slab',71)
        s.flat(a,-46,a+1,-46,'gray_carpet',71)
    for u,side in ((51,'west'),(52,'east')):
        s.put(u,71,-47,'spruce_trapdoor[open=true,facing='+side+']')
        s.put(u,72,-47,'birch_trapdoor[open=true,facing='+side+']')
    s.flat(49,-45,54,-45,hx,74)
    s.flat(50,-45,53,-45,thin,73)
    s.flat(49,-43,54,-43,WOOD,70)
    s.flat(49,-44,54,-44,WOOD,70)
    s.flat(50,-44,53,-43,'gray_carpet',71)
    for u in (49,54):
        s.flat(u,-44,u,-43,'spruce_slab',71)
    s.flat(51,-42,52,-42,'spruce_slab',70)
    s.flat(49,-37,50,-36,WOOD,70)
    s.flat(49,-37,50,-36,'light_blue_carpet',71)
    # 东梢用途未详。东壁细长格，内槅南端另伸约四分之一间，不以近代书橱代替。
    s.flat(60,-44,60,-36,WOOD,70)
    for v in (-44,-36):
        s.put(60,71,v,'spruce_slab')
    s.flat(60,-43,60,-37,'gray_carpet',71)
    s.flat(56,-37,57,-37,WOOD,70)
    s.put(56,71,-37,thin)
    s.put(57,71,-37,post)
    s.flat(56,-37,57,-37,'spruce_slab',72)


def island_hall(s,z,label):
    """长春仙馆正殿及绿荫轩。样016-3图117、表十，张颖复原图152至154。"""
    rear = z == -40
    axes = (-16,-10,-3,3,10,16)
    def rect(a,y,v,c,Y,w,m):
        s.f(45+a,y,z+v,45+c,Y,z+w,m)
    def at(a,y,v,m):
        s.put(45+a,y,z+v,m)
    X,Z='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    panel='stripped_spruce_log'
    board='spruce_planks'
    rect(-17,69,-9,17,69,9,PALE)
    rect(-16,69,-8,16,69,8,'polished_andesite')
    rect(-15,69,-4,15,69,4,board)
    for q in (-1,1):
        stair(s,45,z+10*q,2,q,1)
        # 前后只取一级。砖道入明间。散置的低石取图154的台沿轮廓。
        for i in range(-2,3):
            for k in (6,7,8):
                at(i,69,k*q,STONE if (i+k)%3 else 'polished_diorite')
        if not rear:
            for i in (5,6,7,11,12,13):
                at(i*q,69,10,'andesite_slab' if i in (5,11,13) else 'polished_andesite_slab')
            # 侧廊折向正殿前廊。留原两廊轴，廊下同标高。
            j=-20 if q<0 else 21
            rect(q*16,69,6,j,69,8,STONE)
            # 原纵廊内侧一柱正当转角，沿廊退一格至横枋端。
            rect(j-q,70,6,j-q,73,6,'air')
            at(j-q,70,5,STONE)
            rect(j-q,71,5,j-q,72,5,RED)
            at(j-q,73,5,GREEN)
            rect(q*17,70,8,j-q,70,8,'dark_oak_fence')
            for v in (5,9):
                rect(q*17,74,v,j,74,v,X)
                rect(q*17,75,v,j,75,v,SLAB)
            rect(q*17,75,6,j-q,75,8,SLATE)
            rect(q*17,76,7,j-q,76,7,SLAB)
        # 硬山通顶。前廊两端接转角游廊，后廊端头留直棂小窗。
        a=q*16
        rect(a,70,-8,a,76,8,PLASTER)
        rect(a,70,-8,a,70,8,BRICK)
        if not rear:
            rect(a,70,6,a,73,7,'air')
            rect(a,74,6,a,74,7,Z)
            rect(a,72,-7,a,74,-6,GLASS)
            rect(a,73,-7,a,73,-6,'dark_oak_fence')
        rect(a,76,-9,a,76,9,Z)
    for q in (-1,1):
        # 南北门窗。中央净开三格，正殿南次间各开两格，两梢间坐槛分窗。
        for lo,hi in zip(axes,axes[1:]):
            center=lo==-3
            door=center or (not rear and q==1 and lo in (-10,3))
            for i in range(lo+1,hi):
                a=abs(i)
                if door and (a<=1 or a in (6,7)):
                    at(i,75,q*5,X)
                    at(i,69,q*5,'stripped_dark_oak_log[axis=x]')
                    continue
                rect(i,70,q*5,i,71,q*5,panel if door else BRICK)
                if door:
                    at(i,70,q*5,WOOD)
                middle=not door and i*2==lo+hi
                rect(i,72,q*5,i,74,q*5,FRAME if middle else GLASS)
                if not middle:
                    at(i,73,q*5,'dark_oak_fence')
                at(i,75,q*5,X)
        for k in (5,8):
            v=q*k
            rect(-16,76,v,16,76,v,X)
            for i in axes:
                at(i,70,v,PALE)
                rect(i,71,v,i,75,v,RED)
            if k==8:
                rect(-15,75,v,15,75,v,X)
                for i in axes[1:-1]:
                    at(i,75,v,RED)
                for lo,hi in zip(axes,axes[1:]):
                    for i,face in ((lo+1,'west'),(hi-1,'east')):
                        at(i,74,v,'dark_oak_stairs[half=top,facing='+face+']')
                    rect(lo+1,75,v,hi-1,75,v,'cyan_terracotta')
        # 廊顶以穿插枋接檐柱与金柱。照明位置为游览推定。
        for i in axes:
            rect(i,76,q*5,i,76,q*9,Z)
        for i in (-13,13):
            at(i,76,q*7,X)
            at(i,75,q*7,'chain')
            at(i,74,q*7,'lantern[hanging=true]')
    # 纵剖两道脊檩，上圆下缓。两端瓦垄顺卷棚收边，山墙沿梁补齐三角缝。
    for v in range(-10,11):
        half=(27,26,25,23,22,21,19,18,17,16,15)[abs(v)]
        top=70+(half-1)//2
        rect(-17,top,v,17,top,v,SLAB if half%2 else SLATE)
        rect(-17,top-1,v,17,top-1,v,SLATE)
        for i in (-16,16):
            if top>=79:
                rect(i,77,v,i,top-2,v,PLASTER)
            if half%2:
                at((17 if i>0 else -17),top,v,'polished_deepslate')
            else:
                at((17 if i>0 else -17),top+1,v,'polished_deepslate_slab')
        if abs(v) in (1,3,5,8):
            rect(-16,top-2,v,16,top-2,v,X)
        elif abs(v)<=7:
            rect(-15,top-2,v,15,top-2,v,board)
    for i in axes[1:-1]:
        rect(i,76,-5,i,76,5,Z)
        rect(i,77,-5,i,77,5,Z)
        for q in (-1,1):
            at(i,78,q*3,FRAME)
            at(i,80,q,X)
        rect(i,79,-2,i,79,2,Z)
        at(i,80,0,Z)
    # 室内侧向小门。后轩两侧隔扇偏后，正殿移到后列柱之前。
    def split(i,v):
        rect(i,70,-4,i,75,4,PLASTER)
        rect(i,70,-4,i,70,4,WOOD)
        rect(i,70,v-1,i,74,v+1,'air')
        for j in (v-2,v+2):
            rect(i,70,j,i,74,j,FRAME)
        rect(i,75,-4,i,75,4,Z)
        for j in (v-1,v+1):
            at(i,74,j,'dark_oak_stairs[half=top,facing='+('north' if j<v else 'south')+']')
    for q in (-1,1):
        # 绿荫轩两山按图另作长格，主殿既有陈设不改。
        if not rear:rect(q*15,70,-3,q*15,73,3,'bookshelf')
        if rear:
            split(q*3,0)
            for i in range(1,16):
                if i in (3,10):
                    continue
                rect(q*i,70,-8,q*i,71,-8,WOOD)
                rect(q*i,72,-8,q*i,74,-8,GLASS)
                at(q*i,73,-8,'dark_oak_fence')
            rect(-1,70,-8,1,74,-8,'air')
            # 北廊收入后室，保留明间前后小门。
            for i in range(4,16):
                if i!=10:
                    rect(q*i,70,-5,q*i,74,-5,'air')
            rect(q*3,70,-7,q*3,75,-6,board)
        else:
            split(q*10,1)
            # 两梢间均可退到北廊。四根内柱对应图154后偏一列。
            rect(q*12,70,-5,q*14,74,-5,'air')
            for k in (3,10):
                at(q*k,70,-2,PALE)
                rect(q*k,71,-2,q*k,75,-2,RED)
        # 柱间横枋承灯。低案移到东梢北端，避开东西通行线。
        rect(q*6,76,3,q*4,76,3,X)
        at(q*6,75,3,'chain')
        at(q*6,74,3,'lantern[hanging=true]')
    if rear:
        split(10,0)
        rect(10,70,-7,10,75,-6,board)
        lvyin_inside(s)
    else:
        # 二册200页记有佛龛、供桌。借西次间北半陈列，摆位推定，不拟造尊像。
        rect(-8,70,-4,-5,74,-4,'red_terracotta')
        rect(-8,70,-4,-5,70,-3,WOOD)
        rect(-8,74,-4,-5,74,-3,X)
        for i in (-8,-5):
            rect(i,71,-3,i,73,-3,FRAME)
            at(i,70,-1,'dark_oak_fence')
        rect(-7,71,-3,-6,71,-3,'polished_diorite_slab')
        rect(-7,71,-1,-6,71,-1,'dark_oak_slab[type=top]')
        # 供具只借成对的小烛表达用途。
        for i in (-8,-5):
            at(i,71,-1,WOOD)
            at(i,72,-1,'yellow_candle[candles=2,lit=true]')
        rect(-13,70,3,-11,70,4,WOOD)
        rect(-13,71,3,-11,71,4,'light_blue_carpet')
        rect(-13,71,3,-13,71,4,'birch_slab')
    if not rear:
        for i in (11,14):
            at(i,70,3,'dark_oak_fence')
        rect(11,71,3,14,71,3,'dark_oak_slab')
        at(14,70,2,'lectern[facing=north]')
        at(12,70,2,'dark_oak_stairs[facing=north]')
    # 卷6文件页70的外檐与内檐清单。绿荫轩改挂后金枋，主殿仍在前廊。
    if rear:
        rect(-2,74,-5,2,74,-5,'warped_planks')
        for i in (-2,2):at(i,74,-5,'stripped_spruce_log')
        s.b.plaque(s.x+45,74,s.z+z-4,label)
    else:
        plaque(s,45,74,z+9,label)


def island_rooms(s):
    """016-3 详图。各路在墙内另设坐床与软隔、窄院、竹池和槛窗。"""
    # 前路重门。垂花门的梁下短柱和门内木屏，两边留廊道。
    for q in (-1,1):
        u=45+q*4
        s.f(u,73,38,u,75,38,RED)
        s.put(u,72,38,'dark_prismarine_slab[type=top]')
        s.flat(u,38,u,37,FRAME,75)
        s.f(45+q*5,70,34,45+q*8,73,34,'mangrove_planks')
    path_stones(s,45,39,51)
    path_stones(s,45,3,29)
    path_stones(s,45,-29,-18)
    # 东小院矮墙漏窗与过门
    for j in (16,28,49):
        pierced(s,85,j,85,j+5)
    for j in (5,28):
        pierced(s,22,j,22,j+6)
    # 主殿前两侧花石，西路北院以疏散的山石围出小径。
    path_stones(s,-28,-42,-23)
    path_stones(s,-28,-3,34)
    for x,z,h in [(35,6,4),(56,22,4),(-35,-27,5),(-22,-39,5),(-36,-39,4)]:
        stone_group(s,x,z,h,x-z)
    # 墨池云：中卷西山朝东坐，座前留空，前卷西间窗封。
    s.f(0,70,-8,0,74,-4,FRAME)
    s.f(0,71,-7,0,73,-5,'red_terracotta')
    s.put(0,72,-6,'yellow_terracotta')
    s.flat(1,-8,4,-4,WOOD,70)
    s.flat(1,-7,2,-5,'yellow_carpet',71)
    s.flat(3,-7,3,-5,'spruce_slab',71)
    s.flat(5,-7,5,-5,'dark_oak_stairs[facing=west]',70)
    s.flat(0,5,4,5,WOOD,70)
    s.f(0,71,5,4,74,5,GLASS)
    for i in (0,2,4):
        s.f(i,71,5,i,74,5,'dark_oak_fence')
    s.f(0,73,5,4,73,5,WOOD)
    # 外砖门夹道与月门，圆洞由收角的半砖表示。
    for i in (6,10):
        s.put(i,71,-10,'dark_oak_stairs[facing='+('west' if i==6 else 'east')+']')
        s.put(i,73,-10,'dark_oak_stairs[half=top,facing='+('west' if i==6 else 'east')+']')
    path_stones(s,8,8,25)
    # 图 117 与改样中穿堂南同一井字。井圈收在一簇石间，封盖不打穿地形。
    for i,j,h in [(-2,0,1),(-2,-1,2),(-1,-2,1),(1,-2,2),(2,-1,1),(-1,2,1)]:
        s.f(15+i,69,51+j,15+i,68+h,51+j,'tuff' if i<0 else 'andesite')
    s.flat(14,50,16,52,'polished_andesite_slab',69)
    s.put(15,68,51,'polished_blackstone')
    s.put(15,69,51,'air')
    s.put(15,69,52,'stone_brick_stairs[facing=north]')
    # 随安室北面的长竹池。图117、118池长近三间，西廊与东套之间实有十七格。
    # 两端留半级，屋后小路可绕池，不从此处接水法。
    s.flat(-6,-52,10,-49,STONE,69)
    s.flat(-5,-51,9,-50,'grass_block',69)
    for u in (-6,10):
        s.flat(u,-52,u,-49,'smooth_stone_slab',69)
    for v,row in ((-51,(4,5,0,4,3,5,0,6,4,0,3,0,5,4,3)),
                  (-50,(0,3,0,5,0,0,4,5,0,0,4,3,0,5,0))):
        for u,h in enumerate(row,-5):
            for k in range(h):
                leaves='large' if k==h-1 else 'small' if k>=h-3 else 'none'
                s.put(u,70+k,v,'bamboo[age=1,leaves='+leaves+',stage='+str(int(k==h-1))+']')


def suian_basin_edge(s):
    """样016-3、016-1。水槽北端折回半格，后院西北角外只点山脚散石。"""
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v) or 'air'

    # 图117内框南端齐背台，北端出阶线。两格水仍通联，北头用含水半格回折。
    # 不穿隔墙，不起喷点。石衬厚度及材色仅为示意。
    if (all(at(19,70,v)=='water[level=0]' and at(18,70,v)=='polished_diorite_stairs[facing=west,waterlogged=true]'
            and at(19,69,v) in (PALE,'polished_andesite') for v in (-38,-37,-36))
            and all(at(19,70,v)==PALE for v in (-39,-35))):
        s.put(18,70,-38,'polished_diorite_stairs[facing=west,shape=inner_right,waterlogged=true]')
        s.put(19,70,-38,'polished_diorite_stairs[facing=north,waterlogged=true]')

    # 图117北坡南沿两处勾石，西缘转北。图118亦见西头的石簇。
    # 取墙外旱地半级与整级收脚。组间留土，不接成石墙或改动山脊标高。
    slab='andesite_slab'
    for u,v,m in ((-4,-62,'tuff'),(-4,-61,'andesite_stairs[facing=north]'),
                  (-5,-61,slab),(-5,-60,'mossy_cobblestone_slab'),
                  (-2,-57,slab),(-1,-57,'andesite'),(0,-57,'tuff'),
                  (1,-57,'cobblestone_slab'),(-1,-56,'mossy_cobblestone_slab'),
                  (16,-59,slab),(17,-59,'andesite'),(18,-59,'cobblestone_slab'),
                  (17,-58,'andesite_stairs[facing=north]')):
        if at(u,69,v)=='air' and at(u,70,v)=='air':
            s.put(u,69,v,m)


def suian_and_hanbi_frames(s):
    """长春仙馆样016-3、016-1。随安室西口、东套小隔、水槽西沿和含碧堂三道门。"""
    f,put,get=s.b.fill,s.b.set,s.b.get
    X,Z=FRAME+'[axis=x]',FRAME+'[axis=z]'
    def fold(x,z,side,top=73):
        state='[open=true,facing='+side+']'
        f(x,70,z,x,top-2,z,'dark_oak_trapdoor'+state)
        f(x,top-1,z,x,top,z,'birch_trapdoor'+state)
    # 图117、118分节长框在西次间南面，明间同处仅一点。台边二节合，
    # 余二节分收。保留明间游览口，不将其作为有档可证的原门。
    f(974,70,2316,975,70,2316,WOOD)
    f(974,71,2316,975,71,2316,'stripped_spruce_log[axis=x]')
    f(974,72,2316,975,73,2316,GLASS)
    f(974,74,2316,978,74,2316,X)
    f(976,70,2316,978,73,2316,'air')
    for i,side in ((976,'east'),(978,'west')):
        fold(i,2316,side)
    f(976,69,2316,978,69,2316,'stripped_dark_oak_log[axis=x]')
    # 三间北沿进深不同。明间窄台约二格，东次间北格约三格。
    # 不移动匾背，短榻、边靠均为低格的意译。
    f(980,70,2310,984,71,2310,'air')
    for i in (980,984):
        put(i,71,2308,WOOD)
        put(i,71,2309,'spruce_slab')
        put(i,72,2308,'dark_oak_fence')
    f(985,70,2308,985,73,2309,WOOD)
    f(985,72,2308,985,73,2309,'brown_stained_glass_pane')
    f(985,74,2308,985,74,2310,Z)
    f(986,70,2309,990,70,2309,WOOD)
    f(987,71,2309,989,71,2309,'light_gray_carpet')
    put(986,71,2309,'spruce_slab')
    # 东套北起第二、三间交缝的三短格，中口照原有过道薄收。
    for x,side in ((993,'east'),(994,'west')):
        fold(x,2309,side,72)
        put(x,69,2309,'stripped_spruce_log[axis=x]')
    # 水法朝套殿的一侧收进半格。台阶形石材的实面向西，槽内半格含水。
    # 三段原水、南北实堵、东西通口及背阶不变，不从竹池接水。
    if (all(get(999,70,z)=='water[level=0]' and get(998,70,z)==PALE
            for z in (2314,2315,2316)) and all(get(998,70,z)=='chiseled_stone_bricks'
            for z in (2313,2317))):
        f(998,70,2314,998,70,2316,'polished_diorite_stairs[facing=west,waterlogged=true]')

    # 含碧堂明间前后各四节，西缝内侧另有分节短口，东缝仅有弧线。
    # 南北扇收在室内一侧，前后廊单格通路保持原宽。
    for z,k in ((2392,1),(2400,-1)):
        for i in (950,954):
            put(i,70,z+k,WOOD)
            put(i,71,z+k,'stripped_spruce_log[axis=z]')
            f(i,72,z+k,i,73,z+k,'brown_stained_glass_pane')
            put(i,74,z+k,Z)
        f(951,69,z,953,69,z,'stripped_dark_oak_log[axis=x]')
    for z,side in ((2395,'south'),(2397,'north')):
        for i in (948,949):
            fold(i,z,side)
        put(948,74,z,X)
    f(949,69,2395,949,69,2397,'stripped_dark_oak_log[axis=z]')
    # 图117、118东套殿南梢对水有点记。上部向水院挑出，内收两侧短边。
    # 抬窗为示意，图不能确定开法。下槛与地齐，门下两格宽、高净空不占。
    for z,side in ((2314,'south'),(2315,'north')):
        put(996,72,z,'dark_oak_trapdoor[open=true,facing='+side+']')
        put(997,72,z,'oak_trapdoor[half=top,facing=east]')
        put(996,69,z,'stripped_dark_oak_log[axis=z]')
        put(996,73,z,Z)
    # 图117以书室面阔、进深分向折算。背墙外短台约一格宽、两格长，阶齐南端。
    # 仅当旧台、侧阶及槽水均在时收去北头，不以图118的省线拆除整台。
    if (all(get(1001,70,z)==PALE and get(999,70,z)=='water[level=0]' for z in (2314,2315,2316))
            and get(1002,70,2315)=='polished_andesite_stairs[facing=south]'
            and get(1001,69,2314)=='polished_andesite'):
        put(1001,70,2314,'air')
    # 含碧堂两次间均画工字短格。两端足不变，中段按窄线收腰，不指认具体器用。
    for x in (946,958):
        put(x,70,2396,'dark_oak_fence')


def suian(s):
    """样016-3与016-1。三间书室接四间套殿。主殿与套殿各计细间，不等分一列廊房。"""
    s.flat(0,-48,18,-36,STONE,69)
    s.flat(0,-48,18,-39,'polished_andesite',69)
    s.flat(1,-47,17,-40,'spruce_planks',69)
    for x in (0,18):
        s.f(x,70,-48,x,75,-39,PLASTER)
        s.flat(x,-48,x,-39,BRICK,70)
    s.f(0,70,-48,18,75,-48,PLASTER)
    s.flat(0,-48,18,-48,BRICK,70)
    for i in (0,6,12,18):
        for z in (-48,-39,-36):
            s.f(i,70,z,i,75,z,RED)
            s.put(i,70,z,PALE)
        s.flat(i,-48,i,-36,'dark_oak_log[axis=z]',75)
    for z in (-48,-39,-36):
        s.flat(0,z,18,z,'dark_oak_log[axis=x]',75)
    # 南面左右次间槛窗，明间开扇。北面收进窄隔，西侧一长条分隔。
    for x in (3,15):
        s.flat(x-2,-39,x+2,-39,WOOD,70)
        s.f(x-2,71,-39,x+2,74,-39,GLASS)
        for u in (x-1,x+1):s.f(u,71,-39,u,74,-39,'dark_oak_fence')
        s.flat(x-2,-39,x+2,-39,WOOD,73)
    for u in (7,11):s.f(u,70,-39,u,74,-39,WOOD)
    s.flat(7,-39,11,-39,WOOD,74)
    s.flat(6,-36,12,-36,GREEN,74)
    s.flat(0,-48,18,-39,'spruce_slab[type=top]',76)
    roof(s,9,-42,9,6,77,1,False)
    s.flat(7,-35,11,-35,'stone_brick_stairs[facing=north]',69)
    # 随安室内额。新排开的东套殿墙线退一格，匾心附在北壁梁下。
    s.flat(7,-48,11,-48,'blue_terracotta',74)
    for i in (7,11):s.put(i,74,-48,'stripped_spruce_log')
    s.b.plaque(s.x+9,74,s.z-47,'隨安室')
    # 样016-3。西次间西侧通长窄格分段，靠北设案，保留由明间入内的门。
    for v in (-47,-46,-45,-42,-41,-40):
        s.f(6,70,v,6,74,v,'spruce_planks')
        if v in (-46,-41):s.f(6,72,v,6,73,v,GLASS)
    s.flat(6,-44,6,-43,FRAME,74)
    for u in (1,2,3,4,5,7,8,9,10,11):
        s.put(u,70,-47,WOOD)
        s.put(u,71,-47,'dark_oak_slab')
    s.flat(1,-46,1,-40,WOOD,70)
    s.flat(2,-43,2,-40,WOOD,70)
    s.put(2,70,-46,WOOD)
    for v in (-46,-44,-41):
        s.flat(1,v,1 if v==-44 else 2,v,'spruce_slab',71)
    s.flat(1,-43,2,-42,'gray_carpet',71)
    # 图上北壁、西壁各有短分格。书架与横案按书室用途拟设。
    s.f(1,71,-47,4,73,-47,'bookshelf')
    s.f(3,71,-47,3,73,-47,FRAME)
    s.flat(1,-47,4,-47,WOOD,74)
    for u in (2,4):s.put(u,70,-45,'dark_oak_fence')
    s.flat(2,-45,4,-45,'dark_oak_slab',71)
    s.put(3,70,-46,'dark_oak_stairs[facing=north]')
    # 明间北坐床，南窗西端另有短矩形。前沿不侵入明间直路。
    s.flat(7,-46,11,-45,WOOD,70)
    s.flat(8,-46,10,-45,'light_blue_carpet',71)
    for u in (7,11):s.flat(u,-46,u,-45,'spruce_slab',71)
    s.flat(8,-47,10,-47,'spruce_planks',71)
    s.flat(7,-41,8,-40,WOOD,70)
    s.put(7,71,-40,'spruce_slab')
    s.put(8,71,-40,'light_gray_carpet')
    # 东次间南北各一段短隔，中央相向，接东山门。
    for v in (-45,-41):
        s.flat(12,v,17,v,WOOD,74)
        for u in (12,13,17):
            s.f(u,70,v,u,73,v,WOOD)
        s.f(13,71,v,13,73,v,GLASS)
        for u in (14,16):
            s.put(u,73,v,'spruce_slab[type=top]')
    s.flat(13,-47,17,-47,WOOD,70)
    s.flat(14,-47,16,-47,'spruce_slab',71)
    s.f(18,70,-44,18,73,-42,'air')
    s.flat(18,-44,18,-42,FRAME,74)


def xianguan_water_court_and_corner(s):
    """样016-3、016-1。水法小院北沿和西南转角。东西两处分别收边。"""
    X,Z=FRAME+'[axis=x]',FRAME+'[axis=z]'
    trim='polished_andesite'
    # 东水法。图117槽外尚有一圈，图118北边横线接到共墙。
    # 原游线沿西北角折出，留单列平口。靠水只作石衬，不补木架、暗管和喷头。
    s.flat(17,-39,17,-35,trim,69)
    s.flat(17,-39,19,-39,PALE,69)
    s.flat(17,-35,19,-35,PALE,69)
    s.flat(18,-39,19,-39,PLASTER,72)
    s.put(18,71,-39,trim)
    s.flat(18,-39,19,-39,PLASTER,73)
    s.flat(17,-39,19,-39,SLAB,74)
    s.put(17,73,-39,trim)
    s.put(19,71,-39,PALE)
    # 共墙北端贴廊收口，原有横路保留一格，未作为有档可稽的穿墙门。
    s.put(20,70,-41,BRICK)
    s.f(20,71,-41,20,73,-41,PLASTER)
    s.put(20,69,-40,trim)
    s.flat(20,-41,20,-39,trim,73)
    # 水院西北的短框贴东套侧墙。只做地面边线，不把点记认成井、机件或池。
    s.flat(17,-41,18,-41,trim,69)
    s.flat(17,-40,18,-40,trim,69)
    s.put(17,69,-40,STONE)
    s.put(19,69,-40,STONE)
    # 西房十一间自北接角间。补南墙，将旧退进两格的西山接回西房墙线。
    # 转角屋借南房西山。旧两屋之间的天缝收在南房高山外，不穿山开门。
    for u in (-92,-84,-83):
        s.f(u,70,41,u,73,47,'air')
    s.flat(-94,42,-81,48,BRICK,69)
    # 南阶仅见于南房明间。撤角间旧踏步，墙根留石边。
    s.flat(-91,50,-85,50,'air',69)
    s.flat(-94,49,-82,49,'andesite',69)
    s.flat(-93,41,-87,47,STONE,69)
    s.flat(-85,41,-81,47,trim,69)
    s.f(-94,70,42,-94,73,48,PLASTER)
    s.flat(-94,42,-94,48,BRICK,70)
    s.f(-94,71,43,-94,72,45,GLASS)
    s.f(-94,71,44,-94,72,44,'stripped_spruce_log')
    s.flat(-94,42,-94,48,Z,73)
    s.flat(-93,41,-93,42,BRICK,70)
    s.f(-93,71,41,-93,72,42,PLASTER)
    # 原角间东侧矮面随东山移到墙下。只作低台，不指名炕床。
    s.f(-85,70,43,-85,71,45,'air')
    s.flat(-81,43,-81,45,WOOD,70)
    s.put(-81,71,44,'gray_carpet')
    for v in (43,45):s.put(-81,71,v,'spruce_slab')
    s.f(-93,70,48,-81,72,48,PLASTER)
    s.flat(-93,48,-81,48,BRICK,70)
    s.f(-83,71,48,-82,72,48,GLASS)
    s.flat(-83,48,-82,48,WOOD,70)
    # 西房面院的檐内线向南穿到尽头，东侧小间从后廊入，两间仅在廊上相通。
    s.f(-86,70,41,-86,72,47,PLASTER)
    s.flat(-86,41,-86,47,BRICK,70)
    for v in (40,48):
        s.flat(-93,v,-81,v,X,73)
        for u in (-92,-86,-81):
            s.put(u,70,v,trim)
            s.f(u,71,v,u,72,v,'stripped_spruce_log')
    s.flat(-86,40,-86,48,Z,73)
    for v in (42,46):s.f(-86,70,v,-86,72,v,FRAME)
    for a,b in ((-91,-89),(-85,-84)):
        s.flat(a,40,b,40,'stripped_spruce_log[axis=x]',69)
        s.f(a,70,40,b,72,40,'air')
        for u,side in ((a,'east'),(b,'west')):
            s.put(u,70,40,'dark_oak_trapdoor[open=true,facing='+side+']')
            s.f(u,71,40,u,72,40,'birch_trapdoor[open=true,facing='+side+']')
    for u in (-88,-87,-83,-82):
        s.put(u,70,40,BRICK)
        s.f(u,71,40,u,72,40,GLASS if u in (-88,-82) else FRAME)
    # 屋面取旧角间坡向，延至西墙外一格，东止于南房原山面。北缘留西房瓦垄。
    for u in range(-95,-80):
        for v in range(39,50):
            d=abs(v-44)
            if d==5:
                s.put(u,74,v,SLAB)
            elif d>=3:
                s.put(u,74,v,SLATE)
                if d==3:s.put(u,75,v,SLAB)
            elif d:
                s.put(u,76-d,v,SLAB+'[type=top]')
                s.put(u,77-d,v,SLATE)
            else:
                s.put(u,75,v,X)
                s.f(u,76,v,u,77,v,SLATE)
                s.put(u,78,v,SLAB)
    for u in (-94,-86):
        for v in range(42,47):
            s.put(u,74,v,Z)
            if abs(v-44)==1:s.put(u,75,v,SLATE)
    # 除去旧两端凸起的瓦收边，顺坡挪到新西山，靠南房处续瓦至山墙。
    for v in (42,43,45,46):
        h=78-abs(v-44)
        for u in (-92,-84):
            s.put(u,h,v,'air')
        s.put(-94,h,v,SLAB)
    for u in (-92,-84,-83):
        s.flat(u,43,u,45,'air',74)
    for u in (-90,-83):
        s.put(u,74,44,'lantern[hanging=true]')
    # 南房两梢与次间之间短框近中，明间两侧短框靠南。两列口均让开中心轴。
    for u in (-75,-70,-64,-59):
        inner=u in (-70,-64)
        z=45 if inner else 43
        s.f(u,70,z,u,72,z+1,'air')
        s.flat(u,z,u,z+1,'stripped_spruce_log[axis=z]',69)
        for v,side in ((z,'south'),(z+1,'north')):
            s.put(u,70,v,'dark_oak_trapdoor[open=true,facing='+side+']')
            s.f(u,71,v,u,72,v,'birch_trapdoor[open=true,facing='+side+']')
        for v in ((43,44) if inner else (45,)):
            s.put(u,70,v,WOOD)
            s.f(u,71,v,u,72,v,GLASS if v==43 else FRAME)
        # 原内柱灯在 v44，仍吊于横梁正下。
        if inner:s.put(u,73,46,'dark_oak_slab[type=top]')


def suian_north_return(s):
    """样016-3图117、表十，参样016-1。东套北间转深，竹池东端同它之间留缝。"""
    # 四间仍共二丈二尺。以图上北间伸向水院界墙的一端对应表内一丈一尺，
    # 北间进深由五格改七格，第二间以南仍借旧墙。收分位置取整数，不挪斜门。
    beam=FRAME+'[axis=x]'
    tie=FRAME+'[axis=z]'
    for v in range(-50,-47):
        s.f(11,69,v,11,74,v,'air')
        s.put(11,68,v,STONE if v==-49 else 'andesite')
    s.flat(12,-50,19,-48,STONE,69)
    s.flat(13,-49,18,-48,'spruce_planks',69)
    s.f(12,70,-50,19,74,-48,'air')
    s.f(12,70,-50,19,73,-50,PLASTER)
    s.flat(12,-50,19,-50,BRICK,70)
    s.flat(12,-50,19,-50,beam,74)
    for u in (12,19):
        s.f(u,70,-49,u,73,-48,PLASTER)
        s.flat(u,-49,u,-48,BRICK,70)
        s.flat(u,-50,u,-48,tie,74)
        s.put(u,70,-50,PALE)
        s.f(u,71,-50,u,73,-50,FRAME)
        s.put(u,70,-48,PALE)
        s.f(u,71,-48,u,73,-48,FRAME)
    # 横隔与北墙之间一长横，两端有短回头。沿用矮面，不指定名物。
    s.flat(13,-49,18,-49,WOOD,70)
    s.flat(14,-49,17,-49,'light_gray_carpet',71)
    for u in (13,18):
        s.put(u,71,-49,'spruce_slab')
    # 贴邻后罩的旧封墙不凿口。北间南面三截短框，前两格下部通行。
    # 短边以贴墙薄扇表现。扇心、折法及肩高均属示意。
    s.flat(13,-47,14,-47,'stripped_dark_oak_log[axis=x]',69)
    for u,side in ((13,'east'),(14,'west')):
        s.put(u,73,-47,'dark_oak_stairs[half=top,facing='+side+']')
    for u in (17,18):
        s.put(u,70,-48,'dark_oak_trapdoor[open=true,facing=north]')
        s.f(u,71,-48,u,72,-48,'birch_trapdoor[open=true,facing=north]')
        s.put(u,73,-48,'dark_oak_stairs[facing=south,half=top]')
    s.flat(13,-48,18,-48,beam,74)
    # 檐外仍在旧竹池和后罩山头之间。新短坡止于原分间梁，不写入后罩墙。
    s.flat(11,-51,19,-48,SLATE,75)
    s.flat(12,-51,19,-48,SLAB,76)
    s.flat(14,-51,17,-48,SLATE,76)
    s.flat(15,-51,16,-48,SLAB,77)
    s.flat(14,-47,15,-47,SLATE,76)
    for v in (-50,-48):
        s.put(11,74,v,'dark_oak_stairs[facing=east,half=top]')
    # 主室后墙外一线折边，约一格，离竹池仍留两列院地。
    # 按图117取石边，北沿土色不满铺。回折紧贴套殿西肩。
    s.flat(-6,-46,10,-46,'polished_andesite',68)
    for u in (-6,-1,5,10):
        s.put(u,68,-46,STONE)
        s.put(u,75,-46,'dark_oak_stairs[half=top,facing=south]')
    s.put(10,68,-47,STONE)
    s.put(11,68,-48,'polished_andesite')
    xianguan_bamboo_return(s)


def xianguan_bamboo_return(s):
    """样016-3、016-1。竹池北沿接东套，西头止于后殿东山贴屋。"""
    def at(x,y,z):
        return s.b.get(x,y,z) or 'air'
    put=s.b.set
    def fit(x,y,z,t):
        if at(x,y,z)=='air':
            put(x,y,z,t)
    # 只在原四组山石之后的横院已经存在时施工。旧横墙转作小房北面。
    if not (at(970,69,2296)==BRICK and at(970,71,2296)==PLASTER
            and at(996,71,2299)==BRICK and at(992,71,2302)==FRAME):
        return
    trim='polished_andesite'
    post='stripped_spruce_log'
    beam='dark_oak_log[axis=x]'
    tie='dark_oak_log[axis=z]'
    # 东山外小格独立收顶，贴山但不穿殿。图117北面短框偏西，按一格门处理。
    for x in range(969,974):
        for z in range(2296,2301):
            edge=x in (969,973) or z in (2296,2300)
            fit(x,68,z,trim if edge else BRICK)
            if z>2296 and edge:
                stud=x in (969,973) and z==2300
                fit(x,69,z,trim if stud else BRICK)
                for y in (70,71,72):
                    fit(x,y,z,post if stud else BRICK if y==70 else PLASTER)
                fit(x,73,z,tie if x in (969,973) else beam)
            elif not edge:
                fit(x,73,z,beam if z==2298 else 'spruce_planks')
    for y in (69,70,71):
        put(970,y,2296,'air')
        put(971,y,2296,trim if y==69 else post)
    put(970,68,2296,'stripped_dark_oak_log[axis=x]')
    for x in (969,970,971,972,973):
        if x!=969:
            put(x,72,2296,beam)
            put(x,73,2296,beam)
        for z in range(2297,2300):
            fit(x,74,z,SLATE)
        for z,side in ((2296,'south'),(2300,'north')):
            if x!=969 or z!=2296:
                put(x,74,z,'deepslate_tile_stairs[facing='+side+']')
        fit(x,74,2295,SLAB)
        fit(x,74,2301,SLAB)
        fit(x,75,2298,'polished_deepslate' if x in (969,973) else 'polished_deepslate_slab')
    for x in (970,972):
        fit(x,73,2295,'dark_oak_stairs[facing=south,half=top]')
    # 图117东壁细线，图118同处有短笔。仅给高窗，不另开通往山脚的门。
    for z in (2297,2298):
        put(973,71,z,'white_stained_glass_pane')
        put(973,72,z,tie)
    fit(970,68,2295,trim)
    fit(970,69,2295,'polished_andesite_slab')
    fit(971,68,2295,BRICK)

    # 竹池后横界背山，贴北沿走，在东端向南归东套山墙。
    # 丽景轩后罩西侧点砌口在墙外，原堵口和外山间通道均保留。
    for x,z in ([(u,2299) for u in range(974,993)]+[(992,2300),(992,2301)]):
        fit(x,69,z,'cobblestone')
        fit(x,70,z,BRICK)
        for y in (71,72):
            fit(x,y,z,PLASTER)
        fit(x,73,z,SLATE)
        fit(x,74,z,'polished_deepslate_slab' if (x,z)==(992,2299) else SLAB)


def suian_suite(s):
    """图117、118。随安室东套四间与后罩并列，套殿东门在共墙以南。"""
    # 旧廊屋面在西山内本来仅为一线侧挑，止在新山墙上，不留室内悬瓦。
    s.flat(-6,-44,-6,-37,'air',75)
    s.flat(-6,-35,-6,-34,'air',75)
    # 四段南北柱距仍为3、4、4、3。西侧依主屋山墙向北伸出。
    s.flat(11,-50,16,-36,STONE,69)
    s.flat(12,-49,15,-37,'spruce_planks',69)
    s.f(11,70,-50,16,74,-50,PLASTER)
    s.f(11,70,-49,11,74,-46,PLASTER)
    s.f(11,70,-36,16,74,-36,WOOD)
    s.f(16,70,-50,16,74,-36,PLASTER)
    for z in (-50,-47,-43,-39,-36):
        s.f(16,70,z,16,74,z,FRAME)
        s.flat(12,z,16,z,FRAME+'[axis=x]',74)
    s.f(16,71,-49,16,72,-48,GLASS)
    s.f(16,71,-46,16,72,-46,GLASS)
    s.f(16,70,-38,16,73,-37,'air')
    # 东山门与主屋连通，靠南矮格让开门口。
    for v in (-47,-43):
        s.f(12,70,v,12,73,v,WOOD)
        s.flat(13,v,15,v,'dark_oak_slab[type=top]',73)
    s.f(12,70,-39,12,73,-39,WOOD)
    s.flat(12,-49,15,-49,WOOD,70)
    s.flat(12,-49,15,-49,'spruce_slab',71)
    s.flat(12,-37,13,-37,WOOD,70)
    s.flat(12,-37,13,-37,'gray_carpet',71)
    s.put(12,71,-37,'dark_oak_slab')
    # 两处合山各收半坡，四间纵屋的檐不越入主屋或后罩。
    s.flat(11,-51,16,-35,SLATE,75)
    s.flat(12,-51,15,-35,SLAB,76)
    s.flat(13,-51,14,-35,SLATE,76)
    for z in (-50,-36):
        s.flat(11,z,16,z,FRAME+'[axis=x]',74)
    for z in (-45,-41):
        s.put(14,73,z,'lantern[hanging=true]')
        s.flat(12,z,15,z,FRAME+'[axis=x]',74)
    # 先做北院东墙，让后来绿荫轩的山柱与瓦口保持完整。
    s.wall(28,-54,28,-48)
    # 图117、118短框贴东墙，水槽与水量沿旧站。石衬、边框的断面为推定。
    trim='polished_andesite'
    s.flat(17,-40,20,-34,trim,69)
    s.flat(11,-35,16,-34,STONE,69)
    s.f(20,70,-40,20,73,-34,PLASTER)
    s.flat(20,-40,20,-34,SLAB,74)
    s.f(17,70,-34,20,73,-34,PLASTER)
    s.flat(17,-34,20,-34,SLAB,74)
    s.flat(17,-34,20,-34,BRICK,70)
    s.flat(20,-38,20,-35,BRICK,70)
    s.flat(20,-38,20,-36,trim,71)
    # 贴水一面收石压条，后面仍是实壁。墙下不穿水管，也不指定出水点。
    s.flat(20,-38,20,-36,PALE,72)
    for z in (-39,-35):
        s.put(18,70,z,'chiseled_stone_bricks')
        s.put(19,70,z,PALE)
        s.put(19,71,z,'polished_diorite_slab')
    s.flat(18,-38,18,-36,PALE,70)
    s.flat(19,-38,19,-36,'water[level=0]',70)
    # 北端开口与两院共用的檐下一线对正，避开石槽北缘。
    s.f(20,70,-40,20,72,-40,'air')
    s.flat(20,-40,20,-38,FRAME+'[axis=z]',73)
    # 样016-3短框背后的横线及周围折边。另一图未细绘，低台只取外轮廓。
    s.flat(21,-40,23,-35,trim,69)
    s.flat(21,-38,21,-36,PALE,70)
    s.flat(22,-38,22,-36,'polished_andesite_stairs[facing=west]',70)
    s.flat(23,-37,23,-35,'polished_andesite_slab',70)
    s.flat(21,-35,22,-35,'polished_andesite_slab',70)
    s.flat(24,-40,24,-35,'stone_brick_stairs[facing=west]',69)
    s.flat(21,-34,23,-34,BRICK,69)


def lijing_rear_court(s):
    """样016-3、016-1。丽景轩后房借绿荫轩原西山，随安室水法背后另折一段短墙。"""
    # 只认已经分屋、套殿已校正的柱线。早期联台稿无此院，不能向邻屋借墙。
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v)
    if not (all(at(u,70,v)==PALE for u in (16,20,24,28) for v in (-47,-41))
            and all(at(29,71,v) in (PLASTER,RED) for v in range(-47,-41))
            and all(at(18,70,v)==PALE and at(19,70,v)=='water[level=0]' for v in (-38,-37,-36))):
        return
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    light='polished_andesite'
    pane='brown_stained_glass_pane'

    # 后房。两图上后房前后线约为前轩进深的五至六成。北壁不迁，前口北退一格。
    # 东头原有紧贴绿荫轩实体山墙的第二道白壁，改为借山。邻屋柱脚、山墙及屋面不写入。
    s.f(17,70,-46,28,74,-41,'air')
    s.flat(17,-46,28,-43,'spruce_planks',69)
    s.flat(17,-42,28,-42,BRICK,69)
    s.flat(17,-41,28,-41,light,69)
    s.flat(21,-41,24,-41,STONE,69)
    s.put(24,70,-47,BRICK)
    s.f(24,71,-47,24,73,-47,PLASTER)
    for v in (-47,-42):
        s.flat(17,v,28,v,hx,74)
        for u in (20,25):
            s.put(u,70,v,PALE)
            s.f(u,71,v,u,73,v,FRAME)
    # 后门朝北院，南门落在后罩明间。两面均保持一对可穿行的中格。
    for v in (-47,-42):
        s.flat(21,v,24,v,hx,73)
        for u,face in ((21,'east'),(24,'west')):
            s.put(u,70,v,WOOD)
            s.f(u,71,v,u,72,v,'dark_oak_fence')
            if v==-42:
                s.put(u,70,v-1,'spruce_trapdoor[facing='+face+',open=true]')
                s.f(u,71,v-1,u,72,v-1,'birch_trapdoor[facing='+face+',open=true]')
    # 图117两次间北边各一横格，贴北壁做矮坐面。内隔开口留在南半，未按题签安床帐。
    for x,j in ((18,20),(27,25)):
        s.flat(x-1,-42,x+1,-42,BRICK,70)
        s.f(x-1,71,-42,x+1,72,-42,GLASS)
        s.f(x,71,-42,x,72,-42,FRAME)
        s.flat(x-1,-42,x+1,-42,hx,73)
        s.flat(x-1,-46,x+1,-45,WOOD,70)
        s.flat(x,-46,x,-45,'gray_carpet',71)
        for u in (x-1,x+1):
            s.flat(u,-46,u,-45,'spruce_slab',71)
        s.flat(j,-46,j,-45,WOOD,70)
        s.f(j,71,-46,j,72,-46,pane)
        s.f(j,71,-45,j,72,-45,FRAME)
        s.flat(j,-46,j,-43,hz,73)
        s.flat(x-1,-44,x+1,-44,hx,74)
        s.put(x,73,-44,'lantern[hanging=true]')
    # 旧檐下的一排移给前廊，檐柱与水法东墙北端相接。收瓦不侵西邻套殿的长坡。
    s.f(17,74,-40,28,75,-40,'air')
    s.put(20,74,-40,SLAB)
    s.flat(17,-41,28,-41,'spruce_slab[type=top]',74)
    for u in (20,25,28):
        s.flat(u,-46,u,-41,hz,74)
    s.flat(16,-44,27,-44,'air',77)
    s.flat(16,-42,28,-42,'air',76)
    for v in range(-48,-40):
        rise=min(v+48,-41-v)
        s.flat(17 if rise==0 else 16,v,28,v,SLAB if not rise else SLATE,75)
        if rise>=2:
            s.flat(16,v,28,v,SLAB if rise==2 else SLATE,76)
    # 贴绿荫轩台边补下院踏步，避免东门把原下阶挤成死角。
    s.flat(26,-40,27,-40,'stone_brick_stairs[facing=north]',69)

    # 图117、118槽背至东折边约半间。门口在东边偏北，南段折西至共墙。
    # 沿用水槽和原三格静水及北通口。门宽、矮墙漏格与立面收头为通行和观感推拟。
    s.flat(24,-38,24,-35,BRICK,69)
    s.flat(21,-34,24,-34,BRICK,69)
    s.flat(21,-34,23,-34,BRICK,70)
    s.flat(24,-38,24,-34,BRICK,70)
    s.flat(24,-38,24,-34,PLASTER,71)
    s.flat(24,-37,24,-34,SLAB,72)
    # 薄界取矮石槛，不垒成高实墙。两边内收半格，不模拟无实证的花样。
    for v,face in ((-37,'north'),(-36,'south')):
        s.put(24,70,v,'stone_brick_stairs[facing='+face+']')
        s.put(24,71,v,'polished_andesite_stairs[half=top,facing='+face+']')
    s.flat(21,-34,23,-34,SLAB,71)
    for v in (-41,-38):
        s.put(24,70,v,BRICK)
        s.f(24,71,v,24,72,v,PLASTER)
    s.flat(24,-41,24,-38,light,73)
    s.put(24,74,-41,hz)
    s.flat(24,-40,24,-38,SLAB,74)

    # 前轩只调整明间的边扇和靠侧收入的薄扇，保留北枋内额与原横隔。
    for v,w in ((-29,-28),(-20,-21)):
        for u,face in ((20,'east'),(25,'west')):
            s.put(u,70,v,WOOD)
            s.f(u,71,v,u,72,v,'dark_oak_fence')
            s.put(u,70,w,'spruce_trapdoor[facing='+face+',open=true]')
            s.f(u,71,w,u,72,w,'birch_trapdoor[facing='+face+',open=true]')


def lijing(s):
    """样016-3、016-1。丽景轩在墨池云与仙馆之间，北隔小院对三间后罩房。"""
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    axes=(13,19,26,32)
    rear=(16,20,24,28)
    trim='polished_andesite'
    half='spruce_slab[type=top]'
    # 表十每间一丈、进深一丈四尺。台高一格，殿身柱线同东顺山殿取19乘9。
    # 廊深另估。北廊东端贴绿荫轩台口。南檐外侧避开墨池云东小间。
    s.flat(13,-30,32,-19,trim,69)
    s.flat(13,-31,28,-31,trim,69)
    s.flat(14,-30,31,-19,STONE,69)
    s.flat(14,-28,31,-21,'spruce_planks',69)
    for u in (13,32):
        s.f(u,70,-29,u,75,-20,PLASTER)
        s.flat(u,-29,u,-20,BRICK,70)
    for u in axes:
        for v in (-31,-29,-20):
            # 绿荫轩台口的旧柱在后一格，转角仅留挑枋。
            if (u,v)==(32,-31):continue
            s.f(u,70,v,u,74,v,RED)
            s.put(u,70,v,PALE)
        s.flat(u,-31,u,-19,hz,75)
        s.put(u,74,-19,hz)
    for v in (-31,-29,-20,-19):
        s.flat(13,v,32,v,hx,75)
    for v in (-29,-20):
        for x in (16,29):
            s.flat(x-2,v,x+2,v,WOOD,70)
            s.f(x-2,71,v,x+2,74,v,GLASS)
            s.f(x,71,v,x,74,v,FRAME)
            s.flat(x-2,v,x+2,v,hx,73)
        s.flat(20,v,25,v,WOOD,74)
        for u in (20,25):
            j=v+(1 if v==-29 else -1)
            s.f(u,70,v,u,73,v,FRAME)
            s.put(u,70,j,WOOD)
            s.f(u,71,j,u,72,j,'brown_stained_glass_pane')
            s.put(u,73,j,hz)
    # 保持内额在原北枋。北面添一格进深后，枋仍在门内，额旁不设落地柱或灯。
    s.flat(19,-28,26,-28,hx,75)
    s.flat(20,-28,25,-28,WOOD,74)
    for u in (19,26):
        # 西南横格与东山纵格分置。短槅中间留三格口。
        for a,b,j in ((-28,-26,-26),(-22,-21,-22)):
            s.flat(u,a,u,b,WOOD,70)
            s.f(u,71,a,u,72,b,'brown_stained_glass_pane')
            s.flat(u,a,u,b,hz,73)
            s.f(u,70,j,u,73,j,FRAME)
        s.flat(u,-28,u,-21,hz,74)
        s.put(u,73,-25,'dark_oak_stairs[facing=north,half=top]')
        s.put(u,73,-23,'dark_oak_stairs[facing=south,half=top]')
    s.flat(14,-22,18,-21,WOOD,70)
    s.flat(15,-22,17,-21,'light_blue_carpet',71)
    for u in (14,18):s.flat(u,-22,u,-21,'dark_oak_slab',71)
    for v,side in ((-27,'north'),(-25,'south')):
        s.put(14,70,v,'dark_oak_stairs[facing='+side+',half=top]')
    s.put(14,70,-26,'dark_oak_slab[type=top]')
    s.put(14,71,-26,'white_carpet')
    s.put(14,71,-27,'polished_blackstone_slab')
    s.put(15,70,-26,'dark_oak_stairs[facing=east]')
    # 东次间进深方向隔出长条。取矮坐面、北高格及南端板，不定旧物。
    s.flat(30,-28,31,-21,WOOD,70)
    s.flat(30,-26,31,-23,'light_blue_carpet',71)
    s.flat(30,-22,31,-22,'birch_slab',71)
    for v in (-28,-26,-22,-21):
        s.f(30,71,v,30,73,v,FRAME)
    for y in (71,72):
        s.put(30,y,-27,half)
        s.put(31,y,-27,half)
    s.flat(30,-28,30,-21,hz,74)
    for u in (16,29):
        s.flat(u-2,-24,u+2,-24,hx,75)
        s.put(u,74,-24,'chain')
        s.put(u,73,-24,'lantern[hanging=true]')

    # 卷棚两端止于山墙，檐头短出。双脊檩在相邻两行，南廊口受墙线限缩。
    for v in range(-32,-17):
        # 西邻与绿荫轩的瓦口原已伸至此处，交接时收本轩瓦尾。
        if v==-18:
            s.flat(19,v,24,v,SLAB,76)
            s.flat(26,v,32,v,SLAB,76)
            continue
        if v<=-30:
            if v==-30:s.flat(13,v,27,v,hx,76)
            s.flat(13,v,27,v,SLATE if v==-31 else SLAB,77 if v==-30 else 76)
            continue
        d=min(v+32,-18-v)
        top=76+d//2
        if d>1:
            for u in (13,32):s.f(u,76,v,u,top-1,v,PLASTER)
            s.flat(14,v,31,v,hx if not d%2 else half,top-1)
        s.flat(13,v,32,v,SLAB if not d%2 else SLATE,top)
        for u in (13,32):
            s.put(u,top,v,'polished_deepslate' if d%2 else 'polished_deepslate_slab')
            if d%2:s.put(u,top+1,v,'polished_deepslate_slab')
    for u in axes:s.flat(u,-29,u,-20,hz,76)
    for v in (-25,-24):
        s.flat(14,v,31,v,hx,78)
        s.flat(13,v,32,v,SLATE,79)
        for u in (13,32):s.put(u,80,v,'polished_deepslate_slab')
    s.flat(21,-32,24,-32,'stone_brick_stairs[facing=south]',69)
    s.flat(27,-18,31,-18,'stone_brick_stairs[facing=north]',69)
    # 西廊廊头两柱贴轩柱，收上段短枋，让出南檐下一线横道。
    for u in (24,26):
        s.f(u,70,-19,u,72,-19,'air')
        s.put(u,73,-19,hz)
    s.flat(24,-19,26,-19,hx,74)

    # 三间后罩。套殿东墙与绿荫轩西山之间只余十二格，保留原三跨并补足进深。
    # 图117两侧北格和南侧口。明间正对水法背台的北缘，向东下阶入院。
    s.flat(16,-47,28,-41,BRICK,69)
    s.flat(17,-46,27,-42,'spruce_planks',69)
    for u in (16,28):
        s.f(u,70,-47,u,74,-41,PLASTER)
    for v in (-47,-41):
        if v==-47:
            s.f(17,70,v,27,73,v,PLASTER)
            s.flat(17,v,27,v,BRICK,70)
            # 北墙当中图示短口。作窄门通后院，不再借西北墙缺口绕入。
            s.f(22,70,v,23,72,v,'air')
            s.f(21,70,v,21,72,v,WOOD)
            s.f(21,71,v,21,72,v,GLASS)
        else:
            for x in (18,26):
                s.flat(x-1,v,x+1,v,BRICK,70)
                s.f(x-1,71,v,x+1,73,v,GLASS)
                s.f(x,71,v,x,73,v,FRAME)
        s.flat(21,v,23,v,hx,73)
        s.flat(16,v,28,v,hx,74)
        for u in rear:
            s.f(u,70,v,u,73,v,FRAME)
            s.put(u,70,v,PALE)
    for u in rear:
        s.flat(u,-46,u,-42,hz,74)
    # 共山仍保留套殿东檐的第三柱。
    s.f(16,70,-43,16,73,-43,FRAME)
    for x,j in ((18,20),(26,24)):
        s.f(j,70,-46,j,73,-44,WOOD)
        s.f(j,71,-45,j,72,-45,GLASS)
        s.flat(j,-43,j,-42,half,73)
        s.flat(x-1,-46,x+1,-45,WOOD,70)
        s.flat(x,-46,x,-45,'gray_carpet',71)
        for u in (x-1,x+1):s.flat(u,-46,u,-45,'spruce_slab',71)
        s.flat(x-1,-43,x+1,-43,hx,74)
        s.put(x,73,-43,'lantern[hanging=true]')
    for v in range(-48,-39):
        k=min(v+48,-40-v)
        s.flat(17 if k==0 else 16,v,28,v,SLAB if k==0 else SLATE,75)
        if k>=2:
            s.flat(16,v,28,v,SLAB if k==2 else SLATE,76)
        if k==4:s.flat(16,v,27,v,SLAB,77)
    for v in (-48,-40):
        s.flat(16,v,28,v,half,74)
        for u in rear:s.put(u,74,v,hz)

    # 罩后边院。样016-3西侧门口旁有红签，留砌补砖面，北墙接回旧墙。
    s.wall(16,-54,22,-54)
    s.wall(16,-54,16,-51)
    s.f(16,69,-53,16,72,-52,BRICK)
    s.flat(16,-53,16,-52,hz,73)
    s.flat(17,-48,27,-48,BRICK)
    s.flat(21,-51,23,-48,STONE)
    s.flat(22,-48,23,-48,'stone_brick_stairs[facing=south]',69)
    s.flat(21,-40,28,-32,BRICK)
    s.flat(25,-40,26,-32,STONE)
    s.flat(11,-33,20,-32,BRICK)
    s.flat(12,-33,15,-33,'stone_brick_stairs[facing=north]',69)
    s.flat(21,-33,23,-32,STONE)
    # 随安室前石径回接旧路。丽景轩西贴山廊，从两头上半级台阶。
    s.flat(0,-32,4,-30,BRICK)
    s.flat(2,-31,10,-30,BRICK)
    s.flat(2,-32,2,-30,STONE)
    s.flat(3,-30,10,-30,STONE)
    s.flat(10,-31,12,-19,BRICK)
    s.flat(12,-19,16,-19,STONE)
    s.flat(11,-31,31,-29,BRICK)
    s.flat(11,-31,11,-19,STONE)
    s.flat(20,-31,23,-29,STONE)
    for u in (14,28):s.flat(u,-31,u,-29,trim)
    s.flat(12,-31,12,-30,'stone_brick_stairs[facing=east]',69)
    s.put(12,69,-19,'stone_brick_stairs[facing=east]')
    for v in (-30,-25,-20):
        s.put(10,69,v,PALE)
        s.f(10,70,v,10,72,v,RED)
        s.flat(10,v,12,v,hx,73)
    s.flat(10,-31,10,-19,hz,73)
    s.flat(10,-31,10,-19,SLAB,74)
    s.flat(11,-31,12,-19,SLATE,74)
    s.flat(12,-31,12,-19,SLAB,75)
    # 轩东山的短廊北接绿荫轩，向南折回仙馆西廊。保留旧台口和绿荫轩原柱。
    s.flat(33,-30,35,-19,BRICK,69)
    s.flat(34,-30,34,-19,STONE,69)
    s.flat(33,-18,34,-18,'stone_brick_stairs[facing=north]',69)
    for v in (-29,-24,-19):
        s.put(35,70,v,PALE)
        s.f(35,71,v,35,73,v,RED)
        s.flat(32,v,35,v,hx,74)
    s.flat(35,-31,35,-19,hz,74)
    s.flat(35,-30,35,-19,SLAB,75)
    s.flat(33,-30,34,-19,SLATE,75)
    s.flat(33,-29,33,-19,SLAB,76)


def service_south_details(s):
    """样016-1西岸南房。以中三间前廊和向南同线的后墙定格。"""
    ax='spruce_log[axis=x]'
    az='spruce_log[axis=z]'
    # 西端两间据图内短线留出一道窗前窄带。墨书有火字，余字存疑，不另添灶。
    s.flat(-14,31,-10,31,ax,73)
    for x in (-14,-10):
        s.put(x,70,31,BRICK)
        s.f(x,71,31,x,72,31,'stripped_spruce_log')
        s.flat(x,30,x,31,az,74)
    for x in (-13,-11):
        s.put(x,72,31,'brown_stained_glass_pane')
    s.flat(-19,29,-17,29,ax,71)
    s.flat(-19,29,-17,29,GLASS,72)
    # 廊内中三间，图中西间靠后短横隔，中间有一折，东间有细分。
    s.flat(-8,32,-4,32,ax,73)
    s.flat(-8,32,-7,32,'spruce_slab[type=top]',71)
    for x in (-8,-4):
        s.f(x,70,32,x,72,32,FRAME)
    s.flat(-1,32,-1,34,WOOD,70)
    s.flat(-1,34,2,34,WOOD,70)
    s.flat(-1,33,-1,34,'spruce_slab',71)
    s.flat(0,34,2,34,'spruce_slab',71)
    s.flat(4,32,8,32,ax,73)
    s.f(6,70,33,6,73,34,'stripped_spruce_log')
    s.flat(6,32,6,34,az,74)
    # 廊下折入门扇，梢间槛上收一层透光亮子。原来的三处进门都保留。
    for x in (-12,0,18):
        s.flat(x-1,29,x+1,29,'brown_stained_glass_pane',73)
        for j in (-2,2):
            u=x+j
            s.put(u,70,30,WOOD)
            s.f(u,71,30,u,72,30,'spruce_trapdoor[open=true,facing='+('west' if j>0 else 'east')+']')
            s.put(u,73,30,az)
    for x in (-18,-6,6,12):
        s.flat(x-2,29,x+2,29,ax,73)
        for u in (x-2,x+2):
            s.put(u,72,29,'stripped_spruce_log')
    for u in (-9,-3,3,9):
        s.put(u,74,26,'spruce_stairs[facing=south,half=top]')
        s.flat(u,27,u,29,az,74)
    # 东翼仍留通长后路。门前短枋与两端窗下槛取每间现有柱位。
    s.flat(15,31,15,33,az,73)
    s.flat(17,28,19,28,ax,74)
    for x in (13,14):
        s.put(x,71,29,'spruce_planks')
    # 东山与临河三间之间原有一口。两扇沿南北向伏在墙厚内。
    for x in (21,25):
        s.put(x,69,31,'polished_andesite')
        s.f(x,70,31,x,73,31,'stripped_spruce_log')
        s.f(x,70,30,x,72,30,WOOD)
        s.put(x,73,30,az)
    for x in (22,24):
        s.put(x,73,31,'dark_oak_stairs[half=top,facing='+('west' if x<23 else 'east')+']')
    s.flat(22,30,24,32,STONE)


def service_wall_returns(s):
    """长春仙馆夹河西岸，按样016-1收北横房、临河丁字房的内隔。"""
    # 仅在已建房身的木台和梁下接续。早期只带两排朱线房的分区没有这两组墨线屋。
    def block(x,y,z):
        return s.b.blocks.get((s.x+x,y,s.z+z))
    tie='spruce_log[axis=x]'
    longitudinal='spruce_log[axis=z]'
    post='stripped_spruce_log'
    if block(0,70,-33)==block(5,70,-33)==WOOD and block(3,74,-33)==longitudinal:
        # 北横房后短线跨中、东二间，经过柱缝。保留西梢廊门，两台接到同一后柱。
        s.flat(-2,-33,8,-33,tie,70)
    if block(24,74,-19)!='dark_oak_log[axis=z]' or block(20,70,-19)!=WOOD:
        return
    # 沿河第二组三间。明间向西后出，西端短线内收一格，两侧短线分近半深。
    # 不把南侧折口延到夹巷。三个窗面由两转角的边柱和窗槛相连。
    for z in (-22,-17):
        s.flat(20,z,23,z,tie,71)
        s.f(20,72,z,20,73,z,post)
    s.flat(19,-21,19,-18,longitudinal,71)
    s.flat(19,-21,19,-18,longitudinal,74)
    s.flat(20,-21,20,-18,longitudinal,74)
    for z in (-21,-18):
        s.put(20,71,z,WOOD)
        s.f(20,72,z,20,73,z,'spruce_fence')
    # 南北两间图中各有一道顺进深中点的纵线，开口高度不明。隔上透光，贴明间
    # 的一端各留两格。后框通到梁底，东廊与西窗下均能回身。
    for a,b in ((-25,-23),(-11,-15)):
        sign=1 if a<b else -1
        s.flat(27,a,27,b,longitudinal,74)
        s.f(27,70,a,27,73,a,post)
        if a==-25:
            s.flat(25,a,26,a+1,WOOD,70)
        else:
            s.f(27,70,a-2,27,71,a-1,'spruce_planks')
            s.f(27,72,a-2,27,73,a-1,GLASS)
        s.flat(27,b-sign,27,b,longitudinal,73)


def island_service(s):
    """样016-1与样1203重合的西岸执事小院。原点在两排房间的院心。"""
    plank='spruce_planks'
    joist='dark_oak_log[axis=x]'
    plate='dark_oak_log[axis=z]'
    # 顺山就地整台，水边保留原坡。西界续往北院，东南经墙门出入。
    s.land(-23,-21,22,37)
    s.land(23,19,39,44)
    s.flat(-22,-20,21,36,'coarse_dirt')
    s.flat(-21,23,21,28,BRICK)
    s.flat(18,23,27,39,'coarse_dirt')
    s.flat(-1,-23,1,25,'gravel')
    s.flat(-17,24,29,26,'gravel')
    s.flat(22,24,24,45,'gravel')
    s.flat(22,28,24,34,BRICK)
    s.flat(20,36,22,45,'gravel')
    # 素土地内只沿通行带和散水铺石。外沿留自然草土过渡。
    rng=Random(1601)
    for u in range(-21,22):
        for v in range(-20,23):
            if abs(u)>2 and v not in (-1,0,1,19,20,21) and rng.random()<.18:
                s.put(u,68,v,'dirt')
            if (v<-16 or u>19) and abs(u)>1 and rng.random()<.72:
                s.put(u,68,v,'grass_block')
    s.wall(-23,-24,-23,32,h=4)
    s.wall(-23,32,-21,32,h=4)
    # 两座五间，相向开门。局部坐标 i 正向院心，v 正向南。
    for side in (-1,1):
        x=side*15
        def fill(i,y,v,j,Y,w,m):
            s.f(x-side*i,y,v,x-side*j,Y,w,m)
        def put(i,y,v,m):
            s.put(x-side*i,y,v,m)
        fill(-4,69,-15,4,69,15,BRICK)
        fill(-3,69,-14,3,69,14,'polished_andesite')
        fill(6,68,-15,7,68,21,BRICK)
        fill(5,68,19,15,68,21,'gravel')
        fill(5,68,-16,5,68,16,'andesite')
        for v in range(-16,17,4):
            put(5,68,v,'polished_andesite')
        # 后墙少开高窗。前脸木扇与砖槛女墙交替，檐下有通枋及挑檐木。
        for i in (-4,4):
            fill(i,70,-15,i,74,15,PLASTER)
            fill(i,70,-15,i,70,15,BRICK)
            fill(i,74,-15,i,74,15,plate)
        axes=(-15,-9,-3,3,9,15)
        for v in axes:
            for i in (-4,4):
                put(i,70,v,STONE)
                fill(i,71,v,i,74,v,FRAME)
            fill(-5,75,v,5,75,v,joist)
        # 图上背侧短线各异。推作矮榻、置物台和分隔，背面不另辟通门。
        doors=(-6,0,12) if side<0 else (-12,0,6)
        for v in (-12,-6,0,6,12):
            fill(-4,72,v-1,-4,73,v+1,GLASS)
            fill(-4,72,v,-4,73,v,'spruce_fence')
            fill(4,71,v-2,4,73,v+2,plank)
            for j in (-2,-1,1,2):
                fill(4,72,v+j,4,73,v+j,GLASS)
            fill(4,71,v,4,73,v,FRAME)
            if v in doors:
                fill(4,70,v-1,4,73,v+1,'air')
                for j in (-2,2):
                    fill(4,70,v+j,4,73,v+j,'stripped_spruce_log')
                    put(4,72,v+j,GLASS)
                    put(5,69,v+j,STONE)
                fill(4,69,v-1,4,69,v+1,plate)
                face='east' if side>0 else 'west'
                fill(5,69,v-1,5,69,v+1,'stone_brick_stairs[facing='+face+']')
                if v==0:
                    fill(8,68,v-1,15,68,v+1,'gravel')
            else:
                fill(4,71,v-2,4,71,v+2,BRICK)
                # 窗心立棂接槛，棂式推定。
                for j in (-1,1):
                    fill(4,72,v+j,4,73,v+j,'spruce_fence')
        for v in (-9,-3,3,9):
            fill(-3,70,v,3,74,v,plank)
            fill(-1,70,v,1,73,v,'air')
            for i in (-2,2):
                fill(i,70,v,i,73,v,FRAME)
            fill(-3,74,v,3,74,v,joist)
        # 样016-1院心两列。朱线内的小圈不另定为井、盆、炉。以下只落短线的范围，
        # 以低木台与边枋分出靠墙部分。台高、木色和栏口是近观推拟，过门保留中路。
        if side<0:
            fill(2,70,-14,3,70,-10,WOOD)
            fill(2,71,-14,3,71,-10,'gray_carpet')
            fill(-3,70,-8,-2,70,-4,WOOD)
            fill(-3,71,-8,-3,71,-4,'spruce_slab')
            fill(-3,70,4,-2,70,8,WOOD)
            fill(-3,71,4,-2,71,5,'spruce_slab')
            # 南梢西边的短线转到南山。折头跨到前柱边。
            fill(-3,70,10,-2,70,14,WOOD)
            fill(-2,70,10,-2,70,12,'spruce_log[axis=z]')
            fill(-2,70,13,3,70,14,WOOD)
            fill(-2,70,13,2,70,13,'spruce_log[axis=x]')
            put(3,70,13,'spruce_stairs[facing=south]')
        else:
            # 东排从北往南。北山前横分半间，到门边收一级。北次间才沿东墙纵分。
            fill(-3,70,-14,3,70,-13,WOOD)
            fill(-3,70,-13,2,70,-13,'spruce_log[axis=x]')
            put(3,70,-13,'spruce_stairs[facing=north]')
            fill(-3,70,-8,-1,70,-4,WOOD)
            fill(-1,70,-8,-1,70,-4,'spruce_log[axis=z]')
            # 明间与南梢的框均贴后墙，长边约半开间，短边约进深三分之一。
            for v in (0,12):
                fill(-3,70,v-1,-2,70,v+1,WOOD)
                fill(-2,70,v-1,-2,70,v+1,'spruce_log[axis=z]')
                for j in (v-1,v+1):
                    put(-3,71,j,'spruce_slab')
            # 南次横线中有缺口。门正对处留空，左右各作一段，不截断串行。
            fill(-3,70,6,-2,70,8,WOOD)
            fill(-3,70,6,-2,70,6,'spruce_log[axis=x]')
            fill(2,70,8,3,70,8,WOOD)
            fill(2,70,7,3,70,7,'spruce_stairs[facing=south]')
        for v in (-7,7):
            fill(2,74,v,3,74,v,joist)
            put(2,73,v,'chain')
            put(2,72,v,'lantern[hanging=true]')
        # 山墙砌至排山下，灰瓦硬山。低矮直脊，无角兽或大式彩画。
        for i in range(-5,6):
            a=abs(i)
            top=78-(a+1)//2
            fill(i,top,-16,i,top,16,SLAB if a%2 else SLATE)
            fill(i,top-1,-16,i,top-1,16,SLATE)
            if a<=4:
                for v in (-15,15):
                    fill(i,70,v,i,top-1,v,PLASTER)
                    put(i,70,v,BRICK)
                    put(i,top-1,v,joist)
                fill(i,75,-14,i,75,14,plate if a%2==0 else plank)
        fill(0,79,-16,0,79,16,'polished_deepslate_slab')

    # 院南北向一排。中三间前廊突出，两端各两间不带廊，背墙同线。
    s.flat(-21,29,21,35,BRICK,69)
    s.flat(-9,27,9,29,STONE,69)
    s.flat(-20,30,20,34,'polished_andesite',69)
    for a in range(-21,22,6):
        for v in (29,35):
            s.put(a,70,v,STONE)
            s.f(a,71,v,a,74,v,FRAME)
        s.flat(a,28,a,36,plate,75)
        if abs(a)<=9:
            s.put(a,70,27,STONE)
            s.f(a,71,27,a,74,27,FRAME)
            s.flat(a,26,a,29,plate,75)
        if abs(a)==21:
            s.f(a,70,29,a,74,35,BRICK)
        elif abs(a)==9:
            s.f(a,70,30,a,74,34,PLASTER)
        else:
            for v in (30,34):
                s.f(a,70,v,a,73,v,plank)
            s.flat(a,30,a,34,plate,74)
    for a in range(-18,19,6):
        s.f(a-2,70,35,a+2,74,35,PLASTER)
        s.flat(a-2,35,a+2,35,BRICK,70)
        s.flat(a-2,29,a+2,29,BRICK,70)
        s.f(a-2,71,29,a+2,73,29,plank)
        for i in (-2,-1,1,2):
            s.f(a+i,72,29,a+i,73,29,GLASS)
        if a in (-12,0,18):
            s.f(a-1,70,29,a+1,73,29,'air')
            s.flat(a-1,29,a+1,29,joist,69)
            stair(s,a,26 if a==0 else 28,1,-1,1)
        if a in (-18,-6,6,12):
            s.flat(a-2,33,a+2,34,WOOD,70)
            s.flat(a-2,34,a+2,34,'spruce_slab',71)
            if a==-18:
                for x in (a-1,a+1):
                    s.put(x,71,33,'barrel[facing=up]')
    s.flat(-21,29,21,29,joist,74)
    s.flat(-9,27,9,27,joist,74)
    s.flat(-21,35,21,35,joist,74)
    for a in (-6,6):
        s.put(a,73,27,'lantern[hanging=true]')
    # 三段同后檐，各自收山。中卷多出前廊一进，檐下不穿墙。
    for a,c,r,span in ((-21,-9,32,3),(9,21,32,3),(-9,9,31,4)):
        for v in range(r-span-1,r+span+2):
            d=span+1-abs(v-r)
            y=75+(d+1)//2
            s.flat(a,v,c,v,SLATE if not d%2 else SLAB,y)
            if y>75:
                s.flat(a,v,c,v,SLATE,y-1)
            if abs(v-r)<=span:
                for i in (a,c):
                    if y>76:
                        s.f(i,75,v,i,y-2,v,BRICK)
                    s.put(i,y-1,v,plate)
        if span==4:
            s.flat(a,r,c,r,SLATE,78)
        s.flat(a,r,c,r,'polished_deepslate_slab',78 if span==3 else 79)
    # 样016-1，门心与沿河三间的北山对齐。横房背壁比这条横缝再向南四格。
    for i in (21,25):
        end=31 if i==25 else 32
        s.f(i,69,30,i,73,end,BRICK)
        s.flat(i,30,i,end,STONE,69)
    s.flat(21,31,25,31,joist,74)
    s.flat(21,30,25,32,SLATE,75)
    s.flat(21,31,25,31,SLAB,76)
    service_south_details(s)
    service_northern_houses(s)
    service_river_line(s)
    service_southeast_return(s)
    service_short_gate_eaves(s)


def service_short_gate_eaves(s):
    """样016-1西岸东南门。北接南排，东跨到河房山面。檐下两道横木为构造推拟。"""
    # 北扇上端与东山之间不留亮缝。南檐只搭上枋，门外东侧退进处不落柱。
    for v in (30,32):
        s.flat(22,v,24,v,'dark_oak_slab[type=top]',74)
        s.put(25,74,v,'dark_oak_log[axis=x]')


def service_southeast_return(s):
    """样016-1南门以东。三间东西向短身，中间折东，西南贴两格。墨书未用作题名。"""
    ax='dark_oak_log[axis=x]'
    az='dark_oak_log[axis=z]'
    sill='stripped_spruce_log'
    # 南行出门，越南横屋背墙尚有一段空地，才到贴屋北山。门外可西折，亦可绕南山到河边。
    s.flat(22,33,24,38,BRICK)
    s.flat(21,36,24,37,STONE)
    s.flat(21,38,22,47,'gravel')
    s.flat(21,47,39,48,'gravel')
    s.f(21,69,47,39,70,48,'air')
    s.flat(38,38,39,48,'gravel')
    s.flat(36,42,39,43,BRICK)
    s.flat(33,29,35,34,'gravel')
    s.flat(35,33,39,34,BRICK)
    s.flat(25,32,25,38,'andesite')
    s.flat(23,46,33,46,'andesite')
    # 以两间贴屋和后出小间分别向主屋收顶，北山按两屋共墙，不打通到北侧小格。
    s.flat(26,31,32,46,BRICK,69)
    s.flat(27,32,31,45,'polished_andesite',69)
    for i in (26,32):
        s.f(i,70,31,i,74,46,PLASTER)
        s.flat(i,31,i,46,BRICK,70)
        s.flat(i,31,i,46,az,74)
    for v in (31,46):
        s.f(26,70,v,32,74,v,BRICK)
    for v in (31,36,41,46):
        for i in (26,32):
            s.put(i,70,v,STONE)
            s.f(i,71,v,i,74,v,FRAME)
        s.flat(25,v,33,v,ax,75)
    for v in (36,41):
        s.f(27,70,v,31,74,v,'spruce_planks')
        s.f(28,70,v,30,73,v,'air')
        for i in (27,31):
            s.f(i,70,v,i,73,v,sill)
        s.flat(27,v,31,v,ax,74)
    # 东檐断续细格取槛窗。西门仍从短墙门外南行入，不在院里添一处穿门。
    for v in (32,42):
        s.flat(32,v,32,v+3,WOOD,71)
        s.f(32,72,v,32,73,v+3,GLASS)
        s.flat(32,v,32,v+3,az,73)
        for z in (v,v+3):s.put(32,72,z,sill)
    s.f(26,70,37,26,72,38,'air')
    s.flat(26,37,26,38,GLASS,73)
    s.flat(26,37,26,38,az,69)
    s.flat(25,37,25,38,'stone_brick_stairs[facing=east]',69)
    s.f(26,72,33,26,73,34,GLASS)
    s.flat(30,32,31,33,WOOD,70)
    s.flat(31,32,31,33,'spruce_slab',71)
    s.flat(30,44,31,45,WOOD,70)
    s.flat(31,44,31,45,'spruce_slab',71)
    for i in range(25,34):
        d=4-abs(i-29)
        y=75+(d+1)//2
        s.flat(i,31,i,47,SLATE if not d%2 else SLAB,y)
        if d>0:
            s.flat(i,31,i,46,SLATE,y-1)
            for v in (31,46):
                if y>76:s.f(i,75,v,i,y-2,v,PLASTER)
                s.put(i,y-1,v,ax)
    s.flat(29,31,29,46,'polished_deepslate_slab',78)
    # 一东两西三个小格。短隔和通口依照可活动的净宽推定，围墙、后出和贴屋不并成通廊。
    for a,b,w,v,V in ((32,37,37,36,41),(23,26,23,39,45)):
        s.flat(a,v,b,V,BRICK,69)
        s.flat(a+1,v+1,b-1,V-1,'polished_andesite',69)
        s.f(w,70,v,w,73,V,PLASTER)
        s.flat(w,v,w,V,BRICK,70)
        for z in ([v,V] if w>32 else [v,42,V]):
            s.f(a,70,z,b,73,z,BRICK)
            s.f(w,71,z,w,73,z,FRAME)
            s.flat(a,z,b,z,ax,74)
        s.flat(a,v,b,V,'spruce_planks',74)
        s.flat(a,v,b,V,SLATE,75)
        for i in range(a,b+1):
            d=abs(i-w)
            if d:s.flat(i,v,i,V,SLAB if d==1 else SLATE,76)
            if d>=4:s.flat(i,v,i,V,SLAB,77)
        s.flat(w,v,w,V,az,74)
    s.f(32,70,37,32,73,40,'air')
    s.flat(32,37,32,40,az,74)
    s.flat(36,37,36,40,WOOD,70)
    for z in (37,40):s.f(36,71,z,36,73,z,FRAME)
    s.flat(36,38,36,39,'spruce_slab[type=top]',73)
    for z in (40,43):
        s.f(26,70,z,26,72,z+1,'air')
        s.flat(26,z,26,z+1,az,73)
        s.flat(26,z,26,z+1,'polished_andesite',69)
        s.put(23,72,z,GLASS)
        s.flat(24,z,24,z+1,'spruce_slab[type=top]',71)
        s.put(24,70,z+1,WOOD)


def service_outer_range(s,axes,back,depth,entry,*,east=False,rear=False,porch=True):
    """样016-1西岸原墨线房。长向按图分间，北排朝南，河房朝东，过道与窗扇推定。"""
    a,b=axes[0],axes[-1]
    lo=-2 if rear else 0
    hi=depth+2 if porch else depth
    beam='dark_oak_log[axis='+('z' if east else 'x')+']'
    tie='spruce_log[axis='+('x' if east else 'z')+']'
    post='stripped_spruce_log'
    face='west' if east else 'north'
    def f(u,y,v,U,Y,V,m):
        if east:s.f(back+v,y,u,back+V,Y,U,m)
        else:s.f(u,y,back+v,U,Y,back+V,m)
    def bit(u,y,v,m):
        f(u,y,v,u,y,v,m)
    f(a,68,lo,b,69,hi,BRICK)
    f(a+1,69,lo,b-1,69,hi,'polished_andesite')
    f(a,70,0,b,74,depth,PLASTER)
    f(a+1,70,1,b-1,74,depth-1,'air')
    for z in (0,depth):
        f(a,70,z,b,70,z,BRICK)
        f(a,74,z,b,74,z,beam)
    for z in (lo,hi):
        f(a,74,z,b,74,z,beam)
    for u in axes:
        f(u,75,lo,u,75,hi,tie)
        if a<u<b:
            # 分缝处留内过口。沿河的各段之间用实山墙相分。
            f(u,70,1,u,74,depth-1,'spruce_planks')
            k=depth//2
            f(u,70,k-1,u,73,k+1,'air')
            f(u,74,1,u,74,depth-1,tie)
            for z in (k-2,k+2):f(u,70,z,u,73,z,post)
        for z in sorted({lo,0,depth,hi}):
            bit(u,70,z,STONE)
            f(u,71,z,u,74,z,FRAME)
    # 小式灰瓦，随进深排椽。廊檐以下无斜柱或悬空砖檐。
    for v in range(lo-1,hi+2):
        d=min(v-lo+1,hi+1-v)
        y=75+(d+1)//2
        if d>0:
            f(a,75,v,b,75,v,beam if d%2 else 'spruce_planks')
            if y>76:f(a,y-1,v,b,y-1,v,SLATE)
            for u in (a,b):
                if y>76:f(u,75,v,u,y-2,v,BRICK)
        f(a,y,v,b,y,v,SLAB if d%2 else SLATE)
        if d==((hi-lo)//2+1):
            f(a,y,v,b,y,v,SLATE)
            f(a,y+1,v,b,y+1,v,'polished_deepslate_slab')
    for k,(i,j) in enumerate(zip(axes,axes[1:])):
        m=(i+j)//2
        if k==entry:
            p,r=(m-1,m+1) if j-i>=5 else (i+1,j-1)
            f(p,70,depth,r,73,depth,'air')
            f(p,69,depth,r,69,depth,beam)
            f(p,73,depth,r,73,depth,'brown_stained_glass_pane')
            for u in (p-1,r+1):
                if i<u<j:
                    f(u,70,depth,u,72,depth,post)
                    bit(u,73,depth,GLASS)
                    f(u,70,depth-1,u,72,depth-1,'spruce_planks')
            f(p,69,hi+1,r,69,hi+1,'stone_brick_stairs[facing='+face+']')
            if j-i>=5:
                for u in (i,j):
                    bit(u,73,hi+1,'spruce_stairs[half=top,facing='+face+']')
        else:
            f(i+1,71,depth,j-1,71,depth,'spruce_planks')
            f(i+1,72,depth,j-1,73,depth,GLASS)
            f(m,72,depth,m,73,depth,'spruce_fence')
            if j-i>=5:
                for u in (i+1,j-1):f(u,72,depth,u,73,depth,post)
        # 旧图西后壁多实线，沿河不凿背门。翼屋北向只在廊下留高窗。
        if rear:
            f(i+1,73,0,j-1,73,0,GLASS)
            bit(m,73,0,post)


def service_upper_bend(s):
    """夹河西岸。样016-1北横屋以东北的错头二、三间，对照书00005462与样1203。"""
    # 西翼外沿已有横列，东边是水。保持小巷 X833..835、南山外 Z2343 及桥头高程。
    # 小纵屋较图缩进一进，北端接旧院折墙，不穿上院。沿河三间只在干坡落脚。
    timber='stripped_spruce_log'
    lintel=FRAME+'[axis=z]'
    bind='spruce_log[axis=x]'
    def row(a,b,axes,front):
        lo,hi=axes[0],axes[-1]
        s.flat(a,lo,b,hi,BRICK,68)
        s.flat(a+1,lo+1,front-1,hi-1,'polished_andesite',68)
        for x in (a,front):
            s.f(x,69,lo,x,72,hi,PLASTER)
        for v in (lo,hi):
            s.f(a+1,69,v,front-1,69,v,BRICK)
            s.f(a+1,70,v,front-1,72,v,PLASTER)
        for v in axes:
            s.flat(a,v,b,v,bind,73)
            for x in sorted({a,front,b}):
                s.put(x,69,v,STONE)
                s.f(x,70,v,x,73,v,FRAME)
        for x in sorted({a,front,b}):
            s.flat(x,lo,x,hi,lintel,73)
        # 两山封砖，压低小式灰瓦顶。出檐不跨入沿河旧径，东沿不向水中取地。
        for x in range(a,b+1):
            d=min(x-a,b-x)
            h=74+(d+1)//2
            if d:
                s.flat(x,lo,x,hi,'spruce_planks',74)
                if h>75:s.flat(x,lo,x,hi,SLATE,75)
                for v in (lo,hi):s.f(x,74,v,x,h-1,v,BRICK)
            s.flat(x,lo,x,hi,SLAB if d==1 and b-a>3 else SLATE,h)
            if 2*d>=b-a-1:
                s.flat(x,lo,x,hi,'polished_deepslate_slab',h+1)
    def light(x,v,V):
        s.flat(x,v,x,V,BRICK,69)
        s.flat(x,v,x,V,'spruce_planks',70)
        s.f(x,71,v,x,72,V,GLASS)
        if V-v>=2:s.f(x,71,(v+V)//2,x,72,(v+V)//2,'spruce_fence')
    def throat(x,v,V):
        s.flat(x,v,x,V,lintel,68)
        s.f(x,69,v,x,71,V,'air')
        s.flat(x,v,x,V,'brown_stained_glass_pane',72)
        for k in (v,V):
            s.f(x,69,k,x,71,k,'spruce_trapdoor[open=true,facing='+('south' if k==v else 'north')+']')
            s.put(x,73,k,bind)
    # 图中上方两间短纵，南间靠西另有纵分。窄案、格扇开法推拟。
    row(20,23,(-60,-57,-54),23)
    light(23,-59,-58)
    throat(23,-56,-55)
    s.f(21,69,-57,21,72,-57,timber)
    s.put(22,72,-57,bind)
    s.flat(21,-56,21,-55,'spruce_slab[type=top]',69)
    s.flat(20,-56,20,-55,WOOD,70)
    # 两间南山退一步，以一级收邻屋背后两格旧高地。只落在南檐脚，不凿隔墙。
    s.flat(20,-53,23,-53,STONE,68)
    s.put(20,69,-53,'stone_brick_stairs[facing=west]')
    # 折东的三间。北南间后分小格，西壁正中见短框，东侧画窄带。
    # 格内圈未定物名，木台贴西墙止于隔边。中间两侧短框按内过口。
    s.flat(29,-54,33,-42,BRICK,67)
    row(27,33,(-54,-50,-46,-42),32)
    throat(27,-49,-47)
    throat(32,-49,-47)
    for v in (-50,-46):
        s.f(28,69,v,29,72,v,'spruce_planks')
        s.f(29,69,v,29,72,v,timber)
        s.flat(30,v,31,v,bind,72)
    for v in (-53,-45):
        light(32,v,v+2)
        s.flat(28,v,28,v+2,WOOD,69)
        s.flat(28,v,28,v+2,'spruce_slab',70)
        s.flat(29,v,29,v+2,lintel,73)
        side=v if v==-53 else v+2
        s.f(29,69,side,29,72,side,timber)
        s.put(29,69,v+1,'spruce_planks')
        s.f(29,70,v+1,29,72,v+1,'spruce_fence')
        s.put(29,72,2*v+2-side,lintel)
        s.flat(33,v,33,v+2,STONE,68)
    # 临水一侧以薄板示低槛，保留完整窄廊。中间两处仅外挑托头，窄廊让行。
    for v in (-50,-46):
        s.f(33,69,v,33,71,v,'air')
        s.put(33,72,v,'spruce_stairs[half=top,facing=west]')
    s.flat(33,-53,33,-43,'spruce_trapdoor[open=true,facing=west]',69)

    # 样016-1北横房背面。明间长框与东梢短框有别，西间朱隔入前廊，用上枋示意。
    # 保留既有院门与木台，中缝收窄；高窗下槛和棂数非图载原样。
    s.flat(-2,-35,2,-35,lintel,71)
    s.flat(-2,-35,2,-35,GLASS,72)
    s.put(0,72,-35,timber)
    for x in (4,8):
        s.put(x,73,-35,PLASTER)
    s.flat(5,-35,7,-35,lintel,72)
    s.flat(-6,-34,-6,-27,'spruce_log[axis=z]',74)
    s.put(-6,73,-28,'spruce_stairs[facing=north,half=top]')


def service_northern_houses(s):
    """两列朱线五间以北，原有南向三间和退后两翼各两间。"""
    s.land(-23,-47,21,-20)
    s.flat(-22,-46,21,-21,'coarse_dirt')
    s.flat(-21,-35,21,-34,BRICK)
    s.flat(-20,-26,21,-25,BRICK)
    s.flat(-1,-26,1,-19,'gravel')
    for q in (-1,1):
        s.flat(q*11,-33,q*13,-20,'gravel')
        s.flat(q*10,-21,q*14,-20,BRICK)
    s.wall(-23,-46,-23,-24,h=4)
    s.wall(-23,-46,-21,-46,h=4)
    s.wall(-9,-46,9,-46,h=4)
    for a in (-21,9):
        service_outer_range(s,(a,a+6,a+12),-44,6,1 if a<0 else 0,rear=True)
    service_outer_range(s,(-9,-3,3,9),-35,6,1,rear=True)
    # 中间退院与两端小后廊相连。留一口通后部，门位和格心不定式。
    s.flat(-8,-45,8,-38,'gravel')
    s.flat(-20,-46,20,-45,'polished_andesite',69)
    s.flat(-9,-44,9,-44,'stone_brick_stairs[facing=north]',69)
    for u in (-9,9):
        s.f(u,69,-44,u,73,-44,FRAME)
    s.flat(-8,-38,8,-38,'stone_brick_stairs[facing=south]',69)
    s.f(-7,70,-35,-5,73,-35,'air')
    s.flat(-7,-35,-5,-35,'spruce_log[axis=x]',69)
    s.flat(-7,-35,-5,-35,GLASS,73)
    for x in (-8,-4):s.f(x,70,-35,x,73,-35,FRAME)
    # 朱线西梢一纵隔，中东两间靠后一道横折，取木隔和浅木台。
    s.f(-6,70,-34,-6,72,-33,'spruce_planks')
    s.flat(-6,-34,-6,-30,'dark_oak_log[axis=z]',73)
    s.f(-6,70,-30,-6,72,-30,'stripped_spruce_log')
    for a in (-2,4):
        s.flat(a,-34,a+4,-33,WOOD,70)
        s.flat(a,-34,a+4,-34,'spruce_slab',71)
        s.flat(a,-33,a+4,-33,'spruce_log[axis=x]',74)
    for u in (-18,18):
        s.flat(u-2,-43,u+2,-42,WOOD,70)
        s.flat(u-2,-43,u+2,-43,'spruce_slab[type=top]',71)
        for x in (u-2,u+2):
            s.f(x,71,-43,x,73,-43,FRAME)
        s.flat(u-2,-43,u+2,-43,'spruce_slab[type=top]',73)
    # 东翼南侧图上曲尺，缩作归墙小隔。两翼不指派衙署。
    s.f(16,70,-40,16,72,-39,'spruce_planks')
    s.flat(16,-40,18,-40,WOOD,70)
    for x in (-12,0,12):
        z=-37 if x else -28
        s.put(x,74,z,'spruce_planks')
        s.put(x,73,z,'lantern[hanging=true]')


def service_river_line(s):
    """样016-1，沿河一线随岸转折。东侧窄条与画有格线的一面连廊，背西。"""
    # 内侧仍可沿四执事东排的背墙过人。岸线较总图局促，东檐下踏步分段收进。
    for u,v,U,V in ((21,-38,30,-27),(22,-26,32,-10),(22,-9,34,4),
                    (22,5,40,18),(22,19,39,25)):
        s.land(u,v,U,V)
        s.flat(u,v,U,V,'coarse_dirt')
    s.flat(21,-25,22,22,'gravel')
    s.flat(21,-35,23,-25,'gravel')
    s.flat(23,-16,23,24,BRICK)
    s.flat(30,-37,30,-26,BRICK)
    s.flat(34,-14,34,0,'andesite')
    s.flat(32,1,38,3,BRICK)
    s.flat(36,38,37,39,'gravel')
    s.flat(38,26,38,29,'gravel')
    s.flat(39,28,39,29,'gravel')
    s.flat(39,4,39,7,'andesite')
    s.flat(41,7,41,19,BRICK)
    # 样016-1。沿河首排与横房东山交搭四格，首排南山同中三间南口近齐。
    # 后几段随河依次错出。末两小格的南山一直收到东南墙门，不提前六格断开。
    service_outer_range(s,(-40,-36,-31,-26),21,6,1,east=True)
    service_outer_range(s,(-26,-22,-16,-10),24,6,1,east=True)
    service_outer_range(s,(-10,-5,0,5),24,6,1,east=True)
    service_outer_range(s,(5,10,16,21),28,8,1,east=True)
    service_outer_range(s,(21,26,31),26,6,0,east=True,porch=False)
    # 东翼内折处只接同一山面。贴墙的纵隔、横档及南小格的短隔依图转译。
    s.flat(21,-40,21,-36,'dark_oak_log[axis=z]',74)
    s.flat(22,-40,29,-40,'andesite',68)
    for u in (23,27):s.flat(u,-40,u,-36,'spruce_log[axis=z]',74)
    s.f(23,70,-39,23,72,-38,'spruce_planks')
    s.flat(23,-39,23,-37,'spruce_log[axis=z]',73)
    s.flat(22,-34,26,-34,'dark_oak_log[axis=x]',74)
    s.put(22,70,-34,WOOD)
    s.flat(22,-30,23,-27,WOOD,70)
    s.flat(22,-29,22,-27,'spruce_slab',71)
    s.f(24,70,-28,24,72,-27,'spruce_planks')
    s.flat(24,-30,24,-27,'spruce_log[axis=z]',73)
    # 岸侧保留一条低地到檐下，不向水上挑台。第二段石级向南错开，避开狭处。
    s.flat(30,-40,30,-26,BRICK)
    s.flat(30,-35,30,-33,'stone_brick_stairs[facing=west]',69)
    s.flat(31,-35,31,-34,'andesite')
    s.flat(31,-32,31,-28,'andesite')
    s.flat(30,-28,32,-27,'andesite')
    s.put(31,69,-27,'stone_brick_stairs[facing=south]')
    s.flat(33,-20,33,-18,'air',69)
    s.flat(33,-17,33,-15,'stone_brick_stairs[facing=west]',69)
    s.flat(33,-17,33,-15,'andesite')
    s.flat(33,-14,33,5,BRICK)
    s.flat(34,3,39,4,'andesite')
    s.flat(39,7,40,23,BRICK)
    s.flat(34,23,40,24,'andesite')
    s.flat(33,24,34,30,BRICK)
    s.flat(36,23,37,32,'gravel')
    s.flat(40,21,41,39,'gravel')
    # 丁字后出跨中间，宽约五格。北南西窗之间保留薄窗台，后壁不另凿穿门。
    s.flat(19,-22,24,-17,BRICK,69)
    s.flat(20,-21,23,-18,'polished_andesite',69)
    s.f(19,70,-22,19,74,-17,PLASTER)
    s.f(19,72,-21,19,73,-18,GLASS)
    for z in (-22,-17):
        s.f(19,70,z,24,74,z,BRICK)
        s.f(20,72,z,23,73,z,GLASS)
        s.f(19,70,z,19,73,z,FRAME)
        s.flat(19,z,24,z,'spruce_log[axis=x]',74)
    s.f(24,70,-21,24,73,-18,'air')
    s.flat(24,-21,24,-18,'dark_oak_log[axis=z]',74)
    s.flat(20,-21,20,-18,WOOD,70)
    s.flat(20,-21,20,-18,'spruce_slab',71)
    s.flat(19,-22,24,-17,'spruce_planks',75)
    s.flat(19,-22,24,-17,SLAB,76)
    s.flat(19,-21,24,-18,SLATE,76)
    s.flat(19,-20,25,-18,SLAB,77)
    s.flat(19,-19,25,-19,SLATE,77)
    # 仅照短线分隔窄带，不据难辨墨书、朱注指定房名。
    s.flat(25,-15,26,-11,WOOD,70)
    s.flat(25,-15,25,-11,'spruce_slab',71)
    s.flat(30,7,31,9,WOOD,70)
    for u,v,V in ((25,-8,-5),(30,17,20),(27,28,30)):
        for z in (v,V):s.f(u,70,z,u,72,z,FRAME)
        s.flat(u,v,u,V,'spruce_slab[type=top]',73)
        if V-v>1:s.flat(u,v+1,u,V-1,'spruce_slab[type=top]',71)
    for u,v in ((28,-34),(31,-12),(31,2),(37,9)):
        s.put(u,74,v,'spruce_planks')
        s.put(u,73,v,'lantern[hanging=true]')


def xianguan_north_pair(s):
    """样016-3、016-1。方亭内外两道檐，凭流在西北，点线为折径。"""
    # 图上外台、檐线及方心三重套合。按单层四内柱承上檐，檐间没有楼板。
    X,Z=FRAME+'[axis=x]',FRAME+'[axis=z]'
    def put(i,y,j,v):
        s.put(i-66,y,j-50,v)
    def post(i,j,high):
        put(i,70,j,STONE)
        for y in range(71,high):
            put(i,y,j,GREEN if y==high-1 else RED)

    s.flat(-72,-56,-60,-44,STONE,69)
    s.flat(-71,-55,-61,-45,BRICK,69)
    # 图117方台东西两侧各有一小团石线。图118从简，取低矮错缝轮廓，
    # 西面只出两格，留北折小路和旧岸，石色、高低及分块推拟。
    for q in (-1,1):
        put(7*q,69,-2,'andesite_slab')
        put(7*q,69,-1,'andesite')
        put(7*q,69,0,'tuff')
        put(7*q,69,1,'cobblestone')
        put(7*q,69,2,'cobblestone_slab')
        put(8*q,69,q,'cobblestone_slab')
        put(8*q,69,0,'andesite_stairs[facing='+('west' if q>0 else 'east')+']')
        put(7*q,70,-q,'andesite_slab')
    # 亭西图117、118都见石岸。就既有两级岸坡各置一组低石作落脚处。
    # 水线依地形，落脚点为通行拟置，不认作档载的码头或石阶。
    # 新石会触发地形自动筑台。限定四格宽的干岸，中央留原低滩，
    # 两肩只收至中层，避免岸土上升埋住下一级。水侧第一列为 x=870。
    for u,a,v,b,h in ((-109,-52,-103,-49,67),(-109,-51,-106,-50,66),
                      (-109,-52,-108,-49,66)):
        s.b.land(s.x+u,s.z+a,s.x+v,s.z+b,h)
    for i,y,j in ((-36,68,0),(-40,67,-1)):
        put(i,y,j,'andesite_slab')
        put(i,y,j+1,'cobblestone_slab')
        put(i,y,j-1,'tuff')
    # 低滩临水处稍宽，岸肩取图中断续石脚，避开最低的通路。
    for i,j,m in ((-43,-2,'cobblestone_slab'),(-42,-2,'andesite'),
                  (-41,-2,'mossy_cobblestone'),(-42,1,'andesite_slab'),
                  (-41,1,'tuff'),(-40,1,'mossy_cobblestone')):
        put(i,67,j,m)
    for i,j,m in ((-40,-3,'andesite'),(-39,-3,'tuff'),(-38,-3,'mossy_cobblestone'),
                  (-40,2,'tuff'),(-39,2,'cobblestone'),(-38,2,'andesite'),(-37,2,'tuff')):
        put(i,68,j,m)
    put(-39,69,-3,'cobblestone_slab')
    put(-40,69,2,'andesite_slab')
    # 图117和118的内方分别约占外方0.51和0.57。固定外柱十格，中跨留六，边跨各二。
    # 内外柱上枋通长。下槛取短坐凳样，横楣与双檐间作窄透空，参早期复原图116。
    for q in (-1,1):
        stair='stone_brick_stairs[facing='+('north' if q==1 else 'south')+']'
        for i in range(-1,2):
            put(i,69,q*7,stair)
        def rail(i,j,face):
            put(i,70,j,'mangrove_stairs[half=top,facing='+face+']')
        for i in range(-5,6):
            if abs(i) in (3,5):
                post(i,5*q,74)
                if abs(i)==3:
                    post(5*q,i,74)
            else:
                rail(5*q,i,'east' if q>0 else 'west')
                if abs(i)>1:
                    rail(i,5*q,'south' if q>0 else 'north')
                # 枋下收边，转角与内柱头不再重复一层。
                edge='dark_oak_trapdoor[half=top]'
                put(q*5,73,i,edge)
                put(i,73,q*5,edge)
            put(i,74,q*5,X)
            put(q*5,74,i,Z)
            put(i,74,q*3,X)
            put(q*3,74,i,Z)
        for i in (-5,-3,3,5):
            put(i,74,q*6,'dark_oak_stairs[half=top,facing='+('north' if q==1 else 'south')+']')
            put(q*6,74,i,'dark_oak_stairs[half=top,facing='+('west' if q==1 else 'east')+']')
        for i in range(-3,4):
            put(i,78,q*3,X)
            put(q*3,78,i,Z)
            if abs(i)<3:
                put(i,75,q*3,WOOD)
                put(q*3,75,i,WOOD)
                put(i,76,q*3,X)
                put(q*3,76,i,Z)
                neck=GREEN if abs(i)==2 else 'dark_oak_slab[type=top]'
                put(i,77,q*3,neck)
                put(q*3,77,i,neck)
        for i in (-3,3):
            post(i,q*3,78)
            put(i,74,q*3,X)
            put(i,78,q*4,Z)
            put(q*4,78,i,X)

    def cap(radius,y,rise):
        # 用半格举折。脊下实铺，翼角仅在外段抬升，瓦带转角不断。
        for i in range(-radius,radius+1):
            for j in range(-radius,radius+1):
                r=max(abs(i),abs(j))
                t=radius-r
                if t>=len(rise):continue
                side=abs(abs(i)-abs(j))
                k=rise[t]+max(0,3-side-t)
                if side==0:k+=1
                level=y+k//2
                if level>y:
                    put(i,level-1,j,SLATE)
                if level>y+1 and (r>=radius-1 or side==0):
                    put(i,level-2,j,WOOD)
                put(i,level,j,'polished_deepslate' if not side else SLATE if k%2 else SLAB)
    cap(7,75,(0,0,1,2))
    cap(5,79,(0,0,1,2,4,6))
    put(0,83,0,'polished_deepslate')
    put(0,84,0,'dark_oak_fence')
    s.flat(-68,-52,-64,-48,WOOD,78)
    put(0,77,0,'lantern[hanging=true]')

    # 北行折西至凭流南阶，水边仍走干地。该段地盘样没有带柱的廊屋。
    pavilion(s.b,s.x-76,69,s.z-71,9,sides=6,base=1,h=6)
    for i in range(-76,-65):
        s.put(i,68,-64,'gravel' if i%3 else 'andesite')
    for v in range(-63,-57):
        s.put(-66,68,v,'gravel' if v%3 else 'andesite')


def xiguan_behind_hall(s):
    """样016-3、016-1。林虚桂静后殿背后横院及两面隔扇。"""
    # 南、北明间各四段。梢端齐柱，向内折，保留三格走道。次间不套同扇。
    for q in (-1,1):
        z=-52+4*q
        for side in (-1,1):
            x=-28+2*side
            # 近柱一格作边梃。两薄扇交在隔扇原位，顶接过梁。
            s.f(x+side,70,z,x+side,73,z,FRAME)
            for j,face in ((z,'north' if q<0 else 'south'),
                           (z-q,'east' if side<0 else 'west')):
                turn='[facing='+face+',open=true]'
                s.f(x,70,j,x,71,j,'dark_oak_trapdoor'+turn)
                s.f(x,72,j,x,73,j,'oak_trapdoor'+turn)
            s.put(x,74,z-q,'dark_oak_log[axis=z]')
    # 两图中当心门、四处石记与北界同时出现。两端收至原山墙，不把东头横院扩成附屋。
    for a,z,b,v in ((-45,-64,-7,-64),(-45,-63,-45,-56),
                    (-7,-63,-7,-56),(-11,-56,-8,-56)):
        s.flat(a,z,b,v,BRICK,69)
        s.f(a,70,z,b,72,v,PLASTER)
        s.flat(a,z,b,v,SLATE,73)
        s.flat(a,z,b,v,SLAB,74)
    # 图上从西至东分四处，落脚靠北。只取石线范围，石孔及高低为缩写。
    rock={'a':'andesite','t':'tuff','c':'cobblestone','b':'cobblestone_slab',
          's':'stone','h':'andesite_slab','m':'mossy_cobblestone'}
    clusters=(
        (-42,-62,((' atc','csmb',' h'),(' ba',' t'),('  h',))),
        (-35,-63,(('  tc','baasc',' ctsh'),('   h',' cst',' ah'),('','  b'))),
        (-27,-62,((' ct','astc','  h'),(' h',' bs'),('','  h'))),
        (-17,-63,(('   ac','  sat','ctcsb',' ah'),('   s','  cth','hsa'),('','  bh'))))
    for a,z,planes in clusters:
        for h,rows in enumerate(planes):
            for j,row in enumerate(rows):
                for i,r in enumerate(row):
                    if r!=' ':
                        s.put(a+i,69+h,z+j,rock[r])


def xiguan_side_houses(s):
    """林虚桂静后院。样016-3、016-1 均见东、西各三间，前沿接近两山。"""
    Z='spruce_log[axis=z]'
    for mid,sign in ((-45,1),(-11,-1)):
        front,back=mid+2*sign,mid-2*sign
        saved=s.b.get(s.x+mid-4*sign,69,s.z-36) or 'air'
        s.room(mid,-34,19,5,3,'e' if sign>0 else 'w','study','juan',furniture=False,eave=1)
        # 厢后滴水与原廊瓦交叠之处仍保留连瓦。
        s.flat(mid-3*sign,-43,mid-3*sign,-25,SLATE,75)
        # 后檐贴廊，主要门窗向院。两厢沿纵向各六格一间，横梁、柱和挂灯同缝。
        for v in (-40,-34,-28):
            for a in (front,back):
                s.f(a,70,v-2,a,73,v+2,PLASTER)
                s.flat(a,v-2,a,v+2,BRICK,70)
                s.flat(a,v-2,a,v+2,Z,73)
            if v!=-34:
                s.f(front,71,v-1,front,72,v+1,GLASS)
                s.f(front,71,v,front,72,v,FRAME)
        for v in (-37,-31):
            for u in (-1,1):
                s.put(mid+u,73,v,'spruce_slab[type=top]')
            s.put(mid,73,v,'lantern[hanging=true]')
        # 东向或西向中口。图117西厢后墙另有短框，东厢背后没有照抄这个口。
        for a in ((front,back) if sign>0 else (front,)):
            width=1 if a==front else 0
            s.f(a,70,-34-width,a,72,-34+width,'air')
            for j in (-1,1):
                s.f(a,70,-34+j*(width+1),a,72,-34+j*(width+1),FRAME)
            s.flat(a,-36,a,-32,Z,73)
            s.flat(a,-34-width,a,-34+width,'stripped_spruce_log[axis=z]',69)
        # 院面踏步减至三格。背廊原外阶有共用走线，保留原石面和梯向。
        face='west' if sign>0 else 'east'
        s.put(mid-4*sign,69,-36,saved)
        s.flat(mid-4*sign,-35,mid-4*sign,-31,'stone_brick_stairs[facing='+('east' if sign>0 else 'west')+']',69)
        for j in range(-2,3):
            s.put(mid+4*sign,69,-34+j,'stone_brick_stairs[facing='+face+']' if abs(j)<=1 else 'air')


def xiguan_steps_and_bays(s):
    """表十与图117、118。只动西路四座的阶口、南房当心和藤影花丛前卷。"""
    # 台明外团状石线取云步轮廓。保留中线一格总高，直踏两旁转肩，不定原石块数。
    def landing(x,z,sign,r):
        for a in range(-r,r+1):
            face=('south' if sign<0 else 'north') if abs(a)<r else ('east' if a<0 else 'west')
            stone='andesite' if abs(a)==r else 'polished_andesite'
            s.put(x+a,69,z,stone+'_stairs[facing='+face+']')
            if abs(a)==1:
                s.put(x+a,69,z+sign,'andesite_slab')
        if r==2:
            for a in (-3,3):
                if (s.b.get(s.x+x+a,69,s.z+z) or '').startswith('stone_brick_stairs['):
                    s.put(x+a,69,z,'air')
    for site in ((-28,-44,1,3),(-28,-21,-1,2),(-28,-5,1,3),
                 (-68,-8,1,3),(-67,36,-1,2),(-67,50,1,2)):
        landing(*site)

    # 藤影花丛五间 9.5、10、10、10、9.5 尺。两榀各内收一格，后抱厦柱不随迁。
    for q in (-1,1):
        old,u=-68+q*4,-68+q*3
        for v in range(-20,-9):
            for y in (74,75,76):
                a=s.b.get(s.x+old,y,s.z+v) or 'air'
                b=s.b.get(s.x+u,y,s.z+v) or 'air'
                if a!=b:
                    s.put(old,y,v,b)
                    s.put(u,y,v,a)
        for v in (-20,-12,-10):
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,73 if v==-20 else 72,v,RED)
            if v==-12:
                s.put(old,70,v,BRICK)
                s.f(old,71,v,old,72,v,GLASS)
            else:
                s.f(old,70,v,old,73 if v==-20 else 72,v,'air')
        s.put(old,73,-9,'air')
        s.put(u,73,-9,'dark_oak_stairs[half=top,facing=north]')
        s.put(u,74,-9,'cyan_terracotta')
        s.put(old+q,74,-9,'air')
        for a in (-1,1):
            s.put(u+a,74,-9,'dark_oak_stairs[half=top,facing='+('east' if a<0 else 'west')+']')
    # 套殿横向二间。现成窄屋少一榀，北槛中梃接枋，南檐添柱。横过口保留。
    for v in (-29,-23):
        s.put(-83,70,v,STONE)
        s.f(-83,71,v,-83,73,v,FRAME)
    s.flat(-83,-29,-83,-23,FRAME+'[axis=z]',73)
    s.put(-83,74,-26,FRAME)
    # 五间南房当心。南北各一短框，北框长，南口短。北用薄叶，南收至口内。
    for v in (40,48):
        for a in (-69,-65):
            if v==40:
                edge='east' if a==-69 else 'west'
                s.f(a,70,v,a,72,v,'spruce_trapdoor[open=true,facing='+edge+']')
            else:
                s.put(a,70,v,WOOD)
                s.f(a,71,v,a,72,v,'stripped_spruce_log')
        s.flat(-69,v,-65,v,'spruce_log[axis=x]',73)
        s.flat(-68,v,-66,v,'stripped_spruce_log[axis=x]',69)


def west_suite_screens(s):
    """长春仙馆西南。样016-3、016-1 的廊尽小格、角房及西房分隔。"""
    beam=FRAME+'[axis=x]'
    tie=FRAME+'[axis=z]'
    frame='stripped_spruce_log'
    # 南房东山、含碧堂西山之间有一窄格。图117、118均只在北线偏西画短框。
    # 共用廊的末榀止于横廊，不再把露在草地上的半截纵廊当作出院口。
    s.f(-49,70,40,-47,76,44,'air')
    s.flat(-53,40,-45,48,BRICK,69)
    s.flat(-51,41,-46,47,'polished_andesite',69)
    for u in (-53,-52,-45):
        s.flat(u,40,u,48,BRICK,70)
        s.f(u,71,40,u,73,48,PLASTER)
        s.flat(u,40,u,48,tie,74)
    # 两山间压入低脊，外沿贴两山，东侧只在原西山格心处借光。
    for v in (43,45):
        s.f(-45,71,v,-45,72,v,GLASS)
    for v in (40,48):
        s.flat(-51,v,-46,v,BRICK,70)
        s.f(-51,71,v,-46,73,v,PLASTER)
        s.flat(-53,v,-45,v,beam,74)
        for u in (-52,-45):
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,73,v,FRAME)
    s.flat(-51,40,-50,40,'stripped_spruce_log[axis=x]',69)
    for u,side in ((-51,'east'),(-50,'west')):
        s.put(u,70,40,'dark_oak_trapdoor[open=true,facing='+side+']')
        s.f(u,71,40,u,72,40,'spruce_trapdoor[open=true,facing='+side+']')
    s.put(-49,70,40,STONE)
    s.f(-49,71,40,-49,73,40,FRAME)
    s.f(-48,72,40,-46,72,40,'brown_stained_glass_pane')
    s.put(-47,72,40,frame)
    s.flat(-51,40,-46,40,beam,73)
    s.flat(-52,44,-45,44,beam,73)
    s.flat(-51,41,-46,47,'spruce_planks',74)
    # 北侧不占横廊脚面。南侧墙脚与檐下石边封合，南北两面不穿行。
    s.flat(-53,49,-45,49,'andesite',69)
    s.flat(-53,39,-45,39,beam,73)
    for v in range(39,50):
        d=abs(v-44)
        h=75+(5-d)//2
        for u in (-53,-52,-45):
            if h>75:s.f(u,75,v,u,h-1,v,BRICK)
        if 0<d<4:s.flat(-51,v,-46,v,SLAB+'[type=top]',h-1)
        s.flat(-53,v,-45,v,SLAB if d in (5,3,1) else SLATE,h)
    s.flat(-51,44,-46,44,beam,76)
    s.flat(-53,44,-45,44,SLAB,78)
    # 北段第二间内檐短框从窄台入内。第一间前只束门框，不拆套殿的山墙。
    s.flat(-86,-16,-86,-13,tie,73)
    for v in (-16,-13):
        s.f(-86,70,v,-86,72,v,FRAME)
    for v,side in ((-15,'south'),(-14,'north')):
        s.flat(-86,v,-86,v,tie,69)
        s.f(-86,70,v,-86,72,v,'spruce_trapdoor[open=true,facing='+side+']')
    s.flat(-86,-17,-84,-17,beam,73)
    s.flat(-85,-17,-84,-17,beam,74)
    # 保持套殿前外角原过口。图117第三间的竖框仍作槛窗，与图118第二间开口分读。
    s.put(-86,73,-22,tie)
    s.flat(-86,-10,-86,-8,tie,70)
    s.f(-86,71,-10,-86,72,-8,GLASS)
    s.f(-86,71,-9,-86,72,-9,frame)
    # 样016-1朱笔窄格按可拆木隔。横穿的旧线不移，后部依柱间留出三格。
    def screen(u,a,b,west=False):
        # 低台朝屋内的一面留口，格上通棂。圈点不指定器物。
        side=-1 if west else 1
        s.flat(u,a,u,b,tie,73)
        s.flat(u+side,a,u+side,b,WOOD,70)
        s.flat(u+side,a,u+side,b,'light_gray_carpet',71)
        s.put(u+side,71,b if west else a,'spruce_slab')
        s.f(u,70,a,u,72,a,frame)
        s.put(u,70,b,WOOD)
        s.f(u,71,b,u,72,b,'spruce_fence')
        if b-a>2:
            s.put(u,70,b-1,'spruce_slab[type=top]')
            s.f(u,71,b-1,u,72,b-1,'spruce_fence')
        s.put(u,72,a+1,tie)
    for a,b in ((-21,-18),(-11,-7)):
        screen(-88,a,b)
    # 第四、六间东面有旧路穿过，朱线止于两旁虚隔，门路不截。
    for v in (-5,-1,6,12):
        s.f(-88,70,v,-88,72,v,frame)
        s.put(-87,70,v,WOOD)
    s.flat(-88,-5,-88,-1,tie,73)
    s.flat(-88,6,-88,12,tie,73)
    screen(-92,14,17,True)
    # 南段三间与角房西间的纵线共轴。两处既有出廊口仅在上方续枋。
    s.flat(-88,25,-88,47,tie,73)
    for a,b in ((25,29),(36,38),(41,47)):
        screen(-88,a,b)
    # 西南转角处，从旧通用配设还原为墙端。原廊上通路及两间独立门洞均留。
    s.put(-93,70,39,'air')
    s.put(-93,70,40,BRICK)
    s.f(-93,71,40,-93,72,40,PLASTER)
    # 图118西次间北端另有一条朱线。轻隔止于西侧原短框以内。
    s.flat(-74,43,-71,43,beam,73)
    s.f(-71,70,43,-71,72,43,frame)
    s.flat(-72,43,-72,43,WOOD,70)
    s.f(-72,71,43,-72,72,43,'spruce_fence')


def xianguan_west_partitions(s):
    """样016-3、016-1 西十一间、藤影花丛前接平台及后卷北槛。"""
    X,Z=FRAME+'[axis=x]',FRAME+'[axis=z]'
    # 两图所见西面长墙隔间见短框。图117第三间图线漫漶，依图118。
    piers=(-23,-17,-12,-6,0,5,13,18,24,30,35,41)
    s.flat(-96,6,-96,12,'air',69)
    for k,(a,b) in enumerate(zip(piers,piers[1:])):
        s.flat(-94,a+1,-94,b-1,BRICK,70)
        s.f(-94,71,a+1,-94,72,b-1,PLASTER)
        if k%2==0:
            mid=(a+b)//2
            s.f(-94,71,mid-1,-94,72,mid+1,GLASS)
            s.f(-94,71,mid,-94,72,mid,'stripped_spruce_log')
    # 只取两张图相合的十道横分。内槛平地，中部三格不断，原灯下保留净空。
    for v in piers[1:-1]:
        for u in (-93,-87):
            s.put(u,70,v,WOOD)
            s.f(u,71,v,u,72,v,GLASS)
        for u in (-92,-88):
            s.f(u,70,v,u,72,v,FRAME)
        s.flat(-93,v,-91,v,X,73)
        s.flat(-89,v,-87,v,X,73)
        s.flat(-91,v,-89,v,'stripped_spruce_log[axis=x]',69)
    # 藤影花丛西北套殿南端接狭长平台。西房北端迫近，沿缝只余两列可铺。
    s.flat(-85,-22,-84,-13,PALE,69)
    s.flat(-85,-12,-84,-10,STONE,69)
    # 套殿南边西短口与东格各占一段，抱厦西尽间入口贴北。
    s.f(-84,70,-23,-84,73,-23,FRAME)
    s.f(-86,70,-23,-86,72,-23,'spruce_trapdoor[open=true,facing=east]')
    s.flat(-86,-23,-85,-23,X,73)
    s.flat(-83,-23,-80,-23,BRICK,70)
    s.f(-83,71,-23,-80,72,-23,GLASS)
    s.f(-81,71,-23,-81,72,-23,FRAME)
    s.flat(-83,-23,-80,-23,X,73)
    s.flat(-86,-23,-85,-23,'stripped_spruce_log[axis=x]',69)
    # 抱厦北面当中短框宽约一间，保留中路三格，收扇两侧接槛。
    for u in (-72,-64):
        s.f(u,70,-28,u,73,-28,FRAME)
    for u in (-71,-66):
        s.flat(u,-28,u+1,-28,WOOD,70)
        s.f(u,71,-28,u+1,72,-28,'brown_stained_glass_pane')
        s.flat(u,-28,u+1,-28,X,73)
    for u in (-70,-66):
        s.f(u,70,-28,u,72,-28,'spruce_trapdoor[open=true,facing='+('east' if u<-68 else 'west')+']')
    s.flat(-69,-28,-67,-28,X,73)
    s.flat(-69,-28,-67,-28,'stripped_spruce_log[axis=x]',69)


def xiguan_five(s,z):
    """样016-3、表十。含碧堂与林虚桂静用等间，后殿仍用宽明间。"""
    hall=z==44
    rear=z==-52
    m=4 if rear else 3
    axes=(-16,-10,-m,m,10,16)
    X,Z=FRAME+'[axis=x]',FRAME+'[axis=z]'
    def put(a,y,b,m):
        s.put(a-28,y,z+b,m)
    def box(a,y,b,c,Y,v,m):
        s.f(a-28,y,z+b,c-28,Y,z+v,m)
    def post(a,b):
        put(a,70,b,STONE)
        box(a,71,b,a,74,b,RED)
    def platform(a,b,c,v):
        # 图中的闭合窄格取低木地平。未据此定床或柜，端部留浅色板边。
        box(a,70,b,c,70,v,'spruce_planks')
        box(a,71,b,c,71,v,'light_gray_carpet')
        box(a,71,b,a,71,v,'spruce_slab')
    # 现成屋架的明间宽八格。只在两座等间堂上把中间两榀各内收一格。
    # 连屋面下的随檩、短柱一起换位，保留两端旧灯座。
    if not rear:
        for q in (-1,1):
            for y in range(75,80):
                for b in range(-6,7):
                    a=s.b.get(s.x-28+3*q,y,s.z+z+b) or 'air'
                    c=s.b.get(s.x-28+4*q,y,s.z+z+b) or 'air'
                    if c!=a:
                        put(3*q,y,b,c)
                        put(4*q,y,b,a)
            for v in (-7,7):
                put(4*q,74,v,'air')
                put(3*q,74,v,'dark_oak_stairs[half=top,facing='+('south' if v<0 else 'north')+']')
                put(4*q,75,v,'dark_oak_stairs[half=top,facing='+('west' if q>0 else 'east')+']')
                put(3*q,75,v,'cyan_terracotta')
                put(5*q,75,v,'air')
                put(2*q,75,v,'dark_oak_stairs[half=top,facing='+('east' if q>0 else 'west')+']')
    # 后殿只出南廊，北檐向南收两格。其余两堂前后均出廊。
    north=-4 if rear else -6
    for v in (north,4 if rear else 3,6):
        box(-15,70,v,15,74,v,'air')
        box(-16,75,v,16,75,v,X)
    for q in (-1,1):
        box(q*16,70,3,q*16,74,4,PLASTER)
        box(q*16,70,3,q*16,70,4,BRICK)
        if not rear:
            box(q*16,70,-5,q*16,74,-5,'air')
    for v in ((-6,6) if not rear else (6,)):
        box(-16,74,v,16,74,v,'cyan_terracotta')
        for a in axes:
            post(a,v)
    for v in (-4,4):
        box(-16,75,v,16,75,v,X)
        for a in axes:
            post(a,v)
        for a,b in zip(axes,axes[1:]):
            box(a+1,74,v,b-1,74,v,X)
            if a<0<b:
                # 明间前后对开，收扇齐框，保留三格中口。
                for q in (-1,1):
                    box(2*q,70,v,(m-1)*q,70,v,WOOD)
                    box(2*q,71,v,(m-1)*q,71,v,'stripped_spruce_log[axis=x]')
                    box(2*q,72,v,(m-1)*q,73,v,'brown_stained_glass_pane')
                box(-1,74,v,1,74,v,'stripped_spruce_log[axis=x]')
                continue
            box(a+1,70,v,b-1,70,v,BRICK)
            box(a+1,71,v,b-1,71,v,'stripped_spruce_log[axis=x]')
            box(a+1,72,v,b-1,73,v,GLASS)
            # 林虚桂静北面两梢短框，图117、118均有，窗居中、两侧实。
            if z==-13 and v<0 and (a==-16 or b==16):
                for i in (a+1,b-1):
                    box(i,71,v,i,73,v,PLASTER)
            elif (b-a)%2==0:
                box((a+b)//2,72,v,(a+b)//2,73,v,FRAME)
            else:
                for i in (a+2,b-2):
                    put(i,73,v,'dark_oak_fence')
    for a in axes[1:-1]:
        box(a,75,north,a,75,6,Z)
    # 山尖两端填至瓦底。只补山墙线上倒扣半瓦与原墙之间的半格缝。
    for a in (-16,16):
        # 后殿的卷棚中心随屋身南移一格，仅读墙线上的上半瓦。
        end_caps=((b,h) for b in range(-3,4) for h in (76,77,78,79)) if rear else ((-3,77),(-1,78),(1,78),(3,77))
        for b,h in end_caps:
            if s.b.get(s.x-28+a,h,s.z+z+b)==SLAB+'[type=top]':
                put(a,h,b,SLATE)
    # 前长院东西游廊，含碧堂接北廊，林虚桂静接南廊。北院东西为厢房。
    if not rear:
        v=-5 if hall else 5
        for q in (-1,1):
            box(q*16,69,v,q*19,69,v,STONE)
            box(q*17,74,v,q*19,74,v,X)
            box(q*17,75,v,q*18,75,v,SLATE)
            for j in (v-1,v+1):
                box(q*17,74,j,q*18,74,j,SLAB)
    # 明间与两次间间的罩隔，含碧堂东侧弧线只做收角，不据此认定圆光门。
    # 样016-3局部见第一册图55。前殿入东次间的短框紧贴南端，
    # 再向北折到东梢中口。单线取素隔，双线示收扇，不据此数扇。
    def opening(a,b,c):
        for j,side in ((b,'south'),(c,'north')):
            put(a,70,j,'dark_oak_trapdoor[open=true,facing='+side+']')
            box(a,71,j,a,72,j,'spruce_trapdoor[open=true,facing='+side+']')
        box(a,73,b,a,73,c,'stripped_spruce_log[axis=z]')

    for q in (-1,1):
        a=m*q
        if z==-13 and q==1:
            box(a,74,-3,a,74,3,Z)
            box(a,70,-3,a,70,0,WOOD)
            box(a,71,-3,a,73,0,PLASTER)
            box(a,70,1,a,73,1,FRAME)
            opening(a,2,3)
            continue
        for j in (-1,1):
            b=2*j
            box(a,70,b,a,74,b,FRAME)
            box(a,70,b+j,a,71,b+j,WOOD)
            box(a,72,b+j,a,73,b+j,'brown_stained_glass_pane')
            if hall and q>0:
                put(a,73,j,'dark_oak_stairs[half=top,facing='+('south' if j>0 else 'north')+']')
        box(a,74,-3,a,74,3,Z)
        if rear:
            # 后殿明、次之间三组短框。中口较宽，两侧与次梢口相对。
            opening(a,-1,1)
    if hall:
        # 图117西梢为纵长格，东梢一格偏南，两次间各一座南北向的短屏。
        platform(-15,-3,-13,3)
        platform(13,0,15,3)
        for a in (-6,6):
            for v in (-1,1):
                box(a,70,v,a,72,v,FRAME)
                put(a,70,v,'stripped_spruce_log[axis=x]')
            put(a,70,0,WOOD)
            box(a,71,0,a,72,0,'brown_stained_glass_pane')
            box(a,73,-1,a,73,1,'dark_oak_slab')
    elif not rear:
        # 林虚桂静两梢南北短格相对，北面中央留窗，后廊可横贯。
        for q in (-1,1):
            for b in (-3,2):
                platform(q*15,b,q*11,b+1)
            for b in (-2,2):
                box(q*10,70,b,q*10,74,b,FRAME)
            box(q*10,74,-3,q*10,74,3,Z)
        # 图117东梢北台短一截，东山留窄格，西山无此口。
        box(14,70,-3,15,71,-2,'air')
        box(14,70,-2,14,74,-2,FRAME)
        box(10,74,-2,15,74,-2,X)
        box(-16,71,-1,-16,73,1,PLASTER)
        for v in (-1,1):
            for a in (10,16):
                box(a,71,v,a,73,v,FRAME)
            put(10,70,v,FRAME)
        box(16,71,0,16,73,0,GLASS)
        # 图117、118后檐东口连夹廊。两旧台之间落低一格，补接台和两边短枋。
        # 西端另有折墙、小格，不能镜像。
        box(18,69,-6,18,69,-4,STONE)
        for j in (-6,-4):
            box(17,74,j,18,74,j,X)
            put(17,75,j,SLAB)
        put(17,75,-5,SLATE)
        # 东梢短框对东山窄格。南北两端归隔，保留临窗转身处。
        for j in (-3,3):
            put(10,70,j,WOOD)
            box(10,71,j,10,73,j,PLASTER)
        put(10,73,0,'stripped_spruce_log[axis=z]')
        # 北格两小柱，东柱收短台，西柱坐台面。只表短边框，不定床罩样式。
        box(12,71,-2,12,73,-2,FRAME)
        for a,side in ((11,'east'),(15,'west')):
            box(a,71,-2,a,73,-2,'spruce_trapdoor[open=true,facing='+side+']')
    else:
        # 后殿西南长格跨两间，东南只一间。北边东次间也有横格。
        platform(-15,2,-5,3)
        platform(11,2,15,3)
        platform(-15,-3,-11,-2)
        platform(5,-3,15,-2)
        for q in (-1,1):
            # 东西两梢北格前有点状小柱，次、梢交界各有一组短框。
            box(q*10,70,-2,q*10,74,-2,FRAME)
            box(q*10,74,-3,q*10,74,3,Z)
            for j in (-1,1):
                box(q*10,70,j,q*10,73,j,'spruce_trapdoor[open=true,facing='+('south' if j<0 else 'north')+']')
            box(q*10,70,2,q*10,74,2,FRAME)
            for a in (11,14):
                box(q*a,71,-2,q*a,73,-2,FRAME)
            box(q*10,74,-2,q*15,74,-2,X)
            # 北檐梢间的小格临后院，山墙图上为实壁。
            box(q*16,71,0,q*16,74,2,PLASTER)
        for a,v in ((-10,-3),(10,3)):
            box(a,70,v,a,71,v,WOOD)
            box(a,72,v,a,73,v,GLASS)


def tengying_north_court(s):
    """样016-3、016-1。抱厦后院两道短界，西收竹池，东侧小门另向北。"""
    X,Z=FRAME+'[axis=x]',FRAME+'[axis=z]'
    # 图117西垣与套殿西山连成一线。北墙原到竹池中腰，顺原勒脚续至折角。
    for u,v in ([(u,-35) for u in range(-87,-83)]+
                [(-87,v) for v in range(-34,-29)]):
        if v==-35:
            s.put(u,69,v,'cobblestone')
            s.put(u,74,-36,SLAB)
        if v==-31:
            s.put(u,69,v,'polished_andesite')
        s.put(u,70,v,'cobblestone')
        s.f(u,71,v,u,73,v,PLASTER)
        s.put(u,74,v,SLATE)
    # 两面短墙止于原抱厦角，保留角柱上方旧挑头。短框在墙心。
    # 西框借池沿一步进竹池，东框以低槛留空见巷，开启状态和高度未详。
    for u in (-78,-58):
        for v in (-34,-32,-31):
            if v!=-31:
                s.put(u,69,v,'cobblestone')
                s.put(u,73,v,PLASTER)
                s.put(u,74,v,SLATE)
            s.put(u,70,v,'cobblestone')
            s.f(u,71,v,u,72,v,PLASTER)
        s.put(u,74,-33,SLATE)
        s.put(u,73,-33,Z if u==-78 else PLASTER)
    s.put(-58,72,-33,Z)
    s.put(-78,69,-33,'polished_andesite_stairs[facing=west]')
    s.put(-58,69,-33,BRICK)
    s.put(-58,70,-33,'dark_oak_slab')
    # 图118“小门”在西厢背后，北墙内另留一口。沿旧墙瓦顶，不抬起第二座门楼。
    for u in (-56,-53):
        s.put(u,69,-35,STONE)
        s.f(u,70,-35,u,71,-35,FRAME)
    s.flat(-56,-35,-53,-35,X,72)
    for u in (-55,-54):
        s.f(u,69,-35,u,71,-35,'air')
        s.put(u,68,-35,'polished_andesite')
        for v in (-36,-34):
            s.put(u,68,v,STONE)
        s.put(u,68,-33,BRICK)
    # 东接原西厢台阶，保留廊柱与背口。门内转向，不铺到西厢山墙里。
    s.flat(-53,-34,-50,-34,BRICK)
    s.put(-50,68,-33,STONE)
    # 方亭南沿至中门的团石在图117较密，图118缩作一簇。用干石铺心，
    # 两肩断续、不再叠高。保留三路旧脚位与方亭、抱厦的两处一格总高。
    for v,u,w in ((-42,-69,-64),(-41,-69,-64),(-40,-69,-65),(-39,-69,-65),
                  (-38,-69,-65),(-37,-69,-65),(-36,-69,-65)):
        for i in range(u,w+1):
            if i in (u,w):
                t='andesite' if (i+v)%3 else 'cobblestone'
            else:
                t=STONE if (i+2*v)%5<2 else 'polished_andesite'
            s.put(i,68,v,t)
    for u,v,t in ((-70,-42,'tuff'),(-63,-42,'andesite_slab'),(-70,-41,'andesite_slab'),
                  (-64,-40,'cobblestone_slab'),(-70,-38,'cobblestone_slab'),
                  (-64,-37,'andesite_slab'),(-70,-36,'andesite')):
        s.put(u,69,v,t)
    for q in (-1,1):
        face='west' if q>0 else 'east'
        s.put(-66+3*q,69,-43,'andesite_stairs[facing='+face+']')
        s.put(-68+3*q,69,-32,'andesite_stairs[facing='+face+']')
        s.put(-68+3*q,69,-33,'andesite_slab')
    for i in range(-2,3):
        stair=('polished_andesite' if abs(i)<2 else 'andesite')+'_stairs[facing='
        s.put(-66+i,69,-43,stair+'north]')
        s.put(-68+i,69,-32,stair+'south]')
    s.flat(-69,-35,-65,-35,'polished_andesite')
    for u in (-69,-65):
        s.put(u,69,-35,STONE)
        s.f(u,70,-35,u,72,-35,PLASTER)
    s.flat(-69,-35,-65,-35,X,72)
    s.flat(-69,-34,-66,-34,STONE)
    s.flat(-69,-33,-66,-33,'polished_andesite')


def tengying_joinery(s):
    """图117、118西尽间。竹池在套殿北面，前后两卷当心各有一短格。"""
    X,Z=FRAME+'[axis=x]',FRAME+'[axis=z]'
    # 池边按图在北墙下横放，宅后只余三格。四丛竹不再穿入抱厦西梢。
    s.flat(-87,-34,-79,-32,'polished_andesite',69)
    s.flat(-86,-33,-80,-33,'moss_block',69)
    for i,h in ((-86,3),(-84,4),(-82,3),(-80,4)):
        s.f(i,70,-33,i,69+h,-33,'bamboo_block')
        s.flat(i-1,-33,i+1,-33,'azalea_leaves[persistent=true]',70+h)
    # 抱厦西侧套殿分两间，北间由东折入。临池开窗，室内保留西侧纵向通道。
    for u in (-86,-80):
        s.put(u,70,-29,BRICK)
        s.f(u,71,-29,u,72,-29,PLASTER)
    s.flat(-85,-29,-81,-29,BRICK,70)
    s.f(-85,71,-29,-81,72,-29,GLASS)
    s.f(-83,71,-29,-83,72,-29,FRAME)
    s.flat(-86,-29,-80,-29,X,73)
    s.flat(-86,-26,-80,-26,X,73)
    for i in (-85,-82):
        s.f(i,70,-26,i,72,-26,FRAME)
    for i in (-86,-81):
        s.put(i,70,-26,WOOD)
        s.f(i,71,-26,i,72,-26,GLASS)
    # 南北卷交接原用两面外墙夹一道反向踏步。室内木地平铺至两边，不挖屋顶。
    s.flat(-77,-22,-59,-20,'spruce_planks',69)
    for u in (-78,-58):
        s.f(u,70,-21,u,73,-21,PLASTER)
        s.put(u,70,-21,BRICK)
        s.put(u,74,-21,Z)
    for i in (-22,-20):
        s.f(-77,70,i,-59,73,i,'air')
        s.flat(-77,i,-59,i,X,74)
    for i in (-72,-64):
        for v in (-22,-20):
            s.put(i,70,v,STONE)
            s.f(i,71,v,i,73,v,RED)
        s.flat(i,-22,i,-20,Z,74)
    for i in (-73,-63):
        # 两次间短框。中段留空，由东、西任一路绕过明间小地平。
        s.f(i,70,-21,i,73,-21,FRAME)
        j=-77 if i<-68 else -59
        s.flat(i,-21,j,-21,X,73)
        s.f(j,70,-21,j,72,-21,FRAME)
        s.flat(min(i,j)+1,-21,max(i,j)-1,-21,'dark_oak_fence',72)
    s.flat(-71,-21,-65,-21,X,74)
    # 中轴相背的小格，形状拟作矮地平和共用一面矮隔。未据此认定御座。
    s.flat(-69,-23,-67,-19,WOOD,70)
    for j in (-23,-22,-20,-19):
        s.flat(-69,j,-67,j,'light_gray_carpet',71)
    s.flat(-69,-21,-67,-21,X,71)
    s.flat(-69,-21,-67,-21,'spruce_slab',72)
    # 图117抱厦西间短榻与东间横屏，前卷朝南的低格在西梢及东次。
    for a,b,c,e in ((-77,-24,-73,-23),(-82,-25,-80,-24),(-82,-28,-80,-28),
                    (-82,-14,-78,-13),(-63,-14,-60,-13)):
        s.flat(a,b,c,e,'spruce_planks',70)
        s.flat(a,b,c,e,'light_gray_carpet',71)
        s.flat(a,b,a,e,'birch_slab',71)
    for a in (-63,-60):
        s.f(a,70,-23,a,72,-23,FRAME)
    s.flat(-62,-23,-61,-23,WOOD,70)
    s.f(-62,71,-23,-61,72,-23,'brown_stained_glass_pane')
    s.flat(-63,-23,-60,-23,'dark_oak_slab',73)
    # 图117檩下短线处只立罩口，南北两端接原枋。
    for a in (-77,-64,-59):
        s.flat(a,-19,a,-13,Z,74)
        for j in (-18,-14):
            s.f(a,70,j,a,73,j,FRAME)
        for j in (-19,-13):
            s.put(a,70,j,WOOD)
            s.f(a,71,j,a,72,j,GLASS)
            s.put(a,73,j,Z)
    # 山墙半砖上部原有透光缝，以同色瓦砌到瓦底。只动墙顶，保留外侧瓦垄。
    for u in (-78,-58):
        for v in (-28,-27,-25,-24):
            s.put(u,75,v,SLATE)
    for u in (-83,-53):
        for v in (-19,-17,-15,-13):
            h=75 if v==-19 else (77 if v==-15 else 76)
            if s.b.get(s.x+u,h,s.z+v)==SLAB+'[type=top]':
                s.put(u,h,v,SLATE)
    # 后卷北檐收进一线。两端封短格，中间明间留通道接北墙门。
    for i in (-77,-59):
        j=i+4 if i==-77 else i-4
        s.flat(i,-28,j,-28,WOOD,70)
        s.f(i,71,-28,j,72,-28,GLASS)
        s.flat(i,-28,j,-28,X,73)
        s.f((i+j)//2,71,-28,(i+j)//2,72,-28,FRAME)


def xiguan_south(s):
    """图117南房。五间面阔四丈二尺，向北接后廊。"""
    Z=FRAME+'[axis=z]'
    for a in (-75,-70,-64,-59):
        s.flat(a,41,a,47,Z,74)
        for v in (41,47):
            s.f(a,70,v,a,73,v,FRAME)
        for v in (42,46):
            s.put(a,70,v,WOOD)
            s.f(a,71,v,a,72,v,GLASS)
            s.put(a,73,v,Z)
        s.flat(a,43,a,45,'dark_oak_slab[type=top]',73)
        # 原来的四盏照明随分缝内移，仍在横梁下。
        s.put(a,73,44,'lantern[hanging=true]')
    # 梢间北面各有封闭短格，朱签使用人不据为咸丰定制。
    for a in (-79,-58):
        s.flat(a,41,a+3,42,WOOD,70)
        s.flat(a,41,a+3,42,'light_gray_carpet',71)
        s.flat(a,41,a+3,41,'spruce_slab',71)
    # 两端缩入后的空处仍沿后廊接原转角与共用游廊，石边收束山墙。
    for u in (-81,-53):
        s.flat(u,40,u,48,STONE,69)
    s.flat(-82,40,-82,48,BRICK,69)
    s.flat(-52,40,-52,48,BRICK,69)
    # 原廊在东头与纵廊间差一格高。接向含碧堂的后廊，绕开纵廊原柱。
    s.flat(-50,37,-50,39,STONE,69)
    s.put(-50,74,39,SLATE)
    s.put(-50,74,38,SLATE)
    s.put(-50,74,37,SLAB)


def west_gallery(s):
    """图117、118。西房的东廊折向南房后廊，檐口随转角收在一起。"""
    s.flat(-85,-9,-83,39,STONE,69)
    s.flat(-83,37,-51,39,STONE,69)
    s.flat(-82,7,-82,11,'stone_brick_stairs[facing=west]',69)
    s.flat(-69,36,-65,36,'stone_brick_stairs[facing=south]',69)
    # 旧花树一枝伸至新廊下，只收去碰梁与人头的三段。
    s.f(-84,72,2,-83,72,2,'air')
    s.put(-84,73,2,'air')
    ax=FRAME+'[axis=x]'
    az=FRAME+'[axis=z]'
    s.flat(-83,-9,-83,37,az,73)
    s.flat(-83,-9,-83,37,SLAB,74)
    s.flat(-85,-9,-84,39,SLATE,74)
    s.flat(-85,-9,-85,39,SLAB,75)
    s.flat(-83,37,-52,37,ax,73)
    s.flat(-83,37,-51,37,SLAB,74)
    s.flat(-83,38,-51,39,SLATE,74)
    for u in (-83,-51):s.put(u,75,39,SLAB)
    for v in (-9,-6,0,5,13,18,24,30,35,37):
        s.put(-83,70,v,PALE)
        s.f(-83,71,v,-83,72,v,FRAME)
        s.flat(-86,v,-83,v,ax,73)
    for u in (-80,-75,-70,-64,-59,-54):
        s.put(u,70,37,PALE)
        s.f(u,71,37,u,72,37,FRAME)
        s.flat(u,37,u,40,az,73)
    for v in (-3,32):
        s.f(-86,70,v-1,-86,72,v+1,'air')
        s.flat(-86,v-2,-86,v+2,az,73)
        for j in (v-2,v+2):s.f(-86,70,j,-86,72,j,FRAME)
    # 转角房东侧有一短格。保留南房西山，两屋之间只从后廊转入。
    s.flat(-83,40,-83,48,BRICK,69)
    s.f(-83,70,40,-83,73,48,PLASTER)
    s.flat(-83,40,-83,48,SLATE,74)
    s.flat(-85,43,-85,45,WOOD,70)
    for v in (43,45):s.put(-85,71,v,'spruce_slab')
    s.put(-85,71,44,'gray_carpet')
    for u,v in ((-84,9),(-84,32),(-67,38)):
        s.put(u,74,v,az if v!=38 else ax)
        s.put(u,73,v,'lantern[hanging=true]')


def xianguan_inner_doors(s):
    """长春仙馆西路。样016-3、016-1中的两处斜口、东套过口和轩库内隔。"""
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v)

    def edge(u,v,side,lo,hi,wood='spruce'):
        s.f(u,lo,v,u,hi,v,wood+'_trapdoor[open=true,facing='+side+']')

    def skew(u,v):
        # 西端两格，东端向南退一格，中线连续。短木梃和白壁错开，过口平接。
        s.f(u,70,v+2,u,73,v+2,FRAME)
        s.flat(u,v,u,v+2,hz,74)
        s.f(u+1,70,v,u+1,73,v,FRAME)
        s.flat(u+1,v,u+1,v+2,hz,74)
        for x,z,side in ((u,v,'south'),(u+1,v+2,'north')):
            edge(x,z,side,70,72,'dark_oak')
            s.put(x,73,z,'dark_oak_stairs[half=top,facing='+('north' if side=='south' else 'south')+']')
        s.flat(u,v,u,v+1,'stripped_spruce_log[axis=z]',69)
        s.flat(u+1,v+1,u+1,v+2,'stripped_spruce_log[axis=z]',69)

    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    # 含碧堂东山开口偏北。图上与邻屋相贴，现以堂的檐下踏面接入既有东廊。
    if (at(-12,71,43)==GLASS and at(-12,71,44)==FRAME and at(-12,71,45)==GLASS
            and at(-12,71,40)==RED and at(-13,70,44)=='spruce_planks'):
        s.f(-12,70,42,-12,73,43,'air')
        s.f(-12,71,44,-12,73,45,PLASTER)
        skew(-13,41)
        s.flat(-10,40,-10,42,STONE,69)
        s.put(-10,69,43,'stone_brick_stairs[facing=north]')

    # 东次间接四间套殿。第三、四间交界短曲线只取收肩，不能定罩名。
    if (at(11,74,-40) in (FRAME,hz) and at(12,71,-39)==WOOD
            and at(16,71,-39)==FRAME and at(16,71,-36)==FRAME):
        skew(10,-41)
        s.flat(13,-39,15,-39,hx,73)
        for u,side in ((13,'west'),(15,'east')):
            s.put(u,73,-39,'dark_oak_stairs[half=top,facing='+side+']')
            edge(u,-39,'east' if u==13 else 'west',70,72)
        s.flat(13,-39,15,-39,'stripped_spruce_log[axis=x]',69)

    # 水法南墙短框与石槽分离。只补西半透格，不动原槽、北过口、背台和水位。
    if (at(18,72,-34)==PLASTER and at(19,71,-35)=='polished_diorite_slab'
            and all(at(19,70,v)=='water[level=0]' for v in (-38,-37,-36))):
        s.flat(18,-34,19,-34,'brown_stained_glass_pane',72)
        s.flat(18,-34,19,-34,hx,73)

    # 春好轩北口及西檐北间。库房据墨线四分，收扇靠西，保留原东门和内通路。
    if (all(at(11,70,v)==PALE for v in (14,20,26))
            and all(at(17,71,v)==FRAME for v in (9,13,15,19,21,25,27,31))
            and at(12,72,14)==GLASS and at(13,72,14)==GLASS):
        for v,side in ((16,'south'),(18,'north')):
            edge(11,v,side,70,70,'dark_oak')
            edge(11,v,side,71,72,'birch')
        for u,side in ((14,'east'),(15,'west')):
            edge(u,14,side,70,70,'dark_oak')
            edge(u,14,side,71,72,'birch')
        s.flat(14,14,15,14,hx,73)
        for v in (14,20,26):
            s.flat(18,v,19,v,hx,73)
            edge(18,v,'east',70,72,'dark_oak')
            s.flat(18,v,19,v,'stripped_spruce_log[axis=x]',69)


def mochi_joinery(s):
    """G49、51、53。样016-3与016-1。只在四格库房和后罩已分屋的版本施工。"""
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v)
    if not (all(at(11,70,v)==PALE for v in (14,20,26))
            and all(at(17,71,v)==FRAME for v in (9,13,15,19,21,25,27,31))
            and all(at(u,72,14)==PLASTER for u in (12,13))):
        return
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    rail='dark_oak_fence'
    # 图117中卷东侧，柱间有通长双线，东山正中另见短框。图118简略。
    # 取可透的短隔，合扇与开扇只表现开合关系。座前经两格口到山窗。
    if (all(at(11,h,v) in (None,'air') for v in range(-9,-3) for h in range(70,75))
            and all(at(17,72,v)==PLASTER for v in range(-8,-4))):
        s.flat(11,-9,11,-4,hz,74)
        for v in (-9,-8,-5,-4):
            s.put(11,70,v,WOOD)
            s.f(11,71,v,11,72,v,'brown_stained_glass_pane')
            s.put(11,73,v,rail)
        for v,side in ((-7,'north'),(-6,'south')):
            s.put(11,73,v,'dark_oak_stairs[half=top,facing='+side+']')
        # 山窗不作门。槛高一格，上部木格借光，与朝东座的中线相对。
        for v in (-8,-5):
            s.f(17,71,v,17,73,v,FRAME)
        s.flat(17,-8,17,-5,hz,74)
        s.flat(17,-8,17,-5,'stripped_spruce_log[axis=z]',70)
        s.f(17,71,-7,17,72,-6,GLASS)
        s.flat(17,-7,17,-6,rail,73)

    # 春好轩北山西半连续短格，东端为通折廊的口。两图均有，原稿西半为实墙。
    s.flat(12,14,13,14,'stripped_spruce_log[axis=x]',70)
    s.f(12,71,14,13,72,14,GLASS)
    s.flat(12,14,13,14,rail,73)
    s.flat(12,14,13,14,hx,74)
    # 西面两列细格。北列中间三格仍能进出，南列坐面前留窗。
    s.flat(11,15,11,19,hz,73)
    for v in (21,22,24,25):
        s.put(11,73,v,rail)
    # 图117两间交界有弧线。侧扇收脚、上肩合拢，不按整圆另加门槛。
    for u,side in ((12,'west'),(15,'east')):
        s.put(u,70,20,'dark_oak_stairs[facing='+side+']')
        s.put(u,73,20,hx)
    # 库的两道东门不变。原四排架中，两排补下柜和上隔板。
    # 只表现空架、板扇，库内存物和柜式无清单可据。
    for v in (17,23):
        s.put(17,71,v,'stripped_dark_oak_log')
        for j in (v-1,v+1):
            s.put(17,71,j,'spruce_trapdoor[facing=west,open=true]')
        s.flat(17,v-1,17,v+1,'dark_oak_slab',72)
        s.flat(17,v-1,17,v+1,'spruce_slab[type=top]',73)

    # 随安室东水法。仅动共墙背后原有的低台，不改槽水、槽口、东门及折墙。
    # 图117窄阶的线沿东西向，南端齐台。按北低南高推拟，图118未详。
    if (all(at(19,70,v)=='water[level=0]' and at(21,70,v)==PALE
            and at(22,70,v)=='polished_andesite_stairs[facing=west]' for v in (-38,-37,-36))
            and at(24,70,-38)==BRICK and at(24,70,-34)==BRICK):
        for u,v in ((21,-35),(22,-35),(23,-35),(23,-36),(23,-37)):
            if at(u,70,v)=='polished_andesite_slab':
                s.put(u,70,v,'air')
        s.put(22,70,-38,'air')
        s.put(22,70,-37,'polished_andesite_stairs[facing=south]')
        s.put(22,70,-36,'polished_andesite')


def spring_room(s):
    """图117、118。墨池云后卷东小间、前庭东厢春好轩和轩后库房。"""
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    trim='polished_andesite'
    high='spruce_slab[type=top]'
    # 小间西门仍通墨池云，北端横格。图118春好轩黄签在前庭东厢。
    for u in (20,22):
        s.put(u,70,-15,WOOD)
        s.f(u,71,-15,u,72,-15,GLASS)
    s.flat(19,-15,23,-15,hx,73)
    s.put(21,74,-16,SLATE)
    s.put(21,73,-16,'lantern[hanging=true]')
    s.f(19,70,-10,23,72,-10,PLASTER)
    s.flat(19,-10,23,-10,BRICK,70)

    # 图117。两间坐东面西，前檐一排细线，北山东头通折廊，南山抵砖门旁墙。
    # 西檐与砖门东柱接近，东墙同库房共用。北口和西口可通行。
    s.flat(10,14,16,26,trim,69)
    s.flat(12,15,15,25,'spruce_planks',69)
    s.flat(10,15,10,25,STONE,69)
    # 南山收至旧西院的南墙，不留下不能进入的夹缝。
    s.flat(12,27,15,27,BRICK,69)
    s.f(12,70,27,15,73,27,PLASTER)
    s.flat(9,16,9,18,'stone_brick_stairs[facing=east]',69)
    s.flat(9,22,9,24,'stone_brick_stairs[facing=east]',69)
    for v in (14,26):
        s.f(11,70,v,16,74,v,PLASTER)
        s.flat(11,v,16,v,BRICK,70)
        s.flat(10,v,16,v,hx,75)
    s.f(14,70,14,15,73,14,'air')
    s.flat(13,14,16,14,hx,74)
    for v in (14,20,26):
        s.f(11,70,v,11,74,v,RED)
        s.put(11,70,v,PALE)
        s.flat(11,v,16,v,hx,75)
    s.flat(11,14,11,26,hz,74)
    for v in (15,19,21,22,23,24,25):
        s.put(11,70,v,WOOD)
        s.f(11,71,v,11,73,v,GLASS if v!=23 else FRAME)
    s.flat(11,21,11,25,hz,73)
    # 内隔带弧线，按收角门罩。南间靠东有纵长小格，取临窗坐面和短案。
    for u,side in ((12,'west'),(15,'east')):
        s.put(u,70,20,WOOD)
        s.f(u,71,20,u,73,20,'brown_stained_glass_pane')
        s.put(u+(1 if u==12 else -1),73,20,'dark_oak_stairs[half=top,facing='+side+']')
    s.flat(12,20,15,20,hx,74)
    s.flat(15,21,15,25,WOOD,70)
    s.flat(15,22,15,24,'gray_carpet',71)
    for v in (21,25):s.put(15,71,v,'spruce_slab')
    for v,side in ((22,'north'),(24,'south')):
        s.put(12,70,v,'dark_oak_stairs[half=top,facing='+side+']')
    s.put(12,70,23,'dark_oak_slab[type=top]')
    s.put(12,71,23,'white_carpet')
    s.put(12,71,24,'polished_blackstone_slab')
    s.flat(15,17,15,19,WOOD,70)
    s.flat(15,17,15,19,'spruce_slab',71)
    for v in (17,23):
        s.flat(11,v,16,v,hx,75)
        s.put(13,74,v,'lantern[hanging=true]')
    # 双檩卷棚，贴建的两屋分顶。北侧短廊进山门，西侧半级上檐前。
    for u in range(10,17):
        d=min(u-10,16-u)
        s.flat(u,13,u,27,SLATE if d%2 else SLAB,76+d//2)
        if d>=2:s.flat(u,14,u,26,hz if d==2 else high,76)
        if u in (10,11,16):s.flat(u,14,u,26,hz,75)
    s.flat(14,13,14,27,SLATE,77)
    for v in (13,27):
        s.flat(11,v,15,v,hx,75)
        s.flat(12,v,14,v,hx,76)
    s.flat(13,8,15,13,STONE,69)
    s.flat(12,8,12,10,'stone_brick_stairs[facing=east]',69)
    # 由墨池云东口沿图中曲尺线向南，再向西收进轩北山。
    # 西配殿与库之间的夹道缩窄，转弯处顺现有檐脚展为双格。
    s.flat(19,-2,23,0,STONE,69)
    s.flat(19,-3,23,-3,'stone_brick_stairs[facing=south]',69)
    s.flat(19,1,20,5,trim,69)
    s.put(21,69,1,trim)
    s.put(23,69,1,STONE)
    s.flat(13,6,20,7,STONE,69)
    s.flat(12,6,12,7,'stone_brick_stairs[facing=east]',69)
    for v in (-3,1,5):
        s.put(18,70,v,PALE)
        s.f(18,71,v,18,73,v,RED)
        s.flat(18,v,20,v,hx,74)
    s.flat(18,-3,18,5,hz,74)
    s.flat(19,-3,20,-3,SLAB,75)
    s.flat(19,-2,20,6,SLATE,75)
    s.flat(13,7,15,7,SLAB,75)
    s.flat(13,6,15,6,hx,74)
    s.flat(13,6,13,7,hz,74)
    s.flat(15,6,15,7,hz,74)
    for v in (8,13):
        s.put(13,70,v,PALE)
        s.f(13,71,v,13,73,v,RED)
        s.flat(13,v,16,v,hx,74)
    s.flat(13,8,13,13,hz,74)
    s.flat(13,8,13,13,SLAB,75)
    s.flat(14,8,15,13,SLATE,75)

    # 样016-3库房四格，北、南山均过轩山。道光十七年添绘另有朱线，暂用墨线。
    # 让出东面折道。西配殿一侧的原窗、门和廊线均不挪动。
    s.flat(16,8,20,32,BRICK,69)
    s.flat(17,9,19,31,STONE,69)
    s.flat(21,8,21,32,trim,69)
    # 原南墙截断仙馆西廊。收墙后，贴近西配殿南山的一列铺平到南廊。
    s.flat(23,23,23,31,STONE,69)
    s.put(21,69,7,trim)
    s.put(21,69,33,'stone_brick_stairs[facing=north]')
    s.f(16,70,8,16,74,32,PLASTER)
    s.flat(16,8,16,32,BRICK,70)
    for v in (8,32):
        s.f(16,70,v,20,74,v,PLASTER)
        s.flat(16,v,20,v,BRICK,70)
    for v in (8,14,20,26,32):
        for u in (16,20):
            s.f(u,70,v,u,73,v,FRAME)
            s.put(u,70,v,trim)
        s.flat(16,v,20,v,hx,74)
    for v in (14,20,26):
        s.f(17,70,v,17,73,v,WOOD)
        s.flat(18,v,19,v,high,73)
    # 两道门向东。柜架沿实墙，不以晚改草书定具体存物。
    for v in (11,17,23,29):
        s.f(20,70,v-2,20,73,v+2,WOOD)
        if v in (17,23):
            s.f(20,70,v-2,20,72,v-1,'air')
            s.flat(20,v-2,20,v-1,hz,73)
        else:
            s.f(20,72,v-1,20,73,v+1,GLASS)
            s.f(20,72,v,20,73,v,FRAME)
        for j in (v-2,v+2):
            s.f(17,70,j,17,73,j,FRAME)
        s.flat(17,v-1,17,v+1,WOOD,70)
        for h in (71,72):s.flat(17,v-1,17,v+1,high,h)
        s.flat(16,v,20,v,hx,74)
        if v in (11,29):s.put(18,73,v,'lantern[hanging=true]')
    # 两组架格以高低搁板区分，不据此指认存物。
    for v in (16,22):
        s.put(17,71,v+1,'dark_oak_slab')
        s.put(17,71,v,WOOD)
        s.put(17,72,v,'spruce_slab')
    for u in (16,20):
        s.flat(u,8,u,32,hz,74)
        s.flat(u,7,u,33,SLATE,75)
    for u in (17,18,19):
        s.flat(u,7,u,33,hz,75)
        s.flat(u,7,u,33,SLAB if u!=18 else SLATE,76)
    s.flat(21,7,21,33,SLAB,75)


def east_shunshan(s):
    """长春仙馆东顺山殿。图117、118，以绿荫轩和仙馆两座五间殿校准。"""
    # 表十顺山房三间各一丈，殿身深一丈四尺，檐柱九尺，台明九寸。
    # 柱线合十九格，明间取整余一格。前后檐外另有一线，按图深度作窄檐廊。
    axes=(68,74,81,87)
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    trim='polished_andesite'
    edge='polished_deepslate'
    half='dark_oak_slab[type=top]'

    def cover(north,south,y):
        # 窄山墙收梢，卷棚双檩。前殿与后房分顶，滴水间留见天的横院。
        for v in range(north-1,south+2):
            d=min(v-north+1,south+1-v)
            h=y+d//2
            for u in (68,87):
                if d>=2:
                    s.f(u,y,v,u,h-1,v,PLASTER)
            s.flat(68,v,87,v,SLATE if d%2 else SLAB,h)
            if d>=2:
                s.flat(69,v,86,v,hx if not d%2 else 'spruce_slab[type=top]',h-1)
            for u in (68,87):
                s.put(u,h,v,edge if d%2 else edge+'_slab')
                if d%2:
                    s.put(u,h+1,v,edge+'_slab')

    def leafrow(v,back):
        # 两次间槛窗。后房只朝院中开门，北面不通岸。
        top=74 if back else 75
        frame=FRAME if back else RED
        for u in (71,84):
            s.flat(u-2,v,u+2,v,BRICK if back else WOOD,70)
            s.f(u-2,71,v,u+2,top-1,v,GLASS)
            s.f(u,71,v,u,top-1,v,frame)
            if not back:
                s.flat(u-2,v,u+2,v,hx,73)
        for u in (75,80):
            s.f(u,70,v,u,top-1,v,frame)
            # 明间扇收到门内两侧，横楣下不挂灯笼堵住两屋间的视线。
            j=v+(1 if v==-24 else -1)
            s.put(u,70,j,WOOD)
            s.f(u,71,j,u,72,j,'brown_stained_glass_pane')
            s.put(u,73,j,hz)
        s.flat(75,v,80,v,hx,top-1)
        s.flat(68,v,87,v,hx,top)

    def divider(u,north,south):
        # 明次间正中留双格口，隔扇底裙板、上透格，两边立梃。
        for v in (north,south):
            k=v+(1 if v==north else -1)
            s.flat(u,v,u,k,WOOD,70)
            s.f(u,71,v,u,72,k,'brown_stained_glass_pane')
            s.flat(u,v,u,k,hz,73)
        s.flat(u,north,u,south,hz,74)
        for v,side in ((north+2,'north'),(south-2,'south')):
            s.f(u,70,v,u,73,v,RED)
            w=v+(1 if side=='north' else -1)
            s.put(u,73,w,'dark_oak_stairs[half=top,facing='+side+']')

    # 前殿。短廊与西山在两处转角相接，山墙只设在内檐线之间。
    s.flat(68,-15,87,-12,BRICK)
    s.flat(68,-27,87,-12,trim,69)
    for v in (-27,-12):
        s.flat(69,v,86,v,PALE,69)
    s.flat(69,-26,86,-13,STONE,69)
    s.flat(69,-23,86,-16,'spruce_planks',69)
    for u in (68,87):
        s.f(u,70,-24,u,75,-15,PLASTER)
        s.flat(u,-24,u,-15,BRICK,70)
    for u in axes:
        s.flat(u,-27,u,-12,hz,75)
        for v in (-27,-24,-15,-12):
            s.f(u,70,v,u,74,v,RED)
            s.put(u,70,v,PALE)
    for v in (-27,-12):
        s.flat(68,v,87,v,hx,75)
        for u in axes:
            s.put(u,74,v,GREEN)
            for side,x in (('east',u-1),('west',u+1)):
                if 68<x<87:
                    s.put(x,74,v,'dark_oak_stairs[half=top,facing='+side+']')
    for v in (-24,-15):
        leafrow(v,False)
    for u in (74,81):
        divider(u,-23,-16)
    for v,face in ((-28,'south'),(-11,'north')):
        s.flat(76,v,79,v,'stone_brick_stairs[facing='+face+']',69)
        for u in (75,80):
            s.put(u,69,v,trim+'_slab')
    cover(-27,-12,76)
    # 下梁到檩下随举架逐层内收。上两架和双檩的具体接法属推拟。
    for u in (74,81):
        for v,w,y in ((-24,-15,76),(-22,-17,77),(-20,-19,78)):
            s.flat(u,v,u,w,hz,y)

    # 图117西次间南北两横格，东次间只见北格，靠东山又隔出一小段。
    # 取低坐面与贴窗案，坐褥、案面与收储格不作为原物断定。
    for a,b in ((69,73),(82,85)):
        s.flat(a,-23,b,-22,WOOD,70)
        s.flat(a,-23,b,-23,'cyan_carpet',71)
        s.flat(a,-22,b,-22,'light_gray_carpet',71)
        for x in (a,b):
            s.flat(x,-23,x,-22,'dark_oak_slab',71)
        s.flat(a+1,-21,b-1,-21,'spruce_slab',70)
    s.f(86,70,-23,86,73,-23,FRAME)
    for y in (70,72,73):
        s.put(86,y,-22,half)
    for u in (69,73):
        s.put(u,70,-16,'dark_oak_stairs[half=top,facing='+('west' if u==69 else 'east')+']')
    s.flat(70,-16,72,-16,half,70)
    s.put(71,71,-16,'white_carpet')
    s.put(70,71,-16,'polished_blackstone_slab')
    s.put(71,70,-17,'spruce_stairs[facing=north]')
    for x in (71,84):
        s.put(x,78,-20,hx)
        s.f(x,74,-20,x,77,-20,'chain')
        s.put(x,73,-20,'lantern[hanging=true]')

    # 后罩。南面开明间，两次间依图118朱线做浅分隔。屋后沿岸，不开穿门。
    s.flat(68,-40,87,-34,BRICK,69)
    s.flat(69,-39,86,-35,'spruce_planks',69)
    s.f(68,70,-40,87,74,-40,PLASTER)
    s.flat(68,-40,87,-40,BRICK,70)
    for u in (68,87):
        s.f(u,70,-40,u,74,-34,PLASTER)
        s.flat(u,-40,u,-34,BRICK,70)
    for u in axes:
        s.flat(u,-40,u,-34,hz,74)
        for v in (-40,-34):
            s.f(u,70,v,u,73,v,FRAME)
            s.put(u,70,v,trim)
    s.flat(68,-40,87,-40,hx,74)
    leafrow(-34,True)
    for u in (74,81):
        for v in (-39,-38,-35):
            s.f(u,70,v,u,73,v,FRAME)
        s.f(u,71,-39,u,72,-39,GLASS)
        s.flat(u,-37,u,-36,hz,73)
    # 只沿图中朱线置低木座、槛下搁板，不落实到任何住用者。
    for a in (69,82):
        s.flat(a,-39,a+4,-39,WOOD,70)
        s.flat(a+1,-39,a+3,-39,'gray_carpet',71)
        for u in (a,a+4):
            s.put(u,71,-39,'spruce_slab')
        s.flat(a+1,-35,a+3,-35,half,70)
        s.put(a+2,73,-37,'lantern[hanging=true]')
        s.flat(a,-37,a+4,-37,hx,74)
    # 板壁沿柱收边。体量很小的后房明间不另拟屏、座或神位。
    s.flat(75,-40,80,-40,WOOD,70)
    s.flat(75,-40,80,-40,hx,73)
    s.flat(76,-33,79,-33,'stone_brick_stairs[facing=north]',69)
    cover(-40,-34,75)
    for u in (74,81):
        s.put(u,75,-37,hz)
    # 后房无前廊。院中两框图118已省，保留平铺分缝，不作花池或房屋。
    s.flat(69,-33,86,-28,BRICK)
    s.flat(76,-33,79,-28,STONE)
    for u in (69,81):
        s.flat(u,-32,u+5,-29,trim)
        s.flat(u+1,-31,u+4,-30,BRICK)
    s.wall(68,-33,68,-28,h=4)
    s.wall(87,-33,87,-28,h=4)

    # 绿荫轩前檐与前殿后檐从侧廊转接。首尾横过处顺柱留出双格过口。
    s.walk(66,-32,66,-19,3)
    for v in (-32,-13):
        s.walk(63,v,66,v,3)
        s.flat(63,v-1,67,v+1,STONE,69)
    # 把转角柱收至廊墙一线，避免横在侧阶面前。两坡交接处脊下铺完整一皮瓦。
    for v in (-31,-14,-12):
        s.f(63,70,v,63,73,v,'air')
        s.put(65,70,v,STONE)
        s.f(65,71,v,65,72,v,RED)
        s.put(65,73,v,GREEN)
    for v in (-30,-15,-11):
        s.put(66,75,v,SLATE)
    s.put(67,74,-33,hx)
    s.put(67,75,-33,SLATE)
    # 廊坡止于西山前，保留前殿的连续山梁。
    s.flat(68,-27,68,-12,hz,75)
    for v in (-26,-25,-14,-13):
        s.f(67,70,v,67,73,v,'air')
    for v in (-27,-12):
        s.flat(66,v,68,v,hx,74)
    s.flat(63,-34,67,-34,STONE,69)
    # 绿荫轩东边坐墙廊，西面为墙，转角才向正院敞开。
    for a,b in ((-30,-27),(-25,-20),(-18,-15)):
        s.f(65,70,a,65,73,b,PLASTER)
        s.flat(65,a,65,b,BRICK,70)
    s.flat(63,-30,64,-30,'stone_brick_stairs[facing=north]',69)
    s.flat(63,-15,64,-15,'stone_brick_stairs[facing=south]',69)

    # 前院。两侧通配房，南口为让出已定位东围房的北山，随原砖路略往西折。
    s.flat(68,-11,86,-10,trim)
    s.flat(76,-11,79,3,STONE)
    s.flat(75,-9,75,2,trim)
    s.flat(80,-9,80,2,trim)
    s.flat(71,3,79,4,BRICK)
    s.flat(78,-1,86,0,BRICK)
    # 图117西界沿廊南折一小段。两处短线作透格，过口移至南折处。
    s.flat(63,-11,64,-11,'stone_brick_stairs[facing=north]',69)
    s.f(68,69,-11,68,73,-2,PLASTER)
    s.flat(68,-11,68,-2,BRICK,69)
    s.flat(68,-11,68,-2,hz,74)
    for v in (-10,-5):
        s.f(68,71,v,68,72,v+1,'dark_oak_fence')
        s.flat(68,v,68,v+1,trim,70)
        s.flat(68,v,68,v+1,hz,73)
    s.flat(68,-1,68,1,STONE,69)
    s.f(69,69,-2,69,73,-1,PLASTER)
    s.flat(69,-2,69,-1,BRICK,69)
    s.f(69,70,-1,69,73,-1,FRAME)
    s.f(69,70,2,69,73,2,FRAME)
    s.flat(69,-2,69,2,hz,74)
    s.flat(69,-2,69,2,SLAB,75)
    s.flat(69,0,69,1,'stone_brick_stairs[facing=west]',69)
    # 南来砖路在院口向东转至明间，不再照旧轴北抵西次间窗下。
    s.flat(70,0,75,2,BRICK)
    s.flat(71,-9,74,-1,'grass_block')
    # 院中保留明间视线。只在土边放疏植，不把图上空地改成整列花台。
    s.flat(69,-9,70,-4,'moss_block')
    s.flat(81,-9,86,-2,'grass_block')
    for u,v in ((69,-7),(70,-5),(84,-8),(85,-6),(85,-5),(83,-4)):
        s.put(u,68,v,'coarse_dirt')
        s.put(u,69,v,'fern' if v%2 else 'azalea')
    s.put(86,69,-6,'mossy_cobblestone_slab')
    s.put(84,69,-4,'andesite_slab')
    s.wall(69,7,91,7,h=4)
    s.flat(70,3,70,4,trim+'_slab',69)
    # 横墙封住原有围房后的窄巷。转角半级接北山台沿，留出回程。
    for u in (74,84):
        s.put(u,69,8,trim+'_slab')

    # 顺山殿东窄道。图117、118均有两端小格、横门及南段相对两口。
    # 门额、木梃及小格的单坡雨搭为推拟，不置题字。
    s.flat(88,-40,90,6,BRICK)
    s.flat(89,-35,89,3,trim)
    s.wall(87,-11,87,6,h=4)
    s.wall(88,-12,90,-12,h=4)
    for v in (-26,-14):
        s.f(87,70,v,87,74,v+1,PLASTER)
        s.flat(87,v,87,v+1,BRICK,70)
    s.f(91,69,-40,91,70,6,'cobblestone')
    s.f(91,71,-40,91,72,6,PLASTER)
    s.flat(91,-40,91,6,SLATE,73)
    s.flat(90,-40,90,6,SLAB,73)
    # 图117东墙北段红签点砌门口。作封口痕迹，南段的两门留通。
    s.f(91,69,-16,91,71,-15,BRICK)
    s.flat(91,-17,91,-14,trim,72)
    for u in (87,91):
        for v in ((-31,-1) if u==87 else (-1,)):
            s.f(u,69,v,u,71,v+1,'air')
            s.flat(u,v-1,u,v+2,hz,72)
            s.flat(u-1,v,u+1,v+1,STONE)
            for j in (v-1,v+2):
                s.f(u,69,j,u,71,j,FRAME)
                s.put(u,69,j,trim)
    # 南院口、夹道横门均为低墙下的小过口，过门与两端墙头等高。
    for a,b,v in ((71,73,7),(89,89,-12)):
        s.f(a,69,v,b,71,v,'air')
        s.flat(a-1,v,b+1,v,hx,72)
        s.flat(a,v-1,b,v+1,STONE)
        for u in (a-1,b+1):
            s.f(u,69,v,u,71,v,FRAME)
            s.put(u,69,v,trim)
    for v,q in ((-40,1),(7,-1)):
        r=v+q*3
        s.f(88,69,v,90,72,v,PLASTER)
        s.flat(88,v,90,v,BRICK,69)
        for u in (88,90):
            s.f(u,69,r,u,72,r,FRAME)
            s.put(u,69,r,trim)
        s.flat(88,r,90,r,hx,72)
        s.flat(88,v,90,r,SLATE,73)
        s.flat(88,v,90,v+q,SLAB,74)
        s.flat(88,r+q,90,r+q,SLAB,73)

    # 北墙退入，沿岸留路。图113、114只取疏树掩映的大势，树石为补景。
    s.tree(73,-48,117,tall=9)
    for u,v,t in ((82,-50,'tuff'),(82,-49,'andesite_slab'),(83,-50,'andesite'),
                  (84,-50,'mossy_cobblestone_slab'),(83,-51,'cobblestone_slab')):
        s.put(u,69,v,t)
    s.put(83,70,-50,'andesite_slab')
    for u,v in ((74,-48),(72,-46),(81,-49),(85,-51)):
        s.put(u,68,v,'moss_block')
        s.put(u,69,v,'fern')


def xianguan_crossings(s):
    """样016-3图117与016-1图118。东顺山殿与丽景轩分院收口，不互借扇数。"""
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v)

    def edge(u,v,face,y,materials):
        for h,wood in enumerate(materials,y):
            s.put(u,h,v,wood+'_trapdoor[open=true,facing='+face+']')

    def step(u,v,face):
        # 台口团线参照云步。正中保留直踏，两肩以相交半阶收角，前缘齐院地。
        for i,side in ((u-1,'east'),(u+2,'west')):
            s.put(i,69,v,'andesite_stairs[facing='+side+']')
        for i in (u,u+1):
            s.put(i,69,v,'polished_andesite_stairs[facing='+face+']')
            s.put(i,68,v+(1 if face=='north' else -1),'andesite')

    # 分别核实两组柱网。早稿缺东殿、后罩与套殿共山，不能按新地盘改旧屋。
    if (all(at(u,70,v)==PALE for u in (74,81) for v in (-27,-24,-15,-12))
            and all(at(87,72,v)==FRAME+'[axis=z]' for v in (-31,-30))):
        step(77,-11,'north')
        # 图117东后廊在明间东缝另有短框。只在这一缝表现收扇，不复制到西边。
        for v,face in ((-26,'south'),(-25,'north')):
            edge(81,v,face,70,('spruce','birch','birch'))
            s.put(81,73,v,'dark_oak_stairs[half=top,facing='+('north' if v==-26 else 'south')+']')
            s.put(81,74,v,FRAME+'[axis=z]')
        # 横院东壁小口与夹道南段横门分属两处。扇贴洞边，过口不加高槛。
        for v,face in ((-31,'south'),(-30,'north')):
            edge(87,v,face,69,('dark_oak','spruce','spruce'))
            s.put(87,68,v,'polished_andesite')

    if (all(at(u,70,v)==PALE for u in (20,25) for v in (-47,-42))
            and all(at(u,70,-43)=='spruce_trapdoor[facing='+face+',open=true]'
                    for u,face in ((21,'east'),(24,'west')))):
        step(22,-32,'south')
        # 东侧两列踏步与院门之间，北路原有整格断差。收西角后可向西、向南下。
        if all(at(u,69,-40)=='stone_brick_stairs[facing=north]' for u in (26,27)):
            s.put(26,69,-40,'stone_brick_stairs[facing=east]')
        for u in (20,25):
            # 后罩东西两缝门口皆偏南。原明间南扇伸进侧口，收回原槛内沿。
            i=u+(1 if u==20 else -1)
            edge(i,-43,'north',70,('spruce','birch','birch'))
            s.put(i,73,-43,FRAME+'[axis=x]')
            for v,face in ((-44,'south'),(-43,'north')):
                edge(u,v,face,70,('dark_oak','spruce','spruce'))
            # 从次间到明间平接。北横格、两盏灯和原北门均不动。
            s.flat(u,-44,u,-43,'dark_oak_planks',69)


def xianguan_east_annex(s):
    """样016-3东配南山外、抄手廊背后的窄排。东檐两框，南尽贴原小口北墙。"""
    def fit(x,y,z,t):
        if (s.b.get(x,y,z) or 'air')=='air':
            s.b.set(x,y,z,t)

    hx='dark_oak_log[axis=x]'
    hz='dark_oak_log[axis=z]'
    post='stripped_spruce_log'
    foot='polished_andesite'
    tile='deepslate_tiles'
    lip='deepslate_tile_slab'
    # 横向不占原廊柱和东巷中线。纵向用原山柱、过门北梃夹定，南一段较长。
    lines=(2374,2380,2386,2394)
    doors=(2376,2377,2388,2389)
    for z in range(2374,2395):
        for x in range(1048,1052):
            fit(x,68,z,foot if x in (1048,1051) or z in lines else BRICK)
        for x in (1048,1051):
            if x==1051 and z in doors:
                fit(x,72,z,hz)
            elif z in lines or (x==1051 and z in (2375,2378,2387,2390)):
                fit(x,69,z,foot)
                for y in (70,71,72):
                    fit(x,y,z,post)
            else:
                fit(x,69,z,BRICK)
                if x==1051 and z in (2382,2383,2384,2391,2392):
                    fit(x,70,z,'spruce_planks')
                    fit(x,71,z,'white_stained_glass_pane')
                    fit(x,72,z,'dark_oak_fence')
                else:
                    fit(x,70,z,BRICK)
                    fit(x,71,z,PLASTER)
                    fit(x,72,z,PLASTER)
            fit(x,73,z,hz)
        # 西面借廊檐，东檐仅挑一格。低屋贴配殿，不重盖原瓦。
        for x in (1049,1050):
            fit(x,73,z,hx if z in lines else 'spruce_planks')
            fit(x,74,z,tile)
        fit(1048,74,z,tile)
        fit(1051,74,z,'deepslate_tile_stairs[facing=west]')
        fit(1052,74,z,lip)
        fit(1049,75,z,'polished_deepslate')
        if z==2394:
            fit(1049,76,z,'polished_deepslate_slab')
        fit(1050,75,z,lip)
        if z in lines or z in (2375,2378,2387,2390):
            fit(1052,73,z,'dark_oak_stairs[facing=west,half=top]')
    # 北山贴殿，南山与原门北墙共用。横隔留错口，两短框按向东出入处理。
    for x in (1049,1050):
        for y in range(69,73):
            fit(x,y,2374,BRICK if y<71 else PLASTER)
        for z in (2380,2386):
            fit(x,72,z,hx)
            if (x==1049)==(z==2380):
                fit(x,69,z,'dark_oak_planks')
                for y in (70,71):
                    fit(x,y,z,'spruce_fence')
    # 原三列砖路东移一格补齐巷肩，避东房原阶。门口净空不降。
    for z in range(2374,2395):
        fit(1054,68,z,BRICK)
    # 原巷砖到2390即断。沿用现成脚面，向南收两格宽折回小门。
    for z in range(2391,2398):
        for x in (1052,1053):
            fit(x,68,z,BRICK)
        if z>=2396:
            fit(1051,68,z,BRICK)
    for z in doors:
        fit(1052,72,z,'spruce_trapdoor[half=top,facing=east]')


def xianguan_gate_returns(s):
    """样016-3/016-1。两重门间的折墙，东顺山与丽景轩各自的横院。"""
    put=s.b.set
    def at(x,y,z):
        return s.b.get(x,y,z) or 'air'
    def fit(x,y,z,m):
        if at(x,y,z)=='air':
            put(x,y,z,m)

    def run(x,z,post=False):
        # 既有山柱、散水、梁头和檐下的倒阶优先。
        fit(x,69,z,BRICK)
        fit(x,70,z,'andesite' if post else BRICK)
        for y in (71,72):
            fit(x,y,z,'stripped_spruce_log' if post else PLASTER)
        fit(x,73,z,'dark_oak_planks' if post else 'deepslate_tile_slab')

    # 东横廊尽柱至南房第二根内柱。小框两侧一对木梃，贴南房收一格。
    for z in range(2389,2405):
        if z in (2396,2397):
            put(1047,68,z,'polished_andesite')
            fit(1047,72,z,'dark_oak_log[axis=z]')
            fit(1047,73,z,'deepslate_tile_slab')
        else:
            run(1047,z,z in (2395,2398))
    for z in (2404,2405):
        run(1046,z)

    # 图117东墙小框夹在两条横线之间。北横线伸过南横线，外缘退一格。
    # 只刻画有据的收头，檐面、铺地和向东留行均为推拟，未定用途与扇法。
    for x in range(1048,1052):
        run(x,2394,x==1051)
        if x<=1050:
            run(x,2399,x==1050)
    for z in range(2395,2399):
        for x in range(1048,1051):
            fit(x,68,z,'polished_andesite' if x==1050 else BRICK)
            fit(x,73,z,'deepslate_tile_slab')
        fit(1050,72,z,'dark_oak_log[axis=z]')
    for z in (2395,2398):
        for y in (69,70,71):
            fit(1050,y,z,'andesite' if y==69 else 'stripped_spruce_log')

    # 西墙遇墨池云穿堂借山。图示小口落在现山柱以内，留井旁原路，开口南移。
    run(1003,2392)
    for z in range(2399,2403):
        run(1004,z,z==2402)
    for z in (2403,2404):
        put(1004,68,z,'polished_andesite')
        fit(1004,73,z,'dark_oak_log[axis=z]')
        fit(1004,74,z,'deepslate_tile_slab')

    # 只在已有图117横院地框处调内缘。早稿房位有别，不在其室内另铺院道。
    trim='polished_andesite'
    if all(at(x,68,2321)==trim for x in (1055,1060)):
        for x,edge in ((1055,1054),(1060,1061)):
            for z in (2321,2322):
                put(edge,68,z,trim)
            for z in range(2319,2325):
                put(x,68,z,'smooth_stone')

    # 丽景轩后廊东次间柱西，侧路原来顶住一整格台明。补半踏，避开当心旧阶。
    if at(1005,68,2320)=='smooth_stone' and at(1005,69,2321)==trim:
        fit(1005,69,2320,'polished_andesite_stairs[facing=south]')
    mochi_forecourt158(s)


def mochi_forecourt158(s):
    """样016-3与016-1。井在南檐之外，西另有短石丛。中跨敞通，北过墙门。"""
    b=s.b
    # 两图共有的西团，按明间与井心定位。保留台明南侧一线，石背不抵屋。
    # 低石先伏，西高东开。石数、露高与断续均为表现，不作第二口井。
    palette={'.':'andesite_slab','m':'mossy_cobblestone_slab',
             'a':'andesite','c':'cobblestone','t':'tuff',
             's':'andesite_stairs[facing=south]','w':'cobblestone_stairs[facing=west]',
             'n':'mossy_cobblestone_stairs[facing=north]'}
    for z,row in ((2402,' .ts .m '),(2403,'mttc.w. '),
                  (2404,' na.t   '),(2405,'  .atw .')):
        for x,key in enumerate(row,976):
            if key==' ':
                continue
            b.set(x,69,z,palette[key])
    b.set(978,70,2403,'andesite_slab')
    b.set(979,70,2403,'andesite_stairs[facing=west]')
    # 东团只续井圈北肩和西南尾。井圈、南口阶石、东面看井的缺口均留原位。
    for x,z,stone in ((993,2401,'cobblestone_slab'),(995,2401,'andesite_slab'),
                      (997,2401,'mossy_cobblestone_slab'),(993,2405,'andesite_slab')):
        b.set(x,69,z,stone)

    # 穿堂中央无门。接回南北两道被挖空的檐枋，外挑只在两端托檐。
    hx=FRAME+'[axis=x]'
    for z,eave in ((2393,2392),(2399,2400)):
        b.fill(986,73,z,990,73,z,hx)
        for x,side in ((986,'east'),(990,'west')):
            b.set(x,73,eave,'dark_oak_stairs[half=top,facing='+side+']')
    # 样016-3，穿堂后砖门的木过梁上砌砖，再覆瓦。下半瓦与上砌体间原悬半格。
    for z in (2379,2381):
        b.fill(985,74,z,991,74,z,BRICK)

    # 东梢山墙与侧院界相接。复原墙帽截断的坡瓦，两层下半瓦间不留空气。
    for x in (1001,1003):
        b.set(x,74,2393,SLATE)
    b.fill(1001,74,2394,1002,74,2394,SLATE)
    b.set(1003,74,2394,'spruce_planks')
    # 侧院小口沿用旧位。木枋北搭立柱，南入邻屋檐，阶口不另下柱。
    b.fill(1004,73,2402,1004,73,2405,FRAME+'[axis=z]')
    b.set(1004,74,2402,SLAB)
    # 侧口内至偏阶之间三格原为断草缝，平接砖道。铺法推拟，不挪偏阶。
    b.fill(1001,68,2403,1003,68,2403,BRICK)
    # 门南贴台角，横出原来直撞堂阶高边。用半格踏石接两边台面，门北仍平过。
    b.set(1004,69,2404,'polished_andesite_slab')


def xianguan_small_frames(s):
    """样016-3与016-1。只接已经分院、校过柱网的三处。以实物柱线为界。"""
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    def fold(u,v,side):
        # 扇边贴梃，脚下保留平槛。窄面分色代替细木。
        for y,mat in enumerate(('dark_oak','birch','birch'),70):
            s.put(u,y,v,mat+'_trapdoor[facing='+side+',open=true]')

    # 东顺山。图117明间两侧各有一短框，前后门线又各有细分。
    # 内隔中口上部仍用原来的两道弧角。横披四段只表示地盘上的分格节奏。
    if (all(at(u,70,v)==PALE for u in (68,74,81,87) for v in (-27,-24,-15,-12))
            and all(at(u,70,-34)=='polished_andesite' for u in (68,74,81,87))
            and all(at(u,71,v)==RED for u in (74,81) for v in (-21,-18))):
        for u in (74,81):
            fold(u,-20,'south')
            fold(u,-19,'north')
            s.flat(u,-20,u,-19,'stripped_spruce_log[axis=z]',69)
        for v,face in ((-24,'north'),(-15,'south')):
            s.flat(76,v,79,v,RED+'[axis=x]',73)
            s.flat(76,v,79,v,'birch_trapdoor[facing='+face+',open=true]',74)
        # 后罩较低，口上不再降楣。次间槛上已有木枋，柱缝下出短托至南檐。
        for u in (68,74,81,87):
            s.put(u,74,-33,hz)
            s.put(u,73,-33,'dark_oak_stairs[half=top,facing=north]')
        for u in (74,81):
            for v in (-39,-35):
                s.put(u,75,v,hz)
        for u in (69,73,75,80,82,86):
            s.put(u,74,-33,'spruce_stairs[half=top,facing='+('west' if u in (69,75,82) else 'east')+']')
        for a,b in ((70,72),(76,79),(83,85)):
            s.flat(a,-33,b,-33,'dark_oak_slab[type=top]',74)

    # 丽景轩。图117、118前后廊均在身柱外，南面受墨池云小间所限。
    # 将原南横道外沿落柱，明间西缝借既有墙头合力。过道及原阶不挪。
    if (all(at(u,70,v)==PALE for u in (13,19,26,32) for v in (-29,-20))
            and all(at(u,70,-31)==PALE for u in (13,19,26))
            and all(at(u,71,-18)=='air' for u in (14,26,32))
            and at(19,71,-18)==PLASTER and at(19,73,-18)==hx):
        s.flat(13,-18,16,-18,STONE,69)
        s.put(32,69,-18,'polished_andesite')
        for u in (14,26,32):
            s.put(u,70,-18,PALE)
            s.f(u,71,-18,u,73,-18,RED)
            s.put(u,74,-18,GREEN)
            s.put(u,74,-19,hz)
            s.put(u,73,-19,'dark_oak_stairs[half=top,facing=south]')
        # 相接的小间屋瓦、柱和北墙仍照旧。在瓦顶与本轩檐底之间接一道枋。
        for u in (18,19,20,21,22,23,32):
            if at(u,75,-18)=='air':
                s.put(u,75,-18,hx)
        # 西端顺墨池云原窗梃东让一格，檐枋收至上半格，窗前不落整柱。
        s.flat(13,-18,16,-18,'dark_oak_slab[type=top]',74)
        s.put(14,74,-18,'dark_oak_stairs[half=top,facing=west]')
        for u in (27,28,29,30,31):
            s.put(u,74,-18,hx)
        for u,side in ((13,'east'),(15,'west'),(27,'west'),(31,'east')):
            s.put(u,73,-18,'dark_oak_stairs[half=top,facing='+side+']')
        # 后廊东头在绿荫轩台边，原路从梁下穿过，不在转角补堵路的整柱。
        s.flat(32,-31,32,-30,hz,74)
        s.put(32,73,-30,'dark_oak_stairs[half=top,facing=south]')
        for u in (13,19,26):
            s.put(u,74,-30,hz)
            s.put(u,73,-30,'dark_oak_stairs[half=top,facing=north]')

    # 春好轩。后贴库房向东两口与西檐两间分属不同柱网，保留折廊本来的腿位。
    if (all(at(11,70,v)==PALE for v in (14,20,26))
            and all(at(20,70,v)=='polished_andesite' for v in (8,14,20,26,32))
            and all(at(20,71,v)=='air' for v in (15,16,21,22))):
        # 图118在西侧两间各画三道短笔，图117分格更密。只在上槛示四格。
        for v in (17,23):
            s.put(11,73,v,FRAME)
            for j in (-2,-1,1,2):
                s.put(11,73,v+j,'birch_trapdoor[facing=west,open=true]')
        s.flat(12,14,13,14,hx,73)
        s.flat(11,16,11,18,'stripped_spruce_log[axis=z]',69)
        # 北山东口向北折接墨池云东口。两条横梁补到转角，与库北山齐。
        s.flat(16,6,18,6,hx,74)
        s.flat(18,5,18,7,hz,74)
        s.flat(15,7,17,7,hx,74)
        for u,v,side in ((13,7,'south'),(18,6,'north'),(15,7,'east')):
            s.put(u,73,v,'dark_oak_stairs[half=top,facing='+side+']')
        for v in (15,21):
            fold(20,v,'south')
            fold(20,v+1,'north')
        # 按三道墨线落四段。东檐仍在原折道上方，门外落脚处不动。
        for v in (8,14,20,26,32):
            s.put(21,74,v,hx)
            s.put(21,73,v,'dark_oak_stairs[half=top,facing=west]')
        for v in (9,13,15,19,21,25,27,31):
            s.put(21,74,v,'spruce_stairs[half=top,facing='+('north' if v in (9,15,21,27) else 'south')+']')
        for v in (11,17,23,29):
            s.flat(21,v-1,21,v+1,'dark_oak_slab[type=top]',74)


def shunshan_leaves(s):
    """样016-3与016-1。东顺山殿前后、后罩房南面只在既定明间安扇。"""
    # 仅适用于已按表十落位的三间殿及后房，旧的两屋连台稿无此柱列。
    if not all(s.b.get(s.x+u,70,s.z+v)==PALE for u in (74,81)
               for v in (-27,-24,-15,-12)):
        return
    # 两旁靠柱保留窄边扇，里扇收入室内。后罩门楣比前殿低一格。
    for v,w in ((-15,-16),(-24,-23),(-34,-35)):
        for u,face in ((75,'east'),(80,'west')):
            edge='_trapdoor[facing='+face+',open=true]'
            s.put(u,70,v,WOOD)
            s.f(u,71,v,u,72,v,'dark_oak_fence' if v==-34 else 'mangrove_fence')
            s.put(u,70,w,'spruce'+edge)
            s.f(u,71,w,u,72,w,'birch'+edge)
            if v!=-34:
                s.put(u,73,v,'stripped_mangrove_log[axis=x]')
                s.put(u,73,w,'mangrove'+edge)
            else:
                s.put(u,73,w,FRAME+'[axis=z]')


def shunshan_lodgings(s):
    """图117东西次间的短格不对称。图118后房南北附格，取两边矮台及窗下格，不署住人。"""
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    pane='brown_stained_glass_pane'
    # 西次间南窗下的线横贯一间，屋内深度约为北格的七成。将独案收在通长坐具上。
    s.f(69,70,-17,73,71,-16,'air')
    s.flat(69,-17,73,-16,WOOD,70)
    s.flat(70,-17,72,-16,'gray_carpet',71)
    for u in (69,73):
        s.flat(u,-17,u,-16,'dark_oak_slab',71)
    s.put(70,71,-16,'spruce_slab[type=top]')
    s.put(71,71,-16,'spruce_planks')
    s.put(72,71,-16,'spruce_slab[type=top]')
    s.put(71,72,-16,'white_carpet')
    # 东次间只见北格，贴东山的短线另作收边架，不复制西次间的南格。
    s.f(86,71,-22,86,73,-22,'spruce_trapdoor[facing=west,open=true]')
    s.f(86,70,-21,86,73,-21,FRAME)
    s.flat(86,-23,86,-21,hz,74)
    for a,b in ((69,73),(82,85)):
        s.flat(a,-21,b,-21,hx,74)
        s.flat(a,-23,b,-23,hx,74)
        for x in (a,b):
            s.flat(x,-23,x,-21,hz,74)
            s.put(x,73,-23,'dark_oak_stairs[facing=north,half=top]')
            s.put(x,73,-21,'dark_oak_stairs[facing=south,half=top]')
    # 两柱间后檐透直，前廊见双向枋头。短托以不压门楣和视线为限。
    for v in (-27,-12):
        for u in (68,74,81,87):
            j=1 if v==-27 else -1
            s.put(u,74,v+j,'spruce_stairs[half=top,facing='+('north' if j==1 else 'south')+']')
            s.put(u,75,v+j,hz)
    # 后罩的两端各见南北横墨线与朱线。南面窗下设带腿搁案，北面的小格退在木座上方。
    for a in (69,82):
        s.flat(a,-39,a+4,-39,hx,73)
        s.flat(a,-38,a+4,-38,hx,74)
        s.flat(a,-35,a+4,-35,hx,74)
        for i,side in ((a,'west'),(a+4,'east')):
            s.put(i,72,-39,'stripped_spruce_log')
            s.put(i,73,-38,'spruce_stairs[half=top,facing=north]')
            s.put(i,70,-35,'dark_oak_stairs[facing='+side+',half=top]')
        s.flat(a+1,-39,a+3,-39,pane,72)
        s.put(a+2,72,-39,'stripped_spruce_log')
        s.flat(a+1,-38,a+3,-38,'spruce_slab',70)
        s.flat(a+1,-35,a+3,-35,'spruce_slab[type=top]',70)
        s.put(a+2,71,-35,'white_carpet')
        s.flat(a,-34,a+4,-34,hx,73)
    # 明间北壁保留整堵，浅板隔收山，不设屏座。
    for u in (75,80):
        s.f(u,71,-40,u,72,-40,'stripped_spruce_log')
    s.flat(76,-40,79,-40,'spruce_planks',71)
    for u in (74,81):
        s.put(u,73,-37,'spruce_stairs[facing=north,half=top]')
        s.put(u,73,-36,'spruce_stairs[facing=south,half=top]')
    # 东夹道横门和北侧小口接两房之间的横院，明间的踏跺不改。
    s.flat(88,-31,90,-30,'smooth_stone')
    for v in (-32,-29):
        s.flat(86,v,88,v,hx,72)
        s.put(87,71,v,'stripped_spruce_log')
    for v in (-13,-11):
        s.flat(88,v,90,v,'polished_andesite')
        s.flat(88,v,90,v,hx,72)

def lijing_lodgings(s):
    """图117丽景轩西次间边有三截槅，东次间一长线。后罩及绿荫轩原山墙不动。"""
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    pane='brown_stained_glass_pane'
    # 图117西隔中央另见一段格线，前后都有空段。后端开两格，前端避开坐面留一格。
    s.f(19,70,-27,19,73,-23,'air')
    for v in (-25,-24):
        s.put(19,70,v,WOOD)
        s.f(19,71,v,19,72,v,'dark_oak_fence')
        s.put(19,73,v,hz)
    for v,face in ((-27,'north'),(-26,'south'),(-23,'north')):
        s.put(19,73,v,'spruce_stairs[half=top,facing='+face+']')
    for u in (14,18):
        s.put(u,73,-21,'dark_oak_stairs[half=top,facing=south]')
    s.flat(14,-21,18,-21,hx,74)
    s.flat(14,-22,18,-22,hx,74)
    # 轩东山长格收头。高格用薄扇与搁板示意，保持横院北门和题额原位。
    s.flat(30,-25,30,-23,'spruce_trapdoor[open=true,facing=west]',73)
    s.put(30,72,-27,'spruce_trapdoor[open=true,facing=west]')
    s.flat(27,-21,29,-21,hx,74)
    for u in (13,19,26):
        s.put(u,74,-30,'spruce_stairs[half=top,facing=north]')
    # 接近水院的西廊只收短梁，地面仍供两端进出。
    for v in (-30,-25,-20):
        s.put(11,72,v,'dark_oak_stairs[half=top,facing=west]')
        s.put(12,73,v,hx)

    # 随安室东套。图117上部横隔有分段，下部临东壁有一短框。顶部透格、低台为推拟。
    s.flat(12,-47,15,-47,hx,73)
    for u in (12,15):
        s.put(u,70,-47,WOOD)
        s.f(u,71,-47,u,72,-47,pane)
        s.put(u,73,-47,'stripped_spruce_log')
    s.f(12,70,-46,12,73,-44,'spruce_planks')
    s.f(12,71,-46,12,72,-44,GLASS)
    s.flat(13,-43,15,-43,hx,73)
    s.put(15,70,-43,WOOD)
    s.f(15,71,-43,15,72,-43,'dark_oak_fence')
    s.flat(12,-42,12,-41,WOOD,70)
    s.flat(12,-42,12,-41,'spruce_slab',71)
    s.flat(12,-42,12,-41,hz,73)
    # 书室入套殿处保持 v=-40 的直路。水院朝西的短框平铺收边，背台与窄阶不叠改。
    s.flat(17,-40,18,-40,STONE,69)
    s.flat(17,-39,17,-35,'smooth_stone',69)
    s.flat(19,-38,19,-36,PALE,69)
    for v in (-39,-35):
        s.put(20,71,v,'polished_andesite')
        s.put(20,72,v,'chiseled_stone_bricks')
        s.put(20,73,v,STONE)
    s.flat(20,-38,20,-36,'polished_andesite',73)
    for v in (-38,-36):
        s.put(20,72,v,STONE)
    # 贴水面只取细边和两段套框，不设兽首喷孔。原水位及北过口不变。
    s.flat(18,-34,19,-34,'polished_andesite',71)
    s.put(19,72,-34,pane)
    s.put(19,73,-34,hx)
    s.flat(16,-38,16,-37,hz,73)
    for v in (-39,-36):
        s.put(16,72,v,FRAME)

    # 春好轩背库。东侧两处口前有短线，门扇贴在洞口两侧，不向外占用夹道。
    for v in (15,21):
        s.flat(20,v,20,v+1,STONE,69)
        s.flat(20,v,20,v+1,hz,73)
        for j in (v-1,v+2):
            s.f(19,70,j,19,72,j,'spruce_trapdoor[facing=west,open=true]')
            s.put(19,73,j,hx)
    for v in (11,29):
        s.flat(17,v-1,17,v+1,'spruce_slab[type=top]',73)
        s.put(17,71,v,FRAME)
        for j in (v-1,v+1):
            s.put(17,71,j,'dark_oak_trapdoor[facing=west,open=true]')
    # 库内沿墙搁架原有，不额外分派存物。灯位避开两道东门。
    for v in (18,24):
        s.flat(18,v,20,v,hx,74)
        s.put(18,73,v,'lantern[hanging=true]')

def mochi_beds(s):
    """样016-3。后卷当心月洞、两旁床格，中卷西山座，前卷西窗下有横格。"""
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    # 三组横窗的中线和门心相对。北口仍通随安室，在台明外补一级。
    s.flat(7,-18,9,-18,'stone_brick_stairs[facing=south]',69)
    s.flat(7,-20,9,-19,'polished_andesite')
    for v in (-17,-3):
        j=v+1
        for u,side in ((6,'east'),(10,'west')):
            s.put(u,70,v,WOOD)
            s.f(u,71,v,u,73,v,'mangrove_fence')
            s.put(u,70,j,WOOD)
            s.f(u,71,j,u,73,j,'spruce_trapdoor[facing='+side+',open=true]')
            s.flat(u,v,u,j,hz,74)
        for a,b in ((0,4),(12,16)):
            s.flat(a,v,b,v,hx,73)
            s.flat(a,v,b,v,'brown_stained_glass_pane',74)
        s.flat(7,v,9,v,hx,74)
        s.flat(7,v,9,v,'smooth_stone',69)
    # 北两床南面不加帷幕。月门两边各有一窄格，图117在进深中段另有分线。
    for q in (-1,1):
        x=8+6*q
        u=x-3*q
        for i in (x+2*q,x-2*q):
            s.f(i,72,-16,i,73,-16,'stripped_spruce_log')
        s.flat(x-2,-16,x+2,-16,hx,74)
        s.flat(x-2,-14,x+2,-14,hx,74)
        for i in (x-2,x+2):
            s.flat(i,-16,i,-14,hz,74)
        s.put(u,71,-15,'spruce_planks')
        s.f(u,72,-15,u,73,-15,'brown_stained_glass_pane')
        s.flat(u,-16,u,-14,hz,74)
        s.put(x,71,-15,'light_blue_carpet')
        s.put(x+q,71,-15,'white_carpet')
        # 东小间的直路沿东床南缘经过，脚踏只放在西床前。
        if q<0:s.flat(x-1,-13,x,-13,'spruce_slab',70)
        s.flat(x,-12,x,-11,hz,75)
        s.put(x,74,-12,'lantern[hanging=true]')
    # 西山座的两端折向东，按图117三折轮廓作短屏。用材、坐褥和几案均推拟。
    for v,k in ((-8,1),(-4,-1)):
        s.f(1,71,v,1,73,v,'stripped_mangrove_log')
        s.f(2,71,v,2,72,v,'mangrove_fence')
        s.put(2,73,v,'dark_oak_slab')
        s.flat(0,v,1,v,hx,74)
        s.put(1,71,v+k,'dark_oak_slab')
        s.put(3,71,v+k,'spruce_slab[type=top]')
    s.flat(0,-7,0,-5,hz,74)
    s.flat(1,-7,1,-5,WOOD,71)
    s.flat(1,-7,1,-5,'stripped_mangrove_log[axis=z]',72)
    s.flat(2,-7,2,-5,'yellow_carpet',71)
    for v in (-7,-5):
        s.put(2,71,v,'dark_oak_stairs[facing=west,half=bottom]')
    s.flat(3,-6,4,-6,'light_gray_carpet',71)
    s.flat(2,-2,2,4,hz,75)
    s.flat(14,-2,14,4,hz,75)
    for u in (2,14):
        s.put(u,74,1,'chain')
        s.put(u,73,1,'lantern[hanging=true]')
    # 前卷西侧南窗里的一条短格，留北面和明间通路。
    s.flat(0,3,4,4,WOOD,70)
    s.flat(1,3,3,4,'cyan_carpet',71)
    for u in (0,4):
        s.flat(u,3,u,4,'dark_oak_slab',71)
    s.flat(1,2,3,2,'spruce_slab',70)
    for u in (-1,5,11,17):
        s.flat(u,-17,u,5,hz,75)
    for v in (-10,-3,5):
        s.flat(0,v,16,v,hx,75)

def xianguan_side_returns(s):
    """样016-3、016-1。两座后罩各从本图，春好轩北山与背库头一隔错开。"""
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    trim='polished_andesite'
    # 东顺山殿横院。图117两长框内缘近明间两侧柱线。
    # 图118省去两框，仍嵌在原地面，不起池壁。四列中道照旧通向南北两阶。
    for u in (69,80):
        s.flat(u,-32,u+6,-29,trim)
        s.flat(u+1,-31,u+5,-30,BRICK)
    s.flat(86,-31,86,-30,STONE)
    # 横院东墙小门向东出。西头实墙与后檐西口错位。门上短枋不侵入扇叶与夹道。
    for u in (86,88):
        s.flat(u,-32,u,-29,hz,72)
        for v,side in ((-32,'north'),(-29,'south')):
            s.put(u,71,v,'dark_oak_stairs[half=top,facing='+side+']')
    s.flat(87,-31,87,-30,'stripped_spruce_log[axis=z]',68)
    s.flat(89,-12,89,-12,'stripped_spruce_log[axis=x]',68)
    # 夹道北端小格，两边沿墙收边，南缘落在两根原木梃间。
    s.put(89,68,-37,trim)
    s.flat(88,-40,90,-40,hx,72)
    for u in (88,90):
        s.f(u,69,-39,u,71,-38,PLASTER)
        s.flat(u,-39,u,-38,BRICK,69)
        s.flat(u,-39,u,-38,hz,72)
    # 丽景轩后罩。图117两次间北边各一段短线，约占进深三分之一。
    # 在既有矮座上收浅龛，木框和顶板为推拟，不以改样题记分派寝处。
    for u in (17,26):
        s.flat(u,-45,u+2,-45,hx,74)
        s.flat(u,-46,u+2,-46,'spruce_slab[type=top]',74)
        for x,side in ((u,'west'),(u+2,'east')):
            s.put(x,73,-46,'stripped_spruce_log')
            s.put(x,73,-45,'dark_oak_stairs[half=top,facing='+side+']')
        s.put(u+1,73,-46,'spruce_trapdoor[facing=south,open=true]')
    # 春好轩。北山偏东的门接窄廊，西半有格。背库北山至轩北山据图收为三格。
    # 保留西面通院的旧门及南侧砖门墙。两间之间的弧罩相应北收一格。
    s.f(11,70,11,15,75,14,'air')
    s.flat(10,11,15,14,trim,69)
    s.flat(10,12,10,14,STONE,69)
    s.flat(12,12,15,14,'spruce_planks',69)
    for v in (11,19):
        s.put(11,70,v,PALE)
        s.f(11,71,v,11,73,v,RED)
        s.flat(11,v,15,v,hx,74)
        s.flat(11,v,15,v,hx,75)
    s.flat(12,11,13,11,'stripped_spruce_log[axis=x]',70)
    s.f(12,71,11,13,72,11,GLASS)
    s.flat(12,11,13,11,hx,73)
    s.flat(14,11,15,11,'stripped_spruce_log[axis=x]',69)
    for u,face in ((14,'east'),(15,'west')):
        side='west' if u==14 else 'east'
        s.put(u,73,11,'dark_oak_stairs[half=top,facing='+side+']')
        s.put(u,70,11,'dark_oak_trapdoor[open=true,facing='+face+']')
        s.f(u,71,11,u,72,11,'birch_trapdoor[open=true,facing='+face+']')
    # 西檐加长处作槛窗。原有门和南间木案不动。
    for v in (12,13,14,20):
        s.put(11,70,v,WOOD)
        s.f(11,71,v,11,72,v,FRAME if v==13 else GLASS)
        s.put(11,73,v,FRAME if v==13 else 'birch_trapdoor[facing=west,open=true]')
    s.flat(11,11,11,20,hz,74)
    s.flat(11,11,11,20,hz,75)
    s.f(12,70,20,15,75,20,'air')
    s.put(15,70,20,WOOD)
    s.put(15,71,20,'spruce_slab')
    for u,side in ((12,'west'),(15,'east')):
        s.put(u,70,19,'dark_oak_stairs[facing='+side+']')
        s.f(u,71,19,u,72,19,'brown_stained_glass_pane')
        s.put(u,73,19,hx)
        s.put(u+(1 if u==12 else -1),73,19,'dark_oak_stairs[half=top,facing='+side+']')
    # 卷棚延续原举架。接廊在山面前一跨收柱。库檐、共墙和东侧夹道沿用。
    for u in range(10,16):
        d=min(u-10,16-u)
        s.flat(u,10,u,14,SLATE if d%2 else SLAB,76+d//2)
        if d>=2:
            s.flat(u,11,u,14,hz if d==2 else 'spruce_slab[type=top]',76)
        if u==10:
            s.flat(u,10,u,14,hz,75)
    s.flat(14,10,14,14,SLATE,77)
    s.flat(11,10,15,10,hx,75)
    s.flat(12,10,14,10,hx,76)
    s.put(13,70,10,PALE)
    s.f(13,71,10,13,73,10,RED)
    s.flat(13,10,15,10,hx,74)
    s.flat(14,9,15,10,hz,74)
    s.put(13,73,9,'dark_oak_stairs[half=top,facing=south]')
    # 墨线三道横隔，首道在轩北山以南。以门枋、贴墙板与嵌地槛示分段。
    # 图中未注隔扇开合，保留原双列可走口。不开库至轩的后门。
    for v in (14,20,26):
        s.flat(18,v,19,v,'stripped_dark_oak_log[axis=x]',69)
        s.put(17,73,v,hx)
        for u,side in ((18,'west'),(19,'east')):
            s.put(u,73,v,'dark_oak_stairs[half=top,facing='+side+']')


def xianguan_rear_bays(s):
    '''东顺山与丽景轩后罩的当心门线不同。只改明间框口，不移动外廊、匾和水法。'''
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    cross='stripped_dark_oak_log[axis=x]'
    # 图117东后罩南檐短框占明间大部，不沿用两格实槛墙。两边扇侧收，正中过口保持。
    for u,face in ((75,'east'),(80,'west')):
        s.put(u,70,-34,'dark_oak_trapdoor[open=true,facing='+face+']')
        s.f(u,71,-34,u,72,-34,'birch_trapdoor[open=true,facing='+face+']')
        s.put(u,73,-34,hx)
    s.flat(75,-34,80,-34,cross,69)
    # 朱改两侧各一横短格。南格与现有窗下坐具接齐，过口只加平槛，不另立门墙。
    for u in (74,81):
        s.flat(u,-37,u,-36,'stripped_dark_oak_log[axis=z]',69)
    for u in (69,73,82,86):
        s.put(u,71,-35,'dark_oak_slab')
    # 丽景轩后罩，南北框均在两次间之间，仅取当中两格。北扇向内收，不占北阶。
    for v in (-42,-47):
        s.flat(22,v,23,v,cross,69)
        for u in (21,24):
            s.f(u,71,v,u,72,v,'stripped_spruce_log')
    for u,face in ((21,'east'),(24,'west')):
        edge='_trapdoor[open=true,facing='+face+']'
        s.put(u,70,-46,'dark_oak'+edge)
        s.f(u,71,-46,u,72,-46,'birch'+edge)
        s.flat(u,-46,u,-45,hz,73)
    # 墨池云后卷东小间。图117隔墙西向贴口，北格与门平列，口上加枋，门沿短线收边。
    for u in (17,18):
        s.flat(u,-15,u,-12,hz,74)
        s.f(u,70,-12,u,73,-12,FRAME)
        s.f(u,70,-15,u,73,-15,FRAME)
        s.flat(u,-14,u,-13,'stripped_dark_oak_log[axis=z]',69)
    for v,side in ((-14,'north'),(-13,'south')):
        s.put(18,73,v,'spruce_stairs[half=top,facing='+side+']')


def mochi_passage(s):
    """图117、118。南穿堂连续五间。中间敞过，西梢朝南一小格，东梢南檐有短口。"""
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    pane='brown_stained_glass_pane'
    post='stripped_spruce_log'
    # 侧院墙止于穿堂的北檐，原山墙转角向内多伸了一格。
    s.flat(22,41,22,42,BRICK,69)
    s.f(22,70,42,22,73,42,'air')
    s.put(22,70,41,BRICK)
    s.f(22,71,41,22,72,41,GLASS)
    s.put(22,73,41,hx)
    s.put(22,74,42,SLAB)
    s.put(22,75,42,SLAB)
    # 东梢有南口，西向内门偏南。短口照门扇转译，不能据此分派每间职掌。
    s.f(19,70,47,20,72,47,'air')
    s.flat(19,47,20,47,STONE,69)
    s.flat(19,49,20,49,'stone_brick_stairs[facing=north]',69)
    s.flat(19,50,20,53,BRICK)
    for u,side in ((18,'east'),(21,'west')):
        s.put(u,70,47,WOOD)
        s.f(u,71,47,u,72,47,post)
        s.put(u,70,46,WOOD)
        s.f(u,71,46,u,72,46,'spruce_trapdoor[facing='+side+',open=true]')
        s.flat(u,46,u,47,hz,73)
    s.put(22,70,47,BRICK)
    s.f(22,71,47,22,72,47,GLASS)
    s.put(20,73,47,hx)
    # 图117、118南穿堂，旧八格中跨过宽。保留原砖门、井和穿堂轴，身柱各收一格。
    for v in (41,47):
        for i,u in ((4,5),(12,11)):
            s.put(i,70,v,BRICK)
            s.put(i,71,v,GLASS)
            s.put(i,72,v,'spruce_planks')
            s.put(i,73,v,hx)
            s.put(u,70,v,'andesite')
            s.f(u,71,v,u,72,v,post)
            s.put(u,73,v,hx)
            # 明间无扇，两面梁底平收，南望北轴视线从下方过。
            w=v+(-1 if v==41 else 1)
            s.put(i,73,w,'dark_oak_stairs[half=top,facing='+('east' if i==4 else 'west')+']')
            s.put(u,73,w,'spruce_planks')
        s.flat(5,v,11,v,SLATE,74)
    # 两道内侧短隔同柱线。明间前后无门，旧东梢、西梢仍由各自偏口进出。
    for u in (-1,5,11,17):
        gap=44 if u in (11,17) else 43
        s.flat(u,41,u,47,hz,73)
        for v in range(42,47):
            if v in (gap,gap+1) or (u==11 and v==46):
                s.put(u,69,v,STONE)
            elif v in (gap-1,gap+2):
                s.f(u,70,v,u,72,v,post)
            else:
                s.put(u,70,v,WOOD)
                s.f(u,71,v,u,72,v,pane if u in (5,11) else PLASTER)
    s.flat(6,40,10,48,STONE,69)
    for u in (5,11):
        s.flat(u,41,u,47,BRICK,69)
    for u,v in ((5,43),(11,44)):
        s.flat(u,v,u,v+1,'stripped_dark_oak_log[axis=z]',69)
    # 图117西梢临南檐有窄横格。图118东两间北侧有分格，借矮台与搁案表现。
    s.flat(-6,46,-3,46,WOOD,70)
    s.flat(-5,46,-4,46,'gray_carpet',71)
    for u in (-6,-3):s.put(u,71,46,'spruce_slab')
    s.flat(-5,45,-4,45,'spruce_slab',70)
    # 图118东次间北格约占本室进深三分之一，取二格。横道留在其南。
    s.flat(12,42,16,43,WOOD,70)
    s.flat(13,42,15,43,'light_gray_carpet',71)
    for u in (12,16):
        s.flat(u,42,u,43,'spruce_slab',71)
    for a in (0,18):
        s.flat(a,42,a+3,42,'spruce_slab[type=top]',71)
        for u in (a,a+3):
            s.put(u,70,42,FRAME)
            s.put(u,71,42,'spruce_planks')
        s.put(a+2,72,42,'dark_oak_slab')
    # 搁架不挡东口。值候坐具按两侧隔间示意，不指认住用者。
    s.flat(22,43,22,45,hz,73)
    s.put(22,70,44,WOOD)
    s.put(22,71,44,'spruce_slab')
    for u in (-4,1,14,20):
        s.flat(u,43,u,45,hz,74)
        s.put(u,73,44,'lantern[hanging=true]')
    for v in (27,29):
        s.flat(5,v,11,v,hx,73)
        for u in (5,11):
            s.put(u,72,v,'chiseled_stone_bricks')
    s.flat(6,27,10,29,'polished_andesite')


def xianguan_joinery181(s):
    """东路正殿与垂花门。样016-3定位，图152至154参照分格，收扇、过梁和瓦口为推拟。"""
    b=s.b
    put=b.set
    # 两梢槛窗保留上下屉与中梃，原一整格实枋缩成通光的细棂。
    # 中三间各四节，仍向内收。两节下缘顺进深，格心与上亮分层。
    for x in (1010,1011,1013,1014,1036,1037,1039,1040):
        put(x,73,2350,'dark_oak_fence')
    for x in (1016,1021,1023,1027,1029,1034):
        for z in (2349,2350):
            put(x,71,z,'stripped_spruce_log[axis=z]')
            put(x,72,z,'dark_oak_fence')

    # 后明间门扇从槛上接到廊内既有扇边，仍收在两边。两梢短线收木梃，不安扇。
    for k in (-1,1):
        x=1025+k
        for y in range(70,75):
            put(x,y,2340,b.get(x,y,2339))
        for y in (72,73,74):
            put(x+k,y,2340,'stripped_spruce_log')
        for mid in (1012,1038):
            for y in range(71,75):
                put(mid+2*k,y,2340,'stripped_spruce_log')
            side='west' if k<0 else 'east'
            put(mid+k,74,2340,'dark_oak_stairs[half=top,facing='+side+']')
    for mid in (1012,1038):
        put(mid,74,2340,'dark_oak_slab[type=top]')

    # 两横廊尽间在转弯前接足短枋，避原灯和横穿净空。
    for start in (1007,1042):
        for x in range(start,start+3):
            put(x,74,2386,'dark_oak_log[axis=x]')
        for x,side in ((start,'west'),(start+2,'east')):
            put(x,73,2386,'dark_oak_stairs[half=top,facing='+side+']')

    # 瓦面交接，只合下半瓦之上紧叠一层瓦的半格缝。孤檐仍用原薄片。
    def bed(x,y,z):
        if b.get(x,y,z)=='deepslate_tile_slab' and b.get(x,y+1,z) in ('deepslate_tile_slab','deepslate_tiles','polished_deepslate'):
            put(x,y,z,'deepslate_tiles')
    for x in (1007,1044):
        for z in (2385,2386):
            bed(x,75,z)
    for x in (1018,1019,1031,1032):
        for z in (2383,2389):
            bed(x,75,z)
    for x in range(1022,1029):
        for z in (2385,2387):
            bed(x,76,z)
    for z in range(2374,2387):
        bed(1003,74,z)
    bed(1003,75,2375)
    for x in (1005,1046):
        bed(x,75,2350)
    for x in (*range(1005,1009),*range(1042,1047)):
        bed(x,75,2354)
    for x in (1008,1042):
        bed(x,76,2352)
    for x in (1013,1037):
        for z in (2354,2355):
            bed(x,75,z)


def xianguan_axis(s):
    """长春仙馆两门、抄手游廊及前殿门窗。样016-3、016-1，绢本取早期外观参照。"""
    # 以正殿中心为零，北为负。门心、台阶和题额均留在原位。
    def at(u,h,v,m):
        s.put(45+u,h,v-7,m)

    def fill(u,h,v,U,H,V,m):
        s.f(45+u,h,v-7,45+U,H,V-7,m)

    def wing(u,v,face,woods):
        for h,wood in enumerate(woods,70):
            at(u,h,v,wood+'_trapdoor[open=true,facing='+face+']')

    bar=FRAME+'[axis=x]'
    rib=FRAME+'[axis=z]'
    sill='stripped_dark_oak_log[axis=x]'
    st='stripped_spruce_log'
    # 宫门两次间在明间门线同处落槛。绢本两侧为有格的亮窗，下有槛墙。
    # 门分节用样016-3，门心、裙板分层用早画意，未将色样当作道光实录。
    fill(-5,74,63,5,74,63,bar)
    fill(-1,73,63,1,73,63,bar)
    fill(-1,69,63,1,69,63,sill)
    fill(-1,69,38,1,69,38,sill)
    fill(-1,69,44,1,69,44,sill)
    for q in (-1,1):
        side='east' if q<0 else 'west'
        fill(2*q,70,63,2*q,73,63,FRAME)
        fill(3*q,70,63,5*q,70,63,BRICK)
        fill(3*q,71,63,5*q,73,63,GLASS)
        fill(4*q,71,63,4*q,73,63,st)
        for j in (3,5):
            at(j*q,72,63,'dark_oak_fence')
        for v in (63,64):
            wing(q,v,side,('dark_oak','spruce','birch'))
        # 垂花门南两扇、北四扇，原明间不减净空。门角折回廊后皮，保留横过的口。
        for v in (38,39):
            wing(q,v,side,('dark_oak','spruce','birch','oak'))
        wing(q,44,side,('dark_oak','spruce','spruce','dark_oak'))
        for v in (38,44):
            at(q*2,70,v,PALE)
            fill(q*2,71,v,q*2,73,v,RED)
            fill(q*3,70,v,q*4,70,v,BRICK)
            fill(q*3,71,v,q*4,72,v,PLASTER)
            fill(q*3,73,v,q*4,73,v,bar)
        # 旧短板堵在廊中，外侧反可随处穿行。墨线与早画同示背面收墙、庭中看柱。
        fill(q*5,70,41,q*8,73,41,'air')
        # 转角为收头短跨。两边各以四间接到纵廊内柱，转角两柱之间保留南北方向行路。
        inner=3 if q<0 else 4
        u=q*(inner+6)
        fill(u,70,39,u,73,39,'air')
        fill(u,73,40,u,74,42,'air')
        end=q*(inner+18)
        fill(q*3,70,43,end,70,43,BRICK)
        fill(q*3,71,43,end,73,43,PLASTER)
        for j in (inner,inner+4,inner+8,inner+12,inner+16,inner+18):
            u=q*j
            for v in (39,43):
                at(u,70,v,PALE)
                fill(u,71,v,u,72,v,RED)
                at(u,73,v,GREEN)
            fill(u,74,40,u,74,42,rib)
            at(u,73,40,'dark_oak_stairs[facing=north,half=top]')
            at(u,73,42,'dark_oak_stairs[facing=south,half=top]')
        # 仅随柱调原灯，不增设照明。
        at(q*(inner+8),73,41,'lantern[hanging=true]')
        # 前殿两梢槛窗分上下屉。三处四扇门折向内，内外均可见上槛与槛边。
        fill(11*q,71,5,15*q,71,5,sill)
        fill(11*q,73,5,15*q,73,5,bar)
        fill(13*q,72,5,13*q,74,5,st)
        for i in (2,4,9):
            fill(i*q,75,4,i*q,75,5,rib)
        # 殿内后偏柱列及次间分窗。图154后槛窗中缝取近半间，不把中央过道认作落地罩。
        fill(7*q,72,-5,7*q,74,-5,st)
        fill(4*q,71,-5,9*q,71,-5,sill)
        at(q*2,74,-5,'dark_oak_stairs[facing='+('west' if q<0 else 'east')+',half=top]')
        # 两梢后口在图154仅作开口，保留空处，槛内不添门扇。
        fill(12*q,69,-5,14*q,69,-5,sill)
        for v,face in ((0,'south'),(2,'north')):
            wing(q*10,v,face,('dark_oak','spruce','birch','oak'))
        fill(q*10,69,0,q*10,69,2,'stripped_dark_oak_log[axis=z]')
    # 正殿北扇在后廊一侧合于两旁，保持中轴畅通。
    for q in (-1,1):
        wing(q,-6,'east' if q<0 else 'west',('dark_oak','spruce','birch','oak'))
        at(q,74,-6,'dark_oak_stairs[half=top,facing='+('west' if q<0 else 'east')+']')
    fill(-2,75,-6,2,75,-6,bar)
    # 样016-1西端廊墙直抵院界。西转柱外最后一格接现有墙脚，北侧漏窗仍透空。
    fill(-22,69,43,-22,70,43,BRICK)
    fill(-22,71,43,-22,73,43,PLASTER)


def lijing_south_return(s):
    """图117、118。墨池云后卷东小间借西山，东侧留廊，丽景轩南阶落在前门外。
    原格网两路间距偏紧，保留画额、南北门和春好轩北口，前阶仍向东错一格半。
    """
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    trim='polished_andesite'
    # 后卷东小间在两图均隔廊与丽景轩错开。用后卷东墙作本间西界，免在门内再套一道山墙。
    # 西门原两格，北端横格距北墙三格，原北房脚不退。南面略过后卷南线。
    s.f(18,70,-18,23,73,-9,'air')
    s.flat(18,-18,22,-9,BRICK,69)
    s.flat(18,-17,21,-10,'spruce_planks',69)
    for v in (-18,-9):
        s.flat(18,v,22,v,BRICK,70)
        s.f(18,71,v,22,72,v,PLASTER)
        s.flat(17,v,22,v,hx,73)
    s.flat(22,-17,22,-10,BRICK,70)
    s.f(22,71,-17,22,72,-10,PLASTER)
    s.flat(22,-17,22,-10,hz,73)
    for u,v in ((18,-18),(22,-18),(22,-13),(22,-9)):
        s.put(u,70,v,PALE)
        s.f(u,71,v,u,73,v,FRAME)
    # 旧的双层槛只在西口留第一道。东面长实线不安门。内横格及北端低座不定用途。
    s.flat(18,-15,21,-15,hx,73)
    for u in (18,19):
        s.put(u,70,-15,WOOD)
        s.f(u,71,-15,u,72,-15,'brown_stained_glass_pane')
    for u,v in ((20,-15),(18,-12)):
        s.f(u,70,v,u,73,v,FRAME)
    for v,side in ((-14,'north'),(-13,'south')):
        s.put(18,73,v,'spruce_stairs[half=top,facing='+side+']')
        s.put(18,69,v,'stripped_dark_oak_log[axis=z]')
    s.flat(18,-17,21,-17,WOOD,70)
    s.flat(19,-17,21,-17,'gray_carpet',71)
    s.put(18,71,-17,'spruce_slab')
    # 北格收口偏东，敞口不设高槛。木枋下悬原有照明。
    s.flat(19,-16,21,-16,hx,74)
    s.put(21,73,-16,'lantern[hanging=true]')
    s.flat(18,-9,22,-9,SLATE,74)
    s.flat(19,-10,22,-10,SLAB,75)
    s.flat(18,-14,22,-14,SLAB,76)
    s.flat(22,-17,22,-10,hz,74)

    # 图117丽景轩西廊过前轩向南续三段，再折西接墨池云。北头与原柱共枋。
    # 本处两院间距被压缩，落在小间东与仙馆西山之间。留直行与西折两个方向。
    s.f(23,69,-17,25,73,-4,'air')
    # 小间南界没有外口，撤去三格朝封墙的正阶，西角留一级侧踏接散水。
    s.flat(19,-8,21,-8,'air',69)
    s.flat(19,-8,21,-8,BRICK,68)
    s.put(19,69,-8,'stone_brick_stairs[facing=west]')
    s.flat(23,-17,25,-4,BRICK,68)
    s.flat(24,-17,24,-4,STONE,68)
    s.flat(26,-17,26,-4,trim,68)
    s.flat(26,-17,26,-4,'air',69)
    for v in (-13,-7):
        s.put(26,69,v,trim)
        s.put(26,70,v,PALE)
        s.f(26,71,v,26,73,v,RED)
    s.flat(23,-17,24,-4,SLATE,75)
    s.flat(23,-17,23,-4,'spruce_slab[type=top]',74)
    for v in (-18,-13,-7,-3):
        s.flat(23,v,25 if v==-18 else 26,v,hx,74)
        for u,face in ((23,'west'),(25,'east')):
            s.put(u,73,v,'dark_oak_stairs[half=top,facing='+face+']')
    s.flat(23,-3,26,-3,'stone_brick_stairs[facing=south]',69)
    s.flat(23,-2,25,-2,STONE,69)
    # 图117、118团线须见于明间。撤东次窗下直跑，直踏两列、东肩一列，西侧靠小间端墙。
    s.flat(27,-18,31,-18,trim,69)
    s.f(23,70,-18,25,72,-18,'air')
    s.flat(23,-18,24,-18,'polished_andesite_stairs[facing=north]',69)
    s.put(25,69,-18,'andesite_stairs[facing=west]')
    s.flat(23,-19,25,-19,STONE,69)
    # 曲尺口内，靠春好轩北山东头的短框与西半格窗同列。两边薄扇贴梃，仍留两列脚位。
    s.flat(14,14,15,14,'stripped_spruce_log[axis=x]',69)
    for u,face in ((14,'east'),(15,'west')):
        s.put(u,73,14,'dark_oak_stairs[half=top,facing='+('west' if u==14 else 'east')+']')
        s.put(u,70,14,'dark_oak_trapdoor[open=true,facing='+face+']')
        s.f(u,71,14,u,72,14,'birch_trapdoor[open=true,facing='+face+']')


def suian_waterside_finish(s):
    """长春仙馆样016-3、016-1。水院侧窗与含碧堂前廊山墙，后廊仍通。"""
    # 套殿东侧原有三根落地木柱，以北间现有石脚为准。交接处后罩的两根柱不动。
    for v in (-43,-39,-36):
        s.put(16,70,v,PALE)
    # 东壁有窗点，不能据以认作真门。上格见光，下留原游线，不移柱和挑扇。
    # 下横枋用半格贴顶。原来两格宽的观水处净高不小于两格半。
    for v in (-38,-37):
        s.put(16,72,v,'dark_oak_slab[type=top]')
        s.put(16,73,v,GLASS)
        s.put(16,74,v,FRAME+'[axis=z]')
    # 南墙短框在槽端之后，仍不通行。框口两边沿墙薄收，石下槛与槽水均保留。
    for u,face in ((18,'east'),(19,'west')):
        s.put(u,73,-35,'dark_oak_slab')
        s.put(u,72,-35,'spruce_trapdoor[open=true,facing='+face+']')
    # 含碧堂两山双线过前檐内柱直收外柱，北侧保留通廊，东山另有斜口。
    # 南廊两端各补一格至旧过梁。原瓦下半格透空，封在山墙线上，不加高屋顶。
    for u in (-44,-12):
        s.put(u,70,49,BRICK)
        s.f(u,71,49,u,74,49,PLASTER)
        s.put(u,76,49,SLATE)


def changchun(s):
    # 长春仙馆的水岛。样016-3 由西至东四路，南墙随院落错开。
    s.land(-95,-49,89,53)
    s.land(-84,-62,-22,-45)
    s.land(22,-43,89,63)
    s.flat(-93,55,96,58,'gravel')
    s.flat(43,-48,47,73,STONE)
    s.flat(-93,-13,88,-10,BRICK)
    # 藤影花丛，重檐方亭、凭流六角亭
    s.room(-90,9,65,9,11,'e','service','gable',eave=1)
    s.room(-67,44,27,9,5,'n','study','gable',furniture=False)
    s.room(-68,-15,31,11,5,'s','garden','juan',furniture=False)
    s.room(-68,-26,21,9,3,'n','garden','juan',furniture=False,eave=1)
    s.f(-70,70,-22,-66,74,-20,'air')
    s.walk(-48,-39,-48,44,3)
    s.wall(-83,-35,-49,-35,(-67,))
    s.flat(-69,-49,-65,51,BRICK)
    xianguan_north_pair(s)
    for i in (-80,-57):
        for j in (1,23):
            s.tree(i,j,79+j-i,True,7)
    # 含碧堂、林虚桂静、后殿。
    s.flat(-30,-52,-26,50,STONE)
    s.walk(-8,-51,-8,43,3)
    for z,name in [(44,'含碧堂'),(-13,'林虛桂靜'),(-52,None)]:
        if z==-52:
            s.room(-28,z+1,33,11,5,'s','garden','juan',h=7,furniture=False)
        else:
            s.room(-28,z,33,13,5,'s','garden','juan',h=7,furniture=False)
        if name: plaque(s,-28,75,z+8,name)
        xiguan_five(s,z)
    xiguan_side_houses(s)
    xiguan_behind_hall(s)
    for x,z in [(-40,31),(-17,10),(-33,-33),(-21,-28)]:
        s.tree(x,z,x+z,True,7)
    # 墨池云，三卷勾连搭，西侧设座，后卷圆光门，两侧坐床。
    # 样016-3院墙抵春好轩南山，止于后库。
    s.wall(-8,28,15,28,(8,))
    # 墨池云南侧砖门，砖柱承木过梁。无朱漆门柱、绿枋。
    for u in (5,11):
        s.f(u,69,27,u,72,29,BRICK)
        s.flat(u,27,u,29,'polished_andesite',69)
    s.flat(5,27,11,29,'dark_oak_log[axis=x]',73)
    s.flat(4,28,12,28,BRICK,74)
    s.flat(5,27,11,29,BRICK,75)
    # 样016-3，墨池云院南是五间穿堂，原中缝无门扇。
    s.room(8,44,31,7,5,'s','service','gable',h=5,furniture=False,eave=1)
    s.f(6,70,41,10,73,47,'air')
    s.flat(6,41,10,47,FRAME,74)
    s.flat(7,-47,10,51,BRICK)
    # 样016-1，随安室在丽景轩西北。向西七格、向南三格，西山与旧廊共线。
    from copy import copy
    west=copy(s)
    west.x,west.z=s.x-7,s.z+3
    suian(west)
    suian_suite(s)
    for j in (-13,-6,1):
        roof(s,8,j,9,4,76,1,False)
    s.flat(-2,-17,18,5,STONE,69)
    for x in (-1,17):
        s.f(x,70,-17,x,75,5,PLASTER)
        for z in (-17,-10,-3,5):
            s.f(x,70,z,x,75,z,RED)
    for z in (-17,-10,-3,5):
        screen(s,8,z,8,5,gaps=(0,))
    for z in (-17,5):
        s.flat(6,z,10,z,WOOD,75)
    s.f(6,70,-10,10,74,-10,'air')
    for i in (-2,2):
        s.put(8+i,70,-10,FRAME)
        s.put(8+i,74,-10,FRAME)
        # 图 117 北室两梢各一床，贴北墙，占进深约半。
        # 端间与明间交界有分格短线，按矮柜处理，向春好轩留通道。
        q=i//2
        a=8+q*6
        s.flat(a-2,-16,a+2,-14,WOOD,70)
        s.flat(a-2,-16,a+2,-14,'light_blue_carpet',71)
        s.flat(a+2*q,-16,a+2*q,-14,'birch_slab',71)
        s.flat(a-2,-16,a+2,-16,'dark_oak_slab',71)
        s.flat(a-q,-15,a+q,-15,'blue_carpet',71)
        s.flat(a-3*q,-16,a-3*q,-14,WOOD,70)
        s.put(a-3*q,71,-16,'spruce_slab[type=top]')
        s.put(a-3*q,71,-14,'spruce_slab[type=top]')
        for v in (-16,-14):
            s.put(a-3*q,72,v,'dark_oak_fence')
            s.f(a-3*q,73,v,a-3*q,74,v,FRAME)
        s.flat(a-3*q,-16,a-3*q,-14,FRAME,75)
    # 只在 island_rooms 中放一座朝东的坐席，避免旧坐床和横木重叠。
    s.f(4,70,5,16,74,5,'air')
    for i in (5,11):
        s.f(i,70,5,i,75,5,RED)
    s.b.plaque(s.x+8,75,s.z-16,'墨池雲')
    stair(s,8,6,2,1,1)
    # 四间套殿与主屋在 suian 内统一放样。
    # 图118题签分属两地。此为墨池云后卷东小间，春好轩在前庭的东厢。
    s.room(21,-14,7,9,1,'s','study','juan',h=5,furniture=False,eave=1)
    s.f(17,70,-14,19,73,-13,'air')
    s.flat(17,-14,19,-13,FRAME,74)
    # 图117北边封合，西壁有门。与丽景轩南阶间留出东西通行的一线。
    s.f(19,70,-18,23,72,-18,PLASTER)
    s.flat(19,-18,23,-18,BRICK,70)
    s.flat(19,-18,23,-18,'dark_oak_log[axis=x]',73)
    s.flat(19,-10,23,-10,'dark_oak_log[axis=x]',73)
    # 样016-3后卷东小间。西门接后卷，北端设横格，南段留折入的空地。
    for u in (19,23):
        s.f(u,70,-15,u,73,-15,FRAME)
    s.flat(19,-15,23,-15,WOOD,74)
    s.flat(19,-17,23,-17,WOOD,70)
    s.flat(20,-17,22,-17,'gray_carpet',71)
    for u in (19,23):s.put(u,71,-17,'spruce_slab')
    s.flat(22,-13,23,-12,WOOD,70)
    s.flat(23,-13,23,-12,'spruce_slab',71)
    s.flat(22,-13,22,-12,'light_gray_carpet',71)
    s.flat(18,-2,24,0,BRICK)
    s.f(17,70,-2,17,73,0,'air')
    s.flat(17,-2,17,0,FRAME,74)
    # 原石群压在新随安室正阶外，沿院内东南移，阶前留空。
    s.rock(5,-25,3,46)
    # 东路宫门、垂花门、两庑、五间前后殿、东侧小跨院。
    # 原跨墙退到新套殿东边，轩前不再多出一道横穿明间的短墙。
    s.wall(22,-9,22,42,(-2,19))
    # 样016-3。绿荫轩东折，沿短廊接顺山殿后房西山，不将北墙拉直至东岸。
    s.wall(22,-54,64,-54,(45,))
    s.wall(64,-54,64,-35)
    s.wall(64,-35,68,-35)
    s.wall(85,8,85,61)
    s.walk(24,34,67,34)
    s.walk(25,-19,25,34,3)
    s.walk(66,-19,66,34,3)
    for q in (-1,1):
        s.room(45+q*19,12,19,9,3,'w' if q>0 else 'e','garden','juan',eave=1)
        s.room(45+q*18,58,23,9,5,'s','service','gable',eave=1)
        s.tree(45+q*10,20 if q<0 else 11,11+q,True,7)
        # 西石峰退到轩东山之外，檐下不让外石穿进东次间。
        s.rock(39 if q<0 else 57,-23,4,23+q)
    s.room(45,58,13,9,3,'s','garden','juan',eave=2)
    major(s,45,34,5,3,1,6,1,'porch')
    for z,label in [(-7,'長春仙館'),(-40,'綠蔭軒')]:
        island_hall(s,z,label)
    # 图117东顺山殿与丽景轩各有后罩三间，面向南。
    lijing(s)
    lijing_rear_court(s)
    # 卷6文件70页内檐名录，卷0文件73页1855年目录。具体枋位和朝向拟定。
    s.b.plaque(1002,74,2325,'麗景軒',facing='south')
    s.room(79,30,43,7,7,'w','service','gable',h=5,eave=1)
    s.flat(69,3,75,5,BRICK)
    s.flat(71,-19,73,38,BRICK)
    east_shunshan(s)
    # 藤影花丛后抱厦西接二间套殿与窄平台，西房折向南房。
    s.room(-83,-26,9,7,2,'s','study','gable',h=5,furniture=False,eave=1)
    s.f(-80,70,-27,-77,73,-26,'air')
    s.flat(-80,-27,-77,-26,FRAME,74)
    s.flat(-87,-22,-83,-19,PALE,69)
    s.room(-88,44,9,9,1,'n','service','gable',h=5,furniture=False,eave=1)
    island_rooms(s)
    west_gallery(s)
    tengying_joinery(s)
    xiguan_south(s)
    xianguan_west_partitions(s)
    xiguan_steps_and_bays(s)
    spring_room(s)
    mochi_joinery(s)
    suian_and_hanbi_frames(s)
    xianguan_inner_doors(s)
    shunshan_leaves(s)
    xianguan_front_court(s)
    suian_basin_edge(s)
    xianguan_crossings(s)
    xianguan_small_frames(s)
    lijing_south_return(s)
    s.mark('长春仙馆',45,26)
    s.mark('墨池云',8,15)
    s.mark('林虚桂静',-28,6)
    xianguan_axis(s)
    xianguan_joinery181(s)
    # 岛东南木桥跨水接入寿山西路。桥脚下探，水线由总平面统一给出。
    s.flat(45,69,94,73,'gravel')
    for j in range(59):
        x,z=95+j,71-round(j*.66)
        if 12<=j<=46:
            s.b.water(s.x+x,s.z+z-5,s.x+x,s.z+z+5)
        s.flat(x,z-5,x,z+5,'spruce_planks',69)
        for q in (-1,1):
            s.put(x,70,z+q*5,RAIL)
            s.put(x,70,z+q*4,RAIL)
            if j%7==0:
                s.f(x,61,z+q*4,x,71,z+q*4,FRAME)
    s.flat(154,30,161,35,'gravel')
    s.flat(157,35,161,48,'gravel')
    s.flat(157,47,223,49,'gravel')
    # 西跨院北路通仙馆的斜木桥。只在现有砾路尽头起踏，避免跳上一格高的桥板。
    # 两端宽随路取五、六格。踏步做法推拟，不改水位、桩线及栏口。
    s.flat(94,69,94,73,'spruce_stairs[facing=east]',69)
    s.flat(154,30,154,35,'spruce_stairs[facing=west]',69)
    # 既有后罩房、格扇及水法台阶就位后，分别校次间、寝格和前院穿堂。
    shunshan_lodgings(s)
    lijing_lodgings(s)
    mochi_beds(s)
    mochi_passage(s)
    tengying_north_court(s)
    xianguan_rear_bays(s)
    xianguan_side_returns(s)
    suian_north_return(s)
    xianguan_water_court_and_corner(s)
    suian_waterside_finish(s)


def houtian_frame(s,x,z):
    """样017-4-2贴样五间近等宽。只收北屋的共用梁架，不改南岛二殿。"""
    for q in (-1,1):
        old=x+q*4
        a=x+q*3
        # 通用木构默认加宽明间，移回中缝时将横梁、檐下支承同时对柱。
        s.f(old,75,z-5,old,75,z+5,'air')
        s.f(old,76,z-2,old,76,z+2,'air')
        s.flat(a,z-2,a,z+2,'spruce_log[axis=z]',76)
        for side in (-1,1):
            v=z+side*6
            s.f(old-q,74,v,old+q,75,v,'air')
            s.put(a,74,v,'dark_oak_stairs[half=top,facing='+('south' if side<0 else 'north')+']')
            s.put(a,75,v,GREEN)
            for i in (-1,1):
                s.put(a+i,75,v,'dark_oak_stairs[half=top,facing='+('east' if i<0 else 'west')+']')
    # 北檐贴水，旧通用背阶直指岸坎。北廊连续，转到西面下阶。
    s.flat(x-3,z-7,x+3,z-7,'air',69)
    s.flat(x-15,z-5,x+15,z-4,'polished_andesite',69)
    s.flat(x-15,z+4,x+15,z+5,'polished_andesite',69)
    for side in (-1,1):
        s.flat(x-1,z+3*side,x+1,z+5*side,STONE,69)
        # 暗合明间三格门心，门扇收入两旁。梢间只留横向通行的罩口。
        for q in (-1,1):
            a=x+2*q
            s.f(a,70,z+2*side,a,73,z+2*side,'spruce_planks')
            s.f(a,71,z+2*side,a,72,z+2*side,'stripped_spruce_log')
            b=x+9*q
            s.put(b,70,z+2*side,STONE)
            s.put(b,73,z+side,'dark_oak_stairs[half=top,facing='+('south' if side>0 else 'north')+']')
            s.flat(b,z-1,b,z+1,WOOD,69)


def houtian_thresholds(s):
    """图118。西山外短折，东院回墙开偏门。矮槛、踏步、案具据岸形与用途推拟。"""
    # 西山旁两道短线，一道向北回折。西面留出干地，不把小格做成另一间正房。
    for a,b,c,d in ((-23,-71,-23,-67),(-23,-67,-20,-67)):
        s.flat(a,b,c,d,BRICK)
        s.f(a,69,b,c,70,d,BRICK)
        s.f(a,71,b,c,72,d,PLASTER)
        s.flat(a,b,c,d,SLATE,73)
        s.flat(a,b,c,d,SLAB,74)
    s.flat(-24,-71,-24,-67,SLAB,73)
    s.flat(-22,-71,-22,-68,SLAB,73)
    s.flat(-23,-66,-20,-66,SLAB,73)
    s.flat(-22,-68,-20,-68,SLAB,73)
    for v in (-71,-67):
        s.f(-23,70,v,-23,72,v,BRICK)
    s.flat(-22,-72,-21,-68,'andesite')
    s.flat(-22,-68,-21,-68,'smooth_stone_slab',69)
    s.flat(-21,-71,-21,-69,'stone_brick_stairs[facing=east]',69)
    s.flat(-23,-66,-21,-65,BRICK)
    s.flat(-21,-66,-21,-65,'stone_brick_stairs[facing=east]',69)
    s.flat(-20,-74,-20,-66,STONE,69)
    # 北屋东梢窗下设小格，配现有低案。书册位置仅取读书之意。
    for u in (6,10):
        s.put(u,70,-68,FRAME)
        s.put(u,71,-68,'spruce_planks')
    s.flat(7,-68,9,-68,WOOD,70)
    s.flat(7,-68,9,-68,'spruce_slab[type=top]',71)
    s.flat(7,-68,8,-68,'white_carpet',72)
    s.put(9,72,-68,'birch_slab')
    # 东侧三间后墙无门，撤掉模板背阶。夹缝内留一道廊，接正屋前后两檐。
    s.flat(18,-77,20,-77,'air',69)
    s.flat(12,-75,12,-65,STONE,69)
    s.flat(13,-71,24,-70,'polished_andesite',69)
    s.flat(12,-74,12,-66,'spruce_log[axis=z]',74)
    s.flat(13,-70,13,-66,'dark_oak_log[axis=z]',74)
    s.flat(12,-71,13,-66,SLATE,75)
    s.flat(13,-69,13,-66,SLAB,76)
    s.flat(14,-69,14,-66,SLAB,75)
    s.put(13,70,-69,STONE)
    s.f(13,71,-69,13,73,-69,FRAME)
    # 回墙北端与廊脚相接。墙顶逐级收在原折线上，院口宽三格，过门向北接阶。
    s.f(13,70,-68,13,70,-68,BRICK)
    s.f(13,71,-68,13,72,-68,PLASTER)
    s.put(13,73,-68,SLATE)
    s.flat(14,-67,14,-66,SLATE,73)
    s.flat(14,-66,16,-66,SLATE,73)
    s.flat(16,-65,24,-65,SLATE,73)
    s.flat(14,-66,16,-66,SLAB,74)
    s.flat(16,-65,24,-65,SLAB,74)
    for u in (19,23):
        s.put(u,69,-65,STONE)
        s.f(u,70,-65,u,72,-65,FRAME)
        s.put(u,69,-66,'smooth_stone_slab')
    s.flat(19,-65,23,-65,'dark_oak_log[axis=x]',72)
    s.flat(19,-66,23,-66,SLAB,73)
    s.flat(19,-64,23,-64,SLAB,73)
    s.flat(14,-64,23,-64,BRICK)
    s.flat(20,-65,22,-64,STONE)
    s.flat(18,-68,22,-66,BRICK)
    s.flat(18,-68,20,-68,STONE)
    s.flat(14,-69,17,-69,'andesite')
    s.flat(15,-68,17,-68,BRICK)
    s.flat(14,-65,15,-65,BRICK)
    s.flat(12,-65,12,-64,STONE,69)
    s.flat(13,-65,13,-64,'stone_brick_stairs[facing=west]',69)
    s.flat(9,-63,11,-63,'smooth_stone_slab',69)
    # 台阶与东山侧口相接的一段石路。台仍在原位，保留台南低槛及向西的水面。
    s.flat(26,-74,28,-71,'polished_andesite',69)
    s.flat(26,-71,28,-71,STONE,69)
    s.flat(26,-65,28,-65,'polished_andesite',74)


def houtian_bridgeheads(s):
    """图118、119。中天景物后檐与桥间留横道，北头偏西接后天不老明间。"""
    # 平桥在南岸高出原地一格，南端正对中天景物后阶，保留横向走道。
    s.flat(-3,-36,3,-31,BRICK)
    s.flat(-2,-36,2,-35,STONE)
    s.flat(-2,-32,2,-31,STONE)
    s.flat(-2,-36,2,-36,'stone_brick_stairs[facing=north]',69)
    for u in (-3,3):
        s.put(u,69,-36,'polished_andesite')
        s.put(u,69,-35,'smooth_stone_slab')
    # 北端小平台跨过两根原木桩。桥面仍为木，靠廊改铺石，宽度以旧岸为限。
    s.flat(-6,-64,7,-64,'polished_andesite',69)
    s.flat(-6,-63,2,-63,'spruce_log[axis=x]',69)
    s.flat(-5,-64,-3,-64,STONE,69)
    # 西梢间前的干岸只剩一列，东西两端各留短踏收回台明。
    for u in (-20,-9):
        s.flat(u,-63,u+1,-63,'smooth_stone_slab',69)
    for u in (-7,8):
        s.put(u,69,-63,'dark_oak_log[axis=z]')
        s.put(u,70,-64,FRAME)
        s.put(u,71,-64,'dark_oak_slab')
        s.put(u,71,-62,'dark_oak_slab')


def qianchui_hall(s,x,z,role):
    """样017-4-4、017-4-2，前殿和中殿分设内外柱，北岛按贴样五间。"""
    half,inside=((6,4),(8,5),(5,3))[role]
    s.room(x,z,31,2*half+1,5,'s','study','juan',h=7,furniture=False,eave=1)
    # 图119南岛两座亦接近等跨。
    center=3
    cols=(-15,-9,-center,center,9,15)
    post='stripped_spruce_log'
    # 南北各留一廊。门窗只占里槽一道，避免重排在前廊里。
    s.f(x-15,70,z-half,x+15,74,z+half,'air')
    if role==2:
        houtian_frame(s,x,z)
    for q in (-1,1):
        outer=z+q*half
        line=z+q*inside
        s.flat(x-15,outer,x+15,outer,'spruce_planks',74)
        s.flat(x-15,line,x+15,line,WOOD,74)
        for v in (line,outer):
            s.flat(x-15,v,x+15,v,'spruce_log[axis=x]',75)
        for u in range(-15,16):
            a=x+u
            if u in cols:
                for v in (outer,line):
                    s.put(a,70,v,STONE)
                    s.f(a,71,v,a,74,v,post)
                s.flat(a,line,a,outer,'spruce_log[axis=z]',75)
            elif abs(u)<=1:
                continue
            elif abs(u)<=3:
                if abs(u)==2:
                    s.f(a,70,line,a,73,line,FRAME)
                else:
                    s.f(a,70,line,a,71,line,WOOD)
                    s.f(a,72,line,a,73,line,GLASS)
            else:
                s.put(a,70,line,BRICK)
                s.put(a,71,line,'spruce_planks')
                s.f(a,72,line,a,73,line,FRAME if abs(u) in (6,12) else GLASS)
        # 山墙白灰面，下砌砖裙。梢间分缝让出通路。
        a=x+15*q
        s.f(a,70,z-inside+1,a,70,z+inside-1,BRICK)
        s.f(a,71,z-inside+1,a,74,z+inside-1,PLASTER)
        s.f(a,70,z,a,74,z,post)
        for k in (-1,1):
            s.f(a,72,z+k,a,73,z+k,GLASS)
        b=x+q*9
        s.flat(b,z-1,b,z+1,'spruce_planks',74)
        for k in (-1,1):
            s.f(b,70,z+2*k,b,73,z+(inside-1)*k,WOOD)
            s.f(b,70,z+2*k,b,74,z+2*k,FRAME)
            if inside>3:
                s.f(b,72,z+3*k,b,73,z+3*k,GLASS)
        for m in (center,9,15):
            s.flat(x+q*m,z-inside,x+q*m,z+inside,'spruce_log[axis=z]',75)
    for u in (-center,center):
        s.flat(x+u,z-2,x+u,z+2,WOOD,74)
        for k in (-1,1):
            s.f(x+u,70,z+k*(inside-1),x+u,74,z+k*(inside-1),post)
            s.put(x+u,74,z+k*(inside-2),post)
    plaque(s,x,75,z+half+1,('前垂天貺','中天景物','後天不老')[role])

    if role!=2:
        # 两殿面宽均三十格，图119的明间未比其余开间宽出两格。
        for u in (-6,6):
            s.put(x+u,74,z,FRAME)
            s.put(x+u,73,z,'lantern[hanging=true]')
        s.flat(x-9,z,x+9,z,'spruce_log[axis=x]',75)
        # 样017-4-4只在前殿两面与中殿南面画出明间分扇。以两侧收拢的扇面表示，
        # 中殿北面留通桥的素口。槛上留横披，门内无绊脚门槛。
        for q in ((-1,1) if role==0 else (1,)):
            v=z+q*inside
            s.flat(x-1,v,x+1,v,'brown_stained_glass_pane',73)
            for k in (-1,1):
                a=x+2*k
                for j in (0,1):
                    b=v-j*q
                    s.put(a,70,b,WOOD)
                    s.f(a,71,b,a,72,b,'spruce_trapdoor[facing='+('east' if k<0 else 'west')+',open=true]')
                    s.put(a,73,b,FRAME)
                s.put(a,74,v-q,'dark_oak_slab[type=top]')
                s.put(x+3*k,74,v+q,'spruce_log[axis=z]')
        # 次、梢间的直棂槛窗压低一格，案边能见庭院与北岸。
        for q in (-1,1):
            for k in (-1,1):
                for u in (4,5,7,8,10,11,13,14):
                    s.put(x+k*u,71,z+q*inside,GLASS)
        # 两檐间露明的穿枋，顺外檐与里槽柱列，在两侧接到穿山廊。
        for q in (-1,1):
            for a in cols:
                s.flat(x+a,z+q*inside,x+a,z+q*half,'spruce_log[axis=z]',75)
                s.put(x+a,74,z+q*(half-1),'dark_oak_slab[type=top]')
    # 图咏与《上书房》所记日课，取临窗读写、侧间置册之意。案数和座次均为推定。
    def table(u,v,kind='paper'):
        a,b=x+u,z+v
        # 低案用反阶表现案下的凹空。窄案两旁另留一道侧步。
        w=1 if abs(u)==6 else 2
        s.flat(a-w,b,a+w,b,WOOD,70)
        s.put(a,70,b,'spruce_stairs[facing='+('north' if v<0 else 'south')+',half=top]')
        if kind=='paper':
            s.flat(a-1,b,a,b,'white_carpet',71)
            s.put(a+1,71,b,'black_carpet')
        elif kind=='open':
            s.put(a+1,71,b,'birch_slab')
            s.flat(a-1,b,a,b,'white_carpet',71)
        elif kind=='cup':
            s.put(a-1,71,b,'flower_pot')
        s.put(a,70,b+(1 if v<0 else -1),'dark_oak_stairs[facing='+('south' if v<0 else 'north')+']')

    def bookcase(u,v):
        a,b=x+u,z+v
        s.flat(a-1,b,a+1,b,WOOD,70)
        s.f(a-1,71,b,a+1,72,b,'bookshelf')
        s.flat(a-1,b,a+1,b,'spruce_slab',73)
        for i in (-2,2):
            s.f(a+i,70,b,a+i,72,b,FRAME)
            s.put(a+i,73,b,'spruce_slab')

    def bench(u,v):
        a,b=x+u,z+v
        s.flat(a-2,b,a+2,b+1,WOOD,70)
        s.flat(a-1,b,a+1,b+1,'light_gray_carpet',71)
        for i in (-2,2):
            s.flat(a+i,b,a+i,b+1,'spruce_slab',71)

    if role==0:
        table(-6,-3)
        table(6,-3,'open')
        bookcase(12,-3)
        s.flat(x-14,z+3,x-10,z+3,'spruce_planks',70)
        s.flat(x-13,z+3,x-12,z+3,'birch_slab',71)
    elif role==1:
        table(-6,3,'open')
        table(6,-3)
        bookcase(-12,-4)
        bench(12,-4)
        table(-12,4)
        table(12,4,'cup')
    else:
        bench(-12,-2)
        table(-6,-2,'cup')
        table(12,-2)
        s.flat(x+5,z+2,x+8,z+2,WOOD,70)
        s.put(x+6,71,z+2,'spruce_slab')


def houtian_court(s):
    """样017-4-2 东侧三间退北，尽端由北向南登方台。位置让出桥头与原岸。"""
    qianchui_hall(s,-4,-70,2)
    # 后廊贴北岸，西梢转往山墙外的石阶。
    s.room(19,-73,13,5,3,'s','service','gable',eave=1,furniture=False)
    s.flat(12,-74,13,-66,BRICK,69)
    s.flat(12,-71,13,-69,STONE,69)
    s.f(13,70,-74,13,73,-72,FRAME)
    s.flat(12,-74,13,-66,'spruce_log[axis=z]',74)
    # 三开间北墙封实，南面退入一格，东山小口走向台阶脚。
    s.f(14,70,-75,24,73,-75,PLASTER)
    s.flat(14,-75,24,-75,BRICK,70)
    for a in (17,21):
        s.f(a,70,-75,a,74,-75,FRAME)
    s.f(14,70,-71,24,73,-71,'air')
    for a in (17,21):
        s.f(a,70,-71,a,73,-71,'stripped_spruce_log')
    for a in (14,15,16,22,23,24):
        s.f(a,70,-72,a,71,-72,'spruce_planks')
        s.f(a,72,-72,a,73,-72,GLASS)
    for a in (17,21):
        s.f(a,70,-72,a,73,-72,FRAME)
    s.flat(14,-74,16,-74,WOOD,70)
    s.put(15,71,-74,'spruce_slab')
    s.f(25,70,-74,25,72,-73,'air')
    s.flat(26,-75,29,-71,STONE,69)
    s.flat(26,-70,29,-70,STONE,69)
    s.f(29,70,-72,29,71,-71,BRICK)
    # 石阶五级，南端露台。南、西临溪面用低槛，保留俯看水面的视线。
    for i in range(5):
        v=-70+i
        s.f(25,69,v,29,69+i,v,BRICK)
        s.flat(26,v,28,v,'stone_brick_stairs[facing=south]',70+i)
        for u in (25,29):
            s.f(u,70+i,v,u,71+i,v,'polished_andesite')
    s.f(25,69,-65,29,73,-63,BRICK)
    s.flat(25,-65,29,-63,STONE,74)
    for u in (25,29):
        s.flat(u,-65,u,-63,'stone_brick_wall',75)
    s.flat(25,-63,29,-63,'stone_brick_wall',75)
    for u in (25,29):
        for v in (-65,-63):
            s.put(u,75,v,'polished_andesite')

    # 台西回墙，偏门留出院内外的走道。
    for u in range(13,25):
        v=-67 if u==13 else (-66 if u<=15 else -65)
        s.f(u,69,v,u,70,v,BRICK)
        s.f(u,71,v,u,72,v,PLASTER)
        s.put(u,73,v,SLAB)
        if 20<=u<=22:
            s.f(u,69,v,u,71,v,'air')
            s.put(u,72,v,FRAME)
        if u in (14,16):
            s.f(u,69,v-1,u,70,v-1,BRICK)
            s.f(u,71,v-1,u,72,v-1,PLASTER)
            s.put(u,73,v-1,SLAB)


def study_water_kiosk(s):
    """样017-4-2 题签似重檐方亭，样017-4-4 四方亭。下方上收，檐间窗取意绢本。"""
    cx,cz=-45,-33
    def put(u,h,v,b):s.put(cx+u,h,cz+v,b)
    def row(u,h,v,a,H,b,m):s.f(cx+u,h,cz+v,cx+a,H,cz+b,m)
    px,pz='spruce_log[axis=x]','spruce_log[axis=z]'
    post='stripped_spruce_log'
    # 下檐四柱。东、南、北皆可上，西面临溪设矮坐栏。
    row(-4,69,-4,4,69,4,STONE)
    row(-3,69,-3,3,69,3,BRICK)
    for q in (-1,1):
        row(-1,69,q*5,1,69,q*5,'stone_brick_stairs[facing='+('north' if q>0 else 'south')+']')
        row(-3,74,q*3,3,74,q*3,px)
        row(q*3,74,-3,q*3,74,3,pz)
        for a in (-1,1):
            u,v=a*3,q*3
            put(u,70,v,PALE)
            row(u,71,v,u,74,v,post)
            put(u,73,v-q,'spruce_stairs[half=top,facing='+('south' if q>0 else 'north')+']')
            put(u-a,73,v,'spruce_stairs[half=top,facing='+('east' if a>0 else 'west')+']')
            put(u,70,v-q,'dark_oak_fence')
            put(u-a,70,v,'dark_oak_fence')
            # 四角窄扇与楣下细格，两边通口三格。
            row(u,71,v-q,u,72,v-q,'spruce_fence')
            row(u-a,71,v,u-a,72,v,GLASS)
            put(u+a,74,v,WOOD)
            put(u,74,v+q,WOOD)
        row(q*2,75,-2,q*2,75,2,pz)
        row(-2,75,q*2,2,75,q*2,px)
    row(-3,70,-2,-3,70,2,'dark_oak_fence')
    row(-2,70,-1,-2,70,1,'spruce_slab')
    # 亭心向上通至收顶，不作上楼或暗梯。
    for u in range(-5,6):
        for v in range(-5,6):
            a,b=sorted((abs(u),abs(v)))
            if b<3:continue
            if b==3:put(u,76,v,SLATE)
            if b<5:put(u,75,v,SLATE)
            if b==5:put(u,75,v,SLAB if a<=3 else SLATE)
            if b>=4 and a==b:put(u,76,v,'polished_deepslate_slab')
    # 下方檐上出八面亮窗，抹角用短木相接。绢本能辨上下檐和角棂，面数酌拟。
    for q in (-1,1):
        for a in (-1,1):
            row(q*2,76,a*2,q*2,79,a*2,post)
            put(q*2,77,a,'spruce_trapdoor[facing='+('west' if q>0 else 'east')+',open=true]')
            put(q,77,a*2,'spruce_trapdoor[facing='+('north' if a>0 else 'south')+',open=true]')
        for n in (-1,0,1):
            for u,v,m in ((q*3,n,pz),(n,q*3,px)):
                put(u,77,v,m)
                put(u,78,v,'white_stained_glass' if n else post)
                put(u,79,v,m)
        for a in (-1,1):
            for u,v in ((q*2,a),(q,a*2)):
                put(u,78,v,GLASS)
                put(u,79,v,WOOD)
            # 斜角与正面木格相接，角柱收在退进一格的对角处。
            for u,v in ((3*q,2*a),(2*q,3*a)):
                put(u,77,v,WOOD)
                put(u,78,v,post)
                put(u,79,v,WOOD)
    # 上攒尖以折角瓦棱收向宝顶，檐内透光，照明退上枋底。
    for u in range(-4,5):
        for v in range(-4,5):
            a,b=sorted((abs(u),abs(v)))
            if a+b>6:continue
            e=4 if a+b==6 else b
            y=80+max(0,(4-e)//2)
            put(u,y,v,SLAB if e%2==0 and e!=0 else SLATE)
            if e<=3:put(u,y-1,v,SLATE)
            if a+b==6:
                put(u,y,v,SLATE)
                if a==b:put(u,y+1,v,'polished_deepslate_slab')
            if a==b==2:put(u,81,v,SLATE)
    row(-2,79,0,2,79,0,px)
    put(0,78,0,'lantern[hanging=true]')
    put(0,82,0,'polished_deepslate')
    put(0,83,0,'deepslate_tile_wall')
    put(0,84,0,'polished_andesite_slab')


def study_lights(s):
    """绢本所见直棂、上格、门下裙板及灰槛。沿用道咸时各间及前后门的位置。"""
    px,pz='spruce_log[axis=x]','spruce_log[axis=z]'
    post='stripped_spruce_log'
    for x,z,w in ((0,24,4),(0,-20,5),(-4,-70,3)):
        for q in (-1,1):
            v=z+w*q
            # 上部横披在旧大框内，窗棂下接砖槛。朝内一面不遮既有案上书具。
            for i in (-12,-6,6,12):
                a=x+i
                s.flat(a-2,v,a+2,v,'spruce_planks',74)
                s.f(a,71,v,a,73,v,post)
                for j in (-2,-1,1,2):
                    s.put(a+j,71,v,GLASS)
                    s.put(a+j,72,v,GLASS)
                    # 一列素木花格收在上槛下，不占廊内通道。
                    s.put(a+j,73,v,'spruce_trapdoor[open=true,facing='+('south' if q>0 else 'north')+']')
                s.flat(a-2,v,a+2,v,'polished_andesite',70)
            # 中殿北口原图无前檐分扇符号，留出通桥的素口。
            if z!=-20 or q==1:
                s.flat(x-1,v,x+1,v,'brown_stained_glass_pane',73)
                for k in (-2,2):
                    s.put(x+k,70,v,'stripped_spruce_log[axis=z]')
                    s.put(x+k,73,v,FRAME)
            if z==-70:
                for k in (-2,2):
                    s.f(x+k,71,v,x+k,72,v,GLASS)
                    s.put(x+k,73,v,post)
        # 山面槛窗下收灰砖，前后廊窗间留横披。内檐明间未据图添帐幔。
        for k in (-1,1):
            u=x+15*k
            for j in (-1,1):
                s.put(u,70,z+j,BRICK)
                s.put(u,71,z+j,GLASS)
                s.put(u,73,z+j,'spruce_trapdoor[open=true,facing='+('east' if k>0 else 'west')+']')
    # 北屋书格短榻只作使用示意。缩低书格的上沿，不在书案前加实体屏。
    s.flat(7,-68,9,-68,'spruce_planks',70)
    s.f(7,71,-68,9,72,-68,'air')
    s.put(7,71,-68,'white_carpet')
    s.put(8,71,-68,'gray_carpet')
    s.put(9,71,-68,'birch_slab')
    for u in (6,10):
        s.put(u,71,-68,'spruce_slab')
    for u in (-18,-14):
        s.put(u,71,-72,'dark_oak_planks')
        s.put(u,71,-71,'spruce_slab')
    s.put(-17,71,-72,'spruce_slab')
    for u in (-10,2):
        s.flat(u-3,-70,u+3,-70,px,75)
        s.put(u,74,-70,px)
        s.put(u,73,-70,'lantern[hanging=true]')
    # 两侧顺山房各三间，明间收四扇，左右留槛窗。不从前殿复制一进外廊。
    for q in (-1,1):
        for k in (18,19,20,21,29,30,31,32):
            u=q*k
            if k in (19,31):s.f(u,71,30,u,73,30,post)
            else:
                s.f(u,71,30,u,72,30,GLASS)
                s.put(u,73,30,'spruce_trapdoor[open=true,facing=south]')
        for v in (24,30):
            for j in (17,22,28,33):
                s.flat(q*j,v,q*j,v+(1 if v==30 else -1),pz,74)
        for j in (23,27):
            u=q*j
            s.f(u,70,30,u,73,30,post)
            for v in (28,29):
                s.put(u,70,v,'spruce_planks')
                s.f(u,71,v,u,72,v,'spruce_trapdoor[open=true,facing='+('east' if u<25*q else 'west')+']')
                s.put(u,73,v,FRAME)
            s.flat(u,28,u,30,pz,74)
        s.flat(q*24,30,q*26,30,'brown_stained_glass_pane',73)
        # 灰槛下面在台口收一条边，中部三列仍可过。案、坐凳贴后墙。
        for k in (18,29):
            s.flat(q*k,31,q*(k+3),31,'polished_andesite',69)
        s.flat(q*19,25,q*21,25,WOOD,70)
        s.put(q*20,70,25,'spruce_stairs[half=top,facing=north]')
        s.put(q*19,71,25,'gray_carpet')
        s.put(q*20,71,25,'white_carpet')
        s.put(q*21,71,25,'birch_slab')
        s.put(q*20,70,26,'dark_oak_stairs[facing=south]')
        s.put(q*29,71,25,'spruce_slab')
        s.put(q*30,71,25,'light_gray_carpet')
        s.put(q*31,71,25,'light_gray_carpet')
        s.put(q*32,71,25,'spruce_slab')


def study_side_ports(s):
    """图119三段面路，东值房第二、四、六间门。两廊北侧三跨收作短卷。"""
    px,pz='spruce_log[axis=x]','spruce_log[axis=z]'
    post='stripped_spruce_log'
    # 东四、南二之间有双线。隔断通到前檐，门均从西侧面路入，不把六间串成大厅。
    s.f(30,70,-7,36,73,-7,'spruce_planks')
    s.flat(29,-7,37,-7,px,74)
    for u in (30,33,36):s.f(u,70,-7,u,73,-7,post)
    s.flat(21,-7,23,-7,'polished_andesite')
    for u in (20,24):
        s.put(u,69,-7,PALE)
        s.put(u,73,-7,FRAME)
        s.put(u,74,-7,SLAB)
    s.flat(20,-8,24,-8,SLAB,73)
    s.flat(20,-6,24,-6,SLAB,73)
    s.flat(21,-7,23,-7,SLATE,73)
    for q in (-1,1):
        side='west' if q<0 else 'east'
        # 顺山房后两侧墙口和通向外檐的短路。只取短门头，保留偏门位置。
        v=22 if q<0 else 20
        s.flat(36*q,v-1,36*q,v+2,SLAB,73)
        s.flat(38*q,v-1,38*q,v+2,SLAB,73)
        s.flat(37*q,v-1,37*q,v+2,SLATE,73)
        for j in (v-1,v+2):
            s.f(37*q,70,j,37*q,72,j,post)
            s.put(37*q,69,j,STONE)
        # 西屋二五八，东屋二四六，各向院开，门外三列踏跺，不凿后墙。
        for j in ((-21,-4,13) if q<0 else (-21,-10,0)):
            s.flat(24*q,j-1,26*q,j+1,STONE)
            s.flat(27*q,j-1,27*q,j+1,'stone_brick_stairs[facing='+side+']',69)
            s.flat(28*q,j-1,29*q,j+1,STONE,69)
            for v in (j-2,j+2):
                s.f(29*q,70,v,29*q,73,v,FRAME)
                s.f(30*q,70,v,30*q,72,v,'spruce_trapdoor[open=true,facing='+('north' if v<j else 'south')+']')
                s.put(30*q,73,v,'spruce_slab[type=top]')
            s.flat(29*q,j-2,29*q,j+2,pz,74)
            s.flat(29*q,j-1,29*q,j+1,'brown_stained_glass_pane',73)
            s.put(28*q,74,j,'spruce_slab[type=top]')
        # 图119两端廊旁三间，绢本可见小卷与大屋相交，卷板下面收素木槛窗。
        # 外侧南、北为窗，中口开向弧阶。横梁下悬短柱头，不另立一座门。
        s.flat(q*17,-26,q*17,-14,pz,74)
        for v in (-26,-22,-18,-14):
            s.flat(q*16,v,q*18,v,px,74)
            s.put(q*17,70,v,STONE)
            s.f(q*17,71,v,q*17,73,v,post)
        for v in (-24,-16):
            s.flat(q*17,v-1,q*17,v+1,BRICK,70)
            s.f(q*17,71,v-1,q*17,73,v+1,GLASS)
            s.f(q*17,71,v,q*17,73,v,post)
            s.flat(q*18,v-1,q*18,v+1,'spruce_slab[type=top]',70)
        for v in (-22,-18):
            s.f(q*19,73,v,q*19,74,v,post)
            s.put(q*19,72,v,'spruce_slab[type=top]')
            s.put(q*18,73,v,'dark_oak_stairs[facing='+side+',half=top]')
            s.flat(q*17,v,q*19,v,px,74)
        s.flat(q*17,-21,q*17,-19,'brown_stained_glass_pane',73)
        for v in (-24,-20,-16):
            # 三道卷顶低于中殿山面。相邻卷共用檐沟。
            s.flat(q*17,v-2,q*18,v+2,WOOD,75)
            s.flat(q*19,v-1,q*19,v+1,pz,75)
            for i in (-2,2):
                s.flat(q*17,v+i,q*19,v+i,SLAB,75)
            for i in (-1,1):
                s.flat(q*17,v+i,q*19,v+i,'deepslate_tile_stairs[facing='+('north' if i>0 else 'south')+']',76)
            s.flat(q*17,v,q*19,v,SLATE,76)
            s.flat(q*17,v,q*19,v,'deepslate_tile_slab',77)
        # 两侧南北向长廊在中殿前檐口收正，廊底角枋与西东山相扣。
        s.put(q*17,75,-14,SLATE)
        s.flat(q*18,-14,q*18,-12,SLAB,75)


def study_span_joinery(s):
    """图119只签木板桥。早画与水粉本的坡度、栏式各异，保留原桥面和桩下过水。"""
    for q in (-1,1):
        start=int(q<0)
        for j in range(start,37):
            u=-(26+j//2) if q<0 else 26+min(18,max(0,j-9))
            v=38+j
            prev=(-(26+(j-1)//2) if q<0 else 26+min(18,max(0,j-10))) if j else u
            for k in (-3,3):
                # 仍按原斜线接足转折栏。边梁端头在木桩上收口。
                s.flat(prev+k,v,u+k,v,'spruce_fence',70)
                if j in (start,9,18,27,36):
                    s.put(u+k,70,v,'stripped_spruce_log')
                    s.put(u+k,71,v,'dark_oak_slab')
            if j in (start,9,18,27,36):
                s.flat(max(prev,u)-2,v,min(prev,u)+2,v,'stripped_spruce_log[axis=x]',69)
            if j in (start,36):
                d=-1 if j==start else 1
                for k in (-3,3):
                    s.put(u+k,69,v+d,STONE)
                    s.put(u+k,70,v+d,'polished_andesite_slab')
                # 桥头端板和石踏平接，岸面原有道路及登记点不变。
                s.flat(u-2,v+d*2,u+2,v+d*2,'polished_andesite',68)

    # 岸边旧站脚面 67，院地 69。只就干岸补两步，上下各沿原地面，不推成码头。
    for x,z,X,Z,y in ((10,46,12,48,66),(10,45,11,45,66),(10,44,11,44,67)):
        s.b.land(s.x+x,s.z+z,s.x+X,s.z+Z,y)
    s.put(11,66,47,'andesite')
    s.flat(10,45,11,45,'stone_brick_stairs[facing=north]',67)
    s.flat(10,44,11,44,'andesite',67)
    s.flat(10,44,11,44,'air',68)
    s.flat(10,43,11,43,'stone_brick_stairs[facing=north]')
    s.flat(10,40,11,42,'andesite')
    study_east_plank(s)
    study_crossing_banks(s)


def study_east_plank(s):
    """图117西缘签木板桥，图118、119、120均与中桥分列。窄桥接方台西侧院口。"""
    # 以方台、夹墙院口两处为准。原岸在北头稍向东弯，斜收石岸，不截溪。
    # 桥下仍循原水线。特指低端踏步投影下和两侧的水，避免地形向桩间填土。
    for v,end in ((-61,17),(-60,19),(-59,20),(-58,21),(-57,22),(-56,22),(-55,23),(-39,17)):
        s.b.water(s.x+17,s.z+v,s.x+end,s.z+v)
    s.b.water(s.x+17,s.z-54,s.x+25,s.z-40)
    # 北贴偏门，南折往中天景物后檐。端面逐级收石，卵石和板缝取意绘本。
    stone='polished_andesite'
    for u in range(19,24):
        v0=(-61,-60,-59,-58,-56)[u-19]
        s.f(u,66,-61,u,68,v0,'andesite')
        s.put(u,66,v0,'cobblestone')
        s.put(u,67,v0,'mossy_cobblestone' if u in (20,23) else 'tuff')
        s.flat(u,-63,u,v0,BRICK if u in (19,23) else stone)
        s.f(u,66,-39,u,67,-38,'andesite')
        s.put(u,66,-39,'tuff' if u%2 else 'cobblestone')
        s.flat(u,-39,u,-37,BRICK if u in (19,23) else stone)
        if u in (19,23):
            for v in (-61,-38):
                s.put(u,69,v,stone)
                s.put(u,70,v,'smooth_stone_slab')
        else:
            s.put(u,69,-61,'stone_brick_stairs[facing=south]')
            s.put(u,69,-38,'stone_brick_stairs[facing=north]')
    s.flat(20,-36,22,-35,'andesite')
    # 早画坡板、横木可见，栏式各异。桥心稍高，门前收平。两排桩让出当水一孔。
    for v in range(-60,-38):
        d=min(v+60,-39-v)
        rise='south' if v<-50 else 'north'
        h=69+int(d>=3)
        step=d==3
        floor='spruce_stairs[facing='+rise+']' if step else (
              'stripped_spruce_log[axis=x]' if d in (0,6) else 'spruce_planks')
        if step:s.flat(20,v,22,v,'spruce_log[axis=x]',h-1)
        s.flat(20,v,22,v,floor,h)
        for u in (19,23):
            s.put(u,h,v,'dark_oak_log[axis=z]')
            if step:s.put(u,h-1,v,'dark_oak_log[axis=z]')
            if d in (0,6):
                if d==6:
                    s.f(u,62,v,u,h-1,v,'stripped_spruce_log')
                s.put(u,h+1,v,'stripped_spruce_log')
                s.put(u,h+2,v,'dark_oak_slab')
            else:
                s.put(u,h+1,v,'spruce_fence')
        if d==6:
            s.flat(19,v,23,v,'dark_oak_log[axis=x]',h-1)
            for u in (19,23):
                for k in (-1,1):
                    s.put(u,h-1,v+k,'spruce_stairs[half=top,facing='+('north' if k>0 else 'south')+']')
        elif d==0:
            s.flat(19,v,23,v,'stripped_spruce_log[axis=x]',68)


def study_crossing_banks(s):
    """图118、120中桥和东桥分立。南岸两道斜桥从岸上石踏起止，桥长随水面收放。"""
    # 中桥下原地形两段草土伸至桥板，图118和图120均为连续两岸。
    # 在两端旧木桩内侧恢复河床，东西收至原有水线。保留中桩及两端石砌桥台。
    s.b.water(s.x-5,s.z-59,s.x+5,s.z-40)
    for v in (-60,-39):
        for u in range(-4,5):
            if v==-39 and abs(u)==3:continue
            s.f(u,65,v,u,67,v,'andesite')
            if abs(u)<4:s.put(u,68,v,'polished_andesite')
            if u in (-4,-2,1,4):
                s.put(u,66,v,'cobblestone' if v==-60 else 'tuff')
    # 后天不老中桥沿旧中线，边木落在原三对桩上，桩顶横木不降桥下净高。
    for v in range(-61,-36):
        for u in (-3,3):
            s.put(u,69,v,'dark_oak_log[axis=z]')
            if v in (-61,-50,-39):
                s.put(u,70,v,'stripped_spruce_log')
                s.put(u,71,v,'dark_oak_slab')
        if v in (-61,-50,-39,-37):
            s.flat(-2,v,2,v,'stripped_spruce_log[axis=x]',69)
    # 木板不沿干岸一直伸到横路。东西桥出挑长度有别，踏步、岸石颜色均推定。
    for q in (-1,1):
        def axis(j):
            return -(26+j//2) if q<0 else 26+min(18,max(0,j-9))
        a,b=(5,27) if q<0 else (9,29)
        start=int(q<0)
        for j in range(start,37):
            u,v=axis(j),38+j
            p=axis(j-1) if j else u
            if a<=j<=b:
                if j in (a,b):
                    s.flat(max(p,u)-2,v,min(p,u)+2,v,'stripped_spruce_log[axis=x]',69)
                    for k in (-3,3):
                        s.put(u+k,70,v,'stripped_spruce_log')
                        s.put(u+k,71,v,'dark_oak_slab')
                continue
            # 仅覆在原来承桥的两岸，护边随原斜线逐格错开。中段桥孔和原有桩列不动。
            s.flat(u-2,v,u+2,v,STONE if j in (a-1,b+1,start,36) else BRICK,69)
            for k in (-3,3):
                s.flat(p+k,v,u+k,v,'polished_andesite',69)
                s.flat(p+k,v,u+k,v,'stone_brick_slab',70)
                if j in (start,36):s.put(u+k,71,v,'air')
                if j in (a-1,b+1):
                    s.put(u+k,70,v,'polished_andesite')
                    s.put(u+k,71,v,'smooth_stone_slab')


def qianchui_duty(s):
    # 图119，西九间分三处出入。东边四间、二间之间断缝，第二、四、六间各开门。均向游廊开。
    for q,cols,doors in ((-1,(-29,-24,-18,-13,-7,-1,5,10,16,21),(-21,-4,13)),
                         (1,(-29,-24,-18,-13,-7,-2,3),(-21,-10,0))):
        mid,n,w=(-4,9,51) if q<0 else (-13,6,33)
        s.room(q*33,mid,w,9,n,'e' if q<0 else 'w','service','gable',eave=1,furniture=False)
        for u in (29,37):
            for v in range(cols[0],cols[-1]+1):
                a=q*u
                if v in cols:
                    s.put(a,70,v,STONE)
                    s.f(a,71,v,a,74,v,'stripped_spruce_log')
                    s.flat(29*q,v,37*q,v,'spruce_log[axis=x]',74)
                elif u==37:
                    s.put(a,70,v,BRICK)
                    s.f(a,71,v,a,73,v,PLASTER)
                elif min(abs(v-j)for j in doors)<=1:
                    s.f(a,70,v,a,73,v,'air')
                elif min(abs(v-j) for j in doors)==2:
                    s.f(a,70,v,a,73,v,FRAME)
                else:
                    s.put(a,70,v,BRICK)
                    s.put(a,71,v,'spruce_planks')
                    s.f(a,72,v,a,73,v,FRAME if v%3==0 else GLASS)
        # 仅保留图示一面的台阶。组间短隔前过道，值守长凳靠背墙。
        for u in (27,39):
            s.f(q*u,69,mid-3,q*u,69,mid+3,'air')
        for v in doors:
            side='west' if q<0 else 'east'
            s.flat(q*27,v-1,q*27,v+1,'stone_brick_stairs[facing='+side+']',69)
            s.flat(q*36,v-2,q*36,v+2,WOOD,70)
            s.put(q*36,71,v+1,'spruce_slab')
        for v in ((-13,5) if q<0 else (-7,)):
            s.f(34*q,70,v,36*q,73,v,'spruce_planks')
            s.f(34*q,70,v,34*q,73,v,FRAME)
        s.flat(31*q,-27,33*q,-27,'spruce_planks',70)
        s.put(32*q,71,-27,'birch_slab')


def qianchui_walk(s):
    # 图119朱签，接中天景物三间，向前十一间。卵石面路在廊外，阶向两侧出。
    marks=(-26,-22,-18,-14,-10,-6,-2,2,6,10,14,18,21,24,27)
    for q in (-1,1):
        s.walk(16*q,-26,16*q,27,3)
        s.flat(q*15,-26,q*17,27,BRICK,69)
        s.f(q*15,70,-26,q*17,73,27,'air')
        for v in marks:
            for x in (q*15,q*17):
                s.put(x,70,v,STONE)
                s.f(x,71,v,x,73,v,'stripped_spruce_log')
            s.flat(q*15,v,q*17,v,'spruce_log[axis=x]',74)
        for v in (-20,0,19):
            s.flat(q*18,v-1,q*18,v+1,STONE,69)
            s.flat(q*19,v-1,q*19,v+1,'stone_brick_stairs[facing='+('west' if q>0 else 'east')+']',69)
        # 值房与游廊之间，留横向进出的缺口，走道两旁交给庭土。
        for v in range(-25,25):
            for x in (20,24):
                s.put(q*x,68,v,'polished_andesite')
            s.flat(q*21,v,q*23,v,BRICK,68)
        for v in (-20,0,19):
            s.flat(q*19,v-1,q*21,v+1,BRICK)


def shunshan_pair(s):
    """图119，顺山房前檐与正屋齐。两山背北有短墙和侧门，后墙未见与前门对开符号。"""
    post='stripped_spruce_log'
    for q in (-1,1):
        s.room(q*25,27,17,7,3,'s','study','gable',eave=1,furniture=False)
        # 三间柱距五、六、五。按门槛和窗间短划重排，台明北面不多出一道门阶。
        s.flat(q*22,22,q*28,22,'air',69)
        for v in (24,30):
            s.flat(q*17,v,q*33,v,'spruce_log[axis=x]',74)
            for i in range(17,34):
                u=i*q
                if i in (17,22,28,33):
                    s.put(u,70,v,STONE)
                    s.f(u,71,v,u,73,v,post)
                    s.flat(u,24,u,30,'spruce_log[axis=z]',75)
                elif v==30 and 23<=i<=27:
                    if abs(i-25)<=1:
                        s.f(u,70,v,u,73,v,'air')
                    else:
                        s.f(u,70,v,u,73,v,FRAME)
                        s.f(u,70,29,u,72,29,'spruce_trapdoor[open=true,facing='+('east' if u<25*q else 'west')+']')
                else:
                    s.put(u,70,v,BRICK)
                    s.put(u,71,v,'spruce_planks')
                    if v==24 and 22<i<28:
                        s.f(u,71,v,u,73,v,PLASTER)
                    else:
                        s.f(u,72,v,u,73,v,FRAME if i in (20,30) else GLASS)
        # 背墙下移置一张案，旧时读书用途仅作陈设参照，不定位次。
        s.flat(q*29,25,q*32,25,WOOD,70)
        s.put(q*30,71,25,'spruce_slab')
        s.flat(q*19,25,q*21,25,'spruce_slab[type=top]',70)
        s.put(q*20,71,25,'white_carpet')
        s.put(q*25,74,28,FRAME)
        s.put(q*25,73,28,'lantern[hanging=true]')
        s.flat(q*24,32,q*26,32,'stone_brick_stairs[facing=north]',69)
        s.flat(q*24,33,q*26,33,STONE)
        # 两座顺山房北檐各有窄空。山外沿西值房、东宇的后皮收墙。
        a=q*37
        v0=21 if q<0 else 17
        s.flat(a,v0+1,a,24,BRICK,69)
        s.f(a,70,v0+1,a,72,24,PLASTER)
        s.flat(a,v0+1,a,24,SLAB,73)
        s.flat(a,24,q*34,24,BRICK,69)
        s.f(a,70,24,q*34,72,24,PLASTER)
        s.flat(a,24,q*34,24,SLAB,73)
        cut=22 if q<0 else 20
        s.f(a,69,cut,a,71,cut+1,'air')
        s.flat(a,cut,a,cut+1,'dark_oak_log[axis=z]',72)
        s.flat(a-q,cut,a+q,cut+1,BRICK)
        s.flat(q*33,cut,q*36,cut+1,STONE)
        # 侧门向值房、廊道及面路三处分流。
        s.flat(q*22,cut,q*33,cut+1,BRICK)
        if q<0:
            s.flat(-37,22,-34,23,STONE,69)
            s.put(-27,69,22,'stone_brick_stairs[facing=west]')
            s.put(-35,69,27,'stone_brick_stairs[facing=east]')
        else:
            s.flat(28,cut,28,cut+1,STONE)
        # 侧间贴山的薄墙不代替廊端的通道。
        s.flat(16*q,25,16*q,30,STONE,69)
        s.f(16*q,70,25,16*q,73,30,'air')
        s.flat(16*q,25,16*q,30,'spruce_log[axis=z]',74)


def study_sides(s):
    """样017-4-4，三处弧阶，东院分隔墙小口，西北角四方亭。"""
    # 西值房台明收完，门外再落两列踏跺。
    s.flat(-38,22,-38,23,'stone_brick_stairs[facing=east]',69)
    # 东值房四间与二间断缝处向西收墙，朱道路上的小口在墙中。
    s.flat(18,-7,28,-7,BRICK,69)
    s.f(18,70,-7,28,72,-7,PLASTER)
    s.flat(18,-7,28,-7,SLAB,73)
    s.f(21,69,-7,23,71,-7,'air')
    for i in (20,24):s.f(i,69,-7,i,72,-7,FRAME)
    s.flat(21,-7,23,-7,'spruce_log[axis=x]',72)
    # 东北值房西头短折两面画墙，朝南中央有门。屋顶无图，按小附屋处理。
    s.flat(21,-29,29,-24,BRICK,69)
    s.f(21,70,-29,29,73,-29,PLASTER)
    s.f(21,70,-29,21,73,-24,PLASTER)
    s.f(22,70,-24,28,73,-24,PLASTER)
    s.f(24,70,-24,26,72,-24,'air')
    s.flat(24,-23,26,-23,'stone_brick_stairs[facing=north]',69)
    s.put(27,69,-23,'polished_andesite_slab')
    for u in (21,23,27):
        s.f(u,70,-24,u,73,-24,'stripped_spruce_log')
    for v in (-29,-24):
        s.flat(21,v,28,v,'spruce_log[axis=x]',74)
    for v in range(-30,-22):
        h=75+min(v+30,-23-v)//2
        s.flat(20,v,28,v,SLAB if v in (-30,-23) else SLATE,h)
        if v in (-28,-25):s.flat(20,v,28,v,'spruce_planks',75)
    s.flat(20,-27,28,-26,'polished_deepslate_slab',77)
    # 亭基沿东西路再加一向短踏。保留南北两向入口与原亭址，退凳避开正中。
    s.f(-43,70,-34,-42,70,-32,'air')
    s.flat(-41,-34,-41,-32,STONE,69)
    s.flat(-40,-34,-40,-32,'stone_brick_stairs[facing=west]',69)
    s.flat(-39,-34,-36,-32,STONE)
    for v in (-35,-31):
        s.put(-42,70,v,FRAME)
        s.put(-41,69,v,'polished_andesite_slab')
    for q in (-1,1):
        # 值房前的南北路与朱线三处支路。外阶肩部向内收一格。
        for v in (-20,0,19):
            s.flat(19*q,v-1,23*q,v+1,BRICK)
            s.flat(20*q,v,22*q,v,'andesite')
            for d in (-2,2):
                s.put(18*q,69,v+d,'polished_andesite_slab')
                if v+d not in (-22,-18,-2,2,21):
                    s.put(17*q,69,v+d,'polished_andesite')
            s.flat(18*q,v-1,18*q,v+1,STONE,69)
            s.put(18*q,69,v,'polished_andesite')
        for v in ((-21,-4,13) if q<0 else (-21,-10,0,11)):
            s.flat(q*24,v-1,q*27,v+1,STONE)
        # 只给中段出檐下添隐灯，图上未见确切灯位。
        for v in (-20,0,19):
            s.put(q*16,73,v,'lantern[hanging=true]')


def study_boards(s):
    """样017-4-2的西桥较顺南北，东桥斜度较大。样017-4-4明记木板桥。"""
    for q in (-1,1):
        def mid(j):
            # 控制点仍取原桥头和登记点。东桥中央一程依图118斜穿，两岸木引道取直。
            return -(26+j//2) if q<0 else 26+min(18,max(0,j-9))
        start=1 if q<0 else 0
        for j in range(start,37):
            u=mid(j)
            v=38+j
            old=mid(j-1) if j else u
            # 地形合成会把低桥面的投影压成实地。仅在原溪内恢复桥下与桩旁过水。
            if (45<=v<=62 if q<0 else 50<=v<=67):
                s.b.water(s.x+u-8,s.z+v,s.x+u+8,s.z+v)
            s.flat(u-3,v,u+3,v,'spruce_planks',69)
            for i in (-3,3):
                s.flat(old+i,v,u+i,v,RAIL,70)
                s.flat(old+i,v,u+i,v,'dark_oak_log[axis=z]',69)
                # 斜向栏杆转折与边梁逐格相接。桩列不在中央船孔横穿水面。
                if j in (start,9,18,27,36):
                    s.f(u+i,61,v,u+i,70,v,FRAME)
                    s.put(u+i,71,v,'spruce_slab')
                if j in (start,36):
                    s.flat(u-2,v,u+2,v,'stripped_spruce_log[axis=x]',69)
        for j,k in ((start,-1),(36,1)):
            u,v=mid(j),38+j+k
            s.flat(u-2,v,u+2,v,'spruce_stairs[facing='+('south' if k<0 else 'north')+']',69)
            if k>0 or q>0:s.flat(u-2,v,u+2,v,STONE)
            for i in (-3,3):
                s.put(u+i,69,v,'polished_andesite')
            if k==1:
                s.flat(u-2,v+1,u+2,86,'gravel')
    s.flat(-45,85,45,87,'gravel')
    # 前殿向南止于溪边。在靠岸的一格高差处收一窄踏，保留原站脚面。
    s.flat(1,44,3,44,'stone_brick_stairs[facing=north]',68)
    # 阶下土岸和东桥头以东的草坪保持原有高程。避免补水后新岸坡淹入旧路。
    s.b.land(s.x+1,s.z+45,s.x+3,s.z+45,67)
    s.flat(1,45,2,45,'coarse_dirt',67)
    s.put(3,67,45,'tuff')
    s.b.land(s.x+34,s.z+39,s.x+43,s.z+43,68)
    s.put(42,68,42,'grass_block')


def qianchui(s):
    qianchui_islands(s)
    qianchui_south_range(s)
    qianchui_gallery_ends(s)
    houtian_north_reach(s)
    houtian_west_return(s)
    houtian_east_return(s)
    houtian_waterside(s)
    qianchui_creek_detail(s)
    houtian_shore_returns(s)
    zhongtian_rear_sill(s)
    study_door_rhythm(s)
    study_wall_doors(s)
    study_north_bounds(s)
    houtian_northeast_plank(s)
    houtian_bank_joinery(s)
    study_south_joints(s)
    study_plank_toes(s)
    study_island_edges(s)
    houtian_slant_landings(s)
    houtian_stream_wall(s)
    houtian_court_junction156(s)


def houtian_court_junction156(s):
    """后天不老东接短格与回墙。样017-4-2与书00003892取相邻关系，木石做法推拟。"""
    hx,hz='spruce_log[axis=x]','spruce_log[axis=z]'
    # 五间东山与退后三间之间的短接段。原北檐留空两格，补齐梁瓦；
    # 两横枋接入既有柱列，保持南北一路及东侧两格通口。
    s.put(12,74,-78,hz)
    s.put(12,75,-78,SLATE)
    for v in (-77,-69):
        s.put(12,73,v,hx)
    s.flat(13,-71,13,-70,hz,73)
    # 顺曲墙内弯包住南端柱脚。举高瓦口到短廊檐下，收整格与半格悬缝。
    s.flat(13,-72,13,-67,BRICK)
    s.flat(14,-67,14,-66,BRICK)
    s.flat(15,-66,16,-66,BRICK)
    s.flat(16,-65,19,-65,BRICK)
    s.put(13,73,-67,SLATE)
    s.flat(14,-67,14,-66,'polished_deepslate',74)
    # 曲线与方台相接处沿旧模型留口，不据短笔另造门。前后挑檐同落在原两柱。
    for v in (-66,-64):
        for u in range(19,24):
            s.put(u,72,v,hz if u in (19,23) else 'spruce_slab[type=top]')
    # 图118、120的回墙均收在台西面，非顶角。自门柱向南沿台身嵌两格收边，
    # 不外占桥头路肩。石脚止于阶侧，台槛与踏步仍旧。
    s.flat(23,-66,23,-65,BRICK)
    s.flat(24,-69,24,-66,'andesite')
    rock='polished_andesite'
    s.flat(24,-65,24,-61,rock,69)
    s.f(24,70,-65,24,72,-65,rock)
    s.flat(24,-65,24,-63,STONE,73)
    s.f(24,70,-63,24,72,-63,rock)


def houtian_stream_wall(s):
    """样043-2、1196、017-4-2、017-1-14、017-1-2。元光门跨水，角门在东岸。"""
    b=s.b
    put,fill=b.set,b.fill
    # 按现有山脚放样。干地墙逐坡起落，两端与原院墙相贴，拐弯不能只碰对角。
    def profile(nodes):
        for (x,z,h),(X,Z,H) in zip(nodes,nodes[1:]):
            n=max(abs(x-X),abs(z-Z))
            a,c=x,z
            for k in range(n+1):
                i=x+round((X-x)*k/n)
                j=z+round((Z-z)*k/n)
                y=h+round((H-h)*k/n)
                if a!=i and c!=j:yield i,c,y
                yield i,j,y
                a,c=i,j

    def wall(nodes):
        run={(i,j):y for i,j,y in profile(nodes)}
        for (i,j),y in run.items():
            if y>69:b.land(i,j,i,j,y)
            fill(i,y,j,i,y+1,j,'cobblestone')
            put(i,y+2,j,BRICK)
            fill(i,y+3,j,i,y+5,j,PLASTER)
            put(i,y+6,j,SLATE)
            put(i,y+7,j,SLAB)
    wall([(1687,2257,68),(1687,2254,69),(1687,2247,71),
          (1690,2240,72),(1698,2235,71),(1706,2233,70),(1728,2233,70),
          (1738,2234,71),(1746,2237,70),(1750,2239,68),(1751,2239,68)])
    # 祖本的转角挑瓦在2258，原位留用。
    fill(1687,69,2258,1687,70,2258,'cobblestone')
    fill(1687,71,2258,1687,73,2258,PLASTER)
    wall([(1775,2239,68),(1778,2239,68)])
    wall([(1788,2239,69),(1794,2239,69),(1800,2242,69),(1807,2245,69),
          (1815,2247,68),(1826,2248,68),(1836,2249,68),(1846,2251,68),
          (1858,2254,68),(1866,2259,68),(1873,2266,68),(1877,2275,68),
          (1877,2304,68)])
    fill(1877,69,2305,1877,70,2305,'cobblestone')
    fill(1877,71,2305,1877,73,2305,PLASTER)
    # 样017-1-2曲墙内坡的断续露石，面向斜木桥。低处贴脚，高处不遮墙帽。
    for x,z,n in ((1793,2241,4),(1798,2244,3),(1803,2246,5),(1810,2248,5),
                  (1818,2249,3),(1823,2250,4),(1829,2251,5),(1837,2252,3),
                  (1842,2253,6),(1850,2255,4),(1856,2257,3),(1861,2260,4),
                  (1866,2264,3),(1869,2268,2)):
        for k in range(n):
            i=x+k
            j=z+int(k>=3 and n>4)
            m=('andesite','tuff','cobblestone','stone','mossy_cobblestone')[(i+2*j)%5]
            # 沿墙石脊低起高落，石窝向坡内抱合，近水处只露石趾。
            y=68+min(2,k,n-1-k)
            fill(i,67,j,i,y,j,m)
            if (i+z)%3==0:put(i,y+1,j,'andesite_slab')
            if 0<k<n-1:
                fill(i,67,j+1,i,y-1,j+1,'tuff' if i%3 else 'mossy_cobblestone')
                if k==1:put(i,y,j+1,'cobblestone_slab')
    # 水门。深水十三格不筑底，原岸贴石收至浅滩。券背随墙，非过人桥。
    for sign in (-1,1):
        # 墙脚止于岸石，避免自动扩岸在券下形成两条平底。
        fill(1763+sign*12,64,2239,1763+sign*12,68,2239,'andesite')
        for d in range(7,12):
            x=1763+sign*d
            w=3 if d<=8 else 2
            fill(x,64,2239-w,x,66,2239+w,'andesite')
            fill(x,67,2239-w,x,67,2239+w,'polished_andesite')
            fill(x,68,2238,x,70,2240,BRICK)
            fill(x,71,2238,x,74,2240,PLASTER)
            fill(x,75,2238,x,75,2240,SLATE)
            put(x,76,2239,SLAB)
    fill(1750,64,2239,1750,68,2239,'andesite')
    for x in (1752,1774):
        for z in (2237,2241):put(x,68,z,'polished_andesite_slab')
    for d in range(-7,8):
        x=1763+d
        y=(74,74,74,73,72,71,70,66)[abs(d)]
        fill(x,y,2238,x,74,2240,BRICK)
        for z in (2237,2241):
            fill(x,y,z,x,min(74,y+1),z,'polished_andesite' if d else STONE)
        fill(x,75,2238,x,75,2240,SLATE)
        put(x,76,2239,SLAB)
    # 角门签另在东岸。图中未见大殿屋身，只作短门罩。
    for x in range(1779,1788):
        fill(x,69,2238,x,69,2240,BRICK if abs(x-1783)>1 else STONE)
        if abs(x-1783)>1:
            fill(x,70,2239,x,71,2239,BRICK)
            fill(x,72,2239,x,74,2239,PLASTER)
        if abs(x-1783)==2:
            fill(x,70,2239,x,73,2239,FRAME)
            fill(x,70,2240,x,73,2241,WOOD)
        put(x,74,2239,'spruce_log[axis=x]')
        fill(x,75,2238,x,75,2240,SLATE)
        put(x,76,2239,SLAB)
    for z,d in ((2237,'south'),(2241,'north')):
        fill(1779,75,z,1787,75,z,'deepslate_tile_stairs[facing='+d+']')
    fill(1782,69,2236,1784,69,2236,'stone_brick_stairs[facing=south]')
    fill(1782,69,2237,1784,69,2237,STONE)
    fill(1782,69,2241,1784,69,2243,STONE)
    fill(1782,69,2244,1784,69,2244,'stone_brick_stairs[facing=north]')
    # 角门外两级沿原坡接窄岸。福园旧墙外的两级就地露石，不开墙。
    b.land(1782,2245,1784,2246,68)
    b.land(1782,2248,1784,2248,66)
    fill(1782,68,2247,1784,68,2247,'andesite_stairs[facing=north]')
    fill(1782,67,2248,1784,67,2248,'cobblestone_stairs[facing=north]')
    b.land(1871,2304,1871,2304,66)
    b.land(1872,2304,1873,2304,67)
    put(1871,67,2304,'andesite_slab')
    put(1874,68,2304,'andesite_slab')


    # 河道图的西岸短横框，在纵屋以北，二者不相连。三间、南向及门窗推配。
    b.land(1714,2236,1734,2246,71)
    fill(1714,71,2236,1734,72,2246,BRICK)
    fill(1716,72,2238,1732,72,2244,'spruce_planks')
    for x in (1715,1733):
        fill(x,73,2237,x,74,2245,BRICK)
        fill(x,75,2237,x,78,2245,PLASTER)
        for k in range(-4,5):
            fill(x,78,2241+k,x,80-abs(k)//2,2241+k,'andesite')
    for z in (2237,2245):
        front=z==2245
        fill(1715,78,z,1733,78,z,'dark_oak_log[axis=x]')
        fill(1715,79,z,1733,79,z,'spruce_log[axis=x]')
        for x in (1715,1721,1727,1733):
            put(x,73,z,STONE)
            fill(x,74,z,x,77,z,FRAME)
            fill(x,78,z-1,x,78,z+1,'spruce_log[axis=z]')
        for x in (1718,1724,1730):
            if x==1724 and front:
                for i in (x-2,x+2):
                    fill(i,73,z,i,76,z,'stripped_spruce_log')
                    fill(i,73,z-2,i,76,z-1,WOOD)
                fill(x-1,77,z,x+1,77,z,'dark_oak_log[axis=x]')
                continue
            fill(x-2,73,z,x+2,74,z,BRICK)
            fill(x-2,75,z,x+2,76,z,GLASS)
            fill(x,75,z,x,76,z,WOOD)
            fill(x-2,77,z,x+2,77,z,'spruce_log[axis=x]')
    for x in (1715,1721,1727,1733):
        fill(x,79,2237,x,79,2245,'spruce_log[axis=z]')
    for v in range(-6,7):
        y=82-abs(v)//2
        z=2241+v
        if abs(v)<=4:fill(1715,y-1,z,1733,y-1,z,'spruce_log[axis=x]')
        if abs(v)==5:
            # 出檐的一行半瓦下续铺承木，连住外沿整瓦及两山端口。
            fill(1714,y-1,z,1734,y-1,z,'spruce_log[axis=x]')
        fill(1714,y,z,1734,y,z,SLAB if abs(v)%2 else SLATE)
        if not v:fill(1714,y+1,z,1734,y+1,z,SLAB)
    # 前阶随南坡收向溪岸，西侧山路仍可绕山面入后巷。
    for j in range(4):
        z=2247+j
        y=72-j
        fill(1722,68,z,1726,y-1,z,BRICK)
        fill(1723,y,z,1725,y,z,'stone_brick_stairs[facing=north]')
        for x in (1722,1726):put(x,y,z,'polished_andesite')
    fill(1721,68,2251,1727,68,2251,'andesite')
    fill(1723,68,2251,1725,68,2251,STONE)

    # 斜板桥北岸旧石肩以北，全级差的两端各以半级山石衔接。
    # 仍循原有岸线向西望水门，不接对岸，不改原桥脚和登记落脚格。
    # 留住试装水缘原有等高折线，逐段仅锁一格土径。汀线外侧仍是低岸。
    for x,z,X,Z in ((1832,2283,1832,2296),(1831,2282,1831,2283),
                    (1830,2281,1830,2282),(1829,2280,1829,2281),
                    (1828,2279,1828,2280),(1827,2278,1827,2279),
                    (1823,2278,1826,2278),(1818,2277,1823,2277),
                    (1811,2276,1818,2276),(1802,2275,1811,2275)):
        b.land(x,z,X,Z,67)
    b.land(1781,2275,1800,2275,68)
    for x,z,X,Z,h in ((1782,2277,1800,2277,69),
                      (1793,2279,1800,2279,70),(1804,2278,1810,2278,69),
                      (1812,2280,1816,2280,70),(1823,2282,1827,2282,69)):
        b.land(x,z,X,Z,h)
    put(1832,64,2297,'stone')
    for x in (1832,1833):
        put(x,67,2297,'andesite')
        put(x,68,2297,'andesite_slab')
    put(1801,67,2275,'stone')
    put(1801,68,2275,'stone_slab')
    put(1800,68,2275,'tuff')
    for i,m in enumerate(('moss_block','andesite','mossy_cobblestone','tuff')):
        put(1786+i,68,2275,m)


def houtian_slant_landings(s):
    """样017-4-2与017-1-2，取东三间山外斜桥至土山的走向。散踏为接坡推拟。"""
    # 北岸最底层沿水转东。照存坡分段限高，避免添踏后自动隆岸吃掉山脚。
    # 不把拟开山口四尺作桥宽，不接通福园围墙。
    for u,v,U,V,h in ((32,-110,34,-107,66),(33,-106,34,-104,66),
                      (33,-103,33,-102,66),(35,-109,35,-105,66),
                      (36,-106,36,-105,66),(35,-110,35,-110,67),
                      (36,-109,36,-107,67),(37,-106,37,-103,67),
                      (35,-104,36,-103,67),(34,-103,34,-102,67),
                      (35,-102,35,-102,67)):
        s.b.land(s.x+u,s.z+v,s.x+U,s.z+V,h)
    # 站点北侧：新增实体会把站外第一排自动推到 68，收至 67 作过渡。
    # 保留原有土石的次序，并锁住站脚九格，避免重算时散石被换成草面。
    s.b.land(s.x+32,s.z-111,s.x+34,s.z-111,67)
    for u,v,h,row in ((32,-111,67,('andesite','tuff','moss_block')),
                      (33,-110,66,('moss_block','tuff')),
                      (35,-110,67,('tuff',)),
                      (33,-109,66,('stone','cobblestone','mossy_cobblestone')),
                      (33,-108,66,('grass_block','cobblestone','stone'))):
        for i,m in enumerate(row):
            s.put(u+i,h,v,m)
    # 下蹬从岸石起，上蹬东错一格与原石台收齐。
    s.put(34,66,-106,'stone')
    s.put(34,66,-105,'andesite')
    s.put(35,66,-105,'andesite')
    s.put(36,66,-105,'mossy_cobblestone')
    s.put(35,67,-104,'cobblestone_stairs[facing=south]')
    s.put(36,67,-104,'andesite_stairs[facing=south]')
    s.put(35,67,-103,'cobblestone')
    s.put(36,67,-103,'tuff')
    s.put(37,67,-103,'mossy_cobblestone')
    s.flat(36,-102,37,-102,'stone_brick_stairs[facing=south]')
    # 南岸东山外台肩原有砖基。补齐两块安山岩之间的单格凹口，侧蹬照旧。
    s.put(28,69,-78,'polished_andesite')


def houtian_bank_joinery(s):
    """样017-4-2、017-4-4与017-1-2。中桥宽、台西桥窄。护边、穿木和肩石推拟。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    # 中桥栏心相距四格。三对旧桩不迁，齐顶穿木两端露出栏外，水口不加脚。
    hx='stripped_spruce_log[axis=x]'
    hz='dark_oak_log[axis=z]'
    for v in range(-61,-36):
        pier=v in (-61,-50,-39)
        if pier or v in (-56,-44,-37):
            w=3 if pier or v==-37 else 2
            s.flat(-w,v,w,v,hx,69)
        for q in (-1,1):
            a,b=q*2,q*3
            # 两头石台各压一格边木，仍与横穿木外端相交。
            if not pier and v!=-37:
                s.put(b,69,v,hz if v in (-60,-40,-38) else 'air')
            s.put(b,70,v,'air')
            s.put(b,71,v,'air')
            if not pier and v not in (-56,-44,-37):
                s.put(a,69,v,hz)
            if pier or v==-37:
                s.put(a,70,v,'stripped_spruce_log')
                s.put(a,71,v,'dark_oak_slab')
            else:
                s.put(a,70,v,RAIL)
    # 岸线既定，北端留出折向明间的横路，南端收石肩承三格木面。
    s.flat(-3,-62,3,-62,hx,69)
    for q in (-1,1):
        s.put(q*2,69,-36,'polished_andesite')
        s.put(q*2,70,-36,'smooth_stone_slab')
        s.put(q*2,69,-35,'smooth_stone_slab')
        s.put(q*3,69,-36,'smooth_stone_slab')
        s.put(q*3,69,-35,'air')

    # 台西桥在部分分支中尚未合入。仅就已经存在的直桥做两侧窄板，
    # 不将图120西北斜桥「改窄」签移至此处。保留两处坡折和桥端石踏。
    if not all(at(21,70,v)=='spruce_planks' for v in (-52,-51,-50)) or at(19,69,-54)!='dark_oak_log[axis=x]':
        return
    for v in range(-60,-38):
        dist=min(v+60,-39-v)
        h=69+int(dist>=3)
        tie=dist in (0,6) or v==-50
        if tie:
            s.flat(19,v,23,v,FRAME+'[axis=x]' if v==-50 else hx,h)
        for a,q in ((19,1),(23,-1)):
            if not tie:
                s.put(a,h,v,'air')
            s.put(a,h+1,v,'air')
            s.put(a,h+2,v,'air')
            if dist==3:
                s.put(a,h-1,v,'air')
            elif not tie:
                s.put(a+q,h,v,hz)
            if dist in (0,6):
                s.put(a,h+1,v,'stripped_spruce_log')
                s.put(a,h+2,v,'dark_oak_slab')
            side='east' if q>0 else 'west'
            s.put(a+q,h+1,v,'spruce_trapdoor[open=true,facing='+side+']')


def houtian_northeast_plank(s):
    """样017-1-14东北木板桥。贴样017-4-2与二所样017-1-2均从东屋背后斜接土山岸。"""
    # 南头在三间东山之外，北头止在福园墙西的土山脚。与方台西另过横溪的桥分开。
    # 只圈回原水线中会受两端台脚膨胀影响的水格。桥心高于地基判定带，不必铺水矩形。
    s.b.water(s.x+33,s.z-101,s.x+33,s.z-97)
    for v,x,X in ((-83,25,28),(-82,23,26),(-81,23,24)):
        s.b.water(s.x+x,s.z+v,s.x+X,s.z+v)
    # 岸头以石承木。南端随原东山口，北岸较低，落两踏后向东下岸。
    stone='polished_andesite'
    s.f(25,67,-81,28,68,-79,BRICK)
    s.f(26,68,-78,28,68,-78,BRICK)
    s.flat(26,-81,27,-78,STONE,69)
    s.f(35,66,-100,38,68,-98,BRICK)
    s.f(36,66,-101,38,67,-101,BRICK)
    s.flat(36,-101,37,-101,STONE)
    s.put(38,68,-101,'stone_brick_stairs[facing=west]')
    s.flat(36,-100,37,-100,'stone_brick_stairs[facing=south]',69)
    s.flat(36,-99,37,-98,STONE,69)
    for u,v,k,face in ((26,-81,1,'north'),(36,-98,-1,'south')):
        s.flat(u,v+k,u+1,v+k,'spruce_stairs[facing='+face+']',70)
        for x in (u-1,u+2):
            s.flat(x,v,x,v+k,stone,69)
            s.put(x,70,v+k,stone)
            s.put(x,71,v+k,'smooth_stone_slab')
            s.put(x,69,v+2*k,stone)
    # 斜向边木按阶折相搭，转折点外让一格，不切入中间两列走板。
    run=(26,26,27,28,28,29,29,30,30,31,32,32,33,34,34,35,36,36)
    for i,u in enumerate(run):
        v=-81-i
        bent=i in (5,11)
        bearer=i in (0,17) or bent
        s.flat(u,v,u+1,v,'stripped_spruce_log[axis=x]' if bearer else 'spruce_planks',70)
        for x,a in ((u-1,run[max(0,i-1)]-1),(u+2,run[min(i+1,17)]+2)):
            s.flat(x,v,a,v,'dark_oak_log[axis=z]',70)
            s.flat(x,v,a,v,'spruce_fence',71)
            if bearer:
                # 两列木桩，北组外桩入岸。梁头与板面平齐，桥下不过横梁。
                s.f(x,64 if bent else 70,v,x,71,v,FRAME)
                s.put(x,72,v,'dark_oak_slab')


def study_island_edges(s):
    """样017-4-4的西北亭、东墙门和南边双桥。只取已存岛岸的干坡、桥板下的桩间。"""
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v) or 'air'

    # 亭脚退在岸上。东门出墙留土岸，图119朱线到门即止。散石仅为拾级，不续成甬路。
    # 构件会使合成器把相邻坡面推平。只锁定原干坡已有的两层土高，保留两处水边原线。
    for u,v,U,V,y in ((-46,-45,-45,-43,66),(-47,-42,-44,-42,66),(-47,-41,-44,-41,67),
                      (47,19,49,22,67),(50,19,50,22,66),(51,20,53,21,66)):
        s.b.land(s.x+u,s.z+v,s.x+U,s.z+V,y)
    for u,y,v,m in ((-46,68,-40,'cobblestone'),(-45,68,-40,'andesite'),
                    (-46,67,-42,'andesite'),(-45,67,-42,'cobblestone'),
                    (46,68,20,'andesite'),(46,68,21,'cobblestone'),
                    (50,67,20,'cobblestone'),(50,67,21,'andesite')):
        if at(u,y,v)=='air':
            s.put(u,y,v,m+'_slab')
    # 亭北原踏脚下收窄，门外由整石渐过渡到土和乱石。中间保留草地。
    for u,y,v,m in ((-46,68,-39,'andesite'),(-45,68,-39,STONE),(-44,68,-39,'andesite'),
                    (-46,67,-41,'tuff'),(-45,67,-41,'andesite'),
                    (39,68,20,'andesite'),(39,68,21,'tuff'),(40,68,20,'coarse_dirt'),
                    (44,68,21,'coarse_dirt'),(45,68,20,'tuff'),(45,68,21,'andesite'),
                    (47,67,20,'coarse_dirt'),(49,67,21,'andesite')):
        if at(u,y,v)=='air':
            s.put(u,y,v,m)

    # 图118、119定过溪方向，石印旧景见板下横木。行板面已有齐平端木，
    # 在四对现存水桩之间补一层薄横撑，两端短托。位置取实桩，榫法、截面均推拟。
    # 同一东桥在旧支稿末跨较偏西。按成对柱脚认梁位，不新增水下柱，不在干岸延伸。
    for v,centres in ((47,(-30,)),(56,(-35,35)),(65,(44,39))):
        for u in centres:
            if not all(at(u+a,y,v)==FRAME for a in (-3,3) for y in (65,68)):
                continue
            if not all(at(u+a,68,v)=='air' and at(u+a,69,v)!='air' for a in range(-2,3)):
                continue
            for a in range(-2,3):
                if abs(a)==2:
                    side='west' if a<0 else 'east'
                    m='spruce_stairs[half=top,facing='+side+']'
                else:
                    m='spruce_slab[type=top]'
                s.put(u+a,68,v,m)


def study_plank_toes(s):
    """样017-4-2、017-4-4和017-1-2。只收原河道内桥肩脚边的补土，横枕不移。"""
    # 南岛两斜桥在转岸处入水，东南桥外岸呈弧形。中桥前后岸接回原水线。
    # 这八格在底水之内、现有台肩之外，均无屋墙或护岸。保留两边真实土坡。
    for u,v in ((-34,44),(39,68),(39,69),(49,68),(6,-60),(7,-60),(-5,-39),(5,-39)):
        s.b.water(s.x+u,s.z+v,s.x+u,s.z+v)

    # 板桥斜错一格，回身边梁的板底原在草上。接既有肩石，端枕无需加桩。
    for u,v in ((-25,44),(24,49)):
        s.put(u,68,v,'andesite')
        s.put(u,67,v,'tuff')
    # 四道旧横枕下，石脚原在水面上方一层齐止。借原土体嵌石至水边。
    # 侧缘收短，不以通长砖基截溪。露石位置、大小和石种为推拟。
    for u,v,edge in ((-29,44,-1),(-38,63,1),(28,49,1),(44,68,-1)):
        for k,stone in enumerate(('tuff','mossy_cobblestone','andesite','stone','cobblestone','tuff'),-2):
            s.put(u+k*edge,66,v,stone)
        for k,stone in ((-1,'clay'),(0,'stone'),(2,'tuff')):
            s.put(u+k*edge,65,v,stone)


def study_south_joints(s):
    """样017-4-4两厢内端短框、东夹院错位的两处弧踏。槛楣高度及石木做法推拟。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    # 内廊尽端短框落在两柱之间，跟山外墙门分开。门槛与廊板齐平，侧梃只贴一面。
    sill='stripped_spruce_log[axis=x]'
    for q in (-1,1):
        u=q*16
        if at(u,69,24)==STONE and all(at(u,h,24)=='air' for h in range(70,74)):
            s.put(u,69,24,sill)
            s.put(u,73,24,'dark_oak_log[axis=x]')
            for v in (23,25):
                if at(u,73,v)=='air':
                    s.put(u,73,v,'spruce_slab[type=top]')
            s.f(u,70,24,u,72,24,'dark_oak_trapdoor[open=true,facing='+('west' if q>0 else 'east')+']')
        # 实墙下收台帮，正面四分长框下只留一根通槛。内地板仍用原板。
        for i in range(17,38):
            for v in (24,30):
                if at(q*i,69,v)!='spruce_planks':continue
                m=STONE if i in (17,23,30,37) else BRICK
                if v==30 and 24<=i<=29:m=sill
                s.put(q*i,69,v,m)
        for v in range(25,30):
            if at(q*37,69,v)=='spruce_planks':s.put(q*37,69,v,BRICK)

    # 值房第六间弧线出挑近廊端的两倍。外沿收窄，与甬路齐，标高仍只升一格。
    # 旧底在四分长框内仍排槛墙时，只把柱间这一口落到地面。已开收扇原样保留。
    if all(at(29,71,v)=='spruce_planks' and at(29,70,v)==BRICK for v in range(-1,3)):
        s.f(29,70,-1,29,72,2,'air')
        for v,side in ((-1,'south'),(2,'north')):
            s.f(29,70,v,29,72,v,'spruce_trapdoor[open=true,facing='+side+']')
        s.flat(29,-1,29,2,'dark_oak_log[axis=z]',73)
        s.flat(27,-1,27,1,'stone_brick_stairs[facing=east]',69)
    if at(27,69,0).startswith('stone_brick_stairs') and at(29,71,0)=='air':
        s.put(25,68,0,'polished_diorite')
        s.flat(26,-1,26,1,'polished_diorite')
        for v in (-2,2):
            s.put(26,69,v,'polished_andesite_slab')
        for v in (-1,0,1):
            s.put(27,69,v,'polished_diorite_stairs[facing=east]')
        s.flat(29,-1,29,2,'stripped_spruce_log[axis=z]',69)
        # 对面支路向南偏。廊门与柱脚不挪，踏步从原中线往南展一级宽。
        s.put(18,69,-2,'air')
        s.put(19,69,-1,'air')
        s.put(18,69,-1,'polished_andesite_slab')
        s.put(18,69,1,'polished_andesite')
        s.put(18,69,2,'stone_brick_stairs[facing=north]')
        s.put(19,69,2,'stone_brick_stairs[facing=west]')
        s.put(18,69,3,'polished_andesite_slab')
        s.flat(19,-1,20,-1,'gravel')
        s.flat(19,0,21,2,STONE)
        s.flat(19,1,21,1,'polished_andesite')

    # 签南三间为东宇取位之一。早画东墙白身下有一段矮脚，石色推拟，不另叠假山。
    if all(at(29,71,v)=='air' for v in (10,11,12)):
        for v in range(5,18):
            if at(29,69,v)=='spruce_planks':
                m='stripped_spruce_log[axis=z]' if 10<=v<=12 else STONE if v in (5,9,13,17) else BRICK
                s.put(29,69,v,m)
            if at(37,69,v)=='spruce_planks':
                s.put(37,69,v,STONE if v in (5,17) else BRICK)
            if at(37,70,v)==BRICK:
                s.put(37,70,v,'tuff' if v in (7,8,12,16) else 'andesite')

    # 干岸横枕托边梁，两端石座。斜桥落点依现有桥板截取，绝不从岸边向水面补跨。
    # 两桥同斜的底图没有接岸踏步。东桥仍按本身板轴落在干岸，不把错开的桥脚投到河里。
    east=((28,49),(44,68))
    if at(44,69,68)=='spruce_planks' and at(31,69,49)=='spruce_planks':
        east=((31,49),(43,72))
        for q in (-1,1):
            for a,v,f in ((26,37,'south'),(44,75,'north')):
                for k in range(-2,3):
                    u=q*a+k
                    if at(u,69,v)=='air' and at(u,69,38 if v==37 else 74)=='spruce_planks':
                        s.put(u,69,v,'spruce_stairs[facing='+f+']')
    for u,v in ((-29,44),(-38,63))+east:
        for k in range(-3,4):
            a=u+k
            top=at(a,69,v)
            if top not in ('spruce_planks','dark_oak_log[axis=z]',STONE,'polished_andesite'):continue
            if any(at(a,y,v)!='air' for y in (67,68)):continue
            s.put(a,67,v,'andesite' if abs(k)<3 else BRICK)
            s.put(a,68,v,'dark_oak_log[axis=x]' if abs(k)<3 else 'polished_andesite')
            if top=='spruce_planks':s.put(a,69,v,'stripped_dark_oak_log[axis=x]')


def houtian_shore_returns(s):
    """图118、119两处落岸。限已成桥台的干边，桥下水面、木桩、横梁不变。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    # 中桥桥台顶止在桩线。两端下脚原还各伸出一格整料，改接两岸的砾土。
    for v in (-60,-39):
        for u in (-4,4):
            if at(u,65,v)==at(u,67,v)=='andesite' and at(u,66,v) in ('cobblestone','tuff'):
                s.put(u,65,v,'gravel' if u*v>0 else 'clay')
                s.put(u,66,v,'tuff' if u*v>0 else 'mossy_cobblestone')
                s.put(u,67,v,'dirt')
    # 台西窄桥南脚的东西横道与值房背后的路相隔五格。接在原地面，
    # 避开东侧值房，留出西侧墙根与草肩，不把图119的修理朱线当石路边线。
    if at(21,69,-38)=='stone_brick_stairs[facing=north]' and at(21,68,-25)==BRICK:
        for v in range(-30,-25):
            for u in (19,20):
                if at(u,68,v)==at(u,69,v)=='air':
                    s.put(u,68,v,'gravel' if u==20 or (v+u)%3 else 'andesite')


def study_wall_doors(s):
    """样017-4-4。西门夹在两山之间，东口承接横向面路。东宇背墙不断。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v)
    post='stripped_spruce_log'
    # 值房南山与东宇北山之间留施工缝，东院界在此仍为一线。
    # 图上东墙边的短弯笔不与放墙门的矩形同例，不据此再开一道贯穿口。
    if all(at(37,72,v)==post for v in (3,5)):
        s.put(37,70,4,BRICK)
        s.f(37,71,4,37,73,4,PLASTER)
        s.put(37,74,4,SLAB)
    # 不从后墙入室。将原东台明南端一石收为单踏，墙缝封口后仍能从院外登檐下。
    if at(38,69,18)==STONE:
        s.put(38,69,18,'stone_brick_stairs[facing=north]')
    # 顺山房后檐。西口与台明齐平，门楣随台高一格。东口在院地上，口南北各留墙。
    beam='dark_oak_log[axis=z]'
    for q,j,y in ((-1,22,70),(1,20,69)):
        x=q*37
        if q<0:
            s.flat(-38,22,-38,23,'stone_brick_stairs[facing=east]',69)
            s.flat(-37,23,-36,23,STONE,69)
            s.put(-37,73,21,post)
            s.put(-37,74,22,SLATE)
        else:
            for v in (18,23):
                s.put(37,69,v,BRICK)
                s.f(37,70,v,37,72,v,PLASTER)
                if v==18:s.put(37,73,v,SLAB)
            for v in (19,22):
                s.put(x,69,v,STONE)
                s.f(x,70,v,x,72,v,post)
                s.put(x,73,v,SLATE)
            s.flat(x,j,x,j+1,SLATE,73)
            # 图119东口朱线横贯至南廊阶，路面较口宽。西边朱线只到廊前。
            s.flat(24,19,36,21,BRICK)
            s.flat(24,20,36,20,'polished_andesite')
            s.flat(36,20,38,21,STONE)
        s.flat(x,j,x,j+1,beam,y+3)
        for u in (x-1,x+1):
            s.flat(u,j,u,j+1,SLAB,73)
        # 小框两边木梃在墙厚内。外层只作窄边，不另附门扇、彩画。
        for v,f in ((j,'south'),(j+1,'north')):
            s.f(x,y,v,x,y+2,v,'spruce_trapdoor[open=true,facing='+f+']')


def study_north_bounds(s):
    """图119北界接值房山柱。墙口供现有游线穿行，亭西坡只收实测干地断步。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'
    def empty(u,h,v,m):
        if at(u,h,v)=='air':
            s.put(u,h,v,m)

    # 北侧横线从西值房顶头到殿西柱，东面只接到附屋。两处缺口均为保通推拟。
    # 旧支稿没有东北附屋，沿同一直线接到东值房。后接的梁头、台明及既有柱脚优先。
    v=-29
    east_end=21 if at(21,71,v)==PLASTER else 29
    for lo,hi,left,right in ((-29,-15,-25,-21),(15,east_end-1,18,21)):
        for u in range(lo,hi+1):
            if left<u<right:
                empty(u,68,v,'polished_andesite')
                empty(u,72,v,'spruce_log[axis=x]')
            else:
                empty(u,69,v,STONE if u in (left,right) else BRICK)
                for h in (70,71,72):
                    empty(u,h,v,FRAME if u in (left,right) else PLASTER)
            empty(u,73,v,SLATE if left<=u<=right else SLAB)
        # 柱外薄檐只到门肩，和原殿梁、附屋墙顶分开。
        for u in range(left,right+1):
            for w in (v-1,v+1):
                empty(u,73,w,SLAB)
        for u in (left,right):
            empty(u,74,v,SLAB)
    # 东口东旁已有附屋墙，保全其表面。接梁只靠墙身。
    # 朱线从廊阶向南转，不向北延成整条砖路。缺口用散砾与原路接平。
    for start,stop in ((-24,-22),(19,20)):
        for u in range(start,stop+1):
            for w in (-30,-28,-27,-26):
                empty(u,68,w,'gravel' if (u+w)%4 else 'coarse_dirt')

    # 四方亭沿原柱线，南阶下收散踏。西面只做浅色台帮转角，不移坐栏或加穿口。
    if at(-48,70,-33)=='dark_oak_fence':
        for w in (-36,-30):
            empty(-49,70,w,'polished_andesite_slab')
        for u,w,m in ((-46,-27,'andesite'),(-45,-27,STONE),(-44,-27,'andesite'),
                      (-45,-26,'gravel'),(-44,-26,'tuff'),(-43,-26,'coarse_dirt')):
            empty(u,68,w,m)

    # 亭西干岸，按原地面两道坎分级。只固定低踏与邻格的原有土高，不延伸入水。
    for a,b,c,e,y in ((-68,-35,-66,-35,66),(-65,-35,-63,-35,67),
                      (-69,-34,-67,-33,66),(-66,-34,-64,-34,67),
                      (-66,-33,-65,-33,67),(-68,-32,-68,-32,66),
                      (-67,-32,-66,-32,67)):
        s.b.land(s.x+a,s.z+b,s.x+c,s.z+e,y)
    for u,h,w,m in ((-67,67,-34,'andesite'),(-67,67,-33,'cobblestone'),
                    (-63,68,-34,'cobblestone'),(-64,68,-33,'andesite')):
        empty(u,h,w,m+'_slab')


def study_door_rhythm(s):
    """样017-4-4。短框、四分长框分开收口。短划的槛窗与格心推拟。"""
    post='stripped_spruce_log'
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    def leaf(u,v,f,h=70):
        side='[open=true,facing='+f+']'
        s.put(u,h,v,'dark_oak_trapdoor'+side)
        s.f(u,h+1,v,u,h+2,v,'spruce_trapdoor'+side)

    # 两顺山房明间南面四分，楣下两端随收扇留木，北面明间短画随邻间取高窗。
    for q in (-1,1):
        if all(at(q*i,71,30)==post for i in (17,23,30,37)):
            for i in (24,29):
                s.put(q*i,73,30,FRAME)
            s.f(q*26,72,24,q*27,73,24,GLASS)

    # 东列六间。北山横屋、第四间南隔均取小口，不照第六间长框。
    if at(23,71,-24)==post and at(20,71,-7)==FRAME:
        for i in (22,28):
            s.put(i,70,-24,'polished_andesite')
            s.f(i,71,-24,i,72,-24,GLASS)
            s.put(i,73,-24,'spruce_trapdoor[open=true,facing=south]')
        for a,f in ((-1,'east'),(1,'west')):
            leaf(25+a,-24,f)
            leaf(22+a,-7,f,69)
        s.flat(24,-24,26,-24,'brown_stained_glass_pane',73)
        s.put(29,70,-29,STONE)
        s.f(29,71,-29,29,73,-29,post)

    # 第二、四间短框，两边各收一扇。第六间双弧对四分长框，原北柱被门框盖住，复其础及横梁。
    if at(29,71,-18)==post and at(29,71,-7)==post and at(29,71,3)==post:
        # 不压尚未改门的旧支稿第五间，也不在实墙上单挂薄扇。
        for v in (-17,-6):
            if any(at(29,71,i)=='air' for i in range(v,v+4)):
                continue
            s.flat(29,v,29,v+3,'polished_andesite',70)
            s.f(29,71,v,29,72,v+3,GLASS)
            s.flat(29,v,29,v+3,'spruce_trapdoor[open=true,facing=west]',73)
            s.flat(29,v,29,v+3,'spruce_log[axis=z]',74)
        for j in (-21,-10,0):
            if any(at(29,71,j+i)!='air' for i in (-1,0,1)):
                continue
            for a,f in ((-1,'south'),(1,'north')):
                k=j+2*a
                if at(30,70,k).startswith('spruce_trapdoor'):
                    s.f(30,70,k,30,73,k,'air')
                if j:
                    leaf(29,j+a,f)
                else:
                    v=-1 if a<0 else 2
                    for u in (29,30):
                        leaf(u,v,f)
            if j==0:
                s.put(29,70,-2,STONE)
                s.f(29,71,-2,29,73,-2,post)
                s.put(29,74,-2,'spruce_log[axis=x]')
                s.put(29,69,2,STONE)
                s.put(29,73,2,'brown_stained_glass_pane')

    # 早绢本西北亭下檐两侧有窄格，口上横带不断。沿用格意，亭下视线及临溪坐栏均留空。
    if at(-48,71,-36)==post and at(-42,71,-30)==post:
        for q in (-1,1):
            for i in (-1,0,1):
                for u,v,f in ((3*q,i,'east' if q>0 else 'west'),(i,3*q,'south' if q>0 else 'north')):
                    if at(-45+u,73,-33+v)=='air':
                        s.put(-45+u,73,-33+v,'oak_trapdoor[open=true,facing='+f+']')


def qianchui_creek_detail(s):
    # 图118、119西值房。后墙不移，前柱收一格，三门留在北起二、五、八间。
    lines=(-29,-24,-18,-13,-7,-1,5,10,16,21)
    s.f(-30,70,-29,-29,73,21,'air')
    for v in lines:
        s.put(-30,70,v,STONE)
        s.f(-30,71,v,-30,73,v,'stripped_spruce_log')
        s.flat(-37,v,-29,v,'spruce_log[axis=x]',74)
        s.put(-29,73,v,'spruce_stairs[facing=west,half=top]')
    for k,(a,b) in enumerate(zip(lines,lines[1:]),1):
        j=(a+b)//2
        s.f(-30,74,a+1,-30,74,b-1,'spruce_log[axis=z]')
        if k in (2,5,8):
            s.f(-30,69,j-1,-30,69,j+1,STONE)
            for q in (-1,1):
                s.f(-30,70,j+2*q,-30,73,j+2*q,FRAME)
                f='south' if q>0 else 'north'
                s.f(-31,70,j+2*q,-31,72,j+2*q,f'spruce_trapdoor[facing={f},open=true]')
                s.put(-31,73,j+2*q,WOOD)
            s.f(-30,73,j-1,-30,73,j+1,'brown_stained_glass_pane')
        else:
            s.f(-30,70,a+1,-30,70,b-1,'polished_andesite')
            s.f(-30,71,a+1,-30,72,b-1,GLASS)
            s.f(-30,73,a+1,-30,73,b-1,'spruce_trapdoor[facing=east,open=true]')
            if not (a+b)%2:
                s.f(-30,71,j,-30,73,j,'stripped_spruce_log')
    # 中天景物两山小卷，保留穿廊口，明间两肩作收扇，次间槛窗。
    for q,f in ((-1,'west'),(1,'east')):
        for v in (-26,-22,-18,-14):
            s.flat(16*q,v,17*q,v,'spruce_log[axis=x]',74)
            s.put(16*q,73,v,f'spruce_stairs[facing={f},half=top]')
        for v in (-24,-16):
            s.f(17*q,70,v-1,17*q,70,v+1,'polished_andesite')
            s.f(17*q,71,v-1,17*q,72,v+1,GLASS)
            s.f(17*q,73,v-1,17*q,73,v+1,f'spruce_trapdoor[facing={f},open=true]')
            s.f(17*q,71,v,17*q,73,v,'stripped_spruce_log')
        for v,side in ((-21,'south'),(-19,'north')):
            s.f(17*q,70,v,17*q,72,v,f'spruce_trapdoor[facing={side},open=true]')


def zhongtian_rear_sill(s):
    # 图119南明间四分门记，北五间同记。北明间按相邻槛窗拟，出溪边改经两山。
    s.f(-2,70,-25,2,70,-25,'polished_andesite')
    s.f(-2,71,-25,2,72,-25,GLASS)
    s.f(-2,73,-25,2,73,-25,'spruce_trapdoor[facing=north,open=true]')
    s.f(0,71,-25,0,73,-25,'stripped_spruce_log')
    s.f(-2,74,-25,2,74,-25,'spruce_planks')


def qianchui_south_range(s):
    """样017-4-4。顺山房外山与值房背墙同线。两条面路分接三道弧口。"""
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v)

    post='stripped_spruce_log'
    px,pz='spruce_log[axis=x]','spruce_log[axis=z]'
    for q in (-1,1):
        # 图119全院两道外皮与前殿外山双重套准。内山不动，三间合二十格。
        if any(at(q*j,71,30)!=post for j in (17,22,28,33)):
            continue
        # 沿本屋原瓦面延至外山，端脊、排山收头只在新山面保留。
        field={(y,v):at(q*32,y,v) or 'air' for y in range(75,80) for v in range(23,32)}
        end={(y,v):at(q*33,y,v) or 'air' for y,v in field}
        for i in (22,28,33,34,35,36,37):
            for (y,v),state in (end if i==37 else field).items():
                s.put(i*q,y,v,state)
        # 门后北通道不移。外山吞并原墙头与西侧抵墙的空阶，不碰溪边树石。
        s.flat(18*q,24,37*q,30,'spruce_planks',69)
        s.flat(18*q,31,37*q,31,STONE,69)
        s.flat(38*q,24,38*q,31,STONE)
        s.f(18*q,70,24,37*q,74,30,'air')
        s.flat(37*q,25,37*q,29,BRICK,70)
        s.f(37*q,71,25,37*q,73,29,PLASTER)
        s.flat(37*q,24,37*q,30,pz,75)
        for v in (23,31):
            s.f(21*q,73,v,33*q,74,v,'air')
            s.put(37*q,74,v,pz)
            s.put(37*q,73,v,'dark_oak_stairs[half=top,facing='+('south' if v==23 else 'north')+']')
            for i in (23,30):
                s.put(q*i,74,v,pz)
                s.put(q*i,73,v,'dark_oak_stairs[half=top,facing='+('south' if v==23 else 'north')+']')
                for j in (-1,1):
                    s.put(q*(i+j),74,v,'dark_oak_stairs[half=top,facing='+('west' if j*q>0 else 'east')+']')
        for v in (24,30):
            s.flat(q*18,v,q*36,v,px,74)
            s.flat(q*18,v,q*36,v,BRICK,70)
            s.f(q*18,71,v,q*36,73,v,PLASTER)
            for i in (23,30,37):
                s.put(i*q,70,v,STONE)
                s.f(i*q,71,v,i*q,73,v,post)
        for i in (23,30,37):
            s.flat(i*q,24,i*q,30,pz,74)
            s.flat(i*q,24,i*q,30,pz,75)
        # 北墙次间各一短划，近内山另有窄记。保留背面小窗，不据此开穿堂门。
        for i in (18,20,21,33,34):
            s.f(i*q,72,24,i*q,73,24,GLASS)
        # 南檐明间四格，窗下灰槛。内两扇收开，原两道入室脚位不压柱。
        for lo,hi in ((18,22),(31,36)):
            s.flat(q*lo,30,q*hi,30,'polished_andesite',70)
            s.flat(q*lo,31,q*hi,31,'polished_andesite',69)
            for i in range(lo,hi+1):
                if i in (20,33,34):
                    s.f(q*i,71,30,q*i,73,30,post)
                else:
                    s.f(q*i,71,30,q*i,72,30,GLASS)
                    s.put(q*i,73,30,'spruce_trapdoor[open=true,facing=south]')
        s.f(q*24,70,30,q*29,72,30,'air')
        s.flat(q*24,30,q*29,30,'brown_stained_glass_pane',73)
        for i in (24,29):
            leaf='[open=true,facing='+('east' if (i-26.5)*q<0 else 'west')+']'
            for v in (29,30):
                s.put(i*q,70,v,'dark_oak_trapdoor'+leaf)
                s.f(i*q,71,v,i*q,72,v,'spruce_trapdoor'+leaf)
            s.put(q*i,73,29,FRAME)
            s.flat(q*i,29,q*i,30,pz,74)
        s.flat(q*23,32,q*29,32,'air',69)
        # 西侧近石，踏步退收一列，避免引人钻入低石下。
        last=27 if q<0 else 29
        s.flat(q*24,32,q*last,32,'stone_brick_stairs[facing=north]',69)
        s.flat(q*24,33,q*last,33,STONE)
        # 案、坐凳和灯承原稿，按新开间移位。图无家具清单。
        s.flat(q*19,25,q*21,25,WOOD,70)
        s.put(q*20,70,25,'spruce_stairs[half=top,facing=north]')
        for i,mat in ((19,'gray_carpet'),(20,'white_carpet'),(21,'birch_slab')):
            s.put(q*i,71,25,mat)
        s.put(q*20,70,26,'dark_oak_stairs[facing=south]')
        s.flat(q*32,25,q*35,25,WOOD,70)
        for i in (32,35):
            s.put(q*i,71,25,'spruce_slab')
        s.flat(q*33,25,q*34,25,'light_gray_carpet',71)
        s.flat(q*23,28,q*30,28,px,74)
        s.put(q*26,73,28,'lantern[hanging=true]')

        # 图119面路两端折向廊，中段岔入。肩石退半级，外排踏步顺转角收圆。
        for v in (-20,0,19):
            for j in (-1,1):
                s.put(q*18,69,v+j,'stone_brick_stairs[facing='+('south' if j<0 else 'north')+']')
                s.put(q*18,69,v+2*j,'polished_andesite_slab')
            s.flat(q*19,v-1,q*19,v+1,'stone_brick_stairs[facing='+('west' if q>0 else 'east')+']',69)
            s.flat(q*19,v-1,q*22,v+1,STONE)
            s.flat(q*19,v,q*22,v,'polished_andesite')
        for v in range(-21,21):
            if min(abs(v-j) for j in (-20,0,19))>1 and not (q>0 and abs(v+7)<=1):
                for a in (21,23):
                    s.put(q*a,68,v,'andesite')
            if v in (-21,20):
                s.flat(q*20,v,q*23,v,STONE)
    # 东值房第六间外双弧比另两门出挑更远。中央三列踏步留原位。
    for v in (-2,2):
        s.put(27,69,v,'polished_andesite_slab')
        s.flat(25,v,26,v,'andesite')
    for v in (-1,1):
        s.put(28,69,v,'stone_brick_stairs[facing='+('south' if v<0 else 'north')+']')
    s.flat(24,0,26,0,'polished_andesite')


def houtian_roof(s, x, z, w, depth, bays, style, roof, h):
    """只取本组新进深在旧木构中的屋顶，里槽、柱缝、落地门槛在本地处理。"""
    from voxel import B
    cap=B()
    hall(cap,0,69,0,w,depth,bays=bays,levels=1,roof=roof,style=style,
         facing='s',base=1,h=h,overhang=1,interior=False)
    for (u,y,v),mat in cap.blocks.items():
        if y<69+h:continue
        if bays==5:
            # 卷棚默认放大明间，脊下穿枋改与北殿五个等间对齐。
            if y==76 and v>=5 and abs(u)<=3:continue
            if abs(u) in (3,4) and mat.startswith(('spruce_log','stripped_warped_stem','dark_prismarine')):
                if abs(u)==4:u=3 if u>0 else -3
                elif mat.startswith('dark_prismarine'):continue
        s.put(x+u,y,z+v,mat)


def houtian_north_reach(s):
    """样017-4-2，保留前廊、桥头、额面。北墙及北廊后退两格，合五间贴样。"""
    Z='spruce_log[axis=z]'
    cols=(-19,-13,-7,-1,5,11)
    # 旧北廊、北门、短榻、案窗依原顺序向北挪。只动本组柱列之间。
    for v in range(-76,-70):
        for u in range(-19,12):
            for y in range(69,76):
                mat=s.b.get(s.x+u,y,s.z+v)
                s.put(u,y,v-2,mat or 'air')
    s.flat(-20,-78,12,-78,BRICK,68)
    s.flat(-20,-78,12,-78,STONE,69)
    for u in (-20,12):
        s.flat(u,-77,u,-75,STONE,69)
    s.f(-19,70,-72,11,74,-71,'air')
    for u in cols:
        s.flat(u,-74,u,-67,Z,75)
        if u in (-19,11):
            s.flat(u,-72,u,-71,BRICK,70)
            s.f(u,71,-72,u,74,-71,PLASTER)
            s.f(u,71,-72,u,72,-72,GLASS)
            s.f(u,71,-71,u,73,-71,'stripped_spruce_log')
            s.f(u,71,-70,u,73,-70,PLASTER)
            s.f(u,71,-69,u,72,-69,GLASS)
        else:
            s.flat(u,-73,u,-68,WOOD,74)
        if u in (-13,5):
            s.flat(u,-72,u,-70,WOOD,69)
    # 不给北屋复建已撤的三间小楼及爬山廊。前檐题额上两列托木、边框原位。
    s.f(-20,76,-78,12,80,-67,'air')
    for a,b in ((-20,-8),(0,12)):
        s.f(a,76,-66,b,80,-64,'air')
    s.f(-7,77,-66,-1,80,-64,'air')
    houtian_roof(s,-4,-71,31,13,5,'study','juan',7)
    # 北檐外多出一条临岸台明，短端可转入原西阶及东夹廊。
    for u in (-19,-13,-7,-1,5,11):
        s.put(u,70,-78,STONE)
        s.put(u,71,-78,'smooth_stone_slab')
    for a,b in zip(cols,cols[1:]):
        s.flat(a+1,-78,b-1,-78,'spruce_fence',70)


def houtian_east_return(s):
    """图118，北退的东三间南留前廊，东山出小口，转南登台。"""
    X,Z='spruce_log[axis=x]','spruce_log[axis=z]'
    post='stripped_spruce_log'
    # 北岛干岸至此止。东三间不向北溪添地，利用原东墙口踏上石道。
    s.f(13,70,-78,25,78,-70,'air')
    s.flat(13,-78,25,-78,BRICK,68)
    s.flat(13,-78,25,-72,BRICK,69)
    s.flat(14,-77,24,-75,'spruce_planks',69)
    s.flat(13,-73,25,-70,'polished_andesite',69)
    for v in (-78,-74,-72):
        s.flat(13,v,25,v,X,74)
        for a in (13,17,21,25):
            s.put(a,70,v,STONE)
            s.f(a,71,v,a,73,v,post)
    for a in (13,17,21,25):
        s.flat(a,-78,a,-72,Z,74)
        if a==25:continue
        s.flat(a+1,-78,a+3,-78,BRICK,70)
        s.f(a+1,71,-78,a+3,73,-78,PLASTER)
        if a==17:continue
        s.flat(a+1,-74,a+3,-74,BRICK,70)
        s.f(a+1,71,-74,a+3,72,-74,GLASS)
        s.f(a+2,71,-74,a+2,72,-74,post)
        s.flat(a+1,-74,a+3,-74,WOOD,73)
    for a in (13,25):
        s.flat(a,-77,a,-75,BRICK,70)
        s.f(a,71,-77,a,73,-75,PLASTER)
    s.f(25,70,-77,25,72,-76,'air')
    s.flat(25,-77,25,-76,Z,73)
    s.flat(14,-77,16,-77,WOOD,70)
    s.put(15,71,-77,'spruce_slab')
    s.flat(18,-74,20,-74,X,69)
    s.flat(18,-74,20,-74,X,73)
    s.flat(17,-76,21,-76,X,74)
    s.put(19,73,-76,'lantern[hanging=true]')
    # 西接短廊。廊与前后檐相交处留口，不把东院再隔出一间。
    s.flat(12,-77,12,-71,STONE,69)
    s.flat(12,-77,12,-66,Z,74)
    s.flat(12,-77,12,-66,SLATE,75)
    s.flat(13,-71,13,-66,SLATE,75)
    s.flat(13,-71,13,-66,Z,74)
    s.put(13,70,-69,STONE)
    s.f(13,71,-69,13,73,-69,FRAME)
    s.flat(13,-70,13,-69,SLAB,76)
    houtian_roof(s,19,-75,13,7,3,'service','gable',6)
    for u in (13,17,21,25):
        s.put(u,74,-71,'dark_oak_stairs[half=top,facing=north]')


def houtian_waterside(s):
    """样017-4-2 东侧阶道直抵方台，临溪低槛。台高沿原站位推拟。"""
    rock='polished_andesite'
    # 从东山转南，台面较出入口高五格，九格步程分十个半级。
    s.f(26,70,-77,29,76,-66,'air')
    s.f(25,70,-71,25,73,-66,'air')
    s.flat(26,-77,29,-75,STONE,69)
    s.flat(26,-77,28,-76,rock,69)
    # 踏道起点外侧照旧衔接东岸草地，保留原可行位置。矮踏为通行折算。
    s.flat(29,-77,29,-76,'stone_brick_stairs[facing=west]',69)
    s.flat(28,-77,29,-77,BRICK,68)
    s.put(30,68,-77,'stone_brick_stairs[facing=west]')
    s.put(29,70,-75,rock)
    for i in range(9):
        v=-74+i
        h=70+(i+1)//2
        s.f(25,69,v,29,h-1,v,BRICK)
        if i==0:
            tread='stone_brick_stairs[facing=south]'
        elif i%2:
            tread='smooth_stone_slab'
        else:
            tread=STONE
        s.flat(26,v,28,v,tread,h)
        # 侧带不占三列通口，收在东房檐下。
        for u in (25,29):
            if u==25 and v<=-72:continue
            s.f(u,h,v,u,h+1,v,rock)
    # 平面近方。侧墙与南面回墙在平台西北角收头，台上仍向西南见水。
    s.f(24,67,-65,30,73,-59,BRICK)
    s.flat(24,-65,30,-59,rock,74)
    s.flat(25,-64,29,-60,STONE,74)
    s.flat(24,-65,30,-59,'air',75)
    for a in (24,30):
        s.flat(a,-65,a,-59,'smooth_stone_slab',75)
        for v in (-65,-59):
            s.put(a,75,v,rock)
    s.flat(25,-59,29,-59,'smooth_stone_slab',75)
    for a in (25,29):
        s.put(a,75,-65,rock)
        s.put(a,76,-65,'smooth_stone_slab')
    s.flat(30,-64,30,-60,rock,75)
    for v in (-64,-60):
        s.put(30,76,v,'smooth_stone_slab')
    for u in (24,30):
        s.flat(u,-64,u,-60,rock,73)
    s.flat(24,-59,30,-59,rock,73)
    for u in (24,30):
        s.f(u,68,-59,u,73,-59,rock)


def qianchui_islands(s):
    # 样017-4-2、017-4-4。南岛两座五间殿夹一内庭，值房在廊外。
    s.land(-39,-35,40,39)
    s.land(-51,-37,-38,-29)
    s.land(-22,-75,27,-65)
    s.flat(-2,-35,2,43,BRICK)
    s.flat(-29,34,29,38,STONE)
    s.flat(-35,-34,35,-31,'gravel')
    for q in (-1,1):
        s.flat(q*17,-20,q*30,23,'gravel')
    qianchui_walk(s)
    shunshan_pair(s)
    qianchui_duty(s)
    # 图119东值房以南三间依第205页考订作东宇，向西对游廊。背龛不穿门。
    s.room(33,11,13,9,3,'w','study','gable',furniture=False,eave=1)
    s.flat(39,8,39,14,'air',69)
    s.flat(37,6,37,16,BRICK,70)
    s.f(37,71,6,37,73,16,PLASTER)
    for v in (5,9,13,17):
        for u in (29,37):
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,73,v,'stripped_spruce_log')
    for v in (6,14):
        s.f(29,71,v,29,72,v+2,GLASS)
        s.flat(29,v,29,v+2,'dark_oak_log[axis=z]',73)
    # 东面贴院界，收成实墙。西面两次间夹明间，两扇收向内侧。
    s.flat(29,10,29,12,'spruce_log[axis=z]',73)
    for v in (9,13):
        face='north' if v==9 else 'south'
        s.f(30,70,v,30,72,v,'spruce_trapdoor[open=true,facing='+face+']')
    # 孔子神龛。#6 页74正文及注三、#570 页112。联文另本有异，仅示两侧木联板。
    s.f(36,70,8,36,74,14,WOOD)
    s.f(36,71,10,36,72,12,'red_terracotta')
    s.flat(36,10,36,12,'dark_oak_log[axis=z]',73)
    s.flat(34,9,35,13,WOOD,70)
    for v in (9,13):
        s.f(35,71,v,35,73,v,FRAME)
        s.f(34,71,v,34,73,v,'mangrove_trapdoor[open=true,facing=west]')
        s.flat(34,v,35,v,'spruce_log[axis=x]',74)
        s.put(33,74,v,'dark_oak_stairs[half=top,facing=east]')
    # 檐在匾上，楣退至衬板。匾前至两联之间不压低梁。
    s.flat(34,10,34,12,'dark_oak_slab[type=top]',75)
    s.f(35,71,11,35,72,11,'stripped_spruce_log')
    s.b.plaque(s.x+35,74,s.z+11,'斯文在茲',facing='west')
    # 木主与供案承旧稿。中一炉、两旁息烛为供具示意，未见东宇陈设清单。
    for v in (10,12):
        s.put(33,70,v,'dark_oak_stairs[half=top,facing=east]')
        s.put(33,71,v,'red_candle')
    s.put(33,70,11,'dark_oak_slab[type=top]')
    s.put(33,71,11,'flower_pot')
    # 保留图119廊外南北面路，石铺只入阶前。两侧肩石不挤占门宽。
    s.flat(16,7,17,13,STONE)
    s.flat(25,10,28,12,STONE)
    for v in (9,13):
        s.flat(25,v,28,v,'polished_andesite')
        s.put(27,69,v,'polished_andesite_slab')
    qianchui_hall(s,0,24,0)
    qianchui_hall(s,0,-20,1)
    path_stones(s,0,-11,15)
    for q in (-1,1):
        s.tree(q*10,q*7,5+q,True,7)
        s.rock(q*8,-q*7,4,q)
        # 廊内板底连续，避开穿入的树叶。
        s.flat(q*16,-26,q*16,24,'spruce_log[axis=z]',74)
    houtian_court(s)
    # 临水的木桥头错开殿门与桥轴，避免填溪。
    s.flat(-7,-64,8,-62,'spruce_planks',69)
    for u in (-7,8):
        s.f(u,61,-62,u,70,-62,FRAME)
        s.flat(u,-64,u,-62,RAIL,70)
    # 图119西北隅另题四方亭。面水一侧不挪岸，亭基退至西值房后的干地。
    s.flat(-48,-34,-33,-32,'gravel')
    study_water_kiosk(s)
    for i in range(4):
        s.rock(-42-i*5,-20+round(3*sin(i)),6+i%3,i)
        u,v=((-41,-25),(-51,-24),(-54,-32),(-60,-28))[i]
        s.tree(u,v,31+i,tall=8)
    s.flat(-3,-61,3,-37,'spruce_planks',69)
    for x in (-3,3):
        s.flat(x,-61,x,-37,RAIL,70)
        for z in (-61,-50,-39):
            s.f(x,61,z,x,70,z,FRAME)
    s.b.water(s.x-4,s.z-55,s.x+4,s.z-46)
    houtian_thresholds(s)
    houtian_bridgeheads(s)
    s.mark('前垂天贶',0,41)
    study_sides(s)
    study_boards(s)
    study_side_ports(s)
    study_lights(s)
    study_span_joinery(s)


def fuyuan_bays(s,z,depth,east):
    """样017-1-2。正房五间，同一道进深梁从檐柱通到内柱。"""
    # 明间两柱在中线外三格。收去通用屋架多出的一道偏梁，随柱线移上架，贯通的檩不动。
    reach=depth+3
    for q in (-1,1):
        old,now=q*4,q*3
        for v in range(z-reach+1,z+reach):
            if s.b.get(s.x+old,75,s.z+v)=='spruce_log[axis=z]':
                s.put(old,75,v,'air')
            for y in (76,77,78):
                m=s.b.get(s.x+old,y,s.z+v)
                if m in ('spruce_log[axis=z]','stripped_warped_stem') and s.b.get(s.x+now,y,s.z+v) in (None,'air'):
                    s.put(now,y,v,m)
                    s.put(old,y,v,'air')
        # 梁头与柱心相齐。西所前进南檐留出五格额面，勿让内侧挑木挡字。
        for side in (-1,1):
            v=z+side*(reach+1)
            s.put(old,74,v,'air')
            s.put(q*5,75,v,'air')
            s.put(now,74,v,'dark_oak_stairs[facing='+('north' if side>0 else 'south')+',half=top]')
            s.put(now,75,v,'dark_prismarine')
            s.put(old,75,v,'dark_oak_stairs[facing='+('west' if q>0 else 'east')+',half=top]')
            if east or z!=35 or side<0:
                s.put(q*2,75,v,'dark_oak_stairs[facing='+('east' if q>0 else 'west')+',half=top]')


def fuyuan_front_walls(s):
    """样017-1-2东西所。各两条无门短墙都从前厢南耳收至倒座中间靠院心的一边。"""
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v) or 'air'

    for q in (-1,1):
        u=q*21
        # 先认倒座北面点窗和两侧门。两版厢房山面相差一格，按实际山柱收头。
        if not (at(u,71,82)==at(u,72,82)==GLASS and at(23*q,71,82)==FRAME):
            continue
        if at(22*q,71,75)==FRAME:
            end=75
        elif at(22*q,71,74)=='stripped_warped_stem':
            end=74
        else:
            continue
        if not all(at(u,71,v) in ('air',PLASTER) for v in range(end,82)):
            continue
        # 里侧窗口余格保留。墙尽头做实梃，避免隔墙正顶透格。砖脚、灰面和封头均推拟。
        s.f(u,71,82,u,72,82,'stripped_spruce_log')
        for v in range(end,82):
            if v!=81:
                if at(u,69,v) in ('air',STONE):
                    s.put(u,69,v,BRICK)
                s.put(u,73,v,SLATE if v==end else SLAB)
            s.put(u,70,v,'andesite')
            s.f(u,71,v,u,72,v,BRICK if v in (end,81) else PLASTER)
        if at(u,74,end)=='air':
            s.put(u,74,end,SLAB)


def fuyuan_passage_jambs(s,east):
    """正房耳房南接厢房处，按短截痕在原门口收薄木框。西所中进东线不清，留原口。"""
    for u in (-21,21):
        for v in (-6,42):
            if not east and u==21 and v==-6:
                continue
            # 仅在已有墙框、通高留空的门内收边。图上未详门轴，薄板不伸入侧道。
            x,t=s.x+u,s.z+v
            if not all(s.b.get(x,71,i)==FRAME for i in (t-1,t+2)):
                continue
            if all(s.b.get(x,72,i)=='dark_oak_log[axis=z]' and
                   all(s.b.get(x,y,i) in (None,'air') for y in (69,70,71)) for i in (t,t+1)):
                for j,face in ((v,'south'),(v+1,'north')):
                    s.f(u,69,j,u,71,j,'spruce_trapdoor[facing='+face+',open=true]')


def fuyuan_rooms(s,z,j,east):
    """图120三进正房。穿堂与东西耳房通道保留，细部依皇子居所性质分进推配。"""
    depth=5 if j==1 else 4
    fuyuan_bays(s,z,depth,east)
    # 前后各廊四尺。内柱线退入三格，通廊尽端不以山墙封死。
    for u in range(-15,16):
        post=(u+15)%6==0
        for sign in (-1,1):
            line=z+sign*depth
            edge=line+3*sign
            if not post:
                s.f(u,70,edge,u,73,edge,'air')
            else:
                s.f(u,71,edge,u,73,edge,'stripped_warped_stem')
                s.put(u,70,edge,STONE)
            for t in (1,2):
                s.f(u,70,line+t*sign,u,74,line+t*sign,'air')
            s.put(u,74,edge,'dark_prismarine')
            s.put(u,75,edge,'spruce_log[axis=x]')
            # 两面明间，柱间中三格走通，次梢间留槛窗。
            s.put(u,74,line,'spruce_planks')
            s.put(u,75,line,'spruce_log[axis=x]')
            if post:
                s.put(u,70,line,STONE)
                s.f(u,71,line,u,74,line,FRAME)
                s.flat(u,line,u,edge,'spruce_log[axis=z]',75)
            elif abs(u)<2:
                s.f(u,70,line,u,73,line,'air')
            elif abs(u)==2:
                s.f(u,70,line,u,73,line,WOOD)
            else:
                s.put(u,70,line,BRICK)
                s.put(u,71,line,'spruce_planks')
                s.f(u,72,line,u,73,line,GLASS if u%6 else FRAME)
    for q in (-1,1):
        # 居室分缝从明间渐次退进。正中留三格横路，两耳旁不再排通高书格。
        for a in ((3,) if j==0 else (3,9)):
            u=q*a
            s.flat(u,z-depth,u,z+depth,'dark_oak_log[axis=z]',75)
            s.flat(u,z-1,u,z+1,'spruce_planks',74)
            for t in (-1,1):
                s.f(u,70,z+2*t,u,74,z+(depth-1)*t,'spruce_planks')
                s.f(u,71,z+2*t,u,74,z+2*t,FRAME)
                if j==0 or (j==1 and a==3):
                    s.put(u,72,z+3*t,GLASS)
                    s.put(u,73,z+3*t,GLASS)
        # 梢间穿入耳房，两侧收成木口。
        for t in (-1,1):
            s.f(q*15,70,z+2*t,q*15,73,z+2*t,FRAME)
        s.flat(15*q,z-2,15*q,z+2,'dark_oak_log[axis=z]',74)
        # 西所前、中进东耳前后各有一带分格，其余南口短而偏向正房。
        # 东所不详，保留通例门宽。各耳原有山面横路留通。
        wide=not east and q==1 and j<2
        v=z+4
        if not east and not wide:
            s.put(q*20,70,v,BRICK)
            s.f(q*20,71,v,q*20,72,v,GLASS)
        for i,f in ((18,q),(20 if east or wide else 19,-q)):
            fuyuan_leaf(s,i*q,v,'east' if f>0 else 'west')
        if wide:
            # 北面分格近南面，仍作可通的口。图上没有开合方向的另注。
            for i,face in ((18,'east'),(20,'west')):
                fuyuan_leaf(s,i,z-4,face)
        # 图120正房明间前后两道格扇收向室内，两梃之间保留穿堂。
        for a in (-1,1):
            for t in (depth,depth-1):
                fuyuan_leaf(s,q,z+a*t,'east' if q<0 else 'west',73)

    # 由前到后依次取候坐、日常起居与休息。两所房制相同，不据此分派居住者。
    def table(u,v,cloth=False):
        a=z+v
        for x in (u-2,u+2):
            s.put(x,70,a,FRAME)
        s.flat(u-2,a,u+2,a,'spruce_slab[type=top]',71)
        if cloth:
            s.flat(u-1,a,u+1,a,'spruce_planks',71)
            s.flat(u-1,a,u+1,a,'white_carpet',72)
        else:
            s.put(u,71,a,'spruce_planks')
            s.put(u,72,a,'flower_pot')
    def seat(u,v,mat):
        a=z+v
        s.flat(u-2,a,u+2,a+1,WOOD,70)
        s.flat(u-2,a,u+2,a+1,mat,71)
        for x in (u-2,u+2):
            s.flat(x,a,x,a+1,'spruce_slab',71)
    def case(u,v):
        a=z+v
        s.flat(u-1,a,u+1,a,'spruce_planks',70)
        s.put(u,71,a,'dark_oak_slab')
        s.put(u+1,71,a,'spruce_slab')
    q=-1 if east else 1
    if j==0:
        table(8*q,-3,not east)
        for a in (6,10):
            s.put(a*q,70,z+2,'dark_oak_stairs[facing=south]')
        seat(-10*q,-3,'gray_carpet')
        case(-6*q,2)
    elif j==1:
        seat(6*q,-4,'cyan_carpet' if east else 'light_blue_carpet')
        case(12*q,-4)
        table(-6*q,3,east)
        if east:
            s.flat(11,z-4,13,z-4,'spruce_planks',70)
            s.f(12,71,z-4,12,72,z-4,'bookshelf')
        else:
            s.flat(10,z-4,13,z-4,'spruce_planks',70)
            s.put(12,71,z-4,'flower_pot')
    else:
        seat(12*q,-3,'brown_carpet' if east else 'gray_carpet')
        case(12*q,3)
        case(-12*q,-3)
        if not east:
            seat(-6,-3,'light_gray_carpet')
        else:
            table(6,-3)


def fuyuan_side_doors(s,q,inner):
    """样017-1-2西所。三间、五间取当心长口，北端两间取北间短口。"""
    x=33*q
    for v in ((36,-26) if inner else (36,)):
        for i,f in ((-1,'south'),(1,'north')):
            # 浅屋只收一格，不侵入门内沿檐的两格纵路。
            fuyuan_leaf(s,x,v+i,f)
    if inner:
        # 样017-1-2西所东墙五间当心长口按四段表示。两端平留，中扇收边。
        # 东所省画处照配。前院三间另有偏柱，外侧两间仅见短口，均不随之拓长。
        for t in (-28,-24):
            s.put(x,69,t,STONE)
            fuyuan_leaf(s,x,t,'west' if q>0 else 'east')
    if not inner:
        # 两间小屋的短口只占一间的一部分，向北间原踏步收齐。
        s.f(x,70,-52,x,72,-52,FRAME)
        s.f(x,70,-49,x,72,-49,FRAME)
        fuyuan_leaf(s,x,-51,'south')
        fuyuan_leaf(s,x,-50,'north')


def houtian_west_return(s):
    """样017-4-2贴样。西山外短墙，北端近后檐装修线，墙头与岸间仍留回路。"""
    def get(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'
    if (get(-23,71,-71)!=BRICK or get(-23,71,-70)!=PLASTER or
            get(-23,73,-71)!=SLATE or get(-23,74,-71)!=SLAB or
            any(get(u,h,v)!='air' for v in range(-74,-71)
                for u in (-24,-23,-22) for h in (range(68,75) if u==-23 else (73,))) or
            get(-24,68,-75)!='air'):
        return
    s.f(-23,71,-71,-23,72,-71,PLASTER)
    s.f(-23,68,-74,-23,70,-72,BRICK)
    s.f(-23,71,-74,-23,72,-72,PLASTER)
    s.f(-23,71,-74,-23,72,-74,BRICK)
    s.flat(-23,-74,-23,-72,SLATE,73)
    s.flat(-23,-74,-23,-72,SLAB,74)
    for u in (-24,-22):
        s.flat(u,-74,u,-72,SLAB,73)
    # 只在墙脚外缘随现有岸坡搭半级，不改水位、岸线和原西阶。
    s.flat(-24,-75,-24,-73,'andesite_slab',68)


def fuyuan_west_lights(s):
    """样017-1-2西所详绘。侧房长门、北短门两侧夹窗。东所图上省线，不随之增扇。"""
    def get(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    def lattice(q,v):
        # 单点仅据作有窗。浅色透光面后退，木格贴在檐下，不指定糊纸或原花样。
        a=33*q
        face='west' if q>0 else 'east'
        if get(a-q,72,v)=='air':
            s.put(a,72,v,'white_stained_glass')
            s.put(a-q,72,v,'oak_trapdoor[facing='+face+',open=true]')

    # 两间北梢的短口两旁尚有短记。保留既有两扇，实木改为下槛上窗。
    for v in (-53,-52,-49):
        if all(get(-33,h,v)==FRAME for h in (70,71,72)):
            s.put(-33,70,v,WOOD)
            s.put(-33,71,v,'white_stained_glass')
            lattice(-1,v)

    # 三间当心长格约合四格。两两向内折，内侧仍留横道。偏柱校正以原扇为准。
    for q in (-1,1):
        a=33*q
        for v in (36,35):
            if (get(a,71,v-1)!='oak_trapdoor[facing=south,open=true]' or
                    get(a,71,v+1)!='oak_trapdoor[facing=north,open=true]' or
                    any(get(a,h,v+2)!=FRAME for h in (70,71,72)) or
                    any(get(a+q,h,w)!='air' for h in (70,71,72) for w in (v-1,v+2))):
                continue
            s.put(a,69,v+2,STONE)
            s.f(a,70,v+1,a,72,v+1,'air')
            for w,face in ((v-1,'south'),(v+2,'north')):
                for u in (a,a+q):
                    fuyuan_leaf(s,u,w,face)
            # 仅在三间两梢原有窗上分出上段，窗梃、柱、山墙和檐下通道不动。
            for w in range(v-6,v+7):
                if get(a,71,w)==get(a,72,w)==GLASS:
                    lattice(q,w)
            break


def fuyuan_leaf(s,u,v,face,h=72,solid=False):
    """福园门扇收在口旁。格心透光、裙板实，扇数与花式不作复原。"""
    suffix='[facing='+face+',open=true]'
    s.put(u,70,v,'dark_oak_trapdoor'+suffix)
    s.f(u,71,v,u,h,v,('dark_oak_trapdoor' if solid else 'oak_trapdoor')+suffix)


def fuyuan_inner_doors(s,east):
    """样017-1-2。两所门耳偏口相反。正房门窗只在西所详画，不据此改动东所六道明间。"""
    # 垂花门通耳房处短框止于门内一侧，远侧原收扇留在山面旁。
    for side in (-1,1):
        off=side if east else -side
        face='south' if off>0 else 'north'
        s.f(side*3,70,85+off,side*3,72,85+off,'spruce_trapdoor[facing='+face+',open=true]')

    # 后罩与后正房之间，折影壁旁仅一小口。两所相向，不另开对门。
    side=-15 if east else 15
    if (all(s.b.get(s.x+side,71,s.z+v)==FRAME for v in (-60,-57)) and
        all(s.b.get(s.x+side,72,s.z+v)=='dark_oak_log[axis=z]' and
            all(s.b.get(s.x+side,h,s.z+v) in (None,'air') for h in (69,70,71))
            for v in (-59,-58))):
        for v,face in ((-59,'south'),(-58,'north')):
            s.f(side,69,v,side,71,v,'spruce_trapdoor[facing='+face+',open=true]')
    if east:
        return

    for z,depth in ((35,4),(-13,5),(-48,4)):
        # 西所六道长框接近柱间全宽。两扇一束贴边收，通廊与原柱、槛上横枋不动。
        for sign in (-1,1):
            line=z+sign*depth
            for u,face in ((-1,'east'),(1,'west')):
                for v in (line,line-sign):
                    s.f(u,70,v,u,73,v,'air')
                    fuyuan_leaf(s,2*u,v,face,73)
        # 前、中进东耳两侧有长分格。其余四耳北面通线，封北不封南，保留横向入室口。
        for q in (-1,1):
            if q>0 and z!=-48:
                for v in (z-3,z+3):
                    fuyuan_leaf(s,18,v,'east')
                    fuyuan_leaf(s,20,v,'west')
            else:
                s.flat(18*q,z-4,20*q,z-4,BRICK,70)
                s.f(18*q,71,z-4,20*q,72,z-4,PLASTER)


def fuyuan_gate(s,east=False):
    """样017-1-2。两所门内山面小口相反，西所倒座详绘门记。"""
    for q in (-1,1):
        # 五间倒座各九尺。第二、第四间朝院开，南面横道不开穿堂。
        x=q*23
        s.room(x,85,29,7,5,'n','service','gable',h=5,furniture=False,eave=1)
        s.flat(x-2,80,x+2,80,'air',69)
        s.flat(x-2,90,x+2,90,'air',69)
        for t in range(-14,15):
            u=x+t
            if abs(t) in (3,8,14):
                for v in (82,88):
                    s.put(u,70,v,STONE)
                    s.f(u,71,v,u,73,v,'stripped_spruce_log')
                s.flat(u,82,u,88,'spruce_log[axis=z]',73)
                continue
            s.put(u,70,88,BRICK)
            s.f(u,71,88,u,72,88,PLASTER)
            for v in (82,88):
                s.put(u,73,v,'dark_oak_log[axis=x]')
            if abs(t) in (5,6,7):
                s.f(u,70,82,u,72,82,'air')
                s.put(u,69,80,'stone_brick_stairs[facing=south]')
            elif abs(t)==4:
                s.f(u,70,82,u,72,82,FRAME)
            else:
                s.put(u,70,82,BRICK)
                s.f(u,71,82,u,72,82,FRAME if abs(t) in (0,11) else GLASS)
        # 通例分缝在九，实际柱心在八。梁头同移，原通梁不留重影。
        for a in (-1,1):
            s.flat(x+9*a,83,x+9*a,87,'air',73)
            for v in (81,89):
                u=x+8*a
                s.put(x+10*a,73,v,'air')
                s.put(u,73,v,'spruce_planks')
                for i,face in ((-1,'east'),(1,'west')):
                    s.put(u+i,73,v,'dark_oak_stairs[facing='+face+',half=top]')
            for i,face in ((-1,'east'),(1,'west')):
                for v in (82,83):
                    fuyuan_leaf(s,x+a*6+i,v,face)
            # 后半的短隔沿明间两缝收头，次间门内可横过，不按开间全砌隔墙。
            u=x+3*a
            s.f(u,70,86,u,72,86,FRAME)
            s.put(u,70,87,'spruce_planks')
            s.f(u,71,87,u,72,87,GLASS)
        s.flat(x+q*10,87,x+q*13,87,WOOD,70)
        # 门耳与倒座进深近等，院内侧见中缝。留原低台，不从院里另开门。
        s.room(q*6,85,7,7,1,'n','service','gable',h=5,furniture=False,eave=1)
        for v in (80,90):
            s.flat(4*q,v,8*q,v,'air',69)
        for v in (82,88):
            s.flat(4*q,v,8*q,v,BRICK,70)
            s.f(4*q,71,v,8*q,72,v,PLASTER)
            s.flat(4*q,v,8*q,v,'spruce_log[axis=x]',73)
            s.put(q*9,70,v,STONE)
            s.f(q*9,71,v,q*9,72,v,'stripped_spruce_log')
        s.f(q*5,71,82,q*7,72,82,GLASS)
        s.f(q*6,71,82,q*6,72,82,FRAME)
        s.flat(q*8,84,q*8,86,'spruce_slab',70)
        s.flat(q*9,83,q*9,87,BRICK,70)
        s.f(q*9,71,83,q*9,72,87,PLASTER)
        s.flat(q*9,82,q*9,88,'spruce_log[axis=z]',73)
    major(s,0,85,3,4,1,7,1,'porch')
    # 门线在垂柱内。推作向横道一侧收拢，让出南侧的耳房入口。
    s.flat(-2,88,2,88,'dark_oak_log[axis=x]',74)
    s.flat(-2,88,2,88,'spruce_planks',75)
    for q in (-1,1):
        for v in (88,89):
            fuyuan_leaf(s,q*2,v,'west' if q>0 else 'east',73,True)
        u=q*3
        s.f(u,70,82,u,74,88,WOOD)
        # 图120西所西口偏南、东口偏北，东所正相反。
        a=q if east else -q
        s.f(u,70,85+a,u,72,85+2*a,'air')
        s.flat(u,85,u,85+3*a,'spruce_log[axis=z]',73)
        for k in (3,4):
            fuyuan_leaf(s,q*k,85+2*a,'north' if a>0 else 'south',solid=True)
        s.flat(u,82,u,88,FRAME,75)
        # 门两侧梁头与垂柱上端接合，托住山花下缘。
        s.flat(q*2,81,q*2,89,'dark_oak_log[axis=z]',76)
        s.f(q*2,73,90,q*2,75,90,RED)
        s.put(q*2,72,90,'dark_prismarine_slab[type=top]')
        s.f(q*2,75,89,q*2,75,90,FRAME)


def fuyuan_gable(s,l,r,c,d,e,q=0):
    """福园横屋与厢房共用的灰瓦两坡。l、r 为山面，c 为脊轴，q 非零时脊向南北。"""
    def run(a,b,y,v,m):
        if q:
            s.flat(q*v,a,q*v,b,m,y)
        else:
            s.flat(a,v,b,v,m,y)
    along='spruce_log[axis='+('z' if q else 'x')+']'
    for v in range(c-d-1,c+d+2):
        t=d+1-abs(v-c)
        if t==0:
            run(l,r,e,v,SLAB)
            continue
        y=e+t//2
        run(l,r,y-1,v,along)
        run(l,r,y,v,SLATE)
        if t%2 and v!=c:
            run(l,r,y+1,v,SLAB)
        for a in (l,r):
            for h in range(e-1,y):
                run(a,a,h,v,BRICK if h==e-1 else 'andesite')
            run(a,a,y,v,SLATE)
        if v==c:
            run(l,r,y+1,v,'polished_deepslate_slab')


def fuyuan_back(s,east):
    """样017-1-2。后罩五间东西各附三间，院门不从屋中穿至北夹道。"""
    s.flat(-34,-69,34,-60,'polished_andesite',69)
    s.flat(-33,-69,33,-61,BRICK,69)
    s.flat(-37,-59,37,-57,BRICK)
    for q in (-1,1):
        s.flat(34*q,-68,37*q,-57,BRICK)
        s.wall(34*q,-69,38*q,-69,h=4)
        s.wall(38*q,-68,38*q,-67,h=4)
        # 罩房与后正房之间仍有小院。沿山砌隔，向夹道一侧折过影壁出入。
        u=15*q
        s.flat(u,-60,u,-56,STONE,69)
        s.f(u,70,-60,u,72,-56,PLASTER)
        s.flat(u,-60,u,-56,SLAB,73)
        if (q<0)==east:
            s.f(u,69,-59,u,71,-58,'air')
            s.flat(u,-59,u,-58,STONE)
            for v in (-60,-57):
                s.f(u,70,v,u,72,v,FRAME)
            s.flat(u,-60,u,-57,'dark_oak_log[axis=z]',72)
    # 檐柱、面阔、南向门窗。两个附屋随中屋降一格，分脊共山。
    for mid,a,e in ((-24,9,74),(24,9,74),(0,15,75)):
        lo,hi=mid-a,mid+a
        s.flat(mid-1,-59,mid+1,-59,'stone_brick_stairs[facing=north]',69)
        s.flat(mid-1,-61,mid+1,-60,STONE,69)
        s.flat(lo,-69,hi,-69,BRICK,70)
        s.f(lo,71,-69,hi,e-2,-69,PLASTER)
        for v in (-69,-61):
            s.flat(lo,v,hi,v,'dark_oak_log[axis=x]',e-1)
            for u in range(lo,hi+1,6):
                s.put(u,70,v,STONE)
                s.f(u,71,v,u,e-2,v,'stripped_spruce_log')
                s.flat(u,-69,u,-61,'dark_oak_log[axis=z]',e-1)
                s.flat(u,-67,u,-63,'spruce_log[axis=z]',e)
                s.put(u,e+1,-65,'spruce_log[axis=y]')
        for u in (lo,hi):
            s.flat(u,-68,u,-62,BRICK,70)
            s.f(u,71,-68,u,e-2,-62,PLASTER)
        for u in range(lo+3,hi,6):
            if u==mid:
                for h in (-2,2):
                    s.f(u+h,70,-61,u+h,e-2,-61,FRAME)
                    s.f(u+h,70,-62,u+h,72,-62,'spruce_planks')
                if e==75:
                    s.flat(u-1,-61,u+1,-61,GLASS,73)
                continue
            s.flat(u-2,-61,u+2,-61,BRICK,70)
            s.f(u-2,71,-61,u+2,72,-61,GLASS)
            s.f(u,71,-61,u,72,-61,'stripped_spruce_log')
            if e==75:
                s.flat(u-2,-61,u+2,-61,'spruce_log[axis=x]',73)
        fuyuan_gable(s,lo,hi,-65,4,e)
    # 短隔沿梁线收梢间。旧图未题用途，柜、匣及案均按附屋收用推拟。
    a=-1 if east else 1
    for q in (-1,1):
        u=q*9
        for v in (-68,-63):
            s.f(u,70,v,u,73,v+1,'spruce_planks')
        for v in (-67,-63):
            s.f(u,70,v,u,73,v,FRAME)
        u=27*q
        s.f(u,70,-68,u,72,-67,WOOD)
        s.f(u,70,-67,u,72,-67,FRAME)
    for u in (12*a,-30*a):
        for i in (-2,2):
            s.f(u+i,70,-68,u+i,72,-68,FRAME)
        for y in (70,72):
            s.flat(u-1,-68,u+1,-68,'spruce_slab[type=top]',y)
        s.put(u,71,-68,'stripped_spruce_log[axis=z]')
        s.put(u+1,71,-68,WOOD)
    for u in (-6*a,18*a):
        for i in (-2,2):
            s.put(u+i,70,-62,WOOD)
        s.flat(u-1,-62,u+1,-62,'dark_oak_slab[type=top]',70)
        s.put(u+a,71,-62,'spruce_slab')
    s.flat(32*a,-68,32*a,-67,'spruce_planks',70)
    s.flat(32*a,-68,32*a,-67,'dark_oak_slab',71)


def fuyuan_passages(s):
    """两所共用的北夹道与南北夹道交接。以东所中轴为零。"""
    s.flat(-126,-73,38,-70,BRICK)
    s.flat(-126,-71,38,-71,'andesite')
    s.flat(-6,-72,-4,-74,STONE)
    s.flat(-45,-73,-43,-67,STONE)
    s.wall(-50,-69,-38,-69,h=4)
    s.f(-45,69,-69,-43,71,-69,'air')
    for u in (-46,-42):
        s.put(u,69,-69,STONE)
        s.f(u,70,-69,u,72,-69,FRAME)
    s.flat(-46,-69,-42,-69,'dark_oak_log[axis=x]',72)
    s.flat(-46,-69,-42,-69,SLAB,74)
    # 西所东壁与东所西壁的门记分别在长折角后，离后罩远近不同。
    for x,v,q in ((-50,-46,1),(-38,-54,-1)):
        s.f(x,69,v-1,x,71,v,'air')
        s.flat(x-q,v-1,x+q*3,v,STONE)
        for z in (v-2,v+1):
            s.put(x,69,z,STONE)
            s.f(x,70,z,x,72,z,FRAME)
        s.flat(x,v-2,x,v+1,'dark_oak_log[axis=z]',72)
        s.flat(x,v-1,x,v,BRICK,73)


def fuyuan_wing(s,q,z,ears,inner,east):
    """图120。三间厢房向院，前、中进梢外另接小耳，背面门口从窄处理。"""
    def slab(u,t,U,T,m,y=69):
        s.flat(q*u,z+t,q*U,z+T,m,y)
    def panel(u,t,U,T,h,H,m):
        s.f(q*u,h,z+t,q*U,H,z+T,m)
    front='stone_brick_stairs[facing='+('east' if q>0 else 'west')+']'
    rear='stone_brick_stairs[facing='+('west' if q>0 else 'east')+']'
    slab(19,-9,31,9,STONE)
    slab(22,-9,30,9,'spruce_planks')
    slab(18,-1,18,1,front)
    slab(11,-1,21,1,BRICK,68)
    # 前部檐柱至槛墙空一格。后进靠夹道的两座厢房与五间侧屋合用台沿。
    if ears or not inner:
        slab(32,-1,32,0,rear)
    for x in (20,22,30):
        slab(x,-9,x,9,'dark_oak_log[axis=z]',74)
        for t in (-9,-3,3,9):
            slab(x,t,x,t,STONE,70)
            panel(x,t,x,t,71,73,'stripped_spruce_log')
    for t in (-9,-3,3,9):
        slab(20,t,30,t,'dark_oak_log[axis=x]',74)
        slab(22,t,28,t,'spruce_log[axis=x]',75)
        panel(25,t,25,t,76,76,'spruce_log[axis=y]')
        slab(24,t,26,t,'spruce_log[axis=x]',77)
    for t in (-9,9):
        slab(21,t,29,t,BRICK,70)
        panel(21,t,29,t,71,73,PLASTER)
    for t in (-6,0,6):
        if t:
            slab(22,t-2,22,t+2,BRICK,70)
            panel(22,t-2,22,t+2,71,72,GLASS)
            panel(22,t,22,t,71,72,'stripped_spruce_log')
            slab(22,t-2,22,t+2,'spruce_log[axis=z]',73)
            slab(30,t-2,30,t+2,BRICK,70)
            panel(30,t-2,30,t+2,71,73,PLASTER)
            slab(30,t-1,30,t+1,GLASS,73)
        else:
            for i in (-2,2):
                panel(22,i,22,i,70,73,FRAME)
                panel(23,i,23,i,70,72,WOOD)
                panel(30,i,30,i,70,73,FRAME)
            slab(22,-1,22,1,GLASS,73)
            panel(30,1,30,1,70,73,'spruce_planks')
            slab(30,-1,30,0,'dark_oak_log[axis=z]',73)
            slab(22,-1,22,1,STONE)
            slab(30,-1,30,0,STONE)
    fuyuan_gable(s,z-9,z+9,25,5,75,q)
    # 前两进耳房各有朝院的小口。门扇贴门框内收，不另凿穿两侧山墙。
    if ears:
        for h in (-1,1):
            t=12*h
            slab(21,10*h,31,15*h,STONE)
            slab(22,10*h,30,15*h,'spruce_planks')
            slab(20,t,20,t+h,front)
            slab(18,t,20,t+h,BRICK,68)
            slab(22,10*h,22,14*h,BRICK,70)
            panel(22,10*h,22,14*h,71,72,GLASS)
            panel(22,t,22,t+h,70,72,'air')
            slab(22,t,22,t+h,STONE)
            for i in (t-h,t+2*h):
                panel(22,i,22,i,70,72,FRAME)
            slab(23,t+2*h,23,t+2*h,WOOD,70)
            panel(23,t+2*h,23,t+2*h,71,72,'spruce_planks')
            slab(30,10*h,30,15*h,BRICK,70)
            panel(30,10*h,30,15*h,71,72,PLASTER)
            slab(22,15*h,30,15*h,BRICK,70)
            panel(22,15*h,30,15*h,71,72,PLASTER)
            for u in (22,30):
                slab(u,10*h,u,15*h,'dark_oak_log[axis=z]',73)
                panel(u,15*h,u,15*h,70,73,FRAME)
            for i in (10*h,15*h):
                slab(22,i,30,i,'spruce_log[axis=x]',73)
                slab(24,i,28,i,'spruce_log[axis=x]',74)
            fuyuan_gable(s,z+10*h,z+15*h,26,4,74,q)
            if (t>0)==((z>20)!=east):
                slab(29,t-h,29,t+2*h,'spruce_planks',70)
                slab(29,t,29,t+h,'dark_oak_slab',71)
            else:
                slab(25,t+2*h,27,t+2*h,'spruce_slab[type=top]',70)
    # 案、矮柜只示日用，前窗下与后壁分置，明间保留前后通路。
    m=1 if inner!=(z==11) else -1
    for t in (-3,3):
        panel(28,t,29,t,70,73,WOOD)
        panel(28,t,28,t,70,73,FRAME)
        slab(23,t,27,t,'spruce_log[axis=x]',73)
    for t in (4*m,8*m):
        slab(23,t,23,t,WOOD,70)
    slab(23,5*m,23,7*m,'dark_oak_slab[type=top]',70)
    slab(23,7*m,23,7*m,'spruce_slab',71)
    slab(25,6*m,25,6*m,'spruce_slab',70)
    slab(29,-8*m,29,-5*m,'spruce_planks',70)
    for t in (-8*m,-5*m):
        panel(29,t,29,t,71,72,FRAME)
    slab(29,-7*m,29,-6*m,'dark_oak_slab[type=top]',72)
    slab(29,-7*m,29,-7*m,'spruce_slab',71)


def fuyuan_returns(s,q):
    """图120院侧短墙。连接正房小耳、厢房与倒座，按墙上短截记留出口。"""
    u=21*q
    for v,w in ((-43,-41),(-21,-18),(-8,-5),(27,30),(40,44),(76,81)):
        # 墙头仅接到小耳檐下，台石、柱脚和旧梁头均留。
        s.f(u,70,v,u,72,w,PLASTER)
        for t in range(v,w+1):
            if t not in (-43,-18,-8,30,40,81):
                s.put(u,69,t,BRICK)
                s.put(u,73,t,SLAB)
    for v in (-6,42):
        s.f(u,69,v,u,71,v+1,'air')
        s.flat(u-4*q,v,u+5*q,v+1,BRICK)
        s.flat(u-q,v,u+q,v+1,STONE)
        for i in (v-1,v+2):
            s.put(u,69,i,STONE)
            s.f(u,70,i,u,72,i,FRAME)
        s.flat(u,v,u,v+1,'dark_oak_log[axis=z]',72)
    # 正房耳屋外侧台沿在小门前收半级。
    for v in (-8,40):
        s.put(u+q,69,v,'polished_andesite_slab')
    # 中进厢房南耳至边墙在图上另有横线。小院内可由前面短墙门入。
    s.flat(q*30,26,q*37,26,BRICK,69)
    s.f(q*30,70,26,q*37,72,26,PLASTER)
    s.flat(q*30,26,q*37,26,SLAB,73)


def fuyuan_side(s,q,inner,v,n):
    """样017-1-2。贴墙小屋，两所各四座。相对院墙定后壁，檐口止在院内。"""
    # 图120前院三间北山与横墙离约半间，南面随厢耳收紧。依次五、五、四格，
    # 门扇北让半格，留下三格槛口。小院尽头能绕到山墙前。
    axes={2:(-6,0,6),3:(-7,-2,3,7),5:(-13,-8,-3,3,8,13)}[n]
    a=axes[-1]
    door=-3 if n==2 else 0
    def row(u,t,U,T,m,h=69):
        s.flat(q*u,v+t,q*U,v+T,m,h)
    def block(u,t,h,U,T,H,m):
        s.f(q*u,h,v+t,q*U,H,v+T,m)
    # 后部直接靠院墙。檐柱到墙心五格，架内前两格纵通，后两格可作短隔。
    row(32,-a,37,a,BRICK)
    row(32,-a,32,a,'polished_andesite')
    row(33,door-1,33,door+1,STONE)
    for t in (-a,a):
        row(33,t,37,t,BRICK,70)
        block(33,t,71,37,t,73,PLASTER)
    for t in axes:
        for u in (33,37):
            row(u,t,u,t,STONE,70)
            block(u,t,71,u,t,72,'stripped_spruce_log')
        row(33,t,37,t,'spruce_log[axis=x]',73)
        row(32,t,32,t,'dark_oak_stairs[half=top,facing='+('east' if q>0 else 'west')+']',73)
    # 图120详绘西所，三、五间正中开，北端两间循北间门记。东所开法类推。
    # 槛墙上分格，较窄的边间把实梃留向山侧。木楣与柱头同高。
    for l,r in zip(axes,axes[1:]):
        row(33,l+1,33,r-1,'dark_oak_log[axis=z]',73)
        if l<door<r:
            for t in (door-2,door+2):
                if t not in axes:
                    block(33,t,70,33,t,72,FRAME)
            continue
        row(33,l+1,33,r-1,BRICK,70)
        block(33,l+1,71,33,r-1,72,GLASS)
        mid=(l+r+(1 if r<=0 else 0))//2
        block(33,mid,71,33,mid,72,'stripped_spruce_log')
    # 别于隔道厢房，小屋减低一层檐。贴墙的一坡压在原墙头，不向夹道伸梁。
    for u in (34,36):
        row(u,-a,u,a,'spruce_log[axis=z]',74)
    for u in (33,37):
        row(u,-a,u,a,SLATE,74)
        row(u,-a,u,a,SLAB,75)
    for t in (-a,a):
        row(34,t,36,t,BRICK,74)
    row(32,-a,32,a,SLAB,74)
    row(35,-a,35,a,'dark_oak_log[axis=z]',74)
    row(34,-a,36,a,SLATE,75)
    row(35,-a,35,a,'polished_deepslate',76)
    for t in (-a,a):
        row(35,t,35,t,'polished_deepslate_slab',77)
    # 厢房背门与五间屋共一段台沿。北阶通后院，沿南端可下到井前。
    stair='stone_brick_stairs[facing='+('east' if q>0 else 'west')+']'
    if n==5:
        row(31,-a,32,4,STONE)
        row(31,-a-1,32,-a-1,'stone_brick_stairs[facing=south]')
        row(31,5,31,5,'stone_brick_stairs[facing=north]')
        row(31,7,31,9,stair)
    else:
        row(31,door-1,31,door+1,stair)
    # 图仅有开间线。隔扇止于后半架，空出两格通路。案架只示收用，不指名用途。
    bend=1 if inner else -1
    for t in {2:(0,),3:((3 if inner else -2),),5:(-8,-3,3,8)}[n]:
        block(36,t,70,36,t,72,FRAME)
        if abs(t)==3:
            row(36,t,36,t,GLASS,72)
    if n==2:
        row(37,-5,37,-1,'spruce_planks',70)
        row(37,-5,37,-3,'dark_oak_slab[type=top]',72)
        row(37,-4,37,-4,'spruce_slab',71)
        row(36,4,37,4,'spruce_slab',70)
    elif n==3:
        row(37,4*bend,37,6*bend,WOOD,70)
        row(37,6*bend,37,6*bend,'spruce_slab',71)
        # 靠夹道的两座小屋把案面留在入口对面，外墙两座移向另一梢。
        mid=0 if inner else 5
        row(37,mid-1,37,mid+1,'spruce_slab[type=top]',70)
        for t in (mid-1,mid+1):
            row(37,t,37,t,'spruce_planks',70)
        if inner:
            row(37,q,37,q,'birch_slab',71)
    else:
        # 梢间收架，次间沿墙置案，门内明间可横过。
        end=-q
        for h in (70,72):
            row(37,9*end,37,12*end,'spruce_slab[type=top]',h)
        row(37,11*end,37,11*end,'stripped_spruce_log[axis=x]',71)
        row(37,10*end,37,10*end,WOOD,71)
        row(37,-7*end,37,-4*end,'dark_oak_slab[type=top]',70)
        for t in (4,7):
            row(37,-t*end,37,-t*end,'spruce_planks',70)
        row(37,-11*end,37,-10*end,'spruce_slab',70)


def fuyuan_ends(s):
    """样1704、1196、1203。北头小屋与南段收窄处的纵屋，西接福园墙外直道。"""
    # 两间小屋。西间开口，与南侧首列后檐间留砖路。东间开窗，不以中缝作门。
    s.flat(60,-99,70,-91,'polished_andesite',69)
    s.flat(61,-98,69,-92,BRICK,69)
    s.flat(46,-90,68,-89,BRICK)
    s.flat(62,-90,64,-90,'stone_brick_stairs[facing=north]',69)
    s.flat(62,-92,64,-91,STONE,69)
    for u in (61,69):
        s.flat(u,-97,u,-93,BRICK,70)
        s.f(u,71,-97,u,72,-93,PLASTER)
    s.flat(61,-98,69,-98,BRICK,70)
    s.f(61,71,-98,69,72,-98,PLASTER)
    s.flat(66,-92,68,-92,BRICK,70)
    s.f(66,71,-92,68,72,-92,GLASS)
    s.f(67,71,-92,67,72,-92,'stripped_spruce_log')
    for v in (-98,-92):
        s.flat(61,v,69,v,'dark_oak_log[axis=x]',73)
        for u in (61,65,69):
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,72,v,FRAME)
            s.flat(u,-98,u,-92,'dark_oak_log[axis=z]',73)
            s.flat(u,-96,u,-94,'spruce_log[axis=z]',74)
    fuyuan_gable(s,61,69,-95,3,74)
    # 架贴东山，后部以短板分隔，中间横通。器物均按存取需要推配。
    s.f(65,70,-97,65,72,-96,'spruce_planks')
    for v in (-97,-93):
        s.f(68,70,v,68,72,v,FRAME)
    for h in (70,72):
        s.flat(68,-96,68,-94,'dark_oak_slab[type=top]',h)
    s.put(68,71,-96,'stripped_spruce_log[axis=x]')
    s.put(68,71,-95,WOOD)
    s.flat(62,-97,63,-97,'spruce_planks',70)
    s.put(62,71,-97,'dark_oak_slab')
    # 样1704、样1203在收窄处另起纵屋。北山与第一短列齐，南山略出，
    # 两屋不共山。三小间由北向南取三、四、三格，向西开门为推定。
    s.flat(46,14,51,26,'polished_andesite',69)
    s.flat(47,15,51,25,BRICK,69)
    s.flat(52,11,54,30,BRICK)
    s.flat(54,14,54,24,'air',69)
    s.flat(52,15,52,25,'polished_andesite')
    # 南口砖道在山脚转西，不把第一短排的院墙接到纵屋。
    s.flat(45,27,54,28,BRICK)
    s.flat(46,27,51,27,'andesite')
    s.flat(50,13,51,13,'stone_brick_stairs[facing=south]',69)
    s.flat(45,19,45,21,'stone_brick_stairs[facing=east]',69)
    s.flat(46,19,47,21,STONE,69)
    for v in (15,25):
        s.flat(47,v,51,v,BRICK,70)
        s.f(47,71,v,51,72,v,PLASTER)
    for u in (47,51):
        s.flat(u,15,u,25,BRICK,70)
        s.f(u,71,15,u,72,25,PLASTER)
        s.flat(u,15,u,25,'dark_oak_log[axis=z]',73)
        for v in (15,18,22,25):
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,72,v,'stripped_spruce_log')
            s.flat(47,v,51,v,'dark_oak_log[axis=x]',73)
            s.flat(48,v,50,v,'spruce_log[axis=x]',74)
    s.f(47,70,19,47,72,21,'air')
    for v in (16,23):
        s.f(47,71,v,47,72,v+1,GLASS)
    fuyuan_gable(s,15,25,49,2,74,1)
    # 阶在西，后墙只留小高窗。梢间梁下短隔，门页折向里侧，不漏出第二道门。
    for i,face in ((-1,'south'),(1,'north')):
        v=20+i*2
        s.f(50,70,v,50,72,v,WOOD)
        s.f(48,70,v,48,72,v,'spruce_trapdoor[facing=east,open=true]')
        fuyuan_leaf(s,47,20+i,face,solid=True)
        s.put(51,72,20+i*3,GLASS)
        s.put(51,71,20+i*3,WOOD)
    s.flat(48,16,50,16,'spruce_planks',70)
    s.put(50,71,16,'dark_oak_slab')
    s.flat(48,24,50,24,'spruce_slab[type=top]',70)
    for u in (48,50):
        s.put(u,70,24,WOOD)
    s.put(49,71,24,'dark_oak_slab')
    s.flat(47,20,50,20,'spruce_log[axis=x]',73)
    s.put(49,72,20,'lantern[hanging=true]')
    # 转角第一院两屋的门扇、槛窗中梃照一般用房推做，不以此分派职掌。
    for z,d in ((23,-1),(32,1)):
        for i,face in ((-1,'east'),(1,'west')):
            fuyuan_leaf(s,62+i,z,face,solid=True)
            s.f(62+i*5,71,z,62+i*5,72,z,'stripped_spruce_log')
            s.put(62+i*2,73,z,'stripped_spruce_log')
            s.put(62+i*2,73,z+d,'dark_oak_stairs[half=top,facing='+('south' if d<0 else 'north')+']')
        s.flat(61,z,63,z,STONE,69)
    # 东山齐边，墙仅补山面之间。西边墙口随相向两排留宽，背院留窄口。
    # 地盘可定围合与转折，具体门扇、门口数和每院出入方式均为推定。
    def edge(u,v,w,a=None,b=None):
        s.flat(u,v,u,w,BRICK,69)
        s.f(u,70,v,u,72,w,PLASTER)
        s.flat(u,v,u,w,SLAB,73)
        if a is not None:
            s.f(u,69,a,u,71,b,'air')
            s.flat(u-1,a,u+1,b,BRICK)
            for t in (a-1,b+1):
                s.put(u,69,t,STONE)
                s.f(u,70,t,u,72,t,FRAME)
            s.flat(u,a,u,b,'dark_oak_log[axis=z]',72)
    s.wall(40,-101,69,-101,h=4)
    s.f(43,69,-101,45,71,-101,'air')
    for u in (42,46):
        s.put(u,69,-101,STONE)
        s.f(u,70,-101,u,72,-101,FRAME)
    s.flat(42,-101,46,-101,'dark_oak_log[axis=x]',72)
    s.flat(43,-101,45,-100,STONE)
    edge(69,-100,-99)
    edge(69,-91,-87)
    edge(47,-100,-87,-91,-89)
    for v,w,a,b in ((-77,-69,-75,-71),(-59,-51,-56,-55),(-41,-34,-39,-36),
                    (-24,-19,-22,-21),(-9,-4,-8,-5),(6,14,9,10),
                    (24,31,28,30),(41,47,43,44),(57,62,58,61),
                    (72,77,74,75),(87,91,88,90)):
        edge(69,v,w)
        edge(47 if v<14 else 55,v,w,a,b)
    s.put(70,69,-99,'polished_andesite_slab')
    # 转折小屋南山外，路面留齐到西侧夹道。南口通原有东南砖腿门楼。
    s.flat(47,29,62,30,BRICK)
    s.flat(48,93,56,96,STONE)


def fuyuan_rows_north(s):
    """东排房北口与山嘴。样1196北口小记、样1203坡脚与卷首图互校。"""
    # 原墙两柱间仍通三格，外唇和返墙同宽。按院门常例推作灰瓦短檐，不起楼。
    for i in (-1,1):
        u=44+2*i
        s.f(u+i,69,-101,u+i,72,-101,BRICK)
        s.put(u,69,-101,'polished_andesite')
        s.flat(u,-102,u,-100,'dark_oak_log[axis=z]',72)
        s.flat(u,-102,u,-100,'spruce_planks',73)
        s.f(u,69,-100,u,69,-99,STONE)
        s.f(u,70,-100,u,71,-99,'dark_oak_trapdoor[open=true,facing='+('east' if i>0 else 'west')+']')
        s.put(u,71,-102,'spruce_stairs[half=top,facing=south]')
        for k in (-1,1):
            s.put(u+i,73,-101+k,BRICK)
            s.put(u+i,74,-101+k,SLAB)
    for v in (-102,-100):
        s.flat(43,v,45,v,'stripped_spruce_log[axis=x]',72)
        s.flat(42,v,46,v,SLATE,73)
    for v in (-103,-99):
        s.flat(41,v,47,v,SLAB+'[type=top]',73)
    s.flat(41,-101,47,-101,'deepslate_bricks',74)
    s.flat(41,-101,47,-101,SLAB,75)
    for u in (41,47):
        s.put(u,75,-101,SLATE)
    # 两端各一处半级，接现有整格高差。路肩随山嘴稍向西偏，北端止于既有路石。
    b=s.b
    for z in range(2244,2279):
        x=2048-min(4,max(0,(z-2245)//2),max(0,(2277-z)//2))
        for i in (-1,0,1):
            h=69 if 2249<=z<=2269 else 68
            if z in (2248,2270):
                b.set(x+i,68,z,'stone')
                b.set(x+i,69,z,'andesite_slab' if i else 'polished_andesite_slab')
            else:
                kind=('stone_bricks' if z>=2276 else
                      ('gravel','andesite','packed_mud','coarse_dirt','packed_mud')[(z+i*i+2*i)%5])
                b.set(x+i,h,z,kind)
    # 旧山在此向西南曳出，南端离墙留空。只续靠近门外的一小段，保留北面原脊。
    # 自北向南每行两坡脚及脊高。靠东逐级退收，西南较陡处露零星山石。
    banks=((2056,2073,71),(2055,2073,71),(2054,2072,72),(2054,2071,72),
           (2053,2070,72),(2051,2069,72),(2051,2069,72),(2050,2068,72),
           (2049,2067,72),(2049,2066,72),(2049,2066,72),(2048,2066,72),
           (2048,2065,71),(2048,2064,71),(2047,2063,71),(2047,2062,71),
           (2048,2060,71),(2048,2057,70),(2049,2056,70),(2050,2055,69),
           (2051,2053,69))
    for z,(l,r,peak) in enumerate(banks,2252):
        for x in range(l,r+1):
            k=(x*7+z*11+x*z)%19
            high=min(peak,69+(x-l+1)//2,69+(r-x+1)//2)
            if z>=2269 and x==2056:high=69
            if x>=2066 and z<=2253:high=max(70,high)
            side=(x<l+4 and z>=2257 or x>=r-2 and z<2261)
            b.fill(x,69,z,x,high,z,'dirt')
            face=('moss_block' if k in (0,1,7,9) else 'coarse_dirt' if k==3 else 'grass_block')
            if side and k%5 in (1,2):
                face=('tuff','andesite','mossy_cobblestone')[k%3]
                if high>69:b.set(x,high-1,z,'stone')
            b.set(x,high,z,face)
            if z<2268 and face=='grass_block' and (x*5+z*z+3*x*z)%13 in (1,2,4):
                b.set(x,high+1,z,'fern' if k%3 else 'grass')
    # 山南回看门内的低肩，石面顺势分脚。模型半级供往返，无山亭、山门之假设。
    for x in (2046,2047):b.set(x,69,2269,'coarse_dirt')
    for x in (2050,2052,2055):b.set(x,70,2269,'andesite' if x!=2052 else 'coarse_dirt')
    b.set(2058,68,2269,'stone')
    for x,h in ((2049,70),(2056,70),(2058,69)):
        b.set(x,h,2269,'andesite_slab')


def fuyuan_rows(s):
    """样1203东墙外排房。长列、短列与端屋分开，不为各列指定居者。"""
    s.flat(47,11,54,99,BRICK)
    for i,v in enumerate((-82,-64,-46,-29,-14,1,19,36,52,67,82,96)):
        # 图上北宽南窄，朝向未题。沿用相邻两列相向、从夹院进出的推排。
        long=i<6
        x=58 if long else 62
        cols=(-11,-7,-3,3,7,11) if long else (-7,-3,3,7)
        a=cols[-1]
        q=1 if i%2==0 else -1
        s.room(x,v,a*2+1,9,len(cols)-1,'s' if q>0 else 'n','service','gable',
               h=5,eave=1,furniture=False)
        # 夹院横向砖路止于东墙。围合后，山外及后檐台明在转角收半级。
        s.flat(45,v+6*q,68,v+7*q,BRICK)
        for u in (x-a-1,x+a+1):
            if i!=6 or u>x:  # 第一短列西山外另留小巷
                for w in (v-5,v+5):
                    s.put(u,69,w,'polished_andesite_slab')
        s.put(x+a-1,69,v-5*q,'polished_andesite_slab')
        s.flat(x-2,v-6*q,x+2,v-6*q,'air',69)
        s.flat(x-2,v+6*q,x+2,v+6*q,'air',69)
        s.flat(x-1,v+6*q,x+1,v+6*q,'stone_brick_stairs[facing='+('north' if q>0 else 'south')+']',69)
        # 侧山下砖上灰，屋脊及山尖保留原屋面做法。后墙不开穿堂门。
        for u in (x-a,x+a):
            s.flat(u,v-4,u,v+4,BRICK,70)
            s.f(u,71,v-4,u,73,v+4,PLASTER)
        for t in range(-a,a+1):
            u=x+t
            if t in cols:
                for z in (v-4,v+4):
                    s.put(u,70,z,STONE)
                    s.f(u,71,z,u,73,z,'stripped_spruce_log')
                s.flat(u,v-4,u,v+4,'spruce_log[axis=z]',73)
                continue
            z=v-4*q
            s.put(u,70,z,BRICK)
            s.f(u,71,z,u,73,z,PLASTER)
            if 4<=abs(t)<=6:
                s.put(u,72,z,GLASS)
            z=v+4*q
            s.put(u,73,z,'dark_oak_log[axis=x]')
            if abs(t)<=1:
                s.f(u,70,z,u,72,z,'air')
            elif abs(t)==2:
                s.f(u,70,z,u,72,z,FRAME)
            else:
                s.put(u,70,z,BRICK)
                s.f(u,71,z,u,72,z,GLASS)
        # 梁架下以木隔收梢间，保留沿正脊的横路，案、柜、板架取一般收用。
        for t in ((-7,7) if long else (-3*q,)):
            for h in (-1,1):
                end=v+h*2
                s.f(x+t,70,end,x+t,72,end+h,'spruce_planks')
                s.f(x+t,70,end,x+t,72,end,FRAME)
        if long:
            u=x+q*9
            z=v-3*q
            for h in (70,72):
                s.flat(u-1,z,u+1,z,'dark_oak_slab[type=top]',h)
            s.put(u,71,z,'stripped_spruce_log[axis=z]')
            s.put(u-q,71,z,WOOD)
        if i in (0,1,4,7,8,11):
            u=x-5*q
            z=v+3*q
            for t in (-1,1):
                s.put(u+t,70,z,'spruce_planks')
            s.put(u,70,z,'spruce_slab[type=top]')
            s.put(u-q,71,z,'dark_oak_slab')
        elif i in (2,6,9):
            s.flat(x+4*q,v-3*q,x+6*q,v-3*q,WOOD,70)
    # 将夹院内原先隔草相对的两道踏步以三格砖地接起。
    for x,a,b in ((58,-76,-70),(58,-40,-35),(58,-8,-5),(62,25,30),(62,58,61),(62,88,90)):
        s.flat(x-1,a,x+1,b,BRICK)
    fuyuan_ends(s)


def fuyuan_lane_openings(s,east):
    """样017-1-2。西所夹墙五间长口，及两库西附屋后檐收头。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    if east:
        # 图117和120附屋北檐皆有两跨，西山在院墙内。山墙抹灰覆盖檐柱的地方
        # 显出柱脚和挑头下的柱身。只收后檐两端，原墙、墙门和两库间低廊不动。
        if at(-21,71,-91)=='stripped_spruce_log':
            for u in (-26,-16):
                if at(u,71,-91) in (BRICK,PLASTER) and at(u,72,-91)==PLASTER:
                    s.put(u,70,-91,'polished_diorite')
                    s.f(u,71,-91,u,73,-91,'stripped_spruce_log')
                    s.put(u,74,-91,FRAME+'[axis=z]')
                    s.flat(u,-90,u,-89,FRAME+'[axis=z]',74)
        return

    # 图120西所五间北起第三间，门记占柱距约五分之四。保持原五格石口，
    # 四段两两收进屋内，侧梃贴柱，不跨台明。折法、格心为推配。
    if (at(33,71,-27)!='oak_trapdoor[facing=south,open=true]' or
            at(33,71,-25)!='oak_trapdoor[facing=north,open=true]' or
            any(at(33,71,v)!='oak_trapdoor[facing=west,open=true]' for v in (-28,-24)) or
            any(at(34,h,v)!='air' for h in (70,71,72) for v in (-28,-24))):
        return
    for v,inside,face in ((-28,-27,'south'),(-24,-25,'north')):
        s.f(33,70,inside,33,72,inside,'air')
        for x in (33,34):
            fuyuan_leaf(s,x,v,face)
    # 南北各两间各有点记，只给已开窗的上段添里衬与薄棂。东所无详记。
    for v in range(-38,-13):
        if at(33,71,v)==at(33,72,v)==GLASS and at(32,72,v)=='air':
            s.put(33,72,v,'white_stained_glass')
            s.put(32,72,v,'oak_trapdoor[facing=west,open=true]')


def fuyuan_south_tails(s):
    """样1203东墙外末排。西头短、东头长。只取排房两山以南可校的一段。"""
    # 末间南檐压在旧台明上。续墙托到檐板底，避开脚石、原檩端及墙外树冠。
    for u,end in ((55,105),(69,118)):
        s.f(u,70,101,u,72,101,BRICK)
        s.flat(u,102,u,end,BRICK,69)
        s.flat(u,102,u,end,'andesite',70)
        s.f(u,71,102,u,72,end,PLASTER)
        s.flat(u,102,u,end,SLAB,73)
        s.f(u,70,end,u,72,end,BRICK)
        s.put(u,73,end,'polished_deepslate_slab')
    # 西头外仍留南北直巷。只在旧路两处断草带接地，不据小比例线补横屋或门洞。
    s.flat(41,111,46,112,BRICK)
    s.flat(50,118,54,119,STONE)


def fuyuan_outer_return(s):
    """福园东排房南折。样1203南墙内的长横、短横和西侧纵屋，卷首图校轮廓。"""
    # 依东所倒座、排房末山与南墙放样。原门轴在图东偏，保留现有纵路及墙外横路。
    # 横屋分格随近邻柱距取整，向院开门、不定房名。两山和后檐封实。
    def room(studs,c,q,face,doors):
        l,r=studs[0],studs[-1]
        def lay(a,b,t,T,h,H,m):
            if q:
                s.f(t,h,a,T,H,b,m)
            else:
                s.f(a,h,t,b,H,T,m)
        back=c-face*3
        front=c+face*3
        lay(l-1,r+1,c-4,c+4,69,73,'air')
        lay(l-1,r+1,c-4,c+4,69,69,'polished_andesite')
        lay(l,r,c-3,c+3,69,69,BRICK)
        for k in (l,r):
            lay(k,k,c-3,c+3,70,70,BRICK)
            lay(k,k,c-3,c+3,71,72,PLASTER)
        for b in (front,back):
            lay(l,r,b,b,70,70,BRICK)
            lay(l,r,b,b,71,72,PLASTER)
            lay(l,r,b,b,73,73,'dark_oak_log[axis='+('z' if q else 'x')+']')
        for i,k in enumerate(studs):
            for b in (front,back):
                lay(k,k,b,b,70,70,STONE)
                lay(k,k,b,b,71,72,FRAME)
            lay(k,k,c-3,c+3,73,73,'spruce_log[axis='+('x' if q else 'z')+']')
            if k==r:continue
            end=studs[i+1]
            m=(k+end+1)//2
            if m in doors:
                lay(m-1,m+1,front,front,70,72,'air')
                lay(m-1,m+1,front,front+face,69,69,STONE)
                stair=front+face*2
                inward=('west' if face>0 else 'east') if q else ('north' if face>0 else 'south')
                lay(m-1,m+1,stair,stair,69,69,'stone_brick_stairs[facing='+inward+']')
                for j in (-1,1):
                    hinge=('north' if j>0 else 'south') if q else ('west' if j>0 else 'east')
                    lay(m+j,m+j,front-face,front-face,70,72,'spruce_trapdoor[open=true,facing='+hinge+']')
            else:
                lay(k+1,end-1,front,front,71,72,GLASS)
                lay(m,m,front,front,71,72,'stripped_spruce_log')
                if l<k and end<r:
                    lay(m-1,m+1,back,back,72,72,GLASS)
        # 檐下悬挑和梁端为通例取意。山墙不另开口。
        for k in studs:
            lay(k,k,front+face,front+face,73,73,'spruce_log[axis='+('x' if q else 'z')+']')
            if k not in (l,r):
                lay(k,k,c-2,c-2,72,72,'dark_oak_stairs[half=top,facing='+('west' if q else 'north')+']')
                lay(k,k,c+2,c+2,72,72,'dark_oak_stairs[half=top,facing='+('east' if q else 'south')+']')
        fuyuan_gable(s,l,r,c,3,74,int(q))

    # 让出南墙脚和福园门台明。低檐共用周围灰瓦做法。横院三处踏道就近接砖路。
    s.f(2,69,137,47,72,140,'air')
    s.flat(2,139,47,140,BRICK)
    s.flat(8,141,22,141,'andesite')
    s.flat(2,141,5,142,BRICK)
    s.flat(13,141,17,142,BRICK)
    for u in (9,25,41):
        s.flat(u-1,137,u+1,138,BRICK)
    # 北房西密东疏，取十格间架，不读作有题签的精确间数。
    room((3,7,11,15,19,23,27,32,38,43,47),132,False,1,(9,25,41))
    room((7,11,15,19,23),147,False,-1,(13,17))
    room((139,143,149),-3,True,1,(141,))
    # 短隔沿西屋两山回折。东面留巷，不借门楼、不在城垣穿洞。
    def wall(u,v,U,V):
        s.flat(u,v,U,V,BRICK,69)
        s.flat(u,v,U,V,'andesite',70)
        s.f(u,71,v,U,72,V,PLASTER)
        s.flat(u,v,U,V,SLAB,73)
    wall(-3,135,2,135)
    wall(-3,136,-3,138)
    wall(1,149,6,149)
    # 西纵屋的后角抵南墙砖脚。只接到已有底石，不改宫墙。
    wall(-3,150,-3,151)
    s.f(-3,70,152,-3,72,152,PLASTER)
    s.put(-3,73,152,SLAB)
    # 晚图东缘只见墙。向南续到既有横路两边，横路三格留通，不恢复早图纵屋。
    # 末排西夹巷在两段既有砖路之间隔草十三格，仅续三格宽，门前旧石地不动。
    s.flat(49,100,51,112,BRICK)
    s.flat(50,120,53,121,STONE)
    s.flat(67,147,71,149,BRICK)
    wall(69,119,69,146)
    wall(69,150,69,152)
    s.f(69,70,153,69,72,153,PLASTER)
    s.put(69,73,153,SLAB)
    for v in (146,150):
        s.f(69,69,v,69,72,v,BRICK)
        s.put(69,73,v,'polished_deepslate_slab')

    fuyuan_southwest_yard(s,room,wall)


def fuyuan_southwest_yard(s,room,wall):
    """故宫书00005462、样1704和样1203。西所南墙外，北长列、南分列及东端短纵屋。"""
    # 从西所与南侧长垣定位。门轴在两排院间，侧院由西头绕进，不在宫墙上开新门。
    # 依地盘邻屋的小间和低台折算。北侧东西横路、行树及墙脚均保留。
    s.flat(-129,118,-127,139,BRICK)
    s.flat(-129,118,-127,139,'air',69)
    s.flat(-137,138,-58,140,BRICK)
    s.flat(-58,140,-58,142,BRICK)
    s.flat(-126,127,-126,135,'andesite')
    s.flat(-137,138,-58,140,'air',69)
    s.flat(-133,138,-132,140,'polished_andesite')
    s.flat(-116,138,-115,140,'polished_andesite')
    for u in (-112,-90,-68):
        s.flat(u-1,139,u+1,139,STONE)
    # 东折朝院内开。南排用三处独立山面表达图上分缝，西头一小段仅见于故宫全图。
    studs=(-120,-115,-109,-104,-98,-93,-87,-82,-76,-71,-65,-60)
    room(studs,133,False,1,(-112,-90,-68))
    room((-142,-137,-132,-127,-122),145,False,-1,(-134,-129))
    room((-109,-103,-97,-91),145,False,-1,(-100,))
    room((-85,-79,-73,-67),145,False,-1,(-76,))
    room((138,143,148),-53,True,-1,(141,))
    # 短墙接山。折角不压屋面的挑檐，东纵屋南山抵原垣墙砖脚。
    wall(-59,136,-53,136)
    wall(-53,137,-53,137)
    wall(-66,148,-57,148)
    wall(-53,149,-53,150)
    # 此处宫墙砖脚比墙身向北多出一格，保留底石，接墙至砖脚上端。
    s.put(-53,70,151,'andesite')
    s.f(-53,71,151,-53,72,151,PLASTER)
    s.put(-53,73,151,SLAB)
    # 长列梁下见柱，门后只做梃和通枋，保留东西横行。折扇和低窗按同院用材。
    for u in (studs[3],studs[8]):
        s.flat(u,131,u,135,'dark_oak_log[axis=z]',73)
        for v in (131,135):
            s.put(u,70,v,'polished_andesite')
            s.f(u,71,v,u,72,v,FRAME)
            s.put(u,72,v+(1 if v==131 else -1),'spruce_stairs[half=top,facing='+('north' if v==131 else 'south')+']')
    for u in (-112,-90,-68,-134,-129,-100,-76):
        v=136 if u in (-112,-90,-68) else 142
        for q in (-1,1):
            s.f(u+2*q,70,v,u+2*q,72,v,'stripped_dark_oak_log')
        s.flat(u-1,v,u+1,v,'dark_oak_log[axis=x]',73)
        s.flat(u-1,v,u+1,v,'smooth_stone',69)
    for v in (139,143):
        s.f(-56,70,v,-56,72,v,'stripped_dark_oak_log')
    s.flat(-56,140,-56,142,'dark_oak_log[axis=z]',73)


def fuyuan_joined_eaves(s,east):
    """样017-1-2。两所五间前后廊、前中进耳屋贴山和错门内的大折壁。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    # 两座贴山之间留原有的三格横口。旧导览577、603从西耳北侧经过三条缝，
    # 这三处只收横楣，不把既有借道说成地盘上另有门。
    for z in (35,-13):
        for u in (-16,16):
            for side in (-1,1):
                passage=u==-16 and side<0 and (east or z==35)
                for off in (2,3,4):
                    v=z+side*off
                    if passage:
                        if off!=3:
                            s.put(u,72,v,'spruce_stairs[half=top,facing='+('south' if off==2 else 'north')+']')
                    else:
                        s.put(u,70,v,BRICK)
                        s.f(u,71,v,u,72,v,FRAME if off==2 else PLASTER)
                    if off==3:
                        s.put(u,73,v,'dark_oak_log[axis=z]')

    # 图上每面六道柱线。柱头往内接格扇框，挑木在上，两行廊步不落地添柱。
    for z,depth in ((35,4),(-13,5),(-48,4)):
        for side in (-1,1):
            face='south' if side>0 else 'north'
            back='north' if side>0 else 'south'
            line=z+side*depth
            for u in (-15,-9,-3,3,9,15):
                for i,direction in ((1,back),(2,face)):
                    v=line+i*side
                    if at(u,74,v)=='air':
                        s.put(u,74,v,'spruce_log[axis=z]')
                        if at(u,73,v)=='air':
                            s.put(u,73,v,'dark_oak_stairs[half=top,facing='+direction+']')
            # 明间原有收扇。横楣随内柱接梁。西所次、梢作窗记，东所不套画西所窗棂。
            s.flat(-2,line,2,line,'dark_oak_log[axis=x]',74)
            if not east:
                for mid in (-12,-6,6,12):
                    for dx in (-2,-1,1,2):
                        u=mid+dx
                        if at(u,73,line)==GLASS and at(u,73,line+side)=='air':
                            s.put(u,73,line+side,'oak_trapdoor[open=true,facing='+face+']')
        # 明间两侧原居室短隔贯穿梁下，顺横行口收两个上角。原隔心、铺设与家具均留。
        for u in (-3,3):
            s.flat(u,z-1,u,z+1,'dark_oak_log[axis=z]',74)
            for i,face in ((-1,'north'),(1,'south')):
                if at(u,73,z+i)=='air':
                    s.put(u,73,z+i,'spruce_stairs[half=top,facing='+face+']')

    # 图120东院注砖影壁。夹道侧大壁一横一折，错开两道门。贴墙处沿用墙帽，
    # 两翼半瓦托住脊带，折角与出头相接。小折壁台旁窄口和砖地均不动。
    # 两道墙均在东所绘北夹道时定稿，等东所画完再一次收瓦，坐标相对东所。
    if not east:
        return
    for side,tip,v,span,depth in ((-1,-56,-43,6,4),(1,-31,-53,7,5)):
        for i in range(span):
            x=tip-i*side
            s.put(x,73,v,SLATE)
            for w in (v-1,v+1):
                if at(x,73,w)=='air':s.put(x,73,w,SLAB)
        for w in range(v-depth,v+1):
            s.put(tip,73,w,SLATE)
            for x in (tip-1,tip+1):
                if at(x,73,w)=='air':s.put(x,73,w,SLAB)
        for x,w in ((tip,v-depth-1),(tip+side,v+1)):
            if at(x,73,w)=='air':s.put(x,73,w,SLAB)


def fuyuan_ear_junctions(s,east):
    """图120两所三进的正、耳房。低檐抵山，后进小影壁向院心延一格。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    def infill(u,h,v,m):
        if at(u,h,v)=='air':
            s.put(u,h,v,m)

    for side in (-1,1):
        u=side*16
        for z in (35,-13,-48):
            # 低屋脊檐向内收到高屋山墙。落在原两列柱间，不截旁边的旧穿行线。
            for j in range(-5,6):
                v=z+j
                a=abs(j)
                if a==5:
                    infill(u,74,v,SLAB)
                    infill(u,73,v,'dark_oak_stairs[half=top,facing='+('south' if j<0 else 'north')+']')
                    continue
                infill(u,74,v,'spruce_log[axis=z]' if a<4 else 'dark_oak_log[axis=x]')
                for h in range(75,77-a//2):
                    infill(u,h,v,SLATE if h==76-a//2 else 'spruce_planks')
                if a in (1,3):
                    infill(u,77-a//2,v,SLAB)
                if a in (0,2,4):
                    infill(u,73,v,'dark_oak_log[axis=x]')
            # 后进两端原来从台沿一直漏到室内。依贴山轮廓封肩，横向仍走三格。
            if z==-48:
                for j in (-4,-3,-2,2,3,4):
                    v=z+j
                    infill(u,70,v,BRICK)
                    for h in (71,72,73):
                        infill(u,h,v,FRAME if abs(j)==2 else PLASTER)
                for j in (-1,1):
                    infill(u,73,z+j,'dark_oak_stairs[half=top,facing='+('north' if j<0 else 'south')+']')
                # 罩房横道与耳房北阶原隔两行草。按已有踏面宽续铺，止于石阶脚。
                for x in range(18,21):
                    if at(side*x,69,-54).startswith('stone_brick_stairs'):
                        for v in (-56,-55):
                            if at(side*x,69,v)=='air':
                                infill(side*x,68,v,BRICK if v==-56 else 'andesite')

    # 后正房旁两小折壁，以墙心至折角计四格。只移内折脚，不向北封台沿窄道。
    q=-1 if east else 1
    old,tip=12*q,11*q
    if (at(old,71,-58)=='andesite' and at(13*q,71,-56)==BRICK
            and all(at(tip,h,v)=='air' for v in (-58,-57,-56) for h in range(69+(v==-56),74))):
        for v in (-58,-57):
            for h in range(69,74):
                s.put(tip,h,v,at(old,h,v))
                s.put(old,h,v,'air')
            infill(old,68,v,BRICK)
            infill(tip,68,v,BRICK)
        for h in range(70,74):
            s.put(tip,h,-56,at(old,h,-56))
            s.put(old,h,-56,at(13*q,h,-56))
        if at(old,73,-59)==SLAB and at(tip,73,-59)=='air':
            s.put(tip,73,-59,SLAB)
            s.put(old,73,-59,'air')


def fuyuan_rear_returns(s,east):
    """样017-1-2。后正房夹道侧有小门和短折壁，沿山直收到后罩。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    # 后廊两端：沿两座柱头接短枋，下面仍留两格并行，勿横封檐廊。
    for q in (-1,1):
        u=15*q
        if (at(u,71,-55)=='stripped_warped_stem' and at(u,71,-52)==FRAME and
                all(at(u,h,v)=='air' for h in (73,74) for v in (-54,-53))):
            s.flat(u,-54,u,-53,'dark_oak_log[axis=z]',74)
            for v,face in ((-54,'north'),(-53,'south')):
                s.put(u,73,v,'dark_oak_stairs[half=top,facing='+face+']')

    # 两侧贴房以横梁端头为界，逐跨接背檩，不把相邻几座用房串成长屋。
    # 门头用半板收在挑沿下，依现存槛口，五间的长口不比照两间短口。
    for q in (-1,1):
        inner=(q<0)==east
        end=(-39,-34,-29,-23,-18,-13) if inner else (-54,-48,-42)
        front=(29,34,39,43)
        # 未并入后院细样的底本保留其原架距，只有已见横梁的区间才补檩。
        if at(q*37,73,end[0])!='spruce_log[axis=x]':
            end=(-38,-33,-29,-23,-19,-14) if inner else (-53,-48,-43)
            front=(28,32,38,42)
        for axes in (end,front):
            for l,r in zip(axes,axes[1:]):
                if all(at(q*37,73,v)=='spruce_log[axis=x]' for v in (l,r)):
                    for v in range(l+1,r):
                        if at(q*37,73,v) in ('air',PLASTER) and at(q*37,74,v)==SLATE:
                            s.put(q*37,73,v,'dark_oak_log[axis=z]')
                        if ((at(q*33,69,v)==STONE or (front[0]==28 and at(q*33,71,v).startswith('oak_trapdoor'))) and
                                at(q*32,74,v)==SLAB and
                                at(q*32,73,v)=='air'):
                            s.put(q*32,73,v,'spruce_slab[type=top]')

    # 后院外侧两间北门的踏下，短石落在沿墙砖道与后罩横道的转角内侧。
    a=1 if east else -1
    if at(31*a,69,-51).startswith('stone_brick_stairs'):
        for v in range(-56,-49):
            for j in (29,30):
                if at(a*j,68,v)==at(a*j,69,v)=='air':
                    s.put(a*j,68,v,('andesite' if j==30 else 'gravel') if v<-52 else STONE)

    # 夹道侧的小折壁端部对应北梃。露头用薄面收至梃旁，保留北端绕行的窄道。
    u=-15*a
    if at(u,72,-59)=='dark_oak_log[axis=z]' and at(-12*a,71,-58)=='andesite':
        for v in (-59,-58):
            s.flat(u-1,v,u+1,v,STONE)
        for v in (-60,-57):
            for i,face in ((-1,'east'),(1,'west')):
                if at(u+i,72,v)=='air':
                    s.put(u+i,72,v,'dark_oak_stairs[half=top,facing='+face+']')
        # 这一格下方的老路靠近台沿，压顶略挑。无实据增门楼，保留原檐高。
        tip=-12*a
        if at(tip,73,-59)=='air':
            s.put(tip,73,-59,SLAB)
        s.put(tip,72,-58,BRICK)
        for x in (-12*a,-13*a,-14*a):
            s.put(x,73,-56,SLATE)
        s.put(tip,73,-57,SLATE)

    # 分区底本有后罩山柱和两条纵墙，缺横墙和穿墙门。仅在整段空缺，
    # 两旧纵墙均为实墙时合龙。已有北门的总装走下方接檐，不重砌。
    if (east and all(at(x,71,-69)=='stripped_spruce_log' for x in (-55,-33))
            and all(at(x,71,v)=='air' for x in range(-54,-33) for v in (-69,-68))
            and at(-50,71,-46)==at(-38,71,-56)==PLASTER):
        s.wall(-54,-69,-34,-69,h=4)
        for x in (-50,-38):
            s.wall(x,-68,x,-67,h=4)
        s.flat(-45,-72,-43,-67,STONE)
        s.f(-45,69,-69,-43,71,-69,'air')
        for x in (-46,-42):
            s.put(x,69,-69,STONE)
            s.f(x,70,-69,x,71,-69,FRAME)
        s.flat(-46,-69,-42,-69,'dark_oak_log[axis=x]',72)
        s.flat(-46,-69,-42,-69,SLAB,74)
        fuyuan_north_leaves(s)

    # 北口居中。横墙在两端房山内收，门侧两条纵墙分别与横墙丁交。
    # 旧披水在交点只余半片，横向脊带与纵墙顶错半格，补齐转角，门洞不增柱。
    if east and at(-44,72,-69)=='dark_oak_log[axis=x]':
        for x,q in ((-50,-1),(-38,1)):
            if at(x,73,-68)==SLAB and at(x,72,-68)==PLASTER:
                s.put(x,73,-68,SLATE)
                s.put(x,74,-68,SLAB)
                s.put(x,74,-69,SLAB)
                for i in (1,2,3,4):
                    s.put(x+i*q,74,-69,SLAB)
        # 砖道过门，不抬槛。南北两面补楣枋下的短木，收在门肩两端。
        for x in (-46,-42):
            for v,face in ((-70,'south'),(-68,'north')):
                if at(x,72,v)=='air':
                    s.put(x,72,v,'dark_oak_stairs[half=top,facing='+face+']')
        for v in (-70,-68):
            s.flat(-45,v,-43,v,'spruce_log[axis=x]',72)


def fuyuan_wall_ends(s,east):
    """样017-1-2。短墙随两厢的耳房收头，后罩贴墙处用一层压顶。"""
    # 两所中厢南耳和前正房耳房之间的短墙。墙身在耳房山柱内一格，
    # 未补此一格时墙头仅斜触柱角。横隔在山外另一端，不能拉穿耳房。
    for q in (-1,1):
        u=21*q
        s.put(u,70,26,'andesite')
        s.f(u,71,26,u,72,26,BRICK)
        s.put(u,73,26,SLATE)
        s.put(u,74,26,SLAB)
        s.flat(u,27,u,29,'andesite',70)
        # 门外既有两行砖地在贴墙三间的台明前断四格。只接到旧纵路。
        # 前正房南边已有窄门。铺法按两端推配，保留院中原地面。
        s.flat(27*q,42,30*q,43,BRICK)
        # 贴台明折到现有三步阶脚。纵路原宽两格，台沿前突恰占一格。
        s.flat(30*q,38,30*q,41,BRICK)
        s.flat(30*q,35,30*q,37,'andesite')
        # 后罩外耳至外墙高差一格。沿横墙续半瓦。四个纵横交点原先
        # 叠了两层悬空半瓦，将靠院一面挑檐收齐在原纵墙的上层。
        s.flat(34*q,-69,37*q,-69,SLAB,74)
        s.put(38*q,73,-67,PLASTER)
        # 纵墙已有压顶，夹道两侧为整瓦，东西总墙内挑为半瓦。
        s.put(37*q,73,-67,'air')
        if (q<0)==east:
            s.put(39*q,73,-67,'air')
        else:
            # 外边倒座的山柱和总墙间，原台沿上方有三格深的空缝。
            # 按晚图沿原墙止于倒座南皮，保留门楼前横道的宽度。
            s.flat(38*q,86,38*q,88,'cobblestone',70)
            s.f(38*q,71,86,38*q,73,87,PLASTER)
            s.f(38*q,71,88,38*q,73,88,BRICK)
            s.put(38*q,70,88,'polished_andesite')
    if east:
        # 东南砖腿两山背面，墙心的整瓦被挑檐截成半片。仍从两墩中横穿。
        for v in (90,98):
            s.put(39,74,v,SLATE)


def study_lane(s,east=False):
    fuyuan_plan(s,east)
    if not east:fuyuan_west_lights(s)
    fuyuan_rear_joinery(s)
    fuyuan_lane_openings(s,east)
    fuyuan_wing_leaves(s)
    fuyuan_inner_doors(s,east)
    fuyuan_lane_ends(s,east)
    fuyuan_well_stones(s,east)
    if east:fuyuan_north_leaves(s)
    fuyuan_passage_jambs(s,east)
    fuyuan_front_walls(s)
    if east:ruyi_forecourt_gates(s)
    if east:ruyi_west_eaves(s)
    if east:ruyi_west_joint(s)
    fuyuan_rear_returns(s,east)
    fuyuan_ear_junctions(s,east)
    if east:fuyuan_south_tails(s)
    if east:fuyuan_outer_return(s)
    if east:fuyuan_rows_north(s)
    fuyuan_wall_ends(s,east)
    fuyuan_joined_eaves(s,east)
    if east:fuyuan_south_west_range(s)
    fuyuan_back_courts157(s,east)


def fuyuan_back_courts157(s,east):
    """样017-1-2后罩五间、两耳各三。按共山接天井短隔，保留内侧小门与外侧实墙。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v) or 'air'

    # 两所各两道共山。原下半瓦三片分层悬空，改作砖肩压瓦。
    # 墙线到后正房廊柱即止，不加旧图中耳房南侧的游廊，不把夹道开成对外门。
    for u in (-15,15):
        if at(u,74,-61)!=BRICK or at(u,75,-60)!=SLAB:
            continue
        s.put(u,74,-70,BRICK)
        s.put(u,74,-60,BRICK)
        for v in range(-60,-55):
            if at(u,73,v)==SLAB:
                s.put(u,73,v,SLATE)
        for v in (-59,-58,-57):
            s.put(u,74,v,SLAB)
    # 下檐沿既有十一间檐口收头。挑木与封檐厚度按木构推配，保留背巷与六处原阶。
    for v,face in ((-70,'south'),(-60,'north')):
        for u in range(-33,34):
            if at(u,75,v)!=SLAB or at(u,74,v)!='air':
                continue
            on_post=(u+33)%6==0
            s.put(u,74,v,'spruce_log[axis=z]' if on_post else 'spruce_slab[type=top]')
            if on_post and at(u,73,v)=='air':
                s.put(u,73,v,'dark_oak_stairs[half=top,facing='+face+']')
    # 南面每段明间上接短枋，石踏步照旧。窗记与门扇分读，东所略绘处不增格。
    for mid in (-24,0,24):
        s.flat(mid-2,-60,mid+2,-60,'dark_oak_log[axis=x]',74)
        for d in (-2,2):
            s.put(mid+d,73,-60,'spruce_stairs[half=top,facing=north]')
    if not east:
        for u in (-30,-18,-12,-6,6,12,18,30):
            for d in (-2,-1,1,2):
                x=u+d
                if at(x,72,-61)==GLASS and at(x,72,-60)=='air':
                    s.put(x,72,-61,'white_stained_glass')
                    s.put(x,72,-60,'oak_trapdoor[facing=south,open=true]')


def fuyuan_south_west_range(s):
    """福园二所南墙外的西组横房。故宫书00005462、样1203、样1704。
    屋列分计，间数与开门据图上分缝推配。与东所砖腿门、园门均不共墙。
    """
    b=s.b
    # 样1203图90、故宫书00004140。接福园门外沟既有西端，水面优先。
    # 只续到本组房西界。西收头是交接点，勿当作图中沟源或杜撰水闸。
    for j in range(-3,4):
        b.water(1862+abs(j),2559+j,2018+abs(j),2559+j)
    # 西头短排接西折短垣，留出由横道绕入的西口。长房同一建筑只由 southwest_yard 生成。
    # 西檐挑出一格，墙身在两山间止于砖脚。西头四间与中列分置。
    for a,w,c,d in ((1862,2517,1862,2521),(1863,2517,1873,2517),(1883,2527,1894,2527)):
        b.fill(a,69,w,c,69,d,BRICK)
        b.fill(a,70,w,c,70,d,'andesite')
        b.fill(a,71,w,c,72,d,PLASTER)
        b.fill(a,73,w,c,73,d,SLAB)
    b.fill(1862,70,2517,1862,72,2517,BRICK)
    b.fill(1873,70,2517,1873,72,2517,BRICK)


def ruyi_west_joint(s):
    """样017-1-2。西边墙沿两间附屋的山面，前后短墙各接一根角柱。"""
    def at(v,h):
        return s.b.get(s.x-26,h,s.z+v)
    # 檐口仍挑到原线。墙帽退一格，山身用原墙与柱，不在山外再立第二道墙。
    s.f(-27,69,-98,-27,73,-75,'air')
    s.flat(-28,-97,-28,-75,'air',74)
    s.put(-27,74,-99,'air')
    s.flat(-27,-98,-27,-75,SLAB,74)
    s.flat(-27,-91,-27,-80,'air',74)
    for v in (-91,-80):
        s.put(-27,74,v,'spruce_log[axis=x]')
    for start,end in ((-97,-93),(-78,-75)):
        s.f(-26,69,start,-26,70,end,'cobblestone')
        s.f(-26,71,start,-26,73,end,PLASTER)
        s.flat(-26,start,-26,end,SLATE,74)
        s.flat(-25,start,-25,end,SLAB,74)
    for v in (-92,-79):
        # 台明与檐下挑木之间是墙垛，不在屋身两端另开夹门。
        s.put(-26,70,v,BRICK)
        s.f(-26,71,v,-26,72,v,PLASTER)
    for v in (-90,-81):
        if at(v,71) in (None,'air'):
            s.put(-26,70,v,BRICK)
            s.f(-26,71,v,-26,73,v,PLASTER)


def ruyi_west_eaves(s):
    """样017-1-14、017-1-2。西附屋出檐参早画。后廊收头和椽底做法推拟。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v)
    board='spruce_slab[type=top]'
    end='stripped_spruce_log[axis=z]'
    # 西尽间的檐端探过柱身。在墙帽之上随原缓坡收边，不外移合墙，不抬柱。
    for v in range(-91,-79):
        if at(-27,74,v)!=SLATE:
            continue
        h=75+min(v+91,-80-v)//2
        if at(-26,h,v)!=SLATE:
            continue
        s.put(-27,h,v,SLATE)
        if at(-26,h+1,v)==SLAB:
            s.put(-27,h+1,v,SLAB)
        if h>75:
            s.put(-27,h-1,v,'dark_oak_slab[type=top]')
    # 与西间檐下长横带对齐。柱头的挑木保留，门上原有通枋、窗下槛不变。
    for z,step,face in ((-79,-1,'north'),(-92,1,'south')):
        for u in range(-26,-16):
            if at(u,74,z)!=SLAB:
                continue
            post=u in (-26,-21)
            tip='spruce_stairs[half=top,facing='+face+']'
            if not at(u,73,z):
                s.put(u,73,z,tip if post else board)
            if post:
                continue
            # 檐下留半格阴影，挑头与进深方向的椽底相应。按跨简化，不把刻线数作椽数。
            v=z+2*step
            projecting=(u+26)%5 in (1,3)
            if not at(u,74,v) and at(u,75,v)==SLATE:
                s.put(u,74,v,end if projecting else board)
            if projecting and at(u,73,z)==board:
                s.put(u,73,z,'dark_oak_stairs[half=top,facing='+face+']')
    # 西库北檐比附屋多出一格。椽底随各自檐高，按实有柱头收两跨交角。
    for u in range(-15,4):
        h=76 if at(u,76,-93)==SLAB else 75
        if at(u,h,-93)!=SLAB or at(u,h-1,-93):
            continue
        if u==3 and at(4,h-1,-93)==SLATE and at(3,h-3,-93):
            # 低廊西檐在这里收至高库。原挑木上方接横木，再承库檐的纵向椽端。
            s.put(u,h-1,-93,end)
            if not at(u,h-2,-93):
                s.put(u,h-2,-93,'stripped_spruce_log[axis=x]')
        elif u in (-15,3):
            s.put(u,h-1,-93,'polished_andesite_slab[type=top]')
        elif at(u,71,-92)==FRAME:
            s.put(u,h-1,-93,end)
            if not at(u,h-2,-93):
                s.put(u,h-2,-93,'spruce_stairs[half=top,facing=south]')
        else:
            s.put(u,h-1,-93,board)
    # 游廊北折向后院敞开，踏步上方西向的窄檐返到北墙。保留方框与天光。
    for v in range(-100,-93):
        if at(3,74,v)==SLAB and not at(3,73,v):
            s.put(3,73,v,'spruce_stairs[half=top,facing=east]' if v in (-100,-97) else board)
    for u in (5,6):
        if not at(u,74,-98) and at(u,75,-98) in (SLATE,'spruce_planks'):
            s.put(u,74,-98,'spruce_log[axis=x]')

def ruyi_forecourt_gates(s):
    """样017-1-2。西库前院两道墙门近乎对心，均宽于附屋北侧的小口。"""
    # 两道门以西库南檐与横道北墙之间的中线为准，不沿用四所旧图的南北错位。
    # 保持两墙墙心及檐根，门楣压在原墙帽下。收扇、石枕和过门石做法推拟。
    for u in (-16,4):
        s.flat(u-1,-78,u+1,-76,STONE)
        s.flat(u,-78,u,-76,'polished_andesite')
        s.f(u,69,-77,u,71,-77,'air')
        for v,face in ((-78,'south'),(-76,'north')):
            end=v+(-1 if v==-78 else 1)
            s.put(u,69,end,STONE)
            s.f(u,70,end,u,71,end,'stripped_spruce_log')
            s.f(u,69,v,u,71,v,'spruce_trapdoor[facing='+face+',open=true]')
            # 薄贴面随框收在西面，不让侧扇拦住外侧一格横步。
            s.f(u-1,70,end,u-1,71,end,'dark_oak_trapdoor[facing=west,open=true]')
        s.flat(u-1,-79,u-1,-75,'dark_oak_trapdoor[facing=west,open=true]',72)
        s.flat(u,-79,u,-75,'dark_oak_log[axis=z]',72)
        s.flat(u,-78,u,-76,BRICK,73)
        s.put(u,73,-75,BRICK)
        if u==4:
            s.put(u,73,-79,BRICK)


def fuyuan_rear_joinery(s):
    """样017-1-2。后罩十一间进深相同，耳房檐枋不再低一整层。"""
    # 只在后罩与左右三间已经共山、相接门框齐全时接榫。独立旧模没有这排木框。
    if any(s.b.get(s.x+u,70,s.z-61)!=FRAME
           for mid in (-24,0,24) for u in (mid-2,mid+2)):
        return
    X,Z='spruce_log[axis=x]','dark_oak_log[axis=z]'
    post='stripped_spruce_log'
    for q in (-1,1):
        # 五间中段及共山 x=±15 的脊线原位。两耳同高接檐，山顶留分界。
        end=33*q
        lo,hi=16*q,end
        for v in range(-70,-59):
            rise=5-abs(v+65)
            s.f(lo,74,v,hi,78,v,'air')
            if rise==0:
                s.flat(lo,v,hi,v,SLAB,75)
                continue
            h=75+rise//2
            s.flat(lo,v,hi,v,X,h-1)
            s.flat(lo,v,hi,v,SLATE,h)
            if rise%2 and rise<5:
                s.flat(lo,v,hi,v,SLAB,h+1)
            if rise==5:
                s.flat(lo,v,hi,v,'polished_deepslate',h)
            s.f(end,74,v,end,h-1,v,BRICK)
            s.put(end,h,v,SLATE)
        s.f(end,73,-68,end,73,-62,PLASTER)
        s.flat(lo,-69,hi,-69,PLASTER,73)
        s.flat(lo,-61,hi,-61,'spruce_log[axis=x]',73)
        for u in (21*q,27*q,33*q):
            for v in (-69,-61):
                s.put(u,73,v,post)
            s.flat(u,-69,u,-61,Z,74)
            s.flat(u,-67,u,-63,'spruce_log[axis=z]',75)
        # 旧矮屋的穿枋已提至上层。留短隔与案架，上端只接本间梁下。
        for u in (21*q,27*q):
            s.flat(u,-68,u,-62,'air',73)
        s.flat(27*q,-68,27*q,-67,FRAME,73)
    # 西所后罩及附耳的明间都见四小格。两旁平扇，内扇收向边梃。
    # 东所未逐个画门窗，依西所取同式。外侧两格贴肩，门中留三格。
    for u in (-24,0,24):
        s.flat(u-2,-61,u+2,-61,'dark_oak_log[axis=x]',73)
        for q in (-1,1):
            s.f(u+2*q,70,-62,u+2*q,72,-62,'air')
            fuyuan_leaf(s,u+2*q,-61,'south')
            fuyuan_leaf(s,u+q,-61,'east' if q<0 else 'west')
            s.put(u+2*q,73,-61,'stripped_spruce_log')
            s.put(u+2*q,73,-62,'dark_oak_stairs[half=top,facing=south]')


def fuyuan_wing_leaves(s):
    """三间厢房临院明间见长格，背面见短口。保留厢前檐步与后侧夹路。"""
    for q in (-1,1):
        for z in (-31,11,60):
            # 临院四扇在内柱线上收口。门梃、启闭朝向按能在厢内横过推配。
            front=22*q
            if any(s.b.get(s.x+front,70,s.z+z+k)!=FRAME for k in (-2,2)):
                continue
            for k in (-1,1):
                s.f(23*q,70,z+2*k,23*q,72,z+2*k,'air')
                fuyuan_leaf(s,front,z+2*k,'west' if q>0 else 'east')
                fuyuan_leaf(s,front,z+k,'south' if k<0 else 'north')
            # 后檐口不加宽。西所后进西厢旁可见扇门字样，扇数仅作推拟。
            for t,face in ((-1,'south'),(0,'north')):
                fuyuan_leaf(s,30*q,z+t,face,solid=True)


def fuyuan_north_leaves(s):
    """图120北端二分，东西两处墙口与折屏保留前后错位。"""
    if s.b.get(s.x-44,72,s.z-69)!='dark_oak_log[axis=x]':
        return
    for u,face in ((-45,'east'),(-43,'west')):
        s.f(u,69,-69,u,71,-69,'spruce_trapdoor[facing='+face+',open=true]')
    # 仍以北口和五间房北山为准。两侧门与各自折壁成组，东门较西门偏北约十格。
    # 西所门中 -46，东所门中 -56。门扇收边，楣顶原墙瓦不断。
    for u,v,q,arm,depth in ((-50,-46,-1,6,4),(-38,-56,1,7,5)):
        if q>0:
            # 东门南旧肩归墙，旧踏面接砖道。
            s.f(u,69,-53,u,70,-53,'cobblestone')
            s.f(u,71,-53,u,73,-53,PLASTER)
            s.flat(u-3,-54,u+1,-54,BRICK)
        s.flat(u-3*q,v-1,u+q,v+1,STONE)
        s.flat(u,v-1,u,v+1,BRICK,73)
        for z in (v-2,v+2):
            s.put(u,69,z,STONE)
            s.f(u,70,z,u,71,z,FRAME)
            s.put(u,73,z,PLASTER)
        s.flat(u,v-2,u,v+2,'dark_oak_log[axis=z]',72)
        s.f(u,69,v,u,71,v,'air')
        for z,face in ((v-1,'south'),(v+1,'north')):
            s.f(u,69,z,u,71,z,'spruce_trapdoor[facing='+face+',open=true]')
        # 图中东折壁比西折壁长，取七格、六格。两门分别从北端绕出。
        old=-43 if q<0 else -51
        s.f(u+q,69,old,u+5*q,73,old,'air')
        s.f(u+5*q,69,old-4,u+5*q,73,old,'air')
        # 将院侧既有砖路接入折角，过门石仍止于门内一格。铺地材质推配。
        s.flat(u+2*q,v+2-depth,u+(arm-1)*q,v+2,BRICK)
        for i in range(1,arm+1):
            a=u+i*q
            start=v+3-depth if i==arm else v+3
            for b in range(start,v+4):
                s.put(a,69,b,'polished_andesite')
                s.f(a,70,b,a,72,b,'andesite' if i in (1,arm) else BRICK)
                s.put(a,73,b,SLAB)

def fuyuan_well_stones(s,east):
    """图120四处方中带圆。按各自井中距东壁留位，方石齐地以让过道。"""
    # 旧稿四井都离东壁四格。北井随厢后夹路折合至五格。南井按图距约八格。
    for z,u in ((-4,34 if east else 33),(77,34 if east else 30)):
        s.flat(33,z-1,35,z+1,'air',69)
        # 方盘四角取深色，中央以水釜示意。井深与汲具未定。
        for a in (-1,0,1):
            for c in (-1,0,1):
                s.put(u+a,68,z+c,'polished_andesite' if a*c else STONE)
        s.put(u,69,z,'water_cauldron[level=3]')

        # 银灰薄片代井栏，方中见水。靠旧台座处收边，门边及路中仍可贴着走。
        for i,j,face in ((1,0,'east'),(-1,0,'west'),(0,1,'south'),(0,-1,'north')):
            if s.b.get(s.x+u+i,69,s.z+z+j) in (None,'air'):
                s.put(u+i,69,z+j,'iron_trapdoor[facing='+face+',open=true]')

def fuyuan_plan(s,east=False):
    """样017-1-2、样1203。四所改并东西二所，垂花门内各三进。"""
    s.land(-39,-100,39,101)
    s.flat(-3,-71,3,96,STONE)
    for q in (-1,1):
        s.wall(q*38,-67,q*38,85)
        s.flat(q*35,-67,q*37,84,BRICK)
    fuyuan_gate(s,east)
    # 各正房五间，两旁耳房。中进略深。后排罩房各有三间耳房。
    for j,z in enumerate((35,-13,-48)):
        d=17 if j==1 else 15
        s.room(0,z,31,d,5,'s','study','juan',h=7,furniture=False,eave=1)
        for q in (-1,1):
            s.room(q*19,z,5,9,1,'s','study','gable',h=5,furniture=False,eave=1)
            s.f(q*15,70,z-1,q*17,73,z+1,'air')
        fuyuan_rooms(s,z,j,east)
        if j==0 and not east:
            plaque(s,0,75,z+7,'洞天深處')
    fuyuan_back(s,east)
    for q in (-1,1):
        inner=(q<0)==east
        for j,z in enumerate((60,11,-31)):
            fuyuan_wing(s,q,z,j<2,inner,east)
            if j<2:
                s.tree(q*13,z+6,201+j+q+int(east)*43,True,7,pale=j==1 or (q>0)==east)
            elif inner:
                # 厢前旧石簇收回檐阶以外，石脚逐层着地，旁留横过的路。
                for dx,dz,h,stone in ((11,5,1,'cobblestone_slab'),(12,5,2,'andesite'),
                                      (12,6,1,'andesite_slab'),(13,5,2,'tuff'),
                                      (13,6,3,'andesite'),(14,6,1,'cobblestone_slab')):
                    s.f(q*dx,69,z+dz,q*dx,68+h,z+dz,stone)
                s.put(q*13,72,z+6,'mossy_cobblestone_slab')
        fuyuan_returns(s,q)
        fuyuan_side(s,q,inner,36,3)
        fuyuan_side(s,q,inner,-26 if inner else -48,5 if inner else 2)
        fuyuan_side_doors(s,q,inner)
        s.flat(q*31,-57,q*32,80,BRICK)
        s.flat(q*5,80,q*18,81,BRICK)
        # 倒座后檐只有一格挑沿，从外角收半级，不向横道另开门。
        s.put(q*36,69,89,'polished_andesite_slab')
    a=-1 if east else 1
    # 图120东所注砖影壁。夹道边两道折角错位，近正房后檐另见短折角。
    for u,v,length,turn in ((33,-51 if east else -43,5,4),(12,-56,4,2)):
        for x,z in ([(u+k,v) for k in range(length)]+[(u,v-k) for k in range(1,turn+1)]):
            if z!=-56:
                s.put(a*x,69,z,'polished_andesite')
            s.f(a*x,70,z,a*x,72,z,BRICK)
            if x==u or x==u+length-1 or z==v-turn:
                s.f(a*x,70,z,a*x,72,z,'andesite')
            s.put(a*x,73,z,SLAB)
    # 图117明注井，图120两所东侧各存两处方中带圆的井号。
    # 保留原土层，以盛水釜示意井口。井台与绳具无详图，止于低石圈。
    for v in (-4,77):
        s.flat(33,v-1,35,v+1,'polished_andesite_slab',69)
        s.put(34,69,v,'water_cauldron[level=3]')
        for u in (33,35):
            s.put(u,69,v,'stone_brick_stairs[facing='+('east' if u==33 else 'west')+']')
    if not east:
        s.mark('洞天深处',0,72)
        return
    # 两所之间留南北夹道。总门按图120在东南墙上，门内为东西通道。
    s.land(40,-99,76,101)
    s.flat(-49,-72,-39,96,BRICK)
    s.flat(-126,91,47,97,BRICK)
    s.flat(41,-100,46,110,BRICK)
    s.wall(-127,-74,-127,101)
    s.wall(-127,101,39,101)
    # 样017-1-2东南角砖腿门楼，门向东，双线在墩中有分缝。
    # 与倒座五间比取墩外七格、墩间三格。门扇推作贴墩内收，横道直通。
    s.wall(39,-100,39,101)
    s.f(37,69,93,41,73,95,'air')
    s.flat(36,93,42,95,STONE)
    s.flat(39,93,39,95,'polished_andesite')
    for a,face in ((-1,'south'),(1,'north')):
        v=94+2*a
        s.flat(37,v,41,v+a,'polished_andesite',69)
        s.f(37,70,v,41,72,v+a,BRICK)
        s.flat(37,v,41,v+a,STONE,73)
        s.put(39,69,v,STONE)
        s.f(39,70,v,39,72,v,FRAME)
        for u in (38,39):
            s.f(u,69,94+a,u,72,94+a,'dark_oak_trapdoor[facing='+face+',open=true]')
        s.flat(37,v,41,v,'dark_oak_log[axis=x]',73)
        s.flat(38,v+2*a,40,v+2*a,SLAB,74)
    # 两侧墩上架木，山尖随檩起。门内无台差。
    s.flat(39,91,39,97,'dark_oak_log[axis=z]',73)
    for u in (37,41):
        s.flat(u,91,u,97,'spruce_log[axis=z]',73)
    for i in (-1,1):
        s.flat(39+i,92,39+i,96,'spruce_planks',74)
    fuyuan_gable(s,91,97,39,2,74,1)
    # 西所最西五间从西数第二、三间交界，短墙向南出头，止于横道中段。
    # 只做图上这一段，贴后墙起步，南边仍能绕到尽端。
    s.f(-114,70,89,-114,72,95,PLASTER)
    s.flat(-114,89,-114,95,BRICK,69)
    s.flat(-114,89,-114,95,SLAB,73)
    s.f(-114,70,95,-114,72,95,BRICK)
    # 样017-1-2北横道注宽八尺。墙心至后檐五格，净留四格。
    s.wall(-127,-74,-8,-74)
    s.wall(-1,-74,39,-74)
    s.wall(-8,-74,-1,-74,(-5,))
    fuyuan_passages(s)
    fuyuan_rows(s)
    east_row_corner_apron(s)
    ruyi(s)
    ruyi_openings(s)
    ruyi_return_posts(s)


def ruyi_store(s,x,z,east):
    """样017-1-2两座库。量柱线比例分别落格，保留南面明间和两库之间的短廊。"""
    l,a,b,r=(8,13,20,25) if east else (-15,-10,-3,3)
    axes=(l,a,b,r)
    rear=z-(3 if east else 4)
    face=z+4
    # 北墙外不伸台阶。东库后廊比南廊稍深，西库前后对称。
    s.flat(l-1,z-6 if east else z-7,r+1,z+7,'andesite',69)
    s.flat(l,z-6,r,z+6,BRICK,69)
    s.flat(x-2,z+8,x+2,z+8,'stone_brick_stairs[facing=north]',69)
    if not east:
        s.flat(x-2,z-8,x+2,z-8,'stone_brick_stairs[facing=south]',69)
    for i in (l,r):
        s.flat(i,rear,i,face,BRICK,70)
        s.f(i,71,rear,i,74,face,PLASTER)
    for i,j in ((rear,z-6),(face,z+6)):
        s.flat(l,i,r,i,BRICK,70)
        s.f(l,71,i,r,73,i,'spruce_planks')
        for v in (i,j):
            s.flat(l,v,r,v,'dark_oak_log[axis=x]',74)
            for u in axes:
                s.put(u,70,v,STONE)
                s.f(u,71,v,u,73,v,FRAME)
        for u in axes:
            s.flat(u,i,u,j,'dark_oak_log[axis=z]',74)
            for n,d in ((-1,'east'),(1,'west')):
                if l<u+n<r:
                    s.put(u+n,73,j,'spruce_stairs[half=top,facing='+d+']')
    # 明间卸扇留正路，次间槛窗按间广收边。后壁封板，明间后壁留高窗。
    s.f(x-1,70,face,x+1,73,face,'air')
    for u in (x-2,x+2):
        s.f(u,70,face-1,u,73,face,WOOD)
        s.f(u,70,face,u,73,face,'stripped_spruce_log')
    s.flat(x-1,rear,x+1,rear,GLASS,73)
    for u in (a,b):
        s.flat(u,rear,u,face,'dark_oak_log[axis=z]',74)
        s.f(u,70,rear+1,u,73,rear+1,FRAME)
        if not east:
            s.f(u,70,rear+2,u,73,rear+2,WOOD)
    # 两架顺北壁收在次间。板、匣、搁具只示收贮功能，未据旧画院推定晚期库藏。
    for p,q,side in ((l+1,a-1,-1),(b+1,r-1,1)):
        m=(p+q)//2
        for i in range(p,q+1):
            if i in (p,q) and q-p==4:
                continue
            s.f(i,72,face,i,73,face,GLASS)
        s.f(m,72,face,m,73,face,'stripped_spruce_log')
        s.flat(p,face,q,face,'dark_oak_log[axis=x]',71)
        s.f(p,70,rear+1,q,73,rear+1,'spruce_planks')
        # 东库靠明间的一梃退到背板，架端挑空。西库进深较大，保留两面立梃。
        i,j=p+1,q-1
        for u in (p,q):
            if east and ((side<0 and u==q) or (side>0 and u==p)):
                i,j=min(i,u),max(j,u)
            else:
                s.f(u,70,rear+2,u,73,rear+2,FRAME)
        for y in (70,72):
            s.flat(i,rear+2,j,rear+2,'spruce_slab[type=top]',y)
        s.flat(p,rear+2,q,rear+2,'dark_oak_log[axis=x]',74)
        for u in range(p+1,q):
            s.put(u,71,rear+2,'oak_slab' if u==m else 'stripped_spruce_log[axis=z]')
            if side>0 or not east:
                s.put(u,73,rear+2,'spruce_slab' if u==m else 'dark_oak_slab')
        # 南窗下留一列低柜，东西次间横向贯通。东库北壁前移，山面少置一进。
        s.flat(p+1,z+2,q,z+2,'stripped_spruce_log[axis=x]',70)
        s.put(q,71,z+2,'oak_slab')
        s.put(p+1,71,z+2,WOOD)
        # 柜内板靠窗，柜前浅沿以行走净宽为限，不把纸案或笔架留在库内。
        s.flat(p+1,z+3,q,z+3,'spruce_slab[type=top]',70)
        if east:
            s.f(p,70,z+2,p,71,z+2,'spruce_trapdoor[facing=west,open=true]')
            s.flat(p+1,z+3,q,z+3,'dark_oak_trapdoor[facing=south,open=true]',71)
            s.put(p,70,z+3,WOOD)
            s.put(p,71,z+3,'stripped_spruce_log')
        else:
            j=p if side<0 else q
            s.flat(j,z-1,j,z,'spruce_planks',70)
            s.put(j,71,z-1,'dark_oak_slab')
            s.put(j,71,z,'stripped_spruce_log[axis=x]')
    # 小木作及灯位推拟。门外各一盏，短廊转角另设，库内不置明火。
    s.flat(x-1,z+5,x+1,z+5,'spruce_log[axis=x]',74)
    s.put(x,73,z+5,'lantern[hanging=true]')
    for u in axes:
        s.flat(u,z-5,u,z+5,'spruce_log[axis=z]',75)
    fuyuan_gable(s,l,r,z,6,76)


def ruyi_west(s):
    """样017-1-14、017-1-2。两小间与西库南檐齐，北檐较西库收一格。"""
    # 附屋处在西院墙与分院墙之间。两梢山面下砌灰砖，上抹灰。
    s.flat(-26,-92,-16,-79,BRICK,69)
    s.flat(-25,-90,-17,-81,'polished_andesite',69)
    # 两道院门在西库旁，一道通前院，一道通后院。石路从门口折到附屋两檐台阶。
    s.flat(-24,-77,-7,-76,BRICK)
    s.flat(-20,-96,-7,-95,BRICK)
    s.flat(-20,-94,-19,-94,BRICK)
    s.flat(-6,-96,2,-95,BRICK)
    s.flat(1,-99,2,-96,BRICK)
    for v in (-95,-77):
        s.flat(-17,v-1,-15,v+1,STONE)
    for u in (-26,-16):
        s.flat(u,-89,u,-82,BRICK,70)
        s.f(u,71,-89,u,74,-82,PLASTER)
    for v in (-89,-82):
        s.f(-25,70,v,-17,73,v,'spruce_planks')
        for u in (-26,-21,-16):
            s.f(u,70,v,u,74,v,FRAME)
        s.flat(-26,v,-16,v,'dark_oak_log[axis=x]',74)
    for v in (-91,-80):
        for u in (-26,-21,-16):
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,73,v,'stripped_spruce_log')
        s.flat(-26,v,-16,v,'spruce_log[axis=x]',74)
    # 绢本西间下有槛，东间取门。北墙不通门，以高窗采光。两道廊均可横过。
    for u in (-24,-20):
        s.flat(u,-89,u+1,-89,GLASS,73)
        s.flat(u,-89,u+1,-89,WOOD,72)
        if u==-24:
            continue
        s.f(u,70,-82,u+1,73,-82,'air')
        s.flat(u,-82,u+1,-82,GLASS,73)
        s.flat(u,-78,u+1,-78,'stone_brick_stairs[facing=north]',69)
        s.flat(u,-79,u+1,-79,STONE,69)
        s.flat(u,-82,u+1,-82,STONE,69)
        s.flat(u,-81,u+1,-81,'dark_oak_slab[type=top]',73)
    for u in (-25,-22,-18,-17):
        s.f(u,70,-82,u,73,-82,'stripped_spruce_log')
    s.flat(-20,-93,-19,-93,'stone_brick_stairs[facing=south]',69)
    # 前后廊沿墙走。每缝由外柱抬短梁入内柱，上承两坡檩木。
    for v,d in ((-91,1),(-80,-1)):
        s.flat(-25,v+d,-17,v+d,'spruce_planks',69)
        for u in (-26,-21,-16):
            facing='south' if d==1 else 'north'
            s.put(u,73,v+d,'spruce_stairs[half=top,facing='+facing+']')
            s.put(u,73,v-d,'dark_oak_stairs[half=top,facing='+facing+']')
    # 明缝与两山各一架，前后檐下出挑。低于两座库脊，沿分院墙收瓦。
    for u in (-26,-21,-16):
        s.flat(u,-91,u,-80,'spruce_log[axis=z]',74)
        s.flat(u,-89,u,-82,'dark_oak_log[axis=z]',75)
    for q,e in ((1,-92),(-1,-79)):
        for j in range(7):
            v=e+q*j
            h=74+(j+1)//2
            if j==0:
                s.flat(-26,v,-16,v,SLAB,h)
                continue
            if j>2:
                s.flat(-26,v,-16,v,'spruce_log[axis=x]',h-1)
            s.flat(-26,v,-16,v,SLATE,h)
            if j%2==0 and j<6:
                s.flat(-26,v,-16,v,SLAB,h+1)
            for u in (-26,-16):
                s.f(u,75,v,u,max(75,h-1),v,BRICK)
                s.put(u,h,v,SLATE)
        s.flat(-26,e+q*6,-16,e+q*6,SLAB,78)
    # 沿两间明缝设可横通的木隔。仅借分间线落架，透格与隔板属推配。
    s.flat(-21,-88,-21,-83,'dark_oak_log[axis=z]',73)
    for v,d in ((-88,1),(-83,-1)):
        s.put(-21,70,v,WOOD)
        s.f(-21,71,v,-21,72,v,GLASS)
        s.f(-21,70,v+d,-21,72,v+d,FRAME)
    s.flat(-21,-86,-21,-85,'stripped_spruce_log[axis=z]',69)
    # 西间设分层匣架，靠山留一窄柜。
    s.f(-25,70,-88,-22,72,-88,'spruce_planks')
    for u in (-25,-22):
        s.f(u,70,-87,u,73,-87,FRAME)
    for h in (70,72):
        s.flat(-24,-87,-23,-87,'spruce_slab[type=top]',h)
    s.put(-24,71,-87,'stripped_spruce_log[axis=z]')
    s.put(-23,71,-87,'dark_oak_planks')
    s.put(-24,73,-87,'oak_slab')
    s.put(-23,73,-87,'spruce_slab')
    s.flat(-25,-85,-25,-84,WOOD,70)
    s.put(-25,71,-85,'spruce_slab')
    # 东间北壁两道搁板。下案可理物，不将早期宫廷画院的画师席位沿用到晚库。
    s.flat(-20,-88,-18,-88,'dark_oak_slab[type=top]',72)
    s.put(-18,73,-88,'dark_oak_planks')
    s.put(-18,73,-87,'stripped_spruce_log[axis=z]')
    s.put(-18,72,-87,'spruce_slab[type=top]')
    s.flat(-20,-88,-18,-88,'spruce_planks',70)
    s.flat(-20,-87,-18,-87,'spruce_stairs[half=top,facing=north]',70)
    s.put(-20,71,-88,'dark_oak_slab')
    s.put(-20,71,-87,'oak_slab')
    s.flat(-18,-88,-18,-87,'dark_oak_log[axis=z]',71)
    s.put(-18,72,-86,'spruce_stairs[half=top,facing=north]')


def ruyi_short_walk(s):
    """样017-1-2中两库之间的游廊，南接两面檐廊，向北通东库后廊。"""
    # 约一小间宽。南口石阶与西库山面的分院墙错开，山墙不洞穿。
    s.flat(4,-100,7,-89,BRICK,69)
    s.flat(5,-99,6,-89,'spruce_planks',69)
    s.flat(3,-91,8,-91,'spruce_planks',69)
    for v in (-99,-89):
        s.flat(5,v,9,v,'spruce_planks',69)
        s.flat(5,v,8,v,'dark_oak_log[axis=x]',74)
    s.flat(5,-88,6,-88,'stone_brick_stairs[facing=north]',69)
    for u in (4,7):
        s.flat(u,-100,u,-88,'dark_oak_log[axis=z]',74)
        for v in (-100,-97,-93,-90,-88):
            s.put(u,70,v,STONE)
            s.f(u,71,v,u,73,v,'stripped_spruce_log')
        s.flat(u,-100,u,-88,SLATE,75)
    for v in (-100,-97,-93,-90,-88):
        s.flat(4,v,7,v,'spruce_log[axis=x]',74)
    # 由南墙小门抵廊阶。朝后院一面按图117、120的复线装槛，留空窗。
    # 南北跨步及三处廊接皆不立中柱，南段图上纵线按梁位处理。
    s.flat(-2,-77,15,-76,BRICK)
    s.flat(5,-87,6,-77,BRICK)
    s.flat(3,-77,5,-76,STONE)
    s.flat(7,-96,7,-94,WOOD,70)
    s.flat(4,-96,4,-94,WOOD,70)
    for z in (-96,-94):
        s.f(4,71,z,4,72,z,'dark_oak_fence')
    for u in (4,7):
        s.flat(u,-96,u,-94,'dark_oak_log[axis=z]',73)
        s.flat(u,-99,u,-89,SLAB,76)
    s.flat(4,-99,4,-98,STONE,69)
    s.flat(3,-99,3,-98,'stone_brick_stairs[facing=east]',69)
    s.flat(3,-99,3,-94,SLAB,74)
    for z in (-97,-93):
        s.put(3,73,z,'spruce_stairs[half=top,facing=east]')
    s.flat(5,-93,5,-88,'spruce_log[axis=z]',73)
    s.flat(6,-93,6,-88,'spruce_slab[type=top]',73)
    s.flat(5,-100,6,-88,'spruce_planks',75)
    s.flat(5,-100,6,-88,'polished_deepslate',76)
    for v in (-99,-89):
        s.flat(7,v,8,v,'dark_oak_log[axis=x]',73)
    s.flat(3,-91,5,-91,'dark_oak_log[axis=x]',74)
    s.flat(3,-91,5,-91,'spruce_log[axis=x]',73)
    s.flat(5,-89,7,-89,'spruce_log[axis=x]',73)
    s.flat(3,-91,4,-91,SLATE,75)
    s.flat(4,-87,7,-87,SLAB,74)
    s.flat(4,-88,7,-88,'spruce_log[axis=x]',73)
    # 样017-1-2游廊西缘有一处短矩形。按收口留出西库后廊口，折板做法推拟。
    s.flat(4,-92,4,-91,'dark_oak_log[axis=z]',73)
    s.f(4,70,-92,4,72,-92,'spruce_trapdoor[facing=south,open=true]')
    # 廊灯设在转折以北，东西山墙仍闭合。
    s.put(6,73,-97,'lantern[hanging=true]')
    # 保持图120北墙封闭。
    s.f(14,69,-101,20,70,-101,'cobblestone')
    s.f(14,71,-101,20,73,-101,PLASTER)


def ruyi_court(s):
    """图120两库与低廊。四十景第40景绢本见横檐间折回、浅木窗下砖槛，细部转译见说明。"""
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    pale='stripped_spruce_log'
    # 图117、120两道横线之间有方框。原画两段横檐以西坡窄顶相连，东侧留一线天光。
    # 南北两列均可走，西列在檐下，东侧的空隙不掘坑。局部瓦面向两边放坡。
    s.flat(4,-100,7,-88,SLATE,75)
    s.flat(4,-100,7,-88,'air',76)
    for v in (-99,-94,-92,-91,-90,-89):
        s.flat(4,v,7,v,SLAB,76)
    for v in (-98,-91):
        s.flat(4,v,7,v,SLATE,76)
        s.flat(4,v,7,v,'polished_deepslate_slab',77)
    s.flat(4,-96,5,-94,SLAB,76)
    s.flat(6,-96,6,-94,'air',75)
    s.flat(6,-96,6,-94,'air',76)
    s.flat(7,-96,7,-94,'polished_deepslate_slab',76)
    s.flat(6,-96,6,-94,'polished_andesite',69)
    s.flat(5,-96,5,-94,hz,74)
    s.flat(7,-96,7,-94,hz,74)
    for v in (-97,-93):
        s.flat(4,v,7,v,hx,74)
        for u,side in ((4,'west'),(7,'east')):
            s.put(u,73,v+(-1 if v==-97 else 1),'spruce_stairs[facing='+side+',half=top]')
    s.f(4,71,-95,4,72,-95,'brown_stained_glass_pane')
    # 向西看见后廊和院门。南端靠柱收板，勿在游廊中填墙挡道。
    for u,side in ((4,'east'),(7,'west')):
        s.put(u,73,-87,'dark_oak_stairs[half=top,facing=north]')
        if u==4:s.f(u,71,-89,u,72,-89,'spruce_trapdoor[facing='+side+',open=true]')
    s.flat(4,-88,7,-88,hx,74)
    s.flat(5,-88,6,-88,'spruce_slab[type=top]',73)
    s.flat(5,-87,6,-87,STONE)
    # 两库山面呈弧脊。两端山花高出半格，屋面中央不另砌高正脊。
    for l,a,b,r,x,z in [(-15,-10,-3,3,-6,-86),(8,13,20,25,17,-94)]:
        v=z+4
        s.flat(l+1,z,r-1,z,'air',80)
        for u in (l,r):
            for w in (z-2,z+2):s.put(u,79,w,'polished_deepslate')
            for w in (z-1,z+1):s.put(u,80,w,'polished_deepslate_slab')
            for w in (z-4,z+4):s.put(u,78,w,'polished_deepslate')
        # 绢本窗下数道灰线，上见横格、立棂。用一格砖槛、一格木棂和两格窗纸处理侧窗。
        for p,q in ((l+1,a-1),(b+1,r-1)):
            if x<0 and p==b+1:
                continue
            for u in range(p,q+1):
                s.put(u,70,v,BRICK)
                s.put(u,71,v,'spruce_fence')
                s.put(u,72,v,GLASS)
                s.put(u,73,v,'brown_stained_glass_pane')
            mid=(p+q)//2
            s.f(mid,71,v,mid,73,v,pale)
            s.flat(p,v,q,v,hx,74)
        for u in (l,a,b,r):
            s.put(u,70,v+2,'polished_diorite')
            s.f(u,71,v+2,u,72,v+2,pale)
            s.put(u,73,v+2,FRAME)
            s.put(u,73,v+1,'spruce_stairs[half=top,facing=south]')
            s.put(u,74,v+1,hz)
        for u,side in ((x-2,'east'),(x+2,'west')):
            s.f(u,70,v-1,u,71,v-1,WOOD)
            s.f(u,72,v-1,u,73,v-1,'brown_stained_glass_pane')
            s.f(u,70,v-2,u,72,v-2,'spruce_trapdoor[facing='+side+',open=true]')
            s.put(u,73,v-2,'spruce_stairs[facing=south,half=top]')
        s.flat(x-1,v,x+1,v,'smooth_stone',69)
        s.flat(x-1,v,x+1,v,'stripped_dark_oak_log[axis=x]',74)
        # 两坡内檩和柱头短撑，明间中部不悬灯。
        for u in (a,b):
            for j,side in ((z+2,'south'),(z-1,'north')):
                s.put(u,73,j,'dark_oak_stairs[half=top,facing='+side+']')
        for j in (z+3,z-3):
            s.flat(l+1,j,r-1,j,hx,75)
    # 旧图西屋东次间见落地扇，旧画匾上无可辨字。晚期取闭扇，另留原明间为库门。
    for u in (-2,2):
        s.f(u,70,-82,u,73,-82,pale)
    for u in (-1,0,1):
        s.put(u,70,-82,WOOD)
        s.put(u,71,-82,'stripped_spruce_log[axis=x]')
        s.put(u,72,-82,GLASS)
        s.put(u,73,-82,'brown_stained_glass_pane')
        s.put(u,69,-82,STONE)
    s.f(0,70,-82,0,73,-82,pale)
    # 扇后小柜让到东山，腾出扇内一列。中间和后架面前各保留两格横路。
    s.f(-1,70,-84,2,71,-83,'air')
    s.flat(2,-85,2,-83,WOOD,70)
    s.put(2,71,-85,'spruce_slab')
    s.put(2,71,-83,'dark_oak_slab')
    # 西附屋两格窗案分居。檐口齐西库，内墙止于分院门楼，合用一堵山面。
    for v in (-80,-91):
        for u in (-26,-21,-16):
            s.put(u,70,v,'polished_diorite')
            s.f(u,71,v,u,73,v,pale)
            s.put(u,74,v,hz)
    # 绢本西间立棂下有通长灰槛，东间被树干遮挡，入口取东间。沿用原分隔中口通西间。
    s.flat(-25,-82,-22,-82,BRICK,70)
    s.flat(-25,-82,-22,-82,'spruce_fence',71)
    s.flat(-25,-82,-22,-82,GLASS,72)
    s.flat(-25,-82,-22,-82,'brown_stained_glass_pane',73)
    s.f(-23,71,-82,-23,73,-82,pale)
    s.flat(-20,-82,-19,-82,'brown_stained_glass_pane',73)
    for u in (-21,-18):
        s.f(u,70,-81,u,72,-81,'spruce_trapdoor[facing=south,open=true]')
    for u in (-24,-20):
        s.flat(u,-89,u+1,-89,'brown_stained_glass_pane',73)
    s.flat(-17,-88,-17,-84,'spruce_planks',70)
    s.flat(-17,-88,-17,-86,'spruce_slab[type=top]',72)
    s.f(-17,71,-88,-17,72,-88,FRAME)
    s.f(-17,71,-86,-17,72,-86,FRAME)
    s.put(-17,71,-84,'dark_oak_slab')
    s.flat(-20,-86,-18,-86,hx,74)
    s.flat(-25,-86,-22,-86,hx,74)
    for u in (-25,-18):
        s.put(u,73,-86,'spruce_stairs[half=top,facing='+('west' if u==-25 else 'east')+']')


def ruyi_endwalls(s):
    """样017-1-2，东山直抵前后檐，西山只在相接的廊下留口。"""
    hx,hz=FRAME+'[axis=x]',FRAME+'[axis=z]'
    # 从墙脚上砌到檐下。绢本、水粉和刻本均见浅墙深脚，卷棚照旧。
    # 西库东山与低廊交叠一段，后口留一格。东库西山通低廊，前一后两格。
    for u,v,w in ((25,-100,-88),(8,-97,-90),(-15,-92,-80),(3,-90,-80),(-26,-91,-80)):
        s.flat(u,v,u,w,'polished_andesite',69)
        s.flat(u,v,u,w,BRICK,70)
        s.f(u,71,v,u,74,w,PLASTER)
        for j in (v,w):
            s.put(u,70,j,'polished_andesite')
            s.put(u,71,j,BRICK)
    # 西库、东库两道山尖的上段承瓦。山面抹灰连续至山尖，卷顶用原有瓦色。
    for u,z in ((-15,-86),(3,-86),(8,-94),(25,-94)):
        for j in range(-5,6):
            s.f(u,76,z+j,u,75+(7-abs(j))//2,z+j,PLASTER)
        s.flat(u,z-6,u,z+6,PLASTER,75)
    # 廊端柱与两山做齐，脚下显出台明。东西两库南面出檐下露椽头。
    for l,a,b,r,z in ((-15,-10,-3,3,-86),(8,13,20,25,-94)):
        s.flat(l,z+7,r,z+7,'smooth_stone',69)
        s.flat(l,z+6,r,z+6,hx,74)
        for u in range(l,r+1):
            if u in (l,r):
                s.put(u,74,z+6,'andesite')
                s.put(u,75,z+7,'polished_andesite_slab[type=top]')
            else:
                s.put(u,75,z+7,'spruce_slab[type=top]')
        for u in (a,b):
            s.put(u,73,z+7,'spruce_stairs[facing=north,half=top]')
            s.put(u,74,z+7,'dark_oak_stairs[facing=north,half=top]')
            s.put(u,75,z+7,'stripped_spruce_log[axis=z]')
        for u in (l,r):
            s.put(u,75,z+6,'andesite')
            s.put(u,75,z-6,'andesite')
    # 扁接头与门扇。正面木装修见绢本，改作库房后开合未载，双扇收在南口柱内。
    for u,facing in ((5,'east'),(6,'west')):
        s.f(u,70,-88,u,72,-88,'spruce_trapdoor[facing='+facing+',open=true]')
        s.put(u,73,-88,'stripped_spruce_log[axis=x]')
    for u,v,w in ((3,-92,-90),(8,-100,-97),(8,-90,-88)):
        s.flat(u,v,u,w,hz,74)
        for j in (v,w):
            s.put(u,70,j,'polished_andesite')
            s.f(u,71,j,u,73,j,FRAME)
        s.flat(u,v+1,u,w-1,'spruce_slab[type=top]',73)
    # 从后院侧面看，西附屋和西库后檐错落一格，分院墙转北，结束在同一条直线上。
    s.flat(-16,-90,-16,-82,BRICK,70)
    s.flat(-16,-90,-16,-82,hz,74)
    s.flat(-26,-80,-16,-80,hx,74)
    s.flat(-26,-79,-16,-79,'spruce_slab[type=top]',73)
    for u in (-26,-21,-16):
        s.put(u,73,-79,'spruce_stairs[half=top,facing=north]')
    # 绢本南檐台口一线浅石。高低区分本屋与附屋，地面留原阶路。
    s.flat(-26,-79,-16,-79,'smooth_stone',69)
    s.flat(-25,-80,-17,-80,'polished_andesite',69)


def ruyi_forecourt(s):
    """绢本东檐外见开花乔木、分散暗石。只借早图表现庭景，不复原画院陈设。"""
    # 树根让出明间中阶。照图上疏密前后错开，未定树种或原石数。
    for u,v in ((7,-85),(12,-85),(20,-84),(23,-85)):
        s.put(u,68,v,'coarse_dirt')
        if u!=20:s.put(u,69,v,'cobbled_deepslate_slab')
    for u,v in ((8,-85),(11,-85),(19,-84),(21,-84),(23,-84),(24,-85)):
        s.put(u,69,v,'andesite_slab' if u in (11,19,23) else 'stone_brick_slab')
    # 内侧枝头离前檐一步，不让叶片侵入行廊或压住屋檐。
    def limb(x,y,z,X,Y,Z):
        s.b.branch(s.x+x,y,s.z+z,s.x+X,Y,s.z+Z,'oak_wood')
    limb(20,69,-84,20,74,-84)
    limb(20,73,-84,22,76,-83)
    limb(20,73,-84,18,76,-83)
    limb(20,74,-84,19,79,-84)
    limb(19,76,-84,17,78,-85)
    limb(19,77,-84,21,79,-85)
    limb(22,75,-83,23,77,-84)
    limb(20,74,-84,20,77,-81)
    for a,b,c,r in ((17,78,-85,2),(18,76,-83,2),(19,79,-84,2),
                    (21,79,-85,2),(23,77,-84,2),(22,76,-83,2),(20,77,-81,2),
                    (22,78,-83,1),(19,78,-82,1),(17,77,-84,1)):
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                for k in (0,1):
                    if abs(i)+abs(j)+k>r or c+j<-86:continue
                    p=(s.x+a+i,b+k,s.z+c+j)
                    if p in s.b.blocks:continue
                    bloom=(3*i+2*j+a+k)%5 in (0,3)
                    s.put(a+i,b+k,c+j,('flowering_' if bloom else '')+'azalea_leaves[persistent=true]')


def ruyi(s):
    """如意馆旧址。道光二十六年图直注两座库房，各三间，东座靠北。"""
    s.flat(-25,-79,34,-75,'gravel')
    s.flat(-6,-83,-3,-73,STONE)
    s.wall(-27,-97,-27,-74)
    s.wall(-27,-98,-16,-98)
    s.wall(-16,-98,-16,-101)
    s.wall(-16,-101,39,-101)
    ruyi_store(s,-6,-86,False)
    ruyi_store(s,17,-94,True)
    ruyi_west(s)
    ruyi_short_walk(s)

    # 样017-1-14南面两道门略错，样017-1-2西侧墙有两处短横记。
    # 刻本图画墙内平口，不起门楼。板扇推作开启贴住门框，额下三格。
    def divider(u,a,c,n):
        s.f(u,69,a,u,70,c,'cobblestone')
        s.f(u,71,a,u,73,c,PLASTER)
        s.flat(u,a,u,min(-75,c),SLATE,74)
        s.flat(u-1,n,u+1,n+1,STONE)
        for d,j,f in ((-1,0,'south'),(2,1,'north')):
            v=n+d
            s.put(u,69,v,STONE)
            s.f(u,70,v,u,71,v,'stripped_spruce_log')
            s.f(u,69,n+j,u,71,n+j,'spruce_trapdoor[facing='+f+',open=true]')
        s.flat(u,n-1,u,n+2,'dark_oak_log[axis=z]',72)
        s.flat(u,n-1,u,n+2,BRICK,73)
    divider(-16,-98,-91,-96)
    s.f(-16,70,-90,-16,73,-82,PLASTER)
    divider(-16,-81,-74,-78)
    divider(4,-88,-74,-77)
    # 南端仍接原北夹道转角立木，不越过墙心。
    s.f(4,70,-74,4,72,-74,FRAME)
    s.put(4,73,-74,'dark_oak_log[axis=z]')
    s.flat(16,-88,18,-77,STONE)
    ruyi_court(s)
    ruyi_endwalls(s)
    ruyi_forecourt(s)
    s.mark('如意馆',17,-92,70)


def ruyi_return_posts(s):
    """图117、120两库间北框与南段。露柱、低檐和浅色台口参绢本，收边做法推拟。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v)
    # 西附屋前檐的西尽端与廊口西角。保留合墙的山面，只显出檐下柱身。
    if (at(-26,71,-80)==BRICK and at(-26,73,-80)==PLASTER and
            at(-21,71,-80)=='stripped_spruce_log'):
        s.put(-26,70,-80,'polished_diorite')
        s.f(-26,71,-80,-26,73,-80,'stripped_spruce_log')
    if at(4,71,-88)==PLASTER and at(7,71,-88)=='stripped_spruce_log':
        s.put(4,70,-88,STONE)
        s.f(4,71,-88,4,72,-88,'stripped_spruce_log')
        s.put(4,73,-88,'spruce_log[axis=x]')
    if at(5,74,-88)!=FRAME+'[axis=x]' or at(6,70,-88)!='spruce_trapdoor[facing=west,open=true]':
        return
    # 绢本两道低檐。南檐瓦下补檐板，浅色石口仍按原阶形，不加级、不截断分院墙。
    for u in (5,6):
        if at(u,74,-87)==SLAB and not at(u,73,-87):
            s.put(u,73,-87,'spruce_slab[type=top]')
        if at(u,69,-88)=='stone_brick_stairs[facing=north]':
            s.put(u,69,-88,'polished_andesite_stairs[facing=north]')
    # 方框四边的线在改前和改样均有。投到同一标高的铺地，东西并行，北转东库后檐。
    # 不按地炕、天井或水池解释。原天光槽、灯和两库封山原位保留。
    if all(at(6,69,v)=='polished_andesite' and at(5,69,v)=='spruce_planks'
           for v in range(-96,-93)):
        for v in (-97,-93):
            if all(at(u,69,v)=='spruce_planks' for u in (5,6)):
                s.flat(5,v,6,v,'stripped_dark_oak_log[axis=x]',69)
        s.flat(5,-96,5,-94,'stripped_dark_oak_log[axis=z]',69)
        # 两侧明枋随横线交接，收住北段透格，避开原有廊灯与槽口。
        for u in (4,7):
            for v,face in ((-96,'north'),(-94,'south')):
                if at(u,73,v) in (FRAME+'[axis=z]','stripped_spruce_log[axis=z]'):
                    s.put(u,73,v,'spruce_stairs[half=top,facing='+face+']')


def ruyi_openings(s):
    """如意馆旧址。样017-1-2对明间中线，檐内槛窗与游廊只借绢本的高低和横竖分格。"""
    beam=FRAME+'[axis=x]'
    pale='stripped_spruce_log'
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v)

    # 绢本的灰槛接近整樘下四成。石槛上沿退半格，棂木收在上段，两边等分。
    def window(a,z,n=4):
        s.flat(a,z,a+n-1,z,BRICK,70)
        s.flat(a,z,a+n-1,z,'stone_brick_stairs[facing=north]',71)
        s.flat(a,z,a+n-1,z,GLASS,72)
        s.flat(a,z,a+n-1,z,'spruce_fence',73)
        s.flat(a,z,a+n-1,z,beam,74)
        for u,side in ((a,'east'),(a+n-1,'west')):
            s.put(u,73,z+1,'spruce_stairs[half=top,facing='+side+']')
    # 附屋西间为槛窗。东间西半开门，东半示合扇，收口不占檐廊。
    if at(-23,70,-82)==BRICK:
        window(-25,-82)
        for u,side in ((-20,'east'),(-19,'west')):
            s.f(u,70,-82,u,72,-82,'spruce_trapdoor[facing='+side+',open=true]')
        s.flat(-20,-82,-19,-82,pale+'[axis=x]',69)
        s.flat(-20,-82,-19,-82,'spruce_fence',73)
        s.flat(-20,-81,-19,-81,beam,74)
        s.flat(-18,-82,-17,-82,WOOD,70)
        s.flat(-18,-82,-17,-82,pale+'[axis=x]',71)
        s.flat(-18,-82,-17,-82,GLASS,72)
        s.flat(-18,-82,-17,-82,'spruce_fence',73)

    # 晚图中库门的开扇数未记。只在两库已经按不等间广落柱后，取六格净跨，
    # 左右各一格抱框，中间四格敞通。后高窗与阶口依明间复中，灯不加数。
    for a,b,z,rear in ((-10,-3,-86,-90),(13,20,-94,-97)):
        v=z+4
        if at(a,71,v)!=FRAME or at(b,71,v)!=FRAME:
            # 等宽三间底稿。明间原已居中，仅收次间灰槛，撤去暂拟的画案与纸卷。
            if at(a+1,71,v)==FRAME and at(b,71,v)==FRAME:
                window(a-4,v,5)
                if z==-94:
                    window(b+1,v,5)
                    for u in (11,23):
                        s.flat(u-1,z-2,u+1,z-2,'air',71)
                        s.flat(u-1,z-2,u+1,z-2,'air',73)
                        s.f(u-1,70,z+1,u+1,71,z+2,'air')
            continue
        s.f(a+2,70,v-2,b-2,73,v,'air')
        s.flat(a+2,v,b-2,v,STONE,69)
        s.flat(a+2,v,b-2,v,pale+'[axis=x]',74)
        s.flat(a+2,rear,b-2,rear,GLASS,73)
        s.flat(a+2,rear,b-2,rear,beam,72)
        s.flat(a+2,v+1,b-2,v+1,'spruce_log[axis=x]',74)
        s.flat(a+2,v-2,b-2,v-2,beam,74)
        for u,side in ((a+1,'east'),(b-1,'west')):
            s.f(u,70,v,u,73,v,pale)
            s.f(u,70,v-1,u,71,v-1,WOOD)
            s.f(u,72,v-1,u,73,v-1,'brown_stained_glass_pane')
            s.f(u,70,v-2,u,72,v-2,'spruce_trapdoor[facing='+side+',open=true]')
            s.put(u,73,v-2,'spruce_stairs[facing=south,half=top]')
            s.flat(u,v-2,u,v,FRAME+'[axis=z]',74)
        # 库内两缝上方随原柱线接过梁。分间线下不加柜、案和隔墙。
        for u in (a,b):
            s.flat(u,rear,u,v,FRAME+'[axis=z]',74)
            s.put(u,73,rear+2,'spruce_stairs[half=top,facing=north]')
        s.flat(a+1,z+8,b-1,z+8,'stone_brick_stairs[facing=north]',69)
        if z==-86:
            s.flat(a+1,z-8,b-1,z-8,'stone_brick_stairs[facing=south]',69)
            window(-14,v)
        else:
            window(9,v)
            window(21,v)
            # 东山墙外深脚与窄台沿。保持山面封闭，不因晚期总图多出细线而穿门。
            s.flat(25,-100,25,-88,'polished_deepslate',70)
            s.flat(26,-100,26,-88,BRICK,69)
            for k in (-100,-88):
                s.put(25,70,k,'polished_andesite')
            for k in (-99,-89):
                s.put(25,71,k,BRICK)
    # 游廊短框南段的纵缝只落在檐内和铺地。东面沿原山墙收合，西口仍通后檐。
    if at(4,70,-92)=='spruce_trapdoor[facing=south,open=true]':
        s.flat(5,-92,5,-89,'stripped_spruce_log[axis=z]',69)
        s.flat(6,-92,6,-89,'spruce_planks',69)
        s.flat(5,-92,5,-89,FRAME+'[axis=z]',74)
        s.flat(6,-92,6,-89,'spruce_log[axis=z]',74)
        for k in (-92,-90):
            s.flat(5,k,6,k,beam,73)
        # 北段方格东西各有双线。沿三格旧天光槽加一层木槛与横枋，不封槽。
        for k in (-96,-94):
            s.f(7,71,k,7,72,k,pale)
        s.f(7,71,-95,7,72,-95,'spruce_fence')
        s.flat(7,-96,7,-94,pale+'[axis=z]',73)
        for k in (-99,-98,-89):
            s.put(8,73,k,pale+'[axis=z]')
        s.put(3,73,-91,pale+'[axis=z]')


def creek(s):
    """勤政东溪与前垂天贶。溪床由总装 hydro 生成，留三处桥孔。"""
    for x,z in [(-65,-69),(-56,-53),(-39,13),(-50,33),
                (-36,43),(-30,59),(37,62),(40,-7),(37,-65)]:
        # 西岸树石让开西值房九间的后墙和室内地面。
        if (x,z) in ((-39,13),(-36,43)):
            s.tree(-43,z,x+z,z%3==0,9)
            s.rock(-43,z-4,3,x-z)
            continue
        s.tree(x,z,x+z,z%3==0,9)
        # 读书舍西顺山房正中有门，原置石压在门阶上。移至阶西侧树旁。
        if (x,z)==(-30,59):
            s.rock(-32,55,4,x-z)
        else:
            s.rock(x+(-6 if x==-56 else 3),z-4,3+z%4,x-z)
    # 以南侧车道接回三列院落；西岸一座平桥接向吉祥所。
    s.flat(-3,57,3,60,BRICK)
    s.flat(-63,56,2,60,'gravel')
    s.flat(-103,56,-84,60,'gravel')
    s.flat(-86,54,-39,62,'spruce_planks',69)
    # 吉祥所往西顺山房的既有平桥。桥板比砾路高一格，仅在干岸五格路幅补齐半级。
    for u in (-87,-38):
        s.flat(u,56,u,60,'spruce_slab',69)
    s.b.water(s.x-76,s.z+53,s.x-57,s.z+63)
    for z in (54,62):
        s.flat(-86,z,-39,z,RAIL,70)
        for x in range(-86,-38,8):
            s.f(x,61,z,x,71,z,FRAME)
    s.flat(-113,56,-100,60,BRICK)
    s.flat(-112,32,-108,60,BRICK)
    s.flat(-113,28,-108,35,BRICK)
    for x,z in [(-103,-72),(-99,-15),(-92,26),(-97,74)]:
        s.tree(x,z,x+z,False,10)
    for x in range(-88,244,17):
        if abs(x-116)<8 or abs(x-204)<8: continue
        s.tree(x,114,x,True,7)
    s.flat(-112,105,266,109,BRICK)
    s.flat(-112,59,-108,108,BRICK)
    s.flat(114,100,118,107,BRICK)
    s.flat(202,100,206,107,BRICK)


def feiyun_late_joinery(s):
    """样002-2 西山两方窗、飞云轩前后扇门与横披。仅收本区既有构件。"""
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v)

    # 套殿里间。后部西山两方窗的内缘各约二格，床面及中梃不移。
    for v,old in ((-74,-73),(-70,-71)):
        if at(156,72,old)=='light_gray_stained_glass' and at(156,72,v)==WOOD:
            for h in (71,74):
                s.put(156,h,v,'stripped_spruce_log[axis=z]')
                s.put(156,h,old,'stripped_spruce_log[axis=z]')
            s.f(156,72,v,156,73,v,'light_gray_stained_glass')

    # 后抱厦明间。图上前后均分四段，北门原只留两侧框，头顶有一条无字色块。
    # 固定两侧，内扇在柱内直折。门高随前门至横披下，内外横向通路均留原位。
    if at(185,74,-87)=='brown_stained_glass_pane' and at(182,70,-87)==WOOD:
        for q,face in ((-1,'east'),(1,'west')):
            for i,facing in ((3,'north'),(2,face)):
                for h,m in enumerate(('dark_oak','spruce','oak','dark_oak'),70):
                    s.put(185+q*i,h,-87,m+'_trapdoor[open=true,facing='+facing+']')
        s.flat(184,-87,186,-87,'air',73)
        s.flat(182,-87,188,-87,'brown_stained_glass_pane',74)

    # 前进四窗、北抱厦两次间。支摘窗上有横披。每半窗原只在外角有一片挑板。
    # 将支起的上格接到窗框，底下留横长采光口。收放状态推拟。
    for v,dv,ms,f in ((-66,1,(172,178,192,198),'north'),(-87,-1,(178,192),'south')):
        for m in ms:
            for q in (-1,1):
                if (at(m+q,73,v)=='spruce_fence' and at(m+q,74,v)=='brown_stained_glass_pane'
                        and at(m+q*2,73,v+dv)=='spruce_trapdoor[half=top,facing='+f+']'):
                    for u in (m+q,m+2*q):
                        s.flat(u,v,u,v+dv,'spruce_trapdoor[half=top,facing='+f+']',73)

    # 四得堂东次间，圆光窗里高低床。高段原上半板下空，后沿落木脚，前沿出挑。
    if at(193,71,-123)=='spruce_slab[type=top]' and at(193,70,-123)==WOOD:
        s.flat(193,-123,194,-123,'spruce_stairs[half=top,facing=north]',71)


def west_court_stones(s):
    """样002-12西路。南山承蹬道，架西几小组峰石以西接架分南北。"""
    def at(u,h,v):
        return s.b.get(s.x+u,h,s.z+v)
    # 循三宽顶步找南山墙，随阁基线。填石止于墙外一格，墙身、檐枋从两边续入。
    stair='andesite_stairs[facing=north]'
    x,v=next((u,j) for j in range(-50,-62,-1) for u in (206,205)
             if all(at(w,76,j)==stair for w in (u-1,u,u+1)))
    for h in range(69,76):
        s.flat(x-2,v,x+2,v,at(x-3,h,v),h)
    # 乾隆五十六年修缮记载青砂石押面。沿石台栏下以灰石边示意，原蹬道上口不变。
    for sign in (-1,1):
        for j in range(v,v-5,-1):
            if at(x+4*sign,76,j)=='polished_andesite':
                s.put(x+4*sign,76,j,STONE)
        for i in (2,3):
            s.put(x+sign*i,76,v,STONE)
    def ledge(u,j,h,*layers):
        for y,mat in enumerate(layers,h):
            if at(u,y,j) not in (None,'air'):break
            s.put(u,y,j,mat)
    # 南山外肩贴蹬道收尖，在山脚东侧错出一脉。峰石细部拟造，保留三格原路。
    a,t,m='andesite','tuff','mossy_cobblestone'
    cap,lip='andesite_slab','mossy_cobblestone_slab'
    for i,j,h,mat in ((2,1,76,cap),(-2,2,74,t),(-2,3,74,lip),(2,4,72,cap),
                      (-2,5,72,cap),(-2,6,70,m),(2,7,70,lip)):
        ledge(x+i,v+j,h,mat)
    for i,j,stack in ((3,4,(a,t,m,cap)),(3,5,(t,a,cap)),(4,5,(m,t)),
                      (3,6,(a,lip)),(4,6,(cap,)),(3,7,(cap,))):
        ledge(x+i,v+j,69,*stack)
    # 西接架柱心在166、170。以柱距配准，西廊与花架间留空隙，不做连续矮墙。
    for u,j,stack in (
        (167,-163,(lip,)),(168,-163,(a,cap)),(169,-163,(t,)),
        (165,-158,(cap,)),(166,-159,(t,cap)),(167,-159,(a,)),
        (166,-158,(m,a,lip)),(167,-158,(t,t)),(168,-158,(cap,)),
        (167,-157,(a,lip)),(168,-157,(t,)),(168,-156,(a,t,cap)),
        (164,-142,(cap,)),(165,-142,(a,t)),(166,-142,(m,a,cap)),
        (166,-141,(t,lip)),(169,-143,(t,a)),(168,-143,(a,t,lip)),
        (168,-142,(m,cap)),(169,-142,(t,)),(170,-142,(cap,)),
        (165,-137,(lip,)),(166,-137,(a,cap)),(167,-138,(t,))):
        ledge(u,j,69,*stack)
    ledge(167,-142,70,'andesite_slab[type=top]',cap)


def shengqiu_openings(s):
    """样002-12北端。正房前后出廊，西厢明间通西廊。四格门记用两侧各一留一收表示。"""
    hx='dark_oak_log[axis=x]'
    hz='dark_oak_log[axis=z]'
    def leaf(x,z,face,h):
        # 扇心与裙板分开，内两扇向室内收。开度、材色均为推拟。
        for y in range(70,h):
            mat='oak' if 71<=y<h-1 else 'dark_oak'
            s.put(x,y,z,mat+'_trapdoor[open=true,facing='+face+']')

    # 旧南北装修线相距十一格，北侧直接封在檐柱上。两侧各回两格，外檐柱和额枋留原。
    # 西侧旧榻西沿占入山墙，半板上半露空。复原墙脚，旧榻整件东收一格。
    s.flat(174,-228,174,-226,BRICK,70)
    s.flat(174,-228,174,-226,PLASTER,71)
    couch(s,177,-227)
    for u in (174,196):
        s.put(u,70,-220,BRICK)
        s.f(u,71,-220,u,74,-220,PLASTER)
    for u in range(175,196):
        if u not in (181,189):
            s.f(u,70,-231,u,73,-231,'air')
    s.f(175,70,-220,195,74,-220,'air')
    for v,dv in ((-229,1),(-219,-1)):
        s.flat(174,v,196,v,hx,74)
        for u in (174,181,189,196):
            s.put(u,70,v,PALE)
            s.f(u,71,v,u,73,v,RED)
        for c in (177,193):
            # 次间短记从槛窗。东、西两边只用中梃和上下枋，不指定窗棂纹样。
            l,r=(175,180) if c==177 else (190,195)
            s.flat(l,v,r,v,BRICK,70)
            s.f(l,71,v,r,72,v,GLASS)
            s.f(c,71,v,c,72,v,'spruce_planks')
            s.flat(l,v,r,v,'stripped_mangrove_log[axis=x]',73)
        for q,face in ((-1,'east'),(1,'west')):
            u=185+3*q
            s.put(u,70,v,WOOD)
            s.f(u,71,v,u,72,v,'brown_stained_glass_pane')
            s.put(u,73,v,WOOD)
            for k in (0,1):
                leaf(u-q,v+dv*k,face,74)
    # 西厢两边各三间，门轴都在横路中线上。背门接平廊，门外不叠作五格踏跺。
    s.flat(162,-201,162,-197,BRICK,69)
    for u,du in ((164,1),(172,-1)):
        s.flat(u,-207,u,-191,hz,73)
        for q,face in ((-1,'south'),(1,'north')):
            v=-199+2*q
            s.put(u,70,v,WOOD)
            s.f(u,71,v,u,72,v,'brown_stained_glass_pane')
            leaf(u+du,v,face,73)
            c=-199+6*q
            for z in range(c-1,c+2):
                s.f(u,71,z,u,72,z,'spruce_planks' if z==c else GLASS)
            s.f(u,71,-199+4*q,u,72,-199+4*q,GLASS)
        for v in (-207,-202,-196,-191):
            s.put(u,73,v,RED)


def west_court_details(s):
    """勤政亲贤西路。只在相应门墙、柱列已经成形处收口。"""
    def at(u,y,v):
        return s.b.get(s.x+u,y,s.z+v)

    # 样002-2四得堂前金柱缝明间四段，两端贴柱，内两扇转向室内。
    # 原横廊、座前罩、步道和匾面均不移。收向、木色及扇心分段推拟。
    for q,face in ((-1,'east'),(1,'west')):
        for u,v,f in ((185+3*q,-115,'north'),(185+2*q,-115,face),(185+2*q,-116,face)):
            for h in (70,71,72,73):
                wood='dark_oak' if h<72 else 'oak'
                s.put(u,h,v,wood+'_trapdoor[open=true,facing='+f+']')

    # 图18横绘瓶式门，按内缘作窄颈、鼓腹和撇口。保持原洞心及瓦帽。
    if at(165,76,-54)==STONE:
        for q,face in ((-1,'north'),(1,'south')):
            def edge(h,r,half):
                s.put(165,h,-54+q*r,'polished_andesite_stairs[facing='+face+',half='+half+']')
            edge(69,1,'bottom')
            s.put(165,70,-54+q*2,'polished_andesite')
            s.put(165,70,-54+q*3,BRICK)
            edge(71,2,'bottom')
            edge(72,2,'top')
            edge(74,1,'top')
            s.put(165,75,-54+q,'polished_andesite_slab')

    # 图12花架。保留三间主架、南抱厦与西接廊柱。仅承藤的木条上移半格，
    # 交于纵枋处落实木，消掉叶片下的悬隙。藤位与条高为比例处理。
    if at(175,75,-160)=='stripped_spruce_log[axis=z]':
        for v,left,right in ((-160,175,181),(-158,175,181),(-156,175,189),
                             (-152,181,195),(-150,189,195),(-144,181,189)):
            y=75 if v==-144 else 76
            for u in range(left,right+1):
                tie=u in (175,181,189,195)
                s.put(u,y,v,'stripped_spruce_log[axis=x]' if tie else 'spruce_slab[type=top]')
        for u in (164,166):
            s.put(u,75,-151,'stripped_spruce_log[axis=z]')
        # 总图花架西端两枋落在西廊东沿。只在西接架确实存在时接柱，不动中步。
        for v in (-151,-149):
            if at(163,74,v)=='stripped_spruce_log[axis=x]' and at(166,70,v)=='stripped_spruce_log':
                s.put(163,70,v,PALE)
                s.f(163,71,v,163,73,v,'stripped_spruce_log')
                s.put(164,73,v,'spruce_stairs[half=top,facing=west]')
    shengqiu_openings(s)


def build(b):
    s=Site(b,388,914)
    outer(s)
    zhengda(s)
    qinzheng(s)
    west_route(s)
    west_court_details(s)
    feiyun_late_joinery(s)
    west_court_stones(s)
    baohe(s)
    jixiang(s)
    jixiang_thresholds(s)
    east_ear_returns(s)
    fuchun_eave_details(s)
    s.flat(110,6,396,10,BRICK)
    s.flat(392,-88,396,10,BRICK)
    s.flat(390,-87,396,-82,BRICK)
    changchun(Site(b,309,876))
    west_suite_screens(Site(b,309,876))
    xianguan_gate_returns(Site(b,309,876))
    xianguan_east_annex(Site(b,309,876))
    island_service(Site(b,266.25,884))
    service_wall_returns(Site(b,266.25,884))
    service_upper_bend(Site(b,266.25,884))
    linxu_bend164(b)
    qianchui(Site(b,514,890.5))
    creek(Site(b,514,885))
    study_lane(Site(b,543,883))
    study_lane(Site(b,565,883),True)
    tea_service_route(s)


def linxu_bend164(b):
    """长春仙馆西路。样016-3后殿山端、厢房短分，样016-1西岸北折二间的窄边。"""
    # 后殿的两处梢间隔口比明间侧口少一层横枋。四道木槛与旧砖地齐平。
    for x in (942,948,956,962):
        b.set(x,69,2300,'stripped_spruce_log[axis=z]')
    for x in (942,962):
        b.set(x,73,2300,'stripped_spruce_log[axis=z]')

    # 现有两厢北山与后殿前廊角柱中间空了两格。沿两山收边，
    # 廊端柱间仍照原模型通行，东面保留通竹池的折步。西台边只添半级。
    for x in (936,968):
        b.set(x,73,2305,FRAME+'[axis=z]')
        b.set(x,74,2305,'spruce_log[axis=z]')
        for z in (2307,2308):
            b.set(x,70,z,BRICK)
            b.set(x,71,z,PLASTER)
            b.set(x,72,z,PLASTER)
            b.set(x,73,z,FRAME+'[axis=z]')
            if z==2308:
                b.set(x,74,z,SLATE)  # 2307 上方为原额枋托头
    for z in (2305,2306):
        b.set(934,69,z,'andesite_slab')

    # 两厢各三间。柱缝的横分只取齐地木条与两端短挂，不臆分通高小屋。
    # 西厢中开背口，东厢背墙仍实。保留梁下原灯及门前石踏。
    for u in (935,969):
        for z in (2315,2321):
            for x in (u-1,u,u+1):
                b.set(x,69,z,FRAME+'[axis=x]')
            for x in (u-1,u+1):
                b.set(x,73,z,FRAME+'[axis=x]')
                b.set(x,72,z,'spruce_slab[type=top]')

    # 短二间南间，西边纵分只有一段矮台。北贴原立梃，南补短立边，
    # 中间只加上枋。不另定用途。东侧窄带已让给桥西三格巷，不再出檐。
    for y in (70,71,72):
        b.set(830,y,2329,'stripped_spruce_log')
    b.set(830,72,2328,FRAME+'[axis=z]')
    # 折东三间东侧窄带在两内轴对缝。沿原挑头续前檐板，保留贴水低槛和窄廊。
    for z in (2334,2338):
        b.set(842,68,z,STONE)
        b.set(842,73,z,'spruce_log[axis=x]')
    for z in (2335,2336,2337):
        b.set(842,72,z,'spruce_slab[type=top]')
    # 旧二间隔口及三间明间两侧墨、朱短框。仅随既有通口平铺，不移隔断。
    b.set(831,68,2327,'spruce_log[axis=x]')
    for z in (2334,2338):
        for x in (839,840):
            b.set(x,68,z,'spruce_log[axis=x]')


def plaque_labels():
    """供单独总装步骤调用，返回 anvil.entity 所需的 {(x,y,z): 四行文字}。"""
    class Lettering:
        def __init__(self):
            self.labels={}

        def plaque(self,x,y,z,label,facing='south'):
            self.labels[x,y,z]=('',label,'','')

        def set(self,*args):
            pass

        fill=line=branch=get=mark=land=water=set
    b=Lettering()
    build(b)
    return b.labels
