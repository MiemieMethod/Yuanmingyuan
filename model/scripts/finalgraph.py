from routebase import *
import footnet as f
import walkinggraph as n
import sys,os
import numpy as np
def start(k,side='lettergrid'):
    assert str(k)==w.v
    a=w.AUDIT
    m=a/'步行网络'
    m.mkdir(exist_ok=True)
    f.grid=root/f'tmp/stage{k}'/side
    if 'java'in sys.argv:
        decoded=w.read(m/'Java复读.json')
        assert decoded['chunks']==w.read(root/f'tmp/edition{k}/independent.json')['chunks']==w.read(root/f'tmp/edition{k}/summary.json')['chunks']
        assert decoded['different']==0 and decoded['tag']==f'Yuanmingyuan_1860_v{k-10}' and sum(t['n']for t in decoded['rows'])==decoded['chunks']
        f.grid=m/'存档复读'
        m=m/'Java';m.mkdir(exist_ok=True)
    f.D=m/'图块'
    f.D.mkdir(exist_ok=True)
    n.out1=m
    n.station=w.read(a/'register.json')
    n.places={q['id']:tuple(q['place'][:3])for q in n.station if q.get('place')}
    loc=a/'walk-all.json'
    assert loc.exists()
    n.routes=w.read(loc)
    n.route_by_id={r['no']:r for r in n.routes}
    return a,m
def check(k):
    a,m=start(k)
    prev=w.read(root/f'tmp/audit{k-1}/register.json')
    g=n.Graph()
    assert not g.badEdges and not g.rmissing
    print('生产节点',g.N,'游线',len(n.routes),'游线格',len(g.d),'到访',len(n.places))
    idx,qty,G=g.components('walk')
    mobile=[]
    for q,p in zip(prev,n.station):
        assert q['id']==p['id']
        if not p.get('place') or not q.get('place'):continue
        i=p['id']
        old=tuple(q['place'][:3]);new=tuple(p['place'][:3])
        if old==new:continue
        j=g.node(old);j1=g.rnodes[i];tag=idx[j1]
        result=dict(id=i,name=p['name'],old=old,new=new,connected=(int(idx[j])==int(tag))if j is not None else False,area=int(qty[tag]),nearest=[],oldRoutes=len(g.d.get(j,[])),visited=len(g.d.get(j1,[])))
        l=min(old[0],new[0])-55;r=max(old[0],new[0])+55
        u=min(old[2],new[2])-55;v=max(old[2],new[2])+55
        F=w.Walkable(compose.region_box(l,u,r+1,v+1,f.grid)[:,60-compose.LOW:119-compose.LOW],l,u,60)
        p=F.between(old,new,maxlen=60000)
        if p and F.reverse(p):
            result['nearest']=corners(p)
            result['steps']=len(p)-1
        print(i,q['name'],result['connected'],result['area'],len(p)-1,result['oldRoutes'],result['visited'])
        mobile.append(result)
    n.save(m/'迁点.json',mobile)
    main=max(G.values(),key=lambda t:len(t['routes']))
    ok={q:g.rnodes[q]for q in n.places if q>len(prev)}
    print('新增到访',[(q,int(qty[idx[i]]))for q,i in ok.items()])
    n.save(m/'统计.json',dict(version=k-10,shape=tuple(map(int,[n.WIDTH,n.DEPTH])),nodes=g.N,planned=len(g.d),routes=len(n.routes),stations=len(n.places),groups=len(G),mainRoutes=len(main['routes']),mainPoints=len(main['station']),mainCells=main['count']))
    print('PASS')
if __name__=='__main__':
    key=int(sys.argv[1])
    start(key)
    if 'tiles'in sys.argv:f.main()
    check(key)
