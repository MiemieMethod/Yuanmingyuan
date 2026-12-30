"""十二席近观。在 Java 成品的实体台沿上逐个验证支承、玩家尺寸与近景视线。"""
from zodiacfit import *
from volume import folder

def stations(g,vol):
    c,h,r=boxed([t for t in g['rows']if t[1]!=10])
    n=len(c);m=len(g['rows'])
    solids(c,h,r,vol)
    c,h,r=map(np.array,[c,h,r])
    ext=(np.abs(r)*h[:,:,None]).sum(1)
    out=[]
    for k,feat in enumerate(g['figures']):
        p=v(origins[k])
        t=1 if k%2 else -1
        foot=p+[-1.92,-.5,.61*t]
        eye=foot+oy*1.62
        aim=p+oy*(1.785+(feat['height']-.7)*.377)
        towards=unit(aim-eye)
        yaw=round(math.degrees(math.atan2(-towards[0],towards[2])),2)
        pitch=round(-math.degrees(math.asin(towards[1])),2)
        lo=foot-[.301,0,.301];hi=foot+[.301,1.803,.301]
        inside=np.flatnonzero(np.all((c+ext>=lo)&(c-ext<=hi),axis=1))
        gap=diffs(inside,np.full(len(inside),len(c)),np.vstack([c,(lo+hi)*.5]),np.vstack([h,(hi-lo)*.5]),np.concatenate([r,I[None,:,:]]))
        overlaps=[int(i)for i,u in zip(inside,gap) if u<-.00002]
        assert not overlaps,(k,overlaps)
        for x in (lo[0],hi[0]):
            for z in (lo[2],hi[2]):
                assert 'smooth_quartz_slab[type=bottom' in string(vol.val(int(x),71,int(z)))
        target=v(feat['mouth'])
        # 视线穿过空气，终点只允许同座的头面细节。
        active=np.flatnonzero(np.all((c+ext>=np.minimum(eye,target))&(c-ext<=np.maximum(eye,target)),axis=1))
        near=(c[active]-eye)[:,None,:]-np.linspace(0,.94,96)[None,:,None]*(target-eye)
        gaps=np.maximum(0,np.abs(near@r[active].transpose(0,2,1))-h[active,None,:])
        clear=np.linalg.norm(gaps,axis=2).min()
        dims=feat['measuredCm']
        print(k,foot,yaw,pitch,'eye clearance',round(float(clear),4))
        assert clear>0
        out.append(dict(k=k,seat=animals[k]['name'],foot=tidy(foot),eye=tidy(eye),aim=tidy(aim),yaw=yaw,pitch=pitch,depth=round(float(clear),6),measured=dims))
    return out
def run():
    g=json.loads(model.read_text('utf8'))
    v=Volume(3861,68,621,3895,79,676)
    views=stations(g,v)
    keep(directory/'stations.json',views)
    if 'paint'in sys.argv:
        from zodiacviews import draw
        for q in views:draw('p%d'%q['k'],q['eye'],q['aim'],96.5,(976,610),1,80)
if __name__=='__main__':run()
