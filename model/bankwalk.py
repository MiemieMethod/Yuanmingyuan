from walkroute import *
from compose import region_box,NAME,PROP,sid
from blockstates import *
import numpy as np
d=ROOT/'data/relief60'
r=read(d/'approaches.json')
p=np.load(CACHE/'patch.npz')
patch={(int(x),int(z))for x,z in zip(p['x'],p['z'])}
def get(row,path='grid'):
 a,b=np.array(row['line']).T
 x,z,X,Z=int(a.min())-5,int(b.min())-5,int(a.max())+6,int(b.max())+6
 return Walkable(region_box(x,z,X,Z,CACHE/path)[:,58-LOW:104-LOW,:],x,z,58)
def near(w,x,z,v):
 h=min([a for a,b in w.at(x,z) if abs(v-a)<3],key=lambda a:abs(a-v),default=-1)
 return (x,h,z)
def trace(w,row):
 return [near(w,x,z,v+1)for (x,z),v in zip(row['line'],row['levels'])]
def fail(w,route):
 for j,(a,b) in enumerate(zip(route,route[1:])):
  if w.step(a,b[0]-a[0],b[2]-a[2])!=b or w.step(b,a[0]-b[0],a[2]-b[2])!=a:yield j
def info(w,route):
 q=[]
 for x,h,z in route:
  t=[NAME[i] for v,i in w.col(x,z) if 64<=v<=74][-1:]
  m=('*'if(x,z)in patch else '')+str(h)+(('/'+t[0]) if t else '')
  if not q or q[-1][1]!=m:q.append([1,m])
  else:q[-1][0]+=1
 return ' '.join((str(a)+'x' if a!=1 else '')+b for a,b in q)
def verify_links(source,load=None):
    from hashlib import sha256
    assert source in ('grid','lettergrid','Anvil','ZIP')
    ledger=[]
    def box(x,z,X,Z):
        if load:return load(x,z,X,Z)
        return Walkable(region_box(x,z,X+1,Z+1,CACHE/source)[:,60-LOW:119-LOW,:],x,z,60)
    for t in r:
        guard()
        a,b=np.array(t['line']).T
        w=box(max(0,int(a.min())-4),max(0,int(b.min())-4),min(W-1,int(a.max())+4),min(L-1,int(b.max())+4))
        route=trace(w,t)
        assert min(v for x,v,z in route)>0 and len(route)==t['steps']+1
        assert len(route)==len(set(route)),(t['id'],'重复脚位')
        bad=list(fail(w,route))
        assert not bad,(t['id'],bad,route)
        ledger.append(dict(i=t['id'],bridge=t['n'],side=t['side'],width=t['width'],steps=len(route)-1,heights=[min(y for x,y,z in route),max(y for x,y,z in route)],path=[list(v) for v in route]))
    samples=[]
    def examine(label,points):
        w=box(min(x for x,y,z,n in points),min(z for x,y,z,n in points),max(x for x,y,z,n in points),max(z for x,y,z,n in points))
        for x,y,z,n in points:
            block=NAME[int(w.A[z-w.bounds[1],y-w.low,x-w.bounds[0]])]
            assert block==n,(label,x,y,z,n,block)
        samples.append(dict(name=label,points=[list(v) for v in points]))
    examine('天宇空明西折',[(x,y,276,n)for x in range(3088,3093)for y,n in enumerate(['stone_bricks']+['white_terracotta']*3+['deepslate_tiles'],69)])
    examine('天宇空明东折',[(3256,71,276,'white_terracotta')]+[(x,y,276,'air') for x in range(3257,3261)for y in range(69,73)])
    for z in (771,832):
        examine('舍卫城东接'+str(z),[(x,y,z,'red_terracotta')for x in (1952,1953)for y in range(70,73)])
        examine('舍卫城便门'+str(z),[(x,y,z,'air')for x in range(1924,1927)for y in range(69,72)])
    examine('夹山桥岸脚',[(x,68,z,'air') for z in (1819,1829) for x in [*range(3248,3260),*range(3281 if z==1819 else 3283,3288)]])
    examine('接秀山房挑梁',[(3220,y,z,n)for z in (1410,1418)for y,n in [(75,'lantern'),(76,'stripped_dark_oak_log')]])
    sites=read(d/'pads.json')
    examine('莲叶下水体',[(x,y,z,n)for x,z,k in sites for y,n in [(65,'water'),(66,'lily_pad')]])
    # 桥头接路和桥面通行分别核查。完整保留每一步的半格高差，不能用俯视投影取代。
    spans=read(d/'crossings.json')
    assert len(spans)==34 and len({t['g']for t in spans})==33
    view=[]
    for j,t in enumerate(spans):
        guard()
        assert j==t['number']
        ps=list(map(tuple,t['path']))
        xx,yy,zz=zip(*ps)
        w=box(min(xx)-3,min(zz)-3,max(xx)+3,max(zz)+3)
        assert t['steps']==len(ps)-1 and len(set(ps))==len(ps)
        assert all(any(h==y for h,cap in w.at(x,z))for x,y,z in ps)
        assert not any(h<67 for h in yy)
        assert all(abs(x-u)+abs(z-v)==1 for (x,h,z),(u,k,v)in zip(ps,ps[1:]))
        assert not list(fail(w,ps)),(j,t['label'],list(fail(w,ps)))
        under=[k for k,(x,y,z)in enumerate(ps) if any(v<=65 and NAME[b]=='water'for v,b in w.col(x,z))]
        assert len(under)==t['water'] and under,(j,t['label'],len(under))
        # 沿实际落脚列保留每一个原版方块名称，逐柱核对天然河床、柱脚和水面。
        # 以 Y60 为显示下界，半格和梯级的脚面由上面的碰撞结果确定。
        columns=[]
        for x,h,z in ps:
            raw={y:NAME[b] for y,b in w.col(x,z) if 60<=y<h}
            columns.append([raw.get(y,'air')for y in range(60,math.ceil(h))])
        assert under==[k for k,col in enumerate(columns)if 'water' in col[:6]]
        view.append(dict(t,wet=under,heights=[min(yy),max(yy)],layers=columns))
    hydro=read(d/'waterproof.json')
    assert len(hydro['newBank'])==177 and len(hydro['exposed'])==38
    assert all(v in hydro['newBank']for v in hydro['exposed'])
    assert len(hydro['channel'])==172 and len(hydro['soil'])==280 and len(hydro['span'])==12
    for k,name in [('newBank','若帆东岸石色'),('channel','书院西南过水'),('span','书院西南桥面'),('soil','印月桥两端地层')]:
        examine(name,hydro[k])
    examine('清净地东偏院南墙',[(x,71,1365,'white_terracotta') for x in [*range(525,580),*range(585,601)]])
    examine('清净地东偏院南门',[(x,71,1365,'air')for x in range(581,584)])
    examine('买卖街楼山留巷',[(1883,71,z,'air')for z in range(1252,1259)])
    examine('万花阵南板桥石肩',[(x,68,z,'stone_brick_stairs')for x in [3448,3449,3450]for z in [563,566]])
    examine('万花阵南板桥踏下',[(x,68,z,'air')for x in [3448,3449,3450]for z in [564,565]])
    cross=len([q for q in ledger if q['bridge']])
    results=dict(bridges=len(set(q['bridge']for q in ledger if q['bridge'])),heads=cross,roads=len(ledger)-cross,steps=sum(q['steps']for q in ledger)*2,points=sum(len(q['points'])for q in samples))
    results.update(crossings=len(spans),crossingSteps=sum(q['steps']for q in spans)*2)
    assert len(ledger)==89 and results['heads']==34 and results['roads']==55
    assert results['steps']==4382 and results['crossingSteps']==3954
    data=dict(summary=results,links=ledger,samples=samples,crossings=view)
    baseline=AUDIT/'bridge-approaches.json'
    if source=='grid':baseline.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    else:assert data==read(baseline),source
    report=dict(source=source,**results,sha256=sha256(baseline.read_bytes()).hexdigest())
    print('桥岸双向、墙样和水位',report,flush=True)
    (AUDIT/('bridge-'+source+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
    for source in ('grid','lettergrid'):verify_links(source)
