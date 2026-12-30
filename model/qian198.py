"""R198 蒨园西南小院。样067-1、准底的角框、折带、南三格与石丛。
取原西墙内净地，西南口和东楼城关不互换。开扇、颜色与高度推拟。
"""
AIR='air'
GRASS='grass_block[snowy=false]'
GROW='grass'
FERN='fern'
FLAG='polished_andesite'
AND='andesite'
FOOT='smooth_stone'
SLAB='smooth_stone_slab[type=bottom,waterlogged=false]'
BASE='stone_bricks'
WALL='white_terracotta'
WOOD='dark_oak_planks'
POST='stripped_mangrove_log[axis=y]'
HEAD='dark_prismarine'
BX='dark_oak_log[axis=x]'
BZ='dark_oak_log[axis=z]'
TILE='deepslate_tiles'
CAP='deepslate_tile_slab[type=bottom,waterlogged=false]'
SEAT='dark_oak_slab[type=bottom,waterlogged=false]'
GLAZE='white_stained_glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]'
STONE='stone'
TUFF='tuff'
MOSS='andesite_slab[type=bottom,waterlogged=false]'
UP='stone_brick_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]'
LIGHT='lantern[hanging=true,waterlogged=false]'


def detail198():
    plan={}
    def put(x,y,z,b):
        plan[x,y,z]=b
    def band(l,r,y,n,s,b):
        for x in range(l,r+1):
            for z in range(n,s+1):
                put(x,y,z,b)
    def pier(x,z,y):
        for dy,k in enumerate((FOOT,POST,POST,HEAD)):
            put(x,y+dy,z,k)
    # 旧月洞偏北于旧铺石四格，接门心，在东侧并回横路。旧月洞及通行外沿不动。
    band(3705,3712,68,2003,2005,AND)
    band(3707,3709,68,2003,2005,FLAG)
    band(3710,3712,68,2001,2002,AND)
    # 北折廊。顺原墙内沿低铺，斜角以逐列退台接成宽带，保留内天井。
    floor=set()
    for z in range(1989,2001):
        for x in range(3709,3722):
            if (x<=3713 and z>=1995 or z<=1993 and x>=3715 or
                 5704<=x+z<=5708 and x<=3715 and z<=1995):
                floor.add((x,z))
    for x,z in ((3712,1993),(3713,1996),(3713,1999)):
        put(x,69,z,AIR)
    for x,z in sorted(floor):
        put(x,68,z,FLAG if x in (3710,3713,3715,3718,3721) or z in (1990,1993) else AND)
        put(x,73,z,BX if z<=1993 else BZ)
        put(x,74,z,TILE)
        if ((x,z-1) in floor and (x,z+1) in floor and
            (x-1,z) in floor and (x+1,z) in floor):
            put(x,75,z,CAP)
    for x,z in ((3710,2000),(3713,2000),(3710,1996),(3713,1995),(3715,1993),
                (3715,1990),(3718,1990),(3718,1993),(3721,1990),(3721,1993)):
        assert (x,z) in floor
        pier(x,z,69)
    for x in (3716,3717,3719,3720):
        put(x,69,1993,SEAT)
    put(3719,72,1990,LIGHT)
    # 北檐下横卧、庭心弯立、纵屋外贴院三组，留光缝。叠法及石高不据题名。
    groups=((1994,3715,'1221'),(1995,3716,'11'),(1993,3722,'01'),
            (1994,3722,'0231'),(1995,3722,'012'),
            (1999,3718,'11'),(2000,3716,'12231'),(2001,3717,'12341'),
            (2002,3718,'243'),(2003,3718,'131'),(2004,3719,'2'),(2005,3719,'1'),
            (1998,3724,'1'),(1999,3724,'21'),(2000,3724,'32'),(2001,3724,'13'),
            (2002,3724,'2'),(2003,3724,'1'))
    for z,l,row in groups:
        for i,num in enumerate(row):
            x=l+i;h=int(num)
            if not h:continue
            put(x,68,z,TUFF)
            for k in range(h):
                if (x,k,z)==(3719,1,2001):continue
                kind=(STONE,TUFF,AND,STONE,AND)[(x+3*z+2*k)%5]
                if k==h-1 and (x+z)%3==0:kind=MOSS
                put(x,69+k,z,kind)
    # 西南短屋北明口、侧向敞廊，檐下不作题额。背墙西收，接原外墙。
    for x in range(3710,3719):
        for z in range(2011,2019):
            rim=x in (3710,3718) or z in (2011,2018)
            put(x,68,z,BASE)
            put(x,69,z,FOOT if rim else WOOD)
            if rim:
                for y in range(70,74):put(x,y,z,WALL if y>70 else BASE)
            put(x,74,z,BZ if x in (3710,3712,3716,3718) else BX)
    for x in (3710,3712,3716,3718):
        for z in (2011,2018):pier(x,z,70)
    for x in (3711,3717):
        put(x,70,2011,WOOD)
        for y in (71,72):put(x,y,2011,GLAZE)
        put(x,73,2011,BX)
    for x in range(3713,3716):
        for y in range(70,74):put(x,y,2011,AIR)
        put(x,69,2010,UP)
    for x in (3712,3716):put(x,69,2010,SLAB)
    for z in (2014,2017):pier(3718,z,70)
    for z in (2015,2016):
        for y in range(70,74):put(3718,y,z,AIR)
    for x in range(3711,3715):put(x,70,2017,SEAT)
    for x in (3711,3717):put(x,73,2013,LIGHT)
    # 西山紧贴原垣，消除夹在两道实墙间的一格死巷。
    for z in range(2011,2019):
        for y,material in enumerate((BASE,BASE,WALL,WALL,WALL,WALL,BZ),68):
            put(3709,y,z,material)
    # 瓦面逐层收小，下承木枋。西沿退至旧墙披水之上。
    for j in range(5):
        for z in (2010+j,2019-j):
            for x in range(3709,3720):
                for y in range(75,75+j):
                    put(x,y,z,WALL if x in (3710,3718) else BX)
                put(x,75+j,z,CAP if j in (0,4) else TILE)
    # 三跨南带与东边原纵廊相接。原廊向西出挑的半瓦不铲，下面只接枋。
    for x in range(3719,3726):
        for z in range(2014,2019):
            put(x,68,z,BASE)
            put(x,69,z,BASE)
            if z==2018:
                for y in range(70,74):put(x,y,z,BASE if y==70 else WALL)
            put(x,74,z,BZ if x in (3720,3723,3725)else BX)
            if x!=3725 or z>=2017:put(x,75,z,TILE)
            if z in (2015,2016,2017) and 3719<x<3725:put(x,76,z,CAP)
        if 3719<x<3725:put(x,75,2013,CAP)
        put(x,75,2019,CAP)
    for x in (3720,3723,3725):
        for z in (2014,2018):pier(x,z,70)
    for y in range(70,74):put(3725,y,2017,BASE if y==70 else WALL)
    # 贴原廊端柱南面收进一格，防止短墙仅以棱相触。
    for y,k in enumerate((BASE,BASE,BASE,WALL,WALL,WALL,BZ,CAP),68):
        put(3726,y,2017,k)
    for x in (3721,3722):
        put(x,69,2013,UP)
        for z in (2011,2012):put(x,68,z,AND)
    for x in (3720,3723):put(x,69,2013,SLAB)
    for x in (3719,3724):put(x,70,2014,SEAT)
    put(3724,73,2016,LIGHT)
    return plan


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid
    def index(x,y,z):
        pos=z-oz,y-low,x-ox
        if not all(0<=a<b for a,b in zip(pos,grid.shape)):raise IndexError(pos)
        return pos
    for coord,kind in (((3708,69,2004),AIR),((3726,74,2016),BZ),((3713,70,1988),WALL)):
        if grid[index(*coord)]!=sid(kind):raise ValueError(('qian198 anchor',coord))
    edits={}
    for (x,y,z),block in detail198().items():
        k=index(x,y,z)
        was=int(grid[k]);to=sid(block)
        if was==to:continue
        expected=GRASS if y==68 else AIR
        if y==73 and (x==3709 or z==1989):expected=CAP
        if y==69 and (x,z) in ((3712,1993),(3713,1996),(3713,1999),(3712,2017)):expected=GROW
        if (x,y,z)==(3713,69,2016):expected=FERN
        if was!=sid(expected):
            raise ValueError(('qian198',x,y,z,was))
        edits[k]=to
    for k,v in edits.items():grid[k]=v
    return len(edits)
