"""组装离线五亭与一阁。模型几何源自本版游戏 ZIP，图片和图证共享原页编号。"""
import json,base64,hashlib,shutil
from bamboogold import work,CACHE,ROOT,check,nameset
def read(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
    check()
    target=CACHE.parent/('guide'+CACHE.name[5:])
    out=target/'五竹亭'
    out.mkdir(exist_ok=True)
    for key in ['景','据']:(out/key).mkdir(exist_ok=True)
    views=read(work/'views.json')
    papers=read(work/'paper.json')
    book=read(work/'stops-zip.json');stops=book['stops']
    assert len(stops)==18 and len(papers)==18 and len(views)==28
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
    assert images==68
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
    data=dict(fit=read(ROOT/'data/bamboo41.json'),rooms=rooms,views=views,papers=papers,layers=nameset,stops=stops,paths=paths,checks=checks)
    (out/'底本.js').write_text('const bambooDoc='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n','utf8')
    for t,f in [('bamboo-gl.js','立体.js'),('bamboo-tour.js','导览.js')]:shutil.copyfile(ROOT/'web'/t,out/f)
    shutil.copyfile(ROOT/'web/bamboo.html',target/'五竹亭.html')
    p=target/'三园漫游.html'
    page=p.read_text('utf8')
    if '五竹亭.html'not in page:
        k='<a class="on-foot" href="四华表.html">四华表</a>'
        assert page.count(k)==1
        p.write_text(page.replace(k,k+' <a class="on-foot" href="五竹亭.html">五竹亭</a>'),'utf8')
    p=target/'atlas.js';js=p.read_text('utf8')
    if 'function wuzhuLink(n)'not in js:
        patch="""function wuzhuLink(n){
 if(![65,77].includes(+n))return '';
 let h=+n===77;
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="五竹亭.html'+(h?'#fit':'#model/tower')+'"><span>'+(h?'五竹亭':'海岳开襟')+'</span><b>'+(h?'看铜版与五座重檐亭':'剖看主阁三层与半月台')+'</b><span>打开 ↗</span></a>'
}
"""
        key='function anyouLink(n){'
        assert js.count(key)==1;js=js.replace(key,patch+key)
        for arg in ['q.parent','p.no']:
            old='$'+'{anyouLink('+arg+')}'
            assert js.count(old)==1
            js=js.replace(old,'$'+'{wuzhuLink('+arg+')}\n '+old)
        p.write_text(js,'utf8')
    assert js.count('$'+'{wuzhuLink(')==2 and js.count('五竹亭.html')==1
    print('PASS Wuzhu guide',len(rooms),len(papers),len(paths),len(views),images,len(stops),sha(out/'底本.js'))
if __name__=='__main__':run()
