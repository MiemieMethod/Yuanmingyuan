"""夹门和斜门回读，核对各件变换和既有御座、屏、塔与双器。"""
from baroque import *
import sys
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
    entity=C(dict(id=S('minecraft:block_display'),UUID=IntArray(struct.unpack('>iiii',ident(i).bytes)),
        Tags=L[S]([S(NS),S(NS+'_group'+str(b+1)),S(NS+'_part'+str(g))]),Pos=ship.dbl(anchor),
        Motion=ship.dbl([0.,0.,0.]),Rotation=ship.flt([0.,0.]),OnGround=Byte(0),Fire=nb.Short(-1),Silent=Byte(1),
        Invulnerable=Byte(1),NoGravity=Byte(1),billboard=S('fixed'),width=Float(size),height=Float(height),
        shadow_radius=Float(0),shadow_strength=Float(0),view_range=Float(ranges[b]),
        block_state=C(dict(Name=S('minecraft:'+palette[m][0]))),transformation=C(dict(translation=ship.flt(p),
            scale=ship.flt(s),left_rotation=ship.flt(q),right_rotation=ship.flt([0.,0.,0.,1.])))))
    # 这些室外浅色石件的展示锚点位于台基内，按露天漫射光取样。
    # 只指定天光通道，昼夜变化仍由游戏渲染。铜器、绸饰和植物沿用实际采光。
    pale = {'smooth_quartz', 'quartz_block', 'quartz_pillar', 'bone_block',
            'calcite', 'polished_diorite', 'smooth_sandstone', 'cut_sandstone'}
    if b + 1 in (1, 2, 3, 4) and palette[m][0] in pale:
        entity['brightness'] = C({'sky': nb.Int(15), 'block': nb.Int(0)})
    return entity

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
    assert not prior and old_map(exist)==old_map(other)
    assert sum(1 for chunk in other.values() for e in chunk if "ymy_hunt50" in e.get("Tags",[]))==8298
    assert sum(1 for chunk in other.values() for e in chunk if "ymy_spires51" in e.get("Tags",[]))==8242
    assert sum(1 for chunk in other.values() for e in chunk if "ymy_cascade52" in e.get("Tags",[]))==7954
    assert sum(1 for chunk in other.values() for e in chunk if "ymy_screen53" in e.get("Tags",[]))==13353
    assert sum(1 for chunk in other.values()for e in chunk if 'ymy_urn55'in e.get('Tags',[]))==9778
    assert sum(1 for chunk in other.values()for e in chunk if 'ymy_obelisk56'in e.get('Tags',[]))==9422
    assert len(added)==len(g['rows'])==9862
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
    assert geom['parts']==9862 and geom['physical']==576 and geom['samples']==72000 and geom['checks']==[4104,4104,827,827]
    v=Volume(*g['bounds'],src,prefix)
    for x,y,z,before,after in cells():assert v.val(x,y,z)==sid(after),(x,y,z,v.block(x,y,z),after)
    fixed=json.loads((reference/'paving.json').read_text('utf8'))
    assert len(fixed)==96
    for x,y,z,w in fixed:assert v.val(x,y,z)==sid(w)
    for island in geom['ground']:
        for x,y,z,w in island:assert v.block(x,y,z)==w
    for x,y,z in [(int(a[0]),round(a[1]+.1),int(a[2]))for a in anchors]:
        assert all(v.block(x,y+h,z)=='air' for h in range(3))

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
    print('PASS Baroque','zip' if src else 'world',detail['total'],report['proof'],detail)
if __name__=='__main__':run(*sys.argv[1:])
