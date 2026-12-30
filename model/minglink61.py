"""蕊珠宫南至谐奇趣西北岸的两垣复接。薄墙随坡，厚墙只接闸肩。
西列归位，东列以短折回接原闸墙，不再以同一面墙截断两条夹道。
北端回口供看钟饰的旧支路，去明春门的正路不穿该口。参看 notes/western61.md。
"""
from collections import Counter
from blockstates import sid, NAME
from alleys59 import line

def west(z):
    return 3400-round(36*max(0,min(154,z-685))/154)
def road(z):
    return 3395+round(9*max(0,min(19,816-z))/19)
def shortline():
    return [(x,69,z)for x,z in line([(3396,834),(3395,834),(3395,816),(3404,797),(3406,797)])]
def stretch(archive):
    def part(i,a=None,b=None):
        pts=list(map(tuple,archive[i-1]['paths'][0]))
        return pts[pts.index(a) if a else 0:1+pts.index(b) if b else len(pts)]
    def join(*ar):
        allpts=list(ar[0])
        for p in ar[1:]:
            assert allpts[-1]==p[0],(allpts[-1],p[0])
            allpts+=p[1:]
        assert len(set(allpts))==len(allpts)
        for (x,y,z),(u,v,h) in zip(allpts,allpts[1:]):
            assert abs(x-u)+abs(z-h)==1 and abs(y-v)<=1,(x,y,z,u,v,h)
        return allpts
    hub=(3394,69,1244)
    north=join(part(479,hub,(3396,69,834)),shortline(),part(1263))
    south=part(828,hub)[::-1]
    return north,join(south,north),join(south,north,part(1260))

def apply(A,low,ox=0,oz=0):
    count=Counter()
    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    def nm(x,y,z):
        return NAME[at(x,y,z)]
    def put(x,y,z,s,tag):
        old=at(x,y,z);new=sid(s)
        if old==new:return
        assert 3363<=x<=3412 and 685<=z<=839 and 66<=y<=79,(tag,x,y,z)
        b=NAME[old]
        if b in ('water','lava','oak_log') or b.endswith(('_sign','_wood','_log','_stairs','_door','_fence','_wall','_banner')):
            raise ValueError((tag,x,y,z,b,s))
        A[z-oz,y-low,x-ox]=new
        count[tag]+=1
    air='air';brick='stone_bricks';edge='polished_andesite';wall='light_gray_terracotta'
    cap='deepslate_tiles';lip='deepslate_tile_slab';ridge='deepslate_brick_slab'
    assert nm(3400,76,684)==wall and nm(3399,76,819)==wall
    assert all(nm(3364,65,z)=='water' for z in range(840,863))
    assert nm(3364,68,839)==edge and nm(3364,69,863)==brick
    assert nm(3412,73,800)=='smooth_sandstone'
    # 只撤原中缝的实墙。核断面后归还草土，西墙的新线错开墙根。
    for z in range(685,819):
        t=3400-int(z>800)
        footing=nm(t,68,z)
        assert footing in (brick,'andesite'),(t,z,footing)
        for x in range(t-2,t+3):
            k=abs(x-t)
            for y in range(68,80):
                b=nm(x,y,z)
                req=(footing if y<70 else
                    ('polished_deepslate_slab' if y==77 else air) if k==2 else
                    edge if y==70 else wall if y<77 else brick if y==77 else cap if y==78 else ridge if not k else air)
                if b!=req:raise ValueError(('旧墙断面已变',x,y,z,b,req))
                put(x,y,z,'grass_block' if y==68 else air,'退合墙')
    # 与南墙同构，北端与三厚分园墙搭砌，遇坡只收基脚。不另削山脊。
    for z in range(685,840):
        u,v=west(z),west(z-1)
        for x in range(u,v+1):
            h=77 if z<692 else 76
            for y in range(68,h+2):
                b=nm(x,y,z)
                if b=='smooth_stone_slab':
                    assert (x,y,z)==(3365,69,834)
                elif b not in (air,'cave_air','grass_block','dirt','moss_block','grass','fern','poppy','oxeye_daisy','blue_orchid',brick,edge,'stone') and not b.endswith('_leaves'):
                    raise ValueError(('西垣基位',x,y,z,b))
                if y==68 and (z==839 or b==brick):continue
                s=brick if y<=69 else edge if y==70 else wall if y<h else cap if y==h else ridge
                put(x,y,z,s,'西垣')
        for x in (u-1,v+1):
            h=77 if z<692 else 76
            # 树干与出瓦相遇处少出一格瓦。墙体、脊线不动。
            n=nm(x,h,z)
            if n.endswith(('_wood','_log')):continue
            assert n==air or n.endswith('_leaves'),(x,h,z,n)
            put(x,h,z,lip,'西垣')
    # 东垣自原西角楼后墙南梢沿岸退三格，横回至水闸。北汊与池岸线不动。
    run=line([(3412,800),(3409,803),(3409,814),(3408,817),(3408,819),(3401,819)])[1:]
    for x,z in run:
        if z==819 and 3403<=x<=3405:continue
        for y in range(66,78):
            b=nm(x,y,z)
            if y<69 and b not in ('air','grass','fern','cave_air'):continue
            if y in (69,77) and x==3401:continue
            if y>=69:assert b in ('air','grass','fern'),(x,y,z,b)
            s=(brick if y<=68 else 'polished_diorite' if y==69 else
               'cut_sandstone' if y in (70,75) or z==819 and x in (3402,3406) else
               'smooth_sandstone' if y<76 else 'yellow_terracotta' if y==76 else 'cut_sandstone_slab')
            put(x,y,z,s,'东垣')
    # 不做有名额或门扇的门楼。出墙一格的石边，净三格，正口朝北。
    for x in range(3402,3407):
        for z in (818,819,820):
            if x in (3402,3406):
                for y in range(68,75):
                    b=nm(x,y,z)
                    assert y==68 or b in ('grass',air,'polished_diorite','cut_sandstone'),(x,y,z,b)
                    s='polished_diorite' if y<=69 else 'smooth_sandstone' if y in (73,74) else 'cut_sandstone'
                    put(x,y,z,s,'石框')
            else:
                put(x,68,z,'smooth_stone' if z==819 else edge,'石框')
                assert all(nm(x,h,z)==air for h in range(69,73)),(x,z)
                put(x,73,z,'smooth_sandstone' if x==3404 else 'cut_sandstone','石框')
                put(x,74,z,'cut_sandstone' if z==819 else 'smooth_sandstone_slab','石框')
                if z==819:
                    for y,s in enumerate(['smooth_sandstone','yellow_terracotta','cut_sandstone_slab'],75):
                        put(x,y,z,s,'石框')
    # 三格宽路面斜接北来旧路。南端落在西肩石阶，原北岸留步及旧东肩支线两边都通。
    paved=set()
    for z in range(797,834):
        i=road(z)
        for x in range(i-1,min(3396 if z>=818 else 3405,road(max(797,z-1))+1)+1):
            paved.add((x,z))
    for x,z in sorted(paved):
        r=(x*37+z*71+x*z*13)%29
        b=nm(x,68,z)
        assert b in ('grass_block','packed_mud','gravel','coarse_dirt','andesite'),(x,z,b)
        s=('polished_andesite' if z==833 else 'andesite' if z>=830 and r%4 else
           'gravel' if r in (0,1,5,11,13,22) else 'andesite' if r in (2,17,21) else
           'coarse_dirt' if abs(x-road(z)) or r%2 else 'packed_mud')
        if b=='grass_block' or z>=830:put(x,68,z,s,'夹道路面')
        for y in range(69,73):
            b=nm(x,y,z)
            assert b in (air,'fern','grass','oxeye_daisy','blue_orchid','poppy'),(x,y,z,b)
            if b!=air:put(x,y,z,air,'夹道净空')
    # 直接通道不穿推拟口，旧观水支线可走口下。保留宽三格、四格净空。
    for x,y,z in shortline():
        if z<=833:
            assert nm(x,68,z)not in (air,'water','cave_air')
            assert all(nm(x,h,z)==air for h in range(69,72)),(x,y,z)
    return dict(count)
