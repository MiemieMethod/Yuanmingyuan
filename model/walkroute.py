"""复走逐格路线。读合成后的体素或由 Java 版存档独立解出的碰撞方块。"""
import os,json,math,sys
from pathlib import Path
from anvil import LOW
from stage import CACHE,W,L
from walkshape import Walkable,EPS,HIGH
ROOT=Path(__file__).resolve().parent
v=CACHE.name.removeprefix('stage')
AUDIT=ROOT/'tmp'/('audit'+v)
DEST=ROOT/'tmp'/('edition'+v)
WORLD=DEST/'圆明三园·复原游览'
def read(p):
    return json.loads(Path(p).read_text('utf-8-sig'))
def guard():
    if (ROOT/'PAUSE').exists():raise InterruptedError()
def clean(x):
    return round(x) if x==round(x) else x
def maps():
    from compose import region_box
    def load(x,z,X,Z):
        return Walkable(region_box(x,z,X+1,Z+1,CACHE/'lettergrid')[:,60-LOW:119-LOW],x,z,60)
    return load
def jump(w,p,q):
    # 仅用于两端指定跳级。对起跳格、相邻目标格及扫过区间，要求起跳上方留足 1.26 格。
    if abs(p[1]-q[1])!=1:return False
    a,b=(p,q)if p[1]<q[1]else(q,p)
    if (a,b)not in [((2692,69,3080),(2693,70,3080)),((2694,70,3080),(2695,71,3080)),((2764,69,3080),(2763,70,3080)),((2762,70,3080),(2761,71,3080))]:return False
    low=a[1];top=b[1]
    seq=w.track(min(a[0],b[0]),a[2],0)
    if a[0]>b[0]:seq=seq[::-1]
    for ix,vs in enumerate(seq):
        if not any(low<=y<=top and cap>=low+1.26+HIGH and (ix or y==low) and (ix!=len(seq)-1 or y==top)for y,cap in vs):return False
    return True
def verify(w,route,line_no):
    leaps=[]
    assert len(route)==len(set(route)),(line_no,'重复脚位')
    for i,(p,q)in enumerate(zip(route,route[1:])):
        dx,dz=q[0]-p[0],q[2]-p[2]
        assert abs(dx)+abs(dz)==1
        t=w.step(p,dx,dz)
        if t!=q:
            assert v.isdecimal() and int(v)<64 and line_no==1 and jump(w,p,q), (line_no,i,p,q,'got',t,w.at(p[0],p[2]),w.at(q[0],q[2]))
            if p[1]<q[1]:leaps.append(i)
    # 旧版南湖西岸桥中央保留整级。自第54版起，中间一列同两旁一并做足五格踏步。
    legacy=v.isdecimal() and int(v)<64
    assert len(leaps)==(2 if legacy and line_no==1 else 0)
    return leaps
def generate(load=None,seq=None):
    if load is None:load=maps()
    data=ROOT/'data'
    first=read(data/'walk-first.json')
    routes=read(data/'walk-tracks.json')
    rows=(data/'walk-text.tsv').read_text('utf-8-sig').strip().splitlines()
    assert len(rows)==len(routes)+len(first)
    book=read(AUDIT/'register.json')
    output=[]
    for j,line in enumerate(rows,1):
        if seq and j not in seq: continue
        guard()
        name,a,b,x,y,aw,bw,note=line.split('\t')
        ids=[int(x),int(y)]
        for n in ids:assert book[n-1]['id']==n and book[n-1]['place'],(n,name)
        old=j<=len(first)
        if old:
            paths=[[tuple(p)for p in way]for way in first[name]]
            points=paths[0]+paths[1]
        else:points=[(x,y,z)for x,z,y in routes[j-len(first)-1]]
        X,Y,Z=zip(*points)
        # 西北门外桥起步距存档西界两格。只裁读取余量，不裁走线和整个人物碰撞体。
        assert 0<=min(X)<=max(X)<W and 0<=min(Z)<=max(Z)<L,(j,min(X),min(Z),max(X),max(Z))
        w=load(max(0,min(X)-3),max(0,min(Z)-3),min(W-1,max(X)+3),min(L-1,max(Z)+3))
        if not old:
            p=w.line(points)
            paths=[p,p[::-1]]
        assert paths[1][0]==paths[0][-1] and paths[1][-1]==paths[0][0] and len(paths[0])==len(paths[1])
        leaps=[verify(w,p,j)for p in paths]
        way=[[[clean(c) for c in pp] for pp in p]for p in paths]
        t=dict(no=j,name=name,ends=[a,b],ids=ids,steps=len(paths[0])-1,paths=way,jumps=leaps,tips=[aw,bw],note=note,ys=[min(q[1]for q in paths[0]),max(q[1]for q in paths[0])])
        output.append(t)
        print(j,name,t['steps'],t['ys'],flush=True)
    return output
if __name__=='__main__':
    out=generate(seq={int(s)for s in sys.argv[1:]})
    if len(sys.argv)==1:
        (AUDIT/'walk-all.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
        for e in out[:3]:
            dest=AUDIT/(e['name']+'.json')
            doc=dict(e,steps=[e['steps']]*2,errors=[],rise=[[p[i]+p[i+1]for i in jumps]for p,jumps in zip(e['paths'],e['jumps'])])
            dest.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
        print(len(out),'routes',sum(e['steps'] for e in out)*2,'steps')
