"""离线水钟对读，全部本地文件，无外链脚本。"""
from zodiacart import *
from PIL import Image
import shutil,base64
n=CACHE.name[5:]
audit=directory.parent
tmp=audit.parent
target=tmp/('guide'+n)
out=target/'海晏堂水钟'
def rd(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def art():
    check()
    out.mkdir(exist_ok=True,parents=True)
    facts=rd(directory/'features.json')
    fit=rd(directory/'fit.json')
    mesh=rd(directory/'mesh.json')
    show=rd(directory/'show-zip.json')
    assert show==rd(directory/'show.json') and rd(directory/'world.json')==rd(directory/'zip.json')
    assert len(mesh['packets'])==13
    for k,a in mesh['packets'].items():
        p=directory/('mesh-'+k+'.bin')
        assert p.stat().st_size==a['n']*a['stride']and a['sha']==sha(p)
        a['data']=base64.b64encode(p.read_bytes()).decode()
    views=rd(directory/'views.json')
    info=ROOT/'data/zodiac43'
    plates=rd(info/'plates.json')
    checks={}
    def take(src,name):
        dst=out/name
        dst.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(src,dst)
        assert sha(dst)==sha(src)
        with Image.open(dst)as im:
            w,h=im.size
            im.verify()
        checks[name]=[w,h,sha(dst)]
    for f in plates:take(info/(f[0]+'.webp'),'图/'+f[0]+'.webp')
    for key,*_ in views:
        for ext in ('','-dusk','-base'):
            name=key+ext+'.webp'
            take(directory/'sample'/name,'景/'+name)
    for i in range(12):
        for m in 'ahbp':
            name=m+str(i)+'.webp'
            take(directory/'sample'/name,'景/'+name)
    assert len(checks)==90 and len(plates)==18
    slots=[]
    for i,a in enumerate(animals):
        item={key:a[key]for key in ('name','branch','row','indexFromAxis','platePx','posture','hand','seat','measuredCm','refs')}
        key='N'if i%2 else'S'
        offset=[1790,2860] if i%2 else[4640,2850]
        w,h,_=checks['图/'+key+'.webp']
        marks={k:[p-t for p,t in zip(v,offset)]for k,v in item['platePx'].items()}
        item.update(plate=key,marks=marks)
        assert all(0<=x<w and 0<=y<h for x,y in marks.values()),item
        slots.append(item)
    way=rd(audit/'walk-all.json')[301].copy()
    forward,reverse=way.pop('paths')
    assert reverse==forward[::-1] and len(forward)==way['steps']+1
    way['points']=forward
    modelFiles=rd(directory/'zip.json')
    site=rd(audit/'register.json')
    places=[p for p in site if p['parent']==78 and p['status']in ('已建','概括')]
    payload=dict(facts=facts,fit=fit,mesh=mesh,show=show,views=views,plates=plates,slots=slots,assets=checks,way=way,world=modelFiles,places=places)
    (out/'数据.js').write_text('const haiData='+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+';\n','utf8')
    keep(directory/'assets.json',checks)
    print('PASS Haiyan evidence',len(checks),len(plates),len(mesh['packets']),len(places),sha(out/'数据.js'))
def assemble():
    check()
    assert (out/'数据.js').is_file()
    for file,key in [('zodiac.js','导览.js'),('zodiac-gl.js','立体.js'),('zodiac-soft.js','兼容.js')]:shutil.copyfile(ROOT/'web'/file,out/key)
    shutil.copyfile(ROOT/'web/zodiac.html',target/'海晏堂水钟.html')
    p=target/'三园漫游.html'
    page=p.read_text('utf8')
    if '海晏堂水钟.html' not in page:
        item='<a class="on-foot" href="三园戏台.html">三园戏台</a>'
        assert page.count(item)==1
        p.write_text(page.replace(item,item+' <a class="on-foot" href="海晏堂水钟.html">海晏堂水钟</a>'),'utf8')
    p=target/'atlas.js'
    js=p.read_text('utf8')
    if 'function seaClock(n)'not in js:
        patch="""function seaClock(n){
 if(+n!==78)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="海晏堂水钟.html#seat/7"><span>海晏堂水钟</span><b>转看十二座像，对读铜版，试演时辰轮喷</b><span>入池畔 ↗</span></a>'
}
"""
        key='function playhouseLink(n){'
        assert js.count(key)==1
        js=js.replace(key,patch+key)
        for arg in ['q.parent','p.no']:
            old='$'+'{playhouseLink('+arg+')}'
            assert js.count(old)==1
            js=js.replace(old,'$'+'{seaClock('+arg+')}\n '+old)
        p.write_text(js,'utf8')
    assert js.count('$'+'{seaClock(')==2
    print('PASS Haiyan guide',sha(out/'数据.js'),sha(out/'导览.js'))
if __name__=='__main__':
    if '--code'not in sys.argv:art()
    if '--art'not in sys.argv:assemble()
