"""谐奇趣两池。只响应手动点选。共享水束可分开收放，逐段挑水不常驻。"""
from fountaineyes import *
from volume import folder
from tour import text,visible,file,jsonstr
from feathercmd import button,line,dataroot
from shipdetail import corner
import zipfile,re
domain='yxie:'
period=4
steps=600//period
maxnear=41
def field(q):return ' '.join(str(k)for k in q)
def slot(g):
    return (1 if g=='s'else 3)
def selector(g):
    return '@e[type=minecraft:block_display,tag=ymy_xie49_group%d,distance=..0.1]'%(slot(g)+1)
def where(g):
    return 'execute in minecraft:overworld positioned '+field(anchors[slot(g)])+' '
def name(g):return '南池石鱼' if g=='s' else '北池三盘'
def tip(title,k,c='aqua'):return button(title,domain+k,c)
def nav(g):
    return visible([tip('看水花 30 秒',g+'/play','yellow'),tip('收起水束',g+'/dry','gray'),tip('恢复水束',g+'/wet','aqua'),button('谐奇趣','xie','green')])
def fmt(p):return ' '.join('%.4f'%v for v in p)
def rain(d,g,k):
    pts=[]
    def drop(u,tag,bright=False):
        a=V(tag['start']);b=V(tag['end'])
        h=tag['peak']
        p=a*(1-u)+b*u
        p[1]=h-(sqrt(max(0,h-a[1]))*(1-u)-sqrt(max(0,h-b[1]))*u)**2
        pts.append((p,bright))
    if g=='s':
        a=V(d['features']['stone']['口心']);b=V(d['features']['column'])
        for j in range(6):
            t=(k/14.+j/6)%1.
            p=a+(b-a)*(2.*t-t*t)+at(k*.35+j*1.83,.151,0.)
            pts.append((p,True))
    for j,tag in enumerate(d['streams']):
        if tag['key'][0]!=g:continue
        # 各股水依自己的落差和行程递进，时长按游戏中的可见性放慢。
        n={10:17,19:13,20:14,21:15}[tag['group']]
        for r in ([0,.25,.5,.75] if g=='s' else [0,.5]):
            drop((k/n+.072*j+r)%1,tag,(k+j)%3!=0)
        if tag['group']!=21 and (g=='s' or (k+j)%2==0):pts.append((V(tag['end'])+Y*.043,False))
    result=[]
    for p,glint in pts:
        what='dust 0.74 0.91 1 0.63' if glint else 'splash'
        result.append('particle minecraft:'+what+' '+fmt(p)+' 0.034 0.025 0.034 0.012 '+('2' if glint else '3')+' force @a[distance=..41]')
    return result
def make(d,spots):
    out={};more={}
    menu=[line('谐奇趣  ·  从南池到北水法','gold'),
        line('南面的石鱼向上翻尾，水从仰口升起。沿楼到北面，找出四尾铜鱼、四座小塔和花冠。','white')]
    for lo,hi in [(0,3),(3,5),(5,7),(7,10),(10,12)]:
        menu.append(visible([tip(it['title'],'at/'+it['key'],'aqua' if lo<5 else 'yellow')for it in spots[lo:hi]]))
    menu+=[visible([button('登楼去北池','ywalk:go/977','green'),button('穿券门回南池','ywalk:go/979','green')]),
       visible([tip('领取望远镜','glass','gold'),button('北面铜版','copper/n02','yellow'),button('三园总目','menu','white')]),
       line('到池边点「收起水束」静看造型。试喷仅演示此处的主景，水束状态与附近玩家共享。')]
    more['ymy:xie']=menu
    link=visible([button('谐奇趣两池','xie','gold'),tip('翻尾石鱼','at/fish'),tip('三盘水景','at/inner','yellow')])
    for k in ['menu','s074','s155','s156','geo/g0766','geo/g0767']:
        more['ymy:'+k]=[link]
    out['glass']=['execute unless entity @s[nbt={Inventory:[{id:"minecraft:spyglass"}]}] run give @s minecraft:spyglass 1',
        line('手持望远镜，按住使用键即可放大。有望远镜时不会重复发放。','aqua'),visible([button('谐奇趣','xie')])]
    for j,t in enumerate(spots):
        prev=spots[j-1];nxt=spots[(j+1)%len(spots)]
        k='at/'+t['key']
        x,y,z=t['foot']
        out[k]=['execute unless dimension minecraft:overworld run '+line('请先回到主世界。','yellow'),
            'execute if dimension minecraft:overworld run function '+domain+'see/'+t['key']]
        out['see/'+t['key']]=['tp @s '+field([x+.5,y,z+.5,t['yaw'],t['pitch']]),
          line('谐奇趣  ·  '+t['title'],'gold'),line(t['note'],'white'),nav(t['group']),
          visible([tip('上一处','at/'+prev['key']),tip('下一处  '+nxt['title'],'at/'+nxt['key'],'yellow'),tip('领取望远镜','glass','green')])]
    for g in ['s','n']:
        base=g+'/'
        me='@s[type=minecraft:player,distance=..41]'
        here=where(g);who=selector(g)
        active='if loaded ~ ~ ~ if entity @a[distance=..41] if entity '+who+' '
        def tick(k):return domain+g+'/t%03d'%k
        def show(on):
            value=(('1.26' if g=='s' else '0.89') if on else '0.0')+'f'
            setting='{view_range:'+value+'}'
            return 'execute as '+who+' unless data entity @s '+setting+' run data merge entity @s '+setting
        for k in range(steps):
            suffix=base+'t%03d'%k
            out[suffix]=[here+active+'run function '+domain+base+'p%03d'%k]
            items=rain(d,g,k)
            if k+1<steps:items.append('schedule function '+tick(k+1)+' '+str(period)+'t replace')
            out[base+'p%03d'%k]=items
        out[base+'clear']=['schedule clear '+tick(k)for k in range(1,steps)]
        for op,label in [('wet','已恢复水束。'),('dry','已收起主景的细水束。'),('play','正在演示水花，约半分钟后结束。')]:
            out[base+op]=[here+'unless entity '+me+' run '+line('请到'+name(g)+'附近再试。','yellow'),
                here+'unless entity '+me+' run '+visible([button('谐奇趣','xie')]),
                here+'if entity '+me+' unless entity '+who+' run '+line('请等池中细件载入后再试。'),
                here+'if entity '+me+' if entity '+who+' run function '+domain+base+'do/'+op]
            body=['function '+domain+base+'clear',show(op!='dry')]
            if op=='play':body+=['function '+tick(0)]
            body+=[line(name(g)+'  ·  '+label,'aqua'),nav(g)]
            out[base+'do/'+op]=body
    return out,more
def run(src=None,prefix=None):
    check()
    d=json.loads(model.read_text('utf8'));assert d==assemble()
    data=json.loads((reference/'spots.json').read_text('utf8'))
    assert len(data)==12 and len({t[0]for t in data})==len(data)
    v=Volume(*bounds,src,prefix)
    spots=rows(v,data)
    out,more=make(d,spots)
    def key(k):
        u,w=k.split(':',1)
        return dataroot+u+'/functions/'+w+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src)
        names=set(z.namelist())
        start=prefix+'/'+dataroot+'yxie/functions/'
        read=lambda k:z.read(prefix+'/'+key(k)).decode('utf8').splitlines()
        paths={f[len(start):-11]for f in names if f.startswith(start)and f.endswith('.mcfunction')}
        exists=lambda k:prefix+'/'+key(k)in names
    else:
        assert not(folder/'session.lock').exists()
        root=folder/(dataroot+'yxie/functions')
        for k,t in out.items():file(folder/key(domain+k),t)
        read=lambda k:(folder/key(k)).read_text('utf8').splitlines()
        exists=lambda k:(folder/key(k)).is_file()
        paths={f.relative_to(root).as_posix()[:-11]for f in root.rglob('*.mcfunction')}
    assert paths==set(out)
    for k,lines in more.items():
        own=k=='ymy:xie'
        if not src:
            prior=[]if own else[q for q in read(k)if '/function ymy:xie"'not in q]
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
                assert int(timer[-3:])==int(k[-3:])+1 and timer[5]==k[0]
                scheduled.add(timer)
            if st.startswith('schedule clear '):cancelled.add(st.split()[2])
            if ' merge entity ' in st:
                assert selector(k[0])in st and 'run data merge entity @s {view_range:'in st
            if st.startswith('particle'):
                params=st.split()
                p=V(params[6:9]if params[1]=='minecraft:dust'else params[2:5])
                assert np.linalg.norm(p-V(anchors[slot(k[0])]))<25. and st.endswith('force @a[distance=..41]')
            counts[st.split()[0]]+=1
            commands.append(k+' '+st+'\n')
    for k,lines in more.items():
        for st in lines:
            for hit in re.findall(r'/function ([\w:./]+)',st):
                assert exists(hit),hit
            commands.append(k+' '+st+'\n')
    assert counts['tp']==len(spots) and scheduled==cancelled and len(scheduled)==(steps-1)*2
    if src:z.close()
    details=dict(hash=hashlib.sha256(''.join(commands).encode()).hexdigest(),commands=len(commands),functions=len(out),region=v.report(),counts=dict(counts),
         stations=spots,ticks=period*steps,seconds=period*steps/20,frames=steps,timers=len(scheduled))
    if src:assert json.loads(json.dumps(details,allow_nan=False))==json.loads((work/'program.json').read_text('utf8'))
    save(work/('programzip.json'if src else'program.json'),details)
    print('PASS Xieqiqu commands','zip' if src else 'world',len(out),len(commands),dict(counts),details['hash'])
if __name__=='__main__':run(*sys.argv[1:])
