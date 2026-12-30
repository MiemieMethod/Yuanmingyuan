from cascade import *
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
def inside(b,g,m,c,h,r,L,U):
    idx=np.flatnonzero(g<12)
    pts=np.array([q[:3]for q in cells()if q[-1]=='barrier'],dtype=float)
    a=np.array(np.meshgrid(*[[.0001,.5,.9999]]*3)).reshape(3,-1).T
    b=(pts[:,None,:]+a[None,:,:]).reshape(-1,3)
    from scipy.spatial import cKDTree
    tree=cKDTree(b)
    valid=np.zeros(len(b),'?')
    for j in idx:
        t=tree.query_ball_point(c[j],np.linalg.norm(h[j])+.001)
        if not t: continue
        t=np.array(t)
        t=t[(~valid[t])&np.all((b[t]>=L[j]-.00006)&(b[t]<=U[j]+.00006),axis=1)]
        t=t[np.all(abs((b[t]-c[j])@r[j].T)<=h[j]+.00006,axis=1)]
        valid[t]=True
    q=pts[~valid.reshape(-1,len(a)).all(1)]
    return len(pts),len(b),q

def verify(d,shape=False):
    b,g,m,c,h,r,L,U=matrix(d)
    count=len(b)
    assert count==len(set(ident(i)for i in range(count)))==7954
    assert list(sorted(set(g)))==list(range(16))and np.isfinite(c).all()and np.min(h)>.001
    for k,(w,t)in enumerate(dimensions):
        pos=V(anchors[k]);low=L[b==k].min(0)-pos;high=U[b==k].max(0)-pos
        assert np.all(low>=[-w/2,-.00001,-w/2]) and np.all(high<=[w/2,t,w/2]),(k,low,high)
    assert L[:,0].min()>=4186-.00001 and U[:,0].max()<=4223+.00001
    assert U[:,2].max()<619 and L[:,2].min()>598
    assert L[g<12,1].min()>=68.999999 and L[:,1].min()>=68.76
    # 以十个展示锚点的实际位置、存盘单精度量复算所有定向盒相交。
    connected=[]
    for cat in [(g<12),(g>=12),(g>=0)]:
        a=np.flatnonzero(cat)
        n,lab,k,_,_=comps(c[a],h[a],r[a],2e-6)
        assert n==1,(n,Counter(lab).most_common(3));connected.append(int(len(a)))
    physical,samples,gaps=inside(b,g,m,c,h,r,L,U)
    assert (physical,samples,len(gaps))==(3360,90720,0)
    grid=load_region(8,1,CACHE/'lettergrid')if not shape else None
    def at(p):
        x,y,z=map(int,p)
        return grid[z%512,y-LOW,x%512]
    if not shape:
        for x,y,z,a,after in cells():assert at((x,y,z))==sid(after)
        assert all(NAME[at((x,y,598))]=='air'for x in range(4186,4223)for y in range(69,110))
    tiers=d['levels']
    assert len(tiers)==7 and [t['threads']for t in tiers]==[11,11,13,15,17,21,33]
    marks=[];endpoints=[];deviations=[];landings=[]
    for i in range(8):
        streams=[a for a in d['streams']if a['i']==i]
        assert len(streams)==(5 if i==0 else tiers[i-1]['threads'])
        for j,s in enumerate(streams):
            assert s['j']==j
            a=V(s['points'])
            assert a.shape==(7,3)and np.isfinite(a).all()
            assert np.max(abs(a[:,0]-4204.5))<6.1
            if i:
                ref=tiers[i-1]
                assert abs(a[0,1]-ref['top']+.065)<.0001
                x,z=a[0,[0,2]]-V(ref['lip'])[::2]
                assert abs((x/(ref['width']*.5))**2+((z+.106)/ref['depth']+1)**2-1)<.0001
                h0=s['peak'];duration=s['duration']
                assert abs(a[2,1]-a[0,1]-h0)<.0001
                dz=a[-1,2]-a[0,2];assert dz>0,(i,j,dz)
                t=(a[:,2]-a[0,2])/dz*duration
                y=a[0,1]+np.sqrt(19.6*h0)*t-4.9*t*t
                err=float(np.max(np.abs(a[:,1]-y)))
                assert err<.0005,(i,j,err)
                deviations.append(err)
            if i<7:
                bowl=tiers[i]
                assert abs(a[-1,1]-bowl['top']+.028)<.01
                x,z=a[-1,[0,2]]-V(bowl['lip'])[::2]
                assert abs(x)<bowl['width']*.5
                dist=bowl['depth']*(sqrt(1-(x/(bowl['width']*.5))**2)-1)-z
                assert dist>.106,(i,j,dist)
                landings.append(round(dist,5))
            else:
                p=list(map(int,a[-1]))
                assert p[1]==68
                if not shape:assert NAME[at(p)]=='water'
                endpoints.append(p)
    assert len(landings)==93 and len(endpoints)==33 and len(deviations)==121
    for name,(x,y)in d['projection']:
        a,b1,_=d['features'][name]
        pr=[672.5+(a-4204.5)*scale,676-(b1-89.5)*scale]
        delta=hypot(x-pr[0],y-pr[1])
        assert delta<7,(name,pr,(x,y),delta)
        marks.append(dict(label=name,source=[x,y],model=[round(z,3)for z in pr],px=round(delta,3)))
    return dict(parts=count,physical=physical,samples=samples,substitutions=len(cells()),fall=endpoints,checks=connected,
                streams=len(d['streams']),deviations=max(deviations),landing=min(landings),marks=marks,
                rows=fingerprint(d['rows']),groups=dict(Counter(groups[i]for i in g)),highest=float(U[:,1].max()))
def main():
    d=json.loads(model.read_text('utf8'))
    assert d==assemble()and measure(d)==proofile.read_text('ascii')
    shape='--shape' in sys.argv
    ans=verify(d,shape)
    if not shape:save(work/'fit.json',ans)
    print('PASS cascade',ans['parts'],ans['physical'],ans['samples'],len(ans['fall']),ans['deviations'],ans['checks'],ans['rows'])
if __name__=='__main__':main()
