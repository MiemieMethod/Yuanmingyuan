"""从本轮游戏区块取三线底图，验证放船与靠岸。地图沿用原版色号，从现有地图的下一号开始。"""
from moonstone import *
from volume import Volume
import legcheck as leg
import nbtlib as nb,numpy as np,math,cv2
from nbtlib import Byte,Int as I,ByteArray,String as S,List as L,Compound as C
from mapitems import palette,encode,give
from blockstates import WATER,AIR,NAME,sid
from PIL import Image
from tour import text,visible,file
from ingame import pick,heading
from collections import Counter
import re,zipfile,gzip,io
charts=work/'charts'
charts.mkdir(exist_ok=True,parents=True)
tablet=CACHE/'tablets'
trails=ROOT/'data/tide38.json'
routefolder='datapacks/three_gardens/data/ymy/functions/'
dest=folder/routefolder
TRACKS=[(2880,460,3110,620)]
def get(f):return json.loads(f.read_text('utf8'))
def dump(f,o):f.write_text(json.dumps(o,ensure_ascii=False,allow_nan=False,indent=1),'utf8')
def digest(b):return hashlib.sha256(b).hexdigest()
def blockzone(a):
    if a==WATER:return 94
    n=NAME[a]
    if n=='barrier':return 38
    if 'log' in n or 'leaves' in n:return 30
    if 'moss' in n or 'azalea'in n or 'grass'in n or 'dirt'in n or n=='fern':return 110
    if 'spruce'in n or 'oak'in n or 'mangrove'in n:return 42
    if 'tile'in n or 'copper'in n or 'hyphae'in n or 'blackstone'in n:return 86
    if any(c in n for c in ('brick','stone','diorite','quartz','gravel')):return 14
    if 'tuff'in n or 'andesite'in n:return 90
    if 'lantern'in n:return 10
    return 246
def mapbits(v,t):
    cx,cz=t['center']
    a=v.cut(cx-64,64,cz-64,cx+64,92,cz+64)
    air=np.isin(a,[AIR,sid('cave_air'),sid('void_air')])
    z,x=np.indices((128,128));h=27-air[:,::-1,:].argmin(axis=1)
    top=a[z,h,x]
    q=np.zeros(max(int(top.max())+1,1),np.uint8)
    for i in np.unique(top):q[i]=blockzone(i)
    p=q[top]
    p[h<=1]=np.where(a[:,1,:]==WATER,94,110)[h<=1]
    shade=np.sign(h-np.roll(h,1,axis=0))
    p[((shade==0)&(p!=94))]-=1
    p[(shade<0)&(p!=94)]-=2
    # 滴水口与桥廊俯视为山石或瓦顶，水路叠绘到遮挡物上。
    def pt(u,w):return round(u-cx+63.5),round(w-cz+63.5)
    for x0,z0 in towers:
        r=pt(x0+.5,z0+.5)
        if 2<=min(r)<=125 and max(r)<=125:
            cv2.circle(p,r,2,118,-1);cv2.circle(p,r,1,58,-1)
    line=[*t['launch']['run'][:-1],*t['points'],*t['landing']['approach'][1:]]
    loc=[pt(x,z)for x,y,z in line]
    assert all(min(pair)>=3 and max(pair)<=124 for pair in loc),loc
    for i in range(len(loc)-1):cv2.line(p,loc[i],loc[i+1],122,1)
    for k in t['turn']:
        cv2.circle(p,loc[k+1],2,114,-1);cv2.circle(p,loc[k+1],1,58,-1)
    for a,id in [(loc[0],134),(loc[-1],210)]:
        cv2.circle(p,a,2,118,-1);cv2.circle(p,a,1,id,-1)
    for pos in [(7,6),(7,7),(7,8),(6,8),(8,8),(5,9),(9,9),(7,9),(7,10),(7,11),(7,12)]:p[pos[1],pos[0]]=58
    for x1 in range(6,17):p[121,x1]=58 if x1<11 else 118
    p[120:123,6]=58;p[120:123,16]=118
    assert p.shape==(128,128)and p.min()>=4 and p.max()<248
    return p
def maps(v,rows):
    data=get(tablet/'copper.json')
    n=data['last']+1
    for i,r in enumerate(rows):
        a=mapbits(v,r)
        r['id']=n+i
        r['digest']=digest(a.tobytes())
        r['chart']=f'航图{r["no"]}.png'
        yield r,a
def tag(r,bits):
    x,z=r['center']
    return encode(dict(dimension=S('minecraft:overworld'),xCenter=I(x),zCenter=I(z),scale=Byte(0),trackingPosition=Byte(1),
        unlimitedTracking=Byte(0),locked=Byte(1),colors=ByteArray(bits.flatten().view('i1')),banners=L[C](),frames=L[C]()))
def line(s,c='gray'):return visible([text('  '+s,c)])
def control(k):
    return visible([pick('  放船处　','moon/d'+k,'green'),pick('领水路图　','moon/m'+k,'yellow'),pick('显航标　','moon/l'+k),pick('泊岸处　','moon/p'+k),pick('三潭','moon','white')])
def light(r):
    a=[*r['launch']['run'][:-1],*r['points'],*r['landing']['approach'][1:]]
    seen=set();seq=[]
    def add(x,y,z,c,amount):
        p=x,y,z
        if p in seen:return
        seen.add(p)
        spot=f'{x:.3f} {y:.3f} {z:.3f}'
        seq.append(f'execute at @s if dimension minecraft:overworld positioned {spot} if entity @s[distance=..54] run particle minecraft:dust {c} 1.1 ~ ~ ~ 0.07 0.09 0.07 0 {amount} force @s')
    for i,j in enumerate(r['turn']):
        x,_,z=r['points'][j];add(x,66.61,z,'0.94 0.23 0.08',15)
    for (x,y,z),(u,v,w)in zip(a,a[1:]):
        m=math.ceil(math.hypot(x-u,z-w)/1.3)
        for j in range(m):
            add(x+(u-x)*j/m,66.17,z+(w-z)*j/m,'0.99 0.83 0.19',3)
    return seq
def menus(rows):
    ops={}
    home=[heading('三潭印月　·　舟行'),line('绿点放船，红点靠岸。金线过廊时沿水面走。','white')]
    for r in rows:
        k=str(r['no']);a,b=r['launch'],r['landing'];x,y,z=a['feet']
        tx,ty,tz=b['feet'];u,_,w=b['water']
        yaw=round(math.degrees(math.atan2(tx+.5-u,w-tz-.5)),1)
        bar=heading('三潭印月　·　'+r['name'])
        home.append(visible([pick('  '+k+'　'+r['name']+'　','moon/r'+k,'gold'),pick('放船　','moon/d'+k,'green'),pick('领图　','moon/m'+k),pick('航标','moon/l'+k,'yellow')]))
        ops['moon/d'+k]=[f'execute in minecraft:overworld run tp @s {x+.5} {y} {z+.5} {a["yaw"]} {a["pitch"]}',bar,
          line(a['note'],'white'),visible([pick('  取木船　','boat/take','green'),pick('领水路图　','moon/m'+k,'yellow'),pick('显航标　','moon/l'+k,'gold'),pick('路线　','moon/r'+k),pick('三潭','moon','white')])]
        ops['moon/p'+k]=[f'execute in minecraft:overworld run tp @s {tx+.5} {ty} {tz+.5} {yaw} 10',bar,line('已到岸上。'+b['note'],'white'),control(k)]
        ops['moon/r'+k]=[bar,line(r['intro'],'white')]+[line(f'{label}　X {x}　Z {z}')for label,x,_,z in r['stops']]+[line(b['note'],'green'),control(k)]
        ops['moon/m'+k]=[give(r['id'],'三潭印月 · '+r['name'],'北向上。绿点放船，红点上岸，金线为航向。'),line('黑白短尺长十格。红边白心标出洞中折返处。'),control(k)]
        ops['moon/l'+k]=light(r)+[visible([pick('  再显航标　','moon/l'+k,'yellow'),pick('说明　','moon/r'+k),pick('三潭','moon','white')])]
    home.extend([line('点线名查水程。放船处和泊岸处会传送到岸上。'),line('洞内原路倒船。航标在本人附近短暂显示。航迹为游戏拟定。'),
        visible([pick('  看三塔　','geo/g0486','gold'),pick('二仙洞　','geo/g0487'),pick('穿直廊　','geo/g0488'),pick('涌金桥　','geo/g0490'),pick('舟游　','boat'),pick('总目','menu','white')])])
    ops['moon']=home
    return ops
def checkroutes(v,rows):
    done=[]
    for r in rows:
        check()
        leg.validate(r,{})
        c=leg.Region(r)
        c.g[:]=v.cut(c.x,64,c.z,c.X,92,c.Z);c.prepare()
        details=dict(main=leg.run(c,r['points']),reverse=leg.run(c,list(reversed(r['points']))),launch=leg.launch(c,r),landing=leg.land(c,r))
        for key,rec in details.items():
            assert rec['passed'] and rec['minAir']>=3 and rec['width']>=1.54,(r['name'],key,rec)
        # 同时考虑石塔可见鼓座的外径，检查沿线船身到塔表面的水平余量。
        clearance=1e6
        pts=[*r['launch']['run'][:-1],*r['points'],*r['landing']['approach'][1:]]
        for a,b in zip(pts,pts[1:]):
            a,b=np.asarray(a)[::2],np.asarray(b)[::2]
            for x,z in towers:
                d=b-a;t=np.clip((np.array([x+.5,z+.5])-a)@d/(d@d),0,1)
                clearance=min(clearance,np.linalg.norm(a+t*d-[x+.5,z+.5])-1.78-math.sqrt(2)*leg.RADIUS)
        assert clearance>.2
        details['freeToStone']=round(float(clearance),4)
        done.append(details)
    return done
def run(source=None,prefix=None):
    check()
    rows=get(trails)
    v=Volume(2848,64,430,3120,92,636,source,prefix)
    proof=checkroutes(v,rows)
    if source:
        zipdata=zipfile.ZipFile(source)
        read=lambda f:zipdata.read(prefix+'/'+f)
    else:read=lambda f:(folder/f).read_bytes()
    def block(f):return nb.File.parse(io.BytesIO(gzip.decompress(read(f))))['data']
    ink=palette()
    for r,bits in maps(v,rows):
        f='data/map_'+str(r['id'])+'.dat'
        if not source:
            if not (folder/f).exists():tag(r,bits).save(folder/f)
            Image.fromarray(ink[bits]).resize((768,768),Image.Resampling.NEAREST).save(charts/r['chart'])
        actual=block(f)
        assert tag(r,bits)['data']==actual
        a=np.array(actual['colors']).view('u1').reshape(128,128)
        assert np.array_equal(bits,a) and digest(a.tobytes())==r['digest']
    nm=rows[-1]['id'];idx='data/idcounts.dat'
    addon=work.parent/'maze/world.json'
    if addon.is_file()and (source or int(block(idx)['map'])in (nm+15,nm+20)):
        more=get(addon)
        assert nm+1==more['first']and more['last']==nm+15
        final=more['last']
        appendix=work.parent/'wen/maps.json'
        if appendix.is_file()and (source or int(block(idx)['map'])==nm+20):
            bonus=get(appendix)
            assert bonus['first']==final+1 and bonus['last']==final+5
            final=bonus['last']
        assert int(block(idx)['map'])==final
    else:
        if not source:
            assert int(block(idx)['map'])in [nm-3,nm]
            encode(dict(map=I(nm))).save(folder/idx)
        assert int(block(idx)['map'])==nm
    codes=menus(rows)
    tabs=['menu','s046','boat','boat/near','geo/g0486','geo/g0487','geo/g0488','geo/g0490']
    for key,commands in codes.items():
        f=routefolder+key+'.mcfunction'
        if not source:file(folder/f,commands)
        assert read(f).decode('utf8').splitlines()==commands
        for cmd in commands:
            for target in re.findall(r'function ymy:([a-z0-9_/]+)',cmd):assert target in codes or read(routefolder+target+'.mcfunction'),target
    msg=visible([pick('  三潭印月　','moon','gold'),pick('穿三塔　','moon/r1'),pick('二仙洞　','moon/r2'),pick('涌金桥','moon/r3')])
    for t in tabs:
        f=routefolder+t+'.mcfunction'
        a=read(f).decode('utf8').splitlines()
        if not source:file(folder/f,[x for x in a if x!=msg]+[msg])
        assert read(f).decode('utf8').splitlines().count(msg)==1
    report=dict(blocks=dict(v.report(),bounds=list(v.bounds)),proof=proof,tracks=rows,
        first=rows[0]['id'],last=nm,total=len(rows),programs=len(codes),instructions=sum(map(len,codes.values())),
        commands=digest(''.join('\n'.join(codes[k])+'\n'for k in sorted(codes)).encode()))
    if source:
        zipdata.close()
        assert report==get(work/'water.json')
    dump(work/('water-zip.json'if source else 'water.json'),report)
    print('PASS moon routes','zip'if source else'world',len(rows),len(codes),report['first'],nm,[(m['main']['length'],m['main']['width'],m['main']['minAir'],m['freeToStone'])for m in proof])
if __name__=='__main__':run(*sys.argv[1:])
