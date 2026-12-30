"""映水兰香，图51东麓石带与南池东廊的半级落地。只在终网格落格。"""

def cases():
    return [('west', '寸碧亭', 1227, 1113), ('west', '南池临水榭', 1328, 1168)]


# 自北而南 X1234..37。数字以半格计。留出原有两行踏道，南头让旧山脚。
_SHOULDER = (
    '0100', '0320', '2640', '3750', '2540', '0461', '1550', '0310',
    '0000', '0000',
    '0130', '2540', '3720', '0530', '0320', '0100',
)
_SOIL = {(1234, 1108): 22388, (1235, 1108): 11, (1236, 1110): 11,
         (1236, 1112): 22388, (1235, 1118): 22388, (1236, 1120): 22388}


def blocks():
    for z, row in enumerate(_SHOULDER, 1106):
        for x, digit in enumerate(row, 1234):
            h = int(digit)
            if not h:
                continue
            yield x, 68, z, _SOIL.get((x, z), 9), 20940 if (x+z)%3 else 6
            for j in range(h//2):
                # 石纹靠下，岭顶以安山岩收尖。
                rock = (1, 6, 20940, 6, 1, 2353 if not j else 6)[(x+2*z+j)%6]
                yield x, 69+j, z, 0, rock
            if h%2:
                yield x, 69+h//2, z, 0, 13998
    # 廊柱内净宽三格，草地侧不续铺石路。
    for z in (1167, 1168, 1169):
        yield 1329, 68, z, 9, 6
        yield 1329, 69, z, 0, 13998


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        key = z-z0, y-LOW, x-x0
        actual = int(A[key])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('yin204', x, y, z, old, actual))
        pending.append((key, new))
    for key, new in pending:
        A[key] = new
    return len(pending)

