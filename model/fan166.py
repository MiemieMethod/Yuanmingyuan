"""R166 · 西洋楼东墙外两汊桥的四处干岸展肩。
在两桥、岸路与林木落定后调用，保持河床、券身、原轴路和贴墙来路。
"""
# 桥轴、原五格外的末排 Z、向陆方向。与 Y001 四个外张端对应。
ENDS = ((5182,690,-1), (5182,720,1), (5185,786,-1), (5185,815,1))


def apply(A, low, ox=0, oz=0, book=None):
    """A 依次为 Z、Y、X。读完候选范围才写，支持局部切片复验。"""
    from blockstates import NAME, sid
    if not (ox<=5175 and ox+A.shape[2]>5192 and oz<=688 and oz+A.shape[0]>817
            and low<=65 and low+A.shape[1]>71):
        raise ValueError('需载入两汊桥干岸')
    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    stone = sid('polished_andesite')
    rim = sid('polished_andesite_slab')
    toe = sid('andesite_slab')
    core = sid('andesite')
    rock = {'stone','andesite','cobblestone','mossy_cobblestone','tuff','dirt',
            'moss_block','grass_block','gravel','coarse_dirt'}
    edits = {}
    def put(x,y,z,v,allow=(0,)):
        old = at(x,y,z)
        if old not in allow:
            raise ValueError(('东汊桥翼位置已变',x,y,z,NAME[old]))
        if old != v:
            edits[x,y,z] = v

    for cx,end,s in ENDS:
        for j in (-1,1):
            # 原端柱保留，撤下回折的半石。最后一排铺到柱脚正后，
            # 再向外张两格作矮缘和端石。仅在干岸原土石之上接砌。
            if at(cx+5*j,69,end-s)!=stone or at(cx+4*j,68,end)!=stone:
                raise ValueError(('缺端柱或横枋',cx,end,j))
            put(cx+4*j,69,end,0,(rim,))
            for dx,z in ((6,end-s),(5,end),(6,end),(7,end)):
                x = cx+dx*j
                if NAME[at(x,65,z)] not in rock or NAME[at(x,66,z)] not in rock:
                    raise ValueError(('汊桥外脚非陆岸',x,z))
                if at(x,67,z)==0:
                    put(x,67,z,core)
                elif NAME[at(x,67,z)] not in rock:
                    raise ValueError(('汊桥外脚占用',x,z))
                put(x,68,z,stone)
                if dx>=6:
                    ok = (at(x,69,z),) if (x,z)==(5179,787) and NAME[at(x,69,z)]=='oak_leaves' else (0,)
                    put(x,69,z,stone if dx==7 else rim,ok)
                elif any(at(x,h,z) for h in (69,70,71)):
                    raise ValueError(('展肩净空变化',x,z))

            # 陆侧半石横接自然地。南桥西向旧路的三排半踏不写。
            # 北桥南头东侧在树下只留内档，绕开低枝与老树根。
            z = end+s
            for dx in range(3,6):
                x = cx+dx*j
                if end==720 and j==1 and dx>3:
                    continue
                if (x,z)==(5182,785):
                    if at(x,68,z)!=toe:
                        raise ValueError('原通向七孔闸的半踏有变')
                    continue
                if NAME[at(x,66,z)] not in rock or any(at(x,h,z)for h in (69,70)):
                    raise ValueError(('岸脚或低枝有变',x,z))
                if not at(x,67,z):
                    put(x,67,z,core)
                elif NAME[at(x,67,z)] not in rock:
                    raise ValueError(('接地非土石',x,z))
                # 北桥南头西侧原岗脚已与台面等高，接平，免在两块平石间挖出半级洼地。
                finish = core if end==720 and j==-1 and dx>=4 else toe
                ok = {(5179,721):(sid('dandelion'),), (5188,816):(sid('grass'),)}
                put(x,68,z,finish,ok.get((x,z),(0,)))
    for (x,y,z),v in edits.items():
        A[z-oz,y-low,x-ox] = v
    if book is not None:
        book.extend((x,y,z,v)for (x,y,z),v in edits.items())
    return len(edits)
