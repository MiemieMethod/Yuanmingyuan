"""Extract both actual Java volume and entity transforms. Preserve source ranges for the archive comparison."""
from volume import *
from view import geometry
from shipdetail import FILENAME,parse,serial,colors,ANCHOR,groups,inspect,design,debug
import json,collections,uuid,struct
def mesh(source=None,tag=None):
    check()
    v=Volume(2728,62,1377,2758,77,1386,source,tag)
    if source:
        with zipfile.ZipFile(source) as z:raw=z.read(tag+'/'+FILENAME)
    else:raw=(folder/FILENAME).read_bytes()
    verify=inspect(raw,design())
    assert verify==json.loads((debug/'report.json').read_text('utf8'))
    _,frames=0,[]
    indexed={}
    for line in parse(raw).values():
        for e in line:
            uid=uuid.UUID(bytes=struct.pack('>iiii',*e['UUID']))
            if e['id']=='minecraft:block_display':indexed[uid]=e
            else:frames.append(str(uid))
    pieces=[];materials=colors.copy()
    for k,(g,m,p,s,q) in enumerate(design()):
        e=indexed[serial(k)]
        assert np.array_equal(ANCHOR,np.array(e['Pos'],float))
        assert str(e['block_state']['Name'])=='minecraft:'+materials[m][0]
        tr=e['transformation']
        a,b,c,d=([float(x)for x in tr[h]]for h in ('translation','scale','left_rotation','right_rotation'))
        assert d==[0,0,0,1] and np.allclose(a,p)and np.allclose(b,s)and np.allclose(c,q)
        pieces.append([g,m,a,b,c])
    assert len(pieces)==len(indexed)
    by=collections.Counter()
    pal,boxes=geometry(np.unique(v.grid))
    solids=[]
    for z,y,x in np.argwhere((v.grid!=0)&(v.grid!=sid('water'))):
        i=int(v.grid[z,y,x])
        m=NAME[i];by[m]+=1
        base=np.array([2728+x,62+y,1377+z])-ANCHOR
        X,Y,Z=base
        assert -14<=X<=10 and -2<=Y<=4 and -2.5<=Z<=1.5
        g=8 if X< -11 or X<=-10 and Y>=3 else 7 if Y>=1 and -3<=X<=5 and abs(Z+.5)<1.6 else 6
        shapes=boxes[boxes[:,0]==i][:,1:]
        materials[m]=[m,bytes(pal[i,:3].astype('u1')).hex()]
        if m=='white_stained_glass_pane':materials[m]=[m,'b3c7bb']
        if not len(shapes):shapes=np.array([[0,0,0,1,1,1]])
        for sh in shapes:
            a,b=sh[:3],sh[3:]
            assert np.all(b>a)
            solids.append([g,m,(a+base).round(7).tolist(),(b-a).astype(float).round(7).tolist(),[0,0,0,1]])
    count=sum(by.values())
    out=dict(volume=v.report(),entityRegion=verify['sha256'],materialTotals=by,baseCells=count,
             baseBoxes=len(solids),displays=len(pieces),otherFrames=len(frames))
    print(out,flush=True)
    scene=dict(groups=groups+['船底与两舷','舱柱门窗','尾舵底模'],materials=materials,
               pieces=solids+pieces,origin=ANCHOR.tolist(),info=out)
    js=json.dumps(scene,ensure_ascii=False,separators=(',',':'))
    path=debug/'viewer.json'
    if not source:path.write_text(js,'utf8')
    else:
        assert js==path.read_text('utf8')
        out['sceneSha256']=hashlib.sha256(js.encode()).hexdigest()
        (debug/'model-zip.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
    print('PASS boat mesh',len(solids),len(pieces),len(frames),hashlib.sha256(js.encode()).hexdigest())
if __name__=='__main__':mesh(*sys.argv[1:])
