"""方外观南桥东交带，东汊墙外干岸。只在合成末段按既有材料补接。"""

# 第八幅右下。两丛前各一小丛，末一丛落在双卷前。材质、植物和交带高度推拟。
# = 同高压边，w/a 借用原有花材，点号只在原压边上撤去半板，其他不写。
_BAND = (
    '..======....======..====.',
    '===....==..==....====..==',
    '=.......====......=a....=',
    '=......==..==...===.=.=.=',
    '===..w==....==.w=.=.===.=',
    '..=====......====.===.===',
)


def apply(A, low, ox=0, oz=0):
    def pos(x, y, z):
        i, j, k = z - oz, y - low, x - ox
        if not (0 <= i < A.shape[0] and 0 <= j < A.shape[1] and 0 <= k < A.shape[2]):
            raise ValueError(('方外观局部不足', x, y, z))
        return i, j, k

    def read(x, y, z):
        return int(A[pos(x, y, z)])

    edge = read(3756, 69, 658)
    turf = read(3752, 68, 660)
    stock = {'=': edge, 'w': read(3755, 69, 661), 'a': read(3768, 69, 660)}
    stone = read(3781, 69, 663)  # 东侧低石的下半板
    if len({0, turf, stone, *stock.values()}) != 6 or read(3766, 69, 658) != edge:
        raise ValueError('交带旧材已变')
    todo = []
    for v, row in enumerate(_BAND, 658):
        for u, ch in enumerate(row, 3752):
            old = read(u, 69, v)
            if ch == '.' and old != edge:
                continue
            new = stock.get(ch, 0)
            if old == new:
                continue
            if old not in (0, edge) or read(u, 68, v) != turf or read(u, 70, v):
                raise ValueError(('花带碰到旧物', u, v))
            todo.append((pos(u, 69, v), new))

    # 北墙外肩独低一格，保留岸石，取半级衔接。不开墙，不写水柱及涵顶。
    if (read(3809, 67, 579) != read(3782, 68, 663)
            or not all(read(x, 68, 579) for x in (3808, 3810))
            or any(read(3809, y, 579) for y in range(68, 72))
            or read(3809, 65, 579) == read(3806, 65, 579)):
        raise ValueError('东汊东肩地形已变')
    todo.append((pos(3809, 68, 579), stone))
    for key, value in todo:
        A[key] = value
    return len(todo)
