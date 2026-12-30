"""大东门侧踏道内缘落脚。以既有阶口和路边定宽，不改中路、外岸和墙。"""
NAME205='长春园大东门'
CASES205=[('enclosure', NAME205, 5088, 1486)]

def delta205():
    # 东西两面镜向。各取现有侧阶紧邻石路的一列，不占已走的侧阶中央列。
    for z in (1478,1494):
        for s in (-1,1):
            for d in range(9,13):
                # 阶下及边头压脚用石砖，最贴踏步的露面接磨光面。
                yield (5088+s*d,68,z,9,7 if d==11 else 6538)

def apply(A,LOW,X=0,Z=0):
    changes=tuple(delta205())
    cur=[int(A[z-Z,y-LOW,x-X])for x,y,z,b,v in changes]
    if cur==[v for x,y,z,b,v in changes]:
        return 0
    if cur!=[b for x,y,z,b,v in changes]:
        raise ValueError('大东门侧踏道与 R205 前态不合')
    for x,y,z,_,v in changes:
        A[z-Z,y-LOW,x-X]=v
    return len(changes)
