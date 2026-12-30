"""园方910 濂2。斜跨外河，层高和栏杆为推拟，不含内汊折桥。"""
AREA = 'west'
NAME = '濂溪乐处西北外河斜桥'
CASES = [(AREA, NAME, 914, 634)]


def section(h):
    # h=X+Z 沿桥向东南递增。d 是对角轴偏移，每个截面与前后错半档。
    for d in range(-4,5):
        if (d-h) % 2 or (h >= 1568 and abs(d)>2):
            continue
        x=(h+282-d)//2
        yield x,h-x,d


def blocks():
    # 西北岸偏西的草坡低一整格，局部加半踏收口。
    yield 903,69,623,0,11126
    for h in range(1527,1570):
        # 只在两端原旱岸做矮石驳。中间两条折接纵梁下沿不低于 Y69。
        base=69 if h<1530 or 1565<=h<1567 else 68 if h>=1567 else 70
        for x,z,d in section(h):
            edge=abs(d)>=3
            if h<=1533 or h>=1564:
                # 原岸面上第一空格。岸边局部土石不替换。
                first=69 if h==1527 or (h==1528 and d<=0) else (
                    68 if h==1528 or h==1529 or h==1530 and abs(d)==2 or
                    h==1567 and d>0 or h==1568 and d>=0 or h==1569 else 67)
                for y in range(first,base):
                    yield x,y,z,0,(148 if d in (-4,3) else 150) if y==base-1 and 1530<=h<=1564 else 6
            elif edge:
                yield x,69,z,0,148 if d in (-4,3) else 150
            if edge:
                post=h in (1527,1528,1529,1530,1533,1541,1549,1557,1564,1565,1566,1567)
                yield x,base,z,0,163 if post else (148 if d in (-4,3) else 150)
                # +4、-3 的内邻是东和北，反侧接西和南，栏杆逐格共边。
                yield x,base+1,z,0,163 if post else (11432 if d in (4,-3) else 11451)
                if h in (1527,1529,1533,1541,1549,1557,1565,1567):
                    yield x,base+2,z,0,11030
            else:
                slab=h in (1529,1565,1567,1569)
                shore=h<1529 or h>=1567
                if h!=1569:
                    yield x,base,z,0,6538 if shore else 16
                if slab:
                    yield x,base+int(h!=1569),z,0,11126 if shore else 11030


def apply(A,LOW,x0=0,z0=0):
    writes=[]
    for x,y,z,old,new in blocks():
        key=z-z0,y-LOW,x-x0
        current=int(A[key])
        if current==new:
            continue
        if current!=old:
            raise ValueError((NAME,x,y,z,current,old))
        writes.append((key,new))
    for key,new in writes:
        A[key]=new
    return len(writes)

