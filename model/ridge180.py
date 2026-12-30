"""G313 春和镇排房东段。依据书00005462与样1203的回凹山脚、
东山北收的短线，顺试装本有的土肩和砾石做局部坡脚。无地门、无过墙水。
"""
# X2256..2288，Z 逐行向南，数值为草面相对脚高 69 的增量。
# 限于南坡下部。山脊、树下、墙身、九间柱网及西折墙小屋不动。
_OLD = (
    "112223445544555555566666666655444",  # 1977
    "011223344444455555556655655544443",  # 1978
    "011122333333344444555555555443333",  # 1979
    "001112223223334444455544444433222",  # 1980
    "000001111212233333444443333322122",  # 1981
    "000000000111122222333322222111111",  # 1982
    "000000000000011111122211111000011",  # 1983
)
_FOOT = (
    "112223334444555555566666666655444",  # 1977
    "011112223334444444556655655554443",  # 1978
    "000001112233333333445544544443333",  # 1979
    "000000011122222223334433433332222",  # 1980
    "000000000011111122223322322222222",  # 1981
    "000000000000000011112211211111111",  # 1982
    "000000000000000000001111111000011",  # 1983
)


def _shoulders185(put):
    """春和镇东院背坡入折墙，附构东帮接南岗。只接现有土石，不改墙瓦、旧阶和巷路。"""
    grass = 'grass_block[snowy=false]'
    # Z1955 墙北，原 X2226 连续四列高出草脚 2、3、3、4。留石芯，坡肩向西收尖。
    # 高度用半格表示，底部标高为 69。低处以零星露石过渡，不将土面铺成路。
    for z, row in enumerate(((0, 0, 1, 2), (0, 2, 3, 4),
                             (1, 2, 3, 5), (0, 2, 4, 6)), 1951):
        for x, half in enumerate(row, 2222):
            if not half:
                continue
            full, lip = divmod(half, 2)
            stone = (x, z) == (2225, 1952)
            put(x, 68, z, grass, 'tuff' if lip or stone else 'dirt')
            for h in range(1, full+1):
                surface = 'andesite' if stone else grass
                sub = 'tuff' if stone or lip else 'dirt'
                put(x, 68+h, z, 'air', surface if h == full and not lip else sub)
            if lip:
                put(x, 69+full, z, 'air', 'andesite_slab')

    # 西墙内侧小框东帮。坡脚止于原铺地北沿，南敞口及三股四级均保持原状。
    for z, y, top in ((1977, 69, grass), (1978, 69, 'andesite_slab'),
                      (1979, 68, 'andesite'), (1980, 68, 'andesite_slab')):
        put(2236, y, z, grass, 'dirt' if z == 1977 else 'tuff')
        put(2236, y+1, z, 'air', top)
    put(2237, 68, 1978, grass, 'dirt')
    put(2237, 69, 1978, 'air', grass)


def plan():
    cells = {}
    grass = 'grass_block[snowy=false]'

    def put(x, y, z, old, new):
        if old != new:
            assert (x, y, z) not in cells
            cells[x, y, z] = old, new

    # 保留局部土层中的旧石脉。随坡降顶，青石露头变小，不将整片山脚砌墙。
    rock = {(2264, 1980), (2274, 1982), (2275, 1983), (2276, 1983),
            (2277, 1983), (2278, 1981), (2283, 1981)}
    # 两处原石尖落低，仍在前沿留半露面。
    lip = {(2264, 1981), (2274, 1983), (2275, 1983)}
    for z, (before, after) in enumerate(zip(_OLD, _FOOT), 1977):
        assert len(before) == len(after) == 33
        for x, (a, b) in enumerate(zip(before, after), 2256):
            if a == b:
                continue
            a, b = int(a), int(b)
            stony = (x, z) in rock
            cap = 'andesite' if stony and (x, z) != (2277, 1983) else grass
            sub = 'tuff' if stony else 'dirt'

            def layer(h, j):
                return 'air' if j > h else cap if j == h else sub

            for j in range(1, max(a, b)+1):
                new = 'andesite_slab' if (x, z) in lip and j == 1 else layer(b, j)
                put(x, 68+j, z, layer(a, j), new)
            if (x, z) in lip:
                put(x, 68, z, grass, 'tuff')

    # 小墙压脚在原滴水以内。沿地势由土中整石到外露半级，
    # 墙内南端与北檐基相靠，墙外收在山面，不穿墙另辟地门。
    for x, first, last in ((2288, 1983, 1986), (2290, 1984, 1988)):
        for z in range(first, last+1):
            put(x, 68, z, grass, 'stone_bricks')
            put(x, 69, z, grass if z == first else 'air',
                'andesite' if z == first else 'andesite_slab')
    _shoulders185(put)
    return cells


def apply(A, low, book=None, ox=0, oz=0):
    from blockstates import sid, string
    if not (ox <= 2222 and oz <= 1951 and ox + A.shape[2] > 2290 and oz + A.shape[0] > 1988):
        raise ValueError("春和镇东墙南岗取区不足")
    changed = []
    for (x, y, z), (expected, material) in plan().items():
        old = int(A[z-oz, y-low, x-ox])
        new = int(sid(material))
        if old == new:
            continue
        if old != sid(expected):
            raise ValueError(('春和镇南岗或东墙状态改变', x, y, z, string(old)))
        changed.append([x, y, z, old, new])
    for x, y, z, _, new in changed:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changed)
    return len(changed)
