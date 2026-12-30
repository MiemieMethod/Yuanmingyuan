"""远瀛观北折渠。仅收接原石肩与湿床，不动盖下、明水轮廓和岸上。
坡长、床深与石种均为模型接岸推拟。供 culvert145 之后调用。
"""

# X、深水带北缘和南缘（含端点）。仍按原浅滩颗粒下移一格。
# 盖板内 X4201..4207 不入表。两边顺各自旧槽接入，非实测断面。
_BED = (
    (4196, 489, 492),
    (4197, 489, 493),
    (4198, 488, 493),
    (4199, 488, 494),
    (4200, 487, 495),
    (4208, 487, 495),
    (4209, 488, 494),
    (4210, 489, 494),
    (4211, 489, 493),
)

# 各翼从临口向外收短。只给现有石面下方的干土侧面接石。
_TOES = (
    (486, 4200, -1, 'AATS', 'SA'),
    (486, 4208, 1, 'ASTA', 'TA'),
    (496, 4200, -1, 'STA', 'AS'),
    (496, 4208, 1, 'TAS', 'SA'),
)


def apply(A, low, ox=0, oz=0, book=None):
    """A 为 z,y,x 数组。校核完整后一次写入，返回变化数。"""
    from blockstates import NAME, WATER, sid

    if not (ox <= 4196 and ox + A.shape[2] > 4211
            and oz <= 485 and oz + A.shape[0] > 497
            and low <= 63 and low + A.shape[1] > 68):
        raise ValueError('未覆盖北渠原石盖及两端')
    rock = {'A': 'andesite', 'S': 'stone', 'T': 'tuff'}
    plan = {}

    def here(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def require(x, y, z, allowed):
        name = NAME[here(x, y, z)]
        if name not in allowed:
            raise ValueError(('北渠原位变化', x, y, z, name))
        return name

    for x in range(4201, 4208):
        for z in (485, 497):
            require(x, 65, z, {'stone_bricks'})
        for z in range(486, 497):
            require(x, 64, z, {'water'})
            require(x, 65, z, {'water'})
            require(x, 66, z, {'air'})
            require(x, 68, z, {'andesite', 'polished_andesite', 'smooth_stone'})

    natural = {'stone', 'andesite', 'gravel', 'dirt', 'sand', 'clay'}
    for x, north, south in _BED:
        for z in range(north, south+1):
            require(x, 65, z, {'water'})
            require(x, 63, z, natural)
            if here(x, 64, z) == WATER:
                continue
            require(x, 64, z, natural)
            require(x, 63, z, {'dirt'})
            if here(x, 63, z) != here(x, 64, z):
                plan[x, 63, z] = here(x, 64, z)
            plan[x, 64, z] = WATER

    for z, end, direction, face, foot in _TOES:
        for y, seq in ((65, face), (64, foot)):
            for i, ch in enumerate(seq):
                x = end + direction*i
                require(x, 66, z, rock.values())
                require(x, 65, z + (1 if z == 486 else -1), {'water'})
                if require(x, y, z, {'dirt', rock[ch]}) == 'dirt':
                    plan[x, y, z] = sid(rock[ch])

    for (x, y, z), state in plan.items():
        A[z-oz, y-low, x-ox] = state
        if book is not None:
            book.append([x, y, z, int(state)])
    return len(plan)
