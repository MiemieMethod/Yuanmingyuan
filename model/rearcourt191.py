"""R191 · 东所五六进。只补现有门、廊、柱网，不增加住户、院界或题字。"""
FIFTH=(3951,3957,3963,3968,3976,3981,3987,3993)
SIXTH=(3958,3963,3969,3975,3981,3986)

def blocks():
    # 图89南廊里口，现状窗顶以上两格全空。沿原梁轴合上七间上槛，
    # 板壁与枋的层数、用材推拟。保留窗上亮与八根进深向梁。
    for a,b in zip(FIFTH,FIFTH[1:]):
        for x in range(a+1,b):
            yield x,75,2792,0,16
            yield x,76,2792,0,148

    # 角门门扇收向北，取五进同处的旧扇方向。北排门位据图，
    # 门叶形式拟作板扇。原三格过路面、框、压顶均保留。
    for g,z in ((3948,2792),(3996,2792),(3951,2771),(3993,2771)):
        for d,leaf in ((-2,6069),(2,6085)):
            x=g+d
            yield x,68,z,9,6538
            yield x,68,z-1,9,6
            if z==2771:
                for h in range(69,73):
                    yield x,h,z-1,0,leaf
            elif x in (3946,3998):
                # 靠两边院墙的两叶，下端原缺一格。另一端贴台帮。
                yield x,69,z-1,0,leaf
            else:
                yield x,69,z,6,11165

    # 共墙短框见样088-1，门心仍在原横甬。向东收，南北两叶朝向对置。
    for z,leaf in ((2799,6037),(2803,6053)):
        yield 3944,68,z,9,6538
        yield 3945,68,z,9,6
        for h in range(69,73):
            yield 3945,h,z,0,leaf

    # 两排山墙与院墙交接的短段基脚，不顺甬路扩铺。
    for lo,hi,z in ((3945,3945,2792),(3999,3999,2792),
                    (3945,3948,2771),(3954,3957,2771),
                    (3987,3990,2771),(3996,3999,2771)):
        for x in range(lo,hi+1):
            yield x,68,z,9,6538
    for x in FIFTH:
        for z in (2784,2792,2794):
            yield x,68,z,9,6538
    for x in SIXTH:
        for z in (2765,2771):
            yield x,68,z,9,6538


def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R191 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R191 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)
