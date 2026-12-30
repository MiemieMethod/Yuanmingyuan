"""双桥南街茶房以南两座各三间，成品叠加。只补两端门窗和并山。"""
AREA = 'west'
NAME = '南街西列尽端两座三间房'
X, ZC = 1849, 1351


def cases():
    return [(AREA, NAME, X, ZC)]


def blocks():
    # 同乐园总平面图西排。两屋原有的端山在1350、1352；
    # 填两山间原来透空的一列，收至原屋瓦下，不延长到屋后直巷。
    for x, under in enumerate((76,76,77,77,78,78,78,77,77,76,76,76), 1839):
        yield x, 70, 1351, 0, 6538
        for y in range(71, under):
            yield x, y, 1351, 0, 148 if y == 75 else 9216

    # 北座扇线退进一格，南座近檐。两明间的既有正阶与后门不改。
    for x, z in ((1848, 1342), (1849, 1360)):
        for side in (-1, 1):
            for y in range(70, 74):
                yield x, y, z+2*side, 0, 16 if y < 72 else 163
            if x == 1848:
                for y in range(70, 75):
                    yield x, y, z+3*side, 0, 163
        for j in (-1, 0, 1):
            yield x, 73, z+j, 0, 11444
        for j in range(-2, 3):
            yield x, 74, z+j, 0, 150
            if x == 1848:
                yield x+1, 74, z+j, 0, 150
    # 南座北次间旧槛上尚无上框。明间北柱与北山之间补格心，槛上旧物原留。
    for z in range(1353, 1357):
        yield 1849, 72, z, 0, 150
        yield 1849, 73, z, 0, 163 if z == 1353 else 11444
        yield 1849, 74, z, 0, 150


def apply(A, LOW, x0=0, z0=0):
    todo = []
    for x, y, z, old, new in blocks():
        key = z-z0, y-LOW, x-x0
        found = int(A[key])
        if found == new:
            continue
        if found != old:
            raise ValueError((NAME, x, y, z, old, found, new))
        todo.append((key, new))
    for key, new in todo:
        A[key] = new
    return len(todo)
