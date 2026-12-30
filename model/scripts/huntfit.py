"""从打包使用的 float32 变换重算每个角点、所有接水点、足印及原位成组连通性。"""
from hunt import *
from huntreduce import reduce
from fountainfit import comps
from rotundafit import diffs
from collections import defaultdict
def relate(b,c,h,r,L,U):
    # 每一对跨件接触都做三维分离轴检验。单根犬口水须从本犬下颌至鹿躯，角水不得碰犬。
    pairs=[]
    for j in range(len(anchors)):
        p=b==j
        for y in range(j+1,len(anchors)):
            ix=np.nonzero(b==y)[0]
            if np.any(U[p].max(0)<L[ix].min(0)) or np.any(U[ix].max(0)<L[p].min(0)):continue
            for i in np.nonzero(p)[0]:
                a=ix[(L[i]<=U[ix]+1.e-6).all(1)&(U[i]>=L[ix]-1.e-6).all(1)]
                pairs.extend((i,t)for t in a)
    i,j=np.array(pairs).T
    v=diffs(i,j,c,h,r)
    touch=[(a,e)for a,e in zip(i[v<=.000002],j[v<=.000002])]
    return touch
def inspect(d,disk=True):
    check()
    b,g,m,p,s,q=map(np.array,zip(*d['rows']))
    h=s.astype('f4').astype('d')/2
    A=Rotation.from_quat(q.astype('f4').astype('d')).as_matrix()
    c=V(anchors)[b]+p.astype('f4').astype('d')+(A@h[...,None]).squeeze(-1)
    r=A.transpose(0,2,1)
    ext=(abs(A)@h[...,None]).squeeze(-1)
    L=c-ext;U=c+ext
    assert np.isfinite(c).all()and np.min(h)>0
    assert np.max(abs(np.linalg.det(A)-1))<1.e-6
    components=[]; envelopes=[]
    index=np.zeros(len(b),'i4')
    for j,(w,t)in enumerate(dimensions):
        x,y,z=anchors[j]
        lo,hi=L[b==j].min(0),U[b==j].max(0)
        assert np.all(lo>=[x-w/2,y-.00001,z-w/2])and np.all(hi<=[x+w/2,y+t,z+w/2]),(j,lo-[x,y,z],hi-[x,y,z])
        n,lab,main,_,_=comps(c[b==j],h[b==j],r[b==j],.000002)
        index[b==j]=lab
        components.append(int(n));envelopes.append([tidy(lo),tidy(hi)])
    assert components==[1]*15+[8,5,5],components
    assert len(b)==8298 and len(d['streams'])==18
    assert len(set(q['key']for q in d['streams']))==18
    sizes=[]
    for j in (13,14):
        z=(U[b==j].max(0)-L[b==j].min(0))*50
        assert np.max(abs(z-[93,50,126]))<.0001,z
        sizes.append(tidy(z))
    # 两侧各五个犬座、一个端兽座。地样中六对矢量先定向，又按平均中线镜像消去墨线不对称。
    first=V(plan['W']+plan['E'])
    obs=(first-V(plan['center']))@V(plan['matrix']).T*plan['scale']
    live=V(anchors)[[1,2,3,4,5,11,6,7,8,9,10,12]][:,[0,2]]-D[[0,2]]
    prev=V([[8,7],[16,10],[24,8],[31,2],[27,-5],[35,-2]]*2)
    prev[:6,0]*=-1
    delta=np.linalg.norm(obs-live,axis=1);old=np.linalg.norm(obs-prev,axis=1)
    assert np.max(delta)<.71
    assert np.max(abs(V(plan['grid'])-abs(live[:6])*np.sign(live[6:])))<=.500001
    touch=relate(b,c,h,r,L,U)
    contact=defaultdict(set)
    for a,e in touch:
        j,k=int(b[a]),int(b[e])
        assert j<11 and k>=15 and (j==0 or k==16+int(j>=6)),(a,e,j,k)
        contact[k,int(index[e])].add(j)
        if k==15:assert g[a]==3
        if k>15 and j:assert g[a]==7,(a,e,g[a])
    for k,n in [(15,8),(16,5),(17,5)]:
        heads=[]
        for i in range(n):
            bodies=contact[k,i]
            if k==15:assert bodies=={0}
            else:
                assert len(bodies)==2 and 0 in bodies,(k,i,bodies)
                heads.append(list(bodies-{0})[0])
        if k>15:assert sorted(heads)==list(range(1+(k-16)*5,6+(k-16)*5))
    fall=[];ends=[]
    for stream in d['streams']:
        name=stream['key'];side=stream['side'];i=stream['seq']
        a=V(stream['start']);y=V(stream['end'])
        start='西'if 'W'in name else'东'
        if side==15:
            assert np.max(abs(a-V(d['features']['鹿'+start+'角'+str(i+1)])))<1.e-6
            fall.append(np.floor(y).astype(int).tolist())
        else:
            assert np.max(abs(a-V(d['features'][start+str(i+1)+'口'])))<1.e-6
            ix=b==0
            sdf=float(np.min(np.max(abs(np.einsum('ink,ik->in',r[ix],y-c[ix]))-h[ix],axis=1)))
            assert abs(sdf)<.000006,(name,sdf)
            ends.append([name,tidy(y),round(sdf,9)])
        t=stream['tPeak']
        # 最近的几束可能尚在上升即触到鹿身，水平切线将落在实体之内。
        assert 0<t<=1
        slope=(y[1]-a[1])+stream['power']*(1-2*t)
        if t==1:
            assert side>15 and slope>=-1e-6 and np.allclose(y,stream['apex'])
        else:assert abs(slope)<1.e-6
        assert np.max(abs(a*(1-t)+y*t+Y*(t*(1-t)*stream['power'])-V(stream['apex'])))<1.e-6
    assert len(fall)==8 and len(set(map(tuple,fall)))==8
    if disk:
        grid=load_region(8,1,CACHE/'lettergrid')
        def state(x,y,z):return NAME[grid[int(z)%512,int(y)-LOW,int(x)%512]]
        for a in fall:assert state(*a)=='water',(a,state(*a))
        for i,tag,(x,y,z)in d['feet']:
            v=state(x,y-1,z)
            assert v in ['polished_diorite','stone','andesite'],(i,tag,x,y,z,v)
        for i in [13,14]:
            support=np.where((b==i)&(L[:,1]<=70.000001))[0]
            assert len(support)
            for a in support:
                x,_,z=c[a];assert state(x,69,z)=='smooth_quartz_stairs',(i,x,z,state(x,69,z))
        for x,y,z,prev,new in cells():assert state(x,y,z)==new
        assert sum(state(x,68,z)=='water'for x in range(4162,4247)for z in range(607,648))==1855
        for j in range(15):
            assert abs(L[b==j,1].min()-anchors[j][1])<.000001
    report=dict(parts=len(d['rows']),sha=fingerprint(d['rows']),connected=components,envelopes=envelopes,
                counts=dict(Counter(int(i)for i in b)),lens_cm=sizes,touch=len(touch),fall=fall,ends=ends,feet=d['feet'],
                before=tidy(old),after=tidy(delta),raw_W_E=obs.tolist(),paired=live.tolist(),nozzle=len(ends))
    print('PASS hunt fit',len(b),components,'raw/corrected',old.mean(),delta.mean(),delta.max(),'feet',len(d['feet']),'contact',len(touch))
    if disk:save(work/'fit.json',report)
    return report
if __name__=='__main__':
    raw=assemble(True)
    assert reduce(raw)==json.loads((reference/'reduce.json').read_text('utf8'))
    d=assemble()
    if '--local'not in sys.argv:
        assert json.loads(model.read_text('utf8'))==d
        assert proofile.read_text('ascii')==measure(d)
    inspect(d,'--local'not in sys.argv)
