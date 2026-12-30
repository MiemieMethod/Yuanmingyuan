"""涵虚朗鉴东山腰。只接陆上方亭石座周围的山肩和南路下口。"""
CASES = [('fuhai', '东山腰方亭', 3248, 1088)]
GRASS = 'grass_block[snowy=false]'
HALF = 'andesite_slab[type=bottom,waterlogged=false]'
MAT = dict(a='andesite', t='tuff', s='stone', c='cobblestone',
           m='mossy_cobblestone', g=GRASS, d='dirt', h=HALF)
# Z，首 X，逐列自原草面上方起；- 为旧石、阶面或留口。不抹掉横过的低路。
BEDS = (
    # 北路内弯与北侧土冈余坡。亭北口沿 X3247..49 下折。
    (1075,3243,'g g g g g g g'),
    (1076,3243,'g dg dg dg dg g g g'),
    (1077,3241,'h a ah tg dg dg tg dg ta g'),
    (1078,3250,'ag g'),
    (1079,3250,'dg tg g'),
    (1080,3250,'ta ta tg g'),
    (1081,3241,'h a tg tg ta ath - - - tat ta dg tg g'),
    (1082,3242,'a tg tma - tsah - - - - atg tat ta ah'),
    # 西坡在既有下径之前收窄。留出台缘浅色压石，不抬台，不截下径。
    (1083,3241,'sg sta'),
    (1084,3240,'g dg atg'),
    (1085,3240,'g dg ddg'),
    (1086,3242,'tag'),
    (1087,3241,'g ddg'),
    (1088,3241,'g dg'),
    (1089,3242,'ag'),
    (1090,3241,'th sta'),
    (1091,3240,'h ta tma'),
    (1092,3240,'g tg stg'),
    (1093,3241,'g ta'),
    # 东肩与山后夹径。经 X3255..57 向南出坳。
    (1083,3254,'stg g'),
    (1084,3254,'tg'),
    (1085,3254,'tah'),
    (1086,3254,'ta'),
    (1087,3254,'tg'),
    (1088,3254,'ag'),
    (1089,3254,'ta'),
    (1090,3254,'ah'),
    (1091,3254,'tg'),
    (1092,3254,'ta'),
    (1093,3254,'stm'),
    # 亭南旧石下脚，两股各退，不遮中阶。X3245 及 Z1094 西半为旧线 579。
    (1094,3246,'tmsh - - - sta - - - stg'),
    (1095,3241,'tg - - sta - tma - - - - tam - ta a'),
    (1096,3242,'g tg - - ta'),
    (1097,3243,'g - - ag'),
    (1098,3246,'g'),
    # 旧石道末端到坳底相差一格。搁半级踏石，原径的三列同宽。
    (1099,3255,'h h h'),
)


def layout():
    out = {}
    for z, x0, strip in BEDS:
        for x, col in enumerate(strip.split(), x0):
            if col == '-':
                continue
            assert (x,68,z) not in out and 'h' not in col[:-1]
            out[x,68,z] = (GRASS, 'dirt' if col[0] in 'gd' else 'stone' if col[0] == 't' else 'tuff')
            for y, token in enumerate(col,69):
                out[x,y,z] = ('air', MAT[token])
    # 旧苔面和凝灰岩根不换。南阶东侧凹角续卧石，东侧低路向北再落半级。
    for x,z,course in ((3250,1095,"tm"),(3255,1088,"h")):
        for y,token in enumerate(course,69):
            assert (x,y,z) not in out
            out[x,y,z] = 'air', MAT[token]
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    edits = []
    for (x,y,z),(before,after) in layout().items():
        idx = z-z0, y-low, x-x0
        if int(A[idx]) != resolve(before):
            raise ValueError(('R202 东山腰旧格不符',x,y,z,before,int(A[idx])))
        edits.append((idx,resolve(after)))
    for idx,block in edits:
        A[idx] = block
    return len(edits)
