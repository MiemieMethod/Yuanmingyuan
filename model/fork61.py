"""长春园东七孔闸外，两水之间为接墙的夹地。故宫Y001、图71/72及资料588卷首互校。"""
from blockstates import NAME,sid
from collections import Counter
from math import sin,cos

def north(x):
    # 从北来支渠的右岸缓折到东向南岸。保留分汊桥前原斜岸。
    return 690+(0,2,4,5,6,7,7,8,8,8,9,9,9,9,9,9,9,10,10,10,10)[x-5122]
def approach():
    return [(5122,66.5,787),(5122,67,786),(5122,67,785)]+[(x,67 if x<5147 else 67.5 if x==5147 else 68 if x<5182 else 68.5 if x==5182 else 69,784)for x in range(5122,5186)]
def apply(A,low,ox=0,oz=0):
    tot=Counter()
    def at(x,y,z):return NAME[int(A[z-oz,y-low,x-ox])]
    def set_(x,y,z,mat,tag):
        b=at(x,y,z)
        if b==mat:return
        if b not in {'air','grass','fern','lily_pad','sugar_cane','gravel','tuff','dirt','sand','coarse_dirt','stone','cobblestone','mossy_cobblestone','moss_block','grass_block','water','andesite','oak_leaves','blue_orchid','white_tulip','lily_of_the_valley','pink_tulip','red_tulip','orange_tulip','azure_bluet','allium','lilac','poppy','oxeye_daisy','cornflower','dandelion'}:
            raise ValueError(('双桥夹地与原状冲突',x,y,z,b,mat))
        if b=='water':assert 5122<=x<=5142 and north(x)<=z<=786 and 64<=y<=65,(x,y,z)
        A[z-oz,y-low,x-ox]=sid(mat)
        tot[tag]+=1
    # 旧地形错误直通形成一座水中孤岛。只合拢旧直线，不从长春园内墙或闸栏上取地。
    assert all(at(x,65,z)=='water' for x,z in [(5182,705),(5185,800),(5101,799),(5227,757)])
    assert oz>575 or at(5124,65,575)=='water'
    assert at(5122,66,787)=='polished_andesite_slab' and at(5123,65,787)=='water'
    scopes=[]
    for x in range(5122,5143):
        for z in range(north(x),787):
            if at(x,65,z)!='water':continue
            if at(x,63,z)=='water':raise ValueError(('旧河床过深',x,z))
            top=at(x,66,z)
            assert top in ('air','lily_pad'),(x,z,top)
            scopes.append((x,z))
    assert 1680<len(scopes)<1850,len(scopes)
    # 失水的芦丛从已合岸的旧水线移到河弯，不能在岸中留下无水的甘蔗。
    for x,z in [(5142,702),(5121,705),(5121,710)]:
        for y in range(66,69):
            assert at(x,y,z)=='sugar_cane'
            set_(x,y,z,'air','移旧芦')
        set_(x,66,z,'grass_block','收岸')
    def grade(x,z):
        # 以两岸余坡作缓起伏，不在旧水线处留下直切凹带。
        if z>=782 or z<=703:return 66
        v=x-5133-2.4*sin((z-723)*.103)
        q=(v/16.4)**2+((z-744)/38.5)**2
        if v<0 and 726<=z<=778:q-=.38
        return 68 if q<.245 else 67 if q<1.10 else 66
    for x,z in scopes:
        if at(x,64,z)=='water':set_(x,64,z,'dirt','消直沟')
        set_(x,65,z,'dirt','消直沟')
        # 夹地与两岸等高。中段稍起，南端接低岸，无水下封洞。
        delta=z-north(x)
        edge=min(delta,786-z)
        ytop=grade(x,z)
        n=(x*7411+z*1931+x*z*3139)%199
        for y in range(66,ytop):
            assert at(x,y,z)in('air','lily_pad')
            set_(x,y,z,'dirt','土腹')
        m='grass_block'
        if edge<=1:
            m=('grass_block','moss_block','gravel','andesite','grass_block','tuff','grass_block')[n%7]
        elif n<10:m='moss_block' if n%2 else 'coarse_dirt'
        set_(x,ytop,z,m,'新岸')
        if z<781 and delta>2 and n>174 and m=='grass_block' and at(x,ytop+1,z)=='air':
            set_(x,ytop+1,z,'fern' if n%3==0 else 'grass','草')
    flat=set(scopes)
    # 两道旧岸石在新夹地腹内终止。保留两头弯岸、老树根及已长草的自然坡。
    for x in (5120,5121,5122,5142,5143,5144,5145):
        for z in range(706,781):
            if at(x,65,z)=='water' or (x,z) in flat:continue
            y=max((h for h in range(66,69) if at(x,h,z) in ('grass_block','moss_block','tuff','cobblestone','mossy_cobblestone','gravel','coarse_dirt','stone','andesite')),default=0)
            if not y or at(x,y+1,z)not in ('air','grass','fern'):continue
            h=max(grade(x,z),y)
            if h>y and any(at(x,j,z)not in ('air','grass','fern')for j in range(y+1,h+1)):h=y
            for j in range(y,h):set_(x,j,z,'dirt','旧岸退坡')
            m=(x*677+z*917+x*z*41)%89
            cover='grass_block' if m<75 else 'moss_block' if m<84 else 'coarse_dirt'
            if at(x,h+1,z)!='air':cover='grass_block'
            set_(x,h,z,cover,'旧岸收土')
    # 转岸三簇。移到实际贴水、可生长的泥地。
    for x in (5126,5133,5140):
        z=north(x);assert at(x,65,z-1)=='water'
        set_(x,65,z,'coarse_dirt','移芦')
        for y in range(66,69):set_(x,y,z,'sugar_cane','移芦')
    # 岸坡仅用碎土收脚。石条只设两道半阶，不把夹地表现为另一座规整长桥。
    for x,foot,z0 in approach()[3:-3]:
        for z in range(783,786):
            if x==5174 and z==785:continue
            y=int(foot)-1
            for j in range(y+1,y+4):
                old=at(x,j,z)
                if j==y+1 and foot!=int(foot):
                    set_(x,j,z,'andesite_slab','半阶')
                elif old in ('grass','fern','blue_orchid','white_tulip','lily_of_the_valley','pink_tulip','red_tulip','orange_tulip','azure_bluet','allium','lilac','poppy','oxeye_daisy','cornflower','dandelion','oak_leaves'):
                    set_(x,j,z,'air','净空')
                else:assert old=='air',(x,j,z,old)
            if z==784 or (x+3*z+x*z)%5 in (0,1) or x in (5146,5147,5148,5181,5182):
                m='coarse_dirt' if (x+z)%4 else 'gravel'
                if x in (5146,5147,5181,5182):m='andesite'
                set_(x,y,z,m,'岸径')
    # 贴岸两列不得夹水。汇口以东另验南北两支绕舌相通。
    for z in range(700,787):
        for x in range(5122,5143):
            assert all(at(x,y,z)!='water'for y in (63,64,65))
    return dict(tot)
