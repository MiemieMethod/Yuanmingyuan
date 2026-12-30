"""海岳开襟。仅在原西屋两桁和四埠直边与圆岸之间收头。"""
AXES=((-1,0),(0,-1),(0,1),(1,0))
CASES=[('changchun','海岳开襟岛西三间',3683,1244)]
CASES += [('changchun','海岳开襟四码头',3736+79*dx,1244+79*dz) for dx,dz in AXES]
POST='stripped_mangrove_log[axis=y]'
LIP={u:'quartz_stairs[facing='+face+',half=bottom,shape=straight,waterlogged=false]'
     for u,face in (((0,-1),'north'),((0,1),'south'),((-1,0),'west'),((1,0),'east'))}
PALETTE={'air':0,POST:184,**{k:9111+20*i for i,k in enumerate(LIP.values())}}

def edits217():
    # 沿原腰枋补短承，避外山墙、四道既有柱和上檐斜脊。
    for x in (3679,3687):
        for z in (1236,1244,1252):
            yield x,85,z,'air',POST
    # 登台纵向为 r，侧边为 t。短压边低面对埠，湖面高，留原有侧向半步。
    for dx,dz in AXES:
        for sign in (-1,1):
            nx,nz=-dz*sign,dx*sign
            yield 3736+79*dx+15*nx,69,1244+79*dz+15*nz,'air',LIP[nx,nz]

def apply(grid,low,ox=0,oz=0):
    from blockstates import sid
    delta={}
    for x,y,z,old,new in edits217():
        k=z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(k,grid.shape)):
            raise IndexError(('hy217',x,y,z))
        v=int(grid[k])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('hy217',x,y,z,v,old))
        delta[k]=sid(new)
    for k,v in delta.items():
        grid[k]=v
    return len(delta)
