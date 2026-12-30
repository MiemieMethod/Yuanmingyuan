"""Pair letter maps with the rendered camera of each teleport. Offline only."""
from tabletour import ROOT,CACHE,n,world,read,check,out,target,dump
import json,sys,shutil,hashlib,collections,math
import numpy as np
from PIL import Image
def build():
    check()
    here=ROOT/'tmp'/('guide'+n)
    rows=read(out/'views.json')
    plan=read(out/'tablets.json')
    m=read(out/'installed.json')
    rgb=np.load(out/'ink.npy',mmap_mode='r',allow_pickle=False)
    assert len(rows)==plan['passed']==m['panels']
    assert m['sha']==plan['pixelSha256']==hashlib.sha256(np.load(out/'strokes.npy',allow_pickle=False).tobytes()).hexdigest()
    assert m['frames']==len(rgb)==plan['frames']
    dest=here/'匾额';dest.mkdir(exist_ok=True)
    folder=world/'datapacks/three_gardens/data/ymy/functions'
    assert 'ymy:tablet"'in (folder/'menu.mcfunction').read_text('utf8')
    sources=0; near=collections.Counter();start=plan['first']
    for d,row in zip(rows,plan['tablets']):
        check()
        assert d['text']==row['text'] and row['no']==d['no'] and row['p']==d['p']
        assert d['first']==start
        i=d['first']-plan['first']
        base=f"{d['no']:03}"
        assert d['cmd']==f'/function ymy:tablet/n{base}'
        a,b,c,yaw,pitch=d['view']['place']
        cmd=(folder/'tablet'/('n'+base+'.mcfunction')).read_text('utf8').splitlines()
        assert cmd[0]==f'tp @s {a+.5} {b} {c+.5} {yaw} {pitch}'
        assert d['note'] in '\n'.join(cmd)
        if d['note'].startswith('资料'):sources+=1
        near[d['near']]+=1
        src=out/'portraits'/(base+'.webp')
        face=dest/(base+'.png')
        pic=dest/src.name
        img=np.concatenate(rgb[i:i+d['tiles']],axis=1)
        start+=d['tiles']
        Image.fromarray(img).save(face)
        assert np.array_equal(np.asarray(Image.open(face)),img)
        shutil.copyfile(src,pic)
        with Image.open(pic) as im:
            im.load()
            assert im.size==(1056,594) and im.format=='WEBP'
        assert pic.read_bytes()==src.read_bytes()
    if plan.get('dial'):
        assert plan['dial']==m['dial'] and start==plan['dial']['first']
        assert 'ymy:dial"'in (folder/'s014.mcfunction').read_text('utf8')
        assert (folder/'dial.mcfunction').read_text('utf8').startswith('tp @s 1334.5 67 1498.5')
        i=start-plan['first']
        x=np.concatenate([np.concatenate(rgb[i+7*k:i+7*k+7],axis=1)for k in range(5)],axis=0)
        assert np.array_equal(np.asarray(Image.open(out/'刻漏钟盘.png')),x)
        shutil.copyfile(out/'刻漏钟盘.png',here/'刻漏钟盘.png')
        start+=35
    if plan.get('guardians'):
        block=plan['guardians']
        assert block==m['guardians'] and start==block['first'] and block['count']==48
        for fig in block['figures']:
            assert fig['first']==start
            i=start-plan['first']
            x=np.concatenate([np.concatenate(rgb[i+3*k:i+3*k+3],axis=1) for k in range(4)],axis=0)
            filename='昙霏阁'+fig['title']+'.png'
            assert np.array_equal(np.asarray(Image.open(out/filename)),x)
            shutil.copyfile(out/filename,here/filename)
            start+=12
    if plan.get('shrines'):
        block=plan['shrines']
        assert block==m['shrines'] and start==block['first'] and block['count']==276
        bits=np.load(out/'strokes.npy',mmap_mode='r',allow_pickle=False)
        for j,im in enumerate(block['images']):
            w,h=[p//128 for p in im['size']]
            assert im['first']==start and im['count']==4*w*h
            pic=np.asarray(Image.open(out/im['file']))
            for f,face in enumerate(['south','west','north','east']):
                side=block['sides'][4*j+f]
                assert side['first']==start and side['side']==face
                i=start-plan['first']
                def join(s):
                    return np.concatenate([np.concatenate(s[i+k*w:i+k*w+w],axis=1) for k in range(h)],axis=0)
                assert np.array_equal(pic,join(rgb))
                assert hashlib.sha256(join(bits).tobytes()).hexdigest()==im['sha256']
                start+=w*h
            shutil.copyfile(out/im['file'],here/im['file'])
    if plan.get('amaranth'):
        img=plan['amaranth']
        assert img==m['amaranth'] and img['first']==start and img['count']==6
        i=start-plan['first']
        def rejoin(a):
            return np.concatenate([np.concatenate(a[i+k*3:i+k*3+3],axis=1) for k in range(2)],axis=0)
        file='翠交轩东壁老少年.png'
        assert np.array_equal(rejoin(rgb),np.asarray(Image.open(out/file)))
        assert hashlib.sha256(rejoin(bits).tobytes()).hexdigest()==img['sha']
        shutil.copyfile(out/file,here/file)
        start+=6
    if plan.get('bookcases'):
        library=plan['bookcases']
        assert library==m['bookcases'] and library['first']==start and library['count']==480
        for rack in library['images']:
            assert start==rack['first']
            i=start-plan['first']
            def rebuild(a):
                return np.concatenate([np.concatenate(a[i+k*3:i+k*3+3],axis=1) for k in range(5)],axis=0)
            assert np.array_equal(rebuild(rgb),np.asarray(Image.open(out/'霞蔚楼'/rack['file'])))
            assert hashlib.sha256(rebuild(bits).tobytes()).hexdigest()==rack['sha256']
            start+=15
    if plan.get('streetscape'):
        art=plan['streetscape']
        assert art==m['streetscape'] and start==art['first'] and art['count']==136
        for wall in art['images']:
            assert wall['first']==start
            h,w=wall['rows'],wall['columns']
            a=start-plan['first']
            def compose_wall(rows):
                return np.concatenate([np.concatenate(rows[a+i*w:a+(i+1)*w],1)for i in range(h)],0)
            assert np.array_equal(compose_wall(rgb),np.asarray(Image.open(out/'画街'/wall['file'])))
            assert hashlib.sha256(compose_wall(bits).tobytes()).hexdigest()==wall['sha']
            start+=w*h
    if plan.get('stela'):
        art=plan['stela']
        assert art['first']==start and art['count']==24
        for face in ['south','north']:
            i=start-plan['first']
            def recover(rows):
                return np.concatenate([np.concatenate(rows[i+3*j:i+3*j+3],1)for j in range(4)],0)
            for key,items in [('codes',bits),('colors',rgb)]:
                assert hashlib.sha256(recover(items).tobytes()).hexdigest()==art['faces'][face][key]
            start+=12
        assert start==art['last']+1
    if plan.get('copper'):
        from copperbook import sheet,load,join
        from mapitems import palette
        btn=plan['copper']
        assert btn==m['copper'] and btn['count']==45 and btn['first']==start
        f=start-plan['first']
        pieces=np.load(out/'strokes.npy',mmap_mode='r',allow_pickle=False)
        dest2=here/'铜版展卷';dest2.mkdir(exist_ok=True)
        meta,cards=load()
        assert np.array_equal(pieces[f:f+45],cards[0]) and btn['bookSha']==meta['sha']
        p=palette()
        for d,line in zip(meta['plates'],cards):
            name=d['file']
            assert np.array_equal(np.asarray(Image.open(sheet/name)),p[join(line)])
            shutil.copyfile(sheet/name,dest2/name)
        start+=45
    assert start==plan['last']+1
    assert len(list(dest.glob('*')))==2*len(rows)
    data=json.dumps(rows,ensure_ascii=False,separators=(',',':'))
    assert '</script' not in data
    t=(ROOT/'web/匾额图录.html').read_text('utf8').replace('__DATA__',data)
    js=t.split('<script>')[1].split('</script>')[0]
    (out/'check-book.js').write_text(js,'utf8')
    (here/'匾额图录.html').write_text(t,'utf8')
    # Open the exact same directory from every main sight, with local filter where possible.
    a=(ROOT/'web/atlas.js').read_text('utf8')
    key='function muralLink(n=0) {'
    item="""const localInscriptions=__COUNT__;
function inscribedAt(n){
 const local=n===3?114:n,size=localInscriptions[local],heading=size?'看附近 '+size+' 幅':'检索三园 __TOTAL__ 幅';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="匾额图录.html'+(n?'?from='+n+(size?'&site='+local:'&site=0'):'')+'"><span>匾额图录</span><b>'+heading+'</b>'+icon('next')+'</a>'
}
""".replace('__COUNT__',json.dumps(dict(near))).replace('__TOTAL__',str(len(rows)))
    a=a.replace(key,item+key)
    mark=chr(36)+'{D.mural&&[1,3,11,20,45,57].includes(p.no)?'
    assert a.count(mark)==1 and a.count(key)==1
    a=a.replace(mark,chr(36)+'{inscribedAt(p.no)}\n '+mark)
    anchor=chr(36)+'{muralLink(0)}'
    assert a.count(anchor)==1
    a=a.replace(anchor,chr(36)+'{inscribedAt(0)}\n '+anchor)
    if plan.get('dial'):
        key='function inscribedAt(n){'
        assert key in a
        a=a.replace(key,key+"""
 if(n===14)return '<a class="wall-open" style="text-decoration:none;color:inherit" href="刻漏钟盘.png" target="_blank" rel="noopener"><span>刻漏钟盘</span><b>看南面罗马刻盘原图</b>'+icon('next')+'</a>'+inscribedAt(0)
""")
        token=chr(36)+'{D.mural&&(q.id==='
        assert a.count(token)==1
        a=a.replace(token,chr(36)+"{q.id===185?inscribedAt(14):''}\n "+token)
    if plan.get('guardians'):
        key='function inscribedAt(n){'
        extra='''\n if(n===72)return ['青龙','白虎','朱雀','玄武'].map(t=>'<a class="wall-open" style="text-decoration:none;color:inherit" href="昙霏阁'+t+'.png" target="_blank" rel="noopener"><span>昙霏阁 · '+t+'</span><b>游戏新绘四象纹</b>'+icon('next')+'</a>').join('')+inscribedAt(0)\n'''
        assert key in a
        a=a.replace(key,key+extra)
        token=chr(36)+"""{q.id===185?inscribedAt(14):''}"""
        assert a.count(token)==1
        a=a.replace(token,chr(36)+"""{q.id===754?inscribedAt(72):''}\n """+token)
    if plan.get('shrines'):
        key='function inscribedAt(n){'
        extra='''\n if(n===73)return ['方层','八角层','圆层'].map(t=>'<a class="wall-open" style="text-decoration:none;color:inherit" href="法慧寺多宝塔'+t+'龛面.png" target="_blank" rel="noopener"><span>多宝塔 · '+t+'</span><b>游戏新绘龛饰</b>'+icon('next')+'</a>').join('')+inscribedAt(0)\n'''
        assert a.count(key)==1
        a=a.replace(key,key+extra)
        token=chr(36)+"""{q.id===754?inscribedAt(72):''}"""
        assert a.count(token)==1
        a=a.replace(token,chr(36)+"""{q.id===762?inscribedAt(73):''}\n """+token)
    (here/'atlas.js').write_text(a,'utf8')
    status=dict(templates=len(rows),frames=m['frames'],notes=sources,ink=m['sha'],pairs=len(rows),places=len(near),unique=len({e['no']for e in rows}))
    print(status)
    dump(out/'bookcheck.json',status)
if __name__=='__main__':build()
