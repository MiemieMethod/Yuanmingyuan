"""R206 北垣门外三间楼。仅补原有楼身的檐架、山枋托及梯井边梁。
三跨见样1704、1203及书00005462。构件和楼内布置属推拟，不另立额。
"""

CASES = [('north', '北垣门外三间楼', 2200, 515)]
_AXES = (2193, 2197, 2202, 2206)


def edits206():
    # 北面四根出头梁原在。三跨补托檐横材，留明间坐板和两旁挑槛。
    for x in range(2193, 2207):
        if x not in _AXES:
            yield x, 81, 512, 0, 148  # dark_oak_log x
        # 南面依原柱头向墙里出挑一格，止于瓦下，不落到墙上。
        if x in _AXES:
            yield x, 80, 518, 0, 7667  # spruce_stairs north top
            yield x, 81, 518, 0, 164   # stripped_spruce_log z
        else:
            yield x, 81, 518, 0, 148
    # 东山檐尖比柱线多出一格，顺原收山补承木，接两端出头。
    for z in range(512, 519):
        yield 2207, 81, z, 0, 150     # dark_oak_log z
    # 东西下层山面过道两肩，以倒置半阶表示托木，正中全高通过。
    for x in (2193, 2206):
        yield x, 72, 514, 0, 9905     # dark_oak_stairs north top
        yield x, 72, 516, 0, 9925     # dark_oak_stairs south top
    # 折入梯口后，梯背承板于北沿。不可将横材续进梯道净空。
    for x in range(2198, 2202):
        yield x, 74, 515, 0, 148


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits206():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R206 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R206 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)
