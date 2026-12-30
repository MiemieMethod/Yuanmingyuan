"""G1529 西折沟接宫前旧石岸。仅整理两岸干肩，现有沟、墙、栅、路均不动。"""


def apply(A, low, ox=0, oz=0, book=None):
    """成品格 Z,Y,X，studyL 的局部差分。遇到基线不符时整批拒写。"""
    def index(x, y, z):
        i = (z - oz, y - low, x - ox)
        if not all(0 <= a < n for a, n in zip(i, A.shape)):
            raise ValueError(('gou165 window', x, y, z))
        return i

    edits = []

    def set_dry(x, y, z, src, dst):
        i = index(x, y, z)
        got = int(A[i])
        if got == dst:
            return
        if got != src:
            raise ValueError(('gou165 conflict', x, y, z, got, src))
        edits.append((i, [x, y, z, dst]))

    for bank, back, turf in ((2848, 2847, 22388), (2854, 2855, 9)):
        # 五列明水与旧岸原位。下为砾、安山岩和凝灰岩，后排为原土肩。
        for x in range(1142, 1146):
            if any(int(A[index(x, 65, z)]) != 80 for z in range(2849, 2854)):
                raise ValueError(('gou165 changed water', x))
        if int(A[index(1145, 68, bank)]) != 7:
            raise ValueError(('gou165 changed stone bank', bank))
        # 沿水一行由低滩逐半格接回上岸，砖口与原石岸压边同高差。
        set_dry(1142, 66, bank, 118, 6)
        set_dry(1142, 67, bank, 0, 13998)
        set_dry(1143, 67, bank, 0, 6)
        set_dry(1144, 67, bank, 0, 6538)
        set_dry(1144, 68, bank, 0, 14010)
        # 背后短收，亦可从中间一格侧上。用原墙脚的半石尺度，不起横桥。
        for x, cover in ((1143, turf), (1144, 22388)):
            set_dry(x, 67, back, cover, 6)
            set_dry(x, 68, back, 0, 13998)

    for i, record in edits:
        A[i] = record[3]
        if book is not None:
            book.append(record)
    return len(edits)
