"""含晖园夹墙狭水的两个朝东弯头。绝对坐标，接在分区、界墙、连接修正之后。
只改成品体素，不进入造地、植树和通用判水逻辑。勿用在环翠门东溪。
"""
# 每列为 x、北沿 z、南沿 z，含两端。两沟均由西向东列出，未认定水流方向。
GATES = (
    ("东北", 2194, 2699, (
        (2176, 2698, 2705), (2179, 2696, 2704), (2182, 2696, 2703),
        (2186, 2696, 2702), (2188, 2697, 2701), (2200, 2697, 2701),
        (2201, 2695, 2701), (2202, 2693, 2700), (2203, 2690, 2699),
        (2204, 2688, 2698), (2206, 2686, 2696), (2208, 2685, 2693),
        (2210, 2684, 2691))),
    ("东南", 2192, 2838, (
        (2174, 2828, 2836), (2177, 2830, 2837), (2180, 2832, 2839),
        (2183, 2834, 2840), (2186, 2836, 2840), (2198, 2836, 2840),
        (2200, 2836, 2843), (2202, 2837, 2846), (2204, 2838, 2849),
        (2206, 2840, 2850), (2209, 2841, 2849), (2212, 2843, 2848))),
)
# 只允许开挖 studyH 局部已见的土、石、水底和矮植被。未知状态整批拒写。
_SOIL58 = frozenset((0, 1, 6, 9, 10, 11, 14, 112, 118, 2005, 2006, 2353,
                     5798, 20940, 22388))
_NEIGHBORS = ((0, 1), (0, -1), (1, 0), (-1, 0))


def _run(points):
    out = set()
    for (x, n, s), (u, a, b) in zip(points, points[1:]):
        for j in range(x, u + 1):
            r = (j - x) / (u - x)
            lo, hi = round(n + (a - n) * r), round(s + (b - s) * r)
            out.update((j, z) for z in range(lo, hi + 1))
    return out


def _banks142(A, low, ox, oz, blocks, edits):
    """沿用两道过墙水口，只在东侧接原岸。与开孔共用一个待写表。"""
    sid = blocks.sid
    earth, turf, moss = map(sid, ("dirt", "grass_block", "moss_block"))
    rock, stone, tuff = map(sid, ("andesite", "stone", "tuff"))
    air, water = blocks.AIR, blocks.WATER

    def get(x, y, z):
        return edits.get((x, y, z), int(A[z - oz, y - low, x - ox]))

    # 样097-2、绮春园总平面图和书00005462：门南的北岸斜收向西南，
    # 不留原水面与开口接合处的朝北尖角。各列第一格水，北起；不收两层深水。
    rim = (2690, 2688, 2685, 2683, 2681, 2680, 2679, 2678, 2677,
           2676, 2676, 2675, 2675, 2674, 2674, 2674, 2673, 2673, 2673)
    for x, stop in enumerate(rim, 2203):
        if get(x, 65, stop) != water:
            raise ValueError(("含晖北河水头已移", x, stop))
        for z in range(2671, stop):
            if get(x, 65, z) != water:
                continue
            if (get(x, 64, z) in (air, water) or get(x, 66, z) != air
                    or get(x, 67, z) != air or (x, 65, z) in edits):
                raise ValueError(("含晖北河浅滩已改", x, z))
            edge = z == stop - 1 or (x < 2221 and z >= rim[x - 2202])
            edits[x, 65, z] = rock if edge else earth
            edits[x, 66, z] = (moss, rock, turf, turf, turf, moss)[(x + z * 2) % 6] if edge else turf

    # 招凉榭池角的两条肩线。退去切沟时突露的四格高岸顶，石脚仍在，原冈不削平。
    for x, z in ((2202, 2836), (2203, 2837), (2204, 2837), (2205, 2838),
                 (2198, 2841), (2198, 2842), (2199, 2843), (2200, 2844)):
        if (get(x, 69, z) not in (turf, rock, stone) or get(x, 68, z) not in (rock, stone, tuff)
                or get(x, 70, z) != air or not any(get(x + i, 65, z + j) == water
                                                   for i, j in _NEIGHBORS)):
            raise ValueError(("含晖南口岸肩已改", x, z))
        edits[x, 69, z] = air

    # 斜角只降半级。两岸露石搭向岸后的草坡，不让退下的窄肩变成孤格。
    for x, z in ((2202, 2835), (2203, 2836), (2205, 2837), (2198, 2843), (2199, 2844)):
        if get(x, 69, z) != turf or get(x, 68, z) != earth or get(x, 70, z) != air:
            raise ValueError(("含晖南口坡面已改", x, z))
        edits[x, 69, z] = sid("andesite_slab")


def apply(A, low, ox=0, oz=0, blocks=None):
    """A[z-oz, y-low, x-ox]。可用裁窗复核。两端先共同验址再一次提交。"""
    if blocks is None:
        import blockstates as blocks
    if not (ox <= 2160 and oz <= 2670 and ox + A.shape[2] > 2221
            and oz + A.shape[0] > 2860 and low <= 62 and low + A.shape[1] > 76):
        raise ValueError("含晖园东向两水口裁窗不足")
    water, air = blocks.WATER, blocks.AIR
    sid = blocks.sid
    brick, fine, rock = map(sid, ("stone_bricks", "polished_andesite", "andesite"))
    light, board = sid("smooth_stone"), sid("dark_oak_planks")
    post, beam = sid("stripped_dark_oak_log"), sid("dark_oak_log[axis=z]")
    lip = sid("smooth_stone_slab")
    stone, tuff = sid("stone"), sid("tuff")
    crown = (brick, sid("polished_deepslate"), sid("deepslate_brick_slab"))
    edits = {}
    counts = {}

    def old(x, y, z):
        return int(A[z - oz, y - low, x - ox])

    def put(x, y, z, value):
        before = old(x, y, z)
        if before == value:
            return
        if before not in _SOIL58 or y > 70 or y < 63 or (x, y, z) in edits:
            raise ValueError(("含晖水口原状有异", x, y, z, before))
        edits[x, y, z] = value

    for label, cx, cz, points in GATES:
        for j in range(-6, 7):
            if (tuple(old(cx, y, cz + j) for y in (74, 75, 76)) != crown
                    or old(cx, 68, cz + j) != brick or old(cx, 69, cz + j) != fine):
                raise ValueError(("含晖夹墙位置或墙帽有异", label, j))
        for x, n, s in (points[0], points[-1]):
            z = (n + s) // 2
            if old(x, 65, z) != water or old(x, 66, z) != air:
                raise ValueError(("接水处已改", x, z))
        from habitat60 import delta_beds
        sediment = delta_beds(cx,cz,sid)
        run = _run(points)
        cut = {(x, z) for x, z in run if old(x, 65, z) != water}
        if not all((cx, cz + j) in cut for j in range(-2, 3)):
            raise ValueError(("墙下非原封土，勿重复开孔", label))
        edge = {(x + i, z + j) for x, z in cut for i, j in _NEIGHBORS}
        edge = {p for p in edge - run if old(p[0], 65, p[1]) != water}
        for x, z in sorted(run):
            d, k = abs(x - cx), abs(z - cz)
            # 旧深水不填。衔接处只在浅滩下沉一格，接入两格深的平底。
            if old(x, 64, z) != water:
                put(x, 63, z, fine if d <= 4 else sediment(x,z))
                put(x, 64, z, water)
            put(x, 65, z, water)
            if d <= 4:
                # 保留墙基顶砖及以上全部。门槽两旁各覆三格通道，外一格石沿。
                if d == 0:
                    put(x, 66, z, board)
                    put(x, 67, z, beam)
                else:
                    put(x, 66, z, rock if k == 2 and d in (1, 4) else air)
                    put(x, 67, z, fine if k == 2 else beam if d == 1 else air)
                    put(x, 68, z, light if d == 4 else (rock if d == 2 else fine))
                    if d == 4:
                        put(x, 69, z, lip)
            elif (x, z) in cut:
                for y in range(66, 71):
                    put(x, y, z, air)
        # 石闸墩与木槽入底。向两端收成随原岸标高的石脚，不封相邻明水。
        for x, z in sorted(edge):
            d = abs(x - cx)
            if d <= 4:
                for y in range(63, 69):
                    m = brick if y < 68 else (light if d == 4 else fine)
                    if d == 0:
                        m = fine if y == 63 else post if y < 68 else brick
                    elif d in (1, 4) and 64 <= y <= 67:
                        m = fine if y in (64, 67) else rock
                    put(x, y, z, m)
                if d == 4:
                    put(x, 69, z, rock)
                    put(x, 70, z, lip)
            else:
                h = max(y for y in range(65, 70) if old(x, y, z) not in (air, 2005, 2006))
                for y in range(63, h + 1):
                    if y == h and d > 7 and h >= 67:
                        continue
                    put(x, y, z, (rock, stone, tuff, stone)[(x // 2 + y + z // 2) % 4])
                if d <= 7 and old(x, h + 1, z) in (2005, 2006):
                    put(x, h + 1, z, air)
        counts[label] = len(cut)
    _banks142(A, low, ox, oz, blocks, edits)
    for (x, y, z), value in edits.items():
        A[z - oz, y - low, x - ox] = value
    return counts
