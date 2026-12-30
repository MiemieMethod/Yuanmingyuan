"""福海北岸，藏密楼一带。由既有 enclosure.build 调用。"""
from timber import hall, gallery

STONE='stone_bricks'
EDGE='smooth_stone'
ROAD='polished_andesite'
BEAM='dark_oak_log[axis=x]'
POST='stripped_mangrove_log'
PANEL='dark_oak_planks'
SEAT='spruce_slab[type=top]'


def paving(b,points,r=1):
    """岸路。只接既有陆地，两侧沿边和中路铺石稍作区别。"""
    for (x,z),(u,v) in zip(points,points[1:]):
        n=max(abs(u-x),abs(v-z),1)
        for j in range(n+1):
            tx=x+round((u-x)*j/n)
            tz=z+round((v-z)*j/n)
            for k in range(-r,r+1):
                a,c=(tx,tz+k) if abs(u-x)>=abs(v-z) else (tx+k,tz)
                b.set(a,68,c,ROAD if abs(k)==r else 'andesite')
                b.fill(a,69,c,a,71,c,'air')


def opening(b,x,z,*,wide=False):
    # 山墙小门。留过梁和门梃，门外廊地比地面高一格。
    d=1 if wide else 0
    b.fill(x,70,z-d,x,73,z+d,'air')
    b.fill(x,74,z-d-1,x,74,z+d+1,'dark_oak_log[axis=z]')
    for j in (-d-1,d+1):
        b.fill(x,70,z+j,x,73,z+j,POST)


def narrow_frame(b,x,y,z,length):
    # 南北开间内层。格扇下部为实板，上部用棂，中央见景。
    for u in range(x,x+length):
        b.set(u,y,z,PANEL)
        b.set(u,y+1,z,'spruce_trapdoor[half=bottom]')
        b.set(u,y+4,z,'dark_oak_fence')
        b.set(u,y+5,z,BEAM)
        if u in (x,x+length-1):
            b.fill(u,y+1,z,u,y+4,z,'stripped_dark_oak_log')
        else:
            b.fill(u,y+2,z,u,y+3,z,'air')


def rail(b,x0,x1,y,z):
    b.fill(x0,y,z,x1,y,z,'mangrove_fence')
    for x in range(x0,x1+1,4):
        b.set(x,y,z,POST)
        b.set(x,y+1,z,'dark_oak_slab')


def tower(b):
    """样1704、1203中夹在两段山脚之间的两排三间。后楼前轩及天井做法为推演。"""
    x=2879
    # 深度约四十格。只整原楼廊范围，西侧山脚及已有入山径照旧。
    b.fill(x-11,68,664,x+11,68,704,ROAD)
    b.fill(x-11,69,664,x+11,74,704,'air')
    hall(b,x,69,672,21,13,3,2,'xie','gray','study','s',2,h=10,overhang=2,interior=False)
    hall(b,x,69,697,21,11,3,1,'juan','gray','garden','s',1,h=6,overhang=2,interior=False)
    for s in (-1,1):_court58(b,x,s)
    _north58(b)
    b.fill(x-2,68,681,x+2,68,690,EDGE)
    for a in (x-5,x+5):
        b.fill(a-1,68,683,a+1,68,686,'moss_block')
        b.set(a,69,684,'azalea')
        b.set(a-1,69,685,'fern')
    # 楼下西间矮榻及屏，东次间留给折梯。明间前后相通。
    b.fill(x-9,71,667,x-9,76,670,'bookshelf')
    b.fill(x-8,71,668,x-6,71,669,SEAT)
    b.fill(x-8,72,668,x-6,74,668,'dark_oak_fence')
    b.fill(x-4,71,667,x-4,75,669,'spruce_fence')
    b.fill(x-4,71,673,x-4,75,674,'spruce_fence')
    b.fill(x-4,76,667,x-4,76,674,'dark_oak_log[axis=z]')
    b.fill(x-2,71,668,x+2,71,674,'light_gray_carpet')
    # 楼上西侧书案，东侧梯口内栏让开上步处。南明间接外挑看台。
    b.fill(x-9,81,667,x-9,84,670,'bookshelf')
    b.fill(x-8,81,672,x-5,81,672,'dark_oak_slab[type=top]')
    b.set(x-7,81,671,'spruce_stairs[facing=north]')
    b.set(x-6,82,672,'flower_pot')
    b.set(x-8,82,672,'lantern')
    b.fill(x+7,81,668,x+7,81,672,'dark_oak_fence')
    for a in (x-9,x+4):
        narrow_frame(b,a,81,675,6)
    for i in (-8,-3,3,8):
        b.fill(x+i,78,678,x+i,78,681,'dark_oak_log[axis=z]')
        b.fill(x+i,79,678,x+i,79,681,'dark_oak_log[axis=z]')
    b.fill(x-10,80,679,x+10,80,681,'spruce_planks')
    b.fill(x-10,81,679,x+10,82,679,'air')
    for s in (-1,1):
        b.fill(x+s*10,81,679,x+s*10,81,681,'mangrove_fence')
    rail(b,x-10,x+10,81,681)
    for a in (x-7,x+7):
        b.fill(a-1,81,679,a+1,81,679,SEAT)
    # 只在后楼悬文献所见楼名。具体挂点、额色均为推定。
    b.fill(x-2,87,678,x+2,87,678,'blue_terracotta')
    b.plaque(x,87,679,'藏密樓',facing='south')
    # 前轩以通透的西次间借湖面，东侧靠墙设矮案。
    for s in (-1,1):
        a=x+s*7
        b.fill(a-2,71,700,a+2,72,700,'air')
        b.fill(a-2,70,700,a+2,70,700,PANEL)
        b.fill(a-2,73,700,a+2,73,700,'dark_oak_fence')
        b.fill(a-1,70,701,a+1,70,701,SEAT)
        b.fill(a,70,692,a,72,692,'stripped_dark_oak_log')
    b.fill(x+5,70,694,x+8,70,694,SEAT)
    b.set(x+6,70,695,'spruce_stairs[facing=south]')
    b.fill(x-8,70,695,x-8,70,698,SEAT)
    b.fill(x-7,70,696,x-6,70,697,'dark_oak_slab[type=top]')
    b.fill(x-5,68,704,x+5,68,708,EDGE)
    b.mark('藏密楼',x,81,679)


def _hang58(b,x,y,z):
    b.set(x,y+1,z,PANEL)
    b.set(x,y,z,'lantern[hanging=true]')


def _court58(b,x,s):
    """样1704、1203两侧短廊超出两屋的山墙，背山处仍留横向空隙。"""
    from timber import _roof,_Frame
    def at(i):return x+s*i
    outer,inner,a=at(13),at(8),at(9)
    # 楼门对侧廊。旧隔扇在梯脚后两格横截去路，保留两边柱和上槛。
    b.fill(at(8),71,675,at(9),75,675,'air')
    b.fill(at(7),71,675,at(7),75,675,'stripped_warped_stem')
    b.fill(at(7),76,675,at(10),76,675,BEAM)
    b.set(at(7),75,675,'dark_prismarine')
    # 回头板朝北，两条廊在梢间檐下收头，北端比廊地高一格。
    b.fill(inner,68,679,outer,68,691,STONE)
    b.fill(inner,69,679,outer,69,691,EDGE)
    b.fill(a,69,680,at(12),69,690,ROAD)
    b.fill(inner,70,679,outer,73,691,'air')
    b.fill(inner,70,679,at(11),70,679,EDGE)
    b.fill(a,70,680,at(10),70,680,'stone_brick_stairs[facing=north]')
    # 侧廊贴山面收墙，院内一面留敞，山口侧各可横穿。
    for i in (8,13):
        line=at(i)
        for z in (679,685,689,691):
            b.set(line,70,z,EDGE)
            b.fill(line,71,z,line,72,z,POST)
            b.set(line,73,z,'dark_prismarine')
            b.fill(inner,74,z,outer,74,z,BEAM)
        b.fill(line,74,679,line,74,691,'dark_oak_log[axis=z]')
    b.fill(outer,70,680,outer,70,684,STONE)
    b.fill(outer,71,680,outer,73,684,'white_terracotta')
    b.fill(outer,71,681,outer,72,683,'spruce_fence')
    b.fill(outer,70,690,outer,73,690,'white_terracotta')
    for z in (679,691):
        b.fill(at(11),70,z,outer,70,z,STONE)
        b.fill(at(11),71,z,at(12),73,z,'white_terracotta')
        b.fill(at(11),71,z,at(11),73,z,POST)
        b.fill(at(12),71,z,at(12),72,z,'dark_oak_fence')
    b.fill(inner,70,680,inner,70,684,SEAT)
    b.fill(inner,71,681,inner,71,683,'mangrove_fence')
    for z in (680,684):b.fill(inner,70,z,inner,71,z,POST)
    for offset,side in ((7,'east' if s>0 else 'west'),(14,'west' if s>0 else 'east')):
        b.fill(at(offset),68,686,at(offset),68,688,ROAD)
        b.fill(at(offset),69,686,at(offset),69,688,f'stone_brick_stairs[facing={side}]')
    b.fill(a,70,692,a,73,692,'air')
    b.fill(inner,70,692,inner,73,692,POST)
    b.fill(inner,74,692,at(10),74,692,BEAM)
    # 门外一级退至廊外，廊内横巷无横槛。两翼各挂一盏照转折。
    b.fill(inner,74,682,outer,74,682,BEAM)
    _hang58(b,at(11),73,682)
    _roof(_Frame(b,at(10),685,'e' if s>0 else 'w'),75,13,6,1,'ying','gray','garden',[-6,0,4,6])


def _north58(b):
    # 后檐石阶落在山口空地，贴着两山留过脚。图样未见另屋，不造后抱厦。
    b.fill(2866,68,661,2892,68,662,ROAD)
    for s in (-1,1):
        u=2879+13*s
        b.fill(u,68,663,u,68,677,'andesite')
        b.fill(u+s,68,667,u+s,68,677,ROAD)
        b.fill(u+s,68,678,u+s,68,685,ROAD)
        b.fill(u,68,677,u+2*s,68,677,ROAD)
        b.fill(u+2*s,68,678,u+2*s,68,687,ROAD)
    # 转梯位置沿用。回头处添支灯，补板下承头，照明不作为清代器物认定。
    _hang58(b,2888,79,667)
    b.fill(2887,71,667,2887,74,667,'stripped_dark_oak_log')
    b.fill(2888,71,667,2888,74,667,'stripped_dark_oak_log')
    b.fill(2886,75,667,2888,75,667,BEAM)
    b.set(2886,76,667,'dark_oak_fence')
    # 梯井北端多让一格，收条与三面护栏随井口折回。
    b.set(2887,80,668,'air')
    b.fill(2886,80,667,2888,80,667,BEAM)
    b.fill(2886,81,667,2888,81,667,'dark_oak_fence')
    b.fill(2888,81,668,2888,81,671,'dark_oak_fence')
    # 看台两端原挑梁下安短托，明间原匾、栏杆和游览脚面不移。
    for x in (2871,2876,2882,2887):
        b.set(x,77,679,'dark_oak_stairs[half=top,facing=north]')
        b.set(x,78,680,'dark_oak_log[axis=z]')
    for x in (2874,2884):
        b.fill(x,84,678,x,84,679,'dark_oak_log[axis=z]')
        _hang58(b,x,83,679)


def _end58(b):
    """五间东山的方格在折线以上。作单格侧间，折线接其南口，不署阁名。"""
    from timber import _Frame,_roof
    b.fill(3000,68,720,3005,68,726,STONE)
    b.fill(3000,69,720,3005,69,726,EDGE)
    b.fill(3000,70,720,3005,73,726,'air')
    for z in (720,726):
        b.fill(2999,74,z,3005,74,z,BEAM)
        for x in (3000,3005):
            b.set(x,70,z,EDGE)
            b.fill(x,71,z,x,72,z,POST)
            b.set(x,73,z,'dark_prismarine')
    b.fill(3001,70,720,3004,70,720,STONE)
    b.fill(3001,71,720,3004,72,720,'spruce_fence')
    b.fill(3001,73,720,3004,73,720,'stripped_mangrove_log[axis=x]')
    b.fill(3005,70,721,3005,70,725,PANEL)
    b.fill(3005,71,721,3005,72,725,'white_stained_glass_pane')
    b.fill(3005,71,723,3005,72,723,'stripped_dark_oak_log')
    b.fill(3005,73,721,3005,73,725,'stripped_mangrove_log[axis=z]')
    b.fill(3005,74,720,3005,74,726,'dark_oak_log[axis=z]')
    b.fill(3004,70,721,3004,70,725,SEAT)
    b.fill(3004,70,726,3004,73,726,POST)
    b.fill(2999,74,723,3005,74,723,BEAM)
    _hang58(b,3002,73,723)
    _roof(_Frame(b,3002,723,'s'),75,6,7,1,'ying','gray','garden',[-2,3])


def east_group(b):
    """山脚四列依次南错。样1203以相邻檐线定转折，门扇、窗格及灯座为推拟。"""
    hall(b,2940,69,714,19,9,3,1,'juan','gray','study','s',1,overhang=2)
    hall(b,2984,69,724,31,11,5,1,'xie','gray','garden','s',1,overhang=2)
    hall(b,3018,69,750,17,9,3,1,'juan','gray','garden','s',1,h=6,overhang=1,interior=False)
    hall(b,3049,69,759,17,9,3,1,'xie','gray','garden','s',1,h=6,overhang=2,interior=False)
    # 西屋的南檐对五间屋的北檐，五间屋东南折后到第三屋的西端。
    # 相邻两屋的边线相对，肩部相差一格。过廊做通脊，门内转身，保留四根山角柱。
    for p,q,z in ((2950,2968,718),(3027,3040,754)):
        gallery(b,p,69,z,q,z,width=6,tile='gray')
        for x,s in ((p,-1),(q,1)):
            w=z+(-2 if s<0 else 3)
            b.fill(x,70,w,x,73,w,'air')
            b.fill(x,69,w+s,x-s*2,69,w+s,STONE)
            b.fill(x,74,w+s,x-s*2,74,w+s,BEAM)
            b.fill(x,75,w+s,x-s*2,75,w+s,'deepslate_tiles')
            b.fill(x,75,w+2*s,x-s*2,75,w+2*s,'deepslate_tile_slab')
            b.set(x,70,w+s,EDGE)
            b.fill(x,71,w+s,x,72,w+s,POST)
            b.set(x,73,w+s,'dark_prismarine')
    points=((3002,726),(3002,729),(3008,729),(3008,750),(3009,750))
    for (x,z),(u,v) in zip(points,points[1:]):
        gallery(b,x,69,z,u,v,width=5,tile='gray')
    for (x,z),(u,v) in zip(points,points[1:]):
        b.fill(x,70,z,u,73,v,'air')
    _end58(b)
    for x,z in ((2949,716),(2969,721),(2999,723),(3010,750),(3026,752),(3041,757)):
        opening(b,x,z,wide=True)
        b.fill(x-1,70,z,x+1,73,z,'air')
        b.fill(x-1,69,z,x+1,69,z,EDGE)
    # 五间屋外折点向内收口，补转角的柱头。
    x,z=3008,729
    b.fill(x-2,69,z-2,x+2,69,z+2,STONE)
    b.fill(x-1,69,z-1,x+1,69,z+1,ROAD)
    b.fill(x-2,74,z,x+2,74,z,BEAM)
    b.fill(x,74,z-2,x,74,z+2,'dark_oak_log[axis=z]')
    _hang58(b,x,73,z)
    x,z=3010,727
    b.set(x,70,z,EDGE)
    b.fill(x,71,z,x,72,z,POST)
    b.set(x,73,z,'dark_prismarine')
    b.fill(x-2,74,z,x,74,z,BEAM)
    b.fill(x,74,z,x,74,z+2,'dark_oak_log[axis=z]')
    b.fill(x-1,75,z,x,75,z+1,'deepslate_tiles')
    b.set(x,76,z,'deepslate_tile_slab')
    # 原贴山条案退到北窗下，两端通行。
    b.fill(2997,70,722,2997,71,725,'air')
    b.fill(2995,70,721,2997,70,721,'dark_oak_slab[type=top]')
    b.set(2996,71,721,'potted_azalea_bush')
    b.fill(3013,70,747,3016,70,747,SEAT)
    b.fill(3022,70,747,3023,70,747,SEAT)
    # 临海短屋的前窗和进山一面的漏窗。廊自西山梢间入，南明间仍下阶。
    for x in (3013,3023):
        b.fill(x-1,71,754,x+1,72,754,'air')
        b.fill(x-1,70,754,x+1,70,754,PANEL)
        b.fill(x-1,73,754,x+1,73,754,'dark_oak_fence')
    for a,r in ((3042,3045),(3053,3056)):
        b.fill(a,70,763,r,73,763,'air')
        b.fill(a,70,763,r,70,763,'spruce_slab')
        b.fill(a,74,763,r,74,763,BEAM)
    b.fill(3057,70,756,3057,73,762,'air')
    b.fill(3057,70,756,3057,70,762,'dark_oak_fence')
    b.fill(3057,74,755,3057,74,763,'dark_oak_log[axis=z]')
    b.fill(3057,70,759,3057,74,759,POST)
    b.fill(3053,70,757,3053,70,761,SEAT)
    b.fill(3045,70,759,3045,70,761,SEAT)


def build(b):
    """山脚两组共用原岸路。"""
    # 沿旧路坐标接回两峰插云。外路在南檐前绕行，两组下阶都能独立离开。
    paving(b,[(2841,700),(2852,700),(2861,710),(2880,710),
              (2898,717),(2918,724),(2940,723),(2961,737),
              (2984,738),(3000,746),(3006,756),(3009,759),(3018,762),(3049,773)],2)
    for x,z,u,v in ((2879,705,2879,711),(2940,720,2940,723),(2984,731,2984,738),
                    (3018,756,3018,762),(3049,765,3049,773)):
        paving(b,[(x,z),(u,v)])
    paving(b,[(2861,710),(2863,701),(2863,687),(2868,687)])
    paving(b,[(2890,687),(2895,687),(2895,716)])
    tower(b)
    east_group(b)
