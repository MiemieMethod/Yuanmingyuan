"""Reconcile emitted function bodies with room, surface, companion and saved colors."""
from teacase import *
from walkroute import read,AUDIT
import laoshaonian,nbtlib as nb,io,re
from blockstates import NAME
from anvil import read_chunk,decode_chunk
g=geom();m=code()
assert g==json.loads((work/'scene.json').read_text('utf8')) or hashrows(g)==hashrows(json.loads((work/'scene.json').read_text('utf8')))
rows={}
for size,sets in [('set',range(9)),('small',(0,3,6))]:
    a=[]
    for k,material,p,s,q in pieces:
        if k not in sets:continue
        R=rot(q)
        corners=np.array([p+R@(np.array(s)*[(i>>j)&1 for j in range(3)])for i in range(8)])
        a.append(' '.join([str(k),'minecraft:'+samples[material][0]]+[f'{v:.8f}'for v in corners.flat]))
    (work/(size+'.txt')).write_text('\n'.join(a)+'\n',encoding='ascii')
    rows[size]=a
# Read back from local game and, later, the zip without executing any commands.
archive=len(sys.argv)>1
if archive:
    z=zipfile.ZipFile(ROOT/'output'/sys.argv[1]/'圆明三园·Java 1.20.1.zip')
    raw=lambda p:z.read(sys.argv[2]+'/'+p)
    funcs={p.split('/data/ymytea/functions/')[1][:-11]for p in z.namelist()if '/data/ymytea/functions/'in p}
else:
    raw=lambda p:(out/p).read_bytes()
    funcs={p.stem for p in (out/'datapacks/three_gardens/data/ymytea/functions').glob('*.mcfunction')}
assert funcs==set(m)
def get(ns,k):return raw(f'datapacks/three_gardens/data/{ns}/functions/{k}.mcfunction').decode('utf8').splitlines()
for k,lines in m.items():assert get('ymytea',k)==lines
for name,txt in attach().items():assert get('ymy',name).count(txt)==1
for name,lines in list(m.items())+[(key,[row])for key,row in attach().items()]:
    for line in lines:
        for ns,k in re.findall(r'/function ([a-z]+):([a-z0-9_/]+)',line):assert get(ns,k),(name,k)
if not archive:
    cache={}
    def block(x,y,z):
        key=(x//16,z//16)
        if key not in cache:cache[key]=decode_chunk(read_chunk(out,*key))
        return NAME[cache[key][z%16,y+64,x%16]]
    for x,y,z,label in [(4204,73,744,'spruce_planks'),(4204,74,745,'bamboo_mosaic'),(4204,75,745,'flower_pot')]:
        assert block(x,y,z)==label,(x,y,z,block(x,y,z),label)
    for x in range(4203,4206):
        for zz in (743,744):
            assert block(x,73,zz)=='spruce_planks'
            for y in (74,75):assert block(x,y,zz) in ('air','cave_air')
    actual=read(AUDIT/'register.json')
    for i,f in [(1235,'art'),(1236,'visit')]:
        p=actual[i-1]['place'][:3]
        assert list(map(float,m[f][0].split()[2:5]))==[p[0]+.5,p[1],p[2]+.5]
active=[]
for a in ('set','small','clear','set','set','clear'):
    for line in m[a]:
        if ' run kill 'in line:
            active.clear()
            assert line.endswith('type=minecraft:block_display,tag='+TAG+',x=4204.5,y=74,z=744.23,distance=..0.035]')
        if ' run summon ' in line:
            assert 'distance=..5]'in line and 'if block 4204 75 745 minecraft:flower_pot'in line
            active.append(line)
    assert len(active)==len(set(active))==len(rows.get(a,[]))
# Rebuild the six-tile image exactly, including orientation.
label=read(CACHE/'tablets/tablets.json')['amaranth']
cells=[]
import gzip
for i in range(label['first'],label['first']+6):
    maptag=nb.File.parse(io.BytesIO(gzip.decompress(raw('data/map_'+str(i)+'.dat'))))['data']
    assert int(maptag['locked'])==1
    cells.append(np.asarray(maptag['colors']).view('u1').reshape(128,128))
pic=np.block([cells[:3],cells[3:]])
assert np.array_equal(laoshaonian.get_image()[1],pic)
assert label['sha']==hashlib.sha256(pic.tobytes()).hexdigest()
print('PASS Tea controls','zip'if archive else'world',len(m),'functions',len(attach()),'links',len(rows['set']),len(rows['small']),'flower',label['sha'])
if archive:z.close()
