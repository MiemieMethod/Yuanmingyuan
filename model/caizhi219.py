'''采芝径西崖，保留池东两级原有踏面和亭基石。studyQ 合成末段。'''
NAME = '采芝径西崖跌泉'
PANES = [('north', NAME, 2237, 636)]
NAMES = {1:'stone', 6:'andesite', 10:'dirt', 80:'water[level=0]',
         5946:'white_stained_glass', 5949:'light_blue_stained_glass', 20940:'tuff'}


def plan():
    cells = {}
    def column(x,y,before,after):
        if len(before) != len(after):
            raise ValueError((x,y))
        for j,(b,a) in enumerate(zip(before,after)):
            cells[x,y+j,636] = (NAMES[b],NAMES[a])

    # 从原石唇下出，先跌、再向西，转入崖脚。白色和浅蓝玻璃把水帘约束在原崖面。
    column(2238,68,[20940,20940,1,1,20940],[80]*5)
    column(2237,65,[10,10,20940,6,20940,20940,1,1],[80]*4+[5946]+[5949]*3)
    # 保留两列原有踏面 (2236,68) 与 (2235,67)，贴水小口在下一级，同水面通池。
    column(2236,65,[10,10,10],[80]*3)
    column(2235,65,[10,10],[80,5949])
    return cells


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    delta = []
    for (x,y,z), (before,after) in plan().items():
        if not (0 <= z-oz < A.shape[0] and 0 <= y-low < A.shape[1] and 0 <= x-ox < A.shape[2]):
            raise IndexError((x,y,z))
        old = int(A[z-oz,y-low,x-ox])
        new = int(resolve(after))
        if old == new:
            continue
        if old != resolve(before):
            raise ValueError(('采芝径西崖跌泉原态不符', x,y,z,old,before))
        delta.append([x,y,z,old,new])
    for x,y,z,_,new in delta:
        A[z-oz,y-low,x-ox] = new
    if book is not None:
        book.extend(delta)
    return len(delta)
