"""从实体方块验证墙心、墙帽、闸孔和交会处。按四邻步进，并追踪相邻列的竖向连续区间。"""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import numpy as np,json,sys,hashlib,csv,cv2
import compose as c
from stage import CACHE
from blockstates import NAME,PROP,AIR,WATER
import enclosure as e
import hanhui67 as hh
root=c.ROOT
tmp=root/'tmp'
assert CACHE==tmp/'stage75'
audit=tmp/'audit75'
doc=audit/'六处接岸与湖上行舟'
doc.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_bytes())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
source=sys.argv[1]
grid={'stage':CACHE/'grid','signed':CACHE/'lettergrid','game':audit/'步行网络/存档复读'}[source]
if source=='game':
    report=read(grid.parent/'Java复读.json')
    assert report['different']==0 and report['chunks']==87627
    for row in report['rows']:
        c.check()
        assert sha(grid/('{}-{}.deflate'.format(row['x'],row['z'])))==row['sha']
c.load_region=lru_cache(maxsize=7)(c.load_region)
def column(x,z):return c.load_region(x//512,z//512,grid)[z%512,:,x%512]
def get(x,y,z):return NAME[column(x,z)[y-c.LOW]]
def hard(n):
    return (n.startswith(('stone_brick','polished_andesite','deepslate','polished_deepslate','chiseled_stone','smooth_stone','smooth_sandstone','smooth_quartz','cut_sandstone','chiseled_quartz_block','mud_brick','polished_diorite','bricks','mossy_stone_brick','terracotta','white_terracotta','granite','nether_brick','red_nether_brick','polished_granite','blackstone','sandstone','quartz','gray_concrete','stripped_')) or n.endswith(('_planks','_wood','_log','_stairs','_slab','_concrete','_terracotta')) or n in ('stone','andesite','tuff','cobblestone','diorite','calcite','light_gray_wool','white_wool','packed_mud','bricks'))
SOLID=np.array(list(map(hard,NAME)))
index=defaultdict(list)
def intervals(col,lo=70,hi=103):
    d=np.diff(np.r_[0,SOLID[col[lo-c.LOW:hi+1-c.LOW]],0])
    return [(int(i)+lo,int(j)+lo-1)for i,j in zip(np.where(d==1)[0],np.where(d==-1)[0])]
def overlap(a,b):return [(max(i,k),min(j,l)) for i,j in a for k,l in b if max(i,k)<=min(j,l)]
rows=[];result=[];material=Counter()
chains=[('夹道',k,p)for k,p in e.PAIRS66.items()]+[('东垣','绮春园东墙',e.Q_EAST66)]+[('山垣',k,p)for k,p in e.DIVIDE66.items()]
chains += [('含晖',k,p)for k,p in hh.RINGS.items()]
chains += [('含晖','环翠门门座',[(2694,2878),(2694,2890)])]
# 由总装中的墙心折点另行复核。西南门东两围末列重回首列，便于检查闭合接头。
chains += [
    ('北岸','天宇空明北横墙',[(3361,214),(3412,214)]),
    ('北岸','小香幢东折墙',[(4889,771),(4900,771),(4900,756)]),
    ('宫前','弓河东端接墙',[(1485,2525),(1485,2527),(1496,2527),(1496,2549),(1487,2549),(1487,2552)]),
    ('西南','西南门东侧墙',[(661,2510),(661,2899)]),
    ('西南','沟南曲尺围墙',[(855,2573),(974,2573),(974,2555),(1036,2555),(1036,2591),(855,2591),(855,2573)]),
    ('西南','夹道北围',[(741,2661),(1046,2661),(1046,2756),(741,2756),(741,2661)]),
    ('西南','夹道南围',[(741,2773),(1050,2773),(1050,2852),(1020,2852),(1020,2845),(929,2845),(929,2852),(896,2852),(896,2842),(867,2842),(867,2852),(741,2852),(741,2773)]),
    ('北河','元光门两翼与东角门',[(1687,2258),(1687,2257),(1687,2254),(1687,2247),
         (1690,2240),(1698,2235),(1706,2233),(1728,2233),(1738,2234),(1746,2237),
         (1750,2239),(1751,2239),(1775,2239),(1778,2239),(1788,2239),
         (1794,2239),(1800,2242),(1807,2245),(1815,2247),(1826,2248),(1836,2249),
         (1846,2251),(1858,2254),(1866,2259),(1873,2266),(1877,2275),(1877,2304),(1877,2305)])]
def shoulder(path):
    # 元光门墙转角先东后南北，逐段以本段起点为舍入基准。
    out=[path[0]]
    for (x,z),(u,v) in zip(path,path[1:]):
        n=max(abs(x-u),abs(z-v))
        for i in range(1,n+1):
            p=(x+round((u-x)*i/n),z+round((v-z)*i/n))
            if out[-1][0]!=p[0] and out[-1][1]!=p[1]:out.append((p[0],out[-1][1]))
            out.append(p)
    return out
# 先以旧图折点求出前段，再随成品绕屋接山墙，单列横屋脊下的实梁。
chains.append(('夹岸','松风萝月夹岸横屋正脊',[(3091,2192),(3061,2192)]))
east=[(3090,2168),(3090,2184),(3092,2184),(3092,2185),(3093,2185),(3093,2192),(3091,2192)]
west=[(3061,2192),(3059,2192),(3059,2199),(3060,2199),(3060,2200),(3069,2200),
      (3069,2201),(3073,2201),(3073,2209),(3074,2209),(3074,2220),(3075,2220),
      (3075,2222),(3076,2222),(3076,2224),(3077,2224),(3077,2226)]
for x in range(3061,3092):
    assert get(x,78,2192)=='dark_oak_log'
    if x in (3061,3091): assert all(get(x,y,2192)=='stone_bricks'for y in range(71,75))
for z in range(2187,2198):
    for x in range(3074,3079):
        assert get(x,71,z)=='air'and get(x,72,z)=='air',(x,z)
# 原厚墙北端必须回到东列，西列止于五孔闸北岸。逐面核验短折和支路券顶。
import minglink61 as five
first=[(x,z)for z in range(685,840)for x in reversed(range(five.west(z),five.west(z-1)+1))]
second=list(five.line([(3412,800),(3409,803),(3409,814),(3408,817),(3408,819),(3400,819)]))
chains+=[('西闸','五孔闸西列斜收',first),('西闸','闸东列接钟饰',second)]
# 横沟两岸重查，逐格跟随两道原垣，另核退下的误增中墙与东西两处门洞。
def pair62():
    turns=[3424,3445,3467,3488,3510,3531,3553,3587,3633,3679,3726,3772,3818,3865]
    north=[(x,2048)for x in range(3377,3404)]+[(3403,z)for z in range(2047,2032,-1)]
    z=2033
    for x in range(3404,3888):
        assert get(x,79,z)=='deepslate_brick_slab'
        north.append((x,z))
        if x in turns:
            for u,v in ((x,z+1),(x+1,z)):
                assert all(hard(get(u,y,v)) for y in range(70,79)),(u,v)
            z+=1
            north.append((x,z))
    assert z==2047
    north.extend((3888,z) for z in range(2047,2061))
    south=[];z=2074
    for x in range(3404,3888):
        if x==3754:z-=1;south.append((x,2077))
        assert get(x,76,z)=='deepslate_brick_slab'
        south.append((x,z))
        if x in (3408,3443,3478):
            z+=1;south.append((x,z))
    assert z==2076
    for i in (-1,0,1):
        for x,z in ((3395+i,2048),(3888,2054+i),(3889,2054+i)):
            assert get(x,68,z)=='polished_andesite' and all(get(x,y,z)=='air' for y in range(69,73))
        for x,z in ((3395+i,2048),(3888,2054+i)):
            assert get(x,73,z)=='stripped_dark_oak_log'
    old=e._joint66(e.PAIRS66['秀清村门东南连垣'])[1:-1]
    assert len(old)==492 and all(all(get(x,y,z)=='air'for y in range(69,74))for x,z in old)
    return [('横沟','绿油门南折角至茜园门北岸墙',north),('横沟','横沟南岸绮春园北墙',south)]
start=next(i for i,it in enumerate(chains)if it[1]=='秀清村门东南连垣')
chains[start:start+1]=pair62()
# 故宫书00005462，西小座、X787纵隔、两段退墙和东横座。退墙所让出的街面必须留空。
chains.append(('西南','宫前西路南围西院纵隔',[(787,2773),(787,2852)]))
for u,v,z0 in [(867,896,2842),(929,1020,2845)]:
 for x in range(u+1,v):
    if not 954<=x<=988:
        for z in range(z0+1,2853):
            assert not hard(get(x,72,z)),(x,z,get(x,72,z))
        assert get(x,72,z0)=='white_terracotta'
from walkshape import Walkable
for x,zmin in [(763,2846),(971,2840)]:
 zone=Walkable(c.region_box(x-4,zmin-3,x+5,2861,grid),x-4,zmin-3,c.LOW)
 for dx in (-1,0,1):
    lane=[(x+dx,69,z) for z in range(zmin-2,2859)]
    for p,q in zip(lane,lane[1:]):
        assert zone.step(p,0,1)==q and zone.step(q,0,-1)==p,(p,q,zone.step(p,0,1))
for cat,key,path in chains:
    c.check()
    centers=path if cat in ("西闸","横沟") else shoulder(path)if cat=='北河'else e._joint66(path)
    if key=='绮春园西北山墙':
        centers=centers[:centers.index(east[0])]+e._joint66(east)
        path=path[:-1]+[east[-1]]
    if key=='夹岸南段':
        centers=e._joint66(west)[:-1]+centers[centers.index(west[-1]):]
        path=[west[0]]+path[1:]
    assert all(abs(x-u)+abs(z-v)==1 for (x,z),(u,v)in zip(centers,centers[1:]))
    assert centers[0]==path[0]and centers[-1]==path[-1]
    breaks=[];void=[];disjoint=[];firstlast=[];contacts=Counter()
    for i,(x,z)in enumerate(centers):
        index[x,z].append([key,i])
        col=column(x,z)
        spans=intervals(col)
        if not spans:void.append([x,z])
        if i in (0,len(centers)-1):firstlast.append([x,z,spans])
        if i==0:reach=spans;num=None
        else:
            ov=overlap(prev,spans)
            num=sum(j-i+1 for i,j in ov);contacts[num]+=1
            if not ov:breaks.append([*centers[i-1],x,z])
            reach=[s for s in spans if overlap(reach,[s])]
            if not reach:
                disjoint.append([x,z])
                reach=spans
        prev=spans
        for a,b in spans:material.update(NAME[m]for m in col[a-c.LOW:b-c.LOW+1])
        rows.append([cat,key,i,x,z,','.join('%s-%s'%t for t in spans),num])
    summary=dict(category=cat,name=key,n=len(centers),endpoints=firstlast,void=void,breaks=breaks,restarts=disjoint,contacts=contacts)
    result.append(summary)
    if void or breaks or disjoint:print('check',key,len(void),len(breaks),len(disjoint),breaks[:4],disjoint[:4],flush=True)
print('总列数、独立位置、折线段数',len(rows),len(index),len(result),'材料',material.most_common(18),flush=True)
assert len(result)==48 and len(rows)>15700 and len(index)>15690 and all(not s['void']and not s['breaks']and not s['restarts']for s in result)
assert all(get(5084,h,716)=='smooth_sandstone'for h in range(70,76))
minimum=min(min(s['contacts'])for s in result)
print('最少相接层',minimum,[(d['name'],d['contacts'].get(minimum))for d in result if d['contacts'].get(minimum)],flush=True)
sluices=[];under=[];pier=[]
for x,z,n in e.Q_SLUICES66:
    c.check()
    holes=[]
    for j in range(n):
        bottom=Counter();depth=Counter()
        for k in (1,2,3):
            v=z-2*n+j*4+k
            for u in range(x-10,x+11):
                assert get(u,65,v)=='water'and get(u,66,v)==get(u,67,v)=='air',(u,v)
                y=64
                while y>=c.LOW and get(u,y,v) in ('water','tall_seagrass','seagrass'):y-=1
                assert y>=c.LOW,(u,v)
                m=get(u,y,v)
                bottom[m]+=1;depth[65-y]+=1
                if abs(u-x)<=4:assert get(u,68,v) in ('stone_bricks','polished_andesite')
                if abs(u-x)<=1:assert all(hard(get(u,h,v))for h in range(68,76))
                under.append([n,j+1,u,v,y,m,65-y,*[get(u,h,v)for h in range(65,70)]])
        holes.append(dict(z=[z-2*n+j*4+1,z-2*n+j*4+3],depth=depth,bed=bottom))
    for j in range(n+1):
        v=z-2*n+4*j
        for u in range(x-4,x+5):
            assert all(hard(get(u,y,v)) for y in range(60,69)),(u,v)
            pier.append((u,v))
    sluices.append(dict(center=[x,z],count=n,holes=holes))
print('水闸',len(under),len(pier),Counter(r[5]for r in under),Counter(r[6]for r in under),flush=True)
# 横沟与两条出水自同一明水连通区通过，四邻并集，不使用对角。
box=c.region_box(2110,2013,3971,2231,grid)
pool=box[:,65-c.LOW,:]==WATER
_,labels=cv2.connectedComponents(pool.astype('uint8'),connectivity=4)
probes=[[2179,2144],[2777,2110],[3000,2147],[3184,2059],[3902,2067],[3958,2067],[3013,2206]]
groups=[int(labels[z-2013,x-2110])for x,z in probes]
print('水面四连通',groups,flush=True)
arm=[]
for x,z,u,v in [(3173,2056,3195,2062),(3888,2064,3916,2070),(2772,2088,2784,2092),(2999,2078,3009,2082)]:
    B=box[z-2013:v-2012,65-c.LOW:68-c.LOW,x-2110:u-2109]
    arm.append(dict(box=[x,z,u,v],watery=int(np.count_nonzero(B[:,0,:]==WATER)),size=B[:,0,:].size,above=Counter(NAME[t]for t in B[:,1:,:].ravel()if t!=AIR)))
print('明水横沟',arm,flush=True)
assert len(under)==441 and len(pier)==81
assert set(r[5] for r in under)=={'gravel','clay','sand','dirt','stone'}
assert len(set(groups))==1 and groups[0]>0 and all(p['watery']==p['size']for p in arm)
junctions=[dict(place=[x,z],lines=values)for (x,z),values in index.items()if len(values)>1]
data=[]
from itertools import groupby
# 立面只呈现实际块名，不以高程插值补齐洞口。不算叶片和植被。
palette=[];lookup={}
def code(n):
    if n not in lookup:
        lookup[n]=len(palette)
        palette.append([n,bool(hard(n))])
    return chr(65+lookup[n])
lows=[]
for (cat,name),seq in groupby(rows,key=lambda u:tuple(u[:2])):
    c.check()
    part=[]
    for _,_,i,x,z,_,num in seq:
        col=column(x,z)
        part.append([x,z,''.join(code(NAME[id])for id in col[60-c.LOW:92-c.LOW]),num])
    data.append([name,part])
    for gap,holes in groupby(part,key=lambda r:not any(hard(get(r[0],y,r[1]))for y in range(70,74))):
        strip=list(holes)
        if gap:lows.append([name,strip[0][:2],strip[-1][:2],len(strip)])
print('门下',lows,flush=True)
assert all(row in lows for row in [['夹岸南段',[3084,2313],[3084,2315],3],['四宜书屋东添垣',[3021,2787],[3021,2789],3]]),lows
assert all(hard(get(3086,y,z)) for y in range(70,75)for z in (2317,2318))
assert all(get(3085,y,2318)!='air' for y in range(70,75))
def dumpcsv(name,labels,lines):
    file=doc/(name+'.csv')
    with file.open('w',encoding='utf-8-sig',newline='')as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(labels.split())
        writer.writerows(lines)
    return sha(file)
def dictsha(data):return hashlib.sha256(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode('utf-8')).hexdigest()
deck=dict(sections=data,palette=palette)
report=dict(lines=result,points=len(rows),unique=len(index),joins=junctions,minOverlap=minimum,lower=lows,material=material,
 sluices=sluices,samples=len(under),bed=Counter(i[5]for i in under),depth=Counter(i[6]for i in under),pillars=len(pier),area=[2110,2013,3970,2230],
 drainage=probes,sameGroup=len(set(groups))==1 and groups[0]>0,cuts=arm,hash=dictsha(deck))
if source=='game':
    # 与原网格定义、落字成品及 Java 区块分别比较，标牌方块只检位置，不比较文字实体。
    for v in ('stage','signed'):
        pre=read(audit/f'wallproof-{v}.json')
        assert json.loads(json.dumps(report))==pre,v
    report['wallCSV']=dumpcsv('48段墙身逐列','分区 墙线 从零起序号 X Z Y70至103建材区间 上一列共层数',rows)
    report['waterCSV']=dumpcsv('两闸七孔逐列','闸孔总数 自北起孔序 X Z 底高 底材 水深 Y65 Y66 Y67 Y68 Y69',under)
    report['zip']=read(grid.parent/'Java复读.json')['zip']
    (doc/'墙线与水关校验.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    (audit/'wallsections.json').write_text(json.dumps(deck,ensure_ascii=False,separators=(',',':')),'utf8')
else:(audit/f'wallproof-{source}.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
print('PASS walls',source,len(result),len(rows),len(index),len(under),len(lookup),report['hash'],flush=True)
