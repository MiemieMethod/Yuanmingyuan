"""从压缩存档和散存档各读一次，先由展示框反求每个挂点，再检验地图和山路。"""
from volume import *
from mapitems import palette
import math,json,csv,gzip
from PIL import Image
work=audit/'crane'
photos=work/'photos'
def read(f):return f.read_text('utf-8-sig')
def obj(f):return json.loads(read(f))
def dump(f,x):
    check()
    f.write_text(json.dumps(x,ensure_ascii=False,indent=1,allow_nan=False),'utf8')
def sha(raw):return hashlib.sha256(raw).hexdigest()
spec=obj(ROOT/'data/crane36.json')
def proof(source=None,tag=None):
    check()
    work.mkdir(exist_ok=True)
    photos.mkdir(exist_ok=True)
    v=Volume(2032,60,495,2290,112,852,source,tag)
    plates=[a for a in obj(CACHE/'tablets/views.json')if str(a['no'])in spec['register']]
    assert len(plates)==7 and len(set(d['text']for d in plates))==7
    expected={m for t in plates for m in range(t['first'],t['first']+5)}
    assert len(expected)==35
    frames={};seen=set()
    if source:z=zipfile.ZipFile(source)
    def pull(rel):return z.read(tag+'/'+rel) if source else (folder/rel).read_bytes()
    try:
        for rx,rz in sorted({(r['p'][0]//512,r['p'][2]//512)for r in plates}):
            check()
            b=pull(f'entities/r.{rx}.{rz}.mca')
            for slot in range(1024):
                pos=int.from_bytes(b[slot*4:slot*4+3],'big')*4096
                if not pos:continue
                size=int.from_bytes(b[pos:pos+4],'big')
                assert b[pos+4]==2
                stream=io.BytesIO(zlib.decompress(b[pos+5:pos+4+size]))
                chunk=nbtlib.File.parse(stream)
                assert not stream.read()
                for e in chunk['Entities']:
                    if str(e['id'])!='minecraft:item_frame' or str(e['Item']['id'])!='minecraft:filled_map':continue
                    k=int(e['Item']['tag']['map'])
                    if k not in expected:continue
                    assert k not in frames
                    assert all(int(e[f])==1 for f in ['Fixed','Invisible','Invulnerable']) and int(e['ItemRotation'])==0
                    p=tuple(int(e['Tile'+c])for c in 'XYZ')
                    assert tuple(chunk['Position'])==(p[0]//16,p[2]//16)
                    assert p not in seen and 'ymy_tablet'in e['Tags']
                    seen.add(p)
                    frames[k]=(p,int(e['Facing']),tuple(float(q)for q in e['Pos']))
        assert set(frames)==expected
        strokes=np.load(CACHE/'tablets/strokes.npy',mmap_mode='r')
        ink=np.load(CACHE/'tablets/ink.npy',mmap_mode='r')
        table=palette()
        raw=[]
        for t in plates:
            x,y,b=t['p']
            assert t['tiles']==5 and t['form']=='黑漆' and t['side']in ('south','east')
            assert t['base']=='polished_blackstone' and t['view']['clear']==15 and t['view']['centre']
            dx,dz,face=(0,1,3)if t['side']=='south'else (1,0,5)
            images=[];t['parts']=[]
            for j in range(5):
                k=t['first']+j
                p,side,pos=frames[k]
                assert side==face and p==(x+dz*(j-2),y,b-dx*(j-2))
                u,h,w=p
                assert pos==(u+.5-dx*.46875,h+.5,w+.5-dz*.46875)
                assert v.block(*p)=='air' and v.block(u-dx,h,w-dz)==t['base']
                f=io.BytesIO(gzip.decompress(pull(f'data/map_{k}.dat')))
                m=nbtlib.File.parse(f)['data']
                assert not f.read() and int(m['locked'])==1 and int(m['trackingPosition'])==int(m['scale'])==0
                assert int(m['xCenter'])==u and int(m['zCenter'])==w
                d=np.asarray(m['colors']).astype('u1').reshape(128,128)
                assert d.min()>=4 and d.max()<248
                assert np.array_equal(strokes[k-246],d) and np.array_equal(ink[k-246],table[d])
                images.append(d)
                raw.append(d.tobytes())
                t['parts'].append(dict(id=k,xyz=p,sha256=sha(d.tobytes())))
            full=np.hstack(images)
            t['sha256']=sha(full.tobytes())
            if source:Image.fromarray(table[full]).save(photos/(str(t['no'])+'额.png'))
    finally:
        if source:z.close()
    track=obj(audit/'walk-all.json')
    caves=[]
    for x,z0,z1,direction in [(2252,602,606,-1),(2152,544,550,1)]:
        pts=track[109]['paths'][0]
        part=[]
        for step,(a,y,c) in enumerate(pts):
            if x==a and (c==z0-1 or c==z1+1 or (x==2252 and c==608)):
                assert all(v.block(a,h,c)=='air'for h in range(y,98)),('洞口应开敞',a,c)
            if not(x==a and z0<=c<=z1):continue
            blocks=[v.block(a,h,c)for h in range(y,98)]
            height=next((i for i,m in enumerate(blocks)if m!='air'),0)
            assert height>=2 and height<13,(a,y,c,blocks)
            part.append(dict(step=step,p=[a,y,c],height=height,soffit=blocks[height]))
        assert len(part)==z1-z0+1 and part[-1]['p'][2]-part[0]['p'][2]==(z1-z0)*direction,(x,part)
        caves.append(part)
    report=dict(blocks=v.report(),tiles=len(raw),pixels=sum(map(len,raw)),sha256=sha(b''.join(raw)),plates=plates,caves=caves)
    dump(work/('zip.json'if source else'world.json'),report)
    if source:assert obj(work/'zip.json')==obj(work/'world.json')
    print('PASS Crane', 'ZIP'if source else'world',v.report(),len(raw),report['pixels'],[(c[0]['step'],c[-1]['step'],min(p['height']for p in c))for c in caves])
def fit():
    reg={str(p['id']):p for p in obj(audit/'register.json')}
    points=spec['points']
    old=spec['previous']
    now={i:reg[i]['xz'] for i in points}
    names={i:reg[i]['name']for i in points}
    models={}
    def rms(a):return float(np.sqrt(np.mean(np.sum(np.square(a),axis=1))))
    for k,group in spec['groups'].items():
        assert not set(group).intersection([455,456,1262,1263])
        t=np.array([points[str(i)]for i in group],float)
        u=np.array([now[str(i)]for i in group],float)
        tm,um=t.mean(axis=0),u.mean(axis=0)
        d,e=t-tm,u-um
        for axis in [1,2]:
            scale=np.ones(2)*np.sum(d*e)/np.sum(d*d)if axis==1 else np.sum(d*e,axis=0)/np.sum(d*d,axis=0)
            def project(a):return um+(np.array(a)-tm)*scale
            xz={i:project(p).round(2).tolist()for i,p in points.items()}
            models[k+str(axis)]=dict(anchors=group,scale=scale.tolist(),offset=(um-tm*scale).tolist(),rms=rms(project(t)-u),fit=xz)
    def score(pos):
        return dict(spacing=math.dist(pos['455'],pos['456']),rms=rms([np.subtract(pos[i],m['fit'][i])for m in models.values()for i in old]))
    data=dict(points=points,models=models,old=old,now=now,names=names,before=score(old),after=score(now))
    dump(work/'图97拟合.json',data)
    print('FIT',data['before'],data['after'])
def scans():
    import pymupdf as fitz
    photos.mkdir(exist_ok=True,parents=True)
    rows=list(csv.reader((ROOT/'atlas/卷册校验.csv').open(encoding='utf-8-sig')))[1:]
    r=next(x for x in rows if int(x[0])==2)
    f=Path('references').resolve()/r[2]
    assert sha(f.read_bytes())==r[4]
    with fitz.open(f)as doc:
        def scan(i):
            p=doc[i-1]
            b=doc.extract_image(p.get_images()[0][0])
            a=Image.open(io.BytesIO(b['image'])).convert('RGB')
            assert a.size==(2688,3312),a.size
            return a
        a=Image.new('RGB',(1562,2532))
        for j,p in enumerate([165,164]):
            b=scan(p).transpose(Image.Transpose.ROTATE_90).resize((1562,1266),Image.Resampling.LANCZOS)
            a.paste(b,(0,j*1266))
        a.save(photos/'样1702.webp',quality=96,method=5)
        scan(159).crop((166,1480,790,2510)).save(photos/'油作.png')
    dump(work/'卷页.json',dict(source=f.as_uri(),sha256=r[4],pages=[165,164],crop=[166,1480,790,2510],rotate=90,grid=[781,1266]))
if __name__=='__main__':
    if sys.argv[1]=='scan':scans();fit()
    if sys.argv[1]=='world':proof()
    if sys.argv[1]=='zip':proof(*sys.argv[2:])
