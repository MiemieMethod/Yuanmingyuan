"""G1529 单墙与挡众木之间。只调浅沟床表、两侧土肩和南侧两落半步，不改水线。"""


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import sid
    if (ox>1105 or oz>2847 or low>64 or ox+A.shape[2]<=1133
            or oz+A.shape[0]<=2856 or low+A.shape[1]<=69):
        raise ValueError('bank188 crop')

    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    def keep(x,y,z,name):
        if at(x,y,z)!=sid(name):
            raise ValueError(('bank188 interface', x,y,z,name,at(x,y,z)))

    changes={}
    def put(x,y,z,old,new):
        if sid(old)==sid(new):
            keep(x,y,z,old)
        else:
            if (x,y,z) in changes:
                raise AssertionError((x,y,z))
            changes[x,y,z]=sid(old),sid(new)

    # 两处既有上承相隔二十八格。不得把朝房南沟早样白口移到这里。
    for z in range(2849,2854):
        keep(1105,68,z,'smooth_stone')
        keep(1133,68,z,'dark_oak_log[axis=z]')
        for x in range(1105,1134):
            keep(x,65,z,'water')
            keep(x,66,z,'air')

    # 仅塘底接水的一层。细泥沿两缘留聚，碎砾和浅沙间杂，不做定向水流或石板底。
    fill={'c':'clay','g':'gravel','s':'sand','d':'dirt','r':'stone'}
    for z,row in enumerate((
            'cccdg gcccd dcccg gcccc cdd',
            'cgggg rrscc cdggr cgggs cdc',
            'rgssg grrgg grrds sgrgg gcc',
            'ggcsg cddcc ggrgg ggscc dgg',
            'ddccg gcccc ccdcg gcccd dcc'),2849):
        for x,ch in enumerate(row.replace(' ',''),1108):
            i,j=x-1296,z-2670
            old=('clay','gravel','dirt','clay','stone')[(i*i+7*j+i*j)%5]
            put(x,64,z,old,fill[ch])

    # 原两岸表层每六格重复且完全相同。保留两端原石翼的脚面。
    toe=('gravel','andesite','tuff','clay','tuff','cobblestone')
    turf=('grass_block','grass_block','coarse_dirt','moss_block','grass_block','tuff')
    for z,row in ((2848,'22.3. .022. 211.0 .33.'),(2854,'..001 2.22. 003.2 .11.')):
        for x,ch in enumerate(row.replace(' ',''),1110):
            if ch!='.':
                put(x,66,z,toe[(3*(x-1296)+(x-1296)*(z-2670)+(z-2670)**2)%6],toe[int(ch)])
    for z,row in ((2847,'..002 ...55 2...0 03..'),(2855,'.300. .23.. 00... ....')):
        for x,ch in enumerate(row.replace(' ',''),1110):
            if ch!='.':
                put(x,67,z,turf[(3*(x-1296)+(x-1296)*(z-2670)+(z-2670)**2)%6],turf[int(ch)])

    # 夹地南侧。上口错开下口一格，两级露石沿原坡落向浅滩。
    # 不向北岸作对称铺装，不在单墙或栅木上开人行口。
    for x,old in ((1125,'grass_block'),(1126,'gravel')):
        keep(x,69,2856,'air')
        put(x,68,2856,old,'andesite_slab')
    put(1124,67,2855,'tuff','andesite_slab')
    put(1123,67,2855,'moss_block','andesite_slab')
    put(1125,67,2855,'grass_block','andesite')
    put(1126,67,2855,'moss_block','tuff')

    if all(at(*p)==v for p,(_,v) in changes.items()):
        return 0
    for p,(old,new) in changes.items():
        if at(*p)!=old:
            raise ValueError(('bank188 prior',p,old,at(*p)))
    for (x,y,z),(_,v) in sorted(changes.items()):
        A[z-oz,y-low,x-ox]=v
        if book is not None:
            book.append([x,y,z,int(v)])
    return len(changes)
