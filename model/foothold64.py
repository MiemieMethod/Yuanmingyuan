"""新增小构附近的岸坡踏脚。踏脚为游览需要推拟，不据此认定旧路。"""
from blockstates import NAME,sid,string
stairs={"1521":[[1020,68,2226]],"1596":[[3418,68,2639]],"1680":[[3848,69,2885]],"1957":[[2332,68,422]],"1961":[[63,68,3652],[76,68,3652],[79,68,3651],[84,68,3650]],"1964":[[1146,72,664],[1151,68,690],[1154,69,690]],"1972":[[954,68,1694],[954,68,1695],[956,67,1694],[956,67,1695]],"1976":[[2369,68,3716],[2370,68,3716]]}
bend=[[1178,70,708],[1211,70,730],[1214,69,731],[1225,68,749],[1225,67,752]]
def run(A,low,ref=0,ox=0,oz=0):
    changed=[]
    for k,pts in stairs.items():
        if ref and str(ref)!=k:continue
        for x,y,z in pts:
            step='andesite_slab' if k not in ('1680','1964')or y==72 else 'stone_slab'
            column=A[z-oz,:,x-ox]
            raw=column[y-low]
            assert not raw and not column[y+1-low] and not column[y+2-low],(x,y,z,string(raw))
            assert NAME[column[y-1-low]]in {'grass_block','tuff','moss_block','mossy_cobblestone'}
            assert NAME[column[65-low]]!='water'
            changed.append([x,y,z,'air',string(sid(step))])
    if not ref:
        for x,y,z in bend:
            column=A[z-oz,:,x-ox]
            assert not column[y-low:y+3-low].any() and NAME[column[65-low]]!='water'
            assert NAME[column[y-1-low]]in {'grass_block','moss_block','tuff','mossy_cobblestone','cobblestone','stone','dirt','gravel','andesite','coarse_dirt'}
            changed.append([x,y,z,'air',string(sid('andesite_slab'))])
    for x,y,z,_,v in changed:A[z-oz,y-low,x-ox]=sid(v)
    return changed
