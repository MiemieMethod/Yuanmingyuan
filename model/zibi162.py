"""紫碧山房西池西北响水。成坡后局部施工，不参与全园地势或岸线算法。"""
from math import hypot, floor


def _flow():
    # 以 PpXXXI-38 的两束线和 Y006 的响水、暗沟相对位置为准。
    # 只取山内末段，入口藏在西坡下。下层真水相接，露出的竖面为静态透色帘。
    bed={(x,196):74 for x in range(108,121)}
    for x,z in ((120,197),(121,197),(121,198),(122,198),(122,199),(123,199),(123,200)):
        bed[x,z]=74
    left=((74,112,112),(74,112,112),(74,112,113),(74,113,113),(74,113,114),
          (74,113,114),(72,112,114),(72,112,113),(72,113,114),
          (70,113,114),(70,114,115),(70,114,116),(70,115,117),
          (68,116,117),(68,117,118),(68,117,119),(68,118,119),
          (66,119,120),(66,119,121),(65,120,122),(65,121,123),(65,122,124),(65,123,125))
    right=((74,123,124),(72,123,125),(72,124,125),(72,124,126),
           (70,124,126),(70,124,125),(70,123,125),
           (68,123,124),(68,122,124),(68,123,124),
           (66,123,125),(66,124,126),(66,124,125),
           (65,123,125),(65,122,125),(65,123,126),(65,124,126),(65,124,125),(65,124,125))
    for start,run in ((197,left),(201,right)):
        for j,(h,a,c) in enumerate(run):
            for x in range(a,c+1):
                z=j+start
                assert bed.get((x,z),h)==h
                bed[x,z]=h
    return bed


def _path():
    # 旧北门墙外脊路的西侧支径。沿山腰折向池边，再过洞登亭。
    points=[]
    def row(x,z,dx,dz,ys):
        for h in ys:
            points.append((x,h,z));x+=dx;z+=dz
    row(181,187,-1,0,[71.5,71,70.5,70,70,70,70,70,70])   # 173
    row(173,188,0,1,[69.5,69,69,69])
    row(172,191,-1,0,[69,69.5,70,70,70.5,71,71])       # 166
    row(166,192,0,1,[71,71,71])
    row(165,194,-1,0,[71,71.5,72,72,72,72,72,72,72,72.5,73,73,73,73,73,73,73]) # 149
    row(149,195,0,1,[72.5,72,72,71.5,71,71,71,70.5,70,69.5,69,68.5,68])
    row(148,207,-1,0,[68,68,68,68,68,68,68,68])       # 141
    row(141,208,0,1,[67.5,67])
    row(140,209,-1,0,[67,67,67,67,67,67,67.5,68])    # 133
    row(133,210,0,1,[67.5,67,67,67,67,67])
    row(132,215,-1,0,[67,67.5,68,68.5,69])              # 128
    row(128,214,0,-1,[69,69,69,69])
    row(129,211,1,0,[69,69])
    row(130,210,0,-1,[69,69.5,70,70,70.5,71,71.5,72,72.5,73,73,73,73,73.5])
    row(129,197,-1,0,[74,74.5,75,75.5,76,76.5,77])
    return points


def design():
    from voxel import B
    b=B()
    def rock(x,y,z):
        return ('andesite','stone','tuff','andesite','tuff','mossy_cobblestone','stone','cobblestone')[(x*7+y//2+z*23+x*z)%8]
    def stack(x,z,h):
        for j in range(max(64,h-5),h+1):b.set(x,j,z,rock(x,j,z))
    bed=_flow()
    ribs={}
    # 以原山岗为底，只补露头、分水石和护池根。不以水注高度反推绝对标高。
    for x0,z0,rx,rz,h in ((111,201,2,3,77),(116,202,2,3,76),(117,206,2,2,73),
            (113,208,2,4,73),(120,205,2,4,74),(121,208,2,3,72),
            (126,203,2,2,74),(126,206,2,2,72),(122,211,2,2,70),
            (118,211,2,3,70),(119,215,2,2,68),(120,217,2,2,67),
            (127,212,1,2,68),(127,217,1,2,67),(121,218,2,1,66)):
        for x in range(x0-rx,x0+rx+1):
            for z in range(z0-rz,z0+rz+1):
                d=hypot((x-x0)/rx,(z-z0)/rz)
                if d<=1 and (x,z) not in bed:
                    top=h-round(d*2)-int((x*5+z*9)%7<2)
                    ribs[x,z]=max(66,ribs.get((x,z),0),top)
    adj=((1,0),(-1,0),(0,1),(0,-1))
    for (x,z),h in bed.items():
        for i,j in adj:
            p=x+i,z+j
            if p not in bed and p[1]<220:
                ribs[p]=max(ribs.get(p,0),h+(1 if h>65 else 0))
    # 保留两岸邻树根部。调整的是湿坡的碎石，不从主脊与老树脚掏空。
    for p,h in (((115,205),72),((116,215),68),((128,208),69),((110,206),74)):
        assert p not in bed
        ribs.pop(p,None)
    for (x,z),h in ribs.items():
        if h<=65:continue
        stack(x,z,h)
        if (x*7+z)%5==0 and h>=68:b.set(x,h+1,z,'andesite_slab')
    # 覆石暗沟。使出水口以上坡土仍能完整盖住沟顶，西头留实石堵头。
    for (x,z),h in bed.items():
        near=[bed.get((x+i,z+j),h)for i,j in adj]
        low=min(near+[h]);up=max(near+[h])
        b.set(x,low-1,z,'gravel'if low<=66 else rock(x,low-1,z))
        b.fill(x,low,z,x,h,z,'water')
        if up>h:
            for y in range(h+1,up+1):
                b.set(x,y,z,'white_stained_glass' if y==h+1 and (x+z)%4==0 else 'light_blue_stained_glass')
        if z<=200 or z==201 and x<118:
            b.set(x,h+1,z,rock(x,h+1,z))
        else:
            b.fill(x,up+1,z,x,up+4,z,'air')
    # 亭下石台。穿过台下的东股沿南面向池跌落。
    for x in range(118,127):
        for z in range(194,203):
            if (x,z) not in bed:stack(x,z,75)
            else:
                b.set(x,75,z,rock(x,75,z))
                if (x,z)==(125,202):b.fill(x,73,z,x,74,z,'tuff')
            b.set(x,76,z,'polished_andesite' if x in (118,126) or z in (194,202) else 'smooth_stone')
            b.fill(x,77,z,x,83,z,'air')
    # 方形按图125，形制、栏座与攒尖推拟，未题“引溪”。
    for x in (119,125):
        for z in (195,201):
            b.set(x,77,z,'chiseled_stone_bricks')
            b.fill(x,78,z,x,82,z,'stripped_dark_oak_log')
            for a,c in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):b.set(a,82,c,'dark_prismarine')
    for a in (119,125):
        b.fill(a,82,195,a,82,201,'dark_oak_log[axis=z]')
    for z in (195,201):
        b.fill(119,82,z,125,82,z,'dark_oak_log[axis=x]')
        b.fill(120,77,z,124,77,z,'dark_oak_slab[type=top]')
        for x in (120,124):b.set(x,81,z,'spruce_trapdoor[half=top]')
    b.fill(119,77,196,119,77,200,'dark_oak_slab[type=top]')
    for x in range(117,128):
        for z in range(193,204):
            u=x-122;v=z-198;d=max(abs(u),abs(v));a=min(abs(u),abs(v))
            h=(88,87,86,85,84,83)[d]+int(a>=4)
            if d==5:b.set(x,h-1,z,'dark_oak_slab[type=top]')
            if a==d:
                b.set(x,h,z,'deepslate_tiles')
                if d>1:b.set(x,h+1,z,'deepslate_tile_slab')
            else:
                face=('east' if u<0 else 'west')if abs(u)>abs(v)else('south' if v<0 else 'north')
                b.set(x,h,z,'deepslate_tile_stairs[facing='+face+']')
    b.set(122,89,198,'deepslate_tile_wall')
    # 山石间的短洞和东、西两侧靠山石脚。与落水口隔开。
    for a,c,rx,rz,peak in ((127,200,2,3,77),(133,199,3,3,78),(136,199,2,2,75)):
        for x in range(a-rx,a+rx+1):
            for z in range(c-rz,c+rz+1):
                d=hypot((x-a)/rx,(z-c)/rz)
                if d>1 or x<127 or z<=197 or x==127 and z>201:continue
                h=peak-round(d*3)+int((x*7+z*3)%4==0)
                stack(x,z,h)
    for z in range(198,202):
        for x in range(127,134):
            h=77+int(128<=x<=132)+int((x+2*z)%5==0)
            base=77 if x==130 else 76 if x in (129,131)else 72
            for y in range(base,h+1):b.set(x,y,z,rock(x,y,z))
            if x in (129,130,131):
                b.fill(x,73,z,x,base-1,z,'air')
                b.set(x,base,z,'andesite' if z in (198,201) else 'tuff')
        for x in (128,132):b.fill(x,73,z,x,75,z,'andesite'if z==201 else 'tuff')
    for x in (129,131):
        for z in (198,201):b.set(x,75,z,'andesite_stairs[half=top,facing='+('west' if x==129 else 'east')+']')
    # 岸上卧石收低至两股合水口，保持原池水边。
    for x,z,h in ((127,214,67),(127,215,68),(127,216,68),(128,216,68),(129,216,67),
                  (127,212,68),(127,213,67),(126,211,68),(125,209,69)):
        assert (x,z) not in bed
        stack(x,z,h)
        b.fill(x,h+1,z,x,h+3,z,'air')
    # 低处不接平台，按逐段实测坡脚只做一列踏石。旧半级和原路均不覆写。
    for x,h,z in _path():
        if x==123:continue
        y=floor(h)-1
        stone=rock(x,y,z) if x<137 else ('andesite','coarse_dirt','gravel')[((x+z)//2)%3]
        if (x,z)==(181,187):b.set(x,70,z,'andesite')
        if 128<=x<=132 and z in (212,213,214,215):b.set(x,y-1,z,'tuff')
        if (x,z)==(180,187):b.set(x,69,z,'tuff')
        b.set(x,y,z,stone if x!=124 else 'smooth_stone')
        b.fill(x,y+1,z,x,y+4,z,'air')
        if h%1:b.set(x,y+1,z,'andesite_slab')
    return b

def apply(A,low,ox=0,oz=0,book=None):
    """在冻结坡上写入，拒绝覆盖陌生建筑、现有湿面与老路。"""
    from blockstates import sid,NAME,AIR,WATER
    import numpy as np
    import grove
    b=design()
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    # 两株自动树占洞门和出水石脚，仅移走与旧树模板相符的部分。
    writes={}
    for x,y,z,j in ((130,72,198,2),(128,69,208,6)):
        dx,dy,dz,ids=grove.tree(j,0)
        tree={(x+int(a),y+int(c),z+int(e)):int(w) for a,c,e,w in zip(dx,dy,dz,ids)}
        assert get(x,y+1,z)==tree[x,y+1,z]
        writes.update({p:AIR for p,s in tree.items()if get(*p)==s})
    natural=set('air grass_block dirt moss_block grass tall_grass fern stone andesite gravel coarse_dirt tuff mossy_cobblestone cobblestone sugar_cane blue_orchid oxeye_daisy dandelion lily_of_the_valley poppy'.split())
    for p,s in b.blocks.items():
        x,y,z=p
        old=get(*p)
        name=NAME[old]
        if name not in natural and not name.endswith(('_leaves','_wood')) and p not in writes:
            raise ValueError(('紫碧西池请复核原地物',p,name,s))
        writes[p]=sid(s)
    changes=[]
    for (x,y,z),i in sorted(writes.items()):
        j=get(x,y,z)
        if j==i:continue
        changes.append([x,y,z,j,int(i)])
    for x,y,z,j,i in changes:A[z-oz,y-low,x-ox]=i
    if book is not None:book.extend(changes)
    return len(changes)
