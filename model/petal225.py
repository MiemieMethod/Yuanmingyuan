"""R225 镂月开云。沿用两厢与原株根，转夏叶，补高低石台与粉墙前峰石。"""
CASES = tuple(('lake', '镂月开云', x, z)
              for x,z in ((1612,2149),(1643,2149),(1608,2064),(1648,2064),
                          (1603,2096),(1651,2096),(1682,2096)))
# studyQ 原树冠逐层位图，从西北格起逐行向东，11列。只在确定原叶处换季。
CANOPY = {
    1608:(0x0,0x603806007b076038020,0x180700b217cb4be76c47e0f603c000,
          0x280f81be3fefefcfffefe8bf05e020,0x701f61de27c0f11e2681f81f000,
          0x401c03c07804000,0x2000000000),
    1648:(0x200f01c018020000000000000,0x380f81903e038000000000000,
          0x280700f01c028000000000000,0x300701af146378060de16c6f0b6020,
          0x180ff9bf3d63fc0e1fe1e86f87f0f0,0x806d1ff1de138060fc3f87f07e040,
          0x20064018000000040000a000000),
}
GREEN = 'oak_leaves[distance=7,persistent=true,waterlogged=false]'
PINK = 'cherry_leaves[distance=7,persistent=true,waterlogged=false]'
PETALS = 'pink_petals[facing=north,flower_amount=4]'
SLAB = 'andesite_slab[type=bottom,waterlogged=false]'


def plan():
    entries = {}

    def put(x, y, z, new, old='air'):
        if old == new or (x, y, z) in entries:
            raise ValueError((x, y, z))
        entries[x, y, z] = old, new

    # 花台高处背石托根，低处草叶透空。保留明间及四道横向赏花空隙。
    for side in (-1,1):
        for row in range(4):
            z = 2143+4*row
            for col in range(9-int(row>1)):
                x = 1628+side*(5+3*col)
                high = col in ((2,3,6),(1,4,5),(2,5,6),(3,))[row]
                tip = 1 if (row+col+side)%3 else -1
                for dx in (-1,1):
                    if col==8 and row==1 and dx==side:
                        continue  # 两头旧峰石
                    raised = high and dx==tip
                    put(x+dx,69,z, 'tuff' if raised else GREEN, 'peony[half=lower]')
                    put(x+dx,70,z, GREEN if raised else 'air', 'peony[half=upper]')
                if col==8 and row==1:
                    continue
                put(x,69,z+1, SLAB if high else ('air' if (x,z)==(1654,2143) else 'fern'), PETALS)
                if high:
                    put(x,69,z,'andesite' if col%2 else 'cobblestone')
                    put(x+tip,69,z+1,'tuff' if row%2 else SLAB)
                elif (col+row+side)%4==0 and (x,z)!=(1654,2143):
                    put(x,69,z, SLAB)
    for cx,levels in CANOPY.items():
        for y,mask in enumerate(levels,75):
            for bit in range(121):
                if mask >> bit & 1:
                    put(cx-5+bit%11,y,2059+bit//11,GREEN,PINK)
    # 绢本第四景。两段粉墙南脚，东门夹石，留门扇、横径与松根。
    for x,z,h,dx in ((1597,2089,4,1),(1606,2088,2,-1),
                     (1651,2089,3,-1),(1664,2089,3,1),(1674,2089,5,-1)):
        for j in range(h):
            put(x,69+j,z, 'tuff' if j in (0,2) else 'andesite')
        for j in range(max(1,h-2)):
            put(x+dx,69+j,z, 'stone' if j==0 else 'tuff')
        put(x-dx,69,z,SLAB)
        put(x+dx*2,69,z,SLAB)
        if h>2:
            put(x,69,2089 if z==2088 else 2088,'cobblestone')
            put(x+dx,69+h-2,z,SLAB)
    return entries


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R225 outside window", x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(("R225 baseline differs", x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)
