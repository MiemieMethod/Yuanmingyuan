# G495 · studyN 四宜书屋东船池。仅为现有示意舟做细部，不据画分派船名。
from blockstates import sid, string


def apply(A, low, ox=0, oz=0):
    # 按整园或局部切片的原点取格。先验原件，确认未占用才一起落笔。
    patch = {}

    def put(x, y, z, before, after):
        k = z-oz, y-low, x-ox
        old = int(A[k])
        if old != sid(before) or k in patch:
            raise ValueError(('G495', x, y, z, before, string(old, False)))
        patch[k] = sid(after)

    # 三副通板原宽、原斜度。两边木枋顺坡搭接，中线仍用横纹浅板。
    for x, z, short in ((2558, 508, False), (2558, 552, True), (2778, 508, True)):
        for a in (x-1, x+1):
            for j, h in ((10, 69), (8, 68), (6, 67)):
                put(a, h, z-j, 'spruce_stairs[facing=north]', 'dark_oak_stairs[facing=north]')
                put(a, h-1, z-j, 'spruce_planks', 'stripped_dark_oak_log[axis=z]')
                if j != 6 or short:
                    put(a, h-1, z-j+1, 'spruce_planks', 'stripped_dark_oak_log[axis=z]')
            if short:
                put(a, 66, z-4, 'spruce_planks', 'stripped_dark_oak_log[axis=z]')

    for s in (-1, 1):
        # 长舱两端仍敞，朱色檐口收在各横枋之间，舷栏外不加构件。
        for x in range(2553, 2582):
            if x not in (2554, 2560, 2565, 2570, 2575, 2580):
                put(x, 71, 508+s*5, 'air', 'mangrove_slab[type=top]')
        # 立样船首短桩仅作构造参照，不跨水设缆。
        put(2586, 67, 508+s*2, 'air', 'stripped_spruce_log')
        put(2586, 68, 508+s*2, 'air', 'dark_oak_slab')

        # 短舱原朝西，借四宜书屋绢本格窗前的低敞篷。
        # 贴原舱柱出纵木，西端横檩下双柱通到甲板。
        for h in (67, 68, 69):
            put(2764, h, 508+s*2, 'air', 'stripped_spruce_log')
        for x in (2765, 2766):
            put(x, 70, 508+s*2, 'air', 'stripped_spruce_log[axis=x]')
        for x in (2763, 2765, 2766):
            put(x, 70, 508+s*3, 'air', 'spruce_slab[type=top]')

        # 敞舟两支桨收在舷内，平放在原对坐位置的木枕上，不插水。
        for x in (2563, 2570):
            put(x, 67, 552+s*2, 'spruce_slab', 'stripped_spruce_log[axis=z]')
        for x in range(2561, 2573):
            wood = 'oak_slab' if (x-2566.5)*s >= 3.5 else 'dark_oak_trapdoor[facing=east]'
            put(x, 68, 552+s*2, 'air', wood)

    for j in range(-3, 4):
        put(2764, 70, 508+j, 'air', 'stripped_spruce_log[axis=z]')
    for x in (2763, 2764, 2765):
        for j in range(-2, 3):
            put(x, 71, 508+j, 'air', 'oak_slab')

    for key, new in patch.items():
        A[key] = new
    return len(patch)
