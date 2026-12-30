"""福园两所，样017-1-2、样1203。沿既有山墙与归并后的高低墙线补接檐。
图定墙房关系，交檐处的瓦垫、压顶按实格推配。砖腿门和夹道均不改口。
"""


def blocks():
    # 外排六长六短。每山南北两端各压一石，剔除首短排西北和末排南侧的三个原木托。
    centers = (2298, 2316, 2334, 2351, 2366, 2381, 2399, 2416, 2432, 2447, 2462, 2476)
    for z in centers:
        west = 2051 if z <= 2381 else 2059
        for x in (west, 2073):
            for end in (z - 5, z + 5):
                if (x, end) not in ((2059, 2394), (2059, 2481), (2073, 2481)):
                    yield x, 73, end, 23358, 23274

    # 北端两间的东山、巷口靠西和两所北横界。内侧两道短折墙南北错十格。
    for x, z in ((2073, 2281), (2073, 2289), (2044, 2280),
                 (1878, 2310), (2042, 2310),
                 (1967, 2326), (1967, 2328), (1953, 2336), (1953, 2338)):
        yield x, 73, z, 23358, 23274

    # 高垣转折处沿墙心补脊，侧披仍半格。东南门南墩外不向直巷伸墙。
    for x, z in ((2043, 2280), (1877, 2480), (2042, 2481)):
        yield x, 74, z, 23358, 23274


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('lanes183 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('lanes183 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
