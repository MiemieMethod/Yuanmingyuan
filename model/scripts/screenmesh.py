"""御座与五屏。读 Java 区块的展示实体和实际登阶，转为向西、上、北的局部坐标。"""
from screensave import *
from walkshape import catalog
import numpy as np
from scipy.spatial.transform import Rotation
def get(f):return json.loads(f.read_text('utf8'))
def abc(b):return hashlib.sha256(b).hexdigest()
extra=[['yellow_carpet','e6b731'],['polished_diorite','bfbdb8'],['smooth_sandstone','d6c399'],
       ['cut_sandstone','ccb991'],['chiseled_quartz_block','ddd4bf'],['smooth_quartz','e5e0d7'],
       ['quartz_pillar','dbd3c4'],['grass_block','778443'],['andesite','a49d99'],['chiseled_sandstone','d1bf8e']]
shades=palette+extra
def emit(d,v,entities):
    pack=struct.Struct('<10f4Bf')
    raw=bytearray()
    counts=Counter();parts=Counter();meta=[]
    peak=0;packed=0;n=len(d['rows'])
    def put(c,h,q,g,b,m):
        rgb=list(bytes.fromhex(shades[m][1]))
        raw.extend(pack.pack(*c,*h,*q,*rgb,g,float(b)))
        counts[g]+=1;parts[b]+=1
        meta.append([len(meta),b,g,m,*c,*h,*q])
    for i,(j,k,m,p,size,q)in enumerate(d['rows']):
        e=entities[ident(i)]
        assert list(e['Pos'])==d['anchors'][j]and str(e['block_state']['Name'])=='minecraft:'+palette[m][0]
        assert str(e['Tags'][2])==NS+'_part'+str(k)and abs(float(e['view_range'])-ranges[j])<.000001
        record=e['transformation']
        x,h,quat=[np.array(record[c],float)for c in ('translation','scale','left_rotation')]
        ref=V(e['Pos'])-origin;corners=ship.corner(x,h,quat)+ref
        peak=max(peak,float(abs(corners-(ship.corner(p,size,q)+ref)).max()))
        A=Rotation.from_quat(quat).as_matrix()
        c=B.T@(x+ref+A@(h*.5));R=B.T@A
        put(c,h*.5,Rotation.from_matrix(R).as_quat(),k,j,m)
        r=pack.unpack_from(raw,len(raw)-pack.size)
        z=V(r[:3]);half=V(r[3:6]);angle=V(r[6:10])
        lo=z-Rotation.from_quat(angle).as_matrix()@half
        packed=max(packed,float(abs(ship.corner(lo,half*2,angle)@B.T-corners).max()))
    assert max(packed,peak)<.000006 and len(meta)==13353
    # 仅对原版碰撞外形与完整模型相符的台基、台阶和毯面取样。
    source=Counter()
    hidden=set()
    if (CACHE/'tablets/urn.json').exists():
        from urnbase import cells as vessel_records
        hidden={(x,y,z)for x,y,z,_,end in vessel_records()if end=='barrier'and y<=70}
        assert len(hidden)==36
    pads={}
    if (CACHE/'tablets/obelisk.json').exists():
        from obeliskbase import cells as plinth
        pads={(x,y,z):sid(after)for x,y,z,_,after in plinth()if 4182<=x<=4226 and 676<=z<=701 and y in(69,70)}
        assert len(pads)==(28 if int(CACHE.name[5:])>=59 else 0)
    def step(x,y,z,group):
        if (x,y,z)in pads:
            assert group==20 and pads.pop((x,y,z))==v.val(x,y,z),(x,y,z)
            return
        m=v.block(x,y,z)
        if m=='air':return
        if m=='barrier':
            hidden.remove((x,y,z))
            return
        typ=m.removesuffix('_stairs').removesuffix('_slab')
        mid=len(palette)+next(i for i,r in enumerate(extra)if r[0]==typ)
        source[m]+=1
        shapes=catalog()[v.val(x,y,z)];assert shapes
        for a,b,c,u,t,w in shapes:
            center=B.T@(V([x+(a+u)*.5,y+(b+t)*.5,z+(c+w)*.5])-origin)
            half=V([(u-a)*.5,(t-b)*.5,(w-c)*.5])
            put(center,half,[0,0,0,1],group,group-7,mid)
    for (x,y,z),part in sorted(footprint().items()):
        if y>=71 and tread(OX-x,OZ-z,y-71):
            assert v.val(x,y,z)==sid(part)
            step(x,y,z,19)
    assert counts[19]==22 and source['yellow_carpet']==15
    for x in range(4182,4227):
        for z in range(676,702):
            for y in [69,70]:step(x,y,z,20)
    if int(CACHE.name[5:])==70:
        assert {(x,z) for x in range(4182,4227) for z in range(676,702) if v.block(x,70,z)=='chiseled_sandstone'}=={(4185,690),(4223,690)}
    print('screen paving',counts[20],len(meta),flush=True)
    assert not pads and not hidden and counts[20]==(928 if int(CACHE.name[5:])>=70 else 914 if (CACHE/'tablets/urn.json').exists() else 1056) and len(raw)==48*len(meta)
    assert len(counts)==21 and len(parts)==14
    (work/'arch.bin').write_bytes(raw)
    return dict(n=len(meta),origin=origin.tolist(),sha=abc(raw),groups=[counts[i]for i in range(21)],
                parts=[parts[i]for i in range(14)],step=dict(source),maxCorner=peak,maxTransfer=packed),meta
def build(src,prefix):
    check();d=get(model);assert d==assemble()
    info=get(work/'world.json')
    v=Volume(*d['bounds'],src,prefix)
    assert v.sha==info['blocks']['sha256']
    with zipfile.ZipFile(src)as z:data=z.read(prefix+'/entities/'+vol(1))
    details=proof(data,d,True);assert details==info['detail']
    _,entities=read(data,1)
    mesh,coords=emit(d,v,entities)
    coords=np.asarray(coords,dtype='d')
    assert np.array_equal(coords[:,0],np.arange(mesh['n']))
    np.save(work/'readback.npy',coords,allow_pickle=False)
    out=dict(mesh=mesh,units=groups+['登阶与黄毯','月台'],parts=labels+['登阶与黄毯','月台'],sha=details['sha'],checked=len(entities)*8,
        raw=abc((work/'readback.npy').read_bytes()),source=abc(data),error=mesh['maxTransfer'])
    save(work/'mesh.json',out)
    print('PASS Screen mesh',out['checked'],out['error'],mesh['n'],mesh['parts'])
if __name__=='__main__':build(*sys.argv[1:])
