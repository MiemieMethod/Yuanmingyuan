"""Produce a fully offline turntable from the same authenticated local function parameters."""
from pathlib import Path
from teacase import ROOT,CACHE,work,check,geom,hashrows,n
import shutil,json,re,hashlib,html
from urllib.parse import unquote,urlparse
guide=CACHE.parent/('guide'+n)
web=ROOT/'web'
check()
def read(p):return p.read_text('utf8')
def parsed(p):return json.loads(read(p))
g=parsed(work/'scene.json')
assert hashrows(g)==hashrows(geom())==parsed(work/'report.json')['hashes'][0]
assert 'PASS turntable 11 views 44 orientations' in read(CACHE.parent/('turn'+n+'.log'))
assert 'PASS Tea zip full='+str(len(g['pieces'])) in read(CACHE.parent/('zipTeaRead'+n+'.log'))
assert 'PASS Tea controls zip' in read(CACHE.parent/('zipTea'+n+'.log'))
url=parsed(CACHE.parent/('edition'+n)/'文献依据/cited.json')['152']['href']
assert url.startswith('file:///') and Path(unquote(urlparse(url).path[1:])).is_file()
body=read(web/'南山茶事.html').replace('__ENGINE__',read(web/'teamesh.js')).replace('__SCENE__',read(work/'scene.json')).replace('__PDF__',html.escape(url,quote=True))
assert '__SCENE__'not in body and body.count('</script>')==1
js=body.split('<script>')[1].split('</script>')[0]
(work/'check-turntable.js').write_text(js,'utf8')
shutil.copyfile(work/'茶案.png',guide/'茶案.png')
for path in re.findall(r'(?:href|src)="([^"]+)"',body):
    if path.startswith('file:///')or path.startswith('../校核资料/'):continue
    f=path.split('#')[0]
    assert (guide/f).is_file(),f
(guide/'南山茶事.html').write_text(body,'utf8')
book=guide/'三园漫游.html'
text=read(book)
key='<a class="on-foot" href="三园步行.html">步行</a>'
if '南山茶事.html'not in text:
    assert text.count(key)==1
    book.write_text(text.replace(key,key+' <a class="on-foot" href="南山茶事.html">茶具</a>'),'utf8')
f=guide/'atlas.js'
data=read(f)
key='function muralLink(n=0) {'
if 'function teaLink('not in data:
    assert data.count(key)==1
    new="""function teaLink(n){
 if(![71,152].includes(Number(n)))return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="南山茶事.html"><span>南山茶事</span><b>转看紫檀茶橱和竹炉</b><span>打开 ↗</span></a>'
}
"""
    data=data.replace(key,new+key)
if '${teaLink(' not in data:
    for anchor,key in (('${D.mural&&(q.id','q.parent'),('${D.mural&&[1,3,11','p.no')):
        assert data.count(anchor)==1
        data=data.replace(anchor,'${teaLink('+key+')}\n '+anchor)
    f.write_text(data,'utf8')
assert data.count('${teaLink(')==2
print('PASS tea guide',len(g['pieces']),len(g['groups']),'station',data.count('${teaLink('),len(body))
