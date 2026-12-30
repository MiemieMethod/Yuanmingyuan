"""Translate proof from the final zipped bookcases into an offline walking guide."""
from volume import *
from PIL import Image
import json,shutil
source=audit/'books'
p=tmp/('guide'+n)
dest=p/'书楼'
dest.mkdir(parents=True,exist_ok=True)
def f(path):return json.loads(path.read_text('utf8'))
def asset(path,size):
    check()
    with Image.open(path)as pic:
        assert pic.size==size,(path,pic.size)
        pic.verify()
    shutil.copyfile(path,dest/path.name)
actual=f(source/'zip.json')
assert actual==f(source/'readback.json')
boxes=f(CACHE/'tablets/四部归架.json')
assert actual['shaMaps']==boxes['sha'] and actual['fullPanels']==32
data=[]
paths=f(source/'paths.json');levels=f(source/'treads.json')
for i,(s,t,path) in enumerate(zip(boxes['images'],actual['poses'],paths)):
    assert s['no']==t['no']==i+1 and path[-1]==t['pose'][:3] and t['steps']==len(path)-1
    row={k:s[k] for k in ('no','dept','serial','name','front','back','boxes','file','first')}
    row.update(t)
    row['path']=path;row['levels']=levels[i]
    data.append(row)
    asset(CACHE/'tablets/霞蔚楼'/s['file'],(384,640))
    asset(source/('近看%02d.webp'%(i+1)),(928,928))
for y in (70,78):asset(source/('平面%d.webp'%y),(1216,1216))
assert len(data)==32 and len(list(dest.glob('*')))==66
page=(ROOT/'web/四部归架.html').read_text('utf8')
assert page.count('@@DATA@@')==1
page=page.replace('@@DATA@@',json.dumps(data,ensure_ascii=False,separators=(',',':')))
(p/'四部归架.html').write_text(page,'utf8')
layout=p/'atlas.js'
if layout.exists():
    doc=layout.read_text('utf8')
    key='function wheelLink(n){'
    if 'function caseLink(' not in doc:
        assert doc.count(key)==1
        doc=doc.replace(key,"""function caseLink(n){
 if(+n!==66)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="四部归架.html"><span>霞蔚楼</span><b>沿两层转角楼找三十二座书架</b><span>打开 ↗</span></a>'
}
"""+key)
    if doc.count('$'+'{caseLink(')==0:
        for arg in ['q.parent','p.no']:
            name='$'+'{wheelLink('+arg+')}'
            assert doc.count(name)==1
            doc=doc.replace(name,'$'+'{caseLink('+arg+')}\n '+name)
    assert doc.count('$'+'{caseLink(')==2
    layout.write_text(doc,'utf8')
print('PASS bookshelf guide',len(data),'panels',len(page),'characters',flush=True)
