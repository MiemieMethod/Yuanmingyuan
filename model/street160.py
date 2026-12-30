"""西南门外横道南折院，studyL 地表已生成后、adjust 前调用。

书00005462与吉美本可核两段北墙和向南的起折。南界不续画，狭口不推门屋。
墙高、分台、覆瓦及两条坡路的半踏均为模型处理。采用冻结格网的状态号。
"""

# studyL 的宫前西路两重长围实格，石座、砖裙、粉墙、灰瓦帽。卧石为安山岩下半板。
BASE, BRICK, PLASTER, CAP, STEP = 6, 6538, 9216, 23358, 13998
GRASS = 9
# 只许清除墙、踏所在格的低草花，不触木、叶、土路、水和其他建成物。
LOW_PLANTS = frozenset((0, 2005, 2006, 2075, 2085))

# X起，Z起，X止，Z止，原地面。保留地面66、67、68三级的实际分段。
WALLS = (
    # 折院北面与两折。东折距(855,2911)的树干七格。
    (750,2904,862,2904,67),
    (750,2905,750,2907,67), (750,2908,750,2925,66),
    (750,2926,750,2938,67), (750,2939,750,2945,68),
    (862,2905,862,2911,67), (862,2912,862,2923,66),
    (862,2924,862,2940,67), (862,2941,862,2945,68),
    # 巷西狭框北沿略退，避开桥南水头、岸肩与(720,2904)树。净巷X738至749。
    (692,2909,716,2909,68), (717,2909,729,2909,67), (730,2909,737,2909,66),
    (692,2910,692,2921,68), (692,2922,692,2945,67),
    (737,2910,737,2924,66), (737,2925,737,2938,67), (737,2939,737,2945,68),
)

# 各沿原一格坎下缘摆三块卧石，中心X、Z、原地面。两侧通草坡，不联铺石道。
TREADS = (
    (744,2895,67), (744,2907,66), (744,2925,66), (744,2938,67),
    (865,2896,67), (865,2911,66), (865,2923,66), (865,2940,67),
)


# 斜路东木桥：桥板止于690、702，原路施工范围在689、703外。只续桥两端干路同高草缝。
SEAMS = ((689,2883), (689,2885), (703,2882), (703,2884), (703,2885), (703,2886))
DIRT_ROAD = 11


def apply(A, low, ox=0, oz=0):
    """支持总装数组和带原点的局部 Z,Y,X 切片。先检全段，遇冲突不落半截墙。"""
    if not (ox <= 688 and ox+A.shape[2] > 866 and oz <= 2882 and oz+A.shape[0] > 2945
            and low <= 65 and low+A.shape[1] > 73):
        raise ValueError('宫前西街南折院切片不足')
    edits = {}

    def column(x, z, y, layers):
        iz, iy, ix = z-oz, y-low, x-ox
        bed = int(A[iz,iy-1,ix])
        if bed != 10:  # dirt
            raise ValueError(('西街墙脚原土有变', x, y-1, z, bed))
        for j, new in enumerate(layers):
            pos = iz, iy+j, ix
            old = int(A[pos])
            if old == new:
                continue
            if pos in edits or (old != GRASS if j == 0 else old not in LOW_PLANTS):
                raise ValueError(('西街南折院冲突', x, y+j, z, old, new))
            edits[pos] = new

    for x,z,u,v,h in WALLS:
        # 最低段多一皮砖，连续到坡肩后瓦帽起一级。转角只有一列。
        layers = (BASE,) + (BRICK,) * (2 if h == 66 else 1) + (PLASTER,)*3 + (CAP,)
        for c in range(z,v+1):
            for a in range(x,u+1):
                column(a,c,h,layers)
    for x,z,h in TREADS:
        for a in range(x-1,x+2):
            column(a,z,h,(BASE,STEP))
    for x,z in SEAMS:
        # 路桥两侧先查有板有路，绝不向水面铺土。
        side = 1 if x == 689 else -1
        row = A[z-oz,68-low]
        if (int(row[x+side-ox]) != 16 or int(row[x-side-ox]) not in (11,118,6542)
                or 80 in A[z-oz,:,x-ox]):
            raise ValueError(('东沟桥岸变更',x,z))
        column(x,z,68,(DIRT_ROAD,))
    for pos, new in edits.items():
        A[pos] = new
    return len(edits)
