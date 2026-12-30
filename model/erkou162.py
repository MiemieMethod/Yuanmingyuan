"""R162 / studyL. 在成品层局部替换，数组次序 Z,Y,X。闸肩修补 apply 和通行推拟 link 分开。"""

def _commit(A, low, ox, oz, book, edits):
    pending = []
    for x, y, z, src, dst in edits:
        idx = z - oz, y - low, x - ox
        if not all(0 <= i < n for i, n in zip(idx, A.shape)):
            raise ValueError(('R162 window', x, y, z))
        got = int(A[idx])
        if got == dst:
            continue
        if got != src:
            raise ValueError(('R162 studyL conflict', x, y, z, got, src))
        pending.append((idx, (x, y, z, dst)))
    for idx, row in pending:
        A[idx] = row[3]
        if book is not None:
            book.append(row)
    return len(pending)


def apply(A, low, ox=0, oz=0, book=None):
    """敷春堂东。四角接实，收东北翼后五格封闭水，原两孔和中分水鼻不动。"""
    edits = []
    for z in (2918, 2926):
        for x in (4168, 4178):
            cap = 22388 if (x, z) == (4178, 2918) else 9
            # 旧底半砖上压一格土，替为连续石脚，与相邻翼石齐顶。
            for y, old, new in ((66, 11126, 6), (67, 10, 6538), (68, cap, 7)):
                edits.append((x, y, z, old, new))
    for z in range(2913, 2917):
        for y in range(65, 69):
            edits.append((4177, y, z, 80 if y == 65 else 0, 10 if y < 68 else (6 if z == 2916 else 9)))
    # 东南翼原有两级石顶间落差一格，压一层半石，沿肩可走到外沿看两孔。
    edits.append((4179, 68, 2927, 0, 13998))
    # 孤点与较低的外翼齐肩，保留伸出去的低石脚。
    for y in range(65, 68):
        edits.append((4179, y, 2916, 80 if y == 65 else 0, 6 if y == 67 else 10))
    return _commit(A, low, ox, oz, book, edits)


def link(A, low, ox=0, oz=0, book=None):
    """仅供采用 R162 通行路线时另选。茜园门东短隔干岸的通行推拟，非闸上历史门。"""
    # 距横水南沿三格。保留基础、帽、两墙接角、梁下水和所有原门扇。
    edits = [(3916, y, 2073, old, new) for y, old, new in
             ((69, 6538, 0), (70, 9216, 0), (71, 9216, 0), (72, 9216, 179))]
    return _commit(A, low, ox, oz, book, edits)
