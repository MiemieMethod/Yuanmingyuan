"""养雀笼双扇铁花门。以资料200文件页10的局部作二维放样，再沿真实门轴装配。"""
from math import pi,atan2,cos,sin,hypot
import uuid,hashlib,json,struct,io,zlib,sys,os
from pathlib import Path
import numpy as np
import nbtlib as nb
from nbtlib import IntArray,Double,Float,Byte,String as S,List as L,Compound as C
from stage import CACHE,ROOT
from compose import check
from anvil import WORLD
from boards import entity_volume
from collections import Counter
import shipdetail as ship
n=CACHE.name.removeprefix('stage')
work=ROOT/'tmp'/('audit'+n)/'aviary'
work.mkdir(exist_ok=True,parents=True)
world=ROOT/'tmp'/('edition'+n)/WORLD
model=CACHE/'tablets'/'iron.json'
proof=CACHE/'tablets'/'gate-lattice.tsv'
sector='entities/r.7.1.mca'
chunk=(224,40)
palette={'w':('polished_blackstone','39323a'),'f':('netherite_block','494349'),
         'i':('polished_deepslate','515356'),'o':('waxed_exposed_cut_copper','a56d51'),
         'g':('waxed_weathered_cut_copper','6e8b7c'),'l':('chiseled_deepslate','434249'),'p':('smooth_sandstone','dfce9e'),'b':('cut_sandstone','d1b789'),'q':('smooth_quartz','efe6e2')}
layers=['框梃与额带','角花与挂环','双侧缠枝','敞口花瓶','瓶内花枝','下心双卷','尖叶与底花','门轴与执手','券内门框与铰座']
anchors=[[3590.68,69.,646.06],[3590.68,69.,650.94],[3590.68,69.,648.50]]
def serial(j):return uuid.uuid5(ship.origin,'ymy1860/aviary/gate/iron/%04d'%j)
def rnd(v):return [round(float(x),7)for x in v]
def design():
    rows=[]
    # 图上左扇自外梃到中心。横坐标按半扇有效宽、纵坐标按上下口归一。
    for side,d in enumerate([1,-1]):
        def uv(x,y,back=0):return np.array([back,.107+(613-y)*7.786/571,d*(.014+(x-23)*2.3590/171)])
        def tube(a,b,r=3.25,m='w',deep=.058,extra=.0):
            qa,qb=uv(*a,extra),uv(*b,extra)
            v=qb-qa
            h=hypot(v[1],v[2])
            assert h>.003
            # 局部 Y 轴沿线，X 轴垂直门面。构件端头相接，避免折点漏光。
            angle=.5*atan2(v[2],v[1]);q=[sin(angle),0,0,cos(angle)]
            width=r*.01372
            size=np.array([deep,h+min(width*.53,.032),width])
            p=(qa+qb)*.5-ship.matrix(q)@(size*.5)
            rows.append([side,group,m,rnd(p),rnd(size),rnd(q)])
        def wire(seq,r=3.25,m='w',deep=.058,extra=.0):
            for a,b in zip(seq,seq[1:]):tube(a,b,r,m,deep,extra)
        def rail(x,y,X,Y,r=3.25,m='w',deep=.058,extra=.0):tube((x,y),(X,Y),r,m,deep,extra)
        def motifs(seq,r=3.25,m='w',deep=.058,extra=.0,axis=107.):
            for sign in [1,-1]:wire([(axis+sign*x,y)for x,y in seq],r,m,deep,extra)
        def box(x,y,w,h,m='f',deep=.097,extra=0.):
            s=np.array([deep,h*.01362,w*.01372])
            rows.append([side,group,m,rnd(uv(x,y,extra)-s*.5),rnd(s),[0.,0.,0.,1.]])
        group=0
        for x in [23,194]:box(x,327.5,6.6,577,'f',.134)
        for x in [49,166]:box(x,326,3.4,564,'i',.081)
        for y,r in [(42,6.5),(66,3.2),(347,4),(377,6.7),(405,4),(581,3.4),(613,6.6)]:
            box(108.5,y,171,r,'f'if r>4 else'i',.115 if r>4 else .083)
        for y in [85,324,554]:box(107.5,y,116,3.4,'f',.075)
        for x in [78,137]:box(x,201,2.4,226,'i',.033,-.022)
        group=1
        for x in [36,181]:
            for y in [54,361,392,596]:
                rail(x-10,y-9,x+10,y+9,3.35,'i',.055)
                rail(x-10,y+9,x+10,y-9,3.35,'i',.055)
                box(x,y,5.5,5.5,'o',.087)
        for y in [55,391,596]:
            motifs([(1,y),(13,y-9),(27,y-6),(28,y+2),(22,y+7),(12,y+6),(1,y)],2.8,'i',.049)
            box(107,y,6,6,'o',.093)
        motifs([(24,347),(22,357),(29,369),(39,373)],3.1,'i')
        motifs([(0,355),(10,358),(15,364),(6,369),(0,366)],3.0,'w')
        # 三道窄箍固定带心那一对卷花，挂花沿横带两侧接梃。
        for y,Y in [(347,356),(375,405),(581,613)]:rail(107,y,107,Y,2.65,'i',.040,-.018)
        group=2
        for x in [35.5,180.5]:
            for y in [124,280,488]:
                for sy in [-1,1]:
                    pts=[(0,-45),(0,-33),(-8,-29),(-8,-19),(0,-3),(8,-19),(8,-29),(0,-33)]
                    wire([(x+a,y+sy*b)for a,b in pts],2.75,'i',.05)
                box(x,y,7,7,'o',.089)
            for y,Y in [(66,82),(167,237),(323,347),(405,445),(531,581)]:
                rail(x,y,x,Y,3,'w')
            wire([(x,190),(x-6,200),(x,209),(x+6,200),(x,190)],3,'i')
        group=3
        motifs([(0,220),(21,221),(30,230),(31,240),(28,254),(18,276),(13,284),(12,302),(17,315),(24,321)],4.1,'w',.071)
        motifs([(0,232),(4,226),(10,228),(16,240),(15,254),(8,282)],3.3,'f',.065,.005)
        motifs([(4,301),(5,312),(10,320)],3.55,'f')
        motifs([(19,220),(23,214),(34,211),(40,216),(42,229),(38,244),(39,256),(47,261),(52,257),(51,249)],3.7,'i',.06,.011)
        motifs([(24,222),(38,228),(42,225)],3.3,'f')
        for y,w,h in [(185,54,4),(220,48,5),(285,31,4),(299,30,4),(322,47,4)]:
            box(107,y,w,h,'o'if y in (185,299)else'f',.089)
        motifs([(23,187),(19,199),(20,211),(24,218)],3.6,'f')
        rail(107,186,107,218,3.2,'i')
        group=4
        rail(107,89,107,183,3.0,'i')
        for y,b in [(93,10),(112,16),(135,21),(169,21)]:
            motifs([(0,y+7),(b*.65,y-1),(b,y-2),(b*.75,y+4),(0,y+7)],2.5,'i',.052,.014)
        motifs([(0,181),(12,160),(23,153),(18,170),(0,181)],3.0,'f')
        for y in [92,142,180]:box(107,y,5.5,5.5,'o',.084,.012)
        motifs([(46,128),(41,122),(43,112),(51,103),(50,93),(40,93),(35,99),(36,108)],2.9,'w')
        motifs([(58,94),(51,103)],2.95,'i')
        group=5
        motifs([(0,414),(15,412),(33,412),(46,417),(53,431),(53,448),(45,463),(26,478),(17,496),(15,514),(21,522),(28,518),(31,509),(26,505)],4.1,'w',.073)
        motifs([(41,418),(32,424),(27,438),(29,451),(35,457),(42,455),(41,449)],3.45,'i',.062,.01)
        motifs([(24,524),(31,516),(36,501),(47,493),(52,497),(52,504),(46,506)],3.6,'f')
        motifs([(0,538),(3,528),(9,523),(15,528),(15,538),(9,544),(3,542),(0,538)],3.6,'f')
        group=6
        motifs([(0,412),(13,429),(22,449),(18,462),(0,488)],3.55,'f')
        motifs([(0,416),(4,437),(13,464),(8,468),(0,468)],2.7,'i')
        rail(107,488,107,554,3.8,'f')
        motifs([(0,552),(6,562),(13,563),(17,569),(13,575),(7,572),(8,568)],3.0,'i')
        for y in [415,488,540,562]:box(107,y,6,6,'o',.099,.006)
        group=7
        for y in [75,240,430,589]:
            box(23,y,15.5,17,'l',.181)
            box(22,y-6,12,2.7,'o',.19)
            box(22,y+6,12,2.7,'o',.19)
            # 嵌入外侧门框的榫片，圆柱尺寸据开合净空推拟。
        for a in [-1,1]:
            for y in [360,391]:box(183,y,5,6,'o',.113,a*.082)
            box(183,375.5,3.2,34,'g',.041,a*.136)
    # 石质门框固定不转。框后为两面券石，外侧与既有石壁相接。
    def jamb(x,y,z,w,h,k,m):
        s=np.array([w,h,k]);p=np.array([x,y,z])-s*.5
        rows.append([2,8,m,rnd(p),rnd(s),[0.,0.,0.,1.]])
    for d in [-1,1]:
        for h,y,m in [(.4,.2,'b'),(.12,.46,'q'),(6.96,4.,'p'),(.12,7.54,'q'),(.4,7.8,'b')]:
            jamb(-.19,y,3.07*d,.89,h,.86,m)
        for z in [2.69,3.375]:
            jamb(.264,4,z*d,.088,6.96,.09,'q')
        jamb(.255,4,3.04*d,.045,6.82,.45,'b')
        jamb(.284,4,3.04*d,.03,6.55,.349,'p')
        jamb(-.14,4,2.62*d,.465,7.99,.073,'f')
        for y in [75,240,430,589]:
            level=.107+(613-y)*7.786/571
            jamb(0,level,2.650*d,.16,.236,.104,'f')
            jamb(.038,level,2.651*d,.137,.068,.088,'o')
            # 合页轴芯穿入转套，靠石一侧不侵入活动花叶。
            jamb(0,level,2.563*d,.056,.079,.090,'w')
    return rows
def yrot(deg):
    a=deg*pi/180
    return np.array([[cos(a),0.,-sin(a)],[0.,1.,0.],[sin(a),0.,cos(a)]])
def yaw(side,angle=90):return angle*(1 if side==0 else -1) if side!=2 else 0
def corners(rows,angle):
    allpts=[[],[]]
    for side,g,m,p,s,q in rows:
        pts=ship.corner(p,s,q)
        if side==2:continue
        allpts[side].append(pts@yrot(yaw(side,angle)).T+anchors[side])
    return np.array(allpts)
def swept(rows):
    clouds=[[],[]]
    for side,g,m,p,s,q in rows:
        if side==2:continue
        clouds[side].extend(ship.corner(p,s,q))
    clouds=np.asarray(clouds)
    assert len(rows)<1500 and np.isfinite(clouds).all()
    poses=[]
    # 对刚体逐角扫描，补上角采样的弦高上界。门心结合缝在两扇相对角速度下最窄。
    margin=np.hypot(clouds[:,:,0],clouds[:,:,2]).max()*(1.-cos(pi/1440))
    for angle in np.arange(0.,90.01,.25):
        positions=np.array([p@yrot(yaw(j,angle)).T+anchors[j]for j,p in enumerate(clouds)])
        lo=positions.min(axis=(0,1));hi=positions.max(axis=(0,1))
        gap=float(positions[1,:,2].min()-positions[0,:,2].max())
        assert np.min(lo-[3588,69,645])>margin and np.min([3591,77,652]-hi)>margin,(angle,lo,hi)
        assert gap>2*margin,(angle,gap)
        poses.append([float(angle),*rnd(lo),*rnd(hi),round(gap,6)])
    result=dict(samples=len(poses),parts=len(rows),error=float(margin),worst=min(p[-1]for p in poses),closed=poses[0],opened=poses[-1],poses=poses)
    (work/'转动净空.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),'utf8')
    return result
def output(rows):
    info=dict(anchors=anchors,colors=palette,layers=layers,rows=rows)
    model.write_text(json.dumps(info,ensure_ascii=False,separators=(',',':')),'utf8')
    d=swept(rows)
    print('PASS Iron geometry',len(rows),d['samples'],d['closed'],d['opened'],'min seam',d['worst'],Counter(g for side,g,*_ in rows))
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='plan':
    check();output(design())
