"""用交付存档、图版复核数据与同机位照片生成可离线浏览的兰亭专页。"""
from lanplate import work,ROOT,CACHE,sha,check,save
import base64,json,shutil
from PIL import Image
from volume import folder
def main():
    check()
    dest=ROOT/'tmp'/('guide'+CACHE.name[5:])
    home=dest/'兰亭'
    home.mkdir(parents=True,exist_ok=True)
    (home/'图册').mkdir(exist_ok=True)
    def rd(k):return json.loads((work/(k+'.json')).read_text('utf8'))
    def encode(k):return base64.b64encode((work/k).read_bytes()).decode('ascii')
    def raster(k):return 'data:image/png;base64,'+encode(k+'-read.png')
    rows=json.loads((work.parent/'walk-all.json').read_text('utf8'))
    walks=[rows[n-1]for n in (443,92)]
    plans=rd('plans')
    labels=[[[0,'东汊廊上'],[19,'绕水头'],[49,'溪西'],[68,'石洞'],[75,'屏背'],[82,'东侧半阶'],[85,'石床前'],[94,'第一板'],[97,'南沿板'],[104,'下阶'],[125,'亭前路']],
            [[0,'亭前路'],[11,'第一桥'],[27,'土埂'],[54,'折南'],[66,'第二桥'],[100,'院外'],[134,'西夹径'],[144,'西厢明间'],[160,'院心'],[167,'南房阶前']]]
    assert walks[0]['paths'][0][-1]==walks[1]['paths'][0][0]==[1716,69,1326]
    for t,steps,(x,z,w,h),nm in zip(walks,[125,167],plans,labels):
        check()
        path=t['paths'][0];assert t['paths'][1]==path[::-1] and t['steps']==len(path)-1==steps==nm[-1][0]
        assert all(x<=u<x+w and z<=v<z+h for u,y,v in path)
        assert len(set(tuple(j)for j in path))==len(path)
        assert all(not p for p in t['jumps'])
    review=rd('register-section')
    anim=rd('anim')
    assert len(review['distances'])==46 and review['outside']==0 and max(review['distances'])<.54
    assert rd('mapszip')==rd('maps') and rd('playzip')==rd('play')
    assert rd('mesh')['sha']==sha((work/'site.bin').read_bytes()) and rd('mesh')['motion']==sha((work/'poses.bin').read_bytes())
    assert rd('mapszip')['maps']==rd('stela')['sha']
    for face in ('north','south'):
        assert Image.open(work/(face+'-read.png')).tobytes()==Image.open(work/(face+'-map.png')).tobytes()
    d=dict(data=anim,sites=rd('stations'),mesh=rd('mesh'),fit=review,poses=encode('poses.bin'),blocks=encode('site.bin'),
           south=raster('south'),north=raster('north'),walks=walks,plans=plans,yard=rd('yard'),risers=rd('risers')['paths'],labels=labels,album=rd('album'),takes=rd('takes'))
    assert len(d['album'])==22 and len(d['sites'])==14
    assert len(anim['rows'])==247 and len(anim['parts'])==63
    cmds=set()
    def need(cmd):
        assert cmd.startswith('/function ')
        ns,k=cmd.split()[1].split(':')
        p=folder/('datapacks/three_gardens/data/'+ns+'/functions/'+k+'.mcfunction')
        assert p.is_file(),p
        cmds.add(cmd)
    for t in d['sites']:need('/function ylan:at/'+t['key'])
    for t in d['album']:
        need(t['cmd'])
        for variant in ['day','block','eve','tiny']:
            file=t['key']+'-'+variant+'.webp'
            src=work/'album'/file
            assert Image.open(src).size==((300,200) if variant=='tiny' else (1650,1100))
            shutil.copyfile(src,home/'图册'/file)
    for j in ['ymy:lan','ylan:play','ylan:stop','ywalk:go/885','ywalk:go/886','ywalk:go/183','ywalk:go/184']:need('/function '+j)
    for t in d['takes'].values():need('/function ylan:'+t['cmd'])
    for j,(x,z,w,h)in enumerate(plans):
        file=f'walk{j}.webp'
        assert Image.open(work/file).size==(w*15,h*15)
        shutil.copyfile(work/file,home/file)
    for p in d['yard']['plates']:
        img=work/p['image'];assert sha(img.read_bytes())==p['sha']
        shutil.copyfile(img,home/p['image'])
    for t in rd('plates'):
        file=t['key']+'.webp'
        assert sha((work/file).read_bytes())==t['webp']
        shutil.copyfile(work/file,home/file)
    (home/'存档.js').write_text('window.lanData='+json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n','utf8')
    mainfile=dest/'兰亭.html'
    for f,g in [('lan.html',mainfile),('lan.js',home/'兰亭.js'),('lan-gl.js',home/'剖面.js'),('lan.css',home/'曲水.css')]:
        shutil.copyfile(ROOT/'web'/f,g)
    entries={p.relative_to(dest).as_posix():sha(p.read_bytes())for p in [mainfile,*sorted(home.rglob('*'))]if p.is_file()}
    assert len(entries)==105,len(entries)
    save(work/'assets.json',entries)
    print('PASS Lanting guide',len(entries),len(cmds),len(walks),sum(t['steps']for t in walks),entries['兰亭/存档.js'])
if __name__=='__main__':main()
