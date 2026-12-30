"""远瀛观外垣北凸两肩。只延合原有断面，不接触沟岸、五间房和中轴。"""


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import sid

    def get(x, y, z):
        i, j, k = z-oz, y-low, x-ox
        if not (0 <= i < A.shape[0] and 0 <= j < A.shape[1] and 0 <= k < A.shape[2]):
            raise ValueError('远瀛观外垣两北角未全载入')
        return int(A[i,j,k])

    air, dirt, sod, foot, bed, cap, drip = map(sid, (
        'air', 'dirt', 'grass_block', 'stone_bricks', 'polished_andesite',
        'deepslate_tiles', 'polished_deepslate_slab[type=top]'))
    edits = []
    # 准底与故宫 Y001 的方折在圆转水线以外。仅修直段包角时外面漏下的四列。
    for X, Z, side in ((4048,472,-1), (4344,476,1)):
        for u, v in ((1,0), (0,1)):
            x, z = X+side*u, Z-v
            if tuple(get(x,y,z) for y in (69,70,77,78)) != (foot,bed,foot,cap):
                raise ValueError(('原垣两面断面不合',x,z))
            if get(X+2*side*u,77,Z-2*v) != drip:
                raise ValueError(('原檐不合',x,z))
        for u, v in ((1,1), (1,2), (2,1), (2,2)):
            x, z = X+side*u, Z-v
            if tuple(get(x,y,z) for y in range(67,79)) != (dirt,sod)+(air,)*10:
                raise ValueError(('外角底格与 studyM 不合',x,z))
            edits.extend(((x,68,z,int(foot)), (x,69,z,int(foot))))
            if u == v == 1:
                # 墙面从两邻隔层取色，保留原瓦脊的转折和高度。
                for y in range(70,79):
                    block = get(X,y,Z-1) if y%2 else get(X+side,y,Z)
                    if block == air:
                        raise ValueError(('墙面缺层',x,y,z))
                    edits.append((x,y,z,block))
            else:
                edits.append((x,77,z,int(drip)))
    for x, y, z, block in edits:
        A[z-oz,y-low,x-ox] = block
    if book is not None:
        book.extend(edits)
    return len(edits)
