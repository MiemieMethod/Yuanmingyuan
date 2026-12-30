"""三潭印月三座。用绢本同页三条轮廓放样，配合文字所记高度和样式房所见三处中心。"""
import math,json,sys,struct,hashlib,uuid
import numpy as np
from moonbase import towers,work,name,CACHE,ROOT,check
from anvil import WORLD
import shipdetail as ship
from collections import Counter
total=4.8
model=CACHE/'tablets'/'moons.json'
lattice=CACHE/'tablets'/'moon-lattice.tsv'
folder=CACHE.parent/('edition'+CACHE.name[5:])/WORLD
palette={'p':['polished_diorite','c4beb2'],'s':['smooth_stone','aaa9a2'],'w':['smooth_quartz','dfd8c8'],'b':['calcite','ddd9ca'],'m':['polished_andesite','8f938e']}
tags=['半浸鼓座','座上束腰','下轮盘','收分塔颈','上轮盘','顶托','顶珠']
# 三个塔影仅按画面自左至右编号，各段手量 [左,右,下,上]。不把画中的次序硬指为哪一座遗存。
dims=[
 [[179,278,327,309],[203,253,309,292],[198,255,292,273],[213,240,273,241],[205,245,241,226],[206,239,226,197],[214,231,206,189]],
 [[282,392,383,359],[306,365,359,339],[304,366,339,314],[320,347,314,282],[310,354,282,266],[313,351,266,237],[322,342,248,230]],
 [[465,579,277,256],[486,554,256,237],[485,549,237,207],[503,531,207,170],[497,536,170,155],[498,534,155,122],[506,527,133,114]]
]
origins=[[x+.5,66.,z+.5]for x,z in towers]
def uid(i):return uuid.uuid5(ship.origin,'ymy1860/santan/stone/%04d'%i)
def shorten(a):return [round(float(x),8)for x in a]
def plan():
    H=np.array([d[0][2]-d[-1][3]for d in dims])
    full=np.array([d[0][2]for d in dims])
    tab=np.array(dims)
    lower=np.median((full[:,None]-tab[:,:,2])*153/H[:,None],axis=0)
    upper=np.median((full[:,None]-tab[:,:,3])*153/H[:,None],axis=0)
    widths=np.median((tab[:,:,1]-tab[:,:,0])*153/H[:,None],axis=0)
    sizes=np.round(np.array([lower,upper,widths]).T,3)
    # 腰、颈和两个出檐轮盘的交接高度来自三幅投影的中位比例。圆角与板缝细分按画意补形。
    data=[]
    def put(g,m,lo,hi,diameter,div=6,offset=0):
        assert hi>lo and diameter>1
        r=.5*diameter
        # 相互咬合的纵长石条构成正多边形。每层高度在石条间错开，压入相邻层，避开共面。
        scale=total/153
        side=math.pi/(2*div)
        for j in range(div):
            twist=math.pi*(j+offset)/div
            q=[0.,math.sin(twist*.5),0.,math.cos(twist*.5)]
            trim=.035*((j*5)%div)
            ylo=(lo-.274+trim)*scale if lo>0 else lo*scale
            yhi=(hi+.274-trim)*scale if hi<153 else total-.012*trim
            size=np.array([2*r*math.cos(side)*scale,yhi-ylo,2*r*math.sin(side)*scale])
            pos=np.array([0.,(ylo+yhi)*.5,0.])-ship.matrix(q)@(size*.5)
            assert yhi>ylo
            data.append([g,m,shorten(pos),shorten(size),shorten(q)])
    def profile(g,courses,div):
        a,b,d=sizes[g]
        prev=0.
        for e,r,m in courses:
            put(g,m,a+(b-a)*prev,a+(b-a)*e,d*r,div)
            prev=e
        assert prev==1.
    # 隐入水中的底身向上凸起，露出鼓肩。水下基脚仍是原方块。
    put(0,'m',-12.5,1.5,widths[0],8)
    profile(0,[(.20,.997,'p'),(.34,.970,'p'),(.48,.929,'p'),(.61,.875,'p'),(.73,.813,'p'),(.84,.746,'p'),(.93,.668,'p'),(1.,.580,'p')],8)
    profile(1,[(.14,1,'s'),(.38,.987,'p'),(.46,.90,'s'),(.56,.57,'p'),(.88,.442,'s'),(1.,.58,'p')],6)
    profile(2,[(.08,.62,'s'),(.23,.785,'p'),(.32,.82,'s'),(.42,.923,'p'),(.64,1.,'w'),(.71,1.,'s'),(.79,.823,'s'),(.93,.704,'p'),(1.,.64,'w')],6)
    profile(3,[(.10,1.14,'s'),(.24,1.08,'p'),(.48,1.04,'p'),(.72,1.0,'p'),(.93,.959,'p'),(1.,1.08,'s')],6)
    profile(4,[(.12,.875,'s'),(.44,1.,'w'),(.57,1.,'p'),(.69,.835,'s'),(.86,.728,'p'),(1.,.62,'p')],6)
    # 托珠的弧边据绢本，留出一圈内凹。托与珠之间在轴心承接。
    a,b,d=sizes[5]
    prev=0.
    for e,r,m in [(.107,.48,'s'),(.345,.339,'p'),(.417,.426,'s'),(.475,.622,'w'),(.558,.777,'p'),(.65,.888,'p')]:
        put(5,m,a+(b-a)*prev,a+(b-a)*e,d*r,6);prev=e
    def rim(low,high,ri,ro,m):
        n=12
        for j in range(n):
            v=j*math.tau/n;u=np.array([math.cos(v),0,-math.sin(v)])
            q=[0.,math.sin(.5*v),0.,math.cos(.5*v)]
            scale=total/153
            size=np.array([(ro-ri)*scale,(high-low+.13-.094*(j%2))*scale,2*ro*math.tan(math.pi/n)*scale])
            c=(ri+ro)*.5*scale*u+[0,(high+low)*.5*scale,0]
            pos=c-ship.matrix(q)@(.5*size)
            data.append([5,m,shorten(pos),shorten(size),shorten(q)])
    for bot,top,ri,ro,m in [(.61,.75,.31,.452,'p'),(.74,.91,.37,.488,'w'),(.90,1.,.426,.493,'s')]:
        rim(a+(b-a)*bot,a+(b-a)*top,ri*d,ro*d,m)
    # 珠下小段入托，两旁留白。
    profile(6,[(.16,.715,'p'),(.26,.9,'p'),(.38,.968,'b'),(.61,1.,'b'),(.74,.92,'b'),(.84,.819,'b'),(.93,.657,'b'),(1.,.398,'b')],6)
    meta={'origin':[12310,8235,830,505],'points':dims,'normal':sizes.tolist(),'heights':H.tolist(),'widths':widths.tolist(),'level':66,'height':total}
    return data,meta
def repeat():
    seq,meta=plan()
    rows=[[k,*row]for k in range(3)for row in seq]
    return dict(anchors=origins,colors=palette,rows=rows,layers=tags,names=name,source=meta)
def landmarks(g):
    lines=[]
    for i,(k,a,m,p,s,q)in enumerate(g['rows']):
        v=ship.corner(p,s,q)
        lines.append(' '.join([str(uid(i)),'minecraft:'+palette[m][0],*[str(z)for z in origins[k]],'0',*(f'{t:.8f}'for t in v.ravel())]))
    return '\n'.join(lines)+'\n'
def save():
    check()
    work.mkdir(exist_ok=True,parents=True)
    g=repeat()
    model.write_text(json.dumps(g,ensure_ascii=False,separators=(',',':')),'utf8')
    lattice.write_text(landmarks(g),'ascii',newline='\n')
    pts=np.vstack([ship.corner(p,s,q)for k,a,m,p,s,q in g['rows']if k==0])
    assert abs(pts[:,1].max()-4.8)<.00001 and np.hypot(pts[:,0],pts[:,2]).max()<1.78
    print('PASS Moon geometry',len(g['rows']),g['source']['normal'],Counter(a for k,a,*tail in g['rows']))
if __name__=='__main__':save()
