"""春和镇西汊三处干岸。只在原有坎下补半级，不占水面，不动旧板、栏、檐或门。"""
BRIDGE209='春和镇西桥'
HOUSE209='春和镇西汊南弯岸屋'
CASES209=[('enclosure',BRIDGE209,2019,1977),('enclosure',BRIDGE209,2085,1978),('enclosure',HOUSE209,2041,2142)]

def _steps209():
    # 西堍从南端栏柱外转入堤梢。先平顺西侧窄边，向南两排下坎错一格。
    west=[(2017,68,z) for z in range(1974,1977)]+[(2017,67,1978)]
    west.extend([(2018,68,1977),(2018,67,1979),(2019,68,1978),(2019,67,1980)])
    # 东堍南沿有高、中、低三个干面，顺原地面降两级。
    east=[(x,y,z) for x in (2084,2085) for y,z in ((68,1977),(67,1979))]
    # 岸屋西南，踏面随岸向西南逐列错开。原岸脚、草面、树木均保留。
    bank=[(x,y,z)for z in (2141,2142)for x,y in ((2036-(z-2141),67),(2041-(z-2141),68))]
    return tuple((x,y,z,0,13998)for x,y,z in sorted(west+east+bank))
DELTA209=_steps209()

def apply(A,LOW,X=0,Z=0):
    state=[int(A[z-Z,y-LOW,x-X]) for x,y,z,b,v in DELTA209]
    if all(t==v for t,(*_,v)in zip(state,DELTA209)):return 0
    for t,(x,y,z,b,v)in zip(state,DELTA209):
        if t!=b:raise ValueError(('西汊试装前态',x,y,z,b,t))
        if int(A[z-Z,y-LOW-1,x-X])not in (1,6,9,11,14,118,20940,22388):
            raise ValueError(('西汊岸脚',x,y-1,z))
    for x,y,z,b,v in DELTA209:A[z-Z,y-LOW,x-X]=v
    return len(DELTA209)
