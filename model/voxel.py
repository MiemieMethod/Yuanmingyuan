"""圆明三园 • Java 1.20.1 组装用整数格坐标及分区缓冲。"""
from __future__ import annotations
from functools import lru_cache
from itertools import product
from operator import index
from sys import intern


def P(u, v):
    """总平面像素 -> Minecraft 东、南向世界坐标。"""
    return int(round((u-64)*4)), int(round((v-288)*4))


@lru_cache(maxsize=65536)
def canonical(state):
    if not isinstance(state, str) or not state:
        raise ValueError(f'方块状态无效 {state!r}')
    return intern(str(state).removeprefix('minecraft:'))


class B:
    def __init__(self):
        self.blocks = {}
        self.marks = []
        self.lands = []
        self.waters = []
        self.labels = {}

    def plaque(self, x, y, z, label, facing='south', wood='dark_oak'):
        """Add one historically justified wall tablet in front of a full backing block."""
        if facing not in ('north','east','south','west'):
            raise ValueError(facing)
        if isinstance(label,str):
            label=('',label,'','')
        assert len(label)<=4
        self.labels[int(x),int(y),int(z)]=tuple(label)
        self.set(x,y,z,wood+'_wall_sign[facing='+facing+']')

    def set(self, x, y, z, state):
        self.blocks[index(x), index(y), index(z)] = canonical(state)

    def get(self, x, y, z):
        return self.blocks.get((x,y,z))

    def fill(self, x1, y1, z1, x2, y2, z2, state):
        x1, x2 = sorted((index(x1), index(x2)))
        y1, y2 = sorted((index(y1), index(y2)))
        z1, z2 = sorted((index(z1), index(z2)))
        v = canonical(state)
        cells = product(range(x1,x2+1),range(y1,y2+1),range(z1,z2+1))
        if (x2-x1+1)*(y2-y1+1)*(z2-z1+1) < 120000:
            self.blocks.update(dict.fromkeys(cells, v))
        else:
            for key in cells:
                self.blocks[key] = v

    def line(self, x1, y1, z1, x2, y2, z2, state):
        x1, y1, z1, x2, y2, z2 = map(index,(x1,y1,z1,x2,y2,z2))
        if (x1==x2)+(y1==y2)+(z1==z2)>=2:
            return self.fill(x1,y1,z1,x2,y2,z2,state)
        dx,dy,dz = x2-x1,y2-y1,z2-z1
        n = max(abs(dx),abs(dy),abs(dz))
        v = canonical(state)
        for i in range(n+1):
            self.blocks[round(x1+i*dx/n),round(y1+i*dy/n),round(z1+i*dz/n)] = v

    def mark(self, name, x, y, z):
        self.marks.append((str(name), int(x), int(y), int(z)))

    def branch(self, x1, y1, z1, x2, y2, z2, state):
        """枝干或栏杆沿面相连。与 line 不同，不只靠棱角相触。"""
        p=list(map(index,(x1,y1,z1)))
        q=list(map(index,(x2,y2,z2)))
        v=canonical(state)
        n=max(1,*[abs(a-b) for a,b in zip(p,q)])
        old=p.copy()
        self.blocks[tuple(old)]=v
        for i in range(1,n+1):
            for j in (0,2,1):
                a=round(p[j]+(q[j]-p[j])*i/n)
                if old[j]!=a:
                    old[j]=a
                    self.blocks[tuple(old)]=v

    def land(self, x1, z1, x2, z2, y=68):
        self.lands.append((min(x1,x2),min(z1,z2),max(x1,x2),max(z1,z2),int(y)))

    def water(self, x1, z1, x2, z2):
        self.waters.append((min(x1,x2),min(z1,z2),max(x1,x2),max(z1,z2)))
