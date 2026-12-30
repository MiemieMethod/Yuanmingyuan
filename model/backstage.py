"""逐格检查戏台与罩门两桥。以合成后的存档地形为准，不跨水或自动跳跃。"""
import json
from pathlib import Path
from collections import deque
from compose import region_box,LOW,CACHE
import blockstates as bs
DIR={'north':(0,-1),'south':(0,1),'west':(-1,0),'east':(1,0)}
def has_floor(g,p):
    x,h,z=p
    k=g(x,h-1,z)
    return bs.STAND[k] and bs.PASS[g(x,h,z)] and bs.PASS[g(x,h+1,z)]
def walk_leg(g,p,q,slack):
    x,y,z=p
    a,b,c=q
    reach={p:None}
    seek=deque([p])
    if not has_floor(g,p) or not has_floor(g,q):return []
    while seek:
        t=seek.popleft()
        if t==q:
            path=[]
            while t is not None:
                path.append(t)
                t=reach[t]
            return path[::-1]
        X,Y,Z=t
        for face,(u,v) in DIR.items():
            i,j=X+u,Z+v
            if i<min(x,a)-slack or i>max(x,a)+slack or j<min(z,c)-slack or j>max(z,c)+slack:continue
            for h in (Y,Y-1,Y+1):
                r=(i,h,j)
                if r in reach or h<min(y,b)-1 or h>max(y,b)+1 or not has_floor(g,r):continue
                if h!=Y:
                    (U,V,W),(I,H,J)=(t,r) if h>Y else (r,t)
                    k=g(I,V,J)
                    if not bs.PASS[g(U,V+2,W)] or not bs.STAIR[k] or bs.PROP[k]['half']!='bottom' or DIR[bs.PROP[k]['facing']]!=(I-U,J-W):continue
                reach[r]=t
                seek.append(r)
    return []
def route(name,points,slack=3):
    a=min(p[0] for p in points)-slack-2
    b=min(p[2] for p in points)-slack-2
    c=max(p[0] for p in points)+slack+3
    d=max(p[2] for p in points)+slack+3
    A=region_box(a,b,c,d)
    def g(x,y,z):return A[z-b,y-LOW,x-a]
    paths=[]
    errors=[]
    for P in (points,points[::-1]):
        path=[P[0]]
        for p,q in zip(P,P[1:]):
            leg=walk_leg(g,p,q,slack)
            if not leg:
                errors.append([p,q,[[[x,y,z],*[bs.string(int(g(x,h,z))) for h in range(y-1,y+2)]]for x,y,z in (p,q)]])
            path.extend(leg[1:])
        paths.append(path)
    print(name,[len(p)-1 for p in paths],errors[:len(errors)//2+1])
    return dict(name=name,points=points,paths=paths,errors=errors,steps=[len(p)-1 for p in paths])
def audit():
    paths=[route('清音阁扮戏楼至地井',[(1932,71,1358),(1932,66,1352),(1932,66,1346),(1928,66,1345),(1928,66,1323),(1932,66,1321)]),
           route('乐奏均天扮戏房经地井至西梯',[(4296,71,1428),(4296,71,1417),(4296,71,1414),(4296,65,1408),(4296,65,1394),(4296,65,1390),(4296,65,1394),(4288,65,1394),(4288,65,1398),(4288,71,1404),(4288,71,1405),(4290,71,1405),(4290,71,1401)])]
    for face,sgn in [('西',-1),('东',1)]:
        u=1296+141*sgn
        x=1296+97*sgn
        paths.append(route(face+'朝房口过桥至罩门',[(u,69,2570),(u,69,2549),(x,69,2549),(x,69,2548),(x,70,2536),(x,69,2529),(x,69,2522),(x,69,2500)],2))
        paths.append(route(face+'罩门前至中路',[(x,69,2522),(1296+7*sgn,69,2522),(1296,69,2522)],2))
    dest=CACHE.with_name(CACHE.name.replace('stage','audit'))
    dest.mkdir(exist_ok=True)
    (dest/'backstage.json').write_text(json.dumps(paths,ensure_ascii=False),encoding='utf8')
    if any(t['errors']for t in paths):raise SystemExit(1)
if __name__=='__main__':audit()
