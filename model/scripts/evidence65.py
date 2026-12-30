"""按地物回溯卷页、画面和同一连通区内最近的步线脚位。"""
from pathlib import Path
import csv,json,os,hashlib,math,zipfile,re,collections
import numpy as np
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parents[1];tmp=root/'tmp';j=tmp/'field75';a=tmp/'audit75';d=a/'六处接岸与湖上行舟'
dst=root/'output/第六十五轮六处接岸与湖上行舟'
def guard():assert not(root/'PAUSE').exists() and not Path('./PAUSE').exists()
guard()
def read(p):return json.loads(p.read_bytes())
def getcsv(p):
 with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.reader(f))
def sheet(s,rows):
 guard();p=j/(s+'.csv')
 assert p.resolve()==p and p.is_relative_to(tmp)
 with p.open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
 check=getcsv(p);assert len(check)==len(rows)and all(len(v)==len(check[0])for v in check)
 print(s,len(check)-1,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
h=read(a/'register.json');old=read(tmp/'audit74/register.json')
W=read(a/'walk-all.json');gr=read(a/'步行网络/Java/walk.json')
info=read(tmp/'trial75/check/accept.json')
studies={i[1]:i[0]for i in info['updates']};studies.update({i:'接岸' for i in [219,274,438,490,580,1646]})
studies.update({i[0]:i[1]for i in info['added']})
assert len(studies)==162
assert {k['id']for k,o in zip(h,old)if any(k.get(f)!=o.get(f) for f in ('status','name','xz','refs','note','basis'))}==set(studies).intersection(range(1,1980))
notes=getcsv(a/'建筑与地物索引.csv')[1:];refs=getcsv(a/'地物资料定位.csv')[1:]
atlas={int(q[0]):q for q in getcsv(a/'资料取用与卷页.csv')[1:]}
D=read(root/'data/relief60/dpm58.json')['items']
book=collections.defaultdict(list);plates=collections.defaultdict(list)
for item in read(d/'图证位置.json')['lenses']:book[item['near']].append(item['key'])
for item in read(d/'旧线位置.json')['lenses']:book[item['near']].append('旧线图证#'+item['key'])
for item in read(d/'回访位置.json')['lenses']:book[item['near']].append('园路回访#'+item['key'])
for item in read(d/'故宫对读索引.json')['plates']:plates[item['g']].append(item['hash'])
groups={};nearest={}
for n,r in enumerate(gr,1):
 guard()
 inds=[(k,i,*p)for k in r['routes']for i,p in enumerate(W[k-1]['paths'][0])]
 ar=np.array([q[2:]for q in inds],dtype='f8');index=cKDTree(ar)
 for g in r['station']:
    assert g not in groups
    groups[g]=n
    pt=np.array(h[g-1]['place'][:3],dtype='f8')
    dist,_=index.query(pt)
    spots=index.query_ball_point(pt,dist+1e-7)
    choose=lambda row:(min(row[1],W[row[0]-1]['steps']-row[1]),row[0],row[1])
    line,i,x,y,z=min((inds[m] for m in spots),key=choose)
    backward=i>W[line-1]['steps']/2
    run=2*line-(not backward);offset=i if not backward else W[line-1]['steps']-i
    assert W[line-1]['paths'][int(backward)][offset]==[x,y,z]
    assert abs(np.linalg.norm(pt-[x,y,z])-dist)<1e-7
    nearest[g]=[line,'回程'if backward else '去程',offset,x,y,z,round(dist,3),f'/function ywalk:go/{run}']
assert len(groups)==len(nearest)==1935
main=[['地物号','主景','地名','类别','在图状态','图证强度','本版变动','旧版证据','依据和推拟','资料条数','离线机位','故宫裁框','到访指令','到访X','脚高','到访Z','步行连通组','最近步线','方向','步序','邻近X','邻近Y','邻近Z','直线距离','从该线起点出发']]
hold=[['地物号','主景','地名','在图状态','图证强度','本版有无修订','阻碍与可证范围','引文数量','图档索引','已建相关地物号（正文明确提及）']]
byid=collections.defaultdict(list)
for row in refs:byid[int(row[0])].append(row)
parts=[['资料号','相对路径','文件页','故宫号','本页引用数','地物号','地名','图上状态','图证强度','本轮修订','图上主景','定位说明','同一地物的到访指令','该地物对照机位','该图该处故宫裁框','SHA-256']]
use=collections.Counter((row[3],row[4])for row in refs);cmds=set()
for i,v in enumerate(h,1):
 q=notes[i-1]
 assert int(q[0])==v['id']==i and q[3]==v['name'] and int(q[-1])==len(v['refs'])==len(byid[i])
 status='新增'if i>len(old)else'复核'if i in studies else '沿用'
 place=v.get('place')
 assert bool(place)==bool(q[9])==(i in groups)
 shots=' '.join(book[i]);ids=' '.join(plates[i])
 if place:
    assert (dst/'导览/地物'/f'{i:04}.webp').exists()
    cmds.add(q[9]);cmds.add(nearest[i][-1])
 main.append([i,q[2],q[3],q[4],q[5],q[6],status,old[i-1]['basis']if i<=len(old)else'',q[15],len(v['refs']),shots,ids,q[9],*q[10:13],groups.get(i,''),*nearest.get(i,['']*8)])
 if not place:
    assert v['status']in ('留白','异期')
    cross=sorted({int(u)for u in re.findall(r'G([0-9]{1,4})',v['note'])if int(u)in groups})
    hold.append([i,q[2],q[3],q[5],q[6],status,v['note'],len(v['refs']),' '.join(f'{s}/{p}'for s,p,_ in v['refs']),' '.join(map(str,cross))])
 for rec in byid[i]:
    no,pg=int(rec[3]),int(rec[4]or 0)
    ar=atlas[no]
    assert rec[5].replace('/','\\')==ar[2].replace('/','\\'),(rec,ar[:3])
    f=D.get(str(no));mark=f['source'] if f else ''
    match=' '.join(u for u in plates[i]if f and u==mark+'.'+str(f['fig'])+'.'+str(i))
    parts.append([no,ar[2],pg,mark,use[(rec[3],rec[4])],i,q[3],q[5],q[6],status,q[2],rec[6],q[9],shots,match,ar[-1]])
assert len(parts)==18262 and len(main)==1992 and len(hold)==57
with zipfile.ZipFile(dst/'圆明三园·Java 1.20.1.zip')as z:
 for cmd in cmds:
    fun=cmd.removeprefix('/function ')
    ns,k=fun.split(':')
    assert 'Yuanmingyuan_1860_v65/datapacks/three_gardens/data/'+ns+'/functions/'+k+'.mcfunction' in z.NameToInfo,cmd
main[1:]=sorted(main[1:],key=lambda q:('新增 复核 沿用'.split().index(q[6]),q[0]))
parts[1:]=sorted(parts[1:],key=lambda q:(q[0],q[2],q[5]))
hold[1:]=sorted(hold[1:],key=lambda q:(q[3]!='留白',q[0]))
sheet('建造与图证逐处对照',main);sheet('卷页与到访点明细',parts);sheet('异期与留白复核',hold)
stats=dict(records=len(h),direct=len({row[0]for row in parts[1:]}),objects=len(nearest),touch=sum(r[-2]==0 for r in nearest.values()),touched=len(studies),pages=len(use),commands=len(cmds),gap=sorted([(q[-2],i) for i,q in nearest.items()],reverse=True)[:12])
print('PASS',stats)
(j/'evidence65.json').write_text(json.dumps(stats,ensure_ascii=False),'utf8')
