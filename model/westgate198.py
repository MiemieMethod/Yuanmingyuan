"""R198 东池南折院西门。顺样1203和三园全图的横分补两肩，门轴与中间五格不偏移。"""

# 仅核对折垣与西门的原有状态，遇到第三种状态整批不写。
def _before(x, y, z):
    d, t = abs(x-1606), abs(z-2813)
    if y == 68:
        if t == 3 and d <= 2:
            return 6538 if d < 2 else 11165
        return 9
    if t >= 4:
        if d == 0 and y <= 72:
            return 14 if y <= 70 else 9216
        if t > 5:
            return (23274 if not d else 23358) if y == 73 and d <= 1 else 0
    if t == 3 and y <= 72:
        if d < 2:
            return 6538 if y == 69 else (184 if not d else 21)
        if x == 1604 and y == 69:
            return 11165
        if x == 1608:
            return 149 if y == 72 else 21
    if y == 73:
        if not d:
            return 150
        if d == 1:
            return 23358 if t == 5 else 21
    if y == 74 and d <= 2:
        return 23358 if d == 2 else 23274
    if y == 75 and not d:
        return 23274 if t == 5 else 23358
    return 0


def blocks():
    # 沿既有门槛分三段。两次间向内敞开，外侧接单墙，不据此指定房名。
    target = {}
    for z in range(2804,2823):
        t = abs(z-2813)
        for x in range(1603,1610):
            d = abs(x-1606)
            if t >= 3:
                target[x,68,z] = 6538 if d == 3 or t in (3,9) else 11165
            if t in (3,9) and d == 3:
                target[x,68,z] = 11165
                target[x,69,z] = 11165
                for y in range(70,73):
                    target[x,y,z] = 184
            elif t == 9 or (t > 3 and x == 1603):
                for y in range(69,73):
                    target[x,y,z] = 14 if y == 69 else 6538 if y == 70 else 9216
            elif t > 3:
                # 端山包住旧墙头，露出内侧两小间。不留原墙横贯室中。
                for y in range(69,73):
                    target[x,y,z] = 0
            elif t == 3:
                # 中口既有门柱、掩扇、门枕不迁。西门枕上填木，收住次间。
                if x == 1604:
                    for y in range(70,73):
                        target[x,y,z] = 21
            if t in (3,9) and not d:
                target[x,69,z] = 6538
                for y in range(70,73):
                    target[x,y,z] = 184

        # 檐枋沿 Z 连通。四道横梁和中脊下顺木以面相接，翼间保留枋下四格。
        for x in range(1603,1610):
            d = abs(x-1606)
            target[x,73,z] = 150 if d == 3 else 148 if t in (3,9) else 150 if not d else 21
    for z in range(2803,2824):
        t = abs(z-2813)
        for x in range(1602,1611):
            d = abs(x-1606)
            target[x,74,z] = 23358 if d == 4 else 23274 if d == 3 else 16
            if d <= 2:
                target[x,75,z] = 23358 if d == 2 else 23274 if d == 1 else 150
            if not d:
                target[x,76,z] = 23274 if t == 10 else 23358
    for (x,y,z), new in sorted(target.items()):
        old = _before(x,y,z)
        if old != new:
            yield x,y,z,old,new


def apply(A,LOW,x0=0,z0=0):
    pending = []
    for x,y,z,old,new in blocks():
        ijk = (z-z0,y-LOW,x-x0)
        if not all(0 <= i < n for i, n in zip(ijk, A.shape)):
            raise ValueError(('东池南折院西门范围不足', x,y,z))
        v = int(A[ijk])
        if v==new:
            continue
        if v!=old:
            raise ValueError(('东池南折院西门',x,y,z,v,old))
        pending.append((ijk,new))
    for ijk,v in pending:
        A[ijk]=v
    return len(pending)
