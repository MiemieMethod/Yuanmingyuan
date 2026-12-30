"""R208 杏花村井院以北。样028-2黑线、黄签。五个登记窗按段结算。"""
CASES = [
    ('lake','杏花村西值房与山侧附间',922,1667),
    ('lake','杏花村贴廊东值房',950,1657),
    ('lake','杏花村北排东值房',947,1646),
    ('lake','杏花村北排西耳房',921,1648),
    ('lake','杏花村北房后小屋与坡墙',937,1639),
]


def plan():
    """局部柱列及铺面。X 向东，Z 向南。地坪脚高 69，室内 70。"""
    out = {}
    stone, cut, brick = 'stone_bricks','smooth_stone','polished_andesite'
    boards, edge = 'spruce_planks','dark_oak_planks'
    post = 'stripped_spruce_log[axis=y]'
    wall = 'white_terracotta'
    tile, half = 'deepslate_tiles','deepslate_tile_slab[type=bottom,waterlogged=false]'
    beams = ['dark_oak_log[axis=x]','dark_oak_log[axis=z]']
    paper = ['white_stained_glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]',
             'white_stained_glass_pane[east=false,north=true,south=true,waterlogged=false,west=false]']

    def mark(i,x,y,z,k):
        if (x,y,z) in out and out[x,y,z][0] != i:
            raise ValueError(('R208 两窗重叠',x,y,z))
        out[x,y,z] = (i,k)

    def row(i,x,z,face,axes,depth,doors,windows=True):
        """u 从西到东或北到南，v 从前檐向后墙。窗为纸心，短山用素面。"""
        j = int(face!='south')
        sign = -1 if face!='west' else 1
        step = {'south':'north','east':'west','west':'east'}[face]
        def put(u,h,v,k):
            X,Z = (x+sign*v,z+u) if j else (x+u,z-v)
            mark(i,X,h,Z,k)
        top = axes[-1]
        for u in range(top+1):
            end = u in (0,top)
            for v in range(depth+1):
                rear = v==depth
                shell = end or rear or v==0
                put(u,69,v,stone if shell else boards)
                for y in range(70,74):
                    if end or rear:
                        k = wall
                        if (end and v in (0,depth)) or rear and u in axes:
                            k = post
                        if y==73:
                            k = beams[1-j] if end else beams[j]
                    elif v==0:
                        if y==73:
                            k = beams[j]
                        elif u in axes:
                            k = post
                        elif u in doors:
                            k = 'air'
                        else:
                            k = boards if y==70 or not windows else paper[j]
                    else:
                        k = 'air'
                    put(u,y,v,k)
                put(u,74,v,beams[1-j] if u in axes else edge)
            if u in doors:
                put(u,69,0,brick)
                put(u,69,-1,'stone_brick_stairs[facing='+step+',half=bottom,shape=straight,waterlogged=false]')
            # 斜屋面借实椽承瓦，檐挑一格，脊檩横联。东屋后檐接既有西廊。
            for v in range(-1,depth+2):
                if v in (-1,depth+1):
                    put(u,74,v,beams[1-j] if u in axes else boards)
                    put(u,75,v,half)
                    continue
                d = min(v,depth-v)
                if d==0:
                    put(u,75,v,tile)
                elif d==1:
                    put(u,75,v,tile)
                    put(u,76,v,half)
                else:
                    put(u,75,v,beams[j] if v==depth//2 else edge)
                    put(u,76,v,tile)
                    if v==depth//2:
                        put(u,77,v,half)
        return put

    # 西列北一间、南三间各有向东的口。北间后接西折的两小格。
    west = row(0,924,1656,'east',[0,6,12,18,23],5,{2,3,4,14,15,16})
    for v in range(1,5):
        for h in range(70,74):
            west(6,h,v,wall if h<73 else beams[0])
    for u in range(24):
        west(u,73,-1,'air')
    for u in (2,3,4):
        for h in range(70,73):
            west(u,h,5,'air')
        west(u,69,5,boards)
    for x in range(913,919):
        for z in range(1656,1663):
            end = z in (1656,1662)
            side = end or x==913
            mark(0,x,69,z,stone if side else boards)
            for h in range(70,74):
                k='air'
                if end:
                    k=post if x in (913,916) else boards if h==70 else paper[0]
                    if x==918:
                        k=wall
                elif x==913:
                    k=wall if h<73 else beams[1]
                elif x==916:
                    if h==73:
                        k=beams[1]
                    elif z in (1657,1661):
                        k=post
                if end and h==73:
                    k=beams[0]
                mark(0,x,h,z,k)
            if x==918:
                continue  # 落在纵房后檐下一列
            mark(0,x,74,z,beams[1] if x in (913,916) else boards)
            mark(0,x,75,z,half if end else tile)
            if not end:
                mark(0,x,76,z,half if z!=1659 else tile)
    # 东列用原廊旁墙作屋后界，明间西向。南端留夹口。
    east = row(1,948,1652,'west',[0,3,7,11],4,{4,5,6})
    for u in range(12):
        east(u,73,5,'air')
    # 北排两座之间留出原墙段，不把黄签当作穿山券门。
    north = row(2,943,1648,'south',[0,3,6,9],5,{4,5})
    for u in range(9):
        north(u,73,-1,'air')
    # 西耳一小跨倚旧北房西山，不拆旧山墙。原屋挑檐压住最东一列。
    ear = row(3,919,1651,'south',[0,4],5,{2,3})
    for z in range(1645,1653):
        for y in range(75,78):
            out.pop((923,y,z),None)
    mark(3,923,75,1648,tile)
    # 样028-2两山夹出的浅框，山脚轮廓取一折单墙。小屋门向及门内踏步推拟。
    rear = row(4,935,1640,'south',[0,5],3,set())
    for u in (2,3):
        for h in range(70,73):
            rear(u,h,0,'air')
        rear(u,69,0,'stone_brick_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]')
    for u in range(6):
        rear(u,76,2,tile)
        rear(u,77,2,half)
    # 自耳房西山沿土肩折至小屋，东头回折接前排墙体。保留原坡高。
    bend = ([(919,z) for z in range(1642,1646)] + [(x,1642) for x in range(920,923)]
            + [(922,1641)] + [(x,1640) for x in range(922,927)]
            + [(x,1639) for x in range(926,933)] + [(x,1638) for x in range(932,935)]
            + [(940,z) for z in range(1641,1645)])
    for x,z in bend:
        k=3 if x<923 else 4
        if (z==1642 and x>919 or (x,z)==(922,1641) or x==940 and z!=1644):
            mark(k,x,69,z,stone)
        mark(k,x,70,z,stone)
        mark(k,x,71,z,wall)
        mark(k,x,72,z,half if z!=1644 or x!=940 else wall)
    # 样028-2 西侧单线带短凸框。两侧素墙承枋，按横巷留窄口。
    for z in range(1652,1656):
        if z in (1652,1655):
            mark(3,919,69,z,stone)
            for h in (70,71):
                mark(3,919,h,z,wall)
        mark(3,919,72,z,beams[1])
        mark(3,919,73,z,half if z!=1652 else tile)
    # 净空留出穿院旧线，墙角和房基都不伸向西沟。
    return out


def prior(x,y,z):
    # studyQ 的墙帽及砖脚。只有原位置、材质吻合才撤换。
    slab = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
    grass = 'grass_block[snowy=false]'
    if (x,y,z)==(939,70,1640):
        return 'grass'
    if y==69:
        if 935<=x<=940 and 1637<=z<=1639 or 937<=x<=940 and z==1640:
            return grass
        if (x,z) in ((948,1653),(947,1644)):
            return 'grass'
        if x==919 and 1646<=z<=1652 or z==1643 and 945<=x<=949:
            return grass
        if x==923 and 1646<=z<=1651:
            return 'andesite'
    if x==953 and y==75 and 1651<=z<=1663:
        return slab
    if (x==924 and 1656<=z<=1679 or x==952 and 1648<=z<=1663
        or z==1648 and 943<=x<=952):
        if y==69:
            return 'stone_bricks'
        if 70<=y<=72:
            return 'white_terracotta'
        if y==73:
            return 'deepslate_tiles'
        if y==74:
            return slab
    if y==73 and (x in (923,925) and 1656<=z<=1679
        or x in (951,953) and 1651<=z<=1663 or z in (1647,1649) and 943<=x<953):
        return slab
    return 'air'


def apply(A,low,ox=0,oz=0,sid=None,phase=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x,y,z),(group,new) in plan().items():
        if phase is not None and phase!=group:
            continue
        q=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(q,A.shape)):
            raise ValueError(('R208 超窗',x,y,z))
        old=prior(x,y,z)
        v=int(A[q])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('R208 旧格不合',x,y,z,v,old))
        todo.append((q,sid(new)))
    for q,state in todo:
        A[q]=state
    return len(todo)
