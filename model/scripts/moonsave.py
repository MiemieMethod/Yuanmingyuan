"""仅写入三座石塔所在两处实体分区。对旧实体、组装及底脚作逐项复核。"""
from moonstone import *
from volume import Volume
from boards import entity_volume
import zipfile,io,zlib,nbtlib as nb
from nbtlib import String as S,IntArray,Float,Byte,Compound as C,List as L
from collections import defaultdict
NS='ymy_santan38'
def raw(e):
    f=io.BytesIO();e.write(f);return f.getvalue()
def serial(e):return uuid.UUID(bytes=struct.pack('>iiii',*e['UUID']))
def make(i,row):
    k,g,m,p,s,q=row
    return C(dict(id=S('minecraft:block_display'),UUID=IntArray(struct.unpack('>iiii',uid(i).bytes)),
        Tags=L[S]([S(NS),S(NS+'_site'+str(k)),S(NS+'_part'+str(g))]),Pos=ship.dbl(origins[k]),
        Motion=ship.dbl([0.,0.,0.]),Rotation=ship.flt([0.,0.]),OnGround=Byte(0),Fire=nb.Short(-1),Silent=Byte(1),
        Invulnerable=Byte(1),NoGravity=Byte(1),billboard=S('fixed'),width=Float(0),height=Float(0),
        shadow_radius=Float(0),shadow_strength=Float(0),view_range=Float(2.24),
        block_state=C(dict(Name=S('minecraft:'+palette[m][0]))),transformation=C(dict(translation=ship.flt(p),
            scale=ship.flt(s),left_rotation=ship.flt(q),right_rotation=ship.flt([0.,0.,0.,1.])))))
def vol(z):return f'r.5.{z}.mca'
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
        assert not f.read() and int(doc['DataVersion'])==3465 and pos==(160+k%32,32*z+k//32)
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
        if towers[row[0]][1]//512!=z:continue
        a=uid(i)
        assert raw(new[a])==raw(make(i,row)),i
        which.add(a)
    assert set(new)==which and len(which)==(708 if z==0 else 354)
    return dict(old=sum(map(len,old.values())),parts=len(new),digest=hashlib.sha256(buf).hexdigest())
def get(p):return json.loads(p.read_text('utf8'))
def run(source=None,tag=None):
    check()
    g=repeat()
    assert get(model)==g
    assert landmarks(g)==lattice.read_text('ascii')
    v=Volume(2870,59,488,2944,82,528,source,tag)
    for x,z in towers:
        for i in [-1,0,1]:
            for j in [-1,0,1]:
                assert v.block(x+i,65,z+j)==('polished_diorite_slab'if i and j else 'polished_diorite')
                assert v.block(x+i,66,z+j)=='barrier'
        for y in range(67,71):assert v.block(x,y,z)=='barrier'
    for x,z in [(2883,500),(2885,502),(2885,510),(2883,512)]:
        assert v.block(x,71,z)=='pointed_dripstone'
        assert v.block(x,73,z)=='water'
        assert all(v.block(x+i,73+j,z+k)not in ('air','water','cave_air')for i,j,k in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)])
    vals={}
    for z in [0,1]:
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
                x,y=towers[row[0]]
                if y//512==z:
                    prior[(x//16,y//16)].append(make(i,row))
            buf=entity_volume(5,z,prior)
            check_layer(buf,z,g)
            pending=work/('writing-'+vol(z))
            pending.write_bytes(buf)
            assert pending.read_bytes()==buf and out.read_bytes()==now
            check();pending.replace(out)
            buf=out.read_bytes()
        vals[vol(z)]=check_layer(buf,z,g)
    report=dict(volume=dict(v.report(),bounds=list(v.bounds)),regions=vals,displays=len(g['rows']),
        layers=dict(Counter(g['layers'][r[1]]for r in g['rows'])),origins=g['anchors'],material=dict(Counter(palette[r[2]][0]for r in g['rows'])),
        proof=hashlib.sha256(lattice.read_bytes()).hexdigest(),anchors=39,corners=12,dripPoints=4)
    if source:assert report==get(work/'world.json')
    (work/('zip.json' if source else 'world.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print('PASS Three towers','zip'if source else'world',report['displays'],report['proof'],vals)
if __name__=='__main__':run(*sys.argv[1:])
