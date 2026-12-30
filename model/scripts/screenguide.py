"""从交付存档和原始资料编制可离线浏览的观水法专题。"""
from screenbase import ROOT,CACHE,work,save,check,model
from PIL import Image
import shutil,json,base64,hashlib,struct,collections,math
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def glsl(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    rep('uniform float flow;','uniform float flow,unfold;uniform int units;')
    rep('bool hidden=((mask', '''int grp=int(phase+.5);
  if(grp<=4)c.x+=(phase-2.)*unfold;
  bool hidden=((units>>grp)&1)==0 || ((mask''')
    rep("g.uniform1f(loc('flow'),state.flow);","g.uniform1f(loc('flow'),state.flow);g.uniform1f(loc('unfold'),state.unfold);g.uniform1i(loc('units'),state.units);")
    rep('level>=13&&level<=21','level>=15&&level<=18')
    rep('level==28','level==15')
    rep('key,mask,maxY,light,state.centerY','key,mask,maxY,light,state.units,state.unfold,state.centerY')
    return s
def soft(s):
    s=s.replace('let p=e.p,shift=0;', '''if(!(state.units&(1<<e.phase)))return;
   let p=e.p,shift=0;
   if(e.phase<5&&state.unfold)p=[e.p[0]+(e.phase-2)*state.unfold,e.p[1],e.p[2]];''')
    s=s.replace('state.lit,state.light].join','state.lit,state.light,state.units,state.unfold].join')
    assert 'state.units&(1<<e.phase)'in s and 'state.unfold].join'in s
    return s
def load_mesh(d):
    body=(work/'arch.bin').read_bytes()
    assert len(body)==48*d['n']and hashlib.sha256(body).hexdigest()==d['sha']
    anchors=collections.Counter();layers=collections.Counter()
    for j,row in enumerate(struct.iter_unpack('<10f4Bf',body)):
        g,k=row[-2],row[-1]
        assert all(math.isfinite(c)for c in row)and k==int(k)
        layers[g]+=1;anchors[k]+=1
        assert (g<19)==(j<13353)==(k<12)
        assert min(row[3:6])>0
    assert [layers[i]for i in range(21)]==d['groups']
    assert [anchors[i]for i in range(14)]==d['parts']
    d['data']=base64.b64encode(body).decode('ascii')
def main():
    check()
    dest=ROOT/'tmp'/('guide'+CACHE.name[5:])
    assert (dest/'三园漫游.html').is_file()
    ds=dest/'观水法'
    ds.mkdir(exist_ok=True);defs={}
    def add(f):defs[f.relative_to(dest).as_posix()]=sha(f)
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
        add(dst);return a
    def obj(name):return json.loads((work/(name+'.json')).read_text('utf-8-sig'))
    def code(file,body):
        file.parent.mkdir(exist_ok=True)
        file.write_text(body,'utf8',newline='\n');add(file)
    cp(ROOT/'web/screen.css',ds/'图解.css')
    cp(ROOT/'web/screen.js',ds/'图解.js')
    for src,name,fn in [('basin-gl.js','光照.js',glsl),('basin-soft.js','投影.js',soft)]:
        code(ds/name,fn((ROOT/'web'/src).read_text('utf8')))
    ctl=obj('program')
    assert ctl==obj('programzip') and obj('world')==obj('zip')
    mesh=obj('mesh');papers=obj('sources');frames=obj('frames');survey=obj('sightlines')
    assert mesh['checked']==106824 and mesh['sha']==obj('zip')['detail']['sha']
    assert len(frames)==32 and len(survey)==len(ctl['stations'])==20 and len(papers)==22
    assert len(set((q['book'],q['page']) for q in papers))==13 and len(set(q['book']for q in papers))==11
    assert survey==ctl['stations']
    for f in frames:
        key=f['key']
        if f['actual']:assert all(f[k]==survey[frames.index(f)][k]for k in ('key','note','yaw','pitch','foot','eye','aim','cmd','clear','target'))
        assert any(f['cmd']==t['cmd']and t['key']==f['near']for t in survey)
        for mode in f['modes']:
            check()
            fn=key+'-'+mode+'.webp'
            cp(work/'album'/fn,ds/'画面'/fn,[1760,1100])
        with Image.open(work/'album'/(key+'-java.webp'))as img:
            tiny=ds/'画面'/(key+'-tiny.webp')
            img.resize((272,170),Image.Resampling.LANCZOS).save(tiny,'WEBP',quality=87)
            add(tiny)
    for a in papers:
        fn=a['key']+'.webp'
        assert cp(work/'plates'/fn,ds/'图证'/fn,a['sizes'])==a['web']
    for k in obj('profiles'):
        fn=k['key']+'.webp'
        assert cp(work/'profiles'/fn,ds/'细部'/fn,k['size'])==k['sha']
    panels=obj('studies');sphere=obj('sphere');control=obj('control')
    for t in panels:
        for k,v in [('ref',t['sha']),('old',t['historic']['sha']),('prev',t['prev'])]:
            fn=k+str(t['key'])+'.webp'
            assert cp(work/'profiles'/fn,ds/'细部'/fn,t['size'])==v
    assert sum(len(t['points'])for t in panels)==56 and control['stamp']==ctl['hash']
    for s in sphere['frames']:
        f=work/'sphere'/s['name']
        with Image.open(f)as img:
            assert img.size==(s['width'],s['width']//2)
            img.load()
        assert sha(f)==s['sha']
        key=f.stem
        code(ds/'环视'/(key+'.js'),"window.screenSky['"+key+"']='data:image/webp;base64,"+base64.b64encode(f.read_bytes()).decode('ascii')+"';\n")
    assert len(sphere['frames'])==6
    load_mesh(mesh['mesh'])
    a=json.loads(model.read_text('utf8'))
    fit=obj('fit');plates=obj('profiles')
    assert len(fit['veil'])==11 and len(panels)==5 and len(plates)==16
    for f in ['五屏校点.csv','御座与石屏机位.csv']:cp(work/f,ds/f)
    data=dict(mesh=mesh['mesh'],units=mesh['units'],parts=mesh['parts'],refs=papers,frames=frames,
         fit=fit,panels=panels,sphere=sphere,features=a['features'],control=control,
         meta=dict(ticks=ctl['ticks'],command=ctl['hash'],corners=mesh['checked'],error=mesh['error']))
    text='window.screenWork='+json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n'
    dst=ds/'回读.js';code(dst,text)
    cp(ROOT/'web/screen.html',dest/'观水法.html')
    info=dict(hashes=defs,views=len(frames),actual=len(survey),papers=len(papers),photos=sum(len(f['modes'])for f in frames),
       models=1,parts=mesh['checked']//8,panels=len(panels),profiles=len(plates),spheres=len(sphere['frames']),bytes=sum((dest/f).stat().st_size for f in defs))
    assert len(defs)==229 and info['photos']==130,(len(defs),info['photos'])
    save(work/'guide.json',info)
    print('PASS Screen offline',len(defs),len(text),info['bytes'],sha(dst))
if __name__=='__main__':main()
