"""澄心堂后殿与北院。仅在 studyP 完成格上合入，坐标为 X Y Z。"""


def edits200():
    # 后廊六柱。只复原被横栏覆盖的四个柱脚，不收窄明间。
    for x, rail in ((2832, 11599), (2840, 11615), (2848, 11600), (2856, 11599)):
        yield x, 71, 3355, rail, 11165

    # 后殿前金柱缝。沿样101-11的隔扇与四罩，在原上楣和纵梁之间逐间接枋。
    for west in range(2824, 2864, 8):
        for x in range(west + 1, west + 8):
            yield x, 78, 3370, 0, 148

    # 样099-1和故宫总图所示两进深分线。仅以梁高纵枋表达，不从平面推满墙。
    frames = (3293, 3299, 3304, 3312, 3317, 3323)
    for center in (2780, 2908):
        for x in (center - 4, center + 4):
            for n, s in zip(frames, frames[1:]):
                for z in range(n + 1, s):
                    yield x, 75, z, 0, 150


def apply(A, low, ox=0, oz=0):
    pending = {}
    for x, y, z, old, new in edits200():
        key = z - oz, y - low, x - ox
        if key in pending or not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('R200 window', x, y, z))
        state = int(A[key])
        if state != old:
            raise ValueError(('R200 anchor', x, y, z, state, old))
        pending[key] = new
    for key, new in pending.items():
        A[key] = new
    return len(pending)
