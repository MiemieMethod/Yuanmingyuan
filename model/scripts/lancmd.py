"""只响应玩家点击。共看一只浮杯，分段演示与全程互斥。"""
from laneyes import *
from lansafe import proof
from tour import text,visible as say,file,jsonstr
import re,nbtlib,zipfile
from volume import folder,Volume
ns='ylan:'
zone='execute in minecraft:overworld positioned '+' '.join(str(v)for v in origin)+' '
dataroot='datapacks/three_gardens/data/'
key='ymy1860_lanting48'
def who(i=None):
    extra=(',tag=lt%02d,limit=1'%i)if i!=None else ''
    return '@e[type=minecraft:block_display,tag='+key+',distance=..0.2'+extra+']'
def txt(t,color='gold'):return say([text(t,color)])
def link(t,p,col='aqua'):
    d=text('  '+t+'  ',col,p)
    if ':'in p:d['clickEvent']['value']='/function '+p
    return d
def tip(t,p,col='aqua'):return link(t,ns+p,col)
def vec(a):
    return '['+','.join(('%.9f'%float(v)).rstrip('0').rstrip('.')+'f'for v in a)+']'
def pose(values,i,j,allparts):
    pos,scale,quat=values
    r='translation:'+vec(pos[i,j])+',left_rotation:'+vec(quat[i,j])
    if allparts:r+=',scale:'+vec(scale[j])+',right_rotation:[0f,0f,0f,1f]'
    return 'transformation:{'+r+'}'
def spawn(pcs,v,i,j):
    block=materials[pcs[j][0]][0]
    return ('summon minecraft:block_display ~ ~ ~ {Tags:['+key+',lt%02d'%j+'],NoGravity:1b,Silent:1b,Invulnerable:1b,view_range:0.95f,width:0f,height:0f,shadow_radius:0f,shadow_strength:0f,billboard:"fixed",block_state:{Name:"minecraft:'+block+'"},'+pose(v,i,j,True)+'}')
def move(v,i,j,t):
    return 'data merge entity '+who(j)+' {interpolation_duration:'+str(t)+',start_interpolation:0,'+pose(v,i,j,False)+'}'
def controls(t=None):
    b=[tip('全程放杯','play','gold'),tip('收杯','stop','red')]
    if t and 'frame'in t:b.insert(0,tip('此处慢看','slow/'+t['key'],'yellow'))
    return say(b)
def program(rows,pcs,v,stations):
    out={};more={};schedule=[];takes={}
    everyone='@a[distance=..40]';me='@s[type=minecraft:player,distance=..32]'
    def later(dst,t):
        assert isinstance(t,int) and t>0
        schedule.append(dst)
        return 'schedule function '+ns+dst+' '+str(t)+'t replace'
    def prompt(dst,run):
        out[dst]=[zone+'unless entity '+me+' run '+txt('请先到兰亭。点「兰亭」选落脚处。','yellow'),
          zone+'unless entity '+me+' run '+say([link('兰亭','lan')]),
          zone+'if entity '+me+' unless loaded ~ ~ ~ run '+txt('请等亭子载入后再试。'),
          zone+'if entity '+me+' if loaded ~ ~ ~ run function '+ns+run]
    def sequence(tag,start,end,hold=None):
        running=hold is None
        cmd='play'if running else 'slow/'+tag
        first='start/'+tag
        prompt(cmd,first)
        cue=lambda i:'bell/'+tag+'/%03d'%i
        ages=[];delay=13 if running else 20+(28 if start==hold else 0)
        out[first]=['function '+ns+'clear']+[spawn(pcs,v,start,j)for j in range(len(pcs))]+[
             txt('由水头经洞入亭，约 48 秒漂至东南口。'if running else '只看眼前这一折，慢到原速四分之一。','white'),
             say([tip('收杯','stop','red'),link('换位','lan','aqua')]),later(cue(start+1),delay)]
        for k in range(start+1,end+1):
            dur=int(rows[k,0]-rows[k-1,0])*(1 if running else 4)
            pause=28 if k==hold else 0
            if k==end:pause+=12 if running else 22
            body='step/'+tag+'/%03d'%k
            out[cue(k)]=[zone+'unless entity '+everyone+' run kill '+who(),
                zone+'if entity '+everyone+' if entity '+who(0)+' run function '+ns+body]
            out[body]=[move(v,k,j,dur) for j in range(len(pcs))]+[later(cue(k+1)if k<end else 'complete',dur+pause)]
            ages.append([k,dur,pause])
        takes[tag]=dict(cmd=cmd,start=start,end=end,hold=hold,lead=delay,steps=ages)
    sequence('full',0,len(rows)-1)
    for t in stations:
        if 'frame'in t:sequence(t['key'],t['start'],t['end'],t['frame'])
    out['complete']=[zone+'run kill '+who(),zone+'run title '+everyone+' actionbar '+jsonstr(text('坐石临流   ·   杯已收','gold'))]
    out['clear']=['schedule clear '+ns+p for p in sorted(set(schedule))]+['kill '+who()]
    prompt('stop','clear_here')
    out['clear_here']=['function '+ns+'clear',txt('浮杯已收。','white'),say([link('兰亭','lan')])]
    menu=[txt('坐石临流    ·    兰亭'),txt('先选站位。放杯可看全程，慢看只演眼前一折。','white')]
    for start,n in [(0,3),(3,3),(6,4),(10,4)]:
        menu.append(say([tip(t['name'],'at/'+t['key'],'aqua'if j%2 else 'yellow')for j,t in enumerate(stations[start:start+n])]))
    menu+=[controls(),say([link('东汊穿洞','ywalk:go/885'),link('南行过桥','ywalk:go/183'),link('石屏图证','geo/r0284','yellow'),link('总目','menu','green')]),
           txt('据样1081取八角亭与西溪。水静置，漆耳杯、流向和快慢均为演示。各人共看一杯。','gray')]
    more['ymy:lan']=menu
    for i,t in enumerate(stations):
        x,y,z=t['foot'];where=' '.join(map(str,[x+.5,y,z+.5,t['yaw'],t['pitch']]))
        forward=stations[(i+1)%len(stations)];back=stations[i-1]
        out['at/'+t['key']]=['tp @s '+where,txt('坐石临流   ·   '+t['name']),txt(t['note'],'white'),controls(t),
            say([tip('上一处  '+back['name'],'at/'+back['key']),tip('下一处  '+forward['name'],'at/'+forward['key'],'yellow'),link('兰亭','lan','green')])]
    for target in ('menu','s025','geo/g0284','geo/g0285','geo/g1269','geo/g1237'):
        more['ymy:'+target]=[say([link('兰亭  ·  曲水流觞','lan','gold'),tip('屏南','at/front'),tip('屏北','at/back'),tip('入洞','at/cave')])]
    return out,more,takes
def verify(rows,pcs,read,takes,poly,boards):
    def parse(s):return nbtlib.parse_nbt(s[s.index('{'):])
    count=0;stats={}
    # 先将发布文件中的数值按原版 NBT 浮点精度读回；不以制作时的双精度轨迹代替。
    for g,t in takes.items():
        check()
        current=read(ns+'start/'+g)
        assert current[0]=='function '+ns+'clear'
        assert current[-1]=='schedule function '+ns+'bell/'+g+'/%03d '%(t['start']+1)+str(t['lead'])+'t replace'
        start=current[1:-3]
        assert len(start)==len(pcs)
        def unpack(line,j):
            d=parse(line)
            assert d['block_state']['Name']=='minecraft:'+materials[pcs[j][0]][0]
            assert list(map(str,d['Tags']))==[key,'lt%02d'%j]
            assert list(map(float,d['transformation']['right_rotation']))==[0.,0.,0.,1.]
            return d['transformation']
        raw=[unpack(line,j)for j,line in enumerate(start)]
        pos=[];q=[];scale=np.array([list(d['scale'])for d in raw],float)
        def capture():
            pos.append([list(d['translation'])for d in raw])
            q.append([list(d['left_rotation'])for d in raw])
        capture()
        for k,ticks,pause in t['steps']:
            block=ns+'step/'+g+'/%03d'%k
            commands=read(block);assert len(commands)==len(pcs)+1
            for j,cmd in enumerate(commands[:-1]):
                assert cmd.startswith('data merge entity '+who(j)+' ')
                d=parse(cmd)
                assert int(d['interpolation_duration'])==ticks and int(d['start_interpolation'])==0
                assert set(d['transformation'])=={'translation','left_rotation'}
                raw[j].update(d['transformation'])
                count+=1
            capture()
            expected='complete'if k==t['end']else 'bell/'+g+'/%03d'%(k+1)
            assert commands[-1]=='schedule function '+ns+expected+' '+str(ticks+pause)+'t replace'
        slots=slice(t['start'],t['end']+1);now=rows[slots]
        actual=np.asarray(pos,float),scale,np.asarray(q,float)
        expected=matrix(now,pcs)
        # 符号不同的一对相反四元数具有相同的物理转动。
        for idx,(x,y)in enumerate(zip(actual,expected)):
            diff=np.minimum(abs(x-y).max(axis=-1),abs(x+y).max(axis=-1))if idx==2 else abs(x-y)
            assert float(diff.max())<.000003,(g,idx,diff.max())
        if g=='full':
            assert t['steps'][-1][0]==len(rows)-1
            stats=proof(poly,now,pcs,actual,boards)
            allposes=actual
            encoded=np.concatenate((actual[0],actual[2]),axis=-1).astype('<f4').tobytes()
            stats['positions']=sha(encoded)
            (work/'poses.bin').write_bytes(encoded)
        else:
            for x,y in zip(actual,(allposes[0][slots],allposes[1],allposes[2][slots])):assert np.array_equal(x,y)
            assert all(step[1]==4*int(rows[k,0]-rows[k-1,0])for step in t['steps']for k in [step[0]])
    stats['parsedMoves']=count
    return stats
def lay(src,prefix,out,more):
    def path(k):
        stem,n=k.split(':')
        return dataroot+stem+'/functions/'+n+'.mcfunction'
    root=dataroot+'ylan/functions/'
    if src:
        z=zipfile.ZipFile(src)
        names=set(z.namelist())
        begin=prefix+'/'+root
        read=lambda k:z.read(prefix+'/'+path(k)).decode('utf8').splitlines()
        exists=lambda k:prefix+'/'+path(k)in names
        paths={name[len(begin):-11]for name in names if name.startswith(begin)and name.endswith('.mcfunction')}
    else:
        assert not(folder/'session.lock').exists()
        z=None
        for k,v in out.items():file(folder/path(ns+k),v)
        read=lambda k:(folder/path(k)).read_text('utf8').splitlines()
        exists=lambda k:(folder/path(k)).is_file()
        paths={str(t.relative_to(folder/root).as_posix())[:-11]for t in (folder/root).rglob('*.mcfunction')}
    assert paths==set(out)
    for k,v in more.items():
        own=k=='ymy:lan'
        if not src:
            original=[]if own else [s for s in read(k)if '/function ymy:lan"'not in s]
            file(folder/path(k),original+v)
        assert all(read(k).count(s)==1 for s in v),k
        if own:assert read(k)==v
    digest=hashlib.sha256();count=0
    scheduled=set();cleared=set()
    for k,l in [*[(ns+k,out[k])for k in sorted(out)],*more.items()]:
        vv=read(k)if k.startswith(ns)else l
        assert vv==l
        for s in vv:
            assert len(s.encode())<32767 and not re.search(r'\b(?:forceload|fill|clone|setblock|gamerule|tick|time|weather|scoreboard)\b',s)
            if 'kill 'in s:assert s.endswith('kill '+who())
            if 'summon 'in s:assert s.startswith('summon minecraft:block_display ~ ~ ~ {Tags:['+key+',lt')
            for ref in re.findall(r'(?:function |schedule clear )([\w:./]+)',s):
                assert exists(ref),(k,ref)
            if s.startswith('schedule clear '):cleared.add(s.split()[2])
            if s.startswith('schedule function '):scheduled.add(s.split()[2])
            digest.update((k+' '+s+'\n').encode());count+=1
    assert scheduled==cleared
    return read,z,dict(hash=digest.hexdigest(),functions=len(out),commands=count,timers=len(scheduled))
def run(src=None,prefix=None):
    check()
    poly,rows,pcs,v,data=scene()
    if pilot:
        img=grid()
        brief={}
    else:
        vol=Volume(*bounds,src,prefix)
        img=vol.grid;brief=vol.report()
    sites=stations(img,rows)
    out,more,takes=program(rows,pcs,v,sites)
    if pilot:
        read=lambda k:out[k.split(':')[1]]
        z=None;details={}
    else:read,z,details=lay(src,prefix,out,more)
    try:stats=verify(rows,pcs,read,takes,poly,data['boards'])
    finally:
        if z:z.close()
    report=dict(**details,region=brief,geometry=stats,anim=sha(jsonstr(data).encode()),stations=sha(jsonstr(sites).encode()),takes=sha(jsonstr(takes).encode()))
    if not src:
        save(work/'anim.json',data)
        save(work/'stations.json',sites)
        save(work/'takes.json',takes)
    else:
        assert json.loads(json.dumps(report,allow_nan=False))==json.loads((work/'play.json').read_text('utf8'))
        for item,body in [('anim',data),('stations',sites),('takes',takes)]:
            assert report[item]==sha(jsonstr(json.loads((work/(item+'.json')).read_text('utf8'))).encode())
    save(work/('playzip.json'if src else 'play.json'),report)
    print('PASS Lanting drift','zip'if src else'world',len(sites),len(takes),len(out),stats['parsedMoves'],details.get('hash'))
if __name__=='__main__':run(*sys.argv[1:])
