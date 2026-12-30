"""藻园直汊南折栈。样1203、043-2与故宫书00005462核两岸南收。
上下岸的做法依现有折栈、灯座和一格高差推拟，不改变水线、泊位和棚架。
"""


def apply(A, low, ox=0, oz=0, sid=None, book=None):
    """在成品网格上接两侧低岸。先核整段，允许重复调用。"""
    if sid is None:
        from blockstates import sid
    if not (ox <= 168 and ox + A.shape[2] > 182 and oz <= 2393
            and oz + A.shape[0] > 2404 and low <= 68 and low + A.shape[1] > 71):
        raise ValueError('藻园南栈校核窗不全')

    def get(x, y, z):
        return int(A[z - oz, y - low, x - ox])

    # 两盏灯仍在北面。东岸借灯座前半级向东折上，不切复廊原路。
    for x, y, z, k in (
        (170, 71, 2394, 'lantern'), (181, 71, 2394, 'lantern'),
        (181, 68, 2393, 'smooth_stone'), (181, 68, 2399, 'smooth_stone'),
        (182, 69, 2393, 'stone_bricks'), (181, 69, 2398, 'stripped_spruce_log[axis=z]'),
        (168, 68, 2394, 'stone_bricks'), (168, 68, 2404, 'andesite'),
    ):
        if get(x, y, z) != sid(k):
            raise ValueError(('藻园折栈梁脚或灯座已变', x, y, z))
    edits = [
        (181, 69, 2393, 'air', 'smooth_stone_slab'),
        (181, 69, 2399, 'air', 'stone_brick_stairs[facing=north]'),
        # 退在西桥台两端原砖内，绕开 X169 两柱，南北两侧都接低岸。
        (168, 69, 2394, 'stone_bricks', 'stone_brick_stairs[facing=south]'),
        (168, 68, 2398, 'grass_block', 'stone_bricks'),
        (168, 69, 2398, 'stone_bricks', 'stone_brick_stairs[facing=north]'),
    ]
    # Z2402、2404 原有安山岩，与西廊南端同高衔接。只换其间和阶前露草的短段。
    edits.extend((168, 68, z, 'grass_block', 'andesite') for z in (2399, 2400, 2401, 2403))
    todo = []
    for x, y, z, old, new in edits:
        v = get(x, y, z)
        target = sid(new)
        if v != target and v != sid(old):
            raise ValueError(('藻园折栈岸面已变', x, y, z))
        if any(get(x, h, z) != sid('air') for h in (70, 71)) or (
                x == 168 and z > 2398 and get(x, 69, z) != sid('air')):
            raise ValueError(('藻园折栈阶头净空已变', x, z))
        if v != target:
            todo.append((x, y, z, target))
    for x, y, z, target in todo:
        A[z - oz, y - low, x - ox] = target
        if book is not None:
            book.append([x, y, z, int(target)])
    return len(todo)
