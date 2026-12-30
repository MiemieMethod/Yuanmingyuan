"""清夏斋夹道与东界，R185。通水与过路净空在冻结版原标高以上留出。"""
AIR, STONE, AND, CUT, TURF, SOIL = 0, 1, 6, 7, 9, 10
HEAD, POST, BEAM, BRICK = 148, 149, 150, 6538
WHITE, BAR, TUFF, TILE, CAP = 9216, 11444, 20940, 23274, 23358


def blocks():
    # 旧六格横房，不碰原墙与踏跺。前后沿及两山外沿下的草皮收为台帮。
    for x in range(2584, 2615):
        yield x,68,2666,TURF,TUFF
        if not 2597 <= x <= 2599:
            before = {2602:11, 2610:22388, 2613:22388}.get(x,TURF)
            yield x,68,2674,before,TUFF
    for x in (2584,2614):
        for z in range(2668,2674):
            yield x,68,z,TURF,TUFF

    # 样101-1北岸原墙脚向南的等宽墨段。两岸头宽，中部两侧短笔。
    # 不断水，不在水中落墩。无铺板、门扇或闸名，梁架和木隔是表达选择。
    for z in range(2631,2647):
        yield 2676,70,z,AIR,BEAM
        yield 2676,71,z,AIR,HEAD if z==2638 else BEAM
        yield 2676,72,z,AIR,POST if z in (2631,2638,2646) else BAR
        yield 2676,73,z,AIR,BEAM
        yield 2676,74,z,AIR,CAP
    for x in (2675,2677):
        yield x,71,2638,AIR,HEAD
        yield x,72,2638,AIR,POST
    # 两侧翘出的短头用压木，非落水柱。
    for z,row in [(2647,(22388,TUFF,STONE)),(2648,(TUFF,22388,TURF))]:
        for x,old in enumerate(row,2675):
            yield x,65,z,SOIL,TUFF
            yield x,66,z,old,BRICK
            if x!=2676:
                yield x,67,z,AIR,CUT
        for y,new in enumerate((BRICK,BRICK,BRICK,POST,POST,POST,TILE,CAP),67):
            yield 2676,y,z,AIR,new
    # 岸路已有两层踏面，留通。上枋过路，不推断在此曾设有额门楼。
    for z in range(2649,2652):
        yield 2676,72,z,AIR,BEAM
        yield 2676,73,z,AIR,TILE
        yield 2676,74,z,AIR,CAP
    # 南端单线依原冈逐段降成石脚，循图100止于曲线，不接南外墙。
    for z,h in enumerate((68,69,70,70,71,71,71,71,71,70,70,69,69,69,68),2652):
        yield 2676,h,z,TURF,TUFF
        if z<=2662:
            cap = 74 if z<=2660 else 73
            for y in range(h+1,cap+1):
                new = CAP if y==cap else TILE if y==cap-1 else BRICK if y==h+1 else WHITE
                yield 2676,y,z,AIR,new
        else:
            yield 2676,h+1,z,AIR,BRICK if z<=2664 else AND
            if z<=2664:
                yield 2676,h+2,z,AIR,CUT


def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R185 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R185 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)
