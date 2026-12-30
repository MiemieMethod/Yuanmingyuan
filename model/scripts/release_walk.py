"""将本轮压缩存档验证、路标、图证和源码核对表同版成套。"""
import io,sys,json,re,csv,hashlib,zipfile
from pathlib import Path
from edition import guard,get,sha,copy,base,tmp,write
n,title,tag=sys.argv[1:]
folder=base/'output'/title
checks=folder/'校核资料'
audit=tmp/('audit'+n)
source=tmp/('stage'+n)
log=lambda k:(tmp/(k+n+'.log')).read_text('utf-8-sig')
prog=next(s for s in log('zipVanilla').splitlines() if s.startswith('PASS version='))
assert prog in log('vanilla')
registry=get(audit/'register.json')
marks=get(audit/'waymarks.json')
routes=get(audit/'walk-all.json')
assert 'PASS route guide '+str(len(routes)) in log('checkstep')
a,b=[get(audit/f)for f in ['walk-anvil.json','walk-packed.json']]
assert a['sha256']==b['sha256']==sha(audit/'walk-all.json')
assert a['steps']==b['steps']==sum(q['steps']*2 for q in routes)
assert marks['directions']==b['paths']==2*len(routes)
assert (folder/'导览/三园步行.html').is_file()
texts=[prog]
for part in ['zipAlbum','zipTour','zipFrames','checkstep','zipWalk']:
    p=[s for s in log(part).splitlines()if s.startswith('PASS')]
    assert p
    texts.extend(p)
assert sum('uniqueUUID='in s for s in texts)==2
zfile=folder/'圆明三园·Java 1.20.1.zip'
with zipfile.ZipFile(zfile)as z:
    names=set(z.namelist())
    assert all(k.startswith(tag+'/')for k in names)
    func={p.split('/functions/')[1][:-11]:z.read(p).decode('utf8') for p in names if '/ywalk/functions/'in p}
    assert len(func)==marks['functions']
    assert hashlib.sha256(json.dumps(sorted(func.items()),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()==marks['hash']
    root=tag+'/datapacks/three_gardens/data/'
    assert b'/function ywalk:menu"'in z.read(root+'ymy/functions/menu.mcfunction')
    for key,body in func.items():
        for name,k in re.findall(r'function (ymy|ywalk):([a-z0-9_/]+)',body):
            assert root+name+'/functions/'+k+'.mcfunction'in names,(key,k)
    texts.append(f"PASS Walk links {len(func)} functions and {marks['commands']} instructions")
    texts.append(f'SHA256 {sha(zfile)}  {zfile.name}')
write(checks/'压缩包原版验证.txt','\n'.join(texts)+'\n')
for f in ['walk-all.json','walk-anvil.json','walk-packed.json','waymarks.json','stair-routes.json']:
    if (audit/f).exists():copy(audit/f,checks/'步行'/f)
out=io.StringIO(newline='')
table=csv.writer(out,lineterminator='\n')
table.writerow(['段号','区域','方向','出发','到达','相邻格数','起点脚底 XYZ','终点脚底 XYZ','向上跳级次数','出发命令','沿途提示','图证与推拟','起点地物','终点地物'])
for r in routes:
    j=r['no']
    for k,way in enumerate(r['paths']):
        loc=lambda p:f'{p[0]+.5} {p[1]} {p[2]+.5}'
        table.writerow([j,r['name'],'回程' if k else '去程',r['ends'][k],r['ends'][1-k],r['steps'],loc(way[0]),loc(way[-1]),len(r['jumps'][k]),f'/function ywalk:go/{2*j-1+k}',r['tips'][k],r['note'],f"G{r['ids'][k]:04d}",f"G{r['ids'][1-k]:04d}"])
write(folder/'双向步行.csv',out.getvalue())
copy(base/'notes/baoxiang27.md',checks/'宝相寺校勘.md')
if int(n)>=29:
    copy(base/'notes/fahui29.md',checks/'法慧寺校勘.md')
    copy(audit/'fahui.json',checks/'法慧寺实测.json')
if int(n)>=30:
    copy(base/('notes/zelan31.md' if int(n)>=31 else 'notes/zelan30.md'),checks/'泽兰堂校勘.md')
    if int(n)>=31:
        teacount=get(audit/'tea/report.json')
        controls=next(s for s in log('zipTea').splitlines() if s.startswith('PASS Tea controls zip'))
        physical=next(s for s in log('zipTeaRead').splitlines() if s.startswith('PASS Tea zip full='))
        assert f"full={teacount['pieces']} small={teacount['small']} empty=0" in physical
        assert (folder/'导览/南山茶事.html').is_file() and 'PASS turntable' in log('turn')
        write(checks/'泽兰堂/茶具复验.txt','\n'.join([controls,physical,log('turn').strip()])+'\n')
        copy(tmp/'audit31/泽兰堂图纸量距.html',checks/'泽兰堂图纸量距.html')
    copy(audit/'zelan.json',checks/'泽兰堂实测.json')
    if int(n)>=58:
        assert sha(folder/'导览/北阶分格比较.csv')==get(audit/'北台换算.json')['fitting']['sha']
        assert 'PASS NorthApron 66 '+sha(folder/'导览/泽兰堂北台.html') in log('zPlate')
        for name in ('北台读线.csv','北台换算.json','北阶分格比较.csv'):
            copy(audit/name,checks/'泽兰堂'/name)
        assert sha(audit/'离线链接.csv') in log('path')
        for name in ('方块实体两版定位.csv','方块实体换格.csv','离线链接.csv'):
            copy(audit/name,checks/name)
    copy(tmp/'audit30/source152.json',checks/'圆明园的故事残页检查.json')
    assert 'PASS sources 898 direct '+str(get(tmp/('edition'+n)/'guidecheck.json')['refs']) in log('checkShelf')
    copy(audit/'资料取用与卷页.csv',checks/'资料取用与卷页.csv')
    if int(n)>=54:
        record=get(audit/'版次校订.json')
        assert 'PASS ledger ' in log('ledger') and record['hashes']
        for name,digest in record['hashes'].items():
            assert sha(folder/'导览'/name)==digest,name
        copy(folder/'导览/校订/增订卷页.csv',checks/'增订卷页.csv')
        copy(audit/'版次校订.json',checks/'版次校订.json')
        if record['extra']:copy(audit/'校订近景.json',checks/'校订近景.json')
    copy(audit/'shelf.json',checks/'资料版本复核.json')
    copy(tmp/('guide'+n)/'资料回查.html',folder/'导览/资料回查.html')
    copy(tmp/'audit30/bank-adjustments.json',checks/'鉴园船坞西岸九格.json')
    assert any('PASS CopperMap zip pages=20 slots=45 maps=900' in s for s in texts)
    assert any('PASS Scroll rack=45 leaves=20 slotReads=900' in s for s in texts)
if int(n)>=32:
    assert 'PASS wheel ZIP' in log('zipWheel') and 'PASS sections 80' in log('wheelGuideTest')
    assert get(audit/'wheel/verify.json')==get(audit/'wheel-packed.json')
    assert len(list((folder/'导览/剖面').glob('*.webp')))==80 and (folder/'导览/西水车房.html').exists()
    copy(base/'notes/wheel32.md',checks/'水车房与含经堂校勘.md')
    copy(audit/'wheel-packed.json',checks/'西水车房实测.json')
if int(n)>=33:
    assert 'PASS books zip' in log('zipBook') and 'PASS books 32 stands 480 tiles 66 images 32 unique commands' in log('booktest')
    assert get(audit/'books/zip.json')==get(audit/'books/readback.json')
    assert len(list((folder/'导览/书楼').glob('*')))==66 and (folder/'导览/四部归架.html').is_file()
    assert (folder/'导览/atlas.js').read_text('utf8').count('四部归架.html')==1
    copy(base/'notes/books33.md',checks/'凹楼尺度与书架校勘.md')
    copy(audit/'books/zip.json',checks/'霞蔚楼/压缩包实测.json')
    write(checks/'霞蔚楼/架面校验.txt','\n'.join([log('zipBook').strip(),log('booktest').strip()])+'\n')
if int(n)>=34:
    w=audit/'ship'
    detail=get(w/'report-zip.json')
    hull=get(w/'model-zip.json')
    assert detail==get(w/'report.json') and hull['entityRegion']==detail['sha256']
    assert hull['sceneSha256']==sha(w/'viewer.json') and hull['displays']==detail['displays']
    assert f"PASS Canopy displays={detail['displays']} corners={8*detail['displays']}" in log('zipFrames')
    assert 'PASS ship zip' in log('zipShip') and 'PASS boat mesh' in log('zipHull')
    assert 'PASS boat UI 11 layers 5 angles 9 rulers 3 calibrations 2 sizes 2 commands' in log('boatUI')
    assert hull['sceneSha256'] in log('boatguide')
    assert (folder/'导览/福海舟样.html').exists()
    assert (folder/'导览/atlas.js').read_text('utf8').count('福海舟样.html')==1
    for filename in ['福海舟样.html','福海舟样.png','揭篷看甲板.png','福海侧样.png']:
        assert sha(folder/'导览'/filename)==sha(tmp/('guide'+n)/filename)
    if int(n)==34:
        assert len(get(audit/'池岸.json'))==27 and len(get(audit/'舵和后踏.json'))==7
        copy(audit/'池岸.json',checks/'映水兰香南池岸阶.json')
        copy(audit/'舵和后踏.json',checks/'福海舟样/后踏与中舵修订.json')
        assert routes[108]['steps']==16 and routes[108]['ids']==[1249,1250] and routes[125]['steps']==51
    copy(base/'notes/boats34.md',checks/'福海舟样与南池岸阶.md')
    copy(w/'report-zip.json',checks/'福海舟样/实体复核.json')
    copy(w/'model-zip.json',checks/'福海舟样/压缩包模型复核.json')
    copy(source/'tablets/boat-lattice.tsv',checks/'福海舟样/变换角点.tsv')
    write(checks/'福海舟样/转台校验.txt','\n'.join(log(key).strip() for key in ['zipShip','zipHull','boatturn','boatguide','boatUI'])+'\n')
if int(n)>=35:
    w=audit/'street'
    detail=get(w/'report-zip.json')
    assert detail==get(w/'report.json') and detail['scan']==sha(w/'street.json')
    assert detail['maps']==136 and detail['windows']==46 and detail['stations']==112
    assert detail['firstFull']==detail['firstWindows']==60 and detail['rays']==20608
    assert routes[126]['steps']==111 and routes[126]['ids']==[814,814]
    assert 'PASS Street UI 112 steps 4 modes 48 openings 5 thresholds 3 commands' in log('streetUI')
    assert 'PASS Hillside 3 pictures 136 tiles facing=west 88 20 28'in log('zipFrames')
    assert 'PASS HillStreet ZIP'in log('zipHill') and detail['scan']in log('streetGuide')
    assert 'PASS Street Positions 336'in log('streetFrames') and 'PASS Two Rows'in log('streetplans')
    assert (folder/'导览/atlas.js').read_text('utf8').count('湖东线法画.html')==1
    assert sha(folder/'导览/湖东线法画.html')==sha(tmp/('guide'+n)/'湖东线法画.html')
    logframes=get(w/'逐帧对位.json')
    for i,*_,digests in logframes['checks']:
        for mode,sig in zip(('day','dusk','wall'),digests):
            assert sha(folder/'导览/画街'/mode/('%03d.webp'%i))==sig
    assert logframes['frames']==336 and len(logframes['checks'])==112
    for left,right in [('report-zip.json','压缩包实测.json'),('street.json','逐站视线.json'),('逐帧对位.json','逐帧对位.json'),('图五十九量距.json','图五十九量距.json'),('plate/openings.txt','门窗中心.txt')]:
        copy(w/left,checks/'线法画'/right)
    copy(base/'notes/hill35.md',checks/'湖东线法画与两排房校勘.md')
    write(checks/'线法画/画街复核.txt','\n'.join(log(key).strip() for key in ['zipHill','streetplans','streetGuide','streetFrames','streetUI'])+'\n')
if int(n)>=36:
    w=audit/'crane'
    assert 'PASS Crane ZIP' in log('craneZip') and 'PASS Crane UI 7 plates 50 directions 102 positions 6 tracks' in log('craneUI')
    assert 'PASS crane guide 53' in log('craneGuide')
    assert (folder/'导览/atlas.js').read_text('utf8').count('双鹤斋七额.html')==1
    assert sha(folder/'导览/双鹤斋七额.html')==sha(tmp/('guide'+n)/'双鹤斋七额.html')
    shots=get(w/'画面校验.json')
    assert len(shots)==53
    for key,h in shots.items():assert sha(folder/'导览/双鹤斋'/key)==h
    r=get(w/'zip.json')
    assert r==get(w/'world.json') and r['tiles']==35 and r['pixels']==573440
    assert [len(j)for j in r['caves']]==[5,7]
    assert [p['p'][2]for p in r['caves'][0]]==[606,605,604,603,602]
    for p in r['plates']:
        assert p['cmd']=='/function ymy:tablet/n'+str(p['no'])
    for left,right in [('zip.json','七额及洞道回读.json'),('图97拟合.json','图97拟合.json'),('卷页.json','档案定位.json'),('views.json','步行取景.json'),('画面校验.json','画面校验.json')]:
        copy(w/left,checks/'双鹤斋'/right)
    copy(base/'notes/crane36.md',checks/'双鹤斋七额与北山校勘.md')
    write(checks/'双鹤斋/七额复验.txt','\n'.join(log(k).strip()for k in ['craneScan','craneRead','craneZip','craneGuide','craneUI'])+'\n')
if int(n)>=37:
    w=audit/'aviary'
    assert "PASS Iron doors displays=934 corners=7472 hinges=2"in log('zipFrames')
    assert 'PASS Iron save zip 934 [445, 445]'in log('zipIron')
    assert 'PASS Gate commands zip'in log('zipGate')
    assert 'PASS iron control 74 60 60 168'in log('ironLogic')
    assert 'PASS gate guide 91' in log('ironGuide')
    gate_steps=sum(len(routes[i-1]['paths'][0])*2 for i in (161,171,172,173,174))
    assert f'PASS Iron UI 68 poses 8 layers 11 pairs {gate_steps} positions 17 commands' in log('ironUI')
    assert (folder/'导览/atlas.js').read_text('utf8').count('养雀笼铁花门.html')==1
    assert sha(folder/'导览/养雀笼铁花门.html')==sha(tmp/('guide'+n)/'养雀笼铁花门.html')
    images=get(w/'画面校验.json')
    assert len(images)==91
    for key,h in images.items():assert sha(folder/'导览/铁花门'/key)==h
    ctrl=get(w/'play-zip.json')
    gate=get(w/'save-zip.json')
    assert ctrl==get(w/'play.json')and gate==get(w/'save.json')
    assert gate['proofSha']==sha(source/'tablets/gate-lattice.tsv')
    assert get(w/'开合推演.json')['sha']==ctrl['sha']
    turns=get(w/'转动净空.json')
    assert turns['samples']==361 and turns['worst']>.041 and turns['opened'][-1]==4.567
    assert len(get(w/'替换清单.json'))==50
    assert len(get(w/'门框扫掠.json')['connections'])==8
    assert get(w/'四面留边.json')['count']==121040 and min(min(a)for a in get(w/'四面留边.json')['fraction'].values())>.038
    for t in get(w/'五路.json'):
        assert t['steps']==routes[t['no']-1]['steps']
        assert t['paths'][0]==routes[t['no']-1]['paths'][0]
    for filename in ['save-zip','play-zip','开合推演','转动净空','门框扫掠','图版','五路','四面留边','替换清单','闭扇套准','画面校验','angles']:
        copy(w/(filename+'.json'),checks/'铁花门'/(filename+'.json'))
    copy(source/'tablets/gate-lattice.tsv',checks/'铁花门/变换角点.tsv')
    copy(source/'tablets/iron.json',checks/'铁花门/构件装配.json')
    copy(base/'notes/iron37.md',checks/'养雀笼铁花门与图证.md')
    write(checks/'铁花门/装配复验.txt','\n'.join(log(k).strip()for k in ['ironfit','zipIron','zipGate','ironLogic','ironGuide','ironUI'])+'\n')
if int(n)>=38:
    w=audit/'moons'
    assert 'PASS Stone towers displays=1062 corners=8496 sites=3' in log('zipFrames')
    assert 'PASS moon routes zip 3 16' in log('zipSail') and 'PASS Three towers zip 1062' in log('zipMoon')
    assert 'PASS Three stone bodies 1062 8496' in log('moonProfile')
    assert 'PASS eight original plates 8 4' in log('moonPaper')
    nmoon=261 if int(n)>=63 else 260
    assert [len(g)for g in get(w/'glides.json')]==[62,nmoon-153,91]
    assert f'PASS moon guide {44+2*nmoon} {nmoon} 8 19' in log('moonGuide')
    assert f'PASS Moon UI {4*nmoon} views 8 stops 60 reverse 18 commands {44+2*nmoon} assets 42 layers 8 sheets 14 pairs' in log('moonUI')
    assert (folder/'导览/atlas.js').read_text('utf8').count('三潭印月.html')==1
    assert sha(folder/'导览/三潭印月.html')==sha(tmp/('guide'+n)/'三潭印月.html')
    d=folder/'导览/三潭印月'
    images=get(w/'图件校验.json')
    assert len(images)==44+2*nmoon
    for key,h in images.items():assert sha(d/key)==h
    st=get(w/'zip.json');tr=get(w/'water-zip.json');ms=get(w/'塔身搭接.json')
    assert get(w/'world.json')==st and get(w/'water.json')==tr
    assert st['proof']==sha(source/'tablets/moon-lattice.tsv')
    assert len(get(w/'替换清单.json'))==51 and st['anchors']==39 and st['dripPoints']==4
    assert ms['shape']['connected']==354 and len(ms['shape']['connections'])==6
    assert len(tr['proof'])==3 and tr['last']-tr['first']==2 and 'maps='+str(tr['last']+1+(15 if int(n)>=39 else 0)+(5 if int(n)>=46 else 0)) in prog
    for tested in tr['proof']:
        for k in ('main','reverse','launch','landing'):
            assert tested[k]['passed'] and tested[k]['width']>=1.54 and tested[k]['minAir']>=3
    specs=get(w/'读图.json')
    for key,art in specs['crops'].items():assert sha(d/'paper'/(key+'.png'))==art['sha']
    assert len(specs['fits'])==3
    assert routes[198]['steps']==150 and routes[198]['paths'][0][-1]==tr['tracks'][0]['launch']['feet']
    assert 'ymy:moon/d1' in func['finish/397'] and 'ymy:moon/m1' in func['finish/397']
    for filename in ['zip','water-zip','塔身搭接','读图','图件校验','替换清单','fixed','glides']:
        copy(w/(filename+'.json'),checks/'三潭印月'/(filename+'.json'))
    copy(source/'tablets/moon-lattice.tsv',checks/'三潭印月/变换角点.tsv')
    copy(source/'tablets/moons.json',checks/'三潭印月/构件装配.json')
    copy(base/'notes/moons38.md',checks/'三潭印月与二仙洞图证.md')
    write(checks/'三潭印月/水陆复验.txt','\n'.join(log(k).strip()for k in ['zipMoon','zipSail','moonProfile','moonGuide','moonUI'])+'\n')
if int(n)>=39:
    w=audit/'maze'
    maze=get(w/'zip.json');fits=get(w/'fit.json');g=get(w/'graph-zip.json');ask=get(w/'hint-zip.json')
    assert maze==get(w/'world.json')and fits['reached']==fits['parts']==maze['displays']==1086
    assert "PASS Rotunda displays=1086 corners=8688 maps=15 paper="+maze['mapSha']in log('zipFrames')
    assert 'PASS Rotunda zip' in log('zipRotunda') and 'PASS Maze graph' in log('zipGraph') and 'PASS Maze hint zip' in log('zipCompass')
    assert 'PASS Maze sources 14' in log('mazePaper') and len(get(w/'details.json'))==14
    assert maze['tiles']==15 and 'maps='+str(maze['last']+1+(5 if int(n)>=46 else 0))in prog
    assert g==get(w/'graph.json') and g['total']==ask['reachable']and len(g['exits'])==20
    assert ask==get(w/'hint.json')and ask['checked']==ask['reachable']*19
    assert [r['steps']for r in routes[72:76]]==[297,378,347,315]
    assert routes[229]['steps']==773 and routes[239]['steps']==routes[240]['steps']==48
    assert len(g['tests'])==32 and sum(not v['links']for v in g['tests'])==7
    papers=get(w/'paper/source.json')
    assert len(papers)==32 and all(r['match']and r['found']==t['links'] and r['name']==t['name']for r,t in zip(papers,g['tests']))
    assert 'PASS Maze guide 17 14 32 10 66'in log('mzGuide') and 'PASS Maze UI '+str(g['total'])+' feet'in log('mazeUI')
    assert get(w/'room.json')['digest']in log('mazeUI')
    for filename in ['万花阵.html','万花阵/立体.js','万花阵/导览.js','万花阵/底本.js']:
        assert sha(folder/'导览'/filename)==sha(tmp/('guide'+n)/filename)
    for filename in ['zip','fit','graph-zip','hint-zip','carton','room','details','views','南面替换']:
        copy(w/(filename+'.json'),checks/'万花阵'/(filename+'.json'))
    for t,out in [('rotunda-lattice.tsv','变换角点.tsv'),('rotunda.json','亭身装配.json'),('flower-proof.tsv','花板底色.tsv')]:
        copy(source/'tablets'/t,checks/'万花阵'/out)
    copy(w/'paper/source.json',checks/'万花阵/地样断面.json')
    paper=(base/'notes/maze39.md').read_text('utf8').replace('3375 至 3389',f"{maze['first']} 至 {maze['last']}")
    write(checks/'万花阵四门与八面亭.md',paper)
    write(checks/'万花阵/游阵复验.txt','\n'.join(log(k).strip()for k in ['mazePaper','zipRotunda','zipGraph','zipCompass','mzGuide','mazeUI'])+'\n')
if int(n)>=40:
    w=audit/'columns'
    table=get(w/'zip.json')
    assert table==get(w/'world.json') and table['displays']==4540 and table['fixed']==404 and table['base']==144
    assert 'PASS Anyou columns displays=4540 corners=36320 sites=4'in log('zipFrames')
    assert 'PASS pillars zip 4540'in log('zipColumns') and 'PASS column tour zip 14 16 8'in log('zipColumnPaths')
    assert get(w/'stops.json')==get(w/'stops-zip.json')
    assert all(d['reached']==d['parts']==1135 and d['holes']for d in get(w/'fit.json'))
    rooms=get(w/'rooms.json')
    assert len(rooms)==9 and len(get(w/'views.json'))==24 and len(get(w/'paper.json'))==15
    assert rooms['west']['source']['red']==rooms['east']['source']['red']==23
    assert 'PASS Anyou guide 9 15 8 24 60 14 'in log('columnGuide')
    assert 'PASS Anyou UI '+str(sum(q['n']for q in rooms.values()))+' items'in log('columnUI')
    assert [routes[i-1]['steps']for i in (245,255,256,257)]==[654,342,284,509]
    assert routes[252]['paths'][0][-1]==get(base/'notes/embark.json')[4]['feet']
    guide=folder/'导览'
    assert sha(guide/'四华表/底本.js')in log('columnUI')
    for f in [tmp/('guide'+n)/'四华表.html',*(tmp/('guide'+n)/'四华表').rglob('*')]:
        if f.is_file():assert sha(f)==sha(guide/f.relative_to(tmp/('guide'+n)))
    for fname in ['zip','fit','stops-zip','paper','rooms','views','替换清单']:
        copy(w/(fname+'.json'),checks/'四华表'/(fname+'.json'))
    copy(source/'tablets/pillar-lattice.tsv',checks/'四华表/变换角点.tsv')
    copy(source/'tablets/columns.json',checks/'四华表/四柱装配.json')
    copy(base/'notes/columns40.md',checks/'安佑宫四华表与双碑亭.md')
    write(checks/'四华表/实模复验.txt','\n'.join(log(k).strip()for k in ['pillarfit','zipColumns','zipColumnPaths','pillarMesh','columnGuide','columnUI'])+'\n')
if int(n)>=41:
    w=audit/'bamboo'
    table=get(w/'zip.json')
    assert table==get(w/'world.json') and table['displays']==3944 and table['regions']['r.7.1.mca']['priorGate']==934
    assert 'PASS Bamboo displays=3944 corners=31552'in log('zipFrames')
    assert 'PASS Bamboo zip 3944'in log('zipbamboosave') and 'PASS bamboo tour zip 18 20 12'in log('zipbamboobook')
    assert get(w/'stops.json')==get(w/'stops-zip.json')
    fits=get(w/'fit.json')
    assert fits['parts']==fits['supported']==3944 and fits['bearings']==1744 and len(fits['doors'])==15
    rooms=get(w/'rooms.json')
    assert len(rooms)==9 and len(get(w/'views.json'))==28 and len(get(w/'paper.json'))==18
    assert rooms['court']['parts']==3944 and rooms['tower']['source']['floors']==[76,87,98] and rooms['east']['source']['offset']==54
    assert 'PASS Bamboo models 9 '+str(sum(q['n']for q in rooms.values())) in log('zipBambooMesh')
    assert 'PASS Wuzhu guide 9 18 12 28 68 18 'in log('bbGuide')
    assert 'PASS Wuzhu UI '+str(sum(q['n']for q in rooms.values()))+' items'in log('bbUI')
    if int(n)==41:
        assert [routes[i-1]['steps']for i in (262,269,279)]==[237,308,7]
        assert sum(routes[i-1]['steps']for i,_ in get(w/'stops.json')['walks'])==1882
    guide=folder/'导览'
    assert sha(guide/'五竹亭/底本.js')in log('bbUI')
    for f in [tmp/('guide'+n)/'五竹亭.html',*(tmp/('guide'+n)/'五竹亭').rglob('*')]:
        if f.is_file():assert sha(f)==sha(guide/f.relative_to(tmp/('guide'+n)))
    for fname in ['world','zip','fit','stops-zip','paper','rooms','views']:
        copy(w/(fname+'.json'),checks/'五竹亭'/(fname+'.json'))
    copy(source/'tablets/bamboo-lattice.tsv',checks/'五竹亭/变换角点.tsv')
    copy(source/'tablets/bamboo.json',checks/'五竹亭/北扇装配.json')
    copy(base/'data/bamboo41.json',checks/'五竹亭/十柱量读.json')
    copy(base/'notes/bamboo41.md',checks/'五竹亭与海岳开襟.md')
    write(checks/'五竹亭/装配与导览复验.txt','\n'.join(log(k).strip()for k in ['bsfit','zipbamboosave','zipbamboobook','zipBambooMesh','bbGuide','bbUI'])+'\n')
if int(n)>=42:
    w=audit/'theatre'
    m=get(w/'motion-zip.json')
    seats=get(w/'stops-zip.json')
    assert seats==get(w/'stops.json') and m==get(w/'motion.json')
    assert (m['parts'],m['frames'],m['ticks'],m['files'],m['lines'])==(282,56,455,118,8135)
    assert len(seats['stops'])==28 and len(seats['walks'])==16
    r=sum(routes[i-1]['steps']for i,_ in seats['walks'])
    assert r==seats['steps'] and seats['commands']==37
    plans=get(w/'plans.json')
    assert set(plans)=={str(i)for i,_ in seats['walks']}
    total=sum(len(x['shades'])for x in plans.values())
    cells=sum(x['source']['cells']for x in plans.values())
    if int(n)==42:
        assert (r,total,cells)==(1544,115,1108471)
    rooms=get(w/'rooms.json')
    size=sum(x['n']for x in rooms.values())
    assert len(rooms)==10 and rooms['shaft']['source']['spans']==[8,8]
    assert len(get(w/'paper.json'))==23 and len(get(w/'views.json'))==36
    assert 'PASS Theatre plans 16 %d %d'%(total,cells) in log('zipStagePlan')
    assert 'PASS Theatre models 10 %d 282'%size in log('zipStageMesh')
    assert 'PASS Cloud chair zip 282 56 455 118 8135 '+m['digest'] in log('zipSeat')
    assert 'PASS Theatre stops zip 28 16 %d %d 37'%(r,seats['links']) in log('zipTheatre')
    guide=folder/'导览'
    code=sha(guide/'三园戏台/底本.js')
    assert 'PASS Theatre guide 10 23 16 36 108 28 '+code in log('stageGuide')
    assert 'PASS Theatre UI %d items 85 views 23 papers %d steps %d plans %s'%(size,r,total,code) in log('stageUI')
    for f in [tmp/('guide'+n)/'三园戏台.html',*(tmp/('guide'+n)/'三园戏台').rglob('*')]:
        if f.is_file():assert sha(f)==sha(guide/f.relative_to(tmp/('guide'+n)))
    for fname in ['chair','motion-zip','stops-zip','paper','views','rooms','plans']:
        copy(w/(fname+'.json'),checks/'三园戏台'/(fname+'.json'))
    copy(base/'data/playhouse42.json',checks/'三园戏台/看戏站位.json')
    copy(base/'notes/theatre42.md',checks/'三园戏台.md')
    write(checks/'三园戏台/游戏与导览校验.txt','\n'.join(log(k).strip()for k in ['zipSeat','zipTheatre','zipStageMesh','zipStagePlan','stageGuide','stageUI'])+'\n')
if int(n)>=43:
    w=audit/'zodiac'
    model=get(source/'tablets/zodiac.json')
    count=len(model['rows'])
    info=get(w/'zip.json')
    show=get(w/'show-zip.json')
    fit=get(w/'fit.json')
    mesh=get(w/'mesh.json')
    assert len(model['figures'])==len(model['anchors'])==len(model['arcs'])==12
    assert info==get(w/'world.json') and show==get(w/'show.json')
    assert count==info['displays']==5467 and info['proof']==sha(source/'tablets/zodiac-lattice.tsv')
    assert mesh['corners']==count*8 and mesh['error']<.000006
    assert len(show['views'])==12 and sum(show['counts'])==588
    assert show['commands']==342 and show['ticks']==640 and show['points']==12196
    assert fit['anchored']==fit['rows']==count-show['staticPieces']==5394
    assert all(q['originGap']<.004 and not q['collisions'] for q in fit['arcs']) and len(fit['dimensions'])==10
    assert 'PASS Zodiac displays=5467 corners=43736 figures=12' in log('zipFrames')
    assert 'PASS Zodiac zip 5467 '+info['proof']in log('zipzodiacsave')
    assert 'PASS Haiyan commands zip 342 466 640 12196' in log('zipzodiaccmd')
    assert 'PASS zodiac mesh 13 48' in log('zmesh')
    code=sha(guide/'海晏堂水钟/数据.js')
    total=sum(q['n']for q in mesh['packets'].values())
    assert 'PASS Haiyan guide '+code in log('zguide')
    assert ('PASS Haiyan UI %d instances 5467 displays 576 arcs 90 views 18 sources %d steps '%(total,routes[301]['steps'])+code)in log('zui')
    for f in [tmp/('guide'+n)/'海晏堂水钟.html',*(tmp/('guide'+n)/'海晏堂水钟').rglob('*')]:
        if f.is_file():assert sha(f)==sha(guide/f.relative_to(tmp/('guide'+n)))
    for fname in ['fit','mesh','zip','show-zip','features','stations','views','assets','像与水弧']:
        copy(w/(fname+'.json'),checks/'海晏堂水钟'/(fname+'.json'))
    copy(base/'notes/zodiac43.md',checks/'海晏堂水钟.md')
    copy(source/'tablets/zodiac-lattice.tsv',checks/'海晏堂水钟/变换角点.tsv')
    copy(source/'tablets/zodiac.json',checks/'海晏堂水钟/十二座像.json')
    copy(base/'data/zodiac43.json',checks/'海晏堂水钟/座次与图上量读.json')
    write(checks/'海晏堂水钟/复验.txt','\n'.join(log(k).strip()for k in ['zfit','zipzodiacsave','zipzodiaccmd','zmesh','zguide','zui'])+'\n')
if int(n)>=44:
    w=audit/'gauge'
    v=get(w/'zip.json')
    assert v==get(w/'world.json')
    assert v['points']==35 and v['cells']==432586
    assert [i['distance']for i in v['areas']]==[6,16,34]
    assert [i['z']for i in v['areas']]==[[1367,1373],[1368,1384],[2440,2474]]
    visited=sum(routes[i['walk']-1]['steps']for i in v['areas'])
    assert v['steps']==visited
    code=sha(guide/'戏场复尺/核尺.js')
    assert 'PASS Gauge zip 35 432586 %d [6, 16, 34]'%visited in log('zipGauge')
    assert 'PASS Gauge cuts 3 2 2' in log('gview')
    assert 'PASS Gauge UI 70 13 6 %d '%(visited*2)+code in log('gUI')
    assert 'PASS Gauge guide 32 70 %d '%visited+code in log('gBuild')
    assert sha(base/'web/gauge.html')==sha(guide/'戏场复尺.html') and sha(base/'web/gauge.js')==sha(guide/'戏场复尺/图版.js')
    for f,entry in get(w/'assets.json').items():assert sha(guide/'戏场复尺'/f)==entry[2]
    for f in ['zip.json','assets.json','柱线与台心.csv']:copy(w/f,checks/'戏场复尺'/f)
    for f in ['readings.json','before.json']:copy(base/'data/seats44'/f,checks/'戏场复尺'/f)
    copy(base/'notes/gauge44.md',checks/'戏场复尺.md')
    write(checks/'戏场复尺/存档及导览复验.txt','\n'.join(log(k).strip()for k in ['zipGauge','gview','gBuild','gUI'])+'\n')
if int(n)>=45:
    w=audit/'fan'
    info=get(w/'zip.json')
    assert info==get(w/'world.json')
    show=get(w/'playzip.json')
    assert show==get(w/'program.json')
    mesh=get(w/'shape.json')
    fit=get(w/'fit.json')
    assert mesh['fit']==fit and mesh['program']==show
    assert mesh['sha']==info['detail']['sha'] and mesh['corners']==44928 and mesh['err']<.000002
    assert [info['links'].count(i)for i in range(3)]==[80,226,8]
    assert info['proof']==sha(source/'tablets/feather-lattice.tsv')
    assert len(mesh['rows'])==fit['fastened']==info['detail']['total']==314
    assert fit['clear'] and fit['states']==72 and fit['ground']==4
    assert fit['approxError']<.011 and fit['pinError']<.00067
    assert show['functions']==141 and show['commands']==6302 and show['operations']==5850
    assert show['targets']==234 and show['ticks']==291 and show['turns']==4 and len(show['views'])==5
    assert 'PASS Feather displays=314 corners=2512' in log('zipFrames')
    assert 'PASS Feather zip 314 '+info['proof'] in log('zipFan')
    assert 'PASS fan commands zip 141 6302 5850 291 '+show['hash']in log('zipWind')
    assert 'PASS Feather motion entities=234 poses=24 turns=4 corners=46800' in log('zipFanCodec')
    assert 'PASS fan mesh 314 24 44928 'in log('fanMesh')
    assert 'PASS Fan photos 16'in log('fanPhotos')
    assert 'PASS Feather fit 72 314'in log('fanfit')
    assets=get(w/'assets.json')
    assert len(assets)==32 and len(get(w/'measurements.json'))==7
    for name,h in assets.items():assert sha(guide/name)==h
    code=sha(guide/'水木明瑟/存档.js')
    assert 'PASS fan guide 32 16 10 '+code in log('fanGuide')
    assert 'PASS feather UI 314 24 60288 16 10 %d '%routes[342]['steps']+code in log('fanUI')
    fold=checks/'水木明瑟'
    for name in ['fit.json','shape.json','zip.json','playzip.json','scenes.json','assets.json','measurements.json','立面复尺.csv','扇架换格.json','poses.tsv']:copy(w/name,fold/name)
    copy(base/'data/fan45/refs.json',fold/'原图依据.json')
    copy(source/'tablets/feather-lattice.tsv',fold/'静态角点.tsv')
    copy(source/'tablets/feather.json',fold/'构件模型.json')
    copy(base/'notes/feather45.md',checks/'水木明瑟.md')
    write(fold/'复验.txt','\n'.join(log(k).strip()for k in ['fanfit','zipFan','zipWind','zipFanCodec','fanMesh','fanPhotos','fanGuide','fanUI'])+'\n')
if int(n)>=46:
    w=audit/'wen'
    info=get(w/'zip.json')
    assert info==get(w/'world.json')
    show=get(w/'playzip.json')
    assert show==get(w/'program.json')
    sheets=get(w/'maps-zip.json')
    assert sheets==get(w/'maps.json')
    assert sheets['first']==get(audit/'maze/world.json')['last']+1
    assert sheets['last']==sheets['first']+4 and len(sheets['items'])==5
    mesh=get(w/'shape.json')
    fit=get(w/'fit.json')
    assert mesh['fit']==fit and mesh['sha']==info['detail']['sha'] and mesh['checked']==42848 and mesh['error']<.000002
    assert fit['parts']==len(mesh['rows'])==info['detail']['total']==9441
    assert info['proof']==sha(source/'tablets/wen-lattice.tsv')
    assert show['expected']==sha(w/'poses.tsv')
    assert fit['steps']==2138 and fit['departments']==[20,33,22,28]
    assert len(get(w/'架位.json'))==len(fit['trips'])==len(mesh['seats'])==103
    assert len(get(w/'换格记录.json'))==696 and len(mesh['plans'])==3
    assert show['functions']==847 and show['commands']==6989 and show['operations']==5356
    assert show['targets']==2678 and show['ticks']==10 and show['period']==72
    assert 'PASS Wenyuan displays=9441 corners=75528' in log('zipFrames')
    assert 'PASS Wen zip 9441 '+info['proof'] in log('zipWen')
    assert 'PASS Wen commands zip 847 6989 5356 '+show['hash']in log('zipDraw')
    assert 'PASS Wen locked maps %d %d 5'%(sheets['first'],sheets['last'])in log('zipWenMap')
    assert 'PASS Wenyuan motion entities=2678 drawers=103 poses=206 corners=42848' in log('zipWenCodec')
    assert 'PASS Wen mesh 9441 42848 3 'in log('wenMesh')
    assert 'PASS Wen photos 34'in log('wenScenery')
    assert 'PASS Wenyuan 120 groups 9441 anchored 2678 moved 2138 one-way steps'in log('wenfit')
    assets=get(w/'assets.json')
    assert len(assets)==61 and len(get(w/'scenes.json'))==34
    for name,h in assets.items():assert sha(guide/name)==h
    code=sha(guide/'文源阁/存档.js')
    assert 'PASS Wen guide 61 34 14 '+code in log('wenGuide')
    assert 'PASS wen UI 75528 42848 2138 %d '%routes[372]['steps']+code in log('wenUI')
    fold=checks/'文源阁'
    for name in ['fit.json','shape.json','zip.json','playzip.json','maps-zip.json','scenes.json','assets.json','sources.json','换格记录.json','架位.json','poses.tsv']:copy(w/name,fold/name)
    for name,outname in [('refs','原图依据'),('marks','书影量取'),('scenes','取景索引')]:
        copy(base/('data/wen46/'+name+'.json'),fold/(outname+'.json'))
    copy(source/'tablets/wen-lattice.tsv',fold/'静态角点.tsv')
    copy(source/'tablets/wen.json',fold/'构件模型.json')
    copy(base/'notes/wen46.md',checks/'文源阁.md')
    write(fold/'复验.txt','\n'.join(log(k).strip()for k in ['wenfit','wencite','zipWen','zipWenMap','zipDraw','zipWenCodec','wenMesh','wenScenery','wenGuide','wenUI'])+'\n')
if int(n)>=47:
    l=audit/'lion'
    info=get(l/'zip.json')
    assert info==get(l/'world.json') and info['proof']==sha(source/'tablets/lion-lattice.tsv')
    assert info['datahash']==sha(source/'tablets/lion.json')
    show=get(l/'playzip.json')
    assert show==get(l/'program.json') and len(show['floors'])==10
    assert show['commands']==40 and show['functions']==10
    mesh=get(l/'shape.json')
    fit=get(l/'fit.json')
    assert mesh['fit']==fit and mesh['sha']==info['detail']['sha'] and mesh['checked']==58840 and mesh['error']<.000002
    assert fit['parts']==len(mesh['rows'])==info['detail']['total']==7355 and fit['connected']==[1,1]
    assert [p['parts']for p in fit['bodies']]==[3675,3680]
    assert len(get(l/'换格记录.json'))==130
    report=get(l/'compare.json')
    assert report['count']==7355 and report['raw']==7631
    assert report['trace']['absolute']<=4.1 and report['trace']['worst']<=10 and len(report['trace']['lines'])==21
    assert len(report['checks'])==9 and report['model']['rms']<2.66 and report['model']['worst']<4.61
    assert len(report['proof'])==7 and sum(t['hit']for t in report['proof'])==3437919
    assert 'PASS Gate lions displays=7355 corners=58840' in log('zipFrames')
    assert 'PASS Gate lions zip 7355 '+info['proof'] in log('zipLion')
    assert 'PASS Gate lion commands zip 10 40 10 '+show['hash']in log('zipLionCmd')
    assert 'PASS gate lions geometry 7355 58840 'in log('lionMesh')
    assert 'PASS Gate photos 26'in log('lionShots')
    assert 'PASS separated axes, two connected components, no penetration of the seat 7355'in log('lionfit')
    assets=get(l/'assets.json')
    assert len(assets)==45 and len(get(l/'scenes.json'))==26
    for name,h in assets.items():assert sha(guide/name)==h
    code=sha(guide/'大宫门/存档.js')
    assert 'PASS gate guide 45 26 12 '+code+' '+str(routes[425]['steps']) in log('lionGuide')
    assert 'PASS lions UI 58840 'in log('lionUI') and str(routes[425]['steps'])+' '+code in log('lionUI')
    fold=checks/'大宫门'
    for name in ['fit.json','shape.json','zip.json','playzip.json','compare.json','scenes.json','assets.json','换格记录.json']:copy(l/name,fold/name)
    for name,outname in [('refs','原图依据'),('specs','取图坐标'),('spots','宫前十站'),('scenes','取景索引'),('reduce','删去的内件'),('occupancy','台座占地')]:
        copy(base/('data/lion47/'+name+'.json'),fold/(outname+'.json'))
    copy(source/'tablets/lion-lattice.tsv',fold/'静态角点.tsv')
    copy(source/'tablets/lion.json',fold/'构件模型.json')
    copy(base/'notes/lion47.md',checks/'大宫门.md')
    copy(base/'notes/狮尺58.md',fold/'双狮测绘参照.md')
    for k in ('relic','lion-scale','east1'):copy(base/('data/lion47/r58_'+k+'.webp'),fold/(k+'.webp'))
    if int(n)==47:
        test=get(audit/'gatepass-zip.json')
        assert test==get(audit/'gatepass.json') and test['cases']==128 and len(test['tests'])==19
        assert log('gatepass').strip()==log('zipGatepass').strip() and 'PASS threshold 128 19 46 5' in log('zipGatepass')
        copy(audit/'gatepass-zip.json',checks/'三园门洞与木扇.json')
        copy(audit/'subsurface.json',checks/'地面下净空.json')
    write(fold/'复验.txt','\n'.join(log(k).strip()for k in ['lionfit','lionref','lionmatrix','zipLion','zipLionCmd','lionMesh','lionShots','lionGuide','lionUI'])+'\n')
if int(n)>=48:
    l=audit/'lan'
    info=get(l/'mapszip.json')
    stela=get(l/'stela.json')
    assert info==get(l/'maps.json') and info['maps']==stela['sha']
    assert info['sequence']==list(range(stela['first'],stela['last']+1)) and stela['count']==24
    assert 'PASS Lanting screen 12 12 '+str(stela['first']) in log('zipFrames')
    assert 'PASS Screen maps zip 24 '+str(stela['first'])+' 393216 '+stela['sha'] in log('zipLanArt')
    show=get(l/'playzip.json')
    assert show==get(l/'play.json') and show['functions']==728 and show['commands']==23933
    assert 'PASS Lanting drift zip 14 13 728 21546 '+show['hash'] in log('zipLan')
    geom=show['geometry']
    assert geom['poses']==247 and geom['parts']==63 and geom['endTick']==960
    assert geom['minimumBank']>.21 and geom['minimumBridge']>.03
    assert geom['cornerCount']==124488 and geom['parsedMoves']==21546
    mesh=get(l/'mesh.json')
    assert mesh['motion']==geom['positions']==sha(l/'poses.bin') and mesh['sha']==sha(l/'site.bin')
    assert [mesh['keys'][k]for k in ['1','3','4']]==[155,5,12]
    assert mesh['boxes']==sum(mesh['keys'].values()) and 'PASS Lanting mesh '+str(mesh['boxes'])+' 63 247 '+mesh['sha'] in log('lanMesh')
    fit=get(l/'register-section.json')
    assert len(fit['distances'])==46 and max(fit['distances'])<.54 and fit['outside']==0
    assert 'PASS path alignment 46'in log('lanfit') and 'PASS original plate crops 8'in log('lanref')
    assert len(get(l/'album.json'))==22 and 'PASS matched views 22'in log('lanPhotos')
    risers=get(l/'risers.json')
    assert risers['maximum']==.5 and risers['head']>=2 and len(risers['stairs'])==26
    yard=get(l/'yard.json')
    assert len(yard['plates'])==2 and (yard['width'],yard['span'])==(20,32)
    assert 'PASS Lanting courtyard 2 20 32 '+yard['grid']['sha256'] in log('zipLanYard')
    assert [routes[j-1]['steps']for j in [443,92]]==[125,167]
    assert f"PASS Lanting steps zip 26 584 {risers['intervals']} 0.5" in log('zipLanSteps')
    if int(n)>=63:
        delta=get(l/'水面排除与踏面核对.json')
        assert delta['volume']==risers['grid']and delta['steps']==584 and delta['current']==risers['intervals']
        assert delta['footContactsEqual'] and delta['stairsEqual']
        assert delta['prior']-delta['current']==sum(t['prior']-t['current'] for t in delta['changed'])
        assert f"PASS Lanting intervals 584 {delta['prior']} {delta['current']} {len(delta['changed'])} {delta['volume']['sha256']}"in log('zipLanDelta')
        if int(n)==63:assert (delta['prior'],delta['current'],len(delta['changed']))==(836,820,16)
        copy(l/'水面排除与踏面核对.json',checks/'兰亭/水面排除与踏面核对.json')
    else:assert risers['intervals']==836
    assets=get(l/'assets.json')
    assert len(assets)==105
    for name,h in assets.items():assert sha(guide/name)==h
    code=sha(guide/'兰亭/存档.js')
    assert 'PASS Lanting guide 105 33 2 292 '+code in log('lanGuide')
    assert 'PASS Lanting UI '+str(mesh['boxes'])+' 124488 'in log('lanUI') and '3841 46 292 105 '+code in log('lanUI')
    fold=checks/'兰亭'
    for name in ['mapszip','stela','playzip','anim','mesh','stations','takes','register-section','risers','yard','plates','album','plans','assets','换格记录']:
        copy(l/(name+'.json'),fold/(name+'.json'))
    for name in ['south-read.png','north-read.png','alignment.webp','site.bin','poses.bin']:copy(l/name,fold/name)
    copy(base/'data/lan48/stream.json',fold/'原图取线.json')
    copy(base/'notes/lan48.md',checks/'兰亭.md')
    write(fold/'复验.txt','\n'.join(log(k).strip()for k in ['lanref','zipLanArt','zipLanSteps','zipLanYard','lanfit','zipLan','lanMesh','lanPhotos','lanGuide','lanUI','zipFahui'])+'\n')
if int(n)>=49:
    basin=audit/'fountain'
    info=get(basin/'fit.json')
    assert info['parts']==9213 and info['connected']==[1,1,1,4]
    assert max(abs(x-y)for x,y in zip(info['stone_cm'],[90,87,165]))<.0001
    assert abs(info['mouth_cm']-42)<.0001 and info['corners']==73704
    assert len(info['fall'])==10 and info['wet']==60 and info['light']==4
    assert [[v[0],v[1][0][0]]for v in info['contacts']]==[[9,1],[19,14],[20,17],[21,18]]
    assert [len(v[1])for v in info['contacts']]==[1,1,1,1]
    assert 'PASS Xieqiqu fit 9213' in log('ftFit')
    pre=get(basin/'world.json')
    assert pre==get(basin/'zip.json') and pre['detail']['total']==info['parts']
    assert 'PASS Xieqiqu zip 9213 '+pre['proof'] in log('zipFountain')
    repl=get(basin/'换格记录.json')
    assert len(repl)==240 and sum(r[4]=='barrier'for r in repl)==19 and sum(r[4]=='air'for r in repl)==221
    ctl=get(basin/'programzip.json')
    assert ctl==get(basin/'program.json') and ctl['functions']==639 and ctl['commands']==7649
    assert ctl['ticks']==600 and ctl['frames']==150 and ctl['counts']['particle']==6600
    assert 'PASS Xieqiqu commands zip 639 7649' in log('zipFountainCmd') and ctl['hash'] in log('zipFountainCmd')
    model=get(basin/'scene.json')
    assert model['sha']==pre['detail']['sha'] and model['error']<.0001 and model['checked']==73704
    assert sum(v['n'] for v in model['mesh'].values())==9447 and len(model['streams'])==14
    assert 'PASS Xieqiqu scene 9213' in log('ftMesh') and model['sha'] in log('ftMesh')
    images=get(basin/'frames.json')
    assert len(images)==22 and [t['key']for t in images if t['actual']]==[s['key']for s in ctl['stations']]
    assert {s['cmd']for s in ctl['stations']}=={'/function yxie:at/'+p['cmd']for p in images}
    assert 'PASS Xieqiqu views 22' in log('ftPhotos')
    views=get(basin/'align.json')
    assert views[0]['silhouetteIoU']>.935 and views[1]['silhouetteIoU']>.89 and len(views[2]['points'])==14
    assert 'PASS Xieqiqu comparison 14' in log('ftAlign')
    guide=folder/'导览'
    paper=get(basin/'sources.json')
    assert len(paper)==13 and 'PASS Xieqiqu sources 7 13'in log('ftRef')
    for o in paper+views:
        f=o['key']+('-model.webp' if 'points'in o else '.webp')
        assert sha(guide/'谐奇趣/图证'/f)==(o['sha'] if 'points'in o else o['web'])
    way=get(basin/'trail.json')
    assert [v['no']for v in way['routes']]==[489,490] and [v['steps']for v in way['routes']]==[322,234]
    assert way['points']==556 and 'PASS Xieqiqu route 556' in log('ftTrail')
    for r in way['routes']:
        match=routes[r['no']-1]
        assert match['paths']==[r['path'],r['path'][::-1]] and match['jumps']==[[],[]]
    assert way['routes'][0]['path'][-1]==way['routes'][1]['path'][0] and way['routes'][1]['path'][-1]==way['routes'][0]['path'][0]
    assert len(get(basin/'direction.json')['cam'])==88 and 'PASS Xieqiqu reverse 88'in log('ftRev')
    assets=get(basin/'guide.json')
    assert len(assets['hashes'])==201 and assets['reverse']==44 and 'PASS Xieqiqu offline guide 201' in log('ftGuide')
    for rel,digest in assets['hashes'].items():assert sha(guide/rel)==digest,rel
    code=sha(guide/'谐奇趣/回读.js')
    assert 'PASS Xieqiqu UI 9447 26 1116 88 221 195 44 '+code in log('ftUI')
    fold=checks/'谐奇趣'
    for f in ['align','sources','direction','trail','frames','fit','programzip','scene','zip','guide','换格记录']:
        copy(basin/(f+'.json'),fold/(f+'.json'))
    copy(base/'data/fountain49/stone.json',fold/'石鱼取线.json')
    copy(base/'notes/fountain49.md',checks/'谐奇趣.md')
    write(fold/'复验.txt','\n'.join(log(k).strip()for k in ['ftRef','ftFit','zipFountain','zipFountainCmd','ftMesh','ftAlign','ftTrail','ftRev','ftPhotos','ftGuide','ftUI'])+'\n')
if int(n)>=50:
    hunt=audit/'hunt'
    info=get(hunt/'fit.json')
    assert info['parts']==8298 and info['connected']==[1]*15+[8,5,5]
    assert all(max(abs(x-y)for x,y in zip(row,[93,50,126]))<.0001 for row in info['lens_cm'])
    assert len(info['feet'])==34 and len(info['fall'])==8 and len(info['ends'])==10
    assert max(info['after'])<.266 and sum(info['after'])/12<.169
    assert 'PASS hunt fit 8298' in log('htFit')
    pre=get(hunt/'world.json')
    assert pre==get(hunt/'zip.json') and pre['detail']['total']==info['parts']
    assert 'PASS Dashuifa zip 8298 '+pre['proof'] in log('zipHunt')
    repl=get(hunt/'换格记录.json')
    assert len(repl)==1028 and sum(r[4]=='barrier'for r in repl)==14 and sum(r[4]=='air'for r in repl)==1014
    ctl=get(hunt/'programzip.json')
    assert ctl==get(hunt/'program.json') and ctl['functions']==342 and ctl['commands']==8948
    assert ctl['ticks']==600 and ctl['frames']==150 and ctl['counts']['particle']==8300
    assert 'PASS Dashuifa commands zip 342 8948' in log('zipHuntCmd') and ctl['hash'] in log('zipHuntCmd')
    model=get(hunt/'scene.json')
    assert model['sha']==pre['detail']['sha'] and model['error']<.000012 and model['checked']==66384
    # 第四十二版把池北墙根的206件旧整格替换为龛壁细部，全部在水帘换格范围内。
    pool_total=14326 if int(n)>=52 else 14532
    assert model['mesh']['pool']['counts']['26']==pool_total-12630
    assert model['mesh']['pool']['n']==pool_total and len(model['streams'])==18 and len(model['water'])==1855
    assert f'PASS Dashuifa scene 8298 {pool_total} 1855 66384' in log('htMesh') and model['sha'] in log('htMesh')
    images=get(hunt/'frames.json')
    assert len(images)==24 and [t['key']for t in images if t['actual']]==[s['key']for s in ctl['stations']]
    assert {s['cmd']for s in ctl['stations']}=={'/function yhunt:at/'+p['cmd']for p in images}
    assert 'PASS Dashuifa views 24' in log('htPhotos')
    reg=get(hunt/'registration.json')
    assert len(reg['rows'])==13 and reg['water']==1855 and reg['stone']==165 and reg['rim']==2625
    assert 'PASS Dashuifa registration 13 2625 2020 1855 165'in log('htRegister')
    guide=folder/'导览'
    paper=get(hunt/'sources.json')
    assert len(paper)==15 and 'PASS Dashuifa sources 8 15'in log('htRef')
    for o in paper:assert sha(guide/'大水法/图证'/(o['key']+'.webp'))==o['web']
    way=get(hunt/'trail.json')
    assert [v['no']for v in way['routes']]==[282,517] and [v['steps']for v in way['routes']]==[188,302]
    assert way['points']==392 and 'PASS Dashuifa routes 392 102'in log('htTrail')
    for r in way['routes']:
        match=routes[r['no']-1]
        assert match['paths']==[r['path'],r['path'][::-1]] and match['jumps']==[[],[]]
    assert way['routes'][0]['path'][::188]==way['routes'][1]['path'][::302]
    assert len(get(hunt/'direction.json')['cam'])==102
    assets=get(hunt/'guide.json')
    assert len(assets['hashes'])==220 and assets['reverse']==51 and 'PASS Dashuifa offline guide 220' in log('htGuide')
    for rel,digest in assets['hashes'].items():assert sha(guide/rel)==digest,rel
    code=sha(guide/'大水法/回读.js')
    assert f'PASS Dashuifa UI {pool_total} 64 52 18 918 15 102 213 101 '+code in log('htUI')
    fold=checks/'大水法'
    for f in ['registration','sources','direction','trail','frames','fit','programzip','scene','zip','guide','换格记录']:
        copy(hunt/(f+'.json'),fold/(f+'.json'))
    copy(hunt/'座心对照.csv',fold/'座心对照.csv')
    copy(base/'data/hunt50/plan.json',fold/'地样取线.json')
    copy(base/'notes/hunt50.md',checks/'大水法.md')
    write(fold/'复验.txt','\n'.join(log(k).strip()for k in ['htRef','htFit','zipHunt','zipHuntCmd','htMesh','htRegister','htTrail','htPhotos','htGuide','htUI'])+'\n')
if int(n)>=51:
    sp=audit/'spires'
    guide=folder/'导览'
    info=get(sp/'fit.json')
    assert info['parts']==8242 and info['physical']==516 and info['wet']==[744,744]
    for v in info['towers']:
        assert v['components']==[1,89,88,8,4,40,80,8] and v['levels']==10 and v['base']==[7,7]
    assert info['samples']==13932 and len(info['fall'])==24
    assert 'PASS spires fit 8242 516 13932 24'in log('spFit')
    assert 'PASS Spires displays=8242 corners=65936'in log('zipFrames')
    pre=get(sp/'world.json')
    assert pre==get(sp/'zip.json') and pre['detail']['total']==info['parts']
    assert 'PASS Spires zip 8242 '+pre['proof'] in log('zipSp')
    repl=get(sp/'换格记录.json')
    assert len(repl)==3666 and sum(r[4]=='barrier'for r in repl)==516 and sum(r[4]=='air'for r in repl)==3150
    ctl=get(sp/'programzip.json')
    assert ctl==get(sp/'program.json') and ctl['functions']==536 and ctl['commands']==15022
    assert ctl['ticks']==600 and ctl['frames']==120 and ctl['counts']['particle']==13920
    assert 'PASS Spires commands zip 536 15022'in log('zipSpCmd')and ctl['hash']in log('zipSpCmd')
    mesh=get(sp/'mesh.json')
    assert mesh['checked']==65936 and mesh['sha']==pre['detail']['sha'] and mesh['error']<.000012
    assert 'PASS spire mesh '+mesh['sha']+' 65936'in log('spMesh')
    assert len(mesh['sides'])==2 and all(s['n']==6383 and s['groups']['19']==772 and len(s['pipes'])==88 and s['maxTransfer']<.000012 for s in mesh['sides'])
    assert len((sp/'管口复核.csv').read_text('utf-8-sig').splitlines())==177
    frames=get(sp/'frames.json')
    assert len(frames)==26 and sum(len(f['modes'])for f in frames)==124 and 'PASS Spires 26 124'in log('spPhotos')
    assert [f['key']for f in frames if f['actual']]==[s['key']for s in ctl['stations']]
    assert all(s['clear']==27 for s in ctl['stations'])and 'PASS spire eyes 16 27'in log('spEyes')
    assert len(get(sp/'viewshed.json'))==16 and sum(s['center']for s in get(sp/'viewshed.json'))==7
    assert len(get(sp/'profiles.json'))==10 and 'PASS spire lenses 10 16'in log('spLens')
    paper=get(sp/'sources.json')
    assert len(paper)==16 and 'PASS spire sources 7 16'in log('spRef')
    for o in paper:assert sha(guide/'双塔/图证'/(o['key']+'.webp'))==o['web']
    dim=get(sp/'dimensions.json')
    assert dim['probes']==[6.752,6.949,7.985]and dim['core']==7 and dim['spots']['groundE']['ew']['reflected']
    assets=get(sp/'guide.json')
    assert len(assets['hashes'])==182 and 'PASS Spires offline guide 182'in log('spGuide')
    for rel,digest in assets['hashes'].items():assert sha(guide/rel)==digest,rel
    assert 'PASS Spires UI 248 176 124 16 14 176 '+sha(guide/'双塔/回读.js') in log('spUI')
    assert (guide/'atlas.js').read_text('utf8').count('双塔.html')==1
    fold=checks/'双塔'
    for f in ['sources','dimensions','sightlines','viewshed','profiles','frames','fit','programzip','mesh','zip','guide','换格记录']:
        copy(sp/(f+'.json'),fold/(f+'.json'))
    copy(sp/'管口复核.csv',fold/'管口复核.csv')
    copy(base/'data/spire51/spots.json',fold/'池边站位.json')
    copy(base/'notes/spires51.md',checks/'双塔.md')
    write(fold/'复验.txt','\n'.join(log(k).strip()for k in ['spRef','spFit','spEyes','zipSp','zipSpCmd','spMesh','spLens','spPhotos','spGuide','spUI'])+'\n')
if int(n)>=52:
    ca=audit/'cascade'
    guide=folder/'导览'
    info=get(ca/'fit.json')
    assert info['parts']==7954 and info['physical']==3360 and info['checks']==[6509,1445,7954]
    assert info['streams']==126 and info['samples']==90720 and len(info['fall'])==33
    assert len(info['marks'])==19 and max(m['px']for m in info['marks'])<=6.08
    assert 'PASS cascade 7954 3360 90720 33'in log('casFit')and info['rows']in log('casFit')
    assert 'PASS Cascade displays=7954 corners=63632'in log('zipFrames')
    pre=get(ca/'world.json')
    assert pre==get(ca/'zip.json') and pre['detail']['total']==info['parts']
    assert 'PASS Cascade zip 7954 '+pre['proof'] in log('zipCas')
    repl=get(ca/'换格记录.json')
    assert len(repl)==info['substitutions'] and sum(r[4]=='barrier'for r in repl)==3360 and sum(r[4]=='air'for r in repl)==4350
    ctl=get(ca/'programzip.json')
    assert ctl==get(ca/'program.json') and ctl['functions']==344 and ctl['commands']==10125
    assert ctl['ticks']==600 and ctl['frames']==150 and ctl['counts']['particle']==9450
    assert 'PASS Cascade commands zip 344 10125'in log('zipCasCmd')and ctl['hash']in log('zipCasCmd')
    mesh=get(ca/'mesh.json')
    assert mesh['checked']==63632 and mesh['sha']==pre['detail']['sha'] and mesh['error']<.000012
    assert 'PASS cascade mesh 63632'in log('casMesh')
    assert mesh['mesh']['n']==8731 and len(mesh['mesh']['levels'])==7 and mesh['mesh']['step']['water']==253
    frames=get(ca/'frames.json')
    assert len(frames)==27 and sum(len(f['modes'])for f in frames)==132 and 'PASS Cascade 27 132'in log('cPhotos')
    assert [f['key']for f in frames if f['actual']]==[s['key']for s in ctl['stations']]
    assert all(s['clear']==27 for s in ctl['stations'])and 'PASS cascade eyes 15 27'in log('cEyes')
    vis=get(ca/'visibility.json')
    assert len(vis['views'])==15 and vis['old']['blocked']==25 and 'PASS visibility' in log('casProofView')
    assert next(v for v in vis['views']if v['key']=='water')['water']==25
    assert len(get(ca/'profiles.json'))==12 and 'align (1310, 1404)'in log('casLens')
    paper=get(ca/'sources.json')
    assert len(paper)==15 and 'PASS cascade sources 15'in log('casRef')
    for o in paper:assert sha(guide/'水帘/图证'/(o['key']+'.webp'))==o['web']
    assets=get(ca/'guide.json')
    assert len(assets['hashes'])==194 and 'PASS Cascade offline 194'in log('cGuide')
    for rel,digest in assets['hashes'].items():assert sha(guide/rel)==digest,rel
    assert 'PASS Cascade UI 54 132 19 15 14 186 '+sha(guide/'水帘/回读.js') in log('cUI')
    assert (guide/'atlas.js').read_text('utf8').count('水帘.html')==1
    fold=checks/'七级水帘'
    for f in ['sources','sightlines','visibility','profiles','frames','fit','programzip','mesh','zip','guide','换格记录']:
        copy(ca/(f+'.json'),fold/(f+'.json'))
    for k,count in [('落点与水束',126),('正面校点',19)]:
        csvname=k+'.csv'
        assert len((ca/csvname).read_text('utf-8-sig').splitlines())==count+1
        copy(ca/csvname,fold/csvname)
    copy(base/'data/cascade52/spots.json',fold/'沿池站位.json')
    copy(base/'notes/cascade52.md',checks/'七级水帘.md')
    write(fold/'复验.txt','\n'.join(log(k).strip()for k in ['casRef','casFit','cEyes','zipCas','zipCasCmd','casMesh','casLens','cPhotos','casProofView','cGuide','cUI'])+'\n')
if int(n)>=53:
    sc=audit/'screen'
    guide=folder/'导览'
    info=get(sc/'fit.json')
    assert info['parts']==13353 and info['physical']==1142 and info['checks']==[8033,649,649,4022]
    assert info['samples']==30834 and info['passage']>=708 and {102,342,534,598}<=set(info['walks'])
    assert 'PASS screen fit 13353 1142 30834'in log('scFit')and info['rows']in log('scFit')
    assert 'PASS Screen displays=13353 corners=106824'in log('zipFrames')
    pre=get(sc/'world.json')
    assert pre==get(sc/'zip.json')and pre['detail']['total']==info['parts'] and pre['detail']['preserved']>=24580
    assert 'PASS Screen zip 13353 '+pre['proof'] in log('zipSc')
    repl=get(sc/'换格记录.json')
    assert len(repl)==info['substitutions']==3840 and sum(r[4]=='barrier'for r in repl)==1142 and sum(r[4]=='air'for r in repl)==2698
    ctl=get(sc/'programzip.json')
    assert ctl==get(sc/'program.json')and ctl['functions']==350 and ctl['commands']==10407
    assert ctl['ticks']==600 and ctl['frames']==150 and ctl['counts']['particle']==9583
    assert 'PASS Screen commands zip 350 10407' in log('zipScCmd') and ctl['hash']in log('zipScCmd')
    gate=get(sc/'control.json')
    assert gate['stamp']==ctl['hash']and gate['checks']==dict(ng=102,go=3,stop=1) and 'PASS Screen control'in log('scGuard')
    mesh=get(sc/'mesh.json')
    assert mesh['checked']==106824 and mesh['sha']==pre['detail']['sha']and mesh['error']<.000006
    assert 'PASS Screen mesh 106824' in log('scMesh') and mesh['mesh']['n']==(14303 if int(n)>=70 else 14289 if int(n)>=55 else 14431) and mesh['mesh']['parts'][12:]==[22,928 if int(n)>=70 else 914 if int(n)>=55 else 1056]
    frames=get(sc/'frames.json')
    assert len(frames)==32 and sum(len(f['modes'])for f in frames)==130 and 'PASS Screen 32 130'in log('scPhotos')
    assert [f['key']for f in frames if f['actual']]==[s['key']for s in ctl['stations']]
    assert ctl['stations']==get(sc/'sightlines.json') and all(s['clear']==27 and s['target']['n']>=12 for s in ctl['stations'])
    assert 'PASS screen eyes 20 27'in log('scEyes')
    assert len(get(sc/'profiles.json'))==16 and 'stone4 (496, 1302)'in log('scLens')
    proof=get(sc/'studies.json')
    assert len(proof)==5 and sum(len(t['points'])for t in proof)==56 and 'PASS profile scan 5 56'in log('scStudy')
    sphere=get(sc/'sphere.json')
    assert len(sphere['frames'])==6 and sum(sphere['counts'].values())==3501 and 'PASS Screen spheres'in log('scSphere')
    paper=get(sc/'sources.json')
    assert len(paper)==22 and 'PASS Screen sources 22'in log('scRef')
    for o in paper:assert sha(guide/'观水法/图证'/(o['key']+'.webp'))==o['web']
    assets=get(sc/'guide.json')
    assert len(assets['hashes'])==229 and 'PASS Screen offline 229'in log('scGuide')
    for rel,digest in assets['hashes'].items():assert sha(guide/rel)==digest,rel
    assert 'PASS Screen UI 33 130 56 20 22 225 '+sha(guide/'观水法/回读.js') in log('scUI')
    assert (guide/'atlas.js').read_text('utf8').count('观水法.html')==1
    fold=checks/'观水法石屏御座'
    for f in ['sources','sightlines','profiles','frames','fit','programzip','mesh','zip','guide','control','sphere','studies','换格记录']:
        copy(sc/(f+'.json'),fold/(f+'.json'))
    for k,count in [('五屏校点',56),('御座与石屏机位',20)]:
        csvname=k+'.csv'
        assert len((sc/csvname).read_text('utf-8-sig').splitlines())==count+1
        copy(sc/csvname,fold/csvname)
    copy(base/'data/screen53/spots.json',fold/'原始机位.json')
    assert sum(sum(p['major'] for p in s['points']) for s in proof)==19
    assert all(t['source']==t['used']=='gamb'for t in proof)
    assert all(p['group']==[6,7,8,7,6][t['key']] and 0<p['projection']<.75 and p['gap']<.000002 and p['delta']<.006 for t in proof for p in t['points'])
    for t in proof:
        assert t['prev']==sha(guide/'观水法/细部'/('prev'+str(t['key'])+'.webp'))
    copy(base/'data/screen54/prior.json',fold/'上版图证.json')
    copy(base/'notes/screen53.md',checks/'观水法石屏御座.md')
    write(fold/'复验.txt','\n'.join(log(k).strip()for k in ['scRef','scFit','scEyes','zipSc','zipScCmd','scGuard','scMesh','scLens','scStudy','scPhotos','scSphere','scGuide','scUI'])+'\n')
if int(n)>=55:
    u=audit/'urn'
    info=get(u/'fit.json')
    assert info['parts']==9778 and info['physical']==78 and info['checks']==[4889]*2
    assert info['samples']==2106 and info['passage']>=746 and {32,102,342,534,598}<=set(info['walks'])
    assert [x[1] for x in info['around'].values()]==[0,0] and info['paving']==98
    assert 'PASS urn fit 9778 78 2106' in log('urnFit') and info['rows'] in log('urnFit')
    assert 'PASS Urn displays=9778 corners=78224'in log('zipFrames')
    pre=get(u/'world.json')
    assert pre==get(u/'zip.json')and pre['detail']['total']==9778 and pre['detail']['preserved']>=37933
    assert 'PASS Urn zip 9778 '+pre['proof'] in log('zipUrn')
    repl=get(u/'换格记录.json')
    assert len(repl)==info['substitutions']==390 and sum(r[4]=='barrier'for r in repl)==78 and sum(r[4]=='air'for r in repl)==312
    ctl=get(u/'programzip.json')
    assert ctl==get(u/'program.json')and ctl['functions']==50 and ctl['commands']==286 and ctl['links']==55
    assert ctl['counts']['tp']==24 and 'PASS Urn commands zip 50 286 55' in log('zipUrnCmd') and ctl['hash']in log('zipUrnCmd')
    route=get(u/'path.json')
    assert ctl['route']==route and route['steps']==84 and len(route['path'])==85 and route['index']==[0,12,21,42,63,72,84]
    assert ctl['stations']==get(u/'sight.json')and len(ctl['stations'])==24 and all(s['clear']==27 and s['target']['n']>=24 for s in ctl['stations'])
    assert 'PASS urn poses 24 24' in log('urnEyes')
    mesh=get(u/'mesh.json')
    assert mesh['checked']==78224 and mesh['sha']==pre['detail']['sha']and mesh['error']<.000006
    assert 'PASS Urn mesh 78224' in log('uMesh')and mesh['mesh']['n']==9876 and mesh['mesh']['parts']==[4889,4889,49,49]
    frames=get(u/'frames.json')
    assert len(frames)==26 and sum(len(f['modes'])for f in frames)==54 and 'PASS Urn 26 54'in log('urnShots')
    assert [f['key']for f in frames[:24]]==[s['key']for s in ctl['stations']]
    assert len(get(u/'profiles.json'))==12 and 'PASS Urn profiles 12 34 2'in log('urnLens')
    assert [len(t['points'])for t in get(u/'overlay.json')]==[17,17]
    paper=get(u/'sources.json')
    assert len(paper)==12 and 'PASS Urn sources 12'in log('urnRef')
    guide=folder/'导览'
    for o in paper:assert sha(guide/'阶前双器/图证'/(o['key']+'.webp'))==o['web']
    assets=get(u/'guide.json')
    assert len(assets['hashes'])==90 and 'PASS Urn offline 90'in log('urnGuide')
    for rel,digest in assets['hashes'].items():assert sha(guide/rel)==digest,rel
    assert 'PASS Urn UI 9876 34 24 54 84 12 12 '+sha(guide/'阶前双器/回读.js') in log('uUI')
    assert (guide/'atlas.js').read_text('utf8').count('阶前双器.html')==1
    fold=checks/'观水法阶前双器'
    assert get(u/'trial.json')[-1]['rms'][2]<11 and 'PASS Urn trial 120' in log('urnTrial')
    for f in ['sources','sight','path','profiles','overlay','frames','fit','programzip','mesh','zip','guide','换格记录','trial']:
        copy(u/(f+'.json'),fold/(f+'.json'))
    for f in ['points','paving','papers','views','occupancy']:copy(base/('data/urn55/'+f+'.json'),fold/(f+'.json'))
    assert len((u/'双器量读.csv').read_text('utf-8-sig').splitlines())==35
    copy(u/'双器量读.csv',fold/'双器量读.csv')
    copy(u/'双器绕腹试排.csv',fold/'双器绕腹试排.csv')
    for j in ['prior.json','vernier.json']:copy(base/'data/urn55'/j,fold/j)
    copy(base/'notes/urn55.md',checks/'观水法阶前双器.md')
    write(fold/'复验.txt','\n'.join(log(k).strip()for k in ['urnTrial','urnRef','urnFit','urnEyes','zipUrn','zipUrnCmd','uMesh','urnLens','urnShots','urnGuide','uUI'])+'\n')
if int(n)>=56:
    u=audit/'obelisk'
    info=get(u/'fit.json')
    assert info['parts']==9422 and info['physical']==160 and info['checks']==[4711]*2
    assert info['samples']==21500 and info['passage']>=874 and {32,102,342,534,598}<=set(info['walks'])
    assert [x[1] for x in info['around'].values()]==[1652,0,0] and info['paving']==30
    assert 'PASS obelisk fit 9422 160 21500' in log('oFit') and info['rows'] in log('oFit')
    assert 'PASS Obelisk displays=9422 corners=75376'in log('zipFrames')
    pre=get(u/'world.json')
    assert pre==get(u/'zip.json')and pre['detail']['total']==9422 and pre['detail']['preserved']>=47711
    assert 'PASS Obelisk zip 9422 '+pre['proof'] in log('zipObelisk')
    repl=get(u/'换格记录.json')
    assert len(repl)==info['substitutions']==510 and sum(r[4]=='barrier'for r in repl)==148 and sum(r[4]=='air'for r in repl)==350
    assert sum(r[4].startswith('polished_diorite_stairs[') and 'half=top'in r[4] for r in repl)==12
    ctl=get(u/'programzip.json')
    assert ctl==get(u/'program.json')and ctl['functions']==50 and ctl['commands']==293 and ctl['links']==55
    assert ctl['counts']['tp']==24 and 'PASS Obelisk commands zip 50 293 55' in log('zipObeliskCmd') and ctl['hash']in log('zipObeliskCmd')
    route=get(u/'path.json')
    assert ctl['route']==route and route['steps']==84 and len(route['path'])==85 and route['index']==[0,4,7,14,22,62,70,77,80,84]
    assert ctl['stations']==get(u/'sight.json')and len(ctl['stations'])==24 and all(s['clear']==27 and s['target']['n']==25 for s in ctl['stations'])
    assert 'PASS obelisk poses 24 25' in log('oEyes')
    mesh=get(u/'mesh.json')
    assert mesh['checked']==75376 and mesh['sha']==pre['detail']['sha']and mesh['error']<.000006
    assert 'PASS Obelisk mesh 75376' in log('oMesh')and mesh['mesh']['n']==9452 and mesh['mesh']['parts']==[4711,4711,15,15]
    frames=get(u/'frames.json')
    assert len(frames)==26 and sum(len(f['modes'])for f in frames)==54 and 'PASS Obelisk 26 54'in log('oShots')
    assert [f['key']for f in frames[:24]]==[s['key']for s in ctl['stations']]
    assert len(get(u/'profiles.json'))==12 and 'PASS Obelisk profiles 12 54 2'in log('oLens')
    assert [len(t['points'])for t in get(u/'overlay.json')]==[27,27]
    paper=get(u/'sources.json')
    assert len(paper)==16 and 'PASS Obelisk sources 16'in log('oRef')
    guide=folder/'导览'
    for o in paper:assert sha(guide/'方塔与盆树/图证'/(o['key']+'.webp'))==o['web']
    assets=get(u/'guide.json')
    assert len(assets['hashes'])==95 and 'PASS Obelisk offline 95'in log('oGuide')
    for rel,digest in assets['hashes'].items():assert sha(guide/rel)==digest,rel
    assert 'PASS Obelisk UI 9452 54 24 54 84 12 16 '+sha(guide/'方塔与盆树/回读.js') in log('oUI')
    assert (guide/'atlas.js').read_text('utf8').count('方塔与盆树.html')==1
    fold=checks/'观水法方塔与盆树'
    for f in ['sources','sight','path','profiles','overlay','frames','fit','programzip','mesh','zip','guide','换格记录']:
        copy(u/(f+'.json'),fold/(f+'.json'))
    for f in ['points','paving','papers','views','occupancy']:
        sourcefile=f+'68' if f=='occupancy'else f+'49' if f=='paving'else f
        copy(base/('data/obelisk56/'+sourcefile+'.json'),fold/(f+'.json'))
    assert len((u/'方塔量读.csv').read_text('utf-8-sig').splitlines())==55
    copy(u/'方塔量读.csv',fold/'方塔量读.csv')
    rib=get(u/'花带对读.json')
    assert rib['segments']==220 and rib['raw']==mesh['raw'] and rib['delta']<.000006
    assert sha(u/'花带逐段定位.csv')==rib['csv'] and 'PASS Ribbon 220 ' in log('oLens')
    for f in ('花带逐段定位.csv','花带对读.json'):copy(u/f,fold/f)
    footfile=u/'方塔前爪与座枋.csv'
    assert 'PASS Foot 4 '+sha(footfile)in log('oFoot') and len(footfile.read_text('utf-8-sig').splitlines())==5
    copy(footfile,fold/footfile.name)
    copy(base/'data/ribbon59/ribbon.json',fold/'卷草原图读点.json')
    copy(base/'data/ribbon59/anchors48.json',fold/'第48版投影记录.json')
    assert len((u/'盆距试排.csv').read_text('utf-8-sig').splitlines())==177
    copy(u/'盆距试排.csv',fold/'盆距试排.csv')
    if int(n)==56:
        plant=get(audit/'植栽与格差.json')
        assert plant['变化格数']==[388780,100912,291649] and plant['矮草花互换'][1]==0 and len(plant['第45版原稿及两次复算相同的文件'])==92
        copy(audit/'植栽与格差.json',checks/'植栽与格差.json')
    copy(base/'notes/obelisk56.md',checks/'观水法方塔与盆树.md')
    write(fold/'复验.txt','\n'.join(log(k).strip()for k in ['oRef','oFit','oEyes','zipObelisk','zipObeliskCmd','oMesh','oLens','oFoot','oShots','oGuide','oUI'])+'\n')
if int(n)>=57:
    u=audit/'baroque'
    info=get(u/'fit.json')
    assert info['parts']==9862 and info['physical']==576 and info['checks']==[4104,4104,827,827]
    assert info['samples']==72000 and info['passage']>=3242 and {32,66,72,102,342,534,598,724,725}<=set(info['walks'])
    assert all(s[1]==0 for k,s in info['around'].items() if k!='grid')
    assert info['around']['grid'][2]==0 and info['contacts']==[42,42,52,52] and info['paving']==96
    assert [q['clear']for q in info['openings']]==[3.568,3.568,2.55167,2.55167]
    assert 'PASS baroque fit 9862 576 72000' in log('bFit')and info['rows']in log('bFit')
    assert 'PASS Baroque displays=9862 corners=78896'in log('zipFrames')
    pre=get(u/'world.json')
    assert pre==get(u/'zip.json')and pre['detail']['total']==9862 and pre['detail']['preserved']>=57133
    assert 'PASS Baroque zip 9862 '+pre['proof'] in log('zipBaroque')
    repl=get(u/'换格记录.json')
    assert len(repl)==info['substitutions']==1344 and sum(r[4]=='barrier'for r in repl)==576 and sum(r[4]=='air'for r in repl)==768
    ctl=get(u/'programzip.json')
    assert ctl==get(u/'program.json')and ctl['functions']==72 and ctl['commands']==586 and ctl['links']==81
    assert ctl['counts']['tp']==34 and 'PASS Baroque commands zip 72 586 81' in log('zipBaroqueCmd') and ctl['hash']in log('zipBaroqueCmd')
    route=get(u/'path.json');foot=get(u/'supports.json')
    assert ctl['route']==route and [s['steps']for s in route]==[132,148]
    assert 'PASS Baroque footsteps 282'in log('bFloor')
    for k,s in enumerate(route):
        assert len(s['path'])==s['steps']+1==len(foot[k]['states'])
        assert s['path']==routes[s['no']-1]['paths'][0]and s['path'][::-1]==routes[s['no']-1]['paths'][1]
        assert len(s['stops'])==10 and all(v not in ('air','grass_block','dirt','barrier','water') for v in foot[k]['solids'])
    assert ctl['stations']==get(u/'sight.json')and len(ctl['stations'])==34 and all(s['clear']==27 and s['target']['n']==25 for s in ctl['stations'])
    assert 'PASS baroque poses 34 25' in log('bEyes')
    mesh=get(u/'mesh.json')
    assert mesh['checked']==78896 and mesh['sha']==pre['detail']['sha']and mesh['error']<.000006
    assert 'PASS Baroque mesh 78896'in log('bWeb')and mesh['mesh']['n']==(16616 if int(n)>=70 else 16593 if int(n)>=61 else 16539) and mesh['mesh']['parts']==([4104,4104,827,827,3351,3403] if int(n)>=70 else [4104,4104,827,827,3339,3392] if int(n)>=61 else [4104,4104,827,827,3312,3365])
    frames=get(u/'frames.json')
    assert len(frames)==42 and sum(len(f['modes'])for f in frames)==126 and 'PASS Baroque 42 126'in log('bShots')
    assert [f['key']for f in frames[:34]]==[s['key']for s in ctl['stations']]
    assert len(get(u/'profiles.json'))==43 and 'PASS Baroque profiles 43 80 2'in log('bLens')
    assert [len(t['points'])for t in get(u/'overlay.json')]==[40,40]
    paper=get(u/'sources.json')
    assert len(paper)==17 and 'PASS Baroque sources 17'in log('bRef')
    for o in paper:assert sha(guide/'洋门与夹道/图证'/(o['key']+'.webp'))==o['web']
    assets=get(u/'guide.json')
    assert len(assets['hashes'])==205 and 'PASS Baroque offline 205'in log('bGuide')
    for rel,digest in assets['hashes'].items():assert sha(guide/rel)==digest,rel
    assert ('PASS Baroque UI '+('16616' if int(n)>=70 else '16593' if int(n)>=61 else '16539')+' 160 34 126 282 43 17 ')+sha(guide/'洋门与夹道/回读.js') in log('bUI')
    assert (guide/'atlas.js').read_text('utf8').count('洋门与夹道.html')==1
    fold=checks/'观水法洋门与夹道'
    for f in ['sources','sight','path','plan','supports','levels','profiles','overlay','frames','fit','programzip','mesh','zip','guide','换格记录']:
        copy(u/(f+'.json'),fold/(f+'.json'))
    for f in ['points','paving','papers','camera','occupancy']:copy(base/('data/baroque57/'+f+'.json'),fold/(f+'.json'))
    changes=get(u/'changes.json')
    assert changes['rows']==160 and changes['sha']==sha(u/'第47至48版洋门对读.csv')
    assert [c['closer'] for c in changes['summaries'] if c['kind']==1]==[6,6]
    assert 'PASS Baroque historical '+changes['sha'] in log('bUI')
    copy(u/'changes.json',fold/'changes.json')
    for orig in ['洋门量读.csv','overlay.json','points.json','sums.json']:
        copy(base/'data/returns58/v47'/orig,fold/('第47版_'+orig))
    for k,t in [('洋门量读',81),('夹道脚位',283),('第47至48版洋门对读',161)]:
        assert len((u/(k+'.csv')).read_text('utf-8-sig').splitlines())==t
        copy(u/(k+'.csv'),fold/(k+'.csv'))
    if int(n)==57:
        plant=get(audit/'植栽与格差.json')
        assert plant['变化格数']==[65142,64982,64998,440,26]and plant['涉及区域']==[28,28,28,1,1]
        assert plant['矮草花互换']==0 and plant['原版放置失败']==[8,0,0]and len(plant['白郁金香'])==8 and plant['题额相等']
        assert len(plant['石托逐格'])==26 and len(plant['区域校验'])==88
        copy(audit/'植栽与格差.json',checks/'植栽与格差.json')
    copy(base/'notes/baroque57.md',checks/'观水法洋门与夹道.md')
    notes=[]
    for k in ['bRef','bFit','bEyes','zipBaroque','zipBaroqueCmd','bWeb','bLens','bMap','bFloor','bShots','bGuide','bUI']:
        rows=log(k).strip().splitlines()
        if k=='bLens' and int(n)==57:
            rows=log('bLensAlt').strip().splitlines()+[t for t in rows if not t.startswith(('east ','west '))]
        notes.extend(rows)
    write(fold/'复验.txt','\n'.join(notes)+'\n')
if int(n)>=60:
    relief=checks/'三园地势'
    hydroBase=get(audit/'bridge-approaches.json')
    stats=hydroBase['summary']
    assert stats['bridges']==26 and stats['heads']==34
    if int(n)>=61:
        assert stats['steps']==(4382 if int(n)>=62 else 4390) and stats['roads']==55 and stats['points']==1182
        assert stats['crossings']==34 and stats['crossingSteps']==3954
        spans=hydroBase['crossings']
        assert sum(len(r['layers'])for r in spans)==2011
        assert sum(len(c)for r in spans for c in r['layers'])==22585
        for name,target in [('waterproof.json','河床与梁底坐标.json'),('crossings.json','过桥逐步坐标.json')]:
            copy(base/'data/relief60'/name,relief/target)
    else:assert stats['steps']==3882 and stats['roads']==45 and stats['points']==448
    assert sum(len(p['points'])for p in hydroBase['samples'])==stats['points']
    for k in ('grid','lettergrid','Anvil','ZIP'):
        rec=get(audit/f'bridge-{k}.json')
        assert rec['source']==k and rec['sha256']==sha(audit/'bridge-approaches.json')
        for field,value in stats.items():assert rec[field]==value
        copy(audit/f'bridge-{k}.json',relief/('桥路回读-'+k+'.json'))
    copy(audit/'bridge-approaches.json',relief/'桥路及抽查点.json')
    data=get(audit/'地势/三园断面.json')
    assert len(data['links'])==(89 if int(n)>=61 else 79) and len(data['sections'])==6
    if int(n)>=61:
        assert len(data['crossings'])==len(spans)==34
        for l,r in zip(spans,data['crossings']):
            assert all(r[k]==value for k,value in l.items()) and r['note']
        assert sum(bool(t.get('route'))for t in data['crossings'])>=19
    assert [i['path']for i in data['links']]==[i['path']for i in hydroBase['links']]
    assert all(len(k['values'])==k['length']+1 and all(s[2]&2 for s in k['values'])for k in data['sections'])
    assert (folder/'导览/三园地势.html').is_file()and '三园地势.html' in (folder/'导览/三园漫游.html').read_text('utf8')
    copy(audit/'地势/三园断面.json',relief/'三园断面.json')
    copy(source/'terrain-difference.json',relief/'地面升降.json')
    copy(source/'approach-work.json',relief/'桥路用地.json')
    assert get(source/'terrain-difference.json')['fixedChanged']==0
    report=get(audit/'pond/zip.json')
    assert report==get(audit/'pond/world.json')==get(audit/'pond/install.json')
    for task in ['zipFrames','verifyFrames']:
        assert 'PASS Pond petals=1680 corners=13440 fish=32 variants=8'in log(task)
    assert 'PASS pond zip 168 1680 32'in log('zipPool')and report['sha256']in log('zipPool')
    copy(audit/'pond/zip.json',relief/'鱼群与莲花.json')
    copy(source/'tablets/schools-lattice.tsv',relief/'游鱼初始记录.txt')
    copy(source/'tablets/petals-lattice.tsv',relief/'花瓣角点.txt')
    rawKeel=get(audit/'船底与桨叶原位.json')
    decKeel=get(audit/'检查船底-zip.json')
    assert decKeel==get(audit/'检查船底-world.json')
    assert [r['side']for r in decKeel['waterways']]==list('北东南西')
    beds={'北': {'clay': 32, 'gravel': 32, 'sand': 10, 'dirt': 8, 'stone': 3}, '东': {'sand': 7, 'stone': 12, 'gravel': 25, 'dirt': 8, 'clay': 33}, '南': {'clay': 29, 'gravel': 28, 'stone': 11, 'sand': 11, 'dirt': 6}, '西': {'clay': 34, 'gravel': 28, 'stone': 13, 'sand': 5, 'dirt': 5}}
    assert all(r['layers']['62']==beds[r['side']] and all(r['layers'][str(h)]=={'water':85}for h in (63,64,65))for r in decKeel['waterways'])
    landing=decKeel.get('g719',[])
    deck=decKeel.get('g509',[])
    if int(n)>=71:
        assert len(deck)==51 and all(r[:4] in rawKeel for r in deck)
    assert decKeel['total']==len(rawKeel)-len(landing)-len(deck)==decKeel['wood']+decKeel['cabins']
    if int(n) in (67,68,69,70,71,72,73,74,75):
        assert len(landing)==18 and all(r in rawKeel for r in landing)
        assert {tuple(r[:3])for r in landing}=={(x,65,923)for x in range(4748,4757)}|{(4748,65,921),(4756,65,921)}|{(x,65,922)for x in range(4749,4756)}
    assert decKeel['cabins']==sum(r[3]=='cave_air'for r in rawKeel)
    assert not any(r[3]in('air','void_air')for r in rawKeel)
    indexKeel={tuple(r[:3]):r[-1]for r in rawKeel}
    assert len(indexKeel)==len(rawKeel)
    for chain in decKeel['paddles']:
        assert indexKeel[tuple(chain[0][:3])]==chain[0][3]and chain[-1][1]>=66
        assert all(max(abs(i-j)for i,j in zip(p[:3],q[:3]))==1 for p,q in zip(chain,chain[1:]))
    assert 'PASS keel world 'in log('keel')and 'PASS keel zip 'in log('zipKeel')
    copy(audit/'船底与桨叶原位.json',relief/'水线以下原位.json')
    copy(audit/'检查船底-zip.json',relief/'船底与桨叶.json')
    copy(base/'notes/relief60.md',checks/'三园地势与桥路水岸.md')
    if int(n)>=61:copy(base/'notes/relief61.md',checks/'三园桥涵与院墙.md')
    if int(n)>=62:copy(base/'notes/relief62.md',checks/'九洲桥岸与山路.md')
    if int(n)>=63:copy(base/'notes/relief63.md',checks/'两岸桥路与院门.md')
    if int(n)==63:
        assert 'PASS shoreatlas 21 23 4420 4' in log('shoreAtlas')
        assert len(get(audit/'两岸桥路/机位.json'))==23
        assert len(get(audit/'walk-all.json'))==924
        assert len(get(audit/'检查船底-zip.json')['waterways'])==4
        for p in [audit/'两岸桥路/两岸桥路随行图.html',audit/'地势/三园山水自选断面.html']:
            assert p.stat().st_size>500_000,p
            copy(p,checks/p.name)
        for p in [base/'data/relief60/bridge160_52-53.json',tmp/'field63/两岸桥孔与南滩.json',audit/'两岸桥路/机位.json',audit/'检查船底-zip.json']:
            copy(p,checks/'两岸桥路'/p.name)
    if int(n)>=64:
        summaryRoad=get(audit/'roads-ZIP.json')
        roadGrid=get(audit/'roads-lettergrid.json')
        assert summaryRoad['failures']==roadGrid['failures']==0
        assert summaryRoad['directed']==2*summaryRoad['edges'] and summaryRoad['sha256']==roadGrid['sha256']
        nav=audit/'步行网络'
        decoded=get(nav/'Java复读.json')
        assert decoded['different']==0 and decoded['chunks']==({68:87113,69:87407,70:87588,71:87621,72:87621,73:87627,74:87627,75:87627}.get(int(n),87041)) and decoded['tag']==tag
        assert decoded['zip']==sha(folder/'圆明三园·Java 1.20.1.zip')
        routePack=get(nav/'Java/网格验证.json')
        full=get(nav/'Java/统计.json')
        run=get(nav/'Java/抽走.json')
        assert run['edition']==int(n)-10 and run['tests']==len(run['samples'])
        assert routePack['walks']==full['routes']==len(routes)
        assert routePack['steps']==sum(len(p)-1 for r in routes for p in r['paths'])==2*sum(r['steps'] for r in routes)==get(audit/'walk-packed.json')['steps'] and not any(any(r['jumps'])for r in routes)
        assert routePack['sites']==sum(bool(q.get('place'))for q in registry)
        assert routePack['sha256']==sha(nav/'Java/线路网.deflate')
        assert routePack['groups']==full['groups']
        assert len(get(nav/'Java/近邻.json'))*2==full['groups']*(full['groups']-1)
        navhtml=folder/'导览/三园寻路图.html'
        assert navhtml.stat().st_size>2000000
        assert routePack['sha256']in navhtml.read_text('utf8')
        assert '三园寻路图.html' in (folder/'导览/三园漫游.html').read_text('utf8')
        assert '三园寻路图.html#g=' in (folder/'导览/三园步行.html').read_text('utf8')
        for file in ('Java复读.json','Java/网格验证.json','Java/统计.json','Java/迁点.json','Java/抽走.json','Java/walk.json'):
            copy(nav/file,checks/'步行网络'/('到访分组.json'if file.endswith('walk.json')else Path(file).name))
        for file in [audit/'roads-ZIP.json',audit/'roads-lettergrid.json',source/'path-grade.json']:
            copy(file,checks/'步行网络'/file.name)
        copy(audit/'地势/三园山水自选断面.html',checks/'三园山水自选断面.html')
        print('PASS routing',full['routes'],full['stations'],full['groups'],run['steps'],summaryRoad['directed'])
    if int(n)==64:
        assert (len(routes),len(registry),routePack['steps'],routePack['cells'])==(954,1460,459078,6634886)
        assert (summaryRoad['nodes'],summaryRoad['edges'],summaryRoad['crossings'],summaryRoad['strips'],summaryRoad['stripSteps'])==(255743,470875,14,72,6776)
        assert run['tests']==18 and run['steps']==31646 and run['downloads'][0]['returnSteps']==287
        assert run['downloads'][0]['sha256']==sha(tmp/'field64/check950.csv')
        assert len(get(audit/'stone-slots.json')['rows'])==7
        assert 'PASS water 1761 212' in log('twoWater')
        assert 'PASS double view 23 9 12' in log('folio54')
        body=audit/'溪口与三园通路'
        tally=get(body/'两版水位校验.json')
        assert tally['columns']==1761 and tally['patches']==212 and tally['stream']['wet']==[546,88]
        assert sum(tally['bed'].values())==1761 and sha(body/'水下逐列.csv')==tally['csvSHA']
        lens=get(body/'图证位置.json')
        assert tally['archives']==lens['source'] and tally['archives'][1]==decoded['zip']
        assert len(lens['lenses'])==23 and len(lens['proofs'])==9
        for x in lens['lenses']:
            assert routes[x['line']-1]['name']==x['route'] and x['name']==registry[x['near']-1]['name']
        copy(base/'notes/relief64.md',checks/'溪口与三园通路.md')
        copy(body/'溪口与三园通路.html',checks/'溪口与三园通路.html')
        for p in [body/'图证位置.json',body/'两版水位校验.json',body/'机位53.json',body/'机位54.json',body/'水下逐列.csv',
                  audit/'stone-slots.json',base/'data/relief60/shuimu64.json',base/'data/relief60/bridge-decks64.json']:
            copy(p,checks/'溪口与三园通路'/p.name)
        copy(tmp/'field64/check950.csv',checks/'步行网络/第950线回程.csv')
        copy(tmp/'field64/traverse.csv',checks/'步行网络/西河两桥间的直线断面.csv')
        print('PASS riverfolio',tally['stream']['wet'],tally['columns'],len(lens['lenses']))
    if int(n)==65:
        assert (len(routes),len(registry),routePack['steps'],routePack['sites'])==(1002,1471,489024,1411)
        assert (summaryRoad['nodes'],summaryRoad['edges'],summaryRoad['crossings'],summaryRoad['strips'],summaryRoad['stripSteps'])==(254871,469252,24,110,10344)
        assert run['tests']>=36 and run['downloads'][0]['returnSteps']==1912 and run['downloads'][0]['guide']==1001
        assert run['downloads'][0]['sha256']==sha(tmp/'field65/check1001.csv')
        assert len(get(audit/'stone-slots.json')['rows'])==7
        assert 'PASS water 1793 244 32' in log('twoWater')
        assert 'PASS double view 32 18 17' in log('folio55')
        sub='稻田桥路与杏花春馆'
        body=audit/sub
        tally=get(body/'两版水位校验.json')
        assert tally['columns']==1793 and tally['patches']==244 and tally['thin']==[792,0] and tally['clearanceCount']==32
        assert sum(tally['bed'].values())==1793 and sha(body/'水下逐列.csv')==tally['csvSHA']
        assert sha(body/'本版清退的土块.csv')==tally['repairedSHA'] and len(tally['spans'])==10
        assert tally['field']['wetL']['total']==1628 and tally['field']['ways']['tiles']==1677
        assert tally['boat']['start']==[2329,66,788] and tally['boat']['end']==[2329,66,766]
        lens=get(body/'图证位置.json')
        assert tally['archives']==lens['source'] and tally['archives'][1]==decoded['zip']
        assert len(lens['lenses'])==32 and len(lens['proofs'])==18 and lens['images']==64
        for x in lens['lenses']:
            assert routes[x['line']-1]['name']==x['route'] and x['name']==registry[x['near']-1]['name']
            assert x['steps']==routes[x['line']-1]['steps'] and x['delta']>200
        copy(base/'notes/relief65.md',checks/(sub+'.md'))
        copy(body/(sub+'.html'),checks/(sub+'.html'))
        for p in [body/'图证位置.json',body/'两版水位校验.json',body/'机位54.json',body/'机位55.json',body/'水下逐列.csv',
                  body/'本版清退的土块.csv',audit/'stone-slots.json',base/'data/relief60/fieldways.json',base/'data/relief60/bridge-decks64.json',
                  base/'data/relief60/river-cameras55.json',base/'data/relief60/river-notes55.json']:
            copy(p,checks/sub/p.name)
        copy(tmp/'field65/check1001.csv',checks/'步行网络/第1001线回程.csv')
        print('PASS riverfolio',tally['field']['wetL']['total'],tally['columns'],len(lens['lenses']))
    if int(n)==66:
        assert (len(routes),len(registry),routePack['steps'],routePack['sites'])==(1062,1513,520790,1453)
        assert (summaryRoad['nodes'],summaryRoad['edges'],summaryRoad['crossings'],summaryRoad['strips'],summaryRoad['stripSteps'])==(255176,469348,27,123,11644)
        assert run['tests']==106 and run['steps']==61678 and run['downloads'][0]['returnSteps']==1912 and run['downloads'][0]['guide']==1001
        assert run['downloads'][0]['sha256']==sha(tmp/'field66/check1001.csv')
        assert len(get(audit/'stone-slots.json')['rows'])==7
        assert 'PASS water 1873 267 40' in log('twoWater')
        assert 'PASS double view 50 34 25' in log('folio56')
        sub='三园复墙与山水关'
        body=audit/sub
        tally=get(body/'两版水位校验.json')
        assert tally['columns']==1873 and tally['patches']==267 and tally['thin']==[863,0] and tally['clearanceCount']==40
        assert sum(tally['bed'].values())==1873 and sha(body/'水下逐列.csv')==tally['csvSHA']
        assert sha(body/'本版清退的土块.csv')==tally['repairedSHA'] and len(tally['spans'])==13
        assert tally['field']['wetL']['total']==1628 and tally['field']['ways']['tiles']==1677
        assert tally['boat']['start']==[2329,66,788] and tally['boat']['end']==[2329,66,766]
        lens=get(body/'图证位置.json')
        assert tally['archives']==lens['source'] and tally['archives'][1]==decoded['zip']
        assert len(lens['lenses'])==50 and len(lens['proofs'])==34 and lens['images']==100
        for x in lens['lenses']:
            assert routes[x['line']-1]['name']==x['route'] and x['name']==registry[x['near']-1]['name']
            assert x['steps']==routes[x['line']-1]['steps'] and x['delta']>200
        copy(base/'notes/relief66.md',checks/(sub+'.md'))
        copy(body/(sub+'.html'),checks/(sub+'.html'))
        for p in [body/'图证位置.json',body/'两版水位校验.json',body/'机位55.json',body/'机位56.json',body/'水下逐列.csv',
                  body/'本版清退的土块.csv',audit/'stone-slots.json',base/'data/relief60/fieldways.json',base/'data/relief60/bridge-decks64.json',
                  base/'data/relief60/river-cameras56.json',base/'data/relief60/river-notes56.json']:
            copy(p,checks/sub/p.name)
        for d in run['downloads']:
            i=d['guide']
            assert sha(tmp/f'field66/check{i}.csv')==d['sha256']
            copy(tmp/f'field66/check{i}.csv',checks/f'步行网络/第{i}线回程.csv')
        assert [r['guide'] for r in run['downloads']]==[1001,1043,1053,1054,1059]
        assert sha(tmp/'field66/browser1043.csv')==run['downloads'][1]['sha256']
        assert {k['near']for k in lens['lenses']}==set(range(1472,1514))
        wallTest=get(body/'墙线与水关校验.json')
        hills=get(body/'图录588山地核对.json')
        stations=get(body/'站位分组变化.json')
        for k in ['wallStage','wallSigned','wallGame']:assert wallTest['hash']in log(k)
        assert wallTest['zip']==decoded['zip'] and wallTest['points']==14050 and wallTest['unique']==14040
        assert len(wallTest['lines'])==26 and all(not d['breaks'] and not d['void'] and not d['restarts']for d in wallTest['lines'])
        assert wallTest['samples']==441 and sum(wallTest['bed'].values())==441 and wallTest['sameGroup']
        assert sha(body/'26段墙身逐列.csv')==wallTest['wallCSV']and sha(body/'两闸七孔逐列.csv')==wallTest['waterCSV']
        assert hills['sources']==tally['archives'] and hills['raised']==1485568 and hills['soils']==1484842
        assert stations['main']==[1356,1364]and stations['separate']==[55,89]and stations['csv']==sha(body/'站位分组变化.csv')
        assert 'PASS wallsections 26 42 14050'in log('wallPage') and sha(body/'墙线与山势.html')in log('wallPage')
        copy(body/'墙线与山势.html',checks/'墙线与山势.html')
        for name in ('26段墙身逐列.csv','两闸七孔逐列.csv','墙线与水关校验.json','图录588山地核对.json','站位分组变化.csv','站位分组变化.json'):
            copy(body/name,checks/sub/name)
        copy(tmp/'trial66/check/lotusMove.csv',checks/sub/'东夹河荷叶调整.csv')
        print('PASS riverfolio',tally['field']['wetL']['total'],tally['columns'],len(lens['lenses']),wallTest['points'],hills['soils'])
    if int(n)==67:
        assert (len(routes),len(registry),routePack['steps'],routePack['sites'])==(1123,1592,558842,1533)
        assert (summaryRoad['nodes'],summaryRoad['edges'],summaryRoad['crossings'],summaryRoad['strips'],summaryRoad['stripSteps'])==(255699,469929,30,132,11476)
        assert run['tests']==210 and run['steps']==145172 and run['downloads'][0]['returnSteps']==1912 and run['downloads'][0]['guide']==1001
        assert run['downloads'][0]['sha256']==sha(tmp/'field67/check1001.csv')
        assert len(get(audit/'stone-slots.json')['rows'])==7
        assert 'PASS water 2077 291 1' in log('twoWater')
        assert 'PASS double view 91 68 50' in log('folio57')
        sub='含晖马道与曲院西堤'
        body=audit/sub
        tally=get(body/'两版水位校验.json')
        assert tally['columns']==2077 and tally['patches']==291 and tally['thin']==[1034,0] and tally['clearanceCount']==1
        assert sum(tally['bed'].values())==2077 and sha(body/'水下逐列.csv')==tally['csvSHA']
        assert sha(body/'本版清退的土块.csv')==tally['repairedSHA'] and len(tally['spans'])==27
        assert tally['field']['wetL']['total']==1628 and tally['field']['ways']['tiles']==1677
        assert tally['boat']['start']==[2329,66,788] and tally['boat']['end']==[2329,66,766]
        lens=get(body/'图证位置.json')
        assert tally['archives']==lens['source'] and tally['archives'][1]==decoded['zip']
        assert len(lens['lenses'])==91 and len(lens['proofs'])==68 and lens['images']==182
        for x in lens['lenses']:
            assert routes[x['line']-1]['name']==x['route'] and x['name']==registry[x['near']-1]['name']
            assert x['steps']==routes[x['line']-1]['steps'] and x['delta']>200
        copy(base/'notes/relief67.md',checks/(sub+'.md'))
        copy(base/'notes/hanhui67.md',checks/sub/'含晖园地势与马道.md')
        copy(body/(sub+'.html'),checks/(sub+'.html'))
        for p in [body/'图证位置.json',body/'两版水位校验.json',body/'机位57.json',body/'机位56.json',body/'水下逐列.csv',
                  body/'本版清退的土块.csv',audit/'stone-slots.json',base/'data/relief60/fieldways.json',base/'data/relief60/bridge-decks64.json',
                  base/'data/relief60/river-cameras57.json',base/'data/relief60/river-notes57.json']:
            copy(p,checks/sub/p.name)
        for d in run['downloads']:
            i=d['guide']
            assert sha(tmp/f'field67/check{i}.csv')==d['sha256']
            copy(tmp/f'field67/check{i}.csv',checks/f'步行网络/第{i}线回程.csv')
        assert [r['guide'] for r in run['downloads']]==[1001,1043,1053,1054,1059,1104,1107,1114,1116,1117,1121]
        assert sha(tmp/'field67/browser1043.csv')==run['downloads'][1]['sha256']
        assert {k['near']for k in lens['lenses']}==(set(range(1514,1593))|{305,307,582,658,907,914,916,1501})
        wallTest=get(body/'墙线与水关校验.json')
        hills=get(body/'图录588山地核对.json')
        stations=get(body/'站位分组变化.json')
        for k in ['wallStage','wallSigned','wallGame']:assert wallTest['hash']in log(k)
        assert wallTest['zip']==decoded['zip'] and wallTest['points']==15610 and wallTest['unique']==15595
        assert len(wallTest['lines'])==34 and all(not d['breaks'] and not d['void'] and not d['restarts']for d in wallTest['lines'])
        assert wallTest['samples']==441 and sum(wallTest['bed'].values())==441 and wallTest['sameGroup']
        assert sha(body/'34段墙身逐列.csv')==wallTest['wallCSV']and sha(body/'两闸七孔逐列.csv')==wallTest['waterCSV']
        assert hills['sources']==tally['archives'] and hills['raised']==1473774 and hills['soils']==1472340
        assert stations['main']==[1364,1503]and stations['separate']==[89,30]and stations['csv']==sha(body/'站位分组变化.csv')
        assert 'PASS wallsections 34 87 15610'in log('wallPage') and sha(body/'墙线与山势.html')in log('wallPage')
        copy(body/'墙线与山势.html',checks/'墙线与山势.html')
        for name in ('34段墙身逐列.csv','两闸七孔逐列.csv','墙线与水关校验.json','图录588山地核对.json','站位分组变化.csv','站位分组变化.json'):
            copy(body/name,checks/sub/name)
        assert [r[-1]for r in wallTest['lower']]==[3,5,7]and wallTest['minOverlap']>=3
        slab=get(body/'坡口与梁下校验.json')
        assert slab['zip']==decoded['zip']and slab['ramps']['sha']==sha(body/'坡口半阶.csv')
        assert slab['ramps']['blocks']==104 and slab['ramps']['spots']==40 and slab['ramps']['moves']==416
        assert slab['ru']['cols']==57 and len(slab['ru']['beams'])==5 and slab['ru']['head']==2
        assert slab['ride']['moves']==14930 and sum(slab['ride']['floor'].values())==3916
        assert slab['west']['water']==2495 and slab['bridge']['clear']==[2732,2741,2881,2887]
        assert slab['bridge']['sha']==sha(body/'环翠门东桥纵横.csv')
        for p in ['坡口与梁下校验.json','坡口半阶.csv','环翠门东桥纵横.csv']:copy(body/p,checks/sub/p)
        dpm=get(body/'故宫对读索引.json')
        assert dpm['catalog']==sha(body/'故宫图档清册.json')and dpm['html']==sha(body/'故宫图档对读.html')
        assert len(dpm['plates'])>=12 and len(get(body/'故宫图档清册.json')['record'])==104
        assert 'PASS DPM 104 205 203' in log('dpmFolio')
        for p in ['故宫对读索引.json','故宫图档清册.json']:copy(body/p,checks/sub/p)
        copy(body/'故宫图档对读.html',checks/'故宫图档对读.html')
        print('PASS riverfolio',tally['field']['wetL']['total'],tally['columns'],len(lens['lenses']),wallTest['points'],hills['soils'])

    if int(n)==75:
        from release65_check import check65
        check65(folder,checks,audit,registry,routes,decoded,full,run,summaryRoad,routePack)
    if int(n)==74:
        from release64_check import check64
        check64(folder,checks,audit,registry,routes,decoded,full,run,summaryRoad,routePack)
    if int(n)==73:
        from release63_check import check63
        check63(folder,checks,audit,registry,routes,decoded,full,run,summaryRoad,routePack)
    if int(n)==72:
        from release62_check import check62
        check62(folder,checks,audit,registry,routes,decoded,full,run,summaryRoad,routePack)
    if int(n)==71:
        assert (len(routes),len(registry),routePack['steps'],routePack['sites'])==(1453,1874,762354,1818)
        assert (summaryRoad['nodes'],summaryRoad['edges'],summaryRoad['crossings'],summaryRoad['strips'],summaryRoad['stripSteps'])==(249283,458735,30,132,11476)
        assert run['tests']==798 and run['steps']==739508 and run['downloads'][0]['returnSteps']==147 and run['downloads'][0]['guide']==1
        assert run['downloads'][0]['sha256']==sha(tmp/'field71/check1.csv')
        assert len(get(audit/'stone-slots.json')['rows'])==7
        assert 'PASS water 2205 303 38' in log('gameRivers')
        assert 'PASS double view 388 327 200' in log('folio')
        sub='西洋楼夹道与园外水陆'
        body=audit/sub
        tally=get(body/'两版水位校验.json')
        assert (tally['columns'],tally['patches'],tally['thin'],tally['clearanceCount'],tally['changedPatches'])==(2205,303,[1054,0],38,2)
        assert sum(tally['bed'].values())==2205 and sha(body/'水下逐列.csv')==tally['csvSHA']
        assert sha(body/'临水平台八格旧砖与河床.csv')==tally['repairedSHA'] and len(tally['spans'])==81 and len(tally['historicRepairs'])==8 and not tally['bedRepairs']
        assert tally['field']['wetL']['total']==1628 and tally['field']['ways']['tiles']==1677
        assert tally['boat']['start']==[2329,66,788] and tally['boat']['end']==[2329,66,766]
        lens=get(body/'图证位置.json')
        assert tally['archives']==lens['source'] and tally['archives'][1]==decoded['zip']
        assert len(lens['lenses'])==388 and len(lens['proofs'])==327 and lens['images']==776
        for x in lens['lenses']:
            assert routes[x['line']-1]['name']==x['route'] and x['name']==registry[x['near']-1]['name']
            assert x['steps']==routes[x['line']-1]['steps'] and x['delta']>=0
        assert sum(x['delta']>5000 for x in lens['lenses'])==190
        assert len({x['line'] for x in lens['lenses']})==200
        copy(base/'notes/relief71.md',checks/(sub+'.md'))
        copy(base/'notes/streams71.md',checks/sub/'水关与园垣回查.md')
        copy(body/(sub+'.html'),checks/(sub+'.html'))
        copy(body/'夹道与闸桥速览.html',checks/'夹道与闸桥速览.html')
        copy(base/'notes/western61.md',checks/sub/'西闸夹道考订.md')
        for p in [body/'图证位置.json',body/'两版水位校验.json',body/'机位60.json',body/'机位61.json',body/'水下逐列.csv',
                  body/'临水平台八格旧砖与河床.csv',audit/'stone-slots.json',base/'data/relief60/fieldways.json',base/'data/relief60/bridge-decks64.json',
                  base/'data/relief60/river-cameras61.json',base/'data/relief60/river-notes61.json']:
            copy(p,checks/sub/p.name)
        for d in run['downloads']:
            i=d['guide']
            assert sha(tmp/f'field71/check{i}.csv')==d['sha256']
            copy(tmp/f'field71/check{i}.csv',checks/f'步行网络/第{i}线回程.csv')
        assert [r['guide'] for r in run['downloads']]==list(range(1,1454))
        assert sum(r['returnSteps'] for r in run['downloads'])==381177
        assert {k['near']for k in lens['lenses']}=={v[-1] for v in get(base/'data/relief60/river-notes61.json')['cards']}
        assert len({k['near']for k in lens['lenses']})==244 and {1874,1872,1865,1862,1863,1770,1769,1771,1828,1829,1831,771}<=set(k['near']for k in lens['lenses'])
        wallTest=get(body/'墙线与水关校验.json')
        hills=get(body/'图录588山地核对.json')
        stations=get(body/'站位分组变化.json')
        for k in ['wallPhase','wallSigned','gameWall']:assert wallTest['hash']in log(k)
        assert wallTest['zip']==decoded['zip'] and wallTest['points']==18847 and wallTest['unique']==18827
        assert len(wallTest['lines'])==46 and all(not d['breaks'] and not d['void'] and not d['restarts']for d in wallTest['lines'])
        assert wallTest['samples']==441 and sum(wallTest['bed'].values())==441 and wallTest['sameGroup']
        assert sha(body/'46段墙身逐列.csv')==wallTest['wallCSV']and sha(body/'两闸七孔逐列.csv')==wallTest['waterCSV']
        assert hills['sources']==tally['archives'] and hills['raised']==1428583 and hills['soils']==1425837
        assert stations['main']==[1733,1786]and stations['separate']==[32,32]and stations['csv']==sha(body/'站位分组变化.csv')
        assert 'PASS wallsections 46 244 18847'in log('wallsWeb') and sha(body/'墙线与山势.html')in log('wallsWeb')
        copy(body/'墙线与山势.html',checks/'墙线与山势.html')
        for name in ('46段墙身逐列.csv','两闸七孔逐列.csv','墙线与水关校验.json','图录588山地核对.json','站位分组变化.csv','站位分组变化.json'):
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
        assert len(dpm['plates'])==174 and len(get(body/'故宫图档清册.json')['record'])==104
        assert 'PASS DPM 104 205 203 174' in log('dpmWeb')
        for p in ['故宫对读索引.json','故宫图档清册.json']:copy(body/p,checks/sub/p)
        copy(body/'故宫图档对读.html',checks/'故宫图档对读.html')
        assert (dpm['links'],dpm['register'])==(1009,78)
        assert {c['line'] for c in lens['lenses'] if c['near']==1771}=={1254,1290,1379}
        assert sum(1 for f in run['downloads']if f['guide']>=1291)==163
        assert sum(f['returnSteps']for f in run['downloads']if f['guide']>=1291)==sum(t['steps'] for t in routes[1290:])
        sd=tally['sudi']
        assert (sd['columns'],sd['newWater'],sd['water'],sd['knees'])==(1989,0,1953,20)
        assert sd['sha']==sha(body/'苏堤桥廊水底与承木.csv')
        assert tally['underground'][0]['soil']==0 and tally['underground'][0]['water']==5449545
        assert tally['underground'][1] in log('gameWet')
        t=tally['inlet']
        assert t==get(tmp/'trial71/check/bridge71-game.json')
        assert len(t['boats'])==4 and all(x[-1]==3 for x in t['boats']) and len(t['feet'])==6
        assert len(t['reinstated'])==35 and t['pond']==161
        st=slab['stairs']
        assert (st['blocks'],st['spots'],st['moves'],len(st['courses']))==(32,6,94,14)
        assert st['sha']==sha(body/'成组石阶.csv')
        assert len(hills['untopped'])==561 and hills['fromOpen']==394
        assert len((audit/'方块实体换格.csv').read_text('utf-8-sig').strip().splitlines())==31
        for p in [body/'成组石阶.csv',body/'苏堤桥廊水底与承木.csv',audit/'方块实体换格.csv',audit/'方块实体两版定位.csv',body/'夹道与水口降坡.csv']:
            copy(p,checks/sub/p.name)
        print('PASS riverfolio',tally['field']['wetL']['total'],tally['columns'],len(lens['lenses']),wallTest['points'],hills['soils'])
        stage_web=tmp/'field71'
        def webresult(k):
            s=(stage_web/(k+'.log')).read_text('utf-8-sig')
            assert '### Result' in s and '### Error' not in s
            return json.loads(s.split('### Result')[1].strip().splitlines()[0])
        browse=webresult('blobMore')
        assert not browse['faults'] and len(browse['blobs'])==26
        for code,file,size,h,download in browse['blobs']:
            src=tmp/f'field71/check{code}.csv'
            assert size==src.stat().st_size and h==sha(src)==run['downloads'][code-1]['sha256']
            if not download:assert sha(tmp/f'field71/browser{code}.csv')==h
        for k in ['bedTest','walltest','dpmtest','folio2','linktestB','portals','finalLine','easttest']:
            v0=webresult(k)
            assert all(not v0.get(h,[]) for h in ('F','errors','bad','err','errs','ov'))
        assert webresult('bedTest')['summary']==[5195,12,10]
        assert webresult('folio2')['nc']==388 and webresult('folio2')['nr']==327
        assert webresult('walltest')['segments']==46 and webresult('dpmtest')['keys']==174
        assert (hills['regraded']['blocks'],hills['regraded']['loweredDry'])==(562,510)
        assert hills['regraded']['sha']==sha(body/'夹道与水口降坡.csv')
        assert routePack['groups']==8 and full['mainPoints']==1786
        assert registry[855]['status']=='概括' and registry[855]['place']
        waterline=tally['walkWater']
        assert (waterline['moves'],waterline['count'])==(3339,3345)
        for phase in ['game','stage','signed']:
            lockfile=tmp/f'trial71/check/{phase}-locks71.json'
            assert waterline['lengths']==get(lockfile)
        assert waterline['sha']==sha(body/'六段过墙水路.csv')
        pieces=list(waterline['lengths'].values())
        assert [e['length']for e in pieces]==[2699,262,28,270,45,35]
        assert [[t['width'] for t in e['sections']] for e in pieces][1:]==[[11,11],[1],[5,5],[3],[3]]
        assert [a[1] for a in pieces[2]['steps']]==[68,68,67,67,66,66,65,65]
        assert sha(body/(sub+'.html'))in log('fast') and sha(body/'夹道与闸桥速览.html')in log('fast')
        assert webresult('quickTest')[0][:3]==[64,22,[]]and webresult('quickTest')[1][1]=='/function ywalk:go/2729'
        assert webresult('portals')['result'][0][1]=='/function ywalk:go/2534'
        landsteps=get(body/'夹道路面复读.json')
        wetsteps=get(body/'水线复读.json')
        assert [r['n'] for r in landsteps['lines']]==[1931,2457,1473,2237,1851,164,699,1180,253,182,499,1043,930,273,93,99,389,1168,608,493,36,165,357,122,62,115,245,59,352]
        assert landsteps['steps']==19535 and wetsteps['steps']==3339
        assert landsteps['source']==wetsteps['source']==lens['source']
        assert landsteps['csv']==sha(body/'二十九段园路旧位与净高.csv') and wetsteps['csv']==waterline['sha']
        assert landsteps['sha']==sha(audit/'linepack-land.json') and wetsteps['sha']==sha(audit/'linepack-water.json')
        assert all(r['maxRise']<=.5 and (r['cap']is None or r['cap']>=2) for r in landsteps['lines'])
        assert all(routes[n-1]['paths'][0][-1]==routes[n]['paths'][0][0]for n in range(1257,1262))
        assert routes[1262]['paths'][0][-1]==routes[1259]['paths'][0][0]
        tracing=get(body/'岸线图层.json')
        assert tracing['stamp']==decoded['zip'] and tracing['flat']==2491 and tracing['size']==[5632,4096]
        for photo in tracing['maps']:
            assert sha(body/photo['file'])==photo['sha']
            copy(body/photo['file'],checks/sub/photo['file'])
        for name in ['六段过墙水路','三园水陆通行图']:
            p=body/(name+'.html')
            assert sha(p) in log('lineDeck')
            copy(p,checks/p.name)
        for file in ['六段过墙水路.csv','二十九段园路旧位与净高.csv','夹道路面复读.json','岸线图层.json','水线复读.json']:
            copy(body/file,checks/sub/file)
        for file in ['lanes69.json','shoulders70.json','dpm-more61.json','paving61.json','slope61.json','paving60.json','shore60.json']:
            copy(base/'data/relief60'/file,checks/sub/file)
        branch=get(body/'含晖园内外水格.json')
        assert branch['archives'][:2]==get(tmp/'audit70/园外石路与临水码头/含晖园内外水格.json')['archives'][:2] and branch['archives'][-1]==decoded['zip'] and branch['area']==183339
        ed=get(audit/'east-delta61.json')
        assert ed['sha']==lens['source'] and ed['area']==[183397,183339] and len(ed['points'])==122
        assert sum(w[2]=='water' for w in ed['points'])==90 and sum(w[3]=='water' for w in ed['points'])==32
        copy(audit/'east-delta61.json',checks/sub/'含晖与东溪两版增减.json')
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
        assert oldbed['columns']==5437422 and newbed['columns']==5449545
        assert newbed['unnatural']==5185 and newbed['open']==4947 and newbed['changes']=={'dark_oak_slab':10,'spruce_slab':2,'stone_bricks':1} and len(newbed['diff'])==13
        assert [v for v in newbed['diff'] if not v[-1].endswith('_slab')]==[[1484,2540,64,'stone_bricks']]
        assert (newbed['added'],newbed['retired'])==(14383,2260)
        assert sum(newbed['newBed'].values())==14383 and len(northbed['removed'])==0
        bedpage=get(body/'水下构件查验.json')
        assert bedpage['source']==tally['archives'] and len(bedpage['cases'])==14
        assert (bedpage['artificial'],bedpage['bed'],bedpage['wood'],bedpage['removed'],bedpage['steps'])==(5185,5173,12,0,2)
        for name,h in bedpage['files'].items():
            assert Path(name).name==name and sha(body/name)==h
            copy(body/name,checks/sub/name)
        assert sha(body/'河床与水下构件.html')in log('wetIndex')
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
        ct=tmp/'trial71/check'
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
        chart=get(body/'弓河与东湾.json')
        assert chart['archive']==tally['archives']and chart['steps']==39 and len(chart['sha'])==4
        for name,h in chart['sha'].items():
            assert Path(name).name==name and sha(body/name)==h
            copy(body/name,checks/name)
        copy(body/'弓河与东湾.json',checks/sub/'弓河与东湾.json')
        print('PASS WEST',joint['sha256'],len(m))
    if int(n)==70:
        assert (len(routes),len(registry),routePack['steps'],routePack['sites'])==(1364,1821,710814,1765)
        assert (summaryRoad['nodes'],summaryRoad['edges'],summaryRoad['crossings'],summaryRoad['strips'],summaryRoad['stripSteps'])==(249630,459374,30,132,11476)
        assert run['tests']==746 and run['steps']==579186 and run['downloads'][0]['returnSteps']==147 and run['downloads'][0]['guide']==1
        assert run['downloads'][0]['sha256']==sha(tmp/'field70/check1.csv')
        assert len(get(audit/'stone-slots.json')['rows'])==7
        assert 'PASS water 2166 299 0' in log('gameRivers')
        assert 'PASS double view 208 206 107' in log('folioComplete')
        sub='园外石路与临水码头'
        body=audit/sub
        tally=get(body/'两版水位校验.json')
        assert tally['columns']==2166 and tally['patches']==299 and tally['thin']==[1050,0] and tally['clearanceCount']==tally['changedPatches']==0
        assert sum(tally['bed'].values())==2166 and sha(body/'水下逐列.csv')==tally['csvSHA']
        assert sha(body/'临水平台八格旧砖与河床.csv')==tally['repairedSHA'] and len(tally['spans'])==75 and len(tally['bedRepairs'])==8
        assert tally['field']['wetL']['total']==1628 and tally['field']['ways']['tiles']==1677
        assert tally['boat']['start']==[2329,66,788] and tally['boat']['end']==[2329,66,766]
        lens=get(body/'图证位置.json')
        assert tally['archives']==lens['source'] and tally['archives'][1]==decoded['zip']
        assert len(lens['lenses'])==208 and len(lens['proofs'])==206 and lens['images']==416
        for x in lens['lenses']:
            assert routes[x['line']-1]['name']==x['route'] and x['name']==registry[x['near']-1]['name']
            assert x['steps']==routes[x['line']-1]['steps'] and x['delta']>=0
        assert sum(x['delta']>5000 for x in lens['lenses'])==173
        assert len({x['line'] for x in lens['lenses']})==107
        copy(base/'notes/relief70.md',checks/(sub+'.md'))
        copy(base/'notes/streams70.md',checks/sub/'水关与园垣回查.md')
        copy(body/(sub+'.html'),checks/(sub+'.html'))
        for p in [body/'图证位置.json',body/'两版水位校验.json',body/'机位59.json',body/'机位60.json',body/'水下逐列.csv',
                  body/'临水平台八格旧砖与河床.csv',audit/'stone-slots.json',base/'data/relief60/fieldways.json',base/'data/relief60/bridge-decks64.json',
                  base/'data/relief60/river-cameras60.json',base/'data/relief60/river-notes60.json']:
            copy(p,checks/sub/p.name)
        for d in run['downloads']:
            i=d['guide']
            assert sha(tmp/f'field70/check{i}.csv')==d['sha256']
            copy(tmp/f'field70/check{i}.csv',checks/f'步行网络/第{i}线回程.csv')
        assert [r['guide'] for r in run['downloads']]==list(range(1,1365))
        assert sum(r['returnSteps'] for r in run['downloads'])==355407
        assert {k['near']for k in lens['lenses']}==set([6,31,36,37,58,67,69,110,131,141,190,209,229,265,289,291,357,360,382,430,466,516,528,529,554,557,567,574,644,649,714,768,771,791,841,856,960,961,962,966,970,989,1004,1015,1016,1041,1066,1070,1071,1105,1122,1123,1126,1151,1153,1156,1163,1165,1169,1171,1173,1191,1260,1303,1309,1310,1320,1351,1365,1377,1396,1405,1406,1416,1474,1530,1570,1575,1577,1597,1617,1620,1656,1666,1700,1752,1753,1767,1769,1770,1771,1772,1773,1774,1775,1777,1778,1779,1780,1781,1782,1783,1784,1785,1786,1787,1788,1789,1790,1791,1792,1793,1794,1795,1796,1797,1798,1799,1800,1801,1802,1803,1804,1805,1806,1807,1808,1809,1810,1811,1812,1813,1814,1815,1816,1817,1818,1819,1820,1821])
        wallTest=get(body/'墙线与水关校验.json')
        hills=get(body/'图录588山地核对.json')
        stations=get(body/'站位分组变化.json')
        for k in ['wallPhase','wallSigned','gameWall']:assert wallTest['hash']in log(k)
        assert wallTest['zip']==decoded['zip'] and wallTest['points']==18624 and wallTest['unique']==18604
        assert len(wallTest['lines'])==44 and all(not d['breaks'] and not d['void'] and not d['restarts']for d in wallTest['lines'])
        assert wallTest['samples']==441 and sum(wallTest['bed'].values())==441 and wallTest['sameGroup']
        assert sha(body/'44段墙身逐列.csv')==wallTest['wallCSV']and sha(body/'两闸七孔逐列.csv')==wallTest['waterCSV']
        assert hills['sources']==tally['archives'] and hills['raised']==1430741 and hills['soils']==1428197
        assert stations['main']==[1698,1733]and stations['separate']==[32,32]and stations['csv']==sha(body/'站位分组变化.csv')
        assert 'PASS wallsections 44 140 18624'in log('wallsWeb') and sha(body/'墙线与山势.html')in log('wallsWeb')
        copy(body/'墙线与山势.html',checks/'墙线与山势.html')
        for name in ('44段墙身逐列.csv','两闸七孔逐列.csv','墙线与水关校验.json','图录588山地核对.json','站位分组变化.csv','站位分组变化.json'):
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
        assert len(dpm['plates'])==122 and len(get(body/'故宫图档清册.json')['record'])==104
        assert 'PASS DPM 104 205 203 122' in log('dpmWeb')
        for p in ['故宫对读索引.json','故宫图档清册.json']:copy(body/p,checks/sub/p)
        copy(body/'故宫图档对读.html',checks/'故宫图档对读.html')
        assert (dpm['links'],dpm['register'])==(728,68)
        assert {c['line'] for c in lens['lenses'] if c['near']==1771}=={1254,1290}
        assert sum(1 for f in run['downloads']if f['guide']>=1291)==74
        assert sum(f['returnSteps']for f in run['downloads']if f['guide']>=1291)==sum(t['steps'] for t in routes[1290:])
        sd=tally['sudi']
        assert (sd['columns'],sd['newWater'],sd['water'],sd['knees'])==(1989,0,1953,20)
        assert sd['sha']==sha(body/'苏堤桥廊水底与承木.csv')
        assert tally['underground'][0]['soil']==0 and tally['underground'][0]['water']==5437422
        assert tally['underground'][1] in log('gameWet')
        t=tally['inlet']
        assert t==get(tmp/'trial70/check/bridge70-game.json')
        assert len(t['boats'])==4 and all(x[-1]==3 for x in t['boats']) and len(t['feet'])==6
        assert len(t['reinstated'])==35 and t['pond']==161
        st=slab['stairs']
        assert (st['blocks'],st['spots'],st['moves'],len(st['courses']))==(32,6,92,14)
        assert st['sha']==sha(body/'成组石阶.csv')
        assert len(hills['untopped'])==487 and hills['fromOpen']==13
        assert len((audit/'方块实体换格.csv').read_text('utf-8-sig').strip().splitlines())==9
        for p in [body/'成组石阶.csv',body/'苏堤桥廊水底与承木.csv',audit/'方块实体换格.csv',audit/'方块实体两版定位.csv',body/'夹道与水口降坡.csv']:
            copy(p,checks/sub/p.name)
        print('PASS riverfolio',tally['field']['wetL']['total'],tally['columns'],len(lens['lenses']),wallTest['points'],hills['soils'])
        stage_web=tmp/'field70'
        def webresult(k):
            s=(stage_web/(k+'.log')).read_text('utf-8-sig')
            assert '### Result' in s and '### Error' not in s
            return json.loads(s.split('### Result')[1].strip().splitlines()[0])
        browse=webresult('blobMore')
        assert not browse['faults'] and len(browse['blobs'])==15
        for code,file,size,h,download in browse['blobs']:
            src=tmp/f'field70/check{code}.csv'
            assert size==src.stat().st_size and h==sha(src)==run['downloads'][code-1]['sha256']
            if not download:assert sha(tmp/f'field70/browser{code}.csv')==h
        for k in ['bedTest','walltest','dpmtest','folio2','linktestB','portals','finalLine','easttest']:
            v0=webresult(k)
            assert all(not v0.get(h,[]) for h in ('F','errors','bad','err','errs','ov'))
        assert webresult('bedTest')['summary']==[5194,12,10]
        assert webresult('folio2')['nc']==208 and webresult('folio2')['nr']==206
        assert webresult('walltest')['segments']==44 and webresult('dpmtest')['keys']==122
        assert (hills['regraded']['blocks'],hills['regraded']['loweredDry'])==(488,436)
        assert hills['regraded']['sha']==sha(body/'夹道与水口降坡.csv')
        assert routePack['groups']==8 and full['mainPoints']==1733
        assert registry[855]['status']=='概括' and registry[855]['place']
        waterline=tally['walkWater']
        assert (waterline['moves'],waterline['count'])==(3131,3137)
        for phase in ['game','stage','signed']:
            lockfile=tmp/f'trial70/check/{phase}-locks70.json'
            assert waterline['lengths']==get(lockfile)
        assert waterline['sha']==sha(body/'六段过墙水路.csv')
        pieces=list(waterline['lengths'].values())
        assert [e['length']for e in pieces]==[2491,262,28,270,45,35]
        assert [[t['width'] for t in e['sections']] for e in pieces][1:]==[[11,11],[1],[5,5],[3],[3]]
        assert [a[1] for a in pieces[2]['steps']]==[68,68,67,67,66,66,65,65]
        assert sha(body/(sub+'.html'))in log('folioComplete')
        landsteps=get(body/'夹道路面复读.json')
        wetsteps=get(body/'水线复读.json')
        assert [r['n'] for r in landsteps['lines']]==[1931,2457,1473,2237,1851,164,699,1180,253,182,499,1043,930,273,93,99,389]
        assert landsteps['steps']==15753 and wetsteps['steps']==3131
        assert landsteps['source']==wetsteps['source']==lens['source']
        assert landsteps['csv']==sha(body/'十七段园路旧位与净高.csv') and wetsteps['csv']==waterline['sha']
        assert landsteps['sha']==sha(audit/'linepack-land.json') and wetsteps['sha']==sha(audit/'linepack-water.json')
        assert all(r['maxRise']<=.5 and r['cap']>=2 for r in landsteps['lines'])
        assert all(routes[n-1]['paths'][0][-1]==routes[n]['paths'][0][0]for n in range(1257,1262))
        assert routes[1262]['paths'][0][-1]==routes[1259]['paths'][0][0]
        tracing=get(body/'岸线图层.json')
        assert tracing['stamp']==decoded['zip'] and tracing['flat']==2524 and tracing['size']==[5632,4096]
        for photo in tracing['maps']:
            assert sha(body/photo['file'])==photo['sha']
            copy(body/photo['file'],checks/sub/photo['file'])
        for name in ['六段过墙水路','三园水陆通行图']:
            p=body/(name+'.html')
            assert sha(p) in log('lineDeck')
            copy(p,checks/p.name)
        for file in ['六段过墙水路.csv','十七段园路旧位与净高.csv','夹道路面复读.json','岸线图层.json','水线复读.json']:
            copy(body/file,checks/sub/file)
        for file in ['lanes69.json','shoulders70.json','dpm-more60.json','paving60.json','shore60.json']:
            copy(base/'data/relief60'/file,checks/sub/file)
        branch=get(body/'含晖园内外水格.json')
        assert branch['archives'][1:]==lens['source'] and branch['area']==183397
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
        assert oldbed['columns']==5374280 and newbed['columns']==5437422
        assert newbed['unnatural']==5184 and not newbed['changes'] and not newbed['diff']
        assert (newbed['added'],newbed['retired'])==(66848,3706)
        assert sum(newbed['newBed'].values())==66848 and len(northbed['removed'])==8
        bedpage=get(body/'水下构件查验.json')
        assert bedpage['source']==tally['archives'] and len(bedpage['cases'])==13
        assert (bedpage['artificial'],bedpage['bed'],bedpage['wood'],bedpage['removed'],bedpage['steps'])==(5184,5172,12,8,2)
        for name,h in bedpage['files'].items():
            assert Path(name).name==name and sha(body/name)==h
            copy(body/name,checks/sub/name)
        assert sha(body/'河床与水下构件.html')in log('wetIndex')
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

    if int(n)==69:
        assert (len(routes),len(registry),routePack['steps'],routePack['sites'])==(1290,1787,670462,1730)
        assert (summaryRoad['nodes'],summaryRoad['edges'],summaryRoad['crossings'],summaryRoad['strips'],summaryRoad['stripSteps'])==(249805,459681,30,132,11476)
        assert run['tests']==554 and run['steps']==467706 and run['downloads'][0]['returnSteps']==1912 and run['downloads'][0]['guide']==1001
        assert run['downloads'][0]['sha256']==sha(tmp/'field69/check1001.csv')
        assert len(get(audit/'stone-slots.json')['rows'])==7
        assert 'PASS water 2163 296 1' in log('gameRivers')
        assert 'PASS double view 132 203 85' in log('folio')
        sub='三园夹道与方外观水口'
        body=audit/sub
        tally=get(body/'两版水位校验.json')
        assert tally['columns']==2163 and tally['patches']==296 and tally['thin']==[1047,0] and tally['clearanceCount']==1
        assert sum(tally['bed'].values())==2163 and sha(body/'水下逐列.csv')==tally['csvSHA']
        assert sha(body/'夹道墙口补水一格.csv')==tally['repairedSHA'] and len(tally['spans'])==61
        assert tally['field']['wetL']['total']==1628 and tally['field']['ways']['tiles']==1677
        assert tally['boat']['start']==[2329,66,788] and tally['boat']['end']==[2329,66,766]
        lens=get(body/'图证位置.json')
        assert tally['archives']==lens['source'] and tally['archives'][1]==decoded['zip']
        assert len(lens['lenses'])==132 and len(lens['proofs'])==203 and lens['images']==264
        for x in lens['lenses']:
            assert routes[x['line']-1]['name']==x['route'] and x['name']==registry[x['near']-1]['name']
            assert x['steps']==routes[x['line']-1]['steps'] and x['delta']>5000
        copy(base/'notes/relief69.md',checks/(sub+'.md'))
        copy(base/'notes/streams69.md',checks/sub/'水关与园垣回查.md')
        copy(body/(sub+'.html'),checks/(sub+'.html'))
        for p in [body/'图证位置.json',body/'两版水位校验.json',body/'机位59.json',body/'机位58.json',body/'水下逐列.csv',
                  body/'夹道墙口补水一格.csv',audit/'stone-slots.json',base/'data/relief60/fieldways.json',base/'data/relief60/bridge-decks64.json',
                  base/'data/relief60/river-cameras59.json',base/'data/relief60/river-notes59.json']:
            copy(p,checks/sub/p.name)
        for d in run['downloads']:
            i=d['guide']
            assert sha(tmp/f'field69/check{i}.csv')==d['sha256']
            copy(tmp/f'field69/check{i}.csv',checks/f'步行网络/第{i}线回程.csv')
        assert [r['guide'] for r in run['downloads']]==[1001,1043,1053,1054,1059,1104,1107,1114,1116,1117,1121,*range(1124,1291)]
        assert sha(tmp/'field69/browser1043.csv')==run['downloads'][1]['sha256']
        assert {k['near']for k in lens['lenses']}==(set(range(1676,1788))|{1577,1418,1474,1575,111,1351,5,6,1455,457,334,491,935,1555})
        wallTest=get(body/'墙线与水关校验.json')
        hills=get(body/'图录588山地核对.json')
        stations=get(body/'站位分组变化.json')
        for k in ['wallPhase','wallSigned','gameWall']:assert wallTest['hash']in log(k)
        assert wallTest['zip']==decoded['zip'] and wallTest['points']==18624 and wallTest['unique']==18604
        assert len(wallTest['lines'])==44 and all(not d['breaks'] and not d['void'] and not d['restarts']for d in wallTest['lines'])
        assert wallTest['samples']==441 and sum(wallTest['bed'].values())==441 and wallTest['sameGroup']
        assert sha(body/'44段墙身逐列.csv')==wallTest['wallCSV']and sha(body/'两闸七孔逐列.csv')==wallTest['waterCSV']
        assert hills['sources']==tally['archives'] and hills['raised']==1431528 and hills['soils']==1428984
        assert stations['main']==[1575,1698]and stations['separate']==[42,32]and stations['csv']==sha(body/'站位分组变化.csv')
        assert 'PASS wallsections 44 126 18624'in log('wallbook') and sha(body/'墙线与山势.html')in log('wallbook')
        copy(body/'墙线与山势.html',checks/'墙线与山势.html')
        for name in ('44段墙身逐列.csv','两闸七孔逐列.csv','墙线与水关校验.json','图录588山地核对.json','站位分组变化.csv','站位分组变化.json'):
            copy(body/name,checks/sub/name)
        assert [r[-1]for r in wallTest['lower']]==[3,3,7,5,3,29]and wallTest['minOverlap']>=3
        slab=get(body/'坡口与梁下校验.json')
        assert slab['zip']==decoded['zip']and slab['ramps']['sha']==sha(body/'坡口半阶.csv')
        assert slab['ramps']['blocks']==40 and slab['ramps']['spots']==17 and slab['ramps']['moves']==160
        assert slab['ru']['cols']==57 and len(slab['ru']['beams'])==5 and slab['ru']['head']==2
        assert slab['ride']['moves']==14930 and sum(slab['ride']['floor'].values())==3916
        assert slab['west']['water']==2667 and slab['bridge']['clear']==[2732,2741,2881,2887]
        assert slab['bridge']['sha']==sha(body/'环翠门东桥纵横.csv')
        for p in ['坡口与梁下校验.json','坡口半阶.csv','环翠门东桥纵横.csv']:copy(body/p,checks/sub/p)
        dpm=get(body/'故宫对读索引.json')
        assert dpm['catalog']==sha(body/'故宫图档清册.json')and dpm['html']==sha(body/'故宫图档对读.html')
        assert len(dpm['plates'])==91 and len(get(body/'故宫图档清册.json')['record'])==104
        assert 'PASS DPM 104 205 203 91' in log('dpm')
        for p in ['故宫对读索引.json','故宫图档清册.json']:copy(body/p,checks/sub/p)
        copy(body/'故宫图档对读.html',checks/'故宫图档对读.html')
        assert (dpm['links'],dpm['register'])==(409,57)
        assert {c['line'] for c in lens['lenses'] if c['near']==1771}=={1254,1290}
        assert sum(1 for f in run['downloads']if f['guide']>=1194)==97
        assert sum(f['returnSteps']for f in run['downloads']if f['guide']>=1194)==37624
        sd=tally['sudi']
        assert (sd['columns'],sd['newWater'],sd['water'],sd['knees'])==(1989,0,1953,20)
        assert sd['sha']==sha(body/'苏堤桥廊水底与承木.csv')
        assert tally['underground'][0]['soil']==0 and tally['underground'][0]['water']==5374280
        assert tally['underground'][1] in log('gameWet')
        t=tally['inlet']
        assert t==get(tmp/'trial69/check/bridge69-game.json')
        assert len(t['boats'])==4 and all(x[-1]==3 for x in t['boats']) and len(t['feet'])==6
        assert len(t['reinstated'])==35 and t['pond']==161
        st=slab['stairs']
        assert (st['blocks'],st['spots'],st['moves'],len(st['courses']))==(32,6,92,14)
        assert st['sha']==sha(body/'成组石阶.csv')
        assert len(hills['untopped'])==487 and hills['fromOpen']==2138
        assert len((audit/'方块实体换格.csv').read_text('utf-8-sig').strip().splitlines())==38
        for p in [body/'成组石阶.csv',body/'苏堤桥廊水底与承木.csv',audit/'方块实体换格.csv',audit/'方块实体两版定位.csv',body/'夹道与水口降坡.csv']:
            copy(p,checks/sub/p.name)
        print('PASS riverfolio',tally['field']['wetL']['total'],tally['columns'],len(lens['lenses']),wallTest['points'],hills['soils'])
        assert sum(f['returnSteps'] for f in run['downloads'])==60538
        for code in [1043,1259,1263,1267,1270,1290]:
            assert sha(tmp/f'field69/browser{code}.csv')==sha(tmp/f'field69/check{code}.csv')
        assert (hills['regraded']['blocks'],hills['regraded']['loweredDry'])==(488,436)
        assert hills['regraded']['sha']==sha(body/'夹道与水口降坡.csv')
        assert routePack['groups']==9 and full['mainPoints']==1698
        assert registry[456]['status']=='概括' and registry[456]['place']
        waterline=tally['walkWater']
        assert (waterline['moves'],waterline['count'])==(3131,3137)
        for phase in ['game','stage','signed']:
            lockfile=tmp/f'trial69/check/{phase}-locks69.json'
            assert waterline['lengths']==get(lockfile)
        assert waterline['sha']==sha(body/'六段过墙水路.csv')
        pieces=list(waterline['lengths'].values())
        assert [e['length']for e in pieces]==[2491,262,28,270,45,35]
        assert [[t['width'] for t in e['sections']] for e in pieces][1:]==[[11,11],[1],[5,5],[3],[3]]
        assert [a[1] for a in pieces[2]['steps']]==[68,68,67,67,66,66,65,65]
        assert sha(body/(sub+'.html'))in log('folio')
        landsteps=get(body/'夹道路面复读.json')
        wetsteps=get(body/'水线复读.json')
        assert [r['n'] for r in landsteps['lines']]==[1931,2457,1473,2237,1851,164,699]
        assert landsteps['steps']==10812 and wetsteps['steps']==3131
        assert landsteps['source']==wetsteps['source']==lens['source']
        assert landsteps['csv']==sha(body/'七段夹道旧位与净高.csv') and wetsteps['csv']==waterline['sha']
        assert landsteps['sha']==sha(audit/'linepack-land.json') and wetsteps['sha']==sha(audit/'linepack-water.json')
        assert all(r['maxRise']<=.5 and r['cap']>=2 for r in landsteps['lines'])
        assert all(routes[n-1]['paths'][0][-1]==routes[n]['paths'][0][0]for n in range(1257,1262))
        assert routes[1262]['paths'][0][-1]==routes[1259]['paths'][0][0]
        tracing=get(body/'岸线图层.json')
        assert tracing['stamp']==decoded['zip'] and tracing['flat']==2705 and tracing['size']==[5632,4096]
        for photo in tracing['maps']:
            assert sha(body/photo['file'])==photo['sha']
            copy(body/photo['file'],checks/sub/photo['file'])
        for name in ['六段过墙水路','三园夹道通行图']:
            p=body/(name+'.html')
            assert sha(p) in log('lines')
            copy(p,checks/p.name)
        for file in ['六段过墙水路.csv','七段夹道旧位与净高.csv','夹道路面复读.json','岸线图层.json','水线复读.json']:
            copy(body/file,checks/sub/file)
        for file in ['lanes69.json','shoulders69.json','dpm-more59.json']:
            copy(base/'data/relief60'/file,checks/sub/file)
        branch=get(body/'含晖园内外水格.json')
        assert branch['archives']==lens['source'] and branch['area']==183397
        assert branch['separation']==[3,1,2,2] and branch['csv']==sha(body/'含晖园内外水格.csv')
        assert [s['n'] for s in branch['routes']]==[1240,42,48,24,24,270,1012]
        assert [s['old'] for s in branch['routes']]==[0,0,0,0,0,74,74]
        assert sha(body/'含晖园内外水路.html')in log('eastcmp') and sha(audit/'east-check.json')in log('eastcmp')
        assert len((body/'含晖园内外水格.csv').read_text("utf-8-sig").splitlines())==2668
        copy(body/'含晖园内外水路.html',checks/'含晖园内外水路.html')
        for item in ['含晖园内外水格.csv','含晖园内外水格.json']:copy(body/item,checks/sub/item)
        print('PASS lines & water',len(pieces),landsteps['steps'],wetsteps['steps'],tracing['flat'])
    if int(n)==68:
        assert (len(routes),len(registry),routePack['steps'],routePack['sites'])==(1193,1675,593792,1617)
        assert (summaryRoad['nodes'],summaryRoad['edges'],summaryRoad['crossings'],summaryRoad['strips'],summaryRoad['stripSteps'])==(252604,464135,30,132,11476)
        assert run['tests']==324 and run['steps']==293044 and run['downloads'][0]['returnSteps']==1912 and run['downloads'][0]['guide']==1001
        assert run['downloads'][0]['sha256']==sha(tmp/'field68/check1001.csv')
        assert len(get(audit/'stone-slots.json')['rows'])==7
        assert 'PASS water 2162 295 0' in log('gameRivers')
        assert 'PASS double view 96 116 61' in log('folio')
        sub='随墙角门与苏堤桥廊'
        body=audit/sub
        tally=get(body/'两版水位校验.json')
        assert tally['columns']==2162 and tally['patches']==295 and tally['thin']==[1046,0] and tally['clearanceCount']==0
        assert sum(tally['bed'].values())==2162 and sha(body/'水下逐列.csv')==tally['csvSHA']
        assert sha(body/'桥廊下恢复水面的十六格.csv')==tally['repairedSHA'] and len(tally['spans'])==39
        assert tally['field']['wetL']['total']==1628 and tally['field']['ways']['tiles']==1677
        assert tally['boat']['start']==[2329,66,788] and tally['boat']['end']==[2329,66,766]
        lens=get(body/'图证位置.json')
        assert tally['archives']==lens['source'] and tally['archives'][1]==decoded['zip']
        assert len(lens['lenses'])==96 and len(lens['proofs'])==116 and lens['images']==192
        for x in lens['lenses']:
            assert routes[x['line']-1]['name']==x['route'] and x['name']==registry[x['near']-1]['name']
            assert x['steps']==routes[x['line']-1]['steps'] and x['delta']>200
        copy(base/'notes/relief68.md',checks/(sub+'.md'))
        copy(base/'notes/sudi68.md',checks/sub/'桥廊与角门回查.md')
        copy(body/(sub+'.html'),checks/(sub+'.html'))
        for p in [body/'图证位置.json',body/'两版水位校验.json',body/'机位57.json',body/'机位58.json',body/'水下逐列.csv',
                  body/'桥廊下恢复水面的十六格.csv',audit/'stone-slots.json',base/'data/relief60/fieldways.json',base/'data/relief60/bridge-decks64.json',
                  base/'data/relief60/river-cameras58.json',base/'data/relief60/river-notes58.json']:
            copy(p,checks/sub/p.name)
        for d in run['downloads']:
            i=d['guide']
            assert sha(tmp/f'field68/check{i}.csv')==d['sha256']
            copy(tmp/f'field68/check{i}.csv',checks/f'步行网络/第{i}线回程.csv')
        assert [r['guide'] for r in run['downloads']]==[1001,1043,1053,1054,1059,1104,1107,1114,1116,1117,1121,*range(1124,1194)]
        assert sha(tmp/'field68/browser1043.csv')==run['downloads'][1]['sha256']
        assert {k['near']for k in lens['lenses']}==(set(range(1593,1676))|{965,1092,1502,1503,1504,1540})
        wallTest=get(body/'墙线与水关校验.json')
        hills=get(body/'图录588山地核对.json')
        stations=get(body/'站位分组变化.json')
        for k in ['wallPhase','wallSigned','gameWall']:assert wallTest['hash']in log(k)
        assert wallTest['zip']==decoded['zip'] and wallTest['points']==18444 and wallTest['unique']==18426
        assert len(wallTest['lines'])==42 and all(not d['breaks'] and not d['void'] and not d['restarts']for d in wallTest['lines'])
        assert wallTest['samples']==441 and sum(wallTest['bed'].values())==441 and wallTest['sameGroup']
        assert sha(body/'42段墙身逐列.csv')==wallTest['wallCSV']and sha(body/'两闸七孔逐列.csv')==wallTest['waterCSV']
        assert hills['sources']==tally['archives'] and hills['raised']==1453662 and hills['soils']==1452229
        assert stations['main']==[1503,1575]and stations['separate']==[30,42]and stations['csv']==sha(body/'站位分组变化.csv')
        assert 'PASS wallsections 42 89 18444'in log('wallbook') and sha(body/'墙线与山势.html')in log('wallbook')
        copy(body/'墙线与山势.html',checks/'墙线与山势.html')
        for name in ('42段墙身逐列.csv','两闸七孔逐列.csv','墙线与水关校验.json','图录588山地核对.json','站位分组变化.csv','站位分组变化.json'):
            copy(body/name,checks/sub/name)
        assert [r[-1]for r in wallTest['lower']]==[3,3,7,5,3]and wallTest['minOverlap']>=3
        slab=get(body/'坡口与梁下校验.json')
        assert slab['zip']==decoded['zip']and slab['ramps']['sha']==sha(body/'坡口半阶.csv')
        assert slab['ramps']['blocks']==59 and slab['ramps']['spots']==15 and slab['ramps']['moves']==236
        assert slab['ru']['cols']==57 and len(slab['ru']['beams'])==5 and slab['ru']['head']==2
        assert slab['ride']['moves']==14930 and sum(slab['ride']['floor'].values())==3916
        assert slab['west']['water']==2495 and slab['bridge']['clear']==[2732,2741,2881,2887]
        assert slab['bridge']['sha']==sha(body/'环翠门东桥纵横.csv')
        for p in ['坡口与梁下校验.json','坡口半阶.csv','环翠门东桥纵横.csv']:copy(body/p,checks/sub/p)
        dpm=get(body/'故宫对读索引.json')
        assert dpm['catalog']==sha(body/'故宫图档清册.json')and dpm['html']==sha(body/'故宫图档对读.html')
        assert len(dpm['plates'])==62 and len(get(body/'故宫图档清册.json')['record'])==104
        assert 'PASS DPM 104 205 203' in log('dpmbook')
        for p in ['故宫对读索引.json','故宫图档清册.json']:copy(body/p,checks/sub/p)
        copy(body/'故宫图档对读.html',checks/'故宫图档对读.html')
        assert (dpm['links'],dpm['register'])==(64,46)
        assert all(c['line']==1164 for c in lens['lenses'] if c['near'] in {1502,1503,1504})
        assert sum(1 for f in run['downloads']if f['guide']>=1124)==70
        assert sum(f['returnSteps']for f in run['downloads']if f['guide']>=1124)==17475
        sd=tally['sudi']
        assert (sd['columns'],sd['newWater'],sd['water'],sd['knees'])==(1989,16,1953,20)
        assert sd['sha']==sha(body/'苏堤桥廊水底与承木.csv')
        assert tally['underground'][0]['soil']==0 and tally['underground'][0]['water']==5343999
        assert tally['underground'][1] in log('gameWet')
        t=tally['inlet']
        assert t==get(tmp/'trial68/check/bridge68-game.json')
        assert len(t['boats'])==4 and all(x[-1]==3 for x in t['boats']) and len(t['feet'])==6
        assert len(t['reinstated'])==35 and t['pond']==161
        st=slab['stairs']
        assert (st['blocks'],st['spots'],st['moves'],len(st['courses']))==(32,6,92,14)
        assert st['sha']==sha(body/'成组石阶.csv')
        assert len(hills['untopped'])==2 and hills['fromOpen']==1752
        assert len((audit/'方块实体换格.csv').read_text('utf-8-sig').strip().splitlines())==47
        for p in [body/'成组石阶.csv',body/'苏堤桥廊水底与承木.csv',tmp/'field68/券下横看.webp',audit/'方块实体换格.csv',tmp/'field68/图页对照勘误.csv']:
            copy(p,checks/sub/p.name)
        print('PASS riverfolio',tally['field']['wetL']['total'],tally['columns'],len(lens['lenses']),wallTest['points'],hills['soils'])

    detail=io.StringIO(newline='')
    table=csv.writer(detail,lineterminator='\n')
    table.writerow(['编号','类别','地物或最近参照','方向','起点 XYZ','终点 XYZ','单程步数','最低脚面','最高脚面','起点指令','终点指令'])
    def launch(x,y,z):return f'/tp @s {x+.5} {y} {z+.5}'
    for row in data['links']:
        guard()
        p=row['path'][0];e=row['path'][-1]
        assert row['steps']+1==len(row['path'])
        table.writerow([row['i'],'桥头'if row['bridge']else'接路',row['label'],row['side'],' '.join(map(str,p)),' '.join(map(str,e)),row['steps'],*row['heights'],launch(*p),launch(*e)])
    write(relief/'桥路明细.csv',detail.getvalue())
    if int(n)>=61:
        brief=io.StringIO(newline='')
        long=io.StringIO(newline='')
        tb=csv.writer(brief,lineterminator='\n')
        tc=csv.writer(long,lineterminator='\n')
        tb.writerow(['断面编号','地物编号','过桥测线','单程步数','脚下见水列','最低脚面','最高脚面','起岸指令','对岸指令','史料与推拟'])
        tc.writerow(['断面编号','过桥测线','步数','X','脚面Y','Z','水体层数','可见水面层顶Y','列中方块自下而上分层，起自Y60'])
        for row in data['crossings']:
            bridge_in,bridge_out=row['path'][0],row['path'][-1]
            k=row['route']
            cmd=[f'/function ywalk:go/{2*k-1}',f'/function ywalk:go/{2*k}'] if k else [launch(*bridge_in),launch(*bridge_out)]
            tb.writerow([row['i'],'G%04d'%row['g'],row['label'],row['steps'],row['water'],*row['heights'],*cmd,row['note']])
            for j,((x,h,z),col) in enumerate(zip(row['path'],row['layers'])):
                wet=[60+i for i,v in enumerate(col) if v=='water']
                assert (j in row['wet'])==bool(wet)
                tc.writerow([row['i'],row['label'],j,x,h,z,len(wet),max(wet)+1 if wet else '', ' '.join('%d=%s'%(60+i,v) for i,v in enumerate(col))])
        write(relief/'过桥断面一览.csv',brief.getvalue())
        write(relief/'逐步水下与桥面.csv',long.getvalue())
        for i in range(1,13):
            key='实景-%02d.png'%i
            copy(audit/'桥涵与院墙'/key,relief/'近景'/key)
        if int(n)>=62:
            for i in range(1,13):
                key='实景-%02d.png'%i
                copy(audit/'九洲桥岸'/key,relief/'九洲与池岸'/key)
        assert len(get(audit/'walk-all.json'))>=866
    print('PASS branches',stats,report['pads'],report['fish'])
if (source/'sources.json').exists():
    with zipfile.ZipFile(source/'build-sources.zip')as z:
        manifest=get(source/'sources.json')
        assert len(z.namelist())==len(manifest)
        for p,d in manifest.items():assert hashlib.sha256(z.read(p)).hexdigest()==d
    copy(source/'build-sources.zip',checks/'建模源码.zip')
    copy(source/'sources.json',checks/'源码摘要.json')
print('CHECKED',len(routes),len(func),len(registry),b['steps'])
