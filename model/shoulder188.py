"""寿山西山口。只修两侧现有坡脚和散石边缘。接在冻结网格合成末段。
样1203及故宫书00003892取转折和断续关系。粒度、石质和半层起伏推拟。
"""
def blocks():
    air,grass,dirt,coarse=0,9,10,11
    # 旧西翼止于 X1195 一刀齐。依山口西侧向东南收，土路 X1199 以东不占。
    # 各列只增一层，花草随原根上移。外趾低平，以上各层沿旧等高边渐退。
    for x,a,b,y in ((1196,2362,2392,68),(1197,2369,2390,68),
                    (1198,2375,2386,68),(1193,2365,2374,69),
                    (1194,2371,2386,69),(1195,2377,2383,69),
                    (1191,2366,2384,70),(1192,2374,2381,70),
                    (1189,2371,2382,71),(1190,2375,2379,71),(1187,2371,2377,72)):
        for z in range(a,b+1):
            plant={(1196,2368):2075,(1196,2391):2006,
                   (1191,2366):2006,(1189,2374):2006,(1189,2382):2006}.get((x,z),air)
            yield x,y,z,grass,dirt
            yield x,y+1,z,plant,coarse if (x+z*2)%13==3 else grass
            if plant:yield x,y+2,z,air,plant

    # 东肩南缘。南趾在短斜石以西低回，与殿后通道间保留缓地。
    south={(1222,2386):20940,(1223,2386):6,(1224,2386):6,
           (1221,2387):6,(1222,2387):20940,(1223,2387):2353,(1221,2388):20940}
    for z,a,b in ((2384,1210,1211),(2385,1211,1218),(2386,1212,1224),
                  (2387,1213,1227),(2388,1214,1223),(2389,1216,1221),
                  (2390,1217,1219)):
        for x in range(a,b+1):
            yield x,68,z,grass,dirt
            yield x,69,z,air,south.get((x,z),coarse if (2*x+z)%9==4 else grass)
    # 石脚内收半层，露出短斜纹。
    yield 1222,69,2385,grass,20940
    yield 1222,70,2385,air,13998

    # 北坡近平处的凹缺。山腰 X1235..1240 只贴地收短尾，距蹬道西石壁留土。
    for x in range(1236,1242):
        yield x,68,2360,grass,dirt
        yield x,69,2360,air,grass if x!=1237 else coarse
    for x,z,base,cap in ((1235,2364,20940,0),(1235,2363,6,0),
                         (1236,2363,20940,0),(1237,2363,6,13998),
                         (1237,2364,20940,11084),
                         (1238,2363,6,6),(1238,2362,20940,13998),
                         (1239,2362,6,0),(1239,2363,20940,13998),
                         (1240,2363,6,0)):
        yield x,69,z,grass,base
        if cap:yield x,70,z,air,cap


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('shoulder188 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('shoulder188 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
