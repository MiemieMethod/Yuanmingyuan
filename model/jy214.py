"""鉴园南段。准底楼外、榭西及两间屋西侧的散点，参照复原平面作低花石。
只在指定干岸空格放石，不经地形扩岸。峰数、石孔、色泽及分层均为推拟。
"""
CASES = [('changchun', '芳晖楼南花石', 5019, 1893),
         ('changchun', '鉴园坞西廊前散石', 5024, 1926)]
PALETTE = {'air':0, 'stone':1, 'andesite':6, 'tuff':20940,
           'andesite_slab[type=bottom,waterlogged=false]':13998}


def edits214():
    # 从北向南逐行给出石脚的分层。数字终止于整石，字母终止于半石。
    # 点为空，a 为半格，b 为一格半，依次类推。小穿眼在两旁实石间收顶。
    data = {}
    def cluster(x,z,rows):
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c == '.':
                    continue
                n = int(c)*2 if c.isdigit() else 1+2*('abcd'.index(c))
                for k in range((n+1)//2):
                    u,v=x+i,z+j
                    state = (20940,6,1,6,20940,1,6)[(u*3+v*2+k)%7]
                    data[u,69+k,v] = 13998 if n==2*k+1 else state

    # 牡丹以南，夹楼门正路。西石贴西沿，东石退到侧路以西。
    cluster(5018,1890,('.a','11','b3','13','a2','ab','1.','a.'))
    del data[5019,70,1893]
    cluster(5025,1892,('..a','.b1','.2.','a2b','.1a','..a'))

    # 榭西南旧树东，顺现成甬路西侧由低渐起，南端转西。让树干、枝叶和路中轴。
    cluster(5012,1914,('..a.','.b1.','.21a','..2.','.13b','.23.','.a2a','.b1.','11a.','.1..','.a..'))
    del data[5014,70,1919]
    # 与山脚相望的小组，留中间空地和坞廊前的南北空档。
    cluster(5022,1921,('...a.','..12.','.b2c1','.1b2a','..b3.','..2b.','.a1..'))
    # 贴南两间屋西北，留到台边的空地，不压木台、直路或旧观景位。
    cluster(5019,1938,('..a.','.121','a2b.','.1..'))
    names={v:k for k,v in PALETTE.items()}
    for (x,y,z),value in sorted(data.items()):
        yield x,y,z,'air',names[value]


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid
    delta={}
    for x,y,z,old,new in edits214():
        k=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(k,grid.shape)):
            raise IndexError(('jy214',x,y,z))
        v=int(grid[k])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('jy214',x,y,z,v,old))
        delta[k]=sid(new)
    for k,v in delta.items():
        grid[k]=v
    return len(delta)
