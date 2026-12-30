"""夹道顺墙而行。水口、门和台阶先定，通路再按两边的原坡逐段收分。"""
from collections import Counter
from blockstates import NAME,sid
from northcanal59 import VEGETATION
def line(path):
    out=[tuple(path[0])]
    for X,Z in path[1:]:
        x,z=out[-1];n=max(abs(X-x),abs(Z-z))
        for j in range(1,n+1):
            u,v=x+round((X-x)*j/n),z+round((Z-z)*j/n)
            if u!=out[-1][0] and v!=out[-1][1]:out.append((u,out[-1][1])if abs(X-x)<abs(Z-z)else (out[-1][0],v))
            out.append((u,v))
    return out
top=[(3198,123),(3418,127),(3464,140),(3558,142),(3585,142),(3584,525),(3584,540),(4037,543),(4051,543),(4051,482),(4338,484),(4338,555),(4420,555),(4713,560),(5020,567),(5094,567)]
W=[(3418,127),(3428,134),(3428,168),(3419,202),(3419,218),(3418,231),(3417,376),(3417,401),(3412,412),(3412,511),(3406,542),(3406,797)]
E=[(5094,567),(5094,590),(5095,677),(5096,715),(5113,774),(5113,787),(5113,811),(5113,816),(5108,840),(5104,1202),(5102,1323),(5103,1396),(5097,1421),(5097,1453),(5102,1469),(5102,1518),(5095,1524),(5095,1544),(5101,1580),(5102,1738),(5102,1770),(5099,1920),(5091,2120),(5088,2190),(5088,2227),(5060,2227),(5007,2229),(4993,2227),(4990,2221),(4988,2219),(4979,2219)]
B=[(3352,204),(3368,204),(3368,232),(3364,242),(3363,251),(3357,256)]
segments={'W':W,'E':E,'T':top,'B':B}

def grade(k,x,z):
    # h 为人脚高。夹道避原门阶与石岸。半格处民用旧石条，不扩台基。
    if k=='E':
        if (778<=z<=817 or 1437<=z<=1542 or (5081<=x<=5097 and 2213<=z<=2218)
            or x<4992 and z>2200 or z<=582):return None
        return 69
    if k=='W':
        if 211<=z<=217 or 375<=z<=401 or 459<=z<=506:return None
        if z in (279,355):return 69.5
        if z in (323,350):return 70.5
        return 71 if 323<z<350 else 70 if 279<z<355 else 69
    if k=='B':
        if 211<=z<=217 or z>254:return None
        return 69
    if x<3580:
        if 3552<=x<=3564:return None
        if x in (3443,3541):return 69.5
        if x in (3483,3497):return 70.5
        return 71 if 3483<x<3497 else 70 if 3443<x<3541 else 69
    if 3624<x<3829:
        if x in (3630,3652,3793,3824):return 69.5
        if x in (3636,3646,3809,3819):return 70.5
        if 3636<x<3646 or 3809<x<3819:return 71
        if 3630<x<3652 or 3793<x<3824:return 70
    if 4197<=x<=4211 and z>=484:return None
    # 高堤内沿容许随残余坡面落一级。中轴断面北行支与盖板在同高接合。
    if x in (3935,4196,4212,4817):return 68.5
    if 3935<x<4196 or 4212<x<4817:return 68
    return 69
SOIL=set('grass_block moss_block dirt coarse_dirt gravel stone tuff rooted_dirt dirt_path packed_mud andesite podzol sand clay coarse_dirt cobblestone mossy_cobblestone air cave_air'.split())
FLORA=VEGETATION|set('white_tulip blue_orchid red_tulip pink_tulip orange_tulip sweet_berry_bush azalea flowering_azalea'.split())
FORM={'stone_bricks','smooth_stone','polished_andesite','stone_brick_slab'}
def under(A,low):
    logs=Counter()
    def get(x,y,z):return NAME[A[z,y-low,x]]
    def put(x,y,z,c):A[z,y-low,x]=sid(c)
    def fill(k,x,z,y,d):
        floor=int(y)-1
        upper=71 if y>=69 else 70
        scan=[get(x,h,z)for h in range(floor-1,upper+1)]
        # 只动土基层与地被。檐、墙、树干、石阶、碑座均保留。
        if any((q not in (SOIL|FLORA)and not q.endswith('_leaves'))for q in scan):
            if d==0:logs['中线原构件']+=1
            return
        if get(x,65,z)=='water':
            if d==0:logs['桥上']+=1
            return
        if d>=2 and any(get(x,j,z)in FLORA for j in range(floor+1,upper+1)):return
        for j in range(floor+1,upper+1):
            a=get(x,j,z)
            if a!='air':
                if a.endswith('_leaves')and j>floor+2:continue
                if a in ('tall_grass','large_fern','peony','lilac','rose_bush','sunflower')and get(x,j+1,z)==a:put(x,j+1,z,'air')
                put(x,j,z,'air')
        for j in range(floor-1,64,-1):
            a=get(x,j,z)
            if a in SOIL and a not in ('air','cave_air','grass_block','moss_block','podzol'):break
            if a not in SOIL|FLORA:break
            put(x,j,z,'dirt')
        # 夹道为窄灰土路。细砾只落在反复行走的路面，不给全线镶边。
        n=(x*7+z*13+(x//4+z//3)*11+x*z%9)%29
        if d>=2:base='coarse_dirt'if n==7 else'grass_block'
        elif d==0:base='gravel'if n<6 else'coarse_dirt' if n<21 else 'packed_mud' if n<25 else 'andesite'
        else:base='coarse_dirt' if n<18 else'gravel' if n<23 else 'grass_block' if n<27 else'andesite'
        if y%1 and d<2:
            put(x,floor,z,'stone_bricks')
            put(x,floor+1,z,'polished_andesite_slab')
            logs['步石']+=1
        else:
            put(x,floor,z,base)
        logs['路' if d<2 else '收坡']+=1
    used={}
    for k,path in segments.items():
        pts=line(path)
        for i,(x,z)in enumerate(pts):
            for dist in range(3):
                # 中线先存。遇到直角取两边的并集，转角不削成单格。
                for dx,dz in ((0,dist),(0,-dist),(dist,0),(-dist,0)) if dist else ((0,0),):
                    pair=x+dx,z+dz
                    if pair in used and dist>=used[pair][-1]:continue
                    base=grade(k,*pair)
                    if base is None:continue
                    if dist and grade(k,x,z)is None:continue
                    used[pair]=k,base,dist
    for (x,z),(k,h,d) in used.items():fill(k,x,z,h,d)
    # 闸外短跨南端落两级再升两级，旧低岸贯穿中间。石级高侧朝向相邻高面。
    for x in range(3416,3419):
        for z,y,d in [(394,68,'north'),(395,67,'north'),(398,67,'south'),(399,68,'south')]:
            put(x,y,z,'stone_brick_stairs[facing='+d+']')
    return dict(logs)
