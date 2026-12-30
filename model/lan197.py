"""兰亭东汊短冈、村庄房东北短屋墙脚。只读 studyP 状态表，末段局部落格。"""


def cases():
    # 第二框取实体局部中心；不挪南院登记点。
    return [('west', '兰亭东汊岸上小冈', 1754, 1297),
            ('west', '兰亭隔水南院', 1746, 1390)]


def blocks():
    # 样1081的土色闭线。北肩宽，东腰内收，南尾向东；不碰北方框与水。
    # 半格露石只表缓变坡肩，不列作正式登山道。东西两侧留平槽。
    air, grass, dirt, rock, moss, slab, tuff = 0, 9, 10, 6, 22388, 13998, 20940
    layers = {'g': (grass,), 'm': (moss,), 's': (slab,), 'r': (tuff,),
              'G': (dirt, grass), 'M': (dirt, moss), 'h': (rock, slab)}
    for z, row in enumerate((
        '...mg..',
        '..gGMg.',
        '.gGGGm.',
        'rgMGh..',
        '.gmgg..',
        'sggggm.',
        '..mggr.',
        '...s...',
    ), 1294):
        for x, code in enumerate(row, 1751):
            if code == '.':
                continue
            yield x, 68, z, grass, rock if code in 'sr' else dirt
            for y, val in enumerate(layers[code], 69):
                yield x, y, z, air, val

    # 两格短屋在东凸之北。贴墙处顺原台明做落地散水，原房后及山面皆留通路。
    # 内沿较细，外沿素石；不把散水升成第二台基或另加隔墙。
    for z in range(1385, 1394):
        for x in range(1739 if z < 1387 else 1754, 1756):
            inner = (z == 1386 and x <= 1754) or (x == 1754 and z >= 1387)
            yield x, 68, z, grass, 7 if inner else rock


def apply(A, low, ox=0, oz=0):
    if ox > 1739 or oz > 1294 or low > 68 or ox+A.shape[2] <= 1756 or oz+A.shape[0] <= 1393 or low+A.shape[1] <= 70:
        raise ValueError('lan197 bounds')
    pending = {}
    for x, y, z, old, new in blocks():
        key = z-oz, y-low, x-ox
        actual = int(A[key])
        if actual == new:
            continue
        if actual != old or key in pending:
            raise ValueError(('lan197 conflict', x, y, z, actual, old))
        pending[key] = new
    for key, value in pending.items():
        A[key] = value
    return len(pending)
