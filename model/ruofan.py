"""若帆之阁至武圣祠。取样 1203 和 032-1，早图只补立面构件。
图据、换算与未能断定的房名详 notes/北墙下的若帆之阁.md。
"""
from math import ceil, sin, cos, sqrt
from random import Random
from timber import _Frame, _roof, wall, hall, pavilion, gate, gallery, _path

OAK='stripped_spruce_log'
BEAM='dark_oak_log'
POST='stripped_dark_oak_log'
RAIL='spruce_fence'
FLOOR='spruce_planks'
ASH='polished_andesite'
FRONT='smooth_stone'
RUBBLE='stone_bricks'
TILE='deepslate_tiles'
HALF='deepslate_tile_slab'
ROCKS=('tuff','andesite','stone','mossy_cobblestone','cobblestone','gray_terracotta')
# X=2370 以晚图大北门至天宇空明为准，兼校图 7.43，Z=223 略抽向北墙。南岸线和驳石单独描。
R=(2370,223)
A=(2343,209)
Q=(2427,178)
N=(2778,161)


def _road(b,pts,r=2,mat=ASH):
    for p,q in zip(pts,pts[1:]):
        for x,z in _path(*p,*q):
            b.land(x-r,z-r,x+r,z+r)
            b.fill(x-r,68,z-r,x+r,68,z+r,mat)
            for u in range(x-r,x+r+1):
                for v in range(z-r,z+r+1):
                    for y in range(69,73):
                        if b.get(u,y,v) not in ROCKS+('grass_block',):break
                        b.set(u,y,v,'air')
            if (x*7+z)%11==0:b.set(x,68,z,'andesite')


def _stone_steps(b,x,z,f,h,dx,dz,r=2,treads='stone_brick'):
    """从平面前一格起向高处升，一格一级。"""
    face={(1,0):'east',(-1,0):'west',(0,1):'south',(0,-1):'north'}[dx,dz]
    for j in range(h):
        X,Z=x+dx*j,z+dz*j
        for side in range(-r-1,r+2):
            u,v=X+side*dz,Z-side*dx
            if f+j>68:b.fill(u,68,v,u,f+j-1,v,RUBBLE)
            b.fill(u,f+j+1,v,u,f+j+3,v,'air')
            b.set(u,f+j,v,FRONT if abs(side)>r else treads+'_stairs[facing='+face+']')


def _frame(b,x,z,h,w,d,r,style='service',o=2,kind='xie'):
    _roof(_Frame(b,x,z,'s'),h,w,d,o,kind,'gray',style,list(r))


def _footing(b,x,z,w,d,f,lower=68):
    b.land(x-w,z-d,x+w,z+d)
    if f-2>=lower:
        b.fill(x-w,lower,z-d,x+w,f-2,z+d,RUBBLE)
    b.fill(x-w,f-1,z-d,x+w,f-1,z+d,FRONT)
    b.fill(x-w+1,f-1,z-d+1,x+w-1,f-1,z+d-1,FLOOR)


def _paper(b,x,z,f,y,axis,j,door=False,lit=False,transparent=False):
    """窗扇按开间分组。一格相当半米，借贴立的小窗格表现原图分段。"""
    if door:return
    b.set(x,f,z,'stripped_spruce_log[axis='+axis+']')
    if j in (-1,1):
        b.fill(x,f+1,z,x,y-1,z,POST)
    else:
        b.fill(x,f+1,z,x,y-1,z,'glass_pane' if transparent else 'white_stained_glass_pane')
        if lit:
            b.set(x,y-1,z,'shroomlight')
    b.set(x,y,z,'spruce_log[axis='+axis+']')


def _post(b,x,z,f,e,wood=OAK):
    b.fill(x,f,z,x,e,z,wood)
    if f==71:b.set(x,f,z,ASH)
    b.set(x,e,z,POST)


def _light(b,x,y,z):
    b.set(x,y+1,z,'dark_oak_planks')
    b.set(x,y,z,'lantern[hanging=true]')


def _apron(b,x,z,w,d,h,col,shade):
    """有挂檐板的外挑腰檐。主楼木边起如意头，安止用素方砖色。"""
    for span,other,axis in ((w,d,'x'),(d,w,'z')):
        for s in (-1,1):
            for j in range(-span-2,span+3):
                def place(v,a,m):
                    u,v=(j,v*s) if axis=='x' else (v*s,j)
                    b.set(x+u,h+a,z+v,m)
                place(other+1,0,shade)
                place(other+2,-1,HALF+'[type=top]')
                place(other+1,-1,TILE)
                if shade==FLOOR and (abs(j) in (1,7,11,span)):
                    place(other+1,0,'stripped_oak_log')
                    place(other+2,0,'spruce_slab')
                if abs(j)==span+2:place(other+2,0,HALF)
                elif j in col:place(other+1,-2,BEAM+'[axis='+('z' if axis=='x' else 'x')+']')


def _rail(b,x,z,f,w,d,cols,rows,holes):
    for s in (-1,1):
        for k in range(-w+1,w):
            if k not in cols and (k,d*s) not in holes:
                b.set(x+k,f,z+d*s,RAIL)
        for k in range(-d+1,d):
            if k not in rows and (w*s,k) not in holes:
                b.set(x+w*s,f,z+k,RAIL)


def _lining(b,x,z,f,w,d,cols,rows,hi,aps,wood=OAK):
    """内金柱与周廊。aps 为墙面各开敞段，外廊独立处理。"""
    e=f+hi-1
    for l,t,axis,grid,a in ((w,d,'x',cols,'sn'),(d,w,'z',rows,'ew')):
        for s,k in ((1,a[0]),(-1,a[1])):
            for j in range(-l,l+1):
                u,v=(x+j,z+s*t) if axis=='x' else (x+s*t,z+j)
                if j in grid:
                    _post(b,u,v,f,e,wood)
                else:
                    rel=min((j-c for c in grid),key=abs)
                    _paper(b,u,v,f,e-2,axis,rel,j in aps.get(k,()),transparent=True)
                    b.fill(u,e-1,v,u,e,v,BEAM+'[axis='+axis+']')
    for j in cols[1:-1]:
        b.fill(x+j,e-1,z-d,x+j,e-1,z+d,BEAM+'[axis=z]')
    for j in rows[1:-1]:
        b.fill(x-w,e-1,z+j,x+w,e-1,z+j,BEAM+'[axis=x]')
    if f>71:
        for i in (cols[1],cols[-2]):
            for j in (rows[1],rows[-2]):
                if abs(i)>1 and abs(j)>1:
                    _light(b,x+i,e-2,z+j)


def _bookroom(b,x,z,f):
    """北面留远眺，南向隔扇间置小条案，供坐卧的木平台两侧开。"""
    for s in (-1,1):
        i=x+s*7
        b.fill(i-1,f,z-3,i+1,f,z+3,'dark_oak_planks')
        b.fill(i+s,f,z-3,i+s,f,z+3,'spruce_planks')
        for j in (-3,3):
            b.set(i,f,z+j,'stripped_oak_log')
            b.set(i,f+1,z+j,'oak_slab')
        b.fill(i,f+1,z-2,i,f+1,z+2,'red_carpet')
        b.fill(i-3*s,f,z-1,i-3*s,f,z+1,'dark_oak_slab[type=top]')
        b.set(i-3*s,f+1,z,'flower_pot' if s<0 else 'potted_bamboo')
    b.fill(x-2,f,z-2,x+2,f,z+3,'brown_carpet')
    b.fill(x-1,f,z-1,x+1,f,z+2,'red_carpet')


def _ruofan(b):
    x,z=R
    cols=(-10,-4,4,10)
    rows=(-7,-2,2,7)
    _footing(b,x,z,14,11,71,65)
    b.fill(x-14,77,z-11,x+14,77,z+11,FLOOR)
    _apron(b,x,z,13,10,77,cols,FLOOR)
    _frame(b,x,z,85,27,21,cols,'garden',3)
    for f in (71,78):
        e=f+6
        for s in (-1,1):
            for j in (-13,*cols,13):
                _post(b,x+j,z+10*s,f,e-1)
                b.set(x+j,e-2,z+11*s,'spruce_stairs[half=top,facing='+('north' if s==1 else 'south')+']')
                b.set(x+j,e-1,z+11*s,'stripped_dark_oak_log[axis=z]')
            for j in rows:
                _post(b,x+13*s,z+j,f,e-1)
                b.set(x+14*s,e-1,z+j,'stripped_dark_oak_log[axis=x]')
            b.fill(x-13,e-1,z+10*s,x+13,e-1,z+10*s,BEAM+'[axis=x]')
            b.fill(x+13*s,e-1,z-10,x+13*s,e-1,z+10,BEAM+'[axis=z]')
            for k in (-12,-9,-5,-3,3,5,9,12):
                b.set(x+k,e-2,z+10*s,'dark_oak_stairs[half=top,facing='+('east' if k>0 else 'west')+']')
            for k in range(-9,10):
                if f==78 and k in (-9,-8,-6,-5,-3,-1,0,1,3,5,6,8,9):
                    b.set(x+13*s,e-2,z+k,'spruce_slab[type=top]')
        # 槛窗后退到金柱。南当心间和北东次间开门，早图所绘六扇在一米两格下简作两侧收扇。
        slots={'s':range(-3,4),'n':range(5,10)}
        if f==71:slots.update(w=range(-1,2),e=range(-1,2))
        _lining(b,x,z,f,10,7,cols,rows,7,slots)
        for v in (-7,7):
            i=x+7 if v<0 else x
            span=2 if v<0 else 3
            for s in (-span,span):
                b.fill(i+s,f,z+v,i+s,f+3,z+v,'spruce_trapdoor[half=bottom,open=true,facing='+('west' if s<0 else 'east')+']')
                b.set(i+s,f+4,z+v,'stripped_spruce_log[axis=x]')
        # 早图北面的西次间和西北角围窗，其余外廊仅挂落坐凳栏杆。
        gaps={(k,10) for k in range(-3,4)} if f==71 else set()
        if f==71:gaps|={(i,j) for i in (-13,13) for j in (-1,0,1)}
        gaps|={(i,-10)for i in (11,12)}
        if f==78:gaps|={(-13,k)for k in (-9,-8)}
        _rail(b,x,z,f,13,10,cols,rows,gaps)
        if f==78:
            for i in (-12,-11,-9,-8,-7,-6,-5):
                _paper(b,x+i,z-10,f,f+4,'x',0)
            for j in (-9,-8):
                _paper(b,x-13,z+j,f,f+4,'z',0)
            _bookroom(b,x,z,f)
        else:
            for i in (-9,9):
                b.fill(x+i,f,z-5,x+i,f,z-3,'bookshelf')
                b.fill(x+i,f+1,z-5,x+i,f+1,z-3,'spruce_slab')
                b.fill(x+i,f,z+3,x+i,f,z+5,'spruce_stairs[facing='+('east' if i>0 else 'west')+']')
        for i in (-4,4):
            _light(b,x+i,f+4,z+9)
    b.fill(x-4,82,z+11,x+4,83,z+11,'dark_oak_planks')
    for i in (-4,4):
        b.set(x+i,82,z+12,'stripped_oak_log[axis=z]')
    b.plaque(x,82,z+12,'若帆之閣')
    # 南面台明和七级踏跺。水面以上五级，水下两级。游船沿东西向经过。
    b.fill(x-6,65,235,x+6,70,236,RUBBLE)
    b.fill(x-6,70,235,x+6,70,236,FRONT)
    for i in range(7):
        for s in range(-5,6):
            b.fill(x+s,60,237+i,x+s,68-i,237+i,RUBBLE)
            d='stone_brick_stairs[facing=north'+(',waterlogged=true' if i>=4 else '')+']'
            b.set(x+s,69-i,237+i,FRONT if abs(s)>3 else d)


def _anzhi(b):
    x,z=A
    _footing(b,x,z,8,7,71)
    b.fill(x-7,77,z-6,x+7,77,z+6,FLOOR)
    _apron(b,x,z,7,6,77,(-7,0,7),'stone_bricks')
    _frame(b,x,z,84,15,13,(-7,0,7),'service',2)
    for f in (71,78):
        for i in (-7,0,7):
            for k in (-6,6):
                _post(b,x+i,z+k,f,f+5)
                b.set(x+i,f+4,z+k+(1 if k>0 else -1),BEAM+'[axis=z]')
            b.fill(x+i,f+5,z-6,x+i,f+5,z+6,BEAM+'[axis=z]')
        for s in (-1,1):
            b.fill(x-7,f+5,z+6*s,x+7,f+5,z+6*s,BEAM+'[axis=x]')
            for j in (-3,2):_post(b,x+7*s,z+j,f,f+5)
        for j in range(-6,7):
            if j==0:continue
            _paper(b,x+j,z-3,f,f+4,'x',0,door=(f==71 and -5<=j<=-2))
            if f==78:
                _paper(b,x+j,z+6,f,f+4,'x',0)
            elif j>0:b.set(x+j,f,z+6,RAIL)
        for j in range(-5,6):
            for s in (-1,1):
                if j in (-3,2):continue
                if f==78 and ((s==1 and j>=3)or (s==-1 and -5<=j<=-4)):continue
                if f==78 or j<-3:_paper(b,x+7*s,z+j,f,f+4,'z',0)
                elif abs(j)>1:b.set(x+7*s,f,z+j,RAIL)
        if f==78:
            for i in range(-6,7):
                if i!=0:_paper(b,x+i,z-6,f,f+4,'x',0)
            # 北廊开口转入西抱厦，东次间给跨空游廊。
            for i in (-5,4):b.fill(x+i-1,f,z-3,x+i+1,f+3,z-3,'air')
            b.fill(x-6,f,z+3,x-3,f,z+5,'spruce_planks')
            b.fill(x-5,f+1,z+3,x-3,f+1,z+4,'light_gray_carpet')
            b.fill(x-2,f,z,x+5,f,z,'brown_carpet')
        # 用南北内檩串接两盏灯的承木与前后檐枋。
        for i in (-4,4):
            b.fill(x+i,f+5,z-6,x+i,f+5,z+6,BEAM+'[axis=z]')
            _light(b,x+i,f+4,z+1)
    # 仅在楼上连通。早样跨空一间九尺，下净六尺八。上接 032-1 的错位廊角。
    for i in range(2350,2358):
        b.fill(i,77,212,i,77,216,FLOOR)
        b.fill(i,78,213,i,81,215,'air')
        if 2351<=i<=2356:
            for j in (212,216):
                _paper(b,i,j,78,81,'x',0)
                b.set(i,82,j,BEAM+'[axis=x]')
            b.fill(i,75,212,i,76,216,'air')
            for j in (212,216):b.set(i,76,j,BEAM+'[axis=x]')
    for j in (213,215):
        b.fill(2351,76,j,2356,76,j,BEAM+'[axis=x]')
    # 中心双层卧梁，上接廊板。下缘留在 Y75，不挤占下层通路。
    b.fill(2351,75,214,2356,76,214,BEAM+'[axis=x]')
    for i in (2350,2357):
        b.fill(i,78,214,i,81,214,'air')
    for j in range(211,218):
        b.fill(2350,82+(3-abs(j-214))//2,j,2357,82+(3-abs(j-214))//2,j,TILE if abs(j-214)<3 else HALF+'[type=top]')
    b.fill(2350,84,214,2357,84,214,'polished_deepslate_slab')
    # 西北小抱厦到叠石。
    b.fill(2332,77,203,2336,77,207,FLOOR)
    b.fill(2332,78,204,2336,81,205,'air')
    for j in (203,207):
        b.fill(2332,78,j,2335,78,j,RAIL)
        b.fill(2332,82,j,2336,82,j,BEAM+'[axis=x]')
        _post(b,2332,j,78,82)
    _frame(b,2334,205,83,5,5,(-2,2),o=1,kind='juan')


def _rock(b,x,z,w,d,h,seed,top=69,green=True):
    """出山处由几层错台组成，山脚不画成齐边矩形。相叠时只增加高度。"""
    rng=Random(seed)
    for i in range(-w,w+1):
        for j in range(-d,d+1):
            X,Z=x+i,z+j
            q=(i/w)**2+(j/d)**2
            q+=.085*sin(X*.87+Z*.23)+.058*cos(Z*1.12)+.03*sin((X-Z)*1.96)
            if q>1:continue
            H=top+int(h*min(1,max(0,1-q)**.745)+rng.uniform(-.7,.78))
            for y in range(68,H+1):
                if b.get(X,y,Z) is None:
                    if y==H and green and rng.random()<.56:mat='grass_block'
                    elif y<H-4:mat='stone'
                    else:mat=rng.choice(ROCKS)
                    b.set(X,y,Z,mat)


def _bend(b,pts,h=71):
    for (x,z),(a,c) in zip(pts,pts[1:]):
        b.fill(min(x,a)-2,68,min(z,c)-2,max(x,a)+2,h-2,max(z,c)+2,'stone_bricks')
        gallery(b,x,h-1,z,a,c,5)
    for x,z in pts[1:-1]:
        b.fill(x-1,h,z-1,x+1,h+3,z+1,'air')


def _ascent(b,x1,x2,z,f,h,breaks):
    """爬山廊沿坡分段。地面坐实，几段短踏跺间留平台。"""
    d=1 if x1<x2 else -1
    n=abs(x1-x2)
    H=f
    assert sum(breaks.values())==h-f
    levels=[]
    for j in range(n+1):
        step=any(k<=j<k+r for k,r in breaks.items())
        H+=int(step)
        levels.append(H)
        x=x1+j*d
        face=('east' if d>0 else 'west')
        b.fill(x,68,z-2,x,H-2,z+2,RUBBLE)
        b.fill(x,H,z-2,x,H+6,z+2,'air')
        b.fill(x,H-1,z-1,x,H-1,z+1,'spruce_stairs[facing='+face+']' if step else FLOOR)
        for i in (-2,2):
            b.set(x,H-1,z+i,ASH)
            b.set(x,H,z+i,RAIL)
            b.set(x,H+4,z+i,BEAM+'[axis=x]')
            if j%5==0 or j==n:
                b.fill(x,H,z+i,x,H+4,z+i,POST)
                b.set(x,H,z+i,FRONT)
                b.fill(x,H+4,z-3,x,H+4,z+3,OAK+'[axis=z]')
        # 相邻段并檩，檐下跨步处最低留三格。
        for i in range(-3,4):
            c=abs(i)
            k=H+5+(3-c)//2
            if j and levels[-2]<H:
                b.set(x,k-1,z+i,TILE if c!=2 else BEAM+'[axis=x]')
            b.set(x,k,z+i,TILE if c%2 else HALF)
        if j%9==3:_light(b,x,H+4,z)
    assert H==h


def _west(b):
    # 032-1 北土埂、叠石、西南月牙墙以及两门。
    for i,(x,z,w,d,h) in enumerate(((2317,213,9,17,7),(2324,215,12,15,10),
        (2325,203,12,10,7),(2332,201,11,9,7),(2338,196,14,6,5),
        (2348,195,8,5,5),(2360,191,11,6,6),(2368,190,9,6,5),
        (2378,187,16,7,5),(2332,223,6,8,5),(2320,221,7,8,5))):
        _rock(b,x,z,w,d,h,9312+i,green=i>3)
    # 方亭周围的平台低于北抱厦一步。西门至亭另设一条借山势的踏跺。
    b.fill(2319,77,202,2333,77,222,ASH)
    b.fill(2319,78,202,2333,85,222,'air')
    b.fill(2319,73,202,2333,76,222,'andesite')
    b.fill(2318,71,206,2332,73,220,'stone')
    _stone_steps(b,2310,215,69,9,1,0,1)
    _road(b,[(2303,225),(2309,225),(2309,215)],1)
    for i in range(2310,2320):
        h=69+i-2310
        b.fill(i,h+1,214,i,h+6,216,'air')
    for x in range(2319,2332):
        for z in range(202,223):
            if b.get(x,72,z) is None:
                b.fill(x,68,z,x,72,z,'stone')
    pavilion(b,2324,77,215,9,base=1,h=6)
    for j in (214,215,216):
        b.fill(2318,78,j,2323,80,j,'air')
        b.fill(2319,77,j,2323,77,j,ASH)
    b.fill(2323,78,206,2325,80,214,'air')
    b.fill(2323,77,206,2325,77,214,ASH)
    b.fill(2323,77,204,2334,77,206,ASH)
    b.fill(2323,78,204,2334,81,206,'air')
    # 门前路石，西北双扇板门。南门有顶，西墙南端弧转向东。
    _road(b,[(2293,163),(2294,186),(2292,220),(2305,225),(2317,232),(2328,232),(2329,221),(2338,221)],2)
    _road(b,[(2294,184),(2303,184)],1)
    _road(b,[(2309,184),(2318,188),(2334,188),(2339,198)],1)
    for pts in ([(2306,230),(2308,234),(2313,238),(2320,240),(2336,240)],):
        for p,q in zip(pts,pts[1:]):
            wall(b,p[0],69,p[1],q[0],q[1],5)
    b.fill(2310,69,219,2311,72,225,'air')
    b.fill(2309,69,217,2310,72,218,'air')
    gate(b,2306,69,225,11,5,'w','gray','service')
    b.fill(2311,69,220,2312,72,225,'air')
    # 山径挖口旁去掉两块孤石，台阶上方留足净空。
    for p in ((2311,74,213),(2310,73,217)):
        b.set(*p,'air')
    # 安止楼南侧曲折廊，分两次南下，碧澜亭临水。
    _bend(b,[(2340,215),(2340,225),(2337,225),(2337,239),(2344,239)])
    _stone_steps(b,2333,231,69,2,1,0,1)
    b.fill(2335,71,230,2339,74,232,'air')
    b.fill(2342,65,234,2352,69,244,RUBBLE)
    pavilion(b,2347,70,239,9,base=1,h=7)
    b.fill(2340,71,238,2344,74,240,'air')
    b.fill(2340,70,238,2344,70,240,FLOOR)
    for s in (-1,1):
        b.fill(2347-3,71,239+4*s,2347+3,71,239+4*s,'spruce_fence')
    _anzhi(b)
    b.fill(2339,71,214,2341,74,217,'air')
    b.fill(2339,70,214,2341,70,217,FLOOR)
    # 西山墙口到主阁楼下的矮台与短阶，楼下无中柱阻断通行。
    _stone_steps(b,2355,223,69,2,1,0,1)
    b.fill(2357,71,222,2358,74,224,'air')
    _road(b,[(2354,223),(2353,212),(2352,200)],1)


def _high(b):
    # 耕云堂筑在山上。用墙头视线反推模型最低眼高，吊脚下部以土埂、叠山而非整面石台收边。
    x,z=Q
    for i,(u,v,w,d,h) in enumerate(((2403,179,25,17,10),(2420,181,26,25,17),
         (2439,180,26,27,16),(2454,190,22,18,9),(2468,201,25,22,7),
         (2426,198,25,17,11),(2408,201,13,12,5),(2443,209,20,12,8),
         (2408,172,17,10,8),(2490,193,22,14,6),(2533,198,17,19,8),
         (2461,225,10,11,6),(2459,224,6,7,9),(2388,232,8,5,4))):
        _rock(b,u,v,w,d,h,1166+i,green=i not in (6,7,9,11,12,13))
    for i in range(-14,15):
        for j in range(-10,16):
            q=(i/16)**2+((j-3)/16)**2
            if q<1.58:
                b.fill(x+i,69,z+j,x+i,86,z+j,'stone')
                b.fill(x+i,88,z+j,x+i,92,z+j,'air')
                b.set(x+i,87,z+j,'grass_block' if q>1.19 else ASH)
    b.fill(x-12,87,z-9,x+12,87,z+10,FRONT)
    _footing(b,x,z,12,8,88,86)
    cols=(-10,-4,4,10)
    _frame(b,x,z,95,23,15,cols,'study',3)
    _lining(b,x,z,88,10,4,cols,(-4,0,4),7,{'n':range(-2,3),'s':range(-2,3)},'stripped_warped_stem')
    for s in (-1,1):
        for j in (-11,*cols,11):
            _post(b,x+j,z+7*s,88,94,'stripped_warped_stem')
            b.set(x+j,93,z+8*s,'dark_prismarine')
        b.fill(x-11,94,z+7*s,x+11,94,z+7*s,BEAM+'[axis=x]')
        b.fill(x+11,94,z-7,x+11,94,z+7,BEAM+'[axis=z]')
        b.fill(x-11,88,z-8,x+11,88,z-8,'spruce_fence')
        for j in (-4,4):_light(b,x+j,92,z+6*s)
    for i in (-13,13):
        b.fill(x+i,88,z-9,x+i,88,z+5,'spruce_fence')
    # 典籍仅记堂内有床。北面开敞，近西壁设木榻与帐楣。
    b.fill(x-9,88,z-3,x-6,88,z+3,'dark_oak_planks')
    b.fill(x-8,89,z-2,x-6,89,z+2,'cyan_carpet')
    for j in (-3,3):
        b.fill(x-9,89,z+j,x-6,89,z+j,'spruce_slab')
        b.fill(x-6,89,z+j,x-6,92,z+j,RAIL)
    b.fill(x-6,92,z-3,x-6,92,z+3,'spruce_planks')
    b.fill(x+6,88,z-2,x+6,88,z+2,'spruce_slab[type=top]')
    b.set(x+6,89,z-1,'potted_fern')
    b.set(x+6,89,z+1,'lantern')
    b.fill(x+9,88,z-2,x+9,89,z+2,'bookshelf')
    b.fill(x+9,90,z-2,x+9,90,z+2,'spruce_slab')
    b.fill(x-2,93,z+8,x+2,93,z+8,'spruce_planks')
    for u in (-2,2):
        b.fill(x+u,94,z+7,x+u,94,z+8,BEAM+'[axis=z]')
    b.plaque(x,93,z+9,'耕雲堂')
    # 连接两端登廊的看台，北檐正下供远眺，前檐兼作室外过道。
    for i in range(x-13,x+14):
        # 以山体撑住栏前收出的最后一行。外沿两端仍以不齐的叠石收边。
        for j in range(190,195):
            b.fill(i,69,j,i,85,j,'stone')
            b.set(i,86,j,'andesite' if j==194 and i%3 else RUBBLE)
        b.fill(i,87,185,i,87,194,ASH)
        if abs(i-x)<=11:b.fill(i,87,185,i,87,191,FLOOR)
        b.set(i,88,195,'spruce_fence')
    _ascent(b,2381,2413,193,71,88,{5:5,13:6,22:6})
    _ascent(b,2465,2441,193,76,88,{4:6,14:6})
    # 折回东北廊。南端上梯借早样，东侧实留楼下通道。
    _bend(b,[(2381,193),(2381,203)])
    b.fill(2380,70,193,2382,70,203,FLOOR)
    b.fill(2380,71,193,2382,74,203,'air')
    b.fill(2378,71,201,2379,74,203,'air')
    _stone_steps(b,2377,202,69,2,1,0,1)
    _stone_steps(b,2385,199,69,2,-1,0,1)
    b.fill(2382,71,198,2383,74,200,'air')
    for j in range(7):
        Z=204+j
        b.fill(2379,68,Z,2383,70+j,Z,FLOOR)
        b.fill(2379,71+j,Z,2383,75+j,Z,'air')
        b.fill(2380,71+j,Z,2382,71+j,Z,'spruce_stairs[facing=south]')
        for X in (2379,2383):
            b.set(X,71+j,Z,'spruce_planks')
            b.set(X,72+j,Z,RAIL)
    b.fill(2380,77,211,2382,77,214,FLOOR)
    b.fill(2380,78,211,2382,81,214,'air')
    for X in (2379,2383):
        b.set(X,78,211,RAIL)
        b.set(X,78,212,RAIL)
    # 无名三楹小屋，根据 1203 南排保留，不把爽籁居匾强配此屋。
    hall(b,2411,69,225,21,11,3,roof='juan_xie',style='garden',base=2,h=7)
    _road(b,[(2397,226),(2398,237),(2411,237),(2411,233)],2)
    _stone_steps(b,2385,223,70,1,-1,0,1)
    _stone_steps(b,2386,223,69,1,-1,0,1)
    _road(b,[(2387,223),(2397,223),(2398,235)],1)
    # 小屋西侧顺坡到楼上廊起点。
    _road(b,[(2395,223),(2395,206),(2387,199),(2376,199),(2376,202)],1)
    b.fill(2375,69,198,2376,71,203,'air')


def _east(b):
    # 东段两开间，由西爬山廊过短厅，南下通至湛虚翠轩。
    x,z=2473,193
    b.fill(x-9,69,z-6,x+9,74,z+6,'stone')
    b.fill(x-9,76,z-6,x+9,83,z+6,'air')
    _footing(b,x,z,8,6,76,74)
    _frame(b,x,z,82,15,11,(-7,0,7),o=2,kind='juan_xie')
    for i in (-7,0,7):
        for j in (-5,5):_post(b,x+i,z+j,76,81)
        b.fill(x+i,81,z-5,x+i,81,z+5,BEAM+'[axis=z]')
    for j in (-5,5):
        b.fill(x-7,81,z+j,x+7,81,z+j,BEAM+'[axis=x]')
        for i in range(-6,7):
            if i!=0:_paper(b,x+i,z+j,76,80,'x',0)
    b.fill(x-7,81,z,x+7,81,z,BEAM+'[axis=x]')
    for i in (-4,4):_light(b,x+i,80,z)
    _ascent(b,2501,2481,193,71,76,{7:5})
    _bend(b,[(2501,193),(2501,214),(2510,214)])
    # 四面槛窗、前廊与觅水的踏步。梁头和灰筒瓦用卷三图129的远近层次。
    x,z=2518,220
    b.fill(x-14,71,z-10,x+14,78,z+8,'air')
    _footing(b,x,z,13,9,71,65)
    _frame(b,x,z,79,25,17,(-11,-4,4,11),'study',3)
    _lining(b,x,z,71,11,5,(-11,-4,4,11),(-5,-2,2,5),8,{'s':range(-3,4),'n':range(-2,3),
        'w':range(-1,2),'e':range(-1,2)},'stripped_warped_stem')
    for s in (-1,1):
        for j in (-12,-11,-4,4,11,12):
            _post(b,x+j,z+s*8,71,77,'stripped_warped_stem')
            b.set(x+j,77,z+s*9,'dark_prismarine')
        b.fill(x-12,78,z+s*8,x+12,78,z+s*8,'dark_oak_log[axis=x]')
        b.fill(x+s*12,78,z-8,x+s*12,78,z+8,'dark_oak_log[axis=z]')
        for k in (-4,4):_light(b,x+k,76,z+s*7)
        b.fill(x+s*8,71,z-2,x+s*8,71,z+2,'spruce_stairs[facing='+('east' if s==1 else 'west')+']')
        b.fill(x+s*6,71,z-2,x+s*6,71,z+2,'dark_oak_slab[type=top]')
        b.set(x+s*6,72,z,'potted_azure_bluet')
    # 落地折扇两旁的绛色边框。
    for s in (-1,1):
        b.fill(x+3*s,71,z+5,x+3*s,75,z+5,'stripped_mangrove_log')
        b.fill(x+3*s,71,z+6,x+3*s,74,z+6,'mangrove_trapdoor[open=true,facing='+('east' if s==1 else 'west')+']')
    b.fill(x-3,76,z+5,x+3,76,z+5,'stripped_mangrove_log[axis=x]')
    b.fill(x-3,77,z+9,x+3,77,z+9,'dark_oak_planks')
    b.plaque(x,77,z+10,'湛虛翠軒')
    b.fill(2500,70,213,2517,70,215,FLOOR)
    b.fill(2500,71,213,2517,74,215,'air')
    b.fill(2500,71,193,2502,74,215,'air')
    for i in range(5):
        b.fill(x-4,61,z+10+i,x+4,68-i,z+10+i,RUBBLE)
        b.fill(x-4,69-i,z+10+i,x+4,69-i,z+10+i,FRONT)
        b.fill(x-3,69-i,z+10+i,x+3,69-i,z+10+i,'stone_brick_stairs[facing=north'+(',waterlogged=true' if i>3 else '')+']')
    _stone_steps(b,2533,220,69,2,-1,0,1)
    _road(b,[(2534,220),(2541,220),(2543,212),(2552,212)],2)
    wall(b,2548,69,165,2548,207,5)
    wall(b,2548,69,217,2548,230,5)
    gate(b,2548,69,212,11,5,'e','gray','service')


def _creek(b):
    """样 1203 及 032-1。阁南一段水口窄，南岸弧向东桥，东出接北汊。"""
    north=[(2330,253),(2335,248),(2342,245),(2353,245),(2357,241),(2364,238),
           (2370,238),(2380,236),(2389,237),(2399,241),(2412,241),(2422,240),
           (2433,242),(2443,238),(2456,237),(2468,239),(2480,236),(2495,236),
           (2506,234),(2511,230),(2525,230),(2536,231),(2547,234),(2554,237),
           (2563,237),(2576,233),(2590,236),(2611,232),(2628,236),(2650,235),
           (2664,240),(2686,241),(2699,245),(2722,240),(2738,242),(2749,248),
           (2757,262),(2776,275)]
    south=[(2330,257),(2335,263),(2344,270),(2359,275),(2388,277),(2426,271),
           (2437,273),(2465,267),(2485,268),(2499,269),(2514,264),(2536,265),
           (2552,261),(2565,261),(2576,275),(2598,282),(2624,284),(2656,290),
           (2678,287),(2717,288),(2740,292),(2776,289)]
    def edge(pts):
        return {x:round(z+(x-a)*(Z-z)/(u-a))
                for (a,z),(u,Z) in zip(pts,pts[1:])for x in range(a,u+1)}
    top,low=edge(north),edge(south)
    rng=Random(784)
    for x,t in top.items():
        if x>=2572:t+=rng.choice((-1,0,0,1))
        if x<=2571:b.land(x,low[x]+1,x,low[x]+max(6,round((2573-x)*.21)))
        b.water(x,t,x,low[x])
        # 陡岸与岸上绕行处保留石矶，石阶处不再叠石。
        if 2338<=x<=2548:
            if (2365<=x<=2375)or (2514<=x<=2522):continue
            for k in range(1,rng.randint(3,5)):
                h=68+(rng.randrange(3) if k>1 and (x<2343 or 2386<=x<2398 or 2454<x<2500)else 0)
                if b.get(x,68,t-k) is not None:continue
                # 水下保留原有石矶线，改用灰蓝底岩；不把岸上陶色方块沉进水道，随机序列仍只取一次。
                stone=rng.choice(ROCKS)
                foot=('andesite' if (x+2*k)%3 else 'tuff') if stone=='gray_terracotta' else stone
                b.fill(x,63,t-k,x,65,t-k,foot)
                b.fill(x,66,t-k,x,h-1,t-k,stone)
                b.set(x,h,t-k,rng.choice(ROCKS))
                if k==1 and rng.random()<.27:b.set(x,66,t,'tuff')
    # 桥前两侧收水。小径经南岸沿田边回向课农轩。
    for j in range(2528,2576):
        h=round(18*(1-((j-2548)/30)**2))
        b.land(j,low[j]+1,j,low[j]+h+1)
    _road(b,[(2553,212),(2558,213),(2558,235)],2)
    _road(b,[(2558,263),(2558,268),(2542,274),(2522,276),(2500,280),(2463,280),
             (2438,286),(2396,285),(2364,288),(2328,281),(2288,290),(2258,300)],2,'andesite')
    # 漾月、漪澜。桥型未存纵剖面，做一孔浅券；东西文字依卷152第117页排列。
    x,z=2558,249
    for v in range(-13,14):
        k=abs(v)
        y=68+min(4,14-k)
        bottom=70 if k<=3 else (69 if k<=5 else (68 if k==6 else (66 if k==7 else 61)))
        b.fill(x-4,bottom,z+v,x+4,y-1,z+v,RUBBLE)
        if k>9:
            mat='stone_brick_stairs[facing='+('north' if v>0 else 'south')+']'
        else:mat=FRONT
        b.fill(x-3,y,z+v,x+3,y,z+v,mat)
        for s in (-4,4):
            b.set(x+s,y,z+v,ASH)
            b.set(x+s,y+1,z+v,'andesite_wall')
            if k in (0,5,9,13):
                b.set(x+s,y+1,z+v,FRONT)
                b.set(x+s,y+2,z+v,'polished_andesite_slab')
    for d,side,name in ((1,'east','漾月'),(-1,'west','漪瀾')):
        b.fill(x+4*d,71,z-1,x+4*d,71,z+1,'chiseled_stone_bricks')
        b.plaque(x+5*d,71,z,name,side,'spruce')
    # 门前通路与整地线相交处用整石压边。
    b.fill(2551,69,211,2551,69,213,ASH)
    b.land(2553,233,2563,236)
    b.land(2553,262,2563,265)
    b.water(2552,242,2564,256)


def _north_walk(b):
    _road(b,[(2305,168),(2304,161),(2330,155),(2351,152),(2401,149),(2432,149),
             (2460,151),(2498,155),(2534,156),(2561,158),(2578,165)],1,'andesite')
    _road(b,[(2557,213),(2573,207),(2573,179),(2578,165)],2)
    _road(b,[(2573,207),(2590,211),(2618,209),(2656,216),(2682,216)],2,'andesite')
    b.mark('若帆之阁',2370,69,288)
    b.mark('耕云堂',2427,88,194)

def _garden(b):
    _ruofan(b)
    _west(b)
    _high(b)
    _east(b)
    _creek(b)
    _north_walk(b)
    _upper_gate(b)
    _hill_edges(b)
    _high_link(b)
    _east_turn(b)
    _gengyun_eaves(b)
    _rf50_return(b)
    _rf50_galleries(b)
    _rf50_span(b)


def _chain(b,pts,color='white'):
    for p,q in zip(pts,pts[1:]):
        wall(b,p[0],69,p[1],q[0],q[1],5,color)


def _small_gate(b,x,z,east=False):
    q=_Frame(b,x,z,'e' if east else 's')
    for u in (-2,2):
        q.f(u,69,0,u,73,0,POST)
        q.s(u,69,0,ASH)
    q.f(-3,73,0,3,73,0,q.beam(BEAM))
    q.f(-3,74,-1,3,74,1,TILE)
    q.f(-3,75,0,3,75,0,'polished_deepslate_slab')
    for k in (-1,1):q.f(-4,74,2*k,4,74,2*k,HALF+'[type=top]')


def _temple(b):
    """正殿三间，西小一间，另建总图上东西相接两组院落。右侧诸屋不据屋面猜名。"""
    x,z=N
    b.land(2756,143,2918,205)
    _road(b,[(2682,216),(2726,222),(2778,215),(2796,212),(2846,211),(2902,217),(2940,227)],2,'andesite')
    _road(b,[(2778,217),(2778,171)],3)
    _road(b,[(2764,170),(2764,179),(2790,179)],1)
    _road(b,[(2778,188),(2792,188),(2818,189),(2846,189),(2867,188)],1)
    for c,d in ((2757,2797),(2797,2840),(2840,2876)):
        b.fill(c,68,142,d,68,189,'coarse_dirt')
    b.fill(2757,68,151,2797,68,197,'stone_bricks')
    b.fill(2760,68,154,2795,68,194,'andesite')
    b.fill(2775,68,166,2781,68,201,FRONT)
    b.fill(2763,68,179,2790,68,181,ASH)
    for p in ([(2757,144),(2797,144),(2876,144),(2876,189)],
              [(2880,178),(2880,199),(2914,199),(2914,178),(2880,178)],
              [(2757,144),(2757,199),(2776,199)],[(2780,199),(2797,199),(2797,189),(2844,189)],
              [(2848,189),(2876,189)],[(2797,144),(2797,178)],[(2797,182),(2797,189)],
              [(2840,157),(2840,173)],[(2840,177),(2840,189)]):
        _chain(b,p,'red' if p[0][0]==2757 and p[1][0]==2757 else 'white')
    _small_gate(b,2778,199)
    _small_gate(b,2797,180,True)
    _small_gate(b,2840,175,True)
    _small_gate(b,2846,189)
    # 夹杆石原址有照片，数目、杆身及高度非测量值。院内另设低供台。
    for s in (-1,1):
        i=x+s*8
        b.fill(i-2,69,187,i+2,69,191,ASH)
        for d in (-1,1):
            b.fill(i+d,70,188,i+d,72,190,'smooth_stone')
            b.set(i+d,73,189,'smooth_stone_slab')
            b.set(i+d,71,190,'chiseled_stone_bricks')
        b.fill(i,70,189,i,86,189,OAK)
        b.set(i,87,189,'dark_oak_fence')
        b.set(i,88,189,'cut_sandstone_slab')
    hall(b,x,69,z,19,13,3,roof='xie',style='temple',base=2,h=9,interior=False)
    b.fill(x-3,78,z+7,x+3,78,z+7,'dark_oak_planks')
    b.plaque(x,78,z+8,'威靈護佑')
    # 不假造御笔或人物像。后屏、神座、供案及两侧灯具为陈设示意。
    b.fill(x-4,71,z-5,x+4,76,z-5,'red_terracotta')
    b.fill(x-4,77,z-5,x+4,77,z-5,'dark_prismarine')
    for i in (-4,-2,2,4):
        b.fill(x+i,71,z-4,x+i,76,z-4,'stripped_mangrove_log')
        b.set(x+i,76,z-3,'chiseled_sandstone')
    b.fill(x-3,71,z-4,x+3,71,z-2,'dark_oak_planks')
    b.fill(x-1,72,z-4,x+1,73,z-3,'dark_prismarine')
    b.fill(x-1,74,z-4,x+1,74,z-4,'green_terracotta')
    b.set(x,75,z-4,'chiseled_sandstone')
    b.fill(x-3,71,z,x+3,71,z,'dark_oak_slab[type=top]')
    b.set(x,72,z,'flower_pot')
    for i in (-3,3):
        b.set(x+i,71,z,'dark_oak_planks')
        b.set(x+i,72,z,'lantern')
    # “北门关帝庙西边小一间”。用独立小屋紧接殿西，不扩大为并列大殿。
    hall(b,2762,69,161,7,9,1,roof='gable',style='service',base=1,h=6,overhang=1,interior=False)
    b.fill(2760,70,158,2764,70,159,'spruce_planks')
    b.fill(2760,71,158,2764,73,158,'red_terracotta')
    b.set(2762,71,159,'potted_dandelion')
    for i in (2761,2763):b.set(i,71,159,'potted_poppy')
    # 东侧院北排、南侧三格短房及东跨小院的错位房座，间数据缩印格线概括。
    for i,j,w,d,bays,f in ((2789,173,13,7,3,'w'),(2761,174,9,5,1,'e'),
        (2814,149,29,9,5,'s'),(2815,175,17,9,3,'s'),(2857,156,25,11,5,'s'),
        (2870,174,13,7,3,'w'),(2909,193,9,7,1,'w')):
        hall(b,i,69,j,w,d,bays,roof='gable',style='service',facing=f,base=1,h=6,overhang=1,interior=w>=13)
    _road(b,[(2796,180),(2801,180),(2801,183),(2836,183),(2836,175),(2857,175),(2857,164)],1)
    _road(b,[(2846,211),(2846,175)],1)
    _road(b,[(2836,175),(2836,160),(2814,160),(2814,156)],1)
    # 夹杆石与门旁留足可步行的净宽。
    _road(b,[(2767,179),(2767,168),(2762,168)],1,FRONT)
    b.fill(2777,69,196,2779,71,202,'air')
    b.fill(2880,68,190,2906,68,192,'coarse_dirt')
    _small_gate(b,2894,199)
    b.fill(2893,69,199,2895,72,199,'air')
    _road(b,[(2894,192),(2894,216)],1)
    for i,(u,v,w,d,h) in enumerate(((2690,178,22,17,6),(2724,188,21,13,6),(2740,171,11,19,6),
       (2935,171,21,18,9),(2948,202,18,30,11),(2958,234,18,16,8),(2933,264,29,17,5))):
        _rock(b,u,v,w,d,h,2783+i)
    b.mark('武圣祠',2778,69,194)


def _sidehouses146(b):
    """样1203与三园地盘河道图。祠西山窝的两格和东南别院，均不定屋名。"""
    def row(x,y,z,face,cols,door):
        # y 为室内脚面。封后檐，东南院三间的背墙也是院北墙，后面不出阶。
        f=_Frame(b,x,z,face)
        a,c=cols[0],cols[-1]
        f.f(a,y-1,-3,c,y-1,4,ASH)
        f.f(a+1,y-1,-2,c-1,y-1,2,FLOOR)
        for u in (a,c):
            f.f(u,y,-3,u,y,3,RUBBLE)
            f.f(u,y+1,-2,u,y+4,2,'white_terracotta')
            f.f(u,y+1,0,u,y+4,0,OAK)
        f.f(a,y,-3,c,y,-3,RUBBLE)
        f.f(a,y+1,-3,c,y+4,-3,'white_terracotta')
        for v in (-3,3):
            f.f(a,y+5,v,c,y+5,v,f.beam(BEAM))
            for u in cols:
                f.s(u,y,v,FRONT)
                f.f(u,y+1,v,u,y+4,v,OAK)
                f.s(u,y+4,v+(1 if v>0 else -1),f.stairs('dark_oak',2 if v>0 else 0,True))
        for u in cols:
            f.f(u,y+5,-3,u,y+5,3,f.beam(BEAM,1))
        for i,(lo,hi) in enumerate(zip(cols,cols[1:])):
            mid=(lo+hi)//2
            f.f(lo+1,y+4,3,hi-1,y+4,3,f.beam(POST))
            f.f(lo+1,y+3,3,hi-1,y+3,3,'dark_oak_fence')
            if i==door:
                for d in (-1,1):
                    f.f(mid+2*d,y,3,mid+2*d,y+3,3,POST)
                    f.f(mid+2*d,y,1,mid+2*d,y+2,2,'dark_oak_trapdoor[half=bottom,open=true,facing='+f.dirs[1 if d<0 else 3]+']')
                f.f(mid-1,y-1,3,mid+1,y-1,3,f.beam(BEAM))
                f.f(mid,y+5,-3,mid,y+5,3,f.beam(BEAM,1))
                f.s(mid,y+4,0,'lantern[hanging=true]')
            else:
                f.f(lo+1,y,3,hi-1,y,3,RUBBLE)
                f.f(lo+1,y+1,3,hi-1,y+1,3,f.beam(OAK))
                f.f(lo+1,y+2,3,hi-1,y+2,3,'white_stained_glass_pane')
                f.f(mid,y+2,3,mid,y+3,3,POST)
                f.f(lo+1,y+1,4,hi-1,y+1,4,'dark_oak_slab[type=top]')
        _roof(f,y+6,c-a+1,7,1,'gable','gray','service',list(cols))

    # 两院各自围合，相向山墙之间 X2877..2879 通行。南门仍在 X2894。
    row(2888,70,181,'s',(-8,-3,3,8),1)
    b.fill(2887,69,186,2889,69,186,'stone_brick_stairs[facing=north]')
    b.fill(2887,68,186,2889,68,190,ASH)
    # 院外西山只垫石头缺处，不削旧石。两间南北排，门向与踏道按山坡推配。
    def seat(x,z,h):
        for y in range(h,68,-1):
            if b.get(x,y,z) not in (None,'air','cave_air'):break
            b.set(x,y,z,RUBBLE if y==h else ('andesite','tuff','cobblestone')[(x+y+z)%3])
    for x in range(2732,2740):
        for z in range(177,188):seat(x,z,74)
    row(2735,76,182,'e',(-5,0,5),1)
    for x,h in enumerate((75,75,75,75,74,74,73,72,71,70,69),2740):
        for z in (179,180):
            seat(x,z,h-1)
            b.set(x,h,z,'stone_brick_stairs[facing=west]' if x in (2743,2745,2746,2747,2748,2749,2750) else ASH)


def build(b):
    _garden(b)
    _temple(b)
    _plantings(b)
    _sidehouses146(b)


def _plant(b,x,z,ht,style,seed):
    """叠石上自种的老松用不对称虬枝，窗前不作实心树冠。"""
    y=68
    while b.get(x,y+1,z) in ROCKS+('grass_block','dirt'):y+=1
    rng=Random(seed)
    pine=style=='pine'
    willow=style=='willow'
    log=('spruce' if pine else 'dark_oak')+'_wood'
    leaf=('spruce' if pine else ('oak' if willow else style))+'_leaves[persistent=true]'
    def twig(p,q):
        b.branch(*p,*q,log)
    # 从上层土石起根，独立植栽给出地面参照，避免整地后根部悬空。
    if not b.get(x,68,z):b.set(x,68,z,'dirt')
    u,v=x+rng.choice((-1,1)),z+rng.choice((-1,0,1))
    foot=(x,y+1,z)
    fork=(u,y+ht//2,v)
    twig(foot,(x,y+ht//3,z))
    twig((x,y+ht//3,z),fork)
    twig(fork,(u,y+ht,v))
    def cluster(X,Y,Z,r,depth):
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                q=(i/r)**2+(j/(r*.86))**2
                if q>1.16:continue
                for k in range(-depth,depth+1):
                    if q+(k/(depth+.2))**2<=rng.uniform(.74,1.19):
                        p=X+i,Y+k,Z+j
                        if b.get(*p) is None:b.set(*p,leaf)
                if willow and q>.48 and rng.random()<.42:
                    for k in range(1,rng.randint(3,9)):
                        if Y-k>y+2 and not b.get(X+i,Y-k,Z+j):b.set(X+i,Y-k,Z+j,leaf)
    for j in range(7):
        angle=j*2.40+seed
        h=y+ht//2+round(j*ht/14)
        r=round((ht/3 if pine else ht/4)*(1-j*.085))
        a,c=u+round(cos(angle)*r),v+round(sin(angle)*r)
        s=u+round(cos(angle)*r*.68),h,c-round(sin(angle)*r*.40)
        twig((u,h,v),s)
        twig(s,(a,h+1,c))
        cluster(a,h+2,c,max(2,round(ht*.21)),1 if pine else 2)
    cluster(u,y+ht+1,v,3,1 if pine else 2)


def _plantings(b):
    # 卷5 p101 的北远山村柳、桃李、榆竹、红杏。用樱代浅红花木。位置、种数与节令推拟。
    # 收进屋脚的山腹，避免山顶看台背后露出大片垂直石面。
    for j,(x,z,w,d,h) in enumerate(((2417,199,11,10,15),(2434,199,13,13,17),
        (2424,198,8,12,13),(2403,199,10,9,10),(2447,199,11,10,11),
        (2442,208,9,9,8),(2431,215,8,8,6),(2469,212,11,12,8))):
        # 新石与原石咬合，廊子和门洞范围保持空隙。
        if j<5:
            for X in range(x-w,x+w+1):
                for Z in range(196,z+d+1):
                    q=((X-x)/w)**2+((Z-z)/d)**2
                    if q>1:continue
                    H=69+round(h*sqrt(1-q)+sin(X*1.3+Z*.41)*.9)
                    for y in range(69,min(H,86)+1):
                        if not b.get(X,y,Z):b.set(X,y,Z,ROCKS[(X//2+Z//3+y//2)%5])
        else:_rock(b,x,z,w,d,h,837+j)
    for j,(x,z,h,s) in enumerate(((2352,194,13,'pine'),(2315,196,15,'pine'),(2331,227,8,'azalea'),
            (2387,233,9,'flowering_azalea'),(2417,204,11,'pine'),(2437,205,12,'pine'),
            (2440,226,12,'willow'),(2460,222,10,'cherry'),(2473,214,11,'pine'),
            (2483,229,12,'willow'),(2537,196,13,'pine'),(2534,228,10,'willow'),
            (2614,213,13,'willow'),(2665,198,11,'pine'),(2702,208,11,'azalea'),
            (2745,189,12,'pine'),(2803,162,9,'azalea'),(2831,171,10,'flowering_azalea'),
            (2865,184,9,'pine'),(2883,195,8,'azalea'),(2327,294,13,'willow'),
            (2403,280,11,'willow'),(2446,283,9,'cherry'))):
        _plant(b,x,z,h,s,8312+j)


def _upper_gate(b):
    """样032-1与1203两图皆近北垣。接墙至原北垣内侧，不切开大墙。"""
    wall(b,2306,69,124,2306,129,5)
    wall(b,2306,69,135,2306,220,5)
    # 板门小于西南门楼，仅压墙瓦。两扇沿内侧开启，中留三格。
    for z in (129,135):
        b.fill(2306,69,z,2306,73,z,POST)
        b.set(2306,69,z,FRONT)
    b.fill(2306,73,129,2306,73,135,BEAM+'[axis=z]')
    b.fill(2306,74,129,2306,74,135,TILE)
    for z,s in ((130,1),(134,-1)):
        b.fill(2306,69,z,2308,72,z,'dark_oak_planks')
        for y in (69,72):
            b.fill(2306,y,z,2308,y,z,'stripped_dark_oak_log[axis=x]')
        b.set(2307,70,z+s,'spruce_trapdoor[open=true,facing='+('south' if s>0 else 'north')+']')
        b.set(2305,73,z,HALF)
        b.set(2305,69,z,'stone_brick_slab')
    b.fill(2307,73,130,2307,73,134,BEAM+'[axis=z]')
    b.set(2307,72,132,'lantern[hanging=true]')
    b.fill(2306,68,125,2306,68,181,RUBBLE)
    # 原道路曾横过残缺的墙。分接门内外两侧，以原高程从小板门穿行。
    for x in (2303,2308):
        for z in range(132,185):
            for u in (x,x+1):
                mat='coarse_dirt' if (z*17+u*31+z*u)%13<2 else ASH if z%6==0 else 'andesite'
                b.set(u,68,z,mat)
    # 原横路止于侧径，就地收口，不另凿墙门。
    b.fill(2300,68,157,2302,68,159,'andesite')
    b.fill(2310,68,153,2312,68,154,'andesite')
    b.fill(2302,68,131,2310,68,133,ASH)
    b.fill(2306,68,130,2306,68,134,FRONT)
    # 南门楼原踏步下接地坪，门枕靠两边，不截原中路。
    for side in (-1,1):
        z=225+side*3
        for x in (2303,2309):
            b.set(x,70,z,'stone_brick_slab')
    b.fill(2298,68,224,2302,68,226,ASH)
    b.fill(2310,68,224,2312,68,226,ASH)

def _hill_edges(b):
    """032-1 的石线从西面回抱亭南。保留原方亭及门前磴道的中心。"""
    # 旧台是 15×21 的整块矩形。依原坡上几道不等宽退台，避开三格通道和亭周台明。
    for x in range(2319,2334):
        for z in range(202,223):
            if 2323<=x<=2333 and 204<=z<=206:continue
            if 2323<=x<=2325 and 206<=z<=214:continue
            if 2319<=x<=2323 and 214<=z<=216:continue
            if 2319<=x<=2329 and 210<=z<=220:continue
            if 2332<=x and z<=208:continue
            if 2322<=x<=2326 and 221<=z:continue
            apron=(2322<=x<=2326 and 203<=z<=210)or (x>=2326 and 204<=z<=207)
            if apron:continue
            a=max(2320-x,x-2328,211-z,z-219,0)
            c=max(2323-x,abs(z-205),0)
            d=min(a,c)
            if not d:continue
            # 近路偶出矮石，外圈渐退至旧山腰。枚数与起伏不作测绘结论。
            jitter=(x*17+z*19+x*z)%5
            y=min(78,78-(d+jitter//3)//2)
            if d>=3 and (x>=2332 or z==202 or x==2319):y-=1
            if y<77:b.fill(x,y+1,z,x,77,z,'air')
            b.fill(x,y-1,z,x,y,z,ROCKS[(x*z+z*19)%5])
            if jitter==2 and y<=77:b.set(x,y,z,'andesite_slab')
    # 南磴下原已有低路。亭东南柱下的薄壳从西、北两面咬住山体，不另开洞或加拱券。
    for z in range(219,223):
        b.set(2327,71,z,'andesite_slab[type=top]')
        b.set(2327,72,z,ROCKS[(z+2)%5])
        b.set(2328,72,z,ROCKS[z%5])
        if z in (219,222):b.set(2329,72,z,'andesite_slab[type=top]')
    for x in range(2329,2334):
        b.set(x,72,219,ROCKS[x%5])
        if x in (2330,2331,2333):b.set(x,72,220,'andesite_slab[type=top]')
    # 出亭石道落到抱厦，低石压边。靠边台地不在石道当中立柱。
    b.fill(2323,77,204,2325,77,210,ASH)
    for x in (2322,2326):
        for z in (207,209):
            b.set(x,77,z,'andesite')
            b.set(x,78,z,'stone_brick_slab')
    for x in (2320,2328):
        for z in (211,219):
            ix=1 if x<2324 else -1
            iz=1 if z<215 else -1
            b.set(x+ix,81,z,'dark_oak_stairs[half=top,facing='+('west' if ix==1 else 'east')+']')
            b.set(x,81,z+iz,'dark_oak_stairs[half=top,facing='+('north' if iz==1 else 'south')+']')
    # 亭后转角与安止楼西北抱厦相接。踏道平走，抱厦西口仍敞。
    b.fill(2326,77,204,2331,77,206,ASH)
    for z in (203,207):
        b.fill(2327,77,z,2331,77,z,'andesite')
        b.fill(2328,78,z,2331,78,z,'stone_brick_slab')


def _high_link(b):
    """032-1 定位。早样 032-2-1 北立面只补装修，檐外棚排不作永久构件。"""
    # 上层一间四扇槛窗。南北框各借一端板沿，避开安止楼东柱与若帆之阁西柱，梁下仍为整跨。
    for z in (212,216):
        side=-1 if z==212 else 1
        start=2351 if side<0 else 2350
        b.fill(start,78,z,start+6,78,z,OAK+'[axis=x]')
        b.fill(start,81,z,start+6,81,z,'spruce_log[axis=x]')
        for i in range(7):
            x=start+i
            b.fill(x,79,z,x,80,z,'white_stained_glass_pane' if i%2==0 else POST)
        for x in (2351,2356):
            b.set(x,81,z+side,'spruce_stairs[half=top,facing='+('south' if side<0 else 'north')+']')
        b.fill(2351,82,z+side,2356,82,z+side,BEAM+'[axis=x]')
        # 贴在两侧梁外的檐板，有意避开跨心水平净空。
        b.fill(2352,77,z+side,2355,77,z+side,'stripped_spruce_log[axis=x]')
        for x in (2352,2355):
            b.set(x,76,z+side,'dark_oak_stairs[half=top,facing='+('south' if side<0 else 'north')+']')
    for x,z in ((2349,216),(2350,212),(2358,212)):
        b.fill(x,78,z,x,81,z,POST)
    b.set(2349,82,216,BEAM+'[axis=z]')
    b.set(2358,82,212,BEAM+'[axis=z]')
    for x in (2351,2356):
        b.fill(x,82,212,x,82,216,BEAM+'[axis=z]')
    b.fill(2351,82,214,2356,82,214,BEAM+'[axis=x]')
    b.set(2354,81,214,'lantern[hanging=true]')
    # 安止楼北面两间各三扇。东、西外尽间收框，金柱上的内隔与上楼转入处不动。
    for s in (-1,1):
        for i in range(1,7):
            x=2343+s*i
            b.fill(x,79,203,x,81,203,'white_stained_glass_pane' if i in (1,3,5)else POST)
            b.set(x,78,203,'stripped_spruce_log[axis=x]')
            b.set(x,82,203,'stripped_dark_oak_log[axis=x]')
        for i in (1,6):
            x=2343+s*i
            b.set(x,75,203,'spruce_stairs[half=top,facing='+('west' if (i==1)==(s==1) else 'east')+']')
    # 楼下北廊挂落与栏杆。保留西侧石洞前原状，不掏山脚。
    for x in range(2337,2350):
        if x!=2343:
            if b.get(x,71,203) in (None,'air'):
                b.set(x,71,203,'spruce_fence' if x>2343 else 'spruce_slab')
            if x in (2339,2340,2346,2347):
                b.set(x,75,203,'spruce_slab[type=top]')
    # 山腰抱厦枋下收角。西头邻山，低栏留在两边。
    for z in (203,207):
        b.fill(2333,81,z,2335,81,z,'spruce_slab[type=top]')
        for x,face in ((2333,'west'),(2335,'east')):
            b.set(x,81,z,'spruce_stairs[half=top,facing='+face+']')
    b.fill(2334,82,203,2334,82,207,BEAM+'[axis=z]')
    b.set(2334,81,205,'lantern[hanging=true]')


def _east_turn(b):
    """若帆之阁东北廊。按晚图的四格分段落架，梯段依早图，阶廊合瓦推拟。"""
    # 两路旧模型叠接，平廊东檐柱恰落在山廊正中。退往内转角，三格进深齐通。
    b.fill(2383,71,193,2383,74,193,'air')
    b.fill(2383,70,192,2383,70,194,FLOOR)
    b.fill(2383,75,191,2383,75,195,BEAM+'[axis=z]')
    for z in (191,195):
        b.set(2383,71,z,FRONT)
        b.fill(2383,72,z,2383,74,z,POST)
        b.set(2383,74,192 if z==191 else 194,'spruce_stairs[half=top,facing='+('north' if z==191 else 'south')+']')
    # 按低段、转阶口、梯中及阁角立架。两侧的踏跺在 Z199、202 处穿入。
    for x in (2379,2383):
        for z in (197,198,203):
            b.fill(x,71,z,x,74,z,'air')
        for z in range(194,204):
            if (x==2379 and z>=201) or (x==2383 and (z<=195 or 198<=z<=200)):continue
            b.set(x,71,z,RAIL)
        for z,foot in ((197,71),(204,72),(208,76)):
            b.fill(x,foot,z,x,foot+4,z,OAK)
            b.set(x,foot,z,FRONT if z==197 else POST)
            b.fill(2379,foot+4,z,2383,foot+4,z,BEAM+'[axis=x]')
    # 阁前保留外梯，侧铺板为梯帮，上面起手枋和开敞的斜檐。
    for z in range(204,212):
        h=min(78,72+z-204)
        for i in (-2,2):
            x=2381+i
            b.set(x,h+4,z,BEAM+'[axis=z]')
            if z in (204,208,211):
                b.set(x+i//2,h+4,z,'stripped_spruce_log[axis=x]')
                b.set(x+i//2,h+3,z,'spruce_stairs[half=top,facing='+('east' if i<0 else 'west')+']')
        for i in range(-3,4):
            x=2381+i
            c=abs(i)
            y=h+5+(3-c)//2
            if z<=210:
                b.set(x,y-1,z,BEAM+'[axis=z]' if c==2 else TILE)
            b.set(x,y,z,'polished_deepslate' if not c else TILE if c==1 else HALF if c==3 else TILE)
    # 旧梯顶只搭中间三块板。两翼柱脚下补通枋，短挑头落在上一级梯帮。
    b.fill(2379,77,211,2383,77,211,BEAM+'[axis=x]')
    for x in (2379,2383):
        b.set(x,76,211,'stripped_spruce_log[axis=z]')
        b.set(x,75,211,'spruce_stairs[half=top,facing=north]')
        b.fill(x,78,211,x,82,211,OAK)
    b.fill(2379,82,211,2383,82,211,BEAM+'[axis=x]')
    b.fill(2379,75,197,2383,75,197,BEAM+'[axis=x]')
    b.set(2381,74,197,'lantern[hanging=true]')
    b.set(2381,79,208,'lantern[hanging=true]')
    # 梯段的斜枋与平廊转向处不占行路。檐下收一头，不改临溪台座。
    for x in (2379,2383):
        for z in (196,198):
            b.set(x,74,z,'dark_oak_stairs[half=top,facing='+('south' if z<197 else 'north')+']')


def _gengyun_eaves(b):
    """堂北向外田，保留原来的中门、登台高度与视线。小木作均为推拟。"""
    x,z=Q
    # 南北檐柱之间补挑枋和两侧挂落。南面明间给匾额留底，北面留中路望田。
    for s in (-1,1):
        v=z+7*s
        for dx in (-10,-4,4,10):
            b.fill(x+dx,94,v,x+dx,94,v+s,BEAM+'[axis=z]')
            b.set(x+dx,93,v+s,'warped_stairs[half=top,facing='+('south' if s<0 else 'north')+']')
        for dx in (-9,-5,-3,3,5,9):
            left=dx in (-9,-3,5)
            b.set(x+dx,93,v,'spruce_stairs[half=top,facing='+('west' if left else 'east')+']')
        for dx in (-8,-7,-6,6,7,8):
            b.set(x+dx,93,v,'spruce_slab[type=top]')
    # 北栏两端略向内收，在廊内而非台外加短坐凳。两端由外柱承托。
    for side in (-1,1):
        for dx in range(5,10):
            b.set(x+dx*side,88,171,'spruce_slab')
        for dx in (4,10):
            b.set(x+dx*side,88,170,POST)
            b.set(x+dx*side,89,170,'spruce_slab')
        # 厅南两侧廊头分接山廊，架灯压在边枋上，明间留空。
        b.fill(x+side*7,94,182,x+side*7,94,185,BEAM+'[axis=z]')
        b.set(x+side*7,93,184,'lantern[hanging=true]')
    # 木榻东边是过道，北南两端短架收住帐楣，不在北门正中另做屏风。
    for v in (175,181):
        b.fill(2418,89,v,2418,92,v,OAK)
        b.fill(2418,92,v,2421,92,v,'stripped_spruce_log[axis=x]')
        b.set(2420,91,v,'spruce_stairs[half=top,facing=east]')
    b.fill(2418,92,176,2418,92,180,'stripped_spruce_log[axis=z]')
    b.fill(2419,92,176,2420,92,180,'spruce_slab[type=top]')


def _rf50_return(b):
    """样032-1 安止楼南廊。原西阶在第二段中间，过梁跨过三格阶口。"""
    # 北段错一廊身，南段分两跨，向东尽头入亭。只换原台面，台下与岸脚均不动。
    for x,z,u,v in ((2339,218,2341,226),(2336,224,2338,240),(2339,238,2341,240)):
        for i in range(x,u+1):
            for j in range(z,v+1):
                if b.get(i,70,j)==RUBBLE:
                    b.set(i,70,j,FLOOR)
    for x,z in ((2335,229),(2335,233),(2335,237),(2339,232),(2339,237),(2339,241)):
        b.set(x,71,z,FRONT)
        b.fill(x,72,z,x,73,z,'stripped_mangrove_log')
        b.set(x,74,z,'dark_prismarine')
    # 西阶两侧短挑头，不把东侧分跨的落柱镜像到正阶上。
    for z in (229,233):
        b.fill(2334,75,z,2335,75,z,BEAM+'[axis=x]')
        b.set(2334,74,z,'spruce_stairs[half=top,facing=east]')
    for z in (232,237):
        for x,d in ((2336,'west'),(2338,'east')):
            b.set(x,74,z,'spruce_stairs[half=top,facing='+d+']')
    for x,z,d in ((2339,238,'north'),(2339,240,'south'),(2335,230,'north'),(2335,232,'south')):
        b.set(x,74,z,'dark_oak_stairs[half=top,facing='+d+']')
    # 折角低槛，向院内看水，平台三格整宽。转角灯挂既有梁下。
    for x,z,u,v in ((2339,227,2339,231),(2339,233,2339,236),
                    (2340,237,2342,237),(2340,241,2342,241)):
        b.fill(x,71,z,u,71,v,RAIL)
    b.fill(2335,71,234,2335,71,236,'spruce_stairs[facing=west]')
    for x,z in ((2337,232),(2339,239)):
        b.set(x,74,z,'lantern[hanging=true]')


def _rf50_galleries(b):
    """样032-2-1 北立面和二层地盘只作装修依据，保留晚图接跨、外梯、题额。"""
    # 接跨廊处，北檐西次间三扇，转角一扇。门窗在金柱线上另作。
    for z,start,n,glazing in ((213,2361,3,'white_stained_glass_pane'),
                              (216,2367,4,'glass_pane'),
                              (230,2361,3,'glass_pane'),(230,2375,3,'glass_pane')):
        for k in range(2*n-1):
            x=start+k
            b.fill(x,79,z,x,81,z,POST if k%2 else glazing)
    b.fill(2358,79,213,2358,81,213,POST)
    # 两门各六扇向两边收叠，以窄门板示折扇。保留南五北三与外廊的回转宽度。
    for x,z,r in ((2377,216,2),(2370,230,3)):
        b.fill(x-r,82,z,x+r,82,z,OAK+'[axis=x]')
        for sign,face in ((-1,'west'),(1,'east')):
            u=x+r*sign
            # 北门向里贴柱回折，不侵占两格通往外梯的北廊。
            leaves=((u,z+1,face),(u,z+2,face)) if z==216 else ((u,z-1,face),(u,z+1,face))
            for i,v,direction in leaves:
                b.fill(i,78,v,i,81,v,'spruce_trapdoor[half=bottom,open=true,facing='+direction+']')
                b.set(i,82,v,BEAM+'[axis=z]')
    # 北檐敞间挂落、坐凳栏杆。外缘只借旧板沿一格，内侧不占回廊与梯口。
    for i,j in ((2367,2373),(2375,2378)):
        b.fill(i,78,213,j,78,213,'spruce_stairs[facing=north]')
        b.fill(i,78,212,j,78,212,RAIL)
        b.fill(i+1,82,213,j-1,82,213,'dark_oak_slab[type=top]')
        for x,d in ((i,'west'),(j,'east')):
            b.set(x,82,213,'dark_oak_stairs[half=top,facing='+d+']')

def _rf50_span(b):
    """跨空一间，东西两楼柱网错位。两头枕枋只搭在原有柱线上，不落地撑。"""
    # 西托安止楼 Z211/215 柱，东托若帆之阁 Z213/216 柱。把原来止在两柱线内侧的卧梁接到枕枋上。
    for x,lo,hi in ((2350,211,215),(2357,213,216)):
        b.fill(x,75,lo+1,x,75,hi-1,BEAM+'[axis=z]')
        for z,d in ((lo+1,'north'),(hi-1,'south')):
            b.set(x,74,z,'spruce_stairs[half=top,facing='+d+']')
    # 两端板下收头。北槛窗和朝南一侧原有四扇均保留，正中通道下不添立柱。
    for x in (2351,2356):
        for z,d in ((213,'north'),(215,'south')):
            b.set(x,81,z,'dark_oak_stairs[half=top,facing='+d+']')
