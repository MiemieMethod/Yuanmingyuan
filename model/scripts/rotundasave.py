"""八面亭花板、栏杆、券饰与宝顶实体读写。"""
from rotunda import *
from rotundabase import changes
from boards import display,board_tag,read as get
from mapitems import palette,encode
import sys,struct,gzip,hashlib
from volume import Volume
from boards import entity_volume
import zipfile,io,zlib,nbtlib as nb
from nbtlib import String as S,IntArray,Float,Byte,Compound as C,List as L
from collections import defaultdict
NS='ymy_maze39'
def raw(e):
    f=io.BytesIO();e.write(f);return f.getvalue()
def serial(e):return uuid.UUID(bytes=struct.pack('>iiii',*e['UUID']))
def make(i,row):
    g,m,p,s,q=row
    return C(dict(id=S('minecraft:block_display'),UUID=IntArray(struct.unpack('>iiii',uid(i).bytes)),
        Tags=L[S]([S(NS),S(NS+'_part'+str(g))]),Pos=ship.dbl(origin),
        Motion=ship.dbl([0.,0.,0.]),Rotation=ship.flt([0.,0.]),OnGround=Byte(0),Fire=nb.Short(-1),Silent=Byte(1),
        Invulnerable=Byte(1),NoGravity=Byte(1),billboard=S('fixed'),width=Float(0),height=Float(0),
        shadow_radius=Float(0),shadow_strength=Float(0),view_range=Float(2.24),
        block_state=C(dict(Name=S('minecraft:'+blocks[m][0]))),transformation=C(dict(translation=ship.flt(p),
            scale=ship.flt(s),left_rotation=ship.flt(q),right_rotation=ship.flt([0.,0.,0.,1.])))))
def read(buf):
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
        assert not f.read() and int(doc['DataVersion'])==3465 and pos==(192+k%32,k//32)
        for e in doc['Entities']:
            ident=serial(e);assert ident not in seen
            seen.add(ident)
            a,b,c=e['Pos']
            assert (int(a)//16,int(c)//16)==pos
            if NS in e.get('Tags',[]):
                assert str(e['id'])in ('minecraft:block_display','minecraft:item_frame')
                detail[ident]=e
            else:
                assert str(e['id']) in ('minecraft:item_frame','minecraft:block_display')
                cells[pos].append(e)
    assert used==set(range(len(buf)//4096))
    return cells,detail
def same(m):return {k:[raw(x)for x in row]for k,row in m.items() if row}
def digest(b):return hashlib.sha256(b).hexdigest()
def run(source=None,tag=None):
    check()
    assert (source or not (folder/'session.lock').exists())
    g=template()
    assert g==get(model) and lattice.read_text('ascii')==landmarks(g)
    v=Volume(3440,65,362,3561,99,550,source,tag)
    for x,y,z,_,name in changes():
        assert v.block(x,y,z)==name
    meta=get(work/'carton.json')
    first=meta['first'];end=meta['last']
    assert end-first==14 and first==get(work.parent/'moons/water.json')['last']+1
    if source:
        f=zipfile.ZipFile(source)
        take=lambda s:f.read(tag+'/'+s)
    else:
        take=lambda s:(folder/s).read_bytes()
    def dat(s):return nb.File.parse(io.BytesIO(gzip.decompress(take(s))))['data']
    idx='data/idcounts.dat'
    prev=int(dat(idx)['map'])
    final=end
    extra=work.parent/'wen/maps.json'
    if extra.is_file() and (source or prev==end+5):
        info=get(extra)
        assert info['first']==end+1 and info['last']==end+5
        final=info['last']
    assert prev in (first-1,final) and (not source or prev==final)
    bits=np.load(tab/'flower.npy',allow_pickle=False)
    assert (len(bits)==15 and digest(bits.tobytes())==meta['plate']['digest']and np.array_equal(palette()[bits],np.load(tab/'flower-rgb.npy',allow_pickle=False)))
    tiles=[]
    for i,art in enumerate(bits):
        m=first+i;j=i%5;y=72-i//5
        d=dict(p=[3500,y,486],tiles=5,first=m-j,side='south')
        key=f'data/map_{m}.dat'
        if not source and not (folder/key).is_file():
            board_tag(d,j,art).save(folder/key)
        v1=dat(key)
        assert v1==board_tag(d,j,art)['data']
        e=display(d,j);e['Tags'].append(S(NS))
        assert v.block(3498+j,y,486)=='air'and v.block(3498+j,y,485)in ('smooth_quartz','cut_sandstone','chiseled_quartz_block','chiseled_sandstone')
        tiles.append(e)
    if not source and prev<end:
        encode(dict(map=nb.Int(end))).save(folder/idx)
    assert int(dat(idx)['map'])==final
    entries=tiles+[make(i,row)for i,row in enumerate(g['geometry'])]
    expected={serial(v):raw(v)for v in entries}
    region='entities/r.6.0.mca';original=work/'previous-entities-6-0.mca'
    current=take(region)
    prior,extra=read(current)
    if not source:
        if not original.exists():
            assert not extra
            original.write_bytes(current)
        assert not extra or set(extra)==set(expected)
        new=defaultdict(list)
        for p,S0 in prior.items():
            new[p].extend(S0)
        new[(218,30)].extend(entries)
        after=entity_volume(6,0,new)
    else:
        after=current
    base,empty=read(original.read_bytes())
    old,afterTags=read(after)
    assert not empty and same(old)==same(base)==same(prior)
    assert {k:raw(v) for k,v in afterTags.items()}==expected
    if not source:
        check()
        tmp=work/'new-6-0.mca'
        tmp.write_bytes(after)
        assert tmp.read_bytes()==after and current==take(region)
        tmp.replace(folder/region)
        assert take(region)==after
    else:f.close()
    report=dict(volume=dict(v.report(),bounds=list(v.bounds)),displays=len(g['geometry']),tiles=len(tiles),first=first,last=end,
        mapSha=digest(bits.tobytes()),cornerSha=digest(lattice.read_bytes()),volumeSha=digest(after),inherited=sum(map(len,base.values())),
        materials=dict(Counter(blocks[t[1]][0]for t in g['geometry'])))
    if source:assert report==get(work/'world.json')
    (work/('zip.json'if source else 'world.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print('PASS Rotunda','zip' if source else'world',report)
if __name__=='__main__':run(*sys.argv[1:])
