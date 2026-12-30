"""舍卫城东濠。末段在旧陆坡上收砌岸肩，保留低滩和水面。"""


def cases():
    # 与登记名相同。踏跺南段用三个不相叠的 31 格切片记全。
    return [('west', '舍卫城东龙王庙', 1986, 817),
            *[('west', '舍卫城东濠踏跺南折岸', 1971, z) for z in (894, 925, 956)],
            ('west', '舍卫城东南沿濠排房', 1971, 987)]


def targets():
    # 图128的折岸。取踏跺南肩、凹角、东凸、南收和屋背作锚。
    # 原水边最窄在 Z926–929，凸头随现有陆肩分两次放出，不入水。
    grass, soil, rock, coping, brick = 9, 10, 6, 7, 6538
    # 右列为岸肩外缘。内折留土，返折处用一条横石相接。
    edge = {}
    for z0, z1, x in ((880, 888, 1970), (889, 889, 1969), (890, 896, 1967),
                      (897, 897, 1968), (898, 918, 1969), (919, 924, 1967),
                      (925, 933, 1968), (934, 949, 1973), (950, 963, 1970)):
        edge.update(dict.fromkeys(range(z0, z1 + 1), x))
    for z, end in edge.items():
        # 利用原岸内侧土脚。只补低于压顶的缺肩，保持原街道及草肩。
        toe = min(end, edge.get(z-1, end), edge.get(z+1, end))
        for x in range(1967, end + 1):
            if x >= toe:
                yield x, 66, z, brick
                yield x, 67, z, brick
                yield x, 68, z, coping
            elif x == end-1 and (x, z) != (1969, 952):
                yield x, 67, z, soil
                yield x, 68, z, rock
            else:
                yield x, 67, z, soil
                yield x, 68, z, grass
    # 八处直接见水的截面向下多一格，只置换原土。其余收在低滩以上。
    for x, z in ([(1968, z) for z in range(926, 930)] +
                 [(1972, 934), (1973, 934), (1991, 826), (1991, 827)]):
        yield x, 65, z, brick
    # 北山外的转角与屋背窄条。水在向东退，南段只标散水，不延作临水高墙。
    for x in range(1970, 1980):
        yield x, 67, 964, brick
        yield x, 68, 964, coping
    for z in range(965, 976):
        yield 1979, 67, z, brick
        yield 1979, 68, z, coping
    for z in range(965, 1002):
        yield 1978, 68, z, rock if z < 975 else coping
    # 原南界无断口。两山之间窄巷尽头、三门阶下均按原踏宽相接。
    for x in range(1965, 1969):
        yield x, 68, 999, coping
    for z in (970, 971, 995, 996):
        yield 1967, 68, z, rock
    # 西侧中门石阶下收实，保持旧线高度，门槛不动。
    for z in (982, 983, 984):
        yield 1966, 68, z, brick
    # 龙王庙南山外，续原石岸两格，檐下转南用半级落步，与水边平齐。
    for z in (826, 827):
        yield 1991, 66, z, brick
        yield 1991, 67, z, brick
        yield 1991, 68, z, coping
    for x in (1989, 1990):
        yield x, 68, 825, brick
        yield x, 69, 825, 13998  # 下半安山岩板
        yield x, 68, 826, coping
        yield x, 68, 827, rock
    # 东立面与屋后两柱列，柱础做法比照沿濠排房，不推庙院外门。
    for z in range(807, 824, 4):
        for x in (1983, 1989):
            yield x, 70, z, 11165


def apply(A, low, ox=0, oz=0):
    """只接同版原坡。先核旧值，遇水、旁组构件或不合的柱脚整批退出。"""
    natural = {0, 1, 6, 9, 10, 11, 14, 118, 2005, 2006, 2075, 20940, 22388}
    changes = {}
    for x, y, z, new in targets():
        index = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(index, A.shape)):
            raise IndexError((x, y, z))
        old = int(A[index])
        if old == new:
            continue
        if y == 70:
            valid = old == (163 if x == 1983 else 184)
        elif y == 69:
            valid = old == 0
        else:
            valid = old in natural and int(A[z-oz, 65-low, x-ox]) != 80
        if not valid or index in changes:
            raise ValueError(('东濠岸肩或柱脚有异', x, y, z, old, new))
        changes[index] = new
    for index, value in changes.items():
        A[index] = value
    return len(changes)
