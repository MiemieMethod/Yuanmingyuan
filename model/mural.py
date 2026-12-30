"""Reconstructed west wall. Installed only in a new, offline Java 1.20.1 build.
The 18 carpenter's leaves are not evidence for the number or shape of painted panels.
The picture is a projection from this build. The palette is the Java map palette.
"""
from pathlib import Path
import io,sys,os,math,json,hashlib,zlib,uuid,struct,gzip
import numpy as np
from PIL import Image
import nbtlib as nb
from nbtlib import Byte,ByteArray,Int as I,IntArray,Double,Float,Compound as C,List as L,String as S
from anvil import VERSION,WORLD,decode_chunk,read_chunk
from blockstates import sid,STAND,PASS
from mapitems import palette,encode
from compose import check
from tour import text,visible,file
ROOT=Path(__file__).resolve().parent
COLS,ROWS,TILE=18,6,128
FRAME=1266
REF='fc8f81e8-20a8-40a4-851e-3b945fe5165b'
BASE=138
STOPS=[
    ('daguan','全幅',(1279,71,2419),(1266,75,2420),'左边两湖之间是九洲清晏，右边的大水面是福海。'),
    ('daguan/jiuzhou','看九洲',(1270,71,2424),(1266,74.8,2423.6),'自下而上可辨宫门、正殿、前湖与九洲。画内北在上。'),
    ('daguan/fuhai','看福海',(1271,71,2414),(1266,75.2,2415.8),'水中见蓬岛和御舟，北岸见方壶胜境。')]
def ident(row,col):
    value=uuid.uuid5(uuid.UUID(REF),'daguan.1/%02d/%02d'%(row,col))
    return IntArray(list(struct.unpack('>iiii',value.bytes)))
def position(i,j):
    return FRAME,77-i,2428-j
def frame(i,j):
    x,y,z=position(i,j)
    m=BASE+i*COLS+j
    return C(dict(id=S('minecraft:item_frame'),UUID=ident(i,j),Tags=L[S]([S('ymy_daguan')]),
      Pos=L[Double]([Double(x+.03125),Double(y+.5),Double(z+.5)]),
      Motion=L[Double]([Double(0)]*3),Rotation=L[Float]([Float(270),Float(0)]),
      TileX=I(x),TileY=I(y),TileZ=I(z),Facing=Byte(5),ItemRotation=Byte(0),ItemDropChance=Float(0),
      Invisible=Byte(1),Fixed=Byte(1),Invulnerable=Byte(1),Silent=Byte(1),
      Item=C(dict(id=S('minecraft:filled_map'),Count=Byte(1),tag=C(dict(map=I(m)))))))
def entry(i,j,ids):
    r=ids[i*TILE:(i+1)*TILE,j*TILE:(j+1)*TILE]
    return encode(dict(dimension=S('minecraft:overworld'),xCenter=I(FRAME),zCenter=I(2420),scale=Byte(0),
        trackingPosition=Byte(0),unlimitedTracking=Byte(0),locked=Byte(1),
        colors=ByteArray(r.flatten().view('i1')),banners=L[C](),frames=L[C]()))
def data(e):
    b=io.BytesIO()
    e.write(b)
    return b.getvalue()
def entity_bytes():
    chunks={}
    for i in range(ROWS):
        for j in range(COLS):
            x,y,z=position(i,j)
            chunks.setdefault((x//16,z//16),[]).append(frame(i,j))
    result=bytearray(8192)
    for (x,z),l in sorted(chunks.items()):
        assert x//32==2 and z//32==4 and len(result)%4096==0
        raw=data(nb.File({'DataVersion':I(VERSION),'Position':IntArray([x,z]),'Entities':L[C](l)}))
        a=b'\x02'+zlib.compress(raw,8)
        body=struct.pack('>I',len(a))+a
        body+=bytes(-len(body)%4096)
        k=(x%32+32*(z%32))*4
        struct.pack_into('>I',result,k,((len(result)//4096)<<8)|(len(body)//4096))
        struct.pack_into('>I',result,k+4096,1798156800)
        result.extend(body)
    return bytes(result)
def read_entities(raw):
    seen=set()
    for k in range(1024):
        loc=int.from_bytes(raw[4*k:4*k+4],'big')
        if not loc:continue
        offset=loc>>8;sectors=loc&255
        assert sectors>0 and 2<=offset and offset+sectors<=len(raw)//4096
        for sect in range(offset,offset+sectors):
            assert sect not in seen
            seen.add(sect)
        a=offset*4096
        size=int.from_bytes(raw[a:a+4],'big')
        assert 1<size<=sectors*4096-4 and raw[a+4]==2
        d=io.BytesIO(zlib.decompress(raw[a+5:a+4+size]))
        chunk=nb.File.parse(d)
        assert d.tell()==len(d.getvalue()) and int(chunk['DataVersion'])==VERSION
        coords=(64+k%32,128+k//32)
        assert tuple(map(int,chunk['Position']))==coords
        yield coords,chunk['Entities']
    assert seen==set(range(2,len(raw)//4096))
def support(world):
    cache={}
    def block(x,y,z):
        key=x//16,z//16
        if key not in cache:cache[key]=decode_chunk(read_chunk(world,*key))
        return cache[key][z%16,y+64,x%16]
    for i in range(ROWS):
        for j in range(COLS):
            x,y,z=position(i,j)
            assert block(x,y,z)==sid('air')and block(x-1,y,z)!=sid('air')and block(x-2,y,z)!=sid('air'),(x,y,z)
    for key,name,(x,y,z),aim,caption in STOPS:
        assert STAND[block(x,y-1,z)] and all(PASS[block(x,y+k,z)] for k in (0,1,2)),(key,x,y,z)
    return len(cache)
def functions(world):
    from ingame import pick,heading,verify_links
    folder=world/'datapacks/three_gardens/data/ymy/functions'
    menu=folder/'menu.mcfunction'
    body=menu.read_text('utf8').splitlines()
    if 'ymy:daguan"' not in '\n'.join(body):
        assert 'ymy:zodiac' in body[-1]
        items=json.loads(body[-1].split('tellraw @s ')[1])
        items.append(pick('西壁大观图','daguan','gold'))
        body[-1]='tellraw @s '+json.dumps(items,ensure_ascii=False,separators=(',',':'))
        file(menu,body)
    assert menu.read_text('utf8').count('/function ymy:daguan"')==1
    for key,name,(x,y,z),(tx,ty,tz),caption in STOPS:
        dx,dy,dz=tx-x-.5,ty-y-1.62,tz-z-.5
        yaw,pitch=math.degrees(math.atan2(-dx,dz)),-math.degrees(math.atan2(dy,math.hypot(dx,dz)))
        file(folder/(key+'.mcfunction'),[f'tp @s {x+.5} {y} {z+.5} {yaw:.2f} {pitch:.2f}',
          heading('正大光明殿西壁  ·  '+name),
          visible([text(caption,'white')]),
          visible([text('据样003-13转述定框。画心以本园新绘，原画面貌待考。','gray')]),
          visible([pick(q[1],q[0],'gold')for q in STOPS]+[pick('图证','daguan/source','green'),pick('总目','menu','white')])])
    file(folder/'daguan/source.mcfunction',[heading('图框与画心'),
        visible([text('卷569文件页29所引，移挂西壁，高一丈四尺，十八樘，红木边、柏木心。','white')]),
        visible([text('画心是晚期园景推演。可到画中三处对看。','gray')]),
        visible([pick('九洲清晏','s011'),pick('蓬岛瑶台','s057'),pick('方壶胜境','s045')]),
        visible([pick('回全幅','daguan','gold'),pick('回殿前','s003'),pick('总目','menu')])])
    verify_links(folder)
def validate(world,out,ids):
    check()
    datafolder=world/'data'
    source=world/'entities/r.2.4.mca'
    seen=set();uuids=set();all_images=set()
    pixels=np.zeros_like(ids)
    counter=int(nb.load(datafolder/'idcounts.dat')['data']['map'])
    assert counter==BASE+ROWS*COLS-1
    assert set(datafolder.glob('map_*.dat'))=={datafolder/f'map_{i}.dat'for i in range(counter+1)}
    tally=[]
    records=[]
    for (cx,cz),entities in read_entities(source.read_bytes()):
        check();tally.append([cx,cz,len(entities)])
        for ent in entities:
            assert ent['id']=='minecraft:item_frame'and ent['Item']['id']=='minecraft:filled_map'
            xyz=tuple(int(ent['Tile'+k])for k in 'XYZ')
            x,y,z=xyz
            assert x==FRAME and (x//16,z//16)==(cx,cz)and xyz not in seen
            i,j=77-y,2428-z
            assert 0<=i<ROWS and 0<=j<COLS and ent==frame(i,j)
            uid=tuple(ent['UUID'])
            assert uid not in uuids;uuids.add(uid);seen.add(xyz)
            num=int(ent['Item']['tag']['map'])
            assert num==BASE+i*COLS+j and num not in all_images
            all_images.add(num)
            tag=nb.load(datafolder/f'map_{num}.dat')
            assert tag==entry(i,j,ids)
            m=np.asarray(tag['data']['colors']).view('u1').reshape(128,128)
            pixels[i*128:i*128+128,j*128:j*128+128]=m
            records.append(dict(sheet=num,row=i+1,column=j+1,anchor=xyz))
    assert np.array_equal(pixels,ids)and len(seen)==108
    rgb=palette()[pixels]
    Image.fromarray(rgb).save(out/'西壁大观图.png',compress_level=8)
    assert np.array_equal(rgb,np.asarray(Image.open(out/'西壁大观图.png')))
    np.save(out/'wall.npy',rgb)
    report=dict(edition='Java 1.20.1',source='本版三园方块模型正投影。尺寸及位置参照卷569文件页29，画心为园景推演。',basis='样003-13转述',orientation='面西观画，画内北上，左列在南。',frames=len(seen),size=[2304,768],paletteCount=len(np.unique(ids)),first=BASE,last=counter,chunks=tally,uuidCount=len(uuids),rawColorsSha256=hashlib.sha256(ids.tobytes()).hexdigest(),sheets=sorted(records,key=lambda d:d['sheet']))
    (out/'大观图图号.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print({k:v for k,v in report.items()if k!='sheets'},flush=True)
def main(n,style=2):
    check()
    assert os.environ['YMY_BUILD']=='stage'+n and n.isdigit()
    out=ROOT/'tmp'/('map'+n)
    world=ROOT/'tmp'/('edition'+n)/WORLD
    folder=world/'data'
    assert len(json.loads((out/'maps.json').read_text('utf8')))==BASE
    assert (world/'level.dat').exists()and not(world/'session.lock').exists()
    print('Physical supports, frame air and camera feet verified in',support(world),'terrain chunks')
    ids=np.load(out/f'ink{style}.npy',allow_pickle=False)
    assert ids.shape==(ROWS*TILE,COLS*TILE)and ids.dtype==np.uint8 and ids.min()>=4 and ids.max()<248
    # Refuse to touch unrelated data, even if pointed at another generated staging directory.
    src=world/'entities/r.2.4.mca'
    raw=entity_bytes()
    if src.exists():assert src.read_bytes()==raw
    elif src.parent.exists():assert not list(src.parent.iterdir())
    c=folder/'idcounts.dat'
    assert int(nb.load(c)['data']['map']) in (BASE-1,BASE+COLS*ROWS-1)
    for i in range(ROWS):
        check()
        for j in range(COLS):
            num=BASE+i*COLS+j
            dest=folder/f'map_{num}.dat'
            tag=entry(i,j,ids)
            if dest.exists():assert nb.load(dest)==tag,dest
            else:tag.save(dest)
    check()
    src.parent.mkdir(exist_ok=True)
    if not src.exists():src.write_bytes(raw)
    encode(dict(map=I(BASE+COLS*ROWS-1))).save(c)
    validate(world,out,ids)
    functions(world)
if __name__=='__main__':main(sys.argv[1])
