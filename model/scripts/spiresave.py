"""两翼十二层显示分组。与同一区域既有画框、水法等逐项比对。"""
from spires import *
import struct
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
    size,height=scene["dimensions"][b]
    return C(dict(id=S('minecraft:block_display'),UUID=IntArray(struct.unpack('>iiii',ident(i).bytes)),
        Tags=L[S]([S(NS),S(NS+'_group'+str(b+1)),S(NS+'_part'+str(g))]),Pos=ship.dbl(anchor),
        Motion=ship.dbl([0.,0.,0.]),Rotation=ship.flt([0.,0.]),OnGround=Byte(0),Fire=nb.Short(-1),Silent=Byte(1),
        Invulnerable=Byte(1),NoGravity=Byte(1),billboard=S('fixed'),width=Float(size),height=Float(height),
        shadow_radius=Float(0),shadow_strength=Float(0),view_range=Float(ranges[b]),
        block_state=C(dict(Name=S('minecraft:'+palette[m][0]))),transformation=C(dict(translation=ship.flt(p),
            scale=ship.flt(s),left_rotation=ship.flt(q),right_rotation=ship.flt([0.,0.,0.,1.])))))
def vol(z):return f'r.8.{z}.mca'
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
        assert not f.read() and int(doc['DataVersion'])==3465 and pos==(256+k%32,32*z+k//32)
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
    if final and int(CACHE.name[5:])>=57:
        from baroque import prior_without_baroque
        exist=prior_without_baroque(exist,serial)
    if final and int(CACHE.name[5:])>=56:
        from obelisk import prior_without_obelisk
        exist=prior_without_obelisk(exist,serial)
    if final and int(CACHE.name[5:])>=55:
        from urn import prior_without_urn
        exist=prior_without_urn(exist,serial)
    if final and int(CACHE.name[5:])>=53:
        from screen import ns as seatname,ident as seatid
        seated={serial(e) for items in exist.values()for e in items if seatname in e.get('Tags',[])}
        assert seated=={seatid(i)for i in range(13353)}
        exist={p:[e for e in arr if seatname not in e.get('Tags',[])]for p,arr in exist.items()}
        exist={p:arr for p,arr in exist.items() if arr}
    if final and int(CACHE.name[5:])>=52:
        from cascade import ns as arch,ident as cid
        carved={serial(e) for items in exist.values()for e in items if arch in e.get('Tags',[])}
        assert carved=={cid(i)for i in range(7954)}
        exist={p:[e for e in arr if arch not in e.get('Tags',[])]for p,arr in exist.items()}
        exist={p:arr for p,arr in exist.items() if arr}
    assert not prior and old_map(exist)==old_map(other)
    assert sum(1 for chunk in other.values() for e in chunk if "ymy_hunt50" in e.get("Tags",[]))==8298
    assert len(added)==len(g['rows'])==8242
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
    assert geom['parts']==8242 and geom['physical']==516 and geom['wet']==[744,744] and len(geom['towers'])==2
    v=Volume(*g['bounds'],src,prefix)
    for x,y,z,before,after in cells():assert v.val(x,y,z)==sid(after),(x,y,z,v.block(x,y,z),after)
    for x,y,z in geom['fall']:assert v.block(x,y,z)=='water'
    for ox in ORIGINS:
        for n,i,x,z in nozzles():
            assert v.block(ox+x,68,OZ+z)==('waxed_exposed_copper'if n==8 else 'chiseled_quartz_block')
        assert all(v.block(ox+x,68,OZ+z)=='cut_sandstone'for z in range(-3,4) for x in range(-3,4))
        assert sum(v.block(ox+x,68,OZ+z)=='water'for z in range(-15,16) for x in range(-15,16))==744
        assert v.block(ox,76,OZ)=='barrier'
    if src:
        with zipfile.ZipFile(src) as a:buf=a.read(prefix+'/entities/'+vol(1))
    else:
        out=folder/'entities'/vol(1)
        assert not(folder/'session.lock').exists()and out.is_file()
        data=out.read_bytes()
        prior,was=read(data,1)
        if not backup(1).exists():
            assert prior and not was
            backup(1).write_bytes(data)
        for i,row in enumerate(g['rows']):
            x,y,z=g['anchors'][row[0]]
            prior[(int(x)//16,int(z)//16)].append(make(i,row,g))
        buf=entity_volume(8,1,prior)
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
    print('PASS Spires','zip' if src else 'world',detail['total'],report['proof'],detail)
if __name__=='__main__':run(*sys.argv[1:])
