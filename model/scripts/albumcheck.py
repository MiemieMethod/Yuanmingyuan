"""Independent readback of the guide-item maps from the actual delivery ZIP or world."""
from pathlib import Path
import zipfile,io,sys,gzip,json,hashlib
import nbtlib,numpy as np
base=Path(__file__).resolve().parents[1]
n=sys.argv[1]
docs=base/'tmp'/('stage'+n)/'tablets'
data=json.loads((docs/'albums.json').read_text('utf8'))
assert data['amount']==80
src=np.load(base/'tmp'/'albums22'/'maps.npy',allow_pickle=False)
if len(sys.argv)>2:
    loc=base/'output'/sys.argv[2]/'圆明三园·Java 1.20.1.zip'
    z=zipfile.ZipFile(loc)
    prefix=sys.argv[3]+'/'
    rd=lambda f:z.read(prefix+f)
    listing=[f.removeprefix(prefix)for f in z.namelist()if f.startswith(prefix)]
else:
    world=base/'tmp'/('edition'+n)/'圆明三园·复原游览'
    rd=lambda f:(world/f).read_bytes()
    listing=[f.relative_to(world).as_posix()for f in (world/'data').iterdir()]
def dat(f):
    return nbtlib.File.parse(io.BytesIO(gzip.decompress(rd(f))))['data']
def cmd(s):
    return rd('datapacks/three_gardens/data/ymy/functions/'+s+'.mcfunction').decode('utf8')
last=int(dat('data/idcounts.dat')['map'])
copper=json.loads((docs/'copper.json').read_text('utf8')) if (docs/'copper.json').exists() else None
extraRoute=base/'tmp'/('audit'+n)/'moons/water.json'
if int(n)>=38 and (len(sys.argv)>2 or extraRoute.exists()):
    ext=json.loads(extraRoute.read_text('utf8'))
    assert ext['first']==copper['last']+1 and ext['last']==copper['last']+3
    if int(n)>=39 and (len(sys.argv)>2 or (extraRoute.parent.parent/'maze/world.json').exists()):
        maze=json.loads((extraRoute.parent.parent/'maze/world.json').read_text('utf8'))
        assert maze['first']==ext['last']+1 and maze['last']==ext['last']+15
        wen=extraRoute.parent.parent/'wen/maps.json'
        if int(n)>=46 and (len(sys.argv)>2 or wen.exists()):
            book=json.loads(wen.read_text('utf8'))
            assert book['first']==maze['last']+1 and last==book['last']==maze['last']+5
            assert [it['id']for it in book['items']]==list(range(book['first'],last+1))
            for it in book['items']:
                sheet=dat('data/map_'+str(it['id'])+'.dat')
                assert sheet['locked']==1 and sheet['trackingPosition']==0
                assert hashlib.sha256(np.asarray(sheet['colors']).tobytes()).hexdigest()==it['digest']
        else:assert last==maze['last']
        q=b''.join(np.asarray(dat('data/map_'+str(i)+'.dat')['colors']).tobytes()for i in range(maze['first'],maze['last']+1))
        assert hashlib.sha256(q).hexdigest()==maze['mapSha']
    else:assert last==ext['last']
    for r in ext['tracks']:
        assert hashlib.sha256(np.asarray(dat('data/map_'+str(r['id'])+'.dat')['colors']).tobytes()).hexdigest()==r['digest']
else:assert last==(copper['last'] if copper else data['last'])
assert sorted(f for f in listing if f.startswith('data/map_'))==sorted(f'data/map_{i}.dat'for i in range(last+1))
sha=lambda b:hashlib.sha256(b).hexdigest()
allbytes=bytearray()
assert len(set(t['sha']for t in data['items']))==80
for i,it in enumerate(data['items']):
    if (base/'PAUSE').exists():raise InterruptedError()
    num=data['start']+i
    assert num==it['map']
    tag=dat(f'data/map_{num}.dat')
    assert tag['locked']==1 and tag['trackingPosition']==0 and tag['scale']==0
    assert str(tag['dimension'])=='minecraft:overworld'and not tag['banners'] and not tag['frames']
    raw=tag['colors'].tobytes()
    assert len(raw)==16384 and sha(raw)==it['sha'] and raw==src[i].tobytes()
    allbytes.extend(raw)
    entry=it['entry']
    assert '/function ymy:'+entry in cmd(f"s{it['station']:03}")
    assert '/function ymy:'+it['item'] in cmd(entry)
    line=cmd(it['item']).splitlines()[0]
    assert line.startswith('give @s minecraft:filled_map{') and line.endswith('} 1')
    item=nbtlib.parse_nbt(line[line.index('{'):-2])
    assert int(item['map'])==num
    title=json.loads(str(item['display']['Name']))['text']
    assert it['name'] in title and it['title'] in title
    assert str(it['leaf']) in str(item['display']['Lore'][0])
    if it['view']==28:assert it['station']==128
assert data['sha']==sha(allbytes)
print('PASS AlbumMap', 'zip' if len(sys.argv)>2 else 'world','items=80','views=40','start='+str(data['start']),'last='+str(last),'bytes='+str(len(allbytes)),sha(allbytes))

if copper:
    import re
    from PIL import Image
    from mapitems import palette
    files=base/'tmp'/'copper30'
    cards=np.load(files/'atlas.npy',allow_pickle=False)
    idx=json.loads((files/'plates.json').read_text('utf8'))
    ins=json.loads((docs/'installed.json').read_text('utf8'))['copper']
    assert len(copper['plates'])==20 and cards.shape==(20,45,128,128)
    assert sha(cards.tobytes())==copper['sha']==ins['bookSha']==idx['sha']
    assert copper['extra']==855 and copper['amount']==900 and copper['other']==data['last']+1
    assert copper['first']==ins['first'] and ins['last']==ins['first']+44
    assert copper['last']==copper['other']+854
    for s in ['s071','menu','copper','album','geo/g0744']:
        assert '/function ymy:scroll"' in cmd(s)
    actual=[];tones=palette()
    for k,s in enumerate(copper['plates'],1):
        if (base/'PAUSE').exists():raise InterruptedError()
        at=ins['first'] if k==1 else data['last']+1+(k-2)*45
        label=f'{k:02}'
        assert s['first']==at and s['last']==at+44 and s['no']==k
        assert s['source']==200 and s['page']==k+3 and s['file']==label+'.png'
        assert s['title']==idx['plates'][k-1]['title'] and s['title'] in cmd('scroll')
        assert s['entry']=='copper/n'+label and s['action']=='scroll/n'+label and s['arrival']=='scroll/p'+label
        for entry in ('scroll',s['entry']):
            assert '/function ymy:'+s['arrival'] in cmd(entry)
        arrive=cmd(s['arrival'])
        assert arrive.splitlines()[0]=='tp @s 4189.5 74 741.5 90 -7' and '/function ymy:'+s['action'] in arrive
        steps=cmd(s['action'])
        for go in (f'scroll/n{(k-2)%20+1:02}',f'scroll/n{k%20+1:02}',f"s{s['station']:03}",s['entry'],s['arrival']):
            assert '/function ymy:'+go in steps
        lines=steps.splitlines()
        assert len(lines)==48
        raw=[]
        for i in range(45):
            num=at+i
            tag=dat(f'data/map_{num}.dat')
            assert tag['locked']==1 and tag['trackingPosition']==0 and tag['scale']==0
            assert str(tag['dimension'])=='minecraft:overworld'and not tag['banners'] and not tag['frames']
            b=tag['colors'].tobytes()
            assert len(b)==16384 and b==cards[k-1,i].tobytes()
            raw.append(b)
            assert lines[i].startswith('execute if entity @s[x=4186.5,y=74,z=741.5,distance=..9] run item replace entity @e[type=minecraft:item_frame,')
            assert f'tag=ymy_zl{i:02},x=4182,y=77,z=741,distance=..6,limit=1]' in lines[i]
            assert lines[i].endswith(' container.0 with minecraft:filled_map{map:'+str(num)+'} 1')
        buf=b''.join(raw);actual.append(buf)
        assert sha(buf)==s['mapsSha']
        bits=np.frombuffer(buf,dtype='u1').reshape(5,9,128,128).transpose(0,2,1,3).reshape(640,1152)
        assert sha(bits.tobytes())==s['pixelSha'] and np.array_equal(tones[bits],np.asarray(Image.open(files/s['file'])))
    assert sha(b''.join(actual))==copper['sha']
    print('PASS CopperMap', 'zip' if len(sys.argv)>2 else 'world','pages=20 slots=45 maps=900 bytes='+str(sum(map(len,actual))),copper['sha'])
