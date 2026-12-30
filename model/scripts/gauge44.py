"""用原版区块复核两组柱轴和一组台心。保留 v33 原位作对照。"""
from theatrebook import *
from pathlib import Path
here=audit/'gauge'
srcdir=ROOT/'data/seats44'
def readj(p):return json.loads(p.read_text('utf8'))
# 地图南向 z 增。外框左闭右开。下图取脚下至檐下，楼顶剖去。
axes=[
    dict(key='a',name='清音阁',garden='圆明园',loc='五间楼南檐与九间楼北檐',how='檐柱轴线',x=1932,bounds=[1896,67,1341,1969,89,1399],
         z=[1367,1373],old=[1367,1378],walk=333,view=[8,9],main=26,ids=[297,298,1285],
         why='九间楼北移五格。两楼各有楼板，天沟只排水。穿过夹道，脚下向南降低一格。'),
    dict(key='b',name='乐奏均天',garden='长春园',loc='看戏殿南檐与双层戏台台口',how='前檐至台口',x=4296,bounds=[4268,67,1325,4325,89,1417],
         z=[1368,1384],old=[1356,1384],walk=339,view=[11,14],main=66,ids=[687,689,1241],
         why='看戏殿随门窗和座屏整体南移十二格。遗址图的双线给出台口近似位置，柱心尚难辨认。'),
    dict(key='c',name='庆乐升平',garden='绮春园',loc='展诗应律殿心与方形戏台台心',how='中心距',x=3420,bounds=[3384,67,2403,3481,89,2508],
         z=[2440,2474],old=[2440,2482],walk=340,view=[15,18],main=100,ids=[966,971,972],
         why='方台和扮戏房一同北移八格。正殿中线不变。三十四格是借柱网估算的数值，原图未题这段丈尺。')]
def readzone(s,src,tag,before=False):
    vol=Volume(*s['bounds'],src,tag,compare=not before)
    u,base,v,U,Y,V=vol.bounds
    z0,z1=s['old'if before else'z']
    red='stripped_mangrove_log'
    def row(z):
        return [x for x in range(u,U)if all(vol.block(x,y,z)==red for y in (73,74))]
    marks=[]
    def take(xs,z,y=74,material=red):
        for x in xs:
            assert vol.block(x,y,z)==material,(s['name'],x,y,z,vol.block(x,y,z),material)
            marks.append([x,y,z,material])
    if s['key']=='a':
        a,b=row(z0),row(z1)
        assert a==[1910,1918,1927,1938,1947,1955]and b==[1900,1907,1914,1921,1928,1936,1943,1950,1957,1964],(a,b)
        take(a,z0);take(b,z1)
        if not before:
            assert vol.block(1932,78,1370)=='smooth_stone_slab'
            assert all(vol.block(1932,y,1370)=='air'for y in range(71,77))
    if s['key']=='b':
        a,b=row(z0),row(z1)
        assert a==[4279,4285,4292,4300,4307,4313],a
        assert [x for x in b if 4284<=x<=4308]==[4285,4307],b
        take(a,z0);take([4285,4307],z1)
    if s['key']=='c':
        for k in (-6,6):take([3416,3424],z0+k)
        for k in (-5,4):take([3414,3426],z1+k)
        take([3420],z1-7,71,'dark_oak_log')
        take([3420],z1+7,71,'stripped_spruce_log')
        take([3420],z1,86,'polished_deepslate_slab')
        assert all(vol.block(3420,71,t)=='stripped_spruce_log' for t in range(z1-6,z1+8))
    # 每格只标注截面内最高的实物材类。凡是门窗与围护都保留方向所在的格位。
    def col(t):
        if t in ('air','cave_air','light','barrier','structure_void','void_air','lantern','chain','torch','soul_lantern')or t.endswith(('_sign','_torch','_carpet','_banner')):return 0
        if t==red:return 6
        if 'leaves'in t or t in ('grass','tall_grass','fern','bamboo','bamboo_sapling','vine','large_fern'):return 0
        if 'glass'in t:return 4
        if 'water'in t:return 7
        if 'fence'in t or 'door'in t or 'wall'in t:return 3
        if t.endswith(('_log','_wood','_planks','_wool','_terracotta')):return 5
        if t in ('grass_block','dirt','coarse_dirt','gravel','podzol'):return 0
        if 'slab'in t or 'stairs'in t:return 2
        return 1
    pal=np.array([col(k)for k in NAME],'u1')
    def shape(low,hi):
        cut=pal[vol.grid[:,low-base:hi-base,:]]
        cut=cut[:,::-1,:]
        plan=np.take_along_axis(cut,(cut>0).argmax(axis=1)[:,None,:],axis=1)[:,0,:]
        return [''.join(str(i)for i in line.tolist())for line in plan]
    return dict(source=vol.report(),pins=marks,body=shape(72,75),floor=shape(68,72))
def original():
    src=ROOT/'output/第三十三轮海晏堂水钟/圆明三园·Java 1.20.1.zip'
    d=hashlib.sha256(src.read_bytes()).hexdigest()
    assert d=='70e4aabad2c4826dabbb4b6025a8e9008f60a51cd1d9c9356fc3cf53c7848969'
    records=[readzone(s,src,'Yuanmingyuan_1860_v33',True)for s in axes]
    save(srcdir/'before.json',dict(sha256=d,areas=records))
    print('PASS previous layout',d)
def verify(src=None,tag=None,readonly=False,stops=None):
    check()
    here.mkdir(parents=True,exist_ok=True)
    paths=readj(audit/'walk-all.json')
    if stops is None:stops=readj(work/'stops.json')['stops']
    old=readj(srcdir/'before.json')
    packed=zipfile.ZipFile(src)if src else None
    def name(ns):return data+ns.replace(':','/functions/')+'.mcfunction'
    def lines(k):
        f=name(k)
        return (packed.read(tag+'/'+f).decode()if packed else(folder/f).read_text('utf8')).splitlines()
    def emit(k,seq,append=False):
        if not src and not readonly:
            prev=lines(k)if append else []
            file(folder/name(k),[l for l in prev if l not in seq]+seq)
        ls=lines(k)
        if append:assert all(ls.count(l)==1 for l in seq)
        else:assert ls==seq
        for line in seq:
            for nxt in re.findall(r'/function ([a-z]+:[a-z0-9_/]+)',line):
                if nxt=='ymy:measure':continue
                assert lines(nxt),nxt
    out=[];menu=[heading('戏场复尺　·　沿南北轴看三处'),note('一格约合半米。前两处量柱线，第三处量殿心到台心。')]
    for i,s in enumerate(axes):
        r=paths[s['walk']-1]
        start,end=r['paths']
        assert start==end[::-1] and len(start)==r['steps']+1 and r['no']==s['walk']
        no=2*r['no']-1
        before,after=[z[1]-z[0]for z in (s['old'],s['z'])]
        assert after==[6,16,34][i] and before==[11,28,42][i]
        rec=readzone(s,src,tag)
        eye=[stops[j-1]for j in s['view']]
        for j in s['view']:assert lines('ymy:theatre/p'+str(j))[0].startswith('tp @s ')
        addr='measure/'+s['key']
        main=pick(s['name'],addr,'gold')
        x=s['x'];z0,z1=s['z']
        menu.append(visible([main,text(s['how']+'　'+str(after)+' 格','white'),pick('到现场','theatre/p'+str(s['view'][0]),'green')]))
        new=[heading(s['name']+'　·　'+s['how']),note(s['loc']),
             visible([text('  '+str(after)+' 格','yellow'),text('　约 '+str(after//2)+' 米　第33版 '+str(before)+' 格','gray')]),
             note(f'中线 X {x}　北 Z {z0}　南 Z {z1}'),note(s['why']),
             visible([pick(q['label'],'theatre/p'+str(j))for q,j in zip(eye,s['view'])]),
             visible([text('  '+r['name']+'　','white'),button('去程','ywalk:go/'+str(no)),button('回程','ywalk:go/'+str(no+1),'green')]),
             visible([pick('另两处','measure'),pick('三园戏台','theatre'),button('收路标','ywalk:stop','gray')])]
        emit('ymy:'+addr,new)
        addon=[visible([pick('戏场复尺','measure','gold'),pick('查'+s['how'],addr)])]
        for f in ['s%03d'%s['main']]+['geo/g%04d'%j for j in s['ids']]:emit('ymy:'+f,addon,True)
        out.append(dict(**s,moved=before-after,distance=after,read=rec,oldHash=old['areas'][i]['source']['sha256'],views=eye,steps=r['steps']))
    menu+=[visible([pick('三园戏台','theatre'),pick('回总目','menu')])]
    emit('ymy:measure',menu)
    emit('ymy:menu',[visible([pick('戏场复尺','measure','gold'),text('沿两座扮戏楼、看戏殿和方台查间距。','gray')])],True)
    if packed:packed.close()
    report=dict(areas=out,points=sum(len(a['read']['pins'])for a in out),cells=sum(a['read']['source']['cells']for a in out),steps=sum(a['steps']for a in out))
    if src:assert json.loads(json.dumps(report))==readj(here/'world.json')
    save(here/('zip.json' if src else 'world.json'),report)
    print('PASS Gauge','zip' if src else 'world',report['points'],report['cells'],report['steps'],[a['distance']for a in out])
if __name__=='__main__':
    if '--old'in sys.argv:original()
    elif '--check'in sys.argv:verify(readonly=True)
    else:verify(*sys.argv[1:])
