"""第58、59版的徒步连通分组变化。只比较地物站位直通性，保留乘船点和需另行研究的边界。"""
from pathlib import Path
import json,csv,hashlib
from collections import Counter
from stage import CACHE
from compose import check
tmp=CACHE.parent
read=lambda name:json.loads(name.read_bytes())
assert CACHE==tmp/'stage69'
a=tmp/'audit69'
q=a/'三园夹道与方外观水口'
houses=read(a/'register.json')
def groups(j):
    path=tmp/f'audit{j}/步行网络/Java'
    g=read(path/'walk.json')
    m={i:k for k,t in enumerate(g)for i in t['station']}
    assert len(m)==sum(len(t['station'])for t in g)==read(path/'统计.json')['stations']
    return g,m
a0,b0=groups(68);a1,b1=groups(69)
assert b0.keys()<=b1.keys()
r=[]
for i,j in b1.items():
    check()
    before=b0.get(i)
    if j==0 and before==0:continue
    if before is None:reason='新增并入主网' if not j else '新增独立站位'
    elif j==0:reason='接回主网'
    elif before==0:reason='与主网分开'
    else:reason='两版均单独成组'
    st=houses[i-1]
    g=a1[j]
    r.append([i,st['name'],st['kind'],reason,('' if before is None else before+1),j+1,len(g['station']),len(g['routes']),*st['place'][:3],f'/function ymy:geo/g{i:04}'])
report=dict(status=Counter(t[3]for t in r),main=[len(a0[0]['station']),len(a1[0]['station'])],separate=[len(b0)-len(a0[0]['station']),len(b1)-len(a1[0]['station'])])
assert report['main']==[1575,1698] and report['separate']==[42,32] and report['status']['与主网分开']==0 and report['status']['接回主网']==10
assert set(b1).difference(b0)=={457,*range(1676,1788)}
assert sorted(i for i in b0 if b0[i]!=0 and not b1[i])==[459,460,461,462,463,468,1312,1542,1543,1639]
assert report['status']['新增独立站位']==0
q.mkdir(exist_ok=True)
with (q/'站位分组变化.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('地物编号 名称 类别 与大宫门连通情况 第58版组号 第59版组号 本组站位数 本组步线数 X Y Z 定位指令'.split())
    w.writerows(sorted(r,key=lambda t:(t[5],t[0])))
report['csv']=hashlib.sha256((q/'站位分组变化.csv').read_bytes()).hexdigest()
(q/'站位分组变化.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print('PASS stations',len(r),report)
