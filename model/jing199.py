"""映水兰香西山院。仅在冻结铺地之后收齐叠石夹径、廊下半步和石溪西脚。"""


def cases():
    # 三个取样窗分开，标签用原登记名，坐标仅作 lay62 窗心。
    return [('west', '引胜轩', 1193, 1114),
            ('west', '互妙楼', 1224, 1098),
            ('west', '水晶域', 1222, 1140)]


def blocks():
    # 样044-3 互妙楼南檐以西的点路，随两道山石斜收。
    # 沿途间用碎石、土，顺旧高程。廊脚只降半步，不把点画当作铺满的石板。
    slab, rock, earth = 13998, 6, 11
    for x in (1215, 1216):
        yield x, 69, 1103, 0, slab
    for z, x0, row in ((1104, 1213, 'ese'), (1105, 1210, 'esee'),
                       (1106, 1206, 's.eem'), (1107, 1203, 'eeme'),
                       (1108, 1200, 'mees'), (1109, 1200, 'e'),
                       (1110, 1200, 's'), (1111, 1199, 'ee')):
        for j, c in enumerate(row):
            if c != '.':
                yield x0+j, 68, z, 22388 if c == 'm' else 9, rock if c == 's' else earth

    # 轩东壁石和内侧弯石中间一线。两端转入平地，旧石脊两肩保留。
    # 1116 两下半片间补实，1118 只收顶上一块，1117 反向阶换半片，1119 保留旧半片。
    for z, row in ((1112, (slab,)), (1114, (20940,)), (1115, (rock, slab)),
                   (1120, (20940, rock)), (1121, (rock, slab))):
        for y, new in enumerate(row, 69):
            yield 1199, y, z, 0, new
    yield 1199, 69, 1116, slab, rock
    yield 1199, 70, 1116, slab, 20940
    yield 1199, 71, 1117, 13312, slab
    yield 1199, 72, 1118, 2353, 0
    for z in (1114, 1116, 1120, 1121):
        yield 1199, 68, z, 9, 6
    yield 1200, 69, 1121, 0, 2353
    yield 1201, 69, 1121, 0, slab

    # 池西南石脊向东南渐低，只在旧岸的两块整石上收尖，北廊阶前仍有路。
    yield 1213, 69, 1131, 0, rock
    yield 1214, 69, 1131, 0, slab


def apply(A, low, ox=0, oz=0):
    if ox > 1199 or oz > 1103 or low > 68 or ox + A.shape[2] <= 1216 or oz + A.shape[0] <= 1131 or low + A.shape[1] <= 72:
        raise ValueError('jing199 bounds')
    pending = {}
    for x, y, z, old, new in blocks():
        key = z-oz, y-low, x-ox
        actual = int(A[key])
        if actual == new:
            continue
        if actual != old or key in pending:
            raise ValueError(('jing199 conflict', x, y, z, actual, old))
        pending[key] = new
    for key, value in pending.items():
        A[key] = value
    return len(pending)
