"""御道前盖器。读取区块实体与两圈原铺方，保留独立的方块展示与实体坐标。"""
from urnsave import *
from walkshape import catalog
import numpy as np
from scipy.spatial.transform import Rotation
def get(f):return json.loads(f.read_text('utf8'))
def abc(b):return hashlib.sha256(b).hexdigest()
origin=V([OX+.5,69.,OZ+.5])
extra=[['chiseled_quartz_block','e1ddd3'],['polished_diorite','bdb9ae'],['cut_sandstone','d0bd88']]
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
    assert max(packed,peak)<.000006 and len(meta)==9778
    source=Counter()
    for x,y,z,actual in get(reference/'paving.json'):
        assert v.val(x,y,z)==sid(actual)
        k=0 if x>OX else 1
        assert abs(x-centers[k])<=3 and y==68 and abs(z-OZ)<=3
        mid=len(palette)+next(i for i,r in enumerate(extra)if r[0]==actual)
        source[actual]+=1
        assert list(map(list,catalog()[v.val(x,y,z)]))==[[0.,0.,0.,1.,1.,1.]]
        c=B.T@(V([x+.5,y+.5,z+.5])-origin)
        put(c,V([.5,.5,.5]),[0,0,0,1],18,k+2,mid)
    assert counts[18]==98 and len(raw)==48*len(meta)
    assert len(counts)==19 and len(parts)==4
    (work/'arch.bin').write_bytes(raw)
    return dict(n=len(meta),origin=origin.tolist(),sha=abc(raw),groups=[counts[i]for i in range(19)],
                parts=[parts[i]for i in range(4)],step=dict(source),maxCorner=peak,maxTransfer=packed),meta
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
    out=dict(mesh=mesh,units=groups+['原铺方'],parts=labels+['东铺方','西铺方'],sha=details['sha'],checked=len(entities)*8,
        raw=abc((work/'readback.npy').read_bytes()),source=abc(data),error=mesh['maxTransfer'])
    save(work/'mesh.json',out)
    print('PASS Urn mesh',out['checked'],out['error'],mesh['n'],mesh['parts'])
if __name__=='__main__':build(*sys.argv[1:])
