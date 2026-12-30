"""凤麟洲 R184。仅处理干地肩石、西山凸框和东院角，不用实格反推题名。"""
AIR, ROCK, CUT, GRASS, EARTH, COARSE = 0, 6, 7, 9, 10, 11
BEAM, JOIST = 148, 150
BRICK, EAST, HALF, CAP = 6538, 7180, 11090, 11165


def blocks():
    # 展品3及书00005462都在西山外另出一框。只取台面，避开南接廊。
    # 三列两步借旧侧口，不改七开间，也不推断另有顶或桥。
    for z in range(2383,2393):
        for x in range(3864,3870):
            step = 2387 <= z <= 2389 and x <= 3865
            yield x,68,z,GRASS,BRICK
            yield x,69,z,AIR,EAST if step and x==3864 else BRICK
            if step:
                if x==3865:
                    yield x,70,z,AIR,EAST
                continue
            rim = x==3864 or z in (2383,2392) or (x<=3866 and z in (2386,2390))
            yield x,70,z,AIR,CAP if rim else CUT
            if z in (2383,2392):
                yield x,71,z,AIR,HALF

    # 绣漪轩前、下水踏道内侧的成对小方记。只表现低石，作用未明。
    for x in (3884,3885,3899,3900):
        yield x,68,2451,CUT,CAP
        for z in (2450,2451):
            yield x,69,z,AIR,HALF

    # 原两岸桥耳外露的土角逐层压脚，桥下水、承梁、木桩和栏端原封。
    for x,z,a in ((3955,2427,EARTH),(3973,2423,COARSE),(3973,2429,GRASS)):
        yield x,66,z,EARTH,ROCK
        yield x,67,z,a,BRICK
    yield 3955,66,2421,EARTH,ROCK
    for x,z in ((3954,2427),(3974,2424),(3974,2428)):
        yield x,67,z,EARTH,ROCK

    # 五间北房与两厢北山间原已设短墙，墙头到上檐各少一层。
    # 沿两端原木收框。保留原内侧通道、翼房进深和南门净口。
    for a in (3983,4003):
        outer = 3983 if a==3983 else 4009
        for x in range(a,a+7):
            yield x,75,2406,AIR,JOIST if x in (a,a+6) else BEAM
            for z in range(2407,2424):
                if x in (a,a+6) or z in (2407,2423):
                    yield x,68,z,GRASS,BRICK
        for z in (2404,2405,2406):
            yield outer,68,z,GRASS,BRICK


def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R184 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R184 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)
