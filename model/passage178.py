"""两峰插云台西低栏南折。冻结 studyM 的成品格，坐标次序为 X、Y、Z。
绢本三十一、余省九月景见栏到粉墙。长度及两柱位置依原墙头和路宽推拟。
"""
def apply(A, low, ox=0, oz=0, book=None):
    def key(x, y, z):
        p = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(p, A.shape)):
            raise ValueError(('R178 window', x, y, z))
        return p

    def expect(x, y, z, code):
        if int(A[key(x, y, z)]) != code:
            raise ValueError(('R178 anchor', x, y, z))

    # 西侧原栏、白墙西头、相邻地面及口内四行旧路。
    for y, code in enumerate((7, 184, 11060), 68):
        expect(2649, y, 738, code)
    for y, code in enumerate((7, 20940, 20940, 9216, 9216, 9216, 23358), 68):
        expect(2655, y, 738, code)
    for x, z in ((2653, 736), (2654, 738)):
        expect(x, 68, z, 7)
    for x in range(2650, 2653):
        for z in range(736, 739):
            for y in (69, 70):
                expect(x, y, z, 0)
    for x, z in ((2653, 735), (2652, 737), (2654, 737), (2654, 739),
                 (2653, 739), (2654, 736), (2655, 736)):
        expect(x, 69, z, 0)
    for x, z in ((2653, 736), (2653, 737), (2653, 738), (2654, 738)):
        expect(x, 71, z, 0)
    expect(2653, 70, 737, 0)
    expect(2654, 70, 738, 0)
    # 石座、转角柱、收头柱、东西栏与南北栏。连接状态对应相邻实块。
    items = ((2653, 68, 737, 6, 7), (2653, 68, 738, 6, 7),
             (2653, 69, 736, 0, 184), (2653, 70, 736, 0, 11060),
             (2653, 69, 738, 0, 184), (2653, 70, 738, 0, 11060),
             (2654, 69, 738, 0, 11631), (2653, 69, 737, 0, 11636))
    todo = []
    for x, y, z, before, after in items:
        p = key(x, y, z)
        value = int(A[p])
        if value == after:
            continue
        if value != before:
            raise ValueError(('R178 conflict', x, y, z, value))
        todo.append((p, (x, y, z, after)))
    for p, record in todo:
        A[p] = record[3]
        if book is not None:
            book.append(record)
    return len(todo)
