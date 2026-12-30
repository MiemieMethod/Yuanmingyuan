"""装配 112 站、三种画面和图五十九的五组实测结果。"""
from paintstreet import work
from volume import *
from hillstreet import obj,digest,flush
import json,html,shutil
from PIL import Image
web=ROOT/'web'
dest=tmp/('guide'+n)
asset=dest/'画街'
asset.mkdir(exist_ok=True)
def read(p):return p.read_text('utf-8-sig')
def copy(p,q):
    check();q.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(p,q)
    assert digest(q.read_bytes())==digest(p.read_bytes())
def cropviews():
    r=obj(work/'report-zip.json')
    assert r==obj(work/'report.json') and r['scan']==digest((work/'street.json').read_bytes())
    assert 'PASS HillStreet ZIP' in read(tmp/('zipHill'+n+'.log'))
    for label in ['verifyFrames','zipFrames']:
        assert 'PASS Hillside 3 pictures 136 tiles facing=west 88 20 28' in read(tmp/(label+n+'.log'))
    scene=obj(work/'street.json')
    for i,image in enumerate(scene['images']):
        copy(CACHE/'tablets'/'画街'/image['file'],asset/('楼'+'一二三'[i]+'.png'))
    for f in ['图五十九.png','坡上楼.webp','画街全幅.webp','山村.webp']:copy(work/'study'/f,asset/f)
    tested=0;uncovered=0;occluded=0;spot=[];all_hash=set()
    # 比较相同镜头开关地图的实际色差。落在其他图格边缘的遮挡点允许邻域受画面影响。
    for i,s in enumerate(scene['shots']):
        imgs={};names=[]
        for group in ['day','dusk','wall']:
            p=work/group/('%03d.webp'%i)
            key=digest(p.read_bytes())
            assert key not in all_hash
            all_hash.add(key);names.append(key)
            copy(p,asset/group/p.name)
            with Image.open(p)as f:
                assert f.size==(1280,720) and f.format=='WEBP'
                imgs[group]=np.asarray(f.convert('RGB'))
        assert imgs['dusk'].mean()<imgs['day'].mean()
        diff=abs(imgs['day'].astype('i2')-imgs['wall']).sum(axis=2)
        on=[];off=[]
        for j,(x,y)in enumerate(s['xy']):
            if not (2<x<1278 and 2<y<718):continue
            x,y=int(x),int(y)
            d=int(diff[y-1:y+2,x-1:x+2].max())
            if s['unblocked'][136+j]=='1':on.append(d)
            else:off.append(d)
        assert len(on)>=22 and min(on)>0,(i,on)
        assert np.median(on)>70,(i,on)
        tested+=len(on)+len(off);uncovered+=sum(d>50 for d in on);occluded+=sum(d<50 for d in off)
        spot.append([i,len(on),len(off),sum(d>50 for d in on),sum(d<50 for d in off),int(np.median(on)),int(np.median(off))if off else None,names])
    flush(work/'逐帧对位.json',dict(frames=len(all_hash),tested=tested,on=uncovered,off=occluded,checks=spot))
    print('PASS Street Positions',len(all_hash),tested,uncovered,occluded,flush=True)
def build():
    ref=obj(work/'图五十九量距.json')
    body=read(web/'湖东线法画.html')
    for key,value in {'PLAN':html.escape(ref['plan']['href'],quote=True),'COPPER':html.escape(ref['copper']['href'],quote=True),
            'STREET':read(work/'street.json'),'CAL':json.dumps(ref['thresholds'],separators=(',',':')),'LOGIC':read(web/'street.js')}.items():
        token='__'+key+'__'
        assert body.count(token)==1
        body=body.replace(token,value)
    assert body.count('<script>')==body.count('</script>')==1
    (dest/'湖东线法画.html').write_text(body,'utf8')
    (work/'viewer-check.js').write_text(body.split('<script>')[1].split('</script>')[0],'utf8')
    p=dest/'三园漫游.html';h=read(p)
    if '湖东线法画.html'not in h:
        key='<a class="on-foot" href="三园步行.html">步行</a>'
        assert h.count(key)==1
        p.write_text(h.replace(key,key+' <a class="on-foot" href="湖东线法画.html">画街</a>'),'utf8')
    p=dest/'atlas.js';js=read(p)
    if 'function streetLink(' not in js:
        link="""function streetLink(n){
 if(+n!==83)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="湖东线法画.html"><span>画街</span><b>沿 111 步看山村，查原图和两排房测线</b><span>打开 ↗</span></a>'
}
"""
        key='function shipLink(n){'
        assert js.count(key)==1
        js=js.replace(key,link+key)
        for arg in ['q.parent','p.no']:
            old='$'+'{shipLink('+arg+')}'
            assert js.count(old)==1
            js=js.replace(old,'$'+'{streetLink('+arg+')}\n '+old)
        p.write_text(js,'utf8')
    assert js.count('$'+'{streetLink(')==2 and js.count('湖东线法画.html')==1
    print('PASS Street guide',len(body),obj(work/'report-zip.json')['scan'])
if __name__=='__main__':
    if 'html' not in sys.argv:cropviews()
    if 'frames' not in sys.argv:build()
