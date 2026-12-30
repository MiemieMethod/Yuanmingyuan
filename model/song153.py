"""R153 • 仅在成品格上做只读检验，无构建副作用。坐标均为绝对格。"""
from collections import deque

def audit(A,low,ox=0,oz=0):
    """A[z-oz,y-low,x-ox] 需覆盖 X3030..3136 Z2100..2225 Y67..91。"""
    if not __debug__:raise RuntimeError("请启用断言")
    def v(x,y,z):
        assert 3030<=x<=3136 and 2100<=z<=2225 and 67<=y<=91
        return int(A[z-oz,y-low,x-ox])
    def around(x,z):return ((x-1,z),(x+1,z),(x,z-1),(x,z+1))
    def reach(points,start):
        seen={start}
        assert start in points
        dq=deque([start])
        while dq:
            for p in around(*dq.popleft()):
                if p in points and p not in seen:
                    seen.add(p)
                    dq.append(p)
        return seen
    box={(x,z)for x in range(3052,3101)for z in range(2168,2226)}
    caps={(x,z) for x,z in box if v(x,76,z)==23769 and v(x,75,z)==22863}
    a=reach(caps,(3090,2168))
    b=reach(caps,(3077,2225))
    assert len(a)==29 and len(b)==53 and a.isdisjoint(b)and caps==a|b
    assert (3092,2192) in a and (3060,2192) in b
    assert all(v(x,74,z)==6538 and all(v(x,y,z) for y in range(67,77)) for x,z in caps)
    assert all(v(x,y,2192)==6538 for x in (3061,3091)for y in range(69,75))
    lips=[(x,y,z)for x,z in box for y in range(74,77) if v(x,y,z)==11124]
    assert all(any((u,w)in caps and v(u,y,w)==6538 for u,w in around(x,z))for x,y,z in lips)
    assert not any(v(x,y,z)==23769 for x,z in box if (x,z)not in caps for y in range(76,79))
    # 所有墙顶、屋面、檐下实体按六邻面实接地层。只在本次房墙剖面范围检，无树冠伪判。
    def islands(f):
        solid={(x,y,z)for x in range(3048,3106)for z in range(2164,2226)for y in range(67,92)if f(x,y,z)}
        dq=deque(p for p in solid if p[1]==67)
        solid.difference_update(dq)
        while dq:
            x,y,z=dq.popleft()
            for pt in ((x,y+1,z),(x,y-1,z),(x+1,y,z),(x-1,y,z),(x,y,z+1),(x,y,z-1)):
                if pt in solid:
                    solid.remove(pt)
                    dq.append(pt)
        return solid
    floating=islands(v)
    assert not any(3056<=x<=3096 and (2168<=z<=2201 or (x,z)in caps) and y<=82 for x,y,z in floating),sorted(floating)[:6]
    # 梁、檐、脊，及山墙、正背檐唯一两道开口。
    xs=(3061,3067,3072,3080,3085,3091)
    assert all(v(x,y,z)==163 for x in xs for y in (71,72,73) for z in (2187,2197))
    assert all(v(x,75,z)==150 for x in xs for z in range(2187,2198))
    assert all(v(x,74,z)==16 and v(x,75,z) in (148,150)for x in range(3061,3092)for z in (2187,2197))
    assert all(v(x,81,2192)==22863 for x in range(3061,3092))
    assert v(3090,72,2197)==v(3089,72,2197)==9246
    assert all(v(x,y,z)for x in (3061,3091)for z in range(2187,2198)for y in range(70,76))
    for z in (2187,2197):
        assert [x for x in range(3061,3092) if all(not v(x,y,z)for y in range(70,74))]==list(range(3073,3080))
    for x in range(3073,3080):
        assert v(x,69,2185)==7140 and v(x,69,2199)==7120
        assert all(v(x,69,z)in (6,6538)for z in range(2186,2199))
        assert all(not v(x,y,z)for y in range(70,74)for z in range(2185,2200))
        assert all(v(x,68,z) in (6,6538)and all(not v(x,y,z)for y in range(69,73))for z in (2184,2200))
    # 先封明间核墙两侧互不串路，后开明间核双向畅通。范围不越 G1487。
    def open_space(blocked):
        open_cells=set()
        for x,z in box:
            if blocked and z==2187 and 3073<=x<=3079:continue
            if any(all(not v(x,y+h,z) for h in range(2))for y in range(69,73)):open_cells.add((x,z))
        return reach(open_cells,(3057,2184))
    shut=open_space(True)
    opened=open_space(False)
    assert (3076,2200)not in shut and (3076,2200)in opened
    assert (3095,2185)not in shut and (3095,2185)in opened
    assert (3057,2199)in shut and (3072,2203)in shut
    gate={(x,2155)for x in range(3100,3103)}
    bay={(x,2187)for x in range(3073,3080)}
    assert all(v(x,68,z)==6 and all(not v(x,y,z)for y in range(69,73))for x,_ in gate for z in (2154,2155,2156))
    assert all(v(x,73,2155)==177 for x,_ in gate)
    free={(x,z)for x in range(3030,3137)for z in range(2100,2226)
          if any(not v(x,y,z) and not v(x,y+1,z) for y in range(69,73))}
    trials={}
    for label,cut in [('两开',set()),('封明间',bay),('封墙门',gate),('两封',gate|bay)]:
        reached=reach(free-cut,(3040,2171))
        trials[label]={name:p in reached for name,p in (
            ('北阶外',(3076,2184)),('东山外',(3095,2192)),('南阶站',(3076,2213)),('西山外',(3056,2192)),('墙门南站',(3096,2174)))}
    return dict(北帽=len(a),南帽=len(b),贴墙挑石=len(lips),柱数=len(xs)*2,通梁=len(xs),脊长=31,
                明间宽=7,明间最小净高=4,墙门宽=3,墙门最小净高=4,局部收山无旁通=True,闭合试验=trials),caps
