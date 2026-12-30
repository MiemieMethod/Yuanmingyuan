"""从交付存档和原始资料编制可离线浏览的双器专题。"""
from urnbase import ROOT,CACHE,work,save,check,model,reference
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
  float tier=(level==18||level<5)?0.:level<7?1.:level<9?2.:level<15?3.:4.;
  c.y+=(tier-2.)*unfold;
  bool hidden=((units>>grp)&1)==0 || ((mask''')
    rep("g.uniform1f(loc('flow'),state.flow);","g.uniform1f(loc('flow'),state.flow);g.uniform1f(loc('unfold'),state.unfold);g.uniform1i(loc('units'),state.units);")
    rep('level>=13&&level<=21','level>=5&&level<=17')
    rep('level==28','level==201')
    rep('key,mask,maxY,light,state.centerY','key,mask,maxY,light,state.units,state.unfold,state.centerY')
    return s
def soft(s):
    s=s.replace('let p=e.p,shift=0;', '''if(!(state.units&(1<<e.phase)))return;
   let p=e.p,shift=0;
   if(state.unfold)shift=((g===18||g<5?0:g<7?1:g<9?2:g<15?3:4)-2)*state.unfold;''')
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
        assert (g<18)==(j<9778)==(k<2) and 0<=g<=18 and 0<=k<4
        assert min(row[3:6])>0
    assert [layers[i]for i in range(19)]==d['groups']
    assert [anchors[i]for i in range(4)]==d['parts']
    d['data']=base64.b64encode(body).decode('ascii')
def main():
    check()
    dest=ROOT/'tmp'/('guide'+CACHE.name[5:])
    assert (dest/'三园漫游.html').is_file()
    ds=dest/'阶前双器'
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
    cp(ROOT/'web/urn.css',ds/'器物.css')
    cp(ROOT/'web/urn.js',ds/'器物.js')
    for src,name,fn in [('basin-gl.js','光照.js',glsl),('basin-soft.js','投影.js',soft)]:
        code(ds/name,fn((ROOT/'web'/src).read_text('utf8')))
    ctl=obj('program');world=obj('world')
    assert ctl==obj('programzip') and world==obj('zip')
    mesh=obj('mesh');papers=obj('sources');frames=obj('frames');survey=obj('sight')
    fit=obj('fit');route=obj('path');plates=obj('profiles');plots=obj('overlay')
    assert mesh['checked']==78224 and mesh['sha']==world['detail']['sha'] and mesh['error']<.000006
    assert len(frames)==26 and len(survey)==len(ctl['stations'])==24 and len(papers)==12
    assert len(set(q['book']for q in papers))==len(set((q['book'],q['page']) for q in papers))==7
    assert survey==ctl['stations'] and route==ctl['route']
    assert len(route['path'])==85 and len(route['stations'])==len(route['index'])==7
    for k,j in zip(route['stations'],route['index']):
        assert next(t['foot']for t in survey if t['key']==k)==route['path'][j]
    assert fit['checks']==[4889]*2 and fit['paving']==98 and mesh['mesh']['parts']==[4889,4889,49,49]
    assert len({t['key']for t in frames})==26
    for i,f in enumerate(frames):
        if i<24:assert all(f[k]==v for k,v in survey[i].items())
        assert set(f['modes'])==set(f['files'])
        for mode in f['modes']:
            check();fn=f['key']+'-'+mode+'.webp'
            assert cp(work/'album'/fn,ds/'机位'/fn,[1440,900])==f['files'][mode]
    for a in papers:
        fn=a['key']+'.webp'
        assert cp(work/'plates'/fn,ds/'图证'/fn,a['sizes'])==a['web']
    assert len(plates)==12 and len(plots)==2
    for k in plates+plots:
        fn=k['key']+'.webp'
        assert cp(work/'profiles'/fn,ds/'细部'/fn,[k['width'],k['height']])==k['sha']
    for k,t in enumerate(plots):
        a=next(p for p in papers if p['key']==t['source'])
        assert [a['book'],a['page'],a['rect'],a['sizes']]==[200,19,t['rect'],[t['width'],t['height']]]
        assert t['side']==k and len(t['points'])==17
        for i,p in enumerate(t['points']):
            assert i==p['id']and abs(math.dist(p['source'],p['project'])-p['offset'])<.002
            assert all(0<=v<bound for xy in [p['source'],p['project']] for v,bound in zip(xy,a['sizes']))
    cp(work/'双器量读.csv',ds/'双器量读.csv')
    prior=json.loads((reference/'prior.json').read_text('utf8'))
    tests=obj('trial')
    assert tests[-1]['paired'] and tests[-1]['rms'][2]<11 and len(tests)==6
    for i,(p,q)in enumerate(zip(prior,plots,strict=True)):
        assert all(p[k]==q[k]for k in ['frame','source','angle','pitch','scale','rect','offset'])
        assert all((a['source'],a['feature'])==(b['source'],b['feature']) for a,b in zip(p['points'],q['points'],strict=True))
        assert q['points'][2]['offset']<7 and p['points'][2]['offset']>40
        p['key']='old'+str(i)
        fn=p['key']+'.webp'
        assert cp(reference/fn,ds/'细部'/fn,[p['width'],p['height']])==p['sha']
    fn='双器绕腹试排.csv'
    assert len((work/fn).read_text('utf-8-sig').splitlines())==121
    cp(work/fn,ds/fn)
    load_mesh(mesh['mesh'])
    data=dict(mesh=mesh['mesh'],units=mesh['units'],parts=mesh['parts'],refs=papers,frames=frames,plates=plates,plots=plots,prior=prior,trials=tests,route=route,
        meta=dict(command=ctl['hash'],corners=mesh['checked'],error=mesh['error'],edition=int(CACHE.name[5:])-10,physical=fit['physical'],samples=fit['samples'],passage=fit['passage']))
    text='window.URN='+json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n'
    dst=ds/'回读.js';code(dst,text)
    cp(ROOT/'web/urn.html',dest/'阶前双器.html')
    info=dict(hashes=defs,views=len(frames),actual=len(survey),papers=len(papers),photos=sum(len(f['modes'])for f in frames),
       models=1,parts=mesh['checked']//8,points=sum(len(t['points'])for t in plots),profiles=len(plates),bytes=sum((dest/f).stat().st_size for f in defs))
    assert len(defs)==90 and info['photos']==54,(len(defs),info['photos'])
    save(work/'guide.json',info)
    print('PASS Urn offline',len(defs),len(text),info['bytes'],sha(dst))
if __name__=='__main__':main()
