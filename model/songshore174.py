"""松风萝月两段岸石和厅西垒石。图版3只取碎笔所在部位，手叠高度推拟。
在组合完成后依原土层替换，既有门、横屋、埠板、台级及水面不动。
"""
from blockstates import NAME, sid


def apply(A, low, ox=0, oz=0):
    planned = {}

    def put(x, y, z, material, allowed):
        key = (z-oz, y-low, x-ox)
        old = NAME[int(A[key])]
        if key in planned or old not in allowed:
            raise ValueError(('松风萝月岸脚原格有变', x, y, z, old))
        if material != old:
            planned[key] = sid(material)

    turf = ('grass_block', 'moss_block', 'coarse_dirt', 'gravel', 'dirt')
    air = ('air',)
    half = 'andesite_slab'
    moss = 'mossy_cobblestone_slab'

    # 西山外，外框到土山间的短斜石。北高南收，南端另留一小组。
    # 以厅西沿 X3194 为界，留出一列草缝。三处原花草从石缝露出。
    def outcrop(x, z, floor, layers):
        for j, stone in enumerate(layers):
            put(x, floor+j, z, stone, air if j else turf)

    for x,z,layers in (
        (3192,2147,('andesite', half)),
        (3191,2148,('tuff', 'andesite')),
        (3192,2148,('stone', 'tuff', half)),
        (3190,2149,('andesite', moss)),
        (3191,2149,('tuff', 'stone', 'andesite', half)),
        (3192,2149,('tuff', 'andesite')),
        (3189,2150,('tuff', half)),
        (3190,2150,('stone', 'tuff', 'andesite')),
        (3191,2150,('tuff', 'andesite', moss)),
        (3192,2150,('andesite', half)),
        (3189,2151,('tuff', 'andesite')),
        (3190,2151,('andesite', 'stone', moss)),
        (3190,2152,('tuff', moss)),
        (3188,2152,('andesite', half)),
        (3188,2153,('tuff', 'andesite')),
        (3188,2154,('andesite', moss)),
        (3189,2154,('tuff', 'stone', half)),
        (3190,2154,('andesite', 'tuff')),
        (3190,2155,('tuff', 'andesite', half)),
        (3191,2155,('andesite', moss)),
        (3189,2156,('andesite', half)),
        (3190,2156,('tuff', 'stone')),
        (3191,2157,('tuff', moss)),
    ):
        outcrop(x, z, 68, layers)

    # 厅南红签东侧碎笔止在岸边。石脚随现有两道坡落，不把木埠延伸到东岸。
    for x,z,floor,layers in (
        (3216,2173,68,('tuff',)),
        (3216,2174,67,('andesite', half)),
        (3217,2173,67,('tuff', 'andesite')),
        (3217,2174,67,('tuff', moss)),
        (3218,2172,67,('stone', half)),
        (3218,2173,66,('tuff', 'andesite', half)),
        (3219,2172,66,('andesite', moss)),
        (3219,2173,66,('stone', 'tuff')),
        (3220,2173,66,('andesite', half)),
        (3221,2173,66,('tuff',)),
        (3224,2173,66,('mossy_cobblestone',)),
        (3225,2172,66,('andesite', half)),
        (3225,2173,66,('tuff', 'andesite')),
        (3226,2173,66,('stone', moss)),
    ):
        outcrop(x,z,floor,layers)

    # 大屋西南的独立小框。台下横笔左右略出框，中央短笔近水。
    # 沿两级原阶下方保留五列落脚，仅露石，不据小框加亭、桩或栏。
    for x,z,h,material in (
        (3303,2173,67,'andesite'), (3303,2174,67,'tuff'),
        (3304,2173,67,'tuff'), (3304,2174,66,'andesite'),
        (3305,2173,66,'tuff'), (3307,2173,66,'andesite'),
        (3308,2173,66,'stone'), (3306,2174,66,'tuff'),
        (3308,2174,66,'andesite'), (3310,2173,68,'andesite'),
        (3310,2173,67,'tuff'), (3310,2174,67,'stone'),
        (3311,2173,67,'andesite'), (3311,2174,67,'tuff'),
        (3312,2173,67,'tuff'), (3312,2174,66,'andesite'),
        (3313,2173,67,'andesite'),
    ):
        put(x,h,z,material,turf)
    for x,z,h,material in ((3303,2173,68,moss),(3311,2173,68,half),(3312,2174,67,moss)):
        put(x,h,z,material,air)

    for key,state in planned.items():
        A[key] = state
    return len(planned)
