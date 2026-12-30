"""组装离线石作展册。模型几何源自本版游戏 ZIP，图片和图证共享原页编号。"""
import json,base64,hashlib,shutil
from pillars import work,CACHE,ROOT,check,nameset
def read(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
    check()
    target=CACHE.parent/('guide'+CACHE.name[5:])
    out=target/'四华表'
    out.mkdir(exist_ok=True)
    for key in ['景','据']:(out/key).mkdir(exist_ok=True)
    views=read(work/'views.json')
    papers=read(work/'paper.json')
    book=read(work/'stops-zip.json');stops=book['stops']
    assert len(stops)==14 and len(papers)==15 and len(views)==24
    walks=read(work.parent/'walk-all.json')
    rooms=read(work/'rooms.json')
    assert len(rooms)==9
    checks={}
    for key,row in rooms.items():
        p=work/(key+'.bin')
        assert row['digest']==sha(p) and p.stat().st_size==row['n']*24
        row['data']=base64.b64encode(p.read_bytes()).decode('ascii')
    names={v['key']for v in views}
    images=0
    for v in views:
        for t in v['variants']:
            k=v['key']+'-'+t+'.webp';f=work/'scene'/k
            shutil.copyfile(f,out/'景'/k)
            checks['景/'+k]=sha(f)
            images+=1
    assert images==60
    for q in papers:
        assert q['pair']in names
        f=work/'paper'/q['file']
        assert sha(f)==q['sha256']
        shutil.copyfile(f,out/'据'/q['file'])
        checks['据/'+q['file']]=sha(f)
    paths=[]
    for num,_ in book['walks']:
        r=walks[num-1].copy()
        assert r['no']==num
        a,b=r.pop('paths');assert a==b[::-1] and len(a)==r['steps']+1
        paths.append(dict(r,pts=a))
    for i,p in enumerate(stops):
        assert walks[p['route']-1]['paths'][0][p['step']]==p['feet']
        assert 's'+str(i+1)in names
    data=dict(rooms=rooms,views=views,papers=papers,layers=nameset,stops=stops,paths=paths,checks=checks)
    (out/'底本.js').write_text('const columnDoc='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n','utf8')
    for t,f in [('column-gl.js','立体.js'),('column-tour.js','导览.js')]:shutil.copyfile(ROOT/'web'/t,out/f)
    shutil.copyfile(ROOT/'web/column.html',target/'四华表.html')
    p=target/'三园漫游.html'
    page=p.read_text('utf8')
    if '四华表.html'not in page:
        key='<a class="on-foot" href="万花阵.html">万花阵</a>'
        assert page.count(key)==1
        p.write_text(page.replace(key,key+' <a class="on-foot" href="四华表.html">四华表</a>'),'utf8')
    p=target/'atlas.js';js=p.read_text('utf8')
    if 'function anyouLink(n)'not in js:
        link="""function anyouLink(n){
 if(+n!==34)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="四华表.html"><span>安佑宫</span><b>细看四华表，穿行双碑亭</b><span>打开 ↗</span></a>'
}
"""
        key='function mazeLink(n){'
        assert js.count(key)==1;js=js.replace(key,link+key)
        for arg in ['q.parent','p.no']:
            old='$'+'{mazeLink('+arg+')}'
            assert js.count(old)==1
            js=js.replace(old,'$'+'{anyouLink('+arg+')}\n '+old)
        p.write_text(js,'utf8')
    assert js.count('$'+'{anyouLink(')==2 and js.count('四华表.html')==1
    print('PASS Anyou guide',len(rooms),len(papers),len(paths),len(views),images,len(stops),sha(out/'底本.js'))
if __name__=='__main__':run()
