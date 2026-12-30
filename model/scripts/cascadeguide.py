"""从压缩包回读的水帘展示件、正射细部和图证组装可在本地打开的导览。"""
from cascadebase import ROOT,CACHE,work,save,check,model
from PIL import Image
import shutil,json,base64,hashlib,struct,collections
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def glsl(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    rep('uniform float flow;','uniform float flow,selected;uniform bool only;')
    rep('int idx=jet?level-210:level;',"""int idx=jet?level-210:level;
  float tier=floor(phase*.5);
  bool focusTier=selected>0.&&abs(tier-selected)<.1;
  if(focusTier)level=20;""")
    rep('bool hidden=((mask','bool hidden=(only&&!focusTier)||((mask')
    rep('phase*5.0-flow*1.1+.37*float(idx)','(phase-tier*2.)*1.48-flow*1.33+.04*float(idx)')
    rep("g.uniform1f(loc('flow'),state.flow);","g.uniform1f(loc('flow'),state.flow);g.uniform1f(loc('selected'),state.level);g.uniform1i(loc('only'),state.only?1:0);")
    rep('level>=13&&level<=21','level==20')
    rep('level==28','level==17')
    rep('key,mask,maxY,light,state.centerY','key,mask,maxY,light,state.only,state.level,state.centerY')
    return s
def soft(s):
    s=s.replace('const k=e.code,g=moving?k-210:k;', '''const k=e.code,part=moving?k-210:k,tier=Math.floor(e.phase*.5);
   const active=state.level&&tier===state.level,g=active?20:part;
   if(state.only&&!active)return;''')
    s=s.replace('state.mask&(1<<g)','state.mask&(1<<part)').replace('e.phase*5-state.flow*1.1+.37*g','(e.phase-tier*2)*1.48-state.flow*1.33+.04*part')
    s=s.replace('state.lit,state.light].join','state.lit,state.light,state.level,state.only].join')
    assert 'tier===state.level'in s and 'state.only].join'in s
    return s
def load_mesh(d):
    body=(work/'arch.bin').read_bytes()
    assert len(body)==48*d['n']and hashlib.sha256(body).hexdigest()==d['sha']
    tiers=collections.Counter();layers=collections.Counter()
    for j,row in enumerate(struct.iter_unpack('<10f4Bf',body)):
        layer=row[-2]
        if layer>=210:layer-=210
        layers[layer]+=1
        if row[-1]>=2:tiers[str(int(row[-1]//2))]+=1
        assert (layer<16)==(j<7954)
    assert tiers==d['levels'] and [layers[i]for i in range(18)]==d['groups']
    import numpy as np
    from scipy.spatial.transform import Rotation
    # 仅看本级时，包含该级最远的承石、唇沿和落水末端。
    a=np.frombuffer(body,dtype='<f4').reshape(-1,12)
    d['box']=[]
    for k in range(1,8):
        rows=a[np.floor(a[:,11]/2)==k]
        extent=(np.abs(Rotation.from_quat(rows[:,6:10]).as_matrix())@rows[:,3:6,None])[:,:,0]
        lo=(rows[:,:3]-extent).min(axis=0);hi=(rows[:,:3]+extent).max(axis=0)
        d['box'].append(np.round(np.r_[(hi+lo)*.5,hi-lo],5).tolist())
    d['data']=base64.b64encode(body).decode('ascii')
def main():
    check()
    dest=ROOT/'tmp'/('guide'+CACHE.name[5:])
    assert (dest/'三园漫游.html').is_file()
    ds=dest/'水帘'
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
    cp(ROOT/'web/cascade.css',ds/'水帘.css')
    cp(ROOT/'web/cascade.js',ds/'图解.js')
    for src,name,fn in [('basin-gl.js','光照.js',glsl),('basin-soft.js','投影.js',soft)]:
        out=ds/name;out.write_text(fn((ROOT/'web'/src).read_text('utf8')),'utf8',newline='\n')
        add(out)
    ctl=obj('program')
    assert ctl==obj('programzip') and obj('world')==obj('zip')
    mesh=obj('mesh');papers=obj('sources');frames=obj('frames');survey=obj('visibility')['views']
    assert mesh['checked']==63632 and mesh['sha']==obj('zip')['detail']['sha']
    assert len(frames)==27 and len(survey)==len(ctl['stations'])==15 and len(papers)==15
    assert len(set((q['book'],q['page']) for q in papers))==12
    assert len(set(q['book'] for q in papers))==9
    for f in frames:
        key=f['key']
        if f['actual']:assert all(f[k]==ctl['stations'][frames.index(f)][k]for k in ('key','note','yaw','pitch','foot','eye','aim','cmd','clear'))
        assert any(f['cmd']==t['cmd']and t['key']==f['near']for t in ctl['stations'])
        for mode in f['modes']:
            check()
            fn=key+'-'+mode+'.webp'
            cp(work/'album'/fn,ds/'画面'/fn,[1680,1050])
        with Image.open(work/'album'/(key+'-java.webp'))as img:
            tiny=ds/'画面'/(key+'-tiny.webp')
            img.resize((256,160),Image.Resampling.LANCZOS).save(tiny,'WEBP',quality=86)
            add(tiny)
    for a in papers:
        fn=a['key']+'.webp'
        assert cp(work/'plates'/fn,ds/'图证'/fn,a['sizes'])==a['web']
    for k in obj('profiles'):
        fn=k['key']+'.webp'
        assert cp(work/'profiles'/fn,ds/'细部'/fn,k['size'])==k['sha']
    load_mesh(mesh['mesh'])
    a=json.loads(model.read_text('utf8'))
    fit=obj('fit');levels=a['levels'];plates=obj('profiles')
    assert len(fit['marks'])==19 and len(levels)==7 and len(plates)==12
    assert max(r['px'] for r in fit['marks'])<7 and len(ctl['stations'])==15
    for f in ['正面校点.csv','落点与水束.csv']:cp(work/f,ds/f)
    data=dict(mesh=mesh['mesh'],units=mesh['units'],refs=papers,frames=frames,fit=fit,visibility=obj('visibility'),features=a['features'],
              levels=levels,meta=dict(ticks=ctl['ticks'],command=ctl['hash'],corners=mesh['checked'],error=mesh['error']))
    text='window.cascadeData='+json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n'
    dst=ds/'回读.js';dst.write_text(text,'utf8',newline='\n');add(dst)
    cp(ROOT/'web/cascade.html',dest/'水帘.html')
    info=dict(hashes=defs,views=len(frames),actual=len(survey),papers=len(papers),photos=sum(len(f['modes'])for f in frames),
       models=1,parts=mesh['checked']//8,levels=7,profiles=len(plates),bytes=sum((dest/f).stat().st_size for f in defs))
    assert len(defs)==194 and info['photos']==132,(len(defs),info['photos'])
    save(work/'guide.json',info)
    print('PASS Cascade offline',len(defs),len(text),info['bytes'],sha(dst))
if __name__=='__main__':main()