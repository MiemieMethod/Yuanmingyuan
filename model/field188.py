"""北田两处旧方座。成图后才收基脚与冈隙，不改水线或生成新岸。"""


def plan():
    p = {}

    def put(x, y, z, was, now):
        assert (x, y, z) not in p
        p[x, y, z] = was, now

    # 样1203西大东小，方边按原格保留。角脚承柱，南北三列旧踏跺旁低收。
    for a, c, h in ((1412, 380, 4), (1640, 324, 3)):
        for dx in range(-h, h+1):
            for dz in range(-h, h+1):
                if max(abs(dx), abs(dz)) != h:
                    continue
                corner = abs(dx) == abs(dz)
                put(a+dx, 68, c+dz, 'grass_block', 'andesite' if corner else 'stone')
                if corner:
                    put(a+dx, 69, c+dz, 'stone_bricks', 'polished_andesite')
        for d in (-1, 1):
            for i in (-1, 0, 1):
                put(a+i, 68, c+d*(h+1), 'grass_block', 'andesite')
            for i in (-2, 2):
                put(a+i, 68, c+d*(h+2), 'grass_block', 'andesite')
                put(a+i, 69, c+d*(h+2), 'air', 'polished_andesite_slab')

    # 南岗朝湾的小舌，接旧高地，向沟脚逐层收窄。沿用原地草花。
    def lift(y, rows, plants):
        for z, left, right in rows:
            for x in range(left, right+1):
                cover = plants.get((x, z), 'air')
                put(x, y-1, z, 'grass_block', 'dirt')
                put(x, y, z, cover, 'grass_block')
                if cover != 'air':
                    put(x, y+1, z, 'air', cover)

    lift(69, [(381, 1427, 1427), (382, 1428, 1428), (383, 1428, 1429),
              (384, 1428, 1429), (385, 1428, 1428), (386, 1428, 1428)],
         {(1428, 385): 'grass', (1428, 386): 'dandelion'})
    lift(70, [(381, 1424, 1424), (382, 1424, 1425), (383, 1423, 1426),
              (384, 1423, 1426), (385, 1423, 1426), (386, 1423, 1425),
              (387, 1423, 1425), (388, 1423, 1424), (389, 1423, 1425),
              (390, 1424, 1425), (391, 1424, 1424)],
         {(1423, 383): 'grass', (1423, 385): 'grass'})

    # 低滩与坡脚只在既有陡坎嵌半高石，不铺设横越水道的新路。
    for x, y, z in [(1422, 66, 373), (1422, 66, 374), (1429, 66, 374),
                    (1430, 66, 374), (1430, 67, 378), (1431, 67, 379),
                    (1430, 68, 387), (1431, 68, 387), (1431, 68, 394),
                    (1432, 68, 394), (1426, 69, 389)]:
        put(x, y, z, 'gravel' if (x, z) == (1430, 374) else 'grass_block', 'stone')
        put(x, y+1, z, 'air', 'cobblestone_slab' if x in (1422, 1431) else 'andesite_slab')
    return p


def apply(A, low, book=None, ox=0, oz=0):
    from blockstates import sid, string
    changed = []
    for (x, y, z), (expected, material) in plan().items():
        old = int(A[z-oz, y-low, x-ox])
        new = int(sid(material))
        if old == new:
            continue
        if old != sid(expected):
            raise ValueError(('北田湾口实格改变', x, y, z, string(old)))
        changed.append([x, y, z, old, new])
    for x, y, z, _, new in changed:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changed)
    return len(changed)
