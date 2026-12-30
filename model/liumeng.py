"""清净地西桥外的刘猛将军庙。只接 enclosure，不接管桥与河岸。"""
# 样1203与样1704均见三格厅、南口与外侧短划。未定用途的圆记在东南院外。
# 屋架、墙头、短划按低照壁解释、到桥的土径线位均为推拟。无神像、匾联。
X, Z = 192, 1046
POST = 'stripped_mangrove_log'
BEAM = 'stripped_dark_oak_log'
TILE = 'deepslate_tiles'
CAP = 'deepslate_tile_slab'
STONE = 'polished_andesite'
BRICK = 'stone_bricks'
LIME = 'white_terracotta'


def _approach(b):
    # 西桥在 west._temple_banks，岸上原铺至 x=243。留出圆记，绕短墙东端入门。
    route = [(242,1236),(237,1236),(233,1228),(232,1210),(228,1194),
             (222,1175),(221,1150),(216,1131),(209,1116),(205,1094),
             (203,1084),(200,1080),(192,1080),(192,1074)]
    for (a,c),(e,f) in zip(route,route[1:]):
        n=max(abs(a-e),abs(c-f))
        for j in range(n+1):
            u,v=round(a+(e-a)*j/n),round(c+(f-c)*j/n)
            for x in range(u-1,u+2):
                for z in range(v-1,v+2):
                    if x>=243: continue
                    dirt=('packed_mud','coarse_dirt','packed_mud','rooted_dirt','coarse_dirt')
                    b.set(x,68,z,dirt[(x*11+z*17+x*z)%5])
    # 西、北两面接山脚。收进院角，避免沿西河削出大片平地。
    for x,z,u,v in ((176,1037,211,1074),(173,1055,176,1073),
                    (183,1033,211,1037),(199,1029,211,1033),
                    (182,1075,204,1088)):
        b.land(x,z,u,v)
    # 院心正路、月台前散水与门内横带。场地其余留土。
    b.fill(190,68,1054,194,68,1079,'stone')
    for x in (189,195):
        b.fill(x,68,1054,x,68,1079,'andesite')
    b.fill(189,68,1079,201,68,1081,'stone')
    for z in (1055,1064,1073,1075):
        b.fill(189,68,z,195,68,z,STONE)
    b.fill(180,68,1039,204,68,1054,'andesite')
    b.fill(181,68,1040,203,68,1053,BRICK)


def _court(b):
    # 南面、东面是两段可辨直线。山侧不封方院，收头处逐级降低。
    for i in range(171,214):
        if abs(i-X)<3: continue
        h=min(73,69+i-171)
        b.fill(i,68,1074,i,69,1074,BRICK)
        if h>69:b.fill(i,70,1074,i,h,1074,LIME)
        b.set(i,h+1,1074,TILE)
        for z in (1073,1075):b.set(i,h+1,z,CAP)
    for z in range(1024,1075):
        h=min(73,69+z-1024)
        b.fill(213,68,z,213,69,z,BRICK)
        if h>69:b.fill(213,70,z,213,h,z,LIME)
        b.set(213,h+1,z,TILE)
        for x in (212,214):b.set(x,h+1,z,CAP)
    # 南墙小门，五格净口。看不到独立山门进深，仅设随墙门罩。
    for s in (-1,1):
        x=X+3*s
        b.set(x,69,1074,STONE)
        b.fill(x,70,1074,x,74,1074,POST)
        b.fill(x,72,1073,x,72,1073,'mangrove_planks')
        b.fill(x,73,1073,x,73,1073,POST)
        b.fill(x,73,1075,x,73,1075,POST)
    b.fill(189,68,1074,195,68,1074,STONE)
    b.fill(189,74,1074,195,74,1074,'mangrove_planks')
    b.fill(188,75,1073,196,75,1075,'dark_oak_planks')
    b.fill(187,76,1074,197,76,1074,TILE)
    for s in (-1,1):
        b.fill(187,76,1074+s,197,76,1074+s,CAP)
        b.fill(188,75,1074+2*s,196,75,1074+2*s,'dark_oak_slab[type=top]')
    # 对门短划。以素面低墙表达，不做第二重门，不添字。
    b.fill(185,68,1085,199,68,1087,STONE)
    b.fill(186,69,1086,198,73,1086,BRICK)
    b.fill(187,70,1086,197,72,1086,LIME)
    b.fill(185,74,1086,199,74,1086,TILE)
    for z in (1085,1087):b.fill(185,74,z,199,74,z,CAP)


def _hall(b):
    # 取柱中 6、8、6，深 10。明间开门，次间槛窗，后与两山实砌。
    b.fill(181,69,1040,203,69,1053,STONE)
    b.fill(183,69,1042,201,69,1050,'smooth_stone')
    b.fill(189,69,1054,195,69,1054,'polished_andesite_stairs[facing=north]')
    for x in (188,196):b.set(x,69,1054,STONE)
    b.fill(182,70,1041,202,76,1041,BRICK)
    for a,c in ((183,187),(189,195),(197,201)):
        b.fill(a,72,1041,c,76,1041,LIME)
    for x in (182,202):
        b.fill(x,70,1041,x,77,1051,BRICK)
    for x in (182,188,196,202):
        for z in (1041,1051):
            b.set(x,70,z,STONE)
            b.fill(x,71,z,x,77,z,POST)
        b.fill(x,77,1039,x,77,1053,BEAM+'[axis=z]')
        b.fill(x,79,1043,x,79,1049,BEAM+'[axis=z]')
        for z in (1043,1049):
            b.set(x,78,z,'stripped_spruce_log')
        b.fill(x,80,1046,x,81,1046,BEAM)
    for s in (-1,1):
        a=X+7*s
        b.fill(a-2,70,1051,a+2,71,1051,BRICK)
        b.fill(a-2,72,1051,a+2,72,1051,'mangrove_planks')
        b.fill(a-2,73,1051,a+2,75,1051,'dark_oak_fence')
        b.fill(a-2,73,1050,a+2,75,1050,'brown_stained_glass_pane')
        # 退开的门扇留在明间两侧，避免占用正路。
        x=X+s*3
        b.fill(x,70,1049,x,75,1051,'mangrove_planks')
        b.fill(x,73,1050,x,74,1050,'dark_oak_fence')
        b.fill(x,73,1051,x,74,1051,'dark_oak_fence')
    b.fill(182,76,1051,202,76,1051,'mangrove_planks')
    for z in (1041,1051):
        b.fill(182,77,z,202,77,z,BEAM+'[axis=x]')
        nose=z+(1 if z>Z else -1)
        b.fill(182,76,nose,202,76,nose,'dark_oak_slab[type=top]')
        for x in (182,188,196,202):
            b.set(x,76,nose,'stripped_spruce_log')
            b.set(x,75,nose,'mangrove_stairs[half=top,facing='+('north' if z>Z else 'south')+']')
    # 檐枋、两道金檩和脊檩露明。灰瓦单檐，山墙上端随坡封合。
    for z in range(1039,1054):
        r=7-abs(z-Z)
        u=(0,1,2,3,4,5,7,9)[r]
        y=78+u//2
        if 2<=r<=7:
            for x in (182,202):b.fill(x,77,z,x,y-1,z,BRICK)
        if r in (0,4,7):
            b.fill(182,y-1,z,202,y-1,z,BEAM+'[axis=x]')
        else:
            b.fill(182,y-1,z,202,y-1,z,'spruce_planks')
        cover=TILE if u%2 else CAP
        if r in (5,6):
            cover='deepslate_tile_stairs[facing='+('north' if z>Z else 'south')+']'
        b.fill(181,y,z,203,y,z,cover)
        for x in (181,203):
            b.set(x,y-1,z,BRICK)
            b.set(x,y,z,'deepslate_bricks')
            if u%2:b.set(x,y+1,z,'deepslate_brick_slab')
    b.fill(181,82,Z,203,82,Z,'deepslate_bricks')
    b.fill(181,83,Z,203,83,Z,'deepslate_brick_slab')
    for x in (181,203):b.set(x,83,Z,'deepslate_bricks')


def build(b):
    _approach(b)
    _court(b)
    _hall(b)
    b.mark('刘猛将军庙',192,69,1070)

