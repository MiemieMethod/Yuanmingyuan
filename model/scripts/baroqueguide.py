"""从交付存档和原始资料编制可离线浏览的洋门与夹道专题。"""
from baroquebase import ROOT,CACHE,work,save,check,model,reference
from PIL import Image
import csv,numpy as np
from baroquemesh import shades
import shutil,json,base64,hashlib,struct,collections,math
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def glsl(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    rep('uniform float flow;','uniform float flow,unfold;uniform int units; uniform vec3 lampOrigin;')
    rep('bool hidden=((mask', '''int grp=int(phase+.5);
  const float tiers[26]=float[26](0.,1.,1.,1.,2.,3.,3.,3.,3.,4.,4.,4.,5.,5.,4.,1.,1.,2.,3.,1.,1.,0.,0.,0.,0.,0.);float tier=tiers[level];
  c.y+=(tier-2.5)*unfold;
  bool hidden=((units>>grp)&1)==0 || ((mask''')
    rep("g.uniform1f(loc('flow'),state.flow);","g.uniform1f(loc('flow'),state.flow);g.uniform1f(loc('unfold'),state.unfold);g.uniform1i(loc('units'),state.units);g.uniform3fv(loc('lampOrigin'),state.lampOrigin);")
    rep('vec3(0,biasY,0)','lampOrigin')
    rep('-v.z/72.','-v.z/160.')
    rep('level>=13&&level<=21','level==19||level==20')
    rep('level==28','level==201')
    rep('key,mask,maxY,light,state.centerY','key,mask,maxY,light,state.units,state.unfold,state.lampOrigin,state.centerY')
    return s
def soft(s):
    s=s.replace('let p=e.p,shift=0;', '''if(!(state.units&(1<<e.phase)))return;
   let p=e.p,shift=0;
   if(state.unfold)shift=(window.BAROQUE.levels[g]-2.5)*state.unfold;''')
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
        assert (g<21)==(j<9862)==(k<4) and 0<=g<=25 and 0<=k<6
        assert min(row[3:6])>0
    assert [layers[i]for i in range(26)]==d['groups']
    assert [anchors[i]for i in range(6)]==d['parts']
    d['data']=base64.b64encode(body).decode('ascii')
def main():
    check()
    dest=ROOT/'tmp'/('guide'+CACHE.name[5:])
    assert (dest/'三园漫游.html').is_file()
    ds=dest/'洋门与夹道'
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
    cp(ROOT/'web/baroque.css',ds/'洋门.css')
    cp(ROOT/'web/baroque.js',ds/'洋门.js')
    for src,name,fn in [('basin-gl.js','光照.js',glsl),('basin-soft.js','投影.js',soft)]:
        code(ds/name,fn((ROOT/'web'/src).read_text('utf8')))
    ctl=obj('program');world=obj('world')
    assert ctl==obj('programzip') and world==obj('zip')
    mesh=obj('mesh');papers=obj('sources');frames=obj('frames');survey=obj('sight')
    fit=obj('fit');route=obj('path');plates=obj('profiles');plots=obj('overlay')
    assert mesh['checked']==78896 and mesh['sha']==world['detail']['sha'] and mesh['error']<.000006
    assert len(frames)==42 and len(survey)==len(ctl['stations'])==34 and len(papers)==17
    assert len(set(q['book']for q in papers))==6 and len(set((q['book'],q['page']) for q in papers))==9
    assert survey==ctl['stations'] and route==ctl['route']
    assert [r['steps'] for r in route]==[132,148]
    assert [len(r['path'])for r in route]==[133,149]
    for t in survey:assert t['foot']==route[t['side']]['path'][t['station']]
    assert fit['checks']==[4104,4104,827,827] and fit['paving']==96 and mesh['mesh']['parts']==[4104,4104,827,827,3351,3403]
    assert len({t['key']for t in frames})==42
    for i,f in enumerate(frames):
        if i<34:assert all(f[k]==v for k,v in survey[i].items())
        assert set(f['modes'])==set(f['files'])
        for mode in f['modes']:
            check();fn=f['key']+'-'+mode+'.webp'
            assert cp(work/'album'/fn,ds/'机位'/fn,[1480,1480] if i in (34,38) else [1440,960])==f['files'][mode]
    for a in papers:
        fn=a['key']+'.webp'
        assert cp(work/'plates'/fn,ds/'图证'/fn,a['sizes'])==a['web']
    assert len(plates)==43 and len(plots)==2
    for k in plates+plots+[s['perspective']for s in plots]:
        fn=k['key']+'.webp'
        assert cp(work/'profiles'/fn,ds/'细部'/fn,[k['width'],k['height']])==k['sha']
    for k,t in enumerate(plots):
        a=next(p for p in papers if p['key']==t['source'])
        assert [a['book'],a['page'],a['rect'],a['sizes']]==[200,19,t['rect'],[t['width'],t['height']]]
        assert t['side']==k and len(t['points'])==40
        for i,p in enumerate(t['points']):
            assert i==p['id']and abs(math.dist(p['source'],p['project'])-p['offset'])<.002
            assert abs(math.dist(p['source'],p['project2'])-p['offset2'])<.002
            assert all(0<=v<bound for xy in [p['source'],p['project'],p['project2']] for v,bound in zip(xy,a['sizes']))
    from baroquechanges import compare
    changes=compare(work,plots,lambda src,rel,size:cp(src,ds/rel,size))
    cp(work/'洋门量读.csv',ds/'洋门量读.csv')
    assert len((work/'洋门量读.csv').read_text('utf-8-sig').splitlines())==81
    supports=obj('supports')
    assert [len(i['solids']) for i in supports]==[133,149]
    with (work/'夹道脚位.csv').open('w',encoding='utf-8-sig',newline='') as fh:
        w=csv.writer(fh);w.writerow(['路线序号','行向','第几步','脚位X','脚底Y','脚位Z','地面方块状态','转折停点','可用观察指令'])
        for r in route:
            for i,q in enumerate(r['path']):
                w.writerow([r['no'],'东'if r['side']==0 else'西',i,*q,supports[r['side']]['states'][i],'是'if i in r['stops']else'','　'.join(s['cmd']for s in survey if s['side']==r['side'] and s['station']==i)])
    cp(work/'夹道脚位.csv',ds/'夹道脚位.csv')
    d=obj('levels');arr=np.load(work/'readback.npy',allow_pickle=False)
    assert arr.shape==(16616,14) and len(d['levels'])==26
    assert sha(work/'readback.npy')==mesh['raw']
    pigments=base64.b64encode(arr[:,3].astype('u1').tobytes()).decode('ascii')
    assert d['levels']==[0,1,1,1,2,3,3,3,3,4,4,4,5,5,4,1,1,2,3,1,1,0,0,0,0,0]
    plan=obj('plan')
    assert cp(work/'footing.webp',ds/'门径.webp',[2280,1290])==plan['sha']
    load_mesh(mesh['mesh'])
    data=dict(**d,changes=changes,plan=plan,supports=supports,pigments=pigments,shades=shades,openings=fit['openings'],mesh=mesh['mesh'],units=mesh['units'],parts=mesh['parts'],refs=papers,frames=frames,plates=plates,plots=plots,route=route,
        meta=dict(command=ctl['hash'],corners=mesh['checked'],error=mesh['error'],edition=int(CACHE.name[5:])-10,physical=fit['physical'],samples=fit['samples'],passage=fit['passage']))
    text='window.BAROQUE='+json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n'
    dst=ds/'回读.js';code(dst,text)
    cp(ROOT/'web/baroque.html',dest/'洋门与夹道.html')
    info=dict(hashes=defs,views=len(frames),actual=len(survey),papers=len(papers),photos=sum(len(f['modes'])for f in frames),
       models=1,parts=mesh['checked']//8,points=sum(len(t['points'])for t in plots),profiles=len(plates),bytes=sum((dest/f).stat().st_size for f in defs))
    assert len(defs)==205 and info['photos']==126,(len(defs),info['photos'])
    save(work/'guide.json',info)
    print('PASS Baroque offline',len(defs),len(text),info['bytes'],sha(dst))
if __name__=='__main__':main()
