"""R156 夕霏榭西南斜铺。仅在 studyK 成品层原路面退边，保持墙柱、坡脚和两院原线。"""
# 每列三项为 X、起 Z、逐格原铺。s 为原收边石砖，a 为原路心安山岩。
_RETIRE = (
    (2942,2825,'s'), (2943,2825,'sa'), (2944,2824,'saaa'),
    (2945,2823,'saaas'), (2946,2823,'saaas'), (2947,2825,'as'),
    (2948,2821,'saa'), (2949,2820,'saaas'), (2950,2820,'saaas'),
    (2951,2820,'aaas'), (2952,2821,'as'), (2953,2822,'s'),
)
_EDGE = ((2942,2826),(2943,2827),(2952,2820),(2953,2821))
# 旧铺与西南垣重叠的五个格位已经是墙基，只读拒改。
_ROOT = ((2947,2822),(2947,2823),(2947,2824),(2948,2824),(2948,2825))


def plan(A,low,ox=0,oz=0):
    def get(x,y,z):
        if not (0<=x-ox<A.shape[2] and 0<=z-oz<A.shape[0] and 0<=y-low<A.shape[1]):
            raise ValueError(('局部格窗不足',x,y,z))
        return int(A[z-oz,y-low,x-ox])
    for x,z in _ROOT:
        shaft=[14,1,1,6538] if z<2824 else [6538,1,1,1]
        if [get(x,y,z) for y in range(68,77)]!=[6538,7,*shaft,6538,22863,23769]:
            raise ValueError(('山垣已变，未写',x,z))
    rows=[(x,68,z+j,6 if c=='a' else 6538,9,'退铺复草') for x,z,s in _RETIRE for j,c in enumerate(s)]
    rows.extend((x,68,z,6,6538,'齐边') for x,z in _EDGE)
    if len(set((x,z) for x,y,z,*_ in rows)-set(_ROOT))!=43:
        raise ValueError('表内重叠')
    actual=[]
    for x,y,z,old,new,_ in rows:
        if get(x,67,z)!=10 or get(x,69,z)!=0 or get(x,70,z)!=0:
            raise ValueError(('坡脚或上空已变，未写',x,z))
        actual.append(get(x,y,z))
    if actual==[row[4] for row in rows]:
        return []
    if actual!=[row[3] for row in rows]:
        raise ValueError('夕霏榭西南原铺有改或部分重复，未写')
    return sorted(rows)


def apply(A,low,ox=0,oz=0):
    rows=plan(A,low,ox,oz)
    for x,y,z,old,new,why in rows:
        A[z-oz,y-low,x-ox]=new
    return len(rows)
