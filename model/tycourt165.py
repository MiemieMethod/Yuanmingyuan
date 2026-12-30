"""天宇空明池南院。顺北区 _pond_south_court126 的屋列与既成岸坡收口。"""
def plan():
    d={}
    def put(x,y,z,a):d[x,y,z]=a
    def up(x,z,h,k,a):
        for y in range(h,k+1):put(x,y,z,a)
    foot='stone_bricks'
    dry='andesite'
    dress='polished_andesite'
    lime='white_terracotta'
    slab='andesite_slab'
    ridge='deepslate_tile_slab'
    beam='stripped_dark_oak_log[axis=x]'
    # 样1704、1196、1203与书00005462。南界贴西南短房背后，沿东冈南脚
    # 到高台西侧。横路为冻结地形，墙只在路北起，不削东冈，不伸入水中。
    gaps=((2989,2992),(3012,3014))
    def wall(x,z,h):
        up(x,z,68,h,dry)
        put(x,h,z,foot)
        up(x,z,h+1,h+2,lime)
        put(x,h+3,z,'deepslate_tiles')
        put(x,h+4,z,ridge)
    for x in range(2981,3100):
        if any(a<=x<=b for a,b in gaps):continue
        wall(x,418,70 if 3027<=x<=3096 else 69)
    # 台缘石挑出两格，补挑下的墙端至台身，不碰挑板、栏柱和西蹬。
    for x in (3100,3101):
        up(x,418,68,69,foot)
        up(x,418,70,71,lime)
    for z in (416,417):wall(3023,z,69)
    # 西南小格与西厢间留出原夹巷。南房两旁现有过路不收窄。
    # 洞口借原路，木枋、侧枋与门枕为表现手法，不另设楼门或匾名。
    for a,b in gaps:
        for x in range(a-1,b+2):
            if x<a or x>b:
                up(x,418,69,69,dress)
                up(x,418,70,72,'stripped_spruce_log')
            else:
                put(x,68,418,dress if x in (a,b) else dry)
            put(x,73,418,beam)
            put(x,74,418,ridge)
    for x in (2979,2980):
        put(x,68,418,dry)
    # 南横道边缘高出一格，沿西墙外与西夹巷各接一对半踏，不换横道石面。
    for x in (2969,2970,2979,2980):
        put(x,68,421,dry);put(x,69,421,slab)
    # 旧门位沿用，东厢偏北、西厢偏南，夹着院心的东西通道。
    # 门叶向内贴侧收，不占门口的三格净空。小房梁底较低，不加下挂构件。
    for x,z,axis,dx,dz,y in ((2983,402,'x',0,-1,70),(3002,402,'x',0,-1,71),
                              (3015,402,'x',0,-1,70),(3002,408,'x',0,1,70),
                              (2989,413,'z',-1,0,70),(3015,407,'z',1,0,70),
                              (2976,411,'x',0,1,70)):
        for s in (-1,1):
            a=x+dx+(s if axis=='x' else 0)
            b=z+dz+(s if axis=='z' else 0)
            face=(('east' if s<0 else 'west') if axis=='x' else ('south' if s<0 else 'north'))
            up(a,b,y,y+2,'spruce_trapdoor[open=true,facing='+face+']')
        for s in (-1,0,1):
            put(x+(s if axis=='x' else 0),y-1,z+(s if axis=='z' else 0),dress)
    # 门前两条旧引道在院中接檐阶，西小院单列草台的两侧加踏石。
    for x,z in ((2974,402),(2976,402)):put(x,69,z,slab)
    for x in (2991,3013):
        for z in (405,406,409,410,414,417):put(x,68,z,'stone' if z%2 else dress)
    for x in (2996,2997,3000,3004,3007,3008):put(x,68,405,dry)
    # 西界在水口南面与北排西端相接。墙头止于干岸，西绕接屋后窄岸。
    for z in (392,393,394):
        wall(2970,z,68 if z==392 else 69)
        up(2970,z,66,67,'tuff' if z==392 else dry)
    for x in (2969,2971):
        put(x,67,393,'tuff');put(x,68,393,slab)
    for x in (2969,2970,2971):put(x,67,391,dry if x!=2970 else 'tuff')
    # 退岸窄道保留泥草。北排当心退阶接低滩，最北到 Z388，水头不改。
    for a,b,z in ((2971,2976,394),(2981,2987,393),(2992,3012,391),(3013,3025,393)):
        for x in range(a,b+1):
            if (x+z)%7 in (0,1,4):continue
            put(x,68,z,'coarse_dirt' if x%3 else 'gravel')
    for x in range(2994,3011):
        if x%5!=0:put(x,68,391,'stone' if x%3 else dry)
    for x in (2998,2999,3000,3001,3002):
        put(x,67,389,'tuff' if x%2 else dry)
        put(x,66,388,'andesite' if x%2 else 'tuff')
    for x in (2999,3002):put(x,68,389,slab)
    for x in (3000,3001):put(x,67,388,slab)
    # 横墙北侧现地有两段整格坎，局部错石保住原来能走的南坡和台边，冈顶不动。
    for x in (3026,3074,3081,3097):put(x,69,417,slab)
    return d


def apply(A,low,book=None,ox=0,oz=0):
    from blockstates import NAME,sid
    changes=[]
    for (x,y,z),s in plan().items():
        j=int(A[z-oz,y-low,x-ox])
        i=int(sid(s))
        if j==i:continue
        old=NAME[j]
        allowed=old in ('air','dirt','grass_block','grass','fern','poppy','dandelion',
                        'moss_block','coarse_dirt','stone','tuff','andesite','cobblestone',
                        'mossy_cobblestone','gravel','polished_andesite')
        if s.startswith('spruce_trapdoor'):allowed=old=='air'
        if s=='polished_andesite' and old=='stone_bricks':allowed=True
        if (x,y,z)==(2970,72,394) and old=='deepslate_tile_slab':allowed=True
        if not allowed:raise ValueError(('天宇池南院待核',x,y,z,old,s))
        changes.append([x,y,z,j,i])
    for x,y,z,j,i in changes:A[z-oz,y-low,x-ox]=i
    if book is not None:book.extend(changes)
    return len(changes)
