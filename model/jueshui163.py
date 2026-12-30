"""R163 / studyL。正觉寺东南墙下水关。成品层顺翼石接角，保留券、原岸及横石路桥。"""


def _commit(A, low, ox, oz, book, edits):
    pending = []
    for x, y, z, src, dst in edits:
        idx = z - oz, y - low, x - ox
        if not all(0 <= i < n for i, n in zip(idx, A.shape)):
            raise ValueError(('R163 window', x, y, z))
        got = int(A[idx])
        if got == dst:
            continue
        if got != src:
            raise ValueError(('R163 studyL conflict', x, y, z, got, src))
        pending.append((idx, (x, y, z, dst)))
    for idx, row in pending:
        A[idx] = row[3]
        if book is not None:
            book.append(row)
    return len(pending)


def apply(A, low, ox=0, oz=0, book=None):
    """A 的次序为 Z,Y,X。只接 X3457/3467 两侧外肩和西北岸一处踏脚。"""
    edits = []
    # 原翼石末端对角错一格。沿外侧接回原砌体，内侧七列和撇口均不补。
    # old 是自下而上的旧状态，止于 Y68。
    for x, z, old in (
        (3457, 3399, (80, 0, 0, 0)),
        (3457, 3400, (80, 0, 0, 0)),
        (3467, 3399, (80, 0, 0, 0)),
        (3457, 3409, (10, 10, 10, 9)),
        (3467, 3409, (80, 80, 0, 0, 0)),
    ):
        # 东南一列原深两格，到 Y63 天然石为止。其余柱脚不动 Y64 以下。
        for y, before in enumerate(old, 69 - len(old)):
            after = 6 if y <= 65 else 6538 if y < 68 else 7
            edits.append((x, y, z, before, after))
    # 与原岸接平。各保留最外端的半石，不扩大为埠头。
    for x, z, before in ((3457, 3401, 20940), (3467, 3400, 11),
                         (3457, 3408, 9), (3467, 3408, 118)):
        edits.append((x, 68, z, before, 6))
    # 西北干岸整级原来只能跳上。一格踏石分为两次半级，不动水口及斜墙。
    edits.extend(((3453, 67, 3401, 22388, 6), (3453, 68, 3401, 0, 13998)))
    return _commit(A, low, ox, oz, book, edits)
