"""第十六图两门回檐。以上版校核摘要锁定旧图，校点与摄影参数均不得重选。"""
import csv,math,json,hashlib,statistics
from pathlib import Path
from baroquebase import ROOT
archive=ROOT/'data/returns58/v47'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def get(f):return json.loads(f.read_text('utf-8-sig'))
def summary(v):
    return [round(t,3)for t in (statistics.median(v),statistics.mean(v),max(v))]
def compare(w,after,publish=None):
    sums=get(archive/'sums.json')
    assert len(sums)==19 and all(sha(archive/f)==h for f,(h,src)in sums.items())
    before=get(archive/'overlay.json')
    former=get(archive/'points.json')
    original=get(ROOT/'data/baroque57/points.json')
    assert len(before)==len(after)==2
    assert len(former)==36 and len(original)==40
    for i,(x,y) in enumerate(zip(former,original)):
        assert x[4:]==y[4:] and x[0]==y[0] and x[1]==y[1] and x[3]==y[3]
        if 10<=i<=15:assert .34< x[2]-y[2] <.409
        else:assert x==y
    name='第47至48版洋门对读.csv'
    table=[['方向','投影','序号','部位','统计范围','原图X','原图Y','47横差','47纵差','47距离','48横差','48纵差','48距离','距离减少','说明']]
    stats=[]
    for k,(old,new) in enumerate(zip(before,after)):
        assert old['rect']==new['rect'] and old['frame']==new['frame']
        a,b=old['points'],new['points']
        assert len(a)==36 and len(b)==40
        for j,(tag,title)in enumerate([('','平行'),('2','透视')]):
            o,n=(old,new) if not j else (old['perspective'],new['perspective'])
            for prop in ['width','height','angle','pitch','scale','focus','offset']+(['f','eye','horizon'] if j else []):
                assert n[prop]==o[prop],(prop,n[prop],o[prop])
            filename=o['key']+'.webp'
            assert o['sha']==sums[filename][0]
            o['key']='v47_'+o['key']
            if publish:publish(archive/filename,'细部/'+o['key']+'.webp',[o['width'],o['height']])
            typ='offset'+tag
            def distances(p,fr,to):return summary([q[typ]for q in p[fr:to]])
            obj=dict(side=k,kind=j,name=title,common=[distances(p,2,36)for p in [a,b]],tabs=[distances(p,10,16)for p in [a,b]],
                     end=distances(b,36,40),unchanged=0,closer=0,farther=0)
            for i,y in enumerate(b):
                origin=y['source']
                if i<36:
                    x=a[i]
                    assert x['source']==origin and x['label']==y['label']
                    delta=round(x[typ]-y[typ],3)
                    obj['closer' if delta>0 else 'farther' if delta<0 else 'unchanged']+=1
                    if not 10<=i<16:assert delta==0 and x['point']==y['point']
                else:delta=''
                def residual(p):
                    pt=p['project'+tag]
                    d=math.dist(pt,origin)
                    assert abs(d-p[typ])<.0018
                    return [round(pt[l]-origin[l],3)for l in (0,1)]+[p[typ]]
                group='取框'if i<2 else '正面垂片'if 10<=i<16 else '可见侧檐'if i>=36 else '共用'
                table.append(['东洋门'if k==0 else '西洋门',title,i+1,y['label'],group,*[origin[l]+old['rect'][l]for l in range(2)],
                              *(residual(x)if i<36 else ['','','']),*residual(y),delta,'前版无此侧饰'if i>=36 else ''])
            assert obj['tabs'][1][0]<obj['tabs'][0][0] and sum(obj[q] for q in ('closer','farther','unchanged'))==36
            stats.append(obj)
    assert len(table)==161
    with (w/name).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(table)
    report=dict(versions=[47,48],art=[200,19],common=34,layout=2,front=6,end=4,summaries=stats,columns=['中位','均值','最大'],rows=160,sha=sha(w/name))
    (w/'changes.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
    if publish:
        publish(w/name,name,None)
        publish(archive/'洋门量读.csv','第47版洋门量读.csv',None)
    return dict(before=before,results=report)
