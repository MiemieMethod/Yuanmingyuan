"""固定门框与扇间的三维分离轴试验。铰座轴销允许穿入相应的套管，其他接触需逐类复核。"""
from ironwork import *
from collections import defaultdict
def fit():
    data=json.loads(model.read_text('utf8'))
    rows=data['rows'];assert rows==design()
    fixed=np.asarray([ship.corner(p,s,q)+anchors[2]for a,g,m,p,s,q in rows if a==2])
    fmin,fmax=fixed.min(axis=1),fixed.max(axis=1)
    orig=np.asarray([ship.corner(p,s,q)for a,g,m,p,s,q in rows if a==0])
    localAxes=np.asarray([ship.matrix(q)for a,g,m,p,s,q in rows if a==0])
    assert len(orig)==445 and len(fixed)==44
    pairs=defaultdict(list)
    aabb=sat=cases=0
    allA=np.eye(3)
    extent=orig[:, :, 2].max()
    def depth(a,b,R):
        allB=R.T
        ax=np.vstack([allA,allB,np.cross(allA[:,None,:],allB[None,:,:]).reshape((-1,3))])
        nn=np.linalg.norm(ax,axis=1)
        ax=ax[nn>1e-10].T/nn[nn>1e-10]
        p=a@ax;q=b@ax
        return np.minimum(p.max(axis=0)-q.min(axis=0),q.max(axis=0)-p.min(axis=0)).min()
    fixedIds=[j for j,r in enumerate(rows) if r[0]==2]
    hinges=[]
    for side in (0,1):
        active=[i for i,r in enumerate(rows)if r[0]==side]
        orig=np.asarray([ship.corner(p,s,q)for a,g,m,p,s,q in rows if a==side])
        localAxes=np.asarray([ship.matrix(q)for a,g,m,p,s,q in rows if a==side])
        # 只可能与最内侧的门梃和轴座相接，外石面仍纳入。
        for angle in np.arange(0.,90.1,.25):
            if angle%5==0:check()
            T=yrot(yaw(side,angle))
            rotated=orig@T.T+anchors[side]
            lo=rotated.min(axis=1);hi=rotated.max(axis=1)
            cases+=len(active)*len(fixed)
            # 先按 Z，再按 Y 和 X 提前排除。
            i,j=np.nonzero((hi[:,None,2]>fmin[None,:,2])&(lo[:,None,2]<fmax[None,:,2]))
            ok=np.all((hi[i]>fmin[j])&(lo[i]<fmax[j]),axis=1)
            i,j=i[ok],j[ok]
            aabb+=len(i)
            for u,v in zip(i,j):
                reach=depth(rotated[u],fixed[v],T@localAxes[u])
                if reach>1e-6:
                    sat+=1;pairs[active[u],fixedIds[v]].append([float(angle),round(float(reach),6)])
    print('SAT',cases,aabb,sat,len(pairs))
    detail=Counter()
    for (kid,fid),p in sorted(pairs.items()):
        thing=[kid,fid,p[0][0],p[-1][0],max(t[1]for t in p)]
        typ=(rows[kid][1],rows[kid][2],fid%22,rows[fid][2])
        detail[typ]+=1
        hinges.append(thing)
    print(detail)
    print(hinges[:9])
    assert sat==8*361==aabb and len(hinges)==8
    for i,j,first,last,r in hinges:
        assert rows[i][1:3]==[7,'l'] and rows[j][1:3]==[8,'w']
        assert first==0. and last==90. and len(pairs[i,j])==361 and min(p[1]for p in pairs[i,j])>0
    report=dict(samples=361,pairs=cases,broad=aabb,contacts=sat,connections=hinges)
    (work/'门框扫掠.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':fit()
