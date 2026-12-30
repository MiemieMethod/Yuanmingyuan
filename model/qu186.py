"""远瀛观后北渠低岸和方河北斜口。合成末段，岸级、石材及槽宽推拟。"""


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import sid
    if (ox > 4186 or oz > 485 or low > 63 or ox + A.shape[2] <= 4609
            or oz + A.shape[0] <= 590 or low + A.shape[1] <= 69):
        raise ValueError('qu186 window')

    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    def keep(x,y,z,k):
        if at(x,y,z)!=sid(k):
            raise ValueError(('qu186 interface',x,y,z,k,at(x,y,z)))

    # 涵身与分级暗槽仅做接点核对。均不改高、不掀盖。
    for x in range(4201,4208):
        for z in range(486,497):
            keep(x,64,z,'water')
            keep(x,65,z,'water')
            keep(x,66,z,'air')
    for x in (4604,4605):
        for z in range(570,591):
            y=65+(z>=583)+(z>=586)+(z>=590)
            keep(x,y-1,z,'water')
            keep(x,y,z,'water')

    plan={}
    def put(x,y,z,old,new):
        if (x,y,z) in plan:
            raise AssertionError((x,y,z))
        plan[x,y,z]=sid(old),sid(new)

    # 五间房外南岸有一条低石路。东面上级已有三块，补齐下级；
    # 西面按距盖心相同的旧石边收两级，北岸只在原站临水侧落半步。
    for i,cap in enumerate(('andesite','tuff','stone')):
        x=4186+i
        keep(x,65,487,'water')
        put(x,65,486,'dirt',('tuff','stone','andesite')[i])
        put(x,66,486,'grass_block',cap)
        put(x,67,486,'air','andesite_slab')
        put(x,67,501,'grass_block',cap)
        put(x,68,501,'air','andesite_slab')
        for u in (x,4222-i):
            keep(u,65,495,'water')
            put(u,67,499,'air','andesite_slab')
        keep(4222-i,68,501,'andesite_slab')
    put(4187,66,499,'moss_block','tuff')

    # 准底与书00005462均见横水南侧宽口向墙收尖。两排原直帮
    # 仅退北梢五格；湿床向心先浅后深，两格的墙下原口不改。
    for x,side in ((4602,4601),(4607,4608)):
        for z in range(570,575):
            mat='stone_bricks' if z%3==0 else 'andesite'
            bed=('gravel','clay','stone','gravel','dirt') if x==4602 else (
                 'clay','gravel','sand','stone','gravel')
            put(x,63,z,mat,'stone' if (x+z)%3==0 else 'dirt')
            put(x,64,z,mat,bed[z-570])
            put(x,65,z,mat,'water')
            put(x,66,z,mat,'air')
            put(x,67,z,mat,'air')
            put(x,68,z,'moss_block','air')
        # 原西唇比东唇向北多出一格。保留岸西的芦苇和细沙滩。
        if x==4602:
            put(side,64,571,'dirt','gravel')
            put(side,65,571,'dirt','water')
            put(side,66,571,'grass_block','air')
        else:
            keep(side,65,571,'water')

        # 斜肩依次从 Y67 到 69，内折处接原暗槽实帮，台头仍供原路回转。
        for z in (572,573):
            put(side,65,z,'dirt','tuff' if (side+z)%2 else 'stone')
            put(side,66,z,'grass_block','stone' if z==572 else 'andesite')
        put(side,67,573,'air','andesite_slab')
        put(side,65,574,'dirt','stone')
        if x==4602:
            put(side,66,574,'dirt','tuff')
            put(side,67,574,'grass_block','andesite')
        else:
            put(side,66,574,'grass_block','andesite')
            put(side,67,574,'fern','stone')
        put(side,67,575,'grass_block','tuff')
        keep(x,67,575,'andesite')
        put(x,68,575,'moss_block','air')
        put(x,68,576,'moss_block','andesite_slab')
        put(x,68,577,'moss_block','andesite')
        put(x,67,578,'grass_block','tuff')
        put(x,68,578,'air','stone')

    # 东肩背面的坡脚与坡顶各留一处半级，沿槽下来后仍能就近上岸。
    keep(4609,66,574,'tuff')
    put(4609,67,574,'air','andesite_slab')
    put(4609,67,578,'grass_block','andesite')
    put(4609,68,578,'air','andesite_slab')
    if all(at(*p)==new for p,(_,new) in plan.items()):
        return 0
    for p,(old,new) in plan.items():
        if at(*p)!=old:
            raise ValueError(('qu186 prior',p,old,at(*p)))
    for (x,y,z),(_,new) in sorted(plan.items()):
        A[z-oz,y-low,x-ox]=new
        if book is not None:
            book.append([x,y,z,int(new)])
    return len(plan)
