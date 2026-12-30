"""实测步线与水格对读。层序从低到高，方块名称单独编入局部字典。"""
from lineplate65 import *
import walkshape as ws
N,L=57,98
@lru_cache(6)
def slab(g,rx,rz):return c.load_region(rx,rz,g)
def stack(g,x,z):
    return slab(g,x//512,z//512)[z%512,:,x%512]
def mat(g,x,y,z):return NAME[int(stack(g,x,z)[int(y)-c.LOW])]
class Sweep(ws.Walkable):
    def __init__(self,g):
        self.g=g;self.cols={};self.tracks={};self.points={}
    def col(self,x,z):
        tag=x,z
        if tag not in self.cols:
            if not(0<=x<wid and 0<=z<h):return ()
            b=stack(self.g,x,z)[60-c.LOW:119-c.LOW]
            self.cols[tag]=tuple((int(i)+60,int(b[i]))for i in np.flatnonzero(b))
        return self.cols[tag]
class Strip:
    def __init__(self):
        self.blocks={};self.names=[]
    def encode(self,g,x,z):
        strip=stack(g,x,z)[N-c.LOW:L+1-c.LOW]
        chars=[]
        for v in strip:
            name=NAME[int(v)]
            if name not in self.blocks:
                self.blocks[name]=len(self.names);self.names.append(name)
            chars.append(chr(0x100+self.blocks[name]))
        return ''.join(chars)
    def check(self,lines,kind):
        def cols(row):
            return [self.names[ord(n)-256]for n in row[-1]]
        for s in lines:
            c.check()
            assert len(s['pts'])==s['n']+1
            for i,row in enumerate(s['pts']):
                assert len(row[-1])==len(row[-2])==L-N+1
                x,y,z=row[:3]
                assert cols(row)[math.ceil(y)-N-1]==mat(cur,x,math.ceil(y)-1,z)
                if kind=='water':assert cols(row)[y-N]=='water'
                else:assert row[3] is None or row[3]>=1.8
        return dict(lines=lines,kind=kind,bank=self.names,low=N,hi=L,zip=links['archives'])
def land():
    reg=read(a/'register.json');walk=read(a/'walk-all.json')
    p=Strip();build=[];csvpath=sub/'四百四十二段园路旧位与净高.csv'
    with csvpath.open('w',encoding='utf-8-sig',newline='')as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(['线号','正向序','X','足底Y','Z','格心净高（检测上界内未见顶记空）','承脚方块','旧版该位同高可站','脚下有水','上一步最大单次抬落','上一步分阶数'])
        visits=[]
        for i in [*range(1257,1264),1360,1361,1362,1363,1364,1295,1305,1348,1358,1320,1365,828,479,1264,1267,1379,1427,1429,1433,1405,1453,1366,976,*range(1454,1866)]:
            c.check()
            r=walk[i-1];trail=list(map(tuple,r['paths'][0]));n=len(trail)-1
            assert r['no']==i and not any(r['jumps'])and r['steps']==n and r['paths'][1]==r['paths'][0][::-1]
            if 1257<i<=1262:assert visits[-1][-1]==trail[0]
            if i==1263:assert visits[2][-1]==trail[-1]==visits[3][0]
            visits.append(trail)
            f1,f0=Sweep(cur),Sweep(old)
            for direction in (trail,trail[::-1]):assert not w.verify(f1,direction,i)
            arr=[];caps=[];wet=other=0;rise=parts=0
            for j,(x,y,z)in enumerate(trail):
                if j%100==0:c.check()
                top=next(m for v,m in f1.at(x,z)if abs(y-v)<1e-5)
                cap=None if top>=9999 else round(top-y,4)
                if cap is not None:caps.append(cap)
                ground=math.ceil(y)-1
                covered=int(np.any(stack(cur,x,z)[60-c.LOW:ground-c.LOW]==sid('water')))
                match=int(any(abs(y-v)<1e-5 for v,m in f0.at(x,z)))
                parts=0;rise=0
                if j:
                    X,Y,Z=trail[j-1];axis=int(Z!=z)
                    route=f1.track(min(X,x),min(Z,z),axis)
                    if X>x or Z>z:route=route[::-1]
                    for steps in route:
                        inc,b,lim=min(((t-Y,t,k)for t,k in steps if abs(t-Y)<=ws.UP),key=lambda job:abs(job[0]))
                        if abs(inc)>ws.EPS:
                            parts+=1;rise=max(rise,abs(inc))
                        Y=b
                    assert abs(Y-y)<1e-6 and rise<=ws.UP
                wet+=covered;other+=1-match
                arr.append([x,y,z,cap,match,covered,round(rise,4),parts,p.encode(old,x,z),p.encode(cur,x,z)])
                wr.writerow([i,j,x,y,z,cap,mat(cur,x,ground,z),match,covered,round(rise,4),parts])
            dur=min(caps)if caps else None
            row=dict(number=i,name=r['name'],ends=r['ends'],n=n,tip=r['tips'],note=r['note'],pts=arr,lo=min(t[1]for t in trail),hi=max(t[1] for t in trail),wet=wet,diff=other,cap=dur,ids=r['ids'],half=sum(v[1]%1!=0 for v in trail),maxRise=max(v[6]for v in arr))
            print('line',i,n,dur,wet,other,row['maxRise'],flush=True)
            build.append(row);del f1,f0
    assert sum(t['n']for t in build[:6])==10113 and build[6]['n']==699
    out=p.check(build,'land')
    assert sum(t['n']for t in build)==133188 and len(build)==442
    assert sum(t['n']for t in build[-109:])==30416 and sum(q['steps']for q in walk)==494477
    assert 2*sum(q['steps']for q in walk)==read(a/'walk-anvil.json')['steps']
    out.update(csv=sha(csvpath),steps=sum(t['n']for t in build))
    return out
def water():
    path=sub/'六段过墙水路.csv'
    assert sha(path)==links['walkWater']['sha']
    p=Strip();build=[]
    with path.open(encoding='utf-8-sig')as f:
        rows=list(csv.reader(f))[1:]
    for j,(name,v) in enumerate(links['walkWater']['lengths'].items()):
        c.check();arr=[];wet=diff=under=0;trace=[]
        for k,r,x,y,z,floor,t,a1,a2,a3 in rows:
            if k!=name:continue
            i,x,y,z,bot=map(int,(r,x,y,z,floor))
            assert i==len(arr) and mat(cur,x,y,z)=='water' and mat(cur,x,bot,z)==t
            assert [mat(cur,x,y+h,z)for h in (1,2,3)]==[a1,a2,a3]
            same=int(mat(old,x,y,z)=='water')
            top=y;cover=None
            while mat(cur,x,top+1,z)=='water':top+=1
            for yy in range(top+1,119):
                if mat(cur,x,yy,z)not in ('air','cave_air','void_air','lily_pad'):
                    cover=yy;break
            if i:assert sum(abs(q-w)for q,w in zip((x,y,z),trace[-1]))==1
            trace.append((x,y,z));diff+=1-same
            if cover is not None:under+=1
            wet+=int(top>y)
            arr.append([x,y,z,bot,same,cover,top,int(a1=='lily_pad'),p.encode(old,x,z),p.encode(cur,x,z)])
        assert hashlib.sha256(np.array(trace,'<i4').tobytes()).hexdigest()==v['sha256']
        assert all(N<=pt[3]<pt[1] for pt in arr)
        build.append(dict(number=j+1,name=name,n=v['length'],pts=arr,lo=min(t[1]for t in trace),hi=max(t[1]for t in trace),diff=diff,covered=under,sunk=wet,way=v['way']))
        print(name,v['length'],diff,under,wet,flush=True)
    out=p.check(build,'water')
    out.update(csv=sha(path),steps=sum(t['n']for t in build))
    assert out['steps']==3339
    return out
def main():
    for r in (old,cur):checkSRC(r)
    for k,fn in [('water',water),('land',land)]:
        d=fn();path=a/('linepack-'+k+'.json');write(path,d)
        mark=dict(sha=sha(path),bank=d['bank'],lines=[{q:v for q,v in t.items() if q!='pts'}for t in d['lines']],csv=d['csv'],steps=d['steps'],source=d['zip'],limits=[N,L])
        write(sub/('水线复读.json'if k=='water'else'夹道路面复读.json'),mark)
        print('PASS read',k,d['steps'],len(d['bank']),sha(path),flush=True)
if __name__=='__main__':main()
