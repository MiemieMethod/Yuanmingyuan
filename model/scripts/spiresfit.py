"""按 Java 的单精度变换复算两塔，按分离轴核对独立承托和各水系。"""
from spires import *
from fountainfit import comps
from rotundafit import diffs
def matrix(d):
    b,g,m,p,s,q=map(np.array,zip(*d['rows']))
    h=s.astype('f4').astype('d')/2
    A=Rotation.from_quat(q.astype('f4').astype('d')).as_matrix()
    c=np.array(anchors)[b]+p.astype('f4').astype('d')+(A@h[...,None]).squeeze(-1)
    r=A.transpose(0,2,1)
    ext=(abs(A)@h[...,None]).squeeze(-1)
    L=c-ext;U=c+ext
    return b,g,m,c,h,r,L,U

def verify(d,shape=False):
    check()
    b,g,m,c,h,r,L,U=matrix(d)
    assert (len(b),len(set(ident(i)for i in range(len(b)))))==(8242,8242)
    assert np.isfinite(c).all() and np.min(h)>.001
    for k,(w,t) in enumerate(dimensions):
        x,y,z=anchors[k]
        assert np.all(L[b==k].min(0)>=[x-w/2,y-.00001,z-w/2])
        assert np.all(U[b==k].max(0)<=[x+w/2,y+t,z+w/2])
    grid=None if shape else load_region(8,1,CACHE/'lettergrid')
    def state(q):
        x,y,z=map(int,q)
        return int(grid[z%512,y-LOW,x%512])
    report=[];falls=[];wet=[]
    for a,ox in enumerate(ORIGINS):
        mask=(b//6==a)
        # 水束不作为结构承托。去掉所有水束重算，塔身须独立连为一件。
        checks=[]
        for test,target in [(g<10,1),(g<17,89),((10<=g)&(g<=13),88),(g==14,8),(g==15,4),(g==16,40),(g==12,80),(g==13,8)]:
            ids=np.flatnonzero(mask&test)
            n,lab,k,_,_=comps(c[ids],h[ids],r[ids],2e-6)
            assert n==target,(a,n,target)
            checks.append(n)
            if target==89:
                assert sorted(np.bincount(lab))==[12]*80+[33]*8+[2897]
                assert np.all([abs(L[ids[lab==i],1].min()-69)<.00001 for i in range(n)])
            if target==88:
                mats=lab
                assert sorted(np.bincount(lab))==[12]*80+[33]*8
                labels={v:j for j,v in enumerate(ids)}
        alcoves=[k for k in d['levels']if k['side']==a]
        assert len(alcoves)==10
        assert [f['tier']for f in alcoves]==list(range(4,14))
        assert all(1<=min(k['bars']) and len(set(k['bars']))==1 for k in alcoves)
        assert len([q for q in d['petals']if q[0]==a])==20
        fish=d['south'][a]
        assert fish['hand']==1-2*a
        assert (fish['eye'][0]-fish['tail'][0])*fish['hand']>1.7
        assert min(fish['eye'][2],fish['tail'][2])>648
        ports=[t for t in d['sockets']if t['side']==a]
        assert Counter(q['ring']for q in ports)=={48:48,32:32,8:8}
        assert len(set(tuple(q['foot'])for q in ports))==88
        jets=[t for t in d['streams']if t['side']==a]
        assert Counter(q['key']for q in jets)=={'大':8,'小':80,'兽':4,'花':8,'沿':40}
        for j,(socket,(n,k,xx,zz)) in enumerate(zip(ports,nozzles())):
            assert socket['foot']==[ox+xx+.5,69,OZ+zz+.5]
            assert socket['number']==(k if n!=32 else 48+k)
            kind='大' if n==8 else '小'
            spray,=[t for t in jets if t['key']==kind and t['number']==socket['number']]
            points=V(spray['points'])
            assert list(points[0])==socket['mouth'] and np.max(np.abs(points[:,::2]-points[0,::2]))<1.e-8
            assert mats[labels[socket['start']]]==mats[labels[spray['start']]]
            assert abs(points[-1,1]-points[0,1]-(8.011 if n==8 else 3.835))<1.e-7
            if not shape:assert state((ox+xx,68,OZ+zz))==sid('waxed_exposed_copper'if n==8 else'chiseled_quartz_block')
        for t in jets:
            i=t['start'];n=t['n']
            assert (g[i:i+n]==t['group']).all()
            for u,(p,q)in enumerate(zip(t['points'],t['points'][1:])):
                assert np.linalg.norm(c[i+u]-mid(V(p),V(q)))<3e-6
            if t['key']in ('花','兽'):
                x,y,z=t['points'][-1]
                cell=[int(x),68,int(z)]
                assert 69<y<69.04 and L[i+n-1,1]<69.051
                if not shape:assert state(cell)==sid('water[level=0]'),cell
                falls.append(cell)
        if not shape:
            n=sum(state((x,68,z))==sid('water[level=0]')for x in range(ox-15,ox+16) for z in range(OZ-15,OZ+16))
            assert n==744,n
            wet.append(n)
        report.append(dict(side=a,components=checks,levels=len(alcoves),bars=[q['bars'][0]for q in alcoves],
            base=[7,7],high=8,low=80,stations=88,petals=20,arcs=8,drain=4,falls=40,
            maximum=tidy(U[mask].max(0)),minimum=tidy(L[mask].min(0))))
    assert len(set(map(tuple,falls)))==24
    barriers=0;sites=0
    # 每个屏障检验内部与表面 27 点。采用靠实体内 0.0001 格的样点回避恰在块边的舍入差。
    for x,y,z,old,new in cells():
        if not shape:assert state((x,y,z))==sid(new)
        if new!='barrier':continue
        barriers+=1
        p=V([x,y,z])
        e=(g<=9)&(U>=p).all(1)&(L<=p+1.).all(1)
        cloud=p+V(list(itertools.product([.0001,.5,.9999],repeat=3)))
        loc=cloud[None,:,:]-c[e,None,:]
        test=np.abs(np.einsum('kij,kpj->kpi',r[e],loc))<=h[e,None,:]+1.e-6
        hits=test.all(-1).any(0)
        assert hits.all(),(x,y,z,cloud[~hits][:2])
        sites+=len(cloud)
    assert barriers==516
    return dict(towers=report,parts=len(b),physical=barriers,samples=sites,substitutions=len(cells()),fall=falls,wet=wet,
                rows=fingerprint(d['rows']),groups=dict(Counter(groups[i]for i in g)),highest=float(U[:,1].max()))
def main():
    d=json.loads(model.read_text('utf8'))
    assert d==assemble()and measure(d)==proofile.read_text('ascii')
    shape='--shape' in sys.argv
    ans=verify(d,shape)
    if not shape:save(work/'fit.json',ans)
    print('PASS spires',('geometry' if shape else 'fit'),ans['parts'],ans['physical'],ans['samples'],len(ans['fall']),ans['wet'],ans['towers'][0]['components'],ans['rows'])
if __name__=='__main__':main()
