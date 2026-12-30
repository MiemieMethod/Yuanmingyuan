"""藻园北池局部，冻结 trial74/studyN。只顺西北折岸，接两处石脚和东北挑廊。
西北折屋与两池有图可核。题名、低水边界及木石收口按既有模型推拟。
"""

def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import AIR, WATER, NAME, sid, string
    if not (ox<=198 and ox+A.shape[2]>265 and oz<=2382 and oz+A.shape[0]>2400
            and low<=64 and low+A.shape[1]>71):
        raise ValueError('pool175 crop')

    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    for x,y,z,n in ((198,69,2391,'stone_brick_stairs'),(218,69,2389,'stripped_spruce_log'),
                    (221,65,2385,'water'),(217,65,2395,'stone_bricks'),
                    (250,69,2396,'stone_brick_stairs'),(265,65,2391,'water'),
                    (265,70,2391,'stripped_dark_oak_log'),(262,69,2396,'dark_oak_log')):
        if NAME[get(x,y,z)]!=n:
            raise ValueError(('pool175 anchor',x,y,z,string(get(x,y,z))))
    edits={}
    def set1(x,y,z,k,allow):
        k=sid(k) if isinstance(k,str) else k
        prev=get(x,y,z)
        if prev==k:return
        if NAME[prev] not in allow or (x,y,z) in edits:
            raise ValueError(('pool175 conflict',x,y,z,string(prev),string(k)))
        edits[x,y,z]=k

    soil=('dirt','grass_block','moss_block','tuff','andesite','gravel','coarse_dirt')
    # 样1704、1203，折屋东面水岸向西兜入。保留南折尽头陆脚，不穿两榭间土舌。
    for z,(left,right) in enumerate(((224,225),(221,220),(220,220),(219,220),
            (219,220),(219,220),(218,220),(217,220),(217,220),(218,220),
            (218,220),(219,220),(220,220),(219,220)),2384):
        for x in range(left,right+1):
            set1(x,64,z,('clay','gravel','sand','gravel','stone')[(x*3+z*z)%5],('dirt',))
            set1(x,65,z,WATER,('dirt',))
            set1(x,66,z,AIR,soil)
            set1(x,67,z,AIR,soil)
            if x<=218:
                # 台面下横枕抵西帮，水面上仍留两格。
                set1(x,68,z,'stripped_dark_oak_log[axis=x]',soil)
            else:
                set1(x,68,z,AIR,soil)
    # 压脚止于原台。下层粗石，上层依梁脚收帮。无新增水下立柱。
    def toe(x,z,top,cap):
        for y in range(65,top+1):
            k=cap if y==top else ('stone','tuff','andesite','stone')[(x+2*z+y)%4]
            set1(x,y,z,k,soil)
    for z in range(2385,2390):
        toe(218,z,68,'polished_andesite' if z==2389 else 'andesite')
    for z,left in enumerate((218,217,217,218,218),2390):
        toe(left-1,z,68,'stone_bricks')
    toe(218,2395,68,'polished_andesite')
    # 退岸两头的石与草压低，不让檐下成直立土方。
    for x,z,h in ((222,2384,66),(223,2384,66),(225,2383,66),
                  (219,2385,67),(220,2385,66),(219,2386,66),
                  (219,2396,66),(218,2397,66),(217,2397,67)):
        for y in range(h+1,69):set1(x,y,z,AIR,soil)
        toe(x,z,h,('andesite','tuff','moss_block','gravel')[(x+z)%4])
    # 西阶上三口已各有一层石，不变步面。把阶下、上槛下原埋草土接到台基。
    for z in range(2390,2393):
        for x in (198,199):
            set1(x,67,z,'stone',soil)
        set1(199,68,z,'andesite',soil)
    # 南阶和夹阶边石。两旁仍是原水，旧脚位不升降。
    for x in range(209,214):
        set1(x,66,2398,'stone',soil)
        if x in (209,213):set1(x,67,2398,'andesite',soil)
    for x in range(210,213):toe(x,2399,66,'andesite' if x==211 else 'tuff')
    for x in (204,205,206,207,208,214,215,216,217,218):
        set1(x,66,2398,'andesite' if x%3==0 else 'tuff',soil)
        if x in (204,206,215,216,218):
            set1(x,67,2398,AIR,soil)

    # 夕佳北檐原阶到水边跨两处整级。中段以窄踏分半级，左右仍留土坡。
    for x in range(247,254):
        set1(x,68,2396,'andesite',soil)
    for x in range(249,252):
        for z,y in ((2395,68),(2394,67)):
            set1(x,y-1,z,'stone',soil)
            set1(x,y,z,'andesite_stairs[facing=south]',soil)
        toe(x,2393,66,'andesite' if x!=250 else 'polished_andesite')
    # 原挑廊东端下有水，西边枕木原落草。延旧枕外挑，不在水中栽脚。
    for x in range(257,263):
        toe(x,2396,68,'polished_andesite' if x in (257,262) else 'andesite')
    for x in (257,258):
        toe(x,2394,68,'andesite')
    toe(257,2395,68,'andesite')
    for x,lo,hi in ((257,2393,2394),(262,2391,2395)):
        for z in range(lo,hi+1):set1(x,69,z,'dark_oak_log[axis=z]',('air',))
    for z in (2391,2396):
        for x in range(263,266):set1(x,69,z,'dark_oak_log[axis=x]',('air',))
    for x in range(258,262):set1(x,69,2393,'dark_oak_log[axis=x]',('air',))
    for z in range(2392,2396):set1(265,69,z,'dark_oak_log[axis=z]',('air',))
    set1(262,68,2395,'dark_oak_log[axis=z]',('air',))
    for x,y,z,side in ((262,68,2394,'south'),(263,68,2396,'west')):
        set1(x,y,z,'dark_oak_stairs[facing='+side+',half=top]',('air',))
    for (x,y,z),k in edits.items():
        A[z-oz,y-low,x-ox]=k
        if book is not None:book.append([x,y,z,k])
    return len(edits)
