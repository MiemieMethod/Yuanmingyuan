"""从最终区块重解四门，逐节点验 0.6 × 1.8 格玩家的双向通行。"""
import hashlib,math,json,sys,zipfile
from collections import deque,defaultdict,Counter
from rotundabase import work,tab,check,ROOT,CACHE
from volume import Volume,folder
from walkshape import Walkable
def get(f):return json.loads(f.read_text('utf8'))
def dump(f,o):f.write_text(json.dumps(o,ensure_ascii=False,allow_nan=False,separators=(',',':')),'utf8')
def digest(b):return hashlib.sha256(b).hexdigest()
four={'S':(3500,69,545),'N':(3500,69,366),'W':(3442,69,477),'E':(3558,69,477)}
core=(3500,73,478)
D=[(0,-1),(1,0),(0,1),(-1,0)]
ids=[73,74,75,76,230,240,241,242,243,244]
def zone(x,z):return 3442<=x<=3558 and 368<=z<=545 or (abs(x-3500)<=2 and 366<=z<368)
def flood(v,allpaths):
    w=Walkable(v.grid,v.bounds[0],v.bounds[2],v.bounds[1])
    seen={core:0}
    adj={};queue=deque([core])
    exitset=[]
    while queue:
        p=queue.popleft()
        idx=seen[p]
        if idx%4096==0:check()
        adj[p]=[None]*4
        for i,(u,t)in enumerate(D):
            q=w.step(p,u,t)
            if not q or not(68.99<=q[1]<=78)or w.step(q,-u,-t)!=p:continue
            if not zone(q[0],q[2]):
                exitset.append((p,q));continue
            adj[p][i]=q
            if q not in seen:
                seen[q]=idx+1;queue.append(q)
    print('BFS',len(adj),len(set((x,z)for x,y,z in adj)),len(exitset),[(k,seen[p])for k,p in four.items()])
    levels=defaultdict(list)
    for x,y,z in adj:levels[(x,z)].append(y)
    double=[(xz,sorted(ys))for xz,ys in levels.items()if len(ys)>1]
    print('overlap',len(double),Counter(tuple(y)for k,y in double).most_common(8),double[:3])
    assert max(map(len,levels.values()))<=4
    def path(p):
        walk=[p]
        while seen[p]:
            p=next(a for a in adj[p]if a and seen[a]==seen[p]-1)
            walk.append(p)
        return walk
    ports={}
    for label,p in four.items():
        x,y,z=p
        span=[(x+u,y,z) if label in 'SN' else (x,y,z+u)for u in range(-2,3)]
        assert all(v in adj for v in span)
        ports[label]=[seen[q]for q in span]
    print('Ports',ports,'ext',exitset[:2])
    assert len(exitset)==20
    edgepts=set()
    for k,(x,y,z)in four.items():
        for i in range(-2,3):
            edgepts.add((x+i,y,z)if k in 'SN'else(x,y,z+i))
    assert {e[0]for e in exitset}==edgepts
    assert all(sum(abs(a-b)for a,b in zip(p,q))==1 for p,q in exitset)
    pids={p:k for k,p in enumerate(adj)}
    table=[];skips=[]
    for p,j in pids.items():
        row=adj[p]
        assert all(not q or adj[q][(i+2)%4]==p for i,q in enumerate(row))
        choices=[k for k,q in enumerate(row)if q and seen[q]==seen[p]-1]
        if choices:
            # 避免长距离大斜线在每格反复换向。在同为最短路的选项中，优先连续直行。
            k=max(choices,key=lambda k:sum(1 for a in range(1,2)if adj[row[k]][k]and seen[adj[row[k]][k]]==seen[p]-2))
            for i in choices:
                if table[pids[row[i]]][4]==i:k=i;break
        else:
            assert p==core;k=4
        table.append([*p,seen[p],k,*[pids.get(q,-1)for q in row]])
    for idx,line in enumerate(table):
        if not idx:assert line[4]==4;continue
        assert line[5+line[4]]>=0 and table[line[5+line[4]]][3]==line[3]-1
    # 每一条连续通行线均按实存地形核算，额外校验十条导览。
    routes=[]
    for i in ids:
        r=allpaths[i-1];p=list(map(tuple,r['paths'][0]))
        assert r['no']==i and w.reverse(p) and w.reverse(p[::-1])and tuple(p[-1])==tuple(r['paths'][1][0])
        if 73<=i<=76:
            assert seen[p[0]]==len(p)-1 and p[-1]==core
            assert all(q in adj[t] for t,q in zip(p,p[1:]))
        pos=[pids.get(q,-1)for q in p]
        routes.append(dict(id=i,title=r['name'],ends=r['ends'],length=len(p)-1,points=p,index=pos,tip=r['tips']))
    probes=[]
    for name,x,y,z,x0,z0,x1,z1 in get(ROOT/'data/maze39.json'):
        ban={p for p in adj if x0<=p[0]<=x1 and z0<=p[2]<=z1}
        pt=(x,y,z);group={pt};q=[pt]
        assert pt not in ban and pt in adj
        while q:
            a=q.pop()
            for t in adj[a]:
                if t and t not in ban and t not in group:
                    q.append(t);group.add(t)
        links=''.join(k for k,p in dict(four,C=core).items()if p in group)
        probes.append(dict(name=name,probe=list(pt),cut=[x0,z0,x1,z1],width=len(ban),size=len(group),links=links))
    print('Probes',Counter(p['links']for p in probes))
    report=dict(volume=dict(v.report(),bounds=list(v.bounds)),gates=ports,total=len(table),edges=sum(1 for r in table for x in r[5:]if x>=0)//2,
        maxDistance=max(seen.values()),unique=1+max(pids.values()),exits=sorted([list(a)+list(b)for a,b in exitset]),
        tests=probes,guide=[[r['id'],r['length']]for r in routes],table=digest(json.dumps(table).encode()))
    return report,dict(table=table,routes=routes)
def run(src=None,tag=None):
    check()
    v=Volume(3429,62,314,3572,107,575,src,tag)
    summary,tree=flood(v,get(work.parent/'walk-all.json'))
    if src:
        assert summary==get(work/'graph.json')
    else:dump(work/'connections.json',tree)
    dump(work/('graph-zip.json' if src else 'graph.json'),summary)
    print('PASS Maze graph',summary['total'],summary['edges'],summary['maxDistance'],summary['table'])
if __name__=='__main__':run(*sys.argv[1:])
