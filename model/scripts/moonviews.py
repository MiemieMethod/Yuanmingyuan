"""三程在舟眼高的离线视图。竹廊按真实底面遮蔽。洞内回撤段保持朝向洞底。"""
from moonstone import *
import os,view,time
assets=work/'views'
def grab(file,eye,to,**kwargs):
    check()
    mode=kwargs.pop('mode','fine')
    prev=os.environ.get('YMY_MOONS')
    old=CACHE.parent/'stage37/grid'
    if mode!='fine':os.environ['YMY_MOONS']='0'
    settings=dict(w=1440,h=900,ss=2,radius=155,threads=12,folder=CACHE/'lettergrid',fov=74,sun=(.7,.7,-.4))
    if mode!='fine':settings['folder']=old if mode=='old' else CACHE/'grid'
    settings.update(kwargs)
    try:
        view.render(assets/(file+'.webp'),eye,to,**settings)
    finally:
        if prev is not None:os.environ['YMY_MOONS']=prev
        else:os.environ.pop('YMY_MOONS',None)
def portraits():
    fixed=[
        ('triple',[2937,69.5,520],[2912,68.7,506],dict(fov=47)),
        ('crown',[2912,69.9,504],[2904.5,69.82,505.5],dict(fov=34)),
        ('whole',[2915.,67.7,506],[2904.5,68.4,505.5],dict(fov=48)),
        ('shore',[2899.5,68.62,522.5],[2911,68.8,506],dict(fov=72)),
        ('starlight',[2929,67.55,506.5],[2910,68,506],dict(fov=74,night=.82)),
        ('between',[2916,68.4,513.6],[2904.5,68.4,505.5],dict(fov=70)),
        ('elevation',[2904.5,68.4,512.4],[2904.5,68.4,505.5],dict(ortho=4.8,w=832,h=1040,ss=3)),
        ('above',[2980.,214.,546.001],[2980,66,546],dict(w=2340,h=1404,ortho=260.,radius=171,ss=2,fog=0.)),
        ('axis',[2944,195,561],[2944,66,505],dict(ortho=162,w=1800,h=1080,radius=216,fog=.00008)),
        ('side',[2958,77,506],[2994,71,503],dict(fov=79)),
        ('stone',[2901,70,506],[2885,68,506],dict(fov=78)),
        ('raise',[2887,67.24,511],[2884.5,71.4,511.5],dict(fov=76)),
        ('rock',[2884,67.21,501],[2893,67.6,501],dict(fov=93)),
        ('lodge',[2948,69.6,494],[2991,70,503],dict(fov=68,night=.78)),
        ('lantern',[2983,67.2,503],[2996,67.8,503],dict(fov=80,night=.89)),
        ('end',[3078.5,68.62,604.5],[3069,70.,595],dict(fov=78)),
        ('landing',[2983.5,68.62,529.5],[2983.5,66.0,527.5],dict(fov=83)),
        ('mouth',[2896,67.2,511],[2886,68,511],dict(fov=74)),
        ('pass',[3064,67.2,594],[3074,67.7,595],dict(fov=79))]
    base=assets/'old'
    for k,from_,to,s in fixed:
        if os.environ.get('YMY_TAKE') and k not in os.environ['YMY_TAKE'].split(','):continue
        print(k,flush=True)
        grab(k,from_,to,**s)
        if k in ('triple','side','stone','axis','lodge','mouth','starlight','above','lantern'):
            grab('old/'+k,from_,to,mode='old',**s)
        if k in ('triple','whole','starlight','shore','elevation'):grab('site/'+k,from_,to,mode='site',**s)
    (work/'fixed.json').write_text(json.dumps(fixed,ensure_ascii=False,indent=1),'utf8')
def frameIndex(row):
    main=row['points'];path=row['launch']['run'][:-1]+main+row['landing']['approach'][1:]
    assert len(path)==len(main)+2
    station={tuple(b):title for title,*b in row['stops']}
    station[tuple(path[0])]='放船'
    station[tuple(path[-1])]='靠岸'
    p=np.array(path,float);d=np.diff(p,axis=0);L=np.linalg.norm(d,axis=1);m=np.r_[0.,np.cumsum(L)]
    assert min(L)>1
    def unit(v):return v/np.linalg.norm(v)
    rows=[]
    for j,a in enumerate(p):
        k=min(j,len(d)-1)
        count=math.ceil(L[k]/(1.65 if (a[0]<=2928 or abs(a[0]-2993)<14 or a[2]>586)else 3.5))if k==j else 1
        v=unit(d[k])
        reverse=k-1 in row['turn']
        for i in range(count):
            t=i/count
            eye=a+t*d[k]+np.array([0,1.24,0])
            look=-v if reverse else v
            # 大转弯先略朝下一段看。折返点处保持目光朝洞内。
            if not reverse and k not in row['turn'] and k+1<len(d) and (1-t)*L[k]<2.35:
                g=.42*max(0,1-(1-t)*L[k]/2.35)
                look=unit((1-g)*look+g*unit(d[k+1]))
            if j==len(p)-1:look=unit(np.array(row['landing']['feet'])+[.5,-1,.5]-p[j])
            title=station.pop(tuple(path[j]),None)if i==0 else None
            focus=eye+13*look
            if j==0 or j==len(p)-1:focus[1]-=1.5
            elif a[0]<2896 and abs(a[2]-506)>3:focus[1]+=1.4
            else:focus[1]+=.20
            def angle(vec):return round(math.degrees(math.atan2(vec[0],-vec[2]))%360,2)
            rows.append(dict(eye=shorten(eye),aim=shorten(focus),seg=j,progress=round(m[j]+t*L[k],4),move=angle(v),look=angle(look),label=title,back=reverse,turn=(i==0 and j-1 in row['turn']),gap=round((1-t)*L[k],3)if k==j else 0))
    assert len([q for q in rows if q['turn']])==len(row['turn'])
    assert len([q for q in rows if q['label']])==len(row['stops'])+2
    assert not station
    return rows
def sailing(which):
    plan=json.loads((work/'water.json').read_text('utf8'))
    groups=[frameIndex(t)for t in plan['tracks']]
    for key,entries in zip(('a','b','c'),groups):
        print(key,len(entries))
        for i,p in enumerate(entries):
            check()
            f=key+'/'+str(i).zfill(3)
            p['file']=f+'.webp'
            if i%10==0:print(which,key,i,len(entries),flush=True)
            for mode in which:
                if mode not in ('day','night'):raise ValueError(mode)
                grab(mode+'/'+f,p['eye'],p['aim'],w=1080,h=650,ss=1,radius=135,night=.79 if mode=='night'else 0.,fov=89)
    (work/'glides.json').write_text(json.dumps(groups,ensure_ascii=False,separators=(',',':')),'utf8')
if __name__=='__main__':
    check()
    assets.mkdir(exist_ok=True,parents=True)
    which=sys.argv[1:]or['fixed','day','night']
    if 'fixed' in which:
        portraits()
        which.remove('fixed')
    if which:sailing(which)
