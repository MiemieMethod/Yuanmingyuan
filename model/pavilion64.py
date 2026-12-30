"""濂溪北汊方亭。就原柱头和瓦圈合四面檐木、攒尖小井。檩色与收合方式为推拟。"""
from blockstates import NAME,string,sid
from collections import deque
def pieces():
    out=[]
    for ring,h in [(3,78),(1,79)]:
        for i in range(-ring,ring+1):
            for j in range(-ring,ring+1):
                if max(abs(i),abs(j))!=ring:continue
                if abs(i)==abs(j):k='dark_prismarine'
                else:
                    k=('stripped_spruce_log' if h==78 else 'stripped_dark_oak_log')+'[axis='+('z'if abs(i)==ring else 'x')+']'
                out.append([1146+i,h,681+j,'air',k])
    return out
def lay(A,low,ox=0,oz=0):
    edits=pieces()
    assert len(edits)==32
    for x,y,z,b,c in edits:
        assert not A[z-oz,y-low,x-ox],(x,y,z,string(A[z-oz,y-low,x-ox]))
        if y==78:
            assert NAME[A[z-oz,y-1-low,x-ox]]in ('spruce_planks','dark_prismarine')
        else:
            assert NAME[A[z-oz,y+1-low,x-ox]]=='deepslate_tiles'
    for x,y,z,b,c in edits:A[z-oz,y-low,x-ox]=sid(c)
    return len(edits)
def inspect(A,low,ox=0,oz=0):
    stone={'dark_prismarine','spruce_planks','dark_oak_fence','dark_oak_slab','stripped_spruce_log','stripped_dark_oak_log','stripped_warped_stem','deepslate_tiles','polished_deepslate','deepslate_tile_slab','polished_blackstone','stone_brick_wall'}
    vox={(x,y,z)for x in range(1141,1152)for y in range(73,85)for z in range(676,687)if NAME[A[z-oz,y-low,x-ox]]in stone}
    groups=[]
    while vox:
        p=vox.pop();q=deque([p]);v={p}
        while q:
            x,y,z=q.popleft()
            for k in [(x-1,y,z),(x+1,y,z),(x,y,z-1),(x,y,z+1),(x,y-1,z),(x,y+1,z)]:
                if k in vox:
                    q.append(k);vox.remove(k);v.add(k)
        groups.append((len(v),min(y for x,y,z in v),max(y for x,y,z in v)))
    return sorted(groups,reverse=True)
