"""曲院风荷西堤横桥。910/161、故宫河图及样1704取位。
形制未详，取可撤的露板、齐边木、双岸各二级。保留长岛西桥廊与水下原状。
"""
CASES=[('west','曲院风荷西堤横桥',1814,1764),('west','曲院风荷西堤横桥',1845,1764)]
states={0: 'air', 6: 'andesite', 7: 'polished_andesite', 9: 'grass_block[snowy=false]', 16: 'spruce_planks', 148: 'dark_oak_log[axis=x]', 150: 'dark_oak_log[axis=z]', 162: 'stripped_spruce_log[axis=x]', 164: 'stripped_spruce_log[axis=z]', 2005: 'grass', 2006: 'fern', 2075: 'dandelion', 2083: 'white_tulip', 7717: 'spruce_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]', 7737: 'spruce_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'}
prior={(1811, 68, 1764): 2075, (1813, 67, 1764): 2005, (1842, 67, 1764): 2005, (1844, 68, 1765): 2005, (1844, 68, 1766): 2083, (1845, 68, 1766): 2006, (1846, 68, 1763): 2075, (1847, 68, 1764): 2006, (1847, 68, 1765): 2005, (1848, 68, 1764): 2083, (1848, 68, 1765): 9}

def geometry():
    # 长岛上的坡路先下到草地，桥东三格接堤。临水不下桩，连续三梁承板。
    g={}
    for x in range(1810,1849):
        for j in range(-2,3):
            z=1764+j
            edge=abs(j)==2
            if x<1813 or x>1845:
                if not edge:g[x,68,z]=7 if j==0 else 6
                continue
            if x<1816 or x>=1841:
                if (x==1813 and j!=-2) or x in (1814,1815,1841,1842) or (x==1843 and j!=2):
                    g[x,67,z]=6
                g[x,68,z]=7 if x in (1815,1841) or not edge else 6
            if x<=1815 or x>=1842:
                g[x,69,z]=162 if edge else 7737 if x==1813 else 7717 if x==1845 else 164 if x in (1815,1842) else 16
            else:
                if j%2==0:g[x,69,z]=148
                elif x in (1816,1820,1825,1830,1835,1840,1841):g[x,69,z]=150
                g[x,70,z]=162 if edge else 7737 if x==1816 else 7717 if x==1841 else 164 if x in (1817,1840) else 16
    return g

def layout():
    return {p:(states[prior.get(p,0)],states[k]) for p,k in geometry().items()}

def apply(A, low, x0=0, z0=0, resolve=None, undo=False):
    if resolve is None:
        from blockstates import sid as resolve
    todo=[]
    for (x,y,z),(u,v) in layout().items():
        if undo:u,v=v,u
        j=z-z0,y-low,x-x0
        if int(A[j])!=resolve(u):
            raise ValueError(('R226 原态不符，未写入',x,y,z,u,int(A[j])))
        todo.append((j,resolve(v)))
    for j,v in todo:A[j]=v
    return len(todo)
