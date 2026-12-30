"""三潭印月南折廊与三塔南山口。studyM 末段，保留水口、桥、题石及石灯。"""
from blockstates import NAME, sid
import numpy as np
from connections import repair


def apply(A, low, x0=0, z0=0):
    def at(x, y, z):
        return z-z0, y-low, x-x0

    def old(x, y, z):
        return NAME[A[at(x, y, z)]]

    out = {}
    rails = set()

    def put(x, y, z, material, allowed='air'):
        if old(x, y, z) not in allowed.split('|'):
            raise ValueError(('三潭南折原格有变', x, y, z, old(x, y, z)))
        out[x, y, z] = sid(material)

    def railing(x, z):
        put(x, 70, z, 'mangrove_fence')
        rails.add((x, 70, z))

    # 南屋东山墙收口，抱枋到柱。保留 Z539、540 穿廊。
    def column(x, z, wood, base='air'):
        put(x, 70, z, 'smooth_stone', base)
        for y in (71, 72, 73):
            put(x, y, z, wood)

    column(3018, 538, 'stripped_warped_stem', 'mangrove_fence')
    put(3017, 74, 538, 'warped_hyphae[axis=x]')
    for x in (3019, 3022):
        put(x, 73, 538, 'warped_stairs[half=top,facing='+('west' if x==3019 else 'east')+']',
            'air|warped_stairs')

    # 各斜面中点原先一根断栏，两端沿台面内一格转折接角柱。
    # 梁下同向设短牙，亭心及原檐高不变。
    for sx in (-1, 1):
        for sz in (-1, 1):
            for u, v, face in ((2, 3, 'south' if sz>0 else 'north'),
                                (3, 2, 'east' if sx>0 else 'west')):
                x, z = 3021+sx*u, 558+sz*v
                railing(x, z)
                put(x, 74, z, 'warped_stairs[half=top,facing='+face+']')

    # 直廊南端顺势折东，补齐角外栏和缺失的一列柱。横枋从北柱收到南柱。
    for x in (3020,3021,3022):
        railing(x, 582)
    column(3023, 582, 'stripped_warped_stem')
    for z in (579,580,581):
        put(3023, 74, z, 'warped_hyphae[axis=z]')
    for x,z,f in ((3020,582,'west'),(3022,582,'east'),(3024,582,'west'),(3026,582,'east'),
                  (3024,578,'west'),(3026,578,'east'),(3023,579,'north'),(3023,581,'south')):
        put(x,73,z,'warped_stairs[half=top,facing='+f+']','air|warped_stairs')
    # 重檐亭西入口原有两端悬在栏上的梁头，按绢本沿小亭朱柱收住。
    for z in (578,582):
        column(3032, z, 'stripped_mangrove_log', 'mangrove_fence')
        put(3031,73,z,'warped_stairs[half=top,facing=east]')
    # 亭南台外浅边、半露叠石，门中三列台阶原位。
    for x,z,mat in ((3034,586,'polished_andesite_slab'),(3038,586,'polished_andesite_slab'),
                    (3039,586,'tuff'),(3040,586,'andesite_slab'),
                    (3039,587,'mossy_cobblestone_slab'),(3041,585,'andesite_slab')):
        put(x,69,z,mat,'air|polished_andesite')

    # 样1203、1704及故宫书00005462。三塔南肩之间留低鞍，不引水、不平切通路。
    # 每行限原土坡高度，保存树根与原草花。中央折线、降幅及散石半级为地形推拟。
    natural = {'grass_block','moss_block','coarse_dirt'}
    # 每行取鞍底左右缘，向外再回高。松根在西肩，东坡北窄南缓。
    lips = ((2927,2931),(2927,2930),(2927,2929),(2927,2929),
            (2928,2929),(2928,2930),(2928,2930),(2929,2931),
            (2929,2931),(2929,2931),(2929,2931),(2929,2932),
            (2930,2932),(2930,2933),(2930,2933),(2930,2932),
            (2930,2932),(2929,2931),(2928,2931),(2928,2932))
    for z,(west,east) in enumerate(lips,549):
        for x in range(west-4,east+5):
            h = next(j for j in range(75,68,-1) if old(x,j,z) in natural)
            distance = max(0,west-x,x-east)
            shoulder = 1 if (x<west and 552<=z<=557) or (x>east and 558<=z<=563) else 2
            goal = 71 + (distance>0) + (distance>shoulder) + (distance>shoulder+2)
            if h<=goal:
                continue
            if h-goal>3:
                raise ValueError(('南山肩高差',x,h,z,goal))
            turf = old(x,h,z)
            cover = old(x,h+1,z)
            if cover not in ('air','grass','blue_orchid','dandelion','white_tulip','lily_of_the_valley','fern'):
                raise ValueError(('山肩留树',x,h,z,cover))
            put(x,goal,z,turf,'dirt|stone|andesite|tuff|gravel|coarse_dirt')
            for y in range(goal+1,h+1):
                put(x,y,z,cover if y==goal+1 else 'air','dirt|stone|andesite|tuff|gravel|coarse_dirt|grass_block|moss_block')
            if cover!='air':
                put(x,h+1,z,'air',cover)
    # 沿原土层北落，三处孤露石接原等高线，保留相向的两段山脚。
    for x,y,z,mat in ((2930,71,546,'andesite_slab'),(2931,71,546,'mossy_cobblestone_slab'),
                      (2930,70,544,'mossy_cobblestone_slab'),(2931,70,544,'andesite_slab'),
                      (2937,69,540,'andesite_slab'),(2937,69,539,'mossy_cobblestone_slab')):
        put(x,y,z,mat)
    for p, value in out.items():
        A[at(*p)] = value
    # 在全局栏杆更新之后运行，显式重接斜栏、补柱相邻格。
    for x,y,z in list(out):
        if y!=70 or x<3000:
            continue
        for i,j in ((1,0),(0,1),(-1,0),(0,-1)):
            if old(x+i,70,z+j)=='mangrove_fence':
                rails.add((x+i,70,z+j))
    coords=np.array(sorted(rails))
    repair(A, coords[:,0]-x0, coords[:,1]-low, coords[:,2]-z0)
    return len(out)
