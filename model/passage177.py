"""绮春园大宫门前挡众木。北端靠墙脚原有一格高台，其上一格补顺栅。
样100-3、088-1校栅头与通口，木料和落脚方式沿用模型。南侧旧口不动。
"""


def apply(A, low, ox=0, oz=0, book=None, *, west=True, east=True):
    """studyM 末段，冻结状态号。先验两侧，再逐格提交。A 按 Z,Y,X。"""
    def pos(x, y, z):
        key = z - oz, y - low, x - ox
        if not all(0 <= j < n for j, n in zip(key, A.shape)):
            raise ValueError(('R177 window', x, y, z))
        return key

    todo = []
    for x, selected in ((3769, west), (3919, east)):
        if not selected:
            continue
        # Y70 北接墙下磨石、南接原木柱。参照该柱南首 Y70 接好两端的栅扇。
        panel = int(A[pos(x, 70, 3308)])
        if panel != 11636:
            raise ValueError(('R177 panel', x, panel))
        for z, y, expected in ((3305, 70, 7), (3305, 71, 9230),
                               (3306, 69, 6538), (3306, 71, 0),
                               (3307, 69, 7), (3307, 70, 184), (3307, 71, 184)):
            if int(A[pos(x, y, z)]) != expected:
                raise ValueError(('R177 anchor', x, y, z))
        if any(int(A[pos(x + k, 70, 3306)]) for k in (-1, 1)):
            raise ValueError(('R177 side', x))
        key = pos(x, 70, 3306)
        got = int(A[key])
        if got == panel:
            continue
        if got != 0:
            raise ValueError(('R177 conflict', x, got))
        todo.append((key, (x, 70, 3306, panel)))
    for key, row in todo:
        A[key] = row[3]
        if book is not None:
            book.append(row)
    return len(todo)
