"""正大光明西跨院溪坡与门外朝房。合成地形后调 apply(A, LOW)，不进建筑占地掩码。
故宫书00005462、样1203取三处疏石的相对次序，样001-2取屋角。石理与散水做法推拟。
"""
from blockstates import NAME, sid


BEDS=(
    # 起点 X、Z；每字为相对原草面的半格数，点留土。零为仅嵌入石根。
    (1088,2448,(
        ".....01",
        "...0132",
        "..02341",
        ".12331",
        "01310",
        "010")),
    (1099,2446,(
        "........0",
        "......012",
        "....01343",
        "...013521",
        ".0134420",
        "024531.0",
        "12310",
        "010")),
    (1107,2459,(
        ".....1",
        "....120",
        "...0230",
        "...342",
        "..1341",
        ".0130",
        ".021",
        "0232",
        "1310",
        "01")))

# studyK 的草面 Y 减 68。独立于石形，核对原坡后再写，避免从房基算法重新推平山口。
LEVELS=(
    (".....11","...1112","..11112",".11111","01111","011"),
    ("........4","......444","....44444","...444544",".3444454","344444.4","44444","444"),
    (".....1","....211","...2211","...221","..3221",".3322",".332","3332","3332","22"))


def apply(A, low, ox=0, oz=0):
    """格序 ZYX。先核全部旧值，原地再调用时不重写。ox、oz 仅供局部试装。"""
    if not (ox<=1088 and ox+A.shape[2]>1368 and oz<=2412 and oz+A.shape[0]>2746
            and low<=67 and low+A.shape[1]>76):
        raise ValueError('宫前及跨院切片不足')
    edits={}
    count={'西跨院坡石':0,'正耳散水':0,'朝房山脚':0}

    def set_at(x,y,z,old,new,tag):
        k=(z-oz,y-low,x-ox)
        now=int(A[k])
        if now==sid(new):
            return
        if NAME[now] not in old or k in edits:
            raise ValueError(('西跨院与朝房旧格冲突',(x,y,z),NAME[now],old))
        edits[k]=sid(new)
        count[tag]+=1

    # 西段紧贴斜岸，向陆侧退。不垒连续石墙，不接成桥，不改水下和山后旧路。
    for n,(a,b,bed) in enumerate(BEDS):
        for j,row in enumerate(bed):
            for i,c in enumerate(row):
                if c=='.':
                    continue
                x,z=a+i,b+j
                h=68+int(LEVELS[n][j][i])
                if NAME[int(A[z-oz,h-1-low,x-ox])] not in ('dirt','stone','tuff'):
                    raise ValueError(('坡石根下异常',x,h-1,z))
                root=('tuff','andesite','tuff','mossy_cobblestone')[(x//2+z//3)%4]
                set_at(x,h,z,('grass_block',),root,'西跨院坡石')
                rise=int(c)
                for dy in range(1,(rise+1)//2+1):
                    if 2*dy>rise:
                        mat='andesite_slab' if (x+z)%4 else 'stone_slab'
                    elif dy==1 and rise>=4 and (x-z)%3==0:
                        mat='andesite_stairs[half=top,facing='+('east' if n==0 else 'west')+']'
                    else:
                        mat=('stone','tuff','andesite','stone','andesite')[(x//3+z//2+dy)%5]
                    set_at(x,h+dy,z,('air','grass','fern'),mat,'西跨院坡石')

    # 两耳浅、正房深，散水沿凹角前折。保留两耳三格、正房五格台阶及中路原高。
    for side in (-1,1):
        for d in range(3,22):
            if d in (15,16,17):
                continue
            x=1149+side*d
            z=2412 if d>=14 else 2416
            set_at(x,68,z,('grass_block',),'stone_bricks','正耳散水')
        for z in range(2413,2417):
            set_at(1149+side*14,68,z,('grass_block',),'stone_bricks','正耳散水')
    # 门外各五间原有前后纵带，南北两山的素地收成一格宽齐地砖边，转角与原石带齐。
    for sign in (-1,1):
        for z in (2710,2746):
            for d in range(52,73):
                mat='polished_andesite' if d in (52,53,71,72) else 'stone_bricks'
                set_at(1296+sign*d,68,z,('andesite',),mat,'朝房山脚')

    for k,block in edits.items():
        A[k]=block
    return count
