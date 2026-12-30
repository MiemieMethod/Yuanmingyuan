"""R225 只接原桥木构。以冻结底各桥原有枋头、托木和桩为界。
910/114、115、117 辨位。48、49及568/188参斜桥板侧与桥脚。
收角、断面、现有桩下的短承均为推拟。绝不改踏面、水面、柱腿或通舟正跨。
"""
CASES = [
    ('fuhai', '接秀山房南口桥', 3183, 1761),
    ('fuhai', '南屏晚钟东桥', 2967, 1842),
    ('fuhai', '南屏晚钟东桥', 2998, 1842),
    ('fuhai', '别有洞天曲桥', 3150, 1900),
    ('fuhai', '别有洞天曲桥', 3150, 1931),
]
LIP = 'dark_oak_slab[type=top,waterlogged=false]'
def knee(face):
    return 'dark_oak_stairs[facing='+face+',half=top,shape=straight,waterlogged=false]'

# 木栏斜折处的外转一格。东南一处为落岸砂砾，保留。
CORNERS = [(2965,68,1843),(2969,69,1842),(2970,69,1849),(2972,69,1841),
           (2992,69,1843),(2994,69,1835),(2995,69,1842),(2998,68,1834),(2999,68,1841)]
# 各排以现有桩挑横木为起点，接至七处内折望柱与一处升坡折点下方。中间五列通船孔不入。
REACH = [(1888,3148,3146),(1892,3146,3148),(1899,3154,3152),(1903,3152,3154),
         (1910,3151,3154),(1914,3154,3151),(1919,3155,3151),(1923,3151,3155)]
PAIRS = [(3190,68,1751),(3183,69,1761),(3176,68,1770)]

def layout():
    out = {p:('air',LIP) for p in CORNERS}
    for z,beam,post in REACH:
        step=1 if post>beam else -1
        for x in range(beam+step,post+step,step):
            out[x,67,z]=('air',LIP)
    for x,y,z in PAIRS:
        out[x-2,y,z]=('air',knee('west'))
        out[x+2,y,z]=('air',knee('east'))
    return out

def apply(A, low, x0=0, z0=0, resolve=None, undo=False):
    if resolve is None:
        from blockstates import sid as resolve
    todo=[]
    for (x,y,z),(u,v) in layout().items():
        if undo:u,v=v,u
        j=z-z0,y-low,x-x0
        if int(A[j])!=resolve(u):
            raise ValueError(('R225 原态不符，未写入',x,y,z,u,int(A[j])))
        todo.append((j,resolve(v)))
    for j,v in todo:A[j]=v
    return len(todo)
