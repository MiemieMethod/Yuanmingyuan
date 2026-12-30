"""坦坦荡荡鱼池北颈西侧。样024-2、024-4同见两笔横石，旧随机石核留在原处。
只在合成水面完成后补西梢，不参加地形外扩。石顶起伏、截面及材色为示意。
"""

# X, Z, 顶格Y, 主石。Y65齐水，Y66露一皮。北翼短，南翼偏东。
_TIPS = (
    (972, 1845, 65, "andesite"),
    (973, 1845, 66, "stone"),
    (973, 1844, 65, "stone"),
    (974, 1850, 65, "stone"),
    (975, 1850, 66, "andesite"),
    (976, 1849, 65, "andesite"),
    (976, 1850, 66, "stone"),
    (977, 1850, 65, "stone"),
    (977, 1851, 66, "andesite"),
    (978, 1850, 66, "andesite"),
)


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    if not (ox <= 972 and ox + A.shape[2] > 978 and oz <= 1844
            and oz + A.shape[0] > 1851 and low <= 62 and low + A.shape[1] > 67):
        raise ValueError("鱼池西颈窗口不足")
    wet, air, floor = (sid(k) for k in ("water", "air", "smooth_stone"))
    pending = []
    for x, z, top, m in _TIPS:
        column = A[z - oz, :, x - ox]
        if column[62 - low] != floor or column[67 - low] != air:
            raise ValueError(("鱼池床面或上空有变", x, z))
        for y in range(63, 67):
            initial = wet if y <= 65 else air
            final = sid("mossy_cobblestone" if y == 65 and x in (973, 975, 978) else m) if y <= top else air
            old = int(column[y - low])
            if old == final:
                continue
            if old != initial:
                raise ValueError(("鱼池北颈非空水", x, y, z, old))
            pending.append((column, y - low, final))
    for column, i, state in pending:
        column[i] = state
    return len(pending)
