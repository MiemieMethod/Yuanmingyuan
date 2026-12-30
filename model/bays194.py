"""福海两处山口小屋。平面承冻结底，架木为工艺推拟，不外扩地势。"""
CASES = {1697: ('fuhai', '读书堂南山坳小方屋', 2136, 1355),
         1362: ('fuhai', '东溪山口两间横屋', 3329, 1838)}
BX = 'dark_oak_log[axis=x]'
BZ = 'dark_oak_log[axis=z]'
CAP = 'deepslate_tile_slab[type=top,waterlogged=false]'
TILE = 'deepslate_tiles'


def layout(site):
    """每格返回预期旧态及新态。两处分别调用，保留已有山墙、门、灯和原脊。"""
    cells = {}
    if site == 1697:
        # 南北坡的整瓦和高一级的半瓦在剖面只交于角，补入顺脊檩。
        # 东西白山墙保留，靠山处只留一格出头。
        for d in range(-6, 7, 2):
            for x in range(2130, 2143):
                if abs(d) < 6 and x in (2131, 2141):
                    continue
                cells[x, 83-abs(d)//2, 1355+d] = ('air', BX)
        # 两副短梁层层退到脊下，落在南北旧梁上。
        for x in (2134, 2138):
            for y,reach in ((80,5), (81,3), (82,1)):
                for d in range(-reach, reach+1):
                    cells[x, y, 1355+d] = ('air', BZ)
    elif site == 1362:
        # 沿两开间衔接中缝与山面，灯与门洞不动。只在柱轴收六处檐端，
        # 上半瓦改整瓦，瓦顶齐平，下面的挑头与柱、瓦均面接。
        for z in (1836, 1839):
            for x in (3325,3326,3327,3328,3330,3331,3332,3333):
                cells[x, 74, z] = ('air', BX)
        for x in (3324,3329,3334):
            for z in (1834,1841):
                cells[x, 73, z] = ('air', BZ)
                cells[x, 74, z] = (CAP, TILE)
    else:
        raise KeyError(site)
    return cells


def apply(A, low, site, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    changes = []
    for (x,y,z),(old,new) in layout(site).items():
        ix = (z-z0, y-low, x-x0)
        if int(A[ix]) != resolve(old):
            raise ValueError(('山口小屋旧格不符', site, x,y,z,old,int(A[ix])))
        changes.append((ix,resolve(new)))
    for ix,block in changes:
        A[ix] = block
    return len(changes)
