"""原书墨线闭合测试。所有坐标按影印本的嵌入图。"""
from mazepath import *
import cv2,numpy as np
from rotundabase import raw
from PIL import Image
from blockstates import NAME
import view
cv2.setNumThreads(3)
out=work/'paper'
out.mkdir(exist_ok=True)
orig=np.asarray(raw(3,131))
assert orig.shape==(3296,2640,3)
gray=cv2.cvtColor(orig,cv2.COLOR_RGB2GRAY)
trials=get(work/'graph.json')['tests']
def pos(x,z):
 return round((1275+x*14.58)/3),round((516+z*14.56)/3)
def assess(th=205,expand=2,save=False):
 # Erase golden tags and handwriting shadows, decimate the thinnest surviving ink by min-pooling.
 raw=(((gray[:3294,:]<th)&((orig[:3294,:,0].astype('i4')-orig[:3294,:,2])<78))).astype('u1')
 mask=raw.reshape(1098,3,880,3).max((1,3))
 mask=cv2.dilate(mask,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*expand+1,)*2))
 for x,z,w,v in [(-4,-2,4,-2),(-59,105,-58,114),(59,104,59,115),(-5,177,5,177),(-58,170,-58,177),(-58,177,-45,177)]:
    cv2.line(mask,pos(x,z),pos(w,v),1,5)
 # isolate building footprints, keep the approach to the front stair as pavilion-side goal
 cv2.circle(mask,pos(0,110),54,1,-1)
 cv2.rectangle(mask,pos(-2,120),pos(2,124),1,-1)
 cv2.rectangle(mask,pos(-12,5),pos(12,25),1,-1)
 cv2.rectangle(mask,pos(-16,11),pos(16,27),1,-1)
 cv2.ellipse(mask,pos(0,50),(33,16),0,0,360,1,-1)
 gates=dict(S=(0,168),N=(0,2),W=(-53,109),E=(53,110),C=(0,126),outer=(-61,108))
 def node(mat,k):
    x,z=pos(*k)
    return mat[z,x]
 full=cv2.connectedComponents(1-mask,connectivity=4)[1]
 right=node(full,gates['C'])
 printed=[(k,int(node(full,p)))for k,p in gates.items()]
 if save:
    col=np.where(mask[:,:,None]>0,[47,38,25],np.where((full==right)[:,:,None],[255,247,205],[167,180,178])).astype('u1')
    for i,r in enumerate(trials):
        x,z=pos(r['probe'][0]-3500,r['probe'][2]-368)
        cv2.circle(col,(x,z),3,[0,150,102] if r['links'] else [182,24,10],-1)
        cv2.putText(col,str(i+1),(x+4,z+1),cv2.FONT_HERSHEY_SIMPLEX,.3,[75,82,61],1)
    Image.fromarray(col[114:1060,111:742]).save(out/'source.webp',lossless=True)
 actual=[]
 for i,r in enumerate(trials):
    x,y,z=r['probe']
    a,c,h,l=r['cut']
    q=mask.copy()
    cv2.line(q,pos(a-3500,c-368),pos(h-3500,l-368),1,3)
    count,comp,stats,_=cv2.connectedComponentsWithStats(1-q,connectivity=4)
    code=node(comp,(x-3500,z-368))
    status='hit' if not code else ''.join(k for k,p in gates.items() if node(comp,p)==code)
    actual.append({'name':r['name'],'found':status,'match':r['links']==status})
 print(th,expand,printed,'exceptions',[(i+1,u['found'])for i,u in enumerate(actual)if not u['match']])
 if save:(out/'source.json').write_text(json.dumps(actual,ensure_ascii=False,indent=1),encoding='utf8')
 return actual
def images():
    check()
    refs={}
    for n,p,crops in [
      (3,131,[('sample',0,0,2640,3296),('circle',904,1374,735,1255),('poolplan',927,998,722,519),('northplan',910,396,733,512)]),
      (5,255,[('trial221',198,22,675,960)]),
      (200,8,[('copper',3170,1350,1600,1900),('seat',3700,2750,600,332),('railarch',3680,2150,640,605),
        ('crest',3530,1380,910,780),('southern',2820,3070,2230,1200),('stair',3310,2610,1340,590),('full',0,0,8000,4766)]),
      (200,7,[('back',2975,2330,2050,1800)]),
      (159,0,[('proof',3148,2240,500,281)])]:
        check()
        im=raw(n,p)
        for name,x,y,w,h in crops:
            assert x+w<=im.width and y+h<=im.height
            picture=im.crop((x,y,x+w,y+h))
            filename=out/(name+'.webp')
            if name=='full':picture.thumbnail((3100,2340))
            picture.save(filename,quality=95,method=4)
            refs[name]=dict(number=n,page=p,fromBox=[x,y,w,h],raster=im.size,pixels=picture.size,hash=digest(filename.read_bytes()))
    dump(work/'details.json',refs)
    v=Volume(3429,62,314,3572,107,575)
    g=v.grid
    fill=np.array([name not in ('air','cave_air','barrier','void_air','light','structure_void','grass','tall_grass')and not name.endswith('leaves')for name in NAME])
    top=106-fill[g[:,::-1,:]].argmax(1)
    z,x=np.indices(top.shape)
    foreground=g[z,top-62,x]
    pal=view.geometry(np.unique(foreground))[0]
    color=pal[foreground,:3].astype(float)
    wall=top>=70
    base=np.where((top<68)[:,:,None],np.array([141,185,177]),np.array([240,236,207])).astype(float)
    base[wall]=color[wall]*.57+np.array([44,68,55])*.43
    base[(top==70)|(top==71)]=np.array([97,118,99])
    dz,dx=np.gradient(top.astype(float))
    base*=np.clip((1+.085*dx+.095*dz),.79,1.06)[:,:,None]
    Image.fromarray(np.clip(base,0,255).astype('uint8')).save(out/'plan.webp',lossless=True)
    print('PASS Maze sources',len(refs))
if __name__=='__main__':
    for k in [207,210,214,219]:
        assert all(r['match']for r in assess(k,2,k==210))
    images()
