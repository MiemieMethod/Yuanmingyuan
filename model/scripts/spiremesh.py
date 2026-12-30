"""从已封装的 Java 世界复读两处存储区。池栏、池床和水面走区块，17 层实体分组读实际 NBT。"""
from spiresave import *
from blockstates import NAME
from zones.europe import border,oval
import view,base64
def get(f):return json.loads(f.read_text('utf8'))
def abc(b):return hashlib.sha256(b).hexdigest()
def groupmap(g,side):
    byrow={};links={};pipes=[]
    for j,b in enumerate([p for p in g['sockets']if p['side']==side],1):
        assert (j<=48 and b['ring']==48)or(48<j<=80 and b['ring']==32)or(j>80 and b['ring']==8)
        pair=13 if b['ring']==8 else 12,b['number']
        links[pair]=j
        pull,=[s for s in g['streams']if s['side']==side and (s['group'],s['number'])==pair]
        low=pull['start'];hi=low+(5 if b['ring']==8 else 3)
        assert b['start']+b['n']==low
        for i in range(b['start'],hi):
            assert i not in byrow
            assert g['rows'][i][1]==(pair[0]-2 if i<low else pair[0])
            byrow[i]=j
        assert pull['points'][0]==b['mouth']
        pipes.append(dict(id=j,foot=b['foot'],mouth=b['mouth'],head=pull['points'][-1],ring=b['ring'],amount=hi-b['start']))
    assert len(pipes)==len(links)==88
    return byrow,pipes
def readpool(g,v,entities,side):
    ids,pipes=groupmap(g,side)
    center=V(g['anchors'][side*6])
    origin=tidy(center)
    tags=Counter();extent=defaultdict(list);phase={};modelrows=[]
    raw=bytearray();pack=struct.Struct('<10f4BHH')
    def place(p,s,q,tone,group,port=0,t=0):
        assert min(s)>0 and 0<=t<=1 and group<=20 and len(q)==4 and 0<=port<=88
        raw.extend(pack.pack(*p,*s,*q,*tone,group,port,round(t*65535)))
        tags[group]+=1
    for w in g['streams']:
        if w['side']!=side:continue
        pts=np.asarray(w['points'])
        delta=np.linalg.norm(np.diff(pts,axis=0),axis=1)
        s=(np.cumsum(delta)-delta*.5)/sum(delta)
        assert len(s)==w['n']
        for t in range(w['n']):
            idx=w['start']+t
            assert idx not in phase
            phase[idx]=(s[t],w['group'],.5*(pts[t]+pts[t+1]))
    peak=0;tip=0;packed=0
    for i,(j,k,m,p,d,q)in enumerate(g['rows']):
        if j//6!=side:continue
        e=entities[ident(i)]
        assert list(e['Pos'])==origin and str(e['block_state']['Name'])=='minecraft:'+palette[m][0]
        assert str(e['Tags'][2])==NS+'_part'+str(k)
        assert abs(float(e['view_range'])-ranges[j])<1.e-6
        transform=e['transformation']
        pos,h,quat=[np.array(transform[c],float)for c in ('translation','scale','left_rotation')]
        corners=ship.corner(pos,h,quat)
        peak=max(peak,float(np.max(np.abs(corners-ship.corner(p,d,q)))))
        center1=pos+Rotation.from_quat(quat).as_matrix()@(h*.5)
        t=0.
        if i in phase:
            t,layer,expected=phase.pop(i)
            assert k==layer
            tip=max(tip,float(np.linalg.norm(center1+center-expected)))
        elif k>=12:
            assert k<=13 and i in ids
            t=1.
        if 10<=k<=13:assert i in ids
        place(center1,h*.5,quat,list(bytes.fromhex(palette[m][1])),k,ids.get(i,0),t)
        # 以浏览器存取的 float32 再测一次，防止在池心换原点时错轴。
        r=pack.unpack_from(raw,len(raw)-pack.size)
        actual=np.asarray(r[:3]);half=np.asarray(r[3:6]);rot=np.asarray(r[6:10])
        origin1=actual-Rotation.from_quat(rot).as_matrix()@half
        packed=max(packed,float(np.max(np.abs(ship.corner(origin1,half*2,rot)-corners))))
        extent[k].append(corners.reshape((-1,3)))
        modelrows.append([i,j,k,m,*center1,*(h*.5),*quat,ids.get(i,0),t])
    assert not phase and len(modelrows)==sum(tags.values())==4121
    assert peak<.000012 and tip<.000012 and packed<.000012,(peak,tip,packed)
    assert set(extent)==set(range(17))
    coords=[]
    for k in range(17):
        rows=np.vstack(extent[k])
        coords.append([tidy(rows.min(axis=0)),tidy(rows.max(axis=0))])
    pal,boxes=view.geometry(np.unique(v.grid));geo=defaultdict(list)
    for i,*row in boxes:geo[int(i)].append(row)
    ox=ORIGINS[side]
    pts=oval(0,0,16)
    pts.update((x,z) for x in range(-13,14)for z in range(-13,14))
    pts.update((x,z) for x in range(-14,15)for z in range(-14,15)if abs(x)+abs(z)<=26)
    rim=border(pts)
    edge=border(rim)-pts
    assert max(max(abs(x),abs(z))for x,z in edge)==18
    grid=[];source=[];step=Counter()
    for u,w in sorted(pts|rim|edge):
        x,z=ox+u,OZ+w
        for y in (67,68,69):
            if (u,w)in pts and y==69:continue
            if (u,w)in edge and y==67 and abs(u)!=abs(w):continue
            i=v.val(x,y,z);name=NAME[i]
            if name in ('air','cave_air','barrier'):
                assert y==69 and (u,w)in edge,(x,y,z,name)
                continue
            source.append([x,y,z,name]);p=17 if (u,w)in pts else 18
            pieces=geo.get(i,[(0,0,0,1,1,1)])
            tone=[round(f)for f in pal[i,:3]]
            if name=='water':
                assert (u,w)in pts and y==68
                pieces=[[0,0,0,1,8/9,1]]
                tone=[73,149,154];grid.append([u,w]);p=19
            for piece in pieces:
                a,b=np.reshape(piece,(2,3))
                where=V([x,y,z])-center+(a+b)/2
                place(where,(b-a)/2,[0,0,0,1],tone,p)
                if p==18 and y==69:step[round(float(b[1]),4)]+=1
    assert len(pts)==909 and tags[19]==len(grid)==len(pts)-88-49==772
    assert sum(max(abs(x),abs(z))<=15 for x,z in grid)==744
    assert {(x,z)for x,z in grid if max(abs(x),abs(z))>15}=={p for a in (-16,16)for j in range(-3,4)for p in ((a,j),(j,a))}
    assert len(raw)==sum(tags.values())*48
    fn=work/('pool-'+str(side)+'.bin')
    fn.write_bytes(raw)
    return dict(origin=origin,pipes=pipes,limits=coords,groups=dict(tags),n=sum(tags.values()),sha=abc(raw),
           fromBlocks=abc(json.dumps(source).encode()),cells=len(source),step=dict(step),maxCorner=peak,maxTransfer=packed,maxStream=tip),modelrows
def build(src,prefix):
    check()
    g=get(model);assert g==assemble()
    info=get(work/'world.json')
    v=Volume(*g['bounds'],src,prefix)
    assert v.sha==info['blocks']['sha256']
    with zipfile.ZipFile(src)as z:
        data=z.read(prefix+'/entities/'+vol(1))
    details=proof(data,g,True);assert details==info['detail']
    _,entities=read(data,1)
    pairs=[readpool(g,v,entities,j)for j in(0,1)]
    coords=np.asarray(sorted(pairs[0][1]+pairs[1][1]),float)
    assert np.array_equal(coords[:,0],np.arange(8242))
    np.save(work/'readback.npy',coords,allow_pickle=False)
    sizes=[p[0]for p in pairs]
    out=dict(sides=sizes,units=groups+['池底与管座','池栏','水面'],sha=details['sha'],
       checked=len(entities)*8,raw=abc((work/'readback.npy').read_bytes()),source=abc(data),error=max(p['maxCorner']for p in sizes))
    save(work/'mesh.json',out)
    print('PASS spire mesh',out['sha'],out['checked'],out['error'],[s['n'] for s in sizes],sizes[0]['step'])
if __name__=='__main__':build(*sys.argv[1:])
