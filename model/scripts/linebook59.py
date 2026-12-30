"""离线导览，内嵌逐步核对资料。"""
from lineplate59 import *
out=root/'web'
m=read(sub/'岸线图层.json')
plans=[]
assert m['flat']==2705 and m['stamp']==links['archives'][1]
for t in m['maps']:
    f=sub/t['file'];assert sha(f)==t['sha']
    plans.append('data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode('ascii'))
lens={k['key']:k for k in read(sub/'图证位置.json')['lenses']}
steps=[
 ('藻园门至西北门',20,[(0,'两门之间',1787),(20,'北墙腰门',1787),(136,'岗上高点',1787),(562,'树冠下',1787),(1931,'西北门',1787)]),
 ('西北门至大北门',500,[(0,'西北门',1787),(74,'门外起坡',1787),(382,'树下低处',1787),(500,'西北折角',1787),(1480,'北垣中段',1474),(2457,'大北门',1474)]),
 ('大北门至万花阵',44,[(0,'大北门',1474),(44,'东夹道小门',1474),(710,'沿北垣东行',1474),(1452,'转向园角','turn'),(1473,'西北角接头','turn')]),
 ('万花阵至北渠东口',152,[(0,'西夹道来路','turn'),(152,'进水口南侧短跨',1773),(273,'东沟旁',1774),(578,'北岸转弯',1778),(654,'西汊对岸',1779),(796,'东汊对岸',1780),(1263,'远瀛观后方',1781),(1738,'侧槽对岸',1783),(2237,'东口北岸',1784)]),
 ('东墙南下至如园',249,[(0,'北渠东端',1784),(8,'沟上石盖','east'),(249,'七孔闸上','east'),(912,'大东门北侧',1785),(1013,'大东门南侧',1785),(1719,'如园东南角',1785),(1851,'外沟北汊',1753)]),
 ('外沟北汊至东三间房',2,[(0,'北汊短跨',1753),(28,'水口以西',1786),(100,'南墙脚下',1753),(164,'三间房旁',1752)]),
 ('支线 · 谐奇趣至北角',596,[(0,'谐奇趣西角楼',1767),(250,'西夹道南段',1775),(420,'蕊珠宫水腹',1777),(459,'过水后上坡',1777),(596,'万花阵角门',1775),(699,'三线相会','turn')])]
blue=[
 ('万花阵后至七孔闸',82,[(0,'园北引水',1773),(82,'后山进水口',1773),(208,'阵后穿墙',1774),(378,'沟上短跨',1575),(536,'东南墙口',1778),(614,'方外观西接',1779),(761,'方外观东接',1780),(1226,'远瀛观后',1781),(1823,'横渠东段',1782),(2212,'东墙水口',1784),(2479,'闸孔','east'),(2491,'七孔闸西','east')]),
 ('方外观两汊与北渠',41,[(0,'西汊弯水','both'),(41,'西汊北口',1779),(66,'汇入北渠',1779),(213,'北渠东接',1780),(238,'东汊北口',1780),(262,'东汊弯水','both')]),
 ('方河北墙的侧槽',8,[(0,'高水边',1700),(3,'下至 Y67',1783),(8,'下至 Y66',1783),(12,'下至 Y65',1783),(25,'横渠北口',1782),(28,'北渠',1782)]),
 ('含晖园两闸之间',49,[(0,'楼后横河',1769),(49,'夹水北闸',1769),(134,'夹墙狭水',1577),(234,'夹水南闸',1770),(270,'招凉榭北池',1770)]),
 ('弓河西端低涵',17,[(0,'西岸',1772),(17,'墙下涵口',1772),(29,'东出低涵',1772),(45,'东端',1772)]),
 ('如园南墙内外',10,[(0,'园内池角',1786),(10,'穿南墙',1786),(14,'路下短跨',1753),(35,'外沟',1753)])]
notes=['由万花阵后进水口转入东沟，贴着园北向东，绕行远瀛观后方，再折南至七孔闸。本线选择一条相连的水格，从单孔穿出。','两汊先后穿过北墙，借同一条东西横渠回通。此处显示一侧汊口到另一侧的连通路径，未指定水流方向。','高槽和横渠的常水面相差三格。中间有 Y67、Y66 两层过渡，水格先在原列下潜一格，继而向北。剖面按步展开，遇同一列上下两格会相邻显示。','横河西头朝南收，隔内墙对着夹水北头，往南又折向招凉榭北池。两端各留五格水口，西侧外垣保持连续。','取西端两岸相对的水头穿墙。地盘图可辨两边轮廓，低涵的顶高、内部石材和护岸暂依模型。','如园南墙内的水头对着外沟北汊。水路和夹道非常接近，两条线在不同高度相交。']
def key(n):return ('g'+str(n))if isinstance(n,int)else n
def one(k):
    dry=k=='land'
    title='三园夹道通行图' if dry else '六段过墙水路'
    mark=read(sub/('夹道路面复读.json' if dry else '水线复读.json'))
    src=a/('linepack-'+k+'.json')
    assert sha(src)==mark['sha']
    data=read(src)
    assert data['zip']==links['archives'] and data['csv']==mark['csv']
    cfg=steps if dry else blue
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
    targets={s['key']:[s['near'],s['title'],s['name'],s['stand']]for s in lens.values()}
    focus=dict(g1773=[1,82],g1774=[1,208],g1778=[1,536],g1781=[1,1226],g1782=[1,1823],g1784=[1,2212],g1474=[1,82],g1575=[1,378],low=[1,536],east=[1,2479],g1779=[2,41],g1780=[2,238],both=[2,130],g1783=[3,8],g1700=[3,0],g1731=[3,0],g1769=[4,49],g1770=[4,234],g1577=[4,134],g1772=[5,17],g1786=[6,10],g1753=[6,14],g1785=[6,10])
    data.update(pic=plans,world=m['size'],targets=targets,focus={}if dry else focus)
    text=(out/'linedesk59.html').read_text('utf8')
    assert text.count('__PLOT__')==1
    page=text.replace('__TITLE__',title).replace('__PLOT__',json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c'))
    path=sub/(title+'.html')
    c.check();path.write_text(page,'utf8',newline='\n')
    print('PASS lines',k,len(data['lines']),data['steps'],path.stat().st_size,sha(path),flush=True)
if __name__=='__main__':
    for group in ('water','land'):one(group)
