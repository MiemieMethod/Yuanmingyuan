"""夹镜鸣琴。只接亭内南面两短跨及角柱两边的坐凳，不在台边复设旧桥栏。"""
CASES = [('fuhai', '夹镜鸣琴', 2644, 1854)]
EW = 'spruce_fence[east=true,north=false,south=false,waterlogged=false,west=true]'
NS = 'spruce_fence[east=false,north=true,south=true,waterlogged=false,west=false]'


def step(face):
    return 'spruce_stairs[facing='+face+',half=bottom,shape=straight,waterlogged=false]'


def seat(face):
    return 'dark_oak_trapdoor[facing='+face+',half=bottom,open=false,powered=false,waterlogged=false]'


def layout():
    edits = {}
    # 续原正面中跨的凳框与低压板。转角隔柱相接，东西只回至南侧次柱。
    for side, end in ((-1, 'west'), (1, 'east')):
        for q in (5, 6):
            for x,z,face,frame in ((2644+side*q,1861,'south',EW),
                                   (2644+side*7,1854+q,end,NS)):
                edits[x,72,z] = step(face), frame
                edits[x,73,z] = 'air', seat(face)
    return edits


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    pending = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('夹镜鸣琴亭南坐凳旧态不符',x,y,z,before,int(A[idx])))
        pending.append((idx,resolve(after)))
    for idx,block in pending:
        A[idx] = block
    return len(pending)
