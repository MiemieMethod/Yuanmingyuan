from pathlib import Path
import json,hashlib,sys,re,zipfile
from edition import guard,get,sha,copy,base,tmp,write
def check65(folder,checks,audit,registry,routes,decoded,full,run,summaryRoad,routePack):
    import os
    from edition import copy as original_copy
    def copy(p,q):
        guard()
        if p.is_relative_to(audit/sub) and p.stat().st_size>800000 and not q.exists():
            assert p.resolve()==p and q.resolve()==q and p.is_file() and q.is_relative_to(checks)
            q.parent.mkdir(exist_ok=True,parents=True)
            os.link(p,q)
        original_copy(p,q)
    sub='六处接岸与湖上行舟'
    assert (len(routes),len(registry),routePack['steps'],routePack['sites'])==(1865,1991,988954,1935)
    log=lambda k:(tmp/(k+'75.log')).read_text('utf-8-sig')
    tag='Yuanmingyuan_1860_v65'
    assert folder.name=='第六十五轮六处接岸与湖上行舟'
    assert decoded['chunks']==87627 and decoded['zip']=='b9c5330cd3f18d198b51fd747bd1b89a7988372be62314fc5a3be0e377c61e59'
    assert not any(any(r['jumps'])for r in routes)
    assert len(registry)==1991 and [sum(n['status']==s for n in registry)for s in ('已建','概括','留白','异期')]==[723,1212,20,36]
    assert all(registry[i-1]['place']for i in range(1980,1992))
    assert (full['mainPoints'],full['mainRoutes'],full['groups'])==(1904,1832,7)
    assert full['stations']==full['mainPoints']+31
    guides=get(tmp/'edition75/导览定稿.json')
    assert guides['n']==6930 and guides['bytes']==1270602255
    assert sum(x.startswith('谐奇趣/路线/')and x.endswith('-r.webp')for x in guides['files'])==44
    assert len(get(audit/'fountain/guide.json')['hashes'])==201
    assert 'PASS Xieqiqu offline guide 201' in log('ftGuide') and '44 reverse' in log('ftGuide')
    assert (summaryRoad['nodes'],summaryRoad['edges'],summaryRoad['crossings'],summaryRoad['strips'],summaryRoad['stripSteps'])==(247794,455996,32,140,11972)
    assert run['tests']==1074 and run['steps']==1299252 and run['downloads'][0]['returnSteps']==147 and run['downloads'][0]['guide']==1
    assert run['downloads'][0]['sha256']==sha(tmp/'field75/check1.csv')
    assert len(get(audit/'stone-slots.json')['rows'])==7
    assert 'PASS water' in log('gameRivers')
    assert 'PASS double view 480 535 221' in log('folio') and 'PASS double view 268 360 130' in log('side')
    sub='六处接岸与湖上行舟'
    body=audit/sub
    tally=get(body/'两版水位校验.json')
    assert (tally['columns'],tally['patches'],tally['thin'],tally['clearanceCount'],tally['changedPatches'])==(2203,303,[1052,0],0,0)
    assert sum(tally['bed'].values())==2203 and sha(body/'水下逐列.csv')==tally['csvSHA']
    assert sha(body/'临水平台八格旧砖与河床.csv')==tally['repairedSHA'] and len(tally['spans'])==97 and len(tally['historicRepairs'])==8 and not tally['bedRepairs']
    assert tally['field']['wetL']['total']==1628 and tally['field']['ways']['tiles']==1645
    assert tally['boat']['start']==[2329,66,788] and tally['boat']['end']==[2329,66,766]
    lens=get(body/'图证位置.json')
    assert tally['archives']==lens['source'] and tally['archives'][1]==decoded['zip']
    assert len(lens['lenses'])==480 and len(lens['proofs'])==535 and lens['images']==960
    for x in lens['lenses']:
        assert routes[x['line']-1]['name']==x['route'] and x['name']==registry[x['near']-1]['name']
        assert x['steps']==routes[x['line']-1]['steps'] and x['delta']>=0
    assert sum(x['delta']>5000 for x in lens['lenses'])==204
    assert len({x['line'] for x in lens['lenses']})==221
    side=get(body/'旧线位置.json')
    assert side['source']==lens['source']and len(side['lenses'])==268 and len(side['proofs'])==360
    extra=get(body/'回访位置.json')
    assert extra['source']==lens['source'] and len(extra['lenses'])==256 and len(extra['proofs'])==188
    assert 'PASS double view 256 188 172'in log('extraBook')and sha(body/'园路回访.html')in log('extraBook')
    assert len({k['key']for k in extra['lenses']+side['lenses']+lens['lenses']})==1004
    lines={q['line']for q in lens['lenses']+side['lenses']+extra['lenses']}
    assert set(range(1454,1866))<=lines
    for x in side['lenses']+extra['lenses']:
        assert routes[x['line']-1]['name']==x['route'] and registry[x['near']-1]['name']==x['name']
    for o,n in enumerate((64,65)):
        raw=tmp/'field75/旧线';m=get(raw/f'机位{n}.json')
        assert {q['key']for q in side['lenses']}==set(m)
        for q in side['lenses']:
            key=q['key'];v=m[key]
            assert v['camera']==q['camera'] and v['zip']==lens['source'][o] and sha(raw/f'{key}-{n+10}.webp')==v['sha256']
        copy(raw/f'机位{n}.json',checks/sub/f'旧线机位{n}.json')
        ext=tmp/('field74/旧线'if n==64 else 'field75/回访')
        xtra=get(ext/f'机位{n}.json')
        assert set(xtra)=={k['key']for k in extra['lenses']}
        for v in extra['lenses']:
            key=v['key'];rec=xtra[key]
            assert rec['camera']==v['camera'] and rec['zip']==lens['source'][o] and sha(ext/f'{key}-{n+10}.webp')==rec['sha256']
        copy(ext/f'机位{n}.json',checks/sub/f'回访机位{n}.json')
    copy(body/'回访位置.json',checks/sub/'回访位置.json')
    copy(body/'园路回访.html',checks/'园路回访.html')
    copy(body/(sub+'.html'),checks/(sub+'.html'))
    copy(body/'夹道与闸桥速览.html',checks/'夹道与闸桥速览.html')
    for p in [body/'图证位置.json',body/'两版水位校验.json',body/'机位64.json',body/'机位65.json',body/'水下逐列.csv',
              body/'临水平台八格旧砖与河床.csv',audit/'stone-slots.json',base/'data/relief60/fieldways.json',base/'data/relief60/bridge-decks64.json',
              base/'data/relief60/river-cameras65.json',base/'data/relief60/river-notes65.json']:
        copy(p,checks/sub/p.name)
    for d in run['downloads']:
        i=d['guide']
        assert sha(tmp/f'field75/check{i}.csv')==d['sha256']
        copy(tmp/f'field75/check{i}.csv',checks/f'步行网络/第{i}线回程.csv')
    assert [r['guide'] for r in run['downloads']]==list(range(1,1866))
    assert sum(r['returnSteps'] for r in run['downloads'])==494477
    assert {k['near']for k in lens['lenses']}=={v[-1] for v in get(base/'data/relief60/river-notes65.json')['cards']}
    wallTest=get(body/'墙线与水关校验.json')
    hills=get(body/'图录588山地核对.json')
    stations=get(body/'站位分组变化.json')
    for k in ['wallPhase','wallSigned','gameWall']:assert wallTest['hash']in log(k)
    assert wallTest['zip']==decoded['zip'] and wallTest['points']==19433 and wallTest['unique']==18923
    assert len(wallTest['lines'])==48 and all(not d['breaks'] and not d['void'] and not d['restarts']for d in wallTest['lines'])
    assert wallTest['samples']==441 and sum(wallTest['bed'].values())==441 and wallTest['sameGroup']
    assert sha(body/'48段墙身逐列.csv')==wallTest['wallCSV']and sha(body/'两闸七孔逐列.csv')==wallTest['waterCSV']
    assert hills['sources']==tally['archives'] and hills['raised']==1424823 and hills['soils']==1421755
    assert stations['main']==[1892,1904]and stations['separate']==[31,31]and stations['csv']==sha(body/'站位分组变化.csv')
    assert 'PASS wallsections 48 266 19433'in log('wallprint') and sha(body/'墙线与山势.html')in log('wallprint')
    copy(body/'墙线与山势.html',checks/'墙线与山势.html')
    for name in ('48段墙身逐列.csv','两闸七孔逐列.csv','墙线与水关校验.json','图录588山地核对.json','站位分组变化.csv','站位分组变化.json'):
        copy(body/name,checks/sub/name)
    assert [r[-1]for r in wallTest['lower']]==[3,3,7,13,5,13,5,5,3,29]and wallTest['minOverlap']==2
    slab=get(body/'坡口与梁下校验.json')
    assert slab['zip']==decoded['zip']and slab['ramps']['sha']==sha(body/'坡口半阶.csv')
    assert slab['ramps']['blocks']==131 and slab['ramps']['spots']==43 and slab['ramps']['moves']==524
    assert slab['ramps']['shore']==2 and slab['ramps']['transition']==129 and slab['added']['moves']==212
    assert slab['ru']['cols']==57 and len(slab['ru']['beams'])==5 and slab['ru']['head']==2
    assert slab['ride']['moves']==14930 and sum(slab['ride']['floor'].values())==3916
    assert slab['west']['water']==2667 and slab['bridge']['clear']==[2732,2741,2881,2887]
    assert slab['bridge']['sha']==sha(body/'环翠门东桥纵横.csv')
    for p in ['坡口与梁下校验.json','坡口半阶.csv','环翠门东桥纵横.csv']:copy(body/p,checks/sub/p)
    dpm=get(body/'故宫对读索引.json')
    assert dpm['catalog']==sha(body/'故宫图档清册.json')and dpm['html']==sha(body/'故宫图档对读.html')
    assert len(dpm['plates'])==315 and len(get(body/'故宫图档清册.json')['record'])==104
    assert 'PASS DPM 104 205 203 315' in log('dpmWeb')
    for p in ['故宫对读索引.json','故宫图档清册.json']:copy(body/p,checks/sub/p)
    copy(body/'故宫图档对读.html',checks/'故宫图档对读.html')
    assert (dpm['links'],dpm['register'])==(1706,109)
    sd=tally['sudi']
    assert (sd['columns'],sd['newWater'],sd['water'],sd['knees'])==(1989,0,1953,20)
    assert sd['sha']==sha(body/'苏堤桥廊水底与承木.csv')
    assert tally['underground'][0]['soil']==0 and tally['underground'][0]['water']==5457362
    assert tally['underground'][1] in log('gameWet')
    t=tally['inlet']
    assert t==get(tmp/'trial75/check/bridge72-game.json')
    assert len(t['boats'])==4 and all(x[-1]==3 for x in t['boats']) and len(t['feet'])==6
    assert len(t['reinstated'])==35 and t['pond']==161
    st=slab['stairs']
    assert (st['blocks'],st['spots'],st['moves'],len(st['courses']))==(24,5,72,12)
    assert st['sha']==sha(body/'成组石阶.csv')
    assert len(hills['untopped'])==691 and hills['fromOpen']==0
    assert len((audit/'方块实体换格.csv').read_text('utf-8-sig').strip().splitlines())==1
    for p in [body/'成组石阶.csv',body/'苏堤桥廊水底与承木.csv',audit/'方块实体换格.csv',audit/'方块实体两版定位.csv',body/'夹道与水口降坡.csv']:
        copy(p,checks/sub/p.name)
    print('PASS riverfolio',tally['field']['wetL']['total'],tally['columns'],len(lens['lenses']),wallTest['points'],hills['soils'])
    assert (hills['regraded']['blocks'],hills['regraded']['loweredDry'])==(698,635)
    assert hills['regraded']['sha']==sha(body/'夹道与水口降坡.csv')
    assert routePack['groups']==7 and full['mainPoints']==1904
    waterline=tally['walkWater']
    assert (waterline['moves'],waterline['count'])==(3339,3345)
    for phase in ['game','stage','signed']:
        lockfile=tmp/f'trial75/check/{phase}-locks72.json'
        assert waterline['lengths']==get(lockfile)
    assert waterline['sha']==sha(body/'六段过墙水路.csv')
    pieces=list(waterline['lengths'].values())
    assert [e['length']for e in pieces]==[2699,262,28,270,45,35]
    assert [[t['width'] for t in e['sections']] for e in pieces][1:]==[[11,11],[1],[5,5],[3],[3]]
    assert [a[1] for a in pieces[2]['steps']]==[68,68,67,67,66,66,65,65]
    assert sha(body/(sub+'.html'))in log('fast') and sha(body/'夹道与闸桥速览.html')in log('fast')
    landsteps=get(body/'夹道路面复读.json')
    wetsteps=get(body/'水线复读.json')
    assert len(landsteps['lines'])==442 and all(r['n']==routes[r['number']-1]['steps']for r in landsteps['lines'])
    assert landsteps['steps']==133188 and wetsteps['steps']==3339
    assert landsteps['source']==wetsteps['source']==lens['source']
    assert landsteps['csv']==sha(body/'四百四十二段园路旧位与净高.csv') and wetsteps['csv']==waterline['sha']
    assert landsteps['sha']==sha(audit/'linepack-land.json') and wetsteps['sha']==sha(audit/'linepack-water.json')
    assert {q['number']:q['maxRise']for q in landsteps['lines'] if q['maxRise']>.5}=={1634:.5625,1714:.5625,1737:.5625}
    assert all(r['maxRise']<=.6 and (r['cap']is None or r['cap']>=2) for r in landsteps['lines'])
    q=get(audit/'linepack-land.json')
    assert [(v['number'],i,p[:3])for v in q['lines']for i,p in enumerate(v['pts'])if p[6]>.5]==[(1634,232,[2597,70,2675]),(1634,284,[2598,68.9375,2676]),(1714,49,[1304,73.0625,2169]),(1714,53,[1303,72.5,2170]),(1737,74,[1232,72.0625,2077])]
    assert routes[1543]['paths'][0][110]==[3487,69,1574]
    assert all(routes[n-1]['paths'][0][-1]==routes[n]['paths'][0][0]for n in range(1257,1262))
    assert routes[1262]['paths'][0][-1]==routes[1259]['paths'][0][0]
    tracing=get(body/'岸线图层.json')
    assert tracing['stamp']==decoded['zip'] and tracing['flat']==2485 and tracing['size']==[5632,4096]
    for photo in tracing['maps']:
        assert sha(body/photo['file'])==photo['sha']
        copy(body/photo['file'],checks/sub/photo['file'])
    for name in ['六段过墙水路','三园水陆通行图']:
        p=body/(name+'.html')
        assert sha(p) in log('lineprint')
        copy(p,checks/p.name)
    for file in ['六段过墙水路.csv','四百四十二段园路旧位与净高.csv','夹道路面复读.json','岸线图层.json','水线复读.json']:
        copy(body/file,checks/sub/file)
    for file in ['lanes69.json','shoulders70.json','dpm-more65.json','river-cameras65.json','arc62.json','bank-stones62.json','shore62.json','paddle62.json','paving61.json','slope61.json','paving60.json','shore60.json']:
        copy(base/'data/relief60'/file,checks/sub/file)
    branch=get(body/'含晖园内外水格.json')
    assert branch['archives'][:2]==get(tmp/'audit70/园外石路与临水码头/含晖园内外水格.json')['archives'][:2] and branch['archives'][-1]==decoded['zip'] and branch['area']==182468
    ed=get(audit/'east-delta65.json')
    assert ed['sha']==lens['source'] and ed['area']==[182468,182468] and len(ed['points'])==0
    assert sum(q['lost'] for q in ed['blocks'])==0 and sum(q['new']for q in ed['blocks'])==0
    copy(audit/'east-delta65.json',checks/sub/'含晖与东溪两版增减.json')
    assert branch['separation']==[3,1,1,2,2] and branch['csv']==sha(body/'含晖园内外水格.csv')
    assert [s['n'] for s in branch['routes']]==[1240,42,48,24,24,270,1012]
    assert [s['old'] for s in branch['routes']]==[0,0,0,0,0,74,74] and all(q['v59']==0 for q in branch['routes'])
    assert sha(body/'含晖园内外水路.html')in log('eastcmp') and sha(audit/'east-check.json')in log('eastcmp')
    assert len((body/'含晖园内外水格.csv').read_text("utf-8-sig").splitlines())==2668
    copy(body/'含晖园内外水路.html',checks/'含晖园内外水路.html')
    for item in ['含晖园内外水格.csv','含晖园内外水格.json']:copy(body/item,checks/sub/item)
    print('PASS lines & water',len(pieces),landsteps['steps'],wetsteps['steps'],tracing['flat'])

    northbed=get(body/'两版全域水底.json')
    assert northbed['zips']==tally['archives'] and northbed['sha']==sha(body/'存档人工水底逐列.csv')
    oldbed,newbed=northbed['stats']
    assert oldbed['columns']==5458923 and newbed['columns']==5457362
    assert (newbed['added'],newbed['retired'])==(43,1604)
    assert sum(newbed['newBed'].values())==43 and len(northbed['removed'])==0
    bedpage=get(body/'水下构件查验.json')
    assert bedpage['source']==tally['archives'] and len(bedpage['cases'])==16
    assert (bedpage['artificial'],bedpage['bed'],bedpage['wood'],bedpage['removed'],bedpage['steps'])==(5204,5173,12,0,2)
    for name,h in bedpage['files'].items():
        assert Path(name).name==name and sha(body/name)==h
        copy(body/name,checks/sub/name)
    for name in ['水下构件查验.json','存档人工水底逐列.csv','两版全域水底.json']:copy(body/name,checks/sub/name)
    from_quay=audit/'东湖问渡'
    ferry=get(from_quay/'game.json')
    assert ferry==get(from_quay/'signed.json')==get(from_quay/'stage.json')
    assert ferry['land']['canLand'] and len(ferry['sweep'])==1276 and all(t['passed'] for t in ferry['checks'])
    assert [t['length'] for t in ferry['checks']]==[258.73,258.28,253.181]
    assert get(from_quay/'game-舟行.json')==get(from_quay/'install-舟行.json')
    copy(from_quay/'game.json',checks/sub/'东湖问渡泊岸与航线.json')
    copy(from_quay/'game-舟行.json',checks/sub/'东湖问渡存档指令.json')
    print('PASS bed',bedpage['artificial'],bedpage['wood'],bedpage['bed'],len(ferry['sweep']))
    ct=tmp/'trial75/check'
    joint=get(ct/'allway-game.json')
    for phase in ('trial','stage','signed'):
        assert get(ct/('allway-'+phase+'.json'))==joint
    assert (joint['one'],joint['round'],joint['branch'])==(6026,12052,72)
    assert joint['sha256']=='fafda3ea50bc67bd436e1db5068b7f31b4178c469b81d9aaa59db436e765fc03'
    assert routes[1364]['paths'][0][424]==registry[1873]['place'][:3]==[3395,69,831]
    for x,i,y,j in [[1365,0,828,2],[1365,0,479,64],[1365,421,479,485],[1365,465,1264,4],[1365,469,1263,0],[1365,1168,1260,0],[1366,0,1364,1043],[1453,0,1364,642],[1429,0,1363,493]]:
        assert routes[x-1]['paths'][0][i]==routes[y-1]['paths'][0][j]
    copy(ct/'allway-game.json',checks/sub/'绿油门至如园实走.json')
    cp=audit/'夹道和水口复看'
    m=get(cp/'game-eyes.json')
    assert len(m)==8 and m==get(cp/'stage-eyes.json')==get(cp/'signed-eyes.json')
    copy(cp/'game-eyes.json',checks/sub/'八处水口实走.json')
    copy(cp/'game/points.json',checks/sub/'夹道观察点.json')
    for i in range(3):copy(cp/f'game/set{i}.webp',checks/sub/f'夹道与水口{i+1}.webp')
    assert (newbed['unnatural'],newbed['open'],newbed['changes'])==(5204,4966,{})
    assert len(newbed['diff'])==0 and len(northbed['detail'])==19 and sha(body/'旧桩齐底十九列.csv')==northbed['detailSHA']
    assert sha(body/'河床与水下构件.html')in log('bedprint')
    assert slab['shore62']['slabs']==10 and slab['shore62']['moves']==584 and len(slab['shore62']['shift'])==5
    assert hills['surface']==1408607 and hills['stacks']==2622 and hills['wet']==0
    assert len({r['near']for r in lens['lenses']})==266
    assert {156,1771,1769,1770,1874,*range(1980,1992)}<={r['near']for r in lens['lenses']}
    cameras=get(base/'data/relief60/river-cameras65.json')
    assert len(cameras)==480 and len({tuple(t)for t in cameras.values()})==480
    indexed={r['key']:r for r in lens['lenses']}
    for ind,v in enumerate((64,65)):
        links=get(body/f'机位{v}.json')
        assert indexed.keys()==links.keys()==cameras.keys()
        for key,info in links.items():
            assert info['zip']==lens['source'][ind] and info['camera']==cameras[key]==indexed[key]['camera']
            assert sha(body/f'帧/{key}-{v+10}.webp')==info['sha256']
    assert len({v['hash']for v in dpm['plates']})==315
    added={r['id'] for r in registry[1979:]if any(589<=k[0]<794 for k in r['refs'])}
    assert len(added)==9 and len({t['g']for t in dpm['plates'][:32]})==30 and added<={t['g']for t in dpm['plates'][:32]}
    assert {q['g']for q in dpm['plates'][:32]}=={p[1]for p in get(tmp/'field75/palace65.json')}
    for u in dpm['plates']:
        if u['detail']:
            v=indexed[u['detail']]
            assert (v['near'],v['line'])==(u['g'],u['route'])
        assert registry[u['g']-1]['place']==u['place']
    assert tally['front']==get(ct/'waterfront-game.json')
    s=tally['front']['south'];q=tally['front']['quay']
    assert q['rocks']==317 and q['retiredRoad']==1128 and q['added']==sum(q['bottom'].values())==sum(q['depth'].values())==5435
    assert q['old']==[189,11108,False] and q['now']==[16732,16732,True]
    assert routes[975]['paths'][0][-1]==q['endpoint']==[1324,68,2208]
    assert s['added']==40 and s['originalAbove'] and s['wetAcross']==4
    assert len(routes)==1865 and [v['steps']for v in routes[1654:1657]]==[428,438,98]
    prior=get(tmp/'audit74/walk-all.json')
    assert len(prior)==1756 and all(t['paths']==routes[i]['paths']for i,t in enumerate(prior))
    course=get(audit/'环路脚位65.json')
    check=get(body/'长春园环路核验.json')
    assert course['zip']==decoded['zip'] and check['walksha']==sha(audit/'环路脚位65.json')
    assert (course['steps'],course['launches'],course['unique'],course['functions'])==(35800,76,9897,4851)
    assert len(course['journeys'])==2 and len(course['routes'])==4
    assert sha(body/'长春园环路与五孔闸.html')in log('ringMap')
    for nm,n in [('near',8246),('grand',9654)]:
        jobs=course['journeys'][nm]['trail']
        assert len(jobs)==n+1 and jobs[0][:3]==jobs[-1][:3]
        assert n==len({tuple(q[:3])for q in jobs})
        assert [v[:3]for v in jobs[1336:2505]]==routes[1364]['paths'][0]
        assert all(v[5]<=.5 and (v[3] is None or v[3]>=2)for v in jobs)
    gate=get(body/'西洋楼五孔闸过水复核.json')
    assert gate['zip']==decoded['zip'] and gate['Z']==[[841,843],[845,847],[849,855],[857,859],[861,863]]
    through=[i for i,s in gate['rows']if s=='水'*23]
    assert through==[j for u,v in gate['Z']for j in range(u,v+1)]
    assert gate['columns']==len(through)*23==437
    assert [i for i,s in gate['rows']if '实' in s]==[840,844,848,856,860,864]
    assert all(s=='水'*6+'实'*7+'水'*10 for i,s in gate['rows']if i in (844,848,856,860))
    checksums=get(body/'前湖与两处穿水剖面.json')
    assert checksums['archives']==tally['archives']
    for name,digest in checksums['files'].items():
        assert Path(name).name==name and sha(body/name)==digest
        copy(body/name,checks/sub/name)
    for key,name in [('waterfront-game','前湖与宫前横沟复读'),('circuit','长春园四向指令'),('bridge72-game','园外水路与上岸')]:
        copy(ct/(key+'.json'),checks/sub/(name+'.json'))
    copy(audit/'环路脚位65.json',checks/sub/'长春园环路逐格复读.json')
    for p in sorted(body.iterdir()):
        if p.name!="47段墙身逐列.csv" and p.suffix in ('.html','.webp','.png','.json','.md','.csv'):
            parent=checks if p.suffix=='.html' and p.name!='河床与水下构件.html'else checks/sub
            copy(p,parent/p.name)
    print('PASS loop',course['steps'],course['launches'],gate['columns'],len(dpm['plates']),len(lens['lenses']),waterline['moves'])
    import csv,collections
    for name,proof in [('两垣过水.html','westseal-exported'),('横河南岸的他他房.html','courts-game')]:
        assert get(ct/(proof+'.json'))==get(tmp/'trial74/check'/(proof+'.json'))
        assert sha(tmp/'field73'/name)==get(tmp/'field75/legacy.json')[name]['original']
        assert sha(body/name)==get(tmp/'field75/legacy.json')[name]['published']




    for part in ('westseal','twins','far','roof'):
        assert get(ct/(part+'-exported.json'))==get(ct/(part+'-assembled.json'))
    west=get(ct/'westseal-exported.json')
    assert west['heightBins']=={'2':28,'2.5':28,'3':28,'3.5':56,'4':84,'4.5':98}
    assert west['water']==[list(range(840,863)),through] and (west['changed'],len(west['sills']))==(1296,262)
    assert [n[1]for n in west['unjoinedBefore']]==[42,28]
    assert {k:s['steps']for k,s in west['paths'].items()}=={'wall':1168,'outer':1246,'long':1654,'short':146,'inside':1218}
    assert west['twice']==10864 and len(west['stairs'])==6
    assert routes[1654]['paths'][0][-1]==routes[1655]['paths'][0][0]==[3359,72,851]
    assert routes[1656]['paths'][0][49]==[3366,72,851]
    twin=get(ct/'twins-exported.json')
    assert [twin[k]['positions']for k in ('west','east')]==[1959,1972]
    assert all(t['minOverlap']>=1 and len(t['wall'])==t['positions']for t in twin.values())
    far=get(ct/'far-exported.json')
    assert far['tripled']==5448 and far['allcells']==957 and all(x['steps']==908 for x in far['paths'].values())
    assert [far['paths'][k]['span']for k in ['west','center','east']]==[[3681,3683],[3685,3687],[3689,3691]]
    assert len(far['sills'])==6 and far['north']==[[3576,555],[4204,491]]
    copy(tmp/'field75/far65/courses.json',checks/sub/'方外观三孔至北渠逐格.json')
    assert get(ct/'roof-exported.json')['parts']==1
    enter=get(ct/'crossing.json')
    assert (len(enter['routes']),enter['steps'],enter['launches'],len(enter['callbacks']))==(10,10864,70,10)
    for name,p in west['paths'].items():
        for k in [name,name+'_back']:
            assert enter['routes'][k]['pace']==p['steps']
    lanes=get(ct/'lanes.json')
    assert set(map(int,lanes['index']))==set(range(1547,1658))
    assert (len(lanes['groups']),lanes['clicks'],lanes['pages'])==(14,222,28)
    assert sum(x['steps']for x in routes[1546:1657])==30323
    s=get(ct/'courts-game.json')
    assert s==get(ct/'courts-stage.json')
    assert (s['rooms'],s['bays'],s['gates'],len(s['entries']),s['columns'],s['moves'],len(s['changes']))==(42,143,24,108,9408,3806,3)
    mouth=get(ct/'mouths-game.json')
    assert (mouth['new'],mouth['lost'],mouth['retained'],mouth['matching'],len(mouth['distinct']))==(43,1604,2202,2200,13)
    for part in ('stage','signed','trial'):assert mouth==get(ct/f'mouths-{part}.json')
    assert tally['exceptions']==[[3576,553,'water','water',63,'clay','air','stone_brick_stairs'],[3091,2543,'water','water',64,'gravel','air','stone_brick_slab'],[3457,3400,'andesite','andesite',65,'andesite','stone_bricks','stone_bricks']]
    assert ed['wet']==[183762,183762] and ed['retired']==0 and ed['added']==0
    joins=get(ct/'reconcile-saved.json')
    details=get(ct/'checked-game-saved.json')
    assert len(joins)==90 and all(i['placed']==i['expected']==i['changed']for i in joins.values())
    assert details['listed']==sum(i['placed']for i in joins.values())==34833
    assert details['activeChunks']==87627 and details['outsideModifications']==0 and details['javaDetails']==20928
    assert get(ct/'differences-saved.json')=={'different':{},'extra':details['additional'],'overlap':[]}
    assert len(details['additional'])==18 and not get(ct/'variant65.json')['new']



    pairs=[]
    for i,t in enumerate(prior):
        path=routes[i]['paths'][0]; seq=t['paths'][0]
        assert len(seq)==len(path)
        for u,v in zip(seq,path):
            if u!=v:
                assert (v[0]-u[0],v[1]-u[1],v[2]-u[2])==(0,0.0625,0)
                pairs.append([i+1,u,v])
    assert not pairs
    with (audit/'方块实体换格.csv').open(encoding='utf-8-sig')as f:
        states=collections.Counter((v['原类别'],v['现类别'])for v in csv.DictReader(f))
    assert not states
    same=set(); swaps=set()
    with (body/'同高换线点.csv').open(encoding='utf-8-sig')as f:
        for row in list(csv.reader(f))[1:]:
            x,i,y,j=map(int,row[:4]);p=routes[x-1]['paths'][0][i]
            assert p==routes[y-1]['paths'][0][j]==list(map(float,row[4:7])),(row,p)
            assert x!=y and (x,i,y,j)not in same
            same.add((x,i,y,j));swaps.add(tuple(sorted([x,y])))
    assert len(same)==13453 and len(swaps)==388
    checks0=get(audit/'总目复核.json')
    assert checks0['sha256']==decoded['zip'] and checks0['entryCount']==checks0['same']==299931
    print('PASS exact',len(same),len(swaps),len(pairs),len(west['sills']),s['moves'],len(mouth['distinct']))
    for key,name in [('westseal-exported','西垣两肩逐步复读'),('twins-exported','东西复墙逐列复读'),('far-exported','方外观水口三线'),('roof-exported','西垣墙帽接续'),('courts-game','横河南岸房院通行'),('crossing','西垣五线双向导览'),('lanes','前卷步行目录'),('reconcile-saved','提交点与成品逐格复核'),('mouths-game','水口与覆水增减')]:
        copy(ct/(key+'.json'),checks/sub/(name+'.json'))
    for name in ('pathshoe63','sill63','stone63','terrace63'):
        copy(base/f'data/relief60/{name}.json',checks/sub/(name+'.json'))
    copy(audit/'总目复核.json',checks/sub/'归档目录复读.json')
    write(checks/sub/'原线落脚高度复核.json',json.dumps(dict(compared=1756,archive=decoded['zip'],delta=pairs),ensure_ascii=False,indent=1))
    layer=get(ct/'variant65.json')
    for k in ['wu','spurs']:
        doc=get(ct/f'{k}-game.json')
        for phase in ('trial','stage','signed'):assert doc==get(ct/f'{k}-{phase}.json')
    wu=get(ct/'wu-game.json');boat=wu['water']
    assert boat==get(base/'data/relief60/paddle64.json')['route']
    assert len(boat['controls'])==39 and boat['length']==715.533 and boat['width']>=3
    assert min(map(int,boat['air']))==4 and boat['depth']=={'2':2133,'1':1048,'3':192}
    assert boat['columns']==3373 and sum(boat['air'].values())==3373 and len(wu['pads'])==25
    assert wu['riser']==22 and wu['toe']=={'65':173,'64':59} and wu['walksteps']==1740
    assert routes[1747]['steps']==31 and routes[1746]['steps']==448 and routes[1746]['paths'][0][62]==[912,87,1416]
    assert routes[1747]['paths'][0][-1]==boat['shore'][0]['feet']and routes[116]['paths'][0][-1]==boat['shore'][1]['feet']
    pool=get(tmp/'trial75/studyO/check/tinglink64.json')
    assert pool==get(tmp/'trial74/check/tinglink64.json')
    import compose as cc
    from blockstates import NAME,sid
    for grid in [tmp/'stage75/grid',tmp/'stage75/lettergrid',audit/'步行网络/存档复读']:
        window=cc.region_box(2500,2570,2680,2661,grid)
        assert all(NAME[int(window[z-2570,65-cc.LOW,x-2500])]=='water'for x,z in pool['flow'])
        assert all(int(window[z-2570,y-cc.LOW,x-2500])==sid(mat)for x,y,z,previous,mat in pool['cells'])
    if not (ct/'tinglink64.json').exists():(ct/'tinglink64.json').write_bytes((tmp/'trial74/check/tinglink64.json').read_bytes())
    assert pool==get(ct/'tinglink64.json')
    assert pool['steps']==313 and len(pool['cells'])==58 and len(pool['flow'])-1==269
    assert all(abs(p[0]-q[0])+abs(p[1]-q[1])==1 for p,q in zip(pool['flow'],pool['flow'][1:]))
    visits=get(ct/'visits.json');assert set(map(int,visits['index']))==set(range(1658,1757))
    assert [len(visits['groups']),visits['pages'],visits['clicks']]==[13,25,198]
    assert sum(r['steps']for r in routes[1657:1756])==26908
    assert visits['groups']['play']==[1662,1737,1740,1741,1742,1752]
    art=get(body/'水陆和戏台图页.json')
    assert all(sha(body/it['file'])==it['sha'] for it in art['pages']) and art['source']==decoded['zip']
    photos=get(body/'看戏机位.json');assert len(photos['pictures'])==42 and photos['zip']==decoded['zip']
    for k,it in photos['pictures'].items():
        no,i=map(int,k.split('/'))
        assert routes[no-1]['paths'][0][i]==it['feet'] and sha(tmp/'field75/stage'/it['file'])==it['sha']
    edges=get(ct/'edges.json');spurs=get(ct/'spurs-game.json')
    assert {k:v['steps']for k,v in spurs.items()}=={'maze':74,'room':113,'sluice':156,'mouth':187,'corners':337}
    assert list(spurs['maze']['points'][0])==[3412,69,464]
    assert all(len(v['points'])==v['steps']+1 and edges['modes'][k]['steps']==v['steps']for k,v in spurs.items())
    seq=get(ct/'peach.json')
    assert len(seq['modes'])==2 and seq['lights']==len(seq['positions'])==439
    assert layer['grid']==20928 and not layer['new']
    for key,dest in [('wu-game','花神庙至洞口与岭背核验'),('spurs-game','五段接驳实走'),('peach','双向行舟指令'),('visits','第64版步线分组'),('edges','接驳指令'),('tinglink64','亭南水口至前池'),('checked-game-saved','游戏实块复核'),('variant65','导出时的方块替换'),('overburden-game','全园覆水复读'),('accept','分区交稿核对')]:
        copy(ct/(key+'.json'),checks/sub/(dest+'.json'))
    for name in ['headland64','paddle64','skirts64','stagecams64']:
        copy(base/'data/relief60'/(name+'.json'),checks/sub/(name+'.json'))
    print('PASS water & stage',boat['length'],len(photos['pictures']),sum(t['steps']for t in spurs.values()))
    work=get(ct/'accept.json')
    assert len(work['work'])==88 and not work['errors'] and len(work['updates'])==144 and [p[0]for p in work['added']]==list(range(1980,1992))
    # 前期跨水路线与本版北折段相接。核对同格衔接与原脚位，而非以相邻代替。
    spine=get(body/'三路接续核对.json')
    assert spine['source']==decoded['zip'] and spine['walks']==7762 and spine['coverage']==2214 and spine['water']==322
    assert sha(body/'明春门至北垣三线逐步.csv')==spine['csv']
    spines=get(ct/'spine65.json')
    points=set()
    for key,visits,ix,axis in [('outer',1329,428,3359),('inside',1301,425,3366),('wall',1251,403,3396)]:
        t1=spine['rows'][key];p=spines[key];path=p['steps']
        assert (t1['n'],t1['water'],t1['axis'])==(visits,ix,axis)
        assert len(path)==visits+1==len(set(map(tuple,path))) and path[ix]==[axis,72,851]
        assert path[0]==[3394,69,1244] and path[-1]==[3517,70,142]
        assert path[-343:]==routes[1833]['paths'][0][1:]
        assert [routes[a1-1]['paths'][0][s1] for a1,s1 in p['index']]==path
        assert all((t[0]is None or t[0]>=1.8)and t[2]<=.6 for t in p['space'])
        points.update(map(tuple,path))
    assert len(points)==spine['coverage']
    for nm in ('flows65','sail','transfer'):
        for tag1 in ['trial','stage','signed']:assert get(ct/(nm+'-game.json'))==get(ct/(nm+'-'+tag1+'.json'))
    upper=get(ct/'rill-game.json')
    assert upper==get(ct/'rill-grid.json')==get(ct/'rill-lettergrid.json')
    assert upper['水槽']['分水与回水']=={'北口':[1735,68,1279],'南口':[1732,68,1311],'六邻湿格':539,'单封连通':538,'双封上池':155}
    flow=get(ct/'flows65-game.json')
    assert flow['bank']==1596 and flow['infill']==6167 and flow['steps']==630
    assert flow['after']['closed']and flow['after']['area']==12056 and flow['after']['volume']==37460
    assert flow['cuts']['G1420 cave']['1w4a']==[[855,879]] and flow['cuts']['G1420 cave']['2w4a']==[[863,874]]
    assert len(flow['flows'])==18 and sum(d['steps']for d in flow['flows'])==1620
    trail=get(ct/'sail-game.json')
    ship=get(ct/'sail.json')
    walk=get(ct/'transfer-game.json')
    shore=get(ct/'ashore.json')
    assert ship==get(audit/'sail.json')and shore==get(audit/'ashore.json')
    assert ship['sha']=='904e560ea15ad3cd619ff5eb8a4916e88729d16124a244756ef64c4b93d7b604' and (ship['lights'],ship['transfer'],ship['functions'],ship['commands'])==(4048,167,453,11581)
    assert shore['sha']=='532ef04cc9155ecdc5bc89bbfdc16da2515940b7c55aeb942c2bd36d71a8a0f2' and shore['shortcuts']==[1834,1832]
    assert (len(shore['groups']),shore['clicks'],shore['pages'])==(13,218,26)and set(map(int,shore['index']))==set(range(1757,1866))
    assert sum(r['steps']for r in routes[1756:])==30416
    assert trail['count']==len(trail['routes'])==14 and trail['length']==6711.362 and trail['air']==3 and trail['channel']>=2.7978 and trail['width']==2.2
    assert len(trail['ports'])==10 and all(k['passed'] and all(r['ok']for r in k['segments'])for k in trail['routes'])
    assert walk['path'][0]==trail['ports']['aisle']['feet'] and walk['path'][-1]==trail['ports']['peng']['feet']
    assert len(walk['path'])-1==walk['steps']==167 and ship['landings']==walk['depart']
    for k,v in walk['depart'].items():assert trail['ports'][k]['feet']in routes[v-1]['paths'][0]
    pulses=get(body/'湖上行舟核对.json')
    assert pulses['source']==decoded['zip']and pulses['segments']==164 and pulses['csv']==sha(body/'七程往返水线.csv')
    with zipfile.ZipFile(folder/'圆明三园·Java 1.20.1.zip')as file:
        for k,v in (spine['commands']|pulses['commands']).items():
            assert hashlib.sha256(file.read(tag+'/datapacks/three_gardens/data/'+k.replace(':','/functions/')+'.mcfunction')).hexdigest()==v
    for token,qty in [('sail',16),('wall',3)]:
        q=get(audit/f'navigation-{token}.json')
        assert q['sha']==sha(body/q['file']) and len(q['routes'])==qty and q['zip']==decoded['zip']
        copy(audit/f'navigation-{token}.json',checks/sub/f'navigation-{token}.json')
    for n,doc in [('flows65-game','问津分水冈与十八线'),('rill-game','兰亭上下水脉'),('sail','七程灯点与引导'),('sail-game','十处登岸扫掠与水上转向'),('transfer-game','镜中阁院路'),('ashore','本版一百零九线'),('spine65','夹道南北三路'),('harbour65','湖线转舵表')]:
        copy(ct/(n+'.json'),checks/sub/(doc+'.json'))
    print('PASS harbours',len(points),len(trail['routes']),flow['after']['area'])
    author=tmp/'field75'
    for name,which in [('本版说明.md',checks/(sub+'.md')),('水关与园垣回查.md',checks/sub/'水关与园垣回查.md'),('西闸夹道考订.md',checks/sub/'西闸夹道考订.md')]:
        copy(author/name,which)


    for n1 in ('建造与图证逐处对照.csv','卷页与到访点明细.csv','异期与留白复核.csv','建模与通行说明.md'):
        copy(tmp/'field75'/n1,checks/sub/n1)
    review={}
    for k,html in [('extra','园路回访'),('spine','夹道三路连走'),('sail','湖上行舟'),('loop','长春园环路与五孔闸'),('full',sub),('side','旧线图证'),('stage','三园戏台看台前后台'),('riv','桃花洞水陆两程'),('quick','夹道与闸桥速览'),('wall','墙线与山势'),('water','六段过墙水路'),('land','三园水陆通行图'),('east','含晖园内外水路'),('dpm','故宫图档对读'),('bed','河床与水下构件')]:
        status=get(tmp/f'field75/verified-{k}.json')
        assert status['ok']and status['html']==sha(body/(html+'.html'))
        review[html]=status
    assert review[sub]['summary']=={'pictures':960,'proofs':535}
    assert review['旧线图证']['summary']=={'pictures':536,'proofs':360}
    assert review['园路回访']['summary']=={'pictures':512,'proofs':188}
    assert review['三园戏台看台前后台']['summary']['snaps']==42 and review['桃花洞水陆两程']['summary']['columns']==920
    assert review['三园水陆通行图']['summary']['pairs']==13453
    r=get(tmp/'field75/evidence65.json')
    assert r['records']==1991 and r['objects']==1935 and r['touch']==1579 and r['commands']==3526
    write(checks/sub/'本地页面校验.json',json.dumps(review,ensure_ascii=False,indent=1))
    cmds=re.compile(r'/function ([a-z0-9_]+):([a-z0-9_/]+)')
    with zipfile.ZipFile(folder/'圆明三园·Java 1.20.1.zip')as z:
        for f1 in (checks/(sub+'.md'),checks/sub/'水关与园垣回查.md',checks/sub/'西闸夹道考订.md',checks/sub/'建模与通行说明.md'):
            for ns,k in cmds.findall(f1.read_text('utf-8-sig')):
                assert tag+'/datapacks/three_gardens/data/'+ns+'/functions/'+k+'.mcfunction'in z.NameToInfo,k
    print('PASS bundle',len(review),r['direct'],r['pages'])
