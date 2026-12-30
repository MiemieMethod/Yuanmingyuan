"""圆明园北路 34—49。各景中心及折线控制点用总平面原像素，构件尺度以格计。
史料页号、年代取舍、地形分工及补绘范围详见 notes/north.md。
"""
from math import cos, sin, pi, hypot
from random import Random

from timber import gallery, gate, hall, pavilion, wall
from voxel import B, P


STONE = 'stone_bricks'
WHITE = 'smooth_quartz'
SILL = 'polished_andesite'
RED = 'red_terracotta'
OAK = 'dark_oak_planks'
GOLD = 'gold_block'
GREEN = 'dark_prismarine'


def _hall(b, u, v, w, d, bays=3, style='garden', roof='xie', tile='gray',
          facing='s', levels=1, base=1, h=None, y=69, interior=True, overhang=2):
    x, z = P(u, v)
    hall(b, x, y, z, w, d, bays, levels, roof, tile, style, facing,
         base, h, overhang, interior)


def _ting(b, u, v, size=11, sides=4, tile='gray', levels=1, y=69, h=7):
    x, z = P(u, v)
    pavilion(b, x, y, z, size, sides=sides, levels=levels, tile=tile, h=h)


def _gate(b, u, v, w=15, tile='gray', style='garden', facing='s'):
    x, z = P(u, v)
    gate(b, x, 69, z, w=w, tile=tile, style=style, facing=facing)


def _walk(b, *pts, width=5, y=68, mat='andesite'):
    for a, c in zip(pts, pts[1:]):
        x, z = P(*a)
        X, Z = P(*c)
        dx, dz = (1, 0) if abs(x-X) < abs(z-Z) else (0, 1)
        for j in range(-(width//2), width//2+1):
            b.line(x+j*dx, y, z+j*dz, X+j*dx, y, Z+j*dz,
                   mat if abs(j)*2 < width-1 else SILL)


def _wall(b, *pts, height=5, color='white', tile='gray'):
    for a, c in zip(pts, pts[1:]):
        x, z = P(*a)
        wall(b, x, 69, z, *P(*c), height, color, tile)


def _gallery(b, *pts, tile='gray', y=69, width=5):
    for a, c in zip(pts, pts[1:]):
        x, z = P(*a)
        gallery(b, x, y, z, *P(*c), width=width, tile=tile)


def _land(b, u, v, U, V):
    b.land(*P(u, v), *P(U, V))


def _water(b, u, v, U, V):
    b.water(*P(u, v), *P(U, V))


def _pier(b, u, v, rx, rz, wood=False):
    """临水台板与梁下排桩。桩距不逾八格，中心留通水空隙。"""
    x,z=P(u,v)
    beam='spruce_planks' if wood else SILL
    pile='dark_oak_log' if wood else STONE
    b.fill(x-rx,68,z-rz,x+rx,68,z+rz,beam)
    for r in (rx,rz):
        assert r>=2
    def spacing(r):
        n=(r+3)//4
        return [round((r-1)*(2*j/n-1)) for j in range(n+1)]
    for i in spacing(rx):
        b.fill(x+i,67,z-rz,x+i,67,z+rz,beam)
        for j in spacing(rz):
            b.fill(x+i,61,z+j,x+i,66,z+j,pile)


def _mark(b, name, u, v, feet=69):
    x, z = P(u, v)
    if feet == 69:
        b.fill(x-1, 68, z-1, x+1, 68, z+1, SILL)
    b.mark(name, x, feet, z)


def _rail(b, x, z, X, Z, y, white=False):
    """望柱、栏板。y 为脚底高。"""
    n = max(abs(X-x), abs(Z-z))
    for i in range(n+1):
        a, c = x+round(i*(X-x)/max(1,n)), z+round(i*(Z-z)/max(1,n))
        if i % 5 == 0 or i == n:
            b.set(a, y, c, 'quartz_pillar' if white else 'stripped_mangrove_log')
            b.set(a, y+1, c, 'quartz_slab' if white else 'dark_oak_slab')
        else:
            b.set(a, y, c, 'diorite_wall' if white else 'mangrove_fence')


def _bridge(b, u, v, length, height=4, half=3, east=False, stone=True):
    """单跨拱桥，在中间通航孔上只落拱圈。两端桥脚落到河床。"""
    x, z = P(u, v)
    def point(i, j):
        return (x+i, z+j) if east else (x+j, z+i)
    r = length//2
    block = WHITE if stone else 'spruce_planks'
    stem = 'quartz' if stone else 'spruce'
    for i in range(-r, r+1):
        a, c = point(i, -half)
        A, C = point(i, half)
        k = round(height*(1-(i/r)**2))
        h = 68+k
        if abs(i) >= r-2 or (not stone and abs(i) in (r//2, r//2+1)):
            b.fill(a, 61, c, A, h-1, C, STONE if stone else 'dark_oak_log')
        elif stone:
            b.fill(a, h-1-int(3*(i/r)**4), c, A, h-1, C, 'polished_diorite')
        else:
            # 木桥两根通长承梁联结抬高的桥面，中央不添桥墩。
            for j in (1-half,half-1):
                p,q=point(i,j)
                b.set(p,h-1,q,'dark_oak_log[axis=x]' if east else 'dark_oak_log[axis=z]')
        b.fill(a, h, c, A, h, C, block)
        for j in [-half, half]:
            p, q = point(i,j)
            post = (i+r)%5 == 0 or abs(i)==r
            b.set(p, h+1, q, block if post else ('diorite_wall' if stone else 'spruce_fence'))
            if post:
                b.set(p, h+2, q, stem+'_slab')
    # 桥面外的两格是总装近岸整地带，过水孔两头须接到原河，勿在桥边成坝。
    a, c = point(-r+3, -half-2)
    A, C = point(r-3, half+2)
    b.water(min(a,A), min(c,C), max(a,A), max(c,C))


def _rock(b, u, v, h=10, r=5, y=69):
    """斧劈石峰。底大顶小，偏斜褶皱，留有石隙。"""
    x, z = P(u, v)
    rng = Random(x*719+z)
    mats = ('andesite', 'stone', 'tuff', 'mossy_cobblestone')
    for j in range(7):
        a = x + rng.randint(-r, r)
        c = z + rng.randint(-r, r)
        H = h if j==0 else rng.randint(max(2,h//3), h)
        R = rng.randint(1,max(2,r//2))
        drift = rng.choice((-1,1))
        for k in range(H):
            size = max(0, round(R*(.82+.28*cos(k*1.23)-.5*k/H)))
            mid=a+drift*(k//5)
            if k and k%5==0 and size==0:
                b.set(mid-drift,y+k,c,mats[(j+k//4)%3])
            for dx in range(-size, size+1):
                d = size-abs(dx)//2
                mat=mats[3 if k==H-1 and j%2 else (j+dx+k//4)%3]
                b.fill(mid+dx,y+k,c-d,mid+dx,y+k,c+d,mat)
                # 同簇山石落脚高低不同，按已经铺成的山坡逐列嵌入。
                if not k and y>69:
                    for z0 in range(c-d,c+d+1):
                        for y0 in range(y-1,68,-1):
                            if b.get(mid+dx,y0,z0) not in (None,'air'):
                                break
                            b.set(mid+dx,y0,z0,mat)


def _tree(b, u, v, kind='pine', y=69):
    """松冠按层起伏。柳条、花枝在碰到檐廊前收短，裁去无枝可依的叶片。"""
    x, z = P(u, v)
    rng = Random(x*953+z)
    pine = kind=='pine'
    h = rng.randint(13,18) if pine else rng.randint(8,12)
    wood = 'spruce' if pine else ('cherry' if kind=='flower' else 'oak')
    leaves = wood+'_leaves[persistent=true]'
    tree=B()
    tree.fill(x,y,z,x,y+h-1,z,wood+'_log')
    for j in range(5 if pine else 9):
        Y = y+h-2*j if pine else y+h-rng.randint(0,3)
        a,c = (x,z) if pine else (x+round(4*sin(j*2.4)),z+round(4*cos(j*2.4)))
        if not pine:
            tree.branch(x,Y-3,z,a,Y-1,c,wood+'_log')
        r = min(4,1+j) if pine else 3
        for i in range(-r,r+1):
            for k in range(-r,r+1):
                if hypot(i,k) > r+rng.random()*.6:
                    continue
                t = Y-rng.randrange(2)
                if kind=='willow' and hypot(i,k)>=r-.6 and rng.randrange(3)==0:
                    t=max(y+2,t-rng.randrange(3,8))
                for level in range(t,Y+1):
                    if tree.get(a+i,level,c+k) is None:
                        tree.set(a+i,level,c+k,leaves)
    tree.set(x,y+h,z,leaves)
    allowed={}
    todo=[(x,y,z)]
    while todo:
        p=todo.pop()
        state=tree.blocks.pop(p,None)
        if state is None:
            continue
        i,j,k=p
        if (i,k) not in allowed:
            # 禁止穿过整列瓦下的空格，包括房内和廊下的净空。
            allowed[i,k]=all(b.get(i,t,k) in (None,'air') for t in range(y,y+h+3))
        if not allowed[i,k]:
            continue
        b.set(i,j,k,state)
        todo.extend(((i+1,j,k),(i-1,j,k),(i,j+1,k),(i,j-1,k),(i,j,k+1),(i,j,k-1)))


def _bridge_arch(b, x, z, y, span=6):
    """样042-2桥坊宽二十尺。绢本29和水粉14均见二柱三楼，中央一楼高起。"""
    for s in (-1,1):
        a=x+span*s
        # 042-2桥上四处小方足。柱心距十二格，总外宽十三格，柱根不压桥面内侧。
        b.fill(a,y,z-1,a,y,z+1,WHITE)
        b.fill(a,y+1,z,a,y+2,z,'quartz_pillar')
        for d in (-1,1):
            b.set(a,y+1,z+d,'smooth_quartz_stairs[facing=%s]'%('north' if d>0 else 'south'))
        b.fill(a,y+3,z,a,y+7,z,'stripped_mangrove_log')
    b.fill(x-span,y+6,z,x+span,y+6,z,GREEN)
    b.fill(x-span,y+7,z,x+span,y+7,z,'cut_sandstone')
    for i in (-6,-4,-2,2,4,6):
        b.set(x+i,y+7,z,'blue_terracotta')
    for s in (-1,1):
        b.set(x+5*s,y+5,z,'dark_prismarine_stairs[facing=%s,half=top]'%('east' if s>0 else 'west'))
        for j in (-1,1):
            b.fill(x-span,y+6,z+j,x+span,y+6,z+j,'dark_prismarine_slab[type=top]')
            for i in range(-span,span+1):
                b.set(x+i,y+7,z+j,'blue_terracotta' if i%3==0 else 'cut_sandstone')
    # 额板在两次楼之间。仅沿用已核的南坊题，背面和北坊不补字。
    b.fill(x-1,y+8,z-1,x+1,y+10,z+1,'blue_terracotta')
    for s in (-1,1):
        b.fill(x+2*s,y+8,z,x+2*s,y+11,z,RED)
        for i in (-1,1):
            b.fill(x+2*s,y+8,z+i,x+2*s,y+10,z+i,'cut_sandstone')
    for mid,h,r in ((x-5,y+9,2),(x+5,y+9,2),(x,y+13,3)):
        # 各楼檐枋独立。最外格以半砖略提四角，歇山小顶收金脊。
        b.fill(mid-r,h-1,z-1,mid+r,h-1,z+1,'cyan_terracotta')
        for i in (-1,1):
            for dx in range(1-r,r):
                b.set(mid+dx,h-1,z+i,RED if dx%2 else 'prismarine_bricks')
                if dx%2==0:
                    b.set(mid+dx,h-1,z+2*i,'sandstone_stairs[facing=%s,half=top]'%
                          ('north' if i>0 else 'south'))
            b.fill(mid-r,h,z+i,mid+r,h,z+i,'cut_sandstone')
            b.fill(mid-r,h,z+i*2,mid+r,h,z+i*2,'cut_sandstone_slab')
            for j in (-r,r):
                b.set(mid+j,h,z+i*2,'cut_sandstone')
                b.set(mid+j,h+1,z+i*2,'cut_sandstone_slab')
                b.set(mid+j,h-1,z+i,'chiseled_sandstone')
        b.fill(mid-r,h,z,mid+r,h,z,'cut_sandstone')
        b.fill(mid-r+1,h+1,z,mid+r-1,h+1,z,'yellow_terracotta')
        for j in (1-r,r-1):b.set(mid+j,h+2,z,'cut_sandstone_slab')
    b.fill(x-2,y+11,z,x+2,y+11,z,GREEN)


def _huabiao(b, u, v):
    """卷571页16、17。每米二格，通高约八米，柱围316厘米，八方座高124厘米。"""
    x,z=P(u,v)
    # 两格径的柱心向坪内让半格。移存照低栏不据以补原址。
    s=1 if x<340 else -1
    d=1 if z<916 else -1
    into,back=('east','west') if s>0 else ('west','east')
    near,far=('south','north') if d>0 else ('north','south')
    # 旧照下盘外有平石。露一格石边，随二格柱心对中，北沿不切坡脚。
    b.fill(x-2*s,68,z-2*d,x+3*s,68,z+3*d,'polished_diorite')
    # 上下枋凸出，中腰内收。削角座顶与上方承露盘均收成八边。
    for i in range(-1,3):
        for j in range(-1,3):
            if i not in (0,1) and j not in (0,1):continue
            a=x+s*i;c=z+d*j
            if i in (0,1) and j in (0,1):
                b.set(a,69,c,'quartz_bricks')
                b.set(a,70,c,'chiseled_quartz_block')
                b.set(a,71,c,WHITE)
                b.fill(a,72,c,a,81,c,'quartz_pillar')
                b.set(a,82,c,'chiseled_quartz_block')
            else:
                face=into if i<0 else back if i>1 else near if j<0 else far
                b.set(a,69,c,f'quartz_stairs[facing={face}]')
                b.set(a,70,c,f'quartz_stairs[facing={face},half=top]')
                b.set(a,71,c,'smooth_quartz_slab')
                b.set(a,82,c,'smooth_quartz_slab[type=top]')
    # 卷152页79与卷571页17。中段粗龙身斜绕，上下云气。用阶角表现阴线，不加粗柱径。
    coil=((0,1,into),(1,1,far),(1,0,back),(0,0,near))
    lower,upper=('left','right') if s*d>0 else ('right','left')
    for h in range(10):
        if 2<=h<=7:
            i,j,f=coil[h%4]
            b.set(x+s*i,72+h,z+d*j,f'polished_diorite_stairs[facing={f},shape=inner_{lower}]')
            i,j,_=coil[(h+1)%4]
            f=coil[(h+2)%4][2]
            b.set(x+s*i,72+h,z+d*j,f'polished_diorite_stairs[facing={f},half=top,shape=inner_{upper}]')
        else:
            for i,j,_ in coil[h%2::2]:
                b.set(x+s*i,72+h,z+d*j,'chiseled_quartz_block')
    # 旧照大云头上耸、有透眼，小端平伸微翘。依绢本将大端与顶兽向中，逐根朝向推拟。
    b.set(x-s,79,z,'smooth_quartz_slab[type=top]')
    b.set(x-s,80,z,f'quartz_stairs[facing={into}]')
    b.set(x-2*s,80,z,f'quartz_stairs[facing={back}]')
    b.set(x+2*s,79,z,'smooth_quartz_slab[type=top]')
    b.set(x+3*s,79,z,'quartz_slab[type=top]')
    b.set(x+3*s,80,z,'chiseled_quartz_block')
    # 云板内端一眼，透至背面，避免旧式板中实心。
    b.set(x+2*s,81,z,'smooth_quartz_slab')
    b.set(x+3*s,81,z,f'quartz_stairs[facing={back}]')
    # 顶兽踞伏，前胸上起，口鼻向内探出，尾收回盘边。
    b.set(x,83,z+d,f'quartz_stairs[facing={far}]')
    b.set(x,83,z,'chiseled_quartz_block')
    b.set(x+s,83,z,f'polished_diorite_stairs[facing={back}]')
    b.set(x,84,z,f'quartz_stairs[facing={back}]')
    b.set(x+s,84,z,'quartz_slab')


def _qilin(b,x,z):
    """样035-1、卷571页18、卷152页80。身174厘米、座98厘米，正面朝南推定。"""
    # 以两次券间距反算，纵长四格、横三格。上下莲瓣与座腰分层，正中垂角稍低。
    for i in (-1,0,1):
        for j in (-1,0,1,2):
            if i==0 and j in (0,1):
                b.fill(x,69,z+j,x,70,z+j,'chiseled_quartz_block')
                continue
            face='north' if j==2 else 'south' if j==-1 else 'east' if i<0 else 'west'
            b.set(x+i,69,z+j,f'quartz_stairs[facing={face}]')
            b.set(x+i,70,z+j,f'quartz_stairs[facing={face},half=top]')
    # 承盘前沿三角垂巾，中央下垂一层，背面不照抄。
    b.set(x,70,z+2,'chiseled_quartz_block')
    b.set(x,69,z+2,'polished_diorite_stairs[facing=north,half=top]')
    # 足间小圆饰据正面照，不判雌雄。屈后腿，腹下留透，前腿直立承肩。
    b.set(x,71,z+2,'polished_diorite_slab')
    for s in (-1,1):
        face='west' if s>0 else 'east'
        side='east' if s>0 else 'west'
        b.set(x+s,71,z-1,'quartz_stairs[facing=north]')
        b.set(x+s,72,z-1,f'polished_diorite_stairs[facing={face}]')
        b.set(x+s,72,z,f'quartz_stairs[facing={face},half=top]')
        b.set(x+s,71,z+1,'diorite_wall')
        b.set(x+s,72,z+1,f'quartz_stairs[facing={face}]')
        b.set(x+s,73,z+1,f'stone_button[face=wall,facing={side}]')
    # 尾伏背后，前胸从二足间上收。肩部团纹仅取浅色对比。
    b.set(x,71,z-1,'chiseled_quartz_block')
    b.set(x,71,z+1,'quartz_slab[type=top]')
    b.set(x,72,z-1,'quartz_stairs[facing=south]')
    b.fill(x,72,z,x,72,z+1,WHITE)
    # 项上鬃角后扫。上下颌分开半格，保留两侧眼位。
    b.set(x,73,z-1,'quartz_slab')
    b.set(x,73,z,'quartz_stairs[facing=south]')
    b.set(x,73,z+1,'chiseled_quartz_block')
    b.set(x,72,z+2,'quartz_slab[type=top]')
    b.set(x,73,z+2,'quartz_stairs[facing=north,half=top]')
    b.set(x,74,z,'polished_diorite_slab')


def _paifang_stay(b,x,z,dx,dz,foot,head):
    """绢本十七的斜戗，杆脚距柱四格，内收至枋下。相邻阶板上下咬接。"""
    face=('west' if dx>0 else 'east') if dx else ('north' if dz>0 else 'south')
    for k in range(3):
        i=4-k;y=foot+2*k
        a=x+dx*i;c=z+dz*i
        b.set(a,y,c,'stripped_mangrove_log')
        b.set(a,y+1,c,f'mangrove_stairs[facing={face}]')
        b.set(a-dx,y+1,c-dz,'mangrove_slab[type=top]')
    b.fill(x+dx,foot+6,z+dz,x+dx,head,z+dz,'stripped_mangrove_log')


def _glazed_front(b,x,z):
    """035-1 南端混画立面，图23校比例，绢本17校柱色、戗杆与通台。"""
    # 图23三坊底下有通长台线。绢本各门前分三道阶，背面落步照南面推。
    b.fill(x-32,69,z-4,x+32,69,z+4,'polished_diorite')
    for t in (-1,1):
        b.fill(x-32,69,z+4*t,x+32,69,z+4*t,WHITE)
    for i in (-19,0,19):
        a=x+i
        w=5 if i else 6
        h=78 if i else 79
        b.fill(a-w+2,69,z-4,a+w-2,69,z+4,'smooth_stone')
        for t in (-1,1):
            face='north' if t==1 else 'south'
            b.fill(a-w+2,69,z+t*5,a+w-2,69,z+t*5,f'quartz_stairs[facing={face}]')
            for s in (-1,1):
                b.set(a+s*(w-1),69,z+t*5,'quartz_slab')
        for s in (-1,1):
            q=a+s*w
            face='east' if s>0 else 'west'
            b.fill(q,70,z,q,h,z,RED)
            for t in (-1,1):
                # 斜戗脚落台边，沿前后推对称，不穿入三道阶。
                _paifang_stay(b,q,z,0,t,70,h-1)
            # 图23柱身通高，露明上段素直。柱顶二重板、莲座和兽另分层。
            b.fill(q,h,z,q,h+7,z,GREEN)
            for j in (0,2,7):b.set(q,h+j,z,'chiseled_sandstone')
            # 夹杆顶端各一柱帽，柱兽向本门相对。线图与绢本不尽相同。
            b.fill(q,h+8,z,q,h+9,z,'chiseled_sandstone')
            for t in (-1,1):
                b.set(q,h+9,z+t,'cut_sandstone_slab[type=top]')
            b.set(q,h+10,z,'yellow_terracotta')
            b.set(q,h+11,z,f'sandstone_stairs[facing={face}]')
            inward='west' if s>0 else 'east'
            b.set(q-s,h+11,z,f'sandstone_stairs[facing={inward}]')
            b.set(q-s,h+10,z,'cut_sandstone_slab[type=top]')
        # 双枋夹短立柱。中坊留匾，两旁依图23作空档。无另加的两面题字。
        for j in (0,2):
            b.fill(a-w+1,h+j,z,a+w-1,h+j,z,'cyan_terracotta')
            for k in (-w+1,-2,2,w-1):
                b.set(a+k,h+j,z,'blue_terracotta')
            b.set(a,h+j,z,'cut_sandstone')
        for k in range(1-w,w,2):
            b.set(a+k,h+1,z,'warped_fence')
        for s in (-1,1):
            b.fill(a+s*2,h+3,z,a+s*2,h+5,z,GREEN)
            if i:
                # 双竖料分在透口两旁，移开旧栏芯，中间三格全透。
                b.fill(a+s*3,h+3,z,a+s*3,h+5,z,'warped_fence')
            else:
                for t in (-1,1):b.set(a+s*2,h+5,z+t,'cut_sandstone_slab[type=top]')
        if not i:
            # 图23外框宽约中跨三分之一，双边。绢本蓝地黄边，仍用三格原额面。
            # 上下小枋在正身一皮内收口，仰看不挡正背两面文字。
            b.fill(a-1,h+3,z,a+1,h+5,z,'blue_terracotta')
            for j in (-2,2):
                b.set(a+j,h+3,z,'chiseled_sandstone')
                b.set(a+j,h+4,z,'yellow_terracotta')
                b.set(a+j,h+5,z,'chiseled_sandstone')
            b.fill(a-1,h+2,z,a+1,h+2,z,'cut_sandstone')
        # 图23每门枋下两朵如意牙，约占门净跨四分之一。内外肩下均留通道。
        for t in (-1,1):
            face='east' if t>0 else 'west'
            b.set(a+t*(w-1),h-2,z,f'sandstone_stairs[facing={face},half=top]')
            b.set(a+t*(w-1),h-1,z,'chiseled_sandstone')
            b.set(a+t*(w-2),h-1,z,f'sandstone_stairs[facing={face},half=top]')
            if not i:b.set(a+t*(w-3),h-1,z,'cut_sandstone_slab[type=top]')
        b.fill(a-3,h+6,z,a+3,h+6,z,'cut_sandstone')
        r=3 if i else 4
        for k in (-r+1,-1,1,r-1):
            b.fill(a+k,h+7,z-1,a+k,h+7,z+1,'cyan_terracotta')
            b.set(a+k,h+7,z,'chiseled_sandstone')
        for t in (-1,1):
            face='north' if t>0 else 'south'
            b.fill(a-3,h+6,z+t,a+3,h+6,z+t,'cut_sandstone_slab[type=top]')
            for k in (-r+1,-1,1,r-1):
                b.set(a+k,h+7,z+t,f'dark_prismarine_stairs[facing={face},half=top]')
        # 图23图左和中坊正脊上有火焰宝珠，右坊平脊。取画左为西，待考。
        b.fill(a-r,h+8,z-1,a+r,h+8,z+1,'cut_sandstone')
        for t in (-1,1):
            b.fill(a-r,h+8,z+t*2,a+r,h+8,z+t*2,'cut_sandstone_slab')
            b.fill(a-r+1,h+9,z+t,a+r-1,h+9,z+t,'cut_sandstone_slab')
            for s in (-1,1):
                b.set(a+r*s,h+8,z+2*t,'cut_sandstone')
                b.set(a+r*s,h+9,z+2*t,'cut_sandstone_slab')
        b.fill(a-2,h+9,z,a+2,h+9,z,'yellow_terracotta')
        for k in (-2,2):b.set(a+k,h+10,z,'cut_sandstone_slab')
        if i<=0:
            b.set(a,h+10,z,'chiseled_sandstone')
            b.set(a,h+11,z,'sandstone_wall')
    # 卷2图23（卷0页85著录牌楼准样为035-10）四段夹墙各有束腰座、四角叶和四出花。绢本校色，残墙照校檐下挑口。
    for s in (-1,1):
        for k in (10,28):
            a=x+k*s
            b.fill(a-3,70,z,a+3,70,z,'quartz_bricks')
            b.fill(a-3,71,z,a+3,71,z,'chiseled_quartz_block')
            b.fill(a-3,72,z,a+3,75,z,'orange_terracotta')
            b.fill(a-3,76,z,a+3,76,z,'cyan_terracotta')
            b.fill(a-3,77,z-1,a+3,77,z+1,'cut_sandstone_slab')
            b.fill(a-3,77,z,a+3,77,z,'cut_sandstone')
            b.fill(a-3,78,z,a+3,78,z,'cut_sandstone_slab')
            for y in (73,74):
                b.set(a,y,z,'chiseled_sandstone')
            for j in (-3,3):
                b.set(a+j,78,z,'chiseled_sandstone')
            for t in (-1,1):
                face='north' if t>0 else 'south'
                b.fill(a-3,70,z+t,a+3,70,z+t,f'quartz_stairs[facing={face}]')
                b.fill(a-3,71,z+t,a+3,71,z+t,f'quartz_stairs[facing={face},half=top]')
                # 图23与原址残墙，檐口正身之下单出一列承托，间缝内收。
                for j in (-2,0,2):
                    b.set(a+j,76,z+t,'cut_sandstone_slab[type=top]')
                # 上下瓣挑半格，左右瓣内削，四角不与当心相连。
                b.set(a,72,z+t,'dark_prismarine_slab[type=top]')
                b.set(a,75,z+t,'dark_prismarine_slab')
                b.set(a,73,z+t,f'sandstone_stairs[facing={face},half=top]')
                b.set(a,74,z+t,f'sandstone_stairs[facing={face}]')
                for j in (-1,1):
                    b.set(a+j,73,z+t,f'dark_prismarine_stairs[facing={face},half=top]')
                    b.set(a+j,74,z+t,f'dark_prismarine_stairs[facing={face}]')
                    b.set(a+j*3,72,z+t,f'dark_prismarine_stairs[facing={face}]')
                    b.set(a+j*3,75,z+t,f'dark_prismarine_stairs[facing={face},half=top]')
                for j in (-3,-1,1,3):
                    b.set(a+j,76,z,'chiseled_sandstone')
                    b.set(a+j,76,z+t,f'dark_prismarine_stairs[facing={face},half=top]')
    b.plaque(x,83,z-1,'燕翼長詒',facing='north')
    b.plaque(x,83,z+1,'鴻慈永祜')


def _stele_pavilion(b,s):
    """准底八方座朝南出阶，绢本可分辨红隔扇之外围了一匝檐柱。"""
    from timber import _polygon
    x,z=P(149+16*s,422)
    post='stripped_mangrove_log'
    def layer(r):
        # 正面可留两根角柱和当心格扇。斜面按方格折线近似。
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                if abs(i)+abs(j)>r+round(.4142*r):continue
                if max(abs(i),abs(j))==r or abs(i)+abs(j)==r+round(.4142*r):
                    yield i,j
    # 殿前月台以外独立的八方石台。准底只见一处小阶，向南。
    for u,v,edge in _polygon(8,6)[1]:
        b.set(x+u,69,z+v,SILL if edge else 'stone_bricks')
    for i in range(-3,4):
        b.set(x+i,69,z+8,'quartz_slab' if abs(i)==3 else 'quartz_stairs[facing=north]')
    # 绢本17及御製圆明园诗卷二第33页。沿八方石台立浅色矮栏，
    # 留南阶。柱外侧出一格。栏身、柱头与踏跺侧石一同转折。
    for i,j in sorted(layer(7)):
        if j==7 and abs(i)<=2:
            continue
        a,c=x+i,z+j
        corner=sorted((abs(i),abs(j)))==[3,7]
        b.set(a,69,c,'polished_diorite')
        if corner:
            b.set(a,70,c,'quartz_pillar')
            b.set(a,71,c,'smooth_quartz_slab')
        else:
            b.set(a,70,c,'chiseled_quartz_block' if not i*j or abs(i)==abs(j) else WHITE)
    for i in (-3,3):
        b.set(x+i,69,z+8,'polished_diorite')
        b.set(x+i,70,z+8,'smooth_quartz_slab')
    for i,j in _polygon(8,6)[0]:
        a,c=x+i,z+j
        b.set(a,70,c,'polished_diorite')
        b.fill(a,71,c,a,76,c,post)
        b.set(a,77,c,'chiseled_sandstone')
    # 内圈八扇面，正中两扇开启，门前檐柱间净三格。
    pane=set(layer(4))
    # 转角两肩各接一段棂条，闭合斜窗与角柱之间的缝，留出内外两侧环行道。
    for i in (-1,1):
        for j in (-1,1):pane.update(((i*3,j*4),(i*4,j*3)))
    for i,j in sorted(pane):
        a,c=x+i,z+j
        b.set(a,76,c,'dark_oak_planks')
        if j==4 and abs(i)<2:continue
        if sorted([abs(i),abs(j)])==[2,4]:
            b.fill(a,70,c,a,75,c,post)
        else:
            b.set(a,70,c,GREEN)
            # 侧窗下为青绿槛墙，与南面红裙板区分。
            b.set(a,71,c,GREEN if j!=4 else 'mangrove_planks')
            b.fill(a,72,c,a,74,c,'mangrove_fence')
            b.set(a,75,c,RED)
    for i in (-2,2):
        b.fill(x+i,70,z+3,x+i,71,z+3,'mangrove_planks')
        b.fill(x+i,72,z+3,x+i,74,z+3,'mangrove_fence')
        b.set(x+i,75,z+3,RED)
    # 下檐收向鼓座，八角起翘。上层为彩枋与攒尖顶，不造上人层。
    # 绢本下檐青蓝枋中有浅色枋心。檐柱上承起八面，
    # 在出角处补入斜向折枋的接头，柱与格扇之间仍通。
    for i,j in layer(6):
        b.set(x+i,77,z+j,'blue_terracotta' if abs(i)!=2 and abs(j)!=2 else GREEN)
        if i*j==0 or abs(i)==abs(j):
            b.set(x+i,77,z+j,'cut_sandstone')
    for k in (-1,1):
        for t in (-1,1):
            for m,n in ((2,6),(6,2)):
                a,c=x+k*m,z+t*n
                b.set(a,77,c,'chiseled_sandstone')
                b.set(a+(k if m==6 else 0),77,c+(t if n==6 else 0),GREEN)
            for m,n in ((2,5),(3,4),(4,3),(5,2)):
                b.set(x+k*m,77,z+t*n,GREEN)
    for i,j,k,ridge in _polygon(8,6)[2]:
        if max(abs(i),abs(j))<4 and abs(i)+abs(j)<6:continue
        a,c=x+i,z+j
        y=79+min(2,k//2)
        b.set(a,78,c,'dark_oak_planks')
        b.set(a,y-1,c,GREEN if y==79 else 'cut_sandstone')
        b.set(a,y,c,('yellow_terracotta' if ridge else 'cut_sandstone') if k%2 else 'cut_sandstone_slab')
    # 两檐之间，八面各有一道红边浅心，转角朱柱。
    # 斜向以短折线围实。只示枋心，未见匾文，不添字或楼板。
    for i,j in layer(4):
        a,c=x+i,z+j
        b.fill(a,79,c,a,84,c,GREEN)
        u,v=sorted((abs(i),abs(j)))
        corner=(u,v)==(2,4)
        mid=not u or u==v
        b.set(a,82,c,post if corner else 'smooth_sandstone' if mid else 'blue_terracotta')
        b.set(a,83,c,RED if corner else 'blue_terracotta' if mid else 'cyan_terracotta')
        if corner:b.set(a,81,c,post)
    for k in (-1,1):
        for t in (-1,1):
            for m,n in ((3,4),(4,3)):
                b.fill(x+k*m,80,z+t*n,x+k*m,84,z+t*n,GREEN)
                b.set(x+k*m,82,z+t*n,'blue_terracotta')
                b.set(x+k*m,83,z+t*n,'cyan_terracotta')
    for i,j,k,ridge in _polygon(8,4)[2]:
        y=85+k//2
        a,c=x+i,z+j
        b.set(a,y-1,c,GREEN if y==85 else OAK)
        b.set(a,y,c,('yellow_terracotta' if ridge else 'cut_sandstone') if k%2 else 'cut_sandstone_slab')
    b.set(x,90,z,'chiseled_sandstone')
    b.set(x,91,z,'sandstone_wall')
    b.set(x,92,z,'gold_block')
    b.set(x,93,z,'cut_sandstone_slab')
    # 碑记有满汉文，正文、行款及首座雕法缺少能逐字比对的拓本。
    b.fill(x-2,70,z-1,x+2,70,z+1,'polished_diorite')
    b.fill(x-1,71,z-1,x+1,71,z+1,'chiseled_quartz_block')
    for t in (-1,1):
        b.fill(x+t*2,71,z-1,x+t*2,71,z+1,'quartz_stairs[facing='+('west' if t>0 else 'east')+',half=top]')
        b.set(x+t*2,72,z,'smooth_quartz_slab')
    b.fill(x-1,72,z,x+1,78,z,'polished_diorite')
    b.fill(x-1,79,z,x+1,79,z,'chiseled_quartz_block')
    b.set(x,80,z,WHITE)
    for i in (-1,1):
        b.set(x+i,80,z,'quartz_slab')
    b.fill(x-4,81,z,x+4,81,z,'dark_oak_log[axis=x]')
    b.fill(x,81,z-4,x,81,z+4,'dark_oak_log[axis=z]')
    for t in (-1,1):
        b.set(x,80,z+2*t,'lantern[hanging=true]')


def _wing_fittings(b,x,z,s,cols):
    """035-7-3 图22。由前至后分五供桌、宴桌、供案、宝椅和后案。"""
    # 以东殿为例，前檐 X=415，后墙 X=433。图22后金柱距墙约四格。
    # 正中后墙在地盘上无穿门，不沿用通用殿的前后对开门。
    rear=x+9*s
    b.fill(rear,72,z-18,rear,79,z+18,RED)
    b.fill(rear,72,z-18,rear,72,z+18,'stone_bricks')
    a=x+5*s
    for i in cols:
        b.fill(a,72,z+i,a,80,z+i,'stripped_mangrove_log')
        b.set(a,72,z+i,'polished_diorite')
    if s>0:
        # 图签「添安飞罩」「添安隔断」取东侧修缮设计，不据此给西侧也加一套。
        b.fill(a,78,z-18,a,79,z+18,OAK)
        for i in cols[1:-1]:
            b.fill(a+1,72,z+i,rear-1,73,z+i,'mangrove_planks')
            b.fill(a+1,74,z+i,rear-1,77,z+i,'dark_oak_fence')
            b.fill(a+1,78,z+i,rear-1,78,z+i,'dark_oak_log[axis=x]')
        for lo,hi in zip(cols,cols[1:]):
            b.fill(a,77,z+lo+1,a,77,z+hi-1,'dark_oak_fence')
            for j,d in ((lo,1),(hi,-1)):
                b.fill(a,75,z+j+d,a,76,z+j+d,'dark_oak_fence')
                b.set(a,76,z+j+2*d,'dark_oak_stairs[half=top,facing=%s]'%(
                    'north' if d>0 else 'south'))
    # 图22地平签指后金柱内侧。四寸约0.256格，取半砖向上舍入，
    # 东殿后部随地平抬案，西侧缺修缮依据，保持通行地面与后金柱间的空档。
    if s>0:
        for l,r in zip(cols,cols[1:]):
            b.fill(a+1,72,z+l+1,a+2,72,z+r-1,'dark_oak_slab')
    # 两殿檐柱均向内庭，后金柱接入顶隔下的纵枋，十字承托收于各柱头。
    b.fill(a,79,z-18,a,79,z+18,'stripped_mangrove_log[axis=z]')
    for i in cols[1:-1]:
        q=z+i
        b.set(a,79,q,'chiseled_sandstone')
        for k in (-1,1):
            b.set(a,78,q+k,'dark_prismarine_stairs[half=top,facing=%s]'%(
                'north' if k>0 else 'south'))
        b.set(a-s,79,q,'dark_oak_stairs[half=top,facing=%s]'%('east' if s>0 else 'west'))
        b.set(x-9*s,79,q,GREEN)
        for k in (-1,1):
            b.set(x-9*s,78,q+k,'dark_prismarine_stairs[half=top,facing=%s]'%(
                'north' if k>0 else 'south'))
    for i in (-15,-8,0,8,15):
        q=z+i
        # 后供案五尺、深一尺八寸，约三格乘一格。案前矮台与前部留出分隔。
        legs=x+7*s
        for j in (-1,1):
            b.set(legs,72,q+j,'dark_oak_fence')
            if s>0:b.set(legs,73,q+j,'stripped_dark_oak_log')
        if s>0:
            b.fill(legs,74,q-1,legs,74,q+1,'dark_oak_slab')
            b.set(x+6*s,72,q,'mangrove_planks')
        else:
            b.fill(legs,73,q-1,legs,73,q+1,'dark_oak_slab[type=top]')
            b.set(x+6*s,72,q,'mangrove_slab')
            for j in (-1,1):
                b.set(legs,73,q+j,'dark_oak_stairs[half=top,facing=%s]'%(
                    'north' if j<0 else 'south'))
        # 宝椅深三尺三寸折两格。椅背、两扶手用木骨示意。
        b.fill(x+2*s,72,q-1,x+2*s,72,q+1,'mangrove_planks')
        b.fill(x+3*s,72,q-1,x+3*s,72,q+1,'dark_oak_stairs[facing=%s]'%(
               'east' if s>0 else 'west'))
        b.fill(x+3*s,73,q-1,x+3*s,73,q+1,'dark_oak_planks')
        for j in (-1,1):
            b.set(x+3*s,74,q+j,'dark_oak_slab')
            b.set(x+2*s,73,q+j,'dark_oak_stairs[facing=%s]'%('east' if s>0 else 'west'))
        b.set(x+3*s,74,q,'chiseled_sandstone')
        # 供案六尺二寸乘四尺七寸，高二尺八寸。取四乘三格，台面高两格。
        for k in (-1,1):
            for j in (-2,1):
                b.set(x+s*k,72,q+j,'dark_oak_fence')
        b.fill(x-s,73,q-2,x+s,73,q+1,'dark_oak_slab[type=top]')
        # 上半砖板端收作倒挂牙头，压在四只足上。
        for k in (-1,1):
            for j in (-2,1):
                b.set(x+s*k,73,q+j,'dark_oak_stairs[half=top,facing=%s]'%(
                    'north' if j<0 else 'south'))
        # 宴桌面阔四尺、深一尺八寸五分、高一尺九寸五分。
        b.set(x-2*s,72,q,'air')
        for j in (-1,1):
            b.set(x-2*s,72,q+j,'dark_oak_fence')
        b.fill(x-2*s,73,q-1,x-2*s,73,q+1,'mangrove_slab')
    # 只取图中部的一架五供桌，入口后两侧可以绕行。
    # 明间五供桌独在宴桌之前，图22深一尺二寸。台面高一格，形制未详。
    b.fill(x-3*s,72,z-2,x-3*s,72,z+2,'dark_oak_planks')
    for j in (-2,2):b.set(x-3*s,72,z+j,'stripped_mangrove_log')
    for j in (-2,-1,0,1,2):
        b.set(x-3*s,73,z+j,'cauldron' if j==0 else 'flower_pot' if abs(j)==2 else 'red_candle')
    _wing_screen(b,x,z,s,cols)


def _wing_screen(b,x,z,s,cols):
    """035-7-3 以通进深、金柱和顶隔分出前廊、堂心和后檐五间。"""
    # 柱中进深18格，前廊3格。图签地皮至顶隔14尺8寸，折9.47格。
    # 上半砖底在脚上9.5格，原横梁下露。前檐柱至门窗之间不封顶隔。
    rear=x+9*s
    front=x-6*s
    b.fill(front+s,81,z-18,rear-s,81,z+18,'spruce_slab[type=top]')
    for i in cols[1:-1]:
        b.fill(front,80,z+i,rear,80,z+i,'stripped_mangrove_log[axis=x]')
    # 地盘最前一线分五间，明间中启，逐间槛窗上分横披。
    for l,r in zip(cols,cols[1:]):
        for j in range(l+1,r):
            q=z+j
            b.set(front,79,q,'stripped_mangrove_log[axis=z]')
            b.set(front,78,q,'mangrove_fence')
            b.set(front,77,q,'stripped_mangrove_log[axis=z]')
            if abs(j)<3:continue
            if abs(j)==3:
                b.fill(front,72,q,front+s,76,q,'mangrove_planks')
                b.fill(front,74,q,front+s,76,q,'mangrove_fence')
                continue
            b.set(front,72,q,'dark_prismarine')
            b.set(front,73,q,'mangrove_planks')
            b.set(front,74,q,'stripped_mangrove_log[axis=z]')
            mat='stripped_mangrove_log' if j==(l+r)//2 else 'white_stained_glass_pane'
            b.fill(front,75,q,front,76,q,mat)
        # 图22贴后墙五条带轴头，轴下只留空幅，不能据此分配奉祀名位。
        if s>0:
            a=rear-1
            b.fill(a,72,z+l+1,a,72,z+r-1,'dark_oak_slab')
            b.fill(a,75,z+l+1,a,75,z+r-1,'stripped_dark_oak_log[axis=z]')
            b.fill(a,76,z+l+2,a,78,z+r-2,'brown_terracotta')
            b.fill(a,79,z+l+1,a,79,z+r-1,'stripped_dark_oak_log[axis=z]')
            # 两尽间另有一尺深窄案贴后供案，图22右签面宽七尺。高度无注。
            if l==cols[0] or r==cols[-1]:
                mid=z+(15 if l>0 else -15)
                for j in (-2,2):
                    b.fill(a,72,mid+j,a,73,mid+j,'stripped_dark_oak_log')
                b.fill(a,74,mid-2,a,74,mid+2,'mangrove_slab')


def _memorial_wing(b,s):
    """035-1 与东配殿地盘图22。单一正中踏跺，后檐至内垣之间留夹道。"""
    from timber import _Frame,_facade,_post,_brackets,_roof
    u=149+21*s
    x,z=P(u,429.5)
    # 通面阔59尺、深约28.6尺。台心自筑，木构只从地坪起，不向殿背出阶。
    b.fill(x-10,69,z-20,x+10,70,z+20,STONE)
    for j in (-10,10):
        b.fill(x+j,70,z-20,x+j,70,z+20,'smooth_sandstone')
    b.fill(x-10,71,z-20,x+10,71,z+20,'smooth_sandstone')
    b.fill(x-9,71,z-19,x+9,71,z+19,SILL)
    # 035-7-3 明三间十三尺，尽间十尺，格宽依次为 7、8、8、8、7。
    # 前檐、门窗、后金柱上下对缝。沿用殿式斗栱与屋面，不让通用殿式再开后门。
    cols=(-19,-12,-4,4,12,19)
    t=_Frame(b,x,z,'w' if s>0 else 'e')
    beam='stripped_mangrove_log'
    for i in (-19,19):
        t.f(i,72,-9,i,72,6,STONE)
        t.f(i,73,-9,i,79,6,'white_terracotta')
        # 山墙仅随图22前檐、下槛、后金柱和后檐四道构架。
        # 原等分为六格的两根示意柱与后设金柱重出。四道柱线在下文各立一次。
    _facade(t,cols,6,72,81,2,'temple',False)
    for j,face in ((-9,-1),(9,1)):
        t.f(-19,79,j,19,79,j,GREEN)
        t.f(-19,80,j,19,80,j,t.beam(beam))
        for i in cols:_post(t,i,j,72,81,RED,'smooth_sandstone',GREEN)
        _brackets(t,cols,j,face,72,81,'temple',2)
    for i in cols:t.f(i,80,-9,i,80,9,t.beam(beam,1))
    _roof(t,81,39,19,2,'xie','yellow','temple',cols)
    # 图22阶外宽约为檐柱通面阔的四分之一。两边垂带各一格，中净七格。
    face='east' if s>0 else 'west'
    for j in range(3):
        a=x-s*(11+j)
        y=71-j
        if y>69:b.fill(a,69,z-4,a,y-1,z+4,STONE)
        b.fill(a,y,z-3,a,y,z+3,f'stone_brick_stairs[facing={face}]')
        for t in (-4,4):
            b.set(a,y,z+t,'smooth_sandstone')
    # 绢本十七的西配殿山花，暖色三角下沿有红色小三角，两坡及垂脊仍从原制。
    # 水粉十九也见两殿山花的中心红色。只取形色，东侧作对称比拟。
    for end in (-1,1):
        v=z+17*end
        b.fill(x-3,83,v,x+3,83,v,'cut_sandstone')
        b.fill(x-1,84,v,x+1,84,v,'cut_sandstone')
        b.fill(x-1,83,v,x+1,83,v,RED)
        b.set(x,84,v,RED)
        b.set(x,83,v,'chiseled_sandstone')
    _wing_fittings(b,x,z,s,cols)
    _burner(b,x-4*s,599,s)


def _burner(b,x,z,s):
    """035-1 方台，靠中轴一面弧形记号。阶座、炉身与盖顶分层表达。"""
    # 035-1 两座外方与内框约 7 比 5。框内弧记号深入约一格，
    # 弧槽收肩，最深两格。不据符号开出三格深、可走入的炉膛。
    b.fill(x-3,69,z-3,x+3,69,z+3,'smooth_stone')
    for i in (-1,1):
        b.fill(x+3*i,69,z-3,x+3*i,69,z+3,'polished_diorite')
        b.fill(x-3,69,z+3*i,x+3,69,z+3*i,'polished_diorite')
        for j in (-1,1):
            b.set(x+3*i,69,z+3*j,'chiseled_quartz_block')
    b.fill(x-2,70,z-2,x+2,70,z+2,'cut_sandstone')
    b.fill(x-2,71,z-2,x+2,74,z+2,'yellow_terracotta')
    a=x-2*s
    b.fill(a,71,z-1,x,73,z+1,'polished_blackstone_bricks')
    b.fill(a,71,z-1,a,72,z+1,'air')
    b.fill(a,71,z,a+s,73,z,'air')
    b.fill(a,70,z-1,a,70,z+1,'polished_blackstone')
    b.set(a+s,70,z,'polished_blackstone')
    b.fill(a-s,70,z-1,a-s,70,z+1,'smooth_sandstone_slab')
    # 平座与炉身间留一层收分，炉口两侧和背面取半砖示意腰线。
    for i in (-1,1):
        b.set(x+3*s,70,z+i,'cut_sandstone_slab')
        for j in range(-2,3):
            b.set(x+j,70,z+3*i,'cut_sandstone_slab')
    b.set(x+3*s,70,z,'cut_sandstone_slab')
    for i in (-1,1):
        b.set(a,73,z+i,'sandstone_stairs[half=top,facing=%s]'%('north' if i<0 else 'south'))
        for j in (-1,1):
            b.fill(x+2*j,71,z+2*i,x+2*j,74,z+2*i,'cut_sandstone')
        b.set(x,72,z+2*i,'chiseled_sandstone')
        b.set(a,74,z+i,'chiseled_sandstone')
    b.set(a,74,z,'smooth_sandstone')
    # 无上部实测，沿用单檐黄瓦概括。托檐出跳，四角微扬。
    b.fill(x-2,75,z-2,x+2,75,z+2,GREEN)
    for k in (-2,0,2):
        b.fill(x+k,75,z-3,x+k,75,z+3,GREEN)
        b.fill(x-3,75,z+k,x+3,75,z+k,GREEN)
    b.fill(x-1,76,z-1,x+1,76,z+1,'cut_sandstone')
    for i in range(-3,4):
        for j in range(-3,4):
            r=max(abs(i),abs(j))
            h=76+(3-r)//2
            b.set(x+i,h,z+j,'cut_sandstone' if r<3 else 'cut_sandstone_slab')
            if r==2:
                b.set(x+i,77,z+j,'cut_sandstone_slab')
            if abs(i)==abs(j):
                b.set(x+i,h,z+j,'yellow_terracotta')
                b.set(x+i,h+1,z+j,'cut_sandstone_slab')
    b.set(x,78,z,'yellow_terracotta')
    b.set(x,79,z,'sandstone_wall')


def _tablet(b, x, y, z, label, facing='south'):
    # z 落在匾背，墙牌向外出一格。题文为单块原版墙牌，留白不加今名。
    dz=1 if facing=='south' else -1
    b.fill(x-2,y,z,x+2,y,z,'blue_terracotta')
    for i in (-2,2):
        b.set(x+i,y,z,'chiseled_sandstone')
    b.plaque(x,y,z+dz,label,facing=facing)


def _offerings(b,x,y,z):
    """五供：居中炉，分置烛台和瓶。轴前保留绕行面。"""
    for i in (-4,-2,0,2,4):
        b.set(x+i,y,z,'polished_blackstone')
        b.set(x+i,y+1,z,'chiseled_polished_blackstone')
        if abs(i)==2:
            b.set(x+i,y+2,z,'gold_block')
            b.set(x+i,y+3,z,'red_candle[candles=2,lit=true]')
        elif i:
            b.set(x+i,y+2,z,'flower_pot')
        else:
            b.set(x,y+2,z,'cauldron')
            for j in (-1,1):
                b.set(x+j,y+2,z,'polished_blackstone_stairs[facing=%s,half=top]'%(
                    'east' if j<0 else 'west'))


def _anyou_bents(b,x,z,cols):
    """035-4-2 与图21。金柱、内柱三排和前金柱槛墙贯通同一组九间柱轴。"""
    cross='stripped_mangrove_log[axis=x]'
    tie='stripped_mangrove_log[axis=z]'
    # 图18后两侧间也是隔扇以后的独立隔间。后墙贴最北一线，保留后廊深度。
    b.fill(x-44,73,z-20,x+44,88,z-20,RED)
    b.fill(x-44,73,z-20,x+44,74,z-20,STONE)
    b.fill(x-43,73,z-19,x+43,82,z-18,'air')
    for d in (-44,44):
        b.fill(x+d,73,z-19,x+d,88,z+19,'white_terracotta')
        b.fill(x+d,73,z-19,x+d,75,z+19,STONE)
    for i in cols[1:-1]:
        b.fill(x+i,73,z-19,x+i,82,z-7,'mangrove_planks')
        b.fill(x+i,76,z-19,x+i,80,z-7,'stripped_mangrove_log')
    for i in cols:
        # 复原剖面廊步起低梁，后、前金柱与内柱承两重横架。图示榫口和斜度从略。
        u=x+i
        for j in (-15,-6,6,15):
            b.fill(u,73,z+j,u,89,z+j,RED)
            b.set(u,73,z+j,'chiseled_quartz_block')
            for k in (-1,1):
                if abs(i+k)<45:
                    b.set(u+k,87,z+j,'dark_prismarine_stairs[half=top,facing=%s]'%(
                        'east' if k<0 else 'west'))
                b.set(u,86,z+j+k,'dark_oak_stairs[half=top,facing=%s]'%(
                    'north' if k>0 else 'south'))
            b.set(u,87,z+j,'chiseled_sandstone')
        for k in (-1,1):
            b.fill(u,83,z+15*k,u,83,z+20*k,tie)
            b.fill(u,87,z+6*k,u,87,z+15*k,tie)
        b.fill(u,85,z-15,u,85,z+15,tie)
        b.fill(u,89,z-15,u,90,z+15,tie)
        # 图21中央两柱上承较短的梁。借原歇山顶下的空间，不加楼层。
        if abs(i)==44:continue
        for j in (-6,6):
            b.fill(u,91,z+j,u,94,z+j,'stripped_mangrove_log')
        b.fill(u,95,z-6,u,95,z+6,tie)
    for j in (-15,-6,6,15):
        b.fill(x-44,88,z+j,x+44,88,z+j,cross)
        for i in cols:b.set(x+i,88,z+j,GREEN)
    for j in (-6,6):
        b.fill(x-39,94,z+j,x+39,94,z+j,'dark_oak_log[axis=x]')
    # 绢本17、图20：当中五间落地，东西各二间槛窗下有绿砖脚。
    # 阶前与月台对应的三处开门，余扇合拢。门扇上沿随前廊梁底。
    f=z+15
    for bay,(l,r) in enumerate(zip(cols,cols[1:])):
        axis={2:-21,4:0,6:21}.get(bay)
        half=3 if bay==4 else 1
        for i in range(l+1,r):
            u=x+i
            b.fill(u,82,f,u,87,f,'mangrove_planks')
            b.set(u,82,f,cross)
            b.set(u,83,f,GREEN)
            b.fill(u,84,f,u,85,f,'mangrove_fence')
            b.set(u,86,f,cross)
            if axis is not None and abs(i-axis)<=half:
                b.fill(u,73,f,u,81,f,'air')
                continue
            lower=bay<2 or bay>6
            b.fill(u,73,f,u,75,f,GREEN if lower else 'mangrove_planks')
            if not lower and (i-l)%2:b.set(u,74,f,'red_terracotta')
            b.set(u,76,f,cross)
            upright=(i-l)%2==0 or (axis is not None and abs(i-axis)==half+1)
            b.fill(u,77,f,u,81,f,'stripped_mangrove_log' if upright else 'white_stained_glass_pane')
        # 下檐斗、枋和柱首雀替。设于原柱列前后，不加宽屋面。
        b.fill(x+l,81,z+20,x+r,81,z+20,GREEN)
        b.fill(x+l,82,z+20,x+r,82,z+20,cross)
        for i,d in ((l,1),(r,-1)):
            b.set(x+i,81,z+20,'chiseled_sandstone')
            b.set(x+i+d,80,z+20,'dark_prismarine_stairs[half=top,facing=%s]'%(
                'west' if d>0 else 'east'))
            b.set(x+i+2*d,80,z+20,'dark_prismarine_slab[type=top]')
        for i in (l,(l+r)//2,r):
            b.set(x+i,82,z+21,GREEN)
            b.fill(x+i-1,83,z+21,x+i+1,83,z+21,'stripped_warped_stem[axis=x]')
    # 隔扇贯通九间，后两侧空室各留窄口。木作、扇数和开合为示意。
    for h,(l,r) in enumerate(zip(cols,cols[1:])):
        mid=(-40,-30,-21,-11,0,11,21,30,40)[h]
        for i in range(l+1,r):
            u=x+i
            b.fill(u,80,z-6,u,82,z-6,RED)
            b.set(u,79,z-6,cross)
            b.set(u,83,z-6,'mangrove_fence')
            b.set(u,84,z-6,cross)
            if abs(i-mid)<=(2 if 2<=h<=6 else 1):continue
            b.fill(u,73,z-6,u,74,z-6,'mangrove_planks')
            b.set(u,75,z-6,cross)
            b.fill(u,76,z-6,u,78,z-6,'dark_oak_fence' if (i-l)%2 else 'mangrove_fence')


def _anyou_niche(b,x,z,l,r):
    """图18后金柱内外。自前向后经过隔扇、小案、梯段、栏杆和落地罩。"""
    # 两尽端间柱距只有九格，平台、架几与书格按各间实际净宽收边。
    b.fill(l+1,73,z-19,r-1,74,z-15,OAK)
    b.fill(x-3,75,z-19,x+3,82,z-19,'yellow_terracotta')
    b.fill(x-2,76,z-19,x+2,81,z-19,'brown_terracotta')
    b.set(x,79,z-19,GOLD)
    for u in (x-2,x+2):b.set(u,75,z-17,'dark_oak_fence')
    b.fill(x-2,76,z-17,x+2,76,z-17,'dark_oak_slab[type=top]')
    for j in (-2,2):
        b.set(x+j,76,z-17,'dark_oak_stairs[half=top,facing=%s]'%(
            'east' if j>0 else 'west'))
    b.set(x,77,z-17,'chiseled_sandstone')
    # 梯段深约半间。以四级半格接两格台差，最下端为平步。
    for k in range(4):
        v=z-11-k
        b.fill(x-1,73,v,x+1,73,v,'dark_oak_slab' if not k else OAK)
        if k>=2:b.fill(x-1,74,v,x+1,74,v,'dark_oak_slab' if k==2 else OAK)
    for sign,u in ((-1,l+1),(1,r-1)):
        b.fill(u,75,z-18,u,79,z-17,'bookshelf')
        # 落地罩在栏后，距隔扇十格。用两侧透格补出原图两端回头。
        a=x+sign*3
        b.fill(u,75,z-16,a,80,z-16,'dark_oak_fence')
        b.fill(a,75,z-16,a,81,z-16,'stripped_mangrove_log')
        b.fill(x+2*sign,79,z-16,x+2*sign,80,z-16,'mangrove_fence')
        b.fill(u,75,z-15,x+2*sign,75,z-15,'mangrove_fence')
        # 阶侧扶栏与底部同向，两根灯杆不占正中通道。
        for k in range(4):
            q=x+2*sign
            b.fill(q,73,z-11-k,q,73+k//2,z-11-k,'mangrove_planks')
            b.set(q,74+k//2,z-11-k,'mangrove_fence')
        # 架几案各六格，戳灯与几案分置。两排灯杆不并作案上摆件。
        for j in (-13,-8):
            b.set(u,73,z+j,'dark_oak_fence')
        b.fill(u,74,z-13,u,74,z-8,'dark_oak_slab[type=top]')
        b.set(u,74,z-13,'dark_oak_stairs[half=top,facing=north]')
        b.set(u,74,z-8,'dark_oak_stairs[half=top,facing=south]')
        b.set(a,73,z-14,'polished_blackstone')
        b.fill(a,74,z-14,a,75,z-14,'dark_oak_fence')
        b.set(a,76,z-14,'chiseled_polished_blackstone')
        b.set(a,77,z-14,'lantern')
        b.set(q,73,z-8,'polished_blackstone')
        b.fill(q,74,z-8,q,77,z-8,'dark_oak_fence')
        b.fill(q,78,z-8,q,78,z-9,'dark_oak_log[axis=z]')
        b.set(q,77,z-9,'lantern[hanging=true]')
    b.fill(x-3,81,z-16,x+3,81,z-16,'dark_oak_log[axis=x]')
    b.fill(x-3,82,z-16,x+3,82,z-16,'mangrove_planks')
    b.fill(x-2,80,z-16,x+2,80,z-16,'dark_oak_fence')
    # 小案折两格，向较宽的一边偏半格，保留窄边进阶净口，避免以案作踏垫。
    t=x if x-l==4 else x-1
    b.fill(t,73,z-8,t+1,73,z-8,'dark_oak_planks')
    b.fill(t,74,z-8,t+1,74,z-8,'mangrove_slab')


def _anyou_ensemble(b,x,z,d):
    """东西中和韶乐。图18两边各一长一短，前有小架及座，器名、钟磬数不详。"""
    for low,high,h in ((27,33,77),(37,39,76)):
        for i in (low,high):
            u=x+d*i
            b.fill(u,73,z+6,u,h,z+6,'stripped_dark_oak_log')
            for j in (-1,1):
                b.set(u,73,z+6+j,'dark_oak_stairs[facing=%s]'%('south'if j<0 else 'north'))
        b.fill(x+d*(low-1),h,z+6,x+d*(high+1),h,z+6,'dark_oak_log[axis=x]')
        for i in range(low+1,high,2):
            u=x+d*i
            b.set(u,h-1,z+6,'chain')
            b.set(u,h-2,z+6,'chiseled_sandstone' if d<0 else GREEN)
    # 只表图上四个工字形小架和南排五座，靠山墙的长几另按纵向。
    for i in (28,32,34,37):
        b.set(x+d*i,73,z+9,'dark_oak_fence')
        b.set(x+d*i,74,z+9,'dark_oak_slab')
    for i in (26,29,32,35,38):
        b.fill(x+d*i,73,z+12,x+d*(i+1),73,z+12,'spruce_slab')
    for j in (8,12):b.set(x+d*42,73,z+j,'dark_oak_fence')
    b.fill(x+d*42,74,z+8,x+d*42,74,z+12,'dark_oak_slab[type=top]')
    b.set(x+d*42,74,z+8,'dark_oak_stairs[half=top,facing=north]')
    b.set(x+d*42,74,z+12,'dark_oak_stairs[half=top,facing=south]')


def _ancestral_room(b,x,z):
    """咸丰035-4-2，龛后五幅御容仅留幅面，配殿无署名神位。"""
    cols=(-44,-35,-25,-16,-6,6,16,25,35,44)
    _anyou_bents(b,x,z,cols)
    titles=('道參化育','慕申尊養','音容儼在','陟降在茲','仁敷九有')
    for off,title,left,right in zip((-21,-11,0,11,21),titles,cols[2:7],cols[3:8]):
        a=x+off
        _anyou_niche(b,a,z,x+left,x+right)
        _tablet(b,a,81,z-6,title)
        # 椅背向北，较宽的供案在前，宴桌较窄而低。各依图18占地，非套用东配殿尺寸。
        b.fill(a-1,73,z-3,a+1,73,z-2,'mangrove_planks')
        b.fill(a-1,74,z-3,a+1,75,z-3,OAK)
        for j in (-1,1):
            b.set(a+j,75,z-3,'dark_oak_slab')
            b.set(a+j,74,z-2,'dark_oak_stairs[facing=north]')
            for k in (-1,2):
                b.set(a+2*j,73,z+k,'dark_oak_fence')
            b.set(a+j,73,z+4,'dark_oak_fence')
        b.fill(a-2,74,z-1,a+2,74,z+2,'dark_oak_slab[type=top]')
        for j in (-2,2):
            for k in (-1,2):
                b.set(a+j,74,z+k,'dark_oak_stairs[half=top,facing=%s]'%(
                    'west' if j<0 else 'east'))
        b.fill(a-1,74,z+4,a+1,74,z+4,'mangrove_slab')
    _offerings(b,x,73,z+8)
    # 五供居中，图18供炉南另绘一方小蹬。
    b.set(x,73,z+10,'dark_oak_slab')
    for d in (-1,1):_anyou_ensemble(b,x,z,d)
    _tablet(b,x,81,z+20,'安佑宮')


def _bronze_deer(b,x,y,z,s):
    """绢本 17、29。长方白石座，南向站鹿。以一格分出颈、吻和两支角。"""
    b.fill(x-1,y,z-2,x+1,y,z+2,'polished_diorite')
    b.fill(x-1,y,z-1,x+1,y,z+1,WHITE)
    for i in (-1,1):
        for j in (-1,1):
            b.set(x+i,y+1,z+j,'nether_brick_fence')
            b.set(x+i,y+2,z+j,'dark_prismarine_stairs[facing=%s]'%(
                'east' if i<0 else 'west'))
        b.set(x+i,y+4,z+1,'warped_fence')
        b.set(x+i,y+5,z+1,'nether_brick_fence')
        b.set(x+i,y+5,z,'nether_brick_fence')
    b.fill(x,y+2,z-1,x,y+2,z+1,'waxed_weathered_cut_copper')
    b.set(x,y+2,z-2,'dark_prismarine_slab[type=top]')
    b.set(x,y+3,z+1,'dark_prismarine_stairs[facing=south]')
    b.set(x,y+3,z+2,'waxed_weathered_cut_copper_stairs[facing=north,half=top]')
    b.set(x,y+4,z+1,'dark_prismarine')
    b.set(x,y+4,z+2,'waxed_weathered_cut_copper')
    b.set(x-s,y+4,z+2,'polished_blackstone_slab')


def _bronze_crane(b,x,y,z,s):
    """双鹤长足，翅尾上翘，曲颈相向。铜色与细部按方块表现。"""
    b.fill(x-1,y,z-1,x+1,y,z+1,'polished_diorite')
    b.fill(x-1,y,z,x+1,y,z,WHITE)
    d='west' if s==1 else 'east'
    for j in (0,1):
        b.fill(x,y+1,z+j,x,y+2,z+j,'chain[axis=y]')
    b.set(x,y+3,z,'waxed_weathered_cut_copper')
    for j in (-1,1):
        b.set(x,y+3,z+j,f'dark_prismarine_stairs[facing={d}]')
    b.set(x+s,y+3,z,'dark_prismarine_stairs[half=top,facing=%s]'%d)
    b.set(x+s*2,y+3,z,'dark_prismarine_slab[type=top]')
    b.set(x-s,y+3,z,'warped_fence')
    b.set(x-2*s,y+3,z,'warped_fence')
    b.set(x-2*s,y+4,z,'warped_fence')
    b.set(x-2*s,y+5,z,'dark_prismarine_slab')
    b.set(x-3*s,y+5,z,'chain[axis=x]')


def _court_censer(b,x,y,z):
    """绢本两组高盖香炉。白石座上收足，炉耳外翻，亭式盖顶。"""
    b.fill(x-1,y,z-1,x+1,y,z+1,'chiseled_quartz_block')
    b.set(x,y+1,z,'polished_blackstone_wall')
    b.set(x,y+2,z,'waxed_weathered_cut_copper')
    for i in (-1,1):
        d='east' if i<0 else 'west'
        b.set(x+i,y+2,z,f'waxed_weathered_cut_copper_stairs[facing={d},half=top]')
        b.set(x,y+2,z+i,'waxed_oxidized_cut_copper_slab[type=top]')
    b.set(x,y+3,z,'dark_prismarine')
    # 绢本见四炉，双耳外翻、盖作高筒，顶与下沿各挑一重。
    for i in (-1,1):
        b.set(x+i,y+1,z,'nether_brick_fence')
        b.set(x+i,y+3,z,'waxed_weathered_cut_copper_stairs[facing=%s]'%(
            'east' if i<0 else 'west'))
        b.set(x+2*i,y+3,z,'waxed_oxidized_cut_copper_slab[type=top]')
        b.set(x+2*i,y+4,z,'warped_fence')
    b.set(x,y+4,z,'dark_prismarine')
    b.set(x,y+5,z,'chiseled_polished_blackstone')
    b.set(x,y+6,z,'waxed_weathered_cut_copper')
    for dx,dz in ((-1,0),(1,0),(0,-1),(0,1)):
        b.set(x+dx,y+4,z+dz,'dark_prismarine_slab')
        b.set(x+dx,y+6,z+dz,'waxed_oxidized_cut_copper_slab')
    b.set(x,y+7,z,'polished_blackstone_wall')


def _palace_vat(b,x,z):
    """殿前大铜缸。绢本17只可辨圆口、收腹，缸座与耳为缩写。"""
    b.fill(x-1,72,z-1,x+1,72,z+1,'polished_diorite_slab')
    b.set(x,72,z,'polished_diorite')
    b.set(x,73,z,'waxed_weathered_cut_copper')
    b.set(x,74,z,'cauldron')
    for i,j,face in ((-1,0,'east'),(1,0,'west'),(0,-1,'south'),(0,1,'north')):
        b.set(x+i,73,z+j,'waxed_weathered_cut_copper_stairs[half=top,facing=%s]'%face)
        b.set(x+i,74,z+j,'waxed_oxidized_cut_copper_slab')
    for i in (-1,1):
        for j in (-1,1):
            b.set(x+i,73,z+j,'waxed_oxidized_cut_copper_slab[type=top]')


def _memorial_steps(b,x,z,dx,dz,half,center=False):
    """图19、21。三面共五道踏跺。由台沿向外量七格，台高三格。"""
    # 图145的斜栏，从顶柱经短柱降至底端抱鼓。阶面为六个半格级差。
    face='north' if dz else ('west' if dx>0 else 'east')
    for j,rise in enumerate((6,5,4,3,3,2,1),1):
        for i in range(-half,half+1):
            u,v=x+dx*j+dz*i,z+dz*j+dx*i
            h=69+(rise-1)//2
            if h>69:b.fill(u,69,v,u,h-1,v,'quartz_bricks')
            if abs(i)==half:
                b.set(u,h,v,'polished_diorite')
                if j==4:
                    b.set(u,h+1,v,'quartz_pillar')
                    b.set(u,h+2,v,'diorite_wall')
                elif j==7:
                    b.set(u,h+1,v,'chiseled_quartz_block')
                    b.set(u,h+2,v,'quartz_slab')
                else:
                    b.set(u,h+1,v,'smooth_quartz_stairs[facing=%s]'%face if rise%2 else WHITE)
                    if not rise%2:b.set(u,h+2,v,'smooth_quartz_slab')
            elif center and abs(i)<=1 and j>=2:
                # 北大藏二龙戏珠石，板宽约2.6格，中部雕区约2格。
                # 中面以深浅和两边平缓留边示意，不在数格内虚刻龙纹。
                if rise%2:
                    mat='polished_andesite_slab' if i else 'stone_slab'
                else:
                    mat='polished_andesite' if i else 'chiseled_stone_bricks'
                b.set(u,h,v,mat)
            else:
                b.set(u,h,v,'smooth_quartz_slab' if rise%2 else WHITE)


def _memorial_platform(b,x,z):
    """035-1台前另有三短阶。研究图19的标尺和柱档用于补足旧样粗线。"""
    # 殿身地坪73，殿前月台72，庭中69。内台和两阶间保留通长平处。
    b.fill(x-49,69,z-23,x+49,71,z+25,STONE)
    for s in (-1,1):
        b.fill(x+s*47,71,z-23,x+s*49,71,z+22,WHITE)
    b.fill(x-49,71,z+23,x+49,71,z+25,WHITE)
    b.fill(x-46,72,z-23,x+46,72,z+22,WHITE)
    b.fill(x-34,69,z+26,x+34,70,z+58,STONE)
    b.fill(x-34,71,z+26,x+34,71,z+58,WHITE)
    for j in (-20,0,20):
        half=5 if j else 6
        for k in (-half,half):
            b.fill(x+j+k,72,z+23,x+j+k,72,z+24,'polished_diorite')
        # 平面前沿三小阶，对准前檐中央及左右次门，踏面之间不设栏。
        b.fill(x+j-half+1,72,z+23,x+j+half-1,72,z+23,'smooth_stone')
        b.fill(x+j-half+1,72,z+24,x+j+half-1,72,z+24,'smooth_quartz_slab')
        _memorial_steps(b,x+j,z+58,0,1,half,center=not j)
    # 研究图19南沿自左至右为三档、三档、三档、三档，原准底近似。
    # 月台两侧在踏跺以北四档、以南三档，退台肩部各五档。
    def panel(a,c,dx,dz,marks):
        for k in range(marks[0],marks[-1]+1):
            u,v=a+k*dx,c+k*dz
            # 图20、图144的层线，资料5第167页记须弥座。以下枋、束腰与上枋
            # 作缩写，转角保留整石，侧向踏跺不切入栏板。
            if k in (marks[0],marks[-1]):
                b.set(u,69,v,'polished_diorite')
                b.set(u,70,v,'chiseled_quartz_block')
            else:
                inside='north' if dx else ('east' if a<x else 'west')
                b.set(u,69,v,'polished_diorite_stairs[facing=%s]'%inside)
                b.set(u,70,v,'smooth_quartz_stairs[facing=%s,half=top]'%inside)
            b.set(u,71,v,'smooth_quartz')
            if k in marks:
                b.set(u,72,v,'quartz_pillar')
                b.set(u,73,v,'quartz_pillar')
                b.set(u,74,v,'diorite_wall')
            else:
                b.set(u,72,v,'diorite_wall')
                b.set(u,73,v,'quartz_slab')
    for s in (-1,1):
        panel(x,z+58,s,0,(6,9,12,15))
        panel(x,z+58,s,0,(25,28,31,34))
        panel(x+s*34,z,0,1,(25,28,32,35,39))
        panel(x+s*34,z,0,1,(49,52,55,58))
        panel(x,z+25,s,0,(34,37,40,43,46,49))
        panel(x+s*49,z,0,1,tuple(range(-23,26,3)))
        _memorial_steps(b,x+s*34,z+44,s,0,5)


def _forecourt(b,x,z):
    # 复原图19的三处错缝，前廊高于月台。配合原五间槅扇留三条受祭通道。
    for a,c in ((x-18,z+40),(x+18,z+40),(x,z+18)):
        for i in range(-4,5):
            reach=3-(abs(i)*3+1)//4
            for j in range(-reach,reach+1):
                if a==x and abs(j)>2:continue
                b.set(a+i,72 if a==x else 71,c+j,'quartz_bricks')
    # 准底方座与圆座处在栏内。绢本见鹿北鹤南，高盖炉居中。
    for s in (-1,1):
        for i in (9,13,27,31):
            _palace_vat(b,x+i*s,z+27)
        _bronze_deer(b,x+s*30,72,z+33,s)
        _bronze_crane(b,x+s*31,72,z+55,s)
        for i in (10,26):
            _court_censer(b,x+i*s,72,z+54)
            # 双耳内缘紧接上层外挑铜片，不在两片之间留半格缝。
            for j in (-1,1):
                b.set(x+i*s+j,75,z+54,'waxed_weathered_cut_copper_stairs[facing=%s,half=top]'%(
                    'east' if j<0 else 'west'))


def _wood_arch(b,x,z,s):
    """立在外桥北、券门南的三座木坊。绢本17的四柱七楼与两面戗杆。"""
    def pt(i,y,j):
        return (x+i,y,z+j) if s else (x+j,y,z+i)
    def beam(l,r,y,state,depth=0):
        b.fill(*pt(-depth,y,l),*pt(depth,y,r),state)
    def roof(l,r,e,small=False):
        # 夹楼浅一跳。次楼开间为奇数，依左右界分中，双脊端随之错半格。
        if small:
            beam(l,r,e-1,'blue_terracotta')
            beam(l,r,e,'cut_sandstone_slab',1)
            beam(l,r,e,'cut_sandstone')
        else:
            beam(l,r,e-1,GREEN)
            for j in (l+1,r-1):
                beam(j,j,e-1,'chiseled_sandstone',1)
            beam(l,r,e,'cut_sandstone',1)
            for t in (-1,1):
                b.fill(*pt(2*t,e,l),*pt(2*t,e,r),'cut_sandstone_slab')
                for j in (l,r):
                    b.set(*pt(t*2,e,j),'cut_sandstone')
                    b.set(*pt(t*2,e+1,j),'cut_sandstone_slab')
        beam(l+1,r-1,e+1,'yellow_terracotta')
        for j in (l,r):
            b.set(*pt(0,e+1,j),'chiseled_sandstone')
            # 夹楼正脊与较高的次楼交会，压住同位脊下的整砖会使吻端离缝。
            if not small or abs(j) not in (6,9):
                b.set(*pt(0,e+2,j),'cut_sandstone_slab')
    # 绢本十七及水粉十九均能看到贯穿四柱的矮台与外伸戗脚。减为半格高，通行不设槛。
    beam(-11,11,69,'quartz_slab',1)
    beam(-10,10,69,'smooth_stone_slab')
    for j in (-10,-5,5,10):
        b.set(*pt(0,69,j),'quartz_bricks')
        # 绢本南木坊、斜见西木坊。夹柱石高出通台，顶边突出，戗脚另落台外。
        b.set(*pt(0,70,j),'polished_diorite')
        b.fill(*pt(0,71,j),*pt(0,78,j),RED)
        b.set(*pt(0,71,j),'chiseled_quartz_block')
        for t in (-1,1):
            face=('west' if t>0 else 'east') if s else ('north' if t>0 else 'south')
            b.set(*pt(t,69,j),f'quartz_stairs[facing={face}]')
            b.set(*pt(t,70,j),'quartz_pillar')
            b.set(*pt(t,71,j),'smooth_quartz_slab')
            px,_,pz=pt(0,69,j)
            dx,dz=(t,0) if s else (0,t)
            _paifang_stay(b,px,pz,dx,dz,69,75)
    # 035-1 南坊柱痕相距约36、75、34份，东西两坊明间也约当两次间。
    # 取样1203及旧台位定总宽，绢本取色，牌头花板只分色地与压线。
    for l,r,h in ((-10,-5,74),(5,10,74),(-5,5,75)):
        side=l*r>0
        for y in (h,h+2):
            beam(l+1,r-1,y,GREEN)
        # 绢本17各间均列三块深地金纹花板，板下朱柱旁另有金色牙子。
        # 正间九格净宽，三板各二、三、二格。次间净四，取一、二、一格。
        beam(l+1,r-1,h+1,'blue_terracotta')
        for left,right in (((l+1,l+1),(l+2,r-2),(r-1,r-1)) if side else
                            ((-4,-3),(-1,1),(3,4))):
            for j in range(left,right+1):
                b.set(*pt(0,h+1,j),'yellow_terracotta' if side and left!=right
                      else 'chiseled_sandstone')
            for t in (-1,1):
                # 花板端部用上下错落的短雕板，压线留在下方。
                face=('west' if t>0 else 'east') if s else ('north' if t>0 else 'south')
                if not side and left==-1:
                    b.set(*pt(t,h+1,0),'yellow_terracotta')
                for j in sorted({left,right}):
                    half='top' if side and left!=right else 'bottom'
                    b.set(*pt(t,h+1,j),f'sandstone_stairs[facing={face},half={half}]')
        for t in (-1,1):
            face=('south' if t>0 else 'north') if s else ('east' if t>0 else 'west')
            j=l+1 if t<0 else r-1
            b.set(*pt(0,h-1,j),f'sandstone_stairs[facing={face},half=top]')
            b.set(*pt(0,h-1,j-t),'cut_sandstone_slab[type=top]')
            b.fill(*pt(t,h,l+1),*pt(t,h,r-1),'dark_prismarine_slab[type=top]')
            if side:b.fill(*pt(t,h+2,l+1),*pt(t,h+2,r-1),'cut_sandstone_slab[type=top]')
        beam(l+1,r-1,h+3,'blue_terracotta')
        if not side:
            beam(-3,3,h+4,'blue_terracotta')
            for j in (-3,3):
                beam(j,j,h+3,'chiseled_sandstone')
                beam(j,j,h+4,'cut_sandstone')
        roof(l+1,r-1,h+5+int(not side))
    for j in (-10,-5,5,10):
        roof(j-1,j+1,77+int(abs(j)==5),True)
    # 卷6页241四坊八额。卷2页45逐坊两面题名，内外次序推定。
    if s:
        b.plaque(x+s,78,z,'勳華式煥' if s>0 else '德配清寧',
                 facing='east' if s>0 else 'west')
        b.plaque(x-s,78,z,'謨烈重光' if s>0 else '功隆作述',
                 facing='west' if s>0 else 'east')
    else:
        b.plaque(x,78,z-1,'雲日瞻依',facing='north')
        b.plaque(x,78,z+1,'羹牆愾慕')


def _liuli_doors(b,x,z):
    """样035-1 三门与两夹墙，卷32绢本十七校验券形、钉扇、花心和檐色。"""
    b.fill(x-19,69,z-1,x+19,75,z+1,RED)
    for i in (0,-14,14):
        a=x+i
        r=4 if i==0 else 3
        h=77 if i==0 else 76
        # 准底据两次门轴距折算，进深约五格。次门洞下铺石至墙北沿，原中路不动。
        if i:
            b.fill(a-r,68,z-3,a+r,68,z,'smooth_stone')
        b.fill(a-r,69,z-2,a+r,h,z+2,'orange_terracotta')
        b.fill(a-r,69,z-2,a+r,70,z+2,'quartz_bricks')
        b.fill(a-r+2,69,z-2,a+r-2,h-4,z+2,'air')
        b.fill(a-r+3,h-3,z-2,a+r-3,h-3,z+2,'air')
        for t in (-1,1):
            face='east' if t>0 else 'west'
            inward='west' if t>0 else 'east'
            b.fill(a+t*(r-2),h-3,z-2,a+t*(r-2),h-3,z+2,
                   f'polished_granite_stairs[facing={face},half=top]')
            # 绢本门扇闭合，此处向北敞开。门钉按格距减数，不抄作定制。
            j=a+t*(r-1)
            b.fill(j,69,z-2,j,h-4,z,'mangrove_planks')
            b.fill(j,69,z,j,h-4,z,'stripped_mangrove_log')
            b.fill(j-t,69,z-2,j-t,72,z,
                   f'birch_button[face=wall,facing={inward}]')
            for d in (-1,1):
                inside='north' if d>0 else 'south'
                # 两侧券脚出白石上下枋，退让三条门心。
                b.fill(j,69,z+3*d,j+t,69,z+3*d,f'quartz_stairs[facing={inside}]')
                b.fill(j,70,z+3*d,j+t,70,z+3*d,f'quartz_stairs[facing={inside},half=top]')
                # 两面券肩随弧线内收，脚部贴面到扇外沿为止。
                b.fill(j,71,z+d*2,j,h-4,z+d*2,'polished_granite')
                if i:b.set(j,h-3,z+d*2,'polished_granite')
        # 原址照三券为弧顶，明券高于次券。倒阶收肩，中券三格宽处再起半格。
        if not i:b.fill(a,h-2,z-2,a,h-2,z+2,'polished_granite_slab[type=top]')
        else:b.fill(a,h-2,z-2,a,h-2,z+2,'polished_granite')
        for d in (-1,1):
            b.set(a-d,h-2,z+2,'polished_granite')
            b.set(a-d,h-2,z-2,'polished_granite')
        b.fill(a-r,h-1,z-2,a+r,h-1,z+2,'cyan_terracotta')
        b.fill(a-r-1,h,z-2,a+r+1,h,z+2,GREEN)
        b.fill(a-r-1,h+1,z-3,a+r+1,h+1,z+3,'cut_sandstone_slab')
        b.fill(a-r,h+1,z-2,a+r,h+1,z+2,'cut_sandstone')
        b.fill(a-r+1,h+2,z-1,a+r-1,h+2,z+1,'cut_sandstone')
        b.fill(a-r+1,h+3,z,a+r-1,h+3,z,'yellow_terracotta')
        for t in (-1,1):
            face='north' if t>0 else 'south'
            for k in range(-r,r+1,2):
                b.set(a+k,h-1,z+t*2,'chiseled_sandstone')
                b.set(a+k,h,z+t*3,f'dark_prismarine_stairs[facing={face},half=top]')
            b.fill(a-r+1,h+2,z+t*2,a+r-1,h+2,z+t*2,'cut_sandstone_slab')
            b.set(a+t*(r-1),h+4,z,'sandstone_wall')
            for d in (-1,1):
                b.set(a+t*(r+1),h+1,z+d*3,'cut_sandstone')
                b.set(a+t*(r+1),h+2,z+d*3,'cut_sandstone_slab')
                b.set(a+t*r,h+2,z+d*2,'chiseled_sandstone')
                b.set(a+t*r,h+2,z+d,'cut_sandstone_slab')
    for t in (-1,1):
        # 两段夹墙退到券后，绿砖脚上作团花。背面照正面补。
        a=x+8*t
        b.fill(a-3*t,69,z-1,a+2*t,70,z+1,'prismarine_bricks')
        b.fill(a-3*t,71,z-1,a+2*t,74,z+1,'orange_terracotta')
        for d in (-1,1):
            inside='north' if d>0 else 'south'
            b.fill(a-3*t,69,z+2*d,a+2*t,69,z+2*d,'dark_prismarine_slab')
            b.set(a,73,z+d,'chiseled_sandstone')
            b.set(a,72,z+d,'dark_prismarine_slab[type=top]')
            b.set(a,74,z+d,'dark_prismarine_slab')
            for j in (-1,1):
                b.set(a+j,73,z+d,GREEN)
                b.set(a+j,72,z+d,f'sandstone_stairs[facing={inside},half=top]')
                b.set(a+j,74,z+d,f'sandstone_stairs[facing={inside}]')
        b.fill(a-3*t,75,z-1,a+2*t,75,z+1,'cyan_terracotta')
        b.fill(a-3*t,76,z-1,a+2*t,76,z+1,'cut_sandstone_slab')
        b.fill(a-3*t,76,z,a+2*t,76,z,'cut_sandstone')
        # 两座角门只在旧开口上做短脊和两侧收框。洞口仍直通原夹道。
        a=x+60*t
        for j in (-3,3):
            b.fill(a+j,69,z-1,a+j,70,z+1,'quartz_bricks')
            b.fill(a+j,71,z-1,a+j,73,z+1,'orange_terracotta')
        b.fill(a-3,74,z-1,a+3,74,z+1,GREEN)
        b.fill(a-4,75,z-2,a+4,75,z+2,'cut_sandstone_slab')
        b.fill(a-3,75,z-1,a+3,75,z+1,'cut_sandstone')
        b.fill(a-2,76,z,a+2,76,z,'cut_sandstone')
        for j in (-4,4):
            for d in (-2,2):b.set(a+j,75,z+d,'cut_sandstone')
        # 绢本十七的西角门。南面白石座、浅色槛框和钉扇。门扇取向院内敞开。
        # 位在外垣 Z704，与安佑门两翼 Z608 的随墙门分开。
        for j in (-1,1):
            p=a+j*2
            b.fill(p,69,z-2,p,73,z,'mangrove_planks')
            b.fill(p,69,z,p,73,z,'stripped_mangrove_log')
            b.fill(p,69,z+1,p,73,z+1,'smooth_sandstone')
            face='east' if j<0 else 'west'
            for i in (-2,-1):
                for y in (70,72,73):
                    b.set(p-j,y,z+i,'birch_button[face=wall,facing='+face+']')
            # 两垛脚部及短檐。只转出半步，正中三列不抬级。
            p=a+j*3
            b.set(p,69,z+2,'smooth_quartz_stairs[facing=north]')
            b.set(p,70,z+1,'chiseled_quartz_block')
            b.set(p,71,z+1,'cut_red_sandstone')
            b.set(p,74,z+2,'dark_prismarine_stairs[facing=north,half=top]')
            b.set(p,77,z,'sandstone_wall')
            b.set(p,76,z,'cut_sandstone')
            b.set(p,76,z+1,'cut_sandstone_slab')
            b.set(p,76,z-1,'cut_sandstone_slab')
        for i in range(-2,3):
            b.set(a+i,74,z+1,'chiseled_sandstone' if i%2==0 else 'cut_sandstone')
            b.set(a+i,74,z+2,'dark_prismarine_slab[type=top]')
        for i in range(-4,5):
            b.fill(a+i,68,z+2,a+i,68,z+3,'polished_diorite' if abs(i)==4 else 'smooth_stone')
            b.set(a+i,68,z+4,SILL)
        b.fill(a-1,68,z-2,a+1,68,z+1,'smooth_stone')



def _anyou_stone_rail(b, x, h, z, post):
    # 绢本第十七景。白柱间嵌浅色栏板，上压横石。分格与柱头轮廓取近似。
    b.set(x,h+1,z,'quartz_pillar' if post else 'cut_sandstone')
    b.set(x,h+2,z,'diorite_wall' if post else 'smooth_quartz_slab')


def _anyou_red_rail(b, x, h, z, post, outer):
    # 内渠小桥、转岸浅柱朱栏。外渠两肩的小桥及接岸为朱柱青头。
    if post:
        b.set(x,h+1,z,'stripped_mangrove_log' if outer else 'quartz_pillar')
        b.set(x,h+2,z,'prismarine_brick_slab' if outer else 'quartz_slab')
    else:
        b.set(x,h+1,z,'mangrove_fence')


def _anyou_crossing(b, u, v, half, kind):
    """只用于安佑宫前两河。各表从桥心向岸依次列出桥面起拱格数和券下首石标高。"""
    x,z=P(u,v)
    east=kind in ('west_link','east_link')
    court=kind in ('outer','inner')
    timber=kind in ('outer_side','inner_side')
    if kind=='outer':
        # 中孔七格，两边各五格，原墩心在距中线四格处。两端各三格落岸。
        rise=(4,4,4,4,4,3,3,3,2,2,1,1,0)
        low=(71,71,71,68,61,67,69,70,68,67,61,61,61)
        posts=(0,3,5,8,10)
    elif kind in ('inner','inner_side'):
        rise=(2,2,2,2,1,1,1,0)
        low=(69,69,69,69,68,61,61,61)
        posts=(0,3,5) if court else (0,3,7)
    elif kind in ('outer_side','east_link'):
        rise=(2,2,2,2,2,2,1,1,1,0,0)
        low=(69,69,69,69,69,69,68,68,61,61,61)
        posts=(0,4,7,10)
    elif kind=='west_link':
        rise=(2,2,2,2,2,2,1,1,1,1,0,0)
        low=(69,69,69,69,69,69,68,68,68,61,61,61)
        posts=(0,4,8,11)
    else:
        raise ValueError(kind)
    r=len(rise)-1
    def at(i,j):
        return (x+i,z+j) if east else (x+j,z+i)
    for i in range(-r,r+1):
        d=abs(i)
        h=68+rise[d]
        up=('west' if i>0 else 'east') if east else ('north' if i>0 else 'south')
        down=('east' if i>0 else 'west') if east else ('south' if i>0 else 'north')
        step=d<r and rise[d]>rise[d+1]
        p,q=at(i,-half)
        a,c=at(i,half)
        pier=kind=='outer' and d==4
        core='quartz_bricks' if pier else STONE if low[d]==61 else 'polished_diorite'
        if timber and low[d]>61:
            core='stripped_dark_oak_log[axis=x]' if d in posts else 'spruce_planks'
        b.fill(p,low[d],q,a,h-1,c,core)
        # 反阶只削本有的券腹，不向水中另添一层。边孔内侧反向收脚。
        crown=court and (d<2 or (kind=='outer' and d==7))
        if crown:
            b.fill(p,low[d],q,a,low[d],c,'smooth_quartz_slab[type=top]')
        elif not timber and low[d]>67 and d and (low[d+1]<low[d] or low[d-1]<low[d]):
            turn=down if low[d+1]<low[d] else up
            b.fill(p,low[d],q,a,low[d],c,f'smooth_quartz_stairs[facing={turn},half=top]')
        for j in range(-half+1,half):
            a,c=at(i,j)
            edge=abs(j)==half-1
            if timber:
                deck='dark_oak' if edge else 'spruce'
                flat=deck+'_planks'
            else:
                deck='quartz' if edge else 'smooth_quartz'
                flat='quartz_bricks' if edge and court else WHITE
            b.set(a,h,c,f'{deck}_stairs[facing={up}]' if step else flat)
        for s in (-1,1):
            a,c=at(i,s*half)
            if timber:
                # 只取画上能辨的板面和朱栏。两侧露明纵木，保留水下旧桥脚。
                b.set(a,h-1,c,'dark_oak_log[axis=z]' if low[d]>61 else 'polished_diorite')
                b.set(a,h,c,'stripped_spruce_log[axis=z]')
                _anyou_red_rail(b,a,h,c,d in posts,kind=='outer_side')
                continue
            if court:
                # 石券外沿与券上砌层错色。券顶压缝石及墩肩不改变过水口。
                if low[d]==61:
                    b.set(a,67,c,'polished_diorite')
                    if pier:
                        b.set(a,h-1,c,'chiseled_quartz_block')
                elif d==0 or (kind=='outer' and d==7):
                    b.set(a,h-1,c,'quartz_slab[type=top]')
                elif low[d]<=67:
                    b.set(a,low[d],c,'quartz_block')
                elif kind=='outer' and d in (3,8):
                    # 券口倒棱仅削最外一皮承石，内膛原底线和两座水中墩足不动。
                    b.set(a,68,c,'cave_air')
                    b.set(a,69,c,f'quartz_stairs[facing={down},half=top]')
                    if d==3:
                        b.set(a,70,c,'quartz_pillar')
                        b.set(a,71,c,'quartz_bricks')
            b.set(a,h,c,('chiseled_quartz_block' if d==0 else 'quartz_pillar[axis=z]') if court else 'polished_diorite')
            if court and d>=r-1:
                # 035-1 石桥首尾宽出桥身。临岸两排展开，斜收的末端落到平石。
                for t in range(1,d-r+3):
                    l,m=at(i,s*(half+t))
                    b.fill(l,66,m,l,67,m,STONE)
                    b.set(l,68,m,'quartz_block')
                if d==r-1:
                    b.set(a,h,c,f'smooth_quartz_stairs[facing={up}]')
                    b.set(l,h,m,'quartz_block')
                    b.set(l,h+1,m,f'quartz_stairs[facing={up}]')
                else:
                    b.set(l,69,m,'smooth_quartz_slab')
            elif court:
                _anyou_stone_rail(b,a,h,c,d in posts)
                if kind=='outer' and d not in posts:
                    # 绢本17月河桥每档栏身有浅色凹框，立柱间覆一条顺坡搭板。
                    # 栏板由外向内凹半格，桥面踏步和三孔券腹均不动。
                    inward='west' if s>0 else 'east'
                    b.set(a,h+1,c,f'smooth_quartz_stairs[facing={inward}]'
                          if d in (1,4,6,9) else WHITE)
                if kind=='inner':
                    # 资料152页79图2桥心，望柱之间上枋下见一线通光。
                    # 近桥顶的两档留横缝，起坡两档随阶收实。
                    if d in (0,3):
                        b.set(a,h+2,c,'chiseled_quartz_block')
                        b.set(a,h+3,c,'smooth_quartz_slab')
                    elif d in (1,2):
                        b.set(a,h+1,c,WHITE)
                        b.set(a,h+2,c,'smooth_quartz_slab[type=top]')
                    elif d==4:
                        b.set(a,h+1,c,'chiseled_quartz_block')
            else:
                # 东西支路小桥只作素栏，不借用正面三桥的栏板、石翼。
                b.set(a,h+1,c,'polished_diorite' if d in posts else 'diorite_wall')
                if d in posts:
                    b.set(a,h+2,c,'quartz_slab')
    a,c=at(-r+3,-half-2)
    p,q=at(r-3,half+2)
    b.water(a,c,p,q)


def _anyou_banks(b, reaches):
    """两河石桥接岸。按图上相接处回栏，弯岸沿本景原水线折转，避开桥头正路。"""
    # 内渠折岸栏脚以内的石驳岸。只贴原岸外侧一格，曲折处不填平水口。
    wet={(x,z) for a,c,p,q in reaches if 620<=c and q<=665 and p>=282 and a<=398
         for x in range(max(a,282),min(p,398)+1) for z in range(c,q+1)}
    lip={(x+u,z+v) for x,z in wet for u,v in ((-1,0),(1,0),(0,-1),(0,1))
         if abs(x+u-340)<58}
    for x,z in sorted(lip-wet):
        if b.get(x,68,z) is None:
            b.fill(x,66,z,x,67,z,STONE)
            b.set(x,68,z,'polished_diorite')
    for s in (-1,1):
        for t in (-1,1):
            # 三桥之间的短栏止于桥身，桥首留横向通路。内桥栏式类推。
            for z,r,lo,hi in ((656,5,5,10),(812,10,6,11)):
                c=z+t*r
                for dx in range(lo,hi+1):
                    x=340+s*dx
                    b.fill(x,66,c,x,67,c,STONE)
                    b.set(x,68,c,WHITE)
                    _anyou_stone_rail(b,x,68,c,dx in (lo+1,hi-1))
            # 外河朱栏由两小桥北、南端向三孔桥略折。石驳岸收在原水面以外。
            for dx in range(21,58):
                x=340+s*dx
                end=10 if dx<=25 else 8
                c=812+t*end
                h=68 if dx==57 or dx<24 else 67
                b.fill(x,66,c,x,h-1,c,STONE)
                b.set(x,h,c,'polished_diorite')
                _anyou_red_rail(b,x,h,c,dx in (31,38,45,52),True)
                # 低岸保持观券视野，朱栏后压两排平石，向桥头各起一步。
                reach=12 if dx<=27 else 11 if dx==57 else 10
                for j in range(end+1,reach+1):
                    q=812+t*j
                    b.set(x,66,q,STONE)
                    b.set(x,67,q,'andesite')
                    if dx in (24,56):
                        turn='east' if (dx==56)==(s>0) else 'west'
                        b.set(x,68,q,f'polished_andesite_stairs[facing={turn}]')
                    elif h==68:
                        b.set(x,68,q,SILL)
                    else:
                        b.set(x,68,q,'cave_air')
                if dx==25:
                    for j in (8,9):
                        q=812+t*j
                        b.set(x,66,q,STONE)
                        b.set(x,67,q,'polished_diorite')
                        _anyou_red_rail(b,x,67,q,j==8,True)
            # 短栏后补齐两列平石，消去两桥八字脚之间的一格深槽。
            for j in (11,12):
                for dx in range(j-4,22-j):
                    b.set(340+s*dx,68,812+j*t,'smooth_stone')
            # 衔接桥后的旧地坪。北侧沿坊前两翼石路，南侧以草坡回接。
            for j in range(13,18):
                taper=max(0,j-15)
                left=22 if j==13 else 6+taper
                right=30 if j==13 else 28-2*taper
                for dx in range(left,right+1):
                    if 13<=dx<=19:
                        continue
                    surface='andesite' if t<0 and dx>=20 else 'grass_block'
                    b.set(340+s*dx,68,812+j*t,surface)
            # 内渠南曲收合。两侧直段和小桥据绢本保留朱栏，弯岸参照
            # 约1882年旧影的石栏。近岸望柱间两透孔，远岸仅推对称。

            if t<0:
                line=((57,627),(45,627),(45,628),(42,628),(42,629),(39,629),
                      (39,631),(36,631),(36,634),(34,634),(34,637),(32,637),
                      (32,641),(30,641),(30,645),(28,645),(28,648),(26,648),
                      (26,650),(23,650),(23,651),(17,651))
            else:
                line=((57,637),(50,637),(50,638),(46,638),(46,640),(44,640),
                      (44,642),(42,642),(42,646),(40,646),(40,650),(38,650),
                      (38,654),(36,654),(36,656),(34,656),(34,658),(30,658),
                      (30,660),(23,660),(23,661),(17,661))
            n=0
            bend=[]
            for (dx,c),(u,v) in zip(line,line[1:]):
                span=abs(u-dx)+abs(v-c)
                for j in range(span):
                    x=340+s*(dx+j*(u-dx)//span)
                    z=c+j*(v-c)//span
                    b.fill(x,66,z,x,67,z,STONE)
                    b.set(x,68,z,'polished_diorite')
                    if abs(x-340) <= (42 if t<0 else 44):
                        bend.append((x,z))
                    else:
                        _anyou_red_rail(b,x,68,z,n%7==0,False)
                    n+=1
            # 准底及晚图定弯向，按旧照分上枋、透孔、下槛和略高的柱头。
            # 各档按现有岸线折算，首尾整柱，栏下平石及水域不作增减。
            end=len(bend)-1
            count=round(end/4)
            piers=[round(end*j/count) for j in range(count+1)]
            for m in piers:
                x,z=bend[m]
                b.set(x,69,z,'quartz_pillar')
                b.set(x,70,z,'chiseled_quartz_block')
                b.set(x,71,z,'smooth_quartz_slab')
            for lo,hi in zip(piers,piers[1:]):
                for m in range(lo+1,hi):
                    x,z=bend[m]
                    if hi-lo>=4 and m==(lo+hi)//2:
                        b.set(x,69,z,'diorite_wall')
                        face='south' if t<0 else 'north'
                        if bend[m-1][1]!=bend[m+1][1]:
                            face='west' if s*t>0 else 'east'
                        b.set(x,70,z,f'smooth_quartz_stairs[facing={face},half=top]')
                    else:
                        b.set(x,69,z,'quartz_slab')
                        b.set(x,70,z,'smooth_quartz_slab[type=top]')
            # 正桥北、南扇面各接一条横石。桥头平整到原路标高，不抬高旧阶。
            for arm,z,r,width in ((14,656,7,4),(16,812,12,5)):
                a=340+s*arm
                c=z+t*(r+1)
                for i in range(width,arm+width+2):
                    p=340+s*i
                    b.fill(p,66,c,p,67,c,STONE)
                    b.set(p,68,c,'polished_diorite')
                for j in range(2,4 if z==656 else 6):
                    for l in range(2-width,width-1):
                        q=z+t*(r+j)
                        b.fill(a+l,66,q,a+l,67,q,STONE)
                        b.set(a+l,68,q,SILL if abs(l)==width-2 else 'smooth_stone')
        x=340+s*60
        for z in (801,823,824,825,826):
            for j in (-1,0,1):
                b.set(x+j,68,z,SILL if j else 'andesite')



def _anyou_landings(b):
    """样035-1的四座小桥。内渠两头外撇，月河两头平直。只动既有干岸以上。"""
    for x in (280,400):
        for side in (-1,1):
            # 内桥腰至两头，末一梯与平步由三列展为五列，柱退至新边。
            high='south' if side<0 else 'north'
            step=632+6*side
            toe=632+7*side
            for d in (-1,1):
                p=x+2*d
                b.set(p,69,step,'dark_oak_stairs[facing='+high+']')
                b.set(p,70,step,'air')
                b.set(p,68,toe,'dark_oak_planks')
                b.fill(p,69,toe,p,70,toe,'air')
                a=x+3*d
                b.set(a,68,step,'polished_diorite')
                b.set(a,69,step,'stripped_spruce_log[axis=z]')
                b.set(a,70,step,'mangrove_fence')
                b.set(a,68,toe,'polished_diorite')
                _anyou_red_rail(b,a,68,toe,True,False)
                # 朱栏折出一格，短枋压在桥侧，回接旧岸栏。
                b.set(p,70,step-side,'stripped_mangrove_log')
                b.set(p,71,step-side,'quartz_slab')
                b.set(a,68,step-side,'polished_diorite')
                _anyou_red_rail(b,a,68,step-side,True,False)
            for j in range(-3,4):
                b.set(x+j,68,toe+side,'polished_diorite' if abs(j)==3 else 'smooth_stone')

            # 月河小桥没有石桥八字口。原三列木面落石槛，护脚收在原朱栏以下。
            q=812+10*side
            for j in range(-2,3):
                b.set(x+j,68,q+side,'polished_diorite' if abs(j)==2 else SILL)
            for j in (-2,2):
                b.set(x+j,68,q,'polished_diorite')
                b.set(x+j,69,q-side,'stripped_mangrove_log')
                b.set(x+j,70,q-side,'prismarine_brick_slab')
            b.fill(x-1,68,q+side*2,x+1,68,q+side*2,'andesite')

    # 绢本十七月河三桥南足各有收分，平地连通后齐边止于草岸。北侧接木坊。
    # 不向三孔、朱栏低岸或华表坪外扩。横向石带只在既有桥脚以外。
    for d in (-1,1):
        for j in range(-22,23):
            x=340+j
            for i in range(13,17):
                mat='smooth_stone'
                if i==13:mat='polished_diorite'
                elif i==16 or abs(j) in (4,12,20,22):mat=SILL
                b.set(x,68,812+d*i,mat)
        # 内桥三扇脚之间的散土收为短平台，停在两排原东、西桥头踏石。
        for j in range(-19,20):
            x=340+j
            for i in (9,10):
                m=SILL if abs(j) in (4,12,16,19) else 'smooth_stone'
                b.set(x,68,656+d*i,m)
    # 资料2图16、样1203的东桥与致孚门。绕过小丘东脚接原门外石路。
    # 具体折线未见图签，取三格素土路，保留院门和石阶的原标高。
    for x,z,u,v in ((391,825,401,827),(391,828,393,831),
                    (385,829,390,831),(385,832,387,847),(382,846,384,848),(381,849,383,849)):
        for a in range(x,u+1):
            for c in range(z,v+1):
                b.set(a,68,c,'coarse_dirt' if (a//2+c)%5 else 'andesite')
                b.fill(a,69,c,a,70,c,'air')
    # 门外一步石座接旧踏跺，不改致孚门匾及两肩墙脚。
    for c in range(849,856):
        b.fill(381,68,c,383,68,c,SILL if c in (849,855) else 'smooth_stone')


def _court_canals(b):
    """035-1 两重水道。内渠在安佑门南弯，外渠在木坊以南环绕前庭。"""
    first=len(b.waters)
    def channel(pts,width):
        for p,q in zip(pts,pts[1:]):
            x,z=P(*p)
            a,c=P(*q)
            if a==x or c==z:
                b.water(min(x,a)-width,min(z,c)-width,max(x,a)+width,max(z,c)+width)
                continue
            n=max(abs(a-x),abs(c-z))
            for i in range(n):
                l=x+round(i*(a-x)/n)
                t=z+round(i*(c-z)/n)
                b.water(l-width,t-width,l+width,t+width)
    for s,u in ((-1,106),(1,192)):
        # 渠道从两侧墙脚下穿出。东西两小桥对内垣的随墙门。
        channel([(u,446),(149+s*12,446),(149+s*10,447),(149+s*8,451),
                 (149+s*6,452),(149,452)],3)
        channel([(149+s*32,446),(149+s*32,464),(149+s*30,476),
                 (149+s*26,484),(149+s*21,490),(149+s*18,491),(149,491)],5)
        _anyou_crossing(b,149+15*s,446,2,'inner_side')
        _anyou_crossing(b,149+15*s,491,2,'outer_side')
        _walk(b,(149+s*15,441),(149+s*15,444),width=3)
        _walk(b,(149+s*15,448),(149+s*15,488),width=3)
    for j in (-1,0,1):
        _anyou_crossing(b,149+j*3.5,452,4 if not j else 3,'inner')
        _anyou_crossing(b,149+j*4,491,5 if not j else 4,'outer')
    # 中轴两段桥肩朝主路收束，水道上不铺横贯桥孔的地面。
    for v,V in ((400,450),(454,465),(478,487.75),(494.25,530)):
        _walk(b,(149,v),(149,V),width=9,mat='smooth_stone')
    _anyou_banks(b,b.waters[first:])


def _western_three(b):
    """西垣外独立三间。以西门北距定位，按山脚退让，不设职掌牌。"""
    from timber import _Frame,_roof
    x,z=207,542
    t=_Frame(b,x,z,'e')
    # 样035-1。内框三段约87、118、93，保留原中线和两山，明间加宽。
    cols=(-9,-4,4,9)
    wood='stripped_spruce_log'
    t.f(-10,69,-4,10,69,4,STONE)
    t.f(-9,69,-3,9,69,3,'smooth_stone')
    t.f(-8,69,-2,8,69,2,'spruce_planks')
    t.f(-2,69,5,2,69,5,'stone_brick_stairs[facing=west]')
    t.f(-1,68,6,1,68,8,'andesite')
    for i in (-9,9):
        t.f(i,70,-3,i,74,3,STONE)
        t.f(i,71,-2,i,73,2,'white_terracotta')
    t.f(-9,70,-3,9,74,-3,STONE)
    t.f(-9,71,-3,9,73,-3,'white_terracotta')
    for i in cols:
        for v in (-3,3):
            t.f(i,71,v,i,74,v,wood)
            t.s(i,70,v,SILL)
        t.f(i,74,-4,i,74,4,t.beam('spruce_log',1))
        t.f(i,75,-2,i,75,2,t.beam('spruce_log',1))
    for v in (-3,3):
        t.f(-9,74,v,9,74,v,t.beam('dark_oak_log'))
    # 两次间各四格槛窗，门边收板。开启状态推拟，内柱用穿枋收头。
    for side in (-1,1):
        l,r=sorted((5*side,8*side))
        t.f(l,70,3,r,70,3,STONE)
        t.f(l,71,3,r,71,3,t.beam(wood))
        t.f(l,72,3,r,73,3,'white_stained_glass_pane')
        t.f(l,71,4,r,71,4,'spruce_slab[type=top]')
        i=side*3
        t.f(i,70,3,i,73,3,OAK)
        t.f(i,71,2,i,72,2,'spruce_planks')
        t.s(i,70,2,SILL)
        t.s(i,73,2,t.beam(wood,1))
        t.s(4*side,73,-2,t.beam(wood,1))
        t.s(4*side,73,2,t.beam(wood,1))
    t.f(-2,73,3,2,73,3,'spruce_fence')
    t.f(-9,76,0,9,76,0,t.beam('spruce_log'))
    _roof(t,75,19,7,1,'gable','gray','service',cols)


    # 同图折回的两道山脚。只接原有西坡，台后、屋角和门外均留出夹路。
    for z0,edges in ((517,(204,206,209,211,213,214,215,215,215,214,213,211,207,202)),
                     (556,(203,206,209,210,211,212,211,210,206))):
        for j,edge in enumerate(edges):
            v=z0+j
            for u in range(198,edge+1):
                rise=min(1+j,len(edges)-j,u-197,1+(edge-u)//3,4 if z0==517 else 3)
                if rise>1:
                    b.fill(u,69,v,u,67+rise,v,'dirt')
                b.set(u,68+rise,v,'grass_block')


def _anyou_side_gate(b,x,z):
    '''鸿慈永祜图两侧随墙小门。门框沿垣七格，通行三格，保留过门石和踏步线。'''
    # 样035-1 西门在西垣外孤房之南。绢本十七东侧门顶在连墙脊下。
    wall(b,x,69,z-8,x,z+8,8,'red','yellow')
    b.fill(x-4,69,z-2,x+4,69,z+2,SILL)
    b.fill(x,70,z-1,x,73,z+1,'air')
    b.fill(x,74,z-3,x,74,z+3,'stripped_mangrove_log[axis=z]')
    for side in (-1,1):
        face='east' if side<0 else 'west'
        b.fill(x+5*side,69,z-1,x+5*side,69,z+1,f'stone_brick_stairs[facing={face}]')
        a=x+side
        b.fill(a,74,z-3,a,74,z+3,'mangrove_slab[type=top]')
        b.fill(a,75,z-3,a,75,z+3,'cut_sandstone')
        e=x+2*side
        b.fill(e,74,z-2,e,74,z+2,'cut_sandstone_slab[type=top]')
        for h in (-1,1):
            c=z+3*h
            b.fill(a,69,c,x,70,c,'smooth_stone')
            b.fill(a,71,c,x,73,c,RED)
            b.set(a,74,c,'cut_sandstone')
            b.set(e,74,c,f'sandstone_stairs[facing={face},half=top]')
            b.set(e,75,c,'cut_sandstone_slab')
            # 低台两侧收成半级，便于从夹道转入。
            turn='south' if h<0 else 'north'
            b.fill(e,69,c,x+4*side,69,c,f'stone_brick_stairs[facing={turn}]')
            b.set(a,75,c+h,'cut_sandstone_slab[type=top]')
            # 露白石脚，朱框收在檐下。开扉贴墙内侧，门外不另作廊柱。
            b.set(a,70,c-h,'polished_diorite')
            if (x-340)*side<0:
                b.fill(a,71,c-h,a,73,c-h,'mangrove_planks')
        c=z+side*2
        b.set(x,70,c,'polished_diorite')
        b.fill(x,71,c,x,73,c,'stripped_mangrove_log')
        b.fill(x-4,69,z+side*2,x-2,69,z+side*2,'smooth_stone')
        b.fill(x+2,69,z+side*2,x+4,69,z+side*2,'smooth_stone')


def _anyou_back_quarters(b,s):
    """035-1 外垣转角的七间短排。南折墙围合，内外垣间另留一条夹道。"""
    from timber import _Frame,_roof
    x,z=340+114*s,462
    t=_Frame(b,x,z,'w' if s>0 else 'e')
    # 两侧均从图北数，临小院的三处加粗短笔作第二、四、七间门口。
    rear=x+4*s
    front=x-4*s
    axes=(439,445,452,458,466,472,479,485)
    post='stripped_spruce_log'
    b.fill(x-5,69,438,x+5,69,486,STONE)
    b.fill(x-3,69,440,x+3,69,484,'spruce_planks')
    b.fill(rear,70,439,rear,75,485,'white_terracotta')
    b.fill(rear,70,439,rear,70,485,STONE)
    for c in (439,485):
        b.fill(x-4,70,c,x+4,75,c,'white_terracotta')
        b.fill(x-4,70,c,x+4,70,c,STONE)
    for c in axes:
        for i in (rear,front):
            b.set(i,70,c,SILL)
            b.fill(i,71,c,i,74,c,post)
        b.fill(x-5,75,c,x+5,75,c,'spruce_log[axis=x]')
        b.fill(x-2,76,c,x+2,76,c,post+'[axis=x]')
    for a in (front,rear):
        b.fill(a,75,439,a,75,485,'dark_oak_log[axis=z]')
    b.fill(x,77,439,x,77,485,'spruce_log[axis=z]')
    for j,(lo,hi) in enumerate(zip(axes,axes[1:]),1):
        a=front
        mid=(lo+hi)//2
        b.fill(a,70,lo+1,a,70,hi-1,'stone_bricks')
        b.fill(a,71,lo+1,a,71,hi-1,post+'[axis=z]')
        b.fill(a,72,lo+1,a,73,hi-1,'white_stained_glass_pane')
        b.fill(a,74,lo+1,a,74,hi-1,'spruce_fence')
        if j not in (2,4,7):
            b.fill(a,72,mid,a,73,mid,post)
            continue
        b.fill(a,70,mid-1,a,74,mid+1,'air')
        b.fill(a,74,mid-2,a,74,mid+2,post+'[axis=z]')
        for h in (-2,2):
            b.fill(a,70,mid+h,a+s,73,mid+h,'spruce_planks')
            b.fill(a,72,mid+h,a+s,73,mid+h,'spruce_fence')
        face='west' if s<0 else 'east'
        b.fill(a-s,69,mid-1,a-s,69,mid+1,f'stone_brick_stairs[facing={face}]')
    # 室内无分间签，不排满隔墙。两道靠后檐的浅隔断在前部留路。
    for c in (452,472):
        b.fill(rear-s,70,c,rear-3*s,71,c,'spruce_planks')
        b.fill(rear-s,72,c,rear-3*s,74,c,'spruce_fence')
        b.fill(rear-3*s,70,c,rear-3*s,74,c,post)
    _roof(t,76,47,9,1,'gable','gray','service',tuple(a-z for a in axes))
    # 图上折墙南段不注门宽，留南口接原路线。墙外仍通后垣。
    inner=x-12*s
    outside=x+5*s
    wall(b,inner,69,437,inner,492,5,'red','yellow')
    m=x-4*s
    for i,k in ((outside,m+3*s),(inner,m-3*s)):
        wall(b,i,69,492,k,492,5,'red','yellow')
    for c in (-3,3):
        b.fill(m+c,69,492,m+c,73,492,post)
    b.fill(m-3,74,492,m+3,74,492,post+'[axis=x]')
    b.fill(m-3,75,491,m+3,75,493,'cut_sandstone_slab')
    b.fill(m-3,75,492,m+3,75,492,'cut_sandstone')
    b.fill(m-1,68,487,m+1,68,496,'andesite')
    b.fill(front-2*s,68,447,front-3*s,68,487,'coarse_dirt')
    b.fill(m,68,487,front-3*s,68,488,'andesite')


def _court_office(b,x,z,s):
    """035-1 相向的五间朝房。前廊三格，背墙封实。"""
    # 同治《工程做法册》五间合56尺，室深16尺5寸，外前廊4尺。
    # 轴间为7、7、8、7、7，进深10+3。地盘内侧檐柱一列，后部不留穿堂。
    hall(b,x,69,z,37,14,bays=5,roof='gable',tile='yellow',style='temple',
         facing='w' if s>0 else 'e',base=1,h=7,overhang=2,interior=False)
    rear=x+s*6
    for i in range(-18,19):
        if abs(i) in (4,11,18):
            continue
        b.set(rear,70,z+i,'stone_bricks')
        b.fill(rear,71,z+i,rear,74,z+i,RED)
    b.fill(rear+2*s,69,z-3,rear+2*s,69,z+3,'air')
    # 朝房图上没有成组挂灯的确证，斗下只留承木。
    for a in range(x-10,x+11):
        for c in range(z-18,z+19):
            for h in range(72,76):
                if (b.get(a,h,c) or '').startswith('lantern'):
                    b.set(a,h,c,'air')
    # 取“七檩前落金挑山顶”。山墙以外再伸两格檩头和瓦披。
    for k in (-1,1):
        g=z+18*k
        for v in range(-8,10):
            a=x-s*v
            inner=g-k
            h=max(y for y in range(75,88) if b.get(a,y,inner) not in (None,'air'))
            crown=[(y,b.get(a,y,g)) for y in range(h,88) if b.get(a,y,g) not in (None,'air')]
            b.fill(a,h,g,a,87,g,'air')
            b.fill(a,h,g,a,h,g+k,b.get(a,h,inner))
            b.set(a,h-1,g+k,b.get(a,h-1,inner) or 'cut_sandstone')
            b.set(a,h-1,g+2*k,'cut_sandstone')
            for y,mat in crown:
                b.set(a,y,g+2*k,mat)
            if not crown:
                b.set(a,h,g+2*k,'cut_sandstone')
            if v in (-6,-4,-2,0,2,4,7):
                b.fill(a,h-2,g,a,h-2,g+2*k,'stripped_mangrove_log[axis=z]')
    # 035-1 前落金一线与檐柱对齐。三格深檐廊在柱内侧保持两格净道。
    cols=(-18,-11,-4,4,11,18)
    front=x-7*s
    a=x-4*s
    for i in cols:
        b.fill(x+6*s,75,z+i,front-s,75,z+i,'stripped_mangrove_log[axis=x]')
        b.set(front,74,z+i,'chiseled_sandstone')
        for j in (-1,1):
            if abs(i+j)<18:
                b.set(front,74,z+i+j,'dark_prismarine_stairs[half=top,facing=%s]'%(
                    'north' if j>0 else 'south'))
    # 工程做法册记“檐端一斗二升麻叶”。各柱上两小斗只用出挑和承木表其层次。
    for i in range(-17,18):
        if i not in cols:
            b.set(front,73,z+i,'stripped_mangrove_log[axis=z]')
            b.set(a,74,z+i,'dark_oak_log[axis=z]')
    for l,r in zip(cols,cols[1:]):
        if l<0<r:continue
        for i in range(l+1,r):
            b.set(a,70,z+i,'stone_bricks')
            b.set(a,71,z+i,'stripped_mangrove_log[axis=z]')
            if i in ((l+r)//2,(l+r+1)//2):
                b.fill(a,72,z+i,a,73,z+i,'mangrove_planks')
            else:
                b.set(a,72,z+i,'white_stained_glass_pane')
                b.set(a,73,z+i,'mangrove_fence')
    # 明间两侧板扇向室内折，朝房不设神位、祭器。
    for i in (-3,3):
        b.fill(a,70,z+i,a+s,73,z+i,'mangrove_planks')
        b.fill(a,71,z+i,a+s,72,z+i,'mangrove_fence')
    b.fill(a,73,z-2,a,73,z+2,'mangrove_fence')
    # 纵檩由两山露头连通，檩下以横梁承托。
    for v in (-6,-4,-2,0,2,4,7):
        a=x-s*v
        h=max(y for y in range(75,88) if b.get(a,y,z+17) not in (None,'air'))
        b.fill(a,h-2,z-17,a,h-2,z+17,'stripped_mangrove_log[axis=z]')
        for i in cols[1:-1]:
            if h>78:
                b.fill(a,76,z+i,a,h-3,z+i,'stripped_dark_oak_log')
    # 准底前面通廊，檐下留南北通路。两山落地踏口避开角柱。
    for sign in (-1,1):
        edge=z+sign*18
        face='north' if sign>0 else 'south'
        b.fill(front+s,69,edge,front+2*s,69,edge+sign,SILL)
        b.fill(front+s,69,edge+2*sign,front+2*s,69,edge+2*sign,
               f'polished_andesite_stairs[facing={face}]')
        b.fill(front+s,70,edge,front+2*s,73,edge,'air')
        b.fill(front+s,74,edge,front+2*s,74,edge,'dark_prismarine')
    # 门口只留中央一座，原画像不见两端有额或单独礼器。
    for i in cols:
        b.set(front,70,z+i,'smooth_sandstone')
        b.fill(front,71,z+i,front,73,z+i,'stripped_mangrove_log')
        b.set(front-s,74,z+i,'dark_prismarine_stairs[half=top,facing='+
              ('east' if s>0 else 'west')+']')
        b.fill(front+s,75,z+i,front+3*s,75,z+i,'stripped_mangrove_log[axis=x]')
    # 金柱与檐柱之间抬枋，背墙收齐台明，前廊门槛平通。
    a=x-4*s
    for i in cols:
        b.set(a,70,z+i,'smooth_sandstone')
        b.fill(a,71,z+i,a,74,z+i,'stripped_mangrove_log')
    for j in (-3,3):
        b.fill(a+2*s,70,z+j,a+2*s,71,z+j,'mangrove_planks')
        b.fill(a+2*s,72,z+j,a+2*s,73,z+j,'mangrove_fence')
        b.fill(a,74,z+j,a+2*s,74,z+j,'stripped_mangrove_log[axis=x]')
    for v in range(1,4):
        b.fill(a-v*s,69,z-17,a-v*s,69,z+17,'smooth_stone')
    b.fill(front-2*s,69,z-2,front-2*s,69,z+2,'stone_brick_stairs[facing='+
           ('east' if s>0 else 'west')+']')
    b.fill(front-3*s,68,z-1,front-9*s,68,z+1,'andesite')


def _well_house(b,x,z,s):
    """035-1 方井亭，绢本17与水粉19所见四柱、短脊、三面低栏。"""
    # 正檐与檐柱间距的比值取绢本西井亭近似值。四柱上承短脊黄瓦顶。
    roof=B()
    hall(roof,x,69,z,9,7,bays=1,roof='hip',tile='yellow',style='temple',
         base=1,h=6,overhang=1,interior=False)
    for (a,y,c),block in roof.blocks.items():
        if 75<=y:
            b.set(a,y,c,block)
    b.fill(x-4,69,z-4,x+4,69,z+4,'polished_diorite')
    b.fill(x-3,69,z-3,x+3,69,z+3,'smooth_stone')
    # 035-1 两亭井心居中，阙口相向。绢本17及卷565页33低横栏止于角柱。
    for i in (-1,1):
        b.fill(x-2,70,z+3*i,x+2,70,z+3*i,'mangrove_slab[type=top]')
        b.set(x-3*s,70,z+2*i,'stripped_mangrove_log')
    b.fill(x+s*3,70,z-2,x+s*3,70,z+2,'mangrove_slab[type=top]')
    b.fill(x-5*s,69,z-1,x-5*s,69,z+1,
           'stone_brick_stairs[facing=%s]'%('east' if s>0 else 'west'))
    # 露明朱柱和蓝地浅心枋。檐枋止于瓦下，翼角承木另出一跳。
    for i in (-1,1):
        for j in (-1,1):
            u,v=x+3*i,z+3*j
            b.set(u,70,v,'chiseled_quartz_block')
            b.fill(u,71,v,u,73,v,RED)
            b.set(u,74,v,'chiseled_sandstone')
            b.set(u-i,73,v,'dark_prismarine_stairs[half=top,facing=%s]'%(
                'east' if i>0 else 'west'))
            b.set(u,73,v-j,'dark_prismarine_stairs[half=top,facing=%s]'%(
                'south' if j>0 else 'north'))
            b.set(u+i,74,v,'dark_prismarine_stairs[half=top,facing=%s]'%(
                'west' if i>0 else 'east'))
            b.set(u,74,v+j,'dark_prismarine_stairs[half=top,facing=%s]'%(
                'north' if j>0 else 'south'))
        for q in range(-2,3):
            inner='cut_sandstone' if q==0 else 'blue_terracotta' if abs(q)==1 else GREEN
            b.set(x+3*i,74,z+q,inner)
            b.set(x+q,74,z+3*i,inner)
            # 青地红间，所见点数不足以定斗口。
            trim=RED if abs(q)==2 else inner
            b.set(x+4*i,74,z+q,trim)
            b.set(x+q,74,z+4*i,trim)
        # 短檐翼角由侧面挑出，端部上翘。黄琉璃以两种亮度概括。
        for j in (-1,1):
            tip=x+5*i
            face='west' if i<0 else 'east'
            b.set(tip,75,z+4*j,'dark_prismarine_stairs[half=top,facing=%s]'%
                  ('south' if j<0 else 'north'))
            b.set(tip,76,z+4*j,'sandstone_stairs[facing=%s]'%face)
            b.set(x+4*i,75,z+4*j,'yellow_terracotta')
            b.set(tip,75,z+3*j,'yellow_terracotta')
    # 台面外缘与平石相接，伸进口的一阶留出三格，入口外明铺两条短石。
    b.fill(x-4*s,69,z-1,x-4*s,69,z+1,'smooth_stone')
    for j in (-2,2):b.set(x-5*s,69,z+j,'polished_diorite_slab')
    # 井口暗心。准底与刻图的井缘连续成圈。角部低半格，井心仍留实底。
    for i in (-1,1):
        b.set(x+i,70,z,'polished_diorite_stairs[facing=%s]'%('east' if i<0 else 'west'))
        b.set(x,70,z+i,'polished_diorite_stairs[facing=%s]'%('south' if i<0 else 'north'))
        for j in (-1,1):
            b.set(x+i,70,z+j,'polished_diorite_slab')
    b.set(x,69,z,'polished_blackstone')
    b.set(x,70,z,'cauldron')


def _ceremonial_way(b):
    x,z=P(149,471)
    # 三坊所围为石铺甬道，前至三桥，北达随墙三门。
    b.fill(x-32,68,z-27,x+32,68,z+31,'smooth_stone')
    for i in (-24,-13,13,24):
        b.fill(x+i,68,z-27,x+i,68,z+31,SILL)
    for s in (-1,1):
        _wood_arch(b,x+s*30,z,s)
        _walk(b,(149+s*8,471),(149+s*15,471),width=5)
        a,c=P(149+s*15,464)
        b.fill(a-2,69,c-1,a+2,73,c+1,'air')
        b.fill(a-3,74,c-1,a+3,74,c+1,GREEN)
        # 035-1 的井亭较门内燎亭偏外，靠近左右夹墙，退开内河三格。
        _well_house(b,x+90*s,621,s)
        _qilin(b,x+22*s,710)
    # 外坊北题见《日下旧闻考》引文。南坊和两侧坊均取两面，三木坊额面次序推拟。
    _wood_arch(b,x,z+24,0)
    # 低丘围合，四华表与坊同在一片平坪，勿让山坡在柱间隆起。
    _land(b,134,509,164,529)
    a,c=P(149,517)
    _glazed_front(b,a,c)
    _liuli_doors(b,x,P(149,464)[1])
    _anyou_landings(b)


def _zhifu(b):
    """外三桥东南，西向三间。035-1 殿前一踏跺，两山各两道短线接院垣。"""
    from timber import _Frame,_roof
    _land(b,161,496,169,506)
    _walk(b,(149,501),(166,501))
    # 外三桥与两匾不移动。西门在原折线上取一间，南北墙各收四格。
    post='stripped_mangrove_log'
    beam=post+'[axis=z]'
    across=post+'[axis=x]'
    for s in (-1,1):
        v=852+16*s
        wall(b,388,69,852+3*s,388,v,6,'red','yellow')
        wall(b,388,69,v,417,v,6,'red','yellow')
        # 两山外的短墙仅取低垣，未见廊顶依据。内侧贴近前后柱。
        for a in (404,413):
            wall(b,a,69,852+11*s,a,v-s,4,'red','yellow')
        b.fill(399,68,852+5*s,400,68,852+12*s,'andesite')
    wall(b,417,69,836,417,868,6,'red','yellow')
    # 单间门的门扇向内收在两侧，柱脚落石。前后留一阶，正对原殿门。
    b.fill(385,69,849,391,69,855,SILL)
    for side in (-1,1):
        a=388+3*side
        z=852+3*side
        b.fill(385,70,z,391,74,z,RED)
        b.fill(385,70,z,391,70,z,'stone_bricks')
        b.fill(385,75,z,391,75,z,across)
        b.fill(a,75,849,a,75,855,beam)
        b.fill(a,74,849,a,74,855,'dark_prismarine')
        for j in (385,391):
            b.set(j,70,z,'smooth_stone')
            b.fill(j,71,z,j,74,z,post)
        b.fill(388,70,852+2*side,390,73,852+2*side,'mangrove_planks')
        b.fill(388,74,852+2*side,390,74,852+2*side,across)
        b.fill(a+side,69,850,a+side,69,854,'polished_andesite_stairs[facing='+
               ('west' if side>0 else 'east')+']')
    b.fill(388,75,849,388,75,855,beam)
    _roof(_Frame(b,388,852,'w'),76,7,7,1,'xie','yellow','palace',(-3,3))
    # 三间殿。明间宽六、次间各七格，收进两格安槛窗，背面不另辟后门。
    axes=(842,849,855,862)
    b.fill(402,69,841,415,69,863,STONE)
    b.fill(403,69,842,414,69,862,SILL)
    b.fill(406,69,843,413,69,861,'spruce_planks')
    b.fill(401,69,849,401,69,855,'polished_andesite_stairs[facing=east]')
    b.fill(414,70,842,414,76,862,RED)
    b.fill(414,70,842,414,70,862,STONE)
    for z in (842,862):
        b.fill(404,70,z,414,76,z,RED)
        b.fill(404,70,z,414,70,z,STONE)
    for l,r in ((842,849),(855,862)):
        b.fill(405,70,l+1,405,70,r-1,STONE)
        b.fill(405,71,l+1,405,71,r-1,'mangrove_planks')
        b.fill(405,72,l+1,405,74,r-1,'white_stained_glass_pane')
        b.fill(405,75,l+1,405,75,r-1,'mangrove_fence')
        for i in (2,5):
            b.fill(405,72,l+i,405,74,l+i,post)
    for a in (403,405,414):
        b.fill(a,76,842,a,76,862,'dark_prismarine' if a==403 else beam)
        b.fill(a,77,842,a,77,862,'dark_oak_log[axis=z]')
        for z in axes:
            b.set(a,70,z,'smooth_sandstone')
            b.fill(a,71,z,a,75,z,post)
            if a==403:
                b.set(a,75,z,'chiseled_sandstone')
                b.set(a-1,76,z,'dark_prismarine_stairs[half=top,facing=east]')
    for z in axes:
        b.fill(402,77,z,415,77,z,across)
        b.fill(406,78,z,411,78,z,across)
        b.fill(408,79,z,409,79,z,across)
    for s in (-1,1):
        c=852+2*s
        b.fill(405,70,c,407,71,c,'mangrove_planks')
        b.fill(405,72,c,407,74,c,'mangrove_fence')
        b.fill(405,75,c,407,75,c,across)
    b.fill(405,75,850,405,75,854,'mangrove_fence')
    b.fill(403,75,849,403,75,855,beam)
    b.fill(408,80,842,408,80,862,beam)
    _roof(_Frame(b,408,852,'w'),78,21,13,2,'gable','yellow','palace',(-10,-3,3,10))
    # 沿用原更衣侧屏、挂衣横木与坐具。未据此定御座、神位或祭器。
    x,z=408,852
    b.fill(x-1,70,z-8,x-1,73,z-4,OAK)
    b.fill(x-1,71,z-7,x-1,72,z-5,'smooth_sandstone')
    for j in (-8,-5):
        b.fill(x+3,70,z+j,x+3,72,z+j,'dark_oak_fence')
    b.fill(x+3,73,z-9,x+3,73,z-4,'dark_oak_log[axis=z]')
    b.fill(x+2,70,z+5,x+2,70,z+8,'dark_oak_stairs[facing=east]')
    for u,d,label in ((161,3,'致孚門'),(166,5,'致孚殿')):
        x,z=P(u,501)
        b.fill(x-d,74,z-2,x-d,74,z+2,'blue_terracotta')
        b.plaque(x-d-1,74,z,label,facing='west')


def _anyou_gate144(b):
    """035-1 安佑门五间三道，前后三阶。绢本十七及御製诗折页校三门和尽间。"""
    x,z=340,608
    # 保留屋架、柱网、原额及中路净空。旧次间前后窗落在左右阶轴上。
    for d in (-1,1):
        b.fill(x+6*d,72,600,x+12*d,79,600,'air')
        b.fill(x+4*d,72,600,x+4*d,79,600,'air')
        b.fill(x+4*d,72,613,x+20*d,79,613,'air')
    # 南檐青绿额枋下分列浅色短托，保留柱端旧灯和明间额心。
    for d in (-1,1):
        for j in (5,13,21):
            for t in (-1,1):
                a=x+d*j+t
                if abs(a-x)>21:continue
                b.set(a,79,616,'sandstone_stairs[facing='+('east' if t<0 else 'west')+',half=top]')
        for j in (9,17):
            u=x+d*j
            b.set(u,80,616,'chiseled_sandstone')
            b.set(u,81,617,'dark_prismarine_slab[type=top]')
    # 南檐尽间槛窗在外柱间，三扇门列退在中柱。后尽间照前面作。
    for d in (-1,1):
        b.fill(x+21*d,72,613,x+21*d,72,615,STONE)
        b.fill(x+21*d,73,613,x+21*d,79,615,'white_terracotta')
        for v in (600,616):
            for j in range(14,21):
                u=x+j*d
                b.fill(u,72,v,u,73,v,'prismarine_bricks')
                b.set(u,74,v,'stripped_mangrove_log[axis=x]')
                b.fill(u,75,v,u,78,v,'mangrove_planks' if j%2 else 'white_stained_glass_pane')
                b.set(u,79,v,'stripped_mangrove_log[axis=x]')
        # 两端木作只到中柱，侧墙原接头不折入门道。
        for j in (5,13):
            u=x+j*d
            b.set(u,72,z,'smooth_sandstone')
            b.fill(u,73,z,u,80,z,RED)
            b.set(u,79,z+1,'chiseled_sandstone')
            b.set(u,80,z+1,GREEN)
        b.fill(x+14*d,72,z,x+20*d,73,z,'prismarine_bricks')
        b.fill(x+14*d,74,z,x+20*d,78,z,'yellow_terracotta')
        b.fill(x+14*d,79,z,x+20*d,79,z,'stripped_mangrove_log[axis=x]')
        b.fill(x+13*d,80,z,x+21*d,80,z,GREEN)
    # 折页可辨三道退进的板门。朱扇向北收开，金色短钉只表排布。
    b.fill(x-13,80,z,x+13,80,z,'stripped_mangrove_log[axis=x]')
    b.fill(x-21,81,z,x+21,81,z,'stripped_mangrove_log[axis=x]')
    for c,r in ((331,3),(340,4),(349,3)):
        for d in (-1,1):
            u=c+r*d
            b.fill(u,72,z-r+1,u,79,z,'mangrove_planks')
            b.fill(u,72,z,u,79,z,'stripped_mangrove_log')
            face='east' if d<0 else 'west'
            for v in range(z-r+1,z):
                for h in (73,75,77):
                    b.set(u-d,h,v,'birch_button[face=wall,facing='+face+']')
            b.set(u,78,z+1,'sandstone_stairs[facing='+('west' if d<0 else 'east')+',half=top]')
            b.set(u-d,79,z+1,'chiseled_sandstone')
            b.set(u,79,z+1,'cut_sandstone')
    # 台面仍高三格。明间原阶不动，东西两次间依准底展至相同踏宽。
    # 白栏从端墙折至最外一对阶，阶旁斜下。相邻两道各收一栏。
    for d in (-1,1):
        v=z+9*d
        f='north' if d>0 else 'south'
        for side in (-1,1):
            c=x+side*9
            for i in (-3,-2,2,3):
                for j in range(1,4):
                    q=v+j*d
                    if j<3:b.fill(c+i,69,q,c+i,71-j,q,STONE)
                    b.set(c+i,72-j,q,'stone_brick_stairs[facing='+f+']')
            for j in range(13,23):
                u=x+j*side
                b.set(u,71,v,'quartz_bricks')
                _anyou_stone_rail(b,u,71,v,j in (13,16,19,22))
            u=x+22*side
            for j in range(1,9):
                q=z+j*d
                b.set(u,71,q,'quartz_bricks')
                _anyou_stone_rail(b,u,71,q,j in (1,5))
            for j in (4,5,13):
                u=x+j*side
                if j<13:
                    b.set(u,72,v,'quartz_pillar')
                    b.set(u,73,v,'smooth_quartz_slab')
                for k in range(1,4):
                    q=v+k*d
                    h=72-k
                    b.fill(u,69,q,u,h,q,'quartz_bricks')
                    b.set(u,h+1,q,'smooth_quartz_stairs[facing='+f+']')
                    if k==3:
                        b.set(u,h+1,q,'chiseled_quartz_block')
                        b.set(u,h+2,q,'smooth_quartz_slab')


def _anyou_rear141(b):
    """准底北墙中门与后垣排房。门名为方位描述，门扇、檐色和内檐构件推拟。"""
    # 样035-1后垣中段两端垛内交叉笔。样1704、1203和故宫书00005462同位。
    # 新门只在外垣一重，内垣仍实。门外就是山脚，不外接甬道。
    x,z=340,436
    b.fill(x-2,69,z,x+2,73,z,'air')
    b.fill(x-2,68,z-1,x+2,68,z+1,SILL)
    b.fill(x-2,69,z,x+2,69,z,'smooth_stone_slab')
    for s in (-1,1):
        a=x+s*3
        b.fill(a,69,z-1,a+s,69,z+1,'smooth_stone')
        b.fill(a+s,70,z-1,a+s,74,z+1,RED)
        b.fill(a,70,z-1,a,73,z+1,'stripped_mangrove_log')
        # 门扇收入内侧。两垛外侧不起独立门楼。
        b.set(a,70,z,'polished_diorite')
        b.fill(x+2*s,69,z+1,x+2*s,72,z+1,'mangrove_planks')
        b.set(x+2*s,73,z+1,'stripped_mangrove_log[axis=z]')
        b.fill(x+2*s,69,z+2,x+2*s,72,z+2,'mangrove_planks')
        b.set(x+2*s,73,z+2,'stripped_mangrove_log[axis=z]')
        b.set(a,69,z+2,'stone_brick_stairs[facing=north]')
        b.set(a,69,z-2,'stone_brick_stairs[facing=south]')
    for s in (-1,1):
        c=z+s
        side='south' if s<0 else 'north'
        b.fill(x-3,74,c,x+3,74,c,'stripped_mangrove_log[axis=x]')
        b.fill(x-5,75,c,x+5,75,c,'cut_sandstone')
        b.fill(x-4,75,c+s,x+4,75,c+s,'cut_sandstone_slab')
        for d in (-1,1):
            for j in (3,4):
                b.set(x+j*d,74,c+s,f'sandstone_stairs[facing={side},half=top]')
            b.set(x+5*d,75,c+s,'cut_sandstone')
            b.set(x+5*d,76,c,'cut_sandstone_slab')
    b.fill(x-2,74,z+2,x+2,74,z+2,'dark_oak_slab[type=top]')
    b.fill(x-3,74,z,x+3,74,z,'dark_oak_log[axis=x]')
    b.fill(x-4,75,z,x+4,75,z,'cut_sandstone')
    b.fill(x-4,76,z,x+4,76,z,'cut_sandstone')
    # 两列七间房由北数二、四、七间见短笔，第四处明显较长。只调中口。
    for s in (-1,1):
        a=340+110*s
        face='west' if s<0 else 'east'
        b.fill(a,74,459,a,74,465,'stripped_spruce_log[axis=z]')
        for d in (-1,1):
            c=462+2*d
            b.fill(a,70,c,a+s,73,c,'air')
            b.set(a-s,69,c,f'stone_brick_stairs[facing={face}]')
            b.set(a,70,c+d,SILL)
            b.fill(a,71,c+d,a,73,c+d,'stripped_spruce_log')
            b.fill(a+s,70,c+d,a+s,71,c+d,'spruce_planks')
            b.fill(a+s,72,c+d,a+s,73,c+d,'spruce_fence')
            b.set(a+s,74,c+d,'stripped_spruce_log[axis=x]')
            turn='north' if d<0 else 'south'
            b.set(a,73,c,f'spruce_stairs[facing={turn},half=top]')
            b.set(a,75,462+3*d,'stripped_mangrove_log[axis=z]')
        b.fill(a,75,460,a,75,464,'stripped_mangrove_log[axis=z]')
    # 西垣外三间，横向两线仍按分间。两次间取短槛和透棂，明间口前后不隔断。
    for c in (538,546):
        for a in (205,209):
            b.set(a,70,c,'spruce_planks')
            b.fill(a,71,c,a,72,c,'spruce_fence')
            b.set(a,73,c,'stripped_spruce_log[axis=x]')
        b.fill(206,73,c,208,73,c,'spruce_slab[type=top]')
        b.fill(206,74,c,208,74,c,'stripped_spruce_log[axis=x]')


def _anyou_quarters182(b):
    """安佑宫后两院。只补门边承木、山面收瓦与柱脚，不穿夹道墙。"""
    for s in (-1,1):
        x=340+114*s
        a=x-4*s
        # 59/43 西排朱色檐下横线，东排类推。035-1 的三个短笔仍按二、四、七间。
        b.fill(a,75,439,a,75,485,'stripped_mangrove_log[axis=z]')
        for mid in (448,482):
            for j in (-2,2):
                z=mid+j
                # 原二、七间用门扇透棂直接顶过梁。扇留在门里，口边补立框。
                b.set(a,70,z,SILL)
                b.fill(a,71,z,a,73,z,'stripped_spruce_log')
                b.set(a+s,74,z,'stripped_spruce_log[axis=x]')
        for j in (-3,3):
            b.set(a+j,69,492,SILL)
        # 水粉本和诗册可见短排山面上沿、起翘的脊端。灰瓦收边，浅色带顺坡托接。
        for z,d in ((439,-1),(485,1)):
            for dx in range(-4,5):
                y=(79,78,77,76,76)[abs(dx)]
                if 0<abs(dx)<4:
                    inward,outward=('east','west') if dx<0 else ('west','east')
                    edge=f'polished_andesite_stairs[facing={outward},half=top]'
                    tile=f'polished_deepslate_stairs[facing={inward}]'
                else:
                    edge='polished_andesite_slab[type=top]'
                    tile='polished_deepslate' if dx==0 else 'polished_deepslate_slab'
                b.set(x+dx,y-1,z+d,edge)
                b.set(x+dx,y,z+d,tile)
            b.set(x,80,z,'deepslate_tiles')
            b.set(x,80,z+d,'polished_deepslate')
            b.set(x,81,z+d,'deepslate_tile_slab')
            b.set(x,81,z,'deepslate_tile_stairs[facing='+('north' if d<0 else 'south')+']')


def finish_anyou_shoulders182(A,low,ox=0,oz=0):
    """035-1 画屋后两肩从西坡回抱。按原地势续低鞍，不用房基压低山脚。"""
    from blockstates import NAME,sid
    soil,cap=sid('dirt'),sid('grass_block')
    changed=0
    # 每行是 X193 至199 的最低草皮块高（减68）。北肩较长，南肩较短。
    for z0,rows in (
        (517,('0011111','0122222','0222222','2222222','2222223',
              '2222233','2222333','2222333','2222233','2222223',
              '2222222','0222222','0122222','0011111')),
        (556,('0011111','0122222','0222222','2222222','2222223',
              '2222223','0222222','0122222','0011111'))):
        for j,row in enumerate(rows):
            for x,num in enumerate(row,193):
                top=68+int(num)
                if top==68:continue
                p=A[z0+j-oz,:,x-ox]
                if p[top-low] in (soil,cap):continue
                h=top
                while h>=68 and NAME[int(p[h-low])] in ('air','grass','fern','blue_orchid','poppy','dandelion'):
                    h-=1
                if h<68 or p[h-low]!=cap or NAME[int(p[top+1-low])]!='air':
                    raise ValueError(('安佑宫西坡地表变化',x,z0+j,top))
                plant=p[h+1-low]
                p[h-low:top-low]=soil
                p[top-low]=cap
                p[top+1-low]=plant
                changed+=1
    return changed


def _anyou(b):
    # 035-1 总图。外墙、内垣、两重石桥、三木坊和南端琉璃坊分开落位。
    _land(b,119,397,180,460)
    # 样1704、1203两侧跨渠处。西接西北门来路，东止于水中山地。
    # 035-1与样1203，侧门横对两配殿正阶。桥位照旧，只收短山脚转弯段。
    _walk(b,(97,438),(100,441),(101,444),(103.25,444))
    _walk(b,(108.75,444),(112,444),(115,439),(115,429.5),(119,429.5))
    _walk(b,(179,429.5),(183.5,429.5),(184,436),(186,439),(188.5,439))
    _walk(b,(193.5,439),(196,439),(198,436))
    _anyou_crossing(b,106,444,3,'west_link')
    _anyou_crossing(b,191,439,3,'east_link')
    _western_three(b)
    _court_canals(b)
    _walk(b,(127,435),(171,435),width=7)
    _walk(b,(127,425),(171,425),width=7)
    _wall(b,(125,400),(173,400),height=8,color='red',tile='yellow')
    for end,s in ((119,-1),(179,1)):
        _wall(b,(149,397),(end,397),(end,427.5),height=8,color='red',tile='yellow')
        _wall(b,(end,431.5),(end,464),(149+4*s,464),height=8,color='red',tile='yellow')
        _wall(b,(149+24*s,400),(149+24*s,440),(149+5*s,440),
              height=8,color='red',tile='yellow')
        _memorial_wing(b,s)
        # 准底两列朝房背墙距外垣约十六格。后垣两头另有七间短排。
        _court_office(b,340+98*s,668,s)
        _anyou_back_quarters(b,s)
        _stele_pavilion(b,s)
        _anyou_side_gate(b,*P(end,429.5))
        _gate(b,149+15*s,440,11,'yellow','temple')
        # 样1704、1203均以四个方座画平面，较准底的正立面混画更宜量距。
        _huabiao(b,149+9.5*s,509.5)
        _huabiao(b,149+9.5*s,527.5)
        # 《乾隆御品圆明园》页167、绢本十七、原址照片。留中轴和柱前净地。
        for dx,dz in ((52,892),(47,904),(55,922),(48,937),(54,953),(25,887)):
            _tree(b,149+s*dx/4,288+(dz+2*s)/4)
        for u in (8,12):
            for v in (427,431,437):
                _tree(b,149+s*u,v)
        for v in (469,475,481,486):
            _tree(b,149+s*18,v)
    _hall(b,149,440,43,17,5,'temple','xie','yellow',base=3,h=11,interior=False)
    a,c=P(149,440)
    b.fill(a-4,81,c+8,a+4,81,c+8,'stripped_mangrove_log[axis=x]')
    _tablet(b,a,80,c+8,'安佑門')
    _zhifu(b)
    # 明间正殿，九间单层通高。下檐从墙外挑出，檐下另立一周外柱。
    x,z=P(149,410)
    _memorial_platform(b,x,z)
    _hall(b,149,410,89,41,9,'palace','xie','yellow',base=0,h=19,y=73,interior=False,overhang=3)
    # 通用前脸退出，八尺前廊内按原图重设前金柱和五间槅扇。
    b.fill(x-43,73,z+17,x+43,88,z+17,'air')
    # 重檐，下层挑出上层四周。檐柱与正面九间同缝。
    for dx in range(-52,53):
        for dz in range(-28,29):
            k=min(52-abs(dx),28-abs(dz))
            if k>8:
                continue
            Y=83+round(k*.52)+int(abs(dx)>49 and abs(dz)>25)
            b.set(x+dx,Y,z+dz,'yellow_terracotta' if 52-abs(dx)==28-abs(dz) else 'cut_sandstone')
            b.set(x+dx,Y-1,z+dz,'dark_prismarine' if k==0 else 'dark_oak_planks')
    for i in (-1,1):
        for j in (-44,-35,-25,-16,-6,6,16,25,35,44):
            b.fill(x+j,73,z+i*20,x+j,85,z+i*20,RED)
            b.set(x+j,73,z+i*20,'chiseled_quartz_block')
            b.fill(x+j-1,84,z+i*20,x+j+1,85,z+i*20,GREEN)
            b.fill(x+j,84,z+i*20,x+j,84,z+i*24,'stripped_mangrove_log[axis=z]')
    _ancestral_room(b,x,z)
    _forecourt(b,x,z)
    _ceremonial_way(b)
    _anyou_rear141(b)
    _anyou_quarters182(b)
    _anyou_gate144(b)
    _mark(b,'鸿慈永祜',149,431)


def _wenjin(b):
    """问津依咸丰八年二月查勘，东西分走山石径与溪桥。"""
    from timber import _Frame,_roof
    b.land(897,547,919,565)
    # 表二注，明、次间各十、九尺，正身一丈，廊各三尺五寸。
    # 尺折 .64 格，三间共 17.92，进深共 10.88，尾差收在北廊。
    cols=(899,905,911,917)
    b.fill(898,69,547,918,71,560,STONE)
    b.fill(898,72,547,918,72,560,'smooth_stone')
    b.fill(899,72,548,917,72,559,SILL)
    b.fill(905,69,561,911,71,564,STONE)
    b.fill(905,72,561,911,72,564,'smooth_stone')
    # 绢本十八取杂色斜缝石脚、白石分格与檐下青色，不沿袭早图卷棚。
    for a in range(898,919):
        for z in range(547,565):
            e=abs(a-908)
            if z>560 and e>3:continue
            if e==10 or z==547 or z==564 or (z>=560 and e>=3):
                for y in range(69,72):
                    b.set(a,y,z,('sandstone','cut_sandstone','sandstone','smooth_sandstone')[
                        (a+z*3+y+(a*z+y)%3)%4])
    for a in range(905,912):
        b.set(a,73,564,'polished_diorite' if a%2 else 'quartz_slab')
        if a%2:b.set(a,74,564,'polished_diorite_slab')
    for sign in (-1,1):
        for j in range(4):
            z=561+j
            for i in range(4,11):
                u=908+sign*i
                if j<3:b.fill(u,69,z,u,71-j,z,STONE)
                b.set(u,72-j,z,'stone_brick_stairs[facing=north]')
                if i in (4,10):
                    b.set(u,72-j,z,'polished_diorite')
                    b.set(u,73-j,z,'polished_diorite_stairs[facing=north]')
                    if j in (0,3):b.set(u,74-j,z,'polished_diorite_slab')
        b.fill(908+3*sign,73,561,908+3*sign,73,563,'polished_diorite_slab')
        b.fill(908+9*sign,73,552,908+9*sign,73,556,'spruce_fence')
        for i in range(4,9):
            b.set(908+sign*i,73,548,'dark_oak_fence')
    for u in cols:
        b.fill(u,79,547,u,79,560,'dark_oak_log[axis=z]')
        for z in (548,551,557,559):
            b.set(u,73,z,'polished_diorite')
            b.fill(u,74,z,u,77,z,'stripped_warped_stem')
            b.set(u,78,z,'warped_planks')
    for z in (548,551,557,559):
        b.fill(899,79,z,917,79,z,'dark_oak_log[axis=x]')
        for u in cols:
            for d in (-1,1):
                b.set(u+d,78,z,'warped_stairs[half=top,facing='+('west' if d>0 else 'east')+']')
    # 柱中取整后三间等跨，明间通楣净口较宽。沿用厅前后各两点夜间补光。
    for z in (548,559):
        for u in (902,914):
            b.fill(u-1,78,z,u+1,78,z,GREEN)
            b.set(u,77,z,'lantern[hanging=true]')
    b.fill(907,78,559,909,78,559,OAK)
    b.plaque(908,78,560,'問津')
    _roof(_Frame(b,908,553,'s'),80,19,12,2,'xie','gray','study',(-9,-3,3,9))
    _wenjin_stream(b)
    _wenjin_hill(b)
    _wenjin_gap145(b)
    _wenjin_spur156(b)


def _wenjin_spur156(b):
    """问津后冈西股。样036-1的点路自石隙向东北分出。
    只在旧干坡贴磴叠石。桥头到坡顶可借原草坡落脚，不另筑环山大道。
    """
    # 分区写石会抑制近坡起伏。
    # 保留 studyK 的土面等高带，行内由低到高覆盖。高度为表土块 Y。
    bands = (
        (67, ((517,517,916,922),(518,518,915,922),(519,520,914,922),
              (521,521,913,922),(522,522,913,923),(523,524,912,923),
              (525,525,911,923),(526,527,910,923),(528,528,909,923),
              (529,530,908,923),(531,532,907,923),(533,533,906,923),
              (534,534,905,923),(535,536,904,923),(537,537,902,906),
              (538,538,901,903),(539,539,899,902),(540,540,897,900),
              (541,541,897,899))),
        (68, ((517,517,918,921),(518,518,917,921),(519,520,916,921),
              (521,522,915,921),(523,523,914,921),(524,524,914,922),
              (525,525,913,922),(526,527,912,922),(528,528,911,922),
              (529,530,910,922),(531,532,909,922),(533,534,908,922),
              (535,535,910,922),(536,536,908,921))),
        (69, ((517,518,919,919),(519,519,918,919),(520,521,917,919),
              (522,522,916,919),(523,523,916,920),(524,525,915,920),
              (526,526,914,920),(527,528,913,920),(529,529,912,920),
              (530,532,911,920),(533,534,912,920),(535,535,913,918))),
        (70, ((522,523,918,918),(524,524,917,918),(525,525,917,919),
              (526,527,916,919),(528,528,915,919),(529,530,914,919),
              (531,531,913,919),(532,532,914,919))),
        (71, ((528,528,917,917),(529,530,916,917))))
    ground = {}
    for h,runs in bands:
        for z0,z1,x0,x1 in runs:
            b.land(x0,z0,x1,z1,h)
            for z in range(z0,z1+1):
                for x in range(x0,x1+1):
                    ground[x,z] = h

    # 后檐横径靠西的旧石隙，下三磴至水湾，再循西坡折上。
    # 埋根只在原干土中，紧水的石脚下扎至64，不借桥面自动补土。
    def base(x,z,h,m):
        if x==898 and z in (541,542):
            b.fill(x,64,z,x,h-1,z,'andesite')
        b.set(x,h,z,m)
    for x,z,h,f in ((898,543,70,'south'),(898,542,69,'south'),(898,541,68,'south'),
                    (906,537,68,'east'),(911,534,69,'east'),(913,532,70,'north'),
                    (918,533,70,'north'),(918,536,69,'north')):
        if x==898 and z==543:
            b.set(x,h,z,'andesite_stairs[facing=south]')
        else:
            base(x,z,h,'andesite_stairs[facing='+f+']')
    # 低路以碎石泥土为主，升至脊前即散，东肩只露两级。
    for z,left,right in ((540,898,900),(539,900,902),(538,902,903),(537,902,905),
                         (537,907,910),(536,909,910),(535,910,911),
                         (534,910,910),(534,912,913),(533,913,913),
                         (531,913,915),(531,917,917)):
        for x in range(left,right+1):
            h=ground.get((x,z),68)
            m=('coarse_dirt','andesite','stone','gravel','coarse_dirt')[(x*x+3*z)%5]
            b.set(x,h,z,m)

    # 两列石笔收成分叉。临水一股断开露土，内股接原后檐岩带。
    # 每条列的是起点和露石层数。上下错缝，留出望向水湾的低缺，不以石通铺土山。
    for z,start,heights in (
        (540,901,(1,1)), (539,903,(1,2)), (538,904,(1,2,3,2,1)),
        (539,906,(2,)), (536,912,(1,2,1)), (537,911,(1,2,3,3,1)),
        (538,912,(2,3,4,3,1)), (539,913,(1,2)),
        (535,905,(1,2,1)), (534,906,(1,2,3,1)), (533,908,(1,2,1)),
        (531,910,(1,)), (530,910,(1,2,1)),
        (529,911,(1,2,2)), (528,913,(1,)),
        (528,917,(1,)), (529,915,(1,2,3,1)), (530,915,(1,2,1))):
        for j,rise in enumerate(heights):
            x=start+j
            h=ground.get((x,z),68)
            base(x,z,h,'tuff' if h<68 else 'stone')
            for level in range(1,rise+1):
                y=h+level
                m=('stone','tuff','andesite','stone','mossy_cobblestone','andesite')[(2*x+z+y//2)%6]
                if level==rise and (x*5+z)%4==0:
                    m='andesite_slab' if x%2 else 'stone_slab'
                b.set(x,y,z,m)


def _wenjin_stream(b):
    """东溪木板平桥。坊在桥东，柱间留空，不照搬移存后的台地。"""
    for x in range(920,957):
        if 928<=x<=947:
            for z in range(540,545):
                b.set(x,70,z,'stripped_spruce_log[axis=z]' if x%5==0 else 'spruce_planks')
        else:
            d=min(x-920,954-x)
            h=68+max(0,min(2,d-1))
            b.fill(x,64,540,x,h,544,STONE)
            m=SILL if d<2 else 'spruce_planks'
            if d in (2,3):m='andesite_stairs[facing='+('east' if x<928 else 'west')+']'
            b.fill(x,h,540,x,h,544,m)
        if 925<=x<=950:
            for z in (540,544):
                b.set(x,70,z,'dark_oak_log[axis=x]')
                if (x-925)%5==0:
                    b.set(x,71,z,'stripped_spruce_log')
                    b.set(x,72,z,'spruce_slab')
                else:b.set(x,71,z,'spruce_fence')
        if x in (927,948):
            b.fill(x,64,539,x,69,545,'andesite')
            for z in (539,545):b.set(x,70,z,SILL)
    # 样036-1溪桥两岸均有宽于板面的短座。保留原岸头，纵木入座，横枕对栏柱。
    # 梁架分法为推拟。标记原水域，避免低于桥面的构件触发岸线膨胀。
    b.water(928,538,947,546)
    for z in (541,543):
        b.fill(927,69,z,948,69,z,'dark_oak_log[axis=x]')
    for x in (930,935,940,945):
        for z in (540,542,544):
            b.set(x,69,z,'stripped_spruce_log[axis=z]')
    for end,side in ((928,'west'),(947,'east')):
        b.fill(end,69,540,end,69,544,'dark_oak_log[axis=z]')
        for z in (541,543):
            b.set(end,68,z,'spruce_stairs[half=top,facing='+side+']')
    # 问津一侧的沿岸路转入桥面，踏前补齐北肩。坊东沿夹石外收成土岸，不越田畦。
    b.fill(919,68,541,921,68,541,'andesite')
    b.set(920,68,540,'polished_andesite')
    b.fill(957,68,541,957,68,543,'andesite')
    for z in range(537,549):
        b.set(958,68,z,'gravel' if z in (537,541,544,547) else 'coarse_dirt')
    b.fill(957,68,547,957,68,548,'coarse_dirt')
    b.fill(955,68,548,956,68,548,'gravel')
    b.fill(956,68,536,958,68,536,'coarse_dirt')
    # 石坊二柱、夹石、额下牙子、无楼平盖。额向推拟，背阴诗不摹刻。
    for z in (539,545):
        b.fill(953,64,z-1,957,68,z+1,STONE)
        b.fill(953,69,z,957,69,z,'cut_sandstone')
        b.fill(955,70,z,955,76,z,'smooth_sandstone')
        b.set(954,70,z,'sandstone_stairs[facing=east]')
        b.set(956,70,z,'sandstone_stairs[facing=west]')
        b.set(955,74,540 if z==539 else 544,'sandstone_stairs[half=top,facing='+
              ('north' if z==539 else 'south')+']')
    b.fill(955,75,540,955,75,544,'cut_sandstone')
    b.set(955,76,540,'chiseled_sandstone')
    b.set(955,76,544,'chiseled_sandstone')
    b.fill(955,76,541,955,76,543,'smooth_sandstone')
    b.fill(955,77,538,955,77,546,'cut_sandstone_slab')
    b.plaque(954,76,542,'斷橋殘雪',facing='west')
    # 夹道绕厅前，两处踏跺均可上下。
    b.fill(919,64,542,921,68,566,STONE)
    b.fill(919,68,542,921,68,566,'andesite')
    b.fill(892,64,565,919,68,567,STONE)
    b.fill(892,68,565,919,68,567,'andesite')
    b.fill(892,69,565,921,71,567,'air')
    b.fill(919,69,542,921,71,565,'air')


def _wenjin_hill(b):
    """挹秀亭东北的延赏亭。样036-1点路过石峡，借现有两岸架起山径。"""
    from timber import _polygon
    # 表二，六方，每面八尺九寸，对边深一丈四尺九寸。
    for u,v,edge in _polygon(6,5)[1]:
        b.fill(830+u,68,532+v,830+u,70,532+v,'andesite' if edge else STONE)
    pavilion(b,830,71,532,11,sides=6,base=1,h=6)
    b.fill(829,68,525,831,70,525,'andesite')
    b.fill(829,68,539,831,70,539,'andesite')
    for i in (-1,0,1):
        b.set(830+i,69,523,'andesite_stairs[facing=south]')
        b.set(830+i,70,524,'andesite_stairs[facing=south]')
    def path(x,z,h,face=None):
        b.fill(x,66,z,x,h-2,z,'andesite')
        b.set(x,h-1,z,'andesite_stairs[facing='+face+']' if face else
              ('gravel' if (x+2*z)%5==1 else 'stone'))
        b.fill(x,h,z,x,h+3,z,'air')
    # 亭前降低再折上坡。西口收在挹秀亭原机位以北。
    for x in range(829,832):
        for z in range(540,549):
            path(x,z,71+min(2,max(0,z-543)),'south' if z in (544,545) else None)
    for x in range(819,840):
        for z in range(548,551):path(x,z,73)
    for z in range(551,563):
        for x in range(818,821):
            path(x,z,73-min(2,max(0,z-555)),'north' if z in (555,556)else None)
    for x in range(811,818):
        for z in range(560,563):
            path(x,z,70+int(x>=815),'east' if x==815 else None)
    for z in range(563,569):
        for x in range(810,813):
            path(x,z,70-int(z>565),'north' if z==565 else None)
    for x in range(805,810):
        for z in range(566,569):path(x,z,69)
    for z in range(551,560):
        for x in range(837,840):path(x,z,73)
    # 中槽通水。山石桥用上收悬叠表现山口，桥上距水十格，不改水皮。
    for x in range(837,896):
        h=73+max(0,min(3,x-845))-max(0,min(7,x-883))
        face='east' if 846<=x<=848 else 'west' if 883<=x<=889 else None
        for z in range(556,563):
            side=abs(z-559)
            over=min(x-852,885-x)
            if over<=0:bottom=64
            elif over<=3:bottom=70
            elif over<=6:bottom=71
            elif over<=9:bottom=72
            elif over<=12:bottom=73
            else:bottom=74
            if side==3 and 843<=x<=890:
                # 中九格露石背，两头叠石收坡。南北错峰，避免做成等距望柱。
                s=1 if z>559 else -1
                crest=max(0,4-abs(x-851-s),3-abs(x-858+2*s),
                          4-abs(x-882-2*s),2-abs(x-889+s))
                b.fill(x,bottom,z,x,h+crest//2,z,'stone' if (x+z)%3 else 'andesite')
                if crest%2:b.set(x,h+1+crest//2,z,'andesite_slab')
                extra=max(0,4-abs(x-850-2*s)//2,3-abs(x-857+s)//2,
                          4-abs(x-886-s)//2,2-abs(x-879-2*s)//2)
                for step in range(1,1+extra):
                    c=z+step*s
                    low=64 if x<=850 or x>=890 else bottom if bottom>=70 else 70
                    hi=h-step//2+(crest+int((x+c)%4==0))//2
                    if low>hi:continue
                    for y in range(low,hi+1):
                        b.set(x,y,c,('stone','andesite','stone','tuff')[(x+c+y//2)%4])
                    if (x+c)%2:b.set(x,hi+1,c,'andesite_slab')
            else:
                b.fill(x,bottom,z,x,h-2,z,'stone')
                b.set(x,h-1,z,'andesite_stairs[facing='+face+']' if face else
                      ('andesite' if (x+z)%4 else SILL))
                b.fill(x,h,z,x,h+2,z,'air')
    for x in range(893,896):
        for z in range(563,565):path(x,z,69)
    # 两岸散置的侧石只落在干岸，留出南北通水缺口。
    for x,z,r,t in ((847,554,3,76),(850,565,2,74),(890,554,2,75),
                    (885,565,2,73),(837,539,2,72),(824,544,2,73)):
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                if abs(i)+abs(j)>r or 556<=z+j<=562:continue
                y=t-abs(i)-abs(j)+(i*3+j+z)%2
                b.fill(x+i,64,z+j,x+i,y-1,z+j,'stone' if (x+i+2*j)%3 else 'andesite')
                b.set(x+i,y,z+j,'andesite_slab' if (i+j)%2 else 'andesite')


def _wenjin_gap145(b):
    """样036-1延赏亭南分路及问津后檐石带。石峰和短磴推拟，不以表二改跨。"""
    # 两端原有出挑的侧石有些停在 Y70。按岸顶逐行收脚，水上部分仍悬挑。
    # 每行限定两侧可补石的干格边界。沿用旧侧峰的埋根深度。
    toes=((851,887),(852,886),(852,886),(853,885),(853,885),(853,884),
          (853,884),(853,883),(853,882),(854,882),(854,882),(854,882),
          (854,882),(853,882))
    for z,(west,east) in enumerate(toes,553):
        for x in (*range(851,west+1),*range(east,890)):
            if b.get(x,69,z) is None and b.get(x,70,z) in ('stone','tuff','andesite'):
                b.fill(x,64,z,x,66,z,'andesite')
                b.set(x,67,z,'tuff' if (x+z//2)%4 else 'mossy_cobblestone')
                b.set(x,68,z,'andesite' if (x-z)%3 else 'stone')
                b.set(x,69,z,'stone' if (x+z)%3 else 'tuff')

    # 南侧点路在原岸石上落半级。低脚和上坪只锁原有干地的高度与露石，
    # 免得自动整坡吃掉级差。这里的 Y68 普通空气不会清除后填的岸土。
    # 问津西山腰旧踏临水，旁边添石后重算会使岸上升两层。还原原坡的收分。
    b.land(878,570,879,574,66)
    b.land(877,573,877,575,66)
    b.land(878,575,878,575,66)
    b.land(879,575,879,576,67)
    b.land(878,576,878,576,67)
    b.land(880,570,880,570,66)
    b.land(881,570,881,574,67)
    b.set(879,66,572,'stone')
    b.land(878,577,879,577,67)
    b.land(880,571,880,577,67)
    b.land(882,571,885,571,68)
    b.set(878,67,577,'mossy_cobblestone')
    for z,m in enumerate(('mossy_cobblestone','tuff','mossy_cobblestone'),573):
        b.set(880,67,z,m)
    b.set(882,68,571,'cobblestone')
    b.set(881,68,571,'andesite_slab')

    # 石背两面零星咬出一层岩唇。原拱底、石背净路与水面不变。
    for d,ribs in ((1,((858,862,78),(864,866,76),(871,874,77),(875,880,78))),
                   (-1,((860,864,77),(866,869,76),(871,875,78)))):
        z=559+d*3
        for left,right,peak in ribs:
            for x in range(left,right+1):
                high=peak-abs(2*x-left-right)//2
                low=75 if (d>0 and 864<=x<=872) or (d<0 and 865<=x<=869) else 74
                for y in range(low,high+1):
                    if not b.get(x,y,z+d) and (b.get(x,y,z) or b.get(x,y-1,z+d)):
                        b.set(x,y,z+d,'stone' if (x+y)%3 else 'andesite')
                if high>76 and not b.get(x,77,z):
                    b.set(x,77,z,'andesite_slab' if x%2 else 'tuff')

    # 先定路心。西山口东下，绕敞厅西北角，循后檐外的横列点笔向东收平。
    # 北上二磴、东下二磴只表示跨过一脊。横径尽端接回现有草地和东岸足路。
    walk={}
    for z in range(545,556):
        for x in (894,895,896):
            h=68+int(z<=552)+int(z<=551)
            walk[x,z]=h,'north' if z in (551,552) else None
    for x in range(895,919):
        for z in range(544,547):
            h=70-int(x>900)-int(x>901)
            walk[x,z]=h,'west' if x in (900,901) else None
    for (x,z),(h,face) in walk.items():
        b.fill(x,64 if x<=896 and z<=546 else 68,z,x,h,z,'andesite')
        k=(x*x+3*z+x*z//5)%7
        top=('stone','andesite','coarse_dirt','stone','gravel','andesite','stone')[k]
        b.set(x,h,z,'andesite_stairs[facing='+face+']' if face else top)

    # 石峰高低错落，抱住两支山径。夹道外缘留缺，层间错缝，峰肩有悬石和小窝。
    # 旧台基、点径和已起的侧峰不重复包石。
    rock={}
    def fold(cx,cz,rx,rz,top):
        for a in range(-rx,rx+1):
            for c in range(-rz,rz+1):
                x,z=cx+a,cz+c
                q=abs(a)*rz+abs(c)*rx
                if q>rx*rz or b.get(x,68,z) or b.get(x,70,z):continue
                h=top-(q*(top-69)+rx*rz//2)//(rx*rz)
                rock[x,z]=max(rock.get((x,z),0),h)
    # 六方亭南有两支点径，交处南崖向西南拖尾，北崖在亭东收头。
    for p in ((818,549,3,4,71),(822,546,4,3,72),(827,546,3,3,72),(833,544,3,4,73),
              (836,546,4,3,75),(840,543,3,5,73),(841,549,4,4,74),
              (843,553,4,4,76),(837,551,4,4,73),(831,552,5,3,74),
              (827,552,4,3,75),(823,554,4,5,73),(821,559,3,3,71),
              (834,555,4,4,72),(836,560,3,4,73),(841,563,4,3,72),
              (846,564,3,2,73),(849,566,2,2,70)):
        fold(*p)
    # 问津西口短峰顺岸折北，北廊外另有一排断续山石，东端错落止于溪桥以西。
    for p in ((892,552,2,4,74),(893,549,2,3,73),(895,547,2,2,72),
              (897,544,2,2,72),(901,543,3,2,73),(905,541,4,2,74),
              (909,540,4,2,75),(911,542,3,2,73),(915,541,3,2,72),
              (916,542,1,2,71)):
        fold(*p)
    for (x,z),h in rock.items():
        u=x+2*z
        deep=(890<=x<=901 and z<=551) or (x>=847 and z>=565)
        b.fill(x,64 if deep else 68,z,x,68,z,'andesite' if u%3 else 'stone')
        for y in range(69,h+1):
            v=(x//3+z//2+y*3+(u%5==0))%9
            b.set(x,y,z,('andesite','stone','stone','tuff','stone',
                         'andesite','andesite','stone','mossy_cobblestone')[v])
        if u%5 in (1,2):
            b.set(x,h+1,z,'andesite_slab' if x%3 else 'stone_slab')
    for x,z,dx,dz,y in ((836,546,-1,0,75),(827,552,0,1,75),(843,553,1,0,76),
                         (892,552,0,-1,74),(905,541,-1,0,74),(909,540,1,0,75)):
        a,c=x+dx,z+dz
        if (a,c) in rock and rock[a,c]<y and b.get(x,y,z):
            b.set(a,y,c,'andesite')


def _academy_arc(b):
    """样036-1表二。长楼东檐至眉月轩后廊，中三十尺、南北二十五尺。"""
    def mid(j):
        # 东楼中间前檐在746。四尺后廊、十四尺正身分取三格和九格。
        return 771-round(3.35*(j/26)**2)
    cross=(-26,-21,-15,-9,-3,3,9,15,21,26)
    wood='stripped_spruce_log'
    woodz=wood+'[axis=z]'
    woodx=wood+'[axis=x]'
    cap='smooth_sandstone'
    deck=set()
    spans={}
    # 两翼逐间循弧。样036-1北曲四间，南曲五间。平顶通南楼后廊和长楼北头。
    def wing(j,side):
        end=41 if side<0 else 45
        h=(j-26)/(end-26)
        return 764-round(4*h+(6 if side<0 else 5)*h*h)
    for side,stations in ((-1,(26,30,34,38,41)),(1,(26,30,34,38,42,45))):
        for j in range(27,stations[-1]+1):
            x=wing(j,side)
            X=wing(j-1,side)
            z=490+side*j
            for u in range(x-2,X+3):deck.add((u,z))
            if j in stations:spans[z]=(x-2,X+2) if j<stations[-1] else (X+2,)
    for x in range(747,757):
        for z in range(447,452):deck.add((x,z))
    for x in range(754,758):
        for z in range(533,538):deck.add((x,z))
    # 正屋九间，临水外沿依绢本砌浅色弧形石岸。院内留实土，不设穿过屋基的暗水。
    for j in range(-26,27):
        a,z=mid(j),490+j
        end=a+(11 if abs(j)<=3 else 7)
        b.land(747,z,end,z)
        b.water(end+1,z,797,z)
        for x in range(a-6,a+7):deck.add((x,z))
        b.fill(a+5,62,z,end,65,z,'stone_bricks')
        b.fill(a+5,66,z,end,68,z,'smooth_stone')
        b.fill(a+6,67,z,end,67,z,SILL)
        b.fill(a+7,69,z,end,69,z,SILL if abs(j)==3 else 'smooth_stone')
    # 板下高枋由柱列承托，檐边白石带上接红栏。曲折处加一段横栏，避免斜角漏口。
    for x,z in sorted(deck):
        j=z-490
        house=abs(j)<=26
        edge=any((x+u,z+v)not in deck for u,v in ((-1,0),(1,0),(0,-1),(0,1)))
        shoulder=not edge and any((x+u,z+v)not in deck for u in (-1,1)for v in (-1,1))
        rib=j in cross or z in spans
        b.set(x,69,z,SILL if edge or not house else 'spruce_planks')
        b.fill(x,70,z,x,74,z,'air')
        b.set(x,75,z,woodx if rib else woodz if edge else 'dark_oak_slab[type=top]')
        b.set(x,76,z,'smooth_stone' if edge else 'polished_andesite')
        b.fill(x,77,z,x,79,z,'air')
        if edge or shoulder:
            b.set(x,77,z,'mangrove_fence')
            if not house:
                b.set(x,70,z,'dark_oak_fence')
                if edge:b.set(x,74,z,woodz if z not in (447,451)else woodx)
        if not house and (x in spans.get(z,()) or x in (749,753) and z in (447,451)):
            b.set(x,70,z,SILL)
            b.fill(x,71,z,x,74,z,wood)
            b.set(x,77,z,cap)
    # 东面连续灰槛墙与透格窗。背面三格廊，曲廊转入两端后檐。
    for j in range(-26,27):
        a,z=mid(j),490+j
        b.set(a-6,70,z,'dark_oak_fence')
        b.set(a-6,74,z,woodz)
        for k in (-3,6):
            x=a+k
            if j in cross:
                b.fill(x,70,z,x,74,z,wood)
                b.set(x,70,z,SILL)
                continue
            b.set(x,74,z,'spruce_fence')
            if abs(j)<=1 or k<0 and 17<=abs(j)<=19:continue
            if abs(j)==2 or k<0 and abs(j) in (16,20):
                i=-1 if k>0 else 1
                b.fill(x,70,z,x+i,73,z,'spruce_planks')
                b.fill(x,72,z,x+i,73,z,'dark_oak_fence')
                continue
            b.set(x,70,z,STONE)
            b.set(x,71,z,woodz if k<0 else 'polished_andesite')
            if abs(j) in (6,12,18,23):
                b.fill(x,71,z,x,74,z,wood)
            elif k>0 and 4<=abs(j)<=14:
                # 绢本十八，月台两旁有灰槛墙和连排棂扇。每间两侧各留一处支窗，
                # 木槛压在灰墙顶，视线从支窗下越过。启闭位置、窗内坐板为推拟。
                opened=abs(j) in (5,7,11,13)
                b.set(x,70,z,'polished_andesite')
                if opened:
                    b.set(x,71,z,'spruce_trapdoor[facing=east,half=bottom,open=false]')
                    b.set(x,73,z,'spruce_slab[type=top]')
                    b.set(x,74,z,'oak_fence')
                else:
                    b.fill(x,71,z,x,73,z,'white_stained_glass_pane')
                b.set(x-1,70,z,'spruce_slab')
                b.set(x-1,75,z,woodz)
                b.set(x-1,74,z,'spruce_slab[type=top]')
            else:
                b.fill(x,72,z,x,73,z,'white_stained_glass_pane')
        if abs(j) in (6,12,18,23) or j in cross:
            for x in (a-6,a+6):b.set(x,77,z,cap)
        if j in cross:
            b.fill(a-6,70,z,a-6,74,z,wood)
            b.set(a-6,70,z,SILL)
        if abs(j)==26:
            b.fill(a-2,70,z,a+5,74,z,'white_terracotta')
            b.fill(a-2,70,z,a+5,71,z,STONE)
            b.fill(a-5,70,z,a-3,73,z,'air')
            b.fill(a-5,74,z,a-3,74,z,woodx)
        if abs(j) in (24,25,26):
            # 开后廊口，月台顶只与廊顶相连，轩身两山不穿门。
            b.fill(a-5,77,z,a-3,77,z,'air')
    # 绢本弧屋两山上沿，实墙顶有三档红栏、浅色望柱。北山不封住入翼的上层口。
    for end in (464,516):
        for x in (766,769,772,774):
            b.set(x,77,end,cap)
    # 东出月台七尺。图26页缝处另见短横档，踏数与下水范围未明，仍止于石台。

    b.fill(777,74,488,777,74,492,'blue_terracotta')
    b.plaque(778,74,490,'眉月軒',facing='east')
    for f in (70,77):
        b.fill(745,f,448,748,f+3,450,'air')
        b.fill(746,f+4,448,747,f+4,450,woodz)
        b.fill(746,f-1,448,747,f-1,450,'spruce_planks')
        b.fill(754,f,535,755,f+3,536,'air')
        b.fill(754,f+4,535,754,f+4,536,woodz)
        b.fill(754,f-1,535,755,f-1,536,'spruce_planks')
    b.fill(747,75,447,747,75,451,woodz)


def _academy_lights(t, cols, v, f, *, door=1, lookout=False):
    """书院东楼的槛窗、隔扇和横披。尺寸取柱线，格心与启闭推拟。"""
    frame='stripped_spruce_log'
    head=t.beam('stripped_dark_oak_log')
    t.f(cols[0],f+5,v,cols[-1],f+5,v,head)
    for u in cols:
        t.f(u,f,v,u,f+4,v,frame)
        t.s(u,f,v,SILL if f==70 else OAK)
    for left,right in zip(cols,cols[1:]):
        mid=(left+right)//2
        for u in range(left+1,right):
            t.s(u,f+4,v,'spruce_fence')
            if mid==0 and abs(u)<=door:
                if lookout:
                    t.s(u,f,v,'spruce_fence')
                continue
            if mid==0 and abs(u)==door+1:
                # 两侧收拢的扇，避开中路。
                k=v-(1 if v>0 else -1)
                t.f(u,f,v,u,f+3,k,'spruce_planks')
                t.f(u,f+2,v,u,f+3,k,'dark_oak_fence')
                continue
            t.s(u,f,v,STONE if f==70 else 'spruce_planks')
            t.s(u,f+1,v,t.beam('stripped_oak_log'))
            if u==mid and right-left>=6:
                t.f(u,f+1,v,u,f+4,v,'stripped_oak_log')
            else:
                t.f(u,f+2,v,u,f+3,v,'white_stained_glass_pane')


def _academy_bamboo(b):
    """样036-1，倬云楼后段十五间。中央三间的扇移至前檐，与两边窗在同一柱列。"""
    from timber import _Frame,_rise,_roof
    t=_Frame(b,742,490,'e')
    # 东方为正面，u 从南向北。保留东檐和中三间原题位置。
    cols=(-44,-39,-33,-27,-21,-15,-9,-3,3,9,15,21,27,33,39,44)
    wood='stripped_spruce_log'
    beam=t.beam(wood,1)
    for f in (70,77):
        t.f(-44,f,-4,44,f+4,4,'air')
        t.f(-44,f-1,-5,44,f-1,5,'smooth_stone')
        t.f(-44,f-1,-4,44,f-1,4,'spruce_planks')
        for v in (-4,4):
            _academy_lights(t,cols,v,f,door=1,lookout=f==77)
            # 绢本十八和图38。下层次间灰槛墙，上层木裙，腰檐一线浅色披沿。
            out=5 if v>0 else -5
            for left,right in zip(cols,cols[1:]):
                if left<0<right:continue
                for u in range(left+1,right):
                    if f==70:
                        t.s(u,71,v,'polished_andesite')
                    else:
                        t.s(u,77,v,'oak_planks')
                        t.s(u,78,v,'stripped_oak_log' if u%2 else 'spruce_planks')
                        t.s(u,82,out,('oak' if u==left+1 else 'warped')+'_slab[type=top]')
                    if u in (left+1,right-1):t.s(u,f+4,v,'oak_planks')
                if f==70:
                    t.f(left,76,out,right,76,out,'smooth_stone')
            # 檐下出挑，与层间平座相接，二层无通长外廊。
            side=1 if v>0 else -1
            for u in cols:
                t.s(u,f+4,v+side,t.stairs('dark_oak',2 if side>0 else 0,True))
        for u in cols:
            t.f(u,f+5,-4,u,f+5,4,beam)
        # 中三间两端收口，留中道贯通。外间不另派名目和陈设。
        for u in (-9,9):
            for i in (-1,1):
                t.f(u,f,2*i,u,f+4,2*i,wood)
                t.s(u,f,3*i,'spruce_planks')
                t.f(u,f+1,3*i,u,f+3,3*i,'spruce_fence')
            t.f(u,f+4,-3,u,f+4,3,beam)
        # 北山下接后院廊，南山通入三间楼后廊。
        t.f(44,f,-3,44,f+4,3,'white_terracotta')
        t.f(44,f,-3,44,f,3,STONE)
        if f==70:
            t.f(44,f,-3,44,f+3,-1,'air')
        else:
            t.f(44,f+2,-1,44,f+3,1,'spruce_fence')
        for v in (-4,4):
            t.s(44,f+4,v,wood)
    for v,face in ((6,'west'),(-6,'east')):
        t.f(-1,69,v,1,69,v,'stone_brick_stairs[facing='+face+']')
    # 梯置北段，留出上下翼口和西侧入口。上层梯洞三边设栏。
    _rise(t,-44,39,-4,4,70,7)
    for u in (36,38):
        t.f(u,77,-2,u,77,1,'spruce_fence')
    t.s(37,77,-3,'spruce_fence')
    b.fill(746,81,488,746,81,492,'blue_terracotta')
    b.plaque(747,81,490,'竹深荷淨',facing='east')
    # 长向卷棚收进南楼歇山的北坡，不在两楼交口做独立山尖。
    _roof(_Frame(b,742,493,'e'),83,95,9,2,'juan','gray','study',tuple(u+3 for u in cols))


def _academy_south(b):
    """样036-1 南向倬云楼三间前后廊、随安室三间周围廊。前廊联后廊。"""
    from timber import _Frame,_rise,_roof
    wood='stripped_spruce_log'
    # 西边接前院游廊。东面短廊在楼前廊与随安室后廊之间。
    gallery(b,754,69,546,760,546,width=4)
    gallery(b,784,69,557,789,557,width=4)
    for tower,x,z,cols in ((True,742,541,(-12,-4,4,12)),
                           (False,772,552,(-9,-3,3,9))):
        t=_Frame(b,x,z,'s')
        r=cols[-1]
        lines=cols if tower else (-12,*cols,12)
        for f in ((70,77) if tower else (70,)):
            t.f(-12,f,-7,12,f+4,7,'air')
            t.f(-12,f-1,-7,12,f-1,7,'smooth_stone')
            t.f(-r,f-1,-4,r,f-1,4,'spruce_planks')
            for s in (-1,1):
                # 两山墙位于内柱线，随安室四角廊路皆通。
                u=s*r
                t.f(u,f,-3,u,f+4,3,'white_terracotta')
                t.f(u,f,-3,u,f,3,STONE)
                if not tower or s<0:
                    t.f(u,f+2,-2,u,f+3,2,'spruce_fence')
                    t.f(u,f+1,0,u,f+4,0,wood)
                    t.f(u,f+1,-2,u,f+1,2,t.beam(wood,1))
                if not tower:
                    for v in (-4,4):
                        t.s(12*s,f,v,SILL)
                        t.f(12*s,f+1,v,12*s,f+4,v,wood)
                        t.f(r*s,f+5,v,12*s,f+5,v,t.beam(wood))
                v=7*s
                _academy_lights(t,cols,4*s,f,door=2 if tower else 1)
                t.f(-12,f+5,v,12,f+5,v,t.beam('stripped_dark_oak_log'))
                # 二层前后廊栏。后廊正中与十五间相通，东端接弧廊。
                if f==77:
                    t.f(-12,f,v,12,f,v,'spruce_fence')
                    if s<0:t.f(-3,f,v,3,f,v,'air')
                if tower and s>0:
                    # 绢本楼下两旁为灰槛墙，楼上为木裙板。明间开扇保留读匾视线。
                    for m in (-8,8):
                        for j in range(m-3,m+4):
                            if f==70:
                                t.s(j,71,4,'polished_andesite')
                            else:
                                t.s(j,77,4,'oak_planks')
                                t.s(j,78,4,'stripped_oak_log' if j%2==0 else 'spruce_planks')
                            if j==m:
                                t.f(j,f+2,4,j,f+4,4,wood)
                            elif abs(j-m)==2:
                                t.s(j,f+4,4,'oak_planks')
                    if f==77:
                        # 绢本十八，楼上南廊实裙栏，下层无此栏。每间三段，压在腰檐浅边上。
                        for m in (-8,0,8):
                            t.f(m-3,76,7,m+3,76,7,'smooth_sandstone')
                            for j in range(-3,4):
                                t.s(m+j,77,7,'stripped_spruce_log' if abs(j)==2 else
                                    'stripped_oak_log[axis=x]')
                        for j in range(-11,12):
                            t.s(j,82,8,('oak' if j in (-8,-4,4,8) else 'warped')+'_slab[type=top]')
                for u in lines:
                    t.f(u,f,v,u,f+4,v,wood)
                    t.s(u,f,v,SILL if f==70 else OAK)
                    t.s(u,f+4,8*s,t.stairs('dark_oak',2 if s>0 else 0,True))
                if f==77:
                    t.f(12*s,f,5,12*s,f,6,'spruce_fence')
                    if s<0:t.f(-12,f,-6,-12,f,-5,'spruce_fence')
            for u in lines:
                t.f(u,f+5,-7,u,f+5,7,t.beam(wood,1))
        if tower:
            # 样036-1倬云楼，首层明间两侧内线有细分格，取两侧通行的罩隔，
            # 不把这一层图线重复到二层。上槛与束扇的花格从简。
            for u in (-4,4):
                for v in (-3,3):
                    t.f(u,70,v,u,71,v,'spruce_planks')
                    t.f(u,72,v,u,73,v,'oak_fence')
                    t.f(u,70,v//3*2,u,73,v//3*2,wood)
                t.f(u,74,-3,u,74,3,t.beam('stripped_oak_log',1))
                t.f(u,73,-1,u,73,1,'dark_oak_fence')
            # 绢本南面上下各见深色横板。楼上沿用匾文，楼下只留素板，不重复题字。
            t.f(-1,74,4,1,74,4,'black_terracotta')
            # 东次间内用折梯，护上层梯口。西次间仍可由窗前向北通行。
            _rise(t,-12,12,-4,4,70,7)
            for u in (9,11):
                t.f(u,77,-2,u,77,1,'spruce_fence')
            t.s(10,77,-3,'spruce_fence')
            t.f(-2,69,8,2,69,8,'stone_brick_stairs[facing=north]')
        else:
            for s in (-1,1):
                t.f(-1,69,8*s,1,69,8*s,t.stairs('stone_brick',2 if s>0 else 0))
            for u in (-6,6):
                t.f(u-1,70,3,u+1,70,3,'spruce_slab')
            # 一层周围廊，内外两排柱共同承檐。
            for u in lines:
                t.f(u,76,-7,u,76,7,t.beam(wood,1))
        _roof(t,83 if tower else 77,25,15,2,'juan_xie','gray','study',lines)
    _academy_yixiu(b)
    _suian_links(b)


def _suian_links(b):
    """样036-1，楼前廊接室北廊，室南廊错接亭西北角。各在两端柱间再分一档。"""
    for x,z in ((757,545),(787,556)):
        for c in (z,z+3):
            b.set(x,70,c,SILL)
            b.fill(x,71,c,x,73,c,'stripped_spruce_log')
        b.fill(x,74,z+1,x,74,z+2,'dark_oak_log[axis=z]')


def _academy_yixiu(b):
    """挹秀亭。图174、175中随安室东南的方亭，台上内外两重柱，无二层楼面。"""
    from timber import _Frame,_roof
    t=_Frame(b,796,563,'s')
    wood='stripped_spruce_log'
    cols=(-7,-4,4,7)
    t.f(-7,69,-7,7,69,7,'smooth_stone')
    t.f(-4,69,-4,4,69,4,SILL)
    t.f(-7,70,-7,7,76,7,'air')
    # 表二台明一尺四寸。一级落至岸坪，坪外另随原岸差收脚，非连续双级。
    t.f(-1,69,7,1,69,7,t.stairs('stone_brick',2))
    t.f(-1,68,8,1,68,8,SILL)
    # 南岸最低一线在 Z574。只修上沿最后一排，不把踏脚推进水里。
    for x,rock in ((795,'mossy_cobblestone'),(796,'stone'),(797,'moss_block')):
        b.set(x,68,573,'andesite_stairs[facing=north]')
        b.set(x,67,574,rock)
    b.land(795,574,797,574,67)  # 依冻结图锁定原岸石顶，避免被自动整地覆土。
    b.water(795,575,797,575)  # 留原水线，抵消低阶触发的两格补岸。
    for s in (-1,1):
        # 柱间只设低槛，南面留登亭口，西北隅接随安室前廊。
        t.f(-6,70,7*s,6,70,7*s,'spruce_fence')
        t.f(7*s,70,-6,7*s,70,6,'spruce_fence')
        t.f(-7,75,7*s,7,75,7*s,t.beam(wood))
        t.f(7*s,75,-7,7*s,75,7,t.beam(wood,1))
    t.f(-7,70,-6,-7,70,-5,'air')
    t.f(-2,70,7,2,70,7,'air')
    for u in cols:
        t.f(u,76,-7,u,76,7,t.beam('stripped_dark_oak_log',1))
        t.f(-7,76,u,7,76,u,t.beam('stripped_dark_oak_log'))
        for v in cols:
            t.s(u,70,v,SILL)
            t.f(u,71,v,u,75,v,wood)
            if abs(u)==7:t.s(8*(u//7),75,v,t.stairs('dark_oak',1 if u>0 else 3,True))
            if abs(v)==7:t.s(u,75,8*(v//7),t.stairs('dark_oak',2 if v>0 else 0,True))
    # 绢本重檐。下坡止于内柱线，腰檐间作短柱与横格，上收四角攒尖。
    _roof(t,77,15,15,2,'hip','gray','study',cols)
    t.f(-3,77,-3,3,83,3,'air')
    for s in (-1,1):
        p=4*s
        for y,mat in ((78,wood),(79,'stripped_oak_log'),(80,None),(81,wood)):
            t.f(-4,y,p,4,y,p,t.beam(mat) if mat else 'spruce_fence')
            t.f(p,y,-4,p,y,4,t.beam(mat,1) if mat else 'spruce_fence')
        for v in (-4,4):
            t.f(p,77,v,p,81,v,wood)
    _roof(t,82,9,9,2,'hip','gray','study',(-4,4))
    t.s(0,87,0,'polished_deepslate')
    t.s(0,88,0,'polished_deepslate_wall')


def _academy_xiuyun(b):
    """北折廊下至秀云亭。绢本白柱朱栏另在平顶上折向亭西，末端止于西檐前。"""
    beam='stripped_spruce_log[axis=z]'
    tie='stripped_dark_oak_log[axis=x]'
    for z in range(436,448):
        for x in range(749,757 if z<=439 else 753):
            b.set(x,69,z,SILL)
            if x>=754:
                # 只伸檐下枋，保留亭西 X754 起瓦面。
                b.set(x,75,z,tie)
                continue
            b.set(x,75,z,beam if x in (749,752) else tie)
            b.set(x,76,z,'smooth_stone')
            if x in (749,752) and (x==749 or z>=439) or z==436 or z==439 and x>=752:
                b.set(x,70,z,'dark_oak_fence')
                b.set(x,77,z,'mangrove_fence')
    for x in (749,752):
        b.fill(x,74,436,x,74,446,beam)
        for z in (436,439,442,446):
            if x==752 and z==436:continue
            b.set(x,70,z,SILL)
            b.fill(x,71,z,x,74,z,'stripped_spruce_log')
            b.set(x,77,z,'smooth_sandstone')
            b.fill(749,74,z,752,74,z,tie)
    for z in (436,439):
        b.fill(753,74,z,756,74,z,beam)
        b.fill(755,75,z,756,75,z,tie)
    # 西檐叠瓦另有柱承，顶廊不到亭内。以端栏截住，底层可直入亭内。
    b.fill(753,77,436,753,77,439,'mangrove_fence')
    for z in (436,439):b.set(753,77,z,'smooth_sandstone')
    for h in (70,77):b.fill(750,h,446,751,h,448,'air')
    b.fill(756,70,437,756,70,438,'air')


def _study_slope_pass(b):
    """样036-1、1704、1196及1203同见的斜过水口。保持原水宽，桥制未详。"""
    # x-z 由山脚向书院递增，x+z 为横向。水区 93..115，承台全落在陆侧。
    # 两端各四级半格，桥上窄边带折线木栏。铺板、材色和抬高均属推拟。
    for u in range(79,128):
        end=min(u-79,127-u)
        for v in range(1221,1230):
            if (u+v)%2:continue
            x=(u+v)//2
            z=x-u
            edge=abs(v-1225)
            if end<4 and edge>2:continue
            rail=edge>=3 and end>=6
            h=min(4,max(0,(end-2)//2))
            step=h%2 and not rail
            top=68+(h+1)//2
            span=93<=u<=115
            if span:
                # 横木按垂直岸线的折面搭接。桥底最低 Y69，不落水中墩。
                if rail or u in (93,94,100,101,107,108,114,115):
                    b.set(x,69,z,'stripped_dark_oak_log[axis=%s]'%('x' if u%2 else 'z'))
                b.set(x,70,z,'dark_oak_planks' if rail else 'spruce_planks')
            else:
                if 82<=u<=122:
                    b.fill(x,67,z,x,top-1,z,'andesite' if edge<3 else 'stone_bricks')
                mat='stone_brick_slab' if step else STONE if end>=4 else 'andesite'
                b.set(x,top,z,mat)
            if rail:
                b.set(x,top+1,z,'spruce_fence')
    # 土台占地规则会把斜向底梁误作岸房，沿两侧实有水边补全斜渠。
    # X−Z 锚定两岸，X+Z 为水流向。只开足端之间，保留两岸石踏和桥台。
    for u in range(93,116):
        for v in range(1217,1234):
            if (u+v)%2:continue
            x,z=(u+v)//2,(v-u)//2
            b.water(x,z,x,z)
    # 从院前西口到门殿台下，顺既有两格宽岸顶。山脚沿原坡，不上造新山。
    b.fill(677,68,551,694,68,552,'andesite')


def _academy_cui(b):
    """样036-1 西院三间东向轩，明间开扇。前后柱距十四尺，两廊各四尺。"""
    from timber import _Frame,_roof
    t=_Frame(b,660,483,'e')
    cols=(-10,-3,3,10)
    wood='stripped_spruce_log'
    t.f(-11,69,-8,11,69,8,'smooth_stone')
    t.f(-10,69,-4,10,69,4,'spruce_planks')
    for side in (-1,1):
        # 绢本南山见白粉壁、露明枋、卷棚弧线。北山同制推拟。
        u=10*side
        t.f(u,70,-4,u,76,4,'white_terracotta')
        t.f(u,70,-4,u,70,4,STONE)
        t.f(u,75,-4,u,75,4,t.beam(wood,1))
        t.f(u,77,-3,u,77,3,t.beam('stripped_oak_log',1))
    # 山墙砌完再立内外柱，避免北山覆盖西北角的内柱。
    for side in (-1,1):
        v=side*4
        t.f(-10,75,v,10,75,v,t.beam(wood))
        t.f(-10,75,7*side,10,75,7*side,t.beam(wood))
        for i in range(-10,11):
            if i in cols:
                for k in (v,side*7):
                    t.f(i,70,k,i,74,k,wood)
                    t.s(i,70,k,SILL)
                    t.s(i,74,k,'stripped_oak_log')
                continue
            t.s(i,74,v,'spruce_fence')
            if abs(i)<2:continue
            if abs(i)==2:
                t.f(i,70,v-side,i,73,v,'spruce_planks')
                t.f(i,72,v-side,i,73,v,'dark_oak_fence')
                continue
            t.s(i,70,v,STONE)
            t.s(i,71,v,t.beam(wood))
            t.f(i,72,v,i,73,v,wood if abs(i)==6 else 'white_stained_glass_pane')
        t.f(-1,69,9*side,1,69,9*side,'stone_brick_stairs[facing=%s]'%('west' if side>0 else 'east'))
        for i in (-6,6):
            t.f(i-1,70,3*side,i+1,70,3*side,'spruce_slab')
    for i in cols:
        t.f(i,76,-7,i,76,7,t.beam(wood,1))
    for v in (-7,-4,4,7):
        t.f(-10,76,v,10,76,v,t.beam('stripped_dark_oak_log'))
    # 绢本十八。轩前明间两边的矮栏与两段直廊同列，门前敞开。
    for v in (-1,1):
        t.f(v*4,70,7,v*9,70,7,'spruce_fence')
        t.f(v*4,74,7,v*9,74,7,t.beam('stripped_oak_log'))
        for j in (4,5,7,8,9):
            t.s(j*v,71,4,'polished_andesite')
            t.s(j*v,74,4,'oak_fence')
    # 样036-1西路翠照轩。明间南界短分格只占内进深约七成，两头通次间。
    # 宽五格取疏格隔，槛、横披与收扇方式拟。东、西门的南扇贴柱收，不堵两端。
    for x in (657,663):
        b.fill(x,70,485,x,73,485,'air')
    b.fill(658,70,486,662,70,486,'spruce_planks')
    b.fill(658,71,486,662,71,486,'stripped_oak_log[axis=x]')
    for x in range(658,663):
        b.fill(x,72,486,x,74,486,wood if x in (658,662) else
               'oak_fence' if x==660 else 'dark_oak_fence')
    b.fill(656,75,486,664,75,486,'stripped_dark_oak_log[axis=x]')
    for x in (657,663):b.set(x,74,486,'spruce_fence')
    # 东檐蓝卷帘按绢本，只取檐口一线。接廊处留出檩头。
    t.f(-9,75,8,9,75,8,'warped_slab[type=top]')
    for i in (-7,0,7):
        t.s(i,75,8,'oak_slab[type=top]')
    _roof(t,77,21,15,2,'juan','gray','study',cols)
    # 西面就岸坡下两级。顺坡连降两格，岸顶留一格回身，未改水边。
    b.fill(652,68,472,652,68,494,'stone_bricks')
    b.fill(650,68,481,651,68,485,'andesite')
    b.fill(650,68,482,650,68,484,'stone_brick_stairs[facing=east]')


def _study_west_walk(b):
    """样036-1 西面四间、轩三间、四间。北接四间折二间，南接二间入前廊。"""
    wood='stripped_spruce_log'
    def frame(xx,zz,posts,*,turn=False,deep=3):
        # 正向沿南北，转向沿东西。前排面院，背墙一侧抹白。
        def pt(u,v):
            return (xx+u,zz+v) if turn else (xx+v,zz+u)
        def fill(u,y,v,j,h,k,mat):
            x,z=pt(u,v);X,Z=pt(j,k)
            b.fill(x,y,z,X,h,Z,mat)
        l,r=posts[0],posts[-1]
        purlin='stripped_dark_oak_log[axis=%s]'%('x' if turn else 'z')
        beam='stripped_oak_log[axis=%s]'%('z' if turn else 'x')
        fill(l,69,0,r,69,deep,'smooth_stone')
        for v in (0,deep):
            fill(l,74,v,r,74,v,purlin)
        for u in posts:
            for v in (0,deep):
                # 直廊里排端柱归入横廊，转角正中不重复落柱。
                if not turn and v==deep and u in (458,510):continue
                fill(u,70,v,u,73,v,wood)
                fill(u,70,v,u,70,v,SILL)
            fill(u,75,0,u,75,deep,beam)
        # 灰瓦两坡。两条檐枋间透空，卷曲高度和坐槛据图拟合。
        for v in range(-1,deep+2):
            j=min(v,deep-v)
            if j<0:
                fill(l,75,v,r,75,v,'polished_deepslate_slab[type=top]')
            else:
                fill(l,76,v,r,76,v,'deepslate_tiles' if j else 'polished_deepslate_slab')
        for u in range(l,r+1):
            for v in (0,deep):
                x,z=pt(u,v)
                if b.get(x,70,z)==SILL:continue
                if x==664 or z==456:
                    fill(u,70,v,u,70,v,STONE)
                    fill(u,71,v,u,73,v,'white_terracotta')
                    # 坐板退到墙根，仅留在横廊或两段直廊中部。
                    if (turn and 668<=x<=678) or (not turn and (461<=z<=471 or 495<=z<=506)):
                        fill(u,70,1,u,70,1,'spruce_slab')
                elif (x==667 and (460<z<473 or 493<z<508))or (z==460 and 667<x<681):
                    fill(u,70,v,u,70,v,'spruce_fence')
                    # 涵远斋西折面院一带，上部挂落与低栏对位，廊后白壁灰脚。
                    if turn or 460<z<473:
                        fill(u,73,v,u,73,v,'oak_fence')
    frame(664,0,(458,462,466,470,473))
    frame(664,0,(493,497,501,505,510))
    frame(0,456,(664,668,672,676,681),turn=True,deep=4)
    frame(0,508,(664,668,672),turn=True,deep=4)
    # 西南折与西厢北山交接，墙背收脚。角内柱不落在穿行线上。
    for z in (457,509):
        b.set(664,70,z,STONE)
        b.fill(664,71,z,664,73,z,'white_terracotta')
    # 短折贴涵远斋西山。横廊与正房前廊齐口，回柱落到南边线。
    b.fill(681,69,451,683,69,460,'smooth_stone')
    for x in (681,683):
        for z in (451,456,460):
            b.set(x,70,z,SILL)
            b.fill(x,71,z,x,73,z,wood)
            b.fill(681,75,z,683,75,z,'stripped_oak_log[axis=x]')
        b.fill(x,74,451,x,74,460,'stripped_dark_oak_log[axis=z]')
        b.fill(x,76,451,x,76,460,'polished_deepslate_slab')
    b.fill(682,76,451,682,76,460,'deepslate_tiles')
    b.fill(680,75,451,680,75,455,'polished_deepslate_slab[type=top]')
    b.fill(682,74,460,683,74,460,'stripped_dark_oak_log[axis=x]')
    b.fill(681,75,461,683,75,461,'polished_deepslate_slab[type=top]')
    b.fill(680,69,452,680,69,454,'stone_brick_stairs[facing=east]')


def _study_frame(b,x,z,cols,r,e,*,gate=False,embrace=False,back=False):
    """036-1 中路柱间。z 为最外两柱列的中点，r 为至檐柱距离。"""
    from timber import _Frame,_roof
    t=_Frame(b,x,z,'s')
    a=cols[-1]
    wood='stripped_oak_log'
    head=t.beam('stripped_dark_oak_log')
    # 门殿只出后廊。其余内外双排，最里一排贴槛墙。
    n=3-r
    s=r if gate else r-3
    t.f(-a,69,-r,a,69,r,'smooth_stone')
    t.f(-a+1,69,n+1,a-1,69,s-1,'spruce_planks')
    for i in (-a,a):
        t.f(i,70,n,i,e-1,s,'white_terracotta')
        t.f(i,70,n,i,70,s,STONE)
        t.f(i,71,n,i,71,s,'polished_andesite')
    for i in cols:
        t.f(i,e,-r,i,e,r,t.beam(wood,1))
    for side,v in ((-1,n),(1,s)):
        rear=side<0
        outer=r*side
        for w in {v,outer}:
            t.f(-a,e-1,w,a,e-1,w,'light_blue_terracotta' if w==outer else head)
            for i in cols:
                t.s(i,70,w,SILL)
                t.f(i,71,w,i,e-2,w,wood)
                if w==outer:
                    t.s(i,e-2,w+side,t.stairs('dark_oak',2 if side>0 else 0,True))
            if w!=v:continue
            for l,u in zip(cols,cols[1:]):
                mid=(l+u)//2
                if rear and embrace and abs(mid)<11:continue
                for j in range(l+1,u):
                    t.s(j,e-2,w,'spruce_fence')
                    if not rear and not back and mid and (not gate or abs(mid)>11):
                        # 绢本十八，灰槛墙之上分上下窗心，以薄横档分格。后檐无正视图。
                        t.f(j,70,w,j,71,w,'stone_bricks')
                        t.f(j,72,w,j,74,w,wood if j==mid else 'white_stained_glass_pane')
                        if j!=mid:t.s(j,73,w,'spruce_slab[type=bottom]')
                        continue
                    # 门殿中三间打开。两山梢间后排亦装扇，前排留槛窗。
                    if gate and abs(mid)<11:
                        if rear and mid==0 and abs(j)==3:
                            t.f(j,70,w,j,e-3,w+2,'oak_planks')
                            t.s(j,71,w+2,'stripped_spruce_log')
                        if rear and abs(mid)>0 and j in (l+1,u-1):
                            t.f(j,70,w,j,73,w,'spruce_planks')
                            t.f(j,72,w,j,73,w,'dark_oak_fence')
                        continue
                    if mid==0 or (rear and gate):
                        if abs(j-mid)<=1:continue
                        t.f(j,70,w,j,e-3,w,'spruce_planks')
                        t.f(j,72,w,j,e-3,w,'dark_oak_fence')
                        if abs(j-mid)==2:
                            t.f(j,70,w-side,j,71,w-side,'spruce_planks')
                            t.f(j,72,w-side,j,e-3,w-side,'dark_oak_fence')
                    else:
                        t.s(j,70,w,STONE)
                        t.s(j,71,w,t.beam('stripped_oak_log'))
                        t.f(j,72,w,j,e-3,w,wood if j==mid else 'white_stained_glass_pane')
        if not rear and not back:
            # 门殿、抒藻轩、涵远斋正檐所绘青色束卷。明间让出现有题额。
            for l,u in zip(cols,cols[1:]):
                if l<0<u:continue
                for j in range(l+1,u):
                    band='oak_slab' if j in (l+1,u-1) else 'dark_prismarine_slab'
                    t.s(j,e-2,outer+1,band+'[type=top]')
            if not gate:
                # 图26明间装扇，绢本下有裙板，上有透心。扇向里收，保留三格通路。
                for d in (-1,1):
                    t.f(d*3,70,v,d*3,74,v,wood)
                    t.s(d*2,73,v,t.beam(wood))
                    t.s(d*2,72,v-1,'oak_fence')
                    t.s(d*2,73,v-1,t.beam(wood,1))
                    t.s(d*2,74,v-1,'oak_fence')
        for j in (-a+1,a-1):
            t.s(j,e-1,outer+side,t.stairs('dark_oak',2 if side>0 else 0,True))
        if (rear and (gate or embrace)) or (not rear and embrace):continue
        t.f(-2,69,side*(r+1),2,69,side*(r+1),t.stairs('stone_brick',2 if side>0 else 0))
    # 旧绘卷棚，山面悬出一格。让抱厦檐口独立，正身北坡压住交缝。
    if embrace:
        t2=_Frame(b,x,492,'n')
        _roof(t2,e,23,11,1,'juan','gray','study',(-11,-4,4,11))
    _roof(t,e+1,a*2+1,r*2+1,2,'juan','gray','study',cols)
    # 两檐横檩接到坡脚，内柱上另设一道承托，避免从门窗上方直露室外。
    for v in (-r,r):
        t.f(-a+1,e,v,a-1,e,v,head)
    for v in (n,s):
        if v==r:continue
        for i in range(-a+1,a):
            if embrace and v==n and abs(i)<11:continue
            t.s(i,e,v,t.beam('stripped_spruce_log'))
            t.s(i,e+1,v,head)
    if gate:
        # 梢间内侧的两道槅扇据图26及图说。中部接通，扇心分段推拟。
        for i in (-11,11):
            t.s(i,70,0,SILL)
            # 两道槅扇各在柱内收边。先通上枋，分片填扇时让开原框脚和侧口。
            t.f(i,71,0,i,e-2,0,wood)
            t.f(i,e-1,n+1,i,e-1,s-1,t.beam(wood,1))
            for j in range(n+1,s):
                if j==0 or abs(j-2)<=1:continue
                t.f(i,70,j,i,71,j,'spruce_planks')
                t.f(i,72,j,i,e-3,j,'dark_oak_fence')
                t.s(i,e-2,j,t.beam('stripped_oak_log',1))
    elif embrace:
        # 前廊额从当心间穿枋落到两根外柱，额后保留通长实木。
        t.f(-4,76,8,4,76,8,head)
        # 抱厦三间正对中三间，去掉中隔扇，留两根进深方向接柱。
        t.f(-11,69,-16,11,69,-6,'spruce_planks')
        for i in (-11,-4,4,11):
            t.f(i,76,-16,i,76,-6,t.beam(wood,1))
            t.f(i,70,-16,i,75,-16,wood)
            t.s(i,70,-16,SILL)
        for i in (-11,11):
            t.f(i,70,-15,i,75,-7,'white_terracotta')
            t.f(i,70,-15,i,70,-7,STONE)
            t.f(i,72,-14,i,74,-10,'dark_oak_fence')
            t.f(i,71,-12,i,75,-12,wood)
            # 抱厦两侧在原后檐柱处收口，墙内显柱。
            t.s(i,70,-r,SILL)
            t.f(i,71,-r,i,75,-r,wood)
        t.f(-11,75,-16,11,75,-16,head)
        t.f(-11,76,-16,11,76,-16,t.beam('stripped_spruce_log'))
        for i in range(-10,11):
            if abs(i)==4:continue
            t.s(i,74,-16,'spruce_fence')
            if abs(i)<=1:continue
            t.s(i,70,-16,'spruce_planks' if abs(i)<4 else STONE)
            t.s(i,71,-16,t.beam(wood))
            t.f(i,72,-16,i,73,-16,wood if abs(i)==7 else 'white_stained_glass_pane')
        t.f(-2,69,-17,2,69,-17,t.stairs('stone_brick',0))
        # 两侧花罩和板壁隔出尽间，前后开侧口，室内不重置戏台。
        for i in (-11,11):
            t.f(i,70,-2,i,75,2,'spruce_planks')
            t.f(i,72,-1,i,74,1,'dark_oak_fence')
            t.f(i,75,-5,i,75,5,t.beam(wood,1))
        # 两斋沿用原案位，两端倒阶取案下空档，未据联文指定器物。
        t.f(-8,70,-14,-7,70,-14,'dark_oak_slab[type=top]')
        for i,d in ((-9,1),(-6,3)):t.s(i,70,-14,t.stairs('dark_oak',d,True))
    elif back:
        # 后殿图东、西次间均见内横线。以可穿的短槅作示意，保留中央通道。
        for i in (-1,1):
            t.f(i*6,70,-2,i*9,71,-2,'spruce_planks')
            t.f(i*6,72,-2,i*9,74,-2,'dark_oak_fence')
            t.f(i*6,75,-2,i*9,75,-2,head)
            t.f(i*6,70,-2,i*6,75,-2,wood)
    else:
        # 涵远斋当心间保持通行。内柱旁作一对联板，位置推拟，未定字形。
        for side in (-1,1):
            u=4*side
            t.f(u,70,-2,u,76,-2,wood)
            t.f(u,71,-1,u,75,-1,'dark_oak_planks')
            t.f(u,76,-2,u,76,n,t.beam(wood,1))
            for i in (11,18):
                u=i*side
                t.f(u,70,-2,u,75,2,'spruce_planks')
                t.f(u,72,-1,u,74,1,'dark_oak_fence')
                t.f(u,75,-4,u,75,4,t.beam(wood,1))
        t.f(-4,75,-2,4,75,-2,head)
        for u in (-3,3):t.s(u,74,-2,t.stairs('spruce',1 if u<0 else 3,True))
        t.f(7,70,-3,8,70,-3,'spruce_slab[type=top]')
        for i,d in ((6,1),(9,3)):t.s(i,70,-3,t.stairs('spruce',d,True))
    if not gate and not back:
        # 沿用推拟短隔，前后两侧口贯通。横枋下收木角，短隔与槛窗分格有别。
        for u in ((-11,11) if embrace else (-18,-11,11,18)):
            t.f(u,71,-1,u,71,1,t.beam(wood,1))
            t.f(u,73,-1,u,73,1,t.beam(wood,1))
            for k in (-1,1):
                t.s(u,74,3*k,t.stairs('spruce',2 if k>0 else 0,True))
    t.f(-a,e,0,a,e,0,head)
    for i in (-7,7) if not back else (-5,5):
        t.s(i,e-1,0,'lantern[hanging=true]')


def _study_lanes(b):
    """西厢五间，前院东西廊各六间。正房端头的短折与穿翠照轩一段另计。"""
    from timber import _Frame,_roof
    # 西厢较游廊低。柱线取五间各八尺五寸，前院廊六间各六尺七寸。
    t=_Frame(b,670,525,'e')
    cols=(-14,-8,-3,3,8,14)
    t.f(-14,69,-4,14,69,4,'spruce_planks')
    for i in cols:
        t.f(i,75,-4,i,75,4,t.beam('stripped_spruce_log',1))
    for i in (-14,14):
        t.f(i,70,-4,i,74,4,'white_terracotta')
        t.f(i,70,-4,i,70,4,STONE)
    t.f(-14,70,-4,14,74,-4,'white_terracotta')
    t.f(-14,70,-4,14,70,-4,STONE)
    for v in (-4,4):
        t.f(-14,75,v,14,75,v,t.beam('stripped_spruce_log'))
        t.f(-14,74,v,14,74,v,t.beam('stripped_dark_oak_log'))
        for i in cols:
            t.f(i,70,v,i,73,v,'stripped_spruce_log')
    for u in range(-13,14):
        if u in cols or abs(u)<2:continue
        t.s(u,70,4,STONE)
        t.s(u,71,4,t.beam('stripped_oak_log'))
        t.f(u,72,4,u,73,4,'dark_oak_fence' if abs(u)==2 else 'white_stained_glass_pane')
    _roof(t,76,29,9,1,'juan','gray','study',cols)
    # 环廊与西厢各自落柱。东边靠倬云楼，开明廊接前后两面。
    for x in (677,725):
        t=_Frame(b,x,525,'e')
        posts=(-13,-9,-4,0,4,9,13)
        t.f(-15,69,-2,15,69,2,'smooth_stone')
        for v in (-2,2):
            t.f(-15,75,v,15,75,v,t.beam('stripped_dark_oak_log'))
            for u in posts:
                t.s(u,70,v,SILL)
                t.f(u,71,v,u,74,v,'stripped_spruce_log')
                t.s(u,74,v+(1 if v>0 else -1),t.stairs('dark_oak',2 if v>0 else 0,True))
            if x==677 and v==2:
                # 绢本西廊临院低栏、枋下透格。最南北两间对庭阶，折口留通。
                for lo,hi in zip(posts,posts[1:]):
                    for u in range(lo+1,hi):
                        t.s(u,74,v,'spruce_fence')
                        if lo!=posts[0] and hi!=posts[-1]:
                            t.s(u,70,v,'oak_fence')
            if x==725 and v==2:
                for u in range(-11,12):
                    if u in posts or -12<u<-7:continue
                    t.s(u,70,v,STONE)
                    t.f(u,71,v,u,74,v,'white_terracotta')
        for u in posts:t.f(u,76,-2,u,76,2,t.beam('stripped_spruce_log',1))
        _roof(t,77,29,5,1,'juan','gray','study',posts)
    # 环廊四角短折。保留四边净路；廊顶交叠处以后起的正屋檐口为准。
    for l,r,z in ((671,684,510),(677,683,540),(718,725,510),(719,730,540)):
        b.fill(l,69,z-2,r,69,z+2,'smooth_stone')
        for j in (-2,2):
            b.fill(l,75,z+j,r,75,z+j,'stripped_dark_oak_log[axis=x]')
            for i in range(l+3,r-1,5):
                if i in (675,679,723,727) or j<0 and z==540:continue
                b.fill(i,70,z+j,i,74,z+j,'stripped_spruce_log')
                b.set(i,70,z+j,SILL)
        b.fill(l,76,z-2,r,76,z+2,'dark_oak_planks')
        for j in range(-3,4):
            y=77+(3-abs(j))//2
            if y>77:b.fill(l,77,z+j,r,77,z+j,'deepslate_tiles')
            b.fill(l,y,z+j,r,y,z+j,'polished_deepslate_slab' if j%2 else 'deepslate_tiles')
    _study_west_walk(b)
    # 东廊与倬云楼前后檐相接。东折点落在楼西山以外。
    gallery(b,728,69,534,728,547,width=3)
    b.fill(725,69,535,730,69,536,'smooth_stone')
    b.fill(725,69,546,730,69,547,'smooth_stone')
    for x,face in ((680,'west'),(722,'east')):
        # 图26两端一间挂正房。庭阶的具体石作推拟，通口整组落在端间，避开第二根柱。
        for z in (514,536):b.fill(x,69,z-1,x,69,z+1,f'stone_brick_stairs[facing={face}]')


def _study_yards(b):
    """北院隔墙和西耳房，涵远斋前两侧竹篱，中轴向东错一间。"""
    # 后殿三间，西附耳房二间。图26北墙脚另分两小间，间深取图比，留空。
    wall(b,684,69,444,684,399,4,'white','gray')
    wall(b,684,69,399,732,399,4,'white','gray')
    wall(b,732,69,399,732,444,4,'white','gray')
    wall(b,719,69,422,732,422,4,'white','gray')
    # 036-1 后殿西梢外两间共十九尺，涵远斋西端两间各七尺。屋内留空。
    from timber import _Frame,_roof
    for x,z,a,d in ((690,419,6,4),(678,447,5,3)):
        t=_Frame(b,x,z,'s')
        t.f(-a,69,-d,a,69,d,'spruce_planks')
        for v in (-d,d):
            t.f(-a,70,v,a,74,v,'white_terracotta')
            t.f(-a,70,v,a,70,v,STONE)
            t.f(-a,75,v,a,75,v,t.beam('stripped_dark_oak_log'))
            t.f(-a,74,v,a,74,v,t.beam('stripped_spruce_log'))
            for i in (-a,0,a):
                t.f(i,70,v,i,74,v,'stripped_spruce_log')
                t.f(i,75,-d,i,75,d,t.beam('stripped_spruce_log',1))
            t.f(2,72,v,a-1,73,v,'spruce_fence')
        t.f(-a,70,-d+1,-a,74,d-1,'white_terracotta')
        t.f(a,70,-d+1,a,74,d-1,'white_terracotta')
        t.f(-a+2,70,d,-2,73,d,'air')
        t.f(-a+2,69,d+1,-2,69,d+1,t.stairs('stone_brick',2))
        _roof(t,76,a*2+1,d*2+1,1,'juan','gray','service',(-a,0,a))
    # 北墙内另两间小房。图26量柱距约为后殿的半宽，南开口和低檐为推拟。
    t=_Frame(b,690,402,'s')
    t.f(-6,69,-3,6,69,2,'stone_bricks')
    for i in (-6,0,6):
        t.f(i,70,-3,i,73,2,'white_terracotta')
        t.f(i,74,-3,i,74,2,t.beam('stripped_spruce_log',1))
        t.f(i,70,2,i,73,2,'stripped_spruce_log')
    for v in (-3,2):
        t.f(-6,73,v,6,73,v,t.beam('stripped_spruce_log'))
        t.f(-6,74,v,6,74,v,t.beam('stripped_dark_oak_log'))
    for i in (-3,3):
        t.f(i-1,69,3,i,69,3,t.stairs('stone_brick',2))
        for j in (i-2,i+1,i+2):
            t.s(j,70,2,STONE)
            t.f(j,71,2,j,72,2,'spruce_fence' if j==i+1 else 'white_terracotta')
    _roof(t,75,13,7,1,'juan','gray','service',(-6,0,6))
    wall(b,664,69,444,673,444,4,'white','gray')
    wall(b,664,69,444,664,457,4,'white','gray')
    # 图注及绢本西面有编篱，其东对面仅据地盘界线补疏篱。通口放在两段中部。
    for x in (684,718):
        for z in (*range(461,477),*range(482,494)):
            post=z in (461,468,476,482,487,493)
            b.fill(x,69,z,x,72 if post else 71,z,'stripped_spruce_log' if post else 'bamboo_fence')
        for z in (465,472,490):
            b.set(x,72,z,'bamboo_slab')
    # 三处通路由阶下接入。抱厦之后按正身西移的柱线接，不横截庭院。
    for l,r,z,Z in ((699,703,483,487),(706,710,461,466),(706,710,426,443)):
        b.fill(l,68,z,r,68,Z,'polished_andesite')
    for z in (476,477,478):
        b.fill(673,68,z,737,68,z,'andesite')
    # 翠照轩东檐与墙上通口错开。篱门的弧线取绢本，具体弯折推拟。
    for z in (476,482):
        b.fill(684,72,z,684,73,z,'stripped_spruce_log')
    b.fill(684,74,477,684,74,481,'bamboo_slab')
    for z in (477,481):
        b.set(684,73,z,'bamboo_slab[type=top]')
    # 篱门以内沿旧路折向轴南。保留院心的草面。
    b.fill(674,68,479,676,68,484,'andesite')
    b.fill(670,68,482,673,68,484,'andesite')
    # 进院在门殿后檐下平接。窄铺地留出两边的天井和上廊踏步。
    # 门前旧岸低一级。保留临水踏步的护脚，沿岸接向倬云楼，不把水线推向南。
    b.fill(695,68,551,721,68,554,'andesite')
    b.fill(695,68,554,721,68,554,'stone_bricks')
    b.fill(706,68,555,710,68,555,'stone_bricks')
    b.fill(699,68,551,703,68,553,'polished_andesite')
    b.fill(698,69,513,704,69,537,'stone_bricks')
    for x,face in ((697,'east'),(705,'west')):
        b.fill(x,69,513,x,69,537,f'stone_brick_stairs[facing={face}]')
    for x,z in ((696,471),(711,468),(692,435),(724,433)):
        _tree(b,64+x/4,288+z/4,'flower')


def _academy_corner126(b):
    """样036-1北院东北隅，短线自东墙西折，西段向北回，未至后墙。"""
    wall(b,726,69,410,731,410,3,'white','gray')
    wall(b,726,69,404,726,410,3,'white','gray')
    # 东壁内贴一短矩形，只落实平面灰脚，不据小框推门窗、器具。
    b.fill(731,69,404,731,69,407,'polished_andesite_slab')


def _academy_isle132(b):
    """书院西南土山。样036-1西口点径入方亭，咸丰样1203山间只一座。"""
    # 两桥分别属安佑宫东口和书院西南角。亭心以两口间的横距为主，
    # 置在弯脊东肩，北留山湾。起伏参照本岛原有山形，非图上的绝对高程。
    # 在建筑和山径下单列土坡。否则自动退坡会在檐外落成一圈低沟。
    from math import floor
    heights={}
    # 由西向东，自西桥外原有路头起，到斜桥西岸草地收住。半级埋入坡中。
    # 西侧循原图点路。东面从鞍部到桥仅拟短径，不接围墙或增设水口。
    path={}
    def tread(x,z,h,transverse):
        for j in (-1,0,1):
            a,c=(x,z+j) if transverse else (x+j,z)
            path[a,c]=h
    def grade(a,c,fixed,h,lifts,across):
        # 绝对值是半步的坐标，符号取随坐标增长的升降方向。
        for k in range(a,c+1):
            delta=sum((1 if i>0 else -1)*(.5 if k==abs(i) else 1)
                      for i in lifts if k>=abs(i))
            x,z=(k,fixed) if across else (fixed,k)
            tread(x,z,h+delta,across)
    for left,right,fixed,start,lifts in (
        (539,548,593,68,(540,544)),(548,563,598,71,(551,554,557,560)),
        (563,577,590,76,(566,571)),(591,605,590,78,(-595,-601)),
        (605,629,582,74,(-611,-621)),(629,647,575,70,(-634,-640))):
        grade(left,right,fixed,start,lifts,True)
    for low,high,fixed,start,lifts in (
        (593,598,548,70,(596,)),(590,598,563,76,(-594,)),
        (582,590,605,74,(585,587)),(575,582,629,70,(578,580))):
        grade(low,high,fixed,start,lifts,False)
    # 保留岛上原北脊、南肩和西麓缺口。每八格一条断面，首点 X520 Z496，
    # 记录 studyH 当地高出 Y68 的格数，行末零略。湖岸与桥台不入表。
    contour=(
        (0,3,3,1), (0,4,4,1,1), (0,5,4,1,2), (1,4,4,2,2,2),
        (2,4,4,3,2,3,1), (2,4,6,5,4,3,3), (1,4,5,7,6,4,3,2),
        (2,3,5,7,6,5,4,4,1), (2,3,5,7,7,7,6,4,4,2),
        (2,4,5,7,8,8,8,7,5,3,2,1,1),
        (2,3,4,5,7,8,9,9,8,5,4,3,3,3,2),
        (1,3,3,3,6,9,10,9,8,7,6,6,6,5,3,1),
        (0,1,0,2,5,9,11,11,9,8,7,6,6,6,5,3,2,1),
        (0,0,0,3,6,9,11,10,9,8,7,6,6,6,5,4,3,2),
        (0,0,2,5,6,8,10,9,8,6,6,6,6,5,5,4,4,2),
        (0,2,3,4,6,8,9,8,7,6,6,6,5,5,5,4,4,2),
        (0,3,3,4,5,7,7,7,6,6,5,5,5,5,5,4,4,2),
        (0,3,3,4,6,7,6,6,6,5,5,5,5,5,5,5,4,1),
        (0,3,2,4,6,6,5,5,5,5,5,5,6,5,6,5,3,1),
        (0,3,2,4,6,5,5,5,5,5,5,5,6,6,6,4,1),
        (0,2,2,4,5,4,4,4,4,4,4,6,4,3,2,1),
        (0,1,3,4,4,3,3,3,2,2,5,5,3,1), (0,0,2,2,2,2,1,0,0,1,1))
    for z in range(496,670):
        j,v=divmod(z-496,8)
        for x in range(521,657):
            i,u=divmod(x-520,8)
            def between(row):
                return sum(row[col]*weight for col,weight in ((i,8-u),(i+1,u)) if col<len(row))
            rise=(between(contour[j])*(8-v)+between(contour[j+1])*v)/64
            rise=min(rise,(z-492)*.55,(675-z)*.5,(x-519)*.55,(657-x)*.4)
            h=68+round(rise)
            if x<=541 and 584<=z<=612:
                h=min(h,68+int(.44*max(0,hypot(x-536,z-593)-3)))
            if z<=505:h=max(h,72-round(.55*hypot(x-532,z-498)))
            if z>=660:h=max(h,72-round(.19*abs(x-548)+.68*abs(z-667)))
            d=max(abs(x-584),abs(z-590))
            h=78 if d<=6 else max(h,78-round(.5*(d-6)))
            if h>68:heights[x,z]=h
    # 夹路草肩不超过相邻踏面一级。下坡后的平台略宽，转角不斜跨。
    for (x,z),level in path.items():
        for a in range(x-8,x+9):
            for c in range(z-8,z+9):
                dist=hypot(a-x,c-z)
                if dist>8 or (a,c) in path or (a<=537 and c>=589):continue
                if abs(a-584)<=6 and abs(c-590)<=6:continue
                h=heights.get((a,c),68)
                margin=round(dist*.45)
                h=max(68,min(max(h,floor(level)-margin),round(level)+margin))
                if h>68:heights[a,c]=h
                else:heights.pop((a,c),None)
    for (x,z),h in path.items():heights[x,z]=floor(h)
    # 岛头两处低冈退向水滨，避免在截面终点突然切断。
    for x in range(525,540):
        for z in range(490,496):
            h=min(heights.get((x,496),68),68+round((z-490)*.6))
            if h>68:heights[x,z]=h
    for x in range(525,612):
        for z in range(670,675):
            h=min(heights.get((x,669),68),68+round((675-z)*.58))
            if h>68:heights[x,z]=h
    # 小径从原高点的北侧绕过。亭西留微隆的山肩，收短东北岸和南缘的趾线。
    for x in range(565,579):
        for z in range(592,605):
            h=80-round(.32*hypot(x-572,z-597))
            heights[x,z]=max(heights[x,z],h)
    for x,z in tuple(heights):
        if z<560:
            east=max(560+(z-512)*.6,580+(z-546)*1.25)
            if x>=east-1 or (z<503 and x<=524-(z-493)*.5):
                del heights[x,z]
        elif z>660 and z>=674-max(0,(x-557)*.062):
            del heights[x,z]
    # 土坡相邻格过渡至多一级，保留踏面和托台原高。
    for _ in range(4):
        for (x,z),h in heights.items():
            if (x,z) in path or h<=69:continue
            edge=min(heights.get((x+i,z+j),68) for i,j in ((1,0),(-1,0),(0,1),(0,-1)))
            heights[x,z]=min(h,edge+1)
    for z in range(490,675):
        x=518
        while x<660:
            h=heights.get((x,z))
            if not h:
                x+=1
                continue
            end=x
            while heights.get((end+1,z))==h:end+=1
            b.land(x,z,end,z,h)
            x=end+1
    for (x,z),h in path.items():
        if h%1:
            b.set(x,int(h)+1,z,'andesite_slab')
        else:
            m=(x*7+z*11)%13
            if m<10:b.set(x,int(h),z,'coarse_dirt' if m<7 else 'gravel')
    # 方亭一丈二尺约7.68格，取柱中八格。两侧留通口，坐槛归南北，
    # 攒尖灰瓦、檐高、阶口为推拟。无据不添四周附室和文字匾。
    pavilion(b,584,79,590,9,sides=4,h=7)
    for sign in (-1,1):
        for x in range(581,588):
            b.set(x,80,590+4*sign,'dark_oak_fence')
        b.set(584,80,590+3*sign,'spruce_slab')
        for dz in range(-1,2):
            b.set(584+4*sign,80,590+dz,'air')
            b.set(584+3*sign,80,590+dz,'air')
            b.set(584+6*sign,79,590+dz,'stone_brick_slab')
            b.set(584+dz,79,590+6*sign,'air')
    # 土山依原林点保留疏密，留自西南看亭及亭东望斜桥的视廊。
    for x,z in ((526,500),(533,616),(560,635),(586,625),(572,614),(591,603),
                (607,615),(641,593),(563,661),(532,503),(536,510),(537,522),(554,525),(526,528),(539,538),
                (526,539),(561,546),(528,547),(565,547),(532,550),(555,554),
                (571,554),(540,555),(527,556),(547,557),(526,565),(539,568),
                (545,569),(606,569),(576,571),(562,573),(534,583),(625,591),
                (649,599),(617,595),(610,600),(557,606),(626,604),(603,609),
                (650,614),(544,615),(631,621),(598,624),(528,626),(614,627),
                (600,631),(610,631),(622,632),(644,638),(526,639),(636,639),
                (609,643),(549,646),(578,647),(606,648),(577,656),(539,664)):
        if (x,z) in heights:
            _tree(b,64+x/4,288+z/4,'pine' if (x+2*z)%3 else 'oak',heights[x,z]+1)
    # 在原种植避让区内续上疏草，台口与径面不植。
    rng=Random(35496)
    for (x,z),h in heights.items():
        if (x,z) in path or max(abs(x-584),abs(z-590))<=7:continue
        if h>=69 and rng.random()<.075 and b.get(x,h+1,z) is None:
            b.set(x,h+1,z,rng.choice(('grass',)*6+('fern','fern','oxeye_daisy','dandelion')))


def _academy_link132(b):
    """样036-1 涵远斋东北角至长楼北山，收住夹道，不截掉楼北的原门。"""
    # 两端相差两格，单墙先向东，末端抵北折廊。旧门在墙里，接后廊。
    for x in range(733,749):
        b.set(x,69,444,STONE)
        b.fill(x,70,444,x,72,444,'white_terracotta')
        b.set(x,73,444,'deepslate_tiles')
        b.set(x,74,444,'polished_deepslate_slab')
    for z in (445,446):
        b.set(748,69,z,STONE)
        b.fill(748,70,z,748,72,z,'white_terracotta')
        b.set(748,73,z,'deepslate_tiles')
        b.set(748,74,z,'polished_deepslate_slab')
    b.fill(733,69,445,747,69,445,'smooth_stone')
    b.fill(733,69,446,736,69,446,'smooth_stone')
    b.fill(733,69,447,736,69,447,'stone_brick_stairs[facing=north]')


def _academy(b):
    # 036-1、西路轴线分析图39。涵远斋与后殿轴在东一间，保留长楼原位。
    _land(b,231,394,250,426)
    _study_yards(b)
    _study_slope_pass(b)
    _study_lanes(b)
    _academy_cui(b)
    _study_frame(b,701,544,(-18,-11,-4,4,11,18),6,76,gate=True)
    _study_frame(b,701,503,(-17,-11,-4,4,11,17),9,77,embrace=True)
    _study_frame(b,708,452,(-24,-18,-11,-4,4,11,18,24),8,77)
    _study_frame(b,708,417,(-11,-4,4,11),8,77,back=True)
    # 卷2页57油作九面。只取门殿、两正屋及东楼四额，不重复悬挂楼额。
    _tablet(b,701,74,550,'彙芳書院')
    _tablet(b,701,75,511,'抒藻軒')
    _tablet(b,708,74,458,'涵遠齋')
    _academy_bamboo(b)
    _academy_south(b)
    _tablet(b,742,81,545,'倬雲樓')
    _ting(b,254,397,9,4)
    _walk(b,(251,423),(254,425),(259,425))
    _academy_arc(b)
    _academy_xiuyun(b)
    _wenjin(b)
    _academy_corner126(b)
    _academy_isle132(b)
    _academy_link132(b)
    _mark(b,'汇芳书院',240,419,70)


def _mound(b, u, v, rx, rz, h):
    """局部山丘自铺底，边坡收至平地标高。顶为小平坪，南面一径。"""
    x,z=P(u,v)
    for i in range(-rx,rx+1):
        for j in range(-rz,rz+1):
            d=hypot(i/rx,j/rz)
            k=round(h*min(1,(1-d)*1.65+.05*sin(i*.48)*sin(j*.37)))
            if k<1:
                continue
            b.fill(x+i,68,z+j,x+i,67+k,z+j,'stone')
            b.set(x+i,68+k,z+j,'grass_block' if d<.4 or (i*j)%4 else 'andesite')
    for j in range(7,rz+2):
        k=max(0,min(h,rz-j))
        b.fill(x-2,68,z+j,x+2,68+k,z+j,STONE)
        if k<h:
            b.fill(x-2,69+k,z+j,x+2,70+h,z+j,'air')
        if 0<k<h:
            b.fill(x-2,68+k,z+j,x+2,68+k,z+j,'stone_brick_stairs[facing=north]')


def _chengsu_timber(b):
    """图125西池四周窄间，分内外两重柱。二楼廊板与檐部参图124，折梯位置和做法推拟。"""
    from timber import _Frame,_roof
    t=_Frame(b,142,228,'s')
    wood='stripped_mangrove_log'
    beam='stripped_dark_oak_log[axis=x]'
    tie='stripped_dark_oak_log[axis=z]'
    sash=wood+'[axis=x]'
    cross=wood+'[axis=z]'
    cols=(134,139,145,150)
    for f in (70,77):
        if f==77:
            b.fill(132,76,222,152,76,234,'spruce_planks')
            # 外檐一周矮槛，上置横枋。南面明间、东南转角可向下看水。
            for z in (222,234):
                b.fill(132,f,z,152,f,z,'mangrove_fence')
            for x in (132,152):
                b.fill(x,f,222,x,f,234,'mangrove_fence')
            for z in (222,224,232,234):
                b.fill(132,76,z,152,76,z,beam)
            for x in (132,*cols,152):
                b.fill(x,76,222,x,76,234,tie)
        else:
            b.fill(134,69,224,150,69,232,'spruce_planks')
        # 内柱间设槛窗。南北门扇分列，明间中留三格。上层东山面另留出廊口。
        for side in (-1,1):
            zi=228+4*side
            zo=228+6*side
            xi=142+8*side
            xo=142+10*side
            fz='north' if side>0 else 'south'
            fx='west' if side>0 else 'east'
            for x in range(135,150):
                if x in cols:continue
                if abs(x-142)>3:
                    b.set(x,f,zi,STONE if f==70 else 'mangrove_planks')
                    b.set(x,f+1,zi,sash)
                    b.fill(x,f+2,zi,x,f+3,zi,'white_stained_glass_pane')
                elif abs(x-142)==2:
                    b.fill(x,f,zi,x,f+1,zi,'mangrove_planks')
                    b.fill(x,f+2,zi,x,f+3,zi,'mangrove_fence')
                b.set(x,f+4,zi,'mangrove_fence')
            for z in range(225,232):
                if abs(z-228)>=2 or f==70:
                    b.set(xi,f,z,STONE if f==70 else 'mangrove_planks')
                    b.set(xi,f+1,z,cross)
                    b.fill(xi,f+2,z,xi,f+3,z,'white_stained_glass_pane' if z!=228 else wood)
                b.set(xi,f+4,z,'mangrove_fence')
            for z in (zi,zo):
                b.fill(132,f+5,z,152,f+5,z,beam)
                for x in (132,*cols,152):
                    if z==zi and x in (132,152):continue
                    b.fill(x,f,z,x,f+4,z,wood)
                    if f==70:b.set(x,f,z,SILL)
            for x in (xi,xo):
                b.fill(x,f+5,222,x,f+5,234,tie)
            for z in (224,232):
                b.fill(xo,f,z,xo,f+4,z,wood)
                if f==70:b.set(xo,f,z,SILL)
                b.set(xo+side,f+5,z,f'dark_oak_stairs[facing={fx},half=top]')
            for x in (132,*cols,152):
                b.set(x,f+5,zo+side,f'dark_oak_stairs[facing={fz},half=top]')
                b.set(x,f+4,zo,GREEN)
            # 楼层间的出挑薄檐。廊隅直角相接，另在楼顶歇山起翘。
            if f==70:
                b.fill(131,76,zo+side,153,76,zo+side,'deepslate_tile_slab')
                b.fill(xo+side,76,222,xo+side,76,234,'deepslate_tile_slab')
            else:
                b.fill(132,83,zo,152,83,zo,sash)
                b.fill(xo,83,222,xo,83,234,cross)
        for x in (139,145):
            b.fill(x,f+5,222,x,f+5,234,tie)
            if f==77:b.fill(x,83,224,x,83,232,tie)
        # 下层梯口以东、楼上两架梁下，避开上下通道。
        for x in (145,139) if f==77 else (145,):
            b.set(x,f+4,228,'lantern[hanging=true]')
    for x in (134,139,145,150):
        b.fill(x,84,224,x,84,232,tie)
        for z in (226,230):
            b.set(x,85,z,wood)
            b.fill(134,86,z,150,86,z,beam)
    for x in (139,145):
        b.fill(x,87,226,x,87,230,tie)
        b.set(x,88,228,wood)
    _roof(t,84,21,13,2,'xie','gray','study',(-10,-8,-3,3,8,10))
    # 檐下留两处照明，撑木落在廊角。灯只供夜游辨路。
    for x in (137,147):
        b.set(x,74,234,'lantern[hanging=true]')
    for z in (222,234):
        for x in (134,139,145,150):
            b.set(x,82,z,'dark_prismarine')
            b.set(x,83,z,'stripped_dark_oak_log[axis=x]')
    # 额面仍在上层明间，背枋与两柱肩接。南廊在柱内通行。
    b.fill(139,81,233,145,81,233,beam)
    _tablet(b,142,81,233,'澄素樓')
    # 西次间一座折梯。南起向北四级，转身向南三级，不将廊外台阶认作第二梯。
    b.fill(135,75,225,138,76,229,'air')
    b.fill(135,73,225,138,73,226,'spruce_planks')
    b.fill(135,72,226,138,72,226,beam)
    for x in (135,138):
        b.fill(x,70,225,x,72,225,'stripped_dark_oak_log')
    for i in range(4):
        z=230-i
        if i:b.fill(135,70,z,136,69+i,z,OAK)
        b.fill(135,70+i,z,136,70+i,z,'spruce_stairs[facing=north]')
    for i in range(3):
        z=227+i
        b.fill(137,73+i,z,138,73+i,z,OAK)
        b.fill(137,74+i,z,138,74+i,z,'spruce_stairs[facing=south]')
    b.fill(137,70,229,138,74,229,'stripped_dark_oak_log')
    b.fill(139,77,225,139,77,229,'dark_oak_fence')
    b.fill(135,77,230,136,77,230,'dark_oak_fence')
    b.fill(134,77,225,134,77,229,'mangrove_planks')
    # 西次间有梯，西山墙窗下不能开门。留廊通风，内侧补槛窗。
    for z in (227,228,229):
        b.set(134,78,z,cross)
        b.fill(134,79,z,134,80,z,'white_stained_glass_pane')


def _chengsu(b):
    """PpXXXI-38 及样043-3 只从台东南出一支。除去旧稿正东多出的一截望台。"""
    b.fill(130,69,220,154,69,240,'smooth_stone')
    for z,Z in ((236,240),):
        b.fill(130,68,z,154,68,Z,SILL)
        for x in (131,138,146,153):
            b.fill(x,67,z, x,67,Z,'stripped_dark_oak_log[axis=z]')
    for z in (220,240):
        _rail(b,130,z,154,z,70,True)
    _rail(b,130,221,130,239,70,True)
    _rail(b,154,221,154,232,70,True)
    _rail(b,154,236,154,239,70,True)
    _chengsu_timber(b)
    # 图125、127。出楼台东南角往南，横云堂南廊一线向东入山。
    # 不动水下桩。原横木续接北岸，南段纵梁伸至折角，末端搁于岸上。
    b.fill(161,68,241,163,68,245,'dark_oak_log[axis=x]')
    way=set()
    for x,z,X,Z in ((154,234,158,234),(158,234,158,254),(158,254,166,254)):
        for a in range(x-2,X+3):
            for c in range(z-2,Z+3):
                if 155<=a<=163:way.add((a,c))
    # 旧横木上靠岸一侧留出会让的宽度，桥栏放在最外一线。
    way.update((161,z) for z in range(241,246))
    # 桥末靠岸五格为石枕，牌楼两柱下各有实承。石洞岩脚不续木栏。
    b.fill(161,68,252,161,68,256,STONE)
    b.set(162,70,252,'andesite')
    for x,z in sorted(way):
        if x>=161 and z>=252:
            b.set(x,69,z,SILL)
            continue
        if x<=160:
            b.set(x,68,z,'dark_oak_log[axis=x]' if z<=236 or z>=252 else 'dark_oak_log[axis=z]')
        b.set(x,69,z,'spruce_planks')
        if any((x+i,z+j) not in way for i,j in ((0,1),(0,-1),(-1,0),(1,0))):
            if x==155 and 233<=z<=235:continue
            b.set(x,70,z,'dark_oak_fence')
    for x,z in ((156,232),(160,232),(156,237),(160,237),(156,245),(160,245)):
        b.fill(x,66,z,x,68,z,'stripped_dark_oak_log')
        b.set(x,70,z,SILL)
    for x in (156,160):
        b.set(x,70,256,SILL)
    for z in (252,256):
        b.fill(161,70,z,161,71,z,'chiseled_stone_bricks')
        b.fill(161,72,z,161,76,z,'stripped_mangrove_log')
    b.fill(161,75,251,161,75,257,'stripped_dark_oak_log[axis=z]')
    b.fill(161,76,251,161,76,257,GREEN)
    for x in range(160,163):
        b.fill(x,77,250,x,77,258,'deepslate_tile_slab' if x!=161 else 'deepslate_tiles')
    b.fill(161,78,251,161,78,257,'polished_deepslate_slab')
    # 牌楼只两柱，不立新额。各补石夹和短撑，桥口净宽三格。
    for z in (252,256):
        b.fill(160,70,z,160,71,z,'andesite_stairs[facing=east]')
        b.set(162,70,z,'andesite_stairs[facing=west]')
        b.set(160,75,z,'dark_oak_stairs[facing=east,half=top]')
        b.set(162,75,z,'dark_oak_stairs[facing=west,half=top]')
        b.fill(160,76,z,162,76,z,'stripped_spruce_log[axis=x]')


def _hengyun_cave(b):
    """图125与国图样034-1同向。桥折向东，先到牌楼，坐洞在桥口之南。"""
    sill='andesite'
    # 顺岸收放，中脊高、两头低。不用整圈同高的石皮围住新廊。
    # 各断面为南北位置、西缘、东缘和峰高。横云堂西山墙外留一道廊。
    profile=((239,165,168,73),(242,163,169,76),(244,163,171,79),
             (247,163,172,81),(249,163,172,82),(252,163,171,80),
             (254,163,169,77),(257,162,169,79),(260,162,169,78),
             (263,162,169,77),(265,163,169,78),(267,164,168,75))
    layers=('stone','andesite','tuff','stone','mossy_cobblestone','andesite')
    for (z0,l,r,h),(z1,L,R,H) in zip(profile,profile[1:]):
        for z in range(z0,z1):
            f=(z-z0)/(z1-z0)
            a,A,peak=round(l+(L-l)*f),round(r+(R-r)*f),round(h+(H-h)*f)
            for x in range(a,A+1):
                d=min(x-a,A-x)
                top=peak-max(0,3-d)+round(sin(x*2.5+z*.4)+cos(z*1.8)*.7)
                if abs(x-166)<=1 or (253<=z<=255 and x<=169) or 260<=z<=263:
                    top=max(75,top)
                if 246<=z<=251 and abs(x-166)<=1:top=max(77,top)
                if x==162 and 250<=z<=258:top=min(top,75)
                for y in range(69,top+1):
                    b.set(x,y,z,layers[(x//2+y//2+z//3)%len(layers)])
                if d and (x*2+z)%5<2:b.set(x,top+1,z,'andesite_slab')
    # 两进西廊相对，洞内可从中央转向南北。长蹬修缮呈样只译为短坡，保留两侧墙。
    b.fill(165,69,239,167,69,269,sill)
    b.fill(165,70,239,167,73,269,'air')
    b.fill(166,74,241,166,74,265,'air')
    b.fill(163,69,253,174,69,255,SILL)
    b.fill(163,70,253,174,73,255,'air')
    b.fill(163,74,254,169,74,254,'air')
    for z,y,d in ((246,70,'south'),(247,71,'south'),(250,71,'north'),(251,70,'north')):
        b.fill(165,69,z,167,y-1,z,STONE)
        b.fill(165,y,z,167,y,z,f'stone_brick_stairs[facing={d}]')
        b.fill(165,y+1,z,167,y+3,z,'air')
    b.fill(165,69,248,167,71,249,STONE)
    b.fill(165,72,248,167,74,249,'air')
    # 洞口收肩。各洞口的高度、叠石剖面不详，不将呈样新添的洞窗当成定案。
    for z,d in ((253,'north'),(255,'south')):
        for x in (163,164,165):
            b.set(x,73,z,f'andesite_stairs[facing={d},half=top]')
    for z in (244,245,248,249,257,258,264,265):
        for x,face in ((165,'west'),(167,'east')):
            b.set(x,74 if z in (248,249) else 73,z,
                  f'stone_stairs[facing={face},half=top]')
    # 注“宝座”处与西侧洞窗相对，坐面略高于洞底。只放木座和靠背。
    b.fill(163,69,259,168,69,263,sill)
    b.fill(163,70,259,168,73,263,'air')
    b.fill(168,69,258,168,69,264,sill)
    b.fill(168,70,258,168,72,264,'air')
    for z in (261,262):
        b.set(162,70,z,'andesite')
        b.fill(162,71,z,162,72,z,'air')
        b.set(162,73,z,'andesite')
        b.set(168,70,z,'dark_oak_stairs[facing=east]')
        b.set(169,71,z,'stripped_dark_oak_log[axis=z]')
    for z in (260,263):
        face='north' if z==260 else 'south'
        b.set(162,71,z,f'andesite_stairs[facing={face}]')
        b.set(162,72,z,f'andesite_stairs[facing={face},half=top]')
        b.set(168,70,z,'stripped_dark_oak_log')
    # 西坐洞向北收窄，洞窗做斜收石口，南口由小洞过夹石再放宽。
    for x in (164,168):
        for z in (259,263):
            b.set(x,73,z,'andesite_stairs[facing='+('north' if z==259 else 'south')+',half=top]')
    for z in (264,265):
        b.set(164,71,z,'tuff')
        b.set(168,71,z,'andesite')
        for x in (165,167):
            b.set(x,72,z,'stone_stairs[facing='+('west' if x==165 else 'east')+',half=top]')
    # 依图127凹凸石脚收山。窗眼外不过水，槛下不留透空。
    for z,h in ((243,70),(244,70),(245,73),(246,72),(247,70),(248,71),
                (249,72),(250,70),(258,70),(259,71),(264,70),(265,71)):
        u=162 if z<254 or z==265 else 161
        b.fill(u,68 if u==161 else 69,z,u,h,z,'tuff' if z%3 else 'andesite')
        b.set(u,h+1,z,'andesite_stairs[facing=east]')
    # 洞南石路出至小院，再接侧廊。北口和东西两道穿廊均通横云堂。
    b.fill(164,69,268,172,69,271,sill)
    for z in (242,254):
        b.fill(165,69,z-1,202,69,z+1,SILL)
        b.fill(166,70,z-1,202,73,z+1,'air')
    for x,X,z in ((166,174,242),(171,174,254),(194,201,254),(194,201,242)):
        for dz in (-2,2):
            b.fill(x,74,z+dz,X,74,z+dz,'stripped_dark_oak_log[axis=x]')
            b.fill(x,75,z+dz,X,75,z+dz,'deepslate_tile_slab')
        b.fill(x,75,z-1,X,75,z+1,'deepslate_tiles')
        b.fill(x,76,z,X,76,z,'polished_deepslate_slab')
        # 山侧的短跨与柱网合用檐柱。
        if x!=171:
            a=170 if x==166 else 196
            for c in (z-2,z+2):
                b.set(a,70,c,SILL)
                b.fill(a,71,c,a,73,c,'stripped_mangrove_log')

    # 图107 后廊西头向南伸一短进，样034-1 北端的阶口亦抵此处。
    # 山石收至廊檐以外，修缮签拟添的第二扇洞窗仍不造。
    for z in (243,244,245):
        b.fill(165,70,z,167,73,z,'air')
        b.fill(164,74,z,168,74,z,'stripped_dark_oak_log[axis=x]')
        b.fill(164,75,z,168,75,z,'deepslate_tiles')
        b.fill(165,76,z,167,76,z,'deepslate_tile_slab')
        b.set(166,76,z,'polished_deepslate')
        b.fill(164,77,z,168,84,z,'air')
    for x in (164,168):
        b.fill(x,74,242,x,74,246,'stripped_dark_oak_log[axis=z]')
        b.fill(x,70,246,x,73,246,'stripped_mangrove_log')
        b.set(x,70,246,SILL)
        b.set(x,73,246,GREEN)
    b.fill(164,74,246,168,74,246,'stripped_dark_oak_log[axis=x]')
    for x,d in ((165,'west'),(167,'east')):
        b.set(x,73,245,'dark_oak_stairs[facing='+d+',half=top]')
    b.set(166,73,243,'lantern[hanging=true]')


def _hengyun(b):
    """《乾隆御品圆明园》图105至107。前后廊齐通，门窗内退，留空明间。"""
    from timber import _Frame,_roof
    t=_Frame(b,184,248,'s')
    cols=(-10,-4,4,10)
    wood='stripped_mangrove_log'
    t.f(-11,69,-8,11,69,8,'smooth_stone')
    t.f(-10,69,-5,10,69,5,'spruce_planks')
    for j in (-1,1):
        u=10*j
        t.f(u,70,-5,u,76,5,'white_terracotta')
        t.f(u,70,-5,u,71,5,STONE)
        t.f(u,75,-5,u,76,5,t.beam(wood,1))
        t.f(u,70,6*j,u,73,6*j,'air')
        t.f(-3,69,9*j,3,69,9*j,'stone_brick_stairs[facing=%s]'%('north' if j>0 else 'south'))
    for j in (-1,1):
        v=5*j
        for x in cols:
            for c in (v,7*j):
                t.f(x,70,c,x,76,c,wood)
                t.s(x,70,c,SILL)
                t.s(x,75,c,GREEN)
        for x in range(-9,10):
            if x in cols:continue
            t.s(x,74,v,'mangrove_fence')
            if abs(x)<=1:continue
            if abs(x)<4:
                t.f(x,70,v,x,71,v,'mangrove_planks')
                t.f(x,72,v,x,73,v,'mangrove_fence')
                continue
            t.f(x,70,v,x,71,v,STONE)
            t.f(x,72,v,x,73,v,wood if abs(x)==7 else 'white_stained_glass_pane')
        for k in (v,7*j):
            t.f(-10,75,k,10,75,k,t.beam(wood))
            t.f(-10,76,k,10,76,k,t.beam('dark_oak_log'))
    for x in cols:
        t.f(x,76,-7,x,76,7,t.beam('dark_oak_log',1))
    # 图105两端檐尖分别超出山柱约两格，图106明造叠梁。尽间山面以下檐折回。
    _roof(t,77,21,15,2,'xie','gray','study',cols)
    for j in (-1,1):
        face='north' if j>0 else 'south'
        for x in cols:
            t.s(x,76,j*8,f'dark_oak_stairs[facing={face},half=top]')
            t.s(x,75,j*7,wood)
        t.f(-9,77,5*j,9,77,5*j,t.beam('stripped_dark_oak_log'))
        for a in (-7,7):
            # 两旁槛窗作上下两层，花格仅借图105分栏，未逐棂套摹。
            t.f(a-2,71,5*j,a+2,71,5*j,t.beam(wood))
            t.s(a,74,5*j,wood)
            for x in (a-2,a+2):
                t.s(x,73,5*j,'mangrove_fence')
        for x in (-4,4):
            t.s(x,77,3*j,wood)
            t.s(x,78,3*j,wood)
        t.f(-8,79,3*j,8,79,3*j,t.beam('dark_oak_log'))
    for x in (-4,4):
        t.f(x,79,-3,x,79,3,t.beam('stripped_spruce_log',1))
        t.s(x,80,0,wood)
    _tablet(b,184,75,255,'橫雲堂')


def _zibi_backcourt(b):
    """PpXXXI-38 后院北界，居中小弧与墙外点路相合。墙身和圆门立面参考张宝成复原图。"""
    widths=(5,8,10,11,12,13,14,14,15,15,15,15)
    for z,r in enumerate(widths,193):
        for x in range(184-r,185+r):
            if z>=203 and abs(x-184)<=4:continue
            u=abs(x-184)
            rim=u>=(widths[z-194] if z>193 else 0)
            b.set(x,68,z,SILL if rim else 'gravel' if u>1 else 'andesite')
            if not rim:continue
            # 南抵后廊台角，北墙中部起伏。顶瓦随墙线转向。
            h=75 if u<=3 else 74 if u<=5 else 73
            b.set(x,69,z,STONE)
            b.fill(x,70,z,x,h-1,z,'white_terracotta')
            b.set(x,h,z,'deepslate_tiles')
            b.set(x,h+1,z,'deepslate_tile_slab')
    for x in (169,199):
        b.fill(x,71,205,x,72,205,'white_terracotta')
        b.set(x,73,205,'deepslate_tiles')
        b.set(x,74,205,'deepslate_tile_slab')
    for i in range(-3,4):
        x=184+i
        if abs(i)==3:
            b.fill(x,70,193,x,72,193,SILL)
        elif abs(i)==2:
            b.fill(x,70,193,x,72,193,'air')
            b.set(x,69,193,'polished_andesite_stairs[facing='+('east' if i>0 else 'west')+']')
            b.set(x,73,193,'polished_andesite_stairs[half=top,facing='+('east' if i>0 else 'west')+']')
        else:
            b.fill(x,69,193,x,73,193,'air')
            b.set(x,74,193,SILL)
    # 小弧内脚和石槛平接，不升高踏面。
    b.fill(183,68,194,185,68,194,'smooth_stone')
    for x,z,h in ((174,192,70),(175,192,71),(176,192,72),(177,192,71),
                  (176,191,70),(178,192,70),(179,192,69),(173,193,71),
                  (192,192,70),(193,192,71),(193,191,72),(194,192,73),
                  (195,192,72),(196,193,72),(197,193,71),(198,193,70)):
        b.fill(x,68,z,x,h,z,'tuff' if (x+z)%3 else 'andesite')
        if h%2:b.set(x,h+1,z,'andesite_slab')


def _zibi_north_slope(b):
    """图125点线自北墙门外分岔向东，绕石抵三间屋。坡高和踏步属推拟。"""
    # 毛石保留侧面涩出。高点在三间楼一侧，小轩近六方亭稍低。
    for z in range(165,216):
        for x in range(185,253):
            if x<201 and z>=191:continue
            d=hypot(max(0,abs(x-214+.19*(z-184))-9),max(0,1.15*(abs(z-184)-6)))
            e=hypot(max(0,abs(x-240-.25*(z-200))-7),max(0,abs(z-200)-5))
            h=max(19-1.52*d,15-1.53*e,
                  17-.52*abs(x-217)-1.16*abs(z-196),
                  8-.5*abs(x-195)-1.2*abs(z-184))
            extra=sin(.77*x+.15*z)*sin(.64*z)+.7*cos(.36*x-.37*z)
            top=68+min(19,round(h+1.5*extra+sin(.86*z-.29*x)))
            if x>=202 and z>=202:
                top=min(top,68+max(0,round(2.1*(216-z))))
            if h<1 or top<69:continue
            for y in range(69,top+1):
                if b.get(x,y,z) is None:
                    b.set(x,y,z,('stone','andesite','tuff','stone','mossy_cobblestone')[
                        (x//3+z//2+y//3)%5])
    # 由墙外直上，经一凹一折再向东。只在东西或南北直段设级。
    path={}
    def course(x,z,X,Z,level,steps=()):
        dx=(X>x)-(X<x)
        dz=(Z>z)-(Z<z)
        while True:
            rise=(x if dx else z) in steps
            direction=('east' if dx else 'north') if rise else None
            if rise and x>215:
                level-=1
                direction='west'
            for k in (-1,0,1):
                path[x+k*dz,z+k*dx]=(level,direction)
            if (x,z)==(X,Z):break
            if rise and x<=215:level+=1
            x+=dx
            z+=dz
    course(184,192,184,186,69,(191,190,189))
    course(183,187,188,187,72)
    course(186,186,195,186,72,range(189,193))
    course(193,185,200,185,76,(196,197))
    course(199,186,199,188,78)
    course(198,187,202,187,78)
    course(201,188,201,191,78)
    course(200,190,214,190,78,(*range(203,207),*range(208,213)))
    course(214,189,214,198,87)
    course(213,197,229,197,87,(218,219,220,224))
    course(229,198,229,194,83)
    course(228,195,241,195,83)
    course(240,194,240,197,83)
    for (x,z),(y,d) in path.items():
        b.fill(x,68,z,x,y-1,z,'stone')
        b.set(x,y-1,z,'andesite' if (x+z)%4 else SILL)
        b.fill(x,y,z,x,91,z,'air')
        if d:b.set(x,y,z,'andesite_stairs[facing='+d+']')
    # 山道外沿以脚下一级为限，局部跌面补石肩，切勿形成直落深隙。
    shoulders={}
    for (x,z),(y,_) in path.items():
        for u in range(x-3,x+4):
            for v in range(z-3,z+4):
                if (u,v) in path or v>=192 and u<=198 or v>=194 and u<=200:continue
                r=max(abs(x-u),abs(z-v))
                h=y-1-2*(r-1)
                if h>=69:shoulders[u,v]=max(h,shoulders.get((u,v),68))
    for (x,z),h in shoulders.items():
        for y in range(h,68,-1):
            if b.get(x,y,z) not in (None,'air'):break
            b.set(x,y,z,'tuff' if (x+z+y//3)%4 else 'andesite')
    # 侧岩分台随踏面而上，夹道不可切成深槽。
    for (x,z),(y,_) in path.items():
        for u,v in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if (u,v) in path or v>=192 and u<201:continue
            cap=y+1+(u+v)%2
            if b.get(u,cap,v) in ('stone','andesite','tuff','mossy_cobblestone'):
                b.fill(u,cap,v,u,89,v,'air')
    # 夹路叠石和山脊。西端止于旧院角外，不向西池补建无名通道。
    for x,z,h,r in ((188,183,74,2),(194,181,80,3),(197,190,80,2),
                    (202,183,85,2),(205,186,86,2),(206,193,85,3),
                    (211,194,90,2),(205,179,90,2),(217,194,89,1),
                    (222,192,90,2),(224,181,91,2),(225,186,92,3),
                    (226,191,88,2),(221,201,87,2),(230,202,86,2),
                    (233,192,87,2),(239,190,88,3),(244,192,86,2),
                    (249,198,88,2),(246,206,86,2),(234,206,85,2)):
        for u in range(x-r,x+r+1):
            for v in range(z-r,z+r+1):
                if (u,v) in path or hypot(u-x,v-z)>r:continue
                j=h-round(1.45*hypot(u-x,v-z))-(u+v)%2
                while j>=69 and b.get(u,j,v) in (None,'air'):
                    b.set(u,j,v,('andesite','tuff','stone','stone')[(u//2+v//2+j//3)%4])
                    j-=1
    # 岩缝间少量灌丛，山道上三处低灯仅供夜游，不定原树种或灯位。
    for x,z in ((190,183),(194,181),(196,188),(202,184),(205,194),(210,195),
                (220,180),(225,191),(222,201),(227,200),(232,192),(247,204),(242,208)):
        for u,v in ((x,z),(x-1,z),(x,z+1),(x+1,z)):
            if (u,v) in path:continue
            top=next((y for y in range(91,68,-1) if b.get(u,y,v) not in (None,'air')),None)
            if top and b.get(u,top,v) in ('andesite','tuff','stone','mossy_cobblestone'):
                b.set(u,top+1,v,'azalea_leaves[persistent=true]')
    for x,y,z in ((181,70,192),(198,79,189),(222,84,199)):
        b.fill(x,68,z,x,y,z,'andesite')
        b.set(x,y+1,z,'lantern')
    _zibi_north_lodge(b)
    _zibi_open_room(b)
    _zibi_rock_path(b)

def _zibi_rock_path(b):
    """PpXXXI-38。小轩四周点线，西南支在两列石间下折至五格屋西梢。"""
    # 只在已有石土面上叠阶或将顶层换成半踏。位置、高程和级数按现有两坡推拟。
    def surface(x,z,y,face=None):
        for h in range(y-1,68,-1):
            if b.get(x,h,z) not in (None,'air'):break
            b.set(x,h,z,'tuff' if (x+z+h//2)%3 else 'andesite')
        b.set(x,y,z,'andesite_stairs[facing='+face+']' if face else
              'andesite' if (x+2*z)%5 else 'tuff')
    # 北檐西梢的石沿降半级。南边折廊原入口另在屋内，山墙不开门。
    b.set(224,86,223,'andesite_slab')
    surface(225,222,85,'west')
    # 五格屋北肩。东边原有南北坡，三踏下到山石旁，向东另绕原路登亭。
    for x in (242,243):
        for z in (217,218,219):
            surface(x,z,z-133,'south')
    # 沿石根下凹。两列石磴与错台，保留东侧高峰、西侧低谷。
    for x in (227,228):
        for z in range(222,215,-1):
            surface(x,z,z-138,'south')
        surface(x,215,77)
    for x in range(229,233):surface(x,215,77)
    # 谷底折北，靠东侧石壁回升，接向轩前。上端收窄，石肩随阶而起。
    for x in (231,232):
        surface(x,214,77,'south')
        for z in (212,213):surface(x,z,76)
        for z in range(211,205,-1):
            if x==231 and z<208:continue
            surface(x,z,288-z,'north')
    surface(232,205,82)
    for x,z,y in ((226,219,80),(226,218,79),(226,217,78),(227,214,76),
                  (228,214,75),(229,214,75),(230,214,75),(230,213,74),
                  (230,212,74),(230,211,73),(230,210,76),(230,209,77),
                  (230,208,78),(231,207,79),(231,206,80),(231,205,80),
                  (232,204,81),(233,204,82)):
        surface(x,z,y)
    # 点线回绕三格屋。南侧取石缝起伏，绕檐时从柱外过，北面保留原三格踏道。
    for x,y,d in ((233,83,'east'),(234,84,'east'),(236,84,'west'),
                  (237,83,'west'),(242,83,'east'),(243,84,'east')):
        surface(x,205,y,d)
    for x in (235,246):surface(x,204,84,'south')
    surface(234,196,83,'south')
    surface(246,196,83)
    surface(245,196,83,'east')


def _zibi_north_lodge(b):
    """北墙外点道上端三间，北面一窄格。楼层参照张宝成图，不硬指霁华楼。"""
    from timber import _Frame,_roof
    cols=(207,212,217,222)
    post='stripped_mangrove_log'
    beam='stripped_dark_oak_log[axis=x]'
    rail='stripped_mangrove_log[axis=x]'
    tie='stripped_dark_oak_log[axis=z]'
    b.fill(206,69,179,223,86,188,'stone')
    b.fill(206,87,179,223,87,188,SILL)
    b.fill(206,88,179,223,99,188,'air')
    b.fill(213,87,189,215,87,189,'stone_brick_stairs[facing=north]')
    b.fill(213,86,189,215,86,189,STONE)
    for y in (88,94):
        b.fill(207,y-1,180,222,y-1,187,'spruce_planks')
        b.fill(207,y-1,187,222,y-1,187,beam)
        for x in (207,222):
            b.fill(x,y,182,x,y+4,187,'white_terracotta')
            b.fill(x,y,182,x,y,187,STONE if y==88 else tie)
        for z in (180,182,187):
            b.fill(207,y+4,z,222,y+4,z,GREEN)
            b.fill(207,y+5,z,222,y+5,z,beam)
            for x in cols:
                b.fill(x,y,z,x,y+4,z,post)
                b.set(x,y,z,SILL if y==88 else OAK)
                b.fill(x,y+5,180,x,y+5,187,tie)
            if z==180:
                if y==94:
                    b.fill(208,y,z,221,y,z,'mangrove_fence')
                    for x in (207,222):b.set(x,y,181,'mangrove_fence')
                continue
            for x in range(208,222):
                if x in cols:continue
                if 213<=x<=216 and (z==182 or y==88):
                    if x in (213,216):
                        b.fill(x,y,z,x,y+1,z,'mangrove_planks')
                        b.fill(x,y+2,z,x,y+3,z,'mangrove_fence')
                    continue
                b.set(x,y,z,STONE if y==88 else 'mangrove_planks')
                b.fill(x,y+1,z,x,y+2,z,'mangrove_fence' if z==182 else 'white_stained_glass_pane')
                b.set(x,y+3,z,rail)
                if y==88:b.set(x,y+1,z,rail)
        # 正面窗间横披，楼上明间留半启窗。阶口前不另置陈设。
        for x in cols:
            for z,d in ((188,'north'),(179,'south')):
                b.set(x,y+4,z,'dark_oak_stairs[half=top,facing='+d+']')
                b.set(x,y+5,z,tie)
        b.fill(207,y+5,184,222,y+5,184,beam)
        for x in (210,215):
            b.set(x,y+4,184,'lantern[hanging=true]')
    for x in (213,214,215,216):
        b.fill(x,95,187,x,96,187,'air')
        b.set(x,94,187,rail)
        b.set(x,97,188,'spruce_trapdoor[half=top,facing=south]')
    for x in (207,212,217,222):
        b.set(x,98,188,GREEN)
    b.fill(207,93,187,222,93,187,beam)
    b.fill(207,93,189,222,93,189,'deepslate_tile_slab[type=top]')
    b.fill(207,93,188,222,93,188,'dark_oak_slab[type=top]')
    for x in (207,212,217,222):b.set(x,93,188,'dark_oak_stairs[facing=north,half=top]')
    # 东次间六级折梯，踏面分两股，各三步。出口向南回明间，北廊在梯背之外。
    b.fill(220,93,183,221,93,185,'air')
    b.fill(220,88,183,221,90,183,OAK)
    for i in range(3):
        b.set(221,88+i,186-i,'spruce_stairs[facing=north]' if i else 'spruce_stairs[facing=east]')
        if i:b.fill(221,88,186-i,221,87+i,186-i,OAK)
        b.set(220,91+i,184+i,'spruce_stairs[facing=south]')
        b.set(220,90+i,184+i,'dark_oak_stairs[half=top,facing=north]')
    b.fill(219,94,183,219,94,185,'dark_oak_fence')
    b.fill(219,89,183,219,93,183,post)
    b.fill(219,91,184,219,92,185,'spruce_fence')
    b.set(219,88,183,SILL)
    b.set(221,94,186,'dark_oak_fence')
    _roof(_Frame(b,214,183,'s'),100,16,8,2,'gable','gray','study',(-7,-2,3,8))


def _zibi_open_room(b):
    """楼东南小三格。参照复原画取敞轩，仅示两山坐槛与后檐短栏。"""
    from timber import _Frame,_roof
    b.fill(234,69,197,246,82,203,'stone')
    b.fill(234,83,197,246,83,203,SILL)
    b.fill(235,83,198,245,83,202,'spruce_planks')
    b.fill(234,84,197,246,91,203,'air')
    b.fill(239,83,196,241,83,196,'andesite_stairs[facing=south]')
    b.fill(239,82,196,241,82,196,'stone')
    b.fill(239,83,204,241,83,204,'andesite_stairs[facing=north]')
    b.fill(239,69,204,241,82,205,'stone')
    # 檐外石坪收在原图南面一列山石处，保留西南望后殿的缺口。
    for x in range(238,243):
        b.fill(x,69,206,x,83+(x==242),206,'tuff' if x%2 else 'andesite')
        b.set(x,84+(x==242),206,'andesite_slab')
    for x in (235,245):
        b.fill(x,84,199,x,84,201,'mangrove_slab')
        b.fill(x,89,198,x,89,202,'dark_oak_log[axis=z]')
    for z in (198,202):
        for x in (235,238,242,245):
            b.set(x,84,z,'smooth_stone')
            b.fill(x,85,z,x,88,z,'stripped_mangrove_log')
            b.fill(x,89,197,x,89,203,'stripped_dark_oak_log[axis=z]')
        for x in (236,237,243,244):
            b.set(x,84,z,'mangrove_fence')
        b.fill(235,88,z,245,88,z,'stripped_mangrove_log[axis=x]')
        b.fill(235,89,z,245,89,z,GREEN)
    b.fill(238,89,200,242,89,200,'dark_oak_log[axis=x]')
    for x in (238,242):b.set(x,88,200,'lantern[hanging=true]')
    _roof(_Frame(b,240,200,'s'),90,11,5,2,'xie','gray','garden',(-5,-2,2,5))


def _zibi_study(b):
    """资料2图125后进五间。资料152页81、570页57只定两额、仙楼和东次间床。"""
    from timber import _Frame,_roof
    t=_Frame(b,184,212,'s')
    cols=(169,175,181,187,193,199)
    wood='stripped_mangrove_log'
    cross='stripped_dark_oak_log[axis=z]'
    beam='stripped_dark_oak_log[axis=x]'
    sash='stripped_mangrove_log[axis=x]'
    # 图125前后均有一窄廊。前后各两蹬，东西端同连廊仅差一级。
    b.fill(168,69,205,200,69,219,STONE)
    b.fill(168,70,205,200,70,219,'smooth_stone')
    b.fill(170,70,209,198,70,215,'spruce_planks')
    for sign in (-1,1):
        d='north' if sign>0 else 'south'
        z=212+8*sign
        b.fill(180,69,z,188,69,z,STONE)
        b.fill(181,70,z,187,70,z,f'stone_brick_stairs[facing={d}]')
        b.fill(181,69,z+sign,187,69,z+sign,f'stone_brick_stairs[facing={d}]')
        for x in (180,188):
            b.set(x,70,z,'smooth_stone_slab')
            b.set(x,69,z+sign,'smooth_stone_slab')
        d='west' if sign>0 else 'east'
        b.set(184+16*sign,70,217,f'stone_brick_stairs[facing={d}]')
    # 五间六缝，檐柱与内柱各两列。山墙落在内柱之间，前后檐下可穿。
    for x in (169,199):
        b.fill(x,71,208,x,77,216,'white_terracotta')
        b.fill(x,71,208,x,72,216,STONE)
        b.fill(x,76,208,x,76,216,cross)
    for sign in (-1,1):
        inner=212+4*sign
        outer=212+6*sign
        d='north' if sign>0 else 'south'
        for z in (inner,outer):
            for x in cols:
                b.fill(x,71,z,x,77,z,wood)
                b.set(x,71,z,SILL)
            b.fill(169,77,z,199,77,z,beam)
        b.fill(169,78,outer+sign,199,78,outer+sign,beam)
        b.fill(169,76,outer,199,76,outer,GREEN)
        # 槛窗内收。明间中央开三格，门扇靠两侧，楼下横披与楼上隔栅分开。
        for x in range(170,199):
            if x in cols:continue
            if abs(x-184)<=2:
                if abs(x-184)==2:
                    b.fill(x,71,inner,x,72,inner-sign,'mangrove_planks')
                    b.fill(x,73,inner,x,74,inner-sign,'mangrove_fence')
            else:
                b.set(x,71,inner,STONE)
                b.set(x,72,inner,sash)
                b.fill(x,73,inner,x,74,inner,
                       wood if x in (172,178,190,196) else 'white_stained_glass_pane')
            b.set(x,75,inner,sash)
            b.set(x,76,inner,'mangrove_fence')
        # 榫头和廊下短挑。两匾背后保留整木，匾前不挂灯。
        for x in cols:
            b.set(x,76,outer,'chiseled_sandstone')
            b.set(x,77,outer+sign,f'dark_oak_stairs[facing={d},half=top]')
            b.set(x,78,outer+2*sign,f'spruce_stairs[facing={d},half=top]')
        for x in (172,178,190,196):
            b.set(x,78,outer+sign,cross)
    b.fill(181,76,207,187,76,207,beam)
    # 牌面宽于单个墙牌，背枋前方不穿额。
    b.fill(182,75,208,186,75,208,'air')
    _tablet(b,184,75,207,'紫碧山房')
    _tablet(b,184,76,218,'樂在人和')
    # 资料2图124后殿屋面只作轮廓参照。灰瓦起脊，山面短出檐，屋内不加通层平顶。
    _roof(t,79,31,13,2,'xie','gray','study',tuple(x-184 for x in cols))
    for x in cols:
        b.fill(x,78,206,x,78,218,cross)
    for z in (208,216):
        b.fill(170,79,z,198,79,z,beam)
    for x in cols[1:-1]:
        for z in (210,214):
            b.set(x,79,z,wood)
        b.fill(x,80,210,x,80,214,cross)
        b.set(x,81,212,wood)
    _zibi_backcourt(b)
    _zibi_loft(b)
    _zibi_bearings193(b)
    # 沿用原模型照明，随新柱线归到次间、梁底。灯样与挂点为游览取舍。
    for x in (175,193):
        for z in (205,219):
            b.fill(x,76,z,x,77,z,'chain')
            b.set(x,75,z,'lantern[hanging=true]')
    b.fill(181,76,212,181,77,212,'chain')
    b.set(181,75,212,'lantern[hanging=true]')
    b.set(194,74,210,'lantern[hanging=true]')


def _zibi_loft(b):
    """东次间床依原记。仙楼置于东次、梢两间。梯口和床围均为推拟，留明间贯通。"""
    wood='stripped_dark_oak_log'
    # 局部板层接入东山墙。下口挑在东次间西柱列，向堂心露出二层栏槛。
    b.fill(187,75,209,198,75,215,'spruce_planks')
    for x in (187,193,198):
        b.fill(x,75,209,x,75,215,wood+'[axis=z]')
    for z in (211,214):
        b.fill(192,75,z,197,75,z,wood+'[axis=x]')
    b.fill(187,76,209,187,76,215,'dark_oak_fence')
    for z in (209,215):
        b.fill(187,76,z,187,77,z,wood)
    # 一床两幅，东次间北半靠窗。床柱在四角，上枋与楼楞分层。
    b.fill(188,71,209,192,71,211,OAK)
    for z in (210,211):
        b.set(189,72,z,'white_bed[facing=west,part=head]')
        b.set(190,72,z,'white_bed[facing=west,part=foot]')
    for x in (188,192):
        b.fill(x,72,209,x,72,211,'dark_oak_fence')
        for z in (209,211):
            b.fill(x,72,z,x,73,z,'dark_oak_fence')
        b.fill(x,74,209,x,74,211,'dark_oak_slab[type=top]')
    b.fill(189,72,209,191,72,209,'dark_oak_fence')
    for z in (209,211):
        b.fill(189,74,z,191,74,z,'dark_oak_slab[type=top]')
    # 东尽间进梯，西行五级，梯口上方不穿梁。梯旁两道栏避开床前与南窗下小径。
    for j in range(5):
        x=196-j
        b.fill(x,71,212,x,71+j,213,OAK)
        b.fill(x,71+j,212,x,71+j,213,'spruce_stairs[facing=west]')
        if j<4:b.fill(x,72+j,212,x,75,213,'air')
    for z in (211,214):
        b.fill(193,76,z,197,76,z,'dark_oak_fence')
    b.fill(197,76,212,197,76,213,'dark_oak_fence')


def _zibi_bearings193(b):
    """后殿两山按原缝接承木。床与仙楼见记载，四角收头和梁下短托推拟。"""
    for x in (170,198):
        # 山花内收一格。顺进深接前后两檩，短木搭回原山墙顶梁。
        b.fill(x,79,209,x,79,215,'stripped_dark_oak_log[axis=z]')
        for z in (208,210,214,216):
            b.set(x,78,z,'stripped_dark_oak_log[axis=x]')
    # 只补床架四个上角的下半格。楼楞、床面、槛窗及楼梯照旧。
    for x in (188,192):
        for z in (209,211):
            b.set(x,74,z,'stripped_dark_oak_log')


def _zibi_gallery(b):
    """图125北院两侧分节。西廊入山洞，东廊在横云堂旁向内收。"""
    rail='stripped_dark_oak_log[axis=z]'
    tie='stripped_dark_oak_log[axis=x]'
    # 以原有南院两路为接点。西洞南北台边和横穿的廊檐另随洞口起伏。
    # 西廊南段内错让开坐洞。南楼北廊一气排柱，明间不立柱。
    _gallery(b,(114.5,351.5),(114.5,356))
    _gallery(b,(106.25,356),(115,356))
    b.fill(182,69,269,186,69,269,'stone_brick_stairs[facing=south]')
    for x,start,end,bents in (
            (166,216,244,(216,221,225,229,233,237,240)),
            (171,252,272,(252,256,260,264,268)),
            (202,216,243,(216,221,225,229,233,237,240)),
            (200,241,255,(244,248,252))):
        b.fill(x-2,69,start,x+2,69,end,STONE)
        b.fill(x-1,69,start,x+1,69,end,'smooth_stone')
        for i in (-1,1):
            b.fill(x+2*i,74,start,x+2*i,74,end,rail)
            b.fill(x+3*i,75,start,x+3*i,75,end,'deepslate_tile_slab')
            b.fill(x+2*i,75,start,x+2*i,75,end,'deepslate_tiles')
            b.fill(x+i,76,start,x+i,76,end,'deepslate_tile_slab')
        b.fill(x-1,75,start,x+1,75,end,tie)
        b.fill(x,76,start,x,76,end,'polished_deepslate')
        for z in bents:
            b.fill(x-2,74,z,x+2,74,z,tie)
            for i in (-2,2):
                b.set(x+i,70,z,SILL)
                b.fill(x+i,71,z,x+i,73,z,'stripped_mangrove_log')
                b.set(x+i,73,z,GREEN)
                d='west' if i<0 else 'east'
                b.set(x+i//2,73,z,f'dark_oak_stairs[facing={d},half=top]')
    for x,z in ((166,221),(166,229),(166,237),(171,260),(171,268),(202,221),(202,229),(202,237),(200,248)):
        b.set(x,73,z,'lantern[hanging=true]')
    # 廊头两列柱之间只作枋，转入殿前廊的踏步留出净空。
    for x in (166,202):
        b.fill(x-2,74,216,x+2,74,216,tie)
        b.fill(x-2,73,216,x+2,73,216,GREEN)
    for z in (242,254):
        b.fill(199,75,z-1,203,75,z+1,'deepslate_tiles')
        b.fill(199,76,z,203,76,z,'polished_deepslate_slab')


def _zibi_summit(b):
    """图125 六边平面在北坡东段。以原南石径为起点，保留峰高，将山脊接向东北。"""
    from timber import _polygon
    # 南行旧径接至低肩后向东转，避开山脊西侧。北山麓离墙留道，落石不改东楼和廊。
    for x in range(227,281):
        for z in range(170,235):
            a=(x-261+.18*(z-192))/20
            c=(z-192)/22
            # 平台下石根，西南走脊。走势从干壁到南磴，崖面层次为推定。
            d=hypot(a,c)
            e=hypot((x-255+.32*(z-210))/15,(z-210)/30)
            h=max(0,round(max((1-d)*30,(1-e)*23)+1.2*sin(.41*z+.17*x)*sin(.66*x)))
            if h<=0:continue
            y=min(86,68+h)
            while y>=68 and b.get(x,y,z) in (None,'air'):
                m=('stone','andesite','tuff','stone','mossy_cobblestone')[(z//4+x//3+y//3)%5]
                b.set(x,y,z,m if y>69 else 'stone')
                y-=1
    # 廊外接入旧踏步。中间疏落踏石之间连成一线，转折处保留平台。
    axes=[(248,237),(248,226),(254,226),(254,216),(259,216),(259,207),(261,207),(261,198)]
    route=[]
    for (p,q),(u,v) in zip(axes,axes[1:]):
        dx=(u>p)-(u<p)
        dz=(v>q)-(v<q)
        while (p,q)!=(u,v):
            route.append((p,q))
            p+=dx
            q+=dz
    route.append(axes[-1])
    # 两肩间收为浅鞍，南下三级再北上三级。石脊在路两旁随之收低。
    for x,z in route:
        for a in range(x-1,x+2):
            for c in range(z-1,z+2):
                if c>=237:continue
                y=86-max(0,min(3,224-c,c-208))
                b.fill(a,y+1,c,a,96,c,'air')
                b.set(a,y,c,'andesite' if (a+c)%4 else 'polished_andesite')
                if c in (221,222,223,209,210,211):
                    b.set(a,y+1,c,'andesite_stairs[facing='+('north' if c<=211 else 'south')+']')
                for h in range(y-1,67,-1):
                    if b.get(a,h,c) not in (None,'air'):break
                    b.set(a,h,c,'stone' if h%3 else 'tuff')
    for x,z,r,h in ((244,224,3,90),(250,218,2,89),(258,221,2,91),
                    (263,215,2,90),(256,204,2,89),(266,202,3,92),
                    (267,190,2,90),(253,189,2,88),(255,197,2,87)):
        for u in range(x-r,x+r+1):
            for v in range(z-r,z+r+1):
                ds=hypot(u-x,v-z)
                if ds>r or (u-261)**2+(v-192)**2<=25:continue
                if any(max(abs(u-a),abs(v-c))<=1 for a,c in route):continue
                top=h-round(ds*1.65)+(v+u)%2
                for j in range(top,68,-1):
                    if b.get(u,j,v) not in (None,'air'):break
                    b.set(u,j,v,('tuff','andesite','stone','stone')[(u//2+v//2+j//2)%4])
    # 尺度依图125六方与南麓八角之比。两亭为不同平面，山上按图126朱柱，不立题名。
    pavilion(b,261,87,192,7,sides=6,h=6)
    corners,deck,_=_polygon(6,3)
    for i,j,_ in deck:
        b.set(261+i,86,192+j,'stone')
    # 旧坡肩的悬臂石根部随新山脊补涩，保留上部自然出挑。
    for x,z,h in ((235,214,92),(238,214,93),(237,213,92),(239,214,93),(240,213,92),
                  (236,214,91),(238,215,90),(240,212,90),(237,214,88),(235,220,89)):
        for j in range(h,68,-1):
            if b.get(x,j,z) not in (None,'air'):continue
            b.set(x,j,z,'andesite' if j%4<2 else 'tuff')
    for i,j in corners:
        x,z=261+i,192+j
        b.fill(x,89,z,x,91,z,'stripped_mangrove_log')
    # 图126为研究复原。临末级两侧叠石竖向收束，留足台阶三格。
    for x,z,h in ((258,199,89),(259,199,90),(259,200,88),
                  (263,198,89),(264,198,88),(263,201,88),(264,201,90)):
        for y in range(h,68,-1):
            if b.get(x,y,z) not in (None,'air'):break
            b.set(x,y,z,'tuff' if y==h else 'andesite')
    # 成组登临的末级向北。阶下留一段转身石坪。
    b.fill(260,87,197,262,87,197,'andesite_stairs[facing=north]')
    b.fill(260,86,197,262,86,198,'andesite')
    # 西檐外短落脚石与南侧台坪相接，保留栏内六边平面。
    b.fill(257,87,196,258,87,196,'andesite')
    b.fill(257,87,194,257,87,195,'andesite')
    for x in (259,263):
        b.set(x,86,197,'tuff')


def _zibi_hill(b):
    # 东廊的断头接回中院。通往南麓翼翠亭和山阶的两路在转角处分开。
    # 图125东廊外留白，仅铺石与三间屋西山口相接。
    b.fill(202,69,259,209,69,261,SILL)
    b.fill(202,70,259,209,73,261,'air')
    for z in (260,268):
        b.fill(219,70,z-1,221,73,z+1,'air')
        b.fill(219,69,z-1,221,69,z+1,SILL)
    b.fill(219,69,270,221,69,270,SILL)
    b.fill(219,70,270,221,73,270,'air')
    b.fill(219,69,271,221,69,271,'stone_brick_stairs[facing=north]')
    b.fill(219,68,272,221,68,278,'gravel')
    b.fill(219,69,272,221,71,277,'air')
    b.fill(230,69,267,232,73,269,'air')
    b.fill(230,69,267,232,69,269,SILL)
    b.fill(233,69,267,233,69,269,'stone_brick_stairs[facing=west]')
    for x,z,X,Z in ((234,267,249,269),(247,255,249,268)):
        b.fill(x,68,z,X,68,Z,'andesite')
        b.fill(x,69,z,X,72,Z,'air')
    # 岩磴收为三格，留两侧块石。向北经坡肩转入山亭，南麓翼翠亭原址。
    for z in range(237,255):
        h=323-z
        b.fill(247,h+1,z,249,h+3,z,'air')
        b.fill(247,h,z,249,h,z,'andesite_stairs[facing=north]' if z%3 else 'stone_brick_stairs[facing=north]')
        for side in (-1,1):
            x=248+side*2
            b.set(x,h,z,'tuff' if z%2 else 'stone')
            if (z+side)%4 in (0,1):
                b.set(x,h+1,z,'andesite' if z%3 else 'mossy_cobblestone')
    # 图104、126的叠石竖面和高低层理。相邻石层错缝出挑，石级中线不动。
    for a,c,r,s,h in ((242,241,5,3,86),(254,242,4,2,84),(239,244,6,4,84),
                      (256,247,6,4,81),(243,249,4,3,78),(235,251,5,3,74),
                      (254,252,4,3,74),(260,249,4,2,75)):
        for x in range(a-r,a+r+1):
            for z in range(c-s,c+s+1):
                if abs(x-248)<3 or (x>=255 and z<=240):continue
                d=((x-a)/r)**2+((z-c)/s)**2
                if d>1.05:continue
                y=h-int(3*d)+round(.7*sin(x+z*1.8))
                for k in range(y,68,-1):
                    if b.get(x,k,z) and b.get(x,k,z)!='air':break
                    mat=('stone','andesite','tuff','stone','mossy_cobblestone')[(k//2+z//4+x//5)%5]
                    b.set(x,k,z,mat)

    _zibi_summit(b)
    # 图125南麓八角亭，图下墨条不能单凭其形判断阶道。南接旧路与柱色推拟。
    from timber import _polygon
    for u,v in _polygon(8,4)[0]:
        b.fill(220+u,71,284+v,220+u,73,284+v,'stripped_mangrove_log')
    b.fill(219,68,290,221,68,296,'andesite')
    for side in (-1,1):
        b.fill(220+side*2,68,291,220+side*2,68,294,'gravel')
        b.set(220+side*3,69,289,'tuff')
        b.set(220+side*3,69,290,'andesite_slab')
    for x,z in ((214,282),(215,288),(225,279),(225,288),(225,289)):
        b.set(x,69,z,'andesite')
        b.set(x,70,z,'andesite_slab')


def _zibi_hanyuqing(b):
    """国图样034-1“含餘清”。三间前后各一窄条，南檐东接西廊。"""
    from timber import _Frame,_roof
    t=_Frame(b,154,284,'s')
    rows=(147,152,157,162)
    wood='stripped_spruce_log'
    cross='stripped_dark_oak_log[axis=z]'
    tie='stripped_dark_oak_log[axis=x]'
    # 沿用西南旧台及水下支承。两窄条作前后廊，不沿出水一面设登岸踏步。
    b.fill(146,69,279,162,69,290,SILL)
    b.fill(148,69,282,161,69,286,'spruce_planks')
    for x in (147,162):
        b.fill(x,70,281,x,75,287,'white_terracotta')
        b.fill(x,70,281,x,71,287,STONE)
        b.set(x,70,280,'spruce_fence')
    b.fill(147,70,288,147,70,289,'spruce_fence')
    b.fill(146,68,290,162,68,290,SILL)
    for j in (-1,1):
        v=284+3*j
        z=279 if j<0 else 290
        f='north' if j==1 else 'south'
        b.fill(147,70,z,162,70,z,'spruce_fence')
        for x in range(148,162):
            if x in rows or 153<=x<=156:continue
            b.set(x,70,v,STONE)
            b.set(x,71,v,'stripped_spruce_log[axis=x]')
            b.fill(x,72,v,x,73,v,'spruce_fence' if x in (149,160) else 'white_stained_glass_pane')
        b.fill(147,74,v,162,74,v,'spruce_fence')
        for x in rows:
            for u in (z,v):
                b.set(x,70,u,SILL)
                b.fill(x,71,u,x,74,u,wood)
            b.set(x,75,z+j,f'dark_oak_stairs[facing={f},half=top]')
        b.fill(147,75,v,162,75,v,tie)
        b.fill(147,75,z,162,75,z,tie)
        b.fill(147,74,z,162,74,z,'stripped_spruce_log[axis=x]')
    _roof(t,77,16,12,2,'gable','gray','service',tuple(x-154 for x in rows))
    for x in rows:
        b.fill(x,76,279,x,76,290,cross)
    for z in (282,286):
        b.fill(148,77,z,161,77,z,tie)
    for x in (152,157):
        b.set(x,75,284,'lantern[hanging=true]')
    # 原图廊头抵南侧窄廊。西廊南端折向西，与北侧石径、南楼廊下相连。
    for x in (169,173):
        b.fill(x,74,272,x,74,290,cross)
        b.fill(x,75,272,x,75,290,'deepslate_tiles')
    b.fill(169,69,272,173,69,290,STONE)
    b.fill(170,69,272,172,69,289,'smooth_stone')
    b.fill(170,75,272,172,75,290,'deepslate_tiles')
    b.fill(170,76,272,172,76,290,'deepslate_tile_slab')
    b.fill(171,76,272,171,76,288,'polished_deepslate')
    for x in (168,174):
        b.fill(x,75,272,x,75,290,'deepslate_tile_slab')
    for z in (278,282,286,290):
        b.fill(169,74,z,173,74,z,tie)
        for x in (169,173):
            b.set(x,70,z,SILL)
            b.fill(x,71,z,x,73,z,wood)
    b.set(171,73,282,'lantern[hanging=true]')
    b.fill(162,69,286,168,69,290,STONE)
    b.fill(162,69,287,168,69,289,'smooth_stone')
    for z in (286,290):
        b.fill(162,74,z,169,74,z,tie)
        b.fill(162,75,z,169,75,z,'deepslate_tile_slab')
        b.fill(164,68,z,168,68,z,SILL)
        b.fill(162,70,z,168,70,z,'spruce_fence')
        for x in (162,166):
            b.fill(x,71,z,x,73,z,wood)
            b.set(x,70,z,SILL)
    b.fill(162,75,287,169,75,289,'deepslate_tiles')
    b.fill(162,76,288,171,76,288,'polished_deepslate_slab')
    b.fill(166,74,286,166,74,290,cross)
    b.fill(170,70,290,172,70,290,'spruce_fence')
    # 图127在含餘清北窗下和东北隅各有一组石。留天井，石不抵横枋。
    for x,z,h in ((151,278,70),(152,278,71),(153,278,70),(154,278,69),
                  (155,278,70),(154,277,69),(162,278,71),(163,278,72),
                  (163,279,71),(164,277,73),(165,276,72),(165,277,71),(166,276,70)):
        b.fill(x,66 if x<161 else 67,z,x,h-1,z,'tuff' if x%2 else 'stone')
        b.set(x,h,z,'andesite' if (x+z)%2 else 'mossy_cobblestone')
        if h==71 or (x==153 and h==70):b.set(x,h+1,z,'andesite_slab')
    # 034-1洞口外余地，南去折廊。由三开间北明窗望石，向南入通廊。
    b.fill(166,69,270,169,69,272,'andesite')
    b.fill(167,69,272,168,69,276,'andesite')
    # 回廊原折角仅有瓦面。两根额枋交在角柱，转角天花留井。
    for x in (169,173):
        b.fill(x,70,290,x,73,290,wood)
        b.set(x,70,290,SILL)
        b.fill(x,73,287,x,73,289,'stripped_spruce_log[axis=z]')
    b.fill(169,74,288,173,74,288,tie)
    b.fill(168,74,286,168,74,290,cross)
    b.fill(169,73,290,173,73,290,'stripped_spruce_log[axis=x]')
    b.fill(170,76,288,172,76,288,'polished_deepslate_slab')
    for x in (152,157):
        b.fill(x,77,282,x,77,286,cross)
        b.set(x,78,284,wood)
    b.fill(152,79,284,157,79,284,tie)


def _zibi_front(b):
    """样034-1西山旁贴签紫碧山房。三间南出廊，北接横廊。二层随前稿，未定此处即改楼之门。"""
    from timber import _Frame,_roof
    cols=(175,181,187,193)
    wood='stripped_mangrove_log'
    tie='dark_oak_log[axis=x]'
    beam='stripped_dark_oak_log[axis=z]'
    # 前檐柱外不另起一道栏墙。横廊与楼下厅共用同一层地面。
    b.fill(174,68,275,194,68,286,STONE)
    b.fill(174,69,275,194,69,286,SILL)
    b.fill(176,69,276,192,69,282,'spruce_planks')
    b.fill(182,69,272,186,69,275,SILL)
    b.fill(182,70,272,186,74,275,'air')
    b.fill(182,74,274,186,74,274,tie)
    b.fill(182,69,287,186,69,287,'stone_brick_stairs[facing=north]')
    b.fill(182,68,287,186,68,289,'andesite')
    # 两层同柱线。楼下穿厅、上层门窗、南外廊和西次间的槛窗皆据平面推拟。
    for y in (70,78):
        if y>70:
            b.fill(175,y-1,275,193,y-1,285,'spruce_planks')
            b.fill(175,y-1,275,193,y-1,275,tie)
            b.fill(175,y-1,285,193,y-1,285,tie)
            b.fill(175,y,285,193,y,285,'dark_oak_fence')
            for x in (175,193):
                b.fill(x,y,283,x,y,285,'dark_oak_fence')
        for x in (175,193):
            b.fill(x,y,275,x,y+5,283,'white_terracotta')
            b.fill(x,y,275,x,y,283,STONE)
            b.fill(x,y+5,275,x,y+5,285,beam)
            if x==175:
                b.fill(x,y+1,277,x,y+1,281,beam)
                b.fill(x,y+2,277,x,y+3,281,'white_stained_glass_pane')
            b.fill(x,y+1,279,x,y+4,279,wood)
        for z in (275,283,285):
            b.fill(175,y+5,z,193,y+5,z,tie)
            for x in cols:
                b.set(x,y,z,'smooth_stone' if y==70 else 'mangrove_planks')
                b.fill(x,y+1,z,x,y+4,z,wood)
                b.set(x,y+5,z,GREEN)
                for d in (-1,1):
                    if 175<x+d<193:
                        face='east' if d<0 else 'west'
                        b.set(x+d,y+4,z,'dark_oak_stairs[half=top,facing='+face+']')
            if z==285:continue
            for l,r in zip(cols,cols[1:]):
                for x in range(l+1,r):
                    b.set(x,y+4,z,'mangrove_fence')
                    if l==181 and (y==70 or z==283):
                        if y==78 and abs(x-184)==2:
                            b.fill(x,y,z,x,y+3,z,wood)
                        continue
                    b.set(x,y,z,STONE if y==70 else 'mangrove_planks')
                    b.set(x,y+1,z,tie)
                    b.fill(x,y+2,z,x,y+3,z,wood if x==(l+r)//2 else 'white_stained_glass_pane')
        for x in cols:
            b.fill(x,y+6,275,x,y+6,285,beam)
            b.fill(x,y+5,283,x,y+5,285,beam)
        for z in (275,279,283,285):
            b.fill(175,y+6,z,193,y+6,z,tie)
        for x in (181,187):
            b.fill(x,y,279,x,y+5,279,wood)
            b.set(x,y,279,SILL if y==70 else 'dark_oak_planks')
            b.fill(x,y+5,276,x,y+5,282,beam)
    # 东次间沿用两股四级的回梯。洞口止于返梯北端，不凿断后檐横枋。
    b.fill(191,76,277,192,77,281,'air')
    b.fill(191,73,277,192,73,277,'spruce_planks')
    b.fill(191,70,277,192,72,277,'stripped_dark_oak_log')
    for i in range(4):
        for x,z,y,d,back in ((192,281-i,70+i,'north','south'),(191,278+i,74+i,'south','north')):
            b.set(x,y,z,'spruce_stairs[facing='+d+']')
            if y>70:b.set(x,y-1,z,'dark_oak_stairs[half=top,facing='+back+']')
    # 楼口东壁封护，沿洞口两边设木栏。上层由南面下梯。
    b.fill(190,78,277,190,78,281,'dark_oak_fence')
    b.fill(190,78,276,192,78,276,'dark_oak_fence')
    b.set(192,78,282,'dark_oak_fence')
    for z in (277,281):
        b.fill(190,78,z,190,79,z,wood)
        b.set(190,80,z,'dark_oak_slab')
    b.fill(190,73,277,190,76,277,wood)
    b.fill(190,74,278,190,74,279,'spruce_fence')
    b.fill(190,75,280,190,75,281,'spruce_fence')
    b.fill(190,73,278,190,73,279,'dark_oak_log[axis=z]')
    b.fill(190,74,280,190,74,281,'dark_oak_log[axis=z]')
    # 楼梯近处临墙短梁和楼层边枋。室内无确证的屏座、陈设不补。
    for z in (276,282):b.fill(188,76,z,192,76,z,tie)
    b.fill(190,76,276,190,76,282,beam)
    b.fill(175,76,285,193,76,285,tie)
    for x in (178,189):
        b.fill(x,75,279,x,76,279,'stripped_dark_oak_log')
        b.set(x,74,279,'lantern[hanging=true]')
    b.fill(180,83,279,188,83,279,tie)
    for x in (182,186):b.set(x,82,279,'lantern[hanging=true]')
    _roof(_Frame(b,184,280,'s'),85,19,11,2,'xie','gray','garden',(-9,-3,3,9))


def _zibi_rise(b):
    """图125。下三间前有廊，东山墙近北端接曲折廊，止于上五格西梢。未据题签分配室名。"""
    from timber import _Frame,_roof
    tx='stripped_dark_oak_log[axis=x]'
    tz='stripped_dark_oak_log[axis=z]'
    post='stripped_spruce_log'
    # 山肩西缓东高，借旧峰脊的标高定上屋前地坪。仅补石，不另辟沟、洞。
    def foot(x,z,y):
        for j in range(y,67,-1):
            if b.get(x,j,z) not in (None,'air','cave_air'):break
            b.set(x,j,z,('stone','tuff','andesite','stone','mossy_cobblestone')[(x//3+j//2+z//2)%5])
    for x in range(212,247):
        for z in range(212,254):
            d=max(0,225-x)**2+max(0,224-z,z-230)**2
            if d>178:continue
            y=min(85,87-round(1.37*d**.5)+round(1.1*sin(1.3*x+.6*z)+1.3*sin(x*.7-z*.5)))
            if y>68:foot(x,z,y)
    # 上一版穿堂位置只有走廊。保留中院、翼翠亭及原东山外磴三处入口。
    b.fill(207,70,255,223,81,265,'air')
    b.fill(205,68,259,206,68,261,STONE)
    b.fill(207,68,255,223,68,265,STONE)
    for x,z,u,v in ((218,265,221,270),(221,267,232,269)):
        b.fill(x,68,z,u,68,v,STONE)
        b.fill(x,69,z,u,69,v,'andesite')
        b.fill(x,70,z,u,73,v,'air')
    for x in range(213,218):
        b.set(x,69,266,'stone_brick_stairs[facing=north]')
    for x,z,h in ((207,266,70),(208,266,71),(208,267,69),(209,267,70),(210,267,69),
                  (211,266,69),(217,268,69),(217,269,70),(217,270,69)):
        foot(x,z,h)
        if (z+x)%3==0:b.set(x,h+1,z,'andesite_slab')
    # 低屋略收两梢，上屋五格等分。模型窗槛、内柱、檐托和开门处随通行推定。
    for y,cols,n,south in ((70,(208,212,218,222),256,264),(87,(226,230,234,238,242,246),224,230)):
        l,r=cols[0],cols[-1]
        low=y==70
        front=south-2 if low else south
        if not low:
            for x in range(l-1,r+2):
                for z in range(n-1,south+2):foot(x,z,y-2)
            b.fill(l-1,y,n-1,r+1,y+10,south+1,'air')
        b.fill(l-1,y-1,n-1,r+1,y-1,south+1,SILL)
        b.fill(l+1,y-1,n+1,r-1,y-1,front-1,'spruce_planks')
        for x in (l,r):
            for z in range(n+1,front):
                if low and (x==l and 259<=z<=261 or x==r and 257<=z<=259):continue
                if not low and x==r and 225<=z<=227:continue
                b.set(x,y,z,STONE)
                b.fill(x,y+1,z,x,y+4,z,'white_terracotta')
                if not low and x==l and 226<=z<=228:
                    b.fill(x,y+2,z,x,y+3,z,'white_stained_glass_pane')
            b.fill(x,y+4,n,x,y+4,front,tz)
        for z in ((n,front,south) if low else (n,front)):
            b.fill(l,y+5,z,r,y+5,z,tx)
            for x in cols:
                b.set(x,y,z,'smooth_stone')
                b.fill(x,y+1,z,x,y+4,z,post)
                for d in (-1,1):
                    if l<x+d<r:
                        b.set(x+d,y+4,z,'dark_oak_stairs[half=top,facing='+('east' if d<0 else 'west')+']')
            if low and z==south:continue
            for i,(p,q) in enumerate(zip(cols,cols[1:])):
                if z==front and (low and i in (1,2) or not low and i==0):continue
                b.fill(p+1,y,z,q-1,y,z,'spruce_planks')
                b.fill(p+1,y+1,z,q-1,y+1,z,tx)
                b.fill(p+1,y+2,z,q-1,y+3,z,'white_stained_glass_pane')
                b.set((p+q)//2,y+4,z,'spruce_fence')
        for x in cols:
            b.fill(x,y+5,n,x,y+5,south,tz)
            b.fill(x,y+6,n,x,y+6,south,tz)
        for z in (n,(n+south)//2,south):
            b.fill(l,y+6,z,r,y+6,z,tx)
        center=(l+r)//2
        _roof(_Frame(b,center,(n+south)//2,'s'),y+7,r-l+1,south-n+1,1,'juan','gray','study',tuple(x-center for x in cols))
        for x in ((212,218) if low else (230,242)):
            b.set(x,y+4,(n+front)//2,'lantern[hanging=true]')
    # 上屋东山墙开向山石，与原外磴平接。内外坡线分行，未连成一圈上层廊。
    b.fill(247,86,225,247,86,227,SILL)
    b.fill(247,87,225,247,90,227,'air')
    # 夹道两折，中段平，南北两臂顺坡落瓦。三格通行，折角不落中柱。
    def level(t):
        # 阶鼻只放在南北直段。每段到转角前已收平。
        return 70+sum(t<=v for v in range(244,255) if v!=249)+sum(t<=v for v in range(232,239))
    for z in range(260,230,-1):
        a,c=(221,225) if z>=244 else ((221,230) if z>=239 else (226,230))
        if z>=256:a=222
        h=level(z)
        step=h>level(z+1)
        if z<=255:b.fill(a,h,z,c,97,z,'air')
        for x in range(a,c+1):
            if z>=256 and x==a:continue
            foot(x,z,h-2)
            edge=x in (a,c)
            b.set(x,h-1,z,'andesite_stairs[facing=north]' if step and not edge else 'stone_bricks' if edge else SILL)
            if edge:
                b.set(x,h,z,'spruce_fence')
                if z in (260,256,252,248,243,239,235,231):
                    b.fill(x,h+1,z,x,h+4,z,post)
                    b.set(x,h,z,'smooth_stone')
                b.set(x,h+4,z,tz)
            b.set(x,h+5,z,'deepslate_tiles')
            if not edge:
                b.set(x,h+6,z,'polished_deepslate' if x==(a+c)//2 else 'deepslate_tile_slab')
        if z in (260,256,252,248,243,239,235,231):
            b.fill(a,h+4,z,c,h+4,z,tx)
            if z in (256,243,235):b.set(c-1,h+3,z,'lantern[hanging=true]')
    for z,l,r in ((260,223,225),(243,225,230),(239,221,226)):
        h=level(z)
        b.fill(l,h,z,r,h,z,'spruce_fence')
        b.fill(l,h+4,z,r,h+4,z,tx)
        for x in (l,r):
            b.fill(x,h+1,z,x,h+3,z,post)
            b.set(x,h,z,SILL)


def _zibi_landing(b):
    """图125、图103南沿另有一门，三间、东西各两格，明间南面是临溪的踏步。"""
    from timber import _Frame,_roof
    wood='stripped_mangrove_log'
    tx='dark_oak_log[axis=x]'
    tz='stripped_dark_oak_log[axis=z]'
    # 贴北岸现有陆线。台前止于岸，水里不插桩，亦不从对岸跨桥。
    for x,z,u,v in ((190,304,220,310),(197,302,213,312)):
        b.fill(x,66,z,u,67,v,STONE)
        b.fill(x,68,z,u,68,v,SILL)
    b.fill(203,68,298,207,68,303,'andesite')
    b.fill(202,66,313,208,67,313,STONE)
    b.fill(203,68,313,207,68,313,'stone_brick_stairs[facing=north]')
    b.fill(203,66,314,207,66,316,'smooth_stone')
    b.fill(203,67,314,207,67,314,'stone_brick_stairs[facing=north]')
    # 图125门屋明间外，原有两级踏步与承台受默认地表回填。仅显出旧石面。
    b.fill(203,68,314,207,68,314,'cave_air')
    b.fill(203,67,315,207,68,316,'cave_air')
    for x in (202,208):
        b.set(x,68,313,SILL)
        b.fill(x,66,314,x,67,314,SILL)
        b.set(x,66,315,'andesite')
    # 两侧两格退后，檐较低。窄边屋入门朝北，前后槛窗、木色及内架推拟。
    for cx in (194,216):
        for z in (305,309):
            b.fill(cx-4,73,z,cx+4,73,z,tx)
            for x in range(cx-4,cx+5):
                if (x-cx)%4==0:
                    b.set(x,69,z,'smooth_stone')
                    b.fill(x,70,z,x,72,z,wood)
                    b.fill(x,74,305,x,74,309,tz)
                    continue
                if z==305 and (x>cx if cx<205 else x<cx):
                    b.set(x,72,z,'mangrove_fence')
                    continue
                b.set(x,69,z,STONE)
                b.set(x,70,z,tx)
                b.set(x,71,z,'white_stained_glass_pane')
                b.set(x,72,z,'mangrove_fence')
        end=cx+(-4 if cx<205 else 4)
        b.fill(end,69,306,end,73,308,'white_terracotta')
        b.fill(end,69,306,end,69,308,STONE)
        b.fill(cx-4,74,307,cx+4,74,307,tx)
        _roof(_Frame(b,cx,307,'s'),75,9,5,1,'gable','gray','service',(-4,0,4))
    # 北侧窄廊，前后当中通行。中央三间用一层门屋，不重复推演改楼。
    rows=(198,202,208,212)
    for x in (198,212):
        b.fill(x,69,306,x,74,310,'white_terracotta')
        b.fill(x,69,306,x,69,310,STONE)
        b.fill(x,74,303,x,74,311,tz)
    for z in (303,305,311):
        b.fill(198,75,z,212,75,z,tx)
        for x in rows:
            b.set(x,69,z,'smooth_stone')
            b.fill(x,70,z,x,74,z,wood)
            b.fill(x,76,303,x,76,311,tz)
            for dx in (-1,1):
                if 198<x+dx<212:
                    b.set(x+dx,74,z,'dark_oak_stairs[facing='+('east' if dx<0 else 'west')+',half=top]')
        if z==303:continue
        for lo in (199,209):
            b.fill(lo,69,z,lo+2,69,z,STONE)
            b.fill(lo,70,z,lo+2,70,z,tx)
            b.fill(lo,71,z,lo+2,72,z,'white_stained_glass_pane')
            b.fill(lo,73,z,lo+2,73,z,'mangrove_fence')
            b.fill(lo+1,71,z,lo+1,74,z,wood)
        b.fill(203,74,z,207,74,z,tx)
    for z in (303,307,311):b.fill(198,76,z,212,76,z,tx)
    for x in (202,208):
        b.fill(x,75,306,x,75,310,tz)
        b.set(x,74,308,'lantern[hanging=true]')
    _roof(_Frame(b,205,307,'s'),77,15,9,1,'xie','gray','garden',(-7,-3,3,7))


def _purple(b):
    # 道光后西北角。西水榭、中路两重院、东山与南面改楼。
    _land(b,108,336,115,361)
    _water(b,95,343,104,361)
    _walk(b,(110,337),(110,361),(117,363))
    _zibi_gallery(b)
    _zibi_study(b)
    _hengyun_cave(b)
    _hengyun(b)
    _zibi_front(b)
    _zibi_landing(b)
    _zibi_hanyuqing(b)
    _pier(b,102.5,359,8,5)
    _pier(b,99.5,345,12,8)
    _pier(b,105.5,348,2,24,True)
    _chengsu(b)
    _mound(b,126,345,29,27,18)
    _rock(b,123,342,13,5,y=83)
    _rock(b,130,346,10,5,y=81)
    _rock(b,121,349,10,4,y=74)
    _rock(b,120,347,9,5)
    # 东向先过石空再进三间，接东北角的山廊。
    _walk(b,(125,352),(125,357),(130,357))
    _hall(b,136,349,25,11,3,'study','juan',facing='w',levels=2)
    _gallery(b,(136,353),(136,355),(130,355))
    _hall(b,129,359,21,9,3,'study','juan')
    _ting(b,119,359,9,8)
    _zibi_hill(b)
    _zibi_rise(b)
    _zibi_north_slope(b)
    _tree(b,115,338)
    _tree(b,133,354,'flower')
    _mark(b,'紫碧山房',110,346)


def _farm(b,u,v,cols,rows):
    """稻畦以麦模拟。覆底、闭合边框的浅水沟，每排农田距水不逾四格。"""
    x,z=P(u,v)
    X,Z=x+cols*8,z+rows*28
    b.land(x-1,z-1,X+1,Z+1)
    b.fill(x,67,z,X,67,Z,'dirt')
    b.fill(x,68,z,X,68,Z,'packed_mud')
    for i in range(cols):
        a=x+8*i+1
        for j in range(rows):
            c=z+28*j+1
            if (3*i+5*j)%17==0:
                continue
            b.fill(a,68,c,a+6,68,c+26,'farmland[moisture=7]')
            b.fill(a+3,68,c,a+3,68,c+26,'water[level=0]')
            for dx in (0,4):
                b.fill(a+dx,69,c,a+dx+2,69,c+26,'wheat[age=%d]'%(5+(i*3+j*5+dx)%3))


def _rice_hall(b,front):
    """芰荷香三间周廊，多稼如云五间。檐下双层横枋、槛墙与卷棚参绢本二十四。"""
    from timber import _Frame,_roof
    z,f,e=(424,70,77) if front else (392,71,80)
    t=_Frame(b,1116,z,'s')
    a,d=(11,6) if front else (19,7)
    cols=(-8,-3,3,8) if front else (-19,-12,-4,4,12,19)
    ribs=((-a,)+cols+(a,)) if front else cols
    wood='stripped_spruce_log' if front else 'stripped_oak_log'
    w=cols[-1]
    v=d-2
    t.f(-a-1,69,-d,a+1,f-1,d,'smooth_stone')
    t.f(-w,f-1,-v,w,f-1,v,'spruce_planks')
    for side in (-1,1):
        x=w*side
        t.f(x,f,-v,x,f+1,v,STONE)
        t.f(x,f+2,-v,x,e-2,v,'white_terracotta')
        for k in (-v,0,v):
            t.f(x,f,k,x,e-1,k,wood)
        if front:
            t.f(x,f+1,-2,x,e-2,2,'white_terracotta')
            t.f(side*a,f,0,side*a,e-1,0,wood)
            t.s(side*a,f,0,SILL)
        else:
            # 山面开小门，宝座两侧可绕行到东西廊。
            t.f(x,f,-1,x,f+4,1,'air')
            for j in (-2,2):t.f(x,f,j,x,f+4,j,wood)
            t.f(x,f+5,-2,x,f+5,2,t.beam('stripped_spruce_log',1))
            t.f(x,e-3,-1,x,e-3,1,'white_terracotta')
        if front:
            u=v*side
            for x in range(-w,w+1):
                if x in cols:
                    t.f(x,f,u,x,e-1,u,wood)
                    continue
                t.s(x,e-3,u,'spruce_fence')
                if abs(x)<=1:continue
                if abs(x)<cols[len(cols)//2]:
                    t.f(x,f,u,x,f+1,u,'stripped_dark_oak_log')
                    t.f(x,f+2,u,x,e-4,u,'spruce_fence')
                    continue
                t.f(x,f,u,x,f+1,u,STONE)
                t.f(x,f+2,u,x,e-4,u,'spruce_fence' if abs(x) in (6,8,15,16) else 'white_stained_glass_pane')
            for x in ribs:
                t.f(x,f,d*side,x,e-1,d*side,wood)
                t.s(x,f,d*side,SILL)
                t.s(x,e-2,d*side,GREEN)
            for k in (d*side,u):
                t.f(-a,e-2,k,a,e-2,k,t.beam('dark_oak_log'))
                t.f(-a,e-1,k,a,e-1,k,GREEN)
        face='north' if side==1 else 'south'
        for j in range(f-69):
            t.f(-3,f-1-j,(d+1+j)*side,3,f-1-j,(d+1+j)*side,'stone_brick_stairs[facing=%s]'%face)
        if not front:
            t.f(-3,69,(d+1)*side,3,69,(d+1)*side,STONE)
    for x in ribs:
        t.f(x,e-1,-d,x,e-1,d,t.beam('dark_oak_log',1))
    for x in (-a,a):
        t.f(x,e-2,-d,x,e-2,d,t.beam('dark_oak_log',1))
    _roof(t,e,a*2+1,d*2+1,2,'juan_xie' if front else 'juan','gray','garden',ribs)
    if front:
        _tablet(b,1116,75,430,'芰荷香')
        # 资料152第89页。东山墙内壁，半瓶贴壁，深色足、蓝釉、粉荷和绿叶。
        b.fill(1123,71,423,1123,71,425,'dark_oak_slab[type=top]')
        b.fill(1123,72,423,1123,73,425,'lapis_block')
        b.set(1123,74,424,'lapis_block')
        b.set(1123,75,424,'polished_blackstone_slab')
        for n,p,wood in ((423,73,'cherry'),(425,72,'cherry'),(423,72,'warped'),(424,72,'warped')):
            b.set(1122,p,n,wood+'_trapdoor[facing=west,open=true]')
    else:
        _rice_screens(t,d,f,e,cols)
        _tablet(b,1116,78,399,'多稼如雲')
        # 五楹正宇北半明间安座，留左右绕行。座背、扶手、承座为造型概括。
        t.f(-3,f,-2,3,f,1,'dark_oak_planks')
        t.f(-2,f,2,2,f,2,'dark_oak_stairs[facing=north]')
        t.f(-2,f+1,-2,2,f+2,-2,'stripped_dark_oak_log')
        t.f(-1,f+3,-2,1,f+3,-2,'dark_oak_slab')
        t.f(-1,f+1,-1,1,f+1,0,'yellow_carpet')
        for i in (-2,2):
            t.f(i,f+1,-1,i,f+1,0,'dark_oak_fence')
            t.s(i,f+2,-2,'waxed_cut_copper')
        t.s(0,f+2,-2,'chiseled_red_sandstone')


def _rice_court(b):
    """样1203、1704的长方院。正殿山面接廊，前宇两边有穿行的抱厦。"""
    # 院中明路和廊外的小路不与田沟或水面相交。
    b.fill(1114,68,402,1118,68,416,'andesite')
    b.fill(1114,68,432,1118,68,436,'andesite')
    for x in (1113,1119):
        b.fill(x,68,402,x,68,416,SILL)
    for x in (1093,1139):
        sg=1 if x<1116 else -1
        end=x+sg*12
        _rice_walk(b,x,392,x,424)
        _rice_walk(b,x,424,end,424)
        b.fill(x,69,391,x+sg,69,393,SILL)
        b.fill(x+sg*2,69,391,x+sg*2,69,393,SILL)
        b.fill(x+sg*2,71,391,x+sg*2,73,393,'air')
        b.fill(x+sg*2,70,391,x+sg*2,70,393,'stone_brick_stairs[facing=%s]'%('east' if sg>0 else 'west'))
        # 外廊和侧院从此相连。单级踏步低于门楣。
        for z in (396,405,418):
            b.fill(x-2,70,z-1,x+2,73,z+1,'air')
            b.fill(x-2,69,z-1,x+2,69,z+1,SILL)
            b.fill(x-3*sg,69,z-1,x-3*sg,69,z+1,'stone_brick_stairs[facing=%s]'%('east' if sg>0 else 'west'))
            if z==396:continue  # 正殿台明已占内侧，此处只向边院出阶。
            b.fill(x+3*sg,69,z-1,x+3*sg,69,z+1,'stone_brick_stairs[facing=%s]'%('west' if sg>0 else 'east'))
        b.fill(x,70,423,end,73,425,'air')
        b.fill(x-1,70,420,x+1,73,424,'air')
        b.fill(x,70,391,x+sg,73,393,'air')
        b.fill(end-sg,70,423,end,73,425,'air')
    # 北屋前廊和正院西廊同高。合用转角柱、通两格廊心，东端借西山门枋挑承。
    b.fill(1091,70,392,1091,73,392,'air')
    b.fill(1090,74,393,1096,74,393,'stripped_spruce_log[axis=x]')
    b.fill(1095,74,390,1095,74,393,'stripped_spruce_log[axis=z]')
    b.fill(1097,68,404,1135,68,406,'andesite')
    b.fill(1087,68,394,1090,68,396,'andesite')
    b.fill(1143,68,417,1157,68,419,'andesite')
    b.fill(1154,68,414,1156,68,418,'andesite')


def _rice_walk(b,x,z,X,Z):
    """粉墙游廊，柱间留过院小门。横廊连前宇两侧，不跨入正面明间。"""
    trans=x!=X
    a,c=(1,0) if trans else (0,1)
    n=abs(X-x)+abs(Z-z)
    xx,zz=min(x,X),min(z,Z)
    for j in range(n+1):
        u=xx+j*a
        v=zz+j*c
        b.fill(u-2*c,69,v-2*a,u+2*c,69,v+2*a,SILL)
        for s in (-2,2):
            i,k=u+s*c,v+s*a
            if j%6==0 or j==n:
                b.fill(i,70,k,i,73,k,'stripped_spruce_log')
            elif (not trans and ((x<1116)==(s<0))) or trans and s==2:
                b.fill(i,70,k,i,73,k,'white_terracotta')
                b.set(i,70,k,STONE)
            b.set(i,74,k,'dark_oak_log[axis=%s]'%('x' if trans else 'z'))
            b.set(i,75,k,'deepslate_tile_slab')
        b.fill(u-c,75,v-a,u+c,75,v+a,'deepslate_tiles')
        b.set(u,76,v,'polished_deepslate_slab')


def _rice_sides(b):
    # 正宇东稍南的房与南向廊门。两个总图均不支持将这座房建到北水面。
    _hall(b,352.75,389.5,21,11,3,'study','juan',interior=False)
    b.fill(1144,70,404,1145,73,406,'air')
    b.fill(1143,69,404,1143,69,406,'stone_brick_stairs[facing=east]')
    b.fill(1144,69,404,1145,69,406,'spruce_planks')
    for z in (403,407):
        b.fill(1145,70,z,1145,74,z,'stripped_spruce_log')
    b.fill(1145,74,403,1145,74,407,'stripped_spruce_log[axis=z]')
    wall(b,1166,69,410,1170,410,height=4)
    wall(b,1170,69,410,1170,424,height=4)
    wall(b,1170,69,424,1159,424,height=4)
    b.fill(1154,68,395,1156,68,398,'andesite')
    # 原东挑台仅保留低栏，承接原排桩，以免动水线。
    _rail(b,1154,375,1174,375,69)
    for x in (1154,1174):_rail(b,x,376,x,384,69)
    b.fill(1163,68,386,1165,68,394,'andesite')
    b.fill(1154,68,393,1164,68,395,'andesite')
    _rice_west(b)


def _rice_ridges(b):
    # 南桥外旧畦地中，田塍加宽，接东侧田径。原一格水沟不动。
    for z in (496,524):
        b.fill(1004,68,z,1124,68,z,'coarse_dirt')
    for x in (1020,1052,1084,1116):
        b.fill(x-1,68,497,x+1,68,523,'packed_mud')
        b.fill(x,68,496,x,68,524,'coarse_dirt')
        b.fill(x-1,69,497,x+1,69,523,'air')
    # 近景分段转熟，不改作物品类、行距和需水范围。
    for j in range(15):
        if (3*j)%17==0:continue
        for i in (1,2,3,5,6,7):
            x=1004+j*8+i
            if b.get(x,68,506)!='farmland[moisture=7]':continue
            for z in range(497,524):
                k=(x//15+z//9)%4
                b.set(x,69,z,'wheat[age=%d]'%(7 if k>=2 else 5+k))

    # 南岸为荷塘、畦田相间的景象，塍线仅取诗序“鳞塍参差”的意象。
    # 横塍在原有纵埂间折行，过沟用半格踏板，脚下的原水及沟岸保持连通。
    for lo,hi,z in ((1021,1036,513),(1036,1051,509),(1053,1068,515),
                    (1068,1083,506),(1085,1100,504),(1100,1115,510)):
        for x in range(lo,hi+1):
            if b.get(x,68,z)=='water[level=0]':
                b.fill(x-1,69,z,x+1,69,z,'spruce_slab')
            elif (b.get(x,69,z) or '').startswith('wheat['):
                b.set(x,68,z,'packed_mud' if x%8 in (1,7) else 'coarse_dirt')
                b.set(x,69,z,'air')
            elif b.get(x,68,z)=='farmland[moisture=7]':
                b.set(x,68,z,'packed_mud')


def _rice_arch(b):
    """多稼如云画中白桥。桥址沿原南北通路，石券开口对着东西水面。"""
    # 保留旧台脚、中心高程及两边五格桥面。大样只取单券和实栏的轮廓。
    crown=(5,)*5+(4,)*4+(3,)*3+(2,)*3+(1,)*4+(0,)
    # 从拱顶向两端降券，拱腰以下夹砌。水面留至 Y65，石圈不另落柱。
    intrados=(72,72,72,72,72,71,71,70,68)
    for j in range(-19,20):
        d=abs(j)
        h,z=68+crown[d],456+j
        face='south' if j<0 else 'north'
        ramp=d<19 and crown[d]>crown[d+1]
        if d>=17:
            # 干岸短枕下由土层承托，不将砖脚埋至通高八层。
            b.fill(1113,66,z,1119,h-1,z,STONE)
        else:
            lo=intrados[d] if d<len(intrados) else 66
            b.fill(1113,lo,z,1119,h-1,z,'polished_diorite')
            if d<=9:
                b.fill(1113,lo,z,1119,lo,z,'quartz_block')
            if d in (4,6,7):
                outward='north' if j<0 else 'south'
                b.fill(1113,lo-1,z,1119,lo-1,z,
                       'smooth_quartz_stairs[half=top,facing=%s]'%outward)
        # 两面沿券收边，石灰色券脸与桥腹平砌层分开。
        for x in (1113,1119):
            if d>=9:b.fill(x,66,z,x,h-1,z,'smooth_stone')
            if d in (8,9):b.fill(x,66 if d==9 else 68,z,x,69 if d==9 else 70,z,WHITE)
            if 5<=d<8:b.fill(x,intrados[d],z,x,h-1,z,WHITE)
            if d>=10:b.set(x,66,z,'smooth_quartz')
            b.set(x,h,z,WHITE)
            # 绢本近侧十根望柱、九块栏心，最外一柱距桥脚尚有一小段斜收。
            # 上坡半阶仍靠原位。背面参照近侧，暖灰凹面略示画中的长条栏心。
            if d in (2,6,10,13,17):
                b.set(x,h+1,z,'quartz_pillar')
                b.set(x,h+2,z,'smooth_quartz_slab')
            elif ramp or d==19:
                b.set(x,h+1,z,'smooth_quartz_stairs[facing=%s]'%face)
            else:
                inner='east' if x==1113 else 'west'
                b.set(x,h+1,z,'smooth_sandstone_stairs[half=top,facing=%s]'%inner)
        b.fill(1114,h,z,1118,h,z,'smooth_quartz_stairs[facing=%s]'%face if ramp else WHITE)
        # 绢本二十四。两岸券脚有平直出线。石面下只在实砌段着床，
        # 内留土心，遇底即止。水口、两侧水带和栏柱不收窄。
        if 9<=d<=16:
            for j0 in range(-3,4):
                b.set(1116+j0,65,z,'stone' if abs(j0)==3 or d==9 else 'dirt')
            for x,face0 in ((1113,'east'),(1119,'west')):
                b.set(x,66,z,'quartz_stairs[half=top,facing='+face0+']')
                b.set(x,67,z,WHITE)
    b.water(1111,440,1121,472)


def _rice_bank(b):
    """桥西田沿与短埂。旧窄沟顺过亭基，交路处托含水板。"""
    # 清样可读亭西石地和北边岸线，畦分用现状的九格沟距，不当清代丈尺。
    # 南面另有分区的整片畦，至 Z496 横塍接止。
    for center,start in ((1053,470),(1062,477),(1071,480),(1080,481),(1089,481)):
        for z in range(start,493):
            for x in range(center-4,center+5):
                if x==center:
                    b.set(x,68,z,'water[level=0]')
                else:
                    b.set(x,68,z,'farmland[moisture=7]')
                    b.set(x,69,z,'wheat[age=%d]'%(5 if x<1078 else 7))
    def earth(x,z,mat):
        if b.get(x,68,z) in ('water[level=0]','spruce_slab[type=top,waterlogged=true]'):
            mat='spruce_slab[type=top,waterlogged=true]'
        b.set(x,68,z,mat)
        b.set(x,69,z,'air')
    # 北缘保留原临水干地，岸石间留低处可从亭北看水。
    for z in range(465,468):
        for x in range(1083 if z>465 else 1087,1094 if z>465 else 1090):
            earth(x,z,('andesite','tuff','stone')[(x//3+z)%3] if z<=466 else 'coarse_dirt')
    for x in range(1058,1061):
        for z in range(470,473):earth(x,z,'packed_mud')
    for x in range(1063,1094):
        for z in (470,471):earth(x,z,'coarse_dirt')
    for z in range(471,497):
        for x in (1075,1076,1077):earth(x,z,'coarse_dirt')
    for z in range(472,484):
        for x in (1092,1093):earth(x,z,'packed_mud')
    for z in (481,482,483):
        for x in range(1061,1094):earth(x,z,'coarse_dirt')
    # 畦头随短塍错开，沿沟不连成大片硬地。
    for z,x1,x2 in ((474,1050,1058),(487,1049,1065),(490,1066,1074),(488,1083,1093)):
        for x in range(x1,x2+1):earth(x,z,'packed_mud')
    for x,z,w,d in ((1076,482,6,6),(1057,481,4,4)):
        for u in range(x-w,x+w+1):
            for v in range(z-d,z+d+1):
                if x==1057 or abs(u-x)+abs(v-z)<w+d-1:earth(u,v,'packed_mud')
    # 绢本二十四与题咏同见荷丛。仅取近岸数簇叶，不堵渠心、券口。
    for a,c in ((1051,462),(1056,463),(1065,462),(1071,463),(1078,463),
                (1085,461),(1098,464),(1104,465),(1096,450),(1085,451)):
        for i,j in ((0,0),(1,0),(0,-1),(-1,1),(2,-1),(3,0)):
            if i==3 and a%2:continue
            b.set(a+i,66,c+j,'lily_pad')
    b.fill(1109,68,470,1110,68,476,'coarse_dirt')
    b.fill(1110,68,476,1116,68,476,'coarse_dirt')
    b.fill(1094,68,470,1109,68,471,'coarse_dirt')
    # 桥西短埂原止于亭东，顺畦边接 Z496 横塍。桥轴正对田沟，仍留渠。
    for z in range(484,496):
        earth(1093,z,'packed_mud' if z<493 else 'coarse_dirt')


def _rice_pavilion(b):
    """样043-1、043-3、1196桥西南方框比定。绢本四柱、浅台、攒尖，顶色不等于材质。"""
    _rice_bank(b)
    x,z=1076,482
    b.fill(x-5,69,z-5,x+5,69,z+5,'polished_diorite')
    b.fill(x-4,69,z-4,x+4,69,z+4,SILL)
    for s in (-1,1):
        b.fill(x-1,69,z+s*6,x+1,69,z+s*6,
               'diorite_stairs[facing=%s]'%('north' if s>0 else 'south'))
        b.fill(x+s*6,69,z-1,x+s*6,69,z+1,
               'diorite_stairs[facing=%s]'%('west' if s>0 else 'east'))
        for t in (-1,1):
            X,Z=x+s*4,z+t*4
            b.set(X,70,Z,'polished_diorite')
            b.fill(X,71,Z,X,75,Z,'stripped_oak_log')
            b.set(X-s,75,Z,'oak_stairs[half=top,facing=%s]'%('east' if s>0 else 'west'))
            b.set(X,75,Z-t,'oak_stairs[half=top,facing=%s]'%('south' if t>0 else 'north'))
            b.fill(X-s,76,Z,X+2*s,76,Z,'stripped_spruce_log[axis=x]')
            b.fill(X,76,Z-t,X,76,Z+2*t,'stripped_spruce_log[axis=z]')
        b.fill(x-4,76,z+4*s,x+4,76,z+4*s,'stripped_spruce_log[axis=x]')
        b.fill(x+4*s,76,z-4,x+4*s,76,z+4,'stripped_spruce_log[axis=z]')
    # 四面舒檐，檐口低而近平，四隅轻挑。转角和内侧露椽，不加题榜和栏墙。
    for i in range(-7,8):
        for j in range(-7,8):
            r=min(abs(i),abs(j))
            d=max(abs(i),abs(j))
            X,Z=x+i,z+j
            face=('west' if i>0 else 'east') if abs(i)>abs(j) else ('north' if j>0 else 'south')
            if d==7:
                b.set(X,77,Z,'bamboo_mosaic_slab' if r<6 else 'bamboo_planks')
                if r==7:b.set(X,78,Z,'oak_slab')
                continue
            top=(82,81,80,79,79,78,78)[d]
            if d>4 and r==d:top+=1
            beam='stripped_oak_log[axis=%s]'%('x' if abs(i)>abs(j) else 'z')
            b.set(X,top-1,Z,beam if (r==d or d<=3 and not r%2) else 'bamboo_planks')
            if d==r:
                b.set(X,top,Z,'oak_slab')
                if d>=5:b.set(X,77,Z,beam)
            elif d in (3,5,6):
                b.set(X,top,Z,'bamboo_mosaic_slab')
            else:
                b.set(X,top,Z,'bamboo_mosaic_stairs[facing=%s]'%face)
    for side in (-1,1):
        b.fill(x-4,77,z+side*4,x+4,77,z+side*4,'oak_log[axis=x]')
        b.fill(x+side*4,77,z-4,x+side*4,77,z+4,'oak_log[axis=z]')
        b.fill(x-3,78,z+side*3,x+3,78,z+side*3,'stripped_spruce_log[axis=x]')
        b.fill(x+side*3,78,z-3,x+side*3,78,z+3,'stripped_spruce_log[axis=z]')
    b.set(x,82,z,'stripped_dark_oak_log')
    b.set(x,83,z,'polished_blackstone_slab')
    # 画中亭西瘦石一高二低，石顶略高于亭刹。两株石之间留孔和凹隙。
    for v,(i,j) in enumerate(((1,3),(-3,4),(-4,4),(-4,4),(-4,3),(-3,4),(-1,4),(-1,4),(1,3))):
        b.fill(1057+i,69,477+v,1057+j,69,477+v,'tuff' if v%3 else 'mossy_cobblestone')
    for a,c,h,lean in ((1056,480,15,-1),(1059,480,8,1),(1060,484,5,1),(1054,479,4,-1)):
        for k in range(1,h):
            u=a+lean*(k*2//h)
            b.fill(u,69+k,c-1,u,69+k,c,'tuff')
            if k<=h-2:
                b.set(u-lean,69+k,c,'andesite')
                if k*3<h or k*4>h*3:b.set(u-lean,69+k,c-1,'stone')
            if k*5<h*2 or k*5>h*4:
                b.set(u,69+k,c+1,'mossy_cobblestone' if k<=2 else 'andesite')
        b.set(a+lean,69+h,c,'andesite_slab')


def _rice_terraces(b):
    """北路西畴。宽塍沿休耕畦错折，窄塍在行间分段。原沟水位及两边的植地不外扩。"""
    def bank(x,z,mat):
        if b.get(x,68,z)=='water[level=0]':
            # 跨一格沟放顶面与地齐的木板，沟水不截断。
            b.set(x,68,z,'spruce_slab[type=top,waterlogged=true]')
        else:
            b.set(x,68,z,mat)
            if (b.get(x,69,z) or '').startswith('wheat['):
                b.set(x,69,z,'air')
    for i in (4,12,21,29,38):
        x=336+i*8
        for z in range(188,301):
            bank(x,z,'coarse_dirt')
            bank(x-1,z,'packed_mud')
    # 区段首尾均落在旧纵塍上，同排的支塍在交接处转折。
    branches=(
        ((0,4,203),(4,12,198),(12,17,206),(17,21,201),(29,34,205),(34,42,199)),
        ((0,4,226),(4,12,233),(12,21,228),(21,29,235),(29,38,226),(38,42,231)),
        ((4,8,263),(8,12,255),(21,25,259),(25,29,252),(29,38,264)),
        ((0,12,283),(12,21,290),(21,29,284),(29,38,292),(38,42,287)))
    for row in branches:
        for i,j,z in row:
            for x in range(336+8*i+1,336+8*j):
                bank(x,z,'coarse_dirt' if (x-336)%8 else 'packed_mud')
    for z in (216,244,272):
        for x in range(336,673):
            bank(x,z,'coarse_dirt')


def _rice_screens(t,d,f,e,cols):
    """正宇五间。棂窗依绢本的色带和分格，两侧次间、梢间槛墙，明间留三格。"""
    wood='stripped_oak_log'
    a=cols[-1]
    for s in (-1,1):
        v=(d-2)*s
        end=d*s
        for p in (end,v):
            t.f(-a,e-2,p,a,e-2,p,'warped_planks' if p==end else t.beam('stripped_spruce_log'))
            t.f(-a,e-1,p,a,e-1,p,t.beam('stripped_dark_oak_log'))
        for i in cols:
            for p in (v,end):
                t.f(i,f+1,p,i,e-3,p,wood)
                t.s(i,f,p,SILL)
            # 梁头承在檐柱，雀替向两侧各出一格。
            t.s(i,e-2,end,'blue_terracotta')
            for m,face in ((-1,'east'),(1,'west')):
                if abs(i+m)<=a:
                    t.s(i+m,e-3,end,'oak_stairs[half=top,facing=%s]'%face)
        for i,j in zip(cols,cols[1:]):
            door=i<0<j
            for x in range(i+1,j):
                if door:
                    t.s(x,e-3,v,'oak_fence')
                    if abs(x)<=1:continue
                    t.f(x,f,v,x,f+1,v,'oak_planks')
                    t.f(x,f+2,v,x,e-4,v,'oak_fence' if abs(x)==2 else 'stripped_spruce_log')
                else:
                    mid=x==(i+j)//2
                    t.f(x,f,v,x,f+1,v,STONE)
                    t.s(x,f+2,v,t.beam('stripped_spruce_log'))
                    t.s(x,f+2,v+s,'spruce_slab[type=top]')
                    low=f+3
                    t.f(x,low,v,x,e-4,v,'stripped_oak_log' if mid else 'white_stained_glass_pane')
                    t.s(x,e-3,v,'stripped_spruce_log' if mid else 'oak_fence')
        t.f(-a,e-2,s*(d-1),a,e-2,s*(d-1),t.beam('stripped_spruce_log'))
    for i in cols:
        t.f(i,e-1,-d,i,e-1,d,t.beam('stripped_spruce_log',1))
        t.f(i,e-2,-d+1,i,e-2,d-1,t.beam('stripped_spruce_log',1))
    # 室内露明两道纵檩，避免将卷棚下平铺成整片吊顶。
    for v in (-2,2):t.f(-a,e-1,v,a,e-1,v,t.beam('dark_oak_log'))


def _rice_west(b):
    """样1704、1203西院。绢本二十四北屋较高，转角低廊接东向排屋。"""
    from timber import _Frame,_roof

    def room(x,z,face,cols,d,e):
        # 三个不同的山面。朝院一侧出檐有走道，靠水的北屋再留一面后廊。
        river=face=='s'
        side=face=='e'
        t=_Frame(b,x,z,face)
        r=cols[-1]
        back=2-d if river else -d
        front=d-3
        post='stripped_oak_log'
        tie=t.beam('stripped_spruce_log')
        beam=t.beam('stripped_spruce_log',1)
        t.f(-r,69,-d,r,69,d,'smooth_stone')
        t.f(-r+1,69,back+1,r-1,69,front-1,'spruce_planks')
        for u in (-r,r):
            t.f(u,70,back,u,71,front,STONE)
            t.f(u,72,back,u,e-2,front,'white_terracotta')
            t.f(u,70,0,u,e-2,0,post)
            t.f(u,e-2,-d,u,e-2,d,beam)
            if face=='n' and u==r:
                # 南屋西山门接低廊，朝北的檐下也可横穿。
                t.f(u,70,-1,u,73,1,'air')
                for v in (-2,2):t.f(u,70,v,u,73,v,post)
            if side and u==r:
                t.f(u,70,-2,u,73,0,'air')
                for v in (-3,1):t.f(u,70,v,u,73,v,post)
        for v in sorted({-d,back,front,d}):
            for u in cols:
                t.s(u,70,v,SILL)
                t.f(u,71,v,u,e-3,v,post)
            t.f(-r,e-2,v,r,e-2,v,'warped_planks' if v==d and river else tie)
            t.f(-r,e-1,v,r,e-1,v,t.beam('dark_oak_log'))
        for u in cols:
            t.f(u,e-1,-d,u,e-1,d,beam)
            t.f(u,e-2,-d+1,u,e-2,d-1,beam)
            for du in (-1,1):
                if abs(u+du)<r:
                    t.s(u+du,e-3,d,t.stairs('oak',1 if du>0 else 3,True))
        for u in range(1-r,r):
            if u in cols:continue
            if not river:
                t.f(u,70,back,u,71,back,STONE)
                t.f(u,72,back,u,e-3,back,'white_terracotta')
            for v in ((front,back) if river else (front,)):
                # 西厢北梢间图见敞口，另外两间以一明一暗表现。北屋明间木扇半启。
                if side and u>3:continue
                jamb=3 if river else 2
                if abs(u)<=jamb:
                    if abs(u)==jamb:
                        t.f(u,70,v,u,71,v,'oak_planks')
                        t.f(u,72,v,u,e-4,v,'oak_fence')
                    t.s(u,e-3,v,'spruce_fence')
                    continue
                t.s(u,70,v,STONE)
                if v==front:t.s(u,71,v,tie)
                mid=abs(u)==(r+3)//2
                t.f(u,72 if v==front else 71,v,u,e-4,v,post if mid else 'white_stained_glass_pane')
                t.s(u,e-3,v,'oak_fence' if not mid else post)
        if river:
            # 绢本二十四，槛窗腰枨与明间四扇下绦环板分高低。门扇取双双内折的时刻。
            for sg in (-1,1):
                u=sg*3
                for v in (front-1,front):
                    t.s(u,70,v,'stripped_oak_log')
                    t.s(u,71,v,tie if v==front else beam)
                    t.f(u,72,v,u,73,v,'oak_fence')
                    t.s(u,74,v,beam)
                # 绢本灰槛墙约及装修净高的三分之一。横档在上、下两层窗心之间。
                t.f(sg*5,71,front,sg*8,71,front,STONE)
                for a in (5,7,8):
                    t.s(sg*a,73,front,'oak_trapdoor[half=top,facing=south]')
                # 朝溪一面不见于绢本。随原有低槛，外侧两格下扇推作上支，廊外木栏不撤。
                for a in (7,8):
                    t.f(sg*a,71,back,sg*a,72,back,'air')
                    t.s(sg*a,73,back,tie)
                    t.s(sg*a,73,back-1,'oak_trapdoor[half=top,facing=north]')
            # 近门深蓝短幅和檐下收起的长帘分两层。东梢低廊入檐处收头。
            t.f(-1,74,front,1,74,front,'blue_terracotta')
            for u in range(-9,5):
                if u in cols:t.s(u,76,d+1,'stripped_oak_log')
                t.s(u,75,d+1,'dark_prismarine_slab[type=top]' if u in (-7,-2,2)
                    else 'prismarine_brick_slab[type=top]')
        for v in (-1,1):t.f(-r,e-1,v,r,e-1,v,tie)
        _roof(t,e,2*r+1,2*d+1,2 if river else 1,'juan','gray','study',cols)
        step=3 if river else 2
        t.f(-step,69,d+1,step,69,d+1,t.stairs('stone_brick',2))

    # 北沿保留原台、排桩和临水压边。原五格不再通作一顶，西面接较低的廊檐。
    b.fill(1072,69,372,1104,69,384,'smooth_stone')
    b.fill(1085,69,371,1091,69,371,'polished_andesite_stairs[half=top,facing=south]')
    b.fill(1072,70,372,1104,70,372,'spruce_fence')
    for x in (1072,1104):b.fill(x,70,373,x,70,384,'spruce_fence')
    room(1086,387,'s',(-9,-4,4,9),6,78)
    room(1057,404,'e',(-8,-3,3,8),5,76)
    room(1077,418,'n',(-9,-3,3,9),4,76)

    # 折廊背院一边粉壁灰脚，朝院一侧开敞。窄处廊下仍留两格并行。
    def walk(x,z,X,Z,outside):
        east=x!=X
        for j in range(X-x+Z-z+1):
            u=x+j*east
            v=z+j*(not east)
            for i in range(-2,3):
                h=u+i*(not east)
                k=v+i*east
                b.set(h,69,k,SILL)
                if i==outside:
                    b.set(h,70,k,STONE)
                    b.fill(h,71,k,h,73,k,'white_terracotta')
                if abs(i)==2:
                    b.set(h,74,k,'stripped_spruce_log[axis='+('x' if east else 'z')+']')
                    b.set(h,75,k,'deepslate_tile_slab')
                else:
                    b.set(h,75,k,'deepslate_tiles')
                    if not i:b.set(h,76,k,'polished_deepslate_slab')
    walk(1059,391,1076,391,-2)
    walk(1061,392,1061,395,-2)
    walk(1059,418,1067,418,2)
    walk(1061,413,1061,417,-2)
    # 低廊随院角转南。北河原台宽于短屋，补东、西二段压边。
    b.fill(1059,70,390,1059,73,391,'white_terracotta')
    b.fill(1059,70,390,1059,70,391,STONE)
    b.fill(1059,74,390,1059,74,391,'stripped_spruce_log[axis=z]')
    b.fill(1073,70,384,1076,70,384,'spruce_fence')
    b.fill(1096,70,384,1103,70,384,'spruce_fence')
    for x,z in ((1059,389),(1059,393),(1059,395),(1063,393),(1063,389),
                (1068,389),(1068,393),(1073,389),(1073,393),
                (1059,413),(1063,413),(1063,416),
                (1059,420),(1067,420),(1067,416)):
        b.set(x,70,z,SILL)
        b.fill(x,71,z,x,74,z,'stripped_oak_log')
    b.fill(1062,74,395,1062,74,396,'stripped_spruce_log[axis=z]')
    b.fill(1076,69,390,1076,69,392,SILL)
    b.fill(1074,74,389,1074,74,393,'stripped_spruce_log[axis=z]')
    b.fill(1063,74,389,1063,74,393,'stripped_spruce_log[axis=z]')
    # 绢本西厢廊下浅石压顶，台身暖灰杂砌。只换见明的一皮，不另垫高。
    for x in range(1053,1062):
        b.set(x,69,412,'tuff' if x%3 else 'andesite')
    for x in range(1064,1068):
        b.set(x,69,420,'andesite' if x%2 else 'tuff')
    # 西院横路与正院隔廊相通，南屋东北角另设短阶。
    b.fill(1087,68,386,1089,68,393,'andesite')
    b.fill(1085,68,394,1089,68,399,'andesite')
    b.fill(1085,68,400,1086,68,403,'andesite')
    b.fill(1060,68,394,1087,68,396,'gravel')
    b.fill(1064,69,394,1064,69,395,'stone_brick_stairs[facing=west]')
    b.fill(1064,68,403,1081,68,405,'gravel')
    b.fill(1080,68,405,1087,68,407,'gravel')
    b.fill(1076,68,405,1078,68,412,'andesite')
    b.fill(1087,69,415,1087,69,417,'stone_brick_stairs[facing=west]')
    b.fill(1088,68,415,1089,68,419,'gravel')
    b.fill(1087,68,415,1087,68,417,'andesite')
    b.fill(1087,68,404,1089,68,414,'andesite')

    # 绢本二十四与诗集版画中西厢山面隐入树坡。肩线止于西厢外，
    # 仅在原陆地上起伏，东边缓落，南岸不添石堤，也不外挪水口。
    tops={}
    for x in range(1029,1069):
        for z in range(410,436):
            h=round(max(0,5.4-5*hypot((x-1042)/12,(z-421)/11),
                         4.2-4*hypot((x-1053)/14,(z-427)/7.5),
                         2.5-3*hypot((x-1061)/9,(z-429)/6)))
            if not h or (x>=1052 and z<=414) or (x>=1058 and z<=421):continue
            if h>1:b.fill(x,69,z,x,67+h,z,'dirt')
            b.set(x,68+h,z,'grass_block')
            tops[x,z]=69+h
    _tree(b,324.25,394.25,'oak',tops[1041,425])
    _tree(b,326.75,395.25,'willow',tops[1051,429])


def _north_paddies124(b):
    # 样1203北岸横房与东短房。长畦和南田东沟 G1288 沿用原状。
    def house(x,z,w,d,bays,face):
        hall(b,x,69,z,w,d,bays,1,'gable','gray','service',face,1,6,2,False)

    house(1366,204,21,7,5,'s')
    house(1383,211,11,7,2,'w')
    # 短房两格，居中立柱，门偏在南一间，保留柱头与原台明。
    for x in (1380,1386):
        b.fill(x,70,211,x,74,211,'stripped_spruce_log')
        b.fill(x,70,208,x,70,210,STONE)
        b.fill(x,71,208,x,71,210,'white_stained_glass_pane')
        b.fill(x,72,208,x,72,210,'spruce_planks')
        b.fill(x,70,212,x,72,212,'spruce_planks')
        b.fill(x,70,213,x,72,214,'air')
    for x,face in ((1378,'east'),(1388,'west')):
        b.fill(x,69,210,x,69,212,'air')
        b.fill(x,69,213,x,69,214,'stone_brick_stairs[facing='+face+']')
    b.fill(1365,68,210,1373,68,211,'coarse_dirt')
    b.fill(1371,68,212,1373,68,217,'coarse_dirt')
    b.fill(1374,68,213,1377,68,214,'coarse_dirt')

    # 横河的南北短渡。板下两排木架，河床不筑长堤。
    for x in range(1281,1288):
        for z,dz,face in ((349,1,'south'),(386,-1,'north')):
            for j in range(3):
                if j:
                    b.fill(x,69,z+dz*j,x,68+j,z+dz*j,'stone_bricks')
                b.set(x,69+j,z+dz*j,'stone_brick_stairs[facing='+face+']')
        b.fill(x,71,352,x,71,383,'spruce_planks')
        if x in (1282,1284,1286):
            b.fill(x,70,352,x,70,383,'stripped_spruce_log[axis=z]')
        if x in (1281,1287):
            for z in range(352,384):
                b.set(x,72,z,'stripped_dark_oak_log' if z in (352,361,375,383) else 'spruce_fence')
            for z in (352,383):
                b.set(x,73,z,'spruce_slab')
    for z in (361,375):
        for x in (1282,1286):
            b.fill(x,63,z,x,69,z,'stripped_spruce_log')
        b.fill(1281,70,z,1287,70,z,'stripped_spruce_log[axis=x]')
    b.fill(1283,68,295,1285,68,348,'coarse_dirt')
    b.fill(1273,68,294,1285,68,296,'coarse_dirt')

    # 两处独立小方框。东侧按晚图在小田西南、河之北，只各示一座。
    pavilion(b,1412,69,380,9,4,1,'gray',1,6)
    b.fill(1411,68,387,1413,68,391,'coarse_dirt')
    pavilion(b,1640,69,324,7,4,1,'gray',1,5)
    b.fill(1639,68,310,1641,68,318,'coarse_dirt')

    # 北墙以南、东侧小田以北，两院并置。西南折墙，东院南北对屋。
    for run in (((1694,215),(1694,196),(1738,196),(1738,233),(1715,233),
                 (1715,230),(1708,230)),((1704,230),(1698,230),(1694,215)),
                ((1715,196),(1715,212)),((1715,216),(1715,230))):
        for (x,z),(X,Z) in zip(run,run[1:]):
            wall(b,x,69,z,X,Z,4)
    for x,z,dx,dz in ((1706,230,1,0),(1715,214,0,1)):
        for a in (-2,2):
            b.fill(x+a*dx,69,z+a*dz,x+a*dx,72,z+a*dz,'stripped_spruce_log')
        for j in range(-2,3):
            X,Z=x+j*dx,z+j*dz
            b.set(X,72,Z,'dark_oak_planks')
            b.set(X,73,Z,'deepslate_tiles')
            for a in (-1,1):
                b.set(X+a*dz,73,Z+a*dx,'deepslate_tile_slab')
    house(1727,203,15,7,3,'s')
    house(1727,226,15,7,3,'n')
    # 贴墙的两座只向院内开门，山坳横房北背也留槛窗，避免后阶挤在墙根。
    for x,z,sgn,w in ((1727,200,-1,2),(1727,229,1,2),(1366,201,-1,1)):
        b.fill(x-w,70,z,x+w,70,z,STONE)
        b.fill(x-w,71,z,x+w,71,z,'white_stained_glass_pane')
        b.fill(x-w,72,z,x+w,72,z,'spruce_planks')
        b.fill(x-w,69,z+sgn*2,x+w,69,z+sgn*2,'air')
    b.fill(1705,68,213,1707,68,264,'coarse_dirt')
    b.fill(1706,68,213,1728,68,215,'coarse_dirt')
    b.fill(1726,68,209,1728,68,220,'coarse_dirt')

    # 卷首图东侧第二块独立田，留山脚与河岸。支沟各自收头，不凿通横河。
    for i,(a,c) in enumerate(((276,302),(274,306),(267,308),(269,310),
                              (262,308),(257,314),(249,313),(245,312),
                              (248,314),(259,317),(265,314),(265,311))):
        for j in range(8):
            x=1618+i*8+j
            for z in range(a,c+1):
                b.set(x,67,z,'dirt')
                if z in (a,c,286,287) or j==0 or (i==11 and j==7):
                    b.set(x,68,z,'coarse_dirt')
                elif j==4:
                    b.set(x,68,z,'water')
                else:
                    b.set(x,68,z,'farmland[moisture=7]')
                    b.set(x,69,z,'wheat[age='+str(4+(i+(z>287))%4)+']')


def _paddy_yards136(b):
    # 书00005462北田双院。西院南部内侧两条分格短框，非东院对屋的重影。
    # 依折墙净距稍收进，横一界作两间，取南间出入。中缝不隔死。
    post='stripped_spruce_log'
    for cx,d,side in ((1700,1,'west'),(1711,-1,'east')):
        front,back=cx+2*d,cx-2*d
        b.fill(cx-2,69,218,cx+2,69,226,SILL)
        b.fill(cx-1,69,219,cx+1,69,225,'spruce_planks')
        b.fill(back,70,218,back,73,226,WHITE)
        for z in (218,222,226):
            if z!=222:
                b.fill(cx-1,70,z,cx+1,73,z,WHITE)
                b.fill(cx-1,74,z,cx+1,74,z,WHITE)
                b.fill(cx-1,75,z,cx+1,75,z,WHITE)
            b.fill(cx-2,73,z,cx+2,73,z,'stripped_spruce_log[axis=x]')
            for x in (front,back):
                b.fill(x,70,z,x,73,z,post)
        for x in (front,back):
            b.fill(x,74,218,x,74,226,'stripped_spruce_log[axis=z]')
        b.fill(front,70,219,front,70,221,OAK)
        b.fill(front,71,219,front,72,221,'white_stained_glass_pane')
        b.fill(front,73,219,front,73,225,OAK)
        b.fill(front+d,69,223,front+d,69,225,'stone_brick_stairs[facing='+side+']')
        if d>0:
            b.fill(front+2,68,223,front+2,68,225,'coarse_dirt')
        # 前檐出一格，背面紧靠折墙、夹道，收住不侵过道。
        b.fill(front+d,74,217,front+d,74,227,'deepslate_tile_slab[type=top]')
        for z in (218,222,226):
            b.set(front+d,74,z,'stripped_spruce_log[axis=x]')
        b.fill(cx,74,222,cx,75,222,post)
        for j,up in ((-1,'east'),(1,'west')):
            for dist in (1,2):
                x=cx+j*dist
                b.fill(x,77-dist,217,x,77-dist,227,'deepslate_tile_stairs[facing='+up+']')
        b.fill(cx,76,217,cx,76,227,'deepslate_tiles')
        b.fill(cx,77,217,cx,77,227,'deepslate_tile_slab')
    # 院南外凸短框合在原过门处，中央门楣和脚线原留。两肩檐沿墙略向前出。
    for a,c in ((1701,1704),(1708,1711)):
        for x in (a,c):
            b.set(x,69,233,SILL)
            b.fill(x,70,233,x,72,233,post)
            b.fill(x,72,231,x,72,232,'stripped_spruce_log[axis=z]')
        b.fill(a,72,233,c,72,233,'stripped_spruce_log[axis=x]')
        b.fill(a+1,73,231,c-1,73,231,'deepslate_tiles')
        b.fill(a,73,232,c,73,232,'deepslate_tiles')
        b.fill(a,73,233,c,73,233,'deepslate_tile_stairs[facing=north]')
        b.fill(a,73,234,c,73,234,'deepslate_tile_slab')
    # 两屋仍分居南北岸，短踏就现有草坡逐级收住；不改河床、畦沟和南堤。
    # 平面生成会托高空地。逐行保留 studyI 原草坡实高；只钉干脚，均不入河。
    b.land(1410,370,1414,370,66)
    b.land(1410,371,1414,371,67)
    b.land(1638,333,1642,333,67)
    b.land(1638,334,1642,337,66)
    b.fill(1411,68,373,1413,68,373,'andesite')
    b.fill(1639,68,331,1641,68,331,'andesite')
    b.fill(1639,67,333,1641,67,333,'andesite')
    b.fill(1411,68,372,1413,68,372,'stone_brick_stairs[facing=south]')
    b.fill(1412,68,392,1414,68,392,'coarse_dirt')
    b.fill(1414,68,391,1414,68,395,'coarse_dirt')
    b.fill(1415,68,392,1415,68,395,'coarse_dirt')
    b.fill(1639,68,332,1641,68,332,'stone_brick_stairs[facing=north]')
    b.fill(1639,67,334,1641,67,334,'stone_brick_stairs[facing=north]')
    b.fill(1639,68,309,1641,68,309,'coarse_dirt')
    b.fill(1282,68,387,1283,68,388,'coarse_dirt')


def _field_knoll154(b):
    """东小畦西北短土冈。两图均与临湾三角冈分开，避长田、双院和过田的低口。"""
    # 样1196、1203及书00005462定相对轮廓。随实格两田间的斜向余地收脚。
    # 主肩偏西，东梢略低。只取土坡，不把褐色一律解成叠石。
    skin={}
    for x in range(1618,1677):
        for z in range(229,266):
            a=x-1644
            v=z-248+a*.39
            h=max(1.42-hypot((a+21)*.13,(v-4.3)*.22),
                  3.45-hypot((a+16)*.31,(v+1.3)*.54),
                  4.7-hypot((a+7)*.30,(v-1)*.53),
                  3.6-hypot((a-4)*.27,(v+.8)*.49),
                  4.0-hypot((a-12)*.26,(v-1.1)*.53),
                  2.2-hypot((a-22)*.29,(v+.1)*.49))
            dz=round(h+.14*sin(.62*x+.32*z)+.12*cos(.51*z))
            if dz>0:
                skin[x,z]=68+dz
    # 三处原林木落脚。土面抬高处随坡起干，原位置不另添房。
    for x,z in ((1618,262),(1626,262),(1638,254)):
        skin.setdefault((x,z),69)
    for (x,z),y in skin.items():
        b.fill(x,68,z,x,y-1,z,'dirt')
        b.set(x,y,z,'moss_block' if (x+z*7)%17<3 else 'grass_block')
    for x,z in ((1618,262),(1626,262),(1638,254),(1653,243),(1663,239)):
        _tree(b,x/4+64,z/4+288,'oak',skin[x,z]+1)
    for (x,z),y in skin.items():
        if (x*13+z*29)%19<2 and not b.get(x,y+1,z):
            b.set(x,y+1,z,'fern' if x%3 else 'grass')


def _bay_bunds148(b):
    _field_knoll154(b)
    # 样1196、1203的东小田外缘有一周边线。沿原有分畦错位补齐缺边，
    # 不加一圈高墙。只取原来压在转角上的一列作物，不动沟水和双横埂。
    for x,start,stop in ((1641,268,269),(1681,246,248),(1689,249,259),
                         (1697,260,265),(1649,308,309),(1665,313,313),
                         (1673,312,312),(1697,314,316),(1705,311,313)):
        for z in range(start,stop+1):
            b.set(x,68,z,'coarse_dirt')
            b.set(x,69,z,'air')

    # 原方屋一南一北。压脚不出旧台，东屋南级接岸踏，西屋绕山脚接旧路边。
    for x,front,rear in ((1412,374,386),(1640,319,329)):
        for z in (front,rear):
            b.fill(x-1,68,z,x+1,68,z,'stone_bricks')
    b.fill(1639,68,330,1641,68,330,'smooth_stone')
    b.fill(1414,68,396,1415,68,396,'coarse_dirt')
    b.fill(1414,68,397,1415,68,397,'andesite')

def _zibi_garden153(b):
    """山房东麓学圃。以果木、菜畦区别西端弄田与东面的稻作。畦数、分株和小塍取意。"""
    # 只在旧畦内换作，留出稻畦与休耕空隙，菜种用原版植株示意。
    crops=('carrots[age=6]','beetroots[age=3]','carrots[age=7]',
           'carrots[age=5]','beetroots[age=2]')
    for j,(west,mixed,east) in enumerate(((0,3,5),(1,3,7),(0,2,6),(0,3,4))):
        for i in range(west,east):
            for dx in (1,5):
                a=336+8*i+dx
                if i<mixed and dx==1:
                    continue
                for z in range(189+28*j,216+28*j):
                    group=(i*3+j*2+(dx==5)+(z-189-28*j)//10)%5
                    for x in range(a,a+3):
                        if (b.get(x,69,z) or '').startswith('wheat['):
                            b.set(x,69,z,crops[group])

    # 旧横埂在 x368 向西收头。新小埂错开，跨沟处沿用上半木板，下半保水。
    for left,z in ((336,259),(352,254)):
        for x in range(left+1,left+16):
            floor=b.get(x,68,z)
            if floor=='water[level=0]':
                b.set(x,68,z,'spruce_slab[type=top,waterlogged=true]')
            elif floor=='farmland[moisture=7]':
                b.set(x,68,z,'coarse_dirt')
                b.set(x,69,z,'air')

    # 树穴退至两沟间的干土，主枝转折以上留出挑担净空。近山密、向东散。
    for col,(x,row) in enumerate(((342,(195,210,222,236,250,266,278,293)),
                                  (354,(199,212,230,248,261,276,288)),
                                  (370,(208,221,238,256,291)),(386,(230,249)))):
        for i,z in enumerate(row):
            for dx,dz in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
                b.set(x+dx,68,z+dz,'coarse_dirt' if dx or dz else 'rooted_dirt')
                if b.get(x+dx,69,z+dz):
                    b.set(x+dx,69,z+dz,'air')
            h=72+(2*i+col)%3
            sx=1 if (i+col)%2 else -1
            sz=1 if i%3 else -1
            b.fill(x,69,z,x,h,z,'oak_log')
            leaf='azalea_leaves' if (i+col)%3==1 else 'oak_leaves'
            crown=leaf+'[persistent=true,distance=1]'
            for dx,dz,y in ((sx,0,h),(-sx,0,h+1),(0,sz,h+1),(0,-sz,h)):
                axis='x' if dx else 'z'
                b.set(x,y,z,'oak_wood')
                b.set(x+dx,y,z+dz,'oak_log[axis='+axis+']')
                b.set(x+2*dx,y,z+2*dz,'oak_wood')
                if dx==sx and (i+col)%3:
                    b.set(x+2*dx,y,z+2*dz,'oak_log[axis=x]')
                    b.set(x+3*dx,y,z,'oak_wood')
                    b.set(x+3*dx,y+1,z,'oak_log')
                else:
                    b.set(x+2*dx,y+1,z+2*dz,'oak_log')
                for u in range(-1,2):
                    for v in range(-1,2):
                        for k in range(3):
                            if u*u+v*v+k>3 or (k==0 and u*v):
                                continue
                            xx,zz=x+2*dx+u,z+2*dz+v
                            if not b.get(xx,y+k,zz):
                                b.set(xx,y+k,zz,crown)
            b.set(x,h+2,z,crown)
            b.set(x,h+3,z,crown)
            if (i+col)%3:
                b.set(x+4*sx,h+1,z,crown)
                b.set(x+4*sx,h+2,z,crown)
                b.set(x+3*sx,h+2,z+sz,crown)
                b.set(x-sx,h+3,z,crown)


def _harvest(b):
    _north_paddies124(b)
    _paddy_yards136(b)
    _bay_bunds148(b)
    # 初始田区、水下排桩和南桥的位置不变。
    _farm(b,148,335,42,4)
    _rice_terraces(b)
    _zibi_garden153(b)
    _farm(b,265,338,24,4)
    _farm(b,315,412,15,1)
    _rice_ridges(b)
    _land(b,328,385,358,397)
    _pier(b,336,382.5,16,6)
    _pier(b,355,383,10,5)
    _walk(b,(333,387),(354,387))
    _rice_sides(b)
    _rice_court(b)
    _rice_hall(b,False)
    _rice_hall(b,True)
    _tree(b,335,389,'willow')
    _tree(b,351,394,'flower')
    _rice_arch(b)
    _rice_pavilion(b)
    _mark(b,'多稼如云',343,390)
    for i in range(11):
        _tree(b,355+i*4,400-(i%2)*.25,'willow')
    _tree(b,380,413,'willow')
    _tree(b,383,420,'willow')


def field_mouth172(A, low, book=None, ox=0, oz=0):
    """多稼如云南田东沟。样1196、1203与书00005462的南端横带。
    田块合成后局部落格，以免自动退畦吃掉小沟。木面、支承、缓坡和浅滩为推拟。
    """
    from blockstates import NAME, sid
    edits = {}
    # 岸上微冈向南渐宽，收在横塍内侧。保留 X1215、1224 两条畦沟。
    for x, start, end, high in (
            (1217,563,568,1), (1218,561,570,1), (1219,557,571,2),
            (1220,549,573,2), (1221,544,574,3), (1222,539,574,2),
            (1223,536,572,1)):
        for z in range(start,end+1):
            h = min(high, 1 + (z-start)//5, 1 + (end-z)//4)
            if z < 557:
                h = min(1,h)
            if h == 3 and not 562 <= z <= 566:
                h = 2
            for y in range(68,68+h):
                edits[x,y,z] = 'dirt'
            edits[x,68+h,z] = 'grass_block'
            if (x*17+z*9+z//3)%13 in (0,1):
                edits[x,69+h,z] = 'fern' if x < 1221 else 'grass'

    # 田沟转入较宽河面之前的最后一对岸头。南田原横塍经西岸折入，
    # 东岸落在旧田路以西，外河的南北桥、石坊不动。
    for x,z in ((1125,524),(1126,524),(1127,524),(1127,523),(1127,522),
                (1127,521),(1225,585),(1226,585),(1226,584),(1226,583),
                (1226,582),(1226,581),(1226,580),(1225,581),(1225,582)):
        edits[x,68,z] = 'coarse_dirt'
    for x in range(1265,1274):
        edits[x,68,581] = 'packed_mud' if x < 1268 else 'coarse_dirt'
    for a,d,f in ((1227,1,'east'),(1264,-1,'west')):
        for k in range(-2,3):
            z = 580+k
            edits[a,68,z] = 'andesite'
            for j in (1,2):
                x = a+d*j
                for y in range(65 if j==2 else 67,69):
                    edits[x,y,z] = 'andesite' if y == 68 else 'stone'
                if j==2:
                    edits[x,69,z] = 'stripped_spruce_log[axis=z]'
                if abs(k)<2:
                    edits[x,68+j,z] = 'spruce_stairs[facing='+f+']'
                else:
                    edits[x,68+j,z] = 'stripped_spruce_log[axis=z]'
                    edits[x,69+j,z] = 'stripped_oak_log'
            if abs(k)==2:
                edits[a+2*d,72,z] = 'oak_slab'
        # 每端挑托三格，水面至最低挑托下净两格，渠心留三格。
        for j in (3,4,5):
            for k in (-2,0,2):
                edits[a+j*d,68,580+k] = 'dark_oak_log[axis=x]'
    for x in range(1230,1262):
        tie = x in (1233,1239,1245,1252,1258)
        for k in range(-2,3):
            z = 580+k
            if tie or k%2 == 0:
                edits[x,69,z] = 'stripped_spruce_log[axis=z]' if tie else 'dark_oak_log[axis=x]'
            edits[x,70,z] = 'spruce_planks'
            if abs(k)==2:
                edits[x,71,z] = 'stripped_oak_log' if tie else 'spruce_fence[east=true,west=true]'
                if tie:
                    edits[x,72,z] = 'oak_slab'

    # 退后上层直坎，留住两岸实土与 Y65 水线。石座两肩不掏空。
    for x,z,height,cap in (
            (1228,572,67,'moss_block'), (1228,573,67,'grass_block'),
            (1229,574,66,'mud'), (1228,574,67,'moss_block'),
            (1229,575,66,'gravel'), (1228,575,67,'grass_block'),
            (1229,576,67,'tuff'), (1229,577,67,'andesite'),
            (1228,583,67,'andesite'), (1228,584,67,'moss_block'),
            (1228,585,66,'gravel'), (1227,585,67,'grass_block'),
            (1228,586,67,'grass_block'),
            (1262,573,67,'grass_block'), (1262,574,66,'mud'),
            (1263,574,67,'grass_block'), (1262,575,66,'gravel'),
            (1263,575,67,'moss_block'), (1262,576,67,'moss_block'),
            (1262,577,67,'tuff'), (1262,583,67,'andesite'),
            (1262,584,66,'gravel'), (1263,584,67,'moss_block'),
            (1263,585,66,'mud'), (1264,585,67,'grass_block'),
            (1263,586,66,'gravel'), (1264,586,67,'tuff')):
        edits[x,65,z] = 'clay' if cap in ('mud','grass_block','moss_block') else 'tuff'
        edits[x,height,z] = cap
        for y in range(height+1,69):
            edits[x,y,z] = 'air'

    # 弯脚内侧薄淤，肩外露砾。沿原浅水底添沉水草，不加水面障碍。
    for x,z0,z1,bed in ((1230,573,576,'clay'),(1231,574,576,'clay'),
                          (1232,575,575,'sand'),(1230,578,582,'gravel'),
                          (1231,579,580,'gravel'),(1261,579,583,'gravel'),
                          (1260,580,581,'gravel'),(1261,584,586,'clay'),
                          (1260,585,587,'clay'),(1259,585,585,'sand')):
        for z in range(z0,z1+1):
            edits[x,63,z] = bed
    for x,z in ((1230,574),(1230,575),(1231,574),(1232,575),
                (1261,584),(1260,585),(1259,585),(1260,586)):
        edits[x,64,z] = 'seagrass'

    changes = []
    for (x,y,z),material in edits.items():
        j = int(A[z-oz,y-low,x-ox])
        i = int(sid(material))
        if i == j:
            continue
        prev = NAME[j]
        if material == 'seagrass':
            assert prev == 'water' and NAME[int(A[z-oz,y-low+1,x-ox])] == 'water', (x,y,z,prev)
        elif y == 63:
            assert prev in ('dirt','sand','clay','gravel','stone'), (x,y,z,prev)
        elif prev not in ('air','dirt','grass_block','farmland','wheat','gravel',
                          'tuff','moss_block','andesite','coarse_dirt'):
            raise ValueError(('田东沟南口原格待核',x,y,z,prev,material))
        changes.append([x,y,z,j,i])
    for x,y,z,j,i in changes:
        A[z-oz,y-low,x-ox] = i
    if book is not None:
        book.extend(changes)
    return len(changes)


def _rice_crossing(b):
    """样043-1、043-3、1196、1203所见田东水道北端横通处。桥或涵不明，取木面轻跨。"""
    # 河上只架横枕、纵梁和板，脚下不填渠。两头收在岸上，净面三格。
    z=479
    for start,s in ((1225,1),(1263,-1)):
        face='east' if s>0 else 'west'
        for j in range(4):
            a=start+s*j
            b.fill(a,68,z-2,a,68+j,z+2,'andesite' if not j else STONE)
            if j:
                b.fill(a,68+j,z-1,a,68+j,z+1,'spruce_stairs[facing='+face+']')
                for k in (-2,2):
                    b.set(a,68+j,z+k,'stripped_spruce_log[axis=z]')
                    b.set(a,69+j,z+k,'spruce_fence')
                if j==1:
                    for k in (-2,2):b.set(a,69+j,z+k,'stripped_oak_log')
            else:
                b.fill(a,69,z-2,a,69,z+2,'air')
        # 压在石台上的短挑木承托纵梁。板底 Y70，下方原水面至 Y69 留空。
        a=start+3*s
        for k in (-2,0,2):
            b.set(a,70,z+k,'dark_oak_log[axis=x]')
    for x in range(1229,1260):
        cross=x in (1233,1240,1244,1248,1255)
        b.fill(x,71,z-2,x,71,z+2,'stripped_spruce_log[axis=z]' if cross else 'spruce_planks')
        for k in (-2,0,2):
            if not cross:b.set(x,70,z+k,'dark_oak_log[axis=x]')
            if k:
                b.set(x,72,z+k,'stripped_oak_log' if cross else 'spruce_fence')
                if cross:b.set(x,73,z+k,'oak_slab')
        if cross:b.fill(x,70,z-2,x,70,z+2,'stripped_spruce_log[axis=z]')
    # 踏出即顺田塍，护住两端原来的过沟缺口。
    b.fill(1261,68,482,1263,68,482,'coarse_dirt')
    b.fill(1261,69,482,1263,69,482,'air')


def _willow_bridge(b):
    """样1203和1704的南北过水口。沿旧桥墩、旧券下皮和水面，只改桥面及两脸。"""
    x,z=1304,647
    for j in range(-16,17):
        d=abs(j)
        u=z+j
        h=70 if d<=8 else 69 if d<=13 else 68
        # 保留中间十七排三格净空和两头各四排二格净空。
        if d>=14:
            b.fill(x-2,61,u,x+2,67,u,STONE)
        else:
            low=67 if d==13 else h-1
            b.fill(x-2,low,u,x+2,h-1,u,'polished_diorite')
            for s in (-1,1):
                b.fill(x+2*s,low,u,x+2*s,h-1,u,'quartz_block' if d<=8 else 'polished_andesite')
        up='north' if j>0 else 'south'
        ramp=d in (13,8)
        b.fill(x-1,h,u,x+1,h,u,'smooth_quartz_stairs[facing='+up+']' if ramp else WHITE)
        for s in (-1,1):
            a=x+2*s
            b.set(a,h,u,'smooth_stone')
            if d in (2,7,12,16):
                b.set(a,h+1,u,'quartz_pillar')
                b.set(a,h+2,u,'smooth_quartz_slab')
            elif ramp:
                b.set(a,h+1,u,'smooth_quartz_stairs[facing='+up+']')
            else:
                b.set(a,h+1,u,'polished_diorite')
            if d==15:
                b.fill(a,66,u,a,67,u,'andesite')
    # 桥脚绕一圈压边，不占槽口。
    for s in (-1,1):
        b.fill(x-2,68,z+17*s,x+2,68,z+17*s,SILL)
        b.fill(x-1,68,z+17*s,x+1,68,z+17*s,'smooth_stone')
    b.water(1300,634,1308,660)


def _willow_lintel(b):
    """图198横楣，上半一额两花板、两道束带，下半光素。桥南短横标比定，间距推拟。"""
    x,z=1304,670
    b.fill(x-4,68,z-1,x+4,68,z+1,'smooth_stone')
    b.fill(x-1,68,z-1,x+1,68,z+1,SILL)
    for side in (-1,1):
        a=x+6*side
        b.fill(a-1,68,z-1,a+1,68,z+1,SILL)
        b.fill(a-1,69,z-1,a+1,69,z+1,'polished_diorite')
        b.fill(a,70,z,a,78,z,'quartz_pillar')
        b.set(a,79,z,'chiseled_quartz_block')
        b.set(a,80,z,'quartz_slab')
        for d in (-1,1):
            b.set(a,70,z+d,'quartz_block')
            b.set(a,71,z+d,'quartz_stairs[facing=%s]'%('north' if d>0 else 'south'))
            b.set(a+d,70,z,'quartz_stairs[facing=%s]'%('west' if d>0 else 'east'))
    # 额面按 3、1、5、1、3 分配，柱头出榫另算。略去不可分辨的诗字和印文。
    # 图198石楣通长约为全高的4.25倍，上雕下素近等高。柱间补素面下半皮，匾背不动。
    b.fill(x-5,75,z,x+5,75,z,'smooth_quartz_slab[type=top]')
    b.fill(x-6,76,z,x+6,76,z,WHITE)
    b.fill(x-2,77,z,x+2,77,z,'polished_diorite')
    b.fill(x-5,78,z,x+5,78,z,'smooth_quartz_slab')
    for side in (-1,1):
        b.set(x+3*side,77,z,'quartz_pillar')
        b.fill(x+side*4,77,z,x+side*6,77,z,'chiseled_quartz_block')
        b.set(x+7*side,77,z,'quartz_stairs[facing=%s,half=top]'%('west' if side>0 else 'east'))
    b.plaque(x,77,z-1,'柳浪聞鶯',facing='north')


def _willow_boughs(b,x,z,side):
    """南岸坊侧。原有二柳就地向水分枝，近桥垂条在明路外收住。"""
    tree=B()
    tree.branch(x,69,z,x+side,74,z-1,'oak_log')
    for a,h,c,r in ((4,79,-6,3),(0,81,-4,3),(6,78,0,3),(3,82,-1,3),(1,80,3,2),(-1,77,-3,2)):
        u,v=x+side*a,z+c
        tree.branch(x+side,74,z-1,u,h-1,v,'oak_log')
        for j in range(-r,r+1):
            for k in range(-r,r+1):
                d=j*j+k*k
                if d>r*r+1:continue
                top=h+int(d<=2)
                fall=(u*29+v*7+j*11+k*13)%9
                bottom=h-1-(fall if d>=(r-1)**2 and fall%3 else 0)
                for height in range(max(71,bottom),top+1):
                    if tree.get(u+j,height,v+k) is None:tree.set(u+j,height,v+k,'oak_leaves[persistent=true]')
    # 水侧下垂，坊柱前只留细梢。自根逐面接，避免悬叶和树干穿额。
    todo=[(x,69,z)]
    while todo:
        i,j,k=todo.pop()
        cell=tree.blocks.pop((i,j,k),None)
        if not cell or abs(i-1304)<6 or b.get(i,j,k) is not None:continue
        if abs(i-1304)<=7 and k>=665 and j<=80:continue
        b.set(i,j,k,cell)
        todo.extend(((i+1,j,k),(i-1,j,k),(i,j+1,k),(i,j-1,k),(i,j,k+1),(i,j,k-1)))


def _willow(b):
    # 文源阁西河口。保留北来旧径和起点，从桥上朝南望石坊。
    _walk(b,(390,432),(390,445.75),width=3)
    _walk(b,(390,453.75),(390,456),(393,458),width=3)
    _rice_crossing(b)
    _willow_bridge(b)
    _willow_lintel(b)
    for u,v in ((387,442),(392,445),(395,446),(396,458)):
        _tree(b,u,v,'willow')
    _willow_boughs(b,1296,664,-1)
    _willow_boughs(b,1312,668,1)
    _mark(b,'柳浪闻莺',390,435)


def _peak_bridge(b):
    """039-1 北渠。绢本与水粉均作透空木排架上覆一道轻屋面。"""
    x,z=P(535.5,408.5)
    # 绢本二十七、卷三图咏可见柱下透水。下架随上架落在两沿，
    # 桩只写至水面下一格，余段由 foundations 到床即止。端枕坐干岸。
    b.water(x-5,z-10,x+5,z+10)
    for i in range(-13,14):
        h=68+round(2*(1-(i/13)**2))
        u=z+i
        b.fill(x-3,h,u,x+3,h,u,'spruce_planks')
        if abs(i)==13:
            for j in (-3,3):
                b.set(x+j,h+1,u,'spruce_planks')
                b.set(x+j,h+2,u,'spruce_slab')
        if abs(i)==11:
            b.fill(x-3,68,u,x+3,68,u,'dark_oak_log[axis=x]')
            # 不把桥脚沿岸扩作石堤。仅枕下保留与土坡相接的窄收边。
            for j in range(-3,4):
                b.set(x+j,67,u,'andesite' if abs(j) in (2,3) else 'stone')
                b.set(x+j,66,u,'tuff' if (i+j)%3 else 'stone')
        elif abs(i)<11:
            if abs(i) in (3,8):
                b.fill(x-3,h-1,u,x+3,h-1,u,'dark_oak_log[axis=x]')
                for j in (-3,3):
                    b.fill(x+j,64,u,x+j,h-2,u,'dark_oak_log')
            else:
                for j in (-2,2):
                    b.fill(x+j,68 if abs(i)==6 else h-1,u,x+j,h-1,u,'dark_oak_log[axis=z]')
    # 保留上部桥板和踏步的脚面标高。
    for s,face in ((1,'north'),(-1,'south')):
        for j,h in ((12,69),(7,70)):
            b.fill(x-2,h,z+s*j,x+2,h,z+s*j,f'spruce_stairs[facing={face}]')
    # 两端露坡。两道承檩下与各跨穿梁对齐，檐口以下全空。
    # 《御製圆明园诗》图中桥顶下可数四排架。中间开间略大，端坡不盖满。
    for i in range(-9,10):
        for j in (-3,3):
            b.set(x+j,76,z+i,'stripped_spruce_log[axis=z]')
        for j in range(-4,5):
            y=77+(4-abs(j))//2
            b.set(x+j,y,z+i,'spruce_planks' if j%2 else 'spruce_slab')
            if j in (-2,0,2):
                b.set(x+j,y-1,z+i,'stripped_spruce_log[axis=z]')
    for i in (-8,-3,3,8):
        h=69 if abs(i)==8 else 70
        for j in (-3,3):
            b.fill(x+j,h+1,z+i,x+j,75,z+i,'stripped_oak_log')
            b.set(x+j//3*2,75,z+i,'spruce_stairs[half=top,facing='+('west' if j<0 else 'east')+']')
        b.fill(x-3,76,z+i,x+3,76,z+i,'stripped_oak_log[axis=x]')
        # 绢本近端山面中竖抵脊，三角内两侧透空。另一端依近端推拟。
        # 檐下第二道横木收在两柱之间，保留两侧小空档及桥心净高。
        if abs(i)==8:
            b.set(x,77,z+i,'stripped_oak_log')
            b.fill(x-1,75,z+i,x+1,75,z+i,'stripped_spruce_log[axis=x]')
        else:
            b.set(x,77,z+i,'oak_fence')
        for j in (-3,3):
            b.set(x+j,77,z+i,'stripped_oak_log[axis=z]')

    # 绢本北渠桥檐外的斜木。只在原有四排架处出挑，斜材落在
    # 横枕上，不据画中倒影增造水下斜桩。保留原承梁、跨孔和两坡。
    for side in (-1,1):
        out='east' if side>0 else 'west'
        inn='west' if side>0 else 'east'
        for i in range(-13,14):
            h=68+round(2*(1-(i/13)**2))
            p=x+side*3
            if abs(i) in (3,8):
                # 两端低跨的枕木抬至板边，与架柱相交，不落入近水整地层。
                h=70
                b.fill(p+side,h,z+i,p+3*side,h,z+i,'stripped_spruce_log[axis=x]')
                b.set(p+3*side,h+1,z+i,f'spruce_stairs[facing={inn}]')
                b.set(p+2*side,h+1,z+i,'stripped_oak_log')
                b.set(p+2*side,h+2,z+i,'stripped_oak_log')
                b.set(p+2*side,h+3,z+i,f'spruce_stairs[facing={inn}]')
                b.fill(p+side,h+3,z+i,p+side,75,z+i,'stripped_oak_log')
                b.set(p+side,h+2,z+i,f'spruce_stairs[facing={out},half=top]')
                b.set(p+side,76,z+i,f'spruce_stairs[facing={inn},half=top]')
            elif abs(i)<13:
                # 水粉画低栏，两段接坡处以短实柱收头。
                b.set(p,h+1,z+i,'stripped_spruce_log' if abs(i) in (6,11) else 'spruce_fence')
                if (i+13)%5==0:b.set(p,h+2,z+i,'air')


def _peak_mouths(b):
    # 039-1 桥口近岸放脚，铺在既有干岸上。对岸仅齐桥宽接板，
    # 两头转入旧甬道，原桥脚间的水不收窄。
    for sign in (-1,1):
        for j in range(5 if sign<0 else 9):
            z=482+sign*(13+j)
            # 图63岸边收放约为桥宽两倍，放脚之后逐格收回五格甬路。
            r=3 if sign<0 else (3,4,4,5,6,5,4,3,2)[j]
            for i in range(-r,r+1):
                mat=SILL if abs(i)==r else 'andesite'
                if j==0:mat='stripped_spruce_log[axis=x]'
                if j==1 and abs(i)<r:mat='smooth_stone'
                b.set(1886+i,68,z,mat)

    # 样039-1 南端放脚，肩石紧贴端枕两头落在原陆面，收向低岸。
    # 不延长排架和桥板。石色和半级为接坡推拟。
    for x in (1882,1890):
        b.set(x,68,493,'andesite_slab')

    # 北侧旧斜甬路由五条线分别取整，半格位会隔列漏铺。
    # 438已由总装横路补齐，接头处不再压铺。
    for z in (430,434,442,446,450):
        mid=round(1892-(z-428)/4)
        for d in (-1,1):
            b.set(mid+d,68,z,'andesite')
        if z in (430,446):
            b.set(mid-2,68,z,SILL)
    # 南坡自西北斜进北三间，旧路只咬住北阶的西两格。
    # 保留原路沿西边，向东展至明间阶下，阶级和门槛原高。
    for z in range(527,532):
        right=1903+(z-527)
        b.fill(1899,68,z,right-1,68,z,'andesite')
        b.set(right,68,z,SILL)


def _peak_roof(t,y,w,d,o,shape,center=0,limits=None):
    """翼角与卷棚用公用瓦面。连续三卷在沟上各止一次，共用谷底一条檩。"""
    from timber import _shell
    tile,ends,_,bed=_shell(w,d,o,shape,'gray')
    lo,hi=limits if limits else (-64,64)
    for u,v,a,c in ends:
        if lo<=v+center<=hi:t.f(u,y+a,v+center,u,y+c,v+center,'white_terracotta')
    for u,h,v in bed:
        if lo<=v+center<=hi:t.s(u,y+h,v+center,'spruce_planks')
    for u,h,v,mat,under in tile:
        if not lo<=v+center<=hi:continue
        # 山墙交瓦底若留上半砖，下缘会透半格天光。山面内收处填实。
        if under:
            if abs(u)==w//2 and abs(v)<=d//2 and 'type=top' in under:
                under='deepslate_tiles'
            t.s(u,y+h-1,v+center,under)
        t.s(u,y+h,v+center,mat)


def _peak_open(b):
    """039-1 临河敞厅。八槽落地罩沿内柱一圈，廊外无窗墙。"""
    from timber import _Frame
    x,z=1764,590
    t=_Frame(b,x,z,'e')
    t.f(-17,69,-11,17,69,11,STONE)
    t.f(-17,70,-11,17,70,11,'smooth_stone')
    t.f(-16,70,-10,16,70,10,'spruce_planks')
    for j in (-1,1):
        face='west' if j==1 else 'east'
        t.f(-3,69,13*j,3,69,13*j,f'andesite_stairs[facing={face}]')
        t.f(-3,69,12*j,3,69,12*j,STONE)
        t.f(-3,70,12*j,3,70,12*j,f'polished_andesite_stairs[facing={face}]')
    for u in (-16,-12,-4,4,12,16):
        t.f(u,78,-10,u,78,10,t.beam('spruce_log',1))
        for v in (-10,-6,6,10):
            if abs(u)==16 and abs(v)==6:continue
            t.s(u,71,v,SILL)
            t.f(u,72,v,u,77,v,'stripped_oak_log')
    for v in (-10,-6,6,10):
        d=16 if abs(v)==10 else 12
        t.f(-d,78,v,d,78,v,t.beam('spruce_log'))
        t.f(-d,77,v,d,77,v,'blue_terracotta')
    for u in (-16,16):
        t.f(u,77,-10,u,77,10,'blue_terracotta')
    for u in (-12,12):t.f(u,77,-6,u,77,6,t.beam('dark_oak_log',1))
    def cover(u,v,du,dv,d):
        for a in range(1,d):
            i=u+a*du;j=v+a*dv
            t.s(i,76,j,OAK)
            if a in (1,d-1):
                t.f(i,71,j,i,75,j,'dark_oak_fence')
            elif a in (2,d-2):
                t.s(i,75,j,'dark_oak_fence')
            else:
                t.s(i,75,j,'dark_oak_slab[type=top]')
    for j in (-1,1):
        for u in (-12,-4,4):cover(u,6*j,1,0,8)
        cover(12*j,-6,0,1,12)
    # 绢本西厅的成束卷帘只贴东面两次间及南侧檐下，不遮匾和八槽罩。
    for i in (-8,8):
        for u in range(-3,4):
            t.s(i+u,76,10,'birch_slab[type=top]' if abs(u)==2 else 'warped_slab[type=top]')
    for j in range(-9,10):
        t.s(-16,76,j,'birch_slab[type=top]' if j in (-7,-2,2,7) else 'warped_slab[type=top]')
    _peak_roof(t,79,33,21,2,'xie')
    _fish_board(b,x+10,76,z,'西峰秀色','e')


def _peak_front(b):
    """039-1 南廊七间。晚图中间留给垂花门，东西各三间接边廊。"""
    for sign in (-1,1):
        def col(q):return 1814+sign*q
        # 里转角以边廊内柱为准。外转角向廊端收两格，门柱不重复落柱。
        for p,q in ((4,9),(9,15),(15,20),(20,22)):
            gallery(b,col(p),69,620,col(q),620)
        for p in (20,22):
            for z in (618,622):
                if (p,z) in ((20,622),(22,618)):
                    b.fill(col(p),70,z,col(p),73,z,'air')
                    b.set(col(p),73,619 if z==618 else 621,'air')
        # 早画南檐柱间透空短格。侧端不横挡游廊。
        for p,q in ((4,9),(9,15),(15,20)):
            for z in (618,622):
                for i in range(p+1,q):
                    if i in (p+1,q-1):
                        face='west' if (i==p+1)==(sign>0) else 'east'
                        b.set(col(i),73,z,f'dark_oak_stairs[facing={face},half=top]')
                    else:
                        b.set(col(i),73,z,'oak_fence')
        b.set(col(9),73,620,'lantern[hanging=true]')


def _peak_east_court(b):
    """含韵斋东邻小院。两座三间向内出廊，南粉墙圆门与前院垂花门不同轴。"""
    # 东廊之外另起院墙，以既有檐廊柱线为界。南北房同面宽，南房稍深。
    for z,depth,face in ((576,13,'s'),(602,15,'n')):
        hall(b,1854,69,z,23,depth,3,1,'juan','gray','garden',face,1,6,2,False)
    # 绢本南座正面，次间有槛窗，明间两扇收在边梃。北座不补帘色。
    for z in (609,598,579,570):
        for d in (-1,1):
            x=1854+2*d
            b.fill(x,70,z,x,72,z,'stripped_oak_log')
            b.set(x+d,70,z,'mangrove_planks')
            b.fill(x+d,71,z,x+d,72,z,'dark_oak_fence')
        if z==609:
            for x in range(1844,1865):
                if x not in (1850,1858):
                    b.set(x,73,610,'birch_slab[type=top]' if x%4==0 else 'warped_slab[type=top]')
    # 三间透架。绢本可见纵横疏木，只作格架，不定作物、器具。
    for x in (1843,1850,1858,1865):
        b.fill(x,74,583,x,74,594,'spruce_log[axis=z]')
    for z in (583,585,588,591,594):
        b.fill(1843,75,z,1865,75,z,'stripped_acacia_log[axis=x]')
    for x in range(1844,1865,2):
        b.fill(x,76,582,x,76,595,'spruce_slab')
    # 挂灯为夜游照明，沿既有柱列，不另立成对重柱。
    for x in (1850,1858):b.set(x,73,588,'lantern[hanging=true]')
    def panel(x,z,X,Z):
        b.fill(x,69,z,X,69,Z,STONE)
        b.fill(x,70,z,X,73,Z,'white_terracotta')
        b.fill(x,74,z,X,74,Z,'deepslate_tile_slab')
    panel(1838,563,1869,563)
    panel(1838,615,1869,615)
    panel(1838,564,1838,575)
    panel(1838,605,1838,614)
    panel(1869,564,1869,614)
    # 东廊柱收入粉墙，北段另作夹道。
    for z in (590,596,602,608,614):
        b.fill(1870,70,z,1870,73,z,'air')
        b.set(1869,70,z,'smooth_stone')
        b.fill(1869,71,z,1869,73,z,'stripped_mangrove_log')
        b.set(1869,74,z,'dark_oak_log[axis=x]')
    b.fill(1869,70,588,1869,72,589,'air')
    b.fill(1868,69,588,1868,69,589,'polished_andesite_stairs[facing=east]')
    # 北墙偏东小口通横廊。南墙青绿两扇在画中合拢，游览时分掩于内。
    b.fill(1855,70,563,1857,72,563,'air')
    b.fill(1855,69,563,1857,69,563,'polished_andesite_stairs[facing=north]')
    b.fill(1855,73,563,1857,73,563,'spruce_log[axis=x]')
    for j,r in enumerate((1,2,3,3,2)):
        b.fill(1854-r,69+j,615,1854+r,69+j,615,'air')
        for d in (-1,1):b.set(1854+d*(r+1),69+j,615,SILL)
    for d,face in ((-1,'west'),(1,'east')):
        # 用阶材处理圆口内缘两对切角。
        b.set(1854+2*d,70,615,f'polished_andesite_stairs[facing={face}]')
        b.set(1854+3*d,71,615,f'polished_andesite_stairs[facing={face}]')
        b.set(1854+3*d,72,615,f'polished_andesite_stairs[facing={face},half=top]')
        b.set(1854+2*d,73,615,f'polished_andesite_stairs[facing={face},half=top]')
    b.fill(1852,74,615,1856,74,615,SILL)
    b.fill(1852,75,615,1856,75,615,'deepslate_tile_slab')
    for d in (-1,1):
        x=1854+2*d
        b.fill(x,69,613,x,72,614,'warped_planks')
        b.set(x,73,614,'warped_slab')
    b.fill(1852,69,617,1856,69,617,'polished_andesite_stairs[facing=south]')
    b.fill(1853,68,611,1855,68,617,'andesite')
    b.fill(1853,68,585,1855,68,592,'andesite')
    b.fill(1853,68,564,1857,68,567,'andesite')


def _peak_gate(b):
    """样1704后前院有门。留中路和廊口，两悬柱悬于外檐，不落地。"""
    from timber import _Frame
    t=_Frame(b,1814,620,'s')
    # 总装横向土路与外阶之间留了十格草地。只顺门心接一段素土路，
    # 阶脚稍放宽，不横截内院或把廊下夹道堵成封墙。
    for j in range(5,15):
        r=2 if j<7 else 1
        for d in range(-r,r+1):
            mat=('coarse_dirt','packed_mud','gravel','packed_mud')[(d+2*j+j//3)%4]
            t.s(d,68,j,mat)
    t.f(-6,69,-3,6,69,3,'smooth_stone')
    t.f(-6,69,-2,6,69,2,'spruce_planks')
    for j,face in ((-1,'south'),(1,'north')):
        t.f(-3,69,4*j,3,69,4*j,f'polished_andesite_stairs[facing={face}]')
        for i in (-1,1):
            t.s(i*4,70,j*2,SILL)
            t.f(i*4,71,j*2,i*4,76,j*2,'stripped_mangrove_log')
        t.f(-5,75,j*2,5,75,j*2,'dark_prismarine')
        t.f(-5,76,j*2,5,76,j*2,t.beam('spruce_log'))
    for i in (-1,1):
        t.f(i*4,76,-3,i*4,76,4,t.beam('dark_oak_log',1))
        t.f(i*4,74,4,i*4,75,4,'stripped_mangrove_log')
        t.s(i*4,73,4,'chiseled_sandstone')
        t.s(i*4,72,4,'cut_sandstone_slab[type=top]')
        t.f(i*3,70,0,i*3,74,0,'mangrove_planks')
        t.f(i*4,70,0,i*6,74,0,'white_terracotta')
        t.f(i*4,70,0,i*6,70,0,SILL)
        # 短粉壁外端收梃，上槛沿墙头接柱。门里外沿廊仍各留一线。
        t.f(i*6,71,0,i*6,73,0,'stripped_spruce_log')
        t.f(i*3,74,0,i*6,74,0,t.beam('spruce_log'))
        t.f(i*6,74,-2,i*6,74,2,t.beam('spruce_log',1))
        t.s(i*2,73,0,'mangrove_stairs[half=top,facing='+('east' if i>0 else 'west')+']')
    t.f(-2,74,0,2,74,0,'mangrove_log[axis=x]')
    t.f(-4,75,0,4,75,0,'stripped_mangrove_log[axis=x]')
    t.f(-4,75,4,4,75,4,'blue_terracotta')
    _peak_roof(t,77,11,7,2,'juan')


def _hanyun(b):
    """样式雷039-1。前中后三进共柱，内柱间8、12、8格，东廊封，西廊通抱厦。"""
    from timber import _Frame
    x,z=1814,590
    t=_Frame(b,x,z,'s')
    post='stripped_oak_log'
    beam='spruce_log'
    # 台沿四周一格。西出抱厦与中进同宽，西金柱至抱厦正面八格。
    t.f(-25,69,-19,25,69,19,SILL)
    t.f(-24,69,-18,24,69,18,'spruce_planks')
    t.f(-28,69,-6,-20,69,6,'spruce_planks')
    t.f(-29,69,-3,-29,69,3,'polished_andesite_stairs[facing=east]')
    t.f(-4,69,20,4,69,20,'polished_andesite_stairs[facing=north]')
    t.f(13,69,-20,19,69,-20,'polished_andesite_stairs[facing=south]')
    for i in (-22,22):
        for j in (-1,1):t.f(i-2,69,19*j,i+2,69,19*j,'spruce_planks')
    cols=(-24,-20,-12,-4,4,12,20,24)
    for u in cols:
        t.f(u,77,-18,u,77,18,t.beam(beam,1))
    for v in (-18,-14,-6,6,14,18):
        m=-28 if abs(v)==6 else -24
        t.f(m,77,v,24,77,v,t.beam(beam))
        t.f(m,76,v,24,76,v,'blue_terracotta' if abs(v)==18 else OAK)
        for u in cols+((-28,) if m==-28 else ()):
            t.s(u,70,v,SILL)
            t.f(u,71,v,u,75,v,post)
    for u in (-24,24,-28):
        d=6 if u==-28 else 18
        t.f(u,77,-d,u,77,d,t.beam(beam,1))
        t.f(u,76,-d,u,76,d,'blue_terracotta')
    # 檐下短撑、横梁与每卷各自的脊檩，不以一层平顶封堵梁架。
    for c in (-12,0,12):
        t.f(-24,79,c,24,79,c,t.beam(beam))
        for u in cols:
            t.s(u,78,c,post)
            for j in (-1,1):
                t.s(u,78,c+2*j,t.stairs('spruce',2 if j==1 else 0,True))
                t.s(u,78,c+j,beam)
    for j in (-1,1):
        for u in cols:
            t.s(u,76,19*j,t.stairs('dark_oak',2 if j==1 else 0,True))
    _peak_roof(t,78,49,13,2,'juan',-12,(-20,-7))
    _peak_roof(t,78,49,13,2,'juan',12,(7,20))
    _peak_roof(t,78,49,13,2,'juan',0,(-6,6))
    _peak_roof(_Frame(b,x-26,z,'w'),78,13,5,2,'juan')
    _fish_board(b,x,75,z+18,'含韻齋')

    def window(u,v,side=False,lift=0):
        # 槛墙、下扇和上支扇。以细窗、半启木板分别示意透光与支起。
        for k in range(-3,4):
            i,j=(u,v+k) if side else (u+k,v)
            t.s(i,70,j,'light_gray_terracotta')
            t.s(i,71,j,OAK)
            t.f(i,72,j,i,74,j,post if k==0 else 'white_stained_glass_pane')
            t.s(i,75,j,OAK)
            if lift and k:
                t.s(i+lift*int(side),75,j+lift*int(not side),
                    'spruce_trapdoor[half=top,facing='+('east' if side and lift>0 else 'west' if side
                                                       else 'south' if lift>0 else 'north')+']')
    def door(u,v,side=False):
        for i in range(-3,4):
            a,c=(u,v+i) if side else (u+i,v)
            t.s(a,75,c,OAK)
            if abs(i)<=1:continue
            t.f(a,70,c,a,71,c,'mangrove_planks')
            t.f(a,72,c,a,74,c,post if abs(i)==2 else 'dark_oak_fence')
    def couch(u,v,width=2):
        t.f(u-width,70,v-1,u+width,70,v+1,'mangrove_planks')
        t.f(u-width,71,v-1,u+width,71,v+1,'red_carpet')
        for j in (-1,1):t.f(u+j*width,71,v-1,u+j*width,71,v+1,'dark_oak_slab')
    # 进深两翼。西廊敞开，东廊封为窄室，南北仍从屋外廊口相接。
    t.f(24,70,-13,24,75,13,'white_terracotta')
    for v in (-10,10):
        window(24,v,True)
        door(12,v,True)
        window(20,v,True,1 if v>0 else 0)
        window(-20,v,True,-1)
        door(-12,v,True)
    for v in (-14,14):t.f(21,70,v,23,75,v,post)
    for v in (-6,6):t.f(21,75,v,23,75,v,OAK)
    t.f(20,70,-5,20,75,5,'spruce_planks')
    # 图63东廊中段横缝穿过窄室。以板壁分隔，门向东梢过道，
    # 不将东侧附属房贯成外走廊。开口宽与格心从简。
    t.f(21,70,-1,23,75,-1,'spruce_planks')
    t.f(21,74,-1,23,74,-1,'dark_oak_fence')
    t.f(21,75,-1,23,75,-1,t.beam(beam))
    for v in (-3,2):
        t.f(20,70,v-1,20,74,v,'air')
        t.f(20,75,v-1,20,75,v,t.beam(beam,1))
    for i in (-16,16):
        window(i,14,lift=1)
    for i in (-16,-8,0,8):window(i,-14,lift=-1)
    door(16,-14)
    couch(16,12)
    # 中进南缝隔扇，两次间支摘窗，梢间的南北隔断不能直穿。
    door(0,6)
    for i in (-8,8):window(i,6,lift=1)
    for i in (-16,16):
        t.f(i-3,70,6,i+3,75,6,'spruce_planks')
    for i in (-16,0):
        t.f(i-3,70,-6,i+3,75,-6,'spruce_planks')
    for i in (-8,8):window(i,-6)
    # 西梢背板与东梢床间。东梢间的东侧一线独通后进。
    for i in (-1,1):
        t.f(i*12,70,-5,i*12,75,5,'spruce_planks')
        t.f(i*12,70,2,i*12,74,4,'air')
        couch(15*i,-3)
    # 抱厦内折入西梢。槛、竖梃和上楣留在墙边，托住两扇窗格。
    for j in (-1,1):
        t.f(-20,70,2*j,-20,71,5*j,OAK)
        t.f(-20,72,3*j,-20,74,5*j,'white_stained_glass_pane')
        t.f(-20,70,2*j,-20,74,2*j,post)
        t.f(-20,72,4*j,-20,74,4*j,'dark_oak_fence')
    t.f(-20,75,-5,-20,75,5,t.beam(beam,1))
    t.f(13,70,-6,16,75,-6,'spruce_planks')
    t.f(17,70,-6,17,75,-6,post)
    t.f(17,70,-5,17,75,0,'dark_oak_fence')
    t.f(18,75,-6,19,75,-6,OAK)
    # 明间八字围屏与宝座地平。西次间另设东向座、两具插屏。
    t.f(-2,70,-4,2,74,-4,OAK)
    t.f(-1,71,-4,1,73,-4,'smooth_sandstone')
    for j in (-1,1):
        t.f(3*j,70,-4,3*j,74,-3,OAK)
        t.f(4*j,70,-3,4*j,74,-2,OAK)
        t.f(3*j,71,-3,3*j,73,-3,'chiseled_sandstone')
        t.f(4*j,71,-2,4*j,73,-2,'smooth_sandstone')
        t.f(-10,70,3*j,-8,70,3*j,OAK)
        t.f(-10,71,3*j,-8,73,3*j,'stripped_dark_oak_log')
        t.f(-9,71,3*j,-9,72,3*j,'chiseled_sandstone')
        t.f(2*j,71,-3,2*j,71,-2,'dark_oak_slab')
    t.f(-2,70,-3,2,70,0,'mangrove_planks')
    t.f(-1,71,-3,1,71,-3,'dark_oak_stairs[facing=north]')
    t.f(-2,70,1,2,70,1,'mangrove_slab')
    t.f(-11,70,-2,-10,70,2,'mangrove_planks')
    t.f(-11,71,-1,-11,71,1,'dark_oak_stairs[facing=west]')
    # 后进三榻，东次间床罩与东梢间罩隔。榻前横向可走。
    for u in (-8,0,8):couch(u,-12)
    # 样039-1。东次间开关床罩取两扇向榻头收折，东梢通道另设一道罩隔。
    # 不堵两罩之间的横路，也不在后进其余四道窗开门。
    for u in (5,11):
        t.f(u,70,-11,u,71,-10,'spruce_planks')
        t.f(u,72,-11,u,74,-10,post)
    for u in (6,10):
        t.f(u,70,-10,u,71,-10,'spruce_planks')
        t.f(u,72,-10,u,74,-10,'dark_oak_fence')
    t.f(5,75,-10,11,75,-10,t.beam(beam))
    t.f(7,74,-10,9,74,-10,'oak_fence')
    t.f(13,75,-10,19,75,-10,t.beam(beam))
    t.f(15,74,-10,17,74,-10,'dark_oak_fence')
    for u in (13,19):
        t.f(u,70,-10,u,71,-10,OAK)
        t.f(u,72,-10,u,74,-10,'oak_fence')
    for u in (14,18):t.f(u,70,-10,u,74,-10,post)
    # 绢本敞厅前檐的靛色卷帘，束带贴在横枋下。正中留额、露出柱头。
    for u in (-8,8):
        for j in range(-3,4):
            t.s(u+j,75,18,'birch_slab[type=top]' if abs(j)==2 else 'warped_slab[type=top]')
    for u,v in ((-4,10),(4,10),(-4,-1),(4,-1),(-4,-10),(12,-10)):
        t.s(u,76,v,'lantern[hanging=true]')


def _hanyun_spring(b):
    """绢本二十七、图咏序。取前庭两组白花乔木，正对三间敞厅留中路。"""
    # 诗序记斋周十余本。这里只落前庭能分出的两组，株数、树龄、春色均约取。
    for x,z,h,side in ((1799,614,10,-1),(1806,612,13,1),(1823,614,9,-1),(1829,612,12,1)):
        stem='oak_log'
        tree=B()
        tree.fill(x,69,z,x,68+h,z,stem)
        for i,(dx,dz,dh) in enumerate(((0,0,1),(2,1,-1),(-2,0,0),(1,-1,-3),(-1,1,-4))):
            a,c=x+side*dx,z+dz
            top=69+h+dh
            tree.branch(x,top-4,z,a,top-2,c,stem)
            tree.fill(a,top-1,c,a,top,c,stem)
            for u,v,j in ((0,0,1),(-1,0,0),(1,0,0),(0,1,-1),(0,-1,0),(0,1,0)):
                q=(a+u,top+j,c+v)
                if not tree.get(*q):
                    typ='birch' if (i+u+2*v)%3==0 else 'flowering_azalea'
                    tree.set(*q,typ+'_leaves[persistent=true]')
        for q,mat in tree.blocks.items():
            if b.get(*q) in (None,'air'):b.set(*q,mat)


def _peak_west_wing(b):
    """夹道东壁以两间西厢收边。图63、绢本第二十七景及资料5第104页。"""
    from timber import _Frame,_roof
    # 西厢前廊贴东檐。旧北门保留，廊至门侧止，南折到既有殿台西角。
    gallery(b,1884,69,574,1896,574,width=5)
    gallery(b,1884,69,574,1884,590,width=5)
    gallery(b,1884,69,604,1884,608,width=5)
    gallery(b,1884,69,608,1892,608,width=5)
    b.fill(1882,69,589,1886,69,605,SILL)
    b.fill(1876,69,590,1882,69,604,'spruce_planks')
    b.fill(1876,69,590,1876,75,604,'white_terracotta')
    b.fill(1876,69,590,1876,70,604,STONE)
    for z in (590,604):
        b.fill(1876,70,z,1882,75,z,'white_terracotta')
        b.fill(1876,70,z,1882,70,z,STONE)
    cols=(-7,0,7)
    for x in (1876,1882,1886):
        b.fill(x,76,590,x,76,604,GREEN if x==1886 else 'dark_oak_log[axis=z]')
        for z in (590,597,604):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,75,z,'stripped_oak_log')
    for z in (590,597,604):
        b.fill(1876,76,z,1886,76,z,'dark_oak_log[axis=x]')
    # 两段面宽可辨。门窗置于朝东的临庭面，不定具体内隔。
    for first in (591,598):
        b.fill(1882,75,first,1882,75,first+5,'spruce_log[axis=z]')
        b.fill(1882,74,first,1882,74,first+5,'dark_oak_fence')
        for j in (0,4):
            b.fill(1882,70,first+j,1882,70,first+j+1,STONE)
            b.fill(1882,71,first+j,1882,71,first+j+1,'spruce_log[axis=z]')
            b.fill(1882,72,first+j,1882,73,first+j+1,'white_stained_glass_pane')
        b.set(1884,75,first+2,'lantern[hanging=true]')
        b.fill(1883,76,first+2,1885,76,first+2,'dark_oak_log[axis=x]')
    b.fill(1887,69,594,1887,69,600,'polished_andesite_stairs[facing=west]')
    _roof(_Frame(b,1881,597,'e'),77,15,11,2,'juan','gray','garden',cols)


def _peak_side_lane(b):
    """样039-1。夹院东口与两个偏西小口错位，夹道北端升到甬道。"""
    # 短墙不作穿堂。只示意过口和门楣，不另定门扇与门名。
    b.fill(1870,68,563,1871,68,589,'gravel')
    b.fill(1873,68,563,1875,68,591,'andesite')
    b.fill(1869,69,588,1875,69,590,SILL)
    b.fill(1870,69,589,1874,69,589,'stone_bricks')
    for z in (572,590):
        b.fill(1870,69,z,1882,69,z,STONE)
        b.fill(1870,70,z,1882,73,z,'white_terracotta')
        b.fill(1870,74,z,1882,74,z,'deepslate_tile_slab')
        y=69 if z==572 else 70
        b.fill(1873,y,z,1875,72,z,'air')
        b.fill(1873,y-1,z,1875,y-1,z,SILL)
        for x in (1872,1876):
            b.set(x,y,z,'smooth_stone')
            b.fill(x,y+1,z,x,72,z,'stripped_oak_log')
        b.fill(1872,73,z,1876,73,z,'spruce_log[axis=x]')
        b.fill(1872,74,z,1876,74,z,'deepslate_tiles')
        for j,face in ((-1,'south'),(1,'north')):
            b.fill(1872,74,z+j,1876,74,z+j,'deepslate_tile_stairs[facing='+face+']')
    b.fill(1870,69,587,1875,69,587,'polished_andesite_stairs[facing=south]')
    b.fill(1870,69,563,1875,69,563,'polished_andesite_stairs[facing=north]')
    b.fill(1873,69,591,1875,69,591,'polished_andesite_stairs[facing=north]')
    b.fill(1873,68,592,1875,68,617,'andesite')
    b.fill(1873,69,617,1875,69,617,'polished_andesite_stairs[facing=south]')
    # 夹道北口止于甬道，南口接原圆门外的横廊。
    b.fill(1875,69,618,1875,69,622,SILL)


def _peak_river_steps131(b):
    """书00004945 西峰秀色西面下船踏跺。接旧台阶，末级止于原陆。"""
    for x,h,run in ((1744,66,0),(1745,66,0),(1746,67,1),(1747,67,0),
                    (1748,68,1),(1749,68,0),(1750,68,0)):
        for z in range(590 if x==1744 else 588,594):
            side=z in (588,593)
            if h>66:b.fill(x,66,z,x,h-1,z,'andesite')
            b.set(x,h,z,SILL if side or not run else 'polished_andesite_stairs[facing=east]')
    # 冻结稿岸线在踏跺北侧向东收一格。上两段贴岸，低脚不跨河。
    for z in (588,589):
        b.land(1745,z,1745,z,66)
    b.land(1744,590,1745,593,66)
    b.land(1746,588,1747,593,67)
    b.land(1748,588,1749,593,68)


def _peak_main131(b):
    """一堂和气。北三间正身沿用，按故宫地盘向南出抱厦，堂东合两间厢。"""
    from timber import _Frame,_roof
    # 原北房明间踏跺和两侧脚位不改。两梢角柱在檐廊之外，南边与旧回廊叠接。
    for x in (1894,1900,1908,1915):
        b.set(x,70,558,'smooth_stone')
        b.fill(x,71,558,x,75,558,'stripped_mangrove_log')
        b.fill(x,76,552,x,76,559,'spruce_log[axis=z]')
    for x,X in ((1894,1900),(1900,1908),(1908,1915)):
        b.fill(x,76,558,X,76,558,'dark_oak_log[axis=x]')
        for i in range(x+1,X):
            b.set(i,75,558,'dark_prismarine' if i in (x+1,X-1) else 'dark_oak_fence')
    for a,c in ((1893,1900),(1908,1915)):
        b.fill(a,69,555,c,69,558,SILL)
        b.fill(a+1,69,555,c-1,69,558,'spruce_planks')
    b.fill(1901,69,555,1907,69,558,'spruce_planks')
    b.fill(1900,69,555,1900,69,558,'smooth_stone')
    b.fill(1908,69,555,1908,69,558,'smooth_stone')
    _roof(_Frame(b,1904,556,'s'),77,23,5,1,'juan','gray','garden',(-10,-4,4,11))
    # 门外北渠。以原北阶、既有跨渠脚线为限，横墙两端折向两山。
    def flank(x,z,X,Z):
        b.fill(x,69,z,X,69,Z,STONE)
        b.fill(x,70,z,X,73,Z,'white_terracotta')
        b.fill(x,74,z,X,74,Z,'polished_deepslate_slab')
    for x,X in ((1889,1900),(1908,1919)):
        flank(x,530,X,530)
    flank(1889,531,1889,538)
    flank(1919,531,1919,541)
    # 与堂身或东院外界相接的短折，原北口净宽七格，实门面宽属拟合。
    flank(1890,538,1891,538)
    flank(1917,541,1918,541)
    for x in (1900,1908):
        b.fill(x,69,530,x,74,530,'stripped_spruce_log')
        b.fill(x,75,529,x,75,531,'dark_oak_log[axis=z]')
    b.fill(1899,74,530,1909,74,530,'dark_oak_log[axis=x]')
    for z in range(528,533):
        b.fill(1899,75+int(z==530),z,1909,75+int(z==530),z,
               'polished_deepslate_slab' if z in (528,532) else 'deepslate_tiles')
    # 北院过廊南出，贴两厢回接南门。斜路在东肩穿行，不以门楼挡正院。
    gallery(b,1884,69,561,1884,574,width=5)
    gallery(b,1914,69,561,1924,561,width=5)
    gallery(b,1924,69,561,1924,608,width=5)
    gallery(b,1884,69,608,1899,608,width=5)
    gallery(b,1909,69,608,1924,608,width=5)
    for a,c in ((1887,1896),(1912,1921)):
        b.fill(a,69,564,c,69,564,'polished_andesite_stairs[facing=north]')
    b.fill(1887,69,582,1887,69,586,'polished_andesite_stairs[facing=west]')
    b.fill(1921,69,580,1921,69,592,'polished_andesite_stairs[facing=east]')
    for x in (1922,1926):
        b.fill(x,70,566,x,73,569,'air')
        b.fill(x,74,565,x,74,570,'spruce_log[axis=z]')
    for x in (1921,1927):
        b.fill(x,69,566,x,69,569,'polished_andesite_stairs[facing='+('east' if x==1921 else 'west')+']')
    # 东厢两开间向西，北间开扇，南间槛窗，背面接山脚折线。
    b.fill(1926,69,578,1938,69,594,SILL)
    b.fill(1927,69,579,1937,69,593,'spruce_planks')
    b.fill(1938,70,578,1938,75,594,'white_terracotta')
    for z in (578,594):
        b.fill(1926,70,z,1938,75,z,'white_terracotta')
        b.fill(1926,70,z,1938,70,z,STONE)
    for z in (578,586,594):
        b.fill(1926,76,z,1938,76,z,'dark_oak_log[axis=x]')
        for x in (1926,1938):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,75,z,'stripped_spruce_log')
    for x in (1926,1938):
        b.fill(x,76,578,x,76,594,'spruce_log[axis=z]')
    b.fill(1926,70,587,1926,71,593,STONE)
    b.fill(1926,72,587,1926,74,593,'white_stained_glass_pane')
    b.fill(1926,75,579,1926,75,593,'dark_oak_log[axis=z]')
    for z in (579,585,590):
        b.fill(1926,71,z,1926,74,z,'spruce_fence')
    b.fill(1926,70,580,1926,74,584,'air')
    b.fill(1932,72,578,1935,74,578,'white_stained_glass_pane')
    b.fill(1930,70,594,1933,73,594,'air')
    b.fill(1930,74,594,1933,74,594,'spruce_log[axis=x]')
    _roof(_Frame(b,1932,586,'w'),77,17,13,1,'juan','gray','service',(-8,0,8))
    # 与沿山弧墙在东厢背面合榫，墙心留给弧墙，仅补基脚和压顶。
    b.set(1939,69,588,STONE)
    b.set(1939,73,588,'polished_deepslate')
    # 南口，门留出东西通檐。东西端的低墙由门侧收至两厢。
    for a,c in ((1886,1897),(1911,1926)):
        flank(a,610,c,610)
    gate(b,1904,69,608,w=13,d=7,style='study')
    for x in (1898,1910):
        b.fill(x,70,607,x,73,609,'air')
        b.fill(x,74,606,x,74,610,'spruce_log[axis=z]')
    # 西厢南山外照原折廊收端，院西夹墙止于两道小口，不作巷中正门。
    flank(1876,573,1876,589)
    flank(1876,605,1876,616)
    flank(1877,616,1878,616)
    flank(1882,605,1882,610)
    flank(1883,610,1885,610)
    b.fill(1890,69,605,1899,69,605,'polished_andesite_stairs[facing=south]')
    b.fill(1909,69,605,1920,69,605,'polished_andesite_stairs[facing=south]')


def _peak_zide131(b):
    """书00004286 东南自得轩，三间、东北小室、东出小台与门内树院。"""
    from timber import _Frame,_roof
    beam='dark_oak_log[axis=x]'
    across='spruce_log[axis=z]'
    pole='stripped_spruce_log'
    def post(x,z,e=76):
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,e-1,z,pole)
    def bay(x,z,X,Z):
        b.fill(x,70,z,X,71,Z,'spruce_planks')
        b.fill(x,72,z,X,74,Z,'white_stained_glass_pane')
        b.fill(x,75,z,X,75,Z,beam if z==Z else across)
    # 堂东配房后两小格、过门和轩的西山，不强定作何用途。
    b.fill(1926,69,595,1939,69,610,SILL)
    b.fill(1927,69,596,1938,69,609,'spruce_planks')
    for z in (596,602,608):
        b.fill(1926,75,z,1939,75,z,beam)
        for x in (1926,1939):post(x,z,75)
    b.fill(1926,70,602,1939,73,602,'white_terracotta')
    b.fill(1929,70,602,1932,72,602,'air')
    b.fill(1929,73,602,1932,73,602,beam)
    b.fill(1926,70,597,1926,73,601,'white_terracotta')
    b.fill(1926,70,603,1926,73,607,'air')
    b.fill(1926,74,596,1926,74,608,across)
    bay(1927,610,1938,610)
    b.fill(1929,70,610,1932,73,610,'air')
    b.fill(1929,74,610,1932,74,610,beam)
    b.fill(1928,69,611,1933,69,611,'polished_andesite_stairs[facing=north]')
    _roof(_Frame(b,1932,603,'w'),76,15,13,1,'juan','gray','service',(-7,0,7))
    # 背后小室较低，向北留一带外檐，沿山收侧墙。
    b.fill(1950,69,589,1962,69,598,SILL)
    b.fill(1951,69,590,1961,69,597,'spruce_planks')
    for x in (1950,1962):
        b.fill(x,70,591,x,74,597,'white_terracotta')
        b.fill(x,75,589,x,75,598,across)
        for z in (589,592,598):post(x,z,75)
    for z in (589,592,598):b.fill(1950,75,z,1962,75,z,beam)
    bay(1951,592,1961,592)
    b.fill(1955,70,592,1957,73,592,'air')
    b.fill(1955,74,592,1957,74,592,beam)
    b.fill(1955,69,588,1957,69,588,'polished_andesite_stairs[facing=south]')
    _roof(_Frame(b,1956,594,'s'),76,13,9,1,'juan','gray','service',(-6,6))
    # 三间两侧窄廊。中间八字短屏按地盘内两斜划取意。
    cols=(1939,1946,1954,1961)
    b.fill(1939,69,597,1961,69,612,SILL)
    b.fill(1940,69,598,1960,69,611,'spruce_planks')
    for z in (597,600,609,612):
        b.fill(1939,76,z,1961,76,z,beam)
        for x in cols:post(x,z)
    for x in cols:
        b.fill(x,76,597,x,76,612,across)
    for x in (1939,1961):
        b.fill(x,70,598,x,75,611,'white_terracotta')
        b.fill(x,70,598,x,70,611,STONE)
        b.fill(x,70,603,x,73,606,'air')
        b.fill(x,74,603,x,74,606,across)
    for z in (600,609):
        for a,c in zip(cols,cols[1:]):
            if (a==1946 and z==609) or (z==600 and a==1954):
                b.fill(a+1,74,z,c-1,75,z,beam)
                for x in (a+1,c-1):
                    b.fill(x,70,z,x,72,z,'dark_oak_planks')
                    b.set(x,73,z,'spruce_fence')
            else:
                bay(a+1,z,c-1,z)
                b.fill((a+c)//2,71,z,(a+c)//2,74,z,pole)
    for x in (1939,1961):
        for z in (600,609):post(x,z)
    for x,i in ((1946,1),(1954,-1)):
        b.fill(x,70,601,x,73,602,'spruce_planks')
        b.fill(x+i,70,602,x+i,73,602,'dark_oak_trapdoor[half=top,facing=north,open=true]')
        b.fill(x,74,600,x,74,609,across)
        b.fill(x,70,608,x,73,608,'spruce_fence')
    b.fill(1948,70,601,1952,73,601,'stripped_oak_log')
    b.fill(1949,71,602,1951,71,602,'spruce_slab[type=top]')
    for x,z in ((1943,605),(1957,605),(1950,611)):
        b.set(x,76,z,beam)
        b.set(x,75,z,'lantern[hanging=true]')
    _roof(_Frame(b,1950,604,'s'),77,23,17,1,'juan','gray','study',(-11,-4,4,11))
    # 侧出小台，南明间石级。不把图上的无柱方框当重檐。
    b.fill(1962,69,602,1965,69,607,'smooth_stone')
    for z in (602,607):b.fill(1962,70,z,1965,70,z,'andesite_wall')
    b.fill(1965,70,602,1965,70,607,'andesite_wall')
    b.fill(1946,69,613,1954,69,615,'smooth_stone')
    b.fill(1947,69,616,1953,69,616,'polished_andesite_stairs[facing=north]')
    # 宁取院内成对树点，不据墨色认树种。两排均避开门心。
    for x,z,X,Z in ((1939,612,1939,631),(1961,612,1961,631),(1940,631,1960,631)):
        b.fill(x,69,z,X,69,Z,STONE)
        b.fill(x,70,z,X,73,Z,'white_terracotta')
        b.fill(x,74,z,X,74,Z,'polished_deepslate_slab')
    for j,r in enumerate((1,2,3,3,2)):
        b.fill(1950-r,69+j,631,1950+r,69+j,631,'air')
        for sign in (-1,1):b.set(1950+sign*(r+1),69+j,631,SILL)
    for dx,face in ((-1,'west'),(1,'east')):
        for yy,r,half in ((70,2,'bottom'),(71,3,'bottom'),(72,3,'top'),(73,2,'top')):
            b.set(1950+r*dx,yy,631,'polished_andesite_stairs[facing='+face+',half='+half+']')
    b.fill(1948,74,631,1952,74,631,SILL)
    b.fill(1948,75,631,1952,75,631,'deepslate_tile_slab')
    b.fill(1949,68,617,1951,68,635,'gravel')
    b.fill(1947,68,635,1948,68,635,'gravel')
    for z in (619,626):
        for x in (1943,1957):
            b.set(x,68,z,'rooted_dirt')
            b.fill(x,69,z,x,73,z,'oak_log')
            for h,r in ((73,1),(74,2),(75,2),(76,1)):
                for a in range(-r,r+1):
                    for c in range(-r,r+1):
                        if abs(a)+abs(c)<=r+1 and b.get(x+a,h,z+c)in(None,'air'):
                            b.set(x+a,h,z+c,'oak_leaves[persistent=true]')


def _peak_south131(b):
    """两地样的南横房和东折小跨，留出门前一进和横向廊下。"""
    from timber import _Frame,_roof
    beam='dark_oak_log[axis=x]'
    along='spruce_log[axis=z]'
    # 地样所画南门外七格窄带，按低矮开廊推拟。旧纵廊不再伸入山脊。
    for x in range(1878,1920,6):
        gallery(b,x,69,619,x+6,619,width=5)
    b.fill(1901,69,616,1907,69,616,'polished_andesite_stairs[facing=south]')
    b.fill(1901,69,622,1907,69,622,'polished_andesite_stairs[facing=north]')
    for z in (617,621):
        b.fill(1902,70,z,1902,73,z,'air')
        b.fill(1901,74,z,1907,74,z,beam)
    # 后檐滴水与台基压边各一格。檐脚随东附室内退，不开山道。
    b.fill(1890,68,643,1918,68,643,'andesite')
    b.fill(1918,68,639,1918,68,642,'andesite')
    b.fill(1919,68,639,1930,68,639,'andesite')
    b.fill(1930,68,636,1930,68,638,'andesite')
    # 三间门朝北，留两口。西端台阶，东山续两小格，落在南岗之前。
    b.fill(1891,69,628,1917,69,642,SILL)
    b.fill(1892,69,629,1916,69,641,'spruce_planks')
    for x in (1892,1916):
        b.fill(x,70,629,x,75,641,'white_terracotta')
        b.fill(x,70,634,x,73,636,'air')
        b.fill(x,74,633,x,74,637,along)
    for z in (629,632,639,641):
        for x in (1892,1900,1908,1916):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,75,z,'stripped_spruce_log')
            b.fill(x,76,629,x,76,641,along)
        b.fill(1892,76,z,1916,76,z,beam)
    for z in (632,639):
        for x in (1896,1904,1912):
            b.fill(x-3,70,z,x+3,71,z,'spruce_planks')
            b.fill(x-3,72,z,x+3,74,z,'white_stained_glass_pane')
            b.fill(x,71,z,x,74,z,'spruce_fence')
            b.fill(x-3,75,z,x+3,75,z,beam)
            if z==632 and x!=1912:
                b.fill(x-2,70,z,x+2,73,z,'air')
                b.fill(x-2,74,z,x+2,74,z,beam)
    for x in (1896,1904):
        b.fill(x-2,69,627,x+2,69,627,'polished_andesite_stairs[facing=south]')
        b.set(x,75,630,'lantern[hanging=true]')
        b.set(x,76,630,beam)
    b.fill(1888,69,633,1891,69,637,'stone_bricks')
    b.fill(1887,69,633,1887,69,637,'polished_andesite_stairs[facing=east]')
    _roof(_Frame(b,1904,635,'s'),77,25,13,2,'juan','gray','service',(-12,-4,4,12))
    b.fill(1917,69,631,1929,69,638,'spruce_planks')
    for z in (631,638):
        b.fill(1917,70,z,1929,74,z,'white_terracotta')
        b.fill(1917,75,z,1929,75,z,beam)
        for x in (1917,1923,1929):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,74,z,'stripped_spruce_log')
        for x in (1920,1926):
            b.fill(x-1,72,z,x+1,73,z,'white_stained_glass_pane')
    b.fill(1929,70,632,1929,74,637,'white_terracotta')
    b.fill(1925,70,631,1927,73,631,'air')
    b.fill(1925,69,630,1927,69,630,'polished_andesite_stairs[facing=south]')
    _roof(_Frame(b,1923,635,'s'),76,13,9,1,'gable','gray','service',(-6,0,6))
    b.fill(1930,69,631,1938,69,631,STONE)
    b.fill(1930,70,631,1938,73,631,'white_terracotta')
    b.fill(1930,74,631,1939,74,631,'polished_deepslate_slab')


def _peak_stones131(b):
    """仅在书00004286有石纹的南坡、东肩叠石。坡脊标高取 studyG，石头朝向推拟。"""
    # 山脚与峰之间断续，垂花门以南留转身的口，夹院以南让出原南北路。
    peaks=(
        (1775,644,68,3),(1781,645,68,4),(1787,646,69,3),(1795,648,69,4),
        (1803,651,71,3),(1808,652,71,5),(1818,652,71,4),(1824,652,71,3),
        (1832,650,71,5),(1838,650,71,4),(1847,649,71,3),(1852,649,71,5),
        (1858,652,71,3),(1864,651,71,4),(1891,648,69,3),(1896,649,69,3),
        (1904,648,70,4),(1915,650,73,4),(1924,647,72,3),(1932,646,71,4),
        (1940,646,72,4),(1955,645,73,4),(1963,634,72,3),
        (1969,618,73,4),(1971,613,72,4),(1971,606,72,5),(1973,600,72,4),
        (1971,594,72,5),(1969,588,72,4),(1966,579,73,3),(1965,569,72,4))
    # 造石后自动整地会压低山脚。按冻结稿的肩部和脊部点分层放坡，
    # 高点止于助景两冈，南门留干路，东侧不到水口。
    # studyG已有的斜路南肩。保持两排路基原高，坡根同高顺势收至鞍口。
    for c,a,X in ((639,1855,1861),(640,1851,1874),(641,1850,1874),
                  (642,1849,1874),(643,1848,1874)):
        b.land(a,c,X,c,69)
    contour={}
    # 南岗沿东西起伏，夹巷南边留低鞍；东岗沿南北收束，中段绕开轩后小台。
    # 点列为实装坡心、脊顶高度和两侧每格降幅，取样自冻结稿，不作原档高程。
    def ridge(line,turn=False):
        for (x,z,h),(X,Z,H) in zip(line,line[1:]):
            for a in range(x,X):
                u=(a-x)/(X-x)
                crown=h+(H-h)*u
                axis=z+(Z-z)*u
                for c in range(round(axis)-12,round(axis)+12):
                    p,q=(c,a) if turn else (a,c)
                    if turn and not 1962<=p<=1978:continue
                    if turn and q<634 and p<=1965:continue
                    if not turn and not 644<=q<=666:continue
                    if b.get(p,68,q) is not None or b.get(p,69,q) is not None:continue
                    gradient=(.51 if c<axis else .57) if turn else (.44 if c<axis else .39)
                    edge=(p-1961 if c<axis else 1979-p) if turn else (q-643 if c<axis else 667-q)
                    y=min(round(crown-abs(c-axis)*gradient),68+edge)
                    if y>68:contour[p,q]=max(y,contour.get((p,q),68))
    ridge(((1761,656,68),(1771,656,72),(1777,657,74),(1785,656,73),
           (1796,655,73),(1809,655,74),(1818,657,73),(1831,656,73),
           (1845,655,73),(1855,654,72),(1866,652,73),(1876,653,68)))
    ridge(((1890,652,68),(1899,654,71),(1906,652,71),(1917,649,74),
           (1928,649,72),(1934,653,70),(1945,649,72),(1956,647,73),
           (1966,645,73),(1976,645,68)))
    ridge(((555,1969,68),(563,1969,73),(571,1970,73),(582,1968,74),
           (590,1970,73),(599,1972,72),(612,1970,72),(620,1969,73),
           (629,1967,73),(639,1965,73),(644,1967,72)),True)
    # 按等高短段合并，避免把断续两列山石连成直墙。
    for a,c in sorted(contour):
        h=contour[a,c]
        if contour.get((a-1,c))==h:continue
        k=a
        while contour.get((k+1,c))==h:k+=1
        b.land(a,c,k,c,h)
    for x,z,bed,h in peaks:
        # 原地高程向外逐格收坡，根部不用下插砖柱。
        # 随坡换向。侧石低于主峰，阶根尽量从裸石渐变到草坡。
        direction=-1 if (x+z)%3 else 1
        across=-1 if x>1960 else 1
        for dx,dz,dh in ((0,0,0),(1,0,-1),(-1,1,-1),(1,-1,-1),(-2,1,-2),
                         (2,-1,-2),(-1,0,-2),(0,1,-2),(0,-1,-2),(2,0,-2)):
            a,c=x+dx*direction,z+dz*across
            root=max(68,min(bed,contour.get((a,c),68)),bed+min(0,dh+int(abs(dx)+abs(dz)==1)))
            b.land(a,c,a,c,root)
            for k in range(root-bed+1,h+dh+1):
                b.set(a,bed+k,c,('tuff','andesite','stone','mossy_cobblestone')[(a+2*c+k//3)%4])
        b.set(x+direction,bed+h,z,'andesite_slab')
        if h>=4:
            a,c=x+direction,z+across
            b.land(a,c,a,c,max(68,bed-2))
            b.fill(a,max(69,bed-1),c,a,bed+h-2,c,'tuff')
        if bed>=70:
            for dx,dz in ((2,1),(-2,0),(0,2),(1,-2)):
                a,c=x+direction*dx,z+across*dz
                b.land(a,c,a,c,max(68,bed-3))
                b.fill(a,max(69,bed-2),c,a,bed-1,c,'andesite')


def _peak_return131(b):
    """北廊南侧四格，东头往南转，北檐夹道与南边旧路不占。"""
    from timber import _Frame,_roof
    beam='dark_oak_log[axis=x]'
    tie='spruce_log[axis=z]'
    b.fill(1851,69,549,1879,69,555,SILL)
    b.fill(1852,69,550,1878,69,554,'spruce_planks')
    for z in (549,555):
        b.fill(1851,75,z,1879,75,z,beam)
        for x in (1851,1858,1865,1872,1879):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,74,z,'stripped_oak_log')
            b.fill(x,75,549,x,75,555,tie)
        for j,x in enumerate((1851,1858,1865,1872)):
            if z==549 or j in (0,2):
                b.fill(x+1,70,z,x+6,71,z,'spruce_planks')
                b.fill(x+1,72,z,x+6,73,z,'white_stained_glass_pane')
            b.fill(x+1,74,z,x+6,74,z,beam)
    b.fill(1851,70,550,1851,74,554,'white_terracotta')
    b.fill(1879,70,550,1879,74,554,'white_terracotta')
    # 面南开口，东端与原横廊相交。东下短折不增题名。
    b.fill(1860,69,556,1863,69,556,'polished_andesite_stairs[facing=north]')
    b.fill(1860,69,558,1863,69,558,'polished_andesite_stairs[facing=south]')
    b.fill(1872,69,556,1879,69,558,'spruce_planks')
    for x in (1872,1879):
        b.fill(x,70,556,x,71,558,'spruce_planks')
        b.fill(x,72,556,x,73,558,'white_stained_glass_pane')
        b.fill(x,74,556,x,74,559,tie)
        b.fill(x,70,559,x,74,559,'stripped_oak_log')
    b.fill(1872,74,559,1879,74,559,beam)
    _roof(_Frame(b,1876,557,'w'),75,5,7,1,'juan','gray','service',(-2,2))
    _roof(_Frame(b,1865,552,'s'),76,29,7,1,'juan','gray','service',(-14,-7,0,7,14))


def _peak_north_court(b):
    """图63北三间。西山接长廊，庭前三折回到东次间檐下，南北各出一廊。"""
    from timber import _Frame,_roof
    # 夹院北口至北三间的旧铺地继续可走。图中上方沿山长廊移到山墙。
    b.fill(1839,69,559,1882,69,562,SILL)
    b.fill(1839,69,560,1882,69,561,'stone_bricks')
    gallery(b,1836,69,546,1836,548,width=5)
    gallery(b,1836,69,546,1891,546,width=5)
    for z in (546,551,556):
        gallery(b,1882,69,z,1882,z+5,width=5)
    for x in (1882,1898):
        gallery(b,x,69,561,x+16,561,width=5)
    for z in (553,557):
        gallery(b,1914,69,z,1914,z+4,width=5)
    # 东肩的廊头承在檐下横枋，撤去额外落在次间内的端柱。
    b.fill(1912,70,553,1912,73,553,'air')
    b.fill(1909,74,553,1915,74,553,'dark_oak_log[axis=x]')
    b.fill(1912,75,553,1915,75,553,'spruce_log[axis=x]')
    b.fill(1904,69,564,1906,69,564,'polished_andesite_stairs[facing=north]')
    b.fill(1895,69,555,1897,69,558,SILL)
    b.fill(1902,68,556,1906,68,557,'gravel')
    b.fill(1902,69,555,1906,69,555,'polished_andesite_stairs[facing=north]')
    b.fill(1902,69,558,1906,69,558,'polished_andesite_stairs[facing=south]')
    b.fill(1901,69,533,1907,69,537,SILL)
    b.fill(1902,69,533,1906,69,537,'stone_bricks')
    b.fill(1901,69,532,1907,69,532,'polished_andesite_stairs[facing=south]')
    # 仅依双线、三段面阔定柱列和前后廊。窗扇、灰瓦卷棚及前檐西端通口为推拟。
    b.fill(1891,69,538,1917,69,554,SILL)
    b.fill(1892,69,539,1916,69,553,'smooth_stone')
    b.fill(1893,69,543,1915,69,549,'spruce_planks')
    cols=(1892,1900,1908,1916)
    for x in (1892,1916):
        b.fill(x,70,542,x,75,550,'white_terracotta')
        b.fill(x,70,542,x,70,550,STONE)
    # 西山短接头比长廊略宽，低檐接在山墙外，不把廊脊送入室内。
    b.fill(1888,69,543,1891,69,549,SILL)
    for z in (543,549):
        b.fill(1888,74,z,1891,74,z,'spruce_log[axis=x]')
        b.fill(1888,75,z,1891,75,z,'deepslate_tiles')
        b.fill(1888,75,z+(1 if z>546 else -1),1891,75,z+(1 if z>546 else -1),'deepslate_tile_slab')
        b.set(1888,70,z,'smooth_stone')
        b.fill(1888,71,z,1888,73,z,'stripped_oak_log')
    b.fill(1892,70,545,1892,73,547,'air')
    b.fill(1892,74,544,1892,74,548,'dark_oak_log[axis=z]')
    for z,outer in ((542,539),(550,553)):
        b.fill(1892,76,z,1916,76,z,'dark_oak_log[axis=x]')
        b.fill(1892,76,outer,1916,76,outer,GREEN)
        for x in cols:
            for v in (z,outer):
                b.set(x,70,v,'smooth_stone')
                b.fill(x,71,v,x,75,v,'stripped_mangrove_log')
        for mid in (1896,1904,1912):
            b.fill(mid-3,75,z,mid+3,75,z,'spruce_log[axis=x]')
            if mid==1904 or (mid==1896 and z==550):
                for x in (mid-3,mid+3):
                    b.fill(x,70,z,x,72,z,'spruce_planks')
                    b.fill(x,73,z,x,74,z,'dark_oak_fence')
                b.fill(mid-2,74,z,mid+2,74,z,'dark_oak_log[axis=x]')
            else:
                b.fill(mid-3,70,z,mid+3,70,z,STONE)
                b.fill(mid-3,71,z,mid+3,71,z,'spruce_log[axis=x]')
                b.fill(mid-3,72,z,mid+3,74,z,'white_stained_glass_pane')
                for x in (mid-2,mid,mid+2):
                    b.fill(x,72,z,x,74,z,'dark_oak_fence')
        b.set(1904,75,outer,'lantern[hanging=true]')
    for x in cols:
        b.fill(x,76,539,x,76,553,'dark_oak_log[axis=z]')
    _roof(_Frame(b,1904,546,'s'),77,25,15,2,'juan','gray','garden',(-12,-4,4,12))


def _peak_waterhall129(b):
    """图24与样039-1。横十三间，纵七间共用转角，原桥四排架不挪。"""
    from timber import _Frame, _roof
    cols=(1882,1889,1896,1901,1907,1912,1916,1921,1926,1931,1936,1941,1946,1950)
    # 按水岸最窄处收东梢。槛内朝南，北廊隔栏看水，西端罩住旧桥后两条进院路。
    b.land(1880,503,1951,518)
    # 新挑檐的投影会抬高桥东土踏。锁定旧肩石外的低带，保留来路原走高。
    for z,a,c in ((493,1891,1891),(494,1891,1892),(495,1891,1893),
                  (496,1892,1894),(497,1894,1903),(498,1903,1907),(499,1906,1907)):
        b.land(a,z,c,z,67)
    for x in range(1881,1952):
        for z in range(503,518):
            if b.get(x,68,z) is None:
                b.set(x,68,z,SILL if x in (1881,1951) or z in (503,517) else
                      'spruce_planks' if 507<z<513 else 'smooth_stone')
    for x in cols:
        for z in (504,507,513,516):
            b.set(x,69,z,SILL)
            b.fill(x,70,z,x,75,z,'stripped_mangrove_log')
        b.fill(x,76,503,x,76,517,'dark_oak_log[axis=z]')
    for z in (504,507,513,516):
        b.fill(1882,75,z,1950,75,z,'stripped_spruce_log[axis=x]')
    for x in (1882,1950):
        b.fill(x,69,508,x,74,512,'white_terracotta')
        b.fill(x,69,508,x,69,512,STONE)
    for j,(left,right) in enumerate(zip(cols,cols[1:])):
        a,c=left+1,right-1
        mid=(a+c)//2
        if j:
            b.fill(a,69,504,c,69,504,'spruce_fence')
        for z in (507,513):
            b.fill(a,74,z,c,74,z,'dark_oak_log[axis=x]')
            if j in (0,1,3,7,8,11):
                # 桥南和北房门前通道均维持原净宽。
                if j>=7:
                    for x in (a,c):b.fill(x,69,z,x,73,z,'spruce_trapdoor[open=true,facing=south]')
            else:
                b.fill(a,69,z,c,69,z,STONE)
                b.fill(a,70,z,c,70,z,'spruce_log[axis=x]')
                b.fill(a,71,z,c,73,z,'white_stained_glass_pane')
                b.fill(mid,71,z,mid,73,z,'dark_oak_fence')
        if j in (1,3,6,8,11):
            b.set(mid,74,516,'lantern[hanging=true]')
    _roof(_Frame(b,1916,510,'s'),77,69,13,2,'juan','gray','study',tuple(x-1916 for x in cols))
    # 北面旧架 z474、479、485、490 → 岸架496、501 → 转角507、516。
    # 露坡之上续轻檐，不在原桥水下加墩。侧肩原低踏口可从两架之间进出。
    for z in (497,501):
        for x in (1883,1889):
            b.fill(x,69,z,x,75,z,'stripped_oak_log')
        b.fill(1883,76,z,1889,76,z,'stripped_oak_log[axis=x]')
    for z in range(492,507):
        for x in range(1882,1891):
            dx=x-1886
            y=77+(4-abs(dx))//2
            if z<502 or b.get(x,y,z) is None:
                b.set(x,y,z,'spruce_planks' if dx%2 else 'spruce_slab')
        for x in (1883,1889):
            b.fill(x,76,z,x,76,z,'stripped_spruce_log[axis=z]')
    # 短台以南小路到北房踏步，沿用原来斜甬路的铺石。
    b.land(1902,518,1906,531)
    for x in range(1902,1907):
        for z in range(518,532):
            if b.get(x,68,z) is None:b.set(x,68,z,'gravel' if x%2 else 'andesite')


def _peak_arc129(b):
    """东院弧墙，方形双界只取矮方台。园墙缺口依现路推拟。"""
    # 沿原东北土冈逐段起伏。东房山面以东才接墙，不给廊柱再穿墙。
    trace=[(1917,542),(1942,542),(1942,543),(1950,543),
           (1950,556),(1953,556),(1953,564),(1955,564),(1955,578),
           (1951,578),(1951,583),(1947,583),(1947,588),(1940,588)]
    for (x,z),(X,Z) in zip(trace,trace[1:]):
        for a in range(min(x,X),max(x,X)+1):
            for c in range(min(z,Z),max(z,Z)+1):
                if a==1950 and 544<=c<=555:continue
                h=68+int(c==542 and 1935<=a<=1942 or c==543 and 1942<=a<=1945)
                if a>=1918:b.land(a,c,a,c,h)
                for y in range(h+1,h+6):
                    if b.get(a,y,c) is None:
                        b.set(a,y,c,STONE if y==h+1 else 'polished_deepslate' if y==h+5 else 'white_terracotta')
    # 偏房檐柱在1938，1939已有台沿和枋，填枋以下三格。
    b.fill(1939,70,588,1939,72,588,'white_terracotta')
    for z in (544,555):
        b.fill(1950,69,z,1950,74,z,'stripped_spruce_log')
    b.fill(1950,74,544,1950,74,556,'dark_oak_log[axis=z]')
    for i in range(-2,3):
        b.fill(1950+i,75+int(i==0),543,1950+i,75+int(i==0),557,
               'polished_deepslate' if not i else 'polished_deepslate_slab' if abs(i)==2 else 'deepslate_bricks')
        if not i:b.fill(1950,75,543,1950,75,557,'dark_oak_log[axis=z]')
    # 北房东侧的同心方框没有柱分与门线，保留双重口沿，中央露天。
    b.land(1921,546,1932,555)
    b.fill(1922,68,547,1930,68,555,'smooth_stone')
    b.fill(1923,68,548,1929,68,554,SILL)
    b.fill(1924,68,549,1928,68,553,'gravel')
    for x,z,h,r in ((1935,547,5,1),(1945,564,5,1),(1949,560,4,1),(1946,580,5,1)):
        b.land(x-3,z-3,x+3,z+3)
        _rock(b,x/4+64,z/4+288,h,r)
    # 图24北房西侧短横框，两线南下。取短顶门、夹道和折墙，西侧回廊两柱之间下平桥。
    b.land(1873,517,1881,543)
    b.land(1879,518,1925,520)
    for x in range(1875,1878):
        for z in range(518,543):
            if b.get(x,68,z) is None:b.set(x,68,z,'gravel' if x==1876 else 'andesite')
    for x in (1873,1879):
        for z in range(532,544):
            b.fill(x,69,z,x,73,z,'white_terracotta')
            b.set(x,69,z,STONE)
            b.set(x,73,z,'polished_deepslate')
        b.fill(x,69,532,x,73,532,'stripped_spruce_log')
    b.fill(1879,69,539,1890,72,539,'white_terracotta')
    b.fill(1879,69,539,1890,69,539,STONE)
    b.fill(1879,73,539,1890,73,539,'polished_deepslate')
    b.fill(1891,70,539,1891,72,539,'white_terracotta')
    b.set(1891,73,539,'polished_deepslate')
    b.fill(1873,75,532,1879,75,532,'spruce_log[axis=x]')
    b.fill(1873,74,532,1879,74,532,'dark_oak_log[axis=x]')
    for z in range(530,535):
        h=76 if z==532 else 75
        b.fill(1872,h,z,1880,h,z,'polished_deepslate_slab' if abs(z-532)==2 else 'polished_deepslate')
    b.fill(1875,69,543,1877,69,543,'polished_andesite_slab')
    b.fill(1789,69,561,1789,69,563,'polished_andesite_slab')
    b.fill(1763,68,561,1788,68,563,'gravel')
    for x in range(1765,1789,4):
        b.set(x,68,562,'andesite')


def _peak_changqing129(b):
    """西厅北长青洲。岸线由样039-1的上宽下尖转成世界坐标，留四面水。"""
    # 两端与中段深浅不同。老桥西侧水汊和旧廊脚山石均不改。
    knots=((1750,513,520),(1754,504,532),(1758,500,533),(1769,500,533),
           (1776,503,531),(1786,505,529),(1795,506,528),(1805,505,527),
           (1812,506,525),(1820,509,526),(1836,508,523),(1845,511,521),
           (1851,515,518))
    for (a,f,g),(c,F,G) in zip(knots,knots[1:]):
        for x in range(a,c):
            p=(x-a)/(c-a)
            lo=round(f+p*(F-f))
            hi=round(g+p*(G-g))
            edge=min(x-1750,1850-x)
            b.land(x,lo,x,hi,66)
            if edge>=1:b.land(x,lo+1,x,hi-1,67)
            if edge>=3 and hi-lo>=6:b.land(x,lo+3,x,hi-3,68)
    # 踏脚在洲宽端。平桥只枕两岸，双排木桩各在板边，板下保留通水。
    b.water(1759,534,1769,547)
    for x in range(1760,1769):
        b.land(x,530,x,533,67)
        b.land(x,548,x,554,67)
    b.land(1761,529,1767,533)
    b.land(1761,548,1767,554)
    for z in (533,548):
        b.fill(1761,66,z,1767,67,z,'tuff')
        b.fill(1761,68,z,1767,68,z,SILL)
    b.fill(1762,68,534,1766,68,547,'spruce_planks')
    for x in (1762,1766):
        b.fill(x,67,534,x,67,547,'dark_oak_log[axis=z]')
        b.fill(x,69,533,x,69,548,'spruce_fence')
        for z in (533,538,543,548):
            if z in (538,543):
                b.fill(x,64,z,x,66,z,'dark_oak_log')
                b.fill(1762,67,z,1766,67,z,'stripped_spruce_log[axis=x]')
            b.set(x,69,z,'stripped_spruce_log')
            b.set(x,70,z,'spruce_slab')
    # 桥外只铺短路。洲上松石相间，东端峰石给一面石壁，不仿刻御笔。
    for z in range(549,572):
        for x in range(1763,1766):
            if b.get(x,68,z) is None:b.set(x,68,z,'gravel' if x==1764 or (x+z)%3 else 'andesite')
    for x in range(1766,1784):
        for z in range(569,572):
            if b.get(x,68,z) is None:b.set(x,68,z,'gravel' if z==570 or (x-z)%3 else 'andesite')
    for z in range(572,590):
        for x in range(1781,1784):
            if b.get(x,68,z) is None:b.set(x,68,z,'gravel' if x==1782 or z%3 else 'andesite')
    for x,z,h,r in ((1758,514,6,2),(1771,508,5,2),(1777,524,7,2),
                    (1792,511,4,1),(1807,521,5,1),(1821,515,6,1),(1837,516,10,2)):
        _rock(b,x/4+64,z/4+288,h,r)
    for y in range(69,78):
        a=int(y>74)
        b.fill(1834+a,y,515,1837,y,518-a,'stone' if y<77 else 'andesite')
    for x,z in ((1757,521),(1766,506),(1777,511),(1787,523),(1799,513),
                (1815,520),(1828,513),(1841,517)):
        _tree(b,x/4+64,z/4+288,'pine')


def _kuanglu152(b):
    """小匡庐在长青洲隔河西山。依 YSL142-0007 表现放水一刻，不作山内机件。"""
    # 自西向东。每级末缘上部以透色水帘收口，帘下真水与下池等高互通。
    # 主槽转过两折，石趾分流。下池只退旧岸土，原河最西一列水也不占。
    run=((78,522,523),(78,521,523),(78,520,522),
         (76,519,520),(76,518,520),(76,519,521),
         (74,520,522),(74,521,523),(74,522,523),
         (72,522,524),(72,521,524),(70,520,526),
         (70,520,526),(68,520,526),(68,520,526))
    bed={}
    for i,(y,a,c) in enumerate(run):
        down=run[i+1][0] if i+1<len(run) else 65
        base=run[i+2][0] if i+2<len(run) else 65
        for z in range(a,c+1):
            if (i>=13 and z%2) or (i==12 and z in (521,525)):continue
            bed[1704+i,z]=base,down,y
    for x,z0,z1 in ((1719,520,526),(1720,520,522),(1721,520,520)):
        for z in range(z0,z1+1):bed[x,z]=65,65,65
    # 立面朝东，隔水西看。两侧高低错列。鹿角引水的短支槽，水源藏在出水石唇内。
    deer=((1705,525,1,78),(1710,528,1,74),(1710,517,-1,74),(1715,518,-1,70))
    for x,z,s,h in deer:
        v=z-s
        while (x,v) not in bed:
            bed[x,v]=(h,h,h)
            v-=s
    # 石根依岸坡内收。折屏、齿峰、脚石分别起伏，鹿下留小级。
    rock={}
    ribs=((1703,521,4,5,80),(1705,517,4,4,81),(1707,514,4,4,79),
          (1708,511,3,4,75),(1711,511,4,3,76),(1715,512,3,4,75),
          (1718,510,3,3,73),(1702,526,4,4,80),(1705,530,5,5,77),
          (1707,534,4,4,73),(1709,525,4,3,78),(1712,524,3,2,76),
          (1711,529,4,4,74),(1713,532,3,4,72),(1715,528,2,4,70),
          (1712,518,4,4,75),(1716,516,3,3,73),(1718,514,3,3,71),
          (1716,532,2,3,69),(1717,521,2,3,69),(1718,518,2,2,69),
          (1717,529,1,2,68),(1719,517,2,2,68),(1714,535,2,2,69))
    for a,c,rx,rz,h in ribs:
        for x in range(a-rx,a+rx+1):
            for z in range(c-rz,c+rz+1):
                d=((x-a)/rx)**2+((z-c)/rz)**2
                if d>1 or (x>=1718 and z>=527):continue
                r=(x*7+z*13+x*z)%9
                peak=h-round((h-68)*d*.82)-r//4
                rock[x,z]=max(peak,rock.get((x,z),0))
    for (x,z),(base,down,y) in bed.items():
        for a,c in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if (a,c) not in bed and down>65:
                rock[a,c]=max(down,rock.get((a,c),0))
    for x,z,s,h in deer:
        for v in range(3):
            rock[x,z+s*v]=h
            rock[x+1,z+s*v]=min(h-1,rock.get((x+1,z+s*v),h-1))
    for p,(base,down,y) in bed.items():rock[p]=base-1
    for (x,z),h in rock.items():
        # 土中立根至64，防近岸石趾被当作建筑台基自动补岸。
        b.fill(x,64,z,x,h,z,'tuff')
        for y in range(max(65,h-6),h+1):
            stone=('andesite','stone','tuff','cobblestone','andesite',
                   'tuff','stone','mossy_cobblestone')[(13*x+z*3+y//2+x*z)%8]
            b.set(x,y,z,stone)
        if (x,z) not in bed and (7*x+5*z)%11<3 and h>68:
            b.set(x,h+1,z,'andesite_slab')
    for (x,z),(base,down,y) in bed.items():
        b.fill(x,base,z,x,down,z,'water')
        for j in range(down+1,y+1):
            froth=(x,z) in ((1706,521),(1709,520),(1712,522),(1714,524),(1716,523),(1718,522))
            b.set(x,j,z,'white_stained_glass' if froth else 'light_blue_stained_glass')
        if y==65:
            b.set(x,64,z,'gravel' if (x+z)%3 else 'andesite')
            b.fill(x,66,z,x,68,z,'cave_air')

    # 赭色鹿身、陶块上的枯枝分角和细水线标出四个出水位。
    for x,z,s,h in deer:
        face='north' if s==1 else 'south'
        for v in (z,z+2*s):b.set(x,h+1,v,'mud_brick_wall')
        b.set(x,h+1,z+s,'air')
        b.set(x,h+2,z+s,'waxed_cut_copper')
        b.set(x,h+2,z+2*s,'waxed_cut_copper_stairs[facing='+face+',half=top]')
        b.set(x,h+2,z,'granite_wall')
        b.set(x,h+3,z,'brown_terracotta')
        b.set(x,h+4,z,'dead_bush')
        b.set(x+1,h+3,z,'polished_blackstone_button[face=wall,facing=east]')
        b.set(x+1,h+2,z+s,'birch_button[face=wall,facing=east]')
        b.set(x,h+3,z-s,'waxed_cut_copper_slab[type=top]')
        b.set(x,h+4,z-s,'light_blue_stained_glass_pane')
        b.fill(x,h+1,z-2*s,x,h+4,z-2*s,'light_blue_stained_glass_pane')


def _west_peak(b):
    # 西峰秀色临河敞厅东向，隔庭与含韵斋西抱厦相对。
    _land(b,502,427,550,446)
    _walk(b,(505,439),(514,439),(523,439),(533,439),(540,439))
    _walk(b,(539,419),(539,450))
    # 西厅与西抱厦之间接一段碎石甬道，旧南边地坪仍可绕行。
    _walk(b,(508.25,435.5),(510.25,435.5),mat='gravel')
    _peak_bridge(b)
    _walk(b,(537,395),(535.5,401),(535.5,405.25))
    _walk(b,(535.5,411.75),(535.5,416),(539,419))
    _gallery(b,(512,430.5),(512,425),(523,425),(523,430.5))
    _peak_mouths(b)
    _gallery(b,(523,440.5),(523,443))
    _gallery(b,(512,443),(512,440.5))
    _peak_front(b)
    _peak_north_court(b)
    # 圆门居中，接廊在门两侧落柱，留出下阶。
    _gallery(b,(523,443),(526.5,443),(528.5,443),(532.75,443))
    _peak_open(b)
    _hanyun(b)
    _peak_gate(b)
    _peak_east_court(b)
    _peak_side_lane(b)
    _peak_west_wing(b)
    _peak_main131(b)
    _peak_zide131(b)
    _peak_south131(b)
    _peak_river_steps131(b)
    _peak_return131(b)
    _peak_stones131(b)
    for i in range(6):
        a,c=P(510+i*3,423-(i%2))
        b.fill(a-5,61,c-5,a+5,68,c+5,'tuff')
        _rock(b,510+i*3,423-(i%2),8+i,4)
    for u,v in ((509,434),(513,447),(524,446),(546,421),(551,431)):
        _tree(b,u,v,'flower')
    _hanyun_spring(b)
    _peak_waterhall129(b)
    _peak_arc129(b)
    _peak_changqing129(b)
    _kuanglu152(b)
    _mark(b,'西峰秀色',509.5,439)


def _fish_board(b,x,y,z,text,facing='s'):
    """原匾文，整枋背。坐标取匾背中心。"""
    from timber import _Frame
    from zones.qichun import lintel

    class Tablet(_Frame):
        def set(self,u,h,v,material):
            self.s(u,h,v,material)

        def fill(self,u,h,v,U,H,V,material):
            self.f(u,h,v,U,H,V,material)

        def plaque(self,u,h,v,words,facing):
            a,c=self.pt(u,v)
            self.b.plaque(a,h,c,words,facing=self.dirs[0])

    lintel(Tablet(b,x,z,facing),0,y,0,text)


def _fish_pinnacle(b,x,z):
    """四十景绢本、朱墨套印本。四脊上收，方座、束颈、扁圆宝顶。"""
    from timber import _Frame
    # 正面檐宽约为上柱宽的五分之六。中心留五格见方承宝顶。
    for i in range(-17,18):
        for j in range(-17,18):
            d=max(abs(i),abs(j))
            if d<3:continue
            e=abs(abs(i)-abs(j))
            a=17-d
            s=round(.50*a+.07*a*a+max(0,3-e)*max(0,d-12)/5)
            y=92+s//2
            c=x+i;v=z+j
            b.fill(c,y-1,v,c,y-1,v,'deepslate_tiles')
            b.set(c,y,v,'deepslate_tiles' if s%2 else 'deepslate_tile_slab')
            if e==0:
                b.set(c,y,v,'polished_deepslate')
                b.set(c,y+1,v,'polished_andesite_slab')
                b.set(c,y-2,v,'dark_oak_planks')
    # 四隅短柱落在原有梁架交点。上层内檐无确切分室图。
    for face in 'swne':
        t=_Frame(b,x,z,face)
        for i in (-11,-4,4,11):
            t.f(i,91,14,i,91,16,t.beam('dark_oak_log',1))
        for i in (-4,4):
            t.f(i,92,4,i,94,4,'stripped_dark_oak_log')
            t.f(i,94,4,i,94,8,t.beam('dark_oak_log',1))
            t.f(i,95,4,i,98,4,'stripped_dark_oak_log')
        t.f(-4,98,4,4,98,4,t.beam('dark_oak_log'))
    b.fill(x-2,100,z-2,x+2,102,z+2,'deepslate_tiles')
    b.fill(x-2,103,z-2,x+2,103,z+2,'polished_andesite')
    b.fill(x-2,104,z-2,x+2,104,z+2,'polished_andesite_slab')
    b.fill(x-1,104,z-1,x+1,104,z+1,'smooth_stone')
    b.set(x,105,z,'polished_andesite')
    for i in range(-2,3):
        for j in range(-2,3):
            d=abs(i)+abs(j)
            if d>2:continue
            m='polished_andesite_slab[type=top]' if d==2 else 'smooth_stone'
            b.set(x+i,106,z+j,m)
            if d<=1:b.set(x+i,107,z+j,'smooth_stone_slab')


def _fish_tower(b,x,z):
    """045-1。方楼两层都作周匝檐廊，朱柱内退隔扇，楼上每面少两个尽间。"""
    from timber import _Frame,_shell,_steps
    post='stripped_mangrove_log'
    b.fill(x-21,69,z-21,x+21,69,z+21,STONE)
    b.fill(x-21,70,z-21,x+21,70,z+21,'smooth_stone')
    b.fill(x-20,70,z-20,x+20,70,z+20,SILL)
    b.fill(x-17,70,z-17,x+17,70,z+17,'spruce_planks')
    _steps(_Frame(b,x,z,'s'),-20,20,-20,20,71,2,3)
    for i in (22,23):
        if i==22:b.fill(x+i,69,z-2,x+i,69,z+2,STONE)
        b.fill(x+i,92-i,z-2,x+i,92-i,z+2,'stone_brick_stairs[facing=west]')

    # 东面阶前留浅色条石收口。样图东侧水口以内仍留实岸，
    # 平台与草岸的搭接属通行推定，不据此另称船埠。
    b.fill(x+24,68,z-2,x+26,68,z+2,SILL)
    b.fill(x+23,65,z-2,x+26,67,z-2,STONE)
    b.fill(x+24,68,z+3,x+26,68,z+7,'grass_block')
    # 绢本所见灰瓦四隅翘起。下层只做披檐，腰部连续的红枋和压边托出平座。
    for u,y,v,mat,under in _shell(41,41,3,'hip','gray')[0]:
        if max(abs(u),abs(v))<=15:continue
        b.set(x+u,78+y,z+v,mat)
        if under:b.set(x+u,77+y,z+v,under)
    b.fill(x-15,80,z-15,x+15,80,z+15,RED)
    b.fill(x-15,81,z-15,x+15,81,z+15,GREEN)
    b.fill(x-15,82,z-15,x+15,82,z+15,RED)
    b.fill(x-15,83,z-15,x+15,83,z+15,'smooth_stone')
    b.fill(x-14,83,z-14,x+14,83,z+14,'spruce_planks')
    _fish_pinnacle(b,x,z)

    for face in 'swne':
        t=_Frame(b,x,z,face)
        # 内外两道柱线。下层面阔五间，外端各一短廊宽。二层三间，四周设栏。
        for F,E,r,wall0,cols in ((71,78,20,17,(-17,-11,-4,4,11,17)),(84,91,14,11,(-11,-4,4,11))):
            t.f(-r,E,r,r,E,r,GREEN)
            t.f(-wall0,E,wall0,wall0,E,wall0,t.beam('dark_oak_log'))
            for u in (-r,*cols,r):
                t.s(u,F,r,'smooth_stone')
                t.f(u,F+1,r,u,E-2,r,post)
                t.s(u,E-1,r,'blue_terracotta')
                for j in (-1,1):
                    if abs(u+j)<r:
                        t.s(u+j,E-1,r,t.stairs('warped',1 if j>0 else 3,True))
            for u in cols:
                t.f(u,F,wall0,u,E-1,wall0,post)
                t.f(u,E-1,wall0+1,u,E-1,r-1,t.beam('dark_oak_log',1))
                t.s(u,E-2,r-1,t.stairs('dark_oak',0,True))
            for u in range(-r+1,r):
                if u in cols:continue
                if F==84 or abs(u)>3:
                    # 东南角下檐接转折廊。西面只开内扇，外栏临水不断。
                    if F==84 or not (face=='e' and u<-17):
                        t.s(u,F,r,'mangrove_fence')
                if face=='w' and F==71 and abs(u)<=3:t.s(u,F,r,'mangrove_fence')
                if u%4==0 and abs(u)>3:t.s(u,E,r,'cyan_terracotta')
            for i,j in zip(cols,cols[1:]):
                # 槛窗与隔扇同平面。明间留门，两边各留一扇折收。
                t.f(i+1,E-1,wall0,j-1,E-1,wall0,RED)
                door=i<0<j
                for u in range(i+1,j):
                    if door and abs(u)<=2:continue
                    edge=u in (i+1,j-1)
                    if not door and F==84:
                        # 上层低槛卷扇。每边仍在次间中部留对开的两格，窗旁半开格心参绢本。
                        t.s(u,F,wall0,t.beam('mangrove_log'))
                        if edge:
                            t.f(u,F+1,wall0,u,F+3,wall0,'birch_fence')
                            t.s(u,F+4,wall0,'mangrove_planks')
                        else:
                            if abs(u) in (6,9):
                                t.f(u,F+1,wall0,u,F+3,wall0,'white_stained_glass_pane')
                                t.s(u,F+2,wall0,t.beam('stripped_warped_stem'))
                            t.s(u,F+4,wall0,'birch_fence')
                        t.s(u,E-2,wall0,t.beam('mangrove_log'))
                        continue
                    t.f(u,F,wall0,u,F+1,wall0,RED if door else 'stone_bricks')
                    t.f(u,F+2,wall0,u,E-3,wall0,'dark_oak_fence' if edge else 'white_stained_glass_pane')
                    t.s(u,E-2,wall0,t.beam('mangrove_log'))
                if not door:
                    if F==71:t.f(i+1,F+1,wall0,j-1,F+1,wall0,t.beam('dark_oak_log'))
                    t.s((i+j)//2,E-1,wall0,'cut_sandstone')
            # 绢本二十五。下层格扇有横向抹头，前廊红边内见青色小格。
            # 卷帘从檐枋外侧挂起，两道浅带止于额背两旁，东南转折口不设栏。
            if F==71:
                for l,h in zip(cols,cols[1:]):
                    if l<0<h:continue
                    for i in range(l+1,h):
                        if l+1<i<h-1:
                            t.s(i,74,wall0,t.beam('stripped_warped_stem'))
                        if face=='s':
                            t.s(i,71,r,'warped_fence')
                            t.s(i,72,r,'mangrove_trapdoor[half=bottom,facing=south,open=false]')
                            t.s(i,77,r+1,('birch' if i in (l+2,h-2) else 'warped')+'_slab[type=top]')
        t.f(-14,79,14,14,79,14,GREEN)
        # 绢本腰部由下而上见青枋、一排承托、朱色盘边、浅色板沿。
        # 承托按正面可辨的八攒分配。边角两向共用；不照图臆绘每道纹样。
        for i in (-14,-10,-6,-2,2,6,10,14):
            t.s(i,79,15,t.stairs('warped',2,True))
            t.s(i,80,16,t.stairs('dark_oak',2,True))
            t.s(i,81,16,'cyan_terracotta')
            for j in (-1,1):
                t.s(i+j,81,16,t.stairs('warped',1 if j>0 else 3,True))
            t.s(i,82,16,'chiseled_sandstone')
        for i in range(-16,17):
            if abs(i)%4!=2:t.s(i,82,16,RED)
            t.s(i,83,16,'smooth_stone_slab')
            if abs(i) not in (4,11,14):
                t.s(i,91,14,'blue_terracotta' if i%2 else GREEN)
        # 上檐外列枋联四角，朱柱之间用较浅的连楣。
        t.f(-14,90,15,14,90,15,t.beam('stripped_warped_stem'))
        for i in (-8,0,8):
            t.f(i-1,90,15,i+1,90,15,'blue_terracotta')
            t.s(i,90,15,'chiseled_sandstone')
        for i in (-14,-11,-4,4,11,14):
            t.s(i,90,15,t.stairs('warped',2,True))
            t.s(i,91,15,GREEN)
            t.s(i,91,16,t.stairs('dark_oak',2,True))
        for i in (-11,-4,4,11):
            t.s(i,91,13,t.beam('dark_oak_log',1))
            t.f(i,91,11,i,91,12,t.beam('dark_oak_log',1))

    # 内圈上下柱承重。中路纵向让出，东次间供一跑上楼梯。
    for i in (-11,-4,4,11):
        for j in (-11,11):
            b.set(x+i,71,z+j,'smooth_stone')
            b.fill(x+i,72,z+j,x+i,78,z+j,post)
        b.fill(x+i,79,z-14,x+i,79,z+14,'dark_oak_log[axis=z]')
        b.fill(x+i,91,z-11,x+i,91,z+11,'dark_oak_log[axis=z]')
    for j in (-11,0,11):
        b.fill(x-14,79,z+j,x+14,79,z+j,'dark_oak_log[axis=x]')
        b.fill(x-11,91,z+j,x+11,91,z+j,'dark_oak_log[axis=x]')
    for j in (-11,11):
        b.fill(x-11,78,z+j,x+11,78,z+j,GREEN)
        b.fill(x-11,90,z+j,x+11,90,z+j,GREEN)
    for i,j,y in ((-10,0,78),(11,10,78),(-4,-4,78),(4,-4,78),(0,11,77),(-4,0,90),(4,0,90)):
        b.set(x+i,y,z+j,'lantern[hanging=true]')

    for u in (-7,7):
        b.set(x+u,77,z+20,'lantern[hanging=true]')
        b.set(x+u,90,z+14,'lantern[hanging=true]')

    # 乾隆四十二年八月初二行文称殿内三屏风，屏上悬「妙理清机」。
    # 宽屏居中、两翼微收，北门由屏后进，屏风与楼梯的净距为推定。
    for j in (-1,0,1):
        a,c=x+6*j,z-9+abs(j)
        b.fill(a-2,71,c,a+2,76,c,OAK)
        b.fill(a-1,72,c,a+1,75,c,'smooth_sandstone')
        for i in (-2,2):
            b.fill(a+i,71,c-1,a+i,71,c+1,'dark_oak_planks')
            b.fill(a+i,72,c,a+i,76,c,post)
        b.set(a,73,c,'cyan_terracotta')
    _fish_board(b,x,76,z-9,'妙理清機')
    # 第一层有床，档未给床式与具体方位。依侧间布一具矮榻。
    b.fill(x-15,71,z+4,x-12,71,z+10,'spruce_slab[type=top]')
    for u in (-15,-12):
        for j in (4,10):b.set(x+u,71,z+j,'stripped_dark_oak_log')
    b.fill(x-15,72,z+4,x-12,72,z+10,'green_carpet')
    for j in (4,10):b.fill(x-15,72,z+j,x-12,72,z+j,'dark_oak_slab')
    b.fill(x-15,72,z+5,x-15,72,z+9,'dark_oak_fence')
    # 高层楼板洞留整段扶手和北端平台，东侧三格净宽，双向免跳。
    for i in range(13):
        c=z+7-i
        y=71+i
        b.fill(x+7,y,c,x+9,y+4,c,'air')
        if i:b.fill(x+7,y-1,c,x+9,y-1,c,'dark_oak_stairs[facing=south,half=top]')
        b.fill(x+7,y,c,x+9,y,c,'spruce_stairs[facing=north]')
        for u in (x+6,x+10):
            b.fill(u,y-1,c,u,y,c,OAK)
            if 7<=i<12:b.fill(u,y+1,c,u,83,c,post)
            b.set(u,84 if i>=7 else y+1,c,'dark_oak_fence')
    b.fill(x+7,84,z,x+9,84,z,'dark_oak_fence')
    # 保留原来三面檐额的登记坐标与文字，西门不增额。
    _tablet(b,x,77,z+20,'綺疏文照')
    _tablet(b,x,77,z-20,'澗溜調琴',facing='north')
    b.fill(x+20,77,z-2,x+20,77,z+2,'blue_terracotta')
    b.plaque(x+21,77,z,'嵐光曙色',facing='east')


def _fish_east(b):
    """样045-1及乾隆五十九年修廊清单。十间，折南收在三间东厢的前廊。"""
    from timber import _Frame,_roof
    # 南北墙转角只算一次，按图格把十个开间分作横四纵六。
    east=(1912,1916,1919,1922,1926)
    south=(346,350,354,358,362,366,370)
    for across,grid,outer in ((True,east,346),(False,south,1926)):
        def line(u,y,j,v,h,k,mat):
            if across:b.fill(u,y,outer+j,v,h,outer+k,mat)
            else:b.fill(outer-j,y,u,outer-k,h,v,mat)

        lo,hi=grid[0],grid[-1]
        # 两向披檐在角上取较高坡。底面与方楼回廊间降半级两次。
        for u in range(lo-(0 if across else 1),hi+(2 if across else 1)):
            for j in range(-1,6):
                if not across and u<351 and j>u-lo:continue
                tile='polished_deepslate' if j==2 else 'deepslate_tiles'
                line(u,75,j,u,75,j,'deepslate_tile_slab' if j in (-1,5) else tile)
                if 1<=j<=3:
                    line(u,76,j,u,76,j,tile if j==2 else 'deepslate_tile_slab')
        line(lo,69,0,hi,69,4,SILL)
        line(lo,69,1,hi,69,3,'stone_bricks')
        # 朝外粉墙漏窗。绢本可辨方、菱及折角等轮廓，三至四格小跨只示意窗心。
        line(lo,70,0,hi,74,0,'white_terracotta')
        line(lo,70,0,hi,70,0,'polished_andesite')
        line(lo,74,0,hi,74,0,GREEN)
        # 绢本第二十五景。短臂隔柱见上宽下收及花形两洞。纵臂自北转南
        # 可辨尖、方、曲、双折。贴楼和南端被遮蔽，保留素口，不摹窗芯。
        profiles=('plain','fan','petal','plain') if across else ('point','square','petal','pair','plain','plain')
        dirs=('west','east') if across else ('north','south')
        for l,r,kind in zip(grid,grid[1:],profiles):
            m=(l+r)//2
            # 台墙到窗下连续，赤边仅在孔口折进处加厚。
            line(l+1,72,0,r-1,72,0,'air')
            line(l+1,73,0,r-1,73,0,'mangrove_slab[type=top]')
            if kind=='pair':
                line(m,72,0,m,72,0,'mangrove_fence')
            if r-l>=4:
                line(m,71,0,m,71,0,'mangrove_planks')
            for i,d in zip((l+1,r-1),dirs):
                if kind=='point':
                    line(i,72,0,i,72,0,f'mangrove_stairs[facing={d}]')
                    line(i,73,0,i,73,0,f'mangrove_stairs[facing={d},half=top]')
                elif kind=='pair':
                    line(i,73,0,i,73,0,f'mangrove_stairs[facing={d},half=top]')
                    line(i,71,0,i,71,0,'mangrove_planks')
                elif kind=='petal':
                    line(i,73,0,i,73,0,f'mangrove_stairs[facing={d},half=top]')
                    line(i,72,0,i,72,0,'mangrove_fence')
                elif kind=='fan':
                    line(i,72,0,i,72,0,f'mangrove_stairs[facing={d}]')
                elif r-l>=4:
                    line(i,72,0,i,72,0,'mangrove_planks')
                    line(i,73,0,i,73,0,'mangrove_planks' if kind=='square' else 'white_terracotta')
            if kind=='square':
                line(m,73,0,m,73,0,'mangrove_planks')
        for u in grid:
            line(u,74,0,u,74,4,'dark_oak_log[axis=%s]'%('z' if across else 'x'))
            if across and u in (lo,hi) or not across and u<=350:continue
            line(u,70,4,u,70,4,'smooth_stone')
            line(u,71,4,u,73,4,'stripped_warped_stem')
            if not across and u in (354,362):
                line(u,73,2,u,73,2,'lantern[hanging=true]')
        line(lo if across else 350,74,4,hi-4 if across else hi,74,4,GREEN)
    # 图中檐下短横廊的转角有朱边低槛，北粉壁的漏窗上有两色横带。
    # 内沿随柱分段，不另隔断纵廊或抬高廊板。
    for lo,hi in zip(east[1:-2],east[2:-1]):
        for a in range(lo+1,hi):
            b.set(a,70,350,'mangrove_fence')
            b.set(a,71,350,'mangrove_trapdoor[half=bottom,facing=south,open=false]')
            b.set(a,73,350,'mangrove_fence')
            b.set(a,74,347,'stripped_warped_stem[axis=x]')
    for lo,hi in zip(south[1:-1],south[2:]):
        b.fill(1925,74,lo+1,1925,74,hi-1,'stripped_warped_stem[axis=z]')
    # 过折廊贴方楼东南，沿东侧两根柱之间出入，保留东面正门。
    b.fill(1912,69,346,1913,69,349,STONE)
    b.fill(1913,70,347,1913,70,349,'smooth_stone')
    b.fill(1914,70,347,1914,70,349,'stone_brick_stairs[facing=west]')
    b.fill(1912,71,346,1912,74,347,'air')
    b.fill(1912,70,346,1912,70,347,SILL)
    b.fill(1913,71,346,1913,74,346,'white_terracotta')
    b.fill(1913,70,350,1915,70,350,'warped_fence')
    b.fill(1913,74,346,1913,74,350,GREEN)
    b.set(1922,70,350,'smooth_stone')
    b.fill(1922,71,350,1922,73,350,'stripped_warped_stem')
    # 畅观轩，三间前后廊。向西正面，南北两端沿廊通行。
    t=_Frame(b,1932,380,'w')
    t.f(-11,69,-7,11,69,7,'smooth_stone')
    t.f(-10,69,-6,10,69,6,'spruce_planks')
    cols=(-10,-3,3,10)
    for u in (-10,10):
        t.f(u,70,-3,u,76,3,'white_terracotta')
        t.f(u,70,-3,u,70,3,STONE)
        t.f(u,76,-6,u,76,6,t.beam('dark_oak_log',1))
    for side in (-1,1):
        v=3*side
        t.f(-10,76,v,10,76,v,t.beam('dark_oak_log'))
        t.f(-10,76,v*2,10,76,v*2,GREEN)
        for u in cols:
            t.f(u,70,v,u,75,v,'stripped_mangrove_log')
            t.s(u,70,2*v,'smooth_stone')
            t.f(u,71,2*v,u,75,2*v,'stripped_warped_stem')
            t.f(u,75,v,u,75,2*v,t.beam('dark_oak_log',1))
        for a,c in zip(cols,cols[1:]):
            t.f(a+1,75,v,c-1,75,v,RED)
            if a<0<c:
                for i in (a+1,c-1):
                    t.f(i,70,v,i,72,v,'mangrove_planks')
                    t.f(i,73,v,i,74,v,'dark_oak_fence')
            else:
                t.f(a+1,70,v,c-1,71,v,STONE)
                t.f(a+1,72,v,c-1,74,v,'white_stained_glass_pane')
                t.f((a+c)//2,72,v,(a+c)//2,74,v,'dark_oak_fence')
                t.f(a+1,71,v,c-1,71,v,t.beam('dark_oak_log'))
    for u in cols[1:3]:
        t.f(u,76,-6,u,76,6,t.beam('dark_oak_log',1))
        t.s(u,75,0,'lantern[hanging=true]')
    _roof(t,77,21,13,2,'juan','gray','garden',cols)
    for k in (-1,1):
        t.f(-2,69,k*8,2,69,k*8,t.stairs('stone_brick',2 if k>0 else 0))
    # 图57两廊同接西檐。低披檐收在高檐下，西边顺柱础分两次内收。
    # 轩正中上阶仍在原处，明间不开第二道隔扇。
    b.fill(1922,69,369,1927,69,372,SILL)
    b.fill(1923,69,373,1925,69,377,SILL)
    b.fill(1924,69,370,1925,69,376,'stone_bricks')
    b.fill(1922,74,370,1926,74,370,'dark_oak_log[axis=x]')
    b.fill(1922,74,371,1922,74,373,GREEN)
    b.fill(1922,74,373,1926,74,373,'dark_oak_log[axis=x]')
    b.fill(1923,74,374,1923,74,377,GREEN)
    b.fill(1923,74,377,1926,74,377,'dark_oak_log[axis=x]')
    b.set(1923,70,373,'smooth_stone')
    b.fill(1923,71,373,1923,73,373,'stripped_warped_stem')
    b.set(1925,73,377,'dark_oak_stairs[facing=east,half=top]')
    for z in range(372,378):
        x=1922 if z<374 else 1923
        b.fill(x,75,z,1926,75,z,'deepslate_tiles')
        b.set(x-1,75,z,'deepslate_tile_slab')
        b.fill(x+1,76,z,1926,76,z,'deepslate_tile_slab')
        b.set(1924,76,z,'polished_deepslate')
    b.set(1922,69,373,SILL)
    _fish_board(b,1926,75,380,'暢觀軒','w')


def _fish_front(b):
    """三间传妙、药栏门。依045-1分成南北两道，不把药栏并入宫门。"""
    from timber import _Frame,_roof,_steps
    t=_Frame(b,1892,416,'s')
    cols=(-11,-4,4,11)
    t.f(-12,69,-7,12,69,7,'smooth_stone')
    t.f(-11,69,-6,11,69,6,SILL)
    t.f(-3,69,-7,3,69,7,'stone_bricks')
    _steps(t,-11,11,-6,6,70,1,3)
    for side in (-1,1):
        v=side*3
        t.f(-11,76,v,11,76,v,t.beam('dark_oak_log'))
        t.f(-11,76,v*2,11,76,v*2,GREEN)
        for u in cols:
            for j in (v,v*2):
                t.s(u,70,j,'smooth_stone')
                t.f(u,71,j,u,75,j,'stripped_mangrove_log')
            t.f(u,75,v,u,75,2*v,t.beam('dark_oak_log',1))
        for u in (-7,7):
            t.f(u-2,70,v,u+2,71,v,STONE)
            t.f(u-2,72,v,u+2,74,v,'white_stained_glass_pane')
            t.f(u-2,75,v,u+2,75,v,RED)
            t.f(u,72,v,u,74,v,'dark_oak_fence')
        t.f(-10,70,v,-10,75,v,RED)
        t.f(10,70,v,10,75,v,RED)
        for u in (-3,3):
            t.f(u,70,v,u,74,v,RED)
            t.s(u,72,v,'cut_sandstone')
        t.f(-2,75,v,2,75,v,t.beam('dark_oak_log'))
        t.s(0,75,2*v,'chiseled_sandstone')
        t.s(0,74,v,'lantern[hanging=true]')
        t.f(11*side,70,-2,11*side,75,2,'white_terracotta')
        t.f(11*side,70,-2,11*side,70,2,STONE)
    for u in cols:t.f(u,76,-6,u,76,6,t.beam('dark_oak_log',1))
    _roof(t,77,23,13,2,'juan_xie','gray','garden',cols)
    _fish_board(b,1892,75,422,'傳妙')

    # 乾隆五十七年方壶胜境等处园工清单，药栏杖二十二扇及竹片、竹席顶。
    # 045-1 药栏西止廊，东过隔墙再折北，抵畅观轩前廊南梢。
    # 清单只载总扇数。沿用西十一扇，东作横八折三，隔墙正对一根大框。
    for sign in (-1,1):
        u=1892+3*sign
        posts=range(u,1855,-3) if sign<0 else (1895,1899,1903,1908,1912,1916,1921,1925,1928)
        for a,c in zip(posts,posts[1:]):
            b.fill(a,69,400,c,69,400,'spruce_log[axis=x]')
            b.fill(a+sign,70,400,c-sign,71,400,'bamboo_fence')
            b.fill(a,70,400,a,71,400,'stripped_bamboo_block')
            b.fill(a,72,400,c,72,400,'bamboo_slab')
        for z in (399,401):
            b.fill(u,69,z,u,72,z,'stripped_spruce_log')
        b.fill(u,73,399,u,73,401,'spruce_log[axis=z]')
    for z in (399,401):
        b.fill(1889,73,z,1895,73,z,'bamboo_block[axis=x]')
    for z in range(398,403):
        dz=z-400
        mat='bamboo_mosaic' if not dz else 'bamboo_mosaic_slab' if abs(dz)==1 else 'bamboo_slab'
        b.fill(1888,74 if abs(dz)<2 else 73,z,1896,74 if abs(dz)<2 else 73,z,mat)
    # 东折中扇下有两道溪线。下槛随岸抬高一格，不把门外水线猜成侧门。
    # 此处仅接框，溪东段实际水口待核。南端借横槛，北端借轩前廊边石。
    # 保留试装中栏脚下原有的草脊，避免沿着折栏两侧自动压平。
    b.land(1924,395,1928,396,69)
    for z in (391,394,397,400):
        b.fill(1928,70,z,1928,71,z,'stripped_bamboo_block')
    b.fill(1928,72,391,1928,72,399,'bamboo_slab')
    for z in (392,393,394,397,398,399):
        b.set(1928,69,z,'spruce_log[axis=z]')
    for z in (392,393,395,396,398,399):
        over=z in (395,396)
        b.set(1928,70,z,'spruce_log[axis=z]' if over else 'bamboo_fence')
        b.set(1928,71,z,'bamboo_fence')
    # 在原双溪南缘的干地转向畅观轩，沿岸保留原水口。
    b.fill(1895,68,396,1920,68,398,'andesite')
    b.fill(1918,68,380,1920,68,398,'andesite')


def _fish_bridge(b):
    """石墩高板桥。保留原两端、墩位和通水孔，绢本示青栏、浅色望柱和红边。"""
    x,z=P(537,360)
    for i in range(-17,18):
        j=abs(i)
        c=z+i
        h=68 if j>=15 else 69 if j>=9 else 70
        if j>=15 or j in (8,9):
            # 两道石墩只指定至水面，水下逐格随 foundations 落至实床。
            # 岸上口石以下收薄，桥台前脸抵水，后两排埋入实岸。
            bottom=65 if j in (8,9,15) else 66
            b.fill(x-2,bottom,c,x+2,h-1,c,STONE)
            b.fill(x-2,h-1,c,x+2,h-1,c,'polished_diorite')
        else:
            for a in (x-1,x+1):
                b.set(a,h-1,c,'dark_oak_log[axis=z]')
        b.fill(x-1,h,c,x+1,h,c,'spruce_planks')
        if j in (9,15):
            direction='north' if i>0 else 'south'
            b.fill(x-1,h+1,c,x+1,h+1,c,'spruce_stairs[facing='+direction+']')
        for a in (x-2,x+2):
            b.set(a,h,c,'stripped_mangrove_log[axis=z]')
            if j in (9,15):
                b.set(a,h+1,c,'stripped_mangrove_log[axis=z]')
                b.set(a,h+2,c,'warped_fence')
            elif j in (0,4,8,11,14,17):
                # 南端接楼前踏跺，柱顶随踏面抬一级。
                top=h+2+(i==17)
                b.fill(a,h+1,c,a,top-1,c,'polished_diorite')
                b.set(a,top,c,'cut_sandstone_slab')
            else:
                b.set(a,h+1,c,'warped_fence')
    b.water(x-4,z-14,x+4,z+14)
    # 样045-1。北岸桥西本为横河，收掉贴在西侧孔边的方土舌。
    for v,l in enumerate((1886,1885,1884,1884,1883,1883,1883,1883,
                          1882,1882,1882,1882,1881,1881,1881,1880),274):
        b.water(l,v,1899 if v<276 else 1888,v)
    # 绢本第二十五景、合本水粉第67页，出桥右侧一竖一卧，坡脚散石收小。
    b.fill(1897,66,273,1897,69,273,'andesite')
    b.set(1897,70,273,'andesite_stairs[facing=west]')
    b.fill(1897,67,272,1897,69,272,'tuff')
    b.fill(1896,67,273,1896,68,273,'stone')
    b.set(1896,69,273,'andesite_slab')
    b.fill(1898,66,273,1898,68,273,'tuff')
    b.set(1898,69,273,'andesite_slab')
    b.fill(1899,66,273,1899,67,273,'stone')
    b.set(1900,66,274,'mossy_cobblestone')


def _fish_landing(b):
    # 样045-1北桥南岸折回楼两山。横河、楼下东西水口之间有一段陆地。
    # 保留两墩、三孔和原阶高。桥台两颊向外放，低土沿短折下水。
    b.land(1876,305,1912,312)
    # 明示趾外现状水带，避免自动铺岸再向外扩两格。
    for z,l,r in ((300,1881,1903),(301,1877,1908),(302,1875,1910),
                  (303,1876,1912),(304,1876,1912)):
        if z<303:b.water(l-5,z,l-1,z)
        if z<304:b.water(r+1,z,r+5,z)
        else:b.water(1916,z,1917,z)
        for x in range(l,r+1):
            if z<=302 and 1888<=x<=1896:continue
            if z>=303 and 1890<=x<=1894:continue
            # 近阶处承脚，缘石以外沿水逐级回落，不立通长砖墙。
            if z==300:h=66
            elif z==301:h=66 if x in (1877,1878,1886,1897,1907,1908) else 67
            elif z==302:h=68 if 1881<=x<=1884 or 1900<=x<=1902 else 67
            elif z==303:h=67 if x<1879 or x>1908 or abs(x-1892)<=5 else 68
            else:h=68 if x<1912 else 67
            b.land(x,z,x,z,h)
            if h==68:
                face='moss_block' if (x+3*z)%11 in (4,5,6) else 'grass_block'
                if z==304 and 3<=abs(x-1892)<=7:face='andesite'
            else:
                face=('gravel','tuff','andesite','stone','stone','moss_block',
                      'andesite','gravel','coarse_dirt')[(x*x+3*z+x//4)%9]
            b.set(x,h,z,face)



def _fish_service(b):
    """样045-1东值房、曲出小院与墙外错置两排。院墙小折口推作窄门。"""
    from timber import _Frame,_roof
    # 畅观轩南旧值房东加一间。
    # 以药栏东段交点为准。后院和墙外两院各自出入。
    def level(x,z,u,v,mat):
        b.fill(x,68,z,u,68,v,mat)
    level(1904,401,1920,421,'grass_block')
    level(1921,401,1940,420,'grass_block')
    level(1941,414,1944,420,'grass_block')
    level(1905,421,1940,425,'grass_block')
    level(1938,426,1940,435,'grass_block')
    level(1941,421,1959,436,'grass_block')
    level(1959,417,1977,429,'grass_block')
    level(1959,430,1969,436,'grass_block')
    # 露路只随图上院口、山面和门心相接，不设现代院牌。
    for l,r in ((403,405),(416,418)):
        b.fill(1903,68,l,1932,68,r,'andesite')
    b.fill(1908,68,404,1910,68,423,'andesite')
    b.fill(1930,68,414,1932,68,418,SILL)
    b.fill(1908,68,422,1953,68,424,'andesite')
    b.fill(1949,68,432,1951,68,437,SILL)
    b.fill(1967,68,427,1969,68,431,SILL)
    # 横墙从铺翠环流接传妙两山，向东围住三间值房前。
    for x,z,u,v in ((1843,419,1880,419),(1904,419,1921,419),
                    (1921,420,1958,420),(1921,401,1921,407),
                    (1921,414,1921,420),(1939,414,1944,414),
                    # 西排山墙外的短隔墙越过前檐，留南面坡脚绕行。
                    (1944,414,1944,420),(1941,421,1941,435)):
        wall(b,x,69,z,u,v,5,'white','gray')
    for x,z,cross in ((1909,419,True),(1921,404,False),
                      (1921,417,False),(1941,423,False)):
        # 图中只见短矩形，洞宽及上枋做法取三格通身过人尺度。
        t=_Frame(b,x,z,'s' if cross else 'w')
        t.f(-1,69,0,1,71,0,'air')
        t.f(-1,72,0,1,72,0,t.beam('dark_oak_log'))
        for u in (-2,2):
            t.s(u,69,0,SILL)
            t.f(u,70,0,u,72,0,'stripped_spruce_log')
    # 畅观轩南值房有清楚的一道后廊线。大墙外两排南面小值房错开，
    # 东排山墙与西排后檐旁短墙留接缝，不并成长排。
    def lodge(x,z,r,back):
        t=_Frame(b,x,z,'s')
        grid=(-r,-3,3,r)
        t.f(-r,69,-4,r,69,4,STONE)
        t.f(-r+1,69,-3,r-1,69,3,'spruce_planks')
        rear=-2 if back else -4
        for u in (-r,r):
            t.f(u,70,rear,u,74,4,'white_terracotta')
            t.f(u,70,rear,u,70,4,STONE)
        t.f(-r,70,rear,r,74,rear,'white_terracotta')
        t.f(-r,70,rear,r,70,rear,STONE)
        for u in grid:
            for d in ((-4,-2,4) if back else (-4,4)):
                t.s(u,70,d,SILL)
                t.f(u,71,d,u,74,d,'stripped_spruce_log')
            t.f(u,75,-4,u,75,4,t.beam('dark_oak_log',1))
        for d in (-4,4):t.f(-r,75,d,r,75,d,t.beam('spruce_log'))
        for l,h in zip(grid,grid[1:]):
            if l<0<h:
                for u in (-2,2):
                    t.f(u,70,4,u,72,4,'spruce_planks')
                    t.s(u,73,4,'spruce_fence')
                t.f(-1,69,5,1,69,5,t.stairs('stone_brick',2))
                t.f(-2,74,4,2,74,4,t.beam('dark_oak_log'))
                continue
            t.f(l+1,70,4,h-1,70,4,STONE)
            t.f(l+1,71,4,h-1,71,4,t.beam('spruce_log'))
            t.f(l+1,72,4,h-1,73,4,'white_stained_glass_pane')
            t.f((l+h)//2,72,4,(l+h)//2,73,4,'spruce_fence')
            t.f(l+1,74,4,h-1,74,4,t.beam('spruce_log'))
        _roof(t,76,r*2+1,9,1,'gable','gray','service',grid)
    lodge(1930,410,9,True)
    lodge(1950,429,8,False)
    lodge(1968,422,9,False)


def _fish_west_rail(b):
    """样045-1西岸曲线，绢本二十五与图咏可辨收腰的瓶栏。"""
    # 图57楼西南脚到溪山以北为一连续水湾。近端据柱网定，西缘顺接本园大水面。
    # 只登记水界，由地形层接手降坡、池底和林木退让，原河道的水格均保留。
    shore=((329,1861),(336,1862),(342,1862),(344,1860),(345,1859),
           (347,1856),(349,1855),(352,1857),(355,1857),(357,1855),
           (358,1852),(360,1851),(362,1847),(363,1847),(365,1843),
           (367,1841),(369,1837),(370,1832),(371,1828),(372,1820))
    for (a,x),(c,u) in zip(shore,shore[1:]):
        for z in range(a+1,c+1):
            b.water(1793+max(0,z-358),z,round(x+(u-x)*(z-a)/(c-a)),z)
    # 西南石罅，绢本所见几处立峰间夹小石。石纹与高低取意，石下不越入水面。
    for x,z,h in ((1859,347,3),(1860,347,4),(1858,348,2),(1859,348,5),
                  (1860,348,3),(1861,348,2),(1863,346,4),(1863,347,6),
                  (1864,347,3),(1862,348,3),(1863,348,4),(1862,349,2),
                  (1865,347,2),(1866,347,1),(1860,351,1),(1859,353,2)):
        b.fill(x,65,z,x,68,z,'tuff')
        for j in range(1,h):
            b.set(x,68+j,z,('andesite','tuff','mossy_cobblestone','cobblestone','tuff')[(x+z+2*j)%5])
        top=('andesite_slab','cobblestone_stairs[facing=north]','tuff',
             'andesite_stairs[facing=east]','cobblestone_slab')[(x-z+h)%5]
        b.set(x,68+h,z,top)
    # 峰腰向水挑出，山脚错落，两石之间留一道斜缝。
    for x,z,y,block in ((1862,345,69,'andesite'),(1863,345,69,'mossy_cobblestone'),
                         (1863,345,70,'cobblestone_stairs[facing=south]'),
                         (1864,346,69,'cobblestone'),(1864,346,70,'tuff'),
                         (1864,346,71,'andesite_stairs[facing=west]'),
                         (1862,347,72,'andesite_stairs[facing=east,half=top]'),
                         (1862,347,73,'tuff'),(1862,347,74,'andesite_slab'),
                         (1858,348,72,'cobblestone_stairs[facing=east,half=top]'),
                         (1858,348,73,'andesite_stairs[facing=east]'),
                         (1859,349,69,'tuff'),(1859,349,70,'cobblestone_stairs[facing=north]'),
                         (1862,350,69,'mossy_cobblestone'),(1861,351,69,'andesite_slab')):
        if y==69:b.fill(x,65,z,x,68,z,'tuff')
        b.set(x,y,z,block)

    # 保留旧投影供土坡定位，末段与栏身在 finish_west_rail166 沿实岸改接西北檐。
    pts=[(1867,347),(1867,350),(1865,353),(1862,355),(1861,358),
         (1858,360),(1854,361),(1851,364),(1848,366),(1845,367),
         (1843,369),(1843,384)]
    curve=[pts[0]]
    for (x,z),(u,v) in zip(pts,pts[1:]):
        n=max(abs(x-u),abs(z-v))
        for j in range(1,n+1):
            a,c=round(x+(u-x)*j/n),round(z+(v-z)*j/n)
            if a!=curve[-1][0]:curve.append((a,curve[-1][1]))
            if c!=curve[-1][1]:curve.append((a,c))
    # 深灰腰、浅边连续地栿及上枋，间隔立收分小柱。实材及柱数无定论。
    for j,(x,z) in enumerate(curve):
        foot=69 if 368<=z<=381 else 68
        b.set(x,foot,z,'polished_deepslate')
        post=j%2==0 or j==len(curve)-1
        if z in (367,368,381,382) or j in (0,len(curve)-1):
            b.set(x,foot+1,z,'polished_andesite')
            b.set(x,foot+2,z,'polished_deepslate')
            b.set(x,foot+3,z,'andesite_slab')
        elif post:
            b.set(x,foot+1,z,'stone_brick_wall')
            b.set(x,foot+2,z,'deepslate_brick_stairs[facing='+('west' if z>=366 else 'north')+']')
        else:
            b.set(x,foot+2,z,'deepslate_brick_slab')
    # 在升降处给地栿加一层衬石。
    for x,z in curve:
        if z in (368,381):b.set(x,68,z,STONE)


def _bottle_curve166():
    # 045-1：西南石罅下出，随岸弯进，最后转南对着溪山西山面。
    pts=[(1867,347),(1867,350),(1865,353),(1862,355),(1861,358),
         (1858,360),(1854,361),(1851,364),(1848,366),(1845,367),
         (1843,369),(1841,370),(1837,373),(1833,374),(1827,376),
         (1824,376),(1822,377),(1821,379),(1821,386)]
    curve=[pts[0]]
    for (x,z),(u,v) in zip(pts,pts[1:]):
        n=max(abs(x-u),abs(z-v))
        for j in range(1,n+1):
            a,c=round(x+(u-x)*j/n),round(z+(v-z)*j/n)
            if a!=curve[-1][0]:curve.append((a,curve[-1][1]))
            if c!=curve[-1][1]:curve.append((a,c))
    return curve


def _bottle_rail166(b):
    # 045-1 的细线在溪山西山面折南，粗线为岸。两线间保留窄岸，不加渡板。
    # 退去原东角直栏，檐前低道接回草地。仅本段地表，溪山台明与东西廊不动。
    b.fill(1843,69,370,1843,72,384,'air')
    for z in (381,382,383,384):
        b.set(1843,68,z,'grass_block')
    curve=_bottle_curve166()
    # 绢本小柱收腰，上下横带连贯，尖饰逐柱对位。按实格弧长调间距，
    # 斜段多留一格，末段随土坡升至溪山台明。原画树石遮断，不作柱数实录。
    posts=(0,3,6,9,12,15,18,21,24,27,30,32,34,37,40,43,46,49,52,
           55,58,61,64,67,70,73,75,77,79,81,83,85)
    for j,(x,z) in enumerate(curve):
        y=69 if j>=75 else 68
        if 44<=j<75:
            b.set(x,67,z,'tuff' if j%3==1 else 'andesite')
        if j>=75:b.set(x,68,z,STONE)
        b.set(x,y,z,('polished_deepslate' if j!=85 else 'smooth_stone'))
        if j in posts:
            b.set(x,y+1,z,'stone_brick_wall' if j not in (0,75,85) else 'polished_andesite')
            b.set(x,y+2,z,'polished_deepslate')
            b.set(x,y+3,z,'pointed_dripstone[vertical_direction=up,thickness=tip]')
        else:
            b.set(x,y+1,z,'air')
            b.set(x,y+2,z,'deepslate_brick_slab')
        if 40<=j<=46:
            if j not in posts:b.set(x,71,z,'air')
            b.set(x,72,z,'air')
    # 台脚起一级，以短石收口，升起的扶枋在转角相接。
    b.set(1822,69,376,'stone_bricks')
    b.set(1822,70,376,'polished_deepslate')
    b.set(1822,71,376,'deepslate_brick_slab')
    # 原地低一格。只在栏内干沟两肩与檐前置半踏，顺着草地上下。
    for x,z in ((1847,372),(1846,372),(1846,371),(1845,371),(1824,382),(1825,382)):
        y=69 if x<1830 else 68
        b.set(x,y-1,z,'andesite')
        b.set(x,y,z,'andesite_slab')
    # 栏角及外侧沿旧坡绕至池岸。仅五处干坎加半踏，保留原土冈的起伏和树隙。
    for x,z in ((1823,377),(1830,376),(1818,377),(1818,382),(1817,390)):
        b.set(x,68,z,'andesite')
        b.set(x,69,z,'andesite_slab')
    # 贴西山面的短框保留低台，未证西门。由北檐、山面外缘及南廊上台。
    for z in range(390,394):
        b.fill(1818,68,z,1819,68,z,STONE)
        b.set(1819,69,z,SILL if z in (390,393) else 'smooth_stone')
        b.set(1818,69,z,'andesite_slab')
    # 楼西南已有两立峰。接栏端补侧卧石和山脚，保留峰间石罅。
    for x,z,h,cap in ((1865,346,69,'andesite_slab'),(1865,348,70,'andesite_stairs[facing=west]'),
                      (1866,348,69,'cobblestone_slab'),(1864,348,71,'andesite_slab'),
                      (1864,349,69,'cobblestone_stairs[facing=north]'),
                      (1863,350,69,'andesite_slab')):
        b.fill(x,67,z,x,h-1,z,'tuff' if x%2 else 'andesite')
        b.set(x,h,z,cap)

def finish_west_rail166(A,low,ox=0,oz=0):
    """沿冻结岸坡收栏。先成山水再换栏，避免误算房基改变岸脚和后山。"""
    from blockstates import NAME,sid
    from connections import repair
    import numpy as np
    earlier=B()
    _fish_west_rail(earlier)
    rail=B()
    _bottle_rail166(rail)
    bare={'air','dirt','grass_block','grass','moss_block','stone','tuff','gravel',
          'andesite','mossy_cobblestone','cobblestone'}
    # 不动既有峰石、池岸和厅廊；新台阶仅许在干土、散石或旧栏上落脚。
    vol=A[343-oz:397-oz,64-low:76-low,1814-ox:1871-ox]
    view=vol.copy()
    edges=set()
    for (x,y,z),s in rail.blocks.items():
        old=earlier.blocks.get((x,y,z))
        if s==old:continue
        X,Y,Z=x-1814,y-64,z-343
        got=NAME[int(view[Z,Y,X])]
        if got not in bare and (old is None or got!=NAME[sid(old)]) and got!=NAME[sid(s)]:
            raise ValueError(('溪山岸脚与原栏待核',x,y,z,got,s))
        view[Z,Y,X]=sid(s)
        for dx,dz in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
            edges.add((X+dx,Y,Z+dz))
    repair(view,*np.asarray(sorted(edges),dtype='i4').T)
    changed=view!=vol
    vol[changed]=view[changed]
    return int(changed.sum())


def _fish_bend(b):
    """图57两道内弯在药栏门北相接。只在中路下过水，原有两侧水面均保留。"""
    # 图上过溪处仅一小横记。桥面与原路齐平，材质和两边低牙子推拟。
    for x in range(1882,1903):
        i=abs(x-1892)
        first=385-round(3*(i/10)**2)
        last=first+4
        b.water(x,first,x,last)
        for z in range(first,last+1):
            # 原流口已有明水，略过原床。仅在新开的河槽重设底，旧驳壁收至弯头。
            j=z-353
            if i>=7+round(8*sin(j*pi/39))+max(0,j-30)-3:continue
            b.fill(x,61,z,x,62,z,'stone')
            b.set(x,63,z,'clay')
            b.fill(x,64,z,x,65,z,'water')
            b.fill(x,66,z,x,67 if i<=2 else 68,z,'cave_air')
            if i<=2:
                b.set(x,68,z,SILL if i==2 else 'smooth_stone')
                if i==2:b.set(x,69,z,'polished_andesite_slab')
        if i<=2:
            for end in (first-1,last+1):
                b.fill(x,64,end,x,67,end,STONE)
                b.set(x,68,end,SILL)
                if i==2:b.set(x,69,end,'polished_andesite_slab')
        elif i<9:
            for end in (first-1,last+1):
                b.fill(x,64,end,x,66,end,'mossy_stone_bricks')
                b.set(x,67,end,'andesite')

    # 045-1 过溪记两边南岸连续。只在原有驳顶与内弯干岸间顺势收半级。
    # 不铺过水板、不占水格。岸角仍以原压顶为最高处。
    for side in (-1,1):
        b.set(1892+side*10,68,388,'andesite_slab')
        b.set(1892+side*4,68,390,'andesite_slab')


def _fish(b):
    # 鱼跃鸢飞。样式雷 045-1 前池双曲，五间下层跨水，三间上层攒尖。
    _fish_landing(b)
    _walk(b,(537,391),(537,368),width=7)
    x,z=P(537,370)
    for i in (-20,-10,0,10,20):
        for j in (-20,-10,0,10,20):
            # 北檐落在实岸，其余过水墩列不动。
            b.fill(x+i,66 if j==-20 else 61,z+j,x+i,68,z+j,STONE)
    b.fill(x-23,68,z-23,x+23,68,z+23,SILL)
    _fish_tower(b,x,z)
    _fish_bridge(b)
    _fish_east(b)
    _hall(b,522,386,23,11,3,'study','juan')
    _hall(b,522,392,21,11,3,'service','gable',interior=False)
    _fish_front(b)
    # 045-1 西廊接传妙北檐，往北再向西折到溪山东南。
    b.fill(1845,70,397,1851,72,401,'air')
    _gallery(b,(525,391),(534,391))
    _gallery(b,(527.5,391),(527.5,387.75),(525,387.75))
    # 借溪山东南角柱，过廊入殿前檐。竹栏西端收在廊柱旁。
    b.fill(1844,70,397,1844,73,397,'air')
    b.fill(1843,74,397,1844,74,397,'dark_oak_log[axis=x]')
    b.fill(1856,70,400,1856,71,400,'stripped_bamboo_block')
    _hall(b,517,395,15,7,3,'service','gable',interior=False)
    _fish_service(b)
    for sign in (-1,1):
        for j in range(39):
            a=x+sign*(7+round(8*sin(j*pi/39))+max(0,j-30))
            c=z+25+j
            b.water(a-3,c,a+3,c)
            for k in (-4,4):
                b.fill(a+k,64,c,a+k,67,c,'mossy_stone_bricks')
                b.set(a+k,68,c,'polished_andesite')
        _tree(b,537+sign*6,380,'flower')
    # 样045-1方楼两侧均为水口。以原桥下游为北界，接通原先
    # 被地形收干的东西水面。东阶留实岸，楼下保留五列墩脚。
    for rect in ((1865,313,1917,325),(1861,316,1864,329),
                 (1858,319,1860,330),(1864,326,1914,332),
                 (1868,333,1911,336),(1918,316,1927,325),
                 (1928,319,1935,323),(1936,321,1938,322)):
        b.water(*rect)
    _fish_bend(b)
    _fish_west_rail(b)
    _mark(b,'鱼跃鸢飞',537,382)


def _cottage(b,u,v,thatch=False,facing='s'):
    """村舍。纸窗、木骨、夯土山墙。茅顶用较暗的草色与压脊檩。"""
    x,z=P(u,v)
    _hall(b,u,v,17,9,3,'service','juan',facing=facing,h=6,interior=False)
    if thatch:
        for j in range(-6,7):
            Y=75+(6-abs(j))//2
            b.fill(x-10,Y,z+j,x+10,Y,z+j,'packed_mud' if j else 'spruce_log[axis=x]')
            for i in (-9,-5,0,5,9):
                b.set(x+i,Y+1,z+j,'oak_slab')
            if abs(j)==6:
                b.fill(x-10,Y,z+j,x+10,Y,z+j,'stripped_oak_log[axis=z]')
    for i in (-6,6):
        b.fill(x+i-1,70,z+4,x+i+1,70,z+4,'mud_bricks')


def _kenong_yard(b,x,z):
    """040-1 课农轩北侧狭院。照红线转折，院中两个小点只概括为低石。"""
    q=z-17
    b.land(x-20,q,x+20,z-9)
    for s in (-1,1):
        wall(b,x+20*s,69,z-9,x+20*s,q,4,'white','gray')
        wall(b,x+20*s,69,q,x+3*s,q,4,'white','gray')
        a=x+8*s
        b.fill(a-1,69,q+4,a+1,69,q+5,'andesite')
        b.set(a,70,q+4,'tuff')
        b.set(a+s,70,q+5,'mossy_cobblestone')
    b.fill(x-2,68,q-1,x+2,68,z-9,'andesite')
    b.fill(x-3,73,q,x+3,73,q,'stripped_spruce_log[axis=x]')
    b.fill(x-3,74,q-1,x+3,74,q+1,'deepslate_tile_slab')
    b.fill(x-3,74,q,x+3,74,q,'deepslate_tiles')
    # 样040-1 后院朱线在东角向东南回转。样1704亦接北排西山。
    # 随两端现有基脚分段收短，中段较陡，末段沿后檐，不截断轩后两侧的踏步。
    turn=((20,0),(23,0),(25,1),(27,3),(29,6),(31,8),(35,8))
    for (u,v),(r,h) in zip(turn,turn[1:]):
        wall(b,x+u,69,q+v,x+r,q+h,4,'white','gray')


def _guanyin_core(b):
    """040-1 双八角、南出小厦。以庵前门为锚，内外圈分作格扇和檐柱。"""
    from timber import _polygon, _Frame, _roof
    x,z=2060,316
    t=_Frame(b,x,z,'s')
    post='stripped_mangrove_log'
    # 图只定转折，不定此线高度。留一层折肩石沿，中路和肩后均能走。
    for v,d in ((309,8),(310,9),(311,10),(312,11),(313,12),(314,13),
                (315,14),(316,15),(317,16)):
        b.fill(x-d,69,v,x+d,69,v,STONE)
    for v in range(318,331):
        d=16 if v<=325 else 7 if v<=327 else 4+330-v
        b.fill(x-d,69,v,x+d,69,v,SILL)
        b.fill(x-d+1,69,v,x+d-1,69,v,'stone_bricks')
    for a,c,d in ((x,331,2),(x-9,326,1),(x+9,326,1)):
        b.fill(a-d,69,c,a+d,69,c,'polished_andesite_stairs[facing=north]')
    # 样040-1 小厦前折肩两端回抵两厢北山。按一层石脚表现，不作高隔墙。
    # 侧折线下接庭地，中三格两侧削作踏边，东西仍可穿过。
    for sign in (-1,1):
        a=x+15*sign
        b.fill(a,69,325,a,69,329,SILL)
        b.fill(a-1,69,326,a-1,69,328,'polished_andesite_stairs[facing=east]')
        b.fill(a+1,69,326,a+1,69,328,'polished_andesite_stairs[facing=west]')
        b.fill(a,69,325,x+7*sign,69,325,SILL)
        b.fill(x+7*sign,69,326,x+7*sign,69,328,SILL)
        for j in (0,1,2):
            b.set(x+(6-j)*sign,69,328+j,SILL)
        b.set(x+5*sign,69,330,'polished_andesite_stairs[facing=north]')
    b.fill(x-4,69,330,x+4,69,330,SILL)
    corners,deck,tiles=_polygon(8,6)
    for u,v,edge in deck:
        t.s(u,69,v,'smooth_stone' if edge else SILL)
    # 八面外檐。抬梁在柱头交圈，门前不设横栏。
    for i,(a,c) in enumerate(corners):
        u,v=corners[i-1]
        for h,mat in ((76,'blue_terracotta'),(77,OAK)):
            b.branch(x+a,h,z+c,x+u,h,z+v,mat)
        t.s(a,70,c,'smooth_stone')
        t.f(a,71,c,a,75,c,post)
    for i in (-2,2):
        t.f(-6,77,i,6,77,i,t.beam('dark_oak_log'))
        t.f(i,77,-6,i,77,6,t.beam('dark_oak_log',1))
    t.f(-1,77,0,1,77,0,'dark_prismarine')
    t.s(0,76,0,'lantern[hanging=true]')
    # 内八角。水粉画有透光格，未据以定神像或供器。
    for u in range(-4,5):
        for v in range(-4,5):
            if max(abs(u),abs(v))!=4 and abs(u)+abs(v)!=6:continue
            if abs(u)+abs(v)>6 or (v==4 and abs(u)<2):continue
            t.s(u,70,v,OAK)
            if abs(u)+abs(v)==6:
                t.f(u,71,v,u,75,v,post)
            else:
                t.s(u,71,v,'mangrove_planks')
                t.f(u,72,v,u,74,v,'white_stained_glass_pane' if max(abs(u),abs(v))==4
                    else 'mangrove_fence')
                t.s(u,75,v,OAK)
    t.f(-2,75,4,2,75,4,t.beam('dark_oak_log'))
    for u in (-2,2):
        t.f(u,70,4,u,74,5,post)
    # 八脊收顶。灰瓦依绢本，宝顶形制从简。
    for u,v,k,seam in tiles:
        h=78+k//2
        if k>=2:t.s(u,h-1,v,'deepslate_tiles')
        if k>=4 and seam:t.s(u,h-2,v,OAK)
        t.s(u,h,v,('polished_deepslate' if seam else 'deepslate_tiles')
            if k%2 else 'deepslate_tile_slab')
        if u==v==0:ridge=h
    t.s(0,ridge,0,'polished_deepslate')
    t.s(0,ridge+1,0,'chiseled_sandstone')
    t.s(0,ridge+2,0,'cut_sandstone_slab')
    for u in (-3,3):
        t.s(u,70,11,'smooth_stone')
        t.f(u,71,11,u,74,11,post)
        t.f(u,75,6,u,75,11,t.beam('dark_oak_log',1))
    t.f(-3,75,11,3,75,11,t.beam('dark_oak_log'))
    t.f(-3,74,11,3,74,11,'dark_prismarine')
    _roof(_Frame(b,x,z+9,'e'),76,5,7,1,'juan','gray','study',(-2,2))


def _guanyin_wings(b):
    """庵门两侧两座两间，南山墙同墙身。绢本圆窗下有灰石勒脚。"""
    from timber import _Frame, _roof
    post='stripped_mangrove_log'
    for s in (-1,1):
        x=2060+15*s
        b.fill(x-3,69,330,x+3,69,344,SILL)
        b.fill(x-2,69,331,x+2,69,343,'spruce_planks')
        b.fill(x+s*3,70,330,x+s*3,76,344,RED)
        b.fill(x-3,70,330,x+3,76,330,RED)
        for z in (330,337,344):
            for k in (-3,3):
                b.fill(x+k,70,z,x+k,76,z,post)
            b.fill(x-3,76,z,x+3,76,z,'dark_oak_log[axis=x]')
        a=x-s*3
        b.fill(a,75,330,a,75,344,'blue_terracotta')
        for k in (-3,3):b.fill(x+k,76,330,x+k,76,344,'dark_oak_log[axis=z]')
        b.fill(a,70,331,a,71,336,'mangrove_planks')
        b.fill(a,72,331,a,74,336,'white_stained_glass_pane')
        for z in (333,335):b.fill(a,72,z,a,74,z,post)
        for z in (338,342):
            b.fill(a,70,z,a,74,z,post)
            b.fill(a+s,70,z,a+s,71,z,'mangrove_planks')
            b.fill(a+s,72,z,a+s,74,z,'mangrove_fence')
        b.fill(a,70,343,a,74,343,RED)
        face='east' if s==1 else 'west'
        b.fill(a-s,69,339,a-s,69,341,f'polished_andesite_stairs[facing={face}]')
        b.set(x,76,337,'dark_oak_log[axis=x]')
        b.set(x,75,337,'lantern[hanging=true]')
        t=_Frame(b,x,337,'e')
        _roof(t,77,15,7,1,'juan','gray','study',(-7,0,7))
        # 南面山墙按绢本分石座、灰砖、朱墙和山花。朱棂收在三格内，花纹不拟字。
        b.fill(x-3,69,344,x+3,69,344,'smooth_stone')
        b.fill(x-3,70,344,x+3,71,344,STONE)
        b.fill(x-3,72,344,x+3,75,344,RED)
        b.fill(x-1,70,343,x+1,71,343,'mangrove_planks')
        b.fill(x-1,72,343,x+1,74,343,'smooth_quartz')
        b.set(x,73,343,'white_stained_glass')
        b.fill(x-1,75,343,x+1,75,343,'stripped_mangrove_log[axis=x]')
        b.fill(x-1,72,344,x+1,74,344,'mangrove_fence')
        for i in (-1,1):
            face='east' if i>0 else 'west'
            for y,half in ((72,'bottom'),(74,'top')):
                b.set(x+i,y,344,'mangrove_stairs[facing='+face+',half='+half+']')

        b.fill(x-3,76,344,x+3,76,344,'dark_prismarine')
        b.fill(x-1,77,344,x+1,77,344,'blue_terracotta')
        b.set(x,77,344,'dark_prismarine')
        b.fill(x+s*3,70,330,x+s*3,70,344,SILL)
    # 东厢山墙接邻院短墙，墙后留出旧巷。西厢归至台旁，西侧不另砌一条南伸的高墙。
    b.fill(2079,69,344,2079,70,344,STONE)
    b.fill(2079,71,344,2079,73,344,'white_terracotta')
    b.set(2079,74,344,'deepslate_tile_slab')
    # 正中窄门抬一步。外檐取早画的两端出翘，门扇向内开启。
    for s in (-1,1):
        a=2060+3*s
        b.fill(a,69,344,2060+11*s,69,344,'tuff')
        b.fill(a,70,344,2060+11*s,73,344,RED)
        b.fill(a,74,344,2060+11*s,74,344,'deepslate_tile_slab')
        b.fill(a,69,343,2060+2*s,70,345,SILL)
        b.fill(a,71,343,2060+2*s,75,345,RED)
        b.fill(2060+2*s,70,341,2060+2*s,73,343,'mangrove_planks')
        b.fill(2060+2*s,70,345,2060+2*s,74,345,'polished_andesite')
        b.set(2060+s,74,345,'polished_andesite_stairs[half=top,facing='+('east' if s>0 else 'west')+']')
    b.fill(2059,69,343,2061,69,345,SILL)
    # 绢本门外有平唇，踏石两侧各一道白边。压缩为半格两级，夹石同降。
    b.fill(2057,69,346,2063,69,346,'smooth_stone')
    b.fill(2059,69,347,2061,69,347,'polished_andesite_slab')
    for x in (2058,2062):
        b.set(x,70,346,'smooth_stone_slab')
        b.set(x,69,347,'smooth_stone')
    b.fill(2059,69,342,2061,69,342,'polished_andesite_stairs[facing=south]')
    b.fill(2059,75,343,2061,75,345,RED)
    b.fill(2059,75,345,2061,75,345,'polished_andesite')
    b.fill(2056,76,342,2064,76,346,'deepslate_tile_slab')
    b.fill(2056,76,343,2064,76,345,'deepslate_tiles')
    b.fill(2057,77,344,2063,77,344,'polished_deepslate')
    b.fill(2057,68,331,2063,68,348,'polished_andesite')
    for x in (2058,2062):b.set(x,68,348,'smooth_stone')
    for d in (-1,1):
        # 门墙灰砖脚与墙顶一道薄檐，阶前伸出一线石座。
        b.fill(2060+d*4,69,344,2060+d*11,69,344,'cobblestone')
        b.fill(2060+d*4,73,344,2060+d*11,73,344,SILL)
        b.fill(2060+d*3,70,345,2060+d*3,71,345,STONE)
        b.fill(2060+d*4,76,343,2060+d*4,76,345,'polished_deepslate')
        b.fill(2060+d*4,77,343,2060+d*4,77,345,'deepslate_tile_slab')
        b.set(2060+d*4,77,344,'polished_deepslate')
        b.fill(2060+d*15-3,69,345,2060+d*15+3,69,345,'smooth_stone_slab')
    b.fill(2049,68,339,2071,68,341,'andesite')


def _kenong_court139(b):
    """样040-1 北房东端横线和南院两折。绢本补土脚、粉墙与门扇。"""
    # 南面以东厢灰脚为起点。样图南线回到小方屋东侧，模型按过门轴向西收于西山，
    # 维持门前敞口。院东接课农轩处才是竹篱，保留轩外檐的南北通道。
    post='stripped_spruce_log'
    cap='deepslate_tile_slab'
    for x,z in ([(a,344) for a in range(2080,2093)]+[(2092,c) for c in range(340,344)]):
        b.set(x,69,z,'andesite' if (x+z)%4==0 else 'packed_mud')
        b.set(x,70,z,'stone_bricks' if x%4==1 else 'tuff')
        b.fill(x,71,z,x,73,z,'white_terracotta')
        b.set(x,74,z,cap)
    # 北房背线东接。檐道高出院地一格，靠屋西留一格过道，短梁收于轩山墙。
    b.fill(2099,69,318,2106,70,318,STONE)
    b.fill(2099,71,318,2105,73,318,'white_terracotta')
    b.fill(2099,74,318,2105,74,318,cap)
    b.fill(2106,71,318,2106,73,318,post)
    b.fill(2106,74,318,2107,74,318,post+'[axis=x]')
    b.fill(2106,75,318,2107,75,318,cap)
    for x in (2098,2102,2106):
        b.fill(x,69,332,x,71,332,'stripped_bamboo_block')
    for z in range(328,331):
        b.set(2106,69,z,'polished_andesite_stairs[facing=east]')
        b.fill(2104,68,z,2106,68,z,SILL)
    b.fill(2097,68,329,2103,68,329,'coarse_dirt')
    # 绢本门屋后露出南窗，灰砖槛墙上有腰横。借同型北房左右各一间，保留明间开口。
    for x in (2080,2092):
        b.fill(x+1,70,326,x+5,70,326,STONE)
        for off in (1,3,5):
            b.set(x+off,73,326,'spruce_slab[type=top]')
    # 两山灰脚。南口露明柱，北口两扇向内贴边，开合状态为推拟。
    for side in (-1,1):
        x=2095+3*side
        b.fill(x,70,333,x,71,339,STONE)
        b.fill(x,72,333,x,74,339,'white_terracotta')
        b.set(x,70,339,SILL)
        a=2095+2*side
        for z in (333,339):
            b.set(a,69,z,'smooth_stone')
        b.set(a,70,339,'smooth_stone')
        b.fill(a,71,339,a,74,339,post)
        b.fill(a,70,333,a,74,333,post)
        b.fill(a,70,334,a,73,335,'spruce_planks')
        b.fill(a,74,334,a,74,335,post+'[axis=z]')
        b.fill(a,71,334,a,71,335,post+'[axis=z]')
        b.set(a,73,335,post)
    # 庵北弧岗落到东界后端。贴两段已有草坡，保留背墙根和坡上原有花木。
    for z,x1,x2 in ((300,2063,2066),(301,2062,2067),(302,2061,2068),
                    (303,2061,2070),(303,2074,2080),(303,2082,2083),
                    (304,2063,2083),(305,2066,2082),(306,2074,2079),
                    (302,2079,2082),(301,2082,2083)):
        for x in range(x1,x2+1):
            high=(2063<=x<=2065 and 301<=z<=303) or (2078<=x<=2080 and 303<=z<=304)
            b.set(x,68,z,'dirt')
            b.set(x,69,z,'dirt' if high else 'grass_block')
            if high:b.set(x,70,z,'grass_block')


def _kenong_west(b):
    """课农轩西邻三间北房及一间小门屋。图示井形圆记不强配名称。"""
    from timber import _Frame, _roof
    post='stripped_spruce_log'
    beam=post+'[axis=x]'
    cols=(2080,2086,2092,2098)
    b.fill(2080,69,318,2098,69,326,STONE)
    b.fill(2081,69,319,2097,69,325,'spruce_planks')
    for x in (2080,2098):
        b.fill(x,70,318,x,75,326,'white_terracotta')
    for z in (318,326):
        b.fill(2080,70,z,2098,71,z,'light_gray_terracotta')
        b.fill(2080,72,z,2098,74,z,'white_stained_glass_pane')
        b.fill(2080,75,z,2098,75,z,beam)
        for x in cols:
            b.set(x,70,z,SILL)
            b.fill(x,71,z,x,74,z,post)
            b.fill(x,75,318,x,75,326,post+'[axis=z]')
        for x in cols[:-1]:
            b.fill(x+1,71,z,x+5,71,z,OAK)
            for u in (x+2,x+4):
                b.fill(u,72,z,u,74,z,post)
    b.fill(2088,70,326,2090,74,326,'air')
    for x in (2087,2091):
        b.fill(x,70,326,x,74,326,post)
        b.fill(x,70,324,x,71,325,'spruce_planks')
        b.fill(x,72,324,x,74,325,'spruce_fence')
    b.fill(2088,69,327,2090,69,327,'stone_brick_stairs[facing=north]')
    _roof(_Frame(b,2089,322,'s'),76,19,9,1,'juan','gray','service',(-9,-3,3,9))
    # 小门屋按绢本朝南露檐，东露山墙。按地盘方框跨六格，门内不设无据器具。
    b.fill(2092,69,333,2098,69,339,STONE)
    b.fill(2093,69,333,2097,69,339,'spruce_planks')
    for s in (-1,1):
        z=336+3*s
        f='north' if s>0 else 'south'
        b.fill(2094,69,z+s,2096,69,z+s,f'stone_brick_stairs[facing={f}]')
        b.fill(2092,75,z,2098,75,z,beam)
        b.fill(2095+3*s,70,333,2095+3*s,74,339,'white_terracotta')
        b.fill(2095+3*s,75,333,2095+3*s,75,339,post+'[axis=z]')
        for a in (2092,2098):b.fill(a,70,z,a,74,z,post)
    b.fill(2092,75,336,2098,75,336,beam)
    b.set(2095,74,336,'lantern[hanging=true]')
    _roof(_Frame(b,2095,336,'s'),76,7,7,1,'juan','gray','service',(-3,0,3))
    b.fill(2098,69,332,2106,71,332,'bamboo_fence')
    b.fill(2088,68,327,2090,68,336,'packed_mud')
    b.fill(2088,68,329,2096,68,331,'coarse_dirt')
    b.fill(2094,68,330,2096,68,347,'andesite')
    _kenong_court139(b)


def _village_house(b):
    """样040-1 嘉庆两卷抱厦。六丈一尺、六丈一尺七寸各取四十格。"""
    from timber import _Frame
    x,z=P(596,368)
    _kenong_yard(b,x,z)
    t=_Frame(b,x,z,'s')
    post='stripped_spruce_log'
    beam=t.beam('dark_oak_log')
    cols=(-20,-12,-4,4,12,20)
    # 抱厦前檐和两侧山墙沿用旧外轴。保留旧台岸和入口。
    t.f(-21,69,-9,21,69,24,SILL)
    t.f(-20,69,-8,20,69,23,'spruce_planks')
    t.f(-13,69,23,13,69,32,'spruce_planks')
    t.f(-3,69,-10,3,69,-10,'polished_andesite_stairs[facing=south]')
    for s in (-1,1):
        t.f(20*s,70,-5,20*s,76,22,'white_terracotta')
        t.f(20*s,70,-5,20*s,71,22,STONE)
        # 台侧而非水中落踏步。抱厦东西边廊均能转入轩前。
        face='west' if s==1 else 'east'
        t.f(14*s,69,25,14*s,69,30,f'polished_andesite_stairs[facing={face}]')
        t.f(21*s,69,22,21*s,69,23,f'polished_andesite_stairs[facing={face}]')
        t.f(16*s,69,25,19*s,69,25,'polished_andesite_stairs[facing=north]')
        t.f(21*s,69,-8,21*s,69,-6,f'polished_andesite_stairs[facing={face}]')
    for v in (-8,-5,8,10,22,24,32):
        line=cols if v!=32 else cols[1:-1]
        t.f(line[0],78,v,line[-1],78,v,beam)
        t.f(line[0],77,v,line[-1],77,v,'blue_terracotta' if v in (-8,24,32) else OAK)
        for u in line:
            # 两卷间深四尺的一道穿廊，中间只取一组柱，避免两排并立挡眼。
            if v!=10:
                t.s(u,70,v,SILL)
                t.f(u,71,v,u,76,v,post)
            t.f(u,78,v-1,u,78,v+1,t.beam('spruce_log',1))
    for u in cols:
        end=32 if abs(u)<=12 else 24
        t.f(u,78,-8,u,78,end,t.beam('spruce_log',1))
        for v in (0,16):
            t.f(u,79,v,u,81,v,post)
            for s in (-1,1):
                t.f(u,79,v+s,u,79,v+4*s,t.beam('spruce_log',1))
                t.f(u,80,v+s,u,80,v+2*s,t.beam('spruce_log',1))
    for v in (0,16):t.f(-20,81,v,20,81,v,beam)
    # 两坡在同一沟底交接。三间抱厦出檐另作低卷，收在前卷滴水之下。
    _peak_roof(t,79,41,17,2,'juan',0,(-10,8))
    _peak_roof(t,79,41,17,2,'juan',16,(9,26))
    _peak_roof(t,79,25,11,2,'juan',27,(23,34))
    # 支槛内收，明间四扇两两向内贴边。040-3 的冰纹与玻璃属光绪改修，不移入。
    for v,j in ((-5,1),(22,-1)):
        for lo,hi in zip(cols,cols[1:]):
            t.f(lo+1,76,v,hi-1,76,v,'spruce_fence')
            t.f(lo+1,75,v,hi-1,75,v,t.beam(post))
            if lo==-4:
                for s in (-1,1):
                    t.f(s*3,70,v,s*3,71,v+j*2,'spruce_planks')
                    t.f(s*3,72,v,s*3,74,v+j*2,'spruce_fence')
                    t.f(s*3,75,v,s*3,75,v+j*2,t.beam(post,1))
                    t.f(s*2,70,v+j*2,s*2,71,v+j*2,'mangrove_planks')
                    t.f(s*2,72,v+j*2,s*2,74,v+j*2,'spruce_fence')
                    t.s(s*2,75,v+j*2,post)
            else:
                t.f(lo+1,70,v,hi-1,70,v,'light_gray_terracotta')
                t.f(lo+1,71,v,hi-1,71,v,'spruce_planks')
                t.f(lo+1,72,v,hi-1,74,v,'white_stained_glass_pane')
                for a in (lo+2,lo+5):t.f(a,71,v,a,74,v,post)
    for v in (0,15,27):
        for u in (-8,8):
            t.f(u-4,78,v,u+4,78,v,beam)
            t.s(u,77,v,'lantern[hanging=true]')
    # 柱廊出口与内檐案保持净距，陈设沿用两侧窗案。
    for s in (-1,1):
        a=14*s
        for i in (-3,3):t.s(a+i,70,0,'spruce_fence')
        t.f(a-3,71,0,a+3,71,0,'spruce_slab[type=top]')
        t.s(a,72,0,'flower_pot')
        t.f(a-1,70,2,a+1,70,2,'dark_oak_slab')
    _pier(b,596,376.75,13,5,True)
    b.fill(x-13,69,z+33,x+13,69,z+39,'spruce_planks')
    # 样040-1 抱厦前柱至台边约两格。内台止此，用横木分出外接的挑台，
    # 不将现有面水通路七格全解作柱外台明。保留踏口及原桩位，梁不低过板下皮。
    b.fill(x-13,69,z+34,x+13,69,z+34,'stripped_dark_oak_log[axis=x]')
    for side in (-13,13):
        b.fill(x+side,69,z+35,x+side,69,z+39,'stripped_spruce_log[axis=z]')
    for i in (-12,-4,4,12):b.fill(x+i,61,z+38,x+i,68,z+38,'dark_oak_log')
    for s in (-1,1):_rail(b,x+s*13,z+39,x+s*4,z+39,70)
    for n in range(4):
        b.fill(x-3,61,z+40+n,x+3,68-n,z+40+n,STONE)
        b.fill(x-3,69-n,z+40+n,x+3,69-n,z+40+n,'stone_brick_stairs[facing=north]')
    # 样040-1 抱厦前踏口两侧各有窄边。夹石从柱脚向前随上三步收落，
    # 借原台身和踏步两侧承托。末步、水线以及梁下净空不外扩。
    for sign in (-1,1):
        a=x+4*sign
        for j in range(3):
            b.fill(a,67,z+40+j,a,69-j,z+40+j,'polished_andesite')
            b.set(a,70-j,z+40+j,'smooth_stone_slab')
    _tablet(b,x,76,z+32,'課農軒')


def _guanlan(b):
    """040-1 南岸六角亭。地盘的六角明显小于石圈，北口避开水湾。"""
    x,z=2020,396
    # 图中西南缘紧，东北两股石脉向岸伸，近口处相离。按半格高差落石，
    # 北股止于干岸。两股之间保持原 Z390 的净口，石纹不解作栏墙。
    for dz,dx,row in ((-7,2,'1223432'),(-6,4,'111111'),
                      (-5,5,'2133421'),(-4,5,'023541'),
                      (-3,5,'012342'),(-2,5,'12332'),(-1,5,'01231'),
                      ( 0,5,'1221'),( 1,5,'011'),( 2,5,'123'),
                      ( 3,5,'12'), ( 4,4,'12'), ( 5,3,'121')):
        for i,c in enumerate(row):
            if not int(c):continue
            u=x+dx+i
            w=z+dz
            if dz==-6:
                b.set(u,68,w,'andesite' if i%3 else 'gravel')
                continue
            height=int(c)
            coarse=(u+w)%3==0
            if height>=2:
                b.fill(u,69,w,u,68+height//2,w,'mossy_cobblestone' if coarse else 'tuff')
            if height%2:
                b.set(u,69+height//2,w,'mossy_cobblestone_slab' if coarse else 'andesite_slab')
    pavilion(b,x,69,z,7,sides=6,h=6)
    # 只理乱石脚内面和既有东北向踏口。不开新水岸或另造渡口。
    b.fill(x-1,69,z-5,x+1,69,z-5,'andesite_stairs[facing=south]')
    b.fill(x-1,69,z+5,x+1,69,z+5,'andesite_stairs[facing=north]')
    b.fill(x-1,68,z-6,x+5,68,z-6,'andesite')
    b.fill(x+5,68,z-6,x+7,68,z-6,'gravel')
    for j in (-1,1):
        b.set(x+3*j,69,z-5,'mossy_cobblestone_slab')
        b.set(x+4*j,69,z+4,'andesite_slab')


def _village_banks(b):
    # 沿岸短段石驳和挑台。两处涵盖北侧落脚水榭和南侧对景房。
    for u,U,v in ((575,587,376),(605,617,376.25),(585,599,383)):
        x,z=P(u,v)
        X,_=P(U,v)
        b.fill(x,63,z,X,67,z,'mossy_stone_bricks')
        b.fill(x,68,z,X,68,z,'andesite')
    for u in (613,628):
        x,z=P(u,374)
        _pier(b,u,377,10,4,True)
        b.fill(x-10,69,z+6,x+10,69,z+16,'spruce_planks')
        b.fill(x-10,70,z+6,x+10,72,z+11,'air')
        if u==613:
            for s in (-1,1):
                _rail(b,x+10*s,z+12,x+10*s,z+16,70)
    for u,v in ((576,363),(588,365),(591,362),(610,362.75),(628,366)):
        _tree(b,u,v,'flower')


def _south_frame(b,x,c,side,main):
    """040-1 南岸五间正房与对座。中间穿堂，正房院窗退两格，对座次间退一格、梢间退两格。"""
    from timber import _Frame, _roof
    wood='stripped_spruce_log'
    beam=wood+'[axis=x]'
    depth=4 if main else 3
    lines=(-16,-10,-4,4,10,16)
    e=78 if main else 77
    b.fill(x-17,69,c-depth-1,x+17,69,c+depth+1,'stone_bricks')
    b.fill(x-15,69,c-depth+1,x+15,69,c+depth-1,'spruce_planks')
    # 地盘五间屋南北不等深。保留向院的檐下走道，短进深对座收一格。
    for s in (-1,1):
        i=x+s*16
        b.fill(i,70,c-side*depth,i,e-2,c+side*(depth-(2 if main else 1)),'white_terracotta')
        b.fill(i,70,c-side*depth,i,70,c+side*(depth-(2 if main else 1)),'mud_bricks')
        for z in (c-side*depth,c+side*(depth-(2 if main else 1)),c+side*depth):
            b.fill(i,70,z,i,e-1,z,wood)
        b.fill(i,e-1,c-depth,i,e-1,c+depth,wood+'[axis=z]')
    for s in (-1,1):
        z=c+s*depth
        near=s==side
        j=z-(2 if main else 1)*s if near else z
        face='north' if s>0 else 'south'
        b.fill(x-3,69,z+s,x+3,69,z+s,f'stone_brick_stairs[facing={face}]')
        # 朝院正房次间可支起上扇。对座靠院两梢口与内隔一道处理。
        for a,d in ((-16,-10),(-10,-4),(4,10),(10,16)):
            if near and not main and (a==-16 or d==16):
                continue
            b.fill(x+a+1,70,j,x+d-1,70,j,'white_terracotta')
            b.fill(x+a+1,71,j,x+d-1,71,j,'mangrove_planks' if main else 'spruce_planks')
            b.fill(x+a+1,72,j,x+d-1,e-4,j,'white_stained_glass_pane')
            b.fill(x+a+1,e-3,j,x+d-1,e-3,j,'spruce_fence')
            for h in (a+2,d-2):
                b.fill(x+h,71,j,x+h,e-3,j,wood)
            if near and main and (a==-10 or d==10):
                for h in (a+1,a+3,a+5):
                    b.set(x+h,74,j,'air')
                    b.set(x+h,74,j+s,f'spruce_trapdoor[facing={face},half=top]')
                for h in (a+2,d-2):
                    b.set(x+h,74,j+s,f'spruce_stairs[facing={face},half=top]')
        # 开扇靠拢明间侧柱，梁下透棂。正房对溪一面保留过门。
        for t in (-1,1):
            a=x+3*t
            b.fill(a,70,j,a,71,j-s,'spruce_planks')
            b.fill(a,72,j,a,e-4,j-s,'spruce_fence')
            b.fill(a,e-3,j,a,e-3,j-s,wood+'[axis=z]')
        b.fill(x-2,e-3,j,x+2,e-3,j,'spruce_fence')
        for q in ((j,z) if near else (z,)):
            b.fill(x-16,e-2,q,x+16,e-2,q,'cyan_terracotta' if q==z else beam)
            b.fill(x-16,e-1,q,x+16,e-1,q,'dark_oak_log[axis=x]')
            for h in lines:
                b.set(x+h,70,q,SILL)
                b.fill(x+h,71,q,x+h,e-2,q,'stripped_mangrove_log' if q==z and main else wood)
        for h in lines:
            b.fill(x+h,e-1,z,x+h,e-1,z+2*s,wood+'[axis=z]')
            b.set(x+h,e-2,z+s,f'dark_oak_stairs[facing={face},half=top]')
    for i in lines:
        b.fill(x+i,e-1,c-depth,x+i,e-1,c+depth,wood+'[axis=z]')
    _roof(_Frame(b,x,c,'s'),e,33,depth*2+1,2,'juan' if main else 'gable','gray','study',lines)
    # 正房窗下素木案与靠板，梢间可绕过格罩。对座梢间由檐下入。
    for s in (-1,1):
        a=x+10*s
        back=c-side*(depth-1)
        if main:
            b.fill(a,70,back,a,e-3,back+side,'spruce_fence')
            b.fill(a,e-2,back,a,e-2,c+side*(depth-3),wood+'[axis=z]')
            b.fill(a,70,back+side*2,a,e-3,back+side*2,wood)
        else:
            # 样040-1 对座两端内侧有重线，梢间面院的一线比中三间稍退。
            # 木框夹实壁，北口退一格，由檐下折入；不据重线分派用房。
            b.fill(a,70,c-1,a,71,back,'mud_bricks')
            b.fill(a,72,c-1,a,e-3,back,'white_terracotta')
            b.fill(a,e-2,c-1,a,e-2,back,wood+'[axis=z]')
            b.fill(a,70,c-1,a,e-3,c-1,wood)
            b.fill(a,70,c+1,a,e-3,c+1,wood)
            window=x+15*s
            b.set(window,70,c-1,'mud_bricks')
            b.set(window,71,c-1,'spruce_planks')
            b.fill(window,72,c-1,window,73,c-1,'white_stained_glass_pane')
            for u in (11,14,16):
                b.fill(x+u*s,70,c-1,x+u*s,74,c-1,wood)
            b.fill(a,74,c-1,x+16*s,74,c-1,beam)
            b.fill(a,75,c-1,x+16*s,75,c-1,'dark_oak_log[axis=x]')
        if main:
            for u in (5,9):b.set(x+u*s,70,back,'spruce_fence')
            b.fill(x+5*s,71,back,x+9*s,71,back,'dark_oak_slab')
            b.fill(x+6*s,70,back+side*2,x+8*s,70,back+side*2,'spruce_slab')
        else:
            b.fill(x+11*s,70,back,x+15*s,70,back,'spruce_slab')
        b.fill(x+4*s,e-1,c,x+10*s,e-1,c,'dark_oak_log[axis=x]')
        b.set(x+7*s,e-2,c,'lantern[hanging=true]')


def _south_wing(b,x,s):
    """西四间、东三间。依南院总进深收短配房。沿两山保留独立边廊，廊脊截止于正房檐下。"""
    from timber import _Frame, _roof
    # s 指主院的左右。西墙保留原岸路的入院口，东边门正接邻院。
    a=x+s*22
    u=392 if s<0 else 396
    v=411
    c=(u+v+1)//2
    h=404
    wood='stripped_spruce_log'
    log=wood+'[axis=z]'
    axes=(u,397,402,407,v) if s<0 else (u,401,407,v)
    b.fill(a-4,69,u,a+4,69,v,'stone_bricks')
    b.fill(a-3,69,u+1,a+3,69,v-1,'spruce_planks')
    for z in (u,v):
        b.fill(a-4,70,z,a+4,74,z,'white_terracotta')
        b.fill(a-4,70,z,a+4,70,z,'mud_bricks')
    for z in axes:
        b.fill(a-5,75,z,a+5,75,z,wood+'[axis=x]')
    _roof(_Frame(b,a,c,'e'),76,v-u+1,9,2,'gable','gray','service',tuple(c-z for z in axes))
    for t in (-1,1):
        i=a+4*t
        b.fill(i,70,u,i,74,v,'white_terracotta')
        b.fill(i,70,u,i,70,v,'mud_bricks')
        b.fill(i,75,u,i,75,v,log)
        for z in axes:
            b.fill(i,70,z,i,74,z,wood)
        # 内向窗。靠近连廊以短窗代透墙，过道两侧保留折扇。
        for j,k in zip(axes,axes[1:]):
            if j<=h<=k:continue
            if t==-s:
                b.fill(i,71,j+1,i,71,k-1,'spruce_planks')
                b.fill(i,72,j+1,i,73,k-1,'white_stained_glass_pane')
                b.fill(i,74,j+1,i,74,k-1,log)
                b.fill(i,72,(j+k)//2,i,73,(j+k)//2,wood)
        b.fill(i,70,h-1,i,73,h+1,'air')
        b.fill(i,74,h-2,i,74,h+2,log)
        for j in (-2,2):
            b.fill(i,70,h+j,i,73,h+j,wood)
    # 同一地盘两种印本均见西配中线、东配南梢重线。分开间组，不按灶间或值房命名。
    z=402 if s<0 else 407
    b.fill(a-3,70,z,a+3,71,z,'mud_bricks')
    b.fill(a-3,72,z,a+3,74,z,'white_terracotta')
    b.fill(a-3,74,z,a+3,74,z,wood+'[axis=x]')
    for i in (a-3,a+3):
        b.fill(i,70,z,i,74,z,wood)
    inward=a-4*s
    if s<0:
        # 四间分前后两组。南组旧过道外，北组从内廊开门，山墙端不打穿。
        b.fill(inward,70,398,inward,73,400,'air')
        b.fill(inward,74,398,inward,74,400,log)
        b.fill(a-3,74,397,a+3,74,397,wood+'[axis=x]')
        b.fill(a+2,70,397,a+2,73,397,wood)
        b.fill(a-3,70,397,a-2,73,397,'spruce_fence')
        for i in (a-3,a+3):
            b.fill(i,70,407,i,73,407,'spruce_fence')
        b.fill(a-3,74,407,a+3,74,407,wood+'[axis=x]')
    else:
        # 图中东南端内收，取一格返壁。朝廊敞开，东壁止于邻院旧墙，保留正中过道。
        b.fill(inward,70,408,inward,73,410,'air')
        b.fill(inward,74,408,inward,74,410,log)
        b.fill(inward+1,70,408,inward+1,74,408,wood)
        b.fill(a+3,70,408,a+3,74,408,wood)
        b.fill(a-3,74,401,a+3,74,401,wood+'[axis=x]')
        for i in (a-3,a+3):
            b.fill(i,70,401,i,73,401,'spruce_fence')
    # 东南敞口不横置坐板，南梢可沿廊回身。
    for z in ((u+1,v-1) if s<0 else (u+1,)):
        b.fill(a-2,70,z,a+2,70,z,'spruce_slab')
    outer=a+5*s
    b.fill(outer,69,h-1,outer,69,h+1,'stone_brick_stairs[facing='+('east' if s<0 else 'west')+']')
    # 廊道中央三格通南北，端头的落柱与屋角错开，南北檐柱内侧各可转入正屋。
    inner=x+s*14
    for z in range(396,414):
        b.fill(inner,69,z,inner+s*3,69,z,'stone_bricks')
        b.fill(inner,74,z,inner+s*3,74,z,log)
        b.fill(inner,75,z,inner+s*4,75,z,'deepslate_tile_slab')
        b.fill(inner+2*s,75,z,inner+4*s,75,z,'deepslate_tiles')
        if z not in axes:continue
        b.set(inner,70,z,'andesite')
        b.fill(inner,71,z,inner,73,z,wood)
        b.fill(inner-s,74,z,inner+3*s,74,z,wood+'[axis=x]')
        b.set(inner-s,75,z,'deepslate_tile_slab')
    for z in (h-1,h,h+1):
        b.set(inner-s,69,z,'stone_brick_stairs[facing='+('west' if s<0 else 'east')+']')


def _south_enclosure(b,x,z,X,Z,gate=None):
    """泥脚粉墙。门洞用小过梁，墙门取同图尺寸关系。"""
    dx,dz=(X>x)-(X<x),(Z>z)-(Z<z)
    for i in range(max(abs(X-x),abs(Z-z))+1):
        a,c=x+dx*i,z+dz*i
        p=abs((a if dx else c)-gate) if gate is not None else 99
        if p>=3:
            b.fill(a,69,c,a,72,c,'white_terracotta')
            b.set(a,69,c,'mud_bricks')
        else:
            if p==2:b.fill(a,69,c,a,72,c,'stripped_spruce_log')
            b.set(a,73,c,'dark_oak_log[axis='+('x' if dx else 'z')+']')
            b.fill(a-dz,74,c-dx,a+dz,74,c+dx,'deepslate_tile_slab')
            b.set(a,74,c,'deepslate_tiles')
            continue
        b.set(a,73,c,'deepslate_tile_slab')


def _south_three(b,c,s):
    """东院三间。北房对水一侧通排槛窗，南房靠背墙，明间只从院内进入。"""
    from timber import _Frame, _roof
    x=2172
    wood='stripped_spruce_log'
    beam=wood+'[axis=x]'
    axes=(-9,-3,3,9)
    b.fill(x-9,69,c-4,x+9,69,c+4,'stone_bricks')
    b.fill(x-8,69,c-3,x+8,69,c+3,'spruce_planks')
    for a in (x-9,x+9):
        b.fill(a,70,c-4,a,74,c+4,'white_terracotta')
        b.fill(a,70,c-4,a,70,c+4,'mud_bricks')
    for t in (s,-s):
        z=c+4*t
        b.fill(x-9,75,z,x+9,75,z,beam)
        for d in axes:
            b.fill(x+d,70,z,x+d,74,z,wood)
        for a in (x-6,x,x+6):
            if t==s and a==x:
                b.fill(a-2,74,z,a+2,74,z,'spruce_fence')
                continue
            b.fill(a-2,70,z,a+2,74,z,'white_terracotta')
            b.fill(a-2,70,z,a+2,70,z,'mud_bricks')
            if t!=s and s<0:continue
            b.fill(a-2,71,z,a+2,71,z,'spruce_planks')
            b.fill(a-2,72,z,a+2,73,z,'white_stained_glass_pane')
            b.fill(a-2,74,z,a+2,74,z,beam)
            for h in (-1,1):b.fill(a+h,72,z,a+h,73,z,wood)
    for d in axes:b.fill(x+d,75,c-5,x+d,75,c+5,wood+'[axis=z]')
    _roof(_Frame(b,x,c,'s'),76,19,9,2,'juan' if s>0 else 'gable','gray','service',axes)
    z=c+5*s
    b.fill(x-9,69,z,x+9,69,z,'andesite')
    b.fill(x-2,69,z+s,x+2,69,z+s,'stone_brick_stairs[facing='+('north' if s>0 else 'south')+']')
    for t in (-1,1):
        a=x+3*t
        b.fill(a,70,c-3*s,a,74,c-s,'spruce_fence')
        b.fill(a,70,c,a,74,c,wood)
        b.fill(a+t,70,c-3*s,a+t*5,70,c-3*s,'spruce_slab')


def _south_bank(b):
    """南岸相接的两院。040-1 的五间院和旁侧三间屋，样1203仍见前后两列。"""
    from timber import _Frame, _roof
    # 五间房两列及西配四间。040-1 的外边长接近正方，留全前后门屋之间的小院。
    _south_frame(b,2112,393,1,True)
    _south_frame(b,2112,415,-1,False)
    for s in (-1,1):
        _south_wing(b,2112,s)
        edge=2112+18*s
        _south_enclosure(b,edge,411,edge,415)
        _south_enclosure(b,2112+17*s,415,edge,415)
    _south_enclosure(b,2094,392,2095,392)
    _south_enclosure(b,2129,395,2129,396)
    # 样040-1 五间院，西厢外墙南续，对座东山另引短墙回至同一横线。
    # 两处方框用途不清，只收本院背巷，不把横线引过相邻院落和东水口。
    _south_enclosure(b,2086,412,2086,426)
    _south_enclosure(b,2087,426,2127,426)
    _south_enclosure(b,2128,419,2128,426)
    # 东院从三间西山至西侧配房，门在墙上偏西。
    _south_enclosure(b,2138,399,2163,399,2147)
    _south_enclosure(b,2163,396,2163,398)
    _south_enclosure(b,2180,397,2180,409,404)
    _south_enclosure(b,2139,409,2150,409,2144)
    _south_three(b,392,1)
    _south_three(b,414,-1)
    # 东院南列西接两间，末间不开后门，沿院前檐通行。
    a,c=2156,414
    wood='stripped_spruce_log'
    b.fill(a-6,69,c-4,a+6,69,c+4,'spruce_planks')
    b.fill(a-6,70,c+4,a+6,74,c+4,'white_terracotta')
    b.fill(a-6,70,c-4,a-6,74,c+4,'white_terracotta')
    b.fill(a+6,70,c-4,a+6,74,c+4,'white_terracotta')
    b.fill(a-6,70,c-4,a,71,c-4,'spruce_planks')
    b.fill(a-6,72,c-4,a,73,c-4,'spruce_fence')
    b.fill(a-6,74,c-4,a+6,75,c-4,wood+'[axis=x]')
    b.fill(a-6,75,c+4,a+6,75,c+4,wood+'[axis=x]')
    for x in (a-6,a,a+6):
        b.fill(x,70,c-4,x,74,c-4,wood)
        b.fill(x,75,c-5,x,75,c+5,wood+'[axis=z]')
    _roof(_Frame(b,a,c,'s'),76,13,9,2,'gable','gray','service',(-6,0,6))
    b.fill(a+1,69,c-5,a+5,69,c-5,'stone_brick_stairs[facing=south]')
    b.fill(a-4,70,c+3,a+4,70,c+3,'spruce_slab')
    # 留出正房北面岸路和院内土坪。石条只铺到过门与台前。
    for x,X,z,Z in ((2098,2126,399,410),(2139,2184,400,408),(2082,2086,403,407)):
        b.fill(x,68,z,X,68,Z,'grass_block')
    _walk(b,(587,390),(582,390),(582,384))
    for x,z,X,Z in ((2082,403,2086,405),
                    (2098,403,2126,405),(2111,398,2113,422),
                    (2139,403,2184,405),(2146,385,2148,405),
                    (2143,405,2145,425),(2171,398,2173,414)):
        b.fill(x,68,z,X,68,Z,'andesite')


def _north_farmhouse(b,x,z,front,cols,form):
    """040-1 东段低屋。柱间按地盘分格，绢本、画谱取外檐。局部正向朝院或溪。"""
    from timber import _Frame, _roof
    t=_Frame(b,x,z,front)
    a=cols[-1]
    e=78 if form=='jetty' else 76
    wood='stripped_spruce_log'
    beam=t.beam(wood)
    across=t.beam('dark_oak_log',1)
    porch=2 if form=='porch' else 0
    # 进深八格。明间落门，门外单级就地坪。临水三间低槛，西东两梢分扇。
    t.f(-a-1,69,-5,a+1,69,5,'stone_bricks')
    t.f(-a,69,-4,a,69,4,'spruce_planks')
    for side in (-1,1):
        u=a*side
        t.f(u,70,-4,u,e-2,4-porch,'white_terracotta')
        t.f(u,70,-4,u,71,4-porch,'stone_bricks')
        t.f(u,e-1,-4,u,e-1,4,across)
        t.f(u-side,e-2,-4,u-side,e-2,4,across)
    for side in (1,-1):
        q=side*4
        c=q-porch if side==1 else q
        for lo,hi in zip(cols,cols[1:]):
            start,end=lo+1,hi-1
            mid=(lo+hi)//2
            door=(lo<0<hi and (side==1 or form in ('jetty','rear','elbow'))) or (
                form in ('short','return') and side==1 and lo==0)
            if door:
                t.f(start,70,c,end,e-3,c,'air')
                # 开扇收向柱后，放出檐廊。
                for i in (start,end):
                    t.f(i,70,c,i,71,c-side,'spruce_planks')
                    t.f(i,72,c,i,e-3,c-side,'spruce_fence')
                t.f(start+1,e-3,c,end-1,e-3,c,'spruce_fence')
                if not (form=='jetty' and side==1):
                    t.f(start,69,q+side,end,69,q+side,t.stairs('stone_brick',2 if side==1 else 0))
            else:
                # 木格槛窗。临水三间的排扇下脚用木，院屋背面保留高窗。
                high=side<0 and form!='jetty'
                lower=73 if high else 72
                t.f(start,70,c,end,lower-1,c,'spruce_planks' if form=='jetty' else 'stone_bricks')
                if high:t.f(start,72,c,end,72,c,'white_terracotta')
                t.f(start,lower,c,end,e-3,c,'white_stained_glass_pane')
                t.f(start,lower-1,c,end,lower-1,c,beam)
                t.f(mid,lower,c,mid,e-3,c,wood)
                if form=='jetty' and side==1:
                    # 绢本二十六，梢间槛下分扇，木裙上分出两片通高亮格。
                    # 取中缝为窄梃，两旁原整柱并入落地扇，不再把一间挤成两条窄缝。
                    for i in (start,mid,end):
                        t.s(i,70,c,wood)
                    t.f(start,72,c,end,72,c,'spruce_fence')
                    t.f(mid,71,c,mid,e-3,c,wood)
            t.f(start,e-2,c,end,e-2,c,'spruce_fence' if side>0 or form=='jetty' else beam)
        for v in {c,q}:
            t.f(-a,e-1,v,a,e-1,v,beam)
            for u in cols:
                t.s(u,70,v,SILL)
                t.f(u,71,v,u,e-2,v,wood)
        for u in cols:
            t.s(u,e-2,q+side,t.stairs('spruce',2 if side==1 else 0,True))
    for u in cols:
        t.f(u,e-1,-4,u,e-1,4,across)
        t.f(u,e,-3,u,e,3,across)
    t.f(-a,e,0,a,e,0,beam)
    if form=='jetty':
        _village_jetty_roof(b,x,z,cols)
    else:
        _roof(t,e,a*2+1,9,1,'juan','gray','service',cols)
    # 后排槛下设素木沿案，短翼内用靠墙坐板。只作使用尺度示意。
    if form in ('porch','rear','elbow'):
        for u in (cols[0]+2,cols[1]-1):
            t.s(u,70,-3,'spruce_fence')
        t.f(cols[0]+2,71,-3,cols[1]-1,71,-3,'spruce_slab')
        t.f(cols[-2]+1,70,-3,a-1,70,-3,'dark_oak_slab')
    elif form in ('short','return'):
        t.f(-a+1,70,-3,-1,70,-3,'spruce_slab')


def _village_jetty_roof(b,x,z,cols):
    """绢本二十六临溪三间。图说所记石板瓦，披檐也随柱间分垄。"""
    # 两山边垄、两条中垄。以冷暖两灰交错示板瓦横排错缝，不据色阶推瓣数。
    def course(i,j,d,step):
        if i in (-10,-3,3,10):
            name='polished_deepslate'
        else:
            span=(i+3)%6 if -3<i<3 else 9-abs(i)
            name='polished_andesite' if (span+j//2)%4<2 else 'andesite'
        return f'{name}_stairs[facing={d}]' if step else name
    for j in range(-5,6):
        c=z+j
        h=78+(5-abs(j))//2
        d='north' if j>0 else 'south'
        for i in range(-10,11):
            u=x+i
            if abs(j) in (1,3):
                b.set(u,h-1,c,'spruce_planks')
            if abs(i)==9 and h>78:
                b.fill(u,78,c,u,h-1,c,'white_terracotta')
            if i in cols or abs(j)==5:
                b.set(u,h-1,c,'stripped_spruce_log[axis=z]' if i in cols else 'spruce_log[axis=x]')
            if j==0:
                b.set(u,h,c,'polished_andesite')
                b.set(u,h+1,c,'polished_deepslate' if abs(i)==10 else 'andesite_slab')
            else:
                b.set(u,h,c,course(i,abs(j),d,abs(j)%2))
                if abs(i)==10:
                    b.set(u,h+1,c,'polished_deepslate_slab')
    # 四桩不移。前廊净高约一间面阔，披檐自正坡下另起，枋下留五格。
    for i in cols:
        b.set(x+i,70,z+7,SILL)
        b.fill(x+i,71,z+7,x+i,75,z+7,'stripped_spruce_log')
        b.fill(x+i,75,z+4,x+i,75,z+8,'spruce_log[axis=z]')
        b.fill(x+i,76,z+4,x+i,77,z+4,'stripped_spruce_log')
    b.fill(x-9,75,z+7,x+9,75,z+7,'stripped_spruce_log[axis=x]')
    for i in range(-10,11):
        # 正坡滴水外露，下一道缓披退半级。按图收起披檐两角。
        b.set(x+i,77,z+5,'spruce_log[axis=z]' if i in cols else 'dark_oak_log[axis=x]')
        b.set(x+i,76,z+5,'spruce_log[axis=z]' if i in cols else 'spruce_planks')
        b.set(x+i,76,z+6,'spruce_planks')
        b.set(x+i,77,z+6,course(i,2,'north',False)+'_slab')
        b.set(x+i,76,z+7,course(i,2,'north',False))
        b.set(x+i,76,z+8,course(i,1,'north',True))
        if abs(i)==10:
            b.set(x+i,77,z+7,'polished_deepslate_slab')
            b.set(x+i,77,z+8,'polished_deepslate_slab')
        # 前缘枋头间留出半格高的挑檐，檐底见椽尾。柱头上不另加斗栱。
        if i not in cols:
            b.set(x+i,75,z+8,'spruce_slab[type=top]' if i%2 else 'dark_oak_slab[type=top]')
    b.fill(x-10,69,z+5,x+10,69,z+8,'spruce_planks')
    b.fill(x-9,68,z+7,x+9,68,z+7,'dark_oak_log[axis=x]')
    b.fill(x-10,68,z+8,x+10,68,z+8,'stripped_spruce_log[axis=x]')


def _village_stone_pair(b):
    """040-1、绢本二十六。两格屋与台等宽，外带石沿。前出石台，台上另起一级。"""
    # 保持溪口旧桩脚、桥口和两边岸道。压条内为条石，压条外归岸旁歇脚处。
    x,z=2256,349
    a,c=x-7,x+7
    for i in range(2246,2266):
        for j in range(349,361):
            if a<=i<=c:
                if j>=352:
                    b.set(i,68,j,'stone_bricks')
                b.set(i,69,j,'smooth_stone' if i in (a,c) or j==360 else 'polished_andesite')
            else:
                b.set(i,69,j,('packed_mud' if j<=351 else 'andesite') if (i+2*j)%3 else 'tuff')
                if j>=352:
                    b.set(i,68,j,'andesite' if j%2 else 'tuff')
    # 西侧小架、东侧上桥路各接一肩。保留两岸原有上下船水位。
    # 溪边低岸在 X2241。半级落在坡脚，另接两格平肩再升台，避开台东侧既有桥口。
    b.fill(2242,68,350,2242,68,352,'andesite_slab')
    b.fill(2243,68,350,2244,68,352,'andesite')
    b.fill(2245,69,349,2245,69,352,'polished_andesite_stairs[facing=east]')
    # 旧东阶正抵桥栏。沿桥西侧向北退下，经桥头平地转东，无须越栏。
    b.set(2265,68,345,'andesite')
    b.fill(2264,68,348,2265,68,348,'andesite')
    b.fill(2264,69,349,2265,69,349,'polished_andesite_stairs[facing=south]')
    b.fill(2264,69,350,2265,69,352,'smooth_stone')
    for i in (2246,2265):
        b.fill(i,70,354,i,70,359,'andesite_slab')
    for i in (2246,2248,2264,2265):
        b.set(i,70,360,'cobblestone_slab')
    b.fill(a,70,360,c,70,360,'smooth_stone_slab')
    # 地盘上的溪岸在台口，模型此处尚有四格斜下土肩。石脚随原岸出两层，
    # 不越过两端共同的干岸线，保持原有河床、桩列、过水面。
    b.fill(a,66,361,c,67,364,'stone_bricks')
    b.fill(a,68,361,c,68,362,'polished_andesite')
    for j in range(361,365):
        for i in (a,c):
            b.set(i,66,j,'andesite')
    for i in range(a,c+1):
        # 两排下层石脚均露顶。合成地形会在最后一行重铺土层，不能留下反坡。
        b.fill(i,68,363,i,68,364,'air')
        if (i-a)%5==2:
            b.set(i,68,362,'stone_bricks')
    # 台前条石错缝，旧水面上的空处不补落水实墙。
    for i in range(a,c+1):
        b.set(i,68,360,'polished_andesite' if i%4==0 else 'stone_bricks')
    b.fill(a,69,z-5,c,69,z+4,'smooth_stone')
    b.fill(a,70,z-4,c,70,z+4,'polished_andesite')
    b.fill(x-5,70,z-3,x+5,70,z+3,'spruce_planks')
    b.fill(x+1,70,z+4,x+5,70,z+4,'smooth_stone')
    # 版画东间槛前一块短踏。背面出入口属推拟，北接低坪。
    b.fill(x+2,70,z+5,x+4,70,z+5,'polished_andesite_stairs[facing=north]')
    b.fill(x-5,69,z-6,x-1,69,z-6,'stone_brick_stairs[facing=south]')
    b.fill(x-5,70,z-5,x-1,70,z-5,'polished_andesite_stairs[facing=south]')
    # 西间前封，东间敞开，后板墙上开横窗。中隔墙靠后留通口，门不设匾。
    for i in (x-6,x,x+6):
        b.fill(i,71,z-4,i,76,z+4,'white_terracotta')
        b.fill(i,71,z-4,i,72,z+4,'stone_bricks')
        b.fill(i,77,z-5,i,77,z+5,'stripped_spruce_log[axis=z]')
    b.fill(x,71,z-3,x,75,z-1,'air')
    b.fill(x,76,z-3,x,76,z-1,'stripped_spruce_log[axis=z]')
    b.fill(x-5,71,z+4,x-1,72,z+4,'stone_bricks')
    b.fill(x-5,73,z+4,x-1,76,z+4,'white_terracotta')
    b.fill(x+1,71,z-4,x+5,72,z-4,'stone_bricks')
    b.fill(x+1,73,z-4,x+5,73,z-4,'spruce_log[axis=x]')
    b.fill(x+1,74,z-4,x+5,75,z-4,'white_stained_glass_pane')
    b.fill(x+1,76,z-4,x+5,76,z-4,'spruce_fence')
    b.fill(x+3,74,z-4,x+3,76,z-4,'stripped_spruce_log')
    for i in (x-5,x-1):
        b.fill(i,71,z-4,i,72,z-4,'spruce_planks')
        b.fill(i,73,z-4,i,75,z-4,'spruce_fence')
    b.fill(x-5,76,z-4,x-1,76,z-4,'stripped_spruce_log[axis=x]')
    for j in (z-4,z+4):
        for i in (x-6,x,x+6):
            b.set(i,71,j,SILL)
            b.fill(i,72,j,i,76,j,'stripped_spruce_log')
        b.fill(x-6,77,j,x+6,77,j,'stripped_spruce_log[axis=x]')
    # 绢本东间有横窗，西间连续粉壁。台屋顶面较三间屋素，两山边垄高出屋面。
    # 脊高取画面屋宽约三成，保留两间共一脊。石印本的密瓦线未当作分垄。
    for j in range(-5,6):
        level=78+(5-abs(j))//2
        d='north' if j>0 else 'south'
        for i in range(-7,8):
            if i in (-6,6):
                b.fill(x+i,78,z+j,x+i,level,z+j,'white_terracotta')
            elif i==0 or j==0:
                b.fill(x+i,78,z+j,x+i,level,z+j,'stripped_spruce_log[axis=z]' if i==0 else 'spruce_log[axis=x]')
            if abs(j) in (1,3) and abs(i)<6:
                b.set(x+i,level-1,z+j,'spruce_planks')
            if abs(j)==5:
                b.set(x+i,77,z+j,'spruce_log[axis=x]')
            edge=abs(i)==7
            mat='deepslate_tile' if edge else 'polished_andesite'
            if j%2:
                top=f'{mat}_stairs[facing={d}]'
            else:
                top='deepslate_tiles' if edge else 'polished_andesite'
            b.set(x+i,level,z+j,top)
            if edge or not j:
                b.set(x+i,level+1,z+j,'deepslate_tiles' if edge and not j else 'deepslate_tile_slab')


def _village_rack(b):
    """依绢本取两柱下分脚、两横木、两短立木上托小盖。用途、留存年代均待考。"""
    x,z=2245,334
    for i in (-2,2):
        a=x+i
        b.fill(a,69,z,a,73,z,'dark_oak_fence')
        for sign in (-1,1):
            side=a+sign
            # 侧看前后错一步，正看两个外撇支脚，不在脚间铺台。
            turn='west' if sign==1 else 'east'
            b.set(side,69,z+sign,f'dark_oak_stairs[facing={turn}]')
            b.set(side,69,z,'dark_oak_fence')
            b.set(a,70,z+sign,'dark_oak_fence')
            b.set(a,69,z+sign,'dark_oak_fence')
    for i in (-2,2):
        b.set(x+i,71,z,'dark_oak_log[axis=x]')
        b.set(x+i,73,z,'dark_oak_log[axis=x]')
    b.fill(x-1,71,z,x+1,71,z,'dark_oak_slab[type=top]')
    b.fill(x-1,73,z,x+1,73,z,'dark_oak_slab[type=top]')
    for i in (-1,1):
        b.set(x+i,74,z,'dark_oak_fence')
    for dz,face in ((-1,'south'),(1,'north')):
        b.fill(x-1,75,z+dz,x+1,75,z+dz,f'deepslate_tile_stairs[facing={face}]')
    b.fill(x-1,75,z,x+1,75,z,'deepslate_tiles')
    b.fill(x-1,76,z,x+1,76,z,'polished_deepslate_slab')


def _kenong_east_row(b):
    """样040-1 东贴房，西三格、东二格，前檐错出。分格不直接认定为五间有名堂殿。"""
    from timber import _Frame, _roof
    # 西端与课农轩山墙相邻。两段前后均可出入，保留原主屋山面，不横穿大木。
    for cols,rear,face,door in (((2149,2153,2157,2161),328,336,2155),
                               ((2161,2165,2168),328,334,2163)):
        a,c=cols[0],cols[-1]
        b.fill(a,69,rear-1,c,69,face+1,STONE)
        b.fill(a+1,69,rear,c-1,69,face,'spruce_planks')
        for x in (a,c):
            b.fill(x,70,rear,x,71,face,STONE)
            b.fill(x,72,rear,x,73,face,'white_terracotta')
        for s,z in ((-1,rear),(1,face)):
            turn='south' if s<0 else 'north'
            b.fill(door-1,69,z+s,door+1,69,z+s,f'stone_brick_stairs[facing={turn}]')
            for x0,x1 in zip(cols,cols[1:]):
                if x0<door<x1:
                    b.fill(x0+1,70,z,x1-1,72,z,'air')
                else:
                    b.fill(x0+1,70,z,x1-1,71,z,'mud_bricks')
                    b.fill(x0+1,72,z,x1-1,73,z,'white_stained_glass_pane')
                    if x1-x0==4:
                        b.fill(x0+2,72,z,x0+2,73,z,'stripped_spruce_log')
            b.fill(a,73,z,c,73,z,'spruce_fence')
            b.fill(a,74,z,c,74,z,'stripped_spruce_log[axis=x]')
            for x in cols:
                b.set(x,70,z,SILL)
                b.fill(x,71,z,x,73,z,'stripped_spruce_log')
                b.fill(x,74,rear,x,74,face,'dark_oak_log[axis=z]')
    # 茅舍见绢本，具体哪一栋用茅无定证。此处取一段草色坡面与相邻灰瓦区分。
    for j in range(-5,6):
        h=75+(5-abs(j))//2
        z=332+j
        for x in range(2149,2162):
            if abs(j)==5:
                block='oak_stairs[facing=north]' if j>0 else 'oak_stairs[facing=south]'
            elif j==0:
                block='stripped_spruce_log[axis=x]'
            else:
                block='packed_mud' if j%2 else 'stripped_oak_log[axis=x]'
            if h>75 and (abs(j)%2 or x in (2149,2161)):
                b.fill(x,75 if x in (2149,2161) else h-1,z,x,h-1,z,
                       'white_terracotta' if x in (2149,2161) else 'oak_planks')
            b.set(x,h,z,block)
            if x in (2149,2153,2157,2161):
                b.set(x,h+1,z,'spruce_slab')
    _roof(_Frame(b,2165,331,'s'),75,8,7,1,'juan','gray','service',(-4,0,3))
    # 样040-1 东贴房前有一折等长台沿，折外另有一条岸石。绢本、画谱及刻图
    # 皆见东段低屋前短踏，未依早图给两段分派旧屋名。两列台脚错两格。
    for a,c,face,door in ((2150,2161,336,2155),(2162,2168,334,2163)):
        for x in range(a,c+1):
            if abs(x-door)>1:
                b.set(x,69,face+1,'polished_andesite')
            else:
                b.set(x,69,face+1,'polished_andesite_stairs[facing=north]')
                b.set(x,68,face+2,'andesite')
            b.set(x,68,face+1,'stone_bricks')
        for i in (-1,1):
            u=door+2*i
            b.set(u,73,face+1,'spruce_stairs[facing=north,half=top]')
    # 借干岸表面示石脉，不把水粉画中红栏、绢本旧阁的登舟台移到嘉庆房前。
    # 门前有空坪，挑选与现岸路不相抵的两条通缝，不推定车行。
    for a,c in ((2151,2153),(2157,2161),(2165,2168)):
        for x in range(a,c+1):
            b.set(x,68,341,'tuff')
            b.set(x,68,342,'andesite' if x%2 else 'mossy_cobblestone')
            b.set(x,69,341,'tuff' if x in (2152,2158,2160,2167) else 'andesite_slab')
            if x in (2152,2153,2158,2161,2166):
                b.set(x,69,342,'cobblestone_slab')
    for x in (2154,2155,2156,2162,2163,2164):
        b.fill(x,68,339,x,68,345,'coarse_dirt')


def _village_creek_gate(b):
    """三间挑台以西院内叠石与临溪小口。留下向南通行的门道。"""
    for x,z,h in ((2179,336,1),(2180,336,2),(2180,337,3),(2181,337,2),
                  (2180,338,1),(2181,338,1),(2182,337,1)):
        b.fill(x,69,z,x,68+h,z,'tuff' if (x+z)%2 else 'andesite')
    b.set(2181,71,337,'mossy_cobblestone_slab')
    b.set(2180,71,336,'andesite_stairs[facing=south]')
    for x in (2179,2185):
        b.set(x,69,345,SILL)
        b.fill(x,70,345,x,72,345,'stripped_spruce_log')
    b.fill(2179,73,345,2185,73,345,'dark_oak_log[axis=x]')
    for x in range(2178,2187):
        b.set(x,74,345,'spruce_planks')
        for s in (-1,1):
            b.set(x,74,345+s,'spruce_slab')
    for a,c in ((2176,2178),(2186,2188)):
        b.fill(a,69,345,c,70,345,'bamboo_fence')
    b.fill(2181,68,344,2183,68,346,'coarse_dirt')
    for x in (2180,2184):
        b.fill(x,68,351,x,68,353,'mossy_cobblestone')
    # 接原驳岸的短石基落在陆侧，旧临水面和下层河床均不动。
    b.fill(2180,64,351,2184,67,352,STONE)
    b.fill(2181,67,351,2183,67,353,STONE)
    b.fill(2181,68,351,2183,68,353,'gravel')


def _village_bent_yard(b):
    """样040-1东端转角。三间近等分，最东一间北接两格。两段檐面朝院内。"""
    from timber import _Frame, _roof
    post='stripped_spruce_log'
    beam=post+'[axis=z]'
    tie=post+'[axis=x]'
    # 北侧朱线从西邻退进一折，单口略靠西。竹栅用绢本东村口之意。
    b.fill(2204,69,315,2204,71,315,post)
    for a,c in ((2205,2211),(2215,2231)):
        b.fill(a,69,315,c,71,315,'bamboo_fence')
    for x in (2211,2215):
        b.fill(x,69,315,x,73,315,post)
    b.fill(2211,73,315,2215,73,315,tie)
    b.fill(2210,74,315,2216,74,315,'spruce_slab')
    b.fill(2231,69,316,2231,71,316,post)
    # 东端北伸两间。柱线 317、323、330，进深七格，西檐外留一步石沿。
    b.fill(2231,69,317,2239,69,330,'stone_bricks')
    b.fill(2233,69,318,2238,69,329,'spruce_planks')
    b.fill(2230,69,325,2230,69,328,'stone_brick_stairs[facing=east]')
    for z in (317,330):
        b.fill(2232,70,z,2239,74,z,'white_terracotta')
        b.fill(2232,70,z,2239,71,z,'stone_bricks')
    for x in (2232,2239):
        b.fill(x,75,317,x,75,330,beam)
        for lo,hi in ((318,322),(324,329)):
            if x==2232 and lo==324:
                # 院内向西落扇，南间留进出口。窗格、开扇属推定。
                b.fill(x,70,lo,x,73,hi,'air')
                for z in (lo,hi):
                    turn=x-1 if z==lo else x+1
                    b.fill(x,70,z,turn,71,z,'spruce_planks')
                    b.fill(x,72,z,turn,73,z,'spruce_fence')
                b.fill(x,74,lo,x,74,hi,'spruce_fence')
                continue
            b.fill(x,70,lo,x,71,hi,'mud_bricks')
            if x==2239:
                b.fill(x,72,lo,x,74,hi,'white_terracotta')
                continue
            b.fill(x,71,lo,x,71,hi,beam)
            b.fill(x,72,lo,x,73,hi,'white_stained_glass_pane')
            b.fill(x,72,320,x,73,320,post)
            b.fill(x,74,lo,x,74,hi,'spruce_fence')
        for z in (317,323,330):
            b.set(x,70,z,SILL)
            b.fill(x,71,z,x,74,z,post)
    for z in (317,323,330):
        b.fill(2231,75,z,2240,75,z,tie)
        b.set(2231,74,z,'spruce_stairs[facing=east,half=top]')
    # 内架在两间分界线上，沿窗通行，不给房间强配用途。
    b.fill(2233,74,323,2238,74,323,tie)
    b.fill(2238,70,323,2238,73,323,post)
    b.fill(2237,70,323,2237,73,323,'spruce_fence')
    b.fill(2236,70,323,2236,74,323,post)
    _roof(_Frame(b,2236,323,'w'),76,14,8,1,'juan','gray','service',(-6,0,7))
    # 南列三间为 6、6、6。东尽间前墙兼作短翼山墙，台口两边留落脚的转身处。
    _north_farmhouse(b,2230,334,'n',(-9,-3,3,9),'elbow')
    b.fill(2232,70,330,2239,74,330,'white_terracotta')
    b.fill(2232,70,330,2239,71,330,'stone_bricks')
    for x in (2232,2233,2239):
        b.set(x,70,330,SILL)
        b.fill(x,71,330,x,74,330,post)
    b.fill(2232,75,330,2239,75,330,tie)
    # 短翼卷脊压入南列北坡。交接的椽上设整垫瓦，脊端不悬在半砖上。
    b.fill(2233,76,329,2238,76,329,'deepslate_tiles')
    b.fill(2235,77,329,2236,77,331,'deepslate_tiles')
    b.fill(2231,69,325,2231,69,328,'polished_andesite')
    # 两梢后檐短隔止于梁下。留通间，房中不另置炉灶。
    for x in (2227,2233):
        b.fill(x,70,335,x,74,335,post)
        b.fill(x,70,336,x,73,337,'spruce_fence')
        b.fill(x,74,335,x,74,337,beam)


def _north_yards(b):
    """样040-1、样1203。课农轩以东，先后两列错落，东院转角下横上直。"""
    from timber import _Frame, _roof
    # 后排三间、窄接间、再三间。接间按穿门处理，北通田埂。
    _north_farmhouse(b,2172,315,'s',(-8,-3,3,8),'porch')
    _north_farmhouse(b,2196,320,'s',(-8,-3,3,8),'rear')
    for x in (2181,2187):
        for z in (312,318):
            b.set(x,69,z,SILL)
            b.fill(x,70,z,x,74,z,'stripped_spruce_log')
        b.fill(x,74,312,x,74,318,'dark_oak_log[axis=z]')
    for z in (312,318):
        b.fill(2181,74,z,2187,74,z,'stripped_spruce_log[axis=x]')
    _roof(_Frame(b,2184,315,'s'),75,7,7,1,'juan','gray','service',(-3,3))
    # 西配房两间，东边临水三间木台。隔墙上留一门，篱下向水口留缝。
    _north_farmhouse(b,2173,337,'e',(-6,0,6),'short')
    _north_farmhouse(b,2196,352,'s',(-9,-3,3,9),'jetty')
    # 样040-1 纵隔自后屋西山连至水边三间。中间单口约半间，仍接旧东西院路。
    for lo,hi in ((326,328),(334,346)):
        b.fill(2188,69,lo,2188,71,hi,'bamboo_fence')
    b.fill(2188,70,325,2188,71,325,'bamboo_fence')
    b.fill(2188,70,347,2188,71,347,'bamboo_fence')
    for z in (329,333):
        b.fill(2188,69,z,2188,73,z,'stripped_spruce_log')
    b.fill(2188,73,329,2188,73,333,'spruce_log[axis=z]')
    b.fill(2187,74,328,2189,74,334,'spruce_slab')
    b.fill(2188,74,328,2188,74,334,'spruce_planks')
    _village_bent_yard(b)
    # 画中东段露木栅、竹篱。角房以东的小架不赋予未经证实的农事功能。
    # 样040-1 的淡斜线与样1704的曲线，南侧临水屋东山折向角房西南隅。
    # 沿用短篱，起止贴两处台基。中间五格保留为通岸口，不推定有门楼。
    for leg in (((2206,346),(2207,346),(2207,345),(2208,345),(2208,344),
                 (2209,344),(2209,343),(2210,343),(2211,343)),
                ((2217,341),(2218,341),(2218,340),(2219,340),(2220,340))):
        for u,v in leg:
            if (u,v) in (leg[0],leg[-1]):
                b.fill(u,69,v,u,71,v,'stripped_oak_log')
            else:
                b.fill(u,69,v,u,70,v,'bamboo_fence')
    _village_rack(b)
    # 御製圆明园诗第三册北远山村折页。两座水边屋间岸石高低不齐，留树根和岸路。
    for x,z,h in ((2223,353,2),(2224,353,1),(2225,353,1),(2225,354,2),(2227,354,1),
                  (2226,354,1),(2230,353,1),(2231,353,3),(2231,354,2),(2232,353,1),
                  (2233,352,1),(2233,353,2),(2234,353,1)):
        b.fill(x,68,z,x,68+h,z,'andesite' if (x+z)%3==0 else 'tuff')
    # 沿旧土岸露出石脚，下止水面上一格，分两丛，不封成直墙。
    for x in (2225,2226,2227,2230,2231,2232,2233,2234):
        b.fill(x,66,355,x,67,355,'andesite' if x%2 else 'tuff')
        if x in (2227,2232,2234):
            b.set(x,68,355,'andesite_stairs[facing=north]')
        else:
            b.set(x,68,355,'tuff')
    b.set(2223,71,353,'andesite_stairs[facing=west]')
    b.set(2225,71,354,'mossy_cobblestone_slab')
    b.set(2231,72,353,'andesite_slab')
    b.set(2233,71,353,'andesite_stairs[facing=north]')
    _village_stone_pair(b)
    # 最东单间，高地临林，位置服从晚图。保留向北绕至水口的空地。
    # 样040-1 东端单间与石台屋之间隔岸地。前檐后退约三成，保留台脚、旧脊和入口。
    _north_farmhouse(b,2277,332,'s',(-3,3),'porch')
    b.fill(2275,70,335,2279,73,336,'air')
    b.fill(2276,74,336,2278,74,336,'air')
    for x in (2274,2280):
        b.fill(x,72,335,x,73,335,'air')
        b.set(x,70,335,'polished_andesite')
        b.set(x,71,335,'spruce_fence')
        b.set(x,74,335,'dark_oak_fence')
    b.fill(2275,69,336,2279,69,336,SILL)
    # 样040-1北折线入翼房，下端斜线收在南排西山。只接原短篱的端部。
    b.fill(2231,69,317,2231,71,317,'stripped_spruce_log')
    b.fill(2231,72,317,2232,72,317,'stripped_spruce_log[axis=x]')
    b.fill(2220,69,339,2220,70,339,'bamboo_fence')
    b.fill(2221,69,339,2221,71,339,'stripped_oak_log')
    b.set(2221,72,339,'oak_stairs[facing=north,half=top]')


def _north_farm_tracks(b):
    """北田保持原沟水。两块畦地各添细埂，跨沟处用一块低木板。"""
    for x0,x1,z in ((2008,2240,246),(2112,2240,282)):
        for x in range(x0+1,x1):
            soil=b.get(x,68,z)
            if soil and soil.startswith('water'):
                b.set(x,68,z,'spruce_slab[type=top,waterlogged=true]')
            elif soil and soil.startswith('farmland'):
                b.set(x,69,z,'air')
                b.set(x,68,z,'coarse_dirt')
    # 村北里畦。原田沟是并列的盲沟。借田内第一行连通八沟，不向围墙或外溪引水。
    # 照画作错列短畦，渠线和踏板从田塍通行推演，未据诗句添秧马或水车。
    for x in range(2172,2229):
        b.set(x,69,269,'air')
        b.set(x,68,269,'spruce_slab[type=top,waterlogged=true]' if x%8==0 else 'water[level=0]')
    for lo,hi,z in ((2168,2200,276),(2200,2224,274),(2176,2192,292),(2192,2216,290)):
        for x in range(lo+1,hi):
            if x%8==0:continue
            b.set(x,69,z,'air')
            b.set(x,68,z,'spruce_slab[type=top,waterlogged=true]' if x%8==4 else 'packed_mud')
    # 贴沟东侧的一段埂，接两道短塍与原有中横路。
    b.fill(2197,69,276,2197,69,290,'air')
    b.fill(2197,68,276,2197,68,290,'coarse_dirt')
    # 《水村图》诗见首夏插秧。靠篱一带以低株示新秧，原版没有稻种，仍借麦苗。
    # 畦埂、踏板和水沟均不栽植。田中器具随作业来去，不作恒设。
    for x in range(2177,2216):
        for z in range(283,296):
            if (b.get(x,68,z) or '').startswith('farmland'):
                cross=292 if x<2192 else 290
                b.set(x,69,z,'wheat[age=2]' if z>cross else 'wheat[age=4]')
    # 与田塍正交的两条干路，一通后排接间，一通东院。
    for x in (2184,2216):
        b.fill(x,68,261,x,68,267,'coarse_dirt')
    for x,z,u,v in ((2184,297,2182,297),(2182,297,2182,303),(2182,303,2184,305),
                    (2184,305,2184,327),(2216,297,2213,307),(2213,307,2213,345),
                    (2179,331,2196,331),(2196,331,2213,331),
                    (2237,348,2247,348),(2241,337,2241,348),(2241,337,2268,337),(2268,337,2268,345)):
        b.line(x,68,z,u,68,v,'coarse_dirt')
    # 分开留口，田面不围成整圈。绢本题记有竹篱、茅舍。
    for lo,hi in ((2163,2179),(2188,2197),(2203,2211),(2221,2237)):
        b.fill(lo,69,298,hi,69,298,'bamboo_fence')
        for x in (lo,hi):
            b.fill(x,69,298,x,70,298,'bamboo_fence')
    # 《夏日泛舟过北远山村》有骑秧马，非固定陈列。疏篱缺口向田塍敞开。
    b.fill(2199,68,296,2201,68,298,'coarse_dirt')
    for x in range(2267,2270):
        b.fill(x,68,341,x,68,345,'andesite')
    b.fill(2259,68,403,2269,68,403,'andesite')
    b.fill(2259,68,397,2259,68,402,'coarse_dirt')


def _village_east_bridge(b):
    """样1196、1203东端狭口。桥位及木作沿用推拟，水中两处改为通水桩架。"""
    # 保留旧板面、栏位和两条顺水口的跨梁。原两组五格宽双排实木
    # 各只在外排两侧落桩，横枕跨接纵梁。桩底由总装续至河床。
    b.water(2264,349,2272,399)
    for i in range(-28,29):
        z=374+i
        h=68+round(3*(1-(i/28)**2))
        b.fill(2266,h,z,2270,h,z,'spruce_planks')
        if abs(i)==26:
            b.fill(2266,66,z,2270,66,z,'stone')
            b.fill(2266,67,z,2270,67,z,'dark_oak_log[axis=x]')
        elif abs(i)==15:
            b.fill(2266,h-1,z,2270,h-1,z,'dark_oak_log[axis=x]')
            for x in (2266,2270):
                b.fill(x,64,z,x,h-2,z,'dark_oak_log')
        elif abs(i)<26:
            for x in (2267,2269):
                b.set(x,h-1,z,'dark_oak_log[axis=z]')
        for x in (2266,2270):
            post=(i+28)%5==0 or i==28
            b.set(x,h+1,z,'spruce_planks' if post else 'spruce_fence')
            if post:b.set(x,h+2,z,'spruce_slab')
    for s,turn in ((-1,'south'),(1,'north')):
        for d,h in ((25,69),(19,70),(11,71)):
            z=374+s*d
            b.fill(2267,h,z,2269,h,z,f'spruce_stairs[facing={turn}]')
    # 南头东侧转下原放舟岸路。石脚接桥端旧木桩，不改下水位和其背后整格落脚。
    # 外角与转阶同础，靠桥端一格继续下扎，保住 X2272 Z403 水边。
    b.fill(2270,64,402,2270,67,403,STONE)
    b.set(2270,68,403,'andesite_stairs[facing=west]')
    # 现有村东放船点。只接续干岸小径，不据河道图横线添桥。桥脚及水口均留原位。
    # 石踏以东两折均锁在现有干格。放船点及其后一格须为整块，上船脚位不变。
    b.land(2271,400,2271,403,67)
    b.land(2272,400,2272,402,67)
    b.land(2273,399,2273,400,66)
    b.fill(2271,67,400,2271,67,403,'andesite')
    b.set(2272,67,400,'polished_andesite')
    b.set(2273,66,400,'andesite')


def _south_village_tail(b):
    """040-1 南岸东头。三间临溪屋明间前出，东侧纵列北二南三，南排向东错开。"""
    x=2216
    _north_farmhouse(b,x,393,'n',(-9,-4,4,9),'elbow')
    # 样040-1中北向三间，中央台面出四格，两梢只出二格。
    # 绕过中心短阶，两侧都留岸路。屋柱、前出小檐和短阶分列，不塞进山墙。
    b.fill(x-9,69,387,x+9,69,388,'spruce_planks')
    b.fill(x-5,69,385,x+5,69,386,'spruce_planks')
    b.fill(x-2,69,384,x+2,69,384,'stone_brick_stairs[facing=south]')
    for h in (-9,-4,4,9):
        c=385 if abs(h)==4 else 387
        b.set(x+h,70,c,SILL)
        b.fill(x+h,71,c,x+h,73,c,'stripped_spruce_log')
        b.fill(x+h,74,c,x+h,74,389,'spruce_log[axis=z]')
    b.fill(x-9,74,387,x+9,74,387,'stripped_spruce_log[axis=x]')
    b.fill(x-4,74,385,x+4,74,385,'stripped_spruce_log[axis=x]')
    for i in range(-10,11):
        tip=384 if abs(i)<=5 else 386
        b.fill(x+i,75,tip,x+i,75,388,'deepslate_tiles')
        b.set(x+i,75,tip,'deepslate_tile_stairs[facing=south]')
        if tip==384:
            b.set(x+i,76,386,'deepslate_tile_slab')
            b.set(x+i,76,387,'deepslate_tile_stairs[facing=south]')
    # 梢间前与明间侧的过渡，借薄石条表现图示内收的台口。
    for s in (-1,1):
        b.fill(x+5*s,69,385,x+5*s,69,386,'polished_andesite')
        b.fill(x+6*s,69,387,x+9*s,69,387,'polished_andesite')
    # 二间接三间，两段各有院门，分段共一面山墙。屋内用途未定。
    b.fill(2233,68,396,2243,68,406,'packed_mud')
    b.fill(2235,68,407,2245,68,424,'packed_mud')
    _north_farmhouse(b,2238,402,'w',(-5,0,5),'short')
    _north_farmhouse(b,2240,415,'w',(-8,-3,3,8),'row')
    for lo,hi,z in ((2231,2232,404),(2231,2234,415),(2227,2231,386),
                    (2231,2246,394),(2246,2259,399)):
        b.fill(lo,68,z,hi,68,z,'coarse_dirt')
    b.fill(2231,68,386,2231,68,415,'coarse_dirt')
    b.fill(2246,68,394,2246,68,399,'coarse_dirt')


def _village(b):
    # 两岸房院据嘉庆样式。北大屋课农轩取五间二卷、前抱厦，合计约40×40。
    _land(b,575,366,625,374)
    _land(b,585,384,624,395)
    _water(b,577,377,626,382)
    _walk(b,(576,375),(623,375))
    _walk(b,(582,384),(621,384))
    _farm(b,566,346,29,1)
    _farm(b,592,355,16,1)
    _pier(b,596,375,13,5,True)
    _pier(b,613,374,9,5,True)
    # 详图西山止于西厢北端。既有后墙从山脚短折接厢房，不延到南门外。
    _wall(b,(574.5,370.5),(573,370.5),(573,365),(584,365),(584,370.5),
          (583.5,370.5),color='red')
    _guanyin_core(b)
    _guanyin_wings(b)
    _village_house(b)
    _kenong_west(b)
    _kenong_east_row(b)
    _south_bank(b)
    _south_village_tail(b)
    _village_banks(b)
    _north_yards(b)
    _village_creek_gate(b)
    _north_farm_tracks(b)
    _village_east_bridge(b)
    # 图59西南水畔六角观澜亭。乱石脚只落南岸，不延向溪心。
    _walk(b,(582,384),(573,384),(569,387),width=3,mat='gravel')
    for i in range(-9,10):
        for j in range(-8,9):
            q=i*i+j*j
            if q<=49:
                b.fill(2020+i,63,396+j,2020+i,68,396+j,'andesite')
            elif 49<q<=69 and not (i>0 and j<0):
                b.fill(2020+i,64,396+j,2020+i,68+(3*i+j)%3,396+j,
                       'tuff' if (i+j)%3 else 'mossy_cobblestone')
    _guanlan(b)
    # 卷152页111记院里植桑。树种与树形借原版低圆绿冠表示，不侵占抱厦视线。
    for u,v in ((608.5,369.5),(616,373),(619,368),(613,389),(621,388.5)):
        _tree(b,u,v,'mulberry')
    for u,v in ((583,376),(601,376),(607.5,375.5),(621,376),(614,384),(581,383)):
        _tree(b,u,v,'willow')
    for u,v in ((602,367),(604,364),(582,362),(618.5,364.5),(623,364),(627,369)):
        _tree(b,u,v,'flower')
    # 隔溪看课农轩，避开北岸柳叶和舍角。仍沿南岸步道通往溪口木桥。
    _mark(b,'北远山村',592.75,384)
    _village_willow_bank(b)


def _village_willow_bank(b):
    """样040-1，抱厦东边的短石岸。柳根两旁参差收低，溪面不接村屋的桩。"""
    # 原岸脚下仅 2148,354 一格随高处树叶的投影补成方土柱。
    # 岸石落在原岸土上。保住木台下与柳根两翼的水，防止低处踏石再触发补岸。
    b.land(2146,353,2150,353,66)
    b.water(2145,353,2145,353)
    b.water(2151,353,2151,353)
    b.water(2140,354,2140,354)
    b.water(2142,354,2148,354)
    b.water(2136,355,2143,355)
    for x,foot,face,cap in (
        (2146,'tuff','tuff','mossy_cobblestone_slab'),
        (2147,'tuff','andesite','andesite'),
        (2148,'tuff','mossy_cobblestone','stone_slab'),
        (2149,'stone','stone','andesite'),
        (2150,'stone','gravel',None),
    ):
        b.set(x,65,353,foot)
        b.set(x,66,353,face)
        if cap:b.set(x,67,353,cap)
    for x,face in ((2147,'andesite_slab'),(2149,'stone_slab')):
        b.set(x,67,352,'tuff')
        b.set(x,68,352,face)
    # 石线西抵抱厦，东向低滩渐没。只换原岸露出的侧面，不把两翼铺入水中。
    for x,z,h,mat in ((2142,353,66,'tuff'),(2143,353,67,'andesite'),
                      (2144,352,67,'andesite'),(2145,352,66,'mossy_cobblestone'),
                      (2146,352,66,'tuff'),(2150,352,67,'tuff'),
                      (2151,352,67,'stone'),(2152,352,66,'andesite'),
                      (2153,352,66,'tuff'),(2155,352,66,'andesite')):
        b.fill(x,65,z,x,h,z,mat)


def _overhanging_gable(b,u,v,w,d,study=False):
    """悬山。基于两坡硬山瓦面向两山续挑两格，不加垂脊外的斜坡。"""
    x,z=P(u,v)
    _hall(b,u,v,w,d,5 if study else 7,'study' if study else 'garden','gable',
          facing='s' if study else 'n',base=2,h=8,overhang=2,interior=study)
    _extend_gable(b,x,z,w,d,77)


def _extend_gable(b,x,z,w,d,eave):
    for s in (-1,1):
        a=x+s*(w//2)
        for j in range(-d//2-1,d//2+3):
            for y in range(eave,90):
                m=b.get(a,y,z+j) or ''
                if m.startswith(('polished_deepslate','deepslate_tile')):
                    b.set(a+s,y,z+j,m)
                    b.set(a+2*s,y,z+j,'polished_deepslate' if y>eave else OAK)
            if j in (-d//2+1,0,d//2):
                b.fill(a,eave,z+j,a+2*s,eave,z+j,'dark_oak_log[axis=x]')


def _qiyin_shore140(b):
    """样1702南页。池西隔廊脚与大池分界，东弧墙内留地，石唇、坡隙高低推拟。"""
    # 廊西近水的断面，石脚下收到水底。原柱位和两处水深不动。
    foot=[(2220,655),(2219,656),(2219,657),(2218,658)]
    foot.extend((2218,z) for z in range(660,674))
    for x,z in foot:
        for y in (64,65):
            if b.get(x,y,z)==STONE:
                b.set(x,y,z,('andesite','tuff','stone','andesite','mossy_cobblestone')[(z//2+y+x)%5])
    # 折廊下与池东的几簇矶石，石根依岸，水上一二层局部探出。
    for x,z,dx,dz,rock in ((2230,670,0,-1,'andesite_slab'),(2231,670,0,-1,'tuff'),
                           (2233,669,0,-1,'andesite'),(2234,669,0,-1,'mossy_cobblestone'),
                           (2235,669,0,-1,'stone_slab'),(2241,672,1,0,'tuff'),
                           (2241,673,1,0,'andesite_slab'),(2240,675,1,0,'stone_slab'),
                           (2225,674,-1,0,'andesite_slab'),(2224,677,-1,0,'andesite')):
        if (b.get(x,65,z)=='water' and b.get(x,66,z)=='cave_air'
                and b.get(x+dx,66,z+dz) in ('andesite','tuff','stone','mossy_cobblestone')):
            b.set(x,66,z,rock)
    for x,z,rock in ((2231,670,'andesite_slab'),(2233,669,'tuff'),
                     (2234,669,'stone_slab'),(2241,672,'stone_slab'),(2224,677,'andesite_slab')):
        if b.get(x,66,z) in ('andesite','tuff','mossy_cobblestone') and b.get(x,67,z)=='cave_air':
            b.set(x,67,z,rock)
    # 东山脚原矩形砖基只收露头，保留石脊、弧墙与墙内通行的余地。
    for x in range(2246,2251):
        for z in range(660,680):
            if b.get(x,68,z)==STONE and not b.get(x,69,z):
                edge=x==2246 and z in (662,663,667,670,676)
                soil='coarse_dirt' if x==2247+(z//4)%2 or (x==2247 and z%7<3) else 'grass_block'
                b.set(x,68,z,'andesite' if edge else soil)
    # 沿低处添散石衔接两级，不凿通石脊或开墙。
    for x,y,z,rock in ((2246,68,680,'andesite_slab'),(2247,68,680,'stone_slab'),
                       (2245,69,669,'andesite_slab'),(2244,69,670,'stone_slab'),
                       (2243,69,671,'andesite_slab')):
        if not b.get(x,y,z):
            b.set(x,y,z,rock)


def _kuoran_rock_pool(b):
    """样1702。小水面在绮吟堂正北，西、北有折廊，岸脚与大池分开。"""
    b.land(2218,660,2245,685)
    # 图97南页。南岸留堂后阶前的窄道，石驳北缘贴着斜廊下面。
    # 水线参考同园大池，深度及水底铺石推拟。未画通大池的明沟。
    rows=((2232,2237),(2230,2239),(2229,2240),(2228,2241),(2227,2241),
          (2226,2241),(2225,2240),(2225,2240),(2224,2239),(2224,2238),
          (2226,2237),(2229,2235))
    pool=set()
    for z,(l,r) in enumerate(rows,668):
        b.water(l,z,r,z)
        pool.update((x,z) for x in range(l,r+1))
    for x in range(2218,2246):
        for z in range(660,686):
            if (x,z) in pool:
                depth=1+int(all((x+i,z+j) in pool for i,j in ((1,0),(0,1),(-1,0),(0,-1))))
                b.fill(x,61,z,x,65-depth,z,'andesite' if (x+z)%3 else 'gravel')
                b.fill(x,66-depth,z,x,65,z,'water')
                b.fill(x,66,z,x,69,z,'cave_air')
                continue
            # 沿西廊与折回的两面收岸，外大池的石脚止于廊西。
            edge=any((x+i,z+j) in pool for i in (-1,0,1) for j in (-1,0,1))
            b.fill(x,61,z,x,65,z,STONE)
            b.fill(x,66,z,x,68,z,'andesite' if x<=2222 or edge else 'dirt')
            b.set(x,68,z,'grass_block' if x>2222 and not edge else 'andesite')
            if edge:
                high=67 if z==680 and 2230<=x<=2234 else 67+((x*7+z)%3)
                for y in range(65,high+1):
                    b.set(x,y,z,('tuff','andesite','mossy_cobblestone','stone')[(x//2+y+z)%4])
                if high==67:b.set(x,68,z,'andesite_slab')
                elif high==68 and (x+z)%2:b.set(x,69,z,'stone_slab')
            elif x==2218:b.set(x,67,z,'mossy_cobblestone' if z%4==2 else 'tuff')
    # 采芝径西南的石脚。图97在大池和坡廊之间画两脉山石，图95见临水小崖。
    # 沿岸作错落壁面，不把廊下实地修成方形月台。最高处仍低于亭坪。
    toe=(2235,2234,2233,2230,2228,2227,2227,2226,2223,2222,
         2221,2220,2220,2219,2219,2220,2219,2219,2218,2218)
    for c,left in enumerate(toe,640):
        right=2236 if c<=649 else 2245
        b.land(left,c,right,c)
        for a in range(left,right+1):
            up=min(4,a-left)
            high=66+up+round(.7*sin(a+c*.9))
            b.fill(a,61,c,a,high-3,c,STONE)
            for y in range(high-2,high+1):
                b.set(a,y,c,('tuff','andesite','mossy_cobblestone','stone')[(a//2+c//3-y)%4])
    for ax,az,rx,rz,peak in ((2234,645,2,4,74),(2230,646,2,3,74),
                              (2229,650,3,4,75),(2228,654,2,3,74),
                              (2225,656,2,2,72),(2226,658,2,3,72),
                              (2222,654,2,3,71),(2221,660,3,4,71),
                              (2220,664,2,3,69),(2219,668,1,2,69),
                              (2241,651,4,2,72)):
        for a in range(ax-rx,ax+rx+1):
            for c in range(az-rz,az+rz+1):
                d=((a-ax)/rx)**2+((c-az)/rz)**2
                if d>1 or (c<660 and a<toe[c-640]):continue
                high=peak-round(3*d+.75*sin(1.5*a+c))
                if high<68:continue
                for y in range(67,high+1):
                    if b.get(a,y,c) and y<=70:continue
                    m=('tuff','andesite','stone','mossy_cobblestone','andesite')[(y//2+a+c//2)%5]
                    b.set(a,y,c,m)
    # 低处的贴水岩脚和上层石棱错一格。
    for a,c,h in ((2218,661,67),(2218,663,68),(2218,664,69),(2218,665,69),
                  (2218,666,68),(2218,667,67),(2218,670,69),(2218,671,68)):
        b.fill(a,65,c,a,h,c,'tuff' if c%3 else 'andesite')
        b.set(a,h,c,'mossy_cobblestone' if c%2 else 'stone_slab')
    # 由堂明间北出，下短蹬折西投廊。旧横廊穿过图上的小池，改为露地。
    for z in range(682,686):
        b.fill(2223,68,z,2241,68,z,'andesite')
        b.fill(2224,69,z,2241,72,z,'air')
        b.fill(2224,68,z,2233,68,z,'smooth_stone' if z in (683,684) else SILL)
    b.fill(2223,69,682,2223,69,684,'stone_brick_stairs[facing=west]')
    # 廊外北折贴石脊。短崖临水，依图95把几个山头从柱基下挑出。
    for ax,az,rx,rz,peak in ((2224,665,3,3,71),(2227,663,4,3,72),
                              (2231,662,4,2,72),(2233,658,2,4,73),
                              (2238,659,4,2,72),(2244,659,4,2,72),
                              (2243,667,2,4,71),(2245,673,2,4,71),
                              (2242,678,2,3,70)):
        for a in range(ax-rx,ax+rx+1):
            for c in range(az-rz,az+rz+1):
                d=((a-ax)/rx)**2+((c-az)/rz)**2
                if d>1 or (a,c) in pool:continue
                high=peak-round(3*d+.65*sin(a*1.9+c))
                if high<68:continue
                b.fill(a,61,c,a,high-2,c,STONE)
                b.set(a,high-1,c,'andesite' if (a+c)%4 else 'tuff')
                b.set(a,high,c,'tuff' if (a+c)%3 else 'mossy_cobblestone')


def _caizhi_slope(b):
    """图97。绮吟堂西山廊一直北上，绕小水面两斜跨，再两次方折到采芝径东侧。"""
    axis=[(2220,z) for z in range(687,675,-1)]
    axis.extend(((2221,675),(2221,674),(2222,673),(2222,672),(2223,671),
                 (2223,670),(2224,669),(2224,668),(2225,668),(2226,667),
                 (2227,667),(2228,667),(2229,667),(2230,666),(2231,666),
                 (2232,666),(2233,666),(2234,665),(2235,665),(2236,665)))
    axis.extend((2236,z) for z in range(664,655,-1))
    axis.extend((x,656) for x in range(2237,2256))
    axis.extend((2255,z) for z in range(655,644,-1))
    def grade(x,z):
        if x<=2226:return 69+int(z<=679),'north' if z==679 else None
        if z>=663:return 70+int(x>=2228)+int(x>=2233),'east' if x in (2228,2233) else None
        if x<=2239:return 72+int(z<=660),'north' if z==660 else None
        if z>=653:return 73+int(x>=2242)+int(x>=2250),'east' if x in (2242,2250) else None
        return 75+int(z<=650),'north' if z==650 else None
    cover={}
    for i,(x,z) in enumerate(axis):
        for j in range(-3,4):
            for k in range(-3,4):
                a,c=x+j,z+k
                if c<645 or c>687:continue
                v=max(abs(j),abs(k)),j*j+k*k,i
                if v<cover.get((a,c),(9,)):cover[a,c]=v
    deck={q for q,(d,_,_) in cover.items() if d<=2}
    rail={q for q in deck if any((q[0]+i,q[1]+j)not in deck for i,j in ((1,0),(-1,0),(0,1),(0,-1)))}
    rail.difference_update((x,687)for x in range(2219,2222))
    rail.difference_update((2222,z)for z in range(682,685))
    rail.difference_update((x,645) for x in (2254,2255,2256))
    posts={(x,z) for x in (2218,2222) for z in (687,685,681,677)}
    posts.update(((2218,674),(2220,671),(2222,667),(2224,665),(2228,664),
                  (2232,663),(2224,674),(2227,670),(2230,669),(2234,668),
                  (2238,667),(2238,663),(2238,659),(2223,677),(2234,660),(2234,654)))
    # 图97上段直廊在转角之间有四个横跨。亭南到方转有三条内分线，计四跨。
    # 三个内角自身的四邻都是廊板，按外缘筛柱会漏掉榀脚。收回内角，通道中线不偏。
    rail.update(((2222,677),(2238,658),(2253,654)))
    posts.difference_update(((2223,677),(2238,659),(2238,663)))
    posts.update(((2238,661),(2238,664)))
    posts.update((x,z) for x in (2238,2241,2245,2249,2253,2257) for z in (654,658))
    posts.update((x,z) for x in (2253,2257) for z in (645,647,649,652,654))
    for (x,z),(d,_,index) in cover.items():
        h,face=grade(x,z)
        cross=(2225<=x<=2236 and z>=663) or (z<=659 and x>=2239 and z>=654)
        beam='z' if cross else 'x'
        if d<=2:
            b.fill(x,61,z,x,h-1,z,'andesite' if (x+z)%3 else 'tuff')
            if h>=71:b.set(x,h-1,z,'dark_oak_log[axis='+beam+']')
            b.set(x,h,z,'stone_brick_stairs[facing=%s]'%face if face and (x,z) not in rail else SILL)
            b.fill(x,h+1,z,x,h+5,z,'air')
            if (x,z) in rail:
                if (x,z) in posts:
                    b.set(x,h+1,z,'smooth_stone')
                    b.fill(x,h+2,z,x,h+4,z,'stripped_mangrove_log')
                    b.set(x,h+5,z,GREEN)
                else:
                    b.set(x,h+1,z,'dark_oak_fence')
                    b.set(x,h+5,z,'stripped_dark_oak_log[axis='+('x' if cross else 'z')+']')
                    # 下坡临水、上坡向东的短划连续，沿边分设断续花心，不封向大池的栏外。
                    if (2222<=x<=2227 and 670<=z<=681 or
                        2227<=x<=2236 and z>=667 or z==658 or x==2238 and z>=659 or
                        x==2257 and z<=654):
                        b.set(x,h+4,z,'mangrove_fence')
                        if (x+z)%3==0:b.set(x,h+3,z,'dark_oak_fence')
            if d<2 and (index%4==2 or face):
                b.set(x,h+6,z,'dark_oak_log[axis=%s]'%beam)
        if z==645:continue
        y=h+8-(d+1)//2
        if z==646:y=max(y,83)
        b.set(x,y-1,z,OAK)
        b.set(x,y,z,'polished_deepslate' if d==0 else 'deepslate_tile_slab' if d in (1,3) else 'deepslate_tiles')
        if d==3 and z>=648:
            ax,az=axis[index]
            vx,vz=x-ax,z-az
            facing=('east' if vx<0 else 'west') if abs(vx)>abs(vz) else ('south' if vz<0 else 'north')
            b.set(x,y-1,z,'dark_oak_stairs[half=top,facing='+facing+']')
        if d==0 and (x,z) in ((2224,668),(2236,665),(2236,656),(2255,656)):
            b.set(x,y+1,z,'polished_deepslate_slab')
    # 西廊入口与北阶同层，过三格口先上平步再登坡。
    b.fill(2222,70,682,2222,73,684,'air')
    b.fill(2222,74,682,2222,74,684,'dark_oak_log[axis=z]')
    for x,z in sorted(rail & posts):
        h,_=grade(x,z)
        for dx,dz,face in ((1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')):
            q=x+dx,z+dz
            if q not in deck or q in rail or cover[q][0]!=1:continue
            ht,_=grade(*q)
            if ht==h:
                b.set(q[0],h+5,q[1],'dark_oak_stairs[half=top,facing='+face+']')
                b.set(q[0],h+6,q[1],'stripped_dark_oak_log[axis='+('x' if dx else 'z')+']')


def _caizhi_roof(b,x,z):
    """图95及烫样侧照，方亭单檐四脊。檐口与旧廊檩同高，按斜视轮廓估举折。"""
    # 自檐心向顶按半格计。角部在最外三圈稍起，四道斜脊通到宝顶下。
    rise=(0,1,2,3,4,5,6,7,8,9,10,12)
    for i in range(-11,12):
        for j in range(-11,12):
            r=max(abs(i),abs(j))
            flank=abs(abs(i)-abs(j))
            hip=flank==0
            k=rise[11-r]+int(hip)
            if r>=10:k+=max(0,r-9-flank)
            y=84+k//2
            if y>84:b.set(x+i,y-1,z+j,'deepslate_tiles')
            if hip and r<=8:b.set(x+i,y-2,z+j,OAK)
            tile=('polished_deepslate' if hip else 'deepslate_tiles')
            slab=('polished_deepslate_slab' if hip else 'deepslate_tile_slab')
            b.set(x+i,y,z+j,tile if k%2 else slab)
    b.set(x,91,z,'polished_deepslate_slab')


def _caizhi(b):
    """方亭采芝径。北题签尚见前二字，东侧廊柱直通岩洞。借用外檐三分格。"""
    x,z=2248,636
    # 山石在西面陡下接池。东廊前后各有开口。外围铺面留出一格落水。
    for i in range(-11,12):
        for j in range(-13,14):
            a,c=x+i,z+j
            if i>=5 and j>=10:continue
            d=max(abs(i)-9,abs(j)-9,0)
            h=76-min(7,2*d+(i+j)%2) if d else 76
            mat='andesite' if (2*i+j)%5<2 else 'tuff'
            b.fill(a,67,c,a,h,c,mat)
            if d:
                if j<=-10 and abs(i)<=2: b.fill(a,h,c,a,76,c,SILL)
                elif i<=-9 or j>=10:
                    b.fill(a,69,c,a,h-1,c,'stone' if i%3 else 'andesite')
                    if (i+j)%4==1:b.set(a,h,c,'mossy_cobblestone')
            else:
                b.set(a,h,c,'stone_bricks' if max(abs(i),abs(j))<6 else SILL)
    for s in (-1,1):
        for d in (0,1):
            def pt(i,y,j):
                return (x+i,y,z+j*s) if d==0 else (x+j*s,y,z+i)
            axis='z' if d else 'x'
            for j in (5,9):
                b.fill(*pt(-j,82,j),*pt(j,82,j),f'dark_oak_log[axis={axis}]')
                b.fill(*pt(-j,83,j),*pt(j,83,j),OAK)
            for i in (-9,-5,5,9):
                b.set(*pt(i,77,9),'smooth_stone')
                b.fill(*pt(i,78,9),*pt(i,81,9),'stripped_mangrove_log')
                b.set(*pt(i,81,9),GREEN)
                b.set(*pt(i,83,10),OAK)
            # 外廊西望池面。南、北通入，东跨接爬山廊。
            for i in range(-8,9):
                if abs(i)==5 or (not d and (abs(i)<3 or i>5)):continue
                b.set(*pt(i,77,9),'dark_oak_fence')
            # 查勘有“窗心糊饰”。背东一面收实，两次间用槛窗，南北穿行。
            for i in range(-5,6):
                if abs(i) in (2,5):
                    b.fill(*pt(i,77,5),*pt(i,81,5),'stripped_dark_oak_log')
                elif abs(i)>2 or (d and s>0):
                    b.set(*pt(i,77,5),'spruce_planks')
                    b.set(*pt(i,78,5),'mangrove_planks')
                    b.fill(*pt(i,79,5),*pt(i,80,5),'white_stained_glass_pane')
                    b.set(*pt(i,81,5),'dark_oak_fence')
                else:
                    b.set(*pt(i,81,5),'stripped_warped_stem')
            b.fill(*pt(-9,83,5),*pt(9,83,5),f'dark_oak_log[axis={axis}]')
    # 卷152页120述亭内供吕祖。靠东只取一座低案与背板，不作造像、器具或题字。
    b.fill(x+4,77,z-1,x+4,80,z+1,'mangrove_planks')
    for j in (-2,2):b.set(x+3,77,z+j,'dark_oak_fence')
    b.fill(x+3,78,z-2,x+3,78,z+2,'dark_oak_slab[type=top]')
    b.fill(x-1,82,z-9,x+1,82,z-9,GREEN)
    # 亭东两列对开阔处。上部短穿枋分承一二进屋面，内圈露出井字梁。
    for d in (-1,1):
        for i in (-5,0,5):
            b.fill(x+i,83,z+5*d,x+i,83,z+9*d,'dark_oak_log[axis=z]')
            b.fill(x+5*d,83,z+i,x+9*d,83,z+i,'dark_oak_log[axis=x]')
        for i in (-2,2):
            b.fill(x+i,84,z-5,x+i,84,z+5,'spruce_log[axis=z]')
            b.fill(x-5,84,z+i,x+5,84,z+i,'spruce_log[axis=x]')
        for i in (-8,-6,6,8):
            b.set(x+9*d,81,z+i,'dark_oak_fence')
            b.set(x+i,81,z+9*d,'dark_oak_fence')
        for j in (-4,-3,3,4):
            b.set(x+j,78,z+d*5,'dark_oak_log[axis=x]')
            b.set(x+d*5,78,z+j,'dark_oak_log[axis=z]')
    # 南面中跨下临石壁。保留进亭明间，廊缘增坐槛防坠。
    b.fill(x-2,77,z+9,x+2,77,z+9,'dark_oak_fence')
    b.fill(x-2,77,z+8,x+2,77,z+8,'spruce_slab')
    # 方亭东外廊在两页接缝上是一条连续的窄廊。以三段横枋在廊内分节。
    # 图中东缘短划不可逐划定扇，沿用坐槛，花心只作断续挂落，保留望山口。
    for z in (627,631,641,645):
        b.fill(2253,82,z,2257,82,z,'stripped_dark_oak_log[axis=x]')
        for x,f in ((2254,'west'),(2256,'east')):
            b.set(x,81,z,'dark_oak_stairs[half=top,facing='+f+']')
    for z in range(628,645):
        if z in (631,641):continue
        b.set(2257,81,z,'stripped_dark_oak_log[axis=z]')
        b.set(2257,80,z,'mangrove_fence' if z%2==0 else 'dark_oak_fence')
        if z in (628,630,632,640,642,644):b.set(2257,79,z,'mangrove_fence')
        if z in (633,639):b.set(2257,77,z,'stripped_mangrove_log')
        if 632<=z<=640:
            b.set(2253,78,z,'stripped_dark_oak_log[axis=z]')
            if z not in (634,638):
                b.set(2253,81,z,'mangrove_fence')
            if z in (633,639):
                b.set(2253,80,z,'spruce_fence')
    # 花心下可北望夹石，脚边旧坐槛不截亭北廊口。
    # 样1702两页拼读，南北内线各出两短划，近三分。按既有内柱轴把梁头接到廊枋。
    # 两明口上收，外廊仍敞。查勘只明列窗心，下部沿用旧槛窗，不由短划增画外柱。
    x,z=2248,636
    for d in (-1,1):
        for i in (-2,2):
            b.fill(x+i,82,z+6*d,x+i,82,z+8*d,'stripped_dark_oak_log[axis=z]')
            b.set(x+i,81,z+6*d,'dark_oak_stairs[half=top,facing='+('north' if d>0 else 'south')+']')
            b.set(x+i,81,z+8*d,'dark_oak_stairs[half=top,facing='+('south' if d>0 else 'north')+']')
            b.set(x+i,81,z+9*d,'stripped_mangrove_log')
        for i in (-1,0,1):
            b.set(x+i,81,z+9*d,'dark_oak_slab[type=top]')
        for i in (-4,-3,3,4):
            b.set(x+i,81,z+6*d,'spruce_slab[type=top]')
            b.set(x+i,80,z+6*d,'dark_oak_fence' if abs(i)==4 else 'mangrove_fence')
    _caizhi_roof(b,2248,636)


def _hill_stone(b,x,z,top,seed,base=68):
    """顺层露出峰石，薄处不用整片平顶。仅修本组山石，不改山下水陆界。"""
    for y in range(base,top+1):
        bed=(y+(x+2*seed)//3+(z+seed)//4)//2
        side=(x*7-z*5+y*3+seed)%11
        u=('andesite','tuff','stone','andesite','stone','tuff')[(bed+seed)%6]
        if side<2 and y>top-2:u='mossy_cobblestone'
        elif side==7 and y==top:u='cobblestone'
        b.set(x,y,z,u)


def _kuoran_peaks(b,rocks):
    """按图97的成组峰石聚散，根部放脚，越过山径时后凿洞。"""
    ridge={}
    for x,z,rx,rz,h in rocks:
        for i in range(-rx,rx+1):
            for j in range(-rz,rz+1):
                a,c=x+i,z+j
                d=(i/rx)**2+(j/rz)**2
                if d>1.01:continue
                top=h-round(d*(h-68)*.78+sin(i*.78+j*.83)*1.28+.74*cos(j*.81-i))
                ridge[a,c]=max(top,ridge.get((a,c),68))
    for (a,c),y in ridge.items():
        _hill_stone(b,a,c,y,3)


def _kuoran_cut(b,points,covers=()):
    """在两侧已有山石中开折径。节点为平巷脚面，向上及向下梯面各留实心靠山端。"""
    floor={}
    for (x,z,h),(u,v,t) in zip(points,points[1:]):
        assert x==u or z==v
        dx=(u>x)-(u<x)
        dz=(v>z)-(v<z)
        count=abs(u-x)+abs(v-z)
        assert count>=abs(t-h)+1
        steps={round((k+1)*count/(abs(t-h)+1)) for k in range(abs(t-h))}
        for i in range(count+1):
            a,c=x+dx*i,z+dz*i
            if i in steps:
                face=('east' if dx>0 else 'west') if dx else ('south' if dz>0 else 'north')
                if t<h:face=dict(north='south',south='north',east='west',west='east')[face]
                mat='andesite_stairs[facing=%s]'%face
            else:
                mat=('stone','andesite','andesite','tuff','andesite')[(a+c//2)%5]
            y=h-1+sum(s<=i for s in steps) if t>=h else h-1-sum(s<i for s in steps)
            # 石隙多为三步宽。换向处做平台，不让两股台阶顶碰。
            for j in range(-2,3):
                for k in range(-2,3):
                    if abs(j)+abs(k)>2 or i in steps and j*dx+k*dz:continue
                    key=a+j,c+k
                    cost=j*j+k*k
                    if key not in floor or cost<floor[key][0]:
                        floor[key]=cost,y,mat
    # 山根包住错落的石脊，路肩与岩脚相衔。近墙处收窄，不跨墙和池岸。
    bank={}
    for (a,c),(d,y,mat) in floor.items():
        if d<1 or y<70:continue
        for i in range(-5,6):
            for j in range(-5,6):
                u,v=a+i,c+j
                if v<524 or v>622 or (u,v) in floor:continue
                yt=y-round(hypot(i,j)*1.28+.6*sin(.8*u+.36*v))
                if yt>68:bank[u,v]=max(bank.get((u,v),68),yt)
    for (u,v),yt in bank.items():
        if b.get(u,yt,v) not in (None,'air'):continue
        for k in range(68,yt+1):
            if b.get(u,k,v) in (None,'air'):
                b.set(u,k,v,'grass_block' if k==yt else ('dirt' if k+2>=yt else 'stone'))
    for (a,c),(d,y,mat) in floor.items():
        _hill_stone(b,a,c,y-1,4)
        b.set(a,y,c,mat)
        cover=next(((l,r,h) for l,r,s,t,h in covers if l<=a<=r and s<=c<=t),None)
        if not cover:
            b.fill(a,y+1,c,a,max(85,y+4),c,'air')
            continue
        l,r,h=cover
        cap=max(y+4,h-int(a in (l,r))+int(c%5==1))
        b.fill(a,y+1,c,a,cap-1,c,'air')
        _hill_stone(b,a,c,cap+1+(a+c)%2,1,cap)
        if a==l or a==r:
            i=a-1 if a==l else a+1
            _hill_stone(b,i,c,cap+1,3)
            # 洞脚犬牙相错，石梁向内探出。中间三步不置拦腰石。
            j=(c*3+a//2)%7
            if j in (0,2,3,5):
                _hill_stone(b,a,c,y+1+(j==3),6,y+1)
            if j in (1,2,4,5):
                b.set(a,cap-1,c,'tuff' if j==4 else 'andesite')
                if j==2:b.set(a,cap-2,c,'stone')
        elif abs(a-l-2)==1 and (a+c)%4==1:
            b.set(a,cap-1,c,'tuff')
    # 出洞后的石隙随坡收放。低处露土，较高处左右分层压脚。
    for (a,c),(d,y,mat) in floor.items():
        if d<4 or any(lo<=c<=hi for _,_,lo,hi,_ in covers):continue
        if not (526<=c<=590 or (a>=2231 and 590<c<=620)):continue
        if not any(b.get(a+i,y+2,c+j) in ('tuff','andesite','stone','mossy_cobblestone','cobblestone')
                   for i,j in ((0,1),(0,-1),(1,0),(-1,0))):continue
        r=(a*3+c*5)%13
        if r<=7:_hill_stone(b,a,c,y+1+r//4,5,y+1)
        elif r==10:b.set(a,y+1,c,'andesite_slab')


def _caizhi_grotto(b):
    """样1702，采芝径东廊以北循虚线北偏西，夹石石洞与两段露天折径分开。"""
    # 采芝径东廊原有垫层，与临池太湖石峰间留出暗渠一侧的坡脚。
    for j in range(28):
        x=2248+min(j,4)-max(0,j-18)
        w=6 if 4<=j<=22 else 2
        b.fill(x-w,67,623-j,x+w,68,623-j,'andesite')
    b.fill(2243,67,603,2251,67,604,STONE)
    b.fill(2243,67,605,2249,67,605,STONE)
    b.fill(2254,68,603,2259,68,612,'andesite')
    b.fill(2244,68,620,2246,68,622,'andesite')
    for z in range(623,627):
        for x in range(2246,2258):
            _hill_stone(b,x,z,75,2)
            b.set(x,76,z,SILL if x<=2249 or z>624 else 'andesite')
            if x in (2246,2257) or (z==623 and x<2250):
                b.set(x,77,z,'andesite_wall')
    _kuoran_peaks(b,(
        (2241,619,4,4,76),(2244,616,3,5,81),(2242,614,3,5,78),(2246,613,4,6,78),
        (2248,620,4,4,78),(2249,617,3,3,81),(2258,620,3,4,80),(2259,614,4,6,79),
        (2254,615,6,6,79),(2249,608,5,8,81),(2256,606,5,8,80),(2254,600,6,8,81),
        (2248,600,6,8,81),(2245,594,5,7,78),(2251,593,7,7,82),(2244,590,7,6,76),
        (2249,588,6,6,79),(2242,585,6,7,79),(2238,593,7,5,80),(2234,589,7,6,78),
        (2233,583,5,7,80),(2240,580,6,7,80),(2237,574,5,8,79),(2229,576,5,8,81),
        (2234,566,7,8,78),(2238,565,4,5,81),(2230,559,6,6,80),(2225,563,6,6,78),
        (2221,556,6,5,79),(2215,561,7,5,77),(2209,557,5,7,79),(2222,546,5,6,79),
        (2235,542,5,4,76),(2238,546,3,4,75),(2224,534,5,3,74)))
    # 样1702太湖石峰签在山石洞以西，图95见峰体分离。群峰沿西北方向转出，悬石下留孔。
    _kuoran_peaks(b,(
        (2226,599,2,4,74),(2229,601,3,3,76),(2232,605,3,4,78),
        (2237,603,2,4,78),(2236,608,3,4,80),(2239,611,2,4,76),
        (2241,612,3,4,78),(2234,610,2,3,74)))
    for x,z,h,dx in ((2231,603,79,-1),(2236,607,81,1),(2238,610,77,1)):
        for j in range(-1,2):
            _hill_stone(b,x,z+j,h-abs(j),4)
        b.fill(x+dx,h-2,z,x+dx,h,z,'tuff')
        b.set(x+dx,h+1,z,'andesite_slab')
    for x,z,h in ((2232,605,73),(2236,608,74)):
        b.fill(x-4,h,z,x+3,h,z,'air')
        b.fill(x-3,h+1,z,x+2,h+1,z,'air')
        b.fill(x-1,h+2,z,x+1,h+2,z,'air')
    # 临池峰石身有大小穿隙。与路上成洞的石梁分作两组。
    for x,z,y in ((2244,616,78),(2242,614,75),(2246,617,73)):
        b.fill(x-3,y,z,x+2,y,z,'air')
        b.fill(x-3,y+1,z,x+1,y+1,z,'air')
    _kuoran_cut(b,(
        (2254,623,77),(2254,614,75),(2252,614,75),(2252,598,73),
        (2250,598,73),(2250,594,73),(2246,594,73),(2246,590,74),
        (2241,590,74),(2241,586,74),(2237,586,74),(2237,580,74),
        (2234,580,74),(2234,564,75),(2229,564,75),(2229,561,75),
        (2220,561,75),(2213,561,75),(2213,556,75)),
        ((2250,2254,601,608,78),))
    # 图97东廊外虚线在石舌东缘，西肩压向路心，折北即放开。洞身长短和叠法为推拟。
    # 留短梁、偏洞和东侧一处露隙。与西面另签的太湖石峰保持分离。
    for z in range(601,609):
        if z not in (603,604):
            b.fill(2253,77,z,2253,84,z,'air')
        if z in (601,607,608):
            b.fill(2252,77,z,2252,84,z,'air')
        if z in (601,602,607,608):
            b.set(2251,77,z,'andesite_stairs[half=top,facing=west]')
        if z in (602,605):
            b.set(2253,78,z,'andesite_stairs[half=top,facing=east]')
        if z in (601,606,608):
            b.set(2254,77,z,'tuff')
    for x,h in ((2250,77),(2251,78),(2254,77)):
        b.set(x,h,609,'andesite' if x<=2252 else 'tuff')
        b.set(x,h+1,609,'stone_slab' if x%2 else 'andesite_slab')
    # 北经岩洞而西至峭蒨居。北行照旧接丹梯；西路仅在原石肩开磴，下北岸草坡。
    # 地盘未画全这段，四级由两头现状脚面决定，不凿穿石峰，亦不跨水。
    for x in range(2248,2241,-1):
        y=72-(2249-x)//2
        for z in (597,598):
            b.fill(x,y+1,z,x,84,z,'air')
            b.set(x,y,z,'andesite_stairs[facing=east]' if x%2==0 else ('tuff' if z==597 else 'stone'))
    b.fill(2241,69,597,2241,74,598,'air')
    b.fill(2238,69,598,2238,73,598,'air')
    # 石磴间歇露天，南侧高石错出，北肩顺势退低。
    for x,z,h in ((2248,599,77),(2247,599,78),(2245,599,75),(2244,599,74),(2243,599,72),
                  (2246,596,75),(2245,596,74),(2244,596,74),(2242,596,72)):
        b.fill(x,h+1,z,x,84,z,'air')
        b.set(x,h,z,'andesite_stairs[facing='+('north' if z==596 else 'south')+']')
    for x,z,y,side in ((2247,598,76,'south'),(2246,598,77,'south'),
                       (2245,597,74,'north')):
        b.set(x,y,z,'andesite_stairs[half=top,facing='+side+']')
    for x,z,y,side in ((2247,596,74,'north'),(2244,599,72,'south'),
                       (2246,599,75,'south'),(2242,596,71,'north')):
        b.set(x,y,z,'andesite_stairs[half=top,facing='+side+']')
    for x,z,y,n in ((2254,610,76,1),(2254,611,75,1),(2250,610,75,-1),(2250,600,74,-1),(2254,600,74,1)):
        b.fill(x,75 if z>608 else 73,z,x,y,z,'tuff')
        b.set(x,y+1,z,'andesite_stairs[facing=%s]'%('east' if n>0 else 'west'))
    for x in (2250,2254):
        b.fill(x,75,609,x,76,609,'andesite')
    # 入洞前短折，靠亭一段留出方亭北檐与东廊原口。
    b.fill(2252,76,623,2256,76,625,SILL)
    b.fill(2252,77,623,2256,80,625,'air')


def _kuoran_summit(b,east):
    """丹梯与启秀。样1702六方亭，东亭夹在峰石之间，西亭南面石磴放脚。"""
    from timber import _polygon
    x,z=(2213,547) if east else (2122,539)
    floor=77 if east else 75
    # 丹梯北接山脊。启秀南有一段长石级，亭北为图中的山石，不添另一座洞。
    for j in range(-14,14):
        for i in range(-13,14):
            d=hypot(i/12,j/13)
            if d>1.04 or east and (j>6 or j<-10) or not east and j>12:continue
            h=floor-2-round(max(0,d-.51)*(floor-69)*1.6+1.2*sin(.7*i+.5*j))
            if max(abs(i),abs(j))<=6:h=floor-2
            if h>=69:_hill_stone(b,x+i,z+j,h,7 if east else 5)
    for i,j,high in (((-8,3,79),(7,0,80),(8,4,78),(-5,6,77)) if east else
                     ((-7,6,75),(7,7,75),(-4,10,72),(5,10,73),(-6,-6,76),(5,-8,77))):
        for u in range(-2,3):
            for v in range(-2,3):
                if u*u+v*v>5 or abs(i+u)<6 and abs(j+v)<7:continue
                _hill_stone(b,x+i+u,z+j+v,high-(abs(u)+abs(v)),10)
    for i,j,edge in _polygon(6,5)[1]:
        _hill_stone(b,x+i,z+j,floor-2,3)
        b.fill(x+i,floor-1,z+j,x+i,floor+9,z+j,'air')
    pavilion(b,x,floor-1,z,11,sides=6,tile='gray',h=7)
    # 旧档油作第411款。悬位推定，字牌借深色木牌，柱间花心仅示疏格。
    for d in (-1,1):
        b.fill(x-2,floor+4,z+5*d,x+2,floor+4,z+5*d,'stripped_dark_oak_log[axis=x]')
        for i in (-2,2):
            b.set(x+i,floor+3,z+5*d,'spruce_fence')
            b.set(x+i,floor+1,z+5*d,'dark_oak_fence')
            b.set(x+i,floor,z+5*d,'dark_oak_fence')
    _kuoran_lintel(b,x,floor+4,z+5,'丹梯' if east else '啟秀亭')
    # 亭前后逐层收石。丹梯两口连山径。启秀北侧一磴落石坪。
    for d in (-1,1):
        if not east and d>0:continue
        stair='north' if d==1 else 'south'
        count=(2 if d==1 else 4) if east else 1
        for step in range(1,count+1):
            c=z+(6+step)*d
            top=floor-step
            width=1
            for u in range(-width,width+1):
                if top>=69:_hill_stone(b,x+u,c,top-1,3)
                b.set(x+u,top,c,'andesite_stairs[facing=%s]'%stair)
                b.fill(x+u,top+1,c,x+u,floor+3,c,'air')
            for u in (-width-1,width+1):
                _hill_stone(b,x+u,c,top+((step+u)%2),1)

    landings=((1,8,75),(-1,10,73)) if east else ((-1,7,74),)
    for d,extent,level in landings:
        for u in range(-1,2):
            for j in (extent+1,extent+2):
                c=z+j*d
                _hill_stone(b,x+u,c,level-2,2)
                b.set(x+u,level-1,c,'andesite')
                b.fill(x+u,level,c,x+u,84,c,'air')

    # 光绪查勘丹梯有花心，启秀只及柱木。前者斜面接疏格，后者留明，不补纹样或第二檐。
    if east:
        for dx in (-1,1):
            for dz in (-1,1):
                for i,j in ((6,1),(5,1),(5,2),(5,3),(4,3),(4,4)):
                    b.set(x+i*dx,floor+4,z+j*dz,'dark_oak_fence' if (i+j)%2 else 'spruce_fence')
                for i,j in ((6,1),(5,3),(4,4)):
                    b.set(x+i*dx,floor+3,z+j*dz,'spruce_fence')
    else:
        # 样1702，启秀东西角外各有短石贴台，东稍出；北侧石带为山脊旧路让口。
        for dx,levels in ((-1,(73,74,75,74,72)),(1,(74,75,76,75,74))):
            for j,h in enumerate(levels,-2):
                _hill_stone(b,x+8*dx,z+j,h,4,70)
                if dx>0 or abs(j)<=1:_hill_stone(b,x+9*dx,z+j,h-2,3,70)
                if abs(j)==1:_hill_stone(b,x+7*dx,z+j,h-1,4,70)
        _qixiu_flight(b)


def _qixiu_flight(b):
    """样1702南磴沿亭口放脚。按亭宽取斜长，石缝不等同踏步数。"""
    # 六格高差不动。近端接平台，阶下向东略展，外侧石嘴与东南洞前隔开。
    rises=(0,2,4,5,7,9)
    for j,(half,drift) in enumerate(((2,0),(2,0),(2,0),(3,0),(3,1),
                                     (3,1),(3,1),(4,1),(4,1),(4,1),(4,1))):
        z=546+j
        y=74-sum(u<j for u in rises)
        left,right=2122+drift-half,2122+drift+half
        for x in range(left,right+1):
            m=('andesite','stone','andesite','tuff')[(x+j//2)%4]
            if j in rises:m='andesite_stairs[facing=north]'
            _hill_stone(b,x,z,y-1,3)
            b.set(x,y,z,m)
            b.fill(x,y+1,z,x,77,z,'air')
        for x in (left-1,right+1):
            h=y+(1 if x<left else 2)+int(j in (2,3,6,9))
            _hill_stone(b,x,z,h,6)
            if h<77:b.fill(x,h+1,z,x,77,z,'air')


def _kuoran_saddle(b):
    """山石洞以上的两丛石之间留草鞍。西行通启秀，具体曲折、高程推拟。"""
    # 洞前原径仍可穿洞登南阶。上径在其北口分开，顺石隙转入亭后。
    strip={}
    for x in range(2121,2150):
        lo,hi=(529,531) if x<=2132 else (529,534) if x<=2135 else (
              (532,534) if x<=2141 else (532,537) if x<=2144 else (535,537))
        h=73 if x<=2129 else 72 if x<=2139 else 71
        for z in range(lo,hi+1):
            if (x,z) in ((2132,531),(2133,534),(2135,529),(2142,537),(2144,532)):continue
            strip[x,z]=h
    # 山肩沿坡放脚，只在两处高差嵌入短磴。不要削平亭后峰石。
    edge={}
    for (x,z),h in strip.items():
        for i in range(-3,4):
            for j in range(-3,4):
                q=x+i,z+j
                if q in strip or q[0]>=2150 or (q[0]<2130 and q[1]>=532):continue
                level=h-round(hypot(i,j)+.28*sin(.75*q[0]+q[1]))
                if level>=69:edge[q]=max(edge.get(q,68),level)
    for (x,z),y in edge.items():
        if b.get(x,y,z) in (None,'air'):_hill_stone(b,x,z,y,9)
    for (x,z),y in strip.items():
        _hill_stone(b,x,z,y-1,4)
        if x in (2129,2139):m='andesite_stairs[facing=west]'
        elif x in (2128,2130,2138,2140):m='andesite'
        else:
            margin=(x,z-1) not in strip or (x,z+1) not in strip
            m='grass_block' if margin and (x//3+z)%4 else ('stone','tuff','andesite')[(x//3+z//2)%3]
        b.set(x,y,z,m)
        b.fill(x,y+1,z,x,79,z,'air')

    # 丹梯西北的断续石脉见图97，北端收在围垣内，南端止于西行旧径以北。
    _kuoran_peaks(b,((2191,522,2,2,73),(2189,526,2,3,75),(2187,533,2,3,74)))
    # 东南虚线在两列石间斜入。依既有接坡高度削出内弯，不改南下峭蒨居的分路。
    for z,a,c in ((557,2215,2216),(558,2215,2219),(559,2216,2221),
                  (560,2218,2224),(562,2226,2230),(563,2229,2232)):
        for x in range(a,c+1):
            _hill_stone(b,x,z,73,4)
            b.set(x,74,z,'andesite' if (x+z)%3 else 'tuff')
            b.fill(x,75,z,x,81,z,'air')


def _kuoran_north_wall(b):
    """影山楼起北垣随山回抱。北直段依样1702留圆光口，向东转南收至东坡。"""
    contour=((2067,602),(2067,568),(2068,558),(2071,549),(2076,541),
             (2085,533),(2095,526),(2104,520),(2115,515),(2127,512),
             (2146,512),(2161,514),(2186,518),(2196,519),(2226,519),
             (2238,522),(2248,529),(2256,541),(2263,556),(2267,570),
             (2268,592),(2268,626))
    path=[]
    for (x,z),(u,v) in zip(contour,contour[1:]):
        count=max(abs(u-x),abs(v-z))
        for i in range(count+1):
            p=x+round(i*(u-x)/count),z+round(i*(v-z)/count)
            if path and (p==path[-1]):continue
            if path and p[0]!=path[-1][0] and p[1]!=path[-1][1]:
                path.append((p[0],path[-1][1]))
            path.append(p)
    for x,z in path:
        b.fill(x,68,z,x,69,z,STONE)
        b.fill(x,70,z,x,74,z,'white_terracotta')
        b.set(x,75,z,'deepslate_tiles')
        b.set(x,76,z,'deepslate_tile_slab')
        # 圆光门仅取可辨的开口和弧线。
        if z==519 and abs(x-2208)<=3:
            d=abs(x-2208)
            b.fill(x,69,z,x,74,z,SILL)
            if d<3:
                b.fill(x,69+int(d==2),z,x,73-int(d==2),z,'air')
    # 外侧土山沿墙脚放缓。只以草地收岸，绕开北河和西北亭石磴。
    for x,z in path:
        if 2081<=x<=2208:
            for v in range(525 if x==2081 else z-4,z-1):
                b.set(x,68,v,'grass_block')
                b.fill(x,69,v,x,75,v,'air')
    # 样1702北墙见圆光门签。上下收角，框外加瓦帽。
    for side in (-1,1):
        for c in (518,520):
            b.fill(2208+side*3,69,c,2208+side*3,73,c,SILL)
            b.set(2208+side*2,69,c,SILL)
            b.set(2208+side*2,73,c,SILL)
            b.set(2208+side*3,74,c,'deepslate_tile_slab')
    for c in (518,520):
        b.fill(2206,74,c,2210,74,c,SILL)
        b.fill(2206,75,c,2210,75,c,'deepslate_tile_slab')
    # 门口踏面南接山背，北抵水畔便止。岸外未见桥证。
    for x in range(2206,2211):
        for z in range(516,526):
            b.set(x,68,z,SILL if 518<=z<=520 else 'andesite')
            if z not in (518,519,520):b.fill(x,69,z,x,78,z,'air')
            elif z!=519:b.fill(x,69+int(abs(x-2208)==2),z,x,73-int(abs(x-2208)==2),z,'air')
    # 样1702门外垣、岸分列。门外东肩沿低岸落半步，原西行高口不变。
    b.fill(2212,68,514,2213,68,514,'andesite_stairs[facing=south]')
    b.fill(2209,68,515,2213,68,515,'andesite')
    b.land(2212,513,2213,513,67)


def _kuoran_west_lookout(b):
    """垣外第三处六方基址。离水保留土岸，南放石磴，匾文不拟。"""
    from timber import _polygon
    x,z=2081,512
    for i in range(-11,12):
        for j in range(-9,14):
            d=hypot(i/11,j/(9 if j<0 else 13))
            if d>1:continue
            h=73-round(max(0,d-.45)*8+.56*sin(i+j*.71))
            _hill_stone(b,x+i,z+j,h-1,8)
            b.set(x+i,h,z+j,'grass_block' if d>.61 else 'andesite')
    for i,j,_ in _polygon(6,4)[1]:
        _hill_stone(b,x+i,z+j,73,6)
        b.fill(x+i,74,z+j,x+i,83,z+j,'air')
    pavilion(b,x,74,z,9,sides=6,tile='gray',h=6)
    for i in (-1,0,1):
        for j in range(5,14):
            top=min(74,max(68,80-j))
            _hill_stone(b,x+i,z+j,top-1,5)
            b.set(x+i,top,z+j,'andesite_stairs[facing=north]' if 6<=j<=11 else 'andesite')
            b.fill(x+i,top+1,z+j,x+i,78,z+j,'air')
        b.set(x+i,74,z-6,'andesite')
        _hill_stone(b,x+i,z-6,73,7)
    _kuoran_peaks(b,((2072,511,4,4,75),(2070,514,4,5,72),(2092,511,4,5,74),
                     (2096,514,4,3,73),(2087,521,3,3,73),(2075,523,4,3,74)))


def _north_gate_lodge130(b):
    """北垣门外三间楼。样1203、1704，参《日下旧闻考》。横屋东梢对门，留北河旧岸。"""
    from timber import _Frame,_roof
    # 详样止于圆光门，河图在垣外、河以内。按窄岸取四、五、四格三跨，
    # 东尽间让出门前旧路。下穿堂、上挑槛廊、梯向均为推拟，不置题额。
    cols=(2193,2197,2202,2206)
    a,c=cols[0],cols[-1]
    wood='stripped_spruce_log'
    post='stripped_mangrove_log'
    long='dark_oak_log[axis=x]'
    across='stripped_spruce_log[axis=z]'
    # 屋檐投影会使合成器把脚下整条苇岸抬高。逐行保留冻结土面两级，
    # 北阶与东岸台口原样，最北一列从现存干岸起算，不改河线。
    for z,x1,x2,y in ((510,2190,2197,66),(511,2190,2193,67),(511,2194,2206,66),
                      (512,2190,2205,67),(512,2206,2209,66),(513,2207,2209,67)):
        b.land(x1,z,x2,z,y)
    b.fill(a,67,513,c,68,517,STONE)
    b.fill(a,68,513,c,68,517,SILL)
    b.fill(a+1,68,514,c-1,68,516,'spruce_planks')
    b.fill(a,69,513,c,73,517,'air')
    b.fill(a,75,512,c,75,517,'spruce_planks')
    for z in (513,517):
        for i,j in zip(cols,cols[1:]):
            for y in (69,76):
                if z==517 and y==69 and i==2202:continue
                b.fill(i+1,y,z,j-1,y,z,'spruce_planks' if y==76 else STONE)
                b.fill(i+1,y+1,z,j-1,y+1,z,long)
                if z==513 and y==76:
                    # 临河一面开三扇，低坐槛，前边有挑沿，保留眼高横望的窗口。
                    b.fill(i+1,y,z,j-1,y,z,'dark_oak_slab[type=top]')
                    b.fill(i+1,y+1,z,j-1,y+3,z,'air')
                elif z==517 and y==76 and i==2197:
                    b.fill(i+1,y+1,z,j-1,y+3,z,'air')
                else:
                    b.fill(i+1,y+2,z,j-1,y+3,z,'white_stained_glass_pane')
                    for x in (i+1,j-1):
                        b.fill(x,y+2,z,x,y+3,z,'spruce_fence')
                b.fill(i+1,y+4,z,j-1,y+4,z,'dark_oak_fence')
        for y in (74,81):
            b.fill(a,y,z,c,y,z,long)
            for x in cols:
                b.set(x,y,z,GREEN)
                b.fill(x,y-5,z,x,y-1,z,post)
                if y==74:b.set(x,69,z,'smooth_stone')
    for x in (a,c):
        b.fill(x,76,514,x,80,516,'white_terracotta')
        b.fill(x,77,514,x,79,516,'white_stained_glass_pane')
        b.fill(x,77,515,x,79,515,wood)
        b.fill(x,73,514,x,73,516,across)
        b.set(x,76,512,'spruce_fence')
    for x in cols:
        b.fill(x,74,512,x,74,516,across)
        b.fill(x,81,512,x,81,516,across)
        b.set(x,73,512,'dark_oak_stairs[facing=south,half=top]')
        b.set(x,76,512,'stripped_dark_oak_log')
        b.set(x,80,512,'spruce_stairs[facing=south,half=top]')
    for i,j in zip(cols,cols[1:]):
        # 明间外挑半格坐板，内槛仍高一格。次间维持栏杆。
        b.fill(i+1,76,512,j-1,76,512,'dark_oak_slab[type=bottom]' if i==2197 else 'dark_oak_fence')
    b.fill(a,75,512,c,75,512,long)
    # 下层贯通，两山檐下均可进。梯背贴南墙，西端折上到东窗前，再回看北河。
    b.fill(2197,73,516,2201,75,516,'air')
    for j in range(7):
        x,h=2195+j,69+j
        if j:b.fill(x,69,516,x,h-1,516,'spruce_planks')
        b.set(x,h,516,'spruce_stairs[facing=east]')
    b.fill(2197,76,515,2201,76,515,'dark_oak_fence')
    b.fill(2196,76,515,2196,76,516,'dark_oak_fence')
    for x in (2196,2201):b.set(x,76,515,wood)
    # 夜游指梯，两侧次间内各挂一灯。非档载陈设。
    for x in (2195,2204):
        b.set(x,74,514,'spruce_log[axis=z]')
        b.set(x,73,514,'lantern[hanging=true]')
        b.set(x,81,514,'spruce_log[axis=z]')
        b.set(x,80,514,'lantern[hanging=true]')
    # 两坡悬山。北披越出挑枋，南坡收在圆光门瓦帽以上。
    _roof(_Frame(b,2200,515,'s'),82,15,5,2,'gable','gray','study',(-7,-3,2,6))


def _grade_rails130(b):
    """图97两斜段的廊槛按外折接续。保留近池水面，不给悬出的栏脚垒直墙。"""
    # 廊面斜走时，旧槛只在对角相接。木挑头嵌入两旁地枋，遇实岩收头。
    for h,side,pts in (
        (70,'east',((2218,673),(2219,671),(2220,669),(2221,667))),
        (70,'south',((2223,665),)),(71,'south',((2227,664),(2231,663))),
        (72,'south',((2233,662),)),
        (70,'west',((2224,676),(2225,674),(2226,672))),
        (70,'north',((2227,671),)),(71,'north',((2228,670),(2232,669))),
        (72,'north',((2236,668),))):
        for x,z in pts:
            along='x' if side in ('east','west') else 'z'
            if b.get(x,h,z) in (None,'air','cave_air'):
                b.set(x,h,z,'dark_oak_log[axis='+along+']')
            # 转北这一角已有石槛。只束下枋，留原登记视线。
            if (x,z)!=(2227,671) and b.get(x,h+1,z) in (None,'air','cave_air'):
                b.set(x,h+1,z,'dark_oak_fence')
            if side in ('north','west'):
                b.set(x,h+4,z,'mangrove_fence')
            # 级差处架短枋，花心和出挑均取意。贴石的两角不凿掉山石。
            if b.get(x,h+5,z) in (None,'air','cave_air'):
                b.set(x,h+5,z,'dark_oak_stairs[facing='+side+',half=top]')
    # 斜角过梁与岩侧直廊夹角。梁底仍在原净高之上。
    for x,z,h,dx,dz in ((2220,673,70,2,1),(2223,670,70,2,1),(2227,667,70,1,2),
                        (2232,666,71,0,2),(2236,663,72,2,0)):
        for j in range(-2,3):
            a,c=x+round(j*dx/2),z+round(j*dz/2)
            if b.get(a,h+5,c) in (None,'air','cave_air'):
                b.set(a,h+5,c,'dark_oak_log[axis='+('x' if dx==2 else 'z')+']')


def _kuoran_ridge(b):
    """丹梯以西，穿过启秀东南的第二处山石洞，再登启秀南磴。"""
    _kuoran_north_wall(b)
    _north_gate_lodge130(b)
    _kuoran_west_lookout(b)
    _kuoran_peaks(b,(
        (2211,540,8,6,77),(2214,532,6,6,75),(2205,536,6,6,76),
        (2199,534,6,4,73),(2196,544,4,7,75),(2191,550,7,6,74),
        (2180,555,8,6,75),(2177,559,7,4,76),(2169,554,6,6,75),
        (2168,547,6,5,77),(2160,543,8,6,78),(2151,548,6,7,80),
        (2147,545,6,6,78),(2142,547,6,6,77),(2139,554,5,5,76),
        (2133,557,6,5,73),(2128,551,4,5,74),(2116,550,5,5,74),
        (2107,554,6,4,74),(2103,561,4,6,74),(2098,568,5,4,76),
        (2095,561,4,7,75),(2093,546,3,5,73),(2093,538,4,5,75),
        (2116,526,7,5,76),(2126,522,9,6,78),(2131,529,6,5,76),
        (2138,520,6,4,77),(2149,520,6,4,76),(2154,525,8,4,77),
        (2162,530,8,5,75),(2168,525,7,5,76)))
    # 图上启秀以东的洞签在南坡。进深不详，借七格石梁穿越山脊。
    _kuoran_cut(b,(
        (2213,535,73),(2213,533,73),(2204,533,73),(2204,536,73),
        (2196,536,72),(2196,539,72),(2186,539,71),(2186,543,71),
        (2174,543,71),(2174,539,71),(2165,539,72),(2165,536,72),
        (2152,536,72),(2152,555,69),(2147,555,69),(2147,562,69),
        (2130,562,69),(2130,557,69),(2122,557,69),(2122,552,69)),
        ((2150,2154,544,550,75),))
    _kuoran_cut(b,((2208,524,69),(2208,533,73)))
    # 妙远轩与峭蒨居原有山麓缓坡。
    def shelf(x,z,y,mat):
        if y>68:b.fill(x,68,z,x,y-1,z,'stone')
        b.set(x,y,z,mat)
        b.fill(x,y+1,z,x,max(y+2,73),z,'air')
    # 中间顺山麓留草径。石磴只在越坎处显露，避开妙远轩北檐。
    for x in range(2146,2195):
        north=581 if 2157<=x<=2167 else 583
        for z in range(north-1,586 if north==583 else 584):
            y=69 if 2148<=x<=2187 else 68
            if x==2187:m='andesite_stairs[facing=west]'
            elif x==2148:m='andesite_stairs[facing=east]'
            elif x in (2147,2149,2186,2188):m='andesite'
            else:m='grass_block'
            shelf(x,z,y,m)


def _crag_under_caizhi(b):
    """亭西峭壁、廊内外山脚。断面由石脉叠出，避免石砖高台代山。"""
    for x,z,rx,rz,high in (
            (2238,633,2,5,76),(2239,639,3,4,77),(2239,644,3,5,75),
            (2242,647,4,3,74),(2247,647,6,4,76),(2248,652,2,4,73),
            (2252,653,3,5,72),(2255,647,6,5,74),(2257,652,5,6,73),
            (2257,658,5,6,72),(2252,661,5,5,72),(2251,666,4,5,71),
            (2251,671,3,5,70)):
        for j in range(-rz,rz+1):
            c=z+j
            for i in range(-rx,rx+1):
                a=x+i
                d=(i/rx)**2+(j/rz)**2
                if d>1.1 or a<2237 or (a<2246 and c>649):continue
                top=high-round(d*4+.8*sin(i*1.3+j*.64))
                if 2239<=a<=2257 and 627<=c<=645:continue
                for y in range(68,top+1):
                    v=b.get(a,y,c)
                    if v not in (None,'andesite','tuff','stone','mossy_cobblestone','stone_bricks'):break
                    if v==STONE and b.get(a,y+1,c)=='air':break
                    n=(y+round(i*.66+j*.4))//2
                    m=('tuff','andesite','stone','andesite','tuff','stone')[(n+x)%6]
                    b.set(a,y,c,'mossy_cobblestone' if y==top and (a+2*c)%9==0 else m)


def _caizhi_north_lip(b):
    """样1702图97北页。北台两石带之间才是入洞的虚线，西面凹地不另开蹬。"""
    # 北台西端的石栏和亭北木槛原只对角相接。转角收在槛外石肩上，不挤明口。
    b.fill(2245,74,626,2245,76,626,'tuff')
    b.set(2245,77,626,'andesite')
    b.set(2245,78,626,'andesite_slab')
    # 西脊南梢续向北台，石面逐层出挑。挡住台下两格落差，但保留后方山凹。
    for x,z,h,stone in ((2249,622,77,'tuff'),(2250,622,78,'andesite'),
                         (2251,622,77,'tuff'),(2250,621,76,'tuff'),(2251,621,77,'andesite')):
        b.fill(x,75,z,x,h,z,stone)
        b.set(x,h+1,z,'andesite_stairs[facing=north]' if z==621 else 'stone_slab')
    b.set(2250,78,622,'mossy_cobblestone')
    b.set(2251,78,622,'andesite_stairs[facing=east]')
    # 东列石脉贴外缘回收，短栏以北抵石，东廊至山道三列踏面不动。
    b.set(2257,77,622,'tuff')
    b.set(2257,78,622,'andesite_slab')


def _east_hill(b):
    # 保留旧岸过坡的石脚。小池与湖面之间隔以石山，坡廊向东北折回。
    b.fill(2246,61,646,2250,68,679,STONE)
    b.fill(2237,67,623,2259,68,649,'andesite')
    _caizhi(b)
    _kuoran_rock_pool(b)
    _caizhi_slope(b)
    _grade_rails130(b)
    _caizhi_grotto(b)
    _crag_under_caizhi(b)
    _caizhi_north_lip(b)
    # 图97，东山廊上段两面夹石，坡外包脚由斜段过方折后顺东廊转北。
    # 依据平面取崖线。高低依踏面错落，水边只在现有石脚上接层，不伸入湖或小池。
    def shoulder(x,z,h,side):
        # 两处露头叠压，石笋之间留缺。h 是当地底石顶层，不作等高护墙。
        top=('andesite' if side in ('east','north') else 'tuff')
        b.fill(x,69,z,x,h-1,z,top)
        b.set(x,h,z,'andesite_stairs[facing='+side+']')
    for x,z,h in ((2218,673,70),(2219,671,71),(2220,669,70),(2221,668,70),
                  (2224,664,71),(2225,664,70),(2228,663,71),(2230,663,71),(2232,662,72)):
        shoulder(x,z,h,'east' if x<2222 else 'south')
    for x,h in enumerate((73,73,72,73,74,73,72,73,74,74,73,74,75,74,74,73,74,75,75,74),2239):
        shoulder(x,659,h,'north')
        if x in (2241,2242,2246,2251,2252,2255,2256,2257):
            shoulder(x,660,h-1,'north')
    for x,h in enumerate((73,72,72,73,73,72,73,73,74,74,73,74,74,74,75,75,74,74,75),2233):
        shoulder(x,653,h,'south')
    for z,h in enumerate((75,76,75,74,75,75,74,74,75,75,74,73,74),646):
        shoulder(2258,z,h,'west')
        if z in (647,648,651,652,654,656,658):
            shoulder(2259,z,h-1,'west')
    # 图97北页由亭东廊至夹石道，虚线西肩的岩带在洞前向西北转出。
    # 原露台沿西侧有直落两格的缺口，临崖两侧续岩至洞肩，亭北明口及中间三级宽不动。
    for z,h in enumerate((77,77,76,77,77,78),618):
        b.fill(2252,75,z,2252,h,z,'tuff' if z in (618,621,622) else 'andesite')
        b.set(2252,h+1,z,'andesite_stairs[facing=west]')
    for z,h in ((622,77),(621,78),(619,76),(617,77),(615,76),(614,77),(613,76)):
        b.fill(2256,76,z,2256,h,z,'andesite')
        b.set(2256,h+1,z,'stone_slab')
    for x,z,h,face in ((2250,612,75,'west'),(2250,611,76,'west'),(2250,610,76,'west'),
                       (2254,612,76,'east'),(2254,611,77,'east'),(2254,610,78,'east')):
        b.fill(x,75,z,x,h,z,'tuff' if face=='east' else 'andesite')
        b.set(x,h+1,z,'andesite_stairs[facing='+face+']')
    # 挑出的岩楣只在侧边咬合，北口向西折的最低踏面留足净空。
    for x in (2250,2254):
        b.fill(x,75,600,x,76,600,'tuff')
        b.set(x,77,600,'andesite_slab')
    for x,y,z,side in ((2251,77,609,'west'),(2253,77,609,'east'),
                       (2253,77,610,'east'),(2253,76,600,'east'),(2251,76,600,'west')):
        b.set(x,y,z,'andesite_stairs[half=top,facing='+side+']')
    # 样1702 亭南石带和折廊内缘之间有虚线，绕过岩脊西足再向东。
    # 仅在两条石脉之间接一段散磴，末端石舌隔着廊槛，不另开廊门。
    def ledge(a,c,y,facing=None):
        if b.get(a,69,c) is None:return
        mat=('andesite','tuff','stone','andesite','stone')[(a+2*c)%5]
        if y>71:b.fill(a,70,c,a,y-2,c,mat)
        b.set(a,y-1,c,mat if not facing else 'andesite_stairs[facing='+facing+']')
        for level in range(y,79):
            if b.get(a,level,c) in (STONE,'andesite','tuff','stone','mossy_cobblestone','andesite_stairs[facing=south]'):
                b.set(a,level,c,'air')
    # 岸边虚线从亭西循纵脊南转。顺北岸原有草坡，在现成叠石上收一道磴，
    # 跨过西伸的小石肩后回到低岸。不补临水空格，不改水界，也不穿亭西壁。
    ledge(2236,643,70,'south')
    ledge(2236,644,71,'south')
    ledge(2235,644,72,'west')
    for a in (2234,2233,2232):ledge(a,644,72)
    ledge(2231,644,72,'east')
    for a in (2230,2229):ledge(a,644,71)
    ledge(2229,645,71,'north')
    ledge(2229,646,70)
    ledge(2228,646,70,'east')
    ledge(2226,648,70,'south')
    for c in range(649,655):ledge(2226,c,70)
    ledge(2225,654,70)
    ledge(2225,655,71,'south')
    for c in range(656,660):ledge(2225,c,71)
    ledge(2226,659,71)
    # 纵脊西南足的回折，窄处二格。向东一段在亭南台脚以下。
    for a in range(2227,2232):
        for c in (658,659):ledge(a,c,72 if a==2231 else 71,'east' if a==2231 else None)
    for c in range(654,658):
        for a in (2231,2232):ledge(a,c,72)
    for c in (658,659):ledge(2232,c,72)
    for c in (651,652,653,654):
        for a in (2232,2233):ledge(a,c,72)
    for a in range(2233,2252):
        for c in ((651,652) if a<2236 else (650,651)):
            y=72+int(a>=2239)+int(a>=2246)
            ledge(a,c,y,'east' if a in (2239,2246) else None)
    # 东端一丛石与南北两条贴墙的石脉相望，中间留缺。
    for c,h in ((648,75),(649,74),(650,75),(651,74),(652,74)):
        b.fill(2252,71,c,2252,h-1,c,'tuff' if c%2 else 'andesite')
        b.set(2252,h,c,'andesite_stairs[facing=west]' if c in (648,651) else 'stone_slab')
    for a in (2244,2245,2246,2249,2250):
        b.fill(a,69,652,a,72,652,'andesite' if a%2 else 'tuff')
        b.set(a,73,652,'stone_slab' if a%2 else 'mossy_cobblestone')
    # 东折末段与亭外角相接。廊梁落在两柱间，起坡处露出短撑，斜接檐口。
    for c in (647,649,652):
        h=81 if c==652 else 82
        b.fill(2253,h,c,2257,h,c,'stripped_dark_oak_log[axis=x]')
        b.set(2255,h-1,c,'dark_oak_slab[type=top]')
        for a,face in ((2254,'west'),(2256,'east')):
            b.set(a,h-1,c,'dark_oak_stairs[half=top,facing='+face+']')
    for a in (2253,2257):
        b.fill(a,82,645,a,82,647,'dark_oak_log[axis=z]')
        b.set(a,81,646,'stripped_mangrove_log')
        b.set(a,83,646,'deepslate_tile_stairs[facing='+('east' if a==2253 else 'west')+']')
    b.fill(2254,83,645,2256,83,645,'dark_oak_log[axis=x]')
    b.set(2255,84,645,'polished_deepslate')



def _zhancun(b):
    """样1702、图95的三间悬山小斋。前廊向东，南接规月桥，北由廊外转向静嘉轩。"""
    from timber import _Frame,_post,_facade,_brackets,_roof
    t=_Frame(b,2068,672,'e')
    cols=(-8,-3,3,8)
    wood='stripped_dark_oak_log'
    # 南端从桥廊直入前廊，不让游廊穿入次间或挂到后墙。
    t.f(-9,69,-5,9,69,5,SILL)
    t.f(-7,69,-4,7,69,1,'spruce_planks')
    for i in (-8,8):
        t.f(i,70,-5,i,70,2,STONE)
        t.f(i,71,-5,i,76,2,'white_terracotta')
        t.f(i,76,-5,i,76,5,t.beam(wood,1))
    t.f(-8,70,-5,8,76,-5,'white_terracotta')
    t.f(-8,70,-5,8,70,-5,STONE)
    _facade(t,cols,2,70,77,1,'study',False)
    for s in (-1,1):
        for i in cols:
            _post(t,i,s*5,70,77,wood,'smooth_stone',GREEN)
            t.f(i,76,-5,i,76,5,t.beam(wood,1))
        t.f(-8,76,s*5,8,76,s*5,t.beam(wood))
        _brackets(t,cols,s*5,s,70,77,'study',2)
    _roof(t,77,17,11,2,'gable','gray','study',cols)
    # 两山续出悬挑，山墙有封护，廊不封。北端与静嘉轩间仅留通路。
    for s in (-1,1):
        for v in range(-7,8):
            a,c=t.pt(s*8,v)
            for h in range(77,88):
                m=b.get(a,h,c) or ''
                if m.startswith(('polished_deepslate','deepslate_tile')):
                    t.f(9*s,h,v,10*s,h,v,m)
        for v in (-5,0,5):
            t.f(8*s,76,v,10*s,76,v,t.beam(wood))
    for z,s in ((682,1),(662,-1)):
        # 檐下两个开口分向南北，前身不加后门。
        b.fill(2071,69,z-s,2072,69,z,SILL)
        b.fill(2071,70,z-s,2072,74,z,'air')
    # 样1702南山外廊口只在檐面偏东留一小断。山墙端与檐柱之间收一道过梁。
    b.fill(2070,69,681,2072,69,682,SILL)
    b.fill(2071,74,680,2072,74,680,'dark_oak_fence')
    b.fill(2070,75,680,2073,75,680,t.beam(wood,1))
    # 北向露地保留通口。两山收头有别，不把廊顶接到静嘉轩。
    b.fill(2071,75,664,2072,75,664,t.beam(wood,1))
    # 湛存斋两次间花心据查勘，图中不见具体纹样，支窗中央留一点透空。
    for j in (-6,6):
        t.f(j-1,74,2,j+1,74,2,'dark_oak_fence')
        t.f(j,72,2,j,73,2,'spruce_fence')
        t.f(j-1,71,2,j+1,71,2,t.beam('spruce_log'))
        t.f(j-1,75,2,j+1,75,2,t.beam(wood))
    # 明间前面一道四分细线。两边扇向内折回，中央三格保留穿行，额背不动。
    for s in (-1,1):
        c=672+s*2
        b.fill(2069,70,c,2070,71,c,'spruce_planks')
        b.fill(2069,72,c,2070,73,c,'dark_oak_fence')
        b.fill(2069,74,c,2070,74,c,t.beam(wood,1))
    # 两次间在檐柱间设栏，留中段临水踏跺。
    for s in (-1,1):
        t.f(s*4,70,5,s*7,70,5,'dark_oak_fence')
    b.fill(2074,69,670,2074,69,674,'stone_brick_stairs[facing=west]')


def _dovecote(b):
    """沿用索引位置。双鹤斋南一间，作北阔南收的敞棚。查勘有鹄棚，后出记述作鹤棚。"""
    x,z=P(601,494)
    b.land(x-6,z-6,x+6,z+5)
    # 样1702 的外、内两圈均北宽南收，中间无分间线。外圈落一周平石，
    # 内圈借四柱与低槛表现。柱法、栏口和单坡均为推拟，水边的网架另处。
    for j,w in enumerate((6,6,5,5,4,4,3),-3):
        b.fill(x-w,68,z+j,x+w,68,z+j,'stone_bricks')
        if -3<j<3:
            b.fill(x-w+1,68,z+j,x+w-1,68,z+j,'packed_mud')
    post='stripped_spruce_log'
    tie='spruce_log[axis=x]'
    rail='spruce_log[axis=z]'
    for a in (-1,1):
        # 前后两角柱，北面整间留空，檐下两端只出短托。
        for j,w in ((-2,5),(2,3)):
            u=x+a*w
            b.set(u,69,z+j,SILL)
            b.fill(u,70,z+j,u,72,z+j,post)
            b.fill(u,73,z+j-1,u,73,z+j+1,rail)
        # 两侧依斜线折收，横枋跨接两边的短顺枋。
        b.fill(x+4*a,73,z-2,x+4*a,73,z+1,rail)
        b.fill(x+3*a,73,z-1,x+3*a,73,z+1,rail)
        for j,w in ((-1,5),(-1,4),(0,4),(1,4),(1,3)):
            b.set(x+a*w,69,z+j,STONE)
            b.set(x+a*w,70,z+j,'spruce_fence')
        face='east' if a>0 else 'west'
        b.set(x+4*a,72,z-2,'spruce_stairs[facing='+face+',half=top]')
    b.fill(x-2,69,z+2,x+2,69,z+2,STONE)
    b.fill(x-2,70,z+2,x+2,71,z+2,'spruce_planks')
    b.fill(x-2,72,z+2,x+2,72,z+2,'spruce_fence')
    for j,w in ((-2,5),(0,4),(2,3)):
        b.fill(x-w,73,z+j,x+w,73,z+j,tie)
    # 前后檐各出内柱一格，后坡收于基址窄端。檐板随屋面分段下落。
    for j,w in enumerate((6,6,5,5,4,4,3),-3):
        h=75 if j<0 else 74
        if j<0:
            b.fill(x-w,74,z+j,x+w,74,z+j,'spruce_planks')
        tile='deepslate_tiles' if j in (-3,-2,0,1) else 'deepslate_tile_slab'
        b.fill(x-w,h,z+j,x+w,h,z+j,tile)
    for a,c in ((2137,821),(2160,818)):
        b.set(a,68,c,'grass_block')
        _tree(b,a/4+64,c/4+288,'pine')


def _kuoran_rooms(b,x,z,upper):
    """样1702两座三间。临河画以廊房贯通，绮吟堂前临曲墙小院，西接登廊。"""
    from timber import _Frame,_roof
    cols=(-8,-3,3,8)
    t=_Frame(b,x,z,'s')
    wood='stripped_mangrove_log' if upper else 'stripped_dark_oak_log'
    planks='mangrove_planks' if upper else 'dark_oak_planks'
    rail='mangrove_fence' if upper else 'dark_oak_fence'
    t.f(-9,69,-6,9,69,6,'smooth_stone')
    t.f(-8,69,-5,8,69,5,'spruce_planks')
    # 山面两端留短穿口，柱脚设石础。两堂均无前稿通用寝具。
    for s in (-1,1):
        u=s*8
        t.f(u,70,-5,u,75,5,'white_terracotta')
        t.f(u,70,-5,u,70,5,STONE)
        t.f(u,75,-5,u,75,5,t.beam(wood,1))
        for j in (-5,0,5):
            t.f(u,71,j,u,75,j,wood)
        if s<0:
            t.f(u,70,2,u,74,4,'air')
            t.f(u,70,1,u,75,1,wood)
            t.f(u,74,2,u,74,4,t.beam(wood,1))
        elif not upper:
            # 临河画右山北部通口与左山南部错开，室内能斜穿到水际窗前。
            t.f(u,70,-4,u,73,-2,'air')
            t.f(u,70,-1,u,75,-1,wood)
            t.f(u,74,-4,u,74,-2,t.beam(wood,1))
            t.f(u,72,1,u,73,3,'dark_oak_fence')
        else:
            t.f(u,72,-2,u,73,2,'dark_oak_fence')
            t.f(u,71,0,u,74,0,wood)
    # 北面临池，绮吟堂南北均在明间开门，临河画北侧中窗以低槛借景。
    # 图97临河画仅北面两线，绮吟堂前后均有。外檐柱随台边，
    # 隔扇内退，明间前有连续檐下路。临河画南面仍是单线。
    for s in (-1,1):
        gallery=upper or s<0
        v=(4 if gallery else 5)*s
        t.f(-8,75,v,8,75,v,t.beam(wood))
        t.f(-8,76,v,8,76,v,t.beam('dark_oak_log'))
        for i in cols:
            if gallery:
                out=s*6
                t.s(i,70,out,'polished_andesite')
                t.f(i,71,out,i,74,out,wood)
                t.f(i,75,v,i,75,out,t.beam(wood,1))
                t.s(i,75,out,GREEN)
                t.s(i,74,v+s,t.stairs('dark_oak',2 if s>0 else 0,True))
            t.f(i,70,v,i,75,v,wood)
            t.s(i,70,v,'polished_andesite')
            t.s(i,75,v,GREEN)
            for j in (-1,1):
                if abs(i+j)<8:
                    t.s(i+j,75,v,t.stairs('dark_oak',1 if j>0 else 3,True))
        if gallery:
            for l,r in zip(cols,cols[1:]):
                if upper and s>0 and l==-3:
                    # 綺吟堂额占明间，正中五格不用下垂的梁头，以免遮掉匾边。
                    t.f(-2,76,out,2,76,out,t.beam('dark_oak_log'))
                    continue
                else:t.f(l+1,75,out,r-1,75,out,t.beam('spruce_log'))
                for u in (l+1,r-1):
                    t.s(u,74,out,t.stairs('dark_oak',1 if u==l+1 else 3,True))
            t.f(-8,76,5*s,8,76,5*s,t.beam('dark_oak_log'))
            t.f(-8,75,5*s,8,75,5*s,t.beam(wood))
            # 东屋南额面及背板仍在原位，只收进额下门扇。
            if upper and s>0:
                t.f(-1,74,5,1,74,5,'warped_planks')
        for l,r in zip(cols,cols[1:]):
            for i in range(l+1,r):
                t.s(i,74,v,rail)
                if abs(i)<2 and (s>0 or upper):continue
                if abs(i)==2 and (s>0 or upper):
                    t.f(i,70,v-s,i,73,v,planks)
                    t.f(i,72,v-s,i,73,v,rail)
                    continue
                t.s(i,70,v,STONE)
                t.s(i,71,v,t.beam(wood))
                if abs(i)<3 and s<0:
                    t.s(i,71,v,rail)
                else:
                    t.f(i,72,v,i,73,v,wood if i==(l+r)//2 else 'white_stained_glass_pane')
    for i in cols:
        t.f(i,76,-6,i,76,6,t.beam('dark_oak_log',1))
        t.f(i,77,-3,i,77,3,t.beam(wood,1))
    _roof(t,77,17,11,2,'gable' if upper else 'juan','gray','garden' if upper else 'study',cols)
    # 室内坐板随槛退，不跨檐廊或山口。
    for i in (-6,6):
        if upper or i<0:
            t.f(i-1,70,-3,i+1,70,-3,'spruce_slab')
            for j in (-1,1):t.s(i+j,70,-3,t.stairs('dark_oak',1 if j<0 else 3))
    for u in (-3,3):
        t.f(u,75,-4,u,75,4 if upper else 5,t.beam(wood,1))
        for v in (-1,1):
            q=4*v if upper or v<0 else 5
            t.s(u,74,q-v,t.stairs('dark_oak',2 if v>0 else 0,True))
            t.s(u,74,q,GREEN)
    if upper:
        for v in (-1,1):
            t.f(-1,74,4*v,1,74,4*v,'warped_planks')
            for j in (-1,1):
                t.s(2*j,74,4*v,'mangrove_planks')
                t.s(2*j,74,3*v,'dark_oak_fence')
                t.f(4*j,74,4*v,7*j,74,4*v,GREEN)
                t.s(6*j,74,4*v,'warped_planks')
        t.f(-1,69,7,1,69,7,'stone_brick_stairs[facing=north]')
        t.f(-1,69,-7,1,69,-7,'stone_brick_stairs[facing=south]')
        # 图上西山北端短断口。借后檐末跨通廊，南侧旧穿口不移。
        t.f(-10,70,-5,-8,73,-5,'air')
        t.f(-10,74,-5,-8,74,-5,t.beam(wood))
        t.s(-10,74,-6,GREEN)
        t.f(-10,70,-6,-10,73,-6,'stripped_mangrove_log')
        t.s(-10,70,-6,'smooth_stone')
    else:
        t.f(-2,69,7,2,69,7,'stone_brick_stairs[facing=north]')
        # 北檐临水。沿旧界留低坐槛，明间内窗与槛之间过人。右转入东山廊口。
        t.f(-2,70,-6,2,70,-6,t.stairs('dark_oak',0,True))
        t.f(-2,70,-4,2,70,-4,t.beam('dark_oak_log'))
        t.f(-1,71,-4,1,72,-4,'air')
        for j in (-1,1):
            t.s(2*j,71,-4,planks)
            t.f(2*j,72,-4,2*j,73,-4,'spruce_fence')
            t.s(j,73,-4,'dark_oak_fence')
            t.s(j,74,-4,GREEN)
            t.f(4*j,70,-6,7*j,70,-6,'dark_oak_fence')
        t.s(0,73,-4,t.beam(wood))
        t.f(4,74,-4,7,74,-4,GREEN)
        t.f(6,70,-4,8,73,-4,'air')
        t.f(6,74,-4,8,74,-4,t.beam(wood))
        t.f(-2,74,5,2,74,5,t.beam('spruce_log'))


def _kuoran_court(b):
    """图97绮吟堂南侧的半圆院。两翼分别收在临河画东南端和绮吟堂东山。"""
    # 样1702曲墙中题圆光门。覆瓦和门洞尺寸取意，依院心的南北对位。
    # 石脚逐列落地，北端不穿进山墙。圆门保留原轴线与双面站位。
    west=[(2216,714),(2217,715),(2218,715),(2219,716),(2220,716),(2221,717),
          (2222,717),(2223,718),(2224,718),(2225,718),(2226,719),(2227,719),(2228,719)]
    east=[(2236,719),(2237,718),(2238,717),(2239,716),(2240,714),
          (2241,711),(2241,697)]
    # 样1702两页相接。东墙自亭外北墙回转到堂东山，东池不通墙外。
    # 墙脚各收到屋角，山窗以外不重叠一堵墙。墙顶随天然坡势略收。
    arc=((2268,626),(2268,651),(2267,657),(2265,663),(2262,669),
         (2258,674),(2252,679),(2246,683),(2241,685),(2241,687))
    path=[]
    for (x,z),(u,v) in zip(arc,arc[1:]):
        n=max(abs(u-x),v-z)
        for i in range(1,n+1):
            a=x+round((u-x)*i/n)
            c=z+round((v-z)*i/n)
            if path and path[-1][0]!=a and path[-1][1]!=c:path.append((a,path[-1][1]))
            path.append((a,c))
    for a,c in path:
        b.fill(a,65,c,a,69,c,STONE)
        cap=75-int(651<=c<=682)-int(660<=c<=678)
        b.fill(a,70,c,a,cap-1,c,'white_terracotta')
        b.set(a,cap,c,'deepslate_tiles')
        b.set(a,cap+1,c,'deepslate_tile_slab')
    # 保留门前原视点 (2232,70,718) 及轴线，不把墙转入采芝径廊口。
    for edge in (west,east):
        for a,c in zip(edge,edge[1:]):
            for y,mat in ((69,STONE),(70,STONE),(71,'white_terracotta'),
                          (72,'white_terracotta'),(73,'white_terracotta'),(74,'white_terracotta'),
                          (75,'deepslate_tiles'),(76,'polished_deepslate_slab')):
                b.branch(a[0],y,a[1],c[0],y,c[1],mat)
    x,z=2232,719
    # 题签处两侧收圆。口脚宽三格，中腹五格，沿框收顶。
    for i in range(-4,5):
        a=x+i
        b.fill(a,69,z,a,70,z,STONE)
        b.fill(a,71,z,a,74,z,'white_terracotta')
        if abs(i)<=3:b.fill(a,70,z,a,75,z,SILL)
        if abs(i)<=2:b.fill(a,71,z,a,73,z,'air')
        if abs(i)<=1:b.fill(a,70,z,a,74,z,'air')
        b.set(a,76 if abs(i)<=3 else 75,z,'deepslate_tiles')
        b.set(a,77 if abs(i)<=3 else 76,z,'deepslate_tile_slab')
        if abs(i)==2:
            face='west' if i<0 else 'east'
            b.set(a,70,z,'stone_brick_stairs[facing='+face+']')
            b.set(a,74,z,'stone_brick_stairs[half=top,facing='+face+']')
    for i in (-1,1):
        for a in range(x-3,x+4):
            b.set(a,76,z+i,'deepslate_tile_stairs[facing='+('north' if i>0 else 'south')+']')
    # 堂南走到曲墙，原坡下仅铺短条过门石。院内分置图上所见山石，不补树种。
    b.fill(x-1,69,714,x+1,69,719,'smooth_stone')
    b.fill(x-1,69,720,x+1,69,720,'stone_brick_stairs[facing=north]')
    b.fill(x-1,68,720,x+1,68,723,'andesite')
    b.fill(x-1,69,723,x+1,69,723,'andesite_stairs[facing=south]')
    b.fill(x-1,68,724,x+1,69,725,'andesite')
    b.fill(x-1,70,720,x+1,71,725,'air')
    b.fill(x-1,69,713,x+1,69,713,'stone_brick_stairs[facing=south]')
    for a,c,h in ((2223,707,2),(2224,707,3),(2225,707,4),(2226,707,2),(2226,706,2),
                  (2227,706,3),(2228,706,2),(2224,708,1),(2223,708,1),(2227,707,1),
                  (2236,704,1),(2237,704,2),(2238,704,3),(2239,705,2),(2238,705,1),
                  (2237,706,2),(2236,706,2),(2235,707,1)):
        for j in range(h):
            b.set(a,69+j,c,('tuff','stone','andesite','mossy_cobblestone')[(a+c+j)%4])


def _kuoran_link(b):
    """临河画从东山偏北出廊，沿绮吟堂西山拾级一线，折至原坡脚。"""
    # 样1702里两端穿口一南一北，短廊沿堂东山正交接入绮吟堂西侧长廊。
    # 直至堂西北角，不在北窗前横插一折。
    path=((2216,705),(2220,705),(2220,696),(2220,687))
    deck={}
    posts=set()
    for (x,z),(a,c) in zip(path,path[1:]):
        n=abs(x-a)+abs(z-c)
        dx,dz=(a-x)//n,(c-z)//n
        for j in range(-2,n+3):
            for i in range(-3,4):
                u=x+dx*j-i*dz
                v=z+dz*j+i*dx
                if u<=2216 and v>=702:continue
                if v<687:continue
                if abs(i)==2 and 0<=j<=n and (j%4==0 or j==n):
                    posts.add((u,v))
                d=max(abs(i),-j,j-n)
                deck[u,v]=min(d,deck.get((u,v),4))
    for (x,z),d in deck.items():
        top=77-d//2
        b.set(x,top-1,z,OAK)
        b.set(x,top,z,'polished_deepslate' if d==0 else 'deepslate_tile_slab' if d%2==0 else 'deepslate_tiles')
        if d>2:continue
        b.set(x,69,z,SILL)
        if not b.get(x,68,z):
            b.set(x,68,z,'dark_oak_log[axis=%s]'%('x' if z<=682 or 703<=z<=707 else 'z'))
        if d!=2:continue
        b.set(x,70,z,'dark_oak_fence')
        b.set(x,74,z,OAK)
        if (x,z) in posts:
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,73,z,'stripped_mangrove_log')
            b.set(x,74,z,GREEN)
    # 岸上廊脚，两排柱自转角起，疏棂只设在朝院一面。
    for x in (2218,2222):
        for z in (703,707) if x==2218 else (699,703,707):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,73,z,'stripped_mangrove_log')
            b.set(x,74,z,GREEN)
        b.fill(x,68,696,x,68,706,'dark_oak_log[axis=z]')
    b.fill(2217,69,704,2219,69,706,SILL)
    b.fill(2217,70,704,2219,73,706,'air')
    b.fill(2217,74,704,2219,74,706,'dark_oak_log[axis=x]')
    for z in (699,703):
        b.fill(2222,73,z+1,2222,73,z+3,'spruce_fence')
        b.set(2222,72,z+2,'dark_oak_fence')
    # 两个三格口，一在西山南梢间，一在北阶外侧的东檐。廊脊随西山直走。
    b.fill(2221,69,694,2223,69,696,SILL)
    b.fill(2221,70,694,2223,73,696,'air')
    b.fill(2222,74,694,2224,74,696,'dark_oak_log[axis=x]')
    b.fill(2219,70,687,2221,74,687,'air')
    for x in (2218,2222):
        b.fill(x,67,686,x,67,695,'stripped_dark_oak_log[axis=z]')
        for z in (688,692):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,73,z,'stripped_mangrove_log')
            b.set(x,74,z,GREEN)
    for z in (690,694):
        b.fill(2218,67,z,2224,67,z,'stripped_dark_oak_log[axis=x]')
    b.fill(2220,67,686,2232,67,686,'dark_oak_log[axis=x]')
    b.fill(2222,71,689,2222,72,691,'spruce_fence')
    b.fill(2222,73,689,2222,73,691,'stripped_dark_oak_log[axis=z]')


def _linhe_turn(b):
    """样1702正堂前廊东出至临河画。南北两处方转，西端与双鹤斋东廊共口。"""
    # 档载十二间，照图97的分划试分五、方转、三、方转、二。西端交口不重计。
    # 两厅口既定，第一折内侧收窄一跨，西侧长廊与东侧短跨不作等分。
    runs=(2178,2181,2184,2186,2189,2192)
    up=(726,722,717,713)
    stub=(2196,2198,2200)
    bx='dark_oak_log[axis=x]'
    bz='dark_oak_log[axis=z]'
    # 转角榀的四柱靠边，走道中线从正堂东门出来的第一步即与南廊相通。
    # 退岸一侧露出条石台脚。南墙西折一小段接转角外柱。
    b.fill(2176,69,726,2196,69,730,SILL)
    b.fill(2192,69,709,2196,69,726,SILL)
    b.fill(2196,69,709,2199,69,713,SILL)
    # 临水角落在现存干岸上。角足接实至岸底，不推移坡线。
    b.fill(2192,64,709,2193,66,711,'andesite')
    b.fill(2192,67,709,2196,68,717,STONE)
    b.fill(2192,68,718,2196,68,726,STONE)
    b.fill(2197,69,714,2198,69,729,'stone_brick_slab')
    b.fill(2197,69,730,2198,70,730,STONE)
    b.fill(2197,71,730,2198,73,730,'white_terracotta')
    b.fill(2197,74,730,2198,74,730,'deepslate_tiles')
    # 石岸两退。保留水面、旧岸底及两座屋台，收边止于西折角。
    b.fill(2177,67,715,2188,67,715,'andesite')
    b.fill(2177,68,715,2188,68,715,'smooth_stone_slab')
    b.fill(2188,67,712,2188,67,714,'andesite')
    b.fill(2188,67,711,2191,67,711,'smooth_stone_slab')
    b.fill(2189,67,712,2191,67,714,'andesite')
    b.fill(2189,68,712,2191,68,715,'smooth_stone_slab')
    b.fill(2189,68,716,2191,68,717,'smooth_stone')
    # 檐下通枋不跨门口落地。长边朝池只设低槛，临房最后一跨与山柱合榀。
    posts={(x,z) for x in runs for z in (726,730)}
    posts.update((x,z) for z in up for x in (2192,2196))
    posts.update((x,z) for x in stub[:-1] for z in (709,713))
    posts.update(((2196,730),(2192,709),(2176,726)))
    for z in (726,730):
        b.fill(2176,74,z,2196,74,z,bx)
        b.fill(2178,70,z,2192,70,z,'dark_oak_fence')
    for x in (2192,2196):
        b.fill(x,74,709,x,74,730,bz)
        b.fill(x,70,713,x,70,726,'dark_oak_fence')
    b.fill(2196,70,727,2196,70,729,'dark_oak_fence')
    b.fill(2193,70,730,2195,70,730,'dark_oak_fence')
    b.fill(2192,70,710,2192,70,712,'dark_oak_fence')
    for z in (709,713):
        b.fill(2192,74,z,2199,74,z,bx)
        b.fill(2192 if z==709 else 2196,70,z,2199,70,z,'dark_oak_fence')
    for x in runs+stub[:-1]:
        z=711 if x>=2196 else 728
        b.fill(x,74,z-2,x,74,z+2,bz)
        for j,f in ((-1,'north'),(1,'south')):
            b.set(x,73,z+j,'dark_oak_stairs[half=top,facing='+f+']')
    for z in up:
        b.fill(2192,74,z,2196,74,z,bx)
        for j,f in ((-1,'west'),(1,'east')):
            b.set(2194+j,73,z,'dark_oak_stairs[half=top,facing='+f+']')
    for x,z in sorted(posts):
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,73,z,'stripped_mangrove_log')
        b.set(x,74,z,GREEN)
    # 双向转角屋面，一次取脊线外包。从主殿东山檐下出，归于廊房西山。
    for x in range(2176,2200):
        for z in range(708,732):
            d=min(max(abs(z-728),x-2194),max(abs(x-2194),711-z,z-728),
                  max(abs(z-711),2194-x))
            if d>3:continue
            if z>729 and x<=2178:continue
            h=77-(d+1)//2
            if d<3:b.set(x,h-1,z,OAK)
            b.set(x,h,z,'polished_deepslate' if not d else 'deepslate_tile_slab' if d%2 else 'deepslate_tiles')
    b.fill(2176,76,729,2176,76,730,'polished_deepslate')
    for z in (728,711):
        b.set(2194,78,z,'polished_deepslate_slab')
        b.fill(2194,74,z,2194,75,z,bx)
        b.set(2194,73,z,'lantern[hanging=true]')
    b.set(2186,73,728,'lantern[hanging=true]')


def _kuoran_east(b):
    """七间正堂东南角出廊。依图97开山面退口，经临河画、绮吟堂至东坡廊。"""
    _linhe_turn(b)
    _kuoran_link(b)
    _kuoran_rooms(b,2208,708,False)
    _kuoran_rooms(b,2232,692,True)
    _kuoran_court(b)
    # 正堂室内脚高71，前廊70。东南通口一步落廊，柱外向北折。
    b.fill(2174,71,731,2175,75,733,'air')
    b.fill(2174,76,731,2174,76,733,'dark_oak_log[axis=z]')
    b.fill(2176,70,731,2176,70,733,'stone_brick_stairs[facing=west]')
    b.fill(2176,71,731,2176,73,733,'air')
    b.fill(2177,70,731,2177,73,733,'air')
    b.fill(2175,74,731,2178,74,733,'dark_oak_log[axis=x]')


def _kuoran_lintel(b,x,y,z,text,facing='s'):
    """油作第411款。借原 lintel 一块式匾背，按当地檐口转向。"""
    from timber import _Frame
    from zones.qichun import lintel

    class Ink(_Frame):
        def fill(self,u,h,v,U,H,V,material):
            self.f(u,h,v,U,H,V,'polished_blackstone')

        def plaque(self,u,h,v,words,facing):
            a,c=self.pt(u,v)
            self.b.plaque(a,h,c,words,facing=self.dirs[0])

    # stone=True 取整条通长背衬，颜色在本地改作墨地。额文照读序交给题额层。
    lintel(Ink(b,x,z,facing),0,y,0,text,stone=True)


def _miaoyuan(b):
    """妙远轩。样1702三间，光绪查勘明言敞厅、坐凳栏杆并花心。"""
    from timber import _Frame,_post,_roof,_brackets
    t=_Frame(b,2124,580,'s')
    cols=(-11,-4,4,11)
    t.f(-12,69,-6,12,69,6,'smooth_stone')
    t.f(-11,69,-5,11,69,5,'spruce_planks')
    for s in (-1,1):
        # 南北正对的两道踏跺。明间不设门扇，两次间栏内各一条坐面。
        t.f(-3,69,7*s,3,69,7*s,t.stairs('stone_brick',2 if s>0 else 0))
        v=5*s
        t.f(-11,76,v,11,76,v,t.beam('dark_oak_log'))
        t.f(-11,75,v,11,75,v,'dark_prismarine')
        for u in cols:
            _post(t,u,v,70,77,'stripped_mangrove_log','smooth_stone',GREEN)
            t.f(u,76,-5,u,76,5,t.beam('dark_oak_log',1))
            for k in (-1,1):
                if abs(u+k)<11:t.s(u+k,74,v,t.stairs('dark_oak',1 if k>0 else 3,True))
        _brackets(t,cols,v,s,70,77,'garden',2)
        for j in (-1,1):
            t.f(j*5,70,v,j*10,70,v,'mangrove_fence')
            t.f(j*5,70,s*4,j*10,70,s*4,'spruce_slab')
            for k in (5,10):t.s(j*k,70,s*4,'dark_oak_planks')
            t.f(j*6,74,v,j*9,74,v,'dark_oak_fence')
        # 山面两段短栏和一根中柱，坐凳收于檐内，不挡南北明间。
        u=11*s
        t.f(u,70,-4,u,70,4,'mangrove_fence')
        t.f(u,74,-4,u,74,4,'dark_oak_fence')
        t.f(u,75,-4,u,75,4,GREEN)
        _post(t,u,0,70,77,'stripped_mangrove_log','smooth_stone',GREEN)
    # 借原有照明，两内架各悬一盏，不作旧档陈设。
    for u in (-4,4):t.s(u,75,0,'lantern[hanging=true]')
    _roof(t,77,23,11,2,'juan_xie','gray','garden',cols)


def _kuoran_qiao(b):
    """样1702北页。三间歇山、周围廊，东山一间小抱厦。东山与内檐对开，檐阶三面。"""
    from timber import _Frame,_roof,_brackets,_post
    t=_Frame(b,2176,604,'s')
    post='stripped_warped_stem'
    cols=(-12,-4,4,12)
    wood='stripped_dark_oak_log'
    t.f(-13,69,-7,13,69,7,'smooth_stone')
    t.f(-12,69,-6,12,69,6,'spruce_planks')
    # 图上正身内槽两次间较明间短，明间格扇在廊后。北口和南口之间留通路。
    for side in (-1,1):
        h=4*side
        for x in (-10,-4,4,10):
            t.f(x,70,h,x,75,h,wood)
            t.s(x,70,h,'polished_andesite')
            t.f(x,75,-6,x,75,6,t.beam(wood,1))
        t.f(-10,74,h,10,74,h,GREEN)
        t.f(-10,75,h,10,75,h,t.beam('spruce_log'))
        for u in (-1,1):
            # 左右各两扇叠向内，中央三格通行。
            for x in (2*u,3*u):
                t.f(x,70,h,x,73,h,'dark_oak_planks')
                t.f(x,72,h,x,73,h,'dark_oak_fence')
            t.f(2*u,70,h-side,2*u,73,h-side,'stripped_dark_oak_log')
            t.f(2*u,72,h-side,2*u,73,h-side,'dark_oak_fence')
            for x in range(5,10):
                t.s(u*x,70,h,STONE)
                t.s(u*x,71,h,t.beam('spruce_log'))
                t.s(u*x,72,h,wood if x==7 else 'white_stained_glass_pane')
                t.s(u*x,73,h,wood if x==7 else 'dark_oak_fence')
                t.s(u*x,74,h,'warped_planks' if x in (6,8) else GREEN)
        # 外檐柱与内檐横枋分层，勿将山面设成封墙。四角留一格回廊，抱厦前后可过。
        v=side*6
        t.f(-12,74,v,12,74,v,GREEN)
        t.f(-12,75,v,12,75,v,t.beam('spruce_log'))
        for u in cols:
            _post(t,u,v,70,76,post,'smooth_stone',GREEN)
            t.f(u,75,-6,u,75,6,t.beam('spruce_log',1))
        _brackets(t,cols,v,side,70,76,'study',2)
        for j in (-4,4):
            _post(t,12*side,j,70,76,post,'smooth_stone',GREEN)
        t.f(12*side,74,-6,12*side,74,6,GREEN)
        t.f(4*side,76,-4,4*side,76,4,t.beam(wood,1))
        t.f(-10,76,3*side,10,76,3*side,t.beam(wood))
        for u in (-10,-4,4,10):
            t.s(u,74,5*side,t.stairs('dark_oak',2 if side>0 else 0,True))
        # 图上阶石外周参差，旧线仍在南北两阶正中。
        t.f(-3,69,8*side,3,69,8*side,'andesite')
        t.f(-2,69,9*side,2,69,9*side,t.stairs('stone_brick',2 if side>0 else 0))
        for u in (-1,1):
            t.s(3*u,69,9*side,'andesite_slab')
            t.s(4*u,69,8*side,'stone_slab')
    # 西山封窗，东山四扇与抱厦东口对景。
    t.f(-10,70,-3,-10,70,3,STONE)
    t.f(-10,71,-3,-10,71,3,t.beam('spruce_log',1))
    t.f(-10,72,-3,-10,72,3,'white_stained_glass_pane')
    t.f(-10,73,-3,-10,73,3,'dark_oak_fence')
    # 样1702 内槽西山两道短划，分作窄、宽、窄。与东山四扇分读。
    for i in (-2,2):
        t.f(-10,71,i,-10,73,i,wood)
        t.s(-10,74,i,GREEN)
        t.f(-11,75,i,-10,75,i,t.beam(wood))
        t.s(-11,74,i,t.stairs('dark_oak',1,True))
    # 临廊一侧设横枋与铰接短木，西廊留出贯通的一格。
    t.f(-10,73,-1,-10,73,1,'spruce_fence')
    t.f(-10,71,-1,-10,71,1,t.beam('spruce_log',1))
    t.f(-9,70,-2,-9,70,2,'spruce_slab')
    for s in (-1,1):
        for i in (2,3):
            t.f(10,70,s*i,10,73,s*i,'dark_oak_planks')
            t.f(10,72,s*i,10,73,s*i,'dark_oak_fence')
        t.f(10*s,74,-4,10*s,74,4,GREEN)
    # 抱厦侧墙从外柱起。按烫样降一层檐，前置小石阶，保留既有东来脚位。
    r=_Frame(b,2190,604,'e')
    r.f(-5,69,-2,5,69,3,'smooth_stone')
    r.f(-4,69,-2,4,69,2,'spruce_planks')
    for side in (-1,1):
        u=4*side
        r.f(u,70,-1,u,70,1,STONE)
        r.f(u,71,-1,u,73,1,'white_terracotta')
        for v in (-2,2):_post(r,u,v,70,75,post,'smooth_stone',GREEN)
        r.f(u,74,-2,u,74,2,r.beam(wood,1))
        r.f(u,73,-2,side*2,73,-2,GREEN)
        r.f(u,70,2,2*side,70,2,STONE)
        r.f(u,71,2,2*side,73,2,'white_terracotta')
        r.f(2*side,70,2,2*side,73,2,wood)
    r.f(-4,74,2,4,74,2,r.beam(wood))
    r.f(-1,73,2,1,73,2,GREEN)
    r.f(-2,69,4,2,69,7,'andesite')
    r.f(-1,69,4,1,69,7,'smooth_stone')
    r.f(-1,69,9,1,69,9,r.stairs('stone_brick',2))
    r.f(-2,69,8,2,69,8,'andesite')
    for i in (-2,2):
        r.s(i,69,9,'andesite_slab')
        r.s(i,69,6,'stone')
    _roof(r,75,9,5,1,'xie','gray','study',(-4,4))
    _roof(t,76,25,13,2,'xie','gray','study',cols)
    # 抱厦正脊下通长脊檩，以下半瓦垫脊会在原版碰撞形体间空出半格。
    r.f(-3,76,0,3,76,0,r.beam(wood))
    for i in (-3,3):r.f(i,75,-2,i,75,2,r.beam('spruce_log',1))
    _kuoran_lintel(b,2176,74,608,'峭蒨居')


def _kuoran_wrap(b,west):
    """静嘉轩及峭蒨居。正身三间，四周设廊。西出后抱厦与东山出抱厦分造。"""
    from timber import _Frame,_brackets,_facade,_post,_roof
    if not west:
        return _kuoran_qiao(b)
    t=_Frame(b,2072,644,'e')
    a,d,c,q,h=10,5,4,7,3
    post='stripped_warped_stem'
    cols=(-a,-c,c,a)
    t.f(-a-1,69,-d-1,a+1,69,d+1,'smooth_stone')
    t.f(-a,69,-d,a,69,d,'spruce_planks')
    # 台内正房收进。两端次间用低槛、疏棂，北廊不再被山墙封住。
    for s in (-1,1):
        _facade(t,(-q,-c,c,q),h*s,70,76,1,'study',False)
        u=q*s
        t.f(u,70,1-h,u,70,h-1,STONE)
        t.f(u,71,1-h,u,71,h-1,t.beam('spruce_log',1))
        t.f(u,72,1-h,u,72,h-1,'white_stained_glass_pane')
        t.f(u,73,1-h,u,73,h-1,'dark_oak_fence')
        t.f(u,74,1-h,u,74,h-1,GREEN)
        t.f(u,75,-h,u,75,h,t.beam('spruce_log',1))
        t.f(u,71,0,u,73,0,post)
        v=s*d
        t.f(-a,75,v,a,75,v,t.beam('spruce_log'))
        t.f(-a,74,v,a,74,v,GREEN)
        for u in cols:
            _post(t,u,v,70,76,post,'smooth_stone',GREEN)
            t.f(u,75,-d,u,75,d,t.beam('spruce_log',1))
        _brackets(t,cols,v,s,70,76,'study',2)
        t.f(a*s,75,-d,a*s,75,d,t.beam('spruce_log',1))
        # 抱厦两侧通廊保留。山面当心不落柱。
        for j in (-h,h):
            _post(t,a*s,j,70,76,post,'smooth_stone',GREEN)
        t.f(s*c,76,-h,s*c,76,h,t.beam('dark_oak_log',1))
    t.f(-3,69,7,3,69,7,t.stairs('stone_brick',2))
    # 图97西侧凸出处约占正屋进深的三分之一。门罩一间收至四格深，正檐轴不动。
    r=_Frame(b,2065,644,'w')
    m=4
    r.f(-m-1,69,-2,m+1,69,3,'smooth_stone')
    r.f(-m,69,-2,m,69,2,'spruce_planks')
    for i in (-m,m):
        r.f(i,70,-2,i,70,2,STONE)
        r.f(i,71,-2,i,74,2,'white_terracotta')
        r.f(i,75,-2,i,75,2,r.beam('dark_oak_log',1))
        for j in (-2,2):_post(r,i,j,70,76,post,'smooth_stone',GREEN)
    r.f(-m,75,-2,m,75,-2,r.beam('spruce_log'))
    _facade(r,(-m,m),2,70,76,1,'study',False)
    r.f(-2,69,4,2,69,4,r.stairs('stone_brick',2))
    # 乾隆御品图182、烫样图95。西门罩檐下另起山墙，脊线与正屋平行。
    _roof(r,76,2*m+1,5,1,'gable','gray','study',(-m,m))
    _roof(t,76,a*2+1,d*2+1,2,'xie','gray','study',cols)
    _kuoran_lintel(b,2077,74,644,'靜嘉軒','e')


def _jingjia_edge(b):
    """静嘉轩东月台。旧照片所见浅色望柱、石栏板。西岸三屋之间留天井。"""
    # 东出月台沿现有岸台。边条各挑出一格，保留原有两处临水观景面。
    b.fill(2079,68,637,2086,68,651,'smooth_stone')
    b.fill(2080,68,638,2085,68,650,SILL)
    _rail(b,2079,637,2086,637,69,True)
    _rail(b,2079,651,2082,651,69,True)
    _rail(b,2082,651,2086,651,69,True)
    _rail(b,2086,637,2086,651,69,True)
    # 图95台侧见阶状轮廓。参图95和西岸旧照，北侧以四格短阶下至水面。
    # 上两级嵌入台缘，最下一级贴水，Y65 的原水面不填。
    b.fill(2080,69,637,2083,69,637,'air')
    b.fill(2080,66,637,2083,67,638,STONE)
    b.fill(2080,66,639,2083,67,639,STONE)
    for i in range(3):
        b.fill(2080,68-i,638-i,2083,68-i,638-i,'stone_brick_stairs[facing=south]')
        if i:b.fill(2080,69-i,638-i,2083,68,638-i,'cave_air')
    for x in (2079,2084):
        b.fill(x,66,637,x,67,639,'smooth_stone')
        b.fill(x,67,636,x,68,636,'andesite')
        # 两颊收为悬出的压面石。底层只到半格，台前不再补成落水的实墩。
        b.fill(x,66,636,x,66,637,'smooth_stone_slab[type=top]')
    # 样1702西垣在楼斋之间仅一细线，与湛存斋以南分间明确的曲尺廊不同。
    for x,p,q in ((2067,622,633),(2067,655,661),(2063,661,663)):
        b.fill(x,69,p,x,69,q,STONE)
        b.fill(x,70,p,x,72,q,'white_terracotta')
        b.fill(x,73,p,x,73,q,'deepslate_tiles')
        b.fill(x,74,p,x,74,q,'deepslate_tile_slab')
    for y,mat in ((69,STONE),(70,'white_terracotta'),(71,'white_terracotta'),(72,'white_terracotta'),(73,'deepslate_tiles'),(74,'deepslate_tile_slab')):
        b.fill(2064,y,661,2066,y,661,mat)
    # 北段抬至楼前。图95可见静嘉轩南阶，南段在两屋之间落回露地。
    b.fill(2070,69,623,2074,69,632,STONE)
    b.fill(2071,69,623,2073,69,632,SILL)
    b.fill(2070,69,656,2074,69,656,'stone_brick_stairs[facing=north]')
    b.fill(2070,69,657,2074,69,661,'air')
    b.fill(2071,69,662,2072,69,662,'stone_brick_stairs[facing=south]')
    for x in (2070,2074):
        b.set(x,69,656,'polished_andesite')
    for x in (2070,2073,2074):b.set(x,69,662,'air')



def _kuoran_foothill(b):
    """《日下旧闻考》与图97山前厅榭。洞西借用登岭原路，出岭沿山麓散磴接峭蒨居。"""
    # 图未绘定林下转折。不添有名建筑、长廊或洞券。就已有两道坡肩起伏，低处夹草。
    def cap(x,z,y,mat):
        b.fill(x,67,z,x,68,z,'dirt')
        if y>68:
            b.fill(x,68,z,x,y-1,z,'andesite' if y>71 else 'dirt')
        b.set(x,y,z,mat)
        b.fill(x,y+1,z,x,max(y+3,75),z,'air')
    # 高径折回处不改丹梯正前旧线，顺坡五级入凹地。
    def tread(x,z,h,facing=''):
        if facing:cap(x,z,h-1,'andesite_stairs[facing='+facing+']')
        else:cap(x,z,h-1,'coarse_dirt' if ((z in (570,574,577,583) and x<2214) or x in (2214,2209,2204,2194)) else 'grass_block')
    for x in range(2213,2216):
        for z in range(563,572):
            tread(x,z,75-max(0,min(5,z-563)),'north' if z<=567 else '')
    for z in (569,570,571):
        for x in range(2208,2213):tread(x,z,70)
    for x in range(2208,2211):
        for z in range(572,576):
            tread(x,z,71+(z>=573),'south' if z<574 else '')
    for z in (573,574,575):
        for x in range(2203,2208):
            tread(x,z,72+(x<=2206),'west' if x==2206 else '')
    for x in range(2203,2206):
        for z in range(576,579):tread(x,z,73)
    for z in range(576,579):
        for x in range(2193,2203):
            tread(x,z,70+sum(x>=v for v in (2196,2199,2202)),'east' if x in (2196,2199,2202) else '')
    for x in range(2193,2196):
        for z in range(579,585):
            tread(x,z,70 if z==579 else 69,'north' if z==579 else '')
    for x in range(2189,2193):
        for z in (582,583,584):tread(x,z,69)
    # 亭前后阶石依样1702拾轮廓，图95可辨临池一段参差驳岸。
    # 收台后原台西南角留作岸石和草沿，维持原水线。
    for z in range(608,613):
        for x in range(2161,2163):
            b.set(x,68,z,'tuff' if (x+z)%2 else 'andesite')
    for x in range(2161,2172):
        b.set(x,68,612,'andesite' if x%3 else 'stone')
        if x in (2162,2165,2166,2169):b.set(x,69,612,'andesite_slab')
    for u,v in ((2161,611),(2183,613),(2185,612),(2186,612),(2188,612)):
        b.set(u,68,v,'tuff')
        b.set(u,69,v,'stone_slab')

    # 图95和旧照，廊基前有一带低驳石。随现有池沿随形叠两三层，仅压住岸土。
    for a,c,edge in ((2161,2171,614),(2172,2173,615),(2174,2176,616),
                     (2177,2178,617),(2179,2181,618),(2182,2183,619),
                     (2184,2186,620),(2187,2190,621),(2191,2195,622)):
        for x in range(a,c+1):
            for i in range(2+(x%5<2)):
                m=('stone','tuff','andesite','stone','mossy_cobblestone','andesite')[(x//2+i)%6]
                y=67 if i or x==2191 or x%5 not in (1,4) else 66
                b.fill(x,66,edge-i,x,y,edge-i,m)
                if not i and y==66:b.set(x,67,edge,'andesite_slab')


def _kuoran_bank(b):
    """就原有高差嵌踏步。具体园路曲折无详图，只通既有岸路与檐台。"""
    # 露径下缘与月台邻接。西岸不再以楼廊凑连，斋前石踏跺止于原岸。
    b.fill(2070,68,623,2074,68,632,'andesite')
    b.fill(2070,68,656,2074,68,662,'andesite')
    # 楼前小坡到妙远轩南岸。保持土坡，不在坡顶加长廊。
    b.fill(2082,68,607,2084,68,608,'andesite')
    b.fill(2083,69,607,2083,69,608,'stone_brick_stairs[facing=east]')
    b.fill(2084,69,607,2096,69,608,'coarse_dirt')
    b.fill(2084,69,607,2084,69,608,'andesite')
    b.fill(2096,68,607,2098,68,608,'andesite')
    b.fill(2096,69,607,2096,69,608,'andesite')
    b.fill(2097,69,607,2097,69,608,'stone_brick_stairs[facing=west]')
    b.fill(2098,69,607,2098,69,608,'air')
    # 低岸沿原坡固定脚面。低于地坪的露径留净空，避免重算土坡时把阶下填平。
    for x,z,end in ((2101,610,616),(2124,601,605)):
        b.fill(x,68,z-1,x+1,68,z-1,'andesite')
        b.fill(x,68,z,x+1,68,z,'stone_brick_stairs[facing=north]')
        b.fill(x,67,z+1,x+1,67,end,'andesite')
        b.fill(x,68,z+1,x+1,68,end,'cave_air')
    # 峭蒨居北廊正对一段缓坡，保留后山标高。
    b.fill(2175,69,583,2177,69,586,'coarse_dirt')
    b.fill(2175,69,587,2177,69,587,'andesite')
    b.fill(2175,69,588,2177,69,588,'stone_brick_stairs[facing=north]')
    b.fill(2175,68,589,2177,68,590,'andesite')
    b.fill(2175,69,589,2177,69,590,'air')


def _guiyue(b):
    """规月桥曲尺游廊。按样1702数柱缝，十一间折九间，后段中五间随券起伏。"""
    # 样1702与图96。水口、券底及踏面不移。X2089..2103 无落水柱，起拱只在台肩以上改。
    x,z=2096,728
    b.water(2089,724,2103,732)
    post='stripped_dark_oak_log'
    brick='stone_bricks'
    rail='dark_oak_fence'
    joist='dark_oak_log'
    tile='deepslate_tiles'
    half='deepslate_tile_slab'
    cross=joist+'[axis=x]'
    beam=joist+'[axis=z]'
    # 南山的窄口正对纵廊。西墙、东栏和整座曲尺廊的转角同移三格，
    # 不再绕至斋身西段。沿原岸上挑一块条石，护脚只收在原干岸。
    zs=tuple(range(682,727,4))
    b.fill(2069,69,682,2073,69,730,brick)
    b.fill(2070,69,682,2072,69,729,SILL)
    b.fill(2072,68,684,2073,68,699,'polished_andesite')
    b.fill(2069,70,682,2069,70,730,STONE)
    b.fill(2069,71,682,2069,74,730,'white_terracotta')
    for p in zs:
        for a in (2069,2073):
            b.set(a,70,p,'smooth_stone')
            b.fill(a,71,p,a,74,p,post)
        b.fill(2069,75,p,2073,75,p,cross)
        if p==726:continue
        b.fill(2073,70,p+1,2073,70,p+3,rail)
        b.set(2073,74,p+1,'dark_oak_stairs[facing=north,half=top]')
        b.set(2073,74,p+3,'dark_oak_stairs[facing=south,half=top]')
    for a in (2069,2073):
        b.fill(a,75,682,a,75,726,beam)
        b.set(a,75,681,beam)
    # 山前原台保留，接头左右各返一段墙。廊的内侧檐柱与斋檐同缝。
    b.fill(2069,70,681,2069,74,681,'white_terracotta')
    b.fill(2073,70,681,2073,74,681,post)
    b.fill(2070,75,681,2072,75,681,cross)
    b.fill(2069,70,730,2073,70,730,STONE)
    b.fill(2069,71,730,2073,74,730,'white_terracotta')
    for p in (726,730):
        b.fill(2069,75,p,2073,75,p,cross)
    for a in (2069,2073):
        b.set(a,70,730,'smooth_stone')
        b.fill(a,71,730,a,74,730,post)
    b.fill(2069,75,726,2069,75,730,beam)
    for v in range(-3,4):
        a=2071+v
        for c in range(682,729+min(2,-v)):
            h=76+(3-abs(v))//2
            b.set(a,h-1,c,beam)
            b.set(a,h,c,half if abs(v)%2 else tile)
    # 水口折算廊桥五间约22格。西头一间贴白墙长于图上比例，东头三间仍接正堂西山。
    xs=(2073,2085,2089,2093,2099,2103,2107,2111,2114,2118)
    # 石券底缘近圆，桥面低处缓起，中央五格平台。踏步沿行进方向自动转向。
    deck=(76,76,76,76,75,75,74,73,72,71,70,69)
    soffit=(75,75,75,74,74,73,71,69)
    def height(d):return deck[min(abs(d),11)]
    for a in range(2074,2119):
        d=a-x
        j=abs(d)
        y=height(d)
        rise=height(j+1)<y
        if j<8:
            lo=soffit[j]
            b.fill(a,lo,z-2,a,y-1,z+2,'polished_diorite')
            for q in (z-2,z+2):
                b.set(a,lo,q,'smooth_quartz')
            if j in (2,4,5,6):
                b.fill(a,lo-1,z-2,a,lo-1,z+2,'smooth_quartz_slab[type=top]')
        elif j<=10:
            b.fill(a,61,z-2,a,y-1,z+2,brick)
            for q in (z-2,z+2):b.fill(a,68,q,a,y-1,q,'polished_diorite')
        # 原东台岸上短挑，台下不入水。衔接原有券脚，石色分出翼肩。
        if j>10 and (2081<=a<=2107):
            b.fill(a,y,z-2,a,y,z+2,'polished_diorite')
        else:
            b.fill(a,y,z-2,a,y,z+2,'smooth_quartz' if j<=10 else brick)
        if rise:
            face='west' if d>0 else 'east'
            b.fill(a,y,z-1,a,y,z+1,f'quartz_stairs[facing={face}]')
        else:
            b.fill(a,y,z-1,a,y,z+1,'smooth_quartz' if j<11 else SILL)
        for k in (-2,2):
            c=z+k
            if a in xs:
                b.set(a,y+1,c,'smooth_stone')
                b.fill(a,y+2,c,a,y+5,c,post)
            elif k==2 and (a<2085 or a>2107):
                b.set(a,y+1,c,STONE)
                b.fill(a,y+2,c,a,y+5,c,'white_terracotta')
            else:
                b.set(a,y+1,c,rail)
                if rise:b.set(a,y+2,c,'dark_oak_slab')
            b.set(a,y+6,c,cross)
            if a-1 in xs or a+1 in xs:
                b.set(a,y+5,c,'dark_oak_stairs[half=top,facing='+
                      ('west' if a-1 in xs else 'east')+']')
        if a in xs:b.fill(a,y+6,z-2,a,y+6,z+2,beam)
    # 沿桥身取卷棚灰瓦。坡度在脊、瓦面、檐下各自连续，端部合入平廊。
    for a in range(2069,2120):
        d=a-x
        y=height(d)
        for k in range(-3,4):
            if a<=2073 and z+k<728+min(2,2071-a):continue
            e=y+7+(3-abs(k))//2
            b.set(a,e-1,z+k,cross)
            b.set(a,e,z+k,half if abs(k)%2 else tile)
    # 图97桥面中部束窄，东西两肩各向池、溪撇开。加宽只取廊外翼石，
    # 保留券内原净高及原水体。浅色券脸与斜压面参图96，不摹不清的题刻。
    for sign in (-1,1):
        for face in (-1,1):
            for j,edge in ((6,3),(7,3),(8,4),(9,4),(10,5),(11,5)):
                a=x+sign*j
                top=height(j)
                for off in range(3,edge+1):
                    c=z+face*off
                    lo=soffit[j] if j<=7 else 66
                    cap=top-1-(off-3)//2
                    b.fill(a,lo,c,a,cap-1,c,'polished_diorite')
                    b.set(a,cap,c,'smooth_stone_slab')
                    if j in (6,7):b.set(a,lo,c,'smooth_quartz')
                    if j==6:b.set(a,lo-1,c,'smooth_quartz_slab[type=top]')
            # 两坡各收一条横扶手，明间用透栏，留桥顶低头看池的视线。
            for j in range(4,11):
                a=x+sign*j
                if a in xs:continue
                y=height(j)
                b.set(a,y+2,z+2*face,'dark_oak_slab')
    # 两端白墙下部参照图96作连续灰脚。东面旧临水间让开，不填原有水隙。
    b.fill(2069,68,730,2085,68,730,'stone_bricks')
    b.fill(2110,68,730,2117,68,730,'stone_bricks')
    # 保持现状水边。翼石外和西岸挑沿下原有水面不被自动找平。
    b.water(2074,685,2075,685)
    b.water(2073,686,2075,699)
    for side in (-1,1):
        b.water(2086,z+side*4,2088,z+side*7)
        b.water(2083,z+side*5,2085,z+side*5)
        b.water(2084,z+side*6,2085,z+side*6)
    # 仅沿用平廊已有的游览照明。桥顶明间不另挂灯。
    for a,c in ((2071,690),(2071,706),(2071,722),(2114,728)):
        b.set(a,74,c,'lantern[hanging=true]')
    # 廊额见《圆明园的故事》页120。向南与黑地取本园惯例，未据旧照辨字。
    _kuoran_lintel(b,2096,81,730,'規月橋')
    # 从南坪过双鹤斋入前院。北廊明间的两道台口与图97中线合，原斋身、柱架不变。
    b.fill(2146,69,766,2150,69,766,'stone_brick_stairs[facing=south]')
    b.fill(2146,69,770,2150,69,770,'stone_brick_stairs[facing=north]')
    # 东端接正堂西山前后的通廊，不从山墙中凿门。
    b.fill(2118,69,727,2120,69,729,SILL)
    b.fill(2119,69,722,2120,69,723,SILL)
    b.fill(2118,69,722,2118,69,723,'stone_brick_stairs[facing=east]')
    b.fill(2120,70,722,2120,70,723,'polished_andesite_stairs[facing=east]')
    b.set(2120,70,735,'polished_andesite_stairs[facing=east]')


def _yingshan(b):
    """样1702池西北楼。西垣抵两山，南北到顶，东向临池开扇。"""
    from timber import _Frame,_post,_facade,_brackets,_rise,_roof,_shell
    t=_Frame(b,2072,612,'e')
    post='stripped_warped_stem'
    beam='dark_oak_log[axis=z]'
    cross='spruce_log[axis=x]'
    cols=(-9,-3,3,9)
    # 图97仅东明间有踏跺。旧台口五格不改，下皮两边用小块条石收住。
    t.f(-10,69,-6,10,69,6,'smooth_stone')
    t.f(-9,69,-5,9,69,5,'spruce_planks')
    t.f(-2,69,7,2,69,7,t.stairs('stone_brick',2))
    for j in (-3,3):
        t.s(j,69,7,'smooth_stone_slab')
    # 二层楼板止于山墙及西背墙，惟东面有临水挑沿。底层南北仍从东廊进出。
    t.f(-9,76,-5,9,76,5,'spruce_planks')
    t.f(-9,76,-5,9,76,-5,'white_terracotta')
    t.f(-9,76,6,9,76,6,beam)
    t.f(-9,77,6,9,77,6,'mangrove_fence')
    for j in (-9,9):
        t.f(j,76,-5,j,76,3,'white_terracotta')
        t.f(j,76,4,j,76,5,cross)
        t.s(j,77,4,'mangrove_fence')
    for h in (70,77):
        # 西缝为实墙，后金柱随明间两界保留。北次间西端让给折梯平台。
        t.f(-9,h,-5,9,h,-5,STONE)
        t.f(-9,h+1,-5,9,h+4,-5,'white_terracotta')
        t.f(-9,h+5,-5,9,h+5,-5,beam)
        t.f(-9,h+5,-4,9,h+5,-4,beam)
        t.f(-9,h+5,5,9,h+5,5,beam)
        t.f(-9,h+4,5,9,h+4,5,'dark_prismarine')
        _facade(t,cols,3,h,h+6,2,'study',False)
        for j in (-9,9):
            t.f(j,h,-5,j,h,3,STONE)
            t.f(j,h+1,-5,j,h+4,3,'white_terracotta')
            t.f(j,h+5,-5,j,h+5,3,cross)
        for j in cols:
            _post(t,j,5,h,h+6,post,'smooth_stone',GREEN)
            if abs(j)==3:
                _post(t,j,-4,h,h+6,post,'smooth_stone',GREEN)
                t.f(j,h+4,-3,j,h+4,-2,t.stairs('dark_oak',2,True))
            t.f(j,h+5,-5,j,h+5,5,cross)
        # 进深处的明间隔扇向两边收起。次间下层槛窗，上层中段开扇向东借景。
        for sign in (-1,1):
            c=612+sign*6
            b.fill(2075,h+1,c-2,2075,h+1,c+2,beam)
            b.fill(2075,h+2,c-2,2075,h+3,c+2,'white_stained_glass_pane')
            b.fill(2075,h+4,c-2,2075,h+4,c+2,'dark_oak_fence')
            if h==77:
                b.fill(2075,h+1,c-1,2075,h+3,c+1,'air')
                b.fill(2075,h,c-1,2075,h,c+1,beam)
            for v in (-2,2):
                b.fill(2075,h+2,c+v,2075,h+3,c+v,post)
            u=612+sign*3
            b.fill(2073,h+5,u,2077,h+5,u,cross)
            b.fill(2075,h+4,u,2077,h+4,u,'dark_prismarine')
        b.fill(2075,h+4,610,2075,h+4,614,'dark_oak_fence')
        b.fill(2075,h+5,610,2075,h+5,614,beam)
    # 北次间内梯原位不变。单道屋盖东西出檐，南北实山各挑出一格瓦陇。
    _rise(t,-9,9,-5,3,70,7)
    for j in cols:
        t.s(j,75,6,t.stairs('dark_oak',2,True))
    _brackets(t,cols,5,1,77,83,'study',2)
    # 背墙无外廊，西侧檐口仅出承檩，不挂廊灯。
    t.f(-9,83,-6,9,83,-6,beam)
    for j in cols:
        t.s(j,82,-6,cross)
        t.s(j,81,-6,t.stairs('dark_oak',0,True))
    _roof(t,83,19,11,2,'gable','gray','study',cols)
    for u,k,v,mat,below in _shell(19,11,2,'gable','gray')[0]:
        if abs(u)!=9:continue
        j=10 if u>0 else -10
        t.s(j,83+k,v,mat)
        if below:t.s(j,82+k,v,cross if k>1 else below)
        if k>=2 and abs(v)<=5:
            t.s(u,81+k,v,'white_terracotta')
    # 近山转角用出挑檩头承瓦。山侧不作绕廊或对外窗。
    for j in (-10,10):
        for v in (-5,5):t.s(j,82,v,beam)
    # 梯井两侧随洞口留栏，梯段、平台和向东进入上檐的五格开口不缩。
    for c in (604,606):
        b.fill(2068,77,c,2071,77,c,'dark_oak_fence')
        b.set(2071,77,c,'dark_oak_planks')
        b.set(2071,78,c,'dark_oak_slab')
    for z in (603,609,615,621):
        b.fill(2077,76,z,2078,76,z,cross)
        b.set(2078,77,z,'mangrove_planks')
        b.set(2078,78,z,'mangrove_slab')
    _kuoran_lintel(b,2077,81,612,'影山樓','e')


def _shuanghe_roof(b,half,cols,rows,high):
    """正堂单卷与斋屋勾连搭。各坡按半格起翘，双卷共用中缝天沟。"""
    center=2148
    eave=78
    a,c=center-half,center+half
    # 每段给北口、屋脊、南口。中缝不能重复落两套山墙。
    for i,(north,ridge,south) in enumerate(rows):
        for z in range(north+(i>0),south+1):
            if z<=ridge:
                span=ridge-north
                u=z-north
            else:
                span=south-ridge
                u=south-z
            h=round((high-1)*u/span)+int(2*u>span)
            top=eave+h//2
            b.fill(a-2,top-1,z,c+2,top-1,z,'dark_oak_log[axis=x]')
            b.fill(a-2,top,z,c+2,top,z,'deepslate_tiles' if h%2 else 'deepslate_tile_slab')
            for x in cols:
                b.fill(x,76,z,x,top-1,z,'spruce_log[axis=z]')
            for x,s in ((a,-1),(c,1)):
                b.fill(x,77,z,x,top-1,z,'white_terracotta')
                b.set(x,top-1,z,'dark_oak_planks')
                if z==ridge:
                    b.fill(x,78,z-1,x,78,z+1,'dark_prismarine')
                    b.set(x,79,z,'spruce_planks')
                b.set(x+s*2,top,z,'polished_deepslate' if h%2 else 'polished_deepslate_slab')
                if z in (north+2,ridge,south-2):
                    b.fill(x,77,z,x+2*s,77,z,'dark_oak_log[axis=x]')
            if z==ridge:
                b.fill(a-2,top,z,c+2,top,z,'polished_deepslate')
                b.fill(a-1,top+1,z,c+1,top+1,z,'polished_deepslate_slab')
                for x,side in ((a-2,'west'),(c+2,'east')):
                    b.set(x,top+1,z,'polished_deepslate_stairs[facing='+side+']')
            elif i==0 and len(rows)==2 and z==south:
                b.fill(a-2,top,z,c+2,top,z,'polished_deepslate_slab')
        b.fill(a,77,ridge,c,77,ridge,'dark_oak_log[axis=x]')


def _shuanghe_screen(b,cols,z,post,doors=(0,)):
    """整行槛窗，明间收扇。开间号以正中为零。"""
    e='dark_oak_log[axis=x]'
    for j,(left,right) in enumerate(zip(cols,cols[1:])):
        a,c=left+1,right-1
        x=(a+c)//2
        through=j-len(cols)//2+1 in doors
        b.fill(a,71,z,c,71,z,'spruce_planks')
        b.fill(a,72,z,c,72,z,e)
        b.fill(a,73,z,c,74,z,'white_stained_glass_pane')
        b.fill(a,75,z,c,75,z,'dark_oak_fence')
        if through:
            b.fill(a,71,z,c,74,z,'air')
            for v in (a,c):
                b.fill(v,71,z,v,74,z,'dark_oak_planks')
                b.fill(v,72,z,v,74,z,'spruce_fence')
        else:
            b.fill(x,73,z,x,75,z,'spruce_fence')
            for v in (a,c):b.fill(v,73,z,v,75,z,'spruce_planks')
        b.fill(a,76,z,c,76,z,e)
    for x in cols:
        b.set(x,71,z,'smooth_stone')
        b.fill(x,72,z,x,76,z,post)
    b.fill(cols[0],77,z,cols[-1],77,z,e)


def _shuanghe_porch(b,cols,z,post):
    """廊檐外缝。柱头承枋，不向通道下垂。"""
    b.fill(cols[0],76,z,cols[-1],76,z,'dark_oak_log[axis=x]')
    b.fill(cols[0],77,z,cols[-1],77,z,'dark_prismarine')
    for x in cols:
        b.set(x,71,z,'smooth_stone')
        b.fill(x,72,z,x,76,z,post)
        b.set(x,77,z,'spruce_planks')
        for sign,d in ((-1,'east'),(1,'west')):
            if cols[0]<x+sign<cols[-1]:
                b.set(x+sign,75,z,'dark_oak_stairs[facing='+d+',half=top]')


def _shuanghe_step(b,x,z,side):
    # 原正堂、双鹤斋出入的两级和脚高不动，侧石收口。
    dz=1 if side=='north' else -1
    b.fill(x-3,69,z,x+3,69,z,STONE)
    for j in range(2):
        b.fill(x-3,70-j,z+j*dz,x+3,70-j,z+j*dz,'stone_brick_stairs[facing='+side+']')
        for u in (x-4,x+4):
            b.fill(u,69,z+j*dz,u,70-j,z+j*dz,'smooth_stone')


def _kuoran_main(b):
    """样1702七间主屋、北面三间歇山抱厦，廓然大公殿旧照核山面与石栏。"""
    from timber import _Frame,_roof
    cols=(2124,2130,2137,2144,2152,2159,2166,2172)
    middle=cols[2:-2]
    post='stripped_mangrove_log'
    # 台面接原两廊和原石阶。内缝深十格，北抱厦九格，前后外檐各约三格。
    b.fill(2121,69,721,2175,70,735,STONE)
    b.fill(2121,70,721,2175,70,735,SILL)
    b.fill(2135,69,711,2161,70,721,STONE)
    b.fill(2135,70,711,2161,70,721,SILL)
    b.fill(2124,69,736,2172,70,736,STONE)
    b.fill(2125,70,724,2171,70,733,'spruce_planks')
    b.fill(2138,70,715,2158,70,724,'spruce_planks')
    _shuanghe_step(b,2148,736,'north')
    b.fill(2144,69,710,2152,70,710,'smooth_stone')
    _shuanghe_step(b,2148,709,'south')
    _shuanghe_screen(b,cols,734,post)
    _shuanghe_porch(b,cols,736,post)
    for ends in (cols[:3],cols[-3:]):
        _shuanghe_screen(b,ends,724,post,())
        _shuanghe_porch(b,ends,721,post)
    _shuanghe_screen(b,middle,715,post)
    _shuanghe_porch(b,middle,712,post)
    # 东廊转角退到柱外再上月台，两侧不在山墙另开一门。
    b.fill(2176,69,723,2177,69,725,SILL)
    b.fill(2176,70,723,2176,70,724,'stone_brick_stairs[facing=west]')
    b.fill(2178,69,723,2178,69,724,'stone_brick_stairs[facing=west]')
    # 山墙下灰砖上白灰。东山有门，旧照所见西山不穿堂。
    for x in (2124,2172):
        b.fill(x,71,725,x,75,733,'white_terracotta')
        b.fill(x,71,725,x,74,733,'stone_bricks')
        b.fill(x,76,724,x,76,734,'dark_oak_log[axis=z]')
        b.fill(x,77,721,x,77,736,'spruce_log[axis=z]')
    b.fill(2172,71,731,2172,74,733,'air')
    b.fill(2172,71,730,2172,75,730,post)
    b.fill(2172,75,730,2172,75,734,'dark_oak_log[axis=z]')
    # 后期图029-3两梢分隔可和旧柱缝相参。只用两头的隔扇和北侧通口。
    for x in (2137,2159):
        b.fill(x,71,728,x,75,733,'spruce_planks')
        b.fill(x,73,729,x,74,732,'white_stained_glass_pane')
        b.fill(x,75,725,x,75,733,'dark_oak_log[axis=z]')
        b.fill(x,71,728,x,75,728,post)
    # 抱厦两侧槛窗和明间夹柱间的通透花罩。不安复修图所列床榻。
    for x in (2137,2159):
        b.fill(x,71,716,x,72,723,'spruce_planks')
        b.fill(x,73,716,x,74,723,'white_stained_glass_pane')
        b.fill(x,75,716,x,75,723,'dark_oak_fence')
        b.fill(x,76,715,x,76,724,'dark_oak_log[axis=z]')
        b.fill(x,71,719,x,76,719,post)
    for x in (2144,2152):
        b.fill(x,76,715,x,76,724,'spruce_log[axis=z]')
        b.fill(x,75,716,x,75,723,'dark_oak_fence')
        for z in (719,724):
            b.set(x,71,z,'smooth_stone')
            b.fill(x,72,z,x,76,z,post)
        for z in (716,718,720,723):b.set(x,74,z,'spruce_fence')
    b.fill(2137,77,724,2159,77,724,'dark_oak_log[axis=x]')
    for x in (2133,2163):
        for z in (723,735):
            b.set(x,76,z,'dark_oak_planks')
            b.set(x,75,z,'lantern[hanging=true]')
    # 悬山大屋面高于抱厦，两坡在交接处共用檩线，抱厦屋脊止于正屋北坡。
    _roof(_Frame(b,2148,717,'s'),78,23,11,2,'xie','gray','garden',(-11,-4,4,11))
    _shuanghe_roof(b,24,cols,((719,729,738),),10)
    for x in (2137,2144,2152,2159):b.fill(x,77,712,x,77,724,'spruce_log[axis=z]')
    # 原台沿有两折。只在已有实台范围落栏板，保留中央七格下船踏口。
    for sign in (-1,1):
        x=2148+13*sign
        for u in range(5,14):
            p=2148+u*sign
            b.set(p,69,709,'stone_brick_wall')
            if u in (5,9,13):
                b.set(p,69,709,'smooth_stone')
                b.set(p,70,709,'smooth_stone_slab')
        b.set(x,69,710,'smooth_stone')
        for z in range(710,721):
            b.set(x,70,z,'stone_brick_wall' if z==710 else SILL)
            b.set(x,71,z,'stone_brick_wall')
            if z in (711,716,720):
                b.set(x,71,z,'smooth_stone')
                b.set(x,72,z,'smooth_stone_slab')
        for u in range(13,27):
            p=2148+u*sign
            b.set(p,71,721,'stone_brick_wall')
            if u in (13,18,23,26):
                b.set(p,71,721,'smooth_stone')
                b.set(p,72,721,'smooth_stone_slab')
    # 月台石面依原岸线收进，不扩台址。水面上两层只包已有土岸，七格水阶保持原样。
    for sign in (-1,1):
        b.fill(2148+4*sign,66,707,2148+13*sign,66,708,STONE)
        b.fill(2148+4*sign,67,707,2148+13*sign,67,708,'smooth_stone')
        b.fill(2148+14*sign,66,708,2148+15*sign,66,718,STONE)
        b.fill(2148+14*sign,67,708,2148+15*sign,67,718,SILL)
        b.fill(2148+4*sign,66,706,2148+4*sign,67,706,STONE)
    # 柱础优先，悬山下的廊柱与栏板共缝。
    for x in cols[:2]+cols[-2:]:
        b.set(x,71,721,'smooth_stone')
        b.set(x,72,721,post)


def _shuanghe_west160(b):
    """双鹤斋西梢。故宫装修黄签与样029-3互校，沿用晚查图的床窗关系。"""
    # 西次间西缝两头为门口。门旁槛窗向床，南口和原柱不动。帘扇未详。
    b.fill(2137,71,775,2137,74,776,'air')
    b.fill(2137,71,777,2137,74,777,'stripped_spruce_log')
    b.fill(2137,72,778,2137,72,780,'dark_oak_log[axis=z]')
    b.fill(2137,75,775,2137,75,780,'dark_oak_log[axis=z]')

    # 西梢后卷，高矮床横置。两道几腿床罩收在床沿，北窗下和南侧都留脚地。
    # 半级高差、罩脚与牙头仅取意，不移入画中器物。
    b.fill(2132,71,779,2136,71,780,'spruce_planks')
    for z in (778,781):
        b.fill(2133,71,z,2135,71,z,'spruce_slab')
        b.fill(2132,75,z,2136,75,z,'dark_oak_log[axis=x]')
        for x,inner,side in ((2132,2133,'west'),(2136,2135,'east')):
            b.set(x,71,z,'dark_oak_planks')
            b.fill(x,72,z,x,74,z,'dark_oak_fence')
            b.set(inner,74,z,'spruce_stairs[facing='+side+',half=top]')

    # 前檐床临南窗，保留旧窗棂、窗下板及中缝落地罩。床沿下部内收半格。
    b.fill(2133,71,793,2135,71,793,'spruce_planks')
    b.fill(2133,71,792,2135,71,792,'spruce_stairs[facing=south,half=top]')
    for x in (2132,2136):
        b.fill(x,71,792,x,71,793,'dark_oak_log[axis=z]')


def _shuanghe_house(b):
    """双鹤斋。样029-002前卷十四尺、后卷十八尺，中缝隔扇，五间在同一组柱线上。"""
    cols=(2131,2137,2144,2152,2159,2165)
    post='stripped_warped_stem'
    b.fill(2130,69,774,2166,70,795,STONE)
    b.fill(2130,70,774,2166,70,795,SILL)
    b.fill(2132,70,775,2164,70,793,'spruce_planks')
    _shuanghe_step(b,2148,795,'north')
    _shuanghe_step(b,2148,773,'south')
    _shuanghe_screen(b,cols,774,post)
    _shuanghe_screen(b,cols,794,post)
    _shuanghe_screen(b,cols,785,post,(-2,0,2))
    # 两梢的中柱间，东八方罩，西落地罩。按几何轮廓取意。
    for u,c in ((2132,2136),(2160,2164)):
        b.fill(u,71,785,c,75,785,'air')
        for x,face in ((u,'west'),(c,'east')):
            if u>2148:
                b.set(x,71,785,'dark_oak_stairs[facing='+face+']')
                b.set(x,75,785,'dark_oak_stairs[facing='+face+',half=top]')
            else:
                b.fill(x,71,785,x,75,785,'spruce_fence')
        b.fill(u+1,75,785,c-1,75,785,'dark_oak_fence')
    for x in (2131,2165):
        b.fill(x,71,775,x,76,793,'white_terracotta')
        b.fill(x,71,775,x,72,793,'stone_bricks')
        b.fill(x,76,774,x,76,794,'dark_oak_log[axis=z]')
        b.fill(x,71,785,x,76,785,post)
    # 前卷两梢与中三间有板壁。前后分别从中缝两头通行。
    for x in (2137,2159):
        b.fill(x,71,786,x,75,793,'spruce_planks')
        b.fill(x,75,786,x,75,793,'dark_oak_log[axis=z]')
        b.fill(x,71,775,x,72,780,'spruce_planks')
        b.fill(x,73,775,x,75,780,'white_stained_glass_pane' if x<2148 else 'spruce_fence')
        b.fill(x,71,781,x,75,781,post)
        b.fill(x,75,782,x,75,784,'dark_oak_log[axis=z]')
    _shuanghe_west160(b)
    # 明间西碧纱橱、东落地罩各取一段。
    b.fill(2144,71,775,2144,71,781,'dark_oak_planks')
    b.fill(2144,72,775,2144,75,781,'green_stained_glass_pane')
    for z in (778,781):b.fill(2144,72,z,2144,75,z,post)
    for z in (775,784):b.fill(2152,71,z,2152,75,z,'dark_oak_fence')
    b.fill(2152,75,776,2152,75,783,'spruce_fence')
    for z in (776,783):b.set(2152,74,z,'dark_oak_fence')
    _shuanghe_roof(b,17,cols,((772,779,785),(785,790,796)),6)
    for x in cols:
        b.fill(x,76,774,x,76,794,'spruce_log[axis=z]')
        b.fill(x,77,774,x,77,794,'dark_oak_log[axis=z]')
    # 后进深朝院一檩与后廊接出，两个梢间头顶各留梁托。
    for x in cols:
        b.fill(x,75,771,x,76,774,'spruce_log[axis=z]')
    # 样1702图97两山外沿折接廊基，斋东与值房分开。窄边只压半格，不堵巷。
    for x in (cols[0]-1,cols[-1]+1):
        b.fill(x,69,771,x,69,773,'polished_andesite_slab')
    # 《圆明园的故事》文件122图2烫样，样029-002记后廊深四尺一寸。高卷与低廊交接处，
    # 沿原六根顺梁逐间合檐。以一行低瓦、半坡及檐下横木表现高差。
    for left,right in zip(cols,cols[1:]):
        b.fill(left+1,75,771,right-1,75,771,'deepslate_tiles')
        b.fill(left+1,76,771,right-1,76,771,'deepslate_tile_stairs[facing=south]')
        b.fill(left+1,76,772,right-1,76,772,'dark_oak_log[axis=x]')
    for x in (2140,2156):
        for z in (779,790):
            b.set(x,76,z,'spruce_planks')
            b.set(x,75,z,'lantern[hanging=true]')


def _shuanghe_duty(b):
    """东值房北面依图97三踏口，一门带一窗。三组各两间，隔法及背窗为推定。"""
    from timber import _Frame,_roof
    wood='stripped_spruce_log'
    beam='dark_oak_log[axis=x]'
    # 西山留窄弄。原址南缘留条石护脚，明沟不作水渠。
    b.fill(2169,69,778,2201,69,786,STONE)
    b.fill(2171,69,780,2199,69,784,'spruce_planks')
    for z in (779,785):
        b.fill(2170,70,z,2200,70,z,'stone_bricks')
        b.fill(2170,71,z,2200,71,z,beam)
        b.fill(2170,72,z,2200,73,z,'white_stained_glass_pane')
        b.fill(2170,74,z,2200,74,z,beam)
        for x in range(2170,2201,5):
            b.fill(x,70,z,x,74,z,wood)
            b.set(x,70,z,'andesite')
    for x in (2170,2200):
        b.fill(x,70,780,x,74,784,'white_terracotta')
        b.fill(x,70,780,x,71,784,STONE)
    for x in (2180,2190):
        b.fill(x,70,780,x,73,784,'spruce_planks')
    for x in range(2170,2201,5):
        b.fill(x,74,779,x,74,785,'dark_oak_log[axis=z]')
    for x in (2172,2182,2192):
        # 样1702 三处北踏口皆宽于门道。中央两格照旧起步，左右各收半级，
        # 条石落在原台口内，前坪的横路和东侧下坡仍通。
        b.fill(x-1,69,777,x+2,69,777,'polished_andesite_slab')
        b.fill(x-1,69,778,x+2,69,778,SILL)
        b.fill(x,69,777,x+1,69,777,'stone_brick_stairs[facing=south]')
        b.fill(x,70,779,x+1,73,779,'air')
        for u in (x-1,x+2):
            b.fill(u,70,779,u,73,779,'dark_oak_planks')
        b.fill(x,73,779,x+1,73,779,'dark_oak_fence')
        b.fill(x-1,72,785,x+2,73,785,'white_terracotta')
        b.fill(x+4,72,779,x+4,73,779,'spruce_fence')
        b.fill(x+7,72,785,x+7,73,785,'spruce_fence')
    # 沿北檐留一行通路，东端从原坡下到阶前，三道门都能步行到达。
    b.fill(2170,68,776,2198,68,776,'andesite')
    # 北坡比阶前坪高一层。踏头贴坡，坡脚与房前第一级之间留四格平路。
    b.fill(2192,69,770,2193,69,771,'coarse_dirt')
    b.fill(2192,69,772,2193,69,772,'stone_brick_stairs[facing=north]')
    b.fill(2192,68,775,2193,68,775,'andesite')
    _roof(_Frame(b,2185,782,'s'),75,31,7,2,'gable','gray','service',(-15,-10,-5,0,5,10,15))
    # 样1702图97东墙的直段与最东一间的外山在一线上。北折抵廊座，南入檐，保留角柱。
    wall=2200
    b.fill(wall,69,730,wall,70,778,STONE)
    b.fill(wall,71,730,wall,73,778,'white_terracotta')
    b.fill(wall,74,730,wall,74,778,'deepslate_tiles')
    b.fill(wall,75,730,wall,75,777,'polished_deepslate_slab')
    b.fill(2198,69,730,wall-1,70,730,STONE)
    b.fill(2198,71,730,wall-1,73,730,'white_terracotta')
    b.fill(2198,74,730,wall-1,74,730,'deepslate_tiles')
    b.fill(2198,75,730,wall-1,75,730,'polished_deepslate_slab')
    b.set(wall-1,68,776,'andesite')


def _shuanghe_wings(b):
    """样1702与查勘。双鹤斋后两转角廊，每边纵九间、横二间，中一间两面出入。"""
    post='stripped_dark_oak_log'
    bx='dark_oak_log[axis=x]'
    bz='dark_oak_log[axis=z]'
    def pillar(x,z):
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,74,z,post)
    # 方转共用一根角檩。正堂两山口接廊，抬阶仍循东西旧廊走向。
    for side in (-1,1):
        x=2148+28*side
        out=x+2*side
        mid=x-2*side
        b.fill(x-2,69,730,x+2,69,770,SILL)
        b.fill(out,70,731,out,70,770,STONE)
        b.fill(out,71,731,out,73,770,'white_terracotta')
        b.fill(mid,70,736,mid,70,765,'dark_oak_fence')
        b.fill(out,74,730,out,74,770,bz)
        b.fill(mid,74,730,mid,74,766,bz)
        for z in range(732,769,4):
            pillar(out,z)
            if z>=736 and z<768:pillar(mid,z)
            if z>=736:b.fill(x-2,74,z,x+2,74,z,bx)
        # 外墙看得见封白，与两侧踏口同轴的三格通道前后对穿。
        for q in (out,mid):
            b.fill(q,70,749,q,73,751,'air')
            b.fill(q,73,749,q,73,751,'spruce_fence')
            b.fill(q,74,749,q,74,751,bz)
            direct='west' if q>x else 'east'
            b.fill(q,69,749,q,69,751,'stone_brick_stairs[facing='+direct+']')
        for z in (749,751):
            b.set(out,72,z,'dark_oak_stairs[half=top,facing='+('north' if z<750 else 'south')+']')
        b.fill(out,69,766,2148,69,770,SILL)
        b.fill(mid,70,766,2148,70,766,'dark_oak_fence')
        b.fill(out,70,770,2148+side*17,70,770,STONE)
        b.fill(out,71,770,2148+side*17,73,770,'white_terracotta')
        for z in (766,770):b.fill(out,74,z,2148,74,z,bx)
        for d in (28,23,17,11,4):
            col=2148+side*d
            if d!=28:pillar(col,766)
            pillar(col,770)
            b.fill(col,74,766,col,74,770,bz)
        # 纵向三格净走道，回折廊下亦留三格。中缝屋脊顺着转角交圈。
        for u in range(min(x-3,2148),max(x+3,2148)+1):
            for z in range(730,772):
                r=min(max(abs(u-x),z-768),max(abs(z-768),side*(u-x)))
                if r>3:continue
                y=75+(3-r)//2
                b.set(u,y-1,z,bx if abs(u-x)>abs(z-768) else bz)
                b.set(u,y,z,'deepslate_tile_slab' if r%2 else 'deepslate_tiles')
        # 向院面柱间缩小木挂落，正对穿口保留挑檐净高。
        for z in range(736,764,4):
            if z==748:continue
            b.set(mid,73,z+1,'spruce_stairs[half=top,facing=north]')
            b.set(mid,73,z+3,'spruce_stairs[half=top,facing=south]')
        for z in (740,756,768):
            b.set(x,74,z,bx)
            b.set(x,73,z,'lantern[hanging=true]')
        for d in (11,23):
            b.set(2148+side*d,73,768,'lantern[hanging=true]')
    # 正堂西山沿旧桥廊接南北两肩，不挪原有桥首阶。东山门接临河画旧廊。
    b.fill(2118,69,724,2120,69,731,SILL)
    b.fill(2119,69,723,2119,69,735,SILL)
    b.fill(2120,69,723,2120,69,735,SILL)
    b.fill(2118,74,723,2118,74,731,bz)
    for z in (724,730):pillar(2118,z)
    for u in range(2118,2122):
        b.fill(u,75,723,u,75,731,bz)
        b.fill(u,76,723,u,76,731,'deepslate_tiles')
    # 接规月桥平廊的原檐口，桥檐线在廊角连续。两肩旧阶仍由桥端施工。
    b.fill(2117,75,725,2117,75,731,'deepslate_tile_slab')
    for z in (725,731):b.set(2120,75,z,'deepslate_tiles')
    b.fill(2176,69,731,2178,69,735,SILL)
    b.fill(2176,70,731,2176,70,735,'stone_brick_stairs[facing=west]')
    for x in (2122,2174):
        b.set(x,70,736,'stone_brick_stairs[facing=north]')
    # 南北居中的廊口和斋口之间仍留落地的一步。前批台口由 _guiyue 接续。
    b.fill(2146,70,766,2150,70,766,'air')
    # 样1702，斋前至鸽棚为开地。保留旧站及西侧绕行，东侧缓坡两端各收半级。
    b.set(2152,69,807,'coarse_dirt')
    b.fill(2152,69,808,2152,69,809,'grass_block')
    for z,up in ((806,'south'),(810,'north')):
        b.set(2152,69,z,'andesite_stairs[facing='+up+']')
    # 西廊双面踏口外接低岸。顺原坡消去横埂，石和土相间，不砌齐岸或添水门。
    b.land(2107,749,2110,751,66)
    b.land(2111,749,2113,751,67)
    for z in (749,750,751):
        b.set(2113,67,z,'andesite' if z==750 else 'coarse_dirt')
        b.set(2110,67,z,'andesite_stairs[facing=east]')
    # 样1702及烫样。后卷的两山端抵横廊转柱，内侧是檐下，不留两条横穿草弄。
    for x,edge,step,face in ((2131,2143,2145,'west'),(2165,2153,2151,'east')):
        b.fill(x,69,771,edge,69,773,SILL)
        b.set(2144 if x<2148 else 2152,69,771,SILL)
        b.set(step,69,771,'stone_brick_stairs[facing='+face+']')
        b.fill(x,69,771,x,70,773,'stone_bricks')
        b.fill(x,71,771,x,73,773,'white_terracotta')
        b.fill(x,74,772,x,74,773,'dark_oak_log[axis=z]')


def _guiyue_banks(b):
    """样1702。曲尺廊内侧两道留岸，西长东短。券身、坡柱和翼石沿旧。"""
    # 西岸从斋廊南山接到曲尺廊转角。旧挑沿下不留空缝，水面不越过柱础。
    # 护岸只沿外沿出石。内用土心，斋端退一格，接下段旧岸。
    for z in range(681,726):
        rim=2076 if z<684 else 2077 if z<700 else 2078
        for x in range(2074,rim+1):
            if z<700:
                b.fill(x,65,z,x,67,z,'stone' if x==rim or z==681 else 'dirt')
            b.set(x,68,z,SILL if x==rim or z in (681,725) else 'andesite')
        if 686<=z<=699:
            b.fill(2073,65,z,2073,67,z,'stone')
    # 西折角沿既有陆线转向翼墙。外皮止于桥翼第一石前，不进券座。
    b.fill(2078,65,700,2078,67,723,'stone')
    b.fill(2079,65,724,2084,67,724,'stone')
    b.fill(2079,68,724,2084,68,724,SILL)
    b.fill(2079,68,725,2084,68,725,'andesite')
    # 保持原西岸水面掩膜，避免干岸铺石使地形向湖中再扩两格。
    b.water(2076,680,2077,699)
    b.water(2078,691,2079,699)
    b.water(2079,700,2079,723)
    b.water(2080,705,2080,723)
    b.water(2081,722,2082,723)
    b.water(2083,722,2083,722)
    # 桥东平廊的北侧，样上留岸直抵大殿西肩。收在翼石以东，通口沿用旧廊北阶。
    for z in range(720,727):
        left=2106 if z==722 else 2107 if z<723 else 2108
        for x in range(left,2121):
            edge=x==left or z==720
            b.fill(x,65,z,x,67,z,'stone' if edge else 'dirt')
            if z<722 or (z==722 and x>2106):
                b.set(x,68,z,SILL if edge else 'andesite')
    # 正堂西北角柱础在2122，原石保留，两旁台明压到实底。
    for x in (2121,2123):
        b.fill(x,65,721,x,67,721,'stone')
    # 东岸墙脚从原券后起，封合廊下原有的假水隙，桥翼和三列桥面不动。
    for x in range(2107,2110):
        b.fill(x,65,726,x,67,729,'stone')
        b.fill(x,65,730,x,67,730,'stone')
        b.set(x,68,730,SILL)
        b.fill(x,68,727,x,68,729,'stone')
    # 正堂西山转角。横向旧阶仍接庭中，南北补收坡，山墙不开门。
    b.fill(2120,70,736,2121,70,736,'stone_brick_stairs[facing=north]')
    b.set(2120,70,734,'polished_andesite_stairs[facing=south]')
    b.fill(2121,70,727,2121,70,729,'polished_andesite_stairs[facing=east]')
    b.set(2120,70,724,'polished_andesite_stairs[facing=north]')
    # 斋后西廊东西穿口。西侧低岸降一级接土路。
    b.land(2114,749,2115,751,67)
    for z in range(749,752):
        b.fill(2114,67,z,2115,67,z,'andesite')
        b.set(2116,68,z,'stone_brick_stairs[facing=east]')
        b.set(2117,68,z,SILL)
        b.fill(2114,69,z,2117,70,z,'air')
        b.fill(2123,68,z,2124,68,z,'andesite')
    # 纵廊抵斋南山，过梁上补一排接瓦。柱外保留滴水，门内不添槛。
    for x in range(2069,2073):
        b.set(x,76,681,'deepslate_tiles' if x==2069 else 'dark_oak_log[axis=z]')
        if x!=2069:b.set(x,77,681,'deepslate_tile_slab' if x!=2071 else 'deepslate_tiles')
    b.set(2069,70,681,STONE)
    # 东值房角柱内侧仍留一格实砌护角，直墙在柱外皮收头。
    b.fill(2199,72,779,2199,73,779,'white_terracotta')


def _crane_east_spur127(b):
    """样1704、样1203。双鹤斋东南山肩横屋与西板桥堍短屋。院名未证。"""
    from timber import _Frame, _roof

    # 屋座触发自动落地时，托回现有山脊。行是从北到南的十格断面，
    # 列从 X2180 到 2300。按 studyF 土面取整，低处顺坡，非史料高程。
    sections=(
        (68,68,68,68,68,68,68,68,68,70,72,73,73),  # 670
        (68,68,68,68,68,68,68,68,69,71,73,74,73),
        (68,68,68,68,68,68,68,69,70,72,74,74,73),
        (68,68,68,68,68,68,68,70,72,74,74,74,72),
        (68,68,68,68,68,68,68,70,72,74,75,74,73),  # 710
        (68,68,68,68,68,68,68,71,72,74,75,73,71),
        (68,68,68,68,69,69,70,72,74,75,75,73,71),
        (68,70,68,70,70,71,72,75,77,77,76,72,70),
        (68,69,68,69,72,75,77,79,80,80,78,72,70),
        (68,69,68,70,73,78,80,81,82,82,79,72,68),
        (68,68,68,71,75,79,81,83,83,83,80,73,68),
        (68,68,68,71,75,79,80,81,82,82,81,74,69),
        (68,68,68,71,72,75,78,79,80,81,81,75,70),
        (68,70,68,68,70,74,76,78,79,81,81,76,72),
        (71,68,68,68,70,74,75,77,79,80,81,80,74),
        (71,69,70,70,71,72,75,77,79,80,80,80,74),
        (71,71,71,71,71,73,75,77,79,80,79,78,75),
        (71,72,72,72,73,73,75,77,79,79,78,76,73),
        (72,73,73,73,73,73,75,77,77,75,75,74,70),
        (72,73,74,74,74,74,76,76,74,72,70,68,68),
        (72,73,73,73,75,76,76,73,69,68,68,68,68),
        (71,71,71,72,75,74,73,69,68,68,68,68,68),
        (68,68,68,71,74,72,68,68,68,68,68,68,68),
        (68,68,68,71,71,70,68,68,68,68,68,68,68))
    heights={}
    for z in range(671,900):
        j,v=divmod(z-670,10)
        for x in range(2170,2301):
            if z<710 and x<2250 or z>878 and x<=2203:continue
            if x<2240 and z<=727 or x<2203 and z<=787 or x<=2184 and z<=800:continue
            if 2188<=x<=2197 and 807<=z<=817 or 2201<=x<=2215 and 801<=z<=814:continue
            i,u=divmod(max(x-2180,0),10)
            def sample(row):
                return (10-u)*row[i]+u*row[min(i+1,12)]
            h=((10-v)*sample(sections[j])+v*sample(sections[j+1]))/100
            # 样1702所见方亭三面靠山，留南口。西侧仍见旧石，不埋亭基。
            if 2182<=x<=2236 and 788<=z<=828:
                radius=(((x-2208)/20)**2+((z-808)/17)**2)**.5
                rim=min(73-12*abs(radius-1),68+max(0,807-z,z-817,2188-x,x-2197),68+(z-787)*1.3,
                        68+max(0,abs(x-2208)-6) if z>814 else 74)
                h=max(h,min(rim,68+max(0,abs(x-2208)+abs(z-812)-7)*.65))
            if x>=2285 and 730<=z<=765:
                h=min(h,68+max(0,2289-x,739-z,z-755)*.8)
            h=min(h,68+.72*min(z-670,900-z,x-2169),68+.95*(2302-x))
            if x<2240:h=min(h,68+.68*(z-727))
            if x<=2202:h=min(h,68+.68*(z-787))
            if x<=2184:h=min(h,68+.65*(z-800))
            if z>=841:h=min(h,68+.52*(2306-x-(z-841)*1.15))
            if z>=873:h=min(h,68+.8*max(x-2203,879-z))
            if h>=68.5:heights[x,z]=round(h)

    # 山径走法是推拟。南坪出，绕旧石到亭前；过横屋再下至桥西。
    trail={}
    def run(x,z,dx,dz,count,y,breaks):
        for k in range(count):
            rise=breaks.get(k,0)
            face=('east' if dx*rise>0 else 'west' if dx*rise<0 else
                  'south' if dz*rise>0 else 'north' if dz*rise<0 else None)
            for d in (-1,0,1):
                trail[x+k*dx+d*dz,z+k*dz-d*dx]=(y+max(rise,0),face,d)
            y+=rise
    run(2160,811,1,0,17,69,{5:1,8:1,12:1})
    run(2176,811,0,1,24,72,{})
    run(2176,834,1,0,119,72,{**{i:1 for i in (46,52,57,62,67,72,77,82)},109:-1,114:-1})
    run(2208,833,0,-1,19,72,{6:-1,11:-1,15:-1,18:1})
    run(2278,833,0,-1,4,80,{})
    run(2294,834,0,-1,63,78,{i:-1 for i in (6,11,17,22,27,33,39,46,52)})
    run(2294,772,1,0,6,69,{})
    run(2299,772,0,-1,26,69,{})
    run(2299,747,-1,0,2,69,{})
    for (x,z),(h,face,d) in trail.items():
        if d:continue
        for i in range(-6,7):
            for j in range(-6,7):
                X,Z=x+i,z+j
                if X<=2163 and Z>=815 or X<2159 or X>2300 or Z<815 and X<2220:continue
                m=max(abs(i),abs(j))
                if m>5:continue
                old=heights.get((X,Z),68)
                heights[X,Z]=max(h-1-m,min(h-1+m,old))
    for (x,z),(h,face,d) in trail.items():
        heights[x,z]=68 if h<=70 else h-1-int(bool(face))
        material='stone_brick_stairs[facing='+face+']' if face else (
            'andesite' if d and (x+z)%4==0 else 'gravel' if d else 'packed_mud')
        b.set(x,h-1,z,material)
    for z in range(817,830):
        for x in range(2267,2290):
            heights[x,z]=79 if z>818 else 80
    for z in range(739,756):
        for x in range(2289,2298):heights[x,z]=68
    # 东麓顺既有地舌逐层还坡，避免屋座落地后在山径和河之间切出沟。
    for z in range(791,850):
        for x in range(2296,2314):
            shoulder=min(2303-x+(z-791)*.46,1+(z-791)*.47,(850-z)*.64,2314-x,
                         2314-x-max(0,z-826)*.77,8-.45*(x-2296),heights[2294,z]-68+.4 if (2294,z) in heights else 6)
            if shoulder>.55:
                heights[x,z]=max(heights.get((x,z),68),68+round(shoulder))
    # 顺山径留出起伏，消除新台基与原坡相邻处过陡的土坎。
    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
        for x,z in sorted(heights,key=lambda p:p[0]*dx+p[1]*dz):
            if (x,z) in trail or 2267<=x<=2289 and 817<=z<=829:continue
            heights[x,z]=min(heights[x,z],heights.get((x-dx,z-dz),68)+1)
    for z in range(671,900):
        last=None
        for x in range(2156,2315):
            h=heights.get((x,z))
            if h!=last:
                if last is not None:b.land(start,z,x-1,z,last)
                start,last=x,h

    def row(x,z,axis,cols,depth,f,eave,shore=False):
        # 以各自向坡下，落到现有干岸。开门、背窗与花格只表示使用做法。
        a=cols[-1]
        t=_Frame(b,x,z,axis)
        t.f(-a,f-2,-depth,a,f-1,depth,STONE)
        t.f(1-a,f-1,1-depth,a-1,f-1,depth-1,'spruce_planks')
        for u in (-a,a):
            t.f(u,f,-depth,u,eave-2,depth,'white_terracotta')
            t.f(u,f,-depth,u,f,depth,STONE)
            t.f(u,eave-1,-depth,u,eave-1,depth,t.beam('stripped_spruce_log',1))
        for v in (-depth,depth):
            t.f(-a,f,v,a,eave-2,v,'white_terracotta')
            t.f(-a,f,v,a,f,v,STONE)
            t.f(-a,eave-2,v,a,eave-2,v,t.beam('stripped_spruce_log'))
            t.f(-a,eave-1,v,a,eave-1,v,t.beam('stripped_dark_oak_log'))
            for u,r in zip(cols,cols[1:]):
                middle=(u+r)//2
                if v>0 and u<0<=r:
                    t.f(middle-1,f,v,middle+1,eave-3,v,'air')
                    t.f(middle-1,f-1,v+1,middle+1,f-1,v+1,t.stairs('stone_brick',2))
                elif v>0 and shore:
                    # 朝河次间开敞，仅留两段短槛，背坡仍有格窗。
                    t.f(u+1,f,v,r-1,eave-3,v,'air')
                    t.f(u+1,f,v,r-1,f,v,'spruce_fence')
                else:
                    span=2 if r-u>=6 else 1
                    t.f(middle-span,f+1,v,middle+span,eave-3,v,'spruce_fence')
                    t.f(middle-span,f,v,middle+span,f,v,'stripped_spruce_log')
                    if v<0 and not shore:
                        t.f(middle-1,f+1,v,middle+1,eave-4,v,'air')
            for u in cols:
                t.s(u,f,v,SILL)
                t.f(u,f+1,v,u,eave-2,v,'stripped_dark_oak_log')
        for u in cols:
            t.f(u,eave-1,1-depth,u,eave-1,depth-1,t.beam('stripped_spruce_log',1))
        _roof(t,eave,2*a+1,2*depth+1,1,'juan' if shore else 'gable','gray','service',cols)
        t.s(0,eave-2,0,'lantern[hanging=true]')
        if 0 not in cols:
            # 灯下方留净空，将挂灯木向左右伸至相邻两榀，三者同高相接。
            l=max(u for u in cols if u<0)
            r=min(u for u in cols if u>0)
            t.f(l+1,eave-1,0,r-1,eave-1,0,t.beam('stripped_spruce_log'))


    row(2278,823,'s',(-10,-4,4,10),5,81,88)
    row(2293,747,'e',(-7,-2,2,7),3,70,76,True)
    for d in (-1,0,1):
        b.set(2278+d,79,829,STONE)
    # 取被屋座重算排除的原林位，山肩留开面，亭前与桥堍不栽。
    for x,z in ((2273,719),(2265,723),(2283,725),(2288,731),(2251,734),(2276,735),
                (2254,745),(2281,745),(2262,749),(2253,753),(2221,754),(2242,755),
                (2278,755),(2227,756),(2259,763),(2249,768),(2227,771),(2281,776),
                (2239,779),(2261,780),(2274,786),(2233,791),(2270,798),(2245,802),
                (2261,802),(2243,811),(2234,812),(2253,818),(2243,824),(2238,840),
                (2262,840),(2230,842),(2215,843),(2287,844),(2273,847),(2277,852),
                (2221,858),(2263,858),(2237,862),(2249,870),(2212,781),(2219,792),
                (2194,797),(2179,823),(2198,823),(2223,823),(2199,840),(2183,851),
                (2281,713),(2262,716),(2223,733),(2211,754),(2176,842),
                (2276,863),(2177,870),(2207,878),(2187,879)):
        if heights.get((x,z),68)>68:
            _tree(b,64+x/4,288+z/4,'pine',heights[x,z]+1)
    # 岸上旧径位于台脚以下，保持干岸自身的斜坡，不在旧路格铺土。
    # 二至三格外托起靠山的肩部，防止重算把近水一路压低至六十六。
    shore=(608,615,618,656,665,671,675,681,687,691,693,697,700,
           703,706,709,713,717,721,725,730,734,740,746,753,757,761,766)
    for i,(z,Z) in enumerate(zip(shore,shore[1:])):
        x=2325+i if i<=2 else 2329-i
        x-=2
        b.land(x,z+2*int(i<=2),x,Z-1,68)
    # 西板桥既有低踏口，岸上仅补末级。桥板、桩和原折线不动。
    b.set(2303,68,772,'stone_brick_stairs[facing=west]')


def _kuoran_store_slope133(b):
    """样1203、三园河道全图。山坳三排房沿用福海既有连院，山脚绕西出南。"""
    # 院台原顶 Y73。只在院外接回贴山的西、南两面，露上部台明。
    # X2095 以东及 Z1025 以北的房墙、院地、门口和东院阶不在此处复画。
    soil={}
    def toe(x,z,h):
        if h>68:
            soil[x,z]=max(h,soil.get((x,z),68))
    # 增加台脚会让系统按建筑退坡。以旧版两岭每三格的断面托回原山。
    # 每项为相对 Y68 的高度。两组分别由西河内侧和南面曲岸以上开始。
    def backslope(x0,z0,step,rows):
        for j in range(len(rows)-1):
            for i in range(len(rows[j])-1):
                for v in range(step):
                    for u in range(step):
                        x,z=x0+i*step+u,z0+j*step+v
                        if x0==2051:
                            if z>=985 and x>=2095:continue
                            if z<954 or x<2054 or (989<=z<=996 and x<2058):continue
                        elif x>=2149 or (x>=2142 and z<=1044) or (x>=2135 and z==1026):
                            continue
                        def cross(row):return (step-u)*int(row[i])+u*int(row[i+1])
                        rise=((step-v)*cross(rows[j])+v*cross(rows[j+1]))/step**2
                        toe(x,z,68+round(rise))
    backslope(2051,951,3,(
        '0000000000000000000','0000011111110000000','0122232222222110000',
        '0134444444443210000','0134455555543221000','0134566666543321000',
        '0134577776544321000','0124568776554321100','0124567876554321100',
        '0124567876654331110','0024467877643211100','0024467877543200000',
        '0013456877543200000','0013456777543200000','0002345677543100000',
        '0001344667543100000','0000134566542100000','0000123456542100000',
        '0000002345542100000','0000000234542100000','0000000023442100000',
        '0000000001342100000','0000000000122100000','0000000000012100000',
        '0000000000001100000','0000000000000000000'))
    backslope(2094,1026,3,(
        '00000000000000000000','11111111111111000000','01122222222222200000',
        '00012233333333200000','00001123445543200000','00000112234543210000',
        '00000011234443210000','00000000122334321100','00000000011223432200',
        '00000000000112233200','00000000000001123210','00000000000000112210',
        '00000000000000011110','00000000000000000000'))
    for z in range(982,1026):
        h=min(72,68+z-985)
        # 两处小肩随山势斜出，墙下仍低一格。
        flare=max(0,3-abs(z-997)*.48,2-abs(z-1013)*.35)
        for i in range(8):
            toe(2094-i,z,h-round(.81*max(0,i-flare)))
    for x in range(2090,2142):
        edge=1026 if x<2135 else 1027
        for i in range(5):
            toe(x,edge+i,72-round(.81*i)-max(0,2095-x,x-2135))
    # 西南山坳坡内留一条低径，东归旧门前低地，西南接到岸上旧路。
    # 脚面均由实地落差取整或半级，图不提供踏步数。无新门、无新桥。
    path={}
    def ramp(x,z,f,across):
        for i in (-1,0,1):
            a,d=(x,z+i) if across else (x+i,z)
            path[a,d]=f
    for x in range(2100,2141):
        f=70+sum(1 if x>v else .5 if x==v else 0 for v in (2105,2111))
        f-=sum(1 if x>v else .5 if x==v else 0 for v in (2130,2136))
        ramp(x,1030,f,True)
    for x,end in ((2101,1037),(2139,1035)):
        for z in range(1031,1042):
            ramp(x,z,70 if z<end-1 else 69.5 if z==end-1 else 69,False)
    for (x,z),f in path.items():
        for i in range(-3,4):
            for j in range(-3,4):
                a,c=x+i,z+j
                if c<1027 or a>2141 or (a,c) in path:continue
                toe(a,c,int(f)-1-round(hypot(i,j)*.8))
    for (x,z),f in path.items():
        h=int(f)-1
        if h>=69:soil[x,z]=h
        else:soil.pop((x,z),None)
        if f%1:
            b.set(x,h+1,z,'andesite_slab')
        elif h>=70:
            b.set(x,h,z,'gravel' if (x+z)%5==0 else 'coarse_dirt')
    def profile(a,c):
        if (a>=2095 and 986<=c<=1025) or (a>=2135 and c==1026):return 73
        return soil.get((a,c),68)
    for _ in range(4):
        for (x,z),h in soil.items():
            if h<=69 or (x,z) in path:continue
            soil[x,z]=min(h,1+min(profile(x-i,z-j) for i,j in ((0,-1),(0,1),(-1,0),(1,0))))
    # 同一高程的连续土带合并写出，不跨过空格、墙角和原有台地。
    run={}
    for (x,z),h in soil.items():
        run.setdefault((z,h),[]).append(x)
        if h>=70 and ((x==2094 and 989<=z<=1025) or (z==1026 and 2095<=x<=2134)):
            b.set(x,h,z,'grass_block' if (x+z)%7 else 'coarse_dirt')
        if 2089<=x<=2135 and 991<=z<=1032 and (x,z) not in path:
            patches=min(hypot(x-a,z-c) for a,c in ((2092,998),(2091,1012),(2094,1024),
                                                   (2103,1027),(2123,1027),(2132,1028)))
            if patches<=2.5 and (x*3-z)%5:
                if h>=70:b.set(x,h,z,'moss_block')
                if (x+z*2)%3==0:b.set(x,h+1,z,'fern')
    for (z,h),xs in sorted(run.items()):
        xs.sort()
        start=end=xs[0]
        for x in xs[1:]:
            if x>end+1:
                b.land(start,z,end,z,h)
                start=x
            end=x
        b.land(start,z,end,z,h)
    # 山肩外沿还原旧水际的两级土岸。西南段由 Z1026 起逐行列最西干地及两级宽度。
    # 防止退坡自动抬岸或改动南侧原路基。不向水区加地，也不在低岸加石墙。
    for z,(x,a,c) in enumerate((
        (2081,4,3),(2082,4,3),(2083,4,3),(2083,4,4),(2084,4,5),(2084,5,4),
        (2085,4,5),(2086,4,5),(2086,4,5),(2087,4,5),(2087,4,5),(2088,4,4),
        (2088,4,5),(2089,3,5),(2089,4,4),(2089,4,4),(2090,3,5),(2090,3,5),
        (2090,4,4),(2090,4,4),(2091,3,5),(2091,4,4)),1026):
        b.land(x,z,x+a-1,z,66)
        b.land(x+a,z,x+a+c-1,z,67)
        if 1036<=z<=1045:b.land(x+a+c,z,x+a+c+min(2,z-1036),z,68)
    # 端部以岸内浅坎过渡，不收窄水面。
    b.land(2081,1025,2084,1025,67)
    b.land(2091,1048,2095,1048,67)
    # 两道山肩保留旧林的干位，树冠用本区缩式，近屋留隙。
    for x,z in ((2061,989),(2065,978),(2066,997),(2073,962),(2075,1002),
                (2083,1016),(2087,961),(2108,1034)):
        kind='oak' if x==2073 else 'pine'
        _tree(b,x/4+64,z/4+288,kind,soil[x,z]+1)


def _double_crane(b):
    # 廓然大公。样1702、1203：七间主殿北出抱厦，南接双鹤斋。
    _land(b,594,471,610,488)
    # 样1702西廊坐落在土岸，池水从规月桥下出。东南两小屋背后亦为实岸。
    _land(b,577,463,583.5,477.75)
    _land(b,618.25,462,623,465)
    _water(b,584,447,618,464)
    _water(b,586.25,464,589.75,478)
    for u,v,rx,rz in ((581,463,2,26),(581,456,5,11),(622,461,9,6),
                      (616,465,9,6),(626,447,7,11),(601,470,27,7),
                      (601,467,13,7),(623,457,2,16),(614,467,5,6)):
        _pier(b,u,v,rx,rz)
    _walk(b,(601,488),(601,467),width=7)
    _walk(b,(590.5,469),(618,469))
    # 样1702临河画东北口直达岸边再北折，旧水上曲肘及两根落水桩随之撤去。
    _shuanghe_wings(b)
    _kuoran_main(b)
    _shuanghe_house(b)
    _shuanghe_duty(b)
    # 北面月台循原岸下水，地下通口保持原样。
    x,z=P(601,470)
    for j in range(3):
        b.fill(x-3,61,z-21-j,x+3,67-j,z-21-j,STONE)
        b.fill(x-3,68-j,z-21-j,x+3,68-j,z-21-j,'stone_brick_stairs[facing=south]')
        # 土岸掩到中级，保护踏面以上至岸顶的两层净空。
        if j:b.fill(x-3,69-j,z-21-j,x+3,68,z-21-j,'cave_air')
    _dovecote(b)
    _zhancun(b)
    _east_hill(b)
    _kuoran_east(b)
    _qiyin_shore140(b)
    _kuoran_wrap(b,False)
    _miaoyuan(b)
    _yingshan(b)
    _kuoran_wrap(b,True)
    _pier(b,584.5,449,4,6)
    _jingjia_edge(b)
    _kuoran_bank(b)
    _kuoran_lintel(b,2070,75,672,'湛存齋','e')
    _kuoran_lintel(b,2232,74,697,'綺吟堂')
    _guiyue(b)
    _guiyue_banks(b)
    _kuoran_ridge(b)
    _kuoran_foothill(b)
    _kuoran_summit(b,False)
    _kuoran_summit(b,True)
    _kuoran_saddle(b)
    _ting(b,616,490,9)
    _rock(b,612,491,11,4)
    _tree(b,589,444,'willow')
    _tree(b,611,445,'willow')
    _tree(b,605,476,'flower')
    _crane_east_spur127(b)
    _kuoran_store_slope133(b)
    _mark(b,'廓然大公',601,476)


def _sky_stair(t,a,side,r):
    """两楼外梢间各收一架折梯。左右相反，均由北股往外上，转身从南股回。"""
    # 梯线无晚期内檐样可定。上下相差八格，各四级，中间平台宽两格。
    first='east' if side>0 else 'west'
    second='west' if side>0 else 'east'
    lo,hi=a-7,a-2
    t.f(side*lo,74,-2,side*hi,80,2,'air')
    for i in range(4):
        for u,v,y,face in ((lo+i,-2,70+i,first),(lo+3-i,1,74+i,second)):
            x=side*u
            # 两股各由中隔、踏步底横木和两端梁承托，回身高股下留空。
            if y>70:t.f(x,y-1,v,x,y-1,v+1,t.beam('stripped_spruce_log',1))
            if v<0 and y>71:t.f(x,70,v,x,y-2,v+1,'spruce_planks')
            t.f(x,y,v,x,y,v+1,'dark_oak_stairs[facing=%s]'%face)
        # 两股之间以短隔板承接扶手，逐级收头，平台中间留空。
        x=side*(lo+i)
        t.f(x,70,0,x,77-i,0,'stripped_spruce_log')
        t.s(x,78-i,0,'spruce_fence')
    t.f(side*(hi-1),73,-2,side*hi,73,2,'spruce_planks')
    t.f(side*hi,72,-2,side*hi,72,2,t.beam('dark_oak_log',1))
    for v in (-2,2):
        t.f(side*hi,70,v,side*hi,71,v,'stripped_spruce_log')
    # 梯井三面围合，第四面回折至高股出口。外山一侧留结构边梁。
    # 西楼较浅，梯井两侧借原有槛墙防护，不再以木栏割断窗下槛。
    for v in (-3,3):
        t.f(side*(lo-1),77,v,side*(hi+1),77,v,'dark_oak_log[axis=x]')
        if r>3:t.f(side*(lo-1),78,v,side*(hi+1),78,v,'spruce_fence')
    t.f(side*(hi+1),77,-3,side*(hi+1),77,3,'dark_oak_log[axis=z]')
    t.f(side*(hi+1),78,-2,side*(hi+1),78,2,'spruce_fence')
    t.f(side*(lo-1),78,-2,side*(lo-1),78,0,'spruce_fence')
    if r>3:
        for v in (-3,3):
            t.f(side*(hi+1),70,v,side*(hi+1),76,v,'stripped_dark_oak_log')


def _sky_glazing(t,cols,f,s,v,p):
    """绢本二十九的分格。正面两旁低槛，明间以开扇示上下两段。"""
    head=t.beam('stripped_mangrove_log')
    # 画中两座正屋次间、梢间各有一道窗心竖梃与一道横披。后檐无同等证据，沿旧分法。
    if s>0:
        for a,c in zip(cols,cols[1:]):
            for i in range(a+1,c):
                if a<0<c:
                    if abs(i)<=1:
                        t.s(i,f+5,v,head)
                        continue
                    t.f(i,f,v,i,f+1,v,'mangrove_planks')
                    if abs(i)==2:
                        t.f(i,f,v,i,f+4,v,'stripped_mangrove_log')
                        continue
                else:
                    t.s(i,f,v,'smooth_stone')
                    t.s(i,f+1,v,head)
                if i==(a+c)//2:
                    t.f(i,f+2,v,i,f+4,v,'stripped_spruce_log')
                else:
                    for h in (2,4):t.s(i,f+h,v,'white_stained_glass_pane')
                    t.s(i,f+3,v,t.beam('stripped_spruce_log'))
                t.s(i,f+5,v,head)
        # 石青外枋和画上间隔浅色的短枋。暗匾另在柱列间原背板上。
        for i in range(-cols[-1]+1,cols[-1]):
            if i in cols:continue
            t.s(i,f+6,p,'blue_terracotta' if i%3 else 'warped_planks')


def _sky_frame(t,cols,f,e,side,upper,d,r):
    """绢本二十九的石青檐枋、红柱与槛窗。以原画五间门面为两座正屋的参照。"""
    a=cols[-1]
    wall=a-4 if side else a
    rear=not side and f==71
    n=1 if rear else 0
    wood='stripped_mangrove_log'
    for s in (-1,1):
        u=wall*s
        # 山墙砌至内柱间，柱位留给前后檐，两楼只在下层朝正堂一侧开门。
        t.f(u,f,n-r+1,u,f+1,n+r-1,STONE)
        t.f(u,f+2,n-r+1,u,e-2,n+r-1,'white_terracotta')
        if not upper and (not side or side!=s):
            t.f(u,f,-1,u,f+3,1,'air')
            for v in (-2,2):t.f(u,f,v,u,f+3,v,wood)
            t.f(u,f+4,-2,u,f+4,2,t.beam('stripped_spruce_log',1))
        elif upper:
            t.f(u,f+1,-1,u,e-3,1,'white_stained_glass_pane')
            t.f(u,f+1,0,u,e-3,0,'stripped_spruce_log')
        # 外列与落地隔扇分开。两面都通明间，在楼上能穿过槛墙走到栏边。
        v=r*s+n
        p=d*s+n
        for left,right in zip(cols,cols[1:]):
            # 楼身两端各退入一段。外侧檐柱与内侧山墙之间留作回廊。
            if right>wall or left<-wall:continue
            for x in range(left+1,right):
                if left<0<right:
                    if abs(x)>1:
                        t.f(x,f,v,x,f+1,v,'mangrove_planks')
                        t.f(x,f+2,v,x,e-3,v,'spruce_fence')
                    else:
                        t.s(x,e-3,v,'spruce_fence')
                    continue
                t.s(x,f,v,STONE)
                # 楼上后檐收低窗槛，以便视线能越过院墙。
                low=upper and s<0
                if not low:
                    t.s(x,f+1,v,t.beam('stripped_mangrove_log'))
                mid=(left+right)//2
                t.f(x,f+(1 if low else 2),v,x,e-4,v,
                    'stripped_spruce_log' if x==mid else 'white_stained_glass_pane')
                t.s(x,e-3,v,'stripped_spruce_log' if x==mid else 'oak_fence')
        for x in cols:
            for line in ((p,v) if abs(x)<=wall else (p,)):
                t.f(x,f,line,x,e-3,line,wood)
                t.s(x,f,line,'polished_diorite')
            for j,face in ((-1,'east'),(1,'west')):
                if -a<=x+j<=a:t.s(x+j,e-3,p,'dark_prismarine_stairs[half=top,facing=%s]'%face)
        t.f(-a,e-2,p,a,e-2,p,'warped_planks')
        t.f(-a,e-2,v,a,e-2,v,t.beam('stripped_spruce_log'))
        for x in cols:t.s(x,e-2,p,'blue_terracotta')
        if not side:_sky_glazing(t,cols,f,s,v,p)
        for line in (p,v,2*s+n):
            t.f(-a,e-1,line,a,e-1,line,t.beam('stripped_dark_oak_log'))
    for x in cols:
        t.f(x,e-1,n-d,x,e-1,n+d,t.beam('dark_oak_log',1))
        t.f(x,e-2,n-d+1,x,e-2,n+d-1,t.beam('stripped_spruce_log',1))


def _sky_ends(t,cols,d,lip):
    """山面檐柱接上下两道额枋。上层两端回廊不通向别楼。"""
    a=cols[-1]
    for s in (-1,1):
        u=s*a
        for f in (70,78):
            for z in (-2,2):
                t.s(u,f,z,'polished_diorite')
                t.f(u,f+1,z,u,f+4,z,'stripped_mangrove_log')
                t.f(u-s,f+5,z,u-3*s,f+5,z,t.beam('stripped_spruce_log'))
                for k in (-1,1):
                    face='north' if k>0 else 'south'
                    t.s(u,f+4,z+k,'dark_prismarine_stairs[half=top,facing='+face+']')
            t.f(u,f+5,-d+1,u,f+5,d-1,t.beam('stripped_warped_stem',1))
            for z in (-2,2):t.s(u,f+5,z,'blue_terracotta')
        # 后楼前后两道平座的挑头。栏在柱外，避开中间门轴。
        for i in cols:
            t.f(i,76,s*(d+1),i,76,s*lip,t.beam('dark_oak_log',1))
            t.s(i,78,s*lip,'stripped_mangrove_log')
            t.s(i,79,s*lip,'dark_oak_slab')
        for j in (-2,2):
            t.s(s*(a+1),76,j,t.beam('dark_oak_log'))
    # 山端下檐砌沿接院地。外侧只作收边，朝堂一面保留接廊口。
    for j in range(-d,d+1):
        for u in (-a-1,a+1):
            if abs(j)>2:t.s(u,69,j,'polished_andesite')


def _sky_house(b,x,z,cols,side=0):
    """正屋前后五间。后两侧楼沿样1203房列长短分开推演，不将每根墨线硬解为柱。"""
    from timber import _Frame,_roof
    t=_Frame(b,x,z,'s')
    a=cols[-1]
    f=71 if not side and z==232 else 70
    # 样1203北排东段纵深显大于西段。内外两圈分开退让，旧梯井仍在梢间。
    d,r=(8,6) if side>0 else (5,3) if side else (9,6) if f==71 else (7,4)
    # 西楼保留原台边与平座的南北落脚带，檐柱内收。东楼两层一并加深。
    lip=7 if side<0 else d+1
    # 样1203后堂进深大于前殿。北墙、阶脚和山门不动，把新增进深落在中院这一面。
    # 以山门为原点，后堂檐柱线向南偏一格。北阶即接后檐，南阶在檐柱以外一格。
    rear=f==71
    n=1 if rear else 0
    north=8 if rear else lip
    south=11 if rear else lip
    if rear:t.f(-a-1,69,-north,a+1,69,south,STONE)
    t.f(-a-1,f-1,-north,a+1,f-1,south,'smooth_stone')
    t.f(-a,f-1,n-r,a,f-1,n+r,'spruce_planks')
    for s in (-1,1):
        ori='south' if s<0 else 'north'
        for j in range(f-69):
            step=(north if s<0 else south)+j+1
            if f-1-j>69:t.f(-3,69,step*s,3,69,step*s,STONE)
            t.f(-3,f-1-j,step*s,3,f-1-j,step*s,'stone_brick_stairs[facing=%s]'%ori)
    if side:
        _sky_frame(t,cols,70,77,side,False,d,r)
        t.f(-a-1,77,-lip,a+1,77,lip,'spruce_planks')
        # 西平座挑两格，东挑一格，山面另落一对边柱，避开中间三格过门。
        for s in (-1,1):
            t.f(-a-1,77,s*lip,a+1,77,s*lip,t.beam('stripped_spruce_log'))
            t.f(-a-1,78,s*lip,a+1,78,s*lip,'mangrove_fence')
            t.f(s*(a+1),78,1-lip,s*(a+1),78,lip-1,'mangrove_fence')
            t.f(-a-1,76,s*lip,a+1,76,s*lip,'deepslate_tiles')
            t.f(-a-1,76,s*(lip+1),a+1,76,s*(lip+1),
                'deepslate_tile_stairs[half=top,facing=%s]'%('north' if s>0 else 'south'))
            t.f(s*(a+1),76,1-lip,s*(a+1),76,lip-1,'deepslate_tiles')
            t.f(s*(a+2),76,-lip,s*(a+2),76,lip,
                'deepslate_tile_stairs[half=top,facing=%s]'%('west' if s>0 else 'east'))
        _sky_frame(t,cols,78,85,side,True,d,r)
        _sky_ends(t,cols,d,lip)
        _sky_stair(t,a-4,side,r)
        # 梯口照明置于向梯一侧的明间横梁下。两层各一盏，仅供夜走。
        for y in (74,82):t.s(side*cols[len(cols)//2],y,0,'lantern[hanging=true]')
        _roof(t,85,2*a+1,2*d+1,2,'juan','gray','garden',cols)
    else:
        _sky_frame(t,cols,f,f+8,0,False,d,r)
        _roof(_Frame(b,x,z+n,'s'),f+8,2*a+1,2*d+1,2,'juan','gray','garden',cols)
        # 后堂内槛前另落通长枋，保持匾背实心，题额仍用原悬位。
        if rear:t.f(-a,f+6,7,a,f+6,7,t.beam('stripped_dark_oak_log'))
        # 额名依文献，悬处取画中的明间暗色匾形，字体与边饰概括。
        _tablet(b,x,f+6,z+7,'天宇空明' if z==260 else '澄景堂')
        if z==232:
            # 资料570第88页记殿内收贮图帖。只示闭合木匣，不指认具体册件或陈列次序。
            for s in (-1,1):
                for u in (12,16):
                    t.f(s*u,f,-3,s*u,f,-2,'dark_oak_log')
                t.f(12*s,f+1,-3,16*s,f+1,-2,'dark_oak_planks')
                t.f(13*s,f+2,-3,15*s,f+2,-2,'stripped_spruce_log[axis=x]')
                t.f(13*s,f+3,-3,15*s,f+3,-2,'dark_oak_slab')


def _sky_links(b):
    """两纵廊从前殿通澄景堂，接两楼下层。依添建总数推演二十五节，不作逐柱实测。"""
    def straight(x,z,X,Z,bays):
        dx,dz=int(x!=X),int(z!=Z)
        n=abs(x-X)+abs(z-Z)
        posts={round(j*n/bays) for j in range(bays+1)}
        for j in range(n+1):
            u,v=x+j*dx,z+j*dz
            b.fill(u-2*dz,69,v-2*dx,u+2*dz,69,v+2*dx,SILL)
            for s in (-2,2):
                a,c=u+s*dz,v+s*dx
                if j in posts:
                    b.fill(a,70,c,a,73,c,'stripped_spruce_log')
                    b.set(a,70,c,'polished_diorite')
                else:
                    b.set(a,70,c,'mangrove_fence')
                b.set(a,74,c,'warped_planks')
                b.set(a,75,c,'deepslate_tile_slab')
            # 在柱位横穿廊梁，青枋下留窄雀替，净宽三格。两端山门不加地槛。
            if j in posts:
                b.fill(u-dz,74,v-dx,u+dz,74,v+dx,'dark_oak_log[axis='+('z' if dx else 'x')+']')
                for k in (-1,1):
                    face=(('south' if k<0 else 'north')if dx else ('east' if k<0 else 'west'))
                    b.set(u+k*dz,73,v+k*dx,'dark_prismarine_stairs[half=top,facing='+face+']')
            b.fill(u-dz,75,v-dx,u+dz,75,v+dx,'deepslate_tiles')
            b.set(u,76,v,'polished_deepslate_slab')
    for s in (-1,1):
        u=3176+25*s
        # 南北各端与楼、殿的山面相接。纵向七节，南端一节，北端一节并东西分支。
        straight(u,232,u,260,7)
        front=3176+19*s
        straight(min(u,front),260,max(u,front),260,1)
        rear=3176+21*s
        straight(min(u,rear),232,max(u,rear),232,1)
        edge=3125 if s<0 else 3211
        straight(min(edge,u),232,max(edge,u),232,5 if s<0 else 2)
        # 廊下转角三格净宽，屋角各留实柱。正堂山门外一步上台明。
        # 南端折角由两条单边檐收合，补齐外角的台明及檐口。
        b.fill(u-2,69,258,u+2,69,262,SILL)
        b.fill(u-2,74,262,u+2,74,262,'warped_planks')
        b.fill(u-2,75,262,u+2,75,262,'deepslate_tile_slab')
        b.fill(u-1,75,261,u+1,75,261,'deepslate_tiles')
        b.fill(u+2*s,74,260,u+2*s,74,261,'warped_planks')
        b.fill(u+2*s,75,260,u+2*s,75,261,'deepslate_tile_slab')
        for v in (232,260):
            b.fill(u-2,70,v-1,u+2,73,v+1,'air')
            b.fill(u-1,70,v-2,u+1,73,v+2,'air')
            for i in (-2,2):
                for j in (-2,2):
                    b.set(u+i,70,v+j,'polished_diorite')
                    b.fill(u+i,71,v+j,u+i,73,v+j,'stripped_spruce_log')
        # 后堂两肩皆三向相接，北无第四支，补短栏。接楼仍在下层。
        b.fill(u-1,70,230,u+1,70,230,'mangrove_fence')
        k=3176+23*s
        b.fill(k,70,231,k,70,233,'stone_brick_stairs[facing=%s]'%('west' if s>0 else 'east'))
        # 两廊相交处收齐三格通道上方的井字枋。阶顶净空不低于三格。
        for v in (232,260):
            for j in (-2,2):
                b.fill(u-1,74,v+j,u+1,74,v+j,'dark_oak_log[axis=x]')
                b.fill(u+j,74,v-1,u+j,74,v+1,'dark_oak_log[axis=z]')
        # 灯避开穿行中轴视高。挂在中段阶北侧的横梁下。
        b.set(u,73,244,'lantern[hanging=true]')
        # 纵廊中央一节下阶，通中院及侧院。
        b.fill(u-2,70,245,u+2,73,247,'air')
        for q in (-1,1):
            k=u+3*q
            b.fill(k,69,245,k,69,247,'stone_brick_stairs[facing=%s]'%('west' if q>0 else 'east'))
            # 从两边下庭各三步平石，接纵廊七节中央的阶。两侧不堵平路。
            b.fill(k+q,68,245,k+3*q,68,247,SILL)
            for j in (-2,2):
                b.set(k,69,246+j,'polished_andesite')
                b.fill(k+q,68,246+j,k+3*q,68,246+j,'smooth_stone')


def _court_bend(b,points,palace=False):
    """院内贴墙折廊。先合并两段檐线，再立角柱，交接处不留穿路槛。"""
    edge,core,posts,ridge=set(),set(),set(),set()
    for (x,z),(a,c) in zip(points,points[1:]):
        n=abs(a-x)+abs(c-z)
        dx,dz=(a-x)//n,(c-z)//n
        count=max(1,round(n/6))
        at={round(n*i/count) for i in range(count+1)}
        for i in range(n+1):
            u,v=x+dx*i,z+dz*i
            ridge.add((u,v))
            for j in range(-2,3):
                p=(u+j*dz,v+j*dx)
                if abs(j)==2:
                    edge.add(p)
                    if i in at:posts.add(p)
                else:core.add(p)
    for u,v in points[1:-1]:
        for i in range(-2,3):
            for j in range(-2,3):
                if max(abs(i),abs(j))<2:core.add((u+i,v+j))
                else:edge.add((u+i,v+j))
                if abs(i)==abs(j)==2:posts.add((u+i,v+j))
    for u,v in sorted(edge|core):
        b.set(u,69,v,'smooth_quartz' if palace else 'polished_andesite')
        b.fill(u,70,v,u,73,v,'air')
        if (u,v) in core:
            b.set(u,74,v,'stripped_dark_oak_log[axis=x]')
            b.set(u,75,v,'cut_sandstone' if palace else 'deepslate_tiles')
            if (u,v) in ridge:b.set(u,76,v,'prismarine_brick_slab' if palace else 'polished_deepslate_slab')
        else:
            b.set(u,74,v,'cyan_terracotta' if palace else 'warped_planks')
            b.set(u,75,v,'dark_prismarine_slab' if palace else 'deepslate_tile_slab')
            if (u,v) in posts:
                b.set(u,70,v,'smooth_quartz' if palace else 'polished_diorite')
                b.fill(u,71,v,u,73,v,RED)
                b.set(u,74,v,'chiseled_sandstone' if palace else 'dark_prismarine')
            elif not palace:b.set(u,70,v,'mangrove_fence')
    # 两带梁底只在转角各落一灯。照明位置推定。
    for u,v in points[1:-1]:
        b.set(u,74,v,'chiseled_sandstone')
        b.set(u,73,v,'lantern[hanging=true]')


def _yuancui_shore(b):
    """绢本二十九、样1203、样1196。两翼廊南折接三间水屋，亭前不横贯一条高廊。"""
    for s in (-1,1):
        x=3176+s*60
        # 图90两水屋后檐接廊在近院心的尽间。保留屋身和旧岸，廊轴收进七格。
        c=x-s*7
        a=3176+s*25
        # 廊背白墙，前向水面开敞。两转角从前殿山边出，折向两水屋后门。
        _court_bend(b,[(a,260),(a,264),(c,264),(c,278)])
        # 前殿通向原纵廊的三格侧口与新折段相交。
        b.fill(a-2*s,70,259,a-2*s,73,261,'air')
        # 绢本两肩画绿柱夹红栏。廊门在近殿一节，远端绕往水屋。
        # 横廊北面与南面在同一柱间断开，保留过门后看侧庭的视线。
        gate=30
        posts=(25,28,32,37,42,47,51)
        for j in range(25,52):
            u=3176+s*j
            for v in (262,266):
                if abs(j-gate)<=1 or v==262 and j<=26:continue
                if j in posts:
                    b.set(u,70,v,'polished_diorite')
                    b.fill(u,71,v,u,73,v,'stripped_warped_stem')
                    b.set(u,74,v,'dark_prismarine')
                elif v==262:
                    b.set(u,70,v,STONE)
                    b.fill(u,71,v,u,73,v,'white_terracotta')
                else:
                    b.set(u,70,v,'mangrove_fence')
                    b.fill(u,71,v,u,73,v,'air')
            if j in posts:
                b.fill(u,74,263,u,74,265,'dark_oak_log[axis=z]')
        # 丁字内角留三格。外墙沿北边返到尽间，接原白墙。
        for u,v in ([(c+i*s,262) for i in (-1,0,1,2)]+[(c+2*s,v) for v in range(263,267)]):
            post=u==c+2*s and v in (262,266)
            b.set(u,70,v,'polished_diorite' if post else STONE)
            b.fill(u,71,v,u,73,v,'stripped_warped_stem' if post else 'white_terracotta')
            b.set(u,74,v,'dark_prismarine' if post else 'warped_planks')
        for j in range(267,277):
            for a1 in (c-2*s,c+2*s):
                if j in (271,276):
                    b.set(a1,70,j,'polished_diorite')
                    b.fill(a1,71,j,a1,73,j,'stripped_warped_stem')
                    b.set(a1,74,j,'dark_prismarine')
                elif a1==c+2*s:
                    b.fill(a1,70,j,a1,73,j,'white_terracotta')
                    b.set(a1,70,j,STONE)
                else:
                    b.set(a1,70,j,'mangrove_fence')
                    b.fill(a1,71,j,a1,73,j,'air')
        u=3176+s*gate
        for j,face in ((-1,'south'),(1,'north')):
            b.fill(u-1,70,264+j*2,u+1,73,264+j*2,'air')
            b.fill(u-1,69,264+j*3,u+1,69,264+j*3,'stone_brick_stairs[facing='+face+']')
            b.fill(u-1,74,264+j*2,u+1,74,264+j*2,'warped_planks')
            for i in (-1,1):
                face='west' if i<0 else 'east'
                b.set(u+i,73,264+j*2,'dark_prismarine_stairs[facing='+face+',half=top]')
        b.set(u,73,264,'lantern[hanging=true]')
        b.set(u,74,264,'dark_oak_log[axis=z]')
        for j in (28,32):
            b.fill(3176+s*j,69,261,3176+s*j,69,267,'polished_andesite')
        # 外院墙依清样回入临水屋山侧。
        # 样1203南翼墙在东西长边回转。西界836、东界878并不以858对称，
        # 原取等距造成西墙少三格、东墙越出四格。贴合旧侧墙，不加新门。
        rim=P(836 if s<0 else 878,357)[0]
        wall(b,rim,69,276,c+s*2,276,5,'white','gray')
        b.fill(c+s*2,69,275,c+s*2,73,276,'white_terracotta')
        # 三开间卷棚，南开中户。台沿位置沿用旧岸线，屋内不作确定用途的陈设。
        hall(b,x,69,284,21,11,3,1,'juan','gray','palace','s',1,7,2,False)
        for j in (-5,5):
            for i in (-10,-4,4,10):
                b.set(x+i,70,284+j,'smooth_stone')
                b.fill(x+i,71,284+j,x+i,74,284+j,RED)
            b.fill(x-10,75,284+j,x+10,75,284+j,'dark_oak_log[axis=x]')
        # 后檐由边间入室，明间留槛。门宽、北窗及开启幅度为通行推拟。
        b.fill(c-1,69,277,c+1,69,278,SILL)
        b.fill(c-1,70,277,c+1,73,279,'air')
        b.fill(c-2,74,279,c+2,74,279,'warped_planks')
        for i in (-2,2):
            b.fill(c+i,70,279,c+i,73,279,'stripped_mangrove_log')
        for i in range(-3,4):
            b.set(x+i,69,277,'air')
            b.set(x+i,70,279,'smooth_stone')
            b.set(x+i,71,279,'mangrove_planks')
            b.fill(x+i,72,279,x+i,73,279,'white_stained_glass_pane' if i else 'stripped_mangrove_log')
        # 绢本二十九、刻本三册。南面为两窗夹户，退在柱后。门扇向左右收，廊下可横行。
        for side in (-1,1):
            for i in range(5,10):
                u=x+side*i
                b.set(u,70,287,'smooth_stone')
                b.set(u,71,287,'stripped_mangrove_log[axis=x]')
                b.fill(u,72,287,u,73,287,'white_stained_glass_pane' if i!=7 else 'mangrove_fence')
            u=x+3*side
            b.fill(u,70,287,u,73,287,'stripped_mangrove_log')
            b.fill(x+2*side,70,287,x+2*side,71,287,'mangrove_planks')
            b.fill(x+2*side,72,287,x+2*side,73,287,'mangrove_fence')
        # 临湖整沿，画中台下竖笔不定为桩。通用厅的中蹬改作贴岸护脚，原水线不动。
        b.fill(x-10,69,290,x+10,69,290,'smooth_stone')
        for i in (-10,-4,4,10):
            b.set(x+i,69,290,'polished_diorite')
        b.fill(x-3,69,291,x+3,69,291,'air')
        b.fill(x-3,68,291,x+3,68,291,'andesite')
        # 样1203外墙折入两水屋，绢本廊背白、向庭设栏。旧通用廊尾两面都落了栏杆。
        # 只收外侧回墙到后檐边柱，内栏及三格门口不改。
        jamb=c+2*s
        b.set(jamb,70,277,STONE)
        b.fill(jamb,71,277,jamb,73,277,'white_terracotta')
    # 绢本二十九近读。正面朱柱分三跨，中跨独宽，侧面也见间柱。
    # 台面与岸线仍取原尺寸。撤去通用亭两边的栏椅，保持四面开敞。
    _ting(b,858,360,11)
    x,z=P(858,360)
    for s in (-1,1):
        b.fill(x+s*5,70,z-4,x+s*5,70,z+4,'air')
        b.set(x+s*4,70,z,'air')
        # 东、西两向添三格短蹬，与旧北蹬相同。仅入台，不改池水。
        b.fill(x+s*7,69,z-1,x+s*7,69,z+1,'stone_brick_stairs[facing='+('east' if s<0 else 'west')+']')
        for along in (True,False):
            def edge(i,y):
                return (x+i,y,z+5*s) if along else (x+5*s,y,z+i)
            b.fill(*edge(-5,75),*edge(5,75),'warped_planks')
            for j in (-5,-3,3,5):
                b.set(*edge(j,70),'polished_diorite')
                b.fill(*edge(j,71),*edge(j,74),RED)
                b.set(*edge(j,75),GREEN)
                if abs(j)==5:continue
                k=1 if j>0 else -1
                face=('east' if k>0 else 'west') if along else ('south' if k>0 else 'north')
                # 北额原背板宽五，压在内柱之间。此处不另添贴面。
                if not (along and s<0):
                    b.set(*edge(j-k,74),'dark_prismarine_stairs[half=top,facing='+face+']')
            b.fill(*edge(-2,75),*edge(2,75),'blue_terracotta')
    # 绢本亭顶深色圆宝顶。缩为束颈、珠腹、收头。灯从正中移到两侧梁下让出读额线。
    b.set(x,81,z,'polished_deepslate_wall')
    b.set(x,82,z,'polished_deepslate')
    b.set(x,83,z,'polished_deepslate_slab')
    b.set(x,74,z,'air')
    for i in (-3,3):b.set(x+i,74,z,'lantern[hanging=true]')
    # 样1203西偏院一横房。顺原院小间，避免旧纵向屋身与廊重合。
    hall(b,3122,69,249,23,11,3,1,'juan','gray','garden','s',1,7,2,False)
    # 亭西、东侧坡脚接自然低岸，踏在旧草岸上，不向水面加桩。
    for s,j in ((-1,285),(1,286)):
        a=x+14*s
        b.fill(a-1,68,j,a+1,68,j,'stone_brick_stairs[facing=north]')
        # 沿原小蹬保留低一级的石面。新整地会在阶脚复填草皮，明确踏面上方净空。
        b.fill(a-1,67,j+1,a+1,67,289,'polished_andesite')
        b.fill(a-1,68,j+1,a+1,68,289,'cave_air')
        # 样1196与1203均留屋亭间低岸，绢本绘散石。借原阶脚顺下，非另筑临池铺路。
        # 原自动整地在两石面尽端各顶起一排草埂。只定干岸标高，东岸多一格，西岸随浅弯偏西。
        if s<0:
            b.land(a-1,290,a+1,290,67)
            b.land(a-2,291,a+1,291,67)
            b.land(a-3,292,a,292,67)
        else:
            b.land(a-1,290,a+1,293,67)
        for i,stone in ((-1,'tuff'),(0,'andesite'),(1,'mossy_cobblestone')):
            b.set(a+s*i,67,290,stone)
    # 庭前小石只取早画低伏轮廓，石数、品种、位置不逐件对应。
    for u,v in ((-9,270),(8,270)):
        a=x+u
        b.fill(a-1,69,v,a+1,69,v,'andesite')
        b.set(a,70,v,'tuff')
        b.set(a+1,70,v,'cobblestone_slab')
        b.set(a-1,69,v+1,'mossy_cobblestone_slab')


def _sky_east_rows(b):
    """样1203东北三列横房和沟东纵房。588卷首第10、12页，两排背后均不另加门。
    只接北院原有单墙，东面留给园际墙。房名、屋脊、额高和门窗无单独装修图。
    """
    from timber import _Frame, _roof

    def house(x,z,bays,sides):
        t=_Frame(b,x,z,sides)
        posts={3:(-9,-3,3,9),5:(-13,-8,-3,3,8,13),
               8:tuple(range(-24,25,6))}[bays]
        a=posts[-1]
        # 分开三处屋身。北排取中间一户，东侧长屋分为两组向沟开，背面实墙。
        doors=(0,) if sides=='s' else (-15,9)
        t.f(-a-1,68,-4,a+1,68,6,STONE)
        t.f(-a-1,69,-4,a+1,69,5,SILL)
        t.f(-a+1,69,-3,a-1,69,3,'stone_bricks')
        t.f(-a+1,70,-3,a-1,76,4,'air')
        for j in (-a,a):
            t.f(j,70,-4,j,74,4,'white_terracotta')
            t.f(j,70,-4,j,70,4,STONE)
            t.f(j,75,-4,j,75,4,t.beam('dark_oak_log',1))
            t.s(j,74,0,t.beam('stripped_spruce_log',1))
        t.f(-a,70,-4,a,74,-4,'white_terracotta')
        t.f(-a,70,-4,a,70,-4,STONE)
        for v in (-4,4):
            t.f(-a,75,v,a,75,v,t.beam('dark_oak_log'))
            t.f(-a,74,v,a,74,v,t.beam('stripped_spruce_log'))
        for j in posts:
            for v in (-4,4):
                t.s(j,70,v,'polished_diorite')
                t.f(j,71,v,j,74,v,'stripped_spruce_log')
                t.s(j,75,v+v//4,t.beam('dark_oak_log',1))
            t.f(j,75,-3,j,75,3,t.beam('spruce_log',1))
            t.f(j,76,-4,j,76,4,'spruce_planks')
        # 不照普通正房对开后门。窗间留木梃，柱下各有一块柱础。
        for left,right in zip(posts,posts[1:]):
            j=(left+right)//2
            t.f(left+1,73,4,right-1,73,4,t.beam('spruce_log'))
            if j in doors:
                for k in (-2,2):
                    t.f(j+k,70,4,j+k,72,4,'spruce_planks')
                    t.s(j+k,71,4,'dark_oak_fence')
                t.f(j-1,69,6,j+1,69,6,t.stairs('stone_brick',2))
                t.f(j-2,68,7,j+2,68,7,'andesite')
                t.s(j,75,0,t.beam('dark_oak_log'))
                t.s(j,74,0,'lantern[hanging=true]')
            else:
                t.f(left+1,70,4,right-1,70,4,STONE)
                t.f(left+1,71,4,right-1,72,4,'white_stained_glass_pane')
                t.f(j,71,4,j,72,4,'stripped_spruce_log')
        for v in (-3,0,3):
            t.f(-a,76,v,a,76,v,t.beam('dark_oak_log'))
        _roof(t,77,2*a+1,9,2,'gable','gray','service',posts)

    # 西段接原墙的压口。墙段以屋后柱为界，穿过开间的部分由房背兼墙。
    # 随山北脚略退，保留北面原路。六格错位为配准折中，不是图上实量。
    wall(b,3257,69,220,3276,214,height=5)
    for lo,hi in ((3296,3302),(3330,3334)):
        wall(b,lo,69,214,hi,214,height=5)
    for x,bays in ((3286,3),(3316,5),(3348,5)):
        house(x,218,bays,'s')
    # 与北排分开。样1196此处在池东岸，样1203分格延续至沟中段。
    house(3357,287,8,'w')


def _sky(b):
    # 天宇空明。最北一排院墙与大墙留距，前缘三座小屋下临大池。
    _land(b,836,343,878,357)
    _walk(b,(858,345),(858,362),width=7)
    _wall(b,(836,357),(836,343),(878,343),(878,357))
    # 绢本前后两殿均五间，山面通廊。后排西短东长，楼名依记述，间数推拟。
    # 资料6文件245页。若上下分计，堂五间与西三东五两层合二十一间。
    # 清旷楼加深，侧蹬与正阶均随台前沿南移两格。
    b.fill(3219,69,242,3221,69,242,'stone_brick_stairs[facing=north]')
    _sky_links(b)
    _sky_house(b,3176,232,(-21,-13,-4,4,13,21))
    _sky_house(b,3108,232,(-17,-13,-4,4,13,17),-1)
    _sky_house(b,3232,232,(-21,-17,-10,-3,3,10,17,21),1)
    _sky_house(b,3176,260,(-19,-11,-4,4,11,19))
    _yuancui_shore(b)
    # 卷570页88，匾在临湖方亭内，借北横梁内侧南向悬挂。两套藏品归属异说。
    x,z=P(858,360)
    _tablet(b,x,74,z-5,'圓翠')
    _rock(b,834,350,10,4)
    _tree(b,851,356,'flower')
    _mark(b,'天宇空明',858,355.75)
    _sky_east_rows(b)


def _alcove(b,a,f,c):
    """三面围合的暖阁。低榻、小几与格扇只表示使用方式。"""
    b.fill(a-3,f,c-2,a+3,f,c,OAK)
    b.fill(a-2,f+1,c-2,a+2,f+1,c,'red_carpet')
    b.fill(a-3,f+1,c-3,a+3,f+3,c-3,'mangrove_planks')
    b.fill(a-2,f+2,c-3,a+2,f+2,c-3,'smooth_sandstone')
    for j in (-4,4):
        b.fill(a+j,f,c-3,a+j,f+3,c+2,'dark_oak_fence')
        b.fill(a+j,f,c-3,a+j,f+3,c-3,'stripped_mangrove_log')
        b.fill(a+j,f,c+2,a+j,f+3,c+2,'stripped_mangrove_log')
    b.fill(a-4,f+4,c-3,a+4,f+4,c+2,'spruce_slab[type=top]')
    b.fill(a-1,f,c+2,a+1,f,c+2,'dark_oak_slab[type=top]')
    b.set(a-1,f+1,c+2,'flower_pot')
    b.set(a+2,f+1,c-1,'lantern')


def _pearl_tile(b,x,z,r,d,y,axis,kind):
    """绢本方壶东院。仅替换指定坡心，留圈边、斜脊、戗角以及原挑檐。"""
    core={'blue':('cut_sandstone','warped_planks','warped_slab'),
          'green':('cut_sandstone','dark_prismarine','dark_prismarine_slab'),
          'yellow':('dark_prismarine','cut_sandstone','cut_sandstone_slab')}
    src,full,slab=core[kind]
    for u in range(-r+2,r-1):
        for v in range(-d+2,d-1):
            if not v or r-abs(u)<=min(d-abs(v),3):continue
            a,c=(x+v,z+u) if axis else (x+u,z+v)
            for h in range(y,y+9):
                m=b.get(a,h,c)
                if m==src:b.set(a,h,c,full)
                elif m and m.startswith(src+'_slab'):b.set(a,h,c,m.replace(src+'_slab',slab))


def _pearl_doors(b):
    """蕊珠宫院南。正门两侧各一方带菱花的影壁式墙片，再外各一小门。"""
    x,z=3316,512
    # 中间单通道，朱扇开启贴侧。红墙在门身后收齐，不留从墙脚钻入的空隙。
    gate(b,x,69,z,w=15,d=7,tile='yellow',style='palace')
    b.fill(x-2,70,z-4,x+2,73,z+4,'air')
    for j,d in ((5,'north'),(-5,'south')):
        b.fill(x-2,69,z+j,x+2,69,z+j,'quartz_stairs[facing='+d+']')
        for t in (-3,3):
            b.set(x+t,69,z+j,WHITE)
            b.set(x+t,70,z+j,'quartz_slab')
    for s in (-1,1):
        for j in (-3,3):
            b.fill(x+3*s,70,z+j,x+3*s,74,z+j,RED)
            b.set(x+3*s,70,z+j,WHITE)
            b.fill(x+4*s,70,z+j,x+6*s,74,z+j,RED)
            b.set(x+5*s,72,z+j,'prismarine_bricks')
            for u in (-1,1):b.set(x+5*s,72+u,z+j,'chiseled_sandstone')
        b.fill(x+4*s,70,z-2,x+6*s,74,z+2,RED)
        b.fill(x+3*s,70,z-2,x+3*s,74,z+2,'mangrove_planks')
        for j in (-2,1):
            b.set(x+3*s,71,z+j,'chiseled_red_sandstone')
            b.set(x+3*s,73,z+j,'chiseled_red_sandstone')
        # 原图红地菱心，四角收花。上下砂石线随两侧墙片断开。
        a=x+14*s
        b.fill(a-5,69,z,a+5,74,z+1,RED)
        b.fill(a-5,69,z+1,a+5,69,z+1,'yellow_terracotta')
        b.fill(a-5,75,z,a+5,75,z+1,'prismarine_bricks')
        b.fill(a-6,76,z,a+6,76,z+1,'cut_sandstone')
        b.fill(a-5,77,z,a+5,77,z+1,'cut_sandstone_slab')
        for i in range(-5,6):
            b.set(a+i,75,z+2,'dark_prismarine_slab[type=top]')
            b.set(a+i,75,z-1,'dark_prismarine_slab[type=top]')
            for j in range(-2,3):
                if abs(i)+abs(j)==2:b.set(a+i,72+j,z+1,'prismarine_bricks')
                if abs(i)+abs(j)==1:b.set(a+i,72+j,z+1,'chiseled_sandstone')
            for j in (70,74):
                if abs(i)>3:b.set(a+i,j,z+1,'cut_sandstone')
        b.set(a,72,z+1,'chiseled_red_sandstone')
        for i in (-6,6):
            b.set(a+i,77,z,'yellow_terracotta')
            b.set(a+i,78,z,'cut_sandstone_slab')
        # 绢本东院南门。壁前黄石叠脚，菱心两端横出，两片墙各自起一条短脊。
        for i in range(-5,6):
            b.set(a+i,69,z+1,'cut_sandstone')
            b.set(a+i,70,z+1,'yellow_terracotta' if abs(i)>1 else 'cut_sandstone')
            b.set(a+i,77,z,'yellow_terracotta')
            if abs(i)<=4:b.set(a+i,78,z,'cut_sandstone_slab')
            if abs(i) in (2,3):
                b.set(a+i,72,z+1,'chiseled_sandstone' if abs(i)==2 else 'prismarine_bricks')
            for j in (71,73):
                if abs(i)==2:b.set(a+i,j,z+1,'prismarine_bricks')
        for j in (-5,5):
            b.set(a+j,78,z,'sandstone_stairs[facing='+('east' if j>0 else 'west')+']')
            b.set(a+j,79,z,'cut_sandstone_slab')
        # 门身中央朱扇收在内侧，楣下青边，左右边壁各垂一直菱。
        for j in range(4,7):
            X=x+j*s
            b.set(X,69,z+4,'smooth_sandstone')
            b.set(X,70,z+3,'cut_sandstone')
            b.set(X,74,z+3,'cut_sandstone')
            b.set(X,72,z+3,'prismarine_bricks' if j!=5 else 'chiseled_sandstone')
            if j==5:
                for Y in (71,73):b.set(X,Y,z+3,'prismarine_bricks')
        for j in range(8):
            b.set(x+s*j,75,z+3,'warped_planks')
            b.set(x+s*j,75,z+4,'dark_prismarine_slab[type=top]')
        for j in (-2,-1,0,1,2):
            for Y in (71,73):
                b.set(x+3*s,Y,z+j,'chiseled_red_sandstone' if j%2==0 else 'mangrove_planks')
        # 南面两扇腰门与两边夹道。东门外岸坡分作两段，阶上接门坪，阶下接低地。
        a=x+s*25
        b.fill(a-1,69,z,a+1,72,z,'air')
        for i in (-2,2):
            b.fill(a+i,69,z,a+i,72,z,'stripped_mangrove_log')
            # 绢本与水粉均见红扇。向内分贴门框，以开扇状态保留三格通道。
            b.fill(a+i,69,z-2,a+i,72,z-1,'mangrove_planks')
            for h in (69,72):b.set(a+i,h,z-2,'stripped_mangrove_log[axis=z]')
        b.fill(a-2,73,z,a+2,73,z,'stripped_dark_oak_log[axis=x]')
        b.fill(a-2,73,z+1,a+2,73,z+1,'cut_sandstone_slab[type=top]')
        b.fill(a-1,68,z-5,a+1,68,z+3,SILL)
        if s>0:
            b.fill(a-1,68,z+4,a+1,68,z+4,SILL)
            b.fill(a-1,68,z+5,a+1,68,z+5,'polished_andesite_stairs[facing=north]')
            b.fill(a-1,67,z+6,a+1,67,z+7,SILL)
            b.fill(a-1,67,z+8,a+1,67,z+8,'polished_andesite_stairs[facing=north]')
            # 低处不写 Y68 空气。将坡脚定在原岸顶，避免占地重算抬土及退水。
            b.land(a-1,z+9,a+1,z+10,66)
            b.fill(a-1,66,z+9,a+1,66,z+10,'andesite')
            b.fill(a-1,69,z+4,a+1,70,z+10,'air')
            b.fill(a-1,68,z+6,a+1,68,z+8,'cave_air')
            b.fill(a-1,67,z+9,a+1,67,z+10,'cave_air')
        # 样1203两侧居中短画。夹道门向庭内收，限在本院墙厚内。
        a=x+s*48
        b.fill(a,69,479,a,73,481,'air')
        for j in (-2,2):
            b.fill(a,69,480+j,a,73,480+j,'stripped_mangrove_log')
            b.fill(a-s*2,69,480+j,a-s,73,480+j,'mangrove_planks')
        b.fill(a,74,477,a,74,483,'stripped_dark_oak_log[axis=z]')
        for i in range(4):
            b.fill(a-i*s,75,477,a-i*s,75,483,'cut_sandstone')
            if i in (1,2):b.fill(a-i*s,76,477,a-i*s,76,483,'yellow_terracotta')
            for j in (-3,3):b.set(a-i*s,76,480+j,'cut_sandstone_slab')
        for j in (-2,2):b.set(a-s*2,74,480+j,'chiseled_sandstone')


def _pearl_flanks(b):
    """正殿两边各三间小屋。黄签未定其名，房内不设指名陈列。"""
    x=3316
    for s in (-1,1):
        a=x+32*s
        hall(b,a,69,449,23,9,3,1,'xie','yellow','palace','s',1,7,2,False)
        _pearl_tile(b,a,449,13,6,76,False,'green')
        # 小屋前一间下阶。配殿之间留院，侧面短蹬可从夹道入。
        for i in (-11,-4,4,11):
            b.fill(a+i,70,453,a+i,74,453,RED)
            b.set(a+i,70,453,WHITE)
        for i in (-7,7):
            b.fill(a+i-2,70,453,a+i+2,70,453,'warped_planks')
        b.fill(a-2,69,455,a+2,69,455,'quartz_stairs[facing=north]')
        # 临院内檐过廊回转，内侧开敞，外侧及配殿山墙涂朱。
        k=x+28*s
        _court_bend(b,[(x+15*s,458),(k,458),(k,466)],True)
        b.fill(x+15*s,70,457,x+15*s,70,459,'quartz_stairs[facing='+('west' if s>0 else 'east')+']')
        for u in (x+15*s,x+16*s):
            for c in (456,460):b.set(u,70,c,WHITE)
        for j in (-1,1):
            b.fill(k+j*2,70,461,k+j*2,73,466,RED if j==s else 'air')
            for c in (461,466):b.fill(k+j*2,70,c,k+j*2,73,c,RED)
        # 绢本廊内朱柱间有浅色壁面，刻本转折处分柱。仅两端间作白壁，朱柱外露。
        b.fill(k+2*s,70,462,k+2*s,73,465,'white_terracotta')
        b.fill(k-2*s,70,462,k-2*s,70,465,WHITE)
        b.fill(k-1,70,465,k+1,73,468,'air')
        b.fill(k-1,69,465,k+1,69,469,SILL)
        for j in (-13,13):
            b.fill(a-3*s,70,480+j,a+4*s,74,480+j,RED)
            if j<0:b.fill(k-1,70,465,k+1,73,468,'air')
        # 廊北落院接小屋，外间各有独立的三格出入口。
        b.fill(k-1,69,455,k+1,69,455,'smooth_quartz')
        b.fill(k-1,70,456,k+1,73,456,'air')
        # 北廊平面内侧转角下蹬。避免轿道院面整格断高。
        u=x+21*s
        b.fill(u-1,69,461,u+1,69,461,'quartz_stairs[facing=north]')
        b.fill(u-1,70,460,u+1,73,460,'air')
        b.fill(u-1,70,456,u+1,73,456,'air')
        b.fill(u-1,69,455,u+1,69,455,'quartz_stairs[facing=south]')
        for j in (-1,1):
            b.fill(x+23*s,70,458+2*j,x+23*s,73,458+2*j,RED)
        # 配殿南山墙不留侧窗。
        b.fill(a-4,70,493,a+4,74,493,RED)
        b.fill(a-4,75,493,a+4,75,493,'stripped_mangrove_log[axis=x]')


def _pearl_court(b):
    """由南门可见正殿三间及连廊转角。庭心从两种画幅的统一浅灰地，石色与分缝推拟。"""
    x=3316
    b.fill(x-25,68,461,x+25,68,507,'smooth_stone')
    for s in (-1,1):
        b.fill(x+25*s,68,461,x+25*s,68,507,SILL)
        b.fill(x+24*s,68,478,x+27*s,68,482,SILL)
        b.fill(x+4*s,68,461,x+4*s,68,507,SILL)
    b.fill(x-3,68,461,x+3,68,507,'andesite')
    # 正殿前檐格心下青槛与朱色立框，明间仍通向暖阁，门洞不放陈设。
    for s in (-1,1):
        for i in range(6,13):
            a=x+i*s
            b.fill(a,71,456,a,72,456,'stripped_warped_stem' if i==9 else 'warped_planks')
            b.set(a,73,456,'stripped_mangrove_log[axis=x]')
            # 绢本独院正殿，青槛之上朱扇下部间金色小点。金色仅为缩写。
            b.set(a,74,456,'mangrove_planks')
            if i in (7,11):
                b.set(a,74,456,'cut_sandstone')
                b.set(a,76,456,'mangrove_fence')
        # 五组装修与三间殿身分计。明间中扇向两旁收，留五格与台蹬相对。
        u=x+3*s
        b.fill(u,71,456,u,73,456,'mangrove_planks')
        b.set(u,72,456,'cut_sandstone')
        b.fill(u,74,456,u,76,456,'mangrove_fence')
        b.set(u,77,456,'stripped_mangrove_log[axis=x]')
        for i in (5,9,13):
            b.fill(x+i*s,71,456,x+i*s,77,456,'stripped_mangrove_log')
        for j in (-10,-3,3,10):
            a=x+s*29
            b.fill(a,70,480+j-1,a,70,480+j+1,'warped_planks')
        # 配殿前廊槛墙下端及正殿前台石阶分界。
        for j in (-5,5):
            b.fill(x+s*27,71,480+j,x+s*27,75,480+j,RED)
        b.fill(x+s*4,69,461,x+s*4,70,461,WHITE)
        b.set(x+s*4,69,462,WHITE)
        b.set(x+s*4,70,462,'quartz_slab')


def _pearl_returns138(b):
    """蕊珠宫内院，样1704、1203及故宫书00005462。仅收本院山墙至腰门。"""
    x=3316
    tx='stripped_mangrove_log[axis=x]'
    tz='stripped_mangrove_log[axis=z]'
    for side in (-1,1):
        a=x+32*side
        # 两道单线从配殿的向院一角收到南墙。保留两边腰门向内贴开的原扇。
        u=x+23*side
        b.fill(u,69,493,u,69,509,'stone_bricks')
        b.fill(u+side,69,493,u+2*side,69,493,'stone_bricks')
        b.fill(u,70,493,u,72,509,RED)
        b.fill(u+side,70,493,u+3*side,72,493,RED)
        b.fill(u,73,493,u,73,511,'cut_sandstone')
        b.fill(u+side,73,493,u+3*side,73,493,'cut_sandstone')
        b.fill(u,74,493,u,74,510,'cut_sandstone_slab')
        b.fill(u+side,74,493,u+3*side,74,493,'cut_sandstone_slab')
        for z in (493,509):
            b.set(u,73,z,'yellow_terracotta')
        # 侧巷先到腰门外柱一侧，不穿内墙。薄铺两路，留院内草地。
        v=x+42*side
        if side<0:
            b.fill(v-1,68,461,v,68,501,'andesite')
        else:
            # 东巷已有总装折入门前的石路，保留原有转折和铺面，接在两端。
            b.fill(v,68,461,v+1,68,480,'andesite')
            b.fill(v,68,481,v,68,484,'andesite')
            b.fill(v,68,485,v+1,68,501,'andesite')
        b.fill(a-side,68,460,v+side,68,461,'andesite')
        b.fill(a-side,68,456,a+side,68,461,'andesite')
        b.fill(x+25*side,68,500,v+side,68,501,'andesite')
        for z in (461,500):
            b.fill(v,68,z,v+side,68,z,SILL)
        b.fill(x+25*side,68,501,x+26*side,68,506,SILL)
        # 三间小屋的南面。绢本朱扇下部见金色，门向内收、两侧青槛和细棂。
        for hand in (-1,1):
            j=a+hand*3
            b.fill(j,70,451,j,73,453,'mangrove_planks')
            b.fill(j,73,451,j,73,453,tz)
            b.fill(j,70,451,j,70,453,tz)
            for z in (451,453):
                b.set(j,71,z,'cut_sandstone')
                b.set(j,72,z,'mangrove_fence')
            b.set(j,72,452,'white_stained_glass_pane')
            for i in range(5,11):
                X=a+hand*i
                b.set(X,70,453,'stripped_warped_stem' if i==8 else 'warped_planks')
                b.set(X,71,453,tx)
                b.set(X,72,453,'stripped_mangrove_log' if i==8 else 'white_stained_glass_pane')
                b.set(X,73,453,'stripped_mangrove_log' if i==8 else 'mangrove_fence')
        # 南阶内侧与折廊原同高，中间一格深槽及反踏改作平接，外露端下后院。
        # 廊角柱正后的一格旧踏原被柱挡，改作柱旁平台。南面留四格可直行的踏步。
        b.set(a-2*side,69,455,'smooth_quartz')
        b.fill(x+20*side,69,455,x+26*side,69,455,'smooth_quartz')
        up='east' if side==1 else 'west'
        b.fill(x+19*side,69,453,x+19*side,69,455,'quartz_stairs[facing='+up+']')
        # 两配殿已有前后踏步。向院的格扇收在次间边线，侧巷一面向内贴扇。
        for hand in (-1,1):
            z=480+hand*3
            j=a-5*side
            b.fill(j,70,z+hand,j,74,z+hand,'stripped_mangrove_log')
            b.fill(j,70,z,j,74,z,'stripped_mangrove_log')
            b.set(j,71,z,'cut_sandstone')
            b.fill(j,72,z,j,73,z,'mangrove_fence')
            h=a+5*side
            b.fill(h,70,z,h-side,74,z,'mangrove_planks')
            b.fill(h,74,z,h-side,74,z,tx)
            b.fill(h,72,z,h-side,73,z,'mangrove_fence')
            b.set(h,71,z,'chiseled_red_sandstone')
        # 宫内夹道门，绢本与水粉均见出檐小顶。以原门轴、旧梁和四格进深为界。
        gate_x=x+48*side
        if side<0:
            b.fill(gate_x+3,68,479,gate_x+8,68,481,'andesite')
        else:
            b.fill(gate_x-3,68,479,gate_x-8,68,479,'andesite')
            b.fill(gate_x-3,68,480,gate_x-3,68,481,'andesite')
        b.fill(gate_x,68,479,gate_x-2*side,68,481,SILL)
        for hand in (-1,1):
            c=480+hand*2
            b.set(gate_x-side,71,c,'chiseled_red_sandstone')
            b.fill(gate_x-side,72,c,gate_x-2*side,72,c,tx)
            b.set(gate_x-2*side,69,c,tx)
            b.set(gate_x-2*side,73,c,tx)
            b.set(gate_x-3*side,69,480+3*hand,SILL)
            b.fill(gate_x-3*side,70,480+3*hand,gate_x-3*side,73,480+3*hand,'stripped_mangrove_log')
        for j in range(-3,4):
            c=480+j
            b.set(gate_x-3*side,74,c,'warped_planks' if abs(j)<3 else 'chiseled_sandstone')
            for i in range(4):
                X=gate_x-i*side
                b.set(X,75,c,'cut_sandstone')
                b.set(X,76,c,'yellow_terracotta' if i in (1,2) else 'cut_sandstone_slab')
            b.set(gate_x-side,77,c,'cut_sandstone_slab' if abs(j)<3 else 'cut_sandstone')
            if abs(j)==3:
                b.set(gate_x-2*side,77,c,'cut_sandstone_slab')
                b.set(gate_x-side,78,c,'cut_sandstone_slab')
        # 正殿西暖阁沿用旧榻、几与罩顶，仅在开口两旁收窄扇，接实侧柱上端。
        j=x-8+4*side
        b.fill(j,75,447,j,75,452,tz)
        b.fill(j-side,71,452,j-side,74,452,'mangrove_planks')
        b.fill(j-side,72,452,j-side,73,452,'mangrove_fence')
        # 旧几案原仅有上半板，两端用倒置梯身收脚，保持案面和器物标高。
        face='east' if side>0 else 'west'
        b.set(x-8+side,71,452,'dark_oak_stairs[half=top,facing='+face+']')
        b.set(x+8+2*side,71,450,'spruce_stairs[half=top,facing='+face+']')
    b.fill(x-11,75,452,x-5,75,452,tx)
    b.fill(x-11,75,447,x-5,75,447,tx)


def _pearl(b):
    _land(b,881,398,905,416)
    _walk(b,(893,399),(893,420))
    _wall(b,(891.25,416),(881,416),(881,398),(905,398),(905,416),(894.75,416),
          height=6,color='red',tile='yellow')
    _hall(b,893,401,27,15,3,'palace','xie','yellow',base=2,interior=False)
    x,z=P(893,401)
    _alcove(b,x-8,71,z-2)
    b.fill(x+6,71,z-4,x+10,71,z-4,'dark_oak_stairs[facing=north]')
    b.fill(x+6,71,z-2,x+10,71,z-2,'spruce_slab[type=top]')
    b.set(x+6,72,z-2,'flower_pot')
    b.fill(x-13,78,z+2,x+13,78,z+2,'stripped_mangrove_log[axis=x]')
    for a in (-4,4):
        b.set(x+a,77,z+2,'lantern[hanging=true]')
    _pearl_tile(b,x,z,15,9,80,False,'blue')
    for u,face in [(885,'e'),(901,'w')]:
        _hall(b,u,408,27,11,3,'palace','xie','green',face,h=8,interior=False)
        _pearl_tile(b,P(u,408)[0],480,15,7,77,True,'yellow')
    _pearl_flanks(b)
    _pearl_court(b)
    _pearl_doors(b)
    _pearl_returns138(b)
    _mark(b,'蕊珠宫',893,411)


def _dais(b, x, z, rx, rz, deck=70, foot=61):
    """白石水台，束腰、挑檐及台面分层。deck 是台面最上一格。"""
    b.fill(x-rx+2,foot,z-rz+2,x+rx-2,deck-3,z+rz-2,STONE)
    for i,material in ((3,'polished_diorite'),(2,'quartz_bricks'),(1,'chiseled_quartz_block'),(0,WHITE)):
        edge=1 if i==2 else 0
        b.fill(x-rx+edge,deck-i,z-rz+edge,x+rx-edge,deck-i,z+rz-edge,material)
    for s in (-1,1):
        for j in (-1,1):
            _rail(b,x+s*rx,z+j*4,x+s*rx,z+j*rz,deck+1,True)
            _rail(b,x+j*4,z+s*rz,x+j*rx,z+s*rz,deck+1,True)


def _fanghu_corner(b,x,c,side,north):
    """样042-2角楼。三开间外再围一圈檐廊。西接、东接飞廊处均把二层门偏让内梯。"""
    tx='stripped_mangrove_log[axis=x]'
    tz='stripped_mangrove_log[axis=z]'
    cols=(-11,-8,-3,3,8,11)
    join=1 if north else -1
    # 图117两端各为窄步，前后外檐每面六点，山面中间四点。原梯在东侧两格内，
    # 只收正身，不在梯段上凿梁。两楼朝南的一面和两阁朝北的一面，上层合扇。
    for y in (77,85):
        top=y==85
        def col(a,z):
            b.set(a,y,z,RED if top else 'chiseled_quartz_block')
            b.fill(a,y+1,z,a,y+4,z,RED)
            b.set(a,y+5,z,GREEN)
        for j in (-6,3,6):
            b.fill(x-11,y,c+j,x+11,y+5,c+j,'air')
            if j==3:b.fill(x-11,y+6,c+j,x+11,y+6,c+j,tx)
        for d in (-1,1):
            a=x+11*d
            b.fill(a,y,c-5,a,y+5,c+5,'air')
            b.fill(a,y+6,c-6,a,y+6,c+6,tz)
            b.fill(a,y+5,c-5,a,y+5,c+5,'mangrove_planks')
            for j in (-4,-2,2,4):
                col(a,c+j)
                if d<0 or top or j>0:b.fill(a,y+6,c+j,x+8*d,y+6,c+j,tx)
            # 山墙移进内柱线。西山廊前后贯通，东山廊容两股回梯。
            u=x+d*8
            b.fill(u,y,c-3,u,y+5,c+3,'white_terracotta')
            b.fill(u,y,c-3,u,y,c+3,'stone_bricks')
            b.fill(u,y+5,c-4,u,y+5,c+4,tz)
            if d==1 or top and d==-side:
                off=1 if d==1 else 0
                b.fill(u,y,c+off-1,u,y+3,c+off+1,'air')
                b.fill(u,y+4,c+off-1,u,y+4,c+off+1,tz)
            if top and d==-side:
                # 上层三格净口的门楣同短廊横向檐枋相交。
                b.fill(a,y+5,c-2,a,y+5,c+2,tz)
            else:
                b.fill(a,y,c-1,a,y,c+1,'mangrove_fence')
            # 正身两侧槛窗和前后中缝。闭合面不冒充正门，另一面接纵廊。
            q=c+d*4
            b.fill(x-8,y+5,q,x+8,y+5,q,tx)
            for i in (-8,-3,3,8):
                col(x+i,q)
                b.fill(x+i,y+6,c-6,x+i,y+6,c+6,tz)
            for i in (-7,-6,-5,-4,4,5,6,7):
                a=x+i
                b.set(a,y,q,'mangrove_planks' if top else 'stone_bricks')
                b.set(a,y+1,q,tx)
                b.set(a,y+2,q,'white_stained_glass_pane')
                b.set(a,y+3,q,'mangrove_fence')
                b.set(a,y+4,q,'mangrove_planks')
                if abs(i) in (4,7):
                    b.set(a,y+3,q,'white_stained_glass_pane')
            if top and d!=join:
                for i in range(-2,3):
                    b.fill(x+i,y,q,x+i,y+4,q,'mangrove_planks')
                    b.fill(x+i,y+2,q,x+i,y+3,q,'mangrove_fence' if not i else 'white_stained_glass_pane')
                b.fill(x-1,y,c+7*d,x+1,y,c+7*d,'mangrove_fence')
            else:
                b.fill(x-2,y+4,q,x+2,y+4,q,tx)
                for i in (-2,2):
                    b.fill(x+i,y,q,x+i,y+3,q,'stripped_mangrove_log')
                    b.fill(x+i,y+2,q,x+i,y+3,q,'mangrove_fence')
            q=c+d*6
            b.fill(x-11,y+5,q,x+11,y+5,q,tx)
            b.fill(x-11,y+6,q,x+11,y+6,q,tx)
            for i in cols:
                col(x+i,q)
                for h in (-1,1):
                    if i+h in cols or abs(i+h)>10:continue
                    f='west' if h==1 else 'east'
                    b.set(x+i+h,y+4,q,'warped_stairs[facing='+f+',half=top]')
            # 向中庭两口与露道南北对接。其余檐下通行，明间不放栏。
            if d==join:
                if top:b.fill(x-2,y,c+d*7,x+2,y+3,c+d*7,'air')
                b.fill(x-3,y+5,c+d*7,x+3,y+5,c+d*7,tx)
                b.fill(x-3,y+6,c+d*7,x+3,y+6,c+d*7,tx)
        b.fill(x-8,y+6,c,x+8,y+6,c,tx)
        for i in (-5,5):
            b.set(x+i,y+5,c,'lantern[hanging=true]')
    # 梯井紧邻东山廊，北首与外沿设护栏，南首是平座。东侧留出转入飞廊的落脚处。
    b.set(x+9,85,c-5,'mangrove_fence')
    b.fill(x+10,85,c-4,x+10,85,c-1,'mangrove_fence')
    for j in (-4,-1):
        b.set(x+10,85,c+j,'stripped_mangrove_log')
        b.set(x+10,86,c+j,'mangrove_slab')
    # 图117南排两楼正面各一蹬，两梢柱脚不移到阶心。
    if not north:
        for h in (-1,1):
            b.set(x+h*4,76,c+8,'polished_diorite')
            b.set(x+h*4,77,c+8,'smooth_quartz_slab')


def _fanghu_north_eaves(b,x,c,qiong):
    """图66、图117。前后两殿北面另有一条檐廊。琼华楼北部多一道柱列。"""
    tx='stripped_mangrove_log[axis=x]'
    tz='stripped_mangrove_log[axis=z]'
    wood='warped_planks' if qiong else 'mangrove_planks'
    bars='warped_fence' if qiong else 'mangrove_fence'
    for y in (78,86):
        # 东侧原梯从廊内起，除东梢间的梯口，内槛落在后檐柱以南三格。
        for j in (-11,-8):
            b.fill(x-19,y+5,c+j,x+19,y+5,c+j,tx)
            for i in (-19,-12,-5,5,12,19):
                a=x+i
                b.set(a,y,c+j,RED if y>78 else 'chiseled_quartz_block')
                b.fill(a,y+1,c+j,a,y+4,c+j,RED)
                b.set(a,y+5,c+j,GREEN)
                b.fill(a,y+6,c-11,a,y+6,c-8,tz)
        for i in range(-18,19):
            if abs(i) in (12,5):continue
            a=x+i
            b.fill(a,y,c-11,a,y+4,c-11,'air')
            if abs(i)<5:
                if y==86:b.set(a,y,c-11,'mangrove_fence')
                continue
            b.set(a,y,c-11,'mangrove_fence')
            if y==78 and i>=16:continue
            if not qiong and y==78 and 6<=i<=8:continue
            # 上层和琼华楼下层的佛龛已经占用背壁，保留原龛，不叠置窗扇。
            if (qiong or y==86) and (-17<=i<=-5 or 5<=i<=11):continue
            b.set(a,y,c-8,wood if y>78 else STONE)
            b.set(a,y+1,c-8,tx)
            b.fill(a,y+2,c-8,a,y+3,c-8,'white_stained_glass_pane')
            b.set(a,y+4,c-8,bars)
        for d in (-1,1):
            # 殿后正中绕屏，退开两扇，楼上合扇。廊道在梁下贯通。
            a=x+3*d
            b.fill(a,y,c-8,a,y+4,c-8,wood)
            b.fill(a,y+2,c-8,a,y+3,c-8,bars)
            if y==86:b.fill(x+20*d,y,c-10,x+20*d,y,c-9,'air')
            for j in (-9,-10):
                b.fill(x+19*d,y,c+j,x+19*d,y+4,c+j,'air')
        for i in (-18,-13,-11,-6,-4,4,6,11,13,18):
            face='west' if i in (-18,-11,-4,6,13) else 'east'
            b.set(x+i,y+4,c-11,'warped_stairs[facing='+face+',half=top]')
        if y>78:_fanghu_sash(b,x,c-8,y,qiong)
        if qiong:
            # 图117琼华楼后檐以内还有一列。原像龛在北两间内，不在榻上再加隔墙。
            for i in (-19,-12,-5,5,12,19):
                a=x+i
                b.set(a,y,c-4,RED if y>78 else 'cut_sandstone')
                b.fill(a,y+1,c-4,a,y+4,c-4,RED)
                b.fill(a,y+6,c-8,a,y+6,c-4,tz)
            b.fill(x-19,y+5,c-4,x+(19 if y==86 else 16),y+5,c-4,tx)
        for i in (-12,-5,5,12):
            b.fill(x+i,y+5,c-10,x+i,y+5,c-9,tz)


def _fanghu_long_walk(b,x,z):
    """042-2 两侧纵廊各五间。绢本与刻本均见上通露道，下层明间双向出阶。"""
    line=(z-20,z-12,z-4,z+4,z+12,z+20)
    for j in range(-21,22):
        q=z+j
        b.fill(x-5,76,q,x+5,76,q,'quartz_bricks')
        b.fill(x-3,76,q,x+3,76,q,'polished_diorite')
        b.fill(x-4,84,q,x+4,84,q,'spruce_planks')
        for s in (-1,1):
            p=x+3*s
            # 两柱外各出一格承平座。上面低栏收头，露出中庭和斜廊屋面。
            b.set(p+s,84,q,'stripped_mangrove_log[axis=z]')
            b.set(p+s,85,q,'mangrove_fence')
            b.set(p,83,q,'stripped_mangrove_log[axis=z]')
            b.set(p,82,q,GREEN)
            if q in line:
                b.set(p,77,q,'chiseled_quartz_block')
                b.fill(p,78,q,p,81,q,RED)
                b.set(p,82,q,'yellow_terracotta')
                b.fill(p,83,q,x,83,q,'dark_oak_log[axis=x]')
                b.set(p+s,85,q,'stripped_mangrove_log')
                b.set(p+s,86,q,'cut_sandstone_slab')
                side='east' if s<0 else 'west'
                b.set(p+s,83,q,f'warped_stairs[facing={side},half=top]')
            elif abs(j)>4:
                b.set(p,77,q,'mangrove_fence')
            if any(abs(q-r)==1 for r in line):
                face='south' if q+1 in line else 'north'
                b.set(p,81,q,f'dark_oak_stairs[facing={face},half=top]')
        if j%8==0:
            b.fill(x-3,83,q,x+3,83,q,'dark_oak_log[axis=x]')
            b.set(x,82,q,'lantern[hanging=true]')
    for s in (-1,1):
        face='east' if s<0 else 'west'
        b.fill(x+6*s,76,z-3,x+6*s,76,z+3,f'quartz_stairs[facing={face}]')
        for d in (-4,4):
            b.set(x+6*s,76,z+d,'quartz_slab')
        # 压住两端檐口和平座之间的接缝。三格门居中，两翼均留实栏。
        for j in (-21,21):
            b.set(x+3*s,77,z+j,'mangrove_fence')
            b.set(x+3*s,85,z+j,'mangrove_fence')


def _fanghu_flying_walk(b,x,c,s):
    """042-3-1 三间横向飞廊。只在上层出坡，底层露两对石脚，东西台基不连。"""
    # x 为中殿中心。两檐净距17，三间取6、5、6，檐柱从两山台基起。
    for i in range(22,40):
        a=x+s*i
        f=86 if i<=30 else 85
        for j in range(-4,5):
            q=c+j
            if i==22:
                # 中殿这一端已由山檐柱承接。沿用上层廊板，净口之南北不另凿柱。
                if abs(j)<=2:b.set(a,85,q,'mangrove_planks')
                if abs(j)==3:b.fill(a,92,q,a,92,c,'dark_oak_log[axis=z]')
            elif i==39 and abs(j)==2:
                # 收口合用两山檐柱，留正中三格通往飞廊。
                b.set(a,84,q,'dark_oak_planks')
            elif abs(j)<=2:
                # 两次半格降坡。支承楼板取实整块，板下不另作落地的下层步道。
                b.set(a,84,q,'dark_oak_planks')
                b.set(a,85,q,'mangrove_planks' if i<=27 else 'mangrove_slab' if i<=33 else 'air')
                b.fill(a,86,q,a,90,q,'air')
                if not j and i in (28,33):
                    # 夜路识别高差。悬灯置在梁下，具体点位拟设。
                    b.set(a,f+5,q,'lantern[hanging=true]')
            if abs(j)==3:
                b.set(a,f-2,q,'stripped_mangrove_log[axis=x]')
                b.set(a,f-1,q,'mangrove_planks')
                b.set(a,f,q,'mangrove_fence')
                b.set(a,f+5,q,GREEN)
                b.set(a,f+6,q,'stripped_mangrove_log[axis=x]')
                if i in (28,33):
                    b.set(a,76,q,'polished_diorite')
                    b.set(a,77,q,'chiseled_quartz_block')
                    b.fill(a,78,q,a,f-3,q,RED)
                    b.fill(a,f,q,a,f+4,q,RED)
                    b.set(a,f+5,q,'yellow_terracotta')
                    b.fill(a,f+6,q,a,f+6,c,'dark_oak_log[axis=z]')
                elif i in (23,27,29,32,34,38):
                    face='east' if (i in (27,32,38))==(s>0) else 'west'
                    b.set(a,f-3,q,f'dark_oak_stairs[facing={face},half=top]')
                    b.set(a,f+4,q,f'warped_stairs[facing={face},half=top]')
                elif i in (25,36):
                    b.set(a,f-3,q,'lantern[hanging=true]')
            # 歇山楼二层的腰枋下出坡，檐边用分色脊瓦，参考绢本的明暗关系。
            h=f+7+(4-abs(j))//2
            b.set(a,h-1,q,OAK)
            b.set(a,h,q,'cut_sandstone' if abs(j) in (0,4) else GREEN)


def _fanghu_spine(b,x,z):
    """图66中庭轴带、图117两向出阶。中带明间宽，南接哕鸾殿后檐、北抵琼华楼。"""
    for c in (z-23,z+15):
        # 收掉厅堂原型在这两个接面额外生成的次间台阶。
        b.fill(x-11,76,c-1,x+11,77,c,'air')
    for q in range(z-24,z+16):
        b.fill(x-5,76,q,x+5,76,q,'quartz_bricks')
        b.fill(x-5,77,q,x+5,77,q,WHITE)
        b.fill(x-3,77,q,x+3,77,q,'polished_diorite')
        if abs(q-z)>3 and z-24<q<z+15:
            for s in (-1,1):
                b.set(x+s*5,78,q,'quartz_slab')
    for s in (-1,1):
        face='west' if s>0 else 'east'
        for i in (6,7):
            a=x+i*s
            if i==6:
                b.fill(a,76,z-4,a,76,z+4,'quartz_bricks')
            b.fill(a,83-i,z-3,a,83-i,z+3,f'quartz_stairs[facing={face}]')
            for d in (-4,4):
                b.set(a,83-i,z+d,'quartz_slab')
    # 图117 哕鸾殿前三间连排踏跺，图119仅参分带。两条中分垂带对明间柱，两边落在次梢之间。
    for i in range(-12,13):
        b.set(x+i,76,z+41,'quartz_bricks')
        for j in (41,42):
            block='quartz_stairs[facing=north]' if abs(i) not in (5,12) else 'smooth_quartz'
            b.set(x+i,118-j,z+j,block)


def _fanghu_sash(b,x,c,y,green=False):
    """绢本二层外向隔扇。闭合的一面留亮格，通飞廊及露道一面仍用敞扇。"""
    rail='warped_planks' if green else 'mangrove_planks'
    for i in range(-3,4):
        a=x+i
        b.fill(a,y,c,a,y+4,c,rail)
        if i%2:
            b.fill(a,y+2,c,a,y+3,c,'white_stained_glass_pane')
        else:
            b.set(a,y+1,c,'cut_sandstone' if not i else rail)
    b.fill(x-3,y+5,c,x+3,y+5,c,GREEN)


def _border(b,x,z,y,w,d,material):
    """改琉璃瓦剪边，仅替换外两行可见瓦。"""
    for i in range(-w//2-3,w//2+4):
        for j in range(-d//2-3,d//2+4):
            if abs(i)<w//2+2 and abs(j)<d//2+2:
                continue
            for h in range(y-1,y+6):
                if b.get(x+i,h,z+j) in ('cut_sandstone','cut_sandstone_slab','dark_prismarine',
                                        'dark_prismarine_slab','warped_planks','warped_slab'):
                    b.set(x+i,h,z+j,material)


def _terrace_walk(b,x,z,X,Z):
    """宜春殿两侧直角折廊，绢本中顶上是通透栏杆，廊下透水。"""
    dx,dz=(X>x)-(X<x),(Z>z)-(Z<z)
    n=max(abs(X-x),abs(Z-z))
    for i in range(n+1):
        for k in range(-3,4):
            a,c=x+dx*i+dz*k,z+dz*i-dx*k
            b.set(a,70,c,'quartz_bricks')
            b.set(a,77,c,GREEN)
            b.set(a,78,c,'spruce_planks')
            if abs(k)==3:
                b.set(a,71,c,'mangrove_fence')
                b.set(a,79,c,'mangrove_fence')
                b.set(a,76,c,'stripped_mangrove_log')
                if i%6==0 or i==n:
                    b.fill(a,61,c,a,69,c,'quartz_pillar')
                    b.fill(a,71,c,a,75,c,RED)
                    b.set(a,79,c,'stripped_mangrove_log')
            else:
                b.fill(a,71,c,a,75,c,'air')
                b.fill(a,79,c,a,81,c,'air')


def _cross_ting(b,x,z):
    """样042-2两翼水亭。四抱厦下檐各作歇山，上檐两道正脊十字相交。"""
    for i in range(-13,14):
        for j in range(-13,14):
            p,q=sorted((abs(i),abs(j)))
            if p>9 or (q>10 and p>6):
                continue
            a,c=x+i,z+j
            b.fill(a,61,c,a,68,c,'quartz_bricks')
            b.set(a,69,c,'chiseled_quartz_block')
            b.set(a,70,c,WHITE)
            if q<=6 or (q<=9 and p<=4):
                b.set(a,71,c,'polished_andesite')
            if (q==13 or (q==10 and p>6) or (q>=10 and p==6) or p==9) and p>2:
                b.set(a,71,c,'diorite_wall')
            if q in (6,9) and p==4:
                b.fill(a,72,c,a,77,c,RED)
                b.set(a,78,c,GREEN)
            if q<=9 and p==4:
                b.set(a,78,c,'stripped_mangrove_log')
                if q>4:
                    b.set(a,72,c,'mangrove_fence')
            if q==9 and p<=4:
                b.set(a,78,c,'dark_prismarine')
                if p==3:
                    b.set(a,77,c,'lantern[hanging=true]')
            if p<=6 and 4<=q<=11:
                # 四端各收两格山面。正脊止于第九格，再分垂、戗脊。
                cut=max(p,2*(q-9))
                h=79+(6-cut)//2+int(q>9 and p>4)
                if q==9 and p<=4:
                    b.fill(a,79,c,a,h-1,c,'dark_prismarine')
                b.set(a,h-1,c,'dark_prismarine')
                ridge=(p==0 and q<=9) or (q>=9 and p==2*(q-9))
                b.set(a,h,c,'cut_sandstone' if ridge else 'warped_planks')
    for d in (-1,1):
        for e in (-1,1):
            b.fill(x+4*d,72,z+4*e,x+4*d,84,z+4*e,RED)
    for i in range(-6,7):
        for j in range(-6,7):
            p,q=sorted((abs(i),abs(j)))
            cut=max(p,2*(q-4))
            h=84+round((6-cut)*.82)+int(p==q==6)
            a,c=x+i,z+j
            if q==4:
                b.fill(a,79,c,a,83,c,GREEN if abs(i)==abs(j) else 'light_blue_stained_glass_pane')
                b.set(a,84,c,'mangrove_planks')
                b.fill(a,85,c,a,h-1,c,'dark_prismarine')
            b.set(a,h-1,c,'dark_prismarine')
            ridge=(p==0 and q<=4) or (q>=4 and p==2*(q-4))
            b.set(a,h,c,'cut_sandstone' if ridge else 'warped_planks')
    b.set(x,90,z,GOLD)
    b.set(x,91,z,'sandstone_wall')
    for j in range(5):
        b.fill(x-2,61,z+14+j,x+2,70-j,z+14+j,WHITE)
        b.fill(x-2,70-j,z+14+j,x+2,70-j,z+14+j,'quartz_stairs[facing=north]')
    b.fill(x-2,71,z-13,x+2,74,z-10,'air')
    # 042-2 抱厦相接处另有一道方折，图117见转角柱。四向皆通，不在水中扩台。
    for d in (-1,1):
        for e in (-1,1):
            a,c=x+d*6,z+e*6
            b.set(a,72,c,'chiseled_quartz_block')
            b.fill(a,73,c,a,77,c,RED)
            for u,v in ((a-d,c),(a,c-e)):
                b.set(u,72,v,'mangrove_planks')
                b.fill(u,73,v,u,76,v,'mangrove_fence')
                b.set(u,77,v,GREEN)
            b.fill(a,78,c,x+d*4,78,c,'stripped_mangrove_log[axis=x]')
            b.fill(a,78,c,a,78,z+e*4,'stripped_mangrove_log[axis=z]')
            b.set(a,78,c,'cut_sandstone')
        toward='west' if d>0 else 'east'
        b.fill(x+10*d,71,z-2,x+10*d,71,z+2,f'quartz_stairs[facing={toward}]')
        toward='north' if d>0 else 'south'
        b.fill(x-2,71,z+10*d,x+2,71,z+10*d,f'quartz_stairs[facing={toward}]')



    # 绢本、水粉均见两翼台南面出水阶。两侧转折处封栏，阶顶仍净五格。
    for d in (-1,1):
        for u,v in ((3,13),(6,13),(9,10),(13,6),(13,3),(13,-3),(13,-6),(9,-10)):
            a=x+d*u
            b.set(a,71,z+v,'quartz_pillar')
            b.set(a,72,z+v,'smooth_quartz_slab')
        # 石印本269页，南蹬两旁的垂带、台壁分段。带石只换阶缘材质，保持五列同坡。
        for j in range(5):
            b.set(x+d*2,70-j,z+14+j,'polished_diorite_stairs[facing=north]')
        for u,v in ((3,13),(6,13),(6,10),(9,10),(9,6),(13,6)):
            a=x+d*u
            b.fill(a,67,z+v,a,69,z+v,'quartz_pillar')
            b.set(a,70,z+v,'polished_diorite')
        # 小挑头收在原岸线内，以端面表示。版画之凸出长度不足推量。
        for u,v in ((5,13),(8,10),(11,6)):
            b.set(x+d*u,69,z+v,'quartz_pillar[axis=z]')
        # 西亭内柱之间另有格线。只示折扇靠柱，保留横向通行。
        if x<3176:
            a=x+4*d
            for j in (-3,3):
                b.set(a,72,z+j,'mangrove_planks')
                b.fill(a,73,z+j,a,76,z+j,'mangrove_fence')
                b.set(a,77,z+j,'stripped_mangrove_log')
            b.fill(a,77,z-2,a,77,z+2,'stripped_mangrove_log[axis=z]')


def _court_blossom(b,x,z,s,tall):
    """绢本 29 高台南缘。长短枝朝两旁散开，冠心留空，庭树在石方池内。"""
    wood='stripped_spruce_log'
    leaf='flowering_azalea_leaves[persistent=true]'
    flower='cherry_leaves[persistent=true]'
    b.fill(x,76,z,x,79,z,wood)
    b.branch(x,79,z,x+s,81,z,wood)
    tips=[]
    for n,(dx,dz,h) in enumerate(((4,0,86),(-3,1,85),(0,3,87),(-2,-2,86),(2,-2,88),(0,0,90))):
        if not tall:
            h-=2
        a,c=x+dx*s,z+dz
        # 小枝比树身细。枝端上承花簇，分枝下部与主干侧面相接。
        b.branch(x+s,82,z,a,h-1,c,'spruce_fence')
        tips.append((n,a,h,c))
    for n,a,h,c in tips:
        b.set(a,h,c,flower if tall else leaf)
        for i in range(-2,3):
            for j in range(-2,3):
                if i*i+j*j>4 or (i*i+j*j==4 and (n+i-j)%3==0):
                    continue
                # 内侧白花微红，外侧青叶夹红。以半透明白色带过花梢。
                state=flower if tall else leaf
                if tall and (n+i+2*j)%3==0:
                    state='white_stained_glass'
                if not tall and (n+i+2*j)%6==0:
                    state=flower
                if b.get(a+i,h,c+j) in (None,'air'):
                    b.set(a+i,h,c+j,state)
                if i*i+j*j<=1 and b.get(a+i,h+1,c+j) in (None,'air'):
                    b.set(a+i,h+1,c+j,'white_stained_glass' if tall else leaf)


def _terrace_pine(b,x,z,s):
    """绢本29东南角。石池小栏，干向院中斜出，冠顶开张。"""
    for i in (-3,3):
        for j in range(-3,4):
            for a,c in ((x+i,z+j),(x+j,z+i)):
                b.set(a,76,c,'diorite_wall' if abs(j)!=3 else WHITE)
                if abs(j)==3:
                    b.set(a,77,c,'quartz_slab')
    wood='spruce_log'
    needle='spruce_leaves[persistent=true]'
    b.fill(x,76,z,x,81,z,wood)
    b.branch(x,81,z,x-s,84,z,wood)
    b.branch(x-s,84,z,x-s,87,z-1,wood)
    for index,(i,j,h,r) in enumerate(((-5,1,86,3),(2,-1,87,2),(1,3,88,2),
                                      (-2,-4,89,3),(-5,0,90,2),(-1,-1,92,3))):
        a,c=x+i*s,z+j
        t=min(87,h-2)
        b.branch(x-s,t,z-int(t>=86),a,h-1,c,wood)
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                if u*u+v*v<=r*r+int((2*u-v+index)%3==0):
                    p,q=a+u,c+v
                    b.set(p,h,q,needle)
                    if u*u+v*v<=(r-1)**2:
                        b.set(p,h+1,q,needle)


def _court_limestone(b,x,z,s,tall):
    """画上湖石另安于白石座，腹部留孔。"""
    b.fill(x-1,76,z-1,x+1,76,z+1,'polished_diorite')
    for dx,dz in ((0,-1),(0,1),(-1,0),(1,0)):
        b.set(x+dx,76,z+dz,'chiseled_quartz_block')
    b.set(x,77,z,'diorite_wall')
    b.fill(x-s,78,z,x+s,78,z,'quartz_slab')
    b.set(x,78,z,WHITE)
    if tall:
        b.fill(x,79,z,x,82,z,'andesite')
        b.fill(x+s,79,z,x+s,81,z,'mossy_cobblestone_wall')
        b.set(x,79,z-1,'cobblestone_wall')
        b.set(x,80,z+1,'andesite_stairs[facing=north]')
        b.set(x,83,z,'cobblestone_wall')
    else:
        b.set(x-s,79,z,'andesite_stairs[facing=%s]'%('east' if s>0 else 'west'))
        b.fill(x,79,z,x+s,79,z,'tuff')
        b.set(x-s,80,z,'cobblestone_wall')
        b.set(x+s,80,z,'mossy_cobblestone_wall')
        b.set(x,79,z+1,'mossy_cobblestone_wall')
        b.set(x,81,z,'tuff')
        b.set(x-s,81,z,'andesite_stairs[facing=%s]'%('east' if s>0 else 'west'))
        b.set(x+s,81,z,'andesite_slab')
        b.set(x,82,z,'cobblestone_wall')


def _court_floor(b,x,z):
    """绢本29灰方砖墁地、石边及花木方池。保持中间净空。"""
    b.fill(x-75,75,z-61,x+75,75,z+61,'smooth_stone')
    for s in (-1,1):
        b.fill(x+s*71,75,z-60,x+s*71,75,z+60,SILL)
        b.fill(x-70,75,z+s*58,x+70,75,z+s*58,SILL)
        b.fill(x+s*6,75,z-19,x+s*6,75,z+59,'polished_diorite')
        for j in (-18,13,41):
            b.fill(x+s*7,75,z+j,x+s*43,75,z+j,'polished_diorite')
        for i,j in ((24,49),(37,51),(66,45),(35,-12)):
            a,c=x+s*i,z+j
            b.fill(a-3,75,c-3,a+3,75,c+3,'quartz_bricks')
            b.fill(a-2,75,c-2,a+2,75,c+2,'grass_block')
            if i in (24,37):
                _court_blossom(b,a,c,s,i==24)
            elif i==66:
                _terrace_pine(b,a,c,s)
            else:
                _tree(b,64+a/4,288+c/4,'pine',76)
        # 绢本东角清晰，西角石座和鹤部分被下层楼檐遮挡。两石之间通往角楼。
        for i in (9,15):
            _court_censer(b,x+s*i,76,z+51)
        _court_limestone(b,x+45*s,z+51,s,True)
        _court_limestone(b,x+56*s,z+51,s,False)
        _bronze_crane(b,x+68*s,76,z+56,s)


def _apron(b, x, z, w, d, floor, tile, trim):
    """水殿腰檐，二层走廊以下出挑。游廊穿插处留出廊道。"""
    for i in range(-w-4,w+5):
        for j in range(-d-4,d+5):
            a,c=abs(i)-w,abs(j)-d
            edge=max(a,c)
            if not 1<=edge<=4 or (a>0 and abs(j)<=4):
                continue
            k=floor+7-edge//2+int(min(a,c)>=3)
            b.set(x+i,k,z+j,trim if edge==4 or a==c else tile)
            b.set(x+i,k-1,z+j,'warped_slab[type=top]' if edge==4 else OAK)
            # 下层挑枋随腰檐落坡，与檐口相接。上层正檐仍按主屋挑距。
            if c==4 and a<=0:
                beam=b.get(x+i,floor+7,z+j)
                if beam=='stripped_mangrove_log[axis=x]':
                    b.set(x+i,floor+7,z+j,'air')
                    b.set(x+i,k-1,z+j,beam)
            if edge==3 and a==c:
                b.set(x+i,k+1,z+j,'chiseled_sandstone')


def _devotions(b,x,y,z,kind):
    """北台两处按记载区分。哕鸾殿上层疏列，琼华楼上下层间置佛塔。"""
    # 各层正中后门与东山内梯前留通路。龛的排数不作尊数。
    for i in (-14,-8,8):
        a=x+i
        b.fill(a-3,y,z,a+3,y,z+2,'cut_sandstone')
        b.fill(a-3,y+1,z,a+3,y+5,z,RED)
        for j in (-3,3):
            b.fill(a+j,y+1,z+1,a+j,y+5,z+1,'stripped_mangrove_log')
            b.set(a+j,y+5,z+1,GREEN)
        b.fill(a-2,y+5,z+1,a+2,y+5,z+1,'chiseled_sandstone')
        b.fill(a-3,y+6,z,a+3,y+6,z+1,'dark_oak_slab')
        b.fill(a-2,y+1,z+1,a+2,y+1,z+1,'chiseled_sandstone')
        b.set(a,y+2,z+1,GOLD)
        b.set(a,y+3,z+1,'yellow_terracotta')
        b.set(a,y+4,z+1,'cut_sandstone_slab')
        if kind=='qionghua':
            for j in (-2,2):
                b.set(a+j,y+2,z+1,'quartz_bricks')
                b.set(a+j,y+3,z+1,'diorite_wall')
                b.set(a+j,y+4,z+1,'cut_sandstone_slab')
        for j in (-2,2):
            b.set(a+j,y+1,z+2,'lantern')


def _yichun_back_steps(b,x,c):
    """样042-2 北阶。中阶升后高台，东西两肩各转下一蹬，接低岸。"""
    # 上口原有石栏在 X±4 截止。先把五格轴阶与两边平道分开，免整片铺坡。
    for j in range(6):
        z=c-21+j
        b.fill(x-6,65,z,x+6,70,z,'quartz_bricks')
        b.fill(x-6,70,z,x+6,70,z,WHITE)
        if j<5:
            h=75-j
            b.fill(x-2,70,z,x+2,h-1,z,'quartz_bricks')
            b.fill(x-2,h,z,x+2,h,z,'quartz_stairs[facing=north]')
            for s in (-1,1):
                a=x+3*s
                b.fill(a,70,z,a,h,z,'polished_diorite')
                b.set(a,h+1,z,'quartz_slab')
                if j==0:
                    b.set(a,h+1,z,'quartz_pillar')
                    b.set(a,h+2,z,'quartz_slab')
    # 中轴接明间。两侧小阶在南北方向同位，平道留两格净宽。
    b.fill(x-2,70,c-16,x+2,70,c-13,'polished_diorite')
    for s in (-1,1):
        d='west' if s>0 else 'east'
        for i in (7,8):
            a=x+i*s
            h=77-i
            b.fill(a,68,c-20,a,h-1,c-16,'quartz_bricks')
            b.fill(a,h,c-19,a,h,c-17,'quartz_stairs[facing='+d+']')
            for j in (-20,-16):
                b.set(a,h,c+j,WHITE)
                b.set(a,h+1,c+j,'quartz_slab')
        b.fill(x+9*s,68,c-19,x+10*s,68,c-17,'polished_diorite')
        # 现地低岸两排脚面比接阶石低一格。最外两块收坡，保留北边平口。
        b.fill(x+10*s,68,c-18,x+10*s,68,c-17,'polished_diorite_stairs[facing='+d+']')
        for j in (-21,-20,-16):
            a=x+6*s
            b.set(a,71,c+j,'quartz_pillar' if j in (-20,-16) else 'diorite_wall')
            if j in (-20,-16):b.set(a,72,c+j,'quartz_slab')
        for j in (-21,-16):
            a=x+4*s
            b.set(a,71,c+j,'quartz_pillar')
            b.set(a,72,c+j,'chiseled_quartz_block')
        # 南口两侧短扶手，不在中央添额或柱。
        b.set(x+3*s,71,c-16,'quartz_pillar')
        b.set(x+3*s,72,c-16,'quartz_slab')


def _fanghu_pool(b,x,c):
    """样042-2 以翡翠楼东池栏为准。长边三档，短边两档，北台背土。"""
    mid=x-33
    # 图66池外框约259:170。十二格横跨配八格进深。池壁与望柱同线，
    # 不再把水强推到台下，也不在台后土里另砌一圈深砖墙。
    b.land(mid-6,c-18,mid+6,c-13,68)
    for i in (-6,6):
        b.fill(mid+i,63,c-13,mid+i,69,c-5,'quartz_bricks')
    for j in (-13,-5):
        b.fill(mid-6,63,c+j,mid+6,69,c+j,'quartz_bricks')
    b.fill(mid-7,69,c-18,mid+7,70,c-13,WHITE)
    b.fill(mid-7,69,c-5,mid+7,70,c-4,WHITE)
    for s in (-1,1):
        a=mid+s*7
        b.fill(a,69,c-18,a,70,c-4,WHITE)
        # 接楼台收边，只补漏缝一层，底下仍让水进出。
        b.fill(a,68,c-12,a,68,c-5,'polished_diorite')
        b.fill(a,71,c-17,a,72,c-4,'air')
        b.fill(mid+s*6,70,c-13,mid+s*6,70,c-5,WHITE)
        b.fill(a,70,c-16,a,70,c-4,'polished_diorite')
        b.fill(a,69,c-4,a,69,c-4,'quartz_bricks')
    # 北台沿另设护边，东西两条窄道经内收的池口接横廊。
    _rail(b,mid-7,c-18,mid+7,c-18,71,True)
    for i in (-7,7):
        b.set(mid+i,71,c-17,'diorite_wall')
        b.set(mid+i,71,c-16,'diorite_wall')
    b.fill(mid-5,70,c-16,mid+5,70,c-16,'polished_diorite')
    for j in range(-13,-4):
        for i in range(-6,7):
            end=j in (-13,-5)
            if not end and abs(i)!=6:continue
            # 南栏西首一档略促，横廊仍在南边，不把细线断笔当作下水门。
            posts=(-6,-3,2,6) if j==-5 else (-6,-2,2,6)
            post=i in posts if end else j==-9
            a,z=mid+i,c+j
            b.set(a,70,z,'quartz_bricks')
            b.set(a,71,z,'quartz_pillar' if post else 'diorite_wall')
            if post:b.set(a,72,z,'chiseled_quartz_block' if end and abs(i)==6 else 'quartz_slab')
    # 池沿石板微出，在梁下阴影中露一线白边，仍在原有水位之上。
    for j,d in ((-12,'north'),(-6,'south')):
        b.fill(mid-5,69,c+j,mid+5,69,c+j,'quartz_stairs[facing='+d+',half=top]')


def _fanghu_gallery(b,x,c,s):
    """图042-2、图117。翡翠、碧云与正殿之间各三间。上层露道与下廊同向。"""
    # 台脚沿用既有水底承柱，护住旧券下净空。廊身按地盘明分三段，两中柱落在石梁上。
    for i in (22,28,34,40,42):
        for j in (-3,3):
            b.fill(x+i*s,61,c+j,x+i*s,69,c+j,'quartz_pillar')
    for i in range(22,43):
        a=x+s*i
        b.fill(a,70,c-3,a,70,c+3,'quartz_bricks')
        b.fill(a,77,c-3,a,77,c+3,'stripped_dark_oak_log[axis=z]')
        b.fill(a,78,c-3,a,78,c+3,'spruce_planks')
        # 两端接升一级或两级的廊板，梯段不插横槛。
        for t in (-1,1):
            d='north' if t>0 else 'south'
            z=c+2*t
            b.set(a,77,z,'stripped_mangrove_log[axis=x]')
            b.set(a,77,c+3*t,GREEN)
            b.set(a,78,c+3*t,'cut_sandstone_slab')
            if i<24 or i>41:continue
            if i in (29,36):
                b.fill(a,71,z,a,76,z,RED)
                b.set(a,71,z,WHITE)
                b.set(a,76,z,GREEN)
                b.set(a,76,c+3*t,'mangrove_stairs[facing='+d+',half=top]')
                b.fill(a,76,c-1,a,76,c+1,'stripped_dark_oak_log[axis=z]')
                b.set(a,79,z,'stripped_mangrove_log')
            else:
                b.set(a,76,z,'stripped_mangrove_log[axis=x]')
                # 水池南留一处靠岸开口。位置取池轴，门扇、门名不详。
                if not (s<0 and t<0 and 32<=i<=34):
                    b.set(a,71,z,'mangrove_fence' if i in (25,28,30,35,37,40) else 'mangrove_planks')
                b.set(a,79,z,'mangrove_fence' if i in (25,28,30,35,37,40) else 'mangrove_planks')
                if i in (26,32,39):
                    b.set(a,79,z,'chiseled_red_sandstone')
                    b.set(a,76,z,'chiseled_sandstone')
                if i in (28,30,35,37):
                    f='east' if (i in (28,35))==(s>0) else 'west'
                    b.set(a,75,z,'dark_oak_stairs[facing='+f+',half=top]')
        if i in (26,32,39):
            b.set(a,76,c,'chiseled_sandstone')
            b.set(a,75,c,'lantern[hanging=true]')
    # 两端栏线向外让半步，隅柱接入楼身，楼梯仍能并行。
    for t in (-1,1):
        for i in (23,42):
            a=x+i*s
            b.set(a,71,c+3*t,'stripped_mangrove_log')
            b.set(a,79,c+3*t,'stripped_mangrove_log')
            b.set(a,78,c+3*t,'mangrove_planks')


def _yichun_landing(b,x,c):
    """样042-2南月台，后期不叠加绢本所见平顶抱厦。台前石栏随转角收头。"""
    # 样042-2西半栏柱在台边以内，侧退约42/577台宽，南退约55/243台深。
    # 各三档。东半镜置，台口还至桥前，保持居中九格。石挑头仍取外皮。
    for s in (-1,1):
        a=x+11*s
        for j in range(11,19):
            post=j in (11,13,15,18)
            b.set(a,72,c+j,'quartz_pillar' if post else 'diorite_wall')
            b.set(a,73,c+j,'chiseled_quartz_block' if j==18 else 'quartz_slab')
        for i in range(5,11):
            post=i in (5,7,9)
            b.set(x+s*i,72,c+18,'quartz_pillar' if post else 'diorite_wall')
            b.set(x+s*i,73,c+18,'chiseled_quartz_block' if i==5 else 'quartz_slab')
        for j in (19,20):
            b.set(x+s*5,72,c+j,'quartz_pillar' if j==20 else 'diorite_wall')
            b.set(x+s*5,73,c+j,'quartz_slab')
        # 月台背面两条宽边与阶间留平地。石挑头只在两侧，不占桥坊踏步。
        for i in (8,11,13):
            a=x+s*i
            b.set(a,70,c+20,'chiseled_quartz_block')
            b.set(a,70,c+21,'quartz_stairs[facing=north,half=top]')
            b.set(a,69,c+20,'smooth_quartz_stairs[facing=north,half=top]')
        for j in (17,20):
            b.set(x+14*s,70,c+j,'quartz_stairs[facing='+('west' if s>0 else 'east')+',half=top]')
        b.fill(x+s*5,71,c+12,x+s*5,71,c+19,'quartz_bricks')


def _fanghu_wing_panels(b,x,c):
    """绢本二十九、图118。山面朝南，临池一边收六望柱，腰部逐档出挑。"""
    # 山花在原博脊下外递一格，红衬板、淡黄斜边。保留檐口绿瓦。
    for i in range(-4,5):
        h=92-abs(i)
        if h>89:b.fill(x+i,89,c+10,x+i,h-1,c+10,'mangrove_planks')
        b.set(x+i,h,c+10,'cut_sandstone')
        b.set(x+i,h+1,c+10,'cut_sandstone_slab')
    b.set(x,89,c+10,'chiseled_sandstone')
    # 绢本两层朱栏。两尽间窄，正中宽跨分三档。与阶下石栏分置。
    for i in range(-7,8):
        if abs(i) in (5,7):continue
        bar='stripped_mangrove_log' if abs(i)==2 else 'mangrove_fence'
        b.set(x+i,72,c+10,bar)
        b.set(x+i,80,c+11,bar)
    for s in (-1,1):
        b.set(x+s*7,80,c+11,'mangrove_planks')
        # 下廊出两端折下石台。单阶用半砖过渡，阶位推定。
        b.set(x+s*8,71,c+11,'smooth_quartz_slab')
        # 绢本朱枋下缘的青色角部，略出一格，不作题画。
        for y in (76,84):
            face='east' if s>0 else 'west'
            b.set(x+s*4,y,c+10,f'dark_prismarine_stairs[facing={face},half=top]')
            b.set(x+s*6,y,c+10,f'dark_prismarine_stairs[facing={face},half=top]')
    # 图042-2 翡翠楼南侧见五档，石螭只示挑出轮廓。另侧依相同台宽。
    for i in range(-11,12):
        post=abs(i) in (2,7,11)
        a=x+i
        b.set(a,71,c+16,'quartz_pillar' if post else 'diorite_wall')
        # 望柱高出栏板。连续的半砖会悬在低墙上，也会挡住贴台看水的视线。
        if post:
            b.set(a,72,c+16,'chiseled_quartz_block' if abs(i)==11 else 'quartz_slab')
        else:
            b.set(a,72,c+16,'air')
        b.set(a,69,c+16,'quartz_bricks')
        if post:
            b.set(a,69,c+16,'chiseled_quartz_block')
            b.set(a,69,c+17,'smooth_quartz_stairs[facing=north,half=top]')
            b.set(a,68,c+16,'quartz_stairs[facing=north,half=top]')
    for s in (-1,1):
        b.set(x+12*s,69,c+16,'quartz_stairs[facing='+('west' if s>0 else 'east')+',half=top]')


def _yichun_brackets(b,x,c,lines):
    """二十九景前檐柱头大斗与间内平身科，仅译檐下密度，层数和配色推拟。"""
    # 柱中一攒，明间、次间、梢间各补两处。蓝绿横枋与朱色挑木分层。
    for s in (-1,1):
        d='north' if s>0 else 'south'
        b.fill(x-22,87,c+s*12,x+22,87,c+s*12,'cyan_terracotta')
        b.fill(x-21,87,c+s*13,x+21,87,c+s*13,'stripped_dark_oak_log[axis=x]')
        for i in (-22,*lines,22):
            b.set(x+i,86,c+s*11,RED)
            b.set(x+i,86,c+s*12,'mangrove_stairs[facing='+d+',half=top]')
            b.fill(x+i-1,87,c+s*12,x+i+1,87,c+s*12,GREEN)
            b.set(x+i,87,c+s*13,'chiseled_sandstone')
        for l,r in zip(lines,lines[1:]):
            for i in (l+2,r-2):
                b.set(x+i,86,c+s*11,'dark_oak_stairs[facing='+d+',half=top]')
                b.fill(x+i,87,c+s*11,x+i,87,c+s*12,'stripped_mangrove_log[axis=z]')
        # 平座外檐五间分别以板心与透格间用。柱外侧留阴影，栏内两行连续。
        for l,r in zip(lines,lines[1:]):
            for i in range(l+2,r-1):
                if abs(i)%3!=1:b.set(x+i,81,c+s*10,'mangrove_planks')
        for i in (-19,-12,-4,4,12,19):
            b.set(x+i,79,c+s*11,'stripped_mangrove_log[axis=z]')
            b.set(x+i,80,c+s*11,'cut_sandstone_slab[type=top]')


def _yichun_stone(b,x,c):
    """042-2、样1203。三间抱厦已撤，旧位保留出挑月台，南接桥头。"""
    # 石桥、后石台与两翼露道仍取原高程。台高二尺五寸，约两格。
    b.fill(x-23,71,c-11,x+23,71,c+11,'quartz_bricks')
    b.fill(x-22,72,c-10,x+22,72,c+10,WHITE)
    b.fill(x-18,72,c-6,x+18,72,c+6,SILL)
    # 台阶压在柱外。侧廊两级只占接头，旁边都可绕行。
    for s in (-1,1):
        side='west' if s>0 else 'east'
        b.fill(x+23*s,71,c-2,x+23*s,71,c+2,f'quartz_stairs[facing={side}]')
        b.fill(x+22*s,72,c-2,x+22*s,72,c+2,f'quartz_stairs[facing={side}]')
        b.fill(x+5*s,71,c-12,x+6*s,71,c-11,WHITE)
    for j,h in ((11,72),(12,71)):
        b.fill(x-4,h,c-j,x+4,h,c-j,'quartz_stairs[facing=south]')
    # 南出约十格，束腰承托在旧台南沿和桥首实心段上。南端临池的实座在下方随桥肩一并处理。
    b.fill(x-13,71,c+15,x+13,72,c+15,'air')
    b.fill(x-13,70,c+16,x+13,70,c+20,'quartz_bricks')
    b.fill(x-12,69,c+15,x+12,69,c+19,'polished_diorite')
    b.fill(x-13,71,c+11,x+13,71,c+20,WHITE)
    b.fill(x-11,71,c+12,x+11,71,c+18,'polished_diorite')
    b.fill(x-4,71,c+12,x+4,71,c+20,WHITE)
    b.fill(x-4,72,c+11,x+4,72,c+11,'quartz_stairs[facing=north]')
    b.fill(x-4,71,c+21,x+4,71,c+21,'quartz_stairs[facing=north]')
    for s in (-1,1):
        for j in (11,21):
            b.set(x+5*s,72 if j==11 else 71,c+j,'quartz_slab')
        # 石栏转角收头，不让旧台边栏从月台腰间穿过。
        b.set(x+14*s,71,c+15,'quartz_pillar')
        b.set(x+14*s,72,c+15,'quartz_slab')


def _yichun_shell(b,x,c,lines):
    """图118与绢本29的平座，在两层之间留直通的木栏。门窗按042-2晚期。"""
    join='stripped_mangrove_log'
    # 前后小廊及两山回廊。内柱至外柱各三格，梢间接窄廊。
    b.fill(x-22,80,c-10,x+22,80,c+10,'spruce_planks')
    for s in (-1,1):
        b.fill(x-22,80,c+s*10,x+22,80,c+s*10,'smooth_sandstone')
        b.fill(x+s*22,80,c-10,x+s*22,80,c+10,'smooth_sandstone')
        b.fill(x-22,81,c+s*10,x+22,81,c+s*10,'mangrove_fence')
        for j in (-10,3):
            b.fill(x+s*22,81,c+j,x+s*22,81,c+j+7,'mangrove_fence')
        direction='west' if s==1 else 'east'
        b.fill(x+s*23,79,c-2,x+s*23,79,c+2,f'spruce_stairs[facing={direction}]')
        b.fill(x+s*22,80,c-2,x+s*22,80,c+2,f'spruce_stairs[facing={direction}]')
    for f in (73,81):
        for s in (-1,1):
            # 两侧梢间山墙。东梯上层从南侧绕回外廊，故穿门让开梯井。
            i=19*s
            b.fill(x+i,f,c-7,x+i,f+4,c+7,'white_terracotta')
            b.fill(x+i,f,c-7,x+i,f,c+7,'mangrove_planks')
            shift=4 if f==81 and s>0 else 0
            b.fill(x+i,f,c+shift-1,x+i,f+4,c+shift+1,'air')
            for j in (shift-2,shift+2):
                b.fill(x+i,f,c+j,x+i,f+4,c+j,join)
            for i in (19*s,22*s):
                b.fill(x+i,f+5,c-10,x+i,f+5,c+10,GREEN)
                b.fill(x+i,f+6,c-10,x+i,f+6,c+10,join+'[axis=z]')
        for s in (-1,1):
            # 明间隔扇，两侧各两间槛窗。上扇挑起，纸面和格心各用一层。
            j=7*s
            for l,r in zip(lines,lines[1:]):
                if l<0<r:
                    for t in (-3,3):
                        b.fill(x+t,f,c+j,x+t,f+1,c+j-s,'mangrove_planks')
                        b.fill(x+t,f+2,c+j,x+t,f+3,c+j-s,'mangrove_fence')
                        b.fill(x+t,f+4,c+j,x+t,f+4,c+j-s,join)
                    continue
                b.fill(x+l+1,f,c+j,x+r-1,f+1,c+j,'mangrove_planks')
                b.fill(x+l+1,f+2,c+j,x+r-1,f+3,c+j,'white_stained_glass_pane')
                b.fill(x+l+1,f+4,c+j,x+r-1,f+4,c+j,'mangrove_fence')
                for u in (l+2,r-2):
                    b.fill(x+u,f+1,c+j,x+u,f+4,c+j,join)
                if s>0 and (l==-12 or r==12):
                    b.fill(x+l+1,f+3,c+j,x+r-1,f+3,c+j,'air')
                    b.fill(x+l+1,f+3,c+j+1,x+r-1,f+3,c+j+1,
                           'mangrove_trapdoor[facing=south,half=top]')
                    for u in (l+2,r-2):
                        b.set(x+u,f+3,c+j,join)
                        b.set(x+u,f+3,c+j+1,'dark_oak_stairs[facing=north,half=top]')
            for j in (7*s,10*s):
                b.fill(x-22,f+5,c+j,x+22,f+5,c+j,'cyan_terracotta')
                b.fill(x-22,f+6,c+j,x+22,f+6,c+j,join+'[axis=x]')
                for i in (-22,*lines,22):
                    b.fill(x+i,f,c+j,x+i,f+5,c+j,RED)
                    if f==73:b.set(x+i,f,c+j,WHITE)
                    b.set(x+i,f+5,c+j,GREEN)
        for i in lines:
            b.fill(x+i,f+6,c-10,x+i,f+6,c+10,join+'[axis=z]')
        # 每开间的檐下短撑与额枋。底层出挑一格托平座，顶层托下檐。
        for s in (-1,1):
            face='north' if s>0 else 'south'
            for i in (-22,*lines,22):
                b.set(x+i,f+5,c+11*s,f'mangrove_stairs[facing={face},half=top]')
                b.fill(x+i,f+6,c+11*s,x+i,f+6,c+(12 if f==81 else 11)*s,join+'[axis=z]')
                if f==81:
                    b.fill(x+i-1,87,c+12*s,x+i+1,87,c+12*s,GREEN)
            for i in (-8,8):
                b.set(x+i,f+6,c+10*s,'stripped_mangrove_log[axis=x]')
                b.set(x+i,f+5,c+10*s,'chiseled_sandstone')
                b.set(x+i,f+4,c+10*s,'lantern[hanging=true]')
            if f==81:
                b.fill(x-24,87,c+13*s,x+24,87,c+13*s,join+'[axis=x]')
                b.fill(x+25*s,87,c-13,x+25*s,87,c+13,join+'[axis=z]')


def _yichun_roof(b,x,c,lines):
    """两重檐均在楼上。下檐围四面，上檐收进，歇山两端出山花。"""
    from timber import _Frame, _roof
    # 翼楼和水台之间的前殿，图118的两道檐口外挑约 53、48 格。
    # 下檐内缘的升起部分设短柱、横枋和浅色衬板，不再加可行走的夹层。
    for i in range(-26,27):
        for j in range(-14,15):
            a,d=26-abs(i),14-abs(j)
            t=min(a,d)
            if t>7:continue
            lift=(0,1,1,2,3,4,5,6)[t]+max(0,3-a-d)
            h=88+lift//2
            line=(a==d and a<7)
            mat,slab=(GREEN,'dark_prismarine_slab') if t<2 or line else ('cut_sandstone','cut_sandstone_slab')
            b.set(x+i,h-1,c+j,mat if t>1 or line else 'dark_oak_slab[type=top]')
            b.set(x+i,h,c+j,mat if lift%2 or line else slab)
            if line:b.set(x+i,h+1,c+j,'prismarine_brick_slab')
    for s in (-1,1):
        j=c+7*s
        b.fill(x-19,87,j,x+19,92,j,'smooth_sandstone')
        b.fill(x-19,93,j,x+19,93,j,'stripped_mangrove_log[axis=x]')
        b.fill(x-19,92,j+s,x+19,92,j+s,'cyan_terracotta')
        for i in lines:
            b.fill(x+i,87,j,x+i,93,j,RED)
            b.fill(x+i,90,j+s,x+i,91,j+s,RED)
            for u in (-1,1):
                b.set(x+i+u,92,j+2*s,'warped_slab[type=top]')
            b.fill(x+i,92,j+s,x+i,92,j+2*s,GREEN)
            b.fill(x+i-1,93,j+2*s,x+i+1,93,j+2*s,'stripped_mangrove_log[axis=x]')
        a=x+19*s
        b.fill(a,87,c-6,a,92,c+6,'smooth_sandstone')
        b.fill(a,93,c-7,a,93,c+7,'stripped_mangrove_log[axis=z]')
        b.fill(x-21,93,c+10*s,x+21,93,c+10*s,'stripped_mangrove_log[axis=x]')
        for i in (-19,19):
            b.set(x+i,91,j+2*s,'chiseled_sandstone')
        b.fill(x+22*s,93,c-10,x+22*s,93,c+10,GREEN)
    for i in lines:
        b.fill(x+i,93,c-10,x+i,93,c+10,'stripped_mangrove_log[axis=z]')
        for j in (-4,0,4):
            b.fill(x+i,87,c+j,x+i,92,c+j,'stripped_dark_oak_log')
    for j in (-4,0,4):
        b.fill(x-18,92,c+j,x+18,92,c+j,'stripped_dark_oak_log[axis=x]')
    # 取绢本上檐的黄心绿边。檐口、山花、斜脊和正脊与瓦陇分色。
    _roof(_Frame(b,x,c,'s'),94,39,15,4,'xie','yellow','palace',lines)
    for i in range(-23,24):
        for j in range(-11,12):
            a,d=23-abs(i),11-abs(j)
            if min(a,d)>1 and j and a!=5 and not (a==d and a<5):continue
            for y in range(94,105):
                q=b.get(x+i,y,c+j)
                if q in ('cut_sandstone','yellow_terracotta'):b.set(x+i,y,c+j,GREEN)
                elif q=='cut_sandstone_slab':b.set(x+i,y,c+j,'dark_prismarine_slab')


def _yichun_rise(b,x,c):
    """两列八级地板梯。下层侧路从较高梯段下面过，上层侧门在梯口南边。"""
    for i in (16,17):
        for k in range(8):
            j=c-5+k
            b.fill(x+i,74+k,j,x+i,76+k,j,'air')
            b.set(x+i,73+k,j,'spruce_stairs[facing=south]')
            if k:b.set(x+i,72+k,j,'dark_oak_stairs[facing=north,half=top]')
    for i in (15,18):
        b.fill(x+i,81,c-2,x+i,81,c+2,'dark_oak_fence')
    b.fill(x+15,81,c-2,x+18,81,c-2,'dark_oak_fence')


def _yichun_cases(b,x,c):
    """楼下宝座、古董，楼上密列小龛。仅取陈列方式，器形、架位和像数均示意。"""
    for s in (-1,1):
        a=x+10*s
        # 北排架分高低格，桌面错层。格心留空，器物各落在实体承板上。
        for i in (-4,0,4):
            b.fill(a+i,73,c-6,a+i,77,c-6,'stripped_dark_oak_log')
        b.fill(a-4,78,c-6,a+4,78,c-6,OAK)
        b.fill(a-4,73,c-6,a+4,73,c-6,'mangrove_planks')
        for i,h in ((-2,76),(2,75)):
            k=a+s*i
            b.fill(k-1,h,c-6,k+1,h,c-6,OAK)
            b.set(k,74,c-6,'decorated_pot' if i<0 else 'cut_sandstone_slab')
            b.set(k,h+1,c-6,'flower_pot' if i<0 else 'decorated_pot')
            if i>0:b.set(k+s,h+1,c-6,'waxed_weathered_cut_copper_slab')
        # 柜侧挂灯只作游戏照明，悬在下层横梁下方。
        b.set(x+12*s,78,c-3,'lantern[hanging=true]')
        # 南面两案，收进槛窗下，东边让出梯口。
        for i in (-2,2):
            b.set(a+i,73,c+5,'dark_oak_fence')
        b.fill(a-3,74,c+5,a+3,74,c+5,OAK)
        b.set(a,75,c+5,'decorated_pot')
        b.set(a+2*s,75,c+5,'lantern')
        b.set(a-2*s,75,c+5,'polished_blackstone_slab')
    # 屏座与明间对正，北门从两侧过。中屏比侧扇多一格，屏脚内折。
    b.fill(x-3,73,c-5,x+3,73,c-2,'mangrove_planks')
    b.fill(x-2,73,c-4,x+2,73,c-2,OAK)
    for i in range(-3,4):
        j=c-5+int(abs(i)>1)
        h=78 if abs(i)<=1 else 77
        if abs(i)==1:b.fill(x+i,74,c-4,x+i,77,c-4,'stripped_dark_oak_log')
        b.fill(x+i,74,j,x+i,h,j,'stripped_dark_oak_log' if i%2 else RED)
        if not i%2:b.fill(x+i,75,j,x+i,h-1,j,'chiseled_sandstone')
        b.set(x+i,h,j,'dark_oak_slab')
    b.fill(x-1,74,c-3,x+1,74,c-3,'dark_oak_stairs[facing=north]')
    for i in (-2,2):
        b.set(x+i,74,c-3,'mangrove_planks')
        b.set(x+i,74,c-2,'mangrove_slab')
    b.fill(x-1,73,c-1,x+1,73,c-1,'dark_oak_slab')
    # 佛楼北排架每架三列两层，梯旁不挂龛。只表示陈列方式，不按金块计尊数。
    for i,j,dx,dz in ((-14,-6,1,0),(-7,-6,1,0),(8,-6,1,0)):
        def put(k,y,r,state):
            b.set(x+i+dx*k+dz*r,81+y,c+j+dz*k+dx*r,state)
        for k in range(-3,4):
            for r in (0,1,2):put(k,0,r,'cut_sandstone')
            for h in range(1,6):put(k,h,0,RED)
            for r in (0,1):put(k,6,r,'dark_oak_slab')
            if abs(k)==3:
                for h in range(1,6):put(k,h,1,'stripped_mangrove_log')
            else:
                for h in (1,3):put(k,h,1,OAK)
                put(k,5,1,GREEN if k%2 else 'chiseled_sandstone')
                if k%2==0:
                    for h in (2,4):
                        put(k,h,1,GOLD)
                        put(k,h,0,'yellow_terracotta')
            if abs(k)==2:put(k,1,2,'lantern')


    # 原西折架横断明间。把转角架缩为侧门两旁各一座，留通往翡翠楼的通廊。
    for s in (-1,1):
        z=c+4*s
        b.fill(x-18,81,z-1,x-17,81,z+1,'cut_sandstone')
        b.fill(x-18,82,z-1,x-18,86,z+1,RED)
        for u in (-1,1):
            b.fill(x-17,82,z+u,x-17,86,z+u,'stripped_mangrove_log')
        for h in (82,84):
            b.set(x-17,h,z,OAK)
            b.set(x-17,h+1,z,GOLD)
        b.set(x-17,86,z,'chiseled_sandstone')
        b.fill(x-18,87,z-1,x-17,87,z+1,'dark_oak_slab')


def _yichun(b,x,c):
    """仅宜春殿改按五间量柱。东西翼、迎薰亭和北台六楼沿用原轴线。"""
    lines=(-19,-12,-4,4,12,19)
    _yichun_stone(b,x,c)
    _yichun_shell(b,x,c,lines)
    _yichun_roof(b,x,c,lines)
    _yichun_landing(b,x,c)
    _yichun_brackets(b,x,c,lines)
    _yichun_cases(b,x,c)
    _yichun_rise(b,x,c)
    _tablet(b,x,77,c+10,'宜春殿')
    _tablet(b,x,85,c+10,'方壺勝境')


def _side_aisles(b,x,c,f,d,offset=0):
    """042-2 五间正身外另有周廊。两山留三格，梯仍在正身东侧。"""
    for s in (-1,1):
        a=x+22*s
        b.fill(x+20*s,76 if f>72 else 71,c-d,a,f-1,c+d,'quartz_bricks')
        b.fill(x+20*s,f+7,c-d,a,f+7,c+d,'spruce_planks')
        for h in (f,f+8):
            b.fill(a,h+6,c-d,a,h+6,c+d,'stripped_mangrove_log[axis=z]')
            # 图117两中楼所示山面落柱各有对应进深。哕鸾殿接廊在中，琼华楼接在南端。
            b.fill(a,h,c-d+1,a,h,c+d-1,'mangrove_fence')
            for j in ((-d,-8,-4,8,d) if offset else (-d,-8,-2,2,8,d)):
                b.fill(a,h,c+j,a,h+4,c+j,RED)
                b.fill(a,h+5,c+j,x+19*s,h+5,c+j,'stripped_mangrove_log[axis=x]')
                b.set(a,h+5,c+j,GREEN)
        # 楼上偏南收口。两端留檐柱，楼下没有横廊出入口。
        if offset:
            b.fill(x+19*s,f+8,c+9,a,f+11,c+10,'air')
        else:
            b.fill(x+20*s,f+8,c-1,a,f+11,c+1,'air')


def _welcome(b,x,z):
    """迎薰亭。042-2 十四尺明间、四尺廊、二十二尺通方，四面设蹬。"""
    # 台高二尺。踏跺对着四面柱间，内圈无横栏，侧蹬可从亭中相望。
    b.fill(x-8,71,z-8,x+8,71,z+8,'quartz_bricks')
    b.fill(x-8,72,z-8,x+8,72,z+8,WHITE)
    b.fill(x-6,72,z-6,x+6,72,z+6,'polished_diorite')
    b.fill(x-4,72,z-4,x+4,72,z+4,SILL)
    for dx,dz,face in ((1,0,'west'),(-1,0,'east'),(0,-1,'south'),(0,1,'north')):
        for i in range(-4,5):
            for j in (9,10):
                X,Z=x+j*dx+i*dz,z+j*dz+i*dx
                b.fill(X,71,Z,X,81-j,Z,'quartz_bricks')
                m='quartz_stairs[facing=%s]'%face if abs(i)<4 else WHITE
                b.set(X,81-j,Z,m)
                if abs(i)==4:b.set(X,82-j,Z,'quartz_slab')
    # 角部内外成组，内外柱轴各跨十格、十四格。四隅各四柱，北面按座屏收后檐。
    for s in (-1,1):
        for t in (-1,1):
            for i in (5,7):
                for j in (5,7):
                    X,Z=x+i*s,z+j*t
                    b.set(X,73,Z,'chiseled_quartz_block')
                    b.fill(X,74,Z,X,79,Z,'stripped_mangrove_log')
            b.fill(x+5*s,80,z+5*t,x+5*s,84,z+5*t,RED)
    for r,y in ((7,78),(5,83)):
        for i in range(-r,r+1):
            for s in (-1,1):
                for dx,dz in ((0,s),(s,0)):
                    X,Z=x+r*dx+i*abs(dz),z+r*dz+i*abs(dx)
                    # 画中青地额枋、红垫板与间列斗栱。构架以柱为界，攒数推定。
                    b.set(X,y,Z,'blue_terracotta' if abs(i)%4 else GREEN)
                    b.set(X,y+1,Z,'prismarine_bricks' if i%2 else 'red_terracotta')
                    if i%2:
                        b.set(X+dx,y+1,Z+dz,'chiseled_sandstone' if abs(i)==r else GREEN)
                        b.set(X+dx,y+2,Z+dz,'cut_sandstone')
                    elif abs(i)<r:
                        b.set(X,y+2,Z,'warped_planks')
    # 明间上方两组交梁，角梁从内檐挑到下层檐口。
    for i in (-5,5):
        b.fill(x-9,80,z+i,x+9,80,z+i,'dark_oak_log[axis=x]')
        b.fill(x+i,80,z-9,x+i,80,z+9,'dark_oak_log[axis=z]')
        b.fill(x-6,84,z+i,x+6,84,z+i,'dark_oak_log[axis=x]')
        b.fill(x+i,84,z-6,x+i,84,z+6,'dark_oak_log[axis=z]')
    for s in (-1,1):
        for i in range(-4,5):
            for X,Z in ((x+i,z+s*5),(x+s*5,z+i)):
                b.fill(X,81,Z,X,82,Z,'mangrove_fence' if i%2 else RED)
    # 下檐环坡，内柱升上檐，正中攒尖，夹层不另铺楼板。
    for radius,lo,heights in ((10,6,(80,80,81,81,82)),(8,0,(85,85,86,86,87,88,89,90,91))):
        for i in range(-radius,radius+1):
            for j in range(-radius,radius+1):
                r=max(abs(i),abs(j))
                if r<lo:continue
                d=radius-r
                near=min(abs(i),abs(j))
                y=heights[d]+int(near>=radius-1)
                X,Z=x+i,z+j
                hip=near==r
                b.set(X,y-1,Z,'dark_prismarine_slab[type=top]' if d==0 else 'spruce_planks')
                b.set(X,y,Z,'yellow_terracotta' if hip else 'cut_sandstone')
                if hip or (d in (1,3) and near<r-1):
                    b.set(X,y+1,Z,'cut_sandstone_slab')
                if hip and d==0:
                    b.set(X,y+1,Z,'chiseled_sandstone')
                    b.set(X,y+2,Z,'cut_sandstone_slab')
    b.set(x,91,z,'chiseled_sandstone')
    b.set(x,92,z,'gold_block')
    b.set(x,93,z,'cut_sandstone_slab')
    # 亭内宝座居中朝南。绢本两旁蓝屏，留出屏侧通路。铜鹿、铜鹤另立台上。
    for s in (-1,1):
        X=x+4*s
        b.fill(X,73,z-5,X,77,z-5,'blue_terracotta')
        b.set(X,73,z-5,'mangrove_planks')
        b.set(X,77,z-5,'cut_sandstone')
        b.fill(x+5*s,78,z-5,x+5*s,78,z+5,'dark_oak_log[axis=z]')
    b.fill(x-1,73,z-4,x+1,73,z-3,'dark_oak_planks')
    b.fill(x-1,74,z-4,x+1,75,z-4,'mangrove_planks')
    b.set(x,75,z-4,'chiseled_sandstone')
    b.fill(x-1,74,z-3,x+1,74,z-3,'smooth_sandstone_slab')
    b.fill(x-1,73,z-2,x+1,73,z-2,'dark_oak_slab')
    b.fill(x-5,78,z-5,x+5,78,z-5,'blue_terracotta')
    b.fill(x,80,z,x,83,z,'chain[axis=y]')
    b.set(x,79,z,'lantern[hanging=true]')
    b.fill(x-5,84,z,x+5,84,z,'dark_oak_log[axis=x]')
    _tablet(b,x,78,z+7,'迎薰亭')


def _jetty(b,x,z):
    """042-2 水台，北面二鹤，南面二鹿。南三蹬中宽旁窄。"""
    # 四边分间石栏。望柱拔高，栏身留低，用露出的柱头表达高差。
    for s in (-1,1):
        for k in (-1,1):
            for i in range(5,27):
                a=x+s*i
                c=z+k*15
                if k>0 and abs(i-16)<=3:
                    continue
                if i in (9,14,22,26) or (k<0 and i in (5,18)) or (k>0 and i==24):
                    b.fill(a,71,c,a,72,c,'quartz_pillar')
                    b.set(a,73,c,'quartz_slab')
                else:
                    b.set(a,71,c,'diorite_wall')
                    b.set(a,72,c,'air')
            for i in range(4,16):
                a=x+s*26
                c=z+k*i
                if i in (4,8,12,15):
                    b.fill(a,71,c,a,72,c,'quartz_pillar')
                    b.set(a,73,c,'quartz_slab')
                else:
                    b.set(a,71,c,'diorite_wall')
                    b.set(a,72,c,'air')
        # 石座位置取图 66 西侧两个小矩形，以绢本东侧实物配对。
        _bronze_crane(b,x+22*s,71,z-11,s)
        _bronze_deer(b,x+23*s,71,z+10,s)
        # 石栏内沿收边，沿长边留出看水的通道。
        b.fill(x+25*s,70,z-14,x+25*s,70,z+14,'polished_diorite')
        for k in (-1,1):
            b.fill(x+5*s,70,z+14*k,x+24*s,70,z+14*k,'polished_diorite')
    # 图66右下小样。上枋下收，枭混与底枋分开，保留中央束腰凹槽。
    # 南面三放蹬，余四段各两颗挑头，侧面两段亦然。栏口不落在踏跺内。
    for dx,dz,edge,half,spouts,gaps,face in (
            (0,1,15,26,(6,11,22,25),(0,16),'north'),
            (1,0,26,15,(7,12),(0,),'west'),
            (-1,0,26,15,(7,12),(0,),'east')):
        for k in range(-half,half+1):
            if any(abs(abs(k)-g)<=(4 if dz and not g else 3) for g in gaps):continue
            X,Z=x+dx*edge+k*dz,z+dz*edge+k*abs(dx)
            if abs(k)<half:
                b.set(X,67,Z,'smooth_quartz_stairs[facing='+face+']')
                b.set(X,69,Z,'quartz_stairs[facing='+face+',half=top]')
                b.set(X-dx,68,Z-dz,'polished_diorite')
            else:
                b.fill(X,67,Z,X,69,Z,'quartz_pillar')
            if abs(k) in spouts:
                b.set(X,69,Z,'chiseled_quartz_block')
                b.set(X+dx,69,Z+dz,'quartz_stairs[facing='+face+',half=top]')
                b.set(X+2*dx,69,Z+2*dz,'quartz_slab[type=top]')
            if b.get(X,71,Z)=='diorite_wall':
                b.set(X,71,Z,'quartz_bricks')
                b.set(X,72,Z,'smooth_quartz_slab')
        for g in gaps:
            for s in (-1,1):
                for side in ((-1,1) if g else (1,)):
                    k=side*g+(5 if dz and not g else 4)*s
                    X,Z=x+dx*edge+k*dz,z+dz*edge+k*abs(dx)
                    b.fill(X,71,Z,X,72,Z,'quartz_pillar')
                    b.set(X,73,Z,'quartz_slab')
    # 两坊宽二十尺，柱足外包十三格。台北口两侧望柱与桥栏对齐。
    b.fill(x-5,71,z-15,x+5,73,z-15,'air')
    for s in (-1,1):
        b.fill(x+s*6,71,z-15,x+s*6,72,z-15,'quartz_pillar')
        b.set(x+s*6,73,z-15,'quartz_slab')
    # 图66台宽约743像素，三蹬宽约100、126、94。两侧轴离中约220和225。
    for dx,dz,off in ((0,1,-16),(0,1,0),(0,1,16),(-1,0,0),(1,0,0)):
        a,c=x+off+26*dx,z+15*dz
        direction='north' if dz else ('west' if dx>0 else 'east')
        half=4 if dz and not off else 3
        for k in range(-half,half+1):
            # 中蹬净通七格，旁蹬五格。
            p,q=a+dz*k,c+dx*k
            b.fill(p,71,q,p,73,q,'air')
            for j in range(5):
                u,v=p+dx*(j+1),q+dz*(j+1)
                y=70-j
                b.fill(u,61 if dx else 62,v,u,65,v,WHITE if dz and not off and abs(k)<3 else STONE)
                b.fill(u,66,v,u,y,v,'quartz_bricks' if dx else WHITE)
                if abs(k)<half:
                    b.set(u,y,v,f'quartz_stairs[facing={direction}]')
                else:
                    b.set(u,y,v,'polished_diorite')
                    if j in (0,4):
                        b.set(u,y+1,v,'quartz_pillar')
                        b.set(u,y+2,v,'quartz_slab')
                    else:
                        b.set(u,y+1,v,'diorite_wall')


def _qionghua_openings(b,x,c,f):
    """042-2 红柱绿装，正面明间隔扇，次间支摘窗。支开状态为展示选择。"""
    for floor in (f,f+8):
        for s in (-1,1):
            # 正门两边各一扇折进，门中留五格。楣下嵌绦环板和格心。
            a=x+3*s
            b.fill(a,floor,c+7,a,floor+1,c+8,'warped_planks')
            b.fill(a,floor+2,c+7,a,floor+3,c+8,'warped_fence')
            b.fill(a,floor+4,c+7,a,floor+4,c+8,GREEN)
            for off in (6,7,9,10,11):
                a=x+s*off
                # 下扇保持纸面，外支上扇透光。方块按开扇上缘与外挑一格概括。
                b.set(a,floor+2,c+8,'white_stained_glass_pane')
                b.set(a,floor+3,c+8,'air')
                b.set(a,floor+4,c+8,'warped_planks')
                b.set(a,floor+3,c+9,'warped_trapdoor[facing=south,half=top]')
            for off in (6,8,11):
                a=x+off*s
                if off==8:
                    b.fill(a,floor+1,c+8,a,floor+4,c+8,'warped_planks')
                b.set(a,floor+3,c+9,'warped_stairs[half=top,facing=north]')
                b.set(a,floor+4,c+9,GREEN)
            # 当心东山楼梯及两层斜廊洞口，最外两间保持关闭。
    # 042-2 楼北另有窄台，三面边线各有一段加厚。
    # 台深取本地平面已有十一格。北端临水，栏连续，侧面留通路。
    _rail(b,x-22,c-22,x+22,c-22,76,True)
    for s in (-1,1):
        a=x+22*s
        _rail(b,a,c-22,a,c-18,76,True)
        _rail(b,a,c-14,a,c-11,76,True)
        b.fill(x+4*s,75,c-21,x+4*s,75,c-12,'polished_diorite')


def _wing_base(b,x,c):
    """水楼外石台不挪。层间改作木平座，东西各有一级接上下层露道。"""
    b.fill(x-8,71,c-11,x+8,71,c+11,WHITE)
    b.fill(x-7,71,c-10,x+7,71,c+10,'polished_diorite')
    b.fill(x-4,71,c-6,x+4,71,c+6,SILL)
    b.fill(x-8,79,c-11,x+8,79,c+11,'smooth_sandstone')
    b.fill(x-7,79,c-10,x+7,79,c+10,'spruce_planks')
    for s in (-1,1):
        # 老台口朝南北空悬，连廊在东西。照绢本收回临水的石栏。
        _rail(b,x-4,c+s*16,x+4,c+s*16,71,True)
        b.fill(x-8,80,c+s*11,x+8,80,c+s*11,'mangrove_fence')
        for i in (-8,-5,0,5,8):
            b.set(x+i,80,c+s*11,'stripped_mangrove_log')
        face='west' if s>0 else 'east'
        a=x+s*8
        b.fill(a+s,71,c-2,a+s,71,c+2,f'quartz_stairs[facing={face}]')
        b.fill(a+s,79,c-2,a+s,79,c+2,f'spruce_stairs[facing={face}]')
        for t in (-1,1):
            b.fill(a,80,c+t*3,a,80,c+t*10,'mangrove_fence')
            for j in (3,7,10):
                b.set(a,80,c+t*j,'stripped_mangrove_log')
            b.set(a+s,79,c+t*3,'stripped_mangrove_log')
            b.set(a+s,80,c+t*3,'mangrove_fence')
            # 柱外平座边梁。柱脚线与明间两侧的廊栏正对。
            b.fill(a,78,c+t*3,a,78,c+t*11,'stripped_mangrove_log[axis=z]')
        b.fill(x-8,78,c+s*11,x+8,78,c+s*11,'stripped_mangrove_log[axis=x]')


def _wing_joinery(b,x,c,f):
    """042-2 两翼明间贯通，两边次间支摘窗。南山面依绢本分扇，按图66作可支摘式。"""
    # 琼华楼前注红柱绿装。两翼只在门窗活动扇及槛上借其绿，颜色为类推。
    for s in (-1,1):
        a=x+5*s
        # 进门留三格，隔扇的两扇向内收折，台面到台上不设门槛。
        for t in (-1,1):
            j=c+2*t
            fold=a-s if t==1 else a
            b.fill(a,f,j,fold,f+1,j,'mangrove_planks')
            b.fill(a,f+2,j,fold,f+3,j,'warped_fence')
            b.fill(a,f+4,j,fold,f+4,j,'stripped_warped_stem[axis=x]')
            j=c+5*t
            b.fill(a,f,j-1,a,f,j+1,'mangrove_planks')
            b.fill(a,f+1,j-1,a,f+1,j+1,'warped_planks')
            b.fill(a,f+2,j-1,a,f+3,j+1,'white_stained_glass_pane')
            b.fill(a,f+4,j-1,a,f+4,j+1,'warped_fence')
            if t>0:
                # 向南的次间支起上扇，打开老稿封闭的临水视线。
                b.fill(a,f+3,j-1,a,f+3,j+1,'air')
                b.fill(a,f+4,j-1,a,f+4,j+1,'warped_planks')
                face='west' if s>0 else 'east'
                for off in (-1,1):
                    b.set(a,f+3,j+off,'stripped_mangrove_log')
                    b.set(a+s,f+3,j+off,f'warped_stairs[facing={face},half=top]')
                b.set(a+s,f+3,j,f'warped_trapdoor[facing={face},half=top]')
        # 山墙下收回三格，南北两面外柱之间可绕行。
        j=c+7*s
        b.fill(x-4,f,j,x+4,f+1,j,'mangrove_planks')
        b.fill(x-4,f+2,j,x+4,f+3,j,'white_stained_glass_pane')
        b.fill(x-4,f+4,j,x+4,f+4,j,'warped_fence')
        for i in (-3,0,3):
            b.fill(x+i,f+1,j,x+i,f+4,j,'stripped_mangrove_log')
        if s>0:
            # 两层六扇。中四扇摘下下扇，支起上扇，靠边两扇下留槛。
            # 只示开合的一种状态，未据此改动柱网或北次间的梯位。
            for i in (-4,-2,-1,1,2,4):
                end=abs(i)==4
                b.set(x+i,f,j,'warped_planks')
                if end and f==72:
                    b.set(x+i,f+1,j,'warped_planks')
                    continue
                b.fill(x+i,f+2 if end else f+1,j,x+i,f+3,j,'air')
                if end:b.set(x+i,f+1,j,'warped_slab')
                b.set(x+i,f+4,j,'warped_planks')
                b.set(x+i,f+4,j+1,'warped_trapdoor[facing=south,half=top]')
            for i in (-3,0,3):
                b.set(x+i,f+4,j+1,'warped_stairs[facing=north,half=top]')


def _wing_frame(b,x,c):
    """南北间距3、4、6、4、3，东西两檐都出廊。"""
    join='stripped_mangrove_log'
    axes=(-10,-7,-3,3,7,10)
    for f in (72,80):
        _wing_joinery(b,x,c,f)
        for i in (-7,-5,5,7):
            a=x+i
            b.fill(a,f+5,c-10,a,f+5,c+10,'cyan_terracotta')
            b.fill(a,f+6,c-11,a,f+6,c+11,join+'[axis=z]')
            for j in axes:
                b.fill(a,f,c+j,a,f+4,c+j,RED)
                if f==72:b.set(a,f,c+j,WHITE)
                b.set(a,f+5,c+j,GREEN)
        for j in axes:
            b.fill(x-8,f+6,c+j,x+8,f+6,c+j,join+'[axis=x]')
            if abs(j)>=7:
                b.fill(x-4,f+5,c+j,x+4,f+5,c+j,GREEN)
                for i in (-4,4):b.set(x+i,f+5,c+j,'blue_terracotta')
            if abs(j)==10:
                b.set(x,f+5,c+j,'chiseled_sandstone')
                b.set(x,f+4,c+j,'lantern[hanging=true]')
            for s in (-1,1):
                face='west' if s>0 else 'east'
                b.set(x+8*s,f+5,c+j,f'mangrove_stairs[facing={face},half=top]')
                if f==80:
                    b.set(x+9*s,f+6,c+j,GREEN)
        for s in (-1,1):
            face='north' if s>0 else 'south'
            for i in (-7,-5,5,7):
                b.set(x+i,f+5,c+11*s,f'mangrove_stairs[facing={face},half=top]')
                if f==80:
                    b.fill(x+i-1,86,c+12*s,x+i+1,86,c+12*s,GREEN)
            if f==80:
                b.fill(x-9,86,c+s*12,x+9,86,c+s*12,join+'[axis=x]')
                b.fill(x+s*9,86,c-11,x+s*9,86,c+11,join+'[axis=z]')


def _wing_stair(b,x,c,side):
    """梯向属推定。北次间留双股直梯，内口偏向宜春殿，两层明间始终相通。"""
    face='east' if side==1 else 'west'
    back='west' if side==1 else 'east'
    for i in range(8):
        a=x+(i-4)*side
        y=72+i
        for j in (-5,-4):
            b.set(a,y,c+j,f'spruce_stairs[facing={face}]')
            if i:b.set(a,y-1,c+j,f'dark_oak_stairs[facing={back},half=top]')
            if i>=4:
                b.fill(a,y+1,c+j,a,80,c+j,'air')
        if i>0:
            b.fill(a,72,c-3,a,73,c-3,'mangrove_planks')
            b.fill(a,74,c-3,a,76,c-3,'mangrove_fence')
            b.set(a,77,c-3,GREEN)
            if i%3==1:
                b.fill(a,72,c-3,a,76,c-3,'stripped_mangrove_log')
    # 内侧北次间保留支窗。原梯首贴窗，侧向跨入有一整格高差。
    # 首级朝北起步，转台从两股直梯下沿挑出。上下转身都在室内，不开外廊门。
    a=x-4*side
    b.set(a,72,c-3,'spruce_stairs[facing=north]')
    b.fill(a,72,c-5,a,72,c-4,'spruce_planks')
    # 梯洞勿落在外廊。人自内侧登楼，梯顶折向南回到楼上。
    for j in (-6,-3):
        b.fill(x-side,80,c+j,x+3*side,80,c+j,'mangrove_fence')
        for i in (-1,3):b.set(x+i*side,80,c+j,'stripped_mangrove_log')
    b.fill(x-side,80,c-5,x-side,80,c-4,'mangrove_fence')


def _wing_roof(b,x,c):
    """绢本第二十九景、图118。山花临池，单道檐，檐下可见两层柱列与平座。"""
    from timber import _Frame, _roof
    _roof(_Frame(b,x,c,'e'),87,21,15,3,'xie','green','palace',(-10,-7,-3,3,7,10))
    # 卷44青绿瓦面配黄边。两楼晚期瓦色无专条，取早画相合部分。
    for i in range(-10,11):
        for j in range(-13,14):
            a,d=10-abs(i),13-abs(j)
            if min(a,d)>1 and i and d!=4 and not (a==d and d<=4):continue
            for y in range(87,97):
                q=b.get(x+i,y,c+j)
                if not q:continue
                if q in ('dark_prismarine','prismarine_bricks'):
                    b.set(x+i,y,c+j,'yellow_terracotta' if d==4 or not i else 'cut_sandstone')
                elif q.startswith('dark_prismarine_slab') or q.startswith('dark_prismarine_stairs'):
                    b.set(x+i,y,c+j,q.replace('dark_prismarine','sandstone'))
    for s in (-1,1):
        j=c+s*9
        for i in range(-6,7):
            # 依原屋面已有的山墙内填板收边，保留坡上的瓦与看博脊。
            for y in range(87,94):
                if b.get(x+i,y,j)=='white_terracotta':
                    b.set(x+i,y,j,'mangrove_planks' if abs(i)%3 else 'red_terracotta')
        b.fill(x-5,87,c+10*s,x+5,87,c+10*s,GREEN)
        b.fill(x-4,88,c+10*s,x+4,88,c+10*s,'stripped_mangrove_log[axis=x]')
    # 槅顶的井字天花承接横枋。下层可见主梁，保留北次间的梯井。
    b.fill(x-4,87,c-6,x+4,87,c+6,'spruce_planks')
    for i in (-4,-2,2,4):
        b.fill(x+i,86,c-6,x+i,86,c+6,'stripped_dark_oak_log[axis=z]')
    for j in (-6,-3,0,3,6):
        b.fill(x-4,86,c+j,x+4,86,c+j,'stripped_mangrove_log[axis=x]')


def _shore_wing(b,x,c,side):
    """西翡翠、东碧云。沿横廊登楼，与宜春殿之间上下均可通。"""
    _wing_base(b,x,c)
    _wing_frame(b,x,c)
    _wing_stair(b,x,c,side)
    _wing_roof(b,x,c)
    # 南次间收拢成临水窗间。只做固定木坐槛和槛边格罩，位置及形式推定。
    for f in (72,80):
        for s in (-1,1):
            b.fill(x+3*s,f,c+3,x+3*s,f+4,c+3,'stripped_mangrove_log')
            b.fill(x+2*s,f+4,c+3,x+4*s,f+4,c+3,'mangrove_fence')
            b.set(x+2*s,f+3,c+3,'dark_oak_stairs[facing='+('east' if s>0 else 'west')+',half=top]')
            b.fill(x+4*s,f,c+3,x+4*s,f+3,c+3,'mangrove_fence')
            b.fill(x+4*s,f,c+4,x+4*s,f,c+6,'dark_oak_slab')
            b.set(x+3*s,f,c+6,'stripped_dark_oak_log')
            b.set(x+3*s,f+1,c+6,'mangrove_fence')
        b.fill(x-2,f,c+6,x+2,f,c+6,'dark_oak_slab')
        b.fill(x-4,f+5,c+3,x+4,f+5,c+3,'stripped_mangrove_log[axis=x]')
        b.fill(x-2,f+4,c+3,x+2,f+4,c+3,GREEN)


def _wing_arch(b,x,c,s):
    """图118和绢本29。石券靠近正殿，外侧石枋下保留既有水口。"""
    for i in range(27,40):
        a=x+s*i
        u=abs(i-31)
        # 借原有的第28、34、40格石柱脚承券。水面上两格一律不收窄。
        if u>2:
            b.fill(a,68,c-3,a,69,c+3,'quartz_bricks')
        elif u==2:
            face='east' if (i-31)*s>0 else 'west'
            b.fill(a,68,c-3,a,68,c+3,f'quartz_stairs[facing={face},half=top]')
            b.fill(a,69,c-3,a,69,c+3,WHITE)
        else:
            b.fill(a,69,c-3,a,69,c+3,'polished_diorite' if u else 'quartz_slab[type=top]')
        for j in (-3,3):
            if i in (28,34):
                b.fill(a,68,c+j,a,69,c+j,'quartz_pillar')
            if i==31:b.set(a,70,c+j,'chiseled_quartz_block')





def _pond_south_court126(b):
    """天宇空明池西南岸。样1704与1203水口之东的小院，不接管界墙与水口。"""
    from timber import _Frame, _roof

    def row(x,z,axis,cols,depth,f,eave,back_view=False):
        # 以各向面院，落到现有干岸。开门、背窗与花格只表示使用做法。
        a=cols[-1]
        t=_Frame(b,x,z,axis)
        t.f(-a,68,-depth,a,f-1,depth,STONE)
        t.f(1-a,f-1,1-depth,a-1,f-1,depth-1,'spruce_planks')
        for u in (-a,a):
            t.f(u,f,-depth,u,eave-2,depth,'white_terracotta')
            t.f(u,f,-depth,u,f,depth,STONE)
            t.f(u,eave-1,-depth,u,eave-1,depth,t.beam('stripped_spruce_log',1))
        for v in (-depth,depth):
            t.f(-a,f,v,a,eave-2,v,'white_terracotta')
            t.f(-a,f,v,a,f,v,STONE)
            t.f(-a,eave-2,v,a,eave-2,v,t.beam('stripped_spruce_log'))
            t.f(-a,eave-1,v,a,eave-1,v,t.beam('stripped_dark_oak_log'))
            for u,r in zip(cols,cols[1:]):
                middle=(u+r)//2
                if v>0 and u<0<=r:
                    t.f(middle-1,f,v,middle+1,eave-3,v,'air')
                    t.f(middle-1,f-1,v+1,middle+1,f-1,v+1,t.stairs('stone_brick',2))
                    if f>70:
                        t.f(middle-1,f-2,v+1,middle+1,f-2,v+1,STONE)
                        t.f(middle-1,f-2,v+2,middle+1,f-2,v+2,t.stairs('stone_brick',2))
                elif v>0 or back_view:
                    span=2 if r-u>=6 else 1
                    t.f(middle-span,f+1,v,middle+span,eave-3,v,'spruce_fence')
                    t.f(middle-span,f,v,middle+span,f,v,'stripped_spruce_log')
                    if back_view and v<0:
                        t.f(middle-1,f+1,v,middle+1,eave-4,v,'air')
            for u in cols:
                t.s(u,f,v,SILL)
                t.f(u,f+1,v,u,eave-2,v,'stripped_dark_oak_log')
        for u in cols:
            t.f(u,eave-1,1-depth,u,eave-1,depth-1,t.beam('stripped_spruce_log',1))
        _roof(t,eave,2*a+1,2*depth+1,1,'juan','gray','service',cols)
        t.s(0,eave-2,0,'lantern[hanging=true]')
        if 0 not in cols:
            # 灯下方留净空，将挂灯木向左右伸至相邻两榀，三者同高相接。
            l=max(u for u in cols if u<0)
            r=min(u for u in cols if u>0)
            t.f(l+1,eave-1,0,r-1,eave-1,0,t.beam('stripped_spruce_log'))

    # 图90北排三格向池略出，两端小格退后。南横排居中，东西各有短纵房。
    row(3002,397,'s',(-9,-3,3,9),5,71,78,True)
    for x in (2986,3018):
        row(x,398,'s',(-6,0,6),4,70,76)
    row(3002,412,'n',(-8,-3,3,8),4,70,76)
    for x,face in ((2985,'e'),(3019,'w')):
        row(x,410,face,(-5,0,5),4,70,76)
    # 图上西南小格只取短房，西侧长界由总装处理。内外从南屋两旁隙地转入。
    row(2974,414,'n',(-4,0,4),3,70,75)
    wall(b,2970,69,395,2979,395,4,'white','gray')
    wall(b,2970,69,396,2970,410,4,'white','gray')
    wall(b,2981,69,403,2981,404,4,'white','gray')
    wall(b,3023,69,403,3023,404,4,'white','gray')
    wall(b,2981,69,416,2981,417,3,'white','gray')
    b.fill(2979,68,403,2980,68,418,'coarse_dirt')
    # 北屋阶下横穿庭心。左右从墙外已有横路入，留出边沟和东侧土山。
    for x in (2991,3013):
        b.fill(x-1,68,405,x+1,68,418,'andesite')
    b.fill(2990,68,405,3014,68,406,'coarse_dirt')
    b.fill(3001,68,405,3003,68,406,SILL)


def _yichun_court157(b,x,z,c):
    """方壶胜境。z 为后高台东西蹬中线，c 为宜春殿中线。"""
    # 042-2 后阶与两侧短蹬均在台外。沿旧束腰下缘收实石台南面，折回至两侧蹬脚。
    # 不延伸到北半临水面，不改石阶、台面、束腰凹线与四面围栏。
    b.fill(x-76,69,z+61,x+76,71,z+62,STONE)
    for s in (-1,1):
        a=x+76*s
        b.fill(a-s,69,z-4,a,71,z+60,STONE)
        b.fill(a,69,z-4,a,71,z+61,'polished_diorite')
        b.fill(a,69,z+62,a,73,z+62,WHITE)
    # 绢本东蹬上口见带瓦小门。以晚图双点定脚，借用原栏端柱础，敞扇沿里侧收。
    # 西阶仍按原图平面留口，未从对称关系补门顶。
    a=x+76
    for s in (-1,1):
        d=z+4*s
        b.fill(a,77,d,a,80,d,RED)
        b.fill(a-3,76,d,a-1,76,d,'mangrove_planks')
        b.fill(a-3,77,d,a-1,79,d,'mangrove_fence')
        b.fill(a-3,77,d,a-3,79,d,'stripped_mangrove_log')
        b.fill(a-3,80,d,a-1,80,d,'stripped_mangrove_log[axis=x]')
        b.set(a,80,d-s,'mangrove_stairs[facing=%s,half=top]'%('south' if s>0 else 'north'))
        b.fill(a-1,81,d,a+1,81,d,'chiseled_sandstone')
        b.set(a,82,d+s,'warped_planks')
    b.fill(a,81,z-3,a,81,z+3,'warped_planks')
    b.fill(a-1,82,z-4,a+1,82,z+4,'stripped_mangrove_log[axis=z]')
    b.fill(a,83,z-5,a,83,z+5,GREEN)
    b.fill(a,84,z-5,a,84,z+5,'dark_prismarine_slab')
    for s in (-1,1):
        face='west' if s>0 else 'east'
        b.fill(a+s,83,z-5,a+s,83,z+5,f'dark_prismarine_stairs[facing={face}]')
        b.fill(a+2*s,82,z-5,a+2*s,82,z+5,f'dark_prismarine_stairs[facing={face}]')
        for d in (z-5,z+5):
            b.set(a+2*s,83,d,'dark_prismarine_slab')
            b.set(a+s,82,d,'warped_planks')
    # 南面明间仍通，次间中格取支摘窗下扇摘下的状态。槛未落地，不增开门洞。
    for s in (-1,1):
        u=x+8*s
        b.fill(u-1,74,c+7,u+1,74,c+7,'mangrove_slab')
        b.fill(u-1,75,c+7,u+1,75,c+7,'air')
        b.fill(u-1,76,c+7,u+1,76,c+7,'mangrove_trapdoor[facing=south,half=top]')


def _fanghu_arcade_rails181(b,x,c):
    """图66西廊南面四柱三档。东廊据绢本相应的券上白栏，分档类推。"""
    # 券前两侧已有南伸的回栏。把它们的北端柱接起来，朱栏仍在里侧。
    # 一格挑沿在券顶以上，不把两道中望柱下续成水柱。
    z=c+4
    for s in (-1,1):
        a=x+33*s
        for d in (-7,7):
            # 既有端柱下，台基束腰在此内收半格，补齐与下盘相接的转角。
            # 端柱外侧临水，石脚朝台内。
            b.set(a+d,68,z,'quartz_stairs[facing='+('east' if d>0 else 'west')+',half=top]')
        for d in range(-6,7):
            u=a+d
            if abs(d)==2:
                b.set(u,69,z,'chiseled_quartz_block')
                b.set(u,69,z+1,'smooth_quartz_stairs[facing=north,half=top]')
                b.set(u,71,z,'quartz_pillar')
                b.set(u,72,z,'quartz_slab')
            else:
                b.set(u,69,z,'quartz_slab[type=top]')
                b.set(u,71,z,'diorite_wall')
            b.set(u,70,z,WHITE)


def _fanghu(b):
    # 方壶胜境北路 042-2。高台上两座中殿与四角楼，南三支出水。
    _land(b,839,391,877,422)
    _water(b,834,424,882,453)
    x,z=P(858,406)
    _dais(b,x,z,76,62,75,68)
    _court_floor(b,x,z)
    for s in (-1,1):
        # 042-2 在两边栏杆中部断开。七格净宽对齐顶栏，束边接石脚。
        # 草坡侧只有一小块承阶石，不把西岸至涌金桥一带全铺成石路。
        b.fill(x+86*s,68,z-5,x+84*s,68,z+5,'polished_diorite')
        b.fill(x+85*s,68,z-3,x+84*s,68,z+3,'andesite')
        for j in range(7):
            a=x+(77+j)*s
            b.fill(a,69,z-5,a,75-j,z+5,'polished_diorite')
            d='west' if s>0 else 'east'
            b.fill(a,75-j,z-3,a,75-j,z+3,f'quartz_stairs[facing={d}]')
            for side in (-1,1):
                c=z+side*4
                b.set(a,76-j,c,'quartz_slab')
                b.set(a,76-j,c+side,'diorite_wall')
                if j in (0,6):
                    b.set(a,76-j,c+side,'quartz_pillar')
                    b.set(a,77-j,c+side,'quartz_slab')
        for v in (398.25,412.25):
            _hall(b,858+s*12.5,v,23,13,3,'palace','xie','green',
                  levels=2,y=76,h=8,interior=False,overhang=3)
            _border(b,x+s*50,P(858,v)[1],92,23,13,'cut_sandstone')
            # 西楼东山墙内是折梯。两层入口略偏南，保留梯口和转台。
            # 各楼沿用本楼原内梯，不再另开第二个梯洞。
            a=x+s*50
            c=P(858,v)[1]
            _apron(b,a,c,11,6,77,GREEN,'cut_sandstone')
            _fanghu_corner(b,a,c,s,v==398.25)
    for v,tile,trim in ((396,'yellow',GREEN),(412.25,'blue','prismarine_bricks')):
        _,c=P(858,v)
        # 表三台高二尺四寸、二尺五寸。两层同时落位，保留明间及东梢间内梯。
        f=78
        # 卷5图119及卷152页124见上檐两侧山花。黄心绿边与全釉青瓦仍依042-2。
        _hall(b,858,v,39,23,5,'temple','xie',tile,levels=2,y=76,base=f-76,h=8,
              overhang=5,interior=False)
        if v==396:
            # 042-2 琼华楼旁注“红柱绿装”。仅改装修格心和槛框，保留红色柱网。
            for i in range(-18,19):
                for j in (-11,8):
                    for h in (*range(f,f+5),*range(f+8,f+13)):
                        state=b.get(x+i,h,c+j)
                        if state in ('mangrove_planks','mangrove_fence'):
                            b.set(x+i,h,c+j,GREEN if state=='mangrove_planks' else 'warped_fence')
        _border(b,x,c,f+15,43,27,trim)
        _apron(b,x,c,22,11,f,'cut_sandstone' if v==396 else 'warped_planks',trim)
        # 瓊華樓接廊位于南檐一端，前殿接廊对正山墙中间。
        offset=9 if v==396 else 0
        _side_aisles(b,x,c,f,11,offset)
        for s in (-1,1):
            # 东内梯避开最后一级，琼华楼南廊从正身与檐柱之间直出。
            dz=1 if s==1 and not offset else offset
            if offset:
                b.fill(x+s*19,f+8,c+9,x+s*16,f+11,c+10,'air')
            else:
                b.fill(x+s*19,f+8,c+dz-1,x+s*16,f+11,c+dz+1,'air')
        # 主楼二层两端隔扇。据旧绘取闭扇状态，底层仍可穿行。
        _fanghu_sash(b,x,c+8,f+8,v==396)
        _devotions(b,x,f+8,c-8,'qionghua' if v==396 else 'huiluan')
        if v==396:
            _qionghua_openings(b,x,c,f)
            _devotions(b,x,f,c-8,'qionghua')
            # 卷152页124琼华楼有休息用床。缩作西边一座木榻，留出朝北望龛的正面。
            b.fill(x-15,f,c+2,x-10,f,c+4,'dark_oak_planks')
            b.fill(x-15,f+1,c+2,x-10,f+1,c+4,'red_carpet')
            for i in (-16,-9):
                b.fill(x+i,f,c+2,x+i,f+1,c+4,'mangrove_planks')
                b.fill(x+i,f+2,c+2,x+i,f+3,c+4,'mangrove_fence')
                b.fill(x+i,f+4,c+2,x+i,f+4,c+4,'dark_oak_log[axis=z]')
            b.fill(x-16,f,c+5,x-9,f+3,c+5,'mangrove_fence')
            b.fill(x-16,f+4,c+5,x-9,f+4,c+5,'dark_oak_log[axis=x]')
            b.fill(x-15,f+4,c+2,x-10,f+4,c+4,'dark_oak_slab')
            b.fill(x-15,f+1,c+2,x-15,f+1,c+4,'smooth_sandstone_slab')
        else:
            _alcove(b,x-12,f,c-4)
            # 卧榻旁原几面是悬置上半砖。两端折足下落至殿砖，仍为示意，不增陈设。
            for u,side in ((-13,'west'),(-11,'east')):
                b.set(x+u,f,c-2,f'dark_oak_stairs[facing={side},half=top]')
            # 哕鸾殿下层寝居。座后折屏，西侧格扇内另置榻，楼上才是佛堂。
            b.fill(x-3,f,c-7,x+3,f,c-4,'dark_oak_planks')
            b.fill(x-2,f+1,c-7,x+2,f+4,c-7,'mangrove_planks')
            b.fill(x-1,f+2,c-7,x+1,f+3,c-7,'smooth_sandstone')
            b.fill(x-1,f+1,c-6,x+1,f+1,c-6,'mangrove_stairs[facing=north]')
            b.fill(x-1,f,c-3,x+1,f,c-3,'dark_oak_slab')
            for s in (-1,1):
                b.fill(x+3*s,f+1,c-7,x+3*s,f+3,c-6,'mangrove_fence')
                b.set(x+2*s,f+1,c-4,'lantern')
        _fanghu_north_eaves(b,x,c,v==396)
    _fanghu_spine(b,x,z-3)
    for s in (-1,1):
        _fanghu_long_walk(b,x+s*50,z-3)
        for c in (z-31,z+25):
            _fanghu_flying_walk(b,x,c,s)
    # 石台南侧明间石阶与两边短蹬。
    b.fill(x-6,76,z+62,x+6,77,z+62,'air')
    a,c=P(858,427)
    _yichun_back_steps(b,x,c)
    _dais(b,a,c,26,15)
    b.fill(x-6,69,z+68,x+6,70,c-15,WHITE)
    b.fill(x-6,71,c-15,x+6,72,c-15,'air')
    # 042-2 西楼与宜春殿之间，廊北仅此一方标出「水池」，不镜补东边。
    b.water(x-38,c-12,x-28,c-6)
    for s in (-1,1):
        _fanghu_gallery(b,x,c,s)
        _dais(b,x+51*s,c,11,16)
        _terrace_walk(b,x+59*s,c,x+83*s,c)
        _terrace_walk(b,x+80*s,c-3,x+80*s,c+21)
        for y in (71,79):
            b.fill(x+76*s,y,c-2,x+82*s,y+3,c+2,'air')
        _wing_arch(b,x,c,s)
        _shore_wing(b,x+51*s,c,s)
        _fanghu_wing_panels(b,x+51*s,c)
        # 两翼十字形台座，平面与中央矩形台分离。
        X=x+80*s
        Z=c+32
        _cross_ting(b,X,Z)
        # 上层露道在十字亭北檐前止，下层通亭。收口设横栏。
        b.fill(X-3,79,c+19,X+3,79,c+19,'mangrove_fence')
        for i in (-3,3):
            b.set(X+i,79,c+19,'stripped_mangrove_log')
    _fanghu_pool(b,x,c)
    _yichun(b,x,c)
    # 外匾跟随琼华楼正身降低两格，背板紧贴明间上枋。
    _tablet(b,x,82,P(858,396)[1]+11,'瓊華樓')
    # 两座坊隔桥相望。迎熏亭周列三蹬，脚入水中，石桥下留孔。
    X,Z=P(858,446)
    _dais(b,X,Z,26,15)
    b.fill(x-6,70,c+14,x+6,70,Z-15,WHITE)
    # 二坊分列，三孔原宽。每券按图中起脚与拱顶的弧线作半级收分。
    for j in range(34):
        q=c+22+j
        d=min(j%11,11-j%11)
        # 绢本中券拱顶略高，起脚与两旁同。三道水门均留足八格。
        rise=int(11<=j<22 and d>=3)
        bottom=(61,61,66,68,69,69)[d]+rise
        b.fill(x-5,bottom,q,x+5,69+rise,q,'quartz_bricks' if d<=1 else 'polished_diorite')
        if 2<=d<=4:
            inward='north' if j%11<5 else 'south'
            b.fill(x-5,bottom,q,x+5,bottom,q,'smooth_quartz_stairs[facing=%s,half=top]'%inward)
        for side in (-1,1):
            p=x+side*5
            if d<2:
                b.fill(p,66,q,p,69,q,'quartz_pillar' if d==1 else 'quartz_bricks')
            elif d==2:
                b.fill(p,67,q,p,69,q,WHITE)
            elif d==3 or d==5:
                b.set(p,69+rise,q,WHITE)
            if j not in (0,33) and j%11 in (1,6,10):
                h=70 if c+30<=q<=c+47 else 69
                b.set(p+side,h,q,'chiseled_quartz_block')
                b.set(p+side*2,h,q,'quartz_stairs[facing=%s,half=top]'%('west' if side>0 else 'east'))
    # 042-2 殿前月台稍出水。台脚退两格，向南收至桥肩。券外不再留两道平孔。
    b.fill(x-11,61,c+14,x+11,67,c+19,STONE)
    b.fill(x-12,67,c+16,x+12,67,c+19,'polished_diorite')
    b.fill(x-11,68,c+15,x+11,68,c+19,'quartz_bricks')
    for side in (-1,1):
        p=x+12*side
        b.fill(p,66,c+14,p,66,c+19,'smooth_quartz_stairs[facing=%s]'%('west' if side>0 else 'east'))
        b.fill(p,68,c+15,p,68,c+19,'quartz_stairs[facing=%s,half=top]'%('west' if side>0 else 'east'))
        b.fill(x+6*side,66,c+20,p,66,c+20,'smooth_quartz_stairs[facing=north]')
        b.fill(x+6*side,67,c+20,p,67,c+20,'polished_diorite')
        b.fill(x+6*side,69,c+20,p,69,c+20,'quartz_stairs[facing=north,half=top]')
    for q,Q in ((c+20,c+21),(Z-20,Z-14)):
        b.fill(x-5,61,q,x+5,68,Q,STONE)
        b.fill(x-5,69,q,x+5,69,Q,'polished_diorite')
    # 坊足与两侧石带同轴。旧台北口横栏向外收齐，券身两肩承接柱足。
    for s in (-1,1):
        p=x+s*6
        for q in (c+22,Z-21):
            b.fill(p,61,q-1,p,65,q+1,STONE)
            b.fill(p,66,q-1,p,68,q+1,'quartz_pillar')
            b.set(p,69,q-1 if q==c+22 else q+1,'polished_diorite')
            b.set(p,69,q,WHITE)
        # 上升一格，二坊仍立在同高桥脚。栏板随桥面起伏。
        for j in range(c+30,c+48):
            b.set(p,71,j,WHITE)
        for j in range(c+21,Z-15):
            p=x+s*6
            post=j in (583,589,595,600,606,614,616)  # 随桥墩与券顶分档，避开向碧云楼的视线。
            h=71+int(c+30<=j<=c+47)
            b.set(p,h,j,'quartz_pillar' if post else 'quartz_bricks')
            b.set(p,h+1,j,'chiseled_quartz_block' if post else 'smooth_quartz_slab')
            if post:b.set(p,h+2,j,'quartz_slab')
    b.fill(x-5,71,c+31,x+5,71,c+46,WHITE)
    for j,direction in ((c+30,'south'),(c+47,'north')):
        b.fill(x-5,71,j,x+5,71,j,'smooth_quartz_stairs[facing=%s]'%direction)
    for q in (c+22,Z-21):
        _bridge_arch(b,x,q,71)
    b.plaque(x,79,Z-19,'芝田日永')
    _welcome(b,X,Z)
    _jetty(b,X,Z)
    _pond_south_court126(b)
    _yichun_court157(b,x,z,c)
    _fanghu_arcade_rails181(b,x,c)
    _yichun_gallery_ends192(b,x,c)
    _mark(b,'方壶胜境',858,443,71)


def _yichun_gallery_ends192(b,x,c):
    """样042-2 两山各接三间廊。端柱借台，短枋接现架，退让蹬道的做法推拟。"""
    for side in (-1,1):
        for face in (-1,1):
            end=x+22*side
            outer=c+3*face
            # 沿殿身外檐柱线承既有平座边梁。楼侧在距轴四十四格处已有整柱。
            b.set(end,73,outer,WHITE)
            b.fill(end,74,outer,end,76,outer,RED)
            # 廊枋比端柱内退一格。两端各折回柱侧，五格宽蹬从枋下通过。
            inner=c+2*face
            for offset in (22,44):
                b.set(x+offset*side,76,inner,'stripped_mangrove_log[axis=z]')
            for offset in (23,42,43):
                b.set(x+offset*side,76,inner,'stripped_mangrove_log[axis=x]')


def _moon_stupa(b,x,z):
    """绢本第29幅。半浸鼓座，上下轮盘之间收细，顶珠略小。"""
    b.fill(x-1,61,z-1,x+1,65,z+1,'polished_diorite')
    # 归位的仅是塔基。依画作叠涩收肩，塔身不借用杭州实物的开孔或烛火。
    b.set(x,66,z,'quartz_pillar')
    for i,j,d in ((1,0,'west'),(0,1,'north'),(-1,0,'east'),(0,-1,'south')):
        b.set(x+i,66,z+j,'polished_diorite_stairs[facing=%s]'%d)
    for i in (-1,1):
        for j in (-1,1):
            b.set(x+i,66,z+j,'polished_diorite_slab')
    b.set(x,67,z,'chiseled_quartz_block')
    b.set(x,68,z,'diorite_wall')
    b.set(x,69,z,'chiseled_quartz_block')
    b.set(x,70,z,'diorite_wall')


def _yongjin_south159(b):
    """样1203及故宫书00005462的桥南三格。绢本二十九参外檐，不是水道中央旧榭。"""
    # 桥南脚以外顺干坡折向岸边。落地高度和反面踏步为通行推拟，原水线不动。
    for z in range(608,616):
        a=3071 if z<613 else 3072
        b.fill(a,68,z,a+2,68,z,'andesite' if z%3 else 'gravel')
    for z in range(616,625):
        a=3072+min((z-615)//2,3)
        if z in (617,619):
            b.set(a-1,68,z,'stone')
            b.set(a-1,69,z,'andesite')
        b.fill(a,68,z,a+2,68,z,'stone')
        b.fill(a,69,z,a+2,69,z,'andesite_slab' if z==616 else 'andesite')
        if z>=621:
            b.fill(a,70,z,a+2,70,z,'stone_brick_slab' if z==621 else SILL)
        if z==624:b.fill(a,71,z,a+2,71,z,'smooth_stone_slab')
    # 西托山脚，东端挑一格，沿岸石柱之间可见低滩。不造填水地基。
    for x,h in ((3071,70),(3072,70),(3073,69),(3074,69),(3075,68),
                (3076,68),(3077,67),(3078,67),(3079,66)):
        b.land(x,625,x,639,h)
    bays=(626,630,634,638)
    for z in range(625,640):
        b.fill(3073,70,z,3079,70,z,SILL if z in bays else 'dark_oak_log[axis=z]')
        b.fill(3072,71,z,3080,71,z,'smooth_stone')
        if z not in (625,639):b.fill(3073,71,z,3079,71,z,'birch_planks')
        if z in bays:
            b.fill(3079,66,z,3079,69,z,'polished_diorite')
            b.fill(3077,68,z,3077,69,z,'andesite')
        b.fill(3073,69,z,3076,69,z,'stone')
    for z in (640,641,642):
        b.fill(3075,68,z,3077,69,z,'stone')
        b.fill(3075,70,z,3077,70,z,'stone_brick_slab' if z==642 else SILL)
        if z==640:b.fill(3075,71,z,3077,71,z,'smooth_stone_slab')
    # 南山面开口偏东侧的立石只取轮廓。
    b.fill(3078,67,641,3078,71,641,'tuff')
    b.fill(3078,67,640,3078,70,640,'andesite')
    b.set(3078,72,641,'andesite_slab')
    # 两面栏、南山出入、青柱白础。背面的对称布置和梁架为补绘。
    b.fill(3072,72,625,3080,77,639,'air')
    for z in bays:
        b.fill(3072,77,z,3080,77,z,'stripped_dark_oak_log[axis=x]')
        b.fill(3074,78,z,3078,78,z,'dark_oak_log[axis=x]')
        for x in (3073,3079):
            b.set(x,72,z,'polished_diorite')
            b.fill(x,73,z,x,76,z,'stripped_warped_stem')
            b.set(x,77,z,'warped_planks')
        for x in (3074,3078):
            b.set(x,76,z,'warped_stairs[half=top,facing='+('west' if x==3074 else 'east')+']')
    for x in (3073,3079):
        b.fill(x,77,626,x,77,638,'prismarine_bricks')
        b.fill(x,78,626,x,78,638,'dark_oak_log[axis=z]')
        for z in range(627,638):
            if z in bays:continue
            b.set(x,72,z,'mangrove_fence')
            b.set(x,76,z,'blue_terracotta' if z%2 else 'cyan_terracotta')
    for z in (626,638):
        b.fill(3074,76,z,3078,76,z,'blue_terracotta')
        for x in (3074,3078):b.set(x,72,z,'mangrove_fence')
        b.fill(3074,79,z,3078,79,z,'white_terracotta')
        b.fill(3075,80,z,3077,80,z,'white_terracotta')
        b.set(3076,80,z,'dark_oak_log[axis=z]')
        for i in (-1,1):
            b.set(3076+i,80,z,'dark_oak_stairs[facing='+('east' if i<0 else 'west')+']')
    # 卷棚两山下出短披檐，灰瓦抬角，收脊处不加宝顶或匾额。
    for z in range(624,641):
        for i in range(-5,6):
            d=abs(i)
            end=max(0,abs(z-632)-6)
            y=(81,80,79,78,78,78)[d]
            x=3076+i
            if end>0:y=79 if end==1 and d<4 else 78
            edge=d==5 or end==2
            if edge and d>=4 and end>0:
                b.set(x,y,z,'deepslate_tiles')
                if end==2 and d==5:b.set(x,y+1,z,'deepslate_tile_slab')
            elif end==2 or d>=4 or (d==0 and not end):
                b.set(x,y,z,'deepslate_tile_slab')
            else:
                face=('south' if z<632 else 'north') if end else ('east' if i<0 else 'west')
                b.set(x,y,z,'deepslate_tile_stairs[facing='+face+']')
            if edge or end:
                b.set(x,y-1,z,'dark_prismarine_slab[type=top]' if edge else GREEN)
            elif d<3 and z not in (626,638):
                b.set(x,y-1,z,'stripped_dark_oak_log[axis=z]')
            elif d==4:b.set(x,77,z,'warped_planks')
    for z in (630,634):b.set(3076,76,z,'lantern[hanging=true]')


def _moon_abutments150(b):
    """样1203与书00005462。只还廊下被自动补岸占去的水面。"""
    # 两折之间48格，样1203两岸约占折距的四分之三。北临亭阶旧铺，
    # 南止在折廊内两格之外。两侧均接原水，保留两列原石脚和中路。
    b.water(2988,485,2996,491)
    b.water(2988,519,2996,520)
    # 绢本可辨廊下浅色台唇及露水细脚。两岸入土处用石砌压边收口，
    # 材料和砌缝推拟。只换干岸，柱间不补横梁或纵墙。
    for z in (484,521):
        for x in range(2990,2995):
            b.set(x,65,z,'andesite' if (x+z)%3 else 'tuff')
            b.set(x,66,z,'stone' if x in (2991,2993) else 'andesite')
            b.set(x,67,z,'stone_bricks')
            if z==521:
                b.set(x,68,z,SILL if x in (2990,2994) else 'andesite')


def _moon_gallery(b):
    """样1203窄廊及南北折接。七个六格柱距循原水脚，南三间、北方亭各自收檐。"""
    _walk(b,(812,419),(812,422),(816,422))
    _walk(b,(812,409),(812,407),(815,407))
    _pier(b,816,422,10,6)
    _moon_south(b)
    _water(b,811,411,813,417)
    # 原有石脚。过水部分逐跨对柱，不另加中桩和下垂横梁。
    for z in range(481,524,6):
        for x in (2990,2994):
            b.fill(x,61,z,x,68,z,'quartz_pillar')
    # 北岸增加短跨，直抵亭西。南折廊口折入三间屋的明间。
    for x,z,u,v in ((2992,481,2992,523),(2992,476,2992,481),(2992,476,3000,476),
                    (2992,524,3006,524),(3006,524,3006,529)):
        gallery(b,x,69,z,u,v,width=5,tile='gray')
    # 直廊开间侧面据绢本青柱朱栏、檐下通枋。颜色与檐口参水粉合本第33页。
    # 水中柱间留五格明口。只在台面以上设栏，水面以上两格不添吊饰。
    for side in (-1,1):
        x=2992+2*side
        for z in range(481,524):
            if side==1 and z>521:continue
            b.set(x,69,z,SILL)
            b.set(x,74,z,'warped_hyphae[axis=z]')
            if (z-481)%6==0:
                b.set(x,70,z,'smooth_stone')
                b.fill(x,71,z,x,73,z,'stripped_warped_stem')
                b.set(x-side,73,z,'dark_oak_stairs[facing=%s,half=top]'%('east' if side>0 else 'west'))
            else:
                # 早画廊栏每柱间约两小格。咸丰图只留窄廊，沿用框栏，廊中不建榭。
                mid=(z-481)%6==3
                b.set(x,70,z,'stripped_mangrove_log' if mid else 'mangrove_fence')
                if (z-481)%6 in (1,5):
                    b.set(x,73,z,'warped_stairs[facing=%s,half=top]'%('north' if (z-481)%6==1 else 'south'))
        for z in range(482,523):
            if (z-481)%6:b.set(x-side,69,z,'stone_bricks')
    # 两岸短折的外栏不穿入转角，南边用过渡间补齐原廊屋间的空档。
    for x in range(2990,3009):
        if x<=2999:
            for z in (474,478):
                if z==478 and x<=2994:continue
                if b.get(x,70,z)in (None,'air'):b.set(x,70,z,'mangrove_fence')
        for z in (522,526):
            if x>3006:continue
            if z==522 and x<=2994 or z==526 and x>=3004:continue
            if b.get(x,70,z)in (None,'air'):b.set(x,70,z,'mangrove_fence')
    for x in (3004,3008):
        for z in range(524,530):
            if x==3004 and z<=526:continue
            if b.get(x,70,z)in (None,'air'):b.set(x,70,z,'mangrove_fence')
    # 顺岸折入南屋明间，廊脚靠西一侧避开东岸浅滩。
    b.fill(3005,69,524,3007,69,529,SILL)
    b.fill(3005,70,524,3007,72,529,'air')
    b.fill(2992,70,523,3006,72,525,'air')
    b.fill(2991,70,476,2993,72,523,'air')
    # 亭基及北岸接路。亭西从栏中开口，亭南下石磴。
    _ting(b,815,407,9)
    b.fill(2998,69,475,3002,69,477,SILL)
    b.fill(2998,70,475,3004,72,477,'air')
    b.fill(2992,70,475,2998,72,477,'air')
    b.fill(3003,69,481,3005,69,481,'stone_brick_stairs[facing=north]')
    b.fill(3003,69,482,3005,69,482,'air')
    b.fill(2995,68,482,3009,68,482,'andesite')
    b.fill(2995,68,483,3004,68,483,'stone_bricks')
    b.land(3007,484,3009,484,67)
    b.fill(3007,68,483,3009,68,483,'andesite_stairs[facing=north]')
    # 廊的外转角收方。斜脊以下做檐、角柱、转栏与回枋。
    for x,z,dx,dz in ((2992,476,-1,-1),(2992,524,-1,1),(3006,524,1,-1)):
        for i in (1,2,3):
            for j in (1,2,3):
                X,Z=x+i*dx,z+j*dz
                edge=max(i,j)
                if edge<3:
                    b.set(X,69,Z,SILL)
                    if edge==2:
                        b.set(X,70,Z,'mangrove_fence')
                        b.set(X,74,Z,'warped_hyphae[axis=%s]'%('x' if j==2 else 'z'))
                    b.set(X,75,Z,'deepslate_tiles')
                    if edge==1:b.set(X,76,Z,'deepslate_tile_slab')
                else:b.set(X,75,Z,'deepslate_tile_slab')
        for X,Z in ((x+2*dx,z+2*dz),(x-2*dx,z-2*dz)):
            # 南内隅以石脚定末柱，横枋向南挑出一格。中路仍留两格通宽。
            if (X,Z)==(2994,522):
                b.set(X,70,Z,'mangrove_fence')
                Z+=1
            b.set(X,70,Z,'smooth_stone')
            b.fill(X,71,Z,X,73,Z,'stripped_warped_stem')
            b.set(X,74,Z,'warped_hyphae[axis=x]')
    b.set(2994,74,522,'warped_hyphae[axis=z]')
    b.set(2993,73,523,'dark_oak_stairs[facing=east,half=top]')
    b.fill(2990,70,477,2990,70,480,'mangrove_fence')
    b.fill(2994,70,479,2994,70,480,'mangrove_fence')
    b.fill(2990,69,524,2991,69,524,SILL)
    b.fill(2990,70,524,2990,70,525,'mangrove_fence')
    b.fill(2990,74,524,2991,74,524,'warped_hyphae[axis=x]')
    b.set(2989,75,524,'deepslate_tile_slab')
    b.fill(2990,75,524,2991,75,524,'deepslate_tiles')
    b.set(2991,76,524,'deepslate_tile_slab')
    # 两端折进的廊脚。绢本中浅色台唇在朱栏之下不断开，北端入亭、
    # 南端止于卷棚前檐。保留原石脚，水面至廊下无新增块。
    for x in (2990,2994):
        for z in range(481,524):
            if x==2994 and z>=522:continue
            b.set(x,69,z,'smooth_stone' if (z-481)%6 else 'polished_diorite')
    for z,l,r,posts in ((474,2990,3000,(2990,2995,3000)),(478,2994,3000,(2994,3000)),
                        (522,2995,3008,(2999,3004,3008)),(526,2990,3004,(2990,2995,2999,3004))):
        for x in range(l,r+1):
            b.set(x,69,z,'smooth_stone')
            b.set(x,74,z,'warped_hyphae[axis=x]')
            if x in posts:
                b.set(x,70,z,'polished_diorite')
                b.fill(x,71,z,x,73,z,'stripped_warped_stem')
            elif x<=2999 or z>=522:
                b.set(x,70,z,'mangrove_fence')
                b.fill(x,71,z,x,73,z,'air')
                if x-1 in posts or x+1 in posts:
                    b.set(x,73,z,'warped_stairs[half=top,facing=%s]'%('west' if x-1 in posts else 'east'))
    for x in (3004,3008):
        for z in range(527,531):
            b.set(x,74,z,'warped_hyphae[axis=z]')
            if z==529:
                b.set(x,70,z,'smooth_stone')
                b.fill(x,71,z,x,73,z,'stripped_warped_stem')
            else:b.set(x,70,z,'mangrove_fence')
    b.fill(3004,74,529,3008,74,529,'warped_hyphae[axis=x]')
    b.fill(3004,75,530,3008,75,530,'dark_oak_planks')
    # 绢本29北岸亭四角朱柱。南面栏分两段，中间下阶。
    # 水粉14画此面整栏且色不同。取绢本绿栏朱头，西接直廊，北口留通。
    x,z=3004,476
    for d in (-1,1):
        j=z+4*d
        b.fill(x-4,69,j,x+4,69,j,'smooth_stone')
        b.fill(x-3,74,j,x+3,74,j,'warped_hyphae[axis=x]')
        b.fill(x-3,74,j+d,x+3,74,j+d,'blue_terracotta')
        for s in (-1,1):
            b.set(x+2*s,70,j,'stripped_mangrove_log')
            b.set(x+3*s,70,j,'warped_fence')
            b.set(x+4*s,70,j,'polished_diorite')
            b.set(x+3*s,73,j,'warped_stairs[half=top,facing=%s]'%('west' if s<0 else 'east'))
            b.set(x+4*s,74,j+d,'dark_prismarine_stairs[half=top,facing=%s]'%('north' if d>0 else 'south'))
        b.set(x+4,70,z+2*d,'stripped_mangrove_log')
    b.fill(x+4,69,z-3,x+4,69,z+3,'smooth_stone')
    b.fill(x+4,74,z-3,x+4,74,z+3,'warped_hyphae[axis=z]')
    for i in (-3,-1,0,1,3):b.set(x+4,70,z+i,'warped_fence')
    for d in (-1,1):
        b.set(x-4,70,z+3*d,'warped_fence')
        b.set(x+4,73,z+3*d,'warped_stairs[half=top,facing=%s]'%('north' if d<0 else 'south'))
    # 亭南台面外沿以一道浅色压边衔接石阶。廊下支承仍在原来两列石脚上。
    for i in (-4,-3,-2,2,3,4):
        b.set(x+i,69,z+5,'smooth_stone_slab[type=top]')
    # 沿南屋西侧石岸收坡。两段短阶分别在原有一格落差处。
    b.land(2982,529,2984,531,66)
    for x in range(2982,2985):
        b.fill(x,66,532,x,66,536,'andesite')
        b.set(x,67,532,'andesite_stairs[facing=south]')
        b.fill(x,67,533,x,67,535,'andesite')
        b.fill(x,68,532,x,68,535,'cave_air')
        b.set(x,67,536,'andesite')
        b.set(x,68,536,'andesite_stairs[facing=south]')


def _moon_south(b):
    """绢本图29南岸卷棚，样1203折廊南头三间。东山墙前留穿廊口。"""
    from timber import _Frame, _roof
    t=_Frame(b,3008,536,'s')
    cols=(-9,-3,3,9)
    b.fill(2998,69,530,3018,69,542,SILL)
    b.fill(3000,69,532,3016,69,540,'spruce_planks')
    b.fill(2998,70,530,3018,74,542,'air')
    for u in cols:
        x=3008+u
        b.fill(x,75,531,x,75,541,'dark_oak_log[axis=z]')
        for z in (531,541):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,74,z,'stripped_mangrove_log')
            for j in (-1,1):
                b.set(x+j,74,z,'warped_stairs[half=top,facing=%s]'%('west' if j>0 else 'east'))
    # 白山墙向前收到前檐柱里，东西次间支窗，中央南北穿堂。
    for x in (2999,3017):
        end=537 if x==3017 else 540
        b.fill(x,70,532,x,75,end,'white_terracotta')
        b.fill(x,70,532,x,70,end,SILL)
        b.fill(x,71,537,x,74,537,'stripped_mangrove_log')
        b.fill(x,75,531,x,75,541,'warped_hyphae[axis=z]')
    for z in (531,541):
        b.fill(2999,75,z,3017,75,z,'warped_hyphae[axis=x]')
        b.fill(2999,76,z,3017,76,z,'blue_terracotta')
        for x in (3002,3014):
            b.fill(x-2,70,z,x+2,70,z,'mangrove_planks')
            b.fill(x-2,71,z,x+2,73,z,'white_stained_glass_pane')
            b.fill(x-2,74,z,x+2,74,z,'dark_oak_planks')
            b.fill(x,71,z,x,73,z,'stripped_mangrove_log')
        b.fill(3006,74,z,3010,74,z,'mangrove_planks')
    b.fill(3006,69,543,3010,69,543,'stone_brick_stairs[facing=north]')
    for x in (3005,3011):
        b.set(x,74,536,'lantern[hanging=true]')
    _roof(t,77,19,11,2,'juan','gray','garden',cols)


def _moon_link(b):
    """样1704与1203均在南屋东头画出折线及两处放宽。亭檐层数参绢本。"""
    from timber import _polygon
    def post(x,z,mat='stripped_warped_stem'):
        b.set(x,70,z,'smooth_stone')
        b.fill(x,71,z,x,73,z,mat)
        b.set(x,74,z,'warped_hyphae[axis=x]')
    # 沿岸压台，避开浅滩。由东山墙出檐绕岸南下，过攒尖亭再折东。
    strips=[(3018,538,3023,542),(3019,543,3023,582),(3024,578,3032,582)]
    for x,z,X,Z in strips:
        b.fill(x,68,z,X,68,Z,STONE)
        b.fill(x,69,z,X,69,Z,SILL)
        b.fill(x,70,z,X,73,Z,'air')
    for x in range(3018,3024):
        for z in (538,542):
            if z==542 and x>3019:continue
            b.set(x,70,z,'mangrove_fence')
            b.set(x,74,z,'warped_hyphae[axis=x]')
        if x>=3018:
            b.fill(x,75,537,x,75,542,'deepslate_tiles')
            b.set(x,75,537,'deepslate_tile_slab')
    for z in range(538,583):
        for x in (3019,3023):
            if x==3019 and z<542 or x==3023 and z>578:continue
            b.set(x,70,z,'mangrove_fence')
            b.set(x,74,z,'warped_hyphae[axis=z]')
            if z in (538,542,546,550,554,562,566,570,574,578,582):
                post(x,z)
                for j in (-1,1):
                    if 538<=z+j<=582:
                        b.set(x,73,z+j,'warped_stairs[half=top,facing=%s]'%('north' if j>0 else 'south'))
        if z in (538,542,546,550,554,562,566,570,574,578,582):
            b.fill(3019,74,z,3023,74,z,'warped_hyphae[axis=x]')
        for j in range(-3,4):
            b.set(3021+j,75,z,'deepslate_tile_slab' if abs(j)==3 else 'deepslate_tiles')
            if abs(j)<=1:b.set(3021+j,76,z,'deepslate_tile_slab' if j else 'deepslate_tiles')
    for x in range(3018,3033):
        if x>3023:
            for z in (578,582):
                b.set(x,70,z,'mangrove_fence')
                b.set(x,74,z,'warped_hyphae[axis=x]')
                if x in (3027,3032):post(x,z)
        for j in range(-3,4):
            if x<3023 and j<2:continue
            b.set(x,75,580+j,'deepslate_tile_slab' if abs(j)==3 else 'deepslate_tiles')
            if abs(j)<=1:b.set(x,76,580+j,'deepslate_tile_slab' if j else 'deepslate_tiles')
    # 亭内不留廊顶。直通亭取八面，转角尽头方亭上下檐间出短柱，不作二楼。
    def cap(x,z,sides,r,e,skirt=False):
        for u,v,k,seam in _polygon(sides,r)[2]:
            if skirt and max(abs(u),abs(v))<3:continue
            y=e+k//2
            if y>e:b.fill(x+u,e+max(0,k//2-2),z+v,x+u,y-1,z+v,'deepslate_tiles')
            b.set(x+u,y,z+v,'polished_deepslate' if seam else ('deepslate_tiles' if k%2 else 'deepslate_tile_slab'))
            if not u and not v:
                b.set(x,y+1,z,'andesite_wall')
                b.set(x,y+2,z,'smooth_stone_slab')
    for x,z,sides in ((3021,558,8),(3036,580,4)):
        corners,deck,_=_polygon(sides,4)
        for u,v,rim in deck:
            X,Z=x+u,z+v
            b.set(X,68,Z,STONE)
            b.set(X,69,Z,SILL if rim else 'smooth_stone')
            if rim:continue
            b.fill(X,70,Z,X,76,Z,'air')
            if max(abs(u),abs(v))==4 or (sides==8 and abs(u)+abs(v)==6):
                b.set(X,74,Z,'warped_hyphae[axis=%s]'%('x' if abs(v)==4 else 'z'))
                b.set(X,75,Z,'blue_terracotta')
                opening=(abs(u)<2 and (sides==8 or v>0)) or (sides==4 and u<0 and abs(v)<2)
                if not opening:b.set(X,70,Z,'mangrove_fence')
        for u,v in corners:
            post(x+u,z+v,'stripped_mangrove_log')
        if sides==4:
            cap(x,z,4,4,76,True)
            for u in (-2,2):
                for v in (-2,2):
                    b.fill(x+u,74,z+v,x+u,79,z+v,'stripped_mangrove_log')
                b.fill(x-4,74,z+u,x+4,74,z+u,'dark_oak_log[axis=x]')
                b.fill(x+u,74,z-4,x+u,74,z+4,'dark_oak_log[axis=z]')
                b.fill(x-2,79,z+u,x+2,79,z+u,'warped_hyphae[axis=x]')
                b.fill(x+u,79,z-2,x+u,79,z+2,'warped_hyphae[axis=z]')
            cap(x,z,4,2,80)
        else:
            cap(x,z,8,4,76)
    # 檐下挂灯用于夜行，在原长廊灯色下取疏距，不以此作旧灯位的依据。
    for x,z in ((3021,546),(3021,570),(3021,578),(3036,580),(3021,558)):
        if z in (558,580):
            b.fill(x-4,74,z,x+4,74,z,'dark_oak_log[axis=x]')
        b.set(x,73,z,'lantern[hanging=true]')
    b.fill(3035,70,586,3037,72,590,'air')
    b.fill(3035,69,586,3037,69,586,'stone_brick_stairs[facing=north]')
    b.fill(3035,68,586,3037,68,590,SILL)
    b.fill(3035,68,590,3043,68,592,'andesite')
    b.fill(3041,68,592,3043,68,602,'andesite')
    b.fill(3041,68,602,3053,68,604,'andesite')


def _yongjin(b):
    """样1203的单孔桥位。绢本与资料588文件174页辨海棠券，原额石下缘见资料152文件128页。"""
    x,z=3070,594
    b.water(3065,587,3075,601)
    deck=(76,76,76,75,74,73,72,71,70,70,69,69,68)
    # 按券心向两侧分带。额下双瓣留在两面，券肩和腰各以半阶收放。
    # 石阶、桥脚、水线和原来的三格额石仍在原位，瓣深只取图意。
    intrados=(74,74,73,73,72,71,70,69)
    for i in range(-12,13):
        d=abs(i)
        h=deck[d]
        side='north' if i>0 else 'south'
        a=z+i
        if d<=7:
            f=intrados[d]
            if f>69:b.fill(x-3,69,a,x+3,f-1,a,'air')
            b.fill(x-3,f,a,x+3,h-1,a,'polished_diorite')
            out='south' if i>0 else 'north'
            if d in (3,5,7):
                b.fill(x-3,f,a,x+3,f,a,'smooth_quartz_stairs[facing='+out+',half=top]')
            elif d in (4,6):
                b.fill(x-3,f,a,x+3,f,a,'smooth_quartz_stairs[facing='+out+']')
            elif d==2:
                b.fill(x-3,f,a,x+3,f,a,'smooth_quartz_slab[type=top]')
            for j in (-3,3):
                if d<=1:b.set(x+j,f,a,WHITE)
                if d==1:b.set(x+j,f-1,a,'smooth_quartz_slab[type=top]')
        elif d<=10:
            b.fill(x-3,61,a,x+3,67,a,STONE)
            b.fill(x-3,68,a,x+3,h-1,a,'polished_diorite')
        elif h>68:
            b.fill(x-3,68,a,x+3,h-1,a,SILL)
        ascending=d<12 and deck[d+1]<h
        b.fill(x-2,h,a,x+2,h,a,'smooth_quartz_stairs[facing=%s]'%side if ascending else WHITE)
        for j in (-3,3):
            b.set(x+j,h,a,WHITE)
            if d in (0,2,4,7,10,12):
                b.set(x+j,h+1,a,'quartz_pillar')
                b.set(x+j,h+2,a,'polished_diorite_slab')
            elif d==1:
                b.set(x+j,h+1,a,'quartz_slab')
            else:
                b.set(x+j,h+1,a,'chiseled_quartz_block' if not ascending else 'smooth_quartz_stairs[facing=%s]'%side)
            if d==8:b.set(x+j,68,a,'chiseled_quartz_block')
    # 绢本桥阶下望柱脚外伸矮石。两肩收住栏板，桥中五列踏面不变。
    for d in (-1,1):
        q=z+d*12
        for a in (x-3,x+3):
            b.set(a,68,q,'polished_diorite')
            b.set(a,68,q+d,'smooth_quartz')
            b.set(a+(1 if a>x else -1),69,q,'smooth_quartz_slab')
    b.fill(x+3,74,z-1,x+3,74,z+1,'chiseled_quartz_block')
    b.plaque(x+4,74,z,'湧金橋',facing='east')
    # 样1196、1203。桥南岬尾外是连水。仅续接方壶指定水面与原河道，
    # 撤去悬离山脚的一行草土，底面仍由原河床深度与土质生成。
    b.water(3083,661,3088,661)


def _three_moons(b):
    # 样1203与样1196。三点偏西，一西二东。高度取约2.4米。
    _water(b,789,411,807,418)
    for u,v in ((790,414.25),(793,412.5),(793,416.5)):
        _moon_stupa(b,*P(u,v))
    # 二仙洞。卷152页126、128所见青石缝与滴水口。两洞共一面石岸。
    x,z=P(784,414.5)
    for j in range(-12,13):
        r=7-max(0,abs(j)-7)
        y=76+(1 if 4<abs(j)<9 else 0)-max(0,abs(j)-8)
        for i in range(-r-1,r+1):
            edge=int(abs(i)>r-2)
            h=y-edge-(1 if (i*2+j)%5==0 else 0)
            foot=66 if i>=-1 and 3<=abs(j)<=7 else 61
            b.fill(x+i,foot,z+j,x+i,h-1,z+j,'tuff')
            for k in range(66,h):
                if (i//3+j//4+3*k)%7 in (0,2):
                    b.set(x+i,k,z+j,'andesite' if k%2 else 'mossy_cobblestone')
            b.set(x+i,h,z+j,'andesite' if edge else 'mossy_cobblestone')
    for s in (-1,1):
        c=z+s*5
        b.water(x-1,c-2,x+12,c+2)
        for j in range(-3,4):
            b.fill(x-1,66,c+j,x+7,71-max(0,abs(j)-1),c+j,'air')
            # 口沿石檐参差，洞腹略收。水面两格以上仍可穿入。
            for i in range(-1,8):
                y=72-max(0,abs(j)-1)-int(i<1 or (j*s+i)%6==0)
                b.fill(x+i,y,c+j,x+i,72,c+j,'andesite' if i%3 else 'tuff')
            if abs(j)==3:
                # 岩脚内侧比中间五格水面略宽。留出露水面的青石边，不令泥岸再填入。
                b.fill(x-1,66,c+j,x+3,68,c+j,'cave_air')
                b.fill(x+4,65,c+j,x+7,69,c+j,'mossy_cobblestone')
            if -1<=j<=1:
                b.set(x+8,72,c+j,'tuff')
        # 隔一层完整实石蓄水，使原版短滴水石在洞沿滴水，水源六面封闭。
        for a,q in ((x+5,c-s),(x+3,c+s)):
            b.fill(a,72,q,a,74,q,'tuff')
            for dx,dz in ((0,-1),(0,1),(-1,0),(1,0)):
                b.set(a+dx,73,q+dz,'tuff')
            b.set(a,73,q,'water')
            b.set(a,71,q,'pointed_dripstone[vertical_direction=down,thickness=tip]')
        # 两口共一石鼻，外侧水脚伸向湖面。上收下宽，保留洞腹通船断面。
        for j,reach in ((3,9),(4,11),(5,12),(6,10),(7,8),(8,6),(9,4)):
            for i in range(0,reach+1):
                H=67+(reach-i)//2+int((i+j)%4==0)
                if j>=8:
                    H-=j-8
                if i>7 or j>7:
                    b.fill(x+i,61,c+s*j,x+i,H,c+s*j,'tuff')
                    b.set(x+i,H,c+s*j,'mossy_cobblestone' if (i+j)%3==0 else 'andesite')
    for j in range(-1,2):
        for i in range(8,12-abs(j)):
            H=71-(i-8)*2+abs(j)
            b.fill(x+i,61,z+j,x+i,H,z+j,'andesite' if i%2 else 'tuff')
    # 资料152图1。两口之间留突石，北洞侧岸的横石向北接低堤，洞顶错叠。
    # 封闭滴水石的储水层与洞内两个五格宽水槽保持不变。
    for j in range(-12,13):
        r=7-max(0,abs(j)-7)
        for i in range(-r-1,r+1):
            a,c=x+i,z+j
            if i>=-1 and abs(abs(j)-5)<=2:continue
            if i>=0 and abs(j)>7:continue
            if abs(j)<=1 and i>=0:continue
            high=76+round(1.3*sin((i+j)*.42)+1.05*cos((i-2*j)*.31))
            high-=max(0,abs(j)-7)+max(0,abs(i)-4)
            high=max(72 if abs(j)<9 else 69,high)
            for y in range(70,high+1):
                if y<=74 and 2<=i<=6 and 2<=abs(j)<=8:continue
                d=(y+(i+j//2)//3)//2
                mat=('andesite','tuff','stone','andesite','tuff')[d%5]
                if y==high and (i*3+j)%5==0:mat='mossy_cobblestone'
                b.set(a,y,c,mat)
            if high<77:b.fill(a,high+1,c,a,77,c,'air')
    # 门楣分出横石与内收的承肩，近岸薄石落在原来实心的石脚上。
    for side in (-1,1):
        c=z+5*side
        for j in range(-2,3):
            a=x+7+int(j*side>=0)
            t=72+int(j==0 or (side<0 and j==1))
            b.fill(x+6,t,c+j,a,t,c+j,'andesite')
            if abs(j)==2:b.set(x+7,71,c+j,'tuff')
            if j in (-1,1):b.set(x+7,73,c+j,'mossy_cobblestone')
        for i,j,y,run in ((1,9,70,4),(3,8,71,4),(6,6,72,3),(8,5,69,3)):
            b.fill(x+i,67,c+side*j,x+i+run-2,y-1,c+side*j,'tuff')
            b.set(x+i+run-1,y-1,c+side*j,'tuff')
            b.fill(x+i-1,y,c+side*j,x+i+run-1,y,c+side*j,'andesite')

        # 低处错层承托外挑的岸石，脚向池内收短一至二格。
        for i,j,top in ((3,12,70),(4,12,71),(4,11,71),(5,12,70),(7,10,70),(6,10,71),(6,9,69)):
            b.fill(x+i,67,z+j*side,x+i,top-1,z+j*side,'tuff')
            b.set(x+i,top,z+j*side,'andesite')
    # 洞间石鼻向东逐层退台，薄石沿水面压出长短两道横缝，不侵入两口。
    for i,j,y,run in ((8,-1,73,3),(9,-2,71,2),(10,-1,69,3),(11,0,67,1)):
        for a in range(j,j+run):
            b.set(x+i,y,z+a,'andesite_slab')
            b.set(x+i,y-1,z+a,'andesite' if a!=0 else 'tuff')
            b.set(x+i-1,y-1,z+a,'andesite')
    # 北岬石层较长，南岬收成台，外棱取低于洞顶的破折势。
    for i,j,y in ((3,-14,71),(4,-14,71),(4,-13,72),(6,-13,72),(7,-11,73),(6,-11,73),
                   (7,11,73),(5,13,72),(9,10,70)):
        b.set(x+i,y,z+j,'andesite_slab')
    # 二仙洞南口。遗址图1贴水横石压在挑檐下，沿洞壁留一条
    # 宽一格的退台。只削南肩内侧，不通山后。细部坡级为游览推定。
    # 原水槽至 c-1 止。c 行的底全为青石，滴水石和两处水盒不动。
    c=z+8
    b.set(x+1,66,c,'mossy_cobblestone_slab')
    b.fill(x+2,66,c,x+5,66,c,'andesite')
    b.set(x+6,67,c,'andesite_slab')
    b.fill(x+4,67,c,x+5,68,c,'cave_air')
    # 南肩第一块原生草皮高出石唇一格，削到下层青石，接两级半砖。
    b.fill(x+6,68,c,x+10,68,c,'cave_air')
    b.fill(x+4,69,c,x+7,69,c,'air')
    for i in (2,3,4,5,6,7):
        b.set(x+i,70,c,'andesite' if i<=4 else 'tuff')
    # 岸外续短石唇，接南坡。保留起伏，不砌规整的穿山石梯。
    b.fill(x+10,67,c,x+12,67,c,'andesite')
    b.set(x+11,68,c,'andesite_slab')
    b.set(x+12,68,c,'mossy_cobblestone_slab')
    for i in (11,12):
        b.set(x+i,68,c+1,'andesite' if i==11 else 'mossy_cobblestone')
    # 152页128图1。北口外的横石并未在洞肩截断，低处折向东北，
    # 一层苍石近水，上层断续接草坡。沿岸线内缘，不截湿格，不抬山脊。
    # 每行是相对洞心的 z、石脚起止、接岸顶高。第二折留出原苇丛。
    for j,lo,hi,h in ((-11,10,11,67),(-12,10,11,67),(-13,11,12,66),
                      (-14,12,14,66),(-15,14,15,66),(-16,15,17,66),
                      (-17,17,17,66),(-18,17,21,66),(-19,21,23,66),
                      (-20,23,26,66),(-21,26,28,66),(-22,28,29,66)):
        for i in range(lo,hi+1):
            a,c0=x+i,z+j
            b.set(a,65,c0,'tuff' if j%3 else 'andesite')
            b.set(a,66,c0,'andesite' if (i-j)%5 else 'mossy_cobblestone')
            if h==67:b.set(a,h,c0,'andesite' if i==11 else 'tuff')
    # 近洞退一层承压，远端埋入岸坡，石面高低为游览取整。
    for i,j in ((11,-13),(12,-14),(13,-14),(17,-18),(18,-18),
                (21,-19),(23,-20),(24,-20),(28,-22),(29,-22)):
        b.set(x+i,67,z+j,'andesite_slab')
    # 南口旧横石下沿尚露出一截直立土芯。沿已露出水面的岩脚包回
    # 两格，只换水线和上皮，保留 x+10 的洞檐净空和五格宽的进口。
    for i,j in ((10,8),(11,8),(12,8),(13,8),(13,7),(14,7),(14,8)):
        b.set(x+i,65,z+j,'tuff')
        b.set(x+i,66,z+j,'andesite' if i!=12 else 'mossy_cobblestone')
    b.set(x+13,67,z+7,'andesite')
    b.set(x+13,67,z+8,'mossy_cobblestone')
    # 以一块半高石接南侧低滩，另一块消去北岬土肩处的整级高差。
    # 两条便道均为游览折算，不作旧栈道或洞后甬路。
    b.set(x+16,66,z+11,'andesite')
    b.set(x+16,67,z+11,'andesite_slab')
    b.set(x+7,67,z-16,'tuff')
    b.set(x+7,68,z-16,'andesite_slab')
    # R111。图152页128石层在低岸露顶。分段钉住原有干岸的土面，
    # 否则落在旧地表以下的青石会被重新计算的地皮覆住。
    # 用 land 控制土层，不往池中扩，石脚既有 Y65–67 和苇口不动。
    for j,lo,hi in ((-13,11,12),(-14,12,14),(-15,14,15),(-16,15,17),
                    (-17,17,17),(-18,17,21),(-19,21,23),(-20,23,26),
                    (-21,26,28),(-22,28,29)):
        b.land(x+lo,z+j,x+hi,z+j,66)
    b.land(2888,490,2890,490,67)
    b.land(2890,491,2890,493,67)
    # 南滩不铺长堤，砾坡只接至既有石蹬。南唇以两块短石收边。
    b.land(2897,517,2899,521,66)
    b.land(2897,516,2898,516,66)
    b.land(2896,518,2896,520,67)
    b.land(2895,515,2896,516,67)
    b.land(2894,513,2894,513,66)
    b.land(2893,513,2893,513,67)
    b.set(2898,66,517,'andesite')
    b.set(2897,66,516,'coarse_dirt')
    b.set(2898,66,516,'gravel')
    # 锁定转角至登记点的旧砾滩，避免新占地的邻距把它抬高。
    b.land(2897,522,2904,522,66)
    b.set(2904,66,522,'coarse_dirt')
    b.fill(2897,66,517,2897,66,521,'gravel')
    b.land(2896,517,2896,517,66)
    b.land(2894,517,2895,517,67)
    b.land(2894,514,2894,516,67)
    b.land(2893,514,2893,514,67)
    b.fill(2893,67,514,2894,67,514,'andesite')
    # 末石内折上坡，避开水线，接 Z477 旧线。不作历史石梯。
    # 北岸原草坡横向接通。坡脚重算会让两处落脚点低一格，按原线保留这一排干地，南侧仍随坡下降。
    b.land(2909,477,2927,477,68)
    b.land(2909,479,2909,483,67)
    b.set(2909,67,483,'tuff')
    b.set(2909,67,478,'andesite')
    b.set(2909,68,478,'andesite_slab')
    _moon_gallery(b)
    _moon_abutments150(b)
    # 东南湾口单券石桥，石额依传世实物，桥身尺寸和石额所置一侧从略。
    _walk(b,(819,423),(820,427),(823,433),(825,439),(831.5,439))
    _walk(b,(831.5,434),(831.5,429),(834,424))
    _moon_link(b)
    _yongjin(b)
    _yongjin_south159(b)
    _tree(b,803,407,'willow')
    _tree(b,787,422,'willow')
    _mark(b,'三潭印月',812,415.25,70)


def _barge(b,x,z,sign,kind):
    """参考周鲲六月景中近处长舱、稍远短舱及前排敞舟的相对长度。
    把有篷两船的舵置于翘起的后端。长短、泊向与通板均为观览推拟。
    """
    west=kind=='long'
    open_boat=kind=='open'
    half,radius,port={'long':(22,5,-11),'short':(12,3,-7),'open':(15,3,-8)}[kind]
    red='stripped_mangrove_log'
    side='dark_oak_planks' if west else ('mangrove_planks' if open_boat else 'spruce_planks')
    trim='dark_oak_slab' if west else 'mangrove_slab'
    # 舟形以各自的中心测量。移泊后舷口仍对北廊第六间，不漂移到柱下。
    def X(i):return x+(i-port-11)*sign
    for i in range(-half,half+1):
        a=X(i)
        t=half-abs(i)
        r=min(radius,1+(t+1)//2)
        rise=int(t<=3)+int(i<0 and t<=1 and not open_boat)
        b.fill(a,64,z-r,a,66,z+r,'spruce_planks')
        if t:b.fill(a,65,z-r+1,a,65,z+r-1,'cave_air')
        if rise:
            f='east' if i*sign>0 else 'west'
            b.fill(a,67,z-r,a,66+rise,z+r,side)
            if t in (3,1) and rise==(1 if t==3 else 2):
                b.fill(a,66+rise,z-r+1,a,66+rise,z+r-1,'spruce_stairs[facing='+f+']')
        for s in (-1,1):
            c=z+s*r
            b.fill(a,65,c,a,66+rise,c,side)
            if s==-1 and abs(i-port)<=1:continue
            if west and t>5:
                b.set(a,67,c,'mangrove_fence')
            else:
                b.set(a,67+rise,c,trim)
        if t==0:b.fill(a,65,z-r,a,66+rise,z+r,side)
    if not open_boat:
        # 四宜书屋绢本水面可辨尾舵。只类比单片、立杆和舵柄，不套用别舟的丈尺。
        b.fill(X(-half-1),66,z,X(-half-1),69,z,'stripped_dark_oak_log')
        b.fill(X(-half-1),65,z,X(-half-3),65,z,side)
        b.fill(X(-half-1),70,z,X(-half+1),70,z,'dark_oak_slab')
    # 三格净宽，靠岸端高三格。小舟舷窄，低端续平板到舷内侧。
    for j in range(10,radius,-1):
        y=67+(j-6)//2 if j>5 else 66
        block='spruce_stairs[facing=north]' if j in (10,8,6) else 'spruce_planks'
        b.fill(X(port-1),y,z-j,X(port+1),y,z-j,block)
        if j in (10,8,6):b.fill(X(port-1),y-1,z-j,X(port+1),y-1,z-j,'spruce_planks')
    if open_boat:
        for i in (-10,-3,4,10):
            for s in (-1,1):b.set(X(i),67,z+s*2,'spruce_slab')
        return
    post=red if west else 'stripped_spruce_log'
    beam=post+'[axis=x]'
    # 大舟取朱格长舱和两端敞棚。小舟取浅木分格窗，露出两端短甲板。
    lo,hi=(-9,6) if west else (-4,4)
    axes=(-15,-9,-4,1,6,11) if west else (lo,hi)
    w=4 if west else 3
    e=72 if west else 71
    for s in (-1,1):
        c=z+s*w
        b.fill(X(axes[0]),e-1,c,X(axes[-1]),e-1,c,beam)
        b.fill(X(lo),67,c,X(hi),67,c,'mangrove_planks' if west else 'spruce_planks')
        b.fill(X(lo),68,c,X(hi),e-2,c,'white_stained_glass_pane' if west else 'yellow_stained_glass_pane')
        if west:b.fill(X(lo+1),69,c,X(hi-1),69,c,'mangrove_trapdoor[half=bottom]')
        for i in ((-7,-2,3) if west else (-1,1)):
            b.fill(X(i),68,c,X(i),e-2,c,post)
        if west:
            for i in (-8,-3,2):
                for h in (68,70):b.set(X(i),h,c,'white_terracotta')
        for i in axes:b.fill(X(i),67,c,X(i),e-1,c,post)
        for i in (lo,hi):
            b.fill(X(i),67,z+2*s,X(i),e-2,c,post)
            if west:b.fill(X(i),68,z+3*s,X(i),e-2,z+3*s,'spruce_fence')
        b.fill(X(lo+1),67,c-s,X(hi-1),67,c-s,'dark_oak_slab')
    for i in axes:b.fill(X(i),e-1,z-w-1,X(i),e-1,z+w+1,post+'[axis=z]')
    l,r=axes[0]-1,axes[-1]+1
    for i in range(l,r+1):
        for j in range(-w-1,w+2):
            a=X(i)
            if abs(j)==w+1:
                b.set(a,e,z+j,'dark_oak_planks' if west else 'spruce_slab')
                if west and i in (l,r):b.set(a,e+1,z+j,'mangrove_slab')
            else:
                b.set(a,e,z+j,'dark_oak_planks' if west else 'spruce_planks')
                if abs(j)<=w-2:b.set(a,e+1,z+j,'mangrove_slab' if west else 'oak_slab')
                if west and i in (l,r):b.set(a,e+1,z+j,'dark_oak_slab')
    if west:
        for i in (-12,-6,4,9):b.set(X(i),71,z,'lantern[hanging=true]')
    else:
        b.fill(X(0),70,z-3,X(0),70,z+3,'stripped_spruce_log[axis=z]')
        b.set(X(0),69,z,'lantern[hanging=true]')


def _berth_tiles(b,x,c,x2):
    """纵廊坡脚退半级，脊下留出抬梁空间。c 为纵脊。"""
    for j in range(-4,5):
        d=abs(j)
        if d==4:
            b.fill(x,76,c+j,x2,76,c+j,'deepslate_tile_slab')
            continue
        if d in (1,2):
            b.fill(x,78-d,c+j,x2,78-d,c+j,'dark_oak_log[axis=x]')
        elif not d:
            b.fill(x,78,c,x2,78,c,'dark_oak_log[axis=x]')
        b.fill(x,79-d,c+j,x2,79-d,c+j,'deepslate_tiles')
        if d in (0,3):
            b.fill(x,80-d,c+j,x2,80-d,c+j,'deepslate_tile_slab' if d else 'polished_deepslate_slab')


def _wharf_end(b,x,z,s,sign):
    """样1704槽口两道板山各自收头。出檐和木格取通风之意，门前不跨梁。"""
    a=x+37*sign
    c=z+12*s
    b.fill(a,66,z+13*s,a,68,z+15*s,STONE)
    b.fill(a,68,z+11*s,a,68,z+12*s,'dark_oak_log[axis=z]')
    for q in (z+11*s,z+15*s):
        b.fill(a,67,q,a,69,q,'dark_oak_log')
    for j in (-2*s,3*s):
        b.fill(a,75,c+j,a+2*sign,75,c+j,'dark_oak_log[axis=x]')
        b.set(a+sign,74,c+j,'spruce_stairs[facing='+('west' if sign>0 else 'east')+',half=top]')
    # 板山在柱线上，伸出的两格只走檩、瓦和博风边。两侧留束口，内设窄透格。
    for j in range(-2,3):
        d=abs(j)
        b.fill(a,76,c+j,a,78-d,c+j,'spruce_planks')
        if d==1:b.set(a,76,c+j,'dark_oak_fence')
        if not d:b.fill(a,76,c,a,78,c,'stripped_spruce_log')
        b.fill(a+sign,78-d,c+j,a+2*sign,78-d,c+j,'spruce_log[axis=x]')
    b.fill(a+2*sign,75,c-3,a+2*sign,75,c+3,'stripped_spruce_log[axis=z]')
    for j in (-2,2):b.set(a+2*sign,76,c+j,'stripped_spruce_log[axis=z]')


def _quay_side(b,x,z,s,sign):
    """每座十三间。槛外挑枕承板，保留长舟最宽处两边各一格明隙。"""
    c=z+12*s
    # 样1704、1203槽内露水比原模型窄。挪板边不挪水桩和六间下船口。
    land,pile,inner,lip=(z+j*s for j in (15,11,10,7))
    axes=[x+sign*(round(i*74/13)-37) for i in range(14)]
    lo,hi=x-37,x+37
    # 旧石基、原桩位与水线不动。图19分格带与两带间隙的比例见本区实测。
    b.fill(lo,63,c+s,hi,68,land,STONE)
    # 露在水下的内侧一面收在旧石脚上，最底层随床埋入。横向错开，柱位照旧。
    skin=('stone','andesite','stone','tuff','cobblestone','andesite','stone')
    for u in range(lo,hi+1):
        for h in (63,64,65):
            b.set(u,h,c+s,skin[((u+h+s)//3+2*h+z)%len(skin)])
    b.fill(lo,68,c,hi,68,pile,'dark_oak_log[axis=x]')
    b.fill(lo,69,land,hi,69,pile,STONE)
    b.fill(lo,69,c+s,hi,69,c+s,SILL)
    b.fill(lo,67,pile,hi,67,pile,'dark_oak_log[axis=x]')
    for i,a in enumerate(axes):
        for q in (land,pile):b.fill(a,61,q,a,68,q,'dark_oak_log')
        # 柱脚下双横承，小挑头留一格。尾间要与横廊共柱。
        b.fill(a,68,pile,a,68,lip,'dark_oak_log[axis=z]')
        b.fill(a,69,pile,a,69,lip,'stripped_spruce_log[axis=z]')
        # 桩头下承挑枕，短木与压边枋在过板处断开，不伸至水下。
        b.fill(a,67,pile-s,a,67,inner-s,'stripped_dark_oak_log[axis=z]')
        b.set(a,67,lip+s,'dark_oak_stairs[facing='+('north' if s<0 else 'south')+',half=top]')
        if i==13:continue
        adj=axes[i+1]
        l,r=sorted((a+sign,adj-sign))
        # 第六间顺着原来的三格通板降至舷口，东南空坞同一处为放舟木级。
        port=i==5 and s<0
        for u in range(l,r+1):
            if port and l<u<r:
                b.set(u,69,pile,'spruce_planks')
                continue
            b.fill(u,68,lip+s,u,68,pile-s,'dark_oak_log[axis=x]')
            b.set(u,68,lip,'stripped_spruce_log[axis=x]')
            b.fill(u,69,pile,u,69,lip+s,'spruce_planks')
            b.set(u,69,lip,'stripped_dark_oak_log[axis=x]')
        if port:
            for u in (l,r):
                b.fill(u,68,pile,u,68,lip,'dark_oak_log[axis=z]')
                b.fill(u,69,pile,u,69,lip,'dark_oak_planks')
                b.fill(u,70,pile-s,u,70,lip,'spruce_fence')
        # 靠岸仍每三间开口。端部木格照旧不封死。
        if i in (0,3,6,9):
            f='north' if s>0 else 'south'
            b.fill(l,68,land+s,r,68,land+s,'andesite')
            b.fill(l,69,land+s,r,69,land+s,'stone_brick_stairs[facing='+f+']')
            for u in (l,r):
                b.set(u,74,land,'dark_oak_stairs[facing='+('west' if u==l else 'east')+',half=top]')
        else:
            b.fill(l,70,land,r,70,land,'mud_bricks')
            b.fill(l,71,land,r,71,land,'spruce_planks')
            b.fill(l,72,land,r,73,land,'spruce_fence')
            if i!=12:
                for u in (l,r):b.fill(u,72,land,u,73,land,'spruce_planks')
            b.fill(l,74,land,r,74,land,'dark_oak_log[axis=x]')
    # 同治十二年拆料折只证有大柁。逐榀抬梁，不引申出横跨槽口的闸扇或吊机。
    for v in (inner,land):b.fill(lo,75,v,hi,75,v,'dark_oak_log[axis=x]')
    _berth_tiles(b,lo,c,hi)
    for i,a in enumerate(axes):
        for q in (land,inner):
            if not i and q==inner:continue
            b.set(a,70,q,'smooth_stone')
            b.fill(a,71,q,a,74,q,'stripped_spruce_log')
        b.fill(a,75,c-4,a,75,c+4,'stripped_spruce_log[axis=z]')
        for j in (-1,1):
            knee=c+(2 if j==s else 1)*j
            b.set(a,74,knee,'spruce_stairs[facing='+('north' if j<0 else 'south')+',half=top]')
            b.fill(a,76,c+j,a,76,c+2*j,'stripped_spruce_log')
        b.fill(a,77,c-1,a,77,c+1,'stripped_spruce_log[axis=z]')
        b.set(a,78,c,'stripped_spruce_log')
        if i in (2,5,8,11):b.set(a,74,c,'lantern[hanging=true]')
    _wharf_end(b,x,z,s,sign)
    _berth_tiles(b,axes[-1]+sign,c,axes[-1]+2*sign)


def _dock_skin(b,x,z,sign):
    """端廊连两列纵檐，外檐中央开门。西通窄岸，东尾各自下地。"""
    tail=x-37*sign
    outside=tail-2*sign
    inside=tail+2*sign
    b.fill(outside,69,z-13,inside,69,z+13,STONE)
    b.fill(tail,69,z-13,tail,69,z+13,SILL)
    # 两肩仍为岸台。水下只保留与承枋上柱位对应的点支承，撤掉中间伸到槽里的砖肋。
    for j in (-13,13):
        b.fill(outside,61,z+j,inside,68,z+j,STONE)
        # 从纵岸转至坞尾，水面下收在两肩和三座独立承座，不能以砖面横截槽底。
        for y in (63,64,65):
            b.fill(tail+sign,y,z+j,inside,y,z+j,'stone' if y==64 else 'andesite')
    for j in (-7,0,7):
        b.fill(outside,61,z+j,tail,67,z+j,STONE)
        b.fill(tail,63,z+j,tail,65,z+j,'andesite')
        b.set(tail,64,z+j,'tuff')
        b.fill(inside,61,z+j,inside,67,z+j,'dark_oak_log')
    for u in (outside,inside):
        b.fill(u,68,z-11,u,68,z+11,'dark_oak_log[axis=z]')
        b.fill(u,75,z-12,u,75,z+12,'dark_oak_log[axis=z]')
    for j in (-7,0,7):
        b.fill(outside,68,z+j,inside,68,z+j,'stripped_dark_oak_log[axis=x]')
        b.fill(tail-3,75,z+j,tail+3,75,z+j,'stripped_spruce_log[axis=x]')
        if j:b.set(tail,74,z+j,'lantern[hanging=true]')
    for side in (-1,1):
        q=z+10*side
        b.fill(outside,75,q,inside,75,q,'dark_oak_log[axis=x]')
        for u in (inside,outside):
            b.set(u,70,q,'smooth_stone')
            b.fill(u,71,q,u,74,q,'stripped_spruce_log')
        for q in range(3,10):
            c=z+q*side
            b.set(outside,70,c,STONE)
            b.fill(outside,71,c,outside,72,c,'spruce_planks')
            b.set(outside,73,c,'dark_oak_fence')
            b.set(outside,74,c,'stripped_dark_oak_log[axis=z]')
        j=z+3*side
        b.fill(outside,70,j,outside,74,j,'stripped_spruce_log')
        b.fill(tail,74,j,inside,74,j,'stripped_spruce_log[axis=x]')
        b.set(outside,74,j-side,'spruce_stairs[facing='+('south' if side>0 else 'north')+',half=top]')
    for j in (-7,0,7):
        for q in (outside,inside):
            if q==outside and j==0:continue
            b.set(q,70,z+j,'smooth_stone')
            b.fill(q,71,z+j,q,74,z+j,'stripped_spruce_log')
    # 四角取横脊或纵脊的较高坡。外折角随坡脚一同回折。
    for u in range(-3,4):
        for v in range(-16,17):
            t=tail+u*sign
            c=z+v
            h=min(abs(u)+1,abs(abs(v)-12)) if u>=0 else abs(u)+1
            if abs(v)>12:h=max(abs(v)-12,max(0,-u))
            if h>=4:
                b.set(t,76,c,'deepslate_tile_slab')
                continue
            b.fill(t,76,c,t,79-h,c,'dark_oak_log[axis=z]')
            b.set(t,79-h,c,'deepslate_tiles')
            if h==3:b.set(t,77,c,'deepslate_tile_slab')
            if h==0:b.set(t,80,c,'polished_deepslate_slab')
            if h==1 and u==0:b.set(t,79,c,'polished_deepslate_slab')
    if sign<0:
        # 样043-1、1370与1203，东尾相离。各接回后岸，踏步级数为推拟。
        b.fill(outside+1,69,z-2,outside+1,69,z+2,'stone_brick_stairs[facing=west]')
        b.fill(outside+1,68,z-2,outside+3,68,z+2,'andesite')
    # 两侧分格带到槽尾折回，槽尾实线较粗。承枋沿水面回折，不封槽。
    # 门开在后岸一侧，仅为通行所拟。五格门洞上显过梁和短枋，护住两侧板墙。
    b.fill(outside,74,z-3,outside,74,z+3,'stripped_dark_oak_log[axis=z]')
    for j in (-1,1):
        u=z+3*j
        b.set(outside,70,u,'polished_andesite')
        b.set(outside,73,u-j,'spruce_stairs[facing='+('north' if j<0 else 'south')+',half=top]')
        b.fill(outside,71,z+4*j,outside,73,z+4*j,'stripped_spruce_log')
        b.fill(outside,72,z+5*j,outside,73,z+6*j,'spruce_fence')
        b.fill(outside,71,z+5*j,outside,71,z+6*j,'spruce_log[axis=z]')
        b.fill(outside,74,u,outside-2*sign,74,u,'spruce_log[axis=x]')
        b.set(outside-sign,73,u,'spruce_stairs[half=top,facing='+('east' if sign>0 else 'west')+']')
        # 两尾与纵檐收榫。靠水的内沿到桩头为止，尾间两列柱下都能绕行。
        b.fill(inside,69,z+j,inside,69,z+j*9,'stripped_dark_oak_log[axis=z]')
        b.fill(inside,74,z+j,inside,74,z+6*j,'stripped_spruce_log[axis=z]')
        b.fill(inside,74,z+8*j,inside,74,z+9*j,'stripped_spruce_log[axis=z]')
        for w in (inside,outside):
            for v in (-1,1):
                b.set(w,74,z+(7+v)*j,'spruce_stairs[facing='+('south' if v*j<0 else 'north')+',half=top]')
    if sign<0:
        # 图75、84东两尾的岸线向内收束。门外各自设平石，岸上仍以土路过渡。
        for j in (-1,1):
            b.fill(outside+2,68,z+j*3,outside+3,68,z+j*3,SILL)
            b.set(outside+1,69,z+3*j,'polished_andesite_slab')
            b.set(outside+1,68,z+3*j,'andesite')
        b.fill(outside+2,68,z-2,outside+2,68,z+2,'smooth_stone')
        b.fill(outside+3,68,z-1,outside+4,68,z+1,SILL)
    if sign<0 and z==552:
        # 东南空槽留出长达十三间的水面。木级在北岸，低平台距水面一格。
        # 保留原第六间踏位。两旁以斜枕挂靠纵枋，前三踏下各一道穿枋，
        # 末级、平台共一层板。下留空，不在槽中垒木台或加水桩。做法推拟。
        for j in range(3):
            v=z-10+j
            b.fill(x+5,69-j,v,x+7,69-j,v,'spruce_stairs[facing=north]')
            b.fill(x+4,68-j,v,x+8,68-j,v,'stripped_spruce_log[axis=x]')
        b.fill(x+5,66,z-7,x+7,66,z-7,'spruce_planks')
        for q in (x+4,x+8):
            for j in range(3):
                b.set(q,69-j,z-10+j,'dark_oak_log[axis=z]')
                if j<2:b.set(q,67-j,z-10+j,'dark_oak_stairs[facing=north,half=top]')
            b.set(q,66,z-7,'dark_oak_log[axis=z]')
            for j in range(4):b.set(q,70-j,z-10+j,'spruce_fence')
        b.fill(x+5,66,z-6,x+7,66,z-6,'spruce_planks')


def _berth_house(b,axes,c,toward,doors):
    """北岸排房。图19前排二十间，通面阔与进深比约21∶1，两檐柱轴距六格。"""
    from timber import _Frame,_roof
    lo,hi=axes[0],axes[-1]
    x=(lo+hi)//2
    wood='stripped_spruce_log'
    beam=wood+'[axis=x]'
    long=len(axes)>8
    b.fill(lo,69,c-3,hi,69,c+3,STONE)
    b.fill(lo+1,69,c-2,hi-1,69,c+2,'spruce_planks')
    for a in (lo,hi):
        b.fill(a,70,c-3,a,74,c+3,'white_terracotta')
        b.fill(a,70,c-3,a,70,c+3,'mud_bricks')
    for i,a in enumerate(axes):
        b.fill(a,75,c-4,a,75,c+4,wood+'[axis=z]')
        for s in (-1,1):
            q=c+s*3
            b.set(a,70,q,'smooth_stone')
            b.fill(a,71,q,a,74,q,wood)
            if i not in (0,len(axes)-1):
                f='south' if s>0 else 'north'
                b.set(a,74,q-s,'spruce_stairs[facing='+f+',half=top]')
                b.set(a,74,q+s,'spruce_stairs[facing='+('north' if s>0 else 'south')+',half=top]')
    for s in (-1,1):
        z=c+s*3
        b.fill(lo,75,z,hi,75,z,'dark_oak_log[axis=x]')
        for i,(a,d) in enumerate(zip(axes,axes[1:])):
            u=(a+d)//2
            b.fill(a+1,74,z,d-1,74,z,beam)
            if i in doors and (s==toward or long):
                b.fill(a+1,70,z,u-2,73,z,'spruce_planks')
                b.fill(u+2,70,z,d-1,73,z,'spruce_planks')
                b.fill(u-1,69,z+s,u+1,69,z+s,'stone_brick_stairs[facing='+('north' if s>0 else 'south')+']')
                b.fill(u-1,69,z,u+1,69,z,SILL)
                b.fill(u-1,73,z,u+1,73,z,'dark_oak_log[axis=x]')
                continue
            b.fill(a+1,70,z,d-1,73,z,'white_terracotta')
            b.fill(a+1,70,z,d-1,70,z,'mud_bricks')
            if s==toward or long:
                # 槛窗降低一格，室内平视可见院墙和临水一面。窗格、披水与过梁推拟。
                b.fill(a+2,71,z,d-2,72,z,'white_stained_glass_pane')
                b.fill(a+2,73,z,d-2,73,z,'spruce_fence')
                b.fill(a+2,71,z+s,d-2,71,z+s,'spruce_slab')
                b.fill(u,71,z,u,73,z,wood)
    _roof(_Frame(b,x,c,'s'),76,hi-lo+1,7,2,'gable','gray','service',tuple(q-x for q in axes))
    # 长房按五间为一段，两边板隔间留横向通道，四道穿门前后相对。
    if long:
        for a in axes[5:-1:5]:
            for s in (-1,1):
                b.fill(a,70,c+s*2,a,74,c+s*2,'spruce_planks')
                b.fill(a,72,c+s*2,a,73,c+s*2,'spruce_fence')
            b.fill(a,74,c-2,a,74,c+2,wood+'[axis=z]')
            b.fill(a,69,c-2,a,69,c+2,'dark_oak_log[axis=z]')
        for i in doors:
            for a in (axes[i-1],axes[i+2]):b.set(a,74,c,'lantern[hanging=true]')
    else:
        b.set(axes[len(axes)//2],74,c,'lantern[hanging=true]')
    # 逐榀靠前后檐出头，长房和短排均收在各自山墙。中柱两旁留空通行。
    for a in axes[1:-1]:
        for sign in (-1,1):
            q=c+2*sign
            b.set(a,76,q,'stripped_spruce_log')
            b.set(a,76,q-sign,'spruce_stairs[facing='+('north' if sign<0 else 'south')+',half=top]')
        b.fill(a,77,c-1,a,77,c+1,'stripped_spruce_log[axis=z]')
    for sign in (-1,1):
        q=c+3*sign
        # 门上横披改作透格，墙脚以上将窗格收进槛框。内外均能看清柱间。
        for i in doors:
            if sign!=toward and not long:continue
            a,d=axes[i],axes[i+1]
            u=(a+d)//2
            b.fill(u-1,74,q,u+1,74,q,'spruce_fence')
            for j in (-1,1):
                b.fill(u+2*j,70,q,u+2*j,73,q,'stripped_dark_oak_log')
                b.set(u+j,73,q+sign,'spruce_stairs[facing='+('north' if sign>0 else 'south')+',half=top]')
        for i,(a,d) in enumerate(zip(axes,axes[1:])):
            if i in doors or sign!=toward and not long:continue
            b.fill(a+2,70,q,d-2,70,q,'stripped_spruce_log[axis=x]')
            b.fill(a+2,72,q,d-2,72,q,'spruce_fence')
            b.fill(a+2,73,q,d-2,73,q,'stripped_spruce_log[axis=x]')
            b.fill((a+d)//2,71,q,(a+d)//2,72,q,'stripped_spruce_log')
    # 正中不设职掌或题额。短榻沿用旧位，低座两侧收腿，留过道。
    for a in (lo+2,hi-2):
        b.fill(a-1,70,c-2*toward,a+1,70,c-2*toward,'spruce_slab[type=top]')
        for j in (-1,1):
            f='east' if j>0 else 'west'
            b.set(a+j,70,c-2*toward,'spruce_stairs[half=top,facing='+f+']')


def _north_berths(b):
    """样1704图19、样1203图90。北院偏向东口，背近岗脚，南面贴岸。
    以图中廓线相对坞口配准。房间用途未详。地坪、短墙门和通行口取推拟。
    """
    west,east=2623,2749
    fore,aft=472,454
    axes=[west+round((east-west)*j/20) for j in range(21)]
    # 院内与池北岸本是两条横向通道。夯土道不伸入水边的自然斜坡。
    for z in (463,479):
        b.fill(west-4,68,z-1,east+4,68,z+1,'packed_mud')
        for x in range(west-4,east+5):
            if (x*17+z)%13<3:b.set(x,68,z+(1 if x%2 else -1),'coarse_dirt')
    for x in (west-3,east+3):
        b.fill(x-1,68,459,x+1,68,479,'packed_mud')
    # 在两侧短墙之间留净路。保留原经过北岸的东西步道。
    b.fill(2616,68,459,2760,68,459,'coarse_dirt')
    b.fill(west,68,fore-4,east,68,fore+4,'andesite')
    b.fill(west,68,fore-3,east,68,fore+3,'stone')
    for i in (2,7,12,17):
        u=(axes[i]+axes[i+1])//2
        b.fill(u-1,68,462,u+1,68,479,'packed_mud')
        for s in (-1,1):
            b.fill(u-1,68,fore+4*s,u+1,68,fore+5*s,'andesite')
            b.fill(u-1,68,fore+5*s,u+1,68,fore+5*s,SILL)
    _berth_house(b,axes,fore,1,(2,7,12,17))
    # 图19后排两、两、五、两。中间两段的山墙分收，不把中缝并作一间。
    for x,n,door in ((2629,2,1),(2677,2,0),(2703,5,2),(2743,2,0)):
        lo,hi=x-3*n,x+3*n
        b.fill(lo,68,aft-3,hi,68,aft+4,'andesite')
        u=lo+door*6+3
        b.fill(u-1,68,aft+4,u+1,68,aft+5,SILL)
        _berth_house(b,[lo+6*i for i in range(n+1)],aft,1,(door,))
    # 两端短墙的墨方可作门解。门偏向北两格让旧路穿过，门面宽度非图签尺寸。
    for x in (west,east):
        for z in range(aft+4,fore-3):
            if abs(z-461)>2:
                b.fill(x,69,z,x,72,z,'white_terracotta')
                b.set(x,69,z,'mud_bricks')
                b.set(x,73,z,'deepslate_tile_slab')
            if abs(z-461)==3:
                b.set(x,69,z,'smooth_stone')
                b.fill(x,70,z,x,72,z,'stripped_spruce_log')
            if abs(z-461)<=3:
                b.set(x,73,z,'dark_oak_log[axis=z]')
                b.fill(x-1,74,z,x+1,74,z,'deepslate_tile_slab')
                b.set(x,74,z,'deepslate_tiles')
            if abs(z-461)==2:
                f='north' if z<461 else 'south'
                b.set(x,72,z,'spruce_stairs[facing='+f+',half=top]')
        b.fill(x-1,68,459,x+1,68,463,SILL)
    # 接回北岸原站位。两次降坡各取一阶，不加埠头，不动水下岸脚。
    for z,h in ((481,68),(484,67)):
        b.fill(2716,h-1,z,2718,h-1,z+2,'andesite')
        b.fill(2716,h,z,2718,h,z,'stone_brick_stairs[facing=north]')
    b.fill(2716,66,487,2718,66,487,'andesite')
    b.fill(2716,68,482,2718,68,487,'cave_air')
    b.fill(2716,67,485,2718,67,487,'cave_air')
    # 只退既有陆岸的草皮。水线始于 Z488，最后三级下的旧岸脚及 Y65 以下不改。


def _anlan_main(b):
    """样1704图19五间，前后檐各出一廊。沿原横廊的靠院柱列留通口。"""
    from timber import _Frame,_facade,_post,_brackets,_roof,_hang
    t=_Frame(b,2472,440,'s')
    cols=(-15,-9,-3,3,9,15)
    t.f(-16,69,-7,16,69,7,'smooth_stone')
    t.f(-15,69,-6,15,69,6,'spruce_planks')
    # 北面已经与横廊同高，不再从书屋向北压一步石阶。
    t.f(-2,69,8,2,69,8,'stone_brick_stairs[facing=north]')
    for side in (-1,1):
        u=15*side
        t.f(u,70,-4,u,70,4,STONE)
        t.f(u,71,-4,u,74,4,'white_terracotta')
        t.f(u,72,-1,u,73,1,'white_stained_glass_pane')
        t.f(u,71,0,u,74,0,'dark_oak_log')
        t.f(u,75,-4,u,75,4,t.beam('spruce_log',1))
    for side in (-1,1):
        j=6*side
        _facade(t,cols,4*side,70,76,2,'study',False)
        t.f(-15,74,j,15,74,j,GREEN)
        t.f(-15,75,j,15,75,j,t.beam('spruce_log'))
        for i in cols:_post(t,i,j,70,76,'stripped_warped_stem','smooth_stone',GREEN)
        _brackets(t,cols,j,side,70,76,'study',2)
    for i in cols:
        t.f(i,75,-6,i,75,6,t.beam('spruce_log',1))
        if abs(i)<15:_hang(b,2472+i,74,440)
    _roof(t,76,31,13,2,'xie','gray','study',cols)
    _tablet(b,2472,74,446,'四宜書屋')
    # 仍用原两端书格、案和座的示意。书格靠山墙两端，避开两条窗槛。
    for i in (-14,14):
        for j in (-3,2):
            t.f(i,70,j,i,72,j+1,'bookshelf')
    for i in (-11,10):
        t.f(i-1,70,0,i+1,70,0,'dark_oak_slab[type=top]')
        for dx in (-2,2):
            t.s(i+dx,70,0,'dark_oak_stairs[facing=%s,half=top]'%('west' if dx>0 else 'east'))
        t.s(i-1,71,0,'flower_pot')
        t.s(i,70,-1,'spruce_stairs[facing=north]')
    t.s(-13,70,1,'lectern[facing=south]')


def _feidi_frame(b,x,z):
    """图19东院山中小长方。旧方攒尖压短南北向一对柱，仍留两端远眺。"""
    from timber import _Frame,_post,_roof,_hang
    t=_Frame(b,x,z,'s')
    t.f(-4,73,-3,4,73,3,STONE)
    for s in (-1,1):
        t.f(4*s,74,-3,4*s,74,3,'dark_oak_fence')
        t.f(4*s,78,-3,4*s,78,3,GREEN)
        t.f(4*s,79,-3,4*s,79,3,t.beam('dark_oak_log',1))
        t.f(-4,78,3*s,4,78,3*s,GREEN)
        t.f(-4,79,3*s,4,79,3*s,t.beam('dark_oak_log'))
        t.f(3*s,74,-1,3*s,74,1,'spruce_slab')
        for i in (-4,4):
            _post(t,i,3*s,74,80,'stripped_mangrove_log','smooth_stone',GREEN)
            t.s(i,79,4*s,t.stairs('dark_oak',2 if s>0 else 0,True))
            t.s(i+i//4,79,3*s,t.stairs('dark_oak',1 if i>0 else 3,True))
    t.f(0,79,-3,0,79,3,t.beam('dark_oak_log',1))
    t.f(-4,79,0,4,79,0,t.beam('dark_oak_log'))
    _hang(b,x,78,z)
    # 仅按长方柱列拟四坡短脊，图上没有屋面做法。
    _roof(t,80,9,7,2,'hip','gray','garden',(-4,0,4))


def _feidi(b):
    """飞睇亭。图19山中横长的小方框。叠山留北望视野，南门拾级登亭。"""
    x,z=2502,450
    _mound(b,689.5,400.5,10,11,4)
    _rock(b,688,399.5,6,2,y=71)
    _rock(b,691.5,401,5,2,y=71)
    # 宽于进深的石坪，南阶接原山路。北面踏步下另补础石。
    for i in range(-6,7):
        for j in range(-5,6):
            if abs(i)==6 and abs(j)==5:continue
            b.fill(x+i,69,z+j,x+i,72,z+j,'andesite' if abs(i)==6 else 'stone')
            if abs(i)==6 or abs(j)==5:
                b.set(x+i,71,z+j,'tuff' if (i-j)%3 else 'mossy_cobblestone')
                b.set(x+i,72,z+j,'stone_bricks')
            b.set(x+i,73,z+j,'smooth_stone')
            b.fill(x+i,74,z+j,x+i,77,z+j,'air')
    # 叠石向两侧退让，不压西墙门和亭内坐凳。
    for s in (-1,1):
        for a,d,h in ((7,1,5),(7,3,4),(8,3,3),(8,2,4),(7,4,4),(6,5,4),(5,6,3),(4,6,2),(4,7,1)):
            i=x+a*s
            for t in (-1,1):
                j=z+t*d
                m=h-1 if t==s and h>2 else h
                b.fill(i,69,j,i,68+m,j,'tuff' if a%2 else 'stone')
                b.set(i,68+m,j,'andesite' if d%3 else 'mossy_cobblestone')
    _feidi_frame(b,x,z)
    for s in (-1,1):
        b.fill(x-2,69,z+6*s,x+2,72,z+6*s,'stone')
        b.fill(x-2,73,z+6*s,x+2,73,z+6*s,'stone_brick_stairs[facing='+('north' if s>0 else 'south')+']')
        for i in range(3):
            for t in (-1,1):
                a=x+t*(3+i)
                b.set(a,74,z+5*s,'stone_brick_wall' if i else 'andesite')
        b.fill(x+6*s,74,z-4,x+6*s,74,z+4,'stone_brick_wall')
    # 南面原有一级被石坪补强层截断，北面坡脚亦缺末级。
    # 避让东西叠石，南北中路均五级三格宽，脚高69至74。
    for s in (-1,1):
        for j in range(6,11):
            y=79-j
            u=z+s*j
            if y>69:b.fill(x-1,69,u,x+1,y-1,u,'stone')
            b.fill(x-1,y,u,x+1,y,u,'stone_brick_stairs[facing='+('north' if s>0 else 'south')+']')
            b.fill(x-1,y+1,u,x+1,y+3,u,'air')
    # 西墙门内沿山脚南折的短径，保留东侧山石与旧院口。
    b.fill(2492,68,455,2493,68,461,SILL)
    b.fill(2494,68,460,2500,68,461,'andesite')
    b.fill(2501,68,461,2503,68,461,SILL)


def _anlan_east_return(b):
    """样1704图19。东隔线南折归屋，保留院中旧通口。北坡脚的踏步依实测高差推拟。"""
    # 北头已贴横廊柱，正宇东山窗下的台明边路照旧。
    _wall(b,(686.5,396),(686.5,401.25))
    # 对面三间退西。墙止于对房前檐线，循台明收至角柱，不再伸到山墙中段。
    wall(b,2490,69,459,2490,464)
    wall(b,2485,69,464,2490,464)
    b.set(2485,69,464,'smooth_stone')
    # 北廊靠院柱在2501、2506。跨一开间下阶，错西一格接飞睇亭北坡原石级。
    b.fill(2502,68,433,2505,68,433,'stone')
    b.fill(2502,69,433,2505,69,433,'stone_brick_stairs[facing=north]')
    b.fill(2502,68,434,2505,68,434,'smooth_stone')
    # 436、437两排已有山脚散石，原样留出，不掩现成石面。
    b.fill(2502,68,435,2504,68,435,'andesite')
    b.fill(2501,68,438,2503,68,438,'andesite')
    b.fill(2501,68,439,2503,68,439,SILL)
    # 亭前后上口均宽五格。南侧两边倒数第二级原被整砖截断，
    # 北侧两边仅余最高一级，以下就山补齐，原中间三列与石坪不动。
    for x in (2500,2504):
        b.set(x,72,457,'stone_brick_stairs[facing=north]')
        for j in range(4):
            b.fill(x,68,440+j,x,68+j,440+j,'stone')
            b.set(x,69+j,440+j,'stone_brick_stairs[facing=south]')


def _anlan_north_chambers128(b):
    """安澜园后院、北面水洲与洲东翼院。样1704、1196、1203和卷首相校。
    船坞以北的卧龙形山脚与后溪之间另有曲水。不以火前楼名分题这些屋。
    """
    from timber import _Frame, _roof

    def row(x,z,axis,cols,depth,f,eave,shore=False):
        # 以檐面向院，地盘的格不等同于题额。开门、背窗与花格只表示使用做法。
        a=cols[-1]
        t=_Frame(b,x,z,axis)
        t.f(-a,f-2,-depth,a,f-1,depth,STONE)
        t.f(1-a,f-1,1-depth,a-1,f-1,depth-1,'spruce_planks')
        for u in (-a,a):
            t.f(u,f,-depth,u,eave-2,depth,'white_terracotta')
            t.f(u,f,-depth,u,f,depth,STONE)
            t.f(u,eave-1,-depth,u,eave-1,depth,t.beam('stripped_spruce_log',1))
        for v in (-depth,depth):
            t.f(-a,f,v,a,eave-2,v,'white_terracotta')
            t.f(-a,f,v,a,f,v,STONE)
            t.f(-a,eave-2,v,a,eave-2,v,t.beam('stripped_spruce_log'))
            t.f(-a,eave-1,v,a,eave-1,v,t.beam('stripped_dark_oak_log'))
            for u,r in zip(cols,cols[1:]):
                middle=(u+r)//2
                if v>0 and u<0<=r:
                    t.f(middle-1,f,v,middle+1,eave-3,v,'air')
                    t.f(middle-1,f-1,v+1,middle+1,f-1,v+1,t.stairs('stone_brick',2))
                elif v>0 and shore:
                    # 朝河次间开敞，仅留两段短槛，背坡仍有格窗。
                    t.f(u+1,f,v,r-1,eave-3,v,'air')
                    t.f(u+1,f,v,r-1,f,v,'spruce_fence')
                else:
                    span=2 if r-u>=6 else 1
                    t.f(middle-span,f+1,v,middle+span,eave-3,v,'spruce_fence')
                    t.f(middle-span,f,v,middle+span,f,v,'stripped_spruce_log')
                    if v<0 and not shore:
                        t.f(middle,f+1,v,middle,eave-4,v,'air')
            for u in cols:
                t.s(u,f,v,SILL)
                t.f(u,f+1,v,u,eave-2,v,'stripped_dark_oak_log')
        for u in cols:
            t.f(u,eave-1,1-depth,u,eave-1,depth-1,t.beam('stripped_spruce_log',1))
        _roof(t,eave,2*a+1,2*depth+1,1,'juan' if shore else 'gable','gray','service',cols)
        t.s(0,eave-2,0,'lantern[hanging=true]')
        if 0 not in cols:
            # 灯下方留净空，将挂灯木向左右伸至相邻两榀，三者同高相接。
            l=max(u for u in cols if u<0)
            r=min(u for u in cols if u>0)
            t.f(l+1,eave-1,0,r-1,eave-1,0,t.beam('stripped_spruce_log'))



    def screen(*pts):
        # 连线遇门分段。可达口以石门槛和上楣标出，不穿旧墙。
        for (x,z),(a,c) in zip(pts,pts[1:]):
            assert x==a or z==c
            b.fill(x,69,z,a,69,c,STONE)
            b.fill(x,70,z,a,72,c,'white_terracotta')
            b.fill(x,73,z,a,73,c,'deepslate_tiles')
            b.fill(x,74,z,a,74,c,'deepslate_tile_slab')

    def lintel(x,z,side='s'):
        t=_Frame(b,x,z,side)
        for u in (-2,2):
            t.s(u,69,0,SILL)
            t.f(u,70,0,u,73,0,'stripped_dark_oak_log')
        t.f(-1,68,0,1,68,0,STONE)
        t.f(-3,73,0,3,73,0,t.beam('dark_oak_log'))
        t.f(-3,74,-1,3,74,1,'deepslate_tiles')
        t.f(-3,75,0,3,75,0,'deepslate_tile_slab')

    def foot(*pts):
        for (x,z),(a,c) in zip(pts,pts[1:]):
            for j in range(-1,2):
                dx,dz=(j,0) if x==a else (0,j)
                b.fill(x+dx,68,z+dz,a+dx,68,c+dz,'andesite' if j else 'polished_andesite')

    def rock(x,z,h,r):
        for i in range(h):
            b.set(x,68+i,z,('tuff','andesite','mossy_cobblestone','stone')[(x+z+i)%4])
            if i<h-1:b.set(x+r,68+i,z,'cobblestone')
            if i<h-2:b.set(x,68+i,z+1,'moss_block')

    # 西院：原先西纵房和五间正屋之间留成水口。旧图水线绕西山外，
    # 院内为石树。南边止于涵秋堂旧栈所接的湾口，旧折廊上不盖新瓦。
    for z in range(419,465):
        b.land(2408,z,2460 if z<440 else 2452,z)
    b.land(2396,425,2412,444)
    b.land(2411,444,2436,464)
    b.land(2414,465,2433,467)
    b.land(2417,468,2426,468,67)
    b.land(2410,465,2414,465)
    b.land(2411,466,2414,466,67)
    b.land(2424,465,2436,469)
    b.land(2425,470,2429,470,67)
    row(2404,436,'e',(-7,-2,2,7),4,70,76)
    gallery(b,2409,69,430,2442,430)
    screen((2409,434),(2412,434))
    screen((2412,438),(2412,452))
    lintel(2412,436,'e')
    screen((2412,460),(2412,463),(2427,463))
    lintel(2412,456,'e')
    screen((2412,453),(2412,454));screen((2412,458),(2412,459))
    screen((2427,463),(2427,468))
    foot((2413,456),(2421,456),(2421,459),(2432,459),(2432,456),(2447,456))
    foot((2421,456),(2421,447),(2417,447),(2417,436),(2410,436))
    foot((2417,436),(2417,434))
    for x in range(2416,2419):b.set(x,69,433,'stone_brick_stairs[facing=north]')
    for x,z,h,d in ((2426,440,4,1),(2427,441,3,1),(2428,439,5,1),
                    (2430,440,3,1),(2435,449,3,-1),(2433,450,4,-1),
                    (2428,454,3,1),(2417,452,2,-1)):
        rock(x,z,h,d)

    # 后院西段较长，五格屋、浅廊、三格屋和小院短屋分列。正宇以北
    # 细折线取露径。东边分格线另落纵廊，挨旧廊端接至东山院。
    b.land(2411,392,2517,417)
    b.land(2445,416,2476,426)
    b.land(2502,417,2517,426)
    row(2429,400,'s',(-15,-9,-3,3,9,15),5,70,77)
    gallery(b,2445,69,397,2468,397)
    row(2479,401,'s',(-10,-4,4,10),6,70,77)
    screen((2489,395),(2501,395),(2501,400))
    row(2501,405,'s',(-8,-3,3,8),4,70,76)
    gallery(b,2513,69,404,2513,426)
    b.fill(2512,69,427,2513,69,429,STONE)
    for x in (2512,2513,2514):b.set(x,69,403,'stone_brick_stairs[facing=south]')
    screen((2509,402),(2513,402),(2513,395),(2525,395))
    screen((2445,395),(2468,395))
    # 北面两座之间偏西见折径，绕草坪回到原横廊。
    foot((2429,407),(2429,412),(2452,412),(2452,403),(2450,403),(2450,401))
    foot((2452,412),(2452,416),(2456,416),(2456,420),(2461,420),(2461,425))
    foot((2452,412),(2479,412),(2479,408))
    foot((2479,412),(2501,412),(2501,411),(2509,411))
    for x,z,d in [(2450,400,'north'),(2461,427,'south')]:
        b.fill(x-1,69,z,x+1,69,z,'stone_brick_stairs[facing='+d+']')
    b.fill(2510,69,410,2510,69,412,'stone_brick_stairs[facing=east]')
    # 西山后短折墙。绕南侧来路留口，墙按山脚逐段退让。
    for x in range(2344,2414):
        z=405 if x<=2372 else 402 if x<2412 else 395
        h=68+round(max(0,1-abs(x-2356)/18)*2)
        for k in range(z,1+({2373:405,2412:402}.get(x,z))):
            b.land(x,k,x,k,h)
            b.set(x,h+1,k,STONE if h==68 else 'andesite')
            b.fill(x,h+2,k,x,h+4,k,'white_terracotta')
            b.set(x,h+5,k,'deepslate_tiles')
            b.set(x,h+6,k,'deepslate_tile_slab')
    b.land(2341,403,2347,417)
    b.land(2408,393,2412,407)
    b.land(2407,396,2407,401,67)
    screen((2344,405),(2344,429),(2336,429))
    # 东头小院绕冈，墙随房身错折。东南向止于原横路北侧，外侧路口通行。
    b.land(2515,392,2557,415)
    b.land(2558,400,2580,424)
    row(2535,399,'s',(-9,-3,3,9),4,70,76)
    screen((2544,395),(2554,395),(2554,404),(2557,404))
    row(2564,408,'s',(-7,0,7),4,70,76)
    screen((2571,407),(2578,407),(2578,414))
    row(2574,420,'w',(-5,5),4,70,76)
    screen((2578,426),(2578,430))
    lintel(2578,432,'w')
    screen((2578,434),(2578,444))
    foot((2535,405),(2535,410),(2520,410),(2520,415),(2517,415))
    b.fill(2516,69,413,2516,69,414,'stone_brick_stairs[facing=west]')
    for x,z,h,d in ((2526,419,4,1),(2528,419,3,1),(2530,418,4,1),
                    (2540,414,3,1),(2542,416,4,-1),(2553,421,4,1)):
        rock(x,z,h,d)

    # 安澜园北隔水。样1196三框列于洲上，样1704、1203再分格。
    # 用断面沿曲岸放坡。两处过水带取低板桥，明确留水，桩不作土堤。
    def shore(ends):
        for (z,x,a),(Z,X,A) in zip(ends,ends[1:]):
            for k in range(z,Z):
                p=(k-z)/(Z-z)
                i=round(x+(X-x)*p)
                j=round(a+(A-a)*p)
                h=min(68,66+k-ends[0][0],65+ends[-1][0]-k)
                b.land(i,k,j,k,h)
                b.land(i,k,i+1,k,66);b.land(j-1,k,j,k,66)
                b.land(i+2,k,i+2,k,min(h,67));b.land(j-2,k,j-2,k,min(h,67))
    shore(((294,2543,2563),(297,2542,2578),(300,2539,2591),
           (307,2536,2603),(313,2537,2610),(317,2537,2614),
           (322,2539,2616),(326,2550,2618),(331,2563,2620),
           (336,2575,2619),(339,2586,2616),(343,2602,2610)))
    shore(((327,2646,2654),(329,2638,2665),(334,2632,2672),
           (342,2629,2675),(349,2623,2679),(355,2617,2681),
           (363,2613,2681),(369,2625,2675),(376,2631,2671),
           (381,2641,2668)))
    # 南岸两翼从水边向南入山，南端落在原岸上，坡脚不跨越洲南水道。
    b.land(2629,339,2634,351)
    b.land(2633,361,2673,374)
    b.land(2639,375,2670,382)
    b.land(2504,309,2521,317)
    # 西桥引道与东角房檐下的旧土面高出一格。只固定各自脚边两三格，
    # 避免接入相邻院落后树缘、坡缘的再计算引起整级跳差。
    b.land(2503,298,2505,314)
    b.land(2567,425,2577,427)
    b.land(2567,415,2569,425)
    def crossing(a,c,z):
        b.land(a-5,z-4,a,z+4)
        b.land(c,z-4,c+5,z+4)
        b.water(a+1,z-4,c-1,z+4)
        b.fill(a-1,69,z-2,c+1,69,z+2,'spruce_planks')
        b.fill(a-2,69,z-1,a-2,69,z+1,'stone_brick_stairs[facing=east]')
        b.fill(c+2,69,z-1,c+2,69,z+1,'stone_brick_stairs[facing=west]')
        # 便桥面标高与岸阶不动。中枋、边枋与桥板齐上皮，在桥台和中桩处
        # 下挂短托木。水面至枋下保持三格，船从中桩两侧过。
        mid=(a+c)//2
        for j in (-2,0,2):
            timber='dark_oak_log[axis=x]' if j else 'stripped_spruce_log[axis=x]'
            b.fill(a+1,69,z+j,c-1,69,z+j,timber)
            for x in (a-1,a,a+1,mid-1,mid,mid+1,c-1,c,c+1):
                if j or a<x<c:b.set(x,68,z+j,timber)
            if not j:continue
            b.fill(a-1,70,z+j,c+1,70,z+j,'spruce_fence')
            for x in (a,mid,c):
                b.fill(x,68 if x!=mid else 63,z+j,x,70,z+j,'stripped_spruce_log')
                b.set(x,71,z+j,'spruce_slab')
        for x in (a,c):
            b.fill(x,66,z-1,x,68,z+1,STONE)
            b.fill(x,69,z-1,x,69,z+1,'polished_andesite')
    crossing(2521,2537,313)
    crossing(2616,2635,334)
    # 三处台明分开，东端一座临溪。中间短屋依两格留稍偏的门。
    row(2554,308,'s',(-10,-4,4,10),5,70,77)
    row(2579,316,'s',(-7,0,7),4,70,76)
    row(2602,327,'s',(-8,-3,3,8),4,70,76,True)
    foot((2540,313),(2542,313),(2542,319),(2554,319),(2554,315))
    foot((2554,319),(2567,319),(2567,324),(2575,324),(2575,322))
    foot((2575,324),(2589,324),(2589,334),(2613,334))
    for x,z,h,d in ((2542,305,3,1),(2569,303,4,1),(2571,302,3,1),
                    (2595,314,3,1),(2597,314,4,1),(2606,319,2,-1)):
        rock(x,z,h,d)
    # i61 是东翼局部，两翼夹一进，南端接横屋。院北过口据屋间短格。
    row(2641,355,'e',(-12,-7,-3,3,7,12),4,70,76)
    row(2665,355,'w',(-12,-7,-3,3,7,12),4,70,76)
    row(2653,372,'n',(-9,-3,3,9),4,70,76)
    screen((2641,343),(2651,343));screen((2655,343),(2665,343))
    lintel(2653,343)
    foot((2638,334),(2653,334),(2653,366))
    foot((2647,355),(2659,355))
    # 西南退向山麓，通道在屋外，沿水回廊口。
    foot((2632,354),(2632,338),(2643,338),(2643,334))
    foot((2632,354),(2632,367))
    for x,z,h,d in ((2658,339,3,1),(2660,339,2,1),(2673,353,3,1),(2674,355,3,1)):
        rock(x,z,h,d)

    # 山的南北两支留在院外。以 studyF 的陆地断面托坡，避免新墙保护区
    # 把原山冈削成夹道。以下断面、路石只为嵌回既有地形，并非清代测高。
    def slope(x0,z0,step,sections):
        for z in range(z0,z0+step*(len(sections)-1)):
            j,v=divmod(z-z0,step)
            last=0
            for x in range(x0,x0+step*(len(sections[0])-1)):
                i,u=divmod(x-x0,step)
                def part(t):
                    return (step-u)*t[i]+u*t[i+1]
                h=round(((step-v)*part(sections[j])+v*part(sections[j+1]))/(step*step))
                if h!=last:
                    if last>68:b.land(start,z,x-1,z,last)
                    start=x;last=h
            if last>68:b.land(start,z,x,z,last)

    slope(2344,405,5,(
        (68,68,69,69,69,69,68,68,68,68,68,68,68,68,68),
        (68,70,71,71,71,72,72,72,71,71,71,70,70,70,69),
        (68,72,74,74,74,74,73,73,73,72,72,71,70,69,69),
        (68,72,74,75,75,74,73,72,71,71,70,70,69,68,68),
        (68,71,72,73,73,72,71,70,70,69,69,68,68,68,68),
        (68,69,70,71,70,70,69,69,69,68,68,68,68,68,68)))
    slope(2578,365,5,(
        (68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68),
        (68,68,68,68,69,69,69,69,69,68,68,68,68,68,68,68,68,68,68,68,68,68,68),
        (68,68,69,69,71,71,71,71,70,70,69,68,68,68,68,68,68,68,68,68,68,68,68),
        (68,69,70,71,72,72,72,72,72,71,71,70,69,68,68,68,68,68,68,68,68,68,68),
        (68,71,71,72,73,73,74,73,73,72,72,72,71,70,68,68,68,68,68,68,68,68,68),
        (68,72,72,73,74,74,75,74,74,74,73,73,73,72,71,70,69,68,68,68,68,68,68),
        (68,72,73,74,75,75,76,75,75,75,74,74,74,74,73,72,72,71,70,69,68,68,68),
        (68,72,73,74,75,76,76,75,75,75,75,75,75,75,75,74,74,73,72,71,70,69,69),
        (68,71,73,74,75,75,74,74,74,74,74,74,74,74,74,74,74,73,72,71,70,69,69),
        (68,71,72,73,74,73,73,73,73,73,73,73,73,73,73,73,74,73,72,71,70,69,69),
        (68,71,72,73,73,72,72,72,73,72,72,72,72,72,72,72,73,73,73,72,71,71,69),
        (68,71,72,72,72,71,72,72,72,72,72,71,71,71,71,71,72,72,72,72,72,71,69),
        (68,70,70,70,70,70,70,70,70,70,70,70,69,69,70,70,70,70,70,70,70,70,69),
        (68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68,68)))
    b.land(2634,367,2671,377)
    b.land(2641,378,2665,381)
    # 洲东院西侧贴岸经山坳行走。沿溪行至低处，循东院外小坡上落。
    b.land(2614,366,2634,369)
    b.land(2624,363,2636,368)
    b.land(2560,366,2615,368)
    b.land(2560,367,2562,395)
    foot((2632,365),(2632,367),(2618,367))
    for x in range(2561,2585):
        h=68+sum(x>j for j in (2566,2572,2578,2582))
        b.land(x,394,x,396,h)
        if x in (2566,2572,2578,2582):
            b.fill(x,h+1,394,x,h+1,396,'andesite_stairs[facing=east]')
    for z in range(397,431):
        h=72-sum(z>=j for j in (417,421,424,427))
        b.land(2583,z,2585,z,h)
        if z in (417,421,424,427):
            b.fill(2583,h+1,z,2585,h+1,z,'andesite_stairs[facing=north]')
    b.land(2580,428,2585,432)
    b.land(2581,424,2582,426,69)

    # 水中小屿见卷首淡色圆斑，样1203上有一个极小方格。只起低石台，
    # 不把孤格径定作石灯、亭或另一座楼。背岸留水，不添路。
    for j in range(-6,7):
        radius=round(8.5*(1-j*j/49)**.5)
        a=2671-j//3
        b.land(a-radius,279+j,a+radius,279+j,66)
        if abs(j)<6:b.land(a-radius+2,279+j,a+radius-2,279+j,67)
        if abs(j)<4:b.land(a-radius+4,279+j,a+radius-4,279+j,68)
    b.fill(2670,68,278,2672,68,280,'andesite')
    b.fill(2670,69,278,2672,69,280,'stone_brick_slab')
    b.set(2671,69,279,SILL)
    b.set(2671,70,279,'stone_brick_slab')

    # 小丘复植。用地盘里的院石位置和原有山林范围，不按点数认树种。
    # 避免田土层在山脊下重整，根部接前述断面，叶避瓦檐与过桥口。
    for x,z,kind in (
            (2352,422,'pine'),(2359,414,'pine'),(2364,422,'pine'),
            (2373,416,'pine'),(2380,409,'pine'),(2382,422,'pine'),
            (2396,409,'pine'),(2405,415,'pine'),(2418,419,'flower'),
            (2435,418,'pine'),(2442,411,'flower'),(2467,417,'pine'),
            (2483,419,'flower'),(2494,417,'pine'),(2504,420,'pine'),
            (2421,441,'pine'),(2425,449,'pine'),(2440,443,'flower'),
            (2525,417,'pine'),(2536,422,'pine'),(2552,405,'flower'),
            (2550,425,'pine'),(2533,417,'pine'),
            (2585,390,'pine'),(2590,406,'pine'),(2594,394,'pine'),
            (2598,415,'pine'),(2606,405,'pine'),(2614,409,'pine'),
            (2596,381,'pine'),(2607,389,'pine'),(2617,384,'pine'),
            (2621,396,'pine'),(2629,402,'pine'),(2622,422,'pine'),
            (2635,411,'pine'),(2637,390,'pine'),(2646,398,'pine'),
            (2653,411,'pine'),(2662,395,'pine'),(2665,409,'pine'),
            (2673,414,'pine'),(2678,405,'pine'),(2647,422,'pine'),
            (2543,301,'pine'),(2569,305,'willow'),(2579,303,'pine'),
            (2591,318,'pine'),(2601,313,'willow'),(2615,328,'pine'),
            (2655,332,'pine'),(2673,346,'pine'),(2676,356,'willow')):
        h=next((v for a,c,A,C,v in reversed(b.lands) if a<=x<=A and c<=z<=C),68)
        if h>=68:_tree(b,x/4+64,z/4+288,kind,h+1)


def _north_creek_courts135(b):
    """样1704图19和样1203图90。北溪洲三处外线独立于北埂的堂、轩。
    西围南北及中围偏东短记试作墙门，东围南端以临水屋收口。无匾名。
    """
    def wall(*points):
        for (x,z),(a,c) in zip(points,points[1:]):
            assert x==a or z==c
            b.fill(x,69,z,a,69,c,STONE)
            b.fill(x,70,z,a,71,c,'white_terracotta')
            b.fill(x,72,z,a,72,c,'deepslate_tile_slab')

    def door(x,z):
        # 短记不另起门殿。门洞三个净格，槛石与原地齐，檐下净三格。
        for i in (-2,2):
            b.set(x+i,69,z,SILL)
            b.fill(x+i,70,z,x+i,71,z,'stripped_dark_oak_log')
        b.fill(x-1,68,z,x+1,68,z,SILL)
        b.fill(x-2,72,z,x+2,72,z,'stripped_spruce_log[axis=x]')
        for j,face in ((-1,'south'),(1,'north')):
            b.fill(x-2,73,z+j,x+2,73,z+j,'deepslate_tile_stairs[facing='+face+']')
        b.fill(x-2,73,z,x+2,73,z,'deepslate_tiles')
        b.fill(x-2,74,z,x+2,74,z,'deepslate_tile_slab')

    # 西院。北门偏西、南口就明间。树石夹在后角内外，西墙错半间
    # 抱石接西山，让开木桥踏出后折向南的旧路。东山外余两格通前后。
    wall((2550,299),(2545,299),(2545,301),(2544,301),(2544,302),(2541,302),
         (2541,310),(2543,310))
    wall((2544,314),(2544,317),(2552,317))
    wall((2554,299),(2567,299),(2567,317),(2556,317))
    door(2552,299)
    door(2554,317)

    # 中屋北线短记靠东。南线在旧蹬处作平槛，蹬前留一格转入，不再加门顶。
    wall((2582,307),(2570,307),(2570,323),(2573,323))
    wall((2586,307),(2592,307),(2592,323),(2577,323))
    b.fill(2574,68,323,2576,68,323,SILL)
    for x in (2573,2577):
        b.fill(x,69,323,x,71,323,STONE)
    door(2584,307)
    # 东屋后院与中院共用一段侧界。西墙收至屋身，东墙转角侧留入后场的空隙，南面敞槛看溪。
    wall((2592,316),(2609,316),(2609,321),(2612,321),
         (2612,324))
    wall((2612,327),(2612,328),(2611,328))
    wall((2592,323),(2592,328),(2593,328))


def _anlan(b):
    """北四宜书屋。取样1704图19火后平面，五间正宇和东边小山院分列。"""
    _land(b,683,398,694,407)
    _land(b,676,399,683,406)
    for u,v,rx,rz in ((682,398,16,7),(674,407,12,7),(665,402,5,10),
                      (668,417,11,5),(690,417,11,5),(682,395.5,29,2)):
        _pier(b,u,v,rx,rz,True)
    _gallery(b,(674.75,395.5),(692,395.5),(692,399))
    _walk(b,(682,399),(682,405),(682,408),(690,408))
    _walk(b,(676,402),(688,402))
    _anlan_main(b)
    _hall(b,674,407,23,13,3,'garden','juan')
    _hall(b,682,405,25,9,3,'study','juan',facing='n')
    _feidi(b)
    _anlan_east_return(b)
    _anlan_north_chambers128(b)
    _north_creek_courts135(b)
    _mark(b,'安澜园·四宜书屋',682,401.75)


def _dock_west_range(b):
    """样1704图19，西尾接续窄带之外有纵列六格。样1203在同处仍见短排。
    槽尾后按岸路相接，未认作又一列船房。木桩、外栏、门窗与接台均系推拟。
    """
    # 不让沿岸的通板触发自动填岸。只护住旧泊池以西的原有浅水，不另掘河。
    b.water(2515,495,2522,565)
    b.water(2523,522,2524,538)
    b.fill(2522,68,497,2525,68,563,'dark_oak_log[axis=z]')
    b.fill(2522,69,497,2524,69,563,'spruce_planks')
    b.fill(2525,69,522,2525,69,538,STONE)
    for q in (497,563):
        b.fill(2522,70,q,2524,70,q,'spruce_fence')
    for v,V in ((497,500),(532,563)):
        b.fill(2522,70,v,2522,70,V,'spruce_fence')
        for c in range(v,V+1,6):
            b.fill(2522,68,c,2525,68,c,'dark_oak_log[axis=x]')
            b.fill(2522,69,c,2522,70,c,'stripped_dark_oak_log')
            b.set(2522,71,c,'spruce_slab')
    # 槽尾两扇开口移交外路，两尾之间不跨水架屋。
    for q in (508,552):
        b.fill(2525,69,q-2,2525,69,q+2,'dark_oak_planks')
        for c in (q-2,q+2):b.set(2525,73,c,'spruce_fence')
    # 并列三间房原有石阶落水。阶下加贴平台，东檐外仅一短接台相通。
    for s in (-1,1):
        q=516+s*6
        b.fill(2500,68,q,2508,68,q+s,'spruce_planks')
        b.fill(2500,67,q,2508,67,q,'dark_oak_log[axis=x]')
    b.fill(2516,68,512,2517,68,515,'dark_oak_log[axis=x]')
    b.fill(2516,69,512,2517,69,515,'spruce_planks')
    for q in (512,515):b.fill(2516,70,q,2517,70,q,'spruce_fence')
    # 两座既有台岸承东端，下水处只落五根短桩。六格不另定值房或库房之名。
    axes=range(501,532,5)
    for q in axes[::2]:b.fill(2518,61,q,2518,67,q,'dark_oak_log')
    b.fill(2522,61,531,2522,67,531,'dark_oak_log')
    b.fill(2518,67,501,2518,67,531,'dark_oak_log[axis=z]')
    b.fill(2518,69,501,2522,69,531,'spruce_planks')
    for u in (2518,2522):
        b.fill(u,69,501,u,69,531,'dark_oak_log[axis=z]')
        b.fill(u,74,501,u,74,531,'dark_oak_log[axis=z]')
    for q in (501,531):
        b.fill(2518,70,q,2522,73,q,'white_terracotta')
        b.fill(2518,70,q,2522,70,q,'mud_bricks')
    for i,q in enumerate(axes):
        b.fill(2518,68,q,2525,68,q,'dark_oak_log[axis=x]')
        b.fill(2517,74,q,2523,74,q,'stripped_spruce_log[axis=x]')
        for u in (2518,2522):
            b.fill(u,70,q,u,73,q,'stripped_spruce_log')
            if i==6:continue
            b.fill(u,73,q+1,u,73,q+4,'spruce_log[axis=z]')
            if (u==2522 and i in (0,4)) or (u==2518 and i==2):
                for v in (q+1,q+4):b.fill(u,70,v,u,72,v,'spruce_planks')
            else:
                b.fill(u,70,q+1,u,70,q+4,'spruce_planks')
                b.fill(u,71,q+1,u,72,q+4,'white_terracotta')
                b.fill(u,71,q+2,u,72,q+3,'spruce_fence')
        if i in (1,4):b.set(2520,73,q,'lantern[hanging=true]')
    for j in range(-3,4):
        t=2520+j
        b.fill(t,75,500,t,75,532,'deepslate_tile_slab' if abs(j)==3 else 'deepslate_tiles')
        if abs(j)<=2:b.fill(t,76,500,t,76,532,'deepslate_tile_slab' if abs(j)==2 else 'deepslate_tiles')
        if not j:b.fill(t,77,500,t,77,532,'polished_deepslate_slab')
    # 尾后六格短排的分界线与三间房长向正交。檐口出短木，墙面止于柱心。
    # 保留原三道通口及有栏接板。中段西向两格净口可到邻房。
    for i,q in enumerate(axes):
        for j in (-1,1):
            u=2520+2*j
            b.set(u,70,q,'polished_andesite')
            b.set(u-j,73,q,'spruce_stairs[half=top,facing='+('east' if j>0 else 'west')+']')
            if not i or i==6:continue
            b.set(u+j,73,q,'spruce_stairs[half=top,facing='+('west' if j>0 else 'east')+']')
    for i,u in ((0,2522),(2,2518),(4,2522)):
        q=axes[i]
        for v in (q+1,q+4):
            b.fill(u,70,v,u,72,v,'stripped_dark_oak_log')
        b.fill(u,69,q+2,u,69,q+3,'stripped_spruce_log[axis=z]')
    for u in (2518,2522):
        for i,q in enumerate(axes[:-1]):
            if (u==2522 and i in (0,4)) or (u==2518 and i==2):continue
            b.fill(u,70,q+2,u,70,q+3,'stripped_spruce_log[axis=z]')
            b.fill(u,71,q+2,u,71,q+3,'white_stained_glass_pane')
    # 前檐前原有一段一格陡坎。只在对应踏跺的宽度上找平，接至北侧地坪。
    for u in (2530,2581,2755,2772,2789,2806):
        b.fill(u-1,68,487,u+1,68,491,'andesite')


def _berth_spur(b,x,sign):
    """两槽间的陆岸向池心探出。样1704、1370及1203的圆端，西约八格、东约九格。
    只添在两口之间的浅滩，不进槽、不改引水。石皮、路面及逐级折线均为拟作。
    """
    # 从槽口最外排架起算。两肩留出原登岸踏步，弧线从两座板山之间转入。
    radius=(2,3,4,5,6,7,8,8,8,8) if sign>0 else (2,3,5,6,7,8,8,9,9,9)
    stones=('stone','andesite','cobblestone','tuff','andesite')
    for z in range(522,539):
        i=9-abs(z-530)
        r=radius[i]
        # 端盘外缘连侧边一同包砌。原岸线最外两行踏面保留标高。
        for j in range(3,r+1):
            u=x+sign*j
            edge=j==r or j>radius[i-1]
            # 水位 Y66，原河床顶在 Y63 或 Y64。压脚石止于原床。
            b.fill(u,64,z,u,67,z,STONE)
            if edge:
                for y in (64,65,66,67):
                    b.set(u,y,z,stones[((z+sign*j+y)//2+y)%5])
                b.set(u,68,z,SILL if j==r and (i<6 or i==9) else 'andesite')
            elif j+1==r or j==radius[i-1]:
                b.set(u,68,z,'stone')
            else:
                b.set(u,68,z,'coarse_dirt' if (z+2*j)%5==0 else 'packed_mud')
        if i>2:
            b.set(x+2*sign,68,z,'packed_mud')
    # 两座坞之间是实岸。轻踩的土面串起本来朝向夹岸的各个板门。
    # 不设有专门用途的牵引道。西尾的窄带高出一格，在中段补木级。东岸敞接后地。
    tail=x-(74 if sign>0 else 78)*sign
    for u in range(tail,x+sign,sign):
        for z in (529,530,531):
            b.set(u,68,z,'packed_mud' if z==530 or (u+3*z)%7<3 else 'coarse_dirt')
    for offset in (20,37,54,71):
        a=x-sign*offset
        for side in (-1,1):
            for j in range(2,6):
                b.set(a,68,530+side*j,'packed_mud')
                for f in (-1,1):
                    b.set(a+f,68,530+side*j,'coarse_dirt')
    if sign>0:
        b.fill(tail-1,68,529,tail-1,68,531,'andesite')
        b.fill(tail-1,69,529,tail-1,69,531,'spruce_stairs[facing=west]')
        b.fill(tail-2,69,529,tail-2,69,531,'dark_oak_log[axis=z]')


def _dock_lips(b):
    """样1370、1196槽口间实岸。两道曲岸只改中间一段，北南两端不动。"""
    b.water(2604,521,2607,568)
    ashlar=('andesite','cobblestone','tuff','stone')
    for x,sign in ((2601,1),(2735,-1)):
        a,p=x+sign,x+2*sign
        inward='west' if sign>0 else 'east'
        for l,r in ((493,495),(521,539),(565,567)):
            for c in range(l,r+1):
                j=min(c-l,r-c)
                # 低处压脚石伸出，上部按二三格一段错缝。短边在坞头转入。
                b.fill(a,66,c,a,68,c,STONE)
                b.set(p,66,c,ashlar[((c-l)//3)%4])
                b.set(p,67,c,ashlar[((c-l+1)//2+1)%4])
                b.set(p,68,c,SILL if j in (0,1) else 'andesite')
                if j in (0,1):
                    b.set(p,66,c,'stone_brick_stairs[facing='+inward+']')
                    b.set(p,67,c,'cobblestone_stairs[facing='+inward+',half=top]')
                if j in (3,7):
                    b.set(p,67,c,'stone_bricks')
                    b.set(a,68,c,'polished_andesite')
            # 只在两槽之间把踏跺带回硬地，较外两侧短岸分别止于各自坞口。
            if l==521:
                for end,step in ((l,1),(r,-1)):
                    b.fill(x-2*sign,68,end+3*step,a,68,end+4*step,'andesite')
                    b.fill(x,68,end+3*step,x,68,end+4*step,'stone_bricks')
        for c,j in ((495,-1),(521,1),(539,-1),(565,1)):
            b.fill(a,69,c,a,69,c+j,'stone_brick_stairs[facing='+inward+']')
        _berth_spur(b,x,sign)


def _hanqiu(b):
    """样1704西南水口。三间朝西，周廊带抱厦。只取地盘可辨的北折接线。"""
    from timber import _Frame, _post, _brackets, _roof, _hang

    # 旧台下排桩仍用，向南北续纵枋。临河挑板与北栈都只落点桩。
    log = 'dark_oak_log'
    wood = 'stripped_mangrove_log'
    rail = 'dark_oak_fence'
    planks = 'spruce_planks'
    for x in (2406,2413,2419,2426):
        b.fill(x,67,507,x,67,525,log+'[axis=z]')
        b.fill(x,64 if x in (2413,2419) else 66,507,x,66,507,log)
        b.set(x,66,525,log)
    for x,z,X,Z in ((2412,506,2427,526),(2404,507,2412,525),(2400,511,2404,521)):
        if x>=2404:
            b.fill(x,68,z,X,68,Z,planks)
        b.fill(x,69,z,X,69,Z,planks)
    for z in (512,520):
        b.fill(2401,64,z,2401,66,z,log)
        b.fill(2400,67,z,2406,68,z,log+'[axis=x]')
    b.fill(2401,68,511,2401,68,521,log+'[axis=z]')
    b.fill(2413,69,507,2425,69,525,SILL)
    for x in (2400,2405,2413,2425):
        b.fill(x,69,511,x,69,521,log+'[axis=z]')
    for z in (511,521):
        b.fill(2400,69,z,2405,69,z,log+'[axis=x]')
        b.fill(2400,70,z,2404,70,z,rail)
    for z in (507,525):
        b.fill(2413,69,z,2425,69,z,log+'[axis=x]')

    # 三间柱距按地盘等分。柱间无实墙，内檐短槛仍可从四角绕行。
    t = _Frame(b,2419,516,'w')
    cols = (-9,-3,3,9)
    t.f(-8,70,-6,8,70,-6,rail)
    for v in (-6,6):
        for u in cols:
            _post(t,u,v,70,77,wood,'smooth_stone',GREEN)
        t.f(-9,76,v,9,76,v,t.beam(log))
        _brackets(t,cols,v,v//6,70,77,'garden',2)
    for u in cols:
        t.f(u,76,-5,u,76,5,t.beam(log,1))
        for v in (-3,3):
            _post(t,u,v,70,77,wood,'smooth_stone',GREEN)
    for u in (-9,9):
        t.f(u,70,-2,u,70,2,rail)
    for u in (-3,3):
        t.f(u,70,-2,u,70,2,'dark_oak_slab')
    for v in (-3,3):
        t.f(-9,75,v,9,75,v,t.beam('stripped_spruce_log'))

    # 西出三间低厦，明间挑出小山面。画中檐色只保留青带，不补额。
    for u in (-8,-3,3,8):
        _post(t,u,14,70,75,wood,'smooth_stone',GREEN)
        t.f(u,74,7,u,74,14,t.beam(log,1))
    for u in (-8,8):
        t.f(u,70,7,u,70,13,rail)
    t.f(-8,74,14,8,74,14,t.beam('stripped_warped_stem'))
    for u in (-3,3):
        _hang(b,2406,73,516+u)
    _roof(_Frame(b,2409,516,'w'),75,17,9,1,'juan_xie','gray','garden',(-8,-3,3,8))
    _roof(_Frame(b,2408,516,'s'),76,9,7,1,'juan','gray','garden',(-4,4))
    t.f(-9,75,-2,-9,75,2,t.beam(log,1))
    _hang(b,2419,74,507)
    _roof(t,77,19,13,2,'juan_xie','gray','garden',cols)

    # 北出靠后檐，转向三间翼房的西梢间。仅复通窄线，开口不加顶。
    for x,z,X,Z in ((2421,485,2425,506),(2426,485,2434,489),(2430,484,2434,484)):
        b.fill(x,69,z,X,69,Z,planks)
    for x in (2421,2425):
        b.fill(x,68,485,x,68,505,log+'[axis=z]')
        for z in (486,493,500):
            b.fill(x,62,z,x,67,z,log)
    for z in (485,489):
        b.fill(2426,68,z,2434,68,z,log+'[axis=x]')
        b.fill(2433,63,z,2433,67,z,log)
    for x,z,X,Z in ((2421,485,2421,505),(2425,489,2425,505),
                    (2421,485,2429,485),(2425,489,2434,489),(2434,484,2434,489)):
        b.fill(x,70,z,X,70,Z,rail)
    # 保持原台阶和岸上窗口可通。东端从翼房前廊直出院内。
    for z in (467,485):
        b.fill(2438,67,z,2444,68,z,SILL)
        b.fill(2445,68,z,2452,68,z,SILL)
    # 保持第49版两阶口及栈下原水线。只锁定台板占地外扩会吞掉的水带。
    for r in ((2438,465,2447,465),(2438,466,2439,466),(2444,466,2447,466),
              (2438,486,2439,486),(2444,486,2448,486),(2438,487,2448,487),
              (2419,495,2427,503),(2412,504,2427,504),(2404,505,2429,505),
              (2406,506,2427,506),(2408,507,2424,507),(2409,508,2412,508),
              (2402,526,2402,526)):
        b.water(*r)
    # 西面台口收短，岸线在板下随两端退进。保留河中原水，顺岸至两根挑板桩后。
    for z,Z,X in ((509,509,2399),(510,510,2400),(511,511,2401),
                  (512,520,2402),(521,521,2401),(522,522,2400),(523,523,2399)):
        b.water(2397,z,X,Z)


def _pool_crossing(b):
    """样1704、1370、1196、1203。西坞南岸与山口临河三间之间的窄桥。
    只定南北向和两头。桥面、边栏、桩数、上岸折线均从简推拟。
    """
    # 旧直岸止在 Z574。只补两处桥脚所在的地舌，不接东面的山脊。
    # 由水入岸分三层放坡，覆盖处交回土层生成，避免水下整片砖台。
    def tongue(rows):
        shore=set()
        for (z,l,r),(Z,L,R) in zip(rows,rows[1:]):
            for q in range(z,Z+1):
                f=(q-z)/(Z-z)
                lo,hi=round(l+f*(L-l)),round(r+f*(R-r))
                shore.update((x,q) for x in range(lo,hi+1))
        for h in (66,67,68):
            by_row={}
            for x,z in sorted(shore):
                if z<=574 and x>=2525:continue
                by_row.setdefault(z,[]).append(x)
            for z,xs in by_row.items():
                b.land(xs[0],z,xs[-1],z,h)
            if h<68:
                shore={(x,z) for x,z in shore if all((x+i,z+j) in shore
                       for i,j in ((-1,0),(1,0),(0,-1),(0,1)))}
    tongue([(566,2519,2588),(569,2502,2588),(571,2490,2588),
            (574,2481,2588),(575,2480,2587),(578,2479,2581),
            (584,2480,2569),(587,2483,2555),(592,2489,2535),
            (595,2494,2521),(598,2501,2515),(599,2503,2513)])
    tongue([(622,2501,2515),(624,2496,2522),(627,2490,2522),
            (631,2488,2520),(635,2487,2518),(637,2483,2514),
            (638,2482,2501),(639,2493,2500)])
    # 扫过旧水带的桥梁不压实为河心土堤。两侧石脚止在岸上。
    x=2508
    b.water(2497,600,2519,621)
    for z in (599,622):
        out=-1 if z==599 else 1
        facing='south' if out<0 else 'north'
        for i in range(-3,4):
            u=x+i
            b.fill(u,66,z,u,68,z,'tuff' if abs(i)%3 else 'stone')
            b.set(u,69,z,'stripped_dark_oak_log[axis=x]')
            for j in range(1,5):
                q=z+out*j
                b.set(u,68,q,'stone')
                h=70 if j<=2 else 69
                if h==70:b.set(u,69,q,'andesite')
                if abs(i)<3:
                    b.set(u,h,q,'oak_stairs[facing='+facing+']' if j in (2,4) else 'spruce_planks')
                else:
                    b.set(u,h,q,'stripped_dark_oak_log[axis=z]')
                    b.set(u,h+1,q,'spruce_fence')
    # 三道纵梁，两组双桩分承板面。不塞桥心。桥栏较殿东五孔桥为素。
    for u in (x-3,x,x+3):
        b.fill(u,69,600,u,69,621,'dark_oak_log[axis=z]')
    for z in (606,615):
        for u in (x-2,x+2):
            b.fill(u,60,z,u,67,z,'dark_oak_log')
            for j in (-1,1):
                b.set(u,67,z+j,'dark_oak_stairs[half=top,facing='+('south' if j<0 else 'north')+']')
        b.fill(x-3,68,z,x+3,68,z,'stripped_dark_oak_log[axis=x]')
    frames=(599,603,606,609,612,615,618,622)
    for z in range(599,623):
        b.fill(x-3,70,z,x+3,70,z,'stripped_spruce_log[axis=x]' if z in frames else 'spruce_planks')
        for u in (x-3,x+3):
            if z in (599,606,615,622):
                b.set(u,71,z,'stripped_mangrove_log')
                if z in (599,622):b.set(u,72,z,'spruce_slab')
            else:
                b.set(u,71,z,'mangrove_fence')
    # 桥北绕向西尾。不开山墙，尾后通板南端顺阶落到折道。
    def way(x,z,u,v):
        for xx in range(x,u+1):
            for zz in range(z,v+1):
                mat=('coarse_dirt','packed_mud','andesite','packed_mud','coarse_dirt')
                b.set(xx,68,zz,mat[(xx+zz*3+xx*zz)%5])
    way(2507,577,2509,594)
    way(2509,576,2515,578)
    way(2514,570,2516,577)
    way(2516,569,2583,571)
    way(2523,565,2524,569)
    b.fill(2523,70,563,2524,70,563,'cave_air')
    b.fill(2523,68,564,2524,68,564,'andesite')
    b.fill(2523,69,564,2524,69,564,'spruce_stairs[facing=north]')
    for u in (2530,2547,2564,2581):
        b.fill(u-2,68,569,u+2,68,569,'andesite')
    # 桥南折西，过东山脚至临河屋南阶。旧明间、北栏和原有山口路均留原位。
    way(2507,627,2509,634)
    way(2496,633,2508,635)
    way(2495,634,2497,656)
    way(2485,656,2497,658)
    b.fill(2497,69,657,2497,69,658,'cave_air')  # 只削转角两格旧草皮，东侧起坡留山
    for xx,zz in ((2508,594),(2508,627),(2496,638)):
        b.fill(xx-1,68,zz,xx+1,68,zz,'andesite')
    # 北槽四处门前原有的石带彼此错开。连成土岸，补西北槽第三处阶边的陡坎。
    for u in (2530,2755):
        way(u-2,489,u+53,490)
        for a in range(u,u+52,17):
            b.fill(a-2,68,491,a+2,68,491,'andesite')
            b.fill(a-2,68,488,a+2,68,488,'coarse_dirt')
            b.fill(a-1,68,487,a+1,68,489,'andesite')


def _wharf_backcourt125(b):
    """样1704、样1203。西坞横排背面，东短屋折向山脚，西边三格旁接一短翼。
    只到北面现有通道以南。房向、每格宽深、屋式以及土丘起伏按轮廓推拟。
    """
    hall(b,2542,69,453,15,7,3,1,'gable','gray','service','w',1,5,1,False)
    gallery(b,2527,69,447,2539,447,width=5)
    # 横翼从西向院落敞开。北面靠檐下收槛，给原横路完整留出十一格。
    for x in range(2527,2540):
        if x not in (2527,2533,2539):
            b.set(x,70,445,'mud_bricks')
            b.set(x,71,445,'stripped_spruce_log[axis=x]')
            b.set(x,72,445,'spruce_fence')
    b.fill(2529,69,450,2531,69,450,'stone_brick_stairs[facing=north]')
    # 南端细隔贴北廊后柱，不使墙端与直房相离。
    for z in range(461,466):
        b.set(2540,69,z,STONE)
        b.fill(2540,70,z,2540,72,z,'white_terracotta')
        b.set(2540,73,z,'deepslate_tiles')
        b.set(2540,74,z,'deepslate_tile_slab')
    b.fill(2529,69,465,2531,69,465,'stone_brick_stairs[facing=south]')
    # 东墙折回的一小格及沿山窄带，东边贴墙，面山一侧留空。
    hall(b,2573,69,461,9,9,1,1,'gable','gray','service','w',1,5,1,False)
    gallery(b,2569,69,455,2569,447,width=5)
    gallery(b,2569,69,447,2576,447,width=5)
    for z in range(445,466):
        b.set(2578,69,z,STONE)
        b.fill(2578,70,z,2578,72,z,'white_terracotta')
        b.set(2578,73,z,'deepslate_tiles')
        b.set(2578,74,z,'deepslate_tile_slab')
    for z in (445,449):
        b.fill(2577,69,z,2577,72,z,'white_terracotta')
        b.set(2577,73,z,'deepslate_tiles')
    b.fill(2576,69,446,2577,69,448,STONE)
    b.fill(2576,74,445,2577,74,449,'stripped_spruce_log[axis=z]')
    b.fill(2577,75,445,2577,75,449,'deepslate_tile_slab')
    b.fill(2566,69,450,2566,69,452,'stone_brick_stairs[facing=east]')
    # 收檐转角连到东间北山，窄处留三格通道。不上调共用地势。
    b.fill(2569,69,456,2571,69,456,STONE)
    b.fill(2567,74,456,2571,74,456,'stripped_spruce_log[axis=x]')
    b.fill(2566,75,456,2572,75,456,'deepslate_tile_slab')
    b.fill(2568,75,456,2570,75,456,'deepslate_tiles')
    b.fill(2577,70,458,2577,70,464,'mud_bricks')
    b.fill(2577,71,458,2577,72,464,'white_terracotta')
    for z in (458,464):
        b.fill(2577,70,z,2577,72,z,'stripped_spruce_log')
    # 小丘上端略偏西，下端回收。无峰高标注，随两侧廊脚收坡。
    for z in range(444,464):
        cx=2555+(z-447)//6
        for x in range(2549,2565):
            d=hypot((x-cx)/7.6,(z-453)/10.1)
            h=round((1-d)*4.7+.21*sin(z*1.17+x*.65))
            if h<=0:continue
            b.fill(x,68,z,x,67+h,z,'dirt')
            b.set(x,68+h,z,'grass_block' if h>1 or (x*2+z)%5 else 'andesite')
            # 存坡势而略点低灌、露石。没有据此给石头起名或立亭。
            if (x-2554)**2+(z-449)**2<=4 or (x-2558)**2+(z-457)**2<=3:
                b.set(x,69+h,z,'azalea_leaves[persistent=true]')
                if (x+z)%3==0:b.set(x,70+h,z,'oak_leaves[persistent=true]')
            elif (z-453)**2+(x-2552)**2<=3 or (z-451)**2+(x-2560)**2<=4:
                b.set(x,68+h,z,'tuff')
                if x%2:b.set(x,69+h,z,'andesite')


def _boatyard_returns125(b):
    """图19样1704、图90样1203、588卷首。循西北横排原檐线接到北槽外柱。
    窄格取廊，横排、东西围合和中隔有图。门扇不画，门宽、槛格、穿枋为推拟。
    """
    # 旧五间房、两跨短廊保留。共用 X2540 原柱，续三、四跨到槽长约七成处。
    gallery(b,2540,69,468,2556,468,width=5)
    gallery(b,2556,69,468,2578,468,width=5)
    axes=(2540,2545,2551,2556,2562,2567,2572,2578)
    for i,(a,d) in enumerate(zip(axes,axes[1:])):
        b.fill(a+1,69,466,d-1,69,470,'spruce_planks')
        # 北侧檐下轻隔留视线，南面向院。中间和东端踏步不占院路。
        if i==4:
            b.fill(2563,69,465,2565,69,465,'stone_brick_stairs[facing=south]')
        else:
            b.fill(a+1,70,466,d-1,70,466,'mud_bricks')
            b.fill(a+1,71,466,d-1,71,466,'stripped_spruce_log[axis=x]')
            b.fill(a+1,72,466,d-1,72,466,'spruce_fence')
        b.fill(a+1,73,466,d-1,73,466,'stripped_spruce_log[axis=x]')
        if i in (0,3,6):
            c=(a+d)//2
            b.fill(c-1,69,470,c+1,69,470,SILL)
            b.fill(c-1,69,471,c+1,69,471,'stone_brick_stairs[facing=north]')
        else:
            b.fill(a+1,70,470,d-1,70,470,'spruce_slab')
    b.fill(2578,70,467,2578,72,469,'white_terracotta')
    b.fill(2578,70,467,2578,70,469,'mud_bricks')
    b.set(2578,72,468,'spruce_fence')
    _wharf_backcourt125(b)
    # 西院外缘、中隔墨方和东端的细线。院路本在 Z480，坞背有贴檐横道。
    # 中隔的小方框按墙门读。另两道只在穿越旧路处留过梁，不增门殿。
    def bay(x,z):
        b.set(x,69,z,STONE)
        b.fill(x,70,z,x,72,z,'white_terracotta')
        b.set(x,73,z,'deepslate_tiles')
        b.set(x,74,z,'deepslate_tile_slab')
    for x in range(2491,2495):bay(x,464)
    for x in range(2495,2498):bay(x,468)
    for x,first,last,c in ((2494,465,498,480),(2527,471,492,480),(2578,471,492,490)):
        for z in range(first,last+1):
            if abs(z-c)>2:
                bay(x,z)
                if x==2494 and z>=491:b.fill(x,66 if z>=496 else 67,z,x,68,z,'andesite')
            if z in (c-3,min(last,c+3)):
                b.set(x,69,z,'smooth_stone')
                b.fill(x,70,z,x,72,z,'stripped_spruce_log')
            if abs(z-c)<=3:
                b.set(x,73,z,'dark_oak_log[axis=z]')
                b.set(x,74,z,'deepslate_tiles')
                if x==2527:
                    b.fill(x-1,74,z,x+1,74,z,'deepslate_tile_slab')
                    b.set(x,74,z,'polished_deepslate')
                if z in (c-2,min(last,c+3)-1):
                    b.set(x,72,z,'spruce_stairs[half=top,facing='+('north' if z<c else 'south')+']')
    b.set(2527,72,480,'lantern[hanging=true]')
    # 西侧细线折抵南三间。末段在现有水上，薄板障落两根点桩，不据此造堤、架桥。
    b.water(2492,499,2496,513)
    b.fill(2494,67,499,2494,67,510,'dark_oak_log[axis=z]')
    b.fill(2494,68,499,2494,70,510,'spruce_planks')
    b.fill(2494,71,499,2494,71,510,'spruce_fence')
    b.fill(2494,72,499,2494,72,511,'stripped_spruce_log[axis=z]')
    b.fill(2494,73,499,2494,73,510,'deepslate_tile_slab')
    for z,foot in ((502,64),(507,63),(511,70)):
        b.fill(2494,foot,z,2494,72,z,'dark_oak_log')
    # 北岸横房端墙在两山墙柱脚之间收口，过梁外端与墙帽搭接，后檐下封上隙。
    for x in (2623,2749):
        b.fill(x,74,467,x,74,468,'white_terracotta')
        b.fill(x,73,465,x,73,468,'deepslate_tiles')
        b.set(x,74,466,'deepslate_tile_slab')
        b.fill(x,75,458,x,75,459,'stripped_spruce_log[axis=z]')
        for z in (458,464):
            b.fill(x-1,73,z,x+1,73,z,'stripped_dark_oak_log[axis=x]')
            b.set(x,73,z,'dark_oak_log[axis=z]')
        for side in (-1,1):
            u=x+side
            b.fill(u,74,465,u,74,466,'deepslate_tile_slab')
            b.set(u,73,465,'spruce_stairs[half=top,facing='+('east' if side<0 else 'west')+']')
    # 四口共八个檐端。进深沿同治拆料折每座十三间取十四条轴。
    # 两带各收头，槛外压边枋、檐下挑头推拟，不跨中水，不向明槽添桩。
    for a,d in ((2601,1),(2735,-1)):
        for z in (508,552):
            for side in (-1,1):
                q=z+10*side
                edge=z+7*side
                b.fill(a,75,edge+side,a+2*d,75,edge+side,'stripped_dark_oak_log[axis=x]')
                b.set(a,74,edge+side,'dark_oak_stairs[half=top,facing='+('south' if side>0 else 'north')+']')
                b.set(a,74,q-side,'stripped_spruce_log[axis=z]')
                b.set(a,73,q-side,'spruce_stairs[half=top,facing='+('south' if side>0 else 'north')+']')
                b.set(a,67,edge,'dark_oak_stairs[half=top,facing='+('south' if side>0 else 'north')+']')
                b.fill(a,68,edge,a,68,q,'stripped_dark_oak_log[axis=z]')


def _pool_banks134(b):
    """样1203、1704、故宫书00005462。池口两角随坞外陆岸收圆。
    只在矩形船池与原水系之间补水，岸线逐层折算，河床由原地形工序生成。
    """
    # 东南坞以南的岸头贴近廊口，再向东南转入支汊。原 Z581 有百格余土横出。
    # 右端为此行最后一个水格。下端切入原水，左端沿原水边向东移。
    edge=(2733,2733,2734,2735,2736,2737,2739,2741,2743,2746,
          2749,2752,2756,2760,2765,2770,2775,2780,2786,2791,
          2796,2799,2801,2803,2805,2807,2809,2811)
    for z,east in enumerate(edge,575):
        west=2733 if z<=580 else 2629+max(0,z-586)*7
        b.water(west,z,east,z)
    # 指定水面在 Y61 封底，外河按距岸深度可至 Y58。只在两者落差处补泥砾两层，
    # 不把池底限深继续推入南河。此处为方块阶差的处理，非史料给出的水深。
    for i in range(7):
        z=587+i
        left=2629+i*7
        for x in range(left,left+7):
            b.set(x,59,z,'clay')
            b.set(x,60,z,('gravel','clay','clay','stone','gravel')[(x+z)%5])
            if 1<=i<=3:b.set(x,59,z+1,'clay' if x%3 else 'gravel')
    # 在坞口、东汊六处睡莲密集点留明水。不挖岸，不改水位，非闸址或舟线标记。
    for x,z in ((2722,550),(2732,550),(2742,605),(2751,601),(2815,609),(2824,612)):
        b.set(x,66,z,'cave_air')
    # 两侧外岸都已是实地。把矩形整地的末端降回两级土坡，不向水中补陆。
    for z,left in enumerate((2733,2733,2733,2734,2734,2735,2736,2737,2738),572):
        b.land(left,z,left+3,z,67)
        if z>=574:b.land(left,z,left+1,z,66)
    b.land(2733,569,2733,571,67)
    # 东岸南端窄路顺岗脚两次落半级。仅顺土坡铺两对露石，不把它认作专设码头。
    for x in (2734,2735):
        b.set(x,68,572,'andesite_slab')
        b.set(x,67,574,'cobblestone_slab' if x==2734 else 'andesite_slab')
    # 西南坞外是通往西边桥头的长岸。只退最尖的方角，保留既有桥路和坞口阶。
    for z,west in enumerate((2603,2602,2601,2599,2596,2593),569):
        b.water(west,z,2603,z)
        b.land(west-3,z,west-1,z,67)
        if z>=570:b.land(west-1,z,west-1,z,66)
    b.land(2584,573,2592,574,67)
    b.land(2586,574,2592,574,66)
    b.land(2593,572,2596,572,67)


def _north_creek_shoal184(b):
    """安澜园北水与祠南洲之间只有一汀。样1203取中记留肩，石材和收坡推拟。"""
    # 顺三片露石各收半级，北肩的高边接原方记。上缘限原土高 68，水畔限 66，
    # 不动点土和水格，不把样1704偏南的记号再起一座。
    for x,z,lip in ((2673,276,'andesite_stairs[facing=south]'),
                    (2676,278,'mossy_cobblestone_slab'),
                    (2667,280,'andesite_slab')):
        b.set(x,68,z,lip)
    for x,z,lip in ((2673,273,'andesite_slab'),
                    (2679,278,'andesite_slab'),
                    (2664,280,'mossy_cobblestone_slab')):
        b.set(x,67,z,lip)

    # 在原有石块、半板和新收坡下接一格石根。限于干地，石间仍见草色。
    for y,band in (
        (67, ((2673,276),(2675,276),(2676,276),(2676,277),(2676,278),
              (2667,280),(2667,281),(2666,282),(2670,282),(2673,282))),
        (66, ((2676,274),(2678,275),(2665,283),(2666,284),(2670,284),(2671,284))),
        (65, ((2673,273),(2679,278),(2679,280),(2664,280),(2663,281)))):
        for x,z in band:
            b.set(x,y,z,'tuff' if (x+z)%3 else 'andesite')


def _islet_and_landings149(b):
    """样1203汀中方记，桥堍和端廊的板枋为构造推拟。"""
    # 书00005462、样1203均在汀内，方记约占汀宽三成。保留原心顶，
    # 将外缘略向北收在上层土面内，不把早图偏西记号另起一亭。
    for x in range(2669,2674):
        for z in range(277,281):
            if x in (2669,2673) or z==277:
                b.set(x,68,z,'tuff' if (x+z)%3 else 'andesite')
                b.set(x,69,z,'andesite_slab')
    # 南肩两段半露坡石，都落在原干地。无踏水路，不改点土与汀线。
    for y,z,lo,hi in ((67,284,2669,2671),(68,282,2670,2673)):
        for x in range(lo,hi+1):
            b.set(x,y,z,'andesite_slab' if x in (2670,2671) else 'tuff')

    # 在西南与东北两肩错开半级，削弱三层土坡的折角。只换裸露的顶层。
    for h,lip in ((68,((2666,282),(2667,281),(2667,282),(2674,282),
                        (2675,276),(2676,276),(2676,277))),
                  (67,((2665,283),(2666,284),(2677,274),(2676,274),(2678,275)))):
        for x,z in lip:
            b.set(x,h,z,'mossy_cobblestone_slab' if (x+z)%3==0 else 'andesite_slab')

    _north_creek_shoal184(b)

    # 东便桥南边的转角铺面从岸上挑出一至二格。枋尾落在 Z339，
    # 前口接桥侧原枋，挑尖横向收边。保持脚高和原水上净空。
    for x in (2632,2634):
        b.fill(x,68,337,x,68,339,'stripped_dark_oak_log[axis=z]')
    b.set(2633,68,337,'stripped_spruce_log[axis=x]')
    b.set(2633,68,338,'spruce_planks')
    b.set(2631,68,338,'stripped_spruce_log[axis=z]')
    b.set(2631,68,339,'stripped_spruce_log[axis=z]')

    # 四槽端廊的水侧仅一格架空，改用短板跨搭在岸与内檐通枋间。
    # 三道横枋上仍为原石面，不在槽尾填砖或添排桩。
    for x in (2528,2808):
        for z in (508,552):
            for sign in (-1,1):
                for j in range(1,7):
                    mat='stripped_spruce_log[axis=x]' if j in (1,6) else 'spruce_planks'
                    b.set(x,69,z+sign*j,mat)


def _docks(b):
    # 样1704、1203：两岸各一对相向开口的船槽，槽底端及两槽之间为实岸。
    basin=(716,747)
    _water(b,basin[0],410,basin[1],433)
    for u,sign in [(705,1),(757,-1)]:
        x,_=P(u,410)
        mouth=basin[0] if sign>0 else basin[1]
        _land(b,u-9.75,411,u+(9.75 if sign>0 else 11.5),431.5)
        for row,v in enumerate((415,426)):
            _,z=P(u,v)
            # 从坞尾直连至船池水线，不让近岸整地在廊头间合拢。
            _water(b,u-9*sign,v-3,mouth,v+3)
            for s in (-1,1):
                _quay_side(b,x,z,s,sign)
            _dock_skin(b,x,z,sign)
            if row==0 or sign==1:
                kind='open' if row else ('long' if sign>0 else 'short')
                _barge(b,x+5*sign,z,sign,kind)
    _anlan(b)
    # 短廊从东侧山墙外起，不穿入室内。
    _gallery(b,(695.75,405),(699,405))
    _hall(b,692,405,29,11,5,'service','gable',interior=False)
    a,c=P(692,405)
    b.fill(a+14,70,c-1,a+14,73,c+1,'air')
    _hall(b,665,402,19,9,3,'service','gable',facing='e',interior=False)
    _hanqiu(b)
    _hall(b,690,417,21,9,3,'service','gable',interior=False)
    _rock(b,661,409,8,3)
    _walk(b,(690,408),(699,408),(699,411),(705,411))
    _north_berths(b)
    _dock_west_range(b)
    _dock_lips(b)
    _pool_banks134(b)
    _pool_crossing(b)
    _boatyard_returns125(b)
    _islet_and_landings149(b)
    _mark(b,'大船坞',710.75,411.75,70)


def _high_ting(b):
    """东桥头两峰插云。旧照石台、四面开敞柱列、暗层、重檐攒尖。"""
    x,z=P(730,468)
    _land(b,727.5,465.5,732.5,475)
    _walk(b,(725.5,468),(727,468),(727,471),(730,474),(734,470))
    # 卷152页135未拍全台脚。以卷571页152九月景互校乱石、浅色角石与矮栏。
    # 上部仍为原19格台面，下部两皮石脚向外一格，四角整石贯穿台身。
    b.fill(x-9,69,z-9,x+9,79,z+9,'cobblestone')
    stone=('tuff','cobblestone','andesite','cobblestone','stone','tuff','andesite')
    for face in range(4):
        axis=face%2
        s=1 if face<2 else -1
        for y in range(69,80):
            r=10 if y<71 else 9
            for i in range(-r,r+1):
                a,c=(x+i,z+s*r) if axis else (x+s*r,z+i)
                block=stone[((i*2+y+face)%11+3*(y//2)+(i+y%3)//2)%7]
                if abs(i)==r:
                    block='polished_diorite'
                b.set(a,y,c,block)
        # 侧墙压顶之上是低矮石栏，相邻望柱间留出俯视水面的余地。
        for i in range(-9,10):
            if axis and s>0 and abs(i)<3:continue
            a,c=(x+i,z+s*9) if axis else (x+s*9,z+i)
            # 两道浅色栏心与压顶，间隔三格设整石。以砖纹示分格，不计为实测格数。
            b.set(a,81,c,'polished_diorite' if i%3==0 else 'quartz_bricks')
            if i%3==0:
                b.set(a,82,c,'polished_diorite_slab')
    b.fill(x-9,80,z-9,x+9,80,z+9,'smooth_stone')
    for j in range(12):
        b.fill(x-2,69,z+10+j,x+2,80-j,z+10+j,STONE)
        b.fill(x-2,80-j,z+10+j,x+2,80-j,z+10+j,'stone_brick_stairs[facing=north]')
        for s in (-1,1):
            b.fill(x+3*s,69,z+10+j,x+3*s,80-j,z+10+j,'cobblestone')
            b.set(x+3*s,81-j,z+10+j,'polished_diorite_stairs[facing=north]')
    for s in (-1,1):
        for i in (-7,-2,2,7):
            for a,c in ((x+i,z+7*s),(x+7*s,z+i)):
                b.set(a,81,c,'chiseled_quartz_block')
                b.fill(a,82,c,a,89,c,'stripped_mangrove_log')
            # 旧照柱头下两侧的小透雕，留出各开间正面。
            for k in (-1,1):
                if abs(i+k)>7:continue
                b.set(x+i+k,87,z+7*s,'dark_oak_stairs[facing=%s,half=top]'%(
                      'west' if k>0 else 'east'))
                b.set(x+7*s,87,z+i+k,'dark_oak_stairs[facing=%s,half=top]'%(
                      'north' if k>0 else 'south'))
        b.fill(x-7,88,z+7*s,x+7,90,z+7*s,'dark_oak_log[axis=x]')
        b.fill(x+7*s,88,z-7,x+7*s,90,z+7,'dark_oak_log[axis=z]')
        b.fill(x-4,96,z+4*s,x+4,96,z+4*s,'dark_oak_log[axis=x]')
        b.fill(x+4*s,96,z-4,x+4*s,96,z+4,'dark_oak_log[axis=z]')
        for i in range(-4,5):
            mat=OAK if i%2==0 else 'dark_oak_fence'
            b.fill(x+i,93,z+s*4,x+i,95,z+s*4,mat)
            b.fill(x+s*4,93,z+i,x+s*4,95,z+i,mat)
    # 台缘留一格环步。石栏内另有独立木栏。绢本亭南留正口，木栏收至门侧，不封明间。
    # 柱间靠檐有横挂落，保留四隅撑头与旧匾位。
    for s in (-1,1):
        for i in range(-6,7):
            if abs(i)==2:continue
            if s<0 or abs(i)>2:
                b.set(x+i,81,z+7*s,'spruce_fence')
            b.set(x+7*s,81,z+i,'spruce_fence')
            if abs(i) in (0,4,5):
                if s<0 or i!=0:b.set(x+i,87,z+7*s,'dark_oak_fence')
                b.set(x+7*s,87,z+i,'dark_oak_fence')
    for radius,core,base in ((11,4,90),(8,0,96)):
        for i in range(-radius,radius+1):
            for j in range(-radius,radius+1):
                r=max(abs(i),abs(j))
                if r<core:continue
                k=radius-r
                y=base+k//2+int(min(abs(i),abs(j))>=radius-1)
                b.set(x+i,y-1,z+j,OAK)
                b.set(x+i,y,z+j,'polished_deepslate' if abs(i)==abs(j)
                      else 'deepslate_tiles' if k%2 else 'deepslate_tile_slab')
    b.fill(x-4,95,z-4,x+4,95,z+4,OAK)
    b.fill(x-4,93,z,x+4,94,z,'dark_oak_log[axis=x]')
    b.set(x,92,z,'lantern[hanging=true]')
    b.set(x,100,z,'chiseled_stone_bricks')
    b.set(x,101,z,'polished_blackstone_wall')
    _tablet(b,x,88,z+7,'兩峰插雲')
    _mark(b,'双峰插云',730,474.75)


def _peaks_shore143(b):
    """两峰台东南临湖短屋。样1203、故宫书00005462的西短框，南山面参绢本31右边。"""
    # 岸外不垫水。最南一排墙的台脚实接原土，南边两级低滩保持旧岸高程。
    x,z=2726,741
    b.land(2722,746,2729,747,66)
    b.land(2723,748,2724,748,66)
    b.land(2730,745,2734,746,66)
    for u in range(x-3,x+4):
        for v in range(z-4,z+5):
            end=abs(v-z)==4
            edge=end or abs(u-x)==3
            if v>=z+2:
                b.set(u,67,v,'smooth_stone' if end else 'andesite')
            b.set(u,68,v,'stone_bricks' if edge else 'stone')
            b.set(u,69,v,SILL if edge else 'spruce_planks')
    for u in range(x-3,x+4):
        b.set(u,66,745,'andesite')
        b.set(u,66,746,'tuff' if u in (2723,2727) else 'stone')
    # 山面下灰脚、上粉墙，梁上露木架。闭南山，不在水边开门。
    beam='dark_oak_log[axis=x]'
    rail='spruce_log[axis=z]'
    post='stripped_spruce_log'
    for v in (z-4,z+4):
        b.fill(x-3,70,v,x+3,70,v,STONE)
        b.fill(x-3,71,v,x+3,73,v,'white_terracotta')
        b.fill(x-3,74,v,x+3,74,v,beam)
        b.fill(x-2,75,v,x+2,75,v,'dark_prismarine')
        b.fill(x-1,76,v,x+1,76,v,'light_gray_stained_glass_pane')
        b.fill(x,75,v,x,77,v,post)
        for d in (-1,1):
            b.set(x+d*2,76,v,'dark_oak_stairs[half=top,facing='+('east' if d<0 else 'west')+']')
            b.set(x+d,77,v,'stripped_dark_oak_log[axis=z]')
    # 横分处落一榀梁，两侧各留一扇开间，门窗朝向及格心做法均为推拟。
    b.fill(x-2,70,z-3,x+2,76,z+3,'air')
    b.fill(x-3,75,z,x+3,75,z,beam)
    b.set(x,74,z,'lantern[hanging=true]')
    for d in (-1,1):
        u=x+3*d
        b.fill(u,74,z-3,u,74,z+3,rail)
        for v in (z-4,z,z+4):
            b.set(u,70,v,SILL)
            b.fill(u,71,v,u,74,v,post)
        door=z+d*2
        bay=z-d*2
        b.fill(u,70,bay-1,u,70,bay+1,OAK)
        for v in range(bay-1,bay+2):
            b.fill(u,71,v,u,73,v,'spruce_fence' if v!=bay else 'air')
        b.fill(u,70,door-1,u,73,door+1,'air')
        for j in (-1,1):
            b.set(u,73,door+j,'spruce_stairs[half=top,facing='+('south' if j>0 else 'north')+']')
        for v in range(door-1,door+2):
            b.set(u+d,68,v,'andesite')
            if v>=742:b.set(u+d,67,v,'stone')
            b.set(u+d,69,v,'stone_brick_stairs[facing='+('west' if d>0 else 'east')+']')
        b.fill(x+2*d,75,z-3,x+2*d,75,z+3,rail)
        for v in (z-4,z,z+4):
            b.set(x+4*d,74,v,'dark_oak_stairs[half=top,facing='+('west' if d>0 else 'east')+']')
    # 南北卷棚，南北山端各挑一格。剖面左右同坡，封檐板和脊口分色。
    for v in range(z-5,z+6):
        for i in range(-4,5):
            a=abs(i)
            y=(79,78,77,76,76)[a]
            rim=abs(v-z)==5
            if abs(v-z)!=4 or a not in (1,2):  # 山尖保留木架
                b.set(x+i,y-1,v,beam if rim else rail if a==4 else OAK)
            if a in (1,2,3):
                tile='deepslate_tile_stairs[facing='+('west' if i>0 else 'east')+']'
            else:
                tile='polished_deepslate_slab' if rim else 'deepslate_tile_slab'
            b.set(x+i,y,v,tile)
    # 侧门各接旧坡。东踏落到一条北折石径，坡边用散石收脚。
    for u in (2731,2732):
        for v in range(738,745):
            if v>=740:b.set(u,67,v,'andesite')
            b.set(u,68,v,SILL if (u+v)%4==0 else 'andesite')
    for u,v in ((2721,739),(2721,740),(2720,739),(2720,740),(2719,739),(2732,737),(2731,736)):
        b.set(u,68,v,'andesite')
    for u,v in ((2730,745),(2731,745),(2733,744),(2733,743),(2734,742)):
        b.set(u,67,v,'tuff' if v%2 else 'andesite')
    # 绢本两屋间一树。枝杈向湖，留出西檐与入屋足路。
    b.set(2718,68,743,'grass_block')
    b.fill(2718,69,743,2718,76,743,'oak_log')
    for u,y,v in ((2716,79,742),(2717,78,745),(2719,81,743)):
        b.branch(2718,74,743,u,y,v,'oak_wood')
        for i in range(-2,3):
            for j in range(-2,3):
                for h in range(-2,3):
                    if 2*(i*i+j*j)+h*h>10 or b.get(u+i,y+h,v+j) is not None:continue
                    b.set(u+i,y+h,v+j,'oak_leaves[persistent=true]')


def _peaks_hollow137(b):
    """两峰台东、藏密楼西，样1370、1196夹山小框，样1203近圆。"""
    # 两翼石从南向北合抱，仍留西肩原坡隙。各组台脚只托明石，不通铺山坳。
    def outcrop(x,z,base,pattern,slope=()):
        palette=('andesite','stone','tuff','cobblestone','andesite','stone','mossy_cobblestone')
        for j,row in enumerate(pattern):
            for i,v in enumerate(row):
                if v=='.':continue
                X,Z=x+i,z+j
                # 东面已有实砌山身，石根遇原山即止。
                foot=68+int(slope[j][i]) if slope else base
                if (X,68,Z) not in b.blocks:
                    b.land(X,Z,X,Z,foot)
                for h in range(foot+1-base,int(v)+1):
                    p=X,base+h,Z
                    if p in b.blocks:continue
                    b.set(*p,palette[(i*2+j*3+h//2)%len(palette)])
    outcrop(2777,674,70,('.12.','2342','3531','242.','12..'),
            ('2110','2110','2211','2221','2221'))
    outcrop(2777,680,71,('.1..','242.','4532','3543','.342','..21'),
            ('2221','3222','3322','3322','3322','3332'))
    outcrop(2778,688,70,('..2.','.343','2552','143.','.21.'),
            ('2222','2222','3222','3222','3222'))
    outcrop(2783,673,68,('12332.','246453','345442','.121..'))
    outcrop(2791,680,69,('.4652','15554','36453','3542.','2321.'))
    outcrop(2792,686,68,('.2321','24543','36442','2422.','..1..'))
    outcrop(2792,693,69,('12.','232','121'))
    # 方框和小圆记按一座小敞亭合读。切角石台，南敞口，檐柱不加匾。
    x,z=2786,683
    for i in range(-4,5):
        for j in range(-4,5):
            if abs(i)+abs(j)>6:continue
            X,Z=x+i,z+j
            for y in (69,70):
                if (X,y,Z) not in b.blocks:b.set(X,y,Z,'andesite' if y==70 else 'stone')
            edge=max(abs(i),abs(j))==4 or abs(i)+abs(j)==6
            b.set(X,71,Z,SILL if edge else 'spruce_planks')
    post='stripped_dark_oak_log'
    for a in (-1,1):
        for c in (-1,1):
            for i,j in ((3*a,2*c),(2*a,3*c)):
                b.set(x+i,72,z+j,'polished_andesite')
                b.fill(x+i,73,z+j,x+i,75,z+j,post)
                b.set(x+i,76,z+j,'dark_prismarine')
            b.set(x+3*a,77,z+3*c,OAK)
            b.set(x+3*a,72,z+3*c,'dark_oak_fence')
            b.set(x+a,76,z+c*3,'dark_oak_stairs[half=top,facing='+('east' if a>0 else 'west')+']')
        b.fill(x+3*a,77,z-2,x+3*a,77,z+2,'dark_oak_log[axis=z]')
        b.fill(x-2,77,z+3*a,x+2,77,z+3*a,'dark_oak_log[axis=x]')
        b.fill(x+3*a,72,z-1,x+3*a,72,z+1,'dark_oak_fence')
        b.fill(x+2*a,72,z-1,x+2*a,72,z+1,'spruce_slab')
    b.fill(x-1,72,z-3,x+1,72,z-3,'dark_oak_fence')
    b.fill(x-2,77,z,x+2,77,z,'stripped_spruce_log[axis=x]')
    b.set(x,76,z,'lantern[hanging=true]')
    for i in range(-5,6):
        for j in range(-5,6):
            r=max(abs(i),abs(j),(abs(i)+abs(j))*0.7)
            if r>5:continue
            y=78+int((5-r)*.78)
            rib=i*j==0 or abs(i)==abs(j)
            lip=abs(i)+abs(j)==7
            b.set(x+i,y-1,z+j,OAK if r<4 else 'dark_oak_slab[type=top]')
            b.set(x+i,y,z+j,'polished_deepslate' if rib or lip else 'deepslate_tile_slab')
    b.set(x,82,z,'chiseled_stone_bricks')
    b.set(x,83,z,'polished_blackstone_wall')
    # 由旧岸路北入，短径错开南侧树位，台前两排踏步，南口一排。
    for X in range(2785,2788):
        b.fill(X,69,688,X,70,688,STONE)
        b.set(X,71,688,'stone_brick_stairs[facing=north]')
        b.set(X,69,689,'andesite')
        b.set(X,70,689,'stone_brick_stairs[facing=north]')
    for Z in range(690,704):
        a,c=(2785,2787) if Z<698 else (2784,2787) if Z==698 else (2784,2786)
        for X in range(a,c+1):
            b.set(X,69,Z,SILL if (X+Z)%5==0 else 'andesite' if X!=c else 'gravel')
    b.fill(2784,69,704,2786,69,704,'stone_brick_stairs[facing=north]')
    b.fill(2784,68,705,2786,68,705,'gravel')


def _peaks(b):
    # 景名所在为东桥头高台。东南一带保留北岸山脊与散点水榭。
    _high_ting(b)
    _walk(b,(733,470),(746,467),(761,469),(774,463))
    _land(b,732,462,742,469)
    _hall(b,737,465,23,17,3,'study','xie',levels=2)
    _ting(b,745,469,9)
    _ting(b,757,472,9,8)
    _mound(b,766,454,28,29,15)
    _mound(b,775,453,22,26,13)
    _rock(b,766,454,6,4,84)
    _rock(b,775,453,5,4,82)
    _tree(b,768,453,'pine',84)
    _tree(b,773,454,'pine',82)
    # 东段厅楼、折廊及南侧岸路由 enclosure 末尾的 cangmi.build 承接。
    _tree(b,791,465,'willow')
    _rock(b,801,458,10,4)
    _tree(b,747,462,'flower')
    _peaks_hollow137(b)
    _peaks_shore143(b)


def _autumn_court(b):
    """样1704、样1203东北小院。北面三间房，西侧短墙留口，东南小方座。"""
    # 没有南面大门殿的地盘，西墙留通口沿山根转入；除北房与方座外不加屋。
    hall(b,2524,69,680,29,11,3,1,'juan','gray','study','s',1,7,2,False)
    hall(b,2539,69,701,9,9,1,1,'juan','gray','garden','s',1,6,1,False)
    # 北房与东南方座间为院坪，压下原山脚，不留一格高土坎。
    b.fill(2509,68,688,2533,68,705,'grass_block')
    b.fill(2509,69,688,2533,71,705,'air')
    b.fill(2534,68,689,2542,68,694,'grass_block')
    b.fill(2534,69,689,2542,71,694,'air')
    b.fill(2502,69,694,2507,71,696,'air')
    b.fill(2502,69,697,2506,71,717,'air')
    # 西口偏南。清画的粉墙、石脚、方格门扇作色制参考。
    wall(b,2508,69,675,2508,707,4,'white','gray')
    b.fill(2508,69,692,2508,72,698,'white_terracotta')
    b.fill(2508,69,694,2508,71,696,'air')
    b.fill(2508,72,692,2508,72,698,'dark_oak_log[axis=z]')
    for j in (693,697):
        b.fill(2508,69,j,2508,71,j,'stripped_dark_oak_log')
        b.fill(2509,69,j,2510,71,j,'warped_fence')
        b.fill(2509,71,j,2510,71,j,'warped_planks')
    # 保留山口和出游的岸路。南缘未见连续房屋，以散石接坡。
    b.fill(2504,68,693,2526,68,697,SILL)
    b.fill(2505,68,694,2524,68,696,'andesite')
    b.fill(2522,68,687,2526,68,717,SILL)
    b.fill(2523,68,687,2525,68,716,'andesite')
    b.fill(2527,68,691,2541,68,693,'andesite')
    b.fill(2538,68,692,2540,68,695,SILL)
    b.fill(2538,68,707,2540,68,719,SILL)
    # 南槛配边框，下实上透，室内不指定用途、匾名和陈设。
    for u in (2510,2519,2529,2538):
        b.fill(u,74,675,u,74,685,'dark_oak_log[axis=z]')
    for j in (675,683):
        for u in (2511,2518,2520,2528,2530,2537):
            b.fill(u,70,j,u,73,j,'stripped_spruce_log')
        for u in (2513,2516,2532,2535):
            b.fill(u,71,j,u,73,j,'spruce_fence')
            b.set(u,70,j,'dark_oak_planks')
        b.fill(2521,73,j,2527,73,j,'warped_planks')
    for t,(x,z,h) in enumerate(((2509,707,2),(2512,708,3),(2516,709,2),
            (2519,708,1),(2529,707,1),(2532,708,2),(2534,709,1))):
        for i in range(-2,3):
            for j in range(-1,2):
                H=h-(abs(i)+abs(j))//2
                if H<=0:continue
                b.set(x+i,68,z+j,'stone')
                b.fill(x+i,69,z+j,x+i,68+H,z+j,
                       ('andesite','tuff','mossy_cobblestone')[(i+j+t)%3])
                if i==0 and j==0:b.set(x+i,69+H,z+j,'andesite_slab')


def _autumn_flank(b):
    """正殿东北角，依样1704三卷东侧的短带、折屋和第二座小屋接入山口。"""
    # 短廊的西口接北卷偏北，不穿过主柱。
    hall(b,2462,69,727,17,15,3,1,'juan','gray','garden','s',1,7,2,False)
    hall(b,2490,69,722,17,9,3,1,'juan','gray','study','s',1,7,2,False)
    for a,u,z in ((2445,2453,732),(2471,2481,722)):
        gallery(b,a,69,z,u,z,5,'gray')
        b.fill(a,69,z-1,u,69,z+1,'spruce_planks')
        for j in (-2,2):
            for X in range(a+1,u):
                if b.get(X,70,z+j) is None:
                    b.set(X,70,z+j,'mangrove_fence')
    # 三间房各侧通路错开，侧门的具体扇格推拟。
    for x,z in ((2444,732),(2454,732),(2470,722),(2482,722),(2498,722)):
        b.fill(x,70,z-1,x,73,z+1,'air')
        b.fill(x,74,z-1,x,74,z+1,'dark_oak_log[axis=z]')
        for j in (-2,2):
            b.fill(x,70,z+j,x,73,z+j,'stripped_dark_oak_log')
            b.set(x,69,z+j,'smooth_stone')
        b.fill(x-1,69,z-1,x+1,69,z+1,'spruce_planks')
    # 第一座折屋把内扇退一格，通道在完整前檐柱后，门窗、槛柱一同后移。
    for X in range(2455,2470):
        for Y in range(70,76):
            b.set(X,Y,730,b.get(X,Y,731) or 'air')
            if Y<75:b.set(X,Y,731,'air')
    b.fill(2454,75,730,2470,75,730,'dark_oak_log[axis=x]')
    b.fill(2454,74,730,2454,74,734,'dark_oak_log[axis=z]')
    b.fill(2499,69,720,2499,69,724,SILL)
    b.fill(2500,69,721,2500,69,723,'stone_brick_stairs[facing=west]')
    b.fill(2501,68,718,2513,68,724,SILL)
    b.fill(2502,68,719,2512,68,723,'andesite')
    b.fill(2502,68,694,2506,68,718,SILL)
    b.fill(2503,68,695,2505,68,717,'andesite')

    # 岸边两道旧整格断级改作浅步，不改放舟处脚面或水岸边线。
    b.fill(2461,68,755,2463,68,755,SILL)
    b.fill(2461,68,756,2463,68,756,'stone_brick_stairs[facing=north]')
    b.fill(2461,67,757,2463,67,757,'andesite')
    b.fill(2461,67,758,2463,67,758,'stone_brick_stairs[facing=north]')
    # 在三格宽的登陆石阶上方留出净空，原放船点与水线不动。
    b.fill(2461,68,757,2463,68,758,'air')
    b.fill(2461,67,759,2463,68,760,'air')
    b.fill(2461,66,759,2463,66,760,'andesite')
    b.fill(2461,66,761,2463,66,761,'grass_block')
    b.fill(2461,67,761,2463,68,761,'air')


def _autumn_drawbridge(b):
    """板桥闭合时的形制。绢本三十一、水粉三十均为中板平过，翼各二券。"""
    # 沿用水道宽度与桥头位置。无晚期启闭详图，不推造绞盘。
    x,z=2610,720
    b.water(x-33,z-5,x+33,z+5)
    # 西岸回步贴原驳岸线，在桥头前接原路。
    b.fill(2566,68,723,2568,68,729,'andesite')
    faces=('granite','granite','terracotta','polished_granite','granite',
           'terracotta','andesite','granite','terracotta','packed_mud')
    # 自中心向两岸。四个侧券内高外低，括号内为起券脚上至拱腹的标高。
    rings=((13,(69,70,71,72,72,72,71,70,69)),
           (25,(67,68,69,69,69,68,67)))
    for i in range(-36,37):
        r=abs(i)
        X=x+i
        # 绢本近栏四、三、四档。以中间三档标出板面范围，不推定整段起落。
        # 两头各一格石枕挑在原墩前，常水面和通舟带不动。
        if r<=9:
            for j in (-3,0,3):
                b.set(X,76,z+j,'dark_oak_log[axis=x]')
            b.fill(X,77,z-3,X,77,z+3,'stripped_spruce_log[axis=z]'
                   if r in (3,9) else 'spruce_planks')
            top=77
        elif r==10:
            top=77
            b.fill(X,76,z-3,X,76,z+3,'smooth_sandstone')
            b.fill(X,77,z-3,X,77,z+3,SILL)
            for j in (-3,0,3):
                b.set(X,75,z+j,'smooth_sandstone_stairs[facing=%s,half=top]'%
                      ('east' if i>0 else 'west'))
        else:
            top=77-(r-9)//3
            uphill='east' if i<0 else 'west'
            ring=None
            for start,profile in rings:
                if start<=r<start+len(profile):
                    ring=profile[r-start]
                    mid=start+len(profile)//2
            if ring is None:
                b.fill(X,61,z-3,X,top-1,z+3,STONE)
                if r==11:
                    for j in range(-3,4):
                        mat='smooth_sandstone' if j%2 else 'cut_sandstone'
                        b.fill(X,66,z+j,X,top-1,z+j,mat)
                    b.fill(X,76,z-3,X,76,z+3,'smooth_sandstone')
                elif r in (12,22,24,32):
                    b.fill(X,66,z-3,X,66,z+3,SILL)
            else:
                # 券腹浅色连续。侧边倒阶的下半只向券脚加厚。
                if ring<top-1:
                    b.fill(X,ring+1,z-3,X,top-1,z+3,STONE)
                towards='west' if (r<mid)==(i>0) else 'east'
                block='smooth_sandstone' if abs(r-mid)<=1 else (
                      'smooth_sandstone_stairs[facing=%s,half=top]'%towards)
                b.fill(X,ring,z-3,X,ring,z+3,block)
            for j in (-3,3):
                for y in range(66,top):
                    if r==11:
                        mat='smooth_sandstone' if y>66 else 'cut_sandstone'
                    elif r in (12,22,24,32) and y<=(69 if r<24 else 67):
                        mat='smooth_sandstone'
                    elif ring is not None and y<=ring:
                        continue
                    elif ring is not None and y==ring+1 and abs(r-mid)>=2:
                        mat='sandstone'
                    else:
                        mat=faces[(r*7+3*y+j+((r+y)//4))%len(faces)]
                    b.set(X,y,z+j,mat)
            steps=(r-11)%3==0
            tread='stone_brick_stairs[facing=%s]'%uphill if steps else SILL
            b.fill(X,top,z-2,X,top,z+2,tread)
            for j in (-3,3):
                b.set(X,top,z+j,'smooth_stone')
        # 朱柱与绿框取绢本。浅芯并无确切花纹，坡底向两岸翘起收头。
        for j in (-3,3):
            if r in (3,9,15,22,29,35):
                b.fill(X,top+1,z+j,X,top+2,z+j,'stripped_mangrove_log')
                b.set(X,top+3,z+j,'dark_prismarine_slab')
            elif r==36:
                b.set(X,top+1,z+j,'dark_prismarine_stairs[facing=%s]'%uphill)
            else:
                mid=r in (0,6,12,18,19,25,26,32)
                b.set(X,top+1,z+j,'cut_sandstone' if mid else 'dark_prismarine')
                if r>=11 and (r-11)%3==0:
                    b.set(X,top+2,z+j,'mangrove_stairs[facing=%s]'%uphill)
                else:
                    b.set(X,top+2,z+j,'mangrove_fence')


def _autumn_screen(b,x,u,z,gate):
    """白粉矮墙压瓦，门洞直过，不冠门楼。"""
    for i in range(x,u+1):
        if abs(i-gate)>1:
            b.set(i,69,z,'andesite' if i%3==1 else 'tuff')
            b.set(i,70,z,'tuff' if i%3==1 else 'andesite')
            b.fill(i,71,z,i,73,z,'white_terracotta')
        if abs(i-gate)==2:
            b.fill(i,69,z,i,73,z,'stripped_dark_oak_log')
        if abs(i-gate)<=2:
            b.set(i,73,z,'dark_oak_log[axis=x]')
        b.set(i,74,z,'deepslate_tile_slab')


def _landing_house(b):
    """样1704、1196、1203均有墙东小长方。取绢本西门东窗、南短檐，不定屋名。"""
    from timber import _Frame,_roof
    t=_Frame(b,2685,740,'s')
    # 岸线北侧收住石基，台、前出一级均落在原有高地。
    t.f(-6,69,-4,6,69,4,'smooth_stone')
    t.f(-5,69,-3,5,69,3,STONE)
    t.f(-4,69,5,-2,69,5,'stone_brick_stairs[facing=north]')
    t.f(-5,70,-3,5,75,3,'air')
    t.f(-5,70,-3,5,71,-3,STONE)
    t.f(-5,72,-3,5,74,-3,'white_terracotta')
    for u in (-5,5):
        t.f(u,70,-3,u,71,3,STONE)
        t.f(u,72,-3,u,74,3,'white_terracotta')
    for j in (-3,1,3):
        for i in (-5,0,5):
            t.s(i,70,j,SILL)
            t.f(i,71,j,i,74,j,'stripped_spruce_log')
        t.f(-5,75,j,5,75,j,t.beam('dark_oak_log'))
    # 西间作开扇可进，原画为合扇。东间灰台墙、细格亮窗。
    t.f(-1,70,1,-1,73,1,'spruce_planks')
    t.s(-1,72,1,'dark_oak_fence')
    t.f(-4,73,1,-2,73,1,'dark_oak_fence')
    t.f(1,70,1,4,71,1,STONE)
    t.f(1,72,1,4,73,1,'white_stained_glass_pane')
    t.s(2,72,1,'spruce_planks')
    t.f(1,73,1,4,73,1,'dark_oak_fence')
    t.f(-5,74,1,5,74,1,'spruce_log[axis=x]')
    t.f(-5,74,3,5,74,3,GREEN)
    t.f(-4,74,3,-2,74,3,'blue_terracotta')
    for u in (-5,0,5):
        t.f(u,75,-3,u,75,3,t.beam('dark_oak_log',1))
        t.s(u,75,4,GREEN)
        t.s(u,74,4,t.stairs('dark_oak',2,True))
    _roof(t,76,11,7,1,'juan','gray','garden',(-5,0,5))


def _peaks_joint158(b):
    """两峰台西短折、台东墙脚及两间屋。桥东西的题签不据以另题此屋。"""
    # 书00005462及样1203均见台西短凸。绢本低栏内是同一浅石面。
    # 依桥东原地坪收北边，不外推低岸，也不把短凸升到亭顶。
    b.fill(2650,68,716,2653,68,716,SILL)
    b.fill(2647,68,717,2653,68,717,SILL)
    b.fill(2650,68,717,2652,68,717,'andesite')
    b.fill(2653,68,718,2653,68,719,SILL)
    b.fill(2654,68,732,2659,68,732,'andesite')
    b.set(2650,68,736,SILL)
    b.fill(2654,68,737,2655,68,738,SILL)
    b.set(2656,68,738,'andesite')
    # 台东折线与斜路相交。保留路面原宽、原高，横路处只铺石根。
    b.fill(2675,68,730,2676,68,730,SILL)
    b.fill(2676,68,731,2676,68,748,'smooth_stone')
    for z in range(735,741):
        b.set(2676,69,z,'andesite' if z%3==1 else 'tuff')
        b.set(2676,70,z,'tuff' if z%3==1 else 'andesite')
        b.fill(2676,71,z,2676,73,z,'white_terracotta')
        b.set(2676,74,z,'deepslate_tile_slab')
    b.fill(2677,68,741,2678,68,741,'smooth_stone')
    # 偏门外至檐阶。石根随墙折，石带沿檐前收边，留树间旱坡。
    b.fill(2677,68,742,2678,68,744,SILL)
    b.set(2677,68,745,'andesite')
    # 绢本两间屋西隔扇、东槛窗。合扇改为两旁各收一扇，门中两格可往返。
    for x in (2681,2684):
        b.set(x,70,741,'stripped_spruce_log')
        b.set(x,71,741,'mangrove_planks')
        b.fill(x,72,741,x,73,741,'dark_oak_fence')
        b.set(x,70,742,'spruce_trapdoor[open=true,facing=south]')
    b.fill(2686,71,741,2689,71,741,'polished_andesite')
    b.fill(2686,72,741,2689,72,741,'white_stained_glass_pane')
    b.fill(2686,73,741,2689,73,741,'mangrove_fence')
    for x in range(2679,2692):
        if 2681<=x<=2683:continue
        b.set(x,69,744,SILL if x in (2679,2691) else ('andesite','stone','tuff')[x%3])
    # 临湖另一短屋东门外。顺原坡脚两格散石，半级落在旱岸卵石上，非另建码头。
    b.set(2733,68,743,'andesite')
    b.set(2734,68,743,'tuff')
    b.set(2735,68,743,'andesite_slab')


def _autumn_east(b):
    # 绢本、余省九月景、石印本均见小门偏在直阶以东。台西还有一条上阶支路。
    # 直阶和台心保留，短墙退到旧脚位外。转入门内先西行，正对台阶再北上。
    b.fill(2661,68,742,2667,68,747,SILL)
    b.fill(2663,68,742,2665,68,746,'andesite')
    _autumn_screen(b,2655,2676,748,2672)
    for x,z0 in ((2655,738),(2676,741)):
        b.fill(x,69,z0,x,70,747,'tuff')
        b.fill(x,71,z0,x,73,747,'white_terracotta')
        b.fill(x,74,z0,x,74,747,'deepslate_tile_slab')
    # 资料46图上短墙东抵小屋，墙体收转以就现有湖岸，不移岸线。
    b.fill(2677,69,741,2679,70,741,'tuff')
    b.fill(2677,71,741,2679,73,741,'white_terracotta')
    b.fill(2677,74,741,2679,74,741,'deepslate_tile_slab')
    _landing_house(b)
    b.fill(2651,68,747,2653,68,749,'andesite')
    b.fill(2652,68,749,2675,68,749,SILL)
    b.fill(2671,68,744,2673,68,748,SILL)
    b.fill(2666,68,744,2672,68,746,'andesite')
    # 湖边门前与东屋台阶相接，步路仍只占旱地。
    b.fill(2675,68,749,2677,68,749,SILL)
    b.fill(2677,68,746,2677,68,748,SILL)
    b.fill(2678,68,746,2684,68,746,SILL)
    b.fill(2678,68,745,2680,68,745,'andesite')
    b.fill(2651,68,750,2677,68,750,'andesite')
    b.fill(2678,68,747,2685,68,747,'andesite')
    b.fill(2678,68,748,2678,68,750,'andesite')
    b.fill(2680,68,748,2684,68,748,'stone_brick_stairs[facing=north]')
    # 只锁住原坡脚标高。若不约束，自动整地会抬高下级路面。
    b.land(2680,749,2684,749,67)
    b.land(2681,750,2683,750,67)
    b.land(2680,751,2684,753,66)
    b.fill(2681,67,750,2683,67,750,'andesite_stairs[facing=north]')
    b.land(2671,752,2673,755,66)
    # 原旱坡分两级收脚。门前与东屋前两条踏步均为游览推拟，非水埠。
    for z0,y0 in ((751,68),(752,67)):
        b.fill(2671,y0,z0,2673,y0,z0,'stone_brick_stairs[facing=north]')
    # 自桥东沿高台西侧折南，再从临湖一面入，内外均可绕行。
    b.fill(2650,68,723,2653,68,735,SILL)
    b.fill(2651,68,724,2652,68,734,'andesite')
    b.fill(2651,68,733,2659,68,736,SILL)
    b.fill(2652,68,734,2658,68,735,'andesite')
    b.fill(2657,68,736,2660,68,743,SILL)
    b.fill(2659,68,742,2661,68,743,SILL)
    b.fill(2650,68,737,2653,68,747,'andesite')
    b.fill(2652,68,747,2654,68,747,SILL)
    for a,c,u,v in ((2649,723,2649,732),(2654,731,2660,731),
                    (2660,732,2660,736),(2649,733,2649,738)):
        for i in range(max(abs(u-a),abs(v-c))+1):
            X,Z=a+i*(a!=u),c+i*(c!=v)
            b.set(X,68,Z,SILL)
            if i in (0,3,6,9) or (X,Z)==(u,v):
                b.set(X,69,Z,'stripped_mangrove_log')
                b.set(X,70,Z,'dark_oak_slab')
            else:b.set(X,69,Z,'mangrove_fence')


def _autumn_pass(b):
    """图74、90。山口北临河三格，与东南围院分开。"""
    from timber import _Frame,_roof
    # 保留北面缓坡。岸边台只落在原旱地，前出两道檐柱。
    b.fill(2470,66,642,2494,68,654,STONE)
    b.fill(2470,69,642,2494,69,654,SILL)
    b.fill(2471,69,643,2493,69,653,'spruce_planks')
    b.fill(2470,70,642,2494,76,654,'air')
    for Z in (642,644,652,654):
        b.fill(2471,76,Z,2493,76,Z,'dark_oak_log[axis=x]')
        for X in (2471,2478,2486,2493):
            b.set(X,70,Z,'smooth_stone')
            b.fill(X,71,Z,X,74,Z,'stripped_mangrove_log')
            b.set(X,75,Z,'dark_prismarine')
            b.fill(X,76,641,X,76,655,'dark_oak_log[axis=z]')
            for d in (-1,1):
                if 2471<X+d<2493:
                    b.set(X+d,75,Z,'dark_oak_stairs[facing=%s,half=top]'%
                          ('west' if d>0 else 'east'))
    # 北面凭栏，南侧明间及两次间敞开。两山沿边作窄坐凳。
    for lo,hi in ((2472,2477),(2479,2485),(2487,2492)):
        b.fill(lo,70,642,hi,70,642,'mangrove_fence')
        b.fill(lo,75,644,hi,75,644,'warped_planks')
        b.fill(lo,75,652,hi,75,652,'warped_planks')
    for X in (2471,2493):
        b.fill(X,70,645,X,70,651,'dark_oak_fence')
        b.fill(X,71,645,X,71,651,'spruce_slab')
        X+=1 if X<2482 else -1
        b.fill(X,70,646,X,70,650,'spruce_slab')
    _roof(_Frame(b,2482,648,'s'),77,23,13,2,'juan','gray','study',(-11,-4,4,11))
    # 敞厅进路只沿山口折入，窄石径压低坡脚。无据不设匾。
    for x,z,u,v in ((2453,656,2484,658),(2453,659,2455,706),(2427,705,2452,707),
                    (2427,708,2429,714),(2479,655,2485,655)):
        b.fill(x,68,z,u,68,v,'andesite')
        b.fill(x,69,z,u,73,v,'air')
    b.fill(2480,69,655,2484,69,655,'stone_brick_stairs[facing=north]')


def _autumn_west_boards(b):
    """样1203、样1196。双鹤斋东山外至平湖秋月西滩。绢本左下另有低板桥。"""
    # 两岸相对的尖端间一条窄带。保留原岸折线和深槽，西口、东口逐排让水。
    for z,lo,hi in ((767,2307,2347),(768,2307,2347),(769,2307,2347),
                    (770,2307,2347),(771,2307,2348),(772,2306,2349),
                    (773,2306,2349),(774,2306,2350),(775,2306,2350),
                    (776,2306,2351),(777,2306,2351)):
        b.water(lo,z,2317,z)
        b.water(2337,z,hi,z)
    # 两端承枕退在实岸。西端北转即沿山下走，不在山体中开槽。
    b.land(2304,769,2304,775,67)
    b.fill(2304,67,769,2304,67,775,'andesite')
    b.land(2304,768,2305,768,67)
    b.fill(2305,67,769,2305,67,775,'stripped_dark_oak_log[axis=z]')
    b.fill(2351,67,769,2352,68,775,'stone')
    b.fill(2352,68,769,2352,68,775,'stripped_dark_oak_log[axis=z]')
    b.fill(2353,68,770,2357,68,774,'coarse_dirt')
    b.fill(2353,68,771,2357,68,773,'andesite')
    # 画中两头朱栏，中板两侧留空。柱头、桩位、榫梁和纵坡为图意推拟。
    for x in range(2305,2353):
        d=min(x-2305,2352-x)
        face='east' if x<2328 else 'west'
        y=68+int(x>=2307)+int(d>=5)
        deck='spruce_stairs[facing='+face+']' if d in (0,5) or x==2307 else 'spruce_planks'
        b.fill(x,y,769,x,y,775,deck)
        b.fill(x,y+1,769,x,y+3,775,'air')
        for z in (769,775):
            if d:
                b.set(x,y-1,z,'dark_oak_log[axis=x]')
            if d<=17:
                b.set(x,y+1,z,'mangrove_fence')
                if d in (1,6,12,17):
                    b.set(x,y+1,z,'stripped_mangrove_log')
                    b.set(x,y+2,z,'warped_slab')
        if d:
            b.set(x,y-1,772,'spruce_log[axis=x]')
    for x in (2314,2322,2334,2342):
        b.fill(x,69,769,x,69,775,'stripped_dark_oak_log[axis=z]')
        for z in (770,774):
            b.fill(x,62,z,x,68,z,'dark_oak_log')


def _autumn_west(b):
    """西北方亭。样1196的西折细线参绢本取折廊，晚期廊顶与门洞推拟。"""
    b.fill(2390,68,694,2402,68,706,STONE)
    b.fill(2389,70,693,2403,75,707,'air')
    pavilion(b,2396,69,700,13,sides=4,levels=1,tile='gray',base=1,h=8)
    b.fill(2395,68,707,2397,68,715,'andesite')
    b.fill(2395,69,708,2397,72,715,'air')
    b.fill(2395,69,708,2397,69,708,'stone_brick_stairs[facing=north]')
    for x,z,u,v in ((2402,700,2404,700),(2404,700,2404,710),
                    (2404,710,2407,710),(2407,710,2407,732),(2407,732,2411,732)):
        b.fill(x-2,68,z-2,u+2,68,v+2,STONE)
        gallery(b,x,69,z,u,v,5,'gray')
    # 亭东、折角、北卷西侧通廊。西山门扇让开，柱线仍落在门旁。
    b.fill(2401,70,699,2403,72,701,'air')
    for x,z in ((2404,700),(2404,710),(2407,710),(2407,732)):
        b.fill(x-1,69,z-1,x+1,69,z+1,SILL)
        b.fill(x-1,70,z-1,x+1,72,z+1,'air')
    b.fill(2410,69,731,2414,69,733,'spruce_planks')
    b.fill(2410,70,731,2414,73,733,'air')
    b.fill(2412,74,730,2412,74,734,'dark_oak_log[axis=z]')
    for Z in (730,734):
        b.fill(2412,70,Z,2412,73,Z,'stripped_dark_oak_log')
    for X,side in ((2404,'east'),(2410,'west')):
        b.fill(X,69,715,X,69,717,'stone_brick_stairs[facing=%s]'%side)
    b.fill(2405,70,715,2409,72,717,'air')
    # 绢本折廊有下栏，横穿的石径两边均开口。亭南与北中间上步。
    for X in (2405,2409):
        for Z in (*range(713,715),*range(718,730)):
            if b.get(X,70,Z) in (None,'air'):
                b.set(X,70,Z,'mangrove_fence')
    for X in (2390,2402):
        for Z in range(695,706):
            if b.get(X,70,Z)=='dark_oak_fence':
                b.set(X,70,Z,'mangrove_fence')
    for Z in (694,706):
        for X in (*range(2391,2394),*range(2399,2402)):
            b.set(X,70,Z,'mangrove_fence')
    b.fill(2391,70,696,2391,70,704,'spruce_slab')

    # 图咏小序称竹树蒙密。取绢本折屋后及亭西树石间，位置、竿数仅写意。
    for x,z in ((2386,701),(2391,689),(2439,711),(2445,712),(2467,711)):
        for dx,dz,h in ((-2,0,7),(-1,-2,9),(0,1,11),(1,-1,10),(2,1,6),(0,2,8)):
            X,Z=x+dx,z+dz
            b.set(X,68,Z,'grass_block')
            for i in range(h):
                leaf='large' if i>=h-2 else ('small' if i==h-3 else 'none')
                b.set(X,69+i,Z,'bamboo[age=1,leaves=%s,stage=%d]'%(leaf,int(i==h-1)))


def _peaks_toe163(b):
    """两峰台下偏门、横屋檐座及隔树短屋。只在原旱地上收石脚。"""
    # 绢本31、九月景偏门下通趾。沿原有回角线落下皮，门洞和三格旧路不动。
    for z in range(739,748):
        b.set(2655,68,z,'tuff' if z%3 else 'andesite')
    for x in (*range(2655,2671),2674,2675):
        b.set(x,68,748,SILL if x in (2655,2670,2674) else ('andesite','stone','tuff')[x%3])
    # 台东两间屋西踏、东槛。灰槛下另见浅色边石，西踏仍照原扇口。
    for x in range(2679,2692):
        b.set(x,68,744,'andesite' if x%2 else 'tuff')
        if x not in (2679,2691):
            b.set(x,69,744,'smooth_stone_slab[type=double]')
    for x in range(2681,2684):
        b.set(x,68,745,SILL)
        b.set(x,67,749,'andesite' if x!=2682 else SILL)
    for z in range(737,744):
        b.set(2691,68,z,'andesite' if z%2 else 'tuff')
    # 近湖短屋南山面。绢本三角内为横向彩枋纹，窗孔无据，保留原有柱和两边梁头。
    for x in (2725,2727):
        b.set(x,76,745,'dark_prismarine_slab[type=double]')
        b.set(x,75,745,'warped_planks')
    # 灰脚以下多道横缝。以双层平石表示，外收一皮，不外推至水里。
    for x in range(2723,2730):
        b.set(x,67,745,'smooth_stone_slab[type=double]')
        b.set(x,68,745,'polished_andesite_slab[type=double]')
        b.set(x,69,745,'smooth_stone_slab[type=double]')
        b.set(x,66,746,'polished_andesite' if x in (2723,2729) else 'stone')
        b.set(x,67,746,'smooth_stone_slab')
    # 树东旱坡原有两级突落，踏步、石块位置为游览推拟。南缘走原有低滩。
    b.set(2722,68,745,'andesite_slab')
    b.set(2722,66,746,'tuff')
    b.set(2722,67,746,'andesite')
    b.set(2722,67,747,'andesite_slab')
    for x in range(2724,2730):
        b.set(x,66,747,'tuff' if x in (2724,2729) else ('stone' if x==2726 else 'andesite'))
        if x>=2725:b.set(x,65,747,'tuff' if x%2 else 'andesite')
    b.set(2730,66,746,'andesite')
    b.set(2730,67,746,'tuff')
    b.set(2730,66,745,'tuff')
    b.set(2731,66,745,'andesite')
    b.set(2731,68,744,'andesite_slab')
    _peaks_east187(b)


def _peaks_east187(b):
    """绢本31隔树山面，样1203夹石小记。屋、亭分立，两者均不系额。"""
    # 南山面自灰脚至粉墙同宽。上下青枋之间见两竖，中央留浅色横木。
    b.fill(2723,70,745,2729,70,745,'deepslate_bricks')
    for d in (-1,1):
        b.fill(2726+3*d,71,745,2726+3*d,73,745,'white_terracotta')
        b.set(2726+2*d,74,745,'dark_prismarine')
        b.set(2726+d,74,745,'warped_planks')
        b.set(2726+2*d,75,745,'stripped_spruce_log[axis=x]')
        b.set(2726+d,75,745,'stripped_spruce_log')
        b.set(2726+d,76,741,'stripped_spruce_log')
    b.set(2726,74,745,'stripped_oak_log[axis=x]')
    b.set(2726,75,745,'birch_planks')
    b.set(2726,76,745,'warped_planks')
    b.fill(2725,77,741,2727,77,741,'dark_oak_log[axis=x]')
    # 侧踏、亭阶的抱头石均属推拟。东踏南端给原来贴湖的低径留口。
    for x,z in ((2722,737),(2722,741),(2730,741)):
        b.set(x,68,z,'andesite')
        b.set(x,69,z,'polished_andesite_slab')
    # 滩路折角在半级，东门南一踏收进一格，外沿留整块平石接低路。
    b.set(2730,68,744,'polished_andesite')
    b.set(2730,69,744,'air')
    b.set(2729,69,744,'stone_brick_stairs[facing=west]')
    # 亭座顺坡包入的草面收为石，坡外原叠石不动。亭内横梁上补短柱承顶。
    for x in range(2782,2791):
        for z in range(679,688):
            if abs(x-2786)+abs(z-683)>6:continue
            for y,mat in ((69,'stone'),(70,'andesite')):
                if b.get(x,y,z)=='grass_block':b.set(x,y,z,mat)
    for dx,dz in ((-2,-3),(-2,3),(-3,-2),(-3,2),(2,3),(3,2)):
        b.set(2786+dx,68,683+dz,'stone')
    for x in range(2785,2788):
        b.fill(x,68,688,x,68,689,'stone')
    for x in (2784,2788):
        b.set(x,68,688,'stone')
        b.set(x,69,688,'andesite')
        b.set(x,70,688,'polished_andesite_slab')
    b.set(2788,68,689,'andesite')
    b.set(2788,69,689,'cobblestone_slab')
    for d in (-1,1):
        for dz in (1,2):
            b.set(2786,77,683+dz*d,'stripped_spruce_log[axis=z]')
        b.set(2786+d,78,683,'stripped_spruce_log')
    b.fill(2785,79,683,2787,79,683,'dark_oak_log[axis=x]')


def _autumn(b):
    # 嘉庆十六年改三卷，卷间通敞，三间面阔。
    _land(b,666,469,676,481)
    _walk(b,(662,467),(669,467),(669,481))
    _walk(b,(673,472),(685,471),(691,467),(706,468))
    for i,v in enumerate((472,475.5,479)):
        _hall(b,671,v,33,13,3,'study','juan',interior=(i==0))
    x,z=P(671,475.5)
    for j in (-14,0):
        # 过卷留柱，间内不重复设置两面外檐隔扇。
        for a in (-15,-5,7):
            b.fill(x+a,70,z+j+3,x+a+(10 if a==-5 else 8),73,z+j+8,'air')
        b.fill(x-16,69,z+j+7,x+16,69,z+j+7,'spruce_planks')
    _tablet(b,x,74,z+20,'平湖秋月')
    # 晚期三卷殿前阶向东接岸。只顺坡找平转角的两格，不向湖内续台。
    b.land(2431,773,2432,773,68)
    _autumn_flank(b)
    _autumn_court(b)
    _tree(b,680,475,'willow')
    _tree(b,689,473,'willow')
    _tree(b,697,469,'flower')
    _tree(b,664,473,'pine')
    _autumn_west(b)
    _autumn_west_boards(b)
    _autumn_pass(b)
    _walk(b,(706,468),(707.5,468))
    _autumn_drawbridge(b)
    _autumn_east(b)
    _peaks_joint158(b)
    _peaks_toe163(b)
    _peaks_bearing185(b)
    _mark(b,'平湖秋月',671,478,70)


def _peaks_bearing185(b):
    """桥东高台和折墙两间。只收原阶、台肩和两间屋的檐柱。君子轩签不作单屋定位。"""
    # 绢本三十一、九月景与旧照：阶边浅石顺踏跺低收，南正口两边仍接石栏。
    # 原边高出整格。保留当中五列踏面，边顶与同级上半步齐，下半步高半格。
    for x in (2661,2667):
        for j in range(12):
            z,y=730+j,80-j
            b.set(x,y+1,z,'air')
            b.set(x,y,z,'polished_diorite')
            # 两侧贴面续用台身杂石。台座下两皮外扩的原边界不动。
            for h in range(69,y):
                if (z+h)%5 in (0,1):
                    b.set(x,h,z,'andesite' if (h+2*z)%3 else 'tuff')
            if b.get(x,68,z) in (None,'air'):
                b.set(x,68,z,'stone')
    for x in range(2662,2667):
        if b.get(x,68,741) in (None,'air'):
            b.set(x,68,741,'stone_bricks')

    # 绢本偏门东为两柱间，檐前横枋在三柱上连贯，额字不可读。补檐口下缘与实脚。
    # 屋架、隔扇和原踏步不变，砖石材种和上皮分缝依现有尺度拟合。
    for x in (2680,2685,2690):
        for z in (737,741,743):
            b.set(x,68,z,'stone_bricks')
        b.set(x,70,743,'smooth_stone')
    b.set(2679,68,741,'smooth_stone')
    for x in (2681,2682,2683,2684,2686,2687,2688,2689):
        b.set(x,75,744,'dark_prismarine_slab[type=top]')


def build(b):
    """整段按景号建造，不改全园边界、不生成地图文件。"""
    _anyou(b)
    _academy(b)
    _purple(b)
    _harvest(b)
    _willow(b)
    _west_peak(b)
    _fish(b)
    _village(b)
    _double_crane(b)
    _sky(b)
    _pearl(b)
    _fanghu(b)
    _three_moons(b)
    _docks(b)
    _peaks(b)
    _autumn(b)
