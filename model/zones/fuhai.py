"""福海。定位见 notes/fuhai.md。坐标点用扫描像素，营造尺寸、标高用方块。"""
from math import sin, cos, pi, hypot
from random import Random

from voxel import P
from timber import hall, pavilion, gallery, wall, gate

STONE = 'stone_bricks'
EDGE = 'smooth_stone'
PAVE = 'polished_andesite'
WHITE = 'white_terracotta'
RED = 'stripped_mangrove_log'
BEAM = 'dark_oak_planks'
GOLD = 'gold_block'
JADE = 'dark_prismarine'
GLASS = 'white_stained_glass_pane'
FENCE = 'mangrove_fence'
LAMP = 'lantern[hanging=true]'
LEAF = '_leaves[persistent=true]'


def mark(b, name, x, y, z):
    # 游线同时约束坐标、头顶、地面，不能在另一座楼层里碰巧找到空间。
    assert b.get(x, y-1, z) not in (None, 'air'), name
    for h in (y, y+1):
        assert b.get(x, h, z) in ('air', None), (name, x, h, z, b.get(x, h, z))
        b.set(x, h, z, 'air')
    b.mark(name, x, y, z)


def pier(b, x, z, w, d, y=68, mat=STONE, foot=61):
    b.fill(x-w, foot, z-d, x+w, y-1, z+d, mat)
    b.fill(x-w, y, z-d, x+w, y, z+d, EDGE)


def quay(b, u, v, face, width=3, top=68, length=7):
    """一级一级落到水面，岸上起算，两侧收石垂带。"""
    x, z = P(u, v)
    dx, dz = {'n': (0, -1), 's': (0, 1), 'w': (-1, 0), 'e': (1, 0)}[face]
    for i in range(length + 1):
        y = top-round((top-65)*i/length)
        for j in range(-width-1, width+2):
            a, c = x+dx*i+dz*j, z+dz*i+dx*j
            k = int(abs(j) > width)
            b.fill(a, 61, c, a, y-1+k, c, STONE)
            b.set(a, y+k, c, 'polished_diorite' if k else EDGE)
            if i and not k:
                b.fill(a, y+1, c, a, top+2, c, 'air')
            if k and i in (0, length):
                b.set(a, y+2, c, 'diorite_wall')


def passage(b, pts, r=2, y=68, mat='gravel', shore=False):
    for p, q in zip(pts, pts[1:]):
        x, z = P(*p)
        a, c = P(*q)
        n = max(abs(x-a), abs(z-c), 1)
        for i in range(n+1):
            h, k = round(x+(a-x)*i/n), round(z+(c-z)*i/n)
            if shore:
                b.fill(h-r, 65, k-r, h+r, y-1, k+r, STONE)
            elif mat == 'gravel':
                b.fill(h-r, y-1, k-r, h+r, y-1, k+r, 'dirt')
            b.fill(h-r, y, k-r, h+r, y, k+r, mat)


def rail(b, x, z, a, c, y, wood=FENCE, spacing=5):
    b.line(x, y, z, a, y, c, wood)
    n = max(1, round(max(abs(a-x), abs(c-z))/spacing))
    for i in range(n+1):
        h, k = round(x+(a-x)*i/n), round(z+(c-z)*i/n)
        b.set(h, y, k, RED if wood == FENCE else 'polished_diorite')
        b.set(h, y+1, k, 'smooth_sandstone_slab' if wood == FENCE else 'smooth_stone_slab')


def bridge(b, p, q, kind='wood', rise=2, radius=3, y=68, wet=True, *, flush=False):
    """折桥各段 / 高拱石桥 / 步梁 / 水闸。中间净空，桩脚穿水至 61。"""
    x, z = P(*p)
    a, c = P(*q)
    n = max(abs(x-a), abs(z-c))
    dx, dz = (1, 0) if abs(z-c) > abs(x-a) else (0, 1)
    beam = 'stripped_mangrove_log[axis=z]' if dx else 'stripped_mangrove_log[axis=x]'
    stone = kind in ('stone', 'sluice')
    deck = EDGE if stone else ('birch_planks' if kind == 'jade' else 'spruce_planks')
    side = 'diorite_wall' if stone else ('warped_fence' if kind == 'jade' else FENCE)
    spans = max(1, round(n/10))
    prev = None
    for i in range(n+1):
        j = min(i, n-i)
        t = round(x+(a-x)*i/n)
        u = round(z+(c-z)*i/n)
        h = y+min(j, round(rise*sin(pi*i/n)))
        s = round(i*spans/n)
        post = i == round(n*s/spans)
        if wet and j >= 5:
            b.water(t-dx*(radius+1), u-dz*(radius+1), t+dx*(radius+1), u+dz*(radius+1))
        if stone:
            inner = max(2, n*.36)
            soffit = 61 if abs(i-n/2) >= inner else round(65+(h-67)*(1-((i-n/2)/inner)**2)**.5)
            if kind == 'sluice':
                soffit = 61 if j < 5 or abs(i-n/2) <= 1 else h-2
            for v in range(soffit,h):
                # 低拱腹以倒踏步砌券。桥台实砌，两端到水底，拱跨内不落桩。
                mat = STONE
                if soffit>61 and v<68:
                    face = (('north','south') if dx else ('west','east'))[i*2>n]
                    mat='stone_brick_stairs[half=top,facing='+face+']'
                b.fill(t-radius*dx,v,u-radius*dz,t+radius*dx,v,u+radius*dz,mat)
        elif post:
            b.fill(t-radius*dx, h-1, u-radius*dz, t+radius*dx, h-1, u+radius*dz,
                   BEAM if h>68 else 'dark_oak_slab[type=top]')
        for l in range(-radius, radius+1):
            xx, zz = t+l*dx, u+l*dz
            edge = abs(l) == radius
            b.set(xx, h, zz, (PAVE if stone else 'mangrove_planks') if edge else deck)
            if not edge:
                b.fill(xx, h+1, zz, xx, h+3, zz, 'air')
                continue
            if not stone:
                if flush:
                    # 岛桥低临水，边梁与面板齐平，只有桩顶设横枕。
                    b.set(xx,h,zz,beam)
                else:
                    b.set(xx, h-1, zz, BEAM if h>68 else 'dark_oak_slab[type=top]')
                if post:
                    b.fill(xx, 61, zz, xx, h-1, zz, 'stripped_dark_oak_log')
                    b.set(xx, 65, zz, STONE)
            # 栏柱仅在墩、桩顶，不穿过拱圈。
            b.set(xx, h+1, zz, ('polished_diorite' if stone else 'mangrove_planks') if post else side)
            if post:
                b.set(xx, h+2, zz, 'smooth_stone_slab' if stone else 'cut_sandstone_slab')
            if prev:
                tx, tz, ty = prev
                if t != tx and u != tz:
                    # 补栏边锯齿缺口，只占外角。
                    outside = l*(dx*(t-tx)+dz*(u-tz)) > 0
                    bx, bz = (t+l*dx, tz+l*dz) if outside == bool(dx) else (tx+l*dx, u+l*dz)
                    b.set(bx, h, bz, 'mangrove_planks' if not stone else PAVE)
                    b.set(bx, h+1, bz, side)
        prev = t, u, h
    if kind == 'sluice':
        for k in (-1, 1):
            xx, zz = (x+a)//2 + k*radius*dx, (z+c)//2 + k*radius*dz
            b.fill(xx, y+1, zz, xx, y+4, zz, 'stripped_dark_oak_log')
            b.set(xx, y+5, zz, 'dark_prismarine_slab')
            for j in (-2, 2):
                b.set(xx+j*dz, y+1, zz+j*dx, 'grindstone[face=floor,facing=north]')


def bank(b, u, v, rx, rz, height=0, seed=1, rocky=False, *, cut_se=0):
    """不规则土丘、岛脚或点景湖石，重叠时保留高者。"""
    x, z = P(u, v)
    rng = Random(seed+x*104729+z)
    for i in range(-rx, rx+1):
        for j in range(-rz, rz+1):
            d = hypot(i/rx, j/rz) + .045*sin(.7*i+.17*j)+.04*cos(.44*j)
            if cut_se and i>0 and j>0:
                d += cut_se*(i/rx)*(j/rz)
            if d > 1:
                continue
            xp, zp = x+i, z+j
            h = round(height*(1-d*d)**(.52 if rocky else 1.35))
            y = 68+h
            if b.get(xp, y+1, zp) is not None:
                continue
            rim = d > .87 and rng.random() < .72
            mat = rng.choice(('tuff', 'andesite', 'stone', 'cobblestone', 'mossy_cobblestone'))
            b.fill(xp, 64 if rim or not height else 67, zp, xp, y-1, zp, mat if rocky or rim else 'dirt')
            b.set(xp, y, zp, mat if rocky or rim else 'grass_block')
            if not rocky and not rim and rng.random() < .05:
                b.set(xp, y+1, zp, 'fern')


def tree(b, u, v, h=14, kind='pine', y=69):
    """偏干松、垂柳与点花，用局部种子塑造临水姿态。"""
    x, z = P(u, v)
    rng = Random(x*7891+z+y)
    trunk, leaf = {'willow':('oak', 'azalea'), 'pine':('spruce', 'spruce'),
                   'apricot':('cherry', 'cherry'), 'elm':('oak', 'oak')}[kind]
    log = trunk+'_log'
    k = rng.choice((-1, 1))
    if b.get(x, y-1, z) is None:
        for level in range(68,y-1):
            if b.get(x,level,z) is None:
                b.set(x,level,z,'dirt')
        b.set(x, y-1, z, 'grass_block')
    b.fill(x, y, z, x, y+h//3, z, log)
    b.branch(x, y+h//3, z, x+2*k, y+h*2//3, z, log)
    b.fill(x+2*k, y+h*2//3, z, x+2*k, y+h, z, log)
    leaves = set()
    for i in range(6):
        theta = 2.4*i+x
        r = round(h*(5-i)*.066)
        a, c = x+2*k+round(cos(theta)*r), z+round(sin(theta)*r)
        t = y+h-round((5-i)*h*(.077 if kind == 'pine' else .047))
        b.branch(x+2*k, max(y+h*2//3,t-2), z, a, t, c, log)
        sz = max(2, round(h*.20))
        for p in range(-sz,sz+1):
            for q in range(-sz,sz+1):
                dist = hypot(p, q)
                if dist > sz+rng.random()*.7:
                    continue
                top = t+round((1-dist/sz)*(1.1 if kind == 'pine' else 2.7))
                low = t-rng.randrange(2)
                if kind == 'willow' and dist > sz-1 and rng.random() < .36:
                    low = max(y+1, low-rng.randint(3, h//2))
                for v0 in range(low, top+1):
                    leaves.add((a+p, v0, c+q))
    # 岸壁、楼檐有时会截断柳梢。只生长与本树枝条沿面相连的叶簇。
    stack=[(x,y,z)]
    seen=set(stack)
    while stack:
        i,j,g=stack.pop()
        for pos in ((i-1,j,g),(i+1,j,g),(i,j-1,g),(i,j+1,g),(i,j,g-1),(i,j,g+1)):
            if pos in seen:
                continue
            seen.add(pos)
            mat=b.get(*pos)
            if pos in leaves and mat is None:
                b.set(*pos,leaf+LEAF)
            elif mat!=log:
                continue
            stack.append(pos)


def seat(b, x, y, z, w=2):
    b.fill(x-w, y, z-1, x+w, y, z+1, 'dark_oak_slab[type=top]')
    b.fill(x-w, y+1, z-1, x+w, y+1, z-1, 'dark_oak_trapdoor[open=true,facing=south]')
    b.fill(x-w, y+1, z, x+w, y+1, z+1, 'red_carpet')
    for xx in (x-w-1, x+w+1):
        b.set(xx, y, z, 'spruce_planks')
        b.set(xx, y+1, z, 'potted_azalea_bush')


def tablet(b,x,y,z,title,face='south'):
    """坐标为额枋中线。匾背整体落在枋上，题字另出一格。"""
    dx,dz={'south':(0,1),'north':(0,-1),'west':(-1,0),'east':(1,0)}[face]
    for i in range(-2,3):
        b.set(x+i*dz,y,z+i*dx,'blue_terracotta' if abs(i)<2 else 'chiseled_sandstone')
    b.plaque(x+dx,y,z+dz,title,facing=face)


def reading_desk(b,x,y,z,across=False):
    """长案、书匣、盆竹、靠椅，长轴按看窗方向布置。"""
    i,j=(0,1) if across else (1,0)
    for k in range(-2,3):
        b.set(x+i*k,y,z+j*k,BEAM if abs(k)==2 else 'dark_oak_slab[type=top]')
    b.set(x-i*2,y+1,z-j*2,'potted_bamboo')
    b.set(x+i*2,y+1,z+j*2,'lantern')
    b.set(x,y+1,z,'light_weighted_pressure_plate')
    b.set(x-j*2,y,z+i*2,'spruce_stairs[facing='+('west' if across else 'south')+']')


def shutter_bay(b,x,y,z,dx,dz,span,height,door=False):
    """两柱间的槛窗或开扇。沿轴留出两端柱位，中门内两扇向两侧收起。"""
    for k in range(1,span):
        a,c=x+dx*k,z+dz*k
        dist=min(k,span-k)
        if door and dist>1:
            b.fill(a,y,c,a,y+height-2,c,'air')
        else:
            b.fill(a,y,c,a,y+1,c,'mangrove_planks')
            for h in range(2,height-1):
                sash=dist==1 or (2*k==span) or (height>=7 and h==4)
                b.set(a,y+h,c,'dark_oak_fence' if sash else GLASS)
        b.set(a,y+height-1,c,'mangrove_trapdoor[half=top]')
        b.set(a,y+height,c,BEAM)


def roll(b, x, z, y, w, d, bays, divisions, *, tile='gray', transverse=False,
         open_front=0, porch=0, tall=8, trim='gray', through=True, surround=None,
         axes=None):
    """勾连搭的各卷共用柱列。divisions 是每条檐沟在进深方向的位置。
    y 为室内脚底，正向朝南。transverse 时转向西，局部横轴朝南。
    """
    def put(i, h, j, mat):
        b.set(x-j if transverse else x+i, h, z+i if transverse else z+j, mat)

    def beam(i, h, j, a, k, c, mat):
        if transverse:
            b.fill(x-j, h, z+i, x-c, k, z+a, mat)
        else:
            b.fill(x+i, h, z+j, x+a, k, z+c, mat)

    # 有周廊者按金柱间面阔定开间，外围另列檐柱，山面也留出通道。
    aw,ad=surround or (w,d)
    inner=list(axes) if axes else [round(-aw+2*aw*i/bays) for i in range(bays+1)]
    cols = [-w,*inner,w] if surround else inner
    e = y+tall
    beam(-w-1, y-2, -d-1, w+1, y-2, d+1, STONE)
    beam(-w-1, y-1, -d-1, w+1, y-1, d+1, EDGE)
    beam(-w+1, y-1, -d+1, w-1, y-1, d-1, 'spruce_planks')
    beam(-w, y, -d, w, e-2, d, 'air')
    for j in (-d, *divisions, d):
        beam(-w, e-1, j, w, e-1, j, BEAM)
        beam(-w, e-2, j, w, e-2, j, JADE)
        for i in cols:
            if j == d and abs(i) < open_front:
                continue
            beam(i, y, j, i, e-3, j, RED)
            put(i, y, j, 'polished_diorite')
            put(i, e-2, j, 'warped_planks')
            if j in (-d, d):
                k = 1 if j > 0 else -1
                put(i, e-1, j+k, JADE)
                put(i, e-1, j+2*k, BEAM)
                put(i, e-2, j+k, 'cut_sandstone')
        if j not in (-d, d):
            for a, c in zip(cols, cols[1:]):
                put((a+c)//2,e-3,j,LAMP)
    for i in cols:
        beam(i,e-1,-d,i,e-1,d,BEAM)
    if surround:
        cuts=[-ad,*divisions,ad]
        for j in (-ad,ad):
            for i in inner:
                beam(i,y,j,i,e-2,j,RED)
                put(i,y,j,'polished_diorite')
            for a,c in zip(inner,inner[1:]):
                shutter_bay(b,x+a,y,z+j,1,0,c-a,tall-2,door=a<0<c)
        for i in (-aw,aw):
            for start,end in zip(cuts,cuts[1:]):
                mid=(start+end)//2
                for k in (i,(-w if i<0 else w)):
                    beam(k,y,mid,k,e-2,mid,RED)
                    put(k,y,mid,'polished_diorite')
                    beam(k,e-1,start,k,e-1,end,BEAM)
                for a,c in ((start,mid),(mid,end)):
                    shutter_bay(b,x+i,y,z+a,0,1,c-a,tall-2)
                beam(i,e-2,start,i,e-2,end,BEAM)
                beam(i,e-2,mid,(-w if i<0 else w),e-2,mid,JADE)
    for i in (() if surround else (-w,w)):
        for j in range(-d+1, d):
            if j not in divisions:
                beam(i, y, j, i, e-2, j, WHITE)
                put(i,y,j,STONE)
                if abs(j) <= 1:
                    beam(i,y+2,j,i,e-4,j,GLASS)
    for j in (() if surround else (-d,d-porch)):
        for i in range(-w+1, w):
            if i in cols:
                beam(i, y, j, i, e-3, j, RED)
            elif abs(i) > max(1,w//bays-1) or (not through and j < 0):
                beam(i, y, j, i, y+1, j, 'mangrove_planks')
                beam(i,y+2,j,i,e-4,j, GLASS if (i+w)%3 else 'dark_oak_fence')
                put(i,e-3,j,'mangrove_trapdoor[half=top]')
        beam(-w,e-2,j,w,e-2,j,JADE)
    for j in (d+2, -d-2):
        if j>0 or through:
            beam(-2,y-2,j,2,y-2,j,EDGE)

    # 卷棚不设横向硬正脊。半砖分段做举折，两山收边，彩瓦剪边。
    shades = {'gray': ('deepslate_tiles','deepslate_tile_slab'),
              'green': (JADE,'dark_prismarine_slab'),
              'blue': ('warped_planks','warped_slab'),
              'yellow': ('cut_sandstone','cut_sandstone_slab'),
              'purple': ('polished_blackstone_bricks','polished_blackstone_brick_slab')}
    bounds = [-d-2, *divisions, d+2]
    for a, c in zip(bounds, bounds[1:]):
        r = (c-a)/2
        for j in range(a, c+1):
            distance = min(c-j, j-a)
            k = round(.54*distance+.63*distance**2/r)
            for i in range(-w-2, w+3):
                edge = w+2-abs(i)
                lift = max(0, 3-edge-distance) if j <= -d or j >= d else 0
                half = k+lift+int(edge==0)
                h = e+half//2
                full, slab = shades[trim if edge <= 1 or distance == 0 else tile]
                if h > e:
                    put(i,h-1,j,full)
                put(i,h,j,slab if half%2 == 0 else full)
                if abs(i) == w and h > e and -d <= j <= d:
                    beam(i,e,j,i,h-1,j,WHITE)
                    put(i,h-1,j,BEAM)
                if j in (-d-2,d+2):
                    put(i,e-1,j,JADE if (i+w)%3 else BEAM)
                if edge == 0 and distance==0 and trim in ('yellow','green'):
                    put(i,h+1,j,'cut_sandstone_slab')
    return e


def pengdao_porch(b,x,z):
    """下檐五间，明间取宽，尽间收方。两端山花下另出斜脊。"""
    b.fill(x-17,69,z+14,x+17,69,z+24,STONE)
    b.fill(x-17,70,z+14,x+17,70,z+24,EDGE)
    # 次梢间出短栏，前排檐柱与殿身金柱相望。牌匾悬于柱后一道横枋。
    b.fill(x-16,77,z+22,x+16,77,z+22,'dark_oak_log[axis=x]')
    b.fill(x-4,77,z+21,x+4,77,z+21,JADE)
    for i in (-16,-10,-4,4,10,16):
        a=x+i
        b.fill(a,71,z+22,a,77,z+22,RED)
        b.set(a,71,z+22,'polished_diorite')
        b.set(a,77,z+22,'warped_planks')
        b.fill(a,78,z+16,a,78,z+23,'dark_oak_log[axis=z]')
        b.set(a,77,z+23,'warped_stairs[facing=north,half=top]')
        for s in (-1,1):
            if abs(i+s)>16:continue
            face='west' if s>0 else 'east'
            b.set(a+s,76,z+22,'dark_prismarine_stairs[facing='+face+',half=top]')
    for s in (-1,1):
        a=x+s*16
        b.fill(a,77,z+16,a,77,z+21,'dark_oak_log[axis=z]')
        b.fill(a,71,z+17,a,71,z+21,FENCE)
        # 图112、114的低栏越入明间，留中五格，与台阶两侧的垂带错开。
        for i in range(3,16):
            if i not in (4,10):
                b.set(x+s*i,71,z+22,FENCE)
                b.set(x+s*i,72,z+22,'dark_oak_trapdoor[half=bottom]')
        for j in range(17,22):
            b.set(a,72,z+j,'dark_oak_trapdoor[half=bottom]')
        for i in (7,13):
            b.fill(x+i*s-2,78,z+21,x+i*s+2,78,z+21,'warped_planks')
            b.set(x+i*s,77,z+21,LAMP)
    tablet(b,x,76,z+21,'蓬島瑤臺')
    # 两卷本体较高。抱厦于南廊上接沟，山面到次梢间檐柱收头。
    for i in range(-18,19):
        n=abs(i)
        a=x+i
        if n<16:
            b.fill(a,79,z+15,a,82,z+18,'air')
            b.set(a,78,z+16,'dark_oak_log[axis=x]')
        if n<16 and n not in (4,10):
            b.fill(a,78,z+17,a,78,z+20,'warped_planks')
        for j in range(14,25):
            c=z+j
            v=abs(j-19)
            q=(6,5,3,2,1,1)[v]
            if j in (15,16):
                q=5 if j==15 else 3
            if n>15:
                q=min(q,18-n)+max(0,n+v-20)
            if n==15 and v<=2:
                q+=1
            y=78+q//2
            # 由廊顶接下来的后坡只有三格，侧梢狭处压入正殿的剪边。
            if n>=16 and j<=17:continue
            if n<16 and j<15:
                b.set(a,80,c,'dark_oak_log[axis=x]')
                continue
            if n==15 and v<=2:
                b.fill(a,78,c,a,y-1,c,BEAM)
                if y>=80:b.set(a,79,c,'red_terracotta')
            elif y>78:
                b.set(a,y-1,c,BEAM if n>=16 else JADE)
            edge=(v==5 or n==18 or n==15 and v<=2 or n>=16 and v==n-13)
            b.set(a,y,c,(JADE if q%2 else 'dark_prismarine_slab') if edge
                  else ('bricks' if q%2 else 'brick_slab'))
            if n==18 and j==18:
                b.set(a,78,c,JADE)
            if n>=16 and v==n-13:
                b.set(a,y,c,JADE)
                if n==18:b.set(a,y+1,c,'dark_prismarine_slab')
            if j==24:
                b.set(a,y-1,c,'cut_sandstone' if n in (4,10,16) else 'warped_planks')
    # 图114台明外的窄铺边，随正殿、抱厦、垂带逐折包回。每格近半米，只以缝色折示砖向。
    for s in (-1,1):
        seq=((23,18),(18,18),(18,25),(5,25),(5,27),(0,27))
        for (i,j),(u,v) in zip(seq,seq[1:]):
            for k in range(abs(i-u)+abs(j-v)+1):
                a=x+s*(i-k if u<i else i)
                c=z+j+(k if v>j else 0)
                b.set(a,68,c,STONE if k%2 else 'polished_diorite')
    # 阶仍七格净宽，下两级再接庭心。垂带沿两旁逐层落地。
    for i in (-4,4):
        b.fill(x+i,69,z+24,x+i,71,z+24,'polished_diorite')
        b.fill(x+i,69,z+25,x+i,70,z+25,'polished_diorite')
        b.set(x+i,69,z+26,'polished_diorite')
        b.set(x+i,71,z+25,'polished_diorite_slab')
        b.set(x+i,70,z+26,'polished_diorite_slab')
    b.fill(x-3,69,z+25,x+3,69,z+25,EDGE)
    b.fill(x-3,70,z+25,x+3,70,z+25,'stone_brick_stairs[facing=north]')
    b.fill(x-3,69,z+26,x+3,69,z+26,'stone_brick_stairs[facing=north]')


def pengdao_rear(b,x,z,cols):
    """图113、114的后檐单门和台唇，廊柱与门口中心线相隔三格。北沿无另设登舟阶的依据。"""
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    for i in range(-23,24):
        # 图113北台沿出廊柱一步。北面止于旧岸内，不将台明做成码头。
        u=x+i
        base='polished_andesite' if i in cols else STONE
        b.set(u,69,z-17,base)
        b.set(u,70,z-17,'smooth_stone' if i not in cols else 'polished_diorite')
        if abs(i)>21:continue
        # 檐柱之间的两条行走线不放家具。
        b.set(u,70,z-15,'polished_andesite' if i in cols else PAVE)
        b.set(u,70,z-14,EDGE if i in cols else PAVE)
    for i in cols:
        u=x+i
        b.fill(u,78,z-16,u,78,z-13,tz)
        b.set(u,78,z-17,'warped_stairs[half=top,facing=south]')
        for d in (-1,1):
            if abs(i+d)<22:
                face='east' if d<0 else 'west'
                b.set(u+d,78,z-16,'dark_prismarine_stairs[half=top,facing='+face+']')
    # 槛墙接山墙的砖脚。后檐明间依四扇位置，中间打开，左右旁扇折收入内。
    # 毗邻六间按图112同殿前脸的双扇与亮格推拟，不能由图114判定装饰。
    for lo,hi in zip(cols,cols[1:]):
        mid=(lo+hi)//2
        for i in range(lo+1,hi):
            u=x+i
            dist=min(i-lo,hi-i)
            if mid==0:
                if abs(i)>1:
                    b.set(u,71,z-13,tx)
                    b.set(u,72,z-13,'chiseled_sandstone')
                    b.fill(u,73,z-13,u,76,z-13,'dark_oak_fence' if abs(i)==3 else GLASS)
                    b.set(u,75,z-13,'mangrove_trapdoor[half=top]')
                else:
                    b.fill(u,71,z-13,u,76,z-13,'air')
                b.set(u,77,z-13,'spruce_fence')
            else:
                b.set(u,71,z-13,STONE)
                b.set(u,72,z-13,tx)
                b.fill(u,73,z-13,u,76,z-13, 'stripped_spruce_log' if i==mid else GLASS)
                if i!=mid:
                    b.set(u,75,z-13,'mangrove_trapdoor[half=top]')
                b.set(u,77,z-13,'spruce_fence')
            b.set(u,78,z-13,tx)
            # 望柱下分档，栏心透空。朱栏、浅柱及截面属推拟。
            b.set(u,71,z-16,'polished_diorite' if i==mid else FENCE)
            b.set(u,72,z-16,'mangrove_slab' if i==mid else 'mangrove_trapdoor[half=bottom]')
            b.set(u,78,z-15,'spruce_slab[type=top]' if dist==1 else 'dark_oak_slab[type=top]')
    for s in (-1,1):
        u=x+3*s
        b.fill(u,71,z-12,u,72,z-12,'mangrove_planks')
        b.fill(u,73,z-12,u,76,z-12,'dark_oak_fence')
        b.set(u,77,z-12,tz)
        for j in (-15,-14):
            b.set(x+22*s,78,z+j,tz)


def island_hall(b,x,z):
    # 图112至114按图尺约45格宽。七间明间加阔，前后金柱、廊柱和抱厦同缝。
    cols=(-22,-16,-10,-4,4,10,16,22)
    roll(b,x,z,71,22,13,7,[0],tile='gray',trim='yellow',through=False,tall=10,axes=cols)
    # 图咏前卷见暖色剪边，后卷露青顶。不同琉璃色以深瓦、青石与浅黄石折示。
    for sign in (-1,1):
        for j in (7,8):
            b.fill(x-22,84,z+j*sign,x+22,84,z+j*sign,'cut_sandstone' if sign>0 else JADE)
            b.fill(x-22,85,z+j*sign,x+22,85,z+j*sign,
                   'cut_sandstone_slab' if sign>0 else 'dark_prismarine_slab')
    for s in (-1,1):
        # 山面卷端帽瓦须坐实，整块承起上方半砖。
        for i in (-24,24):
            b.set(x+i,83,z+15*s,'cut_sandstone')
        # 北面先铺至檐柱脚，柱外台唇和后门归入后廊。
        edge=17 if s>0 else -16
        b.fill(x-23,69,z+14*s,x+23,69,z+edge,STONE)
        b.fill(x-23,70,z+14*s,x+23,70,z+edge,EDGE)
        a=x+22*s
        # 平面山面无窗。两卷共柱，墙根以砖，山头接到前后廊柱。
        for j in range(-16,17):
            if j in (-16,-13,0,13,16):continue
            b.fill(a,71,z+j,a,72,z+j,STONE)
            b.fill(a,73,z+j,a,79,z+j,WHITE)
            b.set(a,80,z+j,'dark_oak_log[axis=z]')
        # 图114后檐明间一门，前檐中三间三门。内外柱间让出两格通廊。
        b.fill(x-22,79,z+16*s,x+22,79,z+16*s,'dark_oak_log[axis=x]')
        for i in cols:
            a=x+i
            b.fill(a,71,z+16*s,a,78,z+16*s,RED)
            b.set(a,71,z+16*s,'polished_diorite')
            b.set(a,79,z+16*s,'warped_planks')
            b.fill(a,80,z+13*s,a,80,z+16*s,'dark_oak_log[axis=z]')
            b.set(a,79,z+17*s,JADE)
        for lo,hi in zip(cols,cols[1:]):
            door=lo<0<hi or (s>0 and abs(lo+hi)==14)
            shutter_bay(b,x+lo,71,z+13*s,1,0,hi-lo,8,door=door)
            if max(abs(lo),abs(hi))>16 or s<0:
                b.fill(x+lo+1,71,z+16*s,x+hi-1,71,z+16*s,FENCE)
            if s<0:continue
            for i in range(lo+1,hi):
                leaf=min(i-lo,hi-i)==1
                if door and not leaf:continue
                a=x+i
                b.set(a,71,z+13,BEAM if door else 'stripped_spruce_log[axis=x]')
                b.set(a,72,z+13,'chiseled_sandstone' if door else 'dark_oak_log[axis=x]')
                for h in (73,74,76,77):
                    b.set(a,h,z+13,'spruce_fence' if door or i*2==lo+hi else GLASS)
                b.set(a,75,z+13,'mangrove_trapdoor[half=top]')
                b.set(a,78,z+13,'dark_oak_log[axis=x]')
                if door:
                    b.fill(a,71,z+14,a,72,z+14,'mangrove_planks')
                    b.fill(a,73,z+14,a,77,z+14,'dark_oak_fence')
                    b.set(a,78,z+14,BEAM)
        # 进深超过筒瓦卷面，挑檐压到廊柱外。黄剪边接到两山。
        for i in range(-24,25):
            a=x+i
            for j in (16,17,18):
                u=abs(i)
                # 硬山两端到墙就收口，不让东南角低檐侵入畅襟楼看台。
                if j>16 and u>22:continue
                lift=max(0,u+j-39)
                q=18-j+lift
                h=79+q//2
                outer=j==18 or u>=22
                b.set(a,h,z+j*s,('cut_sandstone' if q%2 else 'cut_sandstone_slab') if outer
                      else (JADE if q%2 else 'dark_prismarine_slab'))
                if j!=16:
                    b.set(a,h-1,z+j*s,BEAM if j==18 and i not in cols else JADE)
                if j==16 and u>=22:
                    b.set(a,80,z+j*s,JADE)
                    b.set(a,81,z+j*s,'cut_sandstone_slab')
    pengdao_porch(b,x,z)
    pengdao_rear(b,x,z,cols)
    # 《蓬岛瑶台八咏》有碎玉合屏，屏置宝座后是推定。旁边两列仍作隔扇。
    b.fill(x-4,71,z-10,x+4,75,z-10,BEAM)
    jade=('prismarine','smooth_quartz','calcite','light_gray_glazed_terracotta')
    for j,pattern in enumerate(('0203120','2130213','1020310')):
        for i,t in enumerate(pattern,-3):
            b.set(x+i,72+j,z-10,jade[int(t)])
    for s in (-1,1):
        b.fill(x+4*s,71,z-10,x+4*s,75,z-10,'stripped_dark_oak_log')
        b.set(x+4*s,71,z-9,'dark_oak_stairs[facing=north]')
        b.set(x+4*s,76,z-10,'dark_oak_slab')
    b.fill(x-2,76,z-10,x+2,76,z-10,'dark_oak_slab')
    b.set(x,75,z-10,'chiseled_sandstone')
    seat(b,x,71,z-8,2)
    for s in (-1,1):
        b.set(x+2*s,71,z-7,'dark_oak_planks')
        b.set(x+2*s,71,z-9,'dark_oak_planks')
    b.fill(x-2,71,z-5,x+2,71,z+11,'red_carpet')
    # 图114的南明间内有菱形分格。仅表达平面纹理，用途及原材不详。
    for j,r in enumerate((0,2,3,2,0),7):
        b.fill(x-2,71,z+j,x+2,71,z+j,'air')
        for i in range(-r,r+1):
            b.set(x+i,70,z+j,BEAM if abs(i)==r else
                  ('stripped_birch_log[axis=x]' if (i+j)%2 else 'stripped_oak_log[axis=z]'))
    for s in (-1,1):
        b.fill(x+18*s,71,z-10,x+18*s,73,z-4,'bookshelf')
        b.set(x+16*s,71,z+6,'lectern')
        b.set(x+13*s,71,z-7,'decorated_pot')
        b.set(x+12*s,71,z+2,'dark_oak_fence')
        b.set(x+12*s,72,z+2,'lantern')
    for s in (-1,1):
        # 透隔分出寝、坐两处，外侧可以绕到后檐。
        i=x+8*s
        for j in range(-11,-4):
            b.fill(i,71,z+j,i,72,z+j,'dark_oak_planks')
            b.fill(i,73,z+j,i,75,z+j,'dark_oak_fence' if j%3==0 else 'light_blue_stained_glass_pane')
            b.set(i,76,z+j,'stripped_mangrove_log[axis=z]')
        b.fill(x+5*s,71,z+4,x+5*s,71,z+8,'dark_oak_slab[type=top]')
        for j in (4,8):
            b.set(x+5*s,71,z+j,BEAM)
        b.set(x+5*s,72,z+6,'potted_blue_orchid')
    reading_desk(b,x-14,71,z+8,True)
    reading_desk(b,x+16,71,z+5,True)
    # 天花随七间柱网，明间增阔，梁底不作通墙。
    for lo,hi in zip(cols,cols[1:]):
        for j in (-6,6):
            b.fill(x+lo+1,80,z+j-2,x+hi-1,80,z+j+2,'warped_planks')
            b.fill(x+lo+2,80,z+j-1,x+hi-2,80,z+j+1,JADE)
            b.set(x+(lo+hi)//2,80,z+j,'yellow_glazed_terracotta')
    # 第152册第129页，可据御座、寝床、两套藏品。安在两梢是补配。
    # 东梢寝处，床前留三格净地，隔罩只遮床头，屏侧绕到后门。
    b.fill(x+11,71,z-6,x+11,76,z-3,BEAM)
    b.fill(x+11,73,z-5,x+11,75,z-4,'cyan_stained_glass_pane')
    b.fill(x+11,77,z-10,x+17,77,z-3,'dark_oak_slab')
    for i in (11,17):
        b.fill(x+i,71,z-10,x+i,76,z-10,RED)
        b.fill(x+i,71,z-3,x+i,76,z-3,RED)
    b.fill(x+12,71,z-10,x+16,74,z-10,'warped_planks')
    for i in (13,14,15):
        b.set(x+i,71,z-9,'cyan_bed[facing=north,part=head]')
        b.set(x+i,71,z-8,'cyan_bed[facing=north,part=foot]')
    b.fill(x+12,76,z-3,x+16,76,z-3,'light_blue_stained_glass_pane')
    b.fill(x+12,71,z-6,x+16,71,z-5,'blue_carpet')
    # 西梢分置书匣与图匣，不伪造原图、帖文或标牌。两匣前留取阅台。
    # 《重刻淳化阁帖》与《西洋楼铜版图》各一套。前匣开盖转向案面，后匣合拢。
    for j in (-10,-6):
        b.fill(x-17,71,z+j,x-14,71,z+j,BEAM)
        b.fill(x-17,72,z+j,x-14,72,z+j,'dark_oak_slab[type=top]')
        if j==-10:
            b.fill(x-17,73,z+j,x-14,73,z+j,'spruce_slab')
            b.set(x-16,73,z+j,'birch_slab')
            b.set(x-15,73,z+j,'birch_slab')
        else:
            b.fill(x-17,73,z+j,x-14,73,z+j,'cut_copper_slab')
            b.fill(x-17,72,z+j-1,x-14,72,z+j-1,BEAM)
            b.fill(x-17,73,z+j-1,x-14,73,z+j-1,'spruce_trapdoor[open=true,facing=north]')
    b.fill(x-14,71,z-3,x-10,71,z-3,'dark_oak_slab[type=top]')
    for i in (-14,-10):
        b.set(x+i,71,z-3,BEAM)
    b.set(x-11,72,z-3,'light_weighted_pressure_plate')


def mirror_roofs(b,x,z):
    """图111和绢本。中三间硬山，两翼悬山，中央一间起歇山小阁。"""
    # 两翼甩出山头两格，中屋高一层檐口。檐端略上卷，中缝下有天花。
    for i in range(-42,43):
        n=abs(i)
        main=n<=11
        for j in range(-7,8):
            r=abs(j)
            edge=n==11 if main else n==42
            q=(9,8,6,4,3,2,1,0)[r] if main else (8,7,5,4,3,2,1,0)[r]
            q+=int(edge)+max(0,r+n-47)
            y=(79 if main else 78)+q//2
            a,c=x+i,z+j
            border=edge or r in (0,7)
            jade=border if main else not border
            full=JADE if jade else 'cut_sandstone'
            slab='dark_prismarine_slab' if jade else 'cut_sandstone_slab'
            if n in (11,40) and r<=5:
                b.fill(a,77,c,a,y-1,c,WHITE)
                b.set(a,y-1,c,BEAM)
                if r in (0,3):b.set(a,78,c,RED)
            else:
                b.set(a,y-1,c,BEAM if r==7 or edge else full)
            b.set(a,y,c,full if q%2 else slab)
            if r==7 and n in (4,11,17,23,29,35,40,42):
                b.set(a,y-1,c,'warped_planks')
            if n==41 and r<6:
                b.set(a,y-2,c,'dark_oak_log[axis=x]' if r in (0,3,5) else 'dark_oak_slab[type=top]')
    # 上层仅一间。栏窗做成低槛，柱在四隅，避开朝向湖面的视线。
    b.fill(x-3,81,z-3,x+3,82,z+3,'warped_planks')
    b.fill(x-2,82,z-2,x+2,82,z+2,'spruce_planks')
    b.fill(x-2,83,z-2,x+2,85,z+2,'air')
    for i in range(-3,4):
        for j in range(-3,4):
            if max(abs(i),abs(j))!=3:continue
            a,c=x+i,z+j
            b.set(a,83,c,'mangrove_planks')
            b.fill(a,84,c,a,85,c,'spruce_fence' if min(abs(i),abs(j))==2 else GLASS)
            if min(abs(i),abs(j))==3:
                b.fill(a,83,c,a,85,c,RED)
                b.set(a,85,c,'warped_planks')
    # 小阁两山出梢，斜脊由四角上收。比下层黄心绿边再换一重颜色。
    for i in range(-4,5):
        for j in range(-4,5):
            u,v=abs(i),abs(j)
            a,c=x+i,z+j
            # 从低檐上收到一字短脊，端面留红山花。
            q=(5,4,2,1,0)[v] if u<=2 else (1 if u==3 else 0)
            q+=int(u>=3 and v>=3)+int(u==v==4)
            y=86+q//2
            if u==2 and v<2:
                b.fill(a,86,c,a,y-1,c,'red_terracotta')
            elif y>86:
                b.set(a,y-1,c,BEAM if u==v==4 else JADE)
            if max(u,v)==4:
                b.set(a,85,c,'warped_planks' if min(u,v) in (2,4) else 'dark_oak_slab[type=top]')
            hip=u==v and u>=2
            if hip or max(u,v)==4 or (u==2 and v<2):
                b.set(a,y,c,'polished_blackstone' if hip or q%2 else 'polished_blackstone_slab')
            else:
                b.set(a,y,c,JADE if q%2 else 'dark_prismarine_slab')
            if u==v==4:
                b.set(a,y+1,c,'polished_blackstone_slab')
    b.set(x,89,z,'prismarine_wall')
    b.set(x,90,z,GOLD)
    # 梯倚东柱，楼板落脚留出东西两侧。非据原图确定梯位。
    b.fill(x+3,71,z+1,x+3,84,z+1,BEAM)
    b.fill(x+2,71,z+1,x+2,82,z+1,'ladder[facing=west]')
    b.fill(x-2,83,z-2,x-2,83,z+2,'dark_oak_slab[type=top]')
    b.set(x-2,84,z-2,'lantern')


def mirror_wing(b,x,z,s):
    """五开间，槛窗退到外檐柱里三格，前廊两列并行。"""
    axes=(11,17,23,29,35,40)
    b.fill(x+12*s,77,z-5,x+39*s,77,z+5,'spruce_planks')
    # 里外柱列与枋下雀替。外廊沿台口置矮栏，明间前也留栏。
    for j in (-5,2,5):
        b.fill(x+11*s,76,z+j,x+40*s,76,z+j,'dark_oak_log[axis=x]')
        for n in axes:
            a=x+n*s
            b.fill(a,71,z+j,a,76,z+j,RED)
            b.set(a,71,z+j,'polished_diorite')
            b.set(a,76,z+j,'warped_planks')
            if j==-5:
                b.fill(a,77,z-5,a,77,z+5,'dark_oak_log[axis=z]')
            if abs(j)==5:
                b.set(a,76,z+j+(1 if j>0 else -1),'cut_sandstone')
                for di in (-1,1):
                    if 11<n+di<40:
                        facing='west' if di*s>0 else 'east'
                        b.set(a+di*s,75,z+j,'dark_prismarine_stairs[facing='+facing+',half=top]')
    for k,(lo,hi) in enumerate(zip(axes,axes[1:])):
        mid=(lo+hi)//2
        for n in range(lo+1,hi):
            a=x+s*n
            # 绢本三十二景所见南廊朱扶手、青格，保持两格进深的走道。
            b.set(a,71,z+5,'warped_fence')
            b.set(a,72,z+5,'mangrove_trapdoor[half=bottom]')
            # 檐下通长青枋，每间中心取绢本枋心的一点暖色。
            b.set(a,76,z+6,'cut_sandstone_slab[type=top]' if n==mid else 'warped_slab[type=top]')
            for j in (2,-5):
                c=z+j
                if k==2 and j==2 and abs(n-mid)<2:
                    b.fill(a,71,c,a,74,c,'air')
                    b.set(a,75,c,'dark_oak_fence')
                    continue
                door=k==2 and j==2
                if j==2 and not door:
                    # 图111翼屋两扇一组，上部细格比下扇密。窗下青砖，隔扇两旁留朱梃。
                    b.set(a,71,c,STONE)
                    if n==mid:
                        b.fill(a,72,c,a,75,c,RED)
                    else:
                        b.fill(a,72,c,a,73,c,GLASS)
                        b.set(a,74,c,'mangrove_trapdoor[half=bottom]')
                        b.set(a,74,c-1,'mangrove_trapdoor[open=true,facing=north]')
                        b.set(a,75,c,FENCE)
                        b.set(a,72,c-1,'mangrove_trapdoor[half=bottom]')
                    continue
                b.set(a,71,c,BEAM if door else 'stripped_mangrove_log[axis=x]')
                b.set(a,72,c,'chiseled_sandstone' if door else 'dark_oak_log[axis=x]')
                b.fill(a,73,c,a,74,c,RED if n==mid and hi-lo==6 else GLASS)
                b.set(a,75,c,'dark_oak_fence')
            if n==mid and k!=2:
                b.set(a,76,z+2,JADE)
                b.set(a,76,z+5,'oxidized_cut_copper')
            if k==2 and abs(n-mid)==2:
                b.fill(a,71,z+1,a,72,z+1,BEAM)
                b.fill(a,73,z+1,a,75,z+1,'dark_oak_fence')
    # 悬山端墙下留小框，靠山的旧书格从窗前移至北侧。
    a=x+40*s
    b.fill(a,71,z-4,a,76,z+4,WHITE)
    b.fill(a,71,z-4,a,72,z+1,STONE)
    b.fill(a,73,z-2,a,75,z,BEAM)
    b.set(a,74,z-1,GLASS)
    b.fill(a,71,z+2,a,76,z+2,RED)
    b.fill(a,71,z+3,a,75,z+4,'air')
    b.fill(a,71,z+3,a,71,z+4,'dark_oak_fence')
    # 转角侧门仍接原东西配房。两端短廊檐口在翼顶下收住。
    u=x+(32 if s>0 else -35)
    b.fill(u,69,z-8,u+1,69,z-6,STONE)
    b.fill(u,70,z-8,u+1,70,z-6,EDGE)
    b.fill(u,71,z-9,u+1,74,z-5,'air')
    for a in (u-1,u+2):
        b.fill(a,71,z-5,a,75,z-5,RED)
        b.fill(a,71,z-9,a,75,z-9,RED)
    b.fill(u-1,75,z-9,u+2,75,z-5,'dark_oak_log[axis=z]')
    b.fill(u-1,76,z-8,u+2,76,z-6,JADE)
    # 既有坐具和案格退在北窗下。两扇开口至明间、中间至配房都留净空。
    seat(b,x+18*s,71,z-3,2)
    for n in (16,20):
        for j in (-4,-2):
            b.set(x+n*s,71,z+j,'dark_oak_planks')
    reading_desk(b,x+26*s,71,z-3)
    b.fill(x+37*s,71,z-4,x+38*s,74,z-4,'bookshelf')
    for i in (14,26,37):
        b.set(x+i*s,76,z-1,LAMP)


def mirror_gate(b,x,z):
    """镜中阁。以图111三米尺校正门面，前接南阶、北侧下庭。"""
    # 正中三间宽 22 格、左右各 29 格。原基宽和两翼接楼位置不动。
    b.fill(x-41,69,z-6,x+41,69,z+6,STONE)
    b.fill(x-41,70,z-6,x+41,70,z+6,EDGE)
    b.fill(x-39,70,z-4,x+39,70,z+4,'spruce_planks')
    b.fill(x-40,71,z-5,x+40,76,z+5,'air')
    for j in (-7,6,7):
        b.fill(x-4,69,z+j,x+4,69,z+j,EDGE)
    for j in (-8,-7):
        b.fill(x-3,77+j,z+j,x+3,77+j,z+j,'stone_brick_stairs[facing=south]')
    b.fill(x-10,78,z-5,x+10,78,z+5,'spruce_planks')
    for j in (-5,5):
        b.fill(x-11,77,z+j,x+11,77,z+j,'dark_oak_log[axis=x]')
        for i in (-11,-4,4,11):
            b.fill(x+i,71,z+j,x+i,77,z+j,RED)
            b.set(x+i,71,z+j,'polished_diorite')
            b.set(x+i,77,z+j,'warped_planks')
            b.fill(x+i,78,z-5,x+i,78,z+5,'dark_oak_log[axis=z]')
            for k in (-1,1):
                if abs(i+k)<11:
                    facing='west' if k>0 else 'east'
                    b.set(x+i+k,76,z+j,'dark_prismarine_stairs[half=top,facing='+facing+']')
        for k in range(-9,10):
            if abs(k)==4:continue
            b.set(x+k,78,z+j+(1 if j>0 else -1),'warped_planks' if k%3 else 'cut_sandstone')
    for s in (-1,1):
        mirror_wing(b,x,z,s)
        a=x+11*s
        # 山墙厚边，原位侧门改在两山中线。
        b.fill(a,71,z-5,a,77,z+5,WHITE)
        b.fill(a,71,z-5,a,72,z+5,STONE)
        b.fill(a,71,z-1,a,75,z+1,'air')
        b.fill(a,76,z-2,a,76,z+2,'dark_oak_log[axis=z]')
        for j in (-2,2):
            b.fill(a,71,z+j,a,75,z+j,RED)
        # 侧间白粉板壁收在檐后，门额下两扇退向门内。明间正对南阶。
        for i in range(4,11):
            a=x+i*s
            if i!=4:
                b.set(a,71,z+5,'warped_fence')
                b.set(a,72,z+5,'mangrove_trapdoor[half=bottom]')
            b.fill(a,71,z+2,a,76,z+2,BEAM)
            if i in (5,6,8,9):
                b.fill(a,72,z+2,a,75,z+2,WHITE)
            elif i==7:
                b.fill(a,72,z+2,a,75,z+2,RED)
            b.set(a,71,z-5,'dark_oak_fence' if i!=4 else 'polished_diorite')
        a=x+3*s
        b.fill(a,71,z+2,a,76,z+4,'mangrove_planks')
        for j in (2,4):
            for h in (72,74,76):
                b.set(a,h,z+j,'cut_copper')
        b.fill(x+4*s,77,z-4,x+4*s,77,z+4,'dark_oak_log[axis=z]')
        b.set(x+s*6,77,z+4,LAMP)
        b.fill(x+6*s,71,z-4,x+9*s,71,z-4,'dark_oak_slab[type=top]')
        b.fill(x+6*s,72,z-4,x+9*s,72,z-4,'dark_oak_trapdoor[open=true,facing=south]')
    mirror_roofs(b,x,z)
    tablet(b,x,77,z+5,'鏡中閣')


def upper_walk(b,x,z,spans, *, west):
    """廊楼上层，栏柱按开间落位，西廊往露台出入，东廊朝畅襟楼开口。"""
    start,end=spans[0],spans[-1]
    for j in range(start,end+1):
        for i in range(-3,4):
            h=3-abs(i)
            if abs(i)<3:
                b.set(x+i,78,z+j,'dark_oak_log[axis=z]' if abs(i)==2 else BEAM)
                b.set(x+i,79,z+j,'smooth_quartz' if west else 'spruce_planks')
                b.fill(x+i,80,z+j,x+i,84,z+j,'air')
            b.set(x+i,85,z+j,'warped_planks' if abs(i)>1 else BEAM)
            if h>=2:
                b.set(x+i,86,z+j,JADE)
            b.set(x+i,86+h//2,z+j,('cut_sandstone_slab' if i==0 else
                  'dark_prismarine_slab' if h%2==0 else JADE))
        for s in (-1,1):
            a=x+s*2
            if j in spans:
                b.fill(a,80,z+j,a,84,z+j,RED)
                b.set(a,80,z+j,'polished_diorite')
                b.set(a,84,z+j,'warped_planks')
                b.fill(x-1,84,z+j,x+1,84,z+j,BEAM)
            elif not (west and s>0 and (j<start+4 or -12<j<-8 or end-5<j<end)):
                b.set(a,80,z+j,'mangrove_fence')
    for j in ((end,) if west else (start,)):
        b.fill(x-1,80,z+j,x+1,80,z+j,'mangrove_fence')


def west_tower(b,x,z):
    """《样》一第55、56页。西北角三间方亭楼与沿平台的八间游廊楼。"""
    hall(b,x-34,69,z-35,13,11,3,2,'xie','blue','study','s',h=9,overhang=2,interior=False)
    # 图109西边齐直。西北方亭改楼时并改八间游廊楼，北两跨下层
    # 与上层同线承梁，不在楼板下另起瓦脊。南端偏门随西台墙面收口。
    spans=(-28,-24,-19,-15,-10,-6,-1,3,8)
    b.fill(x-40,69,z-28,x-36,69,z-18,STONE)
    b.fill(x-35,69,z-28,x-35,69,z-27,EDGE)
    b.fill(x-39,70,z-28,x-37,70,z-28,'stone_brick_stairs[facing=north]')
    b.fill(x-39,70,z-19,x-37,70,z-19,'stone_brick_stairs[facing=south]')
    for i in (-40,-36):
        b.fill(x+i,68,z-28,x+i,69,z-28,EDGE)
        b.fill(x+i,77,z-28,x+i,77,z-18,'dark_oak_log[axis=z]')
        for j in spans[:3]:
            b.set(x+i,70,z+j,'polished_diorite')
            b.fill(x+i,71,z+j,x+i,75,z+j,RED)
            b.set(x+i,76,z+j,'stripped_warped_stem')
            k=1 if i==-40 else -1
            b.set(x+i+k,76,z+j,'spruce_stairs[half=top,facing='+('west' if k==1 else 'east')+']')
        b.fill(x+i,71,z-17,x+i,75,z-17,RED)
    for j in spans[:3]:
        b.fill(x-39,77,z+j,x-37,77,z+j,'dark_oak_log[axis=x]')
    b.fill(x-39,71,z-17,x-37,74,z-17,'air')
    b.fill(x-35,71,z-17,x-33,75,z-17,WHITE)
    b.fill(x-39,75,z-17,x-37,75,z-17,BEAM)
    # 旧灯垂在第二跨。开扇收在两侧，留中三格连贯上下踏跺。
    b.fill(x-37,74,z-23,x-37,77,z-23,'chain')
    b.set(x-37,73,z-23,LAMP)
    for i,face in ((-40,'east'),(-36,'west')):
        b.fill(x+i,71,z-18,x+i,74,z-18,'dark_oak_trapdoor[open=true,facing='+face+']')
    b.fill(x-40,78,z-30,x-32,79,z-27,BEAM)
    b.fill(x-40,79,z-30,x-32,79,z-27,'smooth_quartz')
    b.fill(x-40,80,z-30,x-32,84,z-27,'air')
    for j in (-30,-29):
        b.fill(x-40,80,z+j,x-40,84,z+j,RED)
    b.fill(x-32,80,z-30,x-32,80,z-27,FENCE)
    b.fill(x-35,80,z-27,x-32,80,z-27,FENCE)
    b.fill(x-35,80,z-31,x-33,83,z-28,'air')
    upper_walk(b,x-38,z,spans,west=True)
    # 上层北口仅在有承板处转入楼门，仍可在南面两段出露台。
    b.fill(x-36,80,z-27,x-36,80,z-25,'mangrove_fence')
    # 楼上明间门扇在南檐向两旁收，旁扇下实上透是推拟。保留楼下东西穿行的檐道。
    for i,face in ((-36,'east'),(-32,'west')):
        for h in range(80,85):
            mat='mangrove' if h in (82,83) else 'dark_oak'
            b.set(x+i,h,z-31,mat+'_trapdoor[open=true,facing='+face+']')
    # 西北楼内是折梯，西台南是直梯。护其三边，留朝南的折梯出口。
    for i in (-31,-29):
        b.fill(x+i,80,z-38,x+i,80,z-35,FENCE)
    b.set(x-30,80,z-38,FENCE)
    # 依《相风》及雍正年间装设铜风旗的记录。改楼后仍置西北顶上属推定。
    a,c=x-34,z-35
    top=max(h for h in range(88,106) if b.get(a,h,c) not in (None,'air'))
    b.fill(a,top+1,c,a,top+4,c,'lightning_rod')
    h=top+4
    b.fill(a-2,h,c,a+2,h,c,'waxed_cut_copper_slab')
    b.set(a+2,h+1,c,GOLD)
    b.set(a-2,h+1,c,'waxed_cut_copper_stairs[facing=east]')
    for s in (-1,1):
        b.fill(a-1,h,c+s,a,h,c+s,'waxed_cut_copper_slab')
        b.set(a-1,h,c+2*s,'waxed_cut_copper_stairs[facing=east]')
    # 第5号图109及所引园记取东畅襟楼、西神州三岛。西楼不复制书墙、
    # 讲案，保留原上下灯位，以临桥窗下矮沿示意，不猜宗教供奉与匾文。
    for h in (71,80):
        b.set(a-2,h+6,c,LAMP)
        b.fill(a-5,h,c-2,a-5,h,c+2,'dark_oak_slab[type=top]')
        for k in (-3,3):
            b.set(a-5,h,c+k,'spruce_stairs[facing='+('north' if k<0 else 'south')+']')
        for k in (-1,1):
            b.set(a-6,h,c+k,'polished_diorite')
            b.set(a-6,h+5,c+k,'dark_oak_fence')
        b.fill(a-6,h+6,c-2,a-6,h+6,c+2,'stripped_warped_stem[axis=z]')
    # 上廊翼枋。八跨照旧，端柱间让开方亭楼和露台两个穿口。
    for j in spans:
        for k in (-1,1):
            b.set(x-38+k*2,84,z+j,'stripped_warped_stem')
            b.set(x-38+k,84,z+j,'dark_oak_log[axis=x]')
            b.set(x-38+k,83,z+j,'spruce_stairs[half=top,facing='+('east' if k>0 else 'west')+']')
            if j not in (-28,8):
                b.set(x-38+3*k,85,z+j,'stripped_spruce_log[axis=x]')
    # 平台围栏据早画取朱横木、浅望柱。台面已并入楼廊的部分服从晚图。
    for i in range(-40,-27):
        for j in range(-17,26):
            if i not in (-40,-28) and j not in (-17,25):continue
            if b.get(x+i,80,z+j)==RED and b.get(x+i,81,z+j)=='smooth_sandstone_slab':
                b.set(x+i,80,z+j,'polished_diorite')
                b.set(x+i,81,z+j,'quartz_slab')
    # 西台木梯出口原在两格宽的露空面之下。东、西、南三边补栏，向北出。
    for i in (-39,-36):
        b.fill(x+i,80,z+11,x+i,80,z+15,FENCE)
        for j in (11,15):
            b.set(x+i,80,z+j,RED)
            b.set(x+i,81,z+j,'polished_diorite_slab')
    b.fill(x-38,80,z+15,x-37,80,z+15,FENCE)


def west_gallery170(b,x,z):
    """蓬岛西列。原三间方亭楼、八间游廊楼与西台共用一套楼面。
    0/55、56 及 6/246 定分期。接梁、门枋、举架与直梯收口为推拟。
    """
    cross='dark_oak_log[axis=x]'
    along='dark_oak_log[axis=z]'
    # 北折角在方亭南檐下。原下檐瓦带穿入上层承板，改柱顶通枋，
    # 外露的两端留瓦。两侧挂灯仍在枋下，通道不落新柱。
    b.fill(x-40,77,z-30,x-32,77,z-30,cross)
    for i in (-40,-36,-32):
        b.fill(x+i,78,z-30,x+i,78,z-29,along)
    b.fill(x-35,77,z-28,x-32,77,z-28,cross)
    b.fill(x-32,77,z-29,x-32,77,z-29,along)
    # 北两跨过南偏门入西台。门上枋端落回原柱，净口三宽四高。
    b.set(x-36,76,z-17,RED)
    b.fill(x-40,77,z-17,x-36,77,z-17,cross)
    b.fill(x-39,75,z-17,x-37,75,z-17,'stripped_warped_stem[axis=x]')
    # 上廊的柱距与下层窗柱不同。依下层柱位作横梁承上层纵木，
    # 不在室中另立柱。原四盏灯居中，随梁底下降一格。
    for j in (-11,-5,1,7):
        b.fill(x-39,77,z+j,x-29,77,z+j,cross)
        b.set(x-34,76,z+j,LAMP)
        for i,side in ((-39,'west'),(-29,'east')):
            b.set(x+i,76,z+j,'spruce_stairs[half=top,facing='+side+']')
    # 西台下层既有两侧开口相对，均为三格。向院承原五宽下踏，
    # 临岸全收在旧石脚上。东额、门槛、岸外石带不动，踏法为推拟。
    for j in (3,4,5):
        b.set(x-27,70,z+j,'stone_brick_stairs[facing=west]')
        b.set(x-41,70,z+j,'stone_brick_stairs[facing=east]')
        b.set(x-42,69,z+j,'stone_brick_stairs[facing=east]')
    # 平台直梯露口只枕南面横栏，下留三格净高。两侧顺梯口至旧横梁。
    for i in (-39,-36):
        b.fill(x+i,78,z+9,x+i,78,z+15,along)
    b.fill(x-38,79,z+15,x-37,79,z+15,cross)


def changjin_cloud(b,x,z):
    """南游廊。东上四蹬，北折，西返五蹬。两层通道交叠于西端。"""
    # 镜中阁东翼的小门通到两山间，原有两列平道保留。在山墙外起踏。
    b.fill(x+31,69,z+26,x+40,69,z+28,STONE)
    b.fill(x+31,70,z+26,x+40,70,z+28,EDGE)
    b.fill(x+31,71,z+21,x+38,78,z+27,'air')
    b.fill(x+39,75,z+23,x+39,78,z+24,'air')
    b.fill(x+40,73,z+21,x+40,78,z+21,RED)
    b.fill(x+40,73,z+22,x+40,74,z+24,WHITE)
    b.fill(x+40,75,z+22,x+40,77,z+24,GLASS)
    b.fill(x+40,78,z+22,x+40,78,z+24,'warped_planks')
    b.fill(x+39,71,z+26,x+39,77,z+27,'air')
    b.fill(x+39,71,z+21,x+39,74,z+22,STONE)
    b.fill(x+31,79,z+21,x+39,79,z+24,'spruce_planks')
    # 实山不再在楼上的南墙开窗。腰下东端仅留转台的口。
    b.fill(x+30,71,z+25,x+39,86,z+25,'stone_bricks')
    for i in (31,34):
        b.fill(x+i,71,z+25,x+i,75,z+25,RED)
    b.fill(x+32,71,z+25,x+33,74,z+25,'air')
    b.fill(x+38,75,z+25,x+39,78,z+25,'air')
    for h in (78,87):
        b.fill(x+27,h,z+25,x+39,h,z+25,'dark_oak_log[axis=x]')
    b.fill(x+38,78,z+25,x+39,78,z+25,BEAM)
    # 上廊登楼，下廊经尽间到石蹬，南口仍接镜中阁通道。
    b.fill(x+30,71,z+23,x+30,74,z+24,'air')
    b.fill(x+30,75,z+23,x+30,75,z+24,'dark_oak_log[axis=z]')
    b.fill(x+30,71,z+22,x+30,75,z+22,RED)
    # 抱厦在单层连房上挑，东端倚石，南侧收于翼屋的檐下。
    for i in range(31,41):
        b.fill(x+i,78,z+26,x+i,78,z+28,'dark_oak_log[axis=z]')
        b.set(x+i,79,z+26,JADE)
        b.set(x+i,79,z+27,'dark_prismarine_slab')
    for i in (31,40):
        b.fill(x+i,71,z+25,x+i,77,z+28,WHITE)
        b.fill(x+i,71,z+25,x+i,71,z+28,STONE)
    # 侧窗照转台。内壁收窄处石笋沿界挑出。材料和洞眼据意，踏面连续。
    for j in (25,26,27):
        b.fill(x+40,75,z+j,x+40,76,z+j,GLASS)
        b.set(x+40,77,z+j,'mangrove_fence')
    b.fill(x+34,71,z+28,x+39,77,z+28,WHITE)
    for i in (34,37,40):
        b.fill(x+i,71,z+28,x+i,77,z+28,RED)
    for j in (22,25):
        b.fill(x+40,71,z+j,x+40,77,z+j,RED)
    for j in range(23,28):
        b.set(x+40,74,z+j,'mangrove_planks')
    for i,t in ((34,74),(35,73),(36,76),(37,75)):
        b.fill(x+i,71,z+25,x+i,t,z+25,'andesite' if i%2 else 'tuff')
        b.set(x+i,t+1,z+25,'andesite_slab')
    for i,t in ((35,73),(36,75),(38,76),(39,75)):
        b.fill(x+i,71,z+28,x+i,t,z+28,'tuff' if i%2 else 'andesite')
        b.set(x+i,t+1,z+28,'andesite_slab')
    b.fill(x+32,79,z+22,x+39,79,z+22,'dark_oak_log[axis=x]')
    b.fill(x+33,79,z+23,x+39,79,z+24,'air')
    for j in (26,27):
        for n in range(4):
            a=x+34+n
            if n:
                b.fill(a,71,z+j,a,70+n,z+j,'tuff' if (n+j)%2 else 'andesite')
            b.set(a,71+n,z+j,'andesite_stairs[facing=east]')
    for j in range(23,28):
        for i in (38,39):
            if j!=25:b.fill(x+i,71,z+j,x+i,73,z+j,'andesite' if (i+j)%3 else 'tuff')
            b.set(x+i,74,z+j,'polished_andesite' if j%2 else 'andesite')
    for j in (23,24):
        for n in range(5):
            a=x+37-n
            if n<3:
                b.fill(a,71,z+j,a,74+n,z+j,'andesite' if (j+n)%2 else 'tuff')
            else:
                b.fill(a,73+n,z+j,a,74+n,z+j,'andesite')
            b.set(a,75+n,z+j,'andesite_stairs[facing=west]')
    for i,h in ((38,75),(37,76),(36,77),(35,78),(34,79)):
        b.fill(x+i,71,z+22,x+i,h,z+22,'tuff' if i%2 else 'andesite')
        b.set(x+i,h+1,z+22,'andesite_slab')
    for i,h in ((34,72),(35,74),(36,73),(37,72)):
        b.fill(x+i,71,z+21,x+i,h,z+21,'andesite' if i%2 else 'tuff')
        b.set(x+i,h+1,z+21,'andesite_slab')
    for i,j,y in ((35,21,72),(35,22,72),(35,22,75),(37,22,73),(37,23,73),
                  (38,23,72),(39,23,72),(38,22,72),(35,23,72)):
        b.set(x+i,y,z+j,'air')
    # 接上层围栏，西端净宽二格，栏下不垂木梁。
    b.fill(x+33,80,z+22,x+39,80,z+22,FENCE)
    b.fill(x+39,80,z+22,x+39,80,z+24,FENCE)
    b.set(x+37,80,z+22,RED)
    b.fill(x+37,81,z+22,x+37,86,z+22,RED)
    b.set(x+31,80,z+22,'lantern')
    b.set(x+35,77,z+26,LAMP)
    b.fill(x+34,85,z+23,x+34,85,z+25,'dark_oak_log[axis=z]')
    b.fill(x+34,86,z+23,x+34,86,z+24,'dark_oak_stairs[facing=south,half=top]')
    b.set(x+34,84,z+23,LAMP)
    # 南廊入口旁倚石，不占由庭中望明间的空地。
    for i,j,h in ((28,26,3),(29,26,4),(30,26,2),(30,27,4),(28,27,2)):
        b.fill(x+i,69,z+j,x+i,69+h,z+j,'andesite' if j==26 else 'tuff')
    b.set(x+29,71,z+26,'air')
    b.set(x+30,72,z+26,'cobblestone_slab')
    b.set(x+29,74,z+26,'andesite_slab')


def east_skywell(b,x,z):
    """图109及样1203所示楼间留空。游廊楼顺院一面，东以短墙收束。"""
    # 东偏殿名仍存疑。北屋保留原中门。西半入廊，门槛与南楼同高。
    hall(b,x+33,69,z-31,21,13,3,1,'juan','green','palace','w',h=9)
    spans=(-20,-15,-10,-5)
    for j in range(-20,-5):
        a=z+j
        b.fill(x+25,69,a,x+29,69,a,STONE)
        b.fill(x+25,70,a,x+29,70,a,EDGE)
        b.fill(x+26,70,a,x+28,70,a,'spruce_planks')
        for i in (25,29):
            b.fill(x+i,77,a,x+i,78,a,'dark_oak_log[axis=z]')
            if j in spans:
                b.fill(x+i,71,a,x+i,76,a,RED)
                b.set(x+i,71,a,'polished_diorite')
            elif not (i==29 and j in (-19,-18,-17)):
                b.set(x+i,71,a,FENCE)
        if j in spans:
            b.fill(x+26,77,a,x+28,77,a,'dark_oak_log[axis=x]')
            b.set(x+27,76,a,LAMP)
    upper_walk(b,x+27,z,spans,west=False)
    # 廊楼横枋下两侧作短雀替，留中道。位置随本区三跨柱网，形制借木作定例。
    for j in spans:
        for i,side in ((26,'west'),(28,'east')):
            b.set(x+i,83,z+j,'spruce_stairs[facing='+side+',half=top]')
    # 殿南山墙开夹道，东侧可转出天井。南山下原书架靠端间退让。
    b.fill(x+26,69,z-21,x+28,69,z-20,STONE)
    b.fill(x+26,70,z-21,x+28,70,z-20,EDGE)
    b.fill(x+26,71,z-21,x+28,75,z-20,'air')
    b.fill(x+29,70,z-19,x+29,70,z-17,EDGE)
    b.fill(x+30,70,z-19,x+30,70,z-17,'stone_brick_stairs[facing=west]')
    b.fill(x+31,69,z-19,x+31,69,z-17,'stone_brick_stairs[facing=west]')
    b.fill(x+30,69,z-19,x+30,69,z-17,STONE)
    for i in (25,29):
        b.fill(x+i,71,z-5,x+i,78,z-5,RED)
        b.set(x+i,71,z-5,EDGE)
    for h in (71,80):
        b.fill(x+26,h,z-6,x+28,h+4,z-5,'air')
        b.fill(x+25,h+5,z-5,x+29,h+5,z-5,'dark_oak_log[axis=x]')
    # 挡墙在早图中远低于二层，可由上廊越墙望湖。仅取墙基界线和封闭关系。
    for j in range(-20,-5):
        b.fill(x+39,69,z+j,x+39,70,z+j,STONE)
        b.fill(x+39,71,z+j,x+39,72,z+j,WHITE)
        b.set(x+39,73,z+j,'stone_brick_slab')
        if j in (-20,-6):b.fill(x+39,70,z+j,x+39,73,z+j,EDGE)
        b.set(x+38,68,z+j,EDGE)
    for j in (-19,-7):
        b.fill(x+30,68,z+j,x+38,68,z+j,EDGE)
    # 楼北山下的便门。庭内不臆添池、树或第二座殿。
    b.fill(x+32,69,z-7,x+34,69,z-7,'stone_brick_stairs[facing=south]')
    b.fill(x+32,70,z-6,x+34,70,z-6,'stone_brick_stairs[facing=south]')
    b.fill(x+32,71,z-5,x+34,74,z-5,'air')
    b.fill(x+31,75,z-5,x+35,75,z-5,BEAM)
    for i in (31,35):
        b.fill(x+i,71,z-5,x+i,74,z-5,RED)


def east_study(b,x,z):
    """畅襟楼。正殿东前，五间。朝院出挑栏，背面上下两排槛窗。"""
    # 图109，东楼约占整列的四成，向北留一方露天。东院楼柱不顺正殿轴。
    hall(b,x+33,69,z+10,31,13,5,2,'juan','green','study','w',h=9,interior=False)
    axes=(-5,1,6,14,19,25)
    east_skywell(b,x,z)
    # 西向挑廊。靠庭一侧托挑木，白柱间朱扶手，端部不另设通往南楼的空中桥。
    b.fill(x+23,79,z-5,x+26,79,z+25,'spruce_planks')
    b.fill(x+23,79,z-5,x+23,79,z+25,'smooth_quartz')
    b.fill(x+23,80,z-5,x+23,80,z+25,FENCE)
    for j in (-5,25):
        b.fill(x+23,80,z+j,x+25,80,z+j,FENCE)
    for j in axes:
        b.fill(x+23,78,z+j,x+27,78,z+j,'dark_oak_log[axis=x]')
        if j not in (6,14):
            b.set(x+23,80,z+j,'smooth_quartz')
            b.set(x+23,81,z+j,'diorite_wall')
        for i in (27,30,39):
            if i==27 and j==-5:continue
            for f in (71,80):
                b.fill(x+i,f,z+j,x+i,f+6,z+j,RED)
                b.set(x+i,f,z+j,'polished_diorite')
                b.set(x+i,f+6,z+j,'warped_planks')
    for j in (1,6,14,19):
        b.fill(x+24,86,z+j,x+26,86,z+j,'dark_oak_log[axis=x]')
        b.set(x+24,85,z+j,'warped_planks')
        b.set(x+24,84,z+j,LAMP)
        b.fill(x+25,80,z+j-1,x+25,80,z+j+1,'dark_oak_slab')
    for j in (-4,24):
        b.fill(x+23,69,z+j,x+23,78,z+j,RED)
        b.set(x+23,69,z+j,'polished_diorite')
        b.set(x+23,78,z+j,'warped_planks')
    # 下层留出东门。上层朱板与青栏另排，朝庭明间上下打通。
    for lo,hi in zip(axes,axes[1:]):
        for j in range(lo+1,hi):
            b.set(x+39,71,z+j,'mangrove_planks')
            b.fill(x+39,72,z+j,x+39,75,z+j,GLASS)
            if j==(lo+hi)//2 and hi-lo>=6:
                b.fill(x+39,72,z+j,x+39,75,z+j,RED)
            b.set(x+39,76,z+j,'mangrove_trapdoor[open=true,facing=east]')
            b.set(x+39,77,z+j,'warped_planks')
            if 9<=j<=11:
                b.fill(x+39,71,z+j,x+39,74,z+j,'air')
            else:
                b.set(x+40,71,z+j,'warped_fence')
                b.set(x+40,72,z+j,'mangrove_trapdoor[half=bottom]')
            b.set(x+40,79,z+j,'smooth_quartz')
            if lo==6:
                b.fill(x+30,71,z+j,x+30,75,z+j,'air')
                b.fill(x+30,80,z+j,x+30,84,z+j,'air')
                b.set(x+30,76,z+j,'mangrove_fence')
                b.set(x+30,85,z+j,'mangrove_fence')
    for j in axes:
        for h in (71,80):
            b.fill(x+40,h,z+j,x+40,h+1,z+j,RED)
        b.set(x+40,79,z+j,'chiseled_sandstone')
        b.set(x+40,78,z+j,'warped_stairs[facing=west,half=top]')
    b.fill(x+40,78,z+7,x+40,78,z+13,'warped_planks')
    b.fill(x+26,80,z-4,x+26,80,z+24,'air')
    b.fill(x+27,85,z+7,x+27,85,z+13,'dark_oak_log[axis=z]')
    tablet(b,x+27,85,z+10,'暢襟樓','west')
    for lo,hi in ((-3,2),(15,18)):
        b.fill(x+35,71,z+lo,x+35,74,z+hi,'bookshelf')
    for f in (71,80):
        b.fill(x+33,f,z+4,x+33,f,z+10,'cyan_carpet')
        for j in (1,14,19):
            b.set(x+32,f+6,z+j,LAMP)
    # 底层御座略偏北，门前仍留横过书楼至东岸的走道。案位取能回望松庭和湖岸处。
    b.fill(x+36,71,z+5,x+36,75,z+9,BEAM)
    b.fill(x+36,72,z+6,x+36,74,z+8,'yellow_terracotta')
    b.set(x+36,73,z+7,'yellow_glazed_terracotta')
    b.fill(x+34,71,z+5,x+35,71,z+9,'dark_oak_slab[type=top]')
    b.fill(x+34,72,z+5,x+35,72,z+9,'red_carpet')
    b.fill(x+33,71,z+4,x+33,71,z+10,'red_carpet')
    for j in (5,9):
        b.set(x+35,72,z+j,'dark_oak_trapdoor[facing=east,open=true]')
    reading_desk(b,x+32,71,z-1,True)
    reading_desk(b,x+37,80,z+8,True)
    changjin_cloud(b,x,z)
    changjin_upper(b,x,z,axes)

def changjin_upper(b,x,z,axes):
    """畅襟楼书楼。五间沿图109。绢画只参朱裙、格窗、青栏与北端灰面的相对顺序。"""
    # 通用二层腰檐的外木枋会挡住白沿。收至栏板正下，保留承托。
    b.fill(x+41,79,z+axes[0],x+41,79,z+axes[-1],'air')
    for lo,hi in zip(axes,axes[1:]):
        for j in range(lo+1,hi):
            a=z+j
            # 北侧不画亮格的部分按一间合扇表现。南梢石磴的贴窗栏不撤。
            if j<22:b.set(x+39,80,a,'mangrove_planks')
            if lo==-5:
                b.fill(x+39,81,a,x+39,84,a,'smooth_stone')
            elif lo==6 and 9<=j<=11:
                b.fill(x+39,81,a,x+39,83,a,'air')
                b.set(x+39,84,a,'dark_oak_log[axis=z]')
            else:
                b.set(x+39,81,a,'stripped_acacia_log[axis=z]')
                if lo==6 and j in (8,12):
                    b.fill(x+39,82,a,x+39,83,a,'mangrove_trapdoor[open=true,facing=east]')
                elif hi-lo==6 and j==lo+3:
                    b.fill(x+39,82,a,x+39,83,a,RED)
                else:
                    b.fill(x+39,82,a,x+39,83,a,GLASS)
                b.set(x+39,84,a,'mangrove_fence')
            b.set(x+39,85,a,'mangrove_log[axis=z]')
            b.set(x+39,86,a,'warped_planks')
            b.set(x+40,80,a,'stripped_warped_stem[axis=x]' if j==(lo+hi)//2 else 'warped_planks')
            b.set(x+40,81,a,'mangrove_trapdoor[half=bottom]')
            # 朝庭的明间仍是敞口，两翼留低槛。透过廊柱看松畦和西台。
            if lo!=6:
                b.set(x+30,80,a,'mangrove_planks')
                b.fill(x+30,81,a,x+30,83,a,GLASS)
                if hi-lo==6 and j==lo+3:b.fill(x+30,81,a,x+30,83,a,RED)
                b.set(x+30,84,a,'mangrove_fence')
                b.set(x+30,85,a,'dark_oak_log[axis=z]')
    # 书格按木作定例借取背板、下柜和抽屉。沿前稿两处陈设，避开北次间柱轴和梯口。
    for lo,hi in ((-4,0),(15,18)):
        b.fill(x+36,80,z+lo,x+36,83,z+hi,'spruce_planks')
        b.fill(x+35,82,z+lo,x+35,83,z+hi,'bookshelf')
        b.fill(x+35,81,z+lo,x+35,81,z+hi,'stripped_spruce_log[axis=x]')
        b.fill(x+35,80,z+lo,x+35,80,z+hi,'dark_oak_trapdoor[open=true,facing=east]')
        b.fill(x+35,84,z+lo,x+36,84,z+hi,'dark_oak_slab')
        for j in (lo,hi):
            b.fill(x+35,80,z+j,x+35,83,z+j,'stripped_dark_oak_log')


def pantry_crosshouse(b,x,z):
    """样1203与图109。东西横列三间，山面贴东界，南有小院，西端与值房间留道。"""
    roll(b,x+7,z-4,70,9,3,3,[],through=False,tall=7)
    b.fill(x+5,69,z+1,x+9,69,z+1,'stone_brick_stairs[facing=north]')
    tx='stripped_spruce_log[axis=x]'
    tz='stripped_spruce_log[axis=z]'
    # 绢本东山为花形开窗，水粉及石印作圆。院墙在山面折收，墙帽不压窗眼。
    # 保留两端墙头，窗下薄石带接回院墙脚。
    for j in range(-7,0):
        c=z+j
        b.set(x+17,69,c,'polished_andesite')
        b.set(x+17,70,c,'smooth_sandstone' if j%2 else 'polished_diorite')
        b.set(x+17,71,c,'quartz_slab')
        b.fill(x+17,72,c,x+17,73,c,'air')
        if j in (-7,-1):continue
        b.fill(x+16,70,c,x+16,75,c,WHITE)
        b.set(x+16,70,c,STONE)
        b.set(x+16,71,c,'cut_sandstone')
        if abs(j+4)<=1:
            for h in range(72,75):
                if abs(j+4)+abs(h-73)<=1:
                    b.set(x+16,h,c,'spruce_fence' if h==74 else GLASS)
                else:b.set(x+16,h,c,'smooth_sandstone')
    for j in (-8,0):
        b.set(x+17,73,z+j,'polished_deepslate_slab')
    # 低瓦屋下露一排木枋。明间通南院，两间次窗用木框分出两扇。
    b.fill(x-2,75,z-1,x+16,75,z-1,tx)
    for i in (-2,4,10,16):
        for j in (-7,-1):
            b.fill(x+i,71,z+j,x+i,74,z+j,'stripped_spruce_log')
            b.set(x+i,74,z+j+(-1 if j==-7 else 1),
                  'spruce_stairs[half=top,facing='+('south' if j==-7 else 'north')+']')
        b.fill(x+i,75,z-7,x+i,75,z-1,tz)
    for a in (1,13):
        for k in range(-2,3):
            u=x+a+k
            b.set(u,70,z-1,STONE)
            b.set(u,71,z-1,tx)
            b.fill(u,72,z-1,u,73,z-1,GLASS if k else 'stripped_spruce_log')
            b.set(u,74,z-1,'spruce_fence')
    for i in (5,9):
        b.fill(x+i,70,z-1,x+i,71,z-1,'spruce_planks')
        b.fill(x+i,72,z-1,x+i,73,z-1,'dark_oak_fence')
    b.fill(x+5,74,z-1,x+9,74,z-1,tx)
    for i in (4,10):
        b.fill(x+i,74,z-6,x+i,74,z-2,tz)
        for j in (-6,-2):
            b.fill(x+i,70,z+j,x+i,73,z+j,'stripped_spruce_log')
            b.set(x+i,70,z+j,'polished_diorite')
    for j in (-5,-3):
        b.fill(x+10,70,z+j,x+10,72,z+j,'dark_oak_fence')
    # 临窗置案，北沿列茶具，中央收拾茶膳。各房用途不详，不立匾。
    b.fill(x+11,70,z-6,x+15,70,z-6,'dark_oak_slab[type=top]')
    for i in (11,13,15):
        b.set(x+i,71,z-6,'flower_pot')
    b.set(x+12,71,z-6,'light_weighted_pressure_plate')
    b.set(x+14,71,z-6,'decorated_pot')
    b.fill(x,70,z-6,x+3,70,z-6,'spruce_slab[type=top]')
    b.set(x+1,71,z-6,'birch_pressure_plate')
    b.fill(x-1,70,z-3,x-1,70,z-2,'barrel[facing=east]')
    b.fill(x,70,z-2,x+2,70,z-2,'spruce_slab[type=top]')
    b.set(x,71,z-2,'flower_pot')
    b.set(x+2,71,z-2,'birch_pressure_plate')


def pantry_bank_trees(b,x,z):
    """图咏32。西院东南岸角淡红花树，桥西石隙疏枝。两株均落在旧干岸上。"""
    # 桥头窄，树身在转角北侧。水粉本和绢本花期有别，树种、枝态属推拟。
    for dx,dz,flower in ((19,7,True),(-10,22,False)):
        u,v=x+dx,z+dz
        stem='cherry_log' if flower else 'oak_log'
        b.fill(u,69,v,u,71,v,stem)
        if flower:
            twigs=((2,75,0),(0,76,2),(-1,74,2),(0,77,-1))
        else:
            twigs=((-1,74,1),(1,74,-1),(0,75,0))
        for j,(a,h,c) in enumerate(twigs):
            b.branch(u,71,v,u+a,h,v+c,stem)
            # 让出东山窗前和门外两格干路。
            for i,k,l in ((1,0,0),(0,1,0),(0,0,1),(-1,1,0),(1,0,-1),(0,1,1)):
                if i and l and j%2:continue
                p,q,r=u+a+i,h+k,v+c+l
                if p>=x+17 and p<x+19:continue
                if b.get(p,q,r) not in (None,'air'):continue
                b.set(p,q,r,('cherry' if flower and (j+k)%3 else 'azalea')+LEAF)


def pengdao_pantry_returns138(b,x,z):
    """西北岛值院。样1203、故宫书00005462、图109。门东两小格按院内低屋，
    西北角加深处按敞檐。分房、踏级与屋面推拟。东侧原木案后收墙，不另出水门。
    """
    post='stripped_spruce_log'
    lintel='dark_oak_log[axis=x]'
    tie='spruce_log[axis=z]'
    # 门柱以东到平顶栏台之间的两小格，院内敞开。保留拼石墙脚、原门扇及栏台梯。
    # 柱轴 4、6、9，后墙仍在 18。檐下入东间向右绕过柱子，可从西间回院。
    b.fill(x+5,69,z+14,x+8,69,z+17,'spruce_planks')
    for i in (4,6,9):
        u=x+i
        if i!=9:
            b.set(u,69,z+14,'polished_diorite')
            b.fill(u,70,z+14,u,72,z+14,post)
        b.fill(u,73,z+14,u,73,z+17,tie)
    b.fill(x+4,69,z+15,x+4,69,z+17,STONE)
    b.fill(x+4,70,z+15,x+4,72,z+17,WHITE)
    for i in (5,7,8):
        b.set(x+i,69,z+13,'stone_brick_stairs[facing=south]')
        b.set(x+i,69,z+14,EDGE)
    b.set(x+8,69,z+16,EDGE)
    b.fill(x+4,73,z+14,x+8,73,z+14,lintel)
    b.fill(x+4,73,z+17,x+8,73,z+17,lintel)
    b.fill(x+5,73,z+18,x+7,73,z+18,EDGE)
    for i in range(4,8):
        u=x+i
        b.set(u,73,z+13,'deepslate_tile_stairs[facing=south]')
        b.set(u,74,z+14,'deepslate_tile_slab')
        b.set(u,74,z+15,'deepslate_tile_stairs[facing=south]')
        b.set(u,74,z+16,'deepslate_tile_stairs[facing=north]')
        b.set(u,74,z+17,'deepslate_tile_slab')
    for k in (15,16):
        b.set(x+4,73,z+k,'dark_oak_planks')
        b.set(x+8,73,z+k,tie)
        for i in (5,7):
            b.set(x+i,73,z+k,'birch_slab[type=top]')
    # 西小间贴墙备物案，东间让出通角屋的走道。只以茶膳用途示意，不立额。
    b.set(x+5,70,z+17,'dark_oak_slab[type=top]')
    b.set(x+5,71,z+17,'flower_pot')
    b.set(x+6,70,z+17,'barrel[facing=north]')
    b.set(x+7,70,z+17,'spruce_slab[type=top]')
    b.set(x+7,71,z+17,'light_weighted_pressure_plate')
    # 东边原通用房的后门正抵长案。并入院墙，外露小石踏改作勒脚，
    # 栏台北面与横屋山窗前留地。西向三格前门与原高案原位保留。两端以实木承案。
    for j in (6,11):
        b.set(x+15,70,z+j,'spruce_planks')
    for j in range(7,10):
        c=z+j
        b.set(x+16,70,c,STONE)
        b.fill(x+16,71,c,x+16,72,c,WHITE)
        b.fill(x+17,70,c,x+17,72,c,WHITE)
        b.set(x+18,69,c,'polished_andesite_slab')
    # 北房西端与西列相交处，图109头两格深出。借西列原有屋身作西格，
    # 在北排第一间前出一段，向南下阶。西房侧口和北排中间入口都留通。
    b.fill(x-8,69,z-11,x-6,69,z-10,EDGE)
    for i in (-9,-6):
        u=x+i
        b.set(u,69,z-10,'polished_diorite')
        b.fill(u,70,z-10,u,72,z-10,post)
        b.fill(u,73,z-12,u,73,z-10,tie)
    b.fill(x-9,73,z-10,x-6,73,z-10,lintel)
    for i in (-8,-7):
        b.set(x+i,69,z-9,'stone_brick_stairs[facing=north]')
        b.set(x+i,73,z-11,lintel)
    for i in (-8,-7,-6):
        b.set(x+i,74,z-11,'deepslate_tiles')
        b.set(x+i,74,z-10,'deepslate_tile_stairs[facing=north]')
        b.set(x+i,73,z-9,'deepslate_tile_slab[type=top]')


def pantry_eaves189(b,x,z):
    """蓬岛西北值院。样1203与图109校平面，图咏32校栏台、窗与收山。
    角屋的栏台独立露天，南门东两浅间不过台面。檩枋、山花与槛心分格推拟。
    """
    tile='deepslate_tiles'
    rail=z+13
    # 东列止于北栏后。清掉原来从北栏穿出、落在直梯口前的第二排瓦。
    # 两侧栏杆和角柱均在，梯子向东出，脚下通过的东西口保留三格净高。
    b.fill(x+10,76,rail,x+15,77,rail,'air')
    b.set(x+17,75,rail,'air')
    b.fill(x+10,75,rail+1,x+15,77,rail+1,'air')
    b.set(x+16,76,rail+1,'air')
    b.set(x+17,75,rail+1,'air')
    b.fill(x+10,75,rail-1,x+16,75,rail-1,'dark_oak_log[axis=x]')
    for i in (11,12,14,15):
        b.set(x+i,76,rail-1,'polished_deepslate')
    b.set(x+13,76,rail-1,tile)
    b.set(x+13,77,rail-1,'deepslate_tile_slab')
    # 台下前后两道穿枋入墙，梯洞两侧收边。低屋北檐向东接在台唇下。
    for k in (13,16):
        b.fill(x+9,73,z+k,x+16,73,z+k,'dark_oak_log[axis=x]')
    b.fill(x+8,73,z+13,x+8,73,z+16,'spruce_log[axis=z]')
    b.fill(x+11,73,z+13,x+11,73,z+16,'spruce_log[axis=z]')
    b.set(x+10,73,z+14,'spruce_log[axis=x]')
    b.set(x+8,73,z+13,'deepslate_tile_stairs[facing=south]')
    # 内横屋的东山。花窗的暖色棂与灰白座分开，外边上下各退半格。
    # 绢本有斜向花形，水粉近圆，只作三格内的错落。上端两道露枋不另开窗。
    g=x+16
    b.fill(g,71,z-6,g,71,z-2,'polished_andesite')
    for h in (72,73,74):
        for j in (-5,-4,-3):
            if abs(h-73)+abs(j+4)<=1:
                b.set(g,h,z+j,'acacia_fence')
            else:
                b.set(g,h,z+j,'smooth_sandstone_stairs[facing='+('north' if j==-5 else 'south')+
                      (',half=top]' if h==74 else ']'))
    b.fill(g,76,z-6,g,76,z-2,'stripped_warped_stem[axis=z]')
    for j in (-5,-3):
        b.set(g,77,z+j,'dark_prismarine')
    b.set(g,77,z-4,'smooth_sandstone')
    b.set(g,78,z-4,'stripped_warped_stem[axis=z]')
    # 三开间四道梁架。中两缝现有平梁向上托两面瓦和脊檩，西窄巷不占地。
    for i in (4,10):
        b.fill(x+i,77,z-5,x+i,77,z-3,'spruce_log[axis=z]')
    b.fill(x-1,78,z-4,x+15,78,z-4,'dark_oak_log[axis=x]')
    # 横屋前阶东尽头和东列北山之间已有两排夹地。收两格旧台角，仍留整列前踏。
    b.fill(x+9,69,z+2,x+10,69,z+2,'polished_andesite_slab')


def pengdao_ridge_footing138(b):
    # 亭后环山见样1196、1203。沿 yinghai_slope 留下的两格宽草石折线，
    # 错出半格落脚。中段只换三块面石，不向上削岩，不另设栏道或山门。
    for x,y,z,stone in (
            (2794,69,1309,'andesite'),(2795,70,1308,'mossy_cobblestone'),
            (2796,71,1307,'cobblestone'),(2797,72,1306,'andesite'),
            (2798,73,1305,'stone'),(2802,77,1304,'mossy_cobblestone'),
            (2803,78,1303,'andesite'),(2804,79,1302,'cobblestone'),
            (2805,80,1301,'stone'),(2806,81,1300,'andesite'),
            (2807,82,1299,'mossy_cobblestone')):
        b.set(x,y,z,stone+'_slab')
    for k,stone in enumerate(('andesite','cobblestone','andesite')):
        b.set(2799+k,74+k,1304,stone+'_stairs[facing=east]')


def pantry(b,x,z):
    """西北院。样1203、图109均可见北房以南另有东西向横屋。"""
    # 先做院墙和石脚。门东短墙与小平顶相接，门口错开桥头。
    for s in (-1,1):
        for along in (True,False):
            for i in range(-18,19):
                xx,zz=(x+i,z+18*s) if along else (x+17*s,z+i)
                b.fill(xx,69,zz,xx,72,zz,WHITE)
                b.set(xx,69,zz,'andesite' if (i*7+s)%5<2 else 'cobblestone')
                b.set(xx,73,zz,'polished_deepslate_slab')
    # 六个窄间沿北墙，灶具与备茶用房的分配属推拟。
    roll(b,x+4,z-15,70,12,2,6,[],axes=(-12,-8,-4,0,4,8,12),through=False,tall=5)
    for i in (-6,-2,6,10,14):
        b.fill(x+i-1,71,z-13,x+i+1,72,z-13,'spruce_fence')
    for i in (1,2,3):
        b.fill(x+i,70,z-13,x+i,73,z-13,'air')
    for i in (0,4,8):
        b.fill(x+i,70,z-13,x+i,73,z-13,'stripped_spruce_log')
    b.fill(x+1,69,z-11,x+3,69,z-11,'stone_brick_stairs[facing=north]')
    for i in (-7,-6,-5,11,12,13,14):
        b.set(x+i,70,z-16,'barrel[facing=south]')
    b.fill(x+5,70,z-16,x+9,70,z-16,'dark_oak_slab[type=top]')
    b.set(x+6,71,z-16,'flower_pot')
    b.set(x+8,71,z-16,'decorated_pot')
    # 西面连排值房北端接入转角。后巷在横屋西侧开向前院。
    hall(b,x-13,69,z,33,7,7,1,'gable','gray','service','e',base=1,h=6,overhang=1,interior=False)
    for j in (-12,0,10):
        b.fill(x-10,70,z+j-1,x-10,73,z+j+1,'air')
        b.fill(x-10,74,z+j-1,x-10,74,z+j+1,'dark_oak_log[axis=z]')
        b.fill(x-8,69,z+j-1,x-8,69,z+j,'stone_brick_stairs[facing=west]')
    for j in (-13,-10,-8,9,10,14):
        b.fill(x-15,70,z+j,x-15,71,z+j,'barrel[facing=east]')
    for j in (-6,6):
        b.fill(x-15,70,z+j,x-14,73,z+j,'spruce_fence')
        b.fill(x-15,74,z+j,x-11,74,z+j,'dark_oak_log[axis=x]')
    b.fill(x-15,70,z+4,x-11,70,z+4,'spruce_slab[type=top]')
    b.set(x-14,71,z+4,'cauldron')
    b.set(x-12,71,z+4,'heavy_weighted_pressure_plate')
    pantry_crosshouse(b,x,z)
    # 东值房与南侧平顶短屋相接，北面留二格过道给团窗。
    hall(b,x+13,69,z+8,11,7,3,1,'juan','gray','service','w',base=1,h=6,overhang=1,interior=False)
    b.fill(x+15,70,z+6,x+15,70,z+11,'spruce_slab[type=top]')
    b.fill(x+15,71,z+6,x+15,71,z+11,'gray_carpet')
    b.fill(x+14,70,z+4,x+15,70,z+4,'spruce_planks')
    b.set(x+14,71,z+4,'flower_pot')
    b.fill(x+9,69,z+13,x+16,69,z+17,EDGE)
    b.fill(x+9,70,z+13,x+16,73,z+17,'air')
    b.fill(x+9,70,z+13,x+9,73,z+17,'stripped_spruce_log')
    b.fill(x+9,70,z+14,x+9,72,z+16,'air')
    b.fill(x+16,70,z+13,x+16,73,z+17,WHITE)
    b.fill(x+10,70,z+17,x+16,73,z+17,WHITE)
    b.fill(x+8,74,z+12,x+17,74,z+18,EDGE)
    for i,j,a,c in ((9,13,16,13),(16,13,16,17),(9,17,16,17),(9,13,9,17)):
        b.fill(x+i,75,z+j,x+a,75,z+c,FENCE)
    b.fill(x+11,70,z+13,x+13,73,z+13,'air')
    b.fill(x+10,70,z+15,x+10,74,z+15,'ladder[facing=east]')
    b.fill(x+9,70,z+15,x+9,74,z+15,BEAM)
    b.fill(x+9,70,z+14,x+9,73,z+14,BEAM)
    b.fill(x+8,69,z+16,x+8,69,z+16,'stone_brick_stairs[facing=east]')
    # 南墙窄门与折桥错开，门东平顶下另设小口。保留原有桥基与两岛间的水缝。
    b.fill(x+1,69,z+18,x+3,72,z+18,'air')
    for i in (0,4):
        b.fill(x+i,69,z+18,x+i,72,z+18,'stripped_spruce_log')
        b.fill(x+i,69,z+16,x+i,71,z+17,'spruce_planks')
    # 图咏32小门低于角屋，南墙拼石脚一直通到门两旁。水粉本及刻本门中分缝。
    # 留门开向院里。素板厚薄、开启方向按行走推拟，门内原有木垛作承靠。
    for left,right in ((-17,-1),(5,7)):
        for i in range(left,right+1):
            b.set(x+i,69,z+18,('sandstone','smooth_sandstone','smooth_sandstone',
                                'yellow_terracotta','calcite','sandstone')[(i-left)%6])
    for i,face in ((1,'east'),(3,'west')):
        b.fill(x+i,69,z+17,x+i,72,z+17,'spruce_trapdoor[facing='+face+',open=true]')
        b.set(x+i,72,z+18,'dark_oak_stairs[half=top,facing='+('west' if i==1 else 'east')+']')
    b.fill(x,73,z+18,x+4,73,z+18,'dark_oak_log[axis=x]')
    b.fill(x,74,z+18,x+4,74,z+18,'deepslate_tile_slab')
    b.fill(x-7,68,z+5,x+7,68,z+7,PAVE)
    b.fill(x-6,68,z-11,x-4,68,z+6,EDGE)
    b.fill(x-5,68,z-10,x+5,68,z-9,PAVE)
    b.fill(x+1,68,z+7,x+3,68,z+19,EDGE)
    b.fill(x+5,68,z+2,x+7,68,z+7,EDGE)
    for i in (-2,0):
        b.set(x+i,69,z+2,'barrel')
        b.set(x+i,70,z+2,'flower_pot')
    for i in range(1,14):
        for j in (19,20):
            if b.get(x+i,68,z+j) not in (None,'air'):
                b.set(x+i,68,z+j,EDGE)
                b.fill(x+i,69,z+j,x+i,71,z+j,'air')
    # 绢本图咏32，小门东面低平角屋以杂色拼石包南、东两面，短朱栏平出。
    # 不把贴面延到院墙其余段。取画中大块深浅相间、两头有白边的转角。
    colors=('smooth_sandstone','sandstone','calcite','yellow_terracotta','smooth_sandstone')
    for edge,n in ((True,9),(False,6)):
        for i in range(n+1):
            a,c=(x+8+i,z+18) if edge else (x+17,z+18-i)
            b.set(a,69,c,'smooth_stone')
            for dy in (0,1,2):
                m=colors[((i+dy%2)//2+2*dy+(i==4))%len(colors)]
                if (i in (0,n)) or (edge and i==5 and dy>0):m='polished_diorite'
                b.set(a,70+dy,c,m)
            b.set(a,73,c,'smooth_quartz')
            b.set(a,74,c,'polished_andesite_slab[type=top]')
    for i,j in ((9,13),(16,13),(16,17),(9,17)):
        b.set(x+i,75,z+j,'stripped_mangrove_log')
        b.set(x+i,76,z+j,'dark_oak_slab')


def court_pine(b, x, z, side):
    """样1203及图咏32。方座上逐层收分，朱栏内二松各自分枝。"""
    # 方池边长五格，底层出沿一格，入院侧仍能沿东西向绕行。
    for i in range(-3,4):
        for j in range(-3,4):
            r=max(abs(i),abs(j))
            if r==3:
                b.set(x+i,69,z+j,'smooth_stone_slab')
                continue
            if r<2:
                b.set(x+i,69,z+j,PAVE)
                b.set(x+i,70,z+j,'coarse_dirt')
                continue
            # 绢本西松下可数出收腰和上挑的座沿。四角用实石收头，朱栏不向外扩。
            if abs(i)==abs(j):
                b.set(x+i,69,z+j,'polished_diorite')
                b.set(x+i,70,z+j,'smooth_quartz')
            else:
                f=('west' if i>0 else 'east') if abs(i)==2 else ('north' if j>0 else 'south')
                b.set(x+i,69,z+j,'polished_diorite_stairs[facing='+f+']')
                b.set(x+i,70,z+j,'quartz_stairs[facing='+f+',half=top]')
            b.set(x+i,71,z+j,FENCE)
    # 西松西枝低长，东松稍高而顶分二股。坐标为相对树心的枝梢。
    west=side<0
    branches=(
        ((-5,78,-1,3,2),(-3,79,3,2,2),(3,79,1,2,1),(-1,80,-4,2,2),
         (-4,81,-2,2,1),(2,82,2,3,2),(-2,83,1,2,2),(0,84,-1,3,2))
        if west else
        ((-4,78,1,3,2),(3,79,2,2,2),(-2,80,-3,2,2),(4,81,-1,2,2),
         (0,82,3,2,1),(2,83,0,3,2),(-3,84,-1,2,2),(-1,85,0,2,2)))
    def limb(a,y,c,u,h,v):
        axis='y' if h-y>=max(abs(u-a),abs(v-c)) else 'x' if abs(u-a)>=abs(v-c) else 'z'
        b.branch(x+a,y,z+c,x+u,h,z+v,'spruce_log[axis='+axis+']')
    limb(0,71,0,0,75,0)
    limb(0,75,0,-side,77,0)
    limb(-side,77,0,0,80,0)
    limb(0,80,0,side,82,-1)
    limb(side,82,-1,0,83,0)
    crowns=set()
    for k,(i,h,j,rx,rz) in enumerate(branches):
        # 先扬后平，在梢端留出向下的小枝，内膛不糊成实心。
        a,c,y=((-side,0,77),(0,0,80),(side,-1,82),(0,0,83))[k//2]
        limb(a,y,c,round(i*.55),h-1,round(j*.55))
        limb(round(i*.55),h-1,round(j*.55),i,h-1,j)
        for p in range(-rx,rx+1):
            for q in range(-rz,rz+1):
                r=(p/rx)**2+(q/rz)**2
                m=(i+2*j+7*p+3*q+k)%7
                if r>1.15 or (r>.8 and m==1):continue
                crowns.add((x+i+p,h,z+j+q))
                if r<.36 and m<4:crowns.add((x+i+p,h+1,z+j+q))
                if r>.60 and m in (0,2,5):crowns.add((x+i+p,h-1,z+j+q))
    # 只让与树干或同树叶面连通的针叶生长。避开抱厦及两侧楼廊。
    crowns={k for k in crowns if b.get(*k) in (None,'air')}
    fringe=[(x,71,z)]
    passed=set(fringe)
    while fringe:
        a,y,c=fringe.pop()
        for point in ((a+1,y,c),(a-1,y,c),(a,y+1,c),(a,y-1,c),(a,y,c+1),(a,y,c-1)):
            if point in passed:continue
            if point in crowns:b.set(*point,'spruce'+LEAF)
            elif not (b.get(*point) or '').startswith('spruce_log'):continue
            passed.add(point)
            fringe.append(point)


def yinghai_slope(b,x,z):
    """样1203、图109和绢本。南口夹峙，两坡之间留六方亭，北岭露石。"""
    stone_set=('tuff','andesite','stone','cobblestone','mossy_cobblestone')
    def ground(i,j):
        for y in range(87,67,-1):
            if b.get(x+i,y,z+j) in ('dirt','grass_block',*stone_set):
                return y
        return None

    # 绢本的东南坡自柳后伸到近亭处。南面给石阶与上岸小径让开。
    for i in range(6,22):
        for j in range(2,16):
            r=hypot((i-13-.22*(j-8))/7.8,(j-8)/6.8)
            if r>=1:continue
            top=68+round(5.5*(1-r*r)+.4*cos(i+2*j))
            y=ground(i,j)
            if not y or top<=y:continue
            b.fill(x+i,y,z+j,x+i,top-1,z+j,'dirt')
            b.set(x+i,top,z+j,'grass_block')
    # 山背与肩部在画幅里露出石理，依地势叠薄层，零星立石错开山顶视线。
    for a,c,n,thick in ((-14,-16,4,3),(-9,-20,5,3),(-4,-19,3,3),
                        (5,-18,4,3),(10,-17,4,3),(13,-14,6,3),(15,-11,3,2),
                        (20,-3,3,3),(15,5,3,2),(12,10,2,2),(-21,-2,4,2)):
        for i in range(a-thick,a+thick+1):
            for j in range(c-2,c+3):
                y=ground(i,j)
                if y is None:continue
                d=abs(i-a)+abs(j-c)*1.3
                cap=round(n*(1-d/(thick+1))+.55*sin(i-2*j))
                if cap<1:continue
                for t in range(cap):
                    b.set(x+i,y+t,z+j,stone_set[(t//2+((i+j)//3)+2*c)%5])
                # 叠石覆盖原有泥坡。残蕨若已坐落在石顶，移去旧草，避免区块更新时脱落。
                if b.get(x+i,y+cap,z+j)=='fern':
                    b.set(x+i,y+cap,z+j,'air')
                if cap>=3 and (j+2*i)%4==0:
                    b.set(x+i,y+cap,z+j,'andesite_slab')
    # 登临用西面缓坡，保留土脊。碎石和草皮补一格高差，未设石梯、栏杆或山顶建筑。
    for jdest,offset,h in ((-10,-12,68),(-11,-11,68),(-12,-10,69),(-13,-9,70),
                    (-14,-8,71),(-15,-7,72),(-16,-6,73),(-16,-5,74),(-16,-4,75),
                    (-16,-3,76),(-17,-2,77),(-18,-1,78),(-19,0,79),(-20,1,80),
                    (-21,2,81),(-22,2,82)):
        for i in (offset,offset+1):
            a,c=x+i,z+jdest
            y=ground(i,jdest)
            if y is None:continue
            if h>y:b.fill(a,y,c,a,h-1,c,'dirt')
            b.set(a,h,c,'andesite' if (i-jdest)%3==1 else 'grass_block')
            b.fill(a,h+1,c,a,87,c,'air')


def west_islet_span(b,x,z):
    """西院折桥。保留原四对落桩，折角面板平接，两端回到原岸路。"""
    # x,z 为北折处。绢本浅柱朱栏，板梁至弯头不作上下起拱。
    # 岸内首排支脚、两道转角横枕和东岸末排支脚均沿用原位。
    for i,j,along in ((0,-8,True),(0,0,True),(0,0,False),(10,2,False)):
        a,c=x+i,z+j
        for k in range(-2,3):
            u,v=(a+k,c) if along else (a,c+k)
            if abs(k)==2:
                b.fill(u,61,v,u,67,v,'stripped_dark_oak_log')
                b.set(u,65,v,STONE)
                b.set(u,68,v,'stripped_mangrove_log')
            elif i==j==0:
                # 水中两道横枕咬合于折点。板下只留一层，不用伸到水口的第二道垫板。
                b.set(u,68,v,'stripped_dark_oak_log[axis=x]' if along else 'stripped_dark_oak_log[axis=z]')
            else:
                b.set(u,67,v,'dark_oak_slab[type=top]')
                b.set(u,68,v,'spruce_planks')
    # 旧桥头落在南墙里。保留支脚，上方接小平房的碎石墙。
    b.fill(x-2,69,z-8,x+2,69,z-8,'smooth_stone')
    # 先由院门向东，再朝南出桥。折过的外缘各加一格使栏杆首尾连续。
    boards={(i,j) for i in range(-2,3) for j in range(-6,3)}
    for i in range(3,11):
        k=1 if i<8 else 2
        boards.update((i,j) for j in range(k-2,k+3))
    boards.update(((2,3),(7,4),(3,-2)))
    boards.difference_update(((-2,1),(-2,2),(-1,2)))
    sides={(-2,j) for j in range(-3,1)}|{(2,j)for j in range(-6,0)}
    sides.update((i,2)for i in range(0,3))
    sides.update(((-1,0),(-1,1),(0,1),(3,-2)))
    sides.update((i,3)for i in range(2,8))
    sides.update((i,4)for i in range(7,11))
    sides.update((i,-1)for i in range(2,8))
    sides.update((i,0)for i in range(7,11))
    posts={(-2,-3),(2,-6),(2,-1),(-1,0),(2,3),(7,4),(7,-1),(10,0),(10,4)}
    for i,j in sorted(boards):
        a,c=x+i,z+j
        # 绢画浅柱间两道朱栏，底下见赭黄的板边。收头依弯折转向。
        b.set(a,69,c,('stripped_oak_log[axis=z]' if i in (-2,2) and j<=1 else
                      'stripped_oak_log[axis=x]') if (i,j) in sides else
              ('stripped_spruce_log[axis=x]' if i in (0,2) and j<0 else
               'birch_planks' if i in (-1,0,1) and abs(j)<=1 else 'spruce_planks'))
        if (i,j) in posts:
            b.set(a,70,c,'smooth_quartz')
            b.set(a,71,c,'quartz_slab')
        elif (i,j) in sides:
            b.set(a,70,c,FENCE)
        else:
            b.fill(a,70,c,a,72,c,'air')
    # 图109与绢本第32景，小门外先向东走，桥轴在门东。水粉本有短折台。
    # 用原岸上的三列踏面接桥板，浅柱收在转身处。台深和步级属推拟。
    for j in range(-6,-3):
        b.set(x-4,68,z+j,'smooth_stone')
        b.set(x-3,68,z+j,'polished_andesite')
        b.set(x-2,68,z+j,'stone_bricks')
        b.set(x-2,69,z+j,'stone_brick_stairs[facing=east]')
        b.set(x-1,69,z+j,'stripped_spruce_log[axis=z]')
    b.fill(x-1,69,z-4,x+1,69,z-4,'stripped_spruce_log[axis=x]')
    # 岸台两侧收头，石沿不向水中伸出。
    b.set(x-3,68,z-3,'andesite')
    b.set(x-2,68,z-3,'stone_bricks')
    # 只收岸路表面的卧石。楼西台明、桥口下的石脚和原水线不动。
    for j in range(1,4):
        b.set(x+11,69,z+j,'stone_brick_stairs[facing=west]')
        b.set(x+12,69,z+j,'air')
        b.set(x+12,68,z+j,'polished_andesite')


def east_islet_rail(b,x,z):
    """样1196三段折桥，图咏32浅脚、朱柱、青绿格栏。"""
    # 两处斜接原为角碰角，沿原板束窄外角一格。仅变更水面以上的木作。
    for i,j in ((1,1),(5,-7)):
        b.set(x+i,68,z+j,'mangrove_planks')
        b.set(x+i,69,z+j,'warped_fence')
    for i,j in ((-11,0),(0,0),(6,-6),(20,-6)):
        for s in (-2,2):
            a,c=x+i,z+j+s
            if i in (0,6):
                b.fill(a,66,c,a,67,c,'stripped_birch_log')
            b.set(a,69,c,RED)
            b.set(a,70,c,'mangrove_slab')
    for i,j in ((-5,0),(3,-3),(13,-6)):
        for s in (-2,2):
            a,c=x+i,z+j+s
            b.set(a,69,c,RED)
            b.set(a,70,c,'mangrove_slab')
    # 绢本的浅色板边远薄于露桩。沿实际栏线收边，两排枕木与板面上皮齐。
    # 唯水中两排原有下衬抬至桥面，不动岸内支点，不依早画另添桩。
    for i in (0,6):
        a,c=x+i,z-i
        for j in (-1,0,1):
            if b.get(a,67,c+j)=='dark_oak_slab[type=top]':
                del b.blocks[a,67,c+j]
        b.fill(a,68,c-2,a,68,c+2,'stripped_birch_log[axis=z]')
    for i in range(-11,21):
        for j in range(-8,3):
            a,c=x+i,z+j
            rail=b.get(a,69,c)
            # 薄盖止在朱柱内侧，留出高下两条横线。
            if rail=='warped_fence':
                b.set(a,70,c,'warped_trapdoor[half=bottom]')
            side=rail in ('warped_fence',RED)
            if -6<=i<=8 and i not in (0,6):
                if side or b.get(a,68,c)=='birch_planks':
                    b.set(a,68,c,'birch_slab[type=top]')
            elif side:
                b.set(a,68,c,'stripped_birch_log[axis=z]' if i in (0,6) else 'stripped_birch_log[axis=x]')
    # 中岛侧首排和亭岛侧石路前各以横板收头，桥外不添水台。
    for i,j in ((-11,0),(-9,0),(15,-6),(19,-6)):
        b.fill(x+i,68,z+j-1,x+i,68,z+j+1,'stripped_birch_log[axis=z]')


def yinghai_roof(b,x,z):
    """六方攒尖。绢本图咏32青色瓦心、黄剪边、六垂脊和圆顶珠。"""
    # 覆写本亭的通用瓦面。下方柱列随六道攒脊调整，外径和南阶不变。
    for i in range(-9,10):
        for j in range(-8,9):
            u,v=abs(i),abs(j)
            d=max(v,.8660254*u+.5*v)
            if d>8.35:continue
            a,c=x+i,z+j
            for h in range(76,85):
                if b.get(a,h,c) not in (None,'air'):b.set(a,h,c,'air')
            # 离脊与离檐的距离分别控制起翘与瓦垄。檐边与六脊作同色，
            # 侧翼以半砖表示上扬，檐下留一周较深的椽头。
            delta=min(v,abs(.8660254*u-.5*v))
            hip=delta<.56
            edge=d>=7.25
            t=max(0,8-d)
            rise=round(.47*t+.127*t*t+max(0,2.7-1.25*delta)*max(0,1-t/3))
            cap=76+rise//2
            mat='cut_sandstone' if hip or edge else 'dark_prismarine'
            if cap>=77:
                b.set(a,cap-1,c,('dark_oak_planks' if edge else
                                  'yellow_terracotta' if hip else 'warped_planks'))
            if cap>=78:
                b.set(a,cap-2,c,BEAM if d<3 else 'warped_planks')
            b.set(a,cap,c,mat if rise%2 else mat+'_slab')
            if (u,v) in ((9,0),(5,8)):
                b.set(a,cap,c,'cut_sandstone')
                b.set(a,cap+1,c,'sandstone_stairs[facing='+('east' if i>0 else 'west')+']')
            if 5.25<=d<=6.45 and b.get(a,75,c)=='dark_oak_planks':
                b.set(a,75,c,JADE if i%2 else 'warped_planks')
    # 绢本球形宝顶下有收颈，刻本收得更尖。只用轮廓，不据以断鎏金工艺。
    b.set(x,81,z,'cut_sandstone')
    b.set(x,82,z,'yellow_terracotta')
    for i,j in ((0,1),(0,-1),(-1,0),(1,0)):
        b.set(x+i,81,z+j,'cut_sandstone_slab[type=top]')
    b.set(x,83,z,'sandstone_wall')
    b.set(x,84,z,GOLD)
    # 南开敞。檐下六隅花牙与梁头用青、暗红相间，正中不遮匾。
    # 绢画南面开间略过全柱宽的一半。左右柱间十四格，南北各取八格。
    # 将通用亭的四个柱位从三格外移至四格，南面敞口，北面仍有格栏。
    for s in (-1,1):
        for j in (-6,6):
            a,c=x+3*s,z+j
            b.fill(a,70,c,a,73,c,'air')
            b.set(a,75,c,'stripped_warped_stem[axis=x]')
            b.set(a,76,c,'warped_planks')
            b.set(x+4*s,69,c,'polished_diorite')
            b.fill(x+4*s,71,c,x+4*s,73,c,RED)
            if j<0:
                b.set(a,70,c,'dark_oak_fence')
    for i,j in ((4,6),(-4,6),(4,-6),(-4,-6),(7,0),(-7,0)):
        a,c=x+i,z+j
        b.set(a,70,c,'polished_diorite')
        b.set(a,74,c,RED)
        b.set(a,75,c,'warped_planks')
        b.set(a,76,c,'dark_prismarine')
        face='east' if i>0 else 'west'
        b.set(a-(1 if i>0 else -1),74,c,'dark_prismarine_stairs[half=top,facing='+face+']')
    # 门前两灯从原先的孤立端点挂回柱边短枋，给南侧台阶留出视线。
    for i in (-3,3):
        b.set(x+i,74,z+5,'dark_oak_log[axis=z]')


def yinghai_details(b,x,z):
    # 绢本后半围栏可辨朱色扶手、青绿格心。循六柱间原底座斜边，不堵南面。
    for i in range(-7,8):
        for j in range(-6,7):
            a,c=x+i,z+j
            if b.get(a,70,c)=='dark_oak_fence' or (abs(i)<=2 and j==-6):
                b.set(a,70,c,'warped_fence')
                b.set(a,71,c,'mangrove_slab')
    for s in (-1,1):
        for j in range(-6,7):
            for i in range(3,9):
                a=x+i*s
                if b.get(a,69,z+j)==EDGE and b.get(a+s,69,z+j) in ('air',None):
                    b.set(a,69,z+j,'smooth_quartz')
        # 不在石上补刻御文。
        # 南阶两旁留浅色台沿，原五格踏步在七格净开口之内。
        b.set(x+s*3,69,z+6,'smooth_stone')
    b.fill(x-2,69,z+8,x+2,69,z+8,'stone_brick_stairs[facing=north]')
    for i in range(4,10):
        a=x+i
        b.set(a,69,z+13,'mangrove_planks' if i in (4,9) else 'mangrove_slab[type=top]')
    # 图咏东南三组竖石，向南收成前低后高的石趾。
    for i,j,n in ((15,16,4),(17,15,5),(18,15,3),(19,14,7),(21,13,4),(-21,3,6),(-22,3,4)):
        if b.get(x+i,68,z+j)not in (None,'air'):
            for k in range(n):
                b.set(x+i,69+k,z+j,'tuff' if k<n//2 else 'andesite')
            b.set(x+i,69+n,z+j,'andesite_slab')


def pengdao_west_court122(b, x, z):
    """图109西北夹院。北取单线收墙，南取横向窄带接檐。保留两座楼原出入口。"""
    # 588页124黄签所指为西偏殿西墙。改楼后原画存否、在何层均不明。
    # 下层两个推拟窄窗改连续粉壁，只留素墙与上层临湖窗，不仿置贴落或加匾。
    a, c = x-40, z-35
    for k in range(-3, 3):
        b.set(a, 71, c+k, STONE)
        b.fill(a, 72, c+k, a, 76, c+k, WHITE)
        b.set(a, 77, c+k, 'stripped_warped_stem[axis=z]')
    b.fill(a, 72, c-3, a, 72, c+2, 'dark_oak_log[axis=z]')
    b.fill(a, 73, c-2, a, 75, c+2, 'smooth_sandstone')
    # 西北楼东南檐柱至正殿西山，夹道至此收住。不凿门，不沿白地再套第二道墙。
    c = z-30
    for i in range(-27, -22):
        u = x+i
        if -27 < i < -23:
            b.fill(u, 69, c, u, 70, c, STONE)
        b.set(u, 71, c, 'polished_andesite')
        b.fill(u, 72, c, u, 75, c, WHITE)
        b.set(u, 76, c, 'deepslate_tiles')
        b.set(u, 77, c, 'deepslate_tile_slab')
        for s,face in ((1,'north'),(-1,'south')):
            if i==-27 and s<0:continue  # 让开原檐下通路
            b.set(u, 76, c+s, 'deepslate_tile_stairs[facing='+face+']')
    # 平台北端一折。取原北墙两头作支座，南北穿过台明间隙，仍见西天井。
    c = z-17
    for u in (x-27, x-23):
        for j in (-1,1):
            b.set(u, 71, c+j, 'polished_diorite')
            b.fill(u, 72, c+j, u, 75, c+j, RED)
        b.fill(u, 76, c-1, u, 76, c+1, 'dark_oak_log[axis=z]')
    for j in (-1,1):
        b.fill(x-27, 76, c+j, x-23, 76, c+j, 'dark_oak_log[axis=x]')
        b.set(x-26, 75, c+j, 'warped_stairs[half=top,facing=west]')
        b.set(x-24, 75, c+j, 'warped_stairs[half=top,facing=east]')
    for i in range(-27,-22):
        u=x+i
        b.set(u, 77, c, 'spruce_log[axis=x]')
        b.set(u, 78, c, 'dark_prismarine_slab')
        for j,face in ((1,'north'),(-1,'south')):
            b.set(u, 77, c+j, 'deepslate_tile_stairs[facing='+face+']')
            b.set(u, 76, c+2*j, 'dark_prismarine_slab[type=top]')
        if -27 < i < -23:
            b.fill(u, 68, c-1, u, 68, c+1, EDGE if i==-25 else 'polished_andesite')


def pengdao_north_rocks122(b, x, z):
    """样1203殿后岛缘，参《石岸》。在两列旧旱肩内叠石，不把草滩推进福海。"""
    # 冻结地形在石台外侧，北列脚面68，内列69（两端68）。水在更北一格。
    # 只锁原有低肩。石身入土接水线下第一层，与台脚同作驳石，不向外补陆。
    c=z-48
    b.land(x-40,c,x+44,c,67)
    for i in (-40,44):
        b.land(x+i,c+1,x+i,c+1,67)
    # 每段长石错缝。石色、高低与半级均为推拟。沿台不增码头、桩或围栏。
    stone=('andesite','tuff','stone','cobblestone','mossy_cobblestone')
    for i in range(-40,45):
        u=x+i
        for j in (0,1):
            h=67 if not j or i in (-40,44) else 68
            b.fill(u,64,c+j,u,65,c+j,stone[(i//3+2*j)%4])
            b.set(u,66,c+j,stone[((i+2*j)//4+1)%5])
            b.set(u,67,c+j,stone[((i+3)//3+j+int(i%7==0))%5])
            if h==68:
                b.set(u,68,c+j,stone[(i//4+i%3)%4])
    # 卧石内咬，几处低沿可从台外落脚。两端转角接原西北桥和东侧散石。
    for i,n in ((-39,3),(-31,2),(-25,4),(-13,2),(-6,3),(4,2),(12,4),(22,2),(30,4),(41,2)):
        for k in range(n):
            b.set(x+i+k,68,c,'andesite_slab' if (i+k)%3 else 'cobblestone_slab')
    for i in (-38,-24,13,32):
        b.set(x+i,68,c,'tuff')
        b.set(x+i,69,c+1,'cobblestone_slab')
    for i in (-34,-18,-17,0,8,26,37):
        b.set(x+i,68,c+1,'andesite_stairs[facing=south]')


def pengdao(b):
    x,z = P(741,612)
    # 主岛石脚留岸边步道，不把两道水缝填平。
    b.land(x-45,z-46,x+45,z+45)
    pier(b,x,z,45,46,68,'cobblestone',63)
    b.fill(x-40,68,z-42,x+40,68,z+42,PAVE)
    for j in (-41,-7,6,26,41):
        b.fill(x-40,68,z+j,x+40,68,z+j,EDGE)
    for i in (-26,-4,4,26):
        b.fill(x+i,68,z-42,x+i,68,z+41,EDGE)
    island_hall(b,x,z-28)
    east_study(b,x,z)
    # 神州三岛为平顶房，围红栏，北接方亭楼。
    b.fill(x-41,69,z-18,x-27,70,z+26,EDGE)
    b.fill(x-26,69,z+2,x-26,69,z+6,'stone_brick_stairs[facing=west]')
    for i in (-40,-28):
        b.fill(x+i,71,z-17,x+i,77,z+25,GLASS)
        for j in range(-17,25,6):
            shutter_bay(b,x+i,71,z+j,0,1,6,6,door=j==1)
        for j in range(-17,26,6):
            b.fill(x+i,71,z+j,x+i,77,z+j,RED)
            b.fill(x-40,78,z+j,x-28,78,z+j,BEAM)
            b.set(x-34,77,z+j,LAMP)
        b.fill(x+i,71,z+3,x+i,75,z+5,'air')
        b.fill(x+i,78,z-17,x+i,78,z+25,JADE)
        rail(b,x+i,z-17,x+i,z+25,80)
    for j in (-17,25):
        b.fill(x-39,71,z+j,x-29,77,z+j,WHITE)
        b.fill(x-35,71,z+j,x-33,75,z+j,'air')
        rail(b,x-40,z+j,x-28,z+j,80)
    b.fill(x-42,79,z-19,x-26,79,z+27,JADE)
    b.fill(x-40,79,z-17,x-28,79,z+25,'smooth_quartz')
    for j in range(-16,25,6):
        b.fill(x-39,79,z+j,x-29,79,z+j,'polished_diorite')
    for i in range(9):
        j = z+19-i
        b.fill(x-38,70+i,j,x-37,70+i,j,'spruce_planks')
        b.fill(x-38,71+i,j,x-37,71+i,j,'spruce_stairs[facing=north]')
        b.fill(x-38,72+i,j,x-37,75+i,j,'air')
    b.fill(x-32,71,z-12,x-30,73,z-12,'bookshelf')
    seat(b,x-34,71,z-8)
    tablet(b,x-28,77,z+4,'神州三島','east')
    # 西配房平顶看台，中间空出上下梯道和北端风旗视线。
    for j in (1,9,17):
        b.fill(x-30,80,z+j-2,x-30,80,z+j+2,'spruce_slab')
        b.set(x-30,80,z+j-3,'dark_oak_planks')
        b.set(x-30,81,z+j-3,'potted_azalea_bush')
    reading_desk(b,x-32,71,z+15,True)
    west_tower(b,x,z)
    west_gallery170(b,x,z)
    mirror_gate(b,x,z+34)
    # 二松、左右畦、金石岸与出入缺口
    for s in (-1,1):
        i = x+13*s
        court_pine(b,i,z+2,s)
        # 样1704、1203与图109两长畦在庭深约七成二处，南移两格。
        # 《蓬岛瑶台》有红色盆花，分置端石；栽种品种、盆数与位置均为推拟。
        bed=z+17
        b.fill(i-6,69,bed,i+6,69,bed+5,'smooth_stone_slab')
        b.fill(i-5,69,bed+1,i+5,69,bed+4,'moss_block')
        for k,j in ((-4,0),(4,0),(-2,5),(2,5)):
            b.set(i+k,69,bed+j,'polished_diorite')
            b.set(i+k,70,bed+j,'potted_poppy')
        for k,j in ((-4,2),(-2,3),(3,2)):
            b.set(i+k*s,70,bed+j,'flowering_azalea' if k in (-2,3) else 'azalea')
        for k,j in ((-5,3),(-3,2),(1,3),(4,3),(5,2)):
            b.set(i+k*s,70,bed+j,'fern')
        # 石板边线顺长畦落地，不抬高横穿院心的走道。
        for j in (-1,6):
            b.fill(i-6,68,bed+j,i+6,68,bed+j,EDGE)
        for k in (-7,7):
            b.fill(i+k,68,bed-1,i+k,68,bed+6,EDGE)
        for edge in (-1,1):
            for k in (-30,-17,18,31):
                xx,zz = x+k, z+edge*45
                b.set(xx,68,zz,'grass_block')
                b.set(xx,69,zz,'azalea' if (s+k)%2 else 'flowering_azalea')
    # 图咏前岸中段为石阶，两侧卧石间立峰。东端留通桥的石道。
    for s in (-1,1):
        for j,k in enumerate((10,18,26,33,40)):
            i=s*k
            bank(b,741+i/4,623.5+(j%3)*.25,7,4+(j%2),1+(j%3),rocky=True)
            if j%2:
                bank(b,741+i/4,624.25,3,3,5+(k%4),rocky=True)
        for k in (-39,-25,-8,5,17):
            if s<0 and k==-39:
                # 西北角近桥的湖石收回主岛，西边界留在 2663 附近。
                bank(b,730,603,3,4,1,rocky=True)
            else:
                bank(b,741+11.5*s,612+k/4,3,8,1,rocky=True)
    # 画上岸石低平，间有瘦峰，窗下见栏。收石顶，保留水下岸脚及原来树根。
    for i,h in ((-33,5),(-18,5),(18,3),(33,3)):
        for u in range(-3,4):
            for v in range(-3,4):
                a,c=x+i+u,z+49+v
                top=max(70,68+h-abs(u)-abs(v)//2)
                if i==-33 and v<=-1:
                    top=max(71,top)
                for y in range(top+1,76):
                    if b.get(a,y,c) is not None:
                        b.set(a,y,c,'air')
    tree(b,733,623.75,13,'elm',72)
    tree(b,748,623.75,10,'apricot',71)
    for i in (-35,-27,30,39):
        b.fill(x+i,68,z+46,x+i,71,z+46,'moss_block')
        b.set(x+i,72,z+46,'azalea')
    b.fill(x-4,69,z+40,x+4,69,z+42,EDGE)
    b.fill(x-4,70,z+40,x+4,70,z+41,EDGE)
    # 舟埠低阶曾受岸土地形回填。基石既有，水口只压低原阶下地形。
    b.water(x-4,z+48,x+4,z+53)
    quay(b,741,622.5,'s',4,70,11)
    # 南水阶沿原踏面向北接台，中央七格每次抬半阶。齐水的两列仍为整石。
    for k in range(5):
        b.fill(x-3,70-k,z+43+2*k,x+3,70-k,z+43+2*k,'quartz_stairs[facing=north]')
        b.fill(x-3,70-k,z+42+2*k,x+3,70-k,z+42+2*k,'smooth_quartz')
    for s in (-1,1):
        # 两侧侧石接垂带，东端保留逐物视点 (2712,69,1345)。
        b.fill(x+s*4,68,z+48,x+s*4,68,z+49,'polished_diorite')
    for s in (-1,1):
        # 绢本南面垂带上栏随阶折下，柱间接白石短栏。保留两侧踏面。
        for j in (43,44,45,47,48,49,51,52):
            h=72-round((j-42)*5/11)
            # 三对望柱之间以石板顺坡，两边最低处仍收为低栏。踏面、系缆与岸线均不动。
            b.set(x+s*5,h,z+j,'quartz_stairs[facing=north]' if j%2 else 'smooth_quartz')
        for j in (42,46,50):
            h = 72-(j-42)//2
            b.set(x+s*5,h,z+j,'quartz_pillar')
            b.set(x+s*5,h+1,z+j,'diorite_wall')
        b.fill(x+s*6,61,z+51,x+s*6,67,z+51,'stripped_dark_oak_log')
        b.set(x+s*6,68,z+51,'polished_diorite_slab')
    # 近阶石岸。《石岸》及图咏32可见卧石至水边。只包两树之间既有的旱裙，
    # 不加宽一格。内层贴山，外层矮一级。桩脚、阶身、水、草木两端不动。
    toes={(a,c) for a in range(x-28,x+29) for c in range(z+46,z+54)
          if b.get(a,68,c) not in (None,'air') and b.get(a,64,c) is None}
    skirt={(a+i,c+j) for a,c in toes for i in range(-2,3) for j in range(-2,3)
           if abs(j)<2 or i==0}
    for side in (-1,1):
        for n in range(7,26):
            a=x+n*side
            for j in range(49,55):
                c=z+j
                if (a,c) not in skirt or b.get(a,68,c) is not None:continue
                outer=any((a+i,c+k) not in skirt for i in (-1,0,1) for k in (-1,0,1))
                inner=any(b.get(a+i,68,c+k) is not None for i,k in ((0,-1),(1,0),(-1,0),(0,1)))
                if outer or not inner:b.land(a,c,a,c,67)
                b.set(a,66,c,('andesite','tuff','cobblestone','stone')[(a+3*c)%4])
                b.set(a,67,c,('stone','andesite','mossy_cobblestone','tuff','cobblestone')[(a*3+c)%5])
    mark(b,'蓬岛瑶台',x,69,z+10)
    mark(b,'神州三岛露台',x-33,80,z+8)
    mark(b,'畅襟楼',x+24,80,z+6)
    # 西北岛，三间正房、西值房、东南小院。
    a,c = P(724.5,596)
    # 东南侧石土向院脚收拢，不跨过两岛矩形台基之间的两格水缝。
    bank(b,724.5,596,26,28,cut_se=.45)
    b.land(a-18,c-19,a+18,c+19)
    pier(b,a,c,18,19,68,'cobblestone',64)
    pantry(b,a,c)
    pengdao_pantry_returns138(b,a,c)
    pantry_eaves189(b,a,c)
    for s in (-1,1):
        bank(b,720.25+s*.75,601,3,3,5,rocky=True)
    tree(b,719.5,594,15,'elm')
    tree(b,728.5,591,14,'apricot')
    # 图咏桥西立石，峰脚在既有土岸以内。
    for i,j,h in ((-7,20,4),(-6,21,6),(-5,20,3)):
        b.fill(a+i,68,c+j,a+i,68+h,c+j,'andesite' if h<5 else 'tuff')
        b.set(a+i,69+h,c+j,'cobblestone_slab')
    pantry_bank_trees(b,a,c)
    mark(b,'蓬岛西院',a+3,69,c+8)

    # 瀛海仙山，三面环丘，南开水口。
    bank(b,765,616.75,35,30)
    for u,v,rx,rz,h in ((759.75,615.5,10,17,8),(762,613,14,11,12),
                       (765.5,612.5,16,11,14),(769,614,13,13,11),(770.5,618,9,14,7)):
        bank(b,u,v,rx,rz,h)

    a,c = P(765,618)
    yinghai_slope(b,a,c)
    b.fill(a-9,68,c-8,a+9,68,c+9,'grass_block')
    b.fill(a-9,69,c-8,a+9,74,c+9,'air')
    pavilion(b,a,69,c,13,6,1,'blue',base=1,h=7)
    tablet(b,a,75,c+6,'瀛海仙山')
    for side in (-1,1):
        b.fill(a+side*5,70,c-2,a+side*5,70,c+2,'mangrove_slab')
        b.set(a+side*3,74,c+5,'cut_sandstone')
        b.set(a+side*3,73,c+5,LAMP)
    yinghai_roof(b,a,c)
    for u,v,h in ((760,617,18),(769.25,620,20),(762,614,16)):
        tx,tz = P(u,v)
        y = max(i for i in range(65,87) if b.get(tx,i,tz) in (
            'grass_block','dirt','stone','tuff','andesite','cobblestone','mossy_cobblestone'))+1
        tree(b,u,v,h,'willow',y)
    tree(b,762.5,622,11,'apricot')
    for i, j in ((769,622),(772,619.5),(758.5,617.5),(768.5,612)):
        bank(b,i,j,3,3,9,rocky=True)
    passage(b,[(765,619.75),(765,623)],1,68,PAVE,True)
    # 图109六方亭岛的南口。只让出原石阶下部和两边垂带，阶外水深不动。
    b.water(2801,1341,2807,1346)
    quay(b,765,622.75,'s',2)
    mark(b,'瀛海仙山',a,70,c)
    west_islet_span(b,*P(727.5,602.5))
    bridge(b,(751.75,621.5),(754.5,621.5),'jade',0,2,wet=False,flush=True)
    bridge(b,(754.5,621.5),(756,620),'jade',0,2,wet=False,flush=True)
    bridge(b,(756,620),(759.5,620),'jade',0,2,wet=False,flush=True)
    # 《水路复核》所核世界坐标。保护裸图已有水缝，水位以上不挖空。
    b.water(2661,1248,2665,1249)
    b.water(2661,1250,2662,1254)
    b.water(2654,1255,2662,1256)
    b.water(2654,1257,2659,1266)
    b.water(2652,1258,2653,1263)
    b.water(2656,1253,2661,1262)
    b.water(2756,1326,2770,1336)
    b.water(2757,1324,2765,1340)
    for i,j in ((754.5,621.5),(756,620)):
        xx,zz = P(i,j)
        b.fill(xx-1,68,zz-1,xx+1,68,zz+1,'birch_planks')
        b.fill(xx-1,69,zz-1,xx+1,71,zz+1,'air')
    east_islet_rail(b,*P(754.5,621.5))
    passage(b,[(759.5,620),(762,620),(763.5,618)],1,68,PAVE,True)
    yinghai_details(b,a,c)
    # 土岛先撒蕨，后铺院石。仅在值房西侧花带留苔土，清掉踏道上的蕨。
    vx,vz=P(724.5,596)
    for cx,cz,r in ((vx,vz,20),(a,c,27)):
        for i in range(cx-r,cx+r+1):
            for j in range(cz-r,cz+r+1):
                if b.get(i,69,j)!='fern':
                    continue
                under=b.get(i,68,j)
                if under==EDGE and -8<=i-vx<=-4 and -6<=j-vz<=4:
                    b.set(i,68,j,'moss_block')
                elif under in (EDGE,PAVE,'polished_diorite'):
                    b.set(i,69,j,'air')
    pengdao_footholds114(b)
    pengdao_west_court122(b,x,z)
    pengdao_north_rocks122(b,x,z)
    pengdao_ridge_footing138(b)


def pengdao_footholds114(b):
    # 镜中阁南面仍只用中间一处白石水阶。东侧沿旧石身降顶，留立石和树根。
    # 赏舟位与看阁位在同一列，上下差两格。向西借石缝绕行，不动这两处脚面。
    b.set(2730,69,1347,'cobblestone_slab')
    b.set(2731,70,1347,'air')
    b.set(2732,70,1347,'andesite_slab')
    # 杏树西侧翻过原峰，向西错一格接回檐外。踏脚为游戏折算，非另设石梯。
    b.set(2735,71,1345,'mossy_cobblestone_slab')
    b.set(2735,71,1343,'andesite_slab')
    b.set(2735,70,1341,'andesite_slab')
    b.set(2734,70,1341,'air')
    b.set(2734,69,1340,'stone_slab')


def villa(b,u,v,w,d,face='s',roof='juan',bays=3,style='study',floors=1,
          tile='gray',base=1,ground=68,height=7):
    x,z = P(u,v)
    i,j = w//2+1,d//2+1
    if face in 'ew':
        i,j = j,i
    b.land(x-i,z-j,x+i,z+j)
    if ground>68:
        pier(b,x,z,i,j,ground,foot=68)
    hall(b,x,ground+1,z,w,d,bays,floors,roof,tile,style,face,base,height,2)
    return x,z


def link(b, points, y=69, width=5, tile='gray'):
    for p,q in zip(points,points[1:]):
        x,z = P(*p)
        gallery(b,x,y,z,*P(*q),width,tile)


def screen(b, points, y=69, height=5, color='white', tile='gray'):
    for p,q in zip(points,points[1:]):
        x,z = P(*p)
        wall(b,x,y,z,*P(*q),height=height,color=color,tile=tile)


def bank_row(b,x,z,posts,side=0,lower=False):
    """西堤窄院的灰瓦房。u 沿面阔，v 指南，两厢则向院外。"""
    def point(u,v):
        return (x+side*v,z+u) if side else (x+u,z+v)

    def set_at(u,h,v,m):
        a,c=point(u,v)
        b.set(a,h,c,m)

    def fill(u,h,v,t,k,r,m):
        a,c=point(u,v)
        d,f=point(t,r)
        b.fill(a,h,c,d,k,f,m)

    def inward(v):
        if side:
            return 'west' if v*side>0 else 'east'
        return 'north' if v>0 else 'south'

    p=posts[-1]
    e=74 if lower else 75
    along='dark_oak_log[axis='+('z' if side else 'x')+']'
    cross='stripped_spruce_log[axis='+('x' if side else 'z')+']'
    ledge=p if lower else p+1
    fill(-ledge,69,-4,ledge,69,4,EDGE)
    fill(-p,69,-3,p,69,3,STONE)
    # 采用矮台、白灰山面与灰瓦两坡。东西两坡朝外一面用高窗。
    for s in (-1,1):
        fill(s*p,70,-3,s*p,e-1,3,STONE)
        fill(s*p,71,-2,s*p,e-2,2,WHITE)
        fill(s*p,e,-2,s*p,e,2,WHITE)
        set_at(s*p,e+1,0,STONE)
        for d in range(1,5):
            v=s*d
            fill(-p-1,e+(4-d)//2,v,p+1,e+(4-d)//2,v,
                 'deepslate_tile_slab' if d%2==0 else 'deepslate_tiles')
            if d>=2:
                fill(-p,e+(4-d)//2-1,v,p,e+(4-d)//2-1,v,
                     along if d in (2,4) else 'spruce_slab[type=top]')
        fill(-p-1,e-1,4*s,p+1,e-1,4*s,along)
        fill(-p,e-2,3*s,p,e-1,3*s,along)
        for u in posts:
            set_at(u,70,3*s,'andesite')
            fill(u,71,3*s,u,e-2,3*s,'stripped_spruce_log')
            set_at(u,e-2,4*s,'dark_oak_stairs[half=top,facing='+inward(s)+']')
        for a,c in zip(posts,posts[1:]):
            # 两厢缺口通堤，东厢另留一处过堂。五间横房和短穿堂南北对门。
            door=(a<0<c and (not side or s<0)) or (
                side and abs(a+c)==13 and p==13 and (s<0 or (side==1 and a<0)))
            mid=(a+c)//2
            for u in range(a+1,c):
                if door and abs(u-mid)<=1:
                    set_at(u,69,3*s,along)
                    set_at(u,69,5*s,'stone_brick_stairs[facing='+inward(s)+']')
                    if lower:
                        set_at(u,72,3*s,'dark_oak_trapdoor[half=top]')
                    elif not side:
                        set_at(u,72,3*s,'spruce_trapdoor[half=top]')
                else:
                    high=side and s>0
                    fill(u,70,3*s,u,71 if high else 70,3*s,
                         'spruce_planks' if door else STONE)
                    fill(u,72 if high else 71,3*s,u,e-3,3*s,
                         'spruce_fence' if u in (a+1,c-1) else GLASS)
                    if not high and e==75 and not door:
                        set_at(u,72,4*s,'spruce_trapdoor[half=top]')
    fill(-p-1,e+2,0,p+1,e+2,0,'polished_deepslate')
    fill(-p,e+1,0,p,e+1,0,along)
    for s in (-1,1):
        set_at(s*(p+1),e+3,0,'polished_deepslate_slab')
        set_at(s*p,e,0,'spruce_fence')
    for u in posts:
        fill(u,e-1,-3,u,e-1,3,cross)
        for v in (-2,2):
            set_at(u,e-2,v,'spruce_stairs[half=top,facing='+inward(-v)+']')
    # 北厢只从院内入。南长厢以中柱分两段。穿行线两旁设矮隔扇和坐槛。
    if side and p==13:
        fill(0,70,-2,0,73,2,'spruce_planks')
        fill(0,72,-1,0,72,1,'spruce_fence')
    for u in ((-7,7) if side and p==13 else (0,)):
        fill(u,e-1,-2,u,e-1,2,cross)
        set_at(u,e-2,0,LAMP)
        for i in (-1,1):
            post=u+3*i
            set_at(post,70,-2,'spruce_planks')
            fill(post,71,-2,post,72,-2,'spruce_fence')
            fill(post,73,-2,post,73,2,cross)
            set_at(post,70,2,STONE)
            fill(post,71,2,post,72,2,'stripped_spruce_log')
            if not side and lower:
                fill(post+i,70,-2,post+i,70,2,'dark_oak_slab')
                continue
            v=2 if side or i>0 else -2
            end=u+5*i if side else i*12
            # 案、榻、横木格隔只示体量，原屋陈设及使用人未明。
            if side and (u>0 or (not u and side<0)):
                fill(end-i,70,0,end,70,2,'spruce_slab[type=top]')
                set_at(end,71,2,'dark_oak_slab')
            else:
                fill(end,70,v,end-(1 if side else 2)*i,70,v,'dark_oak_slab[type=top]')
                if not side:
                    set_at(end,71,v,'lantern')
                    set_at(end-2*i,71,v,'gray_carpet')
                    fill(end,70,-v,end-2*i,70,-v,'spruce_planks')
                    fill(end,71,-v,end-2*i,71,-v,'spruce_slab')
                    set_at(end-i,70,0,'spruce_stairs[facing='+inward(v)+']')
                    fill(8*i,70,-2,8*i,70,-1,'spruce_planks')
                    fill(8*i,71,-2,8*i,72,-1,'spruce_fence')
                    fill(8*i,73,-2,8*i,73,2,cross)

def hill_square_129(b):
    """样1203北窄院西侧山坳的独立方框，资料588卷首图深色小顶。无名，未按楼或重檐复原。"""
    x,z=2136,1355
    # 南北短出檐，台明顺地分两面接踏。方框内无柱缝可数，不派三间。
    b.fill(x-6,68,z-7,x+6,71,z+7,'dirt')
    b.fill(x-6,72,z-7,x+6,72,z+7,STONE)
    b.fill(x-6,73,z-7,x+6,73,z+7,EDGE)
    b.fill(x-5,73,z-5,x+5,73,z+5,'spruce_planks')
    b.fill(x-7,74,z-8,x+7,86,z+8,'air')
    for s in (-1,1):
        j=z+5*s
        stair='stone_brick_stairs[facing='+('south' if s<0 else 'north')+']'
        for i in range(x-2,x+3):
            b.fill(i,68,z+8*s,i,71,z+8*s,'dirt')
            b.set(i,72,z+8*s,STONE)
            b.set(i,73,z+8*s,stair if abs(i-x)<2 else PAVE)
            if s==1:
                b.fill(i,68,z+9,i,71,z+9,'andesite')
                b.set(i,72,z+9,stair if abs(i-x)<2 else PAVE)
                b.fill(i,73,z+9,i,76,z+9,'air')
        # 两山设槛窗。卷首小顶不署匾，敞开中间，门侧回收槅扇。
        a=x+s*5
        b.fill(a,74,z-4,a,78,z+4,WHITE)
        b.fill(a,74,z-4,a,74,z+4,STONE)
        b.fill(a,75,z-2,a,75,z+2,'stripped_dark_oak_log[axis=z]')
        for k in range(-2,3):
            b.fill(a,76,z+k,a,77,z+k,GLASS if k%2 else 'spruce_fence')
        b.fill(a,79,z-7,a,79,z+7,'spruce_log[axis=z]')
        for u in (-1,1):
            i=x+u*5
            for d in (5,7):
                b.set(i,74,z+s*d,PAVE)
                b.fill(i,75,z+s*d,i,78,z+s*d,'stripped_spruce_log')
            b.fill(x+u*2,74,j,x+u*2,78,j,'stripped_dark_oak_log')
            for t in (3,4):
                i=x+u*t
                b.set(i,74,j,BEAM)
                b.set(i,75,j,'spruce_planks')
                b.fill(i,76,j,i,77,j,GLASS if t==3 else 'dark_oak_fence')
        b.fill(x-5,78,j,x+5,78,j,'stripped_spruce_log[axis=x]')
        for k in (5,7):
            b.fill(x-6,79,z+k*s,x+6,79,z+k*s,'dark_oak_log[axis=x]')
        b.fill(x-5,79,z+3*s,x+5,79,z+3*s,'spruce_log[axis=x]')
        b.set(x,78,z+3*s,LAMP)
        for i in (x-4,x+4):
            b.set(i,78,z+7*s,'dark_oak_stairs[half=top,facing='+('east' if i<x else 'west')+']')
    # 小灰瓦两坡。由下向上以半砖压檐，最外一格花边。
    for d in range(-8,9):
        y=80+(8-abs(d))//2
        if abs(d)<5:
            b.fill(x-5,79,z+d,x+5,79,z+d,'spruce_planks')
        for i in (x-5,x+5):
            if abs(d)<6:
                b.fill(i,80,z+d,i,y-1,z+d,WHITE)
        half=abs(d)%2==0
        for i in range(x-7,x+8):
            trim=abs(i-x)==7
            tile='polished_deepslate' if trim else 'deepslate_tiles'
            slab='polished_deepslate_slab' if trim else 'deepslate_tile_slab'
            b.set(i,y,z+d,slab if half else tile)
            if abs(d)==8:
                b.set(i,79,z+d,'dark_oak_slab[type=top]')
        if d==0:
            b.fill(x-7,y,z,x+7,y,z,'polished_deepslate')
            for i in (x-7,x+7):
                b.set(i,y+1,z,'polished_deepslate_slab')

    # 两图皆见山环与缺口。保留试建山脊地表的起伏，按当地脚面嵌踏石，
    # 平缓处还土，不跨溪，不插院门。各转处的具体走法属推拟。
    # 实装时落地构件周围的自动山面会退向 Y68。沿山路两肩、前后台明足下
    # 分段留土，内高外低。只管本处干土，不引全园等高线，不改坡外路网。
    footing={}
    def shoulder(i,j,h):
        footing[i,j]=h
    def finish():
        soil={}
        for (i,j),h in footing.items():
            reach=h-68+3
            for a in range(i-reach,i+reach+1):
                for c in range(j-reach,j+reach+1):
                    if (a,c) in footing:
                        continue
                    d=hypot(a-i,c-j)
                    spread=1.35+0.38*sin(.31*a+.25*c)
                    level=h-max(0,int((d-spread)/1.17))
                    # 与堂南原路和窄院墙外的低口各隔一行。
                    level=min(level,68+(c-1278)//2,68+2190-a)
                    if a>2115 and c<=1293:
                        level=min(level,68+2125-a+max(0,c-1288))
                    if level>68:
                        soil[a,c]=max(soil.get((a,c),68),level)
        # 同一标高合成短条，转角接实，不用悬空铺板撑坡。
        for (a,c),h in sorted(soil.items()):
            if soil.get((a-1,c))==h:
                continue
            u=a
            while soil.get((u+1,c))==h:
                u+=1
            b.land(a,c,u,c,h)
    for i in range(x-6,x+7):
        for j in range(z-7,z+8):
            shoulder(i,j,72 if j<=1350 else 71)
    for i in range(x-2,x+3):
        shoulder(i,z-8,72)
        shoulder(i,z+8,71)
        shoulder(i,z+9,71)

    def toe(i,j,h,step=None):
        shoulder(i,j,h)
        if h>68:
            b.fill(i,68,j,i,h-1,j,'dirt')
        b.set(i,h,j,'coarse_dirt' if (i+3*j)%5 in (1,3) else 'grass_block')
        b.fill(i,h+1,j,i,max(79,h+4),j,'air')
        if step:
            b.set(i,h,j,'andesite')
            b.set(i,h+1,j,step)
    slab='andesite_slab'
    for j in range(1279,1338):
        h=68+sum(j>=k for k in (1280,1282,1284,1286,1289,1300,1311))-sum(j>=k for k in (1317,1323,1336))
        step=slab if j in (1279,1281,1283,1285,1288,1299,1310,1317,1323,1336) else None
        toe(2115,j,h,step)
        if step and j>1279:
            toe(2116,j,h,step)
    for i in range(2116,2126):
        toe(i,1337,72)
    for j in range(1338,1343):
        toe(2125,j,72)
    for i in range(2126,x+1):
        toe(i,1342,72)
    for j in range(1343,1347):
        toe(x,j,72)
    for j in range(1365,1378):
        toe(x,j,71+(j>=1369),slab if j==1368 else None)
    for i in range(x+1,2191):
        h=72+(2142<=i<=2147)-sum(i>=k for k in (2168,2184,2187,2188))
        step=slab if i in (2141,2148,2168,2184) else None
        if i in (2187,2188):
            step='andesite_stairs[facing=west]'
        toe(i,1377,h,step)
        if step:
            toe(i,1378,h,step)
    finish()


def bank_court(b,x,z):
    """样1203窄院。后两列横屋，东西厢分段。签下短屋与南门从简。"""
    b.land(x-19,z-41,x+19,z+31)
    # 从桥头北上。地形图所示东堤不移，厢房之间另开横路。
    b.fill(x-2,68,z-43,x+2,68,z+30,PAVE)
    b.fill(x-2,69,z-43,x+2,72,z+30,'air')
    b.fill(x-17,68,z-41,x+17,68,z-30,'andesite')
    b.fill(x-17,69,z-41,x+17,71,z-30,'air')
    b.fill(x-1,68,z-41,x+1,68,z-30,PAVE)
    b.fill(x-18,68,z,x+23,68,z+2,PAVE)
    b.fill(x-18,69,z,x+23,71,z+2,'air')
    b.fill(x-5,68,z+8,x+5,68,z+10,PAVE)
    b.fill(x+20,68,z+8,x+23,68,z+10,PAVE)
    # 山墙、南垣落在实砌条基上，避免沿用原草径的低土面。
    for s in (-1,1):
        b.fill(x+2*s,68,z+30,x+18*s,68,z+30,STONE)
        b.fill(x+10*s,68,z+27,x+18*s,68,z+31,STONE)
        b.fill(x+3*s,68,z+32,x+17*s,68,z+32,EDGE)
    # 两横屋间左右墙线断处接院中甬路，不把前后两列并成一座大屋。
    for j in (-30,-29,-28):
        b.fill(x-18,68,z+j,x+18,68,z+j,PAVE if j==-29 else EDGE)
        for side in (-18,18):
            b.set(x+side,68,z+j,STONE)
    # 样1704与1203南口外一对独立小方记。两厢外宽折34格，南距各取八。
    # 只示方形边线，无从定名或定高。东侧让出绕行的堤径。
    b.fill(x+10,68,z+34,x+18,68,z+36,'gravel')
    b.fill(x+16,68,z+36,x+18,68,z+40,'gravel')
    # 桥堍和院前原有堤径之间，只接南门外三格宽的断步。
    b.fill(x-2,68,z+31,x+2,68,z+32,PAVE)
    b.fill(x-1,68,z+33,x+1,68,z+41,PAVE)
    b.fill(x-1,69,z+31,x+1,71,z+41,'air')
    for s in (-1,1):
        a=x+14*s
        b.fill(x+6*s,68,z-16,x+8*s,68,z+29,PAVE)
        b.fill(x+6*s,69,z-16,x+8*s,72,z+29,'air')
        b.fill(x+6*s,68,z+9,x+10*s,68,z+11,PAVE)
        if s==1:
            b.fill(a+4,68,z+9,x+23,68,z+11,PAVE)
            b.fill(a+4,69,z+9,x+23,72,z+11,'air')
        # 北侧尽端是横屋，沿院的两条细线取矮墙。南口中间留通路。
        for v,w in ((z-39,z-31),(z-27,z-16)):
            i=x+18*s
            b.fill(i,69,v,i,69,w,STONE)
            b.fill(i,70,v,i,71,w,WHITE)
            b.fill(i,72,v,i,72,w,'deepslate_tile_slab')
        for v in (z-39,z-16):
            b.fill(x+13*s,69,v,x+18*s,69,v,STONE)
            b.fill(x+13*s,70,v,x+18*s,71,v,WHITE)
            b.fill(x+13*s,72,v,x+18*s,72,v,'deepslate_tile_slab')
        b.fill(x+2*s,69,z+30,a,69,z+30,STONE)
        b.fill(x+2*s,70,z+30,a,71,z+30,WHITE)
        b.fill(x+2*s,72,z+30,a,72,z+30,'deepslate_tile_slab')
        b.set(x+2*s,69,z+30,'andesite')
        b.fill(x+2*s,70,z+30,x+2*s,72,z+30,'stripped_spruce_log')
        b.fill(a-1,68,z+37,a+1,68,z+39,STONE)
        b.fill(a-1,69,z+37,a+1,72,z+39,'air')
        for i in (-1,0,1):
            for j in (-1,0,1):
                mat='polished_diorite' if i*j else EDGE if i or j else 'polished_andesite_slab'
                b.set(a+i,69,z+38+j,mat)
        bank_row(b,a,z-9,(-7,-3,3,7),s)
        bank_row(b,a,z+17,(-13,-9,-4,0,4,9,13),s)
    for s in (-1,1):
        for v in (z+29,z+31):
            b.set(x+2*s,69,v,'polished_andesite_stairs[facing='+('south' if v<z+30 else 'north')+']')
            b.set(x+2*s,72,v,'dark_oak_log[axis=z]')
            b.set(x+s,72,v,'spruce_stairs[half=top,facing='+('east' if s>0 else 'west')+']')
        b.set(x+2*s,71,z+31,LAMP)
        b.set(x+2*s,71,z+29,'dark_oak_trapdoor[facing='+('east' if s==1 else 'west')+',open=true]')
    b.fill(x-2,72,z+30,x+2,72,z+30,'dark_oak_log[axis=x]')
    b.fill(x-3,73,z+29,x+3,73,z+31,'deepslate_tile_slab')
    b.fill(x-3,73,z+30,x+3,73,z+30,'deepslate_tiles')
    for j in (-36,-22):
        bank_row(b,x,z+j,(-13,-8,-3,3,8,13))
    bank_row(b,x,z+11,(-7,-3,3,7),lower=True)


def yingzhou_steps(b):
    """沿现有错位的南河桥加石踏步。只在低一级桥面铺砌，原栏与拱腹不动。"""
    for i,(a,c,d) in enumerate(((2208,1470,1),(2200,1518,-1))):
        face=('south','north')[i]
        for j,offset in enumerate((0,4,9,15)):
            z=c+d*offset
            x=a-d*j
            for u in range(x-2,x+3):
                if b.get(u,68+j,z)==EDGE and b.get(u,69+j,z) in (None,'air'):
                    b.set(u,69+j,z,'stone_brick_stairs[facing='+face+']')


def willow_rooms(b):
    """望瀛洲以西。按样1203三处东西横屋接入折廊。绿柱、朱栏、
    蓝枋与卷棚取图咏第三十景。沿用导览旧名，不为各屋挂额。"""
    # 西屋东头出游廊，先南再东。廊南、廊北两处横格向廊边靠拢。
    # 样1203，西端至望瀛洲廊口分段约 70 比 30，末段南下直入西偏一跨。
    link(b,[(594,600.5),(594,606.5),(613.5,606.5),
            (613.5,610.75),(621.75,610.75),(621.75,617.5)],width=5)
    green='stripped_warped_stem'
    blue='blue_terracotta'

    def three(x,z,w,d,side):
        # side 为向廊或庭院的檐口。西堂及廊南屋出檐廊，廊北屋借东西廊为前檐。
        west=x==2110
        axes=(-w,-4,4,w) if west else (-w,-3,3,w)
        b.land(x-w-1,z-d-1,x+w+1,z+d+1)
        e=roll(b,x,z,70,w,d,3,[],axes=axes,tall=8 if west else 7)
        front=z+(d-3 if west else d)*side
        # 廊南屋后檐临庭。绢本绿柱与槛窗间能看见侧壁，窗扇应在柱后。
        rear=z-(d-2 if x==2140 else d)*side
        for v in (front,rear):
            b.fill(x-w+1,70,v,x+w-1,e-3,v,'air')
            b.fill(x-w,e-2,v,x+w,e-2,v,blue)
            b.fill(x-w,e-1,v,x+w,e-1,v,BEAM)
            for i in axes:
                b.set(x+i,70,v,'polished_diorite')
                b.fill(x+i,71,v,x+i,e-3,v,green)
                b.set(x+i,e-2,v,JADE)
            for a,c in zip(axes,axes[1:]):
                mid=(a+c)//2
                for i in range(a+1,c):
                    u=x+i
                    centre=a<0<c
                    if centre and abs(i)<=1:
                        # 明间净宽三格，开扇向两侧收。
                        b.set(u,e-3,v,'dark_oak_trapdoor[half=top]')
                        if front==v:
                            b.set(u,e-2,v+side,BEAM)
                            b.set(u,e-3,v+side,'blue_wool')
                        continue
                    frame=i==mid or i in (a+1,c-1)
                    b.fill(u,70,v,u,71,v,'mangrove_planks' if centre else 'stone_bricks')
                    b.fill(u,72,v,u,e-4,v,'spruce_fence' if frame else GLASS)
                    b.set(u,e-3,v,'spruce_trapdoor[half=top]')
        for i in axes:
            u=x+i
            b.fill(u,e-1,z-d,u,e-1,z+d,'dark_oak_log[axis=z]')
            if abs(i)<w:
                b.fill(u,e-2,z-d+1,u,e-2,z+d-1,BEAM)
        b.fill(x-w,e-1,z,x+w,e-1,z,'dark_oak_log[axis=x]')
        for s in (-1,1):
            u=x+w*s
            b.fill(u,71,z-1,u,e-3,z+1,WHITE)
            b.fill(u,72,z-1,u,73,z+1,GLASS)
            b.fill(u,74,z-1,u,74,z+1,BEAM)
            b.set(x+5*s,e-2,z,LAMP)
            for i in range(-w+1,w):
                b.set(x+i,e-1,z+s*(d+2),JADE if i%3 else BEAM)
        if west:
            b.fill(x-w,70,z+d,x+w,75,z+d,'air')
            b.fill(x-w,76,z+d,x+w,76,z+d,blue)
            for i in axes:
                b.set(x+i,70,z+d,'polished_diorite')
                b.fill(x+i,71,z+d,x+i,75,z+d,green)
                b.set(x+i,76,z+d,JADE)
                b.set(x+i,75,z+d-1,'cut_sandstone')
            # 敞开东南角的两扇，落在廊心，另留中阶通院。
            b.fill(2119,70,1250,2120,74,1251,'air')
            b.fill(2119,69,1248,2120,69,1251,'spruce_planks')
            b.fill(2108,69,1252,2112,69,1252,'stone_brick_stairs[facing=north]')
            b.fill(2108,69,1236,2112,69,1236,'stone_brick_stairs[facing=south]')
        else:
            # 共廊内侧保留窗前坐槛，外侧不堵门。
            for i in (-1,1):
                for j in range(4,8):
                    a,c=x+j*i,1274-2*side
                    if b.get(a,70,c) in (None,'air'):
                        b.set(a,70,c,'spruce_slab')
            b.fill(x-1,70,1272,x+1,73,1276,'air')
            b.fill(x-1,69,1272,x+1,69,1276,'spruce_planks')
            v=z-(d+2)*side
            step='north' if v>1274 else 'south'
            b.fill(x-2,69,v,x+2,69,v,'stone_brick_stairs[facing='+step+']')

    three(2110,1244,11,6,1)
    three(2140,1281,10,4,-1)
    three(2180,1267,9,4,1)
    # 两厢与西屋都在原有堤上。堂后把南北两条短踏接齐。
    passage(b,[(590,595),(591.5,595.5),(591.5,596.5)],1,68,PAVE)
    b.fill(2109,69,1235,2111,72,1235,'air')
    b.fill(2108,68,1253,2112,68,1255,PAVE)
    # 案、砚与低几只取读书情景，未认定原有器物。东西两次间以木罩分开。
    for a in (2106,2114):
        b.fill(a,70,1239,a,71,1241,'spruce_planks')
        b.fill(a,72,1239,a,74,1241,'spruce_fence')
        b.fill(a,70,1241,a,75,1241,green)
        b.fill(a,75,1239,a,75,1246,'dark_oak_slab[type=top]')
        b.set(a,74,1242,'spruce_trapdoor[half=top]')
    b.fill(2100,70,1239,2105,72,1239,'bookshelf')
    b.fill(2100,73,1239,2105,73,1239,'spruce_slab')
    b.set(2102,70,1240,'lectern[facing=south]')
    b.fill(2101,70,1245,2105,70,1245,'dark_oak_slab[type=top]')
    for a in (2101,2105):b.set(a,70,1245,BEAM)
    b.set(2101,71,1245,'polished_blackstone_pressure_plate')
    b.set(2103,71,1245,'birch_pressure_plate')
    b.set(2105,71,1245,'lantern')
    b.set(2103,70,1243,'spruce_stairs[facing=north]')
    b.fill(2115,70,1239,2120,70,1241,'spruce_planks')
    b.fill(2115,71,1239,2120,71,1241,'cyan_carpet')
    b.fill(2116,71,1239,2118,71,1239,'spruce_slab')
    b.set(2119,71,1241,'dark_oak_slab')
    b.set(2115,71,1241,'flower_pot')

    # 廊南横屋的窗退到檐柱内两格，榻和书格随窗同退。两端让出明间。
    b.fill(2131,70,1281,2136,70,1282,'spruce_slab[type=top]')
    b.fill(2131,71,1281,2136,71,1282,'green_carpet')
    b.set(2135,71,1281,'dark_oak_slab')
    reading_desk(b,2175,70,1265)
    b.fill(2184,70,1269,2188,70,1270,'spruce_slab[type=top]')
    b.fill(2184,71,1269,2188,71,1270,'light_gray_carpet')
    b.set(2187,71,1269,'dark_oak_slab')

    # 图咏中朱栏沿折廊随山回转。让开横屋的门、台阶和各个转折。
    # 只取这段廊的绿柱、朱挂落。按廊线布置，不改其余园中的廊制。
    for i,j,u,v in ((2120,1250,2120,1274),(2120,1274,2198,1274)):
        for h in range(u-i+v-j+1):
            for k in (-2,2):
                a=i+(k if i==u else h)
                c=j+(k if j==v else h)
                if b.get(a,71,c)==RED:
                    b.fill(a,71,c,a,72,c,green)

    def sill(a,c,horizontal):
        if b.get(a,70,c) not in (None,'air'):return
        b.set(a,70,c,FENCE)
        if b.get(a,73,c) in (None,'air') and b.get(a,74,c):
            b.set(a,73,c,'mangrove_trapdoor[half=top]')
        if b.get(a,74,c) in (BEAM,'dark_oak_log[axis=x]','dark_oak_log[axis=z]'):
            b.set(a,74,c,JADE if (a if horizontal else c)%6 else blue)
    for k in (-2,2):
        for v in range(1253,1272):
            if 1261<=v<=1264:continue
            sill(2120+k,v,False)
        for u in range(2124,2196):
            if abs(u-2140)<=2 or abs(u-2180)<=2:continue
            sill(u,1274+k,True)
    for u in (2140,2180):
        b.fill(u-1,68,1270,u+1,68,1278,PAVE)
        v=1271 if u==2140 else 1277
        b.fill(u-1,69,v,u+1,69,v,'stone_brick_stairs[facing='+('south' if u==2140 else 'north')+']')
    # 露天地面与北侧登堂的台基顺坡相接，不把山体凿成一条平路。
    b.fill(2139,69,1269,2141,72,1270,'air')
    b.fill(2179,69,1278,2181,72,1279,'air')

    # 绢本第三十景。南屋的三间檐下可以横走，端头两堵白墙直落灰下碱。
    # 北屋仍共用长廊，按门两边的短朱栏重新分出三间，中间无栏。
    for x,z,w,h in ((2140,1285,10,75),(2180,1276,9,74)):
        b.fill(x-w,70,z,x+w,h-1,z,'air')
        b.fill(x-w,69,z,x+w,69,z,EDGE)
        b.fill(x-w,h,z,x+w,h,z,blue)
        # 画中长青帘卷在梁下，深蓝短帘在其后，挂于明间门扇前。
        if x==2140:
            b.fill(x-w+1,69,z-1,x+w-1,69,z-1,PAVE)
            b.fill(x-w+1,h,z+1,x+w-1,h,z+1,'warped_slab[type=top]')
        else:
            b.fill(x-w+1,h-1,z,x+w-1,h-1,z,'warped_slab[type=top]')
            b.fill(x-1,69,z,x+1,69,z,PAVE)
        for s in (-1,1):
            a=x+s*w
            c=x+3*s
            b.fill(a,70,z,a,71,z,STONE)
            b.fill(a,72,z,a,h-1,z,WHITE)
            b.set(a,h,z,BEAM)
            b.set(c,70,z,'polished_diorite')
            b.fill(c,71,z,c,h-1,z,green)
            b.set(c,h,z,JADE)
            if x==2140:
                b.set(a,71,z-1,STONE)
                b.fill(c,h,z-2,c,h,z-1,'stripped_warped_stem[axis=z]')
                b.set(c,h-1,z-1,'warped_stairs[half=top,facing=north]')
                b.set(c,h,z+1,JADE)
            else:
                # 南面望北时，前栏和后窗之间未见立柱，接续旧坐槛，不让通廊的等距柱割断次间。
                for j in range(4,w):
                    b.set(x+j*s,70,z,FENCE)
                    b.set(x+j*s,70,z-4,'spruce_slab')
                b.fill(x+6*s,71,z-4,x+6*s,73,z-4,'air')
                b.set(c,70,z-4,'air')
                b.set(c,73,z-4,'warped_stairs[half=top,facing=north]')
                b.set(c,73,z-1,'warped_stairs[half=top,facing=north]')
                b.fill(c,74,z-4,c,74,z-1,'stripped_warped_stem[axis=z]')

    # 北屋中心三格承接原有廊口。两处都只收口到外沿，外院地形和水位不变。
    for i in (-2,-1,0,1,2):
        b.set(2180+i,69,1277,('andesite' if i!=1 else 'stone')+'_stairs[facing=north]')
    for x,z in ((2137,1287),(2177,1277),(2183,1277)):
        b.set(x,69,z,'andesite_slab')


def willow_reading(b):
    """图咏三十景的短青帘、平槛格窗、暖色裙板和堂前石踏。
    三屋依晚图错列，不按画面给每座屋添匾。内扇、书格、收卷及榻按用途推拟。"""
    green='stripped_warped_stem'
    # 西堂南檐下的明间，两扇向里折入。次间用红棂分白窗，墙下两层灰砖。
    # 廊南横屋的后檐也朝南看庭院。阶前不搬入碑、石山或新门屋。
    for x,z,w,d,h,m in ((2110,1244,11,6,78,4),(2140,1281,10,4,77,3),
                         (2180,1267,9,4,77,3)):
        front=z+(3 if x==2110 else 2 if x==2140 else d)
        for v in (front,z-d):
            for s in (-1,1):
                for a in range(m+1,w):
                    u=x+s*a
                    # 画中四扇分格和槛窗的木框，白纱处仍可向外看。
                    border=a==m+1 or a==w-1
                    frame=a==(m+w)//2
                    b.set(u,71,v,'stone_bricks')
                    b.fill(u,72,v,u,h-4,v,'brown_stained_glass_pane' if frame else GLASS)
                    b.set(u,h-3,v,'dark_oak_fence' if not border else BEAM)
                    if border:b.fill(u,72,v,u,h-4,v,'stripped_mangrove_log')
                # 明间不占中间三格，槅扇下截与次间灰槛墙有别。
                for i in range(2,m):
                    u=x+s*i
                    b.fill(u,70,v,u,71,v,'stripped_acacia_log')
                    b.fill(u,72,v,u,h-4,v,'mangrove_fence')
                    b.set(u,h-3,v,BEAM)
                    if v==front:
                        b.set(u,71,v+1,'dark_oak_button[face=wall,facing=south]')
                a=x+m*s
                b.set(a,h-2,v,'warped_planks')
            b.fill(x-m+1,h-2,v,x+m-1,h-2,v,'stripped_warped_stem[axis=x]')
        # 短帘挑在明间槅扇前。北屋靠廊，借廊枋收短挑檐。
        if x!=2180:
            b.fill(x-2,h-2,front+1,x+2,h-2,front+1,'dark_oak_log[axis=x]')
        else:
            b.fill(x-1,h-2,front+1,x+1,h-2,front+1,'dark_oak_log[axis=x]')
        b.fill(x-1,h-3,front+1,x+1,h-3,front+1,'blue_wool')
        for s in (-1,1):
            j=x+m*s
            b.fill(j,h-1,z-d,j,h-1,z+d,'dark_oak_log[axis=z]')
            b.fill(j,h,z-2,j,h,z+2,'stripped_dark_oak_log[axis=z]')
            for a in (-2,2):
                if x==2140 and a==2:continue
                b.set(j,h-1,z+a,'stripped_warped_stem')
                b.set(j,h-3,z+a,'dark_oak_stairs[half=top,facing='+('south' if a>0 else 'north')+']')
            # 内门扇垂直于外扇，竖起的花棂下有木裙板。中心保留直路。
            a=x+2*s
            b.fill(a,70,front-1,a,71,front-1,'stripped_acacia_log')
            b.fill(a,72,front-1,a,h-4,front-1,'mangrove_fence')
            b.set(a,h-3,front-1,'spruce_slab[type=top]')
            b.set(a,h-2,front-1,'stripped_dark_oak_log[axis=z]')
            # 山面小窗两边设贴墙木框，上缘短挂落。
            k=x+s*w
            for i in (-2,2):
                b.fill(k,72,z+i,k,74,z+i,'stripped_dark_oak_log')
            b.fill(k,71,z-2,k,71,z+2,'stripped_spruce_log[axis=z]')
            b.set(k,72,z,'brown_stained_glass_pane')
            b.set(k,73,z,'brown_stained_glass_pane')
            b.fill(x-w+1,h,z+2*s,x+w-1,h,z+2*s,'stripped_spruce_log[axis=x]')
        for i in range(-m+1,m):
            if i%2:
                b.set(x+i,h-1,z,'stripped_warped_stem[axis=x]')
    # 西堂檐廊外的柱间青额枋，压住两侧山墙。门外踏步和零星天然石过渡到草坡。
    for a in (2099,2106,2114,2121):
        b.set(a,75,1250,green)
        b.set(a,76,1250,JADE)
        b.fill(a,76,1247,a,76,1249,'stripped_warped_stem[axis=z]')
        b.set(a,75,1248,'warped_stairs[half=top,facing=north]')
    for s in (-1,1):
        b.fill(2110+5*s,74,1247,2110+10*s,74,1247,GLASS)
        for a in (5,8,10):
            b.fill(2110+a*s,72,1247,2110+a*s,74,1247,RED)
        for i in (1,2):
            b.set(2110+i*s,69,1252,'andesite_stairs[facing=north]')
        b.set(2110+3*s,69,1252,'andesite_slab')
    # 两处浅台下的石踏，绢本和刻本都画成短而微偏的石片。
    for i in range(-2,3):
        b.set(2140+i,69,1287,('stone' if i in (0,-2) else 'andesite')+'_stairs[facing=north]')
    # 堂前山脚夹两处小石踏，原观景土坡仍在。基土逐排收边，防合成时阶下悬空。
    b.fill(2110,68,1259,2110,68,1265,'grass_block')
    b.fill(2110,69,1259,2110,69,1265,'air')
    for k,(l,r) in enumerate(((0,1),(0,2),(-1,2),(-1,2),(-2,3),(-3,3),
                              (-3,3),(-4,3),(-4,3),(-5,3),(-4,2),(-2,1),(-1,0))):
        v=1266+k
        for i in range(l,r+1):
            u=2110+i
            raised=(k>=6 and max(l+1,-1-(k-6)//2)<=i<=min(r-1,1))
            b.set(u,69,v,'dirt' if raised else 'grass_block')
            if raised:b.set(u,70,v,'moss_block' if (i+2*k)%4==0 else 'grass_block')
    b.fill(2110,70,1266,2110,70,1271,'air')
    b.set(2110,69,1266,'mossy_stone_brick_stairs[facing=south]')
    b.set(2110,70,1272,'mossy_stone_brick_stairs[facing=south]')

    # 西次间藏书格缩入北壁，两层书架下有木柜，端格立框。
    b.fill(2100,70,1239,2105,70,1239,'spruce_planks')
    b.fill(2100,73,1239,2105,73,1239,'dark_oak_log[axis=x]')
    for i in (2100,2103,2105):
        b.fill(i,70,1239,i,72,1239,'stripped_dark_oak_log')
    for i in (2101,2104):
        b.set(i,70,1240,'spruce_button[face=wall,facing=south]')
    b.set(2102,70,1240,'lectern[facing=south]')
    # 小木罩和两侧收口。中线之外仍可从案前到窗边。
    for a in (2106,2114):
        b.fill(a,75,1241,a,75,1246,'stripped_spruce_log[axis=z]')
        b.set(a,74,1242,'dark_oak_stairs[half=top,facing=north]')
        b.set(a,74,1245,'dark_oak_stairs[half=top,facing=south]')
        b.fill(a,71,1246,a,73,1246,'spruce_fence')
        b.set(a,70,1246,BEAM)
        b.set(a,74,1246,green)
    b.set(2101,70,1245,'stripped_dark_oak_log')
    b.set(2105,70,1245,'stripped_dark_oak_log')
    # 东次间榻的两头置屏，近前设承足窄板。案边依然可以临窗。
    b.fill(2116,70,1242,2118,70,1242,'spruce_slab')
    for a in (2115,2120):
        b.fill(a,71,1239,a,72,1239,'stripped_spruce_log')
        b.set(a,71,1240,'spruce_planks')
        b.set(a,72,1240,'dark_oak_slab')
    b.fill(2116,72,1239,2119,72,1239,'spruce_fence')
    b.set(2119,71,1239,'spruce_slab')
    # 横屋小间内，廊北有桌榻，廊南有窗下小几。挂落和矮隔扇只落在次间尽头。
    for x,z in ((2140,1281),(2180,1267)):
        for s in (-1,1):
            u=x+s*3
            b.fill(u,70,z-3,u,70,z-2,'stripped_spruce_log[axis=z]')
            b.fill(u,71,z-3,u,73,z-2,'spruce_fence')
            b.fill(u,74,z-3,u,74,z+(1 if x==2140 else 3),'dark_oak_slab[type=top]')
            b.set(u,73,z-1,'dark_oak_stairs[half=top,facing=north]')
            b.set(u,74,z-2,'stripped_warped_stem')
    b.fill(2145,70,1282,2149,70,1282,'spruce_planks')
    b.fill(2145,71,1282,2149,71,1282,'bookshelf')
    b.fill(2146,70,1281,2148,70,1281,'dark_oak_slab[type=top]')
    b.set(2148,71,1281,'birch_pressure_plate')
    b.set(2145,70,1281,'stripped_dark_oak_log')
    b.set(2149,70,1281,'stripped_dark_oak_log')
    b.fill(2184,70,1268,2187,70,1268,'spruce_slab')


def willow_passage(b):
    """图咏三十。两横屋间的廊中一跨，两旁短栏，中央通到山脚。
    晚图在两屋间仍有长廊。借画中位置取中间一跨，不另建门屋。
    """
    green='stripped_warped_stem'
    x=2159
    # 南面灰下碱转到廊里，下面短朱栏，上面为透空挂落。北面收入柱间。
    for s in (-1,1):
        z=1274+2*s
        b.fill(x-3,74,z,x+3,74,z,'stripped_warped_stem[axis=x]')
        b.fill(x-1,70,z,x+1,73,z,'air')
        b.fill(x-1,69,z,x+1,69,z,'andesite_stairs[facing='+('north' if s>0 else 'south')+']')
        for t in (-1,1):
            a=x+3*t
            b.set(a,70,z,'polished_diorite')
            b.fill(a,71,z,a,73,z,green)
            b.set(a,74,z,JADE)
            a=x+2*t
            if s>0:
                b.set(a,70,z,FENCE)
                b.set(a,73,z,FENCE)
                b.set(a,69,z,EDGE)
            else:
                b.fill(a,70,z,a,71,z,STONE)
                b.fill(a,72,z,a,73,z,WHITE)
                b.fill(a,70,z+1,a,73,z+1,green)
                b.set(a,74,z+1,'stripped_spruce_log[axis=z]')
            b.set(x+t,73,z,'mangrove_stairs[half=top,facing='+('east' if t>0 else 'west')+']')
        b.set(x,73,z,'mangrove_slab[type=top]')
    b.fill(x-1,69,1273,x+1,69,1275,PAVE)
    # 从南面看，间内门裙有两层深色方心，青帘下沿卷起。原明间保持三格净宽。
    for x,z,h in ((2110,1247,78),(2140,1283,77),(2180,1271,77)):
        for s in (-1,1):
            u=x+2*s
            b.fill(u,70,z,u,71,z,'stripped_acacia_log')
            b.set(u,70,z+1,'dark_oak_button[face=wall,facing=south]')
            b.set(u,71,z+1,'dark_oak_button[face=wall,facing=south]')
            b.set(u,h-3,z,green)
            b.set(x+s,h-3,z+1,'blue_wool')
            b.set(x+s,h-3,z+2,'dark_oak_trapdoor[half=top]')
        b.set(x,h-3,z+1,'blue_wool')
        if x!=2140:b.set(x,h-2,z+2,'spruce_trapdoor[half=bottom]')
        b.fill(x-1,h-2,z+1,x+1,h-2,z+1,'stripped_warped_stem[axis=x]')


def yingzhou_bends(b):
    """折廊四个转角。两条檐相接，外角合脊，内角落沟，撤去廊心柱。"""
    green='stripped_warped_stem'
    for x,z,s,t in ((2120,1274,-1,1),(2198,1274,1,-1),
                    (2198,1291,-1,1),(2231,1291,1,-1)):
        # i、j 正向为外檐，负向分别接两条来廊。
        b.fill(x-2,69,z-2,x+2,69,z+2,STONE)
        b.fill(x-2,70,z-2,x+2,74,z+2,'air')
        for i in range(-3,4):
            for j in range(-3,4):
                u,v=x+i*s,z+j*t
                r=max(i,j) if max(i,j)>=0 else min(-i,-j)
                if max(abs(i),abs(j))<3:b.set(u,74,v,'spruce_slab[type=top]')
                b.set(u,75,v,'deepslate_tile_slab' if r==3 else 'deepslate_tiles')
                b.set(u,76,v,('polished_deepslate','deepslate_tile_slab','air','air')[r])
        for i in (-2,2):
            for j in (-2,2):
                u,v=x+i*s,z+j*t
                b.set(u,70,v,'polished_diorite')
                b.fill(u,71,v,u,73,v,green)
                b.set(u,74,v,JADE)
            b.fill(x-1,74,z+i*t,x+1,74,z+i*t,'stripped_warped_stem[axis=x]')
            b.fill(x+i*s,74,z-1,x+i*s,74,z+1,'stripped_warped_stem[axis=z]')
        for i in range(-1,2):
            for u,v in ((x+2*s,z+i),(x+i,z+2*t)):
                b.set(u,70,v,FENCE)
                b.set(u,73,v,'mangrove_trapdoor[half=top]')
                b.set(u,74,v,'blue_terracotta' if not i else JADE)
        # 内角两道枋下的短托。临湖端距亭再留一个通岸的开口。
        b.set(x-s,73,z-2*t,'dark_oak_stairs[half=top,facing='+('west' if s>0 else 'east')+']')
        b.set(x-2*s,73,z-t,'dark_oak_stairs[half=top,facing='+('north' if t>0 else 'south')+']')
    # 新折处露出石脚，廊下不留草径。上一段末盏留在角梁下。
    b.fill(2196,68,1272,2200,68,1293,STONE)
    b.fill(2195,68,1289,2195,68,1294,STONE)
    b.fill(2196,68,1294,2200,68,1294,STONE)
    b.set(2198,74,1274,'dark_oak_log[axis=z]')
    b.set(2198,73,1274,LAMP)
    # 堂东原有的石踏。亭北踏道随东侧收头的柱间另排。
    for k in (-1,1):
        for v in range(1261,1265):
            x=2120+2*k
            if b.get(x,71,v) not in (green,RED):
                b.fill(x,70,v,x,72,v,'air')
                b.set(x+k,69,v,'stone_brick_stairs[facing='+('west' if k>0 else 'east')+']')

    # 图咏三十景，短横廊外角小跨，两道朱格间透绿柱。檐柱须落到白础，
    # 不使通用廊在转折处重出一根近柱。七跨中含两头的转角，端跨从角柱算。
    # 《澡身浴德》绢本的朱色上挂较栏心浅。两端出短托，枋下留透空，
    # 上下不再使用相同的实心红块。长短跨和踏步处共用同一道线。
    def screen(offset,span,horizontal):
        if offset in (1,span-1):
            face=('west' if offset==1 else 'east') if horizontal else ('north' if offset==1 else 'south')
            return 'mangrove_stairs[half=top,facing='+face+']'
        return 'mangrove_trapdoor[half=top]' if span%2==0 and offset==span//2 else 'mangrove_slab[type=top]'

    for x,z,s,t in ((2198,1291,-1,1),(2231,1291,1,-1)):
        for i in (-1,0,1):
            b.set(x+2*s,73,z+i,screen(i+2,4,False))
            b.set(x+i,73,z+2*t,screen(i+2,4,True))

    def run(middle,axes,lamps,along_x=False):
        def at(p,d):
            return (p,middle+d) if along_x else (middle+d,p)
        tie='dark_oak_log[axis='+('z' if along_x else 'x')+']'
        for a,c in zip(axes,axes[1:]):
            for p in range(a+1,min(c+1,axes[-1])):
                post=p==c
                step=middle==2231 and 1303<p<1308
                for d in range(-1,2):
                    x,z=at(p,d)
                    b.set(x,73,z,'air')
                    b.set(x,74,z,tie if post else 'spruce_slab[type=top]')
                if p in lamps:
                    x,z=at(p,0)
                    b.set(x,74,z,tie)
                    b.set(x,73,z,LAMP)
                for k in (-1,1):
                    face=(('north' if k<0 else 'south') if along_x else
                          ('west' if k<0 else 'east'))
                    x,z=at(p,2*k)
                    b.set(x,69,z,'polished_diorite' if post else EDGE)
                    b.set(x,74,z,JADE if post else 'blue_terracotta')
                    if post:
                        b.set(x,70,z,'polished_diorite')
                        b.fill(x,71,z,x,73,z,green)
                        i,j=at(p,k)
                        b.set(i,73,j,'dark_oak_stairs[half=top,facing='+face+']')
                    else:
                        b.fill(x,70,z,x,72,z,'air')
                        centre=p==(a+c)//2
                        b.set(x,73,z,screen(p-a,c-a,along_x))
                        if p-a==1 or p==c-1:
                            b.set(x,74,z,'stripped_warped_stem[axis='+('x' if along_x else 'z')+']')
                        if step:
                            b.set(x+k,69,z,'stone_brick_stairs[facing='+('west' if k>0 else 'east')+']')
                        else:
                            b.set(x,70,z,RED if centre else FENCE)
                    # 绢本横廊南面出台，折向方亭后两侧石沿在踏步处收头。
                    if (along_x and k>0) or (middle==2231 and p<1318 and not step):
                        i,j=at(p,3*k)
                        if not post:b.set(x,69,z,'cut_sandstone')
                        b.set(i,69,j,'polished_diorite' if post else 'smooth_stone_slab[type=top]')
    run(2198,(1276,1282,1289),(1282,))
    run(1291,(2200,2206,2212,2217,2223,2229),(2206,2212,2217,2223),True)
    run(2231,(1293,1298,1303,1308,1313,1319),(1298,1308,1313))
    # 西南转角两边各出一格。以浅石束角，白沿压在赭黄石心之外。
    for x in range(2195,2201):
        b.set(x,69,1294,'polished_diorite' if x in (2195,2200) else 'smooth_stone_slab[type=top]')
    b.fill(2195,69,1289,2195,69,1293,'smooth_stone_slab[type=top]')
    b.fill(2197,69,1293,2199,69,1293,'cut_sandstone')
    # 横廊白沿沿外角再转南，石帮在白沿下。末端抵亭基，东西踏步处断开。
    b.fill(2234,69,1288,2234,69,1293,'smooth_stone_slab[type=top]')
    b.set(2234,69,1288,'polished_diorite')
    b.fill(2229,69,1288,2233,69,1288,'smooth_stone_slab[type=top]')
    b.fill(2233,69,1290,2233,69,1292,'cut_sandstone')
    for i in range(2195,2229):
        b.set(i,68,1294,'sandstone' if i%3 else 'cut_sandstone')
    for j in range(1288,1317):
        for i in (2228,2234):
            if (i==2228 and j<1295) or 1303<j<1308:continue
            b.set(i,68,j,'sandstone' if j%3 else 'cut_sandstone')
    # 西北角借用亭柱，末跨直入亭内。
    b.fill(2230,70,1317,2232,73,1319,'air')
    b.fill(2230,69,1317,2232,69,1319,STONE)


def yingzhou_square(b,x,z):
    """样1203、1704的西偏廊口，绢本三十景的绿柱、朱栏、蓝枋、灰攒尖。
    方亭及旁石分开。岸台取《乾隆御品圆明园》275 页文字，不摹图243的三屋。"""
    green='stripped_warped_stem'
    blue='blue_terracotta'
    # 廊脚高 70，东侧原观水点高 69。明间开口接半级踏步。
    b.fill(x-6,69,z-6,x+6,69,z+6,EDGE)
    b.fill(x-5,69,z-5,x+5,69,z+5,PAVE)
    b.fill(x+7,69,z-1,x+7,69,z+1,'polished_diorite_stairs[facing=west]')
    # 南面栏前留一格檐下窄路，不让南来的堤路断头。
    b.fill(x-1,69,z+7,x+1,69,z+7,'polished_diorite_stairs[facing=north]')
    for s in (-1,1):
        b.fill(x+7,68,z+2*s,x+12,68,z+2*s,PAVE)
        rail(b,x+7,z+s*7,x+12,z+s*7,69,'diorite_wall',5)
        b.set(x+6,69,z+s*6,'polished_diorite')
    # 《乾隆御品圆明园》275 页文字分记月台和沿湖石栏。月台两侧之外，
    # 顺现有堤面接到第一道降坡，在坡顶收一小段。铺宽、分段推拟，不外伸入水。
    b.fill(x+13,68,z-2,x+20,68,z+2,PAVE)
    b.fill(x+13,69,z-2,x+20,69,z+2,'air')
    b.fill(x+21,69,z-5,x+25,69,z+5,'air')
    b.fill(x+21,68,z-5,x+25,68,z+5,EDGE)
    b.fill(x+21,68,z-4,x+24,68,z+4,PAVE)
    for s in (-1,1):
        b.fill(x+13,68,z+s*2,x+20,68,z+s*2,EDGE)
        b.set(x+20,68,z+s*3,EDGE)
        b.set(x+20,69,z+s*3,'air')
        for j in (2,5):
            b.set(x+25,69,z+s*j,'polished_diorite')
            b.set(x+25,70,z+s*j,'smooth_stone_slab')
    for j in (-4,-3,-1,0,1,3,4):
        b.set(x+25,69,z+j,'diorite_wall')
    # 东口宽三格。北面从西柱间进廊。其余三面依绢本转回，栏内有坐槛。
    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
        hor=dx==0
        along='x' if hor else 'z'
        def q(i,r=5):
            return (x+dx*r+abs(dz)*i,z+dz*r+abs(dx)*i)
        for i in range(-5,6):
            u,v=q(i)
            door=(dx==1 and abs(i)<2) or (dz==-1 and -4<=i<=-2)
            if not door:b.set(u,70,v,FENCE)
            else:b.fill(u,70,v,u,73,v,'air')
            b.set(u,75,v,blue)
            b.set(u,76,v,'stripped_dark_oak_log[axis='+along+']')
            a,c=q(i,6)
            b.set(a,76,c,'warped_planks' if i%2 else JADE)
            if abs(i) in (3,4) and not door:
                b.set(u,74,v,'warped_slab[type=top]')
        for i in ((-5,-1,3,5) if dz==-1 else (-5,-3,3,5)):
            u,v=q(i)
            b.set(u,70,v,'polished_diorite')
            # 绢本角柱内的绿细柱收窄，给侧向望湖留视线。接廊处留整柱。
            b.fill(u,71,v,u,74,v,'warped_fence' if abs(i)==3 and dz!=-1 else green)
            b.set(u,75,v,JADE)
            a,c=q(i,6)
            b.set(a,75,c,'warped_stairs[half=top,facing='+{
                (1,0):'west',(-1,0):'east',(0,1):'north',(0,-1):'south'}[dx,dz]+']')
    # 开榭内沿用原题位置。正中挂灯会挡住自湖边看匾的视线。
    tablet(b,x-5,75,z,'望瀛洲','east')
    for i in (-1,1):
        # 西北角让出三格净口，南岸沿栏坐槛不折入廊中。
        for j in (-1,1):
            if i>0 or j>0:b.set(x+4*i,70,z+4*j,'spruce_slab')
            b.set(x+5*i,76,z+5*j,green)
            b.set(x+6*i,76,z+6*j,JADE)
        b.fill(x-5,76,z+i*3,x+5,76,z+i*3,'stripped_dark_oak_log[axis=x]')
        b.fill(x+i*3,77,z-5,x+i*3,77,z+5,'stripped_warped_stem[axis=z]')
    b.fill(x-2,70,z+4,x+2,70,z+4,'spruce_slab')
    for i in (-2,2):b.set(x+i,70,z+4,'stripped_mangrove_log[axis=x]')
    b.fill(x-4,70,z-1,x-4,70,z+1,'dark_oak_slab')
    # 绢本方亭南檐为一、三、一格心的朱栏，前两根细柱落在栏间。
    # 压顶白石、黄褐色台帮与四角浅石分层。东口按旧观水路线留通。
    for s in (-1,1):
        for i in range(-5,6):
            if s>0 and abs(i)<=1:continue
            b.set(x+6*s,68,z+i,'sandstone' if i%3 else 'smooth_sandstone')
        for i in (-5,-4,-3,-2,2,3,4,5):
            b.set(x+i,68,z+6*s,'sandstone' if i%3 else 'smooth_sandstone')
        for i in (-6,-5,5,6):
            b.set(x+6*s,68,z+i,'polished_diorite')
        # 朱栏横走，三处栏心借旧木槛衬托。低处透空，不挡南阶外侧过道。
        b.set(x+2*s,70,z+5,FENCE)
        b.set(x+2*s,70,z+4,'stripped_mangrove_log[axis=z]')
        b.set(x+s,70,z+5,FENCE)
        b.set(x+4*s,70,z+5,FENCE)
        b.set(x+4*s,70,z+4,'spruce_stairs[facing=south]')
        b.set(x+s,70,z+4,'spruce_stairs[facing=south]')
        b.set(x+3*s,74,z+5,'warped_planks')
        b.fill(x+3*s,75,z+4,x+3*s,75,z+5,'stripped_warped_stem[axis=z]')
        # 蓝枋上挂绿板，方顶下将四角短头收在柱线上。
        for i in (-1,1):
            b.set(x+4*s,75,z+5*i,'blue_terracotta')
            b.set(x+5*s,75,z+4*i,'blue_terracotta')
            b.set(x+4*s,76,z+4*i,'stripped_warped_stem')
            b.set(x+4*s,75,z+4*i,'warped_stairs[half=top,facing='+('east' if s>0 else 'west')+']')
    # 内檐井口。两道十字梁分在边间，中央留空看到由四角收起的斜梁。
    for s in (-1,1):
        b.fill(x-3,78,z+s*3,x+3,78,z+s*3,'stripped_warped_stem[axis=x]')
        for i in (-3,3):
            b.set(x+i,77,z+3*s,'cut_sandstone')
            b.set(x+i,76,z+3*s,JADE)
            b.set(x+i,75,z+3*s,'warped_slab[type=top]')
        b.fill(x+s*3,78,z-2,x+s*3,78,z+2,'dark_oak_log[axis=z]')
        b.fill(x-2,79,z+2*s,x+2,79,z+2*s,'dark_oak_log[axis=x]')
        b.fill(x+s*2,79,z-1,x+s*2,79,z+1,'dark_oak_log[axis=z]')
    # 斜脊收至方形宝顶，四角举翘。逐格相交，半瓦下有垫层。
    for i in range(-8,9):
        for j in range(-8,9):
            r=max(abs(i),abs(j))
            d=abs(abs(i)-abs(j))
            if r==8 and d>1:continue
            half=(10,8,6,4,3,2,1,0,0)[r]
            lift=max(0,r-5-d)
            half+=lift+int(d==0)
            h=77+half//2
            tile='polished_deepslate' if d==0 else 'deepslate_tiles'
            if half%2==0:tile='polished_deepslate_slab' if d==0 else 'deepslate_tile_slab'
            if h>77:
                b.set(x+i,h-1,z+j,'deepslate_tiles')
            if d==0 and 2<=r<=4:b.set(x+i,h-2,z+j,'stripped_dark_oak_log')
            b.set(x+i,h,z+j,tile)
    b.set(x,81,z,'polished_deepslate')
    b.set(x,82,z,'polished_deepslate')
    # 宝顶分收座、细颈与平方盖，顶上没有另加圆珠。
    b.set(x,83,z,'polished_andesite')
    b.set(x,84,z,'andesite_wall')
    b.set(x,85,z,'smooth_stone_slab')


def yingzhou_kunlun(b,x,z):
    """原址旧影及移存两面照。圆首直身，座面在身旁各退一格成浅槽。
    两书对正背的判断相反，两侧都做中拱与回波，不指认刻字面。
    """
    b.fill(x-1,68,z-3,x+1,68,z+3,EDGE)
    b.fill(x-1,69,z-3,x+1,69,z+3,'polished_diorite')
    b.fill(x,70,z-3,x,70,z+3,'calcite')
    for s in (-1,1):
        # 两端内凹，外沿较薄。图上深色只作阴影，槽中不蓄水。
        b.set(x,70,z+2*s,'polished_andesite_slab')
        for i in (-1,1):
            u=x+i
            rise='north' if s>0 else 'south'
            fall='south' if s>0 else 'north'
            b.set(u,69,z+s,'calcite')
            b.set(u,70,z+s,'polished_diorite_stairs[facing='+rise+']')
            b.set(u,69,z+2*s,'calcite')
            b.set(u,70,z+2*s,'polished_diorite_stairs[facing='+('east' if i>0 else 'west')+']')
            b.set(u,69,z+3*s,'calcite')
            b.set(u,70,z+3*s,'polished_diorite_stairs[facing='+fall+']')

        b.set(x+s,69,z,'polished_diorite')
        b.set(x+s,70,z,'calcite')
    # 近照石身约高出石座1.9个身宽，缩成三格宽、五格半高。
    b.fill(x,71,z-1,x,75,z+1,'calcite')
    b.set(x,75,z-1,'polished_diorite_stairs[facing=south]')
    b.set(x,75,z+1,'polished_diorite_stairs[facing=north]')
    b.set(x,76,z,'polished_diorite_slab')


def yingzhou_foot141(b,a,c):
    """望瀛洲。旧照与移存照对读，保留石心、石身与两槽。
    较深的内线取阴影。岸上卧石只取层次，距栏和步距按旧岸高差拟合。"""
    x,z=a-9,c+6
    # 两面俱有中拱，分不清旧刻朝向。拱脊内退半格，外脊从两端下探又回挑。
    for s in (-1,1):
        u=x+s
        inward='east' if s<0 else 'west'
        b.set(u,69,z,'calcite')
        b.set(u,70,z,'polished_andesite_stairs[half=top,facing='+inward+']')
        for t in (-1,1):
            up='north' if t>0 else 'south'
            out='south' if t>0 else 'north'
            b.set(u,69,z+t,'polished_andesite_stairs[half=top,facing='+inward+']')
            b.set(u,70,z+t,'diorite_stairs[facing='+up+']')
            b.set(u,69,z+t*2,'polished_diorite')
            b.set(u,69,z+t*3,'diorite_stairs[half=top,facing='+up+']')
            b.set(u,70,z+t*3,'diorite_stairs[facing='+out+']')
    # 山侧仍留原地平。月台栏脚出露浅石，其外下退两层。
    # 图咏三十景中低石成簇，间有平滩。不将澄虚榭的下船踏跺移到亭前。
    # 行由北而南，列由里至外。大写在上一级，点号保持原状。
    ledge={'a':'andesite_slab','m':'mossy_cobblestone_slab',
           's':'stone_slab','t':'tuff','k':'andesite','r':'mossy_cobblestone'}
    for j,row in enumerate((
            '.......m','......as','A...m..a','M..Trm..',
            '...Kms..','S...a...','.M..m..s','..K..amt',
            '..TAm..a','..KM....','..RM...m','..A.m..r',
            '...Ta..m','....m...','..MA.s..','..TA..mm',
            '..KA...m','..TKm...','..AM....','...Sa..a',
            '..M.m..r','.A..a..m','.S..m...','M..M..sa',
            '....m..m'),-14):
        for i,k in enumerate(row,26):
            if k=='.':continue
            b.set(a+i,68 if k.isupper() else 67,c+j,ledge[k.lower()])


def yingzhou_rock_shelves146(b):
    """《澡身浴德》方亭东北石峰以北的两处卧石。只占原干地，树下留土肩。"""
    # 北肩压低，横向错开两片；中间断一洼。竖向行列从北往南。
    # 凝灰岩、斑苔和转面是据画意拟色，平面、高差就原坡，未据图设埠头。
    stone={'a':'andesite','m':'mossy_cobblestone','t':'tuff','s':'stone'}
    cap={'a':'andesite_slab','m':'mossy_cobblestone_slab','s':'stone_slab'}
    # 从岸顶向滩面低一层，留住原来两道地形线之间的狭肩。
    b.land(2260,1277,2263,1284,67)
    for z,row in enumerate(('..ms..','.ata..','sAmm..','tMast.',
                            '.tAma.','..sAt.','mSaa..','.ms...'),1277):
        for x,k in enumerate(row,2259):
            if k=='.':continue
            b.set(x,67,z,stone[k.lower()])
            if x==2259:
                b.set(x,68,z,stone[k])
            elif k.isupper():
                b.set(x,68,z,cap[k.lower()])
    # 背后为岸肩，朝湖另有退低的薄片。保持干滩原高，外梢不伸进水中。
    b.land(2264,1277,2267,1284,66)
    for j,row in enumerate(('.m..','ta..','asm.','Mtat','a.sm','.a..'),1278):
        for i,k in enumerate(row,2264):
            if k=='.':continue
            b.set(i,66,j,stone[k.lower()])
            if k.isupper() or (i,j) in ((2264,1279),(2265,1281),(2266,1280)):
                b.set(i,67,j,cap['m' if k=='M' else 'a'])
            if i==2267:b.set(i,65,j,'tuff')
    # 长片压在短片之前。低处仍见原滩，不沿直线砌一堵石墙。
    for x,z,s in ((2261,1278,'tuff'),(2262,1278,'andesite_slab'),
                  (2261,1280,'mossy_cobblestone'),(2260,1281,'tuff'),
                  (2261,1282,'stone_slab'),(2262,1283,'andesite_slab')):
        b.set(x,68,z,s)
    # 主峰北侧。主峰脚下已有卧石，靠湖面几片横挑，后根收进原草岸。
    # 水边第一列干地不变高，前缘止在 X2267。各列石脚下接原土。
    b.land(2262,1300,2266,1300,67)
    b.land(2266,1301,2266,1301,67)
    b.land(2267,1301,2267,1303,67)
    for z,row in enumerate(('aaams..','msttaa.','.....tm','......a'),1300):
        for x,k in enumerate(row,2261):
            if k=='.':continue
            b.set(x,67,z,stone[k.lower()])
            if z==1300 and x in (2262,2263,2264):
                b.set(x,68,z,cap['m' if x==2263 else 'a'])
            elif x<=2265:
                b.set(x,68,z,stone[k.lower()])
    for x,z in ((2262,1301),(2265,1301),(2264,1301)):
        b.set(x,69,z,'andesite_slab' if x!=2265 else 'mossy_cobblestone_slab')
    for z in range(1301,1307):
        b.set(2267,65,z,'andesite' if z%3 else 'tuff')
        if z<=1303:b.set(2267,66,z,'mossy_cobblestone' if z==1302 else 'tuff')


def yingzhou_south_ledge155(b):
    """方亭南山嘴。早画所见是错开的低石，与亭东北双峰隔开，不接成埠头。"""
    # 山脚往东先下到脚高68的肩，再下到67的滩，沿用原来转向的岸线。
    # 两级各锁定原土面；水边只在干地最后一列包脚，不向福海加占一格。
    for z0,z1,inner,lower,edge in (
            (1336,1336,2261,2264,2267),(1337,1346,2260,2264,2267),
            (1347,1347,2259,2264,2267),(1348,1353,2259,2263,2266),
            (1354,1357,2259,2264,2266),(1358,1359,2259,2263,2266)):
        b.land(inner,z0,lower-1,z1,67)
        b.land(lower,z0,edge,z1,66)
    # 从北往南。上片后退，前片临湖低伸。两者间收一段浅坳，留出土肩。
    stone={'a':'andesite','t':'tuff','m':'mossy_cobblestone','s':'stone'}
    cap={'a':'andesite_slab','m':'mossy_cobblestone_slab','s':'stone_slab'}
    rows=(
        ('....','.m..'),('..m.','am.s'),('.mas','Sa.m'),('AATm','Asm.'),
        ('sAa.','asm.'),('mm..','.m..'),('..am','a..m'),('...s','Am.a'),
        ('.m..','s..a'),('.....','....'),('....','..m.'),('...a','.aa.'),
        ('..as','msa.'),('.ma.','a.m.'),('m..s','sa..'),('AAms','SAm.'),
        ('sATa.','asm'),('..ma.','ma.'),('.....','a..'),('.....','...'))
    for z,(upper,lower) in enumerate(rows,1338):
        edge=2267 if z<1348 else 2266
        for h,row,start in ((67,upper,edge+1-len(lower)-len(upper)),(66,lower,edge+1-len(lower))):
            for x,k in enumerate(row,start):
                if k=='.':continue
                base=stone[k.lower()]
                b.set(x,h,z,base)
                b.set(x,h+1,z,base if k.isupper() else cap[k])
                if x==edge:b.set(x,65,z,'tuff' if z%3 else 'andesite')
    # 沿水看两片低崖之间的缺口。缺口半格出水，下面仍是整石，保留湖床和水面。
    for x,z,k in ((2267,1341,'a'),(2267,1342,'s'),(2267,1343,'m'),
                  (2267,1347,'m'),(2266,1347,'a'),(2266,1348,'a'),
                  (2266,1351,'s'),(2266,1352,'a'),(2266,1356,'m')):
        b.set(x,65,z,stone[k])
        b.set(x,66,z,cap[k])


def yingzhou_edge167(b):
    """望瀛洲，廊台在岸上。绢本见白边、浅赭台帮与束角，廊口踏步仍用原宽。"""
    # 廊外沿原来用上半砖，地面至沿底露半格空缝。以方亭同色实帮接到柱脚。
    # 留白石压角和柱线，将短横廊内外转角一并收完，不移动栏、柱和通岸口。
    def face(x,z,corner=False):
        if b.get(x,69,z)=='smooth_stone_slab[type=top]':
            b.set(x,69,z,'polished_diorite' if corner else 'smooth_sandstone')
    for x in range(2196,2229):
        face(x,1294,x==2228)
    for z in range(1289,1294):
        face(2195,z,z==1289)
    for x in range(2229,2234):
        face(x,1288,x==2229)
    for x,start in ((2228,1295),(2234,1289)):
        for z in range(start,1318):
            face(x,z,z==1317)
        # 两道踏步下原是草皮。实石承踏，外口的束边止于平地。
        b.fill(x,68,1304,x,68,1307,'smooth_stone')

    # 方亭东口、南口顺原有踏宽收白边。早画不载现有两踏的垂带，
    # 只以齐地边石表达内外界线，不在踏步两旁竖起高帮或外拓入湖。
    for side in (-2,2):
        b.set(2240,69,1324+side,'polished_diorite')
        b.set(2241,68,1324+side,'polished_diorite')
        b.set(2234+side,69,1330,'polished_diorite')
        b.set(2234+side,68,1331,'polished_diorite')

    # 双峰南余脉。按岩片收尖，留开草肩和水边两条旧脚路。
    b.set(2263,68,1313,'andesite_slab')
    # 画中可见薄片接岸，水下岩根仅为工艺推拟。沿原床换面，不填水，
    # 不沿整条岸线砌墙。第一片向东递短，第二片隔泥滩随床落低一格。
    for z,m in ((1301,'tuff'),(1302,'andesite'),(1304,'andesite'),
                (1305,'tuff'),(1306,'stone')):
        b.set(2268,64,z,m)
    b.set(2269,64,1302,'tuff')
    b.set(2269,64,1303,'andesite')
    for z,m in ((1310,'andesite'),(1311,'tuff'),(1312,'stone'),
                (1316,'tuff'),(1317,'andesite'),(1318,'tuff')):
        b.set(2267,65,z,m)
        if z in (1311,1312,1317):
            b.set(2268,64,z,m)
    b.set(2269,63,1311,'andesite')


def yingzhou_toes183(b):
    """《澡身浴德》廊外低汀。按原陆肩分段收足，不让水纹变成长堤。"""
    # 北片顺背石向东收薄。双峰以南，横片在浅坳两侧各落半级。
    b.set(2264,67,1280,'andesite_slab')
    b.set(2263,66,1280,'tuff')
    b.set(2267,66,1341,'andesite_stairs[facing=north]')
    b.set(2267,66,1343,'mossy_cobblestone_stairs[facing=south]')
    b.set(2267,66,1347,'mossy_cobblestone_stairs[facing=north]')

    # 双峰脚外仅两列石顶露土。原高和路面照旧，南一列仍露土坎。
    b.land(2267,1307,2267,1308,67)
    for z,root,face in ((1307,'tuff','andesite'),(1308,'andesite','mossy_cobblestone')):
        b.set(2267,67,z,'andesite')
        b.set(2267,66,z,face)
        b.set(2267,65,z,root)

    # 水下无丈尺。只在现有石舌下面与相邻的湖床换材。
    # 由岸内向湖，首格在岸下，后续为原床顶。中间有几列砾泥不动。
    rock={'t':'tuff','a':'andesite','s':'stone'}
    for x,z,run in ((2267,1281,'tat'),(2267,1282,'as'),
                    (2267,1302,'t'),(2267,1305,'a'),(2267,1307,'ts'),
                    (2267,1340,'ta'),(2267,1341,'a'),(2267,1342,'st'),
                    (2267,1345,'ta'),(2266,1351,'ast'),(2266,1354,'ta')):
        for i,k in enumerate(run):
            b.set(x+i,64,z,rock[k])


def yingzhou_plinth146(b,x,z):
    """方亭白沿、束角与暖色台帮。绢本画出层次，转角宽度按方块转译。"""
    # 旧黄石在 Y68，与土岸齐平。将沿边黄石显露到阶侧，露柱下白角。
    # 完整的板顶仍为脚高70，东、南踏步和北面三格廊口不占。
    for s,t in ((0,1),(1,0),(-1,0),(0,-1)):
        for j in range(-6,7):
            if abs(j)<=1 and (s>0 or t>0):continue
            if t<0 and -6<=j<=0:continue
            a,c=x+6*s+j*abs(t),z+6*t+j*abs(s)
            if abs(j) in (5,6):
                b.set(a,69,c,'polished_diorite')
            else:
                b.set(a,69,c,'smooth_sandstone')
    # 两段旧石栏的端柱下加白色压脚。内收处用同色窄边沿原铺面折回，
    # 保留栏头外两道绕行口，不把亭前石栏绕成封闭的院子。
    for s in (-1,1):
        for h in (7,12):
            b.set(x+h,68,z+7*s,'polished_diorite')
        for i in range(3,7):
            b.set(x+12,68,z+i*s,EDGE if i==6 else 'polished_diorite')
        b.set(x+13,68,z+2*s,'polished_diorite')
        b.set(x+20,68,z+2*s,'polished_diorite')
        b.set(x+21,68,z+5*s,'polished_diorite')
        for j in (2,5):
            b.set(x+25,68,z+s*j,'polished_diorite')


def yingzhou_shore(b,x,z):
    """绢本三十景与御制诗刻本同见方亭东北、折廊以东的岸石。
    只按画面保留高低相倚的轮廓。确切位置与道咸留存情况不详。"""
    # 高石留在草岸，避开现有水面和向东望湖的开口。
    for j,row in enumerate(('001100','013210','023331','012110','111201',
                            '025420','036630','024510','112100','010000'),-5):
        for i,k in enumerate(row,-2):
            n=int(k)
            if not n:continue
            u,v=x+i,z+j
            for h in range(n):
                stone=('tuff','andesite','stone','andesite','tuff')[(2*i+j//2+h//3)%5]
                b.set(u,69+h,v,stone)
            if n in (1,3,5) and (i+j)%2:
                b.set(u,68+n,v,'andesite_slab' if n>1 else 'mossy_cobblestone_slab')
            if n==6 and i==0:
                b.set(u,74,v,'andesite_stairs[facing=east]')
    # 绢本的主峰收尖，北峰约及其六成。朝湖下方另有矮肩，隙中见暗苔。
    b.set(x+1,75,z+1,'andesite_slab')
    b.set(x+1,74,z+1,'tuff')
    b.set(x+1,74,z+2,'air')
    b.set(x+1,73,z+2,'andesite_stairs[facing=north]')
    b.set(x,73,z+2,'tuff')
    b.set(x+1,73,z+1,'tuff')
    b.set(x+1,73,z,'andesite_stairs[facing=south]')
    b.set(x+1,72,z,'andesite')
    b.set(x+2,72,z+1,'mossy_cobblestone_stairs[facing=west]')
    b.set(x+2,71,z+1,'tuff')
    b.set(x+2,71,z+2,'andesite_slab')
    b.set(x+2,70,z+2,'andesite')
    b.set(x,71,z-3,'tuff')
    b.set(x,72,z-3,'mossy_cobblestone_slab')
    b.set(x+1,72,z-3,'andesite_stairs[facing=south]')
    b.set(x+2,72,z-3,'andesite_slab')
    b.set(x+2,71,z-3,'tuff')
    b.set(x+1,71,z-3,'tuff')
    b.set(x+2,70,z-2,'andesite')
    b.set(x+2,71,z-2,'mossy_cobblestone_slab')
    b.set(x+1,70,z+3,'tuff')
    b.set(x+1,71,z+3,'mossy_cobblestone_slab')
    for i,j in ((2,1),(2,0),(3,-1),(3,0),(2,-4),(3,-3),(1,3),(1,4)):
        if b.get(x+i,69,z+j) and b.get(x+i,69,z+j)!='air':
            b.set(x+i,69,z+j,'mossy_cobblestone')

    # R105。绢本第三十景有临水横卧石，主峰侧面另有小尖。
    # 不沿用《接秀山房》画角的另一组山亭。两峰和贴廊的草坡仍在原位。
    for i,j,h,s in ((-1,2,71,'andesite_stairs[facing=north]'),
                    (-1,3,70,'mossy_cobblestone_slab'),
                    (0,3,70,'tuff'),(0,3,71,'andesite_stairs[facing=north]'),
                    (0,4,69,'andesite_slab'),(2,3,69,'tuff'),
                    (2,3,70,'mossy_cobblestone_slab'),(2,2,69,'andesite'),
                    (3,1,69,'andesite_slab'),(3,2,69,'mossy_cobblestone_slab'),
                    (3,-3,69,'andesite_slab'),(3,-2,69,'tuff'),
                    (3,-2,70,'mossy_cobblestone_slab')):
        b.set(x+i,h,z+j,s)
    # 依次为高岸、石间浅坳、外侧窄石舌。保持观石位高度，
    # 收尖只落在旧干滩内。过脚处取半高，不作规整砌阶。
    b.land(x+8,z-2,x+12,z+2,67)
    # 从高处向水边读。大写处有突肩，减号为浅出露的半石。
    rock={'a':'andesite','t':'tuff','m':'mossy_cobblestone','s':'stone','c':'cobblestone'}
    for j,row in enumerate(('..am','maTmt','ttaa-','masm-','atma-',
                            'tam--','mat-m','..a-t'),-4):
        for i,k in enumerate(row,3):
            if k=='.':continue
            if k=='-':
                b.set(x+i,68,z+j,'andesite_slab' if j%2 else 'mossy_cobblestone_slab')
            else:
                b.set(x+i,68,z+j,rock[k.lower()])
                if k.isupper():b.set(x+i,69,z+j,'mossy_cobblestone_slab')
    for j,row in enumerate(('amtat','acmta','atmas','mttsa','amtma'),-2):
        for i,k in enumerate(row,8):
            b.set(x+i,67,z+j,rock[k])
    # 留出北、南绕行和回看两峰的缺口。外梢在最后一列干石上止。
    for j in (-3,3):
        for i in (8,9,10):
            b.set(x+i,68,z+j,'mossy_cobblestone_slab' if (i+j)%3==0 else 'andesite_slab')
    b.set(x+11,68,z+3,'tuff')
    b.set(x+11,68,z-3,'tuff')
    for i,j,stone in ((10,-2,'tuff'),(11,-2,'andesite_slab'),
                      (9,-2,'mossy_cobblestone_slab'),(11,-1,'andesite_slab'),
                      (8,2,'andesite_slab'),(10,2,'mossy_cobblestone_slab')):
        b.set(x+i,68,z+j,stone)
    b.land(x+13,z-1,x+13,z+1,66)
    for j,m in ((-1,'tuff'),(0,'andesite'),(1,'stone')):
        b.set(x+13,66,z+j,m)
        b.set(x+13,67,z+j,'andesite_slab' if j==0 else 'mossy_cobblestone_slab')


def _side_rooms_128(b,x,z,f,axes,d,front,doors,*,porch=False,square=False):
    """山脚附屋的格数逐座传入。f 是室内脚高。长向随图，前檐朝院。"""
    side=front=='e'
    w=axes[-1]
    def xy(i,j):
        return (x+j,z+i) if side else (x+i,z-j)
    def put(i,j,h,s):
        a,c=xy(i,j)
        b.set(a,h,c,s)
    def fill(i,j,h,u,v,k,s):
        a,c=xy(i,j)
        m,n=xy(u,v)
        b.fill(a,h,c,m,k,n,s)
    along='z' if side else 'x'
    across='x' if side else 'z'
    tx='stripped_dark_oak_log[axis='+along+']'
    tz='spruce_log[axis='+across+']'
    post='stripped_spruce_log'
    tile='deepslate_tiles'
    lip='deepslate_tile_slab'
    rim='polished_deepslate'
    lead=2 if porch else 0
    end=d+lead
    e=f+6
    if f>70:fill(-w-1,-d-1,68,w+1,end+1,f-3,'andesite')
    fill(-w-1,-d-1,f-2,w+1,end+1,f-2,STONE)
    fill(-w-1,-d-1,f-1,w+1,end+1,f-1,EDGE)
    fill(-w,-d,f-1,w,d,f-1,'spruce_planks')
    fill(-w-1,-d-1,f,w+1,end+1,e+7,'air')
    for i in (-w,w):
        fill(i,-d,f,i,d,e-2,WHITE)
        fill(i,-d,f,i,d,f,STONE)
        for j in (-1,0,1):
            fill(i,j,f+2,i,j,f+3,GLASS if j else 'dark_oak_fence')
    for j in (-d,d):
        for a,c in zip(axes,axes[1:]):
            mid=(a+c)//2
            for i in range(a+1,c):
                if j==d and mid in doors and abs(i-mid)<=1:
                    continue
                fill(i,j,f,i,j,f+1,BEAM if j==d else WHITE)
                put(i,j,f+1,'spruce_planks' if j==d else EDGE)
                for y in (f+2,f+3):
                    put(i,j,y,'spruce_fence' if (i-a)%3==1 else GLASS)
            fill(a,j,e-2,c,j,e-2,'stripped_oak_log[axis='+along+']')
    # 前廊下踏出两道独立石阶，背墙不按通用屋式再开一门。
    for mid in doors:
        if not square:
            for i in range(mid-1,mid+2):
                if f>=71:
                    fill(i,end+2,68,i,end+2,f-2,PAVE)
                else:
                    put(i,end+2,f-2,PAVE)
                put(i,end+2,f-1,'stone_brick_stairs[facing='+('west' if side else 'south')+']')
                fill(i,end+2,f,i,end+2,f+3,'air')
        for i in (mid-2,mid+2):
            fill(i,d,f,i,d,f+3,post)
            fill(i,d-1,f,i,d-1,f+3,'spruce_planks')
    for j in ((-d,d,end) if porch else (-d,d)):
        fill(-w,j,e-1,w,j,e-1,tx)
        for i in axes:
            fill(i,j,f,i,j,e-2,post)
            put(i,j,f,'polished_diorite')
            put(i,j,e-2,BEAM)
    for i in axes:
        fill(i,-d-1,e-1,i,end+1,e-1,tz)
    if square:
        # 方屋里两进以中柱和横枋分进深，两道向东的开口都通回廊。
        fill(-w,0,e-1,w,0,e-1,tx)
        fill(0,0,f,0,0,e-2,post)
        put(0,0,f,'polished_diorite')
    for i in (-w+1,w-1):
        fill(i,-d+1,f,i,-d+3,f,'spruce_slab')
    for i in doors:
        fill(i,-d,e-1,i,end,e-1,tz)
        put(i,d-1,e-2,LAMP)

    # 灰瓦两坡。封实两山至脊，檐下按柱列挑檩。
    for j in range(-d-2,end+3):
        st=min(d+2+j,end+2-j)
        h=e+st//2
        for i in range(-w-1,w+2):
            if abs(i)==w and -d<j<d:
                fill(i,j,e,i,j,h,WHITE)
            if st and st%2==0:
                put(i,j,h-1,tile)
            put(i,j,h,(tile if st%2 else lip) if abs(i)<w+1 else (rim if st%2 else 'polished_deepslate_slab'))
    h=e+(2*d+lead+4)//4
    for i in range(-w-1,w+2):
        put(i,lead//2,h,rim)
        put(i,lead//2,h+1,rim if abs(i)==w+1 else 'polished_deepslate_slab')


def _lane_wall_128(b,x,z,u,v,f,gate_at=None):
    """一线单墙。门洞只在西堤小院的两屋转角留出。"""
    dx,dz=int(x<u),int(z<v)
    for k in range(u-x+v-z+1):
        i,j=x+k*dx,z+k*dz
        a=abs(j-gate_at) if gate_at else 99
        b.fill(i,68,j,i,f-1,j,STONE)
        b.fill(i,f,j,i,f+6,j,'air')
        if a<=2:
            b.set(i,f-1,j,EDGE)
            if a==2:b.fill(i,f,j,i,f+3,j,'stripped_dark_oak_log')
            b.set(i,f+3,j,BEAM)
            b.set(i,f+4,j,'polished_deepslate')
            b.set(i,f+5,j,'deepslate_tile_slab')
            for d,face in ((1,'west'),(-1,'east')):
                b.set(i+d,f+4,j,'deepslate_tile_stairs[facing='+face+']')
        else:
            b.set(i,f,j,EDGE)
            b.fill(i,f+1,j,i,f+2,j,WHITE)
            b.set(i,f+3,j,'deepslate_tiles')
            b.set(i,f+4,j,'deepslate_tile_slab')


def bridge_foot_court_128(b):
    """样1203，望瀛洲南河桥以南。两翼短屋向内，西坡另有小纵框。"""
    # 北面靠冈，旧敞厅在东。进院从两屋西南隅的小门，避开旧台与桥道。
    b.fill(2166,68,1535,2187,69,1554,'dirt')
    b.fill(2166,70,1535,2187,70,1554,'coarse_dirt')
    b.fill(2166,71,1535,2187,82,1554,'air')
    b.fill(2166,70,1549,2179,70,1551,PAVE)
    b.fill(2167,70,1544,2171,70,1549,'andesite')
    b.fill(2166,70,1536,2186,70,1538,'grass_block')
    b.fill(2183,70,1539,2186,70,1551,'grass_block')
    _side_rooms_128(b,2163,1542,72,(-6,0,6),3,'e',(3,))
    _side_rooms_128(b,2178,1556,72,(-9,-3,3,9),3,'n',(0,))
    _lane_wall_128(b,2166,1535,2187,1535,71)
    _lane_wall_128(b,2187,1536,2187,1552,71)
    # 退西翼台明一角，避免正好在门柱内侧多出一级。
    b.set(2167,71,1549,'air')
    b.set(2167,70,1549,EDGE)
    _lane_wall_128(b,2166,1548,2166,1553,71,1550)
    _lane_wall_128(b,2167,1553,2168,1553,71)
    # 肩石及院脚。沿山侧上到独屋檐下，土面分两次升起。
    _side_rooms_128(b,2122,1574,74,(-9,-3,3,9),3,'e',(0,))
    def way(x,z,y,s):
        if y>69:b.fill(x,68,z,x,y-2,z,'dirt')
        b.set(x,y-1,z,s)
        b.fill(x,y,z,x,76 if 2158<=x<=2165 and z==1549 else 83,z,'air')
    for x in range(2145,2166):
        for z in range(1549,1552):
            way(x,z,71,'andesite' if z==1550 else 'coarse_dirt')
    for z in range(1552,1576):
        for x in range(2145,2148):
            way(x,z,71,'coarse_dirt' if x!=2146 else PAVE)
    for x in range(2128,2145):
        for z in range(1573,1576):
            y=71+int(x<2143)+int(x<2132)
            way(x,z,y,'andesite' if z==1574 else 'coarse_dirt')
            if x in (2143,2132):b.set(x,y,z,'andesite_slab')
    # 南屋向山下退一级。干岸小径止于旧路前，不切入已验的绕台石路。
    for x in range(2166,2189):
        for z in range(1561,1564):
            way(x,z,70,'grass_block' if z!=1562 else 'coarse_dirt')
    for z in range(1552,1561):
        for x in range(2163,2166):
            way(x,z,71 if z<=1557 else 70,'coarse_dirt')
            if z==1558:b.set(x,70,z,'andesite_slab')
    for x in range(2163,2166):
        for z in range(1561,1564):way(x,z,70,'coarse_dirt')
    for x in range(2189,2197):
        for z in range(1561,1564):
            way(x,z,69,'coarse_dirt')
            if x==2189:b.set(x,69,z,'andesite_slab')


def western_walk(b):
    """澄虚榭北过桥。按样1203分置晚期小院与更北的读书堂、折廊及方亭。"""
    # 道光河图只留外框。晚图两横房以南，分段设厢。
    x,z=P(616.5,639.5)
    bank_court(b,x,z)
    hill_square_129(b)
    # 园路从东侧绕院，北接方亭。行路处不落檐柱。
    passage(b,[(616,655),(616.5,650),(622.5,648),(622.5,631),(622.5,621)],1)
    passage(b,[(620,589),(617,596),(612,600),(609,602)],1)
    # 临湖一端廊向南折。《昔日的夏宫》第102页载方亭、昆仑石。
    villa(b,592,581,23,11,'s','juan',3,'study',base=2)
    passage(b,[(592,583),(590,589),(590,595)],1)
    willow_rooms(b)
    willow_reading(b)
    willow_passage(b)
    yingzhou_bends(b)
    for u,v,h in ((588.5,604,16),(589,593,15),(606,610,15),(617.5,615.5,18)):
        tree(b,u,v,h,'willow')
    a,c=P(622.5,619)
    b.land(a-9,c-7,a+13,c+8)
    b.fill(a-8,68,c-7,a+12,68,c+8,EDGE)
    yingzhou_square(b,a,c)
    yingzhou_kunlun(b,a-9,c+6)
    yingzhou_shore(b,a+20,c-19)
    yingzhou_foot141(b,a,c)
    yingzhou_rock_shelves146(b)
    yingzhou_plinth146(b,a,c)
    yingzhou_south_ledge155(b)
    yingzhou_edge167(b)
    # 与河床相邻的散石在 dryfeet65 中待坡脚凝定后再安放。
    mark(b,'望瀛洲',a+8,69,c)
    yingzhou_bank_room_134(b)
    yan_hua_terrace(b,*P(616.75,676.5))


def yingzhou_bank_room_134(b):
    """样1203、书00005462。窄院与东岸小构隔一弯山。屋向南北长，
    临湖有窄带，两端短出。三小跨、前廊、踏步和山形高度均为推拟。
    """
    # 山脚线收在既有绕院路以东。上端肩宽，屋后收窄，南端向西回卷。
    # 岸房两端留空，南侧在低口接回原有东西穿堂，没有另穿院墙。
    for z in range(1347,1441):
        mid=2238.2+1.25*sin((z-1350)*.113)+1.3*cos((z-1350)*.057)
        if z>1416:
            mid=2238.7+1.4*sin(.25*(z-1421))
        mid=max(2237.8,min(2240.2,mid))
        peak=max(5.1-hypot(0,(z-1372)*.16),3.6-abs(z-1397)*.13,
                 2.8-abs(z-1428)*.24)
        for x in range(2236,2247 if z<1380 else 2242):
            if 1414<=z<=1418 or (1387<=z<=1405 and x>=2241):
                continue
            seam=.56*sin(.87*x-.36*z)+.31*cos(1.26*z+.43*x)
            h=round(68+peak-abs(x-mid)*.89+seam)
            if h<=68:
                continue
            h=min(h,69+(x-2236),69+min(abs(z-1414),abs(z-1418))) if z>=1408 else min(h,69+(x-2236))
            for y in range(66,h+1):
                mat='dirt'
                if y==h:
                    mat='moss_block' if (x+z//3)%5==1 else 'grass_block'
                if seam>.47 and x>=mid and y>=h-1:
                    mat=('stone','tuff','andesite','mossy_cobblestone')[(x+y//2+z//3)%4]
                b.set(x,y,z,mat)
    # 以西院两厢的外宽为参照，纵屋带廊约十格。平台压在干岸，不从水上出挑。
    dark='dark_oak_log'
    post='stripped_spruce_log'
    bx='stripped_dark_oak_log[axis=x]'
    bz='stripped_dark_oak_log[axis=z]'
    tile='deepslate_tiles'
    lip='deepslate_tile_slab'
    rim='polished_deepslate'
    b.fill(2241,66,1388,2251,68,1404,'andesite')
    b.fill(2241,69,1388,2251,69,1404,STONE)
    b.fill(2241,70,1388,2251,70,1404,PAVE)
    b.fill(2242,70,1389,2248,70,1403,'spruce_planks')
    b.fill(2241,71,1388,2251,80,1404,'air')
    # 东檐下纵向通廊。矮槛两端收在山面，靠墙的格扇留上下横披。
    for z in range(1389,1404):
        r=z-1396
        for x in (2242,2248):
            if x==2248 and abs(r)<=1:
                continue
            b.set(x,71,z,STONE if x==2242 else 'dark_oak_planks')
            b.fill(x,72,z,x,75,z,WHITE if x==2242 else post)
            if (x==2248 and abs(r) in (3,4,5,6)) or (x==2242 and abs(r) in (0,1,4,5)):
                b.fill(x,73,z,x,74,z,GLASS if abs(r)!=4 else 'spruce_fence')
                b.set(x,72,z,bz)
                b.set(x,75,z,'warped_planks')
        b.set(2251,71,z,'spruce_fence')
        b.set(2251,72,z,'dark_oak_trapdoor[facing=east]')
    # 两端皆有居中短出。借作石踏，不把小框各另算一亭。
    for s in (-1,1):
        z=1396+s*7
        for x in (2242,2243,2247,2248):
            b.fill(x,71,z,x,76,z,WHITE if x in (2242,2248) else post)
            b.set(x,71,z,EDGE)
        b.fill(2244,75,z,2246,75,z,bx)
        b.fill(2244,76,z,2246,76,z,'warped_planks')
        b.fill(2249,71,z,2250,71,z,'spruce_fence')
        for x in (2243,2247):
            b.set(x,74,z+s,'spruce_trapdoor[open=true,facing='+('south' if s<0 else 'north')+']')
        for j in range(2,7):
            v=z+s*j
            h=71-j//2
            # 从堂外往低地依次为70.5、70、69.5、69、69。
            if j==6:
                h=69
            b.fill(2243,66,v,2247,h-1,v,'andesite')
            b.fill(2243,h-1,v,2247,h-1,v,EDGE if j<6 else 'gravel')
            b.fill(2243,h,v,2247,h+3,v,'air')
            if j in (2,4):
                b.fill(2244,h,v,2246,h,v,'polished_andesite_slab')
            for x in (2243,2247):
                if j<5:
                    b.set(x,h,v,'polished_andesite' if j%2==0 else 'polished_andesite_slab')
    for z in (1389,1394,1398,1403):
        for x in (2242,2248,2251):
            b.fill(x,71,z,x,76,z,post if x!=2251 else dark)
            b.set(x,71,z,'polished_diorite')
            b.set(x,76,z,JADE)
        b.fill(2242,77,z,2251,77,z,bx)
        b.set(2252,77,z,bx)
        b.set(2251,76,z,'cut_sandstone')
        for x in (2243,2247):
            if z in (1389,1403):
                b.set(x,76,z,bx)
                continue
            b.set(x,76,z,'dark_oak_stairs[half=top,facing='+('west' if x==2243 else 'east')+']')
    for x in (2242,2248,2251):
        b.fill(x,77,1388,x,77,1404,bz)
        b.fill(x,78,1388,x,78,1404,'dark_oak_planks')
    b.fill(2243,78,1390,2247,78,1402,'spruce_planks')
    for z in (1391,1401):
        b.set(2245,77,z,bx)
        b.set(2245,76,z,LAMP)
    for z in (1389,1403):
        b.fill(2243,78,z,2250,78,z,bx)
        b.fill(2244,79,z,2249,79,z,WHITE)
        b.fill(2245,80,z,2248,80,z,WHITE)
        b.fill(2246,81,z,2247,81,z,bx)
    # 低灰瓦两坡，檐线过前廊。山尖封护，博风随坡逐皮回折。
    for x in range(2240,2254):
        d=min(x-2240,2253-x)
        y=78+(0,0,1,1,2,3,4)[d]
        for z in range(1387,1406):
            end=min(z-1387,1405-z)
            if d==0:
                b.set(x,y,z,lip if end>0 else rim)
                b.set(x,y-1,z,'spruce_slab[type=top]')
            else:
                b.set(x,y-1,z,bz if end<=1 else 'spruce_planks')
                b.set(x,y,z,rim if end==0 or d==6 else tile)
            if d==6:
                b.set(x,y+1,z,lip if end else rim)
    # 封严后檐头，檐下通长横木收住两面门窗。
    for x in (2242,2248):
        for z in range(1390,1403):
            if z not in (1394,1398):
                b.set(x,76,z,bz)
    # 台帮底部在高差较大的东南角以散石接岸，水线留空。
    for z in range(1393,1404):
        h=67+int(z in (1394,1398,1399,1402))
        for y in range(66,h+1):
            b.set(2252,y,z,('tuff','andesite','mossy_cobblestone','stone')[(z+y//2)%4])
    # 东向开敞口，留南北行走净空。廊下暗灯、靠背及槛窗为尺度推拟。
    b.fill(2248,75,1395,2248,75,1397,bz)
    for z in (1391,1401):
        b.set(2250,77,z,bz)
        b.set(2250,76,z,LAMP)
    for s in (-1,1):
        z=1396+5*s
        for j in range(-1,2):
            b.set(2243,71,z+j,'spruce_stairs[facing=west]')
    # 不穿山拉直旧径。窄带北接原草地，南沿山脚回到绕院路。
    for z in (*range(1375,1383),*range(1410,1418)):
        for x in range(2244,2247):
            b.fill(x,66,z,x,67,z,'dirt')
            b.set(x,68,z,'gravel' if x==2245 else 'coarse_dirt')
            b.fill(x,69,z,x,71,z,'air')
    for z in (1415,1416,1417):
        for x in range(2236,2245):
            b.fill(x,66,z,x,67,z,'dirt')
            b.set(x,68,z,'andesite' if (x+z)%5==0 else 'gravel')
            b.fill(x,69,z,x,71,z,'air')

            if x==2239:
                b.set(x,69,z,'andesite')
            elif x in (2238,2240):
                b.set(x,69,z,'andesite_slab')


def yan_hua_terrace(b,x,z):
    """《澡身浴德》湖边敞厅。旧台范围不动，南北上台的直阶靠水侧。"""
    trim='polished_diorite'
    b.land(x-12,z-15,x+11,z+15)
    pier(b,x,z,10,14,72,'cobblestone',68)
    # 画中石心不通缝，浅色压面与角部成框。只处理台基露出的面。
    blocks=('terracotta','dripstone_block','granite','terracotta','dripstone_block','terracotta','granite')
    for s in (-1,1):
        for y in range(69,73):
            for i in range(-10,11):
                mat=trim if y==72 or abs(i)==10 else blocks[((i+y//2)//2+3*y)%7]
                b.set(x+i,y,z+s*14,mat)
            for j in range(-13,14):
                mat=trim if y==72 else blocks[((j+2*y)//3+4*y)%7]
                b.set(x+s*10,y,z+j,mat)
        # 台阶双侧窄白带和木栏。临湖一列与敞厅山面的开口衔接。
        face='north' if s>0 else 'south'
        for k in range(4):
            v=z+s*(15+k)
            h=72-k
            b.fill(x+3,68,v,x+9,h-1,v,STONE)
            b.fill(x+4,h,v,x+8,h,v,'polished_diorite_stairs[facing='+face+']')
            for i in (3,9):
                b.set(x+i,h,v,trim)
                b.set(x+i,h+1,v,'spruce_stairs[facing='+face+']' if k else 'spruce_planks')
        for j in range(10,15):
            for i in (3,9):
                b.set(x+i,73,z+s*j,'spruce_fence')
        b.fill(x+4,68,z+s*19,x+8,68,z+s*19,PAVE)
        b.fill(x+4,69,z+s*19,x+8,70,z+s*19,'air')
    # 同台柱脚，三间四缝，西、东长面都只留槛栏。保持内额与旧登记站。
    cols=(-7,2,8)
    for j in range(-10,11):
        b.fill(x-7,72,z+j,x+8,72,z+j,PAVE)
        for i in (-7,8):
            b.set(x+i,73,z+j,'spruce_fence')
        if abs(j)==10:
            b.fill(x-7,73,z+j,x+3,73,z+j,'spruce_fence')
        if j not in (-10,-4,4,10):
            continue
        for i in cols:
            if i==2 and abs(j)!=10:
                continue
            b.set(x+i,73,z+j,trim)
            b.fill(x+i,74,z+j,x+i,79,z+j,'stripped_oak_log')
        b.fill(x-7,79,z+j,x+8,79,z+j,'dark_oak_log[axis=x]')
    for i in cols:
        b.fill(x+i,79,z-10,x+i,79,z+10,'dark_oak_log[axis=z]')
    for j in (-4,4):
        for i in (-5,6):
            b.set(x+i,78,z+j,LAMP)
    bath_roof(b,x,z,10,7,81,main=True)
    # 檐内四道横梁下分出三间。内额留在纵枋，旧墙牌位置不动。
    for j in (-10,-4,4,10):
        for i in (-7,8):
            k=i+(1 if i<0 else -1)
            b.set(x+i,78,z+j,'stripped_spruce_log')
            b.set(x+k,78,z+j,'oak_stairs[half=top,facing='+('west' if i<0 else 'east')+']')
        b.fill(x-7,80,z+j,x+8,80,z+j,'dark_oak_log[axis=x]')
    tablet(b,x+2,79,z,'溪山罨畫','east')


def chengxu_landing(b,x,z):
    """榭东踏道。保留原台平面和水边落脚标高。区分浅石台沿、红踏与赭色下座。"""
    # 绢本朱踏居中，贴阶外侧见完整红帮。下座略宽，伸出一级。
    # 绢本下座露脚。岸砌止于台沿，四角原木脚间交还水与旧床，座板和踏面不移。
    b.fill(x,61,z-5,x+2,65,z+5,STONE)
    b.fill(x,66,z-5,x+7,69,z+5,'air')
    b.fill(x,66,z-5,x+2,68,z+5,STONE)
    b.fill(x,68,z-5,x+1,68,z+5,EDGE)
    b.fill(x+1,68,z-4,x+1,68,z+4,'polished_granite')
    for side in (-5,5):
        b.set(x+2,68,z+side,'polished_diorite')
    # 上段两进，每进一整一半。下段用木色作转接，九格可上下船。
    for k in (2,3,4):
        h=69-k//2
        b.fill(x+k,66,z-4,x+k,h-1,z+4,'polished_granite')
        if k%2==0:
            b.fill(x+k,h,z-4,x+k,h,z+4,'polished_granite_stairs[facing=west]')
    b.fill(x+3,65,z-5,x+7,65,z+5,'oak_planks')
    b.fill(x+5,66,z-5,x+5,66,z+5,'oak_planks')
    b.fill(x+6,66,z-4,x+6,66,z+4,'oak_stairs[facing=west]')
    for side in (-5,5):
        b.fill(x+3,66,z+side,x+7,66,z+side,'oak_planks')
        for i in (3,7):
            b.fill(x+i,61,z+side,x+i,65,z+side,'stripped_spruce_log')


def bath_roof(b,x,z,w,d,e,*,main=False):
    """图咏三十，正榭卷棚下另有山面小檐，翼屋卷棚两头露山。e 是檐口高度。"""
    def put(i,y,j,mat):
        if main:
            b.set(x+j,y,z+i,mat)
        else:
            b.set(x+i,y,z+j,mat)
    # 用两列半瓦放缓中部圆脊，山尖下露出三角木面。
    grades=(0,0,1,2,3,5,7,9,10,10) if main else (0,0,1,2,4,6,6)
    for i in range(-w-2,w+3):
        for j in range(-d-2,d+3):
            depth=d+2-abs(j)
            side=w+2-abs(i)
            slope=grades[depth]
            if main and side<=2:
                slope=min(slope,2*side)
            tip=max(0,3-side-depth)
            rim=side==0 if not main else side==3 and slope>=4
            h=slope+tip+int(rim)
            y=e+h//2
            if y>e:
                put(i,y-1,j,'deepslate_tiles')
            if side==2 and not main:
                for a in range(e,y-1):
                    put(i,a,j,'stripped_oak_log' if a>e else 'oak_planks')
            if main and side==3:
                for a in range(e,y-1):
                    put(i,a,j,WHITE if a>e+1 else BEAM)
            if rim or (main and side<=2 and depth==side):
                put(i,y,j,'polished_andesite' if h%2 else 'polished_andesite_slab')
            else:
                put(i,y,j,'deepslate_tiles' if h%2 else 'deepslate_tile_slab')
            if depth==0 or side==0:
                put(i,e-1,j,'dark_oak_planks')
            elif depth==1 or side==1:
                put(i,e-1,j,'spruce_planks')
            elif i in ((-w,-4,4,w) if main else (-w,-5,3,w)) or abs(j)==d:
                put(i,e-1,j,'dark_oak_log[axis=%s]'%('x' if (abs(j)==d)^main else 'z'))
            else:
                put(i,e-1,j,'birch_planks')
            # 朱黄木作外沿压青色檐枋，山面沿用同一条收边。
            if depth==1 or side==1:
                pos=i if depth==1 else j
                put(i,e-2,j,'cut_sandstone' if abs(pos) in (4,w) else 'blue_terracotta')


def bath_sash(b,x,z,dx,dz,axes,top,*,entry=(),open_view=()):
    """柱间用矮砖槛、薄窗、横披和木框。门扇收在两侧，次间可留打开的窗心。"""
    for start,end in zip(axes,axes[1:]):
        for k in range(start+1,end):
            a,c=x+k*dx,z+k*dz
            mid=abs(2*k-start-end)
            edge=min(k-start,end-k)
            if k in entry:
                b.fill(a,71,c,a,top-3,c,'air')
            else:
                b.set(a,71,c,STONE)
                b.set(a,72,c,'spruce_trapdoor[half=bottom]' if k in open_view else 'polished_andesite')
                batten=edge==1 or mid==0 or (end-start>6 and mid==4)
                for h in range(73,top-2):
                    if k in open_view:
                        mat='air'
                    elif batten or h==74:
                        # 绢本窗心分上下扇。细横档在开窗口止住。
                        mat='oak_fence'
                    else:
                        mat=GLASS
                    b.set(a,h,c,mat)
            b.set(a,top-2,c,'spruce_trapdoor[half=top]')
            b.set(a,top-1,c,'dark_oak_planks')
    for k in axes:
        a,c=x+k*dx,z+k*dz
        b.fill(a,71,c,a,top-2,c,'stripped_oak_log')
        b.set(a,71,c,'polished_diorite')
        b.set(a,top-1,c,BEAM)


def bath_lattice(b,x,z):
    """图咏三十。正榭北次间尽端白壁上的花窗，和低廊之间隔一道浅色墙垛。"""
    # 近处花窗在高檐以内。次间向东的开扇留在南侧，屏后寝处由北端借光。
    u,c=x-7,z-9
    b.fill(u,72,c-1,u,76,c+1,WHITE)
    b.fill(u,71,c+2,u,76,c+2,'stripped_oak_log')
    b.set(u,71,c+2,'polished_diorite')
    b.fill(u,72,c-1,u,72,c+1,'polished_andesite')
    for j in (-1,0,1):
        b.set(u,74,c+j,'mangrove_fence')
        for k,half in ((1,'top'),(-1,'bottom')):
            face='north' if j<0 else 'south'
            b.set(u,74+k,c+j,'polished_diorite_stairs[facing='+face+',half='+half+']'
                  if j else 'mangrove_fence')
    # 灯位是夜游推定。灯头接实木，脚上净空三格以上。
    for hand in (-1,1):
        b.set(x-10,76,z+hand*4,LAMP)


def bath_wing_beams(b,x,c,side,axes):
    """西头承接低廊，三间各跨六格。柱、贴梁、出檐枋对缝。"""
    # 绢本山面青色圆边在木面以下，窗心有一横道。开扇处的上横披保留。
    b.fill(x+15,76,c-4,x+15,76,c+4,'blue_terracotta')
    b.fill(x+14,78,c-3,x+14,78,c+3,'stripped_oak_log[axis=z]')
    for k in (-1,1):
        b.fill(x-8,76,c+k*5,x+14,76,c+k*5,'blue_terracotta')
        for i in axes:
            if k==-side and i==-8:continue
            b.set(x+i,76,c+k*5,'stripped_oak_log[axis=z]')
            b.set(x+i,75,c+k*5,'spruce_stairs[half=top,facing='+('north' if k>0 else 'south')+']')
    for i in axes[1:-1]:
        b.fill(x+i,76,c-3,x+i,76,c+3,'stripped_spruce_log[axis=z]')
        for j in (-3,3):
            b.set(x+i,75,c+j,'dark_oak_stairs[half=top,facing='+('north' if j<0 else 'south')+']')
    # 转入三间处留横披，两旁窄牙只落在尽头一格，北榻南几之外均可走。
    for j in (-3,3):
        b.fill(x-4,71,c+j,x-4,72,c+j,'spruce_planks')
        b.fill(x-4,73,c+j,x-4,74,c+j,'dark_oak_fence')
    b.fill(x-4,75,c-2,x-4,75,c+2,'spruce_trapdoor[half=top]')
    b.fill(x+9,76,c,x+13,76,c,'stripped_oak_log[axis=x]')
    b.set(x+8,75,c,LAMP)


def bath_bank(b,x,z):
    """绢本、刻本同见石脚、杂石心、浅色隅柱和上层台边。临水线取既有岸界。"""
    trim='polished_diorite'
    # 两行错缝的赭色块石夹在淡色横带间。保留水位、红阶和下水口。
    stones=('dripstone_block','terracotta','granite','dripstone_block','granite','terracotta','terracotta')
    for s in (-1,1):
        for n in range(6,41):
            a=x+(20 if n<=22 else 16)
            v=z+s*n
            corner=n in (6,22,29,39)
            b.set(a,66,v,'polished_andesite')
            b.set(a,67,v,trim if corner else stones[(n//2)%7])
            if 29<=n<=39:
                b.set(a,68,v,trim if corner else stones[((n+2)//3+3)%7])
                b.set(a,69,v,trim)
            else:
                b.set(a,68,v,trim)
        c=z+s*34
        # 两端压顶倒坡，供人沿台侧进退，收分非旧图可量。
        for j in (-5,5):
            f='north' if j>0 else 'south'
            b.set(x+16,69,c+j,'polished_diorite_stairs[facing='+f+']')
        # 东山上层退一格，角部白石上下贯通。
        for j in range(-4,5):
            b.set(x+15,69,c+j,stones[((j+5)//3)%7])
        for j in (-5,5):
            for i in range(-9,16):
                if s>0 and j>0 and abs(i)<=2:continue
                b.set(x+i,69,c+j,trim if i in (-9,15) else stones[((i+10)//3)%7])
        # 台前朱栏折回两侧。正对低廊的栏头接在廊基，回角留白石收口。
        for n in range(6,23):
            v=z+s*n
            a=x+20-max(0,n-18)
            if n>18:b.set(a+1,69,v,FENCE)
            b.set(a,69,v,FENCE)
            if n in (6,12,18,22):
                b.set(a,69,v,RED)
                b.set(a,70,v,'mangrove_slab')
            b.set(a,68,v,trim)
        v=z+s*22
        b.fill(x+16,66,v,x+20,68,v,trim)
        b.fill(x-2,68,v,x+15,68,v,trim)
        b.fill(x-2,69,v,x+15,69,v,FENCE)
        for i in (0,6,12):
            b.set(x+i,69,v,RED)
            b.set(x+i,70,v,'mangrove_slab')
        # 正阶七格净宽，两边加斜收的白石垂带，与红踏相别。
        v=z+s*4
        for i,h in ((-1,70),(0,69)):
            b.fill(x+i,69,v,x+i,h,v,trim)
            b.set(x+i,h+1,v,'polished_diorite_slab')
        b.set(x+1,69,v,'polished_diorite_slab')


def bath_stones(b,x,z):
    """南翼外直立的高石与侧石。原画有树相掩，借南院原有树影，后门阶前留路。"""
    # x,z 在原台面南缘，脚下无水。高石上段收腰偏出，石根两侧伏石压低。
    for j,row in enumerate(((0,2,3,6,2,1,0),(1,3,2,5,2,3,1),(0,1,1,1,1,2,0))):
        for i,h in enumerate(row):
            if not h:continue
            a=x+i
            b.fill(a,69,z+j,a,68+h,z+j,'tuff' if h>=3 else 'andesite')
            if h<=2:
                b.set(a,68+h,z+j,'mossy_cobblestone_slab' if i%2 else 'andesite_slab')
    b.set(x+2,73,z,'andesite_stairs[half=top,facing=east]')
    b.set(x+2,74,z,'andesite_slab')
    b.set(x+3,74,z,'andesite_stairs[facing=west]')
    b.set(x+3,71,z,'andesite')
    b.set(x+3,72,z+1,'andesite_stairs[half=top,facing=north]')
    b.set(x+5,72,z+1,'andesite_slab')


def bath_wing(b,x,z,side):
    """榭前两翼。样1203两翼距约为正榭面阔的三倍有余。留南门接院路。"""
    c=z+side*34
    # 岸台外缘仍按原砌体控制，屋架内收不随之退岸。
    b.land(x-15,z+side*30-7,x+15,z+side*30+7)
    b.fill(x-9,69,c-5,x+15,69,c+5,STONE)
    b.fill(x-9,70,c-5,x+15,70,c+5,'polished_diorite')
    b.fill(x-7,70,c-3,x+13,70,c+3,'spruce_planks')
    b.fill(x-8,71,c-4,x+14,77,c+4,'air')
    # 样1203与样1704东头三格约占两翼心距的0.26。西端四格接廊，作转身处，不计房间。
    axes=(-8,-4,2,8,14)
    for j in (-1,1):
        entry=range(-7,-4) if j==-side else (range(-1,2) if side>0 else ())
        bath_sash(b,x,c+j*4,1,0,axes,78,entry=entry)
    # 绢本两翼的东山从槛上到帘下连续作窗。中缝用细棂，双横枨下敞开。
    # 水粉本画法有异，不能凭地盘定咸丰末的扇式。岸边柱脚与矮墙分开。
    for j in range(-3,4):
        a,v=x+14,c+j
        b.set(a,71,v,STONE)
        b.set(a,72,v,'polished_andesite')
        for h in (73,75):
            b.set(a,h,v,('white_stained_glass' if h==75 else 'air') if j%2 else 'dark_oak_fence')
        b.set(a,74,v,'dark_oak_fence')
        b.set(a,76,v,'spruce_trapdoor[half=top]')
        b.set(a,77,v,BEAM)
    for j in (-1,1):
        b.set(x+15,71,c+j*4,'polished_diorite')
        b.set(x+15,72,c+j*4,'polished_diorite_slab')
    b.fill(x+15,71,c-3,x+15,71,c+3,'polished_diorite_slab')
    b.fill(x-8,71,c-3,x-8,76,c+3,WHITE)
    b.fill(x-8,71,c-3,x-8,72,c+3,STONE)
    b.fill(x-8,73,c-1,x-8,75,c+1,GLASS)
    bath_roof(b,x+3,c,11,4,78)
    bath_wing_beams(b,x,c,side,axes)
    if side>0:
        for j,h in ((6,70),(7,69)):
            b.fill(x-2,68,c+j,x+2,h-1,c+j,STONE)
            b.fill(x-2,h,c+j,x+2,h,c+j,'stone_brick_stairs[facing=north]')
        b.fill(x+7,71,c+2,x+11,71,c+2,'spruce_stairs[facing=south]')
        b.set(x+9,71,c,'dark_oak_slab[type=top]')
        for i in (8,10):
            b.set(x+i,71,c,BEAM)
    else:
        b.fill(x+7,71,c-3,x+12,71,c-3,'dark_oak_slab[type=top]')
        for i in (7,12):
            b.set(x+i,71,c-3,'stripped_spruce_log')
        b.fill(x+7,72,c-3,x+12,72,c-3,'light_gray_carpet')
        b.fill(x+7,71,c-2,x+8,71,c-2,'spruce_planks')
        b.set(x+7,72,c-2,'potted_bamboo')
    # 廊檐比翼房低。廊内双向可走，朝台一侧留栏，背面北粉壁、南木格。
    posts=(12,18,24,29)
    for j in range(12,30):
        u=z+side*j
        b.fill(x-8,69,u,x-3,69,u,STONE)
        b.fill(x-8,70,u,x-3,70,u,'polished_diorite')
        b.fill(x-7,70,u,x-4,70,u,'spruce_planks')
        b.fill(x-8,71,u,x-8,75,u,WHITE if side<0 else BEAM)
        b.set(x-8,71,u,STONE)
        if j in posts:
            b.fill(x-3,71,u,x-3,75,u,WHITE if j==12 and side<0 else 'stripped_oak_log')
            b.set(x-3,71,u,'polished_diorite')
            b.fill(x-7,75,u,x-4,75,u,'stripped_spruce_log[axis=x]')
        else:
            b.set(x-3,71,u,'spruce_fence')
            if side>0:
                b.fill(x-8,73,u,x-8,74,u,GLASS if j%2 else 'spruce_fence')
            elif abs(j-21)<=1:
                for k in (-1,0,1):
                    if abs(k)+abs(j-21)<=1:
                        b.set(x-8,73+k,u,'mangrove_fence')
            if j-1 in posts or j+1 in posts:
                f='north' if (j-1 in posts)==(side==1) else 'south'
                b.set(x-3,74,u,'spruce_stairs[facing='+f+',half=top]')
        for k in range(-9,-1):
            h=76+(k in (-7,-6,-5,-4))
            b.set(x+k,h-1,u,BEAM)
            b.set(x+k,h,u,'deepslate_tile_slab' if k in (-9,-7,-4,-2) else 'deepslate_tiles')
        b.set(x-2,75,u,'blue_terracotta')
        b.set(x-3,75,u,'stripped_oak_log[axis=z]')
    # 绢本《澡身浴德》。临台的矮栏分格，浅木直棂之间留通透处，北廊背面可见花窗。
    # 柱间浅木收枋，帽沿与槛格推拟。临台一侧保持平视开敞。
    for a,d in zip(posts,posts[1:]):
        for j in range(a+1,d):
            v=z+side*j
            b.set(x-3,71,v,'dark_oak_fence' if j in (a+1,d-1) else 'spruce_fence')
            b.set(x-3,72,v,'dark_oak_trapdoor[half=bottom,facing=east]')
            b.set(x-3,74,v,'stripped_birch_log[axis=z]' if j not in (a+1,d-1) else 'spruce_stairs[half=top,facing='+('north' if (j==a+1)==(side==1) else 'south')+']')
        mid=z+side*((a+d)//2)
        b.fill(x-7,75,mid,x-4,75,mid,'stripped_spruce_log[axis=x]')
    # 北廊最靠翼房的一跨有实色收扇，余两跨西壁透光。保持两列旧廊心。
    if side<0:
        b.fill(x-8,72,z-28,x-8,74,z-25,'stripped_spruce_log')
        b.fill(x-8,72,z-27,x-8,74,z-26,'spruce_planks')
        b.fill(x-8,74,z-27,x-8,74,z-26,'spruce_fence')
        b.fill(x-8,73,z-16,x-8,74,z-14,GLASS)
        b.fill(x-8,73,z-15,x-8,74,z-15,'spruce_fence')
    b.set(x-6,74,z+side*18,LAMP)


def chengxu_court_144(b,x,z):
    """《澡身浴德》绢本。榭北花窗上下各有透隙，临台矮栏沿两翼折向水阶。"""
    # 正榭窗内有一横道，背后寝处仍有木屏。留原红棂，灰窗沿向外收半格。
    a,c=x-7,z-9
    for k in (-1,1):
        half='top' if k>0 else 'bottom'
        b.set(a,74+k,c,'polished_diorite_slab[type='+half+']')
    # 高檐下两边的短槛与低廊有别。只补栏顶，不在白石踏前加槛。
    for s in (-1,1):
        for j in range(5,11):
            b.set(x-3,72,z+s*j,'dark_oak_trapdoor[half=bottom]')
        # 绢本水院两翼朱栏三档，图中横心用暖色木格概括。旧望柱及两头留空不动。
        for k in range(1,16):
            if k in (6,12):
                continue
            i=x+k
            if k in (3,9,14):
                b.set(i,69,z+s*22,'acacia_fence')
            b.set(i,70,z+s*22,'mangrove_trapdoor[half=bottom]')


def chengxu(b,x,z):
    """样1203 的临水三面屋，参图咏三十。主榭东面开廊，正阶下接前台。"""
    pier(b,x-4,z,20,40,68,'cobblestone',63)
    pier(b,x+13,z,7,22,68)
    for side in (-1,1):
        bath_wing(b,x,z,side)
    b.fill(x-18,69,z-12,x-2,69,z+12,STONE)
    b.fill(x-18,70,z-12,x-2,70,z+12,'polished_diorite')
    b.fill(x-16,70,z-10,x-8,70,z+10,'spruce_planks')
    b.fill(x-17,71,z-11,x-3,78,z+11,'air')
    # 明间朝东，次间槛窗有开有合，西面偏开后门，避开座屏。
    cols=(-11,-4,4,11)
    bath_sash(b,x-7,z,0,1,cols,79,entry=range(-2,3),open_view=(-6,-5,7,8))
    bath_sash(b,x-17,z,0,1,cols,79,entry=range(5,8))
    for s in (-1,1):
        c=z+s*11
        b.fill(x-16,71,c,x-8,77,c,WHITE)
        b.fill(x-16,71,c,x-8,72,c,STONE)
        b.fill(x-14,73,c,x-10,75,c,GLASS)
        b.fill(x-6,77,c,x-4,77,c,BEAM)
        for n in range(5,11):
            b.set(x-3,71,z+s*n,'spruce_fence')
    for k in cols:
        b.fill(x-3,71,z+k,x-3,77,z+k,'stripped_oak_log')
        b.set(x-3,71,z+k,'polished_diorite')
        b.fill(x-7,77,z+k,x-3,77,z+k,BEAM)
        b.fill(x-17,77,z+k,x-7,77,z+k,'stripped_spruce_log[axis=x]')
    b.fill(x-3,77,z-11,x-3,77,z+11,'blue_terracotta')
    bath_roof(b,x-10,z,11,7,79,main=True)
    for i,h in ((-1,70),(0,69),(-19,70),(-20,69)):
        u=z if i>=-1 else z+6
        r=3 if i>=-1 else 1
        b.fill(x+i,68,u-r,x+i,h-1,u+r,STONE)
        b.fill(x+i,h,u-r,x+i,h,u+r,
               'stone_brick_stairs[facing='+('west' if i>=-1 else 'east')+']')
    tablet(b,x-3,77,z,'澄虛榭','east')
    # 记有宝座与床，承用北次间设寝的推定。中央分扇屏背西，侍行从两侧绕入。
    b.fill(x-16,71,z-3,x-16,75,z+3,'dark_oak_planks')
    for j in (-2,0,2):
        b.fill(x-16,72,z+j,x-16,74,z+j,'yellow_terracotta' if not j else 'stripped_birch_log')
        b.set(x-16,76,z+j,'dark_oak_slab')
    b.fill(x-15,71,z-2,x-12,71,z+2,'dark_oak_slab[type=top]')
    b.fill(x-15,72,z-1,x-12,72,z+1,'red_carpet')
    for j in (-2,2):
        b.fill(x-15,71,z+j,x-13,71,z+j,BEAM)
        b.fill(x-15,72,z+j,x-13,72,z+j,'dark_oak_slab')
        b.set(x-12,72,z+j,'red_carpet')
    for side in (-4,4):
        b.set(x-14,71,z+side,'dark_oak_planks')
        b.set(x-14,72,z+side,'potted_azalea_bush')
    b.fill(x-15,71,z-10,x-11,71,z-6,'spruce_slab[type=top]')
    for i in (-15,-11):
        for j in (-10,-6):
            b.set(x+i,71,z+j,BEAM)
    b.fill(x-15,72,z-10,x-11,72,z-6,'cyan_carpet')
    b.fill(x-15,72,z-10,x-11,72,z-10,'white_carpet')
    # 澄虚榭北间寝处与明间座具分开。罩侧设有木棂的短屏，未截断望湖窗。
    b.fill(x-15,71,z-5,x-11,72,z-5,BEAM)
    b.fill(x-15,73,z-5,x-11,75,z-5,'mangrove_fence')
    for i in (-15,-11):
        b.fill(x+i,71,z-5,x+i,76,z-5,'dark_oak_log')
        b.fill(x+i,76,z-10,x+i,76,z-5,BEAM)
    b.fill(x-14,76,z-5,x-12,76,z-5,'warped_planks')
    for i in (-14,-12):
        b.set(x+i,74,z-5,'white_stained_glass_pane')
    # 床脚和床头立在整片木台上，寝具比榻席升半格。
    b.fill(x-13,71,z-8,x-12,71,z-7,'spruce_planks')
    for i in (-13,-12):
        b.set(x+i,72,z-8,'cyan_bed[facing=north,part=head]')
        b.set(x+i,72,z-7,'cyan_bed[facing=north,part=foot]')
    # 南次间长案平行南窗，座椅靠窗。西后门三格都能直入室内。
    reading_desk(b,x-12,71,z+8)
    bath_lattice(b,x,z)
    bath_bank(b,x,z)
    bath_stones(b,x+3,z+40)
    chengxu_landing(b,x+18,z)
    chengxu_court_144(b,x,z)
    mark(b,'澡身浴德',x+9,69,z)


def west_dike(b):
    """样1196、1203。北口在舌尖，南口取关外两处短接中偏东的一处。
    图上量的是两岸与桥向。石脚、木构及高差是顺应现状河床的推拟。
    """
    # 北堤下来的路到尖端才过河，南堍沿山脚向西回转。南岸上缘近乎平出，
    # 下缘则有小舌探向湖心。沿水边逐渐退低，不把路面铺成整片石台。
    for z in range(1198,1243):
        edge=round(2226+(z-1198)*.55)
        if z<1210:
            rim=edge+round((z-1198)**2*.078)
        else:
            rim=2254+min(4,(z-1210)//2)-max(0,(z-1220)//4)
        if rim>=edge:
            b.land(edge-1,z,rim,z,66)
            if rim>=edge+1:b.land(edge-2,z,rim-1,z,67)
            if rim>=edge+3 and z>=1211:b.land(edge-3,z,rim-3,z,68)
        if z<1210:b.water(rim+1,z,2258,z)
    for z in range(1191,1198):
        r=3+round((1197-z)*.5)
        b.land(2252-r,z,2252+r,z,67)
        b.water(2242,z,2251-r,z)
        b.water(2253+r,z,2264,z)
    passage(b,[(627,585),(627,586.5),(627,587)],1)
    passage(b,[(626.5,591),(626,592),(624,592),(621,590),(620,589)],1)
    # 西南堤不沿旧长桥的直线填岸。两肩各出数格，收成西南、东北相对的短接。
    # 口外主航线绕堤尖向北。保留河心整段连续水面。
    for z in range(1770,1800):
        west=round(2242-(z-1771)*.405)
        east=round(2261-(z-1771)*.51)
        if 1784<=z<=1799:
            west=max(west,2237-max(0,1788-z,z-1797))
            b.land(2231,z,west,z,67)
        if 1771<=z<=1784:
            east=min(east,2255+max(0,z-1780))
            b.land(east,z,2264,z,67)
        b.water(west+1,z,east-1,z)
    # 东岸尖从 Z1771 起。桥脚补土不得越过堤头向正北另挤出一滩。
    b.water(2247,1768,2264,1770)
    passage(b,[(621,730),(620,733),(620,735.5),(622,736),(623,736.25)],1)
    passage(b,[(628,731.75),(630,732),(632,733.5),(634,734)],1)

    b.land(2230,1790,2236,1794,68)
    # 东堍外贴着干岸走。两列散石承两级石踏，都在水线内侧，
    # 不把早画中的岸石认作横河的汀步，不占行舟的回转水面。
    for z in (1803,1804):
        b.land(2250,z,2252,z,66)
        b.land(2253,z,2254,z,67)
        b.set(2253,67,z,'andesite_stairs[facing=east]')
        b.set(2254,67,z,'andesite')
        b.set(2255,68,z,'andesite_stairs[facing=east]')
        b.land(2256,z,2260,z,68)
    b.land(2260,1777,2261,1803,68)
    b.land(2256,1775,2261,1777,68)

    def across(north,n,drift,r):
        # 逐排沿桥轴拉通顺梁。侧栏每次错位时在外折一角，转处也有承木。
        axis='z' if north else 'x'
        cross='x' if north else 'z'
        sill='stripped_spruce_log[axis='+cross+']'
        beam='stripped_dark_oak_log[axis='+axis+']'
        for i in range(n+1):
            j=min(i,n-i)
            h=68+int(j>=2)+int(j>=3)
            t=round(i*drift/n)
            def put(d,y,m,k=None):
                x,z=(2252-t+d,1194+i) if north else (2236+i,1793-t+d)
                if k is None:b.set(x,y,z,m)
                else:b.fill(x,y,z,x,k,z,m)
            step=('south' if north else 'east') if i*2<n else ('north' if north else 'west')
            # 桥台落在贴岸处。挑梁收在桥面下，不向水心加桩。
            for d in range(-r,r+1):
                if (north and (i<=3 or i>=n-2)) or (not north and j<=1):
                    put(d,61,STONE,h-1)
                else:
                    put(d,h-1,sill if j in (3,4) else beam)
                put(d,h,PAVE if j==0 else sill if j==1 else 'spruce_planks')
                if j in (1,2) and abs(d)<r:
                    put(d,h+1,'spruce_stairs[facing='+step+']')
            for sign in (-1,1):
                d=sign*r
                put(d,h,'polished_diorite' if j==0 else beam)
                if j in (0,4,n//2):
                    put(d,h+1,RED)
                    put(d,h+2,'dark_prismarine_slab' if not j else 'smooth_stone_slab')
                elif j in (1,2):
                    put(d,h+1,RED)
                    put(d,h+2,FENCE)
                else:
                    put(d,h+1,FENCE)
                other=i-sign
                if 0<=other<=n and round(other*drift/n)!=t:
                    put(d+sign,h,beam)
                    # 斜跨的外角同时错位、升高。垫一段短柱接续坡栏。
                    if j in (1,2) and min(other,n-other)>j:
                        put(d+sign,h+1,RED)
                        put(d+sign,h+2,FENCE)
                    else:
                        put(d+sign,h+1,FENCE)
    across(True,18,2,3)
    across(False,20,18,4)

    # 样1196、1203。桥南西折处，内汊与山嘴间有一窄带。保留外缘低石岸，
    # 内侧收掉一低一高的土坎，以半石接上山脚。原图未标踏步和石料。
    b.land(2225,1198,2225,1199,67)
    b.set(2225,67,1198,'andesite')
    b.set(2225,67,1199,'tuff')
    b.set(2225,68,1200,'andesite_slab')


def chengxu_inner(b):
    """样1203。两翼背后的西院，北列与西屋间循台折回。后排、侧屋据轮廓，
    内侧浅横带作低廊，门向、屋架、室内均拟。南端往堤口不续筑另一院。
    """
    oak='stripped_spruce_log'
    tx='stripped_dark_oak_log[axis=x]'
    tz='stripped_dark_oak_log[axis=z]'
    cap='deepslate_tile_slab'
    tile='deepslate_tiles'
    rim='polished_diorite'
    # 从榭后阶向山脚收地。原湖台 X2184 起，后门石踏在 X2188、2189。
    b.land(2159,1625,2183,1668)
    b.land(2163,1600,2187,1625)
    b.land(2160,1619,2163,1625)
    b.fill(2160,68,1619,2162,68,1624,'grass_block')
    b.fill(2160,69,1619,2162,74,1624,'air')
    b.fill(2159,68,1625,2183,68,1668,'grass_block')
    b.fill(2163,68,1600,2187,68,1624,'grass_block')
    b.fill(2159,69,1625,2183,73,1668,'air')
    b.fill(2163,69,1600,2187,73,1624,'air')
    b.fill(2164,68,1645,2187,68,1647,PAVE)
    b.fill(2168,68,1637,2176,68,1639,PAVE)
    b.fill(2174,68,1610,2176,68,1667,PAVE)
    b.fill(2180,68,1612,2182,68,1652,'andesite')
    b.fill(2180,68,1651,2187,68,1653,PAVE)
    b.fill(2174,68,1612,2187,68,1614,PAVE)
    b.fill(2174,68,1625,2186,68,1627,PAVE)
    b.fill(2186,68,1613,2188,68,1624,PAVE)
    b.fill(2186,68,1651,2188,68,1686,PAVE)
    b.fill(2174,68,1665,2186,68,1666,'andesite')
    b.fill(2186,68,1625,2188,68,1626,PAVE)
    b.fill(2186,68,1685,2209,68,1687,PAVE)
    b.fill(2207,68,1682,2209,68,1686,PAVE)
    b.fill(2186,69,1651,2188,73,1686,'air')
    b.fill(2186,69,1685,2209,73,1687,'air')
    b.fill(2207,69,1682,2209,73,1686,'air')
    # 西院北列。与涵妙识有别，按清末地盘单层三间，不按用途题名。
    def house(west):
        x,z=(2163,1638) if west else (2175,1606)
        axes=(-8,-3,3,8) if west else (-10,-3,3,10)
        p=axes[-1]
        along,across=(tz,tx) if west else (tx,tz)
        def slab(i,y,j,k,r,t,m):
            if west:b.fill(x+j,y,z+i,x+t,r,z+k,m)
            else:b.fill(x+i,y,z+j,x+k,r,z+t,m)
        def at(i,y,j,m):
            slab(i,y,j,i,y,j,m)
        def face(s):
            if west:return 'west' if s>0 else 'east'
            return 'north' if s>0 else 'south'
        slab(-p-1,68,-5,p+1,68,5,STONE)
        slab(-p-1,69,-5,p+1,69,5,EDGE)
        slab(-p+1,69,-3,p-1,69,3,'spruce_planks')
        slab(-p,70,-4,p,78,4,'air')
        for side in (-1,1):
            u=p*side
            slab(u,70,-3,u,76,3,WHITE)
            slab(u,70,-3,u,71,3,STONE)
            slab(u,77,-2,u,77,2,WHITE)
            slab(u,78,-1,u,78,1,WHITE)
            slab(u,75,-1,u,75,1,'dark_oak_fence')
            slab(u,76,-4,u,76,4,across)
            n=4*side
            slab(-p,75,n,p,75,n,along)
            slab(-p-1,76,n,p+1,76,n,along)
            # 高槛朝山，向院的低槛留窗。西房只开东门，北屋明间穿行。
            for u,v in zip(axes,axes[1:]):
                passage=u<0<v and (side>0 or not west)
                for k in range(u+1,v):
                    if passage and abs(k)<=1:
                        at(k,69,n,along)
                        at(k,69,side*6,'stone_brick_stairs[facing='+face(side)+']')
                        at(k,74,n,'spruce_trapdoor[half=top]')
                    elif passage:
                        slab(k,70,n,k,71,n,'stripped_acacia_log')
                        slab(k,72,n,k,74,n,'dark_oak_fence')
                        if side==1:
                            at(k,71,5,'dark_oak_button[face=wall,facing='+('east' if west else 'south')+']')
                    else:
                        sill=72 if side<0 else 71
                        slab(k,70,n,k,sill,n,STONE)
                        at(k,sill,n,along if side>0 else 'andesite')
                        slab(k,sill+1,n,k,74,n,'spruce_fence' if k in (u+1,v-1)else GLASS)
                        if side>0 and k not in (u+1,v-1):
                            at(k,73,n,'spruce_fence')
            for u in axes:
                at(u,70,n,rim)
                slab(u,71,n,u,75,n,oak)
                at(u,75,5*side,'spruce_stairs[facing='+face(side)+',half=top]')
                slab(u,76,-5,u,76,5,across)
                at(u,75,3*side,'spruce_stairs[facing='+face(-side)+',half=top]')
            slab(-p-1,76,side*5,p+1,76,side*5,along)
            for n in range(1,6):
                k=side*n
                h=77+(5-n)//2
                slab(-p-1,h,k,p+1,h,k,cap if n%2 else tile)
                if n<=3:slab(-p+1,h-1,k,p-1,h-1,k,'spruce_planks')
                for end in (-p-1,p+1):
                    at(end,h,k,'polished_deepslate_slab' if n%2 else 'polished_deepslate')
        slab(-p-1,79,0,p+1,79,0,'polished_deepslate')
        slab(-p,78,0,p,78,0,along)
        slab(-p,75,0,p,75,0,along)
        at(0,74,0,LAMP)
        # 后墙通长置板、开放式木架。只表示可置物，不赋库名或特定陈设。
        if west:
            slab(-7,70,-3,7,70,-2,'dark_oak_slab[type=top]')
            for i in (-7,-3,3,7):
                slab(i,70,-3,i,73,-3,oak)
                at(i,70,-2,oak)
            for i in (-5,5):
                slab(i-1,72,-3,i+1,72,-3,'spruce_slab[type=top]')
                slab(i-1,71,-3,i,71,-3,'birch_planks')
                at(i+1,71,-3,'oak_slab')
            slab(-7,70,2,-4,70,2,'spruce_slab')
            at(6,70,2,'dark_oak_slab[type=top]')
        else:
            for i in (-3,3):
                slab(i,74,-3,i,74,3,across)
                slab(i,70,-3,i,73,-3,oak)
                slab(i,70,3,i,73,3,oak)
                slab(i,70,-2,i,71,-2,'spruce_planks')
                slab(i,72,-2,i,73,-2,'spruce_fence')
            slab(-9,70,-3,-5,70,-2,'dark_oak_slab[type=top]')
            for i in (-9,-5):at(i,70,-2,oak)
            at(-8,71,-2,'potted_fern')
            at(-6,71,-2,'birch_pressure_plate')
            slab(5,70,2,9,70,2,'spruce_slab')
            slab(7,70,-3,9,71,-3,'spruce_planks')
            slab(7,72,-3,9,72,-3,'dark_oak_slab')
    house(False)
    house(True)
    # 南侧内收的短横带，西转角与山脚留隙。仅落开廊，室内性质未定。
    for n in range(-4,5):
        h=74+(4-abs(n))//2
        b.fill(2162,h,1660+n,2184,h,1660+n,cap if n%2==0 else tile)
        if abs(n)<=2:b.fill(2163,h-1,1660+n,2183,h-1,1660+n,'spruce_planks')
    b.fill(2162,76,1660,2184,76,1660,'polished_deepslate')
    b.fill(2163,68,1657,2183,68,1663,EDGE)
    b.fill(2164,68,1658,2182,68,1662,PAVE)
    for c in (1657,1663):
        b.fill(2162,73,c,2184,73,c,tx)
        for u in (2163,2169,2173,2178,2183):
            b.set(u,69,c,rim)
            b.fill(u,70,c,u,73,c,oak)
            b.fill(u,73,1656,u,73,1664,tz)
    b.fill(2163,73,1660,2183,73,1660,tx)
    for u in (2163,2183):
        b.fill(u,69,1658,u,69,1662,STONE)
        b.fill(u,70,1658,u,72,1662,WHITE)
        b.fill(u,74,1658,u,74,1662,WHITE)
        b.fill(u,70,1659,u,72,1661,'spruce_fence')
        b.fill(u,75,1659,u,75,1661,tx)
    for u in (2166,2181):b.set(u,72,1660,LAMP)
    for i,j in ((2164,2168),(2179,2182)):
        b.fill(i,69,1663,j,69,1663,'spruce_fence')
        b.fill(i,69,1662,j,69,1662,'spruce_slab')
    # 南墙折角、南门与通向正榭的夹道。东南门在旧台沿以西。
    def low(x,z,a,c):
        b.fill(x,68,z,a,69,c,STONE)
        b.fill(x,70,z,a,72,c,WHITE)
        b.fill(x,73,z,a,73,c,cap)
    low(2160,1647,2160,1664)
    # 043-2和样1196都画出西北隅弧折。样1203线淡，循原来台界收墙，退四格。
    low(2160,1623,2160,1629)
    for j in range(4):
        low(2160+j,1622-j,2161+j,1622-j)
    low(2164,1619,2165,1619)
    low(2165,1611,2165,1619)
    low(2161,1664,2161,1665)
    low(2162,1665,2162,1666)
    low(2163,1666,2163,1667)
    low(2164,1667,2164,1668)
    low(2164,1668,2184,1668)
    low(2189,1668,2198,1668)
    # 末端与南低廊之间原余一格盲缝，南有两级高的台角。墙脚压原石，西侧门净宽不动。
    b.set(2199,69,1668,STONE)
    b.fill(2199,70,1668,2199,72,1668,WHITE)
    b.set(2199,73,1668,cap)
    for i in (2185,2189):
        b.set(i,68,1668,STONE)
        b.set(i,69,1668,rim)
        b.fill(i,70,1668,i,72,1668,oak)
        b.fill(i,73,1667,i,73,1669,tz)
    for j in (-1,1):
        b.fill(2184,74,1668+j,2190,74,1668+j,cap)
        b.set(2186,72,1668+j,'dark_oak_stairs[facing=west,half=top]')
        b.set(2188,72,1668+j,'dark_oak_stairs[facing=east,half=top]')
        b.fill(2185,73,1668+j,2189,73,1668+j,tx)
    b.fill(2185,73,1668,2189,73,1668,tx)
    b.fill(2184,74,1668,2190,74,1668,tile)

    # 后阶落地接南夹道，低廊两头在柱间收小路。走向、石色均按既有出入口推拟。
    for i,j,u,v in ((2186,1648,2187,1650),(2180,1654,2182,1656),
                    (2165,1650,2167,1656),(2167,1649,2169,1651),(2168,1648,2170,1649)):
        b.fill(i,68,j,u,68,v,'andesite')
    for i,j,u,v in ((2181,1653,2181,1656),(2166,1650,2166,1656),
                    (2167,1650,2169,1650),(2169,1648,2169,1649)):
        b.fill(i,68,j,u,68,v,PAVE)
    # 绢本北翼西脊后的粉色花冠。以石台西隙立一株，分杈西探，花期与晚期存否未定。
    b.fill(2192,68,1608,2194,68,1610,'grass_block')
    b.fill(2193,69,1609,2193,72,1609,'spruce_log')
    for a,h,c in ((2191,78,1609),(2194,80,1608)):
        b.branch(2193,72,1609,a,h,c,'spruce_log')
        for u,v,t in (((2188,80,1610),(2190,82,1607),(2191,81,1612)) if a==2191 else
                      ((2193,84,1609),(2196,82,1611),(2195,83,1606))):
            b.branch(a,h,c,u,v,t,'spruce_log')
            for i in range(-2,3):
                for j in range(-2,3):
                    for k in (-1,0,1,2):
                        if i*i+j*j+(k-.3)**2*1.8<=6 and b.get(u+i,v+k,t+j) is None:
                            b.set(u+i,v+k,t+j,'cherry'+LEAF)


def west(b):
    # 西岸狭堤。内河西侧为廓然大公等处，不向西铺展。
    passage(b,[(626,526),(626,541),(627,552),(625,568),(629,578),
               (627,585)],1)
    villa(b,627.5,550.5,19,9,'e','gable',style='service')
    villa(b,624,558,15,7,'e','juan',style='service')
    link(b,[(626,553),(625,554.5),(625,556)],width=3)
    pavilion(b,*at(627,575),9,4,tile='gray')
    bridge(b,(616,655),(614,668),'stone',4,3)
    yingzhou_steps(b)
    western_walk(b)
    bridge_foot_court_128(b)
    passage(b,[(614,668),(616,673),(614,681),(610,685),(609,692),
               (609,706),(607,716),(611,726),(621,730)],2)
    chengxu(b,*P(616,698))
    # 样1203朱签以西，房组在正榭背面，南翼以南到堤头留白。
    chengxu_inner(b)
    tree(b,610,718,12,'elm')
    tree(b,617.5,710,12,'apricot')
    tree(b,618,686,14,'willow')
    for i in (3,5,7):
        bank(b,620-i/4,686+i/7,2,2,i,rocky=True)
    # 西堤芦汀，浅洲置草。
    reeds(b,[(622,676),(624,679),(626,681),(625,683),(623,682),(625,704),(624,707)])
    west_dike(b)


def at(u,v,y=69):
    x,z=P(u,v)
    return x,y,z


def reeds(b, pts, *, shelf_edge=None, tall=False):
    # 以苔洲上的草丛和蕨表现芦汀，不在水面放无根作物。
    for i,(u,v) in enumerate(pts):
        x,z=P(u,v)
        rng=Random(x+z)
        for _ in range(7+i%3):
            a,c=x+rng.randrange(-4,5),z+rng.randrange(-3,4)
            # 东岸浅滩向西降至 Y=60，苔洲下补一层黏土接床。
            if shelf_edge is not None and a<shelf_edge:
                b.set(a,61,c,'clay')
            b.fill(a,62,c,a,65,c,'moss_block')
            low='fern' if rng.random()<.65 else 'grass'
            if tall and (a+2*c)%5<3:
                b.set(a,66,c,'tall_grass[half=lower]')
                b.set(a,67,c,'tall_grass[half=upper]')
            else:
                b.set(a,66,c,low)


def hanxu_shoals(b):
    """绢本36折岸外两组高芦，水粉《西湖晚景》仅作画意参照。"""
    # 沿旧四丛的范围理成断续双带。Z1052..1056 仍是水，洲脚向西接深床。
    groups=(
        (3172,1051,1051),(3173,1049,1050),(3174,1045,1049),(3175,1047,1050),
        (3176,1046,1049),(3177,1047,1049),(3178,1047,1050),(3179,1048,1050),
        (3180,1048,1049),(3181,1050,1050),
        (3168,1060,1061),(3169,1059,1062),(3170,1058,1062),(3171,1057,1061),
        (3172,1058,1060),(3173,1059,1061),(3174,1059,1062),(3175,1061,1063),
        (3176,1062,1065),(3177,1064,1065),(3178,1064,1066),(3179,1065,1067),
        (3180,1065,1068),(3181,1067,1070),(3182,1067,1069),(3183,1067,1070),
        (3184,1070,1071),
        (3181,1061,1061),(3182,1060,1062),(3183,1059,1061),(3184,1058,1060),
        (3185,1059,1061),(3186,1060,1060),(3187,1060,1060))
    cells={(x,z):(lo<z<hi) for x,lo,hi in groups for z in range(lo,hi+1)}
    for p in ((3168,1063),(3185,1063),(3184,1065)):cells[p]=False
    for (x,z),core in sorted(cells.items()):
        b.fill(x,60,z,x,64,z,'clay')
        b.set(x,65,z,'moss_block')
        k=(x*31+z*17+x*z)%11
        if core or k in (2,3,7,9):
            stem='tall_grass' if k!=3 else 'large_fern'
            b.set(x,66,z,stem+'[half=lower]')
            b.set(x,67,z,stem+'[half=upper]')
        else:
            b.set(x,66,z,'grass' if k%3 else 'fern')
            b.set(x,67,z,'air')


def guangyu_ascent(b,x,z):
    """样1203两幡以北留出下院。旧山高不改，沿轴收短长阶，石带随坡下落。"""
    # 下院与上院脚高 69、84。每五级有平段，两侧整料带压住杂石侧壁。
    b.fill(x-7,66,z-62,x+7,67,z-31,STONE)
    b.fill(x-7,68,z-62,x+7,68,z-31,PAVE)
    b.fill(x-7,69,z-62,x+7,88,z-31,'air')
    b.fill(x-3,68,z-62,x+3,68,z-51,EDGE)
    b.fill(x-8,68,z-54,x+8,68,z-53,EDGE)
    # 旧地形向南起坡。院心横过檐下，幡前有净地可以转身望湖。
    rises=(1,1,1,1,1,0,1,1,1,1,1,0,0,1,1,1,1,1,0,0)
    h=69
    for offset,step in enumerate(rises):
        a=z-50+offset
        b.fill(x-7,66,a,x+7,h-1,a,STONE)
        if step:
            b.fill(x-6,h,a,x+6,h,a,'stone_brick_stairs[facing=south]')
            # 样1704、1203阶前横带中间均见浅口。借下院七格中路分色，不截断两旁踏面。
            b.fill(x-3,h,a,x+3,h,a,'polished_andesite_stairs[facing=south]')
            b.fill(x-2,h,a,x+2,h,a,'polished_diorite_stairs[facing=south]')
        else:
            b.fill(x-6,h-1,a,x+6,h-1,a,PAVE)
            b.fill(x-2,h-1,a,x+2,h-1,a,EDGE)
            for k in (-3,3):
                b.set(x+k,h-1,a,'andesite')
        for s in (-1,1):
            u=x+7*s
            for y in range(69,h):
                b.set(u,y,a,('stone','andesite','cobblestone','stone','tuff')[(y*7+offset//2+s)%5])
            b.set(u,h,a,'polished_diorite')
            if step:
                b.set(u,h+1,a,'polished_diorite_stairs[facing=south]')
            if offset in (0,5,12,19):
                b.set(u,h+1,a,'polished_diorite')
                b.set(u,h+2,a,'polished_diorite_slab')
        h+=step
    assert h==84


def guangyu_returns(b,x,z):
    """样1203阶前深色横带。图139石面和折角有迹，接到现有第二歇脚处属推定。"""
    faces=('andesite','stone','cobblestone','tuff','stone','andesite','mossy_cobblestone')
    # 两肩合长约为下院面阔的一半。贴上院台墙向北收两层，避开两幡撑脚与旧路。
    for s in (-1,1):
        for d in range(9):
            v=z-39+d
            width=(12,14,15)[min(2,d)]
            edge=x+s*width
            b.fill(x+s*8,68,v,edge,77,v,STONE)
            for y in range(69,78):
                if d<3:
                    for i in range((8,13,15)[d],width+1):
                        b.set(x+s*i,y,v,faces[(i//2+2*y+int(s>0))%len(faces)])
                b.set(edge,y,v,faces[((d+(y%3))//2+3*y+s)%len(faces)])
            b.fill(x+s*8,78,v,edge,78,v,EDGE if d<2 else PAVE)
            b.set(edge,78,v,EDGE)
        # 北面一段低墙回折至台侧，沿阶两格接平段。挡土石带与中阶石条分开。
        b.fill(x+7*s,79,z-39,x+7*s,81,z-38,'air')
        rail(b,x+8*s,z-39,x+12*s,z-39,79,'diorite_wall',4)
        b.fill(x+12*s,79,z-38,x+14*s,79,z-38,'diorite_wall')
        b.set(x+14*s,79,z-37,'diorite_wall')
        rail(b,x+15*s,z-37,x+15*s,z-31,79,'diorite_wall',3)
        # 图139斜石沿内有坡体。补齐沿后直至梯帮，不另辟通道。
        # 角上保留第二歇脚处的侧向开口，坡肩贴近压沿，草石分布与镜置推拟。
        # 台肩面高79，顺石带北落九格，趾留一层立面。镜置及分级推拟。
        for t in range(9):
            u=x+12*s
            v=z-48+t
            h=70+t
            if t>=3:
                b.set(u,68,v,faces[(t-3+s)%len(faces)])
            for y in range(69,h):
                b.set(u,y,v,faces[(t//2+3*y+s)%len(faces)])
            b.set(u,h,v,'andesite_stairs[facing=south]')
            for i in range(8,12):
                a=x+i*s
                crest=h-1+int((i,t) in ((8,1),(8,3),(9,3),(8,6),(9,7),(8,7),(10,7)))
                if crest>69:
                    b.fill(a,69,v,a,crest-1,v,'dirt')
                top='grass_block'
                if i==11 and t in (0,1,4,7,8):
                    top=faces[(t+s)%len(faces)]
                elif (t*3+i+s)%7==0:
                    top='moss_block'
                b.set(a,crest,v,top)
                if top=='grass_block' and (i+2*t+s)%5==0:
                    b.set(a,crest+1,v,'short_grass')

    # 样1203与样1704的台墙两端出山脚。图139看墙面，绢本看墙下坡。
    # 只在院外承接原有两侧土肩，保持正面、侧口、山道和上院压顶。
    for edge,side,profile in ((2776,-1,(12,10,8,6,4,2)),(2863,1,(8,7,7,6,6,5,4,3,3,2,2,1))):
        for j in range(-3,len(profile)+1):
            u=edge+j*side
            bank=profile[max(0,j-1)]
            # 西胁略陡，东侧绕开下院外墙，坡趾偏向山外，避免两角切成方台。
            for t in range(1,18):
                v=1886-t
                if j<=0 and v>=(1885 if side<0 else 1884):
                    continue
                d=t*(.92 if side<0 else .72)
                if j<=0:
                    d+=(-j)**1.48*1.6
                elif side>0 or j>1:
                    d+=.58*sin(j*.73-t*.44)*min(1,t*.25)
                rise=round(bank-d)
                if rise<=0:continue
                h=68+rise
                if any(b.get(u,y,v) not in (None,'air') for y in range(69,h+1)):
                    continue
                if rise>1:b.fill(u,69,v,u,h-1,v,'dirt')
                # 少数外露石接杂砌立面，不沿坡增设墙垣。
                lip=(j in (0,1) and t<=6) or (j==2 and t in (4,5,7))
                cap=faces[(u+3*v)%len(faces)] if lip else ('moss_block' if (u//2+v)%6==0 else 'grass_block')
                b.set(u,h,v,cap)
                if lip and rise>1:b.set(u,h-1,v,faces[(2*u+v)%len(faces)])
    # 西端斜入旧岗。长直土坎不再齐头划七行，保留最外一列山下旧径。
    for j in range(1,7):
        u=2776-j
        y=82-2*j
        for k in range(1,30):
            v=1886+k
            if b.get(u,y,v)!='grass_block':continue
            rise=round(max(0,1.55-hypot((k-6)/5,(j-4)/3))
                       +max(0,1.9-hypot((k-20)/6,(j-3)/2.7)))
            rock=(k-2*j in (-1,0,1) and j in (2,3,4)) or (k+j in (24,25) and j>=4)
            if rise:
                b.fill(u,y,v,u,y+rise-1,v,'dirt' if not rock else 'tuff')
            mat=faces[(k+j*2)%len(faces)] if rock else ('moss_block' if (k+2*j)%9<2 else 'grass_block')
            b.set(u,y+rise,v,mat)
    # 东墙角外露的一层原为通排砖背，背面按同一杂石面回包，保留实体墙芯。
    for u in range(2861,2864):
        for h in range(69,83):
            if b.get(u,h,1885)==STONE and (u==2863 or b.get(u,h,1886) in (None,'air')):
                b.set(u,h,1885,faces[(u+2*h+h//3)%len(faces)])


def guangyu_lake_gate(b,x,c):
    """门屋中线归入院北墙。明间开扇，两次间留槛窗。"""
    gate(b,x,69,c,15,9,'n','yellow','temple')
    # 红墙底部按绢本留双层灰色下碱，至门山墙和台墙为止。
    for s in (-1,1):
        u=x+31*s
        # 脊端落回单层吻头，避免从阶顶望湖时两头过高。
        b.set(x+s*6,82,c,'air')
        b.set(x+s*6,81,c,'sandstone_stairs[facing='+('east' if s<0 else 'west')+']')
        b.fill(x+9*s,70,c,u,70,c,PAVE)
        b.fill(u,70,c,u,70,c+34,PAVE)
    # 外额自前檐挑枋下垂。山门收向墙线，仍从原岸上视角看原位的额。
    b.fill(x-3,75,c-6,x+3,75,c-6,'dark_oak_log[axis=x]')
    tablet(b,x,74,c-6,'廣育宮','north')
    for t in (-1,1):
        b.fill(x-1,74,c+4*t,x+1,74,c+4*t,JADE)
    b.fill(x-2,69,c-5,x+2,69,c+5,EDGE)
    b.fill(x-1,69,c-4,x+1,69,c+4,PAVE)
    for s in (-1,1):
        u=x+s*3
        b.fill(u,71,c,u,73,c,RED)
        b.set(u,70,c,'polished_diorite')
        b.fill(u,75,c-6,u,75,c-4,'stripped_mangrove_log[axis=z]')
        b.set(u,74,c-6,'dark_oak_stairs[facing=south,half=top]')
        b.set(u,74,c-5,JADE)
        # 表现已向院内敞开的厚扇和门枢。明间留三格，不横设门槛。
        leaf=x+s*2
        b.fill(leaf,70,c,leaf,73,c+1,'mangrove_planks')
        for i in (70,73):
            b.fill(leaf,i,c,leaf,i,c+1,'stripped_mangrove_log[axis=z]')
        b.set(leaf,71,c+2,'polished_blackstone_button[face=wall,facing=south]')
        b.set(leaf,73,c-1,'dark_oak_stairs[half=top,facing=south]')
        # 木作通例的转轴、连楹和门枕归到真正的门扇转点。
        # 檐柱旁的两排垫石仍沿旧地坪，三格过门不设高槛。
        b.set(u,70,c-1,'polished_diorite_stairs[facing=south]')
        b.set(u,70,c+1,'polished_diorite_slab')
        b.fill(u,74,c+1,u,74,c+2,'dark_oak_log[axis=z]')
        b.fill(leaf,74,c+1,leaf,74,c+2,'stripped_mangrove_log[axis=z]')
        b.set(leaf,73,c+2,'dark_oak_stairs[half=top,facing=north]')
        b.set(u,73,c+1,'dark_oak_stairs[half=top,facing=north]')
        for t in (-1,1):
            # 止于侧墙的门山柱。檐下重置边扇和柱脚垫石。
            a=c+t*4
            b.fill(u,71,a,u,73,a,RED)
            b.set(u,70,a,'polished_diorite')
            b.set(u,74,a,'chiseled_sandstone')
            b.set(u,70,a+t,'polished_diorite_slab')
            b.set(u,69,a+2*t,'chiseled_stone_bricks')
            for i in (4,5,6):
                q=x+i*s
                b.set(q,70,a,STONE)
                b.set(q,71,a,'mangrove_planks')
                b.set(q,72,a,RED if i==5 else GLASS)
                b.set(q,73,a,FENCE)
                b.set(q,74,a,'stripped_mangrove_log[axis=x]')
        b.fill(x+s*7,70,c-2,x+s*7,74,c+2,'red_terracotta')
        b.fill(x+s*7,70,c,x+s*7,75,c,RED)
        b.fill(x+s*4,70,c+1,x+s*6,70,c+1,'dark_oak_slab')
        b.fill(x+s*6,71,c-1,x+s*6,73,c+1,'mangrove_fence')
        b.fill(x+s*6,74,c-2,x+s*6,74,c+2,'dark_oak_log[axis=z]')
        # 梁、桁与垫板。木件顺梁枋方向安置。
        b.fill(u,75,c-4,u,75,c+4,'stripped_mangrove_log[axis=z]')
        b.set(u,76,c,'dark_oak_planks')
        b.fill(x-6,76,c+s,x+6,76,c+s,'dark_oak_log[axis=x]')
    b.fill(x-6,74,c,x+6,74,c,'stripped_mangrove_log[axis=x]')
    b.fill(x-6,75,c,x+6,75,c,'dark_oak_log[axis=x]')
    b.fill(x-6,77,c,x+6,77,c,'dark_oak_log[axis=x]')


def guangyu_streamer(b,x,z,s):
    """绢本《夹镜鸣琴》远处双幡，朱杆、斜杆、金顶，黄地上青色曲纹。"""
    b.fill(x,71,z,x,113,z,RED)
    b.set(x,114,z,'warped_planks')
    b.set(x,115,z,GOLD)
    # 横杆外端上仰，两幡同向。相邻两列高度改变处叠一格，布缘牵住杆头。
    for i in range(-8,5):
        h=104-round(.4*i)
        b.set(x+i,h,z,'dark_oak_log[axis=x]')
        if i>-8 and h<104-round(.4*(i-1)):
            b.set(x+i,h+1,z,'dark_oak_planks')
    b.set(x-7,107,z,'red_terracotta')
    # 朱墨本与石印本《夹镜鸣琴》，斜杆低端有细索向杆身收回。
    # 以窄木栅示意，逐段搭接，收在下部支撑之上。结点高度推拟。
    for i,h in enumerate((101,97,93,89)):
        b.fill(x+4-i,h-4,z,x+4-i,h,z,'dark_oak_fence')
    # 展布上缘、下缘和花纹位置按放大画面的下垂曲线折合。两幅收梢不同。
    hems=((104,104),(103,104),(102,105),(101,105),(101,106),(100,106),(99,105),
          (99,104),(99,103),(99,103),(100,103),(100,102),(101,102),(101,101))
    bands=((),(),(103,),(103,),(102,104),(102,104),(102,),(101,102),(100,),(100,102),
           (101,),(101,),(),())
    for i,((lo,hi),marks) in enumerate(zip(hems,bands),1):
        if s<0 and i>10:
            lo,hi=lo+1,hi+1
        for y in range(lo,hi+1):
            mat='yellow_wool' if y not in (lo,hi) else 'yellow_terracotta'
            if y in marks:
                mat='cyan_terracotta' if i%3 else 'warped_planks'
            b.set(x-i,y,z,mat)
    for i in (-1,1):
        b.fill(x+i,70,z,x+i,72,z,'polished_diorite')
        b.set(x+i,73,z,'polished_diorite_slab')


def guangyu_arch(b,x,fz):
    """宫前坊见旧记。山门前夹杆石见遗址记述。沿用四柱三间三楼的推定，额心留素。"""
    b.fill(x-11,68,fz-3,x+11,68,fz+3,PAVE)
    b.fill(x-11,69,fz-3,x+11,70,fz+3,'air')
    # 山门前确有夹杆石记载。压沿和夹缝取意于同园遗例，不照搬别坊的雕饰。
    # 旧三路脚高与坊身轴距沿用。仅在铺地上表现阶条、边石和明间过路。
    for i in (-3,3):
        b.fill(x-11,68,fz+i,x+11,68,fz+i,EDGE)
    # 坊脚共落在一道窄长条基上，参照同园样019-1图意。明次间仍留原三路脚面。
    for i in (-11,11):
        b.fill(x+i,68,fz-2,x+i,68,fz+2,EDGE)
    b.fill(x-3,68,fz-2,x+3,68,fz+2,EDGE)
    for i in (-9,-4,4,9):
        a=x+i
        cap=81 if abs(i)==4 else 78
        # 一柱一槽，前后两石分别站地，平肩收头。侧看能读到两石之间的木脚。
        # 分槽的两石各有座边，临路处收在地平。石顶向木柱一侧升高半级。
        b.fill(a-1,68,fz-2,a+1,68,fz+2,'polished_diorite')
        b.fill(a,68,fz-2,a,68,fz+2,'andesite')
        b.fill(a,69,fz,a,cap,fz,RED)
        b.set(a,cap+1,fz,'cut_sandstone_slab')
        for s in (-1,1):
            b.set(a,69,fz+2*s,'polished_andesite_slab')
            b.set(a,69,fz+s,EDGE)
            b.set(a,70,fz+s,'polished_diorite')
            b.set(a,71,fz+s,'polished_diorite_stairs[facing='+('south' if s<0 else 'north')+']')
            b.set(a,70,fz+2*s,'stone_button[face=wall,facing='+('north' if s<0 else 'south')+']')
    for left,right,h in ((-9,-4,74),(-4,4,77),(4,9,74)):
        a,c=x+left,x+right
        b.fill(a+1,h-1,fz,c-1,h-1,fz,'dark_oak_log[axis=x]')
        b.fill(a+1,h,fz,c-1,h,fz,'warped_planks')
        b.fill(a+1,h+1,fz,c-1,h+2,fz,BEAM)
        b.fill(a+1,h+3,fz,c-1,h+3,fz,JADE)
        for u in (a+1,c-1):
            b.set(u,h-2,fz,'dark_oak_stairs[half=top,facing='+('west' if u==a+1 else 'east')+']')
            if left!=-4:
                b.set(u,h,fz,'prismarine_bricks')
        for s in (-1,1):
            row=fz+s
            b.fill(a+1,h+1,row,c-1,h+1,row,'stripped_mangrove_log[axis=x]')
            b.fill(a,h+2,row,c,h+2,row,JADE)
            b.fill(a+1,h+1,row+s,c-1,h+1,row+s,'stripped_dark_oak_log[axis=x]')
            b.fill(a+1,h+2,row+s,c-1,h+2,row+s,'dark_prismarine_slab')
            for u in (a,c):
                b.set(u,h-1,row,'chiseled_sandstone')
                b.set(u,h,row,RED)
                b.set(u,h+1,row,JADE)
                b.set(u,h+1,row+s,'dark_oak_stairs[half=top,facing='+('south' if s<0 else 'north')+']')
                b.set(u,h+2,row+s,JADE)
                b.set(u,h+3,row+s,'dark_prismarine_slab')
            if left==-4:
                b.fill(x-1,h,row,x+1,h,row,'blue_terracotta')
                b.fill(x-1,h-1,row,x+1,h-1,row,'dark_oak_slab[type=top]')
                for u in (x-2,x+2):
                    b.set(u,h,row,'chiseled_sandstone')
                    b.set(u,h-1,row,'dark_oak_stairs[half=top,facing='+('east' if u<x else 'west')+']')
                for u in (a+1,c-1):
                    b.set(u,h,row,'cut_sandstone_slab[type=top]')
            else:
                b.fill(a+2,h,row,c-2,h,row,'warped_slab[type=top]')


def guangyu_wing(b,xx,c,s):
    """据样1704纵向三格、样1203相向屋列；图84借中阶。后檐不通院墙。
    侧殿用途无清单。保留明间礼拜空间，两次间只作木案与壁龛。"""
    # i正值向院，j正值向南。保留殿身与原屋顶，三间取近等面阔，槛窗后退一格。
    def u(i):
        return xx-s*i

    def span(i,y,j,k,h,l,mat):
        b.fill(u(i),y,c+j,u(k),h,c+l,mat)

    def dot(i,y,j,mat):
        b.set(u(i),y,c+j,mat)

    hall(b,xx,84,c,25,11,3,1,'gable','yellow','temple','e' if s<0 else 'w',
         2,h=8,overhang=2,interior=False)
    # 两殿后檐和围墙间仅剩台基。收掉通用殿座在外墙背后伸出的后踏和两侧垂带。
    span(-8,84,-4,-8,84,4,'air')
    # 图74东配殿三格纵向约17、14、16像素。前檐、槛墙、贴后墙木柱同轴。
    axes=(-12,-4,4,12)
    span(-5,86,-11,-5,86,11,STONE)
    span(-5,87,-11,-5,90,11,'red_terracotta')
    span(-5,91,-11,-5,91,11,JADE)
    for k in (-1,1):
        dot(-5,86,4*k,'polished_diorite')
        span(-5,87,4*k,-5,91,4*k,RED)
        span(-4,92,5*k,1,92,5*k,'dark_oak_planks')
    span(2,86,-12,5,91,12,'air')
    span(2,91,-12,2,91,12,JADE)
    span(5,91,-12,5,91,12,JADE)
    span(2,92,-12,2,92,12,'stripped_mangrove_log[axis=z]')
    # 槛墙分扇，明间中留五格通口，次间暗红下裙上托白纱窗。
    for j in axes:
        for i in (2,5):
            dot(i,86,j,'polished_diorite')
            span(i,87,j,i,90,j,RED)
            dot(i,91,j,'chiseled_sandstone')
        span(-5,92,j,5,92,j,'stripped_mangrove_log[axis=x]')
        span(3,91,j,4,91,j,BEAM)
    for j in range(-11,12):
        if j in axes:continue
        d=abs(j)
        if d<=2:
            dot(2,90,j,'mangrove_trapdoor[half=top]')
        else:
            span(2,86,j,2,87,j,'mangrove_planks' if d<4 else 'stone_bricks')
            span(2,88,j,2,89,j,FENCE if d in (3,5,8,11)else GLASS)
            dot(2,90,j,'mangrove_planks')
        dot(5,91,j,'blue_terracotta' if d in (0,8) else JADE)
    # 廊头各下两级。南向短踏接殿旁路，北向短踏避让西院耳门。
    dot(6,84,0,STONE)
    dot(6,85,0,EDGE)
    for k in (-1,1):
        span(3,86,13*k,4,90,15*k,'air')
        span(3,85,14*k,4,85,14*k,'stone_brick_stairs[facing='+('north' if k>0 else 'south')+']')
        span(3,84,14*k,4,84,14*k,STONE)
        span(3,84,15*k,4,84,15*k,'stone_brick_stairs[facing='+('north' if k>0 else 'south')+']')
        # 图84配殿廊前见通长浅色台沿和分立的柱脚，去掉两次间原拟的长凳。
        span(6,84,k,6,84,k*12,STONE)
        span(6,85,k,6,85,k*12,EDGE)
        span(5,86,5*k,5,86,11*k,'air')
        # 中踏旁侧用条石顺坡接台缘；步级和廊头踏步不迁。
        face='west' if s<0 else 'east'
        for i in (7,8):
            dot(i,93-i,4*k,'polished_diorite_stairs[facing='+face+']')
        dot(6,86,4*k,'polished_diorite')
        # 侧屋内檐沿明间两柱列续做穿枋，次间置矮案，不立神主。
        span(-4,91,k*4,1,91,k*4,'dark_oak_log[axis=x]')
        span(-4,87,k*4,-3,87,k*4,'mangrove_planks')
        span(-4,88,k*4,-3,90,k*4,FENCE)
        span(-2,87,k*4,-2,90,k*4,RED)
        span(-1,90,k*4,1,90,k*4,'dark_oak_slab[type=top]')
        span(-4,86,k*7,-4,89,k*10,'spruce_planks')
        span(-3,86,k*7,-3,86,k*10,'dark_oak_slab[type=top]')
        for j in (7,10):dot(-3,86,j*k,BEAM)
        span(-3,90,k*7,-3,90,k*10,'spruce_slab')
        span(-3,91,k*7,-4,91,k*10,'dark_oak_planks')
        dot(-3,87,k*8,'flower_pot')
        dot(-3,87,k*10,'lantern')
    span(-5,86,-3,-5,90,3,'red_terracotta')
    span(-5,91,-4,-5,91,4,BEAM)
    # 槅扇后退，借侧光照亮空龛。殿后不穿门。
    for j in (-3,3):
        span(-4,86,j,-4,90,j,RED)
        dot(-4,86,j,'polished_diorite')
    span(-4,91,-3,-4,91,3,'dark_oak_log[axis=z]')
    span(-4,86,-2,-4,86,2,'polished_diorite')
    span(-4,87,-2,-4,87,2,'dark_oak_slab[type=top]')
    for j in (-2,2):dot(-4,87,j,'chiseled_sandstone')
    span(-3,86,-2,-3,86,2,'dark_oak_slab[type=top]')
    for j in (-2,2):
        dot(-3,86,j,BEAM)
        dot(-3,87,j,'yellow_candle[candles=2,lit=true]')
    dot(-3,87,0,'flower_pot')
    span(-1,85,-1,0,85,1,'red_wool')
    # 《圆明园大木作定例》所列五架、三架梁和桁条分层落架。
    # 不把工料例当成这两座配殿的丈尺档。下梁柱轴十格，内收至六格。
    for k in (-1,1):
        j=k*4
        span(-5,92,j,5,92,j,'stripped_dark_oak_log[axis=x]')
        span(-3,93,j,3,93,j,'stripped_mangrove_log[axis=x]')
        span(-1,94,j,1,94,j,'dark_oak_log[axis=x]')
        for i in (-2,2):
            dot(i,93,j,'stripped_dark_oak_log')
        span(2,91,j,5,91,j,'dark_oak_log[axis=x]')
        dot(2,90,j,'stripped_mangrove_log')
        dot(-2,86,j,'polished_diorite')
        # 敞扇贴近内柱，正中和两边保留人行与视线。
        span(1,86,3*k,1,87,3*k,'mangrove_planks')
        span(1,88,3*k,1,89,3*k,'mangrove_fence')
        dot(1,90,3*k,'dark_oak_slab[type=top]')
        # 次间窗内有低槛，槛上分格。下槛落在台基上。
        span(2,87,5*k,2,87,11*k,'stripped_mangrove_log[axis=z]')
        for t in (5,8,11):
            span(2,88,t*k,2,89,t*k,RED)
        for t in (6,7,9,10):
            dot(2,90,t*k,FENCE)
        # 槅扇下裙与上棂之间横抹，门前不伸出地枕，留两格沿廊并行。
        span(1,87,3*k,2,87,3*k,'stripped_mangrove_log[axis=x]')
        span(1,90,3*k,2,90,3*k,'dark_oak_log[axis=x]')
        for t in (4,12):
            dot(4,90,t*k,'dark_oak_stairs[half=top,facing='+('east' if s<0 else 'west')+']')
    for i in (-3,3):
        span(i,93,-11,i,93,11,'stripped_dark_oak_log[axis=z]')
    span(0,95,-11,0,95,11,'dark_oak_log[axis=z]')
    # 次间两扇格窗夹明间。各榀廊枋出木头，承托跨在檐下，不侵南北廊道。
    for k in (-1,1):
        for j in (4*k,12*k):
            dot(5,91,j,JADE)
            dot(6,91,j,'stripped_dark_oak_log[axis=x]')
            dot(6,92,j,'dark_prismarine_slab[type=top]')
            dot(5,90,j,RED)
            dot(3,90,j,'spruce_stairs[half=top,facing='+('west' if s<0 else 'east')+']')
        for j in (6,7,9,10):
            dot(2,88,k*j,GLASS)
            dot(2,89,k*j,GLASS)
        for j in (5,8,11):
            dot(2,90,k*j,'stripped_spruce_log')
    # 早画可见山面红墙、灰色下碱和青枋。檐廊北、南两端仍各通一条路。
    for j in (-12,12):
        span(-4,86,j,1,86,j,STONE)
        span(-4,87,j,1,90,j,'red_terracotta')
        span(-4,91,j,1,91,j,JADE)
        span(-2,91,j,-1,91,j,'blue_terracotta')
        for i in (-2,2):
            dot(i,93,j,'yellow_terracotta')
        for i in (-1,1):
            dot(i,94,j,'yellow_terracotta')
    # 透过上部可见龛背，上枋与案沿相应。不设神主，不移正殿雕件。
    span(-5,88,-2,-5,90,2,'mangrove_planks')
    span(-4,89,-2,-4,90,2,'dark_oak_fence')
    span(-4,88,-2,-4,88,2,'stripped_mangrove_log[axis=z]')
    span(-3,90,-2,-3,90,2,'dark_oak_slab[type=top]')
    span(-3,91,-3,-3,91,3,'dark_oak_log[axis=z]')
    for j in (-3,3):
        dot(-3,90,j,'chiseled_sandstone')
        dot(-4,90,j,RED)
    # 矮案下留空，柱脚以两道地栿收住木隔断。
    for j in (-4,4):
        span(-4,86,j,-3,86,j,'dark_oak_log[axis=x]')


def guangyu_offering(b,x,z):
    """《乾隆御品圆明园》142 页记上至广育宫拈香。案式和器数均从简推拟。"""
    # 西东两侧不套用通用寺殿的另一重神龛，留出绕屏到后檐的通道。
    # 主案两头牙板、居中小炉及一对矮瓶。上下两额不动。
    a=z+14
    for i in (-1,1):
        b.fill(x+i*3,86,a,x+i*3,86,a+1,BEAM)
        b.set(x+i*2,86,a,BEAM)
        b.set(x+i*3,87,a,'decorated_pot')
        b.fill(x+i*5,87,z+18,x+i*5,91,z+18,'dark_oak_planks')
        b.fill(x+i*6,86,z+18,x+i*6,91,z+18,RED)
        b.set(x+i*6,86,z+18,'polished_diorite')
        b.fill(x+i*3,92,z+18,x+i*6,92,z+18,'dark_oak_log[axis=x]')
    b.set(x,87,a,'cauldron')
    b.fill(x-1,85,a-2,x+1,85,a-1,'red_wool')
    # 额下收一层木框。殿中主位只做纹心，仍与旁侧移入的雕件意向分开。
    # 图139旁文所记银胎、点翠和石台取色于石英与青碧木料，不据此定原位。
    b.set(x,89,z+18,GOLD)
    for s in (-1,1):
        b.fill(x+s,88,z+18,x+s,89,z+18,'stripped_spruce_log')
        # 保持绕案的通路，烛置于案上的两个矮座，不在供桌两侧另设神位。
        b.set(x+2*s,87,a,'chiseled_sandstone')
        b.set(x+2*s,88,a,'yellow_candle[candles=3,lit=true]')
        b.set(x+s,86,a,'dark_oak_stairs[facing='+('east' if s>0 else 'west')+',half=top]')
        # 银胎竹饰仅取瘦茎、石座与青叶的层次。靠屏设银色细干，左右青枝不并成柱。
        b.fill(x+4*s,87,z+17,x+4*s,88,z+17,'iron_bars')
        b.fill(x+4*s,87,z+18,x+4*s,88,z+18,'dark_oak_trapdoor[open=true,facing=north]')
        b.set(x+4*s,89,z+17,'warped_trapdoor[half=bottom]')
        b.set(x+4*s,90,z+17,'dark_prismarine_stairs[half=top,facing='+('east' if s>0 else 'west')+']')
        b.set(x+5*s,86,z+17,'polished_diorite_stairs[facing='+('west' if s>0 else 'east')+']')
        b.fill(x+3*s,91,z+18,x+5*s,91,z+18,'stripped_dark_oak_log[axis=x]')
        b.set(x+5*s,91,z+17,'dark_oak_stairs[half=top,facing=south]')
        # 两次间采光较暗，悬灯偏出次间柱轴，正面仍可直望两额。
        b.fill(x+6*s,94,z+15,x+8*s,94,z+15,'dark_oak_log[axis=x]')
        b.fill(x+7*s,92,z+15,x+7*s,93,z+15,'chain')
        b.set(x+7*s,91,z+15,LAMP)


def guangyu_trusses(b,x,z):
    # 三间前廊柱距 9、10、9。用两道内梁把穿堂柱列接到下金桁，
    # 额枋下的开扇只占门边两格。屏前与屏后可通，仍可贴近竹饰。
    for k in (-1,1):
        q=x+k*5
        b.fill(q,94,z+8,q,94,z+22,'dark_oak_log[axis=z]')
        for t in (-1,1):
            u=z+15+t*4
            b.fill(q,95,u,q,96,u,'stripped_mangrove_log')
        b.fill(q,96,z+12,q,96,z+18,'dark_oak_log[axis=z]')
        b.fill(q,97,z+13,q,97,z+17,'stripped_mangrove_log[axis=z]')
        b.set(q,98,z+15,'dark_oak_log')
        b.fill(q,93,z+9,q,93,z+10,'stripped_dark_oak_log[axis=z]')
        # 柱头木托与廊下短枋。两扇向内打开，净宽五格。
        b.set(q,92,z+9,'dark_oak_stairs[half=top,facing=north]')
        b.set(q,92,z+10,'dark_oak_stairs[half=top,facing=south]')
        u=x+k*3
        b.fill(u,86,z+11,u,87,z+12,'mangrove_planks')
        # 明间两侧原留一格整板。外扇留在槛上，内扇向里转，裙板、横抹、棂心同高。
        # 木作通例可证做法，不能证此殿扇数。扇端不越过第二排，保留绕案通路。
        jamb=x+4*k
        b.fill(jamb,86,z+11,u,86,z+11,'mangrove_planks')
        b.fill(jamb,87,z+11,u,87,z+11,'stripped_mangrove_log[axis=x]')
        b.set(u,87,z+12,'stripped_mangrove_log[axis=z]')
        b.fill(u,88,z+11,u,90,z+12,FENCE)
        b.fill(jamb,88,z+11,jamb,90,z+11,FENCE)
        b.set(jamb,91,z+11,'stripped_mangrove_log[axis=x]')
        b.fill(u,91,z+11,u,91,z+12,'stripped_mangrove_log[axis=z]')
        b.set(jamb,92,z+11,'dark_oak_log[axis=x]')
        b.fill(u,92,z+11,u,92,z+12,'dark_oak_log[axis=z]')
        b.fill(x+6*k,87,z+11,x+13*k,87,z+11,'stripped_mangrove_log[axis=x]')
        for i in (7,10,12):
            b.fill(x+k*i,88,z+11,x+k*i,91,z+11,RED)
        for i in (6,8,9,11,13):
            b.fill(x+k*i,88,z+11,x+k*i,91,z+11,GLASS)
            b.set(x+k*i,92,z+11,FENCE)
        for i in (6,13):
            b.set(x+k*i,92,z+8,'dark_oak_stairs[half=top,facing='+('east' if (i==6)==(k<0) else 'west')+']')
        # 后檐保留中口。上枋不再在无额文处留下空的蓝额。
        b.fill(x+6*k,93,z+8,x+13*k,93,z+8,'stripped_mangrove_log[axis=x]')
    b.fill(x-1,93,z+22,x+1,93,z+22,JADE)
    for i in (-4,4):
        b.fill(x-10,96,z+15+i,x+10,96,z+15+i,'stripped_dark_oak_log[axis=x]')
    for i in (-1,1):
        b.fill(x-7,98,z+15+i,x+7,98,z+15+i,'dark_oak_log[axis=x]')
    b.fill(x-7,99,z+15,x+7,99,z+15,'stripped_mangrove_log[axis=x]')
    # 屏眉下收两侧木托，贴金心与白石座都保持可见。
    b.fill(x-6,93,z+18,x+6,93,z+18,'dark_oak_log[axis=x]')
    b.fill(x-3,92,z+17,x+3,92,z+17,'stripped_mangrove_log[axis=x]')
    for s in (-1,1):
        b.set(x+3*s,91,z+17,'chiseled_sandstone')
        b.set(x+6*s,91,z+17,'dark_oak_stairs[facing=south,half=top]')


def guangyu_joinery140(b,x,z):
    """样1203北墙角屋及西院折屋。檐墙压接和收步按模型高差推拟。
    山门明间仍露梁，次间只作素板。坊柱和三楼仍用旧拟制，不另立屋。"""
    c=z-65
    for s in (-1,1):
        u=x+s*24
        # 黄瓦墙里口接灰卷棚。南檐端原有横木，止于木前，不盖过它。
        b.fill(u-s*5,75,c+1,u+s*6,75,c+1,'cut_sandstone')
        b.fill(u+s*6,75,c+2,u+s*6,75,c+11,'cut_sandstone')
        for i in (-4,0,5):
            b.set(u+s*i,74,c+1,'spruce_stairs[facing=south,half=top]')
        for j in (2,6,11):
            b.set(u+6*s,74,c+j,'spruce_stairs[half=top,facing='+('east' if s<0 else 'west')+']')
        # 两侧台沿落脚在院内，仍从南门入屋。外墙与房后都不穿口。
        for i in (-5,6):
            b.set(u+s*i,69,c+12,'polished_diorite_stairs[facing=north]')
        # 次间窗内格下安地栿，边座接入。枋下无吊物，左右平顶绕开连楹和额。
        b.fill(x+6*s,70,c-1,x+6*s,70,c+1,'dark_oak_log[axis=z]')
        for t in (-1,1):
            for i in (4,5,6):
                a=x+s*i
                b.fill(a,75,c+t,a,75,c+3*t,
                       'stripped_spruce_log[axis=z]' if i==5 else 'spruce_slab[type=top]')
            # 坊两侧楼檐下的出挑从柱上承起。夹杆石仍分前后，不添坊额。
            for i in (4,9):
                b.set(x+s*i,72,z-79+t,'dark_oak_stairs[half=top,facing='+('south' if t<0 else 'north')+']')
    # 西院北屋压到院墙。西端从旧瓦垄下收，东山补顺木和短托，廊前仍下旧阶。
    a=x-51
    b.fill(a,90,z-28,a,90,z-22,'deepslate_tiles')
    b.fill(a,90,z-29,a+15,90,z-29,'deepslate_tiles')
    b.fill(a+1,91,z-29,a+14,91,z-29,'deepslate_tile_slab')
    for i in (0,15):
        b.set(a+i,91,z-29,'polished_deepslate_slab')
    b.fill(a+15,90,z-28,a+15,90,z-24,'dark_oak_log[axis=z]')
    for j in (-27,-24):
        b.set(a+15,89,z+j,'dark_oak_stairs[half=top,facing=west]')


def guangyu_west_lodge(b,x,z):
    """样1704、样1203的西附院。北横屋与西纵屋各有一列，保留东边耳门。
    只据分格试作三间，不由房列指定库、值、祀等用途。地坪脚高84。
    """
    tx,tz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    shaft='stripped_spruce_log'
    # 北横屋背北墙，读图折算全宽约二十格。现院门在东北，东梢让出门道。
    # 北后檐落于既有墙瓦，靠西一列不拆共墙。南面明间落地扇，次间支窗。
    left,right=x-50,x-37
    back,front=z-28,z-22
    cols=(left,left+4,right-4,right)
    b.fill(left,84,back,right,84,front,EDGE)
    b.fill(left+1,84,back+1,right-1,84,front,'spruce_planks')
    b.fill(left,85,back,right,89,front,'air')
    b.fill(left,85,back,right,89,back,WHITE)
    b.fill(left,85,back,right,85,back,STONE)
    for u in (left,right):
        b.fill(u,85,back,u,89,front-2,WHITE)
        b.fill(u,85,back,u,85,front-2,STONE)
        b.fill(u,90,back,u,90,front,tz)
    # 向耳门借侧光，保留整面后墙，不另凿院墙。
    b.fill(right,86,back+1,right,88,back+3,GLASS)
    b.fill(right,86,back+2,right,88,back+2,shaft)
    for j in (back,front-2,front):
        b.fill(left,90,j,right,90,j,tx)
        for u in cols:
            b.set(u,85,j,'polished_diorite')
            b.fill(u,86,j,u,89,j,shaft)
            if j==front:b.set(u,89,j,JADE)
    for u in cols:
        b.fill(u,90,back,u,90,front+1,tz)
        b.set(u,89,front+1,'dark_oak_stairs[facing=north,half=top]')
        b.fill(u,91,back+1,u,91,front-1,'stripped_spruce_log[axis=z]')
        b.fill(u,92,back+2,u,92,front-2,tz)
    # 西侧屋的山面在对面，北屋前檐下横穿。明间两扇向里收。
    for u in range(left+1,right):
        if u in cols:continue
        if cols[1]<u<cols[2]:
            if u in (cols[1]+1,cols[2]-1):
                b.fill(u,85,front-3,u,86,front-2,'spruce_planks')
                b.fill(u,87,front-3,u,88,front-2,'spruce_fence')
            b.set(u,89,front-2,'dark_oak_trapdoor[half=top]')
        else:
            b.set(u,85,front-2,STONE)
            b.set(u,86,front-2,'stripped_spruce_log[axis=x]')
            b.fill(u,87,front-2,u,88,front-2,shaft if u in (left+2,right-2) else GLASS)
            b.set(u,89,front-2,'spruce_fence')
            b.set(u,89,front-1,'spruce_trapdoor[half=top]')
    for u in range(cols[1]+1,cols[2]):
        b.set(u,84,front+1,'stone_brick_stairs[facing=north]')
    for u in (cols[1],cols[2]):b.set(u,84,front+1,'polished_andesite_slab')
    # 前廊从东头下到门内，两屋之间留一格小路。
    b.fill(right+1,84,front-1,right+1,84,front,'stone_brick_stairs[facing=west]')
    b.fill(right+2,83,front-1,right+3,83,front+1,EDGE)
    b.fill(left+1,85,back+1,left+3,85,back+1,'spruce_slab')
    b.fill(right-3,85,back+1,right-1,85,back+1,'spruce_slab')
    b.fill(cols[1]+1,85,back+1,cols[2]-1,85,back+1,'dark_oak_slab[type=top]')
    for u in (cols[1]+1,cols[2]-1):
        b.set(u,85,back+1,BEAM)
    b.fill(left,90,back+2,right,90,back+2,tx)
    b.set(left+6,89,back+2,LAMP)
    # 灰瓦屋的山面参图84，椽头向院内悬出。露明脊线止于两山。
    for j in range(back,front+2):
        k=min(j-back+1,front+1-j)
        y=91+k//2
        if y>91:
            b.fill(left,91,j,right,y-1,j,'dark_oak_planks')
            for u in (left,right):b.fill(u,91,j,u,y-1,j,WHITE)
        b.fill(left-1,y,j,right+1,y,j,'deepslate_tile_slab' if k%2==0 else 'deepslate_tiles')
        for u in (left-1,right+1):
            if y>91:b.fill(u,91,j,u,y-1,j,tz)
            b.set(u,y,j,'polished_deepslate_slab' if k%2==0 else 'polished_deepslate')
    b.fill(left-1,93,back+3,right+1,93,back+3,'polished_deepslate')
    for u in (left-1,right+1):b.set(u,94,back+3,'deepslate_brick_slab')
    for u in range(left+1,right):
        if u not in cols:b.set(u,90,front+1,'spruce_slab[type=top]')
    # 西纵屋南收两格，北山外不和横屋前阶叠合，东向阶口仍在原站视线内。
    a,c=x-44,z-10
    hall(b,a,84,c,17,9,3,1,'juan','gray','garden','e',1,h=6,overhang=1,
         interior=False)
    b.fill(a-4,85,c-7,a-4,89,c+7,WHITE)
    b.fill(a-4,85,c-7,a-4,85,c+7,STONE)
    b.fill(a-6,84,c-2,a-6,84,c+2,'air')
    b.fill(a-3,85,c-6,a-3,85,c+6,'spruce_slab')
    for s in (-1,1):
        j=c+3*s
        b.fill(a-4,86,j,a-4,89,j,shaft)
        b.fill(a-3,90,j,a+3,90,j,tx)
        b.fill(a+4,85,c+2*s,a+4,86,c+2*s,'spruce_planks')
        b.fill(a+4,87,c+2*s,a+4,88,c+2*s,'spruce_fence')
        b.fill(a+4,89,c+2*s,a+4,89,c+3*s,tz)
        b.fill(a-2,85,c+6*s,a+2,85,c+6*s,'dark_oak_slab[type=top]')
        for u in (a-2,a+2):b.set(u,85,c+6*s,BEAM)
    b.fill(a+4,89,c-2,a+4,89,c+2,tz)
    b.fill(a,90,c-7,a,90,c+7,tz)
    b.set(a,89,c,LAMP)
    b.fill(a+7,83,z-26,a+10,83,c,EDGE)
    b.fill(a+7,83,c-2,a+7,83,c+2,EDGE)
    b.fill(a+7,83,z-26,x-30,83,z-24,EDGE)
    # 台面与宫墙相接。耳门位置延用旧模，侧扇收在墙内，净口在 Z1888–1890。
    gate_x=x-31
    b.fill(gate_x,84,z-26,gate_x,88,z-24,'air')
    b.fill(gate_x,89,z-27,gate_x,89,z-23,tz)
    for u in (z-27,z-23):
        b.set(gate_x,84,u,'polished_diorite')
        b.fill(gate_x,85,u,gate_x,88,u,RED)
        b.fill(gate_x-1,84,u,gate_x-2,87,u,'mangrove_planks')
        b.fill(gate_x-1,88,u,gate_x-2,88,u,tx)
        b.set(gate_x-1,89,u,tx)
    b.fill(gate_x-1,89,z-26,gate_x-1,89,z-24,'dark_oak_slab[type=top]')


def guangyu_corner_room(b,u,v,s):
    """样1704、1203的角屋近方，外缘贴近墙角。北墙及外山各收近一格，
    内侧檐柱与旧堂前石踏不动。灰卷棚白边借图84，门窗和起架推拟。"""
    # i 朝外，j 朝南，院墙在 i=7 与 j=-7。后檐和外山的盖瓦止在墙内檐上方。
    def setp(i,y,j,mat):
        b.set(u+s*i,y,v+j,mat)
    def panel(i,y,j,k,h,l,mat):
        b.fill(u+s*i,y,v+j,u+s*k,h,v+l,mat)
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    wood='stripped_spruce_log'
    panel(-5,69,-6,6,69,5,EDGE)
    panel(-3,69,-4,4,69,2,'spruce_planks')
    panel(-4,70,-5,5,74,4,'air')
    # 外山和后墙跟随红墙转折，不再向院墙的窄隙开窗。
    for i in (-4,5):
        panel(i,70,-5,i,71,4,STONE)
        panel(i,72,-5,i,74,4,WHITE)
        panel(i,75,-5,i,75,4,tz)
    panel(-4,70,-5,5,71,-5,STONE)
    panel(-4,72,-5,5,74,-5,WHITE)
    for i in (-4,-2,2,5):
        for j in (-5,4):
            if j==4 and abs(i)==2:continue
            setp(i,70,j,'polished_diorite')
            panel(i,71,j,i,75,j,wood)
    for j in (-5,4):
        panel(-4,75,j,5,75,j,tx)
    # 朝院一侧见光。高窗贴梁，窗下留座，外山内侧留搁板，不定房间用途。
    panel(-4,71,-3,-4,71,2,tx)
    panel(-4,72,-3,-4,73,2,GLASS)
    panel(-4,74,-3,-4,74,2,tz)
    for j in (-1,0):
        panel(-4,72,j,-4,73,j,wood)
    panel(-3,70,-2,-3,70,1,'spruce_slab')
    panel(4,70,-3,4,70,1,'spruce_slab[type=top]')
    for j in (-3,1):
        setp(4,71,j,'spruce_slab')
    panel(4,72,-3,4,72,1,tz)
    panel(-2,70,-4,2,70,-4,'dark_oak_slab[type=top]')
    # 门扇收在门内。东、西房都留旧三格口和侧窗，沿旧路在檐下出入。
    for k in (-1,1):
        i=k*2
        panel(i,70,3,i,74,3,wood)
        panel(i,70,2,i,71,2,'spruce_planks')
        setp(i,72,2,'spruce_fence')
        setp(i,73,2,'dark_oak_slab[type=top]')
        for a in ((-3,) if k<0 else (3,4)):
            setp(a,70,3,STONE)
            panel(a,71,3,a,72,3,GLASS)
            setp(a,73,3,'spruce_fence')
    panel(-4,74,3,5,74,3,tx)
    panel(-1,73,3,1,73,3,tx)
    panel(-1,73,4,1,73,4,'dark_oak_slab[type=top]')
    b.fill(u-1,69,v+5,u+1,69,v+5,'stone_brick_stairs[facing=north]')
    b.fill(u-1,68,v+4,u+1,68,v+11,PAVE)
    # 双脊檩之间走圆，外留浅色山沿。图84近角可见浅色线连到两坡出檐。
    for i in (-2,2):
        panel(i,75,-5,i,75,5,tz)
        setp(i,74,5,'spruce_stairs[facing=north,half=top]')
    panel(-4,74,-1,5,74,-1,tx)
    setp(0,73,-1,LAMP)
    for j in range(-6,6):
        d=min(abs(j),abs(j+1))
        rise=(6,5,3,1,0,0)[d]
        h=76+rise//2
        if h>76:
            panel(-5,76,j,6,h-1,j,tx if d in (0,2) else 'dark_oak_planks')
            for i in (-4,5):
                panel(i,76,j,i,h-1,j,WHITE)
        panel(-4,h,j,5,h,j,'deepslate_tiles' if rise%2 else 'deepslate_tile_slab')
        for i in (-5,6):
            setp(i,h,j,'polished_diorite' if rise%2 else 'polished_diorite_slab')
            if h>76:setp(i,h-1,j,'smooth_stone')
        if j==5:
            panel(-5,75,j,5,75,j,tx)
        # 图上看不清交接缝。原黄瓦墙头滴水在 Y75，灰瓦搭在其上一层。
        if d<5:
            setp(-5,75,j,tz)
    for j in (-3,2):
        panel(-3,76,j,4,76,j,tx)
    # 跨梁在前后柱线内，柱顶承住较高的南北两檩。
    for i in (-2,2):
        panel(i,76,-3,i,76,2,tz)
        panel(i,77,-1,i,77,0,'stripped_spruce_log[axis=z]')


def guangyu_lakeside148(b):
    """广育宫北向山门与南屏东渡。侧步和桥头栏折按现有台基、梁阶推拟。"""
    # 坊的次间对着山门槛窗。原正门石踏两肩各补半步，登台横折，不把槛窗当门。
    for s in (-1,1):
        for z in (1843,1855):
            for i in (5,6,7):
                b.set(2828+s*i,69,z,'polished_diorite_slab')
    # 两堍首排五格石踏原有一边被折栏抵死。折角退回端柱旁，原柱与桥下均不动。
    for x,z,d in ((2960,1848,1),(3004,1836,-1)):
        u=x+d
        b.set(u,69,z-3*d,'air')
        b.set(u,68,z-3*d,EDGE)
        b.set(x,68,z-4*d,'polished_diorite')
        b.set(x,69,z-4*d,'mangrove_fence')


def guangyu_courts(b,x,z):
    """样1203的两层院地。北侧为下院，西侧窄院的门和房内布置从简拟设。"""
    # 北墙在湖路之南。先做院地，再落墙、牌坊和长阶，不动原水埠与湖岸。
    front=z-65
    for s in (-1,1):
        b.fill(x+8*s,68,front,x+31*s,68,z-31,PAVE)
        b.fill(x+8*s,69,front,x+31*s,76,z-31,'air')
        # 台阶两边的旧土路在外墙前向北折，仍能绕到门外湖路，不另凿墙门。
        for w in range(32,38):
            xx=x+s*w
            end=z-(47 if s<0 else 51)
            b.fill(xx,68,front-6,xx,68,end+3,'grass_block')
            b.fill(xx,69,front-6,xx,70,end+3,'air')
            if 33<=w<=35:
                b.fill(xx,67,front-6,xx,67,end+1,'dirt')
                b.fill(xx,68,front-6,xx,68,end+1,'gravel')
            if w>=34:
                b.fill(xx,67,end-1,xx,67,end+1,'dirt')
                b.fill(xx,68,end-1,xx,68,end+1,'gravel')
        b.fill(x+10*s,68,front-7,x+35*s,68,front-5,PAVE)
        b.fill(x+10*s,69,front-7,x+35*s,70,front-5,'air')
        b.fill(x+10*s,68,front+13,x+29*s,68,z-32,'grass_block')
        b.fill(x+10*s,68,z-47,x+28*s,68,z-45,EDGE)
        b.fill(x+13*s,68,front+5,x+15*s,68,z-32,PAVE)
        b.fill(x+6*s,68,front+6,x+21*s,68,front+8,EDGE)
        wall(b,x+31*s,69,front,x+31*s,z-31,height=7,color='red',tile='yellow')
        wall(b,x+31*s,69,front,x+7*s,front,height=7,color='red',tile='yellow')
        # 两角小屋见图84。灰卷棚的开口朝院内，不将屋名、神位坐实。
        xx=x+24*s
        guangyu_corner_room(b,xx,front+7,s)
        # 幡杆按前院两点排布，图84仅供斜撑和幡悬挂方式参考。
        px,pz=x+21*s,z-44
        b.fill(px-1,69,pz-1,px+1,70,pz+1,'polished_diorite')
        for dx,dz in ((5*s,-6),(5*s,6),(-5*s,5)):
            b.set(px+dx,69,pz+dz,'chiseled_stone_bricks')
            b.branch(px+dx,70,pz+dz,px,85,pz,RED)
        guangyu_streamer(b,px,pz,s)
        # 图84两幡之前有树，取图140松的形态。避开斜撑，留通两角小屋的路。
        tree(b,(x+11*s)/4+64,(front+14)/4+288,15 if s<0 else 17,'pine')
    b.fill(x-11,68,front-7,x+11,68,front-1,PAVE)
    b.fill(x-7,68,front-6,x+7,68,front+4,EDGE)
    guangyu_lake_gate(b,x,front)
    # 1196 与 1203 均画出西折的院线。按现有台高续砌边墙，西房不另题名。
    a=x-51
    pier(b,a+9,z-13,10,16,83,'cobblestone',66)
    b.fill(a,83,z-29,x-31,83,z+3,PAVE)
    b.fill(a-1,83,z-29,a-1,83,z+3,EDGE)
    # 图139的毛石面和齐平压顶沿用至西院。墙端由低到高收坡。
    rng=Random(1203)
    for h in range(68,83):
        tx=a-1
        while tx<x-31:
            end=min(x-32,tx+rng.choice((1,1,2,3)))
            b.fill(tx,h,z-29,end,h,z-29,rng.choice(('stone','cobblestone','andesite','tuff')))
            tx=end+1
    for j in (-29,3):
        wall(b,a,84,z+j,x-31,z+j,height=6,color='red',tile='gray')
    wall(b,a,84,z-29,a,z+3,height=6,color='red',tile='gray')
    # 山侧收坡。台边顺原山势压脚，留西侧堤路。
    for k in range(1,8):
        h=82-2*k
        b.fill(a-1-k,67,z-28,a-1-k,h-1,z+2,'dirt')
        b.fill(a-1-k,h,z-28,a-1-k,h,z+2,'grass_block')
    guangyu_west_lodge(b,x,z)


# 以下图82指资料2第146至147页《十二年二月二十一日改准夹镜鸣琴》。
# 三册图题作031-3，一册第67页同日同题作031-1，第86页又在接秀山房下列031-3。
# 依图名、日期和页码定位，排架待核。031-2改建平面与031-10泊岸图另计。
def qin_terrace(b,x,z):
    """图82道光十二年改准，南不复开券。高台外另有东西云步，北接金刚墙。"""
    b.land(x-13,z-11,x+13,z+15)
    pier(b,x,z,11,11,70,STONE,63)
    # 图82说明大料石上皮高出水面六尺四寸。保留湖线，压顶在 Y70。
    for j in (-14,-13,-12):
        r=12 if j==-12 else 11
        for i in range(-r,r+1):
            b.fill(x+i,65,z+j,x+i,68,z+j,'polished_andesite')
            b.set(x+i,67,z+j,'andesite' if (i+j)%5==0 else STONE)
            b.set(x+i,69,z+j,'polished_diorite' if (i+1)%5 else EDGE)
    # 北端层层收分，余三面露出大石收边。踏步不穿入周廊。
    for side in (-1,1):
        b.fill(x-11,69,z+11*side,x+11,69,z+11*side,PAVE)
        b.fill(x+11*side,69,z-10,x+11*side,69,z+10,PAVE)
        b.fill(x-8,71,z+8*side,x+8,71,z+8*side,'polished_diorite')
        b.fill(x+8*side,71,z-7,x+8*side,71,z+7,'polished_diorite')
        face='west' if side>0 else 'east'
        # 图82按外柱距换算，正阶净宽约五格，连垂带约七格。
        # 两半级供行，垂带以素色卧石示之。阶前一列是踏面外的铺石。
        b.fill(x+9*side,71,z-2,x+9*side,71,z+2,'stone_brick_stairs[facing='+face+']')
        b.fill(x+10*side,70,z-2,x+10*side,70,z+2,'polished_diorite')
        for j in (-3,3):
            b.set(x+8*side,71,z+j,EDGE)
            b.set(x+9*side,71,z+j,'polished_andesite_slab')
            b.set(x+10*side,70,z+j,'polished_andesite')
    b.fill(x-7,71,z-7,x+7,71,z+7,STONE)
    b.fill(x-4,71,z-4,x+4,71,z+4,'spruce_planks')
    # 图82两条甬路在云步外约七格宽，山石外缘到台身约九格。
    # 中段卧石接步，余石随云步两侧渐收，勿砌成高出高台的夹道。
    palette=('andesite','stone','polished_andesite','tuff','stone_bricks')
    for side in (-1,1):
        face='west' if side>0 else 'east'
        for j in range(-3,4):
            first=13+(side*j>1)
            second=17+(side*j<-1)
            for n in range(12,21):
                a=x+side*n
                h=68+(n<=first)+(n<=second)
                mat=palette[(n//3+j//2+side)%3]
                b.fill(a,65,z+j,a,h,z+j,STONE)
                b.set(a,h,z+j,'stone_brick_stairs[facing='+face+']' if n in (first,second) else mat)
        for end in (-1,1):
            # 区分图上内宽外窄的云步边界和台角四攒山石，次石错半层。
            edge=(6,5,5,4,5,5,4,4,4) if side==end else (6,6,5,5,4,5,4,5,4)
            for n,r in enumerate(edge,12):
                a=x+side*n
                for j in range(4,r+1):
                    c=z+end*j
                    h=68+(n<14)+(n<18)-(j==r and r>4 and n in (13,14,16))
                    b.fill(a,65,c,a,h,c,STONE)
                    b.set(a,h,c,palette[(n//2+j+end)%4])
                    if n in (12,13,15,16,18,19) or j<r:
                        b.set(a,h+1,c,'andesite_slab' if j==r else 'tuff')
    # 图82北面大料石金刚墙。旧墙前自动生出两行草土。只在旧干岸上
    # 下砌到 Y64，靠墙本身着床，不借扩大陆地把水线再向外推。
    for j in (-16,-15):
        for i in range(-11,12):
            a=x+i
            for h in range(64,69):
                t=(i+11+2*(h%2))//4
                mat=('andesite','polished_andesite','polished_andesite','stone')[(t+2*h)%4]
                b.set(a,h,z+j,mat if j==-16 else STONE)
            b.set(a,69,z+j,'polished_diorite' if (i+2)%5 else EDGE)
    # 道光十一年通改南岸。按冻结格网干岸折线续砌高台两翼，
    # 金刚墙不入湖，云步侧面不另放下水踏跺。砌身下达 Y64
    # 标明墙趾，避免地形层再向湖中长出一截土岸。端部顺地势收口。
    wings=((-69,-50,-10),(-49,-35,-11),(-34,-21,-12),(-20,-14,-13),
           (-13,-12,-15),(12,23,-15),(24,38,-16))
    for lo,hi,j in wings:
        for i in range(lo,hi+1):
            a=x+i
            for d in range(3):
                c=z+j+d
                h=69-(d==2 and i!=-13)
                b.fill(a,64,c,a,h-1,c,STONE)
                # 实砌墙趾与水相见处用卧石，不在水下露出逐行的砖缝。
                if not d or (i==-13 and d==1):
                    b.set(a,64,c,'stone' if ((i+1)//5)%2 else 'andesite')
                if not d or i in (-49,-34,-20,-13,-12,24):
                    for k in range(65,h):
                        u=(i+2*(k%2))//5
                        b.set(a,k,c,('polished_andesite','stone','polished_andesite','andesite')[(u+k)%4])
                b.set(a,h,c,('polished_diorite' if (i+2)%5 else EDGE) if h==69 else PAVE)
            # 岸后就原地势错接半级，供侧行。接坡的块数属推拟。
            if -67<=i<=-64 or 13<=i<=14:
                b.set(a,69,z+j+2,'polished_andesite_slab')
            if -67<=i<=-64:
                b.fill(a,65,z+j+3,a,67,z+j+4,'dirt')
                b.set(a,68,z+j+3,STONE)
                b.set(a,68,z+j+4,'andesite')
    # 图82，甬路未折而东翼石线先向陆侧折。保留湖线，
    # 只在原三列内将压顶向南错一格，低一层的外肩仍贴水。
    for i in range(32,39):
        a=x+i
        b.set(a,69,z-14,EDGE if i==32 else 'polished_diorite')
        if i>32:
            b.set(a,69,z-16,'air')
            b.set(a,68,z-16,'polished_andesite')
        if i==38:
            b.fill(a,65,z-15,a,68,z-15,'andesite')
            b.fill(a,65,z-14,a,68,z-14,'stone')
    # 保留高台与压顶的一格差。东西端各用两块卧石接出半步，中央不辟新阶。
    for s in (-1,1):
        for i in (7,8):
            b.set(x+i*s,70,z-12,'polished_andesite_slab')
    # 高台上沿台明一周的铺石压边，东西两侧让开垂带。
    for i in range(-9,10):
        for s in (-1,1):
            b.set(x+i,70,z+9*s,PAVE)
            if abs(i)>3:b.set(x+9*s,70,z+i,PAVE)
    # 图82，角石沿台外缘抱脚。北两攒止于金刚墙内侧，南两攒折回南面。
    # 图中只有投影，高度以半格错置，贴到台边即收，不在台面另起一圈。
    for s in (-1,1):
        face='east' if s<0 else 'west'
        for i,j,h in ((12,-11,70),(12,-10,72),(12,-9,70),
                      (12,10,70),(12,11,72),(12,12,70),(11,12,71),(10,12,70)):
            a,c=x+s*i,z+j
            b.fill(a,68,c,a,69,c,'andesite')
            for k in range(70,h+1):
                b.set(a,k,c,'tuff' if (j+k+s)%5==0 else 'stone')
            # 上锐下展，半格错开。只在四攒山石的轮廓内做凹凸。
            if j in (-10,11):
                tip=face if j*s>0 else ('north' if j<0 else 'south')
                b.set(a,h,c,'andesite_stairs[facing='+tip+']')
                b.set(a,h-2,c,'andesite')
            elif j==12:
                b.set(a,h,c,'andesite_stairs[facing=north]' if i>=11 else 'andesite_slab')
            elif j==10 or j==-9:
                b.set(a,h,c,'andesite_stairs[facing='+('south' if j==10 else 'north')+']')
            elif s<0:b.set(a,h+1,c,'andesite_slab')
            if i==12 and j in (-9,10):
                b.set(a,69,c,'andesite')
            if j==12 and i==10:
                b.set(a,70,c,'air')
                b.set(a,69,c,'andesite_stairs[facing='+('west' if s<0 else 'east')+']')
        for j in (-10,11):
            b.set(x+s*11,71,z+j,'tuff' if s*j>0 else 'stone')
            b.set(x+s*11,72,z+j,'andesite_slab')

    qin_cloud_edges_149(b,x,z)


def qin_cloud_edges_149(b,x,z):
    """图82，东西云步夹石从台边向甬路渐收。旁列石的高低、错缝按地形拟合。"""
    # 两条甬路和中间七列不动。每串由里向外，单位为露出路面半格的级数。
    # 里排卧石供侧行，端头贴地。边沿的高石在台外收束，和四角山石分置。
    for side in (-1,1):
        for end in (-1,1):
            short=side==end
            tread=(4,4,3,3,2,2,1,0,0) if short else (4,3,3,2,2,1,1,1,0)
            rim=(5,4,4,3,3,2) if short else (5,5,4,4,3,3)
            tip=(3,) if short else (4,3)
            for j,levels in ((4,tread),(5,rim),(6,tip)):
                c=z+end*j
                for n,level in enumerate(levels,12):
                    # 东翼北侧有一处旧的下岸踏石，保留原位及石种。
                    if side==1 and end==-1 and j==4 and n==18:
                        continue
                    a=x+side*n
                    top=68+level//2
                    tint=(n//2+j+2*side+end)%5
                    for y in range(68,top+1):
                        b.set(a,y,c,('stone','andesite','tuff','andesite','stone')[(tint+top-y)%5])
                    if level%2:
                        b.set(a,top+1,c,'stone_slab' if tint in (0,4) else 'andesite_slab')
                    # 仅退掉云步垫出的尖峰，石缘替换四格草皮，不挖下层。
                    for y in range(top+1+level%2,72):
                        if b.get(a,y,c) is not None:
                            b.set(a,y,c,'air')


def south_river_room_130(b):
    """排架043-3、样1196的南河小框。落在隔河南岸山凹，留出沿山路，不作聚远楼。"""
    x,z=2655,1976
    # 顺着窄岸取东西长身，外圈台明，临河一面槛窗，南面明间就路。
    # 原样不分间，无层数。三小跨、单檐灰瓦、开口、灯具皆为概括。
    b.fill(x-10,70,z-5,x+10,85,z+5,'air')
    b.fill(x-9,67,z-4,x+9,67,z+4,'dirt')
    b.fill(x-9,68,z-4,x+9,68,z+4,STONE)
    b.fill(x-9,69,z-4,x+9,69,z+4,EDGE)
    b.fill(x-7,69,z-2,x+7,69,z+2,'spruce_planks')
    b.fill(x-2,68,z+5,x+2,68,z+5,'andesite')
    b.fill(x-2,69,z+5,x+2,69,z+5,PAVE)
    for s in (-1,1):
        # 两山灰砖裙，上粉墙，护板收在梁下。
        i=x+8*s
        b.fill(i,70,z-2,i,71,z+2,STONE)
        b.fill(i,72,z-2,i,74,z+2,WHITE)
        b.fill(i,75,z-4,i,75,z+4,'spruce_log[axis=z]')
        j=z+3*s
        for u in (-8,-3,3,8):
            b.set(x+u,70,j,PAVE)
            b.fill(x+u,71,j,x+u,74,j,'stripped_spruce_log')
            b.fill(x+u,75,z-4,x+u,75,z+4,'dark_oak_log[axis=z]')
            if abs(u)==3:
                b.set(x+u,74,z,'dark_oak_stairs[half=top,facing='+('east' if u<0 else 'west')+']')
        for u in range(-7,8):
            if abs(u)==3 or (s==1 and abs(u)<2):continue
            if s==1 and abs(u)==2:
                b.fill(x+u,70,j,x+u,73,j,BEAM)
                b.fill(x+u,71,j-s,x+u,73,j-s,'spruce_trapdoor[half=bottom,open=true,facing='+('east' if u<0 else 'west')+']')
            else:
                b.set(x+u,70,j,STONE)
                b.set(x+u,71,j,'stripped_dark_oak_log[axis=x]')
                b.fill(x+u,72,j,x+u,73,j,'dark_oak_fence' if u%2 else GLASS)
        b.fill(x-8,74,j,x+8,74,j,'stripped_dark_oak_log[axis=x]')
        b.fill(x-9,75,z+4*s,x+9,75,z+4*s,'spruce_log[axis=x]')
        b.fill(x-10,75,z+5*s,x+10,75,z+5*s,'dark_oak_slab[type=top]')
        b.set(x+5*s,74,z,LAMP)
        # 窗下两段空木坐面，不挂题额。
        b.fill(x+4*s,70,z-2,x+7*s,70,z-2,'spruce_slab')
    b.fill(x-8,75,z-2,x+8,75,z+2,'spruce_planks')
    for dz in range(-5,6):
        y=76+(5-abs(dz))//2
        for i in (x-8,x+8):
            if y>76:b.fill(i,76,z+dz,i,y-1,z+dz,WHITE)
        for u in range(-10,11):
            if abs(u)==10:
                m='polished_deepslate_slab' if dz%2 else 'polished_deepslate'
            else:
                m='deepslate_tile_slab' if dz%2 else 'deepslate_tiles'
            b.set(x+u,y,z+dz,m)
    b.fill(x-10,79,z,x+10,79,z,'polished_deepslate_slab')


def qin_walks(b,x,z):
    """道光改准样，两翼云步外约七格宽的直甬路。止于石脚，不覆盖踏面。"""
    for side,extent in ((-1,39),(1,41)):
        for n in range(21,extent+1):
            a=x+side*n
            for j in range(-3,4):
                m='gravel'
                if abs(j)==3:
                    m=('coarse_dirt','gravel','packed_mud')[(a//3+j//2)%3]
                b.set(a,67,z+j,'dirt')
                b.set(a,68,z+j,m)
            b.fill(a,69,z-3,a,70,z+3,'air')
    # 墙后干地旧有一格深的凹槽，沿东翼顺土坡收平。两处压顶背后
    # 用半块卧石缓接，不凿墙、不开水门。土色和卧石只供游览。
    b.fill(x+15,67,z-12,x+38,67,z-8,'dirt')
    b.fill(x+15,68,z-12,x+38,68,z-8,'grass_block')
    for i in (21,36):
        for j in range(i-1,i+2):
            b.set(x+j,69,z-13,'andesite_slab' if j!=i else 'polished_andesite_slab')
    for i,d in ((19,-12),(20,-12),(21,-12),(21,-11),(22,-12),(35,-12),(36,-12),(37,-11),(38,-12)):
        b.set(x+i,68,z+d,'coarse_dirt')
    # 朝山一缘补回旧路退出的草肩，保持原来脚面高度。南侧隔草地望山，
    # 无从认定这里还有通往聚远楼或小瀑的专路。
    for lo,hi in ((-30,-22),(21,46)):
        b.fill(x+lo,68,z+4,x+hi,68,z+4,'grass_block')

    # 山脚既有碎土路。旧格网在两端和亭南站位前各陡差一格，
    # 仅给原路靠中的三格留住原标高，避免补石又让地形层在路中压出新坎。
    # 低口依旧朝东，路基沿弯取整，半级为步行辅助，不作清代踏跺。
    for lo,hi,d in ((-70,-64,16),(-63,-55,17),(-54,-46,18),(-45,-37,19),
                    (-36,-28,20),(-27,-19,21),(-18,32,22)):
        b.land(x+lo,z+d-1,x+hi,z+d+1,69)
    b.land(x-5,z+20,x-1,z+24,69)
    for i,d in ((-71,15),(33,22)):
        a,c=x+i,z+d
        b.set(a,68,c,'andesite')
        b.set(a,69,c,'andesite_slab')
    # 两侧高口的路心用实土托住，接步不留薄一层的土径格差。
    for i,d in ((-70,15),(32,22)):
        b.set(x+i,68,z+d,'dirt')
        b.set(x+i,69,z+d,'coarse_dirt')
    # 从原两线末端上南坡，不占用站位和旧线。
    for i in (-4,-3,-2):
        b.set(x+i,68,z+19,'andesite')
        b.set(x+i,69,z+19,'andesite_slab')

    # 图82跨页，西侧甬路直达云步。金刚墙先微向湖面弓出，
    # 近台收直。墙背顺接干地，不以程序生成的低槽代作引水沟。
    # 现有外缘、临水砌身和曾验过的压顶步线均不动。
    for i in range(-61,-13):
        a=x+i
        j=-10 if i<-49 else -11 if i<-34 else -12 if i<-20 else -13
        end=-5 if i<-20 else -7
        for d in range(j+3,end+1):
            b.set(a,67,z+d,'dirt')
            b.set(a,68,z+d,'grass_block')
        # 按北沿内线距路心约九至十格，在西台外角前退收墙背。
        if i>=-20:
            b.set(a,68,z-10,PAVE)
            b.set(a,69,z-11,EDGE if i==-20 else 'polished_diorite')
    # 原三行岸石与台前延伸带交接处三格原只到脚面 69。
    # 把压顶内缘接顺，仍顺着台身折出，外沿不加宽。
    for i,d in ((-13,-12),(-12,-13),(12,-13)):
        b.set(x+i,69,z+d,'polished_diorite')
    # 仅在登记点北侧做三块低卧接石，不另辟支路或下水阶。
    for i in (-31,-30,-29):
        b.set(x+i,69,z-10,'polished_andesite_slab' if i==-30 else 'andesite_slab')
        b.set(x+i,68,z-9,'andesite' if i==-30 else 'coarse_dirt')

def qin_two_banks_161(b):
    """宫山小框贴坡，河外横框就路。两处都沿旧落位，不认作聚远楼。
    样1203、书00005462校山脚，样1196、书00004140校隔岸。收坡与低踏为推拟。
    """
    # 西附院下的旧坡从2770起，屋侧土台止于2768。消去一格宽的通长直槽，
    # 保留东窗下的浅坳和南北两口，不向墙脚开路。下列数字为脚高 69 以上的半格数。
    folds = (
        (2769, 1907, (1,2,2,3,4,4,5,6,7,8,7,7,6,6,6,5,4,4,3,3)),
        (2770, 1912, (6,6,6,7,7,6,6,5,5,5,4,3,3,2,1)),
        (2771, 1923, (3,2,1)),
        (2772, 1924, (1,)),
    )
    for x, start, row in folds:
        for z, rise in enumerate(row, start):
            foot = 69 + rise//2
            for y in range(68, foot):
                # 仅覆盖旧草土顶，绕开既有台石、柱脚和崖面。
                if b.get(x,y,z) not in (None,'grass_block','dirt','moss_block'):
                    continue
                if y < foot-1:
                    mat = 'dirt'
                elif rise%2:
                    mat = 'tuff' if z%3 else 'andesite'
                else:
                    mat = ('grass_block','moss_block','grass_block','tuff','andesite')[(x+z//2)%5]
                b.set(x,y,z,mat)
            if rise%2 and b.get(x,foot,z) is None:
                b.set(x,foot,z,'andesite_slab' if (z+x)%3 else 'stone_slab')

    # 屋东北角与原有苔石之间仅垫半步，台沿与北阶原高不变。
    b.set(2768,73,1916,'andesite_slab')

    # 隔河南屋既有五格台口高出路侧一整格，顺旧口加一层低踏。沿山横路不动。
    b.fill(2653,68,1982,2657,68,1982,'andesite')
    b.fill(2653,69,1982,2657,69,1982,'polished_andesite_slab')


def qin_spur_toe169(b):
    # 样1203及故宫全图：宫西山嘴绕至南河里岸。把两条独立堆坡之间的直切面
    # 收进坡身。数值为原地表块 Y68 以上的格数，石脉和收分属拟合，不设跌水。
    shoulder = (
        (1,1,1,2,3,4,5,5,6,7,8,9,10,11,11,11),
        (0,1,1,1,2,3,4,4,4,6,7,8, 9, 9,10, 9),
        (0,0,0,1,1,2,3,3,4,5,5,6, 7, 8, 8, 7),
        (0,0,0,0,0,1,2,2,3,3,4,5, 5, 6, 7, 6),
        (0,0,0,0,0,1,1,2,3,3,3,4, 4, 4, 5, 5),
        (0,0,0,0,0,0,1,1,2,2,2,3, 3, 4, 4, 4),
        (0,0,0,0,0,0,0,1,1,1,1,1, 2, 2, 2, 3),
    )
    rocks = ('andesite','tuff','stone','andesite','mossy_cobblestone')
    for z,row in enumerate(shoulder,1944):
        for x,h in enumerate(row,2780):
            if not h:
                continue
            if b.get(x,68,z) in (None,'grass_block'):
                b.set(x,68,z,'dirt')
            cap = 68+h
            # 两脉错落，中间留草鞍；不扩到南滩及宫墙。
            rib = ((z in (1944,1945) and 2787 <= x <= 2789)
                   or (1947 <= z <= 1949 and 2785 <= x <= 2788)
                   or (z <= 1948 and 2792 <= x <= 2795 and not (z >= 1947 and x == 2795))
                   or (z >= 1949 and 2791 <= x <= 2793))
            for y in range(69,cap+1):
                if rib and y >= cap-2 and (y < cap or (2*x+z)%7 != 1):
                    mat = rocks[(x+2*z+3*y)%len(rocks)]
                else:
                    mat = 'grass_block' if y == cap else 'dirt'
                b.set(x,y,z,mat)
    for x,h in ((2793,80),(2794,81),(2795,82)):
        for y in range(80,h+1):
            b.set(x,y,1943,rocks[(x+y)%len(rocks)])

    # 坡屋北口东缘，断续露石托土，不改原径或封住屋前转弯。
    for start,heights in ((1887,(1,1,2,2,1)),(1894,(1,2,2,1,1,1)),(1902,(1,1,1))):
        for z,rise in enumerate(heights,start):
            b.set(2769,68,z,'dirt')
            for y in range(69,69+rise):
                b.set(2769,y,z,rocks[(y+z)%len(rocks)])
            for x in range(2770,2770+rise):
                for y in range(69,70+rise+2*(x-2770)):
                    if b.get(x,y,z) in ('dirt','grass_block'):
                        b.set(x,y,z,rocks[(x+z+y)%len(rocks)])
    # 南河内弯的断石，用低露的小石面接两级草坎。沿原地表，水线和河床不动。
    for x,y,z in ((2776,69,1948),(2786,69,1950),(2792,68,1952),
                  (2791,67,1956),(2787,67,1957),(2781,68,1955)):
        b.set(x,y,z,'andesite_slab')


def qin_east_spur_133(b):
    """样1203、书00005462。东湾山嘴朝西北出，两笔深色石脚在小屋前后分开。
    循旧山脊补路旁缺掉的土肩。石纹、峰高和踏步是推拟，未定楼址、瀑口。
    """
    # 断面依次为南北位置、西脚、脊线、顶皮、东脚。路在脊东，外侧另退坡。
    sections=((1879,2736,2740,69,2753),(1883,2734,2741,72,2763),
              (1888,2734,2745,75,2764),(1893,2737,2746,76,2764),
              (1898,2742,2749,75,2765),(1902,2744,2752,74,2765),
              (1908,2747,2754,74,2766),(1914,2749,2756,74,2767),
              (1922,2751,2757,73,2769),(1927,2753,2763,73,2770),
              (1932,2756,2763,71,2773),(1936,2761,2766,70,2770))
    # 西坡上借岩隙错步，东接既有登屋径。数字用半格脚高，不给旧线重铺。
    steps={}
    for z in range(1879,1889):
        for x in (2738,2739):
            steps[x,z]=138+z-1878
    for x in range(2738,2750):
        for z in (1888,1889):
            steps[x,z]=148+max(0,min(4,x-2742))
    for z in range(1889,1895):
        for x in (2748,2749):
            steps[x,z]=152
    for x in range(2748,2755):
        for z in (1894,1895):
            steps[x,z]=152-max(0,x-2750)
    for z in range(1895,1902):
        for x in (2754,2755):
            steps[x,z]=148
    for x in range(2754,2760):
        for z in (1901,1902):
            steps[x,z]=148-min(x-2754,4)
    def column(x,z,h,crag,step=0):
        # 不覆盖旧小屋、转角台石和两股旧路。底脚落入实土一层。
        if b.get(x,68,z) is not None:
            return
        tone=(x//2+z//3)%7
        for y in range(66 if z>=1942 else 68,h+1):
            if b.get(x,y,z) is not None:
                continue
            mat='dirt'
            if crag and y>=h-3:
                mat=('andesite','stone','stone','tuff','andesite','tuff','mossy_cobblestone')[(tone+y//2)%7]
            elif y==h:
                mat='grass_block' if tone!=1 else 'moss_block'
            if step and y==h:
                mat=('stone','andesite','tuff','coarse_dirt','andesite')[(x+z//2)%5]
            b.set(x,y,z,mat)
        if step%2:
            b.set(x,h+1,z,'andesite_slab' if tone!=2 else 'stone_slab')
    for a,c in zip(sections,sections[1:]):
        for z in range(a[0],c[0]):
            w=(z-a[0])/(c[0]-a[0])
            left,ridge,peak,right=[v+(t-v)*w for v,t in zip(a[1:],c[1:])]
            # 西面不齐的两道出岩，顺天然低窝错开，北端留山路原口。
            for x in range(round(left),round(right)+1):
                side=1 if x>ridge else -1
                frac=(x-ridge)/max(1,right-ridge) if side>0 else (ridge-x)/max(1,ridge-left)
                rib=sin(.61*x-.49*z)+.46*sin(1.1*x+.35*z)
                h=round(peak-(peak-68)*max(frac,0)**1.4+.7*rib)
                crag=side<0 and (.26<frac<.83 or rib>.7) or (frac<.25 and rib>.3)
                if z<=1928:
                    # 原路两旁曾有三至五格陡断，土肩随登踏逐段升高。
                    grade=68+sum(z>=j for j in (1880,1883,1886,1907,1913))
                    edge=grade-max(0,abs(x-2760)-1)
                    if x>=2757:
                        h=max(edge,min(h,grade+1))
                    if x>=2762:
                        h=max(edge,grade-(x-2762),h if z>=1924 else 68)
                    crag=crag or (x>=2762 and rib>.15) or (z>1910 and x<=2757 and rib<-.4)
                step=steps.get((x,z),0)
                if step:
                    h=step//2-1
                if h>68 or step:
                    column(x,z,h,crag,step)
    # 北阶和西径会合处。旧阶西帮退进两格，另压几块卧石消去夹槽。
    for z in (1913,1914):
        b.set(2763,71,z,'dirt')
        b.set(2763,72,z,'tuff' if z==1913 else 'grass_block')
        b.set(2764,72,z,'andesite' if z==1913 else 'moss_block')
    b.set(2764,71,1912,'tuff')
    # 屋南石脚。河边三攒近水零石，坡上一长一短两段斜露，空处仍是土岸。
    # 岸形依现有河床西低东高逐行收口，末块压在干地，不挑入水。
    lumps=((2755,1955,3.3,1.8,.32,.8),(2759,1953,2.4,2.3,-.18,1.1),
           (2768,1956,1.7,1.3,.42,.7),(2770,1954,2.6,2.4,-.49,.8),
           (2763,1948,6.1,3.3,.96,1.65),(2758,1945,3.2,2.7,-.29,1.75),
           (2754,1943,2.2,1.6,.28,.8),(2771,1946,2.65,3.1,-.5,1.9))
    for x in range(2751,2775):
        edge=1956 if x<2758 else 1957 if x<2767 else 1958
        for z in range(1942,edge+1):
            high=max(a*(1-hypot((x-u-r*(z-v))/w,(z-v)/d)) for u,v,w,d,r,a in lumps)
            if high<=.04:
                continue
            face=66+min(6,round((edge-z)*.46))
            h=face+round(high+.28*sin(.86*z+x*.92))
            column(x,z,h,True)
    # 岩缝保留八小块旧草皮。直接叠到冻结图时，原来的花草也仍有土根。
    for x,y,z in ((2737,69,1881),(2743,72,1895),(2747,73,1898),(2747,72,1901),
                  (2761,70,1934),(2761,71,1946),(2763,71,1946),(2765,71,1946)):
        b.set(x,y,z,'grass_block')


def qin_west_bank_135(b):
    """样031-10通共添修大料石泊岸。自支河东唇至夹镜鸣琴西帮，随干岸折进。"""
    def course(x,z,top,front):
        # 石脚嵌入土岸。两皮外露面错缝，转角内搭，背后用矮一级的土肩收坡。
        h=int(top)
        b.set(x,64,z,'stone' if (x+z)//5%2 else 'andesite')
        for y in range(65,h-1):
            tone='polished_andesite' if ((x+z+2*y)//5)%4 else 'andesite'
            b.set(x,y,z,tone if front else 'stone')
        b.set(x,h-1,z,EDGE if front and (x+z)//4%3==0 else PAVE)
        if top>h:
            b.set(x,h,z,'polished_andesite_slab')

    # 西端随河嘴向南回，不沿支河硬砌到旧桥，更不占水。压顶随岸降低。
    for left,lo,hi in ((2471,1841,1844),(2472,1839,1841),(2473,1835,1839),
                       (2474,1831,1835),(2475,1829,1831)):
        for z in range(lo,hi):
            top=67 if z>=1840 else 67.5 if z==1839 else 68 if z>=1834 else 68.5 if z==1833 else 69
            for k in range(2+(z==lo)):
                course(left+k,z,top,k==0 or z==lo)
    for x,z in ((2476,1832),(2476,1833),(2477,1831)):
        b.set(x,67,z,'grass_block')

    # 依样1203及故宫书00005462长岸。沿北面落第一排，在东端接原岸压顶。
    turns=(2476,2491,2497,2502,2507,2512,2517,2522,2527,
           2532,2537,2542,2547,2552,2556,2561,2575)
    for j,(lo,hi) in enumerate(zip(turns,turns[1:])):
        z=1828+j
        for x in range(lo,hi):
            width=3 if (x==hi-1 and x!=2574) or x==2476 else 2
            for k in range(width):
                course(x,z+k,69.5 if x==2574 else 69,k==0 or x==hi-1)
            if 2476<x<2572:
                b.set(x,66,z+width,'dirt')
                b.set(x,67,z+width,'coarse_dirt' if x%7==0 else 'grass_block')


def qin_bank_returns_166(b):
    """图82北两角收至大料石内线。西段低岸背土、压脚和石面起伏依地推拟。"""
    # 两小攒在高台外面，尖端不伸入湖。北缘接压顶，南尖同云步夹石间留空。
    # 两翼外口顺岸线原有一格错位，西端转角下旧为土皮。
    b.fill(2631,65,1842,2631,68,1842,'stone')
    b.set(2631,68,1842,'polished_andesite')
    b.set(2631,68,1843,'andesite')
    b.set(2631,69,1843,'stone_slab')
    for x,s in ((2632,1),(2656,-1)):
        west=s==1
        b.fill(x,66,1843,x,67,1844,'stone')
        b.set(x,70,1842,'andesite_stairs[facing=south]' if west else 'tuff')
        b.set(x,71,1843,'tuff' if west else 'andesite')
        b.set(x,72,1843,'andesite_stairs[facing=east]' if west else 'andesite_slab')
        b.set(x+s,71,1843,'stone' if west else 'tuff')
        b.set(x+s,72,1843,'stone_slab' if west else 'andesite_stairs[facing=west]')
        b.set(x,71,1844,'andesite_stairs[facing=north]')
        b.set(x,72,1844,'air')
        b.set(x+s,71,1844,'stone_slab' if west else 'andesite_slab')
        b.set(x+s,72,1844,'air')
        b.set(x,70,1845,'air')
        b.set(x,69,1845,'andesite_slab')
    # 一碧万顷至台西的低岸。冻结岸背留有断续单格深干缝，在原石脚上压土石，
    # 不改变迎水两皮或沿岸标高，不把缝延作池沟。横石只在两处缓接旧坡。
    for z,x0,x1 in ((1841,2540,2540),(1842,2544,2545),(1843,2549,2550),
                    (1844,2552,2554),(1845,2556,2559),(1846,2561,2571)):
        for x in range(x0,x1+1):
            if x in (2540,2544,2554):
                b.set(x,66,z,'dirt')
            b.set(x,67,z,('andesite','tuff','coarse_dirt','grass_block','stone')[(x+z)%5])
    # 保持原有五格宽浅洼与南唇的脚高；否则贴近压脚时，地势器会把洼底抬起。
    b.land(2564,1847,2568,1849,67)
    b.land(2565,1851,2567,1851,68)
    for z,x0,x1 in ((1834,2508,2510),(1835,2509,2510),(1845,2564,2567),(1850,2565,2567)):
        for x in range(x0,x1+1):
            b.set(x,67,z,'stone' if (x+z)%3 else 'andesite')
            b.set(x,68,z,'stone_slab' if (x-z)//2%2 else 'andesite_slab')


def qin_east_revetment(b):
    """夹镜鸣琴东翼至广育宫水阶西帮。样031-10据图档研究三册125页注四。
    随样1203的连续岸线，贴既有干岸首列落石。岸肩和两端半级为接地推拟。
    """
    # 沿冻结岸线向东共北移二十一格，岸前一列全程仍是湖。墙根入实土，
    # 不让低台基的自动补岸越过原水线。中间矮于亭台，不套用金刚墙高度。
    turns=(2683,2702,2709,2716,2722,2729,2735,2740,2745,2749,2754,
           2759,2764,2769,2773,2778,2783,2789,2795,2801,2807,2814,2824)
    for j,(left,right) in enumerate(zip(turns,turns[1:])):
        z=1837-j
        b.land(left,z,right-1,z+3,67)
        for x in range(left,right):
            # 两皮错缝，内角加一块搭接。后两列随土岸缓接，不外挑。
            width=3 if x in (2683,2822,2823) or (j and x==left) else 2
            for k in range(width):
                v=z+k
                b.set(x,64,v,'andesite' if (x//5)%2 else 'stone')
                for y in (65,66):
                    face='polished_andesite' if ((x+2*y)//5)%4 else 'andesite'
                    b.set(x,y,v,face if not k or x==left else 'stone')
                b.set(x,67,v,'polished_andesite' if k or (x//5)%3 else EDGE)
                if x<2686 or x>2821:
                    b.set(x,68,v,EDGE if k==0 else PAVE)
                elif x in (2686,2821):
                    side='west' if x==2686 else 'east'
                    b.set(x,68,v,'polished_andesite_stairs[facing='+side+']')
            for k in range(width,4):
                b.set(x,66,z+k,'dirt')
                soil=(x*37+x*x*13+k*47+j*17)%101
                b.set(x,67,z+k,'coarse_dirt' if soil<9 else 'grass_block')
    # 西端接亭东翼旧压顶，东端在水阶外绕帮上岸。原水阶与坊前路均不动。
    b.set(2683,68,1840,'coarse_dirt')
    b.set(2683,69,1839,'polished_andesite_slab')
    b.fill(2823,64,1819,2823,67,1819,'stone')
    b.set(2823,68,1819,'andesite')
    b.set(2823,68,1821,'andesite_slab')


def qin_pavilion(b,x,z):
    """图82四角出廊，031-9、031-11 西北角大亭坐凳与引板。"""
    qin_terrace(b,x,z)
    for side in (-1,1):
        for q in (-7,-4,4,7):
            for i,j in ((q,side*7),(side*7,q)):
                b.fill(x+i,72,z+j,x+i,79,z+j,RED)
                b.set(x+i,72,z+j,'polished_diorite')
                b.set(x+i,78,z+j,JADE)
        for end in (-1,1):
            b.fill(x+side*4,72,z+end*4,x+side*4,82,z+end*4,RED)
            b.set(x+side*4,72,z+end*4,'polished_diorite')
        for col in (4,7):
            b.fill(x-7,79,z+side*col,x+7,79,z+side*col,'dark_oak_log[axis=x]')
            b.fill(x+side*col,79,z-7,x+side*col,79,z+7,'dark_oak_log[axis=z]')
        for q in (-7,-4,4,7):
            for i,j in ((side*8,q),(q,side*8)):
                b.set(x+i,79,z+j,JADE)
                b.set(x+i,78,z+j,'cut_sandstone')
    # 图82的贴样及031-11。大亭坐凳深七寸五分，约半格。
    # 让两面引板都靠凳后沿，板下钉合。凳上留孔，板顶薄木收边。
    # 西、北短跨下凳互相咬合，阶的下半只作合并的凳足。
    for k in (-6,-5):
        for i,j,face,hole in ((k,-7,'north',-5),(-7,k,'west',-6)):
            a,c=x+i,z+j
            thin='spruce_trapdoor[open=true,facing='+face+']'
            b.fill(a,72,c,a,74,c,thin)
            b.set(a,75,c,'dark_oak_trapdoor[facing='+face+']')
            if k==hole:
                b.set(a,73,c,'spruce_stairs[facing='+('east' if j==-7 else 'north')+']')
            b.set(a+(i==-7),72,c+(j==-7),'spruce_stairs[facing='+face+']')
    # 031-11 西北横眉步步锦、下承两角牙子。横眉下皮距凳面八尺八寸。
    # 只取透空和两道横木的层次。其余短跨及南面参绢画，均不加引板。
    for sx in (-1,1):
        for sz in (-1,1):
            for k,tip in ((5,-1),(6,1)):
                for i,j,along in ((k*sx,7*sz,'east' if tip*sx>0 else 'west'),
                                  (7*sx,k*sz,'south' if tip*sz>0 else 'north')):
                    b.set(x+i,79,z+j,'warped_fence' if sx==sz==-1 else 'spruce_fence')
                    b.set(x+i,78,z+j,'dark_oak_stairs[half=top,facing='+along+']')
    for i in range(-3,4):
        b.set(x+i,79,z+7,'spruce_fence')
        b.set(x+i,78,z+7,'dark_oak_slab[type=top]' if abs(i)<3 else
              'dark_oak_stairs[half=top,facing='+('east' if i>0 else 'west')+']')
    # 旧画南面凳下可见透框，循031-11坐凳高度用薄板压顶。
    # 北向题额开间不详，仍让凳面低一薄板以保亭心望水，分两扇留空脚。
    for k in range(-3,4):
        b.set(x+k,72,z+7,'spruce_fence' if k else 'stripped_dark_oak_log')
        b.set(x+k,73,z+7,'dark_oak_trapdoor[facing=south]')
        if k in (-3,0,3):
            b.set(x+k,72,z-7,'dark_oak_stairs[half=top,facing=north]')
        elif abs(k)==2:
            b.set(x+k,72,z-7,'spruce_stairs[half=top,facing='+('west' if k<0 else 'east')+']')
        else:
            b.set(x+k,72,z-7,'dark_oak_slab[type=top]')
    for s in (-1,1):
        for u in (-1,1):
            if s==u==-1:continue
            for m in (5,6):
                b.set(x+s*m,72,z+u*7,'spruce_stairs[facing='+('south' if u>0 else 'north')+']')
                b.set(x+s*7,72,z+u*m,'spruce_stairs[facing='+('east' if s>0 else 'west')+']')
    # 正面两侧横眉及撑头取绢本檐下暗带，轴线不落隔断。檐内灯仅供夜游。
    for i in (-1,1):
        for j in (-1,1):
            for k in (4,7):
                b.set(x+8*i,78,z+j*k,'spruce_stairs[half=top,facing='+('west' if i>0 else 'east')+']')
                b.set(x+i*k,78,z+8*j,'spruce_stairs[half=top,facing='+('north' if j>0 else 'south')+']')
            b.set(x+i*4,77,z+j*3,'dark_oak_stairs[half=top,facing='+('south' if j>0 else 'north')+']')
            b.set(x+i*4,78,z+j*3,'warped_planks')
            b.set(x+i*3,78,z+j*4,'stripped_warped_stem')
            b.set(x+i*3,77,z+j*4,'dark_oak_stairs[half=top,facing='+('east' if i>0 else 'west')+']')
        b.set(x+i*4,78,z,'dark_oak_log[axis=z]')
        b.set(x+i*4,77,z,LAMP)
    # 乾隆末修理档记有宝座床及横批。以轻木榻示意坐具，不臆摹横批题文。
    for i in range(-2,3):
        b.set(x+i,72,z+3,'dark_oak_planks')
        b.set(x+i,73,z+3,'spruce_trapdoor[open=true,facing=north]')
        b.set(x+i,72,z+2,'dark_oak_planks' if abs(i)==2 else 'spruce_slab[type=top]')
        b.set(x+i,73,z+2,'brown_carpet' if abs(i)<2 else 'dark_oak_slab')
    b.fill(x-2,78,z+4,x+2,78,z+4,'dark_oak_log[axis=x]')
    b.fill(x-1,78,z+4,x+1,78,z+4,'stripped_oak_log[axis=x]')
    b.fill(x-2,77,z+4,x+2,77,z+4,'dark_oak_slab[type=top]')
    # 榻前承足、素面靠背与横批边框取意。不给铭刻拟字。
    for i in (-2,2):
        side='east' if i<0 else 'west'
        b.set(x+i,73,z+2,'dark_oak_stairs[facing='+('west' if i<0 else 'east')+']')
        b.set(x+i,73,z+3,'stripped_dark_oak_log')
        b.set(x+i,74,z+3,'dark_oak_slab')
        b.set(x+i,77,z+4,'spruce_stairs[half=top,facing='+side+']')
    for i in (-1,0,1):
        b.set(x+i,72,z+1,'spruce_slab')
        b.set(x+i,73,z+3,'stripped_spruce_log[axis=x]')
        b.set(x+i,74,z+3,'dark_oak_trapdoor[facing=north,half=bottom]')
    b.set(x,74,z+3,'dark_oak_slab')
    # 内檐枋、承椽横木，角上短撑递出，中央只一面浅井。
    for q in (-4,4):
        for k in (-6,-3,0,3,6):
            b.fill(x+k,80,z+q,x+k,80,z+q*2,'spruce_log[axis=z]')
            b.fill(x+q,80,z+k,x+q*2,80,z+k,'spruce_log[axis=x]')
    for i in range(-10,11):
        for j in range(-10,11):
            a,c=x+i,z+j
            r=max(abs(i),abs(j))
            v=min(abs(i),abs(j))
            hip=v==r
            if r<4:
                y=81+(r<=2)
                b.set(a,y,c,JADE if r in (1,3) else 'spruce_planks')
                b.set(a,y+1,c,BEAM)
                continue
            k=10-r
            rise=(0,0,2,3,4,5,6)[k]+max(0,v-7)
            y=80+rise//2
            b.fill(a,79+(r<9),c,a,y,c,'deepslate_tiles')
            b.set(a,y,c,'polished_deepslate' if hip else
                  ('deepslate_tiles' if rise%2 else 'deepslate_tile_slab'))
            if r==10:
                b.set(a,79,c,BEAM if v%3 else JADE)
            if r in (7,8):
                b.set(a,80,c,'spruce_planks')
            if 4<=r<=6:
                b.set(a,80,c,'spruce_log[axis='+('x' if abs(i)>abs(j) else 'z')+']')
            if r==4:
                b.set(a,81,c,JADE)
                b.set(a,82,c,'dark_oak_planks')
                b.set(a,83,c,'stripped_spruce_log' if v%2==0 else GLASS)
                b.set(a,84,c,BEAM)
    # 绢本与水粉本、朱墨本的上檐投影约为下檐八成。只取重檐比例，
    # 不把早画桥券、坡道和桥栏带到改岸后的高台上。晚期瓦色未详。
    for i in range(-8,9):
        for j in range(-8,9):
            a,c=x+i,z+j
            r=max(abs(i),abs(j))
            v=min(abs(i),abs(j))
            rise=(0,0,1,1,2,3,5,7,10)[8-r]+max(0,v-5)
            y=85+rise//2
            b.fill(a,84,c,a,y,c,'deepslate_tiles')
            if r>=5:
                rib=(v%3==0 or v==r)
                if r>=7:
                    mat='dark_oak_slab[type=top]' if not rib else 'spruce_slab[type=top]'
                    if v>=7:
                        b.set(a,84,c,'air')
                        b.set(a,85,c,'dark_oak_slab[type=top]')
                    else:b.set(a,84,c,mat)
                else:
                    b.set(a,84,c,'dark_oak_log[axis='+('x' if abs(i)>abs(j) else 'z')+']' if rib else BEAM)
            if v==r:mat='polished_deepslate'
            else:mat='deepslate_tiles' if rise%2 else 'deepslate_tile_slab'
            b.set(a,y,c,mat)
    # 宝顶只取画上收颈托盘状轮廓，暗瓦压口，不拟作金顶。
    b.set(x,90,z,'polished_deepslate_wall')
    b.set(x,91,z,'polished_blackstone')
    for i,j,face in ((1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')):
        b.set(x+i,91,z+j,'polished_blackstone_stairs[half=top,facing='+face+']')
    b.set(x,92,z,'polished_blackstone_slab')
    tablet(b,x,79,z-7,'夾鏡鳴琴','north')
    mark(b,'夹镜鸣琴',x,72,z)


def hushan_bank(b):
    """样031-10南岸通改料石据资料2第145页注四。沿既有陆界砌筑。
    岸顶在水上两格，保留岸后退地。石色、压顶、收分和接砂路一踏为推拟。
    """
    # 自西南堤来，沿水口以西横屋前一折。每个折点在原水边第一格干地。
    # 不用夹镜鸣琴高台的墙高，不向水里挑台。两翼逐段转回土坡。
    runs=((2304,2308,1783),(2309,2312,1784),(2313,2319,1785),(2320,2326,1786),
          (2327,2354,1787),(2355,2380,1786),(2381,2387,1787),(2388,2394,1788),
          (2395,2397,1789),(2398,2401,1790),(2402,2404,1791),(2405,2408,1792))
    for left,right,v in runs:
        for u in range(left,right+1):
            b.land(u,v,u,v+4,67)
            b.fill(u,64,v,u,65,v,'granite')
            b.set(u,66,v,'polished_andesite' if (u-2)//4%3 else 'andesite')
            b.set(u,67,v,EDGE if u not in (left,right) else PAVE)
            b.fill(u,65,v+1,u,66,v+1,STONE)
            b.set(u,67,v+1,PAVE if (u//4)%3 else EDGE)
            b.fill(u,68,v,u,71,v+1,'air')
    # 岸石内侧接原径，最下一级仍在岸上。不给横屋新设水码头。
    for u in (2355,2356,2357):
        b.fill(u,67,1788,u,67,1789,PAVE)
        b.set(u,68,1789,'polished_andesite_stairs[facing=south]')
        b.fill(u,68,1790,u,68,1795,'gravel')
        b.fill(u,69,1788,u,73,1795,'air')


def hushan_pass(b,x,z):
    """样1203横屋后山口两次偏西，先收后展。图上可辨夹口，不见道路做法。
    后阶在北，朝南走时先贴西坡再绕过东山嘴。鞍部高差和两侧坡脚均为推拟。
    """
    # 以横屋中心为原点。两图的第一口在西约 6 格，第二口在西约 17 至 21 格。
    # 南河侧仍留土岸，过两山间的低处才向东缓转，接回已有山径。
    def offset(j):
        if j<=12:return 0
        if j<=20:return round((j-12)*.75)
        if j<=32:return j-14
        if j<=37:return 18
        if j<=53:return 18-round((j-37)*9/16)
        return 9 if j<=61 else 9-(j-61)//4
    for j in range(10,76):
        a=x-offset(j)
        v=z+j
        y=68+int(34<=j<=65)
        # 西偏段在两行错开处保持两格相接。踏步设在缓转后的平直处。
        for i in (-1,0,1):
            u=a+i
            if y>68:b.set(u,68,v,'dirt')
            kind='gravel' if j<14 or i==0 else 'coarse_dirt'
            if j in (34,65):
                b.set(u,y-1,v,'andesite')
                kind='stone_brick_stairs[facing='+('south' if j==34 else 'north')+']'
            b.set(u,y,v,kind)
            b.fill(u,y+1,v,u,85,v,'air')
        if j<14:
            if 11<=j<=13:
                b.fill(a-6,68,v,a+5,68,v,'gravel' if j==12 else 'coarse_dirt')
                b.fill(a-6,69,v,a+5,74,v,'air')
            continue
        # 两处收口的山脚相错，沿旧图山线的折处点石，余地由地形自然接坡。
        for s in (-1,1):
            spur=(s<0 and 16<=j<=22) or (s>0 and 26<=j<=33)
            edge=(s>0 and 37<=j<=44) or (s<0 and 52<=j<=61)
            u=a+2*s
            h=y if edge or spur or j%5==1 else 68
            if h>68:b.set(u,68,v,'dirt')
            b.set(u,h,v,'moss_block' if edge or spur else 'grass_block')
            b.fill(u,h+1,v,u,85,v,'air')
            if edge or spur:
                b.set(u,h+1,v,('andesite','tuff','stone','mossy_cobblestone')[j%4])
                if j in (17,18,21,28,30,31,32,38,39,41,42,54,56,57,58):
                    b.set(u,h+2,v,'andesite_slab' if j%2 else 'cobblestone')
                if j in (39,40,41,55,56,57):
                    b.fill(u+s,68,v,u+s,h,v,'dirt')
                    b.set(u+s,h+1,v,'moss_block')
        # 西山短嘴向东探，东山稍后向西收。以草顶覆坡，避开净路和后阶。
        for sign,mid in ((-1,19),(1,30)):
            for i in range(3,10):
                rise=min(j-13,i-1,(13-i-abs(j-mid))//2)
                if rise<1:continue
                u=a+sign*i
                b.fill(u,68,v,u,67+rise,v,'dirt')
                b.set(u,68+rise,v,'moss_block' if i==3 else 'grass_block')


def hushan_eaves(b,x,z):
    """图咏夹镜鸣琴左边临坡屋。山面上露小山花、下有横披，平面仍取晚图三间。
    旧画与晚图未必逐构件同制。按灰瓦卷棚歇山收两端，不给屋上题字。"""
    # 只削旧卷棚的山端，中央保留连续瓦垄。两面由正身柱线收至山花。
    for s in (-1,1):
        for i in range(9,15):
            a=x+s*i
            for j in range(-8,9):
                d=8-abs(j)
                r=14-i
                if i==9 and abs(j)<=4:
                    top=79+round(.54*d+.63*d*d/8)//2
                    b.fill(a,79,z+j,a,top-1,z+j,WHITE)
                    b.set(a,top-1,z+j,'dark_oak_log[axis=z]')
                if i<=10:
                    if i==10 and abs(j)<=4:
                        # 露明博缝，局部外挑。
                        top=79+round(.54*d+.63*d*d/8)//2
                        b.set(a,top-1,z+j,BEAM)
                    continue
                b.fill(a,79,z+j,a,85,z+j,'air')
                # 山面披檐沿四角交圈，瓦线在角部起翘。
                h=min((0,1,2,4)[r],round(.54*d+.63*d*d/8))
                h+=max(0,3-r-d)+int(r==d)
                y=79+h//2
                b.fill(a,78,z+j,a,y-1,z+j,BEAM if y==79 else 'deepslate_tiles')
                b.set(a,y,z+j,('polished_deepslate' if r==d else 'deepslate_tiles')
                      if h%2 else 'deepslate_tile_slab')
        # 绢本横屋东南角，青柱、朱窗、青绿枋。保留前廊端口，窗分上窄下宽。
        # 灰瓦下的出挑木枋在山面转去南檐。北半及西面对应构件按东面推拟。
        for j in range(-6,8):
            a=x+13*s
            b.set(a,77,z+j,'warped_planks' if j in (-6,-3,0,3,6,7) else 'light_blue_terracotta')
            b.set(a,78,z+j,'dark_prismarine' if j in (-6,-3,0,3,6,7) else 'prismarine_bricks')
            if j in (-6,-3,0,3,6):b.set(x+14*s,78,z+j,'warped_planks')
        for j in (-3,6):
            b.fill(x+12*s,72,z+j,x+12*s,76,z+j,'stripped_warped_stem')
        for j in range(-2,6):
            a=x+12*s
            b.set(a,71,z+j,'mangrove_planks')
            b.set(a,77,z+j,'warped_planks')
            if j==5:
                b.fill(a,72,z+j,a,76,z+j,'stripped_warped_stem')
            else:
                b.fill(a,72,z+j,a,74,z+j,RED if j==1 else GLASS)
                b.set(a,75,z+j,'stripped_mangrove_log[axis=z]')
                b.set(a,76,z+j,RED if j in (-1,1,3) else GLASS)
        # 披檐下的横眉续至转角，山背两次间同样分节。南明间仍留五格宽的门。
        for k in range(0,13):
            a=x+k*s
            b.set(a,77,z+7,'warped_planks' if k in (0,4,8,12) else 'light_blue_terracotta')
            b.set(a,78,z+7,'dark_prismarine' if k in (0,4,8,12) else 'prismarine_bricks')
        b.fill(x+s*4,72,z+6,x+s*4,76,z+6,'stripped_warped_stem')
        # 北檐下只留半格高挂落，不阻三间前廊和窗口向北借景。
        for k in (1,2,3,5,6,7,8,9,10,11):
            a=x+k*s
            b.set(a,76,z-6,'spruce_trapdoor[half=top]')
            if k in (3,5,11):b.set(a,75,z-6,'spruce_slab[type=top]')
        for k in (4,12):
            b.set(x+k*s,77,z-7,'chiseled_sandstone')
        for j in (-7,7):
            b.fill(x+s*6,70,z+j,x+s*12,70,z+j,'polished_andesite')
    # 原披檐中段不露方洞。
    b.fill(x-11,78,z-1,x+11,78,z-1,'dark_oak_log[axis=x]')


def hushan_turn_145(b):
    """样031-10南岸通改料石，参书00005462西唇。只顺干岸转入，河内回到土岸。"""
    # 横屋前原岸压顶至 X2408。顺水口西侧第一列干地接长，折点共一列搭石。
    # 岸面高程照旧段。最后两级随地势各收半格，靠支河留下浅滩。
    runs=((2409,2411),(2412,2414),(2415,2417),(2418,2419),(2420,2422),
          (2423,2425),(2426,2428),(2429,2431),(2432,2433),(2434,2436),
          (2437,2439),(2440,2441),(2442,2443),(2444,2445),(2446,2447),
          (2448,2449),(2450,2451),(2452,2453),(2454,2454),(2455,2456),
          (2457,2457),(2458,2458),(2459,2460))
    def face(a,t,front):
        # 在干地注明顶高，避免靠石脚的自动土坡遮住压顶。前层错缝，内层搭接。
        crown=67 if t<=1811 else 66
        b.land(a,t,a,t,68 if (a,t)==(2409,1794) else crown)
        b.set(a,64,t,'granite')
        b.set(a,65,t,'andesite' if front and (a+t)//4%3==1 else 'polished_andesite')
        b.set(a,66,t,EDGE if (a+t)//4%3==0 else PAVE)
        if t<=1811:
            b.set(a,67,t,PAVE if front and (a+t)//5%2 else EDGE)
        elif t<=1816:
            b.set(a,67,t,'polished_andesite_slab')
    for z,(lo,hi) in enumerate(runs,1793):
        for x in range(lo,hi+1):
            face(x,z,True)
            face(x,z+1,x==hi)
    for z in range(1817,1821):
        for x in (2459,2460):
            face(x,z,x==2460)
    # 两道原有岸坎相差各一格。顺石尾向内折，窄处以两列短踏接土坡，非图示码头。
    b.land(2458,1818,2458,1819,66)
    b.land(2455,1818,2457,1819,67)
    for z in (1818,1819):
        b.set(2458,66,z,PAVE)
        b.set(2458,67,z,'andesite_slab')
        b.set(2454,67,z,'andesite')
        b.set(2454,68,z,'andesite_stairs[facing=west]')


def hushan_framing_145(b,x,z):
    """《夹镜鸣琴》左坡青柱间朱棂、上下分档及枋心。参绢本比定，未据早画定晚式。"""
    # 山面上档窄，下档内另分细棂。两山照画中露出的一端，内侧书架、榻均不移。
    for sign in (-1,1):
        end=x+13*sign
        side='east' if sign>0 else 'west'
        for j in (-1,3):
            for y in range(72,75):
                b.set(end,y,z+j,'mangrove_trapdoor[open=true,facing='+side+']')
        # 画上青枋下深上浅。中段两头短束，披檐与山花有分界。
        for j in range(-3,7):
            a=j-1
            b.set(end,77,z+j,'warped_planks' if j in (-3,6) else 'blue_terracotta')
            b.set(end+sign,78,z+j,'dark_prismarine' if abs(a)>2 else
                  'cut_sandstone' if abs(a)==2 else 'prismarine_bricks')
        for j in (-1,0,1):
            b.set(x+10*sign,82,z+j,'polished_diorite' if j==0 else 'dark_oak_log[axis=z]')
        # 后檐转角保留空门。隔心贴外沿，横枋在两侧青柱间转入山面。
        for i in (6,10):
            for y in range(72,75):
                b.set(x+i*sign,y,z+7,'mangrove_trapdoor[open=true,facing=south]')
        for i in range(5,13):
            a=x+i*sign
            b.set(a,77,z+7,'blue_terracotta' if i<12 else 'warped_planks')
            b.set(a,78,z+7,'prismarine_bricks' if abs(i-8)<=1 else
                  'cut_sandstone' if abs(i-8)==2 else 'dark_prismarine')
            if i<12:
                b.set(a,78,z+8,b.get(a,78,z+7))


def hushan_stringers_145(b):
    """朱栏斜板桥，按绢本坡下长边收帮。岸内石肩和水下基础尺寸沿旧。"""
    for start,s in ((2440,1),(2484,-1)):
        for j in range(5,15):
            x=start+j*s
            z=1848+round((x-2440)*16/44)
            if j<=6:
                # 台头、两侧见水面，砖芯不掏。贴水脚、错缝石与顶皮各沿原外边。
                for k in range(-3,4):
                    if j==5 and abs(k)<3:continue
                    b.set(x,64,z+k,'granite')
                    b.set(x,65,z+k,'andesite' if k in (-2,2) else 'polished_andesite')
                    b.set(x,66,z+k,'polished_andesite' if k!=0 else 'andesite')
                    b.set(x,67,z+k,EDGE)
            if j==5:continue
            y=69+(j>=8)+(j>=13)
            for side in (-1,1):
                t=z+3*side
                # 原护边转换坡度和横向错列处以内挑木衔接。不改桥中敞板与横梁。
                if j<14:b.set(x,y,t,'stripped_spruce_log[axis=x]')
                prev=1848+round((x-s-2440)*16/44)
                if z!=prev:
                    if s==side:
                        b.set(x,y-1,z+2*side,'dark_oak_log[axis=z]')
                    else:
                        b.set(x-s,y-1-(j in (8,13)),t,'dark_oak_log[axis=z]')
                if j in (8,13):
                    b.set(x,y-2,t,'dark_oak_log[axis=x]')


def hushan_room(b,x,z):
    """样1196题湖山在望，样1704、1203桥西有三格横屋。未据图签定此屋原额。
    北面出檐廊，南面向山口。檐色、装修、起居陈设均是推拟。"""
    # 取两份分间图的前岸退距，原南坡山口另接。
    b.land(x-13,z-7,x+13,z+7)
    b.fill(x-13,68,z-7,x+13,68,z+7,STONE)
    axes=(-12,-4,4,12)
    roll(b,x,z,71,12,6,3,[],axes=axes,tall=8)
    # 北面退槛三格，廊中净通两人。压住前后檐的实枋，避开明间看山、望水的视线。
    for j in (-6,-3,6):
        b.fill(x-11,71,z+j,x+11,76,z+j,'air')
        b.fill(x-12,77,z+j,x+12,77,z+j,JADE)
        b.fill(x-12,78,z+j,x+12,78,z+j,'dark_oak_log[axis=x]')
        for i in axes:
            b.set(x+i,71,z+j,'polished_diorite')
            b.fill(x+i,72,z+j,x+i,76,z+j,RED)
            b.set(x+i,77,z+j,'warped_planks')
            if j==-6:b.set(x+i,76,z-5,'cut_sandstone')
    for i in axes:
        b.fill(x+i,78,z-6,x+i,78,z+6,'dark_oak_log[axis=z]')
        if abs(i)<12:
            b.fill(x+i,77,z-5,x+i,77,z+5,BEAM)
    for s in (-1,1):
        for j in (-3,6):
            for k in range(1,12):
                if k==4:continue
                a=x+k*s
                if k<3:
                    b.set(a,76,z+j,'spruce_trapdoor[half=top]')
                    continue
                if j==6:
                    # 短棂在上，朱色横档下留长格。后檐过梁与两端挑枋合口。
                    b.set(a,71,z+j,'mangrove_planks')
                    b.fill(a,72,z+j,a,74,z+j,RED if k in (3,8) else GLASS)
                    b.set(a,75,z+j,'stripped_mangrove_log[axis=x]')
                    b.set(a,76,z+j,RED if k in (3,6,8,10) else GLASS)
                else:
                    open_light=k in (7,8,9)
                    b.fill(a,71,z+j,a,72,z+j,'mangrove_planks' if k==3 else STONE)
                    if k in (3,6,10):
                        b.fill(a,73,z+j,a,75,z+j,'spruce_fence')
                    elif not open_light:
                        b.fill(a,73,z+j,a,75,z+j,GLASS)
                    b.set(a,76,z+j,'spruce_trapdoor[half=top]')
                    if open_light:
                        b.set(a,72,z+j,'air')
                        b.set(a,71,z+j,'spruce_planks')
                        b.set(a,76,z+j,'dark_oak_slab[type=top]')
        a=x+12*s
        b.fill(a,71,z-5,a,76,z-4,'air')
        b.fill(a,76,z-5,a,76,z-4,BEAM)
        b.fill(x+5*s,71,z-6,x+11*s,71,z-6,'dark_oak_slab')
        b.set(x+4*s,76,z-4,LAMP)
        # 前廊两端同岸路接通。南面两级踏跺通曲径。
        face='west' if s>0 else 'east'
        b.fill(x+s*14,69,z-5,x+s*14,69,z-4,STONE)
        b.fill(x+s*14,70,z-5,x+s*14,70,z-4,'stone_brick_stairs[facing='+face+']')
        b.fill(x+s*15,69,z-5,x+s*15,69,z-4,'stone_brick_stairs[facing='+face+']')
        b.fill(x+s*14,71,z-5,x+s*15,75,z-4,'air')
        b.fill(x+s*16,68,z-5,x+s*16,68,z-4,PAVE)
        b.fill(x+s*16,69,z-5,x+s*16,72,z-4,'air')
        face='south' if s<0 else 'north'
        w=3 if s<0 else 2
        for offset,level in ((8,70),(9,69)):
            t=z+s*offset
            b.fill(x-w,68,t,x+w,level-1,t,STONE)
            b.fill(x-w,level,t,x+w,level,t,'stone_brick_stairs[facing='+face+']')
            b.fill(x-w,level+1,t,x+w,75,t,'air')
            for k in (-1,1):b.fill(x+k*(w+1),68,t,x+k*(w+1),level-1,t,EDGE)
    # 明间向前后透通。两侧短罩不隔断窗下的座位。
    for j in (-3,6):
        b.set(x,76,z+j,'spruce_trapdoor[half=top]')
    for s in (-1,1):
        a=x+4*s
        b.fill(a,71,z+4,a,72,z+5,'spruce_planks')
        b.fill(a,73,z+4,a,75,z+5,'spruce_fence')
        b.fill(a,71,z+3,a,76,z+3,RED)
        b.fill(a,76,z-2,a,76,z+5,'dark_oak_slab[type=top]')
        for j in (-2,2):b.set(a,75,z+j,'spruce_trapdoor[half=top]')
        b.fill(x+6*s,71,z-2,x+10*s,71,z-2,'spruce_slab')
        b.fill(x+4*s,77,z+1,x+12*s,77,z+1,'dark_oak_log[axis=x]')
        b.set(x+8*s,76,z+1,LAMP)
    # 西次间书案靠后，面朝湖窗。东次间山窗下作低榻。
    b.fill(x-11,71,z+5,x-6,73,z+5,'bookshelf')
    b.fill(x-11,74,z+5,x-6,74,z+5,'spruce_slab')
    b.fill(x-10,71,z+1,x-6,71,z+1,'dark_oak_slab[type=top]')
    for i in (-10,-6):b.set(x+i,71,z+1,BEAM)
    b.set(x-10,72,z+1,'flower_pot')
    b.set(x-8,72,z+1,'birch_pressure_plate')
    b.set(x-6,72,z+1,'polished_blackstone_pressure_plate')
    b.set(x-8,71,z+3,'spruce_stairs[facing=south]')
    b.fill(x+8,71,z+1,x+11,71,z+5,'spruce_slab[type=top]')
    for i in (8,11):
        for j in (1,5):b.set(x+i,71,z+j,BEAM)
    b.fill(x+8,72,z+1,x+11,72,z+5,'light_gray_carpet')
    b.fill(x+9,72,z+4,x+10,72,z+4,'dark_oak_slab')
    b.fill(x+10,72,z+1,x+11,72,z+1,'cyan_carpet')
    b.fill(x+5,71,z+5,x+6,71,z+5,'spruce_planks')
    b.set(x+5,72,z+5,'lantern')
    hushan_eaves(b,x,z)
    hushan_framing_145(b,x,z)
    # 北阶接湖岸，南阶经原曲径穿山。保留嘉庆后南河的空处，不立旧图上的第二座。
    b.fill(x-1,68,z-24,x+1,68,z-10,'gravel')
    b.fill(x-1,69,z-24,x+1,73,z-10,'air')
    b.fill(x-3,68,z-12,x+3,68,z-10,EDGE)
    b.fill(x-3,69,z-12,x+3,72,z-10,'air')
    hushan_bank(b)
    hushan_turn_145(b)
    hushan_pass(b,x,z)
    hushan_spurs156(b)
    hushan_west_toe168(b)
    hushan_north_eaves177(b,x,z)


def hushan_north_eaves177(b,x,z):
    """绢本夹镜鸣琴左坡有深下缘、浅枋心及短挑头。北檐循三间转接，配色与榫位推拟。"""
    # 檐柱轴不移。隔一格的挑头沿进深搭在柱头通枋上，压在前檐瓦下。
    for mid in (-8,0,8):
        for dx in range(-3,4):
            a=x+mid+dx
            band=('prismarine_bricks' if abs(dx)<2 else
                  'cut_sandstone' if abs(dx)==2 else 'blue_terracotta')
            b.set(a,77,z-7,band)
            if abs(dx)==3 or dx==0:
                b.fill(a,78,z-8,a,78,z-7,'dark_oak_log[axis=z]')
            else:
                b.set(a,78,z-7,'warped_planks')
                b.set(a,78,z-8,'dark_prismarine')
        b.fill(x+mid-2,76,z-7,x+mid+2,76,z-7,'dark_prismarine_slab[type=top]')

    # 顺现有卷棚下皮架两缝，短柱承上梁，双脊檩分托弧顶。框高与檩距推拟。
    # 下檩落在 Y78 穿梁，两缝之间留明空，不用实墙塞满山花后面。
    for side in (-1,1):
        a=x+side*4
        for dz in (-2,2):
            b.set(a,79,z+dz,'stripped_dark_oak_log')
        b.fill(a,80,z-2,a,80,z+2,'dark_oak_log[axis=z]')
        for y,j in ((79,side*3),(81,side)):
            b.fill(x-8,y,z+j,x+8,y,z+j,'dark_oak_log[axis=x]')


def hushan_saddles177(A,low):
    """样1203桥西横屋后错口，南临新河。按已成土面接两肩、收卧石，不改水边线。
    留旧路两侧的浅坳。岩面、步距及高差为推拟，须在地貌和草木完成之后调用。
    """
    from blockstates import sid
    changed=0
    def put(x,y,z,old,new):
        nonlocal changed
        assert A[z,y-low,x]==sid(old),(x,y,z,old,int(A[z,y-low,x]))
        A[z,y-low,x]=sid(new)
        changed+=1

    def toe(x,z,base,profile):
        # 从西到东。g 为覆土，s 为出露石面，a、m 为半埋的干石与苔石。
        for u,t in enumerate(profile,x):
            if t=='-':continue
            bottom,cap={
                'g':('dirt','grass_block'),
                's':('tuff','andesite'),
                'a':('andesite','andesite_slab'),
                'm':('moss_block','mossy_cobblestone_slab')
            }[t]
            put(u,base,z,'grass_block',bottom)
            put(u,base+1,z,'air',cap)

    # 西嘴背面。由西冈接到低鞍，旧脚路向南转东，保持中间纵贯的一线。
    toe(2340,1839,68,'mg')
    toe(2340,1840,68,'a')
    toe(2341,1840,69,'m')
    toe(2340,1841,69,'-a')
    toe(2336,1839,69,'a')
    toe(2336,1840,69,'ma')
    toe(2337,1841,68,'gm')
    toe(2337,1842,68,'g')
    toe(2337,1843,68,'a')
    # 东肩比西肩偏南。切面留一两处暗石，外圈退成草土，不挤占夹口与横径。
    toe(2354,1843,68,'m')
    toe(2354,1844,68,'g')
    toe(2353,1845,68,'ag')
    toe(2353,1846,68,'ms')
    toe(2353,1847,68,'-g')
    toe(2354,1848,68,'a')
    toe(2354,1849,69,'m')
    toe(2350,1845,69,'a')
    toe(2350,1846,69,'g')
    toe(2350,1847,69,'gm')
    toe(2350,1848,69,'a')
    toe(2351,1849,68,'m')
    toe(2350,1850,68,'a')

    # 由旧砂径南端到水边还有两道整坎。顺草坡错半级，末两行原低滩不铺台。
    toe(2347,1898,67,'sma')
    toe(2348,1899,67,'m')
    toe(2351,1900,67,'m')
    toe(2349,1901,66,'ams')
    return changed



def hushan_west_toe168(b):
    """样031-10南岸泊岸，参故宫书00005462横屋前向西的深边。
    仅沿原陆格顺接至西北折角，不转入西汊。收头、压顶和卧石均为推拟。
    """
    # 每列自首格旱地起，按原坡脚分别保留 Y66、Y67 的宽度。
    # 限住老草坡，避免砌石被当成屋基，把石后低地自动抬成平台。
    runs = (
        (1771, ((1,4),(3,2))),
        (1772, ((2,2),(3,2),(4,2))),
        (1773, ((3,2),(3,3),(4,3))),
        (1774, ((4,2),(4,2))),
        (1775, ((3,3),(4,2),(4,2))),
        (1776, ((3,2),(3,2),(3,2))),
        (1777, ((2,2),(2,2),(3,2),(4,2))),
        (1778, ((3,2),(3,2),(4,2))),
        (1779, ((3,3),(4,2),(4,2))),
        (1780, ((3,3),(3,3),(4,2),(4,3))),
        (1781, ((3,3),(4,3),(4,3))),
        (1782, ((3,3),(1,6),(0,6),(0,2))),
    )
    x = 2267
    for front, section in runs:
        for low, high in section:
            lip = front + low
            if low:
                b.land(x,front,x,lip-1,66)
            b.land(x,lip,x,lip+high-1,67)
            # 两列压顶在每个退角共边。外皮在原水位处落脚，内排以石衬托。
            for z in (front,front+1):
                y = 66 if z < lip else 67
                b.set(x,65,z,'granite' if z == front else STONE)
                if y == 67:
                    b.set(x,66,z,'andesite')
                b.set(x,y,z,EDGE if (x//4+z-front)%3 else PAVE)
            if x in (2267,2301):
                b.set(x,67,front,'polished_andesite_slab')
            x += 1
    assert x == 2304
    b.land(2266,1771,2266,1773,67)
    # 桥头原砂路与屋西树外草路各留一处陆侧收口。水边没有外挑的登舟台。
    for x,z in ((2266,1774),(2339,1791),(2340,1791)):
        b.set(x,67,z,PAVE)
        b.set(x,68,z,'andesite_slab')


def hushan_spurs156(b):
    """样1704、1203三间屋后两山错口。只在原两肩内随土形收脚，石质、层高推拟。"""
    # 每行从西向东记完成面。半高为卧石出土，整高以草土为主。
    # 西嘴先向东探，到转弯处收低。东嘴从屋后向西回，留三列原路。
    def shoulder(x,z,*levels):
        for u,h in enumerate(levels,x):
            # 不向自动整地带扩基，否则草坡还会向外退让。
            assert b.get(u,68,z) in ('grass_block','moss_block','dirt')
            y=int(h)
            for v in range(68,y-1):
                b.set(u,v,z,'dirt')
            b.set(u,y-1,z,'grass_block' if h==y else 'moss_block')
            if h!=y:
                k='andesite_slab' if (u-z)%5<3 else 'mossy_cobblestone_slab'
                b.set(u,y,z,k)
            for v in range(y+(h!=y),73):
                if b.get(u,v,z) not in (None,'air'):
                    b.set(u,v,z,'air')

    # 山背以草覆土，两个顶都按旧最高点退肩，不向外另立峰头。
    shoulder(2346,1837,71.5,72,72.5)
    shoulder(2345,1838,72,72.5,73)
    shoulder(2344,1839,72,73,73,72.5)
    shoulder(2343,1840,71,72,72.5,72)
    shoulder(2343,1841,71.5,72,72)
    shoulder(2346,1848,72,72.5,71.5)
    shoulder(2345,1849,72.5,73,72)
    shoulder(2344,1850,73,73,72.5)
    shoulder(2343,1851,72.5,73,72)
    shoulder(2343,1852,72,71.5)

    shoulder(2350,1835,71,70,69.5)
    shoulder(2350,1836,70.5,70)
    shoulder(2350,1837,70.5)
    shoulder(2349,1838,71,70.5)
    shoulder(2348,1839,71.5,70)
    shoulder(2347,1840,71,70)
    shoulder(2346,1841,71,70.5)
    shoulder(2345,1842,70.5,70)
    shoulder(2340,1843,69.5,70,70.5,71,70,69.5)
    shoulder(2340,1844,69.5,70,70.5,70,69.5)
    shoulder(2340,1845,69.5,70,70,69.5)
    shoulder(2340,1846,69.5,69.5,69.5)
    shoulder(2340,1847,69.5,69.5)

    # 东嘴斜出，南缘原来两格低槽及孤立高石收成一片。向南再退回草肩。
    shoulder(2349,1843,69.5,70)
    shoulder(2348,1844,69.5,70.5)
    shoulder(2347,1845,70,71)
    shoulder(2346,1846,70,71.5)
    shoulder(2345,1847,70.5,71)
    shoulder(2344,1848,70.5,71.5)
    shoulder(2343,1849,70,71)
    shoulder(2342,1850,70.5,71)
    shoulder(2341,1851,70.5,71.5)
    shoulder(2340,1852,70,71,72)
    shoulder(2340,1853,70,71,71.5,71,71,70,69.5)
    shoulder(2340,1854,70.5,71,71,70.5,70,69.5)
    shoulder(2340,1855,70.5,71,70.5,70,69.5)
    shoulder(2340,1856,70.5,70.5,70,69.5)
    shoulder(2340,1857,70.5,70,69.5)
    shoulder(2341,1858,71,70)
    shoulder(2341,1859,71.5,70.5)
    shoulder(2342,1860,71,70)
    shoulder(2342,1861,70.5,69.5)
    shoulder(2343,1862,70)
    shoulder(2343,1863,69.5)
    shoulder(2344,1864,69.5)
    # 岩面在回折的内侧露出，土肩在后。石脚厚实，不立通长驳墙。
    for x,z,h,k in ((2350,1837,69,'tuff'),(2348,1839,70,'andesite'),
                    (2347,1841,69,'stone'),(2346,1842,69,'tuff'),
                    (2342,1844,69,'tuff'),(2341,1845,69,'andesite'),
                    (2345,1847,69,'andesite'),(2344,1848,69,'tuff'),
                    (2343,1849,69,'mossy_cobblestone'),(2342,1850,69,'stone'),
                    (2341,1851,69,'andesite'),(2340,1852,69,'tuff'),
                    (2340,1853,69,'stone'),(2340,1854,69,'andesite'),
                    (2341,1855,70,'andesite'),(2341,1858,70,'tuff'),
                    (2341,1859,70,'stone'),(2342,1860,70,'andesite')):
        b.set(x,h,z,k)


def hushan_inlet(b):
    """横屋东的支河口。晚图保留桥口和两岸，朱栏、两边缓坡和中段薄板借早画。
    与夹镜鸣琴台下已封的金门分处两地。行水轴、两桥头和岸脚不移。"""
    # 仍取原支河口投影外宽七格。河心留平段，横梁仅搁在两排细桩上。
    for i in range(45):
        x=2440+i
        z=1848+round(i*16/44)
        d=min(i,44-i)
        level=sum(d>=k for k in (3,8,13))
        y=68+level
        if d>=5:
            # 原水系过口朝西南偏斜。桥边两道各一格仍在原河内，不让补岸误封过口。
            north=5 if 2451<=x<=2466 else 4
            south=5 if 2448<=x<=2463 else 4
            b.water(x,z-north,x,z+south)
        if d<=6:
            b.fill(x,61,z-3,x,y-1,z+3,STONE)
        if d==14:
            for s in (-2,2):
                b.fill(x,61,z+s,x,y-2,z+s,'stripped_dark_oak_log')
            b.fill(x,y-1,z-3,x,y-1,z+3,'dark_oak_log[axis=z]')
        if d in (3,8,13):
            face='east' if i<22 else 'west'
            deck=('stone_brick' if d==3 else 'spruce')+'_stairs[facing='+face+']'
        else:deck=EDGE if d<6 else 'spruce_planks'
        b.fill(x,y,z-2,x,y,z+2,deck)
        b.fill(x,y+1,z-2,x,y+4,z+2,'air')
        for s in (-1,1):
            k=z+3*s
            # 护边下侧的纵梁。支脚之间不再砌券，中央留空，仅设贴板短边。
            if d>=6 and d!=14:
                b.set(x,y-1,k,'dark_oak_log[axis=x]')
            b.set(x,y,k,'stripped_dark_oak_log[axis=x]' if d>=6 else EDGE)
            if d<=14:
                if d in (0,6,10,14):
                    b.set(x,y+1,k,RED)
                    b.set(x,y+2,k,'dark_prismarine_slab')
                else:
                    b.set(x,y+1,k,FENCE)
                # 斜行转阶时以旧栏外侧合角，内净宽不减。
                if i and z!=1848+round((i-1)*16/44):
                    a=x-1 if s>0 else x
                    t=k if s>0 else k-1
                    b.set(a,y,t,BEAM)
                    b.set(a,y+1,t,FENCE)
            # 绢本中段是两边齐平的薄板。平段收去高出踏面的木沿，脚下仍有边梁。
            else:
                b.set(x,y,k,'spruce_slab[type=top]')
                b.set(x,y+1,k,'air')
    # 两排桩间，斜行边梁每逢换列在板内搭接，留出中央水口原有净高。
    for x in range(2455,2471):
        z=1848+round((x-2440)*16/44)
        if z!=1848+round((x-2441)*16/44):
            b.set(x-1,70,z-3,'dark_oak_log[axis=z]')
            b.set(x,70,z+2,'dark_oak_log[axis=z]')


def yibi_square(b,x,z):
    """一碧万顷一带。样1704、1370、1196、1203皆画作方，绢本见一角攒尖屋面。
    不据题签挂额。柱网、檐下和各向踏步推拟，东西贯通，北临福海。"""
    b.land(x-6,z-6,x+6,z+6)
    b.fill(x-6,68,z-6,x+6,68,z+6,STONE)
    b.fill(x-6,69,z-6,x+6,69,z+6,EDGE)
    b.fill(x-5,69,z-5,x+5,69,z+5,'stone_bricks')
    b.fill(x-4,69,z-4,x+4,69,z+4,'spruce_planks')
    b.fill(x-6,70,z-6,x+6,76,z+6,'air')
    for u,v,face in ((0,-1,'south'),(1,0,'west'),(0,1,'north'),(-1,0,'east')):
        def local(i,j):
            return x+u*j-v*i,z+v*j+u*i
        along='x' if v else 'z'
        normal='z' if v else 'x'
        for i in range(-5,6):
            a,c=local(i,5)
            b.set(a,76,c,'dark_oak_log[axis='+along+']')
            b.set(a,75,c,JADE)
            r,l=local(i,6)
            b.set(r,76,l,'warped_planks')
            if abs(i)==5:
                b.fill(a,71,c,a,74,c,RED)
                b.set(a,70,c,'polished_diorite')
                b.set(a,75,c,'chiseled_sandstone')
                b.set(r,75,l,'dark_oak_log[axis='+normal+']')
                continue
            if abs(i)<=1:
                j,k=local(i,7)
                b.set(j,68,k,'andesite')
                b.set(j,69,k,'stone_brick_stairs[facing='+face+']')
                b.fill(j,70,k,j,74,k,'air')
                continue
            b.set(a,74,c,'spruce_trapdoor[half=top]')
            if abs(i)==4:b.set(a,73,c,'dark_oak_slab[type=top]')
            if v:
                # 山侧及面湖各两段坐槛。中缝和通桥一面空出。
                b.set(a,70,c,'stripped_dark_oak_log[axis=x]' if abs(i)==2 else 'spruce_planks')
                b.set(a,71,c,'spruce_trapdoor[half=bottom]')
                b.set(a,70,c-v,'spruce_slab')
            else:
                b.set(a,70,c,'dark_oak_slab')
        for i in (-3,3):
            a,c=local(i,3)
            r,l=local(i,-3)
            b.fill(a,76,c,r,76,l,'dark_oak_log[axis='+normal+']')
            a,c=local(i,5)
            r,l=local(i,3)
            b.fill(a,76,c,r,76,l,'dark_oak_log[axis='+normal+']')
    b.fill(x-3,76,z,x+3,76,z,'dark_oak_log[axis=x]')
    b.fill(x,76,z-3,x,76,z+3,'dark_oak_log[axis=z]')
    b.set(x,75,z,LAMP)
    # 小方亭灰瓦四坡，起翘和顶饰取绢本露出的一角。
    for i in range(-7,8):
        for j in range(-7,8):
            d=max(abs(i),abs(j))
            edge=min(abs(i),abs(j))
            half=(12,9,7,5,3,2,1,0)[d]+max(0,edge-5)+int(d==edge)
            y=77+half//2
            for h in range(max(77,y-2),y):
                b.set(x+i,h,z+j,'deepslate_tiles')
            b.set(x+i,y,z+j,('polished_deepslate' if d==edge else 'deepslate_tiles')
                  if half%2 else 'deepslate_tile_slab')
            if d==7 and edge>=5:b.set(x+i,76,z+j,BEAM)
    b.set(x,84,z,'polished_deepslate_wall')
    b.set(x,85,z,'polished_deepslate_slab')


def guangyu_outer_hut_125(b):
    """样1704、1196、1203宫西独框。无题无内分，拟一间灰瓦小屋。"""
    x,z=2764,1922
    # 院台外原有土肩到1916齐截。贴坡回转，岩头止于西院角下，不接通内院。
    for i in range(-6,8):
        u=2776+i
        for j in range(10):
            v=1917+j
            if i>=0 and not j:
                continue
            top=round(81.4-hypot(1.93*max(0,-i),1.44*j)-max(0,i)*1.23
                      +.7*sin(i+1.4*j))
            if top<=68:
                continue
            stone=(i-j//2 in (-4,-3,0,1,2)) or (i+2*j in (6,7,10))
            for y in range(68,top+1):
                if b.get(u,y,v) is not None:
                    continue
                cap=('grass_block' if (i+j)%4 else 'moss_block') if y==top else 'dirt'
                if stone and y>=top-2:
                    cap=('tuff','andesite','stone','mossy_cobblestone')[(i+y//2-j)%4]
                b.set(u,y,v,cap)

    # 单间面北，台脚落在旧谷与西坡之间。北向敞口，西檐另留低坡来路。
    post='stripped_spruce_log'
    dark='dark_oak_log'
    tx=dark+'[axis=x]'
    tz=dark+'[axis=z]'
    b.fill(x-4,68,z-5,x+4,71,z+5,'dirt')
    b.fill(x-4,72,z-5,x+4,72,z+5,'andesite')
    b.fill(x-4,73,z-5,x+4,73,z+5,PAVE)
    b.fill(x-4,74,z-5,x+4,82,z+5,'air')
    b.fill(x-3,73,z-3,x+3,73,z+3,'spruce_planks')
    for s in (-1,1):
        u=x+s*4
        v=z+s*4
        b.fill(u,74,z-3,u,78,z+3,WHITE)
        b.fill(x-3,74,v,x+3,78,v,WHITE)
        for k in (-4,-2,2,4):
            b.fill(x+k,74,v,x+k,79,v,post)
            b.fill(u,74,z+k,u,79,z+k,post)
            b.set(x+k,74,v,EDGE)
            b.set(u,74,z+k,EDGE)
        b.fill(u,79,z-5,u,79,z+5,tz)
        b.fill(x-4,79,v,x+4,79,v,tx)
        # 板槛上开一扇格窗。沿脊两山的半阁只封山花。
        if s>0:
            for y,m in ((74,BEAM),(75,tx),(76,GLASS),(77,GLASS),(78,tx)):
                b.fill(x-1,y,v,x+1,y,v,m)
                b.fill(u,y,z-1,u,y,z+1,tz if m==tx else m)
            b.fill(u,76,z,u,77,z,post)
            b.fill(x,76,v,x,77,v,post)
            b.fill(x-2,74,v-1,x+2,74,v-1,'spruce_slab')
        else:
            b.fill(x-1,74,v,x+1,77,v,'air')
            b.fill(u,74,z-1,u,77,z+1,'air')
            b.fill(x-1,78,v,x+1,78,v,tx)
            b.fill(u,78,z-1,u,78,z+1,tz)
            for k in (-2,2):
                b.set(x+k,77,v-1,'spruce_stairs[facing=south,half=top]')
                b.set(u-1,77,z+k,'spruce_stairs[facing=east,half=top]')
        for k in range(-3,4):
            b.fill(u,80,z+k,u,82-abs(k)//2,z+k,WHITE)
        b.fill(x-3,79,z+2*s,x+3,79,z+2*s,tx)
    b.fill(x,79,z-4,x,79,z+4,tz)
    b.set(x,78,z,LAMP)
    # 素脊，灰瓦分层收坡。山面檩头出墙一格，两檐外挑。
    for k,h in enumerate((83,82,82,81,81,80,80)):
        for s in ((1,) if k==0 else (-1,1)):
            v=z+s*k
            facing='north' if s==1 else 'south'
            if not k or k%2:
                b.fill(x-5,h,v,x+5,h,v,'deepslate_tiles')
            else:
                b.fill(x-5,h,v,x+5,h,v,'deepslate_tile_stairs[facing='+facing+']')
            if k in (0,2,4,6):
                b.fill(x-5,h-1,v,x+5,h-1,v,tx)
            if k==6:
                for i in range(-4,5,2):
                    b.fill(x+i,79,z+4*s,x+i,79,v,tz)
    b.fill(x-5,84,z,x+5,84,z,'polished_deepslate_slab')

    for u in (x-5,x+5):
        b.set(u,84,z,'polished_deepslate')
        for s in (-1,1):
            for j in range(1,7):
                h=83-(j+1)//2
                b.set(u,h+1,z+j*s,'polished_deepslate_slab' if j%2 else 'polished_deepslate')
            b.set(u,81,z+6*s,'polished_deepslate_stairs[facing='+('north' if s>0 else 'south')+']')

    # 台北小径夹山，顺坡散置踏石。只在进屋处加宽挑台，不向墙内开门。
    for j in range(9):
        v=1908+j
        for u,edge in ((2763,2),(2764,1),(2765,0),(2768,0)):
            h=min(72,69+(j+1)//2)-edge
            if h<70:
                continue
            b.fill(u,68,v,u,h-1,v,'dirt')
            b.set(u,h,v,'grass_block' if h==70 else ('moss_block','grass_block','tuff','andesite')[(j+u//2)%4])

    def pad(u,v,h,half=False):
        if h>69:
            b.fill(u,68,v,u,h-2,v,'dirt')
        mat=('andesite','stone','tuff','gravel','andesite')[(u+v//2)%5]
        if u<=2761 and 1887<=v<=1911 and not half:
            mat=('gravel','coarse_dirt','andesite','gravel')[(u+v//3)%4]
        b.set(u,h-1,v,mat)
        b.fill(u,h,v,u,h+3,v,'air')
        if half:
            b.set(u,h,v,'andesite_slab')
    for v in range(1904,1917):
        t=min(10,v-1904)
        for u in (2766,2767):
            pad(u,v,69+t//2,t%2)
    for u in range(2763,2768):
        for v in (1915,1916):
            pad(u,v,74)
    for v in range(1914,1924):
        for u in (2758,2759):
            pad(u,v,74)
    for v in range(1877,1916):
        t=sum(v>=s for s in (1878,1880,1881,1883,1884,1886,1905,1907,1910,1913))
        pad(2760,v,69+t//2,t%2)
        if v<1887 or v>=1904 or v in (1890,1891,1892,1898,1899):
            pad(2761,v,69+t//2,t%2)


def south(b):
    passage(b,[(634,734),(646,740),(659,740),(669,743),(674,750)],2)
    # 总图支河口以西，北阶通正间。檐廊东西可进，坡后仍通原山口。
    for x in (2340,2372):
        b.fill(x-1,68,1808,x+1,68,1816,PAVE)
        b.fill(x-1,69,1808,x+1,73,1816,'air')
    hushan_room(b,2356,1820)
    tree(b,649,744,16,'pine')
    # 口桥以东仍循山脚到夹镜鸣琴西。留一条亭外旧岸路，三格支径穿方亭。
    passage(b,[(685,754),(693,752),(699,751),(704,754),(711,751),(715,751.5),(716,751.5)],2)
    # 让斜行岸道保持净空，转角处不让草木占到卵石路面。
    for a in range(2484,2562):
        for c in range(1848,1867):
            if b.get(a,68,c)=='gravel':b.fill(a,69,c,a,71,c,'air')
    b.fill(2484,68,1861,2512,68,1864,'gravel')
    b.fill(2484,69,1861,2512,73,1864,'air')
    b.fill(2513,68,1861,2544,68,1863,PAVE)
    b.fill(2513,69,1861,2544,73,1863,'air')
    b.fill(2544,68,1861,2559,68,1863,'gravel')
    b.fill(2544,69,1861,2559,73,1863,'air')
    b.fill(2527,68,1851,2529,68,1855,PAVE)
    b.fill(2527,69,1851,2529,73,1855,'air')
    hushan_inlet(b)
    hushan_stringers_145(b)
    yibi_square(b,2528,1862)
    tree(b,699,755,13,'elm')
    qin_pavilion(b,*P(725,751.5))
    qin_walks(b,*P(725,751.5))
    south_river_room_130(b)
    qin_east_revetment(b)
    qin_west_bank_135(b)
    qin_bank_returns_166(b)
    passage(b,[(735,751.5),(738,752),(749,751),(756,748),(764,748),
               (771,747),(784,750),(792,748),(800,749),(805,751)],2)
    for u,v in ((741,751),(752,748),(759,750),(787,749),(793,747),(802,752)):
        tree(b,u,v,13+int(u%5),'willow' if u%2 else 'elm')

    # 广育宫山门朝北，背南依山，实砌挡土墙。幡向西飘。
    x,z=P(771,766.5)
    bank(b,771,766.5,53,41,19)
    b.land(x-32,z-29,x+32,z+29)
    pier(b,x,z,32,29,83,'cobblestone',66)
    b.fill(x-32,84,z-29,x+32,90,z+29,'air')
    # 院内台基、北山墙及挡土墙压顶
    b.fill(x-31,83,z-28,x+31,83,z+28,PAVE)
    b.fill(x-35,67,z-30,x+35,82,z-29,'stone_bricks')
    # 图139可辨杂色毛石面层与水平压顶，旧照片不能逐石定位。
    facing=('andesite','cobblestone','stone','tuff','mossy_cobblestone','granite','andesite')
    rng=Random(139)
    for y in range(68,83):
        for s in (-1,1):
            i=8
            while i<=35:
                end=min(35,i+rng.choice((0,1,1,2,3)))
                stone=rng.choice(facing if y<73 else facing[:4])
                b.fill(x+s*i,y,z-30,x+s*end,y,z-30,stone)
                i=end+1
    b.fill(x-35,83,z-30,x+35,83,z-29,EDGE)
    guangyu_ascent(b,x,z)
    # 斜坡掩映台墙；西南、东南两角以拳石、山松收尾。
    for s in (-1,1):
        for k in range(-28,30):
            for j in range(1,18):
                tx,tz=x+(32+j)*s,z+k
                h=round(68+(12+2*sin(k*.32+s))*((18-j)/17)**1.2)
                if b.get(tx,h+1,tz) is None:
                    b.fill(tx,67,tz,tx,h-1,tz,'dirt')
                    b.set(tx,h,tz,'grass_block' if j>1 else 'mossy_cobblestone')
        for k in ((9,24) if s<0 else (-20,9,24)):
            tx,tz=x+s*37,z+k
            h=max(h for h in range(68,85) if b.get(tx,h,tz) is not None)
            tree(b,771+s*9.25,766.5+k/4,17+k%4,'pine',h+1)
    for k in range(-32,33):
        for j in range(1,11):
            tx,tz=x+k,z+29+j
            h=round(68+(11+2*cos(.28*k))*((11-j)/10)**1.3)
            b.fill(tx,66,tz,tx,h-1,tz,'dirt')
            b.set(tx,h,tz,'grass_block' if j>1 else 'mossy_cobblestone')
    passage(b,[(771,751.5),(771,744)],2,68,PAVE,True)
    # 沿原前坊北岸踏面低段收土，避免从草岸直接跌到最末一级。
    b.water(2824,1813,2832,1818)
    quay(b,771,743,'n',3)
    # 《御品》160页记北坡石阶下湖。两侧半步延至末一级，保留最低一行和中线落脚石。
    for s in (-1,1):
        for y,c in ((66,z-100),(67,z-98),(68,z-96)):
            b.fill(x+s,y,c,x+2*s,y,c,'stone_brick_stairs[facing=south]')
    # 《御品》228页所引宫前坊。门外至湖岸另留前坊，三间四柱、剪边为推定。
    guangyu_arch(b,x,z-79)
    screen(b,[(763.25,759.25),(763.25,773.5),
              (778.75,773.5),(778.75,759.25)],84,7,'red','yellow')
    guangyu_courts(b,x,z)
    guangyu_returns(b,x,z)
    guangyu_outer_hut_125(b)
    qin_east_spur_133(b)
    qin_two_banks_161(b)
    qin_spur_toe169(b)
    hall(b,x,84,z+15,29,15,3,1,'xie','yellow','temple','n',2,h=10,interior=False)
    tablet(b,x,93,z+8,'凝祥殿','north')
    # 图84正殿北面出台，两翼矮栏让开正中，仍循旧台高，留足横过院心的宽度。
    b.fill(x-14,84,z+2,x+14,84,z+7,STONE)
    b.fill(x-14,85,z+2,x+14,85,z+7,EDGE)
    for row in (0,1):
        b.fill(x-5,84,z+1-row,x+5,85-row,z+1-row,EDGE)
        b.fill(x-4,85-row,z+1-row,x+4,85-row,z+1-row,'stone_brick_stairs[facing=south]')
    for s in (-1,1):
        # 图84台前两道细横线，下见透空。留原阶口宽和折栏范围，石望柱间换作透栏。
        # 图为研究复原，柱数及木石搭配不作咸丰实测。
        rail(b,x+s*5,z+2,x+s*14,z+2,86,'dark_oak_fence',3)
        rail(b,x+s*14,z+2,x+s*14,z+6,86,'dark_oak_fence',4)
        for i in range(6,14):
            if i not in (8,11):
                b.set(x+i*s,85,z+2,'stone_brick_stairs[half=top,facing=south]')
        for i in (0,1):
            b.set(x+s*5,85+i,z+i,'polished_diorite_stairs[facing=south]')
    # 两配殿相向出前檐、上两步。上院北沿只设石栏，登阶即见正殿。
    for s in (-1,1):
        xx=x+s*24
        guangyu_wing(b,xx,z-11,s)
        b.fill(x+s*31,84,z-14,x+s*31,90,z-8,'red_terracotta')
        b.fill(x+4*s,83,z-13,x+16*s,83,z-9,EDGE)
        rail(b,x+7*s,z-30,x+31*s,z-30,84,'diorite_wall',5)
        b.fill(x+32*s,84,z-30,x+35*s,84,z-30,'diorite_wall')
        b.fill(x+31*s,84,z-30,x+31*s,89,z-29,'red_terracotta')
        b.fill(x+4*s,83,z-26,x+30*s,83,z-24,EDGE)
        b.fill(x+4*s,83,z+3,x+29*s,83,z+5,EDGE)
        # 晚图中轴附近的深色短形难辨用途，院心不设四座石灯。
    # 上院三路交会。接齐阶头和原有两条边石，横路经过中央时留一条齐平通缝。
    for k in (-3,3):
        b.fill(x+k,83,z-30,x+k,83,z+5,EDGE)
    for dz in (-26,-24,-13,-9,-1):
        b.fill(x-2,83,z+dz,x+2,83,z+dz,EDGE)
    b.fill(x-2,84,z+19,x+2,88,z+19,'yellow_terracotta')
    b.fill(x-2,89,z+19,x+2,91,z+19,BEAM)
    # 《御品》161 页，旧移入的木雕、石台及点翠紫竹林，只取材质与层次。
    # 屏位属推拟。殿中神位与旧移雕件不作同一物，保留金色纹心，不塑像。
    b.fill(x-2,86,z+17,x+2,86,z+18,'polished_diorite')
    for k in (-2,2):
        b.set(x+k,86,z+17,'chiseled_quartz_block')
        b.set(x+k,87,z+17,'polished_diorite_slab')
        b.fill(x+k,87,z+18,x+k,90,z+18,RED)
    b.fill(x-1,87,z+17,x+1,87,z+18,'smooth_quartz')
    b.set(x,88,z+18,GOLD)
    b.fill(x-1,90,z+18,x+1,90,z+18,'dark_oak_slab[type=top]')
    tablet(b,x,91,z+18,'恩光仁照','north')
    for s in (-1,1):
        b.fill(x+3*s,86,z+18,x+5*s,91,z+18,'dark_oak_planks')
        b.fill(x+3*s,86,z+17,x+5*s,86,z+17,'polished_diorite')
        b.set(x+4*s,86,z+17,'chiseled_quartz_block')
        # 屏前用细杆贴木雕，避开相邻杆横连成栏，银白石色托起青碧叶片。
        for i,h in ((3,90 if s<0 else 89),(5,89 if s<0 else 90)):
            a=x+i*s
            b.fill(a,87,z+17,a,h,z+17,'warped_fence')
            b.set(a,h+1,z+17,'warped_slab')
        b.fill(x+3*s,90,z+18,x+3*s,92,z+18,RED)
        b.fill(x+3*s,92,z+18,x,92,z+18,BEAM)
    b.fill(x-2,86,z+14,x+2,86,z+15,'dark_oak_slab[type=top]')
    guangyu_offering(b,x,z)
    guangyu_trusses(b,x,z)
    guangyu_joinery140(b,x,z)
    mark(b,'广育宫',x,84,z-10)
    # 南屏晚钟。图84、88、90均见十字，东桥过水后接两排错落的屋。
    x,z=P(796,753)
    passage(b,[(796,747),(796,750.25)],1,68,PAVE)
    # 宫东山脚主路岔出一支通西阶，压在旧坡道上，亭前不另围院。
    passage(b,[(790,748.5),(790,751),(791,752.75),(793,753)],1,68,PAVE)
    passage(b,[(799,753),(801.5,752),(804,750)],1,68,PAVE)
    nanping(b,x,z)
    # 先铺桥头向南的支路，碎石路面收在石阶下。
    passage(b,[(815,747),(817,750),(820,751),(824,754),(828,755)],2)
    nanping_crossing(b)
    guangyu_lakeside148(b)


def nanping(b,x,z):
    """图88样1196十字，按五格共用四根内柱。四向踏道、交脊和檐色为拟作。
    《昔日的夏宫》明记外檐匾。现见平面及文字均不足以定位另座钟架。"""
    pier(b,x,z,10,10,68,foot=66)
    for i in range(-10,11):
        for j in range(-10,11):
            u,v=x+i,z+j
            r,a=sorted((abs(i),abs(j)))
            if r>4:
                # 四角退回地面，窄散水以外留草地。
                b.set(u,68,v,'grass_block' if r>5 else PAVE)
                continue
            b.set(u,69,v,STONE)
            tile=EDGE if r==4 or a==10 else PAVE
            if r==3 or a in (3,9):
                tile='polished_diorite' if r==3 and a in (3,9) else STONE
            b.set(u,70,v,tile)
    # 中格向四面敞开。坐凳退到每臂两侧，不再横拦东西来路。
    for dx,dz,face in ((0,-1,'south'),(1,0,'west'),(0,1,'north'),(-1,0,'east')):
        def pos(d,s):
            return x+dx*d-dz*s,z+dz*d+dx*s
        for d in (11,12,13):
            for s in range(-3,4):
                u,v=pos(d,s)
                b.set(u,68,v,EDGE if abs(s)==3 else PAVE)
                if d==13:continue
                h=81-d
                if d==11:b.set(u,69,v,STONE)
                b.set(u,h,v,EDGE if abs(s)==3 else 'stone_brick_stairs[facing='+face+']')
        for s in (-3,3):
            for d in (3,9):
                u,v=pos(d,s)
                b.set(u,71,v,'polished_diorite')
                b.fill(u,72,v,u,75,v,RED)
            for d in range(4,9):
                u,v=pos(d,s)
                b.set(u,71,v,'spruce_slab')
                u,v=pos(d,4 if s>0 else -4)
                b.set(u,71,v,FENCE)
        # 中格与四臂分架，柱侧承托，抬头可辨两道枋。灯在两侧暗角，明间空出。
        for d in range(3,10):
            for s in range(-3,4):
                u,v=pos(d,s)
                if d in (3,9) or abs(s)==3:
                    b.set(u,75,v,JADE if d==3 else 'warped_planks')
                    b.set(u,76,v,BEAM)
                    if (d in (3,9) and abs(s)==2) or (abs(s)==3 and d in (4,8)):
                        b.set(u,74,v,'dark_oak_slab[type=top]')
                if d in (5,7):
                    b.set(u,77,v,'spruce_planks')
        u,v=pos(7,3)
        b.set(u,74,v,LAMP)
        for s in (-3,3):
            for d,t in ((9,4),(10,3),(10,4),(4,4)):
                u,v=pos(d,t if s>0 else -t)
                b.set(u,76,v,'dark_oak_slab[type=top]')
    # 一重十字交脊。两面坡相交取高，角梁起翘，四端正脊各退两格。
    for i in range(-11,12):
        for j in range(-11,12):
            r,a=sorted((abs(i),abs(j)))
            if r>5:continue
            u,v=x+i,z+j
            t=max(r,a-8)
            corner=a==11 and r>=4
            y=77+(5-t)//2+int(corner)
            if r==5 or a==11:
                b.set(u,76,v,'dark_oak_slab[type=top]')
            if corner:b.set(u,77,v,BEAM)
            if r==0 or r==a or a>=9 and r==a-8:
                b.set(u,y,v,'deepslate_tiles')
                b.set(u,y+1,v,'deepslate_brick_slab' if r or a>=9 else 'deepslate_bricks')
            else:
                b.set(u,y,v,'deepslate_tiles' if t%2==0 else 'deepslate_tile_slab')
            if t<4 and a<=10:
                b.set(u,y-1,v,BEAM if r in (0,3) or a in (3,9) else 'spruce_slab[type=top]')
    # 亭心梁底四方收小，井口不垂器物，借相交的两组檩木分出明暗。
    for i in range(-2,3):
        for j in range(-2,3):
            a=max(abs(i),abs(j))
            if a==2:
                b.set(x+i,77,z+j,'stripped_dark_oak_log[axis='+('x' if abs(j)==2 else 'z')+']')
            elif a==1:
                b.set(x+i,78,z+j,'spruce_planks')
    for i,j in ((8,0),(-8,0),(0,8),(0,-8)):
        b.set(x+i,81,z+j,'deepslate_brick_slab')
    b.set(x,81,z,'deepslate_tile_slab')
    tablet(b,x,75,z-9,'南屏晚鐘','north')
    mark(b,'南屏晚钟',x,71,z-4)


def nanping_crossing(b):
    """南屏晚钟东渡。样1203与道光两张河道图均见近东西的短横带。
    沿用两端落点和原有五对桩。让正中一段平直，转向收在两头。
    """
    def section(i):
        d=min(i,44-i)
        skew=1 if i<22 else -1
        z=1842+skew*(0 if d>=16 else 1 if d>=14 else 6-round(12*d/44))
        h=68+int(d>2)+int(d>7)+int(d>13)
        return z,h
    # 既有河床、水线和桩脚原样保留。中段不砌拱券，两端干地各收三列石帮。
    for i in range(45):
        x=2960+i
        j=min(i,44-i)
        z,h=section(i)
        if j>=5:
            u=round(1848-12*i/44)
            b.water(x,u-4,x,u+4)
        if i%11==0:
            b.fill(x,h-1,z-3,x,h-1,z+3,BEAM if j else 'dark_oak_slab[type=top]')
        if j<=2:
            b.fill(x,66,z-3,x,67,z+3,STONE)
        for k in range(-2,3):
            b.set(x,h,z+k,(EDGE if abs(k)==2 else PAVE) if j<=2 else 'spruce_planks')
            b.fill(x,h+1,z+k,x,h+3,z+k,'air')
            if j in (2,7,13):
                mat='polished_diorite_stairs' if j==2 else 'spruce_stairs'
                b.set(x,h+1,z+k,mat+'[facing='+('east' if i<22 else 'west')+']')
        # 额外一格放在每个转折外侧，踏步不用给转角让位。
        for s in (-1,1):
            a=z+3*s
            turn=0<i<44 and section(i-s)[0]==z+s
            for v in (a,a+s) if turn else (a,):
                pin=i%11==0 and v==a
                if pin:
                    b.fill(x,61,v,x,h-1,v,'stripped_dark_oak_log')
                    b.set(x,65,v,STONE)
                elif j>2:
                    if v==a or h==71:
                        b.set(x,h-1,v,BEAM)
                else:
                    b.fill(x,66,v,x,67,v,STONE)
                b.set(x,h,v,'polished_diorite' if j<=2 else 'mangrove_planks')
                if pin or j==13:
                    b.set(x,h+1,v,'polished_diorite' if j==0 else RED)
                    b.set(x,h+2,v,'smooth_stone_slab' if j==0 else 'cut_sandstone_slab')
                else:
                    b.set(x,h+1,v,FENCE)
    # 桥心两头用横枕收住板端，不压低原有梁底。
    for i in (16,28):
        x=2960+i
        b.fill(x,70,1839,x,70,1845,'stripped_spruce_log[axis=z]')
    for x,z in ((2959,1848),(3005,1836)):
        b.fill(x,68,z-2,x,68,z+2,PAVE)
        for u in (-1,1):
            b.set(x,68,z+u*3,'polished_diorite')
    # 《样式房图档研究》三册夹镜鸣琴节记道光十一年福海南岸改规整花岗石。
    # 十字亭前至桥口两肩，顺现状格网水线只砌陆侧。直段和折角的收头
    # 以灰石表达，长度、压顶和接缝未见逐段工料。桥身用料另作推拟。
    def revet(x,z,a,c):
        b.land(x,z,a,c,66)
        b.fill(x,64,z,a,64,c,STONE)
        b.fill(x,65,z,a,65,c,'andesite')
        b.fill(x,66,z,a,66,c,'polished_andesite')
    for z,x,a in ((1817,2920,2924),(1816,2924,2930),(1815,2930,2946),
                  (1816,2946,2951),(1817,2951,2956),(1818,2956,2963)):
        revet(x,z,a,z)
    # 转向桥下的内弯在背水面错缝。东肩不延至原有苇丛。
    for x,z,c in ((2963,1819,1821),(2964,1821,1823),(2965,1823,1825),
                  (2966,1825,1827),(2967,1827,1829),(2968,1829,1832),
                  (2969,1832,1835),(2970,1835,1838),(2971,1838,1838),
                  (2984,1811,1816),(2985,1810,1818),(2986,1810,1810),(2987,1810,1810),
                  (2986,1818,1821),(2987,1821,1824),(2988,1824,1827),
                  (2989,1827,1829)):
        revet(x,z,x,c)
    for z,x,a in ((1809,2987,2988),(1808,2988,2990),(1807,2990,2991),
                  (1806,2991,2992),(1805,2992,2994),(1804,2994,2995),
                  (1803,2995,2997),(1802,2997,2998),(1801,2998,2998)):
        revet(x,z,a,z)


def round_gate(b,x,z,along_x=False):
    """随墙圆光门。外一圈青砖券口，踏步净宽三格。"""
    for k,d in enumerate((1,2,2,2,1,-1)):
        for i in range(-3,4):
            a,c=(x+i,z) if along_x else (x,z+i)
            if abs(i)<=d:
                b.set(a,69+k,c,'air')
            elif abs(i)<=(1 if k==5 else d+1):
                b.set(a,69+k,c,'polished_andesite')
    for i in range(-2,3):
        a,c=(x+i,z) if along_x else (x,z+i)
        b.set(a,68,c,EDGE)


def yilan(b):
    # 北端方亭。乾隆三年档匾作“贻兰庭”，重檐只作一层，窗上封腰。
    x,z=P(869,533)
    b.land(x-7,z-8,x+7,z+8)
    pavilion(b,x,69,z,13,4,tile='gray',base=2,h=8)
    # 绢画见外檐柱、朱栏与后退一线的格扇。三条南北通道保留。
    wood='stripped_oak_log'
    for s in (-1,1):
        for i in range(-5,6):
            for side in (0,1):
                a,c=(x+i,z+s*6) if not side else (x+s*6,z+i)
                if not side and abs(i)<=1:continue
                b.fill(a,71,c,a,76,c,'air')
                if abs(i)==3:
                    b.set(a,71,c,'polished_diorite')
                    b.fill(a,72,c,a,76,c,wood)
                else:
                    b.set(a,71,c,FENCE)
                    b.set(a,76,c,'warped_slab[type=top]')
        for a,c in ((x+6*s,z-6),(x+6*s,z+6)):
            b.fill(a,72,c,a,76,c,wood)
        b.fill(x-2,76,z+s*6,x+2,76,z+s*6,'stripped_warped_stem[axis=x]')
        # 亭在一层，四面内檐围成小室。画上朝南可辨方心裙板、格心。
        for u in range(-4,5):
            for side in (0,1):
                a,c=(x+u,z+s*4) if not side else (x+s*4,z+u)
                if not side and abs(u)<=1:continue
                if abs(u)==4 or (abs(u)==2 and not side):
                    b.fill(a,71,c,a,76,c,wood)
                    continue
                b.fill(a,71,c,a,72,c,'stripped_acacia_log')
                b.fill(a,73,c,a,75,c,GLASS if u%2 else 'dark_oak_fence')
                b.set(a,76,c,BEAM)
                if not side and abs(u)==3:
                    b.set(a,72,c+s,'dark_oak_button[face=wall,facing='+('south' if s>0 else 'north')+']')
        b.fill(x-3,76,z+s*4,x+3,76,z+s*4,'stripped_dark_oak_log[axis=x]')
        for u in (-2,2):
            b.set(x+u,75,z+5*s,'spruce_stairs[facing='+('south' if s>0 else 'north')+',half=top]')
        b.fill(x-5,77,z+6*s,x+5,77,z+6*s,'stripped_warped_stem[axis=x]')
    # 绢本36与朱墨本199，亭前两侧短栏转向山面。朱栏上另有一线压手，
    # 扇心退在栏后，裙板有上下两道浅边。明间仍留三格，扇的开度为游览取舍。
    for d in (-1,1):
        a=x+3*d
        b.set(a,71,z+4,'mangrove_planks')
        b.set(a,72,z+4,'stripped_birch_log[axis=x]')
        b.set(a,76,z+4,'stripped_spruce_log[axis=x]')
        b.set(a,71,z+5,'mangrove_trapdoor[facing=south,open=true]')
        b.fill(x+d*2,71,z+5,x+d*2,74,z+5,
               'dark_oak_trapdoor[open=true,facing='+('west' if d>0 else 'east')+']')
        for i in (2,4,5):
            b.set(x+d*i,72,z+6,'mangrove_trapdoor[half=bottom]')
        for i in (4,5):
            b.set(x+d*i,75,z+6,'dark_oak_stairs[half=top,facing='+('west' if (i==4)==(d>0) else 'east')+']')
        b.set(x+d*6,71,z+6,'polished_diorite')
        for j in (-5,-4,-2,-1,0,1,2,4,5):
            if d<0 and abs(j)<=2:
                continue  # 西窗外当心一跨不抬高，坐沿仍能越栏望湖
            b.set(x+d*6,72,z+j,'mangrove_trapdoor[half=bottom]')
        for j in (-3,3):
            b.set(x+6*d,75,z+j,'stripped_spruce_log')
        b.set(x+d*6,77,z+6,'stripped_warped_stem[axis=x]')
        b.set(x+d*5,77,z+6,'stripped_spruce_log[axis=x]')
        b.set(x+d*6,77,z+5,'stripped_spruce_log[axis=z]')
    # 亭东外侧长条台口至东南收头，下为断续的石脚。图上台石和斜石
    # 分两层，不能拿现状散落的石件搭作另一条登亭正阶。
    for j in range(-7,8):
        b.set(x+7,70,z+j,'polished_diorite' if j in (-7,-3,3,7) else EDGE)
        b.set(x+7,69,z+j,'andesite' if j in (-7,-6,-3,-2,3,6,7) else 'polished_andesite')
    for i in range(-7,8):
        if -1<=i<=2:continue
        b.set(x+i,70,z+7,'polished_diorite' if abs(i) in (3,7) else EDGE)
        b.set(x+i,69,z+7,'polished_andesite' if i%3 else 'andesite')
    for u,j,mat in (
        (8,-3,'andesite_slab'),(8,-2,'andesite_stairs[facing=south]'),
        (8,-1,'tuff'),(8,0,'andesite'),(9,0,'stone_slab'),
        (8,2,'cobblestone_slab'),(8,3,'andesite_stairs[facing=west]'),
        (8,4,'tuff'),(9,4,'andesite_stairs[facing=west]'),
        (8,5,'andesite'),(9,5,'cobblestone_slab'),
        (8,6,'andesite_slab'),(8,7,'cobblestone_slab')):
        b.set(x+u,69,z+j,mat)
    b.set(x+8,70,z+4,'andesite_slab')
    # 南台步沿用两级与原宽，西缘石帮和东侧接墙的转角分开收头。
    for i in (-1,0,1):
        b.set(x+i,70,z+8,'polished_andesite_stairs[facing=north]')
        b.set(x+i,69,z+9,'polished_andesite_stairs[facing=north]')
    b.set(x-2,70,z+8,'polished_diorite')
    b.set(x-2,69,z+9,'polished_diorite')
    # 临湖西窗中央上卷，坐沿看得见水面。腰檐三格短窗。
    b.fill(x-4,72,z-1,x-4,75,z+1,'air')
    for j in (-2,2):b.fill(x-4,72,z+j,x-4,75,z+j,wood)
    b.fill(x-3,71,z-2,x-3,71,z+2,'spruce_slab')
    b.fill(x-4,81,z-4,x+4,86,z+4,'air')
    b.fill(x-4,81,z-4,x+4,81,z+4,JADE)
    for s in (-1,1):
        for i in range(-4,5):
            post=abs(i) in (1,4)
            # 下半格心用横枋，窗后留浅色衬。仅为重檐腰窗，不加楼层。
            for a,c,u,t in ((x+i,z+4*s,0,s),(x+4*s,z+i,s,0)):
                if post:
                    b.fill(a,82,c,a,83,c,'stripped_spruce_log')
                else:
                    b.fill(a,82,c,a,83,c,'white_stained_glass')
                    b.fill(a-u,82,c-t,a-u,83,c-t,'birch_planks')
                    b.set(a+u,82,c+t,'spruce_slab')
    for i in range(-5,6):
        for j in range(-5,6):
            k=5-max(abs(i),abs(j))
            h=84+round(.4*k+.07*k*k)+max(0,abs(i)+abs(j)-8)
            if h>84:
                b.fill(x+i,max(84,h-2),z+j,x+i,h-1,z+j,BEAM if not k else 'deepslate_tiles')
            tile='deepslate_tiles' if h==84 else 'deepslate_tile_slab'
            b.set(x+i,h,z+j,'polished_deepslate' if abs(i)==abs(j) else tile)
    b.set(x,89,z,'polished_andesite')
    b.set(x,90,z,'andesite_wall')
    b.set(x,91,z,'polished_andesite_slab')
    tablet(b,x,77,z+6,'貽蘭庭')
    reading_desk(b,x+3,71,z,True)
    # 坐具收至案前，三条过亭动线均留空。
    b.set(x+1,71,z,'air')
    b.set(x+2,71,z,'spruce_stairs[facing=west]')


def hanxu_vase_wall(b):
    """绢本第三十六景，刻本《御制圆明园诗》与花瓶门残石。
    瓶身、收颈与什锦窗。四座南窗取刻本，水粉另作三座。
    """
    x,z=3222,1009
    pale='smooth_sandstone'
    # 亭南接墙接三格台阶，南端折西贴到殿北侧。
    for j in range(987,1033):
        b.set(x,68,j,EDGE)
        b.fill(x,69,j,x,70,j,STONE)
        b.fill(x,71,j,x,75,j,WHITE)
        b.set(x,76,j,'deepslate_tiles')
        b.set(x,77,j,'deepslate_tile_slab')
        for u in (x-1,x+1):
            b.set(u,76,j,'deepslate_tile_slab')
    for u in range(3217,x):
        b.fill(u,69,1032,u,70,1032,STONE)
        b.fill(u,71,1032,u,75,1032,WHITE)
        b.set(u,76,1032,'deepslate_tiles')
        b.set(u,77,1032,'deepslate_tile_slab')
        b.set(u,76,1031,'deepslate_tile_slab')
        b.set(u,76,1033,'deepslate_tile_slab')
    b.fill(3217,69,1033,3217,75,1034,WHITE)
    b.fill(3217,69,1033,3217,70,1034,STONE)
    b.set(3217,76,1033,'deepslate_tiles')
    # 门口下部圆转，瓶腹与颈间做两层收口，檐下短唇反出。
    for u in range(-3,4):
        i=abs(u)
        outer='north' if u<0 else 'south'
        for h,r in enumerate((1,2,2,2,1,0,1),69):
            if i<=r:
                m='air'
            elif i==r+1:
                m=pale
                if h==69:m='smooth_sandstone_stairs[facing='+outer+']'
                if h==73:m='smooth_sandstone_stairs[half=top,facing='+outer+']'
                if h==74:m='smooth_sandstone_stairs[half=top,facing='+outer+']'
            else:continue
            b.set(x,h,z+u,m)
        if i<=2:b.set(x,68,z+u,'polished_diorite')
    # 九洞均为真透。北首小扇、菱、折肩、方、六角，南列用圆角和方折相间。
    for j,cut in ((988,'fan'),(992,'lozenge'),(996,'step'),(1000,'square'),
                  (1004,'hex'),(1015,'round'),(1019,'step'),(1023,'square'),(1027,'lozenge')):
        for u in (-1,0,1):
            side='south' if u>0 else 'north'
            lo=hi='air'
            if u and cut in ('fan','lozenge','hex','round','step'):
                lo='polished_andesite_stairs[facing='+side+']'
            if u and cut in ('lozenge','round','hex'):
                hi='polished_andesite_stairs[facing='+side+',half=top]'
            if cut=='hex' and u:lo=hi='smooth_stone'
            if cut=='fan':
                lo='smooth_stone' if u else 'smooth_stone_slab'
                hi='smooth_stone_slab[type=top]'
            if cut=='lozenge' and u:lo='smooth_stone'
            if cut=='step' and not u:hi='smooth_stone_slab[type=top]'
            b.set(x,70,j+u,'polished_andesite')
            b.set(x,71,j+u,lo)
            b.set(x,72,j+u,'air')
            b.set(x,73,j+u,hi)
            b.set(x,74,j+u,'smooth_stone')
    # 旧台西出水阶不动，从门外折回旧路。低草坡绕过杏树，沿墙至小屋。
    for u in range(3223,3239):
        b.fill(u,68,1008,u,68,1010,PAVE)
        b.fill(u,69,1008,u,72,1010,'air')
    b.fill(3224,68,1005,3226,68,1008,PAVE)
    b.fill(3224,69,1005,3226,72,1008,'air')
    for j in (1004,1009):
        b.fill(3216,68,j-1,3221,68,j+1,EDGE)
    b.fill(3217,68,1005,3219,68,1008,EDGE)


def hanxu_south_porch(b):
    """会心不远南山一小卷，四檐柱与台阶。北组绢画可见，样1203仍有南出短线。"""
    # 北门内把陈设收向次间，明间与外石级对准。
    b.fill(3209,70,1033,3211,70,1033,'stone_brick_stairs[facing=south]')
    b.fill(3210,71,1035,3211,73,1035,'air')
    b.fill(3209,71,1036,3211,72,1039,'air')
    b.set(3208,71,1036,'lectern[facing=west]')
    b.fill(3213,71,1037,3213,71,1039,'dark_oak_slab[type=top]')
    b.set(3213,72,1037,'flower_pot')
    b.set(3214,71,1038,'spruce_stairs[facing=east,half=bottom]')
    # 西阶南端收一步，接原有芦汀站的平地。
    b.set(3201,69,1048,'stone_brick_stairs[facing=north]')
    x=3211
    b.fill(x-3,68,1056,x+3,68,1058,STONE)
    b.fill(x-2,68,1059,x+2,68,1059,EDGE)
    b.fill(x-3,69,1056,x+3,69,1058,STONE)
    b.fill(x-3,70,1055,x+3,70,1058,EDGE)
    b.fill(x-1,69,1059,x+1,69,1059,'stone_brick_stairs[facing=north]')
    b.fill(x-1,70,1059,x+1,70,1059,'air')
    b.fill(x-1,70,1058,x+1,70,1058,'stone_brick_stairs[facing=north]')
    for s in (-1,1):
        u=x+s*2
        b.fill(u,75,1054,u,75,1059,'stripped_dark_oak_log[axis=z]')
        b.set(u,69,1059,EDGE)
        for v in (1055,1058):
            b.set(u,71,v,'polished_diorite')
            b.fill(u,72,v,u,74,v,'stripped_oak_log')
            b.fill(x-2,75,v,x+2,75,v,'stripped_warped_stem[axis=x]')
    # 三格窗心，南墙不因画中的出檐而凿作正门。
    b.fill(x-2,71,1054,x+2,72,1054,STONE)
    b.fill(x-2,73,1054,x+2,75,1054,WHITE)
    b.fill(x-1,73,1054,x+1,74,1054,GLASS)
    b.fill(x,73,1054,x,74,1054,'dark_oak_fence')
    for u in range(-3,4):
        for v in range(1055,1060):
            h=(78,77,76,76)[abs(u)]
            if abs(u)<2:b.fill(x+u,76,v,x+u,h-1,v,BEAM)
            b.set(x+u,h,v,'deepslate_tile_slab' if abs(u) in (0,3) else 'deepslate_tiles')
            if v==1059 and abs(u)==3:b.set(x+u,h,v,'polished_deepslate')


def hanxu_east_room(b):
    """样1704、样1203。贻兰庭东南、山脚里侧的短屋。约三格，不署屋名。
    纵向取四道柱线，向西留檐步。前后窗、高低及屋内的坐沿均推拟。
    """
    x,z=3244,996
    b.fill(x-6,68,z-7,x+6,68,z+7,STONE)
    b.fill(x-6,69,z-7,x+6,80,z+7,'air')
    b.fill(x-6,69,z-7,x+6,69,z+7,EDGE)
    b.fill(x-4,69,z-5,x+4,69,z+5,'spruce_planks')
    b.fill(x-7,68,z-2,x-7,68,z+2,PAVE)
    b.fill(x-7,69,z-2,x-7,72,z+2,'air')
    b.fill(x-6,69,z-1,x-6,69,z+1,'andesite_stairs[facing=east]')
    cols=(-6,-2,2,6)
    beam='stripped_spruce_log[axis=x]'
    tie='stripped_dark_oak_log[axis=z]'
    green='stripped_warped_stem'
    for s in (-1,1):
        a=x+5*s
        b.fill(a,70,z-6,a,71,z+6,STONE)
        b.fill(a,72,z-6,a,74,z+6,WHITE)
        b.fill(a,75,z-7,a,75,z+7,tie)
        for j in cols:
            b.set(a,70,z+j,'polished_diorite')
            b.fill(a,71,z+j,a,74,z+j,'stripped_spruce_log')
            b.fill(x-5,75,z+j,x+5,75,z+j,beam)
        for j in (-4,0,4):
            c=z+j
            if s<0 and j==0:
                b.fill(a,70,c-1,a,74,c+1,'air')
                b.fill(a,74,c-1,a,74,c+1,tie)
                continue
            h=72 if s<0 else 73
            b.fill(a,h,c-1,a,73,c+1,GLASS)
            b.fill(a,h,c,a,73,c,'spruce_fence')
            b.fill(a,74,c-1,a,74,c+1,tie)
            b.fill(a,h-1,c-1,a,h-1,c+1,'stripped_oak_log[axis=z]')
        end=z+s*6
        b.fill(x-4,70,end,x+4,71,end,STONE)
        b.fill(x-4,72,end,x+4,74,end,WHITE)
        # 端墙留小窗，槛下留坐沿。沿着中缝看通两头，不作穿院门。
        b.fill(x-1,72,end,x+1,73,end,GLASS)
        b.fill(x,72,end,x,73,end,'dark_oak_fence')
        b.fill(x-2,70,end-s,x+2,70,end-s,'spruce_slab')
        b.fill(x-2,71,end,x+2,71,end,beam)
        for j in (-2,2):
            b.fill(x+j,72,end,x+j,74,end,'stripped_spruce_log')
            b.fill(x+j,74,z+s*2,x+j,75,z+s*2,green)
            b.set(x+j,73,z+s*2,LAMP)
    b.fill(x+3,70,z-2,x+3,70,z+2,'dark_oak_slab[type=top]')
    for u in range(-6,7):
        d=abs(u)
        y=(80,79,78,77,77,76,76)[d]
        for v in range(-7,8):
            if d<=5:
                if abs(v)==6 and y>76:b.fill(x+u,76,z+v,x+u,y-1,z+v,WHITE)
                if y>76:b.set(x+u,y-1,z+v,BEAM)
            mat='deepslate_tile_slab' if d in (4,6) else 'deepslate_tiles'
            if abs(v)==7 or d==0:mat='polished_deepslate'
            b.set(x+u,y,z+v,mat)
        if d==5:
            b.fill(x+u,75,z-7,x+u,75,z+7,tie)
    b.fill(x,81,z-7,x,81,z+7,'polished_deepslate_slab')
    for a in (x-5,x+5):
        b.fill(a,76,z-7,a,76,z+7,'deepslate_tiles')

    # R106。两图长边之间都多一道南北线。东带三格可辨，西带横线偏弱。
    # 按纵向柱架落脚，无隔墙依据。明间保留看穿的三格，窗下坐沿不切断。
    for j in (-2,2):
        b.set(x,70,z+j,'polished_diorite')
        b.fill(x,71,z+j,x,74,z+j,'stripped_spruce_log')
        b.fill(x-1,74,z+j,x+1,74,z+j,beam)
        b.fill(x+1,69,z+j,x+4,69,z+j,beam)
    b.fill(x,75,z-6,x,75,z+6,tie)
    b.fill(x,69,z-5,x,69,z+5,tie)
    for s in (-1,1):
        # 柱头往两次间退，低槛不过明间。只在檐下分出东西地面做法。
        b.set(x,74,z+s,'dark_oak_stairs[half=top,facing='+('north' if s<0 else 'south')+']')
        b.set(x,74,z+s*3,'spruce_stairs[half=top,facing='+('north' if s>0 else 'south')+']')
        b.fill(x,70,z+min(3*s,4*s),x,70,z+max(3*s,4*s),tie)
        b.set(x,71,z+4*s,'spruce_fence')
        b.fill(x-1,74,z+6*s,x+1,74,z+6*s,beam)
        b.fill(x,75,z+6*s,x,78,z+6*s,'stripped_spruce_log')
    for i in (-4,-3,-2,-1):
        b.fill(x+i,69,z-5,x+i,69,z+5,'birch_planks' if i in (-4,-1) else 'spruce_planks')
    # 明间与西阶同轴。外檐以下作透槛，朝亭一带收成可沿行的檐步。
    for j in (-4,4):
        b.fill(x-5,71,z+j-1,x-5,73,z+j+1,'air')
        b.fill(x-5,71,z+j-1,x-5,71,z+j+1,'dark_oak_slab')
        for k in (-1,1):
            b.set(x-5,73,z+j+k,'spruce_stairs[half=top,facing='+('north' if k<0 else 'south')+']')
    for k in (-1,1):
        b.set(x-5,73,z+k,'dark_oak_stairs[half=top,facing='+('north' if k<0 else 'south')+']')


def storehouses(b):
    """明春门北。两列横向，东端齐，北长南短。与山后的南北向库、值房分开。"""
    # 乾隆五十七年十二月二十五日销算清单有木柱、枋垫、檩椽、瓦口、
    # 阶条和山墙、槛墙。样1704、1203可辨长短和东端，分格与早年总数
    # 并非逐格相符。保留档载总数，依地盘比例分为十三与八，隔间和门数酌定。
    post='stripped_spruce_log'
    frame='stripped_dark_oak_log[axis=x]'
    binder='spruce_log[axis=z]'
    brick='light_gray_terracotta'
    tile='deepslate_tiles'
    trim='polished_deepslate_slab'
    # 样1203两屋中距约为北横长的四分之一稍多。南库墙后仍是原巷。
    for z,n,doors,cuts in ((915,13,(1,4,6,8,11),(3,5,8,10)),
                           (940,8,(1,4,6),(3,5))):
        x1=3354
        x0=x1-n*7
        axes=list(range(x0,x1+1,7))
        # 保持北库后原山脚的平地边线，移屋不移山。
        b.land(x0-2,z-7-(3 if n==13 else 0),x1+2,z+7)
        b.fill(x0-1,68,z-6,x1+1,68,z+6,STONE)
        b.fill(x0-1,69,z-5,x1+1,69,z+6,EDGE)
        # 北檐下贴后墙收阶，仍给旧巷留平面。
        b.fill(x0-1,68,z-6,x1+1,68,z-6,EDGE)
        b.fill(x0-1,69,z-6,x1+1,72,z-6,'air')
        b.fill(x0+1,69,z-4,x1-1,69,z+4,'spruce_planks')
        b.fill(x0,70,z-5,x1,74,z+5,'air')
        # 清单将桁、椽子和望板分列。五桁的排布、每间三道示意椽和出檐尺度推拟。
        # 桁在下，椽随坡，上承板，外侧连檐收瓦。板底不作满铺第二层天花。
        pole='stripped_spruce_log[axis=z]'
        for j in range(-7,8):
            rise=(9,8,6,5,4,3,2,1)[abs(j)]
            h=76+rise//2
            u=z+j
            b.fill(x0-1,h,u,x1+1,h,u,tile if rise%2 else 'deepslate_tile_slab')
            b.fill(x0-1,h-1,u,x1+1,h-1,u,'spruce_planks')
            for x in (x0-1,x1+1):
                b.set(x,h,u,'polished_deepslate' if rise%2 else trim)
                b.set(x,h-1,u,binder)
            if abs(j)<=5:
                for x in (x0,x1):
                    b.fill(x,70,u,x,h-1,u,brick)
                    b.fill(x,70,u,x,71,u,STONE)
            if j in (-3,0,3):
                b.fill(x0,h-3,u,x1,h-3,u,frame)
                if j==0:
                    for x in axes:
                        b.set(x,76,u,post)
            if abs(j)==7:
                b.fill(x0-1,75,u,x1+1,75,u,frame)
                b.fill(x0-1,76,u,x1+1,76,u,'deepslate_tile_stairs[facing='+('north' if j>0 else 'south')+']')
            for a in axes[:-1]:
                for x in (a+1,a+3,a+5):
                    b.set(x,h-2,u,pole)
                    # 折坡处错一格咬住上一步，檐端单留通长横木。
                    if abs(j) in (2,3,5):
                        b.set(x,h-1,u,pole)
                    if abs(j)==6:
                        b.set(x,74,u,'spruce_stairs[half=top,facing='+('north' if j>0 else 'south')+']')
        b.fill(x0-1,81,z,x1+1,81,z,trim)
        for x in (x0,x1):
            b.fill(x,73,z-1,x,73,z+1,'dark_oak_fence')
            b.fill(x,74,z-1,x,74,z+1,binder)
            b.set(x,77,z,frame)
        for m,x in enumerate(axes):
            if m in cuts:
                b.fill(x,70,z-4,x,74,z+4,brick)
                b.fill(x,70,z-4,x,70,z+4,STONE)
            b.fill(x,75,z-6,x,75,z+6,binder)
            for j in (-3,3):
                b.set(x,75,z+j,frame)
            for s in (-1,1):
                u=z+s*5
                b.set(x,70,u,'andesite')
                b.fill(x,71,u,x,74,u,post)
                b.set(x,74,u+s,'spruce_stairs[half=top,facing='+('north' if s>0 else 'south')+']')
        for k,x in enumerate(axes[:-1]):
            # 后檐高气窗与山墙不通门。前檐一段木槛一段砖裙，库门前设石阶条。
            for s in (-1,1):
                u=z+5*s
                b.fill(x+1,74,u,x+6,74,u,frame)
                if s==1 and k in doors:
                    for i in (x+1,x+6):
                        b.fill(i,70,u,i,73,u,'dark_oak_planks')
                        b.set(i,71,u+1,'dark_oak_button[face=wall,facing=south]')
                    b.fill(x+2,69,u,x+5,69,u,frame)
                    b.fill(x+2,69,u+2,x+5,69,u+2,'polished_andesite_stairs[facing=north]')
                    b.fill(x+2,68,u+2,x+5,68,u+2,STONE)
                    for i in (x+1,x+6):
                        b.set(i,69,u+2,EDGE)
                    b.fill(x+1,68,u+3,x+6,68,u+(3 if n==13 else 4),EDGE)
                    continue
                b.fill(x+1,70,u,x+6,71,u,STONE)
                b.fill(x+1,72,u,x+6,73,u,brick)
                b.fill(x+2,73,u,x+5,73,u,'spruce_fence')
                if s>0:
                    b.fill(x+2,72,u,x+5,72,u,'dark_oak_fence')
                    b.fill(x+2,71,u,x+5,71,u,frame)
                    b.fill(x+2,71,u+1,x+5,71,u+1,'spruce_trapdoor[half=top,facing=north]')
                else:
                    b.fill(x+2,72,u,x+5,72,u,frame)
            # 隔地板架在后墙下，不堵檐前搬运线。案、桶、照明均为用途推拟。
            if k in doors:
                b.fill(x+1,75,z,x+6,75,z,frame)
                b.set(x+4,74,z,LAMP)
                b.fill(x+2,70,z-4,x+5,70,z-3,'dark_oak_slab[type=top]')
                for i in (x+2,x+5):
                    b.set(i,70,z-3,'dark_oak_stairs[half=top,facing=north]')
                b.set(x+2,71,z-4,'barrel[facing=south]')
            else:
                for i in (x+1,x+6):
                    b.fill(i,70,z-3,i,73,z-3,post)
                for h in (70,72):
                    b.fill(x+2,h,z-4,x+5,h,z-3,'spruce_slab[type=top]')
                if k%2==0:
                    b.fill(x+2,71,z-4,x+3,71,z-4,'barrel[facing=south]')
                else:
                    b.set(x+5,73,z-4,'barrel[facing=up]')
                if k==0 or k in cuts:
                    b.fill(x+1,70,z-1,x+1,70,z+2,'spruce_slab[type=top]')
                    b.set(x+1,71,z,'barrel[facing=east]')
        # 宅前横巷止于东侧原路以西，避让第108线西转处。
        if n==13:
            # 第一处库门外靠西山脚，石踏与山坡间收窄，过山脚再放宽。
            b.fill(x0-2,68,z+8,x1+2,68,z+8,PAVE)
            b.fill(x0-2,69,z+8,x1+2,71,z+8,'air')
            b.fill(x0+21,68,z+9,x1+2,68,z+10,PAVE)
            b.fill(x0+21,69,z+9,x1+2,71,z+10,'air')
        else:
            b.fill(x0-2,68,z+9,x1+2,68,z+11,PAVE)
            b.fill(x0-2,69,z+9,x1+2,71,z+11,'air')
    for x in (3356,3357):
        b.fill(x,68,922,x,68,951,'andesite')
        b.fill(x,69,922,x,72,951,'air')
    passage(b,[(869,519),(874,518.25),(882,518.25),(885,518.25)],1,68,PAVE)
    passage(b,[(885,518.25),(885,525.25),(888,525.25)],1,68,PAVE)


def hanxu_hillside(b):
    """背山面湖一侧的方亭。顺南北山坳留小径，南口短栏相对。"""
    # 样1704、样1203和样1370平面。方亭在临湖两殿之后、东纵屋之前，
    # 取横向约三成的西侧低脊。不是正东后山最高处。名称未定，不挂匾。
    x,z=P(876,560)
    b.fill(x-5,68,z-5,x+5,70,z+5,'andesite')
    b.fill(x-5,71,z-5,x+5,71,z+5,STONE)
    b.fill(x-5,72,z-5,x+5,72,z+5,EDGE)
    b.fill(x-5,73,z-5,x+5,78,z+5,'air')
    pavilion(b,x,72,z,9,4,tile='gray')
    # 绢本南侧中央口和两翼短栏，侧面有坐沿。北口也留中缝。
    # 台沿收石，木作取深浅两层。四角柱距八格，嵌入原山坡。
    for side in (-1,1):
        j=z+side*4
        i=x+side*4
        for d in (-3,-2,2,3):
            b.set(x+d,73,j,'dark_oak_fence')
            b.set(x+d,74,j,'spruce_trapdoor[half=bottom]')
        for d in (-2,2):
            b.set(x+d,73,j,'stripped_spruce_log')
            b.set(x+d,74,j,'dark_oak_slab')
        b.fill(i,74,z-3,i,74,z+3,'spruce_trapdoor[half=bottom]')
        b.fill(x+3*side,73,z-2,x+3*side,73,z+2,'spruce_slab')
        for d in (-3,3):
            b.set(x+d,77,j,'dark_oak_stairs[half=top,facing='+('west' if d<0 else 'east')+']')
        b.fill(x-1,77,j,x+1,77,j,'stripped_spruce_log[axis=x]')
        for d in (-2,2):
            b.set(x+d,77,j,'spruce_fence')
    # 绢本为方座与平盖的轮廓，仍用原灰瓦攒尖。
    b.set(x,86,z,'polished_deepslate_slab')
    # 山坳路和石肩皆在原陆地上。每段台阶留足脚面和净高。
    def tread(a,c,u,v,h,top):
        b.fill(a,68,c,u,h-1,v,'andesite')
        b.fill(a,h,c,u,h,v,top)
        b.fill(a,h+1,c,u,h+4,v,'air')
    # 南道向东一折后顺山坳而下，保留原观察点。
    tread(3255,1089,3257,1098,69,'mossy_cobblestone')
    tread(3252,1096,3255,1098,69,'andesite')
    tread(3251,1096,3251,1098,70,'andesite_stairs[facing=west]')
    tread(3247,1096,3250,1098,70,'andesite')
    for a,h in ((1095,71),(1094,72)):
        tread(3247,a,3249,a,h,'stone_brick_stairs[facing=north]')
    # 北道折向西坡，在临湖平路前下到原陆面。
    for a,h in ((1082,72),(1081,71)):
        tread(3247,a,3249,a,h,'stone_brick_stairs[facing=south]')
    tread(3244,1078,3249,1080,70,'andesite')
    tread(3243,1078,3243,1080,70,'andesite_stairs[facing=east]')
    tread(3241,1078,3242,1080,69,'andesite')
    tread(3240,1078,3240,1080,69,'andesite_stairs[facing=east]')
    b.land(3235,1078,3239,1080,68)
    b.fill(3235,68,1078,3239,68,1080,'gravel')
    b.fill(3235,69,1078,3239,72,1080,'air')
    # 图中亭右石高、左石较低。轮廓、石色和间距按格取意。
    for i,j,h in ((3252,1094,74),(3253,1094,73),(3252,1095,72),
                  (3251,1094,73),(3243,1095,72),(3242,1095,71),
                  (3244,1096,71),(3250,1082,72),(3245,1082,71)):
        b.fill(i,68,j,i,h-1,j,'tuff')
        b.set(i,h,j,'mossy_cobblestone' if j%2 else 'andesite')
    b.set(3252,75,1094,'andesite_stairs[facing=east]')


def hanxu_roof(b,x,z,*,double):
    """031-8，两座的进深与前后檐不同。仅用于雷峰夕照和惠如春。"""
    w=10 if double else 6
    ext=w+2
    def put(i,y,j,block):
        a,c=(x+j,z+i) if double else (x+i,z+j)
        b.set(a,y,c,block)
    # 两坡用半格过渡。西卷浅、东卷深，勾连处留檐沟，不做硬正脊。
    if double:
        arcs=((-12,(0,0,1,2,4,5,5,4,2,1,0)),
              (-2,(0,1,2,3,5,7,8,8,8,7,5,3,2,1,0)))
        axes=(-10,-7,-4,-2,0,3,6,8,10)
        transverse=(-10,-3,3,10)
        e=77
    else:
        arcs=((-8,(0,0,1,2,3,5,7,8,8,8,7,5,3,2,1,0,0)),)
        axes=(-7,-4,-1,1,4,7)
        transverse=(-6,0,6)
        e=76
    along='z' if double else 'x'
    cross='x' if double else 'z'
    heights={}
    for start,pitch in arcs:
        for k,slope in enumerate(pitch):
            j=start+k
            heights[j]=e+slope//2
            for i in range(-ext,ext+1):
                v=ext-abs(i)
                lip=max(0,3-v-(ext-abs(j)))
                h=slope+lip+(v==0)
                top=e+h//2
                if abs(i)==w:
                    for y in range(e,top):
                        put(i,y,j,WHITE)
                if top>e:
                    put(i,top-1,j,'deepslate_tiles')
                elif abs(j)==ext or v<2:
                    put(i,e-1,j,BEAM)
                rim=v==0
                if rim:
                    mat='polished_deepslate' if h%2 else 'polished_deepslate_slab'
                else:
                    mat='deepslate_tiles' if h%2 else 'deepslate_tile_slab'
                put(i,top,j,mat)
                if v==0 and top>e:
                    put(i,top-1,j,'deepslate_tiles')
                if abs(j)==ext and top>e:
                    put(i,e-1,j,BEAM)
    # 脊下留空。檩下正对梁落短柱。小殿六檩按两廊及室内成对排列。
    for i in transverse:
        for j in range(-w,w+1):
            put(i,75,j,'dark_oak_log[axis='+cross+']')
    for j in axes:
        y=max(e-1,heights[j]-2)
        for i in range(-w-1,w+2):
            put(i,y,j,'spruce_log[axis='+along+']')
            if i in transverse:
                for a in range(76,y):
                    put(i,a,j,'stripped_spruce_log')
    for side in (-1,1):
        if double:
            for j in range(-w,w+1):
                put(w*side,76,j,WHITE if j not in axes else BEAM)
            for i in range(-w,w+1):
                put(i,75,side*w,'dark_prismarine' if i not in transverse else 'cut_sandstone')
        for i in range(-w,w+1):
            put(i,e-1,side*(w+1),'dark_prismarine' if i not in transverse else 'cut_sandstone')
        for j in range(-w,w+1):
            if heights[j]>e:
                put(side*w,heights[j]-1,j,'stripped_dark_oak_log')
        if not double:
            # 西山立面贴样上部圆眼，隔一格另开下方的方窗。
            for j in range(-3,4):
                put(side*w,e,j,WHITE if abs(j)<3 else 'stripped_oak_log')
            for k in (-1,0,1):
                put(w*side,e+1,k,WHITE)
                put(w*side,e+2,k,'stripped_spruce_log' if k else WHITE)
            if side<0:
                put(-w,e+1,0,'gray_stained_glass')
                put(-w,e+2,0,WHITE)


def hanxu_window(b,x,z,*,rear=False):
    """雷峰夕照前卷的西槛与后卷东槛。西明间四扇成对收向门侧。"""
    axes=(-10,-3,3,10)
    for j in axes:
        b.fill(x,70,z+j,x,74,z+j,RED)
        b.set(x,70,z+j,'polished_diorite')
        b.set(x,75,z+j,BEAM)
    b.fill(x,75,z-10,x,75,z+10,'dark_oak_log[axis=z]')
    for a,c in zip(axes,axes[1:]):
        if not rear and a<0<c:
            for side in (-1,1):
                j=z+2*side
                for i in (-1,0):
                    b.set(x+i,70,j,'mangrove_planks')
                    b.set(x+i,71,j,'mangrove_trapdoor[open=true,facing='+('north' if side>0 else 'south')+']')
                    b.fill(x+i,72,j,x+i,73,j,'mangrove_fence')
                    b.set(x+i,74,j,'mangrove_planks')
            continue
        for j in range(a+1,c):
            b.set(x,70,z+j,STONE)
            jamb=j in (a+1,(a+c)//2,c-1)
            b.set(x,71,z+j,'spruce_log[axis=z]')
            b.set(x,74,z+j,'stripped_dark_oak_log[axis=z]')
            if jamb:
                b.fill(x,72,z+j,x,73,z+j,'stripped_spruce_log')
                continue
            # 前卷西次间、后卷东面均为支摘窗。上扇贴楣向外支，下扇落槛。
            # 北次间保留闭合，开闭组合只为展示做法，不指某日实况。
            b.set(x,72,z+j,GLASS)
            if rear or a>0:
                side='east' if rear else 'west'
                u=x+(1 if rear else -1)
                b.fill(x,73,z+j,u,73,z+j,'oak_trapdoor[half=top,facing='+side+']')
            else:
                b.set(x,73,z+j,GLASS)


def leifeng(b,x,z):
    """道光十二年样031-8。敞卷与后卷合于西槛，前檐中二柱减去。"""
    # 样031-8 主体在旧水阶偏北。旧湖口和石帮不动，台身北段只在岸上落脚。
    pier(b,x,z+7,12,12,68,'cobblestone',63)
    b.fill(x-12,68,z-12,x+12,68,z-6,EDGE)
    b.fill(x-11,68,z-11,x+11,68,z+11,STONE)
    b.fill(x-11,69,z-11,x+11,69,z+11,EDGE)
    b.fill(x-10,70,z-10,x+10,75,z+10,'air')
    b.fill(x-9,69,z-9,x-3,69,z+9,'polished_andesite')
    b.fill(x-1,69,z-9,x+6,69,z+9,'spruce_planks')
    # 山面前檐至金柱空敞。两山廊心门在西前廊之后、明间槅扇之前。
    # 样031-8 门跨约四尺，门洞净二格。廊心从此处北行。
    for side in (-1,1):
        c=z+10*side
        b.fill(x-2,70,c,x+10,74,c,WHITE)
        b.fill(x-2,70,c,x+10,71,c,STONE)
        b.fill(x-10,75,c,x+10,75,c,'dark_oak_log[axis=x]')
        for i in (-10,-5,7,10):
            b.fill(x+i,70,c,x+i,74,c,RED)
            b.set(x+i,70,c,'polished_diorite')
        b.fill(x-4,70,c,x-3,73,c,'air')
        b.fill(x-5,74,c,x-2,74,c,'stripped_spruce_log[axis=x]')
        b.fill(x-4,69,c,x-3,69,c,'stripped_dark_oak_log[axis=x]')
        for i in (-4,-3):
            b.set(x+i,73,c,'spruce_stairs[half=top,facing='+('west' if i==-4 else 'east')+']')
        # 两山敞段上端收枋。按旧画及遗址复原图区别石基、白壁、门口。
        b.fill(x-9,74,c,x-6,74,c,'stripped_oak_log[axis=x]')
        b.fill(x-9,69,c,x-6,69,c,'polished_andesite')
        b.fill(x-1,71,c,x+6,71,c,'andesite')
        b.fill(x-1,74,c,x+6,74,c,'smooth_sandstone')
        b.fill(x-4,69,c+2*side,x-3,69,c+2*side,
               'stone_brick_stairs[facing=north]' if side>0 else EDGE)
        b.fill(x+10,70,z+3*side,x+10,74,z+3*side,RED)
        b.set(x+10,70,z+3*side,'polished_diorite')
    b.fill(x+12,69,z-2,x+12,69,z+2,'stone_brick_stairs[facing=west]')
    # 原登舟石阶在正榭前卷偏南，不挪水口。
    b.fill(x-12,69,z+5,x-12,69,z+9,'stone_brick_stairs[facing=east]')
    hanxu_window(b,x-2,z)
    hanxu_window(b,x+7,z,rear=True)
    hanxu_roof(b,x,z,double=True)
    # 旧稿北次间矮座转向西槛。舒展中轴，不把移入内檐的题额误作供位。
    for j in range(-8,-3):
        b.set(x+5,70,z+j,'dark_oak_planks')
        b.set(x+5,71,z+j,'spruce_trapdoor[open=true,facing=west]')
        b.fill(x+3,70,z+j,x+4,70,z+j,'spruce_slab[type=top]')
        b.fill(x+3,71,z+j,x+4,71,z+j,'red_carpet' if -8<j<-4 else 'dark_oak_slab')
    for j in (-8,-4):
        b.set(x+3,70,z+j,'dark_oak_planks')
    for j in (-9,9):
        b.set(x-9,75,z+j,JADE)
        b.set(x-9,74,z+j,LAMP)
    tablet(b,x-2,75,z,'涵虛朗鑑','west')
    tablet(b,x-10,75,z,'雷峰夕照','west')


def huiruchun(b,x,z):
    """道光十二年样031-8与说帖。两间、西窗、北亮子及东间南门。"""
    # 岸脚不随装修改筑。原台基不动，西山向湖面移两格，东面留廊。
    pier(b,x+2,z-1,8,8,68,'cobblestone',64)
    b.fill(x-6,68,z-8,x+8,68,z+7,STONE)
    b.fill(x-6,69,z-8,x+7,69,z+7,EDGE)
    b.fill(x-5,69,z-3,x+5,69,z+3,'spruce_planks')
    b.fill(x-6,70,z-7,x+7,75,z+7,'air')
    # 两山白灰、砖裙。东南角入前廊，北廊开敞，不复图上标拆的坐凳。
    for side in (-1,1):
        a=x+6*side
        b.fill(a,70,z-7,a,75,z+7,WHITE)
        b.fill(a,70,z-7,a,71,z+7,STONE)
        b.fill(a,71,z-3,a,71,z+3,'andesite')
        b.fill(a,75,z-7,a,75,z+7,'stripped_spruce_log[axis=z]')
        for j in (-5,5):
            b.fill(a,72,z+j,a,74,z+j,'smooth_sandstone')
    for j in (-7,-4,4,7):
        for i in (-6,0,6):
            b.fill(x+i,71,z+j,x+i,74,z+j,'stripped_oak_log')
            b.set(x+i,70,z+j,'polished_diorite')
    # 031-8 北立面贴样。每间下二上二，顶上另列三格。按031-9钉板糊纸，
    # 以暖白实面表纸，不透视。两道窄木抹头分别朝室内、檐下露出。
    paper='smooth_quartz'
    for first in (-6,0):
        for k in range(1,6):
            a=x+first+k
            b.set(a,70,z-4,STONE)
            b.fill(a,71,z-4,a,73,z-4,'stripped_spruce_log' if k==3 else paper)
            b.set(a,74,z-4,'smooth_sandstone' if k%2 else 'stripped_oak_log')
            for offset in (-5,-3):
                b.set(a,72,z+offset,'spruce_trapdoor[half=bottom,facing='+
                      ('north]' if offset==-5 else 'south]'))
                b.set(a,74,z+offset,'spruce_trapdoor[half=bottom,facing='+
                      ('north]' if offset==-5 else 'south]'))
    # 槛下孔向西北。西半格低口向北廊放空，避免旧外踏石堵住下半孔。
    b.set(x-5,70,z-4,'stone_brick_stairs[half=top,facing=east]')
    b.set(x-5,70,z-5,'air')
    # 前廊西间支摘窗。于东间槅扇中让出三格。
    for i in range(1,6):
        a=x-i
        b.set(a,70,z+4,STONE)
        b.set(a,71,z+4,'stripped_spruce_log[axis=x]')
        b.set(a,74,z+4,'stripped_dark_oak_log[axis=x]')
        if i==3:
            b.fill(a,72,z+4,a,73,z+4,'stripped_spruce_log')
        else:
            b.set(a,72,z+4,GLASS)
            b.fill(a,73,z+4,a,73,z+5,'oak_trapdoor[half=top,facing=south]')
    for i in (1,5):
        b.fill(x+i,70,z+4,x+i,71,z+4,'spruce_planks')
        b.fill(x+i,72,z+4,x+i,74,z+4,'oak_fence')
        b.set(x+i,71,z+5,'dark_oak_button[face=wall,facing=south]')
    b.fill(x+2,69,z+4,x+4,69,z+4,'dark_oak_log[axis=x]')
    b.fill(x+2,74,z+4,x+4,74,z+4,'dark_oak_log[axis=x]')
    for j in (-7,7):
        b.fill(x-6,75,z+j,x+6,75,z+j,'stripped_spruce_log[axis=x]')
        for i in (-6,0,6):
            b.fill(x+i,75,z-7,x+i,75,z+7,'dark_oak_log[axis=z]')
    hanxu_roof(b,x,z,double=False)
    # 西山窗框中心与上圆眼同轴。贴样留框，内面按说帖作糊纸壁子。
    # 两侧细挺压住纸面边缘，外口由三格收窄。床侧孔在下碱上皮以下。
    b.fill(x-6,72,z-1,x-6,73,z+1,paper)
    for j in (-2,2):
        b.fill(x-6,72,z+j,x-6,73,z+j,'stripped_spruce_log')
        b.set(x-6,71,z+j,'stone_brick_slab')
        side='north' if j>0 else 'south'
        b.fill(x-7,72,z+j//2,x-7,73,z+j//2,
               'spruce_trapdoor[open=true,facing='+side+']')
    for y in (71,74):
        b.fill(x-6,y,z-1,x-6,y,z+1,'spruce_log[axis=z]')
    for j in (-6,6):
        for h in (72,73,74):
            b.set(x-6,h,z+j,'stone_bricks' if h%2 else 'andesite')
        b.set(x-6,73,z+j*5//6,'andesite')
    for j in range(-2,3):
        b.fill(x-5,70,z+j,x-3,70,z+j,'spruce_slab[type=top]')
        b.fill(x-5,71,z+j,x-3,71,z+j,'white_carpet' if j==-2 else 'brown_carpet')
    for j in (-2,2):
        b.set(x-3,70,z+j,BEAM)
        b.set(x-3,71,z+j,'spruce_slab')
    b.fill(x-5,70,z+3,x-3,70,z+3,'dark_oak_slab[type=top]')
    b.set(x-4,71,z+3,'flower_pot')
    # 遗址照片中部另有小方台，未按今日残存形态添加。北廊留两条走线，从东半间外侧下阶。
    b.fill(x+1,69,z-9,x+5,69,z-9,'stone_brick_stairs[facing=south]')
    b.fill(x-6,75,z,x+6,75,z,'dark_oak_log[axis=x]')
    for i in (-3,3):
        b.set(x+i,74,z,LAMP)
    b.fill(x+6,70,z+5,x+6,73,z+6,'air')
    b.fill(x+6,74,z+4,x+6,74,z+7,'stripped_spruce_log[axis=z]')


def hanxu_gallery(b,x,z):
    """自雷峰夕照北山廊心门过去，三跨直行，末间左转进惠如春南廊。"""
    # 样031-8 末一间是共用转角，柱心相距四尺。转角西口不落栏。
    axis=(4,7,12,17,22)
    tx='stripped_dark_oak_log[axis=x]'
    tz='stripped_spruce_log[axis=z]'
    for k in range(4,23):
        c=z+k
        b.fill(x+6,69,c,x+9,69,c,EDGE)
        b.fill(x+7,69,c,x+8,69,c,'spruce_planks')
        b.fill(x+7,70,c,x+8,73,c,'air')
        for i in (6,9):
            a=x+i
            b.set(a,74,c,tz)
            if k in axis:
                if k!=22:
                    b.set(a,70,c,'polished_diorite')
                    # 四尺深游廊用五寸方柱。独立柱身收细，交殿处保留原通柱。
                    if k in (12,17) or (i==9 and k in (4,7)):
                        b.fill(a,71,c,a,72,c,'oak_fence')
                        b.set(a,73,c,'stripped_oak_log')
                    else:
                        b.fill(a,71,c,a,73,c,'stripped_oak_log')
                b.fill(x+6,74,c,x+9,74,c,tx)
            elif i==9 or k>7:
                b.set(a,70,c,'spruce_fence')
                b.set(a,71,c,'spruce_trapdoor[half=bottom]')
                if k-1 in axis or k+1 in axis:
                    b.set(a,73,c,'spruce_stairs[half=top,facing='+('north' if k-1 in axis else 'south')+']')
        if k<=20:
            for i in range(6):
                h=(0,1,2,2,1,0)[i]
                b.set(x+5+i,74,c,JADE if i in (0,5)else tx if k in axis else tz)
                if h==2:b.set(x+5+i,75,c,'spruce_planks')
                b.set(x+5+i,75+h//2,c,'deepslate_tile_slab' if h%2==0 else 'deepslate_tiles')
    # 末间北沿封栏，东南转角与内檐下都有足够的净头空。
    b.fill(x+7,70,z+4,x+8,70,z+4,'spruce_fence')
    b.fill(x+7,71,z+4,x+8,71,z+4,'spruce_trapdoor[half=bottom]')
    b.fill(x+6,69,z+5,x+6,69,z+6,'spruce_planks')
    for i in (8,18):
        b.set(x+7,74,z+i,tx)
        b.set(x+7,73,z+i,LAMP)
    # 样031-8（图91）四跨柱线外的窄带，东侧绕北端，西侧收到小殿南台。
    # 每长跨约五格，柱外约一格。只在现廊台明高度收边，廊下仍能绕山。
    for k in range(3,21):
        b.set(x+10,69,z+k,EDGE)
        if k>7:
            b.set(x+5,69,z+k,EDGE)
    b.fill(x+8,69,z+3,x+9,69,z+3,EDGE)


def hanxu_channel_span(b, north):
    """涵虚朗鉴两口。斜向沿用原两桥堍，板面做三段缓升，平段不新立桩。"""
    # 先取既有过水范围和桩位。样1196、1203能见两处过口，早画见朱栏、板面、细桩。
    p,q=((828.5,487),(840.5,495)) if north else ((875,601),(874,613))
    bridge(b,p,q,'wood',3,3)
    x,z=P(*p)
    a,c=P(*q)
    n=max(abs(x-a),abs(z-c))
    dx,dz=(0,1) if north else (1,0)
    beam='stripped_dark_oak_log[axis='+('x' if north else 'z')+']'
    tie='dark_oak_log[axis='+('z' if north else 'x')+']'
    posts={round(n*k/5) for k in range(6)}
    if north:
        # 低岸观桥处到岸道原差一整格。两块碎石半步收在已有旱坡，不向水口铺路。
        b.land(3076,792,3076,794,67)
        b.fill(3075,68,792,3075,68,793,'andesite_stairs[facing=west]')
    for i in range(n+1):
        t,u=round(x+(a-x)*i/n),round(z+(c-z)*i/n)
        j=min(i,n-i)
        level=round(3*sin(pi*j/n))
        h=68+level
        rise=j>0 and level>round(3*sin(pi*(j-1)/n))
        up=('east' if i<n//2 else 'west') if north else ('south' if i<n//2 else 'north')
        # 以向高处的踏板替代整格断坎。桥面宽、最高板面及水下各桩与前稿相同。
        for r in range(-2,3):
            k,l=t+dx*r,u+dz*r
            if rise:
                b.set(k,h,l,('spruce' if north else 'oak')+'_stairs[facing='+up+']')
            elif not north and 1<=j:
                b.set(k,h,l,'spruce_planks' if i in posts else 'oak_planks')
            elif north and i in posts:
                b.set(k,h,l,'stripped_spruce_log[axis=z]')
            if i in posts and h>68:
                b.set(k,h-1,l,tie)
        for s in (-3,3):
            k,l=t+dx*s,u+dz*s
            b.set(k,h,l,beam)
            if i in posts:
                b.set(k,h+1,l,RED)
                b.set(k,h+2,l,'dark_oak_slab' if north else 'mangrove_slab')
                if h>69:
                    b.set(k,h-1,l,'stripped_spruce_log')
            elif h>69:
                # 梁端在既有边枋里挑出承托，绝不向下侵占桥腹。
                if i+1 in posts or i-1 in posts:
                    face=('east' if i+1 in posts else 'west') if north else ('south' if i+1 in posts else 'north')
                    b.set(k,h-1,l,'dark_oak_stairs[half=top,facing='+face+']')
                else:
                    b.set(k,h-1,l,beam)
    # 资料51两段朱栏到坡肩收头，中间露板。样1196、1203只取过口，不定栏长。
    # 斜段的外角与直板一并排序，过栏头后的第一折也应露板，不留悬出的一节。
    end=17 if north else 16
    plank='stripped_spruce_log[axis='+('x' if north else 'z')+']'
    for s in (-3,3):
        edge=[]
        for i in range(n+1):
            j=min(i,n-i)
            t,u=round(x+(a-x)*i/n),round(z+(c-z)*i/n)
            h=68+round(3*sin(pi*j/n))
            k,l=t+dx*s,u+dz*s
            if i and t!=tx and u!=tz:
                # 与 bridge 的外角取法一致。相邻两块主板都有栏时才绕角。
                outside=s*(dx*(t-tx)+dz*(u-tz))>0
                bx,bz=(k,tz+dz*s) if outside==bool(dx) else (tx+dx*s,l)
                if j>end or min(i-1,n-i+1)>end:
                    b.set(bx,h+1,bz,'air')
                    b.set(bx,h,bz,beam)
                else:
                    edge.append((bx,h,bz))
            tx,tz=t,u
            if j>end:
                b.set(k,h+1,l,'air')
                if i in posts:
                    b.set(k,h+2,l,'air')
                # 两道顺长板示近桥纵缝，桩上横枕仍在板底。
                b.set(t+dx*(s//3),h,u+dz*(s//3),plank)
                edge.clear()
                continue
            edge.append((k,h,l))
            if j==end or i in posts:
                b.set(k,h+1,l,RED)
                b.set(k,h+2,l,'dark_prismarine_slab')
            # 升降处用高侧的短立木搭两层栏枋，脚收在原边梁内，不下穿桥腹。
            for left,right in zip(edge,edge[1:]):
                if left[1]!=right[1]:
                    px,py,pz=max((left,right),key=lambda pt:pt[1])
                    b.fill(px,py,pz,px,py+1,pz,RED)
            edge=edge[-1:]


def rear_gates_129(b):
    """据样1203收山后纵列东墙和附院北折墙。门罩及柱色推拟，守住旧巷两处脚位。"""
    def panel(i,j,high=True):
        b.fill(i,70,j,i,72,j,WHITE)
        b.set(i,73,j,'polished_deepslate')
        if high:
            b.set(i,74,j,'deepslate_tile_slab')

    for j in (*range(1085,1089),*range(1096,1100)):
        panel(3337,j)
    for j in range(1105,1110):
        panel(3315,j,j!=1109)  # 末格收进横屋后檐下，不碰檩
    for i in range(3321,3326):
        panel(i,1105)

    def hood(x,z,span,axis):
        # 以抱框净宽定门罩。仅承一层压瓦，两端各出半步。
        def put(d,k,y,s):
            a,c=(d,k) if axis=='x' else (k,d)
            b.set(x+a,y,z+c,s)
        for d in (-span,span):
            put(d,0,70,'polished_andesite')
            for y in (71,72):
                put(d,0,y,'stripped_spruce_log')
        faces=('south','north') if axis=='x' else ('east','west')
        for d in range(-span-1,span+2):
            if abs(d)<=span:
                put(d,0,73,'stripped_dark_oak_log[axis='+axis+']')
            put(d,0,74,'deepslate_tiles')
            put(d,0,75,'polished_deepslate_slab')
            for k,face in zip((-1,1),faces):
                put(d,k,74,'deepslate_tile_stairs[facing='+face+']')
                if abs(d)==span:
                    put(d,k,73,'dark_oak_slab[type=top]')
    hood(3337,1092,3,'z')
    hood(3318,1105,2,'x')


def hanxu_rear_ranges(b):
    """样1203、1704。东土山后两列长屋，南列向西两小横屋与一道回线。"""
    # 两图均约十三格一列。按既有北列中轴、南端桥和山带调匀开间。
    # 作后勤用房，分库与值守的逐间安排、门窗、坡顶细部与铺设均为推拟。
    post='stripped_spruce_log'
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    tiles='deepslate_tiles'
    cap='polished_deepslate_slab'
    walls='light_gray_terracotta'

    def long_roof(z0,z1):
        # 不起翘的直脊灰瓦，山尖内收白灰，屋端各压一道瓦垄。
        for u in range(-7,8):
            i=3332+u
            h=7-abs(u)
            y=76+h//2
            if y>76:
                b.fill(i,76,z0,i,y-1,z1,'spruce_planks')
                for j in (z0,z1):
                    b.fill(i,76,j,i,y-1,j,WHITE)
            b.fill(i,y,z0-1,i,y,z1+1,tiles if h%2 else 'deepslate_tile_slab')
            for j in (z0-1,z1+1):
                b.set(i,y-1,j,tz)
                b.set(i,y,j,'polished_deepslate' if h%2 else cap)
        b.fill(3332,80,z0-1,3332,80,z1+1,cap)
        for j in (z0,z1):
            b.fill(3327,70,j,3337,75,j,WHITE)
            b.fill(3327,70,j,3337,71,j,STONE)
            b.fill(3327,75,j,3337,75,j,tx)
            for u in (-1,0,1):
                b.set(3332+u,74,j,'dark_oak_fence')
            b.set(3332,77,j,'stripped_dark_oak_log[axis=z]')

    def stock(z0,z1,doors,segments,through):
        axes=[z0+round(k*(z1-z0)/13) for k in range(14)]
        b.land(3324,z0-2,3340,z1+2)
        b.fill(3326,69,z0-1,3338,69,z1+1,EDGE)
        b.fill(3328,69,z0+1,3336,69,z1-1,'spruce_planks')
        b.fill(3326,70,z0,3338,74,z1,'air')
        long_roof(z0,z1)
        for k in segments:
            j=axes[k]
            b.fill(3328,70,j,3336,75,j,'spruce_planks')
            b.fill(3328,74,j,3336,74,j,tx)
        for k,(lo,hi) in enumerate(zip(axes,axes[1:])):
            mid=(lo+hi)//2
            for side in (-1,1):
                i=3332+side*5
                b.fill(i,70,lo+1,i,74,hi-1,walls if side>0 else 'spruce_planks')
                b.fill(i,70,lo+1,i,70,hi-1,STONE)
                b.fill(i,75,lo+1,i,75,hi-1,tz)
                b.fill(i+side,75,lo+1,i+side,75,hi-1,'dark_oak_slab[type=top]')
                if k in doors and (side<0 or k==through):
                    # 向西卸物，北列明间和南列院内一间可穿到东侧窄路。
                    b.fill(i,70,mid-1,i,73,mid+1,'air')
                    b.fill(i,74,mid-2,i,74,mid+2,tz)
                    for j in (mid-2,mid+2):
                        b.fill(i,70,j,i,73,j,'stripped_dark_oak_log')
                        b.fill(i+side,70,j,i+side,73,j,'spruce_planks')
                        b.set(i+side,70,j,'dark_oak_planks')
                        b.set(i+side*2,71,j,'dark_oak_button[face=wall,facing='+('east' if side>0 else 'west')+']')
                    b.fill(i+side,69,mid-1,i+side,69,mid+1,
                           'stone_brick_stairs[facing='+('west' if side>0 else 'east')+']')
                    a=3345 if side>0 else 3320
                    b.fill(i+2*side,68,mid-1,a,68,mid+1,PAVE)
                else:
                    # 高气窗下留实槛，后墙不开满扇明窗。
                    b.fill(i,73,mid-1,i,73,mid+1,'dark_oak_fence')
                    b.fill(i,72,mid-1,i,72,mid+1,tz)
                    if side<0:
                        b.fill(i,74,mid-1,i,74,mid+1,tz)
                        b.fill(i-1,74,mid-1,i-1,74,mid+1,'spruce_trapdoor[half=top]')
            # 成组入门，沿背墙设隔地货架。主通道贯通同一组，不穿隔壁。
            if k!=through:
                b.fill(3335,70,lo+1,3336,70,hi-1,'spruce_slab[type=top]')
                b.fill(3336,72,lo+1,3336,72,hi-1,'dark_oak_slab[type=top]')
                for j in (lo+1,hi-1):
                    b.fill(3336,70,j,3336,73,j,post)
                    b.set(3335,70,j,'spruce_stairs[half=top,facing=east]')
                if k not in doors:
                    b.set(3336,71,mid,'barrel[facing=west]')
                    if k%3==1:
                        b.set(3335,71,mid+1,'barrel[facing=up]')
            if k in doors:
                b.fill(3332,75,lo+1,3332,75,hi-1,tz)
                b.set(3332,74,mid+1 if k==through else mid,LAMP)
        for j in axes:
            b.fill(3325,75,j,3339,75,j,tx)
            for side in (-1,1):
                i=3332+side*5
                b.set(i,70,j,'andesite')
                b.fill(i,71,j,i,74,j,post)
                b.set(i+side,74,j,'spruce_stairs[half=top,facing='+('west' if side>0 else 'east')+']')
        # 库门外通长勒脚和檐下运物的石条。
        for a in (3325,3339):
            b.fill(a,68,z0-1,a,68,z1+1,EDGE)

    def cross(j,s):
        # 低檐横屋朝小院。两座皆留中门，原南北小径仍能穿过。
        b.land(3308,j-6,3326,j+6)
        b.fill(3309,69,j-5,3326,69,j+5,EDGE)
        b.fill(3311,69,j-3,3325,69,j+3,'spruce_planks')
        b.fill(3310,70,j-4,3326,73,j+4,'air')
        for i in (3310,3326):
            b.fill(i,70,j-4,i,74,j+4,WHITE)
            b.fill(i,70,j-4,i,70,j+4,STONE)
            b.fill(i,74,j-4,i,74,j+4,tz)
            if i==3310:
                b.fill(i,72,j-1,i,73,j+1,'spruce_fence')
        for dz in range(-5,6):
            h=5-abs(dz)
            y=75+h//2
            if y>75:
                b.fill(3310,75,j+dz,3324,y-1,j+dz,'spruce_planks')
                b.fill(3310,75,j+dz,3310,y-1,j+dz,WHITE)
            # 西山面可见，东端在纵屋檐下收口。
            b.fill(3309,y,j+dz,3324,y,j+dz,tiles if h%2 else 'deepslate_tile_slab')
            b.fill(3325,75,j+dz,3326,75,j+dz,tx)
            # 横屋脊收进大屋西坡，交线两侧取较高一坡，封住板缝。
            for i in range(3325,3329):
                if h>i-3325+2:
                    b.set(i,76,j+dz,tiles)
                    if h>=4:
                        b.set(i,77,j+dz,tiles if h==5 else 'deepslate_tile_slab')
            b.set(3309,y-1,j+dz,tz)
            b.set(3309,y,j+dz,'polished_deepslate' if h%2 else cap)
        b.fill(3309,78,j,3329,78,j,cap)
        for i in (3310,3315,3321,3326):
            b.fill(i,74,j-5,i,74,j+5,tz)
        for a in (-1,1):
            z=j+4*a
            b.fill(3310,74,z,3326,74,z,tx)
            for i in (3310,3315,3321,3326):
                b.set(i,70,z,'andesite')
                b.fill(i,71,z,i,73,z,post)
            for x in (3311,3322):
                b.fill(x,70,z,x+3,71,z,'spruce_planks')
                for i in range(x,x+4):
                    if a==s:
                        mat=GLASS if i in (x+1,x+2) else 'spruce_fence'
                        b.fill(i,72,z,i,73,z,mat)
                    else:
                        b.set(i,72,z,WHITE)
                        b.set(i,73,z,'dark_oak_fence')
            b.fill(3316,73,z,3320,73,z,tx)
            for i in (3316,3320):
                b.fill(i,70,z,i,72,z,'spruce_planks')
            b.fill(3317,69,z+a,3319,69,z+a,'andesite_stairs[facing='+('north' if a>0 else 'south')+']')
        b.fill(3318,74,j-3,3318,74,j+3,tz)
        b.set(3318,73,j,LAMP)
        # 内檐留向院一侧的光。北屋坐沿和案，南屋临后墙收物。
        if s>0:
            b.fill(3311,70,j-3,3314,70,j-1,'spruce_slab[type=top]')
            for i in (3311,3314):
                b.set(i,70,j-1,'spruce_stairs[half=top,facing=north]')
            b.fill(3311,71,j-3,3313,71,j-2,'gray_carpet')
            b.fill(3323,70,j+2,3325,70,j+2,'dark_oak_slab[type=top]')
            for i in (3323,3325):
                b.set(i,70,j+2,'dark_oak_stairs[half=top,facing=south]')
            b.set(3324,71,j+2,'birch_pressure_plate')
            b.set(3324,70,j,'spruce_stairs[facing=north]')
        else:
            b.fill(3322,70,j+2,3325,70,j+3,'spruce_slab[type=top]')
            for i in (3322,3325):
                b.set(i,70,j+2,'spruce_stairs[half=top,facing=south]')
                b.set(i,71,j+3,'barrel[facing=north]')
            b.fill(3311,70,j-2,3312,70,j+2,'spruce_slab')
            b.fill(3311,71,j+3,3314,72,j+3,'spruce_planks')
            b.fill(3311,70,j+3,3314,70,j+3,BEAM)

    stock(996,1084,(1,4,6,8,11),(3,6,7,10),6)
    stock(1100,1188,(0,4,8,11),(3,6,9),4)
    cross(1114,1)
    cross(1144,-1)
    # 样1203西侧只有一道细线。取矮墙而非第三排屋。西开一便门。
    for j in range(1119,1140):
        b.set(3310,68,j,EDGE)
        if not 1128<=j<=1132:
            b.set(3310,69,j,STONE)
            b.fill(3310,70,j,3310,72,j,WHITE)
            b.set(3310,73,j,tiles)
            b.set(3310,74,j,'deepslate_tile_slab')
        if j in (1128,1132):
            b.fill(3310,69,j,3310,72,j,post)
        if 1127<=j<=1133:
            b.set(3310,73,j,tz)
            b.set(3310,74,j,tiles)
            for i in (3309,3311):
                b.set(i,74,j,'deepslate_tile_slab')
    # 小径从明春门北原库房南巷出发，廊下与院心留空。当中可就西门绕行。
    for x in (3317,3318,3319):
        b.fill(x,68,982,x,68,1181,PAVE)
        for lo,hi in ((982,1108),(1120,1138),(1150,1181)):
            b.fill(x,69,lo,x,72,hi,'air')
    for i in (3305,3306,3307):
        b.fill(i,68,1092,i,68,1160,'andesite')
        b.fill(i,69,1092,i,72,1160,'air')
    for j in (1092,1130,1160):
        b.fill(3305,68,j-1,3325,68,j+1,PAVE)
    b.fill(3317,68,1091,3345,68,1093,PAVE)
    b.fill(3326,69,1091,3345,72,1093,'air')
    b.fill(3320,68,1039,3325,68,1041,PAVE)
    b.fill(3340,68,1039,3354,68,1041,'andesite')
    passage(b,[(891.5,525.25),(893.5,534)],1,68,PAVE)
    # 样1203、1704的南纵列西附小院，北横屋背后还有一道折回。
    # 该块西界比院墙退一间，内无可数柱缝。只收一段无盖石脚，不另立第三屋。
    # 纵巷在旧径上穿过两道踏步。过口、青砖勒脚、沟边与护墙高度推拟。
    def curb(i,j,end=False):
        b.set(i,68,j,EDGE)
        b.set(i,69,j,'stone_bricks')
        b.set(i,70,j,'polished_andesite' if end else 'andesite')
        b.set(i,71,j,'polished_diorite' if end else 'smooth_stone_slab')

    for j in range(1105,1110):
        curb(3315,j,j in (1105,1109))
    for i in (3316,3320,3321,3322,3323,3324,3325):
        curb(i,1105,i in (3316,3320,3325))
    # 与第一间门脸相交，撤去已坐进转角石的外侧把手。房中三格门洞不变。
    for i in range(3316,3326):
        for j in range(1106,1109):
            b.set(i,68,j,PAVE if i in (3317,3318,3319) else ('smooth_stone' if j==1108 else 'stone_bricks'))
            b.fill(i,69,j,i,71,j,'air')
    b.fill(3317,68,1105,3319,68,1105,'polished_diorite')
    b.fill(3317,68,1104,3319,68,1104,EDGE)
    # 北面东次间以短窗借此角的光。西次间坐沿背后的板壁仍闭。
    for i in range(3322,3326):
        b.set(i,71,1110,'stripped_dark_oak_log[axis=x]')
        b.set(i,72,1110,GLASS if i in (3323,3324) else 'spruce_fence')
        b.set(i,73,1110,'dark_oak_fence')
    # 两道短屋间院落以墙线相连。院内条石顺柱外走，横铺到西门和纵屋门阶，
    # 条石与门下抱框不改变门前行走标高。南北各一对阶头石归到明间两侧。
    for j,a in ((1119,-1),(1139,1)):
        for i in range(3311,3326):
            b.set(i,68,j-a,EDGE if 3316<=i<=3320 else 'stone_bricks')
        for i in (3316,3320):
            b.set(i,69,j,'polished_andesite')
            b.set(i,70,j,'polished_andesite_slab')
            b.set(i,69,j-a,'smooth_stone_slab')
    for j in range(1121,1138):
        b.set(3311,68,j,EDGE if j not in (1128,1132) else 'andesite')
        b.set(3325,68,j,EDGE)
    for j in range(1129,1132):
        b.fill(3309,68,j,3312,68,j,EDGE)
        b.fill(3313,68,j,3319,68,j,PAVE)
        b.set(3325,68,j,'polished_diorite')
    for j in (1128,1132):
        b.set(3310,69,j,'polished_andesite')
        for i in (3309,3311):
            b.set(i,69,j,'polished_andesite_slab')
            b.set(i,73,j,'dark_oak_stairs[half=top,facing='+('east' if i==3309 else 'west')+']')
    # 样1203两纵列东边缘之间见细线。样1704不清，不立高墙。
    # 两侧各收低石沿，横巷中段按现有脚位贯穿。没有另添一间。
    for j in range(1085,1100):
        b.set(3337,68,j,EDGE)
        if 1090<=j<=1094:
            continue
        b.set(3337,69,j,'stone_bricks')
        b.set(3337,70,j,'polished_andesite' if j in (1089,1095) else 'smooth_stone_slab')


def hanxu_lake_front(b):
    """样1704、样1203及两张道光河道图。两端挑出，中间退入。
    西边只在既有干岸收石，不填湖。贻兰庭前曲尺栏，中台栏与西阶另接。
    """
    # 两端的墙芯、皮石和台沿。水阶南北的直岸不加厚。北栏西出五格，
    # 南栏西出三格，芦汀前的南端再向里退一格，不截原水边。
    def apron(x,stop,z0,z1):
        for j in range(z0,z1+1):
            b.fill(x,63,j,stop,67,j,'cobblestone')
            b.fill(x,68,j,stop,68,j,PAVE)
            for i in range(x,stop+1):
                if i!=x and j not in (z0,z1):continue
                b.set(i,68,j,'polished_diorite')
                for h in (66,67):
                    b.set(i,h,j,('tuff','andesite','andesite','granite','andesite')[(i+j//2+h*3)%5])
    apron(3197,3201,973,989)
    apron(3199,3202,1029,1054)
    apron(3200,3202,1055,1055)
    for lo,hi in ((973,998),(1010,1028)):
        b.fill(3202,68,lo,3202,68,hi,'polished_diorite')
    b.fill(3202,68,973,3212,68,973,'polished_diorite')
    b.fill(3202,68,989,3203,68,989,'polished_diorite')
    # 沿亭西侧折回。北台临湖一面两段之间留画中断口，收为一道低石边。
    # 只接旧岸，不照游船码头照片补栈桥。宽度、格心、石色按方块取舍。
    # 两个栏头间以两级接落在干岸上。限定阶脚和南面外沿的土高，勿因新增台石而隆起。
    b.land(3196,973,3196,981,66)
    b.land(3198,1029,3198,1051,66)
    b.land(3197,1029,3197,1042,66)
    b.fill(3196,65,979,3196,66,981,'andesite')
    for i,h in ((3196,67),(3197,68)):
        b.fill(i,h,979,i,h,981,'polished_diorite_stairs[facing=east]')

    def bar(start,end,tall=False):
        i,j=start
        u,v=end
        b.line(i,69,j,u,69,v,FENCE)
        if tall:b.line(i,70,j,u,70,v,'mangrove_trapdoor[half=bottom]')

    def pins(coords,tall=False):
        for i,j in coords:
            b.set(i,69,j,RED if tall else 'polished_diorite')
            b.set(i,70,j,'mangrove_slab' if tall else 'smooth_stone_slab')

    for a,c in (((3197,973),(3212,973)),((3197,973),(3197,978)),
                ((3197,982),(3197,989)),((3197,989),(3202,989))):
        bar(a,c,True)
    bar((3202,989),(3202,998))
    bar((3202,1010),(3202,1029))
    pins([(3197,973),(3202,973),(3207,973),(3212,973),
          (3197,978),(3197,982),(3197,989),(3202,989)],True)
    pins([(3202,j) for j in (994,998,1010,1015,1020,1025)])
    # 亭西曲尺栏的缺口在两根高柱之间。阶侧石帮止在原壁，
    # 南侧贴水处不增桩石。踏步级数沿用旧拟，台面石边转进缺口。
    for j in (978,982):
        b.set(3197,67,j,'polished_andesite')
        b.set(3197,68,j,'polished_diorite')
        b.set(3197,70,j,'mangrove_stairs[facing='+('north' if j<980 else 'south')+']')
        b.fill(3198,68,j,3199,68,j,'polished_diorite')
    for j in range(979,982):
        b.set(3197,67,j,'polished_andesite')
        b.set(3198,68,j,EDGE)
        b.set(3199,68,j,'polished_diorite')
    # 会心不远阶外仍可贴着阶脚南行。南角跟随临水石帮折两次。
    for a,c in (((3202,1029),(3199,1029)),((3199,1029),(3199,1054)),
                ((3199,1054),(3200,1054)),((3200,1054),(3200,1055)),
                ((3200,1055),(3202,1055))):
        bar(a,c)
    pins([(3202,1029),(3199,1029),(3199,1034),(3199,1039),(3199,1044),
          (3199,1049),(3200,1055),(3202,1055)])
    # 瓶口的下槛及台石两端用浅色条石收边。保持东西三条并行和墙外南北通路。
    for j in (1007,1011):
        b.fill(3219,68,j,3225,68,j,'polished_diorite')
    for i in (3221,3223):
        b.fill(i,68,1008,i,68,1010,EDGE)
    b.fill(3222,68,1008,3222,68,1010,'smooth_sandstone')


def east_lakeside_court_124(b):
    """样1203、1704和卷首图。沿用西侧旧三间，补东二间、南折墙。"""
    # 两屋不齐头。东屋北间入，南间槛窗。屋脊和窗格依值舍通例推拟。
    b.land(3230,929,3238,945)
    b.fill(3230,69,929,3238,83,945,'air')
    hall(b,3234,69,937,15,7,3,1,'gable','gray','service','w',1,
         h=7,overhang=1,interior=False)
    # 通用屋顶保留，东西立面改成两间，三条柱线对穿。撤通式双面中阶。
    for x in (3229,3239):
        for z in range(934,941):
            b.blocks.pop((x,69,z),None)
    for x in (3231,3237):
        for z in range(930,945):
            b.set(x,75,z,'dark_oak_log[axis=z]')
            if z in (930,937,944):
                b.set(x,70,z,EDGE)
                b.fill(x,71,z,x,74,z,'stripped_spruce_log')
            elif x==3231 and 932<=z<=934:
                b.fill(x,70,z,x,73,z,'air')
                b.set(x,74,z,BEAM)
            else:
                b.set(x,70,z,STONE)
                b.fill(x,71,z,x,74,z,'spruce_planks')
                if z not in (931,936,938,943):
                    b.fill(x,72,z,x,73,z,BEAM if z in (933,941) else GLASS)
    # 两坡挑头各自移到中柱，撤通式三间的两组中挑头与横梁。
    for x in (3230,3238):
        knee=b.get(x,74,934)
        blocks=[b.get(x,75,j) for j in (933,934,935)]
        for j in (934,940):
            b.fill(x,74,j-1,x,75,j+1,'air')
        b.set(x,74,937,knee)
        for j,m in enumerate(blocks,936):
            b.set(x,75,j,m)
    for j in (934,940):
        b.fill(3232,75,j,3236,75,j,'air')
    b.fill(3231,75,937,3237,75,937,'dark_oak_log[axis=x]')
    for j in (933,941):
        b.fill(3232,75,j,3236,75,j,'stripped_spruce_log[axis=x]')
        b.set(3234,74,j,LAMP)
    b.fill(3233,70,943,3235,70,943,'spruce_slab')
    b.fill(3227,68,932,3229,68,934,PAVE)
    b.fill(3227,69,932,3229,73,934,'air')
    b.fill(3229,69,932,3229,69,934,'stone_brick_stairs[facing=east]')

    # 一线落一道单墙。贴既有东南角柱下台明，不换台石；转东至短屋南梢。
    # 顺斜行旧路留口，止于原路两肩。木过梁与一道小披檐为推拟，不加楼。
    for x,z in ([(3210,j) for j in range(934,944)]+[(i,943) for i in range(3211,3230)]):
        if not 3223<=x<=3228:
            if z!=934:
                b.fill(x,68,z,x,70,z,STONE)
            b.fill(x,71,z,x,73,z,WHITE)
            b.set(x,74,z,'polished_deepslate')
            b.set(x,75,z,'deepslate_tile_slab')
        if x in (3222,3229):
            b.set(x,69,z,EDGE)
            b.fill(x,70,z,x,73,z,'stripped_dark_oak_log')
    for x in range(3222,3230):
        b.set(x,74,943,'dark_oak_log[axis=x]')
        b.set(x,75,943,'deepslate_tiles')
        for j in (942,944):
            b.set(x,75,j,'deepslate_tile_slab')
    b.fill(3230,70,943,3230,74,943,WHITE)
    b.set(3230,75,943,'polished_deepslate')


def fanghu_inlet_127(b):
    """方壶胜境北引河东头。样1196、样1203和卷首图的南开直汊。
    横屋、纵屋及园墙均沿用。屋后补到分园墙的单线，东面不添门桥。
    """
    # 北排末柱在 X3361，分园墙实心段从 X3412 起。两端都借既有台脚。
    # 素墙和压瓦随三排横房之间原墙，不给线图增画门洞。
    for x in range(3362,3412):
        if x not in (3362,3411):
            b.set(x,68,214,'andesite')
            b.set(x,69,214,STONE)
        b.fill(x,70,214,x,72,214,WHITE)
        b.set(x,73,214,'deepslate_tiles')
        b.set(x,74,214,'deepslate_tile_slab')

    # 北端方收，水面向南敞开。汊西随原岬端退两格，不把旧水填成码头。
    # 只标水面，由地势工序做河床。两侧收石不伸水底，不搭跨水覆屋。
    b.water(3308,269,3335,311)
    b.water(3307,312,3335,316)
    b.water(3306,317,3335,324)

    def margin(x,z,h,face,corner=False):
        # 总装在 Y68 不执行留气，低岸仅在未铺半砖的干格指定石面标高。
        if h==68:
            b.land(x,z,x,z,67)
        b.fill(x,64,z,x,66,z,'andesite' if face else 'tuff')
        if face:
            b.set(x,65,z,('tuff','stone','andesite','mossy_cobblestone')[(x//3+z//4)%4])
        if h>=69:
            b.fill(x,67,z,x,h-2,z,STONE if face else 'andesite')
        b.set(x,h-1,z,'polished_diorite' if corner else EDGE if face else PAVE)
        b.fill(x,h,z,x,83,z,'air')

    for x in range(3306,3338):
        margin(x,267,69,False)
        margin(x,268,69,True,x in (3307,3336))
    for z in range(269,325):
        # 西侧岩肩略高。两口近水处各收低一级，半步留在岸上。
        west=3307 if z<312 else 3306 if z<317 else 3305
        for d in (0,1):
            i=west-d
            y=70 if 279<=z<=288 else 69 if z<301 else 68
            margin(i,z,y,d==0,z==324)
            if z in (278,289,301):
                b.set(i,y,z,'smooth_stone_slab')
            h=69 if z<276 else 68
            margin(3336+d,z,h,d==0,z==324)
            if z==276:
                b.set(3336+d,h,z,'smooth_stone_slab')

    # 折角内添转石，双行不挤向水面。
    margin(3305,310,68,False)
    margin(3305,311,68,False)
    margin(3304,315,68,False)
    margin(3304,316,68,False)

    # 两道短接步都在东岸，分别对着既有纵屋两户。路宽及石色推拟。
    for z in (271,272,273):
        for x in range(3338,3344):
            b.fill(x,66,z,x,67,z,'dirt')
            b.set(x,68,z,'andesite' if z==272 else 'grass_block')
            b.fill(x,69,z,x,72,z,'air')
    for z in (295,296,297):
        for x in range(3338,3345):
            if x<3342:
                b.land(x,z,x,z,67)
            b.set(x,66,z,'dirt')
            b.set(x,67,z,'andesite')
            b.fill(x,68,z,x,72,z,'air')
            if x==3342:
                b.set(x,68,z,'andesite_slab')
            elif x>3342:
                b.set(x,68,z,'andesite' if z==296 else 'grass_block')


def northeast_cut_124(b):
    """五孔闸西北。直水汊北开，贴东坡入，南端收石。南隔小冈另有横三间。"""
    # 只续北口以南的水。原东岸斜长，西唇后起，绝不为齐头填掉原水。
    # 水底交回地势工序，岸脚按原土岸收束。不下排桩、坞顶或拦水梁。
    b.water(3332,683,3349,758)
    def bank(x,z,edge):
        b.fill(x,64,z,x,67,z,'andesite' if edge else 'tuff')
        if edge:
            b.set(x,65,z,('tuff','andesite','cobblestone','andesite')[(x+z//3)%4])
            b.set(x,67,z,STONE)
        b.set(x,68,z,EDGE if edge else PAVE)
        b.fill(x,69,z,x,82,z,'air')
    for x,start in ((3330,700),(3331,699),(3350,682),(3351,682)):
        for z in range(start,761):
            bank(x,z,x in (3331,3350))
    for x in range(3332,3350):
        bank(x,759,True)
        bank(x,760,False)
    # 只做岸头两处收石，岸内松土留作坡面。
    for x,z in ((3331,699),(3350,682),(3331,759),(3350,759)):
        b.set(x,68,z,'polished_diorite')

    # 末端两皮岸石顺接墙西既有路肩，西唇仍为尽头。
    b.fill(3352,68,759,3355,68,760,'andesite')
    b.fill(3352,69,759,3355,74,760,'air')

    # 样1203横分三间。南临五孔闸上游，背北面冈，西端不接水汊。
    b.fill(3328,68,812,3348,69,822,'andesite')
    b.fill(3328,70,812,3348,70,822,STONE)
    b.fill(3328,71,812,3348,85,822,'air')
    hall(b,3338,71,817,19,9,3,1,'gable','gray','service','s',1,
         h=7,overhang=1,interior=False)
    for x in range(3335,3342):
        b.blocks.pop((x,71,811),None)
    for i in range(3335,3342):
        if b.get(i,72,813)=='air':
            b.set(i,72,813,STONE)
            b.fill(i,73,813,i,75,813,GLASS if i!=3338 else BEAM)
    b.fill(3330,77,818,3346,77,818,'spruce_log[axis=x]')
    b.set(3338,76,818,LAMP)
    for i in (3330,3346):
        b.fill(i,72,815,i,72,819,'spruce_slab')
    # 只接到既有岸路西肩，留南临水处土坡。路上、北冈和东墙都不改。
    for x in range(3334,3356):
        h=70 if x<=3349 else 69 if x<=3352 else 68
        for z in range(824,827):
            b.fill(x,68,z,x,h,z,'andesite')
            b.set(x,h,z,PAVE if z==825 else 'andesite')
            b.fill(x,h+1,z,x,80,z,'air')
            if x in (3350,3353):
                b.set(x,h+1,z,'stone_brick_stairs[facing=west]')
    b.fill(3334,68,823,3342,70,823,STONE)
    b.fill(3334,71,823,3342,76,823,'air')
    b.fill(3336,71,823,3340,71,823,'stone_brick_stairs[facing=north]')


def hanxu_bank_returns139(b):
    """涵虚朗鉴北口两岸、会心不远栏南石折与山后附院。仅在原陆侧收口。"""
    # 绢画的朱栏停在第一折，小卷之前另有一道无栏的浅色压沿。
    # 栏头往西收一，贴台留一格走口。窗前仍从原小卷南阶登临。
    b.set(3200,69,1055,'mangrove_fence')
    b.set(3200,70,1055,'air')
    b.set(3201,69,1055,'polished_diorite')
    b.set(3201,70,1055,'smooth_stone_slab')
    b.fill(3202,69,1055,3202,70,1055,'air')
    for z in range(1056,1059):
        for x in range(3201,3208):
            edge=x==3201 or z==1058
            b.set(x,68,z,'polished_diorite' if edge else PAVE)
            if edge:
                b.set(x,67,z,'granite' if x in (3201,3204,3205) else 'andesite')
                b.set(x,66,z,'tuff' if (x+z)%3 else 'andesite')
    # 压沿内仅一条草皮被新铺地完整覆盖，收作实土。
    b.fill(3202,67,1057,3206,67,1057,'dirt')
    # 小卷西南卧石，绕开三格正踏跺。两桥头西瘦东散，形色据画推拟。
    # 各项为 x、z、最低石层、从下到上的石料。桥身排桩和水中孔口均留原样。
    stones={'a':'andesite','t':'tuff','s':'stone','m':'mossy_cobblestone',
            'c':'cobblestone','h':'andesite_slab','r':'stone_stairs[facing=east]',
            'l':'andesite_stairs[facing=west]'}
    for x,z,lo,stack in (
        (3204,1059,66,'ta'),(3205,1059,67,'am'),(3206,1059,67,'tah'),
        (3205,1060,67,'sh'),(3206,1060,67,'ta'),(3208,1059,68,'ah'),
        (3054,801,68,'m'),(3055,801,67,'ath'),(3056,801,67,'sal'),
        (3056,800,67,'tatr'),(3057,799,68,'al'),(3057,800,67,'tah'),
        (3057,801,67,'tsh'),(3058,801,67,'am'),(3058,802,67,'ch'),
        (3059,802,67,'ta'),(3059,803,67,'m'),
        (3102,830,67,'t'),(3102,831,67,'ca'),(3103,831,67,'am'),
        (3103,832,67,'st'),(3104,832,67,'tah'),(3105,832,67,'ta'),
        (3106,832,68,'sr'),(3107,832,68,'tal'),(3107,833,68,'as'),
        (3108,833,68,'th')):
        for y,k in enumerate(stack,lo):
            b.set(x,y,z,stones[k])
    # 样1203的附院单墙已到两横屋，连檐下的半砖空缝及两纵屋墙端。
    # 只收压瓦和檐下木枋，不加墙线，不改西门、北口和横巷。
    for z in (1119,1139):
        b.set(3310,74,z,'deepslate_tiles')
    for z in (1085,1099):
        b.set(3337,74,z,'polished_deepslate')
        b.set(3337,75,z,'dark_oak_log[axis=z]')
    b.set(3326,74,1105,'stripped_spruce_log')
    b.set(3326,75,1105,'dark_oak_log[axis=x]')


def hanxu(b):
    # 东北口过桥，明春门外内河边库房。方壶胜境和松风阁仍归北岸。
    hanxu_channel_span(b,True)
    passage(b,[(840.5,495),(845,492),(852,497),(859,506),(866,513),
               (870,522),(873,535),(874,550),(871,566),(870,580),
               (875,591),(874,601)],2)
    storehouses(b)
    # 北端贻兰庭、南端会心不远。西侧临水台与东墙月亮门相对。
    villa(b,865,518.5,23,13,'w','xie',3,'garden',base=2,height=8)
    east_lakeside_court_124(b)
    northeast_cut_124(b)
    fanghu_inlet_127(b)
    yilan(b)
    villa(b,866.5,549,21,13,'w','juan',3,'study',base=2,height=8)
    b.fill(3209,71,1034,3211,74,1034,'air')
    b.fill(3209,75,1034,3211,75,1034,BEAM)
    b.fill(3208,69,1032,3212,69,1032,'stone_brick_stairs[facing=south]')
    tablet(b,3204,77,1044,'會心不遠','west')
    x,z=P(865,539)
    pier(b,x+5,z,7,32,68,'cobblestone',63)
    b.fill(x-2,68,z-32,x+12,68,z+32,PAVE)
    b.fill(3216,68,987,3223,68,1031,PAVE)
    passage(b,[(868,539),(875,539),(875,534)],1,68,PAVE)
    hanxu_vase_wall(b)
    hanxu_east_room(b)
    hanxu_south_porch(b)
    hanxu_lake_front(b)
    # 贻兰庭南台西侧，原石阶上层覆土形成两格断坎。清到两侧边石为止。
    b.water(3193,999,3200,1009)
    quay(b,864.5,539,'w',4,68,9)
    # 中段沿用旧模已有水阶，收每级前一列为半步。两帮、下水线、九格净宽不动。
    for i,h in ((3195,66),(3198,67),(3201,68)):
        b.fill(i,h,1000,i,h,1008,'polished_diorite_stairs[facing=east]')
    tree(b,871,537,18,'elm')
    tree(b,870.75,544,14,'apricot')
    tree(b,868,555,20,'willow')
    hanxu_shoals(b)
    # 土山腰亭，后面是库房，不侵入东墙。
    bank(b,883,559,21,45,10)
    bank(b,882,579,25,31,14)
    hanxu_hillside(b)
    hanxu_rear_ranges(b)
    rear_gates_129(b)
    # 原始湖台和水阶外位置不变。殿轴北收七格，北廊转入小殿前檐。
    x,z=P(869.5,596)
    leifeng(b,x,z-7)
    a,c=P(866.75,586.25)
    huiruchun(b,a,c)
    hanxu_gallery(b,a,c)
    # 第九版阶下两列草土，且 y<=68 的挖空会被合成忽略。水口向岸内接入原阶，
    # 原石基顶标高控制踏面，西侧三列临水，全宽仍七格，两侧岸线与水阶长度不变。
    b.water(x-22,z-3,x-14,z+3)
    quay(b,866.5,596,'w',3)
    # 不动水面、阶宽或石帮。三级各在朝湖的一排收半步，南侧接岸。
    for u,y in ((3205,66),(3207,67),(3209,68)):
        b.fill(u,y,z-2,u,y,z+2,'polished_diorite_stairs[facing=east]')
    b.land(3201,z+6,3208,z+6,67)
    b.land(3202,z+7,3208,z+7,67)
    b.fill(3209,68,z+6,3209,68,z+7,'stone_brick_stairs[facing=east]')
    mark(b,'涵虚朗鉴',x-6,70,z)
    hanxu_channel_span(b,False)
    hanxu_bank_returns139(b)


def guanlan_west(b,x,z):
    """咸丰五年样042-11-2。山面在周廊内，两山廊柱均对齐前后金柱缝。"""
    for side in (-1,1):
        a=x+24*side
        for j in (-22,22):
            b.fill(a,72,z+j,a,79,z+j,RED)
            b.set(a,72,z+j,'polished_diorite')
            b.fill(a,79,z+j,x+20*side,79,z+j,JADE)
            b.set(a,78,z+j,'stripped_dark_oak_log')
        # 周廊侧枋按三卷分跨，角间较短，内侧仍留满三格。
        for k,j in zip((-26,-22,-15,-7,0,7,14,22),(-22,-15,-7,0,7,14,22,26)):
            b.fill(a,79,z+k+1,a,79,z+j-1,'dark_oak_log[axis=z]')
            for i in (k+1,j-1):
                b.set(a,78,z+i,'dark_prismarine_slab[type=top]')
            b.set(a,79,z+k,'oxidized_cut_copper')
        b.set(a,79,z+26,'oxidized_cut_copper')
    # 样042-11-2，后进深前半西梢的方窗伸入周廊。窗格退在枋下，
    # 小挑出只在头顶，不占廊内两条走线。窗框与下槛高度取意。
    a,c=x-20,z-11
    b.fill(a,72,c-2,a,78,c+2,BEAM)
    b.fill(a,73,c-1,a,75,c+1,'air')
    b.fill(a,72,c-1,a,72,c+1,'stripped_dark_oak_log[axis=z]')
    b.fill(a-1,73,c-1,a-1,75,c+1,GLASS)
    b.fill(a-1,76,c-1,a-1,76,c+1,'stripped_dark_oak_log[axis=z]')
    b.fill(a-1,72,c-2,a-1,72,c+2,'dark_oak_stairs[facing=east,half=top]')
    b.fill(a-1,77,c-2,a-1,77,c+2,'stripped_dark_oak_log[axis=z]')
    b.fill(a-2,77,c-2,a-2,77,c+2,'dark_oak_slab')
    for d in (-2,2):
        b.fill(a-1,73,c+d,a,76,c+d,'stripped_dark_oak_log')
        b.set(a-1,75,c+d,'cut_copper')
        b.set(a-2,76,c+d,'dark_oak_stairs[half=top,facing=east]')
        b.set(a,73,c+d,'chiseled_sandstone')
    # 图73西梢方窗外框探入周廊近半跨。两侧桶壁与顶板随之出挑，
    # 玻璃退一格，深色收边齐外口，侧口高出走道两格，窗前不落支柱。
    for d in (-2,2):
        b.set(a-2,75,c+d,'stripped_dark_oak_log[axis=x]')
        b.set(a-2,74,c+d,'dark_oak_stairs[facing=east,half=top]')
        b.set(a-1,73,c+d,'stripped_dark_oak_log[axis=x]')
    b.fill(a-2,76,c-1,a-2,76,c+1,'stripped_dark_oak_log[axis=z]')
    b.fill(a-2,75,c-1,a-2,75,c+1,'dark_oak_trapdoor[half=top]')
    # 样042-11-2 这一跨仅一方窗，收住窗桶两旁通用山墙的窄格。
    # 方窗框、心分层表示。内口下部留通视，心格分法和木色为推拟。
    for side in (-1,1):
        b.fill(a,72,c+3*side,a,78,c+3*side,'dark_oak_planks')
        b.set(a,72,c+3*side,'stripped_dark_oak_log[axis=z]')
        b.set(a,77,c+3*side,'stripped_dark_oak_log[axis=z]')
        b.fill(a,73,c+side,a,74,c+side,
               'dark_oak_trapdoor[open=true,facing='+('north' if side>0 else 'south')+']')
    b.fill(a,75,c-1,a,75,c+1,'dark_oak_fence')
    b.set(a,74,c,'dark_oak_trapdoor[half=top]')
    # 两角均有四尺余的净空。沿外檐跨过角柱，台明向外再出一格接转角。
    for side in (-1,1):
        # 两阶外的台明按同一外框转至东侧，东山夹道保留。
        b.fill(x+26,70,z,x+26,70,z+side*28,STONE)
        b.fill(x+26,71,z,x+26,71,z+side*28,EDGE)
        b.fill(x+5,70,z+side*28,x+25,70,z+side*28,STONE)
        b.fill(x+5,71,z+side*28,x+25,71,z+side*28,EDGE)
        for j in range(5,28):
            b.fill(x-26,70,z+side*j,x-26,71,z+side*j,STONE)
            b.set(x-26,71,z+side*j,EDGE)
        for j in (22,26):
            b.set(x-26,70,z+side*j,'polished_diorite')
            b.set(x-26,71,z+side*j,'polished_diorite')
        b.fill(x-25,70,z+side*28,x-5,70,z+side*28,STONE)
        b.fill(x-26,71,z+side*28,x-5,71,z+side*28,EDGE)
        b.set(x-26,70,z+side*28,'polished_diorite')
        # 一列石带沿正面台口回折，与木地面齐平。
        b.fill(x-24,71,z+side*25,x-21,71,z+side*25,'polished_andesite')
        b.fill(x-23,71,z+side*22,x-23,71,z+side*25,'polished_andesite')
        b.fill(x-24,79,z+side*26,x-20,79,z+side*26,'dark_oak_log[axis=x]')
        b.set(x-24,79,z+side*26,'oxidized_cut_copper')
        b.set(x-23,78,z+side*26,'warped_stairs[facing=west,half=top]')
        b.set(x-24,78,z+side*26,'stripped_dark_oak_log')
        # 踏勘图四角的小间皆由周廊转入山廊，廊内无墙。
        # 按两侧短跨各约六尺收头。向内一列与柱础平，在外边留原台口。
        for s in (-1,1):
            a,c=x+s*24,z+side*26
            for k in (1,2,3):
                b.set(a-s*k,71,c-side,PAVE)
                b.set(a-s,71,c-side*k,PAVE)
            b.fill(a-s,79,c,a-s,79,c-side*3,'stripped_dark_oak_log[axis=z]')
            b.fill(a,79,c-side,a-s*3,79,c-side,'stripped_dark_oak_log[axis=x]')
            b.set(a-s,78,c-side,'warped_planks')
            b.set(a-s*2,78,c-side,'dark_oak_stairs[facing='+('east' if s>0 else 'west')+',half=top]')
            b.set(a-s,78,c-side*2,'dark_oak_stairs[facing='+('south' if side>0 else 'north')+',half=top]')
            b.set(a,79,c-side*4,JADE)
            b.fill(a,80,c-side*4,a-s*4,80,c-side*4,'dark_oak_log[axis=x]')
            b.set(a,71,c,'polished_diorite')
        # 两正阶上端回到同一台边，不封明间和直角小跨。
        for k in (-4,4):
            b.set(x+k,71,z+side*27,'polished_diorite')
    # 三卷外廊已有独立檐柱。台下让出一线临水石路，北南两端各自落地。
    for j in range(-21,22):
        c=z+j
        span=3 if abs(j)<=20 else 2
        for k in range(span):
            p=x-27-k
            b.set(p,69,c,PAVE if k==1 and abs(j)<21 else EDGE)
        if abs(j)==21:
            b.fill(x-28,69,c,x-27,69,c,
                   'stone_brick_stairs[facing='+('north' if j>0 else 'south')+']')
        if 5<=abs(j)<=20:
            if abs(j) in (7,15,20):
                b.set(x-26,70,c,'polished_diorite')
    # 咸丰五年查准底，台明高三尺，下出三尺五分。西面两端原露三格，
    # 石路内沿收到角柱，台角以外仍接旧地，使角柱外台沿下仍露两格，外沿保留原阶。
    for sign in (-1,1):
        b.fill(x-27,69,z+sign*21,x-27,69,z+sign*25,EDGE)
        b.set(x-27,69,z+sign*26,'stone_brick_stairs[facing='+('north' if sign>0 else 'south')+']')
    # 最下段七格宽，保留旧水口，台边用两侧垂带收边，避开中间一柱。
    b.fill(x-26,70,z-3,x-26,70,z+3,'stone_brick_stairs[facing=east]')
    for s in (-1,1):
        b.set(x-26,70,z+4*s,'polished_diorite')
        b.set(x-26,71,z+4*s,'polished_diorite_slab')


def jiexiu_saddle(b):
    """样1196、1203均见西楼以东山带中断。按西侧楼位压低两丘之间旧脊。"""
    # 只在原手作坡的土石内收口，不改变台脚或挡住山外原有小径。
    for x in range(3274,3311):
        center=1468+round(3*sin((x-3274)/8))
        for z in range(center-42,center+39):
            t=z-center
            full=40 if t<0 else 37
            f=min(1,max(0,(abs(t)-9)/(full-9)))
            f=f*f*(3-2*f)
            if f>=1:
                continue
            top=next((y for y in range(85,68,-1) if b.get(x,y,z) in
                      ('grass_block','andesite','cobblestone','mossy_cobblestone','stone','tuff')),None)
            if top is None or top<70:
                continue
            h=69+round((top-69)*f)
            if h>=top:
                continue
            b.fill(x,h+1,z,x,top+int(b.get(x,top+1,z)=='fern'),z,'air')
            b.set(x,h,z,'grass_block')
            if abs(t)>12 and (3*x+13*z)%41==0:
                b.set(x,h+1,z,'fern')


def jiexiu_lofts(b):
    """早画有挑台、隔水层檐。晚图不载层数和屋面，保留两栋既定的楼梯与楼身。"""
    x,z=3214,1414
    # 北楼明间向西挑出。梁尾入楼，前后踏步都留空，不在水中立柱。
    for j in (-5,-2,2,5):
        b.fill(x-8,77,z+j,x-3,77,z+j,'spruce_log[axis=x]')
        b.fill(x-7,76,z+j,x-5,76,z+j,'dark_oak_log[axis=x]')
    for j in range(-5,6):
        b.fill(x-8,78,z+j,x-6,78,z+j,'spruce_planks')
        b.set(x-8,79,z+j,'mangrove_fence')
        if abs(j)==5:
            b.fill(x-7,79,z+j,x-6,79,z+j,'mangrove_fence')
        else:
            b.set(x-6,79,z+j,'air')
        if abs(j) in (2,5):
            b.set(x-8,79,z+j,RED)
            b.set(x-8,80,z+j,'dark_oak_slab')
    # 西面上下层次间开出上亮、槛框。明间留中间五格，台上仍可转身眺望。
    for floor in (71,79):
        for side in (-1,1):
            for j in range(5,11):
                c=z+j*side
                b.set(x-3,floor+1,c,BEAM)
                b.fill(x-3,floor+2,c,x-3,floor+4,c,
                       'spruce_fence' if j in (5,8,10) else GLASS)
                b.set(x-3,floor+5,c,'mangrove_trapdoor[half=top]')
            c=z+side*3
            b.fill(x-3,floor,c,x-3,floor+1,c,'spruce_planks')
            b.fill(x-3,floor+2,c,x-3,floor+4,c,'dark_oak_fence')
    # 短楼原有两层。用小方攒尖压在下檐之上，和北楼横脊分开。
    x,z=3220,1496
    b.fill(x-8,83,z-11,x+8,90,z+11,'air')
    for side in (-1,1):
        b.fill(x-6,82,z+4*side,x+6,82,z+4*side,'dark_oak_log[axis=x]')
        b.fill(x+4*side,82,z-9,x+4*side,82,z+9,'dark_oak_log[axis=z]')
    for i in range(-8,9):
        for j in range(-11,12):
            a,c=x+i,z+j
            di,dj=8-abs(i),11-abs(j)
            k=min(di,dj)
            rise=min(5,k)+max(0,3-di-dj)
            y=83+rise//2
            if y>83:
                b.fill(a,83,c,a,y-1,c,'deepslate_tiles')
            b.set(a,y,c,'deepslate_tiles' if rise%2 else 'deepslate_tile_slab')
    for i in range(-7,8):
        for j in range(-7,8):
            a,c=x+i,z+j
            k=7-max(abs(i),abs(j))
            hip=abs(i)==abs(j)
            rise=(0,1,2,3,5,7,9,11)[k]+max(0,3+abs(i)+abs(j)-14)
            y=88+rise//2
            if y>88:
                b.fill(a,88,c,a,y-1,c,'deepslate_tiles')
            if hip:
                b.set(a,y,c,'polished_deepslate')
            else:
                b.set(a,y,c,'deepslate_tiles' if rise%2 else 'deepslate_tile_slab')


def jiexiu_walk(b):
    """两山出廊。两次折向顺着样1203楼位，柱距随转角均分。"""
    for side,u,v,end in ((-1,3212,1431,1425),(1,3218,1473,1487)):
        start=1456+side*11
        w=3238
        # 端口皆双列。转角按整块搭接，上层不沿旧廊顶凿洞。
        core=set()
        posts=set()
        roof={}
        def run(a,p,q,along_x):
            def xy(i,j):return (i,a+j) if along_x else (a+j,i)
            n=max(1,round((q-p+2)/6))
            for i in range(p-1,q+2):
                for j in range(-2,4):
                    k=xy(i,j)
                    roof[k]=max(roof.get(k,-1),min(j+2,3-j))
                if p<=i<=q:
                    core.update((xy(i,0),xy(i,1)))
            for r in range(n+1):
                i=p-1+round(r*(q-p+2)/n)
                posts.update((xy(i,-1),xy(i,2)))
        run(v,u,w+1,True)
        run(w,*sorted((v if side<0 else v+1,start+side)),False)
        run(u,*sorted((v+1 if side<0 else v,end-side)),False)
        border={(x+i,z+j)for x,z in core for i in (-1,0,1)for j in (-1,0,1)}-core
        for x,z in sorted(core):
            b.set(x,69,z,'spruce_planks')
            b.fill(x,70,z,x,73,z,'air')
            b.set(x,74,z,'spruce_slab[type=top]')
        for x,z in sorted(border):
            if z==start and x in (w,w+1) or z==end and x in (u,u+1):
                continue
            b.set(x,69,z,EDGE)
            b.set(x,74,z,BEAM)
            if (x,z) in posts:
                b.set(x,70,z,'polished_diorite')
                b.fill(x,71,z,x,73,z,'stripped_spruce_log')
                b.set(x,74,z,JADE)
        for (x,z),h in sorted(roof.items()):
            if h==2:
                b.set(x,75,z,'deepslate_tiles')
            b.set(x,75+h//2,z,'deepslate_tiles' if h==1 else 'deepslate_tile_slab')
            if h==0 and (x,z) not in core and (x,z) not in border:
                b.set(x,74,z,'dark_prismarine_slab[type=top]')
        # 两山门和楼端穿山墙。北楼地坪比游廊高一格，梯道在门东，门槛不移。
        b.fill(w,70,start,w+1,73,start,'air')
        b.fill(w-1,74,start,w+2,74,start,BEAM)
        b.fill(u,71 if side<0 else 70,end,u+1,73,end,'air')
        b.fill(u-1,74,end,u+2,74,end,BEAM)
        if side<0:
            b.fill(u,70,end-1,u+1,70,end-1,'stone_brick_stairs[facing=north]')
    # 图94西墙可见漏窗。侧墙放在两根折廊端柱之间，为前檐和匾留出空当。
    a,c=3228,1456
    b.fill(a,69,1433,a,74,1472,WHITE)
    b.fill(a,69,1433,a,69,1472,STONE)
    b.fill(a,75,1434,a,75,1471,'deepslate_tiles')
    for dx in (-1,1):
        b.fill(a+dx,75,1435,a+dx,75,1470,'deepslate_tile_slab')
    for j in (-17,-9,7,13):
        # 两种漏窗分方、削角。低槛和上边收石，墙内压细棂。
        for k in range(-2,3):
            t=c+j+k
            b.set(a,70,t,PAVE)
            b.set(a,74,t,PAVE)
            for y in range(71,74):
                if abs(k)==2 and (j in (-17,13) or y!=72):
                    b.set(a,y,t,PAVE)
                else:
                    b.set(a,y,t,'spruce_fence' if k or y!=72 else 'air')
    for h,span in enumerate((1,2,3,3,2,1)):
        b.fill(a,69+h,c-span-1,a,69+h,c+span+1,PAVE)
        b.fill(a,69+h,c-span,a,69+h,c+span,'air')
    b.fill(3221,68,1455,3232,68,1457,EDGE)
    b.fill(3232,68,1454,3232,68,1458,EDGE)
    jiexiu_lofts(b)
    tablet(b,3235,75,1456,'接秀山房','west')



def jiexiu_landing(b):
    """接秀山房西岸。保留原台口、水线、中央漏墙门位。"""
    z=1456
    _,landing=P(866.5,653)
    # 踏面原标高不变，每两格一踏。沿中轴石路的缝线收至门边。
    for a,h in ((3205,66),(3207,67),(3209,68)):
        b.fill(a,h,landing-4,a,h,landing+4,'stone_brick_stairs[facing=east]')
    for a in range(3210,3233):
        center=z+max(0,landing-z-max(0,(a-3211)//2))
        if a in (3228,3232):
            continue
        for j in range(-2,3):
            if a>=3224 and abs(j)==2:
                continue
            joint=(a+2*(j%2))%5==0
            b.set(a,68,center+j,'andesite' if joint else EDGE if abs(j)==2 else PAVE)
    b.fill(3233,69,z-2,3233,69,z+2,'stone_brick_stairs[facing=east]')
    # 门圈白墙外压二道石边，向院内收窄。保留门洞六层原净口。
    for s in (-1,1):
        for k,w in enumerate((1,2,3,3,2,1)):
            for j in (-1,1):
                b.set(3228+s,69+k,z+j*(w+1),'polished_diorite' if k in (0,5) else EDGE)
        b.fill(3228+s,74,z-1,3228+s,74,z+1,'smooth_stone_slab[type=top]')
    # 两次间依旧画取敞面与长槛，透过白墙上的漏窗借景。
    # 正屋的具体槛扇无单体图，未套用南面观澜堂的尺寸。
    for j in (-9,7):
        for k in range(-2,3):
            t=z+j+k
            b.set(3237,70,t,'stripped_spruce_log[axis=z]')
            b.fill(3237,71,t,3237,72,t,'air' if abs(k)<2 else 'stripped_spruce_log')
            b.set(3237,73,t,'dark_oak_fence' if abs(k)<2 else BEAM)
            b.set(3236,73,t,'spruce_slab[type=top]')


def guanlan_sashes(b,x,z):
    """样042-11-2。两面明间四扇隔扇，余用双间框支摘窗。"""
    def lights(i,j,di,dj,span,side,raised):
        # 朝廊一层，柱内一层。开启的下扇摘下，上扇平挑。
        for k in range(1,span):
            a,c=x+i+k*di,z+j+k*dj
            u,v=a+side*dj,c+side*di
            e=min(k,span-k)
            b.fill(a,72,c,a,78,c,BEAM)
            b.set(a,72,c,'dark_oak_log[axis='+('x' if di else 'z')+']')
            if raised and e>=2:
                b.fill(a,73,c,a,76,c,'air')
                b.set(a,77,c,'dark_oak_fence')
                b.set(u,76,v,'dark_oak_trapdoor[half=top]')
                b.set(u,77,v,'dark_oak_slab[type=top]' if e==2 else 'spruce_trapdoor[half=top]')
            else:
                if e>1:
                    b.fill(a,74,c,a,77,c,GLASS)
                    b.set(a,76,c,'dark_oak_fence')
                b.set(u,73,v,'dark_oak_slab[type=top]')
                b.fill(u,74,v,u,77,v,'dark_oak_fence' if e==1 or k*2==span else GLASS)
                b.set(u,76,v,'spruce_trapdoor[half=top]')
                if e==1:
                    b.set(u,76,v,BEAM)
                    b.set(a,74,c,'stripped_dark_oak_log')
    for s in (-1,1):
        j=s*22
        for i in (-20,-12,4,12):
            lights(i,j,1,0,8,s,i in (-12,4))
        # 中间三格直通。左右各保留外扇一片，内扇折向廊下。
        for k in (-1,1):
            for i,v in ((3,0),(2,0),(2,s)):
                a,c=x+k*i,z+j+v
                b.fill(a,72,c,a,77,c,BEAM)
                b.set(a,73,c,'stripped_spruce_log')
                b.set(a,74,c,'cut_copper' if v else 'dark_oak_log[axis=x]')
                b.fill(a,75,c,a,77,c,'dark_oak_fence' if i==2 else GLASS)
        b.fill(x-3,78,z+j,x+3,78,z+j,BEAM)
        for p,q in ((-22,-15),(-15,-7),(-7,0),(0,7),(7,14),(14,22)):
            if s<0 and p==-15:
                continue  # 保留西后梢方窗
            lights(s*20,p,0,1,q-p,s,(s<0 and p in (-7,0,7,14))or(s>0 and p in (0,14)))
    # 样042-11-2表四与图73，后金柱西梢北窗东端的双线约占柱距三分之一。
    # 北廊仍见两扇窗，室内东端有背板。封板高度和立边木色为推拟。
    a=z-22
    for i in range(-19,-12):
        u=x+i
        b.set(u,73,a,'stripped_dark_oak_log[axis=x]')
        if i>=-15:
            b.fill(u,74,a,u,77,a,'stripped_spruce_log' if i in (-15,-13) else BEAM)
            b.set(u,77,a,'dark_oak_log[axis=x]')
        elif i==-19:
            b.fill(u,74,a,u,77,a,'stripped_spruce_log')
        else:
            b.set(u,76,a,'spruce_trapdoor[half=top]')
    # 西梢方窗及北窗东端为另外两处。东梢佛堂山面保留支摘窗外层。
    b.fill(x-20,73,z-21,x-20,75,z-16,BEAM)
    # 042-11-2 图73下署南。东壁双线从北端案旁一直过中柱约三分之一跨。
    # 与续表所列前后相反，内衬板从图，余段让出窗心，不动廊侧窗、柱及两端槛。
    b.fill(x+20,73,z-21,x+20,77,z-16,BEAM)
    b.fill(x+20,73,z-14,x+20,77,z-12,BEAM)


def guanlan_inner(b,x,z):
    """042-11-2 表四。以柱轴为界，前卷西梢两床相向，西缝隔断。"""
    # 罩高一丈二尺六寸，约八格。明间与两次间三座天罩。
    for center in (-8,0,8):
        for i in range(-3,4):
            a,c=x+center+i,z+7
            b.set(a,79,c,BEAM)
            b.set(a,78,c,'stripped_dark_oak_log[axis=x]')
            if abs(i)==3:
                b.set(a,77,c,'dark_oak_stairs[half=top,facing='+('west' if i<0 else 'east')+']')
            if i==0:
                b.set(a,78,c,'chiseled_sandstone')
                b.set(a,77,c,LAMP)
    # 042-11-2 后内柱三座碧纱橱，宽一丈七寸、高一丈二尺七寸。
    # 取七格见宽、八格通高，连上框。两旁留扇，中央抽扇。压槛与铺地齐。
    # 抹头、裙板、绦环取意定例，三间不另设龛。青纱和铜色嵌条为示意。
    for center in (-8,8,16):
        a,c=x+center,z-7
        b.fill(a-3,79,c,a+3,79,c,'stripped_dark_oak_log[axis=x]')
        b.fill(a-1,71,c,a+1,71,c,'dark_oak_log[axis=x]')
        for side in (-1,1):
            post=a+side*3
            leaf=a+side*2
            b.fill(post,72,c,post,78,c,'stripped_dark_oak_log')
            b.set(post,73,c,'warped_planks')
            b.set(post,77,c,'cut_copper')
            b.set(leaf,72,c,BEAM)
            b.set(leaf,73,c,'stripped_dark_oak_log[axis=x]')
            b.fill(leaf,74,c,leaf,77,c,'cyan_stained_glass_pane')
            b.set(leaf,78,c,'stripped_dark_oak_log[axis=x]')
            # 正背收边，避开扇心。下槛齐地，扇前可立。
            b.set(post,75,c+1,'dark_oak_trapdoor[open=true,facing=south]')
            b.set(leaf,77,c-1,'dark_oak_trapdoor[open=true,facing=north]')
            b.set(a+side,78,c,'dark_oak_stairs[half=top,facing='+('west' if side<0 else 'east')+']')
        b.set(a,78,c,LAMP)
    # 后卷中缝罩、次间横向槛窗。过罩后仍可绕至东梢。
    for i in (-12,12):
        b.fill(x+i,72,z-21,x+i,78,z-8,BEAM)
    # 042-11-2 表四后进深东次间东缝。两半均作槛窗，佛堂一面为木板壁。
    # 后金柱、分中、后内柱对着两段的边。窗后不透，不从东次间另开进佛堂的门。
    for start,end in ((-22,-15),(-15,-7)):
        for j in range(start+1,end):
            v=z+j
            b.fill(x+11,72,v,x+11,73,v,'spruce_planks')
            b.set(x+11,73,v,'stripped_dark_oak_log[axis=z]')
            b.set(x+11,77,v,'stripped_spruce_log[axis=z]')
            b.set(x+11,78,v,'dark_oak_log[axis=z]')
            frame=j in (start+1,end-1)or j*2==start+end
            b.fill(x+11,74,v,x+11,76,v,'stripped_spruce_log' if frame else GLASS)
            if not frame:b.set(x+11,75,v,'dark_oak_fence')
            b.set(x+12,73,v,'stripped_dark_oak_log[axis=z]')
            b.set(x+12,77,v,'stripped_dark_oak_log[axis=z]')
            if frame:b.fill(x+12,74,v,x+12,76,v,'stripped_spruce_log')
    # 北跨满衬，南跨北端收三格。立边和压条作法随旧模，留出南端三格透光。
    for j in (-21,-16,-14,-12,-8):
        b.fill(x+20,73,z+j,x+20,77,z+j,'stripped_spruce_log')
    for j in (-20,-19,-18,-17,-13):
        for h in (73,77):
            b.set(x+20,h,z+j,'stripped_dark_oak_log[axis=z]')
    for start in (-12,4):
        shutter_bay(b,x+start,72,z-15,1,0,8,6)
    # 排架042-11-2表四及图73。后卷明间两侧只有北半跨有栏杆罩，
    # 罩端贴后金柱及中缝，南半跨在床后横通两次间，不能在此再隔出一龛。
    for s in (-1,1):
        u=x+4*s
        b.fill(u,72,z-15,u,79,z-15,'stripped_dark_oak_log')
        b.set(u,72,z-15,'polished_diorite')
        b.fill(u,79,z-21,u,79,z-8,'dark_oak_log[axis=z]')
        # 两个方端之间在图上约占净深的三分之一。收至两格，罩上不封顶。
        for j,k in ((-21,1),(-16,-1)):
            b.set(u,72,z+j,'stripped_dark_oak_log[axis=z]')
            b.set(u,73,z+j,'dark_oak_fence')
            b.set(u,74,z+j,'dark_oak_slab[type=top]')
            b.fill(u,72,z+j+k,u,78,z+j+k,'stripped_dark_oak_log')
            b.set(u,74,z+j+k,'warped_planks')
            b.set(u,78,z+j,'dark_oak_stairs[half=top,facing='+('north' if k>0 else 'south')+']')
            b.set(u,77,z+j+2*k,'dark_oak_stairs[half=top,facing='+('north' if k>0 else 'south')+']')
        b.fill(u,78,z-19,u,78,z-18,'dark_oak_log[axis=z]')
        b.set(u,77,z-15,'cut_copper')
        # 两侧次间横槛窗到此收口。横梁下不再向南落栏。
        b.set(u,78,z-14,'dark_oak_slab[type=top]')
        b.set(u,78,z-8,'dark_oak_slab[type=top]')
    b.fill(x-3,78,z-15,x+3,78,z-15,BEAM)
    for i in (-3,3):
        b.fill(x+i,72,z-15,x+i,77,z-15,'dark_oak_fence')
        b.set(x+i,75,z-15,'warped_planks')
    # 图73后卷西梢通次间另有一处缺口。开在横隔断以北，
    # 与东西向七尺七寸五分的门口不是同一个位置。
    b.fill(x-12,72,z-19,x-12,76,z-17,'air')
    b.fill(x-12,77,z-19,x-12,77,z-17,'stripped_dark_oak_log[axis=z]')
    for k in (-20,-16):
        b.fill(x-12,72,z+k,x-12,77,z+k,'stripped_dark_oak_log')
    # 图73西梢后隔断门心在西柱以东约本间的0.35处，净七尺七寸五分。
    # 门与床同轴。西立边借山柱，东边两格封板。门道平槛，灯随门心移一格。
    v=z-15
    b.fill(x-19,78,v,x-13,78,v,'dark_oak_log[axis=x]')
    b.fill(x-19,71,v,x-15,71,v,'stripped_dark_oak_log[axis=x]')
    b.fill(x-14,72,v,x-13,77,v,BEAM)
    b.fill(x-14,72,v,x-14,77,v,'stripped_dark_oak_log')
    for h in (73,77):
        b.set(x-13,h,v,'stripped_dark_oak_log[axis=x]')
    b.set(x-17,77,v,LAMP)
    for k,direction in ((-19,'west'),(-15,'east')):
        b.set(x+k,77,v,'dark_oak_stairs[half=top,facing='+direction+']')
    # 西梢后内柱缝朝南为真假门口和方窗。床在西段，取东口通行。
    # 单线只取床端边界，不臆作封死通道的通高墙。真假门的开闭为推定。
    c=z-7
    b.fill(x-19,72,c,x-13,78,c,BEAM)
    b.fill(x-14,72,c,x-13,77,c,'air')
    b.fill(x-14,71,c,x-13,71,c,'stripped_dark_oak_log[axis=x]')
    b.fill(x-17,74,c,x-15,76,c,WHITE)
    b.fill(x-17,74,c+1,x-15,76,c+1,'dark_oak_fence')
    b.fill(x-17,74,c-1,x-15,76,c-1,'dark_oak_fence')
    b.fill(x-19,72,c,x-18,76,c,'stripped_dark_oak_log')
    for k in (-19,-18):
        b.fill(x+k,72,c+1,x+k,73,c+1,'dark_oak_trapdoor[facing=south,open=true]')
        b.set(x+k,74,c+1,'spruce_trapdoor[facing=south,open=true]')
        b.fill(x+k,75,c+1,x+k,76,c+1,'dark_oak_trapdoor[facing=south,open=true]')
    b.fill(x-17,73,c+1,x-15,73,c+1,'dark_oak_slab[type=top]')
    b.fill(x-19,77,c+1,x-13,77,c+1,'stripped_dark_oak_log[axis=x]')
    # 借南面横木挑出一盏夜游灯，让出门下视线。灯位为展示推拟。
    b.set(x-15,77,c+2,'stripped_dark_oak_log[axis=z]')
    b.set(x-15,76,c+2,LAMP)
    for k,direction in ((-14,'west'),(-13,'east')):
        b.set(x+k,76,c+1,'dark_oak_stairs[half=top,facing='+direction+']')
    # 续表西次间西缝为假方窗。图73小框凸向东侧，西梢床旁仅见背板。
    # 与西梢向周廊凸出的真方窗隔间相对，北半跨门洞不变。
    b.fill(x-12,74,z-12,x-12,76,z-10,'white_terracotta')
    b.fill(x-13,74,z-12,x-13,76,z-10,'dark_oak_trapdoor[open=true,facing=west]')
    b.fill(x-11,74,z-12,x-11,76,z-10,'dark_oak_fence')
    for j in (-13,-9):
        b.fill(x-12,73,z+j,x-12,77,z+j,'stripped_dark_oak_log')
        b.fill(x-11,74,z+j,x-11,76,z+j,'dark_oak_trapdoor[open=true,facing=east]')
    for h in (73,77):
        b.fill(x-12,h,z-12,x-12,h,z-10,'stripped_dark_oak_log[axis=z]')
        b.fill(x-11,h,z-13,x-11,h,z-9,'dark_oak_trapdoor[half='+('top' if h==73 else 'bottom')+']')
    # 表四西梢。前内柱与前檐之间两床相对，后内柱背面另有一床。
    # 图73北向床的短边约占半进深的四分之一，净留床东两格、床北五行。
    a=x-17
    b.fill(a-2,72,z-9,a+2,72,z-8,'dark_oak_slab[type=top]')
    b.fill(a-2,73,z-8,a+2,73,z-8,BEAM)
    b.fill(a-1,74,z-8,a+1,74,z-8,'stripped_dark_oak_log[axis=x]')
    b.set(a,74,z-8,'oxidized_cut_copper')
    b.fill(a-1,73,z-9,a+1,73,z-9,'red_carpet')
    for i in (-2,2):
        b.fill(a+i,72,z-9,a+i,72,z-8,'stripped_dark_oak_log[axis=z]')
        b.set(a+i,73,z-9,'dark_oak_slab')
        b.set(a+i,74,z-8,'dark_oak_trapdoor[half=bottom]')
    for sign,j in ((-1,8),(1,21)):
        a=x-16
        r=3
        b.fill(a-r,72,z+j,a+r,72,z+j-sign*2,'dark_oak_slab[type=top]')
        b.fill(a-r,73,z+j,a+r,73,z+j,BEAM)
        b.fill(a-r+1,74,z+j,a+r-1,74,z+j,'stripped_dark_oak_log[axis=x]')
        b.set(a,74,z+j,'oxidized_cut_copper')
        b.fill(a-r+1,73,z+j-sign,a+r-1,73,z+j-sign*2,'red_carpet')
        for i in (-r,r):
            for t in (0,2):
                b.set(a+i,72,z+j-sign*t,'stripped_dark_oak_log')
            b.set(a+i,73,z+j-sign,'dark_oak_slab')
            b.set(a+i,74,z+j,'dark_oak_trapdoor[half=bottom]')
            b.set(a+i,73,z+j-sign*2,'dark_oak_stairs[half=bottom,facing='+('north' if sign<0 else 'south')+']')
            b.set(a+i,73,z+j-sign,'stripped_dark_oak_log[axis=z]')


def jiexiu_stair(b,x,z,foot,rise):
    """顺东壁起双宽木梯，向北上楼。两端平台、梯下板壁与上层护栏属推拟。"""
    floor=foot+rise
    rail='dark_oak_fence'
    beam='dark_oak_log[axis=z]'
    # 收回旧单列折返梯。坐在南端长窗边能看见起步，横穿楼心的轴线仍通。
    b.fill(x-2,foot,z-rise+1,x+2,floor-2,z+1,'air')
    b.fill(x-2,floor-1,z-rise+1,x+2,floor-1,z+1,'spruce_planks')
    b.fill(x-3,floor-1,z,x-3,floor-1,z+1,'spruce_planks')
    b.fill(x-3,foot,z,x-3,foot+3,z+1,'air')
    # 最低一级与南山墙之间留一格转身。上部的西侧护板留空，让井口能借光。
    for k in range(rise):
        v=z-k
        y=foot+k
        if k>=rise-5:
            b.fill(x,floor-1,v,x+1,floor-1,v,'air')
        for u in (x,x+1):
            b.set(u,y-1,v,'dark_oak_stairs[half=top,facing=south]' if k else 'spruce_planks')
            b.set(u,y,v,'spruce_stairs[facing=north]')
        for u in (x-1,x+2):
            b.set(u,y,v,'stripped_dark_oak_log[axis=z]')
            if k<rise-1:
                b.set(u,y+1,v,rail)
            if 0<k<4:
                b.fill(u,foot,v,u,y-1,v,'spruce_planks')
            if k in (0,3,rise-1):
                b.fill(u,foot,v,u,y,v,'stripped_spruce_log')
            if k>=rise-5:
                b.set(u,floor-1,v,beam)
                b.set(u,floor,v,rail)
    end=z-rise+6
    for u in (x-1,x+2):
        b.set(u,floor+1,z-rise+1,'dark_oak_slab')
        b.set(u,floor,z-rise+1,'stripped_spruce_log')
        b.set(u,floor,end,'stripped_spruce_log')
        b.set(u,floor+1,end,'dark_oak_slab')
    b.fill(x,floor,end,x+1,floor,end,rail)
    # 在空档中收住斜梯两边的楼板。外侧小灯与斜梯错开，人在梯上不会碰头。
    b.fill(x,floor-1,end,x+1,floor-1,end,'dark_oak_log[axis=x]')
    b.set(x-2,floor-2,z-2,'stripped_dark_oak_log')
    b.set(x-2,floor-3,z-2,LAMP)


def jiexiu_north_eaves(b):
    """绢本第三十三景及水粉第十六幅，西檐小卷压低，南山大卷收白墙。"""
    # 屋脊取两重卷棚，沿用三间柱距，出廊一侧随西挑台挑出一格。
    length=(1403,1410,1418,1425)
    wood='stripped_spruce_log'
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    light='stripped_birch_log[axis=z]'
    # 仅收回北楼原上檐。低一层的排架与两面条台仍在。
    for i in range(3207,3222):
        for j in range(1401,1428):
            for h in range(86,93):
                if b.get(i,h,j) not in (None,'air'):
                    b.set(i,h,j,'air')
    # 西廊的脊在 X3209，内外两坡落在廊柱、槛窗一带。两卷共一条低沟。
    for i,lift in enumerate((0,1,3,2,1,3,5,6,7,7,6,5,3,1,0),3207):
        for j in range(1401,1428):
            end=abs(j-1414)
            n=lift+int(end==13)+int(end==13 and i in (3207,3221))
            y=86+n//2
            if y>86:
                b.fill(i,86,j,i,y-1,j,WHITE if end==11 and 3211<=i<=3219 else 'spruce_planks')
            if end>=12:
                b.set(i,y-1,j,tx)
            b.set(i,y,j,('polished_deepslate' if n%2 else 'polished_deepslate_slab') if end==13
                  else ('deepslate_tiles' if n%2 else 'deepslate_tile_slab'))
    for j in (1403,1425):
        b.fill(3211,85,j,3219,85,j,tx)
        b.fill(3213,87,j,3218,87,j,'stripped_acacia_log[axis=x]')
        b.fill(3213,88,j,3217,88,j,tx)
        b.fill(3209,79,j,3211,79,j,'mangrove_fence')
    for y in (71,79):
        # 早画素色柱、浅色细枋、青檐。明间外松内紧，次间槛底沿窗可坐。
        for u in (3209,3211,3219):
            b.fill(u,y+6,1403,u,y+6,1425,tz)
            for j in length:
                if not (u==3211 and y==71 and j==1425):
                    b.set(u,y,j,'polished_diorite' if y==71 else 'stripped_dark_oak_log')
                    b.fill(u,y+1,j,u,y+5,j,wood)
                b.set(u,y+5,j,JADE)
                b.fill(u-1,y+6,j,u+1,y+6,j,tx)
            if u!=3211:
                for j in (1404,1411,1419):
                    length0=5 if j!=1411 else 6
                    b.fill(u,y+5,j,u,y+5,j+length0,light)
                    b.fill(u,y+5,j+1,u,y+5,j+length0-1,'blue_terracotta' if y==79 else tz)
        for j in length:
            b.fill(3208,y+6,j,3220,y+6,j,tx)
            b.set(3208,y+5,j,'stripped_dark_oak_log[axis=x]' if j in (1410,1418) else 'dark_oak_stairs[half=top,facing=east]')
            b.set(3220,y+5,j,'stripped_dark_oak_log[axis=x]' if j in (1410,1418) else 'dark_oak_stairs[half=top,facing=west]')
        for side in (-1,1):
            # 朝湖槛窗中扇收起。用室内一层矮坐凳接窗台。
            for k in range(5,11):
                j=1414+k*side
                b.set(3211,y,j,'spruce_planks')
                b.set(3211,y+1,j,tz)
                b.fill(3211,y+2,j,3211,y+4,j,'spruce_fence' if k in (5,10) else GLASS)
                if k in (7,8):
                    b.fill(3211,y+2,j,3211,y+3,j,'air')
                    b.set(3210,y+4,j,'spruce_trapdoor[half=top]')
                b.set(3211,y+5,j,'spruce_trapdoor[half=top]')
            j=1414+side*3
            b.set(3211,y,j,'stripped_acacia_log')
            b.set(3211,y+1,j,'stripped_acacia_log')
            b.fill(3211,y+2,j,3211,y+4,j,'dark_oak_fence')
            b.set(3210,y+1,j,'dark_oak_button[face=wall,facing=west]')
            b.set(3211,y+5,j,wood)
        # 明间南北侧的枋收束左右房间，中间仍可穿行到东麓。
        for j in (1410,1418):
            b.fill(3212,y+5,j,3214,y+5,j,'stripped_spruce_log[axis=x]')
            b.set(3212,y+4,j,'spruce_stairs[half=top,facing=west]')
        b.fill(3211,y+5,1412,3211,y+5,1416,'blue_terracotta')
    # 檐柱外缘的木挑头与栏杆对位，避免上层阳台出现通用石台明。
    b.fill(3208,78,1402,3208,78,1426,tz)
    b.fill(3220,78,1402,3220,78,1426,tz)
    for j in (1402,1426):
        b.fill(3208,78,j,3220,78,j,tx)
    for j in (1403,1406,1422,1425):
        b.set(3208,79,j,RED)
        b.set(3208,80,j,'polished_diorite_slab')
        b.fill(3208,77,j,3211,77,j,tx)
    for j in (1403,1425):
        b.fill(3212,79,j,3218,79,j,tx)
    for j in range(1404,1425):
        if b.get(3219,79,j)=='stone_bricks':
            b.set(3219,79,j,tz)
    for j in (1409,1412,1416,1419):
        b.set(3206,80,j,'polished_diorite_slab')
        b.set(3207,76,j,'dark_oak_stairs[half=top,facing=east]')
    # 西侧收帘，北次间上层布临湖长案，下层让出整片窗前坐处。
    for y in (71,79):
        b.fill(3212,y,1404,3218,y+3,1409,'air')
        # 书格收到东北隅，北面留一组窄窗，不让书背顶着玻璃。
        b.fill(3214,y+1,1403,3214,y+4,1403,'spruce_fence')
        b.fill(3215,y+1,1403,3215,y+4,1403,WHITE)
        b.fill(3215,y,1404,3218,y,1404,'spruce_planks')
        b.fill(3215,y+1,1404,3218,y+2,1404,'bookshelf')
        for i in (3215,3218):
            b.fill(i,y,1404,i,y+3,1404,'stripped_dark_oak_log')
        b.fill(3216,y+3,1404,3217,y+3,1404,'dark_oak_slab')
        b.fill(3212,y+4,1409,3212,y+5,1409,wood)
        b.fill(3214,y+6,1405,3214,y+6,1409,tz)
        b.set(3214,y+5,1407,LAMP)
    b.fill(3212,71,1405,3213,71,1408,'spruce_slab[type=top]')
    for u in (3212,3213):
        b.set(u,71,1405,'spruce_stairs[facing=north,half=top]')
        b.set(u,71,1408,'spruce_stairs[facing=south,half=top]')
    b.fill(3212,72,1406,3213,72,1407,'light_gray_carpet')
    b.set(3215,71,1407,'lectern[facing=west]')
    b.fill(3213,79,1405,3213,79,1408,'dark_oak_slab[type=top]')
    for j in (1405,1408):
        b.set(3213,79,j,'stripped_dark_oak_log')
    b.set(3213,80,1405,'lantern')
    b.set(3213,80,1406,'birch_pressure_plate')
    b.set(3213,80,1408,'polished_blackstone_pressure_plate')
    b.set(3215,79,1407,'spruce_stairs[facing=east]')
    b.fill(3212,79,1420,3212,79,1423,'dark_oak_slab[type=top]')
    for j in (1420,1423):
        b.set(3212,79,j,'stripped_dark_oak_log')
    b.set(3212,80,1422,'flower_pot')
    # 衔接游廊的台阶原被高一格的山墙门槛挡住。
    b.fill(3212,69,1425,3213,69,1425,'spruce_planks')
    b.fill(3212,70,1425,3213,70,1425,'air')
    # 绢本北楼东檐可见三间柱列，柱后见窗槛。借现有檐下净深退开一格。
    # 木挑梁下保持整段通行，不把画中长栏接到南楼。栏与梁头推拟，灯、梯、踏跺均不动。
    for j in range(1403,1426):
        b.set(3220,78,j,'spruce_planks')
        b.set(3220,79,j,'air')
        b.set(3221,78,j,tz)
        b.set(3221,79,j,'mangrove_fence')
        b.set(3221,85,j,tz)
        if j in length:
            b.fill(3219,78,j,3221,78,j,tx)
            b.fill(3221,79,j,3221,83,j,wood)
            b.set(3221,79,j,'stripped_dark_oak_log')
            b.set(3221,84,j,JADE)
            b.set(3221,85,j,tx)
            b.fill(3219,77,j,3221,77,j,tx)
            # 明间两灯须悬在整木上。端柱仍用倒阶，手工梁头从下层穿出。
            b.set(3220,76,j,'stripped_dark_oak_log[axis=x]' if j in (1410,1418) else 'dark_oak_stairs[half=top,facing=west]')
        elif j-1 in length or j+1 in length:
            b.set(3221,84,j,'spruce_stairs[half=top,facing='+('north' if j-1 in length else 'south')+']')
    for j in (1403,1425):
        b.set(3220,79,j,'mangrove_fence')
    jiexiu_stair(b,3216,1423,71,8)


def jiexiu_east_leaves_162(b):
    """北楼背山檐。沿用原三间柱位，按绢本柱后格扇、北端返壁补槛内分隔。"""
    # 样1203只能定房格。上下层同缝、明间收扇、北端灰脚高度均推拟。
    # 槛线在檐柱西两格，X3220 后廊、东阶和两层穿堂均留通。
    for foot in (71,79):
        for side in (-1,1):
            for offset in (2,3):
                z=1414+side*offset
                b.set(3219,foot,z,'stripped_spruce_log')
                b.set(3219,foot+1,z,'mangrove_planks')
                b.fill(3219,foot+2,z,3219,foot+3,z,'spruce_fence')
            b.set(3219,foot+3,1414+side,
                  'dark_oak_stairs[half=top,facing='+('south' if side>0 else 'north')+']')
        b.fill(3219,foot+4,1411,3219,foot+4,1417,'dark_oak_log[axis=z]')
    b.fill(3219,76,1411,3219,76,1417,'spruce_fence')
    # 北尽间折回到外柱，南头保留原栏，不把画里折檐推成另一所房。
    b.fill(3220,79,1403,3220,80,1403,'stone_bricks')
    b.fill(3220,81,1403,3220,83,1403,WHITE)
    b.set(3220,84,1403,'stripped_spruce_log[axis=x]')


def jiexiu_rear_windows_184(b):
    """接秀北楼书格一角及正宇后廊。只收既有窗洞，不从旧题另分佛室。"""
    # 绢本第三十三景中，北楼向山的窗下露灰带，尽头浅壁。上层借灰色表面
    # 接既有返壁。北窗双格和下层同缝均推拟，原书格、明间及东廊不动。
    upright='stripped_spruce_log'
    for y in (71,79):
        # 原书格东头接进纸窗，压回一格粉壁，余下五格作两对窗夹一梃。
        b.fill(3219,y+1,1404,3219,y+4,1404,WHITE)
        if y==79:
            b.fill(3219,y,1404,3219,y,1409,STONE)
            b.set(3219,y+1,1404,STONE)
        b.fill(3219,y+1,1405,3219,y+1,1409,'stripped_spruce_log[axis=z]')
        b.fill(3219,y+2,1405,3219,y+3,1409,GLASS)
        b.fill(3219,y+4,1405,3219,y+4,1409,'dark_oak_fence')
        b.fill(3219,y+2,1407,3219,y+4,1407,upright)
        # 北山旧窄窗原有纸格与竖栅不能侧接。改上下分层，保持窗宽。
        b.fill(3213,y+1,1403,3214,y+1,1403,'stripped_spruce_log[axis=x]')
        b.fill(3213,y+2,1403,3214,y+3,1403,GLASS)
        b.fill(3213,y+4,1403,3214,y+4,1403,'spruce_fence')

    # 正宇东檐北次窗中梃接实两侧。南次间仍支开，前后明间保留净宽三格。
    b.fill(3243,72,1451,3243,73,1451,upright)
    for z in (1445,1467):
        # 廊头原半板悬在格心以上。借两边的旧柱收上下槛，保留透孔。
        b.set(3244,71,z,'stripped_spruce_log[axis=x]')
        b.set(3244,74,z,'dark_oak_log[axis=x]')


def jiexiu_south_lights(b):
    """绢本的方形高檐、檐间小窗、青帘和侧面排扇。平面仍随样1203的短屋。"""
    wood='stripped_spruce_log'
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    # 绢本三十三。南面重檐间四柱分三格，东面亦见三分。北、西依同一柱架回转。
    # 跨度从两檐间矮窗对上檐之比约取，随四角屋架做窄边、略宽明间。
    for s in (-1,1):
        for k in range(-5,6):
            for axis,u,v in (('x',3220+k,1496+5*s),('z',3220+5*s,1496+k)):
                if abs(k)==5 and axis=='z':continue
                on_post=abs(k) in (2,5)
                b.set(u,84,v,'deepslate_tiles')
                b.set(u,85,v,wood if on_post else 'dark_oak_log[axis='+axis+']')
                b.set(u,86,v,wood if on_post else 'white_stained_glass')
                b.set(u,87,v,JADE if on_post else 'stripped_oak_log[axis='+axis+']')
                # 各短柱头挑出半枋，平处留青檐下口。两檐之间保持一层窗高。
                a,c=(u,v+s)if axis=='x' else (u+s,v)
                b.set(a,87,c,'stripped_spruce_log[axis='+('z' if axis=='x' else 'x')+']'
                      if on_post else 'dark_prismarine_slab[type=top]')
        for t in (-1,1):
            b.set(3220+s*6,87,1496+t*5,'stripped_spruce_log[axis=x]')
        # 挂帘在檐下，两层俱开中间一跨。檐柱外留素木簪头。
        for y in (70,77):
            j=1496+s*2
            b.set(3217,y,j,'stripped_acacia_log')
            b.fill(3217,y+1,j,3217,y+3,j,'spruce_fence')
            b.set(3217,y+4,j,wood)
            for k in (4,5,6,7,8):
                v=1496+s*k
                b.set(3217,y,v,'stripped_acacia_log[axis=z]')
                b.fill(3217,y+1,v,3217,y+3,v,'spruce_fence' if k in (4,6,8) else GLASS)
                if (y==77 and s<0) or (y==70 and s>0):
                    if k in (5,7):
                        b.fill(3217,y+1,v,3217,y+2,v,'air')
                        b.set(3216,y+3,v,'spruce_trapdoor[half=top]')
                b.set(3217,y+4,v,'dark_oak_trapdoor[half=top]')
        # 楼上临西的一排伸梁直接承坐沿和透栏。下部不沿水另立柱。
        b.fill(3213,76,1496+s*10,3227,76,1496+s*10,tx)
        for j in (1496+s*3,1496+s*9):
            b.fill(3213,75,j,3217,75,j,tx)
            b.set(3213,77,j,RED)
            b.set(3213,78,j,'polished_diorite_slab')
        b.set(3215,77,1496+s*7,'stripped_spruce_log')
        b.fill(3215,77,1496+s*6,3215,77,1496+s*5,'spruce_slab')
    b.fill(3213,76,1487,3213,76,1505,tz)
    b.fill(3227,76,1487,3227,76,1505,tz)
    # 楼上以木槛收边，不把底层的石柱础、砖槛墙重复搬到二层。
    for u in (3214,3217,3226):
        for j in (1487,1493,1499,1505):
            b.set(u,77,j,'stripped_dark_oak_log')
    for j in (1487,1505):
        b.fill(3218,77,j,3225,77,j,tx)
    for j in range(1500,1505):
        b.set(3226,77,j,tz)
    # 原北门一进屋就撞坐凳。移到东窗下留出廊轴和两层向湖的明间。
    for y in (70,77):
        for j in (1487,1493,1499,1505):
            b.fill(3213,y+5,j,3217,y+5,j,tx)
            b.set(3213,y+4,j,'stripped_spruce_log[axis=x]' if j in (1493,1499) else 'spruce_stairs[half=top,facing=east]')
            b.set(3214,y+4,j,JADE)
        # 朝东的槛扇。避开梯厅的横路，半扇后能见土山与林。
        for j in range(1488,1493):
            b.set(3226,y,j,tz)
            b.fill(3226,y+1,j,3226,y+3,j,'dark_oak_fence' if j%2==0 else GLASS)
        b.fill(3214,y+4,1494,3214,y+4,1498,'blue_terracotta')
        b.fill(3217,y+4,1495,3217,y+4,1497,'blue_wool')
        b.fill(3218,y,1488,3225,y+3,1492,'air')
        b.fill(3223,y,1488,3225,y,1491,'spruce_slab[type=top]')
        for j,s in ((1488,'north'),(1491,'south')):
            b.fill(3223,y,j,3225,y,j,'spruce_stairs[half=top,facing='+s+']')
        b.fill(3224,y+1,1489,3225,y+1,1490,'light_gray_carpet' if y==70 else 'cyan_carpet')
        b.fill(3220,y+5,1488,3220,y+5,1492,tz)
        b.set(3220,y+4,1490,LAMP)
        b.fill(3221,y,1488,3221,y+2,1488,wood)
        b.fill(3221,y+3,1488,3221,y+4,1490,'dark_oak_fence')
        b.set(3221,y,1490,'dark_oak_slab[type=top]')
    b.set(3221,71,1490,'flower_pot')
    b.set(3221,78,1490,'birch_pressure_plate')
    # 南山格窗分扇，留出转身进梯的位置。楼上案面横湖，西壁从廊内透光。
    for u in (3219,3220,3221,3223,3224,3225):
        b.fill(u,79,1505,u,80,1505,'spruce_fence' if u%2 else GLASS)
    # 北檐下短亮和支窗遥对两折游廊。梯头的山墙仍保留实壁。
    b.fill(3218,81,1487,3225,81,1487,tx)
    b.fill(3218,78,1487,3225,78,1487,'stripped_spruce_log[axis=x]')
    for u in (3218,3219,3221,3223,3224,3225):
        b.fill(u,79,1487,u,80,1487,'spruce_fence' if u%2 else GLASS)
    b.fill(3219,77,1501,3219,77,1504,'dark_oak_slab[type=top]')
    for j in (1501,1504):
        b.set(3219,77,j,'stripped_dark_oak_log')
    b.set(3219,78,1502,'birch_pressure_plate')
    b.set(3219,78,1504,'polished_blackstone_pressure_plate')
    b.set(3220,77,1502,'spruce_stairs[facing=east]')
    jiexiu_stair(b,3223,1503,70,7)


def jiexiu_gallery_edges(b):
    """两段折廊随晚图，取绢本细枋、廊栏和南楼侧面的棂扇，保留开向院心的豁口。"""
    # 只在正对外侧的短跨设栏，台基上仍能绕到两座楼。廊心两列净宽不动。
    for z,u in ((1430,3217),(1475,3223)):
        for x in range(u,3238):
            if b.get(x,71,z)=='stripped_spruce_log':
                b.set(x,73,z,JADE)
                for k in (-1,1):
                    b.set(x+k,73,z,'spruce_stairs[half=top,facing='+('east' if k<0 else 'west')+']')
            elif x not in (3230,3231,3232):
                b.set(x,70,z,'mangrove_fence')
    # 样1370及样1704南折两次退进。绢本廊的山侧为灰下碱白墙，折面见漏窗。
    # 沿既有南折的两跨与短回身设窗。以廊端柱为边，留东侧三格出入口。
    for u,v,dx,dz,span,cut in ((3220,1475,1,0,3,False),
                               (3223,1475,1,0,6,True),
                               (3220,1475,0,1,5,False)):
        for k in range(1,span):
            a,c=u+dx*k,v+dz*k
            b.set(a,70,c,STONE)
            b.fill(a,71,c,a,73,c,WHITE)
            b.set(a,74,c,'dark_oak_log[axis='+('x' if dx else 'z')+']')
            if cut:
                if k in (2,3,4):
                    b.set(a,72,c,'air' if k==3 else 'spruce_fence')
                    b.set(a,71,c,'dark_oak_fence' if k==3 else 'stripped_spruce_log')
                    b.set(a,73,c,'dark_oak_slab[type=top]' if k==3 else 'stripped_spruce_log')
            elif dx or k in (2,3):
                b.set(a,71,c,'dark_oak_trapdoor[half=bottom]')
                b.set(a,72,c,'spruce_fence' if k==1 or k==3 else 'air')
                b.set(a,73,c,'stripped_spruce_log[axis='+('x' if dx else 'z')+']')
    b.set(3220,70,1475,'polished_diorite')
    b.fill(3220,71,1475,3220,73,1475,'stripped_spruce_log')
    b.set(3220,74,1475,JADE)
    # 南折末梢向外敞，向内一跨格扇隔景。与楼内长窗相对，不复刻早画的直行高廊。
    for z in range(1476,1486):
        if z==1480:
            continue
        if z<=1479 or z>=1484:
            b.set(3217,70,z,'mangrove_fence')
        if z>=1481:
            b.set(3220,70,z,'stripped_spruce_log[axis=z]')
            b.fill(3220,71,z,3220,72,z,'spruce_fence' if z%2 else GLASS)
            b.set(3220,73,z,'stripped_dark_oak_log[axis=z]')
    for i,j in ((3212,1431),(3238,1431),(3238,1473),(3218,1473)):
        b.fill(i,74,j,i+1,74,j,'dark_oak_log[axis=x]')
        b.set(i,73,j,LAMP)
    # 两廊转角以短枋正交接柱，撑木止在柱旁。北折望向山肩，南折透过小窗。
    for a,c,u,v in ((3211,1433,1,-1),(3240,1430,-1,1),
                    (3240,1475,-1,-1),(3217,1472,1,1)):
        b.fill(a,74,c,a+3*u,74,c,'dark_oak_log[axis=x]')
        b.fill(a,74,c,a,74,c+3*v,'dark_oak_log[axis=z]')
        b.set(a,74,c,JADE)
        b.set(a+u,73,c,'spruce_stairs[half=top,facing='+('west' if u>0 else 'east')+']')
        b.set(a,73,c+v,'spruce_stairs[half=top,facing='+('north' if v>0 else 'south')+']')
    # 北楼背山面外栏不动，楼上明间两边各收一扇长窗。短楼中跨只五格。
    # 开合与扇宽取意，保留楼梯上口及东西正中的对望。
    for a,c,h,n in ((3219,1414,79,3),(3226,1496,77,2)):
        for s in (-1,1):
            j=c+s*n
            b.fill(a,h,j,a,h+4,j,'stripped_spruce_log')
            b.set(a,h+1,j,'mangrove_planks')
            b.fill(a,h+2,j,a,h+3,j,'spruce_fence')
            b.set(a,h+4,j,'dark_oak_log[axis=z]')
            b.set(a,h+3,j-s,'dark_oak_stairs[half=top,facing='+('north' if s<0 else 'south')+']')
        b.fill(a,h+4,c-n+1,a,h+4,c+n-1,'dark_oak_log[axis=z]')
        b.fill(a,h+5,c-n,a,h+5,c+n,'spruce_fence')


def jiexiu_middle(b):
    """样1203正中连五格，前后各有一条窄线。按正宇三楹处理，两端各留一廊步。
    西山房的间架与门扇仅在原台明内重排，原额、楼位及两座折廊的端口保留。
    """
    tx='stripped_dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    wood='stripped_spruce_log'
    axes=(1445,1449,1453,1459,1463,1467)
    # 外檐距槛扇二格，明间宽六。东西出檐下各留一格走路，端部保留两列过廊。
    b.fill(3235,70,1445,3245,74,1467,'air')
    b.fill(3235,69,1445,3245,69,1467,'spruce_planks')
    for u in (3235,3237,3243,3245):
        outer=u in (3235,3245)
        b.fill(u,75,1445,u,75,1467,tz)
        for j in axes:
            b.set(u,70,j,'polished_diorite' if outer else tx)
            b.fill(u,71,j,u,74,j,wood if outer else 'stripped_dark_oak_log')
            b.set(u,74,j,JADE)
    for j in axes:
        b.fill(3234,75,j,3246,75,j,tx)
        for i in (3236,3244):
            b.set(i,74,j,'dark_oak_slab[type=top]')
        for i in (3238,3242):
            b.set(i,74,j,'spruce_stairs[half=top,facing='+('east' if i==3238 else 'west')+']')
    for j in (1452,1460):
        # 原悬灯离开新柱，挑头移到明间边缝。
        for u in (3234,3246):
            v=j+(1 if j==1452 else -1)
            b.fill(u,73,j,u,74,j,'air')
            b.set(u,75,j,'dark_oak_slab[type=top]')
            b.set(u,74,v,tx)
            b.set(u,73,v,LAMP)
    for u,s in ((3237,-1),(3243,1)):
        a=u+2*s
        for lo,hi in zip(axes,axes[1:]):
            b.fill(a,74,lo+1,a,74,hi-1,'stripped_birch_log[axis=z]')
            b.fill(a,74,lo+2,a,74,hi-2,'blue_terracotta')
            if lo in (1445,1463):
                # 北、南端通间敞廊。东面可望山，西面朝漏窗，只设坐槛。
                b.fill(a,70,lo+1,a,70,hi-1,'spruce_slab')
                for j in (lo+1,hi-1):
                    b.set(a,70,j,'dark_oak_stairs[half=top,facing='+('north' if j==lo+1 else 'south')+']')
                continue
            b.fill(u,74,lo+1,u,74,hi-1,tz)
            if lo==1453:
                # 次梢隔扇往两端收起，三格净口借院外水光。
                for j in (1454,1458):
                    b.fill(u,70,j,u,71,j,'stripped_acacia_log')
                    b.fill(u,72,j,u,73,j,'spruce_fence')
                    b.set(u+s,71,j,'dark_oak_button[face=wall,facing='+('west' if s<0 else 'east')+']')
                b.fill(u,74,1455,u,74,1457,'blue_wool')
                continue
            b.fill(u,70,lo+1,u,70,hi-1,tz)
            b.fill(u,71,lo+1,u,71,hi-1,'spruce_planks')
            b.fill(u,72,lo+1,u,73,hi-1,GLASS)
            b.fill(u,72,lo+2,u,73,lo+2,'spruce_fence')
            if (s<0 and lo==1449) or (s>0 and lo==1459):
                for j in (lo+1,hi-1):
                    b.fill(u,72,j,u,73,j,'air')
                    b.set(u+s,74,j,'spruce_trapdoor[half=top]')
    # 正匾牌后的实木与枋心。两面明间上通长压枋。
    tablet(b,3235,75,1456,'接秀山房','west')
    for j in (1445,1449,1463,1467):
        # 中间 X3238、3239 接折廊，西边 X3236 独行通外檐。
        b.fill(3240,70,j,3242,70,j,STONE)
        b.fill(3240,71,j,3242,71,j,'spruce_planks')
        b.fill(3240,72,j,3242,73,j,'spruce_fence' if j in (1445,1467) else GLASS)
        b.fill(3241,72,j,3241,73,j,wood)
        b.fill(3237,74,j,3243,74,j,tx)
        if j in (1449,1463):
            b.fill(3240,70,j,3240,73,j,wood)
            b.fill(3238,73,j,3239,73,j,'spruce_trapdoor[half=top]')
        else:
            b.fill(3244,70,j,3244,71,j,WHITE)
            b.fill(3244,72,j,3244,73,j,'spruce_fence')
    # 诗有琴书，案位、书匣和琴形状取意。收在次间靠东处，给原廊的两列穿行留路。
    for j in (1450,1460):
        b.fill(3241,70,j,3241,70,j+2,'dark_oak_slab[type=top]')
        for v in (j,j+2):b.set(3241,70,v,'stripped_dark_oak_log')
        b.set(3240,70,j+1,'spruce_stairs[facing=west]')
    b.fill(3241,71,1450,3241,71,1452,'polished_blackstone_pressure_plate')
    b.set(3241,71,1461,'birch_pressure_plate')
    b.set(3241,71,1462,'flower_pot')
    b.fill(3242,70,1450,3242,71,1450,'bookshelf')
    b.set(3242,72,1450,'dark_oak_slab')
    for j in (1453,1459):
        b.set(3240,74,j,LAMP)
    # 廊头以下以青灰砖收墙脚，漏窗内换细红棂，保留中间望湖孔与原站视轴。
    for j in range(1435,1471):
        if abs(j-1456)<=4:continue
        b.set(3228,69,j,STONE)
        b.set(3228,70,j,'polished_andesite')
        b.set(3228,74,j,'stripped_spruce_log[axis=z]')
    for j in (1439,1447,1463,1469):
        for v in range(j-2,j+3):
            for h in range(71,74):
                if b.get(3228,h,v)=='spruce_fence':
                    b.set(3228,h,v,'mangrove_fence')
        for k in (-2,2):
            b.set(3228,74,j+k,EDGE)
    # 湖边台面比廊心低一格。两处廊头对准双列通道留出半步，台旁不加扶栏挡路。
    for u,v,f in ((3212,1434,'north'),(3218,1471,'south')):
        b.fill(u,69,v,u+1,69,v,'andesite_stairs[facing='+f+']')
        for i in (u-1,u+2):
            b.set(i,69,v,'polished_andesite_slab')
    # 接石岸的长台有分缝，墙门内外轴线不变，西岸水级仍在原位。
    for x in (3211,3218,3225):
        for j in range(1436,1472):
            if abs(j-1458)>5 and b.get(x,68,j)==PAVE:
                b.set(x,68,j,'andesite')
    for j in (1440,1448,1465,1471):
        for x in range(3212,3228):
            if b.get(x,68,j)==PAVE:
                b.set(x,68,j,EDGE)


def jiexiu_turns(b):
    """接秀山房临湖上廊。绢本与朱墨本见北楼南山外的栏台，东侧小卷下折。
    借两楼原下廊的端部承短台，止于原折角以内。未据早画另跨院子架长桥。
    """
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    face='stripped_spruce_log[axis=z]'
    rail='mangrove_fence'
    def corner(x,y,z):
        b.set(x,y,z,RED)
        b.set(x,y+1,z,'polished_diorite_slab')
    # 北楼西小卷下，从明间挑台内侧转南入栏台。撤去截断檐廊的端栏。
    b.set(3210,79,1425,'air')
    b.fill(3209,79,1426,3214,79,1426,'air')
    b.fill(3212,79,1425,3218,84,1425,WHITE)
    b.fill(3212,79,1425,3218,79,1425,tx)
    b.fill(3212,84,1425,3218,84,1425,'stripped_spruce_log[axis=x]')
    for u in (3212,3218):
        b.fill(u,83,1425,u,84,1425,'stripped_birch_log')
    # 端台下两横梁搁在折廊檐柱上。侧向托挑不过三格，挑枋、托木转角互咬。
    for u in (3211,3214):
        b.fill(u,77,1426,u,77,1431,tz)
        for j in (1427,1430):
            b.fill(u,75,j,u,76,j,'stripped_spruce_log')
            b.fill(u,70,j,u,73,j,'stripped_spruce_log')
            b.set(u,70,j,'polished_diorite')
            b.set(u,74,j,JADE)
    for j in (1427,1430):
        b.fill(3208,77,j,3216,77,j,tx)
        for i in (3209,3210,3215):
            b.set(i,76,j,'spruce_stairs[half=top,facing='+('east' if i<3211 else 'west')+']')
    b.fill(3208,78,1427,3216,78,1431,'spruce_planks')
    for i in (3208,3216):
        b.fill(i,78,1427,i,78,1431,tz)
        b.fill(i,79,1427,i,79,1431,rail)
    for j in (1426,1431):
        b.fill(3208,78,j,3216,78,j,tx)
    b.fill(3208,79,1431,3216,79,1431,rail)
    b.set(3215,79,1426,rail)
    for i,j in ((3208,1426),(3208,1431),(3212,1431),(3216,1431),(3216,1426)):
        corner(i,79,j)
    # 北楼下层两角的短格窗，仍可从过厅看到东山。端口内收一格遮住原梯背。
    for u in (3210,3215,3216,3217,3218):
        b.set(u,71,1425,'stripped_spruce_log[axis=x]')
        b.fill(u,72,1425,u,73,1425,'spruce_fence' if u in (3210,3215,3218) else GLASS)
        b.set(u,74,1425,tx)
    for j in (1426,1428,1429):
        for u in (3211,3214):
            b.set(u,70,j,face)
            b.fill(u,71,j,u,72,j,rail if j==1428 else 'spruce_fence')
            b.set(u,73,j,tz)
    # 南楼北面依下廊末跨做回身短檐台。近楼旧坐凳离开廊道，移到朝外一边。
    b.fill(3215,77,1488,3215,77,1491,'air')
    b.fill(3215,77,1486,3219,77,1486,'air')
    b.fill(3213,76,1483,3221,76,1486,'spruce_planks')
    for u in (3213,3221):
        b.fill(u,76,1483,u,76,1486,tz)
        b.fill(u,77,1483,u,77,1486,rail)
    b.fill(3213,76,1483,3221,76,1483,tx)
    b.fill(3213,77,1483,3221,77,1483,rail)
    b.fill(3213,77,1486,3214,77,1486,rail)
    for u,v in ((3213,1486),(3213,1483),(3221,1483),(3221,1486)):
        corner(u,77,v)
    # 托梁落回原下廊两侧，遮檐保留。中央两列通行净高不减。
    for j in (1483,1485):
        b.fill(3213,75,j,3221,75,j,tx)
        b.fill(3214,74,j,3217,74,j,'stripped_dark_oak_log[axis=x]')
        b.set(3216,73,j,'dark_oak_stairs[half=top,facing=east]')
        b.fill(3217,71,j,3217,73,j,'stripped_spruce_log')
        b.set(3217,70,j,'polished_diorite')
    b.fill(3214,77,1484,3214,77,1485,'spruce_slab')
    # 把南楼北向上窗明间开成支窗，借窗框望坡脚的折廊和北楼挑台。
    for i in (3218,3219):
        b.fill(i,79,1487,i,80,1487,'air')
        b.set(i,81,1486,'spruce_trapdoor[half=top]')
    # 支起处收半级内槛。由室内站看北楼仍须隔着栏台，不另搭上层长廊。
    b.fill(3218,78,1487,3219,78,1487,'dark_oak_slab')
    # 绢本方顶有浅色台边、束腰和宽盖。石印作圆式，取绢本，保持原峰高。
    b.fill(3219,92,1495,3221,92,1497,'polished_diorite_slab')
    b.set(3220,92,1496,'polished_diorite')
    b.set(3220,93,1496,'chiseled_stone_bricks')
    b.fill(3219,94,1495,3221,94,1497,'polished_deepslate_slab')
    # 两处木梯外侧置斜底与踏板收边，楼梯井口的扶手外接短亮。
    for u,j,y,n in ((3216,1423,71,8),(3223,1503,70,7)):
        for s in (-1,2):
            a=u+s
            for k in (1,n-2):
                b.set(a,y+k+1,j-k,'stripped_spruce_log')
                b.set(a,y+k+2,j-k,'dark_oak_slab')
        # 斜梯外侧靠后檐开高窗，梯下看到亮，踏步边保持通长木枋。
        for v in (j-3,j-2):
            b.set(u+3,y+n-4,v,tz)
            b.fill(u+3,y+n-3,v,u+3,y+n-2,v,GLASS)
    # 楼下厅心不加屏。南楼近山一侧分扇，使上下槛墙不随通用堂屋重复。
    for y in (70,77):
        for j in (1500,1501,1502,1503,1504):
            b.set(3226,y,j,tz)
            b.set(3226,y+1,j,'spruce_planks')
            if y==70 and j in (1500,1501):continue
            b.fill(3226,y+2,j,3226,y+3,j,'spruce_fence' if j%2==0 else GLASS)


def jiexiu_paired_lights_144(b):
    """南楼外东折廊所接短屋。南壁双窗参绢本、刻本和水粉，晚图只校相对位置。"""
    # 借用既有南墙和两端柱。灰下碱上开两处小方窗，中留粉壁。旧明间两门不动。
    for x in range(3234,3242):
        b.fill(x,71,1550,x,74,1550,WHITE)
    for x in (3235,3239):
        b.fill(x,71,1550,x+1,71,1550,'polished_andesite')
        b.fill(x,74,1550,x+1,74,1550,'polished_andesite')
        b.fill(x,72,1550,x+1,73,1550,'dark_oak_fence')


def jiexiu_north_return_154(b):
    """北折廊山侧。以样1203取折向，局部窗墙借第三十三景，不定东侧三处旧名。"""
    # 绢本横檐内和侧檐下各见一处方心。借现有柱列回折，止于下一道檐柱，
    # 正宇北端和山径一侧仍留开间。角柱、台面、两列廊心和悬灯均照旧。
    for x in (3235,3236,3238,3239):
        b.set(x,70,1430,STONE)
        b.fill(x,71,1430,x,72,1430,'mangrove_fence' if x<3237 else WHITE)
        b.set(x,73,1430,'stripped_dark_oak_log[axis=x]' if x<3237 else WHITE)
    for z in (1431,1432,1434,1435,1436,1437):
        b.set(3240,70,z,STONE)
        b.fill(3240,71,z,3240,72,z,'mangrove_fence' if z in (1435,1436) else WHITE)
        b.set(3240,73,z,'stripped_dark_oak_log[axis=z]' if z in (1435,1436) else WHITE)
    # 原廊北侧缺栏的三格与楼后平地差一级，借原台口顺接半步。图未注踏面。
    for x in range(3230,3233):
        b.set(x,68,1429,'polished_andesite')
        b.set(x,69,1429,'stone_brick_slab')


def jiexiu_south_return(b):
    """样1203南短出与东收小框的地面联系。只收已有廊端，开敞间隙不连屋顶。
    夹道横穿走两侧半级。转角按原三格廊宽收柱，具体做法推拟。
    """
    # 台明在 Z1506 收头，廊柱在 Z1508 起。石条接平，山墙后仍由外檐转入。
    for x in (3223,3224,3225):
        b.set(x,69,1507,PAVE if x==3224 else EDGE)
    for x in (3222,3226):
        b.set(x,69,1507,'polished_andesite_slab')
    # 向南转东，两段原端柱斜挨在外弯。按原柱数分落内外角，方石归座。
    for x,z in ((3223,1528),(3224,1529)):
        b.fill(x,70,z,x,73,z,'air')
    b.set(3223,69,1529,EDGE)
    for x,z in ((3223,1529),(3225,1527)):
        b.set(x,70,z,EDGE)
        b.fill(x,71,z,x,72,z,RED)
        b.set(x,73,z,JADE)
        b.set(x,74,z,'dark_oak_log[axis=x]')
        # 两向托木都沿柱列收头，不下压廊心。
        b.set(x+1,73,z,'dark_oak_stairs[half=top,facing=west]')
        b.set(x,73,z-1,'dark_oak_stairs[half=top,facing=south]')
    # 延原枋至角柱，瓦沿收在方角外一格。廊顶与小屋北檐原交线不动。
    b.set(3223,75,1529,'deepslate_tiles')
    for x,z in ((3222,1529),(3222,1530),(3223,1530)):
        b.set(x,75,z,'deepslate_tile_slab')
    # 廊首两根柱的侧枋向外显露短榫，楼檐与廊首之间留天缝。
    for x in (3223,3225):
        b.set(x,74,1507,'dark_oak_log[axis=z]')
        b.set(x,73,1507,'dark_oak_stairs[half=top,facing=south]')


def jiexiu_pass_stones_137(b):
    """样1203、书00005462。两山尽端各一攒，另有狭长墨笔错出东侧。
    按山石概括。依现成土面叠砌，石间收放及高低为推拟。未给三处派旧名。
    """
    # 每排从西到东，十六进制数为高出低口草面 Y70 的半格数。点号保留草缝。
    def ridge(z0,rows):
        body=('tuff','andesite','stone','cobblestone','mossy_cobblestone')
        caps=('andesite_slab','stone_slab','cobblestone_slab','mossy_cobblestone_slab')
        for z,(west,row) in enumerate(rows,z0):
            for x,d in enumerate(row,west):
                if d=='.':
                    continue
                n=int(d,16)
                top=69+n//2
                ground=next((j for j in range(80,67,-1) if b.get(x,j,z)=='grass_block'),None)
                if ground is None or top<ground or (top==ground and not n%2):
                    continue
                if top>ground:
                    b.set(x,ground,z,'dirt')
                for y in range(ground+1,top+1):
                    grain=(x//2+z//3+3*y+(x*z+y)%3)%9
                    k=(0,1,0,2,3,1,2,0,4 if y<=71 else 1)[grain]
                    b.set(x,y,z,body[k])
                if n%2:
                    b.set(x,top+1,z,caps[(x+z//2+n)% (4 if top<=70 else 3)])
    # 北冈南嘴向东收，石壁退后留一狭槽。
    ridge(1449,(
        (3281,'468a9'),(3281,'58bbc9'),(3280,'35acdda6'),
        (3280,'268bbca63'),(3281,'35a86772'),(3280,'1369663'),
        (3281,'247a853.2'),(3281,'124885554'),(3282,'124677754'),
        (3283,'233479862'),(3284,'1.247973'),(3286,'14652'),
        (3286,'1235'),(3287,'1.2')))
    # 南冈北嘴分两层，近低口为卧石，长边随土山起伏。
    ridge(1475,(
        (3282,'12'),(3281,'12342'),(3282,'14542'),(3283,'365321'),
        (3281,'1.458642'),(3282,'135a976.1'),(3284,'48bb86532'),
        (3284,'57a876652'),(3282,'1245845a93'),(3281,'2586338bb73'),
        (3280,'13684159c95'),(3281,'2445..69a83'),(3282,'33...47884'),
        (3286,'3678'),(3287,'58')))
    # 东侧独立石背错开原东西登道。两折踏面从西北绕上，自东南落到坡脚。
    ridge(1458,(
        (3300,'221'),(3299,'14641'),(3299,'378753'),(3298,'137a9632'),
        (3298,'2448ba53'),(3298,'2356a9521'),
        (3297,'123459b74'),(3297,'223569a853'),(3298,'34678a852'),
        (3297,'1267899752'),(3296,'2468888888642'),(3297,'348bb98732'),
        (3296,'1259cc97642'),(3296,'2689a786532'),
        (3296,'237976564321'),(3297,'16864565321'),(3297,'2453479641'),
        (3298,'22.368651'),(3300,'136642'),(3300,'12431'),(3301,'12')))
    # 草地原能沿 Z1468 直穿。将两翼的岩层收成踏面，避开西侧、东侧两端的既有散石。
    for xs,face in (((3297,3298,3299),'east'),((3307,3306,3305),'west')):
        for x,h,rock in zip(xs,(71,72,73),('cobblestone','stone','andesite')):
            b.set(x,h,1468,rock+'_stairs[facing='+face+']')
    b.set(3296,70,1468,'andesite_stairs[facing=east]')
    b.set(3308,70,1468,'andesite_stairs[facing=west]')


def jiexiu_pass_steps(b):
    """低口内侧尚有一道土坡。按原地势留坡脊，踏处补半级散石，不铺成贯岛大道。"""
    # 样1196及样1203只判出两山东临内河、当中有缺。石磴及蜿蜒坡线为步游推拟。
    # 置石会使自动地形在近旁压平。用六道随山势偏转的等高带护住原站所在的草脊。
    # 先收北脊，再以宽缓南麓接原林地。两端降一级，避免在植被边缘突然截坡。
    contours=(
        (1428,3248,3253,1),(1434,3249,3257,2),(1441,3250,3258,3),
        (1447,3251,3264,3),(1452,3251,3266,4),(1458,3251,3271,5),
        (1467,3251,3271,6),(1468,3251,3272,6),(1473,3251,3272,6),
        (1477,3252,3272,5),(1493,3252,3272,5),(1497,3253,3273,4),
        (1502,3253,3272,3),(1506,3253,3266,2),(1511,3254,3262,1))
    for (start,lo,hi,top),(end,left,right,peak) in zip(contours,contours[1:]):
        for j in range(start,end):
            t=(j-start)/(end-start)
            west=round(lo+t*(left-lo))
            east=round(hi+t*(right-hi))
            for k in range(round(top+t*(peak-top))):
                a=west+k*2
                c=east-k*2-int(east-west>20 and k>0)
                if c>=a:
                    b.land(a,j,c,j,69+k)
    # 两列分别踏上、踏下，脊顶 X3261 保留草坪。山口以东只在已有高差处搭脚。
    for j in (1467,1468):
        for k in range(6):
            for x in (3250+2*k,3272-2*k) if k else (3250,):
                b.set(x,69+k,j,'andesite_slab' if (x+j)%3 else 'cobblestone_slab')
        for x in (3272+j-1467,3276,3310):
            b.set(x,69,j,'mossy_cobblestone_slab' if x==3276 else 'andesite_slab')
    # 人工定坡后自动林会让出整个山脊。留原林中两处榆树穴，松移至路北。
    # 绢本可见亭廊与山脚间有乔木，树种、尺度、数量及在坡上的位置均为推拟。
    tree(b,878.25,651,13,'pine',73)
    tree(b,880.5,656.5,11,'elm',72)
    tree(b,879.5,659.5,15,'elm',74)
    # 旧站回望时正中的树干移向北肩。按前卷东山所见草坡补后门转折小径，
    # 不动原双列登脊线。路径越两处坡肩，石踏与草面相间，通到同一草脊。
    for x,z,y in ((3250,1456,69),(3252,1460,70),(3254,1460,71),
                  (3256,1465,72),(3258,1465,73),(3260,1465,74)):
        b.set(x,y,z,'andesite_stairs[facing=east]' if y%2 else 'stone_stairs[facing=east]')
    # 只补高差处和拐脚。虚土下承坡，避免置石影响两旁草面的自然起伏。
    for x,y,z in ((3248,68,1456),(3249,68,1456),(3251,69,1456),
                  (3251,69,1457),(3251,69,1459),(3251,69,1460),
                  (3253,70,1460),(3255,71,1460),(3255,71,1461),
                  (3255,71,1464),(3255,71,1465),(3257,72,1465),
                  (3259,73,1465),(3261,74,1465),(3261,74,1466)):
        b.set(x,y,z,'andesite' if (x+z)%3 else 'tuff')
    for x,y,z in ((3250,69,1455),(3252,70,1461),(3254,71,1459),
                  (3258,73,1464),(3260,74,1464)):
        b.set(x,y,z,'cobblestone_slab' if y%2 else 'andesite_slab')


def guanlan_shrine(b,x,z):
    """042-11-2表四只称供桌类。图73案后三形，案上一形。
    只给小形体低座和镶带，不把金柱缝做成三扇顶天龛，更不定像名。
    """
    # 后金柱前第一行，低座间分开。北窗在上方仍有光。
    for i in (-2,0,2):
        a=x+i
        b.set(a,72,z+1,'dark_oak_planks')
        b.set(a,73,z+1,'stripped_dark_oak_log[axis=x]')
        b.set(a,74,z+1,'chiseled_sandstone')
        b.set(a,75,z+1,'cut_sandstone_slab')
    # 案在低座以南，图上长约六格，进深约一格。侧牙、围边和用色推拟。
    b.fill(x-3,73,z+2,x+3,73,z+2,'dark_oak_slab[type=top]')
    for i in (-3,3):
        b.set(x+i,72,z+2,'stripped_dark_oak_log')
        b.set(x+i,73,z+2,'dark_oak_planks')
        b.set(x+i,74,z+2,'dark_oak_trapdoor[half=bottom]')
        b.set(x+(i*2)//3,73,z+2,'dark_oak_stairs[facing='+('west' if i<0 else 'east')+',half=top]')
    b.set(x,73,z+2,'stripped_dark_oak_log[axis=x]')
    b.set(x,74,z+2,'cut_sandstone_slab')
    # 供案前让出原来两烛所占的一行。借两梢内梁给夜间看案的光，不添供器名。
    for i in (-2,2):
        b.set(x+i,78,z+4,'stripped_dark_oak_log[axis=x]')
        b.set(x+i,77,z+4,LAMP)
    b.fill(x-4,79,z+4,x+4,79,z+4,'dark_oak_log[axis=x]')
    for i in (-4,4):
        b.set(x+i,78,z+4,BEAM)
    b.set(x-3,78,z+4,'stripped_dark_oak_log[axis=x]')
    b.set(x+3,78,z+4,'stripped_dark_oak_log[axis=x]')


def guanlan_courts(b,x,z):
    """样1203的三卷堂前后各有一重轮廓，两端中部有短折。
    沿两山金柱方向收石脚，不用总图定门楼。槛口、矮墙与铺砌推拟。
    """
    # 北边原有孤亭未见于两幅分间图。留空院，用中间深色短线表达过口。
    # 样1203南院西侧被签挡，参样1704西南折线。两处侧路和西南横路均留平口。
    for s in (-1,1):
        v=z+s*53
        inner=z+s*31
        b.land(x-20,min(v,inner),x+20,max(v,inner))
        # 侧线贴两山，两侧各在接台处留通道。
        for i in (-20,20):
            a=x+i
            for d in range(32,54):
                c=z+s*d
                if s>0 and i<0 and 46<=d<=48:
                    # 西南口接既有横路。门宽与石色推拟，墙脚齐地，不能抬高封路。
                    b.set(a,67,c,STONE)
                    b.set(a,68,c,PAVE if d==47 else EDGE)
                    continue
                b.fill(a,67,c,a,68,c,STONE)
                b.set(a,69,c,'andesite' if d in (32,45,53) else EDGE)
                b.set(a,70,c,'polished_andesite_slab')
                if d in (32,53) or (s>0 and i<0 and d in (45,49)):
                    b.set(a,70,c,'polished_diorite')
        for i in range(-20,21):
            a=x+i
            b.fill(a,67,v,a,68,v,STONE)
            if abs(i)<5:
                b.set(a,68,v,'polished_diorite')
                b.set(a,68,v-s,EDGE)
                continue
            b.set(a,69,v,EDGE)
            b.set(a,70,v,'polished_andesite_slab')
            if abs(i) in (5,20):
                b.set(a,70,v,'polished_diorite')
            if abs(i)==5:
                b.set(a,69,v-s,'polished_diorite_slab')
    # 北口接北正阶。石沿内一条过道，向东经夹道通堂东七间。
    for j in range(-55,-31):
        b.fill(x-2,67,z+j,x+2,67,z+j,'dirt')
        b.fill(x-2,68,z+j,x+2,68,z+j,PAVE if j not in (-53,-52,-32) else EDGE)
        for i in (-3,3):
            b.set(x+i,68,z+j,'gravel' if j not in (-53,-52) else EDGE)
    b.fill(x-2,68,z-31,x+23,68,z-31,EDGE)
    b.fill(x+23,68,z-31,x+23,68,z-29,EDGE)
    # 南屋前沿横线回到正路。南屋间数仍从旧稿，不把临山七间解作已知值房。
    for j in range(45,54):
        b.fill(x-4,68,z+j,x+1,68,z+j,PAVE if j<52 else EDGE)
    b.fill(x-20,68,z+47,x-4,68,z+47,'gravel')
    # 过口处石脚接台基。正南阶和七间夹道之间旧路在东口折转，两山各留三格。
    for a in (x-20,x+20):
        b.fill(a,67,z+29,a,67,z+31,STONE)
        b.fill(a,68,z+29,a,68,z+31,EDGE)
        b.set(a,68,z+30,PAVE)
        b.fill(a-1,68,z+30,a+1,68,z+30,PAVE)
    # 西横路上承石，南侧顺压顶转回正口。只接旧脚，不从短线起一座门楼。
    for a in (x-21,x-20,x-19):
        b.set(a,68,z+47,PAVE)
    # 移去孤亭后，稳住西北斜岸既有路肩的草土。只限原干地，不延铺至水口。
    for d in range(-13,19):
        a=x-16-(2*d+1)//3
        b.land(a-1,z-64+d,a+1,z-64+d)
    b.land(x-27,z-45,x-25,z-40)

def guanlan_back_row(b,x,z):
    """样1203堂东窄列八道横线。取七开间，延至堂前后金柱附近。
    朝向、双面门窗、隔断和坐具仅表现临山小屋，不给专职用途。
    """
    a=x+33
    # 山脚原路穿过旧短屋的南端。由两侧夹道绕至南山墙外再会合。
    b.land(a-6,z-24,a+6,z+24)
    for k in (-1,1):
        for d in (5,6):
            u=a+k*d
            b.fill(u,68,z-23,u,68,z+24,PAVE if d==5 else 'gravel')
            b.fill(u,69,z-23,u,72,z+24,'air')
    for j in (-23,23):
        b.fill(a-6,68,z+j-1,a+6,68,z+j+1,'gravel')
        b.fill(a-6,69,z+j-1,a+6,72,z+j+1,'air')
    b.fill(a-5,68,z-23,a+5,68,z-23,PAVE)
    b.fill(a-5,68,z+23,a+5,68,z+23,PAVE)
    # 北侧门旧通路东接山脚一格高的散石。只在高差处嵌两格踏石，山道位置为推拟。
    for j in (-7,-6):
        b.set(a+7,68,z+j,'andesite')
        b.set(a+7,69,z+j,'andesite_stairs[facing=east]')
    # 尽间窗间可坐，纵向过道通两端。退去旧式样默认的炉灶、桶与工作台。
    hall(b,a,69,z,43,7,7,1,'gable','gray','service','w',1,7,2,interior=False)
    for k in (-1,1):
        u=a+3*k
        face='east' if k<0 else 'west'
        b.fill(u,70,z-8,u,73,z-6,'air')
        b.fill(a+k*5,69,z-8,a+k*5,69,z-6,'stone_brick_stairs[facing='+face+']')
        # 原横穿路保留在北侧次间。两门留开，下有门槛，上短横披。
        for j in (-7,0):
            span=2 if j else 3
            for p in (-span,span):
                if j+p!=-9:  # 次间北侧沿用原柱，保留柱础。
                    b.fill(u,70,z+j+p,u,74,z+j+p,'stripped_spruce_log')
            b.fill(u,74,z+j-span+1,u,74,z+j+span-1,'dark_oak_fence')
            b.fill(u,75,z+j-span,u,75,z+j+span,'dark_oak_log[axis=z]')
            b.fill(u,69,z+j-span+1,u,69,z+j+span-1,'stripped_spruce_log[axis=z]')
        # 沿尽间的窗脚设坐沿，后退到梁下再分出小间。中留三格净宽。
        for end in (-1,1):
            c=z+end*15
            t=a+2*k
            b.fill(t,70,c,t,74,c,'stripped_spruce_log')
            b.fill(t,72,c,t,73,c,'dark_oak_fence')
            b.set(t,71,c,'dark_oak_log[axis=x]')
            b.fill(t,70,c+2*end,t,70,c+4*end,'spruce_slab')
            b.fill(u,71,c+2*end,u,73,c+4*end,GLASS)
            b.set(u,72,c+3*end,'spruce_fence')
    for k in (-15,15):
        b.fill(a-2,75,z+k,a+2,75,z+k,'dark_oak_log[axis=x]')
        b.fill(a-1,74,z+k,a+1,74,z+k,'dark_oak_trapdoor[half=top]')
    for j in (-12,0,12):
        b.fill(a-3,75,z+j,a+3,75,z+j,'dark_oak_log[axis=x]')
        for k in (-1,1):
            b.set(a+k*2,74,z+j,'spruce_stairs[half=top,facing='+('west' if k<0 else 'east')+']')
        b.set(a,74,z+j,LAMP)

    # 横缝按七开间的八排柱逐跨落梁，端间两道已有槅架。
    # 院后排房的通门沿旧稿，梁下矮隔只作分间提示，不指定值宿或供奉。
    for j in (-9,-3,3,9):
        b.fill(a-3,75,z+j,a+3,75,z+j,'dark_oak_log[axis=x]')
        for s in (-1,1):
            u=a+s*3
            b.set(u,70,z+j,'polished_andesite')
            b.fill(u,71,z+j,u,74,z+j,'stripped_spruce_log')
            b.set(u-s,74,z+j,'spruce_stairs[half=top,facing='+('west' if s<0 else 'east')+']')
            if j in (-9,9):
                b.set(u-s,70,z+j,'spruce_planks')
                b.set(u-s,71,z+j,'spruce_slab')
    # 前后尽间搁栅与门上横枋同向。取厅面看得见的直棂，不设神龛。
    for j in (-15,15):
        for s in (-1,1):
            u=a+3*s
            b.set(u,70,z+j,'polished_andesite')
            b.fill(u,71,z+j,u,74,z+j,'stripped_spruce_log')
            b.set(u,75,z+j,'dark_oak_log[axis=x]')

    # 样1203东排八线。通用屋架把明间放宽到八格，柱线曾改为六格，
    # 上架和檐托还在正负四格。移到正负三格，不消掉次间门框或三道吊灯枋。
    for side in (-1,1):
        prev,c=z+4*side,z+3*side
        b.fill(a-2,75,prev,a+2,75,prev,'air')
        b.fill(a-1,76,prev,a+1,76,prev,'air')
        b.fill(a-1,76,c,a+1,76,c,'dark_oak_log[axis=x]')
        b.set(a,76,c,'stripped_spruce_log')
        for k in (-1,1):
            u=a+3*k
            b.set(u,70,prev,'stone_bricks')
            b.fill(u,71,prev,u,74,prev,'spruce_planks')
            b.set(u,75,prev,'dark_oak_log[axis=z]')
            # 移动托头与两端斜木，压住梁头。夹道下仍有完整净空。
            v=u+k
            b.set(v,74,prev,'air')
            b.set(v,74,c,'dark_oak_stairs[facing='+('east' if k<0 else 'west')+',half=top]')
            b.set(v,75,z+5*side,'air')
            b.set(v,75,c,'spruce_planks')
            for d in (-1,1):
                b.set(v,75,c+d,'dark_oak_stairs[facing='+('south' if d<0 else 'north')+',half=top]')


def guanlan_east_returns_158(b):
    """样1203、故宫书00005462。堂与后排房之间，两端各有一线横收。
    借台明折接廊柱，低处沿原夹道留通口。墙身、枋高和收檐均推拟。
    """
    for z in (1627,1670):
        # 北头齐排房山端，贴廊柱侧面。南头随图线略出山面，就台沿接原柱。
        for x in range(3244 if z==1627 else 3245,3247):
            b.set(x,72,z,'smooth_stone')
            if x<3246:
                b.fill(x,73,z,x,74,z,WHITE)
            else:
                b.set(x,73,z,'stripped_spruce_log')
            b.set(x,75,z,'deepslate_tiles')
            b.set(x,76,z,'deepslate_tile_slab')
        # 台明较夹道高三格。低侧抱框立在原石脚上，中留两列原路。
        b.set(3249,70,z,'polished_diorite')
        b.fill(3249,71,z,3249,73,z,'stripped_spruce_log')
        b.fill(3247,73,z,3248,73,z,'dark_oak_slab[type=top]')
        b.fill(3246,74,z,3248,74,z,'dark_oak_log[axis=x]')
        b.fill(3247,75,z,3248,75,z,'deepslate_tiles')
        b.set(3247,76,z,'deepslate_tile_slab')
    # 北端用原有檐托、封檐板。南端转一格，抱排房西南角，避开南横路。
    b.set(3250,70,1670,EDGE)
    b.fill(3250,71,1670,3250,73,1670,WHITE)
    b.fill(3249,74,1670,3250,74,1670,'dark_oak_log[axis=x]')
    b.fill(3249,75,1670,3250,75,1670,'deepslate_tiles')
    b.fill(3248,76,1670,3250,76,1670,'deepslate_tile_slab')


def guanlan_wharf(b):
    """堂西原有周廊与水阶。九柱朝湖出短挑。沿旧石岸逐级接通，水口与水底不变。"""
    # 图73的台阶画在正南、正北。西侧沿用旧泊岸推定，不将正阶移来。
    for i,y in ((3186,66),(3188,67),(3190,68),(3191,69),(3195,71)):
        b.fill(i,y,1645,i,y,1651,'andesite_stairs[facing=east]')
    # 登廊前两列整平石下旧有草土。按既有阶帮收头，过道与柱下的分向处齐平。
    # 西水阶在踏勘图上无定位，仍循原来的起讫和标高，不向湖面外推。
    for j in range(1644,1653):
        b.fill(3192,68,j,3193,68,j,STONE)
        if j in (1644,1652):
            b.fill(3192,69,j,3193,69,j,'polished_diorite')
            continue
        b.set(3194,70,j,'andesite_stairs[facing=east]')
        if j in (1645,1651):
            b.set(3193,69,j,'polished_andesite')
        if j==1648:
            b.fill(3192,69,j,3193,69,j,'polished_diorite')
        b.set(3196,71,j,'polished_diorite' if j==1648 else 'polished_andesite')
    # 南肩顺岸的两级碎石接回石路。保留三格宽中的两格南北通行。
    for j,i in ((1659,3189),(1660,3188)):
        b.land(3182,j,i-1,j,67)
        b.set(i,68,j,'andesite_stairs[facing=east]')
        b.set(3191,69,j,'stone_brick_stairs[facing=east]')
    # 图73从北到南两角、两山柱缝及三卷的各中缝，廊下一线留开。
    for j in (1622,1626,1633,1641,1648,1655,1662,1670,1674):
        b.set(3196,78,j,'stripped_dark_oak_log')
        b.fill(3195,79,j,3197,79,j,'dark_oak_log[axis=x]')
        b.set(3195,78,j,'dark_oak_stairs[facing=east,half=top]')
        b.set(3195,79,j,'oxidized_cut_copper')
        b.set(3196,79,j,JADE)
        for k in (-1,1):
            b.set(3196,78,j+k,'warped_stairs[half=top,facing='+('north' if k>0 else 'south')+']')
    # 样1203南端房列受图签遮挡，保留原位置和用房推定。只将现有书格退到实墙下。
    b.fill(3205,70,1685,3205,72,1686,'air')
    b.fill(3205,70,1684,3205,72,1684,'stripped_dark_oak_log')
    b.fill(3205,73,1682,3205,73,1684,'dark_oak_slab')
    b.fill(3205,70,1685,3205,70,1687,'spruce_slab')
    b.fill(3205,70,1688,3205,71,1688,'stripped_spruce_log')


def jiexiu_bridge_toe(b):
    # 接秀山房南口。样1196、1203取山脚与斜口关系，绢本、画谱取绕石转折。
    # 南岸保留原有两层地表。低坡上沿只锁第53版已有干地等高段，防止踏石抬高邻土。
    for z,west,east in ((1780,3175,3182),(1781,3175,3183),(1782,3175,3176)):
        b.land(west,z,east,z,67)
    b.land(3179,1782,3185,1782,67)
    b.land(3183,1780,3184,1780,66)
    b.land(3184,1781,3184,1781,66)
    # 定住原观桥点及岸石。指定地面后自动散石可能退掉，仍按原格覆回。
    for z,west,y,states in (
            (1780,3179,67,'mossy_cobblestone tuff moss_block tuff'),
            (1780,3183,66,'andesite cobblestone'),
            (1781,3180,67,'tuff andesite andesite stone'),
            (1781,3184,66,'cobblestone'),
            (1782,3182,67,'andesite tuff moss_block')):
        for i,state in enumerate(states.split()):
            b.set(west+i,y,z,state)
    # 切高岸内肩半级，不向水里垫台。低侧石根仍与土坡齐平。
    for z in (1781,1782):
        b.set(3174,67,z,'tuff')
        b.set(3174,68,z,'andesite_slab')
        b.set(3175,67,z,'andesite' if z==1781 else 'tuff')
    b.set(3173,68,1781,'andesite')
    b.set(3176,67,1781,'gravel')
    # 亭台东南角旧边石内收半级。只改原台投影内的踏口，不向水边推台。
    # 南阶中、西两格仍正下，东格放平半级，供贴岸侧转。做法、尺度均推拟。
    for x,rock in ((3173,'andesite'),(3174,'tuff'),(3175,'andesite')):
        b.set(x,68,1736,rock)
    b.set(3175,69,1736,'stone_brick_slab')
    b.set(3176,68,1735,'tuff')
    b.set(3177,68,1735,'andesite')
    b.set(3177,69,1735,'smooth_stone_slab')
    # 水粉本亭下见断续岸石。避开正踏前高一格的陆舌，低石随原岸内折。
    for z,west,states in ((1737,3173,'tuff'),(1737,3175,'andesite andesite tuff'),
                          (1738,3173,'andesite mossy_cobblestone stone')):
        rocks=states.split()
        b.land(west,z,west+len(rocks)-1,z,67)
        for i,rock in enumerate(rocks):
            b.set(west+i,67,z,rock)


def jiexiu_south_crossing(b):
    """南口桥见样1203及样1196。沿原轴和桥下净高补木踏，不推定清代坡度。"""
    # 保留各排板和原桩。只在六处高差较低的一侧覆半级，避开斜向错出的栏脚。
    for j,y in ((2,69),(6,70),(12,71),(27,71),(33,70),(37,69)):
        a=3198-round(30*j/39)
        z=1741+j
        for x in range(a-2,a+3):
            if b.get(x,y-1,z)=='spruce_planks' and b.get(x,y,z)=='air':
                b.set(x,y,z,'spruce_slab')
    # 早画可见水中细脚。中间三排桩在水线处原有各一格砖，改同桩身直木。
    # 两端埋在陆地的原基础、岸线、承梁及桩底均不改。
    for x,z in ((3190,1751),(3183,1761),(3176,1770)):
        for a in (x-3,x+3):
            b.set(a,65,z,'stripped_dark_oak_log')
    # 北口用旧路末排承板。南端只在桥脚自身改木枕，与原有平草坪平接。
    for i in range(-2,3):
        b.set(3198+i,68,1740,EDGE if abs(i)<2 else 'polished_andesite')
        b.set(3168+i,68,1780,'stripped_spruce_log[axis=x]' if abs(i)==2 else 'dark_oak_planks')
        if abs(i)==2:
            b.set(3198+i,68,1739,'andesite')


def jiexiu_rail_returns(b):
    """南口斜桥。只在原栏投影内接边枋和朱栏，不作别有洞天南溪的腰桥。"""
    # 南岸从东侧低鞍经原立石入桥。只在既有安山岩上放半级，不动旧观桥点。
    b.set(3182, 68, 1782, 'andesite_slab')
    # 样1203、1196均见斜口。平段、斜段及侧脚参画谱，接头作法推拟。
    # 逐排随旧桥板找错开的外角。首尾埋土的板下不添木，不降现有边枋底。
    for j in range(4, 35):
        z = 1741 + j
        x = 3198 - round(30*j/39)
        u = 3198 - round(30*(j+1)/39)
        if u == x:
            continue
        for a, v in ((u-3, z), (x+3, z+1)):
            if (a, v) in ((3191, 1745), (3175, 1776)):
                continue
            for y in (71, 70, 69):
                if b.get(a, y, v) == 'mangrove_planks' and b.get(a, y-1, v) is None:
                    b.set(a, y-1, v, 'dark_oak_slab[type=top]')
                    break

    # 六处变坡，低栏仅连到上一级面板。低侧起短柱接高侧横栏，保留原桩头。
    for x, y, z, dz in ((3196,69,1743,0), (3193,70,1747,0), (3189,71,1753,0),
                        (3177,71,1767,1), (3173,70,1774,0), (3170,69,1778,0)):
        for u, v in ((x-3, z), (x+3+dz, z+dz)):
            b.set(u, y+1, v, FENCE)


def jiexiu_foothill_132(b):
    """南折附屋以南、观澜堂北院以北的独立小屋。河图中间向东短出，名、屋面与门向待考。"""
    x,z=3242,1573
    # 山肩已有约三格起伏。用小台收四边，高处不砍坡，檐下仍能从前路入内。
    for i in range(x-5,x+6):
        for j in range(z-8,z+9):
            b.fill(i,68,j,i,70,j,'andesite' if i in (x-5,x+5) else STONE)
    roll(b,x,z,73,7,4,3,[],transverse=True,tall=7)
    # 西阶落在原岸路东边。既有榆荫下看向正间，保留低路通往南楼。
    for i in range(3231,3237):
        h=68+min(4,i-3231)
        for j in range(z-2,z+3):
            b.fill(i,68,j,i,h,j,STONE)
            b.set(i,h,j,EDGE if abs(j-z)==2 else PAVE)
            if 3232<=i<=3235:
                b.set(i,h,j,'andesite_stairs[facing=east]' if abs(j-z)<2 else 'polished_diorite')
            if abs(j-z)==2 and i in (3232,3235):b.set(i,h+1,j,'polished_andesite_slab')
            b.fill(i,h+2,j,i,76,j,'air')
    # 图上东凸比正身窄，作中开小抱厦。檐口低于卷棚，南面下坡，不把阶道接到山顶。
    for i in range(3247,3252):
        for j in range(z-3,z+4):
            b.fill(i,68,j,i,71,j,STONE)
            b.set(i,72,j,EDGE if i==3251 or abs(j-z)==3 else PAVE)
    for s in (-1,1):
        j=z+s*3
        b.set(3250,73,j,'polished_diorite')
        b.fill(3250,74,j,3250,76,j,RED)
        b.set(3250,77,j,JADE)
        b.fill(3247,78,j,3251,78,j,'dark_oak_log[axis=x]')
        b.set(3249,77,j,'dark_oak_stairs[facing=east,half=top]')
        b.set(3250,77,j-s,'dark_oak_stairs[facing='+('north' if s<0 else 'south')+',half=top]')
    b.fill(3250,78,z-2,3250,78,z+2,'dark_oak_log[axis=z]')
    b.fill(3250,73,z-2,3250,73,z+2,'dark_oak_slab')
    b.fill(3247,73,z-3,3249,73,z-3,'spruce_slab')
    for i in range(3247,3253):
        for j in range(z-4,z+5):
            h=79+(i<3250)
            b.set(i,h,j,'deepslate_tile_slab' if i in (3249,3252) else 'deepslate_tiles')
            if i<3250:b.set(i,h-1,j,'dark_oak_planks')
    for j in (1577,1578,1579,1580):
        h=72-(j>=1578)-(j>=1580)
        for i in (3248,3249,3250):
            b.fill(i,68,j,i,h,j,'andesite')
            b.set(i,h,j,'andesite_stairs[facing=north]' if j in (1577,1579) else EDGE)
    # 山脚原地自东向西落两格。顺南出口转落，不以整片平土接院。
    for i in (3248,3249):
        for j in range(1581,1588):
            h=70
            b.fill(i,68,j,i,h,j,'andesite')
            b.set(i,h,j,PAVE)
    for j in (1582,1583):
        for i in (3250,3251):
            h=70-(i==3251)
            b.fill(i,68,j,i,h,j,'stone')
            b.set(i,h,j,'andesite_stairs[facing=west]')
    for j in (1587,1588):
        for i in range(3242,3248):
            h=70 if i>=3246 else 69 if i>=3244 else 68
            b.fill(i,68,j,i,h,j,'andesite')
            b.set(i,h,j,'andesite_stairs[facing=east]' if i in (3244,3246) else PAVE)
    # 室内次间篦扇、木槛与坐凳，留明间通廊。夜灯挂在木枋下。
    for s in (-1,1):
        j=z+5*s
        b.fill(x-2,73,j+s,x+2,73,j+s,'spruce_slab')
        for i in (x-2,x+2):
            b.fill(i,73,j,i,76,j,'stripped_spruce_log')
            b.set(i,77,j,'dark_oak_planks')
        b.fill(x-2,78,j,x+2,78,j,'dark_oak_log[axis=x]')
        b.fill(x-1,77,j,x+1,77,j,'dark_oak_fence')
        b.fill(x,79,z+2*s,x,79,j,'dark_oak_log[axis=z]')
        b.set(x,78,z+3*s,LAMP)


def guanlan_north_wall_132(b):
    """样1203北院三边细线。沿原石脚起单墙，北扁框取中门，两胁过道保持畅通。"""
    def panel(i,j):
        if b.get(i,70,j)=='polished_andesite_slab':
            b.set(i,70,j,EDGE)
        b.fill(i,71,j,i,72,j,WHITE)
        b.set(i,73,j,'deepslate_tiles')
        b.set(i,74,j,'deepslate_tile_slab')
    for i in range(3200,3241):
        if abs(i-3220)>=5:panel(i,1595)
    for i in (3200,3240):
        for j in range(1596,1617):panel(i,j)
        # 两山原踏道保持敞开，短枋挑至后廊柱外，台面上不补柱。
        b.fill(i,71,1616,i,75,1616,'stripped_spruce_log')
        b.fill(i,76,1616,i,76,1621,'dark_oak_log[axis=z]')
        b.fill(i,77,1616,i,77,1621,'deepslate_tile_slab')
        b.set(i,75,1617,'dark_oak_stairs[half=top,facing=north]')
        b.set(i,75,1621,'dark_oak_stairs[half=top,facing=south]')
        b.set(i,75,1615,'dark_oak_log[axis=z]')
        b.set(i,74,1615,'deepslate_tiles')
    # 九格原口全部保留，端部加门枕，门罩过梁置于路上五格。
    for s in (-1,1):
        i=3220+s*5
        b.fill(i,71,1595,i,73,1595,'stripped_spruce_log')
        b.set(i,73,1595,JADE)
        b.set(i-s,73,1595,'dark_oak_stairs[half=top,facing='+('west' if s<0 else 'east')+']')
        b.fill(i,74,1594,i,74,1596,'dark_oak_log[axis=z]')
    for i in range(3214,3227):
        for j in range(1594,1597):
            if j==1595:
                b.set(i,74,j,'dark_oak_log[axis=x]')
                b.set(i,75,j,'deepslate_tiles')
                b.set(i,76,j,'polished_deepslate_slab')
            else:
                b.set(i,75,j,'deepslate_tile_slab')
    b.fill(3216,73,1595,3224,73,1595,'dark_prismarine_slab[type=top]')


def guanlan_south_wall_143(b):
    """样1203图42南院的三面单线及中央扁框。只在旧石脚上接墙。
    墙高、门罩与北院相参，西侧及两山的通口从现路，不据此定门名。
    """
    def panel(x,z):
        if b.get(x,70,z)=='polished_andesite_slab':
            b.set(x,70,z,EDGE)
        b.fill(x,71,z,x,72,z,WHITE)
        b.set(x,73,z,'deepslate_tiles')
        b.set(x,74,z,'deepslate_tile_slab')

    # 南横墙折回堂身。两端抱柱与原檐柱之间架短枋，底下仍是三格横路。
    for x in (3200,3240):
        for z in range(1680,1701):
            if x==3200 and 1694<=z<=1696:
                continue
            panel(x,z)
        b.fill(x,71,1680,x,75,1680,'stripped_spruce_log')
        b.fill(x,76,1675,x,76,1680,'dark_oak_log[axis=z]')
        b.fill(x,77,1675,x,77,1680,'deepslate_tile_slab')
        b.set(x,75,1675,'dark_oak_stairs[half=top,facing=north]')
        b.set(x,75,1679,'dark_oak_stairs[half=top,facing=south]')
        b.set(x,75,1681,'dark_oak_log[axis=z]')
        b.set(x,74,1681,'deepslate_tiles')
    for x in range(3200,3241):
        if abs(x-3220)>=5:
            panel(x,1701)

    # 西路接湖岸。签下墙线未明，沿两端旧门枕收口，不另出门楼。
    for z in (1693,1697):
        b.fill(3200,71,z,3200,73,z,'stripped_spruce_log')
    b.fill(3200,73,1694,3200,73,1696,'dark_oak_log[axis=z]')
    b.fill(3200,74,1693,3200,74,1697,'deepslate_tile_slab')

    # 正中短框取通门。九列均保留，低檐只挑出一格，不下门槛。
    for x in (3215,3225):
        b.fill(x,71,1701,x,72,1701,'stripped_spruce_log')
        b.set(x,73,1701,JADE)
        b.fill(x,74,1700,x,74,1702,'dark_oak_log[axis=z]')
    b.fill(3216,73,1701,3224,73,1701,'dark_prismarine_slab[type=top]')
    b.fill(3214,74,1701,3226,74,1701,'dark_oak_log[axis=x]')
    b.fill(3214,75,1701,3226,75,1701,'deepslate_tiles')
    b.fill(3214,76,1701,3226,76,1701,'polished_deepslate_slab')
    for z in (1700,1702):
        b.fill(3214,75,z,3226,75,z,'deepslate_tile_slab')


def jiexiu(b):
    passage(b,[(874,613),(870,622),(867,633),(873,641),(875,650),
               (876,669),(878,679),(878,689),(879,701),(870,713),
               (863,719),(863.5,723.25)],2)
    # 北组楼轩顺堤高下错开。临湖挑台、漏窗游墙与两层藏书楼。
    villa(b,867.5,641.5,23,11,'w','xie',3,'study',2,base=2,height=8)
    x,z=P(869,653)
    pier(b,x,z,10,32,68,foot=64)
    b.fill(x-7,68,z-31,x+10,68,z+31,PAVE)
    rail(b,x-10,z-30,x-10,z-8,69)
    rail(b,x-10,z+8,x-10,z+30,69)
    quay(b,866.5,653,'w',4)
    villa(b,874,652,23,11,'w','juan',3,'study')
    villa(b,869,662,19,13,'w','xie',3,'garden',2,height=7)
    jiexiu_walk(b)
    jiexiu_landing(b)
    # 两楼檐灯正上方以整木挑头锚固，避开倒挂踏步的空角。
    jiexiu_north_eaves(b)
    jiexiu_south_lights(b)
    jiexiu_gallery_edges(b)
    jiexiu_middle(b)
    jiexiu_turns(b)
    link(b,[(870,665),(870,670),(872,670)],width=3)
    villa(b,873,673,21,13,'w','juan',3,'garden')
    jiexiu_south_return(b)
    jiexiu_paired_lights_144(b)
    jiexiu_north_return_154(b)
    jiexiu_east_leaves_162(b)
    jiexiu_rear_windows_184(b)
    for u,v in ((873,644),(873,658),(870,681),(875,687)):
        tree(b,u,v,14,'pine' if u%2 else 'elm')
    for u,v,rx,rz,h in ((883,635,23,62,14),(887,655,18,54,17),
                          (887,681,17,62,15),(883,701,17,38,10)):
        bank(b,u,v,rx,rz,h)
    jiexiu_saddle(b)
    jiexiu_pass_steps(b)
    jiexiu_pass_stones_137(b)
    # 三卷大殿观澜堂。图73南向，五开间、六进深柱网，后东侧佛堂。
    x,z=P(869,700)
    # 042-11-2 三进深各二丈三尺六寸，东西五间六丈一尺，周廊深六尺。
    b.land(x-26,z-28,x+26,z+28)
    pier(b,x,z,26,28,69,foot=64)
    roll(b,x,z,72,24,26,5,[-7,7],tall=9,surround=(20,22))
    # 样042-11-2 南北明间净踏约七格，台边外出约四格。
    # 台明高三尺。两向均在台边以外落四个半格，图上更细的级线合并。
    for j in (-1,1):
        for n in range(5):
            a=z+j*(28+n)
            h=71-n//2
            b.fill(x-4,68,a,x+4,h,a,EDGE)
            if n%2:
                b.fill(x-3,h,a,x+3,h,a,'polished_andesite_slab')
            for side in (-4,4):
                b.set(x+side,h,a,'polished_diorite')
                if n in (0,2):
                    b.set(x+side,h+1,a,'polished_andesite_slab')
        # 阶前石脚接院路。南侧接现有南屋，北侧向下半级过渡。两翼至院内侧收头。
        if j<0:
            b.fill(x-4,69,z-33,x+4,69,z-33,'polished_andesite_slab')
        for side in (-1,1):
            b.fill(x+side*5,69,z+29*j,x+side*18,69,z+29*j,EDGE)
            b.set(x+side*19,69,z+29*j,'polished_andesite_slab')
            b.fill(x+side*5,69,z+30*j,x+side*18,69,z+30*j,'polished_andesite_slab')
            b.fill(x+side*5,68,z+31*j,x+side*5,69,z+31*j,STONE)
            b.set(x+side*5,69,z+31*j,'polished_andesite_slab')
    shutter_bay(b,x-4,72,z-7,1,0,8,6)
    guanlan_sashes(b,x,z)
    guanlan_inner(b,x,z)
    guanlan_shrine(b,x+16,z-22)
    seat(b,x,72,z-5,3)
    b.fill(x-2,72,z,x+2,72,z+13,'light_gray_carpet')
    for s in (-1,1):
        # 前卷纵向栏杆罩，中卷两侧槛窗及落地罩，东梢顺山床。
        a=x+s*12
        b.fill(a,78,z-6,a,78,z+21,'dark_oak_planks')
        b.fill(a,72,z,a,77,z,'stripped_mangrove_log')
        b.fill(a,77,z+8,a,77,z+21,'dark_oak_fence')
        for k in (8,9,10,19,20,21):
            b.fill(a,72,z+k,a,76,z+k,'dark_oak_fence')
        shutter_bay(b,a,72,z,0,1,7,6)
        shutter_bay(b,x+(12 if s>0 else -20),72,z+7,1,0,8,6)
        # 图73中卷两梢沿中缝均见两端短线，正中可过。原横案压在开口上。
        # 向里一缝后半为落地罩，前半仍是槛窗。中缝扇样与色彩取意。
        for k in (-3,-2,2,3):
            t=x+s*(16+k)
            b.fill(t,72,z,t,77,z,BEAM)
            b.fill(t,74,z,t,76,z,'dark_oak_fence' if abs(k)==2 else GLASS)
            b.set(t,73,z,'stripped_dark_oak_log[axis=x]')
        b.fill(x+13*s,78,z,x+19*s,78,z,'dark_oak_log[axis=x]')
        # 落地罩宽一丈五寸，借用两端柱身，净留六格。
        for j in (-7,0):
            b.set(a,75,z+j,'oxidized_cut_copper')
            b.set(a,77,z+j+(1 if j==-7 else -1),
                  'dark_oak_stairs[half=top,facing='+('north' if j==-7 else 'south')+']')
        b.fill(a,78,z-6,a,78,z-1,'dark_oak_log[axis=z]')
    # 西窗内贴边的小长方只表示低平面，未知其用途。让出中缝口。
    b.fill(x-19,72,z+1,x-18,72,z+6,'dark_oak_slab[type=top]')
    b.set(x-18,72,z+1,'stripped_dark_oak_log')
    b.set(x-18,72,z+6,'stripped_dark_oak_log')
    # 样042-11-2前卷东梢顺山床，图从前内柱缝直到前金柱缝。
    # 山面向内约三格。中段保留两床位，两端留低木沿，开启南半支摘窗。
    b.fill(x+17,72,z+8,x+19,72,z+21,'dark_oak_slab[type=top]')
    b.fill(x+17,73,z+9,x+19,73,z+20,'cyan_carpet')
    for j in (8,21):
        b.fill(x+17,72,z+j,x+19,72,z+j,'stripped_dark_oak_log[axis=x]')
        b.fill(x+17,73,z+j,x+19,73,z+j,BEAM)
        b.set(x+18,73,z+j,'cut_copper')
        b.set(x+19,74,z+j,'stripped_spruce_log[axis=x]')
        b.set(x+18,74,z+j,'dark_oak_slab')
    for j in (9,14,15,20):
        b.set(x+17,72,z+j,'stripped_dark_oak_log')
        b.fill(x+17,73,z+j,x+19,73,z+j,'white_carpet' if j in (9,20) else 'light_blue_carpet')
    for j in (10,11):
        b.set(x+19,73,z+j,'dark_oak_trapdoor[open=true,facing=west]')
    # 第570册第95页载堂内紫檀与镶嵌。主要收在前卷两侧罩、座床背和西间。
    for s in (-1,1):
        a=x+s*12
        b.fill(a,78,z+7,a,78,z+22,'dark_oak_log[axis=z]')
        # 图73两罩端头的方点不齐。西罩与座床外沿对齐，东罩两端各向内一格。
        left,right=(10,19) if s<0 else (11,18)
        for j in (left,right):
            b.fill(a,72,z+j,a,77,z+j,'stripped_dark_oak_log')
            b.set(a,73,z+j,'warped_planks')
            b.set(a,77,z+j+(1 if j==left else -1),'dark_oak_stairs[half=top,facing='+('north' if j==left else 'south')+']')
        for j in (8,21):
            b.fill(a,73,z+j,a,77,z+j,BEAM)
            b.set(a,76,z+j,'oxidized_cut_copper')
        for j in (left,14,15,right):
            b.set(a,78,z+j,'chiseled_sandstone' if j in (14,15) else 'cut_copper')
        # 罩内两灯为夜行推设，沿原有嵌板落木托，不占窗前视线。
        b.set(a,77,z+14,'stripped_dark_oak_log[axis=z]')
        b.set(a,76,z+14,LAMP)
        b.fill(x+3*s,72,z-6,x+3*s,77,z-6,'dark_oak_log')
        b.set(x+3*s,75,z-6,'warped_planks')
    b.fill(x-2,74,z-6,x+2,76,z-6,'dark_oak_planks')
    b.fill(x-1,74,z-6,x+1,76,z-6,'warped_planks')
    b.set(x,75,z-6,'yellow_glazed_terracotta')
    b.fill(x-3,77,z-6,x+3,77,z-6,'dark_oak_slab')
    # 顺山床中间嵌可用的床位，沿墙外侧留榻沿。
    for i in (17,18):
        b.fill(x+i,72,z+12,x+i,73,z+13,'air')
        b.set(x+i,72,z+12,'cyan_bed[facing=north,part=head]')
        b.set(x+i,72,z+13,'cyan_bed[facing=north,part=foot]')
    tablet(b,x,79,z+26,'觀瀾堂')
    mark(b,'接秀山房·观澜堂',x,72,z+14)
    guanlan_west(b,x,z)
    # Y68 以下挖空不参加合成。沿旧石阶退入岸脚，最末一级前开五格水。
    b.water(3178,1644,3189,1652)
    quay(b,861.75,700,'w',3)
    # 西水阶直砌石帮，两肩顺阶收口，形制推拟。图71属云锦斋。
    for s in (-1,1):
        for j in range(6):
            a=3184+j
            c=1648+s*4
            y=66+j//2
            b.set(a,y,c,'polished_diorite')
            b.fill(a,64,c+s,a,67,c+s,'stone')
            b.set(a,68,c+s,'andesite' if j<3 else PAVE)
        for i,k,h in ((3180,4,65),(3181,4,66),(3182,5,67),(3183,4,67)):
            c=1648+s*k
            b.fill(i,61,c,i,h,c,'andesite' if (i+s)%3 else 'tuff')
        b.fill(3190,68,1648+s*4,3190,69,1648+s*4,'polished_diorite')
        b.set(3190,70,1648+s*4,'smooth_stone_slab')
    villa(b,868,709.5,25,11,'s','juan',3,'study')
    guanlan_back_row(b,x,z)
    guanlan_wharf(b)
    guanlan_courts(b,x,z)
    jiexiu_foothill_132(b)
    guanlan_north_wall_132(b)
    guanlan_south_wall_143(b)
    guanlan_east_returns_158(b)
    pavilion(b,*at(857.5,720.5),9,6)
    tree(b,862,713,16,'pine')
    bridge(b,(863.5,723.25),(856,733),'wood',3,3)
    jiexiu_south_crossing(b)
    jiexiu_bridge_toe(b)
    jiexiu_rail_returns(b)


def crooked_landing(b):
    """样043-2、样1196和样1203的过溪线。斜趋东南，接岩水澄华前西侧。
    折数参图77、78研究复原，五格含栏，中间三格通行。先并桥面再立栏。
    """
    path = [(3144,1878),(3144,1890),(3150,1890),(3150,1901),(3156,1901),
            (3156,1912),(3149,1912),(3149,1921),(3157,1921),(3157,1931)]
    # 图76北岸石线在东小屋前陡折向北。沿贴岸木跨的外侧放水，避免岸脚
    # 随桥面生成断续土埂。阁、舫两个取景点所在的低岸保留。
    for left,right,j in ((3138,3139,1896),(3140,3140,1892),(3141,3141,1887),
                         (3142,3146,1879),(3147,3149,1882),(3150,3152,1884),
                         (3153,3156,1886),(3157,3161,1888),(3162,3167,1890)):
        b.water(left,j,right,1905)
    # 桥南填基只限两头。桥下水面连续，南面旧引路的一段仍取干岸。
    b.water(3133,1906,3163,1929)
    b.water(3134,1930,3158,1930)
    b.water(3136,1931,3140,1933)
    deck = set()
    piles = set()
    for (x,z),(a,c) in zip(path,path[1:]):
        x0,x1=min(x,a)-2,max(x,a)+2
        z0,z1=min(z,c)-2,max(z,c)+2
        b.water(x0,max(z0,path[0][1]+1),x1,min(z1,path[-1][1]-1))
        for i in range(x0,x1+1):
            for j in range(z0,z1+1):
                deck.add((i,j))
    for i,(x,z) in enumerate(path[1:-1],1):
        u,v=path[i-1]
        a,c=path[i+1]
        # 折角外侧点桩，内湾保持净空。
        h=x+2*((x>u or x>a)-(x<u or x<a))
        k=z+2*((z>v or z>c)-(z<v or z<c))
        piles.add((h,k))
    # 中跨梁底让三格空，折角桩和两岸的标高均不改。
    crest=(path[4][1]+path[5][1])//2
    for x,z in sorted(deck):
        near = any((x+i,z+j) not in deck for i,j in ((1,0),(-1,0),(0,1),(0,-1)))
        end = z <= path[0][1] or z >= path[-1][1]
        axial = (x-1,z) not in deck or (x+1,z) not in deck
        beam = 'stripped_spruce_log[axis=z]' if axial else 'stripped_spruce_log[axis=x]'
        lift=abs(z-crest)<=3
        h=69 if lift else 68
        tread=lift and abs(z-crest)==3
        mat='birch_planks'
        if tread:
            b.set(x,h-1,z,beam if near else mat)
            mat='birch_stairs[facing='+('south' if z<crest else 'north')+']'
        b.set(x,h,z,beam if near else mat)
        b.fill(x,h+1,z,x,h+3,z,'air')
        if near and not end:
            if (x,z) in piles:
                b.fill(x,61,z,x,h-1,z,'stripped_dark_oak_log')
                b.set(x,65,z,STONE)
                b.set(x,h+1,z,'polished_diorite')
                b.set(x,h+2,z,'smooth_stone_slab')
            else:
                b.set(x,h+1,z,FENCE)
    # 沿折角桩向桥内托出两短枋。梁端压在桩上，折角以内不加水中排桩。
    # 梁头下到 Y67，避开上拱段，Z1904 至 1908 的通舟孔梁底仍是 Y69。
    for h,k in sorted(piles):
        for u,v,axis in ((1,0,'x'),(0,1,'z')):
            d=1 if (h+u,k+v) in deck else -1
            b.fill(h+u*d,67,k+v*d,h+u*d*4,67,k+v*d*4,
                   'stripped_dark_oak_log[axis='+axis+']')
            face=('west' if d>0 else 'east') if u else ('north' if d>0 else 'south')
            b.set(h+u*d,66,k+v*d,'dark_oak_stairs[half=top,facing='+face+']')
    # 桥门的两端收栏，白石短柱立在桥台轴线上。引板靠岸处不再留木面侧出口。
    for x,z in (path[0],path[-1]):
        for s in (-2,2):
            b.set(x+s,69,z,'polished_diorite')
            b.set(x+s,70,z,'smooth_stone_slab')
    # 南北两处短搭板落地；河心中段留通水跨。
    for i in (0,-1):
        x,z=path[i]
        b.fill(x-2,67,z-1,x+2,67,z+1,'dark_oak_slab[type=top]')
        for s in (-2,2):
            b.fill(x+s,61,z,x+s,67,z,STONE)
    # 图79转折处短白望柱，栏在柱边转向。原有外角水桩不动，
    # 内角望柱落在桥板，梁端只嵌横木，逐折调转铺板方向。
    for i,(x,z) in enumerate(path[1:-1],1):
        u,v=path[i-1]
        a,c=path[i+1]
        dx=(u>x or a>x)-(u<x or a<x)
        dz=(v>z or c>z)-(v<z or c<z)
        # 内凹角取两侧栏端的交点，原来两侧栏端仅隔角相触。
        j,k=x+dx*2,z+dz*2
        floor=69 if abs(k-crest)<=3 else 68
        b.set(j,floor,k,'stripped_spruce_log[axis=x]')
        b.set(j,floor+1,k,'polished_diorite')
        if floor==68:b.set(j,floor+2,k,'smooth_stone_slab') # 高跨近观处用平头柱
        for d in range(-1,2):
            b.set(x+d,68,z,'stripped_birch_log[axis=x]')
            b.set(x,68,z+d,'stripped_birch_log[axis=z]')
        b.set(x,68,z,'spruce_planks')
    # 研究复原图79两道横栏皆收在柱上。中段行舟净空不降，升坡处
    # 将三处仅在端头悬止的栏接入短柱。只到桥面，非据此添水中桩。
    for d in (-1,1):
        a=path[4][0]+2
        b.fill(a,69,crest+d*3,a,70,crest+d*3,'polished_diorite')
    b.set(path[5][0]-2,70,crest+4,'polished_diorite')
    x,z=path[5]
    mark(b,'别有洞天曲桥',x,69,z)


def creek_stone_walk(b):
    """北岸亭、阁和桥头之间的步路。图76只给岸线，细路参研究复原图79。"""
    # 西从方亭南踏下，循坡分几次折向东北，穿过阁前，至东屋山脚上桥。
    # 路心用稍浅的青石，窄边随转弯换向。阁前到低岸留在原来的两级石踏上。
    # 两屋前的石径跨过墙根，自然地形不在散水和前路之间留孤沟。
    b.land(3138,1872,3143,1876,68)
    b.fill(3138,68,1872,3143,68,1872,'polished_andesite')
    ribbon=set()
    joints=((3101,1898),(3105,1898),(3110,1894),(3118,1893),(3124,1890),
            (3128,1886),(3128,1881),(3133,1878),(3138,1877),(3144,1877))
    core=set()
    for (x,z),(a,c) in zip(joints,joints[1:]):
        n=max(abs(a-x),abs(c-z))
        for k in range(n+1):
            u=x+round((a-x)*k/n)
            v=z+round((c-z)*k/n)
            core.add((u,v))
            for i,j in ((0,0),(1,0),(-1,0),(0,-1),(0,1)):
                ribbon.add((u+i,v+j))
    for z in range(1876,1892):
        for x in (3127,3128):
            core.add((x,z))
            ribbon.add((x,z))
    for x,z in sorted(ribbon):
        if x<=3101 and z!=1898:continue
        if b.get(x,68,z) not in (None,'air'):continue
        b.set(x,68,z,PAVE if (x,z) in core else 'andesite')
        b.fill(x,69,z,x,71,z,'air')
    # 阁前沿水处铺到原来两坎脚下，岸石低于视线。石岸只沿干滩出入。
    for x in (3127,3128):
        for z,h in ((1893,67),(1894,67),(1895,67),(1896,67),(1898,66),(1899,66)):
            b.set(x,h,z,'andesite' if (z+x)%3 else PAVE)
            b.fill(x,h+1,z,x,71,z,'air')
    for side in (-1,1):
        x=3127 if side<0 else 3128
        for d in (1,2):
            u=x+side*d
            b.land(u,1893,u,1897,67)
            b.land(u,1898,u,1899,66)
            for j in range(1893,1900):
                h=67 if j<=1897 else 66
                if d==1 or (u+j)%3==0:
                    b.set(u,h,j,('tuff','cobblestone','andesite')[(u+j)%3])
                    if j in (1898,1899) and d==1:
                        b.set(u,h+1,j,'andesite_slab' if j!=1898 else 'mossy_cobblestone_slab')
    # 图76沿溪石线在方亭处向南、阁东向北。仅收水际的干岸，保留两处下踏。
    # 石块从水线起错缝叠到岸肩，不向航道推台基。
    def lip(x,z,tall):
        mix=('tuff','andesite','cobblestone','stone','mossy_cobblestone','andesite')
        b.land(x,z,x,z,66)
        b.set(x,65,z,'stone')
        b.set(x,66,z,mix[(x//2+z)%6])
        if tall==2:b.set(x,67,z,mix[(x+2*z+1)%6])
        if tall==1:b.set(x,67,z,'andesite_slab' if (x+z)%3 else 'mossy_cobblestone_slab')
    for x,z,heights in ((3097,1905,(1,0,0,0,0,1,0)),(3104,1904,(2,1,0,0,1,2,1)),
                        (3111,1903,(1,0,1,0,2,1)),(3117,1902,(0,2,0,1,0,1)),
                        (3123,1900,(1,1,0,0)),(3130,1899,(1,1,0)),(3149,1881,(0,1,0))):
        for n,tall in enumerate(heights):
            u=x+n
            if 3103<=u<=3126:
                # 低石背后收成缓坡，避免地形贴着矶石抬成一排土垛。
                b.land(u,z-3,u,z-1,67)
                b.set(u,67,z-1,('andesite','tuff','gravel','cobblestone')[(u+z)%4])
                if tall==2:b.set(u,67,z-2,'stone')
            lip(u,z,tall)
    for x,z,heights in ((3141,1884,(1,2,1)),(3140,1887,(1,2,2,1,0)),
                        (3139,1892,(0,1,2,1)),(3137,1896,(1,0))):
        for n,tall in enumerate(heights):
            if x>3137:b.land(x-2,z+n,x-1,z+n,67)
            lip(x,z+n,tall)
    # 南桥头同时接西边沿岸旧路、四间西屋北门。跨过门槛可继续走向南园。
    b.fill(3141,68,1933,3159,68,1934,PAVE)
    b.fill(3140,68,1934,3140,68,1935,PAVE)
    b.fill(3137,68,1934,3139,68,1935,PAVE)
    b.fill(3156,69,1934,3158,69,1934,'stone_brick_stairs[facing=south]')
    b.fill(3156,69,1946,3158,69,1946,'stone_brick_stairs[facing=north]')
    b.fill(3156,68,1946,3158,68,1952,PAVE)


def xiuqing_stone_pass_131(b):
    """清华 T0063 殿后山石。六方亭东南侧的细蹬斜向东北，分段嵌回原有山肩。"""
    # 不另造第二座亭。转磴从南阶旁的半级接出，两侧随山点石，保留殿后空地。
    earth=('dirt','grass_block','stone','andesite','cobblestone','mossy_cobblestone','tuff')
    def ground(i,j):
        return max([68]+[h for h in range(69,81) if b.get(i,h,j) in earth])
    trail=set()
    def tread(i,j,h,face=None):
        trail.add((i,j))
        y=ground(i,j)
        if y<h:
            b.fill(i,y+1,j,i,h,j,'tuff' if (i+j)%3 else 'andesite')
        if face=='half':tile='andesite_slab'
        elif face:tile='andesite_stairs[facing='+face+']'
        else:tile=PAVE if (2*i+j)%4==0 else 'andesite'
        b.set(i,h,j,tile)
        b.fill(i,h+1,j,i,h+4,j,'air')
    tread(3174,1827,69,'half')
    for i in range(3175,3178):tread(i,1827,69)
    for j in range(1821,1827):
        for i in (3176,3177):tread(i,j,69+(j<=1824),'north' if j==1824 else None)
    for i in range(3178,3183):
        for j in (1821,1822):tread(i,j,70+(i>=3179),'east' if i==3179 else None)
    for j in (1818,1819,1820):
        for i in (3181,3182):tread(i,j,71)
    for i in range(3183,3191):
        for j in (1818,1819):tread(i,j,71)
    for j in (1817,1816,1815,1814):
        for i in (3189,3190):tread(i,j,min(74,71+1818-j),'north' if j>1814 else None)
    for i in range(3191,3194):tread(i,1814,74)
    for j in range(1808,1814):
        for i in (3193,3194):tread(i,j,74+(j<=1811),'north' if j==1811 else None)
    for i in range(3195,3202):
        for j in (1808,1809):
            tread(i,j,75-(i>=3196)-(i>=3200),'west' if i in (3195,3199) else None)
    for j in range(1801,1808):
        for i in (3200,3201):
            tread(i,j,73-(j<1806)-(j<1803),'south' if j in (1806,1803) else None)
    for i in range(3202,3208):
        tread(i,1801,71-(i>3202)-(i>3204)-(i>3206),'west' if i in (3202,3204,3206) else None)

    # 以亭为界，西侧叠石向殿西北角散落，东侧沿横磴留出夹道。
    # 两列石嘴侧向错开，峰脊不压在踏面上。旧亭基、台柱和南阶都不挖穿。
    shelves=((3161,1816,4,1,3),(3164,1820,4,2,3),(3165,1825,3,2,4),
             (3163,1828,2,1,2),(3159,1829,2,1,3),
             (3180,1814,3,2,4),(3184,1813,3,1,3),(3187,1810,3,1,3),
             (3189,1806,2,2,3),(3196,1802,3,1,3),
             (3183,1821,2,1,3),(3187,1821,3,1,4),(3191,1819,2,2,3),
             (3194,1816,3,1,3),(3199,1813,4,1,2),(3204,1807,2,2,3),
             (3179,1828,2,1,2),(3183,1826,4,1,3),(3188,1825,3,1,2))
    rock={}
    for x,z,r,t,rise in shelves:
        for i in range(x-r,x+r+1):
            for j in range(z-t-1,z+t+2):
                if (i,j) in trail or (3162<=i<=3180 and j<=1820) or (3169<=i<=3173 and j<=1828):
                    continue
                if i in (3161,3162,3163) and j>=1828:continue
                d=hypot((i-x)/(r+.4),(j-z+.28*(i-x))/(t+.45))
                if d>1:continue
                k=max(1,round((1-d)*rise+.35*sin(i*.91-j)))
                rock[i,j]=max(rock.get((i,j),0),k)
    for (i,j),k in rock.items():
        y=ground(i,j)
        for h in range(y+1,y+k+1):
            b.set(i,h,j,('andesite','tuff','mossy_cobblestone','stone','cobblestone')[(i+2*j+h*h)%5])
        if (i+j)%3==0:
            b.set(i,y+k+1,j,'andesite_slab' if i%3 else 'mossy_cobblestone_slab')


def hill_pavilion(b):
    """秀清村南路图，正殿西北石山六方亭，山道从殿后登亭。"""
    x,z=3171,1814
    for i in range(-10,11):
        for j in range(-8,9):
            r=max(abs(j),abs(i)*.86+abs(j)*.5)
            if r>9:continue
            h=75 if r<6.5 else 74-round((r-6.5)*1.7)+(i+j)%2
            b.fill(x+i,68,z+j,x+i,h,z+j,'stone' if r<6.5 else
                   ('andesite','cobblestone','tuff')[(i+3*j+j*j)%3])
            if r<6.5:
                b.set(x+i,h,z+j,EDGE)
                b.fill(x+i,h+1,z+j,x+i,83,z+j,'air')
    # T0063 六边形南北两边平行，东西两端出角。按殿面阔复量约九格，
    # 取柱轴十乘八。原坡石和台面不随瓦檐缩小，南磴再向内接一踏。
    pavilion(b,x,76,z,9,6,h=6)
    for s in (-1,1):
        for t in (-1,1):
            # 斜檐下承挑木，座面取内侧，南北明间仍开。
            b.set(x+s*3,81,z+t*4,'dark_oak_log[axis=x]')
            b.set(x+s*4,81,z+t*3,'dark_oak_log[axis=z]')
            b.set(x+s*3,80,z+t*4,'dark_oak_stairs[facing='+('west' if s>0 else 'east')+',half=top]')
    b.fill(x-1,75,z+5,x+1,75,z+5,STONE)
    b.fill(x-1,76,z+5,x+1,76,z+5,'stone_brick_stairs[facing=north]')
    for t in (-2,2):
        b.set(x+t,76,z+5,EDGE)
    for i in range(8):
        y=75-i
        b.fill(x-2,68,z+6+i,x+2,y,z+6+i,STONE)
        b.fill(x-1,y,z+6+i,x+1,y,z+6+i,'stone_brick_stairs[facing=north]')
        b.fill(x-1,y+1,z+6+i,x+1,79,z+6+i,'air')
        for s in (-1,1):
            b.set(x+s*2,y+1,z+6+i,'polished_andesite_slab')
    passage(b,[(856.75,745),(854.5,746),(854.5,749)],1,68,PAVE)
    b.fill(3161,69,1828,3163,72,1843,'air')
    b.fill(3162,69,1827,3172,72,1832,'air')


def yanshui_forebank(b,x,z):
    """样1203与样1704，抱厦北的岸线向溪中弓出。以檐柱距折格，踏步与铺石为推拟。"""
    # 两图水边各距前檐约一间半和一间。折中取八格，向西收回曲桥南堍。
    rim=(21,21,21,21,21,20,20,20,19,19,18,17,16,15,14,13,12)
    stone=('andesite','tuff','stone','andesite','cobblestone','stone','tuff')
    for i in range(-16,17):
        u=x+i
        n=abs(i)
        a=z-rim[n]
        end=z-15 if n<=10 else z-10
        # 东肩须在原东岸内收口。沿岸埋脚，以免地形生成时再向水面扩两格。
        if i>14:
            a=z-14
        b.land(u,a,u,end,67)
        for v in range(a,end+1):
            d=v-a
            b.fill(u,62,v,u,67,v,'dirt')
            if d<2:
                for h in range(64,68):
                    b.set(u,h,v,stone[(u*3+h*2+d+v)%7])
            if d==0:
                if i in (-15,-11,-6,-5,3,8,13,16):
                    b.set(u,68,v,'andesite_slab')
                continue
            if n<=3 and v>=z-19:
                paving=EDGE if n==3 or v==z-17 else PAVE
            elif n>10 and v>=z-12:
                paving=EDGE if n in (11,16) else PAVE
            elif (n<=10 and v>=z-17) or (11<=n<=13 and d>=2):
                paving=EDGE if n==3 or v==z-17 else PAVE
            elif d==1:
                paving=stone[(3*i+v)%7]
            else:
                paving='grass_block' if (i+2*v)%5 else 'gravel'
            b.set(u,68,v,paving)
    # 西配房前由桥堍沿檐转向低路。保留屋前一格草沿与西门蹬道。
    b.fill(x-24,68,z-7,x-19,68,z-7,PAVE)
    # 正身北出抱厦的明间通水边，东西各留一条贴台基折向配房的低路。
    for i in (-3,3):
        b.fill(x+i,69,z-16,x+i,69,z-15,STONE)
        b.set(x+i,70,z-16,'polished_andesite_slab')
        b.set(x+i,70,z-15,PAVE)
    b.fill(x-2,69,z-16,x+2,69,z-16,'stone_brick_stairs[facing=south]')
    b.fill(x-2,69,z-15,x+2,69,z-15,STONE)
    b.fill(x-2,70,z-15,x+2,70,z-15,'stone_brick_stairs[facing=south]')


def yanshui(b,x,z):
    """样1704与样1203。北三间抱厦，南侧窄带取后廊。门扇、坐槛、内檐和屋顶举折推拟。"""
    tx,tz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    vx,vz='stripped_spruce_log[axis=x]','stripped_spruce_log[axis=z]'
    post='stripped_dark_oak_log'
    # 柱网沿用五间正身，前后同在柱内料理门窗，南排还出二格檐廊。
    axes=(-16,-10,-4,4,10,16)
    b.fill(x-10,68,z-14,x+10,69,z-7,STONE)
    b.fill(x-10,70,z-14,x+10,70,z-7,EDGE)
    b.fill(x-9,70,z-13,x+9,70,z-7,PAVE)
    b.fill(x-15,70,z-2,x+15,70,z+3,'spruce_planks')
    b.fill(x-15,70,z+4,x+15,70,z+5,PAVE)
    b.fill(x-3,70,z-12,x+3,70,z-4,EDGE)
    for i in (-9,-3,3,9):
        u=x+i
        b.set(u,71,z-13,'polished_diorite')
        b.fill(u,72,z-13,u,76,z-13,RED)
        b.fill(u,77,z-15,u,77,z-7,tz)
        for j,face in ((-14,'south'),(-12,'north'),(-8,'south')):
            b.set(u,76,z+j,'warped_stairs[half=top,facing='+face+']')
        b.set(u,76,z-13,'oxidized_cut_copper')
        b.set(u,75,z-13,JADE)
    # 旧稿只有随坡抬升的单层木板。改作小卷衔接正屋前坡，檐枋回搭。
    for j,rise in zip(range(-15,-6),(0,1,2,4,5,5,4,2,1)):
        for i in range(-11,12):
            end=abs(i)==11
            k=rise+int(end)
            top=78+k//2
            u,v=x+i,z+j
            if top>78:
                b.fill(u,78,v,u,top-1,v,tx if end else WHITE if abs(i)==10 else 'spruce_planks')
            if end:
                b.set(u,top,v,'polished_deepslate' if k%2 else 'polished_deepslate_slab')
            else:
                b.set(u,top,v,'deepslate_tiles' if k%2 else 'deepslate_tile_slab')
    for j in (-14,-13,-10,-7):
        b.fill(x-10,77,z+j,x+10,77,z+j,tx)
    b.fill(x-10,76,z-13,x+10,76,z-13,JADE)
    for i in (-9,-3,3,9):
        b.fill(x+i,77,z-13,x+i,77,z-10,tz)
        b.set(x+i,76,z-13,'oxidized_cut_copper')
    for i in (-6,6):
        b.set(x+i,76,z-10,LAMP)
    # 居中一跨留望水轴线，坐槛收在两侧和山面。无西向新栈道。
    for s in (-1,1):
        u=x+9*s
        a=x+3*s
        b.fill(a+s,71,z-13,u-s,71,z-13,vx)
        b.fill(a+s,72,z-13,u-s,72,z-13,'spruce_fence')
        b.fill(a+s,71,z-12,u-s,71,z-12,'spruce_slab')
        b.fill(u,71,z-12,u,71,z-7,vz)
        b.fill(u,72,z-12,u,72,z-7,'spruce_fence')
        b.fill(u-s,71,z-11,u-s,71,z-8,'spruce_slab')
        b.fill(u,76,z-12,u,76,z-7,tz)
        b.set(u,76,z-9,JADE)
        b.set(a,75,z-7,'dark_oak_stairs[half=top,facing=south]')
        # 抱厦和五间正身柱位错一格，额枋回接到檐柱上。
        for i in (3,9):
            b.fill(x+s*i,76,z-7,x+s*(i+1),76,z-7,tx)
            b.set(x+s*(i+1),76,z-6,'oxidized_cut_copper')
    # 图上两道横线贯穿正身。沿用北前廊，南排外柱和通路从通用实墙里让出。
    b.fill(x-15,71,z+6,x+15,76,z+6,'air')
    b.fill(x-16,76,z+6,x+16,76,z+6,JADE)
    b.fill(x-16,77,z+6,x+16,77,z+6,tx)
    for i in axes:
        b.set(x+i,71,z+6,'polished_diorite')
        b.fill(x+i,72,z+6,x+i,75,z+6,RED)
        b.set(x+i,76,z+6,'oxidized_cut_copper')
        b.fill(x+i,77,z+3,x+i,77,z+7,tz)
        b.set(x+i,76,z+5,'dark_oak_stairs[facing=south,half=top]')
    for j in (-3,4):
        c=z+j
        face='north' if j<0 else 'south'
        b.fill(x-16,77,c,x+16,77,c,tx)
        b.fill(x-16,76,c,x+16,76,c,'blue_terracotta')
        for i in axes:
            b.set(x+i,71,c,'polished_diorite')
            b.fill(x+i,72,c,x+i,75,c,RED)
            b.set(x+i,76,c,JADE)
        for s in (-1,1):
            for offset in (4,10):
                a=x+offset*s
                b.fill(a+s,71,c,a+5*s,71,c,vx)
                b.fill(a+s,72,c,a+5*s,75,c,GLASS)
                b.fill(a+3*s,72,c,a+3*s,75,c,post)
                b.fill(a+s,74,c,a+5*s,74,c,'dark_oak_fence')
                if offset==4 and j<0:
                    # 仅临溪次间摘下两扇，横披下的视点可隔柱看桥。
                    for k in (1,2,4,5):
                        b.fill(a+k*s,72,c,a+k*s,73,c,'air')
                        b.set(a+k*s,74,c-1,'spruce_trapdoor[half=top,facing=north]')
            # 明间外扇收在两边，轴线上从后廊穿堂到水边均通。
            a=x+s*3
            b.fill(a,71,c,a,72,c,'spruce_planks')
            b.fill(a,73,c,a,75,c,'spruce_fence')
            b.fill(a,71,c+(1 if j<0 else -1),a,72,c+(1 if j<0 else -1),vx)
            b.fill(a,73,c+(1 if j<0 else -1),a,75,c+(1 if j<0 else -1),'dark_oak_fence')
            b.set(a,72,c+(-1 if j<0 else 1),'dark_oak_button[face=wall,facing='+face+']')
        b.fill(x-2,71,c,x+2,75,c,'air')
        b.fill(x-2,75,c,x+2,75,c,'spruce_fence')
    for s in (-1,1):
        # 门与侧屋地面相差一格，坡脚不占原通道。两侧山门原口仍各三格。
        u=x+s*18
        face='east' if s<0 else 'west'
        b.fill(u,70,z-1,u,70,z+1,'stone_brick_stairs[facing='+face+']')
        for j in (-2,2):
            b.fill(x+16*s,71,z+j,x+16*s,75,z+j,post)
            b.set(x+16*s,74,z+j,'cut_copper')
        b.fill(x+16*s,75,z-1,x+16*s,75,z+1,tz)
        # 让出横穿四间配房的路线。两梢作可拆隔扇与小坐处，具体功能不定。
        a=x+10*s
        b.fill(a,76,z-2,a,76,z+3,tz)
        for j in (-2,2,3):
            b.fill(a,71,z+j,a,72,z+j,'spruce_planks')
            b.fill(a,73,z+j,a,75,z+j,'dark_oak_fence')
        b.fill(a,75,z-1,a,75,z+1,'spruce_slab[type=top]')
        b.set(a,74,z-1,'dark_oak_stairs[half=top,facing=north]')
        b.set(a,74,z+1,'dark_oak_stairs[half=top,facing=south]')
        b.fill(x+11*s,71,z-2,x+15*s,71,z-2,'spruce_slab')
        b.fill(x+11*s,71,z+2,x+15*s,72,z+3,'air')
        b.fill(x+11*s,71,z+2,x+15*s,71,z+2,'dark_oak_slab[type=top]')
        for k in (11,15):
            b.set(x+k*s,71,z+2,post)
        b.set(x+12*s,72,z+2,'birch_pressure_plate')
        b.set(x+14*s,72,z+2,'polished_blackstone_pressure_plate')
        b.set(x+13*s,72,z+3,'spruce_trapdoor[half=bottom,facing=south]')
        b.set(x+13*s,71,z+3,'spruce_stairs[facing=south]')
        for i in (4,10):
            b.fill(x+s*i,76,z-2,x+s*i,76,z+3,tz)
        b.fill(x+5*s,77,z,x+9*s,77,z,tx)
        b.set(x+7*s,76,z,LAMP)


def yanshui_rear(b):
    """样1704、样1203。配房后西深东浅，不将早图原屋重叠到这里。
    西端两跨从配屋下一级，南间沿用横过石径。檐式、门窗和内部用途未详。
    """
    post='stripped_spruce_log'
    tx='stripped_dark_oak_log[axis=x]'
    tz='stripped_dark_oak_log[axis=z]'
    rim='polished_diorite'
    roof='deepslate_tiles'
    eave='deepslate_tile_slab'
    # 西配房后两间。原翼五条柱线中的前三条继续向南。让出南北原门和东侧踏步。
    west=(3143,3148,3154)
    b.fill(3142,68,1946,3155,68,1955,EDGE)
    b.fill(3142,69,1946,3155,74,1955,'air')
    b.fill(3144,68,1947,3153,68,1953,'spruce_planks')
    b.fill(3142,68,1950,3155,68,1952,PAVE)
    b.fill(3150,68,1953,3153,68,1956,PAVE)
    b.fill(3150,69,1946,3152,69,1946,'stone_brick_stairs[facing=north]')
    for u in west:
        b.fill(u,74,1945,u,74,1955,tz)
        b.fill(u,69,1954,u,73,1954,post)
        b.set(u,69,1954,rim)
        b.set(u,73,1954,JADE)
        b.set(u,73,1955,'dark_oak_stairs[half=top,facing=north]')
    for v in (1945,1949,1954):
        b.fill(3142,74,v,3155,74,v,tx)
    # 西窗向岸，东向留出檐步。南排两跨，一槛窗一开间。
    for u in (3143,3154):
        if u==3143:
            b.fill(u,69,1946,u,70,1948,STONE)
            b.fill(u,71,1946,u,72,1948,GLASS)
            b.fill(u,71,1947,u,72,1947,'spruce_fence')
        else:
            b.fill(u,69,1946,u,69,1948,tz)
            b.fill(u,70,1946,u,70,1948,'spruce_fence')
        b.fill(u,73,1945 if u==3143 else 1949,u,73,1953,tz)
        for v in (1949,1953):
            if u==3154 and v==1949:continue
            b.fill(u,69,v,u,73,v,post)
            b.set(u,69,v,rim)
        b.fill(u,73,1950,u,73,1952,'spruce_fence')
    b.fill(3144,69,1954,3147,70,1954,STONE)
    b.fill(3144,71,1954,3147,72,1954,GLASS)
    b.fill(3145,71,1954,3146,72,1954,'dark_oak_fence')
    b.fill(3144,70,1954,3147,70,1954,tx)
    b.fill(3144,73,1954,3147,73,1954,tx)
    b.fill(3149,73,1954,3153,73,1954,tx)
    b.fill(3149,69,1954,3149,70,1954,'stripped_acacia_log')
    b.fill(3149,71,1954,3149,72,1954,'spruce_fence')
    b.set(3149,70,1955,'dark_oak_button[face=wall,facing=south]')
    # 窗下坐沿、窄几不占横穿石踏。山面近槛处保留砖石外沿。
    b.fill(3144,69,1953,3147,69,1953,'spruce_slab')
    b.fill(3144,69,1946,3147,69,1946,'dark_oak_slab[type=top]')
    for u in (3144,3147):
        b.set(u,69,1946,post)
        b.set(u,73,1949,'spruce_stairs[half=top,facing='+('west' if u==3144 else 'east')+']')
    b.set(3145,70,1946,'potted_fern')
    b.set(3147,70,1946,'birch_pressure_plate')
    for u in (3146,3151):
        b.set(u,73,1949,LAMP)
    # 低卷从旧后坡下搭出，两端由山尖灰墙收合。旧屋顶标高及后檐柱留用。
    for v,h in enumerate((76,76,77,77,78,78,77,77,76,76,75),1945):
        for u in range(3142,3156):
            edge=u in (3142,3155)
            if h>75:
                b.fill(u,75,v,u,h-1,v,WHITE if u in (3143,3154) else tx if edge else 'spruce_planks')
            mat=roof if v in (1946,1948,1951,1953,1955) else eave
            b.set(u,h,v,('polished_deepslate' if mat==roof else 'polished_deepslate_slab') if edge else mat)
    # 东后檐短出。两图均收得较浅，未据小图分造房间。最东一跨开向檐下。
    b.fill(3219,68,1946,3227,68,1950,STONE)
    b.fill(3219,69,1945,3227,69,1949,EDGE)
    b.fill(3221,69,1945,3225,69,1948,PAVE)
    b.fill(3222,70,1944,3224,73,1944,'air')
    b.fill(3221,74,1944,3224,74,1944,tx)
    b.fill(3222,69,1950,3224,69,1950,'andesite_stairs[facing=north]')
    for u in (3220,3226):
        b.fill(u,70,1949,u,73,1949,post)
        b.set(u,70,1949,rim)
        b.fill(u,74,1945,u,74,1950,tz)
        b.fill(u,70,1946,u,70,1948,tz)
        b.fill(u,71,1946,u,71,1948,'spruce_fence')
        b.set(u,73,1948,'spruce_stairs[half=top,facing=south]')
        b.set(u,73,1950,'spruce_stairs[half=top,facing=north]')
        b.fill(u+(1 if u==3220 else -1),70,1946,u+(1 if u==3220 else -1),70,1948,'spruce_slab')
    b.fill(3219,74,1949,3227,74,1949,tx)
    b.fill(3221,73,1949,3225,73,1949,'stripped_warped_stem[axis=x]')
    b.fill(3226,70,1945,3226,74,1945,post)
    b.set(3226,70,1945,rim)
    b.fill(3219,74,1947,3227,74,1947,tx)
    b.set(3224,73,1947,LAMP)
    for v in range(1945,1951):
        for u in range(3219,3228):
            edge=u in (3219,3227)
            h=76 if v<=1947 else 75
            if h>75:b.set(u,75,v,tx)
            b.set(u,h,v,('polished_deepslate' if v%2 else 'polished_deepslate_slab') if edge else roof if v in (1945,1946,1948) else eave)


def xiuqing_porch_ends_176(b):
    """秀清村门西四间。清华 T0063 两山双线齐到北廊前沿，样1704亦分出窄廊。
    沿用样1203的四间，不把西北短线续成长廊。封山高度、灰脚与承檩方式推拟。
    """
    for x in (3141,3165):
        # 廊柱与前檐柱之间接山墙。柱、山窗、台沿外一格及两口北阶原位保留。
        b.set(x,70,2015,STONE)
        b.fill(x,71,2015,x,74,2015,WHITE)
        b.fill(x,76,2015,x,76,2016,WHITE)
    # 抱头梁之上沿前檐柱线承瓦至两山，留廊心原净高。
    b.fill(3142,76,2016,3164,76,2016,'stripped_dark_oak_log[axis=x]')


def yanshui_south_houses_128(b):
    """T0063的南沿四间与西侧方屋，样1203仍见分框。保留两山间的原路。"""
    # 贴南界的一排四格，向北出浅廊，内两间开门。止于园墙瓦口以北。
    _side_rooms_128(b,3153,2020,70,(-12,-6,0,6,12),4,'n',(-3,3),porch=True)
    xiuqing_porch_ends_176(b)
    for x in range(3140,3167):
        for z in range(2007,2012):
            b.set(x,68,z,PAVE if z>=2010 or min(abs(x-3150),abs(x-3156))<=1 else 'grass_block')
            b.fill(x,69,z,x,78,z,'air')
    # 前面低冈保留，沿两处门脚越一个低脊，不把夹道接成院内广场。
    for x in range(3149,3158):
        for z in range(1994,2007):
            h=70 if 1998<=z<=2003 else 69
            b.set(x,68,z,'dirt' if h==70 else 'grass_block')
            if h==70:b.set(x,69,z,'grass_block')
            b.fill(x,h,z,x,76,z,'air')
            if x in (3150,3156):
                b.set(x,h-1,z,'andesite')
                if z in (1997,2004):b.set(x,h,z,'andesite_slab')

    # 西小院按方屋及其东面的回折线，不复建同图拟拆的南轩、北亭和腰桥。
    _side_rooms_128(b,3114,1962,71,(-6,0,6),6,'e',(-3,3),square=True)
    # 以同高转廊衔方屋，折角统一落柱、共檩。东端折至西配房后山之外。
    run=[(3121,1959),(3128,1959),(3128,1955),(3138,1955),
         (3138,1973),(3127,1973),(3127,1965),(3121,1965)]
    floor=set()
    poles=set()
    spine=set()
    for (x,z),(u,v) in zip(run,run[1:]):
        n=abs(u-x)+abs(v-z)
        dx,dz=(u-x)//n,(v-z)//n
        bays=max(1,round(n/5))
        ticks={round(i*n/bays)for i in range(bays+1)}
        for k in range(n+1):
            i,j=x+dx*k,z+dz*k
            spine.add((i,j))
            for a in range(-2,3):
                floor.add((i+a*dz,j+a*dx))
            if k in ticks and k not in (0,n):
                poles.update((i+a*dz,j+a*dx) for a in (-2,2))
    for x,z in run[1:-1]:
        for i in range(x-2,x+3):
            for j in range(z-2,z+3):
                floor.add((i,j))
                if abs(i-x)==abs(j-z)==2:poles.add((i,j))
    # 木廊跨越小段坡肩。基座止在实土，留空的折院仍见土冈。
    for x,z in sorted(floor):
        b.fill(x,68,z,x,69,z,STONE)
        b.set(x,70,z,EDGE if any((x+i,z+j) not in floor for i,j in ((0,1),(0,-1),(1,0),(-1,0))) else 'spruce_planks')
        b.fill(x,71,z,x,76,z,'air')
        edge=any((x+i,z+j) not in floor for i,j in ((0,1),(0,-1),(1,0),(-1,0)))
        if edge:b.set(x,75,z,BEAM)
        b.set(x,76,z,'deepslate_tiles')
        if x>=3123:b.set(x,77,z,'deepslate_tile_slab' if edge else 'deepslate_tiles')
    for x,z in sorted(spine):
        if x>=3123:b.set(x,78,z,'polished_deepslate_slab')
    # 旧图折线内的零星尖笔，按露石理解。借现有坡脊收放，不再另堆整座山。
    for x,z,h in ((3131,1961,72),(3132,1961,73),(3132,1962,72),
                  (3134,1963,73),(3134,1964,74),(3135,1964,73),
                  (3131,1965,72),(3132,1967,73),(3133,1968,74),(3134,1968,73)):
        b.fill(x,68,z,x,h-1,z,'andesite')
        b.set(x,h,z,'tuff' if (x+z)%3 else 'mossy_cobblestone')
        b.fill(x,h+1,z,x,75,z,'air')
    for x,z in sorted(poles):
        if (x,z) in ((3136,1964),(3140,1964)):continue
        b.set(x,71,z,'polished_diorite')
        b.fill(x,72,z,x,75,z,'stripped_spruce_log')
    for x,z in ((3126,1959),(3138,1960),(3127,1969),(3132,1973)):
        b.set(x,75,z,BEAM)
        b.set(x,74,z,LAMP)
    # 两条折廊从北侧入，东折脚另接坡下。台上路、院内地面分开一级。
    for i in range(3132,3135):
        b.set(i,68,1952,PAVE)
        b.set(i,69,1952,'stone_brick_stairs[facing=south]')
        b.fill(i,70,1952,i,74,1952,'air')
        b.set(i,69,1953,STONE)
        b.set(i,70,1953,'stone_brick_stairs[facing=south]')
    for z in range(1963,1966):
        b.fill(3141,68,z,3141,69,z,STONE)
        b.set(3141,70,z,'stone_brick_stairs[facing=west]')
        b.fill(3141,71,z,3141,77,z,'air')
        for x in range(3142,3149):
            b.fill(x,68,z,x,69,z,'andesite' if z==1964 else 'grass_block')
            b.fill(x,70,z,x,76,z,'air')
        b.set(3149,68,z,PAVE)
        b.set(3149,69,z,'stone_brick_stairs[facing=west]')
        b.fill(3149,70,z,3149,75,z,'air')
        b.fill(3150,68,z,3153,68,z,'coarse_dirt')
        b.fill(3150,69,z,3153,74,z,'air')
    # 东踏跺南坡贴着廊口逐级收低，保留冈顶和坡外夹路。
    for x in range(3141,3150):
        for z in (1966,1967):
            h=69+(x<=3146)+(z==1967 and x<=3144)
            b.fill(x,68,z,x,h-1,z,'dirt')
            b.set(x,h,z,'andesite' if z==1966 and x in (3141,3142,3146,3147) else 'grass_block')
            b.fill(x,h+1,z,x,76,z,'air')
    for x in (3151,3152,3153):
        b.fill(x,68,1960,x,68,1962,'coarse_dirt')
        b.fill(x,69,1960,x,75,1962,'air')
    # 方屋西山引一线至园墙。土冈上起落，夹道九格及肩部不落柱，不设题额。
    for z in range(1969,2026):
        if 1983<=z<=1994:continue
        f=72 if z<1978 else 70 if z<1983 or 1997<=z<=2003 else 69
        _lane_wall_128(b,3108,z,3108,z,f)
    # 末端压在原有砖趾上，紧接南墙。Y69的墙趾、Y77的挑檐均属外围，不动。
    b.fill(3108,70,2026,3108,71,2026,WHITE)
    b.set(3108,72,2026,'deepslate_tiles')
    b.set(3108,73,2026,'deepslate_tile_slab')


def rear_court_157(b):
    """样1203、1704方屋东围的冈嘴。清华T0063只参照夹石、屋格和折向。
    不回填旧屋名。内檐、露石起伏、踏步和墙端均是按现有台基的推拟。
    """
    tx='stripped_dark_oak_log[axis=x]'
    tz='stripped_dark_oak_log[axis=z]'
    post='stripped_spruce_log'
    # 北踏跺上原有一柱正踩中级。利用两旁现成边柱，空出三格宽的檐口。
    b.fill(3133,71,1953,3133,74,1953,'air')
    b.fill(3130,75,1953,3136,75,1953,tx)
    for i,face in ((3131,'west'),(3135,'east')):
        b.set(i,74,1953,'dark_oak_stairs[half=top,facing='+face+']')
    # 东廊十格的长空档，东西沿各落两柱。阶前三格和通廊中心三格均让开。
    for x in (3136,3140):
        b.fill(x,75,1959,x,75,1969,tz)
        for z in (1962,1966):
            b.set(x,71,z,'polished_diorite')
            b.fill(x,72,z,x,74,z,post)
        for z,face in ((1963,'north'),(1965,'south')):
            b.set(x,74,z,'spruce_stairs[half=top,facing='+face+']')
    for z in (1962,1966):
        b.fill(3137,75,z,3139,75,z,tx)

    # 方屋西半中缝有横线，东半仍通。按短槛和透棂分开两进，不作通长实墙。
    b.fill(3109,71,1962,3113,71,1962,tx)
    b.fill(3109,75,1962,3113,75,1962,tx)
    for x in range(3109,3114):
        b.fill(x,72,1962,x,74,1962,post if x==3111 else 'spruce_fence')
    # 北半图有内缩双线。只作上部两道短枋，不据细线增房或开西门。
    for x in (3115,3119):
        b.fill(x,75,1957,x,75,1962,tz)
    b.set(3119,75,1959,LAMP)
    b.fill(3115,75,1962,3119,75,1962,tx)
    for i,face in ((3115,'west'),(3119,'east')):
        b.set(i,74,1962,'spruce_stairs[half=top,facing='+face+']')

    # 早样方屋东北角、北折外石笔。草隙从Z1952通行，石脚到外台沿为止。
    for z,x0,row in ((1953,3116,'112101001'),
                     (1954,3113,'1223231123221'),
                     (1955,3122,'2232'),
                     (1956,3122,'2222')):
        for x,h in enumerate(map(int,row),x0):
            if not h:continue
            b.fill(x,68,z,x,67+h,z,'andesite')
            b.set(x,68+h,z,('tuff','mossy_cobblestone','andesite')[(x+z)%3])

    # 折廊围合内土色向东出，南端收回。原十列尖石留在原位，石缝内露苔土。
    # 每行从北向南。原石记点，数字记草面以上的整层，s、t 分别为一层半、两层半。
    rows=((3131,'1s2s1'),(3131,'s22s1'),(3131,'2t32s'),
          (3131,'..3t2'),(3122,'22222222t3.3t2'),
          (3130,'22t3.2'),(3130,'2t23..'),(3130,'t.322s'),
          (3130,'223t21'),(3130,'s2.32s'),(3130,'1s2..2'),
          (3130,'1s2t2s'),(3130,'s221s1'))
    for z,(x0,row) in enumerate(rows,1958):
        for x,k in enumerate(row,x0):
            if k=='.':continue
            half=k in 'st'
            h=68+(1 if k=='s' else 2 if k=='t' else int(k))
            rock=half or k=='3' or (x+2*z)%5==0
            b.fill(x,68,z,x,h-1,z,'andesite' if rock else 'dirt')
            b.set(x,h,z,('tuff' if (x+z)%2 else 'andesite') if rock else 'grass_block')
            if half:b.set(x,h+1,z,'andesite_slab')
    # 西墙从屋后随坡降一层再降一层。两断面用瓦端收住，不向夹道内落门柱。
    for z in (1977,1978):
        _lane_wall_128(b,3108,z,3108,z,71)
    for z,f in ((1982,70),(1995,69)):
        b.fill(3108,f+1,z,3108,f+2,z,STONE)
        b.set(3108,f+4,z,'polished_deepslate')


def yanshui_arc_and_turn_164(b):
    """样1203与故宫书00005462，北抱厦外弧岸、西后方屋两处出廊。
    水线、院基和冈嘴沿用，石面半级及檐下承挑推拟。南溪拟拆的轩亭不入晚景。
    """
    # 弧顶稍平，西肩向曲桥落，东肩内收。只收第二行过高的岸石，不朝水上扩。
    # 最外行零星高石仍用原高。其后的石面沿褶处下半级，明间前不另起码头。
    for z,lo,hi in ((1927,3170,3170),(1926,3171,3171),(1925,3172,3172),
                    (1923,3174,3174),(1922,3175,3176),(1921,3177,3177),
                    (1920,3180,3186),(1920,3188,3188),(1921,3189,3191),
                    (1922,3193,3193),(1923,3194,3194),(1924,3195,3195),
                    (1925,3196,3196),(1927,3198,3199)):
        for x in range(lo,hi+1):
            stone='cobblestone_slab' if (x,z) in ((3171,1926),(3180,1920),(3189,1921),(3195,1924)) else (
                'stone_slab' if (x,z) in ((3170,1927),(3175,1922),(3184,1920),(3185,1920),(3198,1927)) else 'andesite_slab')
            b.set(x,68,z,stone)

    # 西后方屋东侧两口各接一支。方屋挑檩止在外檐前一格，接到两旁山尖和当心。
    # 第一列边柱在北支 X3126、南支 X3125，两端在旧柱间挑出，不在冈腰落柱。
    for z in (1956,1962,1968):
        b.set(3122,76,z,'spruce_log[axis=x]')
    for z,post in ((1957,3126),(1961,3126),(1963,3125),(1967,3125)):
        b.fill(3121,75,z,post-1,75,z,'stripped_dark_oak_log[axis=x]')
        b.set(3121,74,z,'spruce_stairs[half=top,facing=west]')
        b.set(post-1,74,z,'spruce_stairs[half=top,facing=east]')
    for x,z in ((3123,1959),(3123,1965)):
        b.fill(x,75,z-2,x,75,z+2,'stripped_dark_oak_log[axis=z]')
        b.set(x,74,z-1,'dark_oak_stairs[half=top,facing=north]')
        b.set(x,74,z+1,'dark_oak_stairs[half=top,facing=south]')


def river_wings(b,x,z):
    # 图档研究三第141页载岩水澄华两侧各四间。中柱隔开两个门口，侧进通廊。
    for s in (-1,1):
        a=x+30*s
        b.land(a-12,z-5,a+12,z+5)
        roll(b,a,z,70,11,4,4,[],axes=(-11,-6,0,6,11),tall=6,through=False)
        for j in (-4,4):
            for i in (-6,0):
                shutter_bay(b,a+i,70,z+j,1,0,6,4,door=True)
            b.fill(a,70,z+j,a,74,z+j,RED)
        b.fill(a-11*s,70,z-1,a-11*s,73,z+1,'air')
        b.fill(a-11*s,74,z-1,a-11*s,74,z+1,BEAM)
        b.fill(a-12*s,69,z-1,a-13*s,69,z+1,EDGE)
        b.fill(x+16*s,71,z-1,x+14*s,74,z+1,'air')
        b.fill(x+16*s,75,z-1,x+16*s,75,z+1,BEAM)
        b.fill(x+15*s,71,z+3,x+15*s,71,z+4,'spruce_planks')
        b.set(x+15*s,72,z+3,'potted_azalea_bush')
        b.fill(a+9*s,70,z-2,a+10*s,70,z+2,'spruce_slab[type=top]')
        b.fill(a+9*s,71,z-2,a+10*s,71,z+2,'brown_carpet')
        reading_desk(b,a-8*s,70,z-2)


def shuimu_east_bays(b):
    """图76北廊下东屋两间与西侧窄隙，南山见研究复原图78、79。"""
    # 主阁东外柱 x3135，隔两格石径，x3138 至 3143 落一间面宽。
    # 廊与阁仍可从北面绕行，明沟状窄隙不抬成另一排廊屋。
    post='stripped_spruce_log'
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    b.fill(3136,69,1863,3137,69,1872,EDGE)
    b.fill(3136,70,1863,3137,74,1873,'air')
    b.fill(3136,69,1873,3137,69,1873,'stone_brick_stairs[facing=north]')
    b.fill(3136,68,1873,3137,68,1877,PAVE)
    b.fill(3136,69,1874,3137,71,1877,'air')
    b.fill(3138,69,1863,3143,69,1871,EDGE)
    b.fill(3139,69,1864,3142,69,1870,'spruce_planks')
    b.fill(3138,70,1863,3143,74,1871,'air')
    for u in (3138,3143):
        b.fill(u,70,1863,u,74,1871,WHITE)
        b.fill(u,70,1863,u,70,1871,STONE)
        b.fill(u,75,1863,u,75,1871,tz)
        for j in (1863,1867,1871):
            b.set(u,70,j,'polished_diorite')
            b.fill(u,71,j,u,74,j,post)
        for j in (1865,1869):
            if u==3138 and j==1869:
                b.fill(u,70,j-1,u,73,j+1,'air')
                b.fill(u,74,j-1,u,74,j+1,tz)
                continue
            b.fill(u,71,j-1,u,73,j+1,GLASS)
            b.set(u,71,j,post)
            b.set(u,72,j,post)
            b.set(u,73,j,post)
            b.fill(u,74,j-1,u,74,j+1,tz)
    # 后间接北廊，前间向西开，南山不再整面开窗。进深两间共用一道横架。
    b.fill(3139,70,1871,3142,74,1871,WHITE)
    b.fill(3139,70,1871,3142,70,1871,STONE)
    b.fill(3139,74,1863,3142,74,1863,tx)
    b.fill(3142,70,1863,3142,73,1863,post)
    for j in (1863,1867,1871):
        b.fill(3138,75,j,3143,75,j,tx)
        if j!=1867:continue
        for u,face in ((3139,'west'),(3142,'east')):
            b.set(u,74,j,'spruce_stairs[facing='+face+',half=top]')
    for i in range(8):
        u=3137+i
        k=min(i,7-i)
        y=76+(k+1)//2
        if y>76:
            b.fill(u,76,1863,u,y-1,1871,'dark_oak_planks')
            b.fill(u,76,1871,u,y-1,1871,WHITE)
        b.fill(u,y,1863,u,y,1872,'deepslate_tiles' if k%2 else 'deepslate_tile_slab')
        b.set(u,75,1872,'spruce_slab[type=top]')
        if y>76:b.fill(u,76,1872,u,y-1,1872,tx)
    for u in (3137,3144):
        b.fill(u,75,1863,u,75,1871,'dark_oak_slab[type=top]')
        for j in (1863,1867,1871):b.set(u,75,j,tx)
    # 两间之间不砌隔墙，案靠南山，借东窗采光。
    b.fill(3139,70,1870,3142,70,1870,'spruce_slab[type=top]')
    b.set(3139,70,1870,'spruce_stairs[half=top,facing=west]')
    b.set(3142,70,1870,'spruce_stairs[half=top,facing=east]')
    b.set(3139,71,1870,'flower_pot')
    b.set(3141,71,1870,'birch_pressure_plate')
    b.set(3141,70,1869,'spruce_stairs[facing=north]')
    b.fill(3142,70,1864,3142,70,1866,'spruce_slab')
    b.fill(3140,74,1867,3141,74,1867,'dark_oak_trapdoor[half=top]')


def shuimu_west_rooms(b):
    """秀清村南路 T0063。西两小间与阁南面出入有别，北退、南凸。
    内部不分实隔墙。前后槛窗、坐沿和西向通扇参图78推拟。"""
    post='stripped_spruce_log'
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    # 向南比阁的前檐柱列出三格，西端以斋东廊外柱为界。
    b.fill(3113,68,1866,3121,68,1876,STONE)
    b.fill(3113,69,1866,3121,69,1876,EDGE)
    b.fill(3114,69,1867,3120,69,1875,'spruce_planks')
    b.fill(3114,70,1867,3120,74,1875,'air')
    for j in (1866,1876):
        b.fill(3113,75,j,3121,75,j,tx)
        for u in (3113,3117,3121):
            b.set(u,70,j,'polished_diorite')
            b.fill(u,71,j,u,74,j,post)
            if u<3121:
                for a in range(u+1,u+4):
                    b.set(a,70,j,STONE)
                    b.set(a,71,j,tx)
                    b.fill(a,72,j,a,73,j,'brown_stained_glass_pane' if a==u+2 else GLASS)
                    b.set(a,74,j,'spruce_fence')
    # 明间横穿东西，两根短枋承梁。南边两坐槛平看溪口。
    for u in (3113,3117,3121):
        b.fill(u,75,1866,u,75,1876,tz)
        b.set(u,74,1867,'spruce_stairs[half=top,facing=north]')
        b.set(u,74,1875,'spruce_stairs[half=top,facing=south]')
    for u in (3113,3121):
        b.fill(u,70,1867,u,73,1869,'air')
        b.fill(u,74,1867,u,74,1875,tz)
        b.set(u,70,1870,'polished_diorite')
        b.fill(u,71,1870,u,74,1870,post)
    b.fill(3121,70,1874,3121,74,1875,WHITE)
    b.fill(3121,70,1874,3121,70,1875,STONE)
    b.fill(3113,70,1871,3113,73,1875,WHITE)
    b.fill(3113,70,1871,3113,70,1875,STONE)
    b.fill(3113,72,1871,3113,73,1872,GLASS)
    for j in (1873,1876):
        b.set(3113,70,j,'polished_diorite')
        b.fill(3113,71,j,3113,74,j,post)
    for u in (3114,3118):
        b.fill(u,70,1875,u+2,70,1875,'spruce_slab[type=top]')
        b.fill(u,71,1875,u+2,71,1875,'green_carpet')
    b.set(3117,70,1875,BEAM)
    b.set(3117,71,1875,'potted_azalea_bush')
    for j in (1866,1871,1876):
        b.fill(3113,75,j,3121,75,j,tx)
    # 较阁身低一层，西檐搭在侧廊，东山收在阁外柱皮。
    for j in range(1865,1878):
        n=min(j-1865,1877-j)
        h=76+n//2
        if n:
            for u in (3113,3121):
                if u==3121 and j<=1874:continue
                if h>76:b.fill(u,76,j,u,h-1,j,WHITE)
                b.set(u,h,j,'deepslate_tiles')
        b.fill(3113,h,j,3120,h,j,'deepslate_tile_slab' if n%2==0 else 'deepslate_tiles')
        if h>76:b.fill(3114,h-1,j,3120,h-1,j,'dark_oak_planks')
        if n in (1,3,5,6):
            if h>76:b.fill(3113,76,j,3114,76,j,tx)
            b.fill(3113,h,j,3114,h,j,'deepslate_tiles')
    b.fill(3113,75,1877,3121,75,1877,'spruce_slab[type=top]')
    b.fill(3113,75,1865,3120,75,1865,'spruce_slab[type=top]')
    for u in (3113,3117,3121):
        b.set(u,75,1877,tz)


def shuimu(b):
    """溪北三间阁，图76两面出廊，图78楼前通长眺廊、西横屋及东山墙。"""
    # 保留时赏斋和纳翠楼两端的口门。东廊在山房后转弯，穿过一间短屋入阁。
    # 转角与纳翠楼南附屋合做，见 nacui_lodge。
    x,z=3128,1868
    cols=(-7,-3,3,7)
    b.fill(x-8,69,z-6,x+8,69,z+6,EDGE)
    b.fill(x-7,69,z-5,x+7,69,z+5,'spruce_planks')
    b.fill(x-2,69,z+7,x+2,69,z+7,'stone_brick_stairs[facing=north]')
    # 楼面不另套一圈外围栏杆。南面檐柱之后是两格深的通廊。
    roll(b,x,z,78,7,5,3,[],axes=cols,porch=2,tall=7,through=False)
    b.fill(x-7,70,z-5,x+7,75,z+5,'air')
    b.fill(x-7,76,z-5,x+7,76,z+5,'spruce_planks')
    b.fill(x-2,76,z+7,x+2,76,z+7,'air')
    b.fill(x-7,78,z+5,x+7,78,z+5,'dark_oak_fence')
    for y in (70,78):
        for u in (-7,7):
            b.fill(x+u,y,z-5,x+u,y+5,z+3,WHITE)
            b.fill(x+u,y,z-5,x+u,y,z+3,STONE)
            b.fill(x+u,y+5,z-5,x+u,y+5,z+5,'dark_oak_log[axis=z]')
            if y==70:
                b.fill(x+u,y,z-1,x+u,y+3,z+1,'air')
                b.fill(x+u,y+4,z-1,x+u,y+4,z+1,BEAM)
            else:
                b.fill(x+u,y+1,z-2,x+u,y+3,z,GLASS)
        for j in (-5,3,5):
            b.fill(x-7,y+5,z+j,x+7,y+5,z+j,'dark_oak_log[axis=x]')
            for u in cols:
                b.fill(x+u,y,z+j,x+u,y+4,z+j,'stripped_spruce_log')
                if y==70:b.set(x+u,y,z+j,'polished_diorite')
                b.set(x+u,y+4,z+j,JADE)
            if j==5:continue
            for lo,hi in zip(cols,cols[1:]):
                for i in range(lo+1,hi):
                    if j==3 and abs(i)<2:
                        b.fill(x+i,y,z+j,x+i,y+3,z+j,'air')
                    else:
                        b.set(x+i,y,z+j,'spruce_planks')
                        sash='stripped_spruce_log' if abs(i) in (2,5) else GLASS
                        b.fill(x+i,y+1,z+j,x+i,y+3,z+j,sash)
                    b.set(x+i,y+4,z+j,'spruce_trapdoor[half=top]')
        b.fill(x-7,y+5,z,x+7,y+5,z,'dark_oak_log[axis=x]')
        b.set(x,y+4,z,LAMP)
    # 北窗下的双排梯和护栏。楼下让出直贯左右耳房的横路，楼上向南出眺廊。
    for k in range(8):
        a=x-4+k
        b.fill(a,69+k,z-4,a,69+k,z-3,'spruce_planks')
        b.fill(a,71+k,z-4,a,74+k,z-3,'air')
        b.fill(a,70+k,z-4,a,70+k,z-3,'spruce_stairs[facing=east]')
    b.fill(x-1,78,z-2,x+3,78,z-2,'dark_oak_fence')
    b.fill(x-1,78,z-4,x-1,78,z-3,'dark_oak_fence')
    b.fill(x+1,70,z-4,x+3,72,z-4,'bookshelf')
    b.fill(x-6,70,z+2,x-4,70,z+2,'spruce_slab[type=top]')
    b.fill(x-6,71,z+2,x-4,71,z+2,'light_gray_carpet')
    b.fill(x+4,78,z+2,x+6,78,z+2,'dark_oak_slab[type=top]')
    b.set(x+5,79,z+2,'birch_pressure_plate')
    b.set(x+5,78,z+1,'spruce_stairs[facing=north]')
    b.fill(x-6,78,z-4,x-6,80,z-2,'bookshelf')
    shuimu_west_rooms(b)
    shuimu_east_bays(b)
    # 门扇均向内收，保留两侧通路。
    for a in (3121,3135):
        b.fill(a,70,z-1,a,73,z+1,'air')
        b.fill(a,74,z-1,a,74,z+1,BEAM)
    # 图78两层之间有浅色挑沿。眺廊压边、底枋与檐柱对缝，
    # 上层南廊两端也收栏，南窗下平坐，视线仍能越过前栏。
    b.fill(3121,76,1874,3135,76,1874,'stripped_birch_log[axis=x]')
    b.fill(3121,77,1874,3135,77,1874,'dark_oak_slab')
    for u in cols:
        b.set(x+u,75,1874,'dark_oak_stairs[half=top,facing=north]')
        b.set(x+u,76,1874,'dark_oak_log[axis=z]')
        b.set(x+u,83,1874,'dark_oak_log[axis=z]')
        b.set(x+u,82,1874,'cut_sandstone')
        for side in (-1,1):
            if abs(side+u)<8:
                b.set(x+u+side,82,1873,'spruce_slab[type=top]')
    # 图76两侧复线至廊前，图78白色山面在前廊两端收住。
    # 两层都只转到最外一根檐柱。底层横穿两小间的门仍留在原侧面。
    for a in (3121,3135):
        for y in (70,78):
            b.set(a,y,1872,STONE if y==70 else BEAM)
            b.fill(a,y+1,1872,a,y+4,1872,WHITE)
            b.set(a,y+5,1872,'dark_oak_log[axis=z]')
            b.set(a,y,1873,'polished_diorite' if y==70 else BEAM)
            b.fill(a,y+1,1873,a,y+4,1873,'stripped_spruce_log')
            b.set(a,y+4,1873,JADE)
    # 图78阁前上层栏下的一线浅沿与暖色扶手，露出三段透空。
    for a in (3122,3123,3124,3126,3127,3128,3129,3130,3132,3133,3134):
        b.set(a,78,1873,'mangrove_fence')
        b.set(a,79,1873,'spruce_trapdoor[half=bottom]')
    # 楼梯下按踏步投影收成柜架，左右穿阁的路保留三格净宽。
    for i in range(2,8):
        a=3124+i
        b.fill(a,70,1864,a,68+i,1865,'spruce_planks')
        b.fill(a,70,1865,a,68+i,1865,'bookshelf' if i%3 else BEAM)
    b.fill(3129,70,1864,3131,72,1864,'bookshelf')
    # 楼上案前设独扇落地罩，南向看舫，眺廊不设正中横挡。
    b.fill(3131,78,1868,3131,82,1868,'stripped_spruce_log')
    b.fill(3131,82,1868,3131,82,1871,'dark_oak_slab[type=top]')
    b.set(3131,81,1869,'spruce_trapdoor[half=top]')
    b.set(3134,79,1870,'potted_bamboo')
    b.fill(3122,78,1870,3124,78,1870,'spruce_slab[type=top]')
    b.fill(3122,79,1870,3124,79,1870,'light_gray_carpet')
    b.set(3122,78,1869,BEAM)
    b.set(3122,79,1869,'lantern')


def shishang_gallery(b):
    """T0063 斋前通廊平接两翼。东西各五小跨，南五间，中跨留出方亭轴线。"""
    tz='dark_oak_log[axis=z]'
    tx='dark_oak_log[axis=x]'
    # 前廊脚面71，左右廊70，庭院69。两级按方块接坡，非实测踏跺数。
    for s in (-1,1):
        a=3100+12*s
        b.fill(a-1,68,1865,a+1,68,1885,STONE)
        b.fill(a-1,69,1865,a+1,69,1885,EDGE)
        b.fill(a,69,1865,a,69,1885,'spruce_planks')
        b.fill(a-1,70,1865,a+1,73,1885,'air')
        inward='east' if s<0 else 'west'
        outward='west' if s<0 else 'east'
        b.fill(a-s,70,1865,a-s,70,1866,'stone_brick_stairs[facing='+inward+']')
        for i in (a-1,a+1):
            b.fill(i,74,1865,i,74,1885,tz)
            for j in (1865,1867,1870,1873,1876,1879,1883,1885):
                # 东廊中段借两小间西山作外柱列。
                if i==3113 and 1866<=j<=1876:continue
                if i==a-s and j==1865:continue
                b.set(i,70,j,'polished_diorite')
                b.fill(i,71,j,i,72,j,RED)
                b.set(i,73,j,JADE)
            for j in (1867,1870,1873,1876,1879,1883):
                b.fill(a-1,74,j,a+1,74,j,tx)
        for v in (1869,1878):
            b.fill(a-s,69,v-1,a-s,69,v,'stone_brick_stairs[facing='+outward+']')
        for j in (1871,1874,1880,1881):
            b.set(a-s,70,j,'spruce_slab')
        # 侧廊低接斋屋前沿。北端两支短梁把步级收入檐下。
        b.fill(a-2*s,74,1865,a+s,74,1865,tx)
        for j in range(1865,1886):
            b.fill(a-1,75,j,a+1,75,j,'deepslate_tiles')
            b.set(a,76,j,'deepslate_tile_slab')
            for i in (a-2,a+2):
                if i==3114 and 1866<=j<=1876:continue
                b.set(i,75,j,'deepslate_tile_slab')
    b.fill(3088,68,1883,3112,68,1885,STONE)
    b.fill(3088,69,1883,3112,69,1885,EDGE)
    b.fill(3088,69,1884,3112,69,1884,'spruce_planks')
    b.fill(3088,70,1884,3112,73,1884,'air')
    # 两侧廊心通南廊，内外两排柱之间不另加落地板壁。
    for j in (1883,1885):
        b.fill(3088,74,j,3112,74,j,tx)
        for a in (3089,3093,3097,3103,3107,3111):
            b.set(a,70,j,'polished_diorite')
            b.fill(a,71,j,a,72,j,RED)
            b.set(a,73,j,JADE)
            b.fill(a,74,1883,a,74,1885,tz)
        b.fill(3088,75,j,3112,75,j,'deepslate_tiles')
        b.fill(3090,75,1884+2*(j-1884),3110,75,1884+2*(j-1884),'deepslate_tile_slab')
    b.fill(3088,75,1884,3112,75,1884,'deepslate_tiles')
    b.fill(3088,76,1884,3112,76,1884,'deepslate_tile_slab')
    for a in (3090,3094,3104,3108):
        b.fill(a,70,1885,a+1,70,1885,'spruce_slab')
    for a in (3091,3109):
        b.fill(a-1,69,1882,a+1,69,1882,'stone_brick_stairs[facing=south]')


def west_creek_return_130(b):
    """T0063 时赏斋西南廊角外的山石、斜界与溪口。墙低处顺石脚跌落。"""
    # 两端皆画石，中间细线与北面山脚另起一线。门口据图78位置推置，
    # 不设门楼。门内外原过脚土路不换底，不向河中续墙。
    def rock(x,z,h,cap=False):
        stones=('andesite','tuff','cobblestone','stone','mossy_cobblestone')
        for y in range(68,h+1):
            b.set(x,y,z,stones[(3*x+z*y+y*y)%5])
        if cap:b.set(x,h+1,z,'andesite_slab' if x%2 else 'mossy_cobblestone_slab')
    for z,row in [(1882,(0,0,0,70,0,0,0)), (1883,(0,70,72,73,71,70,69)),
                  (1884,(70,71,73,72,70,0,0)), (1885,(71,72,71,70,69,0,0)),
                  (1886,(72,71,70,69,0,0,0)),(1887,(0,70,69,0,0,0,0))]:
        for i,h in enumerate(row):
            if h:rock(3079+i,z,h,(i+z)%3==1)
    rock(3086,1883,70,True)
    rock(3086,1885,69,False)
    # 西水关北口至廊角的夹岸，保留原岸路上空四格。
    for x,z,h in ((3062,1901,69),(3063,1901,71),(3064,1901,70),
                  (3063,1902,69),(3064,1902,69),(3062,1903,69),
                  (3063,1903,70),(3062,1904,68),(3062,1896,70),
                  (3062,1895,71),(3063,1894,71),(3064,1894,70),
                  (3064,1893,72),(3065,1893,71),(3065,1892,70)):
        rock(x,z,h,(x+z)%2==0)
    # 退台分段收头，线宽按单墙。各折角共用一格。
    last=1895
    for x in range(3063,3079):
        z=1895-sum(x>=k for k in (3064,3065,3067,3068,3070,3072,3073,3076,3078))
        h=72+(x>=3066)+(x>=3074)
        for j in range(z,last+1):
            b.fill(x,68,j,x,h-3,j,STONE)
            b.fill(x,h-2,j,x,h-1,j,WHITE)
            b.set(x,h,j,'deepslate_tiles')
            b.set(x,h+1,j,'deepslate_tile_slab')
        last=z
    for j in (1896,1900):
        b.fill(3063,68,j,3063,70,j,STONE)
        b.fill(3063,71,j,3063,72,j,WHITE)
        b.fill(3063,73,j,3063,73,j,'deepslate_tiles')
        for i in (3062,3064):
            b.set(i,69,j,EDGE)
            b.fill(i,70,j,i,72,j,'stripped_dark_oak_log')
            b.set(i,72,1897 if j==1896 else 1899,'dark_oak_stairs[half=top,facing='+('north' if j==1896 else 'south')+']')
    for i in range(3062,3065):
        b.fill(i,73,1896,i,73,1900,'dark_oak_log[axis=z]')
        b.fill(i,74,1895,i,74,1901,'deepslate_tiles' if i==3063 else 'deepslate_tile_slab')
    b.fill(3063,75,1895,3063,75,1901,'polished_deepslate_slab')
    # 东西口循石路原标高，草地、基脚不挖。
    for i in (3062,3063,3064):
        for j in (1897,1899):
            b.fill(i,69,j,i,71,j,'air')
    # 从沿岸低地翻过小坡，入西廊留口。足下两道半级，不改原廊地。
    for i in (3085,3086):
        for j in range(1884,1895):
            h=69 if 1890<=j<=1893 else 68
            b.set(i,68,j,'andesite')
            b.set(i,h,j,PAVE if (i+j)%4 else EDGE)
            b.fill(i,h+1,j,i,73,j,'air')
            if j in (1889,1894):b.set(i,69,j,'andesite_slab')
    b.set(3086,69,1884,'stone_brick_stairs[facing=east]')


def shishang_court(b):
    """时赏斋。以图76的院落拓扑与图78的临溪亭作参照，石屏由院内两廊间距定位。"""
    # 斋中明间朝青云片，隔扇向两边收。两次间设透空罩，
    # 书案靠西南窗，东榻东北侧置案几。前廊走得到两旁叠落廊。
    for u in (3097,3103):
        b.fill(u,76,1855,u,76,1865,'dark_oak_log[axis=z]')
        for v in (1857,1863):
            b.fill(u,71,v,u,75,v,'stripped_spruce_log')
            b.set(u,71,v,'polished_diorite')
            side=1 if v<1860 else -1
            b.fill(u,75,v,u,75,v+side,'dark_oak_slab[type=top]')
            b.fill(u,71,v-side,u,72,v-side,'mangrove_planks')
            b.fill(u,73,v-side,u,74,v-side,'dark_oak_fence')
        b.fill(u,75,1859,u,75,1861,'spruce_trapdoor[half=top]')
    b.fill(3093,71,1856,3095,72,1856,'bookshelf')
    b.fill(3093,73,1856,3095,73,1856,'spruce_slab')
    b.set(3093,71,1857,'lectern[facing=south]')
    b.fill(3107,73,1857,3107,73,1862,'dark_oak_trapdoor[open=true,facing=west]')
    b.fill(3105,72,1857,3106,72,1857,'spruce_slab')
    b.set(3106,72,1861,'dark_oak_slab')
    b.fill(3105,71,1856,3107,71,1856,BEAM)
    b.set(3106,72,1856,'flower_pot')
    b.set(3105,72,1856,'birch_pressure_plate')
    b.fill(3090,77,1860,3110,77,1860,'dark_oak_log[axis=x]')
    for u in (3094,3106):
        b.set(u,76,1860,LAMP)
    for v in (1855,1865):
        b.fill(3098,75,v,3102,75,v,'mangrove_trapdoor[half=top]')
        for u in (3098,3102):
            b.fill(u,73,v,u,74,v,'spruce_fence')
    shishang_gallery(b)
    # 《时赏斋》有松阴满砌之句。松根偏西，枝从石左探向斋檐，
    # 不把院内读石和两侧落阶的通道挡死。
    b.fill(3090,68,1874,3092,68,1876,'coarse_dirt')
    b.fill(3091,69,1875,3091,75,1875,'spruce_log')
    b.fill(3091,75,1875,3092,75,1875,'spruce_log[axis=x]')
    b.fill(3092,76,1875,3092,81,1875,'spruce_log')
    b.set(3090,69,1875,'andesite')
    b.set(3092,69,1876,'cobblestone_slab')
    for y,d,k,r in ((76,-2,-3,2),(78,-2,3,2),(80,3,-2,2),(81,0,0,2)):
        u,v=3092+d,1875+k
        b.fill(3092,y,1875,u,y,1875,'spruce_log[axis=x]')
        b.fill(u,y,1875,u,y,v,'spruce_log[axis=z]')
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                if i*i+j*j>5:continue
                h=y+1+int(abs(i)+abs(j)<2)
                for a in range(y,h+1):
                    if b.get(u+i,a,v+j) in (None,'air'):
                        b.set(u+i,a,v+j,'spruce'+LEAF)
    # 院外方亭。图76外圈四柱、内一圈方格，图78见低檐临水。
    x,z=3100,1891
    b.fill(x-5,68,z-5,x+5,68,z+5,STONE)
    b.fill(x-5,69,z-5,x+5,69,z+5,EDGE)
    b.fill(x-3,69,z-3,x+3,69,z+3,'spruce_planks')
    for a in (-4,4):
        b.fill(x+a,75,z-4,x+a,75,z+4,'dark_oak_log[axis=z]')
        b.fill(x-4,75,z+a,x+4,75,z+a,'dark_oak_log[axis=x]')
        for c in (-4,4):
            b.fill(x+a,71,z+c,x+a,74,z+c,RED)
            b.set(x+a,70,z+c,'polished_diorite')
            b.set(x+a,74,z+c,JADE)
            b.set(x+a,74,z+c-c//4,'dark_oak_slab[type=top]')
            b.set(x+a-a//4,74,z+c,'dark_oak_slab[type=top]')
        b.fill(x+a,70,z-3,x+a,70,z+3,'mangrove_fence')
        b.fill(x+a-a//4,70,z-2,x+a-a//4,70,z+2,'spruce_slab')
    for a in (-2,2):
        b.fill(x+a,75,z-4,x+a,75,z+4,'dark_oak_log[axis=z]')
        b.fill(x-4,75,z+a,x+4,75,z+a,'dark_oak_log[axis=x]')
        for c in (-2,2):
            b.fill(x+a,70,z+c,x+a,74,z+c,'stripped_spruce_log')
            b.set(x+a,70,z+c,'polished_diorite')
            b.fill(x+a,74,z+c,x+a,74,z+c-c//2,JADE)
    b.fill(x-2,75,z,x+2,75,z,BEAM)
    b.set(x,74,z,LAMP)
    creek_pavilion_top(b,x,z)
    creek_pavilion_bank(b)
    b.fill(x-1,68,z+6,x+1,68,z+6,STONE)
    b.fill(x-1,69,z+6,x+1,69,z+6,'stone_brick_stairs[facing=north]')


def xiuqing_steps(b):
    """东北桥。T0063 两端密画踏跺，内段三格。栏外宽取全长约五分之一。
    分格不代替墩位。沿用原桥台、中央承重和两孔水线，只向外挑边石。
    """
    x,z=P(881,744)
    for i in range(-24,25):
        u=x+i
        r=abs(i)
        j=24-r
        if j>=5:b.water(u,z-4,u,z+4)
        # 斜道各占约 13/49。原三格升差拆作六次半级，平顶三间石板。
        n=min(6,max(0,(j-1)//2))
        h=68+n//2
        v=61 if j<5 or r<=1 else (67 if j<8 else 68 if j<13 else 69)
        b.fill(u,v,z-3,u,h,z+3,STONE)
        if v==67:
            side='west' if i<0 else 'east'
            b.fill(u,v,z-3,u,v,z+3,'stone_brick_stairs[facing='+side+',half=top]')
        b.fill(u,h,z-3,u,h,z+3,PAVE if r in (4,11) else EDGE)
        b.fill(u,h+1,z-3,u,h+3,z+3,'air')
        if n%2:b.fill(u,h+1,z-3,u,h+1,z+3,'smooth_stone_slab')
        # 图76和图92的踏线到内缘便收。以两侧收边石分出桥面和石阶，
        # 在半级高处向心扣斜边，顶面齐平接三格。正中旧路六次升差不动。
        if j<=13:
            for k in (-3,3):
                b.set(u,h,z+k,PAVE if j else 'polished_diorite')
                if n%2:
                    mat='polished_andesite_slab'
                    if j%2==0:
                        mat='polished_andesite_stairs[facing='+('east' if i<0 else 'west')+']'
                    b.set(u,h+1,z+k,mat)
        for k in (-4,4):
            # 两侧出一格。外檐不下新桩，不加早画的屏、顶。
            b.set(u,h,z+k,PAVE)
            if j>=5:b.set(u,h-1,z+k,'chiseled_stone_bricks' if r in (4,11,16) else STONE)
            if r in (4,11,16,21,24):
                b.set(u,h+1,z+k,'polished_diorite')
                b.set(u,h+2,z+k,'smooth_stone_slab')
            else:
                b.set(u,h+1,z+k,'diorite_wall')
                if n%2:b.set(u,h+2,z+k,'smooth_stone_slab')
    # 桥东落地，北侧坡脚偏低。两肩逐步收至原夹山路，南缘凹水不填。
    for u,a,c in ((3293,1823,1827),(3294,1824,1826)):
        b.fill(u,67,a,u,67,c,STONE)
        b.fill(u,68,a,u,68,c,PAVE)
        for t in (a,c):b.set(u,68,t,EDGE)
    b.fill(3292,68,1822,3292,68,1826,'polished_diorite')
    b.fill(3244,68,1822,3244,68,1826,'polished_diorite')
    # 河窄处两岸不齐。把挑边外原有的水面留出来，北口西窄，南口东折。
    b.water(x-16,z-6,x+20,z-6)
    b.water(x+11,z-5,x+12,z-5)
    b.water(x+20,z-5,x+20,z-5)
    b.water(x-19,z+6,x+22,z+6)
    b.water(x+13,z+5,x+14,z+5)
    b.water(x+20,z+5,x+22,z+5)
    b.water(x+22,z+2,x+22,z+4)
    # 桥头原有狭岸只换临水面的土层，不越水线。探出的端部低半级。
    for lo,hi,k in ((-20,-9,-5),(-20,-9,5),(13,19,-5),(15,19,5)):
        b.fill(x+lo,65,z+k,x+hi,66,z+k,STONE)
        b.fill(x+lo,67,z+k,x+hi,67,z+k,'andesite')
        # 岸石压顶紧贴踏道之外。去掉自动地表在半级收头上方留下的悬土。
        b.fill(x+lo,68,z+k,x+hi,68,z+k,'air')
        b.set(x+(hi if hi<0 else lo),67,z+k,'stone_brick_slab')
    # 西引岸低处留在原水线内。顺陆坡两折，自岸石回身登桥。
    b.land(3248,1810,3251,1817,66)
    # 桥外已有低滩的北首接回高岸，不再要从岸顶直跳。单级仅为游览推拟。
    b.set(3251,67,1810,'andesite_stairs[facing=north]')
    b.land(3247,1810,3247,1815,67)
    b.land(3244,1816,3247,1819,67)
    b.fill(3248,66,1816,3249,66,1817,'andesite')
    b.fill(3248,67,1816,3248,67,1817,'andesite_stairs[facing=west]')
    b.fill(3244,67,1816,3247,67,1817,EDGE)
    b.fill(3244,67,1818,3245,67,1819,PAVE)
    b.fill(3243,68,1818,3243,68,1819,'andesite_stairs[facing=west]')
    b.fill(3241,68,1818,3242,68,1824,EDGE)
    b.fill(3241,68,1823,3243,68,1825,PAVE)


def xiuqing_returns169(b):
    """别有洞天东北横桥。图76踏道外另有两边，样1203两端接岸。
    只在原挑边、干脚及西侧岸石折处收头。用料、半级与压顶作法推拟。
    """
    # 矮栏直段自动连成低横档，上方半板失去承面。踏段升高处换整块栏板。
    for side in (-1,1):
        for distance,y in ((20,69),(17,70),(13,71),(12,71)):
            for z in (1820,1828):
                b.set(3268+side*distance,y,z,'polished_diorite')
    # 桥内孔不落新脚。东南凹水在 X3290 贴栏下折入，左右石面分开。
    for x,z in ((3248,1820),(3248,1828),(3288,1820),
                (3288,1828),(3289,1828),(3291,1828)):
        b.fill(x,65,z,x,66,z,STONE)
        b.set(x,67,z,'andesite')
    # 西北门外压顶平接低岸。西南草坡转入岸石时分半级下。
    b.fill(3246,67,1819,3247,67,1819,'andesite')
    b.fill(3246,67,1829,3246,68,1829,'andesite')
    for x,z in ((3245,1830),(3247,1829)):
        b.set(x,67,z,'andesite')
        b.set(x,68,z,'andesite_stairs[facing=west]')


def xiuqing_ravine(b):
    """溪东两间横屋。T0063 在门内、山隙东首，样1704与样1203仍有短排。
    以南五间北端为尺。坐向依空地推为南向，不作扇薰榭，不接穿山廊。
    """
    # 样1203 山口向东曲折，两间在北唇，南唇退向石山。按干岸余量压低山肩。
    # 每个断面给出坡脚、脊线、坡脚和相对高差。谷头留出两列干路。
    shoulders=(
        ((1826,3299,3301,3303,1),(1830,3300,3304,3306,2),
         (1834,3302,3308,3314,3),(1838,3307,3312,3315,3),(1842,3311,3313,3314,1)),
        ((1840,3302,3303,3304,1),(1844,3304,3306,3310,2),
         (1850,3305,3310,3314,3),(1855,3306,3311,3321,3),
         (1858,3307,3316,3323,4),(1862,3311,3316,3320,2),(1864,3315,3317,3318,1)),
        ((1846,3325,3327,3328,1),(1849,3318,3324,3330,2),
         (1850,3316,3320,3329,2),(1851,3315,3319,3323,3),
         (1855,3313,3317,3321,3),(1858,3314,3316,3319,2)),
        ((1821,3323,3325,3326,1),(1826,3315,3321,3327,2),
         (1828,3318,3320,3331,3),(1832,3319,3323,3333,2),
         (1833,3319,3322,3325,1)))
    heights={}
    for rows in shoulders:
        for (a,*p),(e,*q) in zip(rows,rows[1:]):
            for z in range(a,e+1):
                lo,mid,hi,top=(round(u+(v-u)*(z-a)/(e-a)) for u,v in zip(p,q))
                for x in range(lo,hi+1):
                    edge=lo if x<mid else hi
                    h=round(top-(top-1)*abs(x-mid)/max(1,abs(edge-mid)))
                    heights[x,z]=max(heights.get((x,z),0),h)
    for (x,z),h in heights.items():
        b.land(x,z,x,z,68)
        if h>1:b.fill(x,69,z,x,67+h,z,'dirt')
        b.set(x,68+h,z,'grass_block')
    # 桥东两山间留干路。斜行入谷再折向屋前，不另跨东溪。
    for x,z,r,t in ((3293,1824,3308,1825),(3307,1826,3308,1830),
                    (3309,1829,3317,1830),(3316,1831,3317,1844),
                    (3318,1843,3332,1844),(3331,1845,3332,1852),
                    (3324,1851,3330,1852),(3324,1853,3325,1865)):
        b.land(x,z,r,t,68)
        b.fill(x,68,z,r,68,t,PAVE)
        b.fill(x,69,z,r,72,t,'air')
    # T0063 两间东侧与门线分开。用两列低路越过原地形的一格草埂。
    # 仅接到绿油门旧铺地西缘，门轴、墙和夹道不动。
    b.land(3333,1843,3347,1844,68)
    b.fill(3333,68,1843,3347,68,1844,'andesite')
    b.fill(3333,69,1843,3347,71,1844,'air')
    b.land(3322,1834,3336,1842,68)
    b.fill(3322,69,1834,3336,76,1842,'air')
    b.fill(3323,69,1834,3335,69,1841,STONE)
    b.fill(3324,69,1835,3334,69,1840,'spruce_planks')
    b.fill(3323,69,1841,3335,69,1841,EDGE)
    tx,tz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    wood='stripped_spruce_log'
    for x in (3324,3329,3334):
        b.fill(x,74,1834,x,74,1841,tz)
        for z in (1835,1840):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,73,z,wood)
        for z in (1836,1839):b.set(x,73,z,'dark_oak_slab[type=top]')
    # 山墙窄窗，南排两道门错向里侧，屋心横梁下通行。用素木案示坐憩尺度。
    for x in (3324,3334):
        b.fill(x,70,1836,x,70,1839,STONE)
        b.fill(x,71,1836,x,74,1839,WHITE)
        b.fill(x,71,1837,x,72,1838,GLASS)
        b.fill(x,73,1837,x,73,1838,'spruce_fence')
        b.fill(x,75,1836,x,75,1839,WHITE)
    for z in (1835,1840):
        b.fill(3323,74,z,3335,74,z,tx)
        for u in (3325,3330):
            b.fill(u,70,z,u+3,70,z,STONE)
            b.fill(u,71,z,u+3,73,z,WHITE)
            b.fill(u+1,71,z,u+2,72,z,GLASS)
            b.fill(u+1,73,z,u+2,73,z,'spruce_fence')
    for door,win in ((3327,3325),(3330,3332)):
        b.fill(door,70,1840,door+1,72,1840,'air')
        b.fill(door,73,1840,door+1,73,1840,tx)
        b.fill(door,69,1842,door+1,69,1842,'andesite_stairs[facing=north]')
        b.fill(win,71,1840,win+1,72,1840,GLASS)
        b.fill(win,73,1840,win+1,73,1840,'spruce_fence')
    for x in (3325,3333):
        b.fill(x,70,1837,x,70,1838,'dark_oak_slab[type=top]')
        b.set(x,70,1836,'spruce_planks')
        b.set(x,70,1839,'spruce_slab')
    b.set(3329,73,1837,LAMP)
    # 进深五格，灰瓦双坡。屋顶、台高与窗棂无单栋立样可据，均从小。
    for z in range(1834,1842):
        k=min(z-1834,1841-z)
        h=74+(k+1)//2
        mat=('deepslate_tile_slab[type=top]','deepslate_tile_slab','deepslate_tiles','deepslate_tile_slab')[k]
        b.fill(3323,h,z,3335,h,z,mat)
        if k==3:b.fill(3323,75,z,3335,75,z,tx)
    for x in (3323,3335):
        b.fill(x,74,1835,x,74,1840,tz)
    # 五间屋北山保持封闭，自山墙外侧抄入前廊第一间。
    b.fill(3324,68,1866,3325,68,1869,EDGE)
    b.fill(3325,69,1867,3325,69,1869,'andesite_stairs[facing=east]')

    # T0063 五间北山出细线至石嘴，短框靠廊。样1704可辨横接，样1203不辨门式。
    # 收山限于原路北面，山石东缘距廊约七格。脚下留四格平口，不臆加门楼。
    toe=((1862,3316,'2321'),(1863,3315,'2332'),(1864,3314,'13432'),
         (1865,3313,'1234421'),(1866,3312,'123454'),(1867,3312,'1244332'),
         (1868,3312,'2335421'),(1869,3311,'1233432'),(1870,3312,'133321'),
         (1871,3312,'22432'),(1872,3311,'122321'),(1873,3311,'13221'),
         (1874,3312,'211'))
    for j,west,section in toe:
        for x,k in enumerate(section,west):
            h=68+int(k)
            for y in range(69,h+1):
                mix=(x*3+y*7+j*5)%11
                stone='andesite' if mix<3 else 'cobblestone' if mix==6 else 'stone'
                if y<71 and mix in (1,4,8):stone='tuff'
                b.set(x,y,j,stone)
    for x,y,z in ((3318,71,1863),(3318,71,1864),(3318,71,1865),
                  (3318,70,1868),(3317,71,1869),(3317,70,1870),
                  (3316,70,1872),(3315,70,1873),(3314,70,1874)):
        b.set(x,y,z,'andesite_slab')
    # 北廊柱兼东界。西侧短垣收在石脚，灰瓦压墙，出口转向原有首间三格踏面。
    b.fill(3318,68,1866,3321,69,1866,STONE)
    b.fill(3318,70,1866,3321,71,1866,WHITE)
    b.fill(3318,72,1866,3321,72,1866,'deepslate_tile_slab')
    b.fill(3321,69,1866,3321,71,1866,'polished_andesite')
    b.set(3321,72,1866,'deepslate_tiles')
    b.fill(3322,68,1866,3325,68,1866,EDGE)
    b.fill(3323,68,1865,3323,68,1867,'andesite')


def xiuqing_east(b):
    """溪东五间。以两短排外缘相距21格校样1704、样1203的进深，取10格。
    东边与东短排齐，西廊到横廊。T0063的早期廊身比例只用于内分。
    """
    wood='stripped_spruce_log'
    tx,tz='dark_oak_log[axis=x]','dark_oak_log[axis=z]'
    x,z=3331,1876
    axes=(1866,1870,1874,1878,1882,1886)
    b.land(3326,1865,3336,1887)
    hall(b,x,69,z,21,11,5,1,'gable','gray','garden','w',1,7,1,interior=False)
    # 岸边两处旧踏步不挪，台明并入西柱下。保留原明间与后山过道。
    b.fill(3324,69,1875,3324,69,1877,'air')
    b.fill(3338,69,1875,3338,69,1877,'air')
    b.fill(3337,69,1875,3337,69,1877,'stone_brick_stairs[facing=west]')
    b.fill(3325,69,1875,3325,69,1877,'stone_brick_stairs[facing=east]')
    b.fill(3325,69,1865,3325,69,1866,'air')
    for t in (1865,1887):b.set(3337,69,t,'air')
    b.fill(3325,68,1865,3325,68,1866,PAVE)
    b.fill(3326,69,1866,3328,69,1886,EDGE)
    b.fill(3326,70,1866,3328,74,1886,'air')
    for j in axes:
        b.fill(3326,75,j,3336,75,j,tx)
        for u in (3326,3329,3336):
            b.set(u,70,j,'polished_diorite')
            b.fill(u,71,j,u,74,j,wood)
    for u in (3326,3329,3336):
        b.fill(u,75,1866,u,75,1886,tz)
    # 北山墙至槛柱，南端两格通横廊。五间逐缝落梁，檐下挑枋让出行走空间。
    b.fill(3327,70,1866,3328,70,1866,STONE)
    b.fill(3327,71,1866,3328,73,1866,WHITE)
    b.fill(3327,74,1866,3328,74,1866,tx)
    # 北山只留素壁，南山补齐便门两侧门框，不把通用山窗截在门中。
    b.fill(3330,71,1866,3332,73,1866,WHITE)
    for u in (3330,3332):b.fill(u,70,1886,u,73,1886,wood)
    for j in axes[:-1]:
        for u in (3329,3336):
            if j==1874:
                b.fill(u,70,j+1,u,73,j+3,'air')
                b.fill(u,74,j+1,u,74,j+3,'spruce_trapdoor[half=top]')
                continue
            b.fill(u,70,j+1,u,70,j+3,STONE)
            b.fill(u,71,j+1,u,71,j+3,'stripped_dark_oak_log[axis=z]')
            b.fill(u,72,j+1,u,73,j+3,GLASS)
            b.fill(u,72,j+2,u,73,j+2,wood)
            b.fill(u,74,j+1,u,74,j+3,'spruce_fence')
        for a in (j+1,j+3):b.set(3326,74,a,'spruce_slab[type=top]')
    for j in axes[1:-1]:
        b.fill(3330,74,j,3335,74,j,'stripped_spruce_log[axis=x]')
        b.fill(3327,74,j,3328,74,j,tx)
        b.set(3327,73,j,'dark_oak_stairs[facing=west,half=top]')
        b.set(3328,73,j,'dark_oak_stairs[facing=east,half=top]')
    for j in (1870,1882):
        b.set(3331,73,j,LAMP)
        b.fill(3334,70,j,3335,71,j,'spruce_planks')
        b.fill(3334,72,j,3335,73,j,'spruce_fence')
    # 窗案、短坐仍为推拟，只随东墙移位。南山便门与明间穿道均敞开。
    b.fill(3330,70,1867,3334,70,1867,'dark_oak_slab[type=top]')
    for u in (3330,3334):b.set(u,70,1867,BEAM)
    b.fill(3335,70,1883,3335,70,1885,'spruce_stairs[facing=east]')
    b.fill(3330,70,1883,3330,70,1885,'spruce_slab')
    # 旧岸机位的草坡，顺干岸补一阶，不截西边水线。
    b.land(3297,1880,3300,1880,67)
    b.set(3301,68,1880,'andesite_stairs[facing=east]')
    b.fill(3302,68,1880,3304,68,1880,PAVE)
    b.fill(3304,68,1876,3304,68,1879,PAVE)
    b.fill(3305,68,1876,3324,68,1876,PAVE)
    b.fill(3315,68,1877,3317,68,1886,PAVE)
    b.fill(3315,69,1886,3317,69,1886,'andesite_stairs[facing=south]')
    # 两排短屋间留天井，短廊在北，南面只留石路。原折廊沿西屋西檐过。
    b.land(3331,1886,3342,1906) # 留旧东屋台地，避免动及院东山脚。
    b.land(3315,1887,3337,1905)
    b.fill(3315,69,1887,3336,69,1905,PAVE)
    b.fill(3316,69,1904,3336,69,1904,EDGE)
    for u,f in ((3321,'e'),(3333,'w')):
        hall(b,u,69,1896,13,7,3,1,'juan','gray','garden',f,1,6,1,interior=False)
        s=1 if f=='e' else -1
        # 背扇改成低窗，东屋临墙封背，西屋面山廊另留门。
        rear=u-3*s
        if s<0:
            b.fill(rear,70,1895,rear,70,1897,STONE)
            b.fill(rear,71,1895,rear,73,1897,WHITE)
            b.fill(rear+2,69,1895,rear+2,69,1897,'air')
        else:
            b.fill(3316,69,1895,3318,69,1897,STONE)
        b.fill(u+5*s,69,1895,u+5*s,69,1897,EDGE)
        b.fill(u,70,1890,u,73,1890,'air')
        b.set(u,74,1890,BEAM)
        b.fill(u-2,70,1901,u+2,70,1901,'spruce_slab')
        b.fill(u-2,70,1892,u-1,70,1892,'dark_oak_slab[type=top]')
        b.set(u-2,70,1892,BEAM)
        b.fill(u-3,74,1894,u+3,74,1894,tx)
        b.set(u,73,1894,LAMP)
    # 与旧路同标高。北端贯通横廊，两列正面均朝着窄院。
    gallery(b,3316,69,1888,3336,1888,3)
    gallery(b,3316,69,1887,3316,1904,3)
    b.fill(3331,69,1886,3331,69,1888,PAVE)
    b.fill(3331,70,1886,3331,73,1888,'air')
    b.fill(3331,74,1886,3331,74,1888,tz)
    for u in (3321,3333):
        b.fill(u,70,1889,u,73,1890,'air')
        b.fill(u,74,1889,u,74,1890,tz)
    b.fill(3316,70,1896,3318,73,1896,'air')
    b.fill(3316,74,1896,3318,74,1896,tx)
    b.fill(3317,70,1904,3317,73,1904,'air')
    b.set(3317,74,1904,tx)
    for u in (3327,3336):
        b.set(u,69,1906,'stone_brick_stairs[facing=north]')
    xiuqing_inner_gallery(b)


def xiuqing_inner_gallery(b):
    """T0063 溪东两排三间北面的七格横廊与西排山侧廊。
    两廊共用角间。样1203 尚见横折、狭院与两短排，分格采用详图。
    罩、凳、窗扇和南山的走口为游览推拟，不把山西南的扇屋接到这里。
    """
    bx='dark_oak_log[axis=x]'
    bz='dark_oak_log[axis=z]'
    timber='stripped_spruce_log'
    # 先收去原通廊的疏柱，瓦面、廊心、北口原石阶仍在旧位。
    # 西角接三格侧廊，两排正面取对缝，过门的柱位依像素比例就近避开。
    cols=(3315,3318,3320,3324,3326,3330,3334,3336)
    for j in (1887,1889):
        b.fill(3315,70,j,3336,73,j,'air')
        b.fill(3315,74,j,3336,74,j,bx)
    b.fill(3317,74,1888,3335,74,1888,'spruce_slab[type=top]')
    for u in cols:
        b.fill(u,74,1887,u,74,1889,bz)
        for j in (1887,1889):
            b.set(u,70,j,'polished_diorite')
            # 两端角柱和转角用整木。中柱用细木，留出两柱间的侧向视线。
            b.fill(u,71,j,u,72,j,timber if u in (3315,3336) else 'spruce_fence')
            b.set(u,73,j,JADE)
    for l,r in zip(cols,cols[1:]):
        for j in (1887,1889):
            b.fill(l+1,73,j,r-1,73,j,'spruce_trapdoor[half=top]')
            if r-l>=3:
                b.set(l+1,73,j,'dark_oak_stairs[facing=west,half=top]')
                b.set(r-1,73,j,'dark_oak_stairs[facing=east,half=top]')
    # 五间屋的西廊在南山尽处直通横廊。原通明间的便门另留。
    b.fill(3327,70,1886,3328,73,1886,'air')
    b.fill(3327,74,1886,3328,74,1886,bx)
    b.fill(3327,69,1886,3328,69,1888,EDGE)
    b.fill(3326,74,1886,3326,74,1889,bz)
    b.fill(3329,74,1886,3329,74,1889,bz)
    # 西短排背廊同山墙逐间对缝，廊柱与屋柱并列，中间两格供行走。
    # 前后两次间设坐槛。明间正西敞开，保留转入山石小径的原出口。
    for j in (1893,1898):
        for u in (3315,3317):
            b.fill(u,70,j,u,73,j,'air')
    b.set(3316,74,1893,'spruce_slab[type=top]')
    for j in (1890,1894,1898,1902):
        b.set(3315,70,j,'polished_diorite')
        b.fill(3315,71,j,3315,72,j,timber if j in (1890,1902) else 'spruce_fence')
        b.set(3315,73,j,JADE)
        b.fill(3315,74,j,3318,74,j,bx)
        b.set(3317,73,j,'dark_oak_stairs[facing=east,half=top]')
    for j in (1892,1900):
        b.fill(3315,70,j-1,3315,70,j+1,'spruce_slab')
        b.set(3315,70,j-1,'spruce_stairs[facing=north]')
        b.set(3315,70,j+1,'spruce_stairs[facing=south]')
        b.fill(3315,73,j-1,3315,73,j+1,'spruce_trapdoor[half=top]')
        # 近廊窗：中竖框、下槛、上部短格。启扇分列于明间两侧。
        for u in (3318,3324,3330):
            b.fill(u,70,j-1,u,70,j+1,'stripped_dark_oak_log[axis=z]')
            b.fill(u,71,j-1,u,72,j+1,GLASS)
            b.fill(u,73,j-1,u,73,j+1,'brown_stained_glass_pane')
            b.fill(u,71,j,u,73,j,timber)
    for u,side in ((3318,'west'),(3324,'east'),(3330,'east')):
        # 东屋向室内收扇，天井东沿的直路留通。明间仍通三格。
        v=u+(-1 if side=='west' else 1)
        for j in (1894,1898):
            b.fill(v,70,j,v,71,j,'stripped_acacia_log')
            b.set(v,72,j,'spruce_fence')
        b.fill(u,73,1895,u,73,1897,'spruce_trapdoor[half=top]')
    # 南北短墙下的退座与窗案分开，两屋均留自北口正入明间的通道。
    for u in (3321,3333):
        for j in (1894,1898):
            b.fill(u-2,74,j,u+2,74,j,bx)
            for side in (-1,1):
                x=u+side*2
                b.set(x,73,j,'dark_oak_stairs[facing='+('east' if side>0 else 'west')+',half=top]')
        b.fill(u-2,70,1901,u+2,70,1901,'spruce_slab[type=top]')
        b.fill(u-1,71,1901,u+1,71,1901,'light_gray_carpet')
        b.fill(u-1,72,1902,u+1,73,1902,GLASS)
        b.fill(u,72,1902,u,73,1902,timber)
        b.fill(u-1,71,1902,u+1,71,1902,'stripped_spruce_log[axis=x]')
        # 北口两侧小隔，低槛上置短扇，西屋既有西门不收窄。
        b.fill(u+2,70,1894,u+2,71,1894,'spruce_planks')
        b.set(u+2,72,1894,'spruce_fence')



def east_creek_corner_136(b):
    """清华 T0063 东溪长冈后、东南墙角三格。样1203和书00005462仍见纵排。
    与北面横屋分置。立面未详，按西面小屋推拟，留两道墙脚散水，不借墙开门。
    """
    # 墙体在东 X3377、南 Z2030。坐东向西，面阔五、六、五，山深六。
    x0,x1=3367,3373
    ribs=(2010,2015,2021,2026)
    stone='stone_bricks'
    wood='stripped_spruce_log'
    tie='dark_oak_log[axis=x]'
    long='dark_oak_log[axis=z]'
    b.fill(3366,68,2009,3374,68,2027,stone)
    b.fill(3366,69,2009,3374,69,2027,EDGE)
    b.fill(3367,69,2010,3373,69,2026,'polished_andesite')
    b.fill(3368,69,2011,3372,69,2025,'spruce_planks')
    b.fill(3366,70,2009,3374,75,2027,'air')
    # 台下散水贴原地面，后檐距墙三格。明间一跑短阶，不在墙里开通口。
    for z in range(2008,2029):
        for x in (3365,3375):
            b.set(x,68,z,'stone' if (z+x)%4 else 'andesite')
    for z in (2008,2028):
        b.fill(3366,68,z,3374,68,z,'andesite')
    b.set(3365,69,2022,'air')  # 散水上原草丛退净
    b.fill(3365,69,2016,3365,69,2020,'stone_brick_stairs[facing=east]')
    for z in (2015,2021):
        b.set(3365,69,z,EDGE)
    for x in (3362,3363,3364):
        b.fill(x,68,2016,x,68,2020,'gravel' if x==3362 else PAVE)
    # 山墙封到檩底，后檐不开门。西侧两段窗下收矮槛。
    b.fill(x1,70,2010,x1,74,2026,'light_gray_terracotta')
    b.fill(x1,70,2010,x1,70,2026,stone)
    for z in (2010,2026):
        for x in range(x0,x1+1):
            b.set(x,70,z,stone)
            b.fill(x,71,z,x,77-abs(x-3370),z,'light_gray_terracotta')
    for z in ribs:
        for x in (x0,x1):
            b.set(x,70,z,EDGE)
            b.fill(x,71,z,x,74,z,wood)
            b.set(x,75,z,long)
        b.fill(3366,74,z,3374,74,z,tie)
        for x in (3368,3372):
            b.set(x,75,z,wood)
        b.fill(3368,76,z,3372,76,z,tie)
        b.set(3370,77,z,wood)
    for x in (3368,3372):
        b.fill(x,76,2010,x,76,2026,long)
    b.fill(3370,78,2009,3370,78,2027,long)
    for x in (x0,x1):
        b.fill(x,75,2009,x,75,2027,long)
    for z0 in (2011,2022):
        for z in range(z0,z0+4):
            b.set(x0,70,z,stone)
            b.set(x0,71,z,long)
            b.fill(x0,72,z,x0,73,z,wood if z in (z0,z0+3) else GLASS)
            b.set(x0,74,z,BEAM)
    for z in (2016,2020):
        b.fill(x0,70,z,x0,73,z,wood)
        b.fill(3368,70,z,3368,71,z,'spruce_planks')
        b.fill(3368,72,z,3368,73,z,'spruce_fence')
    b.fill(x0,74,2016,x0,74,2020,long)
    # 梁间短木吊灯，次间内窗下加低槛。均按小屋构造推拟。
    for z in (2016,2020):
        b.set(3370,77,z,long)
        b.set(3370,76,z,LAMP)
    for z in (2011,2022):
        b.fill(3368,70,z,3368,70,z+3,'spruce_slab')
    # 两坡灰瓦，端山压边；檐下椽头与檩相交，不伸进旧墙顶。
    for d,side in ((-1,'east'),(1,'west')):
        for z in range(2009,2028):
            end=z in (2009,2027)
            for x in (3370+4*d,3370+3*d):
                b.set(x,75,z,long if x==3370+3*d else tie)
                b.set(x,76,z,'deepslate_tiles' if end else 'deepslate_tile_slab')
            for k in (1,2):
                x=3370+k*d
                b.set(x,78-k,z,long if k==2 else tie)
                b.set(x,79-k,z,'deepslate_tiles' if end else 'deepslate_tile_stairs[facing='+side+']')
            b.set(3370+5*d,75,z,'deepslate_tile_slab[type=top]')
    b.fill(3370,79,2009,3370,79,2027,'deepslate_bricks')
    b.fill(3370,80,2009,3370,80,2027,'deepslate_brick_slab')
    for z in (2009,2027):
        b.set(3370,80,z,'deepslate_bricks')
        for x in range(3367,3374):
            b.set(x,75,z,tie)
    # 图76南横屋前两笔坡石，东长西短。低处顺旧登蹬断开，留出中间平地。
    tips=((3267,1933,1),(3267,1934,2),(3266,1935,3),(3266,1936,2),(3266,1937,1),
          (3288,1932,1),(3289,1933,3),(3290,1934,4),(3290,1935,3),(3289,1936,1),
          (3289,1940,2),(3288,1941,4),(3287,1942,3),(3286,1943,3),
          (3285,1944,2),(3284,1945,2),(3283,1945,1),(3282,1946,1),(3281,1946,1))
    ridge={}
    for x,z,h in tips:
        for dx,dz in ((0,0),(-1,0),(1,0),(0,-1),(0,1)):
            i,j=x+dx,z+dz
            if (1937<=j<=1939 and i>=3280) or i<=3264:continue
            ridge[i,j]=max(ridge.get((i,j),0),h-(dx!=0 or dz!=0)*2)
    for (x,z),h in ridge.items():
        if h<=0:continue
        floor=70 if z>=1940 else 69
        b.set(x,68,z,'tuff')
        for y in range(69,floor+h):
            b.set(x,y,z,('tuff','andesite','stone','mossy_cobblestone')[(x+3*z+y*y)%4])
        if (x+2*z)%3==0:
            b.set(x,floor+h,z,'andesite_slab')


def east_creek_south_bank_153(b):
    """东溪南横屋背后。沿现溪南唇收两段短石，折回东山，不挪水面或另造扇榭。"""
    # T0063 石笔向东北挑出再折向东南。样1203只取弯岸、短屋、转廊相对次序。
    # 每项为 X、原地面块高、石顶脚面。顺岸断续露石，仍留夹土和两处草岸。
    shore=(
        (1916,((3264,67,68.5),)),
        (1915,((3263,67,68.5),(3265,67,68),(3266,67,68))),
        (1914,((3262,66,67.5),(3263,66,68),(3264,66,68.5),(3265,67,68),(3267,67,68))),
        (1913,((3264,66,68),(3265,66,67.5),(3267,66,67.5),(3268,66,67))),
        (1912,((3264,66,67),(3265,66,67.5),(3266,66,67),(3268,66,67),(3270,66,67.5))),
        (1911,((3267,66,67.5),(3268,66,68),(3270,66,68),(3271,66,67.5),(3273,66,67))),
        (1910,((3269,66,67.5),(3270,66,67.5),(3271,66,67),(3272,66,67),
               (3275,66,67),(3278,66,67.5),(3280,66,68),(3281,66,68.5),(3282,67,68))),
        (1909,((3274,66,67),(3275,66,67.5),(3276,66,68),(3277,66,67.5),
               (3279,66,68.5),(3280,66,69),(3281,66,69.5),(3282,67,69),
               (3283,67,68.5),(3285,67,68.5))),
        (1908,((3276,66,67.5),(3277,66,67),(3278,66,67.5),(3279,66,68),
               (3280,66,68.5),(3281,66,69),(3282,66,69.5),(3283,66,69),
               (3284,67,69),(3285,67,68.5))),
        (1907,((3280,66,67.5),(3282,66,68),(3283,66,68.5),(3284,66,68),(3285,66,67.5))),
        (1906,((3283,66,67.5),(3284,66,67))),
    )
    stones=('andesite','tuff','mossy_cobblestone','stone')
    for z,row in shore:
        for x,ground,top in row:
            for y in range(ground,int(top)):
                b.set(x,y,z,stones[(x+3*z+y*y)%4])
            if top!=int(top):
                b.set(x,int(top),z,'andesite_slab' if (x+z)%3 else 'mossy_cobblestone_slab')
    # 后阶西北斜面两处卧石接土坡。收在草岸之内，留出阶下三列平地。
    for x,z,y in ((3279,1914,67),(3279,1913,67),(3278,1911,67)):
        b.set(x,y,z,'andesite')
    b.set(3279,68,1914,'andesite_slab')
    # 南廊西梢为端柱间的短跨，梁底收木托。西出口照旧贯通，不据双线封墙。
    for z,side in ((1926,'north'),(1927,'south')):
        b.set(3266,74,z,'dark_oak_stairs[half=top,facing='+side+']')


def east_creek_house(b):
    """T0063 东溪南横屋。样1704、1203校朝向与位置。南侧窄带接廊，不立景名。"""
    b.land(3265,1917,3287,1929)
    # 西北脚干岸稍低，台明下补齐落脚，避开溪底。厅内净空不留树梢。
    b.fill(3265,68,1917,3268,68,1919,'andesite')
    b.fill(3265,70,1917,3287,76,1929,'air')
    hall(b,3276,69,1923,21,11,3,1,'gable','gray','garden','s',1,7,1,interior=False)
    # 三间进深取图上长短边比。向里收一格，让廊轴落在南檐柱与槛窗之间。
    for x in range(3266,3287):
        for y in range(70,76):
            b.set(x,y,1925,b.get(x,y,1926) or 'air')
            b.set(x,y,1926,'air')
    # 端山封至廊内皮，收住木框。东西外檐下两格净通。
    for x in (3266,3286):
        b.set(x,70,1925,EDGE)
        b.fill(x,71,1925,x,74,1925,RED)
        b.fill(x,75,1925,x,75,1928,'dark_oak_log[axis=z]')
    for x in (3272,3280):
        b.fill(x,75,1925,x,75,1928,'dark_oak_log[axis=z]')
        b.set(x,74,1926,LAMP)
    # 北面未见跨沟通廊。收为槛窗，主阶朝南院，明间门扇贴柱打开。
    b.fill(3273,69,1916,3279,69,1916,'air')
    b.fill(3281,69,1916,3283,69,1916,'stone_brick_stairs[facing=south]')
    for x in (3273,3279):
        for z in (1918,1925):
            b.fill(x,70,z,x,73,z,'spruce_planks')
    b.fill(3274,70,1918,3278,70,1918,STONE)
    for x in range(3274,3279):
        b.fill(x,71,1918,x,73,1918,GLASS if x!=3276 else 'stripped_dark_oak_log')
        b.set(x,74,1918,BEAM)
    for x in (3274,3278):
        b.fill(x,70,1925,x,73,1925,'stripped_dark_oak_log')
        b.set(x,70,1924,'spruce_planks')
        b.fill(x,71,1924,x,73,1924,'spruce_fence')
    b.fill(3274,74,1925,3278,74,1925,'dark_oak_log[axis=x]')
    b.fill(3273,70,1930,3279,72,1930,'air')
    b.fill(3273,68,1931,3279,68,1931,PAVE)
    b.fill(3273,69,1931,3279,71,1931,'air')
    # 前阶与山墙外留一道散水。台明西侧可贴墙绕至后檐，再从东北角落回土岸。
    b.fill(3265,68,1931,3272,68,1931,'andesite')
    b.fill(3265,69,1930,3266,69,1930,'stone_brick_stairs[facing=north]')
    b.fill(3265,70,1930,3266,72,1931,'air')
    b.fill(3281,70,1915,3283,72,1916,'air')


def east_creek_spur_159(b):
    """样1203与故宫书00005462，溪东两带石山向岸收头。
    不沿早样扇弧入水。顺现状土坡在高岸和低矶间留草隙，石高及半级推拟。
    """
    # 贴原两层岸线保护低草径。叠石进入占地表后会改变邻列距建筑的距离，
    # 不锁原高度会在石间生出高土埂。逐带仅取干地，留出池面、芦脚和南屋后阶。
    for z0,z1,x0,x1,x2 in (
        (1888,1898,3290,3293,3295),
        (1899,1899,3289,3292,3295),
        (1900,1900,3289,3292,3294),
        (1901,1901,3288,3291,3294),
        (1902,1902,3287,3291,3294),
        (1903,1903,3287,3290,3293),
        (1904,1904,3287,3289,3292),
        (1905,1905,3287,3288,3292),
    ):
        b.land(x0,z0,x1-1,z1,66)
        b.land(x1,z0,x2,z1,67)
    # Z、起点X、原地面方块高、各列石顶脚高。0 留原土、苔或草。
    # 西口下接两丛低石。中段保留临溪苇脚，南面卧石转向廊北。
    ribs=(
        (1889,3294,67,(68,68.5)),
        (1890,3294,67,(68.5,69)),
        (1891,3292,66,(68,)),
        (1891,3293,67,(68.5,68,68.5)),
        (1892,3291,66,(67,67.5)),
        (1892,3293,67,(68,68,68.5)),
        (1893,3291,66,(67,67.5)),
        (1893,3293,67,(68,68,68.5)),
        (1894,3292,66,(67.5,)),
        (1894,3293,67,(68.5,68,68.5)),
        (1895,3294,67,(68.5,69)),
        (1896,3295,67,(68.5,)),
        (1898,3293,67,(68,68.5)),
        (1899,3292,67,(68,68.5,69,69)),
        (1900,3289,66,(67,67,67.5)),
        (1900,3292,67,(68,69,69.5)),
        (1900,3295,68,(69.5,)),
        (1901,3288,66,(67,68,67.5)),
        (1901,3291,67,(68,68,68.5,69)),
        (1901,3295,68,(69,)),
        (1902,3288,66,(67.5,68,68)),
        (1902,3291,67,(68,68,68,68.5)),
        (1903,3287,66,(67,67.5,68)),
        (1903,3290,67,(68.5,68,68,68.5)),
        (1904,3288,66,(67,)),
        (1904,3289,67,(68,68,0,68.5)),
        (1904,3293,68,(69,)),
        (1905,3287,66,(67,)),
        (1905,3292,67,(68.5,)),
    )
    rock=('andesite','tuff','stone','mossy_cobblestone','tuff')
    for z,left,base,tops in ribs:
        for x,top in enumerate(tops,left):
            if not top:
                continue
            for y in range(base,int(top)):
                b.set(x,y,z,rock[(x+z*z+y*3)%5])
            if top!=int(top):
                b.set(x,int(top),z,'mossy_cobblestone_slab' if (x+z)%4==0 else 'andesite_slab')

    # 折廊西梢北檐，原立柱之间只收两格踏口，西端栏和南面坐槛照旧。
    for x in (3297,3298):
        b.set(x,69,1906,'andesite_stairs[facing=south]')
    # 仅在坐槛上方成对承枋，北面保持通透，避开山石观景轴线。
    b.set(3296,73,1908,'dark_oak_stairs[facing=west,half=top]')
    b.set(3300,73,1908,'dark_oak_stairs[facing=east,half=top]')


def east_rock_walk(b):
    """东溪两院之间，出西屋背廊沿山南麓西折，分两蹬落向横屋东山。"""
    path=((3316,1904),(3311,1904),(3311,1910),(3307,1907),(3295,1907))
    south=((3299,1907),(3299,1917),(3291,1917),(3291,1927),(3286,1927))
    for line in (path,south):
        for (x,z),(u,v) in zip(line,line[1:]):
            gallery(b,x,69,z,u,v,3)
    # 东溪南折。样1203校横屋位置，T0063三处方转间。两段端柱移到阴阳角，
    # 补齐转间台面及檐角。柱位和木作依廊宽推拟，原轴与灯位不变。
    for x,z,d in ((3299,1917,1),(3291,1917,-1),(3291,1927,1)):
        for u,v in ((x+d,z),(x,z+d)):
            b.fill(u,70,v,u,73,v,'air')
            b._timber_posts.discard((u,69,v))
        b.set(x+d,69,z+d,'stone_bricks')
        for t in (d,-d):
            u,v=x+t,z+t
            b.set(u,70,v,'smooth_stone')
            b.fill(u,71,v,u,72,v,'stripped_mangrove_log')
            b.set(u,73,v,'dark_prismarine')
            b.set(u,74,v,'dark_oak_log')
            b._timber_posts.add((u,69,v))
        b.set(x+d,74,z,'dark_oak_log[axis=z]')
        b.set(x,74,z+d,'dark_oak_log[axis=x]')
        b.set(x+d,75,z+d,'deepslate_tiles')
        for i,j in ((1,2),(2,1),(2,2)):
            b.set(x+i*d,75,z+j*d,'deepslate_tile_slab')
    # 西边山廊与旧路相接。
    b.fill(3316,70,1887,3316,73,1887,'air')
    b.set(3316,74,1887,BEAM)
    # 廊端与横屋共东梢柱。避让南檐旧柱，合脊下只留一道过梁。
    b.fill(3286,70,1926,3289,73,1927,'air')
    b.fill(3286,74,1925,3286,74,1928,'dark_oak_log[axis=z]')
    for x,z in ((3299,1917),(3291,1927)):
        b.set(x,73,z,LAMP)
    # 岸侧坐槛在分岔处断开。保留两檐柱和登山的石磴，廊下向西只到干岸。
    b.fill(3295,70,1907,3295,70,1908,'spruce_fence')
    for a,d in ((3296,3297),(3301,3304)):
        b.fill(a,70,1908,d,70,1908,'spruce_slab[type=top]')
    for x in (3295,3301,3307):
        b.fill(x,70,1908,x,72,1908,'stripped_spruce_log')
    # 密石围着一折山径。随图取北、东、南三面山石及中间回折的石脊，压缩临水一面。
    spurs=((3299,1890,2,3,4),(3302,1889,3,2,5),(3306,1889,3,2,3),
           (3310,1891,2,4,5),(3312,1895,1,4,3),(3311,1900,2,3,5),
           (3309,1903,2,2,4),(3301,1903,3,2,4),(3299,1900,2,3,5),
           (3299,1895,1,3,3),(3304,1895,1,3,5),(3304,1899,1,1,3),
           (3308,1896,1,3,3))
    stone={}
    for a,d,rx,rz,h in spurs:
        for i in range(-rx,rx+1):
            for j in range(-rz,rz+1):
                r=(i/rx)**2+(j/rz)**2
                if r>1.12:continue
                key=a+i,d+j
                stone[key]=max(stone.get(key,0),h-round((h-1)*r)+((i+2*j)%3==1))
    for (x,z),h in sorted(stone.items()):
        for y in range(69,69+h):
            b.set(x,y,z,('andesite','stone','tuff','cobblestone')[(2*x+z+y*y+x//3)%4])
    for j in range(7):
        h=69+min(j,3)
        b.fill(3305,69,1906-j,3306,h,1906-j,STONE)
        b.fill(3305,h+1,1906-j,3306,h+4,1906-j,'air')
        if j in (1,2,3):b.fill(3305,h,1906-j,3306,h,1906-j,'stone_brick_stairs[facing=north]')
    # 山顶平石折向西，循两脊之间的石磴回到山下。
    for x in range(3301,3308):
        b.fill(x,69,1899,x,72,1900,'andesite')
        b.fill(x,73,1899,x,76,1900,'air')
    for j in range(8):
        h=72-min(3,j)
        b.fill(3301,69,1898-j,3302,h,1898-j,'andesite')
        b.fill(3301,h+1,1898-j,3302,h+4,1898-j,'air')
        if j in (0,1,2):b.fill(3301,h,1898-j,3302,h,1898-j,'stone_brick_stairs[facing=south]')
    for x in range(3297,3302):
        b.fill(x,69,1892,x,69,1893,PAVE)
        b.fill(x,70,1892,x,73,1893,'air')
    # 石脊西口沿原端石落半级接土岸，保留折回及向溪的两条去路。
    b.fill(3297,69,1892,3297,69,1893,'andesite_stairs[facing=east]')

    # R106。图76山中点线绕内脊，在北腰折回。旧两蹬和西出口都保留。
    # 石峡东股从高磴侧身折进，绕过小峰再向西会合。无据添亭或向溪心架桥。
    def shelf(u,v,y,top):
        if y>69:b.fill(u,69,v,u,y-1,v,'tuff' if (u+v)%3 else 'stone')
        b.set(u,y,v,top)
        b.fill(u,y+1,v,u,75,v,'air')

    # 从廊上来的磴口向东北转。外股向东让开石舌再下磴，内股贴脊直下。
    for u in (3308,3309):
        for v in (1899,1900):
            shelf(u,v,72,'andesite' if (u+v)%2 else 'tuff')
    for u in (3309,3310):
        for v in range(1892,1899):
            if v in (1898,1894):
                shelf(u,v,72 if v==1898 else 71,'andesite_stairs[facing=south]')
            else:
                shelf(u,v,71 if v>1894 else 70,'andesite' if (u+v)%3 else 'tuff')
    for v,h in ((1895,72),(1896,73),(1897,72)):
        b.fill(3309,69,v,3309,h,v,'tuff')
        b.set(3309,h,v,'andesite_stairs[facing=west]' if v==1896 else 'andesite_slab')
    shelf(3310,1899,72,'stone')
    for u in range(3303,3310):
        for v in (1892,1893):
            if u==3305:shelf(u,v,70,'andesite_stairs[facing=east]')
            else:shelf(u,v,69+(u>3305),'andesite' if (u+v)%4 else 'stone')
    for u in (3306,3307):
        for v in range(1894,1899):
            if v in (1897,1896):
                shelf(u,v,72-(1897-v),'andesite_stairs[facing=south]')
            else:
                shelf(u,v,72 if v==1898 else 70,'stone' if u==3306 else 'andesite')
    # 内外两股夹一条石肋，收尖处要能越过它看见折返的去路。
    for v,h in ((1894,71),(1895,73),(1896,73),(1897,72),(1898,71)):
        b.fill(3308,69,v,3308,h,v,'tuff')
        b.set(3308,h,v,'andesite' if v%2 else 'mossy_cobblestone')
        b.set(3308,h+1,v,'andesite_slab' if v!=1896 else 'andesite_stairs[facing=south]')
    for u,v,h in ((3305,1897,70),(3305,1898,71),(3304,1898,72),
                  (3306,1891,71),(3307,1891,71),(3308,1891,71)):
        b.fill(u,69,v,u,h,v,'tuff')
        b.set(u,h+1,v,'mossy_cobblestone_slab')
    # 贴山一面用碎石收拾踏道外露的直砖帮，保留基础与原来六级踏面。
    for z0 in range(1901,1907):
        h=69+min(1906-z0,3)
        for u in (3305,3306):
            for y in range(69,h):
                b.set(u,y,z0,('andesite','tuff','stone')[(u+y+z0)%3])
            if z0 not in (1903,1904,1905):
                b.set(u,h,z0,'andesite' if u==3305 else 'stone')

    # R112。图76山中点线在南口偏折，样1203可辨南带石纹。原磴两侧的
    # 草底凹槽不见于样图。只以露石衔接山肩，保留双列正磴、转柱与廊下净空。
    # 各行从西向东列石顶脚高，半级和具体落脚处为推拟，0 表示保留原峰。
    shoulders = (
        # Z      X3301 至 3304             X3307 至 3310
        (1901, (73, 72.5, 72.5, 72.5), (72.5, 73,   73.5, 0)),
        (1902, (0,  0,    72,   72),   (72.5, 72.5, 0,    73.5)),
        (1903, (0,  0,    0,    71.5), (72,   0,    0,    0)),
        (1904, (0,  0,    0,    71),   (71.5, 0,    0,    0)),
        (1905, (0,  70.5, 71,   70.5), (0,    70.5, 0,    0)),
    )
    rock = ('stone','tuff','andesite','cobblestone')
    for z, west, east in shoulders:
        for start, levels in ((3301, west), (3307, east)):
            for x, top in enumerate(levels, start):
                for y in range(69, int(top)):
                    if b.get(x,y,z) in (None,'air'):
                        b.set(x,y,z,rock[(x+2*z+y*y)%4])
                if top != int(top):
                    slab = 'mossy_cobblestone_slab' if (x+2*z)%5 == 0 else 'andesite_slab'
                    b.set(x,int(top),z,slab)
    # 斜廊内角原来四面高、中间一格露土，按相邻铺面收口，不向溪边延伸。
    b.set(3309,69,1906,STONE)
    east_creek_spur_159(b)
    # 横屋南侧山脚的半级卧石在 groundscape.tread 随坡安置。
    # 此处若直接置石，会被整地程序当成平铺台基，削平原有山肩。


def east_creek_joint_171(b):
    """石山南脚斜转间。T0063 定走向，样1203 只定两端。补实已有檩下瓦与转角梁。"""
    along = 'dark_oak_log[axis=x]'
    # 西三间出山的横廊，原来下半瓦与整块脊之间漏半格。
    b.set(3313,75,1904,'deepslate_tiles')
    # 转角顺旧柱跨过廊心。外滴水保留半瓦，不在石磴旁加柱。
    b.set(3309,74,1906,along)
    for z in (1908,1909):
        b.fill(3308,74,z,3309,74,z,along)
    for x,face in ((3308,'west'),(3309,'east')):
        b.set(x,73,1909,'dark_oak_stairs[facing='+face+',half=top]')


def east_creek_north_171(A,low,x0=0,z0=0):
    """贴整地后的原坡收北带，不改变临岸水域或生成地形时的建筑占地。
    样1203、故宫书00005462 两列石纹。西趾和东段之间原路穿过。
    高度、留草、踏面推拟。仅以现有干地承托，不从早样小框起建筑。
    """
    from blockstates import sid
    # Z、起始 X、原地面顶格 Y、各列石顶脚高。半格为卧石顶。
    ribs = (
        (1875,3298,66,(67,)),
        (1875,3299,67,(68,)),
        (1876,3296,66,(67,67.5)),
        (1876,3298,67,(68.5,69,68.5)),
        (1877,3295,66,(67,67.5)),
        (1877,3297,67,(68.5,69,69.5,69)),
        (1878,3295,67,(68,68.5,69,69,69.5,69.5)),
        (1879,3295,67,(68,68)),
        (1879,3297,68,(68.5,69,69,69)),
        # 原通路 X3301 与向五间屋的两列铺地保持全宽。
        (1877,3307,68,(69,69.5,69.5,69)),
        (1878,3306,68,(69,69.5,69.5,69,69.5,69.5,69)),
        (1879,3306,68,(69,69.5,69.5,69.5,70,70,69.5,69)),
        (1880,3307,68,(69.5,70,70.5,70.5,71,70,69.5)),
        (1881,3307,68,(69,69.5)),
        (1881,3309,69,(71.5,71,70.5)),
        (1881,3312,68,(70,69.5,69)),
        (1882,3308,68,(69.5,)),
        (1882,3309,69,(70.5,70,70)),
        (1882,3312,68,(69.5,69)),
        (1883,3308,69,(70,70.5,70)),
        (1884,3309,68,(69.5,69)),
    )
    base={sid(s) for s in ('grass_block','coarse_dirt','moss_block')}
    open_air={sid(s) for s in ('air','grass','fern')}
    rocks=tuple(map(sid,('andesite','tuff','stone','andesite','mossy_cobblestone','tuff','cobblestone')))
    grey=sid('andesite_slab')
    moss=sid('mossy_cobblestone_slab')
    pending=[]
    for z,left,h,levels in ribs:
        for x,t in enumerate(levels,left):
            col=A[z-z0,:,x-x0]
            assert col[h-low] in base and col[h-low-1] not in (sid('air'),sid('water')), (x,h,z)
            for y in range(h,int(t+.5)):
                if y>h:
                    assert col[y-low] in open_air,(x,y,z)
                mat=rocks[(3*x+5*z+2*y+x*z)%7]
                if t==y+.5:
                    mat=moss if (x+2*z)%4==1 else grey
                pending.append((x,y,z,mat))
    for x,y,z,mat in pending:
        A[z-z0,y-low,x-x0]=mat
    return len(pending)


def east_creek_rafters_163(b):
    """石山西口以下，折廊落向南横屋。样1203定两端，T0063参分间。
    只收既有廊身。承柱、挂落与合瓦推拟，不把山西弧笔接作一所新亭。
    """
    # 南支与山廊交接。原西坐槛到此收住，东边借旧柱，明口仍有两格。
    b.set(3298,70,1908,'smooth_stone')
    b.fill(3298,71,1908,3298,72,1908,'stripped_spruce_log')
    b.set(3298,73,1908,JADE)
    b._timber_posts.add((3298,69,1908))
    b.fill(3298,74,1908,3300,74,1908,'dark_oak_log[axis=x]')
    b.set(3297,73,1908,'dark_oak_stairs[facing=east,half=top]')
    b.set(3299,73,1908,'dark_oak_stairs[facing=west,half=top]')
    # 直段各两间，折回处一间。挑头落在原柱与转间抹角梁下，灯和走道不动。
    for x,z in ((3299,1912),(3291,1922)):
        for side in (-1,1):
            for s in (-1,1):
                for d in (1,2,3):
                    face='north' if (d==1)==(s>0) else 'south'
                    b.set(x+side,73,z+s*d,'spruce_trapdoor[half=top]' if d==2 else
                          'dark_oak_stairs[facing='+face+',half=top]')
    for z in (1916,1918):
        b.set(3293,73,z,'dark_oak_stairs[facing=west,half=top]')
        b.fill(3294,73,z,3296,73,z,'spruce_trapdoor[half=top]')
        b.set(3297,73,z,'dark_oak_stairs[facing=east,half=top]')
    # 两向檐面相交时，原横向滴水的下半砖在另一向脊下留空半格。
    for x,z in ((3297,1907),(3301,1907),(3299,1915),(3293,1917),(3291,1925)):
        b.set(x,75,z,'deepslate_tiles')


def east_creek_elbows_150(b):
    """样1203校东溪夹院、折廊和南屋。T0063参看山脚与转间，门框木作推拟。"""
    # 两排北山原有通口，留原净宽、净高。山墙内收木框，上枋跨门，
    # 与横廊相接，不把横廊封成墙，也不补没有晚证的西侧三间扇面。
    bx = 'dark_oak_log[axis=x]'
    bz = 'dark_oak_log[axis=z]'
    for x in (3321,3333):
        for u in (x-1,x+1):
            b.set(u,70,1890,'polished_diorite')
            b.fill(u,71,1890,u,73,1890,'stripped_spruce_log')
        b.fill(x-1,74,1890,x+1,74,1890,bx)
        b.set(x,74,1889,bz)
    # 西屋背廊南出，分格后沿山转西。柱脚只落在既有廊台上。
    # 西北角原磴石挤到柱下，保留座下本石，校正柱础和阴角对柱。
    b.set(3310,70,1904,'smooth_stone')
    for x,z in ((3312,1905),(3314,1905),(3314,1903)):
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,72,z,'stripped_mangrove_log' if x==3312 else 'spruce_fence')
        b.set(x,73,z,'dark_prismarine')
        if x==3312:
            b._timber_posts.add((x,69,z))
    b.fill(3314,74,1903,3314,74,1905,bz)
    b.fill(3310,74,1907,3312,74,1907,bx)
    b.set(3311,75,1907,'deepslate_tiles')
    # 南檐东梢一小格通廊，接槛柱内侧的抱头梁。底下留双格明口。
    b.fill(3286,75,1925,3286,75,1928,bz)
    for z,face in ((1926,'north'),(1927,'south')):
        b.set(3286,73,z,'dark_oak_stairs[facing='+face+',half=top]')
    for z in (1926,1928):
        b.set(3287,73,z,'dark_oak_stairs[facing=west,half=top]')
        b.set(3289,73,z,'dark_oak_stairs[facing=east,half=top]')
        b.set(3288,73,z,'spruce_trapdoor[half=top]')
    # 图76折廊内侧有短崖笔，自北向东、南回。只取干地原檐影与树冠下
    # 的起伏，不把整道岸线画成挡墙。南脚三块卧石衔接屋后土径与廊台。
    stone = ('tuff','andesite','stone','mossy_cobblestone')
    for x,z,h in ((3295,1909,.5),(3296,1909,1),(3297,1909,.5),
                  (3297,1910,1.5),(3297,1911,2),(3297,1912,1.5),
                  (3297,1913,1),(3297,1914,1.5),(3296,1914,1),
                  (3296,1915,1),(3295,1915,.5),(3294,1915,.5),(3293,1915,.5)):
        for y in range(68,69+int(h)):
            b.set(x,y,z,stone[(x+2*z+y*y)%4])
        if h != int(h):
            b.set(x,69+int(h),z,'andesite_slab' if x<3296 else 'mossy_cobblestone_slab')
    # 露石顺坡咬合，保留内侧平口。
    b.set(3297,70,1910,'andesite_stairs[facing=south]')
    b.set(3297,70,1912,'mossy_cobblestone_stairs[facing=north]')
    b.set(3296,69,1914,'andesite_stairs[facing=south]')


def bridge_shore(b):
    """南屏晚钟东渡后的条岸。样1203、1704的两排横屋与中间小折，
    同别有洞天的北岸屋隔山。保留两端落地范围和桥脚。"""
    # 向北临湖，两处都沿用原来的台基。西屋北檐内收一道槛窗，
    # 东屋中三间朝水敞开。叠扇、罩与靠窗木榻为使用情景推拟。
    for x,z,w,d in ((3024,1828,14,6),(3052,1813,5,7),(3104,1800,15,5)):
        b.land(x-w-1,z-d-1,x+w+1,z+d+1)

    def row(x,z,w,d,axes,east):
        e=roll(b,x,z,70,w,d,5,[],tall=7 if east else 8,axes=axes)
        # 样1203两屋进深近似。东北屋后檐柱回到原台明上，向后加一格，
        # 保留北廊、沿岸落点和梁端范围。前檐挑二，后檐挑一。
        rear=d+1 if east else d
        if east:
            b.fill(x-w+1,70,z+d,x+w-1,e-2,z+d,'air')
            b.fill(x-w+1,69,z+d,x+w-1,69,z+d,'spruce_planks')
            for k in (-1,1):
                b.fill(x+k*w,70,z+d,x+k*w,e-2,z+d,WHITE)
                b.set(x+k*w,70,z+d,STONE)
            b.fill(x-w,e-1,z+rear,x+w,e-1,z+rear,BEAM)
        # 山墙在前廊尽头敞开，檐枋从两山返到槛窗柱头。
        for s in (-1,1):
            a=x+s*w
            b.fill(a,70,z-d+1,a,e-3,z-d+2,'air')
            b.fill(a,e-2,z-d+1,a,e-2,z-d+2,BEAM)
            b.fill(a,70,z-d+3,a,e-3,z-d+3,RED)
            b.set(a,70,z-d+3,'polished_diorite')
            # 把原山窗收在后段，侧面做小方窗。
            b.fill(a,71,z-1,a,e-3,z+1,WHITE)
            b.fill(a,72,z,a,73,z+2,GLASS)
            b.fill(a,71,z,a,71,z+2,'mangrove_planks')
            b.fill(a,74,z,a,74,z+2,BEAM)
            # 山窗随原开口。临桥西山压低槛沿，留出立看的斜视线，
            # 东北屋保留榻背高度。边框和窗槛属推拟，不定库房用途。
            if not east and s<0:
                b.fill(a,71,z,a,71,z+2,'mangrove_slab')
            for j in (-1,3):
                b.fill(a,71,z+j,a,74,z+j,'stripped_spruce_log')
            b.fill(a,74,z,a,74,z+2,'stripped_dark_oak_log[axis=z]')
        # 东屋脊线较直，西屋维持卷棚。两处后檐都留中门向山。
        if east:
            b.fill(x-w-2,e+4,z,x+w+2,e+4,z,'deepslate_brick_slab')
            for a in (x-w-2,x+w+2):
                b.set(a,e+4,z,'deepslate_bricks')
                b.set(a,e+5,z,'deepslate_brick_slab')
        for line in (-d,3-d,rear):
            v=z+line
            b.fill(x-w+1,70,v,x+w-1,e-3,v,'air')
            b.fill(x-w,e-2,v,x+w,e-2,v,BEAM if line==3-d else JADE)
            for a in axes:
                b.fill(x+a,71,v,x+a,e-3,v,RED)
                b.set(x+a,70,v,'polished_diorite')
                b.fill(x+a,e-1,z-d,x+a,e-1,z+rear,BEAM)
            for j,(a,c) in enumerate(zip(axes,axes[1:])):
                mid=x+(a+c)//2
                if line==-d:
                    # 开敞明间和次间只在檐下出撑，两端尽间落矮栏。
                    for k in (x+a+1,x+c-1):
                        b.set(k,e-3,v,'dark_oak_slab[type=top]')
                    if j in (0,4):
                        b.fill(x+a+1,70,v,x+c-1,70,v,FENCE)
                    continue
                if j==2 or (line==3-d and east and j in (1,3)):
                    # 明间向两旁收扇，次间门洞取全宽。
                    if j==2:
                        for k in (x+a+1,x+c-1):
                            b.fill(k,70,v,k,71,v,'mangrove_planks')
                            b.fill(k,72,v,k,e-4,v,'dark_oak_fence')
                        b.fill(x+a+1,e-3,v,x+c-1,e-3,v,'mangrove_trapdoor[half=top]')
                    else:
                        b.set(mid,e-3,v,LAMP)
                else:
                    b.fill(x+a+1,70,v,x+c-1,70,v,WHITE if line==rear else RED)
                    for k in range(x+a+1,x+c):
                        # 低槛靠水。山面与后槛下增一格木护墙。
                        b.set(k,71,v,'mangrove_planks' if line==rear else 'dark_oak_slab')
                        b.fill(k,72,v,k,e-4,v,'dark_oak_fence' if k==mid else GLASS)
                        b.set(k,e-3,v,'mangrove_trapdoor[half=top]')
        for a in axes[1:-1]:
            b.fill(x+a,e-2,z-d,x+a,e-2,z+rear,BEAM)
        for a in (axes[1],axes[-2]):
            # 落地罩。前侧开口通窗下坐席，后半以实木和亮格隔出尽间。
            u=x+a
            b.fill(u,70,z+3,u,71,z+rear-1,'mangrove_planks')
            b.fill(u,72,z+3,u,e-4,z+rear-1,'dark_oak_fence')
            b.fill(u,e-3,z-d+4,u,e-3,z+rear-1,'dark_oak_slab[type=top]')
            b.fill(u,70,z+2,u,e-3,z+2,RED)
        # 明间梁上不用题匾，两侧各留一盏灯。
        b.fill(x-w,e-1,z+1,x+w,e-1,z+1,BEAM)
        for s in (-1,1):
            a=x+6*s
            b.set(a,e-2,z+1,LAMP)
        for k in (-1,1):
            b.fill(x-3,68,z+k*(d+2),x+3,68,z+k*(d+2),EDGE)

        # 湖面檐柱以短撑出挑。按五个近等宽开间重新分枋，不认定各屋题名。
        for i in axes:
            u=x+i
            b.set(u,e-2,z-d-1,'dark_oak_stairs[half=top,facing=south]')
            b.set(u,e-1,z-d-1,'stripped_spruce_log[axis=z]')
            b.set(u,e-1,z-d-2,JADE)
        # 落地罩与后窗同轴。后檐梢间窗两侧各一小扇，明间保留过堂。
        for k in (-1,1):
            for j in (1,3,5):
                u=x+k*(w-j)
                b.set(u,72,z+rear,'stripped_spruce_log')
                b.set(u,73,z+rear,'stripped_spruce_log')
            for j in (2,4):
                u=x+k*(w-j)
                b.set(u,72,z+rear,GLASS)
                b.set(u,73,z+rear,GLASS)
            u=x+k*(w-3)
            b.fill(u-2,e-3,z-d,u+2,e-3,z-d,'stripped_dark_oak_log[axis=x]')
            b.set(u,e-2,z-d,'blue_terracotta')
            b.fill(u-2,71,z-d,u+2,71,z-d,'mangrove_slab')
            # 西屋把两端短坐收进原来的檐栏，前廊通两山。东屋仍取原榻位。
            if east:
                for j in (-1,1):
                    b.set(u+2*j,70,z-d+1,BEAM)
            else:
                for j in range(-2,3):
                    b.set(u+j,70,z-d,BEAM if abs(j)==2 else 'spruce_stairs[facing=north]')
                    b.set(u+j,71,z-d,'mangrove_trapdoor[open=true,facing=south]')
            for j in (1,2,4,5):
                b.set(x+k*(w-j),72,z-d+3,GLASS)
        for i in (-3,3):
            b.fill(x+i,e-2,z-d+1,x+i,e-2,z+rear-1,'dark_oak_log[axis=z]')
            b.set(x+i,e-3,z-d+2,'spruce_stairs[half=top,facing=south]')

        # 样1203、1704均见两排各约五间，进深方向的架数不能据以定死。
        # 在旧柱缝上架短梁，顺进深逐层收窄。脊桁和两根中桁贯通各间，
        # 两端挑一格，交给山外博缝。取大木作定例中的构件关系，非原样详图。
        for a in axes[1:-1]:
            u=x+a
            b.fill(u,e-1,z-3,u,e-1,z+3,'stripped_dark_oak_log[axis=z]')
            b.fill(u,e,z-2,u,e,z+2,'stripped_spruce_log[axis=z]')
            for j in (-1,1):
                b.set(u,e+1,z+j,'spruce_stairs[half=top,facing='+('north' if j>0 else 'south')+']')
            b.set(u,e+1,z,'stripped_dark_oak_log')
        for j,h in ((-3,e),(0,e+2),(3,e)):
            b.fill(x-w-1,h,z+j,x+w+1,h,z+j,'stripped_spruce_log[axis=x]')
        # 外山沿瓦下口随坡收板，转角贴檐。下缘向高处逐级退半格。
        # 两屋原挑出与曲线各异，轮廓表按各自的瓦底取值，不挪动瓦面。
        edge=(3,2,2,1,0,0,1,1) if east else (4,3,2,2,1,0,0,1,1)
        for side in (-1,1):
            g=x+side*(w+2)
            for j in range(-d-2,d+3):
                h=e+edge[abs(j)]-1
                b.set(g,h,z+j,'stripped_dark_oak_log[axis=z]')
                if j and edge[abs(j)]>edge[abs(j)-1]:
                    b.set(g,h-1,z+j,'stripped_dark_oak_log[axis=z]')
                elif abs(j)<d+2 and edge[abs(j)]>edge[abs(j)+1]:
                    b.set(g,h-1,z+j,'dark_oak_stairs[half=top,facing='+('north' if j<0 else 'south')+']')
            for j in (-d,rear):
                b.set(g-side,e-1,z+j,'stripped_spruce_log[axis=x]')
                b.set(g-side,e-2,z+j,'dark_oak_stairs[half=top,facing='+('west' if side>0 else 'east')+']')
            # 短垂头在脊桁外，不从正面挂匾。
            b.set(g,e+1 if not east else e,z,'dark_oak_slab[type=top]')
        # 东屋后排按现有柱列向后收一格。原短进深的旧檐线不再双排压窗。
        if east:
            for a,c in zip(axes,axes[1:]):
                b.fill(x+a+1,e-1,z+d,x+c-1,e-1,z+d,'air')
        for a,c in zip(axes,axes[1:]):
            for j in (-d,rear):
                b.fill(x+a+1,e-1,z+j,x+c-1,e-1,z+j,'stripped_spruce_log[axis=x]')
            for j in (-d-1,rear+1):
                for u in (x+a+1,x+c-1):
                    b.set(u,e-1,z+j,'dark_oak_stairs[half=top,facing='+('south' if j<0 else 'north')+']')

    # 两排横屋在样1704和样1203上各见近五格。归整墨线误差，保留错岸及明间中轴。
    row(3024,1828,14,6,(-14,-8,-3,3,8,14),False)
    row(3104,1800,15,5,(-15,-9,-3,3,9,15),True)

    # 西屋一案靠前窗。后壁短柜分列在出门一侧，东尽间设憩榻。
    reading_desk(b,3018,70,1827)
    b.fill(3011,70,1832,3014,71,1833,'bookshelf')
    b.fill(3011,72,1832,3014,72,1833,'dark_oak_slab')
    b.fill(3034,70,1829,3037,70,1832,'spruce_planks')
    b.fill(3034,71,1829,3037,71,1832,'cyan_carpet')
    b.fill(3034,71,1832,3037,71,1832,'dark_oak_trapdoor[open=true,facing=north]')
    b.set(3037,71,1830,'dark_oak_slab')
    b.set(3031,70,1832,BEAM)
    b.set(3031,71,1832,'potted_bamboo')
    # 东屋沿两边檐下看水，中央从山脚直望湖面。
    for s in (-1,1):
        x=3104+12*s
        b.fill(x-2,70,1796,x+2,70,1796,'spruce_slab')
        b.fill(x-2,70,1803,x+2,70,1804,'spruce_planks')
        b.fill(x-2,71,1803,x+2,71,1804,'green_carpet')
        b.set(x+2*s,71,1804,'dark_oak_slab')
        b.set(3104+s*8,70,1804,BEAM)
        b.set(3104+s*8,71,1804,'potted_azalea_bush')
        # 低几置在榻前侧，避开穿堂和临窗的视线。
        b.fill(x-1,70,1802,x+1,70,1802,'dark_oak_slab[type=top]')
        b.set(x+s,71,1802,'flower_pot')
        b.set(x-s,71,1802,'light_weighted_pressure_plate')

    # 西屋东北，图上先一小折再接窄小横格。按约两跨横向表达，
    # 不延至隔着山脚的东屋。山墙开口接向西屋北檐。
    roll(b,3052,1811,70,5,4,2,[],axes=(-5,0,5),tall=6)
    for v in (1807,1815):
        for u in (3047,3052,3057):
            b.fill(u,71,v,u,73,v,RED)
            b.set(u,70,v,'polished_diorite')
        b.fill(3048,70,v,3051,73,v,'air')
        b.fill(3053,70,v,3056,70,v,'mangrove_planks')
        b.fill(3053,71,v,3056,72,v,GLASS)
        b.fill(3053,73,v,3056,73,v,BEAM)
        b.fill(3048,68,v+(2 if v==1815 else -2),3051,68,v+(2 if v==1815 else -2),EDGE)
    b.fill(3047,70,1812,3047,73,1814,'air')
    b.fill(3047,71,1810,3047,73,1811,WHITE)
    b.fill(3056,70,1809,3056,70,1813,'spruce_slab')
    b.fill(3054,70,1810,3054,70,1812,'dark_oak_slab[type=top]')
    b.set(3054,71,1811,'light_weighted_pressure_plate')
    b.set(3052,74,1811,LAMP)
    # 檐下通行净宽至少两格。木廊外转角逐排降瓦，过门顺接原檐。
    deck=set()
    for u in range(3039,3047):
        deck.update((u,v) for v in range(1822,1827))
    for v in range(1811,1825):
        deck.update((u,v) for u in range(3042,3047))
    for u,v in sorted(deck):
        b.set(u,68,v,STONE)
        b.set(u,69,v,PAVE if (u,v)in ((3044,1824),(3044,1813)) else 'spruce_planks')
        b.fill(u,70,v,u,74,v,'air')
        if u==3039 or (u==3046 and v<=1815):
            b.set(u,75,v,BEAM)
            continue
        # 用到廊中心的距离作内外角，屋面不割断主屋檐口。
        span=min(max(abs(v-1824),u-3044),max(abs(u-3044),1813-v))
        b.set(u,74,v,BEAM if span==2 else 'spruce_slab[type=top]')
        b.set(u,75,v,'deepslate_tile_slab' if span==2 else 'deepslate_tiles')
        if span==0:b.set(u,76,v,'deepslate_tile_slab')
    for u,v in ((3041,1822),(3041,1826),(3046,1826),
                (3042,1817),(3046,1817),(3042,1811),(3046,1811)):
        b.fill(u,71,v,u,74,v,RED)
        b.set(u,70,v,EDGE)
    for u in (3042,3046):
        b.fill(u,70,1818,u,70,1821,FENCE)
    b.fill(3042,70,1826,3045,70,1826,'spruce_slab')
    # 两折各在柱间横架短梁，檐下悬灯为夜游推拟，不在岸边另起廊屋。
    for v in (1813,1824):
        b.fill(3042,74,v,3046,74,v,BEAM)
        for u in (3042,3046):
            b.fill(u,74,1811 if v==1813 else 1822,u,74,1817 if v==1813 else 1826,BEAM)
            b.set(u,73,v,'dark_oak_slab[type=top]')
        b.set(3044,73,v,LAMP)
    b.fill(3043,68,1810,3045,68,1810,EDGE)

    # 桥头一支贴西山墙入北廊，一支沿旧路入后门。东行必须出小屋，
    # 沿石径绕过山嘴。石径外沿收窄到岸线以内，不设新埠头。
    def path(points):
        for (x,z),(a,c) in zip(points,points[1:]):
            n=max(abs(a-x),abs(c-z))
            for i in range(n+1):
                u=x+round((a-x)*i/n)
                v=z+round((c-z)*i/n)
                for p in range(u-1,u+2):
                    for q in range(v-1,v+2):
                        if b.get(p,69,q) not in (None,'air'):continue
                        b.set(p,68,q,PAVE if (p+2*q)%7 else 'andesite')
                        b.fill(p,69,q,p,71,q,'air')
    path([(3006,1836),(3007,1830),(3007,1825),(3012,1819),(3024,1819)])
    path([(3024,1837),(3024,1840)])
    b.fill(3008,68,1823,3008,68,1824,EDGE)
    path([(3050,1804),(3052,1801),(3066,1794),(3078,1796),(3092,1790),
          (3104,1790),(3104,1792)])
    path([(3044,1809),(3044,1805),(3048,1803)])
    path([(3066,1794),(3067,1791)])
    # 两侧各一条垂带，最低处借原有碎岸下行。
    for u in range(3065,3070):
        for v in range(1787,1791):
            h=68-(v==1787)
            b.set(u,67,v,STONE if h==68 or u in (3065,3069) else EDGE)
            if h==68 or u in (3065,3069):
                b.set(u,68,v,EDGE if u in (3065,3069) else 'stone_brick_stairs[facing=south]' if v==1788 else PAVE)
    # 图90两横屋之间岸边收折。沿原岸内侧落三级，不推埠进湖。
    # 下两级砌入现有干岸，踏面上明确退土，否则合成会把最低踏面填平。
    for u in range(3066,3069):
        for v in (1786,1787):
            h=66+v-1786
            b.fill(u,64,v,u,h-1,v,STONE)
            b.set(u,h,v,'stone_brick_stairs[facing=south]')
            b.fill(u,h+1,v,u,68,v,'cave_air')
    # 借两端现成的干岸作垂带收头，留出中间三格浅湾，外护石顺岸错落。
    for u in (3065,3069):
        for v in (1785,1786):
            b.fill(u,64,v,u,65,v,'tuff')
            b.set(u,68,v,'cave_air')
            b.set(u,66,v,STONE)
            b.set(u,67,v,EDGE if v==1786 else 'stone_brick_slab')
    for u in (3063,3064,3070,3071):
        b.fill(u,64,1786,u,65,1786,'tuff' if u%2 else 'andesite')
        b.set(u,68,1786,'cave_air')
        b.set(u,66,1786,'andesite' if u%2 else 'cobblestone')
        b.set(u,67,1786,'stone' if u in (3064,3070) else 'andesite_slab')
    for x,z,width,face in ((3024,1820,2,'south'),(3024,1836,2,'north'),
                           (3050,1805,1,'south'),(3050,1817,1,'north'),
                           (3104,1793,2,'south'),(3104,1807,2,'north')):
        b.fill(x-width,69,z,x+width,69,z,'stone_brick_stairs[facing='+face+']')
    b.fill(3008,69,1823,3008,69,1824,'stone_brick_stairs[facing=east]')
    b.fill(3043,69,1810,3045,69,1810,'stone_brick_stairs[facing=south]')
    # 折形外缘只取台阶和前廊的收头，不接成第二重院墙或凸出一道抱厦。
    # 两山旁门从檐下入，梁端加短撑。
    for u in (3010,3038):
        for v in (1822,1825):
            b.set(u,70,v,'polished_diorite')
            b.fill(u,71,v,u,74,v,RED)
        b.fill(u,75,1822,u,75,1825,'stripped_spruce_log[axis=z]')
        for v in (1823,1824):
            b.set(u,74,v,'dark_oak_stairs[half=top,facing='+('north' if v==1823 else 'south')+']')
            b.set(u,69,v,'stripped_oak_log[axis=z]')
    # 两侧木沿收在槛柱内。西门下踏两边仅砌抱石，仍由北廊绕向山后。
    for v in (1822,1825):
        b.set(3008,68,v,STONE)
        b.set(3008,69,v,'polished_diorite')
        b.fill(3006,68,v,3007,68,v,EDGE)
        b.set(3009,75,v,'dark_oak_stairs[half=top,facing=east]')
        b.fill(3009,76,v,3009,77,v,'stripped_dark_oak_log[axis=x]')
    b.fill(3009,76,1823,3009,76,1824,'stripped_warped_stem[axis=z]')
    for v in (1823,1824):
        b.fill(3006,68,v,3007,68,v,PAVE)
    # 从西屋东山面折向短屋。下缘留通，上部在两卷交接处以短梁合拢。
    b.fill(3039,76,1822,3039,77,1825,'stripped_spruce_log[axis=z]')
    b.fill(3047,74,1812,3047,74,1814,'stripped_dark_oak_log[axis=z]')
    for v in (1811,1815):
        b.fill(3047,71,v,3047,74,v,RED)
        b.set(3047,70,v,'polished_diorite')
    b.fill(3047,69,1812,3047,69,1814,'stripped_oak_log[axis=z]')

    # 样1203、1704中，横屋东北小折折回向东接短格。沿原通道合北折廊脊。
    # 脊端止在山面前，转折合梁只取原柱位，槛下三列和北侧下阶都不收窄。
    for u,v in ((3045,1813),(3046,1813)):
        b.set(u,76,v,'deepslate_tile_slab')
    b.fill(3039,74,1822,3039,74,1825,'stripped_dark_oak_log[axis=z]')
    for v in (1812,1813,1814):
        b.set(3046,75,v,'deepslate_tiles')
    # 横枋拢向已有东柱，托住通向短屋的檐口。外檐落在两转共用的角柱上。
    for v in (1811,1815):
        b.fill(3044,74,v,3046,74,v,'stripped_spruce_log[axis=x]')
        b.set(3046,75,v,'deepslate_tile_slab')
        b.set(3046,73,v+(1 if v==1811 else -1),
              'dark_oak_stairs[half=top,facing='+('north' if v==1811 else 'south')+']')
    b.fill(3042,74,1811,3044,74,1811,'stripped_spruce_log[axis=x]')
    for u in (3042,3046):
        b.set(u,70,1811,'polished_diorite')
        b.set(u,69,1810,EDGE)
    b.fill(3043,69,1811,3045,69,1811,'stripped_oak_log[axis=x]')

    # 样1203西横屋东北小折。西面柱间正对短屋三格山口，保持廊外低地。
    # 只在原有五格敞跨里收三格木踏，靠横枋两端留柱础，踏级做法推拟。
    b.fill(3042,69,1812,3042,69,1814,'spruce_stairs[facing=east]')
    b.fill(3042,69,1815,3042,69,1816,'stripped_oak_log[axis=z]')
    for v in (1812,1814):
        b.set(3042,73,v,
              'dark_oak_stairs[half=top,facing='+('north' if v==1812 else 'south')+']')
    for v in (1812,1814,1815,1816):
        b.set(3042,74,v,'stripped_dark_oak_log[axis=z]')

    bridge_elbow_172(b)


def bridge_elbow_172(b):
    """样1203的西屋折回与东北独屋。依既有敞口收台明，柱跨和踏步推拟。"""
    # 短廊东侧九格原跨在折处落柱，西侧借旧内角柱。原有栏尾收到柱脚。
    b.set(3046,70,1822,EDGE)
    b.fill(3046,71,1822,3046,73,1822,RED)
    b.set(3042,70,1822,FENCE)
    for x in (3042,3046):
        b.fill(x,74,1818,x,74,1821,'stripped_dark_oak_log[axis=z]')
    for z in (1822,1826):
        b.fill(3041,74,z,3046,74,z,'stripped_spruce_log[axis=x]')
    for x,z,face in ((3042,1822,'west'),(3045,1822,'east'),
                     (3046,1821,'south'),(3046,1823,'north'),
                     (3042,1826,'west'),(3045,1826,'east')):
        b.set(x,73,z,'dark_oak_stairs[half=top,facing='+face+']')
    # 西山挑檐下及小屋交接处，旧下半瓦上有悬空半级。只合并已有屋盖的内缝。
    for x,y,z in ((3040,76,1824),(3045,76,1813),(3046,76,1813),
                  (3046,75,1815),(3046,75,1816),(3046,75,1817)):
        b.set(x,y,z,'deepslate_tiles')

    # 东北横屋两山前廊各有两格敞口，原台口直落一整格。
    # 如西屋山门，木沿在两柱间，踏跺只取散水内一列。
    for x,s,face in ((3089,-1,'east'),(3119,1,'west')):
        for z in (1795,1798):
            b.set(x+s,69,z,'polished_diorite')
        for z in (1796,1797):
            b.set(x+s,69,z,'polished_andesite_stairs[facing='+face+']')
            b.set(x,69,z,'stripped_oak_log[axis=z]')
            side='north' if z==1796 else 'south'
            b.set(x,74,z,'dark_oak_stairs[half=top,facing='+side+']')
        b.fill(x,75,1796,x,75,1797,'stripped_spruce_log[axis=z]')


def bridge_spur_172(A,low,x0=0,z0=0):
    """两横屋之间的山嘴。样1203山脚折笔与书00005462墨点仅定相对位置。
    末段沿已成土坡露石，不占土路，不把石顶投进建筑整地范围。
    """
    from blockstates import sid
    # Z、起始 X、草土顶格、拟定石面脚高，分段随坡并入原南石带。
    surface=(
        (1808,3074,69,(70.5,)),(1808,3075,70,(71,71.5)),
        (1809,3072,69,(70,70.5)),(1809,3074,70,(71,71.5,72)),
        (1810,3071,69,(70,70.5)),(1810,3073,70,(71,71.5,72,72.5)),
        (1810,3077,71,(72.5,72)),
        (1811,3070,70,(71,71,71.5,72,72.5,72.5)),
        (1811,3076,71,(73,72.5)),
        (1812,3072,70,(71,71.5,72)),(1812,3075,71,(72.5,73,72.5,72)),
        (1813,3073,70,(71.5,)),(1813,3074,71,(72,72.5,72.5,73)),
        (1814,3073,70,(71,)),(1814,3074,71,(72,)),
    )
    base={sid(m) for m in ('grass_block','moss_block','coarse_dirt')}
    rocks=[sid(m) for m in ('andesite','stone','tuff','mossy_cobblestone','tuff','stone','cobblestone')]
    todo=[]
    for z,left,h,levels in surface:
        for x,top in enumerate(levels,left):
            col=A[z-z0,:,x-x0]
            assert col[h-low] in base and col[h-low-1] not in (sid('water'),sid('air')), (x,h,z)
            for y in range(h,int(top+.5)):
                if y>h:
                    assert col[y-low]==sid('air'),(x,y,z)
                mat=rocks[(x*3+z+x*z)%len(rocks)]
                if top==y+.5:
                    mat=sid('mossy_cobblestone_slab' if (x+2*z)%5==0 else 'andesite_slab')
                todo.append((x,y,z,mat))
    for x,y,z,mat in todo:
        A[z-z0,y-low,x-x0]=mat
    return len(todo)


def huafang_west_room(b):
    """秀清村南路图 T0063 的舫西三间。绢本画出南前廊、蓝卷帘、分扇和灰槛墙。
    沿南前廊东出三小跨去西舷。保留干岸内收，北口和收边为行走推定。"""
    x,z=3065,1949
    wood='stripped_spruce_log'
    dark='stripped_dark_oak_log'
    trim='blue_terracotta'
    axes=(-8,-3,3,8)
    b.land(x-8,z-4,x+8,z+4)
    b.fill(x-8,69,z-4,x+8,69,z+4,EDGE)
    b.fill(x-7,69,z-3,x+7,69,z+2,'spruce_planks')
    b.fill(x-7,69,z+3,x+7,69,z+3,'polished_andesite')
    # 明间、两次间。南檐下灰砖齐槛，浅色棂窗分上下两段。
    for j in (-4,2,4):
        v=z+j
        b.fill(x-8,76,v,x+8,76,v,'dark_oak_log[axis=x]')
        b.fill(x-7,75,v,x+7,75,v,trim if j==4 else wood+'[axis=x]')
        for i in axes:
            b.set(x+i,70,v,'polished_diorite')
            b.fill(x+i,71,v,x+i,74,v,wood)
            b.set(x+i,75,v,'warped_planks' if j==4 else dark)
        if j==4:continue
        for s in (-1,1):
            for k in (4,5,6,7):
                u=x+s*k
                b.fill(u,70,v,u,71,v,STONE)
                b.fill(u,72,v,u,74,v,GLASS)
                if k==6:
                    b.fill(u,72,v,u,74,v,'spruce_fence')
                if k==5:
                    b.set(u,73,v,'brown_stained_glass_pane')
            # 青帘悬在门扇外，扇朝室内收起，中心不设门槛。
            u=x+s*2
            b.fill(u,70,v,u,71,v,'stripped_acacia_log')
            b.fill(u,72,v,u,74,v,'spruce_fence')
            if j==2:
                b.fill(u,70,v-1,u,71,v-1,'stripped_acacia_log')
                b.fill(u,72,v-1,u,74,v-1,'spruce_fence')
                b.set(u,71,v+1,'dark_oak_button[face=wall,facing=south]')
                b.set(u,75,v+1,'dark_oak_stairs[half=top,facing=north]')
    b.fill(x-2,76,z+3,x+2,76,z+3,'dark_oak_log[axis=x]')
    # 绢本短屋前檐一线青帘过三间。帘收在外枋下，露出下边横棂。
    # 槛墙仍取两格。水粉同处的颜色不同，不把青色判成咸丰旧物实色。
    b.fill(x-1,75,z+3,x+1,75,z+3,'stripped_dark_oak_log[axis=x]')
    b.fill(x-8,75,z+4,x+8,75,z+4,'dark_oak_log[axis=x]')
    for lo,hi in zip(axes,axes[1:]):
        b.fill(x+lo+1,75,z+5,x+hi-1,75,z+5,'blue_wool')
        for i in (lo,hi):
            b.set(x+i,75,z+5,'stripped_warped_stem[axis=x]')
            b.set(x+i,74,z+5,'dark_oak_stairs[facing=north,half=top]')
        for i in (lo+1,hi-1):
            b.set(x+i,74,z+5,'warped_trapdoor[facing=north,half=top]')
    for side in (-1,1):
        # 一道横枨分上下格，两侧各设一根深色竖框。室内保留坐床和桌案。
        u=x+side*6
        b.fill(u,72,z+2,u,74,z+2,'stripped_spruce_log')
        for k in (4,5,7):
            b.set(x+k*side,73,z+2,'spruce_trapdoor[half=top,facing=south]')
        b.set(x+4*side,72,z+2,'spruce_fence')
        b.set(x+4*side,74,z+2,'spruce_fence')
        b.set(x+2*side,73,z+2,'stripped_acacia_log[axis=x]')
        b.set(x+3*side,75,z+4,trim)
    # 沿用北面出入的小阶。绢本只可定南檐，北口为衔接园路而留。
    for s in (-1,1):
        side='north' if s>0 else 'south'
        b.fill(x-2,69,z+s*5,x+2,69,z+s*5,'andesite_stairs[facing='+side+']')
        # 南檐已有帘轴与挑头。另加的旧撑只留在北檐，免压住两侧帘端。
        if s<0:
            for i in (-7,-3,3,7):
                b.set(x+i,75,z+s*5,'spruce_stairs[half=top,facing='+side+']')
        b.fill(x-8,76,z+s*5,x+8,76,z+s*5,'stripped_spruce_log[axis=x]')
        b.fill(x-8,77,z+s*2,x+8,77,z+s*2,'dark_oak_log[axis=x]')
        b.fill(x-8,78,z+s,x+8,78,z+s,'stripped_spruce_log[axis=x]')
        u=x+8*s
        for j in range(-3,4):
            # 地盘东山实线止在南檐前。通舫走廊下，不向东穿室。
            if s>0 and j==3:
                b.set(u,74,z+j,BEAM)
                b.set(u,75,z+j,dark)
            elif j!=2:
                b.fill(u,70,z+j,u,71,z+j,STONE)
                b.fill(u,72,z+j,u,75,z+j,WHITE)
        b.fill(u,76,z-4,u,76,z+4,'dark_oak_log[axis=z]')
    # 卷棚悬山。山花随举折封实，端梢上下两层收边。
    for i in axes:
        b.fill(x+i,76,z-4,x+i,76,z+4,'dark_oak_log[axis=z]')
        b.fill(x+i,77,z-2,x+i,77,z+2,'stripped_spruce_log[axis=z]')
    for i in range(-9,10):
        for j in range(-5,6):
            lift=(5,5,4,2,1,0)[abs(j)]+int(abs(i)==9)
            h=77+lift//2
            u,v=x+i,z+j
            if h>77:
                b.fill(u,77,v,u,h-1,v,WHITE if abs(i)==8 else 'spruce_planks')
            if abs(i)==9:
                b.set(u,h-1,v,'dark_oak_log[axis=z]')
                top='polished_deepslate' if lift%2 else 'polished_deepslate_slab'
            else:top='deepslate_tiles' if lift%2 else 'deepslate_tile_slab'
            b.set(u,h,v,top)
    # 绢本西三间。东山花下两条横木，墙面止于挂檐下，门前零石收向明间。
    # 两侧矮石仍为半高，中心三格留正踏。背面开门、山花设色与石踏细部属推拟。
    for s in (-1,1):
        b.set(x+s*2,69,z+5,'andesite_slab' if s<0 else 'cobblestone_slab')
        b.set(x+s*3,68,z+5,'andesite')
        u=x+s*9
        b.fill(u,77,z-2,u,77,z+2,'stripped_spruce_log[axis=z]')
        b.fill(u,78,z-1,u,78,z+1,'stripped_birch_log[axis=z]')
        b.set(u,78,z,'stripped_oak_log')
        b.fill(u,79,z-1,u,79,z+1,'stripped_dark_oak_log[axis=z]')
    b.fill(x-1,68,z+5,x+1,68,z+5,STONE)
    b.fill(x-1,68,z+6,x+1,68,z+6,'andesite')
    b.set(x,68,z+6,'mossy_stone_bricks')
    # 画本能见门窗，看不清室内。在两次间作小木罩，留出明间与南北穿堂。
    for u in (x-3,x+3):
        b.fill(u,75,z-3,u,75,z+1,'stripped_dark_oak_log[axis=z]')
        b.set(u,74,z-3,'spruce_stairs[half=top,facing=north]')
        b.set(u,74,z+1,'spruce_stairs[half=top,facing=south]')
        b.fill(u,70,z-3,u,71,z-3,'spruce_planks')
        b.fill(u,72,z-3,u,73,z-3,'spruce_fence')
    # 西屋北后檐无正面图。沿用后门，居中三格与门净口等宽，两端束成半高垂带。
    # 西次间榻外与东次间书架后各收一道横枨，格心留亮。均按原步口推拟。
    for k in (-1,1):
        b.set(x+2*k,69,z-5,'polished_andesite_slab')
        b.set(x+2*k,73,z-4,'stripped_acacia_log[axis=x]')
        b.set(x+2*k,74,z-5,'spruce_stairs[half=top,facing=south]')
        b.fill(x+4*k,74,z-4,x+7*k,74,z-4,'dark_oak_log[axis=x]')
        for i in (4,7):
            b.set(x+i*k,73,z-4,'spruce_fence')
        b.set(x+6*k,73,z-4,'stripped_spruce_log')
        b.set(x+5*k,73,z-4,GLASS)
    b.fill(x-1,75,z-5,x+1,75,z-5,'stripped_dark_oak_log[axis=x]')
    # 东山灰勒脚上通抹浅色。东北内角与几案之间保留实墙，不作第二道门。
    b.fill(x+8,75,z-3,x+8,75,z+1,'stripped_spruce_log[axis=z]')
    b.fill(x+8,76,z-4,x+8,76,z+4,'dark_oak_log[axis=z]')
    # 西次间一侧露出几案，另一侧沿北窗收出坐床木背。两侧回边与前脚。
    b.fill(x-7,71,z-3,x-7,71,z-2,'spruce_slab')
    b.fill(x-7,72,z-4,x-4,72,z-4,'spruce_trapdoor[half=bottom]')
    for i in (-7,-4):
        b.set(x+i,70,z-1,'dark_oak_stairs[half=top,facing=north]')
    b.fill(x-6,70,z-1,x-5,70,z-1,'spruce_slab[type=top]')
    b.fill(x-6,71,z-1,x-5,71,z-1,'cyan_carpet')
    # 北窗下的榻与南窗下的案。不移用舫中有记载的八仙挂幅。
    b.fill(x-7,70,z-3,x-4,70,z-2,'spruce_slab[type=top]')
    for u,d in ((x-7,'west'),(x-4,'east')):
        b.fill(u,70,z-3,u,70,z-2,'spruce_stairs[facing='+d+',half=top]')
    b.fill(x-6,71,z-3,x-5,71,z-2,'cyan_carpet')
    b.set(x-7,71,z-3,'dark_oak_slab')
    b.fill(x-6,70,z+1,x-4,70,z+1,'dark_oak_slab[type=top]')
    b.set(x-6,70,z+1,dark)
    b.set(x-4,70,z+1,dark)
    b.set(x-5,71,z+1,'birch_pressure_plate')
    b.set(x-4,71,z+1,'polished_blackstone_pressure_plate')
    b.set(x-5,70,z,'spruce_stairs[facing=north]')
    b.set(x-7,70,z+1,wood)
    b.set(x-7,71,z+1,'lantern')
    b.fill(x+4,70,z-3,x+7,70,z-3,'spruce_planks')
    b.fill(x+4,71,z-3,x+7,71,z-3,'bookshelf')
    for i in (4,7):
        b.fill(x+i,70,z-3,x+i,71,z-3,dark)
    b.fill(x+4,72,z-3,x+7,72,z-3,'dark_oak_slab')
    b.set(x+5,70,z-2,'lectern[facing=south]')
    b.set(x+6,70,z+1,wood)
    b.set(x+6,71,z+1,'potted_bamboo')
    for s in (-1,1):
        b.fill(x+s*5,76,z-4,x+s*5,76,z+2,'dark_oak_log[axis=z]')
        b.set(x+s*5,75,z-1,LAMP)


def huafang_west_link(b):
    """图76西屋前廊东出折北，接石座近西端一间。
    岸线内收，折北的一段较图加长。临舫跨下不填岸，不在水中落柱。"""
    x=3086
    # 五间内舱和西端敞廊之间原有一整格门坎。只在门洞内下半步，不改石座边线。
    b.fill(3088,69,1922,3088,69,1924,'andesite_stairs[facing=east]')
    beam='dark_oak_log[axis=z]'
    wood='stripped_spruce_log'
    # T0063 西屋分三间。由前檐东尽至北折里角，另见三小跨。
    # 柱轴至里角约为屋面阔的三分之二。前廊内外两列与屋的南檐平齐。
    tx='dark_oak_log[axis=x]'
    tz='stripped_spruce_log[axis=z]'
    b.fill(3074,69,1951,3088,69,1953,EDGE)
    b.fill(3074,69,1952,3087,69,1952,'polished_andesite')
    b.fill(3084,69,1948,3088,69,1950,STONE)
    b.fill(3085,69,1948,3087,69,1952,'polished_andesite')
    for z in (1951,1953):
        b.fill(3074,74,z,3084 if z==1951 else 3088,74,z,tx)
        for u in (3077,3081,3084):
            b.set(u,70,z,'polished_diorite')
            b.fill(u,71,z,u,73,z,wood)
            for i in (-1,1):
                if u==3084 and z==1951 and i>0:continue
                b.set(u+i,73,z,'spruce_stairs[half=top,facing='+('east' if i<0 else 'west')+']')
        # 檐下短枋托出。低栏限在两柱之间，两侧均能看穿。
        for a,k in ((3073,3077),(3077,3081),(3081,3084)):
            b.fill(a+1,70,z,k-1,70,z,'spruce_fence')
            b.fill(a+1,71,z,k-1,71,z,'dark_oak_trapdoor[half=bottom,facing='+('south' if z==1953 else 'north')+']')
    b.fill(3074,74,1952,3084,74,1952,'spruce_slab[type=top]')
    for u in (3077,3081,3084):
        b.fill(u,74,1950,u,74,1954,tz)
    # 檐下照明为夜游推拟。只在内侧横梁下悬一盏，前檐、折角不挂灯。
    b.set(3081,73,1952,LAMP)
    # 东侧两图在廊角与南出小屋之间未辨出贯通廊。折角外改为下阶接露天石路，沿旧步口折回。
    b.fill(3089,69,1948,3089,69,1950,'andesite_stairs[facing=west]')
    b.fill(3089,68,1948,3090,68,1950,STONE)
    passage(b,[(836.5,775.25),(838,775.25),(838,774),(841.5,774)],1,68,PAVE)
    # 西屋后檐贴近低滩。仅在干岸沿墙留一条北阶侧路，西端折向水关。
    # 防止后檐铺地自动向水边扩基。溪口的三折及低滩仍按水道原边。
    for u,v,r,t in ((3056,1941,3063,1941),(3054,1942,3058,1942),
                    (3053,1943,3055,1943),(3053,1944,3053,1944)):
        b.water(u,v,r,t)
    b.land(3064,1941,3067,1941,66)
    b.land(3059,1942,3064,1942,66)
    b.land(3065,1942,3067,1942,67)
    b.land(3095,1940,3107,1940,68)
    b.land(3093,1941,3093,1941,67)
    # 西半台基落在原来低一至二级的干坡上，向下挖至 Y67，补足石衬。
    b.fill(3057,67,1945,3067,68,1951,STONE)
    b.fill(3056,66,1943,3067,67,1944,STONE)
    b.fill(3056,68,1943,3067,68,1944,'andesite')
    b.fill(3055,66,1944,3056,67,1951,STONE)
    b.fill(3055,68,1944,3056,68,1952,'andesite')
    b.fill(3055,68,1953,3056,68,1953,PAVE)
    # 干岸原来横穿的一线平高 69，廊下不横栏，也不压住东来步道。
    for v in range(1940,1948):
        b.fill(x-2,68,v,x+2,68,v,PAVE)
        b.fill(x-1,69,v,x+1,73,v,'air')
    b.fill(x-1,69,1947,x+1,69,1947,'stone_brick_stairs[facing=south]')
    # 抬梁跨过原有三格水缝。石沿先上半级，桥板全部在 Y70，下面至少四格空。
    for i in (-1,0,1):
        u=x+i
        b.set(u,69,1930,'spruce_slab')
        b.set(u,69,1931,'polished_diorite')
        b.set(u,70,1932,'spruce_stairs[facing=south]')
        b.fill(u,70,1933,u,70,1937,'spruce_planks')
        b.set(u,69,1938,'spruce_planks')
        b.set(u,70,1938,'spruce_stairs[facing=north]')
        b.set(u,69,1939,'stone_brick_stairs[facing=north]')
        b.fill(u,68,1938,u,68,1939,STONE)
    # 抬梁下北半是浅水，南半原有三行低滩。若任坡面随上方屋顶升高，
    # 廊下会只余一格。沿用旧滩边界，从干岸西侧半步石下到滩面。
    for u,v,r in ((3084,1935,3108),(3081,1936,3108),(3082,1937,3107)):
        b.land(u,v,r,v,66)
        b.land(r+1,v,3110,v,67)
    b.land(3083,1938,3083,1938,66)
    b.land(3082,1938,3082,1938,67)
    b.land(3082,1939,3083,1939,67)
    for u in (3082,3083):
        b.set(u,67,1938+u-3082,'mossy_stone_brick_stairs[facing=south]')
        b.set(u,68,1940,'andesite_stairs[facing=south]')
    b.set(3083,68,1941,'andesite')
    # 干岸低处两排石枕抵住旧坡面，避开水列和舫西的横向岸道。
    b.fill(x-2,66,1938,x+2,67,1941,STONE)
    # 北端压在石舫西沿，南端两柱落干岸。柱间木槛止在登舫口，不绕封甲板。
    for s in (-1,1):
        u=x+2*s
        b.fill(u,70,1931,u,70,1938,beam)
        b.fill(u,71,1932,u,71,1937,'spruce_fence')
        b.fill(u,69,1938,u,69,1939,EDGE)
        b.set(u,70,1939,'spruce_fence')
        for v in (1931,1938,1940,1946,1951,1953):
            y=69 if v in (1940,1946) else 70
            if v==1931:b.set(u,69,v,'polished_diorite')
            if v==1938:b.fill(u,68,1938,u,68,1939,STONE)
            if v in (1951,1953) and s<0:continue
            b.set(u,y,v,'polished_diorite')
            b.fill(u,y+1,v,u,73,v,wood)
            if v in (1931,1938):b.fill(u,74,v,u,75,v,wood)
            if v==1938:b.set(u,74,v+1,'dark_oak_stairs[half=top,facing=north]')
        b.fill(u,74,1940,u,74,1953,beam)
        b.fill(u,75,1939,u,75,1941,beam)
        b.fill(u,76,1931,u,76,1939,beam)
    # 转角以两坡相交。直廊脊在 Z1952，垂直一支在 X3086。
    # 角上取到两段脊线的最短距离，外角斜合，内角成沟。
    for v in range(1930,1955):
        h=77 if v<=1938 else (76 if v<=1940 else 75)
        for u in range(3074 if v>=1950 else 3083,3090):
            i=u-x
            if abs(i)<2:
                b.set(u,h-1,v,'dark_oak_log[axis=x]' if v in (1931,1938,1940,1946,1951,1953) else 'spruce_slab[type=top]')
            r=abs(i)
            if v>=1950:
                r=min(max(r,v-1952),max(abs(v-1952),i))
            if r>2:
                b.set(u,h,v,'deepslate_tile_slab')
                continue
            b.set(u,h,v,'deepslate_tiles' if r<2 or v<1950 else 'deepslate_tile_slab')
            if r<2:b.set(u,h+1,v,'deepslate_tile_slab' if r else 'polished_deepslate')
    b.fill(3085,74,1953,3088,74,1953,'dark_oak_log[axis=x]')
    b.fill(3085,70,1953,3087,70,1953,'spruce_fence')
    b.set(3088,70,1952,'spruce_fence')


def huafang_west_turn_181(b):
    """西三间南前廊东出，转北入舫。T0063取三跨和回折，屋身仍用原轴。
    灰勒脚、浅墙及檐下横木参绢本，北口、落石和接木做法均为推拟。
    """
    # 西尽间前廊有端墙，东山实墙止于前廊内柱。保留穿廊与穿堂两条净口。
    for x in (3057, 3073):
        b.fill(x,70,1946,x,71,1950,'deepslate_bricks')
    b.fill(3057,70,1952,3057,71,1952,'deepslate_bricks')
    for x in (3058, 3069):
        b.fill(x,70,1951,x+3,71,1951,'deepslate_bricks')
    # 绢本南面浅压边下杂石收台，明间三道旧踏不移。青帘之上深边与浅色出头。
    for x,base in ((3058,'andesite'), (3059,'tuff'), (3060,'andesite'),
                   (3061,'stone'), (3069,'stone'), (3070,'andesite'),
                   (3071,'tuff'), (3072,'andesite')):
        b.set(x,69,1953,base)
    for x in (3057,3062,3068,3073):
        b.set(x,76,1954,'stripped_oak_log[axis=z]')
    for x in (3058,3063,3069):
        b.fill(x,76,1954,x+(4 if x==3063 else 3),76,1954,'stripped_dark_oak_log[axis=x]')
    # 横廊三小跨的柱线 X3073、3077、3081、3084。外檐补连两侧出头，
    # 向北回到落地段。旧廊角最外一片瓦原来仅与旁瓦同高，无下承木。
    cap='dark_oak_slab[type=top]'
    for z in (1950,1954):
        for x in range(3074,3084):
            if x not in (3077,3081):
                b.set(x,74,z,cap)
    # 北接原抬梁。东侧原三格阔步口留足檐下高度，收在两根柱头间。
    for x in (3083,3089):
        b.fill(x,75,1939,x,75,1940,cap)
        b.fill(x,74,1941,x,74,1946,cap)
        b.set(x,74,1946,'stripped_spruce_log[axis=x]')
    b.fill(3083,74,1947,3083,74,1949,cap)
    b.fill(3089,74,1951,3089,74,1954,cap)
    b.set(3089,74,1951,'stripped_spruce_log[axis=x]')
    b.fill(3085,74,1954,3087,74,1954,cap)
    b.set(3088,74,1954,'stripped_spruce_log[axis=z]')
    b.set(3089,74,1953,'stripped_spruce_log[axis=x]')
    b.set(3089,74,1954,'dark_oak_planks')
    for x,z,d in ((3089,1953,'west'),(3088,1954,'north'),(3089,1951,'west')):
        b.set(x,73,z,'spruce_stairs[half=top,facing='+d+']')
    # 山面与矮廊檐交接处用实木收缝。图上未见另隔一室，不竖穿廊隔板。
    for z in (1950,1954):
        b.set(3074,75,z,'dark_oak_planks')
    for z in (1950,1951,1953):
        b.set(3074,76,z,'dark_oak_log[axis=z]')
    # 沿原低槛折回，南侧三格、东侧一格补手搭。南口两柱之间不封。
    b.fill(3085,71,1953,3087,71,1953,'dark_oak_trapdoor[half=bottom,facing=south]')
    b.set(3088,71,1952,'dark_oak_trapdoor[half=bottom,facing=east]')
    # 北后檐外仅在原干地上收半级，顺原浅滩由西向东低下再起。
    # 不改水列、石座和旧路。下滩是游览处理，不作出土水阶或新码头。
    for x,z,base,top in (
        (3055,1944,'tuff','andesite'), (3056,1943,'stone','tuff'),
        (3057,1943,'mossy_cobblestone','stone'), (3058,1943,'stone','andesite'),
        (3060,1943,'stone','tuff'), (3061,1943,'tuff','stone'),
        (3062,1943,'andesite','mossy_cobblestone'), (3063,1943,'stone','andesite'),
        (3064,1943,'tuff','stone')):
        b.set(x,66,z,base)
        b.set(x,67,z,top)
    for x,mat in ((3059,'tuff'),(3060,'andesite'),(3061,'stone'),(3064,'tuff')):
        b.set(x,66,1942,mat)
    b.set(3059,67,1942,'stone')
    b.set(3059,68,1942,'andesite_slab')
    b.set(3060,67,1942,'andesite')
    b.set(3061,67,1942,'mossy_cobblestone_slab')
    b.set(3064,67,1942,'cobblestone_slab')
    b.set(3065,67,1942,'tuff')
    b.set(3066,67,1942,'andesite')
    b.set(3066,68,1942,'andesite_slab')


def shuimu_back_walk(b):
    """T0063 的北沿与东折，接既有纳翠楼后廊。北窗内仍有双排梯，梯外廊单独贯通。"""
    wood='stripped_spruce_log'
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    # 图78溪前没有正式码头。随阁前原有两道矮坎削成石踏，站在干滩也能回阁。
    b.land(3127,1893,3128,1897,67)
    b.land(3127,1898,3128,1900,66)
    # 台基重算会收紧东侧干滩。保持原来沿水边到舫景视点的低岸宽度和标高。
    b.land(3129,1898,3133,1899,66)
    b.land(3133,1896,3136,1898,66)
    for u in (3127,3128):
        b.set(u,68,1892,'andesite_stairs[facing=north]')
        b.set(u,67,1897,'mossy_stone_brick_stairs[facing=north]')
    # 南北檐廊各两格柱距。东端原转角柱从廊心收到外檐。
    b.fill(3121,69,1861,3139,69,1862,EDGE)
    b.fill(3121,69,1862,3139,69,1862,'spruce_planks')
    b.fill(3121,70,1862,3139,73,1862,'air')
    b.set(3120,69,1862,'stone_brick_stairs[facing=east]')
    b.fill(3127,69,1860,3129,69,1860,'stone_brick_stairs[facing=south]')
    b.fill(3121,75,1861,3139,75,1861,tx)
    b.fill(3121,75,1862,3136,75,1862,'spruce_slab[type=top]')
    b.fill(3121,76,1861,3139,76,1861,'stripped_birch_log[axis=x]')
    b.fill(3121,76,1862,3136,76,1862,tx)
    b.fill(3120,76,1860,3139,76,1860,'deepslate_tile_slab')
    b.fill(3120,77,1861,3139,77,1861,'deepslate_tile_slab')
    b.fill(3137,76,1862,3139,76,1862,'deepslate_tiles')
    for u in (3121,3125,3131,3135,3139):
        b.set(u,70,1861,'polished_diorite')
        b.fill(u,71,1861,u,74,1861,wood)
        b.fill(u,75,1861,u,75,1863,tz)
        b.set(u,75,1860,'dark_oak_stairs[half=top,facing=south]')
        if u<3139:
            b.set(u,74,1862,'spruce_stairs[half=top,facing=north]')
            b.set(u,76,1861,tz)
    # 眺廊用木挑头接楼板，原上层通用台基外露的石砖换为木枋。
    for u in (3120,3136):
        b.fill(u,76,1862,u,76,1873,tz)
        b.fill(u,77,1862,u,77,1873,'spruce_slab')
    b.fill(3121,77,1862,3135,77,1862,'spruce_planks')
    b.fill(3121,76,1873,3135,76,1873,tx)
    b.fill(3121,77,1873,3135,77,1873,'spruce_planks')
    for u in (3121,3125,3131,3135):
        b.set(u,76,1873,tz)
        b.set(u,75,1872,'spruce_stairs[half=top,facing=south]')
        b.set(u,83,1872,tz)
    # 图78南面上下分扇，中扇向内收，横穿阁底和登楼的原通道不动。
    for y in (70,78):
        for s in (-1,1):
            a=3128+s*2
            b.fill(a,y,1871,a,y+1,1871,'stripped_acacia_log')
            b.fill(a,y+2,1871,a,y+3,1871,'spruce_fence')
            b.set(a,y+1,1872,'spruce_button[face=wall,facing=south]')
            b.fill(a,y+4,1871,a,y+4,1872,tz)
            a=3128+s*5
            b.set(a,y,1871,'stripped_dark_oak_log[axis=x]')
            b.set(a,y+2,1871,'brown_stained_glass_pane')
            b.set(a,y+3,1871,'spruce_fence')
            b.set(a,y+4,1871,'spruce_slab[type=top]')
        b.fill(3126,y+5,1871,3130,y+5,1871,tx)
        b.fill(3127,y+4,1871,3129,y+4,1871,'dark_oak_trapdoor[half=top]')
    # 楼下明间横路上空作两道罩枋。楼上西壁书橱分格，上案纸砚朝溪。
    for u in (3125,3131):
        b.fill(u,75,1866,u,75,1870,tz)
        b.set(u,74,1866,'dark_oak_stairs[half=top,facing=north]')
        b.set(u,74,1870,'dark_oak_stairs[half=top,facing=south]')
    b.fill(3122,78,1864,3122,78,1866,'spruce_planks')
    b.fill(3122,81,1864,3122,81,1866,tz)
    b.fill(3122,78,1867,3122,81,1867,wood)
    b.set(3123,78,1865,'lectern[facing=east]')
    b.set(3132,78,1870,'stripped_dark_oak_log')
    b.set(3132,79,1870,'polished_blackstone_pressure_plate')
    b.fill(3125,82,1867,3125,82,1870,tz)
    b.set(3125,81,1870,'spruce_stairs[half=top,facing=south]')
    b.set(3125,81,1867,'spruce_stairs[half=top,facing=north]')

    # 梯背入柜，梯前另以一面斜收的板壁分开行梯和下层通道。
    # 梯口、屏板纹样依现有两排梯与穿堂净宽推拟。两侧仍能绕柜入座。
    for i in range(7):
        u=3125+i
        top=min(78,72+i)
        b.fill(u,70,1866,u,top-1,1866,'spruce_planks')
        b.set(u,top,1866,tx)
        if i in (0,3,6):b.fill(u,70,1866,u,top,1866,wood)
        else:
            b.set(u,71,1866,tx)
            if top>73:b.fill(u,72,1866,u,min(74,top-1),1866,'stripped_birch_log')
        if u>=3127:
            b.set(u,78,1866,'dark_oak_fence' if u not in (3127,3131) else wood)
            b.set(u,79,1866,'dark_oak_trapdoor[half=bottom]')
            b.set(u,76,1866,tx)
            b.set(u,77,1866,'spruce_planks')
    b.fill(3127,78,1864,3127,78,1865,'dark_oak_fence')
    b.fill(3127,79,1864,3127,79,1865,'dark_oak_trapdoor[half=bottom]')
    # 三间两缝下落短罩。次间端部各留一面窄立框，过路从中部走。
    # 正身进深八格，罩下明路三格，不动北廊、下层两扇耳门与沿溪灯位。
    for u in (3125,3131):
        b.fill(u,82,1867,u,82,1870,tz)
        for y in (70,78):
            for j in (1867,1868,1869):
                b.set(u,y+4,j,'spruce_trapdoor[half=top]')
            for j in (1867,1869):
                b.set(u,y+3,j,'dark_oak_stairs[facing='+('north' if j==1867 else 'south')+',half=top]')
            b.fill(u,y,1870,u,y+3,1870,wood)
            b.set(u,y+4,1870,tz)
    # 东次间落地罩原角柱移到南侧，保留从案前折回梯口的横向走口。
    b.fill(3131,78,1868,3131,81,1868,'air')
    # 复原图中南檐两层次间各有偏浅的上段及横档。
    # 两窗与榻、案均在原处，柱列及明间门宽不变。
    for y in (70,78):
        for i in (-6,-5,-4,4,5,6):
            u=3128+i
            b.set(u,y,1871,tx)
            b.set(u,y+1,1871,wood if abs(i)==5 else GLASS)
            b.set(u,y+2,1871,wood if abs(i)==5 else GLASS)
            b.set(u,y+3,1871,'stripped_spruce_log[axis=x]')
            b.set(u,y+4,1871,'stripped_spruce_log' if abs(i)==5 else 'brown_stained_glass_pane')



def creek_pavilion_top(b,x,z):
    """图76内外两层方格。参图78试作重檐，上檐不作可登层。"""
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    for a in (-2,2):
        b.fill(x+a,76,z-2,x+a,79,z+2,tz)
        b.fill(x-2,76,z+a,x+2,79,z+a,tx)
        for j in (-1,0,1):
            b.set(x+a,78,z+j,'spruce_trapdoor[half=top]')
            b.set(x+j,78,z+a,'spruce_trapdoor[half=top]')
        for c in (-2,2):
            b.fill(x+a,76,z+c,x+a,79,z+c,'stripped_spruce_log')
            b.set(x+a,78,z+c,JADE)
        b.fill(x+a,79,z-3,x+a,79,z+3,tz)
        b.fill(x-3,79,z+a,x+3,79,z+a,tx)
    # 外沿两层灰瓦，护角的脊瓦逐格落到檐口。北侧外檐略收，避开斋院廊顶。
    for i in range(-6,7):
        for j in range(-5,7):
            u,v=x+i,z+j
            r=max(abs(i),abs(j))
            diag=abs(i)==abs(j)
            if r>=3:
                lift=6-r+int(diag)+max(0,min(abs(i),abs(j))-4)
                h=76+lift//2
                if h>76:b.fill(u,76,v,u,h-1,v,'dark_oak_planks')
                b.set(u,h,v,'deepslate_tiles' if lift%2 else 'deepslate_tile_slab')
                if r==6:b.set(u,75,v,'dark_oak_slab[type=top]')
                if diag:b.set(u,h,v,'polished_deepslate')
            if r<=4:
                rise=(6,4,2,1,0)[r]+int(diag)+int(diag and r==4)
                h=79+rise//2
                if h>79:b.fill(u,79,v,u,h-1,v,'stripped_spruce_log')
                b.set(u,h,v,('polished_deepslate' if diag else 'deepslate_tiles')
                      if rise%2 else ('polished_deepslate_slab' if diag else 'deepslate_tile_slab'))
    b.set(x,82,z,'chiseled_deepslate')
    b.set(x,83,z,'deepslate_brick_slab')
    # 檐下靠两侧坐，视线从内柱间透向石舫。
    for s in (-1,1):
        u=x+s*4
        for t in (-1,1):
            b.set(u,71,z+t*3,'stripped_spruce_log')
            b.set(x+s*3,70,z+t*2,'dark_oak_log[axis=z]')
            b.set(u,74,z+t*2,'spruce_stairs[half=top,facing='+('south' if t>0 else 'north')+']')
        b.fill(u,75,z-3,u,75,z+3,'stripped_dark_oak_log[axis=z]')
        b.fill(x-3,75,z+s*4,x+3,75,z+s*4,'stripped_dark_oak_log[axis=x]')
    # 上檐下的套方留一道通气缝。亮格嵌在四根内柱之间，低檐下
    # 的梁头循柱轴探出，朝舫一面保持敞口。对缝与小木作属拟补。
    for s in (-1,1):
        a=x+2*s
        c=z+2*s
        b.fill(a,78,z-1,a,78,z+1,'spruce_fence')
        b.fill(x-1,78,c,x+1,78,c,'spruce_fence')
        for t in (-1,1):
            u=x+4*s
            j=z+4*t
            b.set(u+s,75,j,tx)
            b.set(u,75,j+t,tz)
            b.set(u+s,74,j,'dark_oak_stairs[half=top,facing='+('west' if s>0 else 'east')+']')
            b.set(u,74,j+t,'dark_oak_stairs[half=top,facing='+('north' if t>0 else 'south')+']')
            b.set(u+s,75,j+t,'stripped_spruce_log')
            b.set(u+s,74,j+t,'spruce_slab[type=top]')
            b.set(u+s,75,z+2*t,tx)
            b.set(a,75,j+t,tz)
            b.set(a,76,z+3*t,tz)
            b.set(a+s,76,z+2*t,tx)
            b.set(a+s,74,z+2*t,'spruce_stairs[half=top,facing='+('west' if s>0 else 'east')+']')
            b.set(a,74,z+3*t,'spruce_stairs[half=top,facing='+('north' if t>0 else 'south')+']')
    # 朝水的一面由内柱向外廊标出石槛两端，阶口至廊心无升坎。
    for s in (-1,1):
        u=x+2*s
        b.fill(u,69,z+3,u,69,z+5,'stripped_dark_oak_log[axis=z]')
        b.set(u,69,z+6,'polished_andesite_slab')
        b.set(u,68,z+6,STONE)
        for t in (-1,1):
            v=z+3*t
            b.set(x+4*s,71,v,'stripped_mangrove_log')
            b.set(x+4*s,71,v-t,'spruce_trapdoor[half=bottom]')


def creek_pavilion_bank(b):
    """图76的岸石及浅凸岸。按已有干滩收作两级石踏，不添正式码头。"""
    # 保持原滩的两道标高，避开重算地形时向上抬起的岸脚。
    b.land(3097,1900,3102,1901,67)
    b.land(3097,1902,3102,1905,66)
    for i in (3099,3100):
        b.set(i,68,1899,'andesite_stairs[facing=north]')
        b.set(i,67,1899,STONE)
        b.set(i,67,1900,'andesite')
        b.set(i,67,1901,'mossy_stone_brick_stairs[facing=north]')
        b.set(i,66,1901,STONE)
        b.set(i,66,1902,'andesite')
        b.set(i,66,1903,'tuff')
    for i,j in ((3098,1900),(3101,1900),(3101,1901),(3098,1902),(3100,1904)):
        b.set(i,67 if j<=1901 else 66,j,'cobblestone')
    for i,j in ((3097,1900),(3098,1901),(3097,1901),(3101,1902),(3102,1902),
                (3102,1903),(3101,1903),(3097,1904)):
        h=67 if j<=1901 else 66
        b.set(i,h,j,'tuff')
        b.set(i,h+1,j,'andesite_slab' if i%2 else 'mossy_cobblestone_slab')


def nacui_lodge(b):
    """清华 T0063、样1704、样1203。南北三格，东西出廊，南稍西附一小间。
    二层参第2号图78。梯位、悬额方向和楼内做法推拟。西匾沿用旧坐标。
    """
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    wood='stripped_spruce_log'
    b.land(3136,1839,3152,1857)
    # 三开间向西，廊内檐退三格。外檐柱不与门扇共线。
    roll(b,3144,1848,77,8,7,3,[],transverse=True,axes=(-8,-3,3,8),tall=7)
    # 楼板下为木挑梁，撤去普通地面卷棚的整片石基。
    b.fill(3135,75,1839,3153,75,1857,'air')
    for y in (70,77):
        b.fill(3136,y-1,1839,3152,y-1,1857,EDGE if y==70 else tx)
        b.fill(3137,y-1,1840,3151,y-1,1856,'spruce_planks')
        b.fill(3137,y,1840,3151,y+5,1856,'air')
        for u in (3137,3140,3148,3151):
            b.fill(u,y+5,1840,u,y+5,1856,tz)
            for j in (1840,1845,1851,1856):
                b.fill(u,y,j,u,y+4,j,wood)
                if y==70:b.set(u,y,j,'polished_diorite')
                b.set(u,y+4,j,JADE)
                b.fill(3137,y+5,j,3151,y+5,j,tx)
            for a,c in ((1840,1845),(1845,1851),(1851,1856)):
                if u in (3140,3148):
                    shutter_bay(b,u,y,a,0,1,c-a,5,door=a==1845)
                else:
                    if y==77:
                        b.fill(u,y,a+1,u,y,c-1,'mangrove_fence')
                        b.fill(u,y+1,a+1,u,y+1,c-1,'spruce_trapdoor[half=bottom]')
                    for k in (a+1,c-1):b.set(u,y+4,k,'dark_oak_slab[type=top]')
        for j in (1840,1856):
            b.fill(3141,y,j,3147,y+4,j,WHITE)
            b.fill(3141,y,j,3147,y,j,STONE if y==70 else BEAM)
            b.fill(3143,y+2,j,3145,y+3,j,GLASS)
            b.fill(3142,y+1,j,3146,y+1,j,tx)
            b.fill(3142,y+4,j,3146,y+4,j,tx)
            for u in (3142,3146):b.fill(u,y+2,j,u,y+3,j,wood)
            for u in (3138,3149):
                if y==77:b.fill(u,y,j,u+1,y,j,'mangrove_fence')
        for j in (1845,1851):
            for u in (3139,3147):
                b.fill(u,y+5,j-1,u+2,y+5,j-1,tx)
            b.set(3144,y+4,j,LAMP)
        # 南窗长榻，落地罩不封闭明间横路。楼上另设凭窗小案。
        b.fill(3141,y,1854,3145,y,1855,'spruce_slab')
        b.fill(3141,y,1855,3145,y,1855,'spruce_stairs[facing=south]')
        b.fill(3141,y+4,1851,3147,y+4,1851,tx)
        for u in (3141,3147):
            b.fill(u,y,1851,u,y+3,1851,'spruce_fence')
            b.set(u,y+3,1851,'stripped_spruce_log')
    # 出廊外端以横枋托上层栏下的窄沿。楼面下的挑头和次间照明推拟。
    for u,s in ((3137,-1),(3151,1)):
        b.fill(u+s,75,1840,u+s,75,1856,'dark_oak_slab[type=top]')
        for j in (1840,1845,1851,1856):
            b.set(u+s,75,j,tx)
            b.set(u+s,74,j,'dark_oak_stairs[half=top,facing='+('east' if s<0 else 'west')+']')
        for j in (1845,1851):
            b.fill(u,75,j,u-2*s,75,j,tx)
            b.set(u-s,74,j,LAMP)
            b.set(u-s,81,j,LAMP)
    for x in (3135,3153):
        b.fill(x,69,1847,x,69,1849,'stone_brick_stairs[facing='+('east' if x<3144 else 'west')+']')
    # 两人并行的直梯向东登到上层后廊，楼口护沿留在两侧。
    for x in range(3140,3149):
        b.fill(x,70,1842,x,75,1843,'air')
        b.fill(x,77,1842,x,80,1843,'air')
        if x in (3140,3148):continue
        y=70+x-3141
        b.fill(x,70,1842,x,y,1843,'spruce_planks')
        b.fill(x,y,1842,x,y,1843,'spruce_stairs[facing=east]')
        if y<76:b.fill(x,76,1842,x,76,1843,'air')
    for j in (1841,1844):
        b.fill(3140,76,j,3148,76,j,tx)
        b.fill(3141,77,j,3147,77,j,'dark_oak_fence')
    b.fill(3148,70,1842,3148,74,1843,WHITE)
    b.fill(3148,75,1842,3148,75,1843,tz)
    b.fill(3140,77,1842,3140,77,1843,'dark_oak_fence')
    b.fill(3140,78,1842,3140,80,1843,GLASS)
    b.fill(3141,77,1846,3143,77,1846,'dark_oak_slab[type=top]')
    b.set(3143,77,1846,BEAM)
    b.set(3143,78,1846,'polished_blackstone_pressure_plate')
    b.set(3142,77,1847,'spruce_slab')
    tablet(b,3140,82,1848,'納翠樓','west')
    # T0063 楼南偏西一小格的南边与阁后廊分开。原通路仍从东边的曲尺廊绕行。
    # 南墙退一格，留一行露空，屋面在窄隙两侧分别收檐。窗、脚边青石及光缝宽推拟。
    b.fill(3137,69,1857,3144,69,1860,EDGE)
    b.fill(3138,69,1857,3143,69,1859,'spruce_planks')
    b.fill(3138,70,1856,3143,74,1859,'air')
    b.fill(3137,70,1857,3137,74,1860,WHITE)
    b.fill(3137,70,1857,3137,70,1860,STONE)
    b.fill(3137,72,1858,3137,73,1859,GLASS)
    b.set(3138,70,1858,'spruce_slab')
    b.fill(3138,70,1860,3143,74,1860,WHITE)
    b.fill(3138,70,1860,3143,70,1860,STONE)
    for i in (3138,3141,3142,3143):
        b.set(i,71,1860,tx)
        b.fill(i,72,1860,i,73,1860,'spruce_fence')
    for u in (3137,3140,3144):
        for j in (1856,1860):
            b.fill(u,70,j,u,74,j,wood)
            b.set(u,70,j,'polished_diorite')
    b.fill(3137,74,1860,3144,74,1860,tx)
    b.fill(3144,74,1856,3144,74,1860,tz)
    for j in range(1857,1861):
        b.fill(3137,75,j,3144,75,j,tx)
        b.fill(3136,76,j,3144,76,j,'deepslate_tiles' if j in (1858,1859) else 'deepslate_tile_slab')
    b.set(3141,74,1859,LAMP)
    # 水木清华北廊向东接出，屋脊止在阁东山，挑出一条低檐与东折廊交接。
    b.fill(3137,69,1861,3143,69,1861,PAVE)
    b.fill(3137,70,1861,3143,77,1861,'air')
    b.fill(3137,75,1862,3143,75,1862,tx)
    b.fill(3137,76,1862,3143,76,1862,'deepslate_tile_slab')
    for u in (3138,3140,3143):
        b.set(u,75,1862,tz)
        b.set(u,74,1862,'dark_oak_stairs[half=top,facing=south]')
    for i in (3137,3143):
        b.set(i,70,1861,'smooth_stone_slab')
    b.fill(3144,70,1861,3144,74,1861,wood)
    b.fill(3145,69,1856,3148,69,1862,'spruce_planks')
    b.fill(3145,70,1856,3147,73,1862,'air')
    b.fill(3144,74,1856,3148,74,1856,tx)
    b.fill(3144,74,1862,3148,74,1862,tx)
    # 南口廊与阁北廊相接，保留原阁北路整幅净空。
    b.fill(3139,69,1862,3147,69,1862,'spruce_planks')
    b.fill(3139,70,1862,3147,73,1862,'air')
    b.fill(3144,75,1860,3148,75,1863,tz)
    b.fill(3144,76,1860,3148,76,1863,'deepslate_tile_slab')
    b.fill(3145,76,1860,3147,76,1863,'deepslate_tiles')
    for x in (3144,3148):
        b.fill(x,70,1863,x,74,1863,wood)
        b.set(x,69,1863,STONE)
    b.fill(3145,69,1863,3147,69,1863,EDGE)
    b.fill(3145,69,1864,3147,69,1864,'stone_brick_stairs[facing=north]')
    # 站点在土坡断坎。石路随两道原地势起落，宽两格，不在山前另筑高台。
    def tread(x,z,h,face=None):
        b.fill(x,68,z,x,h-1,z,STONE)
        b.set(x,h-1,z,PAVE if face is None else 'andesite_stairs[facing='+face+']')
        b.fill(x,h,z,x,h+3,z,'air')
    for u in range(3113,3118):tread(u,1838,71)
    for u in (3113,3114,3115):tread(u,1839,71)
    for u in (3116,3117):
        tread(u,1839,71,'north')
        tread(u,1840,70)
    for j in (1841,1842):
        for u in range(3116,3123):tread(u,j,70)
    for u in (3121,3122):
        for j in range(1843,1848):
            tread(u,j,71 if j<1845 else 72,'south' if j in (1843,1845) else None)
    for j in (1847,1848):
        for u in range(3121,3135):
            h=72-sum(u>n for n in (3129,3131,3133))
            tread(u,j,h,'west' if u in (3129,3131,3133) else None)


def xiuqing_main(b):
    """五间两卷。图76内外柱线的进深比例，南廊约为背廊两倍。
    双卷与中缝保留，南扇退两格。正中可从前阶穿至后廊两旁。
    """
    x,z=3184,1852
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    axes=(3168,3174,3180,3188,3194,3200)
    b.land(3164,1836,3204,1868)
    roll(b,x,z,71,19,14,5,[0],surround=(16,11),tall=8,axes=(-16,-10,-4,4,10,16))
    # 北背廊柱距三格，南廊五格，两端向东院、纳翠楼各折两次。
    b.fill(3168,71,1861,3200,77,1863,'air')
    for u in axes:
        b.fill(u,72,1861,u,77,1861,RED)
        b.set(u,71,1861,'polished_diorite')
        b.fill(u,78,1861,u,78,1866,tz)
        b.set(u,77,1862,'dark_oak_stairs[half=top,facing=north]')
        b.set(u,77,1865,'dark_oak_stairs[half=top,facing=south]')
    for u,v in zip(axes,axes[1:]):
        shutter_bay(b,u,71,1861,1,0,v-u,6,door=u==3180)
        # 前廊各格在柱间下挂浅罩。透扇分出下槛、横披，取早画层次。
        b.fill(u+1,76,1861,v-1,76,1861,'spruce_trapdoor[half=top]')
        b.fill(u+1,77,1866,v-1,77,1866,JADE)
        for a in (u+1,v-1):
            b.set(a,76,1866,'dark_oak_stairs[half=top,facing='+('west' if a==u+1 else 'east')+']')
        if u==3180:continue
        k=(u+v)//2
        b.fill(k-1,72,1861,k+1,72,1861,tx)
        b.fill(k-1,73,1861,k+1,75,1861,GLASS)
        b.fill(k-1,75,1861,k+1,75,1861,'spruce_fence')
        b.set(k,76,1864,LAMP)
        b.set(k,77,1864,tx)
        b.fill(k,78,1862,k,78,1865,tz)
        b.fill(k-1,71,1860,k+1,71,1860,'spruce_slab')
    # 补侧面收口，东、西两侧殿门在廊下，不把折廊架到槛窗中。
    for a in (3168,3200):
        b.fill(a,71,1858,a,76,1860,'air')
        b.fill(a,77,1857,a,77,1861,tz)
        # 侧窗与转角金柱之间留一樘，木槛不封廊道。
        b.fill(a,71,1858,a,72,1860,'mangrove_planks')
        b.fill(a,73,1858,a,75,1860,GLASS)
        b.fill(a,76,1858,a,76,1860,'spruce_fence')
        b.fill(a,77,1852,a,77,1861,tz)
    # 明间前后可通过，两边次间内设落地隔扇、短榻与书案。
    # 读书、观画、偶尔进膳见第5号第110页，原器物与确切间位无从得知。
    for a,s in ((3174,-1),(3194,1)):
        b.fill(a,77,1841,a,77,1861,tz)
        for j in (1842,1843,1844,1851,1853,1859,1860):
            b.fill(a,71,j,a,72,j,'spruce_planks')
            b.fill(a,73,j,a,75,j,'spruce_fence')
            b.set(a,76,j,BEAM)
        b.fill(a,76,1845,a,76,1850,'spruce_trapdoor[half=top]')
        b.fill(a,76,1854,a,76,1858,'spruce_trapdoor[half=top]')
        for j in (1844,1851,1853,1859):
            b.fill(a,71,j,a,76,j,'stripped_dark_oak_log')
        b.fill(a+4*s,71,1855,a+4*s,71,1858,'spruce_stairs[facing='+('east' if s>0 else 'west')+']')
        b.fill(a+2*s,71,1856,a+2*s,71,1857,'spruce_slab[type=top]')
    # 背北坐榻，前留观画的通长案面。前卷明间无家具。
    seat(b,x,71,1845)
    b.fill(3181,71,1849,3187,71,1849,'dark_oak_slab[type=top]')
    for a in (3181,3187):b.set(a,71,1849,BEAM)
    b.fill(3183,72,1849,3185,72,1849,'white_carpet')
    b.set(3187,72,1849,'polished_blackstone_pressure_plate')
    b.fill(3169,71,1842,3169,74,1848,'bookshelf')
    b.fill(3169,75,1842,3169,75,1848,tz)
    for j in (1842,1845,1848):b.fill(3169,71,j,3169,74,j,'stripped_dark_oak_log')
    b.set(3170,71,1847,'lectern[facing=east]')
    reading_desk(b,3177,71,1844)
    b.fill(3196,71,1844,3198,71,1846,'spruce_slab[type=top]')
    for u in (3196,3198):
        b.set(u,71,1848,'dark_oak_stairs[facing=south]')
        b.set(u,71,1842,'dark_oak_stairs[facing=north]')
        b.set(u,72,1845,'birch_pressure_plate')
    # 台基正面三段，从旧站下的石岸拾级到外廊，中明间宽。
    b.fill(3164,68,1867,3204,68,1872,PAVE)
    for j in (1867,1868,1869,1870):
        b.fill(3180,68,j,3188,68,j,EDGE)
    for a,width in ((3184,3),(3171,1),(3197,1)):
        b.fill(a-width,69,1867,a+width,69,1867,STONE)
        b.fill(a-width,70,1867,a+width,70,1867,'stone_brick_stairs[facing=north]')
        b.fill(a-width,69,1868,a+width,69,1868,'stone_brick_stairs[facing=north]')
        for s in (-1,1):
            u=a+s*(width+1)
            b.fill(u,69,1867,u,70,1867,EDGE)
            b.set(u,69,1868,EDGE)
    b.fill(3182,69,1836,3186,69,1836,STONE)
    b.fill(3182,70,1836,3186,70,1836,'stone_brick_stairs[facing=south]')
    b.fill(3182,69,1835,3186,69,1835,'stone_brick_stairs[facing=south]')
    # 旧登记点在坡坎以南，沿原草坡两折置石踏，不向溪水伸出码头。
    b.land(3183,1876,3185,1880,67)
    b.land(3183,1881,3184,1884,66)
    b.land(3181,1883,3182,1885,66)  # 同岸南望岩水澄华的旧脚位。
    b.fill(3183,68,1875,3185,68,1875,'andesite_stairs[facing=north]')
    b.fill(3183,67,1876,3185,67,1879,'andesite')
    b.fill(3183,67,1880,3184,67,1880,'andesite_stairs[facing=north]')
    b.fill(3183,68,1876,3185,70,1880,'air')
    b.fill(3183,67,1881,3184,70,1884,'air')
    tablet(b,x,77,1866,'別有洞天')
    mark(b,'别有洞天',3187,69,1869)


def xiuqing_spur_131(b):
    """秀清村南路图东院后檐一线北行，绕山肩折到桥西。门位参图上两短框。"""
    # 上山一段随已有丘面压阶。只叠放，不铺平台。低处收墙到原有檐枋及桥头柱。
    def rise(i,j):
        return max([68]+[y for y in range(69,81) if b.get(i,y,j) in
                   ('grass_block','dirt','stone','mossy_cobblestone','andesite','cobblestone','tuff')])
    def run(i,j,top):
        f=rise(i,j)
        if (i,j)==(3226,1843):f=69
        b.set(i,f+1,j,STONE)
        if f+2<top:b.fill(i,f+2,j,i,top-1,j,WHITE)
        b.set(i,top,j,'deepslate_tiles')
        if j!=1843:b.set(i,top+1,j,'deepslate_tile_slab')
    # 东院后廊东端到上坡处，借旧东山的柱线收头。近门两端设窄墙垛。
    for j in range(1843,1827,-1):
        if j not in (1836,1837,1838):
            run(3226,j,74 if j>=1841 or j<=1829 else 73)
    for i,j,h in ((3226,1827,74),(3226,1826,75),(3226,1825,76),(3226,1824,77),
                  (3226,1823,78),(3226,1822,79),(3227,1822,79),(3227,1821,79),
                  (3228,1821,78),(3229,1821,77),(3229,1820,77),
                  (3230,1820,76),(3231,1820,75),(3232,1820,74)):
        run(i,j,h)
    for i in range(3233,3239):
        run(i,1820,73)
    # 门洞净宽三格，不把一小段框扩成整座楼。北口沿原路留净空，
    # 保留西桥阶北栏端头、原岸石和下滩的回折。
    for x,z,dx,dz in ((3226,1837,0,1),(3241,1820,1,0)):
        def put(u,h,v,m):
            b.set(x+dx*u+dz*v,h,z+dz*u+dx*v,m)
        axis='x' if dx else 'z'
        for u in (-2,2):
            for v in (-1,0,1):
                # 桥西北低滩在此上岸，过道上只挑出门檐。
                if dx and v<0:continue
                put(u,69,v,'polished_andesite')
                for h in (70,71,72):
                    put(u,h,v,'stripped_spruce_log' if v else STONE)
            for v in (-1,1):
                if dx and v<0:continue
                facing=('west' if u<0 else 'east') if dx else ('north' if u<0 else 'south')
                put(u//2,72,v,'dark_oak_stairs[half=top,facing='+facing+']')
        for u in range(-2,3):
            for v in (-1,0,1):
                put(u,73,v,'dark_oak_log[axis='+axis+']')
                put(u,74,v,'deepslate_tile_slab' if v else 'deepslate_tiles')
            put(u,75,0,'polished_deepslate_slab')
    # 院外由原砾石路西转门内，石口与后阶间断续嵌石，不在桥上重铺。
    for i in range(3218,3236):
        for j in (1836,1837,1838):
            if i in (3225,3226,3227) or j==1837 or (i+j)%4==0:
                b.set(i,68,j,EDGE if i in (3225,3227) else 'andesite' if (i+j)%2 else PAVE)
        b.fill(i,69,1837,i,72,1837,'air')
    for j in range(1838,1842):
        b.set(3218,68,j,PAVE)
        b.fill(3218,69,j,3218,72,j,'air')


def xiuqing_inner_court(b):
    """正殿东的独院。图76中三间前后各一浅廊。保留溪湾、东南斜墙和旧门。
    早期画本仅借槛窗和月门。未依东溪的题名拟定此处用途。
    """
    x,z=3218,1851
    wood='stripped_spruce_log'
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    b.land(3209,1843,3227,1859)
    roll(b,x,z,70,8,7,3,[],tall=7,axes=(-8,-3,3,8))
    for j in (1844,1847,1855,1858):
        b.fill(3210,70,j,3226,75,j,'air')
        b.fill(3210,75,j,3226,75,j,tx)
        b.fill(3210,76,j,3226,76,j,JADE)
        for u in (3210,3215,3221,3226):
            b.fill(u,70,j,u,74,j,wood)
            b.set(u,70,j,'polished_diorite')
            b.set(u,75,j,'chiseled_sandstone')
            b.fill(u,76,1844,u,76,1858,tz)
        if j in (1847,1855):
            for u,v in ((3210,3215),(3215,3221),(3221,3226)):
                shutter_bay(b,u,70,j,1,0,v-u,5,door=u==3215)
                if u!=3215:
                    b.fill(u+2,72,j,v-2,73,j,GLASS)
                    b.fill(u+1,74,j,v-1,74,j,'spruce_trapdoor[half=top]')
                    b.fill(u+1,71,j,v-1,71,j,tx)
    for u in (3210,3226):
        for j in (1845,1856):
            b.fill(u,70,j,u,74,j+1,'air')
            b.fill(u,75,j,u,75,j+1,tz)
        b.fill(u,70,1848,u,75,1854,WHITE)
        b.fill(u,70,1848,u,70,1854,STONE)
        b.fill(u,72,1850,u,73,1852,GLASS)
        b.fill(u,71,1849,u,71,1853,tz)
        b.fill(u,74,1849,u,74,1853,tz)
        for j in (1849,1853):b.fill(u,72,j,u,73,j,wood)
    for u in (3215,3221):
        b.fill(u,75,1847,u,75,1855,tz)
        for j in (1848,1854):
            b.fill(u,70,j,u,73,j,'spruce_fence')
            b.set(u,74,j,BEAM)
        for j in (1845,1851,1857):b.set(u,74,j,LAMP)
    # 北窗小案，南次间低榻。沿窗各留一过道。
    b.fill(3211,70,1848,3214,70,1848,'dark_oak_slab[type=top]')
    b.set(3211,70,1848,BEAM)
    b.set(3211,71,1848,'polished_blackstone_pressure_plate')
    b.set(3213,70,1850,'spruce_stairs[facing=south]')
    b.fill(3222,70,1854,3225,70,1854,'spruce_stairs[facing=south]')
    b.fill(3223,70,1852,3224,70,1852,'dark_oak_slab')
    # 明间南阶斜接旧月门。院墙南段与转角不向溪里推。
    b.fill(3217,69,1860,3219,69,1860,'stone_brick_stairs[facing=north]')
    b.fill(3217,69,1842,3219,69,1842,'stone_brick_stairs[facing=south]')
    b.fill(3228,69,1856,3228,69,1857,'stone_brick_stairs[facing=west]')
    b.fill(3217,68,1861,3219,68,1866,PAVE)
    b.fill(3215,68,1865,3217,68,1873,EDGE)
    b.fill(3211,68,1868,3216,68,1870,EDGE)
    screen(b,[(866.5,752.75),(866.5,756),(868.75,756),(868.75,754.75),(870,753.5)],height=6)
    round_gate(b,3216,1872,True)
    # 院墙西头接廊侧。沿院内明路穿到殿前，开一个平顶便口。
    b.fill(3210,69,1868,3210,72,1870,'air')
    b.fill(3210,73,1867,3210,73,1871,tz)
    b.fill(3202,68,1868,3209,68,1870,PAVE)
    b.fill(3210,68,1868,3210,68,1870,EDGE)
    # 斜墙外保留台东最后两块护脚石。仍以原岸为界。
    b.fill(3224,69,1859,3224,69,1862,STONE)
    b.fill(3224,70,1859,3224,74,1862,WHITE)
    b.fill(3224,75,1859,3224,75,1862,'deepslate_tile_slab')
    b.fill(3225,69,1862,3225,69,1863,EDGE)


def xiuqing_turns(b):
    """正殿南廊向外，先横、再向北、再横。步高由正殿向两端落一级。
    图76两端均有节间，东廊西半收紧以避原溪湾。弯内不立独柱堵路。
    """
    tx='dark_oak_log[axis=x]'
    tz='dark_oak_log[axis=z]'
    for west in (True,False):
        x,a,z,c=(3146,3156,1859,3165) if west else (3210,3206,1856,3203)
        direction=1 if west else -1
        # 先合并三段投影。廊面净宽三格，转角连成一片。
        center=[(u,z) for u in range(x,a,direction)]
        center.extend((a,j)for j in range(z,1864))
        center.extend((u,1864)for u in range(a,c+direction,direction))
        dist={}
        for u,j in center:
            for i in range(u-3,u+4):
                if not min(x,c)<=i<=max(x,c) or i==c:continue
                for k in range(j-3,j+4):
                    d=max(abs(i-u),abs(k-j))
                    dist[i,k]=min(d,dist.get((i,k),4))
        stair=3162 if west else 3204
        for (i,k),d in sorted(dist.items()):
            if not west and i==3210:continue
            if not west and i>=3209 and k<=1858:continue
            if d<3:
                mat='spruce_planks' if d<2 else EDGE
                if direction*(i-stair)>0 and k>=1862:
                    b.fill(i,69,k,i,70,k,mat)
                    b.fill(i,71,k,i,75,k,'air')
                elif i==stair and k>=1862:
                    b.set(i,69,k,STONE)
                    b.set(i,70,k,'stone_brick_stairs[facing='+('east' if west else 'west')+']')
                    b.fill(i,71,k,i,75,k,'air')
                else:
                    b.set(i,69,k,mat)
                    b.fill(i,70,k,i,75,k,'air')
                b.set(i,75,k,(tz if abs(i-a)<=2 else tx) if d==2 else 'spruce_slab[type=top]')
            if abs(i-c)<=1 and k>=1861:continue
            b.set(i,76,k,'deepslate_tile_slab' if d==3 else 'deepslate_tiles')
            if d<2:b.set(i,77,k,'deepslate_tile_slab' if d==1 else 'deepslate_tiles')
        posts=([(3148,1857),(3152,1857),(3158,1857),(3150,1861),(3154,1861),
                (3154,1866),(3159,1866),(3158,1862),(3163,1866),(3163,1862)]
               if west else [(3204,1854),(3208,1854),(3208,1858),(3208,1862),(3208,1866)])
        for u,j in posts:
            b.set(u,69,j,STONE)
            b.set(u,70,j,'polished_diorite')
            b.fill(u,71,j,u,74,j,'stripped_spruce_log')
            b.set(u,75,j,JADE)
        for i in ((3150,3154,3158,3162,3164) if west else (3204,3208)):
            k=1864 if (i>=3158 if west else i==3204) else z
            b.fill(i,75,k-2,i,75,k+2,tz)
        for i,k in (((3151,z),(3156,1863),(3161,1864))if west else ((3206,1859),(3206,1864))):
            b.set(i,75,k,tx)
            b.set(i,74,k,LAMP)
        # 压在殿檐下的短梁。石踏进南面前廊，檐柱在净道以外。
        u=3164 if west else 3204
        b.fill(u,75,1862,c,75,1866,tx)
        b.fill(u,76,1862,c,76,1866,'deepslate_tile_slab')
    # 东端偏厦退一格，西入纳翠楼时向北转。
    b.fill(3208,69,1856,3210,69,1857,'spruce_planks')
    b.fill(3208,70,1856,3210,74,1857,'air')
    b.fill(3208,75,1856,3210,75,1857,tx)
    b.fill(3145,70,1857,3147,73,1861,'air')
    b.fill(3146,70,1856,3147,73,1856,'air')
    b.fill(3147,69,1859,3149,69,1859,'spruce_planks')
    b.fill(3147,70,1859,3149,73,1859,'air')


def xiuqing_watergate(b,x,z):
    """秀清村南路 T0063 西口。中间方台内外两圈，北单列、南双列横蹬。
    关顶的上架、屋式与色制未见晚期立样。保留原水洞和岸脚，不推定闸板。"""
    trim='polished_diorite'
    b.water(x-10,z-6,x+10,z+6)
    # 原过水断面及两岸贴山小口。横蹬折在岸上，上台不再穿门屋的山墙。
    for j in range(-19,20):
        soffit=61 if abs(j)>7 else 72-round(4*(j/7)**2)
        v=z+j
        turn=14<=abs(j)<=17
        b.fill(x-5,soffit,v,x+5,76,v,STONE)
        if abs(j)==7:
            # 仅包砌原来露土的内壁，水底与水面净宽都不变。
            b.fill(x-5,65,v,x+5,67,v,STONE)
            b.fill(x-5,67,v,x+5,67,v,PAVE)
        if turn:
            b.fill(x-5,69,v,x+5,73,v,'air')
        for s in (-1,1):
            b.set(x+5*s,soffit,v,PAVE)
            if abs(j)<=7:
                b.set(x+5*s,soffit+1,v,'andesite')
            if abs(j)<=9:
                # 东西口各作浅出石面。黄签图画有对向弧记，未将弧记当作闸槽。
                b.fill(x+6*s,72,v,x+6*s,74,v,STONE)
                if abs(j)<=6:
                    b.set(x+6*s,72,v,trim)
                else:
                    b.set(x+6*s,71,v,'polished_andesite_stairs[facing='+('east' if s<0 else 'west')+',half=top]')
                b.set(x+7*s,74,v,'stone_brick_stairs[facing='+('east' if s<0 else 'west')+',half=top]')
                b.set(x+7*s,75,v,PAVE)
                b.set(x+6*s,75,v,STONE)
                b.set(x+8*s,75,v,'polished_andesite_stairs[facing='+('east' if s<0 else 'west')+',half=top]')
            if abs(j)>9 and not turn:
                b.fill(x+5*s,69,v,x+5*s,74,v,PAVE if abs(j) in (13,18) else STONE)
            if turn:
                b.set(x+5*s,74,v,trim)
        if turn and abs(j)==16:
            b.set(x,73,v,LAMP)
        width=8 if abs(j)<=9 else 6
        b.fill(x-width,76,v,x+width,76,v,trim)
        b.fill(x-width+1,76,v,x+width-1,76,v,PAVE)
        if abs(j)<=5:
            b.fill(x-5,76,v,x+5,76,v,EDGE)
        for s in (-1,1):
            # 绢本两边垛口，临水侧中段稍进，顶面不断路。垛数随格。
            u=x+s*width
            b.set(u,77,v,STONE)
            if j and j%2==0:
                b.set(u,78,v,'stone_brick_slab')
    for s in (-1,1):
        for i in (-7,7):
            b.set(x+i,77,z+s*9,STONE)
        # 早图见方形浅色门额，留素，不添关名。
        b.fill(x+s*7,73,z-2,x+s*7,73,z+2,trim)
        for j in (-3,3):
            b.set(x+s*7,73,z+j,'chiseled_stone_bricks')
        for i in (-6,6):
            b.set(x+i,74,z+10*s,STONE)
            b.set(x+i,75,z+10*s,STONE)
            b.fill(x+i,75,z+11*s,x+i,75,z+18*s,STONE)
        # 保留原两岸接地范围。改竖上整级为横向半级，水陆原线不外拓。
        b.fill(x-6,68,z+s*19,x+6,68,z+s*21,STONE)
        b.fill(x-5,69,z+s*19,x+5,76,z+s*19,'air')
        b.fill(x-2,68,z+s*22,x+2,68,z+s*29,PAVE)
        b.fill(x-2,69,z+s*22,x+2,76,z+s*29,'air')
    xiuqing_sides(b,x,z)
    xiuqing_gate_frame(b,x,z)


def xiuqing_sides(b,x,z):
    """阶行平行岸面。图上只可数横带和折向，升降次序依两岸衔接取。"""
    trim='polished_diorite'
    def tread(i,lo,hi,h,face):
        if h>69:
            b.fill(x+i,69,z+lo,x+i,h-1,z+hi,STONE)
        b.fill(x+i,h,z+lo,x+i,h,z+hi,'polished_andesite_stairs[facing='+face+']')
    # 北一跑，西端接上台，东端下地。石沿的高处只从西口转弯。
    b.fill(x-6,69,z-21,x-4,76,z-19,STONE)
    b.fill(x-5,76,z-21,x-4,76,z-19,trim)
    for i in range(-3,5):
        h=73-i
        tread(i,-21,-19,h,'west')
        b.set(x+i,77,z-18,'stone_brick_wall')
        b.set(x+i,h,z-21,STONE)
        b.set(x+i,h+1,z-21,'stone_brick_stairs[facing=west]')
    b.fill(x-6,77,z-21,x-6,77,z-18,STONE)
    b.fill(x-5,77,z-21,x-4,77,z-21,STONE)
    b.fill(x+5,77,z-18,x+6,77,z-18,STONE)
    b.fill(x+5,68,z-21,x+6,68,z-19,trim)
    b.fill(x+5,69,z-21,x+6,72,z-19,'air')
    # 南二跑，一列下到西侧半台，从第二列折回东岸。底下仍留旧门洞。
    b.fill(x+3,69,z+19,x+6,76,z+21,STONE)
    b.fill(x+3,76,z+19,x+5,76,z+21,trim)
    b.fill(x-6,77,z+18,x+2,77,z+18,'stone_brick_wall')
    b.fill(x+6,77,z+18,x+6,77,z+21,STONE)
    b.fill(x+3,77,z+21,x+5,77,z+21,STONE)
    b.fill(x-6,69,z+19,x-2,72,z+21,STONE)
    for side in (-1,1):
        b.fill(x+side*3,64,z+22,x+side*4,67,z+25,STONE)
    b.fill(x-4,68,z+22,x+4,68,z+25,PAVE)
    b.fill(x-4,69,z+22,x-2,72,z+25,STONE)
    b.fill(x-4,72,z+19,x-2,72,z+25,trim)
    b.fill(x-4,73,z+19,x-4,73,z+25,'stone_brick_wall')
    b.fill(x-3,73,z+25,x-2,73,z+25,STONE)
    for i in range(-1,3):
        tread(i,19,21,74+i,'east')
        tread(i,22,25,71-i,'west')
        b.set(x+i,74+i,z+21,STONE)
        b.set(x+i,71-i,z+25,STONE)
        b.set(x+i,75+i,z+21,'stone_brick_stairs[facing=east]')
        b.set(x+i,72-i,z+25,'stone_brick_stairs[facing=west]')
    b.fill(x+3,69,z+22,x+4,72,z+25,'air')
    b.fill(x+3,68,z+22,x+4,68,z+25,trim)


def xiuqing_gate_frame(b,x,z):
    """样式房 T0063 方格。先定内外柱脚和四边檐下，再在其上拟作单层小顶。"""
    wood='stripped_spruce_log'
    rim='blue_terracotta'
    for s in (-1,1):
        for i in (-5,-3,3,5):
            for u,v in ((x+i,z+5*s),(x+5*s,z+i),(x+3*s,z+i)):
                b.set(u,77,v,'polished_diorite')
                b.fill(u,78,v,u,81,v,wood)
        for off in (3,5):
            b.fill(x+off*s,82,z-5,x+off*s,82,z+5,'dark_oak_log[axis=z]')
            b.fill(x-5,82,z+off*s,x+5,82,z+off*s,'dark_oak_log[axis=x]')
        b.fill(x+6*s,82,z-6,x+6*s,82,z+6,rim)
        b.fill(x-6,82,z+6*s,x+6,82,z+6*s,rim)
        b.set(x+s*3,81,z,LAMP)
        # 内外两圈之间的四面过廊及对景开间留空。坐沿退在里柱间，不影响横过。
        for k in (-2,2):
            b.set(x+3*s,77,z+k,'spruce_stairs[facing='+('east' if s>0 else 'west')+']')
            b.set(x+k,81,z+5*s,'dark_oak_stairs[half=top,facing='+('east' if k>0 else 'west')+']')
    b.fill(x-6,83,z-6,x+6,83,z+6,'spruce_planks')
    for i in range(-7,8):
        for j in range(-7,8):
            r=max(abs(i),abs(j))
            diag=abs(i)==abs(j)
            grade=(9,8,6,4,2,1,0,0)[r]+int(diag)+max(0,abs(i)+abs(j)-11)//2
            h=84+grade//2
            if r==7:b.set(x+i,83,z+j,BEAM)
            if h>84:b.set(x+i,h-1,z+j,'deepslate_tiles')
            b.set(x+i,h,z+j,('polished_andesite' if grade%2 else 'polished_andesite_slab') if diag else
                  ('deepslate_tiles' if grade%2 else 'deepslate_tile_slab'))
    b.set(x,89,z,'polished_andesite')
    b.set(x,90,z,'polished_andesite_slab')


def qingyun_stone(b,x,z):
    """时赏斋当门湖石。清华 T0063 取院内比例，移存照只定峰隙与收腰，不题字。"""
    # 座宽约石身的五分之四。下枋近角倒棱，上枋薄出，中心留足承托。
    for j,r in ((-2,2),(-1,3),(0,3),(1,3),(2,2)):
        for i in range(-r,r+1):
            outer=abs(i)==r or abs(j)==2
            b.set(x+i,69,z+j,'polished_andesite' if outer else STONE)
            b.set(x+i,70,z+j,'polished_andesite_slab[type=top]' if outer else 'andesite')
    for s in (-1,1):
        side='north' if s>0 else 'south'
        for i in (-2,2):
            b.set(x+i,69,z+2*s,'polished_andesite_stairs[facing='+side+']')
        for j in (-1,1):
            b.set(x+3*s,69,z+j,'polished_andesite_stairs[facing='+('west' if s>0 else 'east')+']')
        for i in (-1,0,1):
            b.set(x+i,70,z+2*s,'polished_andesite_stairs[half=top,facing='+side+']')
        b.set(x+3*s,70,z,'polished_andesite_stairs[half=top,facing='+('west' if s>0 else 'east')+']')
    # 由南廊向北看，右峰高，左峰收向右峰下方。照片见暗处不一概穿透。
    # 中片的两孔以空格贯穿，外片退进形成盲窝。横向两梢仅从束腰上短挑。
    body=('.....-...', '..-#.##-.', '.#.#-###.', '.#######.', '.##-#.##-', '-#######-')
    south=('.........','.....#-..','...-..-..','.#.###.#.','.-..#..#.','..-##.#..')
    north=('.........','......-..','...#.##..','..##.##..','.#.##..-.','..##.##..')
    for j,rows in ((0,body),(-1,north),(1,south)):
        for k,row in enumerate(rows):
            for i,m in enumerate(row,-4):
                if m=='.':continue
                stone=('stone','andesite','tuff','andesite','stone')[(i*i+2*k+j)%5]
                if m=='-':stone='andesite_slab'
                b.set(x+i,76-k,z+j,stone)
    # 主峰下阴窝与西峰小孔在不同高度，留下斜挑的岩唇和孔缘。
    for u,y,j,face,half in ((-1,75,0,'west','bottom'),(1,75,0,'east','top'),
                           (2,73,1,'east','top'),(-3,72,0,'east','bottom'),
                           (1,71,0,'west','bottom'),(-1,72,0,'east','top'),
                           (3,73,0,'west','bottom'),(-3,73,1,'east','bottom'),
                           (-4,71,0,'east','bottom'),(4,71,0,'west','bottom'),
                           (3,72,1,'west','bottom'),(-1,74,1,'west','bottom')):
        b.set(x+u,y,z+j,'andesite_stairs[facing='+face+',half='+half+']')


def cave_garden(b):
    # 东南别有洞天。西水关设在堆山阙口，垛墙下砌通舟水洞。
    bridge_shore(b)
    tree(b,833,736,15,'willow')
    tree(b,845,735,17,'pine')
    for p in ((824,752,20,10,9),(832,749,22,12,11),(842,745,22,11,15),
              (851,739,16,15,13),(860,740,27,12,9),(869,742,15,12,10)):
        bank(b,*p)
    hill_pavilion(b)
    xiuqing_stone_pass_131(b)
    xiuqing_watergate(b,*P(825,769.5))
    # 时赏斋三间柱列收在周廊内。图76的侧廊接斋前廊两端。
    x,z=P(839,753)
    # 保留原有屋地和院外缓坡的界线，收小檐口不把外山挤回斋旁。
    b.land(x-14,z-9,x+14,z-3)
    b.land(x-15,z-2,x+15,z+26)
    b.land(x-17,z,x+17,z+24)
    roll(b,x,z,71,10,7,3,[],surround=(8,5),tall=7)
    tablet(b,x,76,z+7,'時賞齋')
    reading_desk(b,x-6,71,z+2)
    b.set(3093,71,1862,BEAM)
    b.set(3093,72,1862,'potted_bamboo')
    b.fill(3092,71,1862,3092,72,1862,'mangrove_planks')
    b.fill(x+5,71,z-3,x+7,71,z+2,'spruce_slab[type=top]')
    b.fill(x+5,72,z-3,x+7,72,z+2,'light_gray_carpet')
    for j in (-9,9):
        step='stone_brick_stairs[facing='+('north' if j>0 else 'south')+']'
        b.fill(x-2,69,z+j,x+2,69,z+j,step)
        b.fill(x-2,70,z+(8 if j>0 else -8),x+2,70,z+(8 if j>0 else -8),step)
    b.fill(x-11,68,z+8,x+11,68,z+21,PAVE)
    # 以两廊心为界，院石在由北往南约四分之三的位置。
    qingyun_stone(b,x,z+19)
    # 方亭与庭廊之间只搭三格宽的短路，水岸一侧保留步道。
    b.land(x-5,z+26,x+5,z+36)
    shishang_court(b)
    west_creek_return_130(b)
    b.fill(x-1,69,z+24,x+1,69,z+26,EDGE)
    b.fill(x-1,70,z+24,x+1,73,z+27,'air')
    b.fill(x-11,70,z+24,x-8,72,z+24,'air')
    b.land(3119,1862,3137,1874)
    shuimu(b)
    shuimu_back_walk(b)
    nacui_lodge(b)
    xiuqing_main(b)
    xiuqing_inner_court(b)
    xiuqing_spur_131(b)
    xiuqing_turns(b)
    passage(b,[(857,756),(851,756),(850,757.5)],1,68,PAVE,True)
    passage(b,[(871.25,752),(873,752),(874,748),(875,744)],1)
    passage(b,[(887,744),(890,750),(890,757)],1)
    xiuqing_steps(b)
    xiuqing_returns169(b)
    xiuqing_east(b)
    xiuqing_ravine(b)
    east_creek_house(b)
    tree(b,890,768,18,'pine')
    east_rock_walk(b)
    east_creek_corner_136(b)
    east_creek_elbows_150(b)
    east_creek_south_bank_153(b)
    east_creek_rafters_163(b)
    east_creek_joint_171(b)
    # 河上桥折线北上。南岸岩水澄华前出三间抱厦，西侧石舫。
    crooked_landing(b)
    x,z=P(860,773)
    pier(b,x,z,18,9,68,foot=63)
    villa(b,860,773,33,13,'n','juan',5,'garden',base=2,height=8)
    river_wings(b,x,z)
    yanshui(b,x,z)
    yanshui_forebank(b,x,z)
    villa(b,870,769.5,15,9,'n','xie',3,'study',floors=2)
    villa(b,877,774,23,11,'n','juan',3,'garden')
    passage(b,[(843,772),(848.5,772),(849,775),(854,776),(864,776),
               (872,776),(877,777)],1,68,PAVE,True)
    tree(b,847,773.5,12,'willow')
    tree(b,832,773.5,14,'elm')  # 避开西屋的北檐。
    b.set(3072,68,1944,'grass_block')
    stone_boat(b)
    # 舫西短屋三间，晚图仍有短廊。原图拟合位置压着现在的水线，随岸内收。
    huafang_west_room(b)
    huafang_west_link(b)
    # 与河床相邻的散石在 dryfeet65 中待坡脚凝定后再安放。
    passage(b,[(841.5,774),(842,773),(843,772)],1,68,PAVE)
    creek_stone_walk(b)
    yanshui_rear(b)
    yanshui_south_houses_128(b)
    rear_court_157(b)
    yanshui_arc_and_turn_164(b)


def stone_boat(b):
    """活画舫。清档确证石座、内舱五间和前抱厦一间。东端短楼取研究复原图。"""
    x,z=P(839,768.75)
    # 图75、152册149页的层叠石帮，座底、水线与既有西端落脚处不动。
    for i in range(-23,20):
        w=min(8,round(2.8*(24+i)**.5),27-i)
        for j in range(-w,w+1):
            b.fill(x+i,61,z+j,x+i,66,z+j,STONE)
            b.set(x+i,67,z+j,PAVE)
            b.set(x+i,68,z+j,'polished_diorite')
            if abs(j)==w:
                # 图75及遗存侧照，石帮中段平缓，临桥一头逐层上昂。
                b.set(x+i,66,z+j,'andesite' if (i+2)%5==0 else STONE)
                b.set(x+i,67,z+j,'stone_bricks' if i%5 else 'andesite')
                if i<12 or j<0:
                    b.set(x+i,69,z+j,'polished_diorite_slab' if i<14 else 'polished_diorite')
                    if i>=17:b.set(x+i,70,z+j,'polished_diorite_slab')
    # 图75的露台面为短石错缝，长压沿仍是原来的一整圈。两舷各留一条走道。
    # 船屋下方不改石座；只在明露处做石色分缝。厚度和各块长度无从逐件对应。
    for j in range(-6,7):
        l=round((abs(j)/2.8)**2)-22
        for i in range(l,-12):
            if i>=-16 and abs(j)>=4:continue
            if (i+(j//2)%2)%4<2:b.set(x+i,68,z+j,'smooth_stone')
            if i==-17:b.set(x+i,68,z+j,'polished_andesite')
    for s in (-1,1):
        for i in range(-15,13):
            if s>0 and (i<=-12 or i>=12):continue
            if i%5 in (0,1,2):b.set(x+i,68,z+7*s,'smooth_stone')
    b.water(x-22,z-12,x+13,z-9)
    # 图76西面圆端与两点。东端石座中部稍翘，门前留窄口，北舷留行走边。
    for j in range(-8,9):
        r=min(-12,round((abs(j)/2.8)**2)-24)
        b.set(x+r+1,69,z+j,'polished_diorite_slab')
        if abs(j)>2:
            b.set(x+19,69,z+j,'polished_diorite')
            b.set(x+19,70,z+j,'polished_diorite_slab')
        else:
            b.set(x+19,69,z+j,'stone_brick_stairs[facing=east]')
    # 图76圆端两点，图75可见一处缩颈的短石，取两处同形。用途未定。
    # T0063 两点中心距约为此处石座横宽的 0.55。当地十二格，对称取六格。
    for j in (-3,3):
        b.set(x-20,69,z+j,'diorite_wall')
        b.set(x-20,70,z+j,'polished_diorite_slab')
    # 《样》一56页注二。图76中段五间，西侧另留一跨开敞的端廊。
    roll(b,x+1,z,70,12,5,5,[],axes=(-12,-7,-2,2,7,12),tall=6,through=False)
    for k in (-1,1):
        for lo,hi in zip((-11,-6,-1,3,8),(-6,-1,3,8,13)):
            shutter_bay(b,x+lo,70,z+5*k,1,0,hi-lo,4)
            if k<0 and hi-lo==5:
                # 诗称“流水窗前过”。北侧四槛窗降至坐沿高度，中间两扇向柱边收。
                for i in (lo+1,hi-1):
                    b.fill(x+i,71,z-5,x+i,73,z-5,'stripped_spruce_log')
                b.fill(x+lo+2,71,z-5,x+hi-2,73,z-5,GLASS)
                b.fill(x+lo+1,70,z-5,x+hi-1,70,z-5,'spruce_planks')
        b.fill(x-1,70,z+5*k,x+3,73,z+5*k,'spruce_planks')
        b.fill(x,70,z+5*k,x+2,73,z+5*k,'air')
        for i in (-11,-6,-1,3,8,13):
            b.fill(x+i,70,z+5*k,x+i,74,z+5*k,'stripped_spruce_log')
        # 西端敞跨前后檐与五间长舱对齐。
        b.fill(x-16,70,z+5*k,x-16,74,z+5*k,'stripped_spruce_log')
        b.fill(x-16,74,z+5*k,x-11,74,z+5*k,'dark_oak_log[axis=x]')
    b.fill(x-16,74,z-5,x-16,74,z+5,'dark_oak_log[axis=z]')
    for i in range(-17,-11):
        for j in range(-6,7):
            k=6-abs(j)
            y=75+k//2
            b.fill(x+i,75,z+j,x+i,y,z+j,'deepslate_tiles')
            if k%2==0:b.set(x+i,y,z+j,'deepslate_tile_slab')
    for i in (-11,13):
        b.fill(x+i,70,z-1,x+i,73,z+1,'air')
        b.fill(x+i,74,z-1,x+i,74,z+1,BEAM)
    # 东端下舱和朝南靠岸的一间抱厦。短屋与岸路相接，北侧仍沿舷可走。
    b.fill(x+12,68,z+8,x+18,68,z+13,EDGE)
    b.fill(x+13,69,z-5,x+18,69,z+5,'spruce_planks')
    # 南出一间与所接下舱末间等宽，东柱不再向西缩进。
    b.fill(x+13,69,z+5,x+18,69,z+11,PAVE)
    for side in (-1,1):
        shutter_bay(b,x+13,70,z+side*5,1,0,5,5,door=side>0)
        b.fill(x+18,70,z+side*5,x+18,75,z+side*5,'stripped_spruce_log')
        b.fill(x+18,70,z+side*2,x+18,75,z+side*2,BEAM)
        b.fill(x+18,70,z+side*3,x+18,71,z+side*4,'spruce_planks')
        b.fill(x+18,72,z+side*3,x+18,74,z+side*4,'dark_oak_fence')
    b.fill(x+18,75,z-5,x+18,75,z+5,BEAM)
    for i in (13,18):
        b.fill(x+i,70,z+11,x+i,74,z+11,'stripped_spruce_log')
        b.fill(x+i,70,z+7,x+i,70,z+10,'spruce_fence')
    for i in range(12,20):
        h=min(i-12,19-i)
        b.fill(x+i,75,z+5,x+i,75+h//2,z+12,'deepslate_tiles')
        if h%2==0:
            b.fill(x+i,75+h//2,z+5,x+i,75+h//2,z+12,'deepslate_tile_slab')
    # 图78、79将起楼端放在曲桥一侧。木窗上层三组，腰檐下用浅色带枋。
    b.fill(x+7,76,z-6,x+18,81,z+5,'air')
    b.fill(x+7,75,z-5,x+18,75,z+5,BEAM)
    b.fill(x+7,76,z-6,x+18,76,z+5,'stripped_birch_log[axis=z]')
    roll(b,x+13,z,78,5,4,3,[],transverse=True,tall=6,through=False)
    for i in (9,17):
        for j in range(-5,6):
            if j in (-5,-2,2,5):
                b.fill(x+i,78,z+j,x+i,82,z+j,'stripped_spruce_log')
            else:
                b.set(x+i,78,z+j,'spruce_planks')
                b.fill(x+i,79,z+j,x+i,81,z+j,GLASS if j%2 else 'dark_oak_fence')
                b.set(x+i,82,z+j,BEAM)
    # 东端梯口隐藏在墙内，内舱、登楼和南向抱厦分三条线路。
    for i in range(8):
        for j in (2,3):
            b.set(x+3+i,69+i,z+j,'spruce_planks')
            b.fill(x+3+i,71+i,z+j,x+3+i,73+i,z+j,'air')
            b.set(x+3+i,70+i,z+j,'spruce_stairs[facing=east]')
    b.fill(x+9,78,z+2,x+9,79,z+3,'air')
    for j in (1,4):
        b.fill(x+9,78,z+j,x+10,78,z+j,'spruce_fence')
    b.fill(x+11,78,z-4,x+15,78,z-4,'spruce_slab[type=top]')
    # 北山墙保留匾后实木，窗底与坐沿齐。依图79东向格扇在中间留看桥的开口。
    for i in range(10,17):
        b.set(x+i,78,z-5,'spruce_planks')
        b.fill(x+i,79,z-5,x+i,81,z-5,GLASS if i not in (10,13,16) else 'stripped_spruce_log')
        b.set(x+i,82,z-5,BEAM)
    b.fill(x+17,79,z-1,x+17,81,z+1,'air')
    b.fill(x+17,78,z-1,x+17,78,z+1,'spruce_fence')
    b.fill(x+12,78,z+4,x+15,78,z+4,'dark_oak_slab[type=top]')
    b.set(x+14,78,z+3,'spruce_stairs[facing=north]')
    b.set(x+15,79,z+4,'birch_pressure_plate')
    # 第570册98页，大小桌椅与《八仙图》。只表现装裱，门启处留出挂幅余地。
    b.fill(x-10,71,z+4,x-2,75,z+4,BEAM)
    b.fill(x-9,72,z+4,x-3,74,z+4,'smooth_sandstone')
    b.fill(x-8,72,z+4,x-4,74,z+4,'birch_planks')
    b.fill(x-8,70,z,x-4,70,z,'dark_oak_slab[type=top]')
    for i in (-8,-4):
        b.set(x+i,70,z,BEAM)
        b.set(x+i,70,z+2,'spruce_stairs[facing=south]')
    b.set(x-7,71,z,'flower_pot')
    b.set(x-5,71,z,'birch_pressure_plate')
    # 大案对坐，两边留入舱的走道。小几仍在北面槛窗旁。
    for i in (-8,-4):
        b.set(x+i,70,z-2,'spruce_stairs[facing=north]')
    b.set(x+6,70,z-3,'dark_oak_planks')
    b.set(x+7,70,z-3,'spruce_stairs[facing=east]')
    # 图79东头格扇与挑出的浅色腰檐。中洞前后留行路，
    # 两旁攒框向内收，楼上坐看桥的一跨仍开敞。
    for s in (-1,1):
        for j in (3,4):
            b.fill(x+18,71,z+s*j,x+18,73,z+s*j,GLASS if j==3 else 'spruce_fence')
            b.set(x+18,74,z+s*j,'spruce_trapdoor[half=top]')
            b.fill(x+17,79,z+s*j,x+17,81,z+s*j,GLASS if j==3 else 'spruce_fence')
            b.set(x+17,82,z+s*j,'spruce_trapdoor[half=top]')
        for j in (2,5):
            b.set(x+19,75,z+s*j,'dark_oak_log[axis=x]')
            b.set(x+18,82,z+s*j,'dark_oak_stairs[half=top,facing=west]')
        b.fill(x+18,83,z+s*2,x+18,83,z+s*5,'dark_oak_log[axis=z]')
        if s<0:b.fill(x+13,76,z-6,x+18,76,z-6,'stripped_birch_log[axis=x]')
    b.fill(x+19,76,z-6,x+19,76,z+6,'stripped_birch_log[axis=z]')
    b.fill(x+19,77,z-6,x+19,77,z+6,'deepslate_tile_slab')
    b.fill(x+18,83,z-1,x+18,83,z+1,BEAM)
    # 楼下对水明间与西端敞廊见木枋。灯头藏在两道横枋下，
    # 保留北侧长窗和西舷至方亭的斜向视线。
    for a in (-6,3):
        b.fill(x+a,75,z-5,x+a,75,z+5,'dark_oak_log[axis=z]')
        b.set(x+a,74,z-1,LAMP)
    b.fill(x-16,74,z,x-11,74,z,'dark_oak_log[axis=x]')
    for s in (-1,1):
        b.fill(x-11,70,z+s*2,x-11,74,z+s*2,'stripped_spruce_log')
        b.set(x-11,73,z+s,'spruce_trapdoor[half=top]')
    # 《八仙图》无原件可比，留素绢心、暗绫边和装轴。
    b.fill(x-10,71,z+4,x-2,71,z+4,'dark_oak_log[axis=x]')
    b.fill(x-10,75,z+4,x-2,75,z+4,'dark_oak_log[axis=x]')
    for a in (-9,-3):
        b.fill(x+a,72,z+4,x+a,74,z+4,'cyan_terracotta')
    b.fill(x-8,72,z+4,x-4,74,z+4,'smooth_sandstone')
    for a in (-10,-2):
        b.fill(x+a,70,z+4,x+a,74,z+4,'stripped_spruce_log')
    # 对看图75、图93与遗址侧照。水线上石帮略收，压沿用浅色石，
    # 中段齐，末段起。只在原帮内切出压沿下的退缝，不向水里加桩。
    for i in range(-23,20):
        w=min(8,round(2.8*(24+i)**.5),27-i)
        for s in (-1,1):
            u,v=x+i,z+s*w
            if s>0 and (i>=12 or -16<=i<=-12):continue
            face='north' if s>0 else 'south'
            b.set(u,66,v,STONE if (i+1)%4 else 'andesite')
            b.set(u,67,v,'polished_andesite_stairs[facing='+face+',half=top]')
            b.set(u,68,v,'polished_diorite' if i%5 else EDGE)
            if i<14:b.set(u,69,v,'polished_diorite_slab')
    # 舫东端照图79将白色腰檐下的梁挑出，两侧设折叠扇，明间留一处临水开口。
    for s in (-1,1):
        for j in (1,2,3,4,5):
            v=z+s*j
            b.set(x+19,67,v,'polished_andesite_stairs[facing=west,half=top]')
            if j==1:
                b.fill(x+18,70,v,x+18,71,v,'spruce_planks')
                b.fill(x+18,72,v,x+18,73,v,'spruce_fence')
                b.set(x+18,74,v,'spruce_slab[type=top]')
                b.set(x+17,79,v,'spruce_fence')
                b.fill(x+17,80,v,x+17,81,v,GLASS)
            if j in (2,5):
                b.set(x+19,74,v,'dark_oak_stairs[half=top,facing=west]')
                b.set(x+18,81,v,'spruce_slab[type=top]')
        # 敞跨南口对接折廊，三格通行。北边沿外柱布短坐槛，窗前留空。
        for i in (-16,-11):
            b.set(x+i,69,z+s*5,'polished_diorite')
            b.set(x+i,73,z+s*4,'dark_oak_stairs[half=top,facing='+('south' if s>0 else 'north')+']')
        for i,d in ((-15,'west'),(-12,'east')):
            b.set(x+i,73,z+s*5,'spruce_stairs[half=top,facing='+d+']')
        b.fill(x-14,73,z+s*5,x-13,73,z+s*5,'spruce_slab[type=top]')
        b.fill(x-15,74,z+s,x-12,74,z+s,'spruce_slab[type=top]')
    b.fill(x-15,69,z-5,x-12,69,z-5,'spruce_slab')
    # 廊头原先只在平面上相邻。两列承木从船屋檐下接到廊首柱，
    # 下枋至上枋抬两格，短托承高檐。接法为推拟，石座以外不加柱。
    for i in (-16,-12):
        b.fill(x+i,74,z+6,x+i,74,z+8,'dark_oak_log[axis=z]')
        b.set(x+i,75,z+7,'spruce_stairs[half=top,facing=south]')
        b.set(x+i,76,z+7,'dark_oak_log[axis=z]')
        b.set(x+i,73,z+7,'dark_oak_stairs[half=top,facing=south]')
    b.fill(x-15,76,z+6,x-13,76,z+6,'stripped_spruce_log[axis=x]')
    b.fill(x-15,77,z+6,x-13,77,z+6,'deepslate_tile_slab')
    b.set(x-14,73,z,LAMP)
    # 《乾隆御品圆明园》111页有窗前流水之咏。四组北窗做内高外低的窗槛，
    # 让临窗人眼能越过北舷石帮望见水面。门槛与船体均不改，斜口为推拟。
    for i in (-11,-6,3,8):
        a=x+i
        b.fill(a+1,70,z-5,a+4,70,z-5,'stripped_spruce_log[axis=x]')
        b.fill(a+2,70,z-5,a+3,70,z-5,'spruce_stairs[facing=south]')
        b.fill(a+2,71,z-5,a+3,73,z-5,'air')
        b.fill(a+2,74,z-6,a+3,74,z-5,'spruce_trapdoor[half=top]')
        for u in (a+1,a+4):
            b.fill(u,71,z-5,u,73,z-5,'spruce_fence')
            b.set(u,74,z-6,'spruce_slab[type=top]')
        b.fill(a+1,74,z-7,a+4,74,z-7,'dark_oak_trapdoor[half=top]')
    b.fill(x,69,z-6,x+2,69,z-6,'andesite_stairs[facing=south]')
    # 一间抱厦外的台明原来有整格高差。临溪石路顺接，两旁石带止在干岸。
    b.fill(x+14,69,z+12,x+17,69,z+12,'stone_brick_stairs[facing=north]')
    for i in (13,18):
        b.set(x+i,69,z+12,'polished_andesite_slab')
        b.set(x+i,70,z+11,'polished_diorite')
        b.fill(x+i,73,z+6,x+i,73,z+11,'spruce_slab[type=top]')
        b.set(x+i,73,z+10,'dark_oak_stairs[half=top,facing=south]')
        b.fill(x+i,74,z+5,x+i,74,z+11,'dark_oak_log[axis=z]')
        b.set(x+i,73,z+6,'dark_oak_stairs[half=top,facing=north]')
    for j in (8,11):
        b.fill(x+13,74,z+j,x+18,74,z+j,'dark_oak_log[axis=x]')
        for i,d in ((14,'west'),(17,'east')):
            b.set(x+i,73,z+j,'spruce_stairs[half=top,facing='+d+']')
    # 檐下收两侧雀替，额下收一对薄板。净口、踏宽与柱间相合。
    b.fill(x+15,73,z+11,x+16,73,z+11,'spruce_slab[type=top]')
    for i in (13,18):
        b.set(x+i,74,z+12,'stripped_spruce_log[axis=z]')
    b.set(x+15,73,z+8,LAMP)
    # 北窗下置一张几与坐具。大桌和椅各有文字依据，位置与纹样推拟。
    b.set(x+6,70,z-3,'dark_oak_slab[type=top]')
    b.set(x+6,70,z-4,BEAM)
    b.set(x+6,71,z-3,'birch_pressure_plate')
    b.set(x+5,70,z-3,'spruce_stairs[facing=west]')
    for i in (-8,-4):
        for s in (-1,1):
            b.set(x+i,70,z+s*2,'dark_oak_stairs[facing='+('north' if s<0 else 'south')+']')
        b.set(x+i,71,z+4,'stripped_spruce_log[axis=x]')
    # 短楼北窗原来一片悬板。两头木座承床面，留一端靠背和一块青垫。
    # 只作倚窗休憩的陈设意向。保留东向外望与南面登楼口。
    for i in (11,15):
        b.fill(x+i,78,z-4,x+i,78,z-3,'dark_oak_planks')
        b.set(x+i,79,z-4,'dark_oak_slab')
    b.fill(x+12,78,z-3,x+14,78,z-3,'spruce_slab[type=top]')
    b.fill(x+12,79,z-4,x+14,79,z-3,'cyan_carpet')
    b.set(x+11,79,z-3,'dark_oak_slab')
    b.fill(x+11,82,z-5,x+11,82,z+5,'dark_oak_log[axis=z]')
    b.fill(x+15,82,z-5,x+15,82,z+5,'dark_oak_log[axis=z]')
    for i in (11,15):
        b.set(x+i,81,z+4,'spruce_stairs[half=top,facing=south]')
        b.set(x+i,81,z-4,'spruce_stairs[half=top,facing=north]')
    b.fill(x+11,82,z+2,x+15,82,z+2,'stripped_dark_oak_log[axis=x]')
    b.set(x+14,81,z+2,LAMP)
    # 木梯外侧依次抬升的短撑。梯端双栏保留整条明间过道。
    for i in range(1,7):
        b.set(x+3+i,69+i,z+2,'stripped_spruce_log[axis=x]')
        b.set(x+3+i,69+i,z+3,'stripped_spruce_log[axis=x]')
    for i in (5,8):
        b.fill(x+i,70,z+3,x+i,70+i-4,z+3,'stripped_spruce_log')
    # 清华 T0063 五间内舱，两端又各有一跨。明间补齐横架，开口
    # 只用上枋与短撑分隔。舱内无可核的满隔断。东侧留登楼梯眼。
    for i in (-6,-1,3,8):
        a=x+i
        b.fill(a,75,z-5,a,75,z+(1 if i==8 else 5),'dark_oak_log[axis=z]')
        for side in (-1,1):
            if side>0 and i in (-6,8):continue
            c=z+side*4
            b.set(a,74,c,'spruce_stairs[facing='+('north' if side<0 else 'south')+',half=top]')
        if i not in (-1,3):continue
        for side in (-1,1):
            c=z+side*4
            b.fill(a,70,c,a,71,c,'stripped_spruce_log')
            b.fill(a,72,c,a,73,c,'spruce_fence')
            b.set(a,74,c,'stripped_dark_oak_log[axis=z]')
    b.fill(x,74,z-5,x+2,74,z-5,'stripped_spruce_log[axis=x]')
    b.fill(x,74,z+5,x+2,74,z+5,'stripped_spruce_log[axis=x]')
    # 图79东面上层三组格心，各有横枨。只在两旁合扇，明间仍隔栏看桥。
    for k in (-1,1):
        for j in (3,4):
            b.set(x+17,80,z+j*k,'spruce_trapdoor[half=top,facing=east]')
            b.set(x+18,72,z+j*k,'spruce_trapdoor[half=top,facing=east]')
            b.set(x+17,78,z+j*k,'stripped_spruce_log[axis=z]')
        b.set(x+17,81,z+k,'dark_oak_stairs[half=top,facing='+('north' if k<0 else 'south')+']')
        b.set(x+17,82,z+k,'stripped_dark_oak_log[axis=z]')
    b.set(x+17,82,z,'stripped_dark_oak_log[axis=z]')
    tablet(b,x+13,82,z-5,'活畫舫','north')
    mark(b,'活画舫',x-16,69,z)


def oar_leaf(b,x,z,u,v):
    # 原桨叶在上下半砖间留缝。木芯接住上方的杆，薄端浸入下一层水面。
    b.branch(x,65,z,u,64,v,'dark_oak_planks')
    for i in range(min(x,u),max(x,u)+1):
        for j in range(min(z,v),max(z,v)+1):
            if b.get(i,64,j)=='dark_oak_planks':
                b.set(i,64,j,'dark_oak_slab[type=top]')


def boat_lights(b,x,z):
    """御舟门口两侧的跨舷踏板及灯柱。现有南舷登记脚点保留。"""
    for s in (-1,1):
        north='north' if s>0 else 'south'
        b.fill(x+21,69,z+6*s,x+21,75,z+6*s,'mangrove_planks')
        b.set(x+21,76,z+6*s,'cut_sandstone_slab')
        b.set(x+21,74,z+s*7,JADE)
        b.set(x+21,73,z+s*7,LAMP)
        # 三列均用半步。南舷原登船点可直上，也可按导览横移一格登船。
        b.fill(x+3,69,z+s*9,x+5,70,z+s*9,'air')
        b.fill(x+3,66,z+s*11,x+5,66,z+s*11,'dark_oak_slab[type=top]')
        # 反向斜托咬住船壳，最外一级悬在水面上，不补到湖底。
        b.fill(x+3,67,z+s*9,x+5,67,z+s*9,'dark_oak_planks')
        b.fill(x+3,66,z+s*10,x+5,66,z+s*10,'dark_oak_stairs[facing='+north+',half=top]')
        for i in (3,4,5):
            # 靠泊落点一列取浅色漆木，石英阶只借颜色及阶面。
            b.set(x+i,67,z+s*10,('quartz' if i==3 else 'spruce')+'_stairs[facing='+north+']')
            b.set(x+i,68,z+s*9,('quartz' if i==3 else 'birch')+'_stairs[facing='+north+']')
        for i in (2,6):
            b.set(x+i,69,z+s*9,'mangrove_planks')
            b.set(x+i,70,z+s*9,'cut_sandstone_slab')
            b.fill(x+i,66,z+s*10,x+i,68,z+s*10,'dark_oak_fence')
            b.set(x+i,66,z+s*11,'dark_oak_fence')
        # 舷门两侧的舱沿以短踏道接主甲板，走道无须借桨杆跨过。
        b.fill(x+1,69,z+3*s,x+3,69,z+3*s,'spruce_stairs[facing='+north+']')
        b.fill(x+10,69,z+6*s,x+14,69,z+6*s,'spruce_stairs[facing='+north+']')
        b.fill(x-12,69,z+6*s,x-7,69,z+6*s,'spruce_stairs[facing='+north+']')


def barge_canopy152(b,x,z):
    """福海六月景可辨深舷、前低舱。原有三段借故宫宝座船立样收成勾连搭，不据此定船名。"""
    # 588/155–156 船舱立样，三卷相接，朱边随坡转低。中卷稍起，比例按原舱宽收折。
    for i in range(3,22):
        a=x+i
        offset=(i-3)%6-3
        step=abs(offset)
        face='east' if offset<0 else 'west'
        if i in (4,9,15,20):
            b.fill(a,74,z-4,a,74,z+4,'dark_oak_log[axis=z]')
        if step==3:
            # 两道低缝下仍有通梁，檐口保留原灯柱和两侧踏板上空。
            b.fill(a,75,z-4,a,75,z+4,'dark_oak_slab')
        elif step==2:
            b.fill(a,75,z-4,a,75,z+4,'sandstone_stairs[facing='+face+']')
        else:
            b.fill(a,75,z-4,a,75,z+4,'cut_sandstone')
        mid=11<=i<=13
        if not step or mid:
            cap=('sandstone_stairs[facing='+face+']' if step else
                 'cut_sandstone' if mid else 'cut_sandstone_slab')
            b.fill(a,76,z-4,a,76,z+4,cap)
        for side in (-1,1):
            b.set(a,74,z+6*side,'cut_sandstone' if step==3 else 'warped_slab[type=top]')
            for j,wood in ((5,'warped'),(6,'mangrove')):
                c=z+side*j
                edge=(wood+'_slab' if step==3 else wood+'_stairs[facing='+face+']' if step==2
                      else 'birch_planks' if j==6 and not step else wood+'_planks')
                b.set(a,75,c,edge)
                if not step or mid:
                    b.set(a,76,c,wood+('_stairs[facing='+face+']' if step else
                                       '_planks' if mid else '_slab'))


def barge_front(b,x,z):
    """低前舱。大窗下有花栏，首尾敞门，临舷各开中段。"""
    # 船样仅作构造参照。以木槛接前后露板，正中不再立独脚小案。
    b.fill(x+1,69,z-2,x+3,69,z+2,'spruce_planks')
    b.fill(x+4,69,z-5,x+20,69,z+5,'dark_oak_planks')
    b.fill(x+5,69,z-4,x+19,69,z+4,'spruce_planks')
    b.fill(x+21,69,z-2,x+21,69,z+2,'spruce_stairs[facing=west]')
    for i in range(4,21):
        for s in (-1,1):
            c=z+5*s
            b.set(x+i,74,c,'dark_oak_log[axis=x]')
            if i in (4,9,15,20):
                b.fill(x+i,70,c,x+i,73,c,RED)
                b.set(x+i,74,c,'stripped_warped_stem')
            elif not 10<=i<=14:
                b.set(x+i,70,c,FENCE)
                b.fill(x+i,71,c,x+i,72,c,GLASS)
                b.set(x+i,73,c,'dark_oak_fence')
            elif i in (10,14):
                b.set(x+i,70,c,'chiseled_sandstone')
                b.fill(x+i,71,c,x+i,73,c,FENCE)
                b.fill(x+i,70,c-s,x+i,71,c-s,'mangrove_planks')
                b.fill(x+i,72,c-s,x+i,73,c-s,FENCE)
            else:
                b.set(x+i,73,c,'mangrove_trapdoor[half=top]')
    for i in (4,20):
        a=x+i
        b.fill(a,74,z-5,a,74,z+5,'dark_oak_log[axis=z]')
        for s in (-1,1):
            b.fill(a,70,z+s*2,a,73,z+s*2,RED)
            b.fill(a,70,z+s*3,a,70,z+s*4,'mangrove_planks')
            b.fill(a,71,z+s*3,a,72,z+s*4,GLASS)
            b.fill(a,73,z+s*3,a,73,z+s*4,FENCE)
    barge_canopy152(b,x,z)
    for i in (9,15):
        b.set(x+i,73,z,LAMP)
    for i in (7,17):
        # 书案、茶具、坐榻按游赏推定。桌脚落至木板，主通道在两排之间。
        a=x+i
        b.fill(a-1,70,z-4,a+1,70,z-4,BEAM)
        b.fill(a-1,70,z-3,a+1,70,z-3,'dark_oak_slab[type=top]')
        b.fill(a-1,71,z-3,a+1,71,z-3,'red_carpet')
        b.fill(a-1,71,z-4,a+1,71,z-4,'dark_oak_trapdoor[open=true,facing=south]')
        b.fill(a-1,70,z+3,a+1,70,z+3,'dark_oak_slab[type=top]')
        for u in (-1,1):
            b.set(a+u,70,z+3,'stripped_dark_oak_log')
        b.set(a,71,z+3,'light_weighted_pressure_plate')
        b.set(a-1,71,z+3,'potted_fern' if i==7 else 'flower_pot')
        b.set(a+1,71,z+3,'flower_pot' if i==7 else 'potted_bamboo')
        b.fill(a-1,70,z+2,a+1,70,z+2,'cyan_carpet')

def cabin_stair(b,x,z):
    """原东端三上、四折回。舱口加护栏，梯面内外不封死。"""
    for i in (-3,-2):
        b.fill(x+i,72,z-4,x+i,72,z-4,'spruce_planks')
        b.fill(x+i,70,z-4,x+i,71,z-4,'stripped_dark_oak_log')
    b.fill(x-3,76,z-3,x-3,76,z,'air')
    for j in range(3):
        b.set(x-2,70+j,z-1-j,'spruce_stairs[facing=north]')
        if j:
            b.set(x-2,69+j,z-1-j,'dark_oak_stairs[half=top,facing=south]')
    for j in range(4):
        b.set(x-3,73+j,z-3+j,'spruce_stairs[facing=south]')
        b.set(x-3,72+j,z-3+j,'dark_oak_stairs[half=top,facing=north]')
    for i in (-4,-2):
        b.fill(x+i,77,z-3,x+i,77,z,FENCE)
        b.set(x+i,77,z,'mangrove_planks')
        b.set(x+i,78,z,'dark_oak_slab')


def barge_room(b,x,z):
    """下舱与舵台。舷梯上左右可绕舱，室内另设首尾贯通的门。"""
    b.fill(x-20,69,z-5,x,69,z+5,'dark_oak_planks')
    b.fill(x-19,69,z-4,x-1,69,z+4,'spruce_planks')
    b.fill(x-21,69,z-1,x-21,69,z+1,'spruce_stairs[facing=east]')
    for s in (-1,1):
        c=z+5*s
        b.fill(x-20,75,c,x,75,c,'dark_oak_log[axis=x]')
        for i in range(-20,1):
            a=x+i
            if i in (-20,-14,-6,0):
                b.fill(a,70,c,a,74,c,RED)
                b.set(a,75,c,'warped_planks')
                continue
            door=(-12<=i<=-8 if s>0 else -8<=i<=-7)
            if door:
                b.set(a,74,c,'mangrove_trapdoor[half=top]')
                continue
            b.set(a,70,c,'mangrove_planks')
            b.set(a,71,c,'dark_oak_log[axis=x]')
            b.fill(a,72,c,a,73,c,GLASS if i not in (-17,-3,-9,-13) else RED)
            b.set(a,74,c,FENCE)
        # 撑起上层廊板，沿舷可从桨枕内侧经过。
        for i in (-20,-14,-6,0):
            b.fill(x+i,69,z+s*5,x+i,69,z+s*6,'dark_oak_log[axis=z]')
            b.fill(x+i,70,z+s*6,x+i,74,z+s*6,RED)
            b.set(x+i,75,z+s*6,BEAM)
            b.set(x+i,75,z+s*7,JADE)
        for i in (-18,-4):
            b.set(x+i,75,z+s*6,LAMP)
    for i in (-20,0):
        a=x+i
        b.fill(a,75,z-5,a,75,z+5,'dark_oak_log[axis=z]')
        for s in (-1,1):
            b.fill(a,70,z+s*2,a,74,z+s*2,RED)
            b.fill(a,70,z+s*3,a,71,z+s*4,'mangrove_planks')
            b.fill(a,72,z+s*3,a,73,z+s*4,GLASS)
            b.fill(a,74,z+s*3,a,74,z+s*4,FENCE)
        b.fill(a,74,z-1,a,74,z+1,'dark_oak_log[axis=z]')
    # 座背与舱槛保留透光，北门口向东偏。座前正中留通道。
    b.fill(x-15,70,z-4,x-10,71,z-4,'dark_oak_planks')
    for i in (-15,-10):
        b.fill(x+i,70,z-4,x+i,73,z-4,'stripped_dark_oak_log')
    b.fill(x-15,74,z-4,x-10,74,z-4,'dark_oak_slab')
    b.fill(x-15,70,z-3,x-10,70,z-2,'dark_oak_slab[type=top]')
    for i in (-15,-10):
        b.fill(x+i,70,z-3,x+i,70,z-2,BEAM)
    b.fill(x-14,71,z-3,x-11,71,z-2,'red_carpet')
    for i in (-18,-3):
        b.fill(x+i-1,70,z+4,x+i+1,71,z+4,'dark_oak_planks')
        for u in (-1,1):
            b.set(x+i+u,71,z+4,'spruce_slab')
        b.set(x+i,72,z+4,'potted_azalea_bush' if i==-18 else 'lantern')
    for i in (-16,-5):
        b.fill(x+i,75,z-4,x+i,75,z+4,'dark_oak_log[axis=z]')
        b.set(x+i,74,z+1,LAMP)
    b.fill(x-14,70,z+2,x-7,70,z+3,'cyan_carpet')
    # 船尾露板缩窄，开舱盖与上舵台小梯错开。中舵与舷橹均保留。
    for s in (-1,1):
        b.fill(x-25,68,z+3*s,x-23,68,z+4*s,'spruce_trapdoor[half=top,facing='+('north' if s>0 else 'south')+']')
        b.fill(x-26,69,z+2*s,x-26,69,z+3*s,'spruce_stairs[facing=west]')
        b.fill(x-29,70,z+2*s,x-29,70,z+3*s,'spruce_stairs[facing=west]')
        b.fill(x+26,69,z+2*s,x+26,69,z+3*s,'spruce_stairs[facing=east]')
        b.fill(x+29,70,z+2*s,x+29,70,z+3*s,'spruce_stairs[facing=east]')
        b.set(x-30,71,z+s,'stripped_dark_oak_log')
    b.fill(x-30,72,z-1,x-30,72,z+1,'dark_oak_log[axis=z]')
    b.set(x-30,73,z,'cut_copper_slab')

def barge_upper(b,x,z):
    """上舱仍用导览旧称望楼。平缓舱盖代替陆上楼阁的深挑重脊。"""
    b.fill(x-21,76,z-7,x+1,76,z+7,'spruce_planks')
    b.fill(x-19,76,z-4,x-1,76,z+4,'dark_oak_planks')
    b.fill(x-18,76,z-3,x-2,76,z+3,'birch_planks')
    for s in (-1,1):
        c=z+s*4
        b.fill(x-19,80,c,x-1,80,c,'dark_oak_log[axis=x]')
        b.fill(x-21,76,z+s*7,x+1,76,z+s*7,'mangrove_planks')
        rail(b,x-21,z+s*7,x+1,z+s*7,77,spacing=5)
        for i in range(-19,0):
            a=x+i
            if i in (-19,-13,-7,-1):
                b.fill(a,77,c,a,80,c,RED)
                b.set(a,80,c,JADE)
            elif i<-13 or i>-7:
                b.set(a,77,c,FENCE)
                b.fill(a,78,c,a,79,c,GLASS if i not in (-16,-4) else 'stripped_dark_oak_log')
            elif i in (-12,-8):
                b.fill(a,77,c,a,79,c,'mangrove_planks')
                b.fill(a,77,c-s,a,79,c-s,FENCE)
        # 回廊略出两格，明间前后对开。
        for i in (-19,-13,-7,-1):
            b.set(x+i,80,z+s*5,'warped_stairs[half=top,facing='+('north' if s>0 else 'south')+']')
            b.set(x+i,80,z+s*6,'cut_sandstone_slab[type=top]')
    for i in (-21,1):
        rail(b,x+i,z-7,x+i,z+7,77)
    for i in (-19,-1):
        b.fill(x+i,77,z-3,x+i,77,z+3,'mangrove_planks')
        for j in range(-3,4):
            b.fill(x+i,78,z+j,x+i,79,z+j,RED if abs(j)==2 else GLASS)
        b.fill(x+i,80,z-4,x+i,80,z+4,'dark_oak_log[axis=z]')
    # 三段展开低盖，檐缘黄线，中央稍起。顶下横梁随柱列。
    for i in range(-21,2):
        a=x+i
        seam=i in (-19,-13,-7,-1)
        for j in range(-6,7):
            c=z+j
            n=abs(i+10)
            if seam and abs(j)<4:b.set(a,80,c,'dark_oak_log[axis=z]')
            if n==11 or abs(j)==6:
                b.set(a,81,c,'cut_sandstone_slab')
                continue
            if n==10 or abs(j)==5:
                b.set(a,81,c,JADE)
                continue
            b.set(a,81,c,'warped_planks')
            rise=abs(j)<3 and n<9
            b.set(a,82,c,JADE if rise else 'dark_prismarine_slab')
            if rise and seam:
                b.set(a,83,c,'warped_slab')
    for i in (-13,-7):
        b.set(x+i,79,z+2,LAMP)
    # 书格夹西窗，中留矮案，东侧设临窗短榻。舱内家具仅为使用场景。
    for s in (-1,1):
        b.fill(x-18,77,z+2*s,x-18,78,z+3*s,'bookshelf')
        b.fill(x-18,79,z+2*s,x-18,79,z+3*s,'dark_oak_slab')
    b.fill(x-18,77,z-1,x-18,77,z+1,'dark_oak_slab[type=top]')
    for j in (-1,1):
        b.set(x-18,77,z+j,BEAM)
    b.set(x-18,78,z,'flower_pot')
    b.fill(x-16,77,z-2,x-14,77,z-2,'dark_oak_slab[type=top]')
    for i in (-16,-14):
        b.set(x+i,77,z-2,'stripped_dark_oak_log')
    b.set(x-16,78,z-2,'lantern')
    b.set(x-15,78,z-2,'light_weighted_pressure_plate')
    b.set(x-14,78,z-2,'potted_bamboo')
    b.set(x-15,77,z,'spruce_stairs[facing=south]')
    b.fill(x-7,77,z-3,x-5,77,z-1,'dark_oak_slab[type=top]')
    for i in (-7,-5):
        b.fill(x+i,77,z-3,x+i,77,z-1,BEAM)
    b.fill(x-7,78,z-3,x-5,78,z-3,'dark_oak_trapdoor[open=true,facing=south]')
    b.fill(x-7,78,z-2,x-5,78,z-1,'red_carpet')
    b.fill(x-11,77,z+1,x-9,77,z+2,'cyan_carpet')
    cabin_stair(b,x,z)


def barge_fit(b,x,z):
    """《福海泛舟图》仅取深舷、红舱、疏窗和两头露板。上层、梯道和舵柄均为游赏推拟。"""
    # 船尾原有纵舵。水下范围不变，舵杆实榫接舵颊，上收进露艄。
    b.set(x-36,66,z,'dark_oak_slab')
    b.fill(x-34,66,z,x-34,67,z,'stripped_dark_oak_log')
    for i,h in ((-33,68),(-32,69),(-31,70)):
        b.set(x+i,h-1,z,'dark_oak_stairs[half=top,facing=west]')
        b.set(x+i,h,z,'stripped_dark_oak_log[axis=x]')
    for j in (-1,0,1):
        b.set(x-32,71,z+j,'dark_oak_log[axis=z]')
    b.fill(x-30,70,z,x-30,71,z,'stripped_dark_oak_log')
    b.set(x-30,72,z,'cut_copper')
    b.fill(x-29,72,z,x-28,72,z,'stripped_dark_oak_log[axis=x]')
    b.set(x-27,72,z,'dark_oak_fence')
    # 两端斜舷收至薄沿。舷外不另设梯、缆桩或突出水面的橹架。
    for s in (-1,1):
        inward='north' if s>0 else 'south'
        outward='south' if s>0 else 'north'
        b.set(x-32,72,z+4*s,RED)
        b.set(x-32,73,z+4*s,'dark_oak_slab')
        b.set(x-32,70,z+3*s,'dark_oak_stairs[half=top,facing='+inward+']')
        # 活舱板内侧压窄木条。原中线与舷道保留。
        for i in (-25,-23):
            b.set(x+i,68,z+4*s,'stripped_spruce_log[axis=z]')
            b.set(x+i,69,z+4*s,'dark_oak_button[face=floor,facing='+outward+']')
        # 龙首沿用旧导览的金面和高度。鼻端切角，颔下收分，须根不外移。
        b.set(x+40,76,z+s,'sandstone_stairs[facing=west]')
        b.set(x+40,75,z+s,'sandstone_stairs[half=top,facing=west]')
        b.set(x+39,73,z+s,'sandstone_stairs[half=top,facing=west]')
        b.set(x+36,73,z+s,'sandstone_stairs[half=top,facing=east]')
        b.set(x+37,77,z+s*2,'sandstone_stairs[facing='+inward+']')
        # 龙颈两侧用窄板包边，露出承托。收在原首板内，阶仍从两边登。
        b.set(x+29,71,z+s,'dark_oak_stairs[facing=east]')
        b.set(x+30,71,z+s,'dark_oak_planks')
        b.set(x+30,72,z+s,'mangrove_stairs[facing=east]')
        b.set(x+31,72,z+s,'red_nether_brick_stairs[half=top,facing=east]')

    # 各舱择一两扇掀起。格心仍可望水，窗梃落在原有横槛上。
    for s in (-1,1):
        c=z+s*5
        inward='north' if s>0 else 'south'
        for i in (7,17):
            # 低舱前后两段各以半开扇临坐榻，露明铰处取深色木边。
            a=x+i
            start=a-1 if i==7 else a
            for u in (start,start+1):
                b.fill(u,71,c,u,72,c,'air')
                b.set(u,73,c,'dark_oak_log[axis=x]')
                b.set(u,73,c+s,'spruce_trapdoor[half=top,facing='+inward+']')
                # 立样窗下通长花板用连续木栏概括，揭扇处与旁扇同高。
                b.set(u,70,c,FENCE)
            b.set(start-1,73,c+s,'dark_oak_stairs[half=top,facing='+inward+']')
            b.set(start+2,73,c+s,'dark_oak_stairs[half=top,facing='+inward+']')
        for i in (-18,-16,-4,-2):
            # 下舱留两侧透亮的槛窗，桁下分开小气窗与卷起的扇口。
            a=x+i
            b.set(a,74,c,'dark_oak_trapdoor[half=top]')
            if (i==-16 and s<0) or (i==-4 and s>0):
                b.fill(a,72,c,a,73,c,'air')
                b.set(a,74,c+s,'spruce_trapdoor[half=top,facing='+inward+']')
        for i in (-14,-6,0,-20):
            b.set(x+i,70,c+s,'stripped_dark_oak_log')
            b.set(x+i,74,c+s,'mangrove_planks')
        # 前舱板沿稍暗，以横楞承托三段浅盖，纵向中路全通。
        for i in (4,9,15,20):
            b.set(x+i,73,z+4*s,'dark_oak_stairs[half=top,facing='+('east' if i in (4,15) else 'west')+']')
    # 窗下坐榻后的屏分出格心。上半留空，隔屏和舷窗可以对景。
    for i in (-14,-11):
        b.fill(x+i,72,z-4,x+i,73,z-4,'dark_oak_fence')
    b.fill(x-14,74,z-4,x-11,74,z-4,'stripped_dark_oak_log[axis=x]')
    for i in (-13,-12):
        b.fill(x+i,72,z-5,x+i,73,z-5,GLASS)
    # 东折梯沿下三步立梯旁板，弯角见到接入上舱的横托。原两段和通舱线不移位。
    for u in (1,2,3):
        b.set(x-1,69+u,z-u,'stripped_dark_oak_log[axis=z]')
        b.set(x-1,70+u,z-u,'spruce_stairs[facing=north]')
        b.set(x-4,76-u,z-u,'stripped_dark_oak_log[axis=z]')
        b.set(x-4,75-u,z-u,'dark_oak_stairs[half=top,facing=north]')
    b.fill(x-1,70,z-4,x-1,73,z-4,'stripped_dark_oak_log')
    b.set(x-1,74,z-4,'dark_oak_slab')
    b.fill(x-4,70,z-4,x-4,73,z-4,'stripped_dark_oak_log')
    b.set(x-4,74,z-4,'dark_oak_slab')
    b.set(x-1,70,z-2,'spruce_planks')
    b.fill(x-1,70,z-3,x-1,71,z-3,'spruce_planks')
    b.set(x-4,76,z,'dark_oak_log[axis=z]')
    # 上层小书案和坐榻分别靠西、东窗。两侧的外廊中路不设站具。
    for s in (-1,1):
        c=z+s*4
        inward='north' if s>0 else 'south'
        for i in (-17,-15,-5,-3):
            a=x+i
            if (s<0 and i in (-17,-15)) or (s>0 and i in (-5,-3)):
                b.set(a,78,c,'air')
                b.set(a,79,c,'spruce_trapdoor[half=top,facing='+inward+']')
            b.set(a,80,c+s,'dark_oak_slab[type=top]')
        for i in (-13,-7):
            b.set(x+i,79,c-s,'dark_oak_stairs[half=top,facing='+('east' if i==-13 else 'west')+']')
        b.set(x-16,77,c,'stripped_dark_oak_log')
        b.set(x-4,77,c,'stripped_dark_oak_log')
        b.set(x-19,79,z+s*3,'dark_oak_fence')
        # 靠尾书格加木框和搁板，上方不遮端窗。
        b.set(x-18,79,z+3*s,'dark_oak_stairs[half=top,facing='+inward+']')
        b.fill(x-17,77,z+s*3,x-17,78,z+s*3,'dark_oak_trapdoor[open=true,facing='+inward+']')
        b.set(x-17,79,z+3*s,'dark_oak_log[axis=x]')
        b.set(x-18,78,z+s,'dark_oak_trapdoor[open=true,facing=east]')
    b.fill(x-17,80,z-3,x-17,80,z+3,'dark_oak_log[axis=z]')
    b.fill(x-6,80,z-3,x-6,80,z+3,'dark_oak_log[axis=z]')
    # 上层两缘在舷内，屋面高度和船体投影均不增加。
    b.fill(x-18,81,z-3,x-2,81,z+3,'stripped_spruce_log[axis=x]')
    for i in (-18,-17,-13,-7,-6,-2):
        b.fill(x+i,81,z-3,x+i,81,z+3,'dark_oak_log[axis=z]')


def barge_finish147(b,x,z):
    """沿用游赏合成船。分扇和雀替只借故宫船样的做法，龙首另参节令纹样。"""
    for s in (-1,1):
        inside='north' if s>0 else 'south'
        # 上部以立起的青格表示纱扇，保留下层玻璃。避开揭扇、窗槛和梯口。
        grille='warped_trapdoor[half=top,open=true,facing='+inside+']'
        for i in (5,8,16,19):
            b.set(x+i,72,z+5*s,grille)
            b.set(x+i,73,z+5*s,'stripped_dark_oak_log[axis=x]')
        for i in (-18,-17,-15,-14,-6,-5,-3,-2):
            if b.get(x+i,79,z+4*s)==GLASS:
                b.set(x+i,79,z+4*s,grille)
        # 前舱两端露口，柱内上角各承一道短雀替。中路不垂挂。
        for i in (4,20):
            b.set(x+i,73,z+s,'mangrove_stairs[half=top,facing='+('south' if s>0 else 'north')+']')
        # 龙腮后青鬣分向上、下回收。让出登记视线上的金面，双角、眼珠及两须原位留存。
        for i,h,mat in (
            (34,77,'dark_prismarine'),
            (33,77,'warped_planks'),(33,78,'warped_stairs[facing=west]'),
            (32,78,'warped_slab[type=top]'),(33,75,'warped_stairs[half=top,facing=east]'),
            (34,75,'dark_prismarine_stairs[half=top,facing=west]'),
            (33,74,'warped_stairs[half=top,facing=east]'),
            (32,74,'warped_slab[type=top]')):
            b.set(x+i,h,z+2*s,mat)
        b.set(x+35,77,z+2*s,'smooth_sandstone_stairs[facing='+inside+']')
        b.set(x+37,74,z+s,'red_nether_bricks')
        b.set(x+39,74,z+s,'smooth_quartz_slab')
    b.set(x+37,74,z,'red_nether_bricks')


def barge_sashes179(b,x,z):
    """六月景只见舱侧两列明点。沿用现有楼层，借展28的窗格和首尾曲线，不加舱层。"""
    # 下舱取整扇上格。下层玻璃、揭扇及两舷错开的门均保留。
    # 每一列立格横接原柱或邻扇；上舱端面只配两柱之间三扇。
    for side in (-1,1):
        face='north' if side>0 else 'south'
        c=z+5*side
        for i in range(-19,0):
            if b.get(x+i,73,c)==GLASS and b.get(x+i,72,c)==GLASS:
                b.set(x+i,73,c,'warped_trapdoor[open=true,half=top,facing='+face+']')
                # 六片原横板坐在立格上端，板上仍透气。揭扇上楣不挪。
                if b.get(x+i,74,c)=='dark_oak_trapdoor[half=top]':
                    b.set(x+i,74,c,'dark_oak_trapdoor[half=bottom]')
        a=x-10+9*side
        face='west' if side>0 else 'east'
        b.fill(a,79,z-1,a,79,z+1,'warped_trapdoor[open=true,half=top,facing='+face+']')

    # 敞艄、首板之下，取船样卷线随舷起伏的走向。用原舷板的阶形和轴向，
    # 不外贴新方块，不碰舵叶、舷梯、桨枕和上头行走面。
    for i in (*range(-31,-16),*range(17,32)):
        w=min(9,round(3*.95*(34-i)**.5),round(4.1*(33+i)**.5))
        lift=round(((max(abs(i)-21,0))/6.5)**2)
        for side in (-1,1):
            a=x+i
            c=z+side*(w-1)
            if lift:
                if i%5:  # 与上方栏桩相应的朱色板头不改。
                    b.set(a,67+lift,c,'stripped_oak_log[axis=x]')
            else:
                face='north' if side>0 else 'south'
                b.set(a,67,c,'spruce_stairs[half=top,facing='+face+']')
                # 向水线折回的一小段，与上沿同属船壳，不按原样图折算尺寸。
                if 21<=abs(i)<=24:
                    b.set(a,66,c-side,'spruce_stairs[half=top,facing='+face+']')


def barge_panels191(b,x,z):
    """展28窗下嵌板只作构造参照。实槛收在合扇下，露口留通花矮栏。"""
    panel='bamboo_mosaic'
    for s in (-1,1):
        # 两舷前舱每一跨的合扇与揭扇分开。揭扇下两段原栏仍接两端。
        side=z+s*5
        for i in (5,8,16,19):
            b.set(x+i,70,side,panel)
        # 后舱两翼保留深槛与朱色中梃，按原玻璃位置配板。
        # 不把前后两处偏门改作对称，北座背后、南门两角也不扩窗。
        for i in (-19,-18,-16,-15,-5,-4,-2,-1):
            if b.get(x+i,72,side)==GLASS:
                b.set(x+i,70,side,panel)
        # 望楼退一格，窗下按同一做法。开扇保留栏，东折梯口两道护栏另在内。
        for i in (-18,-17,-15,-14,-6,-5,-3,-2):
            if b.get(x+i,78,z+s*4)==GLASS:
                b.set(x+i,77,z+s*4,panel)


def barge(b):
    """水上御舟。船壳随吃水收分，前舱低，后舱架望楼，龙首及尾桨在中轴。"""
    x,z=P(692,660)
    b.water(x-39,z-16,x+47,z+16)
    # 船首向东，后有伸艄和舵叶。
    for i in range(-32,34):
        w = min(9, round(3*.95*(34-i)**.5), round(4.1*(33+i)**.5))
        up = max(0, round((max(abs(i)-21,0)/6.5)**2))
        # 龙骨及舭部在水下。舷板仍随吃水收分，内部铺整木，消除多层半板的空气缝。
        for h in range(5):
            a=max(1,w-max(0,4-h))
            level=64+h+up
            wood=('dark_oak','dark_oak','dark_oak','mangrove','birch')[h]
            b.fill(x+i,level,z-a,x+i,level,z+a,
                   wood+'_planks')
            for s in (-1,1):
                face='north' if s==1 else 'south'
                if 65<=level<=67:
                    top='dark_oak' if h==3 else wood
                    board=top+'_stairs[facing='+face+',half=top]'
                else:
                    board=(BEAM,BEAM,BEAM,'stripped_spruce_log[axis=x]' if i%5 else 'mangrove_planks',BEAM)[h]
                b.set(x+i,level,z+s*a,board)
        for s in (-1,1):
            post=i%5==0
            b.set(x+i,69+up,z+s*w,'mangrove_planks' if post else FENCE)
            if post:
                b.set(x+i,70+up,z+s*w,'cut_sandstone_slab')
    for j in range(-4,5):
        b.set(x-32,72,z+j,'mangrove_fence')
    b.branch(x-28,72,z,x-36,64,z,'dark_oak_fence')
    b.fill(x-36,64,z,x-34,64,z,'dark_oak_planks')
    b.fill(x-36,65,z,x-34,66,z,'dark_oak_stairs[facing=east]')
    for s in (-1,1):
        b.branch(x-26,71,z+s*6,x-34,65,z+s*11,'spruce_fence')
        oar_leaf(b,x-34,z+s*11,x-37,z+s*12)
        for i in (-19,-12,10,16):
            # 前两对桨保持原桨座，向船尾斜伸少两格，给南舷靠船点留出格心转向余量。
            bend=4 if i>0 else 5
            b.branch(x+i,70,z+s*8,x+i-bend,65,z+s*14,'spruce_fence')
            oar_leaf(b,x+i-bend,z+s*14,x+i-(5 if i>0 else 7),z+s*15)
            # 桨杆与舷相切处做木枕，覆铜表示磨损处护皮。位置依桨轴，做法推定。
            b.set(x+i-1,69,z+s*9,'cut_copper')
    # 原船目分列龙船与楼船。这里仍是导览合成的一艘游舟，不题历史船名。
    barge_room(b,x,z)
    barge_front(b,x,z)
    barge_upper(b,x,z)
    boat_lights(b,x,z)
    # 龙首沿用第136站的合成设定。收小双角与下颌，保留从前甲板看得到的金面。
    b.branch(x+29,70,z,x+34,76,z,GOLD)
    for i in range(6):
        a=x+30+i
        b.fill(a,70+i,z-1,a,72+i,z+1,'yellow_terracotta')
        b.fill(a-1,72+i,z,a-1,73+i,z,RED)
        for s in (-1,1):
            b.set(a-1,72+i,z+s,'red_nether_brick_stairs[facing=east]')
            b.set(a,71+i,z+s,GOLD if i%2==0 else 'yellow_terracotta')
    b.fill(x+34,75,z-2,x+37,78,z+2,GOLD)
    b.fill(x+37,75,z-1,x+40,76,z+1,'cut_sandstone')
    b.fill(x+36,73,z-1,x+39,73,z+1,'yellow_terracotta')
    b.fill(x+36,74,z-1,x+37,74,z+1,'red_terracotta')
    b.fill(x+38,74,z,x+39,74,z,'red_nether_brick_slab')
    for s in (-1,1):
        face='north' if s>0 else 'south'
        for i in (34,35,36,37):
            b.set(x+i,75,z+s*2,'sandstone_stairs[half=top,facing='+face+']')
            b.set(x+i,78,z+s*2,'sandstone_stairs[facing='+face+']')
        b.set(x+36,77,z+2*s,'polished_blackstone')
        b.set(x+35,76,z+2*s,'chiseled_sandstone')
        b.set(x+38,74,z+s,'smooth_quartz_slab[type=top]')
        b.set(x+39,77,z+s,'polished_blackstone_button[face=floor]')
        b.set(x+34,79,z+s,'smooth_sandstone_stairs[facing=west]')
        b.set(x+33,79,z+s,'cut_sandstone')
        b.set(x+33,79,z+2*s,'cut_sandstone')
        b.set(x+33,80,z+2*s,'sandstone_wall')
        b.set(x+32,79,z+2*s,'sandstone_stairs[facing=west]')
        b.set(x+31,79,z+2*s,'sandstone_stairs[half=top,facing=east]')
        b.set(x+31,80,z+2*s,'sandstone_wall')
        b.set(x+31,81,z+2*s,'cut_sandstone_slab')
        b.branch(x+39,75,z+s,x+36,73,z+4*s,'dark_oak_fence')
    barge_fit(b,x,z)
    barge_finish147(b,x,z)
    barge_sashes179(b,x,z)
    barge_panels191(b,x,z)
    # 南舷旧位平视撞上第一排桨架，沿舷移到前舱以东可望龙首的平甲板。
    mark(b,'福海御舟',x+24,69,z+6)
    mark(b,'御舟望楼',x-10,77,z-6)


from yuebo import covered_boat


def open_boat(put,axis):
    """两只划子不套带舱船的样。限用原有敞艄、坐板和侧橹。"""
    # 船头收一块盖，艄部留执橹位置。横档偏开舷口，能不跳穿过坐板。
    for i in (-8,8):
        for j in (-1,0,1):
            direction=(('east' if i>0 else 'west') if axis=='e' else ('south' if i>0 else 'north'))
            put(i,67,j,'spruce_stairs[facing='+direction+']')
    for j in (-2,-1,0,1,2):
        put(0,67,j,'spruce_slab')
        put(4,66,j,'stripped_spruce_log[axis='+('x' if axis=='s' else 'z')+']')
        put(-4,66,j,'stripped_spruce_log[axis='+('x' if axis=='s' else 'z')+']')
    put(5,66,0,'spruce_trapdoor[half=top,facing='+('east' if axis=='e' else 'south')+']')
    for i in (-5,5):
        for j in (-3,3):
            put(i,67,j,'spruce_slab')
    # 艉侧垫木与橹座。
    put(-6,67,2,'dark_oak_planks')
    put(-6,67,1,'spruce_slab')


def skiff_finish147(put,axis):
    """只理敞舟。斜橹过舷支点，柄收在艄口一侧，中央留给执橹人。"""
    for i,j in ((-5,2),(-5,1),(-4,1)):
        put(i,69,j,'dark_oak_fence')
    # 两端反翘，舷压细边，端木在原宽内收束。不加蓬顶和仪仗。
    for tip in (-1,1):
        face=('east' if tip>0 else 'west') if axis=='e' else ('south' if tip>0 else 'north')
        for s in (-1,1):
            if tip<0:
                put(-9,68,2*s,'dark_oak_stairs[facing='+face+']')
                put(-10,68,s,'dark_oak_planks')
                put(-10,69,s,'dark_oak_slab')
            else:
                # 六月景近舟的低端，向中收边，勿把艄部的高压木镜像到两头。
                inward=(('south','north') if axis=='e' else ('west','east'))[s>0]
                for i,j in ((9,2*s),(10,s)):
                    put(i,68,j,'dark_oak_stairs[facing='+inward+']')
        put(10*tip,68,0,'spruce_stairs[facing='+face+']')


    # 横缝与高出的坐板分读。盖口及另一端的橹座沿旧位，板数、漆木分色推拟。
    cross='z' if axis=='e' else 'x'
    for j in range(-2,3):
        put(2,66,j,'stripped_spruce_log[axis='+cross+']')
        if j:
            put(5,66,j,'stripped_spruce_log[axis='+cross+']')
    for i in (-6,0,6):
        for j in (-2,2):
            if (i,j)!=(-6,2):
                put(i,67,j,'dark_oak_slab')


def tender_covers182(put):
    """样式雷《月波舻》平面。盖与露板齐平，保留前后踏、中舵及三个篷段。"""
    # 原横盖中线与纵列共用一格。近舱两道，第一道中间让出原踏。
    for side in (-1,1):
        put(-4,66,side,'stripped_spruce_log[axis=z]')
    put(-5,66,0,'stripped_dark_oak_log[axis=z]')
    # 后三块小盖在两横以外，中格用原橡木板。前盖在前踏之外。
    for i in (-8,-6,7):
        put(i,66,0,'stripped_oak_log[axis=z]')


def tender(b,u,v,axis='e',covered=True):
    # 篷舟用居中艄舵，敞划子用斜出的侧橹。水面范围沿用原稿。
    x,z=P(u,v)
    def put(i,h,j,mat):
        a,c=(i,j) if axis=='e' else (-j,i)
        b.set(x+a,h,z+c,mat)
    r=14 if covered else 10
    w=4 if covered else 3
    a,c=(r+5,w+4) if axis=='e' else (w+4,r+5)
    b.water(x-a,z-c,x+a,z+c)
    if covered:
        covered_boat(put)
        tender_covers182(put)
        return
    for i in range(-r,r+1):
        k=min(w,1+round((r-abs(i))*.78))
        lift=int(abs(i)>r-3)
        for j in range(-k,k+1):
            face=(('south','north') if axis=='e' else ('west','east'))[j>0]
            if abs(j)<k and not lift:
                put(i,64,j,'dark_oak_planks')
            if abs(j)==k:
                put(i,65+lift,j,'dark_oak_stairs[half=top,facing='+face+']')
                put(i,66+lift,j,'mangrove_stairs[half=top,facing='+face+']')
            else:
                put(i,65+lift,j,'spruce_planks')
                put(i,66+lift,j,'birch_planks')
            if abs(j)==k:
                put(i,67+lift,j,'dark_oak_slab')
            elif i in (-r+4,r-4):
                put(i,67+lift,j,'spruce_slab')
    open_boat(put,axis)
    # 划子摇橹在艄口的木桩上起斜，沿橹杆、橹叶依次过渡。
    put(-r+4,68,2,'dark_oak_fence')
    for j in range(11):
        i,h,k=-r+4-j,69-j//2,2+j//2
        mat='dark_oak_fence' if j<8 else 'spruce_planks'
        if j and j%2==0:
            put(i,h+1,k-1,mat)
            if j==10:mat='spruce_slab[type=top]'
            put(i,h,k-1,mat)
        put(i,h,k,mat)
    skiff_finish147(put,axis)


def ruizhu_shore_126(b):
    """样1203，蕊珠宫南门外偏西的横框。绢本、水粉见矮栏花台及两旁立石。
    不接南墙，不占三门踏道。花种、栏色与石缝依画意，不推断石峰旧名。
    """
    for x in range(3267,3292):
        for z in range(522,533):
            i,j=x-3267,z-522
            rim=i in (0,24) or j in (0,10)
            pier=i%4==0 and j%5==0
            b.set(x,68,z,EDGE if rim else 'dirt')
            b.set(x,69,z,('cut_sandstone' if pier else 'smooth_sandstone') if rim else 'grass_block')
            if rim:
                if pier:
                    b.set(x,70,z,'warped_planks')
                    b.set(x,71,z,'smooth_sandstone_slab')
                else:
                    b.set(x,70,z,'warped_fence')
                continue
            # 让丛叶之间见土，外沿低，中心三行略高。
            seed=(13*i+5*j+i*j*3)%23
            if (i-2)%5<3 and j in (2,3,5,7,8) and seed>2:
                b.set(x,70,z,('oak' if seed%3 else 'azalea')+LEAF)
                if j==5 and seed>11:
                    b.set(x,71,z,'flowering_azalea'+LEAF)
            elif seed%4:
                b.set(x,70,z,('pink_tulip','poppy','white_tulip','red_tulip')[seed%4])

    # 由下到上的水平切片。西峰悬挑，有两个透口；东坡两小峰台脚分开。
    def crag(x,z,layers):
        for h,rows in enumerate(layers):
            for j,row in enumerate(rows):
                for i,ch in enumerate(row):
                    if ch=='.':
                        continue
                    if ch=='+':
                        stone='andesite_slab' if (i+j+h)%2 else 'mossy_cobblestone_slab'
                    else:
                        stone=('tuff','stone','andesite','stone','mossy_cobblestone')[(x+i*7+j*2+h*3)%5]
                    if h==0:
                        b.set(x+i,68,z+j,'stone')
                    b.set(x+i,69+h,z+j,stone)

    crag(3257,527,[
        ('...++','..####+','#######','+#######','..#######','.+######','...+##+','.....+'),
        ('','..+##','..####+','.######','..#####+','...###','....+'),
        ('','','..###','..##.##','..##.##','.....+'),
        ('','','..##','.###..#','..##.##'),
        ('','...+','..###','.######','...###','....+'),
        ('','','...###','...##','....#'),
        ('','','..####+','..#####','...+'),
        ('','','...+##','....#+')])
    crag(3350,532,[
        ('....+','..####','..####','+#####','.##+.+','..+'),
        ('','','..###+','.##.##','.#+'),
        ('','','...##','..#..#'),
        ('','','...##','..#..#'),
        ('','','...##','..+'),
        ('','','...#+')])


def ruizhu_wall_rooms_126(b):
    """样1203与样1704。分园墙内、东侧山脚两段小框，北三格、南二格。
    借用分格为柱间，西向开口、素瓦两坡和山坳露石为推拟。留墙身及檐沟。
    """
    for lo,hi in ((546,570),(582,598)):
        b.fill(3387,68,lo,3396,68,hi,STONE)
        b.fill(3387,69,lo,3396,69,hi,EDGE)
        b.fill(3389,69,lo+1,3395,69,hi-1,'spruce_planks')
        b.fill(3389,70,lo+1,3395,74,hi-1,'air')
        b.fill(3396,70,lo,3396,74,hi,WHITE)
        for z in (lo,hi):
            b.fill(3388,70,z,3396,74,z,WHITE)
            b.fill(3388,70,z,3396,70,z,PAVE)
        for z in range(lo,hi+1,8):
            for x in (3388,3396):
                b.set(x,70,z,PAVE)
                b.fill(x,71,z,x,74,z,'stripped_spruce_log')
            b.fill(3388,75,z,3396,75,z,'dark_oak_log[axis=x]')
            for x in (3387,3397):
                b.set(x,75,z,'spruce_stairs[facing='+('east' if x==3387 else 'west')+',half=top]')
        for z in range(lo+4,hi,8):
            door=z in (lo+4,hi-4)
            for dz in range(-3,4):
                k=z+dz
                if door and abs(dz)<2:
                    b.set(3386,68,k,'andesite')
                    b.set(3386,69,k,'stone_brick_stairs[facing=east]')
                    b.fill(3387,70,k,3388,73,k,'air')
                    b.set(3388,74,k,BEAM)
                elif abs(dz)==2:
                    b.fill(3388,70,k,3388,74,k,'spruce_planks')
                else:
                    b.set(3388,70,k,'spruce_planks')
                    b.fill(3388,71,k,3388,73,k,GLASS)
                    b.set(3388,74,k,'dark_oak_fence')
            b.fill(3395,70,z-2,3395,70,z+2,'spruce_stairs[facing=east,half=top]')
            b.fill(3388,75,z,3396,75,z,'stripped_spruce_log[axis=x]')
            b.set(3393,74,z,LAMP)
        for x in range(3387,3398):
            run=5-abs(x-3392)
            h=76+run//2
            for z in (lo,hi):
                if h>76:
                    b.fill(x,76,z,x,h-1,z,WHITE)
            if run in (1,3,5):
                b.fill(x,75+run//2,lo,x,75+run//2,hi,'dark_oak_log[axis=z]')
            tile='deepslate_tiles' if run%2 else 'deepslate_tile_slab'
            b.fill(x,h,lo-1,x,h,hi+1,tile)
            for z in (lo-1,hi+1):
                b.set(x,h,z,'polished_deepslate')
        b.fill(3392,79,lo-1,3392,79,hi+1,'polished_deepslate_slab')
    # 沿用西肩原阶，只在原鞍部东肩垫半级，不削山、不改水面或开墙。
    b.set(3387,68,620,'andesite')
    b.set(3387,69,620,'andesite_slab')


def north_bank_rock_turns(b):
    """福海北岸，样1203南开山坳两侧。只在既有双丘南阶旁和石脊边的空位续半级。
    南侧坡脚与岩口据图，转步为现有踏道收头的游戏推拟，不定旧屋名或登山径制。
    """
    # 五格旧阶各在上坪前少一级。绕其西肩，最后一踏转回坪面；不占旧阶净空。
    for x,y,z in ((2805,83,679),(2841,81,674)):
        b.set(x,y-2,z,'tuff')
        b.set(x,y-1,z,'andesite')
        b.set(x,y-1,z-1,'stone')
        b.set(x,y,z-1,'andesite_slab')
        b.set(x,y,z-2,'andesite')
        # 外缘露石向原坡收尖。
        b.set(x-1,y-2,z,'mossy_cobblestone_slab')
        b.set(x-1,y-1,z-1,'andesite_slab')
    # 东肩北缘原来五格安山岩与草地相连。由岩簇北侧绕入，保留五格全部脚位。
    b.set(2837,80,651,'andesite')
    b.set(2838,81,651,'andesite_slab')


def west_inlet_yards_123(b):
    """样1203、卷首图两处无名院。沿地势分台，皆不借双鹤斋库名。"""
    def pad(l,t,r,d,f):
        # 只在台基和院内下土，边缘留到原坡。f 是院脚面。
        b.fill(l,68,t,r,f-2,d,'dirt')
        b.fill(l,f-1,t,r,f-1,d,'coarse_dirt')
        b.fill(l,f,t,r,f+12,d,'air')
        for u,v,a,c in ((l,t,l,d),(r,t,r,d),(l,t,r,t),(l,d,r,d)):
            b.fill(u,f-3,v,a,f-2,c,'andesite')
            b.fill(u,f-1,v,a,f-1,c,EDGE)

    def cottage(x,z,f,w,d,n,face):
        hall(b,x,f,z,w,d,n,1,'gable','gray','service',face,1,
             h=7,overhang=1,interior=False)
        dx,dz={'s':(0,1),'n':(0,-1),'e':(1,0),'w':(-1,0)}[face]
        def at(i,j,y,m):
            b.set(x+i*dz+j*dx,y,z-i*dx+j*dz,m)
        # 通用小屋本有前后两门。本组以内向为主，后檐封中门、留窗，撤背阶。
        for i in range(-3,4):
            at(i,-(d//2+2),f,'air')
            j=-(d//2)
            if b.get(x+i*dz+j*dx,f+1,z-i*dx+j*dz)!='air':
                continue
            at(i,j,f+1,STONE)
            for h in range(2,5):
                at(i,j,f+h,BEAM if i==0 else GLASS)
        # 额下悬灯，山墙内侧用素木搁板，无匾。
        for i in range(1-w//2,w//2):
            at(i,1,f+6,'spruce_log[axis='+('x' if dz else 'z')+']')
        at(0,1,f+5,LAMP)
        for j in range(-1,2):
            at(1-w//2,j,f+1,'spruce_slab')
        for j in range(d//2+3,d//2+5):
            for i in range(-1,2):
                at(i,j,f-1,PAVE)

    def wall_run(x,z,u,v,f,gap=None):
        # 一线一墙，亮口两肩收木框，小披檐不作重门楼。
        dx,dz=int(u>x),int(v>z)
        for k in range(u-x+v-z+1):
            i,j=x+k*dx,z+k*dz
            a=abs((i if dx else j)-gap) if gap is not None else 999
            if a<=2:
                b.set(i,f-1,j,EDGE)
                if a==2:
                    b.fill(i,f,j,i,f+2,j,'dark_oak_log')
                b.set(i,f+3,j,BEAM)
                b.set(i,f+4,j,'polished_deepslate')
                b.set(i,f+5,j,'deepslate_tile_slab')
                for side in (-1,1):
                    face=(('east','west') if dz else ('south','north'))[side>0]
                    b.set(i+side*dz,f+4,j+side*dx,'deepslate_tile_stairs[facing='+face+']')
            else:
                b.set(i,f,j,STONE)
                b.fill(i,f+1,j,i,f+2,j,WHITE)
                b.set(i,f+3,j,'deepslate_tiles')
                b.set(i,f+4,j,'deepslate_tile_slab')

    # 256 西大东小，南排长于北排。东折后再接一横一纵，外门开在东院南边。
    pad(2095,986,2135,1025,74)
    pad(2135,1001,2162,1026,74)
    pad(2162,1012,2173,1032,74)
    b.fill(2118,73,998,2120,73,1013,PAVE)
    b.fill(2105,73,1005,2134,73,1007,PAVE)
    b.fill(2131,73,1007,2133,73,1014,PAVE)
    b.fill(2131,73,1012,2149,73,1014,PAVE)
    b.fill(2147,73,1012,2149,73,1026,PAVE)
    b.fill(2149,73,1020,2164,73,1022,PAVE)
    wall_run(2097,989,2109,989,74)
    wall_run(2097,989,2097,997,74)
    wall_run(2097,1015,2097,1023,74)
    wall_run(2097,1023,2103,1023,74)
    wall_run(2129,992,2135,992,74)
    wall_run(2135,992,2135,1025,74,1013)
    wall_run(2133,1023,2135,1023,74)
    wall_run(2135,1003,2138,1003,74)
    wall_run(2158,1011,2169,1011,74)
    wall_run(2169,1011,2169,1013,74)
    wall_run(2135,1025,2164,1025,74,2148)
    cottage(2119,992,74,19,9,3,'s')
    cottage(2100,1006,74,17,7,3,'e')
    cottage(2118,1019,74,29,9,5,'n')
    cottage(2148,1007,74,19,9,3,'s')
    cottage(2168,1022,74,17,7,3,'w')
    # 东北小院另处山麓，离开主院和沟头。
    pad(2170,889,2202,920,74)
    b.fill(2179,73,898,2181,73,920,PAVE)
    b.fill(2181,73,911,2194,73,913,PAVE)
    wall_run(2171,891,2171,919,74)
    wall_run(2171,919,2197,919,74,2180)
    wall_run(2189,891,2200,891,74)
    wall_run(2200,891,2200,905,74)
    cottage(2180,894,74,17,7,3,'s')
    cottage(2197,912,74,13,7,3,'w')
    # 样1203东短列中横分，图8-26亦近两格。小屋通式仅有奇数开间，
    # 留屋顶，两面改为二间，西面南间入，背靠院外，北间设窗。
    for x in (2194,2200):
        for z in range(907,918):
            b.set(x,80,z,'dark_oak_log[axis=z]')
            if z==912:
                b.set(x,75,z,'andesite')
                b.fill(x,76,z,x,78,z,'stripped_spruce_log')
            elif x==2194 and 914<=z<=916:
                b.fill(x,75,z,x,78,z,'air')
            else:
                b.set(x,75,z,STONE)
                b.fill(x,76,z,x,78,z,'spruce_planks')
                if z not in (909,915) and (x!=2194 or z<912):
                    b.fill(x,77,z,x,78,z,GLASS)
    b.fill(2194,80,912,2200,80,912,'dark_oak_log[axis=x]')
    b.fill(2192,74,911,2192,74,913,'air')
    b.fill(2192,74,914,2192,74,916,'stone_brick_stairs[facing=east]')
    b.fill(2189,73,912,2191,73,916,PAVE)
    # 360 山尾与南河桥之间。两纵屋隔院相向，外边仍有独立单垣。
    pad(2126,1423,2159,1448,71)
    b.fill(2142,70,1435,2144,70,1448,PAVE)
    b.fill(2139,70,1435,2147,70,1437,PAVE)
    for x in (2127,2158):
        wall_run(x,1424,x,1447,71)
    wall_run(2127,1424,2158,1424,71)
    wall_run(2127,1447,2158,1447,71,2143)
    cottage(2135,1436,71,15,7,3,'e')
    cottage(2151,1436,71,15,7,3,'w')


def yingzhou_opposed_gate_165(b):
    """南河桥西北小院。样1203和书00005462取外墙、相对两纵列与山尾。
    南口依原门，过梁、两侧承挑、出门石阶与土径面层推拟。东窄院另界。
    """
    # 两排向院开。明间维持五格通口，两头收在原檐柱，不从背檐开门。
    for x,dx in ((2138,1),(2148,-1)):
        b.fill(x,76,1434,x,76,1438,'stripped_dark_oak_log[axis=z]')
        for z,face in ((1434,'north'),(1438,'south')):
            b.set(x,75,z,'spruce_stairs[half=top,facing='+face+']')
        for z in (1429,1433,1439,1443):
            b.set(x+dx,77,z,'spruce_log[axis=x]')
            b.set(x+dx,76,z,'spruce_stairs[half=top,facing='+('west' if dx>0 else 'east')+']')

    # 单墙内留三格净口。门肩落石，两边伸至瓦沿。墙南见空岸，未加照壁。
    b.fill(2141,74,1447,2145,74,1447,'dark_oak_log[axis=x]')
    for x in (2141,2145):
        b.set(x,71,1447,'polished_andesite')
        for z in (1446,1448):
            b.set(x,74,z,'stripped_spruce_log[axis=z]')
        b.set(x,69,1449,'andesite')
        b.set(x,70,1449,'smooth_stone_slab')
        b.set(x,69,1450,'stone')
    # 旧踏正中有落脚，东踏后低两格，西侧缺阶。接到坡路转弯处。
    for x in range(2142,2145):
        b.fill(x,69,1449,x,69,1450,'andesite')
        b.set(x,70,1449,'smooth_stone')
        b.set(x,70,1450,'andesite_stairs[facing=north]')
        b.set(x,69,1451,'gravel' if x!=2143 else 'andesite')
        b.set(x,69,1452,'coarse_dirt')
    # 沿原六个坡折衔接零散土面。止于原石踏，东头半砖和桥堍均不动。
    for lo,hi,y in ((2145,2146,69),(2148,2165,70),(2167,2170,71),
                    (2172,2179,70),(2181,2190,71),(2192,2197,70)):
        for x in range(lo,hi+1):
            b.set(x,y,1452,'gravel' if x in (2148,2165,2172,2179,2192,2197) else 'coarse_dirt')

    # 南侧比路脊低一格。旧成对石踏南半沿用脊高，前后均脱开。
    # 只降这半边，贴原有干岸草路。门前转角用半级接两侧。
    for x in range(2142,2145):
        b.set(x,69,1453,'andesite_slab')
    for x,y,face in ((2147,69,'east'),(2166,70,'east'),(2171,70,'west'),
                     (2180,70,'east'),(2191,70,'west'),(2198,69,'west')):
        b.set(x,y+1,1453,'air')
        b.set(x,y,1453,'andesite_stairs[facing='+face+']')

    # 西冈末端弯向院西南隅。墙外低口与南面土肩衔接，留出水边。
    for z,lo,hi in ((1444,2125,2125),(1445,2124,2125),(1446,2123,2125),
                    (1447,2123,2125),(1448,2123,2125),(1449,2123,2128),
                    (1450,2123,2127),(1451,2124,2126)):
        for x in range(lo,hi+1):
            b.set(x,69,z,'tuff' if (x,z) in ((2125,1446),(2125,1447),(2126,1449)) else 'grass_block')


def west_inlet_span_123(b):
    """样1196、1203所见内汊短桥，离开东口斜桥。桥制推拟，水格不落墩。"""
    for x in (2129,2132,2135):
        b.fill(x,70,1131,x,70,1155,'dark_oak_log[axis=z]')
    for z in range(1131,1156):
        if (z-1131)%4==0:
            b.fill(2129,70,z,2135,70,z,'stripped_spruce_log[axis=x]')
        b.fill(2129,71,z,2135,71,z,'spruce_planks')
        for x in (2129,2135):
            b.set(x,71,z,'dark_oak_log[axis=z]')
            if (z-1131)%4:
                b.set(x,72,z,'dark_oak_fence')
            else:
                b.set(x,72,z,'stripped_dark_oak_log')
                b.set(x,73,z,'smooth_stone_slab')
    for end,sgn,face in ((1132,-1,'south'),(1154,1,'north')):
        for k in range(7):
            z=end+k*sgn
            y=70 if k<=2 else 73-k if k<=5 else 68
            b.fill(2129,64,z,2135,y,z,STONE if k<3 else 'andesite')
            if k<2:
                continue
            b.fill(2130,y+1,z,2134,y+4,z,'air')
            b.fill(2130,y+1,z,2134,y+1,z,EDGE if k==2 else
                   'stone_brick_stairs[facing='+face+']' if k<6 else 'air')
            for x in (2129,2135):
                b.set(x,y+1,z,EDGE)
                b.set(x,y+2,z,'stone_brick_wall')
    # 南接原屋北面踏步，北接原岸，不抹平长坡。
    b.fill(2111,68,1161,2134,68,1163,'gravel')
    b.fill(2111,67,1161,2134,67,1163,'dirt')
    b.fill(2111,69,1161,2134,72,1163,'air')
    b.fill(2130,67,1124,2134,68,1125,'andesite')
    b.fill(2130,69,1124,2134,72,1125,'air')


    # 下列只在山脚实际错级处错落布踏。取 studyD 相邻草坡的脚高，
    # 不把南北几处高地贯成一条平路，也不推定旧官道宽度。
    def tread(x,f,z,direction,width=1):
        dx,dz=(1,0) if direction in ('south','north') else (0,1)
        for k in range(1-width,1+width):
            i,j=x+dx*k,z+dz*k
            if f>=70:
                b.fill(i,68,j,i,f-2,j,'dirt')
            b.set(i,f-1,j,'andesite')
            b.set(i,f,j,'andesite_stairs[facing='+direction+']')
            b.fill(i,f+1,j,i,f+3,j,'air')

    # 北岸过低冈，顺旧路东折，转至南门外。坡面分五级上、五级下。
    for z,f in ((1124,69),(1114,70),(1110,71),(1103,72),(1099,73)):
        tread(2132,f,z,'north')
    for z,f in ((1083,73),(1080,72),(1077,71),(1074,70),(1070,69)):
        tread(2132,f,z,'south')
    b.fill(2131,67,1067,2156,67,1069,'dirt')
    b.fill(2131,68,1067,2156,68,1069,'coarse_dirt')
    b.fill(2131,69,1067,2156,72,1069,'air')
    b.fill(2155,67,1065,2156,68,1066,'coarse_dirt')
    for z,f in ((1064,69),(1060,70),(1057,71),(1055,72),(1052,73),(1047,74)):
        tread(2155,f,z,'north')
    tread(2150,75,1036,'west')
    tread(2148,75,1031,'south')
    tread(2148,74,1027,'south')
    # 绕东院外山嘴，沿尽头水汊东岸北去，不渡沟。
    for x,f in ((2157,74),(2163,73),(2169,72),(2175,71)):
        tread(x,f,1036,'west')
    for z,f,s in ((1018,71,'north'),(1004,72,'north'),(991,72,'south'),
                  (978,71,'south'),(959,71,'north'),(944,72,'north')):
        tread(2176,f,z,s)
    tread(2180,73,921,'north')
    for x,f in ((2165,72),(2153,71),(2143,70)):
        tread(x,f,922,'east')
    tread(2116,70,916,'north')
    tread(2116,70,899,'south')
    tread(2116,69,894,'south')
    # 360 院前回到旧河桥北岸土路，路脊和桥头石不动。
    tread(2143,70,1450,'north')
    for x,f,s in ((2147,70,'east'),(2166,71,'east'),(2171,71,'west'),
                  (2180,71,'east'),(2191,71,'west'),(2198,70,'west')):
        tread(x,f,1452,s)


    # 生成器会在新占位周围卸去原有坡高。按 studyD 原坡折点留土，
    # 两肩向外逐级退让。只托住新增踏步之间的干地，不越两滩和旧桥口。
    shoulder={}
    def verge(x,z,h):
        for dx in range(68-h,h-67):
            for dz in range(68-h,h-67):
                y=h-int(hypot(dx,dz))
                if y>68:
                    p=x+dx,z+dz
                    shoulder[p]=max(shoulder.get(p,68),y)
    def contour(axis,c,stop,samples):
        for (a,h),(b0,_) in zip(samples,samples[1:]+[(stop,0)]):
            for i in range(a,b0):
                x,z=(c,i) if axis=='z' else (i,c)
                verge(x,z,h)
                # 岩阶或路面有自身面层时，低脚会把土高压至68，补齐阶下。
                if b.get(x,h+1,z) is not None:
                    continue
                if h>68 and b.get(x,h,z) is None:
                    b.set(x,h,z,'coarse_dirt' if (x+z)%7 in (0,3) else 'grass_block')
    contour('z',2132,1124,[(1071,69),(1075,70),(1078,71),(1081,72),(1084,73),
                           (1099,72),(1103,71),(1110,70),(1114,69)])
    contour('z',2155,1064,[(1036,74),(1047,73),(1052,72),(1055,71),(1057,70),(1060,69)])
    contour('z',2148,1037,[(1028,74),(1032,75)])
    contour('z',2149,1037,[(1028,74),(1032,75)])
    contour('x',1037,2156,[(2148,75),(2150,74)])
    contour('x',1036,2177,[(2148,75),(2150,74),(2157,73),(2163,72),(2169,71),(2175,70)])
    contour('z',2176,1037,[(922,72),(944,71),(959,70),(979,71),(992,72),(1004,71),(1018,70)])
    contour('x',922,2181,[(2116,69),(2144,70),(2154,71),(2166,72)])
    contour('z',2116,923,[(894,69),(900,70),(916,69)])
    contour('z',2143,1453,[(1449,70),(1450,69)])
    contour('x',1452,2199,[(2143,69),(2148,70),(2167,71),(2171,70),(2181,71),(2191,70),(2198,69)])
    for x in range(2199,2205):
        b.land(x,1452,x,1452,69)
    for x,z,h in ((2180,921,72),(2148,1027,73)):
        verge(x,z,h)
    for (x,z),h in shoulder.items():
        if b.get(x,68,z) is None and b.get(x,69,z) is None:
            b.land(x,z,x,z,h)


def build(b):
    west_inlet_yards_123(b)
    west_inlet_span_123(b)
    yingzhou_opposed_gate_165(b)
    pengdao(b)
    north_bank_rock_turns(b)
    west(b)
    south(b)
    hanxu(b)
    jiexiu(b)
    cave_garden(b)
    barge(b)
    ruizhu_shore_126(b)
    ruizhu_wall_rooms_126(b)
    tender(b,703,653,'e',False)
    # 避开中岛东南和东岸的回淤浅滩，保留两层龙骨下净水。
    tender(b,750,633.25,'e',True)
    tender(b,854.75,540.75,'s',False)
