"""方河北岸。图91、故宫书00005462与图71的水带都有两枚平头北凸。
贴墙路不改脚高，浅水止在路外。既有横渠盖板两端按实际一级高差嵌半踏。
在 northcanal59 及夹道修整后、adjust 前应用一次。"""
# 每组按 X 从西向东列出 [列首,列尾,北端新水线,原水线]，Z 向南递增。
# 西处让 X4817 旧半级及 (4822,563) 旧线转脚。东处路幅较紧，取两格进深，均不穿墙。
POCKETS = (
    ((4814,4814,564,565), (4815,4817,564,566), (4818,4821,563,566),
     (4822,4825,564,566), (4826,4828,565,566)),
    ((5019,5022,569,570), (5023,5031,568,570), (5032,5035,569,570)),
)


def apply(A,low,ox=0,oz=0):
    """A 按 z,y,x 排列。先在内存核对接水面、脚下土层和原路，再统一写入。"""
    from blockstates import NAME,sid
    if not (ox<=4719 and oz<=560 and ox+A.shape[2]>5036 and oz+A.shape[0]>581):
        raise ValueError('北岸局部格网未涵盖两凸岸及盖板')
    soil={'dirt','coarse_dirt','grass_block','moss_block','gravel','clay','stone',
          'tuff','andesite','cobblestone','mossy_cobblestone'}
    plan={}
    def read(x,y,z):
        return NAME[A[z-oz,y-low,x-ox]]
    def need(x,y,z,allowed):
        m=read(x,y,z)
        if m not in allowed:
            raise ValueError(('方河北岸原位不符',x,y,z,m))
    def put(x,y,z,k):
        if read(x,y,z)!=k:
            plan[x,y,z]=sid(k)
    for parts in POCKETS:
        cut=set()
        for x0,x1,north,bank in parts:
            for x in range(x0,x1+1):
                need(x,65,bank,{'water'})
                for z in range(north,bank):
                    need(x,64,z,soil)
                    need(x,65,z,{'dirt'})
                    for y in (66,67,68):
                        need(x,y,z,soil|{'air'})
                        put(x,y,z,'air')
                    need(x,69,z,{'air'})
                    # 沿用旧水边一格浅底，局部露泥砾，不在水下补砌横梁。
                    put(x,64,z,('gravel','clay','dirt','gravel','dirt')[(3*x+z)%5])
                    put(x,65,z,'water')
                    cut.add((x,z))
        # 仅护新露出的岸脚，横渠本身、旧半级及踏面原封。石种随旧岸概括。
        for x,z in cut:
            for u,v in ((x-1,z),(x+1,z),(x,z-1)):
                if (u,v) in cut or read(u,65,v)=='water':
                    continue
                need(u,65,v,soil)
                need(u,66,v,soil)
                if read(u,65,v)=='dirt':
                    put(u,65,v,'tuff' if (u+v)%3 else 'stone')
                if read(u,66,v)=='dirt':
                    put(u,66,v,('andesite','stone','tuff','mossy_cobblestone')[(u*3+v)%4])
    # 图72有横跨，准底同轴断画。只接现有盖板，中心三列保留原踏面和孔下净空。
    for x in range(4721,4724):
        for z in (562,575):
            need(x,68,z,{'andesite','polished_andesite'})
        for z in (561,576,580):
            need(x,67,z,{'grass_block','coarse_dirt','gravel'})
            need(x,68,z,{'air','dandelion'})
            for y in (69,70):
                need(x,y,z,{'air'})
            put(x,68,z,'andesite_slab' if z==580 else 'polished_andesite_slab')
    for (x,y,z),state in plan.items():
        A[z-oz,y-low,x-ox]=state
    return len(plan)
