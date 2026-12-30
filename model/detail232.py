"""海晏堂两车房与锡海台下周廊。只在冻结石框空腔内加格心。"""
NAME = "西水车房南门与格窗"
EAST_NAME = "东水车房与双梯"
MID_NAME = "锡海台下周廊"
# 组名、lay62 取样中心、离中线格数、过梁高、实格窗心
PARTS = (
    (NAME, 3969, 19, 78, (3969, 3983)),
    (MID_NAME, 4000, 14, 79, (3990, 3997, 4005)),
    (MID_NAME, 4024, 14, 79, (4019, 4027, 4034)),
    (EAST_NAME, 4055, 19, 78, (4041, 4055)),
)
# dark_oak_fence，左右与相邻梃或实心窗侧石相接，背面原窗不动。
THROUGH, WEST, EAST = 11599, 11615, 11600


def cases(ox=0, oz=0):
    return [('europe', label, x-ox, 648+d*span-oz)
            for label, x, span, top, centers in PARTS for d in (-1, 1)]


def edits():
    rows = []
    for label, x, span, top, centers in PARTS:
        for d in (-1, 1):
            z = 648 + d*span
            for c in centers:
                for y in range(71, top):
                    # 南面三长梃。北面两长梃，中缝仅在横档处作短节。
                    if d < 0 and y % 2:
                        rows.extend([(c-1, y, z, 0, WEST), (c+1, y, z, 0, EAST)])
                    else:
                        rows.extend((u, y, z, 0, THROUGH) for u in range(c-1, c+2))
    return rows


def apply(A,low,ox=0,oz=0):
    todo=[]
    for x,y,z,k,h in edits():
        pos=z-oz,y-low,x-ox
        val=int(A[pos])
        if val==k:todo.append((pos,h))
        elif val!=h:raise ValueError((NAME,x,y,z,k,val,h))
    for pos,h in todo:A[pos]=h
    return len(todo)
