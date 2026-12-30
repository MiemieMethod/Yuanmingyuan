"""大水法背龛和七级水帘。只改四组水线的显示距离，并用有界粒子流表现翻水。"""
from cascadeeyes import *
from volume import folder
from tour import text,visible,file,jsonstr
from feathercmd import button,line,dataroot
import zipfile,re
domain='ycascade:'
period=4
steps=600//period
modes={'dry':('收水',[]),'mouth':('只看狮口',[12]),'lip':('只看盘沿',[13]),'falls':('水帘和落点',[14,15]),'wet':('全开',[12,13,14,15]),'play':('演示三十秒',[12,13,14,15])}
def field(q):return ' '.join(str(k)for k in q)
def fmt(p):return ' '.join('%.4f'%v for v in p)
def layer(g):return {12:6,13:7,14:8,15:9}[g]
def selector(g,first=False):
    return '@e[type=minecraft:block_display,tag=%s_group%d,tag=%s_part%d,distance=..0.15%s]'%(ns,layer(g)+1,ns,g,',limit=1'if first else'')
def at(g=12):return 'positioned '+field(anchors[layer(g)])+' '
def tip(title,k,c='aqua'):return button(title,domain+k,c)
def nav():
    return [visible([tip('收水','dry','gray'),tip('狮口','mouth'),tip('盘沿','lip','yellow'),tip('水帘','falls'),tip('全开','wet','green')]),
            visible([tip('试水 30 秒','play','yellow'),tip('望远镜','glass'),button('七级水帘','cascade','white')])]
def rain(d,k):
    pts=[]
    for q in d['streams']:
        i,j=q['i'],q['j']
        p=np.array(q['points'])
        if i==0:
            if (k+j)%2:continue
            pts.append((p[(k+j*3)%6+1],True))
            continue
        if ((2*i+j)+k)%3:continue
        duration=q['duration']
        t=((k*period/20)/duration+.21571*j+.313*i)%1.
        # 每股取折线上的实际水点，纵向时标由起止前后位置反推。
        z=(1-t)*p[0,2]+t*p[-1,2]
        a=V([np.interp(z,p[:,2],v)for v in p.T]);a[2]+=.111
        pts.append((a,True))
        if (j+k)%2==0:pts.append((p[-1]+[0,.143,.017],False))
    assert 52<=len(pts)<=70,len(pts)
    return ['particle minecraft:'+('dust 0.79 0.94 1 0.65'if blue else 'splash')+' '+fmt(p)+' 0.02 0.018 0.022 0.006 '+('2'if blue else '4')+' force @a[distance=..76]'for p,blue in pts]
def make(d,spots):
    out={};more={}
    menu=[line('大水法  ·  七级水帘','gold'),line('先选石岸上的一处视点。可以单看狮口、盘口和水帘，收水后能看清七盘的边沿。附近玩家共用开关。','white')]
    for j in (0,5,10):
        menu.append(visible([tip(it['title'],'at/'+it['key'],'yellow'if j==0 else'aqua')for it in spots[j:j+5]]))
    menu+=nav()+[visible([button('鹿犬池','hunt','gold'),button('东西双塔','spires','green'),
         button('沿池走','ywalk:go/1033','yellow'),button('总目','menu','white')]),
         line('七级据记述，正面据铜版第十五图。两处盘沿被水束遮住，盘深、级差和喷高为推拟。')]
    more['ymy:cascade']=menu
    link=visible([button('七级水帘','cascade','gold'),tip('狮首','at/mouth'),tip('看叠盘','at/profile','yellow')])
    for k in ['menu','s159','geo/g0796','geo/g0799']:
        more['ymy:'+k]=[link]
    out['glass']=['execute unless entity @s[nbt={Inventory:[{id:"minecraft:spyglass"}]}] run give @s minecraft:spyglass 1',
        line('按住使用键放大。背包已有望远镜时不再发放。','aqua'),visible([button('七级水帘','cascade')])]
    for j,t in enumerate(spots):
        prev=spots[j-1];nxt=spots[(j+1)%len(spots)]
        key=t['key'];x,y,z=t['foot']
        out['at/'+key]=['execute unless dimension minecraft:overworld run '+line('请先回到主世界。','yellow'),
            'execute if dimension minecraft:overworld run function '+domain+'see/'+key]
        out['see/'+key]=['tp @s '+field([x+.5,y,z+.5,t['yaw'],t['pitch']]),
            line('大水法  ·  '+t['title'],'gold'),line(t['note'],'white')]+nav()+[
            visible([tip('上一处','at/'+prev['key']),tip('下一处  '+nxt['title'],'at/'+nxt['key'],'yellow'),button('双塔','spires','gold')])]
    halo='@s[type=minecraft:player,distance=..62]'
    tests=[at(g)+'if loaded ~ ~ ~ if entity '+selector(g,True)+' 'for g in range(12,16)]
    ready=''.join(tests)
    def tick(k):return domain+'t%03d'%k
    def show(g,on):
        setting='{view_range:'+str(ranges[layer(g)]if on else 0.)+'f}'
        return 'execute '+at(g)+'as '+selector(g)+' unless data entity @s '+setting+' run data merge entity @s '+setting
    for k in range(steps):
        out['t%03d'%k]=['execute in minecraft:overworld '+at()+'if entity @a[distance=..62] '+ready+'run function '+domain+'p%03d'%k]
        items=rain(d,k)
        if k+1<steps:items.append('schedule function '+tick(k+1)+' '+str(period)+'t replace')
        out['p%03d'%k]=items
    out['clear']=['schedule clear '+tick(k)for k in range(1,steps)]
    for op,(title,enabled)in modes.items():
        near='execute if dimension minecraft:overworld '+at()+'if entity '+halo+' '
        out[op]=['execute unless dimension minecraft:overworld run '+line('请先回到主世界。','yellow'),
           'execute if dimension minecraft:overworld '+at()+'unless entity '+halo+' run '+line('请先到大水法南岸。','yellow'),
           near+ready+'run function '+domain+'do/'+op]
        for i,test in enumerate(tests):
            out[op].append(near+''.join(tests[:i])+at(i+12)+'unless entity '+selector(i+12,True)+' run '+line('请等水帘载入后再点一次。','yellow'))
        body=['function '+domain+'clear']
        for g in range(12,16):body.append(show(g,g in enabled))
        if op=='play':body+=['function '+tick(0)]
        out['do/'+op]=body+[line('七级水帘  ·  '+title+('，结束后保持全开。'if op=='play'else''),'aqua')]+nav()
    return out,more
def run(src=None,prefix=None):
    check()
    d=json.loads(model.read_text('utf8'));assert d==assemble()
    v=Volume(*bounds,src,prefix)
    spots=eyes(v)
    assert len(spots)==15 and len({r['key']for r in spots})==15
    out,more=make(d,spots)
    def key(k):
        u,w=k.split(':',1)
        return dataroot+u+'/functions/'+w+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src)
        names=set(z.namelist())
        start=prefix+'/'+dataroot+'ycascade/functions/'
        read=lambda k:z.read(prefix+'/'+key(k)).decode('utf8').splitlines()
        paths={f[len(start):-11]for f in names if f.startswith(start)and f.endswith('.mcfunction')}
        exists=lambda k:prefix+'/'+key(k)in names
    else:
        assert not(folder/'session.lock').exists()
        root=folder/(dataroot+'ycascade/functions')
        for k,t in out.items():file(folder/key(domain+k),t)
        read=lambda k:(folder/key(k)).read_text('utf8').splitlines()
        exists=lambda k:(folder/key(k)).is_file()
        paths={f.relative_to(root).as_posix()[:-11]for f in root.rglob('*.mcfunction')}
    assert paths==set(out)
    for k,lines in more.items():
        own=k=='ymy:cascade'
        if not src:
            prior=[]if own else[q for q in read(k)if '/function ymy:cascade"'not in q]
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
                assert int(timer[-3:])==int(k[-3:])+1 and timer.startswith(domain+'t')
                scheduled.add(timer)
            if st.startswith('schedule clear '):cancelled.add(st.split()[2])
            if ' merge entity ' in st:
                assert any(selector(g)in st and at(g)in st for g in range(12,16)) and 'run data merge entity @s {view_range:'in st
            if st.startswith('particle'):
                params=st.split()
                p=V(params[6:9]if params[1]=='minecraft:dust'else params[2:5])
                assert np.linalg.norm(p-anchors[6])<32. and st.endswith('force @a[distance=..76]')
            counts[st.split()[0]]+=1
            commands.append(k+' '+st+'\n')
    for k,lines in more.items():
        for st in lines:
            for hit in re.findall(r'/function ([\w:./]+)',st):
                assert exists(hit),hit
            commands.append(k+' '+st+'\n')
    assert counts['tp']==len(spots) and scheduled==cancelled and len(scheduled)==(steps-1)
    if src:z.close()
    details=dict(hash=hashlib.sha256(''.join(commands).encode()).hexdigest(),commands=len(commands),functions=len(out),region=v.report(),counts=dict(counts),
         stations=spots,ticks=period*steps,seconds=period*steps/20,frames=steps,timers=len(scheduled))
    if src:assert json.loads(json.dumps(details,allow_nan=False))==json.loads((work/'program.json').read_text('utf8'))
    save(work/('programzip.json'if src else'program.json'),details)
    print('PASS Cascade commands','zip' if src else 'world',len(out),len(commands),dict(counts),details['hash'])
if __name__=='__main__':run(*sys.argv[1:])
