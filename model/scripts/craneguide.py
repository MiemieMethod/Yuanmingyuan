"""双鹤斋图档、额面与步行同页浏览。所有图像均从正式模型、档案或成品存档取得。"""
from crane import *
import shutil
web=ROOT/'web'
dest=tmp/('guide'+n)
asset=dest/'双鹤斋'
asset.mkdir(exist_ok=True)
def build():
    report=obj(work/'zip.json')
    assert report==obj(work/'world.json') and report['pixels']==573440
    data=obj(work/'图97拟合.json')
    data['refs']=obj(work/'卷页.json')
    data['plates']=report['plates']
    data['caves']=report['caves']
    data['register']=spec['register']
    tracks=obj(audit/'walk-all.json')
    data['routes']=[tracks[i-1]for i in [110,142,143,153,154,155]]
    data['stops']=obj(work/'views.json')
    assert len(data['stops'])==25
    assert all(t['steps']==len(t['paths'][0])-1 and t['paths'][0]==t['paths'][1][::-1] and not any(t['jumps'])for t in data['routes'])
    for t in data['routes']:
        assert t['steps']=={110:443,142:219,143:176,153:86,154:67,155:33}[t['no']]
        del t['paths'][1]
    for cav in data['caves']:
        for q in cav:assert data['routes'][0]['paths'][0][q['step']]==q['p']
    for title,index in [('东洞腹',0),('西洞腹',1)]:
        entry,=[q for q in data['stops'] if q['name']==title]
        assert entry['step']in {q['step']for q in data['caves'][index]}
    hashes={}
    def take(file,size):
        check()
        p=photos/file
        with Image.open(p)as f:
            f.load();assert f.size==size,(file,f.size)
            mean=np.asarray(f.convert('RGB')).mean()
        h=sha(p.read_bytes())
        assert h not in hashes.values(),file
        hashes[file]=h
        shutil.copyfile(p,asset/file)
        assert sha((asset/file).read_bytes())==h
        return mean
    for k in ('前','今'):
        take('北山'+k+'.webp',(2224,1024))
        take('池岸'+k+'.webp',(1856,1024))
    take('全园.webp',(1520,2080))
    take('样1702.webp',(1562,2532))
    take('油作.png',(624,1030))
    for t in data['plates']:
        h=str(t['no'])
        take(h+'额.png',(640,128))
        assert take(h+'日.webp',(1536,864))>take(h+'暮.webp',(1536,864))
    for p in data['stops']:
        assert tracks[p['route']-1]['paths'][0][p['step']]==p['feet']
        take(p['name']+'.webp',(1440,810))
    assert len(hashes)==53
    dump(work/'画面校验.json',hashes)
    body=read(web/'双鹤斋七额.html')
    for key,value in {'CRANE':json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'),'LOGIC':read(web/'crane.js')}.items():
        assert body.count('__'+key+'__')==1
        body=body.replace('__'+key+'__',value)
    (dest/'双鹤斋七额.html').write_text(body,'utf8')
    (work/'viewer-check.js').write_text(body.split('<script>')[1].split('</script>')[0],'utf8')
    p=dest/'三园漫游.html';h=read(p)
    if '双鹤斋七额.html'not in h:
        key='<a class="on-foot" href="三园步行.html">步行</a>'
        assert h.count(key)==1
        p.write_text(h.replace(key,key+' <a class="on-foot" href="双鹤斋七额.html">七额</a>'),'utf8')
    p=dest/'atlas.js';js=read(p)
    if 'function craneLink('not in js:
        link="""function craneLink(n){
 if(+n!==42)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="双鹤斋七额.html"><span>双鹤斋</span><b>读七额、穿双洞，核图九十七的亭址</b><span>打开 ↗</span></a>'
}
"""
        key='function streetLink(n){'
        assert js.count(key)==1
        js=js.replace(key,link+key)
        for arg in ['q.parent','p.no']:
            old='$'+'{streetLink('+arg+')}'
            assert js.count(old)==1
            js=js.replace(old,'$'+'{craneLink('+arg+')}\n '+old)
        p.write_text(js,'utf8')
    assert js.count('$'+'{craneLink(')==2 and js.count('双鹤斋七额.html')==1
    print('PASS crane guide',len(hashes),len(body),len(data['stops']),sum(t['steps']for t in data['routes']))
if __name__=='__main__':build()
