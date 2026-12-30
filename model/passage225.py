"""宫门内三平桥。园904文件49的B段在中轴。只改原河面下的局部。"""
TITLE225 = '宫门内三平桥'
CASES225 = (('palace', TITLE225, 1296, 2552),)
# 格心量距，居中对称。B段横5.02、纵2.20米，约10、4格心距。
# 实测只证南北平铺一层。格缝不等于原板缝，灰石色、铺底标高依格推拟。
PRE63 = ((10,) * 11,) * 2 + ((10,10,10,10,10,10,118,118,1,5798,1),) + ((10,) * 11,) * 2
PRE64 = (
    (118,118,10,118,1,118,118,5798,118,118,5798),
    (1,5798,5798,5798,5798,112,5798,5798,118,5798,5798),
    (5798,10,5798,1,5798,1,80,80,80,80,80),
    (5798,118,10,5798,5798,5798,5798,5798,118,5798,118),
    (112,118,5798,5798,1,112,1,1,1,118,118),
)
DELTA225 = tuple((1291+i,y,2550+j,v,w) for y,grid,w in
                 ((63,PRE63,11165),(64,PRE64,80))
                 for j,row in enumerate(grid) for i,v in enumerate(row) if v!=w)

def apply(A, LOW, X=0, Z=0):
    def key(x, y, z):
        k = z-Z, y-LOW, x-X
        if not all(0 <= i < n for i,n in zip(k, A.shape)):
            raise ValueError(('R225越界', x, y, z))
        return k

    def require(x, y, z, v):
        if int(A[key(x,y,z)])!=v:
            raise ValueError(('R225桥下前态不符', x,y,z))

    for x in range(1291,1302):
        for z in range(2550,2555):
            require(x,62,z,10)
            require(x,65,z,80)
            require(x,66,z,0)
            require(x,67,z,0)
            if PRE64[z-2550][x-1291]==80:
                require(x,64,z,80)
    for x in (1290,1302):
        require(x,64,2552,80)
    todo=[]
    for x,y,z,old,new in DELTA225:
        k=key(x,y,z)
        v=int(A[k])
        if v==old:
            todo.append((k,new))
        elif v!=new:
            raise ValueError(('R225底石异态',x,y,z,v,old))
    if todo and len(todo)!=len(DELTA225):
        raise ValueError('R225局部前态混杂')
    for k,v in todo:
        A[k]=v
    return len(todo)
