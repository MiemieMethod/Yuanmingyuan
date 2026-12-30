"""按压缩包内的实际脚位和 1.62 格眼高，选正逆向两套穿楼机位。"""
from fountaineyes import *
from volume import audit,tmp
import view,math,numpy as np,sys
from PIL import Image
from functools import lru_cache
def run(src,tag):
    data=json.loads((work/'trail.json').read_text('utf8'))
    x0,z0,W,L=data['grid']
    vol=Volume(x0,60,z0,x0+W,123,z0+L,src,tag)
    out=work/'trail'
    @lru_cache(None)
    def solid(x,y,z):
        if not (x0<=x<x0+W and z0<=z<z0+L and 60<=y<123):return False
        b=vol.block(x,y,z)
        return b not in ('air','water','barrier','light','cave_air') and 'glass'not in b and 'torch'not in b and 'carpet'not in b and 'chain'not in b
    def unit(q):
        return q/max(1e-7,float(np.linalg.norm(q)))
    def direction(q,shift=0,tilt=0):
        a=math.atan2(q[0],q[2])+math.radians(shift)
        p=math.atan2(q[1],math.hypot(q[0],q[2]))+math.radians(tilt)
        p=max(-.46,min(.67,p))
        return V([math.sin(a)*math.cos(p),math.sin(p),math.cos(a)*math.cos(p)])
    def depth(e,q):
        x,y,z=map(float,e);a,b,c=map(float,q*.2)
        for n in range(1,86):
            x+=a;y+=b;z+=c
            if solid(int(x),int(y),int(z)):return n*.2
        return 17.
    def opening(e,q):
        front=depth(e,q)
        q5=[depth(e,direction(q,s,p))for s,p in [(-14,0),(14,0),(0,-7),(0,8),(-26,4),(26,4)]]
        return front,min(q5),sum(math.log(t+1) for t in q5)/6
    def viewto(e,path,i,d,old):
        def f(k):
            j=max(0,min(len(path)-1,i+d*k))
            x,y,z=path[j]
            return unit(V([x+.5,y+1.48,z+.5])-e)
        if i in (0,len(path)-1):return old,opening(e,unit(old-e))
        first=f(3)
        major=unit(first*.46+f(7)*.34+f(11)*.20)
        best=0.;pick=None
        for rotation in [0,-12,12,-24,24,-38,38,-54,54]:
            for tilt in [0,-7,8]:
                q=direction(major,rotation,tilt)
                front,small,mean=opening(e,q)
                score=1.48*math.log1p(front)+mean+.22*math.log(small+1)+2.2*float(q@major)+.3*float(q@first)-abs(tilt)*.029
                if score>best:
                    pick=e+q*7.,(front,small,mean)
                    best=score
        return pick
    report=[]
    for r in data['routes']:
        for c in r['look']:
            check()
            i=c['i'];e=V(c['eye'])
            assert np.max(np.abs(e-(V(r['path'][i])+[.5,1.62,.5])))<.001
            if 'initialAim'not in c:c['initialAim']=c['aim']
            old=V(c['initialAim']);length=depth(e,unit(old-e))
            for sign in [1,-1]:
                key=c['key']+('-r' if sign==-1 else '')
                freeze=(c['i'] in (0,r['steps']) or (sign==1 and length>=7 and not (r['no']==489 and i in (141,195,204,218))))
                if freeze:aim=old;ratings=opening(e,unit(aim-e))
                else:aim,ratings=viewto(e,r['path'],i,sign,old)
                report.append([key,tidy(e),tidy(aim),length,tidy(ratings)])
                if sign<0:
                    c['reverse']=key;c['reverseAim']=tidy(aim)
                else:c['aim']=tidy(aim)
                dst=out/(key+'.webp')
                if sign<0 and freeze:
                    dst.write_bytes((out/(c['key']+'.webp')).read_bytes())
                elif not freeze or not dst.exists():
                    view.render(dst,e,aim,w=914,h=572,ss=2,fov=87,sun=(.62,.91,-.43),radius=210,threads=9,folder=CACHE/'lettergrid')
                with Image.open(dst) as img:assert img.size==(914,572)
                print(key,round(length,2),round(ratings[0],2),flush=True)
    assert len(report)==88
    save(work/'trail.json',data)
    save(work/'direction.json',dict(cam=report,range=17,step=.2))
    print('PASS Xieqiqu reverse',len(report),min(r[-1][0]for r in report))
if __name__=='__main__':run(*sys.argv[1:])
