"""铁花门由 Java 的组装变换和刻表出图。投影机位只供校勘。"""
import os,view,sys
from ironwork import *
folder=work/'photos'
folder.mkdir(exist_ok=True)
data=json.loads((work/'play.json').read_text('utf8'))
poses=data['poses']
shots={
'e':('桥头向西',[3603.15,70.62,648.50],[3590.68,73.70,648.50],dict(fov=61,sun=(.78,.55,.05))),
'w':('穿堂向东',[3581.35,70.62,646.75],[3590.68,73.10,648.65],dict(fov=74,sun=(-.82,.459,.35))),
'n':('东南斜照',[3597.75,71.8,654.71],[3590.48,73.40,648.15],dict(fov=76,sun=(.89,.25,.16),night=.27)),
'p':('东面正投影',[3596.50,73,648.50],[3590.68,73,648.50],dict(ortho=8.50,sun=(.68,.45,.42))),
}
def compose_views():
    import math
    # 全部活动构件八个角在 17 个角度下均须留在画面内。
    rows=design()
    q=np.asarray([ship.corner(p,s,r) for side,group,m,p,s,r in rows if side==0]).reshape(-1,3)
    pts=np.vstack([q@yrot(yaw(0,deg)).T+anchors[0]for deg in poses])
    Q=np.array([ship.corner(p,s,r) for side,group,m,p,s,r in rows if side==1]).reshape(-1,3)
    pts=np.vstack([pts]+[Q@yrot(yaw(1,deg)).T+anchors[1]for deg in poses])
    results={}
    for k,(descr,a,b,cmd)in shots.items():
        eye=np.array(a)
        if k!='p':
            f=np.array(b)-eye;f[1]=0;f=f/np.linalg.norm(f)
            delta=pts-eye
            va=np.arctan2(delta[:,1],delta@f)
            b[1]=float(round(eye[1]+np.linalg.norm((np.array(b)-eye)[[0,2]])*math.tan((va.max()+va.min())*.5),5))
            cmd['fov']=int(math.ceil(2*math.degrees(math.atan(math.tan((va.max()-va.min())*.5)*1.6/.91))))
        f=np.array(b)-eye;f/=np.linalg.norm(f)
        r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r)
        u=np.cross(r,f)
        if k=='p':scale=cmd['ortho']*.5;ratio=912/1254
        else:scale=((pts-eye)@f)*math.tan(math.radians(cmd['fov']*.5));ratio=1.6
        x=((pts-eye)@r)/scale
        y=((pts-eye)@u)/scale*ratio
        results[k]=[float(round((1+x.min())*.5,5)),float(round((1-x.max())*.5,5)),float(round((1-y.max())*.5,5)),float(round((1+y.min())*.5,5))]
        print(k,b,cmd,results[k])
        assert min(results[k])>=.038
    (work/'四面留边.json').write_text(json.dumps(dict(count=len(pts),fraction=results),ensure_ascii=False),'utf8')
def shot(code,i,trial):
    label,eye,target,pars=shots[code]
    os.environ['YMY_GATE_ANGLE']=str(poses[i])
    check()
    dest=folder/(('trial' if trial else '')+code+str(i)+'.webp')
    print(dest.name,poses[i],flush=True)
    view.render(dest,eye,target,w=(704 if code!='p' else 430)if trial else (1536 if code!='p'else 912),h=(440 if code!='p'else 590)if trial else (960 if code!='p'else 1254),ss=2 if trial or code!='p' else 3,radius=148,threads=12,folder=CACHE/'lettergrid',**pars)
if __name__=='__main__':
    compose_views()
    trial='trial' in sys.argv
    for code in shots:
        if 'framing'in sys.argv and code=='p': continue
        for i in ([0,8,16]if trial else range(17)):shot(code,i,trial)
    (work/'angles.json').write_text(json.dumps(shots,ensure_ascii=False),'utf8')
