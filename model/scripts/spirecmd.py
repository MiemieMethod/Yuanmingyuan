"""两座水塔分开收放，所有控制只改所选塔的水线可视距离。"""
from spireeyes import *
from volume import folder
from tour import text,visible,file,jsonstr
from feathercmd import button,line,dataroot
import zipfile,re
domain='yspire:'
period=5
steps=600//period
modes={'dry':('收水',[]),'small':('八十小管',[12]),'big':('八大管',[13]),'flower':('顶花八道',[14]),'spill':('逐级溢水',[15,16]),'wet':('全开',list(range(12,17))),'play':('演示三十秒',list(range(12,17)))}
def field(q):return ' '.join(str(k)for k in q)
def layer(a,g):return 6*a+{12:3,13:3,14:4,15:5,16:5}[g]
def selector(a,g,first=False):
    return '@e[type=minecraft:block_display,tag=%s_group%d,tag=%s_part%d,distance=..0.15%s]'%(ns,layer(a,g)+1,ns,g,',limit=1'if first else'')
def where(a):
    return 'execute in minecraft:overworld positioned '+field(anchors[6*a])+' '
def tip(title,k,c='aqua'):return button(title,domain+k,c)
def nav():
    return [visible([tip('收水','dry','gray'),tip('小管','small'),tip('大管','big','yellow'),tip('顶花','flower'),tip('逐层','spill')]),
            visible([tip('试水 30 秒','play','yellow'),tip('全开','wet','green'),tip('望远镜','glass'),button('双塔目录','spires','white')])]
def fmt(p):return ' '.join('%.4f'%v for v in p)
def pick(pts,t):
    # 视觉水点沿实际折线移动。行程按段长分配，落水越靠近池底越快。
    p=np.asarray(pts,dtype=float)
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return np.array([np.interp(t*arc[-1],arc,c) for c in p.T])
def rain(d,a,k):
    pts=[]
    for q in d['streams']:
        if q['side']!=a:continue
        g,j=q['group'],q['number']
        if g==12 and (j+k)%5:continue
        if g==16 and (j//4+k)%5:continue
        rate={12:8,13:12,14:26,15:9,16:8}[g]
        t=(k/rate+j*.173)%1.
        if g in(15,16):t=t*t
        if g==14:t=.5*t+.5*t*t
        pts.append((pick(q['points'],t),True))
        if g==14:
            pts.append((pick(q['points'],(t+.5)%1.),True))
            if (j+k)%2==0:pts.append((V(q['points'][-1])+Y*.06,False))
        if g==15 and (j+k)%2:pts.append((V(q['points'][-1])+Y*.045,False))
    assert 50<=len(pts)<=62,len(pts)
    return ['particle minecraft:'+('dust 0.72 0.91 1 0.64'if blue else 'splash')+' '+fmt(p)+' 0.026 0.019 0.026 0.008 '+('2'if blue else '4')+' force @a[distance=..50]'for p,blue in pts]
def make(d,spots):
    out={};more={}
    menu=[line('大水法  ·  十三层水塔','gold'),
         line('先到东西任一池畔。看鱼纹时可先收水，再逐组试开。两座方塔各自控制，同池玩家共享。','white')]
    for j in range(0,len(spots),4):
        menu.append(visible([tip(it['title'],'at/'+it['key'],'yellow'if j in(0,8)else'aqua')for it in spots[j:j+4]]))
    menu+=nav()+[visible([button('西往东','ywalk:go/563','green'),button('东往西','ywalk:go/564','green'),
          button('鹿犬池','hunt','gold'),button('总目','menu','white')]),
          line('每池按大管八、小管八十试排。资料未明两池合数或单池数，管位及水高为推定。')]
    more['ymy:spires']=menu
    link=visible([button('水法双塔','spires','gold'),tip('西塔','at/wview'),tip('东塔','at/eview','yellow')])
    for k in ['menu','s159','geo/g0796','geo/g0797','geo/g0798']:
        more['ymy:'+k]=[link]
    out['glass']=['execute unless entity @s[nbt={Inventory:[{id:"minecraft:spyglass"}]}] run give @s minecraft:spyglass 1',
        line('按住使用键放大。背包已有望远镜时不再发放。','aqua'),visible([button('双塔','spires')])]
    for j,t in enumerate(spots):
        prev=spots[j-1];nxt=spots[(j+1)%len(spots)]
        key=t['key'];x,y,z=t['foot']
        out['at/'+key]=['execute unless dimension minecraft:overworld run '+line('请先回到主世界。','yellow'),
            'execute if dimension minecraft:overworld run function '+domain+'see/'+key]
        out['see/'+key]=['tp @s '+field([x+.5,y,z+.5,t['yaw'],t['pitch']]),
          line('大水法  ·  '+t['title'],'gold'),line(t['note'],'white')]+nav()+[
          visible([tip('上一处','at/'+prev['key']),tip('下一处  '+nxt['title'],'at/'+nxt['key'],'yellow'),button('鹿犬池','hunt','gold')])]
    me='@s[type=minecraft:player,distance=..50]'
    for op in modes:
        out[op]=['execute unless dimension minecraft:overworld run '+line('请先回到主世界。','yellow'),
                 'execute if dimension minecraft:overworld '+''.join('positioned '+field(anchors[6*a])+' unless entity '+me+' ' for a in (0,1))+'run '+line('请先到西塔或东塔池边。','yellow')]
    for a,dirn in enumerate('we'):
        hei=where(a);label='西东'[a]+'塔'
        stem=dirn+'/'
        tests=['loaded ~ ~ ~']+['entity '+selector(a,g,True) for g in range(12,17)]
        ready=''.join('if '+p+' 'for p in tests)
        active='if loaded ~ ~ ~ if entity @a[distance=..50] if entity '+selector(a,14,True)+' '
        def tick(k):return domain+stem+'t%03d'%k
        def show(g,on):
            setting='{view_range:'+str(ranges[layer(a,g)]if on else 0.)+'f}'
            return hei+'as '+selector(a,g)+' unless data entity @s '+setting+' run data merge entity @s '+setting
        for k in range(steps):
            out[stem+'t%03d'%k]=[hei+active+'run function '+domain+stem+'p%03d'%k]
            items=rain(d,a,k)
            if k+1<steps:items.append('schedule function '+tick(k+1)+' '+str(period)+'t replace')
            out[stem+'p%03d'%k]=items
        out[stem+'clear']=['schedule clear '+tick(k)for k in range(1,steps)]
        for op,(title,enabled) in modes.items():
            out[op].append('execute if dimension minecraft:overworld positioned '+field(anchors[6*a])+' if entity '+me+' '+ready+'run function '+domain+stem+'do/'+op)
            for i,p in enumerate(tests):
                out[op].append('execute if dimension minecraft:overworld positioned '+field(anchors[6*a])+' if entity '+me+' '+''.join('if '+q+' 'for q in tests[:i])+'unless '+p+' run '+line('请等'+label+'载入后再点一次。','yellow'))
            body=['function '+domain+stem+'clear']
            for g in range(12,17):body.append(show(g,g in enabled))
            if op=='play':body+=['function '+tick(0)]
            body+=[line(label+'  ·  '+title+('，结束后保持全开。'if op=='play'else''),'aqua')]+nav()
            out[stem+'do/'+op]=body
    return out,more
def run(src=None,prefix=None):
    check()
    d=json.loads(model.read_text('utf8'));assert d==assemble()
    v=Volume(*bounds,src,prefix)
    spots=eyes(v)
    assert len(spots)==16 and len({r['key']for r in spots})==16
    out,more=make(d,spots)
    def key(k):
        u,w=k.split(':',1)
        return dataroot+u+'/functions/'+w+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src)
        names=set(z.namelist())
        start=prefix+'/'+dataroot+'yspire/functions/'
        read=lambda k:z.read(prefix+'/'+key(k)).decode('utf8').splitlines()
        paths={f[len(start):-11]for f in names if f.startswith(start)and f.endswith('.mcfunction')}
        exists=lambda k:prefix+'/'+key(k)in names
    else:
        assert not(folder/'session.lock').exists()
        root=folder/(dataroot+'yspire/functions')
        for k,t in out.items():file(folder/key(domain+k),t)
        read=lambda k:(folder/key(k)).read_text('utf8').splitlines()
        exists=lambda k:(folder/key(k)).is_file()
        paths={f.relative_to(root).as_posix()[:-11]for f in root.rglob('*.mcfunction')}
    assert paths==set(out)
    for k,lines in more.items():
        own=k=='ymy:spires'
        if not src:
            prior=[]if own else[q for q in read(k)if '/function ymy:spires"'not in q]
            file(folder/key(k),prior+lines)
        assert all(read(k).count(q)==1 for q in lines),k
        if own:assert read(k)==lines
    counts=Counter();commands=[];scheduled=set();cancelled=set()
    for k in sorted(out):
        lines=read(domain+k)
        assert lines==out[k]
        for st in lines:
            assert not re.search(r'\b(?:forceload|fill|kill|summon|setblock|clone|gamerule|scoreboard|time)\b',st)
            for hit in re.findall(r'(?:function |schedule clear )([\w:./]+)',st):
                assert exists(hit),(k,hit)
            if st.startswith('schedule function '):
                _,_,timer,n,policy=st.split()
                assert policy=='replace'and n==str(period)+'t'
                assert int(timer[-3:])==int(k[-3:])+1 and timer.startswith(domain+k[:2]+'t')
                scheduled.add(timer)
            if st.startswith('schedule clear '):cancelled.add(st.split()[2])
            if ' merge entity ' in st:
                assert any(selector(int(k[0]=='e'),g)in st for g in range(12,17)) and 'run data merge entity @s {view_range:'in st
            if st.startswith('particle'):
                params=st.split()
                p=V(params[6:9]if params[1]=='minecraft:dust'else params[2:5])
                assert np.linalg.norm(p-anchors[6*int(k[0]=='e')])<32. and st.endswith('force @a[distance=..50]')
            counts[st.split()[0]]+=1
            commands.append(k+' '+st+'\n')
    for k,lines in more.items():
        for st in lines:
            for hit in re.findall(r'/function ([\w:./]+)',st):
                assert exists(hit),hit
            commands.append(k+' '+st+'\n')
    assert counts['tp']==len(spots) and scheduled==cancelled and len(scheduled)==2*(steps-1)
    if src:z.close()
    details=dict(hash=hashlib.sha256(''.join(commands).encode()).hexdigest(),commands=len(commands),functions=len(out),region=v.report(),counts=dict(counts),
         stations=spots,ticks=period*steps,seconds=period*steps/20,frames=steps,timers=len(scheduled))
    if src:assert json.loads(json.dumps(details,allow_nan=False))==json.loads((work/'program.json').read_text('utf8'))
    save(work/('programzip.json'if src else'program.json'),details)
    print('PASS Spires commands','zip' if src else 'world',len(out),len(commands),dict(counts),details['hash'])
if __name__=='__main__':run(*sys.argv[1:])
