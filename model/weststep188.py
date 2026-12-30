"""谐奇趣西楼内岸。仅在地形定稿后收齐西肩的半高压石。

北孔以南的折岸见样986，夹在两块低石之间的干侧肩面按格距推配。
不向原水体增删方块。x0、z0 仅供裁区校验。
"""
from blockstates import sid, string


def apply(A, low, x0=0, z0=0):
    x, z = 3415, 590
    bank = A[z-z0, :, x-x0]
    edits = []
    for side in (-1, 1):
        face = A[z-z0, :, x+side-x0]
        if (face[68-low] != sid('polished_diorite_slab')
                or face[67-low] != sid('polished_andesite')):
            raise ValueError(('西肩两端压石有变', x+side, z))
    if bank[66-low] != sid('dirt') or bank[69-low] != sid('air'):
        raise ValueError(('西肩土脚或净空有变', x, z))
    for y, old, new in ((67, 'dirt', 'polished_andesite'),
                        (68, 'gravel', 'polished_diorite_slab')):
        if bank[y-low] != sid(old):
            raise ValueError(('西肩折角', x, y, z, string(bank[y-low])))
        edits.append([x, y, z, string(sid(old)), string(sid(new))])
    for _, y, _, _, material in edits:
        bank[y-low] = sid(material)
    return edits
