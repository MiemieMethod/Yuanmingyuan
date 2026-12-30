"""两峰插云亭。只在装配末段使用，保留台阶、栏座、南额和露明穿枋。"""

CASES = [('north', '两峰插云亭', 2664, 720)]
TIE = 'dark_oak_slab[type=top,waterlogged=false]'
POST = 'stripped_mangrove_log[axis=y]'
CAP = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
WOOD = 'dark_oak_planks'


def bar(directions):
    return 'dark_oak_fence[east={},north={},south={},waterlogged=false,west={}]'.format(
        *(str(d in directions).lower() for d in 'ensw'))


def layout():
    result = {}
    for axis in ('x', 'z'):
        along = 'ew' if axis == 'x' else 'sn'
        for side in (-1, 1):
            def at(i, y, r):
                u, v = (i, side*r) if axis == 'x' else (side*r, i)
                return 2664+u, y, 720+v

            # 下檐挂落两头有上半倒牙，原中段栅只接一头或全悬。南面正中留额下空口。
            for i in (-5, -4, 0, 4, 5):
                if i == 0 and side == 1 and axis == 'x':
                    continue
                d = along[0] if i in (-5, 4) else along[1] if i else ''
                result[at(i, 87, 7)] = bar(d), TIE
            # 下檐瓦面与上格之间的浅色下槛。四道角脊和穿枋端都保留。
            for i in range(-3, 4):
                if axis == 'z' and i == 0:
                    continue
                result[at(i, 93, 4)] = 'deepslate_tiles', 'stripped_spruce_log[axis='+axis+']'
            # 下檐之上分三段。南北面透心，东西面中段收原穿枋端。
            for i in range(-4, 5):
                if axis == 'z' and abs(i) in (0, 4):
                    continue
                before = bar(along) if i % 2 else WOOD
                after = POST if abs(i) in (1, 4) else bar(along)
                if before != after:
                    result[at(i, 94, 4)] = before, after
    # 南望旧影及绢画均见细颈上方出挑的扁盖，沿用原窄颈与脊座。
    result[2664, 102, 720] = 'air', CAP
    return result


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x, y, z), (before, after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('两峰插云亭旧态不符', x, y, z, before, int(A[idx])))
        pending.append((idx, resolve(after)))
    for idx, new in pending:
        A[idx] = new
    return len(pending)


def place(A, low, lay62, fresh62, resolve=None):
    # 冻结 lay62 的 Y 上界为 88（不含）。上部差分只补入同一物件，不放宽公共窗口。
    high = [(x, y, z, int(A[z,y-low,x])) for x, y, z in layout() if y >= 88]
    start = len(fresh62)
    n = lay62(CASES, lambda: apply(A, low, resolve=resolve))
    assert len(fresh62) == start+1 and fresh62[-1][:2] == list(CASES[0][:2])
    rows = fresh62[-1][2]
    rows.extend([x,y,z,old,int(A[z,y-low,x])] for x,y,z,old in high)
    rows.sort(key=lambda r: (r[2], r[1], r[0]))
    assert len(rows) == n and all(v != w for x,y,z,v,w in rows)
    return n
