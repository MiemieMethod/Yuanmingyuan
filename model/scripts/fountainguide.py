"""把谐奇趣各次截面、两组对照和成品回读构件放在一个离线文件夹。"""
from fountainbase import ROOT, CACHE, work, save, check
import shutil,json,hashlib
from PIL import Image
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def emit():
    check()
    dest=ROOT/'tmp'/('guide'+CACHE.name.removeprefix('stage'))
    assert dest.is_dir() and (dest/'三园漫游.html').is_file()
    ds=dest/'谐奇趣'
    ds.mkdir(exist_ok=True)
    defs={}
    def cp(src,dst,res=None):
        assert src.is_file(),src
        dst.parent.mkdir(exist_ok=True)
        a=sha(src)
        if not dst.exists() or sha(dst)!=a:shutil.copyfile(src,dst)
        assert sha(dst)==a
        if res:
            with Image.open(dst)as img:
                assert img.size==tuple(res),(dst,img.size,res)
                img.load()
        defs[str(dst.relative_to(dest)).replace('\\','/')]=a
        return a
    def obj(name):
        return json.loads((work/(name+'.json')).read_text('utf-8-sig'))
    for src,name in [('basin.css','水院.css'),('basin.js','两池.js'),('basin-gl.js','光影.js'),('basin-soft.js','投影.js')]:
        cp(ROOT/'web'/src,ds/name)
    data=dict(scene=obj('scene'),refs=obj('sources'),align=obj('align'),frames=obj('frames'),trail=obj('trail'))
    refs=data['refs']
    assert len(refs)==len({o['key'] for o in refs})==13
    assert [a['key']for a in data['align']]==['detail','far','bowl']
    assert len(data['align'][2]['points'])==14
    assert len(data['frames'])==22
    assert sum(t['actual']for t in data['frames'])==12
    assert {t['cmd']for t in data['frames']}=={t['key']for t in data['frames']if t['actual']}
    for r in refs:
        fname=r['key']+'.webp'
        assert cp(work/'plates'/fname,ds/'图证'/fname,r['sizes'])==r['web']
    for a in data['align']:
        wh=[a['w'],a['h']]
        assert wh==next(r for r in refs if r['key']==a['key'])['sizes']
        fname=a['key']+'-model.webp'
        cp(work/'plates'/fname,ds/'图证'/fname,wh)
    for f in data['frames']:
        check()
        stub=f['key']
        for mode in ['plain','java','eve']:
            fname=stub+'-'+mode+'.webp'
            cp(work/'album'/fname,ds/'图册'/fname,[1680,1050])
        with Image.open(work/'album'/(stub+'-java.webp'))as im:
            tiny=ds/'图册'/(stub+'-tiny.webp')
            im.resize((256,160),Image.Resampling.LANCZOS).save(tiny,'WEBP',quality=87)
        defs['谐奇趣/图册/'+tiny.name]=sha(tiny)
    trail=data['trail']
    assert trail['grid']==[3446,622,109,188] and trail['points']==556
    assert [r['steps'] for r in trail['routes']]==[322,234]
    for i in [0,82,72]:
        fname='plan'+str(i)+'.webp'
        cp(work/'trail'/fname,ds/'路线'/fname,(1308,2256))
    rev=0
    for r in trail['routes']:
        assert len(r['path'])==r['steps']+1
        assert r['look'][0]['i']==0 and r['look'][-1]['i']==r['steps']
        for c in r['look']:
            x,y,z=r['path'][c['i']]
            assert max(abs(a-b)for a,b in zip([x+.5,y+1.62,z+.5],c['eye']))<.001
            for k in ['key','reverse']:
                if not c.get(k):continue
                fname=c[k]+'.webp'
                cp(work/'trail'/fname,ds/'路线'/fname,[914,572])
                if k=='reverse':rev+=1
    assert rev in (0,44)
    body='window.basinData='+json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n'
    (ds/'回读.js').write_text(body,encoding='utf8')
    defs['谐奇趣/回读.js']=sha(ds/'回读.js')
    cp(ROOT/'web/basin.html',dest/'谐奇趣.html')
    assert len(defs)==157+rev,len(defs)
    save(work/'guide.json',dict(hashes=defs,views=22,actual=12,papers=13,photos=66,plans=3,walk=44,reverse=rev,bytes=sum((dest/f).stat().st_size for f in defs)))
    print('PASS Xieqiqu offline guide',len(defs),len(body),'bytes in script',rev,'reverse')
if __name__=='__main__':emit()
