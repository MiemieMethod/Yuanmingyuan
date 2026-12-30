"""法慧寺后殿东小院。样069-1分两间，山墙退线及内露梁为依原柱网的表达。"""

CASES = [('changchun', '光明性海东小院', 3870, 759)]


def edits208():
    # 后殿原山在 X3864。保留伸进小屋的台石，上部单立内山。
    for z in range(755, 763):
        for y in (73, 74):
            yield 3865, y, z, 0, 9216
    # 以原门西框为界，向下续木身、下承白础，北端同线收束。
    for z in (754, 763):
        yield 3865, 70, z, 6538, 5
        yield 3865, 71, z, 6538, 184
        yield 3865, 72, z, 7, 184
    yield 3865, 73, 754, 9246, 184
    yield 3865, 74, 754, 22, 184
    # 南北中柱之间露一榀，不依据一道分间笔画立满隔扇。
    # 既存 Y75 天花板、Y76 脊下承件不动，梁两端贴柱头与下承短托。
    for z in range(755, 763):
        yield 3870, 74, z, 0, 150
    yield 3870, 73, 756, 0, 9905
    yield 3870, 73, 762, 0, 9925


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits208():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R208 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R208 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)
