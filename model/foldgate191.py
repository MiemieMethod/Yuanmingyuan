'''G1840 折院两南口。合成时紧接 westarc182。墙轴和五格净道均不变。
故宫书00005462两框墨宽和内笔有别，图89几乎等宽。保留相等屋顶，
仅让东口山砖向外多收一格，内楣与门肩推拟，不指认王公专道。
'''


def blocks():
    for cx in (1674, 1739):
        east = cx == 1739
        # 两坡檐下。北檐的门柱原止于 Y72，填其上空当，并把枋端搭回。
        for dz in (-2, 2):
            z = 2898 + dz
            for t in range(-5, 6):
                mat = 148 if abs(t) < 3 else 150
                if abs(t) == 5:
                    mat = 11028
                elif abs(t) == 4:
                    mat = 7130 if dz < 0 else 7110
                yield cx+t, 73, z, 0, mat

        for sign in (-1, 1):
            # 原墙帽半瓦只抵 Y73.5。以顺木接两端，使瓦底及出檐板有托。
            x = cx + sign*5
            for z in (2897, 2899):
                yield x, 73, z, 23358, 150
            # 山面接入南垣，东口加厚一格，均只占旧檐下。
            for i in ((4, 5) if east else (4,)):
                x = cx + sign*i
                yield x, 69, 2898, 14, 7
                yield x, 70, 2898, 14, 6538
                for y in (71, 72):
                    yield x, y, 2898, 9216, 6538
                for z in (2897, 2899):
                    yield x, 68, z, 9, 11165 if i == 4 else 6
                    yield x, 69, z, 0, 7
                    yield x, 70, z, 0, 6538
                    yield x, 71, z, 0, 6538 if i == 4 else 9216
                    yield x, 72, z, 0, 6538
            # 口外门枕不改。北面靠门柱收头，东口窄壁回至柱后沿。
            x = cx + sign*4
            for z in (2896, 2900):
                yield x, 68, z, 9, 6
                if not east or z == 2896:
                    yield x, 72, z, 0, 7130 if z == 2896 else 7110
            if east:
                for y, mat in ((69, 7), (70, 6538), (71, 6538)):
                    yield x, y, 2896, 0, mat
            # 口外短挑接柱，内侧原扇保持收拢，侧边不压五格通口。
            # 东口外侧让开 G1840 原视线，由 Y73 枋接回门肩。
            if not east:
                yield cx+sign*3, 72, 2900, 0, 9905

        # 仅东口的框内另见深笔，按内侧短楣表达，不设障门或另起一房。
        if east:
            for x in range(cx-2, cx+3):
                yield x, 73, 2897, 21, 148
                yield x, 68, 2896, 10 if abs(cx-x)==2 else 11, 7
                yield x, 68, 2900, 10 if abs(cx-x)==2 else 11, 7

    # 西南斜收至长直段。墙身接头分两端收砖，转角压脚随墙，不伸到土带上。
    for x, z in ((1632, 2895), (1635, 2898)):
        for y, src in ((69, 14), (70, 14), (71, 9216), (72, 9216)):
            yield x, y, z, src, 7 if y==69 else 6538
    for x, z in ((1633,2895), (1633,2896), (1634,2896), (1634,2897),
                 (1635,2897), (1636,2898)):
        yield x, 70, z, 14, 6538
    for x, z in ((1631,2894),(1631,2895),(1631,2896),(1632,2896),
                 (1632,2897),(1633,2897),(1633,2898),(1634,2898),
                 (1634,2899),(1635,2899),(1636,2899)):
        yield x, 68, z, 9, 11165 if (x,z) in ((1631,2896),(1634,2899)) else 6
    # 角院旧南墙，两支南折已由 westarc182 接到其下。只收两接点间的旧脚，
    # 保留南口、梁头与墙顶原有高差，不延伸向东夹道。
    for x in range(1521,1554):
        yield x,68,2847,9,6538
    for x in (1521,1553):
        for z in (2847,2848):
            yield x,69,z,14,7
            yield x,70,z,14,6538
        for y in (71,72,73):
            yield x,y,2847,9216,6538


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('foldgate191 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('foldgate191 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
