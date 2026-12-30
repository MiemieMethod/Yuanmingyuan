"""东山腰方亭。园方926 §4.1 只证台心夯土痕迹和三面围石。"""
NAME = '东山腰方亭'
CASES = [('fuhai', NAME, 3248, 1088)]
ROCK = dict(a='andesite', c='cobblestone', t='tuff', s='stone')


def layout():
    # 西侧坡下仅见散砖石，不从遗址残缺推回第四面。保留原封顶、柱脚和阶下承托。
    edits = {}
    for x in range(3246, 3251):
        for z in range(1086, 1091):
            for y in (69, 70):
                edits[x,y,z] = 'andesite', 'packed_mud'
    # 角部归南北两面。字母为块面错缝的视觉近似，不作石种鉴定。
    for z, lower, upper in ((1083, 'tcsaaaatstc', 'saasaaaacst'),
                            (1093, 'sctaaaaacss', 'aatsaaascaa')):
        for i, pair in enumerate(zip(lower, upper)):
            x = 3243+i
            if 3247 <= x <= 3249:
                continue
            if pair[0] != 'a':
                edits[x,70,z] = 'andesite', ROCK[pair[0]]
            edits[x,71,z] = 'stone_bricks', ROCK[pair[1]]
    for z, pair in enumerate(zip('acstsacat', 'ssaatassa'), 1084):
        if pair[0] != 'a':
            edits[3253,70,z] = 'andesite', ROCK[pair[0]]
        edits[3253,71,z] = 'stone_bricks', ROCK[pair[1]]
    return edits


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('东山腰方亭旧态不符',x,y,z,before,int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)
