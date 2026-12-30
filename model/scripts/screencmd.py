"""观水法二十机位与御座联动看水。演出顺序为游戏设计，水线复用存档同一套参数。"""
from screeneyes import *
from volume import folder
from tour import text,visible,file,jsonstr
from feathercmd import button,line,dataroot
import spirecmd as sp,huntcmd as ht,cascadecmd as ca
import zipfile,re
domain='yscreen:'
period=4
steps=600//period
seat=[4204.5,73.0625,689.5]
field=ht.field
where='positioned '+field(seat)+' '
viewer='@a[x=4204.5,y=73.0625,z=689.5,distance=..34]'
me='@s[type=minecraft:player,distance=..34]'
def tip(title,k,c='aqua'):return button(title,domain+k,c)
def nav():
    return [visible([tip('御座望鹿','at/seat','gold'),tip('望远镜','glass'),button('观水法','screen','white')]),
            visible([tip('齐开演示 30 秒','play','yellow'),tip('停演','stop','gray'),tip('全收','dry'),tip('全开','wet','green')])]
def rows():
    # 与各池独立菜单使用相同的合法锚点、选择器和原始可见距离。
    for g in (15,16,17):yield '鹿犬池',ht.anchors[g],ht.selector(g),1.36
    for g in range(12,16):yield '七级水帘',ca.anchors[ca.layer(g)],ca.selector(g),ca.ranges[ca.layer(g)]
    for a in (1,0):
        for g in range(12,17):
            j=sp.layer(a,g)
            yield '西东'[a]+'塔',sp.anchors[j],sp.selector(a,g),sp.ranges[j]
def tick(k):return domain+'t%03d'%k
def rain(k,h,c,s):
    # 分时聚焦，再同时亮出鹿犬、石龛和东西塔。没有生物、方块或流体更新。
    groups=[]
    if k<35 or k>=110:groups.append(ht.rain(h,k))
    if 35<=k<70 or k>=110:groups.append(ca.rain(c,k))
    if 70<=k<90 or k>=110:groups.append(sp.rain(s,1,round(k*4/5)))
    if 90<=k<110 or k>=110:groups.append(sp.rain(s,0,round(k*4/5)))
    take=1 if len(groups)==1 else 3
    return [q.split('force ')[0]+'force '+viewer for g in groups for q in g[k%take::take]]
def make(d,spots):
    out={};more={}
    menu=[line('观水法  ·  五扇石屏与铜鹤御座','gold'),
          line('先在御道看全景，再沿折栏登座。末行从同一块黄毯望北，视高按玩家站姿。','white')]
    for j in (0,5,10,15):
        menu.append(visible([tip(t['title'],'at/'+t['key'],'yellow'if j in(0,15)else'aqua') for t in spots[j:j+5]]))
    menu+=[visible([button('沿东栏入座','ywalk:go/1067','aqua'),button('从西阶回望','ywalk:go/1195','aqua'),button('盆树下起步','ywalk:go/683','aqua')]),
        line('在御座附近可联动四处水景。开关由附近玩家共享，水花顺序为游戏设计。','gray')]+nav()[1:]
    menu+=[visible([button('鹿犬池','hunt','gold'),button('两塔','spires','green'),button('七级水帘','cascade','aqua'),button('阶前双器','urn','yellow'),button('方塔盆树','obelisk','green'),button('总目','menu','white')])]
    more['ymy:screen']=menu
    link=visible([button('观水法','screen','gold'),tip('五扇石屏','at/front'),tip('御座望鹿','at/seat','yellow')])
    for k in ['menu','s159','geo/g0796','geo/g0799','geo/g1105','geo/g1183','geo/g1184','geo/g1243']:
        more['ymy:'+k]=[link]
    out['glass']=['execute unless entity @s[nbt={Inventory:[{id:"minecraft:spyglass"}]}] run give @s minecraft:spyglass 1',
        line('按住使用键放大。背包已有望远镜时不再发放。','aqua'),visible([button('观水法','screen')])]
    for j,t in enumerate(spots):
        prev=spots[j-1];nxt=spots[(j+1)%len(spots)]
        key=t['key'];x,y,z=t['foot']
        assert np.linalg.norm(V(t['foot'])-seat)<33
        out['at/'+key]=['execute unless dimension minecraft:overworld run '+line('请先回到主世界。','yellow'),
            'execute if dimension minecraft:overworld run function '+domain+'see/'+key]
        out['see/'+key]=['tp @s '+field([x+.5,y,z+.5,t['yaw'],t['pitch']]),
            line('观水法  ·  '+t['title'],'gold'),line(t['note'],'white')]+nav()+[
            visible([tip('上一处','at/'+prev['key']),tip('下一处  '+nxt['title'],'at/'+nxt['key'],'yellow'),button('七级水帘','cascade','white')])]
    tests=[]
    for label,pos,select,live in rows():
        point='positioned '+field(pos)+' '
        test='if loaded ~ ~ ~ if entity '+select[:-1]+',limit=1] '
        tests.append((label,point,test))
    ready=''.join(p+t for l,p,t in tests)
    def show(j,on):
        _,pos,select,live=list(rows())[j]
        v='{view_range:'+str(live if on else 0.)+'f}'
        return 'execute positioned '+field(pos)+' as '+select+' unless data entity @s '+v+' run data merge entity @s '+v
    models=[json.loads((tab/(key+'.json')).read_text('utf8'))for key in ('hunt','cascade','spires')]
    for k in range(steps):
        out['t%03d'%k]=['execute in minecraft:overworld '+where+'if entity '+viewer+' '+ready+'run function '+domain+'p%03d'%k]
        items=rain(k,*models)
        assert 38<=len(items)<=89,len(items)
        if k+1<steps:items.append('schedule function '+tick(k+1)+' '+str(period)+'t replace')
        out['p%03d'%k]=items
    out['clear']=['schedule clear '+tick(k)for k in range(1,steps)]
    for op,title in [('play','齐开演示'),('wet','四处全开'),('dry','四处全收'),('stop','停止本次演示')]:
        near='execute if dimension minecraft:overworld '+where+'if entity '+me+' '
        out[op]=['execute unless dimension minecraft:overworld run '+line('请先回到主世界。','yellow'),
           'execute if dimension minecraft:overworld '+where+'unless entity '+me+' run '+line('先到观水法御座附近。','yellow')]
        body=['function '+domain+'clear']
        if op!='stop':
            prior=''
            for label,point,test in tests:
                msg=line(label+'尚未载入。请在御座等候片刻，并确认模拟距离可覆盖六个区块外的水法。','yellow')
                out[op].append(near+prior+point+'unless loaded ~ ~ ~ run '+msg)
                out[op].append(near+prior+point+test.replace('if entity','unless entity')+'run '+msg)
                prior+=point+test
            body+=['function '+r+'clear' for r in ['yhunt:','ycascade:','yspire:e/','yspire:w/']]
            body+=[show(j,op!='dry')for j in range(len(tests))]
        out[op].append(near+(''if op=='stop'else ready)+'run function '+domain+'do/'+op)
        if op=='play':
            body+=['function '+tick(0),line('先看鹿犬，再抬眼看水帘。转头看东塔、西塔，最后四处同演，结束后保持水线全开。','white')]
        out['do/'+op]=body+[line('观水法  ·  '+title+'  ·  四处开关共用','aqua')]+nav()
    return out,more
def run(src=None,prefix=None):
    check()
    d=json.loads(model.read_text('utf8'));assert d==assemble()
    v=Volume(*bounds,src,prefix)
    spots=eyes(v)
    assert len(spots)==20 and len({r['key']for r in spots})==20
    out,more=make(d,spots)
    def key(k):
        u,w=k.split(':',1)
        return dataroot+u+'/functions/'+w+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src)
        names=set(z.namelist())
        start=prefix+'/'+dataroot+'yscreen/functions/'
        read=lambda k:z.read(prefix+'/'+key(k)).decode('utf8').splitlines()
        paths={f[len(start):-11]for f in names if f.startswith(start)and f.endswith('.mcfunction')}
        exists=lambda k:prefix+'/'+key(k)in names
    else:
        assert not(folder/'session.lock').exists()
        root=folder/(dataroot+'yscreen/functions')
        for k,t in out.items():file(folder/key(domain+k),t)
        read=lambda k:(folder/key(k)).read_text('utf8').splitlines()
        exists=lambda k:(folder/key(k)).is_file()
        paths={f.relative_to(root).as_posix()[:-11]for f in root.rglob('*.mcfunction')}
    assert paths==set(out)
    for k,lines in more.items():
        own=k=='ymy:screen'
        if not src:
            prior=[]if own else[q for q in read(k)if '/function ymy:screen"'not in q]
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
                assert any(select in st and ('positioned '+field(pos)+' ')in st for _,pos,select,_ in rows()) and 'run data merge entity @s {view_range:'in st
            if st.startswith('particle'):
                params=st.split()
                p=V(params[6:9]if params[1]=='minecraft:dust'else params[2:5])
                assert min(np.linalg.norm(p-pos)for _,pos,select,_ in rows())<52. and st.endswith('force '+viewer)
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
    print('PASS Screen commands','zip' if src else 'world',len(out),len(commands),dict(counts),details['hash'])
if __name__=='__main__':run(*sys.argv[1:])
