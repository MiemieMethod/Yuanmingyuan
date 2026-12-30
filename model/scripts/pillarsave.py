"""仅改动华表四柱所在的实体区。逐一核旧匾、座下平石、透明碰撞格及每件的 NBT。"""
from pillars import *
from volume import Volume
from boards import entity_volume
import zipfile,io,zlib,nbtlib as nb
from nbtlib import String as S,IntArray,Float,Byte,Compound as C,List as L
from collections import defaultdict
NS='ymy_anyou40'
def raw(e):
    f=io.BytesIO();e.write(f);return f.getvalue()
def serial(e):return uuid.UUID(bytes=struct.pack('>iiii',*e['UUID']))
def make(i,row):
    k,g,m,p,s,q=row
    return C(dict(id=S('minecraft:block_display'),UUID=IntArray(struct.unpack('>iiii',uid(i).bytes)),
        Tags=L[S]([S(NS),S(NS+'_site'+str(k)),S(NS+'_part'+str(g))]),Pos=ship.dbl(origins[k]),
        Motion=ship.dbl([0.,0.,0.]),Rotation=ship.flt([0.,0.]),OnGround=Byte(0),Fire=nb.Short(-1),Silent=Byte(1),
        Invulnerable=Byte(1),NoGravity=Byte(1),billboard=S('fixed'),width=Float(0),height=Float(0),
        shadow_radius=Float(0),shadow_strength=Float(0),view_range=Float(.83 if g in (1,4,5) else 2.58),
        block_state=C(dict(Name=S('minecraft:'+palette[m][0]))),transformation=C(dict(translation=ship.flt(p),
            scale=ship.flt(s),left_rotation=ship.flt(q),right_rotation=ship.flt([0.,0.,0.,1.])))))
def vol(z):return f'r.0.{z}.mca'
def read(buf,z):
    cells=defaultdict(list);seen=set();detail={};used={0,1}
    for k in range(1024):
        start=int.from_bytes(buf[k*4:k*4+3],'big')
        if not start:continue
        count=buf[k*4+3]
        slots=set(range(start,start+count))
        assert count and not used.intersection(slots)
        used|=slots
        off=4096*start
        length=int.from_bytes(buf[off:off+4],'big')
        assert 4<length and length+4<=4096*count and buf[off+4]==2
        f=io.BytesIO(zlib.decompress(buf[off+5:off+4+length]))
        doc=nb.File.parse(f)
        pos=tuple(map(int,doc['Position']))
        assert not f.read() and int(doc['DataVersion'])==3465 and pos==(k%32,32*z+k//32)
        for e in doc['Entities']:
            ident=serial(e);assert ident not in seen
            seen.add(ident)
            a,b,c=e['Pos']
            assert (int(a)//16,int(c)//16)==pos
            if NS in e.get('Tags',[]):
                assert str(e['id'])=='minecraft:block_display'
                detail[ident]=e
            else:
                assert str(e['id'])=='minecraft:item_frame'
                cells[pos].append(e)
    assert used==set(range(len(buf)//4096))
    return cells,detail
def backup(z):return work/('original-'+vol(z))
def old_map(entries):return {k:[raw(e)for e in a]for k,a in entries.items()}
def check_layer(buf,z,g):
    old,new=read(buf,z)
    prior,empty=read(backup(z).read_bytes(),z)
    assert not empty and old_map(old)==old_map(prior)
    which=set()
    for i,row in enumerate(g['rows']):
        a=uid(i)
        assert raw(new[a])==raw(make(i,row)),i
        which.add(a)
    assert set(new)==which and len(which)==len(g["rows"])==4540
    return dict(old=sum(map(len,old.values())),parts=len(new),digest=hashlib.sha256(buf).hexdigest())
def get(p):return json.loads(p.read_text('utf8'))
def run(source=None,tag=None):
    check()
    g=repeat()
    assert get(model)==g
    assert landmarks(g)==lattice.read_text('ascii')
    v=Volume(294,65,872,390,94,972,source,tag)
    assert len(set(positions()))==404
    for x,y,z in positions():assert v.block(x,y,z)=='barrier'
    for x,z,s,d in pillars:
        assert all(v.block(x+i*s,68,z+j*d)=='polished_diorite'for i in range(-2,4)for j in range(-2,4))
        assert all(v.block(x+2*s,80,z+j*d)=='air'for j in range(-2,3))
    vals={}
    for z in [1]:
        check()
        if source:
            with zipfile.ZipFile(source)as a:
                buf=a.read(tag+'/entities/'+vol(z))
        else:
            out=folder/'entities'/vol(z)
            assert out.is_file()and not(folder/'session.lock').exists()
            now=out.read_bytes()
            prior,existing=read(now,z)
            saved=backup(z)
            if not saved.exists():
                assert not existing and prior
                saved.write_bytes(now)
            assert old_map(read(saved.read_bytes(),z)[0])==old_map(prior)
            for i,row in enumerate(g['rows']):
                x,_,y=map(int,origins[row[0]])
                if y//512==z:
                    prior[(x//16,y//16)].append(make(i,row))
            buf=entity_volume(0,z,prior)
            check_layer(buf,z,g)
            pending=work/('writing-'+vol(z))
            pending.write_bytes(buf)
            assert pending.read_bytes()==buf and out.read_bytes()==now
            check();pending.replace(out)
            buf=out.read_bytes()
        vals[vol(z)]=check_layer(buf,z,g)
    report=dict(volume=dict(v.report(),bounds=list(v.bounds)),regions=vals,displays=len(g['rows']),
        layers=dict(Counter(g['layers'][r[1]]for r in g['rows'])),origins=g['anchors'],material=dict(Counter(palette[r[2]][0]for r in g['rows'])),
        proof=hashlib.sha256(lattice.read_bytes()).hexdigest(),fixed=404,base=144,holes=4)
    if source:assert report==get(work/'world.json')
    (work/('zip.json' if source else 'world.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print('PASS pillars','zip'if source else'world',report['displays'],report['proof'],vals)
if __name__=='__main__':run(*sys.argv[1:])
