"""大水法图证、同景对照、鹿犬池水束与双向脚位。"""
from huntbase import ROOT, CACHE, work, reference, save, check
import shutil,json,hashlib
from PIL import Image
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def emit():
    check()
    dest=ROOT/'tmp'/('guide'+CACHE.name.removeprefix('stage'))
    assert dest.is_dir() and (dest/'三园漫游.html').is_file()
    ds=dest/'大水法'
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
    for src,name in [('hunt.css','池岸.css'),('hunt.js','鹿犬.js'),('basin-gl.js','光影.js'),('basin-soft.js','投影.js')]:
        cp(ROOT/'web'/src,ds/name)
    data=dict(scene=obj('scene'),refs=obj('sources'),plan=json.loads((reference/'plan.json').read_text('utf8')),reg=obj('registration'),ctrl=obj('program'),frames=obj('frames'),trail=obj('trail'))
    refs=data['refs']
    assert len(refs)==len({o['key'] for o in refs})==15
    assert data['ctrl']==obj('programzip') and obj('world')==obj('zip')
    assert len(data['frames'])==24 and sum(f['actual']for f in data['frames'])==15
    assert {t['cmd']for t in data['frames']}=={t['key']for t in data['frames']if t['actual']}
    assert [f['eye']for f in data['frames'][:15]]==[t['eye']for t in data['ctrl']['stations']]
    assert [f['aim']for f in data['frames'][:15]]==[t['aim']for t in data['ctrl']['stations']]
    assert len(data['reg']['rows'])==13 and len(data['scene']['water'])==1855
    for r in refs:
        fname=r['key']+'.webp'
        assert cp(work/'plates'/fname,ds/'图证'/fname,r['sizes'])==r['web']
    for f in data['frames']:
        check()
        stub=f['key']
        for mode in ['plain','java','eve']:
            fname=stub+'-'+mode+'.webp'
            cp(work/'album'/fname,ds/'图册'/fname,[1680,1050])
        with Image.open(work/'album'/(stub+'-java.webp'))as im:
            tiny=ds/'图册'/(stub+'-tiny.webp')
            im.resize((256,160),Image.Resampling.LANCZOS).save(tiny,'WEBP',quality=87)
        defs['大水法/图册/'+tiny.name]=sha(tiny)
    trail=data['trail']
    assert trail['grid']==[4116,596,181,73] and trail['points']==392
    assert [r['steps'] for r in trail['routes']]==[188,302]
    cp(work/'trail/plan.webp',ds/'路线/plan.webp',(2172,876))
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
                cp(work/'trail'/fname,ds/'路线'/fname,[944,590])
                if k=='reverse':rev+=1
    assert rev==51
    body='window.huntData='+json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n'
    (ds/'回读.js').write_text(body,encoding='utf8')
    defs['大水法/回读.js']=sha(ds/'回读.js')
    cp(ROOT/'web/hunt.html',dest/'大水法.html')
    assert len(defs)==169+rev,len(defs)
    save(work/'guide.json',dict(hashes=defs,views=24,actual=15,papers=15,photos=72,plans=1,walk=51,reverse=rev,bytes=sum((dest/f).stat().st_size for f in defs)))
    print('PASS Dashuifa offline guide',len(defs),len(body),'bytes in script',rev,'reverse')
if __name__=='__main__':emit()
