"""九洲慎德堂西梢仙楼东缝及性存斋四侧隔。限 studyP 的合成后状态。
样008-18、010-3 定分隔关系。随既有层板、槛和窗料接实，不加匾或器物。
"""
SPRUCE_Z = 164               # stripped_spruce_log[axis=z]
SASH = 18526                 # warped_planks，沿旧青槛
PAPER_NS = 9251              # white_stained_glass_pane，两端相接


def edits196():
    # 仙楼两层之间，留原四个实节点，只收层板边残留的薄片与门上空缝。
    for mid in (2046, 2050, 2054):
        for z in range(mid - 1, mid + 2):
            yield 1212, 74, z, (0 if mid == 2050 else 9250), SPRUCE_Z

    # 四隔各两面，旧栅与纸芯各自向外，改作顺槛的短梃并让纸芯接梃。
    # 侧门及两边活扇 Z2037..2039、窗下原槛和上枋均不占。
    for x in (1161, 1168, 1176, 1183):
        for y in range(72, 75):
            yield x, y, 2034, 9255, PAPER_NS
            yield x, y, 2035, 11612, SASH
            yield x, y, 2041, 11608, SASH
            yield x, y, 2042, 9259, PAPER_NS


def apply(A, low, ox=0, oz=0):
    """先验全部锚格，错版即退。局部复验可传窗口原点。"""
    pending = {}
    for x, y, z, old, new in edits196():
        key = z - oz, y - low, x - ox
        if key in pending or not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('R196 window', x, y, z))
        state = int(A[key])
        if state != old:
            raise ValueError(('R196 anchor', x, y, z, state, old))
        pending[key] = new
    for key, new in pending.items():
        A[key] = new
    return len(pending)
