"""从 Java 世界包实体区取全部龛壁和水帘构件，用转移到池心后的局部坐标绘制。"""
from cascadesave import *
import numpy as np
from scipy.spatial.transform import Rotation
def get(f):return json.loads(f.read_text('utf8'))
def abc(b):return hashlib.sha256(b).hexdigest()
def emit(d,v,entities):
    pack=struct.Struct('<10f4Bf')
    raw=bytearray()
    counts=Counter();levels=Counter();meta=[];splash=0
    peak=0;packed=0;phase={};n=len(d['rows'])
    # 先勾稽各盘。每个盘体有分段石芯、承台、蓄水层、五重曲线唇和前缘垂瓣。
    starts=[j for j,t in enumerate(d['rows'])if t[1]==11]
    first=min(starts)
    i=first
    for level,rec in enumerate(d['levels'],1):
        pieces=2*(7 if level<3 else 9 if level<6 else 13)+1
        assert rec['level']==level
        for k in range(pieces):
            assert [a[1]for a in d['rows'][i:i+3]]==[11,11,13]
            phase[i]=phase[i+1]=phase[i+2]=(level,0.)
            i+=3
        cnt=rec['threads']
        for k in range(5*(cnt+2)+4*(cnt+1)+4):
            assert d['rows'][i][1]==11
            phase[i]=(level,0.);i+=1
    assert i+7==max(starts)
    for j in range(i,i+8):
        assert d['rows'][j][1]==11;phase[j]=(7,0.)
    i+=8
    for q in d['streams']:
        a=q['i'];b=q['j']
        if a==0:
            for k in range(6):
                assert d['rows'][i][1]==12;phase[i]=(0,(k+.5)/6.);i+=1
        else:
            for k in range(10+int(b%2==0)):
                assert d['rows'][i][1]==(13 if k<3 else 14 if k<9 else 15)
                phase[i]=(a,[.0,.036,.09,.21,.43,.77,.21,.43,.77,.949,.993][k])
                i+=1
    assert i==n
    def put(c,h,q,rgb,part,lv=0,t=0):
        raw.extend(pack.pack(*c,*h,*q,*rgb,part+(210 if 12<=part<16 else 0),lv*2.+t))
        counts[part]+=1
    for i,(j,k,m,p,size,q)in enumerate(d['rows']):
        e=entities[ident(i)]
        assert list(e['Pos'])==d['anchors'][j]and str(e['block_state']['Name'])=='minecraft:'+palette[m][0]
        assert str(e['Tags'][2])==NS+'_part'+str(k)and abs(float(e['view_range'])-ranges[j])<.000001
        record=e['transformation']
        x,h,quat=[np.array(record[c],float)for c in ('translation','scale','left_rotation')]
        ref=V(e['Pos'])-origin;corners=ship.corner(x,h,quat)+ref
        peak=max(peak,float(abs(corners-(ship.corner(p,size,q)+ref)).max()))
        center=x+ref+Rotation.from_quat(quat).as_matrix()@(h*.5)
        level,t=phase.get(i,(0,0.))
        if level:levels[level]+=1
        rgb=list(bytes.fromhex(palette[m][1]))
        put(center,h*.5,quat,rgb,k,level,t)
        r=pack.unpack_from(raw,len(raw)-pack.size)
        z=V(r[:3]);half=V(r[3:6]);angle=V(r[6:10])
        c=z-Rotation.from_quat(angle).as_matrix()@half
        packed=max(packed,float(abs(ship.corner(c,half*2,angle)-corners).max()))
        meta.append([i,j,k,m,*center,*(h*.5),*quat,level,t])
    assert max(packed,peak)<.000006 and len(meta)==7954
    assert set(levels)==set(range(1,8))
    source=[]
    for x in range(-18,19):
        for z in range(-6,15):
            name=v.block(4204+x,68,605+z)
            color={'grass_block':'778554','smooth_quartz':'dad3bc','water':'5b9caa','polished_diorite':'bab6ad',
                   'polished_granite':'b7816c','cut_sandstone':'c8b184'}[name]
            water=name=='water'
            put([x,-.5-.0625*water,z],[.5,.5-.0625*water,.5],[0,0,0,1],list(bytes.fromhex(color)),16 if not water else 17)
            source.append((x,z,name))
    assert counts[17]==253 and counts[16]+counts[17]==777
    assert len(raw)==48*(n+777)
    (work/'arch.bin').write_bytes(raw)
    return dict(n=len(raw)//48,origin=origin.tolist(),sha=abc(raw),groups=[counts[i]for i in range(18)],levels=levels,
               step=Counter(c[2]for c in source),maxCorner=peak,maxTransfer=packed),meta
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
    assert np.array_equal(coords[:,0],np.arange(7954))
    np.save(work/'readback.npy',coords,allow_pickle=False)
    out=dict(mesh=mesh,units=groups+['石岸','池水'],sha=details['sha'],checked=len(entities)*8,
        raw=abc((work/'readback.npy').read_bytes()),source=abc(data),error=mesh['maxTransfer'])
    save(work/'mesh.json',out)
    print('PASS cascade mesh',out['checked'],out['error'],mesh['n'],mesh['levels'])
if __name__=='__main__':build(*sys.argv[1:])
