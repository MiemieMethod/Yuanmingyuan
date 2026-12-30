"""R232 福海环岸收尾。按四处实格预检，整组可撤。"""
CASES=[('fuhai','深柳读书堂',2110,1244),('fuhai','望瀛洲昆仑石',2225,1330),
       ('fuhai','青云片',3100,1879),('fuhai','接秀山房',3240,1456)]
ROLL='warped_slab[type=top,waterlogged=false]'
WHITE='calcite'
N='polished_diorite_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'
S=N.replace('north','south')
TOP='polished_diorite_slab[type=bottom,waterlogged=false]'
BROW='andesite_slab[type=bottom,waterlogged=false]'
TURF='grass_block[snowy=false]'
APRON='smooth_stone'
CHEEK='polished_diorite'

def layout():
    out={}
    # 绢本西端檐下长卷分三段，短帘及槅扇仍在后，柱身不覆。
    for x in range(2100,2121):
        if x not in (2106,2114):
            out[x,75,1250]=('air',ROLL)
    # 571/48 移存尺寸。宽三格，厚从一格补到两格，保留凹槽及原取景面。
    for z,shoulder in ((1329,S),(1330,WHITE),(1331,N)):
        for y in range(71,75):
            out[2226,y,z]=('air',WHITE)
        out[2226,75,z]=('air',shoulder)
    out[2226,76,1330]=('air',TOP)
    # 571/37 青云片，北缘两段岩足附于原座。留中隙，正面孔眼均保留。
    for x in (3099,3101):
        out[x,71,1877]=('air','andesite')
    out[3099,72,1877]=('air','stone')
    out[3099,73,1877]=('air',BROW)
    out[3101,72,1877]=('air',BROW)
    # 园022 遗址 G 向西两重，台肩按图9比例收出。两级间用原踏，不越漏墙门。
    for z in range(1449,1464):
        d=abs(z-1456)
        for x in (3231,3232,3233):
            if x==3233 or (x==3231 and d>1) or (x==3232 and d>2):
                out[x,68,z]=(TURF,APRON)
        if d>=4:
            out[3233,69,z]=('air',CHEEK if d==4 else APRON)
        if d==4:
            out[3232,69,z]=('air',TOP)
    return out


def apply(A, low, x0=0, z0=0, resolve=None, undo=False):
    if resolve is None:
        from blockstates import sid as resolve
    todo=[]
    for (x,y,z),(u,v) in layout().items():
        if undo:u,v=v,u
        j=z-z0,y-low,x-x0
        if int(A[j])!=resolve(u):
            raise ValueError(('R232 原态不符，未写入',x,y,z,u,int(A[j])))
        todo.append((j,resolve(v)))
    for j,v in todo:A[j]=v
    return len(todo)
