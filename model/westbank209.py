"""样027-1、样1704，山脚北屋与南屋西檐之间的窄接。按原山坡作露天阶基。
留北侧横过口，南端从原檐柱间入廊。台高、石种与端部收法为推拟。
"""


def cases():
    return [('west', '西河两桥间的山脚小屋', 877, 951),
            ('west', '丁字殿西排与南折院墙', 925, 955)]


def blocks():
    stone, grey, cap, grass, brick, slab = 1, 6, 7, 9, 6538, 13998
    # 北房末山 Z946，南房檐下第一对柱 Z957。三格窄带连向旧台，不穿山墙。
    # 北端两个脚面与旧地齐平，中段借岗脚十字通行，最后五步向南收上檐口。
    heights = (69, 69, 69.5, 70, 70, 70.5, 71, 71.5, 72, 72.5)
    for z, h in enumerate(heights, 947):
        base = 69 if 950 <= z <= 953 else 68
        for x in (876, 877, 878):
            end = int(h) - 1
            for y in range(base, end + 1):
                if y == end:
                    state = grey if h % 1 else (cap if x == 877 else grey)
                else:
                    state = stone if y == base else brick
                yield x, y, z, grass if y == base else 0, state
            if h % 1:
                yield x, end + 1, z, 0, slab
    # 岸路到旧坡脊本差一级，只在原坡脚接两格，不把砾径铺成大道。
    for z in (950, 951):
        yield 872, 68, z, grass, grey
        yield 872, 69, z, 0, slab

    # 同张转东短墙小矩口。门外台阶原向上，末阶南侧突然落三格。
    # 在旧基础上反向收两级，门外留平过口。其南循坡折作单列三块散踏。
    north, south = 7120, 7140
    for x in (924, 925, 926):
        yield x, 70, 954, grey, north
        yield x, 69, 955, grass, north
        yield x, 70, 955, grey, 0
        yield x, 71, 955, south, 0
    for z, y in ((958, 68), (960, 69), (962, 70)):
        yield 925, y, z, grass, grey
        yield 925, y + 1, z, 0, slab


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        key = z - z0, y - LOW, x - x0
        value = int(A[key])
        if value == new:
            continue
        if value != old:
            raise ValueError(('westbank209', x, y, z, old, value))
        pending.append((key, new))
    for key, new in pending:
        A[key] = new
    return len(pending)

