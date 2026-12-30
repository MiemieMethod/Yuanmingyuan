"""淳化轩仙楼西梢间。样076-1及表三续表定北向座前栏杆罩，截面与回枋推拟。"""
CASES = [('changchun', '淳化轩仙楼西梢间栏杆罩', 4213, 1380)]


def edits211():
    # 旧方窗两抱框向北投到栏线上，左右仍能绕过原座。旧栏中四格保留。
    for x in (4210, 4215):
        for y in range(77, 81):
            yield x, y, 1380, 11599 if y == 77 else 0, 178
        for z in range(1381, 1385):
            yield x, 81, z, 0, 150
        yield x, 80, 1381, 0, 9905
        yield x, 80, 1384, 0, 9925
    # 北口枋及倒挂，留出明透的中口。无纹样、额字。
    for x in range(4210, 4216):
        yield x, 81, 1380, 0, 148
    for x, block in enumerate((9945, 11058, 11058, 9965), 4211):
        yield x, 80, 1380, 0, block


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits211():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R211 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R211 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)
