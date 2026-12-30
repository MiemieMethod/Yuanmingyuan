"""R201 仅东套殿与其北平台。咸丰新增油饰有记，枋位、压边和画带分格为概括。"""


def apply(A, low, ox=0, oz=0, sid=None, *, north=None):
    """north=True 北平台，False 南间及其门扇。省略时整组验完再写。"""
    if sid is None:
        from blockstates import sid
    if not (ox <= 1324 and ox + A.shape[2] > 1332 and
            oz <= 2015 and oz + A.shape[0] > 2034 and
            low <= 70 and low + A.shape[1] > 77):
        raise ValueError("R201 缺东套殿局部实格")
    todo = {}

    def put(x, y, z, old, state):
        key = (z - oz, y - low, x - ox)
        v = int(A[key])
        if v == sid(state):
            return
        if v != sid(old) or key in todo:
            raise ValueError(("R201 原位有异", x, y, z, v, old))
        todo[key] = sid(state)

    head = "stripped_warped_stem[axis=x]"
    if north is not False:
        # 北窗下原木地板直露至台侧，沿两端原石口收齐。上压石保留。
        for x in range(1325, 1332):
            put(x, 70, 2016, "spruce_planks", "smooth_stone")
            put(x, 76, 2016, "stone_bricks", head)
        # 照北面图低平檐分带，半层外挑贴满枋上半面，止于清晖堂西山。
        for x in range(1324, 1333):
            put(x, 76, 2015, "air", "smooth_stone_slab[type=top,waterlogged=false]")
    if north is not True:
        # 南窗下止于山墙之间，保留南巷原宽，既有门口柱石不改。
        for x in range(1325, 1332):
            put(x, 70, 2034, "spruce_planks", "smooth_stone")
            put(x, 76, 2034, "warped_planks", head)
        # 门内收扇上带与既有下带同向，用竹节形代斑竹绘饰，非竹构门。
        for x in (1325, 1331):
            put(x, 75, 2027, "warped_planks", "bamboo_block[axis=x]")
        for x in (1326, 1330):
            put(x, 75, 2024, "stripped_warped_stem[axis=z]", "bamboo_block[axis=z]")
    for key, state in todo.items():
        A[key] = state
    return len(todo)
