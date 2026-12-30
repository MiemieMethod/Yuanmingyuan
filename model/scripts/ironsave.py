"""把两叶与固定门框并入养雀笼所在实体区，保留原有全部题额与图画。"""
from ironwork import *
from ironjoin import networks
from volume import Volume
import zipfile
NS='ymy_aviary37'
labels=[NS+'_n',NS+'_s',NS+'_jamb']
control=NS+'_lock'
def bbytes(e):
    f=io.BytesIO();e.write(f);return f.getvalue()
def make(i,row):
    side,g,m,p,s,q=row
    tags=[NS,labels[side]]
    if side==2 and i and rows[i-1][0]!=2:tags.append(control)
    return C(dict(id=S('minecraft:block_display'),UUID=IntArray(list(struct.unpack('>iiii',serial(i).bytes))),
        Tags=L[S](map(S,tags)),Pos=ship.dbl(anchors[side]),Motion=ship.dbl([0.,0.,0.]),
        Rotation=ship.flt([yaw(side),0]),OnGround=Byte(0),Fire=nb.Short(-1),Silent=Byte(1),
        Invulnerable=Byte(1),NoGravity=Byte(1),billboard=S('fixed'),
        width=Float(0),height=Float(0),shadow_radius=Float(0),shadow_strength=Float(0),view_range=Float(.83),
        block_state=C(dict(Name=S('minecraft:'+palette[m][0]))),
        transformation=C(dict(translation=ship.flt(p),scale=ship.flt(s),left_rotation=ship.flt(q),right_rotation=ship.flt([0,0,0,1])))))
def reference():
    lines=[]
    for i,(side,g,m,p,s,q)in enumerate(rows):
        c=ship.corner(p,s,q)
        lines.append(' '.join([str(serial(i)),'minecraft:'+palette[m][0],*(str(x)for x in [*anchors[side],yaw(side)]),*(f'{v:.8f}'for v in c.flatten())]))
    return '\n'.join(lines)+'\n'
def parse(buf):
    chunks={};used={0,1}
    for k in range(1024):
        off=k*4
        start=int.from_bytes(buf[off:off+3],'big')
        if not start:continue
        count=buf[off+3]
        taken=set(range(start,start+count))
        assert count and not (taken&used)
        used|=taken
        slot=start*4096
        length=int.from_bytes(buf[slot:slot+4],'big')
        assert 5<length and length+4<=4096*count and buf[slot+4]==2
        s=io.BytesIO(zlib.decompress(buf[slot+5:slot+4+length]))
        doc=nb.File.parse(s)
        at=tuple(map(int,doc['Position']))
        assert at==(224+k%32,32+k//32)and int(doc['DataVersion'])==3465 and not s.read()
        chunks[at]=list(doc['Entities'])
    return chunks
def read(buf):
    base={};items={};ids=set()
    for loc,ents in parse(buf).items():
        for e in ents:
            ident=uuid.UUID(bytes=struct.pack('>iiii',*e['UUID']))
            assert ident not in ids;ids.add(ident)
            if str(e['id'])=='minecraft:item_frame':base.setdefault(loc,[]).append(e)
            else:
                assert str(e['id'])=='minecraft:block_display'and loc==chunk and NS in e['Tags']
                items[ident]=e
    return base,items
def verify(buf,*args):
    check()
    v=Volume(3570,65,639,3613,96,658,*args)
    assert not np.any(v.cut(3588,69,645,3591,77,652))
    assert all(v.block(3590,68,z)!='air'and v.block(3590,77,z)!='air'for z in range(645,652))
    backup=(work/'without-gate.mca').read_bytes()
    original,blank=read(backup);assert not blank
    old,items=read(buf)
    assert old.keys()==original.keys() and all([bbytes(e)for e in old[p]]==[bbytes(e)for e in original[p]] for p in old)
    assert len(items)==len(rows) and len([e for e in items.values() if control in e['Tags']])==1
    for i,row in enumerate(rows):assert bbytes(items[serial(i)])==bbytes(make(i,row)),i
    assert reference()==proof.read_text('ascii')
    # 静止初始装配，一个分区装下两扇。核对手工读图和实际数据的相互位置。
    mounted=sum(len(x)for x in old.values())
    comps=[]
    for side in range(2):
        a,g=networks(rows,side,False)
        assert len(a)==1
        comps.append(dict(connected=len(a[0]),links=sum(map(len,g))//2))
    assert len(rows)==934 and all(t['connected']==445 for t in comps)
    merged={}
    for side in [0,1,2]:
        pts=np.vstack([ship.corner(p,s,q)for a,g,m,p,s,q in rows if a==side])
        merged[labels[side]]={}
        for ang in [0,90]:
            cloud=pts@yrot(yaw(side,ang)).T+anchors[side]
            lo,hi=cloud.min(axis=0),cloud.max(axis=0)
            assert np.all(lo>=[3588-1e-6,69-1e-6,645-1e-6]) and np.all(hi<=[3591+1e-6,77+1e-6,652+1e-6]),(lo,hi)
            merged[labels[side]][str(ang)]=[rnd(lo),rnd(hi)]
    report=dict(blockVolume=dict(v.report(),bounds=list(v.bounds)),sector=sector,frames=mounted,parts=len(items),networks=comps,
        materials=dict(Counter(palette[m][0]for a,g,m,p,s,q in rows)),layers=dict(Counter(layers[g]for a,g,m,p,s,q in rows)),bounds=merged,
        regionSha=hashlib.sha256(buf).hexdigest(),proofSha=hashlib.sha256(proof.read_bytes()).hexdigest())
    print('PASS Iron save', 'zip'if args else'world',report['parts'],[e['connected']for e in comps],report['frames'],report['regionSha'],flush=True)
    return report
def install():
    check()
    f=world/sector
    assert f.is_file()and f.resolve().is_relative_to(world.resolve())and not (world/'session.lock').exists()
    raw=f.read_bytes()
    old,items=read(raw)
    backup=work/'without-gate.mca'
    if not backup.exists():
        assert not items and old
        backup.write_bytes(raw)
    assert read(backup.read_bytes())[0]==old
    output={at:list(v)for at,v in old.items()}
    output.setdefault(chunk,[]).extend(make(i,row)for i,row in enumerate(rows))
    buf=entity_volume(7,1,output)
    proof.write_text(reference(),encoding='ascii',newline='\n')
    r=verify(buf)
    pending=work/'gate-test.mca';pending.write_bytes(buf)
    check()
    assert pending.read_bytes()==buf and f.read_bytes()==raw
    pending.replace(f)
    assert f.read_bytes()==buf
    (work/'save.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),'utf8')
rows=design()
if __name__=='__main__':
    assert rows==json.loads(model.read_text('utf8'))['rows']
    if sys.argv[1]=='install':install()
    if sys.argv[1]=='zip':
        with zipfile.ZipFile(sys.argv[2])as z:
            buf=z.read(sys.argv[3]+'/'+sector)
        # v31 起五竹亭、铁花门同区。先从交付区逐件比较，旧件三字段及全部复合标签不变才复核旧区摘要。
        if (CACHE/'tablets/bamboo.json').exists():
            import bamboosave as bp
            bp.check_layer(buf,1,bp.get(bp.model))
            buf=bp.backup(1).read_bytes()
        r=verify(buf,*sys.argv[2:])
        assert r==json.loads((work/'save.json').read_text('utf8'))
        (work/'save-zip.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),'utf8')
