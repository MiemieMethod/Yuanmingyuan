"""舍卫城东路双屋以西。图128西界三个小框，保留旧中口，首尾按夹道便门推拟。"""
AREA = 'west'
NAME = '舍卫城东路北院夹道南北便门'


def cases():
    return [(AREA, NAME, 1921, z) for z in (775, 828)]


def blocks():
    # 内垣、原夹道两列地面与东配殿旧通口全留。小框只向院内出檐，不另起楼。
    for mid in (775, 828):
        for dz in range(-2, 3):
            z = mid + dz
            jamb = abs(dz) == 2
            low = z <= 776
            if mid == 828 and not jamb:
                yield (1920, 68, z, 9, 7)
            for y in range(69, 73):
                post = 11165 if y == 69 else 184
                yield (1920, y, z, 6538 if y == 69 else 9230, post if jamb else 0)
                if jamb:
                    yield (1921, y, z, 0, post)
            # 额枋下净四格。北口压在两段高低墙交接，旧虚接的半瓦改为满托。
            yield (1920, 73, z, 10324 if low else 9230, 150)
            if low:
                yield (1920, 74, z, 10580, 10324)
                if z < 776:
                    yield (1920, 75, z, 0, 10580)
            yield (1921, 73, z, 10580 if low else 0, 148 if jamb else 150)
            yield (1921, 74, z, 0, 10324)
            yield (1922, 73, z, 0, 150)
            yield (1922, 74, z, 0, 10580)


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        key = z-z0, y-LOW, x-x0
        found = int(A[key])
        if found == new:
            continue
        if found != old:
            raise ValueError((NAME, x, y, z, old, found, new))
        pending.append((key, new))
    for key, new in pending:
        A[key] = new
    return len(pending)

