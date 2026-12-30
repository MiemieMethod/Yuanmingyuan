"""离线导览，内嵌逐步核对资料。"""
from lineplate65 import *
out=root/'web'
m=read(sub/'岸线图层.json')
plans=[]
assert m['flat']==2485 and m['stamp']==links['archives'][1]
for t in m['maps']:
    f=sub/t['file'];assert sha(f)==t['sha']
    plans.append('data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode('ascii'))
lens={k['key']:k for k in read(sub/'图证位置.json')['lenses']}
spares={k['key']:k for k in read(sub/'旧线位置.json')['lenses']}
assert not set(spares)&set(lens) and len(spares)==268
revisit={k['key']:k for k in read(sub/'回访位置.json')['lenses']}
assert len(revisit)==256 and not (set(lens)|set(spares))&revisit.keys()
lens.update(spares);lens.update(revisit)
steps=[
 ('藻园门至西北门',20,[(0,'两门之间',1787),(20,'北墙腰门',1787),(136,'岗上高点',1787),(562,'树冠下',1787),(1931,'西北门',1787)]),
 ('西北门至大北门',500,[(0,'西北门',1787),(74,'门外起坡',1787),(382,'树下低处',1787),(500,'西北折角',1787),(1480,'北垣中段',1474),(2457,'大北门',1474)]),
 ('大北门至万花阵',44,[(0,'大北门',1474),(44,'东夹道小门',1474),(710,'沿北垣东行',1474),(1452,'转向园角','turn'),(1473,'西北角接头','turn')]),
 ('万花阵至北渠东口',152,[(0,'西夹道来路','turn'),(152,'进水口南侧短跨',1773),(273,'东沟旁',1774),(578,'北岸转弯',1778),(654,'西汊对岸',1779),(796,'东汊对岸',1780),(1263,'远瀛观后方',1781),(1738,'侧槽对岸',1783),(2237,'东口北岸',1784)]),
 ('东墙南下至如园',249,[(0,'北渠东端',1784),(8,'沟上石盖','east'),(249,'七孔闸上','east'),(912,'大东门北侧',1785),(1013,'大东门南侧',1785),(1719,'如园东南角',1785),(1851,'外沟北汊',1753)]),
 ('外沟北汊至东三间房',2,[(0,'北汊短跨',1753),(28,'水口以西',1786),(100,'南墙脚下',1753),(164,'三间房旁',1752)]),
 ('支线 · 谐奇趣至北角',596,[(0,'谐奇趣西角楼',1767),(250,'西夹道南段',1775),(420,'蕊珠宫水腹',1777),(459,'过水后上坡',1777),(596,'万花阵角门',1775),(699,'三线相会','turn')])]
steps+=[
 ('东楼门北折至秀清村门',1153,[(0,'东楼门楼下','p72d'),(173,'长路西头','p72d'),(717,'夹道中段','p72c'),(1153,'西侧门扇','p72a'),(1180,'北院转南','p72b')]),
 ('生冬室至卧云轩',209,[(0,'生冬室南阶','p74c'),(103,'沿小池转南','p74c'),(187,'山嘴','p74a'),(209,'西面窄堤','p74b'),(253,'卧云轩北檐','p74c')]),
 ('正觉寺外的西南桥',164,[(0,'正觉寺山门','p75d'),(40,'门前石路','p75c'),(133,'桥北折路','p75a'),(164,'跨过外沟','p75b'),(182,'外沟南岸','p75a')]),
 ('正觉寺外向东过两桥',200,[(0,'正觉寺山门','p76a'),(39,'丁字路向东','p76g'),(182,'向北看水关','p76b'),(200,'水关南桥','p76c'),(223,'东岸下坡','p76d'),(320,'外沟北岸','p76g'),(474,'东支上口','p76e'),(499,'过桥到东岸','p76f')]),
 ('沿寺外斜墙绕至南垣',592,[(0,'寺门外','p75d'),(137,'西南桥北头','p75a'),(325,'沿沟西折','p77d'),(592,'斜墙外脚','p77a'),(773,'南垣转角','p77c'),(1043,'接南夹门旧路','p77b')]),
 ('沿横沟走出福园门',500,[(0,'纵墙以东','p05b'),(295,'横沟北岸','p05b'),(500,'过沟正路','p05a'),(824,'外路南弯','p05a'),(930,'西接横路','p05a')]),
 ('西沟过高水闸',253,[(0,'横水南岸','p15a'),(18,'水上窄接','p15a'),(153,'沿岗向北','p15a'),(225,'闸前转东','p15b'),(253,'高水闸','p15b'),(273,'东岸','p15b')]),
 ('含德园门到六方亭',42,[(0,'门南小径','p58b'),(25,'西墙下','p58a'),(42,'过门','p58a'),(58,'时登楼西','p58b'),(93,'六方亭前','p58b')]),
 ('洞天深处溪西五间屋',35,[(0,'东北岸脚','p70b'),(17,'北阶转身','p68a'),(35,'五间屋内','p70a'),(51,'出南檐','p68b'),(76,'沿溪回望','p70b'),(99,'山口观位','p70a')]),
 ('接秀两楼与东山石磴',162,[(0,'北楼栏台','p30b'),(46,'楼下出廊','p30b'),(162,'石间低口','p30a'),(195,'草脊外侧','p30b'),(292,'回到山房','p30a'),(389,'南楼栏台','p30b')])]
steps+=[
 ('明春门越五孔闸到北角',424,[(0,'明春门院心','red-gate'),(42,'北出腰门','ab-axis'),(233,'夹道中段','ab-axis'),(385,'西肩南阶','ab-land'),(406,'闸上','red-west'),(418,'下到北岸','ab-bank'),(424,'北岸接路','red-shore'),(465,'石钟支路','red-split'),(469,'西角楼后','red-south'),(889,'蕊珠宫水腹',1777),(1065,'西北角门','last-s54a'),(1168,'北夹道接点','turn')]),
 ('从明春门南下至绿油门',2,[(0,'两门屋之间','red-gate'),(2,'西肩长线起步处','red-gate'),(125,'贴内墙南行','ab-axis'),(320,'南北夹道','ab-axis'),(574,'靠近腰门','ab-axis'),(608,'绿油门内','red-gate')]),
 ('明春门外进院过闸至西岸',485,[(0,'门外西侧','red-gate'),(64,'两门屋之间','red-gate'),(196,'夹墙北行','ab-axis'),(450,'踏步前','p73a'),(472,'闸上西肩','red-west'),(485,'离开北行正路','red-shore'),(493,'闸口西岸','p73b')]),
 ('西角楼外入石钟支路',24,[(0,'西角楼后','red-split'),(4,'离开主路','ab-turnout'),(24,'穿石框','red-gap'),(36,'钟饰前','red-stone')]),
 ('含晖园夹水两闸间的山路',99,[(0,'东北闸','red-han2'),(33,'北坡',1769),(99,'夹水旁山脚',1577),(132,'下至池边','last-s17a'),(165,'东南闸','red-han1')]),
 ('松风萝月穿横屋到南水坞',96,[(0,'西北门南侧','red-house'),(71,'回到夹岸','red-song'),(89,'北阶','red-room'),(96,'横屋明间','red-room'),(104,'南阶','red-song'),(163,'南坞边缘','last-s13a'),(213,'坞东','red-port'),(284,'循南缘折回','last-s13b'),(357,'会心处','red-house')]),
 ('七孔闸外沿夹地过南汊桥',82,[(0,'窄跨北岸','ab-out'),(28,'夹岸坡脚','red-branch'),(66,'路口往南','red-fork'),(82,'南汊桥','last-s61b'),(108,'南堍','red-fork'),(122,'南岸坡脚','ab-out')]),
 ('正觉寺从东折桥到南横跨',51,[(0,'东折桥','p76e'),(5,'离开石路','p76f'),(24,'循低岸南行','ab-se'),(47,'桥头踏步','red-crown'),(51,'桥面高处','red-launch'),(62,'西端','red-crown')]),
 ('从弓河东口绕过横渠',18,[(0,'折墙外','p67a'),(18,'低涵转折上方','red-lock'),(46,'北岸','ab-pond'),(57,'石阶底','p05b'),(81,'贴水绕行','red-lock'),(115,'横沟南岸','p05b')]),
 ('刘猛将军庙至圆台',144,[(0,'庙前','ab-town'),(20,'入殿','ab-town'),(98,'沿山脚','last-s39a'),(121,'西坡起步','last-s39a'),(138,'西门内梯','last-s39a'),(147,'登台','last-s39b'),(196,'绕旗杆','last-s39b'),(245,'西边站石','ab-town')]),
 ('正觉寺西南斜横跨',42,[(0,'横路西南弯','p77a'),(12,'草坡','last-s63a'),(24,'沟北低岸','last-s63a'),(42,'斜过沟口','last-s63a'),(59,'东南岸','last-s63a')]),
 ('南夹门循石路过横沟',218,[(0,'墙外石坪','p77b'),(70,'往西行','last-s48a'),(218,'丁字口','ab-southwest'),(280,'向南到沟边','last-s48b'),(296,'横沟石桥','last-s48b'),(352,'南岸收边','ab-southwest')])]
blue=[
 ('万花阵后至七孔闸',82,[(0,'园北引水',1773),(82,'后山进水口',1773),(208,'阵后穿墙',1774),(378,'沟上短跨',1575),(536,'东南墙口',1778),(614,'方外观西接',1779),(761,'方外观东接',1780),(1226,'远瀛观后',1781),(1823,'横渠东段',1782),(2212,'东墙水口',1784),(2344,'外水东折','ab-out'),(2420,'北汊桥下','red-dry'),(2491,'两汊合流一带','red-branch'),(2603,'南汊桥下','red-fork'),(2687,'闸孔','east'),(2699,'七孔闸西','east')]),
 ('方外观两汊与北渠',41,[(0,'西汊弯水','both'),(41,'西汊北口',1779),(66,'汇入北渠',1779),(213,'北渠东接',1780),(238,'东汊北口',1780),(262,'东汊弯水','both')]),
 ('方河北墙的侧槽',8,[(0,'高水边',1700),(3,'下至 Y67',1783),(8,'下至 Y66',1783),(12,'下至 Y65',1783),(25,'横渠北口',1782),(28,'北渠',1782)]),
 ('含晖园两闸之间',49,[(0,'楼后横河',1769),(49,'夹水北闸',1769),(134,'夹墙狭水',1577),(234,'夹水南闸',1770),(270,'招凉榭北池',1770)]),
 ('弓河西端低涵',17,[(0,'西岸',1772),(17,'墙下涵口',1772),(29,'东出低涵',1772),(45,'东端',1772)]),
 ('如园南墙内外',10,[(0,'园内池角',1786),(10,'穿南墙',1786),(14,'路下短跨',1753),(35,'外沟',1753)])]
notes=['由万花阵后进水口转入东沟，贴着园北向东，绕行远瀛观后方，穿东墙后往东走北汊，绕过草岸再向西回到南汊，过七孔闸一孔。这里核对连通性，不指水流方向。','两汊先后穿过北墙，借同一条东西横渠回通。此处显示一侧汊口到另一侧的连通路径，未指定水流方向。','高槽和横渠的常水面相差三格。中间有 Y67、Y66 两层过渡，水格先在原列下潜一格，继而向北。剖面按步展开，遇同一列上下两格会相邻显示。','横河西头朝南收，隔内墙对着夹水北头，往南又折向招凉榭北池。两端各留五格水口，西侧外垣保持连续。','取西端两岸相对的水头穿墙。地盘图可辨两边轮廓，低涵的顶高、内部石材和护岸暂依模型。','如园南墙内的水头对着外沟北汊。水路和夹道非常接近，两条线在不同高度相交。']
def key(n):return ('g'+str(n))if isinstance(n,int)else n
def one(k):
    dry=k=='land'
    title='三园水陆通行图' if dry else '六段过墙水路'
    mark=read(sub/('夹道路面复读.json' if dry else '水线复读.json'))
    src=a/('linepack-'+k+'.json')
    assert sha(src)==mark['sha']
    data=read(src)
    assert data['zip']==links['archives'] and data['csv']==mark['csv']
    cfg=(steps.copy() if dry else blue)
    if dry:
        for item in data['lines'][len(steps):]:
            no=item['number'];p=item['pts'];n=item['n']
            if no==976:keys=['q-foreN','q-foreW','q-foreE']
            elif no==1542:keys=['q-thirteen2','q-grass2','q-jing0']
            elif no==1543:keys=['q-eastfoot1','q-bar1','q-screen2']
            elif no==1544:keys=['q-bendC','q-southpond1','q-short1']
            elif no==1545:keys=['q-mhill','q-mfoot','prior-s46b']
            elif no==1546:keys=['q-gateWall','q-culvertE','q-culvertW']
            else:
                assert 1454<=no<=1865
                keys=sorted([k for k,v in lens.items() if v['line']==no], key=lambda k:(lens[k]['closest'],k))
                assert keys,no
            west={
             1834:(214,[(0,'短跨北端','g1777'),(72,'循墙北上','n1834a'),(152,'角门南侧','g1775'),(214,'绕短隔向北','n1834b'),(237,'转向东行','turn'),(343,'万花阵北垣','n1834b')]),
             1655:(428,[(0,'明春门院心','span-stores'),(61,'库房东路','span-stores'),(366,'近南堍','p73a'),(403,'沿墙上行','span-road'),(428,'西垣外路河心','span-two')]),
             1656:(0,[(0,'西垣外路河心','span-two'),(30,'过北岸','p73b'),(186,'沿直汊北行','span-canal'),(372,'石路接近门前','span-doors'),(438,'蕊珠宫夹院','span-doors')]),
             1657:(49,[(0,'五孔闸南肩','link-clock'),(28,'向西转弯','p73a'),(49,'西垣墙内窄肩','span-inside'),(70,'北岸东折','p73b'),(98,'接五孔闸北肩','ab-under')])}
            if no in west:
                first,stops=west[no];cfg.append((item['name'],first,stops));continue
            stops=[(0,item['ends'][0],keys[0])]
            inspect=sorted((int(lens[k]['closest']),k)for k in keys if lens[k]['line']==no)
            for j,k in inspect:
                if 0<j<n and j>stops[-1][0] and k!=keys[-1]:stops.append((j,lens[k]['title'],k))
            if no in [1542,1543,1544]:stops=[stops[0],((n//2 if no!=1544 else 138),lens[keys[1]]['title'],keys[1])]
            if len(stops)==1 and n>=6:stops.append((n//2,'沿线中段',keys[len(keys)//2]))
            stops.append((n,item['ends'][-1],keys[-1]))
            cfg.append((item['name'],stops[1][0] if len(stops)>2 else 0,stops))

    assert len(data['lines'])==len(cfg)
    records=read(a/'register.json');walks=read(a/'walk-all.json')
    for j,(t,(short,start,way)) in enumerate(zip(data['lines'],cfg)):
        assert way[-1][0]==t['n'] and way[0][0]==0
        assert all(0<=v[0]<=t['n'] and key(v[2])in lens for v in way)
        assert all(a[0]<b[0]for a,b in zip(way,way[1:]))
        if dry:
            origin=walks[t['number']-1]
            assert [v[:3] for v in t['pts']]==origin['paths'][0] and t['ids']==origin['ids']
            t['geo']=[records[num-1]['place'][:3]for num in t['ids']]
        else:
            t.update(note=notes[j],ends=[way[0][1],way[-1][1]])
        t.update(short=short,first=start,marks=[[i,label,key(l)]for i,label,l in way])
    if dry:
        lk={t['number']:t for t in data['lines']}
        for x,p,y,q in [[1365,0,828,2],[1365,0,479,64],[1365,421,479,485],[1365,465,1264,4],[1365,469,1263,0],[1365,1168,1260,0],[1366,0,1364,1043],[1453,0,1364,642],[1429,0,1363,493]]:
            assert lk[x]['pts'][p][:3]==lk[y]['pts'][q][:3]
        from collections import defaultdict
        from itertools import combinations
        shared=defaultdict(list)
        for j,t in enumerate(data['lines']):
            t['shares']=[]
            for s,v in enumerate(t['pts']):shared[tuple(v[:3])].append([j,s])
        hits=defaultdict(list)
        with (sub/'同高换线点.csv').open('w',encoding='utf-8-sig',newline='')as ff:
            wr=csv.writer(ff,lineterminator='\n');wr.writerow(['甲线','正向序','乙线','正向序','X','足底Y','Z'])
            for spot,idx in shared.items():
                for (j,s),(l,u) in combinations(idx,2):
                    if l==j:continue
                    assert l>j
                    hits[j,l].append([s,u])
                    wr.writerow([data['lines'][j]['number'],s,data['lines'][l]['number'],u,*spot])
        assert len(hits)==388 and sum(map(len,hits.values()))==13453
        for (j,l),pairs in hits.items():
            for x,y in pairs:
                assert data['lines'][j]['pts'][x][:3]==data['lines'][l]['pts'][y][:3]
            data['lines'][j]['shares'].append([l,sorted(pairs)])
            data['lines'][l]['shares'].append([j,sorted([q,p] for p,q in pairs)])
        for t in data['lines']:
            t['shares'].sort(key=lambda pair:(0 if data['lines'][pair[0]]['number']>=1655 else 1,pair[1][0][0],pair[0]))
    targets={s['key']:[s['near'],s['title'],s['name'],s['stand']]for s in lens.values()}
    focus=dict(g1773=[1,82],g1774=[1,208],g1778=[1,536],g1781=[1,1226],g1782=[1,1823],g1784=[1,2212],g1474=[1,82],g1575=[1,378],low=[1,536],east=[1,2687],g1779=[2,41],g1780=[2,238],both=[2,130],g1783=[3,8],g1700=[3,0],g1769=[4,49],g1770=[4,234],g1577=[4,134],g1772=[5,17],g1786=[6,10],g1753=[6,14],g1785=[6,10])
    focus.update({'red-fork':[1,2603],'red-branch':[1,2491],'red-dry':[1,2420],'ab-out':[1,2344],'red-fang':[2,41],'red-han1':[4,234],'red-han2':[4,49],'last-s61b':[1,2603],'last-s10a':[1,2420]})
    assert not set(focus).difference(lens)
    if dry:
        assert data['steps']==133188 and [t['number']for t in data['lines']]==list(range(1257,1264))+[1360,1361,1362,1363,1364,1295,1305,1348,1358,1320,1365,828,479,1264,1267,1379,1427,1429,1433,1405,1453,1366,976,*range(1454,1866)]
    else:assert data['steps']==3339
    data.update(older=sorted(revisit),side=sorted(spares),pic=plans,world=m['size'],targets=targets,focus={}if dry else focus)
    text=(out/'linedesk65.html').read_text('utf8')
    assert text.count('__PLOT__')==1
    page=text.replace('__TITLE__',title).replace('__PLOT__',json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c'))
    path=sub/(title+'.html')
    c.check();path.write_text(page,'utf8',newline='\n')
    print('PASS lines',k,len(data['lines']),data['steps'],path.stat().st_size,sha(path),flush=True)
if __name__=='__main__':
    for group in ('water','land'):one(group)
