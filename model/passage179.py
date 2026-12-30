"""西渠角内短排东端退进一格。588 展品3主图。保留原三间、山脚与夹路。
由 studyM 合成末段调用。格状态与前值一同核对。宽深、梁架、敞口皆为推拟。
"""
def plan():
    # 共用西边原横房山墙 X2346。主屋原台明东边 X2347 不凿。
    for x in (2348, 2349):
        for z in range(3708, 3714):
            yield x, 68, z, 9, 6
            yield x, 69, z, 0, 6 if z == 3713 else 6538
    for x in (2347, 2348):
        yield x, 68, 3714, 9, 6
        yield x, 69, 3714, 0, 7120
    # 北挡及东山墙，南檐两格敞开。山路留在 X2350。
    for x in range(2347, 2350):
        for z in range(3708, 3713):
            if z == 3708 or x == 2349:
                post = x == 2349 and z in (3708, 3712)
                yield x, 70, z, 0, 6 if post else 6538
                for y in (71, 72):
                    yield x, y, z, 0, 163 if post else 9216
    # 南北檐枋入原山面，各带一格东挑。横枋上排椽面，短脊低于主脊。
    for x in range(2347, 2351):
        for z in range(3707, 3714):
            r = abs(z-3710)
            if r == 2:
                yield x, 73, z, 0, 148
            elif x == 2349 and r < 2:
                yield x, 73, z, 0, 150
            if r == 3:
                yield x, 74, z, 0, 23358
            elif r == 2:
                yield x, 74, z, 0, 23274
            elif r == 1:
                yield x, 74, z, 0, 23274
                yield x, 75, z, 0, 23358
            else:
                yield x, 74, z, 0, 148
                yield x, 75, z, 0, 23274
                yield x, 76, z, 0, 22863


def apply(A, low, ox=0, oz=0, book=None):
    def key(x, y, z):
        p = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(p, A.shape)):
            raise ValueError(('R179 window', x, y, z))
        return p

    def expect(x, y, z, code):
        if int(A[key(x, y, z)]) != code:
            raise ValueError(('R179 anchor', x, y, z))

    # 原檐台、原三间东山墙、原站前平铺。先验出路和屋面，冲突整批拒绝。
    for z in range(3708, 3714):
        expect(2347, 69, z, 6)
    for z in range(3707, 3713):
        expect(2346, 74, z, 150)
    expect(2346, 78, 3709, 22863)
    expect(2346, 72, 3712, 163)
    expect(2358, 68, 3716, 6)
    for z in range(3707, 3714):
        expect(2350, 68, z, 9)
        for y in (69, 70, 71, 72):
            expect(2350, y, z, 0)
    for x in (2347, 2348):
        for z in range(3709, 3715):
            for y in (70, 71, 72):
                expect(x, y, z, 0)
    todo = []
    for x, y, z, before, after in plan():
        p = key(x, y, z)
        value = int(A[p])
        if value == after:
            continue
        if value != before:
            raise ValueError(('R179 conflict', x, y, z, value))
        todo.append((p, (x, y, z, after)))
    for p, rec in todo:
        A[p] = rec[3]
        if book is not None:
            book.append(rec)
    return len(todo)
