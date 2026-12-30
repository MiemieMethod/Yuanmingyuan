"""蕊珠宫北排小屋外山收头、两配殿南山面。只改院内，保留院门、角门与外墙。"""
NAME = '蕊珠宫配殿'
ROOM = '蕊珠宫正殿两侧小屋'
PANES = [('north', ROOM, 3284, 449), ('north', ROOM, 3348, 449),
         ('north', NAME, 3284, 480), ('north', NAME, 3348, 480)]
NAMES = {
    0: 'air',
    537: 'cut_sandstone',
    6538: 'stone_bricks',
    9230: 'red_terracotta',
    10324: 'dark_prismarine',
    10580: 'dark_prismarine_slab[type=bottom,waterlogged=false]',
    11102: 'cut_sandstone_slab[type=bottom,waterlogged=false]',
    11167: 'smooth_quartz',
}


def plan():
    cells = {}
    def put(x,y,z,new,old=0):
        if (x,y,z) in cells or new==old:
            raise ValueError((x,y,z))
        cells[x,y,z] = NAMES[old], NAMES[new]

    for s in (-1,1):
        # 沿外山前端归院边。保留屋台、两侧原墙出瓦、后檐横行与山前原有侧口。
        for i in range(1,5):
            x=3316+s*(48-i)
            if i!=4:
                put(x,69,452,6538)
            for y in range(70,74):
                put(x,y,452,9230)
            if i!=1:
                put(x,74,452,537)
                put(x,75,452,11102)
                for z in (451,453):
                    put(x,74,z,11102)

        # 配殿南端。绢本方壶胜境东院：红山墙中高、肩低，山尖黄里绿边。
        # 只动最南三排。旧檩、角梁和垂脊外梢不动。小比例色带为概括。
        a=3316+s*32
        for j in range(-4,5):
            x=a+j
            r=abs(j)
            put(x,78,493,10324 if r>=3 else 537,10580)
            for y in range(79,82-r):
                put(x,y,493,10324 if y==81-r else 537)
            # 在现成的南台勒上收实山面，两端原角础仍外露。
            for y in range(70,75):
                put(x,y,494,9230)
            put(x,75,494,9230 if r<=2 else 11167)
            put(x,76,494,11167 if r<=2 else 537)
            if r<=3:
                put(x,77,494,537,10324)
            for y in range(78,82-r):
                put(x,y,494,10324 if y==81-r else 537)
            # 抬高中段压边。出檐下缘由两端向上递收，端头与旧挑角相接。
            if r<=3:
                put(x,77,495,537 if r==3 else 0,10580)
                if r<3:
                    put(x,80-r,495,537)
                put(x,81-r,495,10324)
    return cells


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    delta = []
    for (x,y,z), (before,after) in plan().items():
        if not (0 <= z-oz < A.shape[0] and 0 <= y-low < A.shape[1] and 0 <= x-ox < A.shape[2]):
            raise IndexError((x,y,z))
        old = int(A[z-oz,y-low,x-ox])
        new = int(resolve(after))
        if old == new:
            continue
        if old != resolve(before):
            raise ValueError(('蕊珠宫小屋收墙和配殿南山面原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)
