"""R202。藻园双门至西南门东侧短屋，只收交接处的半格缝。
窗口供 lay62 抽取各处实差，分窗同属一物时仍用原实体名。
"""
CASES202=(('enclosure','藻园门',32,2506),
          ('enclosure','藻园门',74,2504),
          ('enclosure','藻园门',74,2535),
          ('enclosure','藻园内券门',153,2494),
          ('enclosure','藻园内券门',136,2532),
          ('enclosure','西南门',608,2506),
          ('palace','西南门东侧墙与沟口',661,2519))


def seams202():
    """X Y Z 下承 上覆 补后。原位均为下半瓦。"""
    red,brick,tile,slab=9230,6538,23274,23358
    # 西外门和东内门。低墙穿入大墙的地方，墙面补回红色，墙心沿用下排瓦。
    for x in (32,74):
        for z in (2492,2493):
            yield x,76,z,tile,brick,tile
            for u in (x-1,x+1):
                if (u,z)!=(31,2493):
                    yield u,75,z,red,red,red
        # 山檐与两条短墙交接。两翼只补实瓦正下，外挑半檐不改。
        for z in ((2499,2521) if x==32 else (2502,2518)):
            for u in (x-1,x+1):
                yield u,75,z,0,tile,tile
    # 内门墙南端。收通高垣和低横隔的两列相接瓦，仍留向东的一级退台。
    yield 74,74,2532,tile,tile,tile
    yield 75,74,2532,tile,slab,tile
    # 券门东折北接朱墙，南口抵短墙。
    for z in (2494,2495):
        for x in (152,154):
            yield x,73,z,red,red,red
        yield 153,74,z,tile,red,tile
    for x in (130,142):
        yield x,74,2532,tile,tile,tile
    # 西南门两肩，收瓦回门屋满瓦边。门东纵墙在小屋两山下以砖收头。
    for x in (598,618):
        for z in (2505,2506,2507):
            yield x,76,z,red,brick,tile
    for z in (2514,2524):
        yield 661,73,z,9216,brick,brick


def plan202():
    for x,y,z,below,above,v in seams202():
        yield x,y,z,23358,v


def apply(A,low,ox=0,oz=0):
    def at(x,y,z):
        key=z-oz,y-low,x-ox
        if not all(0<=v<n for v,n in zip(key,A.shape)):
            raise ValueError(('passage202越界',x,y,z))
        return key
    todo=[]
    done=0
    for x,y,z,below,above,v in seams202():
        key=at(x,y,z)
        if A[at(x,y-1,z)]!=below or A[at(x,y+1,z)]!=above:
            raise ValueError(('passage202收口上下有异',x,y,z))
        if below==0:
            axis=32 if x<53 else 74
            if A[at(axis,y,z)]!=23274:
                raise ValueError(('passage202山檐侧承有异',x,y,z))
        w=int(A[key])
        if w==23358:
            todo.append((key,v))
        elif w==v:
            done+=1
        else:
            raise ValueError(('passage202前态',x,y,z,w))
    if todo and done:
        raise ValueError('passage202混合前态')
    for key,v in todo:
        A[key]=v
    return len(todo)
