"""梵香楼上层。故宫资料859的分层陈设，楼身沿用含经堂西路发掘复原。
六间各九尊以三级木座和短柱表示大佛供位，明间作淡木一尊和三面挂幅。
只将旧塔的上层复制件改陈。尺寸、排列、挂幅颜色概括，不复原图像。
"""

TITLE = '梵香楼上层明间与六间佛供'
CASES = [('changchun', TITLE, 4150, z) for z in (1517, 1548)]
# 取原台心，不据九开间柱网另分墙。
BAYS = (1507, 1515, 1522, 1542, 1549, 1556)


def edits207():
    for c in BAYS:
        for dz in (-2, -1, 0, 1, 2):
            z = c + dz
            if not dz:
                for y, shade in ((80, 9230), (81, 9220), (82, 9230)):
                    yield 4148, y, z, 9227, shade
            elif abs(dz) == 1:
                # 佛格在屏上分两带示意，每带退半格，沿西留背。格数和开向推拟。
                for y in (81, 82):
                    yield 4148, y, z, 9227, 9955  # dark oak stairs, west bottom
            for x in (4149, 4150, 4151):
                mid = x == 4150 and dz == 0
                trunk = 2092 if c in (1515, 1542) else 2091
                old = (536, trunk if mid else 0, 10324 if mid else 10580,
                       11102 if mid else 0)
                if abs(dz) == 2:
                    if x == 4151:  # 原台前角灯座留在原格
                        continue
                    old = (0,) * 4
                level = 4151 - x
                # 后两列疏排，前列内收避原灯。短柱接座背，前列连低肩。
                figure = ((17275, 17311, 17299)[dz + 1] if x == 4151
                          else 17263 if not dz % 2 else 0)
                for j, before in enumerate(old):
                    after = 21 if j < level else figure if j == level else 0
                    if before != after:
                        yield x, 79 + j, z, before, after

    # 明间西面原屏，另两面在原柱列之内收回，不横断过道。
    for z in (1531, 1532, 1533):
        for y in (80, 81, 82):
            yield 4148, y, z, 9230, 9220 if z == 1532 else 9227
    for c, pad, core, tip in ((1527, 11060, 178, 11616),
                              (1532, 11102, 2091, 17262),
                              (1537, 13986, 2092, 12197)):
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if c == 1532 and dx == 1:
                for side in (1531, 1533):
                    yield 4151, 79, side, 0, 21
                    yield 4151, 80, side, 0, 11036
            if dx == dz == 0:
                old = (536, core, core, tip, 11102 if c == 1532 else 0)
            else:
                old = (pad, 0, 10578, 0, 0)
            if c != 1532:
                new = ((21, 9230, 9220, 9230, 0) if not dx else
                       (21, 9227, 9227, 9227, 0)) if not dz else (0,) * 5
            elif dz:
                new = (21, 17, 11036, 0, 0)
            elif dx:
                new = (21, 11036 if dx == 1 else 0, 0, 0, 0)
            else:
                new = (21, 17, 17, 17, 0)
            for j, (before, after) in enumerate(zip(old, new)):
                if before != after:
                    yield 4150 + dx, 79 + j, c + dz, before, after


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits207():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R207 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R207 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)
