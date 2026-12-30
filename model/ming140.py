"""G771 西口南岸。样1203、图91及故宫 Y001 的界墙落岸，按 Z866 的原墙断面推配。"""

def apply(A,low,ox=0,oz=0,sid=None):
    """只把西墙头接到 Z863 既有条石上，溪中、西口和两边的踏步均不落块。"""
    if sid is None:
        from blockstates import sid
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    air,water,brick,stone,wall,cap,ridge,lip=map(sid,(
        'air','water','stone_bricks','polished_andesite','light_gray_terracotta',
        'deepslate_tiles','deepslate_brick_slab','deepslate_tile_slab'))
    # 起点须是原西墙，止处须是原南岸。先核全段，避免上游已换岸仍加筑。
    section=[(3364,h)for h in range(69,78)]+[(3363,76),(3365,76)]
    sample=[get(x,y,866)for x,y in section]
    if sample!=[brick,stone]+[wall]*5+[cap,ridge,lip,lip]:
        raise ValueError('五空闸西口南岸墙帽或墙芯已变')
    for z in range(863,866):
        if (get(3364,65,862)!=water or any(get(3364,y,z)!=(stone if z==863 else brick) for y in (67,68))
            or any(get(3364,y,z)!=brick for y in (64,65,66))
            or any(get(x,y,z)!=air for x,y in section)):
            raise ValueError(('五空闸西墙须复核岸石和空位',z))
    for z in range(863,866):
        for (x,y),v in zip(section,sample):
            A[z-oz,y-low,x-ox]=v
    return len(section)*3
