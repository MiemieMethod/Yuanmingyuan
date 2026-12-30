"""验证建筑索引、出处、本体及就近站位。未建物不设到访指令。"""
from pathlib import Path
import re,sys,os,math,json,csv,hashlib,collections
from collections import Counter
import numpy as np
import cv2
from stage import W,L,ROOT,CACHE,arrays,ZONES
from compose import check,jsonout
from walk import read_grid
from anvil import LOW
from blockstates import NAME,PROP,mask,PLANT,LEAVES,SOLID,STAND,WATER,AIR
from evidence import checkref,readfile,library

VACANT=mask(lambda n:n in ('air','cave_air','void_air'))
AREAS=(*ZONES,'enclosure')
KIND='殿堂 楼阁 院落 亭榭 桥梁 园门 廊庑 居舍 寺观 土山 水工 舟船 石作 园地 其他'.split()
STATUSES='已建 概括 留白 异期'.split()
HIST='强 中 弱'.split()
R=(Path('tmp')/('audit'+CACHE.name.removeprefix('stage')))
def read_catalog():
    lib=library()
    allrows=[]
    for j,k in enumerate(AREAS,1):
        for i,q in enumerate(readfile(ROOT/'notes'/(k+'.inventory.json')),1):
            p,t,s,style,c=q['parent'],q['name'],q['status'],q['kind'],q['xz']
            assert 1<=p<=105 and t and not re.search(r'[\x00-\x1f]',t) and style in KIND and s in STATUSES and q['basis'] in HIST,(k,q)
            assert 25<=len(q['note'])<=85 and q['refs'],(k,q)
            assert (c is None and s in ('留白','异期')) or (isinstance(c,list) and len(c)==2 and 0<=c[0]<W and 0<=c[1]<L and all(type(v)==int for v in c)),(k,q)
            for r in q['refs']:checkref(r,lib)
            q.update(area=k,order=i)
            allrows.append(q)
    assert len(set((q['parent'],q['name'])for q in allrows))==len(allrows)
    assert {q['parent']for q in allrows}==set(range(1,106))
    allrows.sort(key=lambda t:(t['parent'],t['area']=='enclosure',t['order']))
    order=readfile(ROOT/'data/landmark-order.json')
    stable={tuple(p):j for j,p in enumerate(order)}
    assert len(stable)==len(order)
    actual={(q['parent'],q['name'])for q in allrows}
    assert not stable.keys()-actual,('缺少已交付的地物',stable.keys()-actual)
    allrows.sort(key=lambda q:stable.get((q['parent'],q['name']),len(order)))
    for i,q in enumerate(allrows,1):q['id']=i
    print('收录',len(allrows),dict(Counter(q['status']for q in allrows)),sum(len(q['refs'])for q in allrows),'条卷页',flush=True)
    return allrows,lib


COURTS68={'澄怀园北墙内横冈': (2189, 3176), '北二所东面双丘': (2085, 3224), '澄怀园近光楼南临湖冈': (2105, 3378), '澄怀园中所西北小冈': (2072, 3442), '澄怀园中所东南斜冈': (2147, 3464), '澄怀园湖西南临水冈': (2061, 3523), '澄怀园东所东北小冈': (2238, 3419), '澄怀园东峰临湖曲冈': (2202, 3491), '澄怀园南湖东小洲': (2228, 3530), '澄怀园南湖夹地长冈': (2190, 3580), '澄怀园东南墙外长冈': (2251, 3616), '澄怀园北墙西折角口': (2033, 3156), '澄怀园北墙': (2155, 3156), '澄怀园东北折墙': (2281, 3238), '扇面湖堤路东头越冈': (2252, 3616), '澄怀园东南冈下路': (2289, 3616), '澄怀园北二所': (2057, 3251), '藤花书屋': (2057, 3222), '澄怀园北一所': (2152, 3379), '近光楼': (2105, 3353), '近光楼五间游廊': (2124, 3349), '澄怀园东北头所': (2206, 3306), '澄怀园东北二所': (2205, 3234), '澄怀园东北三所': (2197, 3268), '澄怀园前所实录馆': (2158, 3300), '澄怀园后所': (2157, 3247), '澄怀园看守房': (2273, 3275), '澄怀园看守南院': (2273, 3318), '澄怀园中一所': (2124, 3476), '澄怀园中二所': (2103, 3465), '食笋斋': (2092, 3477), '借春阴馆': (2093, 3492), '澄怀园三间老屋': (2093, 3515), '澄怀园东所': (2210, 3451), '澄怀园云坞': (2190, 3464), '乐泉西舫': (2173, 3520), '澄怀园西南一所': (2010, 3546), '澄怀园西南二所车轿房': (2003, 3501), '藤花书屋前藤架': (2057, 3231), '食笋斋竹径与隔墙': (2083, 3499), '借春阴馆檐角海棠': (2087, 3496), '澄怀园东北院井': (2201, 3245), '澄怀园中所院井': (2130, 3512), '澄怀园三株杨': (2110, 3228), '澄怀园见山台与药坡': (2073, 3442), '澄怀园洗砚池畔盘石': (2058, 3441), '东峰下乐泉与乐池': (2179, 3498), '乐池西岸栏口': (2171, 3499), '澄怀园北部横巷': (2179, 3336), '澄怀园两湖间步径': (2068, 3473), '澄怀园临南湖门外石沿': (2094, 3542)}

WATERMARK68={'东峰下乐泉与乐池':('qichun',66,2179,3498,0),'扇面湖东股入翰林园水口':('qichun',65,2006,3598,2),'近春园北横河东段':('enclosure',65,5418,2784,0),'近春园东邻曲水西汊':('enclosure',62,5424,2902,0)}
def full_objects62(changes):
    # 大范围自然水岸按三十一格分片施工。每片须有实改。同一项下只有移树而无实心的新格不能单独充当落点。
    parts=collections.defaultdict(list)
    for zone,what,group in changes:
        if what not in WATERMARK68 and what not in COURTS68:
            yield zone,what,group
            continue
        assert group and all(v!=w for x,y,z,v,w in group)
        if what=='乐池西岸栏口':
            # 同一片 31×31 施工窗兼有岸栏和南部水面，按水格分别回到乐池。
            wet=[row for row in group if row[4]==WATER]
            assert len(wet)>0 and max(row[1]for row in wet)==66
            parts[zone,'东峰下乐泉与乐池'].extend(wet)
            group=[row for row in group if row[4]!=WATER]
            assert group
        parts[zone,what].extend(group)
    for (zone,what),all0 in parts.items():
        assert len({(x,y,z)for x,y,z,v,w in all0})==len(all0)
        if what in COURTS68:
            x0,z0=COURTS68[what]
            assert zone=='qichun'
            if what not in WATERMARK68:
                yield zone,what,all0
                continue
        expected,level,x0,z0,r0=WATERMARK68[what]
        assert zone==expected and any(j==level and v!=w==WATER and abs(u-x0)+abs(z-z0)<=r0 for u,j,z,v,w in all0)
        yield zone,what,all0

def finish_matches(A):
    # 保存原砌格与饰面格的双向对照，旧堂与院墙限于4种逐格登记的表面施工。
    logs=CACHE/'finish69.json'
    if A is None or not logs.is_file():return {}
    import hashlib
    ledger=readfile(logs);assert set(ledger)=={'roof69','eaves69','bottom69','lattice69'}
    panes=readfile(CACHE/'edge62-objects.json')
    wanted={(u,j,v):w for _,name,edits in panes if name in COURTS68 for u,j,v,b,w in edits if w!=A[v,j-LOW,u]}
    if not wanted:return {}
    marks=np.array([(z*144+y-LOW)*W+x for x,y,z in wanted],dtype='i8')
    found={}
    for code in ledger:
        with np.load(CACHE/(code+'.npz'),allow_pickle=False)as f:ed=f['edits']
        assert len(ed)==ledger[code]['cells'] and hashlib.sha256(ed.tobytes()).hexdigest()==ledger[code]['sha256']
        ids=(ed[:,2].astype('i8')*144+ed[:,1]-LOW)*W+ed[:,0]
        for x,y,z,b,w in ed[np.isin(ids,marks,kind='sort')].tolist():
            key=x,y,z
            assert key not in found and wanted[key]==b and w==A[z,y-LOW,x]
            found[key]=(b,w)
    assert set(found)==set(wanted),list(set(wanted)-set(found))[:5]
    return found

def structure(rows,A=None):
    surfaces=finish_matches(A)
    height=np.zeros((L,W),'u1')
    near=[]
    for k in AREAS:
        check()
        x,y,z,i=arrays(k)
        solid=~VACANT[i]&(i!=WATER)&(y>=61)&~PLANT[i]&~LEAVES[i]
        h=np.zeros_like(height)
        np.maximum.at(h,(z[solid],x[solid]),y[solid].astype('u1'))
        # 北远山村水关在地形和设色后按旧岸叠砌，分区 npz 里尚没有。
        # 只采纳最终网格中逐格吻合的实体。底部保留的天然土层不计为券石。
        if k=='enclosure' and A is not None and any(v['name']=='北远山村东南水关' for v in rows):
            from village_gate import _geometry
            from blockstates import sid
            late=_geometry()
            for (u,y0,v),name in late.blocks.items():
                if y0<65:continue
                state=sid(name)
                if state!=A[v,y0-LOW,u] or VACANT[state] or state==WATER or PLANT[state] or LEAVES[state]:continue
                h[v,u]=max(int(h[v,u]),y0)
        # 依最终地面逐段起砌的界墙只出现在合成后的格网中。
        # 用各柱已记墙帽檐石反查最后的实体。局部房柱压住墙端时，仍取该列原始结构。
        if k=='enclosure' and A is not None and (CACHE/'division-66.json').is_file():
            from blockstates import sid
            for row in readfile(CACHE/'division-66.json')['walls']:
                for u,v,_,y0,wet in row['cells']:
                    for t in (y0+1,y0):
                        if A[v,t-LOW,u] in (sid('polished_deepslate'),sid('stone_bricks')):
                            h[v,u]=max(int(h[v,u]),t)
                            break
        # 暗涵、墙中门和贴岸桥在合成后施工，登记只取成品与落料表相符的硬质方块。
        if k=='enclosure' and A is not None and (CACHE/'canal59-real.json').is_file():
            from blockstates import sid
            for u,j,v,i0 in readfile(CACHE/'canal59-real.json'):
                if j<65 or int(A[v,j-LOW,u])!=i0:continue
                if VACANT[i0] or i0==WATER or PLANT[i0] or LEAVES[i0] or NAME[i0]in ('dirt','grass_block','moss_block','clay','sand'):continue
                h[v,u]=max(int(h[v,u]),j)
            # 横岗西口既有九列石路。表中是路，核地形层道路标识及实地铺石。
            if any(r['name']=='西垣横岗北垣脚路'for r in rows):
                with np.load(CACHE/'regrade.npz') as a:lanes=a['lanes']
                with np.load(CACHE/'path-grade.npz') as a:
                    points=a['address'];grades=a['after']
                for u,v in ((u,v)for v in range(966,980)for u in range(96,105)):
                    j0=v*W+u;idx=int(np.searchsorted(points,j0))
                    if idx>=len(points)or points[idx]!=j0 or not lanes[v,u]:continue
                    y0=(int(grades[idx])+31)//32-1
                    if NAME[int(A[v,y0-LOW,u])] in ('andesite','stone','stone_bricks','smooth_stone','polished_andesite','gravel'):
                        h[v,u]=max(int(h[v,u]),y0)
        if k=='qichun' and A is not None and any(v['name']=='卧云轩岛西窄堤' for v in rows):
            # 只计已施工的硬铺面、石栏与梁柱。重新读取成品，泥沙、植被与开挖量不作实体。
            for u,j,v,i0 in readfile(CACHE/'southeast60-real.json'):
                if j<65 or int(A[v,j-LOW,u])!=i0:continue
                if VACANT[i0] or i0==WATER or PLANT[i0] or LEAVES[i0]:continue
                if NAME[i0] in ('dirt','grass_block','moss_block','clay','sand','gravel','coarse_dirt','mud','rooted_dirt'):continue
                h[v,u]=max(int(h[v,u]),j)
            # 正觉寺东南横墙归围墙分区，过水口在绮春园名下。逐格复核七列明水和券顶。
            if any(v['name']=='正觉寺东南墙下水关' for v in rows):
                assert np.all(A[3404,65-LOW,3459:3466]==WATER)
                xp,yp,zp,ip=arrays('enclosure')
                frame=(xp>=3458)&(xp<=3466)&(zp>=3401)&(zp<=3408)&(yp>=66)&(yp<=80)&~VACANT[ip]
                for u,j,v,i0 in zip(xp[frame],yp[frame],zp[frame],ip[frame]):
                    if int(A[v,int(j)-LOW,u])!=int(i0) or i0==WATER or PLANT[i0] or LEAVES[i0]:continue
                    h[v,u]=max(int(h[v,u]),int(j))
                assert h[3404,3462]==78
        # 园外诸门、桥、叠山在地面定稿后才落格。以竣工清单及网格的同址实物核名。
        if A is not None and (CACHE/'edge61-real.json').is_file():
            if k in ('qichun','lake'):
                for u,j,v,i0 in readfile(CACHE/'edge61-real.json'):
                    if not ((v>2700 and k=='qichun') or (k=='lake' and 2176<=u<=2303 and 1930<=v<=2030)):continue
                    if j<61 or int(A[v,j-LOW,u])!=i0:continue
                    if VACANT[i0]or i0==WATER or PLANT[i0]or LEAVES[i0]:continue
                    if NAME[i0] in ('dirt','grass_block','moss_block','clay','sand','gravel','coarse_dirt','mud','rooted_dirt','stone','tuff'):continue
                    h[v,u]=max(int(h[v,u]),j)
            if k=='north':
                # 武圣祠山坳土石与房间隶旧分区围墙生成。按对应木屋和小院实际落点回读。
                xp,yp,zp,ip=arrays('enclosure')
                keep=(xp>=2731)&(xp<=2750)&(zp>=176)&(zp<=188)&(yp>=69)&~VACANT[ip]
                for u,j,v,i0 in zip(xp[keep],yp[keep],zp[keep],ip[keep]):
                    if int(A[v,int(j)-LOW,u])!=int(i0) or i0==WATER or PLANT[i0]or LEAVES[i0]:continue
                    h[v,u]=max(int(h[v,u]),int(j))
                assert h[182,2735]>=83
            # 其余独立施工段只按指定实体识别，不借邻区屋顶、坡土或裸岩计算距离。
            markers={
                'europe':[(5182,705,7,67,72,'smooth_stone stone_brick_slab stone_bricks'),(5185,800,7,67,72,'smooth_stone stone_brick_slab stone_bricks')],
                'west':[(3112,2233,13,63,79,'stone_bricks dark_oak_log dark_oak_planks dark_oak_slab')],
                'enclosure':[(3296,1819,8,69,78,'polished_andesite deepslate_tiles dark_oak_log stone_bricks'),(1484,2540,5,66,67,'stone_bricks'),(3395,824,4,68,68,'packed_mud coarse_dirt gravel andesite polished_andesite')],
                'qichun':[(1755,3615,8,67,70,'smooth_stone stone_bricks polished_andesite')],
            }
            for cx,cz,span,lo,hi,mats in markers.get(k,[]):
                types=set(mats.split());count=0
                for u in range(cx-span,cx+span+1):
                    for v in range(cz-span,cz+span+1):
                        for j in range(lo,hi+1):
                            if NAME[int(A[v,j-LOW,u])]in types:
                                h[v,u]=max(int(h[v,u]),j);count+=1
                assert count>4,(k,cx,cz,count)
        # 对应施工段内新增的土岗、石岸和涵口逐格复核。短汊等水面只由挖通的实水和新砌护岸定位。
        if A is not None and (CACHE/'edge62-objects.json').is_file():
            for zone,what,changed in full_objects62(readfile(CACHE/'edge62-objects.json')):
                if k!=zone:continue
                assert any(q['area']==k and q['name']==what for q in rows),what
                count=0
                for u,j,v,before,after in changed:
                    if what in COURTS68:
                        assert before!=after,(what,u,j,v)
                        if after!=int(A[v,j-LOW,u]):
                            b,w=surfaces[u,j,v]
                            assert b==after and w==int(A[v,j-LOW,u])
                            after=w
                    if what in WATERMARK68:
                        assert after==int(A[v,j-LOW,u]) and before!=after
                        if after==WATER and j==WATERMARK68[what][1]:
                            assert int(A[v,j+1-LOW,u])!=WATER
                            h[v,u]=max(int(h[v,u]),j)
                            count+=1
                            continue
                    if (zone,what) in (('enclosure','近春园东邻西汊南折水尾'),('enclosure','近春园东邻西汊过桥南接水')) and j==62 and after==WATER:
                        assert before!=after and A[v,j-LOW,u]==after and A[v,j+1-LOW,u]!=WATER
                        h[v,u]=max(int(h[v,u]),j);count+=1
                        continue
                    if after!=int(A[v,j-LOW,u]) or before==after or j<63 or PLANT[after] or LEAVES[after]:continue
                    if after==WATER:
                        if j!=65:continue
                    elif VACANT[after]:continue
                    h[v,u]=max(int(h[v,u]),j)
                    count+=1
                if not count and (zone,what)in [('palace','藤影花丛'),('lake','镂月开云'),('north','紫碧山房东麓菜畦与果树')]:
                    # 单独移栽的片区逐格对应成品，但不把树叶或蕨类当作可站的屋顶。
                    assert changed and all(b!=w and A[z,y-LOW,x]==w and (PLANT[w]or LEAVES[w]) for x,y,z,b,w in changed)
                    continue
                assert count>0,(what,zone)
        np.maximum(height,h,out=height)
        d=cv2.distanceTransform(np.asarray(h==0,'u1'),cv2.DIST_L2,5)
        for r in rows:
            if r['area']!=k or r['status']not in ('已建','概括'):continue
            x,z=r['xz']
            r['gap']=round(float(d[z,x]),2)
            if r['gap']>7:near.append((r['id'],r['name'],r['xz'],r['gap']))
    print('标注距本分区最近实体超过七格',len(near),near[:36],flush=True)
    return height


# Use intact full blocks. Exclude partial collision shapes, snow, water, even small plants at arrival.
PAD=mask(lambda s:s in ('grass_block dirt stone_bricks polished_andesite smooth_stone andesite stone tuff moss_block '
    'gravel coarse_dirt packed_mud mossy_cobblestone cobblestone cut_sandstone smooth_sandstone polished_diorite '
    'smooth_quartz quartz_bricks granite polished_granite dark_prismarine polished_deepslate quartz_block '
    'polished_blackstone_bricks mossy_stone_bricks bricks polished_blackstone sand terracotta clay rooted_dirt').split()
    or s.endswith(('_planks','_terracotta','_concrete','_wool'))) & STAND & SOLID
SCREEN=PLANT|VACANT|mask(lambda s:s=='air' or s.endswith(('_glass_pane','_glass','_carpet','_torch','_sign','_banner','_button','_pressure_plate')))
ROUGH=mask(lambda s:s in ('grass_block','moss_block','dirt','rooted_dirt','gravel','sand','stone','clay','tuff'))
def walking(a,A):
    with np.load(a/'paths.npz')as data:
        yy=data['height'];grid=data['grid'];sections=data['components'];counts=data['counts']
    # Include sizable islands served by the new directory even where there was no primary station.
    walk=(np.isin(grid,np.unique(sections))|(counts[grid]>=3200)) & (grid>0)&(yy>=65)&(yy<=114)
    valid=np.zeros_like(walk);openair=np.zeros_like(walk)
    for top in range(0,L,288):
        check()
        z,x=np.nonzero(walk[top:top+288]);z+=top
        y=yy[z,x].astype('i4')-LOW
        can=PAD[A[z,y-1,x]]&VACANT[A[z,y,x]]&VACANT[A[z,y+1,x]]
        valid[z,x]=can
        openair[z,x]=VACANT[A[z,y+2,x]]&VACANT[A[z,y+3,x]]
    wide=cv2.boxFilter(valid.astype('u1'),cv2.CV_16U,(3,3),normalize=False,borderType=cv2.BORDER_CONSTANT)
    return valid,yy,grid,wide,openair,set(map(int,sections))


sizes={'殿堂':26,'楼阁':30,'院落':23,'亭榭':17,'桥梁':20,'园门':20,'廊庑':15,'居舍':21,'寺观':27,'土山':29,'水工':19,'舟船':21,'石作':10,'园地':23,'其他':15}
building=('殿堂','园门','楼阁','寺观','亭榭','廊庑','居舍','院落')
# Confirmed approaches on historical axes. Keep distinct from principal, landscape-scale arrivals.
pinned={
 (1,'圆明园大宫门'):(1296,2703,77.5),
 (1,'宫门月台与铜狮'):(1296,2713,72),
 (1,'东朝房'):(1335,2728,74.1),
 (1,'西朝房'):(1257,2728,74.1),
 (1,'宫前大影壁'):(1280,3038,75),
 (1,'宫前御路与横石路'):(1284,2976,69.2),
 (1,'挡众木'):(1281,3236,69.7),
 (1,'朝房前后水沟及影壁前曲水'):(1296,3062,66.9),
 (2,'出入贤良门'):(1296,2531,77),
 (2,'宫门内三平桥'):(1296,2574,71.5),
 (2,'弓形内河'):(1318,2546,68.3),
 (2,'东顺山值房'):(1336,2527,74.1),
 (2,'二宫门前东西朝房'):(1332,2595,74.2),
 (2,'内转角朝房'):(1368,2596,74.2),
 (3,'正大光明殿'):(1296,2467,80),
 (3,'正大光明殿御座'):(1296,2427,74.6),
 (27,'曲院风荷'):(1868,1737,66.25),
 (27,'金鳌玉蝀桥'):(1864,1830,71),
 (27,'曲院风荷湖南船坞'):(1923,2178,76.85),
 (40,'大北门前院与跨河桥'):(1976,23,71.8),
 (52,'广育宫'):(2828,1904,89.5),
 (81,'线法山'):(4382,648,91),
 (81,'山顶八角亭'):(4446,648,101.5),
 (97,'喜雨山房记碑'):(2942,2431,71.25),
 (97,'烟雨楼'):(2983,2303,80),
 (98,'卧云轩'):(3204,2706,74.51)
}
def direction(q,H,grade,top):
    if q['kind'] not in building:return (0,0)
    direct=re.search(r'(?:朝|面向|面朝|向)([东西南北])(?![东西南北])|(?<![东西南北])([东西南北])向',q['note'][:40])
    if direct:
        return {'东':(1,0),'西':(-1,0),'南':(0,1),'北':(0,-1)}[direct.group(1) or direct.group(2)]
    # Infer orientation using eave extent only when a long facade can be distinguished.
    x,z=q['xz'];h=max(grade+3.5,min(grade+9,top-2))
    lengths=[]
    for axis in (0,1):
        roof=H[z,x-20:x+21] if axis==0 and x>=20 else (H[z-20:z+21,x] if axis==1 and z>=20 else [])
        extent=[]
        if len(roof)==41:
            for row in (roof[20:],roof[20::-1]):
                holes=np.flatnonzero(row<h)
                extent.append(holes[0]if len(holes) else 21)
        lengths.append(sum(extent))
    if lengths[0]>lengths[1]*1.3+2:return (0,.65)
    if lengths[1]>lengths[0]*1.3+2:return (.4,0)
    return (0,.24)
def assess(A,eye,x,t,z):
    u,y,v=eye
    n=max(14,int(np.linalg.norm([u-x,y+1.62-t,v-z])*4)+1)
    p=np.arange(1,n+1)/n
    ray=A[np.floor(v+.5+(z-v)*p).astype('i4'),np.floor(y+1.62+(t-y-1.62)*p).astype('i4')-LOW,np.floor(u+.5+(x-u)*p).astype('i4')]
    hit=np.flatnonzero(~SCREEN[ray])
    j=hit[0] if len(hit) else n-1
    return p[j]*math.hypot(u-x,v-z),NAME[ray[j]]

def choose(q,H,A,maps):
    valid,yy,grid,wide,air,served=maps
    x,z=q['xz'];kind=q['kind']
    # Check physical water surfaces separately from solid columns. Mark the target at the actual feature.
    wet=A[z,65-LOW,x]==WATER
    q['water']=bool(wet)
    R0=max(5,round(min(q['gap']+1,10)))
    sub=H[max(0,z-R0):z+R0+1,max(0,x-R0):x+R0+1]
    top=int(sub.max())
    if q['gap']>7:
        assert wet or q['gap']<14,(q['id'],q['name'],q['gap'])
    target_y=max(68, min(top-.75,71+(top-71)*.39))
    if (kind in ('水工','桥梁','园地') and wet and top<74)or(top<66 and wet):target_y=66.25
    elif kind=='桥梁':target_y=min(target_y,71)
    elif kind=='石作':target_y=min(target_y,75)
    region=np.s_[max(z-8,0):z+9,max(x-8,0):x+9]
    floor_near=yy[region][valid[region]]
    grade=float(np.median(floor_near)) if floor_near.size else 69.
    if not wet and grade>73 and kind!='土山':
        target_y=max(target_y,min(float(top)-.5,grade+(1.25 if kind in ('桥梁','石作')else 3.75)))
    if not wet and kind=='石作' and top<71:target_y=max(68.75,min(top+.25,71.))
    # Search several concentric bands. Ray tests discard intervening walls, foliage and roof eaves.
    aim=sizes[kind]+min(15,max(0,top-84)*.35)
    if wet and kind=='桥梁':
        target_y=max(target_y,min(71.,max(68.8,top-1.25)))
    house=kind in building
    orient=direction(q,H,grade,top)
    if house and top>grade+4:
        target_y=grade+max(3.65,(top-grade)*.415)
    pin=pinned.get((q['parent'],q['name']))
    if pin:
        target_y=pin[2]
        aim=math.hypot(pin[0]-x,pin[1]-z)
    best=None
    for R in sorted(set((max(29,int(aim*1.75)) if not pin else int(aim+7),max(63,int(aim+7)),114,198))):
        x0,z0=max(0,x-R),max(0,z-R)
        vz,vx=np.nonzero(valid[z0:z+R+1,x0:x+R+1])
        u,v=vx+x0,vz+z0
        dist=np.hypot(u-x,v-z)
        ok=(dist>=3.1)&(dist<=R)&(wide[v,u]>=3)
        if not ok.any():continue
        u,v=u[ok],v[ok];ds=dist[ok]
        d=np.abs(ds-aim)
        # Preserve cardinal and slightly diagonal views as well as nearby rooms.
        angles=np.arctan2(v-z,u-x)
        sector=np.floor((angles+math.pi)*36/math.pi).astype('i4')
        h=yy[v,u].astype('i4')
        floor=A[v,h-1-LOW,u]
        score=(d*.18+(9-wide[v,u].astype('i4'))*.25+ROUGH[floor]*1.65+
               ~air[v,u]*1.75+np.abs(h-grade)*.18+np.abs(np.sin(angles*2))*.48)

        # Prefer front courtyards and exposed paths. Rays above and to either side
        # reject narrow peepholes, eave edges, and the inside of a neighbouring room.
        if house:
            dx,dz=orient
            align=(dx*(u-x)+dz*(v-z))/ds
            ceiling=H[v,u]>=h+4
            score+=ceiling*4.9-(align*1.36+np.abs(align)*2.45)
        elif kind not in ('石作','其他'):
            score+=(H[v,u]>=h+4)*2.1
        if pin:score+=np.hypot(u-pin[0],v-pin[1])*.48
        if len(u)>720:
            lane=sector*10+np.clip((ds/aim*3).astype('i4'),0,8)
            order=np.lexsort((score,lane))
            first=np.r_[True,np.diff(lane[order])!=0]
            idx=order[first]
            idx=np.unique(np.r_[idx,np.argsort(score,kind='stable')[:180]])
            u,v,ds,h,score=[a[idx]for a in (u,v,ds,h,score)]


        # Sample every 0.52 block or closer along a 3D ray. Measure unobstructed distance
        # and the gap of the first obstruction to the intended part of the landmark.
        yu=h+1.62
        dy=target_y-yu
        m=max(9,int(np.hypot(ds,dy).max()*2)+1)
        ts=(np.arange(1,m+1,dtype='f')/m)[None,:]
        cx=np.floor(u[:,None]+.5+(x-u[:,None])*ts).astype('i4')
        cz=np.floor(v[:,None]+.5+(z-v[:,None])*ts).astype('i4')
        cy=np.floor(yu[:,None]+dy[:,None]*ts).astype('i4')
        ray=A[cz,cy-LOW,cx]
        close=~SCREEN[ray]
        hit=np.where(close.any(axis=1),np.argmax(close,axis=1),m-1)
        hval=ray[np.arange(len(u)),hit]
        span=(hit+1)*ds/m
        remain=ds-span
        # A hall is expected to screen its own centre. Its nearer facade is the subject.
        keep=np.clip(remain/aim,0.,3)
        off=np.maximum(0,remain-(.68*aim if kind in ('殿堂','园门','楼阁','寺观','院落','居舍')else .29*aim))
        plants=LEAVES[hval]|PLANT[hval]
        score+=off*.6+np.maximum(0,aim*.54-span)*.85+plants*20+np.maximum(0,3.9-span)*9+keep*.52
        score+=np.abs(np.degrees(np.arctan2(dy,ds)))*.017

        if house or kind in ('土山','园地','桥梁','水工','舟船'):
            # Test projected flanks, well inside the subject's visual angle.
            for side,dip in ((-.21,-.04),(.21,-.04),(0,.23)):
                length=aim*side
                nx=np.clip(np.floor(u[:,None]+.5+((x-u)-(z-v)/ds*length)[:,None]*ts).astype('i4'),0,W-1)
                nz=np.clip(np.floor(v[:,None]+.5+((z-v)+(x-u)/ds*length)[:,None]*ts).astype('i4'),0,L-1)
                ny=np.floor(yu[:,None]+(dy+aim*dip)[:,None]*ts).astype('i4')
                hit=~SCREEN[A[nz,ny-LOW,nx]]
                reach=(np.where(hit.any(axis=1),np.argmax(hit,axis=1),m-1)+1)*ds/m
                score+=np.maximum(0,np.minimum(ds*.52,aim*.42)-reach)*.38
            if house:score+=np.clip((.72*aim-span)*.14,0,2.6)
        if pin:
            radial=np.hypot(u-pin[0],v-pin[1])
            fi=np.argmin(radial+np.maximum(0,3.6-span)*10+score*.11)
            if radial[fi]<=5.5 and span[fi]>=3.7:
                best=(float(score[fi]),int(u[fi]),int(h[fi]),int(v[fi]),float(span[fi]),float(ds[fi]),str(NAME[hval[fi]]),target_y)
                q['axis']=True
                break
        i=np.argmin(score)
        if best is None or best[0]>score[i]:
            best=(float(score[i]),int(u[i]),int(h[i]),int(v[i]),float(span[i]),float(ds[i]),str(NAME[hval[i]]),target_y)
        if best[0]<7 or best[4]>=6 and best[0]<11:break
    assert best is not None,(q['id'],q['name'],x,z)
    cost,u,y,v,view,d,front,t=best
    view,front=assess(A,(u,y,v),x,t,z)
    yaw=round(math.degrees(math.atan2(u-x,z-v)),1)
    pitch=round(math.degrees(math.atan2(y+1.62-t,d)),1)
    # Relative to the player's eye, looking at the horizontal centre of the target column.
    assert valid[v,u] and wide[v,u]>=3 and u!=0 and v!=0
    base=A[v,y-1-LOW,u]
    assert VACANT[A[v,y-LOW:y+2-LOW,u]].all() and PAD[base]
    q['place']=[u,y,v,yaw,pitch]
    q['view']=[round(view,2),round(d,2),round(cost,2),front,round(t,2),int(grid[v,u])]
    q['pad']=NAME[base]
    q['detached']=int(grid[v,u]) not in served


def handviews(rows,H,A,maps):
    valid,yy,grid,wide,air,served=maps
    index={(q['parent'],q['name']):q for q in rows}
    accepted=set(); rejects=[];actions=[]
    access_proofs=[]
    for area in AREAS:
        file=ROOT/'notes'/f'{area}.angles.json'
        if not file.is_file():continue
        for trial in readfile(file):
            check()
            key=trial['parent'],trial['name']
            if key in accepted or key not in index or index[key]['area']!=area:
                rejects.append((key,'名称或分区不匹配'))
                continue
            q=index[key]
            if not q.get('place'):
                rejects.append((key,'地物未建'))
                continue
            eye=trial['eye'];u,y,v=eye
            x,t,z=trial['aim']
            assert len(trial['check'])>5 and all(type(i)==int for i in eye)
            if not (0<x<W-1 and 0<z<L-1 and 52<t<165 and 1<=u<W-1 and 1<=v<L-1 and (65<=y<=140 or (y==64 and 'access' in trial))):
                rejects.append((key,'坐标超界'))
                continue
            component=int(grid[v,u])
            if 'deck' in trial:
                # 独立小舟不与陆地连通。两处甲板各核实三格支承和往返直线，不混入陆路连通域。
                from walkshape import Walkable,corners
                alt=trial['deck']
                assert q['kind']=='舟船' and q['parent']==57
                assert {tuple(eye),tuple(alt)}=={(2753,67,1381),(2737,67,1381)}
                for ax,ay,az in (eye,alt):
                    strip=A[az-1:az+2,ay-1-LOW:ay+2-LOW,ax-1:ax+2]
                    foot=PAD[strip[:,0,:]]&VACANT[strip[:,1,:]]&VACANT[strip[:,2,:]]
                    assert foot[1,1] and np.count_nonzero(foot)>=3
                vessel=Walkable(A[1372:1392,60-LOW:82-LOW,2724:2768],2724,1372,60)
                line=vessel.line([tuple(alt),tuple(eye)])
                assert len(line)==17 and vessel.reverse(line) and min(t[1] for t in line)==66.
                access_proofs.append(dict(id=q['id'],name=q['name'],eye=eye,steps=len(line)-1,route=corners(line)))
            elif 'access' in trial:
                # 单层行走图未必记录室内夹层。另用原版碰撞面核验上下楼路径。
                from walkshape import Walkable,corners
                sx,sy,sz=trial['access']
                left=min(sx,u)-19
                right=max(sx,u)+20
                top=min(sz,v)-(32 if q["id"]==86 else 18)  # 富春楼梯口在北窗下
                bottom=max(sz,v)+19
                h=y-LOW
                strip=A[v-1:v+2,h-1:h+2,u-1:u+2]
                support=PAD[strip[:,0,:]]&VACANT[strip[:,1,:]]&VACANT[strip[:,2,:]]
                safe=bool(support[1,1]) and np.count_nonzero(support)>=3
                connected=valid[sz,sx] and int(yy[sz,sx])==sy and int(grid[sz,sx]) in served
                if safe and connected:
                    test=Walkable(A[top:bottom,60-LOW:120-LOW,left:right],left,top,60)
                    path=test.between((sx,sy,sz),tuple(eye))
                    if path and test.reverse(path):
                        component=int(grid[sz,sx])
                        access_proofs.append(dict(id=q['id'],name=q['name'],eye=eye,steps=len(path)-1,route=corners(path)))
                    else:safe=False
                if not (safe and connected):
                    rejects.append((key,'楼层通路未证实',eye,int(yy[v,u]),int(wide[v,u]),int(connected)))
                    continue
            elif not valid[v,u] or yy[v,u]!=y or wide[v,u]<3:
                rejects.append((key,'非安全落脚',eye,int(yy[v,u]),int(wide[v,u])))
                continue
            d=math.hypot(u-x,v-z)
            if d<1 or d>300:
                rejects.append((key,'距离',d))
                continue
            view,front=assess(A,eye,x,t,z)
            if view<1.9:
                rejects.append((key,'视线被挡',eye,round(view,2),front))
                continue
            yaw=round(math.degrees(math.atan2(u-x,z-v)),1)
            pitch=round(math.degrees(math.atan2(y+1.62-t,d)),1)
            base=A[v,y-1-LOW,u]
            assert VACANT[A[v,y-LOW:y+2-LOW,u]].all() and PAD[base]
            accepted.add(key)
            actions.append(dict(id=q['id'],area=area,parent=q['parent'],name=q['name'],old=q['place'],**{k:trial[k]for k in ('eye','aim','check')}))
            q.update(place=[u,y,v,yaw,pitch],aim=[x,t,z],framed=True,
                     view=[round(view,2),round(d,2),0,front,round(t,2),component],
                     pad=NAME[base],detached=component not in served)
    jsonout(R/'stair-routes.json',access_proofs)
    jsonout(R/'framing.json',dict(used=actions,skipped=rejects))
    print('分区手选视点',len(accepted),'未采纳',len(rejects),rejects[:9],flush=True)

def write_report(rows,lib,pts,out):
    check()
    out.mkdir(exist_ok=True,parents=True)
    title={p['no']:p['name']for p in pts}
    with (out/'建筑与地物索引.csv').open('w',encoding='utf-8-sig',newline='')as f,(out/'地物资料定位.csv').open('w',encoding='utf-8-sig',newline='')as r:
        w=csv.writer(f);links=csv.writer(r)
        w.writerow(['地物号','所属景号','主景','地物或成组构筑','类别','表现','依据','本体 X','本体 Z','到访命令','落脚 X','脚底 Y','落脚 Z','朝向','俯仰','取舍与限度','资料定位数'])
        links.writerow(['地物号','主景','地物或成组构筑','卷册序号','文件页','相对路径','定位依据'])
        for q in rows:
            check()
            n,p=q['id'],q['parent']
            v=q.get('place')
            fn=f'/function ymy:geo/g{n:04d}' if v else ''
            w.writerow([n,p,title[p],q['name'],q['kind'],q['status'],q['basis'],*(q['xz'] or ('','')),fn,*(v or ['']*5),q['note'],len(q['refs'])])
            for i,t,comment in q['refs']:
                links.writerow([n,title[p],q['name'],i,t or '',lib[i]['file'],comment])
    jsonout(out/'register.json',rows)
    print('可到访',sum('place'in t for t in rows),'水面',sum(t.get('water',False)for t in rows),'最短视距',min(t['view'][0] for t in rows if 'view'in t))
    print('需复看',[(t['id'],t['name'],t['view'][:4])for t in rows if 'view'in t and (t['view'][0]<3 or t['view'][2]>=9)][:24])
def run():
    check()
    rows,lib=read_catalog()
    A=read_grid()
    H=structure(rows,A)
    checks=walking(R,A)
    for i,q in enumerate(rows):
        if not i%80:check()
        if q['status']in ('已建','概括'):choose(q,H,A,checks)
    handviews(rows,H,A,checks)
    import tour
    write_report(rows,lib,tour.prepare(),R)
if __name__=='__main__':run()
