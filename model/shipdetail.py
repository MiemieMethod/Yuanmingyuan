"""福海小舟。以展示实体补三段浅拱、窗下花栏、舷线及盖板小五金，底模见 yuebo.py。"""
import json,sys,hashlib,uuid,struct,io,zlib,zipfile
from pathlib import Path
import numpy as np
import nbtlib as nb
from nbtlib import Byte,Int,IntArray,Double,Float,Compound as C,List as L,String as S
from math import atan2,cos,sin,pi,hypot,sqrt
from collections import Counter
from stage import ROOT,CACHE
from compose import check
from anvil import WORLD
from boards import entity_volume
n=CACHE.name.removeprefix('stage')
tmp=ROOT/'tmp'
world=tmp/('edition'+n)/WORLD
debug=tmp/('audit'+n)/'ship'
debug.mkdir(parents=True,exist_ok=True)
proof=CACHE/'tablets'/'boat-lattice.tsv'
FILENAME='entities/r.5.2.mca'
ANCHOR=np.array([2744.,66.,1381.5])
shipchunk=(171,86)
origin=uuid.UUID('fc8f81e8-20a8-40a4-851e-3b945fe5165b')
marker='ymy_fuhai_canopy_01a2a8aa'
colors={'o':('stripped_dark_oak_wood','432827'),'c':('dark_oak_planks','553922'),
        'r':('stripped_mangrove_wood','87392d'),'v':('red_terracotta','a14e38'),
        'm':('brown_terracotta','6f4235'),'p':('smooth_sandstone','ddca98'),
        'f':('birch_planks','cab37e'),'b':('black_terracotta','2a1b1e'),
        'g':('raw_gold_block','c59a46'),'h':('exposed_cut_copper','925d42'),
        'i':('polished_deepslate','47444a'),'l':('stripped_spruce_wood','946341')}
pieces=[]
groups=['三道浅拱','舱檐与柱脚','舷窗与花栏','舷口与艄线','舱前后盖板','中舵与舵柄']
def matrix(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def put(m,c,s,q=(0,0,0,1)):
    assert m in colors and min(s)>0 and abs(np.linalg.norm(q)-1)<1.e-7
    R=matrix(q)
    a=np.array(c)-R@(np.array(s)*.5)
    ar=lambda v:[round(float(x),7) for x in v]
    pieces.append([g,m,ar(a),ar(s),ar(q)])
def block(m,x,y,z,w,h,d):put(m,(x,y,z),(w,h,d))
def rail(m,p,t,width,depth=None):
    # 沿船侧立面支杆，厚度在Z上。可作斜材。
    a,b=np.array(p),np.array(t)
    v=b-a
    assert v[2]==0
    t=atan2(v[1],v[0])*.5
    put(m,(a+b)*.5,[np.linalg.norm(v)+.012,width,depth or width],[0,0,sin(t),cos(t)])
def edge(m,x,z,X,Z,y,w,h):
    a=atan2(z-Z,X-x)*.5
    put(m,((x+X)/2,y,(z+Z)/2),(hypot(X-x,Z-z)+.01,h,w),(0,sin(a),0,cos(a)))
def design():
    global g
    pieces.clear()
    g=0
    # 北侧立面，东首在左。船样三窗之上的每一弧用六段弦作近似。
    for u,v,rise in [(-2.5,.5,.555),(.5,3.5,.545),(3.5,5.5,.433)]:
        def at(t):return u+(v-u)*t,4.276+rise*(1-(2*t-1)**2)
        for k in range(6):
            x,y=at(k/6);X,Y=at((k+1)/6)
            rail('p',[x,y,0],[X,Y,0],.124,3.33)
            for side in (-1,1):
                z=side*1.684
                rail('o',[x,y-.012,z],[X,Y-.012,z],.118,.084)
    # 遮侧缝。折起拱，体块在拱下，檐口与弦边不留悬空片。
    for u,v in [(-2.5,.5),(.5,3.5),(3.5,5.5)]:
        block('f',(u+v)/2,4.337,0,v-u-.62,.16,3.27)
        block('p',(u+v)/2,4.501,0,v-u-1.12,.196,3.275)
        if v-u>=3:block('p',(u+v)/2,4.62,0,1.1,.116,3.28)
        # 在每段弧篷的两肩补齐浅色吊板，避免侧面望穿折弦下的三角隙。
        for side in (-1,1):
            for k in range(3):
                h=(.41 if v-u<3 else .531)*(1-(2*(k+.18)/6-1)**2)
                w=(v-u)/6
                block('p',(u+v)/2+side*(2.5-k)*w,4.241+h/2,0,w+.008,.038+h,3.28)
    g=1
    block('c',1.5,4.195,0,9.36,.147,3.45)
    block('v',1.5,4.104,0,9.30,.074,3.56)
    block('o',1.5,4.015,0,9.18,.116,3.47)
    block('r',1.5,3.909,0,9.126,.145,3.37)
    for side in (-1,1):
        for x in (-2.5,.5,3.5,5.5):
            block('c',x,2.40,side*1.539,.134,2.89,.122)
            block('o',x,1.027,side*1.55,.24,.168,.153)
            block('v',x,3.793,side*1.554,.239,.116,.136)
        block('m',1.5,.967,side*1.51,9.08,.172,.16)
        block('o',1.5,1.714,side*1.538,9.05,.115,.136)
        block('g',1.5,1.79,side*1.579,9.02,.032,.043)
    g=2
    for side in (-1,1):
        z=1.548*side
        for a,b,num in [(-2.5,.5,4),(.5,3.5,4),(3.5,5.5,3)]:
            # 两长一短的窗框。前舱以一窄窗收头。
            length=b-a-.72
            # 原图亮窗上下均有实木衬边，细框外收入实墙。
            block('r',(a+b)/2,3.733,z,length+.11,.245,.087)
            block('c',(a+b)/2,1.89,z,length+.11,.135,.08)
            for y in (1.984,3.589):
                block('o',(a+b)/2,y,z,length,.079,.085)
                block('r',(a+b)/2,y+(2.8-y)*.075,z,length-.13,.045,.065)
            for x in (a+.36,b-.36):
                block('o',x,2.785,z,.084,1.69,.093)
            step=(b-a-.10)/num
            for i in range(num):
                x=a+.05+step*i
                rail('l',[x,1.084,z],[x+step,1.649,z],.077,.078)
                rail('l',[x,1.649,z],[x+step,1.084,z],.077,.074)
                block('g',x+step*.5,1.365,side*1.60,.127,.123,.064)
    g=3
    # 立面只有一根舷线向尾高起。内外材作斜接，侧缘不过分加宽。
    for side in (-1,1):
        z=2.505*side
        block('o',0,.857,z,14.07,.146,.089)
        block('m',0,.252,z,14.04,.097,.081)
        block('c',0,1.006,2.41*side,14.03,.105,.238)
        # 舷边伸入首尾的收分。用八段逐级收窄的接木封住斜线下方。
        for end,sign,width,r in [(-7,-1,.74,1.71),(7,1,.94,1.515)]:
            for j in range(8):
                h=(j+.5)/8
                dz=(1-h)*width
                block('l',end+sign*h,.509,side*(r+dz/2-.096),.129,1.015,dz+.21)
            edge('c',end,2.43*side,end+sign,r*side,1.070,.164,.175)
            edge('m',end,2.489*side,end+sign,r*side,.255,.109,.101)
        zz=1.701*side
        rail('c',[-7.90,1.078,zz],[-9.6,1.995,zz],.176,.145)
        rail('o',[-9.6,1.995,zz],[-11.08,2.208,zz],.134,.171)
        rail('m',[-11,.776,zz],[-8,.184,zz],.133,.129)
        zz=1.515*side
        rail('c',[7.92,1.085,zz],[9.13,1.32,zz],.115,.127)
        rail('o',[9.13,1.32,zz],[10.99,1.62,zz],.128,.151)
        rail('m',[7.96,.244,zz],[10.99,.585,zz],.120,.093)
    g=4
    # 甲板盖板只占很浅的表面。横板两端都在通道之外，不能碰到入舱人的脚面。
    def handle(x,z):
        for dz in (-.108,.108):
            block('h',x,1.065,z+dz,.035,.088,.040)
        block('i',x,1.116,z,.044,.034,.253)
    for x,w in [(7.69,1.26),(-7.357,1.214),(-6.12,1.214),(-4.882,1.214)]:
        # 后三盖宽度收在后踏两侧木阶之间。净宽一格，两边各让两百分之一。
        wid=.96 if x<0 else 1.32
        block('l',x,1.012,0,w,.033,wid)
        for side in (-1,1):
            block('o',x,1.03,side*(wid/2-.035),w,.023,.042)
            block('m',x+w*.47*side,1.037,0,.037,.018,wid-.082)
        if x< -5 or x>0:
            for side in (-1,1):handle(x,(.39 if x>0 else .276)*side)
        else:handle(x+.403,0.)
    for x in (-4.03,-3.48):
        for side in (-1,1):
            block('l',x,1.017,side*.976,.51,.044,.96)
            handle(x,side*.963)
    g=5
    block('o',-9.993,2.824,0,1.954,.158,.193)
    block('m',-10.50,2.645,0,.277,1.29,.271)
    block('h',-10.50,2.965,0,.313,.087,.307)
    block('h',-10.5,2.12,0,.335,.087,.339)
    block('o',-10.5,3.304,0,.24,.054,.23)
    block('l',-9.039,2.823,0,.846,.131,.186)
    block('o',-13.04,.504,0,2.04,.127,.808)
    # 平舵上缘成浅波，后端收平。上下均贴合水下舵身。
    pts=[(-14,.563),(-13.61,.574),(-13.31,.573),(-13.02,.68),(-12.66,.881),(-12.39,.977),(-12.04,.897)]
    for (x,y),(X,Y) in zip(pts,pts[1:]):
        rail('m',[x,y,0],[X,Y,0],.086,.762)
        for k in range(3):
            height=y+(Y-y)*(k+.5)/3-.512
            block('c',x+(X-x)*(k+.5)/3,.501+height*.5,0,(X-x)/3+.012,height,.734)
    return pieces

def flt(v):return L[Float]([Float(x)for x in v])
def dbl(v):return L[Double]([Double(x)for x in v])
def serial(i):return uuid.uuid5(origin,'ymy1860/fuhai/covered/%03d'%i)
def entity(i,g,m,p,s,q):
    # 全部以同一舱中点为锚，保证跨区块接缝不丢一半舵叶。零宽高沿用原版不设裁剪盒的做法。
    return C(dict(id=S('minecraft:block_display'),UUID=IntArray(list(struct.unpack('>iiii',serial(i).bytes))),
        Tags=L[S]([S(marker),S('ymyship_%03d'%i)]),
        Pos=dbl(ANCHOR),Motion=dbl([0,0,0]),Rotation=flt([0,0]),OnGround=Byte(0),Fire=nb.Short(-1),
        Silent=Byte(1),Invulnerable=Byte(1),NoGravity=Byte(1),billboard=S('fixed'),
        width=Float(0),height=Float(0),shadow_radius=Float(0),shadow_strength=Float(0),view_range=Float(.66),
        block_state=C(dict(Name=S('minecraft:'+colors[m][0]))),
        transformation=C(dict(translation=flt(p),scale=flt(s),left_rotation=flt(q),right_rotation=flt([0,0,0,1])))))
def corner(p,s,q):
    return np.array([np.array(p)+matrix(q)@(np.array(s)*np.array([k&1,(k>>1)&1,(k>>2)&1])) for k in range(8)])
def parse(buff):
    chunks={};sector=set()
    for k in range(1024):
        pos=k*4
        offset=int.from_bytes(buff[pos:pos+3],'big')*4096
        if not offset:continue
        assert offset>=8192 and offset not in sector;sector.add(offset)
        end=offset+4+int.from_bytes(buff[offset:offset+4],'big')
        assert end<=len(buff) and buff[offset+4]==2
        h=io.BytesIO(zlib.decompress(buff[offset+5:end]))
        data=nb.File.parse(h)
        loc=tuple(map(int,data['Position']))
        assert not h.read()and loc==(160+k%32,64+k//32)and int(data['DataVersion'])==3465
        chunks[loc]=list(data['Entities'])
    return chunks
def records(rows):
    values=[]
    for i,(group,m,p,s,q) in enumerate(rows):
        pos=corner(p,s,q)
        assert np.all(pos.min(axis=0)>[-14.22,-.1,-2.7]) and np.all(pos.max(axis=0)<[11.15,5,2.7]),(i,pos)
        # 中心通行净空，自各处脚面上约四分之一格至头顶。
        lo=pos.min(axis=0);hi=pos.max(axis=0)
        if lo[2]<.30 and hi[2]>-.30 and lo[0]<10 and hi[0]>-7:
            assert hi[1]<1.21 and (lo[0]>6.08 or hi[0]<-3.1) or lo[1]>3.65,(i,group,lo,hi)
        values.append(' '.join([str(serial(i)),'minecraft:'+colors[m][0],*[format(v,'.8f')for v in pos.flat]]))
    return '\n'.join(values)+'\n'
def nbtbytes(entity):
    out=io.BytesIO()
    nb.File(entity).write(out)
    return out.getvalue()
def inspect(buf,rows):
    chunks=parse(buf)
    items={};old=set()
    for at,line in chunks.items():
        for e in line:
            key=uuid.UUID(bytes=struct.pack('>iiii',*e['UUID']))
            assert key not in old and key not in items
            if str(e['id'])=='minecraft:item_frame':
                old.add(key);continue
            assert str(e['id'])=='minecraft:block_display'and at==shipchunk
            assert marker in e['Tags']
            items[key]=e
    assert len(items)==len(rows),(len(items),len(rows))
    states=Counter()
    for i,(g,m,p,s,q) in enumerate(rows):
        e=items[serial(i)]
        assert nbtbytes(e)==nbtbytes(entity(i,g,m,p,s,q)),(i,e)
        states[str(e['block_state']['Name'])]+=1
    return dict(displays=len(items),materials=dict(states),frames=len(old),groups=dict(Counter(groups[r[0]]for r in rows)),sha256=hashlib.sha256(buf).hexdigest())
def install(rows):
    check()
    path=world/FILENAME
    assert path.resolve().is_relative_to(world.resolve()) and not(world/'session.lock').exists()
    raw=path.read_bytes();chunks=parse(raw)
    before={};allframes=0
    for at,es in chunks.items():
        for e in es:
            if e['id']=='minecraft:item_frame':allframes+=1
            else:assert e['id']=='minecraft:block_display'and marker in e['Tags']and at==shipchunk
        keep=[e for e in es if e['id']=='minecraft:item_frame']
        if keep:before[at]=keep
    assert allframes>0
    if not (debug/'without-ship.mca').exists():
        assert sum(map(len,chunks.values()))==allframes
        (debug/'without-ship.mca').write_bytes(raw)
    assert parse((debug/'without-ship.mca').read_bytes())==before
    output={k:list(es)for k,es in before.items()}
    output.setdefault(shipchunk,[]).extend(entity(i,*row)for i,row in enumerate(rows))
    new=entity_volume(5,2,output)
    report=inspect(new,rows)
    assert report['frames']==allframes
    samples=records(rows)
    for point in [path.parent,path]:
        assert point.resolve().is_relative_to(world.resolve())
    staged=debug/'ship.mca'
    staged.write_bytes(new)
    assert inspect(staged.read_bytes(),rows)==report
    check()
    if path.read_bytes()!=new:staged.replace(path)
    proof.write_text(samples,'ascii')
    assert inspect(path.read_bytes(),rows)==report
    (debug/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print('PASS ship world',report,flush=True)
def task():
    check()
    rows=design()
    samples=records(rows)
    snapshot=dict(origin=ANCHOR.tolist(),name='福海篷舟',groups=groups,blocks=colors,geometry=rows)
    if sys.argv[1] in ('install','test'):
        (debug/'scene.json').write_text(json.dumps(snapshot,ensure_ascii=False,separators=(',',':')),'utf8')
        print('PASS geometry',len(rows))
        if sys.argv[1]=='install':install(rows)
    elif sys.argv[1]=='zip':
        with zipfile.ZipFile(sys.argv[2])as z:
            report=inspect(z.read(sys.argv[3]+'/'+FILENAME),rows)
        assert report==json.loads((debug/'report.json').read_text('utf8'))
        assert samples==proof.read_text('ascii')
        (debug/'report-zip.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
        print('PASS ship zip',report,flush=True)
    else:raise ValueError(sys.argv[1])
if __name__=='__main__':task()
