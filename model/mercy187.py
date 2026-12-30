"""慈云普护的东院低冈。草土封面和桥头落位已定后调用，不向地形层加占地。"""
from blockstates import sid, string


def _shoulders():
    # 样1203、1704与绢画仅取肩线、屋间留白、南墙脚。表内为实格推拟。
    # z, 起始 x, 加在原草地上的半级数。点号原样留存，斜向错开坡趾。
    # 北肩向东略钩，保留北端平地、X1409–11 的旧直路与 Z1566–68 横路。
    yield from (
        (1555, 1403, '111'),
        (1556, 1402, '122221'),
        (1557, 1401, '12...221'),
        (1558, 1400, '122...22'),
        (1559, 1400, '12.....21'),
        (1560, 1399, '1222....21'),
        (1561, 1398, '12.......1'),
        (1562, 1399, '1......21'),
        (1563, 1399, '123....1'),
        (1564, 1399, '1.....1'),
        (1565, 1400, '1...1'),
        # 原南肩西脚局部竖断两格。留 X1395、1396 供循墙。
        (1576, 1399, '1'),
        (1577, 1398, '12'),
        (1578, 1398, '1'),
        (1579, 1397, '12'),
        (1580, 1397, '1'),
        (1581, 1397, '1'),
        (1582, 1397, '12'),
        (1583, 1397, '1'),
        (1584, 1397, '12'),
        (1585, 1398, '1'),
        (1587, 1398, '1'),
        (1588, 1398, '12'),
        (1589, 1398, '1'),
        (1590, 1399, '12'),
        (1591, 1400, '1....21'),
        (1592, 1401, '12...21'),
        (1593, 1402, '1...1'),
        # 墙端由斜角变为贴面。门外逐渐向东转，桥栏前原有夹隙留通。
        (1601, 1404, '122...2'),
        (1602, 1404, '12'),
        (1603, 1403, '122'),
        (1604, 1403, '1222...2'),
        (1605, 1404, '122...211'),
        (1606, 1404, '1223422221'),
        (1607, 1403, '122343322222'),
        (1608, 1403, '122233222222'),
        (1609, 1404, '1222222222'),
        (1610, 1405, '1122222222'),
        (1611, 1407, '12222222'),
        (1612, 1408, '1122222'),
        (1613, 1410, '12222'),
        (1614, 1412, '112'),
    )


def _crown():
    # 第七景南门右侧高树。叉股沿相接的格面长出，冠团不接屋檐。
    branch = {}
    def limb(a, *ends):
        branch.setdefault(a, 'oak_log')
        for b in ends:
            i, = [j for j in range(3) if a[j] != b[j]]
            step = 1 if a[i] < b[i] else -1
            for t in range(a[i]+step, b[i]+step, step):
                u = a[:i] + (t,) + a[i+1:]
                branch.setdefault(u, 'oak_log[axis=' + 'xyz'[i] + ']')
            a = b

    limb((1408,70,1605), (1408,73,1605), (1409,73,1605), (1409,80,1605))
    limb((1408,72,1605), (1407,72,1605), (1407,75,1605), (1405,75,1605),
         (1405,77,1605), (1405,77,1606))
    limb((1407,74,1605), (1407,74,1604), (1407,78,1604), (1407,78,1603))
    limb((1409,75,1605), (1411,75,1605), (1411,77,1605), (1412,77,1605))
    limb((1409,76,1605), (1409,76,1607), (1409,78,1607), (1408,78,1607))
    limb((1409,79,1605), (1410,79,1605), (1410,79,1604))
    yield from branch.items()
    leaves = set()
    for x, y, z, width in ((1405,77,1606,2), (1407,78,1603,2),
                           (1412,77,1605,2), (1408,78,1607,2),
                           (1410,79,1604,2), (1409,80,1605,2)):
        for i in range(-width,width+1):
            for j in range(-width,width+1):
                for k in (-1,0,1,2):
                    if i*i+j*j+k*k > 5 or k < 0 and abs(i)+abs(j)>1:
                        continue
                    leaves.add((x+i,y+k,z+j))
    for u in sorted(leaves - branch.keys()):
        yield u, 'oak_leaves[persistent=true]'


def _changes():
    for z, start, row in _shoulders():
        for x, n in enumerate(row, start):
            if n == '.':
                continue
            level, half = divmod(int(n),2)
            if level:
                yield (x,68,z), 'grass_block', 'dirt'
                for y in range(69,69+level):
                    yield (x,y,z), 'air', 'grass_block' if y==68+level else 'dirt'
            if half:
                yield (x,69+level,z), 'air', 'mud_brick_slab'
    # 接回东坡，随坡移高原来的一株草，避免四面竖坎夹一格深坑。
    yield (1414,68,1609), 'grass_block', 'dirt'
    yield (1414,69,1609), 'grass', 'grass_block'
    yield (1414,70,1609), 'air', 'grass'
    # 原肩上增四处半级，坡脊不加高。保留南房所对的三格踏地。
    for x,y,z in ((1404,70,1558),(1404,71,1560),(1403,71,1563),(1398,70,1584)):
        yield (x,y,z), 'air', 'mud_brick_slab'
    # 桥台外，旧砾土与低一格岸脚之间留踏足处，水下与栏座不改。
    for z in (1602,1603):
        yield (1413,68,z), 'air', 'andesite_slab'
    for x,y,z in ((1401,70,1558),(1406,70,1557),(1407,70,1560),(1398,70,1579),
                  (1399,70,1588),(1404,70,1603),(1406,70,1609),(1410,70,1612)):
        yield (x,y,z), 'air', 'fern'
    for pt, st in _crown():
        yield pt, 'air', st


def apply(A, low, ox=0, oz=0):
    updates = {}
    for (x,y,z), old, new in _changes():
        idx = z-oz, y-low, x-ox
        if not all(0 <= i < size for i,size in zip(idx,A.shape)):
            raise IndexError((x,y,z))
        if idx in updates or int(A[idx]) != sid(old):
            raise ValueError(('慈云东院土冈原状有变',x,y,z,old,string(int(A[idx]))))
        updates[idx] = sid(new)
    for idx, value in updates.items():
        A[idx] = value
    return len(updates)
