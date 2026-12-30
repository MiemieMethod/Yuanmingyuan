"""Hand-operated water displays for the Haiyantang western pool, no tick or world edits."""
import math
from functools import lru_cache
from tour import file,visible,text
from compose import check

ANIMALS='鼠牛虎兔龙蛇马羊猴鸡狗猪'
HOURS='子丑寅卯辰巳午未申酉戌亥'
TITLE='海晏堂 · 十二生肖水法'
CATALOG='zodiac'
def label(i):return HOURS[i]+ANIMALS[i]
def page(i):return f'zodiac/h{i+1:02d}'
def stream(i):
    k=-1 if i%2 else 1
    j=i//2
    # Local (u,v) to world (3920-v,648+u). The snake's mouth is one block higher.
    v=31+3*j;u=(7+3*j)*k
    x0=3920.5-v-1.57
    z0=648.5+u
    y0=74.54+(ANIMALS[i]=='蛇')
    # The pig has a separately modelled projecting nose.
    if ANIMALS[i]=='猪':x0-=1.04
    x1=3864.5;z1=648.5+k*(1.15+j*.30);y1=74.36
    dist=math.hypot(x0-x1,z0-z1)
    count=math.ceil(dist/.45)
    for it in range(count+1):
        t=it/count
        yield (x0+(x1-x0)*t,
               y0+(y1-y0)*t+(.95+.018*dist)*4*t*(1-t),
               z0+(z1-z0)*t)

def flow(i):
    # 纯方块稿仍使用 stream 供验算，Java 版沿重新测定的十二个出水口发射。
    from zodiacbase import directory
    f=directory/'features.json'
    coarse=list(stream(i))
    if not f.exists():
        yield from coarse
        return
    import json
    arc=json.loads(f.read_text('utf8'))['arcs'][i]
    for j in range(len(coarse)):
        t=j/(len(coarse)-1)
        yield tuple(a*(1-t)+b*t+(4*t*(1-t)*arc['apex'] if k==1 else 0) for k,(a,b) in enumerate(zip(arc['start'],arc['end'])))

def jet(i):
    for p,(x,y,z) in enumerate(flow(i)):
        assert 3863<x<3889 and 73<y<77 and 625<z<672
        color='0.35 0.77 1 1.65'if p%3 else'0.78 0.97 1 1.42'
        yield f'execute positioned 3873.5 74.5 648.5 if entity @s[distance=..80] run particle minecraft:dust {color} {x:.3f} {y:.3f} {z:.3f} 0 0 0 0 1 force @s'

@lru_cache(maxsize=1)
def permitted():
    return frozenset(line for i in range(12)for line in jet(i))
def files(dst):
    check()
    def pick(s,key,c='aqua'):return text('  '+s+'  ',c,key)
    def choose():return visible([pick('到西南岸','geo/g0788','green'),pick('铜版十','copper/n10','yellow'),pick('齐喷推演','zodiac/all','gold'),pick('总目','menu','white')])
    def row(a):return visible([pick(label(j),page(j),'aqua' if j%2==0 else 'yellow')for j in range(a,a+4)])
    legend=[visible([text(TITLE,'gold')]),
            visible([text('先到西南岸，再点时辰。南列自鼠起，北列自牛起。','white')]),
            visible([text('水线只在近处短显。马口常设水线取自第十幅。','gray')]),
            visible([text('后出记载有别，演示不设自动时刻。','gray')])]
    menu=[row(a)for a in (0,4,8)]+[choose()]
    file(dst/'zodiac.mcfunction',legend+menu)
    alljets=[]
    for i in range(12):
        lines=list(jet(i))
        assert 35<len(lines)<75
        alljets+=lines
        back=visible([pick('再看 '+label(i),page(i),'gold'),pick('下一座 '+label((i+1)%12),page((i+1)%12)),
                      pick('选时辰',CATALOG,'yellow'),pick('到西南岸','geo/g0788','green')])
        file(dst/(page(i)+'.mcfunction'),lines+[back])
    assert len(alljets)==len(permitted())<900
    file(dst/'zodiac/all.mcfunction',alljets+[visible([text('十二口齐喷推演','aqua'),pick('再看','zodiac/all','gold'),
         pick('选时辰',CATALOG,'yellow'),pick('到西南岸','geo/g0788','green')])])
    print('手动水法',len(alljets),'处水点')
