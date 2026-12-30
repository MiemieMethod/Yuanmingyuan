"""北远山村东南水关。可选局部叠加，适配 compose 的 [z,y-48,x] 网格。
在 recalc 后调用 plaque_rows = apply(A)，把返回的匾额记录并入 plaques.json。
不在地形或分区编译阶段调用。参考资料、推定范围及断面见 method.md。
"""
from math import sin,cos,exp
from voxel import B

X,Z=2272,428
# 水面两边缘、东山背面。从现有水中夹出一段窄渠，南侧敞开后转向西南。
LEFT=((413,2266),(417,2267),(424,2268),(431,2268),(435,2266),(439,2263),
      (442,2259),(446,2254))
RIGHT=((403,2339),(405,2326),(408,2315),(410,2302),(413,2296),(417,2285),
       (420,2281),(424,2278),(426,2276),(430,2276),(434,2278),(437,2281),
       (443,2284),(447,2291),(451,2299),(453,2307),(454,2313))
BACK=((403,2339),(404,2339),(405,2338),(407,2338),(408,2337),(410,2337),
      (411,2336),(413,2336),(414,2335),(416,2335),(417,2334),(419,2334),
      (420,2333),(425,2333),(426,2332),(433,2332),(434,2333),(436,2333),(437,2332),(442,2329),(447,2327),
      (451,2323),(453,2318),(454,2315))

def _line(pts,z):
    for (a,u),(b,v) in zip(pts,pts[1:]):
        if a<=z<=b:return round(u+(v-u)*(z-a)/(b-a))
    raise ValueError(z)

def _val(x,y,z):
    n=(x*6517+y*1289+z*7937) & 0xffffffff
    n=(n^(n>>11))*0x9e3779b1
    return ((n>>17)^n)&0xffff

def _bank():
    # 西岸界止于既有园路北缘，东岸从湿地起。各点是实心坡体的顶面。
    top={}
    for z in range(404,454):
        r=_line(RIGHT,z)
        if 411<=z<=419 or 436<=z<=449:r+=round(sin(z*.92))
        for x in range(r+1,_line(BACK,z)+1):
            k=x-r
            edge=min(k*.9,(z-403)*.61,(454-z)*.68,(_line(BACK,z)-x+2)*.62)
            hill=11.2*exp(-((x-2298+.44*(z-430))/13)**2-((z-431)/12)**2)
            spur=7.9*exp(-((x-2316)/10)**2-((z-440)/10)**2)
            inner=3.8*exp(-((x-2315)/12)**2-((z-416)/7)**2)
            rough=.66*sin(.48*x+.41*z)+.48*cos(.87*x-.28*z)+.43*sin(.25*x-.7*z)
            top[x,z]=66+round(max(0,min(edge+rough,2.4+hill+spur+inner+rough)))
    for z in range(414,446):
        l=_line(LEFT,z)
        # 村院这一面留出巷道，南侧原路从 z441 起，勿压。
        a=round(2258-10*min(1,(z-414)/11)) if z<441 else (2256,2256,2255,2255,2254)[z-441]
        for x in range(a,l):
            edge=min((l-x)*.92,(z-413)*.84,(441-z)*1.28,(x-2247)*1.34)
            ridge=10.7*exp(-((x-2255-.16*(z-428))/7.5)**2-((z-431)/7.2)**2)
            rough=.56*sin(.77*x-.34*z)+.31*cos(.56*x+.74*z)
            h=66+round(max(0,min(edge,2.65+ridge+rough)))
            if x<=2258 and z<=440:h=max(h,69 if x<2252 else 68)
            top[x,z]=h
    return top

def _slopes(b,top):
    for (x,z),h in top.items():
        edge=min(top.get((x+i,z+j),65)for i,j in [(0,1),(0,-1),(1,0),(-1,0)])
        steep=h-edge>=2
        # 有些旧水底低至 59，山脚一直落到 58。
        b.fill(x,58,z,x,h-2,z,'stone')
        b.set(x,h-1,z,'dirt')
        t=_val(x,0,z)
        material='grass_block' if t%6 else 'moss_block'
        if steep or h<68 or (t%7==0 and h>70):
            for y in range(max(63,edge-2),h):
                b.set(x,y,z,('tuff','stone','andesite','tuff','mossy_cobblestone')[(_val(x,y,z)//43)%5])
            if t%4 or h<68:material=('moss_block','tuff','andesite','mossy_cobblestone','stone')[t%5]
        b.set(x,h,z,material)
        if material=='grass_block' and h>=69 and t%17==1 and abs(z-Z)>4:
            b.set(x,h+1,z,'fern' if t%3 else 'grass')

def _fieldstone(x,y,z):
    # 绢本外墙暖赭色大块乱石。用相邻色域错缝，不铺规则砖纹。
    u,v=x//2,y//2
    def site(i,j):
        a=_val(i,j,z)
        return (x-2*i-(a%11)*.14)**2+(y-2*j-((a//37)%11)*.13)**2,a
    n=min(site(i,j)for i in range(u-1,u+2)for j in range(v-1,v+2))[1]
    return ('sandstone','smooth_sandstone','cut_sandstone','sandstone','terracotta',
            'smooth_sandstone','dripstone_block','sandstone','cut_sandstone')[n%9]

def _court(b,top):
    # 外墙三格进深，正面朝南。券内壁转灰白，压顶为青灰条石。
    for x in range(2249,2303):
        a=abs(x-X)
        for z in range(Z-1,Z+2):
            # 近山处墙端收下，没入山石。
            crown=80-max(0,2255-x,x-2295)
            if a<=4:
                low=(78,78,78,77,76)[a]
                b.fill(x,low,z,x,79,z,'smooth_stone')
                b.set(x,low,z,'smooth_quartz')
                if a in (2,4):b.set(x,low-1,z,'smooth_quartz_slab[type=top]')
                if a==4:b.set(x,low+1,z,'smooth_quartz')
                if z!=Z and a>=3:b.set(x,79,z,_fieldstone(x,79,z))
            else:
                # 未出露的墙趾埋入坡体，端部尽量保留坡顶。
                h=top.get((x,z),65)
                if x<=2256 or x>=2294:
                    if crown<=h+1:continue
                b.fill(x,60,z,x,68,z,'stone_bricks')
                for y in range(69,crown):
                    s='smooth_stone' if y<=70 else _fieldstone(x,y,z)
                    if a==5:s='smooth_quartz' if y<77 else _fieldstone(x,y,z)
                    if a==6 and y<75:s='polished_diorite'
                    if y>=h or 2257<=x<=2293:b.set(x,y,z,s)
            b.set(x,crown,z,'polished_andesite')
            b.set(x,crown+1,z,'stone_brick_slab[type=bottom]')
    # 内侧条石护脚与南面微凸收口。不在水上搁闸板。
    for d in (-1,1):
        x=X+d*5
        b.fill(x,60,Z-1,x,68,Z+1,'polished_diorite')
        for j in (-2,2):
            b.fill(x,60,Z+j,x,73,Z+j,'smooth_quartz')
            b.set(x,74,Z+j,'smooth_quartz_slab')
        for z in (Z-1,Z,Z+1):
            for y in range(66,74):
                b.set(x,y,z,'smooth_quartz' if z!=Z else 'smooth_stone')
    for x in range(X-2,X+3):b.set(x,79,Z+1,'polished_diorite')
    b.plaque(X,79,Z+2,'北遠山村',facing='south',wood='birch')

def _lining(b):
    # 两幅画都能看清券后西侧的横向条石。依原岸脚转折止于村前，不推至东岸。
    # 沿原有实心坡脚砌两皮半露条石与压顶，保留原水面、券脚宽度，不加横闸。
    for z in range(416,426):
        x=_line(LEFT,z)-1
        for y in (65,66,67):
            k=(z+(y%2)*2)%5
            s='smooth_stone' if y==65 else 'polished_diorite' if y==66 else 'smooth_quartz'
            b.set(x,y,z,'stone_bricks' if k==0 else s)
        b.set(x-1,68,z,'smooth_stone' if z%4 else 'polished_diorite')
    # 登岸点以西原有两道整格高差，仅将这两块削半级以便沿砌石走至券内侧。
    # 台阶是游戏走面处理，画中没有可数的独立登岸梯。
    b.set(2265,67,414,'polished_diorite_stairs[facing=south]')
    b.set(2265,67,415,'smooth_stone')
    b.set(2265,68,416,'polished_diorite_stairs[facing=south]')
    # 水粉画左拱肩下的条石勒脚。右肩为树所掩，不按左肩强补。上端接原有乱石。
    # 西肩只有三块直接露在墙上，其余循三层坡脚下收，压至原岸角即止。
    b.set(2266,69,429,'smooth_stone')
    b.set(2266,70,429,'smooth_quartz')
    b.set(2265,70,429,'polished_diorite')
    for z in range(430,434):
        x=_line(LEFT,z)-1
        for y in range(68 if z==430 else 66,71):
            i=x-max(0,y-67)
            seam=(z+2*(y%2))%5==3
            s=('smooth_stone','polished_diorite','smooth_quartz','smooth_stone','polished_diorite')[y-66]
            b.set(i,y,z,'stone_bricks' if seam else s)


def _trees(b,top):
    # 两株临流斜树及东坡花树。枝干逐面相连，树冠留出水关正面的视锥。
    def tree(x,z,h,d,flower=False):
        y=top[x,z]
        wood='cherry_wood' if flower else 'dark_oak_wood'
        def branch(p,q):
            b.branch(*p,*q,wood)
        a=(x,y+1,z);c=(x+d,y+h//2,z+1);t=(x+d*2,y+h,z)
        branch(a,c);branch(c,t)
        for j,(i,k,o,r) in enumerate(((0,1,0,3),(3,-1,2,3),(-3,-2,1,2),
                                           (1,-4,-3,3),(-2,-5,3,2),(2,-6,3,2))):
            n,m,l=t[0]+i,t[1]+k,t[2]+o
            branch(c if j>=2 else t,(n,m,l))
            for u in range(-r,r+1):
                for v in range(-r,r+1):
                    for w in range(-2,3):
                        noise=_val(n+u,m+w,l+v)
                        if (u*u+v*v)/r**2+(w*.46)**2>1+(noise%8-4)*.056:continue
                        if b.get(n+u,m+w,l+v) is not None:continue
                        s='cherry' if flower else ('oak' if noise%4 else 'birch')
                        b.set(n+u,m+w,l+v,s+'_leaves[persistent=true]')
    tree(2262,436,14,-1)
    tree(2285,441,15,1)
    tree(2301,439,9,1,True)
    tree(2316,420,10,-1)

def _east_bank161(top):
    """样040-1 东岸横屋、南折腿下的短坡。留水关五格航带及村东桥原岸。"""
    # 以原南墙、汊口、南岸三间互校。屋后留窄岸，外缘按两端的湿坡收分。
    lip=((396,2302,2313),(397,2295,2320),(398,2293,2322),
         (399,2293,2324),(400,2292,2325),(401,2292,2328),
         (402,2292,2330),(403,2291,2334),(404,2290,2332),
         (405,2291,2329),(406,2291,2324),(407,2291,2321),
         (408,2290,2317),(409,2289,2310),(410,2289,2304),
         (411,2290,2303),(412,2290,2301),(413,2289,2299),
         (414,2289,2294),(415,2288,2291))
    for z,left,right in lip:
        for x in range(left,right+1):
            d=min(x-left,right-x,z-396)
            top.setdefault((x,z),min(69,66+2*d+(_val(x,0,z)%2)))
    # 梢间、里院与山麓逐级相接。保留东坡树、南岗脊和水关原墙头。
    for z in range(398,417):
        end=2322 if z<=408 else 2305
        for x in range(2293,end+1):
            top[x,z]=69
    for x in range(2306,2323):
        for z in range(409,414):
            top[x,z]=min(top[x,z],69+z-409)
    for z in range(404,409):
        for x in range(2323,2330):
            top[x,z]=69-max(0,(x-2324)//2)
    for z,h in enumerate((70,70,71,71,72,72,73,74,75,76),417):
        for x in range(2293,2305):
            top[x,z]=h
    for z in range(411,418):
        for x in range(2306,2311):
            top[x,z]=min(top[x,z],69+x-2305)
    # 新岸不设直立基墙。拾起内侧个别未覆盖的水格，保持滩脚向东连续。
    for z in range(403,410):
        for x in range(2322,2337):
            if (x,z) not in top and (x-1,z) in top and (x+1,z) in top:
                top[x,z]=66


def _east_range161(b,top):
    """北远山村水关东岸折角房。四格横屋，西首共间再折南两格。"""
    base='andesite'
    pier='polished_andesite'
    post='stripped_spruce_log'
    mud='white_terracotta'
    lintel='dark_oak_log'
    tile='deepslate_tiles'
    cap='deepslate_tile_slab'
    # 河侧踏土，内侧素砖台明。只在落坡处用半石收高差。
    def tread(x,z,h,half=False):
        b.set(x,h,z,'coarse_dirt' if _val(x,0,z)%3 else 'gravel')
        if half:b.set(x,h+1,z,'andesite_slab')
    for x in range(2294,2324):
        tread(x,398,69)
    for z in range(398,417):tread(2294,z,69)
    for z in range(399,407):tread(2323,z,69)
    for x in range(2323,2330):
        for z in (405,406):tread(x,z,top[x,z],x in (2326,2328))
    for x in (2293,2294):tread(x,416,69,True)
    for z in range(417,423):
        for x in (2293,2294,2295,2296,2297,2298,2299):
            h=top[x,z]
            if x<=2294 or x>=2298 or z>=420:tread(x,z,h,z in (418,420))
    for x in range(2298,2305):b.set(x,70,417,base)
    for z in range(409,417):
        for x in (2303,2304):tread(x,z,69)
    for x in range(2304,2322):tread(x,409,69)
    for z in range(406,410):tread(2321,z,69)
    # 混合台基只比院面高一级。折屋相交处共用柱脚，里角不立重山墙。
    for x in range(2296,2321):
        for z in range(400,417 if x<=2302 else 407):
            edge=x==2296 or z==400 or x==2320 or z==416 or (x==2302 and z>=406) or (z==406 and x>=2302)
            b.set(x,69,z,'stone_bricks' if edge else 'packed_mud')
            b.set(x,70,z,pier if edge else 'spruce_planks')
    def frame(x,z,along_x,kind):
        beam=lintel+('[axis=x]' if along_x else '[axis=z]')
        b.set(x,75,z,beam)
        if kind=='post':
            b.set(x,71,z,'smooth_stone')
            b.fill(x,72,z,x,75,z,post)
        elif kind=='wall':
            b.fill(x,71,z,x,74,z,mud)
            b.set(x,71,z,'stone_bricks')
        elif kind=='light':
            b.set(x,71,z,'stone_bricks')
            b.set(x,72,z,'spruce_planks')
            b.set(x,73,z,'dark_oak_fence[east=true,west=true]' if along_x else 'dark_oak_fence[north=true,south=true]')
            b.set(x,74,z,'spruce_trapdoor[half=top]')
        elif kind=='jamb':
            b.fill(x,71,z,x,74,z,'dark_oak_planks')
    cols=(2296,2302,2308,2314,2320)
    for x in range(2296,2321):
        i=(x-2296)%6
        frame(x,400,True,'post' if not i else 'light' if i in (2,3,4) else 'wall')
        if x<2302:continue
        door=abs(x-2317)<=2 or abs(x-2305)<=2
        frame(x,406,True,'post' if not i else ('door' if i in (2,3,4) else 'jamb') if door else 'light' if i in (2,3,4) else 'wall')
    for z in range(401,416):
        q=z in (406,411)
        frame(2296,z,False,'post' if q else 'light' if z in (402,403,404,408,409,413,414) else 'wall')
        if z<406:frame(2320,z,False,'wall')
        if z>406:frame(2302,z,False,'post' if q else 'door' if z in (413,414) else 'jamb' if z in (412,415) else 'light')
    for x in range(2296,2303):
        frame(x,416,True,'post' if x in (2296,2302) else 'wall')
    for x in cols:b.fill(x,75,400,x,75,406,'spruce_log[axis=z]')
    for z in (406,411,416):b.fill(2296,75,z,2302,75,z,'spruce_log[axis=x]')
    for z in (401,405):b.fill(2308,71,z,2308,74,z,post)
    for x in (2297,2301):b.fill(x,71,411,x,74,411,post)
    # 南向两道门，东向一道。踏石均不伸进门扇内。
    for x in (2305,2317):
        for dx in (-1,0,1):b.set(x+dx,70,407,'andesite_slab')
    for z in (413,414):b.set(2303,70,z,'andesite_slab')
    for x in (2303,2304):b.set(x,70,416,'andesite_slab')
    # 折脊和窝角。两段瓦坡从同一脊线退至檐口，远端封山。
    for i in range(-2,3):
        b.fill(2320,76,403+i,2320,78-abs(i),403+i,mud)
        b.fill(2299+i,76,416,2299+i,78-abs(i),416,'andesite')
    for x in range(2295,2322):
        for z in range(399,418):
            if x>2303 and z>407:continue
            u=x-2299;v=z-403
            # 以西北外角和东南内角两条交线分坡。
            along_x=(u>=v)
            d=v if along_x else u
            if abs(d)>4:continue
            h=79-abs(d)
            if d==0:
                b.set(x,h,z,tile)
                b.set(x,h+1,z,cap)
            else:
                face=('south' if d<0 else 'north') if along_x else ('east' if d<0 else 'west')
                b.set(x,h,z,'deepslate_tile_stairs[facing='+face+']' if u!=v else tile)
                if abs(d)==4:b.set(x,h-1,z,'dark_oak_slab[type=top]')
    # 南翼尽端下接单墙，门内有回折短线。短墙压至旧墙肩，西岸不改。
    def wall(x,z):
        h=top[x,z]
        b.set(x,h+1,z,'stone_bricks')
        b.fill(x,h+2,z,x,h+3,z,mud)
        b.set(x,h+4,z,tile)
        b.set(x,h+5,z,cap)
    for z in (417,418,419,423,424,425,426):wall(2296,z)
    for x in range(2297,2302):wall(x,425)
    for z in range(420,425):wall(2301,z)
    for z in (419,423):
        b.fill(2296,top[2296,z]+1,z,2296,76,z,post)
    b.fill(2296,77,419,2296,77,423,'dark_oak_log[axis=z]')
    for x in (2295,2296,2297):
        for z in range(418,425):
            b.set(x,78,z,tile if x==2296 else 'deepslate_tile_stairs[facing='+('east' if x<2296 else 'west')+']')
            if x==2296:b.set(x,79,z,cap)


def _geometry():
    b=B()
    top=_bank()
    _east_bank161(top)
    _slopes(b,top)
    _court(b,top)
    _lining(b)
    _trees(b,top)
    _east_range161(b,top)
    return b

def apply(A,ox=0,oz=0):
    """Apply to a final compose grid, optionally a regional copy starting at ox,oz.
    Validate every write first. On a changed footprint or a closed channel, abort unmodified.
    """
    import numpy as np
    from blockstates import AIR,WATER,NAME,sid
    if not(ox<=2247 and oz<=396 and ox+A.shape[2]>2340 and oz+A.shape[0]>460 and A.shape[1]>50):
        raise ValueError('北远山村水关测试窗太小')
    b=_geometry()
    xyz=np.array(list(b.blocks),dtype=np.int32)
    x,y,z=xyz.T
    if y.min()<48 or y.max()+1>=48+A.shape[1]:raise ValueError('水关超高')
    if not (x.min()>=2222 and x.max()<=2362 and z.min()>=396 and z.max()<=460):
        raise ValueError('水关超出约定范围')
    v=np.fromiter((sid(s) for s in b.blocks.values()),dtype=np.uint16,count=len(x))
    old=A[z-oz,y-48,x-ox]
    allowed=set('air water stone dirt tuff gravel clay sand grass_block andesite moss_block mossy_cobblestone coarse_dirt cobblestone fern grass'.split())
    for i in np.unique(old):
        if NAME[i] not in allowed:
            k=np.flatnonzero(old==i)[0]
            raise ValueError('水关范围有新物，未写入 '+str(xyz[k].tolist())+' '+NAME[i])
    if np.any((y>=71)&(old!=AIR)):
        raise ValueError('水关上空另有实体，未写入')
    if np.any((y==65)&(x>=2274)&(old!=WATER)):
        raise ValueError('水关东岸线已变，请复算')
    # 守住出入水关的中间五格。若新版本被睡莲、支承、岸脚等占用，交回重核。
    approach=((405,2282),(410,2278),(414,2276),(418,2274),(421,2273),
              (422,X),(437,X),(440,2271),(446,2268),(454,2264))
    for zz in range(405,455):
        xx=_line(approach,zz)
        g=A[zz-oz,17:21,xx-2-ox:xx+3-ox]
        if not ((g[0]==WATER).all() and (g[1:]==AIR).all()):
            raise ValueError('水关接近段已有障碍 '+str((xx,zz)))
    # 不重铺埋在旧河床和天然岸坡下已稳定的土石。
    keep=(y>=65)|(old==WATER)|(old==AIR)
    A[z[keep]-oz,y[keep]-48,x[keep]-ox]=v[keep]
    # 旧坡上可能有蕨。覆石后仅核实已换掉脚下泥土的那些蕨、草，不清理整片河岸。
    X0,Y0,Z0=x[keep]-ox,y[keep]-48,z[keep]-oz
    above=A[Z0,Y0+1,X0]
    oldplant=np.isin(above,[sid('fern'),sid('grass')])
    rooted=np.isin(v[keep],[sid(n)for n in ('grass_block','dirt','moss_block')])
    lost=oldplant & ~rooted
    A[Z0[lost],Y0[lost]+1,X0[lost]]=AIR
    return [[*point,list(label)]for point,label in b.labels.items()]

