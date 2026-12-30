"""读压缩存档里的门控命令做有限场景推演。只执行本门使用的命令子集，不调用服务器。"""
from pathlib import Path
from stage import ROOT,CACHE
from compose import check
import hashlib,json,re,zipfile,sys,math
from itertools import product
n=CACHE.name[5:]
work=CACHE.parent/('audit'+n)/'aviary'
ns='ymy_aviary37'
ctrl=ns+'_lock'
latch=ns+'_barrier'
busy=ns+'_moving'
ids=[ns+'_n',ns+'_s']
space=set(product(range(3588,3591),range(69,77),range(645,652)))
stop={a for a in space if a[0]==3590}
angles=[round(45*(1-math.cos(i*math.pi/16)),3)for i in range(17)]
def short(name):
    assert name.startswith('ygate:')
    return name[6:]
class Case:
    def __init__(self):
        self.tags={ctrl}
        self.angle=[90.,-90.]
        self.ready=[True,True]
        self.future={}
        self.time=0
        self.dim=True
        self.loaded=True
        self.dist=20.
        self.volume={}
        self.near=[]
        self.echo=[]
        self.frames=[]
        self.calls=0
    def who(self,s):
        kind,args=s[:-1].split('[')
        pairs=[a.split('=')for a in args.split(',')]
        if kind=='@s':
            assert pairs[0]==['type','minecraft:player'] and pairs[1][0]=='distance'
            return self.dist<=float(pairs[1][1][2:])
        assert kind=='@e'
        attr=dict(pairs)
        if 'dx'in attr:
            excl=[v.removeprefix('!minecraft:')for k,v in pairs if k=='type']
            l=[int(attr[c])for c in 'xyz']
            u=[l[i]+1+int(attr['d'+c])for i,c in enumerate('xyz')]
            assert l==[3587,68,644]and u==[3592,78,653]
            return any(kind not in excl and all(p[i]+r[i]>l[i]and p[i]-r[i]<u[i]for i in range(3))for kind,p,r in self.near)
        assert attr['type']=='minecraft:block_display'
        if not self.loaded:return False
        tags=[v for k,v in pairs if k=='tag']
        if ctrl in tags:
            assert attr['distance']=='..0.05' and attr['limit']=='1'
            return all(t[1:]not in self.tags if t.startswith('!')else t in self.tags for t in tags)
        assert len(tags)==1 and tags[0] in ids and attr['distance']=='..3'
        return self.ready[ids.index(tags[0])]
    def run(self,k):
        self.calls+=1
        assert self.calls<=500
        for line in prog[k]:
            self.cmd(line)
    def cmd(self,line):
        head,*tail=line.split()
        if head=='execute':
            prefix,action=line[8:].split(' run ',1)
            a=prefix.split();i=0
            while i<len(a):
                k=a[i];i+=1
                if k=='at':
                    assert a[i]=='@s';i+=1;continue
                if k=='in':
                    assert a[i]=='minecraft:overworld';i+=1;continue
                if k=='positioned':
                    assert list(map(float,a[i:i+3]))==[3590.68,69,648.5];i+=3;continue
                assert k in ('if','unless')
                d=a[i];i+=1
                if d=='entity':ok=self.who(a[i]);i+=1
                elif d=='dimension':assert a[i]=='minecraft:overworld';ok=self.dim;i+=1
                elif d=='block':
                    loc=tuple(map(int,a[i:i+3]));assert loc in space
                    ok=self.volume.get(loc,'minecraft:air')==a[i+3];i+=4
                else:raise ValueError(d)
                if ok!=(k=='if'):return
            self.cmd(action)
        elif head=='function':self.run(short(tail[0]))
        elif head=='tellraw':
            assert tail[0]=='@s'
            self.echo.append(json.loads(line[11:]))
        elif head=='tag':
            assert self.who(tail[0])
            if tail[1]=='add':self.tags.add(tail[2])
            else:assert tail[1]=='remove';self.tags.discard(tail[2])
        elif head=='fill':
            assert tail[7]=='replace'
            b=list(map(int,tail[:6]))
            cells=set(product(*(range(b[j],b[j+3]+1)for j in range(3))))
            assert cells==stop
            for p in cells:
                if self.volume.get(p,'minecraft:air')==tail[8]:
                    if tail[6]=='minecraft:air':self.volume.pop(p)
                    else:self.volume[p]=tail[6]
        elif head=='schedule':
            key=short(tail[1])
            if tail[0]=='clear':self.future.pop(key,None)
            else:
                assert tail[0]=='function'and tail[2:] == ['2t','replace']
                self.future[key]=self.time+int(tail[2][:-1])
        elif head=='tp':
            j=int(('tag='+ids[1]+',')in tail[0])
            if self.who(tail[0]):
                assert [float(v)for v in tail[1:4]]==[3590.68,69.,[646.06,650.94][j]]
                assert float(tail[5])==0
                self.angle[j]=float(tail[4])
                if j==1:
                    assert sum(self.angle)==0 and self.angle[0]in angles
                    self.frames.append([self.time,self.angle[0]])
        else:raise ValueError(line)
    def step(self):
        self.time+=1
        for name,t in list(self.future.items()):
            if t==self.time:
                del self.future[name]
                self.run(name)
    def play(self,ticks=30):
        for i in range(ticks):
            self.step()
    def end(self,closed=False,keep={}):
        assert not self.future and self.tags==({ctrl,latch} if closed else {ctrl})
        assert self.angle==([0.,0.] if closed else [90.,-90.])
        assert self.volume==({q:'minecraft:barrier'for q in stop}|keep if closed else keep)
    def block(self,keep={}):
        self.run('close')
        assert self.echo and not self.frames
        self.end(False,keep)
def exercise():
    check()
    c=Case();c.run('close')
    for h in range(31):
        assert set(c.volume)==stop
        if h<30:
            c.run('close');c.run('open')
            c.step()
    c.end(True)
    assert c.frames==[[i*2,a]for i,a in enumerate(angles[-2::-1])]
    c.run('close');c.end(True);c.run('open')
    for h in range(30):
        assert set(c.volume)==stop
        c.run('close');c.run('open')
        c.step()
    c.end()
    assert c.frames[16:]==[[30+i*2,a]for i,a in enumerate(angles[1:])]
    c.run('open');c.end()
    for p in sorted(space):
        v={p:'minecraft:barrier' if p in stop else 'minecraft:stone'}
        t=Case();t.volume=v.copy();t.block(v);t.run('reset');t.end(False,v)
    for typ in ['player','pig','boat','armor_stand','minecart','item']:
        for x,y,z in [(3587.15,70,648.5),(3592.10,70,650.5),(3590,72,644.0),(3590,71,653.12),(3589,77.76,649)]:
            a=Case();a.near=[(typ,[x,y,z],[.29,.55,.29])];a.block()
    for typ in ['block_display','item_frame','marker']:
        a=Case();a.near=[(typ,[3590,72,647],[.5,.5,.5])];a.run('close');a.play();a.end(True)
    for attr,val in [('dim',False),('dist',64.01),('loaded',False),('ready',[False,True]),('ready',[True,False])]:
        a=Case();setattr(a,attr,val);a.block()
    d=Case();d.dist=64.;d.run('close');d.play();d.end(True)
    for direction in ['close','open']:
        for t in range(30):
            check()
            for unload in [False,True]:
                a=Case()
                if direction=='open':
                    a.run('close');a.play();a.end(True)
                a.run(direction);a.play(t)
                assert busy in a.tags and a.future
                if unload:
                    a.loaded=False;a.play(33);a.loaded=True
                    assert not a.future and busy in a.tags
                a.run('reset');a.end()
                a.frames.clear()
                a.run('close');a.play();a.end(True)
                assert len(a.frames)==16 and [z[1]for z in a.frames]==angles[-2::-1]
    u=Case();u.run('close');u.play()
    rock={(3590,70,647):'minecraft:cobblestone'}
    u.volume.update(rock);u.run('open');u.play();u.end(False,rock)
    assert len(stop)==56 and len(space)==168
    return dict(files=len(prog),commands=sum(len(v)for v in prog.values()),tickPairs=c.frames,angle=angles,
        delays=30,exclusions=3,obstructions=len(space),entityCases=30,restart=60,reload=60,protected=56,
        guards=5,method='读取存档函数并推演命令子集，未运行客户端或服务端')
if __name__=='__main__':
    file,tag=sys.argv[1:]
    p=tag+'/datapacks/three_gardens/data/ygate/functions/'
    with zipfile.ZipFile(file)as z:
        blobs={path[len(p):-11]:z.read(path)for path in z.namelist()if path.startswith(p)and path.endswith('.mcfunction')}
    prog={k:v.decode('utf8').splitlines()for k,v in blobs.items()}
    got=exercise()
    got['sha']=hashlib.sha256(b''.join(blobs[k] for k in sorted(blobs))).hexdigest()
    assert got['sha']==json.loads((work/'play.json').read_text('utf8'))['sha']
    (work/'开合推演.json').write_text(json.dumps(got,ensure_ascii=False,indent=1),'utf8')
    print('PASS iron control',len(prog),got['restart'],got['reload'],got['obstructions'])
