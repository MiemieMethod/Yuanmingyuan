"""远瀛观两附院。图73的四条短横在门楼内侧，另有平行院墙。
轴位沿用 yuan_annex_returns 的安山岩条。低槛与高出半级的垛脚为示意。
"""
def apply(A, low, ox=0, oz=0):
    def loc(x, y, z):
        i, j, k = z-oz, y-low, x-ox
        if not (0 <= i < A.shape[0] and 0 <= j < A.shape[1] and 0 <= k < A.shape[2]):
            raise ValueError(('远瀛观附院局部不全', x, y, z))
        return i, j, k

    # 就地取同一附院的门脚石、外墙下半压顶和三格洞内的空气。
    # 不依赖生产调色板序号，不把旧版格号当作跨版常数。
    out = []
    for c in (4156, 4252):
        for sign in (-1, 1):
            def read(i, y, z):
                return int(A[loc(c + sign*i, y, z)])
            air = read(0, 69, 533)
            jamb = read(3, 69, 533)
            slab = read(5, 75, 536)
            bed = read(5, 68, 533)
            if (air != 0 or len({air, jamb, slab, bed}) != 4 or
                    read(7, 69, 533) != jamb or read(6, 75, 536) != slab):
                raise ValueError(('附院门垛、厢端或墙帽已变', c, sign))
            for i in (4, 5, 6):
                if read(i, 68, 533) != bed or any(read(i, y, 533) != air for y in (69, 70, 71)):
                    raise ValueError(('附院短线已变', c, sign, i))
                out.append((loc(c+sign*i, 69, 533), jamb if i == 4 else slab))
    for key, value in out:
        A[key] = value
    return len(out)
