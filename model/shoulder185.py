"""西南门外横渠两口。闸名待考，合成末段在已有跨口的干岸收脚。"""


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import sid, AIR, WATER
    if (ox > 612 or oz > 2565 or low > 65 or ox + A.shape[2] <= 665
            or oz + A.shape[0] <= 2590 or low + A.shape[1] <= 68):
        raise ValueError('shoulder185 window')

    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def expect(x, y, z, val):
        if at(x,y,z) != val:
            raise ValueError(('shoulder185 旧格有异', x,y,z,at(x,y,z),val))

    # 两段覆石下原为一格气隙，绝不让干岸外扩到口腹。
    for x1,x2,z1 in ((616,622,2572),(657,665,2574)):
        for x in range(x1,x2+1):
            for z in range(z1,z1+11):
                expect(x,65,z,WATER)
                expect(x,66,z,AIR)
                expect(x,67,z,sid('andesite'))

    plan = {}
    def setdry(x,y,z,was,now):
        p=x,y,z
        if p in plan or at(x,65,z)==WATER:
            raise ValueError(('shoulder185 非独立干岸', p))
        plan[p]=sid(was),sid(now)

    # 西口两岸。原盖板下两层安山岩止在平水上，最下层土面改为错缝托脚。
    # 贴水低格仅随原轮廓接石，各退两次半步，跨口路面宽七格不变。
    for z in (2571,2583):
        for x in range(616,623):
            expect(x,66,z,sid('andesite'))
            expect(x,67,z,sid('andesite'))
            setdry(x,65,z,'dirt','stone' if x%3 else 'tuff')
        for x,cap in ((613,'grass_block'), (614,'grass_block' if z==2571 else 'andesite'),
                      (615,'gravel' if z==2571 else 'grass_block'),
                      (623,'gravel' if z==2571 else 'grass_block'),
                      (624,'grass_block' if z==2571 else 'tuff'),(625,'grass_block')):
            foot=66 if x in (613,625) else 67
            setdry(x,65,z,'dirt','tuff' if x%2 else 'mossy_cobblestone')
            if foot==67:
                setdry(x,66,z,'dirt','stone' if x%2 else 'tuff')
            if cap=='grass_block':
                setdry(x,foot,z,cap,'andesite')
            else:
                expect(x,foot,z,sid(cap))
            if x not in (614,624):
                setdry(x,foot+1,z,'air','andesite_slab')
    # 在南支与短口间的旧坡，止于原草坎。不切坡顶，不铺连片平台。
    for z,y in ((2565,68),(2569,67),(2586,67),(2590,68)):
        setdry(612,y-1,z,'grass_block','andesite')
        setdry(612,y,z,'air','andesite_slab')

    # 东口原砖脚止于 X657。只在西帮接低滩，留墙、涵与两边原道。
    for z in (2573,2585):
        expect(657,65,z,sid('stone_bricks'))
        for x in (655,656):
            setdry(x,65,z,'dirt','tuff' if x==655 else 'stone')
            setdry(x,66,z,'dirt','andesite')
        setdry(655,67,z,'tuff' if z==2573 else 'grass_block','stone')
        expect(654,66,z,sid('stone' if z==2573 else 'tuff'))
        expect(656,67,z,sid('tuff' if z==2573 else 'gravel'))
        setdry(654,67,z,'air','andesite_slab')
        setdry(656,68,z,'air','andesite_slab')

    if all(at(*p)==new for p,(_,new) in plan.items()):
        return 0
    for p,(old,_) in plan.items():
        expect(*p,old)
    for (x,y,z),(_,new) in sorted(plan.items()):
        A[z-oz,y-low,x-ox]=new
        if book is not None:
            book.append([x,y,z,int(new)])
    return len(plan)
