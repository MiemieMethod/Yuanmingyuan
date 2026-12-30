"""后天不老西山内折补齐两行干面。仅在合成末段调用，坐标为 studyP。"""


def blocks():
    # 图118和书00003892均见西、南两边。材色随南邻石面推配，不封北口。
    for z in (2336, 2337):
        for x in (1778, 1779):
            yield x, 68, z, 9, 6  # grass_block[snowy=false] -> andesite


def apply(A, low, ox=0, oz=0):
    """只替换墙与石台之间的草面。墙头、旧石面或足下支承改变则整组停止。"""
    def index(x, y, z):
        p = z-oz, y-low, x-ox
        if any(k < 0 or k >= n for k, n in zip(p, A.shape)):
            raise ValueError(('houtian192 window', x, y, z))
        return p

    def require(x, y, z, expected):
        value = int(A[index(x, y, z)])
        if value != expected:
            raise ValueError(('houtian192 interface', x, y, z, value, expected))

    for z in (2336, 2337):
        require(1777, 69, z, 6538)
        require(1780, 69, z, 11165)
    for x in (1778, 1779):
        require(x, 68, 2338, 6)
        require(x, 69, 2335, 0)
    edits = []
    for x, y, z, src, dst in blocks():
        require(x, y-1, z, 10)
        require(x, y+1, z, 0)
        require(x, y+2, z, 0)
        p = index(x, y, z)
        if A[p] != dst:
            require(x, y, z, src)
            edits.append((p, dst))
    for p, dst in edits:
        A[p] = dst
    return len(edits)
