"""用回读的完整脚位绘制跨层游线。上层、下层剖视只在内存副本中切。"""
from fountaineyes import *
from volume import audit,tmp
from pathlib import Path
import view
from PIL import Image
def make(src,tag):
    walks=json.loads((audit/'walk-all.json').read_text('utf8'))
    proof=json.loads((audit/'walk-packed.json').read_text('utf8'))
    assert proof['sha256']==hashlib.sha256((audit/'walk-all.json').read_bytes()).hexdigest()
    out=work/'trail';out.mkdir(exist_ok=True)
    x0,z0=3446,622
    W,L=109,188
    bounds=(x0,60,z0,x0+W,123,z0+L)
    v=Volume(*bounds,src,tag)
    w=Walkable(v.grid,x0,z0,60)
    routes=[];allfeet=set()
    for no,steps in [(489,322),(490,234)]:
        row=walks[no-1];t=row['paths'][0]
        assert row['no']==no and row['steps']==steps and t[::-1]==row['paths'][1] and row['jumps']==[[],[]]
        assert w.reverse([tuple(p)for p in t]) and w.reverse([tuple(p)for p in t[::-1]])
        assert all(v.block(x,int(y-.01),z) not in ('air','water','barrier') for x,y,z in t)
        allfeet.update(map(tuple,t))
        turnpoints=[]
        for j,(x,y,z)in enumerate(t):
            if j and j<steps and all(t[j+1][k]+t[j-1][k]==2*t[j][k]for k in [0,2]):continue
            turnpoints.append(j)
        seq=([0,42,87,99,112,123,141,149,164,172,181,188,195,204,218,231,240,253,264,275,287,306,322]if no==489 else
             [0,20,36,43,52,59,68,76,82,89,97,103,110,119,131,142,153,166,190,208,234])
        route=dict(no=no,name=row['name'],steps=steps,path=t,turns=turnpoints,tips=row['tips'],note=row['note'],code=2*no-1,look=[])
        for i in seq:
            x,y,z=t[i]
            eye=V([x+.5,y+1.62,z+.5])
            if i==0 or i==steps:aim=V([3501.5,79.3,771.5]if z>730 else[3500.5,75.5,648.5])
            else:
                u,b,c=t[min(steps,i+5)]
                aim=V([u+.5,b+1.35,c+.5])
                if no==489 and i==141:aim=V([3501.5,72.2,771.5])
                if no==489 and i==231:aim=V([3500.5,73,648.5])
                if no==490 and i==103:aim=V([3501.5,71.8,771.5])
            key=str(no)+'-'+str(i)
            route['look'].append(dict(key=key,i=i,eye=tidy(eye),aim=tidy(aim)))
        routes.append(route)
    assert len(allfeet)==556
    data=dict(grid=[x0,z0,W,L],volume=v.report(),routes=routes,points=len(allfeet))
    save(work/'trail.json',data)
    a=V([x0+W/2,69,z0+L/2]);eye=a+[0,82,.0001]
    for cut in [0,82,72]:
        check()
        dst=out/('plan%d.webp'%cut)
        if not cut:view.render(dst,eye,a,w=W*12,h=L*12,ss=2,ortho=W,sun=(-.48,1,-.56),fog=0,radius=110,threads=9,folder=CACHE/'lettergrid')
        else:
            # 格层解剖不含展示件和屏障。上截通过上层窗，低截通过门窗下部。
            v.grid[v.grid==sid('barrier')]=sid('air')
            v.image(dst,eye,a,W*12,L*12,limits=(x0,60,z0,x0+W,cut,z0+L),ortho=W,sun=(-.48,1,-.56),ss=2)
        print('plan',cut,dst.stat().st_size,flush=True)
    for route in routes:
        for cam in route['look']:
            check()
            view.render(out/(cam['key']+'.webp'),cam['eye'],cam['aim'],w=914,h=572,ss=2,fov=88,sun=(.62,.91,-.43),radius=210,threads=9,folder=CACHE/'lettergrid')
            print(cam['key'],flush=True)
    print('PASS Xieqiqu route',len(allfeet),[r['steps']for r in routes],sum(len(r['look'])for r in routes),len(list(out.glob('*.webp'))))
if __name__=='__main__':make(*sys.argv[1:])
