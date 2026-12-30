"""远瀛观后，旧低盖两端接岸。盖面、墙基、后房和过水断面均沿用。
准底与故宫书00005462只约束中断与两肩的相对位置；用石及收坡为推拟。
在 northcanal59 和岸路修补之后、adjust 之前执行。"""
# 每排由盖边向外给出石面脚高的二倍。干岸低处原脚高为 67。
# 北侧贴原路，南侧从后墙前的草地向东西散开。翼脚逐层缩进，不撑入湿槽。
_SHOULDERS = (
    (484, (137, 137, 137, 137)),
    (485, (137, 136, 136, 136)),
    (486, (136, 135, 135, 135)),
    (496, (136, 135, 135)),
    (497, (137, 136, 135)),
    (498, (137, 136, 135)),
    (499, (136, 136, 135)),
)


def apply(A, low, ox=0, oz=0):
    """支持全域和带偏移的局部 z,y,x 数组。先检查所有接点，再落格。"""
    from blockstates import NAME, sid
    if not (ox <= 4197 and ox+A.shape[2] > 4211 and oz <= 483 and oz+A.shape[0] > 502
            and low <= 65 and low+A.shape[1] > 70):
        raise ValueError('格网未含盖板两端')
    soil = {'andesite','tuff','stone','mossy_cobblestone','grass_block','moss_block',
            'gravel','coarse_dirt','cobblestone'}
    plan = {}
    def need(x,y,z,allow):
        name = NAME[A[z-oz,y-low,x-ox]]
        if name not in allow:
            raise ValueError(('远瀛观后岸原位不符',x,y,z,name))
    def build(x,z,top):
        # 从已核实的干岸起垫，顶半级随湿岸和干地换石色。
        need(x,65,z,{'dirt','stone','clay','gravel','andesite','sand','tuff'})
        need(x,66,z,soil)
        for y in range(67,71):
            need(x,y,z,{'air','grass','fern'} if y==67 else {'air'})
        # 紧贴明沟的两排将踏石直接落到岸基，不在台口露出一层草皮。水面与底层保持。
        if z in (486,496):
            key = ('andesite','tuff','stone','andesite')[(x+2*z)%4]
            if NAME[A[z-oz,66-low,x-ox]] != key:
                plan[x,66,z] = key
        if top==135:
            plan[x,67,z] = 'andesite_slab'
        else:
            plan[x,67,z] = ('tuff','andesite','stone','andesite')[(x+z)%4]
            if top==137:
                plan[x,68,z] = 'polished_andesite_slab' if z in (485,497,498,499) else 'andesite_slab'
    for x in range(4201,4208):
        for z in (484,498):
            need(x,68,z,{'polished_andesite','andesite','smooth_stone'})
        for z in range(486,497):
            need(x,65,z,{'water'})
            need(x,66,z,{'air'})
        build(x,499,137)
    for z,row in _SHOULDERS:
        for d,h in enumerate(row,4):
            for x in (4204-d,4204+d):
                build(x,z,h)
    # 南坡原脚高依次 69、67、68、68、69，保留中间横向的低路和两侧草边。
    for x in range(4203,4206):
        need(x,67,501,{'grass_block'})
        need(x,68,502,{'grass_block'})
        for y in (68,69,70):
            need(x,y,501,{'air'})
        plan[x,68,501] = 'andesite_slab'
    states = {k:sid(k) for k in set(plan.values())}
    for (x,y,z),key in plan.items():
        A[z-oz,y-low,x-ox] = states[key]
    return len(plan)
