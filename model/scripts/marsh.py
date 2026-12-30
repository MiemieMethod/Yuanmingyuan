"""池面小景。只在既有莲叶上安花，鱼用原版活体，严禁往池中添造块状支架。"""
import nbtlib as nb
from nbtlib import Compound as C, String as S, Float, Double, Byte, Int, Short, IntArray, List as L
import sys, os, math, io, zlib, struct, uuid, json, hashlib, zipfile, collections, random
from itertools import product
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from walkroute import ROOT,AUDIT,CACHE,WORLD,read,guard
from boards import entity_volume
from anvil import read_chunk,decode_chunk
from blockstates import NAME
TAG='ymy_pool1860'
LOT=ROOT/'data/relief60/pads.json'
J=AUDIT/'pond'
BASE=CACHE/'tablets'
def content(rx,rz,raw):
    bins={};seen=set()
    for k in range(1024):
        start=int.from_bytes(raw[k*4:k*4+3],'big')*4096
        if not start:continue
        span=raw[k*4+3]*4096
        assert start>=8192 and start+span<=len(raw)
        for at in range(start,start+span,4096):
            assert at not in seen
            seen.add(at)
        end=start+4+int.from_bytes(raw[start:start+4],'big')
        assert end<=start+span and raw[start+4]==2
        v=io.BytesIO(zlib.decompress(raw[start+5:end]))
        c=nb.File.parse(v)
        loc=tuple(map(int,c['Position']))
        assert not v.read()and loc==(rx*32+k%32,rz*32+k//32)and int(c['DataVersion'])==3465
        bins[loc]=list(c['Entities'])
    return bins
def flt(v):return L[Float](list(map(Float,v)))
def dbl(v):return L[Double](list(map(Double,v)))
def unique(t):return uuid.uuid5(uuid.NAMESPACE_URL,'ymy1860/pool/'+t)
def base(kind,key,xyz,yaw=0):
    return C(id=S('minecraft:'+kind),Tags=L[S]([S(TAG),S(key)]),UUID=IntArray(list(struct.unpack('>iiii',unique(key).bytes))),
             Pos=dbl(xyz),Motion=dbl([0,0,0]),Rotation=flt([yaw,0]),OnGround=Byte(0),Fire=Short(-1),Air=Short(300),Invulnerable=Byte(1))
def petal(i,j,org,bid,r,t,phi,offset,length,depth,width):
    # 局部 x 沿花瓣径向，z 横切。外瓣微展，内瓣内收，先倾斜再绕水面法线回转。
    mat=Rotation.from_euler('zy',[phi,-t])
    size=np.array([length,depth,width],dtype='f')
    centre=np.array([r*math.cos(t),offset,r*math.sin(t)])
    trans=(centre-mat.apply(size*.5)).astype('f')
    quat=mat.as_quat().astype('f')
    key='lotus%03d_%02d'%(i,j)
    tag=base('block_display',key,org)
    tag.update(Silent=Byte(1),NoGravity=Byte(1),billboard=S('fixed'),width=Float(0),height=Float(0),
        shadow_radius=Float(0),shadow_strength=Float(0),view_range=Float(.63),
        block_state=C(Name=S('minecraft:'+bid)),transformation=C(translation=flt(trans),scale=flt(size),left_rotation=flt(quat),right_rotation=flt([0,0,0,1])))
    pts=np.array([trans+mat.apply(size*np.array([k&1,(k>>1)&1,(k>>2)&1]))for k in range(8)])
    assert pts[:,1].min()>=.09375-1e-6 and pts[:,1].max()<=.55 and np.abs(pts[:,[0,2]]).max()<.47
    row=[str(unique(key)),'minecraft:'+bid,*org,0,*('%.9f'%v for v in pts.flatten())]
    return tag,' '.join(map(str,row))
def blooms(sites):
    rng=random.Random(18600707)
    assert len(sites)==168 and len({(x,z) for x,z,_ in sites})==168
    for i,(x,z,c)in enumerate(sites):
        assert c in ('white_carpet','pink_carpet')
        org=(x+.5,66.,z+.5)
        chi=rng.random()*math.tau
        pale=c=='white_carpet'
        phase=i%5
        growth=[.64,.80,.90,1.,1.035][phase]
        for j in range(9):
            outer=j<5
            phi=math.radians((26 if outer else 52)+(3-phase)*5+rng.uniform(-3,3))
            t=chi+(j/5 if outer else (j-5)/4+.08)*math.tau
            basepoint=.042 if outer else .025
            length=(.278 if outer else .19)*growth
            depth=.048 if outer else .058
            width=(.17 if outer else .113)*growth
            radial=basepoint+.5*length*math.cos(phi)
            height=(.123 if outer else .159)+.5*length*math.sin(phi)
            material=('white_concrete' if outer else 'quartz_block')if pale else ('pink_concrete'if outer else 'cherry_planks')
            yield petal(i,j,org,material,radial,t,phi,height,length,depth,width)
        yield petal(i,9,org,'yellow_concrete',0,chi,0,.205,.113,.126,.113)
def water_test(fetch):
    cache={}
    def block(x,y,z):
        c=x//16,z//16
        if c not in cache:
            guard()
            cache[c]=decode_chunk(fetch(*c))[:,124:134,:].copy()
        return NAME[cache[c][z%16,y-60,x%16]]
    return block
def schools(block):
    # 资料573 文件第211页。色种仅作呼应。按未来观察距离布置起始位置，实体自行游动。
    shades=[(0,0),(1,14),(14,0),(14,14),(10,10),(0,14),(0,1),(14,1)]
    patterns=[(1,2),(1,4),(1,5),(0,1),(1,4),(0,5),(1,1),(1,3)]
    slots=[(949,1859),(969,1896),(963,1913),(986,1910),(1007,1903),(1029,1915),(1030,1860),(1006,1847)]
    chosen=[]
    rng=random.Random(18600914)
    for s,(cx,cz) in enumerate(slots):
        yaw=rng.randrange(360)
        for j,(dx,dz)in enumerate([(0,0),(2,2),(-3,1),(1,-3)]):
            xp=cz+dz;u=cx+dx
            cand=sorted(((u+a,xp+b)for a in range(-16,17)for b in range(-16,17)),key=lambda q:(q[0]-u)**2+(q[1]-xp)**2)
            for x,z in cand:
                if not (937<=x<=1047 and 1836<=z<=1922):continue
                if any(math.hypot(x-xx,z-zz)<2 for xx,zz in chosen):continue
                if all(block(x+vx,vy,z+vz)=='water'for vx,vy,vz in product(range(-1,2),range(63,66),range(-1,2))):
                    break
            else:raise ValueError((cx,cz))
            chosen.append((x,z))
            i=(s*3+j)%8
            a,b=shades[i];h,k=patterns[i]
            variant=h+(k<<8)+(a<<16)+(b<<24)
            key='goldfish%02d'%(s*4+j)
            xyz=[x+.5,[64.1,64.42,63.8,64.83][j],z+.5]
            angle=(yaw+rng.randrange(-23,24))%360
            fish=base('tropical_fish',key,xyz,angle)
            fish.update(Health=Float(3.),Variant=Int(variant),FromBucket=Byte(1),PersistenceRequired=Byte(1))
            yield fish,' '.join(map(str,[unique(key),variant,*xyz,angle,h,k,a,b]))
def ser(q):
    b=io.BytesIO()
    nb.File(q).write(b)
    return b.getvalue()
def check_lotus_pass(buf):
    # 水木明瑟、文源阁和园池共用 r.2.1。分层回读，校对莲花的块、位置、四元数和实体次序。
    rows=content(2,1,buf)
    extra=collections.defaultdict(list)
    for e,_ in blooms(read(LOT)):
        x,y,z=map(float,e['Pos'])
        if (int(x)//512,int(z)//512)==(2,1):extra[int(x)//16,int(z)//16].append(e)
    if not (BASE/'petals-lattice.tsv').exists():
        assert not any(TAG in e.get('Tags',[])for seq in rows.values()for e in seq)
        return buf
    assert sum(map(len,extra.values()))==490
    old={}
    for k,v in rows.items():
        num=len(extra.get(k,[]))
        left=v[:len(v)-num]
        if left:old[k]=left
        assert not any(TAG in e.get('Tags',[])for e in left)
        if num:assert list(map(ser,v[-num:]))==list(map(ser,extra[k]))
    assert set(extra)<=set(rows)
    return entity_volume(2,1,old)
def main():
    mode=sys.argv[1]
    assert mode in ('plan','install','world','zip')
    J.mkdir(exist_ok=True)
    zf=zipfile.ZipFile(sys.argv[2]) if mode=='zip'else None
    maps={}
    def fetch(cx,cz):
        if zf is None:return read_chunk(WORLD,cx,cz)
        key=cx//32,cz//32
        if key not in maps:maps[key]=zf.read(sys.argv[3]+'/region/r.%d.%d.mca'%key)
        arr=maps[key]
        i=4*((cx&31)+(cz&31)*32)
        p=int.from_bytes(arr[i:i+3],'big')*4096
        n=int.from_bytes(arr[p:p+4],'big')
        assert p>=8192 and arr[p+4]==2
        v=io.BytesIO(zlib.decompress(arr[p+5:p+4+n]))
        doc=nb.File.parse(v)
        assert not v.read()and int(doc['xPos'])==cx and int(doc['zPos'])==cz
        return doc
    block=water_test(fetch)
    sites=read(LOT)
    for x,z,_ in sites:assert block(x,65,z)=='water'and block(x,66,z)=='lily_pad'and block(x,67,z)=='air',(x,z,block(x,67,z))
    flowers=list(blooms(sites))
    fish=list(schools(block))
    assert len(flowers)==1680 and len(fish)==32
    for label,group in [('petals',flowers),('schools',fish)]:
        s=''.join(row+'\n' for tag,row in group)
        path=BASE/(label+'-lattice.tsv')
        if mode in ('plan','install'):path.write_text(s,encoding='utf8')
        else:assert path.read_text('utf8')==s
    byreg=collections.defaultdict(lambda:collections.defaultdict(list));keys=set()
    for tag,_ in flowers+fish:
        x,y,z=map(float,tag['Pos'])
        cx,cz=int(x)//16,int(z)//16
        uid=tuple(map(int,tag['UUID']))
        assert uid not in keys
        keys.add(uid)
        byreg[cx//32,cz//32][cx,cz].append(tag)
    stats=[];h=hashlib.sha256();writes={}
    for (rx,rz),ar in sorted(byreg.items()):
        guard()
        name='entities/r.%d.%d.mca'%(rx,rz)
        path=WORLD/name
        if zf:raw=zf.read(sys.argv[3]+'/'+name)
        else:raw=path.read_bytes()if path.is_file()else None
        old=content(rx,rz,raw)if raw else {}
        before={};expected={}
        prior=0;already=0
        for pt,ls in sorted(old.items()):
            before[pt]=[]
            for tag in ls:
                if TAG in tag.get('Tags',[]):already+=1;continue
                assert tuple(map(int,tag['UUID']))not in keys
                before[pt].append(tag);prior+=1
            if before[pt]:expected[pt]=before[pt][:]
        for pt,ls in sorted(ar.items()):expected.setdefault(pt,[]).extend(ls)
        packed=entity_volume(rx,rz,expected)
        restored=content(rx,rz,packed)
        def exact(cc):return {pt:list(map(ser,ls))for pt,ls in cc.items()}
        assert exact(restored)==exact(expected)
        assert already in (0,sum(map(len,ar.values()))),(rx,rz,already)
        if mode=='install' and already==0:writes[path]=packed
        elif mode!='plan':assert already and exact(old)==exact(restored)
        h.update(packed)
        stats.append([rx,rz,prior,len(ar),sum(map(len,ar.values()))])
    if zf:zf.close()
    for path,packed in writes.items():
        new=path.with_suffix('.pool-part')
        new.write_bytes(packed)
        assert new.read_bytes()==packed
        os.replace(new,path)
    report=dict(pads=len(sites),flowers=len(flowers),fish=len(fish),schools=8,areas=stats,positions=[[float(v)for v in t['Pos']]for t,_ in fish],counts=dict(collections.Counter(c for _,_,c in sites)),sha256=h.hexdigest())
    if mode in ('world','zip'):assert read(J/'install.json')==report
    (J/(mode+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('PASS pond',mode,report['pads'],report['flowers'],report['fish'],sum(t[2]for t in stats),report['sha256'],flush=True)
if __name__=='__main__':main()
