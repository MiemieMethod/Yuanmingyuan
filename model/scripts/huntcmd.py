"""大水法鹿犬池按需收放水束，局部粒子演示运行三十秒。"""
from hunteyes import *
from volume import folder
from tour import text,visible,file,jsonstr
from feathercmd import button,line,dataroot
import zipfile,re
domain='yhunt:'
period=4
steps=600//period
def field(q):return ' '.join(str(k)for k in q)
def selector(g):
    return '@e[type=minecraft:block_display,tag=ymy_hunt50_group%d,distance=..0.15]'%(g+1)
def where(g):
    return 'execute in minecraft:overworld positioned '+field(anchors[g])+' '
def tip(title,k,c='aqua'):return button(title,domain+k,c)
def nav():
    return visible([tip('看水花 30 秒','play','yellow'),tip('只看角水','horn'),tip('只看犬水','dog'),tip('收水','dry','gray'),tip('全开','wet','green')])
def fmt(p):return ' '.join('%.4f'%v for v in p)
def rain(d,k):
    pts=[]
    for j,q in enumerate(d['streams']):
        a,b=V(q['start']),V(q['end'])
        high=q['group']==15
        # 水点与构件服从相同的抛物线。依程长放慢，便于分辨来向与去向。
        dur=19+q['seq'] if high else [8,14,11,16,9][q['seq']]
        for offset in ([0.,.333333,.666666]if high else[0.,.5]):
            t=(k/dur+.086*j+offset)%1.
            pts.append((a*(1-t)+b*t+Y*(t*(1-t)*q['power']),(k+j)%4!=0))
        if high:pts.append((b+Y*.058,False))
        elif (k+j)%3==1:pts.append((b+Y*.03,False))
    return ['particle minecraft:'+('dust 0.77 0.93 1 0.61'if blue else'splash')+' '+fmt(p)+' 0.032 0.022 0.032 0.011 '+('2'if blue else'3')+' force @a[distance=..54]' for p,blue in pts]
def make(d,spots):
    out={};more={}
    menu=[line('大水法  ·  鹿犬池','gold'),
      line('鹿角八道向外落，十犬各有一束向鹿。到池边先收水，从斜侧看姿态，再分两组开水。','white')]
    for j in range(0,len(spots),3):
        menu.append(visible([tip(it['title'],'at/'+it['key'],'yellow'if j in (0,6)else'aqua')for it in spots[j:j+3]]))
    menu+=[nav(),visible([button('沿两塔横穿','ywalk:go/563','green'),button('两端访石鱼','ywalk:go/1033','green'),tip('望远镜','glass','yellow'),button('三园总目','menu','white')]),
        line('池边水束为附近玩家共享。演示结束后保留水束，收水只影响鹿犬这一池。')]
    more['ymy:hunt']=menu
    link=visible([button('鹿犬池','hunt','gold'),tip('看角水','at/stag'),tip('看石鱼','at/eastfish','yellow')])
    for k in ['menu','s159','geo/g0796','geo/g0797','geo/g0798','geo/g1143','geo/g1286','geo/g1353']:
        more['ymy:'+k]=[link]
    out['glass']=['execute unless entity @s[nbt={Inventory:[{id:"minecraft:spyglass"}]}] run give @s minecraft:spyglass 1',
        line('手持望远镜，按住使用键放大。背包已有望远镜时不再发放。','aqua'),visible([button('鹿犬池','hunt')])]
    for j,t in enumerate(spots):
        prev=spots[j-1];nxt=spots[(j+1)%len(spots)]
        k='at/'+t['key']
        x,y,z=t['foot']
        out[k]=['execute unless dimension minecraft:overworld run '+line('请先回到主世界。','yellow'),
            'execute if dimension minecraft:overworld run function '+domain+'see/'+t['key']]
        out['see/'+t['key']]=['tp @s '+field([x+.5,y,z+.5,t['yaw'],t['pitch']]),
          line('大水法  ·  '+t['title'],'gold'),line(t['note'],'white')]
        if np.linalg.norm(V(t['foot'])-D)<52:out['see/'+t['key']].append(nav())
        out['see/'+t['key']].append(visible([tip('上一处','at/'+prev['key']),tip('下一处  '+nxt['title'],'at/'+nxt['key'],'yellow'),tip('望远镜','glass','green'),button('鹿犬池','hunt','white')]))
    me='@s[type=minecraft:player,distance=..54]'
    here=where(15)
    tests=[]
    for g in (15,16,17):
        tests+=['loaded '+field([int(np.floor(c))for c in anchors[g]]),'entity @e[type=minecraft:block_display,tag=ymy_hunt50_group%d,distance=..24,limit=1]'%(g+1)]
    ready=''.join('if '+p+' 'for p in tests)
    active='if loaded ~ ~ ~ if entity @a[distance=..54] if entity '+selector(15)+' '
    def tick(k):return domain+'t%03d'%k
    def show(g,on):
        setting='{view_range:'+('1.36' if on else '0.0')+'f}'
        return where(g)+'as '+selector(g)+' unless data entity @s '+setting+' run data merge entity @s '+setting
    for k in range(steps):
        out['t%03d'%k]=[here+active+'run function '+domain+'p%03d'%k]
        items=rain(d,k)
        if k+1<steps:items.append('schedule function '+tick(k+1)+' '+str(period)+'t replace')
        out['p%03d'%k]=items
    out['clear']=['schedule clear '+tick(k)for k in range(1,steps)]
    for op,label in [('wet','已打开十八道水束。'),('dry','已收起鹿角与犬口的水束。'),('horn','只看鹿角八道落水。'),('dog','只看十犬向鹿喷水。'),('play','水花演示约三十秒。')]:
        out[op]=[here+'unless entity '+me+' run '+line('请先到鹿犬池附近。','yellow'),
            here+'if entity '+me+' '+ready+'run function '+domain+'do/'+op]
        for i,p in enumerate(tests):
            out[op].append(here+'if entity '+me+' '+''.join('if '+q+' 'for q in tests[:i])+'unless '+p+' run '+line('请等水池载入后再点一次。','yellow'))
        body=['function '+domain+'clear']
        for g in (15,16,17):body.append(show(g,op in ('play','wet')or op==('horn'if g==15 else'dog')))
        if op=='play':body+=['function '+tick(0)]
        body+=[line('鹿犬池  ·  '+label,'aqua'),nav(),visible([button('鹿犬池','hunt','gold')])]
        out['do/'+op]=body
    return out,more
def run(src=None,prefix=None):
    check()
    d=json.loads(model.read_text('utf8'));assert d==assemble()
    data=json.loads((reference/'spots.json').read_text('utf8'))
    assert len(data)==15 and len({t[0]for t in data})==len(data)
    v=Volume(*bounds,src,prefix)
    spots=rows(v,data)
    out,more=make(d,spots)
    def key(k):
        u,w=k.split(':',1)
        return dataroot+u+'/functions/'+w+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src)
        names=set(z.namelist())
        start=prefix+'/'+dataroot+'yhunt/functions/'
        read=lambda k:z.read(prefix+'/'+key(k)).decode('utf8').splitlines()
        paths={f[len(start):-11]for f in names if f.startswith(start)and f.endswith('.mcfunction')}
        exists=lambda k:prefix+'/'+key(k)in names
    else:
        assert not(folder/'session.lock').exists()
        root=folder/(dataroot+'yhunt/functions')
        for k,t in out.items():file(folder/key(domain+k),t)
        read=lambda k:(folder/key(k)).read_text('utf8').splitlines()
        exists=lambda k:(folder/key(k)).is_file()
        paths={f.relative_to(root).as_posix()[:-11]for f in root.rglob('*.mcfunction')}
    assert paths==set(out)
    for k,lines in more.items():
        own=k=='ymy:hunt'
        if not src:
            prior=[]if own else[q for q in read(k)if '/function ymy:hunt"'not in q]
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
                assert any(selector(u)in st for u in (15,16,17)) and 'run data merge entity @s {view_range:'in st
            if st.startswith('particle'):
                params=st.split()
                p=V(params[6:9]if params[1]=='minecraft:dust'else params[2:5])
                assert np.linalg.norm(p-D)<27. and st.endswith('force @a[distance=..54]')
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
    print('PASS Dashuifa commands','zip' if src else 'world',len(out),len(commands),dict(counts),details['hash'])
if __name__=='__main__':run(*sys.argv[1:])
