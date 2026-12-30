"""长春园中式部分。底图位置以扫描像素记，所有构件的尺寸为格。见 notes/changchun.md。"""
from math import atan2, ceil, cos, hypot, pi, sin, sqrt
from random import Random

from voxel import B, P
from timber import hall, gate, gallery, wall, pavilion

STONE = 'stone_bricks'
PAVING = 'polished_andesite'
WHITE = 'smooth_quartz'
SLAB = 'smooth_stone_slab'
WOOD = 'stripped_mangrove_log'
DARK = 'dark_oak_planks'
PAIR = (-1, 1)


def _trace(x, z, X, Z):
    n = max(1, abs(X-x), abs(Z-z))
    for i in range(n+1):
        yield round(x+(X-x)*i/n), round(z+(Z-z)*i/n)


class _Garden:
    def __init__(self, b):
        self.b = b
        self.rng = Random(1858)
        self.marks = []

    def ground(self, u, v, U, V):
        self.b.land(*P(u, v), *P(U, V))

    def paving(self, *points, r=2, mat=PAVING, y=68):
        b = self.b
        for p, q in zip(points, points[1:]):
            x,z = P(*p)
            X,Z = P(*q)
            if x == X or z == Z:
                b.fill(min(x,X)-r,y,min(z,Z)-r,max(x,X)+r,y,max(z,Z)+r,mat)
            else:
                for a,c in _trace(x,z,X,Z):
                    b.fill(a-r,y,c-r,a+r,y,c+r,mat)

    def court(self, u, v, U, V, mat='stone'):
        x,z = P(u,v)
        X,Z = P(U,V)
        self.b.land(x,z,X,Z)
        self.b.fill(x,68,z,X,68,Z,mat)
        for a,c in ((x,z),(X,Z)):
            self.b.fill(x,68,c,X,68,c,STONE)
            self.b.fill(a,68,z,a,68,Z,STONE)

    def visit(self, name, u, v, floor=68):
        x,z = P(u,v)
        self.marks.append((name,x,floor,z))

    def finish(self):
        # Late overlays can add a sill or a step. Never put a mark inside one.
        b = self.b
        for name,x,y,z in self.marks:
            support = b.get(x,y,z)
            if not support or support == 'air' or any(b.get(x,t,z) not in (None,'air') for t in (y+1,y+2)):
                raise ValueError((name,x,y,z,support,b.get(x,y+1,z),b.get(x,y+2,z)))
            b.fill(x,y+1,z,x,y+2,z,'air')
            b.mark(name,x,y+1,z)

    def house(self, u,v,w,d, bays=3, level=1, tile='gray', style='garden',
              roof='xie', face='s', base=1, h=None, y=69, eaves=2, inside=True):
        x,z = P(u,v)
        hall(self.b,x,y,z,w,d,bays=bays,levels=level,tile=tile,style=style,
             roof=roof,facing=face,base=base,h=h,overhang=eaves,interior=inside)

    def kiosk(self, u,v, w=13, n=4, tile='gray', y=69, h=7, level=1):
        x,z = P(u,v)
        pavilion(self.b,x,y,z,w,sides=n,tile=tile,h=h,levels=level)

    def entry(self,u,v,w=13,face='s',tile='gray',d=7):
        x,z = P(u,v)
        gate(self.b,x,69,z,w=w,d=d,tile=tile,facing=face)

    def fence(self, *points, color='white', tile='gray', h=5):
        for p,q in zip(points,points[1:]):
            x,z = P(*p)
            wall(self.b,x,69,z,*P(*q),height=h,color=color,tile=tile)

    def walk(self, *points, w=5, tile='gray', y=69):
        for p,q in zip(points,points[1:]):
            x,z = P(*p)
            gallery(self.b,x,y,z,*P(*q),width=w,tile=tile)

    def moon(self, u,v, face='s'):
        # 圆洞门在粉墙完成后开凿，框边青砖。
        x,z = P(u,v)
        for k,r in enumerate((2,3,3,3,2,1,0)):
            for a in range(-r-2,r+3):
                X,Z = (x+a,z) if face=='s' else (x,z+a)
                self.b.set(X,69+k,Z,'polished_deepslate' if abs(a)>r or k==6 else 'air')
        for a in (-5,5):
            X,Z = (x+a,z) if face=='s' else (x,z+a)
            self.b.fill(X,70,Z,X,72,Z,'dark_oak_fence')

    def pool(self, u,v, rx,rz, seed=1):
        """分条落水域，留不规则石岸，水体由总装填入。半径单位为格。"""
        b = self.b
        x,z = P(u,v)
        prev = 0
        for j in range(-rz,rz+1):
            r = round(rx*sqrt(1-(j/rz)**2)*(1+.08*sin(j*.46+seed)))
            d = round(.09*rx*sin(j*.28+seed))
            b.water(x+d-r,z+j,x+d+r,z+j)
            for i in PAIR:
                w = 1+max(0,prev-r)
                a = x+d+i*(r+1)
                b.fill(a,65,z+j,a+i*w,67,z+j,self.rng.choice(('andesite','stone','tuff')))
                if (j+i*seed)%5==0:
                    b.set(a,68,z+j,'andesite_slab')
            prev = r

    def rock(self, u,v, radius, height, grotto=False):
        """多主峰、偏心积叠的湖石。下部按需开穿山洞。"""
        b = self.b
        x,z = P(u,v)
        rng = self.rng
        stones = ('tuff','andesite','stone','cobblestone','mossy_cobblestone','stone')
        for i in range(8):
            phi = i*2*pi/7
            a = 0 if not i else round(radius*.6*cos(phi))
            c = 0 if not i else round(radius*.58*sin(phi))
            h = height if not i else round(height*rng.uniform(.38,.88))
            r = max(1.7,radius*(.69 if not i else rng.uniform(.32,.53)))
            for k in range(h):
                rr = max(1,r*(1-.58*(k/h)**1.6)+.55*sin(k*1.43))
                dx = round(sin(k*.45+i)*min(r*.45,2))
                dz = round(cos(k*.51+i)*min(r*.48,2))
                for s in range(-int(rr),int(rr)+1):
                    t = round(sqrt(rr**2-s*s)*rng.uniform(.7,1.05))
                    b.fill(x+a+dx+s,69+k,z+c+dz-t,x+a+dx+s,69+k,z+c+dz+t,rng.choice(stones))
        if grotto:
            for s in range(-2,3):
                b.fill(x+s,69,z-radius-3,x+s,74,z+radius+3,'air')
                b.fill(x+s,68,z-radius-3,x+s,68,z+radius+3,'andesite')
                b.fill(x-radius-3,69,z+s,x+radius+3,74,z+s,'air')
                b.fill(x-radius-3,68,z+s,x+radius+3,68,z+s,'andesite')

    def tree(self,u,v,h=9,bloom=False):
        b = self.b
        x,z = P(u,v)
        leaf = ('cherry' if bloom else 'spruce')+'_leaves[persistent=true]'
        trunk = 'cherry_log' if bloom else 'spruce_log'
        b.set(x,68,z,'grass_block')
        b.fill(x,69,z,x,68+h,z,trunk)
        for j in range(5):
            t = 68+h-j
            a,c = x+round(j*cos(2.4*j)),z+round(j*sin(2.4*j))
            b.branch(x,t,z,a,t,c,trunk)
            for i in range(-3,4):
                for k in range(-3,4):
                    m = i*i+k*k
                    if m<=9:
                        for y in range(t+1,t+2+(m<=4)):
                            if b.get(a+i,y,c+k) is None:
                                b.set(a+i,y,c+k,leaf)

    def dock(self,u,v, w=13,d=9):
        x,z = P(u,v)
        for i in PAIR:
            for j in PAIR:
                a,c = x+i*(w//2-1),z+j*(d//2-1)
                self.b.fill(a,61,c,a,68,c,'stripped_dark_oak_log')
                self.b.set(a,69,c,'dark_oak_fence')
        self.b.fill(x-w//2,68,z-d//2,x+w//2,68,z+d//2,'spruce_planks')

    def piles(self,u,v,w,d):
        """临水的楼亭用纵横枋支在木桩上；水沿柱脚通过。"""
        x,z = P(u,v)
        r,t = w//2,d//2
        for i in PAIR:
            self.b.fill(x-r,68,z+i*t,x+r,68,z+i*t,'dark_oak_log[axis=x]')
            self.b.fill(x+i*r,68,z-t,x+i*r,68,z+t,'dark_oak_log[axis=z]')
            for j in (-1,0,1):
                self.b.fill(x+i*r,61,z+j*t,x+i*r,67,z+j*t,'spruce_log')
                self.b.fill(x+j*r,61,z+i*t,x+j*r,67,z+i*t,'spruce_log')

    def bridge(self,p,q,r=4,rise=4,red=False,arches=1,wet=True,round_arch=False):
        """沿桥连续放样。券腹下缘为半椭圆，桥墩入水至 y=61。"""
        b = self.b
        x,z = P(*p)
        X,Z = P(*q)
        n = max(abs(x-X),abs(z-Z))
        dx,dz = (1,0) if abs(z-Z)>abs(x-X) else (0,1)
        span = n/arches
        deck = 'spruce_planks' if red else 'smooth_stone'
        rail = 'mangrove_fence' if red else 'diorite_wall'
        post = WOOD if red else 'polished_diorite'
        levels = [68+round(rise*max(0,sin(pi*i/n))**1.2) for i in range(n+1)]
        directions = (('south','north') if Z>z else ('north','south')) if dx else (
                      ('east','west') if X>x else ('west','east'))
        for i,(a,c) in enumerate(_trace(x,z,X,Z)):
            h = levels[i]
            def cross(j,k,lo,hi,mat):
                b.fill(a+j*dx,lo,c+j*dz,a+k*dx,hi,c+k*dz,mat)
            if wet and 5<i<n-5:
                b.water(a-dx*r,c-dz*r,a+dx*r,c+dz*r)
            if red:
                cross(-r,r,h-1,h-1,DARK)
                if i%9==0 or i==n:
                    for j in (-r+1,r-1):
                        cross(j,j,61,h-1,'dark_oak_log')
            elif round_arch:
                # 虹桥图201，直墙上起半圆券。桥侧券脸用浅色石，中央为锁石。
                dist=abs(i-n//2)
                lo=65+round(sqrt(25-dist*dist)) if dist<=5 else 61
                cross(-r,r,lo,h-1,STONE)
                for j in (-r,r):
                    if dist<=6:
                        cross(j,j,lo,min(h-1,lo+1) if dist<=5 else 66,
                              'polished_diorite' if dist else 'chiseled_quartz_block')
                    elif dist in (7,8):
                        cross(j,j,66,67,'polished_andesite')
            else:
                t = ((i/span)%1-.5)*2/.9
                peak = 67+round(rise*sin(pi*(min(arches-1,int(i/span))+.5)/arches)**1.2)
                lo = 61 if abs(t)>=1 else min(h-1,round(63+(peak-63)*sqrt(1-t*t)))
                cross(-r,r,lo,h-1,STONE)
                for j in (-r,r):
                    cross(j,j,lo,lo,'polished_andesite')
            cross(-r,r,h,h,deck)
            # 两岸分别向桥心升阶，斜桥沿主轴留足相邻踏步的搭接宽度。
            if 0<i<n and h>min(levels[i-1],levels[i+1]):
                face=directions[int(h>levels[i+1])]
                cross(1-r,r-1,h,h,('spruce' if red else 'stone_brick')+'_stairs[facing='+face+']')
            for j in (-r,r):
                cross(j,j,h+1,h+1,rail)
                if i%6==0 or i==n:
                    cross(j,j,h+1,h+2,post)
                    cross(j,j,h+3,h+3,'mangrove_slab' if red else 'polished_diorite_slab')

    def bends(self, *points, r=2, wet=True):
        # 以一块连续木枋连接各折，转角处不把栏杆横穿过道。
        b = self.b
        cells = set()
        for p,q in zip(points,points[1:]):
            x,z = P(*p)
            X,Z = P(*q)
            for j,(a,c) in enumerate(_trace(x,z,X,Z)):
                cells.update((a+i,c+k) for i in range(-r,r+1) for k in range(-r,r+1))
                if j%7==0 or (a,c)==(X,Z):
                    b.fill(a,61,c,a,67,c,'spruce_log')
        for a,c in sorted(cells):
            b.set(a,68,c,'spruce_planks')
            if any((a+i,c+k) not in cells for i,k in ((0,1),(1,0),(0,-1),(-1,0))):
                b.set(a,67,c,DARK)
                if min(max(abs(a-x),abs(c-z)) for x,z in (P(*points[0]),P(*points[-1])))>r+1:
                    b.set(a,69,c,'dark_oak_fence')
        if wet:
            for p,q in zip(points,points[1:]):
                for x,z in _trace(*P(*p),*P(*q)):
                    b.water(x-r,z-r,x+r,z+r)


def _apron(b,x,z,half,depth,height,stairs=(0,),rail=False):
    """z 为与正殿相接的北缘。"""
    b.fill(x-half,69,z,x+half,68+height,z+depth,STONE)
    b.fill(x-half,68+height,z,x+half,68+height,z+depth,'smooth_stone')
    if rail:
        for i in PAIR:
            b.fill(x+i*half,69+height,z,x+i*half,69+height,z+depth,'diorite_wall')
        b.fill(x-half,69+height,z+depth,x+half,69+height,z+depth,'diorite_wall')
    for off in stairs:
        a = x+off
        b.fill(a-3,69+height,z+depth,a+3,69+height,z+depth,'air')
        for j in range(height):
            c = z+depth+j+1
            b.fill(a-3,69,c,a+3,68+height-j,c,STONE)
            b.fill(a-3,68+height-j,c,a+3,68+height-j,c,'stone_brick_stairs[facing=north]')
            for i in PAIR:
                b.fill(a+i*4,69,c,a+i*4,69+height-j,c,'polished_diorite')


def _guardian(b,x,z):
    """图4侧身。南为前方。台上收坐，两股之间与前肢之后留空。"""
    # 册四第23页两座在月台上。为在半米格上保留两蹄、尾与角叉，
    # 连座取五乘九，稍放大。锈绿深浅不作原铜色认定。
    b.fill(x-2,71,z-4,x+2,71,z+4,'polished_andesite')
    b.fill(x-1,72,z-4,x+1,72,z+4,'chiseled_stone_bricks')
    for d in PAIR:
        b.fill(x+2*d,72,z-4,x+2*d,72,z+4,'polished_andesite_slab')
    # 尾垂及地，后股压在跖部上，脊从后向颈归拢。
    b.fill(x,73,z-4,x,74,z-4,'oxidized_cut_copper')
    b.fill(x-1,73,z-3,x+1,75,z-2,'weathered_cut_copper')
    b.fill(x-1,74,z-1,x+1,76,z,'weathered_copper')
    b.fill(x-1,75,z+1,x+1,77,z+1,'weathered_cut_copper')
    b.set(x,76,z-2,'oxidized_cut_copper_slab')
    b.fill(x,77,z-1,x,77,z,'oxidized_cut_copper_stairs[facing=south]')
    b.fill(x,78,z,x,79,z,'oxidized_cut_copper')
    b.fill(x-1,78,z+1,x+1,79,z+2,'weathered_copper')
    for d in PAIR:
        a=x+d
        b.set(a,73,z-1,'weathered_cut_copper')
        b.set(a,73,z,'oxidized_cut_copper_slab')
        b.set(a,75,z-3,'weathered_cut_copper_stairs[facing=south]')
        b.set(a,76,z-2,'weathered_cut_copper_stairs[facing=south]')
        # 抬肩，腕以下斜伸，蹄尖略前出。
        b.set(a,76,z+2,'weathered_cut_copper_stairs[facing=north,half=top]')
        b.set(a,75,z+2,'weathered_cut_copper')
        b.set(a,74,z+2,'oxidized_cut_copper_stairs[facing=south,half=top]')
        b.set(a,74,z+3,'weathered_cut_copper_stairs[facing=north]')
        b.set(a,73,z+3,'weathered_cut_copper')
        b.set(a,73,z+4,'oxidized_cut_copper_slab')
        # 角向后上挑，前叉较短。两角的梢头不横连。
        b.set(a,79,z,'oxidized_cut_copper')
        b.set(a,80,z,'warped_fence')
        b.set(a,80,z+1,'warped_fence')
        b.set(a,81,z+1,'warped_fence')
        b.set(a,80,z-1,'warped_fence')
        b.set(a,81,z-1,'warped_fence')
        b.set(a,81,z-2,'warped_fence')
        b.set(a,79,z+3,'polished_blackstone_button[face=wall,facing=south]')
        b.set(x+2*d,79,z+1,'oxidized_cut_copper_slab')
    b.set(x,79,z+3,'weathered_cut_copper_stairs[facing=north]')
    b.set(x,78,z+3,'oxidized_cut_copper_slab[type=top]')
    b.set(x,77,z+2,'oxidized_cut_copper')
    b.set(x,77,z+3,'warped_fence')
    b.set(x,76,z+3,'warped_fence')


def _palace_front(g):
    """样074-1-1。以墙线为门扇位置，南出月台。"""
    b=g.b
    x=4442
    # 五间柱距6、7、8、7、6。台基39×22，前后檐柱、门扇各一列。
    hall(b,x,69,2162,35,19,bays=5,style='palace',base=2,h=10,
         overhang=3,interior=False)
    for a in (x-19,x+19):
        b.fill(a,69,2152,a,70,2172,'polished_andesite')
    b.fill(x-19,69,2173,x+19,70,2173,'smooth_stone')
    # 清前、后檐间的通用槛窗。梢间墙接院墙，明间与两次间各安双扇板门。
    for j in range(-16,17):
        a=x+j
        b.fill(a,71,2153,a,77,2171,'air')
        if abs(j) in (4,11):
            for z in (2153,2160,2171):
                b.set(a,71,z,'smooth_stone')
                b.fill(a,72,z,a,78,z,WOOD)
        elif abs(j)>11:
            b.set(a,71,2160,STONE)
            b.fill(a,72,2160,a,78,2160,'red_terracotta')
    b.fill(x-16,78,2160,x+16,78,2160,'dark_oak_log[axis=x]')
    b.fill(x-16,79,2160,x+16,79,2160,'dark_prismarine')
    for left,right in ((-11,-4),(-4,4),(4,11)):
        for a in (x+left+1,x+right-1):
            b.fill(a,71,2158,a,77,2160,'mangrove_planks')
            for h in (72,75,77):
                b.set(a,h,2160,'stripped_mangrove_log[axis=x]')
    b.fill(x-3,79,2171,x+3,79,2171,'blue_terracotta')
    b.plaque(x,79,2172,'長春園')
    # 图中无栏杆符号。台前两兽应在台面而非地面。前端对齐三路步口。
    _apron(b,x,2174,21,25,2,(-8,0,8))
    for i in PAIR:
        _guardian(b,x+i*18,2194)
        # 门身背面向内收折的翼墙，角门只一间，开启两扇。
        a=x+i*43
        b.fill(x+i*17,69,2160,x+i*22,75,2160,'red_terracotta')
        b.fill(x+i*17,69,2160,x+i*22,70,2160,STONE)
        # 主红墙由 _palace 先起，开洞后落小门。
        b.fill(a-3,69,2158,a+3,76,2162,'air')
        gate(b,a,69,2161,w=9,d=5)
        for dx in (-3,3):
            b.fill(a+dx,70,2159,a+dx,73,2161,'mangrove_planks')
        b.fill(a-2,70,2159,a+2,73,2163,'air')
        return_x=a-i*5
        wall(b,return_x,69,2151,return_x,2159,height=5,color='red')
        wall(b,return_x,69,2151,a+i*5,2151,height=5,color='red')
        b.fill(a-2,68,2166,a+2,68,2190,'andesite')
        b.fill(a-2,68,2154,a+2,68,2157,'andesite')
        b.fill(a,68,2153,a+i*9,68,2155,'andesite')
        b.fill(a+i*8,68,2109,a+i*10,68,2155,'andesite')


def _palace_partition(b):
    """图3、图19牌楼门位于横墙，考古台基9.6×3.45米，柱距6.25米。"""
    # 二柱一门，夹墙两侧各留一处仅带门框的角门。
    x,z=4442,2108
    for lo,hi in ((4368,4394),(4402,4436),(4448,4482),(4490,4514)):
        wall(b,lo,69,z,hi,z,height=5,color='red')
    for a in (4398,4486):
        for u in (a-3,a+3):
            b.fill(u,69,z,u,73,z,WOOD)
        b.fill(a-3,73,z,a+3,73,z,'dark_oak_log[axis=x]')
        b.fill(a-4,74,z-1,a+4,74,z+1,'deepslate_tile_slab')
        b.fill(a-4,74,z,a+4,74,z,'deepslate_tiles')
        b.fill(a-2,68,2094,a+2,68,2117,'andesite')
        b.fill(a,68,2115,4390 if a<x else 4494,68,2117,'andesite')
    b.fill(x-9,68,z-3,x+9,68,z+3,'polished_andesite')
    for sign in PAIR:
        a=x+6*sign
        b.fill(a-1,69,z-2,a+1,70,z+2,'smooth_stone')
        b.fill(a,71,z,a,81,z,WOOD)
        b.fill(a,78,z-2,a,78,z+2,'dark_prismarine')
        b.fill(a,79,z-3,a,79,z+3,'dark_oak_log[axis=z]')
        b.fill(x+4*sign,69,z-3,x+4*sign,75,z,'mangrove_planks')
        b.fill(x+5*sign,69,z-1,x+5*sign,76,z,WOOD)
        for j in (-2,2):
            b.set(a,77,z+j,'lantern[hanging=true]')
    for h,m in ((76,WOOD),(77,'dark_prismarine'),(78,'blue_terracotta'),(79,DARK)):
        b.fill(x-8,h,z,x+8,h,z,m)
    for j in range(-3,4):
        for i in range(-9,10):
            h=80+(3-abs(j))//2+int(abs(i)==9)
            b.set(x+i,h,z+j,'polished_deepslate' if not j else 'deepslate_tiles')
            b.set(x+i,h-1,z+j,DARK if not j else 'deepslate_tile_slab[type=top]')
    # 图3两柱内各有一段墙，板门净口约柱距的半数。扇叶向北折入。
    # 连身枋、挑梁与承檐小木只按二柱一门的受力和近景推排，不补额文。
    for d in PAIR:
        a=x+6*d
        b.fill(a,71,z-1,a,71,z+1,'polished_andesite')
        b.set(a,72,z,WOOD)
        b.fill(a,72,z-1,a,73,z-1,'mangrove_planks')
        b.fill(a,72,z+1,a,73,z+1,'mangrove_planks')
        for k in PAIR:
            b.set(a,74,z+k,'dark_oak_stairs[facing='+('north' if k>0 else 'south')+']')
            b.set(a+k,75,z,'mangrove_stairs[half=top,facing='+('west' if k>0 else 'east')+']')
            b.fill(a-1,78,z+k,a+1,78,z+k,'dark_oak_log[axis=x]')
            b.set(a,77,z+k,'chiseled_sandstone')
            b.set(a-d,77,z+k,'dark_oak_stairs[half=top,facing='+('east' if d>0 else 'west')+']')
            b.set(a+d,78,z+2*k,'dark_prismarine')
            b.set(a-d,78,z+2*k,'dark_prismarine')
        # 转角出挑下有承托，檐柱和门枕仍用原轴线。
        for h in (70,73,75):
            b.fill(x+4*d,h,z-3,x+4*d,h,z,'stripped_mangrove_log[axis=z]')
        b.fill(x+5*d,71,z,x+5*d,76,z,WOOD)
    for d in PAIR:
        b.fill(x-8,79,z+2*d,x+8,79,z+2*d,'dark_oak_log[axis=x]')
    for j in (0,-3,3):
        b.fill(x+j,79,z-2,x+j,79,z+2,'dark_oak_log[axis=z]')


def _palace_watch(b):
    """样074-1-1两值房，分在第一进左右界墙外。图91西墙里侧另有朝东小屋。"""
    # 北面小门与前院分开。两间屋正身坐南面北，门扇、窗口和屋顶取拟。
    # 檐端止于院墙内缘，不削外垣及东树。西院北边小坡局部收口。
    for d,x in ((-1,4359),(1,4523)):
        jamb=x+2*d
        edge=x+8*d
        inner=x-8*d
        b.fill(x-8,68,2142,x+8,68,2157,'andesite')
        b.fill(x-7,69,2142,x+7,70,2148,'air')
        b.fill(x-7,69,2149,x+7,69,2156,'polished_andesite')
        b.fill(x-6,69,2150,x+6,69,2155,'spruce_planks')
        b.fill(x-6,70,2150,x+6,74,2155,'air')
        for X in range(x-8,x+9):
            j=abs(X-jamb)
            if j<=1:
                b.fill(X,69,2142,X,72,2142,'air')
                b.fill(X,68,2141,X,68,2147,'stone_bricks')
                b.fill(X,69,2141,X,70,2141,'air')
                if d<0:b.set(X,69,2141,'stone_brick_stairs[facing=north]')
            else:
                b.set(X,69,2142,STONE)
                b.fill(X,70,2142,X,72,2142,WOOD if j==2 else 'white_terracotta')
            b.set(X,73,2142,'dark_oak_log[axis=x]' if j<=2 else STONE)
            b.set(X,74,2142,'deepslate_tile_slab')
        b.fill(edge,69,2143,edge,69,2157,STONE)
        b.fill(edge,70,2143,edge,73,2157,'white_terracotta')
        b.fill(edge,74,2143,edge,74,2157,'deepslate_tile_slab')
        # 院末收在主墙北侧。以本院低墙补齐背界，不改外垣块。
        b.fill(inner,69,2142,inner,73,2142,STONE)
        if d<0:
            # 西值院门外坡面，短踏从东侧小径上坡。高差取现地形。
            b.fill(4360,68,2137,4360,68,2139,STONE)
            b.fill(4360,69,2137,4360,69,2139,'stone_brick_stairs[facing=west]')
            b.fill(4357,69,2138,4359,69,2138,'andesite')
            b.fill(4356,69,2139,4358,69,2140,'andesite')
        b.fill(x-7,69,2157,x+7,72,2157,STONE)
        b.fill(inner,69,2157,inner,73,2157,STONE)
        b.fill(x-7,73,2157,x+7,73,2157,'deepslate_tile_slab')
        for X in range(x-7,x+8):
            k=X-x
            # 两间各自向小院采光，靠院门一间出入。后檐临宫墙。
            b.fill(X,70,2156,X,71,2156,STONE)
            b.fill(X,72,2156,X,74,2156,'white_terracotta')
            b.set(X,75,2156,'dark_oak_log[axis=x]')
            b.set(X,75,2149,'dark_oak_log[axis=x]')
            if abs(k)==7:
                b.fill(X,70,2149,X,70,2156,STONE)
                b.fill(X,71,2149,X,75,2156,'white_terracotta')
            if k in (-7,0,7):
                for z in (2149,2156):
                    b.set(X,70,z,'polished_andesite')
                    b.fill(X,71,z,X,74,z,'stripped_spruce_log')
                b.fill(X,75,2149,X,75,2156,'dark_oak_log[axis=z]')
            elif 2<=k*d<=4:
                b.fill(X,70,2149,X,73,2149,'air')
                b.set(X,74,2149,'dark_oak_log[axis=x]')
                b.set(X,69,2148,'stone_brick_stairs[facing=south]')
            else:
                b.set(X,70,2149,STONE)
                b.set(X,71,2149,'dark_oak_planks')
                b.fill(X,72,2149,X,73,2149,'stripped_spruce_log' if k*d>0 or abs(k) in (1,6) else 'white_stained_glass_pane')
                b.set(X,74,2149,'dark_oak_fence')
            for j in range(10):
                h=min(j,9-j)
                t=75+(h+1)//2
                if abs(k)==7 and t>76:b.fill(X,76,2148+j,X,t-1,2148+j,'white_terracotta')
                b.set(X,t,2148+j,'deepslate_tile_slab[type=top]' if not h else 'deepslate_tiles')
                if h==4:b.set(X,t+1,2148+j,'polished_deepslate_slab')
        b.set(x,74,2152,'lantern[hanging=true]')

    # 西值房以东另画一列二间，无独立题签。东檐靠南开门，北间为槛窗。
    b.fill(4370,69,2143,4376,69,2156,'polished_andesite')
    b.fill(4371,69,2144,4375,69,2155,'spruce_planks')
    for z in range(2143,2157):
        b.set(4370,70,z,STONE)
        b.fill(4370,71,z,4370,74,z,'white_terracotta')
        for a in (4370,4376):
            b.set(a,75,z,'dark_oak_log[axis=z]')
        if z in (2143,2156):
            b.fill(4370,70,z,4376,70,z,STONE)
            b.fill(4370,71,z,4376,74,z,'white_terracotta')
            b.fill(4371,76,z,4375,76,z,'white_terracotta')
        if z in (2143,2149,2156):
            b.fill(4370,75,z,4376,75,z,'dark_oak_log[axis=x]')
            for a in (4370,4376):
                b.set(a,70,z,STONE)
                b.fill(a,71,z,a,74,z,'stripped_spruce_log')
        elif z in (2151,2152,2153):
            b.set(4376,74,z,'dark_oak_log[axis=z]')
            b.set(4377,69,z,'stone_brick_stairs[facing=west]')
        else:
            b.set(4376,70,z,STONE)
            b.set(4376,71,z,DARK)
            b.fill(4376,72,z,4376,73,z,'white_stained_glass_pane' if z in (2144,2145,2147,2148) else 'stripped_spruce_log')
            b.set(4376,74,z,'dark_oak_fence')
        for j in range(-3,5):
            h=77-abs(j)//2
            b.set(4373+j,h,z,'deepslate_tile_slab[type=top]' if abs(j)==4 else 'deepslate_tiles')
        b.set(4373,78,z,'polished_deepslate_slab')
    b.set(4373,74,2149,'lantern[hanging=true]')


def _palace_chao(b,x,z,i,cols):
    """样074-1-1门前两朝房。前后檐各有一窄步，扇窗在第二列线，别于配殿。"""
    # 图上两进深约26、77、28像素。檐柱沿用16格跨，扇窗各内收三格。
    for face in PAIR:
        d=-i*face
        a=x+d*8
        row=x+d*5
        for u in range(-16,17):
            c=z+i*u
            b.fill(a,70,c,a,74,c,'air')
            b.set(a,75,c,'dark_oak_log[axis=z]')
            b.set(a,74,c,'dark_prismarine')
            b.set(row,75,c,'dark_oak_log[axis=z]')
            b.set(a,69,c,'polished_andesite')
            b.fill(a-d,69,c,a-2*d,69,c,'smooth_stone')
        for u in cols:
            c=z+i*u
            for X in (a,row):
                b.set(X,70,c,'smooth_stone')
                b.fill(X,71,c,X,73,c,WOOD)
                b.set(X,74,c,'dark_prismarine')
            b.fill(a,75,c,row,75,c,'dark_oak_log[axis=x]')
            b.set(a-d,74,c,'dark_oak_stairs[half=top,facing='+('east' if d>0 else 'west')+']')
        for n,(l,r) in enumerate(zip(cols,cols[1:])):
            mid=(l+r)//2
            middle=0<n<4
            for u in range(l+1,r):
                c=z+i*u
                if face<0 and not middle:
                    b.set(row,70,c,STONE)
                    b.fill(row,71,c,row,74,c,'white_terracotta')
                elif face>0 and middle and abs(u-mid)<=1:
                    b.fill(row,70,c,row,73,c,'air')
                    b.set(row,74,c,'dark_oak_log[axis=z]')
                else:
                    b.set(row,70,c,'mangrove_planks' if face>0 and middle else STONE)
                    b.set(row,71,c,'mangrove_planks')
                    b.fill(row,72,c,row,73,c,WOOD if u==mid or (face>0 and middle and abs(u-mid)==2) else 'white_stained_glass_pane')
                    b.set(row,74,c,'dark_oak_fence')
            if middle and face>0:
                b.fill(a+d*2,69,z+i*mid-1,a+d*2,69,z+i*mid+1,'stone_brick_stairs[facing='+('east' if i>0 else 'west')+']')
            if n in (1,3):
                b.set(x+6*d,74,z+i*mid,'lantern[hanging=true]')
                b.set(x+6*d,75,z+i*mid,'dark_oak_log[axis=x]')
        if face<0:b.fill(a+d*2,69,z-3,a+d*2,69,z+3,'air')
    # 两山仍封到头。原案随窗内收，保持后檐步可贯穿五间。
    for k in PAIR:
        for j in range(-2,3):
            b.set(x+4*i,70,z+8*k+j,'dark_oak_slab[type=top]' if abs(j)<2 else
                  'dark_oak_stairs[half=top,facing='+('south' if j<0 else 'north')+']')
        b.fill(x,70,z+k*8-1,x,70,z+k*8+1,'spruce_stairs[facing='+('west' if i>0 else 'east')+']')
        b.fill(x-3,70,z+k*15,x+3,70,z+k*15,'spruce_stairs[facing='+('north' if k<0 else 'south')+']')


def _palace_wing(b,i,outer):
    """东西朝房与东西配殿。表一通宽、通深量到台明外口。"""
    # 外朝房前檐三间隔扇，后檐中三间槛窗、两梢实墙。内配殿五间无廊，
    # 后面临周墙。配殿背部无立样，按素墙处理。
    x,z=(4442+i*59,2221) if outer else (4442+i*60,2060)
    w,r=(35,8) if outer else (42,10)
    hall(b,x,69,z,w,r*2+1,bays=5,base=1,h=7 if outer else 8,
         overhang=2,roof='gable',facing='e' if i<0 else 'w',
         style='service',interior=False)
    if outer:
        _palace_chao(b,x,z,i,(-17,-11,-4,4,11,17))
        return
    # 配殿前檐无外廊。
    cols=(-20,-12,-4,5,13,21)
    # 通深23格台明另向院内出一格。
    b.fill(x-i*12,69,z-21*i,x-i*12,69,z+22*i,'polished_andesite')
    for side in PAIR:
        a=x-i*side*r
        for j in cols:
            c=z+i*j
            b.set(a,70,c,'smooth_stone')
            b.fill(a,71,c,a,74,c,WOOD)
        for n,(l,u) in enumerate(zip(cols,cols[1:])):
            mid=0 if n==2 else (l+u)//2
            for k in range(l+1,u):
                c=z+i*k
                if side==-1:
                    b.set(a,70,c,STONE)
                    b.fill(a,71,c,a,74,c,'white_terracotta')
                elif side==1 and 1<=n<=3:
                    if abs(k-mid)<=1:
                        b.fill(a,70,c,a,74,c,'air')
                    else:
                        b.fill(a,70,c,a,71,c,'mangrove_planks')
                        b.fill(a,72,c,a,74,c,WOOD if k in (l+1,u-1) else 'mangrove_fence')
                else:
                    b.set(a,70,c,STONE)
                    b.fill(a,71,c,a,74,c,'mangrove_planks' if k==mid else 'white_stained_glass_pane')
        # 后檐没有穿堂门，不把居中台阶伸进院墙。
        if side==-1:
            b.fill(a+i*2,69,z-3,a+i*2,69,z+3,STONE if i>0 else 'air')
        else:
            for m in (-8,0,9):
                c=z+i*m
                q=a-i*3
                b.fill(q,69,c-1,q,69,c+1,'stone_brick_stairs[facing='+('east' if i>0 else 'west')+']')
    # 后檐窗下平案和端部坐具仅为陈设示意，避开中三间。
    for m in (-8,8):
        for j in range(-2,3):
            b.set(x+i*(r-2),70,z+m+j,
                  'dark_oak_slab[type=top]' if abs(j)<2 else
                  'dark_oak_stairs[half=top,facing='+('south' if j<0 else 'north')+']')
        b.fill(x-i,70,z+m-1,x-i,70,z+m+1,'spruce_stairs[facing='+('west' if i>0 else 'east')+']')
    for v in PAIR:
        b.fill(x-3,70,z+v*(w//2-2),x+3,70,z+v*(w//2-2),
               'spruce_stairs[facing='+('north' if v<0 else 'south')+']')


def _palace_walks(b):
    """样074-1-1第三进。沿用通廊屋面，按图3逐列分间，角部北廊端门开向纵廊。"""
    # 各自从庭院内折角起算，不把抹角小方并到头一间。北横十三段，南横九段。
    # 两翼纵向十六段，外侧唯一槛窗在从北数第六间。
    north=(70,66,62,58,53,48,43,39,34,30,25,20,15,10)
    south=(70,65,61,57,53,49,45,41,36,31)
    depth=(1924,1930,1935,1940,1945,1949,1954,1959,1964,1969,1974,1979,
           1984,1990,1995,2000,2006)

    def post(a,c):
        b.set(a,70,c,'smooth_stone')
        b.fill(a,71,c,a,72,c,WOOD)
        b.set(a,73,c,'dark_prismarine')

    def window(a,c,stile=False):
        b.set(a,70,c,'mangrove_planks')
        b.fill(a,71,c,a,72,c,WOOD if stile else 'white_stained_glass_pane')
        b.set(a,73,c,'mangrove_fence')

    for side in PAIR:
        x=4442+72*side
        def pt(j):return 4442+j*side
        gallery(b,x,69,1922,x,2008)
        for z,grid in ((1922,north),(2008,south)):
            gallery(b,x,69,z,pt(grid[-1]),z)
        # 所有新排柱只及梁底。留下屋顶搭接与外缘通枋。
        b.fill(x-2,70,1920,x+2,73,2010,'air')
        for z,grid in ((1922,north),(2008,south)):
            a=pt(grid[-1])
            b.fill(x,70,z-2,a,73,z+2,'air')
            # 两轴相接处补足转角外侧的方格，脚下不断台，顶上瓦垄相交。
            out=-1 if z==1922 else 1
            for k in (1,2,3):
                for l in (1,2,3):
                    u,t=x+k*side,z+l*out
                    if k<=2 and l<=2:
                        b.fill(u,68,t,u,69,t,STONE)
                        if k==2 or l==2:b.set(u,74,t,'dark_oak_log[axis='+('x' if l==2 else 'z')+']')
                    m=max(k,l)
                    b.set(u,75,t,'deepslate_tile_slab' if m==3 else 'deepslate_tiles')
                    if m==1:b.set(u,76,t,'deepslate_tile_slab')
            for j in range(grid[-1],75):
                u=pt(j)
                b.set(u,74,z-2,'dark_oak_log[axis=x]')
                b.set(u,74,z+2,'dark_oak_log[axis=x]')
                for t in range(-1,2):
                    b.set(u,74,z+t,'dark_oak_log[axis=z]' if j in grid or j==74 else 'air')
                if j in grid or j==74:
                    post(u,z-2)
                    post(u,z+2)
            for n,(l,r) in enumerate(zip(grid,grid[1:])):
                for j in range(r+1,l):
                    u=pt(j)
                    if z==2008 and n==1:
                        # 南廊靠外第二格的北面有扇线，开扇位置及踏步取拟。
                        for h in (-1,1):
                            b.set(u,73,z+2*h,'dark_oak_log[axis=x]')
                            b.set(u,69,z+3*h,'stone_brick_stairs[facing='+('north' if h>0 else 'south')+']')
                            if j in (r+1,l-1):b.fill(u,70,z+2*h,u,72,z+2*h,'mangrove_planks')
                    else:
                        window(u,z+2,j*2==l+r)
                if n%2==0 and n<len(grid)-2:
                    b.set(pt(r),73,z,'lantern[hanging=true]')
            if z==1922:
                # 北廊端头的一格正对纵廊，南侧原来错在相邻窗间的开口收回。
                b.fill(x-1,73,z+2,x+1,73,z+2,'dark_oak_log[axis=x]')
                for q in PAIR:
                    b.fill(x+q,70,z+2,x+q,72,z+3,'mangrove_planks')
            else:
                # 有缺口的角部在内侧，南面沿墙收窗。
                b.fill(x+side,70,z+2,x+side,73,z+2,'white_terracotta')
                for j in (-1,0,1):window(x+j,z+2,j==0)
                b.fill(a,69,z-1,a-side,70,z+1,STONE)
                b.fill(a,71,z-1,a,71,z+1,'stone_brick_stairs[facing='+('west' if side>0 else 'east')+']')
                b.fill(a+side,70,z-1,a+side,70,z+1,'stone_brick_stairs[facing='+('west' if side>0 else 'east')+']')
        outer=x+2*side
        for c in range(1921,2010):
            b.set(outer,74,c,'dark_oak_log[axis=z]')
            if c in depth:
                post(outer,c)
                post(x-2*side,c)
            elif depth[5]<c<depth[6]:
                window(outer,c)
            else:
                b.set(outer,70,c,STONE)
                b.fill(outer,71,c,outer,73,c,'white_terracotta')
            if not depth[0]<c<depth[-1]:continue
            b.set(x-2*side,74,c,'dark_oak_log[axis=z]')
            for j in range(-1,2):
                b.set(x+j,74,c,'dark_oak_log[axis=x]' if c in depth else 'air')
            if c in depth:
                if depth.index(c)%2 and (side>0 or abs(c-1964)>6):
                    b.set(x,73,c,'lantern[hanging=true]')
                for j in PAIR:
                    b.set(x+j,73,c,'dark_oak_stairs[half=top,facing='+('east' if j>0 else 'west')+']')
        # 堂后可就近登两翼廊。避开内檐柱。
        b.fill(x-3*side,69,1981,x-3*side,69,1983,'stone_brick_stairs[facing='+('east' if side>0 else 'west')+']')


def _palace_pavilion(g):
    """众乐亭北临水，三面隔扇门，南向槛窗，南面两侧开双扇板门。"""
    b=g.b
    x,z=4442,1922
    _palace_walks(b)
    g.ground(1171.25,765.25,1177.75,771.75)
    g.kiosk(1174.5,768.5,17,h=12)
    b.fill(x-11,69,z-11,x+11,69,z+11,'smooth_stone')
    _veranda(b,x,z,10,10,70,'gray')
    # 样074-1-1南排五道分格线。面堂六格槛窗，两廊板门与窗同进，不在外檐另设门。
    for i,j in ((0,-1),(-1,0),(1,0),(0,1)):
        for k in range(-7,8):
            a,c=x+i*8+j*k,z+j*8-i*k
            b.fill(a,70,c,a,79,c,'air')
            b.set(a,79,c,'dark_oak_log[axis='+('z' if i else 'x')+']')
            b.set(a,78,c,'dark_prismarine')
            if j!=1 and abs(k)<=2:
                b.set(a,77,c,'mangrove_fence')
            elif abs(k) in (0,3,5):
                b.fill(a,70,c,a,77,c,WOOD)
            else:
                b.set(a,70,c,STONE if j==1 else 'mangrove_planks')
                b.set(a,71,c,'mangrove_planks')
                b.fill(a,72,c,a,76,c,'white_stained_glass_pane')
                b.set(a,77,c,'mangrove_fence')
    for d in PAIR:
        # 板扇折向两侧。保留内柱和原四角外檐柱，门口两格，前阶向廊侧拓。
        for u in (8,11):
            a=x+u*d
            b.fill(a,70,z+7,a,75,z+8,'mangrove_planks')
            b.fill(a,70,z+8,a,75,z+8,WOOD)
        b.fill(x+d*8,76,z+8,x+d*11,76,z+8,'dark_oak_log[axis=x]')
        b.fill(x+d*9,77,z+8,x+d*11,77,z+8,'mangrove_planks')
        b.fill(x+d*7,69,z+12,x+d*10,69,z+12,'stone_brick_stairs[facing=north]')
        b.fill(x+d*7,68,z+12,x+d*10,68,z+16,'andesite')
        b.fill(x+d*9,70,z-2,x+d*11,73,z+2,'air')
        b.set(x+d*7,70,z,'air')
    b.fill(x-8,68,z+14,x+8,68,z+16,'andesite')
    # 表一众乐亭北码头4.7×2.8米。9×6，踏步直下，不假设停船种类。
    for j in range(6):
        c=z-12-j
        y=69-min(j,3)
        b.fill(x-4,61,c,x+4,y-1,c,STONE)
        b.fill(x-4,y,c,x+4,y,c,'polished_andesite')
        if j<3:
            b.fill(x-3,y,c,x+3,y,c,'stone_brick_stairs[facing=south]')
    b.fill(x-3,66,z-17,x+3,66,z-15,'smooth_stone')


def _danhuai_chairs(b,x,z):
    """样064-2两次间的带杠矩形。第29页说明亮轿、暖轿，左右次序暂拟。"""
    for i in PAIR:
        a=x+i*8
        c=x+i*9
        # 南北向，身宽两格、长五格。后抬杠向里稍折。两杠借格网并排表达。
        for u in (a,c):
            for j in (-2,2):
                b.set(u,72,z+j,'dark_oak_planks')
                b.fill(u,73,z+j,u,75,z+j,WOOD)
            b.fill(u,72,z-1,u,72,z+1,'dark_oak_slab[type=top]')
            b.fill(u,76,z-2,u,76,z+2,'dark_oak_slab')
            b.set(u,73,z-1,'spruce_stairs[facing=north]')
        b.fill(a,73,z-2,c,74,z-2,'mangrove_planks')
        if i<0:
            # 亮轿，正面透空。低槛之后仍能看见坐板。
            b.fill(a,73,z+2,c,75,z+2,'air')
            b.fill(a,75,z+2,c,75,z+2,'mangrove_fence')
            for u in (a,c):
                b.fill(u,73,z+1,u,75,z+1,'dark_oak_fence')
        else:
            # 暖轿，实下扇和小窗。与外侧球仪错开。
            for u in (a,c):
                b.fill(u,73,z-1,u,73,z+2,'mangrove_planks')
                b.fill(u,74,z-1,u,74,z+1,'white_stained_glass_pane')
                b.fill(u,75,z-1,u,75,z+1,'red_terracotta')
            b.fill(a,74,z+2,c,74,z+2,'white_stained_glass_pane')
        for j in PAIR:
            b.fill(c,73,z+(2 if j>0 and i<0 else 3)*j,c,73,z+5*j,'dark_oak_fence')
            if j<0:
                b.set(a,73,z-5,'dark_oak_fence')
    # 题注未给轿身彩饰，不另置匾铭。


def _board_bridge(b):
    """澹怀堂西北十三孔板桥。等分墩位，石枋上铺板，桥下保留十三孔。"""
    x,z=P(1150.5,741.5)
    n=P(1150.5,769)[1]-z
    b.water(x-5,z+1,x+5,z+n-1)
    # R107 图91两侧水线在桥头转开。方形水罩只及栏下，干脚扩边曾封死北二孔、南一孔。
    # 贴墩嘴另放浅水，西北向外撇，东南向岸收。深浅和底质仍由原河床生成。
    for k,west,east in ((1,7,10),(2,8,11),(3,9,11),(4,10,10),(5,11,10),
                        (6,12,9),(7,13,9),(8,13,8)):
        b.water(x-west,z+k,x+east,z+k)
    b.water(x-8,z+9,x+8,z+19)
    b.water(x-8,z+n-13,x+8,z+n-5)
    for k,east in ((4,9),(3,10),(2,11),(1,10)):
        b.water(x-8,z+n-k,x+east,z+n-k)
    piers={round(i*n/13) for i in range(14)}
    for k in range(n+1):
        c=z+k
        b.fill(x-5,68,c,x+5,68,c,'smooth_stone')
        if k in piers:
            b.fill(x-5,61,c,x+5,67,c,STONE)
            b.fill(x-5,66,c,x+5,67,c,'polished_andesite')
        else:
            for a in (x-4,x,x+4):
                b.set(a,67,c,'polished_andesite')
        for i in PAIR:
            a=x+5*i
            if k in piers:
                b.fill(a,69,c,a,70,c,'polished_diorite')
                b.set(a,71,c,'polished_diorite_slab')
                b.fill(a+i,62,c,a+i,66,c,STONE)
                b.set(a+i,67,c,'stone_brick_slab')
            else:
                b.set(a,69,c,'diorite_wall')
    # 两端护石只在岸上折回，收至原来的九格、五格接路。西南角紧靠水，不把角石砌到湖底。
    for i in PAIR:
        for c,d in ((z,-1),(z+n,1)):
            b.set(x+6*i,67,c,'polished_andesite')
            b.set(x+6*i,68,c,'smooth_stone')
            b.set(x+6*i,69,c,'polished_diorite_slab')
            b.set(x+5*i,67,c+d,STONE)
            b.set(x+5*i,68,c+d,'smooth_stone')
            b.set(x+5*i,69,c+d,'polished_diorite_slab')
        for u in (3,4):
            b.set(x+u*i,67,z+n+1,STONE)
            b.set(x+u*i,68,z+n+1,'smooth_stone')
        b.set(x+3*i,67,z+n+2,STONE)
        b.set(x+3*i,68,z+n+2,'andesite')


def _globes(b,x,y,z):
    """用不同釉色和子午圈表现天球、地球，安排在殿内两侧。"""
    for s in PAIR:
        a=x+12*s
        b.fill(a-1,y,z-1,a+1,y,z+1,DARK)
        b.set(a,y+1,z,'dark_oak_fence')
        b.fill(a-2,y+2,z,a+2,y+2,z,'oxidized_cut_copper')
        for d in PAIR:
            b.fill(a+2*d,y+3,z,a+2*d,y+5,z,'waxed_cut_copper')
            b.set(a+d,y+6,z,'waxed_cut_copper')
            b.set(a+d,y+5,z,'waxed_cut_copper')
        b.set(a,y+6,z,'waxed_cut_copper')
        for i in (-1,0,1):
            for j in (-1,0,1):
                for k in (-1,0,1):
                    if i*i+j*j+k*k>2:
                        continue
                    mat=('blue_terracotta' if (2*i+j+k)%3 else 'prismarine') if s==1 else (
                         'lapis_block' if (i+j+k)%2 else 'light_blue_terracotta')
                    b.set(a+i,y+4+k,z+j,mat)


def _warm_bases(b):
    """卷3第39页、卷5第57页。火道仅作分段剖面，保留台明、地面和柱底。"""
    def flue(points):
        # 台明内层以半格净空代表砖券之下的空腔。各段分开，不推测灶眼和出烟位置。
        center=set()
        for p,q in zip(points,points[1:]):
            center.update(_trace(*p,*q))
        for x,z in sorted(center):
            b.set(x,68,z,'polished_andesite')
            b.set(x,69,z,'stone_brick_slab[type=top]')
            for a,c in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
                if (a,c) not in center:
                    b.set(a,69,c,'deepslate_bricks')
    x,z=P(1122,659)
    # 含经堂西梢、尽间据北部，东尽间据中部，沿柱脚内侧留足砖墩。
    flue(((x-15,z-8),(x-26,z-8),(x-26,z-6),(x-15,z-6)))
    flue(((x+24,z-2),(x+26,z-2),(x+26,z+2),(x+24,z+2)))
    x,z=P(1122,637)
    # 淳化轩梢、尽间均有。以座床下的一段示意，檐柱及内柱下不挖通。
    for i in PAIR:
        for d in (16,25):
            a=x+i*d
            flue(((a,z+11),(a+i*5,z+11),(a+i*5,z+16),(a,z+16)))


def _han_warm_rooms(b,x,z):
    """含经堂有火道的两处，一处临后窗，一处靠东山墙。装修仅据间架和功能推排。"""
    post='stripped_dark_oak_log'
    # 西北角连两间，贴窗做低榻。留空仙楼的梯脚，不在热地上排满书架。
    b.fill(x-26,71,z-9,x-15,71,z-8,'spruce_slab')
    for k in (-26,-15):
        b.fill(x+k,71,z-9,x+k,71,z-8,DARK)
        b.set(x+k,72,z-9,'dark_oak_slab')
    # 西梢间朝前开门，落地槅扇下置裙板，靠明间的一排与御座围屏错开。
    for k in range(-21,-13):
        a=x+k
        if k in (-19,-18,-17):
            b.set(a,75,z-3,'dark_oak_slab[type=top]')
        elif k in (-20,-16):
            b.fill(a,71,z-3,a,75,z-3,post)
            b.set(a,74,z-3,'mangrove_planks')
        else:
            b.fill(a,71,z-3,a,72,z-3,DARK)
            b.fill(a,73,z-3,a,75,z-3,'white_stained_glass_pane')
    b.fill(x-22,76,z-3,x-13,76,z-3,'dark_oak_log[axis=x]')
    b.fill(x-22,77,z-3,x-14,77,z-3,'dark_oak_fence')
    b.fill(x-22,78,z-3,x-13,78,z-3,'dark_oak_log[axis=x]')
    a=x-13
    b.fill(a,71,z-9,a,72,z-4,DARK)
    b.fill(a,73,z-9,a,76,z-4,'green_stained_glass_pane')
    for j in (-9,-6):
        b.fill(a,71,z+j,a,76,z+j,post)
    b.fill(a,77,z-9,a,77,z-4,'dark_oak_log[axis=z]')
    # 半层供座前收出窄栏，梯井两旁不可堵住回身处。
    for k in (-27,-24):
        b.fill(x+k,77,z-2,x+k,77,z+2,'dark_oak_fence')
    b.fill(x-27,77,z-3,x-24,77,z-3,'dark_oak_fence')
    for k in (-27,-24):
        b.set(x+k,77,z+2,post)
        b.set(x+k,78,z+2,'dark_oak_slab')
    # 东尽间暖处临山窗。两侧书格分仓，案与书格留开，仍能到达图册案前。
    for lo,hi in ((-9,-4),(4,8)):
        for u in (13,22):
            a=x+u
            b.fill(a,71,z+lo,a,71,z+hi,DARK)
            b.fill(a,74,z+lo,a,74,z+hi,'dark_oak_log[axis=z]')
            b.fill(a,76,z+lo,a,76,z+hi,'dark_oak_slab')
            b.fill(a,73,z+lo+1,a,73,z+hi-1,'blue_terracotta')
            b.set(a,73,z+(lo+hi)//2,'smooth_sandstone')
            for j in (lo,hi):
                b.fill(a,71,z+j,a,75,z+j,post)
    for j in (-3,3):
        b.fill(x+23,71,z+j,x+27,72,z+j,DARK)
        b.fill(x+23,73,z+j,x+27,75,z+j,'white_stained_glass_pane')
        b.fill(x+22,76,z+j,x+28,76,z+j,'dark_oak_log[axis=x]')
        for k in (24,27):
            b.fill(x+k,71,z+j,x+k,75,z+j,post)
        b.fill(x+22,71,z+j,x+22,75,z+(2 if j>0 else -2),post)
    b.fill(x+22,76,z-3,x+22,76,z+3,'dark_oak_log[axis=z]')
    b.fill(x+22,75,z-1,x+22,75,z+1,'dark_oak_slab[type=top]')
    b.fill(x+27,71,z-2,x+27,71,z+2,'spruce_slab')


def _outer_fittings(g):
    """宫门内影壁和殿前礼仪空间，分开处理藏书楼、佛楼和寝殿后厅。"""
    b=g.b
    # 乾隆三十四年以后门前置铜狮。足下的台面和尾饰为尺度内简化。
    x,z=P(1122,686)
    for side in PAIR:
        a=x+27*side
        b.fill(a-2,69,z-3,a+2,70,z+3,'polished_andesite')
        b.fill(a-2,71,z-3,a+2,71,z+3,'chiseled_stone_bricks')
        b.fill(a-1,72,z-2,a+1,74,z,'weathered_cut_copper')
        for i in PAIR:
            b.fill(a+i,72,z+1,a+i,74,z+2,'weathered_copper')
            b.set(a+i,77,z,'oxidized_cut_copper_slab')
            b.set(a+i,75,z+2,'oxidized_cut_copper_stairs[facing=north]')
        b.fill(a-1,75,z,a+1,76,z+1,'oxidized_cut_copper')
        b.set(a,75,z+2,'weathered_cut_copper')
        b.set(a,74,z-2,'oxidized_cut_copper')
        b.set(a,73,z-3,'oxidized_cut_copper_stairs[facing=south]')
    x,z=P(1122,675)
    # 影壁两柱相距九格。中轴的半格余量落在东侧。
    # 两滚墩各南北伸出，石鼓横置。图8及图43可见鼓心、卷头和下承石，纹饰从略。
    # 两外端间约14格，前后约7格。包袱纹只取承垫的折角，柱眼仍留给木柱。
    b.fill(x-4,69,z-1,x+5,69,z+1,'polished_diorite')
    b.fill(x-4,70,z,x+5,74,z,'red_terracotta')
    for i in (-4,5):
        u=x+i
        a0=u-1 if i<0 else u
        b.fill(a0-1,69,z-3,a0+2,69,z+3,'polished_diorite')
        b.fill(a0,70,z-2,a0+1,70,z+2,'quartz_block')
        b.fill(u,69,z,u,75,z,WOOD)
        for j in PAIR:
            c=z+2*j
            b.fill(a0,71,c,a0+1,71,c,'quartz_pillar[axis=x]')
            b.fill(a0,72,c,a0+1,72,c,'quartz_slab')
            for a in (a0-1,a0+2):
                b.set(a,70,c,'quartz_pillar[axis=x]')
                b.set(a,71,c,'chiseled_stone_bricks')
                b.set(a,70,z+j,'quartz_stairs[facing='+('north' if j<0 else 'south')+']')
                b.set(a,70,z+3*j,'polished_diorite_slab')
            b.fill(a0,70,z+3*j,a0+1,70,z+3*j,'quartz_pillar[axis=x]')
            b.fill(a0,71,z+j,a0+1,71,z+j,'quartz_stairs[facing='+('north' if j<0 else 'south')+']')
    b.fill(x-5,75,z-1,x+6,75,z+1,'dark_prismarine_slab')
    b.fill(x-5,75,z,x+6,76,z,'dark_prismarine')
    b.set(x,72,z,'yellow_terracotta')
    for j in (-1,1):
        for i in (-2,2):
            b.set(x+i,72+j,z,'chiseled_sandstone')
    # 殿的七间柱网内，西间临北安座，西端另有半层。壁间置小龛。
    x,z=P(1122,659)
    # 表二的星号指台明外沿。两山墙退至檐柱之内，廊下与前后檐通。
    for i in PAIR:
        a=x+28*i
        b.fill(x+29*i,71,z-10,x+30*i,77,z+9,'air')
        b.fill(a,71,z-10,a,77,z+9,'white_terracotta')
        b.fill(a,71,z-10,a,71,z+9,STONE)
        for j in (-8,0,7):
            b.fill(a,73,z+j-1,a,75,z+j+1,'white_stained_glass_pane')
            b.fill(a,73,z+j,a,75,z+j,'mangrove_fence')
        for j in (-10,-4,4,9):
            b.fill(a,71,z+j,a,82,z+j,WOOD)
        b.fill(x+29*i,78,z-10,x+30*i,78,z+9,WOOD)
    _veranda(b,x,z,30,12,71)
    # 下檐封檐板低于正身上枋。题匾随明间枋降一格，避免前方挑檐遮字。
    b.fill(x-2,77,z+12,x+2,77,z+12,'blue_terracotta')
    b.plaque(x,77,z+13,'含經堂')
    b.fill(x-12,71,z-8,x-5,71,z-4,'dark_oak_planks')
    b.fill(x-11,72,z-8,x-6,75,z-8,'red_terracotta')
    b.fill(x-10,72,z-6,x-7,72,z-6,'dark_oak_stairs[facing=north]')
    b.fill(x-10,72,z-5,x-7,72,z-4,'yellow_carpet')
    for a in (x-11,x-6):
        b.fill(a,72,z-8,a,75,z-8,'chiseled_sandstone')
    b.fill(x-27,76,z-9,x-21,76,z+8,'spruce_planks')
    b.fill(x-21,77,z-9,x-21,77,z+8,'dark_oak_fence')
    for k in range(6):
        b.fill(x-26,72+k,z-2+k,x-25,74+k,z-2+k,'air')
        b.fill(x-26,71+k,z-2+k,x-25,71+k,z-2+k,'spruce_stairs[facing=south]')
        if k:
            b.fill(x-26,70+k,z-2+k,x-25,70+k,z-2+k,DARK)
    b.fill(x-28,77,z-7,x-23,77,z-7,'dark_oak_planks')
    for i in (-27,-25,-23):
        b.set(x+i,78,z-7,'gold_block')
        b.set(x+i,79,z-7,'cut_sandstone_slab')
    # 西间座后围屏与两侧低扶手。台阶在座前，不伸入中间通道。
    b.fill(x-10,71,z-3,x-7,71,z-3,'dark_oak_stairs[facing=north]')
    for i in (-12,-5):
        b.fill(x+i,72,z-7,x+i,72,z-5,'dark_oak_fence')
        b.set(x+i,73,z-7,'cut_sandstone_slab')
    b.fill(x-11,76,z-8,x-6,76,z-8,'dark_oak_slab')
    # 卷570第116页记御刻法帖和西洋楼铜版图同藏于堂内。
    # 只表现装帧和两处书案。柜位、函色与收存方式推拟，不重画或伪刻版面。
    for j in (-7,6):
        for k in (15,20):
            b.fill(x+k,71,z+j,x+k,71,z+j+1,DARK)
        b.fill(x+16,72,z+j,x+19,72,z+j+1,'dark_oak_slab[type=top]')
        for k,f in ((15,'west'),(20,'east')):
            b.fill(x+k,72,z+j,x+k,72,z+j+1,'dark_oak_stairs[half=top,facing='+f+']')
    # 铜版图是印成的图幅。用两页浅色纸面和装函示意，不把铜质印版摆进书房。
    b.fill(x+16,73,z-7,x+19,73,z-6,'smooth_quartz_slab')
    b.fill(x+15,73,z-7,x+15,73,z-6,'mangrove_slab')
    b.fill(x+20,73,z-7,x+20,73,z-6,'mangrove_slab')
    b.fill(x+16,73,z+6,x+19,73,z+7,'blue_carpet')
    b.fill(x+15,73,z+7,x+20,73,z+7,'blue_terracotta')
    b.fill(x+15,74,z+7,x+20,74,z+7,'dark_oak_slab')
    for k in (16,18,20):
        b.set(x+k,73,z+7,'light_gray_terracotta')
    from shulou import build as corner_towers
    corner_towers(b)
    # 淳化轩后殿陈设自鸣钟，球仪按不同记载只在澹怀堂作一对示意。
    x,z=P(1122,637)
    b.fill(x-2,71,z-17,x+2,71,z-15,DARK)
    b.fill(x-1,72,z-17,x+1,76,z-17,'stripped_dark_oak_log')
    b.fill(x-1,74,z-16,x+1,76,z-16,'quartz_block')
    b.set(x,75,z-16,'gold_block')
    b.set(x,73,z-16,'chain')
    b.set(x,72,z-16,'gold_block')
    b.fill(x-2,77,z-17,x+2,77,z-16,'dark_oak_slab')
    b.fill(x-2,84,z+23,x+2,84,z+23,'blue_terracotta')
    b.plaque(x,84,z+24,'淳化軒')
    x,z=P(1109.5,637)
    b.plaque(x,75,z+8,'三友軒')


def _foregate(g):
    """样074-1-1与卷3表一。以众乐亭北缘为准，复原门外独立影壁与丁字甬道。"""
    b=g.b
    x,z=4442,1911+440
    g.ground(1152,851,1197,881)
    # 通宽30.7米、厚2.30至2.58米按61×5格收。基础埋深不能当壁高。
    # 图上影壁前后两线各在端头外折，接续木栅脚边。只作平地收边，不加转墙。
    for d in PAIR:
        b.fill(x-32,68,z+5*d,x+32,68,z+5*d,'andesite')
        b.fill(x+32*d,68,z-5,x+32*d,68,z+5,'andesite')
    b.fill(x-30,69,z-2,x+30,70,z+2,STONE)
    b.fill(x-30,71,z-2,x+30,71,z+2,'polished_andesite')
    b.fill(x-29,72,z-1,x+29,77,z+1,'red_terracotta')
    for i in PAIR:
        b.fill(x+29*i,72,z-1,x+30*i,77,z+1,'bricks')
        b.fill(x-30,77,z+2*i,x+30,77,z+2*i,'polished_andesite_slab[type=top]')
        b.fill(x-31,78,z+2*i,x+31,78,z+2*i,'deepslate_tile_stairs[facing='+('north' if i>0 else 'south')+']')
    b.fill(x-31,78,z-1,x+31,78,z+1,'deepslate_tiles')
    b.fill(x-31,79,z,x+31,79,z,'deepslate_tile_slab')
    # 甬路横段宽与直段相近，交角抹圆。遮去通用土路穿入壁前的尾段。
    t=z-59
    b.fill(x-6,68,2199,x+6,68,t,'smooth_stone')
    b.fill(x-97,68,t-6,x+97,68,t+6,'smooth_stone')
    b.fill(x-6,68,t+7,x+10,68,z-6,'grass_block')
    for d in PAIR:
        for j,w in enumerate((7,7,8,9,11)):
            b.fill(x+6*d,68,t-11+j,x+w*d,68,t-11+j,'smooth_stone')
    def pales(a,c,dx,dz,length):
        # 木栅符号只取止点。沿用既有柱距、木色，地坪边线与影壁两端交圈。
        for k in range(length+1):
            X,Z=a+dx*k,c+dz*k
            b.set(X,68,Z,STONE)
            if k%6==0 or k==length:
                b.fill(X,69,Z,X,72,Z,'stripped_mangrove_log')
                b.set(X,73,Z,'cut_sandstone_slab')
            else:
                b.fill(X,69,Z,X,71,Z,'mangrove_fence')
    for i in PAIR:
        a=x+i*90
        for c in (a-3,a+3):
            b.fill(c,68,2163,c,68,t-7,'andesite')
            b.fill(c,68,t+7,c,68,z+(3 if abs(c-x)>90 else -3),'andesite')
        for d in PAIR:
            b.fill(x+32*i,68,z+3*d,a+3*i*d,68,z+3*d,'andesite')
        pales(a,z,0,-1,z-(t+7))
        pales(a,z,-i,0,59)
        pales(a,t-7,0,-1,t-7-2163)


def _danhuai(g,u):
    """样064-2内檐图与考古表一分开量。台明61×40，月台另占39×26。"""
    b=g.b
    x,z=P(u,786)
    # 五间柱中距10、10、12、10、10。进深8、16、8。檐下通高沿用旧值。
    g.house(u,786,53,33,5,style='palace',roof='juan_xie',base=3,h=11,eaves=4,inside=False)
    for i in PAIR:
        b.fill(x+i*27,69,z-19,x+i*30,70,z+20,STONE)
        b.fill(x+i*27,71,z-19,x+i*30,71,z+20,'smooth_stone')
        b.fill(x-30,69,z+i*17,x+30,70,z+(-19 if i<0 else 20),STONE)
        b.fill(x-30,71,z+i*17,x+30,71,z+(-19 if i<0 else 20),'smooth_stone')
        # 把通用落阶收入台明，后檐明间另设下庭石阶。
        b.fill(x+i*31,69,z+15,x+i*32,69,z+17,STONE)
        b.fill(x+i*31,70,z+15,x+i*31,70,z+17,STONE)
        for k in range(2):
            a=x+i*(31+k)
            b.fill(a,71-k,z+15,a,71-k,z+17,'stone_brick_stairs[facing='+('west' if i>0 else 'east')+']')
    for j in range(3):
        c=z-20-j
        b.fill(x-4,69,c,x+4,71-j,c,'smooth_stone')
        b.fill(x-3,71-j,c,x+3,71-j,c,'stone_brick_stairs[facing=south]')
    _apron(b,x,z+21,19,25,3,(-11,0,11))
    for i in PAIR:
        for j in range(3):
            a=x+i*(20+j)
            b.fill(a,69,z+29,a,71-j,z+37,'smooth_stone')
            b.fill(a,71-j,z+30,a,71-j,z+36,'stone_brick_stairs[facing='+('west' if i>0 else 'east')+']')
    # 第26、29页明确澹怀堂无外廊。把前后退入的槅扇移到实际檐柱线上。
    cols=(-26,-16,-6,6,16,26)
    for j in (-14,13):
        b.fill(x-25,72,z+j,x+25,81,z+j,'air')
    for i in PAIR:
        c=z+16*i
        for L,R in zip(cols,cols[1:]):
            door=L==-6 or (i>0 and L in (-16,6))
            m=(L+R)//2
            for a in range(L+1,R):
                t=x+a
                if door and abs(a-m)<= (3 if not m else 2):
                    b.fill(t,72,c,t,78,c,'air')
                else:
                    b.fill(t,72,c,t,73,c,'mangrove_planks' if door else STONE)
                    b.fill(t,74,c,t,78,c,'mangrove_planks' if (a-L)%3==0 else 'white_stained_glass_pane')
                b.set(t,79,c,'mangrove_fence')
        a=x+26*i
        b.fill(a,72,z-15,a,72,z+15,STONE)
        b.fill(a,73,z-15,a,80,z+15,'white_terracotta')
        for j in (-8,8):
            for k in (6,16,26):
                t=x+i*k
                b.fill(t,72,z+j,t,81,z+j,'red_terracotta')
                b.set(t,72,z+j,'smooth_quartz')
                b.set(t,80,z+j,'cyan_terracotta')
            b.fill(x,81,z+j,a,81,z+j,'stripped_mangrove_log[axis=x]')
        # 梢间从前进双扇板门出入。后进及中进实隔，次间北檐排书格。
        a=x+i*16
        for l,r in ((-15,-9),(-7,7),(9,10),(14,15)):
            b.fill(a,72,z+l,a,80,z+r,'white_terracotta')
            b.fill(a,72,z+l,a,72,z+r,STONE)
        b.fill(a,78,z+11,a,80,z+13,'mangrove_planks')
        for j in (10,14):
            b.fill(a,72,z+j,a,78,z+j,WOOD)
        for k in (7,9,11,13):
            b.fill(x+i*k,72,z-15,x+i*(k+1),76,z-15,'bookshelf')
            b.fill(x+i*k,77,z-15,x+i*(k+1),77,z-15,'dark_oak_slab')
        b.fill(x+i*15,72,z-6,x+i*15,73,z+6,DARK)
        b.fill(x+i*15,74,z-6,x+i*15,74,z+6,'dark_oak_slab')
    _danhuai_chairs(b,x,z)
    # 后内柱间四扇隔扇。地平三面围栏，正面三踏、两侧各一，屏风呈八字。
    b.fill(x-5,72,z-8,x+5,73,z-8,DARK)
    b.fill(x-5,74,z-8,x+5,79,z-8,'white_stained_glass_pane')
    for k in (-3,0,3):
        b.fill(x+k,74,z-8,x+k,79,z-8,WOOD)
    b.fill(x-5,80,z-8,x+5,80,z-8,DARK)
    b.fill(x-5,72,z-7,x+5,72,z+2,DARK)
    b.fill(x-4,73,z-4,x+4,73,z+1,'yellow_carpet')
    for k in range(-4,5):
        j=z-7+max(0,abs(k)-2)
        if abs(k)>2:
            b.fill(x+k,73,j-1,x+k,77,j-1,DARK)
        b.fill(x+k,73,j,x+k,77,j,'red_terracotta' if k%2 else 'chiseled_sandstone')
        b.set(x+k,78,j,'gold_block' if k%2==0 else 'dark_oak_slab')
    b.fill(x-2,73,z-5,x+2,73,z-5,'dark_oak_stairs[facing=north]')
    for i in PAIR:
        a=x+i*5
        b.fill(a,73,z-7,a,73,z+2,'dark_oak_fence')
        b.fill(a,73,z-3,a,73,z-1,'air')
        b.fill(a+i,72,z-3,a+i,72,z-1,'dark_oak_stairs[facing='+('west' if i>0 else 'east')+']')
        b.set(x+i*2,73,z+2,'dark_oak_fence')
    b.fill(x-3,72,z+4,x+3,72,z+15,'red_carpet')
    for k in (-4,0,4):
        b.fill(x+k-1,72,z+3,x+k+1,72,z+3,'dark_oak_stairs[facing=north]')
    # 球仪见卷570，未知原位，分居东西次间，避开后设的梢间隔墙。
    _globes(b,x,72,z)


def _palace(g):
    """58、59 宫门长轴和东西朝房。第四册文件页23—30。"""
    b = g.b
    u = 1174.5
    g.court(1157,768.5,1192,828)
    g.ground(1155,828,1194,851)
    g.paving((u,828),(u,767.5),r=5,mat='smooth_stone')
    g.paving((1157,803),(1192,803),r=3)
    g.paving((1156,789),(1192,789),r=2)
    # 堂后以游廊的实墙收界，北面向水开敞。
    g.fence((1155.25,828),(1156,828),(1156,790),color='red',h=7)
    g.fence((1192.5,828),(1192.5,790.5),color='red',h=7)
    g.fence((1156,828),(1169,828),color='red',h=7)
    g.fence((1180,828),(1192.5,828),color='red',h=7)
    for i in PAIR:
        _palace_wing(b,i,True)
        _palace_wing(b,i,False)
        for v in (793,809,818,824):
            g.tree(u+i*7.5,v,10+(v%3))
    x=4442
    _palace_front(g)
    _foregate(g)
    _palace_partition(b)
    _palace_watch(b)
    g.visit('长春园大宫门',u,850)
    _danhuai(g,u)
    _palace_pavilion(g)
    g.visit('澹怀堂',u,792.5,71)
    _board_bridge(b)
    g.paving((1150.5,769),(1150.5,779),(1156,779))
    # 西侧出入通道与木桥南端相接
    g.entry(1156,779,11,'w')
    # 西北板桥通院的旧西门与纵廊相交。门屋山面在廊内侧开侧口，
    # 廊下南北行人不用退到庭院去绕过这两面山墙。
    for z in (1959,1969):
        b.fill(4369,70,z,4370,73,z,'air')
        b.fill(4369,74,z,4370,74,z,'dark_oak_log[axis=x]')


def _pailou(b,x,z,along_x=True):
    """含经堂南广场三面牌楼。图2-2B-54柱窝，样021-23台边。屋盖参照卷3第31页推拟。"""
    def put(u,y,v,m):
        a,c=(x+u,z+v) if along_x else (x+v,z+u)
        b.set(a,y,c,m)
    def rail(l,r,y,v,m):
        for q in range(l,r+1):
            put(q,y,v,m)
    def post(u,v,lo,hi,m):
        for y in range(lo,hi+1):
            put(u,y,v,m)
    beam='dark_oak_log[axis='+('x' if along_x else 'z')+']'
    tie='dark_oak_log[axis='+('z' if along_x else 'x')+']'
    # 发掘图外圈约 44 × 13 格，内圈 38 × 7。三处雨道平过，不在中间砌台阶。
    for q in range(-22,23):
        for v in range(-6,7):
            rim=abs(q)==22 or abs(v)==6
            edge=abs(q)<=19 and abs(v)<=3
            put(q,68,v,STONE if rim else ('smooth_stone' if edge else PAVING))
            # 石地内不留原地野草。中线与矮墙相接，保留墙身。
            if v:
                put(q,69,v,'air')
    # 两面斜撑落在石脚上，在与柱交会前逐级搭接。4 柱开 3 间。
    for u in (-15,-5,5,15):
        for v in (-1,0,1):
            rail(u-1,u+1,69,v,'polished_diorite')
            put(u,70,v,'chiseled_quartz_block' if v else 'quartz_pillar')
        put(u,71,0,'smooth_stone')
        post(u,0,72,80 if abs(u)==5 else 78,WOOD)
        for i in PAIR:
            put(u,69,6*i,'polished_diorite')
            put(u,70,6*i,'smooth_stone_slab')
            for n in range(6):
                v=i*(5-n)
                y=69+round(n*1.8)
                step=69+round((n+1)*1.8)
                if n<5:
                    post(u,v,y,step,WOOD)
                else:
                    put(u,78,v,WOOD)
            for j in range(1,4):
                put(u,76 if abs(u)==15 else 78,i*j,tie)
    # 每间额枋上下两道。中楼高，两梢低。只以色带表现枋心，无据的额名不填。
    for u,h in ((-10,76),(10,76),(0,78)):
        for d in range(-4,5):
            a=u+d
            put(a,h-1,0,beam)
            put(a,h,0,'warped_planks')
            put(a,h+1,0,'blue_terracotta' if abs(d)<4 else WOOD)
            put(a,h+2,0,beam)
            for i in PAIR:
                if abs(d)==3:
                    put(a,h+1,i,'chiseled_sandstone')
                if abs(d)<3:
                    put(a,h,i,'mangrove_slab[type=top]')
                if abs(d) in (0,3):
                    put(a,h+2,i,'dark_prismarine')
                    put(a,h+2,2*i,'dark_oak_slab[type=top]')
        for a in (u-5,u+5):
            for v in range(-3,4):
                put(a,h+2,v,tie)
    # 小檐居柱顶两面，三主楼的脊端内收。卷3复原图只能见出挑与错级，
    # 并非原作断面，不另计上层或加匾。
    for u in (-15,-5,5,15):
        h=77 if abs(u)==15 else 79
        for i in PAIR:
            for d in range(-2,3):
                for v in range(2,5):
                    y=h+int(v==2)+int(abs(d)==2 and v==4)
                    put(u+d,y-1,i*v,'dark_oak_slab[type=top]')
                    put(u+d,y,i*v,'dark_prismarine')
            put(u,h-1,2*i,tie)
            put(u,h-1,3*i,tie)
    for u,h in ((-10,79),(10,79),(0,81)):
        for d in range(-6,7):
            for v in range(-3,4):
                # 下半部四坡相交，山面在脊端收直。
                f=max(abs(v),abs(d)-3)
                y=h+(3-f)//2
                corner=abs(d)==6 and abs(v)>=2
                ridge=abs(v)==0 and abs(d)<=4
                diagonal=abs(d)>=4 and abs(d)-3==abs(v)
                if corner:y+=1
                if abs(d) in (0,3,5) and abs(v)<=2 and y>h:
                    put(u+d,h-1,v,tie)
                put(u+d,y-1,v,'dark_prismarine' if f<3 or corner else 'dark_oak_slab[type=top]')
                put(u+d,y,v,'prismarine_bricks' if diagonal else 'dark_prismarine')
                if ridge:
                    put(u+d,y+1,v,'prismarine_bricks' if abs(d)==4 else 'dark_prismarine_slab')


def _hj_camp_paving(b,x,z,round_field):
    """卷4图2-2B-54北两区各有一方一圆。卷3图11、卷5图41为花砖实景。"""
    # 圆场直径12.5米。复原瓣砖的转折和环带，不在四周添设毡帐。
    if round_field:
        for i in range(-12,13):
            for j in range(-12,13):
                r=hypot(i,j)
                if r>12.5:
                    continue
                if r>11.5:
                    m=STONE
                elif r>8.75:
                    # 八处径向浅砖分隔，取遗址图所绘外环。
                    radial=min(abs(i),abs(j),abs(abs(i)-abs(j))*.707)
                    m='smooth_stone' if radial<1 else PAVING
                else:
                    # 图上中圈可读出 3、2、3、2、3 个浅色单元。交错半个花距，
                    # 表示花心与内缘，不假定每块原砖有一米。
                    m='polished_granite' if (i-j)%5 else STONE
                    for a in range(-2,3):
                        u=abs(i-round(2.5*a))
                        if u>1:
                            continue
                        other=(-5,0,5) if not a%2 else (-2,2)
                        if any(abs(j-v0)<=1 for v0 in other):
                            m='smooth_stone' if u==0 or j in other else 'andesite'
                            break
                b.set(x+i,68,z+j,m)
    else:
        # 13.9米见方。原图四角的灰砖基础属地面遗迹，不作凸起支墩。
        for i in range(-14,14):
            for j in range(-14,14):
                a,c=abs(i+.5),abs(j+.5)
                if max(a,c)>12.5:
                    m=STONE
                elif 6<a<12 and 6<c<12:
                    m='stone_bricks' if 7<a<11 and 7<c<11 else PAVING
                else:
                    m='andesite' if (i+j)%4 else PAVING
                b.set(x+i,68,z+j,m)


def _hj_lotus(b,x,z):
    """图2-2B-54月台左右各一带莲花铺地。以浅石留瓣，棕红分隔，花数推拟。"""
    for i in range(-12,13):
        for j in range(-5,6):
            # 小取样能读出瓣、心与菱格，无法据照片直接数整片花。
            # 图11的花芯外有六瓣，尖端朝左右，隔以暗砖。此处按八格一组示意。
            a,c=abs((i+4)%8-4),abs(j)
            if abs(i)==12 or c==5:
                m=STONE
            elif not (a or c):
                m='polished_granite'
            elif (a,c) in ((2,0),(2,2)):
                m=PAVING
            elif (a,c) in ((1,0),(3,0),(1,1),(1,2),(2,3),(3,2)):
                m='smooth_stone'
            elif a+c<3:
                m='diorite'
            elif a+c>6 or a==4 or c==4:
                m=STONE
            else:
                m='terracotta'
            b.set(x+i,68,z+j,m)


def _forecourt(b,x,z):
    """图2-2B-54，比例尺约180像素合20米。三座牌楼中心约在(513,2043)、(1296,2043)、(906,2246)。"""
    # 广场轴宽按两侧牌楼础心及内墙复量。十字雨道路心以旧宫门轴和东、西牌楼中心交会。
    b.fill(x-86,68,1577,x+86,68,1684,'grass_block')
    b.fill(x-86,69,1577,x+86,69,1684,'air')
    b.fill(x-5,68,1592,x+5,68,1691,'smooth_stone')
    b.fill(x-94,68,z-5,x+94,68,z+5,'smooth_stone')
    b.fill(x-94,69,z-5,x+94,69,z+5,'air')
    # 接现成西路、东路。西侧墙外折回旧路，东口续到南北向石路。
    b.fill(4135,68,1628,4141,68,1641,PAVING)
    b.fill(4135,69,1628,4141,69,1641,'air')
    b.fill(4326,68,1637,4329,68,1641,PAVING)
    b.fill(4326,69,1637,4329,69,1641,'air')
    for i in PAIR:
        b.fill(x+5*i,68,1595,x+5*i,68,1684,PAVING)
        b.fill(x+6*i,68,z-5,x+85*i,68,z-5,PAVING)
        b.fill(x+6*i,68,z+5,x+85*i,68,z+5,PAVING)
        a=x+86*i
        # 卷570页116矮墙。两侧墙北端收在内宫墙外角。
        wall(b,a,69,1572,a,z-15,height=4,color='red')
        wall(b,a,69,z+15,a,1684,height=4,color='red')
        wall(b,a,69,1684,x+15*i,1684,height=4,color='red')
        wall(b,a,69,1572,a-2*i,1572,height=4,color='red')
        # 北面内圆外方。实图上两块北区各宽约 59 格，分区之间尚有窄草缝。
        for c in (1616,1662):
            for j in range(14,74):
                for k in range(-13,14):
                    frame=j in (14,73) or abs(k)==13
                    b.set(x+i*j,68,c+k,STONE if frame else 'andesite')
        _hj_camp_paving(b,x+i*28,1616,True)
        _hj_camp_paving(b,x+i*59+(1 if i>0 else 0),1616,False)
        # 书卷线与莲花带分开。卷头在两图像中不能对位到每一块砖。
        for n in (16,44,46,71):
            a=x+n*i
            b.fill(a,68,1602,a,68,1603,STONE)
            b.set(a,68,1602,'chiseled_stone_bricks')
        b.fill(x+i*17,68,1602,x+i*43,68,1602,PAVING)
        b.fill(x+i*47,68,1602,x+i*70,68,1602,PAVING)
        _hj_lotus(b,x+43*i,1592)
        # 院北两翼沿弧线回到垂花门外，折带留出上岸的斜踏道。
        for n in range(24,86):
            a=x+i*n
            t=(n-24)/62
            c=1579+round(28*t**3)
            b.fill(a,68,1577,a,68,c,STONE)
            b.fill(a,69,1577,a,69,c,PAVING)
            b.set(a,69,c,'smooth_stone')
            if 60<=n<=74:
                b.fill(a,68,c+1,a,68,c+7,PAVING)
                b.set(a,69,c,'stone_brick_stairs[facing=north]')
                if n in (60,74):
                    b.fill(a,68,c,a,68,c+7,'smooth_stone')
        # 南区仅保留发掘图可见的局部。西边大方内见圆线，旁有八出小花。
        # 东边仅见残块与方框，不照西区补全对称图案。
        for u in range(15,73):
            for v in range(-12,13):
                p,q=x+i*u,1662+v
                if i<0:
                    d=hypot(u-57,v)
                    if max(abs(u-57),abs(v))==11 or 9.5<d<=10.75:
                        b.set(p,68,q,PAVING)
                    elif d<=9 and abs(u-57)+abs(v) in (8,9):
                        b.set(p,68,q,STONE)
                    a=u-26
                    r=hypot(a,v)
                    if r<=6.1+1.1*cos(8*atan2(v,a)):
                        if r<1.5:
                            tile='smooth_stone'
                        elif r<2.6:
                            tile='polished_granite'
                        elif r<=4.9+1.2*cos(8*atan2(v,a)):
                            tile='diorite' if min(abs(a),abs(v),abs(abs(a)-abs(v))) else 'polished_granite'
                        else:
                            tile=PAVING
                        b.set(p,68,q,tile)
                elif 22<=u<=35 and 0<=v<=7 and (u+v)%5 in (1,2):
                    b.set(p,68,q,PAVING if u%2 else STONE)
                elif 47<=u<=55 and -8<=v<0 and (u in (47,55) or v in (-8,-1)):
                    b.set(p,68,q,PAVING)
    _pailou(b,x-86,z,False)
    _pailou(b,x+86,z,False)
    _pailou(b,x,1684)


def _hj_gate_returns(b):
    """样021-23后檐横廊与配殿南段。档见柱列，墙高、坡面、接台阶数推拟。"""
    x=4232
    # 后廊、门身、前廊进深按图10的25、54、20分作4、9、3。
    # 槛墙随内柱齐移，明次间原有三路门净宽不变。
    for a in range(x-19,x+20):
        for y in range(73,82):
            b.set(a,y,1568,b.get(a,y,1566) or 'air')
            b.set(a,y,1566,'air')
        if abs(a-x)==19:
            b.fill(a,73,1567,a,80,1567,'air')
    for i in PAIR:
        def at(d):
            return x+d*i

        # 南侧梢间窗在前廊内，明间与次间额下用短木承托，不增题匾。
        for z in (1568,1577):
            for y in (74,78):
                b.fill(at(13),y,z,at(18),y,z,'stripped_mangrove_log[axis=x]')
            for d in (14,17):
                b.fill(at(d),75,z,at(d),77,z,'mangrove_fence')
            for d in (4,5,11):
                for s in PAIR:
                    # 额枋向前后各出一头，在收扇上方。
                    b.set(at(d),79,z+s,'stripped_dark_oak_log[axis=z]')
        # 侧廊内排。末四跨与配殿南山前柱相接，两侧旧廊宽度不改。
        for d in range(38,45):
            for y in range(70,75):
                piece=b.get(at(d),y,1558) or 'air'
                for z in (1556,1560):
                    b.set(at(d),y,z,piece)
                b.set(at(d),y,1558,b.get(at(d),y,1557) or 'air')

        # 原墙横抵宫门中段。中路部分收至后金柱，向外与垂花门旧墙短折相接。
        b.fill(at(20),69,1569,at(43),77,1574,'air')
        b.fill(at(41),75,1575,at(43),75,1575,'air')
        b.fill(at(44),69,1569,at(44),74,1571,'red_terracotta')
        b.fill(at(44),69,1569,at(44),69,1572,STONE)
        b.fill(at(44),75,1569,at(44),75,1571,'dark_prismarine')
        b.fill(at(44),76,1569,at(44),76,1571,'dark_prismarine_slab')
        # 月台外包两山仍露在廊墙以南。
        b.fill(at(21),69,1569,at(23),71,1574,'smooth_stone')
        # 廊心不设柱。内院一面开敞，朝前广场一面有墙。各横廊四道中缝。
        for d in range(20,45):
            a=at(d)
            under=76 if d<=25 else 74
            if d==26:
                under=75
            b.fill(a,69,1568,a,under-1,1568,'white_terracotta')
            b.set(a,69,1568,STONE)
            if d<=37:
                b.fill(a,69,1564,a,69,1567,STONE)
                for z in (1564,1568):
                    b.set(a,under,z,'dark_oak_log[axis=x]')
                    b.set(a,under-1,z,'dark_prismarine')
            if d<=40:
                # 一端低接转角，一端沿阶抬至门台。檐口下保留走道。
                for j in range(-3,4):
                    h=under+1+(3-abs(j))//2
                    b.fill(a,under+1,1566+j,a,h,1566+j,'dark_prismarine')
                    if abs(j)%2:
                        b.set(a,h,1566+j,'dark_prismarine_slab')
                b.set(a,under+3,1566,'prismarine_bricks')
        # 转角留通道，原纵廊南檐收至新墙。
        b.fill(at(38),70,1565,at(38),73,1567,'air')
        b.fill(at(38),74,1568,at(44),74,1568,'dark_oak_log[axis=x]')
        b.fill(at(41),75,1569,at(44),75,1569,'dark_prismarine_slab')
        for d in (24,23,22):
            a=at(d)
            h=70+(24-d)
            if h>70:
                b.fill(a,70,1564,a,h-1,1567,STONE)
            b.fill(a,h,1565,a,h,1567,'stone_brick_stairs[facing='+('west' if i>0 else 'east')+']')
            b.set(a,h,1564,'smooth_stone')
        b.fill(at(21),70,1564,at(21),72,1567,'smooth_stone')
        for d in (34,30,26,22):
            a=at(d)
            head=74 if d>=30 else (75 if d==26 else 76)
            foot=73 if d==22 else 70
            b.set(a,foot,1564,'smooth_stone')
            b.fill(a,foot+1,1564,a,head-2,1564,WOOD)
            b.set(a,head-1,1564,'dark_prismarine')
            b.fill(a,head,1564,a,head,1568,'dark_oak_log[axis=z]')
            b.set(a,head,1563,'dark_oak_stairs[facing=south,half=top]')
            if d!=22:
                b.set(a,head-1,1565,'dark_oak_stairs[facing=north,half=top]')
                b.set(a,head-1,1567,'dark_oak_stairs[facing=south,half=top]')
        b.set(at(30),73,1566,'lantern[hanging=true]')


def _hj_gate_detail(b):
    """五楹三路。旧台明与三阶不动。收扇、门钉、灯位均推拟，不将别处宫门额移到这里。"""
    _hj_gate_returns(b)
    # 中门净七格，两侧各五格。两排旧檐柱与门框间留出横向通道。
    for i in PAIR:
        a=4232+i*8
        for z in (1568,1577):
            for s in PAIR:
                b.fill(a+3*s,73,z,a+3*s,79,z,WOOD)
            b.fill(a-2,79,z,a+2,79,z,'stripped_dark_oak_log[axis=x]')
            b.fill(4229,79,z,4235,79,z,'stripped_dark_oak_log[axis=x]')
            b.fill(4232+i*4,73,z,4232+i*4,79,z,WOOD)
        # 门扇沿进深收起，角上留金色小点。两端槛窗保留旧木裙。
        for off in (4,5,11):
            x=4232+i*off
            length=3 if off==4 else 2
            b.fill(x,73,1577-length,x,78,1576,'mangrove_planks')
            for y in (74,77):
                b.set(x,y,1575,'chiseled_sandstone')
        for off in (5,12,19):
            x=4232+i*off
            b.set(x,79,1581,'dark_oak_stairs[half=top,facing=north]')
            b.set(x,79,1563,'dark_oak_stairs[half=top,facing=south]')
        for x in (4232+i*8,4232+i*15):
            b.set(x,79,1579,'dark_oak_log[axis=z]')
            b.set(x,80,1579,'dark_oak_log[axis=z]')
            b.set(x,81,1579,'dark_oak_log[axis=z]')
            b.set(x,78,1579,'lantern[hanging=true]')
        # 两侧月台边缘。保留旧步口和狮座，用低边与柱头收住转角。
        x=4232+23*i
        for z in range(1582,1594):
            if z in (1582,1587,1593):
                b.set(x,72,z,'polished_diorite')
                b.set(x,73,z,'polished_diorite_slab')
            else:
                b.set(x,72,z,'diorite_wall')
        for off in range(13,23):
            x=4232+off*i
            b.set(x,72,1593,'polished_diorite' if off in (13,18) else 'diorite_wall')
            if off in (13,18):
                b.set(x,73,1593,'polished_diorite_slab')
        # 与角楼搭接的垂花门，接至弧形翼台。柱脚以北不碰楼房。
        x=4232+62*i
        b.fill(x-1,69,1576,x+1,69,1576,PAVING)
        for z in (1577,1578,1579):
            b.fill(x-1,69,z,x+1,69,z,'smooth_stone')
        for t in PAIR:
            a=x+3*t
            b.set(a,72,1575,'cut_sandstone_slab[type=top]')
            b.set(a,73,1575,'chiseled_sandstone')
            b.fill(a,74,1575,a,75,1575,WOOD)
            b.set(a,76,1575,'dark_prismarine')
            b.set(a-t,75,1575,'dark_oak_stairs[half=top,facing='+('west' if t<0 else 'east')+']')
        b.fill(x-2,76,1575,x+2,76,1575,'dark_oak_log[axis=x]')


def _veranda(b,x,z,rx,rz,y,tile='yellow'):
    """重檐下檐及一周外柱，y 是廊下行走层。"""
    mat = {'yellow':'cut_sandstone','green':'dark_prismarine','gray':'deepslate_tiles'}[tile]
    slab = 'deepslate_tile_slab' if tile=='gray' else mat+'_slab'
    cols=(5,13,22,30) if rx==30 else (4,rx)
    rows=(4,rz)
    for i in range(-rx-3,rx+4):
        for j in range(-rz-3,rz+4):
            k = max(abs(i)-rx,abs(j)-rz)
            if k < -1:
                continue
            a,c = x+i,z+j
            h = y+8+(3-k)//2+int(abs(i)>rx+1 and abs(j)>rz+1)
            b.set(a,h,c,mat)
            b.set(a,h-1,c,'dark_prismarine' if k==0 else slab+'[type=top]')
            if k==0:
                b.set(a,y+7,c,WOOD)
                if (abs(i)==rx and abs(j) in rows) or (abs(j)==rz and abs(i) in cols):
                    b.fill(a,y,c,a,y+6,c,'red_terracotta')
                    b.set(a,y,c,WHITE)
                    b.set(a,y+6,c,'warped_planks')
                    if rx==30:
                        b.fill(a,y+10,c,a,y+12,c,WOOD)


def _play_frame(b,x,cols,rows,h):
    """两卷各自落柱，中间两列相接或共用一排。柱间挂落仅在开间上部。"""
    e=71+h-1
    for a in cols:
        b.fill(x+a,e-1,rows[0],x+a,e-1,rows[-1],'dark_oak_log[axis=z]')
    for z in rows:
        b.fill(x-17,e-1,z,x+17,e-1,z,'stripped_mangrove_log[axis=x]')
        b.fill(x-17,e-2,z,x+17,e-2,z,'dark_prismarine')
        for a in cols:
            b.set(x+a,71,z,'polished_andesite')
            b.fill(x+a,72,z,x+a,e-1,z,WOOD)
            for t in PAIR:
                if abs(a+t)<17:
                    b.set(x+a+t,e-3,z,'dark_oak_stairs[half=top,facing='+('west' if t>0 else 'east')+']')
                    b.set(x+a+t,e-2,z,'cyan_terracotta')
    for i in PAIR:
        for z in range(rows[0],rows[-1]+1):
            if z in rows:continue
            # 山面封到前、后进之间。檐廊端通向外檐。
            if rows[0]+1<z<rows[-1]-1:
                b.set(x+i*17,71,z,STONE)
                b.fill(x+i*17,72,z,x+i*17,e-2,z,'white_terracotta')


def _play_panel(b,x,z,L,R,door=0):
    """落地隔扇开口或槛窗，门扇朝侧面收。窗心与下裙属推定。"""
    c=(L+R)//2
    for j in range(L+1,R):
        a=x+j
        if door and abs(j-c)<=door:continue
        if door:
            b.fill(a,71,z,a,75,z,DARK)
            b.fill(a,72,z,a,74,z,'spruce_trapdoor[open=true,facing=north]')
        else:
            b.fill(a,71,z,a,72,z,'spruce_planks')
            b.fill(a,73,z,a,74,z,'white_stained_glass_pane' if j!=c else 'dark_oak_log')
            b.set(a,75,z,'dark_oak_slab[type=top]')
    if door:
        b.fill(x+c-door,75,z,x+c+door,75,z,'dark_oak_log[axis=x]')


def _actors(g,x,z):
    """图10贴样前后各一丈四尺，廊各五尺。以舞台后沿为北檐轴。"""
    b=g.b
    # 中路长廊旧横穿本院月台。只收回两纵廊内侧的一段，端头仍接各自的檐柱。
    b.fill(x-19,69,z+35,x+17,77,z+41,'air')
    for c in (z+16,z+28):
        hall(b,x,69,c,35,13,bays=5,roof='juan',style='study',h=9,
             base=2,overhang=2,interior=False)
    # 北卷屋檐贴戏楼后墙，不穿入二层梯口。两卷各九格进深，外廊各三格。
    b.fill(x-12,79,z+8,x+12,85,z+10,'air')
    b.fill(x-17,71,z+10,x+17,78,z+34,'air')
    b.fill(x-17,70,z+10,x+17,70,z+34,'spruce_planks')
    cols=(-17,-10,-4,4,10,17)
    _play_frame(b,x,cols,(z+10,z+13,z+22,z+31,z+34),9)
    for L,R in zip(cols,cols[1:]):
        _play_panel(b,x,z+13,L,R,1 if abs(L+R)==14 else 0)
        _play_panel(b,x,z+31,L,R,2 if L<0<R else 0)
    # 台后出入用次间。中间隔扇前留下地井的梯头，南侧中央不塞物。
    for i in PAIR:
        for n in (15,24):
            a=x+i*14
            for j in (0,4):
                b.set(a,71,z+n+j,'dark_oak_planks')
                b.fill(a+i,71,z+n+j,a+2*i,71,z+n+j,'barrel[facing=up]')
            b.fill(a,72,z+n,a,72,z+n+4,'dark_oak_slab[type=top]')
            b.set(a-i*2,71,z+n+2,'dark_oak_stairs[facing='+('west' if i>0 else 'east')+']')
            b.fill(a+i,72,z+n+1,a+i,74,z+n+3,'dark_oak_planks')
            b.set(a+i,73,z+n+2,'light_gray_stained_glass')
            for j in (0,4):
                b.fill(a+i,72,z+n+j,a+i,75,z+n+j,'stripped_dark_oak_log')
            b.fill(a+i,75,z+n+1,a+i,75,z+n+3,'dark_oak_log[axis=z]')
            b.set(a+i,75,z+n+2,'shroomlight')
        for k in (5,9):
            b.fill(x+i*k,71,z+28,x+i*k,74,z+28,'dark_oak_fence')
        b.fill(x+i*5,75,z+28,x+i*9,75,z+28,'dark_oak_log[axis=x]')
        for v in (16,25):
            b.fill(x+i*4,78,z+v,x+i*10,78,z+v,'dark_oak_log[axis=x]')
            b.set(x+i*7,77,z+v,'lantern[hanging=true]')
    # 遗址图扮戏房与南侧穿堂之间有月台。南口留一级差，两侧接院面。
    b.fill(x-10,69,z+35,x+10,70,z+43,STONE)
    b.fill(x-9,70,z+35,x+9,70,z+43,PAVING)
    b.fill(x-3,69,z+44,x+3,69,z+45,STONE)
    b.fill(x-3,70,z+44,x+3,70,z+44,'stone_brick_stairs[facing=north]')
    for i in PAIR:
        b.fill(x+11*i,69,z+37,x+11*i,69,z+41,STONE)
        for j in (0,1):
            b.fill(x+(11+j)*i,70-j,z+38,x+(11+j)*i,70-j,z+40,
                   'stone_brick_stairs[facing='+('west' if i>0 else 'east')+']')
        for j in (37,41):
            b.fill(x+i*11,70,z+j,x+i*11,70,z+j,PAVING)
            b.fill(x+i*12,69,z+j,x+i*12,69,z+j,PAVING)


def _play_audience(g,x,front):
    """神心妙达。卷4图2-2B-54前檐柱心至台口约十六格，前后两卷共二十六格。"""
    b=g.b
    # 从前廊檐柱往北依次为三格廊、十格前进、三格后廊、十格后接。
    back,joint,rear,door=front-26,front-16,front-13,front-3
    for c,d in ((back+5,11),(joint+8,17)):
        hall(b,x,69,c,35,d,bays=5,roof='juan',style='study',tile='green',
             h=8,base=2,overhang=2,interior=False)
    b.fill(x-17,71,back,x+17,77,front,'air')
    b.fill(x-17,70,back,x+17,70,front,'spruce_planks')
    cols=(-17,-11,-4,4,11,17)
    _play_frame(b,x,cols,(back,joint,rear,door,front),8)
    for L,R in zip(cols,cols[1:]):
        _play_panel(b,x,back,L,R,2 if L<0<R else 0)
        _play_panel(b,x,joint,L,R,1 if abs(L+R)==15 else 0)
        if abs(L+R)>20:
            _play_panel(b,x,door,L,R)
    # 双卷之间和前廊两端留口。次间门与宝座屏错位，不从座后穿行。
    seat=front-8
    for i in PAIR:
        b.fill(x+17*i,71,back+1,x+17*i,75,back+1,'white_terracotta')
        b.fill(x+17*i,71,joint+1,x+17*i,75,rear-1,'air')
        b.fill(x+17*i,71,door+1,x+17*i,75,front-1,'air')
        for k in (6,9):
            a=x+i*k
            b.set(a,71,seat,'dark_oak_stairs[facing=north]')
            b.set(a,71,seat+2,'dark_oak_fence')
        b.fill(x+i*6,72,seat+2,x+i*9,72,seat+2,'dark_oak_slab[type=top]')
        for v in (back+4,rear+2,front-2):
            a=x+i*(8 if v==back+4 else 11)
            if v==back+4:b.fill(x+i*4,77,v,x+i*11,77,v,'dark_oak_log[axis=x]')
            else:b.set(a,77,v,DARK)
            b.set(a,76,v,'lantern[hanging=true]')
    # 据《昔日的夏宫圆明园》有宝座。位置、牙边和座屏配色只取示意。
    b.fill(x-3,71,seat-3,x+3,71,seat,'dark_oak_planks')
    b.fill(x-2,71,seat+1,x+2,71,seat+1,'dark_oak_stairs[facing=north]')
    b.fill(x-2,72,seat-3,x+2,74,seat-3,'dark_oak_planks')
    for a in (-2,0,2):
        b.set(x+a,73,seat-3,'yellow_terracotta')
        b.set(x+a,74,seat-3,'chiseled_sandstone' if a==0 else 'dark_oak_slab')
    b.fill(x-1,72,seat-2,x+1,72,seat-2,'dark_oak_stairs[facing=north]')
    for a in (-2,2):
        b.set(x+a,72,seat-2,'dark_oak_planks')
        b.set(x+a,72,seat-1,'dark_oak_slab')
    b.fill(x-1,72,seat-1,x+1,72,seat,'yellow_carpet')
    # 廊端原有开口，廊地低于殿地一格。西面还有一格窄散水，垫平后安踏步。
    for line in (joint,door):
        b.fill(x-19,69,line+1,x-19,69,line+2,'stone_bricks')
        b.fill(x-18,70,line+1,x-18,70,line+2,'stone_brick_stairs[facing=east]')
        b.fill(x+18,70,line+1,x+18,70,line+2,'stone_brick_stairs[facing=west]')
    # 贴样殿北另有横廊，移殿后退开六格。中央柱间以两面窄阶承接后门和北院，阶位属推拟。
    for dz,face in ((-10,'south'),(-6,'north')):
        b.fill(x-1,69,back+dz,x+1,69,back+dz,f'stone_brick_stairs[facing={face}]')
    # 图上六处点迹横列，恰与殿柱对缝。只以平地异色石保留间距，不添柱或棚。
    for a in cols:b.set(x+a,68,front+11,'polished_deepslate')
    # 买卖街外侧排级仍留原处。沿东廊向南，靠近台口的开间下到院面。
    b.fill(x+17,69,front+12,x+17,69,front+14,'stone_brick_stairs[facing=east]')
    # 西廊内沿和既有的外侧短阶对位。走廊不穿过看戏殿。
    b.fill(x-19,69,front+4,x-19,69,front+6,'stone_brick_stairs[facing=west]')


def _theatre(g):
    """嘉庆十九年改建。南为扮戏房，北为前后两卷的看戏殿。"""
    b = g.b
    u = 1138
    x,z = P(u,636.5)
    _actors(g,x,z)
    g.house(u,636.5,23,21,3,level=2,tile='green',style='palace',base=2,h=8,inside=False)
    # 仅利用木构的外檐、台基和梁架，另开三面台口和后场。
    for f,title in ((71,'樂奏均天'),(79,'閬苑仙音')):
        b.fill(x-11,f,z-11,x+11,f+5,z+9,'air')
        b.fill(x-11,f-1,z-10,x+11,f-1,z+10,'spruce_planks')
        # 中心藻井下的方格、角花和台口横枋
        for j in range(-9,5):
            for k in range(-10,11):
                r = max(abs(k),abs(j+2))
                mat = {0:'shroomlight',1:'chiseled_sandstone',3:'warped_planks',
                       5:'yellow_terracotta',6:'dark_prismarine'}.get(r,DARK)
                b.set(x+k,f+6,z+j,mat)
        for i in PAIR:
            b.fill(x+11*i,f+5,z-10,x+11*i,f+5,z+10,'dark_prismarine')
            b.fill(x+11*i,f+6,z-10,x+11*i,f+6,z+10,WOOD)
            b.fill(x+11*i,f,z+5,x+11*i,f+5,z+10,'red_terracotta')
            for j in (-10,0,5):
                b.fill(x+11*i,f,z+j,x+11*i,f+5,z+j,WOOD)
                b.set(x+i*11,f+4,z+j,'chiseled_sandstone')
            b.fill(x+5*i,f,z+5,x+5*i,f+5,z+5,WOOD)
            b.fill(x+9*i,f,z+5,x+9*i,f+5,z+5,WOOD)
            b.fill(x+6*i,f+4,z+5,x+8*i,f+5,z+5,'red_wool')
            b.set(x+7*i,f+4,z+5,'yellow_wool')
            if f==79:
                b.fill(x+11*i,f,z-9,x+11*i,f,z+4,'mangrove_fence')
                b.fill(x+10*i,f,z-10,x+6*i,f,z-10,'mangrove_fence')
            b.fill(x+9*i,f+4,z-10,x+9*i,f+5,z-10,'dark_prismarine')
            b.set(x+9*i,f+3,z-10,'lantern[hanging=true]')
        b.fill(x-4,f,z+5,x+4,f+5,z+5,'red_terracotta')
        b.fill(x-3,f+1,z+5,x+3,f+4,z+5,'yellow_terracotta')
        b.fill(x-5,f,z-6,x+5,f,z+3,'red_carpet')
        b.fill(x-11,f+5,z-10,x+11,f+5,z-10,'dark_prismarine')
        b.fill(x-11,f+6,z-10,x+11,f+6,z-10,WOOD)
        b.fill(x-3,f+5,z-10,x+3,f+5,z-10,'blue_terracotta')
        b.plaque(x,f+5,z-11,title,facing='north')
    # 转后台后沿东西向上楼，台口无梯井。旧地井按考古尺寸围砌。
    for j in range(8):
        a = x-4+j
        b.fill(a,71+j,z+7,a,74+j,z+8,'air')
        b.fill(a,71+j,z+7,a,71+j,z+8,'spruce_stairs[facing=east]')
        if j:
            b.fill(a,70+j,z+7,a,70+j,z+8,'spruce_planks')
    # 6.1 × 6.4 × 2.47 米。十二格净宽，相对二十三格台面向西偏半格。
    b.fill(x-6,65,z-6,x+5,69,z+6,'air')
    b.fill(x+6,65,z-6,x+6,69,z+6,STONE)
    b.fill(x-6,64,z-6,x+6,64,z+6,STONE)
    for i in PAIR:
        b.fill(x+i*7,64,z-7,x+i*7,69,z+7,STONE)
        b.fill(x-7,64,z+i*7,x+7,69,z+i*7,STONE)
    # 撤去通用戏台屋后向下的踏步，补成后台、扮戏房共用一平。
    b.fill(x-4,70,z+11,x+4,70,z+13,'spruce_planks')
    # 图10贴样与遗址图均不见台前正中条阶，不沿用殿堂模板的迎面踏跺。
    b.fill(x-4,69,z-13,x+4,70,z-12,'air')
    # 贴样在台面四角画短斜线。遗迹外缘仍为矩形，只转译为抹角短梁。
    for h in (71,79):
        for i in PAIR:
            for sign in PAIR:
                for j in range(4):
                    a=x+i*(11-j)
                    v=z+sign*(7+j)
                    b.fill(a,h+5,v,a-i,h+5,v,'stripped_mangrove_log[axis=x]')
                    b.set(a,h+6,v,DARK)
            # 后墙封住楼上，台上只在两次间开口到扮戏房北廊。
            b.fill(x+i*10,h,z+10,x+i*11,h+5,z+10,WOOD)
            b.fill(x+i*4,h,z+5,x+i*4,h+5,z+5,WOOD)
            b.fill(x+i*5,h,z+5,x+i*6,h+3,z+5,'air')
            b.fill(x+i*5,h+4,z+5,x+i*8,h+4,z+5,'red_wool')
            b.fill(x+i*5,h+5,z+5,x+i*8,h+5,z+5,'dark_oak_log[axis=x]')
        b.fill(x-4,h,z+10,x+4,h+5,z+10,'red_terracotta')
    b.fill(x-9,79,z+10,x+9,84,z+10,'red_terracotta')
    b.fill(x-5,79,z-10,x+5,79,z-10,'mangrove_fence')
    for k in (6,9):
        b.fill(x-4,79,z+k,x+3,79,z+k,'dark_oak_fence')
    b.fill(x-5,79,z+6,x-5,79,z+9,'dark_oak_fence')
    for i in PAIR:
        b.fill(x+i*5,71,z+10,x+i*9,74,z+10,'air')
        b.fill(x+i*5,75,z+10,x+i*9,75,z+10,'dark_oak_log[axis=x]')
    _play_audience(g,x,z-10-16)
    _stage_passage(b,x,z)
    _actors_north_feet192(b,x,z)
    g.visit('乐奏均天戏台',u,630,70)
    g.visit('阆苑仙音',u,634.5,78)


def _actors_north_feet192(b,x,z):
    """样021-23 贴样，扮戏房北檐两侧次梢间柱。依同列石础收台后木柱。"""
    # 台后墙和西回梯栏已落定。栏末抵柱础，留住北邻扶栏和次间开口。
    for side in PAIR:
        b.set(x+10*side,71,z+10,PAVING)


def _stage_passage(b,x,z):
    """表二的石室不改。遗址图上南端踏级止于扮戏房前进，开洞不跨中柱。"""
    b.fill(x-3,64,z+7,x+3,69,z+21,STONE)
    b.fill(x-2,65,z+6,x+2,68,z+20,'air')
    # 两层台基在隧顶相接，中间不露天。扮戏房向北下石隧，收口见 _stage_stairheads175。
    for j in (8,13):
        for i in PAIR:
            b.fill(x+3*i,65,z+j,x+3*i,68,z+j,'polished_andesite')
            b.set(x+4*i,67,z+j,STONE)
            b.set(x+3*i,67,z+j,'lantern[hanging=true]')
    for j in range(6):
        v=z+15+j
        b.fill(x-1,65+j,v,x+1,68+j,v,'air')
        b.fill(x-1,64,v,x+1,64+j,v,STONE)
        b.fill(x-1,65+j,v,x+1,65+j,v,'stone_brick_stairs[facing=south]')
    for i in PAIR:
        b.fill(x+i*2,69,z+16,x+i*2,70,z+20,'polished_andesite')
        b.fill(x+i*2,71,z+16,x+i*2,71,z+20,'dark_oak_fence')
    b.fill(x-2,71,z+15,x+2,71,z+15,'dark_oak_fence')
    # 复原体验用的第二出口。梯顶落在后台而非幕前，台上西侧保留双格直行。
    b.fill(x-10,64,z-2,x-7,69,z+11,STONE)
    b.fill(x-9,65,z-1,x-6,68,z+1,'air')
    b.fill(x-9,65,z+2,x-8,68,z+4,'air')
    b.fill(x-9,65,z+5,x-8,68,z+10,'air')
    for j in range(6):
        v=z+5+j
        b.fill(x-9,65+j,v,x-8,68+j,v,'air')
        b.fill(x-9,64,v,x-8,64+j,v,STONE)
        b.fill(x-9,65+j,v,x-8,65+j,v,'stone_brick_stairs[facing=south]')
    for a in (-10,-7):
        b.fill(x+a,71,z+6,x+a,71,z+10,'dark_oak_fence')
    b.fill(x-10,71,z+5,x-7,74,z+5,'red_terracotta')
    b.set(x-11,67,z+3,STONE)
    b.set(x-10,67,z+3,'lantern[hanging=true]')
    b.fill(x-10,76,z+9,x-8,76,z+9,'dark_oak_log[axis=x]')
    b.set(x-8,75,z+9,'lantern[hanging=true]')
    for a in (-5,4):
        for v in (-5,5):
            b.set(x+a,69,z+v,'lantern[hanging=true]')
    # 土层回填会忽略普通 air。只写洞中需要保留的净空。
    for i in range(-9,7):
        for j in range(-6,21):
            for h in range(65,69):
                if b.get(x+i,h,z+j)=='air':
                    b.set(x+i,h,z+j,'cave_air')
    _stage_stairheads175(b,x,z)
    b.mark('乐奏均天台底',x,65,z-4)


def _stage_stairheads175(b,x,z):
    """含经堂东路。石隧踏级在扮戏房前进，西回梯与台后木梯沿用游览推位。"""
    # 井为十二乘十三格，净五格高。角石、门侧条石压住井壁，不使井口内缩。
    for a in (x-7,x+6):
        for v in (z-6,z+6):
            b.fill(a,65,v,a,69,v,'polished_andesite')
    for d in PAIR:
        # 石隧五格至梯脚，两边石帮各占一格，尽头无另两条沿梯下行的窄洞。
        a=x+2*d
        b.fill(a,65,z+15,a,68,z+20,STONE)
        b.fill(a,65,z+15,a,70,z+15,'polished_andesite')
        b.fill(a,68,z+16,a,68,z+20,'polished_andesite')
        b.fill(x+3*d,65,z+7,x+3*d,68,z+7,'polished_andesite')
    b.fill(x-3,69,z+7,x+3,69,z+7,'smooth_stone')
    # 提高第一阶上方的收头，退一格台板。正梯口仍在两中柱之间，西回梯不穿台前。
    for l,r,v in ((x-1,x+1,z+15),(x-9,x-8,z+5)):
        b.fill(l,69,v,r,69,v,'air')
        b.fill(l,70,v,r,70,v,'dark_oak_log[axis=x]')
        b.fill(l,70,v+1,r,70,v+1,'air')
    # 两格宽的楼板洞边仍在三面护栏内，横梁尽头收回，沿口木枋平嵌于楼板。
    b.set(x-2,77,z+7,'air')
    b.fill(x-1,78,z+7,x-1,78,z+8,'air')
    b.fill(x-2,78,z+7,x-2,78,z+8,'dark_oak_log[axis=z]')


def _lixin(g):
    """西第四进。静莲斋北、蕴真斋西的五间横屋，南廊沿用原柱线。"""
    b=g.b
    x,z=P(1106,619.5)
    g.house(1106,619.5,33,9,5,2,style='study',roof='juan',h=7,inside=False)
    # 两廊相接处不再降一级。门前南廊向南入第四进小院。
    b.fill(x-3,69,z+6,x+3,69,z+6,'smooth_stone')
    b.fill(x-1,70,z+6,x+1,73,z+6,'air')
    b.fill(x-1,69,z+11,x+1,69,z+11,'stone_brick_stairs[facing=north]')
    for y in (70,77):
        # 仅知楼上楼下设宝座。取西次间临窗，避开明间及东尽间梯道。
        a=x-7
        b.fill(a-2,y,z-2,a+2,y,z,'dark_oak_planks')
        b.fill(a-2,y+1,z-2,a+2,y+2,z-2,'stripped_dark_oak_log')
        b.fill(a-2,y+3,z-2,a+2,y+3,z-2,'dark_oak_slab')
        b.fill(a-1,y+1,z-1,a+1,y+1,z-1,'dark_oak_stairs[facing=north]')
        for k in (-2,2):
            b.set(a+k,y+1,z-1,'dark_oak_fence')
            b.fill(a+k,y+1,z-2,a+k,y+3,z-2,'stripped_spruce_log')
        b.fill(a-1,y+2,z-2,a+1,y+2,z-2,'brown_terracotta')
        b.fill(a-1,y+1,z,a+1,y+1,z,'brown_carpet')
        b.fill(a-1,y,z+1,a+1,y,z+1,'dark_oak_stairs[facing=north]')

    # 乾隆三十六年油木作明记理心楼玉粉油板蓝字。层位未明，借上层南檐明间。
    b.fill(x-1,81,z+4,x+1,81,z+4,'smooth_quartz')
    b.plaque(x,81,z+5,'理心樓',wood='birch')


def _rubbings(b,u):
    """样021-23。嘉庆元年档明确前檐槛墙，卷152页169展品残石可见横向比例。"""
    for i in PAIR:
        x,z=P(u+i*10.25,637)
        a=x-i*3
        outer=x+i*3
        face='west' if i<0 else 'east'
        front='east' if i<0 else 'west'
        posts=[c for c in range(z-41,z+74) if
               b.get(a,70,c)=='smooth_stone' and b.get(a,71,c)=='stripped_mangrove_log']
        for l,r in zip(posts,posts[1:]):
            if l>=1413 or r-l not in (5,6,7) or (i<0 and l<z+11 and r>z-11):
                continue
            m=(l+r)//2
            # 横廊口、三友轩散水和月台侧面均需通行。台侧小踏跺与廊口对中。
            for c in (l,r):
                for k in (a,outer):
                    if b.get(k,71,c)=='stripped_mangrove_log':
                        b.fill(k,71,c,k,72,c,'stripped_warped_stem')
            if any(abs(m-z-j)<=2 for j in (-24,32,62)):
                b.fill(a,69,m-1,a,69,m+1,'stone_brick_stairs[facing='+face+']')
                continue
            b.fill(a,69,l+1,a,69,r-1,'polished_andesite')
            b.fill(a,70,l+1,a,70,r-1,'stone_bricks')
            if l==posts[0]:
                # 这段在蕴真斋旁，第二进墨刻游廊的北首另见 _tie_gallery。
                b.fill(a,71,l+1,a,71,r-1,'smooth_stone')
                b.fill(a,72,l+1,a,72,r-1,'polished_andesite_slab')
                continue
            # 横向分板，二格与三格石面错缝。凹入的下半层露出暗衬，沿柱分收边。
            b.fill(a,71,l+1,a,73,r-1,'smooth_basalt')
            b.fill(a+i,70,l+1,a+i,70,r-1,'polished_andesite')
            for y in (71,72,73):
                joint=l+(r-l)//2+(y%2==0)
                for c in range(l+1,r):
                    if (c<joint)==(y!=72):
                        mat='polished_deepslate_stairs'
                    else:
                        mat='polished_blackstone_stairs'
                    b.set(a+i,y,c,mat+'[facing='+front+',half=top]')
            # 槛墙两头的框料。南院另校柱距。
            for c in (l,r):
                if b.get(a+i,71,c) in (None,'air'):
                    b.fill(a+i,70,c,a+i,72,c,'stripped_warped_stem')
                    b.set(a+i,70,c,'smooth_stone')


def _chunhua_dais(b,x,z):
    """卷5图45的三面栏与登台踏步，屏风两翼折向前。"""
    # 槛窗分前后厅，隔出的横向过道与楼上走道投影相近。
    b.fill(x-9,71,z-6,x+9,72,z-6,'stripped_dark_oak_log')
    b.fill(x-9,73,z-6,x+9,75,z-6,'green_stained_glass_pane')
    for k in (-9,-6,-3,0,3,6,9):
        b.fill(x+k,72,z-6,x+k,75,z-6,DARK)
    b.fill(x-9,76,z-6,x+9,76,z-6,'dark_oak_log[axis=x]')
    b.fill(x-6,71,z-5,x+6,71,z+1,DARK)
    b.fill(x-4,72,z-4,x+4,72,z+1,'yellow_carpet')
    for i in PAIR:
        # 两侧踏步嵌进栏杆中间的缺口，面朝地平。
        b.fill(x+i*6,72,z-5,x+i*6,72,z+1,'dark_oak_fence')
        b.fill(x+i*6,72,z-3,x+i*6,72,z-1,'air')
        b.fill(x+i*7,71,z-3,x+i*7,71,z-1,'dark_oak_stairs[facing='+('west' if i>0 else 'east')+']')
        for k in (2,6):
            b.set(x+i*k,72,z+1,'dark_oak_fence')
            b.set(x+i*k,73,z+1,'cut_sandstone_slab')
    for k in (-4,0,4):
        b.fill(x+k-1,71,z+2,x+k+1,71,z+2,'dark_oak_stairs[facing=north]')
    b.fill(x-2,72,z-4,x+2,72,z-4,'dark_oak_stairs[facing=north]')
    for k in range(-4,5):
        dz=max(0,abs(k)-2)
        # 斜转的两翼各有木骨相接。
        c=z-5+dz
        if dz:
            b.fill(x+k,72,c-1,x+k,75,c-1,DARK)
        b.fill(x+k,72,c,x+k,75,c,'red_terracotta')
        if k in (-4,0,4):
            b.fill(x+k,72,c,x+k,75,c,'chiseled_sandstone')
            b.set(x+k,75,c,'gold_block')
        b.set(x+k,76,c,'dark_oak_slab')
    b.fill(x-2,76,z-5,x+2,76,z-5,'dark_oak_log[axis=x]')


def _sanyou_return(g,u):
    """样021-23。静莲斋东廊在淳化轩西北角折东，南面让给三友轩窗前的叠石。"""
    b=g.b
    x,z=P(u-10.25,637)
    # 其余各段仍沿通廊的同一柱距放样。仅收去折角以南、三友轩以北的直段。
    for c in range(z-25,z-8):
        for a in range(x-4,x+5):
            for y in range(69,78):
                b.blocks.pop((a,y,c),None)
    gallery(b,x,69,z-26,x+8,z-26,width=7,tile='green')
    # 修廊时保留北段临内院的槛墙与帖石。旧南段仅廊脚到此，刻面不再伸到石山。
    # 接北台明，西沿留半步，转角不立截道的柱子。
    b.fill(x+2,70,z-26,x+7,73,z-25,'air')
    b.fill(x+7,70,z-27,x+7,70,z-25,'stone_brick_stairs[facing=east]')
    for i in (-3,3):
        b.fill(x+5,70,z-26+i,x+5,73,z-26+i,'stripped_warped_stem')
        b.set(x+5,74,z-26+i,'dark_oak_log[axis=x]')
    # 北面的石径另绕至短廊东口。东侧贴山过道不借屋内交通。
    b.fill(x+5,69,z-22,x+7,69,z-22,'stone_brick_stairs[facing=north]')
    b.fill(x+6,68,z-21,x+7,68,z-12,'andesite')
    b.fill(x+4,69,z-10,x+5,69,z-10,'stone_brick_stairs[facing=south]')


def _sanyou_crags(b):
    """图示石带自西洞山伸至轩北，面窗处以两峰之间的低处漏景。"""
    _court_ribs(b,((4185,1379,6,4,5),(4189,1381,6,4,4),
                   (4193,1379,4,5,6),(4194,1382,3,3,4)))
    # 各层取横向不等长石片。中间凿透，两端与原石脚接实。
    for x,z,side,strata in (
            (4186,1379,1,((-2,2),(-2,1),(-1,0),(-1,1),(-2,2),(-1,2),(0,1))),
            (4193,1380,-1,((-2,2),(-1,2),(-1,2),(0,2),(1,2),(0,3),(0,2),(0,1)))):
        for k,(l,r) in enumerate(strata):
            for j in range(l,r+1):
                a=x+j*side
                lo=z-(1 if k<5 or j==0 else 0)
                hi=z+int(k<4 or (j+k)%3==1)
                m=('andesite','tuff','stone','andesite','cobblestone')[(k+j+side)%5]
                b.fill(a,72+k,lo,a,72+k,hi,m)
    b.fill(4187,74,1377,4187,74,1381,'air')
    b.fill(4192,74,1377,4192,75,1382,'air')
    # 地坪和廊地相差一级，北阶两边可循石趾转到东山墙外。
    b.fill(4184,68,1385,4197,68,1385,'andesite')
    b.fill(4185,69,1385,4186,69,1385,'stone_brick_stairs[facing=south]')


def _sanyou_room(b,x,z):
    """样076-1。西次间高低床与圆光罩，东次间落地罩、南床和临山的北窗座。"""
    # 窗下北向矮床。座前一段越过旧檐柱线，借后廊及散水两格，无独立砖台。
    a=x+8
    for i in (-3,3):
        b.set(a+i,69,z-9,STONE)
    b.fill(a-3,70,z-9,a+3,70,z-8,'spruce_planks')
    b.fill(a-3,71,z-9,a+3,71,z-5,DARK)
    b.fill(a-3,72,z-9,a+3,75,z-5,'air')
    b.fill(a-3,76,z-9,a+3,76,z-8,'spruce_planks')
    b.fill(a-3,72,z-9,a+3,74,z-9,'glass_pane')
    for i in (-3,3):
        b.fill(a+i,72,z-9,a+i,75,z-9,'stripped_dark_oak_log')
        u=a+i if i>0 else a+i-1
        b.fill(u,72,z-8,u,74,z-7,'glass_pane')
        b.fill(a+i,72,z-6,a+i,74,z-5,'dark_oak_fence')
        b.fill(a+i,75,z-9,a+i,75,z-5,'dark_oak_log[axis=z]')
    b.fill(a-3,75,z-9,a+3,75,z-9,'dark_oak_log[axis=x]')
    b.fill(a-3,75,z-5,a+3,75,z-5,'dark_oak_log[axis=x]')
    b.fill(a-2,74,z-5,a+2,74,z-5,'dark_oak_slab[type=top]')
    # 铺毡档第九项，九尺四寸乘三尺七寸五分。六格毡面旁收一窄框。
    b.fill(a-3,72,z-8,a+2,72,z-7,'red_carpet')
    b.fill(a-1,72,z-6,a+1,72,z-6,'dark_oak_stairs[facing=south]')
    b.fill(a-1,72,z-5,a+1,72,z-5,'stripped_dark_oak_log')
    b.fill(a-2,71,z-4,a+2,71,z-4,'dark_oak_stairs[facing=north]')
    # 罩内南床止于南槛窗之前。借半格收出床沿，床前留到东面夹道的走口。
    b.fill(a-3,71,z+2,a+3,71,z+3,'spruce_slab')
    b.fill(a-3,71,z+3,a+3,71,z+3,'dark_oak_planks')
    b.fill(a-2,72,z+3,a+1,72,z+3,'green_carpet')
    for i in (-3,3):
        b.fill(a+i,71,z+2,a+i,74,z+2,'stripped_dark_oak_log')
        b.set(a+i,74,z+2,'mangrove_planks')
    b.fill(a-3,75,z+2,a+3,75,z+2,'dark_oak_log[axis=x]')
    for i in (-2,2):
        b.set(a+i,74,z+2,'dark_oak_stairs[half=top,facing='+('west' if i<0 else 'east')+']')
    # 出明间折入东次间。落地罩两侧下实上透，束腰下不封过门。
    for j in (-6,-5,-4,-3,2,3):
        b.set(x+4,71,z+j,DARK)
        b.fill(x+4,72,z+j,x+4,74,z+j,'dark_oak_fence')
    for j in (-3,2):
        b.fill(x+4,71,z+j,x+4,75,z+j,'stripped_dark_oak_log')
        b.set(x+4,74,z+j,'mangrove_planks')
    b.fill(x+4,75,z-6,x+4,75,z+3,'dark_oak_log[axis=z]')
    b.fill(x+4,74,z-2,x+4,74,z+1,'dark_oak_slab[type=top]')
    # 西次间高低床横排，窗下低，后段高。罩的外框沿分间柱，位置及曲线取近。
    a=x-8
    b.fill(a-3,71,z-6,a+3,71,z-5,'spruce_slab')
    b.fill(a-3,71,z-4,a+2,71,z-4,'dark_oak_planks')
    b.fill(a-3,71,z-3,a-1,71,z,'spruce_slab')
    b.fill(a-3,71,z+1,a+3,71,z+3,DARK)
    b.fill(a-2,72,z+1,a+2,72,z+3,'brown_carpet')
    b.fill(a-2,72,z-4,a+1,72,z-4,'blue_carpet')
    for j in (-3,0):
        b.fill(a-3,71,z+j,a-3,75,z+j,'stripped_dark_oak_log')
        b.set(a-3,73,z+j,'stripped_spruce_log')
    b.fill(a-4,72,z-2,a-4,74,z+1,'white_stained_glass_pane')
    b.fill(a-4,72,z-1,a-4,74,z-1,'dark_oak_log')
    a=x-4
    for j in (-6,4):
        b.fill(a,71,z+j,a,75,z+j,'stripped_dark_oak_log')
    for k,r in enumerate((1,2,2,2,1,0)):
        for j in range(-5,4):
            v=abs(j)
            if v>r or k==5:
                m='stripped_spruce_log' if v==r+1 or k==5 and v<=1 else DARK if v==r+2 else 'dark_oak_fence'
                b.set(a,71+k,z+j,m)
    b.fill(a,77,z-6,a,77,z+4,'dark_oak_log[axis=z]')
    # 两侧细木衬出圆口的收分，保留中间三格通行。
    for j in (-2,2):
        side='north' if j<0 else 'south'
        b.set(a,75,z+j,'spruce_stairs[half=top,facing='+side+']')
        b.set(a,71,z+j,'spruce_stairs[facing='+side+']')
    # 原来两座台明之间有五格空隙。低檐搭到山墙，山面过梁下平入，南北散水仍能穿行。
    b.fill(x+12,75,z-2,x+18,75,z+2,'spruce_planks')
    for j in (-3,3):
        b.fill(x+12,75,z+j,x+18,75,z+j,'dark_oak_log[axis=x]')
        for i in (12,17,18):
            b.fill(x+i,71,z+j,x+i,75,z+j,'stripped_dark_oak_log')
    for j in range(-4,5):
        y=78-abs(j)//2
        b.fill(x+13,y,z+j,x+17,y,z+j,
               'deepslate_tiles' if j%2==0 else 'deepslate_tile_slab')
        if y>76:
            b.fill(x+13,76,z+j,x+17,y-1,z+j,'spruce_planks')
    b.fill(x+13,79,z,x+17,79,z,'polished_deepslate_slab')
    for i in (12,18):
        for j in (-2,2):
            b.fill(x+i,71,z+j,x+i,74,z+j,'stripped_dark_oak_log')
            b.set(x+i,74,z+j,'dark_oak_fence')
        b.fill(x+i,74,z-1,x+i,74,z+1,'dark_oak_slab[type=top]')



def _west_chamber(b,x,z):
    """卷3表三。西尽间立双门、方窗，背后夹道通后室。书函仍留在夹道以北。"""
    # 进三友轩的一侧由两个实门夹住方窗。两排板壁错开四格，夹道向东折出。
    a=x-27
    for c in (z+2,z+6):
        b.fill(a-4,71,c,a+3,75,c,DARK)
        b.fill(a-1,73,c,a,74,c,'glass_pane')
        b.fill(a-1,72,c,a,72,c,'stripped_mangrove_log')
        b.fill(a-4,75,c,a+3,75,c,'dark_oak_log[axis=x]')
        for k in (-4,2):
            if c==z+2 and k==-4:
                # 后板壁只开一门。窄板和槛窗区别于前面的双门。
                b.fill(a+k,72,c,a+k+1,74,c,'spruce_planks')
                continue
            b.fill(a+k,71,c,a+k+1,74,c,'air')
            b.fill(a+k,74,c,a+k+1,74,c,'dark_oak_slab[type=top]')
        for k in (-2,1):
            b.fill(a+k,71,c,a+k,74,c,'stripped_dark_oak_log')
            b.set(a+k,74,c,'mangrove_planks')
    # 西梢间东西两侧旧座与围屏不动。西缝有实门、假门与方窗。
    b.fill(x-23,71,z-5,x-23,75,z+19,'dark_oak_planks')
    b.fill(x-23,73,z,x-23,74,z+1,'glass_pane')
    b.fill(x-23,72,z,x-23,72,z+1,'stripped_mangrove_log')
    b.fill(x-23,71,z+3,x-23,74,z+4,'air')
    b.fill(x-23,71,z-3,x-23,74,z-2,'spruce_planks')
    b.fill(x-23,73,z-3,x-23,74,z-2,'mangrove_planks')
    b.fill(x-23,75,z-5,x-23,75,z+6,'dark_oak_log[axis=z]')
    # 斜向走口按一格错位收边。避开原梢间前罩，身侧能回转。
    b.fill(x-22,71,z+2,x-22,74,z+2,'stripped_dark_oak_log')
    b.fill(x-22,71,z+6,x-22,74,z+6,'stripped_dark_oak_log')
    b.fill(x-22,75,z+2,x-22,75,z+6,'dark_oak_log[axis=z]')
    for k in (2,6):
        b.set(x-22,74,z+k,'chiseled_sandstone')
    # 前金柱内的高低床与落地罩，玻璃窗户面北座依铺毡档第八项。
    # 单项未画清落位，取南窗内侧八格乘三格，前方两级矮床渐高。
    b.fill(x-31,71,z+13,x-24,71,z+15,'spruce_slab')
    b.fill(x-31,71,z+16,x-24,71,z+19,DARK)
    b.fill(x-31,72,z+16,x-24,72,z+18,'yellow_carpet')
    b.fill(x-31,72,z+19,x-24,72,z+19,'dark_oak_stairs[facing=south]')
    for k in (-31,-24):
        b.fill(x+k,72,z+17,x+k,72,z+19,'dark_oak_fence')
        b.fill(x+k,71,z+11,x+k,75,z+11,'stripped_dark_oak_log')
    for k in (-30,-25):
        b.fill(x+k,71,z+11,x+k,74,z+11,'dark_oak_fence')
        b.set(x+k,74,z+11,'mangrove_planks')
    b.fill(x-31,75,z+11,x-24,75,z+11,'dark_oak_log[axis=x]')
    for k in (-29,-26):
        b.set(x+k,74,z+11,'dark_oak_stairs[half=top,facing='+('east' if k==-26 else 'west')+']')


def _northeast_pair(b,x,z):
    """图13、表三续表。东北面南座后设板壁方窗，窗后另有面北座。"""
    # 东山墙内一列小储间，利用原有卷匣，入口放在南端。
    a=x+28
    b.fill(x+29,71,z-13,x+29,75,z-6,'spruce_planks')
    b.fill(x+29,71,z-8,x+29,74,z-7,'air')
    b.fill(x+29,73,z-12,x+29,74,z-11,'white_stained_glass_pane')
    for k in (-13,-9,-6):
        b.fill(x+29,71,z+k,x+29,75,z+k,'stripped_dark_oak_log')
    # 东北间两座对背。板壁下实上虚，窗心不用拟字或绘像。
    b.fill(a-2,71,z-17,a+2,75,z-17,DARK)
    for i in (-2,2):
        b.fill(a+i,71,z-17,a+i,75,z-17,'stripped_dark_oak_log')
    b.fill(a-1,73,z-17,a+1,74,z-17,'glass_pane')
    b.fill(a-1,72,z-17,a+1,72,z-17,'stripped_mangrove_log')
    for i in PAIR:
        c=z-17+i
        b.fill(a-2,71,c,a+1,71,c+2*i,'dark_oak_planks')
        b.fill(a-2,72,c,a+1,72,c,'dark_oak_stairs[facing='+('north' if i>0 else 'south')+']')
        b.fill(a-2,72,c+i,a+1,72,c+2*i,'brown_carpet')
        # 西侧留出登座低足。北面座前有北檐窗，对面的南座临室内。
        b.fill(a-3,71,c+i,a-3,71,c+2*i,'dark_oak_stairs[facing=east]')
    # 使东梯脚下可隔开卷匣，原有梯宽与登梯方向不动。
    b.fill(x+26,71,z-12,x+26,75,z-9,'stripped_dark_oak_log')
    b.fill(x+26,73,z-11,x+26,74,z-10,'green_stained_glass_pane')
    _northeast_frame187(b,x,z)


def _northeast_frame187(b,x,z):
    """淳化轩东尽间下层。样076-1与表三续表分读，取梯北方门、两座间的方窗。"""
    # 西缝的方门在小梯北端，借原柱作南边。只围门口，楼上的梯头、栏和横通路不变。
    a=x+23
    b.fill(a,71,z-18,a,74,z-18,WOOD)
    b.fill(a,75,z-18,a,75,z-15,'dark_oak_log[axis=z]')
    # 板壁下实。横槛以上留三格见方透口，窗楣在仙楼北沿之外，不把窗通到地上。
    c=z-17
    b.fill(x+27,72,c,x+29,72,c,'stripped_mangrove_log[axis=x]')
    b.fill(x+27,75,c,x+29,75,c,'glass_pane')
    b.fill(x+26,76,c,x+30,76,c,'stripped_mangrove_log[axis=x]')
    # 两面各自收前沿，宽四深三。旧座与铺毡档对读，足与牙条仅以木纹区分。
    for j in (c-3,c+3):
        b.fill(x+27,71,j,x+28,71,j,'stripped_dark_oak_log[axis=x]')
        for k in (26,29):
            b.set(x+k,71,j,'stripped_dark_oak_log')


def _upper_chambers(b,x,z):
    """表三续表及内檐贴样。东、西梢间两组相背的座，西以梯隔，东分栏杆罩和落地罩。"""
    frame='stripped_dark_oak_log'
    # 前后厅之间的横廊，南用碧纱橱，北望后厅留栏杆罩。透光格与木骨有别。
    for j in (-7,-11):
        c=z+j
        b.fill(x-14,82,c,x+14,82,c,'dark_oak_log[axis=x]')
        if j==-7:
            b.fill(x-13,77,c,x+13,77,c,'mangrove_planks')
            b.fill(x-13,78,c,x+13,80,c,'green_stained_glass_pane')
            b.fill(x-13,81,c,x+13,81,c,'dark_oak_fence')
        else:
            b.fill(x-13,81,c,x+13,81,c,'dark_oak_slab[type=top]')
        for k in (-14,-10,-5,5,10,14):
            b.fill(x+k,77,c,x+k,82,c,frame)
            for q in PAIR:
                if abs(k+q)<14:
                    b.set(x+k+q,81,c,'dark_oak_stairs[half=top,facing='+('east' if q<0 else 'west')+']')
        if j==-7:
            for k in (-2,2):
                b.fill(x+k,77,c,x+k,81,c,frame)
        else:
            for k in (-2,2):
                b.fill(x+k,77,c,x+k,78,c,frame)
                b.set(x+k,79,c,'cut_sandstone_slab')
    # 明间栏杆罩内面北一座。只按图示位置与体量，未将它与早期后殿所记座位强配。
    b.fill(x-1,77,z-8,x+1,77,z-8,'dark_oak_stairs[facing=south]')
    for i in PAIR:
        # 梢间挑口退进柱间。飞罩不向下落到梯头，留五格以上的中部透口。
        a=x+14*i
        for j in (-7,6):
            c=z+j
            b.fill(a,82,c,a+9*i,82,c,'dark_oak_log[axis=x]')
            for k in (0,9):
                u=a+k*i
                b.fill(u,77,c,u,82,c,frame)
                v=u+(i if k==0 else -i)
                b.fill(v,80,c,v,81,c,'dark_oak_fence')
                b.set(v,81,c,'mangrove_planks')
                b.set(2*v-u,81,c,'dark_oak_slab[type=top]')
        # 前半的梢间两层相通，尽间上层另隔书格。沿原廊的内侧连设木骨透扇。
        a=x+23*i
        b.fill(a,77,z+7,a,77,z+19,'mangrove_planks')
        b.fill(a,78,z+7,a,80,z+19,'green_stained_glass_pane')
        b.fill(a,81,z+7,a,81,z+19,'dark_oak_fence')
        b.fill(a,82,z+6,a,82,z+19,'dark_oak_log[axis=z]')
        for j in (9,12,14,17,19):
            b.fill(a,77,z+j,a,81,z+j,frame)
        # 靠墙书格原为通长书架。分出三格，脚下闷仓和封函取近，不题书名。
        u=x+30*i
        b.fill(u,77,z+7,u,77,z+17,DARK)
        for j in (7,10,14,17):
            b.fill(u,77,z+j,u,81,z+j,frame)
        b.fill(u,79,z+8,u,79,z+16,'dark_oak_log[axis=z]')
        for j in (8,11,15):
            b.fill(u,78,z+j,u,78,z+j+1,'blue_terracotta')
            b.set(u,78,z+j+1,'smooth_sandstone')
        b.fill(u,78,z+13,u,78,z+13,'blue_terracotta')
    # 西梢间横梯南北各有一处。北面方窗，南端飞罩。两侧一处通行，一处用板心收住。
    for sign in PAIR:
        c=z+(-11 if sign<0 else -8)
        a=x-19
        b.fill(a-3,77,c,a+2,81,c,frame)
        if sign<0:
            b.fill(a-1,79,c,a+1,80,c,'glass_pane')
            b.fill(a-1,78,c,a+1,78,c,'stripped_mangrove_log')
        else:
            b.fill(a-2,79,c,a+1,80,c,'dark_oak_fence')
        b.fill(a-4,81,c,a+4,81,c,'dark_oak_log[axis=x]')
        b.fill(a-4,77,c,a-4,80,c,'spruce_planks')
        b.fill(a-4,78,c,a-4,79,c,'mangrove_planks')
        # 净宽折四格，二至三格进深。旧毡无确切颜色。
        b.fill(a-2,77,c+sign,a+1,77,c+sign,'dark_oak_stairs[facing='+('north' if sign>0 else 'south')+']')
        b.fill(a-2,77,c+2*sign,a+1,77,c+3*sign,'brown_carpet')
        for k in (-3,2):
            b.set(a+k,77,c+sign,'dark_oak_fence')
        b.set(a+3,80,c,'dark_oak_slab[type=top]')
    # 样076-1东梢间。图13在此处北朝页下，参图45和表三续表，勿把东尽间的楼下座移上来。
    # 横廊东口从栏杆罩到碧纱橱之间，方门上下不加槛。两侧各留一格可绕到梯头。
    a=x+18
    # 梯口沿北栏留一格，接原有观览位。
    c=z-12
    b.fill(x+14,81,z-11,x+14,81,z-7,'dark_oak_log[axis=z]')
    for d in (-10,-8):
        b.set(x+14,80,z+d,'dark_oak_slab[type=top]')
    # 后金柱间稍南的北向座，红毡连座深两格。北端挑口保留原栏杆。
    b.fill(a-1,77,c-1,a+2,77,c-1,'dark_oak_stairs[facing=south]')
    b.fill(a-1,77,c-2,a+2,77,c-2,'red_carpet')
    b.fill(a-1,77,c,a+2,78,c,frame)
    b.fill(a-1,79,c,a+2,80,c,'mangrove_fence')
    b.fill(a-2,81,c,a+3,81,c,'dark_oak_log[axis=x]')
    for k in (-2,3):
        u=a+k
        b.fill(u,77,c,u,80,c,frame)
        b.fill(u,77,c-2,u,77,c-1,'dark_oak_fence')
        b.fill(u,81,c-4,u,81,c-1,'dark_oak_log[axis=z]')
        b.fill(u,77,c-4,u,80,c-4,frame)
        b.set(u,80,c-4,'mangrove_planks')
        b.set(u,78,c-4,'stripped_spruce_log')
    b.fill(a-2,81,c-4,a+3,81,c-4,'dark_oak_log[axis=x]')
    # 后内柱间的另一座朝南。无对应毡色，不画字，也不把前厅飞罩挪来。
    b.fill(a-1,77,c+1,a+2,77,c+1,'dark_oak_stairs[facing=north]')
    for k in (-2,3):
        u=a+k
        b.set(u,77,c+1,'dark_oak_fence')
        b.fill(u,81,c+1,u,81,c+3,'dark_oak_log[axis=z]')
    # 东梢间套口随图中短折线收窄。顺开间约五格，罩口取三格，东西旁道另行。
    r=c+3
    b.fill(a-2,81,r,a+3,81,r,'dark_oak_log[axis=x]')
    b.fill(a-2,80,r,a+2,80,r,'mangrove_planks')
    for k in (-2,2):
        u=a+k
        b.fill(u,77,r,u,80,r,frame)
        b.set(u,78,r,'stripped_mangrove_log')
        b.set(u-k//2,79,r,'dark_oak_stairs[half=top,facing='+('west' if k<0 else 'east')+']')


def _inner_fittings(g):
    """076-1，前厅明、次间通高。两翼仙楼经后走廊相通。"""
    b = g.b
    x,z = P(1122,637)
    # 平座低于正梁，上层行走高度 77。北侧留出挑空。
    b.fill(x-14,76,z-11,x+14,76,z-7,'spruce_planks')
    for c in (-11,-7):
        b.fill(x-14,77,z+c,x+14,77,z+c,'dark_oak_fence')
    for i in PAIR:
        # 前厅只在尽间留仙楼，梢间前部的上空退至第二道梁。
        b.fill(x+14*i,76,z-16,x+31*i,76,z+6,'spruce_planks')
        b.fill(x+23*i,76,z+7,x+31*i,76,z+19,'spruce_planks')
        b.fill(x+14*i,77,z-16,x+31*i,77,z-16,'dark_oak_fence')
        b.fill(x+14*i,77,z-16,x+14*i,77,z+6,'dark_oak_fence')
        b.fill(x+14*i,77,z-10,x+14*i,79,z-8,'air')
        b.fill(x+14*i,75,z-16,x+14*i,75,z+19,'dark_oak_log[axis=z]')
        b.fill(x+14*i,77,z+6,x+23*i,77,z+6,'dark_oak_fence')
        b.fill(x+14*i,75,z+6,x+23*i,75,z+6,'dark_oak_log[axis=x]')
        b.fill(x+23*i,77,z+7,x+23*i,77,z+19,'dark_oak_fence')
        b.fill(x+23*i,75,z+6,x+23*i,75,z+19,'dark_oak_log[axis=z]')
        for j in (6,14):
            b.fill(x+23*i,71,z+j,x+23*i,85,z+j,WOOD)
        for j in (-14,-5,4,13,20):
            a = x+14*i
            b.fill(a,71,z+j,a,85,z+j,'stripped_dark_oak_log')
            b.set(a,75,z+j,'chiseled_sandstone')
            b.set(a+i,74,z+j,'dark_prismarine')
        # 样076-1与图45。仙楼前部尽间落座，面向相反。
        for j in (-14,-4,4):
            b.fill(x+23*i,71,z+j,x+23*i,85,z+j,WOOD)
            b.set(x+23*i,75,z+j,'dark_prismarine')
        b.fill(x+30*i,77,z+7,x+30*i,80,z+17,'bookshelf')
        b.fill(x+30*i,81,z+7,x+30*i,81,z+17,'dark_oak_slab')
        # 落地槅扇靠梢间外缘布置。明、次间让出双层挑空。
        for k in range(2,20):
            if k in (4,5,6,14,15,16):
                continue
            a=x+14*i
            b.fill(a,71,z+k,a,74,z+k,DARK if k%4==0 else 'green_stained_glass_pane')
        # 后厅两侧各留通楼的狭间，柱间以矮槛和透窗隔开。
        a=x+i*14
        b.fill(a,71,z-19,a,72,z-12,'dark_oak_planks')
        b.fill(a,73,z-19,a,75,z-12,'green_stained_glass_pane')
        for j in (-19,-14,-12):
            b.fill(a,71,z+j,a,75,z+j,'stripped_dark_oak_log')
        for j in (3,9,15):
            b.fill(x+i*9,80,z+j,x+i*9,82,z+j,'chain')
            b.set(x+i*9,79,z+j,'lantern[hanging=true]')
            b.fill(x,83,z+j,x+i*32,83,z+j,'dark_oak_log[axis=x]')
    # 图45东尽间内侧纵梯、西梢间横梯。方向据梯井长边，升向和栏杆为拟。
    for side in PAIR:
        face='north' if side>0 else 'east'
        for k in range(6):
            for q in range(2):
                a,c=(x+24+q,z-8-k) if side>0 else (x-21+k,z-10+q)
                b.fill(a,72+k,c,a,75+k,c,'air')
                if k:
                    b.fill(a,71,c,a,70+k,c,'dark_oak_planks')
                b.set(a,71+k,c,'spruce_stairs[facing='+face+']')
        if side>0:
            b.fill(x+23,77,z-13,x+23,77,z-8,'dark_oak_fence')
            b.fill(x+26,77,z-13,x+26,77,z-8,'dark_oak_fence')
        else:
            b.fill(x-21,77,z-11,x-16,77,z-11,'dark_oak_fence')
            b.fill(x-21,77,z-8,x-16,77,z-8,'dark_oak_fence')
    _northeast_pair(b,x,z)
    # 表三把大宝座置于东尽间，前厅梢间仍保留挑空。背东向西放十二尺乘七尺黄毡。
    b.fill(x+26,71,z+10,x+30,71,z+17,DARK)
    b.fill(x+26,72,z+10,x+29,72,z+17,'yellow_carpet')
    b.fill(x+30,72,z+10,x+30,74,z+17,'stripped_dark_oak_log')
    b.fill(x+29,72,z+11,x+29,72,z+16,'dark_oak_stairs[facing=east]')
    for j in (10,17):
        b.fill(x+27,72,z+j,x+29,72,z+j,'dark_oak_fence')
    b.fill(x+25,71,z+12,x+25,71,z+15,'dark_oak_stairs[facing=east]')
    b.fill(x+23,71,z+7,x+23,75,z+19,'stripped_dark_oak_log')
    b.fill(x+23,71,z+12,x+23,74,z+15,'air')
    for j in (8,9,10,17,18):
        b.fill(x+23,72,z+j,x+23,74,z+j,'green_stained_glass_pane')
    # 东梢间落地罩，内侧仍可通东尽间。梁上挑空，不以书架隔断。
    for k in (16,21):
        b.fill(x+k,71,z+9,x+k,75,z+9,'stripped_mangrove_log')
        b.set(x+k,74,z+9,'chiseled_sandstone')
    b.fill(x+16,75,z+9,x+21,75,z+9,DARK)
    for k in (17,20):
        b.set(x+k,74,z+9,'dark_oak_fence')
    # 西梢间在图45另有一座，八字围屏向东展开，低板墙之后为夹道。
    b.fill(x-22,71,z+10,x-18,71,z+17,DARK)
    b.fill(x-21,72,z+11,x-18,72,z+16,'red_carpet')
    b.fill(x-21,72,z+12,x-21,72,z+15,'dark_oak_stairs[facing=west]')
    b.fill(x-17,71,z+12,x-17,71,z+15,'dark_oak_stairs[facing=west]')
    for j in range(10,18):
        k=max(0,12-j,j-15)
        a=x-22+k
        if k:
            b.fill(a-1,72,z+j,a-1,74,z+j,'stripped_dark_oak_log')
        b.fill(a,72,z+j,a,74,z+j,'stripped_dark_oak_log' if k else 'red_terracotta')
        b.set(a,75,z+j,'dark_oak_slab')
    _west_chamber(b,x,z)
    _chunhua_dais(b,x,z)
    _upper_chambers(b,x,z)
    x,z = P(1109.5,637)
    _sanyou_room(b,x,z)
    # 散水抬高一格，东侧与淳化轩室内平接。
    b.fill(x-13,69,z+9,x+13,69,z+10,'smooth_stone')
    b.fill(x-3,70,z+9,x+3,70,z+9,'stone_brick_stairs[facing=north]')
    b.fill(x-3,69,z+11,x+3,69,z+11,'stone_brick_stairs[facing=north]')
    # 北阶外沿接绕山石径。
    b.fill(x+5,69,z-11,x+6,69,z-10,'smooth_stone')
    g.visit('淳化轩仙楼',1126.5,633.25,76)
    g.visit('三友轩',1110,637,70)


def _yunzhen(g):
    """卷3表二和卷5第61页。七间围廊，南五北三抱厦，尽间各有仙楼。"""
    b=g.b
    x,z=P(1122,621)
    g.house(1122,621,57,27,7,style='study',tile='green',base=2,h=13,eaves=3,inside=False)
    for side,n in ((1,5),(-1,3)):
        g.house(1122,621+4*side,n*8+1,9,n,style='study',tile='green',
                roof='juan',base=2,h=8,inside=False)
        # 正身与抱厦在门内通平。撤去相对的两道内阶，檐下保留贴柱隔扇。
        b.fill(x-3,69,z+8*side,x+3,69,z+18*side,STONE)
        b.fill(x-3,70,z+8*side,x+3,70,z+18*side,'spruce_planks')
        b.fill(x-3,71,z+8*side,x+3,75,z+18*side,'air')
        for p in (-4,4):
            b.fill(x+p,71,z+12*side,x+p,77,z+12*side,WOOD)
        # 山面卷廊与东西夹道平接，首层暖阁隔扇向内退两格。
        a=x+26*side
        b.fill(a,71,z-10,a,80,z+9,'white_terracotta')
        for c in (-9,-2,6):
            b.fill(a,73,z+c,a,75,z+c+2,'white_stained_glass_pane')
            b.fill(a,78,z+c,a,80,z+c+2,'white_stained_glass_pane')
        b.fill(x+27*side,71,z-10,x+28*side,77,z+9,'air')
        b.fill(x+28*side,78,z-10,x+28*side,81,z+9,WOOD)
        for c in (-10,-4,5,9):
            b.fill(x+28*side,71,z+c,x+28*side,78,z+c,WOOD)
        b.fill(a,71,z+1,a,75,z+3,'air')
        # 东西两间室内楼板。外侧直梯，内侧留出贯通首层的通道。
        b.fill(x+13*side,76,z-9,x+25*side,76,z+8,'spruce_planks')
        b.fill(x+13*side,75,z-9,x+13*side,75,z+8,'dark_oak_log[axis=z]')
        b.fill(x+13*side,77,z-9,x+13*side,77,z+8,'dark_oak_fence')
        for c in (-9,0,8):
            b.fill(x+13*side,71,z+c,x+13*side,81,z+c,WOOD)
            b.fill(x+13*side,75,z+c,x+25*side,75,z+c,'dark_oak_log[axis=x]')
            b.set(x+13*side,74,z+c,'dark_prismarine')
        for c,d in ((-8,-5),(4,7)):
            b.fill(x+13*side,71,z+c,x+13*side,74,z+d,'green_stained_glass_pane')
        for h in (71,77):
            b.fill(x+16*side,h,z-8,x+20*side,h,z-6,DARK)
            b.fill(x+16*side,h+1,z-8,x+20*side,h+1,z-8,'dark_oak_stairs[facing=north]')
            b.fill(x+16*side,h+1,z-7,x+20*side,h+1,z-6,'red_carpet')
        for j in range(6):
            a=x+23*side
            c=z-4+j
            b.fill(a-1,71+j,c,a+1,75+j,c,'air')
            b.fill(a-1,71+j,c,a+1,71+j,c,'spruce_stairs[facing=south]')
            if j:
                b.fill(a-1,70+j,c,a+1,70+j,c,DARK)
        b.fill(x+21*side,77,z-4,x+21*side,77,z+1,'dark_oak_fence')
        b.fill(x+21*side,77,z-5,x+25*side,77,z-5,'dark_oak_fence')
    # 卷570第117页，正面外檐黑漆金字匾。单色墙牌只录题名。
    b.fill(x-2,76,z+20,x+2,76,z+20,DARK)
    b.plaque(x,76,z+21,'蘊真齋')
    b.fill(x-5,71,z-7,x+5,71,z-3,DARK)
    b.fill(x-4,72,z-7,x+4,75,z-7,'red_terracotta')
    b.fill(x-3,72,z-6,x+3,72,z-6,'dark_oak_stairs[facing=north]')
    b.fill(x-4,72,z-5,x+4,72,z-3,'yellow_carpet')
    b.fill(x-2,71,z-2,x+2,71,z-2,'dark_oak_stairs[facing=north]')


def _shop_row(b,x,z,face,groups,depth,arcade=False):
    """各组给首尾在内的逐缝轴位，邻组共一缝。返回供踏步、引路与收板共用的铺口。"""
    def frame(u,v):
        return (x+u,z+v) if face=='south' else (x+v if face=='east' else x-v,z+u)
    def fill(u,y,v,U,Y,V,m):
        a,c=frame(u,v); A,C=frame(U,V)
        b.fill(a,y,c,A,Y,C,m)
    back=-depth
    # 样021-23贴样北段横向约46+17像素。遗址图后墙至前排内柱约八格，
    # 再向街出三格廊。保留后墙、夹道、散水外口和踏步位置，铺身沿用八格。
    reach=int(arcade)
    front=depth+reach
    shop=front-3 if arcade else front
    up={'east':'west','south':'north','west':'east'}[face]
    axis='x' if face=='south' else 'z'
    cross='z' if axis=='x' else 'x'
    timber='stripped_dark_oak_log'
    beam='dark_oak_log[axis='+axis+']'
    line='spruce_log[axis='+cross+']'
    ends=[0]
    posts=[0]
    rooms=[]
    ports=[]
    for axes in groups:
        seams=[a-z for a in axes]
        count=len(seams)-1
        posts.extend(seams[1:])
        ends.append(seams[-1])
        # 图上有多组并列开间。按两三间共用一处室内推演，不把每根柱当成一道山墙。
        start=0
        while start<count:
            size=min(3,count-start)
            if count-start in (4,5,7):size=2
            rooms.append(seams[start:start+size+1])
            start+=size
    last=ends[-1]
    a,c=frame(-1,back-2); A,C=frame(last+1,front+4-reach)
    b.land(a,c,A,C)
    fill(-1,68,back-1,last+1,68,front+2-reach,'andesite')
    fill(-1,69,back-1,last+1,69,front+1,'stone_bricks')
    fill(0,69,back,last,69,shop,'spruce_planks')
    if arcade:
        fill(0,69,shop+1,last,69,front,'smooth_stone')
    fill(0,70,back,last,71,back,STONE)
    fill(0,72,back,last,74,back,'white_terracotta')
    fill(0,75,back,last,75,back,beam)
    fill(0,75,front,last,75,front,beam)
    fill(0,75,shop,last,75,shop,beam)
    fill(0,74,shop,last,74,shop,DARK)
    for s in posts:
        # 顺柱位出梁一格，檐下承托随屋面转向。
        fill(s,75,back,s,75,front+1,line)
        fill(s,75,front+2,s,75,front+2,'dark_oak_slab[type=top]')
        fill(s,74,front+1,s,74,front+1,'spruce_stairs[half=top,facing='+up+']')
        for v in (back,shop,front):
            fill(s,70,v,s,70,v,'polished_andesite')
            fill(s,71,v,s,74,v,timber)
    for r,cuts in enumerate(rooms):
        left,right=cuts[0],cuts[-1]
        for s in (left,right):
            fill(s,70,back+1,s,71,shop-1,STONE)
            fill(s,72,back+1,s,74,shop-1,'white_terracotta' if s in ends else 'spruce_planks')
        entry=1 if len(cuts)==4 else r%2
        # 售卖窗、卸板、侧柜均按房格推拟。两处通行的明间不放柜台。
        # 年节陈设不指认铺户。三间铺一侧作长窗，一侧可作收板后的长柜。
        pattern=(r+(0 if arcade else 2 if face=='south' else z//7))%4
        for k,(l,t) in enumerate(zip(cuts,cuts[1:])):
            # 北横阶对准第九间，奇数开间在偏南半格取中，仍与东路阶心对通。
            m=(l+t+int(arcade and l==posts[8]))//2
            if k==entry:
                ports.append(z+m)
                for L,R in ((l+1,m-2),(m+2,t-1)):
                    if L<=R:
                        fill(L,70,shop,R,73,shop,timber)
                        if R>L:fill(L,71,shop,R,72,shop,'spruce_planks')
                fill(m-1,73,shop,m+1,73,shop,'spruce_slab[type=top]')
                fill(m-1,69,shop,m+1,69,shop,'dark_oak_log[axis='+axis+']')
                fill(m-1,69,front+2-reach,m+1,69,front+2-reach,'stone_brick_stairs[facing='+up+']')
                if arcade:fill(m-1,69,front,m+1,69,front,'smooth_stone')
            else:
                mode=(pattern+k)%4
                # 槛窗四种收放。开通窗下铺台，挂板窗留窄灯眼，带格扇的半间居一端。
                fill(l+1,70,shop,t-1,70,shop,'spruce_planks' if mode!=3 else 'stone_bricks')
                fill(l+1,71,shop,t-1,71,shop,'dark_oak_planks' if mode==3 else 'stripped_spruce_log[axis='+axis+']')
                if mode==0:
                    fill(l+1,72,shop,t-1,73,shop,'spruce_fence')
                    fill(l+2,72,shop,t-2,72,shop,'white_stained_glass_pane')
                    fill(l+1,71,shop-1,t-1,71,shop-1,'spruce_slab[type=top]')
                elif mode==1:
                    fill(l+1,72,shop,l+2,73,shop,'spruce_planks')
                    fill(t-1,72,shop,t-1,73,shop,timber)
                    fill(l+3,73,shop,t-2,73,shop,'dark_oak_fence')
                elif mode==2:
                    fill(l+1,72,shop,t-1,73,shop,'spruce_planks')
                    fill(l+2,73,shop,t-2,73,shop,'white_stained_glass_pane')
                else:
                    # 开窗下的活动板收在窗内，避免占用檐柱与槛窗间的纵向步道。
                    fill(l+1,71,shop-1,t-1,71,shop-1,'spruce_slab[type=top]')
                    for i in (l+1,t-1):
                        fill(i,70,shop-1,i,70,shop-1,'stripped_spruce_log')
                        fill(i,71,shop-1,i,71,shop-1,'spruce_planks')
                        fill(i,72,shop,i,73,shop,timber)
                fill(l+1,74,shop+1,t-1,74,shop+1,'spruce_slab[type=top]')
                # 长柜朝窗，短柜顺山墙转入，柜后仍可从明间进入。
                if mode in (0,2,3):
                    a=l+1 if k<entry else t-1
                    e=1 if k<entry else -1
                    v=shop-2 if mode!=0 else shop-3
                    fill(a,70,v,a+3*e,70,v,'stripped_spruce_log' if mode==2 else 'dark_oak_planks')
                    fill(a,71,v,a+3*e,71,v,'spruce_slab')
                    if mode!=2:
                        fill(a,70,v-2,a,70,v-1,'dark_oak_planks')
                        fill(a,71,v-2,a,71,v-1,'spruce_slab')
            if t-l>=6:
                fill(l+2,73,back,t-2,73,back,'white_stained_glass_pane')
        if r%2==0:
            side=cuts[entry]+1
            fill(side,74,shop,side,74,shop+1,line)
            fill(side,73,shop+1,side,73,shop+1,'lantern[hanging=true]')
        # 背面单列落地架，或空出卸货地。由两端高柜的侧木支撑层板。
        if pattern!=1:
            a=left+1 if entry else right-5
            for u in (a,a+4):
                fill(u,70,back+1,u,73,back+1,'stripped_spruce_log')
            for y in ((70,72,73) if pattern==0 else (70,73)):
                fill(a+1,y,back+1,a+3,y,back+1,'dark_oak_slab[type=top]')
            if pattern==2:
                fill(a+2,71,back+1,a+2,72,back+1,'spruce_planks')
            # 柜内搁板画作折叠布包或木匣，不把物件与特定铺面业态相配。
            if pattern==2:
                fill(a+1,71,back+1,a+1,71,back+1,'light_gray_wool')
                fill(a+3,71,back+1,a+3,71,back+1,'cyan_terracotta')
            if pattern==0:
                fill(a+1,71,back+1,a+1,71,back+1,'spruce_planks')
                fill(a+3,71,back+1,a+3,71,back+1,'brown_terracotta')
            if pattern==3:
                fill(a+1,71,back+1,a+2,71,back+1,'birch_slab')
        # 未见可据的阁层。明间顶上承纵向檩木，间壁沿坡收至瓦底。
        fill(left,74,back+1,left,74,shop-1,line)
        for u in (left,right):
            if u in ends:continue
            for v in range(back,shop+1):
                h=76+(depth+3-max(-v,v-reach))//2
                if h>=78:fill(u,76,v,u,h-2,v,'spruce_planks')
        fill(left,76,0,right,76,0,beam)
        for v in (-2,2):
            fill(left,76,v,right,76,v,beam)
    if arcade:
        # 2-2B-54，霞蔚楼以东第33间。后墙至内柱间短矩框中另有一道横线。
        # 用低石边和地面横带表达，前廊不截断。未知上部做法与用途。
        l,t=posts[32:34]
        fill(l,69,back,t,69,shop,'andesite')
        for u in (l,t):
            fill(u,69,back,u,69,shop,'stone_bricks')
        fill(l+2,69,back+1,l+2,69,shop-1,'polished_andesite')
        for v in (back+1,shop-1):
            fill(l+1,70,v,t-1,70,v,'stone_brick_slab')
        fill(l+1,70,back+2,l+1,70,shop-2,'stone_brick_slab')
        # 图中横基伸到廊前的几道，以横梁和地面石带标示。
        # 贴样南段短组缝仍按原分段落墙，不据此再加廊前横墙。
        for i in (5,10,15,20,30,35):
            u=posts[i]
            fill(u,69,back,u,69,front,'stone_bricks')
            fill(u,70,shop,u,70,shop,'stone_bricks')
            fill(u,70,front,u,70,front,'stone_bricks')
            fill(u,74,shop+1,u,74,front-1,line)
            fill(u,73,shop+1,u,73,shop+1,'dark_oak_stairs[half=top,facing='+up+']')
            fill(u,73,front-1,u,73,front-1,'dark_oak_stairs[half=top,facing='+face+']')
    # 两坡灰瓦，山墙随屋面收尖。分段处墙线止于廊内，前檐纵向连通。
    for v in range(back-2,front+3):
        d=depth+2-max(-v,v-reach)
        y=76+(d+1)//2
        mat='deepslate_tile_slab' if d%2==0 else 'deepslate_tiles'
        fill(0,y,v,last,y,v,mat)
        if y>=77:
            fill(0,y-1,v,last,y-1,v,'dark_oak_planks' if v in (back-1,front+1) else 'deepslate_tiles')
        if back<=v<=front:
            for u in ends:
                if y>=78:fill(u,76,v,u,y-2,v,'white_terracotta')
                fill(u,y-1,v,u,y,v,'deepslate_tiles')
        if back<=v<=front:
            for u in ends:
                fill(u,y+1,v,u,y+1,v,'polished_blackstone_brick_slab')
    ridge=76+(depth+3)//2
    fill(0,ridge,0,last,ridge,reach,'polished_blackstone_bricks')
    fill(0,ridge+1,0,last,ridge+1,reach,'polished_blackstone_brick_slab')
    for u in ends:
        fill(u,ridge+1,0,u,ridge+1,reach,'polished_blackstone_bricks')
    return ports


def _market_stage_return(b):
    """北院门东墙沿看戏殿背廊折南，东侧是低于廊台的铺后夹地。"""
    # 图2-2B-54 两处宫墙题字。外柱间砌到檐枋，保留原础、柱、梁头及内廊。
    # 贴样北横阶仍由东廊原柱南侧进入。其南不按残断的短画延筑高墙。
    def infill(x,z):
        if b.get(x,71,z) in (None,'air'):
            b.set(x,70,z,STONE)
            b.fill(x,71,z,x,73,z,'white_terracotta')
    for x in range(4273,4317):
        infill(x,1302)
    for z in range(1304,1360):
        infill(4318,z)
    # 旧独墙与廊之间两格，东北两廊的外角三格。瓦顶收至原檐下。
    for x,z in ((4271,1302),(4272,1302),(4317,1302),(4318,1302),(4318,1303)):
        b.fill(x,68,z,x,69,z,STONE)
        b.fill(x,70,z,x,72,z,'white_terracotta')
        b.set(x,73,z,'deepslate_tiles')
        b.set(x,74,z,'deepslate_tile_slab')
    # 北院门外河卵石带循墙根。北库前已有平行铺地，留中间窄肩，不改北侧起坡。
    for x in range(4270,4322):
        for z in range(1299,1302):
            b.set(x,68,z,('cobblestone','gravel','andesite','gravel','cobblestone')[(x+2*z)%5])
    for z in range(1298,1302):
        b.fill(4320,68,z,4322,68,z,'andesite')
    # 贴样铺后第一个短横与横阶北侧短横。两边短帮略高，中央按残迹平铺。
    for z in (1311,1350):
        b.fill(4320,67,z,4323,67,z,'polished_andesite')
        for x in (4320,4323):
            b.set(x,68,z,'cobblestone')
            b.set(x,69,z,'stone_brick_slab')
            for d,face in ((-1,'south'),(1,'north')):
                b.set(x,68,z+d,'cobblestone_stairs[facing='+face+']')
    # 北库发掘平面东门左右两道短肋相联，北排一处向内折。仅表矮基与铺缝。
    for a,c in ((4338,4345),(4352,4358)):
        b.fill(a+1,69,1286,c-1,69,1286,STONE)
        b.fill(a+1,70,1286,c-1,70,1286,'polished_andesite_slab')
    b.fill(4346,69,1281,4347,69,1281,STONE)
    b.fill(4346,70,1281,4347,70,1281,'polished_andesite_slab')
    b.fill(4347,69,1282,4347,69,1283,STONE)
    b.set(4347,70,1282,'polished_andesite_slab')


def _market(g):
    """卷3样021-23，卷0图91。西排铺面、北横库和东山脚四库。"""
    b=g.b
    # 2-2B-54 遗址图约三十像素一间。两端沿用原址，残缺处据邻距和样021-23补轴。
    # 贴样双线作分组参考，不以四十间推成四十户。每两相邻组共用末柱。
    groups=((1302,1309,1316,1322,1329,1336),(1336,1343,1350,1357,1364,1370),
            (1370,1376,1383,1390,1396,1403),(1403,1410,1416,1423,1429,1436),
            (1436,1443,1449,1456),(1456,1463,1470),(1470,1477,1484),(1484,1491,1497,1503),
            (1503,1510,1517,1523,1529,1536),(1536,1542,1548,1555,1561,1567))
    ports=_shop_row(b,4331,1302,'east',groups,5,True)
    _market_stores(b)
    b.land(4346,1295,4350,1576)
    b.fill(4346,68,1295,4350,68,1576,PAVING)
    # 来往路落在房间及两侧台阶的轴线上，不将树列间约四十格的场地满铺。
    b.fill(4339,68,1302,4340,68,1567,'stone_bricks')
    for v in ports:
        b.fill(4341,68,v-1,4346,68,v+1,'andesite')
    _market_front(b,ports,(groups[0][2]+groups[0][3])//2)
    _market_back(b)
    _market_well(b)


def _market_back(b):
    """按样021-23贴样横线及图40遗迹，在东路廊与铺面间分段收石帮。"""
    # 台下窄地低于两侧台明。落低的两格含原有台阶一级。保留原有廊柱及背墙。
    b.fill(4320,67,1302,4323,67,1567,'andesite')
    b.fill(4321,67,1302,4322,67,1567,'stone')
    # 台下干地由局部地坪降一级。铺石覆盖顶面，台阶和隔墙各自起脚。
    b.land(4320,1302,4323,1567,67)
    for x in (4319,4324):
        b.fill(x,67,1302,x,68,1567,'cobblestone')
        for z in range(1302,1568):
            if (z+x)%5 in (0,3):
                b.set(x,68,z,'tuff' if (z+x)%5==0 else 'andesite')
        b.fill(x,68,1302,x,68,1304,'stone_bricks')
    b.fill(4325,68,1302,4325,68,1567,'andesite')
    # 横墙只收到台边。剖面缺实测，居中留两格可翻越的踏步，南北两头出入。
    for z in (1302,1339,1393,1436,1456,1484,1505,1535,1567):
        b.fill(4320,67,z,4323,67,z,'cobblestone')
        b.fill(4320,68,z,4323,68,z,'stone_bricks')
        for e,face in ((-1,'south'),(1,'north')):
            if 1302<z+e<1567:b.fill(4321,68,z+e,4322,68,z+e,'andesite_stairs[facing='+face+']')
    # 贴样在看戏殿南、南穿堂东各画一横向排级。比照总图的位置对准铺面明间。
    # 排级东头有没有门不明，作可开的次门，避免把早图旧山洞与贴样踏步叠建。
    for z in (1361,1494):
        # 两处排级以贴样北口宽约31至34像素取五格，石帮在外，门内仍窄。
        for e in (-3,3):
            for x in (4319,4320,4323,4324):
                b.set(x,68,z+e,'stone_bricks')
                b.set(x,69,z+e,'stone_brick_slab' if x in (4320,4323) else 'stone_bricks')
        for x,y,face in ((4319,69,'west'),(4320,68,'west'),(4323,68,'east'),(4324,69,'east')):
            b.fill(x,y,z-2,x,y,z+2,'stone_brick_stairs[facing='+face+']')
        b.fill(4321,67,z-2,4322,67,z+2,'polished_andesite')
        b.fill(4325,69,z-2,4325,69,z+2,'smooth_stone')
        b.fill(4326,69,z-1,4326,69,z+1,'smooth_stone')
        b.fill(4326,70,z-1,4326,73,z+1,'air')
        b.fill(4326,74,z-1,4326,74,z+1,'dark_oak_log[axis=z]')
        b.fill(4326,73,z-1,4326,73,z+1,'spruce_slab[type=top]')
        for e in (-2,2):
            b.fill(4326,70,z+e,4326,74,z+e,'stripped_dark_oak_log')
            b.fill(4327,70,z+e,4327,72,z+e,'spruce_planks')
    # 卷5图40。台口可见一层深色竖砖，横隔为杂石帮，上缘有斜收。
    # 不贯通成室内廊，也不据残图指认店号。保留两处横向踏道和中间的两格步宽。
    for x in (4319,4324):
        for z in range(1304,1567):
            if abs(z-1361)<=2 or abs(z-1494)<=2:
                continue
            if b.get(x,69,z) in (None,'air'):
                b.set(x,69,z,'stone_brick_slab')
    # 当中横隔落在底层窄地。以压顶和斜砖表现两端接台，不把每条横线都当高墙。
    for z in (1339,1393,1436,1456,1484,1505,1535):
        for x in (4320,4323):
            if b.get(x,69,z) not in (None,'air'):
                continue
            b.set(x,68,z,'tuff' if x==4320 else 'cobblestone')
            b.set(x,69,z,'stone_brick_slab')
            for j in PAIR:
                if b.get(x,68,z+j) in (None,'air'):
                    b.set(x,68,z+j,'cobblestone_stairs[facing='+('south' if j<0 else 'north')+']')
        b.fill(4321,68,z,4322,68,z,'polished_andesite')
    # 北排级仍上下东廊，入戏院的下阶随看戏殿前檐安设，见 _play_audience。


def _market_front(b,ports,z):
    # 图2-2B-54 北段第三间台外弧凸约二十四像素，第四间突缘窄且浅。
    # 前者依台口五格、下级三格收分，后者只用随铺口的一级三格。
    b.fill(4337,69,z-2,4337,69,z+2,'smooth_stone')
    b.fill(4338,69,z-2,4338,69,z+2,'stone_brick_stairs[facing=west]')
    for i in PAIR:
        b.set(4338,69,z+3*i,'smooth_stone_slab')
        b.set(4339,69,z+2*i,'stone_brick_slab')
    b.fill(4338,69,z-1,4338,69,z+1,'smooth_stone')
    b.fill(4339,69,z-1,4339,69,z+1,'stone_brick_stairs[facing=west]')
    b.fill(4341,68,z-1,4345,68,z+1,'andesite')
    # 年节开市后闭门的文字见《名家眼中的圆明园》。按成对可卸护板分置门侧，
    # 保留每个铺口和明间，板饰为推拟，无实据的货号、匾字均不作。
    for z in ports:
        for i in PAIR:
            c=z+i*2
            if b.get(4334,71,c)=='stripped_dark_oak_log':
                b.fill(4334,71,c,4334,72,c,'dark_oak_planks')
            if b.get(4334,71,c) in ('spruce_planks','dark_oak_planks'):
                b.fill(4335,70,c,4335,72,c,'spruce_trapdoor[open=true,facing=east]')


def _market_store(b,x,z,north,spans,entries,kind):
    """图2-2B-54库房，十三间和四座短库。u沿柱列，v向门外。"""
    def fill(l,y,a,r,h,c,t):
        if north:b.fill(x+l,y,z+a,x+r,h,z+c,t)
        else:b.fill(x-a,y,z+l,x-c,h,z+r,t)
    def pt(u,y,v,t):
        fill(u,y,v,u,y,v,t)
    back,front=-5,6 if north else 5
    face='south' if north else 'west'
    up='north' if north else 'east'
    line='dark_oak_log[axis='+('x' if north else 'z')+']'
    across='spruce_log[axis='+('z' if north else 'x')+']'
    oak='stripped_dark_oak_log'
    cs=[0]
    for width in spans:cs.append(cs[-1]+width)
    length=cs[-1]
    if north:b.land(x-2,z+back-2,x+length+2,z+front+5)
    else:b.land(x-front-4,z-2,x-back+2,z+length+2)
    # 北库十三开间内缘有成对肋脚。东一库沿西墙内四个点，东三库西侧见短横隔。
    ribs=(-2,3) if north else (2,) if kind in (1,3) else ()
    fill(-1,68,back-1,length+1,68,front+2,'andesite')
    fill(-1,69,back-1,length+1,69,front+1,'smooth_stone')
    fill(0,69,back,length,69,front,STONE)
    fill(1,69,back+1,length-1,69,front-1,'spruce_planks')
    for v in (back,front):
        fill(0,70,v,length,71,v,STONE)
        fill(0,72,v,length,74,v,'white_terracotta')
        fill(0,75,v,length,75,v,line)
    for u in (0,length):
        fill(u,70,back,u,71,front,STONE)
        fill(u,72,back,u,75,front,'white_terracotta')
    # 以清楚的柱墙为主，库墙不开售货窗。高处透气眼、门扇和承托为拟配。
    for j,(s,e) in enumerate(zip(cs,cs[1:])):
        u=(s+e)//2
        if j not in entries:
            fill(u-1,73,front,u+1,73,front,'dark_oak_fence')
            fill(u-1,74,front,u+1,74,front,line)
            fill(u-1,72,front,u+1,72,front,line)
        else:
            fill(u-1,70,front,u+1,73,front,'air')
            fill(u-2,74,front,u+2,74,front,line)
            fill(u-2,69,front,u+2,69,front+1,'smooth_stone')
            # 石踏跺外沿，北部库前三处，东三库中门外侧收角。
            fill(u-2,69,front+2,u+2,69,front+2,'stone_brick_stairs[facing='+up+']')
            for i in PAIR:
                a=u+i*2
                fill(a,70,front,a,73,front,oak)
                fill(a,70,front-2,a,73,front-1,'spruce_planks')
                for y in (70,73):
                    fill(a,y,front-2,a,y,front-1,across)
                pt(a,69,front+2,'smooth_stone_slab')
                pt(a,74,front+1,across)
                pt(a,73,front+1,'dark_oak_stairs[half=top,facing='+up+']')
            if kind==3:
                fill(u-1,69,front+2,u+1,69,front+2,'smooth_stone')
                fill(u-1,69,front+3,u+1,69,front+3,'stone_brick_stairs[facing='+up+']')
            fill(u,74,front,u,74,front+1,across)
            pt(u,73,front+1,'lantern[hanging=true]')
        # 避开中间搬运通道。只做贴墙垫木、空搁板，不指认存货。
        if j not in entries and (north or kind in (1,3)):
            for i in (s+1,e-1):
                fill(i,70,back+1,i,70,back+2,across)
                if north:
                    fill(i,71,back+1,i,72,back+1,'stripped_spruce_log')
            fill(s+2,70,back+1,e-2,70,back+2,'spruce_slab[type=top]')
            if north:fill(s+1,73,back+1,e-1,73,back+1,line)
    for v in ribs:
        fill(0,74,v,length,74,v,line)
    for u in cs:
        for v in (back,front):
            pt(u,70,v,'polished_andesite')
            fill(u,71,v,u,75,v,oak if v==front else STONE)
        if 0<u<length:
            for v in ribs:
                if kind!=1:
                    r=back if v<0 else front
                    fill(u,69,r,u,69,v,STONE)
                    fill(u,70,r,u,70,v,'polished_andesite')
                pt(u,70,v,'smooth_stone')
                fill(u,71,v,u,74,v,oak)
            fill(u,75,back-1,u,75,front+1,across)
            pt(u,74,front+1,'spruce_stairs[half=top,facing='+up+']')
    # 东三库图上并行长线夹中，按铺地边界落料，保留南北连续卸物道。
    if kind==3:
        for v in (-2,1):fill(1,69,v,length-1,69,v,line)
        for u in cs[1:-1]:
            fill(u,71,3,u,71,4,'stone_brick_slab')
    # 厚山墙收灰瓦硬山。长库不用铺面的多重山墙和隔间。
    for v in range(back-2,front+3):
        r=min(v-back+2,front+2-v)
        y=76+(r+1)//2
        fill(0,y,v,length,y,v,'deepslate_tiles' if r%2 else 'deepslate_tile_slab')
        if r:fill(0,y-1,v,length,y-1,v,line if r<3 else 'dark_oak_planks')
        if v in (-3,0,3):
            fill(0,76,v,length,76,v,line)
        for u in (0,length):
            if back<=v<=front:
                fill(u,75,v,u,y-1,v,'white_terracotta')
                pt(u,y,v,'polished_deepslate')
                pt(u,y+1,v,'polished_blackstone_brick_slab')
    fill(0,80,0,length,80,0,'polished_deepslate')
    fill(0,81,0,length,81,0,'polished_blackstone_brick_slab')
    for u in (0,length):pt(u,81,0,'polished_blackstone_bricks')


def _market_stores(b):
    # 《北京圆明园含经堂遗址2001—2002年度发掘简报》转引平面，20米约179像素。
    # 北库南面三处突出的外阶位于第三、七、十一间。东西山墙略收进台明。
    _market_store(b,4279,1283,True,(7,6,7,7,6,7,6,7,6,7,7,6,7),(2,6,10),0)
    # 图上北库南与宫墙之间标河卵石甬道，东至街口，色差仅作材料示意。
    b.land(4277,1290,4366,1297)
    for c in range(1291,1298):
        for a in range(4278,4367):
            if 1293<=c<=1296 and a<=4348:
                m=('andesite','cobblestone','gravel','stone','andesite')[(a*3+c+c*a)%5]
            else:m='andesite'
            b.set(a,68,c,m)
    for a in (4295,4322,4348):
        b.fill(a-1,68,1291,a+1,68,1293,'smooth_stone')
    # 东库依山分四段。第二座发掘图只画外框，三间据贴样与晚图，门位类推。
    for j,(x,z,spans) in enumerate(((4380,1327,(6,7,6,7,6)),(4380,1410,(6,8,6)),
                                    (4368,1473,(6,7,6,7,6)),(4369,1564,(6,8,6))),1):
        _market_store(b,x,z,False,spans,(len(spans)//2,),j)
        m=z+sum(spans)//2
        w=2 if j==3 else 1
        b.land(4348,m-w,x-7,m+w)
        b.fill(4348,68,m-w,x-7,68,m+w,'andesite')
        b.fill(4351,68,m-w,x-9,68,m+w,PAVING)


def _market_well(b):
    """井亭。图2-2B-54方基中圆井，西接专用短道。图10的井亭黄签在南三间库东北。"""
    x,z=4379,1547
    b.land(x-5,z-5,x+5,z+5)
    b.fill(x-4,68,z-4,x+4,68,z+4,'smooth_stone')
    for u in range(-4,5):
        for v in range(-4,5):
            r=max(abs(u),abs(v))
            if r==4:
                b.set(x+u,68,z+v,STONE)
            elif r==2 and abs(u)+abs(v)<4:
                b.set(x+u,68,z+v,'polished_diorite')
                b.set(x+u,69,z+v,'smooth_stone_slab')
            elif r<2:
                b.set(x+u,68,z+v,'dark_prismarine')
                if u*v:b.set(x+u,69,z+v,'smooth_stone_slab')
    # 半格石圈，井口以暗色实体示意。屋面、横轴、提索和柱高推定。
    for i in PAIR:
        for j in PAIR:
            a,c=x+i*3,z+j*3
            b.set(a,69,c,'polished_andesite')
            b.fill(a,70,c,a,74,c,'stripped_dark_oak_log')
        b.fill(x+i*3,73,z-2,x+i*3,73,z+2,'dark_oak_log[axis=z]')
        b.fill(x-2,73,z+i*3,x+2,73,z+i*3,'dark_oak_log[axis=x]')
        b.fill(x+i*3,74,z-4,x+i*3,74,z+4,'spruce_log[axis=z]')
        b.fill(x-4,74,z+i*3,x+4,74,z+i*3,'spruce_log[axis=x]')
        b.fill(x+i*3,72,z-1,x+i*3,72,z+1,'spruce_log[axis=z]')
        b.set(x+i*3,72,z,'stripped_dark_oak_log')
    # 汲架借南北柱间横木承轴，西面正中仍留头部净空。
    b.fill(x-3,73,z,x+3,73,z,'stripped_spruce_log[axis=x]')
    b.set(x,73,z,'dark_oak_log[axis=x]')
    b.set(x,72,z,'chain[axis=y]')
    b.fill(x-2,74,z-2,x+2,74,z+2,'spruce_slab[type=top]')
    for i in range(-5,6):
        for j in range(-5,6):
            r=max(abs(i),abs(j))
            a,c=x+i,z+j
            h=75+(6-r)//2
            if h>75:b.fill(a,75,c,a,h-1,c,'dark_oak_planks' if r>=3 else 'deepslate_tiles')
            b.set(a,h,c,'deepslate_tiles' if r%2==0 or abs(i)==abs(j) else 'deepslate_tile_slab')
            if abs(i)==abs(j):b.set(a,h+1,c,'polished_blackstone_brick_slab')
    b.set(x,79,z,'polished_blackstone_bricks')
    b.set(x,80,z,'polished_blackstone_brick_wall')
    # 发掘图上西伸的一条窄道直抵街路。保留北、南两边旱地可绕至各座短库。
    b.land(4349,1545,4374,1549)
    b.fill(4349,68,1545,4374,68,1549,'andesite')
    b.fill(4351,68,1546,4375,68,1548,PAVING)
    b.fill(4377,68,1552,4379,68,1562,'andesite')


def _hj_flank(b,i):
    """样021-23与卷5第53页。内廊接五间配殿，后檐另有窄廊。梵香楼前留空院。"""
    def q(d):
        return 4232+i*d
    def course(a,y,v,c,t,w,mat):
        b.fill(q(a),y,v,q(c),t,w,mat)
    # 两山之间用殿檐代替直廊屋顶，避免原廊柱、廊瓦斜穿五间前窗。
    # 柱距六、六、八、六、六。取前后檐间十六，廊各四、三。
    axes=(1516,1522,1528,1536,1542,1548)
    face='east' if i<0 else 'west'
    course(37,70,1515,45,77,1549,'air')
    hall(b,q(46),69,1532,33,17,bays=5,style='garden',tile='green',
         facing=face,roof='juan',overhang=2,base=1,h=9,interior=False)
    # 前后两列槛窗收在廊内，借用原梁架。后廊与配楼之间仍有阶。
    course(38,70,1516,54,76,1548,'air')
    for a in (42,51):
        course(a,77,1516,a,77,1548,'dark_oak_log[axis=z]')
        course(a,76,1516,a,76,1548,'cyan_terracotta')
        for l,r in zip(axes,axes[1:]):
            if l==1528:
                for c in (l+1,r-1):
                    course(a,70,c,a,75,c,'dark_oak_planks')
                    course(a,72,c,a,74,c,'mangrove_fence')
                course(a,75,l+2,a,75,r-2,'dark_oak_slab[type=top]')
                continue
            course(a,70,l+1,a,70,r-1,STONE)
            course(a,71,l+1,a,71,r-1,'mangrove_planks')
            course(a,72,l+1,a,74,r-1,'white_stained_glass_pane')
            course(a,75,l+1,a,75,r-1,'mangrove_fence')
            course(a,72,l+3,a,75,l+3,'dark_oak_log')
    for z in (1516,1548):
        course(42,70,z,51,70,z,STONE)
        course(42,71,z,51,76,z,'white_terracotta')
        # 内外廊下都可以穿越山面。山墙只收至两列槛窗。
        for a in (45,48):
            course(a,71,z,a,76,z,'stripped_dark_oak_log')
        course(46,72,z,47,74,z,'light_gray_stained_glass_pane')
    for z in axes:
        course(38,77,z,54,77,z,'dark_oak_log[axis=x]')
        for a in (38,42,51,54):
            course(a,70,z,a,70,z,'smooth_stone')
            course(a,71,z,a,75,z,WOOD)
            course(a,76,z,a,76,z,'dark_prismarine')
        for a in (39,43,52):
            course(a,76,z,a,76,z,'dark_oak_stairs[half=top,facing='+face+']')
        for a in (41,50,53):
            course(a,76,z,a,76,z,'dark_oak_stairs[half=top,facing='+('west' if i<0 else 'east')+']')
    # 两端以短槛、通透木罩隔开，推拟装修，不把西佛楼的塔或东楼藏书摆到配殿。
    for j in PAIR:
        z=1532+j*10
        for a in (44,49):
            course(a,70,z,a,76,z,'stripped_dark_oak_log')
            t=a-1 if a==44 else a+1
            course(t,70,z,t,71,z,'dark_oak_planks')
            course(t,72,z,t,75,z,'mangrove_fence')
        course(44,75,z,49,75,z,'dark_oak_log[axis=x]')
        course(44,76,z,49,76,z,'warped_planks')
        course(45,74,z,45,74,z,'dark_oak_stairs[half=top,facing='+face+']')
        course(48,74,z,48,74,z,'dark_oak_stairs[half=top,facing='+('west' if i<0 else 'east')+']')
        for a in (38,54):
            course(a,70,z+j,a,70,z+5*j,'mangrove_fence')
            course(a,71,z+j,a,71,z+5*j,'dark_oak_slab')
        course(44,70,z+5*j,49,70,z+5*j,'spruce_stairs[facing='+('south' if j==1 else 'north')+']')
        course(45,75,1532+j*4,45,75,1532+j*4,'lantern[hanging=true]')
        course(45,76,1532+j*4,45,76,1532+j*4,'dark_oak_log[axis=x]')
    # 廊岸内外等高。只在明间前出一级，前廊轴距中线四十一格，仍可南北直穿。
    for u,v in ((38,41),(52,54)):
        course(u,69,1516,v,69,1548,PAVING)
    course(42,69,1517,51,69,1547,'spruce_planks')
    for z in (1515,1549):
        course(38,69,z,42,69,z,PAVING)
        course(38,75,z,42,75,z,'dark_oak_log[axis=x]')


def _hj_east_hall(b):
    """卷5第59页、图44，样021-23及图91。东配殿向霞蔚楼凹面伸出三间小厅。"""
    # 东配殿背后留穿行的落地步道。升入小厅后与霞蔚楼廊下同高。
    # 殿后阶至厅西阶之间穿过南北两小院。书屋的匾、内檐与旧楼梯不动。
    for x in (4288,4290):
        b.fill(x,68,1522,x,68,1542,PAVING)
    b.fill(4291,69,1522,4303,69,1542,'smooth_stone')
    b.fill(4292,69,1523,4300,69,1541,'spruce_planks')
    b.fill(4301,69,1522,4303,69,1542,PAVING)
    b.fill(4291,69,1529,4291,69,1535,'stone_brick_stairs[facing=east]')
    # 西侧向配殿的明间开敞。两次间安槛窗，内侧柱对准两端房的轴线。
    for z in (1522,1528,1536,1542):
        b.fill(4286,75,z,4304,75,z,'dark_oak_log[axis=x]')
        for x in (4291,4301):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,73,z,WOOD)
            b.set(x,74,z,'dark_prismarine')
            b.set(x-1,74,z,'spruce_stairs[half=top,facing=east]')
            b.set(x+1,74,z,'spruce_stairs[half=top,facing=west]')
    for x in (4291,4301):
        b.fill(x,75,1522,x,75,1542,'dark_oak_log[axis=z]')
        b.fill(x,74,1529,x,74,1535,'dark_oak_slab[type=top]')
        for z,way in ((1529,'north'),(1535,'south')):
            b.set(x,73,z,'dark_oak_stairs[half=top,facing='+way+']')
    for j in PAIR:
        c=1532+7*j
        b.fill(4291,70,c-2,4291,70,c+2,STONE)
        b.fill(4291,71,c-2,4291,71,c+2,'spruce_planks')
        b.fill(4291,72,c-2,4291,73,c+2,'white_stained_glass_pane')
        b.fill(4291,72,c,4291,73,c,'dark_oak_log')
        b.fill(4291,74,c-2,4291,74,c+2,'warped_planks')
        # 近楼一面两次间不砌槛墙，压低边栏，内侧留通道到书楼明间。
        b.fill(4301,70,c-2,4301,70,c+2,'mangrove_fence')
        b.fill(4301,71,c-2,4301,71,c+2,'dark_oak_slab')
        b.fill(4301,74,c-2,4301,74,c+2,'dark_oak_slab[type=top]')
        z=1532+j*10
        b.fill(4292,70,z,4300,70,z,STONE)
        b.fill(4292,71,z,4300,71,z,WOOD)
        b.fill(4292,72,z,4300,73,z,'light_gray_stained_glass_pane')
        b.fill(4292,74,z,4300,74,z,'mangrove_fence')
        for x in (4293,4296,4299):
            b.fill(x,71,z,x,74,z,'stripped_dark_oak_log')
        # 侧向小院设临窗坐板，朝内。形制为拟，不引别处的座、几或匾。
        b.fill(4293,70,z-j,4299,70,z-j,'spruce_stairs[facing='+('south' if j>0 else 'north')+']')
        for x in (4292,4300):
            b.set(x,70,z-j,'dark_oak_slab[type=top]')
        b.fill(4288,68,z+j,4290,68,z+4*j,'andesite')
        b.fill(4291,68,z+j,4301,68,z+j,STONE)
        b.fill(4291,68,z+2*j,4301,68,z+2*j,'andesite')
        b.fill(4301,69,z+j,4303,69,z+j,'stone_brick_stairs[facing='+('north' if j>0 else 'south')+']')
    # 低卷棚与配殿并排，东檐收在楼上层平座以下。只接下架，不凿穿楼板。
    for x in range(4286,4304):
        k=min(x-4285,4303-x)
        y=76+k//2
        b.fill(x,y,1521,x,y,1543,'dark_prismarine' if k%2 else 'dark_prismarine_slab')
        if k>=2:
            b.fill(x,y-1,1521,x,y-1,1543,'dark_prismarine' if not k%2 else 'dark_oak_slab[type=top]')
        if k>=4:
            for z in (1522,1542):
                b.fill(x,76,z,x,y-2,z,'white_terracotta')
            for z in (1528,1536):
                b.set(x,y-2,z,'dark_oak_log[axis=z]')
        for z in (1521,1543):
            b.set(x,y,z,'prismarine_bricks' if k%2 else 'dark_prismarine')
    b.fill(4294,78,1522,4294,78,1542,'dark_oak_log[axis=z]')


def _hj_duty_rooms(b):
    """样021-23西北角值房题签。五间坐北面南，按图91收近西厢北头。"""
    x,z=4156,1272
    # 发掘图台明外缘约35乘13格。前檐和引道不动，向北加深两格。
    # 院北折线无明确墙注，后窗外留出散水，不把发掘边线接作高墙。
    b.fill(x-17,68,1265,x+17,68,1265,'andesite')
    b.fill(x-17,68,z-6,x+17,68,z+6,STONE)
    hall(b,x,69,z,33,11,bays=5,h=7,base=1,roof='gable',style='service',
         overhang=1,interior=False)
    # 背山不设穿堂。槛下砌墙，后窗只留上部。三道朝院的门，明间与两边内通。
    b.fill(4153,70,1267,4159,72,1267,STONE)
    b.fill(4153,73,1267,4159,74,1267,'white_stained_glass_pane')
    for a in (4154,4156,4158):
        b.fill(a,73,1267,a,74,1267,'spruce_planks')
    for a in range(4153,4160):
        b.blocks.pop((a,69,1265),None)
    b.fill(4140,68,1279,4172,68,1280,'andesite')
    b.fill(4153,68,1279,4159,68,1281,PAVING)
    for i in PAIR:
        # 木板隔出两间一组的值处。板榻、搁板和窄柜只是表示日常值宿，位置无档。
        a=x+i*4
        b.fill(a,70,1268,a,75,1276,'spruce_planks')
        b.fill(a,70,1272,a,73,1274,'air')
        for v in (1272,1274):
            b.set(a,73,v,'spruce_stairs[half=top,facing='+('south' if v==1274 else 'north')+']')
        b.fill(a,75,1268,a,75,1276,'dark_oak_log[axis=z]')
        b.fill(x+5*i,70,1268,x+9*i,70,1268,'spruce_planks')
        b.fill(x+5*i,71,1268,x+9*i,71,1268,'dark_oak_slab')
        a=x+i*10
        b.fill(a,70,1268,a,74,1269,'stripped_spruce_log')
        b.fill(a,70,1276,a,74,1276,'stripped_spruce_log')
        b.fill(a,74,1270,a,74,1275,'dark_oak_log[axis=z]')
        b.fill(x+11*i,70,1268,x+15*i,70,1270,'spruce_planks')
        b.fill(x+12*i,71,1268,x+14*i,71,1269,'brown_carpet')
        b.fill(x+14*i,70,1275,x+15*i,72,1276,'dark_oak_planks')
        b.fill(x+14*i,73,1275,x+15*i,73,1276,'spruce_slab')
        a=x+i*7
        b.fill(a-1,70,1277,a+1,73,1277,'air')
        b.fill(a-1,74,1277,a+1,74,1277,'dark_oak_log[axis=x]')
        b.fill(a-1,69,1279,a+1,69,1279,'stone_brick_stairs[facing=north]')
    for a in (4140,4146,4152,4160,4166,4172):
        b.fill(a,75,1267,a,75,1277,'dark_oak_log[axis=z]')
        b.set(a,74,1278,'spruce_stairs[half=top,facing=north]')


def _hj_short_pair(b,z,r):
    """西厢两端较浅。图91各见两格，南段比早图多一隔，隔扇和端部门口为拟。"""
    hall(b,4133,69,z,2*r+1,7,bays=1,h=5,base=1,roof='gable',style='service',
         facing='e',overhang=1,interior=False)
    # 两端借中三间的山墙。另立分户柱，背墙留高窗，前口均朝东。
    b.fill(4130,70,z,4136,73,z,'spruce_planks')
    b.fill(4130,74,z,4136,74,z,'dark_oak_log[axis=x]')
    for x in (4130,4136):
        b.set(x,70,z,'andesite')
        b.fill(x,71,z,x,73,z,'stripped_spruce_log')
    for j in PAIR:
        c=z+j*2
        b.fill(4130,70,z+j,4130,71,z+j*(r-1),STONE)
        b.fill(4130,72,c-1,4130,73,c+1,'white_stained_glass_pane')
        b.set(4130,73,c,'spruce_planks')
        b.fill(4136,70,c-1,4136,72,c+1,'air')
        b.fill(4136,73,c-1,4136,73,c+1,'dark_oak_log[axis=z]')
        b.fill(4138,69,c-1,4138,69,c+1,'stone_brick_stairs[facing=west]')
        b.fill(4131,70,c-1,4132,70,c+1,'spruce_planks')
        b.fill(4131,71,c-1,4131,71,c+1,'dark_oak_slab')
    for v in range(z-r+1,z+r):
        b.blocks.pop((4128,69,v),None)
    b.blocks.pop((4138,69,z),None)


def _hj_long_wing(b):
    """图2-2B-54，西厢中段约九米半，台明略深于两端，北接两间，南接窄屋。"""
    x,z=4133,1289
    hall(b,x,69,z,21,9,bays=3,h=7,base=1,roof='gable',style='service',
         facing='e',overhang=1,interior=False)
    # 主屋前后柱缝相应。西后门原为通用厅堂的穿堂口，复作墙与高窗。
    for v in range(z-9,z+10):
        b.blocks.pop((4127,69,v),None)
    b.fill(4129,70,1286,4129,72,1292,STONE)
    b.fill(4129,73,1286,4129,74,1292,'white_stained_glass_pane')
    b.fill(4129,73,z,4129,74,z,'spruce_planks')
    # 中间一门向东下阶。次间内通，隔扇留三格净口，南北小间另出。
    for j in PAIR:
        c=z+j*4
        b.fill(4130,70,c,4131,74,c,'spruce_planks')
        b.fill(4135,70,c,4136,74,c,'spruce_planks')
        b.fill(4129,75,c,4137,75,c,'dark_oak_log[axis=x]')
        b.fill(4132,74,c,4134,74,c,'dark_oak_log[axis=x]')
        b.fill(4130,70,c+j,4131,70,c+j*4,'spruce_planks')
        b.fill(4130,71,c+j,4130,71,c+j*4,'brown_carpet')
        for a in (4129,4137):
            b.set(a,70,c,'andesite')
            b.fill(a,71,c,a,74,c,'stripped_spruce_log')
        # 檐下两道窗台接入门柱，避开隔扇端头。
        b.fill(4137,70,z+5*j,4137,71,z+9*j,'stone_bricks')
        b.fill(4137,72,z+5*j,4137,73,z+9*j,'white_stained_glass_pane')
        b.fill(4137,72,z+7*j,4137,73,z+7*j,'spruce_planks')
        b.fill(4137,74,z+5*j,4137,74,z+9*j,'dark_oak_log[axis=z]')
    b.fill(4130,70,z-2,4130,70,z+2,'dark_oak_planks')
    b.fill(4130,71,z-2,4130,71,z+2,'spruce_slab')
    b.fill(4137,70,z-2,4137,73,z+2,'air')
    b.fill(4137,74,z-2,4137,74,z+2,'dark_oak_log[axis=z]')
    b.fill(4139,69,z-2,4139,69,z+2,'stone_brick_stairs[facing=west]')


def _watch_yard(g):
    """卷3页35、37、38及卷0图91。北房五间，西厢中部出进深，两头接窄屋。"""
    b=g.b
    b.land(4126,1266,4140,1304)
    b.land(4146,1270,4182,1286)
    # 西北角依后期总图以短墙折接。正屋两山和南段厢房山墙接院界。
    g.fence((1097.25,615.25),(1097.25,616),(1100.25,616),(1100.25,614))
    g.fence((1112,614),(1112,607),(1107,607))
    wall(b,4136,69,1271,4140,1271,height=5)  # 改接西厢北山，不在山墙以南横断夹道。
    # 两条值路并入南侧第五进。正屋西次间前折向西厢。
    g.paving((1105,609.25),(1105,617),r=1)
    b.fill(4152,69,1300,4184,79,1308,'air')
    b.fill(4185,69,1302,4187,69,1306,'smooth_stone')
    b.fill(4139,68,1288,4164,68,1290,'andesite')
    b.fill(4139,68,1273,4141,68,1307,'andesite')
    b.fill(4137,68,1297,4140,68,1299,'andesite')
    b.fill(4140,68,1299,4164,68,1301,'andesite')
    b.fill(4155,68,1280,4157,68,1301,PAVING)
    b.fill(4155,68,1296,4162,68,1298,'andesite')
    b.fill(4163,68,1280,4165,68,1288,'andesite')
    b.fill(4139,68,1291,4142,68,1295,'andesite')
    b.fill(4141,68,1280,4142,68,1308,PAVING)
    b.fill(4137,68,1278,4138,68,1308,STONE)
    # 三段台明同向错接。檐下雨道向南折，收在南端短屋与西路纵廊之间。
    _hj_duty_rooms(b)
    _hj_short_pair(b,1275,4)
    _hj_short_pair(b,1304,5)
    _hj_long_wing(b)
    # 北头正、厢的台明只隔两格，与正房通铺。南边引一级下院中，避免相向两道阶。
    b.fill(4137,69,1272,4139,69,1278,'andesite')
    b.fill(4139,69,1279,4142,69,1279,'stone_brick_stairs[facing=north]')
    for a in range(4128,4140):
        for c in range(1270,1311):
            if b.get(a,69,c) not in (None,'air'):
                b.set(a,68,c,'stone_bricks')
    for c in range(1279,1311):
        for a in range(4139,4143):
            if b.get(a,69,c) in (None,'air'):
                b.set(a,68,c,('andesite','gravel','cobblestone','stone')[(a+2*c)%4])
    b.fill(4137,68,1310,4144,68,1311,'andesite')


def _court_ribs(b,peaks):
    """按地盘石线给每束石脚定展宽与进深，峰高、层次和孔眼取意。"""
    mats=('tuff','stone','andesite','tuff','cobblestone','stone','andesite','mossy_cobblestone')
    for a,c,r,t,h in peaks:
        for i in range(-r,r+1):
            for j in range(-t,t+1):
                m=1-(i/r)**2-(j/t)**2
                if m<=0:
                    continue
                height=round(h*m**.64+1.1*sin(.8*i+.24*j)+.7*cos(1.75*j-.27*i))
                for k in range(height):
                    u=a+i;v=c+j
                    if b.get(u,69+k,v) in ('air',None):
                        b.set(u,69+k,v,mats[(u//3+v//2+k//2+int(2*sin(.78*u+.33*v)))%len(mats)])


def _taihu_screen(b):
    """卷3第35、39页。两翼外低内高，中央留出含经堂后门到淳化轩前月台的路。"""
    _court_ribs(b,((4207,1458,6,3,4),(4213,1459,6,5,6),(4221,1459,7,7,9),
                   (4223,1464,5,4,6),(4242,1460,6,7,8),(4249,1458,7,5,7),
                   (4257,1458,6,3,4)))
    high=('  ######  ',' ###.#### ','###...### ','##.....## ','###....## ',
          ' ###..### ',' #######  ','   ##.##  ','   #...## ','   ##..## ','    ####  ','     ++   ')
    low=('  ###### ',' ###..###',' ##....##',' ##...###',' ####### ','   ####  ','   +++   ')
    _pierced_stone(b,4221,1458,69,high)
    _pierced_stone(b,4246,1459,69,high)
    _pierced_stone(b,4256,1457,69,low)
    _pierced_stone(b,4209,1458,69,low)
    # 避开最窄的石柱，画面上高低两层开眼，近阶一侧孔较低。
    for a,l,r in ((4221,1452,1467),(4246,1453,1466),(4256,1454,1462),(4209,1455,1463)):
        b.fill(a-1,71,l,a+1,72,r,'air')
    b.fill(4220,77,1455,4222,77,1463,'air')
    b.fill(4245,77,1455,4247,77,1464,'air')
    # 图36与文字均把太湖石山置于两殿之间。收住中门长视线，东西分路回绕。
    b.fill(4230,69,1456,4234,69,1461,'andesite')
    ribs=('     ','#####','###.#','###.#',' ####',' ### ','##.# ','##.##',' ### ','  ++ ')
    _pierced_stone(b,4232,1458,69,ribs)
    # 北侧斜出一枝，与东峰错搭，横隙下方仍可过人。南向石脚收成前后两襞。
    for a,c,h in ((4230,1460,3),(4231,1460,6),(4232,1460,5),(4233,1456,4),(4234,1456,2),
                  (4230,1457,5),(4234,1457,6),(4230,1456,3),(4234,1455,4)):
        b.fill(a,69,c,a,69+h,c,'tuff' if a%2 else 'stone')
    b.fill(4231,70,1461,4233,71,1461,'tuff')
    b.fill(4230,69,1462,4232,70,1462,'stone')
    b.fill(4232,73,1456,4235,74,1457,'andesite')
    b.fill(4234,75,1456,4236,75,1456,'stone')
    b.fill(4234,76,1456,4235,76,1457,'tuff')
    b.fill(4234,72,1459,4234,73,1460,'stone')
    b.fill(4230,75,1459,4231,75,1460,'andesite')
    b.fill(4231,76,1460,4231,78,1460,'tuff')
    b.fill(4230,77,1460,4230,78,1460,'stone')
    b.set(4230,79,1460,'andesite_slab')
    b.set(4234,77,1457,'andesite_slab')
    b.set(4236,76,1456,'andesite_slab')

def _friends_hill(g):
    """卷3第35、37、39页。三友轩对着山道东壁，亭移至山体偏北处。"""
    b=g.b
    x,z=4163,1377
    # 保留原来同一组石材取样顺序，别院不会因山体挪动而改变。
    g.rock(1104.75,632.25,10,13,False)
    _court_ribs(b,((4156,1378,5,7,8),(4162,1372,7,7,9),(4169,1375,5,7,8),
                   (4167,1383,6,5,10),(4158,1386,6,7,9),(4160,1392,6,6,7),
                   (4166,1391,4,6,6),(4155,1398,4,6,5),(4164,1399,6,5,6),
                   (4173,1375,5,8,5),(4180,1380,6,6,5)))
    for i in range(-4,5):
        b.fill(x+i,75,z-4,x+i,80,z+4,'andesite')
    b.fill(x-5,81,z-5,x+5,87,z+5,'air')
    g.kiosk(1104.75,632.25,7,y=81)
    # 南面由低处先上东路。踏跺高差共十三格，最上一级接亭子南口。
    for j in range(13):
        c=z+4+j
        if j<12:b.fill(x-1,69,c,x+1,80-j,c,'andesite')
        b.fill(x-1,81-j,c,x+1,81-j,c,'andesite_stairs[facing=north]')
        b.fill(x-1,82-j,c,x+1,max(85-j,77),c,'air')
    b.fill(x-1,82,z+3,x+1,84,z+3,'air')
    b.fill(x-1,68,1394,x+1,68,1406,'andesite')
    b.fill(x-1,69,1394,x+1,76,1406,'air')
    # 西路入口在涵光室后的石趾间。收向亭下，再转出静莲斋。东西支路接楼前、轩北。
    corridors=(((4160,1408),(4158,1402),(4158,1395),(4158,1388),
                (4160,1381),(4163,1377),(4165,1373),(4165,1366)),
               ((4151,1388),(4158,1388)),
               ((4157,1367),(4157,1371),(4162,1376)),
               ((4164,1374),(4170,1372),(4176,1378),(4181,1385)))
    cells=set()
    for path in corridors:
        for p,q in zip(path,path[1:]):
            for a,c in _trace(*p,*q):
                cells.update((a+i,c+j) for i in range(-1,2) for j in range(-1,2))
    for a,c in sorted(cells):
        edge=any((a+i,c+j) not in cells for i,j in ((1,0),(-1,0),(0,1),(0,-1)))
        b.set(a,68,c,'andesite' if edge else 'stone')
        b.fill(a,69,c,a,72+int(not edge),c,'air')
    b.fill(4159,68,1405,4164,68,1406,'andesite')
    b.fill(4160,71,1383,4166,72,1384,'air')
    b.fill(4166,71,1383,4167,72,1389,'air')


def _play_returns(b):
    """样021-23贴样及含经堂遗址图。沿台后北廊横接两翼，保留南卷东侧短接。"""
    # 北檐通口两边是柱与山墙。西廊与台基中间露出一格院地，只在横接位置承阶。
    b.fill(4277,69,1404,4277,69,1406,STONE)
    b.set(4278,70,1405,'stone_brick_stairs[facing=east]')
    for z in (1405,1427):
        b.set(4314,70,z,'stone_brick_stairs[facing=west]')
    for z in (1404,1406):
        b.fill(4277,74,z,4278,74,z,'dark_oak_log[axis=x]')
    b.fill(4278,75,1404,4278,75,1406,'dark_prismarine')
    b.fill(4278,76,1405,4278,76,1405,'dark_prismarine_slab')

    # 两卷共柱。尽间妆台间拟轻隔扇，次间收扇靠柱，保留明间看通地井口。
    for l,r in ((4279,4286),(4306,4313)):
        for x in range(l+1,r):
            b.fill(x,71,1416,x,72,1416,'spruce_planks')
            b.fill(x,73,1416,x,74,1416,'white_stained_glass_pane' if x not in (l+3,l+4)
                   else 'stripped_dark_oak_log')
            b.set(x,75,1416,'dark_oak_planks')
    for l,r in ((4286,4292),(4300,4306)):
        _play_panel(b,4296,1416,l-4296,r-4296,1)
    # 外柱背侧定院界。贴样与遗址均见两横阶，夹道内横隔仍作低石帮。
    # 护脚以上用木裙、透棂表围护，非实测高墙。短廊槛与东耳窗保持原样。
    for lo,hi in ((1365,1418),(1425,1440),(1446,1492)):
        for z in range(lo+1,hi):
            if b.get(4318,71,z) not in (None,'air'):
                continue
            b.set(4318,70,z,STONE)
            b.set(4318,71,z,'stripped_mangrove_log[axis=z]')
            b.set(4318,72,z,'dark_oak_fence')
            b.set(4318,73,z,'dark_oak_log[axis=z]')


def _east_stage_joins(b):
    """样021-23贴样、图91的东侧两段短接。仅北穿堂旁有“耳房1间”的明确释录。"""
    # 原耳房台基伸至铺后路侧，保留其朝东两条散水，不动夹道标高。
    b.fill(4319,69,1442,4320,69,1454,'andesite')
    b.fill(4319,69,1443,4319,69,1453,STONE)
    # 东边先沿原廊轴穿行。在图上两个短格处与穿堂、扮戏房分别搭接，
    # 中间留低廊，不将整排都当作室内。小屋屋瓦、门位和靠廊窗样推拟。
    for lo,hi,annex in ((1440,1446,True),(1418,1425,False)):
        x=4312 if annex else 4313
        b.fill(x+1,69,lo,4318,69,hi,STONE)
        b.fill(4314,69,lo,4317,69,hi,'spruce_planks' if annex else PAVING)
        b.fill(x+1,70,lo,4318,76,hi,'air')
        for j in (lo,hi):
            # 顺廊两头过口，向东留槛窗。保留原廊地面标高。
            for a in (4314,4318):
                b.set(a,70,j,'polished_andesite')
                b.fill(a,71,j,a,75,j,WOOD)
            b.fill(x+1,75,j,4318,75,j,'dark_oak_log[axis=x]')
            b.fill(4315,74,j,4317,74,j,'dark_prismarine')
            for a,face in ((4315,'west'),(4317,'east')):
                b.set(a,73,j,'dark_oak_stairs[half=top,facing='+face+']')
        for j in range(lo+1,hi):
            a=4318
            if annex:
                b.fill(a,70,j,a,71,j,'spruce_planks')
                b.fill(a,72,j,a,73,j,'white_stained_glass_pane')
                b.set(a,74,j,DARK)
            elif j in (lo+1,hi-1):
                b.fill(a,70,j,a,72,j,'mangrove_fence')
                b.set(a,73,j,'dark_oak_slab[type=top]')
            else:
                b.set(a,70,j,'dark_oak_slab')
        mid=(lo+hi)//2
        if annex:
            b.fill(4318,70,mid,4318,74,mid,'stripped_dark_oak_log')
            # 一道共用山墙，在北廊和尽间各通一处。北段开间不越北檐。
            b.fill(x,70,lo+1,x,74,lo+2,'air')
            b.fill(x,70,hi-2,x,74,hi-1,'air')
            b.fill(x,70,hi,x,75,hi,WOOD)
            b.fill(x,74,lo+1,x,74,hi-1,'dark_oak_log[axis=z]')
            b.fill(x,70,mid,x,74,mid,WOOD)
            b.fill(x+1,75,mid,4318,75,mid,'dark_oak_log[axis=x]')
            b.set(4314,74,mid,'lantern[hanging=true]')
            # 耳房短脊倚东山，南北接廊。廊脊从两檐下穿入，不能升到大屋面上。
            for j in range(lo,hi+1):
                e=76+(3-abs(j-mid))//2
                b.fill(x+1,e,j,4318,e,j,'deepslate_tiles')
                if e>76:b.fill(x+1,76,j,4318,76,j,'dark_oak_planks')
                if j==mid:b.fill(x+1,e+1,j,4318,e+1,j,'deepslate_tile_slab')
        else:
            # 贴样东南另有小矩形，晚图也见横线。只作廊的一间，不加第二间耳房。
            b.fill(x,71,lo,x,76,lo,WOOD)
            b.fill(x,72,lo+1,x,72,hi-1,'spruce_planks')
            b.fill(x,73,lo+1,x,74,hi-1,'white_stained_glass_pane')
            # 廊下比妆台低一级。南边贴窗低一格，仍以整条石脚承托。
            b.fill(x,72,mid+1,x,72,hi-1,'white_stained_glass_pane')
            b.fill(x,75,lo+1,x,75,hi-1,'dark_oak_log[axis=z]')
            b.fill(x,72,mid,x,74,mid,'stripped_dark_oak_log')
            for j in range(lo,hi+1):
                for a in range(4314,4319):
                    b.set(a,75,j,'dark_prismarine')
                for a in (4315,4317):
                    b.set(a,76,j,'dark_prismarine_slab')
                b.set(4316,76,j,'prismarine_bricks')
            b.fill(4314,74,mid,4318,74,mid,'dark_oak_log[axis=x]')
            b.set(4317,73,mid,'lantern[hanging=true]')
        for a in (x+1,4318):
            b.fill(a,74,lo,a,74,hi,'dark_oak_log[axis=z]')
    # 扮戏房前后两卷各五间。檐廊原有木柱，不在月台另排一列柱。
    # 补实北穿堂朝院三格前廊，不把前廊地面接成两重墙。
    for a in (4280,4286,4293,4299,4306,4312):
        for j in (1440,1443,1453,1456):
            b.set(a,70,j,'polished_andesite')
            b.fill(a,71,j,a,76,j,WOOD)
        for j in (1440,1453):
            b.fill(a,76,j,a,76,j+3,'dark_oak_log[axis=z]')
            b.set(a,75,j+1,'dark_oak_stairs[half=top,facing=north]')
            b.set(a,75,j+2,'dark_oak_stairs[half=top,facing=south]')
    for j in (1440,1456):
        for l,r in ((4280,4286),(4286,4293),(4293,4299),(4299,4306),(4306,4312)):
            b.fill(l+1,76,j,r-1,76,j,'stripped_mangrove_log[axis=x]')
            b.fill(l+1,75,j,r-1,75,j,'dark_prismarine')
            for a in (l+1,r-1):
                b.set(a,75,j,'warped_planks')
    # 图2-2B-54。两穿堂之间的路在西侧转进回廊。图上另两点无确名，不添器用。
    for z in range(1459,1478):
        for x in range(4292,4301):
            b.set(x,68,z,PAVING if x in (4292,4300) else 'smooth_stone')
    for z in range(1463,1468):
        b.fill(4277,68,z,4292,68,z,PAVING if z in (1463,1467) else 'smooth_stone')
    # 南穿堂两端收短廊，在硬山内侧止梁，避免旧横穿回廊的柱列再落入次间。
    for d in PAIR:
        a=4296+16*d
        b.fill(a,70,1483,a,73,1485,'air')
        b.fill(a,74,1483,a,74,1485,'dark_oak_log[axis=z]')
        for j in (1482,1486):
            b.fill(a,70,j,a,76,j,WOOD)
        for k in (3,10,16):
            a=4296+k*d
            for j in (1480,1488):
                b.set(a,70,j,'polished_andesite')
                b.fill(a,71,j,a,76,j,WOOD)
        for j in (1480,1488):
            for l,r in ((3,10),(10,16)):
                # 遗址图在南堂无居中纵隔，朝外各两格窗，间架和小槛用色推拟。
                a=4296+((l+r)//2)*d
                b.fill(a,72,j,a,74,j,'stripped_dark_oak_log')
                for t in (-1,1):
                    b.fill(a+t,72,j,a+t,74,j,'white_stained_glass_pane')
    # 霞蔚楼北侧穿堂。贴签只给正身，发掘另见前廊（第四册38页）。
    # 遗址图南侧约两格半，取三格柱距，檐下横通。明间一级踏步退进外柱之间。
    line=(4280,4286,4293,4299,4306,4312)
    for a in range(line[0],line[-1]+1):
        end=a in (line[0],line[-1])
        if abs(a-4296)>2:
            b.fill(a,69,1490,a,69,1491,'smooth_stone')
        b.set(a,76,1490,'deepslate_tiles')
        b.set(a,77,1490,'polished_deepslate' if end else 'deepslate_tile_slab')
        b.set(a,76,1491,'polished_deepslate' if end else 'deepslate_tiles')
        b.set(a,76,1492,'deepslate_tile_slab')
        b.set(a,75,1492,'dark_oak_log[axis=x]')
        if end:
            # 山面砌至廊柱。两侧门仍开在正身山墙，直通东西边廊。
            b.fill(a,70,1489,a,74,1490,'white_terracotta')
            b.fill(a,70,1489,a,70,1490,'stone_bricks')
        if a in line:
            b.set(a,70,1491,'polished_andesite')
            b.fill(a,71,1491,a,75,1491,WOOD)
            b.fill(a,75,1489,a,75,1491,'dark_oak_log[axis=z]')
            b.set(a,74,1490,'dark_oak_stairs[half=top,facing=south]')
            b.set(a,74,1492,'dark_oak_stairs[half=top,facing=north]')
        else:
            b.set(a,75,1491,'dark_prismarine')
            if a-1 in line or a+1 in line:
                b.set(a,74,1491,'warped_planks')
    # 留出正中的视线，只在两侧挂灯。
    for a in (4283,4309):
        b.set(a,74,1491,'lantern[hanging=true]')
    # 看戏殿后门的台阶正对一带横向基础。保留旧横廊，仅把西边至东端的折边表现为平石。
    for j in (1337,1338):
        b.fill(4278,68,j,4309,68,j,PAVING if j==1337 else 'stone_bricks')
        b.fill(4295,68,j,4297,68,j,'smooth_stone')
    for a in (4278,4309):
        b.fill(a,68,1336,a,68,1338,'smooth_stone')


def _palace_sides(g):
    """卷3图35、36及第38页。宫门侧门，改建东路两进穿堂和西北值院。"""
    b=g.b
    for i in PAIR:
        # 两翼凹楼的南山墙前各留侧门。垂莲柱头模拟，垂花纹样无考。
        u=1122+15.5*i
        g.entry(u,681,9,tile='green',d=5)
        x,z=P(u,681)
        b.fill(x-1,70,z-3,x+1,74,z+3,'air')
        b.fill(x-1,69,z-6,x+1,69,z+3,'spruce_planks')
        b.fill(x-1,69,z+4,x+1,69,z+4,'stone_brick_stairs[facing=north]')
        for j in PAIR:
            b.fill(x+j*3,74,z+3,x+j*3,76,z+3,WOOD)
            b.set(x+j*3,73,z+3,'chiseled_sandstone')
            b.set(x+j*3,77,z+3,'dark_prismarine')
    # 两穿堂通宽五丈。图10贴样红签不清，北堂进深依四册38页释录一丈六尺五寸，
    # 廊各四尺，进深合十五格半余。两檐柱列贯通，东附一耳。
    g.paving((1138,662.25),(1138,648),r=2)
    # 南堂与北堂间有独院。南堂轴南移八格，距霞蔚楼北檐尚有直通步道。
    g.walk((1132.25,659),(1134,659),tile='green')
    g.walk((1142,659),(1143,659),tile='green')
    g.house(1138,659,33,9,5,style='garden',roof='gable',inside=False)
    g.house(1138,650,33,17,5,style='garden',roof='gable',inside=False)
    for v,t in ((659,4),(650,8)):
        x,z=P(1138,v)
        b.fill(x-4,70,z-t,x+4,75,z+t,'air')
        for i in PAIR:
            a=x+i*3
            b.fill(a,76,z-t,a,76,z+t,'stripped_mangrove_log[axis=z]')
            for j in ((-8,-5,5,8) if t==8 else (-4,4)):
                b.fill(a,70,z+j,a,76,z+j,WOOD)
            L=5 if t==8 else 4
            # 图2-2B-54月台南的两道纵线贴尽间分界，不把明间夹成巷道。
            m=x+i*(10 if t==8 else 3)
            b.fill(m,70,z-L+1,m,74,z+L-1,'spruce_planks')
            b.fill(m,70,z-1,m,74,z+1,'air')
            b.fill(m,75,z-L,m,75,z+L,'dark_oak_log[axis=z]')
            for j in (-2,2):
                b.fill(m,70,z+j,m,75,z+j,'stripped_dark_oak_log')
            if t==8:
                for j in (-4,4):
                    b.fill(m,72,z+j,m,74,z+j,'white_stained_glass_pane')
                b.fill(x+i*3,76,z,x+i*10,76,z,'dark_oak_log[axis=x]')
                b.set(x+i*7,75,z,'lantern[hanging=true]')
            for j in (-L,L):
                b.fill(x+i*4,70,z+j,x+i*4,74,z+j,DARK)
                b.fill(x-2,75,z+j,x+2,75,z+j,'dark_prismarine')
            if t==8:
                b.fill(x+i*4,70,z-6,x+i*15,75,z-6,'air')
                b.fill(x+16*i,70,z-6,x+16*i,75,z-6,'air')
                b.fill(x+16*i,70,z-5,x+16*i,75,z-5,WOOD)
                b.fill(m,70,z-5,m,75,z-5,WOOD)
                b.fill(m,70,z-8,m,75,z-8,WOOD)
                for l,r in ((3,10),(10,16)):
                    for j in range(l+1,r):
                        b.fill(x+i*j,70,z-5,x+i*j,71,z-5,'spruce_planks')
                        b.fill(x+i*j,72,z-5,x+i*j,74,z-5,'white_stained_glass_pane')
                        b.set(x+i*j,75,z-5,DARK)
        for j in (-2,2):
            b.fill(x-3,76,z+j,x+3,76,z+j,'dark_oak_log[axis=x]')
            b.set(x,75,z+j,'lantern[hanging=true]')
    _east_stage_joins(b)
    _play_returns(b)
    _watch_yard(g)
    # 穿堂北廊平接月台南阶。其余三边均保留独立的下院路线。
    x,z=P(1138,650)
    b.fill(x-3,69,z-10,x+3,69,z-9,STONE)
    b.fill(x-3,70,z-10,x+3,70,z-10,'stone_brick_stairs[facing=north]')


def _chun_terrace(b,x,z):
    """样021-23，南出月台正面一阶、两肩各一阶。月台二十米乘六米六，台高两格。"""
    # z 为南檐柱线。原台明通深五十三格，南缘接月台。两肩保留折角。
    b.fill(x-20,69,z+4,x+20,69,z+16,STONE)
    b.fill(x-20,70,z+4,x+20,70,z+16,'smooth_stone')
    for i in PAIR:
        b.fill(x+i*20,70,z+4,x+i*20,70,z+16,PAVING)
        b.fill(x+i*21,70,z+3,x+i*33,70,z+3,PAVING)
    b.fill(x-20,70,z+16,x+20,70,z+16,PAVING)
    # 踏道总长取图上外包线，依遗址台高离散为两个升阶，中段留平踏和两侧垂带。
    def stairs(a,c,dx,dz,facing,w,n):
        for k in range(1,n+1):
            h=70 if k<=n//2 else 69
            u=a+dx*k
            v=c+dz*k
            step=k in (n//2,n-1)
            for j in range(-w,w+1):
                A,C=u+dz*j,v+dx*j
                if h>69:
                    b.set(A,69,C,STONE)
                if abs(j)==w:
                    b.set(A,h,C,'polished_diorite')
                    if not step and k<n:
                        b.set(A,h+1,C,'polished_diorite_slab')
                elif k==n:
                    b.set(A,68,C,PAVING)
                else:
                    b.set(A,h,C,'stone_brick_stairs[facing='+facing+']' if step else 'smooth_stone')
    stairs(x,z+16,0,1,'north',6,9)
    for i in PAIR:
        stairs(x+20*i,z+9,i,0,'east' if i<0 else 'west',3,7)
        b.fill(x+27*i,68,z+8,x+37*i,68,z+10,PAVING)


def _chun_face(b):
    """卷3图17、样076-1。中三间檐下分立隔扇，上有横披，后檐用明玻璃。"""
    x=4232
    # 柱网沿用原柱础。前檐梢、尽间下有槛墙，中间三组开门，不把立面做成连片高玻璃。
    for z in (1416,1375):
        fore=z==1416
        limits=(-32,-23,-14,-6,6,14,23,32)
        for l,r in zip(limits,limits[1:]):
            m=(l+r)//2
            for j in range(l+1,r):
                a=x+j
                # 两次间对月台的门扇分左右收起。北面保留原明间走口。
                opened=abs(j)<=3 or (fore and abs(m)==10 and abs(j-m)<=1)
                flank=abs(j)>14
                if not opened:
                    if not flank:
                        b.fill(a,71,z,a,73,z,'mangrove_planks')
                        if abs(j-m)==2:
                            b.fill(a,71,z,a,78,z,WOOD)
                    else:
                        b.fill(a,71,z,a,72,z,'smooth_sandstone')
                        b.set(a,73,z,'stripped_mangrove_log')
                    if j==m or abs(j-m)==3:
                        b.fill(a,74,z,a,82,z,'mangrove_planks')
                    else:
                        b.fill(a,74,z,a,77,z,'light_gray_stained_glass_pane' if fore else 'glass_pane')
                        b.set(a,78,z,'stripped_mangrove_log')
                elif fore and m:
                    b.fill(a,71,z,a,78,z,'air')
                # 明间保持通高的视线，门头横披下沿高于楼面。
                b.set(a,79,z,'dark_oak_log[axis=x]')
                b.fill(a,80,z,a,81,z,'mangrove_fence' if (j-m)%3 else WOOD)
                b.set(a,82,z,'mangrove_planks')
            if fore:
                # 阑额下分隔扇组，檐口各间彩枋不作拟字。
                for j in range(l+1,r):
                    b.set(x+j,83,1417,'dark_oak_log[axis=x]')
                    if abs(j)>2:
                        b.set(x+j,84,1420,'cyan_terracotta' if abs(j-m)>1 else 'warped_planks')
                for j in (l+1,r-1):
                    b.set(x+j,83,1419,'dark_prismarine_stairs[half=top,facing='+('west' if j<m else 'east')+']')
    # 中央题额仍在原位。乾隆三十五年有镶墙镜记录，挂东尽间为拟。
    for a in (x-2,x+2):
        b.set(a,84,1420,'dark_oak_planks')
    b.fill(4262,73,1407,4262,75,1412,'stripped_dark_oak_log')
    b.fill(4262,74,1408,4262,74,1411,'light_blue_stained_glass')
    b.fill(4263,74,1408,4263,74,1411,'iron_block')


def _chun_hill(b):
    """样021-23。石屏西翼向南厚出，东翼收尖。高低及具体石眼皆拟。"""
    # 只修两翼的露石，旧土芯、中央屏与两条侧径仍在。以不同方向的孔眼代替对称圆孔。
    def ledge(a,c,y,rows):
        for j,row in enumerate(rows):
            for k,s in enumerate(row):
                if s==' ':
                    continue
                i=a+k
                m=('stone','andesite','tuff','mossy_cobblestone')[(k//2+j//3)%4]
                if s=='.':
                    b.fill(i,y+j,c-1,i,y+j,c+1,'air')
                elif s=='+':
                    b.set(i,y+j,c,'andesite_slab')
                else:
                    b.fill(i,y+j,c-1,i,y+j,c+1,m)
    b.fill(4241,76,1456,4251,81,1462,'air')
    ledge(4240,1459,75,('   ###...## ','  ##..##### ',' ###...###  ',
                         '  #####.##  ','   ###      ','   ++       '))
    # 西峰高起，洞额向外挑，东峰石眼偏在峰肩，水平方向留一条细缝。
    ledge(4218,1458,79,('  ####  ','  ####  ','   ###  ','    ++  '))
    ledge(4215,1456,74,('  ##..##',' ###...#','  ##### ','    ++  '))
    b.fill(4219,73,1454,4222,73,1466,'air')
    b.fill(4220,74,1455,4221,74,1464,'air')
    b.fill(4245,73,1454,4248,73,1465,'air')
    b.fill(4243,77,1456,4246,77,1462,'air')
    # 南面看似合拢的片石，转到台上可见内侧阴隙。
    for a,c,h in ((4223,1466,3),(4224,1465,5),(4225,1465,4),(4225,1464,4),
                  (4241,1455,4),(4240,1455,3),(4240,1454,2),(4257,1455,2)):
        b.fill(a,69,c,a,68+h,c,'stone' if a%2 else 'tuff')
        b.set(a,69+h,c,'andesite_slab')
    b.fill(4223,75,1455,4224,78,1455,'tuff')
    b.fill(4223,78,1456,4224,79,1457,'stone')
    b.fill(4224,79,1455,4225,79,1456,'andesite')
    b.set(4225,78,1455,'andesite_slab[type=top]')
    b.fill(4251,73,1455,4252,74,1463,'air')
    b.fill(4250,75,1457,4253,75,1459,'andesite')
    b.fill(4251,76,1457,4252,76,1458,'stone')
    b.set(4251,77,1457,'andesite_slab')


def _chun_clerks(b):
    """样021-23及图91。理心楼与西北跨院之间另有两排小间，明间相通为拟。"""
    # 利用原东西两廊的转角。两排各七间，空出当中的穿行间。
    x=4168
    for z,face in ((1303,'s'),(1316,'n')):
        hall(b,x,69,z,31,7,bays=7,h=5,base=1,roof='gable',style='service',
             facing=face,overhang=1,interior=False)
        for i in PAIR:
            # 两边各以板隔出值宿间，三开间内通。楹下错开户牖，明间与两路均可相达。
            a=x+3*i
            b.fill(a,70,z-2,a,73,z+2,'spruce_planks')
            b.fill(a,70,z-1,a,72,z+1,'air')
            q=z+(3 if face=='s' else -3)
            b.fill(x+9*i-1,70,q,x+9*i+1,72,q,'air')
            # 两个偏门各向小院，不占理心楼的后廊。
            c=z+(5 if face=='s' else -5)
            b.fill(x+9*i-1,69,c,x+9*i+1,69,c,'stone_brick_stairs[facing='+('north' if face=='s' else 'south')+']')
            t=z+(-2 if face=='s' else 2)
            b.fill(x+5*i,70,t,x+13*i,70,t,'spruce_slab')
            b.fill(x+10*i,70,t,x+11*i,70,t,'spruce_planks')
            b.set(x+10*i,71,t,'dark_oak_slab')
        b.fill(x-2,70,z-3,x+2,73,z+3,'air')
    for z,face in ((1298,'south'),(1308,'north'),(1311,'south')):
        b.fill(x-2,69,z,x+2,69,z,'stone_brick_stairs[facing='+face+']')
        b.fill(x-2,70,z,x+2,73,z,'air')
    # 不在两座共用的台面上夹一条落地级。东西两头各接回一段旧廊。
    b.fill(x-2,69,1320,x+2,69,1321,'smooth_stone')
    b.fill(x-2,70,1320,x+2,73,1321,'air')
    for a,f in ((4151,'west'),(4187,'east')):
        b.fill(a,69,1309,a,69,1311,'stone_brick_stairs[facing='+f+']')
    b.fill(4151,68,1309,4187,68,1311,'andesite')
    b.fill(4163,68,1296,x+1,68,1298,'andesite')


def _desheng_north(b):
    """样021-23厅后石线与图2-2B-54北端乱石蹬。地形只容短折，不填岸水。"""
    # 阶口与前明间对中，靠北岸后沿坡势偏西。旧厅后三格石台只下凿当中一段。
    for k in range(3):
        z=1232-k
        y=75-k
        b.fill(4231,68,z,4233,y-1,z,'stone')
        b.fill(4231,y,z,4233,76,z,'air')
        b.fill(4231,y,z,4233,y,z,'stone_brick_stairs[facing=south]')
    # 上一段最后一级接三格回身台。西向一段在岸顶，止于露石，不加船埠。
    for x in range(4224,4235):
        top=72-max(0,min(4,4231-x))
        for z in range(1228,1231):
            if x>4230 and z==1230:continue
            b.fill(x,67,z,x,top-1,z,'stone')
            b.fill(x,top,z,x,75,z,'air')
            if 4227<=x<=4230:
                b.set(x,top+1,z,'stone_brick_stairs[facing=east]')
                b.set(x,top,z,'stone')
            else:
                b.set(x,top,z,'polished_andesite' if (x+z)%3 else 'stone')
    # 两侧石肩收在既有陆地上。转折南边护住台明，北缘压低，向湖上透景。
    for x in range(4223,4236):
        z=1228 if x<=4230 else 1227
        h=69 if x<4227 else min(73,70+x-4227)
        b.fill(x,67,z,x,h-1,z,'tuff')
        b.set(x,h,z,'andesite_slab' if x%3 else 'andesite')
    for a,z,h in ((4234,1228,73),(4234,1229,74),(4235,1229,73),(4236,1229,71),
                  (4231,1227,72),(4223,1229,69),(4223,1230,70)):
        b.fill(a,67,z,a,h-1,z,'andesite')
        b.set(a,h,z,'tuff')
    # 图上两侧皆为石脚，西端绕向山面。只在已核陆格露出几层压脚，水线上不伸台。
    ledges=((1237,4216,(70,72)),(1236,4216,(69,71)),(1235,4216,(68,71)),
            (1234,4216,(69,73)),(1233,4216,(70,72)),(1232,4216,(70,71)),
            (1231,4216,(69,72)),(1230,4217,(70,72)),
            (1229,4218,(69,71,73,72,70)),(1228,4219,(68,69,69,68)),
            (1229,4237,(70,72,72,71,71,70,72,73,72,70)),
            (1228,4236,(69,71,70,70,69,68,70,71,71,69)),
            (1227,4236,(68,69,68,69,68)),(1227,4242,(69,70,69)),
            (1226,4232,(69,70,70,69)),(1225,4233,(68,68)),
            (1230,4246,(72,70)),(1231,4247,(71,69)),(1232,4247,(70,69)))
    for c,l,profile in ledges:
        for a,h in enumerate(profile,l):
            q=(a+2*c)%5
            b.fill(a,67,c,a,h-1,c,'tuff' if q<2 else 'stone')
            b.set(a,h,c,('andesite','cobblestone_slab','andesite_slab','tuff','stone')[q])

    # 踏道与石座相接，边角不悬。侧栏收在檐柱，中央向北开口。
    for i in PAIR:
        a=4232+2*i
        b.fill(a,76,1232,a,76,1233,'smooth_stone')
        b.set(a,77,1233,'mangrove_fence')
        b.set(a,77,1232,'smooth_stone_slab')


def _desheng_pass(b):
    """卷4图2-2B-54与样021-23。北院门出雨道西折，山上敞厅平座与侧廊相通。"""
    x,z=4232,1239
    # 山口之外是潭岸。承台仍收在北岸转折以南，不展入水面。
    for j in range(-9,11):
        w=14 if -8<=j<=8 else 13
        b.fill(x-w,66,z+j,x+w,73,z+j,'stone')
        for s in PAIR:
            b.fill(x+s*w,68,z+j,x+s*w,72,z+j,'tuff' if (j//3)%2 else 'andesite')
    for i in range(-13,14):
        b.fill(x+i,69,z-9,x+i,73,z-9,('tuff','stone','andesite')[(i//3)%3])
    # 图见三间，厅南北皆可观景。去原楼板及室内梯。侧、前、后通廊靠柱间坐槛收边。
    hall(b,x,75,z,23,13,bays=3,levels=1,base=1,style='study',h=9,roof='juan',tile='gray',overhang=3,interior=False)
    b.fill(x-13,74,z-9,x+13,74,z+9,STONE)
    b.fill(x-13,75,z-9,x+13,75,z+9,'smooth_stone')
    b.fill(x-11,75,z-6,x+11,75,z+6,'spruce_planks')
    b.fill(x-11,76,z-6,x+11,82,z+6,'air')
    # 侧间稍宽，明间略收。旧七、八、七格梁架的两道中梁及悬灯向内各移一格。
    for side in PAIR:
        b.fill(x+4*side,83,z-6,x+4*side,83,z+6,'air')
        for c in (z-7,z+7):
            for j in (3,4,5):
                for y in (81,82,83):
                    b.set(x+(j-1)*side,y,c,b.get(x+j*side,y,c) or 'air')
            b.fill(x+5*side,81,c,x+5*side,83,c,'air')
    cols=(-11,-3,3,11)
    for j in (-6,-3,3,6):
        b.fill(x-11,82,z+j,x+11,82,z+j,'dark_oak_log[axis=x]')
        for i in cols:
            if abs(j)==3:
                continue
            a,c=x+i,z+j
            b.fill(a,76,c,a,82,c,WOOD)
            b.set(a,76,c,'smooth_stone')
            b.set(a,81,c,'dark_prismarine')
            for h in PAIR:
                if -11<i+h<11:
                    b.set(a+h,81,c,'dark_oak_stairs[half=top,facing='+('west' if h>0 else 'east')+']')
    for i in cols:
        b.fill(x+i,83,z-6,x+i,83,z+6,'dark_oak_log[axis=z]')
    # 图2-2B-54四角方础大于檐内两柱的础，侧缝只见连带。檐下以八处主支点表达。
    for i in PAIR:
        a=x+11*i
        b.fill(a,76,z-5,a,76,z+5,'dark_oak_slab[type=top]')
        b.fill(a,77,z-5,a,77,z+5,'mangrove_fence')
        b.fill(a,82,z-6,a,82,z+6,'dark_oak_log[axis=z]')
        for j in (-3,3):
            # 内部横梁上承屋面，两山用短垂头收口，不另加四座落地大础。
            b.fill(a,78,z+j,a,80,z+j,'air')
            b.set(a,81,z+j,'dark_prismarine')
            b.set(x+i*9,81,z+j,'stripped_dark_oak_log')
            b.set(x+i*9,80,z+j,'lantern[hanging=true]')
        for d in PAIR:
            c=z+d*6
            b.fill(a-1,75,c-1,a+1,75,c+1,'polished_andesite')
            b.fill(x+i*3,75,c-1,x+i*3,75,c+1,'smooth_stone')
            b.fill(x+i*4,76,c,x+i*10,76,c,'dark_oak_stairs[facing='+('north' if d<0 else 'south')+']')
            b.fill(x+i*4,77,c,x+i*10,77,c,'mangrove_fence')
            # 四角柱根向两条廊边伸出，台外仍有平走的石边。
            b.set(a+i,76,c,'smooth_stone_slab')
            b.set(a,76,c+d,'smooth_stone_slab')
            b.set(a,80,c+d,'dark_oak_stairs[half=top,facing='+('north' if d>0 else 'south')+']')
            b.set(a+i,80,c,'dark_oak_stairs[half=top,facing='+('west' if i>0 else 'east')+']')
    # 匾据卷570页118与样图题签，仅取题名。厅内承匾梁具体一缝未定。
    b.fill(x-2,81,z-3,x+2,81,z-3,DARK)
    b.plaque(x,81,z-2,'得勝概')
    # 山脚沿原水边收，厅南面墙脚退到石坡。保留旧东肩，西肩被折道切成两束。
    _court_ribs(b,((4216,1246,7,9,5),(4249,1244,7,8,6),(4210,1255,7,10,7),
                   (4223,1255,9,9,7),(4236,1255,10,8,7),(4243,1259,10,8,7),
                   (4206,1265,7,8,7),(4229,1266,10,9,6),(4236,1272,9,8,7),
                   (4213,1275,8,9,7),(4218,1281,10,9,5),(4236,1283,8,6,4)))
    # 石蹬道的去向取自发掘图，坡高、石级与接坪处理推定。折处留出可回身的宽度。
    line=((4232,1296),(4232,1291),(4225,1285),(4220,1280),(4213,1275),
          (4211,1269),(4211,1266),(4215,1262),(4227,1256),(4229,1253),(4232,1251),(4232,1249))
    rows={}
    for h,k in zip(line,line[1:]):
        for a,c in _trace(*h,*k):
            rows.setdefault(c,[]).append(a)
    for c,xx in rows.items():
        a=min(xx)-2
        e=max(xx)+2
        # 两道平台之间的短向蹬，石纹方向沿着坡脚各自分片。
        tread=(1290,1284,1278,1271,1263,1256,1250)
        floor=68+sum(c<=v for v in tread)
        for t in range(a-1,e+2):
            b.fill(t,68,c,t,floor,c,'stone')
            b.fill(t,floor+1,c,t,80,c,'air')
            if t<a or t>e:
                b.set(t,floor,c,'tuff' if c%4 else 'andesite')
                if c not in (1296,1249) and (c+t//2)%4:
                    b.set(t,floor+1,c,'andesite_slab' if c%3 else 'cobblestone')
            elif c in tread:
                b.set(t,floor,c,'stone_brick_stairs[facing=north]')
            else:
                b.set(t,floor,c,('andesite','smooth_stone','polished_andesite','stone')[(c+t//3)%4])
    _desheng_north(b)
    # 宫墙至两边回廊。门两侧北墙脚走河卵石雨道，廊内另有东西走口。
    for i in PAIR:
        edge=x+38*i-(1 if i<0 else 0)
        wall(b,x+5*i,69,1302,edge,1302,height=5,color='white')
        b.fill(x+5*i,68,1302,edge,68,1302,STONE)
        for a in range(6,38):
            for c in (1299,1300,1301):
                b.set(x+i*a,68,c,('cobblestone','gravel','andesite','gravel','cobblestone')[(a+2*c)%5])
                if 6<a<37:
                    b.fill(x+i*a,69,c,x+i*a,71,c,'air')
    hall(b,x,69,1302,9,9,bays=1,base=1,h=7,roof='juan',style='garden',interior=False,overhang=1)
    for i in PAIR:
        b.fill(x+i*4,70,1298,x+i*4,74,1306,WOOD)
        b.fill(x+i*4,70,1299,x+i*4,73,1305,'white_terracotta')
        b.fill(x+i*3,70,1300,x+i*3,74,1303,'mangrove_planks')
        b.fill(x+i*3,71,1301,x+i*3,71,1302,'dark_oak_log[axis=z]')
        b.fill(x+i*3,70,1303,x+i*3,74,1303,WOOD)
    b.fill(x-2,70,1297,x+2,74,1307,'air')
    b.fill(x-3,75,1303,x+3,75,1303,'dark_oak_log[axis=x]')
    b.fill(x-2,69,1296,x+2,69,1296,'stone_brick_stairs[facing=south]')
    # 与北抱厦踏步只隔一格，作平接石，避免背对踏步相咬。
    b.fill(x-3,69,1308,x+3,69,1308,'smooth_stone')
    # 样021-23第五进两排之间东头有短画，仍作现有廊口，不在北墙另开旁门。
    # 北墙与西边墙交点原缺一格。由夹道下东檐，沿北抱厦后的窄巷抵门台西侧。
    b.fill(4195,69,1307,4195,69,1309,'stone_brick_stairs[facing=west]')
    b.fill(4196,68,1307,4227,68,1308,'andesite')
    b.fill(4227,68,1305,4228,68,1308,'andesite')
    b.fill(4226,69,1305,4226,69,1307,'stone_brick_stairs[facing=east]')
    b.set(4228,69,1308,'stone_brick_stairs[facing=east]')


def _tie_gallery(b):
    """样021-23第二进，遗址图2-2B-54。两横廊之间西十三跨，东路参校柱础。"""
    # 两处原廊的屋脊与横廊不动。各侧轴间通宽约二米。参卷3图16，面院敞，石面向廊心。
    axes=(1413,1417,1421,1425,1430,1434,1438,1442,1446,1450,1454,1458,1463,1467)
    for i in PAIR:
        x=4232+i*41
        stone=x+2*i
        rail=x-2*i
        face='east' if i<0 else 'west'
        inner='west' if i<0 else 'east'
        b.fill(x-3,70,1413,x+3,74,1467,'air')
        b.fill(x-3,69,1413,x+3,69,1467,STONE)
        for a in (stone,rail):
            b.fill(a,74,1413,a,74,1467,'dark_oak_log[axis=z]')
        for n,c in enumerate(axes):
            b.fill(x-3,74,c,x+3,74,c,'dark_oak_log[axis=x]')
            for a in (stone,rail):
                b.set(a,70,c,'smooth_stone')
                b.fill(a,71,c,a,72,c,'stripped_warped_stem')
                b.set(a,73,c,'dark_prismarine')
                b.set((x+a)//2,73,c,'dark_oak_stairs[half=top,facing='+('west' if a<x else 'east')+']')
            if not n%2:
                b.set(x,73,c,'lantern[hanging=true]')
        for n,(a,c) in enumerate(zip(axes,axes[1:])):
            # 横廊穿入及石山两角有走口。档文只落实到北一间前檐槛墙，背墙不单凿空。
            if n in (3,12):
                b.fill(rail-i,69,a+1,rail-i,69,c-1,'stone_brick_stairs[facing='+inner+']')
                if n==12:
                    b.fill(stone+i,69,a+1,stone+i,69,c-1,'stone_brick_stairs[facing='+face+']')
                continue
            if n!=4:
                b.fill(rail,70,a+1,rail,70,c-1,'mangrove_fence')
                b.fill(rail,71,a+1,rail,71,c-1,'mangrove_slab')
            else:
                b.fill(rail-i,69,a+1,rail-i,69,c-1,'stone_brick_stairs[facing='+inner+']')
            # 后衬砖墙，勒脚一层。石面以向外露出的半阶边缘分层，一跨不等于一块原石。
            b.fill(stone+i,70,a+1,stone+i,73,c-1,STONE)
            b.fill(stone,70,a+1,stone,70,c-1,'polished_andesite')
            for y in (71,72,73):
                # 图16可辨三行，每行在两柱之间再有一道直缝。仅转译分隔，不按此倒推原石数。
                for t in range(a+1,c):
                    if t==(a+c)//2:
                        b.set(stone,y,t,'polished_blackstone_wall')
                        b.set(stone+i,y,t,'polished_blackstone')
                    else:
                        b.set(stone,y,t,'polished_deepslate_stairs[half=top,facing='+inner+']')



def _tie_returns169(b):
    """样021-23与图2-2B-54。保持十三跨原轴，两处穿口借旧踏道；不以拓册排石次。"""
    for i in PAIR:
        x=4232+i*41
        rail=x-2*i
        face=x+2*i
        back=x+3*i
        # 卷3文件37注三。只在北一间檐下收低墙，以朝院一边为前檐是取拟。
        # 西拆不作透孔。颜色只示拆补和添安的区别，不能据以指认具体一版。
        b.fill(rail,70,1414,rail,70,1416,STONE)
        b.set(rail,70,1415,PAVING if i<0 else 'polished_deepslate')
        # 两边各有十一段整石壁。借南走口以南到原转角柱间的一段收末组。
        # 不另立柱、不把两道穿口堵成墙。石槽转接位置和三行中分为复原推拟。
        b.fill(back,70,1467,back,73,1472,STONE)
        b.fill(face,70,1468,face,70,1472,PAVING)
        b.fill(face,74,1468,face,74,1472,'dark_oak_log[axis=z]')
        toward='west' if i<0 else 'east'
        for y in (71,72,73):
            b.fill(face,y,1468,face,y,1472,'polished_deepslate_stairs[half=top,facing='+toward+']')
            b.set(face,y,1470,'polished_blackstone_wall')
            b.set(back,y,1470,'polished_blackstone')



def _chun_rear(b):
    """样076-1下层依表三续。梢间梯北面东宝座与仙楼南北向两座分开。"""
    # 西梢间后段原有通用卷案。东缝敞开，背后槛窗和座前落地罩正相对。
    b.fill(4211,71,1380,4215,73,1381,'air')
    b.fill(4218,71,1378,4218,75,1381,'air')
    b.fill(4209,71,1377,4209,75,1382,'stripped_dark_oak_log')
    b.fill(4209,73,1378,4209,74,1381,'glass_pane')
    b.fill(4209,72,1378,4209,72,1381,'stripped_mangrove_log')
    b.fill(4210,71,1378,4212,71,1381,DARK)
    b.fill(4210,72,1378,4210,72,1381,'dark_oak_stairs[facing=west]')
    b.fill(4211,72,1378,4212,72,1381,'brown_carpet')
    b.fill(4213,71,1379,4213,71,1380,'dark_oak_stairs[facing=west]')
    b.fill(4216,75,1377,4216,75,1382,'dark_oak_log[axis=z]')
    for c in (1377,1382):
        b.fill(4216,71,c,4216,74,c,'stripped_dark_oak_log')
        b.set(4216,74,c,'mangrove_planks')
        b.set(4216,74,c+(1 if c==1377 else -1),
              'dark_oak_stairs[half=top,facing='+('north' if c==1377 else 'south')+']')
    # 尽间后内柱稍北与后金柱稍南各有收束。夹道北折，可沿书格一直走到后窗。
    for a,c in ((4203,1390),(4201,1378)):
        b.fill(a,75,c,4208,75,c,'dark_oak_log[axis=x]')
        for i,j in ((a,1),(4208,-1)):
            b.fill(i,71,c,i,74,c,'stripped_dark_oak_log')
            b.set(i,74,c,'mangrove_planks')
            b.set(i+j,74,c,'dark_oak_stairs[half=top,facing='+('west' if j>0 else 'east')+']')
            b.fill(i,72,c,i,73,c,'dark_oak_fence')
        b.fill(a+2,74,c,4206,74,c,'dark_oak_slab[type=top]')
    # 书格分仓及封函为陈设示意。闭端用木骨，书格仍朝东，不画题签。
    for c in (1383,1388):
        b.fill(4202,73,c,4202,73,c+3,'dark_oak_log[axis=z]')
        for j in (0,2):
            b.set(4202,72,c+j,'blue_terracotta')
            b.set(4202,74,c+j,'light_gray_terracotta' if j==2 else 'blue_terracotta')
        b.set(4202,72,c+3,'smooth_sandstone')
        b.set(4202,74,c+1,'smooth_sandstone')
    # 东尽间前内柱槛窗，对应西尽间双门夹道。端部留绕行，座床与东梯之间不加过道。
    b.fill(4255,75,1402,4264,75,1402,'dark_oak_log[axis=x]')
    b.fill(4258,71,1402,4263,72,1402,DARK)
    b.fill(4259,72,1402,4262,72,1402,'stripped_mangrove_log[axis=x]')
    b.fill(4258,73,1402,4263,74,1402,'glass_pane')
    for a in (4258,4263):
        b.fill(a,71,1402,a,74,1402,'stripped_dark_oak_log')
    # 三友轩大玻璃见卷4页198。借西次间床前西山窗以深浅异色作意，中间少著色，北窗眺石仍用明玻璃。
    for j,row in enumerate(('  l  p ',' g lg w','g gg  p','  g  l ')):
        for t,v in enumerate(row):
            m={'p':'pink_stained_glass_pane','l':'lime_stained_glass_pane',
               'g':'green_stained_glass_pane',' ':'glass_pane','w':'white_stained_glass_pane'}[v]
            b.set(4170,75-j,1392+t,m)
    b.fill(4170,76,1391,4170,76,1399,'dark_oak_log[axis=z]')
    for c in (1391,1399):
        b.fill(4170,72,c,4170,75,c,'stripped_spruce_log')


def _chun_edges(b):
    """图2-2B-54。轩前石山两端近抵廊边，东半向月台凸出。"""
    _court_ribs(b,((4202,1457,5,4,5),(4199,1459,4,4,3),(4202,1461,4,4,4),
                   (4261,1459,5,4,5),(4265,1457,5,4,3),(4265,1461,4,4,4),
                   (4238,1453,6,6,5),(4236,1450,6,5,6),(4241,1451,5,6,6),
                   (4224,1453,5,4,4)))
    # 造一层卧石和侧伸的鼻梁。保留两条过石山的旧路与身高位置的漏眼。
    for a,c,k in ((4199,1458,3),(4264,1458,2),(4237,1449,5)):
        b.fill(a-1,69+k,c-1,a+2,69+k,c+1,'tuff')
        b.fill(a+1,69,c,a+2,68+k,c+1,'andesite')
        b.fill(a-1,70+k,c,a+1,70+k,c,'stone')
        b.fill(a-2,70,c-4,a-1,68+k,c+4,'air')
        b.fill(a-3,69,c,a-3,69+k,c+1,'stone')
        b.fill(a-2,69+k,c,a-2,69+k,c+1,'andesite')
    for a in (4228,4235):
        for t in range(1445,1464):
            # 东路在石束收颈前向西让一格，保持北端疏通。
            v=a if a<4232 or t>=1454 else a-1
            b.fill(v,69,t,v+1,71,t,'air')
            b.fill(v,68,t,v+1,68,t,'andesite')
    # 怪松与两株地栽梅见卷4页198。只取数量与庭院位置；不把季节性花罩当固定建筑。
    for a,c,i in ((4210,1442,-1),(4253,1441,1)):
        b.fill(a-1,68,c-1,a+1,68,c+1,'coarse_dirt')
        b.fill(a,69,c,a,71,c,'dark_oak_log')
        for j,k,h in ((2*i,0,75),(-i,2,73),(0,-2,74),(-2*i,-1,74)):
            b.branch(a,70,c,a+j,h,c+k,'dark_oak_log')
            b.branch(a+j,h,c+k,a+j+i,h+1,c+k,'dark_oak_log')
            b.set(a+j,h+1,c+k,'dark_oak_log')
            for s,t in ((0,-1),(0,1),(-1,0),(1,0),(0,0)):
                y=h+1+(s==0 and t==0)
                if b.get(a+j+s,y,c+k+t) in (None,'air'):
                    b.set(a+j+s,y,c+k+t,'cherry_leaves[persistent=true]')
    b.set(4213,68,1453,'coarse_dirt')
    b.fill(4213,69,1453,4213,74,1453,'spruce_log')
    b.branch(4213,74,1453,4210,78,1451,'spruce_log')
    for a,c,h in ((4207,1450,79),(4212,1448,78),(4211,1451,82)):
        b.branch(4210,78,1451,a,h,c,'spruce_log')
        for j in range(-3,4):
            for k in range(-2,3):
                if j*j+2*k*k<=10:
                    b.set(a+j,h+1,c+k,'spruce_leaves[persistent=true]')
                if j*j+2*k*k<=5:
                    b.set(a+j,h+2,c+k,'spruce_leaves[persistent=true]')
    # 西北值院。雨道沿南界横过厢房前，正房明间一支南下，东头斜收。
    # 西厢前与横雨道接成一折。图2-2B-54南界近直，北边在引道以东折向南。
    for c in range(1289,1297):
        end=4167+round((c-1289)*1.4)
        for a in range(4140,end+1):
            b.set(a,68,c,('cobblestone','gravel','andesite','cobblestone','andesite')[(a+c*2)%5])
        b.set(end,68,c,'stone')
    b.fill(4155,68,1281,4157,68,1289,'andesite')
    b.fill(4139,68,1296,4177,68,1296,STONE)
    b.fill(4139,68,1289,4140,68,1307,'andesite')
    b.fill(4140,68,1297,4140,68,1308,'stone')


def _han_rain_paths(b):
    """图2-2B-54。过宫门先宽后窄，横道以配殿明间对中。"""
    # 图尺180像素合40格。中心雨道42、东西雨道41、影壁旁111像素。
    # 方砖地与条石边的色差用来辨认分界，不把门外的蒙古包花砖移进内院。
    x=4232
    for z in range(1500,1563):
        for u in range(-36,37):
            if b.get(x+u,69,z) not in (None,'air'):
                continue
            a,d=abs(u),abs(z-1532)
            side=4 if z<1532 else 12
            if d<4 or a<side:
                stone='smooth_stone'
            elif d==4 or a==side:
                stone=PAVING
            else:
                stone='andesite'
            b.set(x+u,68,z,stone)
    # 露出的凸缘宽约十一格。保留原高差，条石散水由西向里多出一级宽度。
    for i,run in ((-1,5),(1,4)):
        a=x+i*36
        for s in range(run):
            u=a-s*i
            b.fill(u,68,1527,u,68,1537,'smooth_stone')
            for d in (-5,5):
                b.set(u,68,1532+d,PAVING)
        for d in (-4,4):
            b.set(a,69,1532+d,'stone_brick_stairs[facing='+('west' if i<0 else 'east')+']')
        for d in (-5,5):
            b.fill(a,69,1532+d,a+i,69,1532+d,'smooth_stone')
            b.set(a,70,1532+d,SLAB)
            b.set(a-i,69,1532+d,'smooth_stone_slab')


def _chengbo(g):
    """澄波夕照。图 2-2B-54 的两列四础、短廊和西面石带，图 10 西路山口。"""
    b=g.b
    x,z=P(1096,652)
    # 柱心南北 20 格，进深 8 格。山墙南北收口，短廊不伸进明间。
    hall(b,x,69,z,21,9,bays=3,base=1,h=8,style='garden',facing='w',
         roof='juan_xie',tile='gray',overhang=2,interior=False)
    g.walk((1097,652),(1101,652))
    b.fill(4132,70,1453,4144,74,1459,'air')
    # 图 38 的浅色台唇。东西两面中间与山口、穿堂门平接。
    b.fill(x-5,69,z-11,x+5,69,z+11,'polished_diorite')
    b.fill(x-4,69,z-10,x+4,69,z+10,'smooth_stone')
    b.fill(x-3,69,z-9,x+3,69,z+9,'spruce_planks')
    for i in PAIR:
        a=x+4*i
        # 复原画仅能看见浅色窗带。西槛下收一格，左右分置木扇，靠湖留透空。
        # 东槛上提一格。格心和阑板形制均取意，不据此判定原玻璃种类。
        for s in PAIR:
            for j in range(5,10):
                c=z+j*s
                b.set(a,70,c,'stripped_spruce_log[axis=z]')
                b.fill(a,71,c,a,73,c,'white_stained_glass_pane')
                if i>0:
                    b.set(a,71,c,'spruce_planks')
                if j==7:
                    b.fill(a,71,c,a,73,c,'dark_oak_log')
                b.set(a,74,c,'dark_oak_fence')
                if i<0 and j in (6,8):
                    b.set(a,71,c,'air')
                    b.set(a,72,c,'air')
                    b.set(a,73,c,'spruce_trapdoor[half=top,facing=west,open=false]')
            for j in (4,10):
                c=z+j*s
                b.set(a,70,c,'chiseled_quartz_block')
                b.fill(a,71,c,a,74,c,WOOD)
            # 端间内侧的矮槛和凳面不进过路明间。
            if i<0:
                b.fill(x-3,70,z+6*s,x-3,70,z+8*s,'spruce_slab')
            c=z+10*s
            b.fill(x-3,70,c,x+3,70,c,'polished_andesite')
        b.fill(a,74,z-3,a,74,z+3,'dark_oak_fence')
        b.fill(a,75,z-3,a,75,z+3,'warped_planks')
        b.fill(a,76,z-4,a,76,z+4,'dark_oak_log[axis=z]')
        for s in PAIR:
            b.set(a,73,z+s*3,'dark_oak_stairs[half=top,facing='+('south' if s>0 else 'north')+']')
    for s in PAIR:
        b.fill(x-4,76,z+s*4,x+4,76,z+s*4,'dark_oak_log[axis=x]')
    # 廊首借东檐下的横枋，末跨向旧穿堂门收。廊底轴分 5、5、4 格。
    # 交口两侧的窄斜边是由七格廊地接至五格门地的取整。
    for a in range(4133,4145):
        w=3 if a<4144 else 2
        b.fill(a,69,z-w,a,69,z+w,'smooth_stone')
        for s in PAIR:
            t=z+s*w
            b.set(a,69,t,'polished_diorite')
            b.set(a,74,t,'dark_oak_log[axis=x]')
            if w==3:
                b.set(a,75,t,'deepslate_tiles')
                b.set(a,75,t+s,'deepslate_tile_slab')
                if a in (4137,4142):
                    b.set(a,70,t,'smooth_stone')
                    b.fill(a,71,t,a,72,t,WOOD)
                    b.set(a,73,t,'dark_prismarine')
                    b.set(a,74,t+s,'spruce_stairs[half=top,facing='+('north' if s>0 else 'south')+']')
                    b.set(a,73,t-s,'dark_oak_stairs[half=top,facing='+('south' if s>0 else 'north')+']')
        if a in (4137,4142):
            b.fill(a,74,z-2,a,74,z+2,'dark_oak_log[axis=z]')
            b.set(a,73,z,'lantern[hanging=true]')
    # 石带在图 10 向西分簇及岸，遗址图有两端残石。保留原水线和榭西观景点。
    # 以半格为一个高度单位逐行录入推拟轮廓，中央避让人眼，近水处收低。
    def stones(a,c,rows):
        for j,row in enumerate(rows):
            for i,k in enumerate(row):
                if k=='.':
                    continue
                u,t=a+i,c+j
                h=int(k)
                material=('andesite','stone','tuff','stone','andesite')[(u+2*t)//2%5]
                b.set(u,68,t,material)
                for n in range(h//2):
                    b.set(u,69+n,t,material if n or h<5 else 'tuff')
                if h%2:
                    b.set(u,69+h//2,t,'andesite_slab' if material=='andesite' else 'stone_slab')
    stones(4106,1450,('...............1.',
                      '.12.........11243',
                      '.2541....1252.264',
                      '1243321.1431..232',
                      '..1.121231....1..',
                      '...1.............'))
    stones(4106,1457,('212..............',
                      '5641....1....1531',
                      '14341..3431125753',
                      '..121.135631.1322',
                      '.......1232.....1'))
    stones(4123,1440,('....12....','..124321..','..2755641.',
                      '...244571.','......32..'))
    stones(4125,1468,('..121..','.253431','..1431.','....1..'))
    # 断续石脚之间留草隙，平处只铺散石。靠水一端按原岸坡止步，不伸到航道。
    for i,ends in enumerate(((-1,0),(-1,0),(-1,0),(0,1),(0,2),(-1,1),(-1,0),
                             (-1,0),(-1,1),(-2,1),(-2,1),(-2,0),(-1,1),(-2,1),
                             (-1,1),(-1,1))):
        for d in range(ends[0],ends[1]+1):
            if b.get(4107+i,69,z+d) is None:
                b.set(4107+i,68,z+d,('stone','andesite','tuff')[(i//2+d)%3])


def _hanguang_gate(b):
    """西路第二进的垂花门。图10南横廊中部一座，非含经堂宫门外的小门。"""
    # 西廊穿堂门只占交点一间。东西有三段短廊到水榭，原先的三间门楼把南北封死。
    b.fill(4146,70,1452,4150,74,1460,'air')
    b.fill(4146,69,1454,4150,69,1458,'smooth_stone')
    b.fill(4151,69,1455,4151,69,1457,'stone_brick_stairs[facing=west]')
    for a in (4146,4150):
        for z in (1454,1458):
            b.set(a,70,z,'smooth_stone')
            b.fill(a,71,z,a,73,z,WOOD)
            b.fill(a,74,z,4148,74,z,'dark_oak_log[axis=x]')
        b.fill(a,74,1452,a,74,1460,'dark_oak_log[axis=z]')
        b.fill(a,73,1455,a,73,1457,'dark_prismarine')
        for z in (1455,1457):
            b.set(a,72,z,'dark_oak_stairs[half=top,facing='+('north' if z==1455 else 'south')+']')
    b.fill(4146,74,1456,4150,74,1456,'dark_oak_log[axis=x]')
    b.set(4148,73,1456,'lantern[hanging=true]')
    x,z=4168,1476
    # 门台南北出廊，檐下仍可东西横穿。两翼各四跨，东接折廊，西去穿堂门。
    b.fill(4151,70,z-2,4187,74,z+2,'air')
    b.fill(x-4,75,z-3,x+4,76,z+3,'air')
    hall(b,x,69,z,9,7,bays=1,base=1,style='garden',tile='green',h=8,
         roof='juan_xie',overhang=2,interior=False)
    b.fill(x-4,70,z-1,x+4,74,z+1,'air')
    b.fill(x-1,70,z-4,x+1,74,z+4,'air')
    b.fill(x-1,69,z-3,x+1,69,z+3,'smooth_stone')
    for a0,a1,posts in ((4150,4164,(4153,4157,4161)),(4172,4188,(4176,4180,4184))):
        for c in (z-2,z+2):
            b.fill(a0,74,c,a1,74,c,'dark_oak_log[axis=x]')
        for a in posts:
            b.fill(a,74,z-2,a,74,z+2,'dark_oak_log[axis=z]')
            for s in PAIR:
                b.set(a,70,z+2*s,'smooth_stone')
                b.fill(a,71,z+2*s,a,72,z+2*s,WOOD)
                b.set(a,73,z+2*s,'dark_prismarine')
                b.set(a,73,z+s,'dark_oak_stairs[half=top,facing='+('south' if s>0 else 'north')+']')
        b.set(posts[1],73,z,'lantern[hanging=true]')
    for i in PAIR:
        a=x+4*i
        b.fill(a,75,z-3,a,75,z+3,'dark_oak_log[axis=z]')
        for s in PAIR:
            b.set(a,70,z+2*s,'smooth_stone')
            b.fill(a,71,z+2*s,a,73,z+2*s,WOOD)
            b.fill(a,70,z+3*s,x+2*i,74,z+3*s,'mangrove_planks')
            b.fill(a,71,z+3*s,a,74,z+3*s,WOOD)
            b.set(a,70,z+3*s,'smooth_stone')
            b.fill(x+3*i,71,z+3*s,x+3*i,73,z+3*s,'dark_oak_fence')
            b.set(x+i,74,z+3*s,'dark_oak_stairs[half=top,facing='+('east' if i>0 else 'west')+']')
            b.set(a,69,z+5*s,'smooth_stone_slab')
        # 垂柱只落在南侧门脸。颜色与垂莲下端取意，图中没有花样详图。
        b.fill(x+3*i,74,z+4,x+3*i,76,z+4,WOOD)
        b.set(x+3*i,73,z+4,'chiseled_sandstone')
        b.set(x+3*i,72,z+4,'dark_oak_slab[type=top]')
    # 样021-23与图91均在敞院南部画一小组石，遗址图所留痕迹不取作亭基。
    # 压低峰线，不堵东西穿堂门。院地两边绕行，和涵光室背后的洞山分开。
    for zc,l,r in ((1459,-3,0),(1460,-4,3),(1461,-3,4),(1462,-1,2)):
        for j in range(l,r+1):
            b.set(x+j,69,zc,'andesite' if (j+zc)%3 else 'tuff')
    b.fill(4165,70,1459,4166,70,1460,'stone')
    b.set(4165,71,1460,'andesite_slab')
    b.fill(4168,70,1461,4171,70,1461,'andesite')
    b.fill(4170,70,1460,4170,71,1460,'tuff')
    b.set(4170,71,1461,'stone')
    b.set(4171,71,1461,'andesite_slab')
    b.set(4172,70,1461,'stone_slab')
    b.set(4166,69,1457,'andesite_slab')
    b.set(4170,69,1457,'tuff')


def _west_mountain_rooms(b):
    """西路第三进。图 021-23、长春园全图准底、遗址图 2-2B-54。"""
    post='stripped_warped_stem'
    sill='stripped_spruce_log[axis=x]'
    beam='spruce_log[axis=x]'
    tie='spruce_log[axis=z]'
    # 静莲斋北边五格。图上深约图中两道内线间距的五至六成，北边线退后六格。沿理心楼前院低一格敞作檐下。
    cols=(4151,4157,4164,4172,4179,4185)
    b.fill(4151,68,1341,4185,68,1345,'polished_andesite')
    b.fill(4151,68,1341,4185,68,1341,'smooth_stone')
    for x in cols:
        b.set(x,69,1341,'smooth_stone')
        b.fill(x,70,1341,x,73,1341,post)
        b.fill(x,74,1341,x,74,1346,tie)
        b.fill(x,75,1344,x,75,1346,tie)
        for d in PAIR:
            b.set(x+d,73,1341,'dark_oak_stairs[half=top,facing='+('east' if d<0 else 'west')+']')
        b.set(x,73,1342,'spruce_stairs[half=top,facing=north]')
    b.fill(4151,74,1341,4185,74,1341,beam)
    b.fill(4151,75,1344,4185,75,1344,beam)
    for c in range(1340,1347):
        h=75+int(c>=1343)
        mat='deepslate_tile_slab' if c in (1340,1343,1344) else 'deepslate_tiles'
        if c in (1343,1344):
            b.fill(4151,75,c,4185,75,c,'spruce_log[axis=x]')
        b.fill(4151,h,c,4185,h,c,mat)
        for x in (4150,4186):
            b.set(x,h,c,'polished_deepslate_slab' if mat.endswith('_slab') else 'polished_deepslate')
    # 立柱间空出北望理心楼的视线。两边短进廊在低处相接，南面仍走原阶。
    for x,d in ((4151,'west'),(4187,'east')):
        b.fill(x,69,1342,x,69,1344,'stone_brick_stairs[facing='+d+']')
    b.fill(4186,68,1341,4187,68,1345,'smooth_stone')
    for x in (4157,4179):
        b.set(x,73,1344,'lantern[hanging=true]')
    # 斋中残基在西次间西及明间东，界线不对称。以落地短隔和上横披表示，不作炕道。
    for x in (4157,4172):
        end=1357 if x==4157 else 1350
        b.fill(x,75,1348,x,75,1357,tie)
        b.fill(x,74,1348,x,74,1357,'dark_oak_planks')
        b.fill(x,73,1349,x,73,1356,'dark_oak_fence')
        for c in range(1348,end+1):
            if x==4157 and 1352<=c<=1354:continue
            b.set(x,70,c,'stripped_spruce_log[axis=z]')
            b.fill(x,71,c,x,73,c,'stripped_dark_oak_log' if c in (1350,1351,1355) else 'dark_oak_fence')
    # 两屋临石的一面在中间三间内借景，外侧用原槛与槅心。开启的扇数、位置为推拟。
    for z,s in ((1358,1),(1420,-1)):
        for d in PAIR:
            x=4168+d*7
            b.fill(x,70,z,x,73,z,'stripped_dark_oak_log')
            for a in (8,9):
                u=4168+d*a
                b.set(u,70,z,sill)
                b.fill(u,71,z,u,73,z,'air')
                b.set(u,73,z,'spruce_trapdoor[half=top,facing='+('south' if s>0 else 'north')+',open=false]')
    # 涵光室两尽间的狭长残迹相对。内收为矮隔，两端的折返横枋在廊上，不截长廊中路。
    for d in PAIR:
        u=4168+13*d
        for s in PAIR:
            c=1424+4*s
            b.fill(u-3,74,c+s,u+3,74,c+s,beam)
            b.fill(u,74,c+s,u,74,c+2*s,tie)
            b.fill(u,70,c-s,u,70,c-2*s,'stripped_spruce_log[axis=z]')
            b.set(u,71,c-s,'dark_oak_fence')
            b.set(u,71,c-2*s,'spruce_slab')
    # 待月楼四面都有外围窄带。东面借原廊，北、西、南三面按三格收边。
    # 未见外围另承屋面证据，只接低台，不另加一重屋顶。
    for x in range(4135,4147):
        for c in range(1374,1403):
            if x>=4138 and 1377<=c<=1399:continue
            edge=(x==4135 or c in (1374,1402))
            b.set(x,69,c,'smooth_stone' if edge else 'polished_andesite')
    b.fill(4134,69,1386,4134,69,1390,'stone_brick_stairs[facing=east]')
    # 北尽间折梯楼板开口有四格，护栏只收空边，东侧留出上楼口。
    b.fill(4139,77,1380,4142,77,1380,'dark_oak_fence')
    for u in (4139,4142):
        b.set(u,77,1380,'stripped_dark_oak_log')
        b.set(u,78,1380,'dark_oak_slab')
    # 楼上向东对石山的两扇按掀开处理，窗外仍有原平座和栏板。
    for c in (1382,1383,1393,1394):
        b.fill(4146,78,c,4146,80,c,'air')
        b.set(4146,80,c,'spruce_trapdoor[half=top,facing=east,open=false]')


def _west_halls(b):
    """样021-23、遗址图2-2B-54。西路三面廊在涵光室山面收头，过待月楼东檐抵静莲斋。"""
    _hanguang_gate(b)
    x=4168
    # 南檐至北檐轴距十四格。照前后出廊的文字与分格，将北槛线收进三个方块。
    # 后廊同前廊，屋顶与垂脊仍由原屋架生成。下檐只在明间下一级。
    for a in range(x-16,x+17):
        for j in range(4,8):
            for y in range(70,76):
                b.set(a,y,1424-j,b.get(a,y,1424+j) or 'air')
    for z in (1417,1431):
        b.fill(4152,69,z,4184,69,z,'smooth_stone')
    for c in (1418,1430):
        b.fill(4152,69,c,4184,69,c,'polished_andesite')
    # 尽间隔线见基址，两头浅隔中间留门，心间三间相通。未据此安宝座。
    for a in (4158,4178):
        for s in PAIR:
            z=1424+3*s
            b.fill(a,70,z,a,74,z,'spruce_planks')
            b.fill(a,70,z-s,a,74,z-s,'stripped_dark_oak_log')
            b.fill(a,71,z,a,73,z,'dark_oak_fence')
            b.set(a,74,z-2*s,'dark_oak_stairs[half=top,facing='+('north' if s<0 else 'south')+']')
        b.fill(a,75,1420,a,75,1428,'dark_oak_log[axis=z]')
        b.set(a,74,1424,'dark_oak_planks')
    for a in (4164,4172):
        b.set(a,75,1424,'spruce_log[axis=z]')
        b.set(a,74,1424,'lantern[hanging=true]')
    # 东端抵墨刻廊后墙，仅南端借原有开口。两路石阶分向山院和前院。
    for a,c in ((4151,4151),(4185,4187)):
        b.fill(a,69,1416,c,69,1432,'smooth_stone')
        b.fill(a,74,1417,c,74,1431,'spruce_log[axis=z]')
        for z in (1417,1420,1428,1431):
            b.fill(a,74,z,c,74,z,'spruce_log[axis=x]')
        for z in (1419,1429):
            b.fill(a,69,z,c,69,z,'polished_andesite')
    b.fill(4187,75,1416,4187,75,1432,'dark_prismarine_slab')
    b.fill(4186,75,1416,4186,75,1432,'dark_prismarine')
    b.fill(4186,76,1416,4186,76,1432,'dark_prismarine_slab')
    b.fill(4187,74,1417,4187,74,1431,'dark_oak_log[axis=z]')
    for z in (1415,1433):
        face='south' if z<1424 else 'north'
        b.fill(x-3,69,z,x+3,69,z,'stone_brick_stairs[facing='+face+']')
        for a in (x-4,x+4):
            b.set(a,69,z,'smooth_stone_slab')
    # 静莲斋的南阶更宽，阶下引道收窄斜向石间。静莲斋并非下一院的理心楼。
    b.fill(x-4,69,1363,x+4,69,1363,'smooth_stone')
    b.fill(x-3,69,1364,x+3,69,1364,'stone_brick_stairs[facing=north]')
    for a in (x-4,x+4):
        b.set(a,69,1364,'smooth_stone_slab')
    for j in range(5):
        a=x-(j+1)//2
        b.fill(a-1,68,1365+j,a+1,68,1365+j,'andesite')
    b.fill(4186,69,1358,4187,69,1362,'smooth_stone')
    b.fill(4187,75,1358,4187,75,1362,'dark_prismarine_slab')
    for z in (1358,1361):
        b.fill(4185,74,z,4188,74,z,'dark_oak_log[axis=x]')
    # 两层楼三间。原来的通廊脊埋进楼板，楼前三跨又套了一重廊柱。
    # 通廊止于楼两端，楼下用平座承檐，外柱落在平座边，踏道对山洞西口。
    b.fill(4147,70,1377,4151,75,1399,'air')
    b.fill(4147,69,1377,4148,69,1399,'spruce_planks')
    b.fill(4149,69,1377,4149,69,1399,'smooth_stone')
    b.fill(4149,75,1377,4149,75,1399,'spruce_log[axis=z]')
    b.fill(4149,74,1377,4149,74,1399,'dark_prismarine')
    b.fill(4150,69,1386,4150,69,1390,'stone_brick_stairs[facing=west]')
    for z in (1377,1384,1392,1399):
        b.fill(4146,75,z,4150,75,z,'spruce_log[axis=x]')
        b.set(4149,70,z,'smooth_stone')
        b.fill(4149,71,z,4149,73,z,'stripped_warped_stem')
        b.set(4148,74,z,'dark_oak_stairs[half=top,facing=east]')
        b.set(4150,74,z,'dark_oak_log[axis=x]' if z in (1384,1392) else 'dark_oak_stairs[half=top,facing=west]')
        if z in (1384,1392):
            b.set(4150,73,z,'lantern[hanging=true]')
    for z in (1376,1400):
        b.fill(4146,74,z,4150,74,z,'dark_oak_log[axis=x]')


def _xiawei_cases167(b):
    """故宫嘉庆分架图一架四层、层四摞。沿用两层旧架区，不据图题册名、定部次。"""
    def row(x,z,dx,dz,front,n):
        # 柜脚从书面分出。每格只表一摞，贴图中的书脊数与实存册数无关。
        fx,fz=front
        edge='east' if dx else 'south'
        for i in range(n*4+1):
            u,v=x+dx*i,z+dz*i
            for y in (70,78):
                if i<n*4:
                    b.set(u,y,v,'dark_oak_planks')
                    b.fill(u,y+1,v,u,y+4,v,'bookshelf')
                # 旧分架木边改用薄板，触及端柱即止，四格为一架。
                if i%4==0:
                    # 两翼西梢紧挨原窗下柜，边板上收三格，给格侧的原有通路留净高。
                    toe=y+3 if dx and i==0 else y
                    b.fill(u+fx,toe,v+fz,u+fx,y+4,v+fz,'dark_oak_trapdoor[open=true,facing='+edge+']')
                elif y==78:
                    # 上层以薄板挑出四道格沿。下层前面收平，保留原巡架和近看书面的位置。
                    toward='west' if dx==0 else ('north' if fz<0 else 'south')
                    b.fill(u+fx,y+1,v+fz,u+fx,y+4,v+fz,'dark_oak_trapdoor[half=bottom,facing='+toward+']')
                b.set(u+fx,y+5,v+fz,'dark_oak_slab')
    for z in (1505,1535):
        row(4316,z,0,1,(-1,0),6)
    for z,face in ((1500,1),(1564,-1)):
        row(4294,z,1,0,(0,face),2)

    # 南梯井西南角。原扶手端与南侧望柱仅斜触，添一节转角，避开东上西返两跑。
    b.set(4310,78,1565,'mangrove_fence')
    # 凹面两翼各留外檐一线栏，撤回柱间与它紧挨的第二线。保留下层院边栏和所有廊柱。
    for z in (1511,1553):
        for x in (4292,4293,4294,4303):
            b.set(x,78,z,'air')


def _xiawei_wings177(b):
    """4/196 图2-2B-54 对读 3/38、40，5/59–60。折翼两等跨，凹面一廊，背后不加廊。"""
    lintel='stripped_dark_oak_log[axis=x]'
    tie='stripped_dark_oak_log[axis=z]'
    post='stripped_dark_oak_log'
    # 两翼西起的础心约为 0、8、16 格，折角廊柱在第 13 格。楼上投影、扇式和踏宽为拟。
    for side in (-1,1):
        edge=1532+21*side
        sash=edge+3*side
        back=edge+13*side
        stair='stone_brick_stairs[facing='+('north' if side<0 else 'south')+']'
        # 照旧宽四格，西间接阶。两处原东缘的 X4297 仍能出入。
        for x in range(4294,4301):
            b.set(x,69,edge-side,stair if x<=4297 else 'smooth_stone')
        for y in (70,78):
            foot='smooth_stone' if y==70 else post
            # 通柱落在同一轴上，南北折角与纵廊两排旧柱均保留。
            for z in (edge,sash,back):
                b.set(4299,y,z,foot)
                b.fill(4299,y+1,z,4299,y+4,z,'stripped_mangrove_log')
                b.set(4299,y+5,z,'warped_planks')
            b.fill(4299,y+6,edge,4299,y+6,back,tie)
            # 原两侧多出的柱位收回。外栏与上层书格均不改。
            for x in (4295,4302):
                b.fill(x,y,edge,x,y+5,edge,'air')
                b.set(x,y+6,edge,lintel if x==4295 else tie)
            for x in (4294,4302):
                b.set(x,y,back,'stone_bricks' if y==70 else 'dark_oak_planks')
                b.fill(x,y+1,back,x,y+5,back,'white_terracotta')
            if y==70:
                b.set(4294,y,edge,'air')
                b.fill(4298,y,edge,4303,y,edge,'mangrove_fence')
                b.set(4299,y,edge,foot)
            # 明柱之间各七格。下层西间落地，东间及楼上中分槛窗。
            for x in range(4292,4307):
                if x==4299:continue
                b.set(x,y+6,sash,tie if x in (4294,4302) else lintel)
                if y==70 and 4294<=x<=4297:
                    b.fill(x,y,sash,x,y+4,sash,'air')
                    if x in (4294,4297):b.set(x,y+4,sash,'dark_oak_slab[type=top]')
                    continue
                b.set(x,y,sash,'stone_bricks' if y==70 else 'dark_oak_planks')
                b.set(x,y+1,sash,'stripped_spruce_log')
                if x in (4295,4303) or (y==70 and x in (4293,4298)):
                    b.fill(x,y+2,sash,x,y+4,sash,post)
                else:
                    b.fill(x,y+2,sash,x,y+3,sash,'light_gray_stained_glass_pane')
                    b.set(x,y+4,sash,'mangrove_fence')

    # 南山旧梯只收转折两侧。转台高出门内四格，借楼板下短枋挂木格，门下仍净四格。
    for z in (1560,1565):
        b.fill(4313,74,z,4315,74,z,lintel)
        b.set(4313,76,z,lintel)
        b.set(4315,76,z,lintel)
        b.set(4314,75,z,post)
        for x in (4313,4315):b.set(x,75,z,'dark_oak_fence')
    b.fill(4316,74,1565,4316,76,1565,post)


def _xiawei_rails189(b):
    """霞蔚楼凹面廊按础位收挑头。南梯护片和洞边短枋为随现有两跑所作的推拟。"""
    for z,face in ((1512,'north'),(1552,'south')):
        # 两翼中柱已归 X4299。旧柱外的两处挑头一并归轴，保留上檐连枋和两端。
        for x in (4295,4302):
            b.fill(x,75,z,x,76,z,'air')
            b.set(x,83,z,'air')
        b.set(4299,76,z,'stripped_dark_oak_log[axis=z]')
        for y in (75,83):
            b.set(4299,y,z,'dark_oak_stairs[half=top,facing='+face+']')

    # 洞口在上层楼板内。接两根被梯井截断的搁栅，西侧顺枋不下压门灯。
    b.fill(4310,76,1560,4310,76,1565,'stripped_dark_oak_log[axis=z]')
    for z in (1560,1565):
        b.fill(4311,76,z,4315,76,z,'stripped_dark_oak_log[axis=x]')

    # 返梯侧落差七格，低跑仍可走，薄木下净二格半，护栏上接梯口望柱。
    b.fill(4311,76,1563,4314,76,1563,'dark_oak_slab[type=top]')
    b.set(4311,77,1563,'dark_oak_planks')
    b.set(4311,78,1563,'mangrove_fence')
    b.fill(4312,77,1563,4313,77,1563,'mangrove_fence')
    # 从门内原横枋西端垂下短柱，承接护板。灯不移，板下净高两格半。
    b.fill(4311,72,1565,4313,72,1565,'dark_oak_slab[type=top]')
    b.fill(4311,73,1565,4312,73,1565,'dark_oak_fence')
    b.set(4313,73,1565,'stripped_dark_oak_log')


def _xiawei_joints(b):
    """霞蔚楼端部。样021-23、图91与遗址图2-2B-54共见东垂花门和墙角。"""
    # 北门西缝下到院地，东两缝已与纵廊同高。收去嵌在平地上的两块斜踏面。
    b.fill(4314,69,1497,4315,69,1497,'smooth_stone')

    # 南山东尽柱到内宫墙。红墙收在柱南侧，压顶止于檐下，不越过东边的铺后夹道。
    b.fill(4317,68,1567,4317,68,1572,'stone_bricks')
    b.fill(4317,69,1567,4317,69,1571,'stone_bricks')
    b.fill(4317,70,1567,4317,73,1572,'red_terracotta')
    b.fill(4317,74,1567,4317,74,1572,'dark_prismarine')
    b.fill(4317,75,1567,4317,75,1572,'dark_prismarine_slab')
    b.fill(4318,74,1567,4318,74,1571,'dark_prismarine_slab')
    b.fill(4316,74,1567,4316,74,1569,'dark_prismarine_slab')

    # 垂花门与楼间留天井。东边檐柱间对准原梯背步口，门边转下，穿过散水再上。
    # 柱距、原门和折梯均不挪动。石面、级数及墙顶形制为接合推拟。
    b.fill(4298,68,1568,4316,68,1568,'andesite')
    b.fill(4300,68,1569,4316,68,1569,'andesite')
    b.fill(4298,68,1569,4299,68,1569,'stone_bricks')
    b.fill(4299,68,1570,4316,68,1572,'stone_bricks')
    b.set(4300,69,1569,'stone_brick_stairs[facing=west]')
    for x in (4306,4313):
        b.fill(x,69,1569,x+2,69,1569,'stone_brick_stairs[facing=south]')


def _han_wing_gates165(b):
    """图10及遗址平面2-2B-54。回廊只到配殿转角，垂花门夹在内宫墙中。"""
    # 西端短墙接梵香楼南尽柱，对侧霞蔚楼的旧收头和梯背路不动。
    b.fill(4147,68,1567,4147,68,1572,STONE)
    b.fill(4147,69,1567,4147,69,1572,STONE)
    b.fill(4147,70,1567,4147,73,1572,'red_terracotta')
    b.fill(4147,74,1567,4147,74,1572,'dark_prismarine')
    b.fill(4147,75,1567,4147,75,1572,'dark_prismarine_slab')
    for x in (4146,4148):
        b.fill(x,74,1567,x,74,1570,'dark_prismarine_slab')
    for i in PAIR:
        x=4232+62*i
        # 原外墙低压顶在转角已接高墙，两面各有一块旧瓦伸到墙腰。
        for z in (1571,1573):
            b.set(4232+84*i,72,z,'air')
        # 南面弧台回到墙脚，原有斜踏及外缘石留在弧线上。门前不再另落一沟。
        for n in range(24,86):
            a=4232+n*i
            start=1569 if n<44 else 1573
            if abs(x-a)<=5:
                start=1576
            for z in range(start,1577):
                if b.get(a,68,z) is None:
                    b.set(a,68,z,STONE)
                if abs(a-x)>1:
                    b.set(a,69,z,'smooth_stone' if z==start or abs(a-x)==5 else PAVING)

        # 原贴样小框不能定扇数。保留前后柱和外悬垂莲，以两侧收起的棂扇示意。
        # 取下穿到门楣内的墙瓦，将抬头可见的枋与前后檐梁搭实。
        b.fill(x-3,75,1571,x+3,75,1573,'dark_oak_planks')
        b.fill(x-3,76,1571,x+3,76,1573,'dark_prismarine')
        b.fill(x-2,77,1575,x+2,77,1575,'dark_prismarine_slab')
        b.fill(x-3,74,1572,x+3,74,1572,'stripped_mangrove_log[axis=x]')
        b.fill(x-1,73,1572,x+1,73,1572,'dark_oak_slab[type=top]')
        for j in PAIR:
            a=x+j*3
            b.fill(a,70,1572,a,73,1572,WOOD)
            b.fill(a,74,1571,a,74,1573,'dark_oak_log[axis=z]')
            b.set(a,73,1571,'dark_oak_stairs[half=top,facing=north]')
            b.set(a,73,1573,'dark_oak_stairs[half=top,facing=south]')
            b.set(a-j,70,1572,'mangrove_planks')
            b.fill(a-j,71,1572,a-j,72,1572,'mangrove_fence')
            b.set(a-j,73,1572,'mangrove_planks')

        # 门后夹地分作低散水与高台明。转向角楼的散水沿南山通至原梯后踏。
        for d in range(45,85):
            a=4232+d*i
            for z in range(1568,1572):
                if b.get(a,68,z) is None:
                    b.set(a,68,z,STONE if z==1571 else 'andesite')
        for j in PAIR:
            a=x+6*j
            if b.get(a,69,1569) is None:
                face='east' if j<0 else 'west'
                b.set(a,69,1569,'stone_brick_stairs[facing='+face+']')
            for r in (2,3):
                if b.get(x+j*r,69,1567)=='smooth_stone':
                    b.set(x+j*r,69,1568,'smooth_stone')


def _central(g):
    """66、67 以四册 35 图中轴套合，东路换用 36 图红线改建方案。"""
    b = g.b
    u = 1122
    g.ground(1100.75,613,1144,709.5)
    g.court(1101,614,1143,680)
    g.court(1112,661,1132,681,'smooth_stone')
    g.paving((u,711),(u,610),r=4,mat='smooth_stone')
    for v in (624,632,652,670,695):
        g.paving((1101,v),(1143,v),r=2 if v!=695 else 4)
    g.paving((1146.5,681),(1146.5,730),(1150,739),r=2)
    g.paving((1122,711),(1135,720),(1146.5,730),r=2)
    g.paving((1150,739),(1150.5,741.5),r=3)
    g.paving((1101,695),(1095,695),(1088,711),(1084,714),r=2)
    _forecourt(b,4232,1639)
    for i in PAIR:
        a = u+i*21
        g.fence((a,681),(u+i*5,681),h=7,color='red')
        g.walk((u+i*10.25,680.5),(u+i*10.25,614),w=7,tile='green')
        # 两翼楼背已是院界。外廊止于楼北山墙，不能让低檐穿过回转梯。
        g.walk((u+i*21,662.5),(u+i*21,614),(u+i*10.25,614),tile='green')
        # 宫门外侧至转角楼仅为内宫墙，沿墙不重套渡廊。
        for v in ((657,621.5) if i<0 else (646,621.5)):
            g.walk((u+i*10.25,v),(a,v),tile='green')
        g.walk((u+i*10.25,621.5),(u+i*6,621.5),tile='green')
        # 两座折楼后置，按各自柱网由 shulou 绘制。
        _hj_flank(b,i)
        if i<0:
            g.house(u+i*16,644,33,15,5,tile='green',style='study',roof='juan',h=8,inside=False)
        for v in (666,675):
            g.tree(u+i*7,v,9)
    _rubbings(b,u)
    _sanyou_return(g,u)
    g.house(u,681,39,17,5,tile='yellow',style='palace',base=4,h=10,eaves=3,inside=False)
    x,z = P(u,681)
    _apron(b,x,z+10,23,11,3,(-8,0,8),True)
    b.fill(x-20,72,z+10,x+20,72,z+13,'air')
    for a in (-8,0,8):
        b.fill(x+a-3,72,z+10,x+a+3,72,z+10,'stone_brick_stairs[facing=north]')
    for a in (-8,8):
        b.fill(x+a-2,73,z-8,x+a+2,78,z+8,'air')
    # 侧台连接两翼弧形铺地。
    for i in PAIR:
        b.fill(x+21*i,69,z-4,x+23*i,71,z+9,'smooth_stone')
    g.house(u,659,61,25,7,tile='yellow',style='palace',base=2,h=14,eaves=1,inside=False)
    x,z = P(u,659)
    # 七开间室内放书格、条案，两侧保留回游。
    for i in PAIR:
        for k in (13,22):
            if i>0:
                b.fill(x+i*k,71,z-9,x+i*k,75,z-4,'bookshelf')
            b.fill(x+i*k,71,z+4,x+i*k,75,z+8,'bookshelf')
            b.set(x+i*(k-2),71,z+3,'lectern')
        b.fill(x+i*6,71,z+3,x+i*6,71,z+9,'red_carpet')
        # 跟随檐柱开间，旧等距内排柱的柱脚与西间宝座踏跺重合。
        for a in (5,13,22):
            b.fill(x+i*a,71,z-3,x+i*a,83,z-3,WOOD)
            b.fill(x+i*a,71,z+3,x+i*a,83,z+3,WOOD)
        for j in (-3,3):
            b.fill(x,83,z+j,x+30*i,83,z+j,'dark_oak_log[axis=x]')
    g.visit('含经堂',u,666)
    g.house(u,637,65,47,7,tile='yellow',style='palace',base=2,h=16,eaves=4,inside=False)
    x,z = P(u,637)
    for i in PAIR:
        b.fill(x-33,69,z+i*25,x+33,70,z+i*26,'smooth_stone')
        # 外廊用踏跺接院；室内边间为卷架。
        # 表二与图45。收去当中三间原有的等距书格，保留挑空。
        # 藏帖用尽间靠山墙的封函，后厅东侧留一处可近看的矮案。无据复写帖字。
        for j in (-13,-8):
            a=x+30*i
            b.fill(a,71,z+j,a,71,z+j+3,'dark_oak_planks')
            for h in (72,74):
                b.fill(a,h,z+j,a,h,z+j+3,'blue_terracotta')
                b.set(a,h,z+j+1,'light_gray_terracotta')
                b.fill(a,h+1,z+j,a,h+1,z+j+3,'dark_oak_planks')
        for j in (-14,-9,-4):
            b.fill(x+30*i,71,z+j,x+30*i,75,z+j,'stripped_dark_oak_log')
        b.fill(x+31*i,71,z-14,x+31*i,75,z-4,'spruce_planks')
        for k in (17,21):
            b.fill(x+i*k,71,z-16,x+i*k,71,z-15,'dark_oak_fence')
        b.fill(x+i*17,72,z-16,x+i*21,72,z-15,'dark_oak_slab[type=top]')
        for k in (17,21):
            face='west' if (k==17)==(i>0) else 'east'
            b.fill(x+i*k,72,z-16,x+i*k,72,z-15,'dark_oak_stairs[half=top,facing='+face+']')
        b.fill(x+i*18,73,z-16,x+i*20,73,z-15,'smooth_quartz_slab')
        b.fill(x+i*17,73,z-16,x+i*17,73,z-15,'blue_carpet')
    _chun_terrace(b,x,z+23)
    for j in range(2):
        b.fill(x-4,69,z-27-j,x+4,70-j,z-27-j,STONE)
        b.fill(x-3,70-j,z-27-j,x+3,70-j,z-27-j,'stone_brick_stairs[facing=south]')
    b.fill(x-4,71,z-20,x+4,71,z+20,'red_carpet')
    # 南院太湖石带分开至中路两侧。
    for i in PAIR:
        for k in range(3):
            g.rock(u+i*(2.8+1.75*k),653+k%2,4,9-2*k)
    _taihu_screen(b)
    g.visit('淳化轩',u,645,70)
    # 蕴真斋前后抱厦。北院门外蹬道登山，三间敞厅。
    _yunzhen(g)
    g.paving((u,614),(u,600))
    for i in PAIR:
        g.rock(u+i*4,605,10,11)
    _desheng_pass(b)
    # 西路，三友轩明间与淳化轩通。石洞上冠小方亭。
    g.house(1106,626.5,35,15,5,style='study',roof='juan')
    _lixin(g)
    # 三友轩横跨原廊轴。接入前收住低廊瓦坡和廊柱，避免穿入北窗、东次间上空。
    b.fill(4187,70,1388,4195,77,1404,'air')
    g.house(1109.5,637,25,15,3,style='study',base=2,roof='juan',inside=False)
    # 沿东山墙转过抬高的散水，南北各一级，正中与淳化轩平接。
    b.fill(4195,69,1388,4196,69,1404,'stone_bricks')
    b.fill(4195,70,1388,4196,70,1404,'smooth_stone')
    for c,face in ((1387,'south'),(1405,'north')):
        b.fill(4193,69,c,4196,69,c,'stone_bricks')
        b.fill(4193,70,c,4196,70,c,'stone_brick_stairs[facing='+face+']')
    b.fill(4197,69,1394,4198,69,1398,'stone_bricks')
    x,z = P(1113.75,637)
    b.fill(x-5,71,z-2,x+4,74,z+2,'air')
    b.fill(x-5,70,z-2,x+4,70,z+2,'spruce_planks')
    g.house(1099.75,635,23,11,3,2,style='study',face='e')
    _friends_hill(g)
    _sanyou_crags(b)
    _chengbo(g)
    _market(g)
    _theatre(g)
    _market_stage_return(b)
    _palace_sides(g)
    _hj_gate_detail(b)
    _inner_fittings(g)
    _outer_fittings(g)
    _han_rain_paths(b)
    _hj_east_hall(b)
    _xiawei_joints(b)
    _han_wing_gates165(b)
    _xiawei_cases167(b)
    _xiawei_wings177(b)
    _xiawei_rails189(b)
    _han_warm_rooms(b,*P(u,659))
    _warm_bases(b)
    _chun_clerks(b)
    _chun_hill(b)
    _chun_face(b)
    _chun_rear(b)
    _tie_gallery(b)
    _tie_returns169(b)
    _chun_edges(b)
    _west_halls(b)
    _west_mountain_rooms(b)


def _lake_roof(b,x,z,tier,f,r):
    """三覆檐四出轩。下两重按正身和抱厦各自的坡面交接，上重作四面山花。"""
    e=f+8
    if tier<2:
        # 以半格计坡。四出轩挑出檐口五格，里坡收在上层平座之下。
        for i in range(-r-9,r+10):
            for j in range(-r-9,r+10):
                a,t=sorted((abs(i),abs(j)))
                if t<=r-4 or (t>r+4 and a>9):continue
                m=r+4-t
                n=min(r+9-t,9-a)
                main=min(4,(m*2+1)//3)+max(0,a-r-1) if m>=0 else -1
                bay=min(4,(n*2+1)//3)+max(0,min(a-7,t-r-7)) if n>=0 else -1
                k=max(main,bay)
                ridge=(a==t and m<5) or (r+9-t==9-a and t>=r+4)
                X,Z=x+i,z+j
                h=e+k//2
                if k>=2:
                    b.set(X,h-1,Z,'deepslate_tiles')
                elif t>r and (t>r+4 or a>9):
                    b.set(X,h-1,Z,'dark_oak_slab[type=top]')
                b.set(X,h,Z,'dark_prismarine' if ridge else 'deepslate_tiles' if k%2 else 'deepslate_tile_slab')
                if ridge and (m==0 or n==0 and t>r+4):
                    b.set(X,h+1,Z,'dark_prismarine_slab')
        return
    # 卷152页176复原画，顶檐折坡处有一线朱腰。十字琉璃脊有文字，
    # 筒瓦材质与釉色未详。上下两滴水的间隔据画取拟，中间不另起楼层。
    for i in range(-13,14):
        for j in range(-13,14):
            a,t=sorted((abs(i),abs(j)))
            X,Z=x+i,z+j
            if t>=9:
                k=13-t+max(0,a-10)
                h=e+k//2
                b.set(X,h-1,Z,'dark_oak_slab[type=top]' if t==13 else 'deepslate_tiles')
                b.set(X,h,Z,'dark_prismarine' if a==t else 'deepslate_tiles' if k%2 else 'deepslate_tile_slab')
                if a==t:b.set(X,h+1,Z,'dark_prismarine_slab')
                if t==9:
                    b.set(X,108,Z,'dark_prismarine')
                    b.set(X,109,Z,WOOD if a in (3,8,9) else 'red_terracotta')
            if 7<=t<=11:
                # 山花下披水，外缘略短于下边的檐口；正脊两端连博脊。
                k=11-t+max(0,a-9)
                h=110+k//2
                if t==11 and a<10:
                    b.set(X,109,Z,'dark_oak_slab[type=top]')
                elif t<10:
                    b.fill(X,110,Z,X,h,Z,'deepslate_tiles')
                elif h>110:
                    b.set(X,110,Z,'deepslate_tiles')
                b.set(X,h,Z,'dark_prismarine' if a==t else 'deepslate_tiles' if k%2 else 'deepslate_tile_slab')
                if a==t:b.set(X,h+1,Z,'dark_prismarine_slab')
            if t>7:continue
            k=(8,6,4,3,2,1,0,0)[a]
            h=111+k//2
            if t==7:
                if h>111:
                    b.fill(X,111,Z,X,h-1,Z,'stripped_dark_oak_log' if a%2 else WOOD)
                b.set(X,h,Z,'dark_prismarine')
                if a==1:b.set(X,h+1,Z,'dark_prismarine_slab')
            else:
                b.fill(X,h-2,Z,X,h-1,Z,'deepslate_tiles')
                b.set(X,h,Z,'deepslate_tiles' if k%2 else 'deepslate_tile_slab')
            if not a:
                b.set(X,h,Z,'dark_prismarine')
                b.set(X,h+1,Z,'cut_sandstone_slab')
                if t==7:
                    b.set(X,h+1,Z,'dark_prismarine')
                    b.set(X,h+2,Z,'cut_sandstone_slab')
    # 画中交心上为短颈圆顶。颜色和轮廓均简省。
    b.set(x,116,z,'chiseled_sandstone')
    b.set(x,117,z,'dark_prismarine')
    b.set(x,118,z,'gold_block')


def _lake_tower(b,x,z):
    """方形柱网，层间出平座和围栏，顶覆十字脊，转层木梯上下相接。"""
    for tier,r in enumerate((16,12,8)):
        f = 76+tier*11
        for i in range(-r-2,r+3):
            for j in range(-r-2,r+3):
                a,c = x+i,z+j
                k = max(abs(i),abs(j))
                b.set(a,f-1,c,'spruce_planks' if tier else 'polished_diorite')
                if k==r+2 and tier:
                    b.set(a,f,c,'mangrove_fence')
                if k!=r:
                    continue
                l = min(abs(i),abs(j))
                if l in (r,r//3):
                    b.fill(a,f,c,a,f+8,c,WOOD)
                    b.set(a,f,c,'chiseled_quartz_block')
                    b.set(a,f+7,c,'dark_prismarine')
                    b.set(a,f+8,c,'cut_sandstone')
                else:
                    if l>2:
                        b.set(a,f,c,DARK)
                        b.fill(a,f+1,c,a,f+5,c,'white_stained_glass_pane' if l%3 else 'mangrove_fence')
                    b.fill(a,f+6,c,a,f+7,c,'red_terracotta')
                    b.set(a,f+8,c,'warped_planks')
        for i in (-1,1):
            for j in (-1,1):
                a,c = x+5*i,z+5*j
                b.fill(a,f,c,a,f+9,c,'red_terracotta')
                b.set(a,f+7,c,'gold_block')
                b.set(a,f+8,c,'dark_prismarine')
                b.fill(a,f+9,z-r,a,f+9,z+r,'dark_oak_log[axis=z]')
                b.fill(x-r,f+9,c,x+r,f+9,c,'dark_oak_log[axis=x]')
                b.set(a-i,f+8,c,'lantern[hanging=true]')
        _lake_roof(b,x,z,tier,f,r)
        if tier==1:
            for i in PAIR:
                for j in PAIR:
                    b.fill(x+4*i,f,z+3*j,x+4*i,f+3,z+4*j,'bookshelf')
        elif tier==2:
            b.fill(x-2,f,z-3,x+2,f,z-3,'dark_oak_stairs[facing=north]')
            b.fill(x-2,f+1,z-1,x+2,f+1,z-1,'spruce_slab')
            for j in PAIR:
                b.set(x+2*j,f,z-1,'dark_oak_fence')
    # 二层由东梯上，三层由西梯上。西梯收进墙内一格，出梯后沿北墙转身。
    for f,a,s in ((76,x+9,1),(87,x-6,-1)):
        t=z if s>0 else z-1
        for j in range(11):
            c = t+s*(j-5)
            b.fill(a-1,f+j,c,a,f+j+3,c,'air')
            b.fill(a-1,f+j,c,a,f+j,c,'spruce_stairs[facing='+('south' if s>0 else 'north')+']')
            b.fill(a-1,f+j-1,c,a,f+j-1,c,'spruce_planks')
        # 梯井护栏止于最后一级之前。西梯外侧直接靠山面。
        b.fill(a-1,f+11,t,a,f+11,t,'dark_oak_fence')
        for i in ((-2,1) if s>0 else (1,)):
            b.fill(a+i,f+11,t,a+i,f+11,t+(4 if s>0 else -3),'dark_oak_fence')
    _lake_bays(b,x,z)
    _lake_joinery(b,x,z)
    _lake_balcony(b,x,z)


def _lake_joinery(b,x,z):
    """望湖平座、抱厦出入和额下挂落。朝内的转角通口在二层四面相通。"""
    for dx,dz,face in ((0,1,'north'),(1,0,'west'),(0,-1,'south'),(-1,0,'east')):
        def put(i,t,y,h,mat):
            b.fill(x+t*dx+i*dz,y,z+t*dz-i*dx,x+t*dx+i*dz,h,z+t*dz-i*dx,mat)
        for f,r in ((76,16),(87,12),(98,8)):
            e=f+8
            # 柱头承檐。下两层正身两旁各一攒，抱厦前列四攒，最上层四攒。
            for t,cols in (((r,(r,r//3)),) if f==98 else ((r,(r,)),(r+6,(7,3)))):
                for i in range(-cols[0],cols[0]+1):
                    if f<98 and t==r and abs(i)<8:continue
                    if t==r or abs(i)<7:
                        put(i,t,e-1,e-1,'dark_prismarine')
                    put(i,t+2,e-1,e-1,'dark_oak_log[axis='+('x' if dz else 'z')+']')
                for j in PAIR:
                    for pos in cols:
                        i=pos*j
                        put(i,t,e-1,e-1,'cut_sandstone')
                        put(i,t+1,e-2,e-2,'dark_oak_stairs[half=top,facing='+face+']')
                        put(i,t+1,e-1,e-1,'warped_planks')
                        put(i,t+2,e-1,e-1,'dark_prismarine')
                        for side in PAIR:
                            if abs(i+side)<=cols[0]:
                                put(i+side,t+1,e-1,e-1,'mangrove_planks')
            if f>76:
                # 平座外缘深色封檐板。四角望柱只略高于栏木。
                for i in range(-r-2,r+3):
                    if f==87 and abs(i)<=7:continue
                    put(i,r+2,f-1,f-1,'stripped_dark_oak_log[axis='+('x' if dz else 'z')+']')
                    if abs(i)==r+2:
                        put(i,r+2,f,f,WOOD)
                        put(i,r+2,f+1,f+1,'dark_oak_slab')
        # 二层原围栏穿入轩内。只保留外栏，接角的两扇改作通口，窗槛退到外侧。
        for j in PAIR:
            for i in range(4,7):
                put(i*j,14,87,87,'air')
            for t in (13,14):
                put(7*j,t,87,91,'air')
            put(7*j,15,87,93,WOOD)
            put(7*j,15,93,93,'dark_prismarine')
            put(7*j,19,87,87,WOOD)
            put(7*j,19,88,88,'dark_oak_slab')
            # 面湖两侧有短凳。落地柱内侧加小雀替，明间仍通透。
            side={ (0,1):('west','east'), (0,-1):('east','west'),
                   (1,0):('south','north'), (-1,0):('north','south') }[dx,dz]
            for f,t in ((76,22),(87,18)):
                for u in (2,6):
                    put(u*j,t,f+5,f+5,'dark_oak_stairs[half=top,facing='+side[int(j>0)]+']')
            # 一层柱后吊灯，避开南向原额。
            put(6*j,21,83,83,'mangrove_planks')
            put(6*j,21,82,82,'lantern[hanging=true]')


def _lake_bays(b,x,z):
    """复檐四出轩。立面以《昔日的夏宫》文件页123–124所载形制为限。"""
    for dx,dz in ((0,1),(0,-1),(1,0),(-1,0)):
        def span(i,j,f,h,m):
            a,c=x+j*dx+i*dz,z+j*dz-i*dx
            b.fill(a,f,c,a,h,c,m)
        for f,r in ((76,16),(87,12)):
            # 侧面格扇，面湖一间敞开。两层出檐各退四格。
            for j in range(r,r+8):
                for i in range(-7,8):
                    span(i,j,f-1,f-1,'spruce_planks')
                    if abs(i)<4:
                        span(i,j,f,f+5,'air')
                    if abs(i)==7:
                        if j in (r,r+6):
                            span(i,j,f,f+7,WOOD)
                            span(i,j,f+6,f+6,'warped_planks')
                        elif j<r+6:
                            span(i,j,f,f,DARK)
                            span(i,j,f+1,f+4,'white_stained_glass_pane')
                            span(i,j,f+5,f+6,'mangrove_planks')
            for i in range(-7,8):
                if abs(i) in (3,7):
                    span(i,r+6,f,f+6,WOOD)
                    span(i,r+6,f+5,f+5,'chiseled_sandstone')
                if f>76:
                    span(i,r+7,f,f,'mangrove_fence')
                if 3<abs(i)<7:
                    span(i,r+6,f,f,'dark_oak_stairs[facing='+(
                        'south' if dz==1 else 'north' if dz==-1 else 'east' if dx==1 else 'west')+']')
                span(i,r+6,f+6,f+6,'dark_prismarine')
                span(i,r+6,f+7,f+7,WOOD)
    # 靠南抱厦的额匾，保留柱间通景。
    b.fill(x-2,82,z+22,x+2,82,z+22,'blue_terracotta')
    b.plaque(x,82,z+23,'海岳開襟')
    # 屏后三折，两侧通行，围屏正面摆宝座。图案为格网上的织毯意匠。
    for i in range(-7,8):
        for j in range(1,14):
            a,c=abs(i),abs(j-7)
            if max(a,c+1)==7:
                m='blue'
            elif max(a,c+1)==6 or a+c in (1,4,8):
                m='yellow'
            elif a+c<4:
                m='cyan'
            else:
                m='red'
            if (a,j)!=(5,5):
                b.set(x+i,76,z+j,m+'_carpet')
    b.fill(x-4,76,z-7,x+4,76,z-1,DARK)
    for i in range(-4,5):
        c=z-7+max(0,abs(i)-2)
        b.fill(x+i,77,c,x+i,81,c,'red_terracotta')
        b.set(x+i,82,c,'cut_sandstone_slab')
        if i%2==0:
            b.fill(x+i,77,c,x+i,81,c,'chiseled_sandstone')
            b.set(x+i,80,c,'gold_block')
    b.fill(x-2,77,z-4,x+2,77,z-4,'dark_oak_stairs[facing=north]')
    b.fill(x-2,77,z-3,x+2,77,z-2,'yellow_carpet')
    # 座台南缘两侧起踏，保留前方正中的平地。
    for i in PAIR:
        b.fill(x+2*i,76,z,x+3*i,76,z,'dark_oak_stairs[facing=north]')
    for i in (-3,-1,1,3):
        c=z-7+max(0,abs(i)-2)
        b.fill(x+i,78,c,x+i,80,c,'cyan_terracotta')
        b.set(x+i,79,c,'yellow_terracotta')
    b.fill(x-2,82,z-7,x+2,82,z-7,'dark_oak_planks')
    b.fill(x-1,83,z-7,x+1,83,z-7,'cut_sandstone_slab')
    for i in PAIR:
        b.fill(x+i*4,77,z-4,x+i*4,77,z-1,'dark_oak_fence')
        b.set(x+i*4,78,z-1,'chiseled_sandstone')
        b.set(x+i*3,77,z-3,'gold_block')
        b.set(x+i*3,78,z-3,'lantern')
        for j in PAIR:
            b.fill(x+i*11,76,z+j*9,x+i*11,76,z+j*12,'dark_oak_slab[type=top]')
            b.set(x+i*11,77,z+j*10,'decorated_pot')
            b.fill(x+i*9,76,z+j*10,x+i*9,76,z+j*11,'dark_oak_stairs[facing='+('west' if i>0 else 'east')+']')


def _lake_hall(b,x,c,north):
    """图91两座五间殿均向南伸三间。北殿朝外的额仍在北檐。"""
    q=9 if north else 8
    hall(b,x,76,c,41,2*q+1,bays=5,h=10,base=1,style='garden',
         roof='xie',tile='gray',overhang=3,interior=False)
    for line in (c-q+2,c+q-3):
        b.fill(x-1,84,line,x+1,84,line,'cyan_terracotta')
    # 中三间沿正身柱线前出，后檩搭在前廊上。抱厦里不再套一道墙和台阶。
    b.fill(x-13,76,c+q+1,x+13,76,c+17,'smooth_stone')
    b.fill(x-12,76,c+q+1,x+12,76,c+16,'stone_bricks')
    b.fill(x-3,76,c+18,x+3,76,c+18,'polished_diorite_stairs[facing=north]')
    for j in PAIR:
        b.set(x+j*4,76,c+18,'chiseled_quartz_block')
        # 钩栏在两尽端收住，次间留可坐的低槛。前列保留中间九格敞口。
        for u in (j*5,j*12):
            a=x+u
            b.fill(a,77,c+16,a,83,c+16,WOOD)
            b.set(a,77,c+16,'polished_diorite')
            b.fill(a,84,c+q,a,84,c+17,'dark_oak_log[axis=z]')
            b.set(a,83,c+17,'dark_prismarine')
            b.set(a,82,c+17,'dark_oak_stairs[facing=north,half=top]')
            for edge in PAIR:
                b.set(a+edge,83,c+16,'dark_oak_stairs[half=top,facing='+('west' if edge>0 else 'east')+']')
        a=x+12*j
        b.fill(a,77,c+q+1,a,77,c+15,'mangrove_planks')
        b.fill(a,78,c+q+1,a,78,c+15,'mangrove_fence')
        b.fill(a,83,c+q+1,a,83,c+15,'warped_planks')
        b.fill(a,77,c+12,a,83,c+12,WOOD)
        b.set(a,77,c+12,'polished_diorite')
        b.fill(x+j*6,77,c+16,x+j*11,77,c+16,'dark_oak_stairs[facing=south]')
        b.fill(x+j*6,82,c+16,x+j*11,82,c+16,'mangrove_fence')
        # 明间两侧各一组矮榻、案几。梢间留出后廊通路与侧窗视线。
        a=x+8*j
        b.fill(a-2,77,c-3,a+2,77,c-3,'dark_oak_stairs[facing=north]')
        b.fill(a-2,77,c-2,a+2,77,c-2,'spruce_slab')
        b.fill(a-1,77,c,a+1,77,c,'dark_oak_slab[type=top]')
        b.set(a,78,c,'flower_pot')
        # 梢间隔扇，两头开门。格扇涂色及家具摆法按木构推演。
        b.fill(x+12*j,77,c-3,x+12*j,77,c+1,DARK)
        b.fill(x+12*j,78,c-3,x+12*j,82,c+1,'mangrove_fence')
        for t in (-3,1):
            b.fill(x+12*j,77,c+t,x+12*j,84,c+t,WOOD)
        b.fill(x+12*j,83,c-3,x+12*j,84,c+1,'dark_oak_log[axis=z]')
        # 内廊抱头梁下的挂落，吊灯避开明间。
        for t in (-5,5):
            b.fill(x+5*j,85,c+t,x+12*j,85,c+t,'dark_oak_log[axis=x]')
            b.set(a,84,c+t,'chiseled_sandstone')
            b.set(a,83,c+t,'lantern[hanging=true]')
    b.fill(x-12,84,c+16,x+12,84,c+16,'dark_oak_log[axis=x]')
    b.fill(x-12,83,c+16,x+12,83,c+16,'dark_prismarine')
    # 出檐两格，卷棚的小脊浅收，向北只做到正身坡面。
    for i in range(-14,15):
        for j in range(q,19):
            u,v=14-abs(i),18-j
            rise=min(u,v,5)
            turned=u+v<=2
            h=85+rise//2+int(turned)
            mat='polished_deepslate' if u==v and u<5 else (
                'deepslate_tiles' if rise%2 else 'deepslate_tile_slab')
            b.set(x+i,h,c+j,mat)
            if h>85:
                b.set(x+i,h-1,c+j,'dark_oak_slab[type=top]' if turned else 'deepslate_tiles')
            elif j==18:
                b.set(x+i,84,c+j,'dark_oak_slab[type=top]')
    t=c-q if north else c+16
    b.fill(x-2,83,t,x+2,83,t,'blue_terracotta')
    b.plaque(x,83,t+(-1 if north else 1),'秀挹岑清' if north else '林淵錦鏡',
             facing='north' if north else 'south')


def _liuxiang_quay(b,z):
    """样077-1与图91的西岸方台。岛西三间另按 _lake_west，不在这里套用。"""
    x=3480
    # 短渡北岸原有两跌与登舟点原位。南面接林径，东面留平道接西桥。
    for a,h in ((3500,68),(3504,67)):
        b.fill(a-3,h,z-30,a-1,h,z-28,'andesite')
        b.fill(a,h,z-30,a,h,z-28,'andesite_stairs[facing=west]')
        b.fill(a-3,h+1,z-30,a,71,z-28,'air')
    b.fill(3505,66,z-30,3507,66,z-28,'andesite')
    b.fill(3505,67,z-30,3507,71,z-28,'air')
    b.fill(3488,69,z+28,3493,69,z+28,'stone_brick_stairs[facing=south]')
    b.fill(3488,69,z+29,3493,69,z+34,'polished_andesite')
    b.fill(3488,69,z+35,3493,69,z+35,'stone_brick_stairs[facing=north]')
    # 地图已留的南、北两段林径。整平至踏跺前，西侧接山间的旧路。
    for d in PAIR:
        b.fill(x-5,68,z+24*d,x+5,68,z+26*d,'polished_andesite')
    b.fill(x,68,z+25,3492,68,z+27,'polished_andesite')
    b.fill(x-1,68,z-27,3497,68,z-25,'polished_andesite')
    b.fill(3494,68,z-28,3496,68,z-25,'polished_andesite')
    b.fill(x+24,68,z-4,x+27,68,z+4,'polished_andesite')
    # 样077-1 上台 185×181、外框 109×104、内框约 76×70 像素。
    # 方台轴距34、檐柱20、里柱14。围边退一线，留出四道通到阶头的素石路。
    b.fill(x-17,69,z-17,x+17,71,z+17,STONE)
    b.fill(x-17,72,z-17,x+17,72,z+17,'smooth_stone')
    for dx,dz,facing in ((0,1,'north'),(-1,0,'east'),(0,-1,'south'),(1,0,'west')):
        def span(t,l,u,h,H,part):
            b.fill(x+dx*t+dz*l,h,z+dz*t-dx*l,
                   x+dx*t+dz*u,H,z+dz*t-dx*u,part)
        for h,part in enumerate(('polished_diorite','smooth_stone','quartz_bricks','polished_diorite'),69):
            span(17,-17,17,h,h,part)
        span(16,-16,16,72,72,'polished_andesite')
        for d in PAIR:
            span(17,17*d,17*d,70,71,'quartz_pillar')
            span(17,17*d,17*d,72,72,'chiseled_quartz_block')
            for t in range(11,18):
                span(t,5*d,5*d,72,72,'polished_diorite')
        # 四边梯口有两侧垂带。中九格净宽，按图的四道横分起四级。
        # 四级高为行走取整，外两级较紧，阶脚至东桥头仍为原脚高。
        for t,h,step in ((18,72,True),(19,71,False),(20,71,True),
                         (21,70,False),(22,70,True),(23,69,True)):
            span(t,-5,5,69,h,'polished_diorite')
            span(t,-4,4,h,h,'polished_diorite_stairs[facing='+facing+']' if step else 'smooth_stone')
            for d in PAIR:
                span(t,5*d,5*d,h+1,h+1,'quartz_stairs[facing='+facing+']' if step else 'smooth_quartz_slab')
    _lake_pavilion(b,x,72,z)


def _lake_pavilion(b,x,y,z):
    """西湖西岸流香渚。重檐轮廓参复原画，台上四面留明间与回廊。"""
    r,n=10,7
    pavilion(b,x,y,z,2*n+1,sides=4,tile='gray',base=1,h=13)
    for dx,dz,facing in ((0,1,'north'),(-1,0,'east'),(0,-1,'south'),(1,0,'west')):
        def span(t,l,u,h,H,material):
            b.fill(x+dx*t+dz*l,y+h,z+dz*t-dx*l,
                   x+dx*t+dz*u,y+H,z+dz*t-dx*u,material)
        # 内圈四边七格通口。清掉通用亭式的轴中小凳、低槛与地面附阶。
        span(n,-3,3,1,2,'air')
        span(n-1,0,0,1,1,'air')
        span(n+2,-2,2,0,0,'smooth_stone')
        for s in PAIR:
            span(n,4*s,4*s,2,9,WOOD)
            span(n,4*s,4*s,10,10,'dark_prismarine')
            span(n,4*s,4*s,1,1,'polished_diorite')
            span(n+1,4*s,4*s,7,7,'dark_oak_stairs[facing='+facing+',half=top]')
        span(n,-n,n,8,8,'mangrove_log[axis='+('x' if dz else 'z')+']')
        span(n,-n+1,n-1,9,9,'red_terracotta')
        # 下檐外柱与里柱间保留一周能走人的廊，四面开中间一间。
        span(r,-r,r,7,7,'warped_planks')
        span(r,-r,r,8,8,'dark_oak_log[axis='+('x' if dz else 'z')+']')
        span(n,-n+1,n-1,10,10,'dark_prismarine')
        span(n,-n+1,n-1,11,11,'red_terracotta')
        for s in PAIR:
            span(n,5*s,(n-1)*s,1,1,'dark_oak_fence')
            span(r,5*s,(r-1)*s,1,1,'dark_oak_fence')
            span(r-1,5*s,(r-2)*s,1,1,'spruce_slab')
            for i in (4*s,r*s):
                span(r,i,i,1,1,'chiseled_quartz_block')
                span(r,i,i,2,6,WOOD)
                span(r+1,i,i,7,7,f'dark_oak_stairs[facing={facing},half=top]')
                span(r+1,i,i,8,8,'dark_prismarine')
                span(r+2,i,i,8,8,f'dark_oak_stairs[facing={facing},half=top]')
            span(n,4*s,4*s,10,12,WOOD)
        span(r-1,0,0,8,8,'chiseled_sandstone')
        span(r-1,0,0,7,7,'lantern[hanging=true]')
    # 下檐自外端缓起，斜脊接至上层四隅。
    for i in range(-r-3,r+4):
        for j in range(-r-3,r+4):
            a,t=sorted((abs(i),abs(j)))
            if t<=n:continue
            k=r+3-t
            h=y+8+(k+1)//3+max(0,a-r)//2
            if a==t:
                b.set(x+i,h,z+j,'polished_deepslate')
                b.set(x+i,h+1,z+j,'dark_prismarine_slab')
            else:
                b.set(x+i,h,z+j,'deepslate_tile_slab' if k%3!=1 else 'deepslate_tiles')
            if t>=r+2:
                b.set(x+i,h-1,z+j,'dark_oak_slab[type=top]' if t==r+3 else 'deepslate_tiles')
            elif h>y+9:
                b.set(x+i,h-1,z+j,'deepslate_tiles')


def _half_moon(b,x,z):
    """台面仍在五级石阶之上。参《圆明园的故事》页序178图4的散石、土坡。"""
    # 西坡正中起磴，两旁有高低石肩。石脚按几条错开的岩层收进，
    # 顶面留赏月处和碑前通路，弯栏止于两端，不沿外边逐格砌成直壁。
    for j in range(-21,22):
        root=sqrt(max(0,1-(j/21)**2))
        left=39-round(6*root+1.5*sin(j*.57))
        right=42+round(19*root+sin(j*1.8)+.9*sin(.6*j))
        rail=38+round(sqrt(max(0,18**2-j*j)))
        if abs(j)<=4:left=38
        for i in range(left,right+1):
            d=min(right-i+1,21-abs(j),i-left+1)
            top=min(5,d+(i+j*3)%2) if d else 1
            if abs(j)<=4:top=min(5,1+(i-38)//2,top)
            deck=abs(j)<=15 and 46<=i<=rail
            if deck:top=5
            a,c=x+i,z+j
            for k in range(top):
                vein=(i//4+(j+k//2)//3+k//2)%6
                mat=('tuff','andesite','andesite','stone','andesite','tuff')[vein]
                if k==top-1 and (deck or abs(j)<=4 and i<=46):
                    mat='smooth_stone' if i<rail else 'polished_andesite'
                b.set(a,76+k,c,mat)
            if deck and i==rail:
                b.set(a,81,c,'diorite_wall')
            elif not deck and abs(j)>5 and 0<top<5:
                if (i*7+j*11)%8<3:
                    b.set(a,76+top,c,'andesite_slab')
                elif (i*9+j*4)%13==3:
                    b.set(a,75+top,c,'moss_block')
    for j in range(-15,15):
        a=38+round(sqrt(18**2-j*j))
        c=38+round(sqrt(18**2-(j+1)**2))
        if a!=c:
            # 整格折线的两端向内咬合，栏角立在石面上。
            b.set(x+min(a,c),81,z+j+int(c>a),'diorite_wall')
    for k in range(5):
        b.fill(x+38+k*2,76+k,z-3,x+38+k*2,76+k,z+3,'andesite_stairs[facing=east]')
    for j in PAIR:
        for k in (0,2,4):
            b.set(x+39+k*2,77+k,z+4*j,'andesite_slab')
        # 西麓石肩及石台两头的高低收口。南台头矮，西看主楼处留出空隙。
        for a,c,width,h in ((40,8,2,2),(42,11,2,3),(44,14,2,1),(46,16,1,2),(42,17,1,1)):
            for i in range(-width,width+1):
                l=width-abs(i)//2
                H=80+h-(abs(i)+int(j==1))//2
                b.fill(x+a+i,76,z+(c-l)*j,x+a+i,H,z+(c+l)*j,'andesite' if i else 'tuff')
                b.fill(x+a+i,H,z+(c-l)*j,x+a+i,H,z+(c+l)*j,'stone')
                if not i:
                    b.fill(x+a,H+1,z+(c-1)*j,x+a,H+1,z+(c+1)*j,'andesite_slab')


def _lake_gardens(b,x,z):
    """图91四隅曲线各有展收。以复原图的峰石、林木拟合，留出内外环路。"""
    # 卷0图91。以图上主阁约(809,1600)为原点，逐行量两侧石脚。
    # 以下为正交化后的(离中线排数、石脚内外边)，不将卷4后期图的内线作穿山洞。
    bands=(
        (-1,-1,((21,52,55),(23,47,58),(26,44,59),(29,41,58),
                (32,33,55),(36,31,51),(40,26,49),(43,25,46),(45,26,41),(47,33,37))),
        ( 1,-1,((20,44,47),(22,42,48),(26,36,47),(29,31,45),
                (33,29,44),(36,27,42),(40,27,35),(43,25,32),(46,25,29))),
        (-1, 1,((23,53,57),(27,50,58),(31,46,57),(35,44,57),
                (38,35,58),(42,28,51),(45,26,46),(49,28,40),(51,32,35))),
        ( 1, 1,((22,51,54),(26,48,55),(29,46,55),(33,46,52),
                (37,38,49),(40,36,48),(44,30,46),(47,26,44),(51,26,37),(53,28,32))))
    # 东南腰部内收，给望阁旧站位留步。
    # 两条错落的石脉在地面相接，内折处收为鞍部。南北檐前与近栏的路不垫高。
    for sx,sz,rows in bands:
        for (j0,l0,h0),(j1,l1,h1) in zip(rows,rows[1:]):
            for j in range(j0,j1+int(j1==rows[-1][0])):
                u=(j-j0)/(j1-j0)
                lo=round(l0+(l1-l0)*u)
                hi=round(h0+(h1-h0)*u)
                # 台面约束。东南额外留出临栏曲行道，东北让出原上岛折线。
                for i in range(lo,hi+1):
                    if i*i+j*j>63**2:continue
                    X,Z=x+i*sx,z+j*sz
                    b.set(X,75,Z,'grass_block')
                    span=hi-lo
                    w=min(i-lo,hi-i)
                    if not w and (i+2*j)%4==2:continue
                    seam=abs(i-lo-round(span*.56)-round(1.6*sin(j*.68+sx)))
                    k=1+min(w,2)+int(w>2 and (i+2*j)%9<3)
                    if span>6 and seam<2:k=1+int(seam and w>1)
                    if (j+i//2)%7==0:k=max(1,k-1)
                    for q in range(k):
                        vein=((i+q)//3+(j-q)//2+sx*sz)%7
                        m=('andesite','tuff','andesite','stone','tuff','stone','andesite')[vein]
                        if q==k-1 and (3*i+j)%5 in (1,3):m='andesite_slab'
                        b.set(X,76+q,Z,m)
    # 峰石以上下错移的几个石层相叠，同一层有暗纹、破面和挑出的边口。
    def peak(a,c,r,profile):
        for k,(dx,dz,width) in enumerate(profile):
            y=76+k
            for i in range(-width,width+1):
                v=round(sqrt((width+.3)**2-i*i)*r)
                t=(c+a+i*2+k//2)%3-1
                for j in range(-v,v+1):
                    q=i+dx
                    s=j+dz+int(t==1 and width>2)
                    vein=(k//2+(a+q)//3+(c+s)//4)%7
                    mat=('stone','tuff','andesite','andesite','stone','andesite','tuff')[vein]
                    X,Z=x+a+q,z+c+s
                    b.set(X,y,Z,mat)
                    if k==len(profile)-1 and abs(i)<width and j*t>0:
                        b.set(X,y+1,Z,'andesite_slab')
    low=((0,0,3),(-1,0,3),(-1,1,2),(-2,0,1))
    steep=((0,0,4),(0,0,3),(1,0,3),(2,0,2),(2,-1,3),(1,-1,3),
           (0,0,2),(0,0,2),(-1,0,1))
    for a,c,r in ((-50,-25,.75),(-45,-31,1.3),(-40,-39,.8),(-32,-42,.75),
                  (44,-25,.8),(37,-28,.7),(29,-42,1.2),(-55,29,.9),
                  (-38,39,.8),(-28,45,.9),(50,25,.8),(38,40,1.1),(28,47,.8)):
        peak(a,c,r,low)
    for a,c,r in ((-45,-36,1.1),(-33,-40,.9),(32,-35,1.1),
                  (-56,25,.7),(-34,43,.8),(48,27,.8),(31,46,1.05)):
        peak(a,c,r,steep)
    # 两斜面各一处石眼，顶石跨过两侧石脚。并非通行山洞。
    for a,c in ((31,46),(-45,-36)):
        b.fill(x+a,79,z+c-5,x+a+1,80,z+c+5,'air')
        b.fill(x+a-1,81,z+c,x+a+2,81,z+c,'stone')
    # 卷152页176前景。东南两团之间见肩脊、涡孔与低矶。孔只透光，非人行道。
    # 斜挑的主峰用两足托中梁，背侧下压，不高过树冠。石形与石质取拟。
    shoulder=((0,0,4),(0,0,4),(-1,0,4),(-1,0,3),(0,0,3),
              (0,0,3),(0,1,2),(1,1,2),(1,1,2),(2,1,1),(2,1,1))
    peak(40,39,.78,shoulder)
    peak(48,34,.82,((0,0,3),(0,0,3),(-1,1,3),(0,1,2),(1,1,1),(1,1,1)))
    peak(36,44,1.02,((0,0,3),(0,0,3),(0,1,2),(-1,1,2),(-1,1,1)))
    for u,v,k in ((40,39,80),(42,40,84),(48,35,79)):
        b.fill(x+u,k,z+v-4,x+u,k,z+v+4,'air')
    b.fill(x+40,81,z+36,x+40,81,z+42,'air')
    b.fill(x+39,82,z+39,x+41,82,z+39,'andesite')
    b.set(x+41,85,z+40,'tuff')
    b.set(x+42,85,z+40,'stone')
    # 复原图有高树遮映。枝杈向外出挑，避开两条主视线和各处檐角。
    def tree(u,v,h,side):
        X,Z=x+u,z+v
        b.fill(X,76,Z,X,75+h,Z,'spruce_log')
        for k,(dx,dz,y,w) in enumerate(((5,-2,6,4),(-4,2,4,4),(1,4,3,3),(0,0,0,4))):
            a,c,H=X+dx*side,Z+dz,75+h-y
            if k<3:
                b.branch(X,H-3,Z,a,H,c,'spruce_log[axis='+('x' if k<2 else 'z')+']')
            for t in range(-1,3):
                l=w-max(0,t)
                for i in range(-l,l+1):
                    for j in range(-l,l+1):
                        if i*i+j*j>l*l+((u+3*i+j*v)%5)-2:continue
                        if b.get(a+i,H+t,c+j) in ('air',None):
                            b.set(a+i,H+t,c+j,'spruce_leaves[persistent=true]')
    for p in ((-52,-28,16,-1),(-38,-43,13,1),(38,-33,17,1),(30,-41,13,-1),
              (-56,25,15,-1),(-32,47,17,-1),(52,30,14,1),(35,45,16,1)):
        tree(*p)


def _lake_balcony(b,x,z):
    """卷152页176。上檐下独立檐柱、朱槛及浅色平座边。柱高与细部推拟。"""
    for dx,dz in ((0,1),(-1,0),(0,-1),(1,0)):
        def put(i,t,y,h,m):
            a,c=x+t*dx+i*dz,z+t*dz-i*dx
            b.fill(a,y,c,a,h,c,m)
        for f,r in ((98,10),(87,14)):
            for i in range(-r,r+1):
                if f==87 and abs(i)<8:continue
                put(i,r,f-1,f-1,'smooth_sandstone')
                put(i,r,f+6,f+6,'dark_oak_log[axis='+('x' if dz else 'z')+']')
                if abs(i) in ((10,8,3) if f==98 else (14,9)):
                    put(i,r,f,f,'chiseled_quartz_block')
                    put(i,r,f+1,f+5,WOOD)
                    put(i,r,f+6,f+6,'warped_planks')
                    if abs(i)<r:
                        put(i,r+1,f+6,f+6,'dark_prismarine')
                        for v in PAIR:
                            put(i+v,r,f+5,f+5,'dark_oak_slab[type=top]')
            if f==87:
                for i in range(-7,8):
                    put(i,19,86,86,'smooth_sandstone')
        # 卷152页176南向外柱横1171、1190、1238、1292、1336、1356。
        # 内扇仍三间，两端添廊柱，一线上成五段。三层檐步内转角不设落地分隔。
        for d in PAIR:
            for k in (3,8,10):
                if k<10:
                    put(d*k,9,104,104,'dark_oak_log[axis='+('z' if dz else 'x')+']')
                put(d*k,10,105,105,'chiseled_sandstone')
                put(d*k,11,105,105,'dark_prismarine')
        # 最上层隔窗下槛与腰枋，四个明间通向檐下平座。内柱不能挤入楼梯。
        for i in (-7,-6,-5,-4,-3,3,4,5,6,7):
            put(i,8,99,99,'stripped_mangrove_log[axis='+('x' if dz else 'z')+']')
            put(i,8,103,103,'mangrove_fence' if abs(i)%2 else WOOD)
        for s in PAIR:
            put(5*s,6,104,104,'warped_planks')
            put(5*s,6,105,105,'dark_oak_log[axis='+('z' if dz else 'x')+']')
        for i in range(-8,9):
            put(i,9,107,107,'red_terracotta' if abs(i)<8 else WOOD)
    # 宝座与围屏见卷570页123。扶手、坐垫、屏框作简化轮廓，屏心不增图记。
    for i in PAIR:
        a=x+i*2
        b.fill(a,78,z-4,a,78,z-3,'dark_oak_fence')
        b.set(a,79,z-4,'cut_sandstone_slab')
        b.set(a,77,z-3,'dark_oak_planks')
        b.fill(x+4*i,77,z-5,x+4*i,81,z-5,'stripped_dark_oak_log')
        b.set(x+4*i,82,z-5,'chiseled_sandstone')
        b.fill(x+3*i,77,z-6,x+3*i,81,z-6,'stripped_mangrove_log')
    b.fill(x-1,78,z-4,x+1,78,z-4,'yellow_carpet')
    b.fill(x-2,81,z-7,x+2,81,z-7,'dark_oak_log[axis=x]')


def _lake_east(b,x,z):
    """卷0图91及卷4图4-3-7后期平面。东侧三间和山面，未见原立样。"""
    # 在旧石台西坡后放样。东西各有一组正阶，两短面为山墙。
    # 叠石与建筑的高差无断面。共用台面，白碑保留原坐标，落在北一间西檐下。
    a=x+54
    for t in range(-16,17):
        edge=39+round(sqrt(25**2-t*t))
        for j in range(46,max(edge,63)+1):
            if j==46 and abs(t)<=3:continue  # 保留西阶最上一级
            c=z+t
            inside=j<=edge or (j<=63 and abs(t)<=14)
            if not inside:continue
            if b.get(x+j,81,c)=='diorite_wall':
                b.set(x+j,81,c,'air')
            for h in range(76,80):
                if b.get(x+j,h,c) in (None,'air','andesite_slab'):
                    b.set(x+j,h,c,'stone' if (h+t//3)%3 else 'tuff')
            b.set(x+j,80,c,'polished_andesite' if j in (46,63) or abs(t)==14 else 'smooth_stone')
        if 4<abs(t)<=14:
            e=max(edge,63)
            # 抱台两端收拢到山墙，弧线在东面石磴处断开。
            b.set(x+e,81,z+t,'diorite_wall')
            if abs(t)==5:b.set(x+63,81,z+t,'diorite_wall')
    # 图4-3-7后期图。两侧廊步等深，内列约为廊步的二倍半。基台沿用原石界。
    # 东西柱心相对中线各取四、七格；山面从石边各收进一格。屋南北三开间。
    for d in PAIR:
        t=z+12*d
        b.fill(a-7,80,t,a+7,80,t,'polished_diorite')
        b.fill(a-7,81,t,a+7,88,t,'white_terracotta')
        b.fill(a-7,81,t,a+7,82,t,'polished_andesite')
        b.fill(a-8,81,z+14*d,a+9,81,z+14*d,'diorite_wall')
        b.fill(a+9,81,z+4*d,a+10,81,z+4*d,'chiseled_quartz_block')
    for k in range(5):
        j=a+10+k
        b.fill(j,76,z-4,j,80-k,z+4,'polished_andesite')
        b.fill(j,80-k,z-3,j,80-k,z+3,'polished_diorite_stairs[facing=west]')
        for d in PAIR:
            b.set(j,81-k,z+4*d,'smooth_stone_slab' if k else 'chiseled_quartz_block')
    for i in (-7,-4,4,7):
        X=a+i
        # 各外列下枋接檐，各内列留出碑首以上的空缝。
        if abs(i)==7:
            b.fill(X,88,z-12,X,88,z+12,'dark_oak_log[axis=z]')
        else:
            b.fill(X,88,z-12,X,88,z+12,'dark_oak_slab[type=top]')
        b.fill(X,89,z-12,X,89,z+12,'dark_prismarine')
        for t in (-12,-4,4,12):
            b.set(X,81,z+t,'chiseled_quartz_block')
            b.fill(X,82,z+t,X,87,z+t,WOOD)
            b.set(X,87,z+t,'warped_planks')
            b.set(X,88,z+t,'dark_oak_log[axis=z]')
            if abs(i)==7:
                v=1 if i>0 else -1
                b.set(X+v,87,z+t,'dark_oak_stairs[half=top,facing='+('west' if i>0 else 'east')+']')
                b.set(X+v,88,z+t,'warped_planks')
                b.set(X+2*v,88,z+t,'dark_prismarine')
            for side in PAIR:
                if abs(t+side)<12:
                    b.set(X,87,z+t+side,'mangrove_stairs[half=top,facing='+('north' if side>0 else 'south')+']')
        if abs(i)==4:
            # 见两坡内柱线，隔扇取拟。西北次间让出碑座，一侧留进出赏碑的步道。
            for t in range(-11,12):
                if abs(t)<=4 or (i<0 and t<0):continue
                b.fill(X,81,z+t,X,82,z+t,'mangrove_planks')
                b.fill(X,83,z+t,X,86,z+t,WOOD if abs(t)==8 else 'white_stained_glass_pane')
                b.set(X,87,z+t,'dark_oak_fence')
            b.fill(X,87,z-2,X,87,z+2,'mangrove_fence')
        elif i>0:
            for t in range(5,12):
                for d in PAIR:
                    b.set(X,81,z+t*d,'dark_oak_fence')
    for t in (-12,-4,4,12):
        b.fill(a-7,89,z+t,a+7,89,z+t,'dark_oak_log[axis=x]')
        if abs(t)==4:
            b.set(a,88,z+t,'lantern[hanging=true]')
            for d in PAIR:
                b.fill(a+5*d,88,z+t,a+6*d,88,z+t,'dark_oak_log[axis=x]')
        else:
            for i in range(-6,7):
                b.fill(a+i,90,z+t,a+i,90+(7-abs(i))//2,z+t,'dark_oak_planks' if i else WOOD)
    # 侧影参卷152页176，单檐，南北山面有收束；装饰和灯位拟。
    for i in range(-10,11):
        for t in range(-14,15):
            m,n=abs(i),abs(t)
            rise=(0,1,2,3,4,5,6,7,8,9,11)[10-m]
            h=89+rise//2+int(m>7 and n==14)
            X,Z=a+i,z+t
            if n==12 and m<7 and h>90:
                b.fill(X,90,Z,X,h-1,Z,'dark_oak_planks' if i else WOOD)
            b.set(X,h-1,Z,'dark_oak_slab[type=top]' if m in (6,10) or n==14 else 'deepslate_tiles')
            b.set(X,h,Z,'polished_deepslate' if not m or n==14 else
                  'deepslate_tiles' if rise%2 else 'deepslate_tile_slab')
            if not m or n==14 and m>7:
                b.set(X,h+1,Z,'dark_prismarine_slab' if n<14 else 'dark_prismarine')
    for d in PAIR:
        for i in (-6,6):
            b.set(a+i,88,z+2*d,'dark_oak_planks')
            b.set(a+i,87,z+2*d,'lantern[hanging=true]')


def _lake_west(b,x,z):
    """图91和图4-3-7。岛西狭长三间，两面出阶。重檐、栏座和格心推拟。"""
    # x 为西屋正中。流香渚方亭在隔湖西岸，四面踏道不复用在这里。
    xs=(-7,-4,4,7)
    zs=(-11,-4,4,11)
    beam='dark_oak_log[axis=x]'
    tie='dark_oak_log[axis=z]'
    b.fill(x-8,76,z-12,x+8,76,z+12,'polished_diorite')
    b.fill(x-7,76,z-11,x+7,76,z+11,'smooth_stone')
    b.fill(x-3,76,z-10,x+3,76,z+10,'spruce_planks')
    for s in PAIR:
        # 南北山面收住，外台边退一格留出绕行的石沿。
        t=z+11*s
        b.fill(x-7,77,t,x+7,82,t,'white_terracotta')
        b.fill(x-7,77,t,x+7,78,t,'polished_andesite')
        b.fill(x-7,83,t,x+7,83,t,'warped_planks')
        for d in (9,10,11):
            a=x+s*d
            b.fill(a,76,z-4,a,76,z+4,'polished_diorite')
            if d==11:
                face='west' if s>0 else 'east'
                b.fill(a,76,z-3,a,76,z+3,'polished_diorite_stairs[facing='+face+']')
            for u in PAIR:
                b.set(a,77,z+4*u,'smooth_quartz_slab' if d!=9 else 'chiseled_quartz_block')
        # 两次间收槛，内柱之间留透光的格心。廊内凳面压在栏板内侧。
        a=x+4*s
        for u in PAIR:
            for d in range(5,11):
                t=z+u*d
                b.set(x+7*s,77,t,'dark_oak_fence')
                if d in (5,10):
                    b.set(x+7*s,78,t,'dark_oak_slab')
                if 6<=d<=9:
                    b.set(x+6*s,77,t,'spruce_slab')
                b.fill(a,77,t,a,78,t,'mangrove_planks')
                b.fill(a,79,t,a,81,t,'dark_oak_fence' if d in (6,9) else 'white_stained_glass_pane')
                b.set(a,82,t,'stripped_spruce_log[axis=z]')
                b.set(a,83,t,'mangrove_fence')
        b.fill(a,83,z-3,a,83,z+3,'dark_oak_fence')
    # 两个七格次间夹一八格明间。中路贯通，两廊各留两格柱净距。
    for i in xs:
        a=x+i
        b.fill(a,83,z-11,a,83,z+11,'warped_planks')
        b.fill(a,84,z-11,a,84,z+11,tie)
        for d in zs:
            t=z+d
            b.set(a,77,t,'chiseled_quartz_block')
            b.fill(a,78,t,a,82,t,WOOD)
            b.set(a,83,t,'dark_prismarine')
            for u in PAIR:
                if abs(d+u)<11:
                    b.set(a,82,t+u,'mangrove_stairs[half=top,facing='+('north' if u>0 else 'south')+']')
            if abs(i)==7:
                sign=i//7
                b.set(a+sign,83,t,'dark_oak_stairs[half=top,facing='+('west' if sign>0 else 'east')+']')
                b.set(a+sign,84,t,'warped_planks')
                b.set(a+2*sign,84,t,'dark_prismarine')
            else:
                b.fill(a,85,t,a,86 if abs(d)==11 else 89,t,WOOD)
    for j in zs:
        b.fill(x-7,84,z+j,x+7,84,z+j,beam)
        if abs(j)==4:
            for s in PAIR:
                b.set(x+5*s,83,z+j,'lantern[hanging=true]')
    # 腰檐内用短柱承上架，不作二层楼。四隅收成斜脊，沿南北中线起短正脊。
    for s in PAIR:
        a=x+4*s
        b.fill(a,87,z-8,a,89,z+8,'dark_prismarine')
        b.fill(a,88,z-8,a,88,z+8,'mangrove_fence')
        b.fill(a,89,z-8,a,89,z+8,tie)
        for t in (-8,-4,0,4,8):
            b.fill(a,87,z+t,a,88,z+t,WOOD)
        t=z+8*s
        b.fill(x-3,87,t,x+3,87,t,'dark_prismarine')
        b.fill(x-3,88,t,x+3,88,t,'mangrove_fence')
        b.fill(x-4,89,t,x+4,89,t,beam)
        b.set(x,88,t,WOOD)
    for d in (-8,-4,4,8):
        b.fill(x-5,89,z+d,x+5,89,z+d,beam)
        b.fill(x-2,91,z+d,x+2,91,z+d,beam)
        for i in PAIR:
            b.set(x+2*i,90,z+d,WOOD)
    for r,base in ((10,85),(7,90)):
        for i in range(-r,r+1):
            for j in range(-r-4,r+5):
                u,v=abs(i),abs(j)-4
                m=max(u,v)
                if r==10 and m<4:continue
                rise=(0,1,2,2,3,4,5) if r==10 else (0,1,2,3,4,6,8,10)
                lift=rise[r-m]+int(min(u,v)>=r-1)
                h=base+lift//2
                a,t=x+i,z+j
                if m==r:
                    b.set(a,h-1,t,'dark_oak_slab[type=top]')
                else:
                    # 斜坡下包椽板。上檐经腰枋落在里柱，折角补到两面瓦底。
                    if abs(j) in (4,8) and m<=5:
                        b.set(a,h-1,t,beam)
                    else:
                        b.set(a,h-1,t,'dark_oak_planks')
                if u==v or not m:
                    b.set(a,h,t,'polished_deepslate')
                    b.set(a,h+1,t,'dark_prismarine_slab' if m else 'dark_prismarine')
                else:
                    b.set(a,h,t,'deepslate_tiles' if lift%2 else 'deepslate_tile_slab')
    for s in PAIR:
        b.set(x,97,z+s*4,'polished_blackstone_slab')


def _lake_wings(g,u,v):
    b=g.b
    x,z=P(u,v)
    _lake_hall(b,x,z-44,True)
    _lake_hall(b,x,z+44,False)
    _lake_west(b,x-53,z)
    _half_moon(b,x,z)
    _lake_east(b,x,z)
    # 卷152页178图1、卷571页30，正面投影高宽约1.52，碑身宽为下枋约0.35。
    # 高仍九格，底改六格，二格宽素身。覆莲以高低相间的石面意写，不代刻诗印。
    a,c=x+48,z-8
    b.fill(a-1,81,c-3,a+1,81,c+2,'polished_diorite')
    b.fill(a,82,c-3,a,82,c+2,'smooth_quartz')
    for i in PAIR:
        face='east' if i<0 else 'west'
        for j in range(-3,3):
            b.set(a+i,82,c+j,'quartz_stairs[facing='+face+']' if j in (-3,-1,0,2) else 'chiseled_quartz_block')
    b.fill(a,83,c-1,a,87,c,'quartz_block')
    b.fill(a,88,c-1,a,89,c,'chiseled_quartz_block')
    for j,face in ((-2,'south'),(1,'north')):
        b.set(a,88,c+j,'quartz_stairs[half=top,facing='+face+']')
        b.set(a,89,c+j,'quartz_stairs[facing='+face+']')
    g.visit('半月台',u+12.5,v,80)


def _lake_balustrade(b,x,z,radius,y):
    """两周白石栏板。循圆外弧正交转折，四向各让出二十一格供抱台接栏。"""
    # 各段取同一圆上相邻采样点。斜角只在内侧补一块，避免墙脚悬出台边。
    rail=set()
    u,v=0,radius
    for k in range(1,1201):
        t=2*pi*k/1200
        i,j=round(radius*sin(t)),round(radius*cos(t))
        rail.add((i,j))
        if i!=u and j!=v:
            rail.add((u,j) if u*u+j*j<i*i+v*v else (i,v))
        u,v=i,j
    for i,j in sorted(rail):
        if min(abs(i),abs(j))<11:continue
        a,c=x+i,z+j
        face=('west' if i>0 else 'east') if abs(i)>abs(j) else (
              'north' if j>0 else 'south')
        # 望柱间栏身外侧微退，内侧齐平。扶手半格，低于站立视线。
        b.set(a,y,c,'quartz_stairs[half=top,facing='+face+']')
        b.set(a,y+1,c,'smooth_quartz_slab')
    for k in range(48):
        i,j=round(radius*sin(pi*k/24)),round(radius*cos(pi*k/24))
        if min(abs(i),abs(j))>10:
            a,c=x+i,z+j
            b.set(a,y,c,'quartz_pillar')
            b.set(a,y+1,c,'chiseled_quartz_block')
            b.set(a,y+2,c,'quartz_slab')
    for i in PAIR:
        for j in PAIR:
            for p,q in ((11,radius-1),(radius-1,11)):
                b.set(x+p*i,y,z+q*j,'quartz_pillar')
                b.set(x+p*i,y+1,z+q*j,'chiseled_quartz_block')
                b.set(x+p*i,y+2,z+q*j,'quartz_slab')


def _lake_dock(b,x,z,dx,dz,face):
    """四向石抱台。分别按两层台的转折与晚图的成对侧基落样。"""
    def row(j,l,r,h,H,m):
        b.fill(x+j*dx-l*dz,h,z+j*dz+l*dx,x+j*dx-r*dz,H,z+j*dz+r*dx,m)
    def point(j,t,h,m):
        b.set(x+j*dx-t*dz,h,z+j*dz+t*dx,m)
    # 码头的底层外缘、陆水切线和登船位沿用已验的坐标。
    for j in range(77,96):
        row(j,-15,15,61,65,STONE)
        row(j,-15,15,66,68,'polished_diorite')
    b.water(x+96*dx-10*dz,z+96*dz+10*dx,x+98*dx+10*dz,z+98*dz-10*dx)
    for j in range(3):
        row(95+j,-9,9,61,68-j,STONE)
        row(95+j,-8,8,68-j,68-j,'stone_brick_stairs[facing='+face+']')
        row(95+j,-8,8,69-j,70,'air')
    # 接两圈石栏。上、下两跑之间留横向歇脚处。两段缓踏分开，
    # 中心仍对齐原圆台轴，上段末步紧收，两阶间保留两列净空。
    for start,ground,count,radius in ((70,76,4,69),(80,72,3,79)):
        low=ground-count
        last=start+count*2-2-int(count==4)
        for j in range(start-1,last+1):
            depth=j-start+1+int(count==4 and j==last)
            top=ground-depth//2
            row(j,-6,6,low-1,top-1,'polished_diorite')
            if depth%2:
                row(j,-5,5,top-1,top-1,'quartz_stairs[facing='+face+']')
            else:
                row(j,-5,5,top-1,top-1,'smooth_stone')
            for d in PAIR:
                point(j,6*d,top,'quartz_pillar')
                point(j,6*d,top+1,'smooth_quartz_slab' if not depth%2 else 'quartz_stairs[facing='+face+']')
        for d in PAIR:
            # 中央十一格净阶，望柱之间横向接回旧圆栏。
            for t in range(7,11):
                point(radius,t*d,ground-1,'polished_diorite')
                point(radius,t*d,ground,'quartz_stairs[half=top,facing='+face+']')
                point(radius,t*d,ground+1,'smooth_quartz_slab')
                if radius==69:
                    row(radius,t*d,t*d,72,ground-2,'polished_andesite')
                else:
                    row(radius,t*d,t*d,69,ground-2,'polished_diorite')
            for j,h in ((radius,ground),(last,low+1)):
                point(j,6*d,h,'quartz_pillar')
                point(j,6*d,h+1,'chiseled_quartz_block')
                point(j,6*d,h+2,'quartz_slab')
    for d in PAIR:
        # 两侧同样的长方分格与内侧缺口见卷4后期图，图91不画具体构造。
        # 仅作低石槛、石条和踏面，不臆设门亭与封房。
        for j in range(80,96):
            point(j,15*d,68,'smooth_quartz')
            point(j,15*d,69,'quartz_pillar' if j in (80,87,95) else 'quartz_stairs[half=top,facing='+face+']')
            point(j,15*d,70,'smooth_quartz_slab')
            if 80<=j<=90:
                row(j,8*d,13*d,68,68,'smooth_stone')
                if j in (80,90):
                    row(j,8*d,13*d,69,69,'polished_diorite')
                else:
                    point(j,13*d,69,'polished_diorite')
                    if j not in (84,85,86):point(j,8*d,69,'polished_diorite_slab')
        for j in (80,87,95):
            point(j,15*d,70,'chiseled_quartz_block')
            point(j,15*d,71,'quartz_slab')
        for j in (82,88):
            point(j,8*d,69,'chiseled_quartz_block')
        row(95,10*d,14*d,69,69,'smooth_quartz')
        row(95,10*d,14*d,70,70,'smooth_quartz_slab')
        # 前口四点列成一线。桥旁留两处水阶，不能将栏横接到近岸足位。
        for t in (4,11):
            if dx==-1 and t==4:continue
            point(93,t*d,69,'chiseled_quartz_block')
            point(93,t*d,70,'quartz_slab')
        for j in (81,95):
            point(j,15*d,70,'chiseled_quartz_block')
            point(j,15*d,71,'lantern')
    # 图4-3-7 后期图四点共框。用齐平镶边交代轮廓，不据四点补柱和顶。
    # 西桥口留通铺，北埠既有靠船脚位留原石。踏口和外沿不变。
    for j in (92,93,94):
        for t in range(-12,13):
            if j==93 and abs(t)!=12:
                continue
            if (dx==-1 and abs(t)<=5) or (dz==-1 and t==-9):
                continue
            point(j,t,68,'polished_andesite' if abs(t)<12 else 'smooth_quartz')
    for j in range(22,70):
        row(j,-5,5,75,75,'polished_diorite')


def _liuxiang_pool_house(b):
    """西湖小池西北横三间。全图书00005462及准底图91，前廊、门窗与做法推拟。"""
    # 台明随坡埋脚，南临池弯，各自收阶接地。不占东南山嘴下的水。
    b.fill(3429,71,1526,3451,83,1540,'air')
    b.fill(3429,68,1527,3451,69,1539,STONE)
    b.fill(3437,68,1540,3443,68,1541,STONE)
    b.fill(3437,68,1525,3443,68,1526,STONE)
    hall(b,3440,69,1533,21,11,bays=3,roof='gable',style='garden',
         facing='s',base=2,h=7,overhang=2,interior=False)
    b.fill(3437,70,1525,3443,74,1525,'air')
    b.fill(3437,70,1541,3443,74,1541,'air')
    b.fill(3437,69,1542,3443,73,1542,'air')
    b.fill(3437,68,1542,3443,68,1542,PAVING)
    # 两次间仅放窗下坐具，明间通前后，灯依内梁。没有足够证据定名和用途。
    for d in PAIR:
        x=3440+4*d
        b.set(x,75,1533,'lantern[hanging=true]')
        b.fill(x,71,1535,x+4*d,71,1535,'dark_oak_stairs[facing=south]')
        b.set(x,71,1535,'dark_oak_slab')
        b.set(x+4*d,71,1535,'dark_oak_slab')


def _haiyue_bridge(g,z):
    """书00005462的西来桥口。保留咸丰后期方案，七券、雁翅与石色拟。"""
    b=g.b
    # 中段本在西湖，若把全桥强制成浅池，会在六墩间形成连续宽十一格的横埂。
    g.bridge((941,599),(974.5,599),r=5,rise=6,arches=7,wet=False)
    for lo,hi in ((3514,3530),(3620,3636)):
        b.water(lo,z-5,hi,z+5)
    # 岛头伸出圆形退水线一格，两旁各留两格护住桥侧水缝。
    b.water(3635,z-7,3635,z+7)
    # 中五孔的起券处，脚下仍是湖水。向墩的一端落低，向孔心收半步。
    # 水线上一、二层若仍作整砖，合成时会被当作实墩一直填到底。
    for a in range(3531,3620):
        if b.get(a,65,z):
            continue
        for y in (66,67):
            if not b.get(a,y,z):
                continue
            facing='west' if b.get(a-1,y,z) else 'east'
            b.fill(a,y,z-5,a,y,z+5,'stone_brick_stairs[half=top,facing='+facing+']')
            break
    # 岸头踏道外两侧的石脚顺岸收尽，岛头贴原抱台的中段，给两旁踏水留口。
    for d in PAIR:
        for a in range(3513,3517):
            side=z+6*d
            b.fill(a,64,side,a,65,side,STONE)
            b.fill(a,66,side,a,67,side,'polished_diorite')
            b.set(a,68,side,'smooth_stone')
        b.fill(3516,64,z+7*d,3516,67,z+7*d,'andesite')
        b.set(3516,68,z+7*d,'polished_andesite')
        b.fill(3514,71,z+5*d,3514,72,z+5*d,'air')
        b.set(3640,71,z+5*d,'air')
        for a in (3514,3515):
            b.set(a,69,z+5*d,'polished_diorite')
            b.set(a,70,z+5*d,'polished_diorite_slab')
        for a in (3513,3516,3636,3642):
            b.fill(a,69,z+5*d,a,70,z+5*d,'polished_diorite')
            b.set(a,71,z+5*d,'chiseled_quartz_block')
            b.set(a,72,z+5*d,'smooth_quartz_slab')
        for a in range(3637,3642):
            b.set(a,69,z+5*d,'polished_diorite')
            b.set(a,70,z+5*d,'smooth_quartz_slab')


def finish_liuxiang_landing168(A, low, ox=0, oz=0):
    """在实坡完成后收短桥北堍。踏石仅贴原落差，勿以台基占地重算山坡。"""
    from blockstates import sid
    # 先验两面接地、三列凹地和旧桥北端。新层不参与扩岸，不连到西侧夹墙。
    def block(x, y, z):
        return A[z-oz, y-low, x-ox]

    plan = []
    for x in range(3487, 3490):
        assert block(x, 69, 1614) == sid('grass_block') and block(x, 70, 1614) == sid('air')
        assert block(x, 69, 1618) == sid(PAVING) and block(x, 70, 1618) == sid('air')
        for z in (1615, 1616, 1617):
            assert block(x, 67, z) == sid('dirt') and block(x, 70, z) == sid('air')
            plan.append((x, 68, z, sid('grass_block'), sid(PAVING if z == 1616 else STONE)))
            if z != 1616:
                face = 'north' if z == 1615 else 'south'
                plan.append((x, 69, z, sid('air'), sid('stone_brick_stairs[facing='+face+']')))
            else:
                assert block(x, 69, z) == sid('air')
    if all(block(x, y, z) == new for x, y, z, old, new in plan):
        return 0
    for x, y, z, old, new in plan:
        assert block(x, y, z) == old, (x, y, z, int(block(x, y, z)))
    for x, y, z, old, new in plan:
        A[z-oz, y-low, x-ox] = new
    return len(plan)


def _liuxiang_pool_span(b):
    """准底池尾折东处的南北横接。无闸签，拟作单跨木板桥，东西仍通明水。"""
    # 水在 z1623..1639 之内。承座各自后退，避开两格补岸范围。
    # 梁底在 y70，纵梁上搭面板，水上不落柱，不改动水陆分界。
    b.fill(3487,71,1618,3489,75,1645,'air')
    b.fill(3487,71,1623,3489,71,1639,'spruce_planks')
    for x in (3486,3490):
        b.fill(x,71,1622,x,71,1640,'stripped_spruce_log[axis=z]')
        b.fill(x,72,1622,x,72,1640,'dark_oak_fence')
        for z in (1622,1626,1631,1636,1640):
            b.set(x,72,z,'stripped_dark_oak_log')
            b.set(x,73,z,'dark_oak_slab')
    for z,d,face in ((1620,-1,'south'),(1642,1,'north')):
        b.fill(3486,67,z,3490,69,z+d,STONE)
        b.fill(3487,70,z+d,3489,70,z+d,'stone_brick_stairs[facing='+face+']')
        b.fill(3487,70,z,3489,70,z,'stripped_dark_oak_log[axis=z]')
        b.fill(3487,70,z-d,3489,70,z-d,'stripped_spruce_log[axis=x]')
        b.fill(3487,70,z-2*d,3489,70,z-2*d,'stripped_spruce_log[axis=x]')
        b.fill(3487,71,z-2*d,3489,71,z-2*d,'spruce_stairs[facing='+face+']')
        for x in (3486,3490):
            b.fill(x,70,z,x,70,z+d,'smooth_stone')
            b.set(x,71,z,SLAB)
            b.set(x,71,z-d,'dark_oak_fence')
    # 北头就岗，西边也可从低处上来。南头向平岸多退一级。
    b.fill(3487,69,1618,3489,69,1619,PAVING)
    b.fill(3486,68,1618,3489,68,1618,STONE)
    b.set(3486,69,1618,'stone_brick_stairs[facing=east]')
    # 撤去盖在原踏道上的两列平石。片区合成后由 finish_liuxiang_landing168 接实坡。
    b.fill(3488,70,1618,3489,70,1618,'air')
    b.fill(3487,69,1643,3489,69,1643,PAVING)
    b.fill(3487,67,1644,3489,68,1645,STONE)
    b.fill(3487,69,1644,3489,69,1644,'stone_brick_stairs[facing=north]')
    b.fill(3487,68,1645,3489,68,1646,PAVING)
    # 准底及书00005462只证夹口短接。纵梁通搭南北石座、梁间横枨为拟作。
    for x in (3486,3488,3490):
        b.fill(x,70,1620,x,70,1642,'stripped_dark_oak_log[axis=z]')


def _haiyue(g):
    """65 叠筑两圈圆台，四向出抱台，隔水与流香渚对景。"""
    b = g.b
    u,v = 998,599
    x,z = P(u,v)
    # 图91与卷570第123页。圆台、四向抱台的石砌外沿直接落水。
    # 为岸线逐行落样，避免底图较宽的陆地从石壁外露出成片草坡。
    for j in range(-101,102):
        k=abs(j)
        r=max(int(sqrt(80**2-k*k)) if k<=80 else -1,
              97 if k<=9 else 95 if k<=15 else 15 if k<=95 else 9 if k<=97 else -1)
        # 底图岛陆最远约100.5格。只在贴台的环带退水，四角仍沿原湖床下潜。
        limit=int(sqrt(101**2-k*k))
        if r<0:
            b.water(x-limit,z+j,x+limit,z+j)
        elif limit>r:
            b.water(x-limit,z+j,x-r-1,z+j)
            b.water(x+r+1,z+j,x+limit,z+j)
    for j in range(-80,81):
        r = int(sqrt(80*80-j*j))
        b.land(x-r,z+j,x+r,z+j)
        b.fill(x-r,68,z+j,x+r,70,z+j,STONE)
        b.fill(x-r,71,z+j,x+r,71,z+j,'polished_diorite')
        if abs(j)<=70:
            d = int(sqrt(70*70-j*j))
            b.fill(x-d,72,z+j,x+d,74,z+j,'polished_andesite')
            b.fill(x-d,75,z+j,x+d,75,z+j,'smooth_stone')
            # 上台抱砌露明的外皮。只改外缘，不在石台下方重造地形。
            for t in range(-d,d+1):
                if t*t+j*j<69**2:continue
                b.set(x+t,72,z+j,'polished_diorite')
                b.set(x+t,73,z+j,'smooth_quartz')
                b.set(x+t,74,z+j,'quartz_bricks')
                b.set(x+t,75,z+j,'smooth_quartz')
        for i in PAIR:
            for k in range(min(r+1,12)):
                a = x+i*(r-k)
                if hypot(a-x,j)>=78.9:
                    # 《昔日的夏宫》123 页所述白石砌护，水面上下分砌。
                    b.fill(a,61,z+j,a,65,z+j,'stone_bricks')
                    b.fill(a,66,z+j,a,69,z+j,'polished_diorite')
                    b.set(a,70,z+j,'smooth_quartz')
    _lake_balustrade(b,x,z,79,72)
    _lake_balustrade(b,x,z,69,76)
    for dx,dz,face in ((1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')):
        _lake_dock(b,x,z,dx,dz,face)
    _lake_wings(g,u,v)
    _liuxiang_pool_house(b)
    _lake_gardens(b,x,z)
    _lake_tower(b,x,z)
    g.visit('海岳开襟',u,v+6.25,75)
    g.visit('海岳开襟上层',998,601.25,97)
    # 卷0页221咸丰后期大桥。卷6页180木桥朱栏属光绪，未据此替换桥。
    g.ground(932,593,943,605)
    g.paving((937,v),(942,v),r=3)
    _liuxiang_quay(b,z)
    _haiyue_bridge(g,z)
    g.visit('流香渚',940,v)
    g.kiosk(945,680,13,6)
    g.piles(945,680,11,11)
    g.bends((940,680),(943.5,680),wet=False)
    _liuxiang_pool_span(b)
    g.bridge((950,513),(959,495),r=3,rise=3)
    g.ground(947.5,512.75,951,514.5)
    g.paving((947.5,513.5),(950,513.5),(950,513),r=2)
    # 第一版南桥头落在水里。斜桥端点向堤头收，铺短踏道衔接坡脚。
    g.bridge((1040,521),(1050,512),r=3,rise=3)
    g.bends((1040,521),(1038.5,522.5),(1038.5,524),r=2,wet=False)
    g.ground(1037,523,1040,526)
    g.paving((1038.5,526),(1038.5,524),r=2)


def _sy_inner_stage(b):
    """卷152页171、卷570页120同述殿内小戏台。西端横演、双口和帷幕为拟，不定上下场之别。"""
    # 尺度仍取一间，台脚加一级。中屏两侧各退两格给演员，后面借西山墙前的窄道相通。
    b.fill(3734,71,1695,3740,71,1705,'spruce_planks')
    b.fill(3741,71,1699,3741,71,1701,'spruce_stairs[facing=west]')
    b.fill(3734,72,1699,3734,75,1701,'red_terracotta')
    b.fill(3735,72,1699,3735,72,1701,'mangrove_planks')
    b.fill(3735,75,1699,3735,75,1701,'dark_oak_log[axis=z]')
    b.fill(3735,73,1700,3735,74,1700,'red_wool')
    b.fill(3734,76,1695,3740,76,1705,'spruce_slab[type=top]')
    b.fill(3735,76,1695,3735,76,1705,'dark_oak_log[axis=z]')
    b.fill(3740,76,1695,3740,76,1705,'warped_planks')
    b.fill(3740,76,1698,3740,76,1702,'dark_prismarine')
    for i in PAIR:
        z=1700+5*i
        face='north' if i<0 else 'south'
        b.fill(3734,72,z,3740,75,z,'red_wool')
        b.fill(3734,76,z,3740,76,z,'dark_oak_log[axis=x]')
        b.fill(3740,72,z,3740,76,z,WOOD)
        b.fill(3734,72,z-i,3734,75,z-i,'mangrove_planks')
        b.fill(3735,72,1700+i,3735,75,1700+i,'stripped_dark_oak_log')
        b.fill(3734,71,z-2*i,3734,71,z-3*i,'spruce_stairs[facing=east]')
        # 两侧帷布与背屏分搭。边梁交处立柱落在枕木上，屏口外端各托半楣。
        b.fill(3735,71,z,3735,71,z-i,'dark_oak_log[axis=z]')
        b.fill(3735,72,z,3735,75,z,WOOD)
        b.fill(3735,72,z-i,3735,75,z-i,'stripped_dark_oak_log')
        b.set(3736,75,z,'stripped_dark_oak_log[axis=x]')
        b.set(3739,75,z,'stripped_dark_oak_log[axis=x]')
        # 帷侧承托，靠屏一格沿用原半楣，留出旧线158的净高。
        b.set(3735,75,z-2*i,'dark_oak_stairs[half=top,facing='+face+']')
        b.set(3735,75,z-3*i,'dark_oak_slab[type=top]')
        # 连楣下留较低的开口，两盏小灯落在中屏以外。演区中央无柱。
        b.set(3736,76,z-2*i,'dark_oak_planks')
        b.set(3736,75,z-2*i,'lantern[hanging=true]')
        # 帷角退在前柱后，原台沿接窄木边。仍沿用一间范围，不动帷外横穿的殿梁。
        b.fill(3739,72,z-i,3739,75,z-i,'red_wool')
        b.fill(3740,72,z-i,3740,74,z-i,'spruce_fence')
        b.set(3740,75,z-i,'dark_oak_stairs[half=top,facing='+face+']')
        b.set(3740,75,z-2*i,'red_terracotta')
        b.set(3740,75,z-3*i,'dark_oak_stairs[half=top,facing='+face+']')
        b.set(3740,74,z-2*i,'mangrove_stairs[half=top,facing='+face+']')


def _sy_gate(g):
    """卷0图91。宫门两排柱位各五间。卷152页171至172临水台、前廊和两山折接。"""
    b=g.b
    x,z=P(1003,724.5)
    # 准底 X788、799、807、816、824、832，Y2258、2274。抹平胶片偏斜，略放明间。
    # 保留踏舟处与斋前院心，两侧廊在北檐下转入梢间，门前留出整段石台。
    g.entry(1003,724.5,45,d=17)
    for i in PAIR:
        face='west' if i>0 else 'east'
        # 图中门前两行线约隔五像素。前排透出廊柱，退进一架作槛窗。
        # 再现两梢的槛墙与格心，窗数、门扇开启方式、内枋高度均为拟。
        b.fill(x+i*15,70,z+8,x+i*21,73,z+8,'air')
        for c in (5,14):
            u=x+i*c
            for v in (z-3,z+3):
                b.set(u,70,v,'smooth_quartz')
                b.fill(u,71,v,u,73,v,'red_terracotta')
            for d in (-1,1):
                u1=u+d
                b.set(u1,73,z+3,'mangrove_stairs[half=top,facing='+('west' if d>0 else 'east')+']')
                b.set(u1,73,z-3,'dark_oak_stairs[half=top,facing='+('west' if d>0 else 'east')+']')
        for v in (z-3,z+3):
            b.fill(x+i*22,75,v,x,75,v,'stripped_mangrove_log[axis=x]')
            b.fill(x+i*22,74,v,x,74,v,'cyan_terracotta')
        # 次间与明间相通。中扇向内收拢，穿门后留出横向通路。
        for c in (5,14):
            u=x+c*i
            b.fill(u,70,z+1,u,73,z+2,'mangrove_planks')
            b.fill(u,71,z+1,u,72,z+1,'red_terracotta')
            b.set(u-i,71,z+2,'mangrove_trapdoor[open=true,facing='+face+']')
        for c in range(15,22):
            u=x+i*c
            b.set(u,70,z+3,'stone_bricks')
            b.set(u,71,z+3,'mangrove_planks')
            b.set(u,72,z+3,'pink_stained_glass_pane')
            b.set(u,73,z+3,'mangrove_fence')
            if c in (16,18,20):
                b.fill(u,72,z+3,u,73,z+3,'mangrove_planks')
        for d in (-1,1):
            # 两端翼墙内侧接檐，墙外不另开便门。
            u=x+22*i
            b.fill(u,70,z+3*d,u,73,z+3*d,'red_terracotta')
        for c in (9,18):
            b.set(x+c*i,74,z,'dark_oak_log[axis=z]')
            b.set(x+c*i,73,z,'lantern[hanging=true]')
            b.fill(x+c*i,75,z-2,x+c*i,75,z+2,'dark_oak_log[axis=z]')
        b.fill(x+i*13,69,z+4,x+i*21,69,z+7,'smooth_stone')
        b.fill(x+i*5,69,z-7,x+i*5,69,z+7,'stone_bricks')
        b.fill(x+i*14,69,z-7,x+i*14,69,z+7,'stone_bricks')
        b.fill(x+i*5,69,z-3,x+i*21,69,z-3,'stone_bricks')
        b.fill(x+i*5,69,z+3,x+i*21,69,z+3,'stone_bricks')
    # 原题额和题额索引在北向内柱线南侧。纵深加大后使明间的前架枋上提，
    # 岸上仍能看见旧额。文献只说檐下，入内几架无法从总图定出。
    b.fill(x-3,74,z+3,x+3,74,z+3,'air')
    b.fill(x-3,75,z+3,x+3,75,z+3,'dark_prismarine')
    b.fill(x-2,74,z-3,x+2,74,z-3,'blue_terracotta')
    b.plaque(x,74,z-2,'靜便趣')


def _siyong_hall(g):
    """思永斋工字殿。后殿临鱼池，南院留玉兰，宫门外踏道下水。"""
    b=g.b
    g.house(1003,708.75,23,13,3,style='study',roof='juan',base=2,h=7,inside=False)
    g.house(1003,705,35,15,5,tile='green',roof='juan',base=2,inside=False)
    g.house(1003,713,49,19,7,style='study',base=2,h=9,inside=False)
    x,z=P(1003,713)
    b.fill(x-2,70,z-27,x+2,70,z-8,'spruce_planks')
    b.fill(x-2,71,z-27,x+2,75,z-8,'air')
    b.fill(x-2,77,z+9,x+2,77,z+9,'blue_terracotta')
    b.plaque(x,77,z+10,'思永齋')
    # 中偏西设宝座，两端各作隔间，东为寝榻，西为内廷小戏台。
    b.fill(x-11,71,z-5,x-4,71,z-1,DARK)
    b.fill(x-11,72,z-5,x-4,75,z-5,'red_terracotta')
    b.fill(x-9,72,z-3,x-6,72,z-3,'dark_oak_stairs[facing=north]')
    b.fill(x-9,72,z-2,x-6,72,z-1,'yellow_carpet')
    b.fill(x+15,71,z-6,x+22,71,z-3,DARK)
    b.fill(x+16,72,z-6,x+21,72,z-4,'light_blue_carpet')
    b.fill(x+21,72,z-6,x+21,72,z-4,'smooth_sandstone_slab')
    # 寝殿东榻加床框，西戏台将后台与前缘分开，位置依然是推定。
    for k in (15,22):
        for j in (-6,-3):
            b.fill(x+k,72,z+j,x+k,75,z+j,'stripped_dark_oak_log')
        b.fill(x+k,76,z-6,x+k,76,z-3,'dark_oak_log[axis=z]')
        b.fill(x+k,73,z-5,x+k,74,z-4,'light_blue_stained_glass_pane')
    for j in (-6,-3):
        b.fill(x+16,76,z+j,x+21,76,z+j,'dark_oak_log[axis=x]')
    b.fill(x+16,76,z-5,x+21,76,z-4,'spruce_slab[type=top]')
    b.fill(x+17,71,z-2,x+19,71,z-2,'dark_oak_stairs[facing=north]')
    _sy_inner_stage(b)
    _sy_gate(g)
    x,z=P(1003,723)
    b.fill(x-16,61,z+5,x+16,67,z+22,STONE)
    b.fill(x-16,68,z+5,x+16,68,z+22,'smooth_stone')
    _sy_south_landing(b,x,z)


def _sy_south_landing(b,x,z):
    """静便趣门前泊岸。图91给中轴和门宽，卷152页171、172给临水平台和伸入水中的石阶。"""
    # 台面横过两山，端部略出柱线。延长原铺面，不抹掉宫门阶前的斜向甬路。
    for i in PAIR:
        a,c=sorted((x+i*17,x+i*23))
        b.fill(a,67,z+17,c,67,z+22,STONE)
        b.fill(a,68,z+17,c,68,z+22,'smooth_stone')
        b.fill(a,65,z+22,c,66,z+22,STONE)
        b.fill(x+i*7,67,z+22,x+i*23,67,z+22,'andesite')
    # 水随台前展宽，两边退向天然岸脚。东侧避开岸嘴，在最窄处搭入湖面，
    # 使旧分区止于 Z1769 的水口不再与斜岸隔一行草土。岸曲和踏步级数为推拟。
    for j,(lo,hi) in enumerate(((-22,22),(-23,23),(-24,22),(-24,21),
                                (-24,20),(-24,19),(-25,18))):
        b.water(x+lo,z+23+j,x+hi,z+23+j)
    b.water(x,z+30,x+17,z+33)
    for k in range(2):
        b.fill(x-6,61,z+23+k,x+6,67-k,z+23+k,STONE)
        b.fill(x-6,68-k,z+23+k,x+6,68-k,z+23+k,'stone_brick_stairs[facing=north]')
    # 保持上段十三格踏步。下层承台两头各宽出两格，临水最下一级半浸。
    b.fill(x-6,61,z+25,x+6,63,z+25,STONE)
    b.fill(x-8,64,z+25,x+8,64,z+27,STONE)
    b.fill(x-8,65,z+25,x+8,65,z+26,STONE)
    b.fill(x-8,66,z+25,x+8,66,z+25,'smooth_stone')
    b.fill(x-8,66,z+26,x+8,66,z+26,'stone_brick_stairs[facing=north]')
    b.fill(x-8,65,z+27,x+8,65,z+27,'stone_brick_stairs[facing=north,waterlogged=true]')


def _siyong_east(g):
    """卷0图91圆池以东的横长院。长屋接东台，出东壁再沿岸行。"""
    b=g.b
    b.land(3815,1598,3869,1658)
    for p,q in (((3816,1600),(3861,1600)),((3816,1600),(3816,1624)),
                ((3816,1632),(3816,1654)),((3816,1654),(3861,1654)),
                ((3861,1600),(3861,1622)),((3861,1634),(3861,1654))):
        wall(b,p[0],69,p[1],*q,height=5)
    # 画中北墙有小门。南墙缺口为接南边小院推定，两个院子不并作一池。
    def side(x,z,north):
        b.fill(x-1,69,z,x+1,72,z,'air')
        for i in PAIR:
            b.fill(x+2*i,69,z,x+2*i,72,z,WOOD)
            b.fill(x-2,73,z+i,x+2,73,z+i,'deepslate_tile_slab[type=top]')
        b.fill(x-2,73,z,x+2,73,z,'dark_oak_log[axis=x]')
        b.fill(x-3,74,z,x+3,74,z,'deepslate_tiles')
        b.fill(x-3,75,z,x+3,75,z,'deepslate_tile_slab')
        b.fill(x-1,68,z-3,x+1,68,z+3,PAVING)
        if north:
            b.fill(x-1,68,z,x+1,68,1616,PAVING)
    side(3844,1600,True)
    side(3834,1654,False)
    # 侧墙漏窗靠近西来步道。中间留空，借景到长屋西檐。
    for c in (1617,1637):
        b.fill(3816,70,c-3,3816,72,c+3,'air')
        for i in (-3,3):
            b.fill(3816,70,c+i,3816,72,c+i,'dark_oak_fence')
        for i in (-2,2):
            b.set(3816,72,c+i,'dark_oak_stairs[facing='+('north' if i<0 else 'south')+',half=top]')
    b.fill(3833,68,1650,3846,68,1652,'andesite')
    b.fill(3844,68,1615,3846,68,1651,'andesite')
    # 廊止于西檐。东向的三折台沿与北南两侧短栏供倚坐远望。
    # 图91三间短屋本已有东西穿行的明间，接廊从东檐起，避免重叠矮顶。
    g.walk((1016.75,695),(1019.75,695))
    b.fill(3796,69,1626,3796,69,1630,STONE)
    g.house(1022,695,39,17,5,style='garden',face='w',tile='gray',roof='xie',inside=False,base=2)
    _sy_east_steps(b)
    # 东壁小凸出仅作开敞门屋，不另取名。原栈道端部为行人留出横穿门屋的三格。
    g.dock(1031,695,9,21)
    for z in (1622,1634):
        wall(b,3861,69,z,3868,z,height=5)
    gallery(b,3860,69,1628,3869,1628,width=9)
    for a,face in ((3859,'east'),(3870,'west')):
        b.fill(a,69,1626,a,69,1630,'stone_brick_stairs[facing='+face+']')
    for i in PAIR:
        b.fill(3861,69,1628+i*5,3868,70,1628+i*5,'stone_bricks')
        b.fill(3861,71,1628+i*5,3868,72,1628+i*5,'white_terracotta')


def _xyt_ravine(b):
    """以小涧和峰丛落实‘叠石成峰’。用总装水面，涧底、垒岸及过涧石另砌。"""
    # 从北屋南口向东折，落入东石脚下的小潭，再折回西南。无外湖通水的假定。
    rows=((3813,3815),(3812,3816),(3811,3817),(3811,3818),
          (3810,3818),(3809,3817),(3808,3816),(3806,3815),
          (3805,3814),(3805,3812),(3804,3811),(3804,3810),
          (3805,3810),(3806,3811),(3808,3811),(3809,3814),
          (3810,3816),(3811,3818),(3813,3819),(3815,3818),(3816,3817))
    wet=set()
    for c,(l,r) in enumerate(rows,1680):
        b.water(l,c,r,c)
        b.fill(l,64,c,r,64,c,'andesite')
        wet.update((a,c) for a in range(l,r+1))
    bank={(a+i,c+j) for a,c in wet for i,j in ((0,-1),(0,1),(-1,0),(1,0))}-wet
    for a,c in sorted(bank):
        if (a in (3814,3815) and c==1679) or (a==3804 and c in (1692,1693)):
            continue
        rock=('tuff','stone','andesite','mossy_cobblestone')[(a+3*c)%4]
        b.fill(a,64,c,a,67,c,rock)
        b.set(a,68,c,'andesite' if (a+c)%5 else 'tuff')
    # 峰脚有收有放，向东屋和北屋的过道留空。石眼面西、面南交错。
    _court_ribs(b,((3804,1681,4,3,5),(3806,1682,3,3,6),
                   (3816,1690,4,4,6),(3817,1688,3,3,5),
                   (3803,1697,3,4,4),(3807,1699,4,4,6),
                   (3815,1702,3,2,3)))
    west=('  ####  ',' ###### ',' ##..## ','##...###','###..## ',
          ' #####  ','  ####  ','  #.##  ','  ###   ','  ++    ')
    east=(' ####  ',' ######','###..##','##...##','###.## ',' ####  ','   ##  ','   +   ')
    _pierced_stone(b,3805,1681,69,west)
    _pierced_stone(b,3817,1689,69,east,turn=True)
    _pierced_stone(b,3806,1699,69,east)
    b.fill(3804,71,1677,3805,72,1684,'air')
    # 梁东转入东屋的石胁架空，保留两格通道。
    b.fill(3813,69,1689,3813,72,1694,'air')
    b.fill(3814,69,1692,3815,72,1694,'air')
    b.fill(3814,71,1689,3819,72,1690,'air')
    b.fill(3806,71,1696,3807,72,1702,'air')
    for a,c in sorted(wet):
        if b.get(a,69,c):
            b.fill(a,67,c,a,68,c,'tuff')
    # 水面比院地低三格，石梁两面各有回岸磴。用水域约束落底，再以实石替换台阶脚。
    for j in range(3):
        for x,z,face in ((3802+j,1692,'west'),(3802+j,1693,'west'),
                         (3814,1678+j,'north'),(3815,1678+j,'north')):
            if (x,z) not in wet:
                b.water(x,z,x,z)
            b.fill(x,64,z,x,67-j,z,'andesite')
            b.set(x,68-j,z,'andesite_stairs[facing='+face+']')
    # 一道平石连涧两边，与东屋山面错开，转身可看石眼。石梁下保有水面。
    for a in (3803,3813):
        b.fill(a,65,1689,a,67,1691,'stone')
    b.fill(3803,68,1689,3813,68,1691,'polished_andesite')
    for c in (1689,1691):
        b.fill(3803,67,c,3813,67,c,'andesite')
    for a in (3804,3811):
        for c in (1689,1691):
            b.set(a,69,c,'polished_andesite_slab')


def _xyt_north_room(b):
    """图91北屋三间约22×9。卷152页172所绘上下两排窗试作两层，层高、楼梯与内分隔为拟。"""
    axes=(3798,3805,3813,3820)
    # 保留旧南北踏道、台面和穿行中线。硬山白壁直接收在两端，不另设二层外廊。
    b.fill(3798,69,1663,3820,69,1675,'smooth_stone')
    b.fill(3799,69,1664,3819,69,1674,'spruce_planks')
    for z,d in ((1662,'south'),(1676,'north')):
        b.fill(3806,69,z,3812,69,z,'stone_brick_stairs[facing='+d+']')
    b.fill(3799,75,1665,3819,75,1672,'spruce_planks')
    for a in (3798,3820):
        b.fill(a,70,1664,a,70,1673,STONE)
        b.fill(a,71,1664,a,81,1673,'white_terracotta')
    for z in (1664,1673):
        # 上下窗心与连续的深槛。明间下层留步口，扇向左右靠，东次间单留观瀑的一段。
        for y in (70,76):
            b.fill(3798,y+4,z,3820,y+4,z,'dark_oak_log[axis=x]')
            b.fill(3798,y+5,z,3820,y+5,z,'stripped_spruce_log[axis=x]')
            for a in axes:
                b.fill(a,y,z,a,y+4,z,WOOD)
                if y==70:
                    b.set(a,y,z,'smooth_stone')
            for l,r in zip(axes,axes[1:]):
                if y==70 and l==3805:
                    b.fill(l+1,73,z,r-1,73,z,'mangrove_fence')
                    for x,d in ((l+1,'west'),(r-1,'east')):
                        b.set(x,72,z,'dark_oak_stairs[half=top,facing='+d+']')
                    continue
                b.fill(l+1,y,z,r-1,y,z,DARK)
                for a in range(l+1,r):
                    if z==1673 and (l==3813 or (l==3805 and y==76)):
                        if a not in (l+1,r-1):
                            b.set(a,y+3,z,'mangrove_fence')
                            continue
                        b.fill(a,y+1,z,a,y+3,z,'mangrove_planks')
                        side='east' if a==l+1 else 'west'
                        b.fill(a,y+1,z-1,a,y+3,z-1,'spruce_trapdoor[open=true,facing='+side+']')
                    else:
                        b.fill(a,y+1,z,a,y+3,z,'mangrove_planks' if a==(l+r)//2 else 'white_stained_glass_pane')
                        if a!=(l+r)//2:
                            b.set(a,y+3,z,'mangrove_fence')
        # 明间与两侧柱缝的交接处只露椽枋，角柱外不另添柱列。
        e=z+(-1 if z==1664 else 1)
        b.fill(3798,81,e,3820,81,e,'dark_oak_log[axis=x]')
        for x in axes:
            b.set(x,80,e,'dark_oak_stairs[half=top,facing='+('south' if z==1664 else 'north')+']')
    for x in (3805,3813):
        for y in (74,80):
            b.fill(x,y,1665,x,y,1672,'dark_oak_log[axis=z]')
    # 图91只定三间。张绘的腰带在正面连续，东次间收扇、明间收薄窗槛俯看涧口为拟。
    # 槛板仅占内缘，仍高一格。窗西扇折贴柱边，西南斜看时不遮水口。
    for a in (*range(3807,3812),*range(3815,3819)):
        b.set(a,76,1673,'dark_oak_trapdoor[facing=south,open=true]')
    # 张绘东窗、明间两边尚见白格。侧扇保留一条亮心，正中仍作净口。
    for a in (3806,3812,3819):
        b.fill(a,77,1673,a,78,1673,'white_stained_glass_pane')
    b.fill(3819,71,1673,3819,72,1673,'white_stained_glass_pane')
    for y in (70,76):
        b.fill(3814,y+1,1673,3814,y+2,1673,'spruce_trapdoor[facing=east,open=true]')
        b.set(3814,y+3,1673,'mangrove_stairs[half=top,facing=west]')
        b.fill(3814,y+1,1672,3814,y+3,1672,'air')
    # 窗下腰带贴面，明间门上与山墙不出整格。下层檐步仍可顺台缘横过。
    for l,r in zip(axes,axes[1:]):
        b.fill(l+1,75,1674,r-1,75,1674,'dark_oak_trapdoor[facing=south,open=true]')
        for a,face in ((l+1,'west'),(r-1,'east')):
            b.set(a,74,1674,'dark_oak_stairs[half=top,facing='+face+']')
    for x in axes:
        b.set(x,75,1674,'dark_oak_log[axis=z]')
        b.set(x,74,1674,'mangrove_stairs[half=top,facing=north]')
    # 西次间内双格木梯，六步由南向北。顶端贴北壁转东，梯口以短槛护住。
    b.fill(3800,75,1666,3801,75,1670,'air')
    for j in range(6):
        z=1671-j
        if j:
            b.fill(3800,70,z,3801,69+j,z,'spruce_planks')
        b.fill(3800,70+j,z,3801,70+j,z,'dark_oak_stairs[facing=north]')
    for a in (3799,3802):
        # 梯顶为北墙夹道。东栏自第二步起，最上一磴与北墙前一格都能转入楼板。
        start=1667 if a==3802 else 1666
        b.fill(a,76,start,a,76,1671,'dark_oak_fence')
        for z in (start,1671):
            b.set(a,76,z,'stripped_dark_oak_log')
    b.fill(3800,76,1671,3801,76,1671,'dark_oak_fence')
    # 内柱间用短隔扇把西梯与明间分开。在东次间留南北走道，南窗前留出一人可站的位置。
    for y in (70,76):
        for a in (3805,3813):
            for z in (1666,1672):
                b.fill(a,y,z,a,y+3,z,'stripped_dark_oak_log')
            if y==70:
                b.fill(a,y,1667,a,y+1,1667,DARK)
                b.fill(a,y+2,1667,a,y+3,1667,'light_gray_stained_glass_pane')
            b.set(a,y+3,1671,'dark_oak_stairs[half=top,facing=south]')
            b.set(a,y+3,1668,'dark_oak_stairs[half=top,facing=north]')
        b.fill(3816,y,1667,3818,y,1667,'spruce_stairs[facing=north]')
        b.set(3816,y,1669,'dark_oak_stairs[half=top,facing=west]')
        b.set(3817,y,1669,'dark_oak_slab[type=top]')
        b.set(3818,y,1669,'dark_oak_stairs[half=top,facing=east]')
        for x,z in ((3805,1669),(3813,1670)):
            b.set(x,y+3,z,'lantern[hanging=true]')
    # 画中见直收的白山墙及一道正脊。檩、瓜柱均从各自梁架升起。
    for d in range(6):
        h=82+(0,0,1,1,2,3)[d]
        for z,direction in ((1663+d,'south'),(1674-d,'north')):
            if h>82:
                for a in (3798,3820):
                    b.fill(a,82,z,a,h-1,z,'white_terracotta')
            b.fill(3798,h,z,3820,h,z,'deepslate_tiles')
            if d in (1,3):
                b.fill(3798,h+1,z,3820,h+1,z,'deepslate_tile_slab')
            for a in (3798,3820):
                b.set(a,h,z,'polished_deepslate')
                b.set(a,h+1,z,'polished_deepslate_stairs[facing='+direction+']' if d<5 else 'polished_deepslate')
            if d in (2,4,5):
                b.fill(3799,h-1,z,3819,h-1,z,'spruce_log[axis=x]')
                if h>83:
                    for x in (3805,3813):
                        b.fill(x,82,z,x,h-2,z,'stripped_spruce_log')
    b.fill(3799,86,1668,3819,86,1669,'polished_deepslate_slab')


def _xyt_west_joints(b):
    """展2、图91。北横屋西端与邻屋相接，廊内仍沿水庭转折。"""
    # 水庭东三间南山至后院横界的一笔。借旧柱和台沿作廊背，长短随现廊。
    # 地盘只定分界。石脚、粉壁和梁下收口为推拟，原转角两根廊柱及梁头不动。
    for z in range(1640,1654):
        if z in (1644,1650):
            continue
        if z>=1652:
            b.set(3799,69,z,STONE)
        b.set(3799,70,z,'smooth_stone')
        b.fill(3799,71,z,3799,72,z,'white_terracotta')
        if z<1652:
            b.set(3799,73,z,'dark_oak_log[axis=z]')
        elif z<1653:
            b.set(3799,73,z,'deepslate_tiles')
            b.set(3799,74,z,'deepslate_tile_slab')
    # 北三间西南柱与西屋北山之间约三格，沿原台明向西收一格。
    for x,z in ((3798,1674),(3798,1675),(3798,1676),(3797,1676)):
        b.fill(x,70,z,x,72,z,'white_terracotta')
        b.set(x,73,z,'deepslate_tiles')
        if z!=1674:
            b.set(x,74,z,'deepslate_tile_slab')
    # 旧廊与西屋的台面均高出庭地一格，沿墙外侧收散水，不另穿门。
    b.set(3798,69,1653,'smooth_stone')
    b.set(3797,69,1654,'stone_brick_stairs[facing=north]')
    for z in range(1655,1676):
        b.set(3797,68,z,PAVING if z in (1655,1663,1674) else 'andesite')
    for z in (1673,1674,1675):
        b.set(3796,69,z,'stone_brick_stairs[facing=west]')


def _xyt_back_court(b):
    """《长春园全图准底》北三间屋后两直界，横墙偏西有向院内的凸记。"""
    # 横墙向东续接水榭院旧墙。两边到北三间的角柱止，不覆盖台明及上层。
    # 东北角沿用原横路通东院，留三格转身，不再竖第二座门楼。
    for x in range(3798,3816):
        if 3805<=x<=3809:
            continue
        b.set(x,69,1654,STONE)
        b.fill(x,70,1654,x,72,1654,'white_terracotta')
        b.set(x,73,1654,'deepslate_tiles')
        b.set(x,74,1654,'deepslate_tile_slab')
        # 东向横路在披下净高四格，南披可接至水榭院墙。
        for dz in PAIR:
            b.set(x,73,1654+dz,'deepslate_tile_slab')
    for x,start in ((3798,1655),(3820,1658)):
        for z in range(start,1664):
            if z<1663:
                b.set(x,69,z,STONE)
            b.fill(x,70,z,x,72,z,'white_terracotta')
            b.set(x,73,z,'deepslate_tiles')
            b.set(x,74,z,'deepslate_tile_slab')
            for dx in PAIR:
                b.set(x+dx,73,z,'deepslate_tile_slab')
    # 北墙小门距西墙九格。门向南收一层，坡瓦、抱框及两边门枕取邻院素式。
    for s in PAIR:
        x=3807+2*s
        b.fill(x,69,1654,x,69,1655,'smooth_stone')
        b.fill(x,70,1654,x,72,1654,'stripped_dark_oak_log')
        b.fill(x,70,1655,x,72,1655,WOOD)
        b.set(x,69,1656,'stone_brick_stairs[facing=north]')
        b.fill(x,73,1653,x,73,1656,'dark_oak_log[axis=z]')
        face='west' if s<0 else 'east'
        b.fill(x-s,72,1654,x-s,72,1655,'dark_oak_stairs[half=top,facing='+face+']')
        b.set(x,72,1656,'mangrove_stairs[half=top,facing=north]')
    for z in (1654,1655):
        b.fill(3804,73,z,3810,73,z,'dark_oak_log[axis=x]')
        b.fill(3804,74,z,3810,74,z,'deepslate_tiles')
    for z,facing in ((1653,'south'),(1656,'north')):
        b.fill(3804,74,z,3810,74,z,'deepslate_tile_stairs[facing='+facing+']')
    b.fill(3804,75,1654,3810,75,1654,'deepslate_tile_slab')
    # 北邻屋东梢原有两格通口。台下补一踏，石路向西错到门下，进院再就明间。
    b.fill(3809,69,1641,3810,69,1641,'stone_brick_stairs[facing=north]')
    for l,n,r,t in ((3809,1642,3810,1649),(3806,1648,3808,1649),
                    (3806,1650,3808,1657),(3808,1661,3810,1661),
                    (3817,1656,3823,1657)):
        b.fill(l,68,n,r,68,t,'andesite')
    b.fill(3806,68,1653,3808,68,1656,PAVING)
    # 东墙收住原横过道，内外各退一步，铺面绕墙头相接。
    b.fill(3819,68,1658,3821,68,1660,'grass_block')
    _xyt_east_strip(b)


def _xyt_back_returns191(b):
    """展2北墙凸记、西垣抵屋和西南小折。短木与收级推拟，墙外旧踏另通水庭。"""
    # 北口门罩两端的半瓦低于外坡瓦。前后托板接到枋尾，只在内凸的一面对柱。
    for x in (3804,3810):
        for z in (1653,1656):
            b.set(x,73,z,'dark_oak_slab[type=top]')

    # 西北折角。接水庭东廊原斜檐下的两根断头，墙外一列石踏保留。
    b.set(3799,74,1652,'deepslate_tiles')
    b.set(3799,74,1653,'deepslate_tile_stairs[facing=north]')
    b.set(3798,73,1653,'deepslate_tiles')
    b.set(3798,74,1653,'dark_oak_log[axis=z]')
    b.set(3797,74,1654,'dark_oak_log[axis=x]')
    b.set(3798,74,1654,'deepslate_tile_stairs[facing=north]')
    b.set(3797,68,1654,'smooth_stone')
    b.fill(3800,68,1655,3804,68,1655,'smooth_stone')

    # 北三间西山外的小路终在西屋北山。贴山接瓦，踏道转向西屋，不穿短墙。
    b.fill(3797,74,1676,3798,74,1676,'spruce_log[axis=x]')
    b.set(3798,74,1675,'deepslate_tile_stairs[facing=south]')
    b.fill(3796,68,1672,3796,68,1675,'andesite')
    b.set(3796,69,1672,'smooth_stone_slab')

    # 前后阶各七列。北阶西肩有横过的旧步线，只在东肩退半级。
    b.set(3813,68,1662,'smooth_stone')
    for x,z in ((3813,1662),(3805,1676),(3813,1676)):
        b.set(x,69,z,'smooth_stone_slab')


def _xyt_north_returns182(b):
    """展2东小院。北墙内凸，左右界抵三间横屋。门与横过道从旧，收头及铺石推拟。"""
    # 水庭廊背与横墙交接处原被北披削低。门罩前后托檐，沿用三格净口。
    b.set(3799,73,1653,'deepslate_tiles')
    b.set(3799,74,1653,'deepslate_tile_slab')
    for z in (1653,1656):
        b.fill(3806,73,z,3808,73,z,'dark_oak_slab[type=top]')
    # 东墙头过枋原止在两端瓦边。让枋头各入墙一格，落在石垫上，不拓口。
    for z in (1654,1658):
        b.set(3820,72,z,'smooth_stone')
        b.set(3820,73,z,'dark_oak_log[axis=z]')
    for x in (3798,3820):
        b.set(x,69,1662,'smooth_stone')
    # 北屋西山墙根转到北阶。阶宽不变，门枕脚下落石，院中留土。
    b.fill(3799,68,1655,3799,68,1662,'andesite')
    b.fill(3799,68,1662,3805,68,1662,'smooth_stone')
    for x in (3806,3807,3811,3812):
        b.set(x,68,1662,'andesite')
    for x in (3805,3809):
        b.fill(x,68,1653,x,68,1656,'smooth_stone')
    # 接北门后的短路。贴墙一线作散水，中间留草，两端接既有门坪。
    for a,c in ((3809,3816),(3824,3832),(3836,3838)):
        b.fill(a,68,1657,c,68,1657,'andesite')
    b.fill(3837,68,1658,3838,68,1658,'andesite')
    for a,c in ((3810,3816),(3824,3832)):
        b.fill(a,68,1655,c,68,1655,'smooth_stone')
    b.set(3812,68,1656,'andesite')


def _xyt_east_strip(b):
    """展2、图91和书00005462均见东屋背面另一道单墙。两端短格暂按过道收口。"""
    # 北小院东界原在东北角断三格。顺墙头过枋，不将去水榭的路另截掉。
    b.fill(3820,73,1655,3820,73,1657,'dark_oak_log[axis=z]')
    b.fill(3820,74,1655,3820,74,1657,'deepslate_tile_slab')
    for side in PAIR:
        x=3820+side
        b.fill(x,73,1655,x,73,1657,'deepslate_tile_slab')
        b.set(3820,72,1656+side,'dark_oak_stairs[half=top,facing='+('north' if side<0 else 'south')+']')
    b.fill(3817,68,1655,3823,68,1655,'andesite')
    b.fill(3820,68,1655,3820,68,1657,PAVING)

    # 北三间东南柱下接一折。东屋后原墙压在台明上，退至夹道以东。
    for p,q in (((3820,1675),(3835,1675)),((3824,1675),(3824,1683)),
                ((3840,1675),(3840,1705)),((3833,1705),(3835,1705))):
        wall(b,p[0],69,p[1],*q,height=5)
    b.fill(3820,70,1674,3820,72,1674,'white_terracotta')
    b.set(3820,73,1674,'deepslate_tiles')
    for x,z in ((3820,1675),(3824,1683)):
        b.set(x,69,z,'smooth_stone')
    # 夹道两端分别有短重笔。借原三格石路推素口，不做门楼或额题。
    for z in (1675,1705):
        for side in PAIR:
            x=3837+side*2
            b.set(x,69,z,'smooth_stone')
            b.fill(x,70,z,x,72,z,'stripped_dark_oak_log')
            b.fill(x,73,z-1,x,73,z+1,'dark_oak_log[axis=z]')
            b.set(x-side,72,z,'dark_oak_stairs[half=top,facing='+('west' if side<0 else 'east')+']')
            b.fill(3835,74,z+side,3839,74,z+side,'deepslate_tile_slab')
        b.fill(3836,73,z,3838,73,z,'dark_oak_log[axis=x]')
        b.fill(3835,74,z,3839,74,z,'deepslate_tiles')
        b.fill(3835,75,z,3839,75,z,'polished_deepslate_slab')
        b.fill(3836,68,z,3838,68,z,PAVING)
    # 北屋明间北阶落地收齐。后阶落到石路，原五列踏跺及东屋座榻不动。
    b.fill(3806,68,1661,3812,68,1661,'andesite')
    b.fill(3835,68,1691,3835,68,1695,'smooth_stone')
    b.fill(3836,68,1692,3838,68,1694,PAVING)


def _xyt_lane_ends188(b):
    """展2东纵线北出横段。收短墙头，止于门外，夹道中部不横断。"""
    # 图91同底。短笔只按两格墙、一格出檐推拟，不沿坡延至水榭院。
    b.fill(3840,69,1673,3840,69,1674,STONE)
    b.fill(3840,70,1673,3840,72,1674,'white_terracotta')
    b.fill(3840,73,1673,3840,73,1674,'deepslate_tiles')
    b.fill(3840,74,1673,3840,74,1674,'deepslate_tile_slab')
    b.fill(3841,73,1673,3841,73,1674,'deepslate_tile_slab')
    b.set(3839,73,1673,'deepslate_tile_slab')
    b.set(3840,73,1672,'deepslate_tile_slab')

    # 两处旧口保留净宽及原脚面。两端短木间嵌半板托披瓦。门枕和墙根只换铺底。
    for z in (1675,1705):
        for side in PAIR:
            b.fill(3836,73,z+side,3838,73,z+side,'dark_oak_slab[type=top]')
            x=3837+side*2
            b.fill(x,68,z-1,x,68,z+1,'smooth_stone')
        b.fill(3833,68,z,3834,68,z,'stone_bricks')
    b.fill(3840,68,1673,3840,68,1675,'stone_bricks')
    b.set(3840,68,1705,'stone_bricks')

    # 顺东屋台明收一列散水，后阶五列不动。两肩各出半级，南山与折墙间仍留原缝。
    b.fill(3834,68,1683,3834,68,1703,'smooth_stone')
    for z in (1690,1696):
        b.set(3834,69,z,'smooth_stone_slab')
        b.set(3835,68,z,'smooth_stone')
    b.fill(3833,68,1704,3834,68,1704,'smooth_stone')


def _xiaoyoutian(g):
    """卷4图2-2B-1第72号，卷0图91东南小院。短屋围合，山涧留在庭中。"""
    b=g.b
    b.land(3788,1655,3840,1716)
    # 工字殿后殿与东廊有一级错台。只在东山墙北段的两柱之间留门，原窗、廊柱不动。
    b.fill(3773,71,1665,3774,73,1666,'air')
    b.fill(3773,71,1664,3773,73,1664,'stripped_dark_oak_log')
    b.fill(3773,74,1664,3773,74,1667,'dark_oak_log[axis=z]')
    b.fill(3774,70,1665,3774,70,1666,'stone_brick_stairs[facing=west]')
    b.set(3776,73,1666,'lantern[hanging=true]')
    # 从思永斋东廊入西屋，北屋后留横过道接东院南墙。南端低廊朝北看山。
    gallery(b,3784,69,1672,3793,1672)
    gallery(b,3793,69,1672,3793,1678)
    gallery(b,3793,69,1693,3793,1708)
    gallery(b,3793,69,1708,3827,1708)
    gallery(b,3827,69,1702,3827,1708)
    # 南院东墙折进，通小院的洞门在东配屋以东，门内的南廊可从两面登。
    _sy_east_yard(b)
    for p,q in (((3768,1736),(3778,1736)),((3794,1711),(3828,1711)),
                ((3833,1705),(3833,1707)),((3833,1707),(3828,1711))):
        wall(b,p[0],69,p[1],*q,height=5)
    # 洞门与折墙错开。灰路以有把握的墙口为界，不把南院做成第二片水面。
    g.moon(1015.5,715.75)
    for l,n,r,t in ((3805,1712,3807,1726),(3787,1721,3807,1723),
                    (3805,1658,3836,1660),(3808,1658,3810,1662),
                    (3833,1657,3835,1660),(3798,1676,3823,1678),
                    (3821,1676,3823,1683),(3800,1677,3801,1705),
                    (3800,1704,3824,1705),(3820,1697,3821,1705),
                    (3812,1690,3813,1693),(3813,1693,3819,1694),
                    (3798,1684,3801,1686),(3799,1689,3803,1691)):
        b.fill(l,68,n,r,68,t,'andesite')
    for c,f in ((1711,'north'),(1705,'south')):
        b.fill(3805,69,c,3807,69,c,'stone_brick_stairs[facing='+f+']')
    for a in (3800,3820):
        b.fill(a-1,69,1705,a+1,69,1705,'stone_brick_stairs[facing=south]')
    # 西屋横联工字殿东廊，保留中央穿行。东屋内沿窗置坐榻，北屋中间出入。
    hall(b,3793,69,1685,17,9,3,roof='juan',style='study',facing='e',
         base=1,h=6,overhang=1,interior=False)
    _xyt_north_room(b)
    hall(b,3827,69,1693,19,11,3,roof='juan',style='garden',facing='w',
         base=1,h=7,overhang=2,interior=False)
    # 过廊从西屋南北山墙进出，门边木框承接上槛。
    for c in (1677,1693):
        b.fill(3792,70,c,3794,73,c,'air')
        for a in (3791,3795):
            b.fill(a,70,c,a,73,c,'stripped_dark_oak_log')
        b.fill(3791,74,c,3795,74,c,'dark_oak_log[axis=x]')
    b.fill(3786,69,1684,3788,69,1686,'smooth_stone')
    for c in (1688,1698):
        b.fill(3828,70,c-1,3830,70,c+1,'spruce_planks')
        b.fill(3828,71,c-1,3829,71,c+1,'light_gray_carpet')
        b.fill(3830,71,c-1,3830,71,c+1,'spruce_slab')
        b.set(3826,70,c,'dark_oak_slab[type=top]')
    b.fill(3791,70,1679,3791,71,1681,'bookshelf')
    b.fill(3795,70,1689,3795,70,1691,'spruce_slab')
    _xyt_ravine(b)
    # 另留小院外东侧一线通往桥头，保留东屋后门。
    for a,c in _trace(3837,1659,3837,1715):
        b.fill(a-1,68,c,a+1,68,c,'andesite')
    for a,c in _trace(3837,1715,3825,1744):
        b.fill(a-1,68,c-1,a+1,68,c+1,'andesite')


def _sy_chambers(b):
    """工字殿。卷6页97的条案宝鼎，卷152页171的寝居、戏台和两套藏品。"""
    # 以两道隔断界定东寝、西戏，立扇留中口，前廊不再被通顶书架截断。
    x=3756
    for i in PAIR:
        a=x+13*i
        for u,v in ((1694,1697),(1703,1705)):
            b.fill(a,71,u,a,72,v,'dark_oak_planks')
            b.fill(a,73,u,a,75,v,'light_gray_stained_glass_pane')
            for z in (u,v):
                b.fill(a,71,z,a,76,z,'stripped_dark_oak_log')
        b.fill(a,76,1694,a,76,1705,'dark_oak_log[axis=z]')
        b.fill(a,77,1694,a,77,1705,'spruce_fence')
        b.fill(a,76,1699,a,76,1701,'warped_planks')
        # 次间走口两侧仅留边罩，按殿内小戏台的朝向留出横向观演视线。
        for z in (1698,1702):
            b.set(a,75,z,'dark_oak_stairs[half=top,facing='+('north' if z==1698 else 'south')+']')
    # 宝座前踏、中屏及折边。东侧寝榻前留空，南窗下另搁书函。
    b.fill(3747,71,1700,3749,71,1700,'dark_oak_stairs[facing=north]')
    for a in (3745,3749,3752):
        b.fill(a,72,1695,a,75,1695,'stripped_dark_oak_log')
    b.fill(3745,76,1695,3752,76,1695,'dark_oak_log[axis=x]')
    for a in (3745,3752):
        b.fill(a,72,1696,a,74,1696,'mangrove_planks')
        b.set(a,75,1696,'dark_oak_slab')
        b.set(a,72,1697,'dark_oak_fence')
    # 卷152页171两套藏品、卷6页247刻版与印纸。铜版图按卷200页4至23的横幅纸本示意。
    # 两平匣分列，插板隔开，暗榫与装色均属推拟。展页不写伪字，也不用墙上刻石代帖。
    b.fill(3761,71,1694,3767,71,1694,DARK)
    b.fill(3761,72,1694,3767,72,1694,'spruce_slab[type=top]')
    for a in (3761,3764,3767):
        b.fill(a,72,1694,a,74,1694,'stripped_dark_oak_log')
    for a,lid in ((3762,'warped_slab'),(3765,'mangrove_slab')):
        b.fill(a,73,1694,a+1,73,1694,'smooth_sandstone_slab')
        b.fill(a,74,1694,a+1,74,1694,lid+'[type=top]')
        b.fill(a,71,1694,a+1,71,1694,'spruce_planks')
    b.fill(3761,75,1694,3767,75,1694,'dark_oak_slab')
    # 纸面五格对三格，细折居中，案边少许压色。陈设放大以便近看，不等同于原件实寸。
    b.fill(3761,71,1696,3767,71,1698,'dark_oak_slab[type=top]')
    for a in (3761,3767):
        for z in (1696,1698):
            b.set(a,71,z,'stripped_dark_oak_log')
    b.fill(3762,72,1696,3766,72,1698,'white_carpet')
    b.fill(3764,72,1696,3764,72,1698,'light_gray_carpet')
    b.set(3761,72,1696,'black_carpet')
    b.set(3767,72,1696,'brown_carpet')
    b.fill(3771,71,1705,3776,71,1705,'spruce_planks')
    b.fill(3772,72,1705,3774,72,1705,'dark_oak_slab')
    # 后殿东柱间为入东廊的过道。西次间围柱安沿窗坐具，北檐留观池视线。
    for a in (3745,3767):
        b.fill(a,71,1662,a,71,1662,'spruce_planks')
        b.fill(a,72,1662,a,74,1662,'dark_oak_fence')
        b.fill(a,75,1662,a,75,1671,'dark_oak_log[axis=z]')
        b.fill(a,71,1670,a,74,1671,'spruce_planks')
        b.fill(a,73,1670,a,74,1671,'dark_oak_fence')
    b.fill(3741,71,1664,3743,71,1669,'air')
    b.fill(3740,71,1663,3743,71,1670,'spruce_planks')
    b.fill(3741,72,1664,3743,72,1669,'light_gray_carpet')
    b.fill(3740,72,1664,3740,72,1669,'dark_oak_slab')
    b.fill(3744,71,1666,3744,71,1668,'spruce_stairs[facing=west]')
    # 撤下误穿入堂的廊顶后，两端只收半扇，步口仍可平穿。灯借本殿上梁，不用廊柱。
    for a in (3745,3767):
        b.fill(a,76,1662,a,76,1671,'dark_oak_fence')
        for z,d in ((1663,'north'),(1669,'south')):
            b.set(a,71,z,DARK)
            b.fill(a,72,z,a,73,z,'light_gray_stained_glass_pane')
            b.set(a,74,z,'dark_oak_stairs[half=top,facing='+d+']')
            b.set(a,74,z+(1 if d=='north' else -1),'spruce_stairs[half=top,facing='+d+']')
    for a in (3752,3760):
        for z in (1663,1669):
            b.set(a,76,z,'lantern[hanging=true]')
    # 后殿北窗。卷6页97记百宝镶嵌条案和青铜宝鼎。深木框内只取色点暗示嵌件，
    # 不为器物杜撰纹样。两端见足，案下透空，保持旧鼎的腹与耳在原站位的视轴上。
    for a in (3747,3751):
        b.set(a,71,1662,'stripped_dark_oak_log')
        b.set(a,72,1662,'dark_oak_planks')
    b.set(3748,72,1662,'waxed_oxidized_cut_copper_slab[type=top]')
    b.set(3749,72,1662,'dark_oak_slab[type=top]')
    b.set(3750,72,1662,'smooth_sandstone_slab[type=top]')
    b.set(3749,73,1662,'waxed_weathered_cut_copper')
    for a,d in ((3748,'east'),(3750,'west')):
        b.set(a,73,1662,'waxed_weathered_cut_copper_stairs[facing='+d+']')
        b.set(a,74,1662,'waxed_weathered_cut_copper_slab')
    # 卷152页173图1、卷571页144同一出土砖。取团花、边中、四角三层关系作地面方心。
    # 七格宽是放大的纹样，不是砖的尺寸。窗下坐板缩至一隅，穿行净宽不变。
    for i in PAIR:
        a=x+i*4
        b.fill(a-3,70,1678,a+3,70,1684,'smooth_quartz')
        b.set(a,70,1681,'blue_glazed_terracotta')
        for j in PAIR:
            b.set(a+j,70,1681,'blue_terracotta')
            b.set(a,70,1681+j,'blue_terracotta')
            b.set(a+3*j,70,1681,'light_blue_terracotta')
            b.set(a,70,1681+3*j,'light_blue_terracotta')
            for k in PAIR:
                b.set(a+3*j,70,1681+3*k,'blue_terracotta')
                b.set(a+j,70,1681+k,'light_blue_glazed_terracotta')
    # 图91的穿堂四线约 X798、805、813、820。拢齐前后两殿相向的柱脚。
    # 不挪砖样与中路，旧砖外另以木地板收边，紧靠山窗留窄坐板。
    for i in PAIR:
        col=x+11*i
        inner=x+4*i
        b.fill(col-i,71,1680,col-i,71,1684,'spruce_slab')
        for z in (1680,1684):
            b.set(col-i,71,z,'dark_oak_planks')
        # 两扇低槛窗向两夹院取光。图有间架，扇数、槛高和横披做法为推拟。
        for z in (1679,1682,1685):
            b.fill(col,71,z,col,75,z,'stripped_dark_oak_log')
        for z in (1680,1681,1683,1684):
            b.set(col,71,z,DARK)
            b.fill(col,72,z,col,74,z,'white_stained_glass_pane')
            b.set(col,75,z,'dark_oak_fence')
        b.fill(col,76,1679,col,76,1685,'dark_oak_log[axis=z]')
        for u in (col,inner):
            b.fill(u,76,1677,u,76,1689,'dark_oak_log[axis=z]')
        for z in (1677,1686):
            b.fill(inner,71,z,inner,75,z,WOOD)
            b.set(inner,71,z,'smooth_stone')
            b.set(inner-i,74,z,'dark_oak_stairs[half=top,facing='+('east' if i>0 else 'west')+']')
        for z in (1679,1684):
            b.set(inner,75,z,'lantern[hanging=true]')
        # 穿堂与两殿的阶口相遇处为平接，不留埋半截的独立台阶。
        for z in (1677,1689):
            b.fill(x+3*i,70,z,x+4*i,70,z,'spruce_planks')



def _sy_join_north(b):
    """图91。池北五楹向南以当中三格接迎步廊。沿用旧楼标高、额和楼梯。"""
    axes=(3739,3745,3752,3760,3767,3773)
    # 只重排与楼身交叠的直廊下架。贴楼一列并入楼南檐柱，池侧柱对楼柱，
    # 不让两排六格通用廊柱插进楼前廊，也不在上下明间的望池中线上立柱。
    b.fill(3738,71,1587,3774,74,1587,'air')
    b.fill(3738,70,1589,3774,74,1593,'air')
    b.fill(3738,69,1590,3774,69,1593,STONE)
    b.fill(3738,69,1590,3774,69,1592,PAVING)
    # 北高南低。宽三间的楼前台在原台明以内收阶，廊心三格横贯，两端接旧折廊。
    b.fill(3738,70,1589,3774,70,1589,'smooth_stone')
    for l,r in zip(axes[1:4],axes[2:5]):
        b.fill(l+1,70,1589,r-1,70,1589,'stone_brick_stairs[facing=north]')
        b.fill(l+1,70,1586,r-1,70,1588,'dark_oak_planks')
    b.fill(3753,69,1594,3759,69,1594,'stone_brick_stairs[facing=north]')
    b.fill(3753,68,1595,3759,68,1596,PAVING)
    for z in (1587,1593):
        b.fill(3738,74,z,3774,74,z,'dark_oak_log[axis=x]')
    for x in axes:
        b.fill(x,74,1589,x,74,1593,'dark_oak_log[axis=z]')
        b.set(x,70,1593,'smooth_stone')
        b.fill(x,71,1593,x,72,1593,WOOD)
        b.set(x,73,1593,'dark_prismarine')
        for i in PAIR:
            b.set(x+i,73,1593,'dark_oak_stairs[half=top,facing='+('west' if i>0 else 'east')+']')
        b.set(x,73,1592,'spruce_stairs[half=top,facing=south]')
        if x in axes[1:5]:
            b.set(x,73,1589,'dark_oak_stairs[half=top,facing=north]')
        else:
            b.set(x,73,1590,'lantern[hanging=true]')
    for x in (3745,3767):
        b.set(x,73,1590,'lantern[hanging=true]')
    # 两次间下有短楣，白石栏沿池侧。正中向池岸敞开。
    for l,r in ((3745,3752),(3760,3767)):
        b.fill(l+1,73,1593,r-1,73,1593,'dark_oak_slab[type=top]')
        for x in (l+1,r-1):
            b.set(x,73,1593,'dark_oak_stairs[half=top,facing='+('west' if x==l+1 else 'east')+']')


def _sy_water_court(b):
    """卷6页97水庭白石雕栏。从北楼循两侧接南台明，望柱、栏板据廊柱推拟。"""
    def panel(x,z,post=False):
        if b.get(x,70,z) not in (None,'air'):
            return
        b.set(x,70,z,'quartz_pillar' if post else 'quartz_slab[type=top]')
        b.set(x,71,z,'chiseled_quartz_block' if post else 'quartz_slab')
    for i in PAIR:
        # 横廊北侧按楼身分间，正中让出七格。只在相邻木柱之间嵌栏。
        for a,c in ((4,11),(11,17),(17,24)):
            for j in range(a+1,c):
                panel(3756+i*j,1593,j in (a+1,c-1))
        # 折角的三段斜廊。每步沿内檐转一次直角，避免两块栏板仅以棱相触。
        for j in range(12):
            x=3756+i*(24+j)
            for z in (1594+j,1662-j):
                panel(x,z)
                panel(x+i,z,j%4 in (0,3))
        # 南侧与旧台明有高差。在两角留三格下岸步口，西段可经石岸接后殿旧阶。
        for j in (19,23):
            panel(3756+i*j,1663,True)
        u=3756+i*21
        b.fill(u-1,69,1662,u+1,69,1662,'stone_brick_stairs[facing=south]')
        b.fill(u-1,68,1657,u+1,68,1661,PAVING)
        b.fill(u,68,1657,3756+i*12,68,1657,PAVING)
        a=3756+i*37
        for l,r in ((1606,1612),(1612,1619),(1619,1625),
                    (1631,1637),(1637,1644),(1644,1650)):
            for z in range(l+1,r):
                panel(a,z,z in (l+1,r-1))
        # 在水庭通往东西屋的柱缝中补一级下岸，仍可从台上贯通南北廊。
        b.fill(a-i,69,1626,a-i,69,1630,'stone_brick_stairs[facing='+('east' if i>0 else 'west')+']')


def _sy_south_gate_joint167(b):
    """卷588展2及故宫书00005462。南墙小门与东弧分列。收门罩、台肩为构造推拟。"""
    # 四角原墙瓦是下半砖，接不到门罩上排瓦下。端头改随门枋入墙，止于原瓦线。
    for x in (3788,3794):
        for z in (1743,1745):
            b.set(x,73,z,'dark_oak_log[axis=z]')
    # 门枕外伸一格与内侧相应。三格过口沿用原齐平门石，不加高槛。
    for x in (3789,3793):
        b.set(x,68,1745,'smooth_stone')
    # 卷152文件171、172。临水台肩收至东山外缘，岸路从台侧绕至台前。
    # 补原石面间的草缝，过转角渐收。保留两层台面，不从山面另开口。
    b.fill(3776,68,1756,3779,68,1756,'smooth_stone')
    b.fill(3780,68,1755,3780,68,1757,PAVING)
    b.fill(3781,68,1754,3781,68,1757,PAVING)
    b.fill(3782,68,1754,3782,68,1756,PAVING)


def _sy_southeast_leaf(b):
    """图91南横墙东段短重笔与书00005462对看。推随墙便门，不定门名。"""
    x,z=3791,1744
    # 参南墙西口的开宽。门枋仅一缝，两边立脚内收，不压南面既有石路。
    for side in PAIR:
        u=x+2*side
        b.set(u,69,z,'smooth_stone')
        b.fill(u,70,z,u,72,z,'stripped_dark_oak_log')
        b.fill(u,73,z-1,u,73,z+1,'dark_oak_log[axis=z]')
        face='west' if side<0 else 'east'
        b.set(x+side,72,z,'dark_oak_stairs[facing='+face+',half=top]')
        b.fill(x-1,73,z+side,x+1,73,z+side,'spruce_slab[type=top]')
        b.fill(x-3,74,z+side,x+3,74,z+side,'deepslate_tiles')
        b.fill(x-3,74,z+2*side,x+3,74,z+2*side,'deepslate_tile_slab')
        b.fill(u,68,z-1,u,68,z,'smooth_stone')
    b.fill(x-2,73,z,x+2,73,z,'dark_oak_log[axis=x]')
    b.fill(x-3,74,z,x+3,74,z,'polished_deepslate')
    b.fill(x-3,75,z,x+3,75,z,'polished_deepslate_slab')
    # 从东厢外阶向南折回，顺既有岸路北缘收尖。只在原地面换石。
    for v in range(1726,1744):
        a=x+max(0,3-(v-1726)//4)
        b.fill(a-1,68,v,a+1,68,v,'andesite')
    b.fill(x-1,68,1743,x+1,68,1744,'smooth_stone')
    b.fill(x-1,68,1745,x,68,1745,PAVING)


def _sy_east_yard(b):
    """东配殿背后弧墙。图91弧中有深色小格，参照卷152页172下缘露出的瓦顶拟为随墙小门。"""
    # 图91、展2：东弧南折先陡后平，至宫门山面，内折廊另在北。
    edge=((3810,1711),(3813,1712),(3815,1714),(3817,1716),(3819,1721),(3819,1727),
          (3818,1731),(3816,1737),(3813,1740),(3809,1743),(3803,1743),
          (3799,1744),(3794,1744))
    for p,q in zip(edge,edge[1:]):
        wall(b,p[0],69,p[1],*q,height=5)
    wall(b,3784,69,1744,3788,1744,height=5)
    _sy_southeast_leaf(b)
    # 白墙沿弧线接灰瓦门罩。小门只横跨一缝，东西与配殿的明间对齐。
    x,z=3819,1724
    b.fill(x,69,z-2,x,74,z+2,'air')
    b.fill(x-2,73,z-2,x+2,74,z+2,'air')
    for i in PAIR:
        u=z+2*i
        b.set(x,69,u,'smooth_stone')
        b.fill(x,70,u,x,73,u,'stripped_dark_oak_log')
        b.fill(x-1,73,u,x+1,73,u,'dark_oak_log[axis=x]')
        b.set(x,72,u-i,'dark_oak_stairs[half=top,facing='+('south' if i>0 else 'north')+']')
        b.fill(x+i,74,z-3,x+i,74,z+3,'deepslate_tiles')
        b.fill(x+2*i,74,z-3,x+2*i,74,z+3,'deepslate_tile_slab')
        b.fill(x+i,73,z-1,x+i,73,z+1,'spruce_slab[type=top]')
        b.fill(x,69,z+3*i,x,72,z+3*i,'white_terracotta')
        b.set(x,69,z+3*i,STONE)
    b.fill(x,73,z-1,x,73,z+1,'dark_oak_log[axis=z]')
    b.fill(x,74,z-3,x,74,z+3,'polished_deepslate')
    b.fill(x,75,z-3,x,75,z+3,'polished_deepslate_slab')
    # 东配殿背后落一级，原洞门通小有天园。出弧墙门后接既有东南岸路。
    b.fill(3792,68,1723,3834,68,1725,'andesite')
    b.fill(3818,68,1723,3820,68,1725,PAVING)
    b.fill(3822,69,1723,3833,69,1725,'air')  # 新铺的门外路线保留净面。
    b.fill(3792,68,1722,3805,68,1722,'andesite')
    # 院内北折处收方，石边止在墙脚。门罩端瓦下各接横枋。
    b.fill(3805,68,1722,3807,68,1722,'andesite')
    for i in PAIR:
        b.fill(x-1,73,z+3*i,x+1,73,z+3*i,'dark_oak_log[axis=x]')
        b.fill(x-2,68,z+2*i,x+2,68,z+2*i,'smooth_stone')


def _sy_yulan(b):
    """卷152页171的玉兰方院。院心留十字步道，次间对植。树池砌边与树数、花色为拟。"""
    b.fill(3739,68,1713,3773,68,1735,'andesite')
    b.fill(3753,68,1713,3759,68,1735,PAVING)
    b.fill(3739,68,1722,3773,68,1726,PAVING)
    for x in (3752,3760):
        for l,r in ((1713,1721),(1727,1735)):
            b.fill(x,68,l,x,68,r,STONE)
    for z in (1721,1727):
        for l,r in ((3739,3751),(3761,3773)):
            b.fill(l,68,z,r,68,z,STONE)
    for i in PAIR:
        for j in PAIR:
            x,z=3756+i*10,1724+j*7
            for u in range(-4,5):
                for v in range(-3,4):
                    if abs(u)+abs(v)>5:continue
                    edge=abs(u)==4 or abs(v)==3 or abs(u)+abs(v)==5
                    b.set(x+u,68,z+v,'smooth_stone' if edge else 'grass_block')
            # 抬枝避开五格宽横行线。两株南树略低，以免遮门额。
            h=75-j+(i==j)
            bole='stripped_spruce_log'
            b.fill(x,69,z,x,h-1,z,bole)
            for dx,dz,t in ((3*i,j,h),(-3*i,-j,h+1),(-i,2*j,h+2),(i,-2*j,h+1),(0,0,h+3)):
                b.branch(x,h-3,z,x+dx,t,z+dz,bole)
                for u in range(-2,3):
                    for v in range(-2,3):
                        if abs(u)+abs(v)>2:continue
                        for y in range(t,t+2+(abs(u)+abs(v)<=1)):
                            a,c=x+dx+u,z+dz+v
                            if b.get(a,y,c) in (None,'air'):
                                b.set(a,y,c,'flowering_azalea_leaves[persistent=true]')
                # 白色半透明小块只在枝梢点出浅色花苞，不给院中加照明。
                for u,v in ((i,j),(-i,0)):
                    b.set(x+dx+u,t+2,z+dz+v,'white_stained_glass')


def _sy_east_steps(b):
    """图91东长屋前三面深线。按卷152页172的折角、出阶解释，不把北墙内地改成池。"""
    # 长屋西檐与来自水庭的廊子相接。平台、室内脚高71，西廊70，院地69。
    b.fill(3822,69,1626,3822,69,1630,'smooth_stone')
    b.fill(3822,70,1626,3822,70,1630,'stone_brick_stairs[facing=east]')
    # 台面与三间总宽相齐。东南、东北各收角五格，不使扶手横过次间门。
    for z in range(1616,1641):
        edge=3855-max(0,abs(z-1628)-7)
        b.fill(3842,69,z,edge,69,z,STONE)
        b.fill(3842,70,z,edge,70,z,'smooth_stone')
        b.set(edge,70,z,PAVING)
        if 1616<z<1640:
            b.set(3842,70,z,PAVING)
        if abs(z-1628)>=5:
            # 转角处连砌矮槛，两端作短望柱。斜线按格逐级退，不悬空。
            start=edge-1 if 7<=abs(z-1628)<12 else edge
            b.fill(start,71,z,edge,71,z,'polished_andesite_slab')
            if 7<abs(z-1628)<12:
                b.set(edge,71,z,'stone_bricks')
            if abs(z-1628) in (5,7,12):
                b.set(edge,71,z,'polished_andesite')
                b.set(edge,72,z,'smooth_stone_slab')
    for i in PAIR:
        z=1628+i*12
        facing='north' if i>0 else 'south'
        b.fill(3842,70,z,3850,70,z,PAVING)
        b.set(3842,71,z,PAVING)
        b.set(3842,72,z,SLAB)
        b.fill(3843,69,z+i,3849,69,z+i,STONE)
        for step in range(2):
            a=z+(step+1)*i
            b.fill(3843,70-step,a,3849,70-step,a,'stone_brick_stairs[facing='+facing+']')
            for x in (3842,3850):
                b.fill(x,69,a,x,70-step,a,PAVING)
                b.set(x,71-step,a,SLAB)
        b.fill(3843,68,z+3*i,3849,68,z+4*i,'andesite')
    b.fill(3856,69,1624,3856,69,1632,STONE)
    for step in range(2):
        a=3856+step
        b.fill(a,70-step,1624,a,70-step,1632,'stone_brick_stairs[facing=west]')
        for z in (1623,1633):
            b.fill(a,69,z,a,70-step,z,PAVING)
            b.set(a,71-step,z,SLAB)
    b.fill(3858,68,1624,3858,68,1632,PAVING)


def _xyt_stone_view166(b):
    """卷152文件171引题诗，卷4文件198、349。南廊虚窗以北的封闭缩景，勿接北屋瀑影。"""
    # 旧石框下有一列悬槛。下部承石，窗台、角石、原廊柱和两边步口不移。
    for x in range(3811,3816):
        b.set(x,69,1705,STONE)
        b.set(x,70,1705,'smooth_stone')
    # 西墙先转向廊前，再折向石框。东墙贴微景屋脚回转，少占原踏前落地。
    # 右侧一株小树退入景内。三处下廊石踏均可从廊面走至原院地。
    b.set(3812,69,1702,'moss_block')
    b.set(3812,70,1702,'azalea')
    west=[(x,1703) for x in range(3801,3810)]+[(3809,1704),(3809,1705)]
    east=[(3818,1703),(3818,1704),(3818,1705),(3817,1705)]
    for x,z in west+east:
        b.set(x,69,z,STONE)
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,73,z,'white_terracotta')
        if z==1705:
            b.set(x,74,z,'dark_oak_log[axis=x]')
        else:
            b.set(x,74,z,'deepslate_tiles')
            b.set(x,75,z,'deepslate_tile_slab')
    # 窗里地面还作庭土。石路分向两端登廊，过窗从廊内走。
    for x in range(3810,3818):
        b.set(x,68,1704,'gravel' if x in (3810,3813,3816) else 'coarse_dirt')
    # 卷4/349 仅知三面有湖山画。用三侧内壁上的浅色块写意，院外仍是原粉墙。
    # 模型以贴墙一格表现画面厚度。折角只用有实墙的空位，避开小树与屋脊。
    def washes(x,z,dx,dz,top):
        for y in range(70,top+1):
            if b.get(x+dx,y,z+dz)=='white_terracotta' and b.get(x,y,z) in (None,'air'):
                b.set(x,y,z,'clay' if y==70 else 'light_gray_concrete' if y==top else 'cyan_terracotta')
    for z,h in enumerate((71,72,73,73,72,72,71,71),1695):
        washes(3802,z,-1,0,h)
    for x,h in enumerate((72,73,72,71),3803):
        washes(x,1695,0,-1,h)
    washes(3807,1696,0,-1,71)
    washes(3812,1700,0,-1,74)
    washes(3813,1700,0,-1,73)
    washes(3818,1702,1,0,71)
    washes(3817,1704,1,0,72)
    # 原山脚是半高的坡石，画面脚下改作实石，留出两座小屋的檐口。
    b.set(3812,72,1700,'andesite')
    for x,z in ((3802,1701),(3802,1702),(3806,1695),(3817,1704)):
        b.set(x,69,z,STONE)
    b.set(3817,70,1704,'smooth_stone')
    _xyt_apertures182(b)


def _xyt_apertures182(b):
    """小有天园两处窗内装置。4/349、152/171。景物可考，朝向、折面和具体形制为拟。"""
    put=b.set
    # 南廊石槛内侧。收扇向前接回廊柱，内上槛与外层石框齐底，不占窗心。
    for x,face in ((3811,'east'),(3815,'west')):
        put(x,72,1706,'spruce_trapdoor[open=true,facing='+face+']')
    b.fill(3812,73,1706,3814,73,1706,'dark_oak_slab[type=top]')

    # 两屋一高一低，铁色借锡。正面小格退至两根细柱后方，不作可入的门。
    for x,y,z in ((3809,72,1700),(3816,71,1702)):
        put(x,y,z+1,'iron_trapdoor[open=true,facing=south,half=top]')
        # 短脊两端落半阶，保留三格屋身和两侧挑檐。
        for k,face in ((-1,'east'),(1,'west')):
            put(x+k,y+2,z,'polished_andesite_stairs[facing='+face+']')
        put(x,y+2,z,'polished_andesite')

    # 画壁只动原内衬和面向石窗的折处。蓝灰写远山与湖色，虚实相错，不接外水。
    for x,z,y,mat in (
        (3802,1701,71,'cyan_terracotta'),(3802,1701,72,'light_gray_concrete'),
        (3802,1702,71,'clay'),(3802,1702,72,'smooth_stone_slab'),
        (3813,1701,70,'clay'),(3813,1701,71,'moss_carpet'),
        (3817,1704,71,'clay'),(3817,1704,72,'cyan_terracotta'),
        (3817,1704,73,'smooth_stone_slab')):
        put(x,y,z,mat)

    # 北屋以南的瀑影，挑石以下收薄。下层所见的三格主流不动，支流贴西石分出一道细痕。
    for y in (72,73):
        put(3808,y,1683,'light_blue_stained_glass_pane')
    for y in (70,71,72):
        put(3808,y,1684,'glass_pane')
    put(3809,71,1684,'light_blue_stained_glass_pane')
    put(3809,70,1683,'glass_pane')


def _sy_two_views(b):
    """卷152页171分别记水法窗景、石窗景。以北屋看瀑、南廊望锡景，仅为视线复原。"""
    # 南廊窗外置石框，窗心留净。锡屋分列两旁，峰与折墙收在窗内。
    # 两角叠涩半格，把石框上口与廊内木扇分开。
    b.fill(3810,70,1705,3816,70,1705,'smooth_stone_slab[type=top]')
    for x in (3810,3816):
        b.fill(x,69,1705,x,73,1705,'andesite')
        b.fill(x,71,1705,x,72,1705,PAVING)
    b.fill(3810,74,1705,3816,74,1705,PAVING)
    b.fill(3811,73,1705,3815,73,1705,'stone_brick_slab[type=top]')
    for x,face in ((3811,'west'),(3815,'east')):
        b.set(x,73,1705,'polished_andesite_stairs[half=top,facing='+face+']')
        b.set(x,71,1705,'polished_andesite_stairs[facing='+face+']')
    # 遗址照图2-2B-56。横挑的扁石下留阴缝，上块内收。尺度和朝向据现有小涧拟。
    b.fill(3806,73,1681,3808,74,1682,'tuff')
    b.fill(3807,74,1681,3810,74,1682,'andesite')
    b.fill(3808,74,1683,3810,74,1683,'stone')
    b.fill(3808,75,1681,3809,76,1682,'stone')
    b.set(3809,76,1683,'andesite')
    b.set(3810,75,1682,'andesite_slab')
    b.set(3808,77,1682,'stone_slab')
    # 只表现瀑影。滴水处缩进石檐下，留出一线下垂的浅色流痕。
    b.fill(3809,71,1683,3809,73,1683,'light_blue_stained_glass')
    b.set(3809,71,1684,'glass')


def _sy_arc_returns(b):
    """展2东弧北端横笔回接前殿东廊，保留门位、内廊和两屋间的旧台明。"""
    # 横线只定界，借东廊角柱和小有天园南墙旧端收头。瓦披、墙高比照相接的墙。
    for x in range(3779,3794):
        b.set(x,69,1711,STONE)
        b.fill(x,70,1711,x,72,1711,'white_terracotta')
        b.set(x,73,1711,'deepslate_tiles')
        b.set(x,74,1711,'deepslate_tile_slab')
    # 墙北夹地低于纵廊一格，借既有柱间下阶，避开旧步线和转角柱，不在墙上凿门。
    b.fill(3790,69,1703,3790,69,1705,'stone_brick_stairs[facing=east]')
    # 西弧门与宫门西侧小门。仅补门罩山边已有瓦下的空档，保留贴墙处原压瓦。
    for z in (1721,1727):
        b.set(3678,73,z,'dark_oak_log[axis=x]')
    b.set(3680,73,1727,'dark_oak_log[axis=x]')
    for x in (3719,3725):
        for z in (1743,1745):
            b.set(x,73,z,'dark_oak_log[axis=z]')


def _sy_west_ends183(b):
    """展2西弧外凸、排房梢端小折和横廊背线。南横墙重笔沿用原口，不推作同深。"""
    # 按西格向外出一档挑檐，仍共用夹墙门柱。挑枋、托木、滴水的构造是推拟。
    for z in (1722,1726):
        b.set(3678,72,z,'dark_oak_stairs[half=top,facing=east]')
    b.fill(3677,73,1721,3677,73,1727,'dark_oak_log[axis=z]')
    b.fill(3677,74,1721,3677,74,1727,'deepslate_tile_stairs[facing=east]')
    b.fill(3676,74,1721,3676,74,1727,'deepslate_tile_slab')

    # 西排房外的小折有实线、无分间。两梢压瓦向西转回，中央保留连续低石沿。
    for z,turn in ((1705,1706),(1713,1712)):
        b.set(3675,69,z,STONE)
        b.set(3675,70,z,'white_terracotta')
        b.set(3675,71,z,'deepslate_tile_slab')
        b.set(3675,69,turn,STONE)
        b.set(3675,70,turn,'deepslate_tile_slab')

    # 横廊西端的柱头原悬在半瓦上方。随东邻现存柱脚落柱，背线到梁下，保留排房山窗。
    b.set(3692,70,1714,'smooth_stone')
    b.fill(3692,71,1714,3692,72,1714,'stripped_mangrove_log')
    b.fill(3693,72,1714,3695,73,1714,'white_terracotta')


def _sy_east_cover186(b):
    """图91与展2的短格偏院内。沿既有门缝收内檐，北折只处理压瓦，不动廊柱。"""
    # 东弧向西收一档，朝水一边沿用原檐口。两柱穿枋下出托木，门枕不入三格步口。
    for z in (1722,1726):
        for x,face in ((3818,'east'),(3820,'west')):
            b.set(x,69,z,'smooth_stone_slab')
            b.set(x,72,z,'dark_oak_stairs[facing='+face+',half=top]')
    for z in range(1721,1728):
        b.set(3817,73,z,'dark_oak_log[axis=z]')
        b.set(3817,74,z,'deepslate_tile_stairs[facing=east]')
        b.set(3816,74,z,'deepslate_tile_slab')

    # 北折三格压瓦与贴廊檐瓦之间原隔半格。斜面背高、向弧墙一侧退半格。
    for x in range(3811,3814):
        b.set(x,74,1711,'deepslate_tile_stairs[facing=north]')


def _sy_west_fold(b):
    """卷588页97西院弧墙及南横墙，卷589核两处门记。沿旧厢房柱网收口。"""
    # 旧折墙穿通西排房末间。北界借房山与横廊，西端白色小折只收低墙，不起重屋。
    def strip(nodes):
        x,z=nodes[0]
        yield x,z
        for u,v in nodes[1:]:
            assert x==u or z==v
            while (x,z)!=(u,v):
                x+=(u>x)-(u<x)
                z+=(v>z)-(v<z)
                yield x,z

    for x,z in strip(((3685,1705),(3675,1705),(3675,1713),(3686,1713))):
        # 西线不题名、无分间。用低槛示意，不圈成无门的深院。
        if x==3675:
            b.set(x,69,z,'smooth_stone_slab')
            continue
        if x<3685:
            b.set(x,69,z,STONE)
        h=70 if x<3680 else 71
        b.fill(x,70,z,x,h,z,'white_terracotta')
        b.set(x,h+1,z,'deepslate_tile_slab')
    # 撤穿屋旧墙后显出的三格案面，补两端落地木座，保留中空及案头物。
    for z in (1707,1709):
        b.set(3692,70,z,'dark_oak_planks')
    # 横廊背板止于檐柱，廊内三格仍通。渡过一格檐隙接厢房的后角柱。
    for x in range(3696,3724):
        for y in range(69,74):
            if b.get(x,y,1714) in (None,'air'):
                b.set(x,y,1714,STONE if y==69 else 'white_terracotta')
    # 横廊末端与折廊相隔九格，借低地置两蹬，不推作连屋。
    for z in (1712,1713):
        b.set(3725,69,z,'stone_brick_stairs[facing=west]')
        b.set(3733,69,z,'stone_brick_stairs[facing=east]')
        b.fill(3726,68,z,3732,68,z,'andesite')
    # 西排房南山至西廊的短转折留出原山墙窗。
    for x in range(3687,3696):
        b.set(x,69,1714,STONE)
        b.fill(x,70,1714,x,71,1714,'white_terracotta')
        b.set(x,72,1714,'deepslate_tile_slab')
    edge=((3686,1714),(3684,1714),(3684,1715),(3682,1715),(3682,1717),
          (3681,1717),(3681,1719),(3680,1719),(3680,1721),(3679,1721),
          (3679,1728),(3680,1728),(3680,1731),(3681,1731),(3681,1733),
          (3683,1733),(3683,1735),(3685,1735),(3685,1737),(3687,1737),
          (3687,1739),(3690,1739),(3690,1740),(3694,1740),(3694,1741),
          (3696,1741),(3696,1742),(3698,1742),(3698,1743),(3701,1743),
          (3701,1744),(3733,1744))
    for x,z in strip(edge):
        if (x==3679 and abs(z-1724)<=2) or (z==1744 and abs(x-3722)<=2):
            continue
        if x!=3733:  # 宫门西山原石边不换料。
            b.set(x,69,z,STONE)
        b.fill(x,70,z,x,72,z,'white_terracotta')
        b.set(x,73,z,'deepslate_tiles')
        b.set(x,74,z,'deepslate_tile_slab')

    # 浓笔作随墙小门。门罩尺度借东院旧例，两道均无门楼、月洞或拟额。
    for west in (True,False):
        def put(u,y,v,t):
            if west:b.set(3679+v,y,1724+u,t)
            else:b.set(3722+u,y,1744+v,t)
        for u in range(-3,4):
            put(u,74,0,'polished_deepslate')
            put(u,75,0,'polished_deepslate_slab')
            if abs(u)==2:
                put(u,69,0,'smooth_stone')
                for y in range(70,73):put(u,y,0,'stripped_dark_oak_log')
            if abs(u)<=2:
                put(u,73,0,'dark_oak_log[axis='+('z' if west else 'x')+']')
            if abs(u)==1:
                face=('north' if u<0 else 'south') if west else ('west' if u<0 else 'east')
                put(u,72,0,'dark_oak_stairs[half=top,facing='+face+']')
            for side in PAIR:
                if abs(u)==2:put(u,73,side,'dark_oak_log[axis='+('x' if west else 'z')+']')
                if abs(u)<2:put(u,73,side,'spruce_slab[type=top]')
                put(u,74,side,'deepslate_tiles')
                put(u,74,2*side,'deepslate_tile_slab')
    # 西弧外的地面从脚面70陡降到69。借土坎放半高踏石，保留原坡顶。
    b.fill(3665,69,1723,3665,69,1725,'andesite_slab')
    for x in range(3666,3674):
        b.set(x,68,1724,'andesite')
        if x>=3671:
            b.fill(x,68,1723,x,68,1725,'andesite')
    # 借西厢房现存踏跺联络两门。只换地表，不削南面高地。
    for x in range(3674,3721):
        for z in range(1723,1726):
            b.set(x,68,z,'smooth_stone' if x in (3678,3679,3680,3720) else 'andesite')
    for z in range(1726,1749):
        c=min(3722,3719+(z-1726)//4)
        for x in range(c-1,c+2):
            b.set(x,68,z,'smooth_stone' if abs(z-1744)<2 else 'andesite')

    # 室内小台有记载，具体搭法推拟。连楣上用短木接殿内旧梁，台沿避开正阶。
    for i in PAIR:
        b.set(3739,77,1700+i*5,'stripped_dark_oak_log')
        for d in range(2,6):
            b.set(3740,71,1700+i*d,'dark_oak_log[axis=z]')


def _sy_porches(b):
    """卷0图91、卷6页97。南院两侧三间殿堂，曲廊由宫门两山折向前殿。"""
    for i in PAIR:
        a=3756+i*20
        # 廊地与耳殿同高。两山各留三格宽步口，至工字殿前廊升一级。
        gallery(b,a,69,1711,a,1737,width=5)
        gallery(b,a,69,1736,3756+i*14,1736,width=5)
        b.fill(a-1,70,1711,a+1,73,1737,'air')
        b.fill(a-1,70,1711,a+1,70,1711,'stone_brick_stairs[facing=north]')
        b.fill(a-1,69,1711,a+1,69,1737,'polished_andesite')
        # 廊檐以三间厢房的四道柱线分缝。靠厢一侧借前檐柱，
        # 不在柱旁另贴一列。靠院一侧两次间连矮槛，明间留整段五格步口。
        rail=a-i*2
        rear=a+i*2
        b.fill(rail,70,1712,rail,73,1735,'air')
        b.fill(rear,70,1712,rear,73,1735,'air')
        b.fill(a-1,74,1712,a+1,74,1735,'air')
        for c in (1715,1721,1727,1733):
            b.set(rail,70,c,'smooth_stone')
            b.fill(rail,71,c,rail,73,c,WOOD)
            b.fill(rear,74,c,rail,74,c,'dark_oak_log[axis=x]')
            b.set(rail+i,73,c,'spruce_stairs[half=top,facing='+('west' if i>0 else 'east')+']')
            if c in (1721,1727):
                b.set(rear,73,c,'lantern[hanging=true]')
            else:
                b.set(rear,73,c,'dark_oak_stairs[half=top,facing='+('east' if i>0 else 'west')+']')
        for n,t in ((1712,1714),(1716,1720),(1728,1732),(1734,1735)):
            b.fill(rail,70,n,rail,70,t,'mangrove_fence')
            b.fill(rail,71,n,rail,71,t,'mangrove_slab')
        b.fill(a-i*3,69,1722,a-i*3,69,1726,'stone_brick_stairs[facing='+('east' if i>0 else 'west')+']')
        # 两梢的廊道各转四格。短檐贴北柱，墙口居外，内角矮栏朝玉兰院。
        u=3756+i*14
        b.fill(a,69,1734,u,69,1738,'polished_andesite')
        # 院墙齐外角柱收住，勿让墙头穿到内栏或檐下。
        if i>0:
            b.fill(u-2,69,1736,u+i,74,1736,'air')
            b.fill(u-2,73,1735,u+i,73,1737,'air')
        b.fill(u,69,1736,u+i,69,1736,'polished_andesite')
        b.fill(u,74,1736,u+i,74,1736,'dark_oak_log[axis=x]')
        b.fill(a,70,1735,u+i,73,1737,'air')
        b.fill(u+i,70,1738,u+3*i,73,1738,'air')
        b.fill(u+4*i,70,1738,u+4*i,73,1738,'mangrove_planks')
        b.fill(u,74,1734,u,74,1737,'dark_oak_log[axis=z]')
        b.fill(rail,74,1734,u,74,1734,'dark_oak_log[axis=x]')
        b.fill(u,74,1735,u+2*i,74,1735,'dark_oak_log[axis=x]')
        b.fill(rear,74,1736,rail,74,1736,'dark_oak_log[axis=x]')
        b.fill(u,74,1737,u+4*i,74,1737,'dark_oak_log[axis=x]')
        b.fill(u,70,1734,u,73,1737,'air')
        for c,z in ((rear,1736),(rail,1734),(u,1734)):
            b.set(c,70,z,'smooth_stone')
            b.fill(c,71,z,c,73,z,WOOD)
        for c in range(15,18):
            b.set(3756+i*c,70,1734,'mangrove_fence')
            b.set(3756+i*c,71,1734,'mangrove_slab')
        b.fill(u,70,1735,u,70,1737,'mangrove_fence')
        b.fill(u,71,1735,u,71,1737,'mangrove_slab')
        b.set(a,73,1736,'lantern[hanging=true]')
        # 旧墙止于南山。配殿内用临窗坐处和矮案留出相对的中路。
        k=3756+i*28
        for j in PAIR:
            z=1724+j*6
            b.fill(k+i,70,z-1,k+4*i,70,z+1,'spruce_planks')
            b.fill(k+i,71,z-1,k+3*i,71,z+1,'light_gray_carpet' if i>0 else 'cyan_carpet')
            b.fill(k+4*i,71,z-1,k+4*i,71,z+1,'dark_oak_slab')
            b.fill(k-i,70,z-1,k-i,70,z+1,'spruce_slab[type=top]')
    _sy_yulan(b)


def _sy_tower(b):
    """池北五楹，外檐题额据卷152页171，纳凉用槛窗、坐榻与南向开间为拟。"""
    # 卷152页172张绘可见朱柱间的矮栏，白山面与深槛。两次间原有抬高一格半的
    # 栏板挡住近池。栏心收为一格，柱头再出半格。檐柱、明间悬额和楼梯都不移。
    grid=(3739,3745,3752,3760,3767,3773)
    for x in range(3739,3774):
        post=x in grid
        b.set(x,78,1589,WOOD if post else 'mangrove_slab[type=top]')
        b.set(x,79,1589,'mangrove_slab' if post else 'air')
        if post:
            b.set(x,80,1589,'air')
        elif x in (3742,3748,3750,3754,3758,3762,3764,3770):
            b.set(x,78,1589,'mangrove_stairs[half=top,facing='+('east' if x<3756 else 'west')+']')
    # 两次间窗扇靠柱，槛与收扇让出对廊。明间保持通到外廊的全高步口。
    for l,r in ((3745,3752),(3760,3767)):
        b.fill(l+1,78,1585,r-1,78,1585,DARK)
        b.fill(l+1,79,1585,r-1,81,1585,'air')
        for a,j in ((l+1,1),(r-1,-1)):
            b.fill(a,79,1585,a,81,1585,'mangrove_planks')
            b.fill(a,79,1584,a,81,1584,'spruce_trapdoor[open=true,facing='+('east' if j>0 else 'west')+']')
            b.set(a+j,81,1585,'dark_oak_stairs[half=top,facing='+('west' if j>0 else 'east')+']')
    for x in grid:
        b.set(x,81,1587,'dark_oak_stairs[half=top,facing=south]')
        for j in PAIR:
            if x+j in range(3739,3774):
                b.set(x+j,81,1588,'mangrove_stairs[half=top,facing='+('east' if j<0 else 'west')+']')
    # 卷152页172复原画的上檐五间红柱、明亮扇心与深槛。两尽间闭扇，明间留出对池的视线。
    for a in (3739,3745,3752,3760,3767,3773):
        for z in (1585,1588):
            b.fill(a,79,z,a,81,z,WOOD)
    for a in (3742,3770):
        b.fill(a-2,78,1585,a+2,79,1585,DARK)
        b.fill(a-2,80,1585,a+2,81,1585,'white_stained_glass_pane')
        b.fill(a,79,1585,a,81,1585,'mangrove_planks')
        for i in PAIR:
            b.fill(a+2*i,80,1585,a+2*i,81,1585,'mangrove_fence')
    # 额挂上层檐下，不在池边另起一座同名楼。
    b.fill(3753,82,1588,3759,82,1588,'black_terracotta')
    for a in (3752,3760):
        b.set(a,82,1588,'dark_oak_planks')
    b.plaque(3756,82,1589,'山色湖光共一樓')
    # 楼梯在东，西置夏榻。低槛围两隅，明间地面一直到外廊。
    for y in (71,78):
        a=3740
        b.fill(a,y,1576,a+3,y,1582,'spruce_planks')
        b.fill(a+1,y+1,1577,a+3,y+1,1581,'light_gray_carpet' if y==78 else 'cyan_carpet')
        b.fill(a,y+1,1576,a,y+1,1582,'dark_oak_fence')
        for z in (1576,1582):
            b.fill(a+1,y+1,z,a+3,y+1,z,'dark_oak_slab')
        b.fill(3744,y,1578,3744,y,1580,'spruce_stairs[facing=west]')
        # 罩柱旁留横通道，上下两层从南廊都能走到西尽间。
        for z in (1575,1584):
            b.fill(3745,y,z,3745,y+3,z,WOOD)
            b.fill(3745,y+4,z,3745,y+4,1579,'dark_oak_log[axis=z]')
        b.fill(3745,y+3,1576,3745,y+3,1577,'dark_oak_fence')
        b.fill(3745,y+3,1582,3745,y+3,1583,'dark_oak_fence')
    # 上层东次间朝南坐看，案面低于槛窗。落地罩不跨梯口。
    b.fill(3762,78,1577,3766,78,1577,'spruce_stairs[facing=north]')
    b.fill(3762,78,1579,3766,78,1579,'dark_oak_slab[type=top]')
    b.fill(3763,79,1579,3765,79,1579,'light_gray_carpet')
    b.fill(3761,71,1584,3766,71,1584,'dark_oak_slab')
    b.fill(3761,71,1575,3766,71,1575,'spruce_planks')
    b.fill(3762,72,1575,3765,72,1575,'spruce_slab')


def _sy_east(b):
    """卷0页220图91，东院五楹。长边约37像素，进深17，内外四线约4、9、4。"""
    # 台基、歇山瓦面与两端梁架仍用原件。堂身里收，台前和西檐各留三格净宽。
    # 两道中缝同时内移一格，旧梁架从梁底到脊下随柱缝移，保留檐口两侧挑木。
    for i in PAIR:
        for x in range(3823,3842):
            for y in range(76 if x in (3823,3841) else 78,81):
                for d in (3,4,5,6):
                    b.set(x,y,1628+d*i,b.get(x,y,1628+(d+1)*i) or 'air')
    b.fill(3824,71,1609,3840,77,1647,'air')
    axes=(1609,1616,1624,1632,1640,1647)
    for x in (3824,3828,3836,3840):
        b.fill(x,76,1609,x,76,1647,'cyan_terracotta')
        b.fill(x,77,1609,x,77,1647,'dark_oak_log[axis=z]')
        for z in axes:
            b.set(x,71,z,'smooth_stone')
            b.fill(x,72,z,x,75,z,WOOD)
    for z in axes:
        b.fill(3824,77,z,3840,77,z,'dark_oak_log[axis=x]')
    for i in PAIR:
        z=1628+i*19
        b.fill(3829,71,z,3835,71,z,STONE)
        b.fill(3829,72,z,3835,76,z,'white_terracotta')
        # 画中临台五间两侧见粉壁，山面下以灰勒脚相承。
        for x in (3828,3836):
            # 次间正对折角台。东槛两扇向边收，西槛留坐板。明间贯通接廊和门屋。
            for d in range(5,19):
                if d==12:continue
                z=1628+i*d
                if x==3836 and 6<=d<=10:
                    if d in (6,10):
                        b.fill(x,71,z,x,75,z,'mangrove_planks')
                        b.fill(x-1,71,z,x-1,74,z,'spruce_trapdoor[open=true,facing=west]')
                    else:
                        b.set(x,75,z,'mangrove_fence')
                    continue
                b.set(x,71,z,STONE)
                b.set(x,72,z,'mangrove_planks')
                b.fill(x,73,z,x,74,z,'spruce_planks' if d in (8,15) else 'white_stained_glass_pane')
                b.set(x,75,z,'dark_oak_fence')
            b.fill(x,71,1628+3*i,x,75,1628+3*i,'mangrove_planks')
            b.set(x,75,1628+2*i,'dark_oak_stairs[half=top,facing='+('south' if i>0 else 'north')+']')
            # 两廊楣下借挑木承横枋，灯偏在次间柱线，不侵口内。
            a=x+(-1 if x==3828 else 1)
            for c in axes[:3] if i<0 else axes[3:]:
                b.set(a,76,c,'dark_oak_stairs[half=top,facing='+('east' if a<x else 'west')+']')
        z=1628+12*i
        b.fill(3829,75,z,3835,75,z,'dark_oak_log[axis=x]')
        for x in (3829,3835):
            a=x+(1 if x==3829 else -1)
            b.fill(x,71,z,x,74,z,'stripped_dark_oak_log')
            if x==3829:
                b.fill(a,71,z,a,72,z,'spruce_planks')
                b.fill(a,73,z,a,74,z,'light_gray_stained_glass_pane')
            else:
                b.set(a,74,z,'dark_oak_stairs[half=top,facing=east]')
        b.fill(3831,75,z,3834,75,z,'warped_planks')
        b.set(3838,76,z,'lantern[hanging=true]')
        z=1628+i*15
        b.fill(3829,71,z-1,3831,71,z+1,'spruce_planks')
        b.fill(3829,72,z-1,3829,72,z+1,'dark_oak_slab')
        b.fill(3830,72,z-1,3831,72,z+1,'cyan_carpet')
        b.fill(3832,71,z-1,3832,71,z+1,'spruce_stairs[facing=west]')
        b.fill(3835,71,z-2*i,3835,71,z-i,'dark_oak_slab[type=top]')
        z=1628+i*8
        b.fill(3829,71,z-1,3829,71,z+1,'spruce_stairs[facing=west]')


def _sy_scenery(b):
    """卷152页171御制诗、卷4页198图2-2B-56。廊窗近看锡景，远望涧北峰石。"""
    # 南廊北窗。槛脚低于眼高，门正对的步道另在西侧。开扇和所见方位据诗意推演。
    b.fill(3811,70,1706,3815,70,1706,'polished_andesite')
    b.fill(3811,71,1706,3815,73,1706,'air')
    b.fill(3811,74,1706,3815,74,1706,'dark_oak_log[axis=x]')
    for x,d in ((3811,'west'),(3815,'east')):
        b.set(x,73,1706,'dark_oak_stairs[half=top,facing='+d+']')
        b.set(x,71,1706,'polished_andesite_stairs[facing='+d+']')
    # 卷4页198以一组锡铸屋宇缩写山园。小屋从高低两种石肩退进。
    # 锡用浅色金属与石构件借色，未据假想题字。屋脊、台口、屋数皆为意象。
    b.fill(3813,71,1703,3816,74,1703,'air')
    b.fill(3808,72,1700,3810,75,1701,'air')
    for a,c,y in ((3816,1702,70),(3809,1700,71)):
        b.fill(a-1,69,c-1,a+1,y,c+1,'tuff')
        b.fill(a-1,y,c,a+1,y,c,'andesite')
        b.fill(a-1,y+1,c,a+1,y+1,c,'iron_block')
        b.set(a,y+1,c,'smooth_basalt')
        b.fill(a-1,y+2,c,a+1,y+2,c,'polished_deepslate')
        b.fill(a-1,y+3,c,a+1,y+3,c,'polished_andesite_slab')
        for j in PAIR:
            b.set(a+2*j,y+2,c,'polished_deepslate_slab[type=top]')
            b.set(a+j,y+1,c+1,'iron_bars')
            b.set(a+j,y,c+1,'polished_andesite')
            b.fill(a-1,y+2,c+j,a+1,y+2,c+j,
                   'polished_deepslate_stairs[facing='+('north' if j>0 else 'south')+']')
        b.set(a,y,c+1,'polished_andesite_stairs[facing=north]')
    # 西屋稍向石根退。石框内收木扇，槛下露棱。
    b.fill(3811,71,1699,3811,72,1701,'air')
    for a,face in ((3811,'east'),(3815,'west')):
        b.fill(a,71,1707,a,73,1707,'spruce_trapdoor[open=true,facing='+face+']')
    b.fill(3811,74,1707,3815,74,1707,'dark_oak_log[axis=x]')
    # 遗址照中左肩有大块横挑石、下有凹罅。瀑以退层玻璃表示，末段贴涧上空，未改水面。
    b.fill(3806,71,1683,3808,72,1683,'tuff')
    b.fill(3805,74,1681,3808,74,1682,'andesite')
    b.fill(3806,75,1681,3807,75,1682,'stone')
    b.fill(3806,76,1681,3807,76,1681,'andesite_slab')
    b.fill(3808,72,1683,3808,74,1683,'light_blue_stained_glass')
    b.fill(3808,70,1684,3808,72,1684,'glass')
    b.fill(3809,66,1684,3809,70,1684,'light_blue_stained_glass')
    b.fill(3809,66,1685,3809,68,1685,'glass_pane')
    # 卷4页349，锡景设在封闭院中，假山三面画壁。卷152页171另记水法窗景。
    # 北背随岸内折，与东、西短墙咬接，使南廊石窗只收缩景，不穿过石座直见北屋。
    # 三面墙的走向、高低和锡屋前后为拟。画底未见，只留素壁，墙脚避开小涧。
    def plaster(a,c,top):
        b.set(a,69,c,STONE)
        b.fill(a,70,c,a,top-1,c,'white_terracotta')
        b.set(a,top,c,'deepslate_tile_slab')
    for z in range(1694,1703):
        plaster(3801,z,75)
    for x in range(3802,3808):
        plaster(x,1694,75)
    for x,z in ((3807,1695),(3808,1695),(3808,1696),(3809,1696),(3809,1697),(3810,1697)):
        plaster(x,z,75)
    for x,z in ((3810,1698),(3811,1698),(3812,1698),(3812,1699),
                (3813,1699),(3814,1699),(3814,1700)):
        plaster(x,z,75)
    for x in range(3814,3820):
        plaster(x,1701,74 if x>3814 else 75)
    # 两座锡屋间补出一脊低峰，缩小树石。峰脚留沟，不将院外潭池引来作水景。
    for x,z,top in ((3811,1699,72),(3811,1700,71),(3812,1700,72),
                    (3813,1700,70),(3812,1701,70),(3813,1702,69)):
        b.fill(x,69,z,x,top,z,'tuff')
    b.set(3811,72,1699,'andesite')
    b.set(3811,73,1699,'stone_slab')
    b.set(3811,72,1700,'moss_carpet')
    b.set(3812,72,1700,'andesite_stairs[facing=west]')
    b.set(3812,71,1701,'moss_carpet')
    b.set(3813,70,1700,'moss_block')
    b.set(3813,71,1700,'azalea')
    b.set(3813,70,1702,'stone_slab')
    for z in (1702,1703):
        plaster(3819,z,74)
    # 锡屋两侧植株借一格矮树与苔色作缩景，不据方块种类推定原树种。
    for x,y,z in ((3805,70,1702),(3808,71,1702),(3810,69,1702),(3814,69,1703),(3818,69,1703)):
        b.set(x,y,z,'moss_block')
        b.set(x,y+1,z,'azalea')
    for x,y,z in ((3804,69,1701),(3806,70,1702),(3811,69,1701),(3818,69,1702)):
        b.set(x,y,z,'tuff')
        b.set(x,y+1,z,'moss_carpet')


def _sy_east_three(b):
    """图91东三格。西贴迎步廊，东边窄带约占全深四分之一，明间向东接五间。"""
    # 以原廊为先，保留整段廊柱、梁、檐和廊地。封山、石脚取张宝成复原画，
    # 画未给出池侧各扇开启方法，次间低槛、灯与收扇均为推拟。
    saved={(x,y,z):v for x in range(3797,3801) for z in range(1616,1641)
           for y in range(69,77) if (v:=b.get(x,y,z)) not in (None,'air')}
    hall(b,3805,69,1628,23,13,bays=3,roof='gable',style='study',facing='e',
         base=1,h=7,overhang=2,interior=False)
    b.fill(3799,70,1617,3799,73,1639,'air')
    b.fill(3808,70,1617,3808,74,1639,'air')
    b.fill(3808,74,1617,3808,74,1639,'cyan_terracotta')
    b.fill(3809,69,1617,3810,69,1639,'spruce_planks')
    for i in PAIR:
        a=1628+i*11
        # 两端留粉壁与勒脚，不将长屋的台前窗移至短屋山面。
        b.fill(3800,70,a,3807,70,a,STONE)
        b.fill(3800,71,a,3807,74,a,'white_terracotta')
        for z in (a,1628+i*4):
            for x in (3799,3808,3811):
                b.set(x,70,z,'smooth_stone')
                b.fill(x,71,z,x,73 if x==3799 else 74,z,WOOD)
            b.fill(3800,75,z,3811,75,z,'dark_oak_log[axis=x]')
            b.set(3809,74,z,'dark_oak_stairs[facing=west,half=top]')
            b.set(3810,74,z,'dark_oak_stairs[facing=east,half=top]')
        # 贴廊的开间借原柱收梢。西望池、东看院，东廊可通南北。
        for j in range(5,11):
            z=1628+i*j
            for x in (3799,3808):
                b.set(x,70,z,'mangrove_planks')
                b.set(x,73,z,'dark_oak_fence')
            if j in (5,10):
                b.fill(3808,71,z,3808,72,z,'mangrove_planks')
                b.fill(3807,71,z,3807,73,z,'spruce_trapdoor[open=true,facing=west]')
            if j in (6,7,8):
                b.set(3800,70,z,'spruce_stairs[facing=west]')
        a=1628+i*3
        b.fill(3808,70,a,3808,73,a,'mangrove_planks')
        b.set(3808,73,a-i,'dark_oak_stairs[half=top,facing='+('south' if i>0 else 'north')+']')
        b.set(3804,74,a+i,'lantern[hanging=true]')
    b.blocks.update(saved)


def _sy_coping(b):
    """水庭石沿。保留圆水、八折廊和旧步口，细分水线以上压顶与岸身。"""
    # 卷152页172画作灰白两层，细部推拟。只铺齐上岸石步与石沿之间的草缝。
    for z in range(1597,1660):
        for x in range(3725,3788):
            d=(x-3756)**2+(z-1628)**2
            if 29**2<d<=31**2:
                b.set(x,66,z,'stone_bricks')
                b.set(x,67,z,'andesite')
                b.set(x,68,z,'smooth_stone' if d<=30**2 else PAVING)
    for i in PAIR:
        for j in range(-2,3):
            for n in range(31,36):
                x=3756+i*n
                if b.get(x,68,1628+j) in (None,'air',PAVING):
                    b.set(x,68,1628+j,'smooth_stone' if abs(j)==2 else PAVING)


def _sy_lakeside_pair(b):
    """准底思永斋东北，两方格斜向错角。外圈作檐下步，内圈作敞亭，未定名。"""
    # 一边向东十格、向北六格。局部坐标尺同为 sqrt(34)，保留外圈和内圈的方向。
    # 西南座向南错十八格，边柱各自落地。两座之间不加穿廊。
    for cx,cz in ((3953,1497),(3949,1515)):
        for i in range(-12,13):
            for j in range(-12,13):
                x,z=cx+i,cz+j
                u,v=5*i-3*j,3*i+5*j
                a,c=sorted((abs(u),abs(v)))
                if c<=39:
                    b.fill(x,67,z,x,68,z,'andesite' if c>34 else STONE)
                    b.set(x,69,z,PAVING if c>32 else 'spruce_planks')
                    b.fill(x,70,z,x,75,z,'air')
                # 四坡向宝顶收。角脊用半瓦挑起，檐下用深木封边。
                if c<=50:
                    h=max(0,(45-c)//7)
                    y=76+h
                    if c>=38:
                        b.set(x,75,z,DARK)
                    if h:
                        b.fill(x,76,z,x,y-1,z,'deepslate_tiles')
                    b.set(x,y,z,'deepslate_tiles')
                    if c-a<=5 and c>6:
                        b.set(x,y+1,z,'polished_deepslate_slab')
                    elif c<=43 and (45-c)%7>=4:
                        b.set(x,y+1,z,'deepslate_tile_slab')
                if 19<=c<=24:
                    b.set(x,75,z,'dark_oak_planks')
                if 24<=c<=38:
                    b.set(x,75,z,'spruce_planks')
                # 西面两道低槛，向东南和东北开敞。各留出柱间中部望水。
                if 27<=c<=33 and min(u,v)==-c and 4<=a<=23:
                    b.set(x,70,z,'dark_oak_slab')
        for i,j in ((-5,-1),(1,-5),(5,1),(-1,5)):
            x,z=cx+i,cz+j
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,74,z,WOOD)
            for dx,dz in ((0,1),(0,-1),(1,0),(-1,0)):
                b.set(x+dx,74,z+dz,'dark_prismarine')
        for y,t in enumerate(('polished_deepslate','dark_oak_fence','yellow_terracotta'),83):
            b.set(cx,y,cz,t)
        b.set(cx,75,cz,'dark_oak_log')
        b.set(cx,74,cz,'lantern[hanging=true]')
        # 两处入口向背湖一面分开。按各行最外一格退阶，不在中央合出一座桥。
        for j in (-5,-4,-3,4,5,6):
            i=max(i for i in range(11) if max(abs(5*i-3*j),abs(3*i+5*j))<=39)
            x,z=cx+i+1,cz+j
            b.fill(x,67,z,x+1,68,z,'andesite')
            b.set(x,69,z,'stone_brick_stairs[facing=west]')
            b.fill(x,70,z,x+1,73,z,'air')
            b.set(x+1,69,z,'air')


def _sy_behind178(b):
    """展2与故宫河道图分校两弧，弧门与南墙门各守旧轴。廊背两处由现有台明收级。"""
    # 西面门枕落在原有三格过口外，不加跨槛。东面沿用原门枕。
    for z in (1722,1726):
        b.fill(3678,68,z,3680,68,z,'smooth_stone')
    for x in (3720,3724):
        b.fill(x,68,1743,x,68,1745,'smooth_stone')
    # 南墙与配殿间为夹地。两山外绕回折廊，阶宽及石路为按现地高差所拟。
    for lo,hi,inner in ((3731,3732,3733),(3780,3782,3779)):
        b.fill(lo-1,68,1735,hi+1,68,1736,'andesite')
        b.fill(lo,68,1736,hi,68,1736,'smooth_stone')
        b.fill(lo,69,1735,hi,69,1735,'stone_brick_stairs[facing=north]')
        b.set(inner,69,1735,'smooth_stone')
        b.set(lo+hi-inner,69,1735,'andesite_slab')
        # 角柱上原半瓦不到上排梁底，补顺进深的托木。
        b.fill(inner,75,1733,inner,75,1735,'dark_oak_log[axis=z]')
    b.fill(3723,68,1737,3732,68,1737,'andesite')
    b.fill(3724,68,1738,3731,68,1738,'andesite')
    b.fill(3780,68,1737,3790,68,1737,'andesite')
    b.fill(3781,68,1738,3789,68,1738,'andesite')


def _siyong(g):
    """64 迎步廊环绕圆形鱼池，南接工字殿、东伸水榭。"""
    g.ground(983,685,1018,722)
    g.ground(995,721,1011,727)
    g.ground(1017,689,1031,700)
    g.paving((1003,703),(1003,728),r=3)
    g.paving((983,695),(994,695),r=2)
    g.paving((1012,695),(1030,695),r=2)
    ring = [(997,685.5),(1009,685.5),(1013,689.5),(1013,700.5),
            (1009,704.5),(997,704.5),(993,700.5),(993,689.5),(997,685.5)]
    # 图91池南廊在后殿两山止步。只到两山外一格，勿把低廊的柱、瓦和脊穿入殿内。
    g.walk(*ring[:5],(1007.5,704.5),w=7,tile='green')
    g.walk((998.5,704.5),*ring[5:],w=7,tile='green')
    x,z=P(1003,695)
    for j in range(-31,32):
        r=int(sqrt(31**2-j*j))
        t=int(sqrt(29**2-j*j)) if abs(j)<=29 else -1
        if t>=0:
            g.b.water(x-t,z+j,x+t,z+j)
        for i in PAIR:
            g.b.fill(x+i*(t+1),64,z+j,x+i*r,67,z+j,STONE)
            g.b.fill(x+i*(t+1),68,z+j,x+i*r,68,z+j,'polished_andesite')
    for i in PAIR:
        a = 1003+i*16
        if i<0:
            g.walk((1003+i*7,706),(a,706),(a,716),(1003+i*8,716))
        g.walk((1003+i*7,704),(1003+i*7,712))
        if i<0:
            g.house(a,712,33,13,5,style='study',roof='juan',face='e')
            g.house(991,695,27,13,3,style='study',face='e')
        else:
            _sy_east_three(g.b)
        g.house(1003+i*7,719,19,11,3,style='garden',inside=False,h=7,face='w' if i>0 else 'e')
        if i>0:
            # 东厢南山外留空。南墙在宫门东山收口，不再从厢房中线纵切一刀。
            g.fence((1010,724),(1008.5,724))
    g.house(1003,683,35,17,5,2,'green','study',base=2,inside=False)
    _siyong_hall(g)
    g.walk((993,695),(985,695),(985,686),(994,686))
    g.house(989,686,25,9,roof='juan')
    g.visit('思永斋',1003,718)
    g.bends((1031,695),(1034,695),(1037,698),(1040.5,698),r=2,wet=False)
    _siyong_east(g)
    _xiaoyoutian(g)
    _xyt_back_court(g.b)
    _xyt_west_joints(g.b)
    _xyt_north_returns182(g.b)
    _xyt_lane_ends188(g.b)
    _sy_scenery(g.b)
    _sy_two_views(g.b)
    _xyt_stone_view166(g.b)
    _sy_east(g.b)
    _sy_tower(g.b)
    _sy_join_north(g.b)
    _sy_water_court(g.b)
    _sy_coping(g.b)
    _xyt_back_returns191(g.b)
    _sy_porches(g.b)
    _sy_chambers(g.b)
    _sy_west_fold(g.b)
    _sy_arc_returns(g.b)
    _sy_west_ends183(g.b)
    _sy_east_cover186(g.b)
    _sy_lakeside_pair(g.b)
    # 图91两道窄口，西通流香渚，东南出含经堂。按水际实际跨度落脚。
    g.bridge((940.5,673.5),(958.5,673.5),r=3,rise=3)
    g.paving((937.5,673.5),(940.5,673.5),r=2)
    g.ground(957.5,672.5,960,675)
    g.paving((958.5,673.5),(960,674.5),r=2)
    g.bridge((1028,727.5),(1044,727.5),r=3,rise=3)
    g.ground(1026,726,1029,729)
    g.ground(1043,726,1045,729)
    g.paving((1028,727.5),(1022,724),(1011,725),(1003,728),r=2)
    g.paving((1044,727.5),(1047,726),r=2)
    _sy_south_gate_joint167(g.b)
    _sy_behind178(g.b)
    _sy_west_gables190(g.b)


def _sy_west_gables190(b):
    """展2西弧凸格、南直墙与西配殿。门肩、墙帽、托木、台明收级依现地推拟。"""
    # 外凸只在西口。两面托腮向柱收，保留三格木门和南门素枋，不作砖券。
    for x in (3678,3680):
        b.set(x,73,1723,'spruce_stairs[half=top,facing=north]')
        b.set(x,73,1725,'spruce_stairs[half=top,facing=south]')

    # 南门东余墙入宫门西山。末两格靠山起一档瓦，短木接山枋，不改下部墙身。
    b.set(3731,74,1744,'deepslate_tile_stairs[facing=east]')
    b.fill(3732,74,1744,3733,74,1744,'deepslate_tiles')
    b.set(3732,75,1744,'deepslate_tile_stairs[facing=east]')
    b.set(3733,75,1744,'dark_oak_log[axis=x]')

    # 西配殿东北角旧半瓦与横梁隔半格。承北山横枋，南梢接转廊旧柱。
    b.fill(3733,75,1713,3733,75,1715,'dark_oak_log[axis=z]')
    b.set(3733,75,1736,'dark_oak_log[axis=z]')

    # 五格旧阶不挪。两颊收半级，按南北两处原有折阶落差补足廊角进退。
    b.fill(3721,68,1721,3721,68,1727,'andesite')
    for z in (1721,1727):
        b.set(3721,69,z,'smooth_stone_slab')
    b.set(3732,69,1713,'smooth_stone_slab')
    b.set(3733,69,1735,'smooth_stone_slab')


def _curved_windows(b,x,z):
    """映清斋。样070-9-1周圈槛窗，弧段按圆的内外差集取连续窗槛。"""
    for j in range(-12,12):
        # 后半周收圆，前厅的两侧逐渐并入南廊。
        r=int(sqrt(12.5**2-j*j)) if j<0 else 11
        if j<0:
            b.water(x+r+1,z+j,x+16,z+j)
            if j<=-7:
                b.water(x-16,z+j,x-r-1,z+j)
        elif j<=3:
            b.water(x+r+1,z+j,x+16,z+j)
        for i in range(-r,r+1):
            a,c=x+i,z+j
            q=hypot(i,j) if j<0 else abs(i)
            if q>=9:
                b.fill(a,62,c,a,66,c,'stone_bricks')
                b.set(a,67,c,'polished_andesite' if (i-j)%4 else 'andesite')
                b.set(a,68,c,'smooth_stone')
            if j>=0:
                edge=abs(i)==9 and j<=9
                post=j in (0,5,9)
            else:
                edge=10<=q<11.35 and not (j==-1 and abs(i)==11) or (j==-1 and abs(i)==9)
                post=(not i or abs(i)==5 and j<=-9 or abs(i)==9 and j==-5)
            if not edge:
                continue
            b.set(a,69,c,'spruce_planks')
            if post:
                b.fill(a,70,c,a,75,c,WOOD)
                b.set(a,70,c,'polished_diorite')
                b.set(a,75,c,'dark_prismarine')
            else:
                b.fill(a,70,c,a,71,c,'mangrove_planks')
                b.set(a,71,c,'dark_oak_planks')
                b.fill(a,72,c,a,74,c,'white_stained_glass_pane')
                b.set(a,75,c,'dark_oak_log[axis=x]' if j<-6 else 'dark_oak_log[axis=z]')
            b.set(a,76,c,DARK)
    # 屋面在南端与廊相接，南山墙补透空格心和收边。
    for i in range(-9,10):
        h=76+round((14-abs(i))**1.3*.19)
        if h>76:
            b.fill(x+i,76,z+12,x+i,h-1,z+12,DARK if not i%3 else 'mangrove_planks')


def _round_room(g,u,v):
    """映清斋曲首，按平面图北端收半圆，取格时将斜轴略转正。"""
    b=g.b
    x,z=P(u,v)
    # 把两段廊接在南外檐，避免直廊穿进斋内。
    g.walk((1247,728),(1249,728.5),(1252.5,728.5),(1255,728.5))
    for j in range(-11,12):
        r = 9 if j>=0 else int(sqrt(max(0,121-j*j)))
        b.fill(x-r,70,z+j,x+r,76,z+j,'air')
        b.fill(x-r,69,z+j,x+r,69,z+j,'spruce_planks')
    for i in range(-13,14):
        for j in range(-14,14):
            k = hypot(i,j) if j<0 else abs(i)
            if k>13.8:
                continue
            h=76+round((14-k)**1.3*.19)
            b.set(x+i,h,z+j,'deepslate_tiles')
            b.set(x+i,h+1,z+j,'deepslate_tile_slab')
    # 样070-9-1。前厅中央设宝座，双瓶形罩在座前两旁。后半圈借槛窗看水。
    _curved_windows(b,x,z)
    for i in range(-9,10):
        for j in (0,9):
            if (j==9 and abs(i)<=2) or (j==0 and 4<=abs(i)<=6):
                continue
            if abs(i) in (3,7,9):
                b.fill(x+i,70,z+j,x+i,75,z+j,WOOD)
            else:
                b.fill(x+i,70,z+j,x+i,71,z+j,DARK)
                b.fill(x+i,72,z+j,x+i,74,z+j,'white_stained_glass_pane')
        b.set(x+i,75,z+9,'dark_oak_log[axis=x]')
    b.fill(x-2,70,z+1,x+2,70,z+2,DARK)
    b.fill(x-1,71,z+1,x+1,71,z+1,'dark_oak_stairs[facing=north]')
    b.fill(x-2,70,z+3,x+2,70,z+6,'red_carpet')
    # 曲首的第二座位背靠中隔槛窗，前向放射的栏杆止在曲窗内侧。
    b.fill(x-1,70,z-2,x+1,70,z-1,DARK)
    b.fill(x-1,71,z-1,x+1,71,z-1,'dark_oak_stairs[facing=south]')
    b.fill(x-1,71,z-2,x+1,71,z-2,'green_carpet')
    b.set(x,70,z-3,'dark_oak_stairs[facing=south]')
    for side in PAIR:
        # 外窄中宽，中间留三格通过，罩顶收颈。
        for k,r in enumerate((1,2,2,1,0,-1)):
            for j in range(-3,5):
                if abs(j)>r:
                    b.set(x+3*side,70+k,z+4+j,DARK if abs(j)==r+1 else 'dark_oak_fence')
        # 图上相对的圆光罩、八方罩各一。两种轮廓的左右次序依转正后的轴线推拟。
        for k,r in enumerate((1,2,2,2,1,0) if side>0 else (1,2,2,2,2,1)):
            for i in range(3,9):
                if abs(i-5)>r or not r:
                    b.set(x+i*side,70+k,z,DARK if k not in (0,5) else WOOD)
                else:
                    b.set(x+i*side,70+k,z,'air')
        for k in range(3):
            b.fill(x+side*(2+k),70,z-4-k,x+side*(2+k),70,z-5-k,'dark_oak_fence')
        # 栏头止于地平前，留一条从两侧进入后座的横向通道。
        b.fill(x+side*5,70,z-8,x+side*5,75,z-7,WOOD)
        b.fill(x+side*6,70,z+6,x+side*7,70,z+6,'dark_oak_slab[type=top]')
    b.fill(x-2,75,z+9,x+2,75,z+9,'blue_terracotta')
    b.plaque(x,75,z+10,'映清齋')
    b.fill(x-2,69,z+10,x+2,69,z+14,'spruce_planks')
    b.fill(x-2,70,z+10,x+2,73,z+14,'air')
    g.visit('映清斋',u,v+3.25,69)


def _yq_tower(b):
    """晴望楼五间，上下两层。样070-1标台高六尺，廊与楼相交处东西各出踏道。"""
    x,z=4720,1798
    hall(b,x,69,z,31,13,bays=5,levels=2,style='study',h=8,base=4,
         tile='gray',roof='xie',interior=False)
    # 撤通用楼前后正阶，改按北檐两肩登台。南面照复原画收平座，原柱外留窄栏。
    for i in PAIR:
        for j in range(4):
            for a in range(x-4,x+5):
                for h in range(69,73-j):
                    b.blocks.pop((a,h,z+i*(8+j)),None)
    b.fill(x-16,69,1788,x+16,71,1791,'stone_bricks')
    b.fill(x-16,72,1788,x+16,72,1791,'smooth_stone')
    b.fill(x-15,72,1789,x+15,72,1791,'spruce_planks')
    # 廊内侧槛窗透向庭中，正间留宽窗，次间窄窗。西端与水榭廊侧同式。
    b.fill(x-15,73,1788,x+15,73,1788,'stone_bricks')
    b.fill(x-15,74,1788,x+15,77,1788,'glass_pane')
    b.fill(x-15,78,1788,x+15,78,1788,'warped_planks')
    for j in (-12,-7,-2,2,7,12):
        b.fill(x+j,74,1788,x+j,77,1788,WOOD)
    b.fill(x-15,73,1805,x+15,73,1805,'mangrove_fence')
    for j in (-15,-9,-4,4,9,15):
        for c in (1788,1805):
            b.set(x+j,73,c,'smooth_stone')
            b.fill(x+j,74,c,x+j,78,c,'stripped_mangrove_log')
            b.set(x+j,79,c,'warped_planks')
    b.fill(x-16,79,1788,x+16,79,1788,'dark_oak_log[axis=x]')
    for c in range(1787,1792):
        b.fill(x-16,80,c,x+16,80,c,'deepslate_tiles' if c>=1788 else 'deepslate_tile_slab')
        if c>=1789:
            b.fill(x-15,80,c,x+15,80,c,'spruce_planks')
    # 五间高台通五格宽檐廊。横向升三格，另一级由地面到廊下。
    for i in PAIR:
        f='west' if i>0 else 'east'
        for j in range(1,5):
            a=x+i*(16+j)
            y=73-j
            b.fill(a,69,1788,a,max(69,y-1),1792,'stone_bricks')
            b.fill(a,y,1789,a,y,1791,'stone_brick_stairs[facing='+f+']' if j<4 else 'smooth_stone')
            h=80-j
            for c in (1788,1792):
                b.fill(a,y,c,a,y+1,c,'polished_andesite')
                b.set(a,h-1,c,'dark_oak_log[axis=x]')
                b.set(a,h,c,'deepslate_tiles')
            b.fill(a,h,1789,a,h,1791,'deepslate_tiles')
            b.set(a,h+1,1790,'deepslate_tile_slab')
        for c in (1788,1792):
            b.fill(x+20*i,71,c,x+20*i,74,c,WOOD)
        # 小院可由两头廊口上阶。从此处立视可辨台明高下。
        a=x+i*24
        b.fill(a-1,70,1788,a+1,73,1788,'air')
        b.fill(a-1,69,1787,a+1,69,1787,'stone_brick_stairs[facing=south]')
    # 楼北明间保留通门。不把西山与东尽间梯井当作外廊步口。
    b.fill(4718,78,1792,4722,78,1792,'black_terracotta')
    b.plaque(4720,78,1791,'晴望樓',facing='north')
    # 楼上正中宝座北向，背屏以折角收束，面前可望映清斋曲首。
    b.fill(4716,81,1797,4724,81,1800,'dark_oak_planks')
    b.fill(4719,81,1796,4721,81,1796,'spruce_stairs[facing=south]')
    b.fill(4717,82,1797,4723,82,1799,'yellow_carpet')
    b.fill(4719,82,1799,4721,82,1799,'dark_oak_stairs[facing=south]')
    b.fill(4716,82,1800,4724,85,1800,'red_terracotta')
    for a in (4716,4718,4722,4724):
        b.fill(a,82,1800,a,85,1800,'stripped_dark_oak_log')
    b.fill(4716,86,1800,4724,86,1800,'dark_oak_log[axis=x]')
    for a in (4716,4724):
        b.fill(a,82,1799,a,84,1799,'mangrove_planks')
        b.fill(a,82,1797,a,82,1798,'dark_oak_fence')
    # 尽间西端以短隔扇和坐榻收尾。两层中段都留东西走口。
    for y in (73,81):
        b.fill(4706,y,1794,4709,y,1799,'spruce_planks')
        b.fill(4707,y+1,1795,4709,y+1,1798,'light_gray_carpet')
        b.fill(4706,y+1,1794,4706,y+1,1799,'dark_oak_slab')
        b.fill(4710,y,1796,4710,y,1797,'spruce_stairs[facing=west]')
        b.fill(4711,y,1793,4711,y+3,1794,'spruce_planks')
        b.fill(4711,y,1799,4711,y+3,1800,'spruce_planks')
        b.fill(4711,y+4,1793,4711,y+4,1800,'dark_oak_log[axis=z]')
        b.fill(4726,y,1794,4729,y,1794,'dark_oak_slab[type=top]')
    b.fill(4727,74,1794,4728,74,1794,'light_gray_carpet')
    b.fill(4704,81,1788,4736,81,1788,'mangrove_fence')
    for a in (4704,4736):
        b.fill(a,81,1789,a,81,1791,'mangrove_fence')
    b.fill(4705,81,1791,4735,81,1791,'air')


def _yq_east(b):
    """月香水影。三间临水敞厅，西侧接廊，保留原东侧踏道和岸线。"""
    hall(b,4764,69,1776,19,9,bays=3,roof='juan',style='garden',
         facing='e',base=1,h=8,overhang=2,interior=False)
    # 撤西侧地面短阶，厅内廊下同标高。折廊内面槛窗，东面通厅。
    b.fill(4757,69,1773,4759,69,1779,'polished_andesite')
    b.fill(4756,70,1775,4756,73,1777,'air')
    b.fill(4755,69,1775,4755,69,1777,'stone_brick_stairs[facing=east]')
    for l,r in ((1767,1773),(1779,1785)):
        b.fill(4756,70,l,4756,70,r,'stone_bricks')
        b.fill(4756,71,l+1,4756,73,r-1,'light_gray_stained_glass_pane')
        for c in (l,(l+r)//2,r):
            b.fill(4756,71,c,4756,73,c,WOOD)
        # 面水一侧撤去实窗，留柱和低槛，设坐板朝东看水。
        b.fill(4768,70,l+1,4768,74,r-1,'air')
        b.fill(4768,70,l+1,4768,70,r-1,'mangrove_fence')
        b.fill(4768,71,l+1,4768,71,r-1,'mangrove_slab')
        b.fill(4765,70,l+2,4765,70,r-2,'spruce_stairs[facing=west]')
        b.fill(4761,70,l+1,4761,70,r-1,'dark_oak_slab')
    b.fill(4768,75,1774,4768,75,1778,'blue_terracotta')
    b.plaque(4769,75,1776,'月香水影',facing='east')


def _yq_west(b):
    """样070-1图25。三间南向益思堂，三间西向书屋与未题名的西厢相对。"""
    hall(b,4660,69,1768,21,11,bays=3,roof='juan',style='study',base=1,h=7,interior=False)
    hall(b,4644,69,1784,15,9,bays=3,roof='gable',style='study',base=1,
         facing='e',h=6,interior=False)
    hall(b,4680,69,1784,15,9,bays=3,roof='juan',style='study',base=1,
         facing='w',h=7,interior=False)
    # 两厢做法有别。东侧借后檐接晴望楼，以素槛墙挡内院，朝廊外开。
    b.fill(4685,69,1782,4687,69,1786,'smooth_stone')
    b.fill(4684,70,1783,4684,73,1785,'air')
    b.fill(4688,70,1783,4688,73,1785,'air')
    b.fill(4689,69,1783,4689,69,1785,'stone_brick_stairs[facing=west]')
    for l,r in ((1773,1778),(1778,1782),(1786,1788)):
        b.fill(4688,70,l,4688,70,r,'stone_bricks')
        b.fill(4688,71,l,4688,73,r,'light_gray_stained_glass_pane')
        for c in (l,r):
            b.fill(4688,71,c,4688,73,c,WOOD)
    for i in PAIR:
        c=1784+5*i
        b.fill(4677,70,c-1,4679,70,c+1,'spruce_planks')
        b.fill(4678,71,c-1,4679,71,c+1,'cyan_carpet')
        b.fill(4677,71,c-1,4677,71,c+1,'dark_oak_slab')
        b.fill(4681,70,c-1,4681,70,c+1,'dark_oak_slab[type=top]')
        b.fill(4683,70,c-1,4683,72,c+1,'bookshelf')
        b.fill(4641,70,c-1,4643,70,c+1,'spruce_planks')
        b.fill(4642,71,c-1,4643,71,c+1,'light_gray_carpet')
        b.fill(4647,70,c-1,4647,70,c+1,'spruce_slab')
        a=4660+7*i
        b.fill(a-2,70,1764,a+2,72,1764,'bookshelf')
        b.fill(a-1,70,1766,a+1,70,1766,'spruce_stairs[facing=north]')
        b.fill(a-2,70,1768,a+2,70,1768,'dark_oak_slab[type=top]')
        b.fill(a-1,71,1768,a+1,71,1768,'white_carpet')
        b.set(a+2*i,71,1768,'black_carpet')
    # 院路接三间书屋，收住折廊尽端，不替未题名的山墙安匾。
    b.fill(4650,68,1783,4674,68,1785,'andesite')
    b.fill(4659,68,1775,4661,68,1785,'andesite')
    b.fill(4658,69,1761,4662,69,1762,'smooth_stone')
    b.fill(4669,70,1772,4672,73,1773,'air')
    b.fill(4671,69,1771,4673,69,1773,'polished_andesite')


def _yq_north_range(b):
    """样070-1、展2。北列七间，两端各南出一小格。直廊在第五间东侧向南。"""
    hall(b,4637,69,1743,43,9,bays=7,roof='juan',style='study',base=1,
         h=7,overhang=2,interior=False)
    # 两梢各一间接入原分间，内侧开小窗，外侧以山墙接院墙。支屋脊瓦为推拟。
    for c in (4619,4655):
        side=1 if c==4619 else -1
        b.fill(c-3,69,1748,c+3,69,1753,'spruce_planks')
        b.fill(c-2,70,1747,c+2,74,1747,'air')
        for x in (c-3,c+3):
            b.fill(x,70,1748,x,70,1753,STONE)
            b.fill(x,71,1748,x,74,1753,'white_terracotta')
            b.fill(x,70,1753,x,74,1753,'stripped_warped_stem')
            b.fill(x,75,1748,x,75,1753,'spruce_log[axis=z]')
        b.fill(c+3*side,72,1749,c+3*side,73,1751,'white_stained_glass_pane')
        for x in range(c-2,c+3):
            b.set(x,70,1753,STONE)
            b.set(x,71,1753,'spruce_planks')
            b.fill(x,72,1753,x,74,1753,
                   'stripped_spruce_log' if x==c else 'white_stained_glass_pane')
        b.fill(c-3,75,1753,c+3,75,1753,'spruce_log[axis=x]')
        b.fill(c-2,70,1752,c+2,70,1752,'spruce_slab')
        for dx in range(-4,5):
            h=76+(4-abs(dx))//2
            b.fill(c+dx,h,1748,c+dx,h,1754,
                   'deepslate_tiles' if dx else 'polished_deepslate')
            if abs(dx)%2:b.fill(c+dx,h+1,1748,c+dx,h+1,1754,'deepslate_tile_slab')
            if h>76:b.fill(c+dx,76,1753,c+dx,h-1,1753,'dark_oak_planks')
            if abs(dx)==4:b.fill(c+dx,76,1755,c+dx,76,1755,'deepslate_tile_slab')
    # 北面不作对穿，留双扇采光。明间南出踏跺。背面留屋后散水。
    for x in range(4634,4641):
        b.set(x,69,1737,'air')
        b.set(x,70,1739,STONE)
        b.set(x,71,1739,'spruce_planks')
        b.fill(x,72,1739,x,74,1739,'stripped_spruce_log' if x==4637 else 'white_stained_glass_pane')
    for x in (4622,4628,4646,4652):
        b.fill(x,70,1740,x,74,1742,'bookshelf' if x in (4622,4652) else 'spruce_planks')
        b.fill(x,70,1745,x,74,1746,'spruce_planks')
        b.fill(x,74,1743,x,74,1744,'spruce_log[axis=z]')
    for c in (4625,4649):
        b.fill(c-1,70,1741,c+1,70,1741,'dark_oak_slab[type=top]')
        for x in (c-1,c+1):b.set(x,70,1741,'dark_oak_planks')
        b.set(c,71,1741,'white_carpet')
        b.set(c,70,1742,'spruce_stairs[facing=south]')
    # 室内的横梁和照明为游览推拟。避开过廊屋脊。
    for x in (4619,4625,4637,4649,4655):
        rear=x in (4619,4655)
        b.fill(x,75,1740,x,75,1752 if rear else 1746,'spruce_log[axis=z]')
        b.set(x,74,1750 if rear else 1743,'lantern[hanging=true]')
    # 外侧院墙绕回直廊，另一侧接益思堂北墙。短画处依通例留夹门，不挂牌。
    wall(b,4616,69,1754,4616,1763)
    wall(b,4616,69,1763,4645,1763)
    wall(b,4658,69,1754,4658,1762)
    b.fill(4658,69,1757,4658,71,1759,'air')
    b.fill(4658,69,1756,4658,71,1756,'stripped_dark_oak_log')
    b.fill(4658,69,1760,4658,71,1760,'stripped_dark_oak_log')
    b.fill(4658,72,1756,4658,72,1760,'dark_oak_log[axis=z]')
    # 院内散水、夹道踏石皆顺原地面。原来指向屋背的五格宽铺石只保留檐下。
    for x in range(4634,4639):
        for z in range(1730,1737):
            if b.get(x,68,z)==PAVING:b.set(x,68,z,'grass_block')
    for z in range(1732,1754):
        x=4659 if z<1737 else 4660
        b.set(x,68,z,PAVING if z%3 else 'andesite')
        b.set(x+1,68,z,'andesite' if z%4==1 else PAVING)
    b.fill(4649,68,1757,4662,68,1759,PAVING)
    b.fill(4636,68,1750,4638,68,1758,PAVING)
    b.fill(4636,68,1757,4644,68,1758,PAVING)


def _yq_five_links(b):
    """北屋廊转入益思堂西梢旁窄格。五跨取图25等分，台阶、槛窗依旧院标高落位。"""
    gallery(b,4647,69,1747,4647,1773)
    # 通式长廊分跨偏大。留梁脊及末一小间，在直段重新落柱、分窗。
    for x in (4645,4649):
        b.fill(x,70,1748,x,73,1762,'air')
        b.fill(x,74,1747,x,74,1763,'dark_oak_log[axis=z]')
    b.fill(4647,70,1747,4649,73,1747,'air')
    for z in (1747,1750,1753,1756,1759,1763):
        for x in (4645,4649):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,72,z,WOOD)
            b.set(x,73,z,'dark_prismarine')
        b.fill(4645,74,z,4649,74,z,'dark_oak_log[axis=x]')
    for z in (1748,1749,1751,1752,1754,1755,1760,1761,1762):
        b.set(4649,70,z,STONE)
        b.fill(4649,71,z,4649,73,z,'white_stained_glass_pane')
    for x,face in ((4644,'east'),(4650,'west')):
        b.fill(x,69,1757,x,69,1758,'stone_brick_stairs[facing='+face+']')
    # 与堂西侧相接的小格和南檐廊，保留屋内陈设及老柱。
    # 益思堂北门偏东。墙脚折西两格接北檐柱，避开柱前旧灯和明间。
    b.fill(4656,70,1762,4658,72,1762,'white_terracotta')
    b.fill(4657,73,1762,4658,73,1762,'dark_oak_log[axis=x]')
    b.fill(4659,69,1761,4662,69,1761,'stone_brick_stairs[facing=south]')
    b.fill(4645,70,1764,4645,74,1771,'white_terracotta')
    b.fill(4645,72,1766,4645,73,1769,'white_stained_glass_pane')
    b.fill(4649,70,1764,4649,73,1772,'air')
    b.fill(4650,70,1769,4650,73,1770,'air')
    b.fill(4645,69,1772,4670,69,1773,'spruce_planks')
    b.fill(4646,70,1772,4649,73,1773,'air')
    b.fill(4646,69,1774,4646,69,1774,'stone_bricks')
    b.fill(4646,68,1775,4649,68,1776,PAVING)
    b.fill(4648,69,1772,4651,69,1772,'spruce_planks')
    # 益思堂南檐的两次折转接陶嘉书屋。西边对称收口，院南一笔沿两厢接折廊。
    gallery(b,4648,69,1773,4648,1777)
    gallery(b,4674,69,1772,4674,1777)
    b.fill(4647,69,1774,4649,69,1774,'stone_bricks')
    b.fill(4647,70,1775,4649,73,1776,'air')
    b.fill(4673,70,1773,4675,73,1776,'air')
    b.fill(4673,69,1778,4674,69,1778,'stone_brick_stairs[facing=north]')
    # 西廊末间落在山面两柱之间。东边收至厢前，两条廊各由一处踏跺下院。
    b.fill(4647,70,1777,4647,73,1777,'air')
    b.set(4647,70,1778,'air')
    b.fill(4651,69,1775,4651,69,1776,'stone_brick_stairs[facing=west]')
    b.fill(4651,68,1775,4652,68,1782,PAVING)
    b.fill(4673,68,1779,4674,68,1782,PAVING)
    wall(b,4640,69,1792,4643,1795)
    wall(b,4643,69,1795,4684,1795)
    wall(b,4684,69,1795,4684,1792)


def _yq_square_cap(b):
    """样070-1载重檐四方亭一座。沿用照旷亭原柱、梁、下檐，不增楼层。"""
    x,z=4660,1724
    b.fill(x-2,78,z-2,x+2,83,z+2,'air')
    b.fill(x-2,78,z-2,x+2,78,z+2,'dark_oak_planks')
    for d in (-2,2):
        b.fill(x+d,79,z-2,x+d,80,z+2,'stripped_mangrove_log')
        b.fill(x-2,79,z+d,x+2,80,z+d,'stripped_mangrove_log')
        b.fill(x+d,81,z-3,x+d,81,z+3,'dark_prismarine')
        b.fill(x-3,81,z+d,x+3,81,z+d,'dark_prismarine')
    for d in (-2,2):
        b.fill(x+d,79,z-1,x+d,79,z+1,'spruce_planks')
        b.fill(x-1,79,z+d,x+1,79,z+d,'spruce_planks')
        b.fill(x+d,80,z-1,x+d,80,z+1,'dark_oak_log[axis=z]')
        b.fill(x-1,80,z+d,x+1,80,z+d,'dark_oak_log[axis=x]')
    for u in range(-4,5):
        for v in range(-4,5):
            r=max(abs(u),abs(v))
            y=82+(4-r)//2
            if abs(u)==abs(v):
                b.set(x+u,y,z+v,'polished_deepslate')
                b.set(x+u,y+1,z+v,'deepslate_tile_slab')
            else:
                b.set(x+u,y,z+v,'deepslate_tiles')
                if r%2:b.set(x+u,y+1,z+v,'deepslate_tile_slab')
    b.set(x,85,z,'polished_deepslate')
    b.set(x,86,z,'dark_oak_fence')


def _yq_courts(g):
    """样070-1。绕西院向南，接五间高台楼，再折回三间水榭。"""
    b=g.b
    _yq_square_cap(b)
    _yq_north_range(b)
    gallery(b,4660,69,1772,4686,1772)
    gallery(b,4686,69,1772,4686,1790)
    gallery(b,4686,69,1790,4699,1790)
    gallery(b,4741,69,1790,4752,1790)
    gallery(b,4752,69,1790,4758,1784)
    gallery(b,4758,69,1784,4758,1762)
    _yq_west(b)
    _yq_five_links(b)
    _yq_east(b)
    _yq_tower(b)


def _yq_returns162(b):
    """样070-1，内向槛窗，外侧敞。按已建的廊台边逐折收窗，不挪柱、不截两肩登楼踏道。"""
    def sash(a,c,axis='x'):
        if b.get(a,71,c)==WOOD:
            return
        b.set(a,70,c,STONE)
        # 留住内角上方的倒挂雀替。
        for y in range(71,74):
            if b.get(a,y,c) in (None,'air'):
                b.set(a,y,c,'light_gray_stained_glass_pane')
        if b.get(a,74,c) in (None,'air'):
            b.set(a,74,c,'dark_oak_log[axis='+axis+']')

    def jamb(a,c):
        b.set(a,70,c,'smooth_stone')
        b.fill(a,71,c,a,72,c,WOOD)
        b.set(a,73,c,'dark_prismarine')

    # 方亭南阶留尽原有三格，过阶才收西面第一框。
    jamb(4660,1732)
    for a,c in ((4660,1733),(4660,1734),(4661,1734)):
        sash(a,c,'z')
    # 方亭南转至曲首南檐，转角在台内侧回一格，使玻璃格心能正交相连。
    last=4661
    for c in range(1736,1753):
        a=min(i for i in range(4661,4675) if b.get(i,69,c)==STONE)
        if a!=last:
            sash(max(a,last),c if a<last else c-1,'z')
        sash(a,c,'z')
        last=a
    last=1752
    for a in range(4674,4757):
        c=max(j for j in range(1748,1766) if b.get(a,69,j)==STONE)
        for j in range(min(c,last),max(c,last)):
            sash(a if c>=last else a-1,j)
        sash(a,c)
        last=c
    # 东厅西侧接两道槛窗，门心对着院内的三格石踏。楼前廊口两侧收边。
    for c in (1765,1766):
        sash(4756,c,'z')
    for a in (4694,4698,4742,4746):
        jamb(a,1788)
    for a in (*range(4689,4694),*range(4747,4753)):
        sash(a,1788)
    for a,c in ((4752,1787),(4753,1787),(4753,1786),(4754,1786),(4754,1785),(4755,1785)):
        sash(a,c)
    jamb(4756,1774)
    # 曲首明间隔扇门收向两框，门中余三格。槛面与原地板齐平，保留额枋、前后两座和内罩。
    for a in (4752,4756):
        b.fill(a,70,1757,a,71,1757,'mangrove_planks')
        b.fill(a,72,1757,a,73,1757,'dark_oak_fence')
        b.set(a,74,1757,DARK)
    b.fill(4753,69,1757,4755,69,1757,'stripped_spruce_log[axis=x]')
    # 临水三间仍为敞厅。东西明间仅用齐地槛木收边，贯通庭阶、坐板之间及东阶。
    for a in (4760,4768):
        b.fill(a,69,1774,a,69,1778,'stripped_spruce_log[axis=z]')

def _jade_bridge(b):
    """样070-1七段折线，孔数另从《昔日的夏宫圆明园》页135。"""
    # 北往南三度偏西，中间两段稍向东回。落脚点沿用底图南北两岸。
    knots=((4604,1668),(4604,1675),(4600,1682),(4601,1690),
           (4598,1697),(4600,1705),(4596,1712),(4596,1718))
    mid={z:x for p,q in zip(knots,knots[1:]) for x,z in _trace(*p,*q)}
    # 两条稍长回折内各补一排。端部坐石岸，中间八排桩枕，合九孔。
    rows={z for x,z in knots}|{1686,1701}
    for z,x in sorted(mid.items()):
        # 桥畔旧的窄条水域两侧曾被整地算法夹成土埂。北端接阔河，
        # 南端逐渐收口。只定水面边界，床底与深浅仍交由地形生成。
        width=2 if z>=1716 else min(8,z-1664,1719-z)
        b.water(x-width,z,x+width,z)
        left=min(x,mid.get(z-1,x))-2
        right=max(x,mid.get(z-1,x))+2
        b.fill(left,68,z,right,68,z,'spruce_planks')
        for a in (left,right):
            b.set(a,67,z,'dark_oak_log[axis=z]')
            if 1668<z<1718:
                b.set(a,69,z,'dark_oak_fence')
        if x!=mid.get(z-1,x):
            # 错格转角各补上一步的栏边，仍留至少两格宽的净路。
            for a in (x-2,x+2,mid[z-1]-2,mid[z-1]+2):
                b.set(a,67,z,'dark_oak_log[axis=z]')
                b.set(a,69,z,'dark_oak_fence')
        if z in rows:
            b.fill(x-2,67,z,x+2,67,z,'dark_oak_log[axis=x]')
            b.fill(x-2,68,z,x+2,68,z,'stripped_spruce_log[axis=x]')
            for a in (x-2,x+2):
                b.set(a,69,z,'stripped_dark_oak_log')
                b.set(a,70,z,'dark_oak_slab')
            if z in (1668,1718):
                side=-1 if z==1668 else 1
                b.fill(x-3,61,z,x+3,67,z+side*2,STONE)
                b.fill(x-3,68,z+side,x+3,68,z+side,'smooth_stone')
            else:
                for a in (x-1,x+1):
                    b.fill(a,61,z,a,66,z,'spruce_log')


def _jade_two_bays(b,x,z,west):
    """西列及南折短屋。样070-1两格，旧式通用厅堂会把偶数间减为奇数。"""
    d=3 if west else 4
    hall(b,x,69,z,13,2*d+1,bays=1,facing='e' if west else 's',base=1,
         h=6,overhang=1,roof='gable',style='service',interior=False)
    def put(u,y,v,state):
        if west:
            b.set(x+v,y,z+u,state)
        else:
            b.set(x+u,y,z+v,state)
    # 平面只给出分格。按相邻两间错开槛窗与步口，
    # 西排背水的后檐只开窗，南屋北开东间，南开西间，下接石庭西廊。
    for side in PAIR:
        door=(3 if side>0 else None) if west else -side*3
        v=d*side
        for u in range(-5,6):
            if u==0:
                put(u,70,v,'andesite')
                for y in range(71,74):
                    put(u,y,v,'stripped_spruce_log')
            elif door is not None and abs(door-u)<=1:
                for y in (70,71,72):
                    put(u,y,v,'air')
                put(u,73,v,'dark_oak_fence')
            else:
                put(u,70,v,STONE)
                for y in (71,72,73):
                    put(u,y,v,'spruce_planks' if abs(u)==3 or
                        (door is not None and abs(door-u)==2) else 'white_stained_glass_pane')
            # 撤去居中踏步，顺各自步口下阶。
            if abs(u)<=3:
                put(u,69,v+2*side,'air')
        if door is not None:
            turn='west' if west else ('north' if side==1 else 'south')
            for u in range(door-1,door+2):
                put(u,69,v+2*side,'stone_brick_stairs[facing='+turn+']')
    for v in range(-d+1,d):
        if abs(v)>=2:
            for y in (70,71,72):
                put(0,y,v,'spruce_planks' if y==70 else 'dark_oak_fence')
        put(0,73,v,'dark_oak_log[axis='+('x' if west else 'z')+']')
    for a in (-3,3):
        for v in range(1-d,d):
            put(a,74,v,'dark_oak_log[axis='+('x' if west else 'z')+']')
        put(a,73,0,'lantern[hanging=true]')
    # 从背水的一面给小屋留临窗坐处。家具为用法示意。
    for u in (-4,-3,-2):
        put(u,70,1-d,
            'spruce_stairs[facing='+('west' if west else 'north')+']')


def _jade_annex_joinery(b):
    """样070-1西北附院。间线只定梁架，开扇与内檐落地罩为推拟。"""
    # 小门与折墙实际接在两排屋的角柱外。石门础与瓦脊两头循小门尺度，
    # 不把短墙再向北接死，也不在西屋与南折间另凿门。
    for z in (1535,1539):
        b.set(4548,69,z,'andesite')
        b.set(4548,74,z,'deepslate_tile_slab')
    # 庭院侧两处三间屋的窗心上提一格，借两侧开扇收窄明间。
    # 北排中心面对短院，东排背面由平廊进入，明间仍能前后对穿。
    for east in (False,True):
        def at(u,v):
            return (4561+v,1550+u) if east else (4557+u,1528+v)
        d=4 if east else 3
        for u in (-8,-7,-5,-4,4,5,7,8):
            x,z=at(u,-d if east else d)
            b.set(x,72,z,'white_stained_glass_pane')
        for v in (-d,d):
            for u in (-2,2):
                x,z=at(u,v)
                b.set(x,70,z,'spruce_planks')
                b.fill(x,71,z,x,72,z,'dark_oak_fence')
            for u in (-1,0,1):
                x,z=at(u,v)
                b.set(x,73,z,'dark_oak_fence')
        # 以原有柱网对缝，隔扇只收两边，正中留三格。遵照西两间用材。
        for u in (-3,3):
            for v in range(1-d,d):
                x,z=at(u,v)
                b.set(x,73,z,'dark_oak_log[axis='+('x' if east else 'z')+']')
                if abs(v)>1:
                    b.set(x,70,z,'spruce_planks')
                    b.fill(x,71,z,x,72,z,'dark_oak_fence')


def _jade_annex(b):
    """样070-1、图91西北小院，北三格，西二、东三，西折处另二。"""
    hall(b,4557,69,1528,19,7,bays=3,base=1,h=6,overhang=1,
         roof='gable',style='service',interior=False)
    hall(b,4561,69,1550,19,9,bays=3,facing='w',base=1,h=6,overhang=1,
         roof='gable',style='service',interior=False)
    _jade_two_bays(b,4545,1549,True)
    _jade_two_bays(b,4545,1565,False)
    # 北排西梢至西排前檐的短界，按小图的折线留院门。西侧外观不加匾。
    # 墙头抵柱外皮，停瓦于柱前，勿让披檐压入柱身或南折的槛窗。
    for u,v in ((1532,1535),(1539,1542)):
        wall(b,4548,69,u,4548,v,height=4)
    for v in (1535,1539):
        b.fill(4548,69,v,4548,72,v,'stripped_spruce_log')
    b.fill(4548,72,1535,4548,72,1539,'dark_oak_log[axis=z]')
    b.fill(4547,73,1535,4549,73,1539,'deepslate_tile_slab')
    b.fill(4548,73,1535,4548,73,1539,'deepslate_tiles')
    wall(b,4542,69,1556,4542,1560,height=4)
    b.fill(4543,68,1536,4553,68,1538,'andesite')
    b.fill(4550,68,1551,4554,68,1553,'andesite')
    b.fill(4547,68,1557,4553,68,1559,'andesite')
    # 东列靠中轴西廊，背面归入平廊，免得两层踏步反压走道。
    b.fill(4566,69,1548,4568,69,1552,'smooth_stone')
    # 图25西北小院门内折回一短墙，墙北绕入。位置由北排宽度与门记号换算。
    wall(b,4551,69,1536,4551,1542,height=4)
    wall(b,4549,69,1542,4551,1542,height=4)
    b.fill(4549,68,1534,4550,68,1538,'andesite')
    b.fill(4550,68,1534,4555,68,1535,'andesite')

    for a,c,axis in ((4550,1530,'x'),(4558,1554,'z')):
        for j in range(3):
            u,v=(a+j,c) if axis=='x' else (a,c+j)
            direction=('east','west') if axis=='x' else ('south','north')
            b.set(u,70,v,'spruce_slab[type=top]' if j==1 else
                  'spruce_stairs[half=top,facing='+direction[j//2]+']')


def _jade_axis(g):
    """宫门五间。七间正身与五间抱厦的通进深按样070-1批注一起算。"""
    b=g.b
    # 宫门南北步口。正北廊在门内横贯，门厅内不套用书房陈设。
    hall(b,4604,69,1652,37,15,bays=5,h=8,roof='juan',base=1,style='study',
         overhang=2,interior=False)
    b.fill(4586,69,1643,4622,69,1644,'smooth_stone')
    b.fill(4601,69,1643,4607,69,1646,'spruce_planks')
    b.fill(4601,75,1656,4607,75,1656,'dark_prismarine')
    b.plaque(4604,75,1657,'玉玲瓏')
    # 五间宫门左右次间用可辨的隔扇分格，左右梢间留槛窗。
    for side in PAIR:
        for z in (1645,1656):
            for i in range(5,11):
                x=4604+i*side
                b.set(x,70,z,'mangrove_planks')
                b.set(x,71,z,'stripped_mangrove_log[axis=x]')
                b.fill(x,72,z,x,74,z,'mangrove_planks' if i in (7,10) else 'white_stained_glass_pane')
        b.fill(4604+11*side,70,1647,4604+11*side,70,1654,'mangrove_planks')
        for z in (1647,1654):
            b.fill(4604+11*side,70,z,4604+11*side,76,z,WOOD)
        b.fill(4604+11*side,71,1648,4604+11*side,73,1653,'mangrove_fence')
    # 样070-1。后廊与两翼共用步口，门身约九格，南、北各留三格。
    # 两梢从内廊进，不据无签的两格臆定班房用途。
    for side in PAIR:
        for i in range(4,19):
            x=4604+side*i
            # 把后槛从旧后檐柱线向南退两格，复用门扇及槛窗。
            for y in range(70,75):
                b.set(x,y,1647,b.get(x,y,1645) or 'air')
            b.fill(x,70,1645,x,74,1645,'air')
            if i in (4,11,18):
                b.fill(x,70,1647,x,75,1647,WOOD)
                b.set(x,70,1647,'smooth_stone')
                b.fill(x,76,1645,x,76,1647,'spruce_log[axis=z]')
        x=4604+14*side
        b.fill(x-1,70,1647,x+1,73,1647,'air')
        for a in (x-2,x+2):
            b.fill(a,70,1647,a,74,1647,WOOD)
        b.fill(x-2,74,1647,x+2,74,1647,'dark_oak_log[axis=x]')
        b.fill(4604+4*side,75,1647,4604+18*side,75,1647,'dark_prismarine')
        b.fill(4604+11*side,70,1650,4604+11*side,73,1652,'air')
        b.fill(4604+11*side,74,1647,4604+11*side,74,1654,'mangrove_log[axis=z]')
        # 曲桥北枕到宫门一级踏步。两边沿岸收窄，止于原桥首石，不改桩或栏杆。
        b.fill(4604+3*side,68,1662,4604+3*side,68,1666,'smooth_stone')
    b.fill(4566,69,1645,4567,69,1646,STONE)
    for axes in ((4566,4570,4575,4581,4586),(4586,4593,4600,4608,4615,4622),
                 (4622,4626,4631,4635,4638)):
        # 廊的转角在西边原有廊顶下，东南面实墙仍收至夹道门。
        for z in (1642,1646):
            if axes[0]!=4566 and z==1646:continue
            for x in range(axes[0],axes[-1]+1):
                if x in axes:
                    b.set(x,70,z,'smooth_stone')
                    b.fill(x,71,z,x,72,z,WOOD)
                    b.set(x,73,z,'dark_prismarine')
                    b.set(x,74,z,'dark_oak_log[axis=x]')
                elif b.get(x,71,z)==WOOD:
                    b.fill(x,70,z,x,73,z,'air')
    for x in (4587,4593):
        b.fill(x,70,1646,x,73,1646,'air')
    for z in (1662,1666):
        b.fill(4602,68,z,4606,68,z,'andesite')
    # 样070-1，北廊五尺、正身三丈、抱厦一丈七尺、前廊五尺，折3、19、11、3格。
    # 后窗仍在 Z1568，避让窗床和供案。外柱进到原台唇，梁枋与灯一起前移。
    hall(b,4604,69,1578,55,25,bays=7,base=2,h=10,overhang=3,style='palace',interior=False)
    for x in range(4577,4632):
        for y in range(71,80):
            for z in range(1563,1566):
                part=b.blocks.get((x,y,z+1))
                if part is not None or (x,y,z) in b.blocks:
                    b.set(x,y,z,part or 'air')
            if y<79 and (x,y,1566) in b.blocks:
                b.set(x,y,1566,'air')
    # 抱厦前檐柱 Z1601，檐前留一格露台。原踏步、甬路不随柱行移动。
    from voxel import B
    porch=B()
    hall(porch,4604,69,1594,41,15,bays=5,base=2,h=9,overhang=2,
         roof='juan',style='palace',interior=False)
    for (x,y,z),part in porch.blocks.items():
        b.set(x,y,z+1 if y<=70 else z,part)
    for key,spans in porch._timber_routes.items():
        b._timber_routes.setdefault(key,[]).extend(spans)
    axes=(-20,-12,-5,5,12,20)
    for u in range(-19,20):
        x=4604+u
        b.fill(x,70,1585,x,70,1594,'spruce_planks')
        b.fill(x,71,1587,x,77,1593,'air')
        if u in axes:
            b.set(x,71,1587,'polished_andesite')
            b.fill(x,72,1587,x,78,1587,WOOD)
            b.set(x,78,1588,'dark_prismarine')
        if u in (-1,1):
            b.fill(x,71,1578,x,71,1598,'red_carpet')
    for z in (1587,1588):
        b.fill(4584,78,z,4624,78,z,'dark_prismarine')
        b.fill(4584,79,z,4624,79,z,'dark_oak_log[axis=x]')
    for u in (-16,-8,8,16):
        b.set(4604+u,77,1587,'lantern[hanging=true]')
    b.fill(4601,78,1568,4607,78,1568,'dark_prismarine')
    b.plaque(4604,78,1569,'正誼明道')
    # 两书同记殿供青玉山石观音一尊。位置及坐高未定，以西次间供案
    # 和单件青玉山子示意，不把雕像五官、铭款或实物尺度当作已知。
    x=4596
    b.fill(x-3,71,1570,x+3,71,1574,DARK)
    for a in (x-3,x+3):
        b.fill(a,72,1570,a,76,1570,WOOD)
        b.fill(a,72,1571,a,72,1573,'dark_oak_planks')
    b.fill(x-2,72,1570,x+2,75,1570,'red_terracotta')
    b.fill(x-3,76,1570,x+3,76,1570,'dark_oak_log[axis=x]')
    b.fill(x-2,72,1571,x+2,72,1573,'dark_oak_slab[type=top]')
    b.fill(x-1,73,1572,x+1,73,1572,'dark_prismarine')
    b.set(x-1,74,1572,'prismarine_brick_slab')
    b.set(x,74,1572,'prismarine_bricks')
    b.set(x,75,1572,'prismarine_brick_slab')
    for a in (x-2,x+2):
        b.set(a,73,1572,'lantern')
    # 咸丰八年六月题名所记，后卷东次间后檐床随栏杆两扇。
    # 只按部位、床及两片栏复意，栏朝向及织料未载。与林光澹碧罗汉床分开。
    b.fill(4610,71,1569,4614,71,1572,'dark_oak_planks')
    b.fill(4611,72,1569,4613,72,1572,'light_gray_carpet')
    for x in (4610,4614):
        b.fill(x,72,1569,x,72,1572,'dark_oak_fence')
        for z in (1569,1572):
            b.set(x,72,z,'stripped_spruce_log')
    b.fill(4611,71,1573,4613,71,1573,'spruce_stairs[facing=north]')
    # 样070-1北檐廊向西接边廊。主廊低一格，先平接，再从檐柱间上台。
    # 东边的夹缝仅容一级，避开原廊弯折的两根柱。
    gallery(b,4568,69,1566,4575,1566)
    b.fill(4575,70,1565,4575,70,1567,'stone_brick_stairs[facing=east]')
    b.fill(4633,69,1566,4633,69,1568,STONE)
    b.fill(4633,70,1566,4633,70,1568,'stone_brick_stairs[facing=west]')


def _jade_lane_returns(b):
    """样070-1。墙门以东的直廊从鹤安斋南檐至转角内柱，末格折向门屋。"""
    # 直廊不含横廊口。保留端梁、两道通枋、原脊和旧角柱，按图的十四格换掉等距内跨。
    rows=(1576,1581,1586,1590,1595,1599,1603,1607,1612,1617,1622,1627,1632,1636,1642)
    for z in range(1577,1641):
        for x in (4650,4654):
            if b.get(x,71,z)==WOOD:
                b.fill(x,70,z,x,73,z,'air')
        if b.get(4652,74,z)=='dark_oak_log[axis=x]':
            b.fill(4651,73,z,4653,74,z,'air')
    for j,z in enumerate(rows[1:],1):
        b.fill(4651,74,z,4653,74,z,'dark_oak_log[axis=x]')
        for x,d,face in ((4650,1,'west'),(4654,-1,'east')):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,72,z,WOOD)
            b.set(x,73,z,'dark_prismarine')
            b.set(x+d,73,z,'dark_oak_stairs[half=top,facing='+face+']')
        if j%2:
            b.set(4652,73,z,'lantern[hanging=true]')
    # 图25纵廊转南横廊，南墙与背墙端部留一个可走侧口。端间与压顶各收一格。
    for x in (4638,4650):
        b.set(x,70,1645,STONE)
        b.fill(x,71,1645,x,73,1645,'white_terracotta')
        b.set(x,74,1645,'dark_oak_log[axis=z]')
        b.fill(x,75,1645,x,75,1646,'deepslate_tiles')
        b.set(x,75,1647,'deepslate_tile_slab')
    b.set(4638,70,1641,STONE)
    b.fill(4638,71,1641,4638,73,1641,'white_terracotta')
    # Z1643 侧口横通两院。西廊背墙止于门柱，东廊开敞。南坡另接回外路。
    for x in (4638,4650):
        b.set(x,73,1643,'dark_oak_log[axis=z]')
    # 墙门只在两端廊之间压瓦。灰石柱脚和贴壁启扇推拟，保留净口五格。
    for x in (4641,4647):
        b.set(x,69,1646,'polished_andesite')
        b.fill(x,69,1644,x,72,1645,'mangrove_planks')
        b.set(x,71,1644,'stripped_mangrove_log[axis=z]')
    b.fill(4641,68,1646,4647,68,1646,'smooth_stone')
    # 样070-1门屋横廊两边各三跨。东尽端归柱，转角梁接南墙，保留侧廊口。
    b.set(4690,70,1642,'smooth_stone')
    b.fill(4690,71,1642,4690,72,1642,WOOD)
    b.set(4690,73,1642,'dark_prismarine')
    for x in (4654,4690):
        b.set(x,74,1645,'dark_oak_log[axis=z]')
        b.set(x,73,1643,'dark_oak_stairs[half=top,facing=north]')
        b.set(x,73,1645,'dark_oak_stairs[half=top,facing=south]')
    for x in (4637,4651,4693,4694):
        b.fill(x,75,1645,x,75,1646,'deepslate_tiles')
        b.set(x,75,1647,'deepslate_tile_slab')


def _jade_lane_joints181(b):
    """样070-1两翼各三间外另有角格。保留十四跨，侧口净宽、收阶和墙端嵌柱推拟。"""
    # 两座廊先占到横廊正中，末柱原落在通道中线。收进南墙内返一格，
    # 梁仍跨到旧角柱；外面不动墙门、门屋或南墙的花饰。
    for x,step,face in ((4638,4639,'west'),(4650,4649,'east')):
        b.fill(x,70,1644,x,72,1644,'air')
        b.set(x,73,1644,'dark_oak_log[axis=z]')
        b.set(x,70,1645,'smooth_stone')
        b.fill(x,71,1645,x,72,1645,WOOD)
        b.set(x,73,1645,'dark_prismarine')
        b.set(step,69,1642,'smooth_stone')
        b.set(step,69,1644,'stone_brick_stairs[facing='+face+']')
    # 西缘实墙前收掉死阶。东缘为明廊，仍可从北一跨进出。
    b.set(4639,69,1641,'air')
    # 东南尽间两块台面在两段廊基之外，南面墙头未接到东廊末柱。
    b.fill(4693,69,1645,4694,69,1645,STONE)
    b.set(4694,70,1645,STONE)
    b.fill(4694,71,1645,4694,73,1645,'white_terracotta')
    b.set(4693,74,1642,'dark_oak_log[axis=x]')
    for x in (4634,4694):
        b.set(x,74,1645,'dark_oak_log[axis=z]')


def _jade_court_gates(b):
    """图25东路南界，夹道止于墙门，东面另开鹤安斋门屋。"""
    # 两条纵廊在墙前各自折转。南墙随廊，不在夹道上接第三段穿廊顶。
    for lo,hi in ((4623,4640),(4648,4667),(4677,4694)):
        b.fill(lo,69,1646,hi,69,1646,STONE)
        b.fill(lo,70,1646,hi,73,1646,'white_terracotta')
        b.fill(lo,74,1646,hi,74,1646,'dark_oak_log[axis=x]')
    # 图24复原图用红扇白墙。墙上花饰图样难定，檐口从简。
    b.fill(4639,68,1643,4649,68,1645,'andesite')
    b.fill(4642,68,1641,4646,68,1650,'andesite')
    for a,side in ((4639,'west'),(4649,'east')):
        edge=a+(-1 if side=='west' else 1)
        b.fill(edge,69,1645,2*edge-a,69,1645,STONE)
        b.fill(a,69,1641,a,69,1643,'stone_brick_stairs[facing='+side+']')
    for x in (4641,4647):
        b.fill(x,69,1646,x,73,1646,WOOD)
        b.fill(x,69,1645,x,72,1645,'mangrove_planks')
    b.fill(4641,73,1646,4647,73,1646,'mangrove_log[axis=x]')
    b.fill(4639,74,1645,4649,74,1647,'deepslate_tile_slab')
    b.fill(4639,74,1646,4649,74,1646,'deepslate_tiles')
    b.fill(4639,75,1646,4649,75,1646,'deepslate_tile_slab')
    # 图24复原示意中西廊背墙收实，东廊露柱。夹道门之北可分别转入两边。
    for z in range(1577,1641):
        if b.get(4638,71,z)==WOOD:
            continue
        b.set(4638,70,z,STONE)
        b.fill(4638,71,z,4638,73,z,'white_terracotta')
        b.set(4638,74,z,'dark_oak_log[axis=z]')
    b.fill(4643,68,1575,4645,68,1642,'andesite')
    b.fill(4643,69,1575,4645,69,1575,'stone_brick_stairs[facing=north]')
    # 门屋两侧白墙上成组小花饰。仅示意框位，不能据复原图确定透孔与纹样。
    for x in (4627,4632,4637,4651,4656,4661,4665,4680,4684,4688,4692):
        b.set(x,72,1646,'cut_sandstone')
        b.set(x,72,1647,'birch_button[face=wall,facing=south]')
    # 第49、50版坡面盖住旧阶。收平埋阶，向南延至实岸，北上一级接墙门。
    b.fill(4643,68,1651,4645,68,1664,'andesite')
    b.fill(4643,67,1661,4645,67,1665,'andesite')
    b.fill(4643,68,1665,4645,68,1665,'stone_brick_stairs[facing=north]')
    b.fill(4643,67,1666,4646,67,1666,'andesite')
    # 门屋南北柱距六格，南面两扇推开，保留五格净口。两梢门旁以框接廊，
    # 侧口所在与宽度按通行推定，不把檐廊堵在整片山墙前。
    gate(b,4672,69,1644,w=9,d=7)
    for x in (4668,4676):
        b.fill(x,70,1643,x,73,1645,'air')
        for z in (1642,1646):
            b.fill(x,70,z,x,74,z,WOOD)
        b.fill(x,74,1643,x,74,1645,'dark_oak_log[axis=z]')
    for x in (4669,4675):
        b.fill(x,70,1646,x,73,1647,'mangrove_planks')
        b.set(x,72,1647,'stripped_mangrove_log[axis=x]')
    b.fill(4669,74,1647,4675,74,1647,'mangrove_log[axis=x]')


def _jade_hip(b,x,z,r,e,well=0):
    """方亭四坡攒尖。下檐在内柱圈前收住，重檐下不开楼层。"""
    for i in range(-r,r+1):
        for j in range(-r,r+1):
            k,l=max(abs(i),abs(j)),min(abs(i),abs(j))
            if k<well:
                continue
            lift=max(0,l-r+2)
            step=r-k+max(0,r-k-2)+lift
            y=e+step//2
            ridge=k==l
            a,c=x+i,z+j
            b.set(a,y-1,c,'dark_oak_planks' if k==r else 'deepslate_tiles')
            b.set(a,y,c,'polished_deepslate' if ridge else
                  'deepslate_tiles' if step%2 else 'deepslate_tile_slab')
            if ridge:
                b.set(a,y+1,c,'polished_deepslate_slab')
    if not well:
        apex=e+r-1
        b.set(x,apex+1,z,'polished_deepslate')
        b.set(x,apex+2,z,'polished_blackstone_wall')
        b.set(x,apex+3,z,'polished_deepslate_slab')


def _jade_gull(b):
    """狎鸥亭。样070-1、070-7内外两方框及贴南的横廊。"""
    x,z=4672,1488
    b.fill(x-7,68,z-7,x-6,68,z-7,STONE)
    b.fill(x-7,69,z-7,x+7,69,z+7,'smooth_stone')
    b.fill(x-6,69,z-6,x+6,69,z+6,STONE)
    b.fill(x-4,69,z-4,x+4,69,z+3,'spruce_planks')
    b.fill(x-2,69,z+8,x+2,69,z+8,'stone_brick_stairs[facing=north]')
    # 东西伸至横廊头，亭内北柱距北檐二格，南柱让过廊道。
    for r,t,v,y in ((6,-6,6,75),(4,-4,3,80)):
        for i in (-r,r):
            a=x+i
            for j in (t,v):
                c=z+j
                b.set(a,70,c,'smooth_stone')
                b.fill(a,71,c,a,y-1,c,WOOD)
                b.set(a,y-1,c,'dark_prismarine')
                b.fill(x-r,y,z+j,x+r,y,z+j,'dark_oak_log[axis=x]')
                b.fill(x-r+1,y-1,z+j,x+r-1,y-1,z+j,'mangrove_planks')
                b.set(a+(1 if i>0 else -1),y-1,c,
                      'dark_oak_stairs[half=top,facing='+('west' if i>0 else 'east')+']')
            b.fill(a,y,z+t,a,y,z+v,'dark_oak_log[axis=z]')
            b.fill(a,y-1,z+t+1,a,y-1,z+v-1,'mangrove_planks')
    # 上檐内柱穿下檐，楣下通空。四边坐槛在北侧与两厢，西南、东南留穿廊口。
    for i in PAIR:
        a=x+i*6
        b.fill(a,70,z-5,a,70,z+1,'dark_oak_fence')
        b.fill(a-i,70,z-4,a-i,70,z+1,
               'spruce_stairs[facing='+('east' if i>0 else 'west')+']')
        b.fill(x+i*4,70,z+6,x+i*5,70,z+6,'dark_oak_fence')
        b.fill(x+i*4,75,z-6,x+i*4,75,z+6,'dark_oak_log[axis=z]')
        b.fill(x+i*4,76,z-6,x+i*4,76,z+6,'dark_oak_planks')
        b.fill(x-6,75,z+i*4,x+6,75,z+i*4,'dark_oak_log[axis=x]')
        b.fill(x-6,76,z+i*4,x+6,76,z+i*4,'dark_oak_planks')
        b.fill(x-4,80,z+i,x+4,80,z+i,'dark_oak_log[axis=x]')
    b.fill(x-5,70,z-6,x+5,70,z-6,'dark_oak_fence')
    b.fill(x-4,70,z-5,x+4,70,z-5,'spruce_stairs[facing=north]')
    b.fill(x,80,z-3,x,80,z+2,'dark_oak_log[axis=z]')
    b.set(x,79,z,'cut_sandstone')
    b.set(x,78,z,'lantern[hanging=true]')
    b.fill(x-3,74,z+6,x+3,74,z+6,'dark_prismarine')
    b.plaque(x,74,z+7,'狎鷗亭')
    for side in PAIR:
        b.set(x+side*4,74,z+5,'lantern[hanging=true]')
    _jade_hip(b,x,z,8,76,5)
    _jade_hip(b,x,z,6,81)


def _jade_hean(b):
    """鹤安斋。样070-1正身五间，接北抱厦三间。两侧庑廊止于山面。"""
    hall(b,4672,69,1570,37,13,bays=5,base=1,h=8,overhang=2,style='garden',
         roof='juan',interior=False)
    hall(b,4672,69,1560,23,9,bays=3,base=1,h=8,overhang=2,style='garden',
         roof='juan',facing='n',interior=False)
    # 后卷对缝。南、北步口和两檐廊各自见柱，共缝下不重复生台阶。
    b.fill(4655,69,1565,4689,69,1572,'spruce_planks')
    b.fill(4662,69,1557,4682,69,1566,'spruce_planks')
    b.fill(4662,70,1564,4682,75,1564,'air')
    for x in (4661,4668,4676,4683):
        b.set(x,70,1564,'smooth_stone')
        b.fill(x,71,1564,x,75,1564,WOOD)
    b.fill(4661,75,1564,4683,75,1564,'dark_prismarine')
    b.fill(4661,76,1564,4683,76,1564,'dark_oak_log[axis=x]')
    # 样070-1后檐有短密线。两次间设亮槅，居中敞开，东梢留出侧面转身处。
    for side in PAIR:
        for k in range(5,11):
            x=4672+side*k
            b.fill(x,70,1567,x,71,1567,'mangrove_planks')
            b.fill(x,72,1567,x,74,1567,'white_stained_glass_pane' if k in
                   (5,6,9,10) else 'mangrove_log')
            b.fill(x,70,1573,x,71,1573,'mangrove_planks')
            if k in (7,8):
                b.fill(x,72,1573,x,74,1573,WOOD)
        for x in (4672+side*4,4672+side*11):
            b.fill(x,70,1567,x,74,1567,WOOD)
        b.fill(4672+side*4,75,1567,4672+side*11,75,1567,'mangrove_log[axis=x]')
        # 两翼门廊在山面外转到南檐，柱间仍能直穿。另保留外梢经侧口直入的路线。
        x=4672+18*side
        b.fill(x,70,1570,x,74,1572,'air')
        b.fill(x,75,1570,x,75,1572,'dark_oak_log[axis=z]')
        for z in (1569,1573):
            b.fill(x,70,z,x,74,z,WOOD)
        for k in (19,20,21):
            b.fill(4672+side*k,69,1570,4672+side*k,69,1576,'smooth_stone')
        # 短坐槛取意。后抱厦三间及南廊不安无据的屏画与供设。
        a=4672+7*side
        b.fill(a-2,70,1557,a+2,70,1557,'spruce_stairs[facing=north]')
        for z in (1560,1570):
            b.fill(4672+side*4,76,z,4672+side*11,76,z,'dark_oak_log[axis=x]')
            b.set(a,75,z,'lantern[hanging=true]')
    # 东西檐廊与南檐接缝处归平。南明间束窄至五格，留两侧折扇。
    for x in (4652,4692):
        b.fill(x-1,70,1573,x+1,73,1575,'air')
        b.fill(x-1,74,1574,x+1,74,1574,'dark_oak_log[axis=x]')
    b.fill(4652,69,1575,4692,69,1575,'smooth_stone')
    for x in (4669,4675):
        b.fill(x,70,1573,x,74,1573,'mangrove_planks')
        b.fill(x,72,1573,x,73,1573,'mangrove_fence')
    b.fill(4669,75,1573,4675,75,1573,'dark_prismarine')
    b.plaque(4672,75,1574,'鶴安齋')


def _jade_stones(b):
    """西院石庭，样070-1分西南小团与东北长簇。石眼、高低及阴阳面推拟。"""
    # 两座石根沿用原位。薄脊由厚腹旁挑出，错开两边石眼，避免同一断面平移。
    _pierced_stone(b,4549,1592,69,(' ##### ','##..##+',' +#..##','  #### ',
                                 ' +#..#+',' ##.## ','  ###  ','   ##+ ','    +  '))
    _pierced_stone(b,4561,1590,69,('#####  ','##..## ','#####++',' +#..##',
                                 '  ##.#+','   ##+ ','   +   '))
    # 西石前俯，南脚曲折另落一石。东石向西南退接一短脊，中间供南北穿行。
    for x,z,rows in (
        (4548,1595,(' ##+ ','##.##','+### ','  +  ')),
        (4559,1593,(' +## ','##.##',' ##+ ','  #  ')),
        (4562,1588,('### ',' +##','  + '))):
        for h,row in enumerate(rows):
            for i,ch in enumerate(row):
                if ch not in '#+':
                    continue
                u=x+i-len(row)//2
                b.fill(u,69+h,z-(ch=='#'),u,69+h,z,
                       ('andesite','stone','tuff','stone')[(h+2*i+x)%4])
    for a,y,c in ((4548,73,1591),(4549,76,1591),(4552,72,1592),
                  (4548,72,1594),(4560,72,1590),(4563,73,1589),(4559,72,1593)):
        if b.get(a,y,c) is None and b.get(a,y-1,c):
            b.set(a,y,c,'andesite_slab')
    # 从堂西侧与亭东侧交错看南墙脚石，勿将穿眼打穿院墙。
    for x in (4551,4552,4553):
        for z in range(1624,1634):
            for y in (71,72):
                if b.get(x,y,z) in ('andesite','tuff','stone','cobblestone','mossy_cobblestone'):
                    b.set(x,y,z,'air')
    # 西低东高，两片薄石在石眼上方搭接。亭中斜望南墙，留出照光的空隙。
    b.fill(4551,73,1628,4554,73,1628,'andesite')
    b.fill(4552,73,1629,4554,73,1629,'stone')
    b.fill(4551,74,1628,4553,74,1628,'andesite_slab')
    b.set(4552,74,1629,'tuff')
    b.fill(4555,75,1628,4556,75,1629,'stone')
    b.set(4556,76,1628,'andesite_slab')


def _jade_sidewalk(b):
    """样070-1。西北折屋前檐留廊，往南隔小天井，下段沿石庭西界至方亭。"""
    # 南折两格贴着揽景室后廊的西端。槛窗北收两格，外檐只留三柱。
    for x in range(4540,4551):
        if x==4545:
            continue
        for y in range(70,74):
            b.set(x,y,1567,b.get(x,y,1569) or 'air')
            b.set(x,y,1569,'air')
    for x in (4539,4551):
        b.fill(x,70,1568,x,73,1568,'air')
        b.set(x,70,1569,'smooth_stone')
        b.fill(x,71,1569,x,73,1569,'stripped_spruce_log')
    b.fill(4545,70,1567,4545,73,1567,'stripped_spruce_log')
    b.fill(4545,70,1568,4545,73,1568,'air')
    # 此处地盘仅西侧一线，南口才有横廊。不把贴墙的露明小径做成通长屋面。
    wall(b,4541,69,1570,4541,1579,height=5)
    b.fill(4542,69,1570,4543,69,1580,'smooth_stone')
    b.fill(4543,69,1573,4543,69,1577,'stone_brick_stairs[facing=west]')
    b.fill(4544,68,1571,4550,68,1578,'andesite')
    gallery(b,4542,69,1580,4542,1619,width=3)
    gallery(b,4542,69,1581,4552,1581,width=3)
    gallery(b,4542,69,1597,4548,1597,width=3)
    # 西廊两柱心距取二格。按地盘十段分配额枋，将余长摊入南段。
    b.fill(4541,70,1580,4543,74,1618,'air')
    for z in (1580,1596):
        end=4552 if z==1580 else 4548
        b.fill(4543,70,z,end,74,z+2,'air')
        b.fill(4543,74,z,end,74,z,'dark_oak_log[axis=x]')
        b.fill(4543,74,z+2,end,74,z+2,'dark_oak_log[axis=x]')
        b.fill(4544,70,z,end-1,73,z,'white_terracotta')
        b.fill(4544,70,z+2,end-1,70,z+2,'mangrove_fence')
        for x in ((4547,4552) if z==1580 else (4548,)):
            for k in (z,z+2):
                b.set(x,70,k,'smooth_stone')
                b.fill(x,71,k,x,73,k,WOOD)
            b.fill(x,74,z,x,74,z+2,'dark_oak_log[axis=z]')
    for x in (4541,4543):
        b.fill(x,74,1580,x,74,1618,'dark_oak_log[axis=z]')
        b.fill(x,70,1580,x,70,1618,'mangrove_fence')
        for z in (1580,1582,1585,1589,1593,1596,1598,1603,1608,1613,1619):
            if z<1619:
                b.set(x,70,z,'smooth_stone')
                b.fill(x,71,z,x,72,z,WOOD)
                b.set(x,73,z,'dark_prismarine')
            b.fill(4541,74,z,4543,74,z,'dark_oak_log[axis=x]')
    for z in (1581,1597):
        b.set(4543,70,z,'air')
    for z in (1589,1598,1608,1613):
        b.set(4542,73,z,'lantern[hanging=true]')
    for z in (1586,1614):
        b.fill(4543,70,z,4543,70,z+1,'air')
        b.fill(4544,69,z,4544,69,z+1,'stone_brick_stairs[facing=west]')
    # 揽景室东梢廊线接中路西廊，保持原往石庭的步口。
    b.fill(4565,69,1580,4565,69,1592,'smooth_stone')
    b.fill(4565,74,1580,4565,74,1592,'dark_oak_log[axis=z]')
    b.fill(4564,75,1581,4564,75,1592,'deepslate_tile_slab')
    b.fill(4565,75,1580,4565,75,1592,'deepslate_tiles')
    for z in (1582,1588,1592):
        b.set(4565,70,z,'smooth_stone')
        b.fill(4565,71,z,4565,73,z,WOOD)
        b.fill(4565,74,z,4566,74,z,'dark_oak_log[axis=x]')


def _jade_reading(b):
    """揽景室题签在东，两格共用前后廊。西边另见廊线，不并作第三间。"""
    hall(b,4558,69,1576,13,13,bays=1,base=1,h=8,overhang=1,roof='juan',
         style='study',interior=False)
    # 用两列槛窗定内外，匾仍在原西间步口。北檐前给附院横路留出一格。
    b.fill(4552,70,1570,4564,75,1582,'air')
    b.fill(4552,69,1568,4564,69,1569,'air')
    b.fill(4552,69,1584,4564,69,1584,'air')
    for z in (1570,1572,1580,1582):
        b.fill(4552,76,z,4564,76,z,'dark_oak_log[axis=x]')
        b.fill(4552,75,z,4564,75,z,'dark_prismarine')
        for x in (4552,4558,4564):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,74,z,WOOD)
        if z in (1570,1582):
            b.fill(4559,70,z,4563,70,z,'mangrove_fence')
            continue
        for x in (4553,4557):
            b.fill(x,70,z,x,74,z,'mangrove_planks')
            b.fill(x,72,z,x,73,z,'mangrove_fence')
        b.fill(4554,74,z,4556,74,z,'dark_oak_fence')
        b.fill(4559,70,z,4563,71,z,'spruce_planks')
        b.fill(4559,72,z,4563,74,z,'white_stained_glass_pane')
        b.fill(4561,72,z,4561,74,z,'mangrove_log')
    for x in (4552,4564):
        b.fill(x,70,1573,x,75,1579,'white_terracotta')
        b.fill(x,76,1570,x,76,1582,'dark_oak_log[axis=z]')
    b.fill(4554,69,1570,4556,69,1570,'stone_brick_stairs[facing=south]')
    b.fill(4554,69,1584,4556,69,1584,'stone_brick_stairs[facing=north]')
    # 外檐西间额枋让开内檐旧匾的正视线。
    b.fill(4553,75,1582,4557,75,1582,'air')
    b.fill(4553,76,1582,4557,76,1582,'dark_prismarine')
    b.plaque(4555,75,1581,'攬景室')
    # 两间相通，槅扇及案几为意译，不指定所藏。
    b.fill(4558,75,1573,4558,75,1579,'dark_oak_log[axis=z]')
    for z in (1573,1574,1578,1579):
        b.set(4558,70,z,'mangrove_planks')
        b.fill(4558,71,z,4558,74,z,'mangrove_fence' if z in (1573,1579) else WOOD)
    for x in (4555,4561):
        b.fill(x,76,1572,x,76,1580,'dark_oak_log[axis=z]')
        b.set(x,75,1576,'lantern[hanging=true]')
    b.fill(4560,70,1573,4562,72,1573,'bookshelf')
    b.fill(4560,70,1578,4562,70,1578,'dark_oak_slab[type=top]')
    b.set(4560,71,1578,'potted_bamboo')
    b.set(4561,70,1576,'spruce_stairs[facing=north]')


def _jade_rice(b):
    """三间堂南槛后收，北面西梢凸一格，由贴山短廊接入西廊。"""
    hall(b,4556,69,1604,17,9,bays=3,base=1,h=7,overhang=1,roof='juan',
         style='study',interior=False)
    for x in range(4549,4564):
        if x in (4553,4559):
            b.fill(x,70,1606,x,74,1606,WOOD)
            continue
        for y in range(70,75):
            b.set(x,y,1606,b.get(x,y,1608) or 'air')
            b.set(x,y,1608,'air')
    for x in (4548,4564):
        b.fill(x,70,1607,x,74,1607,'air')
        b.fill(x,70,1606,x,74,1606,WOOD)
    b.fill(4548,75,1606,4564,75,1606,'dark_oak_log[axis=x]')
    b.fill(4553,75,1608,4559,75,1608,'dark_prismarine')
    b.plaque(4556,75,1609,'稻和堂')
    # 西次间后伸五格宽、四格深，北开槛窗。收山、短接檐及透扇取近。
    b.fill(4548,69,1596,4553,69,1599,'spruce_planks')
    for x in (4548,4553):
        b.fill(x,70,1596,x,74,1596,WOOD)
        b.fill(x,70,1598,x,74,1598,WOOD)
        b.fill(x,74,1596,x,74,1600,'dark_oak_log[axis=z]')
    b.fill(4549,70,1596,4552,70,1596,'spruce_planks')
    b.fill(4549,71,1596,4552,73,1596,'white_stained_glass_pane')
    # 中扇支起，近看石脚和揽景室西折廊。
    b.fill(4550,71,1596,4551,72,1596,'air')
    b.fill(4550,73,1596,4551,73,1596,'mangrove_fence')
    b.fill(4548,74,1596,4553,74,1596,'dark_oak_log[axis=x]')
    for z in (1597,1599):
        b.fill(4553,70,z,4553,73,z,'white_terracotta')
    b.fill(4548,70,1599,4548,73,1599,'white_terracotta')
    b.fill(4549,70,1600,4552,74,1600,'air')
    b.fill(4549,74,1600,4552,74,1600,'dark_oak_log[axis=x]')
    for x in range(4547,4555):
        d=min(x-4547,4554-x)
        b.fill(x,75,1596,x,75,1599,'dark_oak_planks')
        b.fill(x,75+d//2,1595,x,75+d//2,1599,
               'deepslate_tile_slab' if d%2==0 else 'deepslate_tiles')
    b.fill(4550,77,1595,4551,77,1599,'polished_deepslate_slab')
    b.set(4551,74,1598,'lantern[hanging=true]')
    # 西间让开后进通路，东窗仍设一案。额位与原题不变。
    b.fill(4549,70,1602,4549,70,1604,'spruce_stairs[facing=west]')
    b.set(4560,70,1602,'dark_oak_stairs[half=top,facing=east]')
    b.set(4561,70,1602,'dark_oak_slab[type=top]')
    b.set(4562,70,1602,'dark_oak_stairs[half=top,facing=west]')
    b.set(4560,71,1602,'potted_bamboo')
    b.set(4561,70,1604,'spruce_stairs[facing=south]')


def _jade_west_end(b):
    """样070-1西庭单线接南折两间屋的廊端。北头折两格就原角柱，南端抵横廊。"""
    # 前檐和沿墙小径错两格。墙头借廊额收口，不在过道叠第二道瓦帽。
    b.fill(4540,70,1569,4541,70,1569,'stone_bricks')
    b.fill(4540,71,1569,4541,73,1569,'white_terracotta')
    b.fill(4540,68,1569,4541,68,1569,'stone_bricks')
    b.fill(4541,68,1570,4541,68,1580,'stone_bricks')
    # 西山廊口临台边，以低栏止在两柱之间。北檐前横路、南下廊心均保留。
    b.set(4539,70,1568,'spruce_fence')


def _jade_annex_frame180(b):
    """样070-1西两间、南折两间。间线与前廊取地盘，梁架和廊端踏石依旧柱位推拟。"""
    # 两间各在缝上补一道抬梁。原有低枋止于内槽，南屋还须越过槛窗，落在外檐柱头。
    b.fill(4543,74,1549,4547,74,1549,'dark_oak_log[axis=x]')
    b.fill(4545,74,1562,4545,74,1568,'dark_oak_log[axis=z]')
    # 原灯梁两侧的内檐枋接至山架，保留前廊净宽和西间通口。
    for lo,hi in ((4540,4541),(4543,4544),(4546,4547),(4549,4550)):
        b.fill(lo,74,1567,hi,74,1567,'dark_oak_log[axis=x]')
    for a in (-3,0,3):
        b.set(4545,75,1549+a,'spruce_log[axis=y]')
        b.set(4545+a,75,1565,'spruce_log[axis=y]')
    # 东端已开向石径。用原低坪上的一格收阶，不凿山墙，不压揽景室北阶。
    b.set(4552,69,1568,'stone_brick_stairs[facing=west]')


def _jade_west(g):
    """样070-1西跨院。北排转两侧短屋，揽景室与稻和堂分据两院北面。"""
    b=g.b
    # 南门内廊落地、西折入廊均取柱间净宽，去掉嵌在平廊中的重叠踏步。
    b.fill(4601,69,1643,4607,69,1643,'smooth_stone')
    b.fill(4604,69,1641,4608,69,1641,'stone_brick_stairs[facing=south]')
    b.fill(4571,69,1621,4571,69,1623,'stone_brick_stairs[facing=west]')
    _jade_annex(b)
    _jade_annex_joinery(b)
    _jade_sidewalk(b)
    _jade_reading(b)
    _jade_west_end(b)
    _jade_annex_frame180(b)
    _jade_rice(b)
    # 亭北廊贴西柱进，东口正对石山。廊顶止于北檐，不能把第二行
    # 廊柱推到亭子中央。南、西栏前设坐凳，东面留步口望湖石。
    # 平台全收在曲墙内。北接廊地坪，东落三步宽单阶，不在南墙内另伸踏跺。
    b.fill(4539,69,1618,4547,69,1626,'smooth_stone')
    b.fill(4540,69,1619,4546,69,1625,STONE)
    for x in (4540,4546):
        b.fill(x,75,1619,x,75,1625,'dark_oak_log[axis=z]')
        for z in (1619,1625):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,73,z,WOOD)
            b.set(x,74,z,'dark_prismarine')
            b.fill(4540,75,z,4546,75,z,'dark_oak_log[axis=x]')
    b.fill(4540,70,1620,4540,70,1624,'dark_oak_fence')
    b.fill(4546,70,1620,4546,70,1624,'dark_oak_fence')
    b.fill(4543,75,1619,4543,75,1625,'dark_oak_log[axis=z]')
    b.fill(4540,75,1622,4546,75,1622,'dark_oak_log[axis=x]')
    b.set(4543,74,1622,'lantern[hanging=true]')
    b.fill(4541,69,1617,4543,69,1619,'smooth_stone')
    b.fill(4541,70,1619,4545,74,1619,'air')
    for x in range(4541,4546):
        b.set(x,70,1624,'spruce_stairs[facing=south]')
    b.fill(4541,70,1620,4541,70,1623,'spruce_stairs[facing=west]')
    b.fill(4546,70,1621,4546,71,1623,'air')
    b.fill(4547,69,1621,4547,69,1623,'stone_brick_stairs[facing=west]')
    b.fill(4548,68,1614,4549,68,1623,'andesite')
    # 朝晖亭四角单檐，西偏一路廊柱入亭，与狎鸥亭的两重檐分开。
    _jade_hip(b,4543,1622,5,76)
    b.fill(4541,70,1625,4545,70,1625,'dark_oak_fence')
    # 西南角院墙转弧旁和南墙东尽处另各有小石符号，主峰向南让开亭东。
    for a,c,rows in ((4543,1630,('#### ','##.##',' ### ',' +   ')),
                     (4563,1634,('###','##+',' # '))):
        for j,row in enumerate(rows):
            for i,ch in enumerate(row):
                if ch in '#+':
                    u=a+i-len(row)//2
                    b.fill(u,69+j,c-(ch=='#'),u,69+j,c,
                           ('andesite','tuff','stone')[(i+j)%3])
    g.fence((1199,694.75),(1199,696),(1200.5,696),(1201.5,697),(1205,697))
    # 从主廊外侧依次下到北夹院、石庭和亭前，西侧留第二条檐下路。
    for c in (1537,1569,1586,1614):
        b.fill(4565,69,c-1,4565,69,c+1,'stone_brick_stairs[facing=east]')
    for c in (1569,1586,1614):
        b.fill(4545,68,c-1,4565,68,c+1,'andesite')
    b.fill(4556,68,1532,4558,68,1538,'andesite')
    b.fill(4553,68,1536,4555,68,1570,'andesite')
    b.fill(4553,68,1536,4565,68,1538,'andesite')
    b.fill(4549,68,1548,4559,68,1550,'andesite')
    b.fill(4554,68,1582,4556,68,1599,'andesite')
    b.fill(4555,68,1610,4557,68,1615,'andesite')


def _jade_pier_return(b):
    """随安室南折阶、湛然书屋东山窄台。准底取边界，样070-1、070-8-1参看踏向。"""
    # 西廊柱间转南。两版池样共见阶，不沿红签新作栏廊，也不把旧舫带回。
    b.fill(4703,69,1535,4707,69,1536,'smooth_stone')
    b.fill(4704,69,1537,4706,69,1537,'stone_brick_stairs[facing=north]')
    for x in (4703,4707):
        b.fill(x,69,1537,x,69,1539,STONE)
        b.set(x,70,1537,SLAB)
        b.fill(x,70,1538,x,70,1539,'stone_brick_slab')
    # 只收到东岸土脊。短折比横线清，前者立屏，后者低收，不闭湖边。
    b.fill(4708,69,1535,4708,69,1540,STONE)
    b.fill(4708,70,1534,4708,72,1540,'white_terracotta')
    b.fill(4708,73,1534,4708,73,1540,'deepslate_tile_slab')
    b.fill(4709,69,1540,4720,69,1540,STONE)
    b.fill(4709,70,1540,4720,70,1540,'stone_brick_slab')
    b.set(4720,70,1540,'smooth_stone')

    # 书屋北步口下阶正对原有槅扇。东山的长框在屋端，和北面的旧鱼池分开。
    b.fill(4709,69,1562,4711,69,1562,'stone_brick_stairs[facing=south]')
    # 台边顺原陆坡收脚，无水下柱。中间三格踏向为眺水通行折算，不定取水用途。
    b.fill(4723,68,1564,4723,68,1568,STONE)
    b.set(4723,68,1576,STONE)
    b.fill(4724,68,1564,4724,68,1576,STONE)
    b.fill(4722,69,1564,4723,69,1576,'smooth_stone')
    for z in (1564,1576):
        b.fill(4722,70,z,4724,70,z,SLAB)
    for z,Z in ((1564,1569),(1573,1576)):
        b.fill(4724,69,z,4724,69,Z,STONE)
    for z in (1569,1573):
        b.set(4725,68,z,'smooth_stone')
        b.set(4725,69,z,'stone_brick_slab')
    for j in range(3):
        b.fill(4724+j,69-j,1570,4724+j,69-j,1572,'stone_brick_stairs[facing=west]')


def _jade_east_wing(b):
    """样070-1、070-5。鹤安斋东耳房展作四间，接两山南端的复廊。"""
    # 旧图的一间半不能和扩建后的书屋叠放。只取卷棚屋面，四间另立柱网，
    # 不套奇数间的正心门。图上南、北步口约各三格，书屋扇心花式从简。
    axes=(4693,4699,4706,4714,4720)
    from timber import _Frame, _roof
    _roof(_Frame(b,4706,1570,'s'),77,28,13,2,'juan','gray','study',
          tuple(x-4706 for x in axes))
    b.fill(4720,68,1563,4721,68,1577,STONE)
    b.fill(4691,69,1563,4721,69,1577,'smooth_stone')
    b.fill(4694,69,1567,4719,69,1573,'spruce_planks')
    for x in axes:
        b.fill(x,76,1563,x,76,1577,'spruce_log[axis=z]')
        for z in (1564,1567,1573,1576):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,75,z,WOOD)
        for z in (1564,1576):
            b.fill(x,75,z-1,x,75,z+1,'dark_prismarine')
    for z in (1564,1567,1573,1576):
        b.fill(4693,76,z,4720,76,z,'dark_oak_log[axis=x]')
    for x in (4693,4720):
        b.fill(x,70,1568,x,75,1572,'white_terracotta')
        b.fill(x,70,1568,x,70,1572,STONE)
    # 西山开偏口续鹤安斋的侧口。两卷山间收窄成穿廊，北口接随安室来的廊。
    b.fill(4693,70,1570,4693,74,1572,'air')
    b.fill(4693,75,1570,4693,75,1572,'dark_oak_log[axis=z]')
    b.fill(4690,76,1564,4692,76,1576,'dark_oak_planks')
    for x in (4691,4692):
        b.fill(x,77,1563,x,77,1576,'deepslate_tiles')
    for z in (1564,1570,1574):
        b.fill(4690,75,z,4693,75,z,'dark_oak_log[axis=x]')
    b.fill(4698,69,1561,4702,69,1564,STONE)
    for z in (1567,1573):
        for left,right in zip(axes,axes[1:]):
            a=(left+right)//2
            b.fill(left+1,75,z,right-1,75,z,'dark_prismarine')
            for x in range(left+1,right):
                if a==4710 and abs(x-a)<=1:continue
                b.fill(x,70,z,x,71,z,'spruce_planks')
                b.fill(x,72,z,x,74,z,'white_stained_glass_pane')
                if x==a or (a==4710 and abs(x-a)==2):
                    b.fill(x,70,z,x,74,z,WOOD)
        # 第二、三间间柱下的隔扇留中口。书格和长案仅借书屋用途推定。
        j=1568 if z==1567 else 1572
        b.fill(4706,70,j,4706,71,j,'mangrove_planks')
        b.fill(4706,72,j,4706,74,j,'mangrove_fence')
    b.fill(4706,75,1567,4706,75,1573,'dark_oak_log[axis=z]')
    b.fill(4719,70,1568,4719,73,1572,'bookshelf')
    b.fill(4716,70,1568,4716,70,1570,'dark_oak_slab[type=top]')
    b.set(4717,70,1569,'spruce_stairs[facing=east]')
    for x in (4703,4717):
        b.fill(x,76,1567,x,76,1573,'dark_oak_log[axis=z]')
        b.set(x,75,1570,'lantern[hanging=true]')
    b.fill(4708,69,1578,4712,69,1578,'stone_brick_stairs[facing=north]')
    b.fill(4708,68,1578,4712,68,1603,'andesite')
    # 复廊从共山南出。按图25横线定七间，北疏南密。两股各净二，
    # 西股在院墙尽头接原单廊，东股止于南墙。柱间分两处下阶。
    posts=(1576,1581,1585,1589,1593,1596,1600,1604)
    b.fill(4690,69,1577,4696,69,1604,STONE)
    b.fill(4694,70,1576,4694,74,1576,'air')
    b.fill(4690,70,1577,4696,74,1604,'air')
    b.fill(4690,75,1577,4696,75,1604,'deepslate_tiles')
    for x in (4690,4693,4696):
        b.fill(x,74,1577,x,74,1604,'dark_oak_log[axis=z]')
        b.fill(x,76,1577,x,76,1604,'air')
        for z in posts:
            if z>1576 or x==4696:
                b.set(x,70,z,'smooth_stone')
                b.fill(x,71,z,x,72,z,WOOD)
                b.set(x,73,z,'dark_prismarine')
    for x in (4691,4694):
        b.fill(x,76,1577,x+1,76,1604,'deepslate_tile_slab')
        for i,z in enumerate(posts[1:]):
            b.fill(x,74,z,x+1,74,z,'dark_oak_log[axis=x]')
            if i%2==0:b.set(x,73,z,'lantern[hanging=true]')
    for z in (1581,1600):
        b.fill(4697,69,z+1,4697,69,z+3,'stone_brick_stairs[facing=west]')
        b.fill(4697,68,z+1,4708,68,z+3,'andesite')
    # 院的南、东两线依图25收边，南墙偏东口为折线示意，不添铺陈不清的淡笔小屋。
    b.fill(4719,68,1604,4720,68,1604,STONE)
    b.fill(4720,68,1578,4720,68,1603,STONE)
    for x,z,X,Z in ((4697,1604,4707,1604),(4713,1604,4720,1604),
                    (4720,1577,4720,1603)):
        b.fill(x,69,z,X,69,Z,STONE)
        b.fill(x,70,z,X,72,Z,'white_terracotta')
        b.fill(x,73,z,X,73,Z,'deepslate_tile_slab')
    for x in (4707,4713):
        b.fill(x,69,1604,x,73,1604,WOOD)
    b.fill(4707,73,1604,4713,73,1604,'dark_oak_log[axis=x]')
    b.fill(4706,74,1603,4714,74,1605,'deepslate_tile_slab')
    b.fill(4706,74,1604,4714,74,1604,'deepslate_tiles')
    b.fill(4708,68,1604,4712,68,1606,'andesite')


def _jade_suian(g):
    """样070-1，随安室西向三间双卷。中缝共檐，平进后卷。"""
    b=g.b
    for x in (4706,4714):
        hall(b,x,69,1524,19,9,bays=3,base=1,h=7,overhang=1,facing='w',
             roof='juan',style='study',interior=False)
    # 同层对缝的两檐下不留外阶。西口通鹤安斋折廊。
    b.fill(4707,69,1516,4713,69,1532,'spruce_planks')
    b.fill(4709,70,1522,4711,74,1526,'air')
    b.fill(4700,69,1522,4700,69,1526,'smooth_stone')
    b.fill(4698,70,1523,4698,73,1525,'air')
    b.fill(4697,69,1523,4697,69,1525,'stone_brick_stairs[facing=east]')
    b.fill(4639,69,1524,4639,69,1525,'stone_brick_stairs[facing=west]')
    b.fill(4683,68,1523,4697,68,1525,'andesite')
    b.fill(4702,75,1522,4702,75,1526,'dark_prismarine')
    b.plaque(4701,75,1524,'隨安室',facing='west')
    b.fill(4704,70,1516,4708,70,1518,'spruce_planks')
    b.fill(4705,71,1516,4707,71,1518,'light_gray_carpet')
    b.fill(4705,70,1519,4707,70,1519,'spruce_stairs[facing=north]')
    b.fill(4716,70,1530,4716,70,1531,'dark_oak_slab[type=top]')
    b.set(4716,71,1531,'potted_bamboo')
    b.set(4714,70,1529,'spruce_stairs[facing=west]')
    b.fill(4712,70,1516,4716,72,1516,'bookshelf')
    # 图25后卷北次间有短隔，南北次间与明间的口偏东。保留双卷前后对穿。
    for z in (1521,1527):
        b.fill(4711,70,z,4717,71,z,'spruce_planks')
        b.fill(4711,72,z,4717,74,z,'white_stained_glass_pane')
        b.fill(4710,75,z,4718,75,z,'spruce_log[axis=x]')
        for x in (4712,4714,4717):
            b.fill(x,70,z,x,74,z,WOOD)
        b.fill(4715,70,z,4716,73,z,'air')
        b.fill(4715,74,z,4716,74,z,'mangrove_log[axis=x]')
    # 东山后伸出的轮廓未定屋式。北间再折一槅，保留原案榻位置，缩短案端让南口。
    b.fill(4713,70,1517,4713,74,1517,WOOD)
    b.fill(4713,70,1520,4713,74,1520,WOOD)
    b.fill(4713,75,1515,4713,75,1521,'dark_oak_log[axis=z]')
    # 后卷明间东尽处收小，置槛窗，保留前后卷之间的横向分隔。
    b.fill(4718,70,1522,4718,74,1526,'stripped_spruce_log')
    for z in (1522,1523,1525,1526):
        b.fill(4718,71,z,4718,73,z,'white_stained_glass_pane')
    b.fill(4718,74,1522,4718,74,1526,'dark_oak_planks')
    b.fill(4717,70,1522,4717,70,1526,'dark_oak_slab[type=top]')
    b.set(4717,71,1524,'flower_pot')
    for z in range(1522,1527):
        b.blocks.pop((4720,69,z),None)


def _jade_north_hall(b):
    """图25后殿。九间两廊，南额仍在原处。东山小格兼过廊，未定用途。"""
    from timber import _Frame, _roof

    # X641..1109、Y391..514。以正殿八丈五尺校尺，取轴宽62，深16。
    # 只在两山外接廊，避免横廊的第二排柱、灯和屋脊穿入殿内。
    # 原南北廊的西柱行在增宽后的东梢间内，先退让，再由殿柱接梁。
    for z in range(1514,1531):
        b.fill(4634,70,z,4634,75,z,'air')
    hall(b,4604,69,1522,63,17,9,style='study',roof='juan',base=1,
         overhang=2,interior=False)
    # 北步口三格，槛窗后退一格，前后各留两格并行。
    for x in range(4573,4636):
        for y in range(70,76):
            b.set(x,y,1517,b.get(x,y,1516) or 'air')
        b.fill(x,70,1516,x,74,1516,'air')
    for x in (4573,4580,4586,4593,4600,4608,4615,4622,4628,4635):
        b.fill(x,75,1514,x,75,1517,'spruce_log[axis=z]')
    # 两山侧口留三格，西边接折廊，东边过侧间。门头及外檐短撑推拟。
    for x in (4573,4635):
        b.fill(x,70,1519,x,73,1521,'air')
        b.fill(x,74,1518,x,74,1522,'spruce_log[axis=z]')
        for z in (1518,1522):
            b.fill(x,70,z,x,73,z,'stripped_warped_stem')
        b.fill(x,70,1523,x,70,1526,STONE)
        b.fill(x,71,1523,x,73,1526,'white_stained_glass_pane')
        b.fill(x,71,1526,x,73,1526,'stripped_warped_stem')
    # 四盏内灯离开直行视线，原罗汉床前道口留空。
    for x in (4580,4593,4615,4628):
        b.set(x,75,1524,'spruce_log[axis=z]')
        b.set(x,74,1524,'lantern[hanging=true]')

    # 东山外多出一格，图91仍可分辨。卷棚比殿身低，北、南接同一直廊。
    # 既有石山自 X4643 起，侧格收至其西。东窗仅示意，不将格子另题殿名。
    b.fill(4636,69,1517,4642,69,1527,'smooth_stone')
    b.fill(4636,70,1517,4642,75,1527,'air')
    b.fill(4636,75,1517,4642,75,1527,'spruce_planks')
    for z in (1517,1527):
        b.fill(4635,75,z,4642,75,z,'spruce_log[axis=x]')
        b.fill(4639,70,z,4641,71,z,'spruce_planks')
        b.fill(4639,72,z,4641,74,z,'dark_oak_fence')
        for x in (4638,4642):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,74,z,WOOD)
    b.fill(4642,75,1517,4642,75,1527,'spruce_log[axis=z]')
    for z in range(1518,1527):
        b.fill(4642,70,z,4642,71,z,'spruce_planks')
        b.fill(4642,72,z,4642,74,z,'dark_oak_fence' if z%5 else WOOD)
    b.set(4640,74,1522,'lantern[hanging=true]')
    _roof(_Frame(b,4638,1522,'s'),76,8,11,1,'juan','gray','study',(-3,0,4))


def _jade_rear_walk(b):
    """图25后院东缘。殿东接廊两次落柱，合到一套七间的格线上。"""
    # 两列重合的旧廊共用廊脊，保留屋面与地面。北端按后殿南面，南抵正殿北步口。
    for z in range(1528,1567):
        for x in (4634,4638):
            if b.get(x,71,z)==WOOD:
                b.fill(x,70,z,x,73,z,'air')
        for x in range(4636 if z==1530 else 4635,4638):
            b.fill(x,73,z,x,74,z,'air')
    for z in (1530,1535,1540,1545,1550,1555,1560,1565):
        for x in (4634,4638):
            # 廊西侧第一根与后殿东尽柱相邻，借东尽柱，勿叠出双柱。
            if x==4634 and z==1530:
                continue
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,72,z,WOOD)
            b.set(x,73,z,'dark_prismarine')
        b.fill(4636 if z==1530 else 4635,74,z,4638,74,z,'dark_oak_log[axis=x]')
        for x,f in ((4635,'west'),(4637,'east')):
            if z==1530 and x==4635:
                continue
            b.set(x,73,z,'dark_oak_stairs[half=top,facing='+f+']')
        if z in (1535,1545,1555,1565):
            b.set(4636,73,z,'lantern[hanging=true]')
    # 正殿北廊西口，踏步上方避开旧撑与灯。让灯随承梁退到低一级的平廊。
    b.fill(4575,73,1566,4575,73,1567,'air')
    b.fill(4574,74,1564,4574,74,1568,'dark_oak_log[axis=z]')
    b.set(4574,73,1566,'lantern[hanging=true]')


def _jade_hean_returns(b):
    """图25鹤安斋东梢间两道向东回入的短折。未辨题字，不作固定家具。"""
    # 东梢柱 X4683，图上线在 X1446..1472，宽约三格半，两线之间约四格。
    # 柱外保留通书屋的小过道。离开前后槛各一格，照图留两段朝东的回折。
    for z,dz in ((1568,-1),(1572,1)):
        b.fill(4683,70,z,4686,70,z,'dark_oak_planks')
        b.fill(4683,71,z,4686,71,z,'spruce_log[axis=x]')
        b.fill(4684,72,z,4685,74,z,'dark_oak_fence')
        for x in (4683,4686):
            b.fill(x,70,z,x,74,z,WOOD)
            b.fill(x,75,min(z,z+dz),x,75,max(z,z+dz),'mangrove_log[axis=z]')
        b.fill(4683,75,z,4686,75,z,'mangrove_log[axis=x]')
        b.fill(4686,70,z+dz,4686,74,z+dz,WOOD)
    # 书屋侧门仍偏南，留两格直通。门内平枋接在短折两端之间。
    b.fill(4686,75,1568,4686,75,1572,'mangrove_log[axis=z]')
    b.fill(4687,75,1569,4690,75,1569,'dark_oak_log[axis=x]')
    b.fill(4687,75,1573,4690,75,1573,'dark_oak_log[axis=x]')
    b.set(4688,74,1569,'lantern[hanging=true]')


def _jade_linguang(g):
    """后殿外檐原题及室内罗汉床。据图定间数，床位、饰色推拟。"""
    b=g.b
    b.fill(4601,75,1530,4607,75,1530,'dark_prismarine')
    b.plaque(4604,75,1531,'林光澹碧')
    b.fill(4586,70,1520,4593,70,1523,'dark_oak_planks')
    b.fill(4586,71,1520,4593,71,1520,'dark_oak_trapdoor[half=bottom,open=true,facing=south]')
    for x,f in ((4586,'east'),(4593,'west')):
        b.fill(x,71,1521,x,71,1523,'dark_oak_trapdoor[half=bottom,open=true,facing='+f+']')
    b.fill(4587,71,1521,4592,71,1523,'cyan_carpet')
    b.fill(4589,71,1521,4590,71,1522,'spruce_slab')
    b.fill(4587,70,1524,4592,70,1524,'dark_oak_stairs[facing=north]')


def _jade(g):
    """68 两条平行院落，左前后殿，右疏朗的北园。63 依溪湾转折。"""
    g.ground(1199,667,1243,699)
    g.ground(1222,660,1240,668)
    g.court(1206,670,1223,701)
    g.paving((1215,705),(1215,666),r=2)
    g.paving((1199,681),(1244,681))
    g.paving((1232,661),(1232,697))
    for a in (1206,1223,1227,1237):
        g.walk((a,682),(a,699))
    g.walk((1206,699),(1223,699))
    g.walk((1227,699),(1237,699))
    g.walk((1206,683),(1206,668),(1207.25,668))
    g.walk((1223,668),(1223,683))
    # 横廊分别收在狎鸥亭和鹤安斋外侧，不从建筑内部再穿一层廊顶。
    g.walk((1230.5,661),(1223,661),(1223,681),(1227.25,681))
    g.walk((1233.5,661),(1239,661),(1239,678.5))
    _jade_axis(g)
    _jade_north_hall(g.b)
    _jade_rear_walk(g.b)
    _jade_linguang(g)
    _jade_west(g)
    _jade_hean(g.b)
    _jade_hean_returns(g.b)
    _jade_court_gates(g.b)
    _jade_lane_returns(g.b)
    _jade_lane_joints181(g.b)
    g.paving((1232,697.5),(1232,701),r=1)
    _jade_gull(g.b)
    _jade_suian(g)
    _jade_east_wing(g.b)
    _jade_pier_return(g.b)
    # 后期撤去的芥舟址只留廊和院。西院置小峰，东院种树。
    g.rock(1202.5,695.25,5,6)
    _jade_stones(g.b)
    g.rock(1236,672,5,7)
    g.rock(1226,668,4,7)
    for p in ((1227,675),(1235,665),(1210,674),(1220,692),(1234,694)):
        g.tree(*p,8,True)
    g.visit('玉玲珑馆',1215,694)
    g.paving((1213,717.5),(1225,717.5),(1229,720),r=2)
    g.ground(1218,722,1235,734)
    g.ground(1233,734,1255,740)
    g.ground(1249,726,1257,739)
    g.paving((1223,721),(1223,727),(1231,727),(1231,734),(1254,734),r=2)
    g.walk((1229,719),(1230,723),(1233,726),(1237,728),
           (1242,728.75),(1247,728),w=5)
    g.kiosk(1229,719,11)
    _yq_courts(g)
    _round_room(g,1252.5,725)
    _yq_returns162(g.b)
    g.piles(1252.5,725,15,15)
    g.piles(1229,719,9,9)
    for a,c in ((1231.5,724.5),(1237,728),(1242,728.75),(1247,728)):
        g.piles(a,c,5,5)
    g.rock(1241,732.5,5,5)
    g.tree(1247,733,8,True)
    g.kiosk(1265,740,11,6)
    g.piles(1265,740,9,9)
    g.bends((1265,741.25),(1265,744),(1263,746.5),wet=False)
    g.bridge((1176,728.5),(1189,728.5),r=4,rise=0)
    g.walk((1176,728.5),(1189,728.5),w=7)
    # 有顶桥廊另设水下柱础。
    x,z=P(1176,728.5)
    for i,face in ((-1,'east'),(53,'west')):
        g.b.fill(x+i,69,z-2,x+i,69,z+2,'stone_brick_stairs[facing='+face+']')
    for j in range(0,53,6):
        for i in PAIR:
            g.b.fill(x+j,61,z+i*3,x+j,68,z+i*3,'stripped_dark_oak_log')
    g.paving((1189,728.5),(1200,726),(1213,717.5),r=2)
    _jade_bridge(g.b)
    g.paving((1176,728.5),(1160,728.5),(1150,739),r=2)


def _crags(g,peaks):
    """把东山和溪岸叠成一片。每峰给出山脚半径与相对高度，薄处能看见水。"""
    b = g.b
    field = {}
    for u,v,r,h in peaks:
        x,z = P(u,v)
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                a,c=x+i,z+j
                d=hypot(i,j)
                if d>r:
                    continue
                wave=sin(.58*a+.37*c)+sin(.89*c-.25*a)+.55*cos(.72*a-.65*c)
                y=round(h*(1-(d/r)**1.5)+1.25*wave)
                if y>field.get((a,c),0):
                    field[a,c]=y
    for (a,c),h in field.items():
        for j in range(h):
            t=(a//3+c//4+j//2+int(3*sin(c*.6+a)))%8
            b.set(a,69+j,c,('stone','andesite','tuff','tuff','stone','cobblestone',
                            'andesite','mossy_cobblestone')[t])
        if h>4 and (a*c+7)%11==0:
            b.set(a,69+h,c,'andesite_slab')


def _mountain_path(g,points,cave=False,w=1):
    """走道沿地形折返。洞径留拱肩，明道挡土到踏步下。点高为铺地标高。"""
    b=g.b
    samples={}
    for (u,v,y),(U,V,Y) in zip(points,points[1:]):
        coords=list(_trace(*P(u,v),*P(U,V)))
        n=len(coords)-1
        for k,(x,z) in enumerate(coords):
            level=y+round(k*(Y-y)/n)
            for i in range(-w,w+1):
                for j in range(-w,w+1):
                    d=abs(i)+abs(j)
                    if (x+i,z+j) not in samples or d<samples[x+i,z+j][0]:
                        samples[x+i,z+j]=(d,level)
    for (a,c),(d,y) in samples.items():
        if y>68 and not cave:
            b.fill(a,68,c,a,y-1,c,'andesite')
        b.set(a,y,c,'stone' if d%2 else 'polished_andesite')
        if cave:
            # 拱肩沿连续侧壁上收，避免转角处两条斜坡切下孤石。
            b.fill(a,y+1,c,a,y+5,c,'air')
            # 山面零散薄石在掏洞时若已失去下托，也随洞口削去。
            if b.get(a,y+6,c)=='andesite_slab' and b.get(a,y+7,c) in (None,'air'):
                b.set(a,y+6,c,'air')
            if b.get(a,y+6,c) not in (None,'air') and any(
                    (a+i,c+j) not in samples for i,j in ((1,0),(-1,0),(0,1),(0,-1))):
                b.set(a,y+5,c,'andesite')
        else:
            b.fill(a,y+1,c,a,y+8,c,'air')


def _pierced_stone(b,x,z,y,profile,turn=False):
    """内湖石磴间留横穿的石眼。每行是实石与孔隙，由下而上落位。"""
    stone=('andesite','stone','tuff','stone','andesite','mossy_cobblestone')
    for h,row in enumerate(profile):
        for l,ch in enumerate(row):
            i=l-len(row)//2
            if ch==' ':
                continue
            for j in range(-1,2):
                a,c=(x+j,z+i) if turn else (x+i,z+j)
                if ch=='.':
                    if b.get(a,y+h,c) in stone+('andesite_slab','cobblestone'):
                        b.set(a,y+h,c,'air')
                elif ch=='#' or j==0:
                    m=stone[(a+3*c+2*h+(i*h)%5)%len(stone)]
                    b.set(a,y+h,c,m)
                    if h==0:
                        b.fill(a,64,c,a,y-1,c,'tuff')


def _lion_shore(b,x,z):
    """清淑斋三面石屏。石峰间留缝、留眼，向南越溪望占峰亭。"""
    # 图200、样073-2的岸线给出山石所在，图202给出石质参考。
    hi=(' ########## ','#######.####',' ###......##',' ##......###',
        ' ##......## ',' ####..###  ','  #######   ','  ###..##   ',
        '   ##..#### ','   #######  ','    ####    ','    ++      ')
    lo=(' ######## ','##########',' ##....## ','###....## ',
        ' ####.### ','  ####### ','    ###   ','    ++    ')
    _pierced_stone(b,x-9,z-20,69,hi)
    _pierced_stone(b,x+6,z-20,69,lo)
    _pierced_stone(b,x-21,z+10,69,lo,True)
    _pierced_stone(b,x+21,z-5,69,hi,True)
    _pierced_stone(b,x+10,z+29,69,lo)
    # 西北峰的眼要贯穿后面的旧石层。在清淑斋北檐站立，隔孔可见对岸下层。
    # 双侧落脚接回石坡，收口只在檐外，不切入厅内。
    for i in (-11,-5):
        b.fill(x+i,68,z-19,x+i,75,z-16,'tuff')
    b.fill(x-10,75,z-19,x-6,76,z-16,'andesite')
    b.fill(x-9,72,z-22,x-7,74,z-11,'air')
    b.fill(x-10,72,z-21,x-6,73,z-15,'air')
    # 临水石足交错挑出，避免沿池出现整齐的方形土壁。桥孔和月台前留空。
    for i in range(-17,19):
        for j in range(-22,-18):
            if j==-22 and i%7 in (1,2,3):
                continue
            h=67+(j+22)//2+round(1.2*sin(i*.8)**2)
            if j<-20:
                b.fill(x+i,63,z+j,x+i,h,z+j,'andesite' if i%3 else 'tuff')
            elif b.get(x+i,68,z+j) in ('air',None):
                b.fill(x+i,64,z+j,x+i,68,z+j,'tuff')
    for i in range(-15,14):
        c=z+27-round(1.8*sin(i*.27))
        for j in (0,1):
            a=x+i
            if b.get(a,68,c+j) in (None,'air'):
                b.fill(a,64,c+j,a,67+int(i%5!=0),c+j,'andesite' if j else 'tuff')


def _lion_qingshu_dengdao(b):
    """清淑斋北石屏。样073-2的点列、图40与图2-2B-57第5处。"""
    # 保留水院、藤架和两道石眼。在斋后山石之间折行，不向池中加汀石。
    rock=('tuff','stone','andesite','mossy_cobblestone','cobblestone','andesite_slab')
    def tread(x,z,y,face=''):
        # 磴高随原石脊。只在磴宽内开出净空，保留西峰两侧岩脚和上部挑石。
        for h in range(69,y-1):
            if b.get(x,h,z) in (None,'air'):
                b.set(x,h,z,'tuff' if (x+z+h)%3 else 'andesite')
        mat=('andesite','tuff','andesite','stone')[(x*3+z)%4]
        if face:
            mat=('stone' if (x+z)%4==0 else 'andesite')+'_stairs[facing='+face+']'
        b.set(x,y-1,z,mat)
        for h in range(y,y+3):
            if b.get(x,h,z) in rock:
                b.set(x,h,z,'air')

    # 西端承虹桥东石路，向北错一格。中缝接旧北檐支路。
    for x in range(4820,4840):
        y=min(74,71+(x-4819),74-(x-4824)) if x<=4825 else min(72,72-(x-4836))
        face='east' if x<=4822 else 'west' if x in (4824,4825,4836,4837,4838) else ''
        for z in ((815,816) if x<=4824 else (814,815,816) if x==4825 else (814,815)):
            tread(x,z,y,face)
    # 东脊南侧起磴，绕开低石眼。两脊间北折，末段出石隙到藤架南堍。
    for x in range(4843,4853):
        y=min(73,69+(x-4842),69+(4853-x))
        face='east' if x<=4846 else 'west' if x>=4849 else ''
        for z in (815,816):
            tread(x,z,y,face)
    for x in (4853,4854):
        for z in range(812,817):
            tread(x,z,69)
    for x in range(4855,4869):
        y=min(72,69+(x-4855),69+(4869-x))
        face='east' if 4856<=x<=4858 else 'west' if x>=4866 else ''
        for z in ((812,813) if x<=4861 else (812,813,814) if x==4862 else (813,814)):
            tread(x,z,y,face)

    # 原贴岸凸石在水面以上收坡。以已有岩脚为限，石眼下留缝透水光。
    for x,h in ((4823,67),(4830,66),(4839,67),(4840,66),(4844,66),
                (4845,67),(4852,67),(4853,66),(4854,66),(4858,67)):
        b.set(x,h,810,'andesite_slab' if x%3 else 'tuff')
        for y in range(h+1,69):
            if b.get(x,y,810) in rock:
                b.set(x,y,810,'air')
    # 磴东侧贴池的岩脚，局限在原陆格。留出藤架南堍的收边，不伸入水面。
    for x,h in enumerate((68,68,68,68,68,68,67,66,66,67,67),4859):
        for y in range(65,h+1):
            b.set(x,y,811,('tuff','andesite','stone','tuff','andesite')[(x+2*y)%5])
        if x in (4865,4867,4868):
            b.set(x,h,811,'andesite_slab')
        for y in range(h+1,69):
            b.set(x,y,811,'air')


def _watergate(b,x,z):
    """图203石券。内弧从两脚向中间收分，券顶不另加屋檐。"""
    b.water(x-3,z-2,x+3,z+9)
    for i in PAIR:
        b.fill(x+i*4,62,z-1,x+i*4,69,z+9,STONE)
        for k,h in enumerate((71,70,69,68,68)):
            a=x+i*(4+k)
            b.fill(a,63,z-1,a,h,z+1,STONE)
            b.set(a,h+1,z,'andesite_slab')
    # 遗址图203、204。门净七格，券腹沿两脚向心收，拱顶的一格石跨在两层半砖间。
    # 上缘与两翼压顶相接。内外券面同一断面，不覆廊，不另铺桥板。
    for j in (-1,0,1):
        c=z+j
        for s,face in ((-1,'west'),(1,'east')):
            a=x+4*s
            b.fill(a,69,c,a,71,c,'polished_andesite' if j==0 else 'polished_diorite')
            b.set(a,72,c,'andesite_slab')
            b.set(x+3*s,70,c,'polished_andesite_stairs[half=top,facing='+face+']')
            b.set(x+3*s,71,c,'polished_andesite' if j==0 else 'polished_diorite')
            b.set(x+3*s,72,c,'polished_andesite_slab')
            b.set(x+2*s,71,c,'polished_andesite_slab[type=top]')
            b.set(x+2*s,72,c,'andesite')
            b.set(x+s,72,c,'polished_diorite')
            b.set(x+s,73,c,'polished_diorite_slab')
        b.set(x,72,c,'smooth_quartz_slab[type=top]')
        b.set(x,73,c,'smooth_quartz_slab')


def _lion_ridge(b,x,z):
    """样073-2。横碧轩过桥后贴西石屏转向南麓，沿山脊登亭，再从东边下。"""
    a,c=x-16,z+34
    # 清淑斋西山与虹桥东端相隔不到两格。由桥东平台下一步贴石南行。
    b.fill(a,68,z+3,a,69,z+4,'andesite')
    b.set(a,69,z+4,'andesite_stairs[facing=north]')
    b.fill(a-1,68,z+5,a,68,z+18,'andesite')
    b.fill(a,68,z+15,a+1,68,z+18,'polished_andesite')
    # 西石屏脚下的窄颈，石磴两端入岸。溪水上方留三格，水从石脚之间转入月台前。
    for j in range(18,34):
        f=68+sum(j>=k for k in (19,27,29,30,31,32))
        steps=j in (19,27,29,30,31,32)
        for i in (0,1):
            if not 21<=j<=25:
                b.fill(a+i,64,z+j,a+i,f-1,z+j,'tuff' if i else 'andesite')
            else:
                b.fill(a+i,66,z+j,a+i,68,z+j,'air')
            b.set(a+i,f,z+j,'andesite_stairs[facing=south]' if steps else 'andesite')
            b.fill(a+i,f+1,z+j,a+i,f+3,z+j,'air')
    for j in (20,26):
        b.fill(a-1,64,z+j,a+2,68,z+j,'tuff')
        b.fill(a-1,69,z+j,a-1,70,z+j,'andesite')
        b.set(a+2,69,z+j,'andesite')
    # 西坡原石骨保留，沿踏道将逐级高差处理成朝山上的石阶。
    b.fill(a,68,c-1,a+2,74,c,'andesite')
    b.fill(a,75,c-1,a+2,77,c,'air')
    b.fill(x-13,75,c-1,x-13,75,c+1,'andesite_stairs[facing=east]')
    for i in PAIR:
        face='west' if i>0 else 'east'
        # 亭的四角柱和两侧栏端保留，内侧两块坐板不占入口。
        b.fill(x+i*5,76,c-1,x+i*5,76,c+1,'andesite_stairs[facing='+face+']')
        b.fill(x+i*4,77,c-1,x+i*4,77,c+1,'stone_brick_stairs[facing='+face+']')
        b.fill(x+i*4,78,c-1,x+i*4,78,c+1,'air')
        b.set(x+i*3,78,c,'air')
        b.set(x+i*3,78,c+2,'spruce_slab')
    # 东路回折，不穿到山脚西侧的溪湾里。每级上下均留一段平地转身。
    b.fill(x+7,75,c,x+7,75,c+1,'andesite_stairs[facing=west]')
    b.fill(x+13,74,c,x+13,74,c+1,'andesite_stairs[facing=west]')
    b.fill(x+14,73,c,x+16,73,c+1,'polished_andesite')


def _trellis_x(z):
    """样073-2，水门东过河廊与纳景堂之间的两段曲折。"""
    return 4884-max(0,min(4,(z-791)//2))-max(0,min(4,(z-807)//2))


def _trellis_bridge(b):
    """卷5第238页，石桥上置藤萝架。桥下接东池，倚岸架木，非供行舟的高券。"""
    post=(788,792,796,800,804,808,812)
    for z in range(787,814):
        a=_trellis_x(z)
        l=min(a,_trellis_x(z-1))-2
        r=max(a,_trellis_x(z-1))+2
        b.fill(l,68,z,r,68,z,'smooth_stone' if z%4 else 'polished_andesite')
        if z in (787,788,796,804,810,811,812,813):
            for x in (l,r):
                b.fill(x,62,z,x,67,z,'stone_bricks')
            if z in (788,796,804,810):
                b.fill(l,67,z,r,67,z,'polished_andesite')
        # 过河廊伸出一级到桥面。南头留转身处，向东可接纳景堂后门。
        if z==787:
            b.fill(l,69,z,r,69,z,'stone_brick_stairs[facing=north]')
        elif z<=811:
            for x in (l,r):
                b.set(x,69,z,'dark_oak_fence')
        # 桥上的藤架分成七架，横担之间以细木连缀，两折处枝叶不等密。
        if not 788<=z<=812:
            continue
        for i,x in ((-1,l),(1,r)):
            if z in post:
                b.fill(x,69,z,x,73,z,'dark_oak_fence')
                b.fill(l-1,74,z,r+1,74,z,'spruce_log[axis=x]')
            else:
                # 两边纵木搭到前一列柱线。转折处西檩也要续上，不能只靠斜角。
                edge=a+2*i
                b.set(edge,74,z,'dark_oak_log[axis=z]')
                if a!=_trellis_x(z-1):
                    b.set(_trellis_x(z-1)+2*i,74,z,'stripped_dark_oak_log[axis=x]')
                if i==1 and z%2==0:
                    b.fill(l+1,74,z,r-1,74,z,'spruce_slab[type=top]')
            # 长枝沿架梢起伏，留出朝西的视孔。
            b.fill(x,75,z,_trellis_x(z)+2*i,75,z,'oak_leaves[persistent=true]')
            if (z+2*i)%7 not in (1,2):
                b.set(x+i,75,z,'azalea_leaves[persistent=true]')
                if z not in post:
                    b.set(x+i,74,z,'flowering_azalea_leaves[persistent=true]')
                    if (z+i)%5 in (1,3):
                        b.fill(x+i,72+(z%3==0),z,x+i,73,z,'flowering_azalea_leaves[persistent=true]')
        if z%8 in (2,3,4,5):
            b.fill(l,75,z,r,75,z,'azalea_leaves[persistent=true]')
            b.set(a-1,75,z,'flowering_azalea_leaves[persistent=true]')
        if z in (790,797,803,809):
            b.set(a,74,z,'flowering_azalea_leaves[persistent=true]')
    # 栏杆的转折保留短横档，防止斜向只在角点相接。
    for z in range(789,812):
        a=_trellis_x(z)
        if a!=_trellis_x(z-1):
            b.set(a-1,69,z,'dark_oak_fence')
            b.set(a+2,69,z,'dark_oak_fence')
    # 南端踏向纳景堂的后阶，石板间留旧地。两处石脚探出岸线，不挡桥孔。
    for z in (812,813):
        b.fill(4879,68,z,4889,68,z,'polished_andesite' if z==812 else 'stone')
    # 北接过河廊的面水边，南接斋后山石。下砌入水，上口仍可贴着过廊走。
    for z,l,r in ((787,4869,4881),(811,4870,4875)):
        for x in range(l,r+1):
            b.fill(x,63,z,x,67,z,'tuff' if z==811 else 'stone_bricks')
            b.set(x,68,z,'stone' if z==811 or x%4==1 else 'polished_andesite')
    for a,c,h in ((4877,789,69),(4875,809,69)):
        for i,j in ((-1,0),(1,0),(0,1),(0,-1),(-1,-1),(1,1)):
            b.fill(a+i,62,c+j,a+i,h-1-abs(i)-abs(j),c+j,'tuff')
    for x,z,h in ((4877,789,70),(4878,790,69),(4876,808,69),(4875,809,70),(4874,810,69)):
        b.fill(x,62,z,x,h,z,'andesite' if x%2 else 'tuff')
        if x%2:
            b.set(x,h+1,z,'andesite_slab')


def _lion_inlet(b):
    """图2-2B-57的1、2与样073-2。南口从湖向西入溪，跨券过磴道。"""
    x,z=4865,855
    # 原岸止于清淑斋月台东侧。用短湾续至东南湖汊，纳景堂南廊退在北岸。
    # 北侧过河廊和西洋楼来水口另在清閟阁东侧，不能用其替代南口。
    for c,l,r in ((853,4857,4870),(854,4857,4871),(855,4856,4873),
                  (856,4856,4875),(857,4856,4876),(858,4869,4877),
                  (859,4870,4877),(860,4870,4877),(861,4870,4877),
                  (862,4870,4877),(863,4871,4879),(864,4872,4881),
                  (865,4873,4882),(866,4874,4882),(867,4875,4882)):
        b.water(l,c,r,c)
        # 撤下旧岸的石脚。合成时以自定义池面和池底标高为准。
        # 下四层交回地形合成，不给真实水体或泥砂指定空气。
        for xbed in range(l,r+1):
            for h in range(63,66):
                b.blocks.pop((xbed,h,c),None)
        b.fill(l,66,c,r,68,c,'air')
        if c<=857:
            b.fill(l,69,c,min(4868,r),75,c,'air')
        else:
            b.fill(l,69,c,r,72,c,'air')
        if c<=862:
            if c>=858:
                b.fill(l-1,62,c,l-1,68,c,'tuff')
            b.fill(r+1,62,c,r+1,68,c,'andesite' if c%2 else 'stone')
    for a in range(4857,4871):
        for c in (852,858):
            if c==858 and a>=4869:
                continue
            b.fill(a,63,c,a,68,c,'tuff' if a%3 else 'andesite')
    # 入口石券与两脸分块，券心高于水面四格。只表券石分缝，不摹十幅诗。
    for j,h in enumerate((68,69,70,69,68),-2):
        b.fill(x-2,h,z+j,x+2,72,z+j,'stone_bricks')
        for i in PAIR:
            b.fill(x+2*i,h,z+j,x+2*i,h+1,z+j,
                   'polished_andesite' if abs(j)==1 else 'polished_diorite')
    for c in (852,858):
        b.fill(x-2,62,c,x+2,72,c,STONE)
        b.fill(x+2,66,c,x+2,69,c,'polished_andesite')
    # 两脸以石圈起拱。上压薄檐石，券肩向岸退让，券腹在水面上留空。
    for i in PAIR:
        a=x+2*i
        b.fill(a,72,852,a,72,858,'polished_andesite')
        b.set(a,71,855,'chiseled_quartz_block')
        for j in PAIR:
            c=z+3*j
            b.fill(a,66,c,a,69,c,'polished_diorite')
            b.set(a,70,z+j,'calcite')
            b.set(a,69,z+j*2,'calcite')
            b.set(a+i,72,z+j,'andesite_slab[type=top]')
            b.set(a+i,72,z+j*2,'polished_andesite_slab[type=top]')
        b.set(a+i,72,z,'polished_andesite_slab[type=top]')
    # 券顶蹬道半隐于叠石，两山间留出三格步面。
    for c in range(846,863):
        y=68+min(5,c-846)
        if 846<c<853 or c>857:
            b.fill(x-1,68,c,x+1,y-1,c,'andesite')
        b.fill(x-1,y,c,x+1,y,c,'andesite_stairs[facing=south]' if 847<=c<=851 else 'stone')
        b.fill(x-1,y+1,c,x+1,y+5,c,'air')
        if 851<=c<=859:
            for i in PAIR:
                a=x+2*i
                b.fill(a,73,c,a,74,c,'andesite' if c%3 else 'tuff')
                if c in (851,859):
                    b.fill(a,64,c,a,72,c,'stone')
    # 从月台侧面绕向北坡，东廊亦可在坡脚接入。
    b.fill(4859,68,841,4867,68,843,'andesite')
    b.fill(4859,69,841,4867,72,843,'air')
    b.fill(4864,68,844,4866,68,845,'stone')
    b.fill(4864,69,844,4866,73,845,'air')
    b.fill(4858,68,842,4859,68,850,'stone')
    b.fill(4858,69,842,4859,72,850,'air')
    for a,c in _trace(4865,861,4856,866):
        b.fill(a-1,68,c-1,a+1,73,c+1,'andesite')
        b.fill(a-1,74,c-1,a+1,78,c+1,'air')
    # 入口南岸额石向东迎船。按旧照两重边框收口，不仿刻书体。
    b.fill(4867,64,859,4868,69,866,'tuff')
    b.fill(4867,70,860,4868,72,865,'polished_diorite')
    b.fill(4868,70,861,4868,72,864,'smooth_quartz')
    b.fill(4867,73,860,4868,73,865,'polished_andesite_slab')
    b.plaque(4869,71,862,'獅子林',facing='east')
    for a,c,h in ((4864,864,3),(4865,864,5),(4866,863,5),(4866,864,4),
                  (4868,866,2),(4869,866,3),(4870,865,2),(4871,865,1)):
        b.fill(a,68,c,a,68+h,c,'andesite' if c%2 else 'stone')
    # 湾内拐弯侧的小石矶与额下石趾。外湾已有园墙，收在墙内。
    for c,l,r in ((863,4868,4870),(864,4869,4871),(865,4870,4872),
                  (866,4871,4873),(867,4873,4874)):
        b.fill(l,62,c,r,67,c,'tuff')
        b.fill(l,68,c,r,68,c,'andesite' if c%2 else 'stone')
        if c in (863,864,866):
            b.set(r,69,c,'andesite_slab')
    b.fill(4868,69,858,4868,71,859,'andesite')
    b.set(4868,72,859,'tuff')
    b.set(4869,69,861,'andesite_slab')
    for i in PAIR:
        # 两口山足掩住券墙外缘。北脚不侵入纳景堂的廊内。
        for a,c,h in ((4862,852,5),(4862,851,6),(4861,852,3),
                      (4868,852,5),(4868,851,6),(4869,852,3)):
            if i>0 and a>=4868:
                continue
            v=c if i<0 else 1710-c
            b.fill(a,68,v,a,68+h,v,'tuff' if (a+v)%2 else 'andesite')


def _lion_stone(b):
    """虹桥券顶旧影见卷152页190，北水门券脸、嵌框诗石见卷5图203至205。"""
    # 虹桥锁石，曲溪入池时可见。分色只示券石接缝。
    for i in PAIR:
        for j,y in ((1,70),(3,69),(4,68)):
            for z in (829,835):
                b.set(4809+i*j,y,z,'calcite' if j!=4 else 'polished_andesite')
    b.plaque(4809,70,836,'虹橋',facing='south')
    # 北门西翼贴墙收嵌一方卧石。以宽深两道框表现出土照片的内凹，未题拟文。
    b.fill(4854,65,772,4859,71,774,'stone_bricks')
    b.fill(4854,69,772,4859,71,772,'polished_andesite')
    b.fill(4855,70,772,4858,70,772,'polished_diorite')
    for a in (4854,4859):
        b.fill(a,68,771,a,71,771,'polished_andesite')
    b.fill(4855,68,771,4858,69,771,'polished_andesite')
    b.fill(4855,71,771,4858,71,771,'polished_andesite_slab[type=top]')
    b.fill(4854,72,772,4859,72,774,'andesite_slab')


def _lion_niche(b):
    """延景楼下侧洞。由南洞口斜入，循石龛下转北见天隙。支洞剖面推演。"""
    # 留出土石山心的实肋。逐行放宽，先见侧龛，再绕过叠石，接原竖隙。
    rows=((804,4922,4923,72),(805,4922,4924,72),(806,4923,4924,72),
          (807,4923,4925,73),(808,4922,4926,74),(809,4921,4926,75),
          (810,4921,4925,75),(811,4920,4924,74),(812,4919,4923,73),
          (813,4919,4921,73),(814,4918,4920,72),(815,4918,4919,72))
    for c,l,r,h in rows:
        for a in range(l,r+1):
            y=h-(a in (l,r) and r-l>1)
            b.set(a,68,c,'stone' if (a+c)%4 else 'tuff')
            b.fill(a,69,c,a,y,c,'air')
            if y<=72 and b.get(a,y+1,c) not in (None,'air') and b.get(a,y+2,c) not in (None,'air'):
                b.set(a,y+1,c,'andesite_slab[type=top]')
    # 西侧留石额，下收为凹腔，露出错台矮石。东侧折穿一眼石隙。
    for c,l in ((808,4921),(809,4919),(810,4919),(811,4919)):
        b.fill(l,70,c,4921,72,c,'air')
        b.set(l,69,c,'andesite_slab')
    b.fill(4926,70,810,4928,72,810,'air')
    b.fill(4927,71,809,4928,71,811,'air')
    b.fill(4927,71,804,4927,72,809,'air')
    b.set(4926,72,810,'andesite_slab[type=top]')
    b.set(4923,75,810,'tuff')
    b.set(4923,74,810,'andesite_slab[type=top]')


def _lion_library_porch(b):
    """清閟阁前廊按图40与图2-2B-57的五间柱缝落柱。两端接原廊，勿伸入过河廊。"""
    # 五开间与南檐同缝。原先通廊在上层柱后的下一格另排短柱，明间池边亦有一柱。
    # 后排借阁柱，去掉错缝柱脚、横枋和灯。保留南向明间原石阶和两端高差。
    columns=(4807,4815,4823,4833,4841,4849)
    b.fill(4807,71,782,4849,74,782,'air')
    for x in range(4807,4850):
        if x not in columns:
            b.fill(x,73,783,x,74,783,'air')
        b.fill(x,73,784,x,74,785,'air')
        b.fill(x,70,786,x,73,786,'air')
    b.fill(4807,74,786,4849,74,786,'dark_oak_log[axis=x]')
    b.fill(4807,74,783,4849,74,783,'dark_oak_log[axis=x]')
    for x in columns:
        b.set(x,70,786,'smooth_stone')
        b.fill(x,71,786,x,73,786,WOOD)
        b.fill(x,74,783,x,74,786,'dark_oak_log[axis=z]')
        b.set(x,73,785,'dark_oak_stairs[half=top,facing=south]')
        b.set(x,73,783,'stripped_warped_stem')
        b.set(x,74,783,'dark_prismarine')
    for x in (4811,4819,4837,4845):
        b.set(x,73,786,'mangrove_planks')
        b.set(x,72,786,'lantern[hanging=true]')
    # 西折角廊面低于阁阶一格，与原东侧踏步相应，做窄阶接平台。
    b.fill(4805,70,782,4805,70,784,'stone_brick_stairs[facing=east]')
    # 样073-2及图2-2B-57。阁东西山和小香幢西侧均见短墙对出，
    # 中断留过口，三处横穿。墙厚、过梁及抹面色拟，不安门扇。
    for x,side in ((4806,-1),(4850,1)):
        b.fill(x,71,780,x,73,782,'white_terracotta')
        b.fill(x,71,783,x,73,783,WOOD)
        b.fill(x,71,786,x,73,786,'white_terracotta')
        b.fill(x,74,780,x,74,786,'dark_oak_log[axis=z]')
        b.fill(x,70,785,x-side,70,786,'smooth_stone')
        face='east' if side<0 else 'west'
        b.set(x+side,70,785,f'stone_brick_stairs[facing={face}]')
    b.fill(4877,70,782,4877,73,782,'white_terracotta')
    b.fill(4877,70,786,4877,73,786,'white_terracotta')
    b.fill(4877,73,782,4877,73,786,'dark_oak_log[axis=z]')
    # 卷570页133明确外檐题额，卷3图41黄签作清閟阁。层位与匾色为拟。
    b.fill(4826,84,783,4830,84,783,'blue_terracotta')
    b.plaque(4828,84,784,'清閟閣')


def _lion_study(b):
    """清閟阁座屏、延景楼宝座床、云林石室宝座。卷570页133至134，形制、落间拟。"""
    _lion_library_porch(b)
    # 阁下西次间屏座，屏扇两旁前折，明间留出南北贯通的视线。
    b.fill(4817,71,771,4823,71,774,'spruce_planks')
    b.fill(4819,71,775,4821,71,775,'spruce_stairs[facing=north]')
    for a in range(4817,4824):
        c=771+int(a in (4817,4823))
        top=75+int(abs(a-4820)<2)
        b.fill(a,72,c,a,top,c,'dark_oak_planks')
        if a%2==0:
            b.fill(a,73,c,a,top-1,c,'birch_planks')
        b.set(a,top+1,c,'dark_oak_slab')
    for a in (4819,4821):
        b.set(a,72,773,'dark_oak_planks')
        b.set(a,73,773,'dark_oak_slab')
    b.set(4820,72,773,'spruce_stairs[facing=north]')
    # 东次间分格书匣及阅案，不仿画帖书影。
    for c in (771,778):
        b.fill(4833,71,c,4838,73,c,'bookshelf')
        b.fill(4833,74,c,4838,74,c,'dark_oak_slab')
        for a in (4832,4835,4839):
            b.fill(a,71,c,a,74,c,'dark_oak_planks')
    b.fill(4835,71,773,4835,71,776,'dark_oak_slab[type=top]')
    b.set(4835,72,774,'birch_slab')
    # 两山楼西次间，东次间仍能上下木梯。
    b.fill(4920,82,810,4923,82,812,'dark_oak_planks')
    b.fill(4920,83,810,4923,83,810,'spruce_stairs[facing=north]')
    b.fill(4921,83,811,4922,83,812,'yellow_carpet')
    for a in (4920,4923):
        b.fill(a,83,811,a,83,812,'dark_oak_slab')
    b.fill(4921,82,814,4922,82,814,'spruce_slab[type=top]')
    b.set(4923,70,767,'spruce_stairs[facing=north]')
    for a in (4922,4924):
        b.set(a,70,767,'dark_oak_planks')
        b.set(a,71,767,'dark_oak_slab')
    b.fill(4922,70,766,4924,71,766,'spruce_planks')
    b.fill(4922,72,766,4924,72,766,'dark_oak_slab')
    b.set(4923,72,766,'birch_planks')


def _lion_fold(b):
    """纳景堂南曲廊。两侧山石止于柱外，借什锦窗分看院落与石峰。"""
    rocks={'tuff','cobblestone','stone','andesite','mossy_cobblestone','andesite_slab'}
    for x,z,X,Z in ((4870,824,4874,852),(4872,850,4904,854),(4902,832,4906,852)):
        for a in range(x,X+1):
            for c in range(z,Z+1):
                for h in range(70,75):
                    if b.get(a,h,c) in rocks:
                        b.set(a,h,c,'air')
    # 西廊中间一间东西穿行，西达山口，东下院心。东廊北端亦可下阶。
    for a,face in ((4869,'east'),(4875,'west')):
        b.fill(a,68,842,a,68,844,'polished_andesite')
        b.fill(a,69,842,a,69,844,'stone_brick_stairs[facing='+face+']')
        b.fill(a,70,842,a,73,844,'air')
    b.fill(4867,68,842,4868,68,844,'stone')
    b.fill(4867,69,842,4868,73,844,'air')
    b.fill(4903,69,831,4905,69,831,'stone_brick_stairs[facing=south]')
    b.fill(4903,70,831,4905,73,831,'air')
    b.fill(4899,68,829,4905,68,830,'polished_andesite')
    b.fill(4899,69,829,4905,73,830,'air')
    # 上沿、束腰与下肩分配凹凸，净孔高度以廊内平视能见为准。图未给纹样。
    def opening(x,z,n,along,shape):
        for j in range(n):
            a,c=(x+j,z) if along else (x,z+j)
            r=min(j,n-1-j)
            b.set(a,70,c,'polished_andesite' if r==0 else 'dark_oak_slab')
            b.set(a,73,c,'dark_oak_planks' if r==0 else 'dark_oak_slab[type=top]')
            if r==0:
                b.fill(a,71,c,a,72,c,'white_terracotta')
            elif r==1:
                face=(('west','east') if along else ('north','south'))[j>1]
                if shape!=1:
                    b.set(a,72,c,'dark_oak_stairs[half=top,facing='+face+']')
                if shape!=2:
                    b.set(a,71,c,'dark_oak_stairs[facing='+face+']')
            elif shape==2:
                b.set(a,70,c,'dark_oak_fence')
    for c,n,i in ((831,4,1),(836,5,2),(847,5,0)):
        opening(4874,c,n,False,i)
    for c,n,i in ((833,6,1),(840,5,0),(846,6,2)):
        opening(4902,c,n,False,i)
    # 依展43与样073-2。窗框按原横梁分格，X4891留柱，东邻一扇从4892起。
    for a,n,i in ((4873,5,2),(4879,6,0),(4886,5,1),(4892,6,0),(4899,5,2)):
        opening(a,854,n,True,i)
    b.fill(4894,71,854,4894,72,854,'air')


def _lion_najing_returns(b):
    """展43、样073-2。三间正堂前接两庑，廊下绕石，南廊外贴小石。"""
    # 堂前柱和两廊旧柱不完全合缝。东头沿南檐续出一小段，避谷口叠石，
    # 从原北阶落脚面反向起一级。西头在原两层檐下补接短枋和瓦披。
    for x in range(4899,4903):
        b.fill(x,69,823,x,69,825,STONE)
    b.fill(4899,69,826,4901,69,826,STONE)
    b.fill(4898,69,827,4901,69,827,STONE)
    b.fill(4899,69,828,4901,69,828,'stone_brick_stairs[facing=north]')
    b.fill(4898,68,828,4902,68,830,PAVING)
    b.fill(4898,69,828,4898,69,830,'smooth_stone')
    b.fill(4899,68,831,4902,68,831,'andesite')
    def pier(x,z):
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,72,z,WOOD)
        b.set(x,73,z,'dark_prismarine')
    for x,z in ((4902,823),(4898,826),(4898,830)):
        pier(x,z)
    # 石脚最高处贴在廊外，北折角借石下短柱。北段靠院一侧开槛，供东西对看。
    b.set(4902,72,827,'smooth_stone')
    b.set(4902,73,827,WOOD)
    b.fill(4898,70,827,4898,70,829,'dark_oak_slab')
    # 什锦窗见卷6，转角处折边、灯位仅示意。
    for z,face in ((827,'north'),(829,'south')):
        b.set(4898,71,z,'dark_oak_stairs[facing='+face+']')
        b.set(4898,72,z,'dark_oak_stairs[half=top,facing='+face+']')
    b.fill(4898,73,827,4898,73,829,'dark_oak_slab[type=top]')
    b.fill(4899,70,823,4901,70,823,'dark_oak_fence')
    b.fill(4898,74,823,4902,74,823,'dark_oak_log[axis=x]')
    b.fill(4898,74,825,4900,74,825,'dark_oak_log[axis=x]')
    b.fill(4898,74,826,4898,74,830,'dark_oak_log[axis=z]')
    b.fill(4902,74,823,4902,74,832,'dark_oak_log[axis=z]')
    for z in (827,830):
        b.fill(4898,74,z,4902,74,z,'dark_oak_log[axis=x]')
    b.fill(4902,74,832,4906,74,832,'dark_oak_log[axis=x]')
    b.fill(4904,74,831,4904,74,832,'dark_oak_log[axis=z]')
    b.set(4900,73,827,'lantern[hanging=true]')
    b.set(4899,73,827,'dark_oak_stairs[half=top,facing=west]')
    b.set(4901,73,827,'dark_oak_stairs[half=top,facing=east]')
    b.fill(4874,74,825,4874,74,826,'dark_oak_log[axis=z]')
    b.fill(4874,74,826,4875,74,826,'dark_oak_log[axis=x]')
    # 两股卷棚取相接处较高一坡。近峰侧收短出檐，原石眉留在瓦下。
    for z in range(822,833):
        for x in range(4898,4906):
            d=min(max(abs(x-4900),824-z,z-830),
                  max(abs(z-830),4900-x,x-4904),
                  max(abs(x-4904),830-z),
                  max(abs(z-824),x-4900))
            if d>3 or (x>4902 and z<829) or (x==4905 and z<831):
                continue
            if b.get(x,75,z) in (None,'air'):
                b.set(x,75,z,'deepslate_tile_slab' if d==3 else 'deepslate_tiles')
            if d<2 and b.get(x,76,z) in (None,'air'):
                b.set(x,76,z,'polished_deepslate' if d==0 else 'deepslate_tile_slab')
    for z in range(824,828):
        if z in (824,827):b.set(4875,75,z,'deepslate_tiles')
        b.set(4874,76,z,'deepslate_tile_slab')
    # 图40、41南廊中段外缘，石丛的宽约一个廊格。只在原干岸上层叠，
    # 不把整理图的小缺画成通向水中的门，不碰南水关和图41拟坝。
    for z,x,levels in ((855,4884,'1232432'),(856,4885,'12231'),(857,4887,'21')):
        for i,v in enumerate(levels):
            h=int(v)
            raw=('andesite','stone','tuff','mossy_cobblestone')[(i+z)%4]
            if h>1:b.fill(x+i,69,z,x+i,68+h//2,z,raw)
            if h%2:b.set(x+i,69+h//2,z,'andesite_slab' if i%2 else 'cobblestone_slab')


def _lion_pool(b):
    """图91延景楼东北的环形山坳，参图2-2B-57取小池。与西面方池分开。"""
    # 东墙及其内侧山脚路不动。水线避开南洞的步面，朝西探入原石眼下。
    spans=((4943,4945),(4941,4947),(4940,4947),(4939,4948),(4939,4948),
           (4939,4948),(4938,4948),(4938,4948),(4939,4948),(4939,4948),
           (4940,4948),(4941,4947),(4942,4946),(4944,4945))
    wet=set()
    for z,(l,r) in enumerate(spans,786):
        b.water(l,z,r,z)
        for x in range(l,r+1):
            wet.add((x,z))
            # 撤去旧山脚。水面以下的空间应由池水与池底填充。
            for h in range(62,66):
                b.blocks.pop((x,h,z),None)
            b.fill(x,66,z,x,68,z,'air')
            # 西壁留挑石，洞额有起伏。东半池向天，光由峰侧斜照。
            if 789<=z<=797 and x<=4942:
                top=70+(x-l)//2+(791<=z<=795)
                b.fill(x,69,z,x,top,z,'air')
                if b.get(x,top+1,z) not in (None,'air'):
                    b.set(x,top+1,z,'andesite_slab[type=top]')
            else:
                b.fill(x,69,z,x,88,z,'air')
    for x,z in sorted(wet):
        for i,j in ((0,1),(0,-1),(1,0),(-1,0)):
            a,c=x+i,z+j
            if (a,c) not in wet:
                b.fill(a,62,c,a,68,c,('andesite','tuff','stone')[(a+c//2)%3])
    # 过东洞门后偏北可折到池沿。西北留抹角，东岸垒低湖石。
    for z,l,r in ((799,4946,4948),(800,4943,4948),(801,4943,4948),(802,4944,4947)):
        b.fill(l,68,z,r,68,z,'stone')
        b.fill(l,69,z,r,88,z,'air')
    for x,z,h in ((4941,785,3),(4942,785,4),(4942,786,2),(4943,785,1),
                  (4946,786,1),(4947,786,2),(4948,787,4),(4948,788,3),
                  (4949,788,2),(4949,789,1),(4949,793,1),(4949,794,3),
                  (4949,795,2),(4949,796,1),(4948,797,1),(4947,798,2)):
        b.fill(x,67,z,x,68+h,z,'tuff' if h<3 else 'andesite')
        if (x+z)%3:
            b.set(x,69+h,z,'andesite_slab')
    # 临池一侧偏伸向水，岩腹背后留实肋承托石眼。
    b.fill(4942,77,790,4942,81,796,'andesite')
    b.fill(4943,78,791,4943,80,795,'tuff')
    b.fill(4943,74,791,4943,77,793,'stone')
    b.fill(4943,74,796,4943,78,796,'andesite')
    b.fill(4944,77,791,4944,78,793,'andesite')
    b.set(4944,76,793,'andesite_slab[type=top]')
    b.fill(4943,80,793,4943,81,796,'stone')
    b.fill(4942,81,792,4942,82,795,'tuff')
    b.fill(4943,82,793,4943,82,794,'andesite_slab')
    # 水洞的石根入水，孔腹仍露水线。东岸留一处两石间看洞的缺口。
    for a,c,h in ((4940,790,67),(4940,789,66),(4941,789,67),
                  (4940,796,66),(4941,796,67),(4941,797,68),(4942,797,66),
                  (4947,788,66),(4948,789,67),(4948,794,66)):
        b.fill(a,62,c,a,h,c,'andesite' if c%3 else 'stone')
    b.fill(4949,68,790,4950,68,792,'andesite')
    b.fill(4949,69,790,4950,73,792,'air')
    b.fill(4939,70,791,4940,71,791,'tuff')
    b.set(4940,69,791,'andesite_slab[type=top]')
    b.fill(4941,71,795,4941,72,795,'stone')
    b.set(4941,70,795,'andesite_slab[type=top]')


def _lion_two_pools(b):
    """延景楼南、东北两处闭合水面。图91、图41和图2-2B-57。水位取全园同标高。"""
    # 楼南北壁承周廊，留出挤向西面的山谷，南端收窄。东北池向山腹扩水，不改东墙脚。
    south=((4921,4932),(4919,4934),(4918,4934),(4917,4935),(4917,4935),
           (4917,4935),(4918,4934),(4919,4933),(4921,4933),(4922,4930),(4925,4927))
    north=((4942,4945),(4939,4945),(4937,4945),(4936,4945),(4935,4945),
           (4935,4945),(4934,4945),(4934,4945),(4934,4945),(4935,4945),
           (4935,4945),(4936,4945),(4937,4945),(4938,4945),(4940,4945),(4942,4945))
    wet=set()
    rock=('andesite','tuff','stone','andesite','stone')
    # 已有水面与原石根在第二次叠石时原位保留。
    existing={(x,z) for l,t,r,u in b.waters if r>=4934 and l<=4949 and 785<=t<=800
              for x in range(l,r+1) for z in range(t,u+1)}
    for start,rows in ((819,south),(785,north)):
        for z,(l,r) in enumerate(rows,start):
            add=[x for x in range(l,r+1) if (x,z) not in existing]
            if not add:
                continue
            b.water(min(add),z,max(add),z)
            for x in add:
                wet.add((x,z))
                for h in range(61,66):
                    b.blocks.pop((x,h,z),None)
                if start==819:
                    b.fill(x,66,z,x,87,z,'air')
                else:
                    # 原来西峰下的中空石眼仍留在高处，池心露天。池西有浅龛临水。
                    cap=88 if x>=4939 and (z<789 or z>797) else 71+min(3,(x-l)//2)
                    b.fill(x,66,z,x,cap,z,'air')
    for x,z in sorted(wet):
        for dx,dz in ((1,0),(0,1),(-1,0),(0,-1)):
            a,c=x+dx,z+dz
            if (a,c) not in wet and (a,c) not in existing:
                b.fill(a,61,c,a,68,c,rock[(a+c//3)%5])
    # 让岩脚罩住水线。楼下东、西围石不走直壁，池南留不规则的浅缺。
    def tooth(x,z,dx,dz,base,top):
        for h in range(base,top+1):
            a=x+int(h>=base+2)*dx
            c=z+int(h>=base+2)*dz
            b.set(a,h,c,rock[(a+c+h//3)%5])
            if h<=base+2:
                b.set(x,h,z,rock[(x+z+h//3)%5])
        if (x+z)%2:b.set(a,top+1,c,'andesite_slab')
    for x,z,dx,dz,t in ((4922,818,0,1,76),(4925,818,0,1,73),(4926,818,0,1,72),
                        (4929,818,0,1,78),(4930,818,0,1,75),(4932,818,0,1,73),
                        (4935,820,-1,0,77),(4935,821,-1,0,75),(4936,824,-1,0,73),
                        (4935,825,-1,0,71),(4934,827,-1,0,74),(4933,828,0,-1,72),
                        (4931,828,0,-1,69),(4929,829,0,-1,68),(4924,829,0,-1,69),
                        (4921,828,0,-1,70),(4919,827,0,-1,71),(4918,826,0,-1,70),
                        (4917,821,0,1,72),(4918,820,1,0,74),(4920,819,0,1,71)):
        tooth(x,z,dx,dz,67,t)
    for x,z,top in ((4920,820,67),(4931,819,67),(4934,824,66),(4931,827,66),
                    (4928,828,66),(4936,790,68),(4935,791,67),(4935,794,67),
                    (4936,796,66),(4938,797,67)):
        b.fill(x,61,z,x,top,z,'andesite' if x%2 else 'stone')
    # 南面楼基依山。错落的石脊上有壁龛，支承廊下的台明，不动上层围栏和柱础。
    for x in range(4919,4935):
        for y in range(69,81):
            gap=(abs(x-4925)*2+abs(y-73))<5
            if gap:
                b.set(x,y,818,'air')
            elif b.get(x,y,818) not in (None,'air'):
                b.set(x,y,818,rock[(x//2+y//3)%5])
    for x,h in ((4920,76),(4921,75),(4924,78),(4927,76),(4928,78),(4931,75),(4933,73)):
        b.fill(x,h,819,x,80-(x%3),819,'stone' if x%2 else 'andesite')
        b.set(x,h-1,819,'andesite_slab[type=top]')
    # 东南面外壁削去齐顶的大块，洞眼与尖石错置。
    for x in range(4934,4944):
        for z in range(820,833):
            if (x,z) in wet:continue
            h=70+min(10,(x-4934)//2+abs(z-826)//2+(x+z)%3)
            for y in range(h+1,86):
                if b.get(x,y,z) not in (None,'air'):
                    b.set(x,y,z,'air')
    for x,z,h in ((4937,823,77),(4938,823,79),(4938,824,77),(4939,826,76),
                  (4939,828,78),(4938,828,76),(4937,829,74),(4936,829,73)):
        for y in range(69,h+1):
            a=x-(y>h-3)
            b.set(a,y,z,rock[(a+z+y//2)%5])
            if y==h-2:b.set(x,y,z,'stone')
    b.fill(4936,76,824,4938,77,826,'stone')
    b.fill(4937,73,824,4939,75,825,'air')
    b.set(4937,75,825,'andesite_slab[type=top]')


def _lion_south_landing(b):
    """图40、41与图57。亭心在纳景堂东廊外约八格，北入。双磴会于东北，再折西。"""
    rock=('stone','andesite','tuff','stone','andesite')
    # 西磴收尾在北磴平台西边。旧第129线在这里换向，不在亭东山石上另搭便道。
    for z in (840,841):
        b.set(4917,74,z,'andesite_stairs[facing=east]')
    for z in (839,840,841):
        b.set(4919,74,z,'stone')
        b.fill(4919,75,z,4919,80,z,'air')
    for x in range(4912,4920):
        b.fill(x,69,842,x,74,842,rock[x%5])
        b.fill(x,75,842,x,79,842,'air')
    for x in range(4913,4916):
        b.set(x,75,843,'stone_brick_stairs[facing=south]')
        b.fill(x,76,843,x,79,843,'air')
        b.set(x,75,853,'air')
    for s in PAIR:
        x=4914+2*s
        b.set(x,75,843,'polished_andesite')
        b.set(x,76,843,'stone_slab')
        for z in (845,851):
            b.set(x,80,z,'dark_prismarine')
            b.set(x-s,79,z,'spruce_stairs[half=top,facing='+('east' if s>0 else 'west')+']')
        # 两山的中柱略内收，六柱间有北面一处步口。短坐槛只收南面。
        b.set(4914+s*2,79,848,'spruce_stairs[half=top,facing='+('east' if s>0 else 'west')+']')
        b.set(4914+s*2,80,848,'dark_prismarine')
    for x in (4913,4914,4915):
        b.set(x,76,851,'dark_oak_planks')
        b.set(x,77,851,'dark_oak_fence')
        b.set(x,76,850,'spruce_slab')
    # 亭座向东续为三处收低的散石，不在移位后留下直削的正方台基。
    for z in range(843,854):
        for x in range(4918,4924):
            b.set(x,68,z,rock[(x+z)%5])
            if b.get(x,69,z) not in (None,'air'):continue
            h=74-(x-4918)+int((x+z)%3==2)-max(0,abs(z-848)-3)
            if h>=69:
                b.fill(x,69,z,x,h,z,rock[(x+z//2)%5])
                if (x+2*z)%4==3:b.set(x,h+1,z,'stone_slab')
    # 东南石根顺山退落，亭西仅到 X4908，不入纳景堂的出檐。
    for x,z,h in ((4909,845,74),(4909,846,76),(4908,847,73),(4909,849,74),
                  (4909,850,75),(4910,852,76),(4911,853,74),(4912,854,72),
                  (4913,853,74),(4914,853,73),(4915,853,74),(4916,854,73),
                  (4917,853,75),(4918,852,76),(4919,851,77),(4920,850,76),
                  (4919,849,76),(4920,848,77),(4921,848,75),(4921,847,76),
                  (4919,846,75),(4920,845,75),(4919,844,74),(4920,844,74),
                  (4921,843,76),(4922,842,77),(4923,842,76),(4922,844,75)):
        b.fill(x,69,z,x,h,z,rock[(x+z)%5])
        if h%2:b.set(x,h+1,z,'andesite_slab')


def _lion_split_path(b):
    """图41纳景堂东山脚：两道点线由长石脊分开。临池沿旧路，内侧从院外折出。"""
    rock=('stone','andesite','stone','tuff','andesite')
    # 西线在堂的东山与条石之间，北端上两个矮级，南端下到旧南磴旁。
    # 图中点线只指行路，谷道起落和覆石范围按山体、头高推拟。
    for z in range(811,836):
        x=4907 if z<817 or 821<=z<=826 else 4908
        w=3 if z in (811,812,816,817,820,821,826,827,833,834,835) else 2
        h=69+(814<=z<=822)+(817<=z<=819)
        up=z in (814,817)
        down=z in (819,822)
        top=h+3+(z in (812,815,816,828,830,833))
        for u in range(x,x+w):
            if z>=834 and u==4908:continue
            if h>69:b.fill(u,68,z,u,h-2,z,rock[(u+z)%5])
            b.set(u,h-1,z,'andesite_stairs[facing='+('south' if up else 'north')+']'
                  if up or down else rock[(z+u//2)%5])
            b.fill(u,h,z,u,top,z,'air')
    # 中脊下宽上薄。侧面夹隙分见石脚、洞外天光与旧廊。
    for z in range(813,832):
        a=4911 if z<818 or z>826 else 4910
        h=(75,76,76,77,76,74,73,74,76,76,75,74,73,74,75,77,76,75,74)[z-813]
        for x in range(a,min(a+2,4911 if z>=831 else 4912)):
            b.fill(x,69,z,x,h-2,z,rock[(x+z//3)%5])
            b.fill(x,h-1,z,x,h,z,rock[(x+z)%5])
        if z in (814,820,823,828,830):b.set(a,h+1,z,'andesite_slab')
    for x,z,h in ((4908,813,73),(4909,813,73),(4910,813,73),(4909,816,75),
                  (4910,816,75),(4909,820,74),(4910,820,74),(4909,828,73),
                  (4910,828,73),(4909,829,73),(4910,829,73),(4910,831,73)):
        b.fill(x,h,z,x,h+1,z,'andesite')
        b.set(x,h-1,z,'andesite_slab[type=top]')
    # 岩脊有断有续。两处露天，几块上挑的眉石在谷边压出明暗。
    for x,z,a in ((4907,814,74),(4908,814,74),(4907,815,74),(4908,815,75),
                  (4909,815,75),(4908,818,75),(4908,819,75),
                  (4907,821,74),(4908,821,74),(4907,822,73),(4908,822,73),
                  (4907,823,73),(4908,823,73),(4907,824,73),(4908,824,73),
                  (4907,825,73),(4908,825,73),(4907,826,73),(4908,826,73),
                  (4909,823,72),(4909,824,72),(4909,825,72),(4909,826,73),
                  (4908,830,73),(4909,830,73),(4908,831,73),(4908,832,73)):
        b.fill(x,a,z,x,84,z,'air')
    for x,z,y in ((4906,814,74),(4909,815,74),(4909,818,74),(4907,819,74),
                  (4907,820,73),(4906,822,73),(4909,822,72),(4909,824,70),
                  (4906,825,71),(4909,827,72),(4907,830,73),(4910,830,72)):
        b.set(x,y,z,'stone_slab[type=top]')
    b.fill(4906,70,822,4906,72,822,'air')
    b.fill(4906,70,823,4906,71,823,'air')
    b.fill(4905,71,822,4905,72,822,'air')
    b.set(4905,70,822,'andesite_slab')
    b.set(4905,69,822,'stone')
    b.set(4906,69,823,'andesite_slab')
    # 图41三间横屋南檐点线向东绕小石。转角石肩夹道，磴头不横断脊路。
    for x,z,L,H in ((4913,797,76,79),(4914,797,76,80),(4914,798,76,79),
                    (4913,798,76,78),(4915,798,76,79),(4915,797,76,78),
                    (4912,802,77,79),(4911,802,76,78),(4910,802,76,77),
                    (4913,801,79,80),(4914,801,79,80)):
        b.fill(x,L,z,x,H,z,rock[(x+z)%5])
        if H==80:b.set(x,H+1,z,'andesite_slab')
    b.set(4911,79,801,'stone_slab')
    b.set(4909,79,801,'andesite_slab')
    # 谷口与南亭北磴会合；不在纳景堂东廊重叠落柱。
    for z in (832,833):
        for x in range(4909,4913):
            b.set(x,68,z,'andesite')
            b.fill(x,69,z,x,72,z,'air')


def _lion_yunlin_front(b):
    """图40石室，图57第19。三间进深收至六格，东次间上口与南面正阶分开。"""
    from timber import _Frame, _rise
    # 浅进深会令通用木梯横转占住北壁。保留既有两跑，梯脚从东梢入，旧路线不改。
    b.fill(4930,70,765,4935,76,766,'air')
    b.fill(4930,77,765,4935,77,766,'spruce_planks')
    b.fill(4934,70,770,4935,74,770,'air')
    _rise(_Frame(b,4928,768,'s'),-8,8,-4,4,70,8)
    # 北背园墙，门开南面。楼上原北口对着栏杆，收为实壁。新南台在叠磴下穿过。
    b.fill(4920,69,770,4936,69,773,'polished_diorite')
    b.fill(4926,69,762,4930,69,762,'air')
    b.fill(4926,69,774,4930,69,774,'polished_diorite_stairs[facing=north]')
    for x in range(4920,4937):
        if x in (4920,4925,4931,4936):
            b.set(x,70,770,'polished_diorite')
            b.set(x,71,770,'calcite')
            continue
        b.fill(x,70,764,x,75,764,'calcite')
        b.set(x,70,764,'polished_diorite')
        b.set(x,75,764,'polished_diorite')
        b.fill(x,78,764,x,82,764,'calcite')
        b.set(x,78,764,'polished_diorite')
        b.set(x,82,764,'spruce_log[axis=x]')
        if x<=4924 or x in (4932,4933):
            b.fill(x,70,770,x,71,770,'polished_diorite')
            b.set(x,75,770,'calcite')
        if x in (4932,4933):
            b.fill(x,72,770,x,74,770,'calcite')
    for s in PAIR:
        side=4928+s*8
        for z in range(765,770):
            b.fill(side,71,z,side,75,z,'calcite')
            b.set(side,70,z,'polished_diorite')
            if z in (766,768):b.set(side,74,z,'polished_diorite')
        x=4928+s*3
        b.set(x,69,774,'polished_diorite')
        b.set(x,70,774,'polished_diorite_slab')
        for d,z,h in ((4,775,71),(5,775,73),(6,775,72),(6,776,73),(7,776,71),(5,776,72)):
            u=4928+s*d
            if s>0 and d<=6:continue
            b.fill(u,69,z,u,h,z,'andesite' if d%2 else 'stone')
            if h%2:b.set(u,h+1,z,'andesite_slab')
    # 资料3页91转述样072-3-1。石磴入上层东次间，北侧无第二条山路。
    # 明间南面取低槛作望口。砌法、开扇、靠梯收边和侧门细部均推拟。
    b.fill(4926,78,770,4930,78,770,'dark_oak_planks')
    b.fill(4926,79,770,4930,81,770,'air')
    b.fill(4926,82,770,4930,82,770,'spruce_log[axis=x]')
    for x in (4926,4930):
        b.fill(x,79,770,x,81,770,'stripped_dark_oak_log')
    b.fill(4932,77,770,4934,77,773,'polished_diorite')
    b.fill(4932,78,770,4934,81,773,'air')
    b.fill(4932,82,770,4934,82,770,'dark_oak_log[axis=x]')
    b.fill(4935,78,770,4935,81,770,'stripped_dark_oak_log')
    for x in (4931,4935):
        b.fill(x,77,772,x,77,774,'andesite')
        b.fill(x,78,772,x,78,774,'stone_slab')
        b.fill(x,69,773,x,76,773,'stone' if x==4935 else 'andesite')
    b.fill(4932,76,773,4934,76,773,'andesite')
    b.fill(4932,76,772,4934,76,772,'polished_diorite')
    b.set(4932,75,773,'andesite_stairs[facing=west,half=top]')
    b.set(4934,75,773,'andesite_stairs[facing=east,half=top]')
    # 南望石室见两侧峰石间的竹。按文字置成小丛，株数、高度、石形无量记。
    for u,v,h in ((4914,765,8),(4915,766,11),(4916,765,8),(4917,767,10),
                  (4918,769,9),(4918,772,11),(4918,773,8),
                  (4939,765,10),(4940,766,9),(4941,765,7),(4938,769,10),
                  (4941,771,9),(4941,773,11),(4942,774,8),(4940,776,9)):
        b.set(u,68,v,'coarse_dirt')
        for i in range(h):
            tip='large' if i>=h-2 else 'small' if i==h-3 else 'none'
            b.set(u,69+i,v,'bamboo[age=1,leaves='+tip+',stage='+str(int(i==h-1))+']')
    for x,z,lo,hi in ((4917,770,75,77),(4917,771,74,76),(4916,771,75,78),
                      (4916,772,76,77),(4939,772,74,77),(4939,771,74,76),
                      (4940,772,69,78),(4940,773,69,75)):
        b.fill(x,lo,z,x,hi,z,'tuff' if (x+z)%2 else 'andesite')
        if hi==78:b.set(x,79,z,'andesite_slab')


def _lion_yanjing_frame(b,x,z):
    """图40、图57第16。里三间，外绕一圈，每长边六柱，每山四柱，角柱合用。"""
    for i in range(-6,7):
        for j in range(-9,10):
            if abs(i)<5 and abs(j)<8:continue
            u,v=x+j,z+i
            if abs(i)<6 and abs(j)<9:
                b.set(u,89,v,'air')
                continue
            b.set(u,81,v,'smooth_stone')
            if i!=-6 or abs(j)>2:
                b.set(u,82,v,'dark_oak_fence')
            b.set(u,87,v,'dark_oak_planks')
            b.set(u,88,v,'spruce_planks')
            b.set(u,89,v,'dark_oak_fence')
            if abs(i)==6 and abs(j) in (3,7,9) or abs(j)==9 and abs(i)==4:
                b.fill(u,82,v,u,94,v,WOOD)
                b.set(u,82,v,'smooth_stone')
                b.set(u,88,v,'dark_oak_log')
                b.set(u,93,v,'dark_prismarine')
                for y in (86,93):
                    # 两道外柱与里柱相向。回廊宽两格柱距，角间作短系枋。
                    if abs(i)==6 and abs(j)!=9:
                        b.set(u,y,v-(1 if i>0 else -1),'dark_oak_log[axis=z]')
                    if abs(i)==4:
                        b.set(u-(1 if j>0 else -1),y,v,'dark_oak_log[axis=x]')
    for s in PAIR:
        for y in (86,93):
            for t in PAIR:
                b.set(x+8*s,y,z+6*t,'dark_prismarine')
                b.set(x+9*s,y,z+5*t,'dark_prismarine')
                b.set(x+4*s,y,z+6*t,'spruce_stairs[half=top,facing='+('west' if s>0 else 'east')+']')
                b.set(x+6*s,y,z+6*t,'spruce_stairs[half=top,facing='+('east' if s>0 else 'west')+']')
        # 北向石磴里口约五格。两边各放一条与末级同高的踏石和一对侧石。
        b.fill(x+2*s,77,z-8,x+2*s,80,z-8,'andesite')
        b.fill(x+2*s,77,z-7,x+2*s,80,z-7,'stone')
        b.set(x+2*s,81,z-7,'andesite_stairs[facing=south]')
        b.fill(x+2*s,82,z-8,x+2*s,86,z-7,'air')
        for a in (7,8):
            b.fill(x+3*s,78,z-a,x+3*s,81,z-a,'andesite')
            b.set(x+3*s,82,z-a,'polished_andesite_slab')

    # 图2-2B-57第16。北、南内檐当心均有窄口，楼上沿用同轴。槛扇式样取拟。
    for s in PAIR:
        z1=z+4*s
        for y in (82,89):
            for j in PAIR:
                u=x+j*2
                b.fill(u,y,z1,u,y+3,z1,'stripped_dark_oak_log')
                b.set(u,y,z1,'polished_andesite' if y==82 else 'dark_oak_planks')
                b.set(x+j,y+3,z1,'dark_oak_stairs[half=top,facing='+('east' if j>0 else 'west')+']')
            b.fill(x-2,y+4,z1,x+2,y+4,z1,'dark_oak_log[axis=x]')
        # 上檐在十六外柱之上收一圈檐枋，内外长檐之间仍净留一格。
        b.fill(x-9,94,z+6*s,x+9,94,z+6*s,'dark_oak_log[axis=x]')
        b.fill(x+9*s,94,z-5,x+9*s,94,z+5,'dark_oak_log[axis=z]')
    # 资料570页134，延景楼外檐额。南望池面的上檐为挂位推定，保留原南廊视线。
    b.fill(x-2,93,z+6,x+2,93,z+6,'blue_terracotta')
    b.plaque(x,93,z+7,'延景樓',facing='south')

def _lion_south_pass(b):
    """卷四图41的双路和南亭北侧步口。图示山脚无洞高，路在叠石间的开合与级数均拟。"""
    rock=('andesite','stone','tuff','stone','andesite')
    # 把原来侵入池中的南支退至池西。岩肩间转出水光，南行低段在近池处微降。
    for z,l,r,h in ((812,4914,4917,73),(813,4914,4917,73),(814,4913,4917,74),
                    (815,4912,4916,74),(816,4912,4915,73),(817,4911,4914,72),
                    (818,4911,4914,72),(819,4911,4914,73),(820,4912,4914,73),
                    (821,4912,4915,74),(822,4912,4915,73),(823,4912,4916,73),
                    (824,4912,4916,74),(825,4912,4916,73),(826,4912,4916,73),
                    (827,4911,4916,72),(828,4911,4916,73),(829,4911,4917,73),
                    (830,4911,4917,73),(831,4910,4917,73),(832,4910,4917,74),
                    (833,4910,4916,73),(834,4909,4914,72),(835,4909,4912,73)):
        for x in range(l,r+1):
            top=h-(x==l)
            b.set(x,68,z,rock[(x//2+z)%5])
            b.fill(x,69,z,x,top,z,'air')
            if x in (l,r) and b.get(x,top+1,z) not in (None,'air'):
                b.set(x,top+1,z,'andesite_slab[type=top]')
    # 洞壁贴池处开一低口，过坎临水。上沿出挑但不能遮住回望周廊的视角。
    for z in range(822,826):
        b.set(4915,68,z,'andesite_stairs[facing=west]')
        b.set(4916,68,z,'air')
        b.set(4916,67,z,'stone')
        b.fill(4916,69,z,4916,75,z,'air')
    b.fill(4914,74,820,4915,75,823,'stone')
    b.fill(4915,74,824,4915,75,825,'andesite')
    b.fill(4916,69,820,4916,74,821,'stone')
    b.fill(4915,76,821,4916,77,822,'andesite')
    b.set(4915,73,822,'andesite_slab[type=top]')
    b.fill(4912,73,826,4914,74,828,'tuff')
    b.fill(4911,72,827,4911,75,828,'stone')
    # 点状路从南亭以前横过池脚，依图41斜方形和图57的石级取折路低台。
    for z,l,r in ((828,4915,4919),(829,4915,4921),(830,4915,4924),
                  (831,4915,4929),(832,4914,4930),(833,4922,4932),(834,4926,4932)):
        for x in range(l,r+1):
            b.set(x,68,z,rock[(x+z//2)%5])
            b.fill(x,69,z,x,86,z,'air')
    for x in range(4916,4921):
        b.fill(x,69,833,x,82,838,'air')
    # 三格净宽的北磴。上接旧西磴落脚，再走原亭前一级。
    for j in range(6):
        z=833+j
        for x in range(4917,4920):
            b.fill(x,68,z,x,68+j,z,'stone' if x%2 else 'andesite')
            b.set(x,69+j,z,'andesite_stairs[facing=south]')
        for x in (4916,4920):
            tip=69+j+(j in (2,4))
            b.fill(x,68,z,x,tip,z,rock[(x+j)%5])
            if j==4:b.set(x,tip+1,z,'stone_slab')
    for x,z,h in ((4915,834,72),(4915,835,74),(4915,836,75),(4914,837,74),
                  (4921,837,77),(4922,837,76),(4921,836,75),(4922,835,74),
                  (4921,834,72),(4920,833,70),(4923,836,74),(4923,838,76)):
        b.fill(x,69,z,x,h,z,rock[(x+z)%5])
        if h%2:b.set(x,h+1,z,'andesite_slab')
    # 南岸从两处矮峰间向北望楼。收窄、压低原石脊，避免岩腹悬挑到新池上。
    for z in range(827,839):
        for x in range(4917,4937):
            if z<830 and x<4921:continue
            cap=70+max(0,abs(x-4925)-4)//2+max(0,z-832)//2
            if x<=4923 and z>=833:continue
            for y in range(cap+1,86):
                if b.get(x,y,z) not in (None,'air'):
                    b.set(x,y,z,'air')
    for x in range(4924,4929):
        b.fill(x,68,830,x,68,831,'stone')
        b.fill(x,69,830,x,74,831,'air')
    for x in (4923,4929):
        b.fill(x,69,830,x,70,830,'tuff')
        b.set(x,71,830,'stone_slab')
    _lion_south_landing(b)
    _lion_split_path(b)
    # 低石沿从上向池边收，留北望楼下小池的一线。岩壁深浅随岸，不改新水边。
    for z in range(833,838):
        for x in range(4920,4924):
            h=69+z-833+(x==4923 and z>=835)
            b.fill(x,h+1,z,x,86,z,'air')
            if x==4920:b.set(x,h,z,'stone')
    for z in range(827,831):
        for x in range(4921,4927):
            b.fill(x,69,z,x,76,z,'air')
    b.set(4921,69,829,'andesite_slab')
    b.set(4927,69,830,'stone_slab')
    # 周廊南面的东次间安矮坐槛。临栏可俯看崖下水，仍让明间与转角通行。
    b.fill(4930,82,817,4933,82,817,'dark_oak_slab')


def _lion_rocks_north(b):
    """图2-2B-57第17号的西侧短磴与三间横屋。两段落位据图，级数、坐槛、岩面为拟。"""
    stone=('andesite','tuff','stone','andesite','stone')
    # 原北檐三格步口接山脊。西南和西北两处磴道分落两坡，循西墙外折入明间。
    def tread(x,y,z,face=''):
        b.fill(x,68,z,x,y-2,z,stone[(x+z//3)%5])
        b.set(x,y-1,z,'andesite_stairs[facing='+face+']' if face else 'andesite')
        b.fill(x,y,z,x,83,z,'air')
    for x,h in enumerate((69,69,70,71,71,72,73,73,74,75,76,76,76),4894):
        for z in (801,802):
            tread(x,h,z,'east' if x in (4896,4897,4899,4900,4902,4903,4904) else '')
    for x in (4905,4906):
        tread(x,77,800,'north')
        tread(x,78,799,'north')
        tread(x,79,798,'north')
    # 原踏步西旁收边，不挡南侧人行，也不压住下方洞顶。
    for x,z,h in ((4896,800,71),(4897,800,73),(4899,800,74),(4900,800,75),
                  (4901,800,77),(4902,800,76),(4903,800,78),(4904,799,78),
                  (4904,800,77),(4907,799,78),(4907,800,78),(4907,801,77),
                  (4897,803,71),(4900,803,74),(4901,803,73),(4903,803,76),
                  (4904,803,76),(4906,803,77),(4907,803,74)):
        b.fill(x,69,z,x,h,z,stone[(x+z)%5])
        if (x+z)%3==1:b.set(x,h+1,z,'andesite_slab')
    for z,h in ((787,73),(788,74),(789,74)):
        for x in (4901,4902):
            tread(x,h,z,'south' if z!=789 else '')
    for z in (789,790):
        for x in (4898,4899):tread(x,75,z)
    tread(4900,75,789,'west')
    for z,h in ((791,76),(792,77),(793,78),(794,78),(795,78)):
        for x in (4898,4899):tread(x,h,z,'south' if z<=793 else '')
    for z in (793,794,795):tread(4900,79,z,'east')
    for x,z,h in ((4897,789,75),(4897,790,76),(4897,792,77),(4897,794,79),
                  (4898,788,75),(4899,788,76),(4900,788,76),(4899,796,79),
                  (4898,796,78),(4897,796,76),(4896,794,75),(4896,795,73)):
        b.fill(x,69,z,x,h,z,stone[(x+z)%5])
    # 四对原柱仍分三间。东西边间用矮坐槛，西山面正中、东侧北口和南北明间相通。
    for x in (4901,4904,4908,4911):
        for z in (791,797):
            b.set(x,79,z,'smooth_stone')
            for i in PAIR:
                if 4901<x+i<4911:
                    b.set(x+i,83,z,'spruce_stairs[half=top,facing='+('east' if i<0 else 'west')+']')
    for x in (4902,4903,4909,4910):
        for z in (791,797):
            b.set(x,79,z,'dark_oak_planks' if x in (4902,4910) else 'dark_oak_slab[type=top]')
            b.set(x,80,z,'dark_oak_fence')
    for x in (4903,4909):
        b.set(x,79,792,'spruce_slab')
        b.set(x,79,796,'spruce_slab')
    # 南檐东端留一条折向山脊的石路，崖沿以石鼻断续遮护。
    for x,h in enumerate((78,78,78,78,78,79,79,79,79,79),4907):
        for z in (799,800):
            if x==4916:continue
            b.fill(x,74 if x>=4913 else 73,z,x,h-2,z,stone[(x+z)%5])
            b.set(x,h-1,z,'andesite_stairs[facing=east]' if x==4912 else 'stone')
            b.fill(x,h,z,x,82,z,'air')
    for x in range(4908,4916):
        b.set(x,77,801,'stone')
        b.fill(x,78,801,x,78+int(x>=4912),801,stone[x%5])
    for z in (799,800):b.set(4915,79,z,'andesite_stairs[facing=east]')
    b.fill(4916,76,801,4916,79,801,'stone')
    b.fill(4909,75,801,4911,76,801,'andesite')
    b.fill(4910,73,801,4910,75,801,'stone')
    b.fill(4907,77,801,4907,78,801,'andesite')
    b.set(4904,78,798,'smooth_stone')
    b.set(4904,77,799,'stone')

    # 北行石室的山谷西夹壁。洞顶在石磴下收窄，两段错落的透隙借自然光。
    for x,z,h in ((4917,801,71),(4919,801,72),(4920,802,70),(4920,804,70),
                  (4921,804,71),(4925,801,70),(4926,800,71),(4928,796,71),
                  (4924,797,73),(4924,798,72),(4923,799,71)):
        b.fill(x,69,z,x,h,z,stone[(x+z)%5])
        b.set(x,h+1,z,'andesite_slab')
    for x,z,h in ((4917,802,74),(4921,802,73),(4924,804,74),(4925,803,74),
                  (4926,802,74),(4928,799,73),(4928,796,73)):
        b.fill(x,h,z,x,h+1,z,stone[(x+z)%5])
        b.set(x,h-1,z,'andesite_slab[type=top]')
    # 东北池西侧的谷口。石级低一格到临水小台，错牙石壁向上收为洞眉。
    for x,l,r,h in ((4926,792,796,73),(4927,792,796,73),(4928,792,795,73),
                    (4929,792,794,72),(4930,792,794,72),(4931,791,794,73),
                    (4932,791,795,74),(4933,792,794,74)):
        for z in range(l,r+1):
            b.set(x,68,z,'andesite' if x%2 else 'stone')
            b.fill(x,69,z,x,h,z,'air')
    for z in (792,793,794):
        b.set(4931,68,z,'andesite_stairs[facing=west]')
        for x in (4932,4933):
            b.set(x,67,z,'stone')
            b.set(x,68,z,'air')
    for x,z in ((4929,792),(4930,794),(4931,791),(4932,795)):
        b.set(x,72,z,'andesite_slab[type=top]')
        b.fill(x,73,z,x,75,z,'stone')
    for z in range(791,796):
        for x in range(4934+(z in (791,795)),4939):
            b.fill(x,69,z,x,73,z,'air')
            if z in (791,795) and x%2:
                b.fill(x,73,z,x,76,z,'andesite')
                b.set(x,72,z,'andesite_slab[type=top]')
    # 隙眼在半山，不将图中闭合小池与西面水系相接。
    for x,z in ((4933,791),(4933,795),(4932,796)):
        b.fill(x,68,z,x,72,z,'stone' if z!=795 else 'andesite')
    b.fill(4933,73,791,4935,74,791,'stone')
    b.fill(4933,73,795,4935,74,795,'tuff')
    b.set(4934,72,791,'andesite_slab[type=top]')
    b.set(4934,72,795,'andesite_slab[type=top]')
    # 山脊与去石室的磴路在 Z788 相接。北侧中列原被横向磴尾整块压住。
    b.set(4917,77,788,'andesite_stairs[facing=south]')


def _lion_gate_room(b):
    """排架073-2值房。南北二格，北头贴小格。两格分间，不借三间屋的中央穿堂。"""
    from timber import _Frame, _roof
    # 图2-2B-57第21号的西侧短画偏北。维持西向，踏步改对北间。
    b.land(4870,739,4881,764,68)
    b.fill(4871,69,744,4881,69,764,'andesite')
    b.fill(4872,69,745,4880,69,763,'stone_bricks')
    b.fill(4873,69,746,4879,69,762,'spruce_planks')
    b.fill(4872,70,745,4880,75,763,'air')
    for z in (745,763):
        b.fill(4872,70,z,4880,70,z,STONE)
        b.fill(4872,71,z,4880,74,z,'white_terracotta')
    for x in (4872,4880):
        b.fill(x,70,746,x,70,762,'spruce_planks')
        b.fill(x,71,746,x,73,762,'white_stained_glass_pane')
        b.fill(x,74,745,x,74,763,'spruce_planks')
        b.fill(x,75,745,x,75,763,'dark_oak_log[axis=z]')
        for z in (747,752,756,759,761):
            b.fill(x,71,z,x,73,z,'stripped_dark_oak_log')
        for z in (745,754,763):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,74,z,'stripped_spruce_log')
            for side in (-1,1):
                if 745<z+side<763:
                    b.set(x,74,z+side,'dark_oak_stairs[half=top,facing='+('south' if side<0 else 'north')+']')
    for z in (745,754,763):
        b.fill(4871,75,z,4881,75,z,'dark_oak_log[axis=x]')
    _roof(_Frame(b,4876,754,'w'),76,19,9,2,'gable','gray','service',[-9,0,9])
    # 两开间共用一处踏跺。后墙不开无据的对穿口。
    b.fill(4870,69,748,4870,69,751,'stone_brick_stairs[facing=east]')
    b.fill(4872,70,748,4872,73,751,'air')
    for z in (748,751):
        b.fill(4873,70,z,4874,72,z,'spruce_planks')
        b.fill(4873,73,z,4874,73,z,'dark_oak_log[axis=x]')
    for x in (4873,4874,4878,4879):
        b.fill(x,70,754,x,72,754,'spruce_planks')
        b.set(x,73,754,'dark_oak_fence')
    b.fill(4873,74,754,4879,74,754,'stripped_spruce_log[axis=x]')
    # 生活器用仅示短凳、低案。南间沿后窗留榻，明路避开家具。
    for z in (749,758):
        b.fill(4873,75,z,4879,75,z,'stripped_spruce_log[axis=x]')
        b.set(4876,74,z,'lantern[hanging=true]')
    b.fill(4879,70,747,4879,70,751,'dark_oak_slab[type=top]')
    for z in (747,751):
        b.set(4879,70,z,'dark_oak_stairs[half=top,facing=west]')
    b.fill(4877,70,746,4878,70,746,'spruce_stairs[facing=north]')
    b.fill(4878,70,756,4879,70,761,'spruce_slab')
    b.fill(4878,70,761,4879,70,761,'spruce_stairs[facing=south]')
    b.fill(4873,70,761,4873,71,762,'spruce_planks')
    # 北端向东收窄，只作附格，不另立匾名。借主屋北山做南壁。
    b.fill(4871,69,739,4878,69,744,STONE)
    b.fill(4872,70,740,4877,74,744,'air')
    for x in (4872,4877):
        b.fill(x,70,740,x,73,744,'white_terracotta')
        for z in (740,744):
            b.set(x,70,z,'andesite')
            b.fill(x,71,z,x,73,z,'stripped_spruce_log')
        b.fill(x,74,740,x,74,744,'dark_oak_log[axis=z]')
    b.fill(4873,70,740,4876,74,740,'white_terracotta')
    b.fill(4874,71,740,4875,72,740,'white_stained_glass_pane')
    b.fill(4872,70,741,4872,72,743,'air')
    b.fill(4870,69,741,4870,69,743,'stone_brick_stairs[facing=east]')
    b.fill(4873,74,741,4876,74,744,'spruce_planks')
    b.fill(4871,74,739,4878,74,739,'dark_oak_log[axis=x]')
    for x in range(4871,4879):
        h=min(x-4871,4878-x)
        b.fill(x,75,739,x,75,744,'deepslate_tiles' if h else 'deepslate_tile_slab')
        if h>=2:b.fill(x,76,739,x,76,744,'polished_deepslate_slab' if h==2 else 'polished_deepslate')
    b.set(4875,73,742,'lantern[hanging=true]')
    # 门前铺一条沿溪的窄路。与现状岸线保持土埂。
    b.fill(4869,68,741,4870,68,765,'andesite')
    b.fill(4870,68,765,4881,68,766,'andesite')
    for z in (741,743,748,751,763):
        b.fill(4868,68,z,4870,68,z,'polished_andesite')
    b.fill(4868,68,741,4868,68,751,'stone')
    # 值房西踏跺外。只修枝压到第三格的两处，让人沿岸从树下看见门口。
    b.fill(4868,71,748,4869,71,748,'air')
    # 样073-2与图2-2B-57同见西檐线往南接到水门东翼。循东山外绕到小格。
    b.fill(4872,68,764,4872,69,771,STONE)
    b.fill(4872,70,764,4872,71,771,'light_gray_terracotta')
    b.fill(4872,72,764,4872,72,771,'andesite_slab')


def _lion_sluice_walk(b):
    """清閟阁与小香幢间。北为墙上石券，南为过河廊。样073-2红线拟坝不入实景。"""
    # 图203至205，券石分节、横石内凹一边。原诗石的位置取旧稿西翼，面北，不拟文。
    for x in (4860,4868):
        b.fill(x,61,771,x,67,787,STONE)
        b.fill(x,66,771,x,66,787,'polished_andesite')
        b.fill(x,68,771,x,68,781,'andesite')
        b.fill(x,68,782,x,68,787,'smooth_stone')
        for z in (772,774):
            b.fill(x,67,z,x,70,z,'polished_diorite')
            b.set(x,68,z,'polished_andesite')
        for z in (775,777,780):
            b.set(x,69,z,'andesite_slab')
    b.fill(4855,69,772,4858,70,772,'polished_diorite')
    b.fill(4855,69,771,4858,69,771,'air')
    b.fill(4855,68,771,4858,68,771,'polished_andesite')
    b.fill(4855,71,771,4858,71,771,'polished_andesite_slab')
    # 接住原东西翼，门外两侧还留走路的宽度。
    b.fill(4869,68,772,4874,69,774,STONE)
    b.fill(4869,70,772,4874,71,774,'light_gray_terracotta')
    b.fill(4869,72,772,4874,72,774,'andesite_slab')
    for x in (4869,4874):
        b.fill(x,69,772,x,71,774,'polished_andesite')
    for x,z0,z1 in ((4859,770,771),(4868,769,771)):
        for z in range(z0,z1+1):
            b.fill(x,62,z,x,67,z,STONE)
            b.set(x,66,z,'polished_andesite')
            b.set(x,68,z,'smooth_stone')
    # 西密东疏的两片池石，图41见两侧石隙，列石大小和透洞为推拟。
    def stones(x,z,rows):
        for j,row in enumerate(rows):
            for k,ch in enumerate(row):
                if ch=='.':continue
                a,c=x+k,z+j
                h=int(ch)
                b.set(a,68,c,'tuff')
                for y in range(h):
                    b.set(a,69+y,c,('tuff','stone','andesite','tuff','andesite')[(j*3+k+y//2)%5])
                if (2*j+k)%3!=1:b.set(a,69+h,c,'andesite_slab' if (k+j)%2 else 'stone_slab')
    stones(4854,775,('233441','344.52','123.41','2...12','..1.23','21..32','1...1.'))
    stones(4869,775,('.12...','13..2.','21..3.','1..23.','1..31.','11.12.','2..1..'))
    b.set(4857,71,777,'andesite_slab[type=top]')
    b.set(4857,72,777,'andesite')
    b.set(4857,72,776,'andesite')
    b.set(4857,73,776,'stone_slab')
    # 西翼、东翼各留折步，叠石间能走到岸前。两肩进廊均有一级抬升。
    for x in (4852,4876):
        b.fill(x,68,770,x+1,68,781,'andesite')
        b.fill(x,69,781,x+1,69,781,'stone_brick_stairs[facing=south]')
        b.fill(x,69,782,x+1,69,782,'polished_andesite')
    b.fill(4852,68,768,4857,68,769,'andesite')
    b.fill(4875,68,766,4876,68,772,'andesite')
    # 图41两侧有点划线，沿石隙分别折入廊。拟作两支贴岸石磴。
    for x,z0,z1 in ((4854,779,779),(4855,778,779),(4856,778,778),(4856,780,781),
                    (4857,776,780),(4870,778,779),(4871,777,781),(4872,775,777),
                    (4873,775,775),(4874,775,779),(4875,778,779)):
        b.fill(x,68,z0,x,68,z1,'stone')
    for x in (4856,4871):
        b.set(x,69,781,'stone_brick_stairs[facing=south]')
    # 西桥台折返到池口，收住临水端外露土层。东侧沿用原池岸。
    b.fill(4857,62,787,4859,67,787,STONE)
    b.fill(4857,66,787,4859,66,787,'polished_andesite')
    b.fill(4857,68,787,4859,68,787,'andesite')
    # 图40、41与图2-2B-57。过河廊端柱落岸，两框横跨七格，不在水中添墩。
    # 保持原脚面Y70，把托木和桥板收在同一层。廊下明水上方三格。
    for x in (4860,4868):
        for z in (782,786):
            b.set(x,69,z,'polished_andesite')
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,73,z,WOOD)
            b.set(x,73,z,'dark_prismarine')
            b.set(x,74,z,'dark_oak_log[axis=x]')
        b.fill(x,74,782,x,74,786,'dark_oak_log[axis=z]')
    for z in (782,786):
        b.fill(4861,70,z,4867,73,z,'air')
        b.fill(4861,69,z,4867,69,z,'stripped_dark_oak_log[axis=x]')
        b.fill(4861,70,z,4867,70,z,'mangrove_fence')
        b.fill(4861,74,z,4867,74,z,'dark_oak_log[axis=x]')
        b.set(4861,73,z,'mangrove_stairs[half=top,facing=west]')
        b.set(4867,73,z,'mangrove_stairs[half=top,facing=east]')
        b.set(4864,73,z,'lantern[hanging=true]')
    b.fill(4861,69,783,4867,69,785,'spruce_planks')
    b.fill(4861,69,784,4867,69,784,'stripped_spruce_log[axis=x]')
    _lion_arch_banks(b)


def _lion_arch_banks(b):
    """北水门。图40、41的石岸及贴墙石。石面分级推拟，不增跨溪通道。"""
    # 朱签上方的斜溪近墙渐收。原水线不变，直土坎只在水面以上换作高低错杂的岸脚。
    for x,z,h in ((4856,766,67),(4857,767,68),(4858,768,67),
                  (4859,769,68),(4865,763,66),(4866,764,67),
                  (4867,765,68),(4868,766,67),(4868,767,66),(4868,768,68)):
        b.set(x,66,z,'andesite' if (x+z)%3 else 'stone')
        if h>=67:b.set(x,67,z,'stone' if z%2 else 'tuff')
        if h>=68:b.set(x,68,z,'andesite' if z%2 else 'stone')
    # 西岸沿阁东两列旧步，分向石刻和券脚。东岸从值房檐前接石，墙根路仍经东夹口。
    for x,z in ((4857,768),(4858,769),(4858,770),(4869,766),(4869,767),
                (4869,768),(4869,769),(4869,770),(4870,770),(4871,770)):
        b.set(x,68,z,'stone' if (x+2*z)%3 else 'andesite')
    # 图40、图41北界从阁东山接券西肩。收回草缝，梁下保留两列原有脚位。
    # 西口不见东侧同样的门记，压石、夹口净宽按既有通道推拟。
    b.set(4850,71,772,'polished_andesite')
    b.set(4851,68,772,'andesite')
    b.set(4851,69,772,'stone_bricks')
    b.fill(4851,70,772,4851,71,772,'polished_andesite')
    b.fill(4850,72,772,4854,72,772,'polished_andesite')
    b.fill(4850,73,772,4854,73,772,'andesite_slab')
    # 院内两列点线仍从石隙达廊。借既有溪石找平到券肩，不给墙外另添台阶。
    b.set(4858,69,778,'stone_slab')
    b.fill(4859,70,778,4859,71,778,'air')
    b.set(4859,70,775,'tuff')
    b.set(4859,71,775,'stone_slab')
    b.set(4859,72,774,'air')
    b.set(4869,69,779,'stone_slab')
    b.set(4869,70,779,'air')
    b.set(4869,70,778,'air')
    b.set(4869,70,777,'andesite_slab')
    b.set(4870,70,777,'andesite')
    b.set(4870,71,776,'andesite_slab')
    b.set(4870,72,776,'air')
    b.fill(4870,70,775,4870,71,775,'tuff')



def _lion_stream_edge(b,x,z):
    """清淑斋南台。588展43量台阔148、深50，石脚在东半。样073-2同见。"""
    # 明间仍由上阶落到月台。临溪的栏口随东偏石脚，非再一组中轴面阔。
    front=z+18
    _apron(b,x,z+9,14,9,2,stairs=(),rail=True)
    b.fill(x+8,71,front,x+10,71,front,'air')
    b.fill(x+8,70,front,x+10,70,front,'stone_brick_stairs[facing=north]')
    b.fill(x+8,69,front+1,x+10,69,front+1,'andesite_stairs[facing=north]')

    # 一线台基，两段岸脚。原溪面不收窄，不向水下补柱。东石阶数、叠法均推拟。
    for i in range(-14,15):
        a=x+i
        if i<2:
            b.set(a,68,front+1,'smooth_stone')
            b.fill(a,66,front+2,a,67,front+2,STONE)
            b.set(a,68,front+2,'andesite' if i%4 else 'stone')
        else:
            b.set(a,68,front+1,'andesite' if i%3 else 'tuff')
            b.fill(a,66,front+2,a,68,front+2,'tuff' if i%3 else 'andesite')
    # 台沿向南一格后，西端旧平步与过溪磴仅差一级。靠现有堍石收一折。
    b.set(x-13,69,front+2,'andesite_stairs[facing=west]')
    # 偏东出石，沿台身散开，伸入溪面上方逐层收束。低岸的东西向行路留在第二列。
    for i,h in ((2,0),(3,1),(4,0),(5,0),(6,1),(7,1),(11,1),(12,0),(13,1)):
        a=x+i
        if h:b.set(a,69,front+1,'andesite' if i%2 else 'tuff')
        b.set(a,69+h,front+1,'andesite_slab' if i%3 else 'stone_slab')
    for i in (3,4,6,7,8,9,10,11,12):
        a=x+i
        b.set(a,66,front+3,'andesite_stairs[half=top,facing=north]')
        b.set(a,67,front+3,'andesite' if i%3 else 'tuff')
        if i in (4,7,8,11):b.set(a,68,front+3,'andesite_slab')
    for i in (7,8,9):
        b.set(x+i,66,front+4,'tuff' if i==8 else 'andesite')
    b.set(x+8,67,front+4,'stone_slab')


def _lion_qingshu(b,x,z):
    """卷3图40、卷4图2-2B-57。三间敞厅，副阶周匝，南面落一级至月台。"""
    from timber import _Frame, _roof, _brackets
    t=_Frame(b,x,z,'s')
    # 四角外廊随台明，前后檐各六柱，两山在内柱缝上各出二柱。为虹桥让出西中路。
    inside=(-10,-4,4,10)
    outer=(-13,*inside,13)
    b.fill(x-15,69,z-9,x+15,79,z+9,'air')
    b.fill(x-15,69,z-9,x+15,69,z+9,STONE)
    b.fill(x-15,70,z-9,x+15,70,z+9,'polished_andesite')
    b.fill(x-14,71,z-8,x+14,71,z+8,'smooth_stone')
    b.fill(x-13,71,z-7,x+13,71,z+7,'polished_andesite')
    b.fill(x-10,71,z-4,x+10,71,z+4,'spruce_planks')
    # 图2-2B-57第四处，内柱缝两山为长条，前后当心有缺口。仅压平槛线，不补隔扇。
    for i in PAIR:
        t.f(i*10,71,-3,i*10,71,3,'dark_oak_log[axis=z]')
        for j in PAIR:
            t.f(j*2,71,i*4,j*9,71,i*4,'dark_oak_log[axis=x]')
    for u in inside:
        t.f(u,78,-7,u,78,7,'dark_oak_log[axis=z]')
    for i in PAIR:
        for v in (4*i,7*i):
            t.f(-13,77,v,13,77,v,'dark_prismarine')
            t.f(-13,78,v,13,78,v,'dark_oak_log[axis=x]')
            for u in outer:
                t.s(u,72,v,'smooth_stone')
                t.f(u,73,v,u,76,v,WOOD)
                t.s(u,77,v,'cyan_terracotta')
        for u in (10*i,13*i):
            t.f(u,77,-7,u,77,7,'dark_prismarine')
            t.f(u,78,-7,u,78,7,'dark_oak_log[axis=z]')
        _brackets(t,outer,i*7,i,72,79,'study',2)
        # 内架靠梁留下短雀替，柱间不装窗扇。西口与虹桥相对，北面坐看石隙。
        for j in PAIR:
            fac='east' if i>0 else 'west'
            for u in (4,10):
                t.s(i*(u-1),76,j*4,'dark_oak_stairs[half=top,facing='+fac+']')
            for u in (10,13):
                t.s(i*u,76,j*3,'dark_oak_stairs[half=top,facing='+('north' if j<0 else 'south')+']')
                t.s(i*u,76,j*5,'spruce_stairs[half=top,facing='+('north' if j>0 else 'south')+']')
            t.s(i*4,75,j*4,'stripped_dark_oak_log')
            t.s(i*4,76,j*4,'dark_prismarine')
            t.s(i*7,76,j*4,'dark_oak_planks')
            t.s(i*7,75,j*4,'lantern[hanging=true]')
        # 原有两侧矮案仍在室内，缩短后让出两端的廊口。坐处、器物与灯均推拟。
        t.f(i*7,72,-2,i*7,72,2,'dark_oak_slab[type=top]')
        for j in PAIR:
            t.s(i*7,72,j*2,'stripped_dark_oak_log')
        t.s(i*7,73,1,'flower_pot')
        t.s(i*9,72,0,'spruce_stairs[facing='+('east' if i>0 else 'west')+']')
    _roof(t,79,27,15,2,'xie','gray','study',outer)
    # 复原图标出三间厅台明南正中有短踏道。保留厅前中阶。临溪一边另核。
    _lion_stream_edge(b,x,z)
    b.fill(x-3,71,z+9,x+3,71,z+9,'stone_brick_stairs[facing=north]')
    for i in PAIR:
        t.s(4*i,71,9,'polished_andesite')
    # 桥面以东原有两步，续第三级上周廊，西山正中不立柱。
    b.fill(x-14,71,z-2,x-14,71,z+2,'stone_brick_stairs[facing=east]')


def _lions_east(g):
    """东部 073-2。水池上宽下狭，南端绕石入溪，清淑斋背山面对月台。"""
    b=g.b
    x,z=P(1274,496)
    # 按池岸折点逐行给水，北岸从清閟阁直到藤架，西支过虹桥折向南。
    outline=((-44,-37,39),(-34,-38,39),(-26,-38,36),(-22,-38,30),
             (-21,-38,-20),(-15,-38,-24),(-4,-38,-23),(8,-37,-23),
             (16,-34,-22),(20,-32,-18),(21,-31,19),(24,-29,16),(26,-23,11),(27,-9,4))
    for (a,l,r),(A,L,R) in zip(outline,outline[1:]):
        for j in range(a,A):
            k=(j-a)/(A-a)
            i=round(l+(L-l)*k); t=round(r+(R-r)*k)
            if 788<=z+j<=810:
                # 图40、41及图2-2B-57。藤架两折向西而东岸自北向南直下，
                # 保留桥脚，换掉原来紧贴桥面走的驳石线。池底由地形程序给出。
                t=4889-x
            b.water(x+i,z+j,x+t,z+j)
            if j<=-22:
                b.fill(x+t+1,64,z+j,x+t+1,68,z+j,'andesite')
            if j>=-21:
                b.fill(x+t+1,64,z+j,x+t+1,68,z+j,'tuff')
            b.fill(x+i-1,64,z+j,x+i-1,68,z+j,STONE if j<0 else 'tuff')
    # 图41西北两道墨线相交，宽约一格。北岸贴原水线抵阁东山，西接既有驳石。
    # 沿阁束边用整石，面层齐平。无水中红框、圈井或鱼箱。
    b.fill(4802,64,787,4848,67,787,STONE)
    b.fill(4802,68,787,4848,68,787,'andesite')
    for a in (4802,4847,4848):
        b.set(a,68,787,PAVING)
    # 短排东山外多出的一格台唇压住岸顶。收回到山墙，留一格绕角至虹桥北岸。
    # 山墙和南北口各自台阶不动，沿水通路的标高按游戏步幅择定。
    b.fill(4801,69,788,4801,69,796,'air')
    b.fill(4801,68,787,4801,68,796,'andesite')
    b.fill(4802,68,788,4802,68,792,'andesite')
    # 与短排南阶外的旧径相接，不延入水面。
    b.fill(4796,68,798,4800,68,799,'andesite')
    # 水门、过河廊与值房。入水端只接北界内已有水湾。
    for p,q in (((1271,475),(1277,477)),((1277,477),(1280,480)),((1280,480),(1280,485))):
        for a,c in _trace(*P(*p),*P(*q)):
            b.water(a-3,c-2,a+3,c+2)
    a,c=P(1280,484)
    _watergate(b,a,c-11)
    # 过河廊底面让出 Y68，桥板由 _lion_sluice_walk 在 Y69 一并收齐。
    g.walk((1262,484),(1285.5,484))
    g.house(1271,481.75,43,17,5,2,style='study',roof='juan',base=2,h=8)
    # 阁东贴台明入过河廊，西折角由冈下踏入平廊，各找平一级。
    b.fill(4851,70,783,4851,70,784,'stone_brick_stairs[facing=west]')
    b.fill(4794,69,781,4796,69,781,'stone_brick_stairs[facing=south]')
    # 样073-2，小香幢在水门东侧。卷5第240页明记一开间，撤去原拟三间两层小楼。
    g.house(1285,482,11,11,1,style='study',roof='juan_xie',inside=False,h=8)
    _lion_gate_room(b)
    a,c=P(1271,481.75)
    for i in PAIR:
        for j in (-12,-5,5,12):
            b.fill(a+j,79,c+5*i,a+j+2,82,c+5*i,'bookshelf')
    _trellis_bridge(b)
    # 收在两头旧岸内，南折桥脚以东露出水角。上沿接原道。
    for z,l in ((787,4887),(811,4882)):
        b.fill(l,65,z,4890,67,z,'andesite')
        b.fill(l,68,z,4890,68,z,PAVING)
    g.ground(1268.75,490.75,1283,501)
    g.ground(1264,503,1283,506.5)
    # 水边南、北、东三层石山。占峰亭高于曲溪，沿西岸登；东南石径衔接纳景堂。
    _crags(g,[(1269.5,491.5,6,6),(1272.5,491.75,7,9),(1276,491.5,6,7),
              (1279.5,492.5,8,11),(1281,496,8,10),(1281,500,8,7),
              (1279,503,6,8),(1275,504.25,8,10),(1272.5,504,7,9),(1269,504.5,6,7),
              (1266,504.5,5,5),(1268.75,501,4,5),(1268.75,498.5,4,4)])
    _mountain_path(g,[(1265,505,68),(1268,504,71),(1271,504.5,75),(1274,504.5,76),
                      (1278,504.75,73),(1281.5,502,68),(1281.5,498,68)])
    a,c=P(1274,504.5)
    b.fill(a-5,68,c-5,a+5,76,c+5,'tuff')
    b.fill(a-6,77,c-6,a+6,82,c+6,'air')
    g.kiosk(1274,504.5,9,4,'gray',y=77)
    g.visit('狮子林占峰亭',1274,504.5,77)
    for i in PAIR:
        b.fill(a+i*5,77,c-1,a+i*5,80,c+1,'air')
        b.set(a+i*5,76,c,'andesite')
    _lion_shore(b,*P(1274,496))
    # 清淑斋按三开间敞厅处理。北、西、东开向石壁，南侧月台接溪岸。
    a,c=P(1274,496)
    _lion_qingshu(b,a,c)
    g.bridge((1263,496),(1269.5,496),r=3,rise=3,round_arch=True)
    b.fill(a-17,69,c-2,a-15,69,c+2,'polished_andesite')
    b.fill(a-17,69,c-2,a-17,69,c+2,'stone_brick_stairs[facing=east]')
    b.fill(a-15,70,c-2,a-15,70,c+2,'stone_brick_stairs[facing=east]')
    b.fill(a-17,70,c-2,a-16,74,c+2,'air')
    g.visit('狮子林虹桥',1266.5,496,71)
    g.visit('清淑斋',1274,498.75,70)
    _lion_ridge(b,a,c)
    # 东侧廊院靠山。堂前折廊留出通东洞口的缺口。
    g.walk((1282,494),(1282,501),(1290,501),(1290,496))
    g.house(1285.5,493,23,11,3,style='garden',roof='juan')
    g.paving((1283,497),(1287,497),(1292,498))
    _lion_hill(g)
    _lion_inlet(b)
    _lion_stone(b)
    _lion_niche(b)
    _lion_study(b)
    _lion_fold(b)
    _lion_najing_returns(b)
    _lion_pool(b)
    _lion_two_pools(b)
    _lion_south_pass(b)
    _lion_rocks_north(b)
    _lion_sluice_walk(b)
    _lion_qingshu_dengdao(b)
    _lion_peak_treads(b)
    _lion_pool_joints(b)
    _lion_xiang_side(b)
    _lion_edges161(b)
    _lion_edges170(b)
    _lion_east_saddle176(b)


def _lion_east_saddle176(b):
    """展43的东山两池与南麓双亭。五边小框不挂额，不在东北池涂改处重建。"""
    # 只收东壁与石舌间一凹一凸。池岸是实石，留下两处看水口、岩下水面和全部洞眉。
    b.set(4949,68,797,'tuff')
    b.set(4949,69,799,'andesite_slab[type=bottom]')

    # 从楼南池南侧原石径折上东肩。向南、向东各四磴，旧坡脚和上段横岩作芯。
    rock=('stone','andesite','tuff','stone','mossy_cobblestone')
    def bed(x,z,h,top):
        for y in range(h-1,68,-1):
            if b.get(x,y,z) not in (None,'air'):
                break
            b.set(x,y,z,rock[(x+y//2+z)%5])
        b.set(x,h,z,top)
    for x in (4926,4927):
        for i in range(4):
            bed(x,833+i,69+i,'andesite_stairs[facing=south]')
        bed(x,837,72,'andesite')
    for z in (836,837):
        for i in range(4):
            bed(4928+i,z,73+i,'stone_stairs[facing=east]')
        for x in (4932,4933):
            bed(x,z,76,'andesite')
    # 叠石从折角往外收脚。南面留峰隙，避开斜墙。北平南尖，柱脚间六格。
    for x,z,h in ((4925,836,72),(4928,835,72),(4929,835,73),(4930,835,74),
                  (4931,835,75),(4932,835,75),(4928,841,74),(4928,842,73),
                  (4929,843,73),(4930,844,73),(4931,845,72),(4932,845,74),
                  (4933,845,74),(4935,843,74)):
        bed(x,z,h,rock[(x+z)%5])
    cx,cz=4932,841
    posts=((-2,-3),(2,-3),(3,1),(0,3),(-3,1))
    for j,w in enumerate((2,2,3,3,3,2,1),-3):
        for i in range(-w,w+1):
            bed(cx+i,cz+j,76,'andesite' if abs(i)==w or j in (-3,3) else PAVING)
    for i,j in posts:
        x,z=cx+i,cz+j
        b.set(x,77,z,'smooth_stone')
        b.fill(x,78,z,x,81,z,WOOD)
    # 北面敞开。两侧坐槛、转折楣、五根挑梁和攒尖均是形制推拟。
    for side in PAIR:
        for i,j in ((2,-2),(2,-1),(3,-1),(3,0),(2,1),(2,2),(1,2),(1,3)):
            x,z=cx+side*i,cz+j
            b.set(x,77,z,DARK)
            b.set(x,78,z,'dark_oak_fence')
        b.set(cx+side*2,77,cz,'spruce_slab')
        b.fill(cx+side*2,81,cz-3,cx+side*2,81,cz-1,'dark_oak_log[axis=z]')
        b.fill(cx+side*3,81,cz-1,cx+side*3,81,cz+1,'dark_oak_log[axis=z]')
        for i,j in ((2,1),(2,2),(1,2),(1,3)):
            b.set(cx+side*i,81,cz+j,'dark_oak_log[axis=x]')
        for i,j in ((2,-4),(3,-4),(3,-3),(4,1),(4,2),(3,2)):
            b.set(cx+side*i,82,cz+j,'spruce_planks')
        b.set(cx+side,80,cz-3,'spruce_stairs[half=top,facing='+('east' if side>0 else 'west')+']')
    b.fill(cx-2,81,cz-3,cx+2,81,cz-3,'stripped_mangrove_log[axis=x]')
    b.set(cx,82,cz+4,'spruce_planks')
    for j,w in enumerate((2,3,3,3,3,2,1),-3):
        b.fill(cx-w,82,cz+j,cx+w,82,cz+j,'dark_oak_planks')
    for i,j in posts:
        b.set(cx+i,82,cz+j,'warped_planks')
    b.set(cx,81,cz,'lantern[hanging=true]')  # 仅供游戏照明
    # 各层按五边收分，压角抬半格。
    for h,front,widths in ((83,-4,(3,4,4,4,5,5,4,3,2,1)),
                           (84,-3,(2,3,3,3,3,2,1)),
                           (85,-2,(1,2,2,2,1)),
                           (86,-1,(1,1,1))):
        for j,w in enumerate(widths,front):
            b.fill(cx-w,h,cz+j,cx+w,h,cz+j,'dark_prismarine')
    for i,j in ((-3,-4),(3,-4),(5,1),(-5,1),(0,5)):
        b.set(cx+i,84,cz+j,'dark_prismarine_slab[type=bottom]')
    for side in PAIR:
        for i,j,y in ((3,-3,84),(2,-2,85),(4,1,84),(3,1,85),(2,1,86)):
            b.set(cx+side*i,y,cz+j,'dark_prismarine_slab[type=bottom]')
    b.set(cx,84,cz+4,'dark_prismarine_slab[type=bottom]')
    b.set(cx,85,cz+3,'dark_prismarine_slab[type=bottom]')
    b.set(cx,87,cz,'dark_prismarine')
    b.set(cx,88,cz,'gold_block')


def lion_west_rock185(A,low,ox=0,oz=0,book=None):
    """狮子林清閟阁西梢前。只落八角石座和立石，位置据两图小圈，轮廓参雪景贴落。"""
    from blockstates import sid, string
    def cell(x,y,z):
        k=z-oz,y-low,x-ox
        if any(i<0 or i>=n for i,n in zip(k,A.shape)):
            raise ValueError(('水院西石核验窗不足',x,y,z))
        return k

    # 不进入造地阶段。只用西浅滩上现成的硬底，八个格子着地，不动脚底河泥。
    todo=[]
    def place(x,y,z,target):
        k=cell(x,y,z)
        was=int(A[k])
        if was==sid(target):
            return
        if was!=sid('water' if y==65 else 'air'):
            raise ValueError(('西石与实格冲突',x,y,z,string(was)))
        todo.append((k,[x,y,z,sid(target)]))

    for x,z in ((4804,795),(4811,796),(4808,792),(4809,797),(4832,798),(4865,794)):
        if int(A[cell(x,65,z)])!=sid('water'):
            raise ValueError(('清閟阁前水位变化',x,z))
    # 地盘墨圈约六乘四格，收去四隅。浅色收边与台面，水下不外扩。
    for z in (794,795):
        for x in range(4806,4810):
            if int(A[cell(x,64,z)]) not in (sid('clay'),sid('sand'),sid('gravel'),sid('stone'),sid('dirt')):
                raise ValueError(('西石座下检查',x,z))
            place(x,65,z,'andesite')
            place(x,66,z,'polished_andesite')
            place(x,67,z,'smooth_stone')
    for x,z,d in ([(x,z,d) for x in range(4806,4810) for z,d in ((793,'south'),(796,'north'))]
                  + [(x,z,d) for z in (794,795) for x,d in ((4805,'east'),(4810,'west'))]):
        place(x,66,z,'andesite_stairs[facing='+d+',half=top]')
        place(x,67,z,'smooth_stone_slab')

    # 从北向南逐层读。画里峰身上宽下收、间有明眼。孔、窝与淡石色取意，非题石摹字。
    stone={'s':'stone','d':'diorite','a':'andesite','p':'calcite','l':'dead_horn_coral_block',
           'w':'diorite_slab','b':'diorite_slab[type=top]','h':'andesite_slab',
           'm':'andesite_slab','n':'diorite_stairs[facing=north]',
           'e':'diorite_stairs[facing=east,half=top]','r':'andesite_stairs[facing=west]'}
    layers=(
        ('....','.sd.','.da.','....'),
        ('....','.d..','.ad.','....'),
        ('....','.sdb','ead.','....'),
        ('.b..','da.l','d..s','....'),
        ('.w..','n..s','lsda','..b.'),
        ('....','.bdl','.d.n','..w.'),
        ('....','.dpw','eal.','....'),
        ('....','.nw.','mh..','....'))
    for y,rows in enumerate(layers,68):
        for z,row in enumerate(rows,793):
            for x,c in enumerate(row,4806):
                if c!='.':
                    place(x,y,z,stone[c])
    for k,item in todo:
        A[k]=item[-1]
        if book is not None:
            book.append(item)
    return len(todo)


def _lion_edges170(b):
    """样073-2墨岸及展43。顺藤架两堍和南水关外东岸内折，朱签拟坝不入水。"""
    # 两处桥头只收临水的石脚。南头西端已抵旧墩内面，留土心。
    for z,left in ((787,4883),(811,4878)):
        b.fill(left,65,z,left+2,65,z,'andesite')
    # 水关下游对着石额的一折。干岸内角补半石，南端降至原弯岸，避开东侧站位。
    b.set(4878,67,857,'andesite')
    b.set(4878,68,857,'andesite_slab[type=bottom]')
    b.set(4878,68,858,'stone_slab[type=bottom]')
    b.set(4878,67,859,'tuff')
    b.set(4878,68,860,'stone_stairs[facing=east]')
    b.set(4878,67,861,'tuff')
    b.set(4878,68,861,'andesite_slab[type=bottom]')
    b.set(4878,67,862,'andesite')
    b.set(4878,68,862,'mossy_cobblestone_slab[type=bottom]')


def _lion_edges161(b):
    """清閟阁看水面、廊西岸脚。样073-2的朱框和土坝均不落水。"""
    # 588图7为乾隆贴落。参照阁正面五间的虚实关系，槛墙、直棂及花栏用格材概括。
    # 上层只在两梢间加槛窗，中三间保留原低栏和正中额位。下层避开明间七格踏跺。
    for left,right in ((4808,4814),(4842,4848)):
        b.fill(left,79,783,right,79,783,'dark_oak_planks')
        b.fill(left,80,783,right,80,783,'stripped_spruce_log[axis=x]')
        b.fill(left,81,783,right,83,783,'spruce_fence')
        mid=(left+right)//2
        b.fill(mid,81,783,mid,83,783,'dark_oak_log')
    for left,right in ((4816,4822),(4824,4832),(4834,4840)):
        b.fill(left,83,783,right,83,783,'spruce_fence')
    for x in (4808,4816,4834,4842):
        b.fill(x,70,786,x+6,70,786,'mangrove_fence')
    # 廊西肩石岸贴原土面收至水线，明水一侧不进格。
    b.fill(4849,65,787,4856,65,787,STONE)


def _lion_xiang_side(b):
    """狮子林小香幢。展43、样073-2与图2-2B-57共见北折墙、南廊东边和西侧短线。"""
    # 西边墙端接水门值房，墙上的小记号按夹口处理。沿原路保留两格，不起楼门。
    for x in range(4875,4879):
        if x in (4875,4878):
            b.set(x,69,772,'polished_andesite')
            b.fill(x,70,772,x,71,772,'white_terracotta')
        b.set(x,72,772,'dark_oak_log[axis=x]')
        b.set(x,73,772,'deepslate_tiles')
        b.set(x,74,772,'deepslate_tile_slab')
    # 后沿与墙齐，收掉通用屋身的后门。墙窗分格及台阶退成散水皆为推拟。
    for x in range(4881,4888):
        b.set(x,69,769,'air')
        b.set(x,68,769,'andesite' if x%3 else 'polished_andesite')
        b.set(x,70,771,'stone_bricks')
        b.set(x,71,771,'spruce_planks')
        b.fill(x,72,771,x,73,771,'stripped_spruce_log' if x in (4881,4884,4887)
               else 'white_stained_glass_pane')
        b.set(x,74,771,'spruce_log[axis=x]')
    # 后东北隅向东一室宽，再折北。保留山骨，在脊外侧随坡分段退高接原云林石室后墙。
    def edge(x,z,foot,cap):
        b.set(x,foot,z,'stone_bricks')
        b.fill(x,foot+1,z,x,cap-1,z,'white_terracotta')
        b.set(x,cap,z,'deepslate_tiles')
        b.set(x,cap+1,z,'deepslate_tile_slab')
    for x,(foot,cap) in enumerate(((69,74),(69,74),(69,74),(72,75),(74,77),
                                  (75,77),(76,79),(77,79),(77,79),(77,79),(77,79)),4890):
        edge(x,771,foot,cap)
    for z,(foot,cap) in enumerate(((71,74),(72,75),(72,75),(73,77),(74,77),
                                  (76,79),(77,79)),764):
        edge(4900,z,foot,cap)
    for z in range(757,764):
        edge(4900,z,69,73)
    # 过河廊向东抵小香幢东山，东边短垛对出。旧檐角悬灯、石桥口和水中孔位原封。
    for x in range(4887,4890):
        b.fill(x,69,783,x,69,786,'stone_bricks')
        for z in (782,786):
            if (x,z)!=(4889,782):
                b.set(x,74,z,'dark_oak_log[axis=x]')
                b.set(x,75,z,'deepslate_tiles')
        b.fill(x,75,783,x,75,785,'deepslate_tiles')
        b.set(x,76,784,'polished_deepslate')
        for z in (783,785):
            b.set(x,76,z,'deepslate_tile_slab')
    for z in (783,786):
        b.set(4889,69,z,'polished_andesite')
        b.fill(4889,70,z,4889,72,z,'white_terracotta')
    b.fill(4889,73,783,4889,73,786,'dark_oak_log[axis=z]')
    b.fill(4889,74,783,4889,74,785,'dark_oak_log[axis=z]')
    # 石径接既有磴脚，前后仅一格差。
    for z in (784,785):
        b.set(4890,69,z,'stone_brick_stairs[facing=west]')
        for x in range(4891,4894):
            b.set(x,68,z,'andesite' if (x+z)%3 else 'polished_andesite')
    # 北折后三格宽的铺顶覆盖了来路最后一级中、北两列，按原外列复位。
    b.fill(4901,71,784,4901,71,785,'andesite_stairs[facing=east]')


def _lion_pool_joints(b):
    """图40、41。池北直岸接过河廊，池南斋北叠石折向虹桥。只顺原岸收水上缝。"""
    # 小香幢、纳景堂各自的桥堍。两侧原足内的土面收在石板下，不补水中墩。
    for z,l,r in ((787,4883,4885),(811,4877,4880)):
        b.fill(l,66,z,r,66,z,'andesite')
        b.fill(l,67,z,r,67,z,STONE)
    # 清閟阁东山到廊西肩。续原两端的束边，墙外券西一处转角亦沿旧石线。
    for x in range(4849,4857):
        b.fill(x,66,787,x,67,787,STONE)
        if x>=4851:
            b.set(x,66,787,'polished_andesite')
        b.set(x,68,787,PAVING if x<=4850 else 'andesite')
    b.set(4860,66,770,'polished_andesite')
    b.set(4860,67,770,STONE)
    b.set(4860,68,770,'smooth_stone')
    # 方池转溪处只在原挑石投影下错半格收底，水上留两格。不碰 Y65、原石眼或上面的蹬道。
    for z,l,r in ((810,4818,4818),(811,4817,4820),(812,4817,4819),
                  (813,4817,4819),(814,4818,4818)):
        for x in range(l,r+1):
            b.set(x,68,z,'andesite_slab[type=top]' if x==l and z!=812 else
                  ('tuff' if (x+z)%3 else 'andesite'))
    # 几处原石础与峰底隔空一格。承在陆侧，石眼下仍能穿望。
    b.fill(4822,66,811,4822,67,811,'tuff')
    b.set(4822,68,811,'andesite')
    b.set(4823,67,810,'andesite')
    for x in (4823,4824,4825,4832,4833,4847,4851):
        b.set(x,68,810,'tuff' if x%2 else 'andesite')


def _lion_peak_treads(b):
    """样073-2溪南点路、图2-2B-57第3处。按原山路的坡折落脚，磴级推拟。"""
    # 水榭北廊东股。点列自北头一跨向东南绕石，转角露石及磴高均拟。
    b.set(4803,69,858,'andesite_stairs[facing=west]')
    for x,z in ((4804,858),(4804,859),(4805,859),(4806,860),
                (4807,860),(4808,861),(4810,862),(4811,862),(4812,862)):
        b.set(x,68,z,'stone' if (x+z)%3 else 'andesite')
    # 第一跨外，图41点列北侧的两截岸石。留干洼，不把石脚拉成满宽直堤。
    for x,z,h in ((4806,857,69),(4807,857,70),(4808,857,69),
                  (4806,858,68),(4810,857,68),(4811,857,69),(4812,857,68),
                  (4811,858,68)):
        b.fill(x,68,z,x,h,z,'tuff' if x%3 else 'andesite')
    b.set(4807,70,857,'stone_stairs[facing=east]')
    b.set(4808,69,857,'andesite_stairs[facing=west]')
    b.set(4806,69,858,'andesite_slab')
    b.set(4807,68,858,'stone_slab')
    b.set(4809,68,858,'andesite_slab')
    b.set(4812,68,858,'stone_slab')
    b.set(4811,69,857,'stone_stairs[facing=north]')
    b.set(4812,69,857,'andesite_slab')
    for x in (4811,4812):
        b.set(x,69,863,'andesite_stairs[facing=south]')
        b.set(x,70,864,'stone_stairs[facing=south]')
    # 接原山路。西梢两级向南麓下，向东四级上至过溪磴南堍。
    for x,y,left,right in ((4807,69,866,868),(4810,70,865,867),
                            (4815,71,864,864),(4816,71,865,866),
                            (4818,72,864,865),(4821,73,864,866),(4824,74,865,866)):
        for z in range(left,right+1):
            kind='stone' if b.get(x,y,z)=='stone' else 'andesite'
            b.set(x,y,z,kind+'_stairs[facing=east]')

    # 楼南小池西南转岸。削去齐口岸石的方角，保留西洞口原坎和岸上横径。
    # 图41只据曲岸转折。石唇挑涩和露石高低随现有崖脚推拟，不作下水台阶。
    for x,z,level in ((4918,825,69),(4919,826,70)):
        b.set(x,level,z,'andesite_stairs[half=top,facing=south]')
        b.set(x,level+1,z,'stone_stairs[facing=south]')
    b.set(4919,69,826,'andesite_stairs[facing=south]')
    b.set(4918,69,826,'stone_stairs[facing=south]')
    b.set(4919,69,827,'andesite_stairs[facing=south]')
    for x,z,kind in ((4921,828,'andesite_stairs[facing=south]'),
                     (4922,829,'stone_slab'),(4923,829,'andesite_stairs[facing=south]'),
                     (4924,829,'stone_stairs[facing=west]'),
                     (4925,830,'stone_slab'),(4926,830,'andesite_stairs[facing=south]')):
        b.set(x,68,z,kind)
    b.set(4923,66,829,'andesite_stairs[half=top,facing=south]')
    b.set(4925,67,830,'stone_stairs[half=top,facing=south]')
    b.set(4928,69,829,'stone_stairs[half=top,facing=east]')
    b.set(4928,70,829,'andesite_stairs[facing=east]')


def _lion_stairs(b, origin, *legs):
    """各肢为终点 x、z 和抬高一格的步位。折角让出整片站脚，踏面通宽三格。"""
    surface=set()
    x,z,y=origin
    for X,Z,risers in legs:
        assert (X==x)!=(Z==z)
        dx,dz=int(X>x)-int(X<x),int(Z>z)-int(Z<z)
        face={(1,0):'east',(-1,0):'west',(0,1):'south',(0,-1):'north'}[dx,dz]
        for a,c in _trace(x,z,X,Z):
            step=abs(x-a)+abs(z-c) in risers
            y+=step
            for i in (-1,0,1):
                u,v=a+i*dz,c+i*dx
                surface.add((u,v))
                if y>69:
                    b.fill(u,69,v,u,y-1,v,'andesite' if i else 'stone')
                b.set(u,y,v,'andesite_stairs[facing='+face+']' if step else
                      ('stone' if i else 'polished_andesite'))
                b.fill(u,y+1,v,u,y+6,v,'air')
                # 石壁上方露天，避免局部留下薄顶
                if b.get(u,y+7,v) not in (None,'air'):
                    b.fill(u,y+7,v,u,87,v,'air')
        x,z=X,Z
    return surface


def _lion_cliffs(b):
    """山体内以石土承托，山口与陡壁另按图40皴线分组垒石。孔形和石层走向拟。"""
    def spur(x,z,azimuth,beds):
        # 从下向上错叠，石脚宽，腰收，石首有挑出的唇角。
        y=69
        for j,(dx,dz,w,d,h) in enumerate(beds):
            for i in range(-w,w+1):
                for k in range(-d,d+1):
                    if (i/(w+.4))**2+(k/(d+.3))**2>1.1:
                        continue
                    a=x+(dx+i if not azimuth else dz+k)
                    c=z+(dz+k if not azimuth else dx+i)
                    m=(a//2+c//3+j*3)%9
                    rock=('andesite','stone','stone','tuff','stone','andesite',
                          'andesite','tuff','mossy_cobblestone')[m]
                    b.fill(a,y,c,a,y+h-1,c,rock)
            y+=h
    L=((0,0,5,3,4),(0,0,4,3,3),(0,-1,3,2,3),(-1,0,2,2,2),
       (0,0,3,1,2),(1,0,1,1,1))
    R=((0,0,4,3,3),(1,0,3,3,3),(0,0,2,2,1),(0,-1,3,2,2))
    spur(4905,801,0,R)
    spur(4903,814,1,R)
    spur(4915,817,1,L)
    spur(4921,821,0,R)
    spur(4932,821,0,L)
    spur(4938,814,1,R)
    spur(4937,792,1,L[:-2]+((1,0,3,2,2),(2,-1,2,1,3),(3,-1,1,1,2)))
    spur(4943,792,1,L[:-1]+((0,-1,2,2,2),))
    # 两峰夹石横搭成孔，山腰的洞眼透向东边。另留两处南向漏隙。
    b.fill(4938,81,793,4942,82,795,'stone')
    b.fill(4939,78,791,4941,80,797,'air')
    b.fill(4939,80,792,4939,80,795,'andesite_slab[type=top]')
    b.fill(4941,80,792,4941,80,795,'andesite_slab[type=top]')
    b.fill(4931,76,818,4933,79,825,'air')
    b.fill(4932,80,819,4932,80,824,'air')
    b.fill(4913,74,815,4915,76,821,'air')
    b.fill(4914,77,815,4914,77,821,'air')
    # 山屋脚下叠托，避免直角的整块石台暴露在西壁。
    spur(4900,795,1,R[:-1])
    spur(4904,799,0,R)
    spur(4901,789,0,R[:-1])


def _lion_tunnels(b,north):
    """低处贯通，北折至石室台下；高处在两处山隙借光。路线与断面均拟。"""
    spans={}
    def path(*points):
        for (x,z,w),(X,Z,W) in zip(points,points[1:]):
            n=max(abs(X-x),abs(Z-z))
            for k,(a,c) in enumerate(_trace(x,z,X,Z)):
                r=round(w+(W-w)*k/n)
                for i in range(-r,r+1):
                    for j in range(-r,r+1):
                        d=hypot(i,j)
                        if d>r+.2:
                            continue
                        p=(a+i,c+j)
                        h=72+min(3,int(r+.2-d))
                        spans[p]=max(spans.get(p,0),h)
    path((4893,808,1),(4902,808,2),(4907,811,1),(4912,809,2),
         (4916,803,3),(4922,803,1),(4928,801,2),(4933,803,1),
         (4936,807,2),(4941,807,1),(4946,804,2),(4950,804,1))
    path((4928,801,2),(4925,794,1),(4929,789,2),(4928,783,1),(4928,776,1))
    path((4912,809,2),(4918,815,1),(4916,822,2),(4918,828,1),
         (4912,834,2),(4909,838,1))
    for (x,z),h in spans.items():
        # 粗石压肩，拱腹让高，薄于一格的顶口开向天光。
        b.set(x,68,z,'stone' if (x+2*z)%7 else 'andesite')
        b.fill(x,69,z,x,h,z,'air')
        if (x,z) in north:
            continue
        if b.get(x,h+1,z)=='andesite_slab' or b.get(x,h+2,z) in (None,'air'):
            b.set(x,h+1,z,'air')
        elif b.get(x,h+1,z) not in (None,'air') and b.get(x,h+2,z) not in (None,'air'):
            if any((x+i,z+j) not in spans for i,j in ((1,0),(-1,0),(0,1),(0,-1))):
                b.set(x,h+1,z,'andesite_slab[type=top]')
    # 在磴道与峰脚之间留偏心的竖隙。洞底仍落在实石上。
    for x,z,r,lip in ((4923,795,2,2),(4938,806,2,2),(4923,803,2,1)):
        for a in range(x-r,x+r+1):
            for c in range(z-lip,z+r+1):
                if hypot(a-x,c-z)<=r+.1:
                    b.fill(a,69 if (a,c) in spans else 71,c,a,88,c,'air')


def _lion_hill(g):
    """图40东山，北为云林石室，三间带周围廊的延景楼在南。"""
    b=g.b
    g.ground(1288,478,1300,500)
    # 纳景堂院内与南回廊相差一级。
    b.fill(4885,69,849,4887,69,849,'stone_brick_stairs[facing=south]')
    _crags(g,[(1289,481,8,9),(1292,482.5,12,13),(1297,484,11,14),
              (1291,486,11,12),(1294.5,487.5,13,14),(1299,487,10,16),
              (1290.5,490,10,10),(1293,492,13,15),(1297.5,493,13,15),
              (1291.5,495.5,9,11),(1297.5,497,10,11),(1294,499,9,9),
              (1298,480.75,6,8),(1298.25,489.5,10,13),(1294,494.5,11,13),
              (1295,496.5,8,10),(1292,498,7,8),(1292.5,484.25,9,12)])
    _lion_cliffs(b)
    # 东次间前为末一段石磴，通向二层。下层留落脚、台阶，另可由室内楼梯回游。
    x,z=P(1296,480)
    b.fill(x-10,69,z-5,x+10,85,z+5,'air')
    b.fill(x-2,69,z+6,x+2,75,z+8,'air')
    north=_lion_stairs(b,(4894,785,68),(4902,785,(3,5,7)),(4902,779,(2,4)),
                 (4910,779,(3,)),(4910,776,()),(4917,776,()),(4917,779,()),
                 (4923,779,()),(4923,782,()),(4933,782,()),(4933,774,(4,6,8)))
    g.house(1296,479.75,17,7,3,2,style='study',roof='juan',h=8,inside=False)
    # 北坡分岔，向西折入短屋，直行上延景楼。三间短屋的用途未定。
    _lion_stairs(b,(4917,779,74),(4917,789,(3,5,9)),(4917,800,(6,9)),
                 (4926,800,(5,)),(4926,805,(5,)))
    _lion_stairs(b,(4917,789,77),(4906,789,()))
    a,c=P(1290.5,486.5)
    b.fill(a-6,68,c-4,a+6,77,c+4,'andesite')
    b.fill(a-6,78,c-4,a+6,86,c+4,'air')
    g.house(1290.5,486.5,11,7,3,roof='juan',face='n',y=78,inside=False)
    b.fill(a-5,79,c-3,a+5,83,c+3,'air')
    for i in (-5,-2,2,5):
        for j in PAIR:
            b.fill(a+i,79,c+j*3,a+i,84,c+j*3,WOOD)
    # 图40楼身东西三间，南北见廊。卷四91页明记周围廊。
    a,c=P(1295.5,491)
    b.fill(a-9,68,c-6,a+9,80,c+6,'andesite')
    b.fill(a-9,81,c-6,a+9,89,c+6,'air')
    g.house(1295.5,491,15,9,3,2,style='study',y=81,h=7,eaves=3,inside=False)
    _lion_yanjing_frame(b,a,c)
    # 南麓回廊与洞口之间，循西坡曲折登小六角亭。
    b.fill(4907,69,839,4907,69,841,'stone_brick_stairs[facing=west]')
    b.fill(4907,70,839,4908,73,841,'air')
    _lion_stairs(b,(4908,840,68),(4918,840,(2,3,5,6,8,9)),(4918,842,()))
    # 以东廊外缘 X4906 量到亭心八格。六角柱间南北六格。
    a,c=P(1292.5,500)
    for v in range(-5,6):
        r=min(5,8-abs(v))
        b.fill(a-r,68,c+v,a+r,74,c+v,'stone')
    b.fill(a-5,75,c-5,a+5,81,c+5,'air')
    g.kiosk(1292.5,500,7,6,'green',y=75)
    _lion_tunnels(b,north)
    # 纳景堂南廊以东的界墙接廊东南柱。旧线游离在廊南，压住西半廊看湾的视野。
    # 图40、展2、展43的北院墙贴云林石室北背。借后壁收头，不能另留一条夹道。
    # 西端接小香幢东折墙原点，平面南移八格，东端仍接旧山墙。
    g.fence((1289,477),(1290,477),(1292,479),(1293.75,479))
    g.fence((1298.25,479),(1300,479),(1300.5,479.5),(1302,482),(1302,495),
            (1296,503),(1293.5,501.75),(1291,501.75),(1291,501.5),(1290.25,501.5))
    # 墙帽先收，旧峰石和竹丛贴墙种，避免半瓦截断竹竿。
    _lion_yunlin_front(b)
    g.moon(1302,489,'e')
    # 站位分别落在洞中、楼上南廊和西南磴道。建筑中心另记在 inventory。
    g.visit('狮子林穿山洞',1293.5,488.75)
    g.visit('延景楼',1295.5,492.25,88)
    g.visit('云林石室',1293.25,482.75,74)


def _lion_west_bend(b):
    """卷3图40、卷0图91。石带自六角亭北折西南，收在冈下，亭西留空地。"""
    # 图40西端相对亭心约西38、南7格。逐段交错收脚，让过西北树冠和原有亭基。
    # 每组为石腹中点、宽深半径和逐层偏心。高度、石缝、边缘出挑均推拟。
    def bank(x,z,w,d,levels):
        for h,(ox,oz,loss) in enumerate(levels):
            a=x+ox
            c=z+oz
            u=max(1,w-loss)
            v=max(1,d-loss)
            for j in range(-v,v+1):
                r=u-max(0,abs(j)-(v-2))
                if r<0:continue
                for k in range(-r,r+1):
                    X,Z=a+k,c+j
                    if b.get(X,69+h,Z) not in (None,'air'):continue
                    rock=('tuff','andesite','stone','andesite','tuff','cobblestone')[(X//3+(Z+h)//2+h)%6]
                    b.set(X,69+h,Z,'mossy_cobblestone' if h==0 and (X+Z)%5==2 else rock)
    bank(4636,820,4,3,((0,0,0),(0,0,0),(1,0,1),(1,0,1),(1,1,1),(2,1,2)))
    bank(4631,822,3,4,((0,0,0),(0,0,0),(0,-1,0),(0,-1,1),(1,-1,1),(0,-1,2)))
    bank(4628,825,3,3,((0,0,0),(0,0,0),(-1,0,1),(0,0,1),(0,1,1)))
    bank(4628,830,3,4,((0,0,0),(0,0,1),(-1,0,1),(0,1,1)))
    bank(4625,834,3,3,((0,0,0),(0,1,1),(-1,1,1)))
    bank(4621,837,4,2,((0,0,0),(1,0,0),(1,0,1)))
    bank(4617,839,2,2,((0,0,0),(0,0,1)))
    # 叠石遗照（卷5图202）可见横向裂缝和错台。外段设低凹，内肩挑出半层。
    b.fill(4625,70,828,4626,70,830,'air')
    b.fill(4625,71,828,4627,71,830,'andesite')
    b.fill(4629,70,824,4631,70,825,'air')
    b.fill(4629,71,824,4631,71,825,'tuff')
    for x,y,z in ((4615,69,839),(4619,70,838),(4623,71,837),(4627,72,829),
                  (4627,73,825),(4630,74,820),(4636,73,821),(4638,74,821)):
        if b.get(x,y,z) not in (None,'air') and b.get(x,y+1,z) in (None,'air'):
            b.set(x,y+1,z,'andesite_slab')
    # 留西南绕行处。内侧两处临石汀步仅表示干地的石脚，图上线条不足以定铺砌。
    for x,z in ((4619,840),(4621,840),(4623,839),(4624,839),(4626,838),
                (4629,836),(4630,835),(4632,831),(4632,828),(4633,826),(4635,825)):
        if b.get(x,69,z) in (None,'air'):
            b.set(x,68,z,'andesite' if x%3 else 'stone')


def _lion_west_foot(b):
    """图40西冈、亭基南侧与北三间以东的小屋。石脚高低和踏面取近。"""
    # 亭东南的回石与南支隔着出亭小路。石圈止于栏外，亭南原两条走线均不占。
    for z,x,run in ((833,4659,'a'),(834,4659,'ts'),(835,4658,'taa'),
                    (836,4658,'sa'),(837,4657,'ats'),(838,4656,'ta'),
                    (842,4654,'st'),(843,4654,'atsa'),(844,4655,'taa'),
                    (845,4654,'sas'),(846,4655,'t')):
        for j,c in enumerate(run):
            b.set(x+j,69,z,{'a':'andesite','s':'stone','t':'tuff'}[c])
    for x,z in ((4659,835),(4658,836),(4658,837),(4655,843),(4656,844)):
        b.set(x,70,z,'andesite_slab')
    # 北屋三间，东屋二间。还中架，穿行分走前后两口，保留上楣。
    for x in (4696,4702):
        b.set(x,70,826,'smooth_stone')
        b.fill(x,71,826,x,73,826,WOOD)
        for dz in PAIR:
            b.set(x,73,826+dz,'dark_oak_stairs[half=top,facing='+('north' if dz>0 else 'south')+']')
    b.fill(4696,74,826,4702,74,826,'dark_oak_log[axis=x]')
    b.fill(4698,75,826,4700,75,826,'dark_oak_log[axis=x]')
    for x,d in ((4697,'west'),(4701,'east')):
        b.set(x,73,826,'dark_oak_stairs[half=top,facing='+d+']')

    # 北山外缘旧游线。第53版脚面69→70→71→70→69，四个陡坎改顺坡踏石。
    # 出块会改变自动地形的退坡距离，故用土肩托住两级原高程，不把山口切成平地。
    for z,lo,hi in ((779,4703,4721),(780,4702,4725),(781,4702,4725),(782,4703,4718)):
        b.fill(lo,69,z,hi,69,z,'dirt')
        b.fill(lo,70,z,hi,70,z,'grass_block')
    # 边缘只托到下一级，兼容合成时坡度重算。高坡下面用土，不把草皮埋两层。
    for z,lo,hi in ((778,4703,4721),(779,4702,4702),(779,4722,4727),
                    (780,4701,4701),(780,4726,4727),(780,4735,4739),
                    (781,4701,4701),(782,4702,4702)):
        b.fill(lo,69,z,hi,69,z,'dirt')
    for z,lo,hi in ((780,4728,4734),(780,4740,4744),(781,4726,4744),
                    (782,4719,4744),(783,4703,4719),(784,4703,4708),(785,4704,4707)):
        b.fill(lo,69,z,hi,69,z,'grass_block')
    for z,y in ((786,69),(782,70)):
        b.fill(4704,y,z,4706,y,z,'andesite_stairs[facing=north]')
    # 东落坡的北缘比走心多出两格，踏面随之错开，避开土肩。
    b.set(4726,70,780,'grass_block')
    for x,y,z in ((4727,70,780),(4725,70,781),(4744,69,781),(4744,69,782)):
        b.set(x,y,z,'andesite_stairs[facing=west]')
    # 依草坡零星露石。保留东西向旧路 Z793–798，转角只在磴前略展宽。
    for z,dx in ((821,0),(818,-1),(816,0),(813,0),(810,1),(807,0),
                 (803,0),(800,-1),(792,0),(790,1),(787,0),(785,0),(783,-1),(781,0)):
        y=68 if z>786 else 69 if z>782 else 70
        b.set(4705+dx,y,z,'andesite' if z<790 else 'coarse_dirt' if dx else 'tuff')
        if z in (821,807,787,781):
            b.set(4704,y,z,'tuff')
    for x,dz in ((4706,0),(4709,-1),(4712,0),(4716,1),(4719,0),(4722,0),(4724,0),
                 (4726,0),(4729,1),(4733,0),(4737,1),(4741,0),(4743,0),(4745,0),(4747,0)):
        y=70 if x<4725 else 69 if x<4744 else 68
        b.set(x,y,781+dz,'coarse_dirt' if dz else 'andesite' if x%2 else 'tuff')


def _lion_west(g):
    """卷5图200西端。六角亭、曲尺小院和漾月亭前后的三面水。"""
    b=g.b
    g.ground(1232.5,489,1240,497)
    g.paving((1227,496),(1230,496),(1233,494),(1239,494),(1246,494),r=1)
    g.fence((1232.5,492.75),(1232.5,490),(1238.75,490),(1238.75,491.5))
    g.house(1235.5,491.5,19,9,3,style='service',roof='gable')
    g.house(1238.75,494.5,13,7,2,face='w',style='service',roof='gable')
    g.paving((1234,494),(1234,497),(1243,497),(1246,496),r=1)
    # 图91和图200都画出亭西北弯绕的石冈，不将其连成封闭山洞。
    _crags(g,[(1224,496,6,5),(1225.5,493.75,6,6),(1228,493.75,5,4),
              (1229.5,494.75,4,3),(1225.75,498.5,4,4)])
    g.kiosk(1227,496,11,6)
    g.paving((1227,498),(1230,498),(1233,494),r=1)
    # 原有总岸线在此平出十余米。水湾伸到两厢脚前，亭有独立方台和短甬道。
    # 图200与图91均见琴清斋至漾月亭的轴距接近北院纵深。向南展宽水湾。
    x,z=P(1252,514)
    for k in range(-31,44):
        edge=10 if -10<=k<=10 else (0 if k>10 else 3)
        for i in PAIR:
            outer=30 if k<0 else (30+min(14,k)+round(2*sin(k*.27)))
            b.water(x+i*edge,z+k,x+i*outer,z+k)
            if k<=10:
                b.fill(x+i*(edge-1),63,z+k,x+i*(edge-1),67,z+k,STONE)
            if k==-31:
                b.fill(x+i*edge,63,z+k-1,x+i*outer,67,z+k-1,STONE)
    b.fill(x-3,66,z-32,x+3,67,z-10,STONE)
    b.fill(x-3,68,z-32,x+3,68,z-10,'polished_andesite')
    b.fill(x-9,64,z-10,x+9,67,z+10,STONE)
    b.fill(x-10,68,z-10,x+10,68,z+10,'smooth_stone')
    for i in PAIR:
        b.fill(x+i*3,69,z-31,x+i*3,69,z-12,'diorite_wall')
    _lion_lake_landing(b,x,z)


def _lion_lake_landing(b,x,z):
    # 道光八年改准样（588文件194）南台宽110，出口约44，阶心约32。
    # 亭台二十一格，登舟口九格，净七格。首排横枋接原台边，四桩不落整片砖基。
    b.fill(x-4,68,z+9,x+4,68,z+11,'spruce_planks')
    b.fill(x-6,68,z+12,x+6,68,z+12,'stripped_spruce_log[axis=x]')
    for sign in PAIR:
        a=x+6*sign
        b.fill(a,61,z+12,a,67,z+12,'stripped_dark_oak_log')
        b.set(a,69,z+12,'dark_oak_fence')
        b.fill(x+sign*4,69,z+9,x+sign*4,69,z+11,'diorite_wall')
        b.fill(x+sign*4,63,z+18,x+sign*4,64,z+18,'stripped_dark_oak_log')
    # 三段各两半级。下面留水，南端短平盘与水面齐。两侧斜枋、用材属推拟。
    for k in range(3):
        a=z+13+2*k
        h=68-k
        b.fill(x-3,h,a,x+3,h,a,'spruce_stairs[facing=north]')
        b.fill(x-3,h-1,a+1,x+3,h-1,a+1,'spruce_planks')
        for sign in PAIR:
            u=x+4*sign
            b.fill(u,h-1,a,u,h-1,a+1,'stripped_dark_oak_log[axis=z]')
            b.set(u,h,a,'dark_oak_planks')
            b.set(u,h,a+1,'dark_oak_slab')
    b.fill(x-4,65,z+18,x+4,65,z+18,'stripped_dark_oak_log[axis=x]')
    b.fill(x-4,65,z+19,x+4,65,z+19,'stripped_spruce_log[axis=x]')

    # 东西两座三间水榭的南平台在尽间外再出约一短跨。只补直岸内侧，保留两汊水。
    for l,r in ((4701,4721),(4783,4804)):
        for c in range(893,900):
            b.fill(l,66,c,r,67,c,'dirt')
            b.fill(l,68,c,r,68,c,'andesite' if c%3 else 'polished_andesite')
            for a in (l,r):
                b.fill(a,66,c,a,67,c,STONE)
                b.set(a,68,c,'smooth_stone')
        b.fill(l,66,899,r,67,899,STONE)
        b.fill(l,68,899,r,68,899,'smooth_stone')


def _lion_inner(b):
    """图40丛芳榭北院，图2-2B-57北垣中央留口。按门洞处理，不加门殿。"""
    x,z=4752,792
    # 588卷首、展2和道光改准样，西垣自北角直抵西贴屋，北垣中门仍循原线。
    wall(b,4721,69,z,4780,z,height=6)
    wall(b,4721,69,z,4721,812,height=6)
    wall(b,4780,69,z,4780,820,height=6)
    # 西间北檐分两段，东间贴在后廊外。门扇、采光及硬山低檐为推拟。
    for near,far,back,front,door in ((4733,4721,812,818,4729),(4771,4779,809,814,4775)):
        side=1 if far>near else -1
        b.fill(near+side,68,back-1,far,68,front,STONE)
        b.fill(near+side,69,back,far,69,front,'spruce_planks')
        b.fill(near+side,70,back,far,74,front,'air')
        b.fill(far,70,back,far,74,front,'white_terracotta')
        b.fill(far,70,back,far,70,front,STONE)
        for edge in (back,front):
            b.fill(far,70,edge,near+side,73,edge,'white_terracotta')
            b.fill(far,70,edge,near+side,70,edge,STONE)
            b.fill(far,74,edge,near+side,74,edge,'dark_oak_log[axis=x]')
            for a in ((4721,4727) if side<0 else (4779,)):
                b.fill(a,71,edge,a,74,edge,WOOD)
                b.set(a,70,edge,'smooth_stone')
        if side<0:
            b.fill(4723,72,back,4725,73,back,'white_stained_glass_pane')
            b.fill(4723,71,back,4725,71,back,'spruce_planks')
        b.fill(door-1,70,back,door+1,73,back,'air')
        b.fill(door-1,69,back-1,door+1,69,back-1,'stone_brick_stairs[facing=south]')
        for a in (door-2,door+2):
            b.fill(a,70,back,a,73,back,'stripped_dark_oak_log')
        for c in range(back-1,front+2):
            rise=min(c-back+1,front+1-c)
            y=75+rise//2
            b.fill(far,75,c,near+side,y,c,'dark_oak_planks')
            b.fill(far,y,c,near+side,y,c,'deepslate_tiles' if rise%2 else 'deepslate_tile_slab')
            if c==(back+front)//2:
                b.fill(far,y,c,near+side,y,c,'polished_deepslate')
    # 榭西山接贴屋，山面不向室内另开外窗。
    b.fill(4733,71,813,4733,74,818,'white_terracotta')
    # 过墙方门，青石槛、两扇向院里开的门。门上收在墙帽下。
    b.fill(x-3,69,z,x+3,74,z,STONE)
    b.fill(x-2,69,z,x+2,73,z,'air')
    b.fill(x-3,74,z,x+3,74,z,'dark_oak_log[axis=x]')
    for i in PAIR:
        a=x+i*3
        b.fill(a,69,z,a,73,z,WOOD)
        b.fill(a,69,z+1,a,73,z+2,'mangrove_planks')
        b.fill(a,71,z+1,a,71,z+2,'stripped_dark_oak_log[axis=z]')
        b.set(a,69,z,'smooth_stone')
    b.fill(x-2,68,z-8,x+2,68,z+16,'polished_andesite')
    # 东北窄地按图40与图200的两格短排，山廊西段仍可绕行。
    hall(b,4794,69,792,13,7,bays=2,base=1,h=6,roof='gable',
         style='service',overhang=1,interior=False)
    b.fill(4787,68,797,4789,68,818,'andesite')
    b.fill(4787,68,798,4795,68,800,'andesite')
    b.fill(4791,69,787,4797,69,787,'smooth_stone')
    b.fill(4787,69,817,4789,69,817,'stone_brick_stairs[facing=south]')
    b.fill(4793,68,796,4795,68,799,'andesite')
    # 夹院向东随路转折。只在西墙根留过道，不推定原有题名。
    b.fill(4783,68,780,4785,68,799,'andesite')
    b.fill(4783,68,798,4789,68,800,'andesite')
    b.fill(4783,68,783,4789,68,785,'andesite')
    b.fill(4787,69,783,4787,69,785,'stone_brick_stairs[facing=east]')
    # 北院正中接通山路。
    b.fill(4750,68,781,4784,68,783,'andesite')
    b.fill(4750,68,782,4754,68,788,'polished_andesite')


def _lion_short_court(b):
    """展43西池短排前的回墙，展2存折线。西向小门与北院中门分置。"""
    # 从北院东端向北五格再折东，西门两扇以开态示意。墙头避让横廊西踏步。
    b.fill(4776,68,784,4778,68,788,'andesite')
    b.fill(4776,69,784,4778,69,788,'air')
    b.fill(4776,68,789,4782,68,789,'andesite')
    b.fill(4776,69,789,4779,69,789,'air')
    b.fill(4780,68,787,4787,68,787,STONE)
    b.fill(4780,69,787,4787,69,787,STONE)
    b.fill(4780,70,787,4781,72,787,'white_terracotta')
    b.fill(4780,73,787,4781,73,787,'deepslate_tiles')
    b.fill(4780,74,787,4781,74,787,'deepslate_tile_slab')
    # 横墙图无标高。墙头落低，借短屋西山收角，保持北望下横廊的视线。
    b.fill(4782,70,787,4786,70,787,'stone_brick_slab')
    b.set(4787,70,787,'smooth_stone')
    b.fill(4787,70,788,4787,70,789,'stone_brick_slab')
    for c in (788,791):
        b.set(4780,68,c,STONE)
        b.set(4780,69,c,'smooth_stone')
        b.fill(4780,70,c,4780,72,c,'stripped_dark_oak_log')
        b.fill(4781,69,c,4782,72,c,'mangrove_planks')
        b.fill(4781,71,c,4782,71,c,'dark_oak_log[axis=x]')
    b.fill(4780,68,789,4780,68,790,'smooth_stone')
    b.fill(4780,73,788,4780,73,791,'dark_oak_log[axis=z]')
    b.fill(4780,74,788,4780,74,791,'deepslate_tiles')
    b.fill(4780,75,788,4780,75,791,'deepslate_tile_slab')
    for a in (4779,4781):
        b.fill(a,74,788,a,74,791,'deepslate_tile_slab')
    # 两格之间补中柱、进深梁和半隔扇。两路分别上南阶，夹道仍能穿屋接北廊。
    for c in (789,795):
        b.set(4794,70,c,'smooth_stone')
        b.fill(4794,71,c,4794,72,c,WOOD)
    b.fill(4794,74,790,4794,74,794,'dark_oak_log[axis=z]')
    b.fill(4794,70,790,4794,70,794,'spruce_planks')
    for c in (790,792,794):
        b.fill(4794,71,c,4794,73,c,'stripped_dark_oak_log')
    for c in (791,793):
        b.fill(4794,71,c,4794,72,c,'white_stained_glass_pane')
        b.set(4794,73,c,'dark_oak_planks')
    for a in (4792,4796):
        b.fill(a-1,69,796,a+1,69,796,'smooth_stone')
        b.fill(a-1,68,798,a+1,68,798,'andesite')


def _lion_studio(b):
    """探真书屋，图40平面内有纵隔和东部横分格。冈上以窗代后口。"""
    # 半高东槛、南面临窄院，留明间和两端回廊的连续路线。
    b.fill(4785,77,753,4791,81,753,'stripped_spruce_log')
    for a in (4785,4786,4787,4789,4790,4791):
        b.fill(a,78,753,a,80,753,'white_stained_glass_pane')
    b.fill(4789,77,754,4789,81,755,DARK)
    b.fill(4789,77,759,4789,81,760,DARK)
    b.fill(4789,81,756,4789,81,758,'stripped_dark_oak_log[axis=z]')
    for c in (754,760):
        b.fill(4790,77,c,4796,77,c,'spruce_planks')
        b.fill(4791,78,c,4795,78,c,'spruce_slab')
    b.fill(4793,77,755,4796,77,756,'spruce_planks')
    b.fill(4793,78,755,4796,78,756,'cyan_carpet')
    b.fill(4793,77,757,4796,77,757,'spruce_stairs[facing=north]')
    b.fill(4780,77,754,4784,79,754,'bookshelf')
    b.fill(4780,77,759,4784,77,759,'dark_oak_slab[type=top]')
    b.set(4784,78,759,'potted_bamboo')
    b.set(4782,77,757,'dark_oak_stairs[facing=north]')
    # 书屋的东西两侧落地处留三格路，隔栏只倚冈内坡。
    b.fill(4786,82,763,4790,82,763,'dark_prismarine')
    b.plaque(4788,82,764,'探真書屋')
    # 院中斜落的土坡在旧稿被削成整面石壁，按图40在冈脚留斜折。
    for a,r in ((4778,2),(4779,2),(4780,3),(4781,3),(4782,4),(4783,4),
                (4784,3),(4785,3),(4786,2),(4787,2),(4788,2),(4789,3),
                (4790,3),(4791,3),(4792,4),(4793,3),(4794,2)):
        for j in range(r):
            h=75-j-(a%4==1)
            c=766+j
            b.fill(a,68,c,a,h-1,c,'dirt' if j<2 else 'tuff')
            b.set(a,h,c,'grass_block' if j or a%3 else 'andesite')
    for a,r in ((4779,2),(4781,4),(4783,3),(4786,2),(4789,3),(4792,3),(4794,2)):
        for j in range(-1,2):
            m='andesite' if j else 'mossy_cobblestone'
            b.fill(a+j,68,770,a+j,68+r-abs(j),770,m)
            if r>2:
                b.fill(a+j,68,771,a+j,68+r-2-abs(j),771,'stone')
    b.fill(4783,77,765,4793,77,765,'dark_oak_fence')


    _lion_study_returns(b)


def _lion_study_returns(b):
    """展2、展43。探真书屋后垣沿冈石折至西落廊，南横廊长段六格。"""
    # 书屋后至西降廊的细围线。保留下层冈石，按高差分段升帽。
    rim={}
    for x in range(4771,4799):
        rim[x,747]=74+min(4,max(0,(x-4781)//2))
    for z in range(748,765):
        rim[4771,z]=74+max(0,(z-751)//2)
    for z,y in enumerate((78,78,79,79,80),748):
        rim[4798,z]=y
    for (x,z),top in rim.items():
        foot=next((y+1 for y in range(top-1,68,-1)
                   if b.get(x,y,z) not in ('air',None)),69)
        b.set(x,foot,z,STONE)
        b.fill(x,foot+1,z,x,top-1,z,'white_terracotta')
        b.set(x,top,z,'deepslate_tiles')
        if (x,z)!=(4798,752):  # 东北山柱外留原檐下挑头收墙帽。
            b.set(x,top+1,z,'deepslate_tile_slab')

    # 上折角原只铺到西梯中线。西添一条过身踏面，贴后墙收至旧梯柱。
    b.fill(4772,76,762,4772,76,764,STONE)
    b.set(4772,77,762,'dark_oak_fence')
    b.fill(4772,81,762,4772,81,764,'dark_oak_log[axis=z]')
    b.fill(4772,82,762,4772,82,764,'deepslate_tile_slab')

    # 西端近方形转角单独收头。保留原上山踏步与两侧灯下净空。
    for x in range(4771,4778):
        for z in range(775,778):
            b.set(x,69,z,STONE)
            b.set(x,74,z,'dark_oak_log[axis=x]' if z==777 else 'dark_oak_planks')
            b.set(x,75,z,'deepslate_tiles')
            if z==775:
                b.set(x,76,z,'polished_deepslate')
        b.set(x,75,778,'deepslate_tile_slab')
    b.fill(4773,70,776,4773,73,776,'air')
    b.set(4771,70,777,'smooth_stone')
    b.fill(4771,71,777,4771,72,777,WOOD)
    b.set(4771,73,777,'dark_prismarine')
    b.fill(4772,70,777,4777,70,777,'dark_oak_fence')

    # 下横廊两支之间取六跨，原东梯落脚让开中路。灯仍贴穿梁，四盏不加数。
    for x in (4779,4785,4792,4798):
        for z in (772,776):
            b.fill(x,70,z,x,73,z,'air')
        b.fill(x,73,773,x,74,775,'air')
    for x in range(4777,4802,4):
        for z in (772,776):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,72,z,WOOD)
            b.set(x,73,z,'dark_prismarine')
        b.fill(x,74,773,x,74,775,'dark_oak_log[axis=z]')
        for z,face in ((773,'north'),(775,'south')):
            b.set(x,73,z,f'dark_oak_stairs[facing={face},half=top]')
    for x in (4781,4785,4793,4797):
        b.set(x,73,774,'lantern[hanging=true]')


def _lion_court(b):
    """丛芳榭前廊归位。降阶对琴清斋，东入横碧轩，西往石冈。"""
    b.fill(4725,69,831,4725,69,833,'stone_brick_stairs[facing=east]')
    b.fill(4731,69,831,4731,69,833,'stone_brick_stairs[facing=west]')
    b.fill(4704,68,831,4778,68,833,'andesite')
    for a in (4725,4731):
        b.fill(a,68,831,a,68,833,'smooth_stone')
    # 西亭南下访石，砌三格小径，东折穿西廊。
    b.fill(4651,68,839,4665,68,841,'andesite')
    b.fill(4663,68,832,4665,68,841,'andesite')
    b.fill(4665,68,831,4693,68,833,'andesite')
    # 西冈两石趾在六角亭北贴合。保留东折山隙，不增无据岩洞。
    _pierced_stone(b,4648,821,69,('  #### ',' ##..##','###..##',' ####+ ','  ##   ','  +    '))
    _lion_hengbi(b)


def _lion_hengbi(b):
    """狮子林图40。东五间向水，西八跨接旧院。虹桥落在北次间，正阶另在明间。"""
    # 以两条穿廊在后檐的转角定轩身两山。台明南展，北侧留旧登阶。
    cols=(822,829,835,841,847,854)
    outer=tuple(range(822,855,4))
    bx,bz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    b.fill(4782,70,822,4794,75,854,'air')
    b.fill(4782,69,818,4794,69,820,'air')
    b.fill(4787,69,818,4789,69,820,'polished_andesite')
    b.fill(4782,69,821,4794,69,855,STONE)
    # 西廊内股同五间屋共用后墙，廊外短跨不同于轩身柱缝。
    b.fill(4778,70,823,4781,74,853,'air')
    b.fill(4778,69,822,4781,69,854,STONE)
    for z in range(822,855):
        b.set(4778,74,z,bz)
        b.set(4782,74,z,bz)
    for z in outer:
        b.set(4778,70,z,'smooth_stone')
        b.fill(4778,71,z,4778,73,z,WOOD)
        b.fill(4778,74,z,4782,74,z,bx)
        for a,d in ((4779,'west'),(4781,'east')):
            b.set(a,73,z,'dark_oak_stairs[half=top,facing='+d+']')
    # 檐柱在转角外边落脚，让开两道横穿廊的中线。
    # 旧路横穿北次间，保留朝院踏步。南北端穿廊的走心不可落柱。
    for z in (822,854):
        b.fill(4778,70,z-1,4781,73,z+1,'air')
        b.fill(4778,69,z-1,4781,69,z+1,STONE)
    for z in (820,856):
        b.set(4778,70,z,'smooth_stone')
        b.fill(4778,71,z,4778,73,z,WOOD)
        b.set(4778,74,z,bx)
    b.fill(4778,69,831,4778,69,833,'stone_brick_stairs[facing=east]')
    # 桥头路径不动，东阶横向一间。其南另有图2-2B-57所绘短阶。
    b.fill(4795,69,822,4795,69,854,'smooth_stone')
    for z in (832,838):
        b.fill(4796,69,z-2,4796,69,z+2,'stone_brick_stairs[facing=west,half=bottom]')
    # 北梢间靠桥一侧不另立扇边，保留向清淑斋斜看的旧轴。
    # 轩身内外柱与檐下横架。后墙留北次间通口，沿用旧路穿行条件。
    for x in (4782,4791,4794):
        b.fill(x,75,822,x,75,854,'dark_prismarine')
        b.fill(x,76,822,x,76,854,bz)
    for z in cols:
        for x in (4782,4791,4794):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,75,z,WOOD)
            for d in PAIR:
                if 822<z+d<854:
                    b.set(x,74,z+d,'dark_oak_stairs[half=top,facing='+('north' if d>0 else 'south')+']')
        b.fill(4782,76,z,4794,76,z,bx)
        b.fill(4784,77,z,4789,77,z,bx)
        b.fill(4786,78,z,4788,78,z,bx)
        for x,d in ((4783,'west'),(4790,'east'),(4792,'west'),(4793,'east')):
            b.set(x,75,z,'dark_oak_stairs[half=top,facing='+d+']')
    # 侧面以粉墙止在内柱。自东院北行可过山头，不绕水岸出檐。
    for z in (822,854):
        b.fill(4783,70,z,4790,70,z,STONE)
        b.fill(4783,71,z,4790,74,z,'white_terracotta')
        b.fill(4783,75,z,4790,75,z,bx)
        b.fill(4792,70,z,4793,74,z,'air')
    for j,(lo,hi) in enumerate(zip(cols,cols[1:])):
        if j!=1:
            b.fill(4782,70,lo+1,4782,70,hi-1,STONE)
            b.fill(4782,71,lo+1,4782,73,hi-1,'white_terracotta')
        # 前廊开敞，北次间承原桥头口。栏、槛及折收的扇边拟作，不添图样未载的靶窗。
        if j in (1,2):
            b.set(4791,74,lo+1,'dark_oak_slab[type=top]')
            b.set(4791,74,hi-1,'dark_oak_slab[type=top]')
            continue
        b.fill(4791,70,lo+1,4791,70,hi-1,'dark_oak_slab[type=top]')
        b.fill(4790,70,lo+1,4790,70,hi-1,'spruce_slab')
        b.fill(4794,70,lo+1,4794,70,hi-1,'dark_oak_fence')
        for a in ((lo+1,) if j==0 else (lo+1,hi-1)):
            b.fill(4791,71,a,4791,74,a,'stripped_dark_oak_log')
            b.set(4791,73,a+(1 if a==lo+1 else -1),'spruce_slab[type=top]')
    # 北侧夹院下阶仍在旧位。南端从前廊往东厢有连廊，檐下保持两格宽。
    b.fill(4792,69,818,4793,69,821,'polished_andesite')
    b.fill(4789,69,819,4792,69,821,'polished_andesite')
    b.fill(4792,69,855,4793,69,858,STONE)
    b.fill(4792,70,855,4793,73,858,'air')
    for z in (825,838,850):
        b.fill(4785,78,z,4789,78,z,bx)
        b.set(4787,77,z,'lantern[hanging=true]')
    b.fill(4794,75,830,4794,75,834,'dark_prismarine')
    b.plaque(4795,75,832,'橫碧軒',facing='east')


def _lion_pavilion(b):
    """图200，漾月亭居方台中央，前后两向移步见水。"""
    x,z=4752,904
    pavilion(b,x,69,z,13,sides=4,base=2,h=8)
    # 四角立柱之外，南北各分三间，中间对甬道与泊岸。东西留长坐榻。
    b.fill(x-5,70,z-5,x+5,70,z+5,'spruce_planks')
    for i in PAIR:
        c=z+i*6
        for j in PAIR:
            a=x+j*3
            b.fill(a,71,c,a,77,c,WOOD)
            b.set(a,71,c,'smooth_stone')
            b.set(a,77,c,'dark_prismarine')
            b.fill(x+j*4,71,c,x+j*5,71,c,'dark_oak_fence')
        a=x+i*5
        b.fill(a,71,z-4,a,71,z+4,'spruce_slab')
        for j in PAIR:
            b.set(a,71,z+j*4,DARK)
            b.set(x+i*6,71,z+j*3,WOOD)
        b.fill(x+i*8,69,z-8,x+i*8,69,z+8,'diorite_wall')
        for j in PAIR:
            b.fill(x+i*4,69,z+j*8,x+i*8,69,z+j*8,'diorite_wall')


def _lion_bank_hall(b,x,sign):
    """图40、图2-2B-57和图200。三间临水小屋在方亭两翼，重柱中间敞开。"""
    z=878
    # 抬高近湖的缓坡两格托住石台，不能把伸向方亭的两支水面改为院地。
    for a in range(x-11,x+12):
        for j in range(-14,15):
            if abs(a-x)<=10 or abs(j)<=4:
                b.fill(a,66,z+j,a,67,z+j,STONE)
                b.set(a,68,z+j,'smooth_stone' if abs(a-x)>9 or abs(j)>13 else PAVING)
    # 借卷棚的屋面，另依图落柱。两翼各朝中央水湾，前后檐外都有踏步。
    hall(b,x,69,z,25,17,bays=3,h=8,base=1,overhang=2,style='garden',
         facing='e' if sign<0 else 'w',roof='juan',interior=False)
    b.fill(x-8,70,z-12,x+8,75,z+12,'air')
    b.fill(x-8,69,z-12,x+8,69,z+12,STONE)
    b.fill(x-5,69,z-10,x+5,69,z+10,'spruce_planks')
    # 两排外柱之间各有三跨，次间六格、明间八格。外圈转角的短跨不另算开间。
    for d in PAIR:
        a=x+8*d
        inner=x+5*d
        b.fill(a,76,z-12,a,76,z+12,'dark_oak_log[axis=z]')
        b.fill(inner,76,z-12,inner,76,z+12,'dark_oak_log[axis=z]')
        b.fill(a,75,z-12,a,75,z+12,'cyan_terracotta')
        b.fill(inner,75,z-10,inner,75,z+10,'dark_oak_log[axis=z]')
        for j in (-12,-10,-4,4,10,12):
            c=z+j
            b.set(a,70,c,'polished_andesite')
            b.fill(a,71,c,a,75,c,WOOD)
            if abs(j)==12:
                b.fill(x-8,75,c,x+8,75,c,'dark_prismarine')
            if abs(j) in (4,10,12):
                b.set(inner,70,c,'smooth_stone')
                b.fill(inner,71,c,inner,75,c,WOOD)
            b.fill(x-8,76,c,x+8,76,c,'dark_oak_log[axis=x]')
            b.set(a-d,74,c,'dark_oak_stairs[half=top,facing='+('east' if d>0 else 'west')+']')
            b.set(a-d,75,c,'stripped_dark_oak_log[axis=x]')
        # 图上两山封实，长面在明间中断。侧间槛窗、立框与靠窗长凳为推拟。
        c=z+10*d
        b.fill(x-4,70,c,x+4,70,c,STONE)
        b.fill(x-4,71,c,x+4,74,c,'white_terracotta')
        b.fill(x-4,75,c,x+4,75,c,'dark_oak_log[axis=x]')
        for side in PAIR:
            i=z+side*7
            b.fill(inner,70,i-2,inner,71,i+2,'spruce_planks')
            b.fill(inner,72,i-2,inner,74,i+2,'white_stained_glass_pane')
            b.fill(inner,72,i,inner,74,i,'stripped_dark_oak_log')
            b.fill(inner-d,70,i-2,inner-d,70,i+2,'dark_oak_slab')
            b.fill(inner,70,z+side*3,inner,74,z+side*3,'spruce_planks')
            b.fill(a,74,z+side*5,a,74,z+side*5,'warped_planks')
        b.set(x,74,c-2*d,'lantern[hanging=true]')
        b.fill(x,75,c-2*d,x,75,c,'dark_oak_log[axis=z]')
        b.fill(x+10*d,69,z-3,x+10*d,69,z+3,
               'stone_brick_stairs[facing='+('west' if d>0 else 'east')+']')
    # 岸脚仅在两条内港的转角收边，不改底水和原白石栏。
    b.fill(x-11*sign,66,z-9,x-11*sign,68,z+14,'stone_bricks')
    b.fill(x-11*sign,68,z-9,x-11*sign,68,z+14,'smooth_stone')
    for a in (x-5,x+5):
        b.fill(a,75,z-3,a,75,z+3,'dark_prismarine')


def _lion_west_porches(b):
    """图40及图2-2B-57第22处。两座五间屋隔着旱院，东西回廊接各自内檐。"""
    cols=(4733,4741,4748,4756,4763,4771)
    for z in (816,860):
        # 后廊不能让通用后墙封死。两条廊都在正身檐下，内外柱各六根。
        b.fill(4733,70,z-7,4771,75,z-4,'air')
        b.fill(4733,70,z+4,4771,75,z+7,'air')
        for d in PAIR:
            c=z+d*7
            b.fill(4733,69,c,4771,69,c-2*d,STONE)
            b.fill(4733,75,c,4771,75,c,'cyan_terracotta')
            b.fill(4733,76,c,4771,76,c,'dark_oak_log[axis=x]')
            for x in cols:
                b.fill(x,76,c,x,76,c-3*d,'dark_oak_log[axis=z]')
                for v in (c,c-3*d):
                    b.fill(x,71,v,x,75,v,WOOD)
                    b.set(x,70,v,'polished_andesite')
                b.set(x,75,c-d,'dark_oak_stairs[half=top,facing='+('north' if d<0 else 'south')+']')
                b.set(x,75,c-2*d,'dark_oak_stairs[half=top,facing='+('south' if d<0 else 'north')+']')
            # 两侧四间槛窗。明间南北贯通，门心不装臆拟匾额。
            line=z+4*d
            for l,r in zip(cols,cols[1:]):
                b.fill(l+1,75,line,r-1,75,line,'dark_prismarine')
                if l<4752<r:
                    for v in (l+1,r-1):
                        b.fill(v,70,line,v,74,line,'spruce_planks')
                    continue
                b.fill(l+1,70,line,r-1,71,line,'spruce_planks')
                b.fill(l+1,72,line,r-1,74,line,'white_stained_glass_pane')
                b.fill((l+r)//2,72,line,(l+r)//2,74,line,'stripped_dark_oak_log')
        # 正身两山止在内柱。给南北廊留出两格通口。
        for x in (4733,4771):
            b.fill(x,70,z+5,x,74,z+6,'air')
            b.fill(x,70,z-6,x,74,z-5,'air')
        for j in (-6,6):
            for x in (4745,4759):
                b.set(x,76,z+j,'dark_oak_log[axis=x]')
                b.set(x,75,z+j,'lantern[hanging=true]')
    # 丛芳榭南阶上的一块平地。只收中段，不把游廊重铺成另一排檐柱。
    b.fill(4748,69,825,4756,69,826,'smooth_stone')
    b.fill(4749,69,827,4755,69,827,'stone_brick_stairs[facing=north]')
    # 两条回廊南端到琴清斋北廊。东侧外股接横碧轩，内股引向东厢。
    for x,t in ((4728,4733),(4780,4771)):
        gallery(b,x,69,822,t,822)
        gallery(b,x,69,854,t,854)
        for v in (822,854):
            j=821 if v==822 else 854
            b.fill(min(t,x),70,j,max(t,x),73,j+1,'air')
        # 端廊用正身既有檐柱收头。
        b.fill(t,70,824,t,74,824,'air')
        b.fill(t,70,852,t,74,852,'air')
    for a,c,A,C in ((4716,866,4716,854),(4716,854,4728,854),
                     (4780,854,4788,854),(4788,856,4788,866),
                     (4788,856,4800,856),(4800,856,4800,866)):
        gallery(b,a,69,c,A,C)
        # 接头中缝只开在走心，外柱留在两侧。
        b.fill(a,70,c,A,73,C,'air')
    for x in (4716,4788,4800):
        b.fill(x,70,865,x,73,867,'air')
    # 檐廊借水榭的转角柱。避免在同一柱脚旁再立一柱。
    for a in (4714,4790,4798):
        b.fill(a,70,866,a,74,866,'air')
    # 图40两道纵廊均见三格，图2-2B-57可辨两道中架。折口让原横穿线，
    # 从Z856转角到水榭北檐按3、3、4分跨，南端借原屋柱，不加并柱。
    for x in (4788,4800):
        b.fill(x-2,70,861,x+2,74,861,'air')
        for side in PAIR:
            a=x+side*2
            b.set(a,74,861,'dark_oak_log[axis=z]')
            for z in (859,862):
                b.set(a,70,z,'smooth_stone')
                b.fill(a,71,z,a,72,z,WOOD)
                b.set(a,73,z,'dark_prismarine')
                b.set(a-side,73,z,'dark_oak_stairs[half=top,facing='+('east' if side>0 else 'west')+']')
        for z in (859,862):
            b.fill(x-2,74,z,x+2,74,z,'dark_oak_log[axis=x]')
        b.set(x,73,862,'lantern[hanging=true]')
    for x,d in ((4790,'west'),(4798,'east')):
        b.set(x,74,866,'dark_oak_log[axis=x]')
        b.set(x,73,866,'dark_oak_stairs[half=top,facing='+d+']')
    # 岸角以石条压顶，在东西两道踏跺前留出折返路。
    for west,east in ((4722,4727),(4781,4783)):
        b.fill(west,68,869,east,68,871,PAVING)
        b.fill(west,68,872,east,68,872,STONE)
    # 出廊到明间石阶，两屋之间留沿岸小路。
    for x,d in ((4728,-1),(4780,1)):
        b.fill(x-2,69,857,x+2,69,857,'stone_brick_stairs[facing=north]')
        b.fill(x+3*d,68,864,x+8*d,68,866,PAVING)
        b.fill(x+7*d,68,866,x+8*d,68,884,PAVING)
    # 恢复案脚与石栏北端靠帮，石栏本身保持原位。
    for a,c in ((4736,816),(4738,816),(4769,859),(4769,861)):
        b.set(a,70,c,DARK)
    for a in (4749,4755):
        b.set(a,69,872,'smooth_stone')


def _lion(g):
    """69 西部为狮子林正院，中部池中岛，东部沿山散置小景。"""
    b=g.b
    g.ground(1240,486,1263,509)
    g.ground(1251.5,504,1252.5,514)
    g.ground(1260,477,1298,502)
    # 保持原有陆地和开水范围。两支水面上不再悬铺院砖。
    g.ground(1246,488,1259,508)
    b.fill(4728,68,800,4780,68,872,'stone')
    for a in (4728,4780):
        b.fill(a,68,800,a,68,872,STONE)
    for c in (800,872):
        b.fill(4728,68,c,4780,68,c,STONE)
    # 073-2及图40，阁前西岸直落到虹桥。止于岸内，勿让五格宽的院路悬入方池。
    g.paving((1252,516),(1252,486),(1263.75,486),r=2)
    g.paving((1242,504),(1262,504),(1262,496))
    for u in (1246,1259):
        g.walk((u,493.5),(u,501.5))
    g.walk((1259,499.75),(1261,499.75))
    g.walk((1261,484),(1268,484))
    # 横碧轩五间前后廊，北次间正对虹桥。
    g.house(1261,497.5,33,13,5,style='garden',roof='juan',face='e',inside=False)
    # 西廊与横碧轩前后台面同高，外缘另落一步通丛芳榭前院。
    x,z=P(1259,496)
    b.fill(x-2,69,z-2,x-2,69,z+2,'stone_brick_stairs[facing=east]')
    g.house(1252,503,39,15,5,style='garden',roof='xie')
    g.house(1252,492,39,15,5,style='study',roof='juan',h=8)
    for i in PAIR:
        _lion_bank_hall(b,4752+i*42,i)
    _lion_west_porches(b)
# 图40、卷四91页。探真书屋高居土冈，院前横廊西转北，东支折两弯。
    _crags(g,[(1258.5,477.5,10,6),(1261,476.5,9,8),(1263.5,477,10,7)])
    x,z=P(1261,477.5)
    b.fill(x-11,68,z-6,x+11,75,z+6,'andesite')
    b.fill(x-11,76,z-6,x+11,82,z+6,'air')
    # 山脚平廊绕南，东与阁前廊相接。
    g.walk((1265,484),(1265,481.5),(1257.25,481.5))
    # 两端分级转上。每折在平段以搭接屋面收头。
    for a,c,X,Z in ((4773,764,4780,764),(4796,764,4796,766),(4796,766,4804,766)):
        b.fill(a-2,68,c-2,X+2,75,Z+2,'andesite')
        b.fill(a-2,76,c-2,X+2,81,Z+2,'air')
        gallery(b,a,76,c,X,Z,width=5)
    # 上廊从两次间前接入，沿明间外缘留眺院的平台。
    b.fill(x-9,76,z+4,x+9,76,z+6,'spruce_planks')
    b.fill(x-6,75,z+7,x+6,76,z+7,'stone_bricks')
    b.fill(x-6,68,z+7,x+6,74,z+7,'andesite')
    # 东侧直落七级，西侧每降二至三级留平步。灰瓦沿坡错落。
    for a,start in ((4773,765),(4804,767)):
        # 西端行程较长，东端借东西一段回折以收足高差。
        for c in range(start,775):
            k=774-c
            rise=min(7,k if a==4804 else k-k//4)
            y=69+rise
            t=max(0,k-1)
            step=rise>min(7,t if a==4804 else t-t//4)
            b.fill(a-2,68,c,a+2,y-1,c,'stone_bricks')
            b.fill(a-2,y,c,a+2,y,c,'andesite_stairs[facing=north]' if step else 'smooth_stone')
            b.fill(a-1,y+1,c,a+1,y+5,c,'air')
            for i in PAIR:
                j=a+i*2
                b.set(j,y,c,'stone_bricks')
                if k in (0,3,6,9):
                    b.fill(j,y+1,c,j,y+5,c,'stripped_mangrove_log')
                    b.set(j,y+1,c,'smooth_stone')
                else:
                    b.fill(j,y+1,c,j,y+4,c,'air')
                    b.set(j,y+1,c,'dark_oak_fence')
                b.set(j,y+4,c,'dark_prismarine')
            b.fill(a-2,y+5,c,a+2,y+5,c,'dark_oak_planks')
            for j in range(-3,4):
                h=y+6+(3-abs(j))//2
                if abs(j)<=1:
                    b.set(a+j,h-1,c,'deepslate_tiles')
                b.set(a+j,h,c,'polished_deepslate' if not j else
                      'deepslate_tile_slab' if abs(j)%2 else 'deepslate_tiles')
    # 上阶与横廊斜接处撤掉廊边中柱，通向书屋外檐。
    b.fill(4803,77,766,4805,80,766,'air')
    b.fill(4795,77,762,4797,80,766,'air')
    b.fill(4778,77,762,4781,80,765,'air')
    g.house(1261,477.5,21,11,3,style='study',roof='juan',y=76,inside=False)
    b.fill(4778,77,763,4778,80,764,'air')
    b.fill(4795,77,763,4797,80,764,'air')
    b.fill(x-6,76,z+7,x+6,76,z+7,'spruce_planks')
    b.fill(x-6,77,z+7,x+6,77,z+7,'dark_oak_fence')
    # 下廊西东落脚与坡道相交处留通间。
    b.fill(4772,70,774,4774,73,775,'air')
    b.fill(4803,70,774,4805,73,775,'air')
    b.fill(4803,70,782,4805,73,783,'air')
    _lion_west(g)
    # 图40、图200，石冈收在西边六角亭外，旧院中间通视。
    g.rock(1224.5,493.25,5,8)
    g.rock(1228.5,492.75,5,8)
    _lion_west_bend(b)
    _lion_west_foot(b)
    _lion_inner(b)
    _lion_short_court(b)
    _lion_studio(b)
    _lion_court(b)
    _lion_pavilion(b)
    g.visit('狮子林',1252,496)
    _lions_east(g)
    # 588卷首漆线及改准样，东榭东柱至溪南山脚，抵水关前向北短折。
    # 顺石脚止于券南，不在水上砌墙。单墙高度、瓦色按本院取拟。
    wall(b,4803,69,874,4865,874,height=4)
    wall(b,4865,69,865,4865,874,height=4)
    # 墙下齐岸，关南墙外另有弧形山嘴。下层不挖土，露岸以层石和半石收边。
    b.fill(4821,66,874,4865,67,874,STONE)
    b.fill(4821,68,874,4865,68,874,'andesite')
    for j,(high,mid,low) in enumerate(((4870,4872,4873),(4871,4873,4875),(4871,4872,4875),
                                       (4870,4871,4874),(4869,4871,4873),(4868,4870,4871),
                                       (4867,4868,4870))):
        c=868+j
        for a in range(high,4877):
            material=('tuff','mossy_cobblestone','andesite','stone','tuff')[(a+2*j)%5]
            b.fill(a,66,c,a,67,c,material)
            b.set(a,68,c,material if a<=low else
                  ('cobblestone_slab' if (a+j)%3 else 'andesite_slab'))
            if a<=mid:
                b.set(a,69,c,'andesite_slab' if a==high or a==mid else material)
    # 关外山根沿干岸向外错出石唇，只在水面以上，避开正对券洞的一侧。
    for a,c,face,strip in ((4866,875,'north','1332123421'),(4877,869,'west','123432')):
        for j,level in enumerate(strip):
            u=a+j if face=='north' else a
            v=c+j if face=='west' else c
            if level=='1':
                b.set(u,66,v,'cobblestone_slab')
            else:
                b.set(u,66,v,'andesite_stairs[facing='+face+']' if level=='2' else
                      'stone_stairs[half=top,facing='+face+']')
                if level in '34':
                    b.set(u,67,v,'andesite_slab' if level=='3' else 'stone_stairs[facing='+face+']')
    # 桥东落地后可从台明与北石间绕行。仅切既有石脚两级，另补侧阶一块，
    # 使两处高差可以双向走过。此为游戏踏面，不据此判定图上有北阶。
    b.set(4824,69,829,'stone_brick_stairs[facing=south]')
    b.set(4819,69,819,'stone_stairs[facing=north]')
    b.set(4819,70,818,'andesite_stairs[facing=north]')
    g.bridge((1209.5,597.5),(1209.5,606.5),r=3,rise=2)
    g.kiosk(1209.5,611,13,4)
    g.paving((1209.5,606.5),(1209.5,611))



def _baoxiang_gate(b):
    """样069-1，南门前平台两端为相向的踏道，正中没有直跑。"""
    x=4018
    b.fill(x-8,69,825,x+8,69,829,'stone_bricks')
    b.fill(x-7,69,825,x+7,69,829,'smooth_stone')
    b.fill(x-8,70,829,x+8,70,829,'diorite_wall')
    b.fill(x-8,68,830,x+8,68,831,'polished_andesite')
    for i in PAIR:
        a=x+i*9
        b.fill(a,69,826,a,69,828,'stone_brick_stairs[facing='+('west' if i>0 else 'east')+']')
        b.fill(a,69,825,a,69,825,'polished_diorite')
        b.fill(a,69,829,a,69,829,'polished_diorite')
        b.fill(a+i,68,826,a+i*3,68,831,'polished_andesite')
        b.fill(x+i*7,70,829,x+i*7,71,829,'polished_diorite')
        b.set(x+i*7,72,829,'quartz_slab')
    b.fill(x-2,75,824,x+2,75,824,'dark_prismarine')
    b.plaque(x,75,825,'寶相寺')


def _baoxiang_arch(b):
    """昙霏阁下为门洞，洞上敞厅用木铺板。门券分石与厅沿收口推拟。"""
    x=4018
    # 内券下直上收，中心高五格，两侧四格，北口外接五级石磴。
    for c in range(783,791):
        front=c in (783,790)
        for i in PAIR:
            a=x+3*i
            b.fill(a,69,c,a,71,c,'smooth_stone' if front else 'stone_bricks')
            b.set(a,72,c,'polished_diorite')
            b.set(x+2*i,73,c,'polished_diorite' if front else 'stone_bricks')
            b.set(x+2*i,74,c,'stone_bricks')
            b.set(a,73,c,STONE)
            b.set(a,74,c,STONE)
            if front:
                b.fill(x+4*i,69,c,x+6*i,74,c,STONE)
                b.fill(x+3*i,69,c,x+6*i,69,c,'polished_andesite')
                b.fill(x+3*i,72,c,x+6*i,72,c,'polished_diorite')
        b.fill(x-1,74,c,x+1,74,c,'polished_diorite' if front else 'smooth_stone')
        if front:
            b.set(x,74,c,'chiseled_quartz_block')
    b.fill(x-5,75,784,x+5,75,788,'spruce_planks')
    b.fill(x-6,75,790,x+6,75,790,'dark_oak_log[axis=x]')
    for i in PAIR:
        b.fill(x+i*4,75,782,x+i*5,75,784,'spruce_planks')
        # 西、东短梯上口朝厅内敞开，临空一边留短栏。
        b.fill(x+i*7,76,779,x+i*7,76,782,'diorite_wall')
        b.fill(x+i*4,69,779,x+i*4,75,781,STONE)
        b.fill(x+i*4,76,779,x+i*4,76,781,'diorite_wall')
        b.fill(x+i*4,76,783,x+i*5,79,783,'air')
    # 桁下收边，避免山面半砖在敞厅内透出一道天缝。
    for i in PAIR:
        b.fill(x+i*6,82,784,x+i*6,82,788,'dark_prismarine')
    b.fill(x-5,82,786,x+5,82,786,'dark_oak_log[axis=x]')
    b.fill(x-1,81,789,x+1,81,789,'dark_prismarine')
    b.plaque(x,81,790,'曇霏閣')


def _baoxiang_wings(b):
    """样069-1。前院西云窦、东松关各三间，上院两配殿另列。"""
    for i in PAIR:
        x=4018+26*i
        hall(b,x,69,803,11,9,bays=3,base=1,h=7,style='temple',roof='juan',
             tile='gray',overhang=1,interior=False)
        b.fill(x-2,75,807,x+2,75,807,'dark_prismarine')
        b.plaque(x,75,808,'雲竇' if i<0 else '松關')
        b.fill(x-1,68,809,x+1,68,816,'polished_andesite')
        b.fill(x,68,814,4018+20*i,68,816,'polished_andesite')
        # 云窦两边槛窗，乾隆二十四年六月初三日金玉作档。
        if i<0:
            for j in PAIR:
                a=x+j*3
                b.fill(a-1,70,807,a+1,70,807,'stripped_spruce_log')
                b.fill(a-1,71,807,a+1,73,807,'glass_pane')
                b.fill(a-1,74,807,a+1,74,807,DARK)
                b.fill(a,71,807,a,73,807,'dark_oak_fence')
        # 两个浅院用短垣相隔，循墙门转入山门内的正院。
        a=4018+20*i
        wall(b,a,69,810,a,818,height=5)
        b.fill(a,69,814,a,72,816,'air')
        b.fill(a,73,813,a,73,817,'dark_oak_log[axis=z]')
        b.fill(4018+20*i,68,814,4018+4*i,68,815,'polished_andesite')
        # 侧门前落踏步通南廊和上院。上院配殿南侧接平廊。
        b.fill(x-1,69,818,x+1,69,818,'stone_brick_stairs[facing=south]')
        a=4018+18*i
        b.fill(a-1,69,789,a+1,69,789,'stone_brick_stairs[facing=north]')
        b.fill(a-1,69,783,a+1,69,783,'stone_brick_stairs[facing=south]')


def _baoxiang_axis(g):
    """069-1 中路，昙霏阁下穿门洞，阶上月台朝正殿三间抱厦。"""
    b=g.b
    u=1068.5
    x,z=P(u,477.5)
    # 先立中轴桥台与前阶。专门绘制的正殿、抱厦、梢间木梯在 baoxiang 内合入。
    b.fill(x-2,74,z+5,x+2,79,z+15,'air')
    b.fill(x-2,73,z+5,x+2,73,z+15,'polished_andesite')
    _apron(b,x,z+16,19,3,5,rail=True)
    b.fill(x-2,80,z+15,x+2,80,z+15,'blue_terracotta')
    b.plaque(x,80,z+16,'現大圓鏡')
    # 昙霏取敞厅叠在台座之上的解释。台座内穿南北门，东侧小梯上厅。
    c=z+28
    for side in PAIR:
        g.walk((u+side*1.75,484.5),(u+side*5.25,484.5),tile='gray')
        b.fill(x+3*side,69,c-3,x+7*side,74,c+3,STONE)
        b.fill(x+3*side,69,c+3,x+7*side,69,c+3,'polished_andesite')
        b.fill(x+2*side,73,c-3,x+2*side,74,c+3,'polished_andesite')
    b.fill(x-7,75,c-4,x+7,75,c+4,'smooth_stone')
    b.fill(x-1,74,c-3,x+1,74,c+3,'polished_andesite')
    b.fill(x-2,68,c-3,x+2,68,c+3,'smooth_stone')
    g.house(u,484.5,13,7,3,y=76,h=7,base=0,roof='juan',tile='gray',inside=False)
    b.fill(x-6,76,c-3,x+6,80,c+3,'air')
    for i in (-6,-2,2,6):
        for s in PAIR:
            b.fill(x+i,76,c+3*s,x+i,81,c+3*s,WOOD)
            b.set(x+i,76,c+3*s,WHITE)
    for s in PAIR:
        b.fill(x+6*s,76,c-2,x+6*s,76,c+2,'dark_oak_fence')
    for j in PAIR:
        b.fill(x-5,76,c+3*j,x+5,76,c+3*j,'dark_oak_fence')
    # 侧梯独立于门洞中轴，沿月台两侧登上门洞上方的敞厅。
    for s in PAIR:
        for k in range(2):
            b.fill(x+s*5,69,c-9+k,x+s*7,73+k,c-9+k,STONE)
            b.fill(x+s*5,74+k,c-9+k,x+s*7,74+k,c-9+k,'stone_brick_stairs[facing=south]')
        b.fill(x+s*5,69,c-7,x+s*7,75,c-4,STONE)
        b.fill(x+s*4,76,c-7,x+s*5,79,c-3,'air')
    # 排架所示的澄光阁五间，两旁为松关、云窦。
    x,z=P(u,488.75)
    b.fill(x-2,79,z+6,x+2,79,z+6,'blue_terracotta')
    b.plaque(x,79,z+7,'澄光閣')


def _fahui_tower_finish(b):
    """塔院二次放线。样069-1定柱缝，样069-3-2与老照片校塔。不动四向龛面及题额。"""
    x,z=3796,769
    faces=('north','east','south','west')
    def set4(u,y,v,state,skip_south=False):
        # 同一柱缝只画一次。由南面顺转，以本面向内为正向。
        for j in range(4):
            if j or not skip_south:
                b.set(x+u,y,z+v,state(j) if callable(state) else state)
            u,v=-v,u
    def turn(mat,face=0,up=True):
        return lambda j:mat+'_stairs[facing='+faces[(j+face)%4]+',half='+('top' if up else 'bottom')+']'
    # 图21围廊北边柱心像素 2019 2050 2094 2133 2171 2214 2250 2278。
    # 两端转角间收小。外墙、南门东门及原屋面不动，四面共用四根内角柱。
    axes=(-14,-11,-6,-2,2,6,11,14)
    red='stripped_mangrove_log'
    green='dark_prismarine'
    stone='polished_diorite'
    for v in range(10,14):
        for u in range(-v,v):
            for y in range(72,77):
                set4(u,y,v,'air')
            set4(u,77,v,'spruce_planks')
    for u in range(-10,11):
        # 原转角柱落在外壁。复位旧缝墙心，保留原窗和门口。
        if abs(u)==10:
            for y in range(72,77):
                set4(u,y,14,'stone_bricks' if y==72 else 'white_terracotta')
        set4(u,76,11,green)
        set4(u,77,11,lambda j:red+'[axis='+('z' if j%2 else 'x')+']')
    for u in axes[:-1]:
        for v in (11,14):
            if abs(u)>v or u==v:continue
            set4(u,72,v,stone)
            for y in range(73,76):
                set4(u,y,v,red)
            set4(u,76,v,'warped_planks')
            set4(u,77,v,'dark_oak_log')
        if abs(u)>11:continue
        for v in (12,13):
            set4(u,77,v,lambda j:'dark_oak_log[axis='+('x' if j%2 else 'z')+']')
        set4(u,76,12,turn('dark_oak'))
        set4(u,76,13,turn('dark_oak',2))
        if u==-11:continue
        set4(u,76,10,turn('dark_prismarine',2))
        for i in PAIR:
            set4(u+i,75,11,turn('mangrove',3 if i>0 else 1))
    for i in PAIR:
        set4(10*i,75,11,turn('mangrove',1 if i>0 else 3))
        # 沿用原每面双灯，向外移到廊中。灯与雀替做法系拟。
        set4(8*i,76,13,'chain')
        set4(8*i,75,13,'lantern[hanging=true]')

    # 图23塔座另注方一丈七尺二寸。下出圭角、上枭台板之间收腰。
    # 三面五栏间六望柱，南面依图21留旧阶口。栏头避开七格龛面。
    for i in range(-4,5):
        centre=abs(i)<=1
        set4(i,72,5,turn('polished_diorite',0,False) if i else 'chiseled_quartz_block')
        set4(i,73,5,turn('quartz') if i else 'chiseled_quartz_block',centre)
        set4(i,74,5,'quartz_pillar' if i%2 else 'diorite_wall',centre)
    for i in PAIR:
        # 门口原留三格，挡在两端的栏柱退至两边。踏步两边贴象眼。
        b.set(x+2*i,74,z+5,stone)
        b.set(x+2*i,72,z+6,stone)
        b.set(x+2*i,73,z+6,'quartz_slab')
        b.set(x+2*i,72,z+7,'polished_diorite_slab')
    set4(-5,72,5,'quartz_pillar')
    set4(-5,73,5,'chiseled_quartz_block')
    set4(-5,74,5,'quartz_pillar')
    set4(-5,75,5,'quartz_slab')

    # 样069-3-2五踩出跳、檐间攒枋。旧照方层上檐小于下檐。
    # 保留龛图所在的三层实体。每次清檐仅动龛顶以上至下一层座，塔心不凿梯。
    def clear(y0,y1,r):
        b.fill(x-r,y0,z-r,x+r,y1,z+r,'air')
    def layer(y,r,form,core,lip=None):
        for a in range(-r,r+1):
            for c in range(-r,r+1):
                def inside(k):
                    if max(abs(a),abs(c))>k:return False
                    if form==8:return abs(a)+abs(c)<=round(k*1.42)
                    if form==0:return a*a+c*c<=(k+.35)**2
                    return True
                if inside(r):
                    b.set(x+a,y,z+c,core if lip is None or inside(r-1) else lip)
    def square(y,r,tile,slab):
        layer(y,r,4,tile,slab+'_slab')
        layer(y+1,r-2,4,tile)
        for i in range(1-r,r):
            if i%2==0:set4(i,y+1,r-1,slab+'_slab')
        set4(-r,y,r,tile)
        set4(-r,y+1,r,slab+'_slab')
        set4(1-r,y+1,r-1,tile)
    # 龛顶中央和两梢出头，转角上承斜跳。柱头和下枋避开原图框。
    clear(81,86,6)
    layer(81,4,4,'cut_red_sandstone')
    for k in range(-4,5):
        set4(k,81,4,'chiseled_sandstone' if k%2==0 else green)
        if k%2==0:set4(k,81,5,turn('sandstone'))
    set4(-5,81,5,'dark_prismarine')
    square(82,6,green,'dark_prismarine')
    layer(84,4,4,'cut_red_sandstone')
    for k in (-4,-2,0,2,4):
        set4(k,84,4,'chiseled_sandstone')
        if abs(k)<4:set4(k,84,5,turn('dark_prismarine'))
    square(85,5,'cut_sandstone','cut_sandstone')
    # 方层上枋托中座，八面肩各出一攒。保持第二层图框及其承托面。
    layer(87,4,8,'cut_red_sandstone')
    for u in (-2,0,2):set4(u,87,4,turn('sandstone'))
    set4(-3,87,3,'chiseled_sandstone')
    # 八方两道檐。四个对角的两端各起一脊，圆层脚下见一周台沿。
    clear(94,100,5)
    for y,r,m,s in ((94,5,'blue_terracotta','prismarine_brick'),
                     (97,4,'purple_terracotta','purpur')):
        layer(y,r,8,m,s+'_slab')
        layer(y+1,r-1,8,m,s+'_slab')
        for i in PAIR:
            end=i*(round(r*1.42)-r)
            set4(end,y,r,m)
            set4(end,y+1,r,s+'_slab')
            set4(i*r,y,abs(end),m)
            set4(i*r,y+1,abs(end),s+'_slab')
    layer(96,3,8,'warped_planks')
    for k in PAIR:
        set4(k,96,3,'chiseled_sandstone')
        set4(2*k,96,2,'cut_red_sandstone')
    layer(99,3,8,'cut_sandstone')
    layer(100,3,8,'red_sandstone','cut_sandstone_slab')
    set4(-2,100,2,'chiseled_sandstone')
    # 上身圆檐。黄签上段四条釉色字样，最上一条绿签贴刹下收颈，不添第四檐。
    # 旧照片三檐自下而上逐圈收小，最高一道低于覆钟刹约一段细颈。
    clear(105,117,4)
    layer(105,4,0,green,'dark_prismarine_slab')
    layer(106,3,0,green,'dark_prismarine_slab')
    layer(107,2,0,'cut_red_sandstone')
    for k in PAIR:set4(k,107,2,turn('sandstone'))
    layer(108,3,0,'cut_sandstone','cut_sandstone_slab')
    layer(109,2,0,'yellow_terracotta','cut_sandstone_slab')
    layer(109,1,4,'cut_red_sandstone')
    layer(110,2,0,'blue_terracotta')
    layer(111,1,4,'blue_terracotta')
    set4(0,111,2,turn('prismarine_brick',0,False))
    layer(112,1,4,green)
    # 图23刹身中束、上覆宝盖。环绶和覆钟以分层铜色近似，不作悬链。
    layer(113,1,4,'waxed_cut_copper','waxed_cut_copper_slab')
    layer(114,1,0,'gold_block','waxed_cut_copper')
    set4(0,113,1,'waxed_cut_copper')
    layer(115,1,4,'waxed_cut_copper','waxed_cut_copper_slab')
    b.set(x,116,z,'gold_block')
    b.set(x,117,z,'gold_block')
    set4(0,116,1,'waxed_cut_copper_slab')


def _fahui_study_bays(b):
    """样069-1。静娱书屋两卷合深十六格，后短前长。静娱书屋南扇、额背不重画。"""
    from timber import _Frame, _roof
    from voxel import B

    # 原图 Y1596、1653、1744。六格与十格共用 Z753 柱缝。南面旧额在 Z764。
    # 用屋顶构件的局部副本，东边止于光明性海西墙之前，保留塔院东北角瓦口。
    cap=B()
    for z,r in ((750,3),(758,5)):
        _roof(_Frame(cap,3818,z,'s'),76,13,2*r+1,1,'juan','gray','temple',(-6,0,6))
    for x in range(3811,3824):
        for z in range(746,765):
            if x==3811 and z>=754:
                continue
            for y in range(76,81):
                p=(x,y,z)
                if p in cap.blocks or p in b.blocks:
                    b.set(x,y,z,cap.blocks.get(p,'air'))
    # 书格、坐榻收在原隔扇以北，旧隔扇位置让给前卷。
    b.fill(3813,70,753,3822,74,755,'air')
    b.fill(3813,75,752,3823,75,756,'spruce_planks')
    for x in (3812,3818):
        b.fill(x,75,747,x,75,763,'stripped_mangrove_log[axis=z]')
        b.set(x,70,753,'polished_diorite')
        b.fill(x,71,753,x,73,753,'stripped_mangrove_log')
        b.set(x,74,753,'dark_prismarine')
    b.set(3812,70,755,'stone_bricks')
    b.fill(3812,71,755,3812,74,755,'white_terracotta')
    for z in (754,756):
        b.set(3812,74,z,'white_terracotta')
    b.fill(3812,75,753,3823,75,753,'stripped_mangrove_log[axis=x]')
    for i in PAIR:
        for n in (4,5):
            x=3818+i*n
            b.fill(x,70,753,x,71,753,'dark_oak_planks')
            b.fill(x,72,753,x,73,753,'dark_oak_fence')
        for n in range(1,6):
            b.set(3818+i*n,74,753,'mangrove_planks')
        for n in (1,3):
            b.set(3818+i*n,73,753,'dark_oak_stairs[half=top,facing='+('east' if (n==1)==(i>0) else 'west')+']')
    # 后殿与书屋相接的错阶墙脚保留。书屋两卷仍沿原门道互通。
    b.fill(3823,70,754,3823,71,754,'air')
    b.fill(3823,70,755,3823,74,755,'air')
    # 光明性海楼上西次间原案几压住北排梯首。只移此案，梯步和正殿不动。
    for x in range(3835,3840):
        for y in (81,82):
            t=b.blocks.get((x,y,758),'air')
            b.set(x,y,756,t)
            b.set(x,y,758,'air')
    b.set(3835,81,757,'dark_oak_fence')


def _fahui_study_ways(b):
    """西侧两处分格按样069-1。廊的屋架、台阶、转口和灯位为推拟。"""
    base='polished_andesite'
    red='stripped_mangrove_log'
    wall='white_terracotta'
    stone='stone_bricks'
    # 书屋西山墙旁，图上窄带从塔院东北角继续向北。取原廊外缘、内柱为两边。
    # X2250..2278，Y1596、1626、1691。对准现书屋北端及围廊，收为三格、五格。
    b.fill(3807,69,747,3810,70,754,stone)
    b.fill(3807,71,747,3810,71,754,base)
    b.fill(3807,72,747,3810,76,747,wall)
    b.fill(3807,72,747,3807,76,754,wall)
    b.fill(3810,72,747,3810,76,754,wall)
    b.fill(3807,72,747,3810,72,747,stone)
    b.fill(3807,72,747,3807,72,754,stone)
    b.fill(3810,72,747,3810,72,754,stone)
    b.fill(3811,69,747,3811,75,747,wall)
    b.fill(3811,69,763,3811,75,763,wall)
    b.fill(3807,77,747,3810,77,754,'spruce_planks')
    for x in (3807,3810):
        for z in (747,750):
            b.set(x,72,z,'polished_diorite')
            b.fill(x,73,z,x,75,z,red)
            b.set(x,76,z,'dark_prismarine')
        b.fill(x,77,747,x,77,754,'dark_oak_log[axis=z]')
    for z in (747,750):
        b.fill(3807,77,z,3810,77,z,'stripped_mangrove_log[axis=x]')
        b.fill(3808,76,z,3809,76,z,'dark_oak_log[axis=x]')
    for u,v in ((748,749),(751,754)):
        b.fill(3807,73,u,3807,73,v,'dark_oak_log[axis=z]')
        b.fill(3807,74,u,3807,75,v,'dark_oak_fence')
        b.fill(3807,76,u,3807,76,v,'dark_oak_log[axis=z]')
    b.fill(3808,74,747,3809,75,747,'dark_oak_fence')
    b.fill(3806,78,746,3811,78,754,'deepslate_tile_slab')
    b.fill(3807,78,747,3810,78,754,'deepslate_tiles')
    for x,side in ((3807,'east'),(3810,'west')):
        b.fill(x,79,747,x,79,754,'deepslate_tile_stairs[facing='+side+']')
    b.fill(3808,79,747,3809,79,754,'deepslate_tiles')
    b.fill(3808,80,748,3809,80,754,'polished_deepslate_slab')
    b.fill(3808,72,755,3809,75,755,'air')
    b.fill(3808,76,755,3809,76,755,'dark_oak_log[axis=x]')
    b.set(3808,76,752,'lantern[hanging=true]')

    # 塔院东南转角向东至正殿西山墙。图上 2278、2315、2355、2392、2419。
    # 原北檐三等跨，台基被配楼覆盖后行道一半高两格。统一至贴楼的 Y72 脚面。
    b.fill(3811,69,780,3822,70,781,stone)
    b.fill(3811,71,780,3822,71,781,base)
    b.fill(3811,72,780,3822,74,781,'air')
    b.fill(3811,75,780,3822,75,780,'stripped_mangrove_log[axis=x]')
    for x in (3811,3814,3818,3821):
        b.set(x,72,780,'polished_diorite')
        b.fill(x,73,780,x,74,780,red)
        b.set(x,75,781,'dark_oak_log[axis=z]')
    b.fill(3823,73,780,3823,74,780,red)
    b.set(3823,75,780,'stripped_mangrove_log[axis=x]')
    for x in (3812,3813,3819,3820,3822):
        b.set(x,72,780,'dark_oak_fence')
    # 北阶两边收帮，不将正殿八级、东西配楼前檐六级套用在这段。
    b.fill(3812,69,779,3822,69,779,'air')
    for j in range(3):
        z=778+j
        if j:
            b.fill(3815,69,z,3817,68+j,z,stone)
        b.fill(3815,69+j,z,3817,69+j,z,'polished_andesite_stairs[facing=south]')
        for x in (3814,3818):
            b.fill(x,69,z,x,69+j,z,'polished_diorite')
            if j<2:b.set(x,70+j,z,'polished_diorite_slab')
    # 横廊西端接塔院原廊，西配楼北墙只在最西一间留转口，保留原楼梯与北山墙柱。
    b.fill(3810,72,781,3810,74,781,'air')
    b.set(3810,75,781,'dark_oak_log[axis=z]')
    b.fill(3812,72,782,3813,74,782,'air')
    b.fill(3812,75,782,3813,75,782,'dark_oak_log[axis=x]')
    for x in (3811,3814):
        b.fill(x,72,782,x,74,782,red)
    b.set(3820,74,780,'lantern[hanging=true]')

    # 工字殿两侧夹院的隔墙上短凸朝院心，早图约占墙段三成。门洞净三格。
    for i in PAIR:
        x=3844+20*i
        for z in (769,773):
            b.set(x,69,z,'polished_diorite')
            b.fill(x,70,z,x,72,z,'dark_oak_log')
        b.fill(x,73,769,x,73,773,'stripped_mangrove_log[axis=z]')
        b.fill(x-i,68,770,x-i,68,772,'polished_diorite')


def _fahui_watch164(b):
    """样069-1西北值房、普香界北翼。早图有其房，晚图未详。"""
    # 两道山墙内缘相距约351，进深约80。保留原址、双踏和中间开口，
    # 只在既有平地内调整五间进深与面阔，不延伸西洋楼一侧的墙线。
    old=B()
    _Garden(old).house(994,474,23,9,5,style='service',roof='gable')
    for (x,y,z),block in old.blocks.items():
        if y>69 and b.get(x,y,z)==block:
            b.set(x,y,z,'air')
    _Garden(b).house(994,474,27,7,5,style='service',roof='gable')
    # 原有四桶随西山墙退入尽间，保留中间通路。
    b.set(3709,70,744,'barrel')
    # 原双踏仍在 Z738、750。新檐下到旧踏顶用整条台明收边。
    for i in PAIR:
        b.fill(3706,69,744+5*i,3734,69,744+5*i,'andesite')
        b.fill(3718,69,744+5*i,3722,69,744+5*i,'polished_andesite')
        b.fill(3718,69,744+4*i,3722,69,744+4*i,'polished_andesite')

    # 山口两短墙接冈，北翼帽瓦左右有原生成的一格深缝。
    # 不改红墙和原压顶。嵌石承接山脚，北端和两翼逐层收小。
    def toe(x,z,h):
        for j in range(1,h+1):
            if b.get(x,68+j,z) is not None:
                continue
            if j==h and b.get(x,69+j,z) is None and (x+z*3)%5<3:
                rock='grass_block'
            elif j<h-1:
                rock='stone'
            else:
                rock=('tuff','andesite','mossy_cobblestone','stone')[(x+z+j)%4]
            b.set(x,68+j,z,rock)
        if h and b.get(x,68,z)==PAVING:
            b.set(x,68,z,'stone')
    for z,row in ((778,'000011110000'),(779,'001122221100'),
                  (780,'012233332210'),(781,'112334443321'),
                  (792,'012233033220'),(793,'001122022110'),(794,'000011011000')):
        for x,h in enumerate(row,3706):
            toe(x,z,int(h))
    for z,h in enumerate((2,2,3,3,3,3,3,2,2,2),782):
        toe(3706,z,h-1)
        toe(3707,z,h)
        toe(3717,z,h-(z in (782,791)))
        if z>=787:
            for x in (3711,3713):
                toe(x,z,4 if z<=789 else 5)
        for x in range(3712,3717):
            if b.get(x,68,z)==PAVING:
                b.set(x,68,z,'stone')
    # 旧铺地下压在山根和门墙里。值路沿东坡脚回接，避开西面题额与门券。
    for z in range(778,802):
        c=3717 if z<=778 or z>=795 else 3718 if z==779 or z>=792 else 3719
        for x in range(3711,3721):
            if abs(x-c)<=1:
                b.set(x,68,z,PAVING)
            elif b.get(x,68,z)==PAVING:
                if b.get(x,69,z) is not None:
                    b.set(x,68,z,'stone')
                else:
                    b.set(x,68,z,'grass_block')


def _temples(g):
    b = g.b
    # 73 西向山门、四面延楼与塔院另按样069-1放线。
    from zones.fahui import apply as build_fahui
    build_fahui(g)
    _fahui_tower_finish(b)
    _fahui_study_bays(b)
    _fahui_study_ways(b)
    _fahui_watch164(b)
    # 72 宝相寺三进逐层抬升；殿外另做双踏道。
    g.court(1059,475,1078,495)
    g.paving((1068.5,497),(1068.5,475),r=3)
    # 仅在内院设回廊。两座大殿、山门以及北端两间短排在 baoxiang 内单独立架。
    for i in PAIR:
        g.walk((1068.5+i*8.5,489.75),(1068.5+i*8.5,484.5),
               (1068.5+i*5.25,484.5),tile='gray')
    _baoxiang_axis(g)
    _baoxiang_gate(b)
    _baoxiang_arch(b)
    _baoxiang_wings(b)
    from zones.baoxiang import apply as refine_baoxiang
    refine_baoxiang(b)
    _baoxiang_inside(b)
    g.visit('宝相寺',1068.5,488.5,71)
    # 两寺间只沿北岸铺路，不切水。
    g.paving((1033,485),(1041,481),(1059,481),r=2)


def _baoxiang_rear_range(t,i):
    """图91两端各三格。样069-1两格为早样。留靠正殿的门和原短阶。"""
    # 图91北排外端与外侧廊近齐。样069-1西列两山外线约122/379个殿宽。
    # 取总面阔十四格，原进深八格不改，西东对称。小间开扇、书案仍属拟配。
    def rect(u,y,z,v,h,c,material):
        t.box(u*i,y,z,v*i,h,c,material)
    # 旧墙与檩枋只在本屋范围重立，不改南侧出阶和夹院小门。
    rect(23,72,751,35,86,760,'air')
    rect(23,76,761,35,86,761,'air')
    rect(23,69,752,37,70,760,'stone_bricks')
    rect(23,71,751,37,71,761,'smooth_stone')
    rect(23,71,752,37,71,760,'spruce_planks')
    for u in (23,37):
        rect(u,72,753,u,72,759,'stone_bricks')
        rect(u,73,753,u,77,759,'white_terracotta')
    rect(24,72,752,36,72,752,'stone_bricks')
    rect(24,73,752,36,76,752,'white_terracotta')
    for z in (752,760):
        for u in (23,28,32,37):
            t.post(u*i,72,z,79)
        rect(23,77,z,37,77,z,'dark_prismarine')
        rect(23,78,z,37,78,z,'stripped_mangrove_log[axis=x]')
    t.roof(i*30,756,15,9,79,(-7,-2,2,7),1,'gable')
    # 门后直通。窄间中槛、梢间对扇及南檐枋。
    rect(24,76,760,27,76,760,'dark_oak_log[axis=x]')
    for u,v in ((29,31),(33,36)):
        rect(u,72,760,v,72,760,'mangrove_planks')
        rect(u,73,760,v,75,760,'white_stained_glass_pane')
        rect(u,76,760,v,76,760,'mangrove_planks')
    rect(30,73,760,30,75,760,'mangrove_fence')
    rect(33,74,760,36,74,760,'mangrove_fence')
    for u in (28,32):
        rect(u,77,753,u,77,759,'dark_oak_log[axis=z]')
    rect(29,72,753,31,74,753,'bookshelf')
    rect(33,72,754,35,72,754,'dark_oak_slab[type=top]')
    t.set(i*33,72,754,'dark_oak_stairs[facing='+('east' if i<0 else 'west')+',half=top]')
    t.set(i*35,72,754,'dark_oak_stairs[facing='+('west' if i<0 else 'east')+',half=top]')
    t.set(i*34,73,754,'lantern')
    # 配殿北门与短屋踏道间，保持横向可走，石踢脚收在原门垛内。
    rect(25,68,765,32,68,765,'polished_andesite')
    rect(28,68,762,32,68,764,'polished_andesite')


def _baoxiang_wing_front(t,i):
    """样069-1上院三开间，朝内的窄列分得进深约三成。"""
    def rect(u,y,z,v,h,c,material):
        t.box(u*i,y,z,v*i,h,c,material)
    # 两端山墙留原门，内廊由二格增至三格，柱内净两格。
    rect(26,71,769,27,78,785,'air')
    rect(24,70,769,26,70,785,'polished_andesite')
    rect(27,70,770,27,70,784,'spruce_planks')
    for z in (769,774,780,785):
        t.post(i*27,71,z,80)
        rect(24,78,z,34,78,z,'stripped_mangrove_log[axis=x]')
        rect(24,77,z,26,77,z,'dark_oak_log[axis=x]')
        t.set(i*25,76,z,'dark_oak_stairs[half=top,facing='+('east' if i<0 else 'west')+']')
    # 次间以槛窗隔出廊下，木框内的浅色窗扇只拟明暗，不主张安有玻璃。
    for z in (770,781):
        rect(27,71,z,27,71,z+3,'stone_bricks')
        rect(27,72,z,27,72,z+3,'mangrove_planks')
        rect(27,73,z,27,76,z+3,'white_stained_glass_pane')
        rect(27,75,z,27,75,z+3,'mangrove_fence')
        rect(27,77,z,27,77,z+3,'mangrove_planks')
        for a in (z,z+3):
            rect(27,73,a,27,76,a,'mangrove_planks')
    for z in (775,779):
        rect(27,71,z,27,76,z,'mangrove_planks')
    rect(27,77,775,27,77,779,'dark_oak_log[axis=z]')
    rect(27,78,769,27,78,785,'dark_prismarine')
    for z in (769,785):
        t.set(i*27,78,z,'stripped_mangrove_log[axis=x]')
    # 与北院对开的阶口不加槛。旧台明和阶梯高程不动。
    rect(28,76,769,31,76,769,'dark_oak_log[axis=x]')
    for u in (27,32):
        rect(u,71,769,u,75,769,'stripped_mangrove_log')
    for u in (28,29,30,31):
        t.set(i*u,70,768,'polished_andesite')


def _baoxiang_south_steps(t):
    """样069-1南门台与双踏道。平面取横向长度，起高和入院短阶推拟。"""
    # 中台与三间门身同宽。保留题额和檐高，撤去旧台外一格直升的窄阶。
    t.box(-18,69,825,18,72,830,'air')
    t.box(-11,69,818,11,71,830,'stone_bricks')
    t.box(-11,71,818,11,71,829,'smooth_stone')
    t.box(-11,71,830,11,71,830,'polished_diorite')
    t.box(-10,72,830,10,72,830,'quartz_slab')
    # 正面台壁通实，两端收边。每跑横跨六格，石帮沿南口落地。
    for side in PAIR:
        for offset in (5,10):
            t.box(side*offset,69,830,side*offset,71,830,'polished_diorite')
        for k in range(6):
            u=side*(16-k)
            h=69+k//2
            t.box(u,69,825,u,h,830,'stone_bricks')
            t.box(u,h,825,u,h,829,'smooth_stone' if k%2 else 'smooth_stone_slab')
            t.set(u,h,830,'polished_diorite')
            if k%2:
                t.set(u,h+1,830,'quartz_slab')
        t.box(side*11,69,830,side*11,72,830,'polished_diorite')
        t.set(side*11,73,830,'quartz_slab')
        t.box(side*17,68,825,side*18,68,831,'polished_andesite')
        t.box(side*11,69,818,side*11,71,824,'stone_bricks')
        # 两侧槛窗只取复原图的大分格，门口保留五格净宽。
        for z in (818,824):
            for j in (4,11):
                t.post(side*j,72,z,78)
            t.box(side*5,72,z,side*10,72,z,'stripped_dark_oak_log[axis=x]')
            t.box(side*5,73,z,side*10,75,z,'white_stained_glass_pane')
            for j in (6,9):
                t.box(side*j,73,z,side*j,75,z,'mangrove_fence')
            t.box(side*5,74,z,side*10,74,z,'mangrove_fence')
        t.box(side*3,72,818,side*3,74,821,'mangrove_planks')
        t.set(side*3,73,822,'polished_blackstone_button[face=wall,facing=south]')
        t.set(side*3,72,822,'air')
        t.box(side*4,69,817,side*11,71,817,'stone_bricks')
        t.box(side*4,71,817,side*11,71,817,'polished_diorite')
    for u in (-11,-4,4,11):
        t.box(u,69,818,u,71,818,'polished_diorite')
        t.box(u,69,824,u,71,824,'polished_diorite')
    # 北面借门内一格下阶，在原东西横路前落回院坪。
    t.box(-3,69,816,3,71,818,'air')
    t.edge(0,818,71,3,3,up='south')
    t.box(-2,71,819,2,71,829,'polished_andesite')


def _baoxiang_lower_passages(t):
    """两端三间配屋朝南，各有一条窄道贴外墙转向昙霏。大样与晚图分开读。"""
    for i in PAIR:
        # 069-1近阁端至外端三段递增，第四条窄带为外廊，不摊成四个房间。
        cols=tuple(sorted(i*v for v in (21,24,28,33)))
        origin=27*i
        t.box(21*i,69,799,34*i,83,807,'air')
        t.box(21*i,69,798,33*i,69,808,'polished_andesite')
        t.box(22*i,69,800,32*i,69,806,'spruce_planks')
        for j in (21,33):
            t.box(j*i,70,800,j*i,70,806,'stone_bricks')
            t.box(j*i,71,800,j*i,75,806,'white_terracotta')
            t.box(j*i,76,800,j*i,76,806,'dark_oak_log[axis=z]')
        for z in (799,805):
            for u in cols:
                t.post(u,70,z,77)
            t.box(21*i,75,z,33*i,75,z,'dark_prismarine')
            # 清档明确云窦东西槛窗玻璃。松关与背面取糊纸效果。
            for a,c in ((22,23),(29,32)):
                t.box(a*i,70,z,c*i,70,z,'stone_bricks')
                t.box(a*i,71,z,c*i,71,z,'stripped_spruce_log[axis=x]')
                pane='glass_pane' if i<0 and z==805 else 'white_stained_glass_pane'
                t.box(a*i,72,z,c*i,74,z,pane)
                if a==29:
                    t.box(31*i,72,z,31*i,74,z,'dark_oak_fence')
            if z==799:
                t.box(25*i,70,z,27*i,74,z,'white_terracotta')
                t.box(25*i,70,z,27*i,70,z,'stone_bricks')
            else:
                t.box(25*i,70,z,27*i,74,z,'air')
        # 图上另有窄带顺小方屋内缘南下。将后出入口偏向这一格，门位属推拟。
        # 旧案、几挪离通路，沿墙收放。玻璃只及云窦，原匾位不动。
        t.box(22*i,70,799,23*i,74,799,'air')
        t.box(22*i,74,799,23*i,74,799,'dark_oak_log[axis=x]')
        for c in (26,31):
            t.box((c-1)*i,70,800,(c+1)*i,70,800,'spruce_slab[type=top]')
            t.set(c*i,71,800,'flower_pot' if (c-28)*i<0 else 'lantern')
            t.box((c-1)*i,70,802,(c+1)*i,70,802,'red_carpet')
        t.box(21*i,70,808,33*i,74,808,'air')
        t.box(21*i,76,798,34*i,83,808,'air')
        t.roof(origin,803,13,9,77,tuple(u-origin for u in cols),1,'juan')
        # 乾隆五十九年清单，前游廊两座共六间。图21和图91未示南院中独立的一排。
        # 暂按两殿前檐内各三间处理，窗退二格，不外推院墙和旧匾。两端走法推拟。
        t.box(22*i,69,806,32*i,69,806,'polished_andesite')
        t.box(33*i,70,806,33*i,73,806,'air')
        t.set(33*i,74,806,'dark_oak_log[axis=z]')
        for u in cols:
            t.post(u,70,807,77)
            t.set(u,75,806,'dark_oak_log[axis=z]')
            t.set(u,74,806,'dark_oak_stairs[half=top,facing=south]')
        t.box(21*i,75,807,33*i,75,807,'dark_prismarine')
        for a,c in ((22,23),(29,32)):
            t.box(a*i,74,807,c*i,74,807,'stripped_mangrove_log[axis=x]')
            t.box(a*i,75,806,c*i,75,806,'spruce_planks')
        # 前檐明间无栏，侧面可直接转入贴墙廊。东、西窗的槛墙在内列。
        t.box(25*i,75,806,27*i,75,806,'spruce_planks')
        t.box(25*i,74,805,27*i,74,805,'dark_oak_log[axis=x]')
        t.set(25*i,73,805,'dark_oak_stairs[half=top,facing='+('west' if i>0 else 'east')+']')
        t.set(27*i,73,805,'dark_oak_stairs[half=top,facing='+('east' if i>0 else 'west')+']')

        # 山门内两侧隔墙，样069-1各有一道向小院凸出的短边。
        # 另一地盘作弧边双线，未标名与高差。只以齐地石条标相交处，不起踏垛。
        t.box(21*i,68,814,21*i,68,816,'polished_diorite')
        for z in (813,817):
            t.set(21*i,68,z,'smooth_stone')
        # 恢复两匾原底板与挑头，旧额、旧挂点不动。
        t.box(25*i,74,807,27*i,74,807,'blue_terracotta')
        t.box(24*i,75,807,28*i,75,807,'dark_prismarine')
        for u in (24,28):
            t.set(i*u,74,808,'chiseled_sandstone')
            t.set(i*u,75,808,'dark_prismarine')
        for u in (25,27):
            t.set(i*u,75,808,'air')
        # 横廊与配屋之间的小方屋保留原口。补窄廊折角的一格落差和檐下断缝。
        t.box(21*i,69,796,24*i,69,798,'stone_bricks')
        t.box(21*i,74,796,24*i,74,797,'dark_oak_log[axis=z]')
        t.box(21*i,75,796,24*i,75,797,'deepslate_tiles')
        t.set(24*i,70,797,'polished_diorite')
        t.box(24*i,71,797,24*i,73,797,WOOD)
        t.set(24*i,74,797,'dark_prismarine')
        # 图21沿外垣转北的一列，北段画四格。依台前外廊与横廊交会处收头。
        t.box(32*i,69,786,36*i,69,798,'stone_bricks')
        t.box(32*i,70,786,36*i,73,798,'air')
        # 与横廊共用 Z788 柱，转角不重立。最南道梁落在配屋的山柱上。
        t.box(32*i,74,786,36*i,74,798,'dark_oak_log[axis=z]')
        for z in (791,794,796):
            for u in (32,36):
                t.set(i*u,70,z,'smooth_stone')
                t.box(i*u,71,z,i*u,73,z,WOOD)
                t.set(i*u,74,z,'dark_prismarine')
            t.box(32*i,74,z,36*i,74,z,'dark_oak_log[axis=x]')
        # 靠屋山折入较窄的一段，两列净行，南端踏步接回配屋前檐。
        t.box(34*i,69,798,36*i,69,807,'stone_bricks')
        t.box(34*i,70,798,36*i,74,807,'air')
        for z in (799,803,807):
            t.set(36*i,70,z,'smooth_stone')
            t.box(36*i,71,z,36*i,73,z,WOOD)
        t.box(34*i,74,798,36*i,74,807,'dark_oak_log[axis=z]')
        t.box(34*i,75,798,37*i,75,807,'deepslate_tiles')
        for z in (799,803,807):
            t.box(34*i,74,z,36*i,74,z,'dark_prismarine')
        t.box(33*i,74,799,36*i,74,799,'dark_oak_log[axis=x]')
        t.box(34*i,69,808,36*i,69,808,'stone_brick_stairs[facing=north]')
        t.box(34*i,68,809,36*i,68,811,'polished_andesite')
        t.box(26*i,68,810,36*i,68,811,'polished_andesite')
        # 昙霏阁前横廊。图21每侧七格，前列照格，背列至上院配殿南山收头。
        # u=17..19 是月台两侧踏步，u=22 是合翠、平远串廊入口。
        t.box(14*i,70,784,14*i,74,788,'air')
        # 东侧旧横廊外灯与柱偏里一格。两边统一落在新轴，不碰背后配殿开口。
        if i>0:
            t.box(27,70,788,27,73,788,'air')
            t.box(27,73,786,27,74,787,'air')
            t.set(28,73,786,'lantern[hanging=true]')
            t.set(28,73,787,'dark_oak_stairs[facing=south,half=top]')
        t.box(25*i,70,786,26*i,70,786,'stone_brick_stairs[facing=north]')
        for u in (12,16,21,25,28,32,36):
            for z in ((784,788) if u<=21 else (788,)):
                t.set(u*i,70,z,'smooth_stone')
                t.box(u*i,71,z,u*i,72,z,WOOD)
                t.set(u*i,73,z,'dark_prismarine')
            t.box(i*u,74,785 if u>=25 else 784,i*u,74,788,'dark_oak_log[axis=z]')
        for z in (784,788):
            t.box(i*8,74,z,i*(22 if z==784 else 36),74,z,'dark_oak_log[axis=x]')
        t.set(12*i,73,786,'lantern[hanging=true]')
        # 隔墙接到阁台边。侧门保留原三格净宽，收起二格残坎上方的缺口。
        t.box(20*i,72,810,20*i,72,811,'white_terracotta')
        t.box(20*i,73,810,20*i,73,811,'stone_bricks')
        t.box(20*i,74,810,20*i,74,811,'deepslate_tile_slab')
        for z in (813,817):
            t.set(i*20,69,z,'polished_diorite')
            t.box(i*20,70,z,i*20,72,z,'dark_oak_log')


def _tanfei_axis_frame(t):
    """样069-1，阁的内分线直对北阶两缘。按中宽旁窄立柱，保留原额与洞内四象。"""
    # 图21，X1831、1852、1899、1920。敞厅所居层位沿用卷四页53的解释。
    # 原底架中间两柱脚被通栏截去。对准门洞侧壁和梯帮，贯通柱脚至柱头。
    for i in PAIR:
        for z in (783,789):
            t.box(2*i,77,z,2*i,80,z,'air')
            t.post(3*i,76,z,82)
            t.set(3*i,80,z,'dark_prismarine')
            t.set(3*i,81,z,'stripped_mangrove_log[axis=x]')
            t.set(2*i,80,z,'dark_oak_stairs[half=top,facing='+('east' if i>0 else 'west')+']')
            t.set(4*i,80,z,'dark_oak_stairs[half=top,facing='+('west' if i>0 else 'east')+']')
            # 门头抱枋接短跨，北面每旁两格落步，上口不设槛。
            t.set(5*i,80,z,'stripped_mangrove_log[axis=x]')
        t.box(3*i,81,784,3*i,81,788,'stripped_mangrove_log[axis=z]')
        # 原月台升五格。两窄边依图收成石帮，净宽与券洞同为五格。
        # 不把图上的横画逐道当作一级，也不用红线大殿的双列梯。
        for j in range(5):
            z=778+j
            t.set(3*i,73-j,z,'polished_diorite')
            t.set(3*i,74-j,z,'polished_diorite_slab')


def _baoxiang_side_returns(t):
    """合翠、平远内边与小院纵向夹廊相接。样069-1图21及《圆明园的故事》页184。"""
    for i in PAIR:
        # 廊口以离轴22格为通道。旧横廊清空时误吃北角内柱与门垛，复与南角相对。
        u=21*i
        t.post(u,70,789,77)
        t.box(u,70,790,u,74,790,'mangrove_planks')
        for a in (21,25):
            t.box(a*i,74,789,a*i,74,795,'dark_oak_log[axis=z]')
            t.box(a*i,75,789,a*i,75,795,'dark_prismarine')
            # 两开口内收楣板和余塞。匾架在内门楣上，外檐不添字。
            for v in (790,794):
                t.set(i*a,70,v,'smooth_stone')
                t.box(i*a,71,v,i*a,73,v,'mangrove_planks')
                t.set(i*a,74,v,'stripped_mangrove_log[axis=z]')
            t.set(i*a,73,791,'dark_oak_stairs[half=top,facing=north]')
            t.set(i*a,73,793,'dark_oak_stairs[half=top,facing=south]')
        t.box(u,74,791,u,74,793,'dark_prismarine')
        # 方屋的外半间止于两侧小院，以短槛收边。沿纵廊的一半从横廊通到配屋。
        for z in (789,795):
            t.set(i*24,70,z,'mangrove_fence')
            t.set(i*24,71,z,'dark_oak_slab[type=top]')
            t.set(i*23,74,z,'stripped_mangrove_log[axis=x]')
            t.set(i*22,74,z,'dark_oak_log[axis=x]')
            t.set(i*23,73,z,'dark_oak_stairs[half=top,facing='+('east' if i>0 else 'west')+']')


def _chengguang_screen(t):
    """页184阁南四椭圆记号，北边五格的短线标在檐内。西、东梯道、主明间贯通。"""
    column='stripped_mangrove_log'
    head='dark_prismarine'
    xbeam='dark_oak_log[axis=x]'
    red='mangrove_planks'
    # 楼后栏槛沿檐，内移三格为隔扇。台沿长槛与框扇分开，不照楼前洞口再画一组。
    for sign in PAIR:
        for a in (4,12,19):
            u=sign*a
            t.post(u,72,797,79)
            t.set(u,77,797,head)
            t.box(u,77,798,u,77,799,'dark_oak_log[axis=z]')
            t.set(u,76,798,'dark_oak_stairs[half=top,facing=north]')
        t.post(19*sign,79,797,86,True)
        for a in (5,13):
            k=11 if a==5 else 18
            t.box(a*sign,72,797,k*sign,76,797,'air')
            # 单层栏杆直接就台，保留防坠，不在视高另垒实槛。
            t.box(a*sign,72,797,k*sign,72,797,'mangrove_fence')
            t.box(a*sign,77,797,k*sign,77,797,head)
            for v in (a,k):
                t.set(sign*v,76,797,'dark_oak_stairs[half=top,facing='+('west' if (v==a)==(sign>0) else 'east')+']')
        # 两木凳原在假定的窗下，现让出两格檐步。不把梢间楼梯拆作楼外游廊。
        t.box(7*sign,72,799,9*sign,72,799,'air')
        for u in range(5,19):
            if u==12:continue
            a=u*sign
            t.set(a,72,800,'stone_bricks')
            t.set(a,73,800,xbeam)
            t.box(a,74,800,a,75,800,'white_stained_glass_pane')
            t.set(a,76,800,head)
            if u in (6,8,10,14,16,18):
                t.box(a,74,800,a,75,800,red if u in (8,16) else 'mangrove_fence')
        t.box(13*sign,72,800,13*sign,76,800,red)
        t.box(sign*13,77,800,sign*14,77,800,xbeam)
        t.set(18*sign,77,800,xbeam)
        # 明间两侧收住折扇，中央五格通行，北阶两边均可入廊。
        t.box(3*sign,72,800,3*sign,75,800,red)
        t.set(3*sign,74,800,'stripped_dark_oak_log')
        t.set(3*sign,75,800,'mangrove_fence')
        t.set(2*sign,75,800,'dark_oak_stairs[half=top,facing='+('east' if sign>0 else 'west')+']')
        # 南檐四处从图上约占本间四成，各留三格。洞口形状及墙厚不能由平面断定。
        for c in (8,15):
            v=c*sign
            for j in range(-2,3):
                a=v+j
                t.box(a,72,809,a,76,809,'white_terracotta')
                t.box(a,72,809,a,73,809,'stone_bricks')
                t.set(a,76,809,'polished_andesite')
                t.set(a,75,809,'polished_andesite' if abs(j)==2 else 'air')
                t.set(a,74,809,'polished_andesite' if abs(j)==2 else 'air')
                if abs(j)==1:
                    t.set(a,75,809,'stone_brick_stairs[half=top,facing='+('west' if j<0 else 'east')+']')
        # 楼上以既有内柱作屏端，通口在北。屏扇仅分出供座背后的转身处。
        a=4*sign
        t.set(a,79,805,xbeam)
        t.box(a,80,805,a,82,805,'warped_fence')
        t.box(a,83,804,a,83,805,'dark_oak_log[axis=z]')
        t.set(a,83,803,'dark_oak_stairs[half=top,facing=south]')
        # 楼梯隔扇的两束竖棂依梢间屏隔收头，顶部不越梯段。
        for c in (801,807):
            t.box(13*sign,79,c,13*sign,83,c,'stripped_dark_oak_log')
        for c in (803,805):
            t.box(13*sign,80,c,13*sign,82,c,'warped_fence')
        t.box(13*sign,83,802,13*sign,83,806,'dark_oak_log[axis=z]')
        for z in (797,809):
            # 图18、22一间两扇，上下分截。端间原窗心偏一格，六格中间将双框并置。
            for u in (15,16):
                t.box(u*sign,80,z,u*sign,81,z,'warped_fence')
                t.set(u*sign,83,z,'warped_fence')
            for u in (14,17):
                t.box(u*sign,80,z,u*sign,81,z,'white_stained_glass_pane')
                t.set(u*sign,83,z,'white_stained_glass_pane')
    t.box(-3,76,800,3,76,800,xbeam)
    for a in (-2,0,2):
        t.set(a,76,800,head)


def _yuanjing_front(t):
    """现大圆镜抱厦前步，样069-1内横线与另一张样式雷地盘上的门扇短画相应。"""
    beam='dark_oak_log[axis=x]'
    post='stripped_mangrove_log'
    trim='dark_prismarine'
    for i in PAIR:
        # 檐柱、外额、匾板均留原地。门窗移至内分线，南边露出两格净檐步。
        t.box(5*i,74,773,12*i,80,773,'air')
        t.box(3*i,74,773,3*i,79,773,'air')
        t.box(5*i,81,773,12*i,81,773,beam)
        for a in (5,12):
            face='west' if (a==5)==(i>0) else 'east'
            t.set(a*i,80,773,'dark_oak_stairs[facing='+face+',half=top]')
        # 旧抱厦两盏灯让到廊心，未另添供器。四分格取大势，不认定原扇样。
        t.box(i*8,81,770,i*8,82,770,'air')
        t.light(8*i,83,772)
        t.box(4*i,74,770,4*i,81,770,post)
        t.set(4*i,74,770,'polished_diorite')
        t.box(5*i,74,770,12*i,74,770,'stone_bricks')
        t.box(5*i,75,770,12*i,75,770,beam)
        t.box(5*i,76,770,12*i,79,770,'white_stained_glass_pane')
        for v in (6,8,10,12):
            t.box(i*v,76,770,i*v,79,770,'mangrove_fence' if v in (6,10) else 'mangrove_planks')
        t.box(i*5,78,770,i*12,78,770,'mangrove_fence')
        t.box(i*5,80,770,i*12,80,770,trim)
        t.box(i*3,74,770,i*3,79,770,'mangrove_planks')
        t.set(i*3,77,770,'chiseled_sandstone')
        t.set(i*2,79,770,'dark_oak_stairs[half=top,facing='+('east' if i>0 else 'west')+']')
        t.box(i*4,80,771,i*4,80,772,'dark_oak_log[axis=z]')
    t.box(-3,80,770,3,80,770,beam)
    t.box(-12,81,770,12,81,770,beam)
    for u in (-4,4):
        t.set(u,81,770,trim)
    # 后墙五组齐柱线。原图未具器名，沿用现有两层小龛，只分边框，不另添造像。
    for u in (-13,-4,4,13):
        t.box(u,74,751,u,83,751,'stripped_dark_oak_log')
        t.set(u,74,751,'polished_andesite')
        t.set(u,83,751,trim)
    for a,b in ((-20,-14),(-12,-5),(-3,3),(5,12),(14,20)):
        t.box(a,74,751,b,74,751,beam)
        t.box(a,83,751,b,83,751,beam)
        for v in (a,b):
            t.set(v,83,751,trim)


def _baoxiang_wall_ends(t):
    """图91院界，样069-1对照。墙头借现有柱线收口，檐高、砌法和转角退进推拟。"""
    for i in PAIR:
        # 山门台两端横向登阶，靠墙一列的末级原仅净高1.5格。
        # 只把贴门三格墙帽随阶抬起，门柱、墙线、石阶和正面封墙均沿旧位。
        for u in (12,13,14):
            x=u*i
            t.set(x,73,824,'red_terracotta')
            t.set(x,74,824,'deepslate_tiles')
            t.set(x,75,824,'polished_deepslate_slab')
            for z,face in ((823,'south'),(825,'north')):
                t.set(x,73,z,'deepslate_tiles' if u==14 else 'air')
                t.set(x,74,z,'deepslate_tile_stairs[facing='+face+']')

        # 澄光阁与南列房在隔墙北端交会。台面上仅接到两边角柱，不改夹门。
        t.box(20*i,72,807,20*i,72,809,'white_terracotta')
        t.box(20*i,73,807,20*i,73,809,'stone_bricks')
        t.box(20*i,74,807,20*i,74,809,'deepslate_tile_slab')

        # 后排依图91作三间，原两间的院墙仍顶在新窗正前。自墙端外折两格落角柱。
        # 让出窗下，保留原内外两个短口与北屋踏步。靠月台的内口后仍是台基。
        t.box(35*i,72,761,35*i,74,761,'air')
        t.box(36*i,69,761,37*i,70,761,'stone_bricks')
        t.box(36*i,69,762,37*i,69,762,'stone_bricks')
        t.box(36*i,70,762,37*i,73,762,'white_terracotta')
        t.box(36*i,74,762,37*i,74,762,'deepslate_tile_slab')
        for u in (23,37):
            t.box(i*u,72,761,i*u,73,761,'white_terracotta')
            t.set(i*u,74,761,'deepslate_tile_slab')

        # 配殿北山角与两短垣原只对角相邻。顺台边接柱，中央北门不收窄。
        for u in (24,34):
            t.box(i*u,71,768,i*u,73,768,'white_terracotta')
            t.set(i*u,74,768,'deepslate_tile_slab')
        # 南山外角接横廊尽端，原梁下留一格直抵廊沿，高差一格。留横廊净道在 Z786、787。
        t.box(36*i,69,785,36*i,70,785,'stone_bricks')
        t.box(35*i,71,785,36*i,73,785,'white_terracotta')
        t.box(35*i,74,785,36*i,74,785,'dark_oak_log[axis=x]')


def _yuanjing_fittings(t):
    """宝相寺后院。图91定后排范围，卷152页182、570页127定五对塔，台座、出檐与木作拟。"""
    for sign in PAIR:
        # 后排三间。石沿下旧基座只到房身，前后各悬出一格、下空两格。
        # 北沿全长落脚。南沿接踏跺两帮，中间三列在原阶台之内，不重铺阶面。
        for z,face in ((751,'south'),(761,'north')):
            for a in range(23,38):
                if z==761 and (a==23 or 25<=a<=27 or a>=35):
                    continue
                u=sign*a
                t.set(u,69,z,'stone_bricks')
                t.set(u,70,z,'stone_brick_stairs[half=top,facing='+face+']')
        # 样069-1外短记对着夹院内壁。以既有门口为准，内侧凹口不穿月台。
        for z in (763,766):
            u=sign*35
            t.set(u,69,z,'smooth_stone')
            t.box(u,70,z,u,71,z,'stripped_dark_oak_log')
            t.set(u,73,z,'dark_prismarine')
        # 短屋檐下平枋与窗额收在柱侧，靠正殿一间仍可进出。
        for a in (29,30,31,33,34,35,36):
            t.set(sign*a,76,760,'dark_oak_log[axis=x]')

        # 已有塔各自独立。先收合座下的两条半格横缝，下檐南北各托半级，东西留暗边。
        # 扫金取浅色檐边衬木胎。层数、形式皆沿旧拟，不照六品佛楼配塔。
        for a,z in ((18,753),(15,755),(18,758),(15,761),(18,763)):
            u=sign*a
            for k in PAIR:
                t.set(u,74,z+k,'spruce_planks')
                face='south' if k<0 else 'north'
                t.set(u,77,z+k,'sandstone_stairs[half=top,facing='+face+']')
                t.set(u+k,81,z,'cut_sandstone_slab')
                t.set(u,81,z+k,'cut_sandstone_slab')
            t.set(u,77,z,'gold_block')
            t.set(u,81,z,'gold_block')

    # 卷5页158三骑。仅把原象鼻转角换成朝北的下半阶，接原鼻端和上段。
    # 不改三尊体量和次序，Z759人行线上的鼻尖仍在原处。
    t.set(8,76,758,'polished_diorite_stairs[facing=north]')


def _baoxiang_inside(b):
    """澄光阁与现大圆镜。用图上进深分界定楣枋，木作细节推拟。"""
    from zones.baoxiang import Frame
    t=Frame(b)
    _baoxiang_south_steps(t)
    _baoxiang_lower_passages(t)
    for i in PAIR:
        _baoxiang_rear_range(t,i)
        _baoxiang_wing_front(t,i)

    # 图21澄光阁北边通长窄带，进深约三格。层位不详，沿旧柱线收齐上下两层。
    # 两侧楼梯和精舍北通道均从楣下经过，楼上保留五间横通。
    for y in (77,84):
        t.box(-12,y,800,12,y,800,'dark_oak_log[axis=x]')
        for u in (-12,-4,4,12):
            t.set(u,y,800,'dark_prismarine')
            for i in PAIR:
                if abs(u+i)<12:
                    t.set(u+i,y-1,800,'dark_oak_stairs[half=top,facing='+('east' if i<0 else 'west')+']')
        for u in (-12,-4,4,12):
            t.box(u,y,801,u,y,805,'dark_oak_log[axis=z]')
        t.box(-12,y,806,12,y,806,'dark_oak_log[axis=x]')
    # 卷四图18、22所示上窗横分两截，青框红柱。书案位置不作新断。
    # 内侧短额、束腰与上下窗格只取大分格，不将修缮档的云窦玻璃牵到精舍。
    for z in (797,809):
        for u,v in ((-18,-13),(-11,-5),(-3,3),(5,11),(13,18)):
            t.box(u,82,z,v,82,z,'dark_prismarine')
            for a in (u,v):
                t.box(a,80,z,a,81,z,'warped_fence')
                t.set(a,83,z,'warped_fence')
        t.box(-18,84,z,18,84,z,'warped_planks')
        for u in (-12,-4,4,12):
            t.set(u,84,z,'dark_prismarine')
    # 正殿图上南北各约一小步架。依既有两列内柱和天花下纵梁，补明间四根。
    # 图中内分线不等于逐根柱标，柱身、柱头和抱厦内檐横枋是结构转译。
    for z in (753,763):
        for i in PAIR:
            u=4*i
            t.post(u,74,z,86)
            t.set(u,85,z,'stripped_mangrove_log[axis=z]')
            for d in PAIR:
                t.set(u+d,83,z,'dark_oak_stairs[half=top,facing='+('east' if d<0 else 'west')+']')
        if z==763:
            t.box(-13,84,z,13,84,z,'stripped_mangrove_log[axis=x]')
            for u in (-13,-4,4,13):
                t.set(u,84,z,'dark_prismarine')
    # 抱厦后界接明间，枋下净高不压望向大士的视线。
    for i in PAIR:
        t.box(4*i,82,767,4*i,82,772,'dark_oak_log[axis=z]')
        t.set(4*i,81,767,'dark_oak_stairs[half=top,facing=north]')
        t.set(4*i,81,772,'dark_oak_stairs[half=top,facing=south]')
    _tanfei_axis_frame(t)
    _baoxiang_side_returns(t)
    _chengguang_screen(t)
    _yuanjing_front(t)
    _baoxiang_wall_ends(t)
    _yuanjing_fittings(t)


def _north_side_rooms(b):
    """图91两处无题院落。样071-1只校西院，不沿早图恢复有题大院。"""
    post = 'stripped_spruce_log'
    beam = 'dark_oak_log[axis=x]'
    board = 'spruce_planks'
    pane = 'white_stained_glass_pane'
    light = 'lantern[hanging=true]'

    def screen(x,front,n):
        # 展43西端两附院南口。短笔在南墙上，内侧长横从西边折出，东端未见回墙。
        # 取三格进深。横笔以枋代实墙，保留既有过人线，柱高、披瓦及东侧开面推拟。
        lo,hi,z=x-n,x+n,front-3
        b.fill(lo+1,69,z,hi,72,front-1,'air')
        b.fill(lo,69,z+1,lo,72,front-1,'air')
        b.fill(lo+1,69,front,hi-1,72,front,'air')
        for u in (lo,hi):
            b.set(u,68,front,STONE)
            b.set(u,69,front,'andesite')
            b.fill(u,70,front,u,72,front,post)
            b.fill(u,73,z,u,73,front,'dark_oak_log[axis=z]')
            b.set(u,72,front-1,'spruce_stairs[half=top,facing=south]')
        b.set(hi,72,z,'spruce_stairs[half=top,facing=north]')
        b.set(lo,68,z,STONE)
        b.set(lo,69,z,'andesite')
        b.fill(lo,70,z,lo,72,z,post)
        # 东院借小披山墙抵门，西院的短折在 _north_side_entries179 收口。
        if n==3:
            for a in (z+1,z+2):
                b.set(lo,69,a,STONE)
                b.fill(lo,70,a,lo,72,a,'white_terracotta')
        b.fill(lo+1,68,z,hi-1,68,front,STONE)
        b.fill(hi,68,z,hi+1,68,front-1,'andesite')
        for a in (z,front):
            b.fill(lo-1,73,a,hi+1,73,a,beam)
            for u,side in ((lo+1,'west'),(hi-1,'east')):
                b.set(u,72,a,'spruce_stairs[half=top,facing='+side+']')
        # 外侧门柱与里侧横枋各承一檐。门东收木挑，不立堵住出路的第二根内柱。
        for a,side in ((z,'south'),(front,'north')):
            b.fill(lo-1,74,a,hi+1,74,a,f'deepslate_tile_stairs[facing={side}]')
        b.fill(lo-1,74,z+1,hi+1,74,z+2,'deepslate_tiles')
        b.fill(lo-1,75,z+1,hi+1,75,z+1,'polished_deepslate_slab')
        b.fill(lo,73,z+1,hi,73,z+1,beam)

    def row(x,z,w,bays,path_end):
        if bays==9:
            _north_nine_bays(b)
        else:
            hall(b,x,69,z,w,9,bays=bays,style='service',roof='gable',base=1,interior=False)
        m=2  # 两排屋明间两边柱心均距轴三格，檐内旧灯随穿梁。
        if bays==3:
            # 西北屋循后垣，明间留槛窗。东排房仍通原有南北步线。
            b.fill(x-m,69,z-6,x+m,69,z-6,'air')
            b.fill(x-m,70,z-4,x+m,70,z-4,STONE)
            b.fill(x-m,71,z-4,x+m,72,z-4,pane)
            for a in (x-m,x,x+m):
                b.fill(a,71,z-4,a,72,z-4,board)
            for a in (x-m,x+m):
                b.fill(a,70,z+4,a,72,z+4,board)
        # 南北两列槛墙各一格，格心两格高，留住原窗中挺。
        for c in (z-4,z+4):
            for a in range(x-w//2+1,x+w//2):
                if b.get(a,71,c)==pane:
                    b.set(a,72,c,pane)
        b.fill(x-1,68,z+7,x+1,68,path_end,PAVING)
        for a in (x-m-1,x+m+1):
            b.set(a,73,z+1,light)

    # 西院北屋三间偏东，西屋两间贴南垣。西北角留空，不让两山相接。
    row(4380,759,19,3,775)
    hall(b,4362,69,771,11,7,bays=1,facing='e',style='service',
         roof='gable',base=1,interior=False)
    # 公共正中门会吞掉偶数开间的中缝，另立中梁及前后柱，北开门南设窗。
    b.fill(4357,69,768,4357,69,774,'air')
    b.fill(4359,70,767,4359,70,775,STONE)
    b.fill(4359,71,767,4359,72,775,'white_terracotta')
    b.fill(4359,74,771,4365,74,771,beam)
    for a in (4359,4365):
        b.set(a,70,771,'andesite')
        b.fill(a,71,771,a,72,771,post)
    for a,side in ((4358,'east'),(4366,'west')):
        b.set(a,74,771,board)
        b.set(a,73,771,f'dark_oak_stairs[facing={side},half=top]')
        for offset,face in ((-1,'south'),(1,'north')):
            b.set(a,74,771+offset,f'dark_oak_stairs[facing={face},half=top]')
    b.fill(4365,70,767,4365,72,770,board)
    b.fill(4365,70,768,4365,72,769,'air')
    b.fill(4365,70,772,4365,70,775,STONE)
    b.fill(4365,71,772,4365,72,775,pane)
    b.fill(4367,69,770,4367,69,774,'andesite')
    b.set(4363,73,771,light)
    for x,z,X,Z in ((4359,755,4370,755),(4359,755,4359,765),(4389,764,4389,777),
                    (4359,777,4378,777),(4382,777,4389,777)):
        wall(b,x,69,z,X,Z)
    screen(4380,777,2)
    # 原有横径在西厢前中断。沿墙根接土径绕至南门，不另穿墙。
    for a,c,X,Z in ((4355,769,4356,779),(4357,778,4390,779),(4391,769,4392,779)):
        for x in range(a,X+1):
            for z in range(c,Z+1):
                if not b.get(x,68,z):
                    b.set(x,68,z,'gravel' if (x+z*3)%5<2 else 'coarse_dirt')
                    b.set(x,69,z,'air')
    b.fill(4379,68,776,4381,68,778,STONE)

    # 东排房十道界线。南院门与中间对齐，院口以南保留横过的岸路。
    row(4592,748,55,9,763)
    for a in (4565,4622):
        # 东墙收在贴山小格外缘，保留九间房原有两山。
        wall(b,a,69,753 if a==4565 else 749,a,766)
        wall(b,a,69,766,4592+(3 if a>4592 else -3),766)
    screen(4592,766,3)
    # 门槛下的条石平接院径，外铺三格宽至现有横径北沿，止于横径前。
    b.fill(4591,68,764,4593,68,766,STONE)
    b.fill(4591,68,767,4593,68,769,PAVING)
    # 内檐、分扇无详图。两翼各留一处朝院开口和过人空档，不指认旧堂用途。
    for i in PAIR:
        a=4592+18*i
        b.fill(a-2,70,752,a+2,72,752,board)
        b.fill(a-1,70,752,a+1,72,752,'air')
        b.fill(a-1,69,754,a+1,69,754,'stone_brick_stairs[facing=north]')
        b.set(4592+15*i,73,749,light)

    # 西厢的南山贴院墙。墙披原将山面和东侧挑头都截成了半块瓦。
    # 用本屋北山同一排的砌体、木枋及东挑头收至梁底。墙身留在南面。
    for x in range(4359,4367):
        b.set(x,73,776,b.get(x,73,766))
    # 两处墙头接檐，到转角处用整瓦，上紧靠出檐，下接原墙脊。
    for x,z in ((4389,764),(4565,753)):
        b.set(x,74,z,'deepslate_tiles')

    # 西院有封实的东垣。横径留给西厢北间，在向北屋转弯处收住，不直指墙外。
    for x in range(4382,4389):
        for z in range(766,771):
            b.set(x,68,z,'andesite' if x==4382 else 'grass_block')
    # 东院南门外的现有横径到门前断成两截，沿原地面收口，不改坡脚。
    # studyE 岸路在门两旁分别止于 X4586 和 4598。只接四格露草，不改脚高。
    for x in range(4587,4598):
        b.set(x,68,770,PAVING if 4591<=x<=4593 else 'andesite')


    _north_court_returns(b)
    _north_bank_thresholds(b)
    _north_side_entries179(b)
    _north_gate_stops187(b)


def _north_gate_stops187(b):
    """两院南墙的小门记与门内长折分读。沿原柱网收门口，不占冈口与院内东转口。"""
    for x,z,n in ((4380,777,2),(4592,766,3)):
        # 小框比内横笔短。柱里立窄边，下落半高枕石。保留三、五列过身空间。
        for sign,face in ((-1,'east'),(1,'west')):
            a=x+sign*(n-1)
            b.set(a,69,z,'smooth_stone_slab')
            b.fill(a,70,z,a,71,z,'spruce_trapdoor[open=true,facing='+face+']')
        # 门后一道横木与原两条进深枋相交。东侧挑头不添落地柱。
        b.fill(x-n+1,73,z-1,x+n-1,73,z-1,'dark_oak_log[axis=x]')
    # 墙披低于门罩半格，接缝起坡贴梁。东院门西一格贴着小披前枋，余下三格在墙帽上。
    for x,z,f in ((4377,776,'east'),(4383,776,'west'),(4588,763,'east'),(4596,765,'west')):
        b.set(x,73,z,'deepslate_tile_stairs[facing='+f+']')


def _north_side_entries179(b):
    """展43两小院各守南界。西院门内短折与两处附山窄口，出檐、槛肩和阶石按旧基推拟。"""
    # 西院南口：自西门柱折入，到内枋转东。止在门西，不向冈口续墙。
    b.fill(4378,68,775,4378,69,776,STONE)
    b.fill(4378,70,775,4378,71,776,'white_terracotta')
    b.set(4378,72,775,'dark_oak_log[axis=z]')
    # 西厢北山短披朝东。原台明在口内缺一格，接回台边，从东端下一级。
    b.set(4363,69,765,'andesite')
    b.fill(4364,68,764,4368,68,765,'andesite')
    b.set(4366,69,765,'stone_brick_stairs[facing=west]')
    # 排房东山短披向南。夹巷东侧低行，西侧沿台明从两端上下，保留原台宽。
    b.fill(4621,68,749,4621,68,755,'andesite')
    b.fill(4620,68,749,4620,68,753,STONE)
    b.fill(4620,68,754,4620,68,755,'andesite')
    b.set(4620,69,749,'stone_brick_stairs[facing=south]')
    b.set(4620,69,753,'stone_brick_stairs[facing=north]')


def _north_bank_thresholds(b):
    """展43九间东分院短折。只补门东眉与两侧接地，东南石径沿冻结岸路补缝。"""
    # 分院墙接第六间东柱。原瓦带距主檐下缘一格，两列透天。
    b.fill(4601,74,754,4601,74,755,'deepslate_tiles')
    b.fill(4602,72,757,4602,72,760,'stripped_spruce_log[axis=z]')
    b.fill(4602,73,757,4602,73,760,'deepslate_tile_stairs[facing=west]')
    for z in (757,760):
        b.set(4601,72,z,'dark_oak_log[axis=x]')
    # 西厢院东南披与内枋间的转步。
    b.fill(4384,68,773,4386,68,773,'andesite')
    b.fill(4384,68,774,4384,68,776,'andesite')
    # 门东两格通向东三间，绕开前院原有的一格土坡。只换等高干地表皮。
    b.fill(4596,68,759,4596,68,762,'andesite')
    b.fill(4600,68,758,4603,68,759,'andesite')
    b.fill(4594,68,758,4599,68,758,'andesite')
    b.fill(4604,68,758,4610,68,758,'andesite')
    b.fill(4610,68,755,4610,68,757,'andesite')
    b.set(4609,69,758,'air')  # 冻结稿这块土面有草，换石后不让草穿石。
    for x in (4585,4586,4598,4599):
        b.set(x,68,770,'andesite')
    b.fill(4621,68,768,4624,68,768,'andesite')
    # 西院从出山旧石路到门前横径，冈口从横路到原有土径。沿用两端石色，不描旧院基。
    for z in range(780,785):
        x=4380 if z<782 else 4379
        b.set(x,68,z,'gravel' if z<782 else 'andesite')
        b.set(x+1,68,z,'coarse_dirt' if z<783 else 'stone')
    for z in (779,780):
        b.set(4459,68,z,'gravel')
        b.set(4460,68,z,'andesite')
        b.set(4461,68,z,'coarse_dirt')


def _north_court_returns(b):
    """展43西半幅。两附院的小方格依墙收成低披。分院线在东排第六间东柱下。"""
    # 北排房前的细分界。保护原柱及挑头。短墨痕处仅留过身口，不立门楼。
    x=4601
    for z in range(753,766):
        if z in (758,759):
            b.set(x,68,z,'andesite')
        else:
            b.set(x,69,z,STONE)
            b.fill(x,70,z,x,72,z,'white_terracotta')
        if z>753:
            b.set(x,73,z,'deepslate_tiles')
            if z>755:
                b.set(x,74,z,'deepslate_tile_slab')
    for z in (757,760):
        b.fill(x,70,z,x,72,z,'stripped_spruce_log')
    b.fill(x,72,757,x,72,760,'dark_oak_log[axis=z]')

    def lean(a,c,end,face):
        # 贴后墙向院落水。方格的开面、柱式和单坡瓦面均为推拟。
        back=c+3
        for i in range(a,end+1):
            for d in range(3):
                z=c+d
                b.set(i,68,z,'andesite' if not d else STONE)
                # 两山借原墙或小格本身的收边。北面敞口，梁下保留三格。
                if i in (a,end):
                    b.set(i,69,z,STONE)
                    b.fill(i,70,z,i,71,z,'white_terracotta' if d else 'stripped_spruce_log')
                b.set(i,72,z,'spruce_planks' if d else 'dark_oak_log[axis=x]')
                b.set(i,73,z,'deepslate_tile_slab' if d==0 else 'deepslate_tiles')
                if d==2:
                    b.set(i,74,z,'deepslate_tile_slab')
            if face=='east':
                b.set(i,69,c,STONE)
                b.fill(i,70,c,i,71,c,'white_terracotta')
            if face!='east':
                b.set(i,72,c-1,'deepslate_tile_stairs[facing=south]')
        if face=='east':
            b.fill(end+1,72,c,end+1,72,c+2,'deepslate_tile_stairs[facing=west]')
            b.fill(end,69,c+1,end,71,back-1,'air')
            b.fill(end,72,c,end,72,back-1,'dark_oak_log[axis=z]')

    # 西小院两端各一小格，西厢的山墙为西北小格背面。
    lean(4360,763,4363,'east')
    lean(4385,774,4388,'north')
    # 九间排房南墙的小格。门西单格、分界东侧一格、东南隅一格。
    lean(4585,763,4588,'north')
    lean(4602,763,4605,'north')
    # 旧院东墙回退三格，正好容纳东北隅的披屋。新旧墙脚都在本院干地。
    b.fill(4619,68,753,4619,68,765,'andesite')
    lean(4618,763,4621,'north')
    # 东尽间附山低披，山外小格南向院内。
    for i in range(4620,4623):
        for z in range(744,749):
            b.set(i,68,z,'andesite')
            if i==4622 or z==744:
                b.set(i,69,z,STONE)
                b.fill(i,70,z,i,71,z,'stripped_spruce_log' if z==748 else 'white_terracotta')
            else:
                b.set(i,69,z,'air')
            b.set(i,72,z,'dark_oak_log[axis=x]' if z==748 else 'spruce_planks')
            b.set(i,73,z,'deepslate_tile_slab' if z==748 else 'deepslate_tiles')
            if z<=746:
                b.set(i,74,z,'deepslate_tile_slab' if z==746 else 'deepslate_tiles')
        if i<4622:
            b.set(i,72,749,'deepslate_tile_stairs[facing=north]')


def _north_nine_bays(b):
    """图91北岸东排房十线，按既有两山间54格均分。门扇、格心和柱高沿本区旧制。"""
    from timber import _Frame, _brackets, _facade, _roof, _steps
    t = _Frame(b,4592,748,'s')
    cols = list(range(-27,28,6))
    t.f(-28,69,-5,28,69,5,'andesite')
    t.f(-27,69,-4,27,69,4,STONE)
    _steps(t,-27,27,-4,4,70,1,3)
    for u in (-27,27):
        t.f(u,70,-4,u,70,4,STONE)
        t.f(u,71,-4,u,73,4,'white_terracotta')
    for i in PAIR:
        _facade(t,cols,4*i,70,75,2,'service',False)
        _brackets(t,cols,4*i,i,70,75,'service',3)
    for u in cols:
        t.f(u,74,-4,u,74,4,t.beam('dark_oak_log',1))
    for u in (-1,0,1):
        for v in range(-5,6):
            t.protect(u,v,69,72)
    _roof(t,75,55,9,3,'gable','gray','service',cols)


def _north_bank(g):
    """转湘帆的早期院落未见于图91。依皴线处理岸上的低冈、转折和两侧小院。"""
    b=g.b
    g.paving((1127.5,478),(1140,482),(1155,480),(1166,480),(1179,484),(1199,483),
             (1212,488),(1228,484),(1245,488),r=2)
    # 丛芳榭北院西墙外甬路的旧端点穿入院地。只收墙东越线的路面，墙外线形不动。
    for x in range(4722,4727):
        for z in range(797,803):
            if b.get(x,68,z)==PAVING:
                b.set(x,68,z,'grass_block')
    _north_side_rooms(b)
    # 沿岸低土冈中间收低，让南望湖面的视线从两块山石间穿出。
    steps={}
    for u,v,rx,rz,h in ((1164,486,19,11,4),(1170,488,20,11,5),(1174,489,12,10,4),
                        (1184,488,13,10,4),(1189,486.75,17,10,5),(1194,486,12,8,3)):
        x,z=P(u,v)
        for i in range(-rx,rx+1):
            for j in range(-rz,rz+1):
                k=round(h*(1-(i/rx)**2-(j/rz)**2)+.42*sin(i*.6+j*.3))
                if k>0:
                    steps[x+i,z+j]=max(k,steps.get((x+i,z+j),0))
    for (x,z),k in steps.items():
        if k>1:
            b.fill(x,68,z,x,67+k,z,'dirt')
        b.set(x,68+k,z,'grass_block')
    _crags(g,[(1174.25,488.5,7,7),(1175.5,489,4,5),(1183.25,488,7,9),
              (1184,487,5,6),(1209,490,7,9)])
    # 不沿早期房基描出院落。山口的自然土径在南坡草地内渐隐。
    x,z=P(1179,484)
    for k in range(3,30):
        c=z+k
        a=x+round(2.5*sin(k*.23)-.5)
        for j in range(-2,3):
            n=(c*31+j*13+int(12*sin(j+k*.45)))%19
            if n>20-5*abs(j)-max(0,k-20) or b.get(a+j,69,c):
                continue
            b.set(a+j,68,c,'coarse_dirt' if n<11 else ('gravel' if n<16 else 'andesite'))
    g.visit('转香帆旧址',1179,484)


def _zelan_returns(b):
    """样076-3红线层。以正堂南檐为起点，院内柱列西短东长，门罩各据所在墙面。"""
    air, wood, log = 'air', 'spruce_planks', 'stripped_spruce_log'
    xbeam, zbeam = log+'[axis=x]', log+'[axis=z]'
    rail, plinth = 'spruce_fence', 'polished_diorite'
    tile, half = 'deepslate_tiles', 'deepslate_tile_slab'
    plaster = 'white_terracotta'
    def pier(x,z):
        b.set(x,74,z,plinth)
        b.fill(x,75,z,x,78,z,log)

    # 行廊南端原为镜像折回。先退尽旧横廊及栏柱，留耳房、正堂与楼的檐柱、二楼铺板。
    for sign in PAIR:
        def u(d):
            return 4212+sign*d

        west = sign < 0
        rings = (751,754,756,758,762,765,768,770) if west else (751,754,758,762,765,768,771,774)
        turn = rings[-1]
        edge = turn+4
        for d in range(12,28):
            x = u(d)
            for z in range(751 if d>=22 else 769,777):
                if d<=16 and z>=772:
                    continue
                if d==17 and z>=776:
                    continue
                for y in range(74,82 if z>=769 else 80):
                    t=b.get(x,y,z)
                    if t and t.split('[')[0] in (log,plinth,rail,plaster,tile,half,
                                                 'chain','lantern','dark_oak_log'):
                        b.set(x,y,z,air)

        # 直段，内列净距按两侧圆点分别取整。外侧承梁柱与包山墙同列。
        b.fill(u(23),73,752,u(23),73,turn,'smooth_stone')
        b.fill(u(23),74,751,u(23),74,turn,rail)
        b.fill(u(23),74,759,u(23),74,761,air)
        b.fill(u(20),74,751,u(23),74,751,rail)
        b.fill(u(19),79,751,u(26),79,751,xbeam)
        for d in (23,26):
            b.fill(u(d),79,750,u(d),79,turn,zbeam)
        for z in rings:
            pier(u(23),z)
            pier(u(26),z)
            b.fill(u(23),79,z,u(26),79,z,xbeam)
            for d in (23,26):
                b.set(u(d),78,z+1 if z<turn else z-1,
                      'spruce_stairs[half=top,facing='+('north' if z<turn else 'south')+']')
        for z in (755,764):
            b.set(u(24),79,z,'chain')
            b.set(u(24),78,z,'lantern[hanging=true]')
        # 楠木色槛与白石柱础。内踏跺留在原落院处，最上一级以一格石枋承接。
        for z in range(753,turn):
            if z not in rings and z not in (759,760,761):
                b.set(u(22),73,z,'polished_diorite_slab[type=top]')
        b.fill(u(27),73,751,u(27),78,edge,plaster)
        b.fill(u(27),69,751,u(27),72,edge,STONE)
        b.fill(u(27),79,751,u(27),79,edge,half)

        # 折段。西接北廊梢间，东接外梯山面。外墙藏柱，内沿随转角折回。
        stop=16 if west else 17
        b.fill(u(stop),68,turn,u(26),72,edge,STONE)
        b.fill(u(stop),73,turn,u(26),73,edge-1,wood)
        b.fill(u(stop),73,turn,u(26),73,turn,'smooth_stone')
        b.fill(u(stop),69,edge,u(27),72,edge,STONE)
        b.fill(u(stop),73,edge,u(27),78,edge,plaster)
        b.fill(u(stop),79,edge,u(27),79,edge,half)
        b.fill(u(stop),79,turn,u(26),79,turn,xbeam)
        b.fill(u(stop),79,edge-1,u(26),79,edge-1,xbeam)
        b.fill(u(26),79,turn,u(26),79,edge-1,zbeam)
        b.fill(u(stop),74,turn,u(23),74,turn,rail)
        for d in ((23,21,18,16) if west else (23,20,17)):
            pier(u(d),turn)
            pier(u(d if d!=23 else 26),edge-1)
            b.fill(u(d),79,turn,u(d),79,edge-1,zbeam)
        # 前半段原屋面不动，卷棚在转角处接短坡。楼板以北留门罩出头。
        if west:
            b.fill(4185,69,775,4194,81,776,air)
            b.fill(4185,68,775,4194,68,776,'grass_block')
        else:
            b.fill(4233,80,769,4239,80,turn,tile)
            b.fill(4233,80,769,4233,80,turn,half)
            b.fill(4239,80,769,4239,80,turn,half)
            b.fill(4236,81,769,4236,81,turn+1,half)
        for z in range(turn-1,edge+1):
            b.fill(u(stop),80,z,u(27),80,z,half if z in (turn-1,edge) else tile)
        b.fill(u(17),81,turn+1,u(27),81,turn+1,half)
        b.fill(u(17),81,turn+2,u(27),81,turn+2,half)
        b.set(u(24),79,turn+1,'chain')
        b.set(u(24),78,turn+1,'lantern[hanging=true]')

    # 西额横向，门向北。东额纵向，门向东。小檐、横披与抱框的断面为推拟。
    for west in (True,False):
        def bay(j,y,k,m):
            if west:
                b.set(4199+j,y,773-k,m)
            else:
                b.set(4230+k,y,775+j,m)
        beam=xbeam if west else zbeam
        for j in range(-2,3):
            for y in range(74,79):
                bay(j,y,0,(plinth if y==74 else 'stripped_dark_oak_log') if abs(j)==2 else air)
            bay(j,79,0,beam)
            bay(j,78,0,'dark_oak_planks')
            bay(j,80,0,tile)
            bay(j,80,1,half)
            if abs(j)==2:
                bay(j,79,1,'dark_oak_stairs[half=top,facing='+('south' if west else 'west')+']')
            else:
                bay(j,77,0,'dark_oak_fence')
        for j in (-1,1):
            bay(j,76,0,'dark_oak_fence')
    # 西门罩接楼下梢间开口，西横廊外墙止于楼山。东门罩内向北转入梯脚。
    b.fill(4195,69,774,4195,78,776,plaster)
    b.fill(4195,79,774,4195,79,776,half)
    b.fill(4196,74,774,4196,78,775,plaster)
    b.fill(4197,69,770,4201,72,771,STONE)
    b.fill(4197,73,770,4201,73,771,wood)
    b.fill(4197,74,770,4201,74,770,rail)
    b.fill(4197,79,770,4201,79,770,xbeam)
    b.fill(4197,80,769,4201,80,769,half)
    b.fill(4197,80,770,4201,80,771,tile)
    b.fill(4229,73,772,4230,73,776,wood)
    b.fill(4229,74,772,4229,78,775,air)
    b.fill(4229,74,776,4229,78,778,plaster)
    b.fill(4229,79,776,4229,79,778,half)
    # 样076-3，西肩在西门罩前向院内隆起，沿北廊外墙转南后压低，东尾到梯边。
    # 山石外缘据画样放线，顶高和挑石为推定。留西廊下院与正堂前阶之间的横路。
    for dx,rows in enumerate(('00112','01332','02342','02354','13556','03466',
                              '02345','01334','00143','00132','00021','00022')):
        x=4192+dx
        for z,h in enumerate(map(int,rows),765):
            if h==0:
                continue
            b.fill(x,72,z,x,71+h,z,'andesite' if (x+2*z)%4<2 else 'tuff')
            b.fill(x,72+h,z,x,78,z,air)
            if (x+z)%4==0:
                b.set(x,72+h,z,'andesite_slab')
    b.fill(4195,75,767,4197,75,767,'stone')
    b.fill(4195,75,766,4197,75,766,'andesite_stairs[half=top,facing=south]')
    b.set(4196,74,766,air)
    b.set(4197,74,766,air)
    for x,h in enumerate((5,4,3,4,3,2,1,2,1,1),4225):
        for dz in range(4):
            z=771-dz
            cap=h-(dz*3+1)//2
            if cap>0:
                b.fill(x,72,z,x,71+cap,z,'tuff' if (x+z)%3 else 'andesite')
                if (x+dz)%3==1:
                    b.set(x,72+cap,z,'andesite_slab')
            elif x==4234:
                b.set(x,72,z,'stone')
        if x>=4230:
            b.set(x,73,771,'tuff' if x%2 else 'stone')
            b.fill(x,72,772,x,73,773,'andesite' if x%2 else 'tuff')
            if x<4233:
                b.set(x,74,772,'stone')
    b.fill(4229,74,772,4229,77,772,'stripped_dark_oak_log')
    b.fill(4229,78,772,4230,79,772,xbeam)
    b.fill(4229,80,772,4230,80,772,half)
    # 下层顶的木枋归入楼板。只改实铺板上凸起的原横木，保留西梯井、扶手与明间桌案。
    for x in range(4197,4228):
        if b.get(x,82,781)=='dark_oak_log[axis=x]' and b.get(x,81,781)==wood:
            b.set(x,81,781,'dark_oak_log[axis=x]')
            b.set(x,82,781,air)


def _zelan_screen(b):
    """样076-3贴样。西夹地在两道墙之间，东面只接一道。"""
    face = 'white_terracotta'
    cap = 'deepslate_tile_slab'
    foot = 'polished_andesite'
    # 两廊原墙都从柱列起，北头缺两格。外壁贴耳房，堂前横路仍从柱内通行。
    for x in (4185,4239):
        b.fill(x,69,750,x,72,750,STONE)
        b.fill(x,73,750,x,78,750,face)
        b.set(x,79,750,cap)
        b.fill(x,74,749,x,78,749,face)
        b.set(x,79,749,'deepslate_tiles')
    # 西包山墙循原西配殿外缘，北端小收至耳房，南端并入门罩背墙。
    def border(x,z):
        b.fill(x,69,z,x,71,z,STONE)
        b.set(x,72,z,foot)
        b.fill(x,73,z,x,77,z,face)
        b.set(x,78,z,'deepslate_tiles')
        b.set(x,79,z,cap)
    for z in range(749,775):
        border(4177,z)
    for x in range(4178,4185):
        border(x,774)
    for x in (4178,4179):
        border(x,749)
    b.fill(4179,74,748,4179,78,748,face)
    b.set(4179,79,748,'deepslate_tiles')
    # 屏门之西沿用原有靠廊叠石。土补到石隙中，北口和屏门口同高，沿外墙落半格。
    for x in range(4178,4185):
        for z in range(750,774):
            for y in range(69,73):
                if b.get(x,y,z) in (None,'air'):
                    b.set(x,y,z,'dirt')
            if x==4178:
                b.set(x,73,z,'andesite_slab')
            elif x in (4182,4183) or x==4184 and 759<=z<=761:
                b.set(x,73,z,foot if z in (750,759,761,773) else 'andesite')
            elif x==4184:
                if b.get(x,73,z) in (None,'air'):
                    b.set(x,73,z,'andesite')
            else:
                b.set(x,73,z,'grass_block')
    # 贴样红线中段有屏门题记。南北门框避柱，启扇贴框向西，洞内净三格。
    for z,side in ((758,'north'),(762,'south')):
        b.set(4185,73,z,foot)
        b.set(4185,74,z,'polished_diorite')
        b.fill(4185,75,z,4185,78,z,'stripped_dark_oak_log')
        b.fill(4184,74,z,4184,77,z,'spruce_trapdoor[open=true,facing='+side+']')
    b.fill(4185,73,759,4185,73,761,'smooth_stone')
    b.fill(4185,74,759,4185,77,761,'air')
    b.fill(4185,78,758,4185,78,762,'stripped_dark_oak_log[axis=z]')
    b.fill(4184,78,758,4184,78,762,'spruce_slab[type=top]')
    b.fill(4184,79,758,4184,79,762,cap)
    b.fill(4185,79,758,4185,79,762,'deepslate_tiles')
    for z in (759,761):
        b.set(4185,77,z,'spruce_stairs[half=top,facing='+('north' if z==759 else 'south')+']')


def _zelan(g):
    from zones.zelan import apply
    apply(g)
    _zelan_returns(g.b)
    _zelan_screen(g.b)
    _north_bank(g)


def _qian_table(b,x,y,z):
    """案两端以倒置木阶落脚，中间留出膝下空隙。"""
    b.set(x-1,y,z,'dark_oak_stairs[half=top,facing=west]')
    b.set(x,y,z,'dark_oak_slab[type=top]')
    b.set(x+1,y,z,'dark_oak_stairs[half=top,facing=east]')


def _qian_east_link(g):
    """样067-1与图91。五间堂横通东廊，廊折向北，接方屋偏东一缝。"""
    b=g.b
    # 间架取五加三，不再让背檐和堂内各自生成的书格挡住横向通路。
    g.house(1037,784,33,15,5,style='study',face='s',roof='juan',base=2,inside=False)
    g.house(1037,781.5,17,9,3,style='garden',face='n',roof='juan',base=2,inside=False)
    b.fill(3890,69,1980,3894,69,1981,STONE)
    b.fill(3890,70,1980,3894,70,1981,'spruce_planks')
    _qian_return(b)
    g.kiosk(1043.25,775,11,4)
    # 东岸亭南口在东沿，西面另朝旧岸路开步口。保留北面临湖矮槛。
    b.fill(3919,70,1953,3921,73,1953,'air')
    b.fill(3918,74,1953,3922,74,1953,'dark_oak_log[axis=x]')
    b.fill(3912,70,1947,3912,72,1949,'air')
    b.fill(3913,70,1948,3915,70,1948,'air')
    b.fill(3910,69,1947,3910,69,1949,'stone_brick_stairs[facing=east]')
    for x in (3914,3920):
        b.fill(x,70,1944,x,70,1946,'spruce_slab')
    for z in (1946,1950):
        b.set(3912,70,z,WOOD)
        b.set(3912,71,z,'mangrove_slab')
    # 堂身山面夹框，进深中轴直对平桥和转折廊的步心。东西两山基高不同。
    for i in PAIR:
        x=3892+i*16
        b.fill(x,71,1983,x,74,1985,'air')
        for z in (1982,1986):
            b.fill(x,71,z,x,74,z,WOOD)
            b.fill(x-i,71,z,x-i,73,z,'spruce_trapdoor[open=true,facing='+('east' if i<0 else 'west')+']')
        b.fill(x,75,1982,x,75,1986,'dark_oak_log[axis=z]')
        # 尽间与次间只坐两段矮案，收扇后可由堂中望桥。
        a=3892+i*12
        b.fill(a-1,71,1979,a+1,71,1979,'spruce_stairs[facing=north]')
        _qian_table(b,a,71,1981)
        b.fill(a-1,71,1987,a+1,71,1987,'spruce_slab')
        for z in (1977,1978):
            b.fill(3892+3*i,71,z,3892+3*i,74,z,'stripped_dark_oak_log')
        b.fill(3892+5*i,71,1972,3892+5*i,71,1975,'spruce_slab')
        b.fill(3892+7*i,71,1972,3892+7*i,71,1975,'spruce_planks')
    b.fill(3874,69,1983,3874,69,1985,'stone_brick_stairs[facing=east]')
    b.fill(3875,70,1983,3875,70,1985,'stone_brick_stairs[facing=east]')
    b.fill(3910,70,1983,3910,70,1985,'stone_brick_stairs[facing=west]')


def _qian_return(b):
    """图38堂后红廊在旧墨北面。按图91把廊心收至后半，角上共用一格。"""
    # 已有方亭南口和堂基不移。旧横廊南面收作露天阶坪，保留过院的旧步位。
    b.fill(3910,69,1977,3922,69,1981,'stone_bricks')
    b.fill(3918,69,1953,3922,69,1978,'stone_bricks')
    b.fill(3910,69,1982,3921,69,1985,'andesite')
    b.fill(3910,69,1984,3921,69,1984,PAVING)
    for a in (3912,3919):
        b.fill(a,69,1985,a+2,69,1985,'stone_brick_stairs[facing=north]')
    b.fill(3911,69,1978,3921,69,1980,'spruce_planks')
    b.fill(3919,69,1954,3921,69,1979,'spruce_planks')
    # 先搭转角坡面。两正脊以同一格转北，内角取较高的坡，不留对拼的洞。
    for x in range(3909,3924):
        for z in range(1954,1983):
            d=min(max(x-3920,abs(z-1979)),max(z-1979,abs(x-3920)))
            if d>3:
                continue
            b.set(x,75,z,'deepslate_tile_slab' if d==3 else 'deepslate_tiles')
            if d<2:
                b.set(x,76,z,'polished_deepslate' if not d else 'deepslate_tile_slab')
    bx,bz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    for z in (1977,1981):
        b.fill(3909,74,z,3918 if z==1977 else 3922,74,z,bx)
    for x in (3918,3922):
        b.fill(x,74,1953,x,74,1977 if x==3918 else 1981,bz)
    b.fill(3920,74,1954,3920,74,1979,bz)
    b.fill(3909,74,1979,3920,74,1979,bx)

    def pier(x,z):
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,73,z,WOOD)
    pier(3918,1953)
    # 图38东尽间外短节与两跨。横向两格、四格、四格，角外再接回廊。
    for x in (3910,3914,3918):
        for z in (1977,1981):
            pier(x,z)
        b.fill(x,74,1977,x,74,1981,bz)
        if x!=3910:  # 东门石阶比廊面高一级，梁下让净高。
            b.set(x,73,1978,'dark_oak_stairs[half=top,facing=north]')
            b.set(x,73,1980,'dark_oak_stairs[half=top,facing=south]')
    pier(3922,1981)
    # 北段五跨。内外角分别压在西北和东南柱上，亭口借南沿两柱。
    for z in (1958,1963,1968,1973,1977):
        for x in (3918,3922):
            pier(x,z)
        b.fill(3918,74,z,3922,74,z,bx)
        b.set(3919,73,z,'dark_oak_stairs[half=top,facing=west]')
        b.set(3921,73,z,'dark_oak_stairs[half=top,facing=east]')
    # 坐槛只占第二、第四跨。面向岸石，接头避柱，东西可入院。
    for z in (1959,1969):
        b.fill(3918,70,z,3918,70,z+3,'spruce_stairs[facing=west]')
        for c in (z,z+3):
            b.set(3918,70,c,WOOD)
            b.set(3918,71,c,'mangrove_slab')
    for z in (1958,1963,1968,1973,1979):
        b.set(3920,73,z,'lantern[hanging=true]')
    b.set(3914,73,1979,'lantern[hanging=true]')
    # 堂的东山后半设夹框步口，南段仍从原侧阶出院。两口的扇法俱属推拟。
    b.fill(3908,71,1978,3908,74,1980,'air')
    b.fill(3908,71,1981,3908,74,1981,WOOD)
    b.fill(3908,75,1977,3908,75,1981,bz)
    b.fill(3910,70,1978,3910,70,1980,'stone_brick_stairs[facing=west]')
    for z,d in ((1978,'south'),(1980,'north')):
        b.fill(3907,71,z,3907,73,z,'spruce_trapdoor[open=true,facing='+d+']')
    # 廊下两侧各留一段矮槛，落地在侧阶以东。
    b.fill(3911,70,1977,3913,70,1977,'mangrove_fence')
    b.fill(3922,70,1978,3922,70,1980,'mangrove_fence')


def _qian_gate_bays(b):
    """图38门殿中三间各有一排短格。取其纵向位置，扇法、透空和收扇方向为推拟。"""
    # 开口原只挖了 Z1946 的墙身。三列墙瓦两边的挑出部分也须同宽断开。
    for z in (1945,1947):
        b.fill(3763,73,z,3781,73,z,'air')
    # 殿轴至台口约六格。中央及两侧可从原水阶分别进入，各自对着一段内檐。
    b.fill(3764,76,1957,3780,76,1957,'dark_oak_log[axis=x]')
    for x in (3764,3769,3775,3780):
        b.set(x,70,1957,'smooth_stone')
        b.fill(x,71,1957,x,75,1957,WOOD)
        b.fill(x,76,1953,x,76,1962,'dark_oak_log[axis=z]')
    for l,r in ((3764,3769),(3769,3775),(3775,3780)):
        if l!=3769:
            b.fill(l+1,70,1953,r-1,73,1953,'air')
            b.fill(l+1,74,1953,r-1,74,1953,'dark_oak_fence')
        b.fill(l+1,69,1954,r-1,69,1959,'spruce_planks')
        b.fill(l+1,75,1957,r-1,75,1957,'dark_oak_fence')
        b.fill(l+1,74,1957,r-1,74,1957,'mangrove_slab[type=top]')
        for a,face in ((l+1,'east'),(r-1,'west')):
            leaf='spruce_trapdoor[open=true,facing='+face+']'
            b.fill(a,70,1957,a,73,1957,leaf)
            b.set(a,74,1957,'dark_oak_stairs[half=top,facing='+('west' if a==l+1 else 'east')+']')
            if l!=3769:
                b.fill(a,70,1953,a,73,1953,leaf)
        if l==3769:
            b.set(3772,75,1957,WOOD)


def _qian_short_rooms(b):
    """图38南列长屋之间两浅格，北面两步口各接一架。"""
    # 南墙取两间，梁头落在 X3833、3838、3843。高台西出，东端山门另接折廊。
    for x in (3833,3838,3843):
        b.fill(x,74,2013,x,74,2019,'dark_oak_log[axis=z]')
        b.set(x,73,2014,'spruce_stairs[half=top,facing=north]')
        b.set(x,73,2018,'spruce_stairs[half=top,facing=south]')
    for l in (3833,3838):
        b.fill(l+1,74,2013,l+4,74,2013,'mangrove_planks')
        b.fill(l+1,73,2013,l+4,73,2013,'spruce_slab[type=top]')
        b.fill(l+1,69,2013,l+4,69,2013,'smooth_stone')
        b.fill(l+1,69,2014,l+4,69,2018,'spruce_planks')
        for a,d in ((l+1,'west'),(l+4,'east')):
            b.set(a,73,2013,'dark_oak_stairs[half=top,facing='+d+']')
            b.set(a,74,2013,'dark_prismarine')
    # 浅段两端借山墙门楣，梁下两侧收口。两间不隔断原来的东西通行。
    for x,y in ((3814,71),(3832,71),(3844,70),(3868,70)):
        for z,d in ((2015,'north'),(2017,'south')):
            b.set(x,y+3,z,'dark_oak_stairs[half=top,facing='+d+']')
        b.set(x,y+3,2016,'spruce_slab[type=top]')


def _qian_west_landing(b):
    """图38西岸三格背面另有窄带，廊线向南接折口。北梢出廊的做法推定。"""
    # 留西柱，将北段槛窗内收，与平桥口原有的穿堂联通。
    for z in range(1978,1984):
        b.fill(3807,70,z,3807,72,z,'air')
        b.set(3807,70,z,'spruce_fence')
        b.set(3810,70,z,STONE)
        b.fill(3810,71,z,3810,72,z,'white_stained_glass_pane')
        b.set(3810,73,z,'spruce_planks')
    for z in (1977,1981,1984):
        b.fill(3810,70,z,3810,73,z,'stripped_spruce_log')
    b.fill(3810,74,1977,3810,74,1984,'dark_oak_log[axis=z]')
    b.fill(3808,70,1977,3809,72,1977,'air')
    b.fill(3808,73,1977,3809,73,1977,'spruce_log[axis=x]')
    b.set(3809,73,1984,'lantern[hanging=true]')
    b.fill(3808,69,1975,3809,69,1975,'stone_brick_stairs[facing=south]')
    b.fill(3808,68,1967,3809,68,1975,PAVING)
    b.fill(3810,68,1967,3813,68,1969,PAVING)


def _qian_bent_bridge(b):
    """样067-1墨线桥。中折偏南，再向东北，最后平出。桩心高程仍沿旧池。"""
    # 西东两头兼落岸，宽度按桥身法向控制。斜段横截稍宽，转折处收栏。
    knots=((3816,1968),(3829,1968),(3838,1957),(3851,1961),(3860,1948),(3872,1948))
    ends={x for x,z in knots[1:-1]}
    # 保留旧池底桩，插肩和枕木为构造性处理。无需向水面或水下发空气指令。
    piles=((3816,1968),(3823,1968),(3828,1968),(3835,1961),(3836,1960),
           (3843,1960),(3848,1960),(3855,1953),(3860,1948),(3867,1948),(3872,1948))
    for x,z in piles:
        b.fill(x,61,z,x,67,z,'spruce_log')
    # 斜段沿法向近似定宽，连续枕木通到边梁。
    edges={}
    for x in range(3814,3875):
        u=max(3816,min(3872,x))
        for (a,c),(d,e) in zip(knots,knots[1:]):
            if a<=u<=d:
                z=round(c+(e-c)*(u-a)/(d-a))
                r=round(2.35*hypot(d-a,e-c)/(d-a))
                if u in ends:
                    r=3
                edges[x]=(z-r,z+r)
                break
    for x,(lo,hi) in edges.items():
        cross=x in ends or x in (3823,3835,3843,3848,3855,3867)
        b.fill(x,68,lo,x,68,hi,'stripped_spruce_log[axis=z]' if x in ends else 'spruce_planks')
        if cross:
            b.fill(x,67,lo,x,67,hi,'dark_oak_log[axis=z]')
        for j,v in enumerate((lo,hi)):
            b.set(x,67,v,DARK)
            if not 3820<=x<=3868:
                continue
            # 错列的两边逐级搭接，转折处不留只碰一角的栏片。
            w=edges[x-1][j]
            b.fill(x,69,v,x,69,w,'dark_oak_fence')
            b.fill(x,68,v,x,68,w,'stripped_spruce_log[axis=z]' if x in ends else 'spruce_planks')
            b.fill(x,67,v,x,67,w,DARK)
            if x in ends or x in (3820,3868):
                b.fill(x,69,v,x,70,v,'stripped_dark_oak_log')
                b.set(x,71,v,'dark_oak_slab')
    for x,z in ((3814,1968),(3874,1948)):
        b.fill(x,67,z-2,x,67,z+2,DARK)
    # 桥端过木枕即接岸，两侧以石抵住木缘，踏面齐平。
    for x,z in (knots[0],knots[-1]):
        for i in PAIR:
            v=z+i*2
            b.fill(x-1,67,v,x+1,68,v,'polished_andesite')
            b.set(x,69,v,'andesite_slab')


def _qian_south_bays(b):
    """图91东三间，西一格较宽且北侧另凸一窄带。保留旧高台及两端门。"""
    # 晚图线950、965、975、986。柱轴距由7、10、7改为10、7、7。
    # 将柱顶梁、短柱与伸出的梁头一起移到新柱心，脊及两坡沿用原做法。
    for z in range(2010,2023):
        for y in range(74,78):
            a,c=b.get(3851,y,z),b.get(3854,y,z)
            if a!=c:
                b.set(3851,y,z,c or 'air')
                b.set(3854,y,z,a or 'air')
    for z in (2010,2022):
        b.set(3851,73,z,'air')
        b.set(3854,73,z,'lantern[hanging=true]')
    b.fill(3851,70,2011,3851,73,2011,'air')
    for z in (2011,2013,2021):
        b.set(3854,70,z,'smooth_stone')
        b.fill(3854,71,z,3854,73,z,'stripped_warped_stem')
        if z==2011:
            continue
        b.fill(3845,70,z,3853,70,z,STONE)
        b.fill(3845,71,z,3853,71,z,'spruce_planks')
        b.fill(3845,72,z,3853,73,z,'white_stained_glass_pane')
        for x in (3847,3851):
            b.fill(x,72,z,x,73,z,'spruce_planks')
        for x in (3855,3860):
            b.fill(x,70,z,x,73,z,'spruce_planks')
            b.set(x,72,z,'dark_oak_fence')
        b.fill(3856,70,z,3859,73,z,'air')
        b.fill(3855,74,z,3859,74,z,'dark_prismarine')
        b.fill(3857,74,z,3858,74,z,'blue_terracotta')
    # 前方的短矩形只做露台，不据晕墨加盖一进。添双坐石，看池与北岸。
    b.fill(3844,69,2008,3854,69,2010,'smooth_stone')
    for x in (3844,3854):
        b.fill(x,70,2008,x,70,2009,'polished_andesite_slab')
        b.set(x,70,2008,'polished_andesite')
    for x in (3845,3851):
        b.fill(x,70,2008,x+2,70,2008,'smooth_stone_slab')
    b.fill(3848,69,2007,3850,69,2007,'stone_brick_stairs[facing=south]')
    b.fill(3855,69,2009,3859,69,2009,'stone_brick_stairs[facing=south]')
    b.fill(3855,68,2007,3859,68,2008,PAVING)
    # 东端北凸两格与短台间接廊。栏杆止于末柱，后留两格通路。
    b.fill(3862,70,2008,3862,73,2008,WOOD)
    b.fill(3862,70,2009,3862,70,2010,'air')
    # 动线保持在Z2016。宽间两侧留开口，坐槛不挡门。
    b.set(3847,70,2015,'air')
    b.fill(3848,70,2015,3850,70,2015,'spruce_slab')
    b.fill(3847,70,2019,3847,70,2020,'air')
    _qian_table(b,3849,70,2019)
    b.fill(3848,70,2020,3850,70,2020,'spruce_stairs[facing=south]')
    # 在既有岸线以内以石脚收住台前，平面小凹处不筑出水。
    for x,X,z in ((3833,3834,2004),(3835,3837,2005),(3838,3843,2006),
                  (3844,3844,2007),(3845,3848,2006),(3849,3851,2005)):
        for a in range(x,X+1):
            b.fill(a,66,z,a,67,z,'tuff' if a%3 else 'stone')
            b.set(a,68,z,'andesite' if a%3 else 'tuff')
    # 西三间前有贴岸小石带。保留东堂前水口，在现岸实体上压脚、挑出卧石。
    for x,z,n in ((3827,2004,2),(3829,2005,2),(3830,2006,3),(3833,2006,1),
                  (3834,2007,2),(3836,2007,1),(3841,2007,1),(3852,2005,2)):
        b.fill(x,68,z,x+n-1,68,z,'andesite')
        b.fill(x,69,z,x+n-1,69,z,'tuff' if n>1 else 'andesite_slab')
        if n>1:
            b.set(x+1,70,z,'andesite_slab')
        if n>2:
            b.set(x,70,z,'stone')
            b.set(x,70,z+1,'andesite_slab')
            b.set(x,69,z+1,'andesite')


def _qian_bridge(b):
    """卷152页174、卷570页121记三孔石平桥。保留桥面、两头和原水位，改成板下三孔。"""
    # 两墩从旧河床落脚。板底的石枋收进岸端，三孔分别留九、十五、九格。
    b.fill(3827,66,1982,3863,66,1986,'air')
    for x in (3836,3853):
        b.fill(x,61,1982,x+1,66,1986,STONE)
        for z in (1982,1986):
            b.fill(x,65,z,x+1,66,z,'polished_andesite')
            b.fill(x-1,67,z,x+2,67,z,'polished_andesite')
    # 西桥落地处收短南栏，接山屋向东的踏步，不让栏头正堵在步口。
    b.fill(3819,69,1986,3821,71,1986,'air')
    b.fill(3822,69,1986,3822,70,1986,'polished_diorite')
    b.set(3822,71,1986,'polished_diorite_slab')
    b.fill(3820,68,1987,3821,68,1989,PAVING)
    b.fill(3819,69,1986,3819,69,1989,'stone_brick_stairs[facing=west]')
    # 图38桥东红线过原岸后仍有一小段才止，南向短廊贴到这一侧。
    # 保留三孔石板及旧踏口，将落岸处南栏向孔外退，堂西与南廊可在此分走。
    b.fill(3868,69,1986,3871,71,1986,'air')
    b.fill(3868,68,1987,3871,68,1987,PAVING)
    b.fill(3818,66,1982,3818,68,1982,'andesite')
    for x in (3826,3836,3854,3864):
        b.fill(x,68,1982,x,68,1986,'polished_andesite')
        for z in (1982,1986):
            b.set(x,67,z,'chiseled_stone_bricks')
    # 两端桥枕与帮石。栏柱靠着板下支点，未推断桥铭或原栏板纹样。
    for z in (1982,1986):
        for x in (3825,3831,3837,3843,3849,3855,3861):
            b.fill(x,69,z,x,71,z,'air')
            b.set(x,69,z,'diorite_wall')
        for x in (3826,3831,3836,3842,3848,3854,3859,3864):
            b.fill(x,69,z,x,70,z,'polished_diorite')
            b.set(x,71,z,'polished_diorite_slab')


def _qian_south(g):
    """卷0页220图91南缘五窄三宽，卷3页84西段三间转入浅两间。留出东向接廊。"""
    b=g.b
    # 图38西半幅南廊先向南短折。旧墙在廊心截住，由柱间借过一间。
    g.walk((1013,791),(1013,792),(1017,792))
    b.fill(3804,70,2015,3804,73,2017,'air')
    b.fill(3804,74,2014,3804,74,2018,'dark_oak_log[axis=z]')
    for z in (2014,2018):
        b.set(3804,70,z,'smooth_stone')
        b.fill(3804,71,z,3804,73,z,WOOD)
    # 样067-1西页南端四小格，墙位是中缝。保持转角向北开口。
    for old,new in ((3801,3800),(3807,3808)):
        for z in (2014,2018):
            b.fill(old,70,z,old,73,z,'air')
            b.set(new,70,z,'smooth_stone')
            b.fill(new,71,z,new,72,z,WOOD)
            b.set(new,73,z,'dark_prismarine')
        b.fill(old,74,2015,old,74,2017,'air')
        b.fill(new,74,2014,new,74,2018,'dark_oak_log[axis=z]')
        for z in (2015,2016,2017):
            b.set(new,73,z,b.get(old,73,z) or 'air')
            b.set(old,73,z,'air')
    b.fill(3804,74,2014,3804,74,2018,'dark_oak_log[axis=z]')
    # 南界一侧以坐槛连柱，明间仍可循廊上下高台。
    for x in (3797,3801,3805,3809):
        b.fill(x,70,2018,x+2,70,2018,'spruce_stairs[facing=south]')
    # 西三间依记述置高台，中段矮且浅，东端近堂的三间铺成较宽一列。
    hall(b,3823,69,2015,19,13,bays=3,style='garden',facing='n',roof='juan',base=2,overhang=1,interior=False)
    hall(b,3856,69,2016,25,11,bays=3,style='study',facing='n',roof='gable',base=1,overhang=1,interior=False)
    gallery(b,3833,69,2016,3843,2016,width=7)
    g.walk((1031,792),(1032,792),(1032,785.25))
    # 卷0图91，东头房前另有两格北凸。样067-1红线也见方格，此处作敞廊，
    # 东跨纳入堂西下来的廊轴，西跨用短栏收头，不另立专名或封成一座厅。
    gallery(b,3862,69,2007,3874,2007,width=9)
    b.fill(3862,70,2004,3862,70,2010,'mangrove_fence')
    b.fill(3864,68,2001,3866,68,2001,'stone_brick_stairs[facing=south]')
    b.fill(3864,68,2002,3866,68,2002,STONE)
    b.fill(3864,69,2002,3866,69,2002,'stone_brick_stairs[facing=south]')
    for x in (3862,3868,3874):
        b.set(x,70,2003,'smooth_stone')
        b.fill(x,71,2003,x,73,2003,WOOD)
        b.fill(x,74,2003,x,74,2011,'dark_oak_log[axis=z]')
    # 与东三间北檐借柱，毗邻两檐共用X3861柱头。
    b.fill(3862,70,2011,3862,73,2011,'air')
    b.fill(3861,74,2011,3868,74,2011,'dark_oak_log[axis=x]')
    b.fill(3870,70,2003,3870,73,2009,'air')
    b.fill(3870,74,2003,3870,74,2009,'dark_oak_log[axis=z]')
    # 东端向北收折，短廊内让开间。南侧统一在Z2021落墙。中间两开间以落地柱分缝。
    b.fill(3833,69,2019,3843,69,2021,STONE)
    b.fill(3833,70,2019,3843,73,2019,'white_terracotta')
    for z in (2013,2019):
        b.fill(3833,70,z,3843,73,z,'air' if z==2013 else 'white_terracotta')
        for a in (3833,3838,3843):
            b.set(a,70,z,'smooth_stone')
            b.fill(a,71,z,a,73,z,WOOD)
        b.fill(3833,74,z,3843,74,z,'dark_oak_log[axis=x]')
    for a in (3835,3841):
        b.fill(a-1,71,2019,a+1,72,2019,'dark_oak_fence')
        b.fill(a-1,69,2012,a+1,69,2012,'stone_brick_stairs[facing=south]')
    # 两屋山面开洞，借两级落差把低廊接到高台。旧贯通方向不变。
    for x in (3814,3832,3844,3868):
        h=71 if x<3840 else 70
        b.fill(x,h,2015,x,h+3,2017,'air')
        b.fill(x,h+4,2014,x,h+4,2018,'dark_oak_log[axis=z]')
        for z in (2014,2018):
            b.fill(x,h,z,x,h+3,z,WOOD)
    for x,d in ((3813,'east'),(3833,'west')):
        b.fill(x,69,2015,x,69,2017,STONE)
        b.fill(x,70,2015,x,70,2017,'stone_brick_stairs[facing='+d+']')
    # 北面朝池，次间贴窗留坐槛，中间只摆矮案，不据名虚设商铺。
    for x,h,n,d in ((3823,71,2012,6),(3856,70,2014,8)):
        for i in PAIR:
            u=x+d*i
            b.fill(u-1,h,n+1,u+1,h,n+1,'spruce_slab')
            _qian_table(b,u,h,2019)
            b.fill(u-1,h,2020,u+1,h,2020,'spruce_stairs[facing=south]')
    # 院地在新阶前凹一格。以短踏承住高台首级，沿旧岸向西留平路。
    b.fill(3819,68,2005,3827,68,2005,PAVING)
    b.fill(3821,68,2004,3825,68,2004,'stone_brick_stairs[facing=south]')
    b.fill(3854,68,2006,3858,68,2006,'stone_brick_stairs[facing=south]')
    b.fill(3854,68,2007,3858,68,2008,PAVING)
    # 堂西平桥边南折的一段上廊，桥口顺接台阶。
    b.fill(3871,68,1983,3873,68,1988,PAVING)
    b.fill(3871,69,1988,3873,69,1988,'stone_brick_stairs[facing=south]')
    _qian_south_bays(b)


def _qian_study(b):
    """西北翼旧屋不定题名，传作韵泉书屋的院北三间另见 _qian_north_room。"""
    # 旧墙横过书房西次间，止于山墙，原廊转到北檐。中央敞口通院。
    b.fill(3740,70,1984,3756,76,1992,'air')
    hall(b,3748,69,1988,17,9,bays=3,style='study',roof='juan',base=1,overhang=1,interior=False)
    # 原廊北的分院墙收至阶前，脚下留在廊基内，不在明间对面露出断墙。
    b.fill(3748,70,1982,3748,74,1983,'air')
    b.fill(3748,69,1982,3748,69,1983,PAVING)
    b.fill(3748,70,1981,3748,73,1981,'dark_oak_log')
    b.fill(3740,71,1987,3740,71,1989,'spruce_planks')
    b.fill(3740,72,1987,3740,73,1989,'white_stained_glass')
    b.fill(3740,72,1988,3740,73,1988,'dark_oak_fence')
    for i in PAIR:
        x=3748+5*i
        b.fill(x-1,70,1985,x+1,70,1985,'spruce_stairs[facing=north]')
        _qian_table(b,x,70,1989)
        b.fill(x-1,70,1991,x+1,70,1991,'spruce_slab')
        a=3748+3*i
        b.fill(a,70,1985,a,73,1985,'stripped_dark_oak_log')
        b.fill(a,70,1990,a,73,1991,'spruce_planks')
        b.fill(a,72,1990,a,73,1991,'dark_oak_fence')
        b.fill(a,74,1984,a,74,1992,'dark_oak_log[axis=z]')
        b.set(a,73,1988,'lantern[hanging=true]')
    b.fill(3747,70,1993,3749,70,1994,'air')
    b.fill(3747,69,1993,3749,69,1993,'stone_brick_stairs[facing=north]')
    b.fill(3747,68,1994,3749,68,1994,PAVING)
    # 卷570记阁东有城关，图中不足以定层高。仅在原分隔墙作一段门洞。
    b.fill(3803,68,1984,3805,74,1992,STONE)
    for y,r in ((69,2),(70,2),(71,2),(72,1),(73,0)):
        b.fill(3803,y,1988-r,3805,y,1988+r,'air')
    for x in (3803,3805):
        b.fill(x,69,1985,x,71,1985,'polished_andesite')
        b.fill(x,69,1991,x,71,1991,'polished_andesite')
        b.fill(x,75,1984,x,75,1992,'stone_brick_slab')
        b.set(x,74,1988,'chiseled_stone_bricks')
        for i in PAIR:
            b.set(x,72,1988+2*i,'polished_andesite')
            b.set(x,73,1988+i,'polished_andesite')
    # 墙顶两边旧压石间补中条，西侧过道在柱外转入洞口。
    b.fill(3804,75,1984,3804,75,1992,'stone_brick_slab')
    b.fill(3800,68,1975,3801,68,1986,'andesite')
    b.fill(3802,68,1985,3802,68,1990,'smooth_stone')
    b.fill(3800,68,1990,3801,68,1990,'andesite')
    b.fill(3799,68,1987,3806,68,1989,PAVING)
    b.fill(3806,69,1987,3806,69,1989,'stone_brick_stairs[facing=east]')
    # 西廊步口让开正中柱，借梁分为两柱。东口原有踏跺不在后砌时吞掉。
    b.fill(3798,70,1987,3798,73,1989,'air')
    b.fill(3798,74,1986,3798,74,1990,'dark_oak_log[axis=z]')
    for z in (1986,1990):
        b.set(3798,70,z,'smooth_stone')
        b.fill(3798,71,z,3798,73,z,WOOD)
    b.fill(3799,69,1987,3799,69,1989,'stone_brick_stairs[facing=west]')
    # 三格踏跺的北列原踏上草缝。按样067-1屋角折向分院的窄带补檐前一行。
    b.fill(3788,68,1987,3792,68,1988,'andesite')
    b.set(3793,68,1988,'smooth_stone')
    b.fill(3794,69,1987,3798,69,1987,STONE)
    b.set(3793,69,1987,'stone_brick_stairs[facing=east]')
    b.fill(3794,74,1987,3798,74,1987,'dark_oak_log[axis=x]')
    b.fill(3793,75,1987,3799,75,1987,'deepslate_tile_slab')
    b.fill(3794,75,1987,3798,75,1987,'deepslate_tiles')
    b.fill(3794,76,1987,3798,76,1987,'deepslate_tile_slab')
    b.set(3796,76,1987,'deepslate_tiles')


def _qian_stone(b):
    """石长边随样067-1西门内小矩形取南北。轮廓参卷571页33及卷4页54今照。"""
    x,z=3767,1972
    # 旧叠石下的埋石保留在庭坪下，不动水线以下的地层。
    b.fill(3766,64,1975,3768,68,1977,'tuff')
    # 卷4页54、571页33，上盘两端约与卧石相齐，下收半格出束腰。
    # 不放大现状照片中铁栏内的地台。保持东西、南北间的过道与碑前位置。
    for i in range(-1,2):
        for j in range(-2,3):
            a,c=x+i,z+j
            if i or abs(j)==2:
                face=('east' if i<0 else 'west') if i else ('south' if j<0 else 'north')
                b.set(a,69,c,'polished_diorite_stairs[facing='+face+']')
            else:
                b.set(a,69,c,'smooth_stone')
            b.set(a,70,c,SLAB)
    # 与座面共用一层半砖。分西面、中脊和东面叠三片，贯眼、斜缝和上缘错开。
    for i,face,rows in (
        (-1,'east',(' .##.','u#b #',' t #u','   . ')),
        ( 0,'east',('## ##','#ub #',' #t##',' ..  ')),
        ( 1,'west',('.# #.','##b u',' u###','   . '))):
        stones={'#':'calcite','.':'diorite_slab','b':'diorite_slab[type=top]',
                't':'diorite_stairs[half=top,facing='+face+']',
                'u':'diorite_stairs[facing='+face+']'}
        for y,row in enumerate(rows,70):
            for j,s in enumerate(row,-2):
                if s!=' ':b.set(x+i,y,z+j,stones[s] if y>70 else 'diorite' if s=='#' else SLAB)
    # 卷571页31，重摹碑在石侧。仅表碑版与朴素承座，不移植1992年所配瓦盖和碑座。
    b.fill(3762,69,1977,3766,69,1979,'smooth_stone')
    for i in PAIR:
        a=3764+2*i
        b.set(a,70,1978,'andesite_stairs[facing='+('west' if i>0 else 'east')+']')
    b.fill(3763,70,1978,3765,73,1978,'polished_andesite')
    b.fill(3763,74,1978,3765,74,1978,'andesite_slab')


def _qian_flower_gate(b):
    """西墙一门，西向悬额，留出正中的通道。门扇收在两侧。"""
    b.fill(3748,73,1969,3748,74,1975,'air')
    b.fill(3748,75,1968,3748,75,1976,'dark_oak_log[axis=z]')
    for x in (3746,3750):
        for i in PAIR:
            z=1972+3*i
            b.fill(x,70,z,x,75,z,WOOD)
            b.fill(x,70,z+i,x,73,z+i,'mangrove_planks')
            b.fill(x,70,z-i,x,73,z-i,'dark_oak_trapdoor[open=true,facing='+('north' if i>0 else 'south')+']')
        b.fill(x,74,1970,x,74,1974,'dark_oak_planks')
    for i in PAIR:
        z=1972+i*3
        b.fill(3744,75,z,3747,75,z,'dark_oak_log[axis=x]')
        b.set(3744,74,z,WOOD)
        b.set(3744,73,z,'mangrove_fence')
        b.set(3744,72,z,'mangrove_slab[type=top]')
        b.set(3745,73,1972+2*i,'lantern[hanging=true]')
        b.set(3745,74,1972+2*i,'dark_oak_log[axis=x]')
    b.plaque(3745,74,1972,'茜園',facing='west')


def _qian_north_room(b):
    """图38、图91均见过廊以北另出小三间，位在七间门殿的中段以南。"""
    # 屋南檐和穿廊交接，不留旧廊正对明间的两根柱。
    b.fill(3767,70,1978,3779,76,1984,'air')
    hall(b,3773,69,1981,13,7,bays=3,style='study',base=1,h=7,
         roof='juan',overhang=1,interior=False)
    b.fill(3772,68,1988,3776,68,1990,PAVING)
    for i in PAIR:
        x=3773+4*i
        b.fill(x-1,70,1979,x+1,70,1979,'spruce_planks')
        b.fill(x-1,71,1979,x+1,72,1979,'bookshelf')
        b.fill(x-1,73,1979,x+1,73,1979,'dark_oak_slab')
        _qian_table(b,x,70,1982)
        b.fill(x-1,70,1983,x+1,70,1983,'spruce_slab')
        a=3773+2*i
        b.fill(a,74,1978,a,74,1984,'dark_oak_log[axis=z]')
        b.set(a,73,1981,'lantern[hanging=true]')
    # 图38：三间分线贯到廊前，不另套等距游廊柱。进深约屋身的四成半。
    # 原通廊外列在 Z1986，两端照接，三间正面外放一格。过门保留原踏步脚高。
    for x in (3769,3774,3780):
        b.fill(x,70,1986,x,73,1986,'air')
        b.set(x,73,1985,'air')
    b.set(3774,74,1985,'air')
    b.fill(3767,69,1985,3779,69,1986,'polished_andesite')
    b.fill(3767,69,1987,3779,69,1987,STONE)
    b.fill(3772,69,1987,3774,69,1987,'stone_brick_stairs[facing=north]')
    b.fill(3767,74,1987,3779,74,1987,'dark_oak_log[axis=x]')
    b.fill(3772,74,1987,3774,74,1987,'dark_oak_slab[type=top]')
    b.fill(3766,75,1987,3780,75,1987,'deepslate_tiles')
    b.fill(3766,75,1988,3780,75,1988,'deepslate_tile_slab')
    b.fill(3767,76,1986,3779,76,1986,'deepslate_tile_slab')
    for x in (3767,3771,3775,3779):
        b.set(x,70,1987,'smooth_stone')
        b.fill(x,71,1987,x,73,1987,WOOD)
        b.fill(x,74,1984,x,74,1987,'dark_oak_log[axis=z]')
        b.set(x,73,1986,'dark_oak_stairs[half=top,facing=south]')
        b.set(x,73,1985,'dark_oak_stairs[half=top,facing=north]')
        b.set(x,74,1988,'dark_oak_stairs[half=top,facing=north]')
        for d in PAIR:
            if 3767<x+d<3779:
                face='west' if d>0 else 'east'
                b.set(x+d,73,1987,'spruce_stairs[half=top,facing='+face+']')
    # 原廊柱脚移到廊缘。明间檐下通向溪院，东西两次间朝廊开窗，书格沿北壁。
    for x in (3769,3777):
        b.set(x,71,1984,'spruce_slab')
        b.set(x,72,1984,'air')
        for u in (x-1,x+1):
            b.set(u,72,1984,'spruce_trapdoor[open=true,facing='+('east' if u<x else 'west')+']')
            b.set(u,71,1984,'stripped_spruce_log')
        b.set(x,73,1984,'spruce_slab[type=top]')
        b.set(x,73,1987,'dark_prismarine_slab[type=top]')
        b.set(x,73,1986,'lantern[hanging=true]')


def _qian_rill(g):
    """卷3图38、卷0图91均见院中回曲。卷570页121明确有小溪，未给水口、流向。"""
    b=g.b
    # 沿用原叠石的随机序列与石色，按两曲压低，仅在岸缘露石。
    bank=_Garden(B())
    bank.rng=g.rng
    bank.rock(1005,788,6,7)
    stream=set()
    for z,runs in enumerate((
        ((63,69),),((61,72),),((60,63),(69,73)),((60,61),(72,74)),
        ((72,74),),((70,73),),((64,72),),((61,69),),((59,63),),
        ((59,61),),((59,61),(72,73)),((60,62),(71,73)),((61,72),),((64,70),)
    ),1995):
        for a,c in runs:stream.update((3700+j,z) for j in range(a,c+1))
    # 图91的两端向西轩、东楼相背伸出。只调岸内收梢，保留两条干步线。
    stream.update(((3759,1998),(3759,1999),(3760,1999),
                   (3774,2005),(3775,2005),(3774,2006)))
    rim={(x+i,z+j) for x,z in stream for i,j in ((-1,0),(1,0),(0,-1),(0,1))}-stream
    for x,z in sorted(stream):
        b.set(x,67,z,'tuff' if (x+z)%3 else 'andesite')
        b.set(x,68,z,'water')
    for x,z in sorted(rim):
        # 西侧旧路留草，东口外侧借楼前原石路收水，不叠半砖。
        if (x==3758 and z in (1998,1999)) or (x==3776 and z==2005):continue
        b.set(x,68,z,bank.b.get(x,69,z) or ('stone','tuff','andesite')[(x+z)%3])
        if (x+2*z)%5<2:b.set(x,69,z,'andesite_slab')
    for x,z,h in ((3759,1996,2),(3760,1996,1),(3759,1997,1),(3771,1998,2),
                  (3771,1999,1),(3770,1998,1),(3762,2004,1),(3763,2004,0),(3762,2005,1)):
        if h:b.fill(x,69,z,x,h+68,z,'tuff' if h>1 else 'andesite')
        b.set(x,h+69,z,'andesite_slab')


def _qian_two_halls(g):
    """虚受轩在西，楼在其东。图38两列各三间，卷570页121记载楼上、下各三。"""
    b=g.b
    g.paving((1003,789),(1003,791),(1012,791),r=1)
    # 书房前阶向东转，绕溪两侧走。西轩不再占用“此中大有佳处”的楼层。
    b.fill(3756,68,1990,3757,68,2012,PAVING)
    b.fill(3755,68,1990,3776,68,1992,PAVING)
    b.fill(3776,68,1990,3777,68,2012,PAVING)
    b.fill(3773,68,2002,3780,68,2004,PAVING)
    hall(b,3748,69,2004,15,13,bays=3,style='study',facing='e',base=1,h=7,
         roof='juan',overhang=1,interior=False)
    # 图38西列，山墙间四直线约在 1820、1850、1960、1988。
    # 两侧窄带等深。保留原四道梁架，东西各借一条穿行线，内收窗槛。
    for z in (1998,2008):
        b.fill(3742,70,z,3742,73,z+2,'air')
    b.fill(3751,70,1997,3751,74,2011,'air')
    for z in (1997,2011):
        b.set(3751,70,z,STONE)
        b.fill(3751,71,z,3751,74,z,'white_terracotta')
        b.fill(3743,70,z,3743,74,z,'air')
    for x in (3744,3752):
        b.fill(x,75,1997,x,75,2011,'spruce_log[axis=z]')
        b.fill(x,74,1997,x,74,2011,'dark_oak_log[axis=z]')
        for z in (1997,2001,2007,2011):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,73,z,'stripped_warped_stem')
            b.set(x,74,z,'dark_prismarine')
            b.set(x+(-1 if x==3744 else 1),74,z,'dark_oak_log[axis=x]')
        for z in (1998,2008):
            b.fill(x,70,z,x,70,z+2,STONE)
            b.fill(x,71,z,x,71,z+2,'spruce_planks')
            b.fill(x,72,z,x,72,z+2,'white_stained_glass_pane')
            b.fill(x,73,z,x,73,z+2,'dark_oak_fence')
        for z,d in ((2002,'north'),(2006,'south')):
            b.set(x,73,z,'dark_oak_stairs[half=top,facing='+d+']')
    # 次间坐具仍背西。只顺轴内收两格，明间朝溪、背院通行。
    for i in PAIR:
        z=2004+5*i
        b.fill(3745,70,z-1,3745,70,z+1,'spruce_stairs[facing=west]')
        b.set(3747,70,z,'dark_oak_slab[type=top]')
        for j in PAIR:
            b.set(3747,70,z+j,'dark_oak_stairs[half=top,facing='+('south' if j>0 else 'north')+']')
        b.fill(3748,70,2004+6*i,3748,73,2004+6*i,'stripped_dark_oak_log')
        b.fill(3748,74,2004+4*i,3748,74,2004+6*i,'dark_oak_log[axis=z]')
        b.set(3748,73,2004+4*i,'lantern[hanging=true]')
    # 廊自北向南，止在楼北山的中跨。卷570页122复原画仅供朝向和层次参考。
    g.walk((1010.25,784),(1010.25,786.5))
    # 样067-1折南后长短两跨图上约47、33像素。以横廊南缘1986、北山1994为界，
    # 过梁和一对柱向南退两格，楼口留短跨。灯随旧梁移，横廊梁头不动。
    for x in range(3783,3788):
        for y in (range(70,74) if x in (3783,3787) else (73,74)):
            north=b.get(x,y,1989)
            south=b.get(x,y,1991)
            if north!=south:
                b.set(x,y,1991,north or 'air')
                b.set(x,y,1989,south or 'air')
    # 图38朱线东折接分院，图91只辨间隔，洞位仍推拟。借既有敞跨，落两级相向踏步。
    # 低处按院地露天处理，不把朱线全当廊顶，也不在墙上另开门。
    for z in (1989,1990):
        b.set(3788,69,z,'stone_brick_stairs[facing=west]')
        b.fill(3789,68,z,3792,68,z,PAVING)
        b.set(3793,69,z,'stone_brick_stairs[facing=east]')
    hall(b,3785,69,2003,19,13,bays=3,levels=2,style='study',facing='w',base=1,h=7,
         roof='gable',overhang=2,interior=False)
    b.fill(3784,70,1992,3786,73,1994,'air')
    b.fill(3784,69,1993,3786,69,1994,'spruce_planks')
    for i in PAIR:
        x=3785+2*i
        b.fill(x,70,1994,x,74,1994,WOOD)
        b.fill(x,70,1993,x,73,1993,'dark_oak_trapdoor[open=true,facing='+('east' if i<0 else 'west')+']')
    b.fill(3783,74,1994,3787,74,1994,'dark_oak_log[axis=x]')
    for y in (70,77):
        for i in PAIR:
            z=2003+3*i
            b.fill(3782,y+4,z,3791,y+4,z,'dark_oak_log[axis=x]')
            b.set(3786,y+3,z,'lantern[hanging=true]')
        b.fill(3789,y,1996,3790,y,1999,'spruce_slab')
        b.fill(3789,y+1,1997,3790,y+1,1998,'dark_oak_slab')
        _qian_table(b,3785,y,1998)
    # 南次间梯采用两跑回折，上层三面护栏，西侧留出梯口。
    for z in (2009,2011):
        b.fill(3787,77,z,3790,77,z,'dark_oak_fence')
    b.set(3790,77,2010,'dark_oak_fence')
    # 乾隆五十一年三月，楼上南墙奉旨贴长春园全图。仅示大幅贴落的位置，不摹未见的原画。
    b.fill(3781,77,2012,3790,82,2012,'dark_oak_planks')
    b.fill(3782,78,2012,3789,81,2012,'smooth_sandstone')
    for y in (77,82):b.fill(3782,y,2012,3789,y,2012,'stripped_spruce_log[axis=x]')
    for x in (3782,3789):
        for y in (78,81):b.set(x,y,2012,'cut_sandstone')
    for x in (3781,3790):
        b.fill(x,77,2012,x,82,2012,'stripped_dark_oak_log')
    # 外檐面西。保留面向虚受轩的通透间，不以额遮窗。
    b.fill(3779,81,2001,3779,81,2005,'dark_oak_planks')
    b.fill(3778,81,2001,3778,81,2005,'air')
    b.plaque(3778,81,2003,'此中大有佳處',facing='west')


def _qian_north_inlet(b):
    """样067-1及准底。西岸三间背廊北折，横越内湖口，东南短折接六角亭。不定旧名。"""
    from timber import _Frame, _roof, _polygon

    def post(x,y,z,top):
        b.set(x,y,z,'smooth_stone')
        b.fill(x,y+1,z,x,top-1,z,WOOD)
        b.set(x,top,z,'dark_prismarine')

    # 三间向内湖。图38西幅的窄带沿三间西缝不断，南下接旧曲桥西口。
    _roof(_Frame(b,3812,1955,'e'),77,19,11,1,'juan','gray','study',(-9,-3,3,9))
    b.fill(3807,68,1946,3816,69,1964,STONE)
    b.fill(3808,69,1946,3809,69,1964,'smooth_stone')
    b.fill(3810,69,1947,3815,69,1963,'spruce_planks')
    b.fill(3808,69,1965,3809,69,1965,'stone_brick_stairs[facing=north]')
    for x in (3807,3810,3816):
        b.fill(x,76,1946,x,76,1964,'dark_oak_log[axis=z]')
    for z in (1946,1952,1958,1964):
        b.fill(3807,75,z,3816,75,z,'spruce_log[axis=x]')
        for x in (3807,3810,3816):
            post(x,70,z,75)
    for z in (1946,1964):
        b.fill(3811,70,z,3815,70,z,STONE)
        b.fill(3811,71,z,3815,74,z,'white_terracotta')
        b.fill(3812,72,z,3814,73,z,'dark_oak_fence')
    for z in (1947,1953,1959):
        b.fill(3807,70,z,3807,70,z+4,'dark_oak_fence')
        b.fill(3816,70,z,3816,70,z+4,'mangrove_fence')
        b.fill(3816,74,z,3816,74,z+4,'dark_prismarine')
        b.fill(3810,74,z,3810,74,z+4,'dark_oak_log[axis=z]')
        if z!=1953:
            b.fill(3810,70,z,3810,71,z+4,'spruce_planks')
            b.fill(3810,72,z,3810,73,z+4,'white_stained_glass_pane')
            b.fill(3815,70,z+1,3815,70,z+3,'spruce_stairs[facing=east]')
            b.set(3813,70,z+2,'dark_oak_slab[type=top]')
        else:
            b.fill(3811,76,z+2,3815,76,z+2,'spruce_log[axis=x]')
            b.set(3813,75,z+2,'lantern[hanging=true]')

    # 廊地比屋高两格，落在西岸原陆。北廊直通、东头斜转两短跨。
    b.fill(3807,68,1930,3811,69,1945,STONE)
    b.fill(3807,70,1930,3811,70,1941,STONE)
    b.fill(3807,71,1930,3811,71,1940,'spruce_planks')
    for j in (0,1):
        b.fill(3808,70+j,1942-j,3810,70+j,1942-j,'stone_brick_stairs[facing=north]')
    for x in (3807,3811):
        for z in range(1935,1946):
            if z in (1941,1942):
                b.set(x,71 if z==1941 else 70,z,STONE)
            if x!=3811 or z!=1943:
                b.set(x,72 if z<=1941 else 71 if z==1942 else 70,z,'dark_oak_fence')
        for z,y in ((1934,72),(1939,72),(1944,70)):
            post(x,y,z,76)
            b.fill(3808,76,z,3810,76,z,'dark_oak_log[axis=x]')
        b.fill(x,77,1934,x,77,1945,'dark_oak_log[axis=z]')
    for i in range(-3,4):
        x=3809+i
        b.fill(x,78,1932,x,78,1944,'deepslate_tiles')
        if abs(i)<3:b.fill(x,79,1932,x,79,1944,'deepslate_tile_slab' if abs(i)==2 else 'deepslate_tiles')
    b.fill(3809,80,1932,3809,80,1944,'polished_deepslate_slab')

    # 柱间留一侧步，顺原坡从屋北绕至水边，原桥面和下游踏石不动。
    b.set(3812,69,1943,'stone_brick_stairs[facing=west]')
    b.fill(3817,68,1945,3818,68,1945,'andesite_stairs[facing=north]')
    b.fill(3817,68,1946,3818,68,1946,'andesite_slab')

    # 桥喉在两个石承之间，桥下梁底70，水面66。承脚收在岸上，不设水中墩。
    for x in (3816,3822,3828,3834,3841,3860,3865):
        for z in (1930,1934):
            b.fill(x,67 if x in (3841,3860,3865) else 68,z,x,69,z,STONE)
    for x in (3841,3860):
        b.fill(x,67,1930,x,69,1934,STONE)
        b.fill(x,69,1930,x,69,1934,'smooth_stone')
        for i in (-1,1):
            for z in (1930,1934):
                b.set(x+i,69,z,'dark_oak_stairs[half=top,facing='+('east' if i<0 else 'west')+']')
    for x in (3811,3816,3822,3828,3834,3841,3847,3854,3860,3865):
        b.fill(x,70,1930,x,70,1934,'spruce_log[axis=z]')
    for z in (1930,1932,1934):
        b.fill(3811,70,z,3865,70,z,'dark_oak_log[axis=x]')
    b.fill(3807,71,1930,3865,71,1934,'spruce_planks')
    for z,x0 in ((1930,3807),(1934,3811)):
        b.fill(x0,72,z,3864,72,z,'mangrove_fence')
        b.fill(x0,77,z,3865,77,z,'dark_oak_log[axis=x]')
    b.fill(3807,72,1930,3807,72,1934,'mangrove_fence')
    b.fill(3807,77,1930,3807,77,1934,'dark_oak_log[axis=z]')
    for x in (3807,3811,3816,3822,3828,3834,3841,3847,3854,3860,3865):
        b.fill(x,76,1930,x,76,1934,'spruce_log[axis=z]')
        for z in (1930,1934):
            post(x,72,z,76)
            b.set(x,75,z,'dark_oak_planks')
            b.set(x,76,z+(-1 if z==1930 else 1),'dark_oak_stairs[half=top,facing='+('south' if z==1930 else 'north')+']')
        if x in (3807,3828,3847,3860):b.set(x,75,1932,'lantern[hanging=true]')
    for i in range(-3,4):
        z=1932+i
        b.fill(3806,78,z,3866,78,z,'deepslate_tiles')
        if abs(i)<3:b.fill(3806,79,z,3866,79,z,'deepslate_tile_slab' if abs(i)==2 else 'deepslate_tiles')
    b.fill(3806,80,1932,3866,80,1932,'polished_deepslate_slab')
    # 斜折和亭角衔接。斜廊西南沿、东北沿分别收口，亭脚顺原东坡退进。
    for j in range(6):
        x,z=3866+j,1932+j
        b.fill(x,70,z-2,x,70,z+2,'dark_oak_log[axis=z]')
        b.fill(x,71,z-2,x,71,z+2,'spruce_planks')
        if j:
            b.set(x,71,z-3,'spruce_planks')
            b.set(x,72,z-3,'mangrove_fence')
            if j<=3:
                b.set(x-1,71,z+2,'spruce_planks')
                b.set(x-1,72,z+2,'mangrove_fence')
        b.fill(x,77,z-3,x,77,z+3,'spruce_log[axis=z]')
        b.fill(x,78,z-3,x,78,z+3,'deepslate_tiles')
        b.fill(x,79,z-1,x,79,z+1,'deepslate_tiles')
        b.set(x,80,z,'polished_deepslate_slab')
        for side in PAIR:
            a=z+side*2
            if j>=4 and side>0:continue
            b.set(x,72,a,'mangrove_fence')
            if j in (2,5):
                post(x,72,a,76)
                b.fill(x,67,a,x,69,a,STONE)
    # 样067-1北角六边南北出尖，和静碧堂东廊终点的方亭各有其位。
    # 转用原六角屋面横纵轴；两口留在西北、东南斜边。额名未确。
    corners,deck,tiles=_polygon(6,4)
    cx,cz=3873,1939
    for v,u,edge in deck:
        x,z=cx+u,cz+v
        b.fill(x,67 if z<=1937 else 68,z,x,70,z,STONE)
        b.set(x,71,z,'smooth_stone' if edge else 'stone_bricks')
    for j,(v,u) in enumerate(corners):
        V,U=corners[j-1]
        x,z=cx+u,cz+v
        for xx,zz in _trace(x,z,cx+U,cz+V):
            b.set(xx,78,zz,'dark_oak_planks')
        if (u+U)*(v+V)<=0:
            b.branch(x,72,z,cx+U,72,cz+V,'mangrove_fence')
    for v,u in corners:
        x,z=cx+u,cz+v
        post(x,72,z,78)
        b.set(x,77,z,'dark_oak_planks')
    b.fill(cx-4,78,cz,cx+4,78,cz,'dark_oak_log[axis=x]')
    b.fill(cx,78,cz-5,cx,78,cz+5,'dark_oak_log[axis=z]')
    b.set(cx,77,cz,'chiseled_sandstone')
    b.set(cx,76,cz,'lantern[hanging=true]')
    for i in PAIR:
        b.fill(cx+3*i,72,cz-1,cx+3*i,72,cz+1,'spruce_slab')
    for v,u,k,seam in tiles:
        x,y,z=cx+u,79+k//2,cz+v
        b.set(x,y,z,('polished_deepslate' if seam else 'deepslate_tiles') if k%2 else 'deepslate_tile_slab')
        if k>=2:b.set(x,y-1,z,'deepslate_tiles')
        if seam and k>=4:b.set(x,y-2,z,'dark_oak_planks')
        if not u and not v:
            b.set(x,y,z,'polished_deepslate')
            b.set(x,y+1,z,'polished_deepslate_wall')
            b.set(x,y+2,z,'dark_oak_fence')
    # 南面不叠压原曲桥，踏完先到岸路，循岸西行始上桥。
    for j in range(3):
        z=1944+j
        if j<2:b.fill(3875,69,z,3877,70-j,z,STONE)
        b.fill(3875,71-j,z,3877,71-j,z,'stone_brick_stairs[facing=north]')
    b.fill(3875,69,1943,3877,70,1943,STONE)
    b.fill(3875,71,1943,3877,71,1943,'smooth_stone')
    for x in (3874,3878):
        for j in range(2 if x==3874 else 3):  # 西侧退一格，避开旧曲桥木板
            b.fill(x,69,1944+j,x,71-j,1944+j,STONE)
            b.set(x,72-j,1944+j,SLAB)

    # 图38六角两胁的墨石。低石随台脚参差收势，亭前和曲桥东头仍留素地。
    for x,z,h in ((3867,1937,70),(3867,1938,72),(3867,1939,71),
                  (3867,1940,70),(3866,1938,70),(3866,1939,71),
                  (3866,1940,69),(3866,1941,69),(3865,1939,68),
                  (3879,1936,69),(3879,1937,70),(3879,1938,71),
                  (3879,1939,72),(3879,1940,70),(3879,1941,70),
                  (3880,1937,69),(3880,1938,71),(3880,1939,70),
                  (3880,1941,69),(3881,1938,69),(3881,1939,69)):
        if h>68:b.fill(x,68,z,x,h-1,z,'tuff' if (x+z)%3 else 'andesite')
        b.set(x,h,z,('stone','mossy_cobblestone','andesite_slab','tuff')[(x+2*z)%4])


def _qian_shore163(b):
    """样067-1西幅三间后带南续。道咸准底仍有其线。两岸叠石仅取轮廓。"""
    # 两厅间留出双行踏跺。桥头朝东开一整跨，柱线避开曲桥的三条进路。
    b.fill(3808,68,1966,3809,68,1966,PAVING)
    for x in (3807,3810):
        b.fill(x,74,1965,x,74,1976,'dark_oak_log[axis=z]')
        for z in (1966,1970,1974):
            b.set(x,68,z,STONE)
            b.set(x,69,z,'smooth_stone')
            b.fill(x,70,z,x,73,z,WOOD)
            for dz,face in ((-1,'south'),(1,'north')):
                b.set(x,73,z+dz,'dark_oak_stairs[half=top,facing='+face+']')
        for lo in ((1967,1971) if x==3807 else (1971,)):
            b.fill(x,68,lo,x,68,lo+2,PAVING)
            b.fill(x,69,lo,x,69,lo+2,'spruce_stairs[facing='+('west' if x==3807 else 'east')+']')
    for z in (1965,1966,1970,1974,1976):
        b.fill(3808,74,z,3809,74,z,'dark_oak_log[axis=x]')
    b.set(3808,73,1970,'lantern[hanging=true]')
    # 低顶插入两端原檐下，保留南屋斜坡与脊饰。
    for z in range(1965,1976):
        b.fill(3807,75,z,3810,75,z,'deepslate_tiles')
        for x in (3806,3811):
            b.set(x,75,z,'deepslate_tile_slab')
        b.fill(3808,76,z,3809,76,z,'deepslate_tile_slab')
    b.fill(3808,75,1976,3811,75,1976,'deepslate_tiles')
    b.fill(3810,76,1976,3811,76,1976,'deepslate_tiles')

    # 用错层散石表达图中廊东的两团墨笔。留山隙、不加亭额，既有桥桩不动。
    tone=('andesite','stone','tuff','cobblestone','mossy_cobblestone','andesite','stone')
    def pile(x,z,low,high):
        for y in range(low,high+1):
            b.set(x,y,z,tone[(x+3*z+2*y)%len(tone)])
    for z,row in enumerate(((69,70,69,0,0,69,0),(70,72,71,0,70,71,69),
                            (69,71,69,0,70,69,0),(0,69,0,0,69,0,0)),1972):
        for x,h in enumerate(row,3813):
            if h:
                pile(x,z,68,h)
    for x,y,z in ((3813,71,1973),(3815,70,1972),(3814,73,1973),(3817,71,1974)):
        b.set(x,y,z,'andesite_slab')
    # 东幅六角至方亭西，岸脚嵌在原土面，回折处接旧岸石。露头置于岸线内侧。
    for x in (3892,3893):
        pile(x,1938,65,67)
    for x in (3893,3894,3895):
        pile(x,1939,65,67)
    for x in range(3896,3905):
        pile(x,1940,65,67)
    for z in (1941,1942):
        pile(3904,z,65,67)
    for x,z,row in ((3883,1940,(69,70,69)),(3885,1941,(70,71,69,69)),
                    (3890,1941,(69,70,69)),(3893,1942,(69,69,70,69)),
                    (3898,1942,(69,70,70,69)),(3900,1943,(69,70,69)),
                    (3903,1944,(69,69))):
        for dx,h in enumerate(row):
            pile(x+dx,z,68,h)
            if (x+dx+z)%3==0:
                b.set(x+dx,h+1,z,'andesite_slab')

def _qian_shore_frame(b):
    """样067-1东端方屋，内外两重方格。内圈仅以枋线和坐槛收头，不据此增设封闭墙。"""
    for i in PAIR:
        x,z=3917+3*i,1948+3*i
        b.fill(x,75,1943,x,75,1953,'dark_oak_log[axis=z]')
        b.fill(3912,75,z,3922,75,z,'dark_oak_log[axis=x]')
        for j in PAIR:
            a=3917+j*3
            b.set(a,74,z,'dark_prismarine')
            b.set(a-j,74,z,'dark_oak_stairs[half=top,facing='+('east' if j>0 else 'west')+']')
            b.set(a,74,z-i,'dark_oak_stairs[half=top,facing='+('south' if i>0 else 'north')+']')
        # 方格轴线同时落到北面坐槛，放开回望湖心的中央一跨。
        b.fill(x,70,1944,x,70,1946,'air')
        b.set(x,70,1945,WOOD)
        b.set(x,71,1945,'mangrove_slab')
        b.fill(x,70,1944,x+i,70,1944,'spruce_slab')
        b.set(x+i,70,1945,'spruce_slab')
    # 廊偏东来，支承落在亭南面。留通往静碧堂的原步线。
    b.fill(3918,74,1953,3922,74,1953,'dark_oak_log[axis=x]')
    b.set(3919,73,1953,'dark_oak_stairs[half=top,facing=west]')
    b.set(3921,73,1953,'dark_oak_stairs[half=top,facing=east]')


def _qian_court(g):
    """样067-1西院。垂花门、青莲朵、北面七间门殿和石阶下水。"""
    b=g.b
    # 外层月洞在西南，院内另由西面的垂花门进北院。
    g.entry(1001,781,9,'w',d=5)
    g.paving((996,781),(1007,781),(1007,779),r=1)
    # 过门由东西两面上游廊，避免在廊基处跳行。
    x,z=P(1004,781)
    for i in PAIR:
        face='east' if i<0 else 'west'
        b.fill(x+i*3,69,z-1,x+i*3,69,z+1,'stone_brick_stairs[facing='+face+']')
    x,z=P(1007,777)
    # 图中间三间出台。台阶伸入外湖，水线另接到北面的原湖区。
    b.water(x-13,z-35,x+13,z-15)
    b.fill(x-9,61,z-15,x+9,68,z-8,STONE)
    b.fill(x-9,68,z-15,x+9,68,z-8,'polished_andesite')
    # 图38七间北殿前三间出阶，水头中间留平石，两旁短线与殿阶正交。
    # 用并岸双下保留原水际宽度。末级脚面67，水面66，绝不把水下作空气。
    b.fill(x-6,61,z-18,x+6,65,z-16,STONE)
    b.fill(x-6,66,z-18,x+6,68,z-16,'air')
    b.fill(x-2,66,z-18,x+2,68,z-16,STONE)
    b.fill(x-2,68,z-18,x+2,68,z-16,'polished_andesite')
    for i in PAIR:
        for j in range(3):
            a=x+i*(j+3)
            if j<2:b.fill(a,66,z-18,a,67-j,z-16,STONE)
            b.fill(a,68-j,z-18,a,68-j,z-16,
                   'stone_brick_stairs[facing='+('west' if i>0 else 'east')+']')
        b.fill(x+6*i,66,z-18,x+6*i,66,z-16,'polished_andesite')
        # 殿的三段上阶对准原柱间。
        b.fill(x+4*i,69,z-8,x+7*i,69,z-8,'stone_brick_stairs[facing=south]')
        b.set(x+3*i,69,z-8,'smooth_stone')
        b.set(x+8*i,69,z-8,'smooth_stone')
    # 门殿上水口要在院墙开口。门扇与退台之间保留一格高差。
    b.fill(x-9,69,z-10,x+9,76,z-10,'air')
    b.fill(x-2,69,z-8,x+2,69,z-8,'stone_brick_stairs[facing=south]')
    _qian_stone(b)
    _qian_flower_gate(b)
    _qian_north_room(b)
    _qian_two_halls(g)


def _qian_lake_edge(g):
    """样067-1的亭北石岸和东侧收口。准底南墙内孤屋改为三格。"""
    b=g.b
    # 亭台本身、偏东廊口及堂西两桥均不动。在直切的台土上作出东西退进。
    # 石脚外原生湖面优先，不能让两格补岸挤掉北阶正中的水，或包住石岸。
    b.water(3903,1938,3930,1939)
    b.water(3929,1940,3930,1952)
    b.water(3930,1953,3930,1953)
    for x in range(3905,3929):
        n=(2,1,2,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,2,3,4)[x-3905]
        if n:
            b.water(x,1940,x,1939+n)
        z=1940+n
        b.fill(x,65,z,x,67,z,('tuff','stone','andesite','cobblestone')[x%4])
        b.set(x,68,z,'andesite' if 3911<=x<=3923 else 'mossy_cobblestone')
        if x in (3908,3911,3919,3921,3924,3927):
            b.set(x,68,z+1,'tuff')
    for z in range(1945,1954):
        b.fill(3928,65,z,3928,67,z,'tuff' if z%3 else 'andesite')
        b.set(3928,68,z,'mossy_cobblestone' if z%2 else 'stone')
    # 图38东南五间为前案。图91及展2见四道分线，南临墙，北隔山。
    g.house(1069,796,19,7,3,style='service',roof='gable',inside=False)
    for x in range(4019,4022):
        b.fill(x,68,2037,x,68,2039,'andesite')
        b.fill(x,69,2037,x,72,2039,'air')
        b.set(x,69,2037,'stone_brick_stairs[facing=north]')


def _qian_limestone174(b):
    """样067-1堂前朱绘山脚与准底门西斜丘。东亭岸石另循墨线，均只落在已有干岸。"""
    # 由北向南逐排记相对高度。避开门内横铺、墙根与堂西原石，不外推旧楼。
    # 门西山从东北向西南收脚，分出短脊和卧石，石的层理、孔隙及高度为推拟。
    ribs = (
        (2029, 3889, '121'),
        (2030, 3886, '12234221'),
        (2031, 3884, '11233455421'),
        (2032, 3881, '121123435665321'),
        (2033, 3879, '1123323434455421'),
        (2034, 3877, '12244322233343221'),
        (2035, 3875, '1234453321122211'),
        (2036, 3874, '12334432110121'),
        (2037, 3873, '112233211001'),
        (2038, 3873, '1211221'),
        (2039, 3872, '11011'),
    )
    # 亭东侧现有岸脚到 X3928 为止。保留东檐外步缝与北阶整石。
    bank = ((1944,3927,'1'), (1945,3926,'121'), (1946,3926,'232'),
            (1947,3927,'21'), (1949,3927,'11'), (1950,3927,'12'), (1951,3928,'1'))
    layers = ('stone','andesite','tuff','stone','cobblestone','andesite','tuff')
    caps = ('andesite_slab','stone_slab','mossy_cobblestone_slab')
    # 在两肩承托处留一格高的石隙，不设穿山洞。
    for z, x0, heights in ribs + bank:
        for j, digit in enumerate(heights):
            n = int(digit)
            if not n:
                continue
            x = x0 + j
            for level in range(n):
                if (x == 3891 and level == 2 and 2031 <= z <= 2033) or (
                        x == 3880 and level == 1 and 2034 <= z <= 2036):
                    continue
                grain = (x//2 + z//3 + 3*level + (x+2*z)%3) % len(layers)
                mat = layers[grain]
                if level == 0 and (x+z)%4 == 0:
                    mat = 'mossy_cobblestone'
                if level == n-1 and (x+3*z)%5 in (0,2):
                    mat = caps[(x+z)%3]
                b.set(x,69+level,z,mat)


def _qian_south_return177(b):
    """样067-1南院溪下横带，图91收至东楼南。接既有四跨，保留分院墙与唯一券口。"""
    # 西廊下阶的尽边原止于草地。两侧出短帮石，券脚齐槛，保持洞心及沿墙南北路。
    for z in (1986,1990):
        b.set(3799,68,z,'andesite')
        b.set(3799,69,z,'smooth_stone')
        b.fill(3803,68,z,3805,68,z,'smooth_stone')
    for z in (1985,1991):
        b.set(3802,68,z,'smooth_stone')
        b.set(3802,69,z,'andesite_slab[type=bottom]')

    # 港湾西岸廊台与墙背之间两条窄巷各止在券肩。借 X3806 原沿石回转，不在墙上开旁门。
    for z,d,f in ((1983,-1,'south'),(1993,1,'north')):
        b.set(3805,68,z+2*d,'andesite')
        b.set(3805,69,z+d,'stone_brick_stairs[facing='+f+']')
        b.set(3805,69,z,'smooth_stone')

    # 北巷在敞厅南端仅隔一台沿，沿原阶延至西肩，在原台面转向，不拆栏。
    b.set(3806,69,1975,'stone_brick_stairs[facing=south]')
    b.set(3807,69,1975,'smooth_stone')
    b.fill(3806,68,1975,3807,68,1975,'andesite')

    # 分院墙南尽间借旧横廊相通，不照短粗墨线另穿一券。两面各落一跨，向北下到巷口。
    for x in (3801,3805):
        b.fill(x,69,2013,x+2,69,2013,'stone_brick_stairs[facing=south]')
        b.fill(x,68,2012,x+2,68,2012,'smooth_stone')
    for x in (3800,3808):
        b.set(x,69,2013,'andesite')
    # 西轩东南角接出，楼前曲溪以南七格。依晚图向南让开东楼台明，中心线沿 Z2016。
    # 西尽间折北贴轩，东尽间上旧廊。南北坎及转折长度取现有楼、廊和两条绕溪路为限。
    xx=(3755,3760,3765,3771,3777,3783,3789,3794)
    bx,bz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    b.fill(3755,68,2014,3793,68,2018,PAVING)
    b.fill(3755,68,2014,3793,68,2014,'andesite')
    b.fill(3755,68,2018,3795,68,2018,'andesite')
    b.fill(3756,68,2012,3759,68,2013,PAVING)
    b.set(3755,68,2013,'andesite')
    b.fill(3794,69,2017,3795,69,2018,STONE)
    b.fill(3793,69,2014,3793,69,2015,'stone_brick_stairs[facing=east]')
    b.set(3793,69,2016,'smooth_stone')
    b.set(3793,69,2017,'stone_brick_stairs[facing=east]')

    def upright(x,z,y=69):
        b.set(x,y,z,'smooth_stone')
        b.fill(x,y+1,z,x,72,z,WOOD)
        b.set(x,73,z,'dark_prismarine')
    for z in (2014,2016,2018):
        b.fill(3755,74,z,3793 if z!=2018 else 3795,74,z,bx)
    for x in xx:
        # 东端借原转廊中柱和原纵梁，左右均能登上一步。南面补一柱承旧廊檐。
        if x==3794:
            upright(x,2018,70)
            b.fill(x,74,2017,x,74,2018,bz)
        else:
            for z in (2014,2018):
                upright(x,z)
            b.fill(x,74,2014,x,74,2018,bz)
        for z,f in ((2015,'north'),(2017,'south')):
            b.set(x,73,z,'spruce_stairs[half=top,facing='+f+']')
    for i,(a,c) in enumerate(zip(xx,xx[1:])):
        b.fill(a+1,69,2018,c-1,69,2018,'dark_oak_planks')
        b.fill(a+1,70,2018,c-1,70,2018,'mangrove_fence')
        if i in (1,3,5):
            b.fill(a+1,69,2017,c-1,69,2017,'spruce_slab[type=bottom]')
        if i in (0,3,6):
            b.set((a+c)//2,73,2016,'lantern[hanging=true]')
    b.set(3795,70,2018,'spruce_stairs[facing=south]')
    # 屋面连续，北檐贴楼座下，不盖住楼上的栏板。东端接原纵脊、横脊。
    for z in range(2013,2020):
        d=abs(z-2016)
        end=3793 if z<=2016 else 3795
        b.fill(3754,75,z,end,75,z,'deepslate_tile_slab' if d==3 else 'deepslate_tiles')
        if d<=1:
            b.fill(3755,76,z,3794,76,z,'deepslate_tile_slab' if d else 'polished_deepslate')
    # 西轩角柱下借原台明，平出低檐。用两道短梁接西轩与首跨。
    for x in (3755,3760):
        b.fill(x,74,2012,x,74,2014,bz)
    upright(3755,2012)
    b.fill(3755,74,2012,3760,74,2012,bx)
    b.fill(3755,75,2012,3760,75,2014,'deepslate_tiles')
    b.fill(3757,76,2012,3758,76,2015,'deepslate_tile_slab[type=bottom]')


def _qian_port189(b):
    """样067-1楼北折廊与图91分院线。只收旧券两侧阶肩和檐下，位置与券形仍属概括。"""
    # 楼北廊转角，旧柱顶上距楼板一格。贴板下添一根沿枋，端部压在柱上。
    # 低檐在转角收一块滴水，不把西楼的檐接过露天巷去。
    b.set(3794,74,1986,'dark_oak_log[axis=z]')
    b.fill(3794,75,1986,3798,75,1986,'dark_oak_log[axis=x]')
    b.set(3799,75,1986,'deepslate_tile_slab[type=bottom]')
    # 东廊贴券一跨。枋的两端落在原有挑头之间，檐边贴着券面，净口不缩。
    b.fill(3806,74,1986,3806,74,1990,'dark_oak_log[axis=z]')
    for z,f in ((1986,'north'),(1990,'south')):
        b.set(3806,73,z,'dark_oak_stairs[half=top,facing='+f+']')
        # 保持三列原踏跺。原东台两肩直落整格，改半级，西阶肩对柱不再降。
        b.set(3806,69,z,'andesite_slab[type=bottom]')
        b.set(3806,68,z,'andesite')
        b.set(3798,68,z,'stone_bricks')
    # 旧柱脚及两头踏跺下的草土改为条石衬底，石列止在檐柱，不沿分院线另砌墙。
    for z in (1987,1989,1990):
        b.set(3793,68,z,'andesite')
    b.fill(3794,68,1988,3794,68,1990,'stone_bricks')
    b.fill(3798,68,1987,3798,68,1989,'stone_bricks')


def _qian(g):
    """60 蒨园。西边密集楼院，东段小湖、曲桥及卷添抱厦的静碧堂。"""
    g.ground(993,778,1017,793)
    g.ground(1001,773,1016,779)
    g.ground(1017,790,1046,793)
    g.ground(1031,773,1046,790)
    g.paving((990,790),(1000,790),(1000,778),(1009,778),(1009,791),(1038,791))
    g.fence((991,792.5),(991,785),(1001,785),(1001,774.5),(1015,774.5),(1015,792.5))
    g.moon(991,789,'w')
    g.walk((996,792),(996,784),(1010.5,784))
    g.walk((1013,785),(1013,791))
    g.walk((1004,784),(1004,779))
    g.house(997,790,15,9,3,style='service',face='e',roof='gable')
    g.house(1007,777,35,13,7,2,style='garden',face='n')
    g.house(1012,781,27,11,3,2,style='study',face='w',roof='juan')
    g.house(1017,785,23,11,3,style='service',face='e',roof='juan')
    _qian_rill(g)
    g.tree(1003,782.5,8,True)
    _qian_court(g)
    _qian_gate_bays(g.b)
    _qian_study(g.b)
    g.pool(1025,781,24,34,3)
    # 沟通北面大湖，不在池首额外设闸。
    for j in range(33):
        x,z=P(1026+sin(j*.13),766+j*.25)
        g.b.water(x-6,z,x+6,z)
    _qian_west_landing(g.b)
    _qian_bent_bridge(g.b)
    # 嘉庆十三年工程图与图91均见静碧堂西平桥，南北两道过水。
    g.bridge((1018.75,784),(1031.75,784),r=2,rise=0,wet=False)
    _qian_bridge(g.b)
    _qian_south(g)
    _qian_short_rooms(g.b)
    _qian_east_link(g)
    _qian_shore_frame(g.b)
    _qian_north_inlet(g.b)
    _qian_shore163(g.b)
    # 岸石退到廊外，不占堂西转廊。
    g.rock(1034,789,4,6)
    g.visit('蒨园',1019,780)
    g.house(961,789,35,9,5,style='service',roof='gable')
    _qian_lake_edge(g)
    _qian_limestone174(g.b)
    _qian_south_return177(g.b)
    _qian_port189(g.b)
    # 西南隅小院，守在水湾边。
    g.walk((926,786),(926,775),(937,775),(937,782),(932,786),(926,786))
    g.house(931,775,23,11,3,style='service',roof='juan')
    g.entry(937,779,9,'e')


def _ru_water(g):
    """图208与图91。池水向西包绕清瑶榭洞山，东北伸入延清堂东侧。"""
    b=g.b
    # 荷池与西侧窄水湾，端点为北、南两岸。中段的细陆颈连着登山踏道。
    for contour in (
        ((1264,820,822),(1266,815,823),(1269,808,823),(1271,807,823),
         (1272,815,823),(1274,817,822),(1276.5,818,821)),
        ((1279.5,819,821),(1283,817,820),(1285,813,820),(1287,809,820),
         (1299,809,820),(1303,806,819),(1306,803,815),(1307,809,812))):
        for (u,v,V),(U,w,W) in zip(contour,contour[1:]):
            n=round(4*(U-u))
            for j in range(n):
                x,z=P(u+j/4,v+(w-v)*j/n)
                _,Z=P(u+j/4,V+(W-V)*j/n)
                # 图91、208楼北台面临池。旧岸在三路阶口前隔一整条草带。
                # 只收园内荷池南唇，直段当中五间，两端接回原土岸。保留过桥旧路。
                if 4885<=x<=4952:
                    Z=max(Z,min(2136,2128+(x-4883)//2,2136-max(0,x-4942)))
                b.water(x,z,x,Z)
                for c in (z-1,Z+1):
                    if 4859<=x<=4867 and 2122<=c<=2133:continue  # 转翠桥下的通水口
                    b.fill(x,64,c,x,67,c,'tuff')
                    b.set(x,68,c,'andesite_slab' if x%4 else 'stone')
    # 晚图西湾留水。由亭麓绕北岸到西洞口，小石桥移在西院方沼。
    g.paving((1256,816),(1263,815),(1265,812),r=1)
    g.paving((1278,817.75),(1279.5,818),r=1)   # 山脚至柳下，水口不铺地
    g.paving((1278,822),(1285,823),r=1)
    g.paving((1285,823),(1295,823),(1312,825),(1318,813))


def _ru_slant_pool(b):
    """图91、208。斜池西北收尖而东南放宽，和洞山西湾、南墙内小池各自分开。"""
    # 以翠微亭和西南五间屋之间的间距校横向。北口保留小石桥两岸，西边留行路。
    shape=((2106,4716,4718),(2110,4714,4724),(2114,4714,4730),(2118,4714,4733),
           (2122,4711,4737),(2125,4710,4739),(2128,4711,4740),(2131,4715,4740),
           (2134,4719,4740),(2138,4723,4742),(2141,4727,4741),
           (2144,4730,4739),(2145,4733,4737))
    pool=set()
    for (p,l,r),(q,L,R) in zip(shape,shape[1:]):
        for z in range(p,q+int(q==shape[-1][0])):
            t=(z-p)/(q-p)
            u,v=round(l+(L-l)*t),round(r+(R-r)*t)
            b.water(u,z,v,z)
            pool.update((x,z) for x in range(u,v+1))
    for x,z in sorted({(a+i,c+j) for a,c in pool for i in (-1,0,1) for j in (-1,0,1)}-pool):
        b.fill(x,64,z,x,67,z,'tuff')
        b.set(x,68,z,('stone','andesite','stone','polished_andesite')[(x+z//2)%4])


def _ru_bamboo_house(g):
    """翠微亭南、斜池西。摹图西边对齐，北排二格，南排三格向东多出一间。"""
    b=g.b
    # 北排只两间，前后共用中间柱线。小图上北侧贴边窄线仅取作檐步。
    for x,z,w,n in ((4688,2123,13,2),(4691,2131,19,3)):
        hall(b,x,69,z,w,9,bays=n,style='study',roof='gable',base=1,h=7,
             overhang=1,interior=False)
        b.fill(4682,70,z-4,4682+w-1,75,z+4,'air')
        b.fill(4682,69,z-4,4682+w-1,69,z+4,'spruce_planks')
    beam='dark_oak_log[axis=x]'
    across='dark_oak_log[axis=z]'
    def jamb(x,z):
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,74,z,WOOD)
        b.set(x,75,z,'dark_prismarine')
    def panel(x,z,i,j,n):
        for k in range(1,n):
            a,c=x+i*k,z+j*k
            b.fill(a,70,c,a,71,c,'mangrove_planks')
            b.fill(a,72,c,a,73,c,WOOD if k==n//2 else 'white_stained_glass_pane')
            b.set(a,74,c,'dark_oak_planks')
    for z,last in ((2119,4694),(2127,4700),(2135,4700)):
        b.fill(4682,75,z,last,75,z,beam)
        for x in range(4682,last+1,6):
            jamb(x,z)
            if x==last:continue
            opened=x==4688 or (x==4682 and z!=2135)
            if not opened:
                panel(x,z,1,0,6)
            else:
                b.fill(x+1,74,z,x+5,74,z,beam)
                for j in (x+1,x+5):
                    b.fill(j,70,z,j,73,z,'dark_oak_planks')
    for z,last in ((2119,4694),(2127,4700)):
        for x in range(4682,last+1,6):
            b.fill(x,75,z,x,75,z+8,across)
            if x==4682:b.fill(x,70,z+1,x,74,z+7,'white_terracotta')
            if x==last:panel(x,z,0,1,8)
        for x in range(4685,last,6):
            b.fill(x-2,75,z+4,x+2,75,z+4,beam)
            b.set(x,74,z+4,'lantern[hanging=true]')
    # 保留月门口通行。北二间由北面入，南面从中间下阶看竹、沿池。
    b.fill(4683,69,2118,4693,69,2118,'stone_brick_stairs[facing=south]')
    b.fill(4689,69,2136,4693,69,2136,'stone_brick_stairs[facing=north]')
    b.fill(4689,68,2137,4705,68,2139,'andesite')
    # 陈设只取窗边坐处与案架，不据斋名设匾。
    b.fill(4683,70,2128,4684,70,2134,'spruce_planks')
    b.fill(4684,71,2129,4684,71,2133,'cyan_carpet')
    b.fill(4685,70,2131,4685,70,2133,'spruce_stairs[facing=west]')
    for j in (2129,2133):
        b.set(4698,70,j,'dark_oak_planks')
    b.fill(4698,70,2130,4698,70,2132,'dark_oak_slab[type=top]')
    b.fill(4696,70,2130,4696,70,2132,'spruce_slab')
    b.fill(4693,70,2120,4693,70,2126,'dark_oak_slab')


def _ru_outbuildings(g):
    """卷5第245页图208，与图91互核。西院下水小池、短屋、南岸台及东南夹院。"""
    b=g.b
    _ru_slant_pool(b)
    g.ground(1234,818,1241,823)
    _ru_bamboo_house(g)
    # 水池北面小方屋在清瑶榭山脚与东西向游廊之间。
    g.walk((1278,801),(1278,803.75))
    g.kiosk(1278,805.5,11,4)
    g.paving((1278,807),(1278,811),r=1)
    # 南岸七间含碧楼，北对延清堂和洞山。
    _ru_hanbi(g)
    _ru_hanbi_terrace(b)
    _ru_side_court(b)
    _ru_south_approach(b)


def _ru_hanbi_terrace(b):
    """图91、208。北台两端和七间楼的次缝对齐，台深与楼身相近。"""
    # 北出平台以中五间的柱线定界，前阶和侧阶位置依既有游路取近。
    b.fill(4907,68,2145,4941,69,2159,STONE)
    b.fill(4908,69,2146,4940,69,2158,'smooth_stone')
    for z in (2145,2159):
        b.fill(4907,69,z,4941,69,z,PAVING)
    for x in (4907,4941):
        b.fill(x,69,2146,x,69,2158,PAVING)
    for x in (4911,4924,4937):
        b.fill(x-2,69,2144,x+2,69,2144,'stone_brick_stairs[facing=south]')
        for i in PAIR:
            b.set(x+3*i,69,2144,PAVING)
    for i in PAIR:
        x=4924+18*i
        b.fill(x,69,2151,x,69,2156,'stone_brick_stairs[facing='+('west' if i>0 else 'east')+']')
        for z in (2150,2157):
            b.set(x,69,z,'smooth_stone')
        # 图208山面两侧窄边，仅收为石散水。北侧明次间共用月台。
        a=4924+25*i
        b.fill(a,68,2159,a,68,2177,PAVING)
        b.fill(a,68,2158,4924+18*i,68,2158,PAVING)
        b.fill(a,68,2178,4924+5*i,68,2178,PAVING)
        # 七间楼的后檐两步留通，外端拦护，廊中仍可下南阶。
        b.set(4924+23*i,70,2175,'dark_oak_fence')
    for x in (4907,4914,4920,4928,4934,4941):
        b.set(x,69,2159,'smooth_stone')
    for x,z in ((4907,2169),(4920,2161),(4928,2161),(4941,2169)):
        b.set(x,74,z,'lantern[hanging=true]')
    # 后廊与室内隔扇间的木踏面。
    b.fill(4902,69,2175,4946,69,2176,'spruce_planks')
    # 图91、208。月台贴近池岸，三路石阶下以同宽阶沿接岸道。不提高旧路面。
    for a in (4911,4924,4937):
        b.fill(a-3,68,2144,a+3,68,2144,STONE)
        b.fill(a-2,68,2143,a+2,68,2143,'smooth_stone')
        for i in PAIR:
            b.set(a+3*i,68,2143,'andesite')
            b.fill(a+3*i,69,2144,a+3*i,69,2145,'polished_diorite')
    for i in PAIR:
        # 东西侧阶下旧铺道只接到台阶中段。两角齐阶收边。
        a=4924+18*i
        b.fill(a,68,2150,a,68,2157,STONE)
        b.fill(a+i,68,2151,a+i,68,2156,'smooth_stone')
        for v in (2150,2157):
            b.set(a+i,68,v,'andesite')
        # 靠台的两条散水转向前路。两侧阶与北阶齐地，不从草皮上起步。
        b.fill(a,68,2143,a+i,68,2149,'andesite')
        b.fill(a+i,68,2143,a+i,68,2149,PAVING)
    # 台缘与水岸之间仍容旧甬路，台前不再有整片草台。两翼渐收回池石。
    for a in range(4907,4942):
        b.set(a,67,2137,'andesite')
        b.set(a,68,2137,'smooth_stone' if a in (4907,4914,4920,4928,4934,4941) else PAVING)
        for c in (2138,2139,2140,2141,2142,2143,2144):
            if b.get(a,68,c) is None:
                b.set(a,68,c,'andesite' if c in (2138,2144) else PAVING)
    for i in PAIR:
        for k in (18,19,20):
            a=4924+i*k
            b.fill(a,68,2138,a,68,2141,'andesite' if k==20 else PAVING)
    # 图208两山回折至后檐，后带较窄。南阶下留两步回转，不在墙上拟门。
    for i in PAIR:
        a=4924+i*25
        b.fill(a+i,68,2158,a+i,68,2179,'andesite')
        b.fill(a,68,2154,a+i,68,2157,PAVING)
        if i<0:
            b.fill(a,68,2153,4905,68,2154,PAVING)
        b.fill(a,68,2154,a+i,68,2154,'smooth_stone')
    b.fill(4899,68,2179,4949,68,2179,PAVING)
    b.fill(4898,68,2180,4950,68,2180,'andesite')
    b.fill(4920,68,2178,4928,68,2179,'smooth_stone')
    b.fill(4921,68,2180,4927,68,2180,PAVING)
    for a in (4899,4920,4928,4949):
        b.set(a,68,2179,'andesite')


def _ru_side_court(b):
    """图91及图208。东山偏东，西三间、北五间，仅西北有一道细折线。"""
    # 换用当地柱距，房身两端不另向南、东围一道复墙。院外仍以原大墙为界。
    hall(b,5033,69,2164,17,7,bays=3,style='service',facing='e',roof='gable',
         base=1,overhang=2,interior=False)
    hall(b,5053,69,2142,27,7,bays=5,style='service',facing='s',roof='gable',
         base=1,overhang=2,interior=False)
    # 细折线按低夹墙接两山。西臂长十四格，中部取三格净口，门槛齐地。
    wall(b,5031,69,2142,5039,2142,height=5)
    wall(b,5031,69,2142,5031,2155,height=5)
    b.fill(5031,69,2149,5031,72,2151,'air')
    b.fill(5031,72,2148,5031,72,2152,'dark_oak_log[axis=z]')
    for z in (2148,2152):
        b.set(5031,69,z,'smooth_stone')
        b.fill(5031,70,z,5031,71,z,'stripped_spruce_log')
        b.fill(5030,72,z,5032,72,z,'dark_oak_log[axis=x]')
    b.set(5030,71,2148,'lantern[hanging=true]')
    b.set(5032,71,2152,'lantern[hanging=true]')
    # 承在实梁下的照路灯，避开中缝视线和门外两架雀替。
    for x,z in ((5033,2161),(5033,2167),(5050,2142),(5056,2142)):
        b.set(x,73,z,'lantern[hanging=true]')
    # 房背朝山，北屋保留向内的明间，背面以槛窗收住。
    b.fill(5050,69,2137,5056,69,2137,'air')
    b.fill(5051,70,2139,5055,70,2139,STONE)
    b.fill(5051,71,2139,5055,72,2139,'white_stained_glass_pane')
    b.fill(5053,71,2139,5053,72,2139,'spruce_planks')
    b.fill(5051,73,2139,5055,73,2139,'spruce_planks')
    # 窄间不定用途。梢间只作隔断、长凳。中路与西侧原有穿房路都不阻。
    for x,end in ((5045,5041),(5061,5065)):
        b.fill(x,70,2140,x,72,2141,'spruce_planks')
        b.fill(x,70,2144,x,72,2144,'spruce_planks')
        b.fill(x,73,2140,x,73,2144,'dark_oak_log[axis=z]')
        b.fill(end,70,2140,end,70,2143,'spruce_stairs[facing='+('west' if end<x else 'east')+']')
    for z in (2157,2171):
        b.fill(5031,70,z,5035,70,z,'spruce_stairs[facing='+('north' if z<2164 else 'south')+']')
    # 屋下散水接两道门。西梢与山脚间留空，不沿墙另接房。
    for x,z,X,Z in (
        (5029,2155,5037,2155),(5029,2173,5037,2173),
        (5038,2155,5038,2173),(5028,2155,5028,2173),
        (5039,2147,5067,2147),(5039,2137,5067,2137),
        (5038,2137,5038,2147),(5068,2137,5068,2147),
    ):
        b.fill(x,68,z,X,68,Z,STONE)
    # 两向折步分接门、屋与阶。中心存素土，南端和东端不添第三排房。
    for x,z,X,Z in ((5030,2149,5054,2151),(5052,2147,5054,2165),
                    (5037,2163,5054,2165),(5040,2151,5042,2163)):
        b.fill(x,68,z,X,68,Z,PAVING)
    b.fill(5030,68,2149,5032,68,2151,'smooth_stone')
    b.fill(5038,68,2162,5039,68,2166,'smooth_stone')
    b.fill(5050,68,2148,5056,68,2148,'smooth_stone')
    # 夹院两臂只在西北相接。山墙下收脚，门洞从原地平穿过。
    b.fill(5031,68,2142,5040,68,2142,STONE)
    for z in (*range(2143,2149),*range(2152,2157)):
        b.set(5031,68,z,STONE)
    # 转角以搭瓦收边。两处到山墙前一格压住墙根，墙顶抵山，不越入屋内。
    for x,z in ((5031,2142),(5039,2142),(5031,2155)):
        b.set(x,69,z,'polished_andesite')
        b.set(x,70,z,'smooth_stone')
    b.set(5030,73,2141,'deepslate_tile_slab')
    b.set(5031,74,2142,'deepslate_tiles')
    for a in (5030,5032):
        b.fill(a,73,2148,a,73,2152,'deepslate_tiles')
        for v in (2148,2152):b.set(a,74,v,'deepslate_tile_slab')
    # 门限与石座。保留两侧过门灯及中线三格净空，门前后都与院径齐平。
    for v in (2148,2152):
        b.fill(5030,68,v,5032,68,v,'polished_andesite')
        b.set(5031,68,v,'polished_diorite')
    for a in (5030,5032):b.fill(a,68,2149,a,68,2151,'polished_diorite')
    # 西三间两面落阶，北五间内向落阶，铺到台脚为止。
    for a in (5027,5039):
        b.fill(a,68,2162,a,68,2166,'smooth_stone')
        for v in (2161,2167):b.set(a,68,v,'andesite')
    b.fill(5051,68,2147,5055,68,2147,'smooth_stone')


def _ru_south_approach(b):
    """南岸至夹院。园路接宫墙内的旧路，东山右脚与北墙间不加门楼。"""
    for x,z,X,Z in ((4942,2152,4969,2154),(4967,2147,4969,2154),
                    (4969,2147,4977,2149),(4988,2147,5017,2149),(5015,2141,5017,2165),
                    (5017,2163,5028,2165),(5017,2149,5030,2151)):
        b.fill(x,68,z,X,68,Z,PAVING)
    # 新路只到原外径的两缘。东墙尽头不截断原有南北碎石带。
    for x in (4967,4977,4987,5015):
        b.fill(x,68,2147,x,68,2149,'andesite')
    for x,z in ((5015,2163),(5015,2149),(4967,2152)):
        for a in range(x,x+3):
            for k in range(z,z+3):
                b.set(a,68,k,'smooth_stone' if (a-x,k-z)==(1,1) else 'andesite')
    # 图208山脊西南分出一缕，东侧另见竖石。以错置护脚收束到旧磴下端。
    for x,z,n,h in ((4996,2139,3,2),(4999,2137,3,2),(5002,2135,3,3),
                    (5005,2133,2,5),(5006,2132,2,4),(5008,2130,2,3),
                    (5020,2134,3,3),(5022,2132,2,5),(5022,2129,2,3),
                    (5024,2130,1,3),(5021,2137,1,2)):
        for j in range(n):
            a=x+j
            for k in range(2):
                u=68+h-(j+k)%2
                b.fill(a,68,z+k,a,u-1,z+k,'tuff' if j==1 else 'stone')
                b.set(a,u,z+k,'andesite' if k else 'stone')
        b.set(x,69,z+2,'tuff')
    for x,z in ((5011,2133),(5015,2134),(5012,2138),(5018,2141)):
        b.set(x,69,z,'andesite_slab')
    # 原南北碎石带在横路两边分别隔了两行草地。只续两头的路幅，不占墙头与护脚。
    for z,x0,x1 in ((2143,4982,4988),(2144,4982,4988),(2150,4981,4985),(2151,4981,4985)):
        for u in range(x0,x1+1):
            b.set(u,68,z,('stone','andesite',PAVING,'smooth_stone','stone')[(u+2*z)%5])
    # 双磴前的斜坡。随旧石路向北偏西，近山收窄成两行，青石仍留在两侧。
    for z,x0,x1 in ((2141,5013,5015),(2140,5013,5015),(2139,5013,5015),
                    (2138,5013,5014),(2137,5013,5014),(2136,5012,5013),
                    (2135,5012,5013),(2134,5012,5013),(2133,5012,5013),(2132,5012,5013)):
        for u in range(x0,x1+1):
            b.set(u,68,z,'polished_andesite' if z in (2132,2137,2141) else 'andesite')


def _ru_cave(b,x,z):
    """卷0第221页与卷5图208。榭下四通，东临荷池，南洞转出阶侧，石理取西山灰石。"""
    def ridge(i,j,r,t,h):
        # 长短两轴与石层的偏移分开取值，叠石有倾斜的外缘与凹进的石脚。
        for k in range(h):
            f=1-.47*(k/h)**2
            dx=round(sin(.56*k+.3*j)); dz=round(sin(.63*k+.4*i))
            for a in range(-r,r+1):
                for c in range(-t,t+1):
                    if (a/r)**2+(c/t)**2 > f*f+.13*sin(a*.8+c+k*.45):
                        continue
                    u=x+i+a+dx; v=z+j+c+dz
                    if abs(u-x)<=2 and v>=z+9 or v>z+17 or u>x+26:
                        continue
                    if b.get(u,69+k,v) in (None,'air','grass_block'):
                        m=(a//3+c//2+k//2+i+int(sin(a+c*.45)*2))%7
                        b.set(u,69+k,v,('stone','tuff','tuff','andesite','stone','cobblestone','andesite')[m])
    # 两侧石肋托住南磴，上行与穿洞两线错层。东面石脚贴池，避免山顶露出方台。
    for peak in ((-6,8,6,6,13),(-4,13,4,5,8),(5,9,6,6,12),(7,13,4,4,8),
                 (11,6,6,5,9),(14,-5,7,6,13),(17,0,5,7,9),(21,-4,4,5,7),
                 (22,3,4,5,6),(-14,1,5,6,10),(-6,-12,5,6,10),(5,-13,6,4,9)):
        ridge(*peak)
    # 侧壁收肩，口外亮，石腹留交叉处。南支从阶底折向东南，南磴原位不动。
    walk={}
    for (i,j),(I,J),w in (
            ((-18,0),(25,0),2),((0,-18),(0,9),2),
            ((0,9),(0,13),1),((0,13),(5,13),1),((5,13),(5,18),1)):
        for a,c in _trace(i,j,I,J):
            for u in range(a-w,a+w+1):
                for v in range(c-w,c+w+1):
                    d=max(abs(a-u),abs(c-v))
                    h=3+w-d
                    if v<=9 and (abs(u)<=3 and abs(v)<=3 or (u+v)%13 in (4,5)):
                        h+=1
                    walk[u,v]=max(h,walk.get((u,v),0))
    for (i,j),h in walk.items():
        a=x+i;c=z+j
        if j<=-13:
            h=6
        if i<=-18 or abs(i)<=2 and j>=15:
            continue
        # 台阶最外侧扶壁不削。前后洞口把窗肩落到两边原生石。
        if abs(i)<=2 and j>=10:
            h=min(h,4)
        m=('stone','andesite','polished_andesite','stone','andesite')[(i//2+j//3)%5]
        b.set(a,68,c,m)
        b.fill(a,69,c,a,68+h,c,'air')
        if h<=4 and (abs(i)<14 and abs(j)<10 or 10<=j<=14 and i<=7):
            if b.get(a,75,c) not in (None,'air'):
                b.fill(a,69+h,c,a,74,c,'andesite' if (i+j)%3 else 'tuff')
    b.fill(x-18,69,z-1,x-17,73,z+1,'air')
    # 在净道两侧留下错开的石趾与挑肩，保留中央三格。南支尽头用斜出的石脚引向弯内。
    for i,j,turn in ((-12,-2,False),(-8,2,False),(-4,-2,False),(6,2,False),
                     (10,-2,False),(16,2,False),(19,-2,False),(-2,-10,True),
                     (2,-6,True),(-2,5,True),(2,7,True)):
        for l,h in ((-1,1),(0,2),(1,1)):
            a=x+i+(0 if turn else l)
            c=z+j+(l if turn else 0)
            b.fill(a,69,c,a,68+h,c,'tuff' if l else 'stone')
    b.fill(x-1,69,z+14,x,70,z+14,'tuff')
    b.fill(x,71,z+15,x+2,72,z+15,'tuff')
    b.fill(x+2,69,z+11,x+4,69,z+11,'stone')
    b.set(x+4,70,z+11,'mossy_cobblestone')
    b.set(x+5,69,z+11,'andesite')
    b.fill(x-1,72,z+10,x-1,73,z+12,'stone')
    b.fill(x+2,73,z+12,x+2,74,z+12,'tuff')
    # 越过南阶东边，石径向南收回原石路。东洞出水边留边石，看得到荷池。
    for j in range(18,26):
        for i in range(4,7):
            b.set(x+i,68,z+j,'stone' if (i+j)%5 else 'andesite')
            b.fill(x+i,69,z+j,x+i,72,z+j,'air')
    # 折口归入转翠桥北端接岸，不在水面余铺。
    for i in range(25,28):
        b.fill(x+i,68,z-2,x+i,68,z+2,'stone')
    # 洞旁高低两组石孔。开口朝东西，临水一面可由廊前远望。
    profile=(' ###### ','####.###','##....##','###..## ',' ###### ','  ##.## ','   ###  ','    +   ')
    _pierced_stone(b,x+21,z-9,69,profile,True)
    # 两枚透石眼让山下见光。西山青灰石面不拟为有实物编号的太湖石。
    b.fill(x+12,71,z-7,x+22,72,z-6,'air')
    b.fill(x+12,71,z-6,x+13,72,z-2,'air')
    b.fill(x-6,71,z+6,x-1,72,z+7,'air')
    b.fill(x-7,71,z+7,x-6,72,z+17,'air')

    # 洞口贴水一线折回南麓，山根削出两格。只取现有陆地边，绝不占荷池。
    for (a,c),(A,C) in (((26,0),(23,7)),((23,7),(23,11)),((23,11),(14,16)),((14,16),(5,22))):
        for i,j in _trace(a,c,A,C):
            for k in (-1,0):
                u,v=x+i+k,z+j
                b.fill(u,69,v,u,72,v,'air')
                b.set(u,68,v,'andesite' if (i+j+k)%3 else 'stone')


def _ru_willow(b):
    """卷5第246页早诗有绿柳。只拟荷池旁一株偏冠垂树，无嘉庆以后单株位置记录。"""
    x,z=4866,2119
    def limb(i,j,h,I,J,H):
        b.branch(x+i,68+h,z+j,x+I,68+H,z+J,'oak_log')
    b.set(x,68,z,'grass_block')
    limb(0,0,1,0,0,4)
    limb(0,0,4,2,0,7)
    limb(2,0,7,3,1,9)
    limb(2,0,7,5,-1,9)
    limb(0,0,4,-2,1,7)
    leaf='oak_leaves[persistent=true]'
    for i,j,h,r in ((3,1,10,3),(6,-1,8,2),(2,4,9,3),(-2,1,8,2),(-1,-2,9,2)):
        limb(2,0,7,i,j,h-1)
        for a in range(-r,r+1):
            for c in range(-r,r+1):
                q=a*a+c*c
                if q>r*r+1:
                    continue
                u,v=x+i+a,z+j+c
                base=68+h-(q>r*r-2)
                low=base-1
                if q>=r*r-2 and (u*7+v*3)%5 in (0,1):
                    low=max(72,low-2-(u*v+v)%4)
                for y in range(low,base+1+(q<r*r//2)):
                    if b.get(u,y,v) in (None,'air'):
                        b.set(u,y,v,leaf)


def _ru_lotus(b):
    """嘉庆重修记明言荷池。睡莲叶为游戏中相近的浮叶，散在缓水边，湖心不铺满。"""
    local_water=[q for q in b.waters if 4883<=q[0]<=4963 and q[3]>=2084]
    for x,z,r in ((4889,2106,4),(4895,2108,3),(4910,2119,5),(4921,2118,3),
                  (4945,2090,5),(4949,2096,3),(4958,2112,3),(4937,2124,3)):
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                a,c=x+i,z+j
                if i*i+j*j<=r*r and (a*c+3*i+7*j)%11<4:
                    if b.get(a,66,c) is None and any(X<=a<=U and Z<=c<=V for X,Z,U,V in local_water):
                        b.set(a,66,c,'lily_pad')


def _ru_hanbi(g):
    """图91、图208的南岸七间。重修记称楼北过桥，卷6第96页及卷570第140页均记七间两层。"""
    b=g.b
    x,z=P(1295,830)
    # 图208前后各见一道横带，进深增至16格，双面留檐步。
    g.house(1295,830,47,17,7,2,style='study',roof='xie',face='n',base=1,h=7,inside=False)
    # 楼向北。前檐廊内侧隔扇取八窗洞开之意，楼侧留给登楼梯。
    for i in PAIR:
        for j in range(5,23):
            a=x+i*j
            if b.get(a,79,z-5) in ('white_stained_glass_pane','glass_pane'):
                b.fill(a,78,z-5,a,80,z-5,'air')
                b.set(a,78,z-5,'dark_oak_fence')
        # 临水廊两侧隔一柱放坐槛。取临池凭栏之意，不堵住中间的观山位置。
        for k in (7,19):
            a=x+i*k
            b.fill(a-2,77,z-8,a+2,77,z-8,'spruce_slab')
            for j in (-2,2):
                # 两处坐槛尽头原写在檐柱础上，留原础止槛。
                if abs(a+j-x)==17:
                    b.set(a+j,77,z-8,'smooth_stone')
                else:
                    b.set(a+j,77,z-8,'dark_oak_fence')
        # 《重修如园记》八窗洞开。两山楼上中央梃间向山、池敞开。
        # 仅改上层原本就有的窗口。留心柱，槛上设上悬窗，具体扇制推拟。
        a=x+i*23
        for j in PAIR:
            c=z+j
            b.set(a,78,c,'dark_oak_slab')
            b.set(a,79,c,'air')
            b.set(a,80,c,'spruce_slab[type=top]')
            b.set(a+i,80,c,'spruce_trapdoor[half=top,facing='+('east' if i>0 else 'west')+']')
        # 屋内两边山柱之间接枋，短替随枋。不堵西梯上口。
        b.fill(a,81,z-2,a,81,z+2,'dark_oak_log[axis=z]')
        for j in PAIR:
            b.set(a,80,z+2*j,'dark_oak_stairs[half=top,facing='+('south' if j>0 else 'north')+']')
    # 御容画有记载而无画本，仅示楼下悬轴背板及收卷木轴。明间可南北对穿。
    for i in PAIR:
        b.fill(x+7+3*i,70,z+4,x+7+3*i,75,z+4,'stripped_dark_oak_log')
    b.fill(x+5,71,z+4,x+9,74,z+4,'brown_terracotta')
    b.fill(x+6,71,z+3,x+8,74,z+3,'smooth_sandstone')
    for y in (71,74):
        b.fill(x+5,y,z+3,x+9,y,z+3,'dark_oak_log[axis=x]')


def _ru_plank(b):
    """山南转翠桥。图91、208的窄口偏在榭轴东侧，向南略偏西。桥身与碑额分开取证。"""
    # 接通两水。西湾原岸仍在，桥下只通水。东侧随两段实岸换位，不留旧围石卡在水中。
    b.water(4850,2125,4858,2129)
    b.water(4859,2122,4867,2133)
    for z in (2124,2130):
        b.fill(4850,62,z,4858,67,z,'tuff')
    for x,z in ((4864,2121),(4862,2134)):
        b.fill(x-3,62,z,x+(2 if z==2121 else 3),67,z,'tuff')
        if z==2121:b.set(x+3,67,z,'stone_bricks')  # 东北角石挑出水面一格
        b.fill(x-3,68,z,x+3,68,z,'smooth_stone')
        for a in (-3,3):
            b.fill(x+a,69,z,x+a,70,z,'polished_andesite')
            b.set(x+a,71,z,'smooth_stone_slab')
    # 桥端之间十二行横板，纵材在错一格处以横枕衔接。方格的折线只为表示斜向。
    last=4864
    for z in range(2122,2134):
        x=4864-int(z>=2125)-int(z>=2131)
        b.fill(x-3,68,z,last+3,68,z,'spruce_planks')
        for i in (-3,0,3):
            b.set(x+i,67,z,'dark_oak_log[axis=z]')
        if x!=last:b.fill(x-3,67,z,last+3,67,z,'dark_oak_log[axis=x]')
        for i in PAIR:
            b.fill(x+i*3,69,z,last+i*3,69,z,'dark_oak_fence')
        last=x
    # 北头先沿柳下向西折至石磴，南岸接含碧楼前月台。
    b.fill(4855,68,2120,4865,68,2121,'andesite')
    # 保留桥面、纵梁和原接岸石。桥头铺到两端石柱之间。
    b.fill(4860,68,2135,4864,68,2137,'andesite')
    for (a,c),(u,v) in (((4924,2146),(4924,2140)),((4924,2140),(4872,2140)),
                         ((4872,2140),(4862,2136)),((4862,2136),(4856,2138))):
        for A,C in _trace(a,c,u,v):
            b.fill(A-1,68,C-1,A+1,68,C+1,'stone')
    # 原斜接段只与南北两端局部交叠，北接山磴，南端接石径，栏下不再补柱。
    for a in (4860,4864):
        b.set(a,68,2135,'smooth_stone')
    b.fill(4861,68,2135,4863,68,2136,'andesite')
    b.fill(4862,68,2119,4865,68,2120,'andesite')
    b.fill(4862,68,2121,4866,68,2121,'smooth_stone')
    b.fill(4875,68,2138,4906,68,2138,'andesite')
    for a in (4872,4881,4890,4899):
        b.fill(a,68,2139,a,68,2141,'andesite')


def _ru_east(g):
    """东山青石高约七米，南北三间朝西。两段蹬道借下方岩脊转折。"""
    b=g.b
    x,z=P(1319,813)
    # 立石分丛。沿东西向向内收脚，西坡拔起后临池看山外，主台较石笋平。
    for i,j,r,t,h in ((-12,-10,5,7,11),(-13,3,6,6,12),(-15,10,4,5,8),
                      (-9,15,5,6,10),(-5,20,5,5,7),(9,11,5,7,11),
                      (6,17,4,6,9),(9,-5,6,10,12),(-2,-16,8,6,10)):
        for a in range(-r,r+1):
            for c in range(-t,t+1):
                q=(a/r)**2+(c/t)**2
                if q>1+.1*sin(a+c):
                    continue
                m=max(1,h-round(q*q*h*.65)-int((a+j+c)%4==0))
                u,v=x+i+a,z+j+c
                b.fill(u,69,v,u,68+m,v,('andesite','stone','tuff','stone')[(a+2*c+i)%4])
                if m>6 and (a-c)%3:
                    b.fill(u,66+m,v,u,67+m,v,'tuff')
    for i in range(-11,12):
        for j in range(-16,17):
            k=max(0,abs(i)-7)+max(0,abs(j)-12)
            if k>4:
                continue
            h=82-max(0,k-1)*(1+(i+j)%2)
            m=('stone','tuff','andesite','stone')[(i//2+j//3)%4]
            b.fill(x+i,69,z+j,x+i,h,z+j,m)
            if k<2:
                b.set(x+i,h,z+j,'andesite')

    # 南麓低磴先收在西侧，至平台东折，第二段沿榭南山墙登顶。
    for j in range(13,37):
        for i in range(-9,3):
            if j>26 and i>-6 or j<23 and i<-2:
                continue
            h=68+min(6,max(0,32-j))+min(8,max(0,23-j))
            step=26<=j<=31 or 15<=j<=22
            b.fill(x+i,69,z+j,x+i,86,z+j,'air')
            if h>68:
                b.fill(x+i,68,z+j,x+i,h-1,z+j,'tuff')
            b.set(x+i,h,z+j,'andesite_stairs[facing=north]' if step else 'andesite')
            if (i in (-9,-6) and j>=27 or i in (-2,2) and j<=22) and h>68:
                b.fill(x+i,h,z+j,x+i,h+1,z+j,'stone')
    for a,c in _trace(x-7,z+36,x-4,z+44):
        b.fill(a-1,68,c-1,a+1,68,c+1,'stone')
        b.fill(a-1,69,c-1,a+1,73,c+1,'air')
    # 图208与图91东山三间沿南北长轴分段。两山开口，登磴后可回望园外。
    g.house(1319,813,23,9,3,style='study',face='w',y=83,h=7,roof='juan_xie',inside=False)
    b.fill(x-4,84,z-11,x+4,88,z+11,'air')
    for i in PAIR:
        b.fill(x-2,83,z+i*12,x+2,83,z+i*12,'andesite_stairs[facing='+('north' if i>0 else 'south')+']')
        for j in (-11,-4,4,11):
            b.fill(x+i*4,84,z+j,x+i*4,89,z+j,WOOD)
            b.set(x+i*4,84,z+j,'smooth_stone')

        for j in (-10,5):
            b.fill(x+i*4,84,z+j,x+i*4,84,z+j+5,'mangrove_fence')
            b.fill(x+i*3,84,z+j,x+i*3,84,z+j+5,'dark_oak_slab')
        b.fill(x+i*7,83,z-12,x+i*7,83,z+12,'dark_oak_fence')
        b.fill(x+i*3,84,z-11,x+i*3,88,z-11,WOOD)
        b.fill(x+i*3,84,z+11,x+i*3,88,z+11,WOOD)
    # 《名家眼中的圆明园》记东山林木葱郁。在西麓、北脊和东侧回坡栽偏冠松，
    # 避开榭前的西向视线。原有称松岩题石不明出土地，此处不另觅石题刻。
    for a,c,i in ((4997,2080,-1),(4994,2112,-1),(5030,2119,1),
                  (5016,2066,1),(5007,2115,-1)):
        y=next((h for h in range(81,68,-1) if b.get(a,h,c) not in (None,'air')),68)
        if y==68:
            b.set(a,68,c,'grass_block')
        def timber(u,v,h,U,V,H):
            b.branch(a+i*u,y+h,c+v,a+i*U,y+H,c+V,'spruce_log')
        timber(0,0,1,0,0,3)
        timber(0,0,3,2,0,6)
        timber(2,0,6,1,1,9)
        for u,v,h,r in ((-2,1,6,2),(5,-1,6,3),(2,4,8,2),(0,-2,9,2),(2,1,10,3)):
            timber(2,0,6,u,v,h)
            for j in range(-r,r+1):
                for k in range(-r,r+1):
                    q=j*j+k*k
                    if q>r*r+1:
                        continue
                    x0,z0=a+i*(u+j),c+v+k
                    for m in range(h,h+1+(q<r*r)):
                        if b.get(x0,y+m,z0) in (None,'air'):
                            b.set(x0,y+m,z0,'spruce_leaves[persistent=true]')


def _ru_west(g):
    """图91、图208可分辨两组石景。西环石内为三间房，东南小山上另见很小的多边形。"""
    b=g.b
    x,z=P(1255,805.5)
    # 三面环石，西留游廊来路，南开折口。山脚内缩、上部有斜出的挑石。
    for a,c,r,h in ((-10,-5,3,6),(-8,-9,4,8),(-3,-10,3,7),(2,-10,4,6),
                    (8,-8,4,7),(12,-3,3,5),(12,3,3,6),(9,8,4,7),
                    (4,11,3,5),(-2,11,4,6),(-8,9,3,4),(-11,6,3,5)):
        for k in range(h):
            for i in range(-r,r+1):
                for j in range(-r,r+1):
                    u=a+i+round(.8*sin(k*.7+c))
                    v=c+j
                    if abs(u)<10 and abs(v)<7 or u<-12 or v<-12 or 5<=u<=7 and v>6:
                        continue
                    if i*i+j*j<=(r-.5*sin(k*.9)-1.25*(k/h)**2)**2:
                        b.set(x+u,69+k,z+v,('stone','tuff','andesite')[(i+j//2+k//2)%3])
    g.house(1255,805.5,17,9,3,style='study',roof='juan',inside=False)
    for i in PAIR:
        b.fill(x+i*6,70,z-2,x+i*6,70,z+1,'spruce_slab')
        b.fill(x+i*7,70,z-2,x+i*7,71,z+1,DARK)
    for (a,c),(u,v) in (((0,5),(0,8)),((0,8),(6,8)),((6,8),(6,16)),
                         ((6,16),(-6,24)),((-1,8),(-11,3)),((-11,3),(-16,3))):
        for i,j in _trace(a,c,u,v):
            b.fill(x+i-1,68,z+j-1,x+i+1,68,z+j+1,'andesite')
    # 八角仅为小图判读，六角说并存，不挂名。把亭缩到东南一处独立石丛顶。
    x,z=4793,2082
    for i in range(-9,10):
        for j in range(-9,10):
            if i*i+j*j>83:
                continue
            h=74-max(0,abs(i)+abs(j)-9)
            b.fill(x+i,69,z+j,x+i,h,z+j,'stone' if i%3 else 'andesite')
            if abs(i)<=6 and abs(j)<=6:
                b.fill(x+i,75,z+j,x+i,81,z+j,'air')
    g.kiosk(1262.25,808.5,9,8,'gray',y=75,h=6)



def _ru_turn(b,x,z):
    """保留四个出口。让东侧采光口、南磴底与西洞口之间有折行的石腹。"""
    # 旧图无洞内测绘，折线与具体岩纹为拟。西口入山，北折回南再向东，
    # 中段由南磴下穿往榭北，东段顺偏向荷池的石脚开窗。
    spine=((-17,0),(-13,0),(-10,-3),(-7,-3),(-3,0),(0,0),
           (4,3),(8,3),(13,-1),(17,-3),(20,-2),(23,0),(25,0))
    north=((0,-16),(0,-12),(2,-9),(2,-6),(0,-3),(0,0))
    south=((0,0),(-2,3),(-2,6),(0,9))
    cut={}
    for trace in (spine,north,south):
        for (a,c),(u,v) in zip(trace,trace[1:]):
            for i,j in _trace(a,c,u,v):
                r=2 if (i+2*j)%11 in (0,1,2) or abs(i)+abs(j)<3 else 1
                for k in range(-r,r+1):
                    for l in range(-r,r+1):
                        if k*k+l*l>r*r+1:
                            continue
                        extent=5-max(abs(k),abs(l))+(abs(i)+abs(j)<2)
                        if abs(i)>14 or abs(j)>10:
                            extent=min(extent,4)
                        key=(i+k,j+l)
                        cut[key]=max(extent,cut.get(key,0))
    rock=('stone','tuff','andesite','stone','tuff','stone','cobblestone')
    for i in range(-15,20):
        for j in range(-12,10):
            if abs(i)>3 and abs(j)>4:
                continue
            if i>=16 and j>2 or i<-12 and abs(j)>2 or j>=8 and abs(i)>2:
                continue
            a,c=x+i,z+j
            h=cut.get((i,j),0)
            for k in range(h,7):
                b.set(a,69+k,c,rock[(i//2+j//3+k//2+round(sin(i*.7)*k/3))%7])
    for (i,j),h in cut.items():
        if not (-17<=i<=25 and -16<=j<=9):
            continue
        a,c=x+i,z+j
        b.fill(a,69,c,a,68+h,c,'air')
        b.set(a,68,c,'stone' if (i-j)%5 in (0,2) else 'andesite')
    # 两处低石眼与人行净道相错。东眼借池光，南眼看向小桥一侧，脚下留石槛。
    b.fill(x+12,71,z-7,x+22,72,z-6,'air')
    b.fill(x+15,71,z-6,x+16,72,z-3,'air')
    b.fill(x-7,71,z+5,x-6,72,z+16,'air')
    b.fill(x-6,71,z+5,x-2,72,z+6,'air')
    # 石肋靠近东口向水际歪出，构成凹进的坐石和向外转折的观水口。
    for j in (-3,3):
        b.fill(x+20,69,z+j,x+22,69,z+j,'andesite')
        b.fill(x+21,70,z+j,x+22,72,z+j,'stone')
        b.fill(x+20,73,z+j,x+21,74,z+j,'tuff')
    b.fill(x+18,69,z+1,x+20,69,z+1,'andesite_slab')
    b.fill(x+16,69,z+1,x+17,71,z+1,'tuff')
    # 西折处只开腰窗，不增加第五个出口。高处石缝向北收窄，避开榭台。
    b.fill(x-12,71,z-12,x-11,73,z-3,'air')
    b.fill(x-11,72,z-17,x-10,73,z-10,'air')
    b.fill(x-12,74,z-8,x-12,77,z-5,'air')
    for i,j in ((-13,1),(-8,-4),(2,-7),(4,2),(12,1),(17,-4)):
        if cut.get((i,j),0)>=3:
            b.set(x+i,69,z+j,'andesite_slab')
    # 南磴两侧以断续的陪石收脚，不在正面筑通长扶墙。
    for i in PAIR:
        for j,h in ((14,9),(15,8),(16,8),(17,7),(18,6),(20,4),(21,3),(22,2)):
            b.fill(x+i*3,69,z+j,x+i*3,68+h,z+j,'tuff' if j%3 else 'stone')
            if j in (16,20,21):
                b.set(x+i*3,69+h,z+j,'andesite_slab')


def _ru_yanqing_frame(g):
    """卷5图208、卷0图91与卷152第197—198页。五个宽间与两翼窄格合读，三卷南北相连。"""
    b=g.b
    x=4924
    cols=(-21,-18,-11,-4,4,11,18,21)
    rows=(2034,2046,2058,2070)
    wood='stripped_warped_stem'
    paint='dark_prismarine'
    cross='spruce_log[axis=x]'
    tie='spruce_log[axis=z]'
    # 原南月台、匾额、北侧泊岸均不动。北面大方框无分间，按露台接码头。
    b.fill(x-22,69,2033,x+22,70,2071,STONE)
    b.fill(x+20,68,2033,x+22,68,2033,STONE)
    b.fill(x-22,71,2033,x+22,71,2071,'smooth_stone')
    b.fill(x-21,71,2034,x+21,71,2070,PAVING)
    b.fill(x-18,71,2037,x+18,71,2067,'spruce_planks')
    b.fill(x-11,69,2029,x+11,70,2033,STONE)
    b.fill(x-11,71,2029,x+11,71,2033,'smooth_stone')
    for j in range(3):
        v=2029+j
        b.fill(x-5,69+j,v,x+5,71,v,'air')
        b.fill(x-5,69+j,v,x+5,69+j,v,'stone_brick_stairs[facing=south]')
        for s in PAIR:
            b.fill(x+s*6,69,v,x+s*6,69+j,v,'polished_diorite')
            a=x+s*(14-j)
            b.fill(a,69,2030,a,69+j,2032,STONE)
            b.fill(a,69+j,2030,a,69+j,2032,'stone_brick_stairs[facing='+('east' if s<0 else 'west')+']')
    # 东侧泊岸比西边低一格，沿三行阶宽下接。踏脚和阶底不入水。
    b.fill(x+14,68,2030,x+14,68,2032,STONE)
    b.fill(x+15,68,2030,x+15,68,2032,'stone_brick_stairs[facing=west]')
    # 西廊尽头原有两级落差，接到西侧窄间。收住低檐，让上层通道直达隔扇。
    for a,h in ((4901,70),(4902,71)):
        b.fill(a,69,2042,a,h,2046,STONE)
        b.fill(a,h,2043,a,h,2045,'stone_brick_stairs[facing=east]')
        b.fill(a,75,2042,a,75,2046,'deepslate_tiles')
        b.set(a,76,2044,'polished_deepslate')
        b.set(a,74,2042,cross)
        b.set(a,74,2046,cross)
        for c in (2042,2046):
            b.set(a,75,c,'deepslate_tile_slab')
    for a in cols:
        u=x+a
        b.fill(u,81,2034,u,81,2070,tie)
        for c in rows:
            b.set(u,72,c,'polished_diorite')
            b.fill(u,73,c,u,79,c,wood)
            b.set(u,80,c,paint)
            for i in PAIR:
                b.set(u+i,80,c,'spruce_stairs[half=top,facing='+('east' if i<0 else 'west')+']')
    for c in rows:
        b.fill(x-21,81,c,x+21,81,c,cross)
    # 三道卷棚间落槽。山面各收一列深色边瓦，檐外挑两格，卷顶不置高正脊。
    for c in range(2032,2073):
        r=min(abs(c-v) for v in (2040,2052,2064))
        h=(7,7,6,5,4,3,2,1,0)[r]
        top=81+h//2
        for a in range(-23,24):
            u=x+a
            if a in cols and top>82 and 2034<=c<=2070:
                b.fill(u,82,c,u,top-1,c,
                       'stripped_spruce_log' if abs(a)==21 else tie)
            if abs(a)==21 and top>82:
                b.fill(u,82,c,u,top-1,c,'white_terracotta')
            if r in (0,3,6) and top>81:
                b.set(u,top-1,c,cross)
            mat='polished_deepslate' if abs(a)>=22 or c in (2046,2058) else 'deepslate_tiles'
            b.set(u,top,c,mat)
            if h%2:
                b.set(u,top+1,c,'polished_deepslate_slab' if abs(a)>=22 else 'deepslate_tile_slab')
    # 南北檐各有一道窄带，内檐按五间。池面开明间、次间留对扇取景，背湖侧收窄。
    for s in PAIR:
        c=2052+s*15
        b.fill(x-18,80,c,x+18,80,c,cross)
        b.fill(x-18,81,c,x+18,81,c,paint)
        for a in cols[1:-1]:
            u=x+a
            b.set(u,72,c,'smooth_stone')
            b.fill(u,73,c,u,79,c,wood)
        for a in range(-17,18):
            u=x+a
            n=abs(a)
            if a in cols:continue
            b.set(u,79,c,'dark_oak_fence')
            b.set(u,78,c,DARK)
            if n<=2:
                continue
            if n in (3,7,14):
                b.fill(u,72,c,u,77,c,'stripped_dark_oak_log')
                continue
            b.set(u,72,c,'stripped_spruce_log[axis=x]')
            if s>0 and n in (8,9,10):
                b.set(u,77,c,'spruce_trapdoor[half=top,facing=south,open=false]')
            else:
                b.set(u,73,c,'spruce_planks')
                b.fill(u,74,c,u,77,c,'white_stained_glass_pane')
        for i in PAIR:
            a=x+21*i
            v=2055+s*3
            b.fill(a,72,v-5,a,72,v-1,'dark_oak_fence')
            b.fill(a-i,72,v-5,a-i,72,v-1,'spruce_slab')
            for d in (11,18):
                u=x+d*i
                v=2052+18*s
                b.set(u,80,v+s,paint)
                b.set(u,80,v+2*s,'spruce_stairs[half=top,facing='+('north' if s>0 else 'south')+']')
        for v in (2040,2052,2064):
            # 两侧各一盏。吊点避开明间对景。
            a=x+11*s
            b.set(a,80,v,paint)
            b.set(a,79,v,'lantern[hanging=true]')
    for i in PAIR:
        # 东西狭间作檐下通路，东西两侧隔墙各开前后两处，卷与卷之间留通道。
        a=x+18*i
        for v in range(2038,2067):
            if v in rows:continue
            b.set(a,79,v,paint)
            b.set(a,80,v,tie)
            if 2043<=v<=2045 or 2062<=v<=2064:
                b.set(a,78,v,'dark_oak_fence')
            elif v in (2042,2061,2065):
                b.fill(a,72,v,a,78,v,'stripped_dark_oak_log')
            else:
                b.fill(a,72,v,a,73,v,STONE)
                b.fill(a,74,v,a,78,v,'white_terracotta' if 2047<=v<=2057 else 'white_stained_glass_pane')
        # 侧面窄格和开敞的前廊在转角贯通。
        a=x+21*i
        b.fill(a,80,2035,a,80,2069,tie)
        for v in (2040,2052,2064):
            b.fill(a,72,v,a,79,v,wood)
            b.set(a,72,v,'smooth_stone')


def _ru_yanqing(b,x,z):
    """卷570第140页引延清堂藏两种册页及道光年膳事。柜案和坐具位置为推定。"""
    for i in PAIR:
        # 两尽间分别置函。夹板、函套取不同宽高和厚薄，不摹画不题刻。
        a=x+17*i
        for k in (-9,-4,1):
            b.fill(a,72,z+k,a,77,z+k,'stripped_dark_oak_log')
        b.fill(a+i,72,z-9,a+i,77,z+1,'spruce_planks')
        for k in (-8,-3):
            for h in (72,74,76):
                b.fill(a, h,z+k,a,h,z+k+3,DARK)
            if i<0:
                for h in (73,75):
                    b.fill(a,h,z+k,a,h,z+k+3,'blue_terracotta')
                    b.set(a,h,z+k+2,'light_gray_terracotta')
            else:
                for h in (73,75):
                    b.fill(a,h,z+k,a,h,z+k+3,'smooth_sandstone_slab')
                    b.set(a,h,z+k,'brown_terracotta')
        # 两翼矮案可近观，书函和平摊的素面册页分别对照。中间留出往北码头的路径。
        a=x+14*i
        for j in (-7,-3):
            b.fill(a-1,72,z+j,a+1,72,z+j,'dark_oak_fence')
        b.fill(a-1,73,z-7,a+1,73,z-3,'dark_oak_slab[type=top]')
        b.fill(a-1,74,z-7,a+1,74,z-7,'blue_carpet' if i<0 else 'brown_carpet')
        b.fill(a-1,74,z-6,a+1,74,z-4,'smooth_quartz_slab')

        # 朝池的起居榻，与后部书案留开。座前小几两端可通，中央明间不放屏障。
        a=x+i*9
        v=z+2
        b.fill(a-3,72,v+1,a+3,72,v+3,DARK)
        b.fill(a-3,73,v+1,a+3,74,v+1,'stripped_dark_oak_log')
        b.fill(a-2,73,v+2,a+2,73,v+2,'dark_oak_stairs[facing=north]')
        b.fill(a-2,73,v+3,a+2,73,v+3,'brown_carpet')
        for k in (-2,2):
            b.set(a+k,72,v+6,'dark_oak_fence')
        b.fill(a-2,73,v+6,a+2,73,v+6,'dark_oak_slab')


def _ru_creek_return(b):
    """如园西院北溪。重修记回程过溪桥，非翠微亭东跨方沼的小石桥。"""
    # 准底北五间以东明段。图208越岭处为虚线，只收进山根，不掘穿北岭。
    # 溪底取一层浅水，岸脚随石折，不把两岸的砌石铺满溪底。
    for z in range(2040,2081):
        left=4721+(z in (2040,2041,2079,2080))-(2052<=z<=2058)
        right=4724-(z in (2040,2080))+(z in (2046,2047,2048,2074,2075,2076))
        b.water(left,z,right,z)
        for x in range(left,right+1):
            b.set(x,64,z,('tuff','stone','gravel','clay','stone')[(x*3+z*z+z)%5])
        for x,i in ((left-1,-1),(right+1,1)):
            h=(z*z+3*z+7*i)%13
            for y in range(65,69):
                b.set(x,y,z,('stone','andesite','tuff','andesite','cobblestone')[(h+y)%5])
            if z not in range(2063,2072) and h in (0,1,3,7,9):
                b.set(x,69,z,'andesite_slab' if h<7 else 'tuff')
                b.set(x+i,68,z,'stone')
    # 北口石阴与南头圆收。暗口只示进深，不作闸楼或外湖明渠。
    for x in range(4719,4728):
        h=72-abs(x-4723)//2+(x%3==0)
        b.fill(x,65,2038,x,h,2039,'tuff' if x%2 else 'stone')
        b.fill(x,69 if x in (4722,4723) else 68,2040,x,h-1,2040,'andesite')
        b.fill(x,65,2081,x,68,2081,'stone' if x%3 else 'andesite')
    for x in (4720,4725):
        b.fill(x,69,2041,x,70,2042,'tuff')
        b.set(x,71,2041,'andesite_slab')
    for x,z,h in ((4718,2040,1),(4719,2042,2),(4719,2044,1),(4727,2039,2),
                  (4728,2040,1),(4726,2043,1),(4727,2044,1),(4726,2046,1)):
        b.fill(x,66,z,x,68+h,z,'tuff')
        if h==2:
            b.set(x,69+h,z,'stone_slab')
    # 一跨拟作微起石面，肩石各承一端，桥下不打墩。旧樱仍在桥东南。
    b.fill(4717,68,2066,4736,68,2068,'andesite')
    b.fill(4717,68,2068,4718,68,2085,'andesite')
    b.fill(4721,68,2065,4724,68,2069,'stone_bricks')
    b.fill(4721,69,2065,4724,69,2069,'smooth_stone')
    for x,face in ((4720,'east'),(4725,'west')):
        b.fill(x,66,2065,x,68,2069,'stone_bricks')
        b.fill(x,69,2066,x,69,2068,'stone_brick_stairs[facing='+face+']')
        for z in (2065,2069):
            b.fill(x,69,z,x,70,z,'polished_andesite')
            b.set(x,71,z,'smooth_stone_slab')
            b.set(x,68,z,'smooth_stone')
    for z in (2065,2069):
        b.fill(4721,70,z,4724,70,z,'polished_andesite_slab')
    # 从北廊柱间出折向南下磴。斜墙从三间屋后顺山脚接到西檐柱，不截廊。
    b.fill(4734,68,2061,4736,68,2066,'andesite')
    b.fill(4734,69,2061,4745,69,2063,'stone_bricks')
    b.fill(4734,69,2064,4736,69,2064,'andesite_stairs[facing=north]')
    for x,z,h in ((4730,2058,2),(4731,2059,3),(4732,2058,4),(4733,2059,2),
                  (4733,2061,1),(4737,2059,2),(4738,2060,1),(4740,2058,3),
                  (4741,2059,2),(4742,2060,1),(4739,2065,1),(4740,2065,2)):
        b.fill(x,68,z,x,67+h,z+1,'tuff' if x%2 else 'andesite')
        b.set(x,68+h,z,'andesite_slab')
    turn=((4719,2082),(4728,2082),
          (4731,2082),(4731,2081),(4734,2081),(4734,2079),(4737,2079),
          (4737,2077),(4740,2077),(4740,2074),(4742,2074),(4742,2071),
          (4744,2071),(4744,2068),(4745,2068),(4745,2065))
    for (x,z),(X,Z) in zip(turn,turn[1:]):
        b.fill(x,68,z,X,69,Z,'stone_bricks')
        b.fill(x,70,z,X,72,Z,'white_terracotta')
        b.fill(x,73,z,X,73,Z,'deepslate_tiles')
        b.fill(x,74,z,X,74,Z,'deepslate_tile_slab')
    b.fill(4719,70,2083,4719,72,2084,'white_terracotta')
    b.set(4719,73,2083,'deepslate_tiles')
    b.fill(4728,70,2083,4728,72,2083,'white_terracotta')
    b.set(4728,73,2083,'deepslate_tiles')
    # 西折处的便门据回亭游序和后出复原画推置，沿用旧檐，保留西侧长墙。
    b.fill(4717,69,2085,4718,71,2085,'air')
    b.fill(4717,72,2085,4718,72,2085,'dark_oak_log[axis=x]')
    for x in (4716,4719):
        b.fill(x,70,2085,x,72,2085,'stripped_dark_oak_log')


def _ru_west_boundary(b):
    """图91西门、池西小屋及向南接墙的一笔。过街楼不在这道支墙上。"""
    # 门外原石路止于转角。收窄到踏步宽度，门里同高的两段台面接平。
    b.fill(4653,68,2103,4657,68,2105,'andesite')
    b.fill(4673,69,2103,4673,69,2105,'polished_andesite')

    # 西门沿用原三跨。去掉穿进明间的墙帽，改以木枋搭在两边门框上。
    # 左右仍为实隔，木框色、门簪和梁架细节推拟。原如園额及前后柱不动。
    b.fill(4667,73,2099,4669,74,2109,'air')
    b.fill(4668,74,2099,4668,74,2109,'dark_oak_log[axis=z]')
    for side in PAIR:
        z=2104+2*side
        b.fill(4668,70,z,4668,73,z,'stripped_mangrove_log')
        b.set(4668,70,z,'smooth_stone')
        b.fill(4666,74,z,4670,74,z,'dark_oak_log[axis=x]')
        b.fill(4668,73,z+side,4668,73,z+3*side,'stripped_spruce_log[axis=z]')
        b.set(4668,75,2104+side,'stripped_dark_oak_log[axis=x]')
        for x in (4667,4669):
            b.fill(x,70,z,x,72,z,'mangrove_planks')
            b.set(x,73,z,'dark_oak_log[axis=x]')
            b.set(x,71,z,'stripped_mangrove_log[axis=x]')

    # 小屋西山墙比洞门西抱框向东退两格。收在原角柱外，不闯北阶和悬灯。
    # 原外侧可过的一格只接顶，不堵穿行。斜径收窄至原铺头。
    b.fill(4679,68,2117,4680,68,2124,'polished_andesite')
    b.set(4681,68,2117,'polished_andesite')
    b.set(4680,73,2117,'polished_deepslate')
    b.set(4680,74,2117,'deepslate_tile_slab')
    for x,z in ((4680,2118),(4681,2118),(4681,2119)):
        b.set(x,69,z,'stone_bricks')
        b.fill(x,70,z,x,72,z,'white_terracotta')
        b.set(x,73,z,'deepslate_tiles')
        if (x,z)!=(4681,2119):
            b.set(x,74,z,'deepslate_tile_slab')

    # 图91 X1943、图208 X314，从西角柱南接园界。
    # 在地面抬高处叠一级，止在现有宫墙基脚，不改红墙和墙外水道。
    for z in range(2136,2201):
        y=70 if 2159<=z<=2188 or z==2200 else 69
        if z!=2136:
            b.set(4682,y,z,'polished_andesite' if z==2200 else 'stone_bricks')
        b.fill(4682,y+1,z,4682,y+3,z,'white_terracotta')
        b.set(4682,y+4,z,'deepslate_tiles')
        if z!=2136:
            b.set(4682,y+5,z,'deepslate_tile_slab')

    # 门内正路和亭前南北路斜接。补齐两个铺头间的三角草缝。
    for z,x in ((2103,4702),(2104,4701),(2105,4699)):
        b.fill(x,68,z,4702,68,z,'andesite')

    # 桥东横廊台向北对旧三格甬道。补下阶，桥栏、两头望柱和旧东折廊原位。
    b.fill(4739,68,2108,4739,68,2113,'polished_andesite')
    b.fill(4737,69,2113,4739,69,2113,'stone_brick_stairs[facing=south]')


def _ru_west_path(g):
    """嘉庆《重修如园记》西门、翠微亭与方沼小石桥。保留旧岸及两侧房基。"""
    b=g.b
    # 翠微亭外从短墙尽端折向东，经桥北转入廊。中央十五格水面不立墩。
    for a in range(4713,4736):
        d=abs(a-4724)
        y=70 if d<=5 else 69 if d<=9 else 68
        step=d in (5,9)
        h=67 if d>=8 else 68 if d>=4 else 69
        b.fill(a,h,2114,a,y-1,2118,'stone_bricks')
        for c in (2114,2118):
            b.set(a,h,c,'polished_andesite')
            b.set(a,y,c,'smooth_stone')
            if d in (11,7,0):
                b.set(a,y+1,c,'polished_diorite')
                b.set(a,y+2,c,'diorite_slab')
            else:
                b.set(a,y+1,c,'diorite_wall')
        facing='east' if a<4724 else 'west'
        b.fill(a,y,2115,a,y,2117,'stone_brick_stairs[facing='+facing+']' if step else 'smooth_stone')
        if d in (3,7):
            b.fill(a,h-1,2114,a,h-1,2118,'smooth_stone_slab[type=top]')
    # 两岸接路，西道随池腰收放。三步小磴只为亲水，不据遗址南码头复制作泊位。
    for path in (((4678,2104),(4697,2104),(4704,2099)),
                 ((4704,2099),(4704,2107),(4711,2116),(4712,2116)),
                 ((4736,2116),(4737,2110),(4737,2103)),
                 ((4695,2118),(4706,2118),(4711,2116)),
                 ((4706,2118),(4705,2125),(4706,2134),(4705,2138),(4691,2138))):
        for p,q in zip(path,path[1:]):
            for a,c in _trace(*p,*q):
                b.fill(a-1,68,c-1,a+1,68,c+1,'andesite')
    # R107 方沼小石桥。三格通道贯到东廊阶下，桥首用一条压顶收住两侧望柱。
    # 斜岸东南比东北多出三格，贴原石脚落座，保留下部不齐的水线。
    for a in (4712,4736):
        b.fill(a,68,2114,a,68,2118,'polished_andesite')
    for a in (4713,4735):
        b.fill(a,68,2115,a,68,2117,'smooth_stone')
    for c in (2114,2118):
        b.set(4712,69,c,'polished_diorite_slab')
    for c,a in enumerate((4732,4733,4733,4734,4735),2114):
        b.set(a,67,c,'polished_andesite')
        b.set(4713,67,c,'polished_andesite')
    for x in range(4707,4710):
        y=68-(x-4707)
        b.fill(x,63,2124,x,y-1,2126,'tuff')
        b.fill(x,y,2124,x,y,2126,'stone_brick_stairs[facing=west]')
        b.fill(x,y+1,2124,x,69,2126,'air')
    for z in (2123,2127):
        b.fill(4707,66,z,4709,68,z,'andesite')
    b.fill(4679,69,2103,4679,69,2105,'stone_brick_stairs[facing=west]')
    b.fill(4736,69,2103,4738,69,2103,'stone_brick_stairs[facing=north]')
    # 西门题额与翠微亭题名据卷152第197页。内院西墙不再穿入临池翼室。
    b.fill(4665,75,2102,4665,75,2106,'black_terracotta')
    b.plaque(4664,75,2104,'如園',facing='west')
    b.fill(4703,74,2096,4705,74,2096,'dark_prismarine')
    b.plaque(4704,74,2097,'翠微亭')
    # 桥北临廊的一间朝南低窗。从室内看水面，侧门向东再转过廊下。
    b.fill(4721,71,2100,4727,73,2100,'light_gray_stained_glass_pane')
    for a in (4721,4724,4727):
        b.fill(a,71,2100,a,73,2100,WOOD)
    b.fill(4721,70,2099,4727,70,2099,'dark_oak_slab[type=top]')
    b.fill(4723,70,2097,4725,70,2097,'spruce_stairs[facing=north]')
    b.fill(4721,70,2085,4726,70,2087,'spruce_planks')
    b.fill(4722,71,2085,4725,71,2086,'light_gray_carpet')
    b.fill(4723,70,2088,4724,70,2088,'spruce_stairs[facing=north]')
    b.fill(4727,70,2085,4727,72,2088,'bookshelf')
    b.fill(4720,70,2089,4721,73,2089,'spruce_planks')
    b.fill(4726,70,2089,4727,73,2089,'spruce_planks')
    b.fill(4721,74,2089,4727,74,2089,'dark_oak_log[axis=x]')
    # 嘉庆记西院南书屋外的疏竹。留出南阶、窗前和斜池岸边踏脚。
    for x,z in ((4680,2139),(4687,2142),(4702,2141)):
        for i,j,n in ((0,0,8),(-1,1,6),(2,1,7),(1,-1,5),(-2,-1,5)):
            a,c=x+i,z+j
            # 西山墙南接支墙，沿墙外移一枝，留住原竹丛。
            if (a,c)==(4682,2140):
                b.set(a,68,c,'grass_block')
                a-=1
            b.set(a,68,c,'grass_block')
            for k in range(n):
                tip='large' if k>=n-2 else 'small' if k==n-3 else 'none'
                b.set(a,69+k,c,'bamboo[age=1,leaves='+tip+',stage='+str(int(k==n-1))+']')


def _ru_rock_walk(g):
    """西山小亭与三间屋为两处。西口上磴，折北登亭。石山以东沿池北沿转入西洞。"""
    b=g.b
    # 亭址取两图同现的独立石丛，不沿用三间屋基作亭基。角数未定。
    # 岩趾随磴收放，起步藏在低石后面。小山面南向西各有一叠危石。
    for x,z,r,t,h in ((4786,2088,4,3,5),(4789,2088,3,3,5),(4791,2093,4,2,4),
                      (4796,2091,3,3,6),(4798,2088,4,3,7),(4784,2094,3,2,2),
                      (4781,2086,3,4,4),(4797,2095,2,2,2)):
        for k in range(h):
            for i in range(-r,r+1):
                for j in range(-t,t+1):
                    if (i/r)**2+(j/t)**2>1-.5*(k/h)**2+.11*sin(i+j):
                        continue
                    a=x+i+round(sin(z+k*.7))
                    c=z+j
                    b.set(a,69+k,c,('stone','andesite','tuff','stone')[(a//2+k//2+c//3)%4])
    # 东上三级，留折台。向北再升四级接南口。落脚处避免堆山与后廊碰头。
    for a in range(4781,4795):
        y=69+min(3,max(0,a-4785))
        block='andesite_stairs[facing=east]' if 4786<=a<=4788 else 'stone'
        if y>=70:
            b.fill(a,68,2090,a,y-2,2092,'tuff')
        b.fill(a,y-1,2090,a,y-1,2092,block)
        b.fill(a,y,2090,a,78,2092,'air')
    for k in range(4):
        c=2089-k
        b.fill(4792,69,c,4794,71+k,c,'stone')
        b.fill(4792,72+k,c,4794,72+k,c,'andesite_stairs[facing=north]')
        b.fill(4792,73+k,c,4794,78,c,'air')
    for a in (4789,4797):
        b.fill(a,76,2081,a,76,2083,'mangrove_fence')
    # 两侧石缝半透，可月亭遗址照片不能唯一证实此亭的角数或题名。
    b.fill(4795,73,2091,4799,74,2091,'air')
    b.fill(4795,74,2090,4800,74,2090,'air')
    # 原大跨石券撤后，仍从既有西路、山亭走到洞口。弯道避开池岸。
    for path in (((4730,2092),(4738,2092),(4744,2087),(4750,2087),(4756,2094)),
                 ((4751,2107),(4766,2096),(4784,2099),(4801,2096)),
                 ((4770,2086),(4777,2091),(4781,2091)),
                 ((4777,2091),(4777,2098)),
                 ((4801,2096),(4805,2096),(4813,2087),(4818,2077),(4826,2072),
                  (4832,2072),(4835,2082),(4834,2096),(4839,2096))):
        for p,q in zip(path,path[1:]):
            for a,c in _trace(*p,*q):
                b.fill(a-1,68,c-1,a+1,68,c+1,'andesite')
    # 侧阶已随折廊移至 X4745。


def _ru_grotto(g):
    """嘉庆记四达的次序与池山关系。折洞断面、坐石与偏窗皆推定。"""
    b=g.b
    # 西湾退去高券后，池岸按每列旧水界收脚。北来石径可贴内岸到西洞。
    for z in range(2088,2105):
        xs=[a for a,c,u,v in b.waters if a==u and 4800<=a<=4850 and c<=z<=v]
        if not xs:
            continue
        for a in (min(xs)-1,max(xs)+1):
            b.fill(a,66,z,a,67,z,'stone' if z%3 else 'andesite')
            b.set(a,68,z,'andesite' if z%4 else 'tuff')
    x,z=4856,2096
    def rib(i,j,h,k,block):
        b.fill(x+i,69+h,z+j,x+i,69+k,z+j,block)
    # 西口侧身入，左右石脚相错，左壁一缝引光。顶压一层半石，游步过后才见分岔。
    for i,j,h,k,block in (
            (-19,-2,0,3,'tuff'),(-18,-2,0,5,'andesite'),(-18,-1,4,5,'andesite'),
            (-17,2,0,4,'tuff'),(-17,1,3,4,'stone'),(-16,1,4,5,'stone'),
            (-16,-2,3,5,'stone'),(-15,-1,3,4,'andesite'),(-15,0,4,5,'stone'),
            (-14,1,3,4,'tuff'),(-13,2,0,4,'tuff'),(-13,1,0,1,'stone'),
            (-12,0,2,4,'andesite'),(-12,1,1,4,'tuff'),(-11,-4,4,5,'andesite'),
            (-7,-5,0,2,'tuff'),(-6,-4,3,5,'andesite'),(-4,-3,4,5,'tuff'),
            (-2,-2,3,5,'andesite'),(-2,-1,4,5,'stone'),(2,0,4,5,'tuff'),
            (2,4,0,1,'tuff'),(5,1,3,5,'andesite'),(7,1,0,3,'stone'),
            (9,4,2,5,'tuff'),(10,4,0,4,'stone'),(10,3,3,4,'andesite')):
        rib(i,j,h,k,block)
    for i,j,h in ((-17,0,4),(-15,0,3),(-12,0,1),(-6,-4,2),(-2,-1,3),
                  (2,0,3),(5,1,2),(10,3,2)):
        b.set(x+i,69+h,z+j,'andesite_slab[type=top]')
    # 东口两石相倚，远处东山与池面分上下两层。向南偏出一处低坐石。
    for i,j,h,k,block in (
            (17,-6,0,5,'andesite'),(18,-5,0,5,'tuff'),(19,-5,0,6,'stone'),
            (20,-4,0,5,'andesite'),(20,-3,3,5,'stone'),(20,-2,4,5,'stone'),
            (21,-3,0,5,'tuff'),(21,-2,4,4,'tuff'),(21,-1,4,4,'andesite'),
            (21,0,4,5,'stone'),(21,1,3,5,'andesite'),(21,2,2,5,'tuff'),
            (21,3,0,4,'tuff'),(22,2,0,3,'stone'),(22,1,3,4,'andesite'),
            (23,-3,0,3,'andesite'),(23,-2,0,0,'stone'),(24,-3,0,1,'stone')):
        rib(i,j,h,k,block)
    b.fill(x+20,69,z-2,x+22,72,z-2,'air')
    b.fill(x+19,69,z+1,x+20,69,z+1,'smooth_stone_slab')
    b.fill(x+18,69,z+2,x+20,70,z+2,'andesite')
    b.fill(x+21,72,z-1,x+21,72,z,'andesite_slab[type=top]')
    b.set(x+22,71,z+1,'andesite_slab[type=top]')
    # 脚下见天然粗石与旧磴相间，东口接随岸小路。南向磴下另有低眼望桥。
    for i,j in ((-15,0),(-14,0),(-9,-3),(-8,-3),(-7,-3),(0,-8),(0,-7),
                (0,0),(1,0),(6,3),(7,3),(14,-2),(15,-2),(20,0),(22,0),(25,0)):
        b.set(x+i,68,z+j,'polished_andesite')
    b.fill(x+3,70,z+15,x+4,71,z+16,'air')
    b.fill(x+3,72,z+15,x+4,72,z+16,'stone')
    b.fill(x+4,69,z+15,x+4,69,z+16,'tuff')


def _ru_folded_steps(g):
    """图208西北石丛。小亭自南侧攀登，北出下磴西折，和环石三间屋保持两处。"""
    b=g.b
    x,z=4793,2082
    # 岩脚分三脉，亭下大石用向内倾叠的石片承住。保留亭东南原有斜石眼。
    for a,c,r,w,h,lean in ((-8,-2,4,4,6,2),(-6,-5,3,4,7,-1),(3,-8,4,4,8,1),
                           (-4,-9,4,3,6,1),(-7,-10,3,3,4,0),(-10,-6,3,2,3,-1),
                           (8,3,4,2,7,1),(-6,4,3,3,7,0)):
        for k in range(h):
            for i in range(-r,r+1):
                for j in range(-w,w+1):
                    if (i/r)**2+(j/w)**2>1.05-.45*(k/h)**3+.08*sin(a+c+j):
                        continue
                    p=x+a+i+round(lean*k/h)
                    v=z+c+j
                    # 在环石屋与亭山之间让出两格折道，不让石脚横截落步处。
                    if 4779<=p<=4784 and 2074<=v<=2075 or p==4780 and 2076<=v<=2080:
                        continue
                    if v>=2090 or b.get(p,69+k,v) not in (None,'air'):
                        continue
                    b.set(p,69+k,v,('stone','andesite','stone','tuff')[(i//2+k//3+c+j//3)%4])
    # 亭北原三步宽的出阶下接一平台。折西下六级，绕石脚向南，回到环石屋的南径。
    for i in range(-9,2):
        for j in (-9,-8,-7):
            p=x+i
            v=z+j
            y=min(74,76+i) if i>=-8 else 68
            if y>69:
                b.fill(p,69,v,p,y-1,v,'stone')
            b.fill(p,y+1,v,p,79,v,'air')
            b.set(p,y,v,'andesite_stairs[facing=east]' if -7<=i<=-2 else 'andesite')
    for i in range(-7,2):
        y=min(74,76+i)
        for j in (-10,-6):
            if j==-6 and i>=-1:
                continue
            b.fill(x+i,y-1,z+j,x+i,y+1,z+j,'tuff' if i%2 else 'andesite')
    for i,j,h in ((-3,-11,5),(-4,-11,6),(-5,-11,3),(-7,-11,2),(1,-10,8),(2,-8,7)):
        b.fill(x+i,69,z+j,x+i,68+h,z+j,'stone')
    trail=((4785,2074),(4779,2074),(4779,2081),(4777,2082),(4777,2091))
    for f,t in zip(trail,trail[1:]):
        for a,c in _trace(*f,*t):
            for i in (-1,0,1):
                if b.get(a+i,69,c) in (None,'air'):
                    b.set(a+i,68,c,'andesite' if (a+c+i)%4 else 'stone')
    # 图91和图208西北石丛中小亭。东西对边约八格，八角仍取旧拟。
    # 外圈四个斜面随柱折收。东南肩曾被后铺山石盖住，压边仍落在原有石托上。
    for i in PAIR:
        for j in PAIR:
            for a,c in ((4,3),(3,4),(3,3)):
                b.set(x+i*a,75,z+j*c,'smooth_stone')
                b.set(x+i*a,76,z+j*c,'mangrove_fence' if a!=c else 'mangrove_planks')
            for a,c in ((4,2),(2,4)):
                u,v=x+i*a,z+j*c
                b.set(u,75,v,'polished_diorite')
                b.set(u,76,v,'smooth_stone')
            # 两翼从直槛转入短斜面。连座、搭角与枋下做法属推拟，南北出入各留三格。
            b.set(x+i*3,76,z+j*2,'spruce_slab')
            b.set(x+i*2,76,z+j*3,'spruce_slab')
            b.set(x+i*3,79,z+j*3,'dark_oak_slab[type=top]')
            for a,c,d in ((4,3,'west' if i<0 else 'east'),(3,4,'north' if j<0 else 'south')):
                b.set(x+i*a,79,z+j*c,'spruce_stairs[half=top,facing='+d+']')
        for j in (-1,0,1):
            b.set(x+i*4,75,z+j,'smooth_stone')
            b.set(x+i*3,76,z+j,'spruce_slab')
            b.set(x+i*2,75,z+j,'polished_andesite')
            b.set(x+j,75,z+i*2,'polished_andesite')
        for j in PAIR:
            b.set(x+i*4,79,z+j,'dark_oak_stairs[half=top,facing='+('north' if j<0 else 'south')+']')
            b.set(x+j,79,z+i*4,'dark_oak_stairs[half=top,facing='+('west' if j<0 else 'east')+']')


def _ru_crag(b,x,z):
    """图91、208。清瑶榭在大石岩顶。按榭柱补足承台，以山石错缝收分，洞内曲折为拟。"""
    # 上榭下洞。既有折洞净空至多六格，洞顶以上叠三段错动的岩层。
    # 最上段连成台基，外缘断作数片，其下岩脚按洞肩伸缩，不以细柱穿过洞路。
    palette=('stone','andesite','tuff','stone','stone','andesite')
    def spur(a,c,rx,rz,y0,y1,dx,dz):
        for y in range(y0,y1+1):
            q=(y-y0)/(y1-y0)
            u=a+round(dx*q)
            v=c+round(dz*q)
            for i in range(-rx,rx+1):
                for j in range(-rz,rz+1):
                    if (i/rx)**2+(j/rz)**2>1.12-.36*q+.1*sin(i+j+c):
                        continue
                    p=x+u+i
                    s=z+v+j
                    if (abs(p-x)<=2 and s>=z+10) or b.get(p,y,s) not in (None,'air'):
                        continue
                    b.set(p,y,s,palette[((u+i)//2+(v+j)//4+(y+a)//4)%6])
    for spec in ((-8,-10,4,4,75,82,2,1),(5,-11,5,4,75,82,0,2),
                 (8,-7,4,4,75,83,1,1),(9,-2,4,3,75,82,0,1),
                 (9,6,5,6,75,82,-2,1),(-9,5,3,6,75,82,1,0),
                 (-5,10,5,4,75,82,0,-2),(5,10,3,4,75,82,1,-1)):
        spur(*spec)
    for i in range(-8,9):
        for j in range(-10,10):
            # 两山墙下与四隅同高收头，北端加一格使夹道能绕行。
            for y in range(75,83):
                if b.get(x+i,y,z+j) in (None,'air'):
                    b.set(x+i,y,z+j,palette[(i//4+(j+y//2)//3+y//3)%6])
            if j==-10:
                b.set(x+i,83,z+j,'andesite')
    # 朝南的登山磴旁有山洞，不把磴侧封死。高处的肩石向东错开，压在洞口上方。
    for side in PAIR:
        for j in range(10,23):
            y=93-j
            w=(2 if j<=13 else 1)+(j in (11,15,16,21))
            for k in range(3,3+w):
                p=x+side*k
                top=y+1-(k-3)+(j+side)%3//2
                for h in range(75 if j<=16 else 69,top+1):
                    if b.get(p,h,z+j) in (None,'air'):
                        b.set(p,h,z+j,palette[(h//3+j//3+k)%6])
            if (j+side)%4==1:
                b.set(x+side*3,y+2,z+j,'andesite_slab')
    # 北洞从小方屋正面略偏东入。洞口下宽上收，前后两片挑石的最低处避开中线。
    for j,left,right,high in ((-18,-3,4,6),(-17,-3,3,5),(-16,-2,3,4),
                              (-15,-2,2,5),(-14,-3,3,5),(-13,-3,3,4)):
        for i in range(-4,5):
            d=min(i-left,right-i)
            h=0 if d<=0 else high-max(0,2-d)
            if -16<=j<=-14 and i==0:
                h=high
            p=x+i
            c=z+j
            # 洞线内不挖穿岩肩，光缝与石趾相错。
            if h:
                b.fill(p,69,c,p,68+h,c,'air')
                b.set(p,68,c,'stone' if (i+j)%3 else 'andesite')
            if j==-18:
                continue
            for k in range(h,7 if j>=-16 else 6):
                if b.get(p,69+k,c) in (None,'air'):
                    b.set(p,69+k,c,palette[(i//2+k//3+j)%6])
            if h and (j+i)%3==0:
                b.set(p,68+h,c,'andesite_slab[type=top]')
    # 北洞外石趾向两翼收进。方屋仅据平面，不加额，不封墙。
    for i,j,h in ((-6,-18,3),(-5,-18,5),(-4,-18,5),(4,-18,3),(5,-18,2),
                  (5,-17,5),(6,-17,3),(7,-17,1),(-6,-17,5)):
        b.fill(x+i,69,z+j,x+i,68+h,z+j,'andesite' if i%2 else 'tuff')
    for i,j,h in ((-5,-19,1),(-4,-19,1),(-3,-18,2),(-2,-18,1),
                  (3,-18,2),(4,-19,1),(5,-19,1),(6,-18,2)):
        b.fill(x+i,69,z+j,x+i,68+h,z+j,'stone' if i>0 else 'andesite')
        b.set(x+i,69+h,z+j,'andesite_slab')
    b.fill(x-3,73,z-18,x-2,75,z-18,'tuff')
    b.fill(x+2,73,z-18,x+3,74,z-18,'andesite')
    b.set(x+1,74,z-18,'andesite_slab[type=top]')
    b.set(x-1,74,z-18,'stone')
    for side in PAIR:
        # 敞口左右收短栏，把北廊来路与洞口留在同一视轴上。
        b.fill(x+side*2,70,z-21,x+side*4,70,z-21,'dark_oak_fence')
        b.fill(x+side*2,70,z-31,x+side*4,70,z-31,'dark_oak_fence')
        for j in (-31,-21):
            b.fill(x+side*2,74,z+j,x+side*4,74,z+j,'dark_oak_slab[type=top]')
            b.set(x+side*4,73,z+j,'dark_oak_stairs[half=top,facing='+('west' if side<0 else 'east')+']')
    _ru_square_entry(b)


def _ru_lookouts(b,x,z,east=False):
    """图208的两个南北长基址。两处的三间柱距分别取值，在檐柱之间作横枋、雀替和临崖游步。"""
    # 清瑶榭外廊由东、西开间绕北端相接，南出登高。东山榭两山墙都能出入。
    y,r,d,m=(83,4,11,4) if east else (84,5,8,3)
    end=12 if east else 10
    for side in PAIR:
        # 把原先朝崖孤出的阶口收为两格宽的檐前通道。崖边护栏与柱内坐槛分开。
        p=x+side*(r+3)
        for i in (r+1,r+2,r+3):
            a=x+side*i
            b.fill(a,y,z-end,a,y,z+d+1,'smooth_stone' if i!=r+2 else 'andesite')
        b.fill(p,y+1,z-end,p,y+1,z+d+1,'dark_oak_fence')
        for j in (-d,-m,m,d):
            b.set(p,y+1,z+j,'dark_oak_planks')
        if east:
            # 旧边栏直接抵住出步，退到新铺地外缘。
            b.fill(p,y-1,z-d-1,p,y-1,z+d+1,'andesite')
        for j in (-end,d+1):
            a=x+side*3
            b.fill(a,y,z+j,p,y,z+j,'smooth_stone')
            b.fill(a,y+1,z+j,p,y+1,z+j,'dark_oak_fence')
            b.set(a,y+1,z+j,'dark_oak_planks')
        # 明间延续原先的出阶。凹台比榭内低一格，短栏留在外缘，
        # 踏步两头有侧磴回到高处，可沿檐绕行。明间从柱间望见水面。
        step='andesite_stairs[facing='+('west' if side>0 else 'east')+']'
        b.fill(p,y+1,z-2,p,y+1,z+2,'air')
        b.fill(p,y,z-2,p,y,z+2,'dark_oak_fence')
        b.fill(p-side,y,z-1,p-side,y,z+1,'air')
        b.fill(p-2*side,y,z-2,p-2*side,y,z+2,step)
        for i in PAIR:
            b.set(p-side,y,z+2*i,'andesite_stairs[facing='+('south' if i>0 else 'north')+']')
        # 次间坐槛，两边收头。檐枋随每间落在原有柱上，留明间通透。
        p=x+r*side
        for a,c in ((-d,-m),(-m,m),(m,d)):
            b.fill(p,y+5,z+a+1,p,y+5,z+c-1,'dark_oak_slab[type=top]')
            for j,f in ((a+1,'north'),(c-1,'south')):
                b.set(p,y+5,z+j,'dark_prismarine')
                b.set(p,y+4,z+j,'spruce_stairs[half=top,facing='+f+']')
                if abs(a+c)>1:
                    b.set(p-side,y+1,z+j,'dark_oak_slab')
        # 端部不设门扇。洞山榭北面围栏外另有一层低石沿。
        v=z+side*d
        for i in PAIR:
            a=x+i*(r-1 if east else 2)
            b.set(a,y+1,v,'smooth_stone')
            b.set(a,y+5,v,'dark_prismarine')
            b.set(a-i,y+4,v,'spruce_stairs[half=top,facing='+('east' if i==1 else 'west')+']')
        b.fill(x-2 if east else x-1,y+5,v,x+2 if east else x+1,y+5,v,'dark_oak_slab[type=top]')
    # 隔池对望。原随机石丛在明间前连成平顶，遮住脚下池岸。
    # 沿两榭相向的一面留一条下收的石隙。只收外坡，檐下承台与下层洞顶不动。
    face=-1 if east else 1
    for k,top in enumerate((82,81,80,80,79,78,78,77,77,76,76,75,75)):
        i=r+4+k
        p=x+face*i
        mid=z+face*(k//8)
        for j in range(-7,8):
            shoulder=max(0,abs(j)-1)
            cap=top+shoulder*(shoulder+1)//5+(j>=3 and k%4==1)-int(east)
            if cap<75 or cap>=83:
                continue
            for h in range(cap+1,84):
                if b.get(p,h,mid+j) in ('andesite','stone','tuff','cobblestone','mossy_cobblestone'):
                    b.set(p,h,mid+j,'air')
    if not east:
        b.fill(x-5,y,z-10,x+5,y,z-9,'smooth_stone')
        b.fill(x-2,y+1,z-10,x+2,y+1,z-10,'dark_oak_fence')
    # 图208东山榭的三段横线穿过两侧窄带，按间分缝。窄带不另断为一排落地柱。
    if east:
        for side in PAIR:
            a=x+side*5
            c=x+side*6
            for j in (-11,-4,4,11):
                v=z+j
                b.set(a,y,v,'polished_diorite')
                b.set(c,y,v,'polished_diorite')
                b.set(x+side*7,y,v,'polished_andesite')
                # 挑枋压在现有檐下。留出旧灯及东、西明间观景缺口。
                b.set(c,y+6,v,'dark_oak_log[axis=x]')
                b.set(c,y+5,v,'dark_oak_stairs[half=top,facing='+('west' if side>0 else 'east')+']')
            for j in (-10,-5,5,10):
                b.set(c,y+6,z+j,'spruce_stairs[half=top,facing='+('north' if j in (-5,10) else 'south')+']')
            for j in (-9,-8,-7,-6,6,7,8,9):
                b.set(a,y,z+j,'andesite')
                b.set(c,y,z+j,'smooth_stone')


def _ru_north_slope(g):
    """《重修如园记》东山沿途望稻畦。由延清堂台东绕过水尾，从青石山北面转磴登榭。"""
    b=g.b
    x,z=P(1319,813)
    # 月台原南磴下临荷池。从东端内收两格，出一步落到岸上，不动正面三组磴道。
    # 记中由堂前行至东山，图未详步口，侧阶位置按此处陆颈宽度推定。
    for k in range(3):
        a,h=4943+k,71-k
        b.fill(a,h+1,2073,a,72,2075,'air')
        b.fill(a,h,2073,a,h,2075,'stone_brick_stairs[facing=west]')
        for s in (2072,2076):
            b.fill(a,69,s,a,h+1,s,'polished_diorite')
    # 图91、图208，水尾斜插正殿与东山之间。石路在陆颈回转，遵原水线，不填池架桥。
    # 两段路在东山西北麓接现有南北石径，不改既有成片铺石。
    for trail in (((4946,2074),(4948,2067),(4952,2062),(4960,2058),(4968,2055),
                   (4982,2054),(4989,2057),(4992,2060)),
                  ((4995,2074),(4998,2074),(5003,2076),(5006,2076))):
        for a,c in zip(trail,trail[1:]):
            for u,v in _trace(*a,*c):
                for i in (-1,0,1):
                    for j in (-1,0,1):
                        if 4993<=u+i and 2058<=v+j<=2061 or 4991<=u+i<=4994 and 2072<=v+j<=2074:
                            continue
                        if b.get(u+i,68,v+j) in (None,'grass_block'):
                            b.set(u+i,68,v+j,'andesite' if (u+i+v//3)%4 else 'stone')
    # 西面峭立、北面以山脊接登临处。片石分组，留前后断缝。峭壁不挡榭内向西平望。
    for i,j,r,t,h,shift in (
            (-17,-11,3,4,10,1),(-14,-10,3,5,14,1),(-17,-5,3,3,8,1),
            (-15,-2,3,5,13,1),(-19,3,3,3,8,-1),(-16,5,3,4,12,-1),
            (-12,7,3,4,14,-2),(-16,11,3,3,7,-1),
            (-1,-21,5,6,10,1),(-6,-21,4,4,9,1),(-12,-21,4,3,5,-1),
            (-3,-27,5,4,8,1),(3,-19,4,5,11,0),(-5,-17,3,4,10,1)):
        for k in range(h):
            lean=round(shift*k/(h-1))
            for a in range(-r,r+1):
                for c in range(-t,t+1):
                    if (a/r)**2+(c/t)**2>1.15-.52*(k/h)**4+.12*sin(a+c+.35*k):
                        continue
                    u=x+i+a+lean
                    v=z+j+c
                    if b.get(u,69+k,v) not in (None,'air'):
                        continue
                    m=(a//2+c//3+(k+a)//5+i)%6
                    b.set(u,69+k,v,('stone','andesite','tuff','stone','andesite','andesite')[m])
    # 临池几片断崖先斜出再向里收。以长缝分石，最高点仍不超过榭基。
    for i,j,h,side in ((-18,-13,10,1),(-19,-10,13,1),(-17,-7,11,1),
                       (-20,2,10,-1),(-19,6,13,-1),(-17,10,11,-1)):
        for k in range(h):
            u=x+i+max(0,k//5-1)
            v=z+j+side*(k//5)
            w=1 if k<h-2 else 0
            for a in range(-(k<4),2+(k<h-3)):
                b.fill(u+a,69+k,v-w,u+a,69+k,v+w,
                       ('stone','andesite','tuff','andesite')[(j+a+(k+2*a)//6)%4])
    # 山下另有一簇旧生成的平顶石。石脊向南北两侧分开，中缝与上方的榭口相应。
    # 不碰山脚树根、池岸与石底，保留两侧山石的前后层次。
    for a in range(-41,-21):
        for c in range(-8,7):
            top=72+(a+40)//7+max(0,abs(c+1)-2)
            for h in range(top+1,81):
                if b.get(x+a,h,z+c) in ('andesite','stone','tuff','cobblestone','mossy_cobblestone'):
                    b.set(x+a,h,z+c,'air')
    # 两扇山石皆收窄石冠，下用直立夹石托住侧面原有的挑石。
    for i,j,h in ((-34,-6,6),(-33,-6,7),(-32,-5,6),(-30,-6,6),(-27,-6,5),
                  (-38,4,5),(-37,5,6),(-36,5,6),(-34,4,5),(-30,5,6)):
        for k in range(1,h+1):
            if b.get(x+i,68+k,z+j) in (None,'air'):
                b.set(x+i,68+k,z+j,'andesite' if (k+i)//3%2 else 'stone')
    # 两折各七级，北磴上接榭北原出阶，下接延清堂东。以七米为山体总高，不把台明算入。
    # 左右护石压低到能见外景，转折的平段留有三格净道。
    def tread(i,j,y,f='',edge=False):
        u=x+i
        v=z+j
        if y>69:
            b.fill(u,69,v,u,y-1,v,'tuff')
        if edge:
            b.fill(u,y,v,u,y+1,v,'andesite' if (i+j)%4 else 'stone')
            if (i+j)%3==1:
                b.set(u,y+2,v,'andesite_slab')
        else:
            b.fill(u,y+1,v,u,83,v,'air')
            b.set(u,y,v,'andesite_stairs[facing='+f+']' if f else 'andesite')
    for i in range(-14,-6):
        for j in range(-26,-21):
            tread(i,j,82+i,'east' if i>-14 else '',j in (-26,-22) and i>-14)
    for i in range(-6,3):
        for j in range(-26,-20):
            edge=(j==-26 or i==2 or j==-21 and i<-1 or i==-6 and j==-22)
            tread(i,j,75,edge=edge)
    for j in range(-20,-13):
        for i in range(-2,3):
            tread(i,j,96+j,'south',abs(i)==2)
    # 岩舌压住北磴转角，东侧透出山外。无亭基实测，不在此另建挹霞亭。
    for i,j,h in ((-7,-26,7),(-6,-26,9),(-5,-26,10),
                  (-4,-26,8),(-1,-26,7),(2,-25,9),(2,-23,8),(-3,-21,9)):
        b.fill(x+i,69,z+j,x+i,68+h,z+j,'stone' if i%2 else 'tuff')


def _ru_ring_entry(b):
    """图208的西北环石。西廊侧门路绕北檐入三间屋，南面石隙通小山。踏步和透缝为拟。"""
    # 图上廊、石之间留隙，朝廊的山墙仍按旧柱线，不再凿门。两边在石脚之间错身。
    for z in range(2064,2073):
        for x in (4752,4753,4754):
            b.set(x,68,z,'stone' if (x+z)%3 else 'andesite')
            if z<=2067:
                b.fill(x,69,z,x,73,z,'air')
    b.fill(4751,69,2068,4751,69,2070,'stone_brick_stairs[facing=west]')
    b.fill(4754,69,2068,4754,69,2070,'andesite_stairs[facing=east]')
    b.fill(4754,68,2064,4764,68,2064,'andesite')
    # 西北角岩脚内收。北檐与石之间原仅一格，沿后门踏步外另让出一格折路。
    for x in range(4754,4768):
        b.fill(x,69,2063,x,72,2063,'air')
        b.set(x,68,2063,'stone' if x%3 else 'andesite')
    for x,z,h in ((4752,2062,2),(4753,2062,4),(4754,2061,5),(4755,2061,7),
                  (4756,2062,5),(4759,2062,3),(4760,2062,2),(4766,2062,5)):
        b.fill(x,69,z,x,68+h,z,'andesite' if x%2 else 'tuff')
    b.fill(4755,73,2062,4755,74,2063,'stone')
    b.fill(4756,73,2063,4757,74,2063,'andesite')
    b.set(4757,72,2063,'andesite_slab[type=top]')
    # 由内望外时，路藏在石隙东边。南石列斜出，再收尖，透光处仍有一层矮石挡足。
    for x,z,h in ((4756,2078,5),(4757,2078,8),(4758,2079,9),(4759,2079,7),
                  (4760,2080,6),(4761,2081,5),(4762,2082,4),(4765,2081,4),
                  (4766,2081,8),(4767,2082,10),(4768,2082,6),(4767,2083,7),
                  (4772,2081,4),(4773,2080,6),(4774,2079,8),(4775,2079,7)):
        for k in range(h):
            a=x+(k>=6 and x in (4758,4767,4774))
            c=z+(k>=4 and x in (4757,4766))
            b.set(a,69+k,c,('stone','tuff','stone','andesite')[(x+z//2+k//4)%4])
    for k in range(4):
        # 光口左上右下。石板横跨狭缝，仍在山房檐外。
        c=2079+k
        b.fill(4762,70,c,4764,71,c,'air')
        b.set(4762,69,c,'andesite')
        b.fill(4763,69,c,4764,69,c,'stone')
        b.fill(4761,70,c,4761,73,c,'tuff')
        b.fill(4765,70,c,4765,73,c,'stone')
        b.fill(4762,72,c,4764,73,c,'stone' if k<2 else 'andesite')
        b.set(4762 if k<2 else 4764,71,c,'andesite_slab[type=top]')
    b.fill(4762,70,2078,4764,72,2078,'air')
    b.fill(4762,70,2083,4764,73,2084,'air')
    # 石隙两头相错，内侧低，屋前可透望草际，不能当作穿行的路洞。
    b.set(4764,70,2079,'andesite')
    b.set(4764,70,2080,'andesite_slab')
    b.set(4762,70,2080,'tuff')
    b.set(4763,70,2080,'andesite_slab')
    b.fill(4762,73,2078,4762,75,2079,'stone')
    b.set(4762,76,2078,'stone_slab')
    b.fill(4764,73,2078,4765,74,2078,'air')
    b.fill(4765,69,2078,4765,72,2078,'andesite')
    b.fill(4761,69,2077,4761,71,2078,'stone')
    b.set(4761,72,2078,'stone_slab')
    # 围石南口留现有转折。收住东端危石，免侵亭、屋之间仅有的三格径。
    for z in range(2080,2087):
        b.fill(4769,69,z,4771,73,z,'air')
    b.fill(4762,68,2077,4770,68,2077,'andesite')
    # 小亭岩座东南收锋，南面落石向西回钩，保留原磴与东南石眼。
    for a,c,h,lean in ((4784,2086,6,1),(4786,2087,8,1),(4788,2088,9,-1),
                        (4797,2092,7,1),(4799,2091,9,1),(4801,2090,6,-1)):
        for k in range(h):
            u=a+lean*(k>=4)
            r=1 if k<h-2 else 0
            for x in range(u-r,u+r+1):
                if c==2091 and 4<=k<=5 or b.get(x,69+k,c) not in (None,'air'):continue
                b.set(x,69+k,c,'stone' if (x+k//3)%3 else 'andesite')


def _ru_stone_pass(b):
    """记中岩下有洞可四达。四口与折线沿原模型，含斜坡的叠石剖面为推拟。"""
    x,z=4856,2096
    rock=('stone','tuff','stone','andesite','andesite')
    # 四支入中腹各就一重石坎。设在弯道内，避免与南面登榭磴上下争高。
    # 中腹比洞口高一格，旧岩柱穿地处不削平，跨低坎后仍可沿两侧回转。
    for j in range(-8,7):
        for i in range(-6,7):
            if abs(i)>2 and (j<-4 or j>5):continue
            if b.get(x+i,69,z+j) in (None,'air','andesite_slab','smooth_stone_slab'):
                b.set(x+i,69,z+j,rock[(i//3+j//2)%5])
    # 按两人错身留出折线。坡起和坡尽处净空三格，南支低檐在磴下收窄。
    for i,I,j,J in ((-2,1,-9,-1),(-1,0,-1,7),(-7,-2,-3,-2),(-3,1,-2,1),
                    (0,3,1,3),(3,7,2,3)):
        for a in range(i,I+1):
            for c in range(j,J+1):
                b.fill(x+a,70,z+c,x+a,72,z+c,'air')
                if -6<=a<=6 and -8<=c<=6:
                    b.set(x+a,69,z+c,rock[(a//3+c//2)%5])
    for i,I,j,J,f in ((-1,1,-9,-9,'south'),(-1,1,7,7,'north'),
                      (-7,-7,-3,-1,'east'),(7,7,2,3,'west')):
        b.fill(x+i,69,z+j,x+I,69,z+J,'andesite_stairs[facing='+f+']')
        b.fill(x+i,70,z+j,x+I,72,z+J,'air')
    # 侧壁留两枚错位石鼻。向西贴北壁弯转，向东贴南壁出荷池，洞底不作规整十字甬道。
    for i,j,h in ((-5,-4,4),(-6,-4,5),(-3,2,5),(3,-1,4),(4,0,5),
                  (5,0,4),(-2,5,4),(-2,6,5),(2,-7,4),(2,-8,3)):
        b.fill(x+i,69,z+j,x+i,69+h,z+j,rock[(i+j)%5])
    for i,j,top in ((-5,-3,73),(-3,1,74),(-2,4,73),(1,-7,73),(4,1,73),(6,3,74)):
        b.fill(x+i,top,z+j,x+i,75,z+j,'stone')
        b.set(x+i,top-1,z+j,'andesite_slab[type=top]')
    # 南口与上磴擦肩。墙趾斜移、顶石互倚，外宽内收，最低处让出两格以上。
    for j in range(14,19):
        for i in (4,5,6):
            h=3+(i==5)+(j>=17)
            b.fill(x+i,69,z+j,x+i,68+h,z+j,'air')
            b.set(x+i,68,z+j,rock[(i+j)%5])
        for i,height in ((3,6),(7,5)):
            if j==18 and i==7:continue
            b.fill(x+i,69,z+j,x+i,68+height,z+j,rock[(i+j//2)%5])
        if j<=17:
            b.fill(x+4,73,z+j,x+6,74,z+j,'stone' if j<16 else 'andesite')
            b.set(x+4 if j%2 else x+6,72,z+j,'andesite_slab[type=top]')
    b.fill(x+2,69,z+13,x+5,71,z+13,'air')
    b.fill(x+4,69,z+12,x+5,71,z+12,'air')
    # 西口短磴之外按山脚收两片斜肋，避开西湾岸脚。由南向北可循一层层石隙辨路。
    for i,j,h in ((-18,-3,6),(-19,-4,4),(-17,-4,8),(-16,-3,9),
                  (-16,4,7),(-15,3,8),(-14,5,10),(-14,6,8),(-13,6,7)):
        for k in range(h):
            a=i+k//5
            c=j+(k>=5 and j<0)
            if c==-2 and k<5:continue
            b.fill(x+a,69+k,z+c,x+a+(k<h-2),69+k,z+c,rock[(i+j+k//4)%5])
    # 外窗从南口偏西引光，不与山上踏步相交。留一格石槛，不另开第五个地面出口。
    b.fill(x-7,70,z+9,x-6,71,z+15,'air')
    b.fill(x-7,69,z+9,x-6,69,z+15,'andesite')
    b.fill(x-7,72,z+9,x-6,72,z+13,'stone')
    b.set(x-7,70,z+11,'andesite_slab')
    b.set(x-6,71,z+11,'andesite_slab[type=top]')
    b.fill(x-7,71,z+6,x-6,72,z+8,'air')
    b.fill(x-5,71,z+6,x-2,72,z+6,'air')


def _ru_rock_faces(b):
    """图91、208岩带。参照复原画成片斜立、错脊的石意。峰脚、石缝、步口和石阶收放推拟。"""
    # 北廊小方屋依原方形基址，南面仍让出洞口。西沿接池背来路，东接堂前小径。
    for side in PAIR:
        p=4856+side*7
        b.fill(p,69,2072,p,69,2074,'stone_brick_stairs[facing='+('west' if side>0 else 'east')+']')
        for z in (2071,2075):
            b.set(p,69,z,'andesite')
            b.set(p,70,z,'stone_brick_slab')
        for (a,c),(u,v) in (((p+side,2073),(p+side*4,2073)),((p+side*4,2073),(p+side*7,2072 if side<0 else 2076)),
                        ((p+side*7,2072 if side<0 else 2076),(4832 if side<0 else 4874,2072 if side<0 else 2081))):
            for x,z in _trace(a,c,u,v):
                for t in (z-1,z):
                    if b.get(x,68,t) is None:
                        b.set(x,68,t,'stone' if (x+t)%3 else 'andesite')

    # 以叠石自身咬合，薄脊每节起一到两格。峭面转入深缝，脚部宽，峰端收窄。
    def fin(x,z,h,dx,dz,wide=1):
        stone=('stone','andesite','stone','tuff','andesite','stone')
        for k in range(h):
            i=round(dx*k/(h-1))
            j=round(dz*k/(h-1))
            r=wide if k<h-2 else int(k==h-2)
            for a,c in ((0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1)):
                if abs(a)+abs(c)>r:continue
                u=x+i+a
                v=z+j+c
                old=b.get(u,69+k,v)
                if old not in (None,'air','stone','andesite','tuff','cobblestone','mossy_cobblestone'):continue
                b.set(u,69+k,v,stone[(a+c*2+x+z+k//6)%6])

    # 两池之间的山石。北口靠方屋，收肩不越廊。南口在登榭长磴东边，挑石避开折洞。
    for i,j,h,dx,dz,r in (
            (-7,-17,8,2,1,1),(-5,-16,11,2,2,1),(-9,-14,12,2,2,2),
            (6,-16,9,-1,1,2),(9,-14,10,-2,0,1),(5,-14,10,0,2,1),
            (-16,7,9,2,0,1),(-14,9,11,2,-1,1),(-11,11,13,1,-1,2),
            (-10,13,9,2,0,1),(-9,15,6,0,-1,1),(-5,16,8,1,-2,1),
            (-4,19,6,1,-2,1),(8,14,9,1,-2,1),(10,12,11,-1,-1,1),
            (13,11,7,-2,-1,1),(8,8,13,1,1,1)):
        fin(4856+i,2096+j,h,dx,dz,r)
    # 在磴两侧夹入长短山石。中间三列自平地直达榭面，后段可侧过外沿到北檐。
    for s,js in ((-1,(12,13,14,18,19,20,21)),(1,(11,12,16,17,18,22))):
        for j in js:
            a,c=4856+s*2,2096+j
            h=93-j
            b.fill(a,h,c,a,h+1,c,'andesite' if j%3 else 'tuff')
            if j in (12,17,19):
                b.set(a,h+2,c,'stone')
                b.set(a,h+3,c,'andesite_slab')
    # 洞顶上方卧石与身旁的立峰相接，不加石额。
    for j in (14,15,16):
        b.fill(4860,75,2096+j,4862,75,2096+j,'stone')
        b.fill(4861,76,2096+j,4862,76,2096+j,'andesite')
    b.set(4861,77,2111,'andesite_slab')
    # 东山背坡与南磴。图中岩线南端西折，低脊随之错落。东西明间望线留空。
    for i,j,h,dx,dz,r in (
            (12,-11,11,-1,1,2),(14,-8,9,-2,1,2),(11,-5,13,-2,-1,1),
            (13,3,8,-2,1,1),(12,7,11,-1,-1,2),(10,11,12,-1,-2,1),
            (12,14,8,-2,0,1),(10,16,8,-1,1,1),(7,20,10,0,-2,1),
            (5,21,9,0,-1,1),(-12,20,8,1,-2,1),(-14,19,6,0,-1,1),
            (-11,24,7,1,-1,1),(-12,26,5,0,1,1),(-14,28,3,1,-1,1),
            (-5,17,11,1,-1,1),(4,17,12,-1,-2,1),(-5,21,9,0,-2,1)):
        fin(5020+i,2100+j,h,dx,dz,r)
    # 南磴上折约六格高，平台向南临一段山槽。以略低于视线的石坎收住平台外沿。
    for i in range(-4,4):
        v=2127+int(i in (0,1))
        h=75+int(i in (-3,2))
        for y in range(69,h+1):
            if b.get(5020+i,y,v) in (None,'air'):
                b.set(5020+i,y,v,'stone' if i%3 else 'andesite')
        if i in (-4,-1,0,2):b.set(5020+i,h+1,v,'andesite_slab')


def _ru_south_rooms(g):
    """图91、208。五间屋前出中三间，北面折廊到西北角。无定名。"""
    b=g.b
    # 西廊有两个横段。南横段探出到斜池桥东岸，廊身避开池岸。
    # 图208临池折廊，北端从西屋东檐下接出。两横各四格，第三格正接两格纵廊。
    g.walk((1246.5,813),(1247.75,813),(1249,813),(1250,813),(1251,813))
    g.walk((1249.5,813),(1249.5,815),(1249.5,817))
    g.walk((1248,817),(1249,817),(1250,817),(1251,817),(1252,817))
    for a,c in ((4735,2100),(4742,2108),(4748,2116)):
        b.set(a,73,c,'lantern[hanging=true]')
    g.house(1256,820,41,19,5,style='study',roof='xie',base=2,eaves=3,h=8,inside=False)
    # 共享一排柱。两山向内收在五间屋的次间外缝，前后明间不再错一个柱径。
    g.house(1256,823.25,25,9,3,style='study',roof='juan',base=2,inside=False)
    x=4768
    col=(-20,-12,-4,4,12,20)
    timber='stripped_warped_stem'
    beam='dark_oak_log[axis=x]'
    for row in (2119,2126,2137,2145):
        outer=12 if row==2145 else 20
        if row!=2145:
            prev=2119 if row==2119 else 2120 if row==2126 else 2127
            b.fill(x-20,71,prev,x+20,76,row,'air')
        else:
            b.fill(x-12,71,2138,x+12,75,row,'air')
        b.fill(x-outer,70,row,x+outer,70,row,'spruce_planks')
        b.fill(x-outer,76,row,x+outer,76,row,beam)
        for i in col:
            if abs(i)>outer:continue
            a=x+i
            b.set(a,71,row,'smooth_stone')
            b.fill(a,72,row,a,75,row,timber)
            for d in PAIR:
                if abs(i+d)>outer:continue
                face='west' if d>0 else 'east'
                b.set(a+d,75,row,f'spruce_stairs[half=top,facing={face}]')
    def window(x1,z1,x2,z2):
        # 只取窗下槛和窗心体量。图中未详装修。
        b.fill(x1,71,z1,x2,72,z2,'spruce_planks')
        b.fill(x1,73,z1,x2,74,z2,'white_stained_glass_pane')
        b.fill(x1,75,z1,x2,75,z2,'dark_oak_planks')
        b.fill((x1+x2)//2,73,(z1+z2)//2,(x1+x2)//2,74,(z1+z2)//2,timber)
    for i in PAIR:
        for a,J,K in ((20,2120,2125),(20,2127,2136),(12,2138,2144)):
            u=x+i*a
            b.fill(u,76,J,u,76,K,'dark_oak_log[axis=z]')
            if a==20 and J==2120:
                # 廊端开口，内檐直达明间。
                b.fill(u,71,J,u,74,K,'air')
            else:
                b.fill(u,71,J,u,75,K,'white_terracotta')
                window(u,J+1,u,K-1)
        for row in (2126,2137):
            window(x+i*13,row,x+i*19,row)
        window(x+i*5,2126,x+i*11,2126)
        window(x+i*5,2145,x+i*11,2145)
        for row in (2126,2145):
            b.fill(x+i*3,71,row,x+i*3,74,row,'dark_oak_planks')
            b.fill(x+i*2,71,row,x+i*2,74,row,'spruce_trapdoor[open=true,facing='+('west' if i>0 else 'east')+']')
        for row in (2126,2137,2145):
            b.set(x+i*4,75,row,'dark_prismarine')
        for a in (4,12):
            b.fill(x+i*a,76,2119,x+i*a,76,2145,'dark_oak_log[axis=z]')
        # 北廊柱间安坐槛，正中留空。前出三间临池，西东次间留支窗座。
        for j in (8,16):
            b.fill(x+i*(j-2),71,2119,x+i*(j+2),71,2119,'dark_oak_planks')
            b.fill(x+i*(j-2),72,2119,x+i*(j+2),72,2119,'dark_oak_fence')
        b.fill(x+i*6,71,2144,x+i*10,71,2144,'spruce_slab')
        for row in (2122,2131,2141):
            height=76
            u=x+i*8
            b.fill(x+i*4,height,row,x+i*12,height,row,beam)
            b.set(u,height-1,row,'lantern[hanging=true]')
    # 连接主屋和抱厦。三面入廊，阶沿均留在原岸以北。
    b.fill(x-11,70,2136,x+11,70,2138,'spruce_planks')
    for row in (2126,2137,2145):
        b.fill(x-2,75,row,x+2,75,row,beam)
    b.fill(4749,71,2119,4753,74,2119,'air')
    b.fill(4749,70,2118,4751,70,2118,'stone_brick_stairs[facing=south]')
    b.fill(4749,70,2119,4751,70,2122,'spruce_planks')
    b.fill(4736,69,2115,4736,69,2117,'stone_brick_stairs[facing=east]')
    b.fill(4745,69,2106,4745,69,2108,'stone_brick_stairs[facing=west]')
    b.fill(4746,68,2106,4751,68,2108,'andesite')
    # 南阶面对小池，近岸土面有一格落差。只在岸上垫一道窄散水，向西接旧曲桥。
    b.fill(4756,68,2149,4772,68,2150,'andesite')
    b.fill(4765,68,2149,4771,68,2149,'smooth_stone')
    for p in (4759,4764,4772):
        b.set(p,68,2150,'stone')




def _ru_pool_shelter(b):
    """图91、图208的池南三格，嘉庆记沿池登虚榭。与南墙外过街楼分开。"""
    from timber import _Frame, _roof
    # 小池南与原水面叠合。末行两段自动岸石伸入水中，中间只剩一格。
    # 仅撤悬在两片水之间的石段，让原生池床和池水贯通。岸端和曲桥桩不动。
    for x in range(4769,4784):
        for y in range(65,68):
            if b.get(x,y,2172) in ('tuff','andesite'):
                b.blocks.pop((x,y,2172))
    b.water(4769,2172,4783,2172)
    # 水口东肩的干岸顺原坡退两级。下限在水面以上，不动水下土层。
    for x,z,top in ((4784,2173,67),(4784,2174,67),(4784,2175,66),
                    (4784,2176,66),(4785,2176,66),(4786,2176,67),
                    (4787,2176,67),(4788,2176,67),(4785,2175,67)):
        b.fill(x,66,z,x,top,z,'tuff' if (x+z)%3 else 'stone')
        b.fill(x,top+1,z,x,68,z,'air')
        if (x+z)%3:
            b.set(x,top+1,z,'andesite_slab')
    # 旧曲桥栏沿对角线只在角点相邻。西折向内补栏，东折沿旧脚线外挑半板承栏。
    for i in range(8):
        b.set(4759+i,68,2154+i,'spruce_slab[type=top]')
        b.set(4759+i,69,2154+i,'dark_oak_fence')
        b.set(4755+i,69,2158+i,'dark_oak_fence')
    # 旧曲桥收在西侧干岸。顺岸降半级，移到明间再登榭，不在水中补墩。
    for z in range(2179,2188):
        for x in range(4763,4766):
            b.set(x,67,z,'andesite' if (x+z)%4 else PAVING)
            b.set(x,68,z,'stone_brick_stairs[facing=north]' if z==2179 else 'air')
    b.fill(4763,68,2187,4765,68,2187,'stone_brick_stairs[facing=south]')
    b.fill(4763,67,2188,4771,67,2190,'andesite')
    b.fill(4763,68,2188,4771,68,2189,PAVING)
    b.fill(4766,68,2190,4772,68,2190,'smooth_stone')
    b.fill(4767,69,2190,4771,69,2190,'stone_brick_stairs[facing=south]')
    # 南岸有坡。台明收在原水界以南，四面敞，望池一侧坐槛断于明间。
    b.fill(4761,67,2191,4777,68,2199,STONE)
    b.fill(4761,69,2191,4777,69,2199,'smooth_stone')
    b.fill(4762,69,2192,4776,69,2198,'spruce_planks')
    # 图208三格的分线近等距。保留旧明间五格净口和北阶，次间各放一格。
    # 边柱仍在干台上，东西各留一格台沿，灯檩仍在原位。
    for x in (4760,4778):
        b.fill(x,68,2191,x,68,2199,STONE)
        b.fill(x,69,2191,x,69,2199,'smooth_stone')
    posts=(4761,4766,4772,4777)
    for z in (2192,2198):
        b.fill(4761,75,z,4777,75,z,'dark_oak_log[axis=x]')
        for x in posts:
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,74,z,WOOD)
            for i in PAIR:
                if 4761<=x+i<=4777:
                    face='west' if i>0 else 'east'
                    b.set(x+i,74,z,f'dark_oak_stairs[facing={face},half=top]')
        for x in (4762,4773):
            b.fill(x,70,z,x+3,70,z,'spruce_slab')
        if z==2198:
            b.fill(4767,70,z,4771,70,z,'dark_oak_fence')
    for x in posts:
        b.fill(x,75,2193,x,75,2197,'dark_oak_log[axis=z]')
        for z in (2192,2198):
            b.set(x,75,z,'stripped_warped_stem')
    for x in (4761,4777):
        b.fill(x,70,2196,x,70,2197,'spruce_slab')
    for x in (4764,4774):
        b.fill(x,75,2192,x,75,2198,'spruce_log[axis=z]')
        b.set(x,74,2195,'lantern[hanging=true]')
    _roof(_Frame(b,4769,2195,'s'),76,17,7,2,'xie','gray','garden',(-8,-3,3,8))

    # 《重修如园记》载虚榭以东有楼。沿干岸原坡分段落脚，具体步口推拟。
    # 东檐下留坐槛以北三格，下台后两次退半级。岸上低段不通铺。
    b.fill(4778,69,2193,4778,69,2195,'stone_brick_stairs[facing=west]')
    for z in (2193,2194):
        b.set(4779,68,z,'andesite')
        b.set(4780,68,z,'stone_slab')
    for x,z in ((4783,2193),(4785,2194)):
        b.set(x,67,z,'andesite_slab')
    # 原弧岸到东边树下分两坡回高地，均在实土之上。东转绕树，不动墙脚。
    b.set(4850,67,2193,'andesite_slab')
    b.set(4861,68,2193,'andesite_slab')


def _ru_north_bays(g):
    """图91、208。山亭正北，西三间屋以西另见短方格，东、西各一窄带。"""
    b=g.b
    x,z=4792,2052
    # 中缝两边各一格。仅取作小屋与檐下窄步，不将它与山上亭或环石三间合并。
    hall(b,x,69,z,11,15,bays=2,roof='juan',style='garden',base=1,h=7,
         overhang=2,interior=False,facing='e')
    b.fill(x-7,70,z-5,x+7,75,z+5,'air')
    b.fill(x-7,69,z-5,x+7,69,z+5,'spruce_planks')
    for a in (-7,-4,4,7):
        u=x+a
        b.fill(u,75,z-5,u,75,z+5,'dark_oak_log[axis=z]')
        for j in (-5,0,5):
            b.fill(u,71,z+j,u,74,z+j,WOOD)
            b.set(u,70,z+j,'smooth_stone')
    for j in (-5,0,5):
        b.fill(x-7,75,z+j,x+7,75,z+j,'dark_oak_log[axis=x]')
    for i in PAIR:
        for side in PAIR:
            a=x+4*i
            v=z+side
            b.set(a,74,v,'dark_prismarine')
            b.set(a,74,v+side*3,'dark_prismarine')
            b.fill(a,70,v,a,73,v,DARK)
            if side<0:
                b.fill(a,70,z-4,a,71,z-2,'spruce_planks')
                b.fill(a,72,z-4,a,73,z-2,'white_stained_glass_pane')
            b.fill(a,74,v+side,a,74,v+side*2,'dark_oak_slab[type=top]')
        v=z+i*5
        for a in (-3,3):
            b.fill(x+a,70,v,x+a,73,v,DARK)
        b.fill(x-3,74,v,x+3,74,v,'dark_oak_log[axis=x]')
        b.fill(x+2*i,70,z-4,x+2*i,70,z-2,'spruce_slab')
        b.set(x+2*i,74,z,'lantern[hanging=true]')
    # 小墙以南的无顶小隙。门扇、踏步和与山亭相接的折径属推定。
    b.fill(4799,69,2054,4805,69,2055,'smooth_stone')
    b.fill(4800,69,2054,4800,69,2055,'stone_brick_stairs[facing=west]')
    b.fill(4801,68,2054,4802,68,2055,'andesite')
    b.fill(4801,69,2054,4802,69,2055,'air')
    b.fill(4803,69,2054,4803,69,2055,'stone_brick_stairs[facing=east]')
    b.fill(4804,70,2054,4806,73,2055,'air')
    b.fill(4804,74,2054,4804,74,2055,'dark_oak_log[axis=z]')
    b.fill(4784,70,2052,4784,73,2054,'air')
    b.fill(4784,69,2053,4785,69,2055,'smooth_stone')
    b.fill(x-1,69,2058,x+1,69,2058,'stone_brick_stairs[facing=north]')
    for a,c,u,v in ((4792,2059,4792,2065),(4792,2065,4782,2068),(4782,2068,4782,2074)):
        for X,Z in _trace(a,c,u,v):
            b.fill(X-1,68,Z-1,X+1,68,Z+1,'andesite')
    b.fill(x-1,69,2059,x+1,70,2060,'air')
    # 图208短屋中缝向东另有一笔至三间，准底同向。贴现有中柱收一堵单墙，
    # 不封东西两道檐下步，不把单笔补成带顶廊。檐下高度、砖脚、压瓦均推拟。
    b.fill(4800,69,2052,4803,70,2052,'stone_bricks')
    b.fill(4800,71,2052,4803,72,2052,'white_terracotta')
    b.fill(4800,73,2052,4803,73,2052,'polished_deepslate')
    b.fill(4800,74,2052,4803,74,2052,'deepslate_brick_slab')
    # 西廊与台明脚面同高。只收廊内五格，南北外侧仍用原踏。
    b.fill(4783,69,2050,4783,69,2054,'smooth_stone')
    # 环石三间北的小方痕贴石。仅沿现存廊柱间做平地收边，不定门、踏步或屋顶。
    for a in (4760,4766):
        b.fill(a,68,2055,a,68,2056,'andesite')
    b.fill(4760,68,2057,4766,68,2057,'stone')


def _ru_square_court(g):
    """图208中方屋不在横廊正中。短廊北接一折，西面围成小院，东通三间。"""
    b=g.b
    # 廊向北折一段，再接东三间。廊止于山墙，免低檐、廊柱和屋中柱网交叠。
    g.walk((1271.5,801),(1278,801),(1278,799),(1280,799))
    g.walk((1286,799),(1289,799))
    g.house(1283,799,25,11,3,style='study',roof='juan',inside=False)
    # 北廊两翼三间。西屋东山墙开口入廊，东屋东西两端都留通道。
    for a,z in ((4828,2052),(4864,2044),(4888,2044)):
        b.fill(a-2,70,z-1,a+2,73,z+1,'air')
        b.fill(a-2,69,z-1,a+2,69,z+1,'spruce_planks')
        for k in (-2,2):
            b.fill(a,70,z+k,a,74,z+k,DARK)
        b.fill(a,74,z-1,a,74,z+1,'dark_oak_log[axis=z]')
    for a in (4868,4884):
        for i in PAIR:
            b.fill(a-1,70,2044+3*i,a+1,70,2044+3*i,'spruce_slab')
    # 由西三间东山向北折，晚图的北线在湖岸前收住。
    # 小院中的一方长框不见分间，也未着水色。仅作低石框，留土心。
    # 偏北有树和湖岸。只按图上细线做低界，避免把线条当成有屋顶的廊。
    for a,v,u,w in ((4828,2046,4828,2026),(4828,2026,4856,2026),
                    (4856,2026,4860,2024),(4860,2024,4864,2024),(4864,2024,4864,2038)):
        ox=a
        for X,Z in _trace(a,v,u,w):
            for t in (ox,X):
                b.set(t,69,Z,'stone_bricks')
                b.set(t,70,Z,'stone_brick_slab')
            ox=X
    b.fill(4829,68,2049,4853,68,2049,'stone')
    b.fill(4831,68,2032,4832,68,2048,'andesite')
    b.fill(4833,68,2032,4853,68,2033,'andesite')
    b.fill(4852,68,2034,4853,68,2048,'andesite')
    for a in range(4835,4849):
        for v in range(2038,2045):
            if a in (4835,4848) or v in (2038,2044):
                b.set(a,68,v,'stone_bricks')
                b.set(a,69,v,'smooth_stone_slab')
    for a in (4838,4847):
        b.fill(a-1,69,2050,a+1,69,2050,'stone_brick_stairs[facing=south]')
    _ru_north_elbow(b)


def _ru_square_entry(b):
    """方屋在短廊之南，侧向通路依旧有石阶推拟。最后收槛，避免亭栏重新封口。"""
    for i in PAIR:
        a=4856+5*i
        for z in (2065,2075):
            b.set(a,70,z,'polished_diorite')
            b.fill(a,71,z,a,74,z,'stripped_mangrove_log')
        # 北段保留短坐槛。留出南三格接东、西台阶，门边短枋压在两根立柱上。
        b.fill(a,70,2066,a,70,2070,'spruce_planks')
        b.fill(a,71,2066,a,71,2070,'dark_oak_trapdoor[open=true,facing='+('west' if i>0 else 'east')+']')
        b.fill(a-i,70,2066,a-i,70,2070,'spruce_slab')
        b.fill(a,70,2071,a,74,2071,'stripped_mangrove_log')
        b.set(a,70,2071,'polished_diorite')
        b.fill(a,74,2066,a,74,2070,'dark_oak_log[axis=z]')
        b.fill(a,75,2071,a,75,2075,'dark_oak_log[axis=z]')
        for v in (2066,2072):
            b.set(a,73+(v==2072),v,'spruce_stairs[half=top,facing=north]')
        for v in (2070,2074):
            b.set(a,73+(v==2074),v,'spruce_stairs[half=top,facing=south]')
        b.fill(a-i,70,2071,a-i,72,2074,'air')
        b.fill(a,70,2072,a,72,2074,'air')
        b.fill(a+i,69,2066,a+i,69,2074,'polished_andesite')
        b.fill(a,69,2072,a-i,69,2074,'smooth_stone')
        for j in PAIR:
            b.set(a+i,69,2070+6*j,'polished_andesite')
            b.fill(4856+2*i,69,2070+6*j,a,69,2070+6*j,'polished_andesite')

    # 图208外框约十四，内框约八。原柱轴十格，内折取六格，仅以铺边与架下方枋相应。
    # 双线不足以认定是门墙或落地金柱。对洞中线和两侧石阶仍可通行。
    x,z=4856,2070
    for i in PAIR:
        for j in range(-3,4):
            for u,v,axis in ((x+3*i,z+j,'z'),(x+j,z+3*i,'x')):
                b.set(u,69,v,'polished_andesite' if abs(j)<3 else 'polished_diorite')
                b.set(u,76,v,'dark_oak_log[axis='+axis+']' if abs(j)<3 else 'dark_prismarine')
        for j in PAIR:
            a,c=x+3*i,z+3*j
            b.set(a+i,75,c,'dark_oak_log[axis=x]')
            b.set(a,75,c+j,'dark_oak_log[axis=z]')
            b.set(a,75,c,'spruce_planks')
            b.set(a,74,c,'dark_oak_slab[type=top]')
        # 西、东坐槛在内方框之外。与门道相邻的一端只收半格高的扶手。
        a=x+4*i
        for c in (2066,2070):
            b.set(a,70,c,'spruce_stairs[facing='+('east' if i>0 else 'west')+']')
    # 图91南出短廊直抵方屋北边。原通用廊在 Z2063 已作出阶，横枋与屋身相隔一格。
    # 把末对柱及横枋收至北口，末两跨取六、七格。廊底同高，不留孤立的半阶。
    b.fill(4854,69,2063,4858,69,2064,'stone_bricks')
    b.fill(4855,74,2063,4857,74,2063,'air')
    b.fill(4854,74,2065,4858,74,2065,'dark_oak_log[axis=x]')
    for i in PAIR:
        a=x+i*2
        b.fill(a,70,2063,a,73,2063,'air')
        b.set(a-i,73,2063,'air')
        b.fill(a,74,2063,a,74,2064,'dark_oak_log[axis=z]')
        b.set(a,70,2065,'polished_diorite')
        b.fill(a,71,2065,a,72,2065,'stripped_mangrove_log')
        b.set(a,73,2065,'dark_prismarine')
        b.set(a,73,2064,'spruce_stairs[half=top,facing=south]')
        b.set(a-i,73,2065,'dark_oak_stairs[half=top,facing='+('west' if i<0 else 'east')+']')
        b.set(a,75,2064,'deepslate_tiles')


def _ru_north_elbow(b):
    """图208北廊东三间的东尽间，北接两格，中格向东再出一格。图91亦见此折。"""
    # 复用原屋北檐末跨 4881 至 4888，止于北岸草际。图无装修样，借檐、窗槛和转步拟作。
    timber='stripped_warped_stem'
    beam='spruce_log[axis=x]'
    tie='spruce_log[axis=z]'
    tile='deepslate_tiles'
    cap='deepslate_tile_slab'
    # 原连廊直檐退到转折处。保留低处石步，堂前上两级和旧游线均不移。
    b.fill(4891,70,2041,4895,76,2047,'air')
    b.fill(4891,69,2042,4895,69,2046,'polished_andesite')
    for x in (4891,4895):
        b.fill(x,69,2042,x,69,2046,'smooth_stone')
    for z in (2042,2046):
        b.fill(4890,70,z,4890,73,z,'stripped_mangrove_log')
    b.fill(4890,74,2042,4890,74,2046,tie)
    b.fill(4881,69,2025,4888,69,2039,'stone_bricks')
    b.fill(4882,69,2026,4887,69,2039,'spruce_planks')
    b.fill(4888,69,2032,4896,69,2039,'stone_bricks')
    b.fill(4888,69,2033,4895,69,2038,'spruce_planks')
    b.fill(4896,69,2033,4900,69,2042,'smooth_stone')
    # 三间东梢原北窗开向转屋。东侧另一口接南面露步，廊下原通口不改。
    b.fill(4882,70,2039,4887,73,2039,'air')
    b.fill(4883,70,2041,4885,70,2041,'air')
    for x in (4881,4888):
        b.fill(x,75,2025,x,75,2039,tie)
    for z in (2025,2032,2039):
        end=4888 if z==2025 else 4896
        b.fill(4881,75,z,end,75,z,beam)
        for x in (4881,4888,end) if end>4888 else (4881,4888):
            b.set(x,70,z,'polished_diorite')
            b.fill(x,71,z,x,74,z,timber)
            b.set(x,74,z,'dark_prismarine')
            for i in PAIR:
                b.set(x+i,74,z,'spruce_stairs[half=top,facing='+('west' if i>0 else 'east')+']')
    b.fill(4896,75,2032,4896,75,2039,tie)
    b.fill(4881,74,2026,4881,74,2038,tie)
    b.fill(4888,74,2026,4888,74,2038,tie)
    for x in (4882,4887):
        b.fill(x,70,2039,x,73,2039,'dark_oak_planks')
    # 北临长春园湖。北端作一格临窗小间，内格向西留空，东转看见延清堂西山墙。
    b.fill(4882,70,2025,4887,71,2025,'spruce_planks')
    b.fill(4882,72,2025,4887,72,2025,'white_stained_glass_pane')
    for x in (4882,4887):
        b.fill(x,71,2025,x,73,2025,timber)
        b.fill(x,70,2027,x,70,2030,'spruce_slab')
    b.fill(4883,73,2025,4886,73,2025,'dark_oak_fence')
    b.fill(4882,74,2025,4887,74,2025,beam)
    b.fill(4882,74,2032,4895,74,2032,beam)
    for x in (4881,4888):
        b.fill(x,70,2026,x,71,2031,'white_terracotta')
        b.fill(x,72,2026,x,73,2031,'spruce_fence')
        b.fill(x,72,2027,x,72,2030,'white_stained_glass_pane')
    for z in (2032,2039):
        b.fill(4889,70,z,4895,70,z,'dark_oak_fence')
        b.fill(4889,74,z,4895,74,z,beam)
        b.fill(4889,75,z,4895,75,z,beam)
    b.fill(4881,70,2033,4881,70,2038,'dark_oak_fence')
    b.fill(4881,71,2033,4881,71,2038,'spruce_slab')
    b.fill(4889,70,2033,4893,70,2033,'spruce_slab')
    for x in (4884,4892):
        b.set(x,73,2032,'lantern[hanging=true]')
    # 竖向小卷棚的南坡收进东三间北坡，东向一格借脊接檐。平面不足定屋顶。
    for x in range(4879,4891):
        d=min(x-4879,4890-x)
        h=76+d//2
        b.fill(x,h,2024,x,h,2041,tile if d%2 else cap)
        if d>=2:
            b.fill(x,h-1,2024,x,h-1,2041,tile)
            b.fill(x,76,2025,x,h-1,2025,'white_terracotta')
        if d==5:
            b.fill(x,79,2024,x,79,2041,'polished_deepslate_slab')
    for z in range(2031,2041):
        d=min(z-2031,2040-z)
        h=76+d//2
        b.fill(4888,h,z,4897,h,z,tile if d%2 else cap)
        if d>=2:b.fill(4888,h-1,z,4897,h-1,z,tile)
        if d==4:b.fill(4888,78,z,4897,78,z,tile)
    # 借两层台明之间的余地收转，仍以原西阶进堂。外侧栏止于踏步以北。
    for x in (4896,4900):
        b.fill(x,74,2033,x,74,2046,tie)
    for z in (2033,2039,2042,2046):
        b.fill(4896,74,z,4900,74,z,beam)
    for x,z in ((4900,2033),(4900,2039),(4896,2042),(4896,2046)):
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,73,z,'stripped_mangrove_log')
    b.fill(4897,70,2033,4899,70,2033,'dark_oak_fence')
    b.fill(4900,70,2034,4900,70,2038,'dark_oak_fence')
    b.fill(4896,70,2040,4896,70,2041,'dark_oak_fence')
    b.fill(4895,75,2033,4901,75,2045,tile)
    b.fill(4897,76,2033,4899,76,2045,cap)
    b.fill(4898,76,2033,4898,76,2045,'polished_deepslate')
    b.set(4898,73,2042,'lantern[hanging=true]')


def _ru_street_approaches(b):
    """如园外。图3栅口、样1309西桥和过街楼相接，街在楼下。晚图南面留隙。"""
    # 一条干路，西出挡众木、横过沟桥，在楼下东西穿行。
    # 广场外由十三收七再到五。沿坡降两格、回升两格，北绕两株树。
    # 东段贴外河，向东南水口对岸收小。路心、宽、坡级与碎石土面推拟。
    def lane(trace, rise):
        steps = dict(rise)
        for (a,c), (u,v) in zip(trace,trace[1:]):
            for x in range(a,u):
                z = c + round((v-c)*(x-a)/(u-a))
                if x < 4670:
                    y = 68 if x <= 4551 or x >= 4655 else 66 if 4567 <= x < 4627 else 67
                    half = max(2,6-(x-4540)//2) if x <= 4550 else (3 if x >= 4661 else 2)
                else:
                    y = 68 if x <= 4773 or x >= 4952 else 67
                    half = 3 if x<=4759 else 2 if x<4940 else 1
                if y<68:
                    # 限原干岸。低段两侧先留一格高的土肩，避免自动补土把路边抬成两格直坎。
                    lip = 2 if 4566 <= x <= 4627 else 1
                    b.land(x,z-half-lip,x,z+half+lip,67)
                    if y == 66:
                        b.land(x,z-half,x,z+half,66)
                for j in range(-half,half+1):
                    q=z+j
                    key=(x*19+q*7+x*q)%23
                    if x in steps:
                        top='stone_brick_stairs[facing='+steps[x]+']'
                    elif x <= 4542 or 4664 <= x <= 4754:
                        top=PAVING if abs(j)==half or x in (4540,4668,4750) else 'andesite'
                    elif abs(j)==half and half>=2:
                        top='gravel' if key<3 else 'coarse_dirt'
                    else:
                        rut = abs(j)==1 and half>1
                        top = 'gravel' if rut and key>=3 else 'coarse_dirt'
                        if key == 2 or abs(j)==1 and (x<4549 or 4659<=x<=4762):
                            top = 'andesite'
                    b.set(x,y-1,q,'dirt')
                    b.set(x,y,q,top)
                    b.fill(x,69,q,x,70,q,'air')

    lane(((4540,2292),(4611,2292),(4621,2289),(4628,2289),
          (4637,2295),(4642,2296),(4669,2296)),
         ((4551,'west'),(4566,'west'),(4627,'east'),(4655,'east')))
    lane(((4750,2296),(4774,2296),(4794,2291),(4806,2291),
          (4822,2294),(4832,2294),(4856,2290),(4939,2289),
          (4951,2284),(4956,2279),(4962,2276)),
         ((4773,'west'),(4952,'east')))

    # 楼南不沿早图续出两墙。沿砖台两角收散水，夹道前旧轴只至界北。
    for x in (4715,4742):
        b.fill(x-1,68,2300,x+1,68,2324,'andesite')
        b.fill(x-1,69,2300,x+1,69,2324,'air')
        for z in (2300,2316,2322):
            b.fill(x-1,68,z,x+1,68,z,PAVING)
    b.fill(4716,68,2322,4741,68,2324,'andesite')
    b.fill(4716,69,2322,4741,69,2324,'air')
    b.fill(4719,68,2317,4737,68,2317,'smooth_stone')
    b.fill(4719,68,2318,4737,68,2318,'andesite')
    for x in (4720,4736):
        b.set(x,69,2317,SLAB)
        b.set(x,68,2318,PAVING)
    b.fill(4726,69,2319,4730,69,2329,'air')
    for x in range(4726,4731):
        for z in range(2319,2330):
            b.set(x,68,z,PAVING if z==2319 else 'gravel' if (x+3*z)%5<2 else 'coarse_dirt')
    # 北横屋西侧敞檐至原岸路。墙内短坪对横屋中扇，沿墙小径接南榭西步口。
    # 2210..2214 属园际墙体，不开放门洞，不动水中夹道和桥下走船层。
    b.fill(4717,68,2225,4719,68,2227,PAVING)
    b.fill(4713,68,2226,4717,68,2228,'andesite')
    b.fill(4713,68,2229,4715,68,2238,'andesite')
    b.fill(4713,69,2226,4719,69,2228,'air')
    b.fill(4713,69,2229,4715,69,2238,'air')
    b.fill(4724,68,2206,4728,68,2209,'andesite')
    b.fill(4724,68,2209,4728,68,2209,PAVING)
    b.fill(4725,68,2203,4727,68,2205,'gravel')
    b.fill(4724,69,2203,4728,69,2209,'air')

    # 沿墙缓折，在旧步线西一格收住。嘉庆记有南墙门，路迹宽窄推拟。
    for x in range(4729,4759):
        z = 2206 if x < 4737 else 2207 if x < 4750 else 2206
        for j in (-1,0,1):
            top = 'gravel' if j==0 and (x*7)%11<8 else 'coarse_dirt'
            b.set(x,68,z+j,top)
            b.set(x,69,z+j,'air')

    # 南岸七间房东侧。准底与书00005462均见横沟向北收窄，墙内另见相对水尾。
    # 只取宫墙外的支汊。墙脚外仍留三格干岸，不猜测闸孔，不在水下铺构件。
    for z in range(2221,2246):
        half = 3 if z<2233 else 4 if z<2240 else 5 if z<2243 else 6 if z<2245 else 8
        b.water(4979-half,z,4979+half,z)


def _ru_south_crossings(b):
    """西沟向南折西后的外河三桥。图71、72及书00005462均画三道，孔制未详。"""
    # 中路对影壁。两侧按河道图间距和现岸落地，石面、起券及栏式推拟。
    # 两岸只做收口，北不穿影壁，南不接未经考定的园外大道。
    for cx,cz,r in ((4410,2555,3),(4442,2554,4),(4472,2554,3)):
        # 北接旧岸草肩。留出两格，避免占地区外扩抹去横路南缘。
        for z in range(2534,cz+22):
            d = 18-abs(z-cz)
            face = 'south' if z < cz else 'north'
            step = 'stone_brick_stairs[facing='+face+']'
            h = 68 + sum(d>n for n in (1,2,5,8))
            radius = r + (2 if d in (-1,0,1) else 1 if d in (-2,2,3) else 0)
            l,u = cx-radius,cx+radius
            # 两端踏前落在土坡上。临水第五排起梁下至少空四格，不进水补基础。
            if d <= 4:
                b.fill(l,66,z,u,h-1,z,'stone_bricks' if d>=0 else 'dirt')
            elif d <= 12:
                spring = 70 + (d>9)
                if h>spring:
                    b.fill(l,spring,z,u,h-1,z,'stone_bricks')
                if d in (9,12):
                    back = 'north' if z < cz else 'south'
                    b.fill(l,spring,z,u,spring,z,'stone_brick_stairs[facing='+back+',half=top]')
            b.fill(l,h,z,u,h,z,PAVING if d>=0 else 'andesite')
            if d<=8:
                b.fill(l,h+1,z,u,h+4,z,'air')
            if d<0:
                for x in (l,u):
                    b.set(x,h,z,PAVING)
                continue
            if d in (1,2,5,8):
                b.fill(l+1,h+1,z,u-1,h+1,z,step)
            for x,i in ((l,1),(u,-1)):
                b.set(x,h,z,'smooth_stone')
                if d in (0,4,9,14,18):
                    b.set(x,h+1,z,'chiseled_stone_bricks')
                    b.set(x,h+2,z,SLAB)
                else:
                    b.set(x,h+1,z,'stone_brick_wall')
                if d in (1,3):
                    b.set(x+i,h,z,'smooth_stone')
                    b.set(x+i,h+1,z,'stone_brick_wall')


def _ru_south_limit(b):
    """楼南对街园界。准底展2及图208只依西北折角取单墙，勿续样1309的旧双线。"""
    # 界在五格楼南约十三格。东西取到东护河外缘投影，南北取到西沟西折处。
    # 两端仅截取临三园的一段。西壁外只走干岸，不顺早图五孔闸去另园引水。
    # 墙脚错石、拨檐砖和青灰脊参照本园外墙做法，随南街干坡分段跌落。
    spine = {(x,2330):68-(x>=4757)-(x>=4856)-(x>=4976)
             for x in range(4720,5101)}
    spine.update({(4720,z):68-(z>=2343)-(z>=2534) for z in range(2331,2557)})
    rubble = ('andesite','stone','stone','tuff','stone','andesite','cobblestone')
    for (x,z), grade in spine.items():
        foot = 66 if 4770<=x<4817 else 64 if x>=4990 else grade
        b.fill(x,foot,z,x,grade+1,z,'stone_bricks')
        for y in range(grade+2,grade+6):
            s = (x+y%2)//2*53 + (z+y%2)//2*31 + y*97
            block = rubble[(s^(s>>5)^(s>>8)) % len(rubble)]
            b.set(x,y,z,'andesite' if (x,z)==(4720,2330) else block)
        b.set(x,grade+6,z,'stone_bricks')
        b.set(x,grade+7,z,'polished_deepslate')
        b.set(x,grade+8,z,'deepslate_brick_slab')
    # 角上只交一次脊，内折处共用一块拨檐。两端不出头，不附会成门柱。
    for (x,z), grade in spine.items():
        for dx,dz in ((0,-1),(1,0),(0,1),(-1,0)):
            if (x+dx,z+dz) not in spine and not (x==5100 and dx==1 or z==2556 and dz==1):
                b.set(x+dx,grade+6,z+dz,'stone_brick_slab[type=top]')

    # 楼下横街已有。楼南的旧轴地面在界前转西，借纵沟东肩走到沟弯。
    # 图未标御路。用土砾窄迹表达墙外隙地，沿原高脊收级，避开沟底与桥脚。
    for x in range(4716,4726):
        for z in range(2326,2329):
            b.set(x,68,z,'gravel' if (x+3*z)%5<2 else 'coarse_dirt')
    trace = ((2325,4715),(2331,4715),(2341,4713),(2374,4713),
             (2381,4711),(2405,4711),(2415,4710),(2443,4710),
             (2456,4708),(2484,4708),(2494,4707),(2517,4707))
    def tread(x,z,h):
        mix = (x*17 + z*19 + x*z)%23
        b.set(x,h-1,z,'dirt')
        b.set(x,h,z,'gravel' if mix<7 else 'coarse_dirt')

    for (a,c),(u,v) in zip(trace,trace[1:]):
        for z in range(a,u):
            x = c+round((v-c)*(z-a)/(u-a))
            for j in (-1,0,1):
                if j and 2332<z<2513 and (x+z*j)%7==0:
                    continue
                tread(x+j,z,68)
    # 2514..16 岸肩自然由东向西低一格，贴变高线落半级，沿原坡脚走。
    for z in range(2514,2517):
        b.set(4705,67,z,'dirt')
        b.set(4705,68,z,'coarse_dirt')
        tread(4704,z,68)
        b.set(4703,67,z,'andesite')
        b.set(4703,68,z,'stone_brick_stairs[facing=east]')
        b.land(4700,z,4702,z,67)
        for x in range(4700,4703):
            tread(x,z,67)
    for z in range(2517,2548):
        x = 4701 if z<2527 else 4700 if z<2532 else 4699 if z<2540 else (
            4698 if z<2543 else 4696 if z<2546 else 4695)
        b.land(x-1,z,x+1,z,67)
        for j in (-1,0,1):
            tread(x+j,z,67)


def _ru_street_galleries(b, marks):
    """图208五大格外的四条窄带。横廊在楼层，北端覆梯，南端仍隔窗望界。"""
    rail = 'mangrove_fence'
    for x,inner in ((4720,4723),(4736,4733)):
        b.fill(x,78,2276,x,78,2316,rail)
        b.fill(x,83,2276,x,84,2316,DARK)
        for z in marks:
            b.set(x,78,z,PAVING)
            b.fill(x,79,z,x,83,z,WOOD)
        # 内柱列到两端横廊为止，原来贴山的窗扇随内列收回。
        b.fill(inner,78,2279,inner,78,2313,WOOD)
        b.fill(inner,79,2279,inner,81,2313,'white_stained_glass_pane')
        b.fill(inner,82,2279,inner,84,2313,'dark_prismarine')
        for lo,hi in zip(marks[1:-2], marks[2:-1]):
            for z in (lo+2,hi-2):
                b.fill(inner,79,z,inner,81,z,'dark_oak_fence')
        for z in (2281,2311):
            b.fill(inner,78,z-1,inner,81,z+1,'air')
        for z in marks:
            b.fill(inner,78,z,inner,83,z,WOOD)
    for z in marks:
        b.fill(4720,84,z,4736,84,z,DARK)
        if 2276<z<2316:
            b.set(4728,83,z,'lantern[hanging=true]')
    # 端间中部留原朝向的槛窗。两旁敞栏，转角过人。
    for z in (2276,2316):
        b.fill(4721,83,z,4735,83,z,DARK)
        b.fill(4725,78,z,4731,82,z,WHITE)
        b.fill(4726,79,z,4730,81,z,'dark_oak_fence')
        for x in (4725,4731):
            b.fill(x,78,z,x,82,z,WOOD)
        for x in (4721,4722,4724,4732,4734,4735):
            b.set(x,78,z,rail)
    # 南内扇中留三格，通到望窗即止。北内檐下临梯井，栏与两侧护栏相连。
    for z in (2279,2313):
        b.fill(4724,82,z,4732,82,z,'dark_prismarine')
        for x in (4725,4731):
            b.fill(x,78,z,x,83,z,WOOD)
        for x in (4724,4732):
            b.set(x,78,z,WOOD)
            b.fill(x,79,z,x,81,z,'white_stained_glass_pane')
    for x in (4726,4730):
        b.fill(x,78,2313,x,81,2313,'dark_oak_fence')
    # 梯井口梁底须到 Y78，走上第三步时身后仍占前一列。
    b.fill(4726,78,2279,4730,78,2279,'spruce_stairs[half=top,facing=north]')
    b.fill(4726,79,2279,4730,79,2279,rail)
    for x in (4725,4731):
        b.fill(x,78,2280,x,78,2282,'dark_oak_fence')
    b.fill(4725,77,2276,4731,77,2276,'stripped_spruce_log[axis=x]')
    b.fill(4726,77,2277,4730,77,2277,'spruce_planks')
    b.fill(4726,77,2278,4730,77,2278,'spruce_slab[type=top]')

    # 东西街洞，券脸收在原台沿内。石色与分缝推拟，不向街面另下柱。
    for x,edge in ((4720,4719),(4736,4737)):
        for z,face in ((2293,'north'),(2299,'south')):
            s=1 if z<2296 else -1
            b.set(x,73,z,'polished_andesite_stairs[facing='+face+',half=top]')
            b.set(x,74,z,'smooth_stone')
            b.set(x,75,z+s,'polished_andesite_stairs[facing='+face+',half=top]')
            b.set(edge,74,z,'polished_andesite_stairs[facing='+face+',half=top]')
            b.set(edge,75,z,'smooth_stone')
            b.set(edge,75,z+s,'polished_andesite_stairs[facing='+face+',half=top]')
            b.set(edge,76,z+s,'polished_andesite')
        b.set(edge,76,2296,'smooth_quartz')


def _ru_dry_abutments(b):
    """南墙外北夹道。横沟两头沿原岸，五梁只在干地收头。"""
    # 准底及河道图可定夹道对横屋、南接楼北台。梁座、散水和踏步推拟。
    # 北端三排梁下横路另有整坡工序，连上空也避开。只在五梁间加横枋。
    for x in range(4720,4736,4):
        b.fill(x+1,70,2249,x+3,70,2249,'dark_oak_log[axis=x]')
    # 南端贴砖台。五处石垫上铺横木，支承原纵梁。
    b.fill(4720,67,2273,4736,68,2273,'stone_bricks')
    b.fill(4720,69,2273,4736,69,2273,'dark_oak_log[axis=x]')
    for x in range(4720,4737,4):
        b.set(x,68,2273,'polished_andesite')
    b.fill(4720,67,2274,4736,68,2274,'stone_bricks')
    b.fill(4720,69,2274,4736,69,2274,'smooth_stone')
    # 桥下旧土在水前突起一至两格。顺原沟不齐的两条干岸退坡。
    # 只限梁影内的干列。北岸从 X4725 起多伸一格，南岸从 X4723 起。
    b.land(4720,2249,4736,2249,67)
    b.land(4725,2250,4736,2250,66)
    b.land(4723,2270,4736,2270,66)
    b.land(4720,2271,4736,2272,67)
    for z,start in ((2249,4720),(2250,4725),(2270,4723),(2271,4720),(2272,4720)):
        for x in range(start,4737):
            edge = z in (2250,2270) or (z==2249 and x<4725) or (z==2271 and x<4723)
            h = 66 if z in (2250,2270) else 67
            i = (x*3+z+x*z)%11
            if edge:
                b.set(x,66,z,'tuff' if i<3 else 'andesite')
            if h==67:
                b.set(x,67,z,('gravel','tuff','andesite','stone')[i%4])
    # 楼北台两腋贴阶沿收水，南到街边，北绕角降至干岸，止于原水线以南。
    for sign in PAIR:
        x = 4728 + sign*10
        for z in range(2275,2293):
            b.set(x,68,z,PAVING if z in (2275,2276,2292) else 'andesite')
            b.set(x+sign,68,z,'andesite' if z in (2275,2292) else 'gravel')
        b.set(x-sign,68,2275,'smooth_stone')
        b.set(x-sign,68,2274,'smooth_stone')
        b.set(x,68,2274,'andesite')
        b.set(x,68,2273,'stone_brick_stairs[facing=south]')
        b.land(x,2272,x+2*sign,2272,67)
        for j in range(3):
            b.set(x+sign*j,67,2272,'andesite' if j<2 else 'gravel')


def _ru_street_returns160(b):
    """如园墙外。准底定横屋与夹道的错位，街楼在西沟桥东。券脚、收边和闭扇细部推拟。"""
    # 横屋西出一小段。夹道西墙止于敞檐枋下，西侧三格留给原上夹道的来路。
    b.set(4720, 74, 2224, 'stripped_dark_oak_log')
    # 北面既有五格闭门。上下枋收在两柱间，合缝只分材，不向身后宫墙开口。
    b.fill(4724, 74, 2216, 4728, 74, 2216, 'dark_oak_log[axis=x]')
    b.fill(4726, 69, 2216, 4726, 73, 2216, 'stripped_dark_oak_log')
    for x in (4723, 4729):
        b.set(x, 69, 2216, PAVING)

    # 东西券脸的压边原来只在起券以上出一格。把两端各一对垛脚接回原基石，
    # 不占 Z2293..2299 的七格横街，不动西侧桥肩或跨沟夹道。
    for x, side in ((4719, -1), (4737, 1)):
        for z in (2292, 2300):
            b.fill(x, 69, z, x, 74, z, 'smooth_stone')
            for y in (69, 73):
                b.set(x, y, z, PAVING)
        # 南台脚沿原石边接街面，外缝用砾。两角退一格与楼南旧散水交接。
        for z in range(2300, 2319):
            joint = z in (2300, 2316, 2318)
            b.set(x + side, 68, z, PAVING if joint else 'andesite')
            b.set(x + 2 * side, 68, z, 'andesite' if joint else 'gravel')
            if side > 0:  # 东路比西路离台多一格。
                b.set(4740, 68, z, PAVING if joint else 'andesite')


def _ru_outer_street(b):
    """南墙外。准底的五个大格与西沟缺口对看，非墙内虚榭。"""
    from timber import _Frame, _roof, _brackets
    cut = 'stone_brick_stairs[facing={}]'
    lamp = 'lantern[hanging=true]'
    pier = 'stone_bricks'
    # 样1309西沟窄跨，两岸放脚。水面不落柱，跨中抬两步。
    for x in range(4669, 4751):
        depth = 4 if 4678 <= x <= 4711 else 3
        mid = min(x-4681, 4709-x)
        y = 68 + sum(mid >= j for j in (-2, -1, 3, 6))
        side = 'east' if x < 4695 else 'west'
        if mid <= 0:
            # 保留街下原基槽宽度。样1309摹图、书00005462均见西沟桥两端外张。
            b.fill(x,66,2296-depth,x,67,2296+depth,pier if mid >= -3 else 'dirt')
            if -6 <= mid < 0:
                # 肩石只贴干岸。按桥身两栏距八格推端柱距十二格，岸上再收回街宽。
                depth = (5,5,6,6,5,4)[-mid-1]
            if y > 68:
                b.fill(x,68,2296-depth,x,y-1,2296+depth,pier)
        elif y > 70:
            b.fill(x,70,2296-depth,x,y-1,2296+depth,pier)
            if mid >= 6:
                b.fill(x,70,2296-depth,x,70,2296+depth,'air' if mid>6 else cut.format(side+',half=top'))
            if mid >= 10:
                b.fill(x,71,2296-depth,x,71,2296+depth,'air' if mid>10 else cut.format(side+',half=top'))
        b.fill(x,y,2296-depth,x,y,2296+depth,PAVING if mid>=-3 else 'andesite')
        if mid in (-3,-2,2,5):
            half = 4 if mid < 0 else 3
            b.fill(x,y+1,2296-half,x,y+1,2296+half,cut.format(side))
        for sign in PAIR:
            z = 2296 + sign*depth
            if mid >= -3:
                # 护石折角搭接，踏面最外一列与端柱分开。
                if mid in (-1,-3):
                    b.set(x,y,z-sign,'smooth_stone')
                    b.set(x,y+1,z-sign,'stone_brick_wall')
                b.set(x,y,z,'smooth_stone')
                b.set(x,y+1,z,'stone_brick_wall')
                if mid in (-3,0,4,8,14):
                    b.set(x,y+1,z,'smooth_stone')
                    b.set(x,y+2,z,SLAB)
            elif mid >= -6 or x%3 == 0:
                b.set(x,y,z,PAVING)
    # 干岸路肩在下方随外街一起接入。
    _ru_street_approaches(b)

    # 两座砖台夹出东西街洞。图208横向双线分出两端各一窄格，中央五间。
    marks = (2276,2279,2286,2293,2299,2306,2313,2316)
    for a,c in ((2276,2292),(2300,2316)):
        b.fill(4720,66,a,4736,76,c,pier)
        b.fill(4719,67,a,4737,68,c,'smooth_stone')
        b.fill(4719,75,a,4737,75,c,'polished_andesite')
        for x in (4720,4736):
            for z in (a,c):
                b.fill(x,69,z,x,74,z,PAVING)
        for x in (4720,4736):
            for z in (a+2,c-2):
                b.fill(x,70,z,x,73,z,'andesite')
        for x in (4719,4737):
            b.fill(x,69,a+1,x,69,c-1,SLAB)
    for sign in PAIR:
        z = 2296+3*sign
        b.fill(4720,74,z,4736,75,z,pier)
        b.fill(4720,73,z,4736,73,z,cut.format(('south' if sign>0 else 'north')+',half=top'))
        b.fill(4720,75,z-sign,4736,75,z-sign,cut.format(('south' if sign>0 else 'north')+',half=top'))
        b.set(4728+6*sign,75,2296,lamp)
    b.fill(4719,76,2275,4737,76,2317,'smooth_stone')
    for x in (4719,4737):
        for z in marks:
            b.set(x,76,z,'chiseled_stone_bricks')
    b.fill(4719,77,2275,4737,77,2317,'spruce_planks')
    frame = _Frame(b,4728,2296,'e')
    cols = tuple(z-2296 for z in marks)
    for sign in PAIR:
        _brackets(frame,cols,8*sign,sign,77,85,'garden',2)
    _roof(frame,85,41,17,2,'xie','gray','garden',cols)

    # 准底在横沟两端划界，卷首沿轴夹白。跨沟段架梁，不把水口填平。
    for x in (4720,4724,4728,4732,4736):
        b.fill(x,70,2246,x,70,2274,'dark_oak_log[axis=z]')
    for z in range(2224,2276):
        y = 68+sum(z >= edge for edge in (2236,2238,2240,2242))
        if z<=2245 or z>=2275:
            b.fill(4720,66,z,4736,y-1,z,pier if z>=2235 else 'dirt')
        else:
            b.fill(4720,71,z,4736,71,z,'spruce_planks')
        b.fill(4720,y,z,4736,y,z,PAVING if z<=2245 or z>=2275 else DARK)
        if z in (2235,2237,2239,2241):
            b.fill(4721,y+1,z,4735,y+1,z,cut.format('south'))
        for x in (4720,4736):
            b.fill(x,y+1,z,x,y+4,z,'white_terracotta')
            b.set(x,y+1,z,pier)
            b.set(x,y+5,z,'deepslate_tiles')
            if z%7==0:
                b.fill(x,y+2,z,x,y+4,z,pier)
                b.set(x,y+6,z,'polished_deepslate_slab')
    b.fill(4726,73,2276,4730,77,2282,'air')
    b.fill(4726,72,2276,4730,72,2277,PAVING)
    for i in range(5):
        b.fill(4726,73+i,2278+i,4730,73+i,2278+i,'spruce_stairs[facing=south]')
        if i:
            b.fill(4726,73,2278+i,4730,72+i,2278+i,STONE)
    _ru_street_galleries(b,marks)

    # 北端横屋止于原南墙之外，保留现状宫墙实墙和墙脚。东边另有短排三格。
    b.fill(4715,68,2215,4737,68,2224,PAVING)
    b.fill(4716,69,2216,4736,74,2216,'white_terracotta')
    for x in (4716,4723,4729,4736):
        b.fill(x,69,2216,x,75,2216,WOOD)
        b.fill(x,69,2224,x,75,2224,WOOD)
        b.fill(x,75,2216,x,75,2224,DARK)
    for x in (4716,4736):
        b.fill(x,69,2217,x,74,2223,WHITE)
        b.fill(x,69,2215,x,75,2215,pier)
        b.fill(x,70,2214,x,75,2214,pier)
        b.set(x,76,2214,'deepslate_tiles')
    for z in (2216,2224):
        b.fill(4716,75,z,4736,75,z,DARK)
    b.fill(4724,69,2216,4728,73,2216,'mangrove_planks')
    b.fill(4724,70,2216,4728,70,2216,DARK)
    b.set(4726,74,2224,lamp)
    _roof(_Frame(b,4726,2220,'s'),76,21,9,1,'gable','gray','service',(-10,-3,3,10))
    hall(b,4832,69,2224,19,9,bays=3,base=1,h=6,overhang=2,
         roof='gable',style='service',interior=False)
    # 南檐阶下原有两行浅洼，留其降势。
    b.fill(4830,68,2233,4834,68,2233,cut.format('north'))
    b.fill(4830,68,2234,4834,68,2234,cut.format('south'))
    _ru_south_limit(b)
    _ru_south_crossings(b)
    _ru_dry_abutments(b)
    _ru_street_returns160(b)


def ru_street_foot184(A,low,ox=0,oz=0):
    """如园过街楼北台。横沟南岸的干沿仅接旧踏下口，楼南不续夹墙或上层。"""
    from blockstates import sid
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    if not (0<=4715-ox<=4739-ox<A.shape[2] and 0<=2270-oz<2293-oz<A.shape[0]
            and 0<=65-low<73-low<A.shape[1]):
        raise ValueError('R184 缺如园楼北干台或西桥东肩')
    def require(x,y,z,t):
        if get(x,y,z)!=sid(t):
            raise ValueError(('R184 需核校原台',x,y,z,t,get(x,y,z)))

    # 台、阶、梁和券下街均先于此步完成。不要以分区地形脚印接这两个低口。
    stair='stone_brick_stairs[facing=south]'
    require(4715,68,2292,'polished_andesite')
    require(4717,68,2292,'andesite')
    require(4716,68,2293,'polished_andesite')
    require(4719,65,2270,'water')
    require(4728,72,2272,'dark_oak_planks')
    edits=[(4716,68,2292,'grass_block','andesite')]
    for x,side,lip,old in ((4718,-1,'tuff','gravel'),(4738,1,'grass_block','grass_block')):
        j=x-side
        require(x,68,2273,stair)
        require(x,67,2272,'andesite')
        require(x+side,67,2272,'andesite')
        require(j,68,2274,'smooth_stone')
        require(j,66,2272,'dirt')
        require(j,69,2272,'air')
        require(j-side,70,2272,'dark_oak_log[axis=z]')
        require(j-side,69,2273,'dark_oak_log[axis=x]')
        # 原梁下石砾顶为脚面68，和两侧踏前同高。角外各有一列土石高出一格。
        edits.extend(((j,68,2272,lip,'air'),(j,67,2272,'dirt','andesite'),
                      (j,68,2273,'grass_block','smooth_stone'),
                      (x+side,68,2273,old,stair),(x+side,68,2274,'grass_block','andesite')))
    todo=[]
    for x,y,z,old,new in edits:
        if get(x,y,z)!=sid(new):
            require(x,y,z,old)
            todo.append((x,y,z,sid(new)))
    for x,y,z,t in todo:
        A[z-oz,y-low,x-ox]=t
    return len(todo)


def ru_crossing171(A, low, ox=0, oz=0):
    """如园墙外夹道与西沟桥。地形落定后收干台脚，勿把低桥当陆基扩岸。"""
    from blockstates import NAME, sid
    todo = {}
    def at(x,y,z):
        return NAME[int(A[z-oz,y-low,x-ox])]
    def face(x,y,z,new,old):
        t = at(x,y,z)
        if t != new:
            assert t in old, ('如园街脚',x,y,z,t)
            todo[z-oz,y-low,x-ox] = sid(new)
    # 夹道下两段岸石，沿既有错缝到常水位。沟内不加墩。
    for z,lo,hi in ((2249,4720,4724),(2250,4725,4736),(2270,4723,4736),(2271,4720,4722)):
        for x in range(lo,hi+1):
            assert at(x,66,z) in ('andesite','tuff')
            face(x,65,z,'andesite' if (x+2*z)%5 < 3 else 'tuff',('dirt',))
    # 西沟桥放脚内，压实原砖台下的一皮。迎水端收在既有岸内。
    for z in range(2292,2301):
        for x in (4682,4683,4684,4705,4706,4707,4708):
            assert at(x,69,z) == 'stone_bricks'
            face(x,68,z,'stone_bricks',('grass_block','coarse_dirt','gravel','andesite'))
        for x,dx in ((4684,1),(4705,-1)):
            assert at(x+dx,65,z) == 'water'
            for y,t in ((65,'andesite'),(66,'stone_bricks'),(67,'polished_andesite')):
                face(x,y,z,t,('dirt',))
    # 横屋西口两道旧半阶之间仍按坡高，接尽原三格石路。
    for x in range(4713,4716):
        assert at(x,68,2243) == at(x,67,2247) == 'andesite_slab'
        for z in (2239,2240,2241,2242,2244,2245,2246):
            y = 68 if z < 2243 else 67
            face(x,y,z,'andesite',('grass_block',))
            face(x,y+1,z,'air',('fern','grass'))
    for p,t in todo.items():
        A[p] = t
    return len(todo)



def _ru_north_yard(g):
    """如园西门内，准底北五间与西三间之间留窄院。门、亭、池三点仍循旧位。"""
    b=g.b
    # 588 文件97 西边一线接北屋山头，向里另有一线贴西厢背面。
    # 以西门为准，窄院净九格。东侧取准底两段折墙，墙头交给桥北小屋。
    g.fence((1231,817),(1231,804.75))
    g.fence((1240.5,803),(1243,803),(1243,809.25),(1244,809.25))
    g.fence((1233.5,805),(1233.5,806.75))
    g.fence((1233.5,811.25),(1233.5,812.5))
    # 留住西门里原有两跨。北屋外廊只随屋身，东端止在院墙内，不越亭角。
    g.walk((1233,815),(1233,812))
    hall(b,4687,69,2062,39,11,bays=5,style='study',roof='juan',base=1,overhang=2,interior=False)
    hall(b,4682,69,2084,19,9,bays=3,style='service',facing='e',roof='gable',
         base=1,h=6,overhang=2,interior=False)
    # 北列以屋为界，后檐改槛窗，东梢前小格按一间披檐处理，不另题作屋。
    b.fill(4684,69,2055,4690,69,2055,'air')
    b.fill(4684,70,2057,4690,70,2057,STONE)
    b.fill(4684,71,2057,4690,74,2057,'light_gray_stained_glass_pane')
    for x in (4684,4687,4690):
        b.fill(x,71,2057,x,74,2057,'spruce_log')
    b.fill(4684,75,2057,4690,75,2057,'dark_oak_log[axis=x]')
    b.fill(4699,69,2069,4707,69,2074,'smooth_stone')
    for x in (4699,4706):
        b.set(x,70,2073,'polished_andesite')
        b.fill(x,71,2073,x,74,2073,WOOD)
        b.fill(x,75,2067,x,75,2073,'dark_oak_log[axis=z]')
    b.fill(4699,74,2073,4706,74,2073,'dark_oak_log[axis=x]')
    b.fill(4699,75,2073,4706,75,2073,'dark_prismarine')
    b.fill(4698,76,2069,4707,76,2071,'deepslate_tiles')
    b.fill(4698,76,2072,4707,76,2073,'deepslate_tile_slab')
    b.fill(4698,75,2074,4707,75,2074,'deepslate_tiles')
    b.fill(4698,75,2075,4707,75,2075,'deepslate_tile_slab')
    b.fill(4698,75,2072,4707,75,2072,'dark_oak_log[axis=x]')
    b.fill(4700,69,2075,4704,69,2075,'stone_brick_stairs[facing=north]')
    # 东向三间檐下。阶和折径绕过堂前原石，不挪石让路。
    b.fill(4687,68,2083,4699,68,2085,'andesite')
    b.fill(4698,68,2070,4700,68,2093,'andesite')
    b.fill(4685,68,2070,4698,68,2071,PAVING)
    b.fill(4687,68,2084,4689,68,2103,'andesite')
    b.fill(4700,68,2076,4704,68,2084,'andesite')
    b.fill(4703,68,2085,4705,68,2086,PAVING)
    b.fill(4696,69,2069,4698,69,2069,'stone_brick_stairs[facing=north]')
    # 厢房背后夹院用素砖散水。檐口、室内长案及靠墙格架皆从简拟置。
    b.fill(4669,68,2069,4670,68,2098,STONE)
    b.fill(4675,68,2069,4677,68,2097,PAVING)
    b.fill(4671,68,2083,4676,68,2085,'andesite')
    b.fill(4675,69,2095,4676,69,2095,'stone_brick_stairs[facing=south]')
    b.fill(4672,69,2069,4675,69,2069,'stone_brick_stairs[facing=north]')
    for j in (2078,2090):
        b.fill(4679,70,j-1,4679,72,j+1,'bookshelf')
        b.fill(4683,70,j-1,4684,70,j+1,'spruce_slab')
    for i in PAIR:
        x=4687+i*14
        b.fill(x-2,70,2058,x+2,72,2058,'bookshelf')
        b.fill(x-2,70,2063,x+2,70,2063,'dark_oak_slab[type=top]')
        for j in PAIR:
            b.set(x+j*2,70,2063,'dark_oak_planks')
        b.fill(x-1,71,2063,x+1,71,2063,'light_gray_carpet')
        b.fill(x-1,70,2061,x+1,70,2061,'spruce_stairs[facing=north]')


def _ru(g):
    """61 如园嘉庆重修后。含碧楼北度桥，清瑶榭坐于洞山，延清堂面荷池。"""
    b = g.b
    g.ground(1231,798,1268,823)
    g.ground(1260,797,1309,832)
    g.ground(1309,800,1324,830)
    g.paving((1229,826),(1235,819),(1235,810),(1246,810),(1253,819),(1262,819))
    g.paving((1295,807),(1295,796))
    g.paving((1253,819),(1253,825))
    g.paving((1295,803),(1279,803),(1266,803),r=2)
    # 曲折入园，粉墙辟月洞，与门外斜向小桥相接。
    _ru_north_yard(g)
    g.fence((1231,817),(1241.25,817))
    g.moon(1235,817)
    g.entry(1231,814,13,'w')
    g.paving((1229,826),(1229,814),(1234,814))
    g.house(1245,811,17,9,face='w',roof='juan',inside=False)
    g.kiosk(1240,811,9,4)
    g.rock(1237,807,4,6)
    # 西南五间屋前出三间。与南岸七间含碧楼分开。
    _ru_south_rooms(g)
    g.pool(1258,828.5,23,10,4)
    g.bends((1253,825),(1253,827),(1255,829),(1255,832),wet=False)
    _ru_pool_shelter(b)
    # 两组石景分别围住三间屋和小亭。
    g.walk((1251,806),(1251,801),(1260.25,801))
    g.house(1268,801,25,11,style='garden',roof='juan')
    for p in ((1264,807,7,10),(1261,810,5,6),(1266,809,4,7)):
        g.rock(*p)
    _ru_west(g)
    g.tree(1247,806,9,True)
    # 叠石山四通，下层开穿山洞，上置小榭。由南登顶。
    g.rock(1278,812,16,18,True)
    x,z=P(1278,812)
    b.fill(x-8,82,z-9,x+8,83,z+9,'andesite')
    b.fill(x-9,84,z-10,x+9,88,z+10,'air')
    # 《乾隆御品圆明园》图208，山顶为南北向长方形，外周带廊。
    # 南向踏步入榭，东西两面开间对水。三间及卷棚为读图推定。
    g.house(1278,812,17,11,3,style='study',roof='juan_xie',face='e',y=84,h=7,inside=False)
    b.fill(x-5,85,z-8,x+5,89,z+8,'air')
    for i in PAIR:
        for j in (-8,-3,3,8):
            b.fill(x+5*i,85,z+j,x+5*i,89,z+j,WOOD)
            b.set(x+5*i,85,z+j,'smooth_stone')
            b.set(x+5*i,89,z+j,'dark_prismarine')
        for j in (-7,4):
            b.fill(x+5*i,85,z+j,x+5*i,85,z+j+3,'dark_oak_fence')
            b.fill(x+4*i,85,z+j,x+4*i,85,z+j+3,'spruce_slab')
        b.fill(x+2*i,85,z-8,x+2*i,89,z-8,WOOD)
        b.fill(x+2*i,85,z+8,x+2*i,89,z+8,WOOD)
    b.fill(x-6,84,z+9,x+6,84,z+9,'smooth_stone')
    b.fill(x-2,84,z+9,x+2,84,z+9,'andesite_stairs[facing=north]')
    for j in range(15):
        b.fill(x-2,69,z+10+j,x+2,83-j,z+10+j,'andesite')
        b.fill(x-2,83-j,z+10+j,x+2,83-j,z+10+j,'andesite_stairs[facing=north]')
        b.fill(x-2,84-j,z+10+j,x+2,88-j,z+10+j,'air')
    g.visit('如园清瑶榭',1279,812,84)
    # 荷池北的正殿，北接码头，南临月台。
    _ru_water(g)
    _ru_cave(b,x,z)
    _ru_turn(b,x,z)
    _ru_plank(b)
    _ru_lotus(b)
    _ru_willow(b)
    _ru_yanqing_frame(g)
    x,z=P(1295,802)
    _apron(b,x,z+15,20,8,3,(-13,0,13),True)
    b.fill(x-2,80,z+14,x+2,80,z+14,'blue_terracotta')
    b.plaque(x,80,z+15,'延清堂')
    _ru_yanqing(b,x,z)
    _ru_north_bays(g)
    _ru_square_court(g)
    # 图91、208楼后仅见通至园角的南界。沿用总装宫墙，撤旧稿另设的内折墙。
    # 两山散水与后阶接合在 _ru_hanbi_terrace 中处理。
    g.rock(1309,804,7,8)
    for j in range(6):
        g.rock(1314+3*sin(j*1.6),801+4*j,7+(j%2),9+j%4,j in (2,4))
    _ru_east(g)
    g.tree(1320,805,10)
    g.tree(1285,828,9,True)
    g.dock(1295,794,17,9)
    g.visit('如园',1295,807,71)
    _ru_outbuildings(g)
    _ru_west_path(g)
    _ru_west_boundary(b)
    _ru_creek_return(b)
    _ru_rock_walk(g)
    _ru_grotto(g)
    _ru_folded_steps(g)
    _ru_crag(b,4856,2096)
    _ru_lookouts(b,4856,2096)
    _ru_north_slope(g)
    _ru_lookouts(b,5020,2100,east=True)
    _ru_ring_entry(b)
    _ru_stone_pass(b)
    _ru_rock_faces(b)
    _ru_outer_street(b)


def _jian_ranges(g):
    """图206东侧两排短房。按各自长度折算进深，保留南排向东错近一间的关系。"""
    b=g.b
    wood='stripped_spruce_log'
    beam='dark_oak_log[axis=x]'
    # 图206定两排之间相距约63格，图91约61格。七间北端与漱琼斋北檐近平。
    # 北排南端须在垂花门稍南，不能落在临溪小间南边。留出旧穿行线下的旱岸。
    b.fill(5048,68,1729,5055,68,1765,'andesite')
    b.fill(5048,68,1767,5055,68,1769,PAVING)
    b.fill(5056,68,1745,5061,68,1748,PAVING)
    b.fill(5045,68,1767,5047,68,1769,PAVING)
    b.fill(5046,68,1749,5047,68,1766,'andesite')
    b.fill(5059,68,1749,5061,68,1766,'andesite')
    # 西、东柱线，南北分间，两排各有出入口。南排正中是柱缝，避开通用奇数分间。
    for left,right,zs,doors in (
            (5049,5054,(1730,1735,1740,1744,1749,1754,1759,1764),(3,)),
            (5053,5058,(1827,1832,1837,1842,1846,1851,1855),(1,4))):
        lo,hi=zs[0],zs[-1]
        mid=(left+right)//2
        through=len(doors)==1
        b.fill(left-1,69,lo-1,right+1,69,hi+1,'andesite')
        b.fill(left,69,lo,right,69,hi,STONE)
        for z in (lo,hi):
            b.fill(left,70,z,right,70,z,STONE)
            b.fill(left,71,z,right,74,z,'white_terracotta')
            b.fill(left+1,71,z,right-1,72,z,'white_stained_glass_pane')
            b.fill(mid,71,z,mid,72,z,wood)
        for side,a in ((-1,left),(1,right)):
            b.fill(a,74,lo,a,74,hi,'dark_oak_log[axis=z]')
            b.fill(a+side,74,lo,a+side,74,hi,'spruce_slab[type=top]')
            facing='west' if side>0 else 'east'
            for z in zs:
                b.set(a,70,z,PAVING)
                b.fill(a,71,z,a,73,z,wood)
                b.set(a+side,74,z,beam)
                b.set(a+side,73,z,'dark_oak_stairs[half=top,facing='+facing+']')
            for j,(u,v) in enumerate(zip(zs,zs[1:])):
                if j in doors and (side<0 or through):
                    b.fill(a,73,u+1,a,73,v-1,'dark_oak_slab[type=top]')
                    b.fill(a+side,69,u+1,a+side,69,v-1,'stone_brick_stairs[facing='+facing+']')
                    if side<0:
                        b.fill(5045,68,u+1,a-2,68,v-1,PAVING)
                    continue
                b.fill(a,73,u+1,a,73,v-1,'spruce_planks')
                b.fill(a,70,u+1,a,70,v-1,STONE)
                b.fill(a,71,u+1,a,72,v-1,'white_stained_glass_pane')
                if side>0 and j in (0,len(zs)-2):
                    b.fill(a,71,u+1,a,72,v-1,'white_terracotta')
                elif v-u==4:
                    b.fill(a,71,u+2,a,72,u+2,wood)
        # 上架随柱落梁，图206两排宽均约十像素，进深各五格，两排灰瓦硬山各收在山墙边。
        for z in zs:
            b.fill(left,74,z,right,74,z,beam)
            b.fill(left+1,75,z,right-1,75,z,beam)
        for x in range(left-2,right+3):
            k=min(x-left,right-x)+2
            y=75+k//2
            if k>=2:
                b.fill(x,y-1,lo,x,y-1,hi,'dark_oak_log[axis=z]')
            if k==4:
                b.fill(x,y-2,lo,x,y-2,hi,'spruce_planks')
            b.fill(x,y,lo,x,y,hi,'deepslate_tiles' if k%2 or k==4 else 'deepslate_tile_slab')
            if k==4:
                b.fill(x,y+1,lo,x,y+1,hi,'polished_deepslate_slab')
            for z in (lo,hi):
                if k>=2:
                    b.fill(x,75,z,x,y-1,z,'white_terracotta')
                b.set(x,y,z,'polished_deepslate')
        # 北排明间穿堂，南排两组三间各开一门。板壁当中留口，贴墙矮架不遮通道。
        for z in ((zs[3],zs[4]) if through else (zs[3],)):
            for x in (left+1,right-1):
                b.fill(x,70,z,x,72,z,'spruce_planks')
                b.fill(x,71,z,x,72,z,'white_stained_glass_pane')
            b.fill(left+1,73,z,right-1,73,z,DARK)
        for i,z in ((1,lo),(-1,hi)):
            x=right-1
            b.fill(x,70,z+i,x,70,z+3*i,'spruce_slab')
            for d in (1,3):
                b.fill(x,70,z+d*i,x,72,z+d*i,wood)
            b.set(x,72,z+2*i,'spruce_slab[type=top]')
            if through:
                b.fill(left+1,70,z+5*i,left+1,70,z+7*i,'spruce_slab')


def _jian_creek(g):
    """东廊向溪凸出一格间，南侧下阶沿水尾折回东岸。图206未见跨溪桥。"""
    b=g.b
    gallery(b,5026,69,1772,5030,1772,width=7)
    # 西端借原廊两柱，东端临溪做矮槛，小坐处与南边的出路错开。
    b.fill(5027,69,1769,5030,69,1775,PAVING)
    b.fill(5027,69,1770,5029,69,1774,STONE)
    b.fill(5027,70,1769,5029,70,1769,'dark_oak_stairs[facing=north]')
    b.fill(5027,69,1776,5029,69,1776,'stone_brick_stairs[facing=north]')
    # 图206凸间隔溪斜向北排山面。矮槛降至坐板高，原有出阶和柱缝保留。
    b.fill(5030,70,1770,5030,70,1774,'dark_oak_slab')
    for z in (1769,1775):
        b.fill(5026,74,z,5030,74,z,'dark_oak_log[axis=x]')
        for x,d in ((5027,'west'),(5029,'east')):
            b.set(x,73,z,'spruce_stairs[facing='+d+',half=top]')
    b.fill(5026,75,1772,5030,75,1772,'spruce_log[axis=x]')
    for z in (1770,1774):
        b.set(5030,70,z,DARK)
        b.set(5030,71,z,'dark_oak_planks')
        b.set(5030,73,z,'dark_oak_stairs[half=top,facing='+('north' if z<1772 else 'south')+']')
    b.fill(5030,74,1769,5030,74,1775,'dark_oak_log[axis=z]')
    b.set(5030,75,1772,'dark_oak_log[axis=x]')


def _jian_open_hall(g):
    """图206坞西第五至第七间凸出的三格。北、明两间均通，南次间可坐。"""
    b=g.b
    # 坞首齐芳晖楼南檐。榭身两山落在第五、八排，后柱和坞廊共缝。
    g.house(1321.75,765.25,17,7,3,style='garden',roof='juan',face='w',inside=False)
    b.fill(5028,70,1901,5034,74,1917,'air')
    zcols=(1901,1906,1912,1917)
    for x in (5028,5034):
        b.fill(x,74,1901,x,74,1917,'dark_oak_slab[type=top]')
        for z in zcols:
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,74,z,WOOD)
            for s in PAIR:
                if 1901<=z+s<=1917:
                    b.set(x,74,z+s,'dark_oak_stairs[half=top,facing='+('north' if s>0 else 'south')+']')
    for z in zcols:
        b.fill(5029,74,z,5033,74,z,'dark_oak_log[axis=x]')
        for x in (5029,5033):
            b.set(x,73,z,'dark_oak_stairs[half=top,facing='+('west' if x<5031 else 'east')+']')
    # 侧开扇口与踏步按穿行拟设。前后都以三格小口区别于五格明间。
    for lo,hi in ((1903,1905),(1907,1911)):
        b.fill(5026,69,lo,5026,69,hi,'stone_brick_stairs[facing=east]')
        b.fill(5035,69,lo,5035,69,hi,'stone_brick_stairs[facing=west]')
        b.fill(5036,69,lo,5036,69,hi,'air')
    for a in (5028,5034):
        b.set(a,70,1902,DARK)
        b.set(a,71,1902,'dark_oak_slab')
    # 西靠湖，东临坞。南次间沿两面设坐槛，临坞栏面压低，站立仍能见水。
    b.fill(5028,70,1913,5028,70,1916,'dark_oak_stairs[facing=west]')
    b.fill(5029,70,1913,5029,70,1916,'spruce_slab')
    b.fill(5034,70,1913,5034,70,1916,'dark_oak_slab[type=top]')
    for z in (1913,1916):
        b.set(5034,70,z,DARK)
    for z in (1901,1917):
        b.fill(5029,70,z,5033,70,z,DARK)
        b.fill(5029,71,z,5033,71,z,'spruce_slab')
    for x in (5030,5032):
        b.set(x,70,1916,'dark_oak_stairs[half=top,facing='+('west' if x<5031 else 'east')+']')
    b.set(5031,70,1916,'spruce_slab[type=top]')
    for z in (1906,1912):
        b.set(5035,74,z,'dark_oak_log[axis=x]')
        b.set(5035,73,z,'lantern[hanging=true]')
    for z in (1903,1914):
        b.fill(5029,74,z,5033,74,z,'dark_oak_log[axis=x]')
        b.set(5031,73,z,'lantern[hanging=true]')


def _jian_dockside(b):
    """《全图准底》坞首短折和两岸长带。图206两边各十三格，西面接三格、二格两个外凸部分。
    取作轻木廊，两处凸出均在西侧。屋面、栏槛、柱高与间距转译为拟，未据此跨水架桥。
    """
    # 图91、206均见短横带接在三间楼南檐。廊东段随坞头南移，
    # 楼东沿山墙借檐，与楼北横廊在原转角相接，不重落三间正身的柱。
    zs=(1881,1886,1891,1896,1901,1906,1912,1917,1922,1927,1933,1938,1943,1949)
    bx,bz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    # 承接原石帮，南端九格水口不变。短横廊下为坞首陆台。
    for x in (5036,5052):
        for a in range(x-2,x+3):
            for z in range(1867 if x==5036 else 1877,1950):
                if a>=5050 and z>=1947:
                    b.set(a,67,z,STONE)
                if b.get(a,68,z) is None:
                    b.set(a,68,z,PAVING if abs(x-a)==2 else 'andesite')
    b.fill(5040,66,1871,5048,67,1871,'dirt')
    b.fill(5040,64,1872,5048,67,1881,STONE)
    b.fill(5039,68,1877,5049,68,1881,'andesite')
    for z in (1877,1881):
        b.fill(5039,68,z,5049,68,z,PAVING)
    # 横廊以北退成狭小露院，四围沿用旧高程。靠楼保留一步纵道。
    b.fill(5039,68,1867,5054,68,1876,'grass_block')
    b.fill(5039,68,1875,5054,68,1876,'andesite')
    b.fill(5039,68,1867,5049,68,1867,PAVING)
    b.fill(5049,68,1868,5049,68,1874,PAVING)
    b.fill(5038,68,1867,5038,68,1876,PAVING)
    # 西岸在榭与南端木台之间让出三级踏步，不进九格水面。
    for i in range(3):
        x=5037+i
        if i:
            b.fill(x,69-i,1927,x,68,1929,'cave_air')
        b.fill(x,68-i,1927,x,68-i,1929,'stone_brick_stairs[facing=west]')
    # 接旧建筑处沿用原柱、原山墙和挑檐，不在其内重复落柱。
    # 北端借墙承廊子，沿槛窗上皮通设承枋，横梁不直接抵窗格。
    b.fill(5034,74,1872,5034,74,1880,bz)
    def add(x,y,z,t):
        if b.get(x,y,z) in (None,'air'):
            b.set(x,y,z,t)
    def upright(x,z):
        if x==5034 and (1871<=z<=1882 or 1901<=z<=1917):
            return
        b.set(x,69,z,'smooth_stone')
        b.fill(x,70,z,x,73,z,WOOD)
    for x in (5036,5052):
        for z in zs:
            for u in range(x-2,x+3):
                add(u,74,z,bx)
            for a in (x-2,x+2):
                foot=1926 if (a,z)==(5038,1927) else z
                upright(a,foot)
                for s in PAIR:
                    if zs[0]<=foot+s<=zs[-1]:
                        add(a,73,foot+s,'dark_oak_stairs[half=top,facing='+('north' if s>0 else 'south')+']')
            for i in PAIR:
                add(x+i,73,z,'spruce_stairs[half=top,facing='+('west' if i<0 else 'east')+']')
        for z in range(zs[0],zs[-1]+1):
            for a in (x-2,x+2):
                add(a,74,z,bz)
        # 东岸外侧间置可坐槛，留出坐下望西榭的开间与进出空档。
        if x==5052:
            for j in (1,4,6,8,11):
                b.fill(5054,69,zs[j]+1,5054,69,zs[j+1]-1,'spruce_stairs[facing=east]')
    for z in (1867,1871,1877):
        upright(5038,z)
        for x in range(5035,5039):
            add(x,74,z,bx)
    for z in range(1867,1877):
        add(5038,74,z,bz)
    for x in (5034,5038,5044,5050,5054):
        for z in (1877,1881):
            upright(x,z)
        for z in range(1877,1882):
            add(x,74,z,bz)
    for z in (1877,1881):
        for x in range(5034,5055):
            add(x,74,z,bx)
            if x in (5039,5043,5045,5049):
                add(x,73,z,'dark_oak_stairs[half=top,facing='+('west' if x in (5039,5045) else 'east')+']')
    # 坞口两小间与榭各向西出六格，西沿在原有木台里侧。旧木台边桩不移。
    b.fill(5028,68,1937,5034,68,1938,'spruce_planks')
    for z in zs[-3:]:
        upright(5028,z)
        b.fill(5028,74,z,5033,74,z,bx)
        b.fill(5029,75,z,5033,75,z,bx)
        b.fill(5030,76,z,5032,76,z,bx)
        for x in (5029,5033):
            b.set(x,73,z,'dark_oak_stairs[half=top,facing='+('west' if x<5031 else 'east')+']')
    b.fill(5028,74,1938,5028,74,1949,bz)
    for z in (1938,1949):
        b.fill(5029,69,z,5033,69,z,'dark_oak_slab[type=top]')
        for a in (5029,5033):
            b.set(a,69,z,DARK)
    for a,h in ((1939,1942),(1944,1948)):
        b.fill(5028,69,a,5028,69,h,'dark_oak_stairs[facing=west]')
    # 叠接处取坡面较高者。两岸低檐与西端宽屋在同一檐高折接。
    roof={}
    def pitch(x,z,h):
        roof[x,z]=max(roof.get((x,z),0),h)
    for x in (5036,5052):
        for z in range(1866 if x==5036 else 1876,1951):
            for i in range(-3,4):
                if x==5036 and 1900<=z<=1918:
                    # 榭前是附檐，不把一道独立的廊脊压进卷棚。
                    if i>=0:
                        pitch(x+i,z,2 if i==0 else (1 if i<3 else 0))
                elif x!=5036 or not (1869<=z<=1882 and i<=-2):
                    pitch(x+i,z,min(3-abs(i),z-(1866 if x==5036 else 1876),1950-z+2))
    for x in range(5033,5056):
        for i in range(-3,4):
            pitch(x,1879+i,min(3-abs(i),x-5033,5055-x))
    for z in range(1937,1951):
        for a in range(5026,5036):
            pitch(a,z,min(a-5026,5036-a,z-1937+2,1950-z+2))
    for (x,z),h in roof.items():
        if x<=5034 and 1869<=z<=1882:
            continue
        top=75+h//2
        if h>=2:
            add(x,top-1,z,'spruce_slab[type=top]' if h%2==0 else 'dark_oak_planks')
        tile='deepslate_tiles' if h%2 else 'deepslate_tile_slab'
        add(x,top,z,tile)
        if ((x in (5036,5052) or z==1879) and h==3) or h==5:
            add(x,top+1,z,'polished_deepslate_slab')
    # 既有木台与西岸路隔八格草地，直对台边两桩间铺一段不抬高的引道。
    b.fill(5016,68,1943,5023,68,1945,'andesite')
    b.fill(5023,68,1943,5023,68,1945,'smooth_stone')
    # 楼南甬路与榭明间阶前并铺。
    b.fill(5023,68,1907,5025,68,1907,PAVING)
    # 图206西凸三间与南两间之间是四格，边界约614、625、637、648、660。
    # 横梁和柱脚同位，唯西廊临阶一柱退至阶北一格，以原纵枋承梁。
    # 廊下过柱的横石齐平，不越下水阶。南两间两端双线以木地栿、边枋收口，
    # 不将线宽解作封死侧廊的实墙。
    for z in zs[8:11]:
        b.fill(5034,68,z,5036,68,z,'smooth_stone')
        b.fill(5050,68,z,5054,68,z,'smooth_stone')
        if z!=1927:
            b.fill(5037,68,z,5038,68,z,'smooth_stone')
        else:
            b.set(5038,73,z,'dark_oak_stairs[half=top,facing=north]')
        for x in (5036,5052):
            b.set(x,73,z,'spruce_slab[type=top]')
    for z,outer in ((1938,1937),(1949,1950)):
        b.fill(5029,68,z,5033,68,z,bx)
        b.fill(5028,68,outer,5034,68,outer,'stripped_spruce_log[axis=x]')
        b.fill(5028,74,outer,5033,74,outer,bx)
        for x in (5028,5033):
            b.set(x,73,outer,'dark_oak_stairs[half=top,facing='+('south' if outer<z else 'north')+']')
    # 两边各自铺到落檐处，中间仍留九格通湖。
    for x in (5039,5049):
        b.set(x,68,1949,PAVING)
    b.fill(5037,68,1950,5039,68,1950,'smooth_stone')
    b.fill(5049,68,1950,5054,68,1950,'smooth_stone')


def _jian_banks(g):
    """图206。东溪隔开漱琼斋与附房，楼西水面贴近踏步，南船坞另开水口。"""
    b=g.b
    # 分段收岸。岸线依图意，水深和转角用格网调整。
    for v,V,left,right in ((719,722,1307,1312),(722.25,739,1307,1311),
                           (739.25,743,1307,1313.5),(743.25,754,1307,1314.75),
                           (754.25,758,1307,1315.5)):
        a,c=P(left,v)
        x,z=P(right,V)
        b.water(a,c,x,z)
        b.fill(x+1,63,c,x+1,67,z,STONE)
        b.fill(x+1,68,c,x+1,68,z,'polished_andesite')
    # 住宅东面七间短排在溪的东岸。水头接原湖，溪尾在鱼池院墙外折向东。
    x,z=P(1323,724)
    for j in range(-43,52):
        a=x+min(0,(j+17))+max(0,(j-39)//4)
        r=4 if j<45 else (51-j)//2
        b.water(a-r,z+j,a+r,z+j)
        for i in PAIR:
            b.fill(a+i*(r+1),64,z+j,a+i*(r+1),67,z+j,'stone')
    g.ground(1325,724,1329,752)
    _jian_ranges(g)
    _jian_creek(g)
    g.paving((1321.25,731),(1321.25,737.5),(1325,737.5),(1325,726),r=1)
    g.paving((1325,737.5),(1325,748.5),r=1)
    # 芳晖楼西月台和狭长船坞的口门均与外水相接，净绿榭处不架横桥。
    g.dock(1314,749,13,19)
    x,z=P(1325,775)
    _jian_south_mouth(b,x,z)


def _jian_south_mouth(b,x,z):
    """图91、图206。坞口下游向西南敞开。水尾取本段湖面为界，不在水心续砌东岸。"""
    for j in range(1,32):
        # 旧九格水带及西岸弯线不缩窄。向东搭接湖边的原水，
        # 末端过一段缓弯，避免把窄长的坞槽画成与湖分开的死水。
        a=x-round(max(0,j-6)*.6)
        east=a+4 if j<=3 else x+5-round(max(0,j-8)/3)
        b.water(a-4,z+j,east,z+j)
        if j<=3:
            b.fill(a+5,63,z+j,a+5,67,z+j,'stone')
        if j<=6:
            b.fill(a-5,63,z+j,a-5,67,z+j,'stone')
        else:
            # 西头由直驳过渡到山脚。口内仍用石帮，弯外收低，不把岸外铺成平台。
            y=67 if j<=14 or j in (17,19,22,23,24,27,29,31) else 66
            b.land(a-5,z+j,a-5,z+j,y)
            b.fill(a-5,63,z+j,a-5,y-1,z+j,'stone')
            b.set(a-5,y,z+j,('andesite','tuff','stone','gravel','cobblestone')[j%5])
    for j,west in enumerate((5025,5025,5026,5026,5027,5027,5027,5028,5028,5028,5028),32):
        b.water(west,z+j,5040,z+j)


def _jian_south_bays(b):
    """图206南两间及《圆明园格局详解》图2-4的西口。保留原三榀、四边桩及穿廊通道。"""
    # 西面短笔偏北。原西台、内地同高，留半级门槛，两侧贴短抱框。
    for z in (1940,1941):
        b.set(5028,69,z,'dark_oak_slab')
        b.set(5028,68,z,'dark_oak_log[axis=z]')
        b.set(5027,68,z,'stripped_oak_log[axis=z]')
        b.set(5026,68,z,'spruce_planks')
        b.set(5029,68,z,'stripped_oak_log[axis=z]')
    for z in (1939,1942):
        b.set(5028,69,z,'polished_andesite')
        b.fill(5028,70,z,5028,72,z,'stripped_dark_oak_log')
        b.set(5027,68,z,'dark_oak_log[axis=x]')
        b.set(5029,68,z,'dark_oak_log[axis=x]')
    b.fill(5028,73,1939,5028,73,1942,'dark_oak_log[axis=z]')
    # 南间保留坐槛。两山的双线作矮槛、槛枋和回抱木，仍从东侧敞接坞廊。
    for z in (1938,1949):
        b.fill(5029,70,z,5033,70,z,'dark_oak_log[axis=x]')
        b.fill(5029,73,z,5033,73,z,'stripped_spruce_log[axis=x]')
        for a in (5029,5033):
            b.fill(a,71,z,a,72,z,'mangrove_fence')
    # 门外踏板接原西引道。退到两角桩之间，可沿台边向北看连廊。
    b.fill(5024,68,1940,5024,68,1943,'stripped_spruce_log[axis=z]')
    b.fill(5025,68,1940,5025,68,1941,'stripped_spruce_log[axis=x]')
    for z in (1938,1943,1949):
        for x in (5028,5034):
            b.set(x,68,z,'dark_oak_log')
    for x,face in ((5029,'west'),(5033,'east')):
        b.set(x,72,1943,'dark_oak_stairs[half=top,facing='+face+']')


def _jian_back_rooms(b):
    """图91与图206均在五间之后出三格，柱缝承接正身。后出体量有据，卷棚及窗格拟。"""
    # 三间退进，檐柱借原斋次间两侧。旧北阶让到后檐，留出北岸通路。
    x1,x2=4999,5017
    post=(x1,5004,5012,x2)
    # 北山墙外仍有一段退岸。台基西角落石承住，整体保留原水头位置。
    b.fill(4998,66,1731,4999,68,1736,STONE)
    b.fill(4998,68,1731,5003,68,1731,'andesite')
    b.fill(x1-1,69,1732,x2+1,70,1737,STONE)
    b.fill(x1-1,70,1732,x2+1,70,1737,'smooth_stone')
    b.fill(x1,70,1733,x2,70,1737,'spruce_planks')
    b.fill(5005,69,1731,5011,69,1731,'stone_brick_stairs[facing=south]')
    b.fill(5005,70,1732,5011,70,1732,'stone_brick_stairs[facing=south]')
    for x in (5004,5012):
        b.fill(x,69,1731,x,69,1732,'smooth_stone')
        b.set(x,70,1732,'smooth_stone')
    # 北面五格净口。山面以槛窗引侧光，两侧随身安短榻。
    for x in post:
        b.set(x,71,1733,'andesite')
        b.fill(x,72,1733,x,75,1733,WOOD)
        b.fill(x,76,1733,x,76,1738,'dark_oak_log[axis=z]')
        b.set(x,75,1732,'dark_oak_stairs[facing=south,half=top]')
    for i in PAIR:
        x=5008+9*i
        a=5008+6*i
        b.fill(x,71,1734,x,75,1737,'white_terracotta')
        b.fill(x,72,1734,x,74,1736,'white_stained_glass_pane')
        b.fill(x,72,1735,x,74,1735,'spruce_planks')
        b.fill(x-i,71,1733,x-i,74,1733,'white_terracotta')
        b.fill(a-1,71,1733,a+1,75,1733,'spruce_planks')
        b.fill(a-1,72,1733,a+1,74,1733,'white_stained_glass_pane')
        b.fill(a,72,1733,a,74,1733,'dark_oak_fence')
        b.fill(x-i,71,1734,x-i,71,1736,'spruce_slab')
        b.fill(5008+3*i,71,1733,5008+3*i,74,1733,'dark_oak_planks')
        b.set(5008+4*i,75,1736,'lantern[hanging=true]')
    b.fill(x1,75,1733,x2,75,1733,'dark_oak_log[axis=x]')
    for z in (1734,1737):
        b.fill(x1,76,z,x2,76,z,'dark_oak_log[axis=x]')
    # 南坡搭接正堂下檐，起伏控制在主脊下。
    for z,h in enumerate((0,1,2,3,4,4,3,2,1),1731):
        for x in range(x1-1,x2+2):
            y=77+h//2
            if h>=2:
                b.fill(x,77,z,x,y-1,z,'dark_oak_planks')
            b.set(x,y,z,'deepslate_tiles' if h%2 else 'deepslate_tile_slab')
            if z==1732:b.set(x,76,z,'spruce_slab[type=top]')
            if x in (x1-1,x2+1):b.set(x,y,z,'polished_deepslate')
    b.fill(5005,71,1738,5011,74,1738,'air')
    b.fill(5004,75,1738,5012,75,1738,'dark_oak_log[axis=x]')


def _jian_pendant_gate(b):
    """斋南门。图206门身约13×8像素，压在东西两段矮墙正中。悬垂柱头做法推拟。"""
    x=5008
    beam='dark_oak_log[axis=x]'
    # 原框保留在山墙。补内抱框，两面净五格，南面悬柱停在额枋以下两格。
    for i in PAIR:
        a=x+i*3
        for z in (1754,1758):
            b.set(a,70,z,'smooth_stone')
            b.fill(a,71,z,a,74,z,WOOD)
            b.set(a-i,73,z,'dark_oak_stairs[facing='+('east' if i>0 else 'west')+',half=top]')
        b.fill(a,75,1753,a,75,1760,'dark_oak_log[axis=z]')
        b.fill(a,73,1760,a,74,1760,WOOD)
        b.set(a,72,1760,'chiseled_sandstone')
        b.set(a,71,1760,'smooth_sandstone_slab[type=top]')
        b.set(a,74,1759,'dark_oak_stairs[facing=south,half=top]')
        b.set(a,74,1753,'dark_oak_stairs[facing=south,half=top]')
        b.fill(a,70,1755,a,73,1757,DARK)
        b.fill(a,71,1755,a,72,1757,'spruce_trapdoor[open=true,facing='+('east' if i>0 else 'west')+']')
    for z in (1754,1758):
        b.fill(5006,74,z,5010,74,z,beam)
    b.fill(5006,75,1760,5010,75,1760,beam)
    b.fill(5006,74,1760,5010,74,1760,'dark_prismarine')
    for a in (5006,5010):
        b.set(a,73,1760,'mangrove_stairs[facing='+('east' if a>5008 else 'west')+',half=top]')


def _jian_fishpond(b):
    """图206曲尺池。西首退角，北弧中高两低。东短臂与三间屋之间留出窄岸。"""
    x,z=P(1313,731)
    # 图206横431、437、451，图91约2367、2372、2380。东山外留三格，水宽七格。
    # 北岸最西段比西肩南退约13像素，折六格。两侧步路保留，水面只限内池。
    fronts=(6,6,6,0,1,2,2,1,0,-1,-2,-2,-2,-2,-1,0,1,2,2,2,1,0,0,0)
    # 只换原矩形浅底的材质，承托和水深不变。局部种子不消耗园内植栽序列。
    bottom=Random(102639)
    sediment=('clay',)*4+('gravel',)*4+('dirt','sand','stone')
    for i,first in enumerate(fronts):
        a=x+i
        last=11 if i<17 else 24
        b.water(a,z+first,a,z+last)
        # 东廊一侧有先铺的路面，止于新岸。池底接原浅床，不往外溪开口。
        if i>=21:
            for j in range(first,last+1):
                b.set(a,64,z+j,bottom.choice(sediment))
        if 13<=i<=16:
            b.set(a,63,z+first,'dirt')
            b.set(a,64,z+first,'clay')
        if i>=17:
            b.fill(a,66,z+first,a,68,z+last,'air')
        for j in range(-3,first):
            b.fill(a,63,z+j,a,67,z+j,STONE)
            b.set(a,68,z+j,('stone','andesite','smooth_stone','andesite')[(i//2)%4]
                  if j==first-1 else 'andesite')
        b.fill(a,64,z+last+1,a,67,z+last+1,STONE)
        b.set(a,68,z+last+1,'smooth_stone' if i%4 else PAVING)
    # 图207直岸长条石，曲岸收角处用短石。石缝与压顶厚薄推拟。
    for i,n,t in ((-1,0,12),(2,0,5),(16,12,25),(24,0,25)):
        b.fill(x+i,64,z+n,x+i,67,z+t,PAVING)
        for j in range(n,t+1):
            b.set(x+i,68,z+j,'smooth_stone' if (j-n)%5 else PAVING)
    for i in (3,17):
        b.fill(x+i,68,z-3,x+i+1,68,z-3,PAVING)


def _jian_rocks(g):
    """图206门南三组，留出两缝。石轮廓及小洞据一般山石写意。"""
    g.rock(1314,728.75,4,5)
    g.rock(1318,729,3,4)
    b=g.b
    for j,row in enumerate(('## ', '# #','###',' ##')):
        for k,c in enumerate(row):
            if c=='#':
                b.set(5008+k,69+j,1764,('stone','andesite','tuff')[(k+j)%3])
                if j in (0,2):
                    b.set(5008+k,69+j,1765,'andesite')
    b.set(5010,69,1764,'tuff')
    b.set(5008,72,1764,'andesite_slab')
    # 旧两块山石曾掩住部分南阶，沿中石两翼引人绕行。
    b.fill(5005,69,1760,5011,69,1760,'stone_brick_stairs[facing=north]')
    b.fill(5005,68,1761,5011,68,1762,PAVING)
    b.fill(5006,68,1763,5007,68,1768,'andesite')
    b.fill(5011,68,1763,5012,68,1768,'andesite')


def _jian_pond_rooms(g):
    """图206池角三间，复线为前廊。西端合到临湖长廊，东山外只余一格窄岸。"""
    b=g.b
    # 图206 X398、407、420、429，图91两山约 X2343、2367。取五、六、四格。
    # 山墙压在西廊东柱一线。东边挑檐一格，台明不另向东占用池边通路。
    hall(b,5002,69,1794,16,9,bays=3,style='garden',roof='juan',facing='n',
         base=1,overhang=1,interior=False)
    for z in range(1789,1800):
        b.blocks.pop((5010,69,z),None)
    b.fill(4994,70,1790,5009,77,1798,'air')
    b.fill(4994,69,1788,5009,69,1789,PAVING)
    b.fill(4995,69,1789,5008,69,1789,'spruce_planks')
    b.fill(5000,69,1787,5004,69,1787,'stone_brick_stairs[facing=south]')
    b.fill(4995,68,1785,5010,68,1787,'andesite')
    # 出廊与正身檐柱同缝。两次间前后有槛，南面明间留给穿行。
    axes=(4994,4999,5005,5009)
    for z in (1790,1798):
        b.fill(4994,75,z,5009,75,z,'dark_oak_log[axis=x]')
        b.fill(4994,76,z,5009,76,z,'warped_planks')
        b.fill(4994,77,z,5009,77,z,'dark_oak_log[axis=x]')
        for l,r in ((4994,4999),(5005,5009)):
            b.fill(l+1,70,z,r-1,70,z,STONE)
            b.fill(l+1,71,z,r-1,73,z,'white_stained_glass_pane')
            b.fill(l+1,74,z,r-1,74,z,'spruce_planks')
            if z==1790:
                # 侧扇收向柱间两端，中幅向池。栏外低槛避开眼高。
                b.fill(l+1,70,z,r-1,70,z,'spruce_planks')
                b.fill(l+2,71,z,r-2,73,z,'air')
                for x,d in ((l+1,'east'),(r-1,'west')):
                    b.fill(x,71,z,x,73,z,'spruce_trapdoor[open=true,facing='+d+']')
                b.fill(l+1,70,1788,r-1,70,1788,'spruce_slab')
            else:
                b.fill(l+2,71,z,l+2,73,z,'spruce_planks')
                b.fill(l+1,70,1797,r-1,70,1797,'spruce_stairs[facing=south]')
        for x,d in ((5000,'west'),(5004,'east')):
            b.set(x,74,z,'dark_oak_stairs[half=top,facing='+d+']')
    for x in axes:
        b.fill(x,76,1790,x,76,1798,'dark_oak_log[axis=z]')
        b.fill(x,75,1787,x,75,1790,'dark_oak_log[axis=z]')
        for z in (1788,1790,1798):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,74,z,WOOD)
        b.set(x,74,1787,'dark_oak_stairs[facing=south,half=top]')
    b.fill(4994,74,1788,5009,74,1788,'dark_oak_log[axis=x]')
    for z,y,t in ((1786,75,'deepslate_tile_slab'),(1787,76,'deepslate_tile_slab'),
                  (1788,76,'deepslate_tiles'),(1789,77,'deepslate_tile_slab')):
        b.fill(4994,y,z,5010,y,z,t)
    b.fill(4994,75,1787,5009,75,1787,'dark_oak_log[axis=x]')
    for x in (4997,5007):
        for i in PAIR:
            b.set(x+i,70,1796,'dark_oak_stairs[half=top,facing='+('west' if i<0 else 'east')+']')
        b.set(x,70,1796,'dark_oak_slab[type=top]')
        b.set(x,74,1789,'dark_oak_log[axis=z]')
        b.set(x,73,1789,'lantern[hanging=true]')
    # 西山中间留门接廊。东山以低槛敞窗框住曲尺池短臂，窗形、坐板推拟。
    for x in (4994,5009):
        b.fill(x,70,1791,x,70,1797,STONE)
        b.fill(x,71,1791,x,75,1797,'white_terracotta')
        b.fill(x,77,1791,x,77,1797,'dark_oak_log[axis=z]')
    b.fill(5009,70,1792,5009,73,1796,'air')
    b.fill(5009,70,1792,5009,70,1796,'dark_oak_slab')
    for z in (1792,1796):
        b.fill(5009,70,z,5009,73,z,'spruce_planks')
        b.set(5009,73,z+(1 if z==1792 else -1),'spruce_stairs[facing='+('north' if z==1792 else 'south')+',half=top]')
    # 中幅开敞。东窗近看池角，不以厚木正挡视线。
    b.set(5009,73,1794,'spruce_slab[type=top]')
    b.fill(5009,74,1792,5009,74,1796,'dark_oak_log[axis=z]')
    b.fill(5008,70,1792,5008,70,1795,'spruce_slab')
    b.fill(4994,70,1793,4994,73,1795,'air')
    b.fill(4994,74,1790,4994,74,1798,'dark_oak_log[axis=z]')
    for z in (1792,1796):
        b.fill(4994,70,z,4994,73,z,WOOD)
    # 复原画西廊转角处有红色上槛。保留西廊出入口，只把两侧的高窗落在柱间。
    for z in (1791,1797):
        b.fill(4994,71,z,4994,73,z,'mangrove_planks')
        b.fill(4994,72,z,4994,73,z,'mangrove_fence')
    # 临窗抱框与透空上楣。朝池一面低槛，南面闭扇，不增题刻。
    for x,d in ((4995,'west'),(4998,'east'),(5006,'west'),(5008,'east')):
        b.set(x,73,1790,'dark_oak_stairs[half=top,facing='+d+']')
    for x in (4994,4999,5005,5009):
        for z,d in ((1791,'north'),(1797,'south')):
            if x in (4999,5005):
                b.set(x,74,z,'dark_oak_stairs[half=top,facing='+d+']')
    b.fill(4995,69,1771,4995,69,1773,'stone_brick_stairs[facing=west]')
    b.fill(4995,68,1784,5010,68,1784,'smooth_stone')
    b.fill(5010,68,1785,5010,68,1796,'smooth_stone')
    for x in (4995,5001,5006,5010):
        b.set(x,68,1784,'polished_andesite')
    # 西廊下到步石，再以短岸绕至东南角。不改池东的原通路。
    b.fill(4995,69,1785,4995,69,1787,'stone_brick_stairs[facing=west]')
    b.fill(5009,68,1797,5019,68,1798,PAVING)
    # 图206三间南山与南廊间留白。后门原阶下至夹道，正对面补上廊的踏步。
    # 露天不合顶。踏面与石材均推拟，东西两旁仍可沿夹道出入。
    b.fill(4995,68,1800,5010,68,1801,'andesite')
    b.fill(5001,69,1801,5003,69,1801,'stone_brick_stairs[facing=south]')
    for a in (5000,5004):
        b.fill(a,69,1800,a,69,1801,'stone_brick_slab')


def _jian_east_turn(b):
    """图91与图206均见东廊在溪尾向东折，折回后与南面一带平行。"""
    # 顺溪尾外沿的旱地以三格小廊回转。原有通往师善堂后方的岸路仍在廊外。
    gallery(b,5024,69,1798,5044,1798,width=3)
    gallery(b,5044,69,1798,5044,1804,width=3)
    b.fill(5026,70,1798,5026,73,1798,'air')
    b.fill(5026,74,1797,5026,74,1799,'dark_oak_log[axis=z]')
    b.fill(5043,70,1798,5045,73,1798,'air')
    b.fill(5044,70,1799,5044,73,1804,'air')
    b.fill(5042,69,1797,5045,69,1799,PAVING)
    b.fill(5043,69,1800,5045,69,1804,PAVING)
    b.fill(5043,74,1797,5045,74,1797,'dark_oak_log[axis=x]')
    b.fill(5045,74,1797,5045,74,1803,'dark_oak_log[axis=z]')
    b.fill(5044,70,1797,5044,73,1797,'air')
    for x,z in ((5026,1797),(5045,1797),(5043,1799),(5045,1803)):
        b.set(x,70,z,'andesite')
        b.fill(x,71,z,x,73,z,WOOD)
    # 靠溪小间下到这道廊，东端亦可沿附房西檐折回。让开通行的两处柱缝。
    for x in (5029,5041):
        b.fill(x-1,70,1797,x+1,73,1797,'air')
        b.fill(x-2,74,1797,x+2,74,1797,'dark_oak_log[axis=x]')
        b.fill(x-1,69,1796,x+1,69,1796,'stone_brick_stairs[facing=south]')
        b.fill(x-1,68,1796,x+1,68,1796,STONE)
    b.fill(5040,68,1795,5047,68,1795,PAVING)
    b.fill(5045,68,1796,5048,68,1796,'andesite')
    # 南排由屋背外侧绕回西门。到转角借东檐下一级踏步登廊，不凿附房后墙。
    b.fill(5049,68,1856,5058,68,1858,'andesite')
    b.fill(5049,68,1849,5051,68,1855,PAVING)
    b.fill(5059,68,1767,5061,68,1858,'andesite')
    b.fill(5056,68,1767,5058,68,1769,PAVING)
    b.fill(5046,69,1800,5046,69,1802,'stone_brick_stairs[facing=west]')
    b.fill(5046,68,1771,5047,68,1837,PAVING)
    b.fill(5046,68,1835,5052,68,1837,PAVING)
    b.fill(5046,68,1847,5052,68,1849,PAVING)
    b.fill(5046,68,1838,5047,68,1849,PAVING)
    b.fill(5040,74,1798,5044,74,1798,'dark_oak_log[axis=x]')
    b.set(5042,73,1798,'lantern[hanging=true]')
    b.fill(5021,69,1783,5021,69,1785,'stone_brick_stairs[facing=east]')
    # 两排仍取七间、六间。沿既有梁位补穿枋，敞间悬灯表明夜游的出入口。
    for l,r,z in ((5049,5054,1747),(5053,5058,1836),(5053,5058,1848)):
        b.fill(l,74,z,r,74,z,'dark_oak_log[axis=x]')
        b.set((l+r)//2,73,z,'lantern[hanging=true]')


def _jian_shishan(b):
    """图91、图68和图206。七个横格两边另有窄带，隔西院望湖，东面留空院。"""
    x,z=5024,1842
    # 七间各六格。前后廊各两格，内进深八格。北接横厅，南借横廊进芳晖楼。
    b.fill(5005,68,1819,5042,68,1861,'andesite')
    for a in (5007,5016,5032,5040):
        b.fill(a,68,1820,a,68,1860,STONE)
    for c in (1821,1842,1860):
        b.fill(5005,68,c-1,5042,68,c+1,PAVING)
    hall(b,x,69,z,43,13,bays=7,style='study',roof='juan_xie',
         facing='w',base=0,h=8,interior=False,overhang=2)
    b.fill(5018,69,1821,5030,75,1863,'air')
    b.fill(5018,68,1821,5030,68,1863,'spruce_planks')
    b.fill(5017,68,1820,5031,68,1820,PAVING)
    # 两廊、两檐的柱脚纵贯七间。仅在横廊接口抬一级。
    zs=tuple(range(1821,1864,6))
    for a in (5018,5020,5028,5030):
        b.fill(a,75,1821,a,75,1863,'dark_oak_log[axis=z]')
        b.fill(a,74,1821,a,74,1863,'dark_prismarine')
        for c in zs:
            b.set(a,69,c,'smooth_stone')
            b.fill(a,70,c,a,75,c,WOOD)
            for d in PAIR:
                if 1821<c+d<1863:
                    b.set(a,73,c+d,'dark_oak_stairs[half=top,facing='+('north' if d>0 else 'south')+']')
        for j in (1,3,5):
            if a in (5018,5030):
                b.set(a,73,zs[j]+3,'lantern[hanging=true]')
    for c in zs:
        b.fill(5018,75,c,5030,75,c,'stripped_mangrove_log[axis=x]')
        if c not in (1821,1863):
            b.fill(5021,74,c,5027,74,c,'dark_oak_log[axis=x]')
            b.set(5024,73,c,'lantern[hanging=true]')
    # 师善堂面西。明间前后相通，西次间开两扇，窗下作实裙。
    for a in (5020,5028):
        for j,c in enumerate(zs[:-1]):
            mid=c+3
            opening=2 if j==3 else 1 if a==5020 and j in (1,5) else -1
            for k in range(-2,3):
                if abs(k)<=opening:continue
                t=mid+k
                if opening>0:
                    b.fill(a,69,t,a,73,t,DARK)
                    b.fill(a,70,t,a,72,t,'spruce_trapdoor[open=true,facing=west]')
                else:
                    b.fill(a,69,t,a,70,t,'spruce_planks')
                    b.fill(a,71,t,a,72,t,'white_stained_glass_pane' if k else WOOD)
                    b.set(a,73,t,'dark_oak_log[axis=z]')
    for c in (1821,1833,1851,1863):
        # 南北通道留三格贯穿，两端梢间借板壁分出短室。
        for i in PAIR:
            a=x+3*i
            b.fill(a-i,69,c,a,73,c,'spruce_planks')
            b.fill(a-i,70,c,a-i,72,c,'white_stained_glass_pane')
            b.fill(a,69,c,a,73,c,'stripped_dark_oak_log')
        b.fill(5023,73,c,5025,73,c,'dark_oak_log[axis=x]')
    for i in PAIR:
        # 仅在尽间靠山设矮榻，正中三间保持东西长视线。家具与窗口为拟配。
        c=1842+19*i
        b.fill(5026,69,c-i,5027,69,c,'dark_oak_planks')
        b.fill(5026,70,c-i,5027,70,c,'blue_carpet')
        c=1842+6*i
        b.set(5026,69,c,'dark_oak_slab[type=top]')
        for d in PAIR:
            b.set(5026,69,c+d,'dark_oak_stairs[half=top,facing='+('north' if d<0 else 'south')+']')
        b.set(5027,69,1842+6*i,'dark_oak_stairs[facing=east]')
    b.fill(5023,69,1819,5025,69,1819,'stone_brick_stairs[facing=north]')
    b.fill(5023,69,1861,5025,69,1861,'stone_brick_stairs[facing=south]')
    b.fill(5023,69,1862,5025,69,1864,PAVING)
    b.fill(5023,70,1862,5025,72,1864,'air')
    # 东院只有细界线，留出到六间房的出路，墙高、开口与地面铺装推拟。
    for c in range(1817,1865):
        b.set(5042,68,c,STONE)
        if not 1840<c<1844:
            b.set(5042,69,c,STONE)
            b.fill(5042,70,c,5042,72,c,'white_terracotta')
        b.set(5042,73,c,'deepslate_tiles')
        for i in PAIR:
            b.set(5042+i,73,c,'deepslate_tile_slab')
    b.fill(5042,72,1841,5042,72,1843,'dark_oak_log[axis=z]')
    b.fill(5042,68,1841,5046,68,1843,PAVING)
    b.fill(5031,68,1863,5041,68,1865,PAVING)
    for c in (1840,1844):
        b.fill(5042,69,c,5042,72,c,WOOD)
    # 东檐在尽间也可换到后横廊。补一格踏步，位置依两边柱间的净口拟设。
    b.set(5029,69,1863,'stone_brick_stairs[facing=south]')
    b.fill(5034,69,1867,5037,69,1867,'stone_brick_stairs[facing=north]')
    # 三间楼后轴线接横廊。西院和坞首从两侧另下一级。
    b.fill(5022,69,1867,5026,69,1869,PAVING)
    b.fill(5023,70,1866,5025,73,1866,'air')
    b.fill(5022,74,1866,5026,74,1866,'dark_oak_log[axis=x]')
    for a in (5021,5027):
        b.fill(a,69,1867,a,69,1869,'stone_brick_stairs[facing='+('east' if a==5021 else 'west')+']')
    b.fill(5034,70,1866,5037,72,1866,'air')
    b.fill(5034,73,1866,5037,73,1866,'dark_oak_log[axis=x]')
    # 图206、图91。七格两边的窄檐道均抵横屋。原来只有东檐南口接平。
    # 台差一格，补北口两处、西檐南口一处。过梁借原柱端，保留正间旧踏步。
    for c in (5019,5029):
        b.set(c,69,1819,'stone_brick_stairs[facing=north]')
        b.set(c,68,1820,'smooth_stone')
        for a in (c-1,c+1):
            b.fill(a,75,1818,a,75,1820,'dark_oak_log[axis=z]')
            b.set(a,74,1820,'dark_oak_stairs[half=top,facing=south]')
            b.fill(a,74,1864,a,74,1865,'dark_oak_log[axis=z]')
            b.set(a,73,1864,'dark_oak_stairs[half=top,facing=north]')
        b.set(c,69,1864,'smooth_stone')
    b.set(5019,69,1863,'stone_brick_stairs[facing=south]')


def _jian_lakeside(b):
    """湖边五间。原图外台有两道线，内侧窄带接西院。取复原画石帮、朱柱、低槛。"""
    zs=tuple(range(1827,1858,6))
    X,Z='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    # 旧木台正中泊岸处及四桩不动。石帮止于水面上第一格，接实岸与旧桩。
    for c in range(1825,1860):
        on_dock=1835<=c<=1853
        west=4995 if 1826<=c<=1858 else 4996
        for a in range(west,5005):
            if a==4995 and c in (1836,1852):continue
            b.fill(a,66,c,a,67,c,STONE if a==west or c in (1825,1859) else 'andesite')
            if not on_dock:
                b.set(a,68,c,'smooth_stone' if a<=4996 or c in (1825,1859) else 'spruce_planks')
    for c in range(1827,1858):
        # 外檐与内檐之间无整面板壁，里侧尽间仅做一扇透光罩，留出穿厅的视轴。
        for a in (4997,5004):
            b.set(a,74,c,Z)
            b.set(a,73,c,'dark_prismarine')
        if c in zs:
            for a in (4997,5004):
                b.set(a,69,c,'smooth_stone')
                b.fill(a,70,c,a,74,c,WOOD)
                for i in PAIR:
                    if 1827<c+i<1857:
                        b.set(a,72,c+i,'dark_oak_stairs[half=top,facing='+('north' if i>0 else 'south')+']')
            b.fill(4997,74,c,5004,74,c,X)
            b.fill(4999,75,c,5002,75,c,X)
            for a in (4996,5005):
                b.set(a,74,c,'stripped_mangrove_log[axis=x]')
            continue
        if 1839<c<1845:continue
        b.set(4997,69,c,'dark_oak_slab[type=top]')
        b.set(4997,70,c,'spruce_slab')
        if c<1833 or c>1851:
            b.set(5004,69,c,DARK)
            b.fill(5004,70,c,5004,72,c,'white_stained_glass_pane')
            if c in (1830,1854):
                b.fill(5004,69,c,5004,72,c,WOOD)
    for i in PAIR:
        c=1842+15*i
        b.fill(4998,69,c,5003,69,c,'dark_oak_planks')
        b.fill(4998,70,c,5003,70,c,'spruce_slab')
        for a in (4998,5003):
            b.set(a,73,c,'dark_oak_stairs[half=top,facing='+('west' if a==4998 else 'east')+']')
        c=1842+12*i
        b.fill(5001,69,c-1,5001,69,c+1,'dark_oak_stairs[facing=east]')
        for t in (c,1842+6*i):
            b.fill(4999,74,t,5002,74,t,X)
            b.set(5000,73,t,'lantern[hanging=true]')
    # 灰瓦卷棚歇山。山面略收，低檐下留出坐槛和内侧通路。
    for a in range(4995,5007):
        h=min(a-4995,5006-a)
        for c in range(1825,1860):
            r=min(c-1825,1859-c)
            pitch=min(h,r+max(0,r-1))
            y=75+pitch//2
            if y>75:b.fill(a,75,c,a,y-1,c,'spruce_planks')
            b.set(a,y,c,'deepslate_tiles' if pitch%2 else 'deepslate_tile_slab')
            if h==r and r<4:
                b.set(a,y,c,'polished_deepslate')
            if h==5 and c in (1829,1855):b.set(a,y+1,c,'polished_deepslate_slab')
    b.fill(4997,73,1840,4997,73,1844,'blue_terracotta')
    b.plaque(4996,73,1842,'鑑園',facing='west')
    # 西院两头转廊，台边可从里侧穿行。上一级接南横廊。
    for a in range(5004,5018):
        b.set(a,68,1859,PAVING)
        b.set(a,68,1824,PAVING)
    b.fill(5005,68,1820,5006,68,1861,PAVING)
    b.fill(5010,69,1861,5012,69,1861,'stone_brick_stairs[facing=south]')
    b.fill(5010,70,1862,5012,72,1862,'air')
    b.fill(5010,73,1862,5012,73,1862,X)
    for c in (1825,1859):
        b.fill(5004,69,c,5004,73,c,WOOD)
        b.fill(5004,74,c,5006,74,c,X)

    # 图206五格后紧靠一条细带，向北直抵横厅、南端向东折入楼后廊。
    # 借西厅里檐柱接低披檐，两格净道。南转角用原横廊山面中间作出入口。
    b.fill(5005,68,1819,5006,68,1864,PAVING)
    b.fill(5005,69,1819,5006,69,1819,'stone_brick_stairs[facing=north]')
    b.fill(5007,69,1863,5007,69,1864,'stone_brick_stairs[facing=east]')
    for a in range(5004,5008):
        b.set(a,68,1865,STONE)
        b.set(a,69,1865,'mangrove_planks')
        b.set(a,70,1865,'spruce_slab')
    for c in range(1819,1866):
        b.set(5007,73,c,Z)
        b.set(5007,72,c,'dark_prismarine')
        if c<1825 or c>1859:
            b.set(5004,73,c,Z)
            b.fill(5004,74,c,5006,74,c,'spruce_planks')
            b.set(5003,74,c,'deepslate_tile_slab')
            b.set(5004,75,c,'deepslate_tiles')
            b.set(5005,75,c,'deepslate_tiles')
            b.set(5005,76,c,'polished_deepslate_slab')
        b.set(5006,75,c,'deepslate_tile_slab')
        b.set(5007,74,c,'deepslate_tiles')
        if c<1861:b.set(5008,74,c,'deepslate_tile_slab')
    for c in (1820,*zs,1862,1865):
        for a in ((5004,5007) if c in (1820,1862,1865) else (5007,)):
            b.set(a,69,c,'smooth_stone')
            b.fill(a,70,c,a,73,c,WOOD)
        b.fill(5004,73,c,5007,73,c,X)
    for c in (1823,1860):
        b.fill(5004,73,c,5007,73,c,X)
        b.set(5005,72,c,'lantern[hanging=true]')
    b.fill(5006,74,1862,5007,74,1865,'deepslate_tiles')
    b.fill(5006,75,1863,5007,75,1865,'deepslate_tile_slab')
    b.fill(5006,75,1864,5007,75,1864,'deepslate_tiles')
    b.fill(5006,76,1864,5007,76,1864,'polished_deepslate_slab')
    # 南折临水处用反阶收一格挑檐下的石托，贴北岸旧帮，不触及湖面。
    b.fill(5004,67,1865,5006,67,1865,'stone_brick_stairs[half=top,facing=north]')
    b.fill(5007,72,1863,5007,72,1864,'air')
    for z in (1821,1822,1823,1824,1860,1861,1863,1864):
        b.set(5004,69,z,'mangrove_fence')


def _jian_fanghui(b):
    """坐北朝南的三间楼。依全图取南横屋，北面连横廊，两侧可往西院与船坞北端。"""
    hall(b,5024,69,1876,21,11,bays=3,levels=2,roof='xie',style='garden',
         facing='s',base=1,h=7,overhang=2,interior=False)
    # 二层前廊和正中望湖，外侧保留连续的槛栏。二楼开间、照明与楼内坐具均为拟。
    b.fill(5020,77,1882,5028,77,1882,'mangrove_fence')
    for x in (5020,5028):
        b.fill(x,77,1881,x,81,1881,WOOD)
    b.fill(5021,81,1881,5027,81,1881,'blue_terracotta')
    b.plaque(5024,81,1882,'芳暉樓',facing='south')
    for x in (5018,5024,5030):
        b.fill(x,75,1871,x,75,1879,'dark_oak_log[axis=z]')
        b.set(x,74,1875,'lantern[hanging=true]')
        b.fill(x,82,1871,x,82,1879,'dark_oak_log[axis=z]')
        b.set(x,81,1875,'lantern[hanging=true]')
    for h in (70,77):
        b.fill(5016,h,1873,5019,h,1873,'dark_oak_stairs[facing=north]')
        b.set(5017,h,1875,'dark_oak_stairs[half=top,facing=west]')
        b.set(5018,h,1875,'dark_oak_stairs[half=top,facing=east]')
    # 下层经正中三间通南院，北阶仍接旧横廊。
    b.fill(5022,68,1867,5026,68,1868,PAVING)
    b.fill(5022,68,1884,5026,68,1890,PAVING)
    _jian_south_link(b)


def _jian_south_link(b):
    """南横屋。图91、206北横带与三间对接，借横廊南檐接楼后，不重添一排柱。"""
    X,Z='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    axes=(5014,5020,5028,5034)
    # 门心至横廊标高相同，两端各下一级。东端让开长坞西廊的原角柱和直通路。
    b.fill(5014,69,1867,5033,69,1869,'spruce_planks')
    for a,face in ((5013,'east'),(5034,'west')):
        b.fill(a,69,1868,a,69,1869,'stone_brick_stairs[facing='+face+']')
    b.set(5013,69,1867,'smooth_stone')
    b.fill(5022,69,1867,5026,69,1869,PAVING)
    for a in axes:
        b.fill(a,74,1866,a,74,1870,Z)
        b.set(a,73,1867,'dark_oak_stairs[half=top,facing=north]')
        b.set(a,73,1870,'dark_oak_stairs[half=top,facing=south]')
    b.fill(5014,74,1866,5034,74,1866,X)
    b.fill(5014,74,1870,5034,74,1870,X)
    # 二楼北栏下收一短披，向横廊放坡。与横廊坡脚会于1867。
    for a in range(5013,5035):
        b.set(a,75,1867,'deepslate_tile_slab')
        b.set(a,75,1868,'deepslate_tiles')
        b.set(a,75,1869,'spruce_planks')
        b.set(a,76,1869,'deepslate_tile_slab')
    for a in (5017,5031):
        b.fill(a,74,1866,a,74,1870,Z)
        b.set(a,73,1868,'lantern[hanging=true]')
    # 张宝成复原画只参照楼外一圈朱栏、明色格扇和两层立柱。开扇位置与细木推拟。
    for l,r in ((5014,5020),(5028,5034)):
        # 南面上下层次间同分三幅。开启中心，上扇短折入内，窗前保持两格净空，透过栏槛仍能看见湖面。
        for y in (70,77):
            b.fill(l+1,y,1879,r-1,y,1879,DARK)
            b.fill(l+1,y+1,1879,r-1,y+3,1879,'air')
            for a,face in ((l+1,'west'),(r-1,'east')):
                b.fill(a,y+1,1879,a,y+2,1879,'white_stained_glass_pane')
                b.fill(a,y+3,1878,a,y+3,1879,'spruce_planks')
                b.set(a,y+2,1878,'spruce_trapdoor[open=true,facing='+('west' if a>l+3 else 'east')+']')
                b.set(a+(-1 if a>l+3 else 1),y+3,1879,'spruce_stairs[half=top,facing='+face+']')
            b.set(l+3,y+3,1879,'spruce_slab[type=top]')
        b.fill(l+1,70,1881,r-1,70,1881,'mangrove_fence')
        for a in (l+1,r-1):
            b.set(a,70,1881,'mangrove_planks')
            b.set(a,77,1882,'mangrove_planks')
    # 西山中扇。留两侧墙垛，楼下和楼上均可从内侧望出，东山梯口不改。
    for y in (70,77):
        b.fill(5014,y,1873,5014,y,1877,DARK)
        b.fill(5014,y+1,1873,5014,y+3,1877,'air')
        for c in (1873,1877):
            b.fill(5014,y+1,c,5014,y+3,c,WOOD)
            b.set(5014,y+3,(1875+c)//2,'dark_oak_stairs[half=top,facing='+('north' if c<1875 else 'south')+']')
        b.set(5014,y+3,1875,'spruce_slab[type=top]')
    b.fill(5013,70,1873,5013,70,1877,'mangrove_fence')
    # 西面中栏用一格高的横槛，格心可临案俯看湖面。端头与整个东梯一侧仍封严。
    b.fill(5013,77,1874,5013,77,1876,'mangrove_slab[type=top]')
    for z in (1873,1877):
        b.set(5013,70,z,'mangrove_planks')
        b.set(5013,77,z,'mangrove_planks')


def _jian_peonies(b):
    # 《圆明园的故事》页201，楼前广种牡丹。两丛之间为去净绿榭的路。
    for x in (5020,5029):
        b.fill(x-1,68,1885,x+1,68,1888,'grass_block')
        for a,c in ((x-1,1885),(x+1,1885),(x,1886),(x+1,1887),(x-1,1888)):
            b.set(a,69,c,'peony[half=lower]')
            b.set(a,70,c,'peony[half=upper]')


def _jian_lake_rail(b):
    """张宝成复原画所见长廊临水槛。南端顺池角三间屋折回。各段仍借原柱。"""
    zs=(1757,1763,1769,1775,1781,1787,1792,1798,1804)
    for a,c in zip(zs,zs[1:]):
        for z in range(a+1,c):
            b.set(4990,70,z,'mangrove_fence')
        # 两端贴柱加实裙，在廊中仍能越过栏顶看水。
        for z in (a+1,c-1):
            b.set(4990,70,z,'mangrove_planks')
    for a in (4991,4993):
        b.set(a,70,1806,'mangrove_fence')
    for a in (4990,4994):
        b.fill(a,70,1805,a,70,1806,'mangrove_planks')


def _jian_outer_bank(b):
    """净绿榭西侧是外湖，东侧隔廊为长坞。按图91和图206接回从楼前南下的岸线。"""
    # 依曲线接到原有外湖。只动西面岸脚，原树与坞西下水处均留在陆侧。
    pts=((1881,5006),(1888,5008),(1896,5010),(1903,5009),(1910,5006),
         (1918,5002),(1926,4997),(1936,4990),(1940,4987))
    for (z0,a),(z1,c) in zip(pts,pts[1:]):
        for z in range(z0,z1):
            edge=round(a+(c-a)*(z-z0)/(z1-z0))
            b.water(4987,z,edge,z)
            # 只接北直岸和明间前的条石。南弯由地势收坡。
            if z<=1910:
                b.fill(edge+1,63,z,edge+1,67,z,STONE)
                b.set(edge+1,68,z,('stone','andesite','smooth_stone')[(z//3)%3])
    # 西阶伸向外湖，站在榭中看水。条石引至旧岸路，榭背面对坞。
    # 自然岸地在明间前会降一级。留一条连续干路抵条石，不碰岸脚和水面。
    b.fill(5010,68,1903,5015,68,1905,'andesite')
    b.fill(5013,68,1903,5025,68,1905,PAVING)
    # 北次间对接旧西岸路。另沿湖边陆侧向南折到明间，榭前不架水桥。
    b.fill(5014,68,1906,5016,68,1910,'andesite')
    b.fill(5014,68,1908,5025,68,1910,PAVING)


def _jian_study_front(b):
    """#570页141、#152页201载漱琼斋外檐匾。以正面明间为拟位，不摹御笔。"""
    b.fill(5006,75,1750,5010,75,1750,'blue_terracotta')
    b.plaque(5008,75,1751,'漱瓊齋',facing='south')
    # 图206正身与后三间同缝。两次间四格槛窗，中二扇开启，外侧留一对明扇。
    for left in (4999,5012):
        b.fill(left+1,71,1747,left+4,71,1747,'spruce_planks')
        b.fill(left+2,72,1747,left+3,73,1747,'air')
        b.fill(left+1,74,1747,left+4,74,1747,'dark_oak_fence')
        for x,d in ((left+1,'east'),(left+4,'west')):
            b.fill(x,72,1747,x,73,1747,'white_stained_glass_pane')
            b.fill(x,72,1746,x,73,1746,'spruce_trapdoor[open=true,facing='+d+']')
            b.set(x,74,1746,'spruce_slab')
            b.set(x,74,1747,'spruce_planks')
    # 两梢间以中梃分扇。檐柱下不增通长栏槛。
    for center in (4996,5020):
        b.fill(center-2,72,1747,center+2,73,1747,'white_stained_glass_pane')
        b.fill(center,71,1747,center,74,1747,'spruce_planks')


def _jian_stone_front(b):
    """图206池角三间，岸线至北廊约四格。明间收踏步，两旁齐台，东折处窄岸不断。"""
    # 图207直边有条石压沿。门阶石、压边分段和底层收涩随现有高差拟配。
    for l,r in ((4996,4999),(5005,5009)):
        b.fill(l,69,1787,r,69,1787,'smooth_stone')
        b.fill(l,69,1786,r,69,1786,'stone_brick_slab')
    for x in (4999,5005):
        b.set(x,69,1786,'smooth_stone_slab')
        b.set(x,69,1787,'polished_andesite')
        b.set(x,70,1787,'smooth_stone_slab')
    for x in range(4996,5011):
        b.set(x,68,1785,'polished_andesite' if x in (4996,5000,5004,5009) else 'andesite')
        b.set(x,67,1784,'andesite' if x in (4997,5003,5008) else 'stone_bricks')
    for z in range(1785,1797):
        b.set(5010,67,z,'stone_bricks')
        if z in (1788,1793):b.set(5010,68,z,'polished_andesite')
    # 池面偏北。以收折上扇表现中空，下槛贴坐板，保留前廊出入和后门穿行。
    for x in (4995,4998,5006,5008):
        b.fill(x,71,1790,x,72,1790,'white_stained_glass_pane')
        b.fill(x,71,1791,x,72,1791,
               'spruce_trapdoor[open=true,facing='+('east' if x in (4995,5006) else 'west')+']')
        b.set(x,73,1791,'spruce_slab')
    for x in (4996,4997,5007):
        b.set(x,70,1790,'dark_oak_slab')
        b.set(x,70,1788,'air')
        b.set(x,73,1790,'dark_oak_slab[type=top]')
    # 中缝细木收在明间两柱内，净空三格。南望横廊的窗口保留明扇。
    for x,d in ((5000,'west'),(5004,'east')):
        b.fill(x,70,1790,x,73,1790,'spruce_planks')
        b.fill(x,71,1790,x,72,1790,'dark_oak_fence')
        b.set(x,73,1791,'dark_oak_stairs[half=top,facing='+d+']')
    b.fill(5001,74,1790,5003,74,1790,'dark_oak_log[axis=x]')


def _jian_south_cross(b):
    """池院南横屋。图206横向426/431/447/463/479/495/511/516，图91同见端部窄带。"""
    # 保留旧五间的屋面与正中穿堂。随溪尾西转的廊和南面西敞厅各接一个窄端。
    # 两端各借现有台明外沿一格，正身收进一格。廊柱与山墙之间留一道净空。
    X,Z='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    inner=(5005,5012,5020,5028,5036,5043)
    outer=(5003,*inner,5045)
    for a,c in ((5003,5005),(5043,5045)):
        b.fill(a,70,1807,c,75,1815,'air')
        b.fill(a,69,1806,c,69,1817,'smooth_stone')
        b.fill(a+1,69,1806,a+1,69,1817,'andesite')
    # 北缘与横廊共枋，南缘为前檐。保留南侧院墙在 X5042 的收头。
    for z in (1806,1817):
        stop=73 if z==1806 else 74
        b.fill(5003,70,z,5045,stop,z,'air')
        if z==1817:
            b.fill(5042,70,z,5042,72,z,'white_terracotta')
            b.set(5041,73,z,'deepslate_tile_slab')
            b.set(5042,73,z,'deepslate_tiles')
        b.fill(5003,stop+1,z,5045,stop+1,z,X if z==1806 else 'cyan_terracotta')
        if z==1817:b.fill(5003,76,z,5045,76,z,X)
        for a in outer:
            b.set(a,70,z,'smooth_stone')
            b.fill(a,71,z,a,stop,z,WOOD)
            if z==1806 or a in (5003,5045):
                b.set(a,75,z,'dark_oak_planks')
            else:
                b.set(a,75,1818,'dark_oak_planks')
        # 去掉旧柱位上孤立的牙子，墙身不挤进相邻的东西转廊。
        for a in (5004,5019,5029,5044):
            b.set(a,75,1806 if z==1806 else 1818,'deepslate_tiles' if z==1806 else 'air')
    b.fill(5003,76,1806,5045,76,1806,X)
    # 保留两端托山木，明间旧上架短柱用横枋承至新缝。
    for a in (5019,5029):
        b.fill(a,76,1808,a,76,1814,'air')
        b.set(a,76,1812,X)
        b.set(a,76,1816,'air')
    for x in outer:
        b.fill(x,76,1806,x,76,1817,Z)
    for z in (1807,1815):
        b.fill(5005,70,z,5043,74,z,'air')
        b.fill(5005,75,z,5043,75,z,'cyan_terracotta')
        for x in inner:
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,74,z,WOOD)
        # 抱框收在明间两侧，净口五格。次间以两扇折入，梢间留一对明窗。
        fold=z+(1 if z==1807 else -1)
        for l,r in zip(inner,inner[1:]):
            if l==5020:
                for a in (5021,5027):
                    b.fill(a,70,z,a,73,z,'spruce_planks')
                    b.set(a,72,z,'dark_oak_fence')
                b.fill(5021,74,z,5027,74,z,X)
                b.fill(5023,75,z,5025,75,z,'blue_terracotta')
                continue
            b.fill(l+1,70,z,r-1,70,z,STONE)
            b.fill(l+1,71,z,r-1,73,z,'white_stained_glass_pane')
            b.fill(l+1,74,z,r-1,74,z,'spruce_planks')
            if r-l==8:
                for a,face in ((l+2,'east'),(r-2,'west')):
                    b.fill(a,71,z,a,73,z,'spruce_planks')
                    b.fill(a,71,fold,a,73,fold,
                           'spruce_trapdoor[open=true,facing='+face+']')
                b.fill(l+3,71,z,r-3,73,z,'air')
                b.fill(l+3,70,z,r-3,70,z,'dark_oak_slab[type=top]')
                b.fill(l+3,73,z,r-3,73,z,'dark_oak_slab[type=top]')
            else:
                for a in (l+2,l+5):
                    b.fill(a,71,z,a,73,z,'spruce_planks')
                b.fill(l+3,73,z,l+4,73,z,'dark_oak_fence')
    for a,c in ((5003,5005),(5045,5043)):
        # 两山透过中窗可见廊外。石柱础取方，檐枋及扇格为拟。
        b.set(a,70,1812,'smooth_stone')
        b.fill(a,71,1812,a,75,1812,WOOD)
        b.fill(min(a,c),75,1812,max(a,c),75,1812,X)
        b.fill(a,75,1807,a,75,1816,Z)
        b.fill(c,70,1808,c,70,1814,STONE)
        b.fill(c,71,1808,c,75,1814,'white_terracotta')
        b.fill(c,71,1809,c,73,1813,'white_stained_glass_pane')
        for z in (1810,1812):
            b.fill(c,71,z,c,73,z,'spruce_planks')
        b.fill(c,74,1809,c,74,1813,Z)
        for z in (1808,1816):
            b.set(a,74,z,'dark_oak_stairs[half=top,facing='+('north' if z==1808 else 'south')+']')
    # 掩住原柱位的旧雀替，南檐照新柱网重新出挑，两盏檐灯仍悬在原位。
    b.fill(5004,76,1818,5044,76,1818,'air')
    for x in inner:
        b.set(x,76,1818,'cyan_terracotta')
        b.set(x-1,76,1818,'dark_oak_stairs[facing=east,half=top]')
        b.set(x+1,76,1818,'dark_oak_stairs[facing=west,half=top]')
    for x in (5003,5045):
        b.fill(x,73,1806,x,73,1807,Z)
    for x in (5004,5044):
        b.set(x,75,1807,X)
        b.set(x,75,1815,X)


def _jian_loft_screens(b):
    """三间横楼。图206南北窄带约等宽。北侧上檐、折扇位置和槛样借下层柱缝推拟。"""
    # 北面原栏紧贴门洞。借下檐旧搭披上的一格放外栏，留一格通廊，不另盖翼楼。
    X,Z='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    b.fill(5014,76,1869,5034,76,1869,'smooth_stone')
    b.fill(5014,77,1869,5034,77,1869,'mangrove_fence')
    b.fill(5014,77,1870,5034,77,1870,'air')
    b.fill(5014,81,1869,5034,81,1869,'cyan_terracotta')
    b.fill(5014,82,1869,5034,82,1869,X)
    for x in (5014,5020,5028,5034):
        b.set(x,77,1869,'andesite')
        b.fill(x,78,1869,x,81,1869,WOOD)
        b.fill(x,82,1869,x,82,1871,Z)
    for x in (5014,5034):
        b.set(x,77,1870,'mangrove_fence')
    # 两层北扇原下槛高过视点。西次间向廊折开，东次间临梯只透光。
    for y in (70,77):
        for l in (5014,5028):
            b.fill(l+1,y,1871,l+5,y,1871,'spruce_planks')
            b.fill(l+1,y+1,1871,l+5,y+2,1871,'white_stained_glass_pane')
            for a in (l+2,l+4):
                b.fill(a,y+1,1871,a,y+2,1871,'spruce_planks')
            b.fill(l+1,y+3,1871,l+5,y+3,1871,'dark_oak_fence')
        b.fill(5017,y+1,1871,5017,y+2,1871,'air')
        for a in (5020,5028):
            # 轴间留空，不把地盘格线当作完整隔墙。中间与两侧可互通。
            b.fill(a,y+4,1872,a,y+4,1878,Z)
            for z,d in ((1872,'north'),(1878,'south')):
                b.set(a,y+3,z,'spruce_stairs[half=top,facing='+d+']')
                b.set(a,y+3,z+(1 if z==1872 else -1),'spruce_slab[type=top]')
            b.set(a,y,1872,'spruce_planks')
            b.fill(a,y+1,1872,a,y+2,1872,'dark_oak_fence')
        for z in (1871,1879):
            b.fill(5021,y+3,z,5027,y+3,z,X)
            for a in (5021,5027):
                b.set(a,y,z,'mangrove_planks')
                b.fill(a,y+1,z,a,y+2,z,'mangrove_fence')


def _jian_edges(b):
    """池边横岸转入三间屋东山。屋前台上、转角条石和贴墙甬道分开。"""
    # 近墙 X5010 沿用旧直行线。中道齐石压边。外道过阴角后顺短臂向南。
    b.fill(5010,64,1785,5010,66,1797,'stone')
    b.set(5010,67,1797,'stone_bricks')
    b.fill(5011,64,1784,5011,67,1797,'stone')
    b.fill(5011,68,1784,5011,68,1796,'andesite')
    for x in (5010,5011,5012):
        b.set(x,68,1784,'polished_andesite' if x==5012 else 'smooth_stone')
    for z in (1785,1789,1794,1796):
        b.set(5011,68,z,'stone')
    for z in range(1785,1797):
        b.set(5012,68,z,'polished_andesite' if z in (1788,1793) else 'smooth_stone')
        b.set(5012,67,z,'stone_bricks' if z in (1786,1791,1796) else 'andesite')
    b.fill(5012,68,1797,5020,68,1797,'smooth_stone')
    for x in (5012,5016,5020):
        b.set(x,68,1797,'polished_andesite')
    # 对岸石条与角石错缝。池边无可核的连续栏样，留出临水视口。
    for z in range(1772,1797):
        b.set(5020,68,z,'polished_andesite' if z in (1772,1778,1784,1789,1793) else 'smooth_stone')
        b.set(5020,67,z,'stone_bricks' if z in (1775,1782,1787,1791,1796) else 'andesite')
    # 小屋东山门窗并无立面。临窗坐板抬半格，低槛外俯看新岸与短臂。
    b.fill(5008,70,1793,5008,70,1795,'spruce_planks')
    b.fill(5009,70,1793,5009,70,1795,'spruce_trapdoor[half=bottom,facing=east]')
    for z,d in ((1793,'south'),(1795,'north')):
        b.set(5009,72,z,'dark_oak_trapdoor[open=true,facing='+d+']')
        b.set(5009,71,z,'dark_oak_trapdoor[open=true,facing='+d+']')
    b.fill(5009,73,1791,5009,73,1792,'stripped_mangrove_log')
    b.fill(5009,73,1796,5009,73,1797,'stripped_mangrove_log')
    for z in (1792,1796):
        b.fill(5009,71,z,5009,72,z,WOOD)
    # 图206北窄带在三间前连续，东山距池约六图素。借原台边退半步，
    # 不将整级凸入三格岸路。两端搭在原柱上，阶位、石材和雀替均推拟。
    b.fill(5009,68,1788,5009,68,1798,'stone')
    b.set(5009,69,1789,'stone_brick_stairs[facing=west]')
    b.fill(5009,69,1791,5009,69,1797,'smooth_stone')
    for z in (1792,1796):
        b.set(5009,69,z,PAVING)
    b.set(5009,74,1789,'dark_oak_log[axis=z]')
    for x in (4994,5009):
        b.set(x,73,1789,'dark_oak_slab[type=top]')
        b.set(x,68,1789,'stone')
    for x in (4999,5005):
        b.set(x,74,1789,'dark_oak_log[axis=z]')
    # 山后夹道西去，两路相接处补齐铺地。南廊原阶不动。
    b.fill(5010,68,1799,5012,68,1799,'smooth_stone')
    b.fill(5011,68,1800,5012,68,1801,'andesite')
    b.set(5012,68,1801,PAVING)


def _jian_upper(b):
    """图206楼前后各一窄带。楼的归属和西山回廊参照张宝成图推定，东西两面不强作对称。"""
    # 资料152文件202可见楼西山上下栏转向南面，两头短、中段长。
    # 在原挑檐下把旧栏外让一格，外柱沿西侧相隔二、七、二格。东梯旁仍封护。
    for y in (70,77):
        b.fill(5013,y,1870,5013,y,1881,'air')
        b.fill(5013,y-1,1870,5013,y-1,1881,'spruce_planks')
        b.fill(5012,y-1,1870,5012,y-1,1881,'smooth_stone' if y==70 else 'dark_oak_log[axis=z]')
        b.fill(5012,y,1870,5012,y,1881,'mangrove_fence')
        b.fill(5012,y+4,1870,5012,y+4,1881,'red_terracotta')
        b.fill(5012,y+5,1870,5012,y+5,1881,'dark_oak_log[axis=z]')
        for z in (1870,1872,1879,1881):
            b.set(5012,y,z,'smooth_stone' if y==70 else 'mangrove_planks')
            b.fill(5012,y+1,z,5012,y+4,z,WOOD)
            b.fill(5012,y+5,z,5014,y+5,z,'dark_oak_log[axis=x]')
            b.set(5013,y+4,z,'spruce_stairs[half=top,facing=west]')
        for z,d in ((1873,'north'),(1878,'south')):
            b.set(5012,y+3,z,'dark_oak_stairs[half=top,facing='+d+']')
        # 山窗正中留一幅短槛供俯望。两段短栏与转角楣子颜色取复原画大意。
        b.fill(5012,y,1875,5012,y,1876,'mangrove_slab[type=top]')
        for z in (1874,1877):
            b.set(5012,y,z,'mangrove_planks')
        for z in (1871,1880):
            b.set(5012,y+3,z,'mangrove_slab[type=top]')
        # 檐下西向一格通道穿过南北两端，不改三间正身的柱缝和东梯。
        b.fill(5013,y+5,1873,5013,y+5,1878,'dark_oak_log[axis=z]')
        b.set(5013,y+4,1875,'lantern[hanging=true]')
        b.fill(5014,y+4,1873,5014,y+4,1877,'mangrove_planks')
    # 楼上的两折包到原南北朱栏，北廊西端原来的封栏让出。底层回到侧阶及前院。
    b.set(5014,77,1870,'air')
    for z in (1869,1882):
        b.fill(5012,76,z,5013,76,z,'dark_oak_log[axis=x]')
        b.fill(5012,77,z,5013,77,z,'mangrove_fence')
        b.set(5012,77,z,'mangrove_planks')
    b.fill(5012,69,1882,5013,69,1882,'smooth_stone')
    b.set(5012,70,1882,'mangrove_planks')
    # 梯口西侧临空，借悬空侧的三格封护。留出折返处和上楼出口。
    b.fill(5031,77,1873,5031,77,1875,'mangrove_fence')
    for z in (1873,1875):
        b.set(5031,77,z,'mangrove_planks')


def _jian_plank_bridge(b):
    """图91坞南斜接如园。资料570文件页142记七孔板桥，桩排、梁板和栏式推拟。"""
    # 北路原来在水上停住。岸上仍循原路，在南端实岸收至三格宽，不压入如园廊墙。
    for x,z in _trace(*P(1314,786),*P(1309,794)):
        if z-2<=2009:
            b.fill(x-2,68,z-2,x+2,68,min(z+2,2009),PAVING)
    for x,z in ((4990,2009),(4977,2036)):
        b.fill(x-3,68,z,x+3,68,z,'smooth_stone')
    b.fill(4975,68,2037,4979,68,2038,'andesite')
    b.fill(4976,68,2039,4978,68,2044,PAVING)
    # 斜向板面，六排双桩，桩脚只入本地泥床。横木下空两格，不以铺地填河。
    # 图91与故宫书00005462均见斜接，570文件142记七孔。水线止于两头起步木内沿。
    # 低桥投影会把南三孔收进补岸，沿原桥身逐行申明水面，仍由双桩落床。
    # 北口到第四排原为开水，保留北端石座和两端台阶，不动桥面、梁底与岸路。
    for x,z in _trace(4990,2009,4977,2036):
        if 2026 <= z <= 2034:
            # 最后一孔西侧退到南桥头北沿，避免仅还板下而留下挡水土舌。
            b.water(x-(6 if z==2034 else 3),z,x+3,z)
    timber='dark_oak_log[axis=z]'
    cross='stripped_spruce_log[axis=x]'
    b.fill(4990,68,2011,4991,68,2011,'andesite')
    prev=4990
    for x,z in _trace(4990,2009,4977,2036):
        if z in (2009,2036):
            continue
        at_pier=z in (2013,2017,2021,2025,2029,2033)
        up=min(z-2009,2036-z)
        if at_pier:
            for a in (x-2,x+2):
                b.fill(a,62,z,a,67,z,'stripped_dark_oak_log')
            b.fill(x-3,68,z,x+3,68,z,'dark_oak_log[axis=x]')
        else:
            for a in (x-3,x+3):
                b.set(a,68,z,timber)
        if up==1:
            b.fill(x-3,68,z,x+3,68,z,cross)
            b.fill(x-2,69,z,x+2,69,z,'spruce_stairs[facing='+('south' if z==2010 else 'north')+']')
        else:
            b.fill(x-2,69,z,x+2,69,z,'spruce_planks')
        for a in (x-3,x+3):
            b.set(a,69,z,timber)
            b.set(a,70,z,'stripped_dark_oak_log' if at_pier or up==1 else 'dark_oak_fence')
            if at_pier or up==1:
                b.set(a,71,z,'spruce_slab')
        if x!=prev:
            b.set(x-2,70,z,'dark_oak_fence')
            b.set(x+3,70,z-1,'dark_oak_fence')
        prev=x


def _jian(g):
    """62 鉴园。按《乾隆御品圆明园》图206分为斋、曲尺池、西敞厅、中七间、南楼和长坞。"""
    b=g.b
    g.ground(1314,721,1326,758)
    g.ground(1310,723,1317,742)
    g.paving((1316,719),(1316,728),(1319,728),(1319,738),(1320,741),
             (1320,759),(1318,771),(1314,786))
    _jian_plank_bridge(b)
    g.walk((1320,739),(1320,723),(1312,723),(1312,739),(1325,739))
    g.house(1316,724,31,13,5,style='study',roof='juan',base=2)
    g.fence((1312,727),(1315,727))
    g.fence((1317,727),(1320,727))
    g.entry(1316,727,9,d=5)
    _jian_rocks(g)
    _jian_pendant_gate(b)
    _jian_fishpond(b)
    _jian_pond_rooms(g)
    # 西厅、中堂、南楼。图68和有色总图的两块留白是院地。
    g.walk((1316,754),(1324,754))
    g.house(1320,741,41,11,5,style='garden',roof='juan')
    _jian_fanghui(b)
    g.tree(1327.5,736.75,8)  # 溪东实岸，让开东溪及门前窄路。
    g.tree(1317,768,10,True)
    g.visit('鉴园',1319,734)
    # 船坞向南与湖相通，净绿榭一带保留窄路。
    x,z=P(1325,756)
    b.water(x-4,z+10,x+4,z+76)
    for i in PAIR:
        b.fill(x+5*i,62,z,x+6*i,68,z+76,STONE)
        b.fill(x+5*i,68,z,x+6*i,68,z+76,'polished_andesite')
        # 坞首以北退为陆院，原第一对系桩随岸撤去。
        for j in range(14,77,12):
            b.fill(x+5*i,68,z+j,x+5*i,69,z+j,'stripped_dark_oak_log')
    g.paving((1321,758),(1322,763),(1322,774),r=2)
    _jian_open_hall(g)
    g.dock(1321.5,774,13,13)
    _jian_banks(g)
    _jian_dockside(b)
    _jian_south_bays(b)
    _jian_back_rooms(b)
    _jian_east_turn(b)
    _jian_shishan(b)
    _jian_lakeside(b)
    _jian_peonies(b)
    _jian_lake_rail(b)
    _jian_outer_bank(b)
    _jian_study_front(b)
    _jian_south_cross(b)
    _jian_stone_front(b)
    _jian_loft_screens(b)
    _jian_edges(b)
    _jian_upper(b)
    _jian_lake_elbow(b)
    _jian_north_bay_and_returns(b)


def _jian_north_bay_and_returns(b):
    """《长春园全图准底》鉴园后出东侧小框、北院横墙及师善堂东院收头。"""
    # 图91、图206及展2均另留小框。取一间低屋，不定用途；向北借原有岸路。
    # 与后三间间隔 X5019，东山以外留溪岸，不把溪口方向的旧石路盖在室内。
    u,v=5020,5026
    beam='dark_oak_log[axis=x]'
    for z in range(1733,1737):
        b.fill(u,69,z,v,69,z,'stone_bricks')
        if z in (1734,1735):
            b.fill(u+1,69,z,v-1,69,z,'spruce_planks')
        for x in (u,v):
            if z in (1733,1736):
                b.set(x,70,z,'andesite')
                b.fill(x,71,z,x,72,z,'stripped_spruce_log')
            else:
                b.fill(x,70,z,x,72,z,'white_terracotta')
                if x==v:
                    b.set(x,70,z,'spruce_planks')
                    b.set(x,71,z,'white_stained_glass_pane')
                    b.set(x,72,z,'dark_oak_log[axis=z]')
            b.set(x,73,z,'dark_oak_log[axis=z]')
    b.fill(u+1,70,1736,v-1,72,1736,'white_terracotta')
    for z in (1733,1736):
        b.fill(u+1,73,z,v-1,73,z,beam)
    for x in (5021,5025):
        b.fill(x,70,1733,x,72,1733,'spruce_planks')
        b.set(x,71,1733,'white_stained_glass_pane')
        b.set(x,72,1733,'dark_oak_fence')
        b.set(x,72,1732,'dark_oak_stairs[facing=south,half=top]')
        b.set(x,70,1735,'dark_oak_slab')
    # 北阶内收，台面低于正斋。坡檐、山尖、槛窗均属推拟。
    b.fill(5022,69,1733,5024,69,1733,'stone_brick_stairs[facing=south]')
    b.fill(u,73,1732,v,73,1732,'spruce_slab[type=top]')
    for x in (5021,5025):
        b.set(x,73,1732,'dark_oak_log[axis=z]')
    for z,h in enumerate((0,1,2,2,1,0),1732):
        for x in range(u,v+1):
            if h==2:
                b.set(x,74,z,'dark_oak_planks')
            b.set(x,74+h//2,z,'deepslate_tiles' if h==1 else 'deepslate_tile_slab')
        if h:
            for x in (u,v):
                b.set(x,74,z,'polished_deepslate')

    # 垂花门横墙到两廊内柱收头。旧墙帽压住柱顶卷杀，收去伸入廊心的两列。
    for a,d in ((4994,-1),(5022,1)):
        for x in (a+d,a+2*d):
            b.fill(x,70,1756,x,74,1756,'air')
            b.set(x,73,1755,'air')
            b.set(x,73,1757,'air')
        b.set(a,73,1757,'dark_prismarine')
        b.set(a,74,1756,'dark_oak_log[axis=z]')
        b.set(a+d,73,1757,'dark_oak_stairs[half=top,facing='+('east' if d<0 else 'west')+']')

        # 柱外侧的廊心对斋前台明，两檐相差一格。退在台沿，不移动旧灯和梢柱。
        b.set(a+2*d,70,1751,'stone_brick_stairs[facing=north]')

    # 师善堂东院单线向西折至南廊第一排角柱。北端接五间东梢原柱，保留檐下通道。
    # 原墙多出两格，悬在廊端侧面，墙身与柱间又漏一格。折回后与外侧旱路分开。
    b.fill(5042,69,1863,5042,73,1864,'air')
    b.fill(5041,73,1863,5043,73,1864,'air')
    b.fill(5041,68,1862,5041,69,1862,'stone_bricks')
    b.fill(5041,70,1862,5041,72,1862,'white_terracotta')
    b.set(5041,73,1862,'deepslate_tiles')
    b.fill(5041,73,1863,5042,73,1863,'deepslate_tile_slab')
    # 原铺地到两端檐口均差整格。两阶收入原有台边，错开角柱，南接旧廊及坞北阶。
    for x1,z,d in ((5037,1818,'north'),(5036,1862,'south')):
        b.fill(x1,68,z,x1+2,68,z,'stone_bricks')
        b.fill(x1,69,z,x1+2,69,z,'stone_brick_stairs[facing='+d+']')
        b.fill(x1,68,z+(1 if d=='north' else -1),x1+2,68,z+(1 if d=='north' else -1),'smooth_stone')


def _jian_lake_elbow(b):
    """图91、206的外湖折岸。廊下台面回接横屋西山，不把水口填到敞厅。"""
    # 旧西岸止于 Z1804，南廊板却挑到 Z1806。两行台石分别接两侧驳岸。
    # 挑边下收半格。石缝、栏材、阶宽按现有柱距推拟，Y65 以下水体不动。
    for x in range(4989,4999):
        b.fill(x,66,1805,x,67,1805,'stone_bricks')
        b.set(x,66,1806,'stone_brick_stairs[half=top,facing=north]')
        b.set(x,67,1806,'andesite' if x in (4992,4998) else 'stone_bricks')
        b.fill(x,68,1805,x,68,1806,'polished_andesite')
    # 原转栏西端两列缺台面。补足旧栏下承托，不向东延栏占用开敞一跨。
    b.fill(4990,69,1805,4991,69,1806,'stone_bricks')
    # 岸头与横屋西檐间原地低一级。在开敞柱间内收踏步，保留两侧各一格。
    b.fill(5000,69,1806,5001,69,1806,'stone_brick_stairs[facing=north]')
    b.fill(5000,68,1807,5001,68,1807,'smooth_stone')
    b.fill(5000,68,1808,5001,68,1808,'andesite')


def build(b: B):
    g = _Garden(b)
    _palace(g)
    _central(g)
    _haiyue(g)
    _siyong(g)
    _jade(g)
    _lion(g)
    _temples(g)
    _zelan(g)
    _qian(g)
    _ru(g)
    _jian(g)
    g.finish()
