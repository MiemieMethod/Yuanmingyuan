"""R189 西渠西南折角。内外横房隔垣，内排东侧另收一浅格。"""

def blocks():
    # 道光地盘东端退进一格。窄山径保留原草地和净高，低屋只出檐，不外推墙脚。
    # 续南北挑梁、封边枋和瓦口，短脊仍止于原处，近山端收低。
    for z in range(3707,3714):
        d=abs(z-3710)
        if d==3:
            for x in (2348,2350,2351):
                yield x,73,z,0,11058
        if d==2:
            yield 2351,73,z,0,148
        if d<2:
            yield 2350,73,z,0,150
            yield 2351,73,z,0,11058
            yield 2351,75,z,0,23358 if d else 23274
        yield 2351,74,z,0,23358 if d==3 else (23274 if d else 148)
    yield 2348,73,3710,0,148

    # 南北挑头间原有两至三格空，在瓦下连枋。两列内分处接短柱至屋脊。
    for mid,cz in ((2338,3709),(2345,3732)):
        for z in (cz-4,cz+4):
            for i in (-6,-5,-1,0,1,5,6):
                yield mid+i,74,z,0,148
        for x in (mid-3,mid+3):
            yield x,75,cz,0,163
            # 两次间保留内隔与明间侧口，原木柱下接石至实土。
            for z in (cz-3,cz-2,cz-1,cz+2,cz+3):
                yield x,68,z,9,6538
            # 阶侧各留半级转入檐下，正中原五格踏步不动。
            yield x,68,cz+5,9,6
            yield x,69,cz+5,0,14010
            if cz==3732:
                yield x,68,cz+6,9,6  # 外房原石脚两端，各收一格，不拓村路
        for x in (mid-8,mid+8):
            for z in range(cz-3,cz+4):
                if x==2346 and z>=3707:
                    continue  # 接前批已有东山墙石脚
                yield x,68,z,9,6538
        for z in (cz-4,cz+4):
            for x in range(mid-8,mid+9):
                if (x,z)!=(2346,3713):
                    yield x,68,z,9,20940


def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R189 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R189 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)
