"""鹿犬池两条双向线路。用交付包复查碰撞形，眼高均为一格六二。"""
from hunteyes import *
from volume import audit,tmp
from PIL import Image
from functools import lru_cache
import view,math,sys,numpy as np
def make(src,tag):
    check()
    walks=json.loads((audit/'walk-all.json').read_text('utf8'))
    proof=json.loads((audit/'walk-packed.json').read_text('utf8'))
    assert proof['sha256']==hashlib.sha256((audit/'walk-all.json').read_bytes()).hexdigest()
    out=work/'trail';out.mkdir(exist_ok=True)
    x0,z0=4116,596
    W,L=181,73
    vol=Volume(x0,60,z0,x0+W,123,z0+L,src,tag)
    w=Walkable(vol.grid,x0,z0,60)
    body=json.loads((work/'program.json').read_text('utf8'))
    stations={p['key']:p for p in body['stations']}
    routes=[];allfeet=set()
    turns={282:[0,9,17,25,33,44,52,62,73,83,92,101,112,120,130,143,154,165,177,188],
        517:[0,10,21,30,41,50,60,70,80,90,99,110,117,125,135,145,157,169,178,190,201,211,222,231,240,247,257,268,280,291,302]}
    views={282:{0:'westtower',33:'west',52:'pool',73:'jaw',92:'eastbank',143:'eastside',188:'easttower'},
        517:{0:'westtower',41:'westfish',80:'cross',117:'west',135:'stag',145:'rock',157:'jaw',178:'eastbank',222:'eastfish',257:'eastside',302:'easttower'}}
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
    for no,steps in [(282,188),(517,302)]:
        row=walks[no-1];t=row['paths'][0]
        assert row['no']==no and row['steps']==steps and t[::-1]==row['paths'][1] and row['jumps']==[[],[]]
        assert w.reverse([tuple(p)for p in t]) and w.reverse([tuple(p)for p in t[::-1]])
        for x,y,z in t:
            assert vol.block(x,int(y-.01),z)not in ('air','water','barrier')
            assert any(abs(a-y)<.0001 and b-y>=1.8 for a,b in w.at(x,z))
        allfeet.update(map(tuple,t))
        route=dict(no=no,name=row['name'],steps=steps,path=t,tips=row['tips'],note=row['note'],code=2*no-1,look=[])
        for i in turns[no]:
            x,y,z=t[i];eye=V([x+.5,y+1.62,z+.5]);focus=views[no].get(i)
            p=stations[focus]if focus else None
            angle=48 if focus in ('westfish','eastfish','west','rock','jaw','eastbank') else 88
            key=str(no)+'-'+str(i)
            cam=dict(key=key,i=i,eye=tidy(eye),spot=focus,label=p['title']if p else '',fov=angle)
            for d in [1,-1]:
                f=key+('-r'if d==-1 else '')
                if p:
                    target=V(p['aim'])
                    marks=opening(eye,unit(target-eye))
                else:target,marks=viewto(eye,t,i,d,eye+Z)
                cam['aim'if d>0 else'reverseAim']=tidy(target)
                if d<0:cam['reverse']=f
                report.append([f,tidy(eye),tidy(target),angle,tidy(marks)])
            route['look'].append(cam)
        routes.append(route)
    assert len(allfeet)==392 and len(report)==102
    data=dict(grid=[x0,z0,W,L],volume=vol.report(),routes=routes,points=len(allfeet))
    save(work/'trail.json',data)
    save(work/'direction.json',dict(cam=report,range=17,step=.2))
    a=V([x0+W/2,69,z0+L/2]);eye=a+[0,92,.0001]
    dst=out/'plan.webp'
    view.render(dst,eye,a,w=W*12,h=L*12,ss=2,ortho=W,sun=(-.48,1,-.56),fog=0,radius=142,threads=9,folder=CACHE/'lettergrid')
    for f,e,q,angle,m in report:
        check()
        dst=out/(f+'.webp')
        if f.endswith('-r') and f[:-2] in {cam['key']for r in routes for cam in r['look']if cam['spot']}:
            dst.write_bytes((out/(f[:-2]+'.webp')).read_bytes())
        else:
            view.render(dst,e,q,w=944,h=590,ss=2,fov=angle,sun=(.57,.87,.38)if not angle==48 else(-.61,.67,-.33),
                radius=210,threads=8,folder=CACHE/'lettergrid')
        with Image.open(dst)as img:assert img.size==(944,590)
        print(f,round(m[0],1),dst.stat().st_size,flush=True)
    print('PASS Dashuifa routes',len(allfeet),len(report),min(r[-1][0]for r in report),len(list(out.glob('*.webp'))))
if __name__=='__main__':make(*sys.argv[1:])
