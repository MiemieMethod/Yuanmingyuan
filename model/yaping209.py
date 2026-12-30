"""第53景横屋后山。按折坡底边收分，不改变山脊高度、院坪和房基。"""
CASES = [('fuhai','东桥外东北横屋',3116,1805)]
CARDS = (1084,)
TURF = 'grass_block[snowy=false]'
HALF = 'andesite_slab[type=bottom,waterlogged=false]'
MOSS = 'mossy_cobblestone_slab[type=bottom,waterlogged=false]'


def layout():
    # 坐标相对旧横屋中心。小写是露头，大写在石根上另起半层。
    out = {}
    def seam(dx,dz,h,row):
        for j,t in enumerate(row):
            if t == '.':
                continue
            x,z = 3104+dx+j,1800+dz
            stone = {'a':'andesite','t':'tuff','s':'stone',
                     'm':'mossy_cobblestone'}[t.lower()]
            assert (x,h,z) not in out
            out[x,h,z] = TURF,stone
            if t.isupper():
                out[x,h+1,z] = 'air', MOSS if t=='M' else HALF
    # 南坡内趾，三处短出，留出旧有草根、花和蕨。
    seam(5,10,68,'Mta..Aa')
    seam(5,11,69,'sA.a.tAA')
    seam(6,12,70,'at..sss')
    seam(14,10,68,'A..t')
    seam(14,11,69,'sM...A')
    seam(15,12,70,'t..ast')
    # 转折处让低唇沿原有土阶向东北收回。
    seam(18,9,68,'AM')
    seam(18,10,69,'atA')
    seam(20,9,69,'sA')
    seam(21,10,70,'st')
    seam(21,11,70,'a')
    # 东山向房的一面沿脊收尖，保留缺口外原坡，不过脊。
    seam(20,7,68,'M')
    seam(21,7,69,'t')
    seam(21,6,69,'A')
    seam(22,6,70,'a')
    seam(20,5,68,'t')
    seam(21,5,69,'M')
    seam(22,5,70,'s')
    seam(20,4,68,'a')
    seam(21,4,69,'A')
    seam(22,4,70,'st')
    seam(20,3,68,'A')
    seam(21,3,69,'s')
    seam(22,3,70,'a')
    seam(20,2,68,'M')
    seam(21,2,69,'a')
    seam(22,2,70,'t')
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    edits = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('R209 横屋后山旧格不符',x,y,z,before,int(A[idx])))
        edits.append((idx,resolve(after)))
    for idx,block in edits:
        A[idx] = block
    return len(edits)
