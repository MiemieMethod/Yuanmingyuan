"""福海舟样。图源取自本机画册，嵌入版面内的两张量尺以同页 PDF 为准。"""
import html,json,hashlib,base64,shutil,sys,os
import pymupdf as fitz
from pathlib import Path
from urllib.parse import unquote,urlparse
from stage import ROOT,CACHE
from compose import check
n=CACHE.name.removeprefix('stage')
tmp=ROOT/'tmp'
out=tmp/('guide'+n)
dbg=tmp/('audit'+n)/'ship'
web=ROOT/'web'
def read(p):return p.read_text('utf-8-sig')
def obj(p):return json.loads(read(p))
check()
sources=obj(tmp/('edition'+n)/'文献依据/cited.json')
ship=obj(dbg/'viewer.json')
mesh=obj(dbg/'model-zip.json')
scene=read(dbg/'viewer.json')
report=obj(dbg/'report-zip.json')
assert hashlib.sha256(scene.encode()).hexdigest()==mesh['sceneSha256']
assert report==obj(dbg/'report.json') and report['sha256']==mesh['entityRegion']
assert report['displays']==mesh['displays']==ship['info']['displays']
assert mesh['baseCells']==ship['info']['baseCells']
assert 'PASS ship turntable 70' in read(tmp/('boatturn'+n+'.log'))
for key in ['zipShip','zipHull','zipFrames','verifyFrames']:
    msg=read(tmp/(key+n+'.log'))
    assert 'PASS' in msg
    if key.endswith('Frames'):assert ('Canopy displays=%s corners=%s'%(mesh['displays'],mesh['displays']*8)) in msg
def local(v):
    link=sources[str(v)]['href']
    path=Path(unquote(urlparse(link).path[1:]))
    assert link.startswith('file:///') and path.is_file()
    return path,html.escape(link,quote=True)
f,pdf=local(5)
other,pic=local(570)
with fitz.open(f)as doc:
    p=doc[278]
    assert abs(p.rect.width*2.1-1546.5)<1 and abs(p.rect.height*2.1-2243)<1
    def scan(y):
        rect=fitz.Rect(75,y,1500,y+345)/2.1
        pm=p.get_pixmap(matrix=fitz.Matrix(2.1,2.1),clip=rect,alpha=False)
        assert pm.width==1425 and pm.height==345,(pm.width,pm.height)
        return 'data:image/jpeg;base64,'+base64.b64encode(pm.tobytes('jpeg',jpg_quality=96)).decode()
    plan,side=scan(1430),scan(965)
    # 原版面与转台比例分开。锁定首尾和中段三个跨距。
    p0=p.get_pixmap(matrix=fitz.Matrix(2.1,2.1),colorspace=fitz.csGRAY)
    for x,y0,y1 in [(173,1514,1676),(1302,1525,1703),(758,1466,1727),(560,1506,1683)]:
        for y in (y0,y1):
            assert min(p0.pixel(x+t,y+j)[0] for t in range(-2,3)for j in range(-3,4))<94,(x,y)
body=read(web/'福海舟样.html')
for key,val in {'PLAN':plan,'SIDE':side,'ENGINE':read(web/'boatmesh.js'),'CONTROLS':read(web/'boatcontrols.js'),'SCENE':scene,'PDF':pdf,'PIC':pic}.items():
    token='__'+key+'__'
    assert body.count(token)==1
    body=body.replace(token,val)
assert body.count('</script>')==body.count('<script>')==1
assert len(body)<1800000
(out/'福海舟样.html').write_text(body,'utf8')
shutil.copyfile(dbg/'舟样.png',out/'福海舟样.png')
shutil.copyfile(dbg/'甲板.png',out/'揭篷看甲板.png')
shutil.copyfile(dbg/'侧面.png',out/'福海侧样.png')
(dbg/'viewer-check.js').write_text(body.split('<script>')[1].split('</script>')[0],'utf8')
main=out/'三园漫游.html'
txt=read(main)
key='<a class="on-foot" href="三园步行.html">步行</a>'
if '福海舟样.html'not in txt:
    assert txt.count(key)==1
    main.write_text(txt.replace(key,key+' <a class="on-foot" href="福海舟样.html">舟样</a>'),'utf8')
layout=out/'atlas.js'
js=read(layout)
if 'function shipLink(' not in js:
    key='function caseLink(n){'
    assert js.count(key)==1
    js=js.replace(key,"""function shipLink(n){
 if(+n!==57)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="福海舟样.html"><span>篷舟</span><b>转看三道浅拱，按首尾宽度量船图</b><span>打开 ↗</span></a>'
}
"""+key)
    for arg in ('q.parent','p.no'):
        old='$'+'{caseLink('+arg+')}'
        assert js.count(old)==1
        js=js.replace(old,'$'+'{shipLink('+arg+')}\n '+old)
assert js.count('$'+'{shipLink(')==2 and js.count('福海舟样.html')==1
layout.write_text(js,'utf8')
print('PASS boat guide',len(body),mesh['baseCells'],mesh['baseBoxes'],mesh['displays'],mesh['sceneSha256'])
