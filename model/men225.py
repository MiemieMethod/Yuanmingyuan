"""R225 · 绿油门西座与拟铁门东座。仅在原洞两侧补门枕、抱框、随扇横带和上槛。
西正号沿用，东座认名属可撤换假设。水闸门与藻园进水闸共址，水孔不写。
"""
CASES = [('enclosure', '绿油门', 3377, 1840), ('enclosure', '铁门', 3403, 1840)]
SLATE, IRON, ASH = 22863, 2092, 11165
DARK, TIE, OAK = 178, 177, 21
GREEN, POST = 18526, 18442


def blocks():
    # d 正向朝中院，两组门背镜像。北南扇均贴墙，不侵入三格洞心。
    for (_, name, cx, cz), side in zip(CASES, (1, -1)):
        east = name == '铁门'
        for dz in (-2, 2):
            z = cz + dz
            # 上槛两头接原穿枋，中央一格顶至原脊下木。
            for d in range(-2, 3):
                yield cx + d, 75, z, 0, TIE
            yield cx, 76, z, 0, DARK
            for d in range(-3, 4):
                x = cx + side * d
                # 中缝轴座与两端抱框坐石，原门枕下砖台保持完整。
                if d in (-3, 0, 3):
                    yield x, 70, z, OAK, ASH
                for y in range(71, 75):
                    if d == 0:
                        new = DARK
                    elif abs(d) == 3:
                        new = (SLATE if d == 3 else DARK) if east else POST
                    elif y == 74:
                        new = TIE
                    elif d < 0:
                        new = OAK if east else GREEN
                    elif east:
                        # 铁色贴面和包带，最里一道露出铁轴端头。非实测纯铁扇。
                        new = IRON if d == 1 and y in (71, 73) else SLATE
                    else:
                        new = TIE if y in (71, 73) else GREEN
                    if new != GREEN:
                        yield x, y, z, GREEN, new


def apply(A, low, ox=0, oz=0, reverse=False):
    rows = list(blocks())
    if reverse:
        rows = [(x,y,z,b,a) for x,y,z,a,b in rows]
    pending = []
    for x,y,z,old,new in rows:
        k = z-oz, y-low, x-ox
        if not all(0 <= v < n for v,n in zip(k,A.shape)):
            raise IndexError(k)
        got = int(A[k])
        if got == new:
            continue
        if got != old:
            raise ValueError(('men225', x,y,z,got,old))
        pending.append((k,new))
    for k,v in pending:
        A[k] = v
    return len(pending)
