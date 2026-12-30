from pathlib import Path
import json,hashlib,sys,re,zipfile
from edition import guard,get,sha,copy,base,tmp,write
def check62(folder,checks,audit,registry,routes,decoded,full,run,summaryRoad,routePack):
    assert (len(routes),len(registry),routePack['steps'],routePack['sites'])==(1546,1918,813660,1862)
    log=lambda k:(tmp/(k+'72.log')).read_text('utf-8-sig')
    tag='Yuanmingyuan_1860_v62'
    assert folder.name=='第六十二轮前湖石岸与长春园环路'
    assert decoded['chunks']==87621 and decoded['zip']=='7ea24e3c844b128a025d5a534705eb3811d0f613c4574e43d68c16c3480eaa56'
    assert not any(any(r['jumps'])for r in routes)
    assert len(registry)==1918 and [sum(n['status']==s for n in registry)for s in ('已建','概括','留白','异期')]==[723,1139,20,36]
    assert all(registry[i-1]['place']for i in range(1875,1919))
    assert (full['mainPoints'],full['mainRoutes'],full['groups'])==(1830,1522,8)
    assert full['stations']==full['mainPoints']+32
    guides=get(tmp/'edition72/导览定稿.json')
    assert guides['n']==6852 and guides['bytes']==1259634775
    assert sum(x.startswith('谐奇趣/路线/')and x.endswith('-r.webp')for x in guides['files'])==44
    assert len(get(audit/'fountain/guide.json')['hashes'])==201
    assert 'PASS Xieqiqu offline guide 201' in log('ftGuide') and '44 reverse' in log('ftGuide')
    assert (summaryRoad['nodes'],summaryRoad['edges'],summaryRoad['crossings'],summaryRoad['strips'],summaryRoad['stripSteps'])==(247864,456127,30,132,11476)
    assert run['tests']==856 and run['steps']==825226 and run['downloads'][0]['returnSteps']==147 and run['downloads'][0]['guide']==1
    assert run['downloads'][0]['sha256']==sha(tmp/'field72/check1.csv')
    assert len(get(audit/'stone-slots.json')['rows'])==7
    assert 'PASS water 2203 303 0' in log('gameRivers')
    assert 'PASS double view 344 269 147' in log('folio')
    sub='前湖石岸与长春园环路'
    body=audit/sub
    tally=get(body/'两版水位校验.json')
    assert (tally['columns'],tally['patches'],tally['thin'],tally['clearanceCount'],tally['changedPatches'])==(2203,303,[1052,0],0,0)
    assert sum(tally['bed'].values())==2203 and sha(body/'水下逐列.csv')==tally['csvSHA']
    assert sha(body/'临水平台八格旧砖与河床.csv')==tally['repairedSHA'] and len(tally['spans'])==85 and len(tally['historicRepairs'])==8 and not tally['bedRepairs']
    assert tally['field']['wetL']['total']==1628 and tally['field']['ways']['tiles']==1645
    assert tally['boat']['start']==[2329,66,788] and tally['boat']['end']==[2329,66,766]
    lens=get(body/'图证位置.json')
    assert tally['archives']==lens['source'] and tally['archives'][1]==decoded['zip']
    assert len(lens['lenses'])==344 and len(lens['proofs'])==269 and lens['images']==688
    for x in lens['lenses']:
        assert routes[x['line']-1]['name']==x['route'] and x['name']==registry[x['near']-1]['name']
        assert x['steps']==routes[x['line']-1]['steps'] and x['delta']>=0
    assert sum(x['delta']>5000 for x in lens['lenses'])==216
    assert len({x['line'] for x in lens['lenses']})==147
    copy(body/(sub+'.html'),checks/(sub+'.html'))
    copy(body/'夹道与闸桥速览.html',checks/'夹道与闸桥速览.html')
    for p in [body/'图证位置.json',body/'两版水位校验.json',body/'机位62.json',body/'机位61.json',body/'水下逐列.csv',
              body/'临水平台八格旧砖与河床.csv',audit/'stone-slots.json',base/'data/relief60/fieldways.json',base/'data/relief60/bridge-decks64.json',
              base/'data/relief60/river-cameras62.json',base/'data/relief60/river-notes62.json']:
        copy(p,checks/sub/p.name)
    for d in run['downloads']:
        i=d['guide']
        assert sha(tmp/f'field72/check{i}.csv')==d['sha256']
        copy(tmp/f'field72/check{i}.csv',checks/f'步行网络/第{i}线回程.csv')
    assert [r['guide'] for r in run['downloads']]==list(range(1,1547))
    assert sum(r['returnSteps'] for r in run['downloads'])==406830
    assert {k['near']for k in lens['lenses']}=={v[-1] for v in get(base/'data/relief60/river-notes62.json')['cards']}
    wallTest=get(body/'墙线与水关校验.json')
    hills=get(body/'图录588山地核对.json')
    stations=get(body/'站位分组变化.json')
    for k in ['wallPhase','wallSigned','gameWall']:assert wallTest['hash']in log(k)
    assert wallTest['zip']==decoded['zip'] and wallTest['points']==19395 and wallTest['unique']==18887
    assert len(wallTest['lines'])==47 and all(not d['breaks'] and not d['void'] and not d['restarts']for d in wallTest['lines'])
    assert wallTest['samples']==441 and sum(wallTest['bed'].values())==441 and wallTest['sameGroup']
    assert sha(body/'47段墙身逐列.csv')==wallTest['wallCSV']and sha(body/'两闸七孔逐列.csv')==wallTest['waterCSV']
    assert hills['sources']==tally['archives'] and hills['raised']==1425686 and hills['soils']==1422853
    assert stations['main']==[1786,1830]and stations['separate']==[32,32]and stations['csv']==sha(body/'站位分组变化.csv')
    assert 'PASS wallsections 47 201 19395'in log('wallprint') and sha(body/'墙线与山势.html')in log('wallprint')
    copy(body/'墙线与山势.html',checks/'墙线与山势.html')
    for name in ('47段墙身逐列.csv','两闸七孔逐列.csv','墙线与水关校验.json','图录588山地核对.json','站位分组变化.csv','站位分组变化.json'):
        copy(body/name,checks/sub/name)
    assert [r[-1]for r in wallTest['lower']]==[3,3,7,5,3,29]and wallTest['minOverlap']>=3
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
    assert len(dpm['plates'])==228 and len(get(body/'故宫图档清册.json')['record'])==104
    assert 'PASS DPM 104 205 203 228' in log('dpmWeb')
    for p in ['故宫对读索引.json','故宫图档清册.json']:copy(body/p,checks/sub/p)
    copy(body/'故宫图档对读.html',checks/'故宫图档对读.html')
    assert (dpm['links'],dpm['register'])==(1239,92)
    sd=tally['sudi']
    assert (sd['columns'],sd['newWater'],sd['water'],sd['knees'])==(1989,0,1953,20)
    assert sd['sha']==sha(body/'苏堤桥廊水底与承木.csv')
    assert tally['underground'][0]['soil']==0 and tally['underground'][0]['water']==5451134
    assert tally['underground'][1] in log('gameWet')
    t=tally['inlet']
    assert t==get(tmp/'trial72/check/bridge72-game.json')
    assert len(t['boats'])==4 and all(x[-1]==3 for x in t['boats']) and len(t['feet'])==6
    assert len(t['reinstated'])==35 and t['pond']==161
    st=slab['stairs']
    assert (st['blocks'],st['spots'],st['moves'],len(st['courses']))==(24,5,72,12)
    assert st['sha']==sha(body/'成组石阶.csv')
    assert len(hills['untopped'])==562 and hills['fromOpen']==448
    assert len((audit/'方块实体换格.csv').read_text('utf-8-sig').strip().splitlines())==1
    for p in [body/'成组石阶.csv',body/'苏堤桥廊水底与承木.csv',audit/'方块实体换格.csv',audit/'方块实体两版定位.csv',body/'夹道与水口降坡.csv']:
        copy(p,checks/sub/p.name)
    print('PASS riverfolio',tally['field']['wetL']['total'],tally['columns'],len(lens['lenses']),wallTest['points'],hills['soils'])
    assert (hills['regraded']['blocks'],hills['regraded']['loweredDry'])==(563,510)
    assert hills['regraded']['sha']==sha(body/'夹道与水口降坡.csv')
    assert routePack['groups']==8 and full['mainPoints']==1830
    waterline=tally['walkWater']
    assert (waterline['moves'],waterline['count'])==(3339,3345)
    for phase in ['game','stage','signed']:
        lockfile=tmp/f'trial72/check/{phase}-locks72.json'
        assert waterline['lengths']==get(lockfile)
    assert waterline['sha']==sha(body/'六段过墙水路.csv')
    pieces=list(waterline['lengths'].values())
    assert [e['length']for e in pieces]==[2699,262,28,270,45,35]
    assert [[t['width'] for t in e['sections']] for e in pieces][1:]==[[11,11],[1],[5,5],[3],[3]]
    assert [a[1] for a in pieces[2]['steps']]==[68,68,67,67,66,66,65,65]
    assert sha(body/(sub+'.html'))in log('fast') and sha(body/'夹道与闸桥速览.html')in log('fast')
    landsteps=get(body/'夹道路面复读.json')
    wetsteps=get(body/'水线复读.json')
    assert len(landsteps['lines'])==123 and all(r['n']==routes[r['number']-1]['steps']for r in landsteps['lines'])
    assert landsteps['steps']==45541 and wetsteps['steps']==3339
    assert landsteps['source']==wetsteps['source']==lens['source']
    assert landsteps['csv']==sha(body/'一百二十三段园路旧位与净高.csv') and wetsteps['csv']==waterline['sha']
    assert landsteps['sha']==sha(audit/'linepack-land.json') and wetsteps['sha']==sha(audit/'linepack-water.json')
    assert {q['number']:q['maxRise']for q in landsteps['lines'] if q['maxRise']>.5}=={1544:.5625}
    assert all(r['maxRise']<=.6 and (r['cap']is None or r['cap']>=2) for r in landsteps['lines'])
    q=get(audit/'linepack-land.json')
    assert [(v['number'],i,p[:3])for v in q['lines']for i,p in enumerate(v['pts'])if p[6]>.5]==[(1544,111,[3487,69.5,1575])]
    assert routes[1543]['paths'][0][110]==[3487,68.9375,1574]
    assert all(routes[n-1]['paths'][0][-1]==routes[n]['paths'][0][0]for n in range(1257,1262))
    assert routes[1262]['paths'][0][-1]==routes[1259]['paths'][0][0]
    tracing=get(body/'岸线图层.json')
    assert tracing['stamp']==decoded['zip'] and tracing['flat']==2491 and tracing['size']==[5632,4096]
    for photo in tracing['maps']:
        assert sha(body/photo['file'])==photo['sha']
        copy(body/photo['file'],checks/sub/photo['file'])
    for name in ['六段过墙水路','三园水陆通行图']:
        p=body/(name+'.html')
        assert sha(p) in log('lineprint')
        copy(p,checks/p.name)
    for file in ['六段过墙水路.csv','一百二十三段园路旧位与净高.csv','夹道路面复读.json','岸线图层.json','水线复读.json']:
        copy(body/file,checks/sub/file)
    for file in ['lanes69.json','shoulders70.json','dpm-more62.json','river-cameras62.json','arc62.json','bank-stones62.json','shore62.json','paddle62.json','paving61.json','slope61.json','paving60.json','shore60.json']:
        copy(base/'data/relief60'/file,checks/sub/file)
    branch=get(body/'含晖园内外水格.json')
    assert branch['archives'][:2]==get(tmp/'audit70/园外石路与临水码头/含晖园内外水格.json')['archives'][:2] and branch['archives'][-1]==decoded['zip'] and branch['area']==182409
    ed=get(audit/'east-delta62.json')
    assert ed['sha']==lens['source'] and ed['area']==[183339,182409] and len(ed['points'])==930
    assert sum(q['lost'] for q in ed['blocks'])==930 and not sum(q['new']for q in ed['blocks'])
    copy(audit/'east-delta62.json',checks/sub/'含晖与东溪两版增减.json')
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
    assert oldbed['columns']==5449545 and newbed['columns']==5451134
    assert (newbed['added'],newbed['retired'])==(6147,4558)
    assert sum(newbed['newBed'].values())==6147 and len(northbed['removed'])==0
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
    ct=tmp/'trial72/check'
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
    assert (newbed['unnatural'],newbed['open'],newbed['changes'])==(5204,4966,{'spruce_log':19})
    assert len(newbed['diff'])==19 and all(p[-1]=='spruce_log' for p in newbed['diff'])
    assert sha(body/'河床与水下构件.html')in log('bedprint')
    assert slab['shore62']=={'slabs':10,'moves':584}
    assert hills['surface']==1409867 and hills['stacks']==2622 and hills['wet']==0
    assert len({r['near']for r in lens['lenses']})==201
    assert {156,1771,1769,1770,1874,*range(1875,1919)}<={r['near']for r in lens['lenses']}
    cameras=get(base/'data/relief60/river-cameras62.json')
    assert len(cameras)==344 and len({tuple(t)for t in cameras.values()})==341
    indexed={r['key']:r for r in lens['lenses']}
    for ind,v in enumerate((61,62)):
        links=get(body/f'机位{v}.json')
        assert indexed.keys()==links.keys()==cameras.keys()
        for key,info in links.items():
            assert info['zip']==lens['source'][ind] and info['camera']==cameras[key]==indexed[key]['camera']
            assert sha(body/f'帧/{key}-{v+10}.webp')==info['sha256']
    assert len({v['hash']for v in dpm['plates']})==228
    added={r['id'] for r in registry[1874:]if any(589<=k[0]<794 for k in r['refs'])}
    assert len(added)==38 and {t['g']for t in dpm['plates'][:54]}=={156,1602,1081}|added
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
    assert len(routes)==1546 and [v['steps']for v in routes[1541:]]==[524,90,193,39,60]
    prior=get(tmp/'audit71/walk-all.json')
    assert len(prior)==1453 and [k+1 for k in range(len(prior))if prior[k]['paths']!=routes[k]['paths']]==[976]
    course=get(audit/'环路脚位62.json')
    check=get(body/'长春园环路核验.json')
    assert course['zip']==decoded['zip'] and check['walksha']==sha(audit/'环路脚位62.json')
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
    copy(audit/'环路脚位62.json',checks/sub/'长春园环路逐格复读.json')
    for p in sorted(body.iterdir()):
        if p.suffix in ('.html','.webp','.png','.json','.md','.csv'):
            parent=checks if p.suffix=='.html' and p.name!='河床与水下构件.html'else checks/sub
            copy(p,parent/p.name)
    print('PASS loop',course['steps'],course['launches'],gate['columns'],len(dpm['plates']),len(lens['lenses']),waterline['moves'])
    copy(base/'notes/relief72.md',checks/(sub+'.md'))
    copy(base/'notes/streams72.md',checks/sub/'水关与园垣回查.md')
    copy(base/'notes/western62.md',checks/sub/'西闸夹道考订.md')
    for n1 in ('建造与图证逐处对照.csv','卷页与到访点明细.csv','异期与留白复核.csv','建模与通行说明.md'):
        copy(tmp/'field72'/n1,checks/sub/n1)
    review={}
    for k,html in [('loop','长春园环路与五孔闸'),('full',sub),('quick','夹道与闸桥速览'),('wall','墙线与山势'),('water','六段过墙水路'),('land','三园水陆通行图'),('east','含晖园内外水路'),('dpm','故宫图档对读'),('bed','河床与水下构件')]:
        status=get(tmp/f'field72/verified-{k}.json')
        assert status['ok']and status['html']==sha(body/(html+'.html'))
        review[html]=status
    assert review[sub]['summary']=={'pictures':688,'proofs':269}
    r=get(tmp/'field72/evidence62.json')
    assert r['records']==1918 and r['objects']==1862 and r['touch']==1352 and r['commands']==3295
    write(checks/sub/'本地页面校验.json',json.dumps(review,ensure_ascii=False,indent=1))
    cmds=re.compile(r'/function ([a-z0-9_]+):([a-z0-9_/]+)')
    with zipfile.ZipFile(folder/'圆明三园·Java 1.20.1.zip')as z:
        for f1 in (checks/(sub+'.md'),checks/sub/'水关与园垣回查.md',checks/sub/'西闸夹道考订.md',checks/sub/'建模与通行说明.md'):
            for ns,k in cmds.findall(f1.read_text('utf-8-sig')):
                assert tag+'/datapacks/three_gardens/data/'+ns+'/functions/'+k+'.mcfunction'in z.NameToInfo,k
    print('PASS bundle',len(review),r['direct'],r['pages'])
