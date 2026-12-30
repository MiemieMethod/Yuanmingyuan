"""绮春园。样086-1、084-7-1和088-6-1，只补檐口、门井接脚，不开地下火道。"""
def apply(A,low,ox=0,oz=0):
    from blockstates import sid
    air,turf,soil,moss,ash,cut,rough,plain,dark,wood=map(sid,(
        'air','grass_block','coarse_dirt','moss_block','stone_bricks','polished_andesite',
        'andesite','smooth_stone','dark_oak_planks','spruce_planks'))
    edits={}
    def put(x,y,z,a,b):
        k=(z-oz,y-low,x-ox)
        assert k not in edits and a!=b
        edits[k]=(a,b)
    # 图87从前殿小框南边出两短画。图88北为炉坑，廊内则有填砌批记。
    # 保留盖口及现有东阶。只到台明外沿，另以齐平异材砖面示东廊原框。
    put(3840,68,2940,ash,plain)
    put(3840,68,2941,turf,plain)
    put(3840,68,2942,turf,ash)
    for x in (3847,3848):
        for z in (2967,2968):
            put(x,68,z,turf,ash)
            put(x,69,z,ash,plain)
    # 图90成嫔院西端井东肩与北踏东角。保留七间南房门阶。
    for x,z in ((3879,3042),(3880,3043)):
        put(x,68,z,turf,cut)
    # 常嫔夹墙两角门。双扇敞向东，靠门枋投影收起，既有三格净宽不变。
    for x,z in ((3905,3039),(3912,3026)):
        for j in (z-2,z+2):
            put(x+1,69,j,air,cut)
            for y in range(70,73):
                put(x+1,y,j,air,wood if y==71 else dark)
    for z in (3024,3028):
        put(3912,68,z,turf,ash)
        put(3913,68,z,soil if z==3024 else turf,cut)
    # 南阶中缝在3926，旧院路在3924。门阶底砖复至东扇，收成错缝短搭。
    for x in (3926,3927):
        for z in (3018,3019):
            put(x,68,z,turf,ash if z==3018 else cut)
    put(3926,68,3020,turf,rough)
    # 茶院东门外独立影壁两面出座。草底改为齐地灰砖，壁外仍留绕路。
    for z in range(3089,3096):
        for x in range(3973,3976):
            put(x,68,z,turf,ash)
    for s in (-1,1):
        for x in range(3973,3976):
            put(x,68,3092+s*4,turf,rough if x==3974 else ash)
        for x in (3978,3979,3980):
            for j in (3,4):
                put(x,68,3092+s*j,turf,cut if j==3 else rough)
        put(3977,68,3092+s*3,moss if s==1 else turf,rough)
    for x in (3965,3966):
        for z in (3091,3092,3093):
            put(x,68,z,turf,rough if z==3092 else ash)
    if all(A[k]==b for k,(a,b) in edits.items()):return 0
    for k,(a,b) in edits.items():
        if A[k]!=a:raise ValueError(('qichun182',k,int(A[k]),a))
    for k,(a,b) in edits.items():A[k]=b
    return len(edits)
