"""分辨船坞舱内的 cave_air、下水船身和石岸脚。"""
from pathlib import Path
from walkroute import AUDIT,CACHE,WORLD,read,guard
import json,hashlib,zipfile,zlib,io,sys,collections,nbtlib
import numpy as np
from anvil import read_chunk,decode_chunk
from blockstates import NAME,PROP
from itertools import product
from functools import lru_cache
from compose import region_box,LOW
def layer():
    # 不以地表列的最低木板判断漏水。河床面到统一水面的每格另作一次分类。
    levels=np.load(CACHE/'regrade.npz')
    terrain=levels['after']
    wet=levels['wet']
    rows=[]
    air=np.array([x in {'air','void_air','cave_air'}for x in NAME],bool)
    water=np.array([x=='water'for x in NAME],bool)
    count=collections.Counter()
    for z in range(0,wet.shape[0],512):
        for x in range(0,wet.shape[1],512):
            guard()
            full=region_box(x,z,x+512,z+512,CACHE/'lettergrid')[:,55-LOW:66-LOW,:]
            sub=full[:,1:,:]
            active=(np.arange(56,66)[None,:,None]>terrain[z:z+512,x:x+512][:,None,:])&wet[z:z+512,x:x+512][:,None,:]
            mask=active&~water[sub]&(air[sub]|water[full[:,:-1,:]])
            for dz,h,dx in np.transpose(np.where(mask)):
                key=NAME[sub[dz,h,dx]]
                count[key]+=1
                rows.append([int(x+dx),int(h+56),int(z+dz),key])
    assert not count['air']and not count['void_air']
    print('PASS model',len(rows),dict(count),flush=True)
    dest=AUDIT/'船底与桨叶原位.json'
    dest.write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def run(mode):
    zf=zipfile.ZipFile(sys.argv[1])if mode=='zip'else None
    @lru_cache(6)
    def region(rx,rz):
        return zf.read(sys.argv[2]+'/region/r.%d.%d.mca'%(rx,rz))
    @lru_cache(780)
    def part(cx,cz):
        guard()
        if mode=='zip':
            v=region(cx//32,cz//32)
            k=4*((cx&31)+32*(cz&31))
            p=int.from_bytes(v[k:k+3],'big')*4096;e=p+4+int.from_bytes(v[p:p+4],'big')
            assert p>=8192 and v[p+4]==2
            f=io.BytesIO(zlib.decompress(v[p+5:e]))
            doc=nbtlib.File.parse(f)
            assert not f.read()and int(doc['xPos'])==cx and int(doc['zPos'])==cz
        else:doc=read_chunk(WORLD,cx,cz)
        return decode_chunk(doc)[:,126:136,:].copy()
    def block(x,y,z):
        return NAME[part(x//16,z//16)[z&15,y-62,x&15]]
    # 按完整地形格查找落在水域中、下方仍是水的非水方块。
    def forest(block):
        return block.startswith(('dark_oak_','spruce_','stripped_spruce_','stripped_dark_oak_','mangrove_','oak_','stripped_oak_','jungle_','cherry_'))
    records=read(AUDIT/'船底与桨叶原位.json')
    # 漾月亭南磴，潭底复成自然缓坡后露出低台。单列横木，独查两端支点和水下基脚。
    landing=[]
    if int(CACHE.name[5:])>=67:
        frame=[(x,65,921,'stripped_dark_oak_log')for x in (4748,4756)]
        frame.extend((x,65,922,'stripped_dark_oak_log')for x in range(4749,4756))
        frame.extend((x,65,923,'stripped_spruce_log')for x in range(4748,4757))
        group=set(frame)
        landing=[r for r in records if tuple(r) in group]
        assert len(landing)==len(group)==18 and set(map(tuple,landing))==group
        for x,y,z,key in frame:
            assert block(x,y,z)==key and block(x,y-1,z)=='water'
            assert block(x,y-2,z)in {'sand','dirt','stone','clay','gravel'}
        for x in [4748,4756]:
            assert all(block(x,y,922)=='stripped_dark_oak_log'for y in range(63,66))
            assert block(x,62,922)in {'sand','dirt','stone','clay','gravel'}
            assert forest(block(x,66,922))and forest(block(x,66,921))
        assert all(forest(block(x,66,921))for x in range(4748,4757))
        print('PASS G719 water step',mode,len(landing),flush=True)
        records=[r for r in records if tuple(r)not in group]
    landing509=[]
    if int(CACHE.name[5:])>=71:
        # 澄虚榭台面下独立一层，与船体不连。四脚从实底升上来，跨中隔水。
        piers={(x,z)for x in [2229,2233]for z in [1635,1645]}
        span={(x,65,z,'oak_planks')for x in range(2229,2234)for z in range(1635,1646)if (x,z) not in piers}
        assert len(span)==51 and span<=set(tuple(q)for q in records)
        for x,z in sorted(piers):
            assert all(block(x,h,z)=='stripped_spruce_log' for h in range(62,66))
            assert block(x,66,z)=='oak_planks'
        for x,y,z,b in sorted(span):
            assert block(x,y,z)==b and block(x,64,z)=='water'
            floor=63 if block(x,63,z)!='water'else 62
            material=block(x,floor,z)
            assert material in {'dirt','stone','sand','clay','gravel'}
            landing509.append([x,y,z,b,floor,material])
        assert collections.Counter(f for *_,f,m in landing509)=={62:2,63:49}
        records=[q for q in records if tuple(q) not in span]
        print('PASS G509 standing deck',mode,len(landing509),len(piers),flush=True)
    out=[]
    for k,q in enumerate(records):
        if k%128==0:guard()
        x,y,z,key=q
        if key=='cave_air':
            assert block(x,y,z)==key and block(x,y-1,z)!='water'and block(x,y+1,z)!='water',(x,y,z)
            continue
        assert block(x,y,z)==key and forest(key)and block(x,y-1,z)=='water',(x,y,z)
        if block(x,y+1,z)!='water':continue
        begin=x,y,z
        nodes={begin:None};job=collections.deque([begin]);end=None
        while job and len(nodes)<380:
            p=job.popleft();X,Y,Z=p
            if Y>=66:end=p;break
            for a,b,c in sorted(product((-1,0,1),repeat=3),key=lambda t:abs(t[0])+abs(t[1])+abs(t[2])):
                u=X+a,Y+b,Z+c
                if u in nodes or u[1]<63:continue
                if not forest(block(*u)):continue
                nodes[u]=p;job.append(u)
        tr=[]
        while end is not None:
            tr.append(list(end)+[block(*end)]);end=nodes[end]
        assert tr and len(tr)<=12,('桨叶浮离',begin)
        out.append(tr[::-1])
    mouths=[]
    for label,di,dj in [('北',0,-1),('东',1,0),('南',0,1),('西',-1,0)]:
        pos=lambda u,v:(786+di*u-dj*v,1570+dj*u+di*v)
        def count_plane(y):
            return collections.Counter(block(x,y,z)for x,z in (pos(u,v)for u in range(16,21)for v in range(-8,9)))
        planes={str(y):dict(count_plane(y))for y in range(62,68)}
        counts={'北': {'clay': 32, 'gravel': 32, 'sand': 10, 'dirt': 8, 'stone': 3}, '东': {'sand': 7, 'stone': 12, 'gravel': 25, 'dirt': 8, 'clay': 33}, '南': {'clay': 29, 'gravel': 28, 'stone': 11, 'sand': 11, 'dirt': 6}, '西': {'clay': 34, 'gravel': 28, 'stone': 13, 'sand': 5, 'dirt': 5}}
        assert planes['62']==counts[label]and sum(counts[label].values())==85,(label,planes)
        assert all(planes[str(y)]=={'water':85}for y in (63,64,65)),(label,planes)
        assert all(all(block(x,y,z)=='water'for y in (63,64,65))for x,z in [pos(u,v)for u in range(16,21)for v in (-9,9)]),(label,planes)
        assert all(k in ('air','cave_air')for k in planes['66'])and all(k not in ('air','water','cave_air')for k in planes['67']),(label,planes)
        mouths.append(dict(side=label,ends=[list(pos(18,-9)),list(pos(18,9))],layers=planes))
    print('PASS four waterways',mode,4*85,4*85*3,flush=True)
    if zf:zf.close()
    result=dict(cabins=sum(q[-1]=='cave_air'for q in records),wood=sum(q[-1]!='cave_air'for q in records),paddles=out,total=len(records),waterways=mouths)
    assert result['cabins']==583 and result['wood']==1555 and len(out)==12
    if landing509:result["g509"]=landing509
    if landing:result['g719']=landing
    f=AUDIT/('检查船底-'+mode+'.json')
    f.write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
    if mode=='zip':assert result==read(AUDIT/'检查船底-world.json')
    print('PASS keel',mode,result['cabins'],result['wood'],len(out),max(map(len,out)),hashlib.sha256(f.read_bytes()).hexdigest())
if __name__=='__main__':
    if len(sys.argv)==1:layer()
    run('zip' if len(sys.argv)==3 else 'world')
