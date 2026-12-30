"""把已回读的两侧水塔、图证与同机位对照组成离线导览。"""
from spirebase import ROOT,CACHE,work,save,check
from PIL import Image
import shutil,json,base64,hashlib,struct,collections
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def glsl(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    rep('uniform float flow;','uniform float flow,selected;')
    rep('level=int(tone.w+.5);','''level=int(tone.w+.5);
  float port=floor(phase*.5);
  if(selected>0.&&abs(port-selected)<.2&&(level==10||level==11))level=21;''')
    rep('phase*5.0','(phase-port*2.)*5.0')
    rep("g.uniform1f(loc('flow'),state.flow);","g.uniform1f(loc('flow'),state.flow);g.uniform1f(loc('selected'),state.port||0);")
    rep('level>=13&&level<=21','level==11')
    return s
def soft(s):
    s=s.replace('const k=e.code,g=moving?k-210:k;', 'const k=e.code,port=Math.floor(e.phase*.5),g=moving?k-210:(state.port&&port===state.port&&(k===10||k===11)?21:k);')
    s=s.replace('state.lit,state.light].join','state.lit,state.light,state.port].join')
    assert 'port===state.port'in s and 'state.port].join'in s
    return s
def enrich(s,j):
    bs=(work/('pool-'+str(j)+'.bin')).read_bytes()
    assert hashlib.sha256(bs).hexdigest()==s['sha'] and len(bs)==s['n']*48 and s['n']==6383
    grid=set();edge=set();counts=collections.Counter()
    for e in struct.iter_unpack('<10f4BHH',bs):
        x,y,z,*_=e
        g=e[-3];k=e[-2]
        if g in (17,19)and -1<y<=0:grid.add((round(x),round(z)))
        if g==18:edge.add((round(x),round(z)))
        if k:counts[k]+=1
    assert len(edge)>=112 and len(grid)==909 and len(counts)==88
    assert counts=={q['id']:q['amount']for q in s['pipes']}
    assert {(round(q['foot'][0]-s['origin'][0]),round(q['foot'][2]-s['origin'][2]))for q in s['pipes']}<=grid
    s.update(tiles=sorted(grid),bank=sorted(edge),data=base64.b64encode(bs).decode('ascii'))
def main():
    check()
    dest=ROOT/'tmp'/('guide'+CACHE.name[5:])
    assert (dest/'三园漫游.html').is_file()
    ds=dest/'双塔'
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
    cp(ROOT/'web/spire.css',ds/'水法.css')
    cp(ROOT/'web/spire.js',ds/'图解.js')
    for src,name,fn in [('basin-gl.js','光照.js',glsl),('basin-soft.js','投影.js',soft)]:
        out=ds/name;out.write_text(fn((ROOT/'web'/src).read_text('utf8')),'utf8',newline='\n')
        add(out)
    ctl=obj('program')
    assert ctl==obj('programzip') and obj('world')==obj('zip')
    mesh=obj('mesh');papers=obj('sources');frames=obj('frames');survey=obj('viewshed')
    assert mesh['checked']==65936 and mesh['sha']==obj('zip')['detail']['sha']
    assert len(frames)==26 and len(survey)==len(ctl['stations'])==16 and len(papers)==16
    assert len(set((q['book'],q['page']) for q in papers))==7
    assert len(set(q['book'] for q in papers))==6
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
    for j,a in enumerate(mesh['sides']):enrich(a,j)
    data=dict(mesh=mesh,refs=papers,frames=frames,survey=survey,dim=obj('dimensions'),meta=dict(ticks=ctl['ticks'],command=ctl['hash']))
    text='window.spireData='+json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n'
    dst=ds/'回读.js';dst.write_text(text,'utf8',newline='\n');add(dst)
    cp(ROOT/'web/spire.html',dest/'双塔.html')
    info=dict(hashes=defs,views=len(frames),actual=len(survey),papers=len(papers),photos=sum(len(f['modes'])for f in frames),
       models=2,parts=mesh['checked']//8,ports=176,profiles=10,bytes=sum((dest/f).stat().st_size for f in defs))
    assert len(defs)==182 and info['photos']==124,(len(defs),info['photos'])
    save(work/'guide.json',info)
    print('PASS Spires offline guide',len(defs),len(text),info['bytes'],sha(dst))
if __name__=='__main__':main()
