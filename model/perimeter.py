"""园门、值房、外桥与石作。平面与推拟的区分见 notes/enclosure.plan.md。"""
from timber import _Frame,_hall,hall,gate,wall

CUSTOM={'大北门','西北门','明春门','藻园门','长春园大东门','绿油门','茜园门','秀清村门','东楼门'}

def _road(b,x,z,X,Z,stone='polished_andesite'):
    b.land(x,z,X,Z)
    b.fill(x,68,z,X,68,Z,stone)
    if X-x>Z-z:
        for i in (z,Z):b.fill(x,68,i,X,68,i,'stone_bricks')
    else:
        for i in (x,X):b.fill(i,68,z,i,68,Z,'stone_bricks')

def _chain(b,pts,h=6,c='red'):
    for (x,z),(X,Z) in zip(pts,pts[1:]):
        wall(b,x,69,z,X,Z,h,c)

def bridge(b,x,z,f,r,half,high=2,clear=7,wet=True):
    """Local V runs south or east. The central bay has no intermediate piles."""
    t=_Frame(b,x,z,f)
    if wet:b.water(*t.pt(-r-1,-clear),*t.pt(r+1,clear))
    for v in range(-half,half+1):
        j=half-abs(v)
        top=68+min(high,j)
        if j<=high:b.land(*t.pt(-r,v),*t.pt(r,v))
        # 拱肩层从水路外开始。较大的东桥中央 y66 至 69 留空。
        if abs(v)>clear:
            t.f(-r,top-(1+min(3,(abs(v)-clear)//2)),v,r,top-1,v,'stone_bricks')
        elif high>=2:
            t.f(-r,top-1,v,r,top-1,v,'smooth_stone')
        flooring='smooth_stone' if j==0 or j>high else t.stairs('stone_brick',0 if v<0 else 2)
        t.f(-r+1,top,v,r-1,top,v,flooring)
        for s in (-r,r):
            t.s(s,top,v,'polished_andesite')
            t.s(s,top+1,v,'andesite_wall')
            if not (abs(v)%5) or not j:
                t.s(s,top+1,v,'smooth_stone')
                t.s(s,top+2,v,'smooth_stone_slab')
    for v in (-clear-1,clear+1):
        for s in (-r,r):
            t.f(s,61,v,s,67+high,v,'stone_bricks')
            t.s(s,66,v,'chiseled_stone_bricks')
    for v in (-half,half):
        t.f(-r,64,v,r,67,v,'stone_bricks')

def _lion(b,x,z,side):
    """一对向北的石狮。剔地须弥座、蹲身、卷鬣与爪下小石均为尺度内造型。"""
    b.fill(x-2,69,z-3,x+2,69,z+3,'smooth_stone')
    b.fill(x-1,70,z-2,x+1,70,z+2,'chiseled_stone_bricks')
    b.fill(x-2,71,z-3,x+2,71,z+3,'polished_andesite')
    b.fill(x-1,72,z,x+1,73,z+2,'smooth_stone')
    b.fill(x-1,73,z-2,x+1,75,z,'smooth_stone')
    for i in (-1,1):
        b.set(x+i,72,z-1,'andesite')
        b.set(x+i,72,z-2,'stone_brick_stairs[facing=south]')
        b.set(x+i,74,z+1,'smooth_stone_slab')
        b.set(x+i,75,z-1,'chiseled_stone_bricks')
        b.set(x+i,76,z-1,'polished_andesite_slab')
        b.set(x+i,74,z-3,'polished_blackstone_button[face=wall,facing=north]')
    b.set(x,74,z-3,'polished_andesite')
    b.set(x,75,z-2,'chiseled_stone_bricks')
    b.set(x,76,z-2,'stone_brick_slab')
    b.set(x,74,z+2,'stone_brick_stairs[facing=west]' if side<0 else 'stone_brick_stairs[facing=east]')
    b.set(x+side,72,z-3,'chiseled_stone_bricks' if side>0 else 'polished_andesite_slab')

def _north(b):
    x=1976;z=112
    _road(b,x-7,67,x+7,160)
    b.land(x-43,79,x+43,123)
    b.land(x-86,125,x+86,158)
    # 图90北门外前院收角，前垣低于主墙。
    for s in (-1,1):
        _chain(b,[(x+s*44,z),(x+s*44,87),(x+s*32,75),(x+s*7,75)],7)
        _chain(b,[(x+s*23,z),(x+s*27,z)],9)
        _road(b,x+(38 if s>0 else -80),141,x+(80 if s>0 else -38),147)
        # 西值房三间见卷三，东值房开间从简。
        hall(b,x+s*67,69,135,21,9,3,style='service',base=1,h=6,overhang=2)
        _lion(b,x+12*s,95,s)
    _hall(_Frame(b,x,z,'n'),69,47,15,5,2,'xie','gray','palace',2,8,3,False,True)
    gate(b,x,69,75,15,7,'n')
    bridge(b,x,48,'s',6,17,2,11)
    _road(b,x-6,12,x+6,30)
    _road(b,x-6,66,x+6,67)
    b.mark('大北门',x,69,146)

def _west(b):
    # 西北门为东西串列两座，内院北房稍偏东。
    z=596
    b.land(22,z-34,101,z+23)
    _road(b,22,z-5,109,z+5)
    _chain(b,[(32,z-10),(32,z-20),(72,z-20),(72,z-9)],6)
    _chain(b,[(32,z+10),(32,z+20),(72,z+20),(72,z+9)],6)
    _hall(_Frame(b,32,z,'w'),69,19,9,3,1,'xie','gray','palace',1,7,2,False,True)
    _hall(_Frame(b,72,z,'e'),69,19,9,3,1,'xie','gray','palace',1,7,2,False,True)
    hall(b,84,69,z-23,19,9,3,style='service',base=1,h=6,overhang=2)
    bridge(b,12,z,'e',4,10,1,5)
    _road(b,0,z-4,1,z+4)
    b.mark('西北门',93,69,z)


def _waist(b,x,z,f):
    """夹墙小门，两面留见梁、踏跺和低顶。"""
    t=_Frame(b,x,z,f)
    for i in (-1,1):
        t.f(3*i,69,-1,3*i,73,1,'stone_bricks')
        t.f(3*i,70,1,3*i,73,1,'stripped_dark_oak_log')
        t.f(3*i,70,-1,3*i,73,-1,'stripped_dark_oak_log')
        t.f(-4,75,i,4,75,i,'deepslate_tiles')
        t.f(-4,75,2*i,4,75,2*i,t.stairs('deepslate_tile',2 if i>0 else 0))
    t.f(-3,74,-1,3,74,1,t.beam('stripped_dark_oak_log'))
    t.f(-4,75,0,4,75,0,'deepslate_tiles')
    t.f(-4,76,0,4,76,0,'polished_deepslate_slab')

def _ming(b):
    x,z=3394,1244
    b.land(x-25,z-25,x+25,z+25)
    b.fill(x-3,69,z-37,x+3,79,z+37,'air')
    _road(b,x-51,z-5,3470,z+5)
    _road(b,x-2,z-31,x+2,z+31,'andesite')
    for j in (-1,1):
        q=x+j*18
        for s in (-1,1):
            _chain(b,[(q,z+9*s),(q,z+s*22),(x+3*j,z+s*22)],7,'white')
            # 两重院墙的厅门短翼回到外围夹墙，在南北腰门后收合。
            _chain(b,[(q,z+s*22),(q,z+s*29),(x+4*j,z+s*38),(x,z+s*38)],6,'white')
        _hall(_Frame(b,q,z,'w' if j<0 else 'e'),69,19,9,3,1,'xie','gray','palace',1,7,2,False,True)
    for s in (-1,1):_waist(b,x,z+s*22,'s' if s>0 else 'n')
    # 方位取自两园直通东门的挂匾记录，实物朝向及字色无据。
    b.fill(3372,75,z-1,3372,75,z+1,'dark_oak_planks')
    b.plaque(3371,75,z,'明春門',facing='west')
    b.mark('明春门',3356,69,z)

def _leaf(b,x,z):
    b.land(x-10,z-10,x+10,z+10)
    _hall(_Frame(b,x,z,'e'),69,17,7,3,1,'xie','gray','garden',1,7,2,False,True)
    for y in range(70,76):
        for v in range(-8,9):
            for u in range(-3,4):
                key=b.get(x+u,y,z+v)
                if key and key.split('[',1)[0] in ('mangrove_planks','stripped_mangrove_log','red_terracotta','mangrove_fence','mangrove_trapdoor'):
                    target=key.replace("mangrove_fence","warped_fence").replace("mangrove_trapdoor","warped_trapdoor")
                    b.set(x+u,y,z+v,target if target!=key else 'stripped_warped_stem')
    for s in (-1,1):
        b.fill(x-3,70,z+2*s,x+3,74,z+2*s,'warped_planks')
        b.fill(x-3,70,z+2*s,x+3,70,z+2*s,'dark_oak_planks')
        b.set(x+4,72,z+2*s,'stone_button[facing=east,face=wall]')

def _east(b):
    x,z=5088,1486
    b.land(x-17,z-42,x+42,z+42)
    _road(b,x-41,z-7,x+53,z+7)
    for s in (-1,1):
        p=z+s*43
        _chain(b,[(x,z+s*27),(x,p),(x+5,p)],7)
        _chain(b,[(x+11,p),(x+39,p)],7)
        _waist(b,x+8,p,'s' if s>0 else 'n')
        hall(b,x+29,69,z+s*36,21,9,3,facing='n' if s>0 else 's',style='service',base=1,h=6,overhang=2)
        _road(b,x+17,min(z+s*29,z),x+40,max(z+s*29,z),'stone_bricks')
    _hall(_Frame(b,x,z,'e'),69,55,15,7,2,'xie','gray','palace',2,8,3,False,True)
    # 参照样图单孔桥，两帮微拱，中央留足既有水路的净高，不另挖宽东墙外河。
    bridge(b,5164,z,'e',6,22,3,14,False)
    _road(b,5187,z-6,5212,z+6)
    b.mark('长春园大东门',5062,69,z)

def _zao(b):
    x,z=32,2510
    b.land(23,2491,96,2536)
    _road(b,22,z-4,153,z+4,'andesite')
    _road(b,132,2471,140,z+4,'andesite')
    _chain(b,[(x,2492),(x,z-7)],7)
    _chain(b,[(x,z+7),(x,2532),(74,2532),(74,z+7)],7)
    _chain(b,[(74,z-7),(74,2492)],7)
    _chain(b,[(74,2532),(130,2532)],5,'gray')
    _chain(b,[(139,2532),(153,2532),(153,2494)],5,'gray')
    _waist(b,134,2532,'s')
    for q,f in ((x,'w'),(74,'e')):
        _hall(_Frame(b,q,z,f),69,15,7,3,1,'xie','gray','service',1,7,2,False,True)
    # 沿西墙外河跨桥；图上马圈见门内侧南垣，槽口向北。
    bridge(b,12,z,'e',4,10,1,5)
    _road(b,0,z-4,1,z+4)
    b.land(40,2533,146,2576)
    for q in (41,145):b.fill(q,69,2533,q,70,2575,'spruce_fence')
    b.fill(41,69,2575,145,70,2575,'spruce_fence')
    for q in (64,99):
        hall(b,q,69,2565,31,9,5,style='service',base=1,h=6,overhang=2,facing='n',interior=False)
        for u in range(q-15,q+16,6):
            b.fill(u,69,2551,u,70,2560,'dark_oak_fence')
            b.set(u,71,2551,'stripped_spruce_log')
        for u in range(q-12,q+13,6):
            b.fill(u-2,70,2560,u+2,73,2560,'air')
            b.fill(u-1,69,2552,u+1,69,2552,'spruce_stairs[facing=south]')
            b.set(u+1,69,2553,'hay_block')
            b.set(u,69,2553,'water_cauldron[level=3]')
    # 门内入园开口，原大墙的落脚随斜放样线取整。
    b.fill(129,69,2490,143,79,2499,'air')
    stone_arch(b,136,2494,'s')
    b.mark('藻园门',96,69,z)

def build(b):
    _north(b)
    _west(b)
    _ming(b)
    _green(b)
    _east(b)
    _east_lions(b)
    _zao(b)
    _south_links(b)


def stone_arch(b,x,z,f='s'):
    """藻园南墙内门。条石抱框，外缘每层错收，灰瓦短檐。"""
    t=_Frame(b,x,z,f)
    for y in range(69,79):
        space=3 if y<=72 else 2 if y<=73 else 1 if y==74 else -1
        for u in range(-7,8):
            j=abs(u)
            if j<=space:continue
            for v in range(-2,3):
                stone='stone_bricks'
                if j in (space+1,6) and y<76:stone='smooth_stone'
                if y in (69,76) or j==7:stone='polished_andesite'
                if y==75 and j==0:stone='chiseled_stone_bricks'
                t.s(u,y,v,stone)
    for i in (-1,1):
        for j in (4,5):
            t.f(j*i,69,-3,j*i,69,3,'smooth_stone')
        t.f(-8,77,3*i,8,77,3*i,'polished_deepslate_slab[type=top]')
        t.f(-8,78,3*i,8,78,3*i,t.stairs('deepslate_tile',2 if i>0 else 0))
        t.f(-8,79,i,8,79,i,t.stairs('deepslate_tile',2 if i>0 else 0))
    t.f(-8,78,-2,8,78,2,'deepslate_tiles')
    t.f(-8,79,0,8,79,0,'deepslate_tiles')
    t.f(-8,80,0,8,80,0,'polished_deepslate_slab')
    for i in (-1,1):t.s(8*i,80,0,'polished_deepslate')


def _east_lions(b):
    from voxel import B
    import re
    # 图版所摄东门外蹲狮，平面以中轴为镜。东向，转动侧面楼梯、鼻端石饰。
    t=B()
    for s in (-1,1):_lion(t,14*s,0,s)
    def cw(m):
        return 'facing='+{'north':'east','south':'west','east':'south','west':'north'}[m[1]]
    for (i,y,j),state in t.blocks.items():
        b.set(5107-j,y,1486+i,re.sub('facing=(north|south|east|west)',cw,state))

def _green(b):
    x,z=3390,1840
    _road(b,x-34,z-4,x+34,z+4,'andesite')
    b.land(x-18,z-15,x+18,z+15)
    for j in (-1,1):
        _leaf(b,x+13*j,z)
        for s in (-1,1):
            _chain(b,[(x+13*j,z+8*s),(x+13*j,z+s*13),(x+3*j,z+s*13)],6,'white')
            _chain(b,[(x+13*j,z+s*13),(x+13*j,z+s*22),(x,z+s*22)],6,'white')
    for s in (-1,1):
        b.fill(x-3,69,z+14*s,x+3,79,z+21*s,'air')
        _waist(b,x,z+13*s,'s' if s>0 else 'n')

def _south_links(b):
    # 宁和镇东南的东楼门即东运粮。南出福园门，东过夹河向含晖楼。
    x,z=2129,2144
    b.land(x-23,z-21,x+49,z+21)
    _road(b,x-42,z-5,x+64,z+5)
    _road(b,x+11,z+4,x+17,z+45,'andesite')
    for s in (-1,1):
        _chain(b,[(x,z+s*11),(x+26,z+s*11)],7)
    _hall(_Frame(b,x+12,z,'e'),69,23,25,3,2,'xie','gray','palace',1,8,3,False,True)
    # 秀清村南门径，两层夹垣南端接绮春园。题签从图72。
    x,z=3184,2029
    b.land(x-15,z-18,x+15,z+52)
    _road(b,x-4,z-44,x+4,z+68)
    for s in (-1,1):
        _chain(b,[(x+11*s,z),(x+11*s,z+38),(x+7*s,z+38)],7)
        _chain(b,[(x+11*s,z+22),(x+18*s,z+22)],5,'white')
    _hall(_Frame(b,x,z,'s'),69,23,9,3,1,'xie','gray','garden',1,7,2,False,True)
    gate(b,x,69,z+38,15,7,'s',style='garden')
    b.mark('秀清村门',x,69,z-22)
    # 蒨园东南门与石桥。门间有短夹道，北接堂东南院，南到绮春园北岸。
    x,z=3902,2047
    b.land(x-16,z-19,x+16,z+29)
    _road(b,x-4,z-29,x+4,z+30)
    _road(b,x-21,z-25,x+4,z-21,'andesite')
    for s in (-1,1):
        _chain(b,[(x+8*s,z),(x+14*s,z),(x+14*s,z+22),(x+6*s,z+22)],6,'white')
        _chain(b,[(x+14*s,z+12),(x+18*s,z+12)],5,'gray')
    _hall(_Frame(b,x,z,'s'),69,17,7,3,1,'xie','gray','garden',1,7,2,False,True)
    gate(b,x,69,z+22,13,7,'s',style='garden')
    bridge(b,x,2097,'s',4,19,2,14,True)
    _road(b,x-4,2117,x+4,2122,'andesite')
    _road(b,3882,2118,x+2,2121,'andesite')
    b.mark('茜园门',x,71,2097)
