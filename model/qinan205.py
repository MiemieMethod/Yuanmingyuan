"""R205 夹镜鸣琴东岸尽头，广育宫坊北水阶接料石。

宫门北向、北阶下湖见资料5文件160。南岸改料石见资料2文件145注四。
顺原两帮七列修补半步，踏面分级、外露石皮及组砌方式均属推拟。
"""

CASES = [('fuhai', '桥台与东西踏跺', 2644, 1839),
         ('fuhai', '北阶与挡土墙', 2828, 1816)]
CARDS = (521, 530)
HALF = 'polished_andesite_slab[type=bottom,waterlogged=false]'
BRICK = 'stone_bricks'


def layout():
    out = {}
    # 亭台两翼收进一列。原压顶下有砖芯，外石只在棱上相遇。
    # 把转角向内的搭接列补作同料，不揭顶、不外挑，不画券洞。
    for x in (2633, 2655):
        for y,stone in enumerate(('andesite','polished_andesite','stone',
                                  'polished_andesite','andesite'),64):
            out[x, y, 1839] = (BRICK, stone)
    # 原石阶左右各有两列整梯。用平半石接中列和两侧缺级，
    # 让每道原整石、石帮压顶、旧梯及两端柱仍可逐格核对。
    for x in (2825, 2828, 2831):
        for k in range(3):
            out[x, 66+k, 1814+2*k] = ('air', HALF)
    # 只换迎湖及西侧折回原料石岸的外皮，最低接入既有石基。
    # 踏口正前的七格在齐水整石下面。舟道及水下床土不外扩。
    for x in range(2824, 2833):
        out[x, 64, 1813] = (BRICK, 'andesite' if x < 2828 else 'stone')
    for x in (2824, 2832):
        out[x, 65, 1813] = (BRICK, 'polished_andesite')
    for z in (1814, 1815):
        out[2824, 64, z] = (BRICK, 'stone')
        out[2824, 65, z] = (BRICK, 'polished_andesite')
    out[2824, 66, 1815] = (BRICK, 'andesite')
    # 与原有西岸末石 (2823,1816) 面接，避免转回处只搭一棱。
    for y,stone in enumerate(('stone','andesite','polished_andesite'),64):
        out[2824, y, 1816] = (BRICK, stone)
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    edits = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('R205 南岸水阶旧格不符',x,y,z,before,int(A[idx])))
        edits.append((idx,resolve(after)))
    for idx,block in edits:
        A[idx] = block
    return len(edits)
