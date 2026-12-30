"""比较相邻正式版本的地物登记和卷页。保留完整原文，分开新增定位与同页改写。"""
from pathlib import Path
import re,io,sys,csv,hashlib,json,shutil
from collections import defaultdict,Counter
from edition import get,base,tmp,guard,sha
def main():
    n=int(sys.argv[1]);ver=n-10;prior=base/'output'/sys.argv[2]
    guard()
    assert n>=54 and prior.resolve()==prior and prior.parent==base/'output'
    dest=tmp/f'guide{n}'
    bulk=dest/'校订';bulk.mkdir(exist_ok=True)
    audit=tmp/f'audit{n}';old=tmp/f'audit{n-1}'
    q=dest/'舆图.js'
    atlas=json.loads(q.read_text('utf8').strip().removeprefix('window.GARDEN=').removesuffix(';'))
    works={str(i):o['title']for i,o in enumerate(atlas['works'])}
    ps={p['no']:p['name']for p in atlas['pts']}
    def listing(folder):
        a=get(folder/'register.json')
        assert all(o['id']==i+1 for i,o in enumerate(a))
        return {o['id']:o for o in a}
    a=listing(old);b=listing(audit)
    assert set(a)<=set(b) and all(a[i]['parent']==b[i]['parent']for i in a)
    renames={i:(a[i]['name'],b[i]['name'])for i in a if a[i]['name']!=b[i]['name']}
    assert renames==({668:('西岸重檐方亭','海岳开襟岛西三间')}if n==56 else {1615:('西垣横岗北三间','西垣横岗北垣脚路'),1669:('安澜园北水小屿','安澜园北水小屿石座')} if n==69 else{}),renames
    fields=('name','kind','status','note','refs','xz','basis')
    ref=set();upd=[];counts=Counter();csvs=io.StringIO()
    wr=csv.writer(csvs,lineterminator='\n')
    wr.writerow(['版本变化','地物号','主景','名称','资料号','文件页序','卷名','原定位','本版定位'])
    def pair(n,o):
        x=defaultdict(list);y=defaultdict(list)
        for d,p,t in o.get('refs',[]):x[d,p].append(t)
        for d,p,t in n['refs']:y[d,p].append(t)
        out=[]
        for d,p in sorted(set(x)|set(y)):
            old1=x[d,p].copy();new1=y[d,p].copy()
            for t in x[d,p]:
                if t in new1:
                    old1.remove(t);new1.remove(t)
            for j in range(max(len(old1),len(new1))):
                before=old1[j] if j<len(old1)else ''
                after=new1[j]if j<len(new1)else ''
                label='同页修订' if before and after else '撤下定位' if before else '同页增补' if x[d,p]else '新增定位'
                out.append([d,p,before,after,label])
                counts[label]+=1;ref.add(d)
                wr.writerow([label,n['id'],ps[n['parent']],n['name'],d,p,works[str(d)],before,after])
        return out
    archive={r.split('  ',1)[1]:r[:64]for r in (prior/'SHA256.txt').read_text('utf-8-sig').splitlines() if '  ' in r}
    proofs={}
    def verify(p):
        s=sha(p)
        if p.is_relative_to(prior):assert s==archive[p.relative_to(prior).as_posix()]
        return s
    def mark(p):
        proofs[p.relative_to(dest).as_posix()]=sha(p)
    def briefs(folder):
        with (folder/'资料取用与卷页.csv').open('r',encoding='utf-8-sig',newline='')as f:
            r=list(csv.reader(f))[1:]
            generation=int(n)-int(folder==old)
            limit=573 if generation<60 else 588 if generation<66 else 589 if generation<68 else 898 if generation<78 else 1441
            assert len(r)==limit and len(works)==1441
            assert [int(q[0])for q in r]==list(range(limit))
            return {int(q[0])for q in r if q[4]=='直接引证'}
    p0,p1=briefs(old),briefs(audit)
    rows=get(audit/'校订近景.json') if (audit/'校订近景.json').exists() else []
    near={}
    for o in rows:
        img=bulk/f"近看{o['id']}.webp"
        assert sha(img)==o['digest']and o['headClear']>=1.8
        near[o['id']]=dict(photo=img.relative_to(dest).as_posix(),cmd=o['cmd'],tip=o['trial']['check'],len=o['steps'])
        mark(img)
    for i,t in b.items():
        guard();o=a.get(i,{})
        changed=[f for f in fields if t.get(f)!=o.get(f)]
        if not changed:continue
        g=atlas['objects'][i-1];assert g['id']==i and g['refs']==t['refs']
        now='地物/'+g['photo'] if g.get('photo') else None
        before=None;same=False;equal=False
        if now:mark(dest/now)
        if o.get('place') and now:
            prev=prior/f'导览/地物/{i:04}.webp'
            q=verify(prev);same=t.get('place')==o['place'];equal=q==proofs[now]
            if not equal:
                name=bulk/f'前版{i:04}.webp'
                shutil.copyfile(prev,name)
                mark(name);assert sha(name)==q
                before=name.relative_to(dest).as_posix()
        upd.append(dict(id=i,title=t['name'],former=o.get('name') if i in renames else None,p=t['parent'],region=ps[t['parent']],kind=t['kind'],status=t['status'],basis=t['basis'],
                   new=i not in a,note=t['note'],old=o.get('note',''),changes=changed,links=pair(t,o),
                   near=near.get(i),cmd=g.get('cmd'),tp=g.get('tp'),pic=now,past=before,same=same,equal=equal))
    assert set(near)<=set(t['id']for t in upd)
    first=get(old/'walk-all.json');last=get(audit/'walk-all.json')
    assert len(last)>=len(first)
    trails=[]
    for i,t in enumerate(last):
        isnew=i>=len(first)
        assert t['no']==i+1
        if not isnew:
            assert first[i]['no']==t['no']
            if t['paths']==first[i]['paths']:continue
        trails.append(dict(no=t['no'],name=t['name'],ids=t['ids'],ends=t['ends'],steps=t['steps'],prior=None if isnew else first[i]['steps'],note=t['note']))
    oldcount=sum(len(t['refs'])for t in a.values())
    newcount=sum(len(t['refs'])for t in b.values())
    assert newcount-oldcount==counts['新增定位']+counts['同页增补']-counts['撤下定位']
    st=sum(u['new']for u in upd)
    file=bulk/'增订卷页.csv';file.write_text(csvs.getvalue(),encoding='utf-8-sig',newline='');mark(file)
    docs=sorted(ref|(p1-p0))
    info=dict(v=ver,items=sorted(upd,key=lambda u:(not u['new'],u['id'])),trails=trails,
          nNew=st,nOld=len(upd)-st,nPaths=len(last)-len(first),nRef=newcount-oldcount,counts=counts,
          oldBooks=len(p0),books=len(p1),addedBooks=sorted(p1-p0),titles={str(i):works[str(i)]for i in docs})
    dump=json.dumps(info,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c')
    html=(base/'web/ledger.html').read_text('utf8')
    assert html.count('__LEDGER__')==1
    page=dest/'本版校订.html'
    page.write_text(html.replace('__LEDGER__',dump),encoding='utf8',newline='\n')
    mark(page)
    report=dict(version=ver,before=ver-1,oldObjects=len(a),objects=len(b),updated=len(upd),new=st,paths=info['nPaths'],rerouted=len(trails)-info['nPaths'],extra=sorted(near),
                documents=[len(p0),len(p1)],addedBooks=sorted(p1-p0),oldRefs=oldcount,newRefs=newcount,counts=counts,hashes=proofs)
    (audit/'版次校订.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('PASS ledger',len(upd),st,len(trails),len(near),counts,len(proofs),sha(page))
if __name__=='__main__':main()
