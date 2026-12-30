"""文源阁。逐架、逐案查实心承托，抽出时沿整段扫过，按真实碰撞形状检查架前步线。"""
from wen import *
from rotundafit import diffs
from walkshape import Walkable,catalog
from collections import defaultdict
import itertools
tol=3.e-5
def geo(q):
    r=Rotation.from_quat([a[5]for a in q]).as_matrix()
    h=np.array([a[4]for a in q])*.5
    c=np.array([a[3]for a in q])+np.einsum('ijk,ik->ij',r,h)
    ext=(np.abs(r)*h[:,None,:]).sum(2)
    return c,h,r.transpose(0,2,1),c-ext,c+ext
def nearby(q,anchor,A):
    _,_,_,lo,hi=geo(q)
    a,b=np.array(anchor)+lo.min(0),np.array(anchor)+hi.max(0)
    real=[]
    for x,y,z in itertools.product(*(range(int(s-1),int(t+2))for s,t in zip(a,b))):
        v=int(A[z%512,y-LOW,x%512])
        if NAME[v]in ('barrier','water','light','air','cave_air'):continue
        for box in catalog()[v]:
            u,d=np.array(box).reshape((2,3))
            real.append([-1,NAME[v],-1,np.array([x,y,z])+u-anchor,d-u,identity])
    return real
def contacts(rows,real,move,swept,axis):
    q=copy.deepcopy(rows);n=len(q)
    if swept:
        for j in move:
            assert q[j][5]==identity
            q[j][3][0]+=min(0,axis)
            q[j][4][0]+=abs(axis)
    c,h,r,lo,hi=geo(q+real)
    a,b=np.where(np.all(np.minimum(hi[:n,None],hi[None])-np.maximum(lo[:n,None],lo[None])>=-tol,axis=2))
    a,b=a[a<b],b[a<b]
    gap=diffs(a,b,c,h,r)
    touch=defaultdict(set);base=set();hits=[];supported=set()
    for i,j,s in zip(a,b,gap):
        if s>tol:continue
        if j>=n and abs(lo[i,1]-hi[j,1])<tol:
            base.add(i);supported.add(real[j-n][1])
        if (j>=n or ((i in move)!=(j in move))) and s<-tol:
            hits.append((int(i),int(j),q[i][:2],q[j][:2]if j<n else real[j-n][:2],round(float(s),6)))
        touch[i].add(j);touch[j].add(i)
    connected=set();todo=list(base)
    while todo:
        i=todo.pop()
        if i>=n or i in connected:continue
        connected.add(i);todo.extend(touch[i]-connected)
    loose=set(range(n))-connected
    assert not loose and not hits,(rows[0][0],len(loose),[(int(i),q[i][:2],tidy(c[i]))for i in sorted(loose)[:6]],hits[:6])
    return dict(count=n,legs=len(base),supports=sorted(supported),low=tidy(lo[:n].min(0)),high=tidy(hi[:n].max(0)))
def checkFit(g,A):
    bounds=[];stats=[]
    for i,b in enumerate(g['anchors']):
        if i%8==0:check()
        q=[u for u in g['rows']if u[0]==i]
        move=set();axis=0.
        if i<103:
            seat=g['seats'][i]
            move={j-seat['first']for j in seat['pull']}
            assert len(move)==26 and len(q)==73
            axis=advance*seat['face']
        real=nearby(q,b,A)
        stat=contacts(q,real,move,False,axis)
        swept=stat
        if move:
            swept=contacts(q,real,move,True,axis)
            tail=copy.deepcopy(q)
            for j in move:tail[j][3][0]+=axis
            end=contacts(tail,real,move,False,axis)
            assert stat['legs']==end['legs']
            *_,lo,hi=geo([tail[j]for j in sorted(move)])
            assert lo[:,1].min()>=2.114-tol and lo[:,1].min()>1.8
            assert (hi[:,0].max()if axis>0 else -lo[:,0].min())<.85
        bounds.append((np.array(b)+swept['low'],np.array(b)+swept['high']))
        stats.append(dict(no=i+1,axis=axis,sliding=len(move),**swept))
    for i,(a,b)in enumerate(bounds):
        for j,(c,d)in enumerate(bounds[:i]):
            assert not np.all(np.minimum(b,d)-np.maximum(a,c)>tol),(i,j,a,b,c,d)
    assert sum(t['count']for t in stats)==9441 and sum(t['sliding']for t in stats)==2678
    return stats
def walk(g,A):
    W=Walkable(A[731%512:762%512,68-LOW:96-LOW,1450%512:1503%512],1450,731,68)
    limits=1454,733,1499,758
    def path(a,b):
        trace=W.between(tuple(a),tuple(b),limits)
        assert trace and W.reverse(trace),(a,b,W.at(a[0],a[2]),W.at(b[0],b[2]))
        return [[x,int(y)if int(y)==y else float(y),z]for x,y,z in trace]
    stations=[[1478,71,752],[1478,79,751],[1478,86,751]]
    stairs=[path(a,b)for a,b in zip(stations,stations[1:])]
    trips=[]
    for s in g['seats']:
        if s['no']%8==0:check()
        home=stations[s['level']]
        origin=s['take'];x,y,z=origin;sign=s['face']
        trace=path(home,origin)
        assert all(p[1]==y for p in trace)
        # 专为观看抽函向后退一格，窄处从架前稍侧看。保留取书位作终点。
        eye=origin
        for d in range(1,3):
            nxt=[x+d*sign,y,z]
            if W.step(tuple(eye),sign,0)!=tuple(nxt):break
            if W.step(tuple(nxt),-sign,0)!=tuple(eye):break
            eye=nxt
        aim=[s['anchor'][0]+sign*.46,y+2.435,z]
        trips.append(dict(no=s['no'],home=home,trace=trace,eye=eye,aim=aim,steps=len(trace)-1))
    return dict(stations=stations,stairs=stairs,trips=trips,reading=path(stations[0],[1478,71,739]))
def main():
    check()
    g=assemble();assert g==json.loads(model.read_text('utf8'))
    assert measure(g)==proofile.read_text('ascii')
    a=load_region(2,1,CACHE/'lettergrid')
    stats=checkFit(g,a)
    walks=walk(g,a)
    steps=sum(v['steps']for v in walks['trips'])
    summary=dict(parts=len(g['rows']),departments=[sum(s['dep']==i for s in g['seats'])for i in range(4)],sweep=advance,
          fixtures=stats,steps=steps,**walks)
    save(wdir/'fit.json',summary)
    print('PASS Wenyuan',len(stats),'groups',len(g['rows']),'anchored',len(g['slide']),'moved',steps,'one-way steps',[len(v)-1 for v in walks['stairs']],Counter(abs(a['eye'][0]-b['take'][0])for a,b in zip(walks['trips'],g['seats'])))
if __name__=='__main__':main()
