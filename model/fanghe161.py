"""方河南墙外至云林石室北坡的露石。展 2 取位，展 43 取双边与收放。
追加在地形、植被和原岸路之后。无流水、门闸或铺设山梯的假定。
"""

# 每行 Z、西缘起 X、由西向东的石组、东缘起 X、石组。
# t 凝灰岩，a 安山岩，s 灰石，m 苔石。小写嵌平，大写露半石。
# 沿土面错落，中央留原草。近树根不挪树，不以石砌平两侧。
_BANDS = (
    (719, 4966, 'at', 4970, 'M'),
    (720, 4965, 'as', 4969, 'ta'),
    (721, 4965, 'as', 4969, 'aA'),
    (722, 4964, 'Aa', 4968, 'tMa'),
    (723, 4963, 'mt', 4968, 'tsA'),
    (724, 4963, 'Ss', 4968, 'aS'),
    (725, 4962, 'ta', 4967, 'AaS'),
    (726, 4962, 'aa', 4967, 'aS'),
    (727, 4961, 'Ma', 4967, 'tt'),
    (728, 4960, 'St', 4966, 'mA'),
    (729, 4959, 'Ssa', 4965, 'aS'),
    (730, 4959, 'att', 4965, 'tA'),
    (731, 4958, 'Mt', 4964, 'sta'),
    (732, 4957, 'tMa', 4964, 'aM'),
    (733, 4957, 'Ats', 4963, 'at'),
    (734, 4957, 'Sa', 4964, 'ma'),
    (735, 4957, 'ta', 4961, 'tst'),
    (736, 4955, 'Mm', 4961, 'AaS'),
    (737, 4955, 'sa', 4960, 'tAt'),
    (738, 4955, 'a', 4961, 'As'),
    (739, 4954, 'aA', 4959, 'asm'),
    (740, 4953, 'tSM', 4959, 'mA'),
    (741, 4954, 'ta', 4959, 'aS'),
    (742, 4953, 'mA', 4958, 'Mta'),
    (743, 4953, 'sa', 4959, 'aS'),
    (744, 4953, 'SA', 4960, 'tm'),
    (745, 4953, 'ts', 4958, 'Mas'),
    (746, 4954, 't', 4959, 'Ats'),
    (747, 4953, 'sm', 4959, 'Ss'),
    (748, 4952, 'tAS', 4958, 'aSt'),
    (749, 4953, 'sta', 4958, 'at'),
    (750, 4954, 's', 4958, 'mt'),
    (751, 4954, 'ma', 4959, 'am'),
    (752, 4954, 'AA', 4958, 'aS'),
    (753, 4952, 'tta', 4959, 'a'),
    (754, 4953, 'mM', 4959, 'aA'),
    (755, 4953, 'ta', 4958, 'Ss'),
    (756, 4953, 'AS', 4958, 'M'),
    (757, 4952, 'mt', 4958, 'Sm'),
    (758, 4952, 'As', 4958, 'ta'),
    (759, 4953, 'tA', 4957, 'Mt'),
    (760, 4952, 'sat', 4957, 't'),
    (761, 4952, 'Ms', 4957, 'm'),
)


def apply(A, low, ox=0, oz=0, sid=None, book=None):
    """合成后按 ZYX 核对干土与净空。整段通过方才写入，支持局部检验。"""
    if sid is None:
        from blockstates import sid
    if not (ox <= 4952 and ox + A.shape[2] > 4970
            and oz <= 719 and oz + A.shape[0] > 761
            and low <= 67 and low + A.shape[1] > 75):
        raise ValueError('方河南墙外露石校核窗不足')

    soil = {sid(n) for n in ('grass_block', 'coarse_dirt')}
    bed = {sid('dirt'), sid('stone')}
    air = sid('air')
    rock = {'t': 'tuff', 's': 'stone', 'a': 'andesite', 'm': 'mossy_cobblestone'}
    base = {c: sid(n) for c, n in rock.items()}
    caps = {c.upper(): sid(n + '_slab') for c, n in rock.items() if c != 't'}

    plan = []
    for z, xw, west, xe, east in _BANDS:
        if xe - (xw + len(west)) < 2:
            raise ValueError(('石间原坡不足两格', z))
        for x0, stones in ((xw, west), (xe, east)):
            for x, c in enumerate(stones, x0):
                col = A[z - oz, :, x - ox]
                y = next((k for k in range(73, 67, -1) if int(col[k - low]) in soil), None)
                if (y is None or int(col[y - low - 1]) not in bed
                        or int(col[y - low + 1]) != air or int(col[y - low + 2]) != air):
                    raise ValueError(('露石下须有实土，地上须留空', x, y, z))
                plan.append((x, y, z, base[c.lower()]))
                if c in caps:
                    plan.append((x, y + 1, z, caps[c]))
    for x, y, z, block in plan:
        A[z - oz, y - low, x - ox] = block
        if book is not None:
            book.append([x, y, z, int(block)])
    return len(plan)
