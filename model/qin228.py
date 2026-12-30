"""勤政殿前后卷与飞云轩书幅。只在原有实墙内侧增可撤装裱，保留原屏座、内额及左右门。"""
NAME = '勤政殿壁记与后卷两幅、飞云轩宴诗'
CASES = [
    ('palace', '勤政亲贤殿', 1441, 2453),
    ('palace', '勤政殿后卷', 1430, 2429),
    ('palace', '飞云轩', 1466, 2432),
    ('palace', '飞云轩', 1496, 2430),
]


def frame(x, start, end):
    # 素心，上下轴，靠墙收两道木边。方位与幅宽均可换，不书伪字。
    for z in range(start, end + 1):
        if z in (start, end):
            for y in range(72, 76):
                yield x, y, z, 0, 6069
        else:
            for y, state in enumerate((11028, 17, 17, 11030), 72):
                yield x, y, z, 0, state


def hall():
    # 嘉庆十年《勤政殿记》明言书于殿壁。借前卷东侧，不碰明间。
    yield from frame(1441, 2445, 2450)


def rear():
    yield from frame(1441, 2433, 2437)
    # 西壁跋语按横幅收窄，原路在下，西门在南。
    for z in range(2436, 2439):
        for y, state in enumerate((11028, 17, 11030), 73):
            yield 1419, y, z, 0, state


def fei():
    # 四壁悬诗取两山各两处为例，东侧避柱，西侧让斜门。轴色略分。
    for x, zs in ((1466, (2431, 2433)), (1496, (2428, 2431))):
        for index, start in enumerate(zs):
            for z in (start, start + 1):
                for y, state in enumerate((11028, 17 if index else 9216,
                                           17 if index else 9216, 11030), 72):
                    yield x, y, z, 0, state


def blocks():
    yield from hall()
    yield from rear()
    yield from fei()


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('qin228 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('qin228 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

