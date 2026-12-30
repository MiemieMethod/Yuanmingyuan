"""R202 丰乐轩。只在 lay62 尾段补廊背双窗、北肘及短接枋。"""


def cases():
    # 两个采集窗 X1375..1405 与 X1406..1436 互不重叠。
    return [('west', '丰乐轩', 1390, 976),
            ('west', '丰乐轩长洲三间房与北折廊', 1421, 967)]


def blocks():
    # 绢本树后露二曲边格眼，保留临庭前排挂落。曲边仅以两翼下探表示。
    stone, plaster, lattice = 6538, 9216, 11599
    heads = {1396:11455, 1397:11058, 1398:11440, 1400:11455,
             1401:11058, 1402:11440, 1404:11439, 1405:11439}
    for x, head in heads.items():
        yield x, 70, 975, 22, stone
        yield x, 71, 975, 0, lattice if x in (1396, 1398, 1400, 1402) else plaster
        yield x, 72, 975, 0, lattice if x < 1403 else plaster
        yield x, 73, 975, head, plaster

    # 北肘背墙止于横廊后柱。面水一边续槛和挂落，不封横廊口。
    pier = (11165, 184, 184, 10324)
    for z in range(968, 975):
        for y, block in enumerate(pier if z in (968, 971) else
                                  (stone, plaster, plaster, plaster), 70):
            yield 1406, y, z, 0, block
    for z in (969, 970, 972, 973, 974, 976, 977, 978):
        for y, block in ((70, 22), (71, 11636), (73, 11444)):
            yield 1410, y, z, 0, block
    for y, block in enumerate(pier, 70):
        yield 1410, y, 971, 0, block
    for x in range(1407, 1410):
        yield x, 74, 971, 0, 148

    # 后屋和北折廊之间原有连续顶，两格短枋沿既有柱线相承。
    for x in (1413, 1419, 1423):
        for z in (962, 963):
            yield x, 74, z, 0, 150


def apply(A, low, ox=0, oz=0):
    if (ox > 1396 or oz > 962 or low > 70 or ox+A.shape[2] <= 1423
            or oz+A.shape[0] <= 978 or low+A.shape[1] <= 74):
        raise ValueError('zhou202 bounds')
    pending = {}
    for x, y, z, old, new in blocks():
        key = z-oz, y-low, x-ox
        actual = int(A[key])
        if actual == new:
            continue
        if actual != old or key in pending:
            raise ValueError(('zhou202 conflict', x, y, z, actual, old))
        pending[key] = new
    for key, value in pending.items():
        A[key] = value
    return len(pending)
