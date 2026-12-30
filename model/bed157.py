"""上下天光、坦坦荡荡遗桩与两座石级码头。仅替换湿床桩头及石阶浸水面。
位置属旧图套合示意，桩痕不出床，不接桥面。不动十字亭天然石岸。
"""

# X、Z、床面方块 Y、studyK 旧材。取曲桥两沿与西亭南侧的水下交集。
_WINGS = (
    (1208, 1670, 64, 'clay'),
    (1200, 1670, 64, 'gravel'),
    (1192, 1670, 64, 'dirt'),
    (1192, 1674, 63, 'clay'),
    (1184, 1674, 63, 'stone'),
    (1178, 1673, 64, 'dirt'),
    (1178, 1677, 63, 'gravel'),
    (1165, 1673, 63, 'gravel'),
    (1169, 1673, 64, 'clay'),
    (1240, 1666, 64, 'clay'),
    (1240, 1670, 64, 'clay'),
    (1248, 1670, 64, 'clay'),
    (1256, 1674, 64, 'clay'),
)
# 鱼池东北台仅示断列，砂下垫层保留。
_STAGE = ((1033, 1845), (1036, 1845), (1039, 1845), (1034, 1849), (1037, 1850), (1040, 1850))


def apply(A, low, ox=0, oz=0, sid=None, book=None):
    """整窗或局部裁块均按世界坐标比对。任一处校验失败不写入。"""
    from blockstates import NAME

    if sid is None:
        from blockstates import sid
    if not (
        ox <= 800
        and oz <= 1614
        and ox + A.shape[2] > 1257
        and oz + A.shape[0] > 1851
        and low <= 61
        and low + A.shape[1] > 65
    ):
        raise ValueError("后湖水下校核窗口不足")

    def get(x, y, z):
        return int(A[z - oz, y - low, x - ox])

    def material(x, y, z):
        return NAME[get(x, y, z)]

    todo = {}

    def replace(x, y, z, source, mat):
        k = int(sid(mat))
        if get(x, y, z) == k:
            return
        if material(x, y, z) != source:
            raise ValueError(('后湖底材有异', x, y, z, material(x, y, z), source))
        todo[x, y, z] = k

    # 仅在实床向上的一面露端纹，径、材色及截高不作实测值。
    for x, z, y, source in (*_WINGS, *((x, z, 62, 'sand') for x, z in _STAGE)):
        # R199 西折仅此列临深坎。原黏土不露桩侧，端纹随桩下卧一格。
        # 在首次生成时直接登记下卧桩，避免末段再改造成底册沿用旧高程。
        if (x, z) == (1169, 1673):
            if (material(x, y - 2, z) != 'dirt' or material(x, y + 1, z) != 'water'
                    or material(x, y, z + 1) != 'water'
                    or any(material(x + i, y - 1, z + j) in ('water', 'air')
                           for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))):
                raise ValueError(('西折床坡有异', x, y, z))
            replace(x, y, z, 'spruce_log[axis=y]', source)
            replace(x, y - 1, z, 'dirt', 'spruce_log[axis=y]')
            continue
        foot = 'sandstone' if y == 62 else 'dirt'
        if material(x, y - 1, z) != foot or any(material(x, j, z) != 'water' for j in range(y + 1, 66)):
            raise ValueError(('桩痕不在湿床', x, y, z))
        replace(x, y, z, source, 'spruce_log[axis=y]')

    def face(x, y, z, mat):
        if not any(material(x + i, y, z + j) == 'water' for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            raise ValueError(('码头不临水', x, y, z))
        replace(x, y, z, 'stone_bricks', mat)

    # G190。延续 _heaven_water_steps 的两皮趾石，只收缺下的五至七档和中列。
    for x in (1219, 1229):
        for j in (5, 6, 7):
            if not (x == 1219 and j == 5):
                face(x, 64, 1668 + j, 'tuff' if j % 5 < 2 else 'stone')
            face(x, 65, 1668 + j, 'stone' if (j + 1) % 7 < 4 else 'andesite')
    face(1224, 64, 1677, 'tuff')
    face(1224, 65, 1677, 'stone')

    # G251。与湖区正宇南阶同步，垂带在横石前止，末端七格通排。
    landing = 1618
    for y in range(62, 66):
        for x in (801, 807):
            for z in range(1615, landing):
                k = (z - 1615 + 2 * (y % 2) + (x == 807)) % 6
                face(x, y, z, 'stone' if k < 3 else 'andesite')
        for x in range(801, 808):
            mat = (
                'polished_andesite'
                if y == 65
                else ('stone' if (x - 801 + 2 * (y % 2)) % 7 < 4 else 'andesite')
            )
            face(x, y, landing, mat)
    for (x, y, z), k in todo.items():
        A[z - oz, y - low, x - ox] = k
        if book is not None:
            book.append([x, y, z, k])
    return len(todo)
