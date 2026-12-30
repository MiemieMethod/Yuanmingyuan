"""R193 天然图画竹庭东偏院。只在合成末段接回北房东山外墨界。
故宫书00004844北上，取旧墨折线，不追向东伸入水侧的朱框。
窄带不补屋顶或穿门。原东夹巷、南端横墙和水岸不变。
"""


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    if not (ox <= 1700 and ox + A.shape[2] > 1704 and oz <= 1704
            and oz + A.shape[0] > 1712 and low <= 68 and low + A.shape[1] > 73):
        raise ValueError("R193 东山外校验窗不足")

    def read(x, y, z):
        return int(A[z - oz, y - low, x - ox])

    # 东北山柱和原夹巷的北端横墙。墙帽接山檐的旧半瓦，不拆原件。
    profile = [sid(n) for n in ("stone_bricks", "white_terracotta", "white_terracotta",
                               "deepslate_tiles", "deepslate_tile_slab[type=bottom,waterlogged=false]")]
    if [read(1703, y, 1712) for y in range(69, 74)] != profile:
        raise ValueError("R193 南折角有变")
    if read(1700, 71, 1704) != sid("stripped_spruce_log[axis=y]"):
        raise ValueError("R193 北房东北山柱有变")
    footing = {sid(n) for n in ("grass_block", "coarse_dirt", "gravel")}
    new = []
    run = [(1701,1704), (1702,1704)] + [(1703,z) for z in range(1704,1712)]
    for x,z in run:
        if read(x,68,z) not in footing or any(read(1704,y,z) for y in (69,70)):
            raise ValueError(("R193 墙基或岸肩变化", x, z))
        for y, val in enumerate(profile, 69):
            old = read(x,y,z)
            if old == val:
                continue
            if old != sid("air"):
                raise ValueError(("R193 墙位有占用", x, y, z, old))
            new.append((x,y,z,val))
    for x,y,z,val in new:
        A[z - oz, y - low, x - ox] = val
    return len(new)
