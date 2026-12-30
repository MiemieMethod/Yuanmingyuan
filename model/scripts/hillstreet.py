"""湖东线法画。整幅检查地图，逐站检查支撑墙、前景遮挡及门窗投影。"""
from volume import *
from mapitems import palette
from walkshape import Walkable,catalog
from paintstreet import stations,bearing,work
from PIL import Image
import math,json,gzip
def obj(p):return json.loads(p.read_text('utf-8-sig'))
def digest(b):return hashlib.sha256(b).hexdigest()
def flush(p,data):p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),'utf8')
def readmaps(v,zipfile_=None,tag=None):
    c=CACHE/'tablets'/'画街'
    plan=obj(c/'墙面.json')
    assert plan['count']==136 and plan['last']==plan['first']+135
    pal=palette()
    targets=[];pages=[];openings=[]
    if zipfile_:z=zipfile.ZipFile(zipfile_)
    try:
        for i,r in enumerate(plan['images']):
            check()
            x,y,b=r['origin'];w,h=r['columns'],r['rows']
            assert x==5074 and r['first']==plan['first']+len(targets) and w*h==r['count']
            assert r['side']=='west' and (b,y,w,h)==[(623,81,11,8),(634,78,4,5),(638,76,7,4)][i]
            start=len(pages)
            for j in range(w*h):
                row,col=divmod(j,w)
                ident=r['first']+j
                rel='data/map_%s.dat'%ident
                raw=z.read(tag+'/'+rel) if zipfile_ else (folder/rel).read_bytes()
                f=io.BytesIO(gzip.decompress(raw))
                d=nbtlib.File.parse(f)['data']
                assert int(d['locked'])==1 and int(d['trackingPosition'])==0 and not f.read()
                color=np.asarray(d['colors']).astype('u1').reshape(128,128)
                assert color.min()>=4 and color.max()<248
                assert v.block(x,y-row,b+col)=='air' and v.block(x+1,y-row,b+col) not in ('air','cave_air','void_air')
                targets.append([x+.96875,y-row+.5,b+col+.5])
                pages.append(color)
            assert digest(np.stack(pages[start:]).tobytes())==r['mapsSha']
            plate=np.stack(pages[start:]).reshape(h,w,128,128).transpose(0,2,1,3).reshape(h*128,w*128)
            assert digest(plate.tobytes())==r['sha']==digest((work/'plate'/f'plate{i}.bin').read_bytes())
            assert np.array_equal(pal[plate],np.asarray(Image.open(c/r['file'])))
    finally:
        if zipfile_:z.close()
    assert plan['sha']==digest(np.stack(pages).tobytes())
    for l in (work/'plate'/'openings.txt').read_text().splitlines():
        p=l.split();i,s,level,k,door=map(int,p[:5]);u,t=map(float,p[5:])
        r=plan['images'][i]
        assert 0<u<r['columns']*128 and 0<t<r['rows']*128
        x,y,b=r['origin']
        targets.append([x+.96875,y+1-t/128,b+u/128])
        openings.append([i,s,level,k,door,round(u,3),round(t,3)])
    assert len(openings)==48 and sum(q[4] for q in openings)==2 and len(set(map(tuple,targets)))==184
    return plan,np.array(targets,'d'),openings
def blocks(v):
    shapes=catalog()
    g=v.cut(4968,68,622,5075,84,650)
    isec=[];xyz=[];kinds=[]
    for state in np.unique(g):
        if not shapes[state] or NAME[state] in {'water','lava','bubble_column','ladder','scaffolding','cobweb','powder_snow','fire','soul_fire'} or 'glass'in NAME[state]:continue
        loc=np.argwhere(g==state)[:,::-1]+[4968,68,622]
        for box in shapes[state]:
            q=np.tile(loc,2)+box
            m=(q[:,4]>70.62)&(q[:,1]<82)&(q[:,5]>623)&(q[:,2]<649)
            isec.extend(q[m]);xyz.extend(loc[m]);kinds.extend([NAME[state]]*int(m.sum()))
    return np.asarray(isec),np.asarray(xyz),kinds
def intercept(eye,t,block):
    # 光线段和轴对齐碰撞盒的三组开区间求交。仅擦边时不判遮挡。
    b,xyz,material=block
    bfilter=b[:,3]>eye[0]
    idx=np.flatnonzero(bfilter)
    b=b[bfilter]
    if not len(b):return '1'*len(t),[None]*(len(t)-136)
    delta=t-eye
    lo=(b[None,:,0]-eye[0])/delta[:,None,0]
    hi=(b[None,:,3]-eye[0])/delta[:,None,0]
    np.clip(lo,0,1,out=lo)
    np.clip(hi,0,1,out=hi)
    for j in (1,2):
        d=delta[:,None,j]
        p=(b[None,:,j]-eye[j])/np.where(d==0,1,d)
        q=(b[None,:,j+3]-eye[j])/np.where(d==0,1,d)
        a=np.minimum(p,q);c=np.maximum(p,q)
        for k in np.flatnonzero(d[:,0]==0):
            a[k]=np.where((b[:,j]<eye[j])&(eye[j]<b[:,j+3]),-1.,2.)
            c[k]=2.
        np.maximum(lo,a,out=lo);np.minimum(hi,c,out=hi)
    lo[hi<=lo+1e-10]=np.inf
    dmin=np.min(lo,axis=1)
    hits=idx[np.argmin(lo,axis=1)]
    return ''.join('1' if np.isinf(d) else '0' for d in dmin),[None if np.isinf(d) else [*map(int,xyz[k]),material[k]] for k,d in zip(hits[136:],dmin[136:])]
def screen(cam,t):
    f=np.subtract(cam['aim'],cam['eye']);f/=np.linalg.norm(f)
    r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r)
    up=np.cross(r,f)
    p=t-cam['eye']
    distance=p@f
    assert np.all(distance>0)
    scale=640/math.tan(math.radians(39.5))/distance
    return [[round(float(u),2),round(float(y),2)] for u,y in zip(640+p@r*scale,360-p@up*scale)]
def analyze(*args):
    check()
    v=Volume(4960,65,589,5083,100,708,*args)
    plan,t,openings=readmaps(v,*args)
    w=Walkable(v.grid,4960,589,65)
    trip=w.line([(4969,69,648),(5058,69,648),(5058,69,628),(5060,69,628)])
    routes=obj(audit/'walk-all.json')
    assert w.reverse(trip) and len(trip)==112
    assert list(map(list,trip))==routes[126]['paths'][0] and list(map(list,reversed(trip)))==routes[126]['paths'][1]
    b=blocks(v)
    shots=[]
    for i,x,y,z in stations():
        check()
        assert trip[i]==(x,y,z)
        cam=bearing(i,x,y,z)
        bits,hits=intercept(cam['eye'],t,b)
        coord=screen(cam,t[136:])
        windows=[j for j,g in enumerate(openings)if not g[4] and bits[136+j]=='1']
        inview=sum(0<=coord[j][0]<1280 and 0<=coord[j][1]<720 for j in windows)
        ct=[bits[a:e].count('1')for a,e in ((0,88),(88,108),(108,136))]
        shots.append(dict(foot=[x,y,z],yaw=cam['yaw'],pitch=cam['pitch'],unblocked=bits,hits=hits,xy=coord,clear=ct,windows=len(windows),inview=inview))
        if not i%10 or i==111:print(i,ct,len(windows),inview,flush=True)
    points=dict(images=plan['images'],holes=openings,shots=shots)
    trace=json.dumps(points,ensure_ascii=False,separators=(',',':')).encode()
    summary=dict(**v.report(),first=plan['first'],last=plan['last'],maps=136,pixels=136*16384,openings=len(openings),windows=46,doors=2,stations=len(shots),rays=len(shots)*len(t),boxes=len(b[0]),unblockedAtStart=shots[0]['clear'],firstFull=next(i for i,r in enumerate(shots) if sum(r['clear'])==136),firstWindows=next(i for i,r in enumerate(shots) if r['windows']==46),firstInView=next(i for i,r in enumerate(shots) if r['inview']==46),rawMaps=plan['sha'],scan=digest(trace))
    if args:
        assert json.loads(json.dumps(summary))==obj(work/'report.json') and trace==(work/'street.json').read_bytes()
    else:(work/'street.json').write_bytes(trace)
    flush(work/('report-zip.json'if args else 'report.json'),summary)
    print('PASS HillStreet', 'ZIP' if args else 'world',summary)
if __name__=='__main__':
    assert len(sys.argv)==1 or (len(sys.argv)==4 and sys.argv[1]=='zip')
    analyze(*sys.argv[2:])
