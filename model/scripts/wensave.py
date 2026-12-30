"""按各件原点写入文源阁。逐区块保留其他展示实体。"""
from wen import *
import struct
work=wdir
from volume import folder
from volume import Volume
from boards import entity_volume
import zipfile,io,zlib,nbtlib as nb
from nbtlib import String as S,IntArray,Float,Byte,Compound as C,List as L
from collections import defaultdict
NS=ns
def raw(e):
    f=io.BytesIO();e.write(f);return f.getvalue()
def serial(e):return uuid.UUID(bytes=struct.pack('>iiii',*e['UUID']))
def make(i,row,scene):
    b,g,m,p,s,q=row
    anchor=scene['anchors'][b]
    big=b==115
    size=0 if big else 5.2 if b>=116 else 3.5 if b<103 else 2.
    height=0 if big else 5. if b>=116 else 4.8 if b<103 else 1.2
    return C(dict(id=S('minecraft:block_display'),UUID=IntArray(struct.unpack('>iiii',ident(i).bytes)),
        Tags=L[S]([S(NS),S(NS+'_case'+str(b+1)),S(NS+'_part'+str(g))]),Pos=ship.dbl(anchor),
        Motion=ship.dbl([0.,0.,0.]),Rotation=ship.flt([0.,0.]),OnGround=Byte(0),Fire=nb.Short(-1),Silent=Byte(1),
        Invulnerable=Byte(1),NoGravity=Byte(1),billboard=S('fixed'),width=Float(size),height=Float(height),
        shadow_radius=Float(0),shadow_strength=Float(0),view_range=Float(1.15 if b>=116 else .26 if b<103 else .17),
        block_state=C(dict(Name=S('minecraft:'+palette[m][0]))),transformation=C(dict(translation=ship.flt(p),
            scale=ship.flt(s),left_rotation=ship.flt(q),right_rotation=ship.flt([0.,0.,0.,1.])))))
def vol(z):return f'r.2.{z}.mca'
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
        assert not f.read() and int(doc['DataVersion'])==3465 and pos==(64+k%32,32*z+k//32)
        for e in doc['Entities']:
            ident=serial(e);assert ident not in seen
            seen.add(ident)
            a,b,c=e['Pos']
            assert (int(a)//16,int(c)//16)==pos
            if NS in e.get('Tags',[]):
                assert str(e['id'])=='minecraft:block_display'
                detail[ident]=e
            else:
                assert str(e['id'])in('minecraft:item_frame','minecraft:block_display')
                cells[pos].append(e)
    assert used==set(range(len(buf)//4096))
    return cells,detail
def backup(z):return work/('original-'+vol(z))
def old_map(entries):return {k:[raw(e)for e in a]for k,a in entries.items()}
def proof(buf,g,final):
    exist,added=read(buf,1)
    other,prior=read(backup(1).read_bytes(),1)
    if final:
        others={p:[e for e in a if 'ymy_feather45'not in e.get('Tags',[])]for p,a in exist.items()}
        keep={p:a for p,a in others.items()if a}
        assert sum(map(len,exist.values()))-sum(map(len,keep.values()))==314
        exist=keep
    assert not prior and old_map(exist)==old_map(other)
    assert len(added)==len(g['rows'])==9441
    digest=hashlib.sha256();counts=Counter()
    for i,row in enumerate(g['rows']):
        item=added[ident(i)]
        v=raw(item)
        assert v==raw(make(i,row,g)),i
        digest.update(v)
        x,y,z=item['Pos']
        counts[f'{int(x)//16}.{int(z)//16}']+=1
    return dict(preserved=sum(map(len,exist.values())),total=len(added),chunks=dict(counts),sha=digest.hexdigest())
def run(src=None,prefix=None):
    check()
    g=json.loads(model.read_text('utf8'))
    assert g==assemble()and measure(g)==proofile.read_text('ascii')
    geom=json.loads((work/'fit.json').read_text('utf8'))
    assert geom['parts']==9441 and len(geom['fixtures'])==120 and len(geom['trips'])==103
    v=Volume(*g['bounds'],src,prefix)
    for x,y,z,before,after in cells():assert v.val(x,y,z)==sid(after),(x,y,z,v.block(x,y,z),after)
    for t in g['seats']:
        x,y,z=t['take']
        assert v.block(x,y+1,z)=='dark_oak_button' and v.block(x,y,z)=='air'
    if src:
        with zipfile.ZipFile(src) as a:buf=a.read(prefix+'/entities/'+vol(1))
        from marsh import check_lotus_pass
        buf=check_lotus_pass(buf)
    else:
        out=folder/'entities'/vol(1)
        assert not(folder/'session.lock').exists()and out.is_file()
        data=out.read_bytes()
        prior,was=read(data,1)
        assert not any('ymy_feather45'in e.get('Tags',[])for a in prior.values()for e in a)
        if not backup(1).exists():
            assert prior and not was
            backup(1).write_bytes(data)
        for i,row in enumerate(g['rows']):
            x,y,z=g['anchors'][row[0]]
            prior[(int(x)//16,int(z)//16)].append(make(i,row,g))
        buf=entity_volume(2,1,prior)
        proof(buf,g,False)
        pending=work/'pending.mca'
        pending.write_bytes(buf)
        assert pending.read_bytes()==buf and out.read_bytes()==data
        check();pending.replace(out)
        assert out.read_bytes()==buf
    detail=proof(buf,g,bool(src))
    report=dict(detail=detail,blocks=dict(v.report(),bounds=list(v.bounds)),bounds=g['bounds'],
        material=dict(Counter(palette[q[2]][0]for q in g['rows'])),
        proof=hashlib.sha256(proofile.read_bytes()).hexdigest(),datahash=hashlib.sha256(model.read_bytes()).hexdigest())
    if src:assert report==json.loads((work/'world.json').read_text('utf8'))
    save(work/('zip.json' if src else 'world.json'),report)
    print('PASS Wen','zip' if src else 'world',detail['total'],report['proof'],detail)
if __name__=='__main__':run(*sys.argv[1:])
