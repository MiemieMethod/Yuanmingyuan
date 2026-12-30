"""Install nothing automatically. Make immutable, independently verified release pieces."""
from pathlib import Path
import json,zipfile,sys,re,shutil,hashlib,os,io
from datetime import datetime,timezone
base=Path(__file__).resolve().parents[1];tmp=base/'tmp'
def guard():
    if (base/'PAUSE').exists():raise InterruptedError()
def get(p):return json.loads(Path(p).read_text('utf-8-sig'))
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def copy(src,to):
    guard()
    if to.exists():
        assert to.is_file()and sha(src)==sha(to),('已有其他内容',to)
        return
    to.parent.mkdir(parents=True,exist_ok=True)
    with src.open('rb')as i,to.open('xb')as o:shutil.copyfileobj(i,o,length=4_194_304)
    assert sha(to)==sha(src)
def write(to,body):
    to.parent.mkdir(parents=True,exist_ok=True)
    if to.exists():assert to.read_text('utf-8-sig')==body,to
    else:to.write_text(body,'utf-8-sig')
def archive(folder,file,label):
    files=[p for p in sorted(folder.rglob('*'))if p.is_file()]
    # 先按目录去重检查真实父路径。对每个文件直接排除重解析点和符号链接。
    import stat
    real=folder.resolve()
    assert folder.is_relative_to(tmp) and real.is_relative_to(tmp.resolve())
    for sub in {p.parent for p in files} | {folder,folder.parent,tmp}:
        attr=sub.lstat()
        assert stat.S_ISDIR(attr.st_mode) and not (getattr(attr,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
        if sub.is_relative_to(folder):
            assert sub.resolve()==real/sub.relative_to(folder)
    for p in files:
        attr=p.lstat()
        assert stat.S_ISREG(attr.st_mode) and not (getattr(attr,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)
    assert not file.exists(),file
    temporary=file.with_suffix('.part')
    with zipfile.ZipFile(temporary,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
        for p in files:
            guard()
            z.write(p,label+'/'+p.relative_to(folder).as_posix())
    with zipfile.ZipFile(temporary)as z:
        assert len(files)==len(z.infolist())==len(set(z.namelist()))
        for p,q in zip(files,z.infolist()):
            guard()
            assert q.filename==label+'/'+p.relative_to(folder).as_posix()
            assert '..'not in Path(q.filename).parts and z.read(q)==p.read_bytes()
    guard();temporary.rename(file)
    print('ZIP',label,len(files),file.stat().st_size,sha(file),flush=True)
def checked(n):
    d=tmp/('edition'+n);g=d/'圆明三园·复原游览'
    a=tmp/('audit'+n)
    summary=get(d/'summary.json')
    V=get(d/'independent.json')
    raw=(tmp/('vanilla'+n+'.log')).read_text('utf8')
    ok=next(x for x in raw.splitlines()if x.startswith('PASS version='))
    checks=dict(x.split('=',1)for x in ok.split()[1:])
    assert checks['version']==V['version']=='1.20.1'
    files=list((g/'region').glob('*.mca'))
    assert int(checks['regions'])==V['regions']==len(files)==summary['regions']
    assert int(checks['chunks'])==V['chunks']==summary['chunks']
    assert int(checks['sections'])==V['sections']
    assert int(checks['signs'])==V['inscriptions']==summary['labels']
    assert int(checks['blockEntities'])==V['entities']==summary['block_entities']
    assert int(checks['maps'])==len(list((g/'data').glob('map_*.dat')))
    assert int(checks['functions'])==len(list((g/'datapacks').rglob('*.mcfunction')))
    assert (g/'level.dat').is_file() and (g/'icon.png').read_bytes()[16:24]==b'\0\0\0@\0\0\0@'
    cards=get(d/'文献依据/cards.json');visits=get(d/'visits.json')
    assert len(cards)==len(visits)==summary['markers']
    for p in visits:
        assert cards[str(p['no'])]['title']==p['name']
    assert len(get(d/'文献依据/cited.json'))>=60
    for t in ['boatcheck','connectorcheck']:assert get(a/(t+'.json'))['ok']
    assert get(a/'shortlegs.json')['passed']
    assert all(not q['errors'] and q['steps'][0]==q['steps'][1] for q in get(a/'backstage.json'))
    assert all(t['count']==t['air'] for t in get(a/'subsurface.json'))
    place=(tmp/('placement'+n+'.log')).read_text('utf-8')
    pl=next(x for x in place.splitlines()if x.startswith('tested='))
    assert 'failed=0 'in pl and 'unsupported {}'in place and 'issues {}'in place
    assert len((a/'unstable.csv').read_text('utf-8-sig').splitlines())==1
    return d,g,a,ok,pl,V
def build(n,title,tag,part):
    guard()
    d,g,a,ok,pl,V=checked(n)
    dest=base/'output'/title
    assert dest.parent==base/'output'
    dest.mkdir(exist_ok=True)
    docs=dest/'校核资料'
    shelf=tmp/('stage'+n)/'tablets'
    installed=get(shelf/'installed.json') if (shelf/'installed.json').exists() else {}
    albums=get(shelf/'albums.json') if (shelf/'albums.json').exists() else {}
    copper=get(shelf/'copper.json') if (shelf/'copper.json').exists() else {}
    add=installed.get('panels',0)
    status='采用原版 Java 1.20.1 类库读入区块、方块实体和地图，并解析全部函数。未在客户端实际加载或启动服务器。\n'+ok+'\n支承及放置规则按日间光照静态核对。\n'+pl+'\n'
    if part=='java':
        for f in ['游览坐标.csv','文献依据/逐景资料定位.csv']:copy(d/f,dest/Path(f).name)
        for f in ['independent.json','summary.json','plaque.json','visits.json']:copy(d/f,docs/f)
        reg=get(a/'register.json')
        world_g=g/'datapacks/three_gardens/data/ymy/functions/geo'
        assert len(list(world_g.glob('g*.mcfunction')))==sum('place'in r for r in reg)
        assert len(list(world_g.glob('r*.mcfunction')))==len(reg)
        for f in ['建筑与地物索引.csv','地物资料定位.csv']:copy(a/f,dest/f)
        for f in ['register.json','framing.json']:copy(a/f,docs/f)
        if (a/'lion-pool.json').exists():
            pool=get(a/'lion-pool.json')
            assert pool['gridCount']==88 and pool['sameColumns']==pool['actual']['water']==278
            assert pool['headroom']=={'2':10,'3':268}
            copy(a/'lion-pool.json',docs/'狮子林池底复核.json')
        if (a/'fountains.json').exists():
            assert get(a/'fountains.json')['passed']
            copy(a/'fountains.json',docs/'fountains.json')
        for f in ['boatcheck.md','boatcheck.json','connectorcheck.json','shortlegs.json','backstage.json','subsurface.json','paths.json']:copy(a/f,docs/f)
        for f in ['合订与拆页核对.csv','四十景异本对照.csv','卷册校验.csv','逐页检查.csv']:copy(base/'atlas'/f,docs/f)
        copy(tmp/('map'+n)/'游戏地图样张.png',docs/'游戏地图样张.png')
        copy(tmp/('map'+n)/'maps.json',docs/'maps.json')
        if (g/'entities/r.2.4.mca').is_file():
            wall=tmp/('map'+n)
            sheets=get(wall/'大观图图号.json')
            assert len(sheets['sheets'])==sheets['frames']==sheets['uuidCount']==108
            assert sheets['last']+1==246 and int(ok.split(' maps=')[-1])==246+installed.get('frames',0)+albums.get('amount',0)+copper.get('extra',0)+(3 if int(n)>=38 else 0)+(15 if int(n)>=39 else 0)+(5 if int(n)>=46 else 0)
            trail=tmp/('verifyFrames'+n+'.log')
            test=next(line for line in trail.read_text('utf-8').splitlines()if line.startswith('PASS ItemFrame '))
            assert test.endswith(sheets['rawColorsSha256']) and 'frames=108 validMaps=108' in test
            status+='西壁展示框使用原版库的 ItemFrame 专用读写方法单独复核，在独立测试中传入坐标和 UUID。\n'+test+'\n'
            for src,name in [('西壁大观图.png','西壁大观图.png'),('大观图图号.json','大观图图号.json'),
                             ('daguan0.webp','西壁正视.webp'),('daguan1.webp','近看九洲.webp'),('daguan2.webp','近看福海.webp'),('wood.webp','方块画心.webp')]:
                copy(wall/src,docs/'西山墙'/name)
        if installed:
            test2=next(line for line in trail.read_text('utf-8').splitlines() if line.startswith('PASS Inscription '))
            assert test2.endswith(installed['sha']) and ('plaques='+str(add)+' ') in test2
            assert 'tiles='+str(installed['frames'])+' ' in test2
            copy(shelf.parent/'grid/plaques.json',docs/'原签位置.json')
            if albums:
                assert albums['start']==installed['maps'] and albums['amount']==80
                assert albums['last']==albums['start']+79 and len(albums['items'])==80
                for item in ('albums.json','四十景对读.csv'):
                    copy(shelf/item,docs/'四十景'/item)
                for item in ('画额0.png','画额1.png'):
                    copy(tmp/'albums22'/item,docs/'四十景'/item)
                status+='原版库已解析四十景两套手持地图。两套共 80 图，地图色号按绢本与水粉本交替串接。SHA-256 '+albums['sha']+'\n'
            if installed.get('dial'):
                dial=installed['dial']
                guards=installed.get('guardians')
                more=guards['count'] if guards else 0
                shrines=installed.get('shrines')
                if shrines:
                    assert shrines['first']==dial['last']+1+more and shrines['count']==276
                    assert shrines['last']==shrines['first']+275
                    assert 'PASS Fahui [42, 42, 42, 42, 15, 15, 15, 15, 12, 12, 12, 12]' in trail.read_text('utf-8')
                    more+=shrines['count']
                    assert [a['count']for a in shrines['images']]==[168,60,48]
                    for im in shrines['images']:
                        fn=im['file']
                        copy(shelf/fn,docs/'匾额'/fn)
                    status+='多宝塔方、八角、圆三层每面分别用 42、15、12 格锁定地图，南西北东分别校验方位和行列。'+shrines['source']+'\n'
                if installed.get('amaranth'):
                    art=installed['amaranth']
                    assert art['count']==6 and art['first']==dial['last']+1+more and art['last']==art['first']+5
                    assert 'PASS Cuijiao east=6 rows=2 columns=3 facing=west' in trail.read_text('utf-8')
                    assert art['sha'] in (tmp/('teaControl'+n+'.log')).read_text('utf-8')
                    for item in ('翠交轩东壁.json','翠交轩东壁老少年.png'):
                        copy(shelf/item,docs/'泽兰堂'/item)
                    more+=art['count']
                    for item in ('scene.json','report.json'):
                        copy(a/'tea'/item,docs/'泽兰堂'/item)
                    assert 'PASS Tea world full=' in (tmp/('teaRead'+n+'.log')).read_text('utf-8')
                    status+='资料 152 页 186 对应东壁挂画。六格题意新绘由地图顺序拼回，方位朝西。照原书次页类品照片另制一组茶具。器具的展示命令只在西次间手动调用。\n'
                if installed.get('bookcases'):
                    books=installed['bookcases']
                    assert books['first']==dial['last']+1+more and books['last']==books['first']+479 and books['count']==480
                    assert len(books['images'])==32 and sum(q['boxes'] for q in books['images'])==2000
                    assert 'PASS Bookcase 32 racks 480 tiles 360 west 60 north 60 south' in trail.read_text('utf-8')
                    copy(shelf/'四部归架.json',docs/'霞蔚楼/四部归架.json')
                    for im in books['images']:copy(shelf/'霞蔚楼'/im['file'],docs/'霞蔚楼'/im['file'])
                    more+=books['count']
                    status+='霞蔚楼按宫中另本分架资料类比，架位及木函外观推拟。32 架共 480 格锁定地图。\n'
                if installed.get('streetscape'):
                    hills=installed['streetscape']
                    assert hills['first']==dial['last']+1+more and hills['count']==136 and hills['last']==hills['first']+135
                    assert [im['count'] for im in hills['images']]==[88,20,28]
                    assert 'PASS Hillside 3 pictures 136 tiles facing=west 88 20 28' in trail.read_text('utf-8')
                    copy(shelf/'画街/墙面.json',docs/'线法画/墙面.json')
                    for im in hills['images']:copy(shelf/'画街'/im['file'],docs/'线法画'/im['file'])
                    more+=hills['count']
                    status+='湖东尽端长墙的山坡屋面设三组西向画面，自北往南 88、20、28 格。取铜版第二十幅的窗序与侧面关系，设色与分幅推拟。\n'
                if int(n)>=48:
                    details=get(shelf/'tablets.json')
                    st=details['stela']
                    assert st==get(a/'lan/stela.json')
                    assert st['first']==dial['last']+1+more and st['count']==24 and st['last']==st['first']+23
                    assert get(a/'lan/maps.json')['maps']==st['sha']
                    assert 'PASS Lanting screen 12 12 '+str(st['first']) in trail.read_text('utf-8')
                    more+=st['count']
                    status+='兰亭屏南图北诗，两面各三列四行。按挂框实际方向重拼二十四张锁定地图，逐像素核对。色号 SHA-256 '+st['sha']+'\n'
                if copper:
                    rack=installed['copper']
                    assert rack['first']==dial['last']+1+more and rack['last']==rack['first']+44 and rack['count']==45
                    assert rack['bookSha']==copper['sha'] and rack['first']==copper['first']
                    assert 'PASS Scroll rack=45 leaves=20 slotReads=900' in trail.read_text('utf-8')
                    assert copper['amount']==900 and copper['extra']==855 and copper['other']==albums['last']+1
                    assert copper['last']==copper['other']+854 and len(copper['plates'])==20
                    for item in ('copper.json','铜版展卷.csv'):
                        copy(shelf/item,docs/'泽兰堂'/item)
                    more+=rack['count']
                    status+='西耳房铜版展架共 45 格，20 幅合计 900 张锁定地图。翻页时更换同一组展示框中的地图。逐框置换和色号校验通过。全册 SHA-256 '+copper['sha']+'\n'
                assert dial['count']==35 and dial['last']+1+more==installed['maps']
                assert installed['letterFrames']+35+more==installed['frames']
                if guards:
                    assert guards['count']==48 and guards['first']==dial['last']+1
                    for fig in guards['figures']:
                        fn='昙霏阁'+fig['title']+'.png'
                        copy(shelf/fn,docs/'匾额'/fn)
                    status+='昙霏阁四幅新绘四象纹使用48格锁定地图。资料5文件页158仅记四方门神将的名称，图像与位置为本次设计。\n'
                copy(shelf/'刻漏钟盘.png',docs/'匾额/刻漏钟盘.png')
                status+='慈云普护钟楼的 35 格锁定地图和题额按图号一并回读，正南观盘站点按九条射线核实。\n'
            for item in ['tablets.json','coordinates.txt','installed.json','views.json','匾额题名与取景.csv',*sorted(k.name for k in shelf.glob('额面*.png'))]:
                copy(shelf/item,docs/'匾额'/item)
            status+='按图号顺序重新提取额面与装饰图像的像素。检查朝向、地图锁定、挂点及展示框唯一标识。\n'+test2+'\n'
        write(docs/'原版验证.txt',status)
        archive(g,dest/'圆明三园·Java 1.20.1.zip',tag)
    elif part=='archive':
        src=d/'圆明园三园.voxelsite'
        r=get(Path(str(src)+'.json'))
        assert r['sha256']==sha(src) and r['compounds']==V['entities']+add
        assert r['cells']==r['comparedCells']and r['units']>250
        prior=r['prior']
        source=tmp/('live/studio%d.json'%prior['siteRev'])
        ob=get(source)
        assert prior['id']==ob['stage']['plan']['id']==r['id']
        assert prior['siteRev']==ob['stage']['siteRev']<r['siteRev']
        assert prior['units']==len(ob['series'])==len(ob['stage']['units'])
        assert prior['comparedCells']==prior['cells']==sum(u['cells']for u in ob['series'])
        assert prior['samples']==sum(len(u['saved'])for u in ob['series'])
        for f in ['Archivox-LICENSE','Archivox-NOTICE.md']:copy(base/'data'/f,docs/(f+'.txt'if f.endswith('LICENSE')else f))
        copy(source,docs/'七单元现场记录.json')
        copy(Path(str(src)+'.json'),docs/'总装回读.json')
        copy(src,dest/src.name)
        print('SITE',r)
    elif part=='guide':
        folder=tmp/('guide'+n)
        data=(folder/'舆图.js').read_text('utf-8')
        u=json.loads(data.removeprefix('window.GARDEN=').strip()[:-1])
        assert len(u['pts'])==len(get(d/'visits.json'))
        assert len(u['forty'])==40 and len(u['works'])==1441 and len(u['routes'])==14+len(get(a/'shortlegs.json')['routes'])
        summary=get(d/'guidecheck.json')
        assert summary['photos']==u['images'] and summary['sources']==len(u['works']) and summary['places']==len(u['pts'])
        assert summary['panoramas']==len(u['pts']) and summary['objects']==len(u['objects'])
        copy(d/'guidecheck.json',docs/'导览验证.json')
        coll=dest/'导览'
        for p in sorted(folder.rglob('*')):
            if p.is_file():copy(p,coll/p.relative_to(folder))
        print('GUIDE',u['images'])
    elif part=='hash':
        f=dest/'SHA256.txt'
        report=''.join(sha(p)+'  '+p.relative_to(dest).as_posix()+'\n'for p in sorted(dest.rglob('*'))if p.is_file()and p!=f)
        write(f,report)
    else:raise ValueError(part)
if __name__=='__main__':build(*sys.argv[1:])
