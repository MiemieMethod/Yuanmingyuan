"""广育宫两配殿明间背墙。只接原墙的下碱、红面和瓦下浅带，不开后门。"""
CASES = [('fuhai', '广育宫两配殿', x, 1903) for x in (2804, 2852)]


def layout():
    cells = {}
    for x in (2797, 2859):
        for z in range(1899, 1908):
            if z in (1899, 1907):
                # 原后踏的两条立边穿到墙外，墙内台明不动。
                cells[x, 84, z] = 'smooth_stone', 'stone_bricks'
                cells[x, 85, z] = 'smooth_stone', 'red_terracotta'
            else:
                cells[x, 84, z] = 'red_terracotta', 'stone_bricks'
                cells[x, 90, z] = 'red_terracotta', 'cut_sandstone'
    return cells


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('广育宫配殿背墙旧态不符', x, y, z, before, int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)


def capture(A, low, lay62, book, resolve=None):
    # 冻结 lay62 只扫 Y60 至 87。追加本次两条记录中超出窗口的压沿，不改公共窗口。
    start = len(book)
    upper = {(x,y,z):int(A[z,y-low,x]) for x,y,z in layout() if y >= 88}
    count = lay62(CASES, lambda:apply(A, low, resolve=resolve))
    own = book[start:]
    assert len(own) == len(CASES)
    for (area,label,u,v),entry in zip(CASES, own):
        assert entry[:2] == [area,label] and len(entry[2]) == 11
        for (x,y,z),before in upper.items():
            if abs(x-u)<=15 and abs(z-v)<=15:
                after = int(A[z,y-low,x])
                assert before != after
                entry[2].append([x,y,z,before,after])
        entry[2].sort(key=lambda row: (row[2], row[1], row[0]))
    assert sum(len(entry[2]) for entry in own) == count
    return count
