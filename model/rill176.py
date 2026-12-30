"""G1529 折沟。按 studyN 在末段局部收两处浅水头和南肩，不动水位、砌岸和墙栅。"""

def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import NAME, WATER, sid, string
    if not (ox<=1072 and ox+A.shape[2]>1105 and oz<=2719 and oz+A.shape[0]>2851
            and low<=64 and low+A.shape[1]>69):
        raise ValueError('rill176 crop')

    def at(x,y,z):
        return int(A[z-oz,y-low,x-ox])

    for x,z in ((1075,2829),(1094,2723),(1094,2829),(1094,2849),(1105,2851)):
        if at(x,65,z)!=WATER:
            raise ValueError(('rill176 water',x,z))
    edits={}
    def put(x,y,z,old,new):
        k=at(x,y,z)
        if k==sid(new):return
        if k!=sid(old) or (x,y,z) in edits:
            raise ValueError(('rill176 conflict',x,y,z,string(k),old,new))
        edits[x,y,z]=sid(new)

    # 原沟床五格一复，局部改为近末梢偏泥、汇口夹砾的薄层。始终只换原水下第一格。
    def bed(x,z,row):
        for i,ch in enumerate(row,x):
            if ch=='.':continue
            if at(i,65,z)!=WATER:raise ValueError(('rill176 edge',i,z))
            u,v=i-1296,z-2670
            old=('clay','gravel','dirt','clay','stone')[(u*u+v*7+u*v)%5]
            put(i,64,z,old,dict(c='clay',g='gravel',s='sand',r='stone',d='dirt')[ch])
    for z,row in enumerate(('ccd','dcccc','ccc.d','.ccsg','..ss.','..g..',
                            'dr.g.','.grg.','..gg.','..gs.','.cssd','..cc.'),2723):
        bed(1093 if z==2723 else 1092,z,row)
    for z,row in enumerate(('.gcc.','g..cc','gg..d','rg.gs','gg.s.','dgs..','..rg.'),2819):
        bed(1092,z,row)
    for z,x,row in ((2826,1090,'..rgs..'),(2827,1091,'ggrs..'),
                    (2828,1076,'dccc.ssc..grg.cgggr..'),
                    (2829,1075,'cccdccggg..sccgg.rg.c.'),
                    (2830,1076,'cd.ccdr..scc.dg..rs..'),
                    (2831,1091,'ccsgg.'),(2832,1092,'dc..g'),(2833,1092,'.c.rg')):
        bed(x,z,row)
    # 低岸三处顺已有折角露半石。短支末梢、北头可自旧草岸折下，沿脚原有泥砾。
    for x,z,y,old,new in (
        (1089,2834,68,'grass_block','andesite_slab'),
        (1089,2834,67,'dirt','tuff'),
        (1089,2833,67,'grass_block','coarse_dirt'),
        (1089,2832,67,'moss_block','cobblestone_slab'),
        (1089,2832,66,'dirt','andesite'),
        (1072,2828,68,'grass_block','mossy_cobblestone_slab'),
        (1072,2828,67,'dirt','mossy_cobblestone'),
        (1072,2829,68,'grass_block','air'),
        (1072,2829,67,'dirt','moss_block'),
        (1073,2829,67,'moss_block','andesite_slab'),
        (1073,2829,66,'dirt','tuff'),
        (1094,2719,68,'grass_block','andesite_slab'),
        (1094,2719,67,'dirt','tuff'),
        (1094,2720,68,'grass_block','air'),
        (1094,2720,67,'dirt','coarse_dirt'),
        (1094,2721,67,'moss_block','mossy_cobblestone_slab'),
        (1094,2721,66,'dirt','andesite')):
        put(x,y,z,old,new)
    # 原土肩明露的三格重复纹只在西端低滩和两端内角调整，保留原土路高度。
    for z,x,row in ((2827,1075,'tac.gg..aa..tcc.'),(2831,1075,'ct.gg..c.tgg.t..')):
        for i,ch in enumerate(row,x):
            if ch=='.':continue
            u,v=i-1296,z-2670
            old=('gravel','andesite','tuff','clay','tuff','cobblestone')[(3*u+u*v+v*v)%6]
            put(i,66,z,old,dict(a='andesite',c='clay',g='gravel',t='tuff')[ch])
    # 把一格一换的草苔间纹收成湿岸小丛，土脚高度不改。
    for z,row in ((2826,'mmm.ggg.mm.tgmm'),(2832,'tggg..mm.gg.tm')):
        for x,ch in enumerate(row,1074):
            if ch=='.':continue
            put(x,67,z,'moss_block' if x%2 else 'grass_block',
                dict(t='tuff',m='moss_block',g='grass_block')[ch])
    for (x,y,z),k in edits.items():
        A[z-oz,y-low,x-ox]=k
        if book is not None:book.append([x,y,z,k])
    return len(edits)
