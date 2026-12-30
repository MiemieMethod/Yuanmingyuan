"""六处接岸与湖上行舟。陆路在实测踏脚处交接，水路只作引导，不改水体。"""
from pathlib import Path
import sys,json,math,re
from walkroute import ROOT,WORLD,AUDIT,read
sys.path.append(str(ROOT/'scripts'))
import peach64 as old, waymarks as g
from waymarks import guard,idx,time,line,txt,say,pt,bar,dust,js
from crossing63 import digest
N=ROOT/'tmp/trial74/check'
O=ROOT/'tmp/trial75/check'
def prefix(folder):
    guard()
    main=read(O/'all-1865.json')
    assert len(main)==1865
    if folder!=O:assert main==read(folder/'walk-all.json')
    data,seen,scripts,cb,menu=old.assemble(N)
    assert main[:1756]==seen and len(scripts)==7002
    assert read(N/'wu-trial.json')==read(O/'wu-trial.json')
    for k,q in data.items():
        assert json.loads(js(q))==read(N/(k+'.json')),k
    data['visits-key']=data.pop('route-key')
    data['route-key']=read(O/'route-key.json')
    for tag in ['short','long']:assert json.loads(js(data[tag]))==read(O/(tag+'.json')),tag
    return data,main,scripts,cb,menu
shelves={'shore':'登岸短路','ring':'四岸登临','palace':'宫门与前湖','lake':'九洲湖岸','west':'西路山房','fuhai':'福海','europe':'西洋楼','north':'北路山水','changchun':'长春园','qichun':'绮春园','timber':'殿内与阶廊','passage':'墙路与关口','hydro':'桥闸与水岸'}
def arrange(k,i):
    if i in (1846,1852,1853,1857,1859,1860,1861):return 'shore'
    if k.startswith('ring') or i==1862:return 'ring'
    if i in (1847,1848,1849,1850,1851,1863,1864,1865):return 'hydro'
    if i==1854:return 'north'
    if k.endswith('passage'):return 'passage'
    return re.sub(r'^\d+','',k)
def btn(s,key='',color='aqua',hint=None):return txt(' '+s+' ',color,'ymy:sail'+('/'+key if key else ''),hint)
def call(k):return 'function ymy:sail/'+k
def guarded(k):
    return ['execute unless dimension minecraft:overworld run '+say(txt('请先回到主世界。','yellow')),
            'execute if dimension minecraft:overworld run '+call(k)]
def ashore(rows,keys):
    out={};groups={k:[]for k in shelves}
    for k,i in keys.items():
        tag=arrange(k,i);groups[tag].append(i)
    assert sorted(sum(groups.values(),[]))==list(range(1757,len(rows)+1))
    def go(title,s,col='aqua',hint=None):return txt(' '+title+' ',col,'ymy:ashore'+('/'+s if s else''),hint)
    def put(s,ops):
        k='ashore'+('/'+s if s else'')
        assert k not in out and re.fullmatch('[a-z0-9_/]+',k)
        out[k]='\n'.join(ops)+'\n'
    groups={k:ids for k,ids in groups.items()if ids}
    parts=[];jump={}
    for k,ids in groups.items():
        def pg(j):return k if j==0 else k+'/'+str(j)
        guard()
        parts.append(go(shelves[k]+' '+str(len(ids)),k,'yellow'if len(parts)%2==0 else'aqua',rows[ids[0]-1]['name']))
        for n in range(0,len(ids),5):
            sub=ids[n:n+5];nextbuttons=[]
            if n>0:nextbuttons.append(go('上一页',pg(n//5-1)))
            if n+5<len(ids):nextbuttons.append(go('下一页',pg(n//5+1)))
            top=[say(txt(shelves[k]+'   '+str(n//5+1)+' / '+str(math.ceil(len(ids)/5))+'　','gold'),go('选地段',''),*nextbuttons),
                say(txt('点行向出发，点地名看图证，停留可读走法。'))]
            for j in sub:
                r=rows[j-1];a,b=r['ids'];m,o=r['ends']
                assert j==r['no']
                jump[j]=pg(n//5)
                top.append(say(txt(f' {j} ','gray'),txt(r['name']+' ','white',f'ymy:geo/r{a:04d}',r['note']),
                    txt(' 去 ','yellow','go/'+str(2*j-1),m+' → '+o+'。'+r['tips'][0]),
                    txt(' 回 ','aqua','go/'+str(2*j),o+' → '+m+'。'+r['tips'][1]),
                    txt(' '+str(r['steps'])+' 步','green',f'ymy:geo/r{b:04d}',o)))
            top.append(say(go('全部地段','','gold'),txt('  收起路标  ','gray','stop'),btn('行舟图')))
            put(pg(n//5),top)
    home=[say(txt('六处接岸与湖上行舟 · '+str(len(keys))+' 段   ','gold'),txt('按地段选路，去回可分选。'))]
    for j in range(0,len(parts),3):home.append(say(*parts[j:j+3]))
    home.append(say(old.both('西夹道至万花阵北垣',1834),old.both('沿分水冈过问津西洞',1832)))
    home.append(say(btn('行舟图'),txt('  全部步行   ','yellow','menu'),txt('  总目','gold','ymy:menu')))
    put('',home)
    found=[]
    for k,s in out.items():
        for body in s.splitlines():
            assert body.startswith('tellraw @s ')and len(body.encode())<32767
            json.loads(body.split(' @s ',1)[1])
            for ns,name in re.findall(r'function ([a-z0-9_]+):([a-z0-9_/]+)',body):
                if ns=='ymy'and name.startswith('ashore'):assert name in out
                if ns=='ywalk'and name.startswith('go/'):found.append(int(name[3:]))
    assert sorted(found)==sorted(list(range(3513,len(rows)*2+1))+[3667,3663])
    return out,dict(groups=groups,pages=len(out)-1,index=jump,clicks=len(found)-2,shortcuts=[1834,1832],sha=digest(sorted(out.items())))

titles={'mirror':'平湖秋月 ↔ 蓬岛瑶台','lotus':'蓬岛瑶台 ↔ 篷舟','yulong':'篷舟 ↔ 御舟','south':'御舟 ↔ 平湖秋月','moon':'问月楼 ↔ 凤麟洲','jade':'凤麟洲 ↔ 鉴碧亭','reed':'祠南大洲 ↔ 东小洲'}
evidence={
'mirror':('蓬岛瑶台在湖中。登岛走正阶，放船用东侧缓岸。',580),
'lotus':('按旧画的舟形布置篷舟，泊位与靠岸处为游览所拟。',1249),
'yulong':('御舟与篷舟为画中船式。先在前踏站稳，再上甲板。',592),
'south':('由御舟南舷绕回平湖秋月，岸上循殿前路可达正殿。',502),
'moon':('有问月楼至凤麟洲乘渡的记载。所走水线与停船点为推拟。',989),
'jade':('鉴碧亭在水中，桥位未定。此程绕岛西侧，慢行过窄口。',861),
'reed':('旧图可见水隙与两洲。只作短渡，不据此添桥或定古埠。',1654)}
def turntext(p,q):
    v=(math.degrees(math.atan2(q[0]-p[0],p[2]-q[2]))%360)
    return ['北','东北','东','东南','南','西南','西','西北'][math.floor((v+22.5)/45)%8]
def guide(folder,routes):
    data=read(O/'sail-trial.json')
    assert data==read(O/'sail-stage.json')==read(O/'sail-signed.json')
    assert data['count']==14 and data['length']==6711.362 and data['width']>=2.2 and data['air']>=3
    shore=read(O/'transfer-trial.json')
    assert shore==read(O/'transfer-stage.json')==read(O/'transfer-signed.json')
    docks=shore['depart'];ports=data['ports']
    assert len(docks)==10 and set(ports)==set(docks)
    assert len(shore['path'])==168
    for k,no in docks.items():
        assert routes[no-1]['paths'][0][0]==ports[k]['feet']
    legs={s['key']:s for s in data['routes']}
    rows={};callbacks=[];labels={}
    def put(s,ops):
        k='sail'+('/'+s if s else '')
        assert ops and k not in rows and re.fullmatch(r'[a-z0-9_/]+',k)
        assert all(0<len(a.encode())<32767 and '\n' not in a for a in ops)
        rows[k]='\n'.join(ops)+'\n'
    take=txt(' 取木船 ','green','ymy:boat/take','手持木船，朝水面放下，再登船')
    stop=txt(' 收起 ','gray','stop')
    land=txt(' 登岸短路 ','yellow','ymy:ashore/shore')
    top=txt(' 总目 ','gold','ymy:menu')
    def geo(k):
        n=evidence[k][1]
        return txt(' 图证 ','green',f'ymy:geo/r{n:04d}',evidence[k][0])
    def road(dest,reverse=False,label=None):
        no=docks[dest];r=routes[no-1];d=int(reverse)
        return txt(' '+(label or ('从岸上来'if d else'上岸步行'))+' ','yellow'if not d else'aqua','light/'+str(no*2-1+d),
            '只点亮脚下路线，原地起步。'+r['tips'][d])
    def portstart(k):
        return btn(ports[legs[k]['origin']]['name'],k,'yellow','前往放船处，再手动划船。')
    def options(k):
        if k=='aisle':return [btn('步行到放船处','east/resume','yellow','沿正阶走向院内，经东侧回到南岸。')]
        available=[btn('去'+ports[q['dest']]['name'],j+'/resume','aqua','原地点亮水路，自己操舟')for j,q in legs.items()if q['origin']==k]
        assert 1<=len(available)<=2
        return available
    home=[say(txt('六处接岸  ·  行舟图　','gold'),txt('选水程，自己掌舵。'))]
    for i,(k,title) in enumerate(titles.items()):
        a=legs[k];b=legs[k+'_r']
        home.append(say(txt('福海  ' if i==0 else '绮春  ' if i==4 else '北路  'if i==6 else '　　  ','gray'),
            btn(title,'leg/'+k,'aqua'if i%2 else'yellow',evidence[k][0]),txt(' 约 '+str(round(a['length']))+' 格')))
    home.append(say(btn('如何行舟','help','green'),take,land,stop,top))
    put('',home)
    put('help',[say(txt('行舟与登岸','gold')),
        say(txt('选岸名会把你送到水边。先离船，再传送。','white')),
        say(txt('取木船放入水面，登船后循金点划行，青箭指路，绿柱示岸。')),
        say(txt('靠岸减速，离船后沿绿柱上岸。选择步行或原地续航可接着走。')),
        say(txt('镜中阁正阶只上岸。绕过东院到另一处放船，步行 167 步。')),
        say(txt('三分钟后灯熄，点续航可再亮。转弯请提前收桨。')),
        say(txt('水程按实测通道规划，不代表清代固定航线。')),
        say(btn('行舟图'),btn('两阶之间','east/resume'),land,take,stop,top)])
    for k,title in titles.items():
        a=legs[k];b=legs[k+'_r'];N1=a['origin'];N2=b['origin']
        put('leg/'+k,[say(txt(title+'　','gold'),txt(str(round(a['length']))+' 格  /  '+str(round(b['length']))+' 格')),
            say(txt(evidence[k][0],'white'),geo(k)),
            say(txt('前往岸上放船　'),portstart(k),portstart(k+'_r')),
            say(txt('原地续航　'),btn('往'+ports[a['dest']]['name'],k+'/resume'),btn('往'+ports[b['dest']]['name'],k+'_r/resume')),
            say(txt('从岸上接来　'),old.both(ports[N1]['name'],docks[N1],True),old.both(ports[N2]['name'],docks[N2],True)),
            say(txt('自行放船。行舟中请用续航，选岸名前请先离船。')),
            say(btn('行舟图'),btn('说明','help','green'),take,land,stop,top)])
    for k,no in docks.items():
        a=ports[k]
        put('shore/'+k,[say(txt(a['name']+'　','gold'),road(k),take),
            say(txt('原地接续　'),*options(k)),say(btn('行舟图'),btn('如何行舟','help','green'),*([btn('返回正阶','porch/resume')] if k=='peng' else []),land,stop)])
    def pulse(key,token):
        assert -6520<token<=-6501
        callbacks.append(f'execute as @a[scores={{{line}={token},{time}=1..}}] at @s if dimension minecraft:overworld run '+call(key+'/step'))
        return [*g.setup,f'scoreboard players set @s {line} {token}',f'scoreboard players set @s {idx} -1',f'scoreboard players set @s {time} 900',
           'schedule function ywalk:pulse 1t replace']
    headcount=0
    for i,(k,v)in enumerate(legs.items()):
        guard()
        src=v['origin'];dst=v['dest'];a=v['launch'];b=v['landing']
        tag=k+'/';token=-6501-i;page='leg/'+k.split('_')[0]
        assert a['feet']==ports[src]['feet'] and b['feet']==ports[dst]['feet']
        pts,nodes=old.samples(v['controls'])
        assert [pts[r]for r in nodes]==v['controls']
        assert all(.01<math.dist(x,y)<1.701 for x,y in zip(pts,pts[1:]))
        assert abs(sum(math.dist(x,y) for x,y in zip(pts,pts[1:]))-v['length'])<.002
        start=a['name'];end=b['name']
        face=a['direction'];landward={'东':'西','西':'东','南':'北','北':'南'}[b['direction']]
        put(k,guarded(tag+'start'))
        put(tag+'resume',guarded(tag+'here'))
        put(tag+'start',[f"tp @s {pt(a['feet'])} {a['yaw']} {a['pitch']}",say(txt('在'+start+'放船','gold'),txt('  面向'+face+'，保持视角，对准水面放船。','white')),call(tag+'here')])
        put(tag+'here',[*pulse(k,token),say(txt(start+'  →  '+end+'  ','gold'),txt(str(round(v['length']))+' 格')),
            say(txt('循金点和青箭划行，靠近绿柱收桨。三分钟后灯熄。')),
            say(take,btn('原地续航',tag+'resume','yellow'),btn('水程',page),btn('行舟图'),stop)])
        put(tag+'end',[*g.clean,bar(end+'在'+landward+'侧，减速靠岸','green'),
            say(txt('将到'+end+'　','gold'),txt('朝'+landward+'靠拢，停稳后离船。','white')),
            call('shore/'+dst)])
        steps=[]
        for a0 in range(0,len(pts),12):
            z=min(len(pts),a0+12);center=pts[(a0+z)//2]
            parts=[];name=tag+'shine/'+str(a0//12)
            for j in range(a0,z):
                assert math.dist(pts[j],center)<11
                parts.extend(old.near(pts[j],14)+op for op in old.light(pts,j,nodes))
            put(name,parts);steps.append(old.near(center,26)+call(name))
        # 对缓弯省去提示，避免同一处转向文字在近距离重叠。
        hints=[]
        for j,n in enumerate(nodes[1:-1],1):
            p=pts[n];p0=pts[nodes[j-1]];p2=pts[nodes[j+1]]
            u,w=(math.atan2(b[2]-a[2],b[0]-a[0])for a,b in ((p0,p),(p,p2)))
            deg=math.degrees((w-u+math.pi)%(2*math.pi)-math.pi)
            if abs(deg)<12 or min(math.dist(p,pts[0]),math.dist(p,pts[-1]))<7:continue
            if hints and math.dist(hints[-1]['position'],p)<9:continue
            hint=('慢行，'if abs(deg)>30 else'')+('右转'if deg>0 else'左转')+'往'+turntext(p,p2)
            hints.append(dict(index=n,position=p,hint=hint))
            steps.append(old.near(p,4.4)+bar(hint,'aqua'))
        steps.append(old.near(pts[-1],2.1)+call(tag+'end'))
        steps.append(f'execute if score @s {line} matches {token} positioned {pt(b["feet"])} if entity @s[distance=..1.28] run '+call(tag+'end'))
        put(tag+'step',steps)
        headcount+=len(pts)
        labels[k]=dict(token=token,title=v['title'],length=v['length'],src=src,dst=dst,hints=hints,nodes=nodes,points=len(pts),sha=digest(pts))
    # 转岸脚程保留实测转角，地面金点不越过高差。前往放船头不需要传送。
    for reverse,key in enumerate(('east','porch')):
        forward=not reverse
        target='peng' if forward else 'aisle'
        tag=key+'/';token=-6515-reverse
        seq=shore['path'] if forward else shore['path'][::-1]
        end=ports[target]['name']
        put(tag+'resume',guarded(tag+'here'))
        put(tag+'here',[*pulse(key,token),
            say(txt('镜中阁两阶之间　167 步','gold'),txt('  正阶 → 东侧放船处' if forward else'  东侧 → 正阶','white')),
            say(txt('从正阶往北，转东绕过院落，再往南下到水边。' if forward else '循东岸往北，沿院内路向西，再往南下正阶。')),
            say(btn('原地续亮',tag+'resume','yellow'),btn('反向','porch/resume'if forward else 'east/resume'),btn('行舟图'),stop)])
        put(tag+'end',[*g.clean,bar('到了'+end,'green'),call('shore/'+target)])
        parts=[]
        for j,p in enumerate(seq):
            parts.extend(g.pos(p,10)+op for op in g.arrow(seq,j,[]))
        parts.append(g.pos(seq[-1],.96)+call(tag+'end'))
        put(tag+'step',parts)
    assert len(callbacks)==len(set(callbacks))==16
    for k,v in rows.items():
        assert ('tp @s ' not in v or k.endswith('/start'))and all(z not in v for z in ('summon ','setblock ','kill ','fill ','ride '))
        for cmd in v.splitlines():
            if 'tellraw @s ' in cmd:json.loads(cmd.split('tellraw @s ',1)[1])
            if 'actionbar ' in cmd:json.loads(cmd.split('actionbar ',1)[1])
            if 'particle ' in cmd:assert cmd.endswith('force @s')
            for ns,key in re.findall(r'function ([a-z0-9_]+):([a-z0-9_/]+)',cmd):
                if ns=='ymy'and key.startswith('sail'):assert key in rows,(k,key)
    proof=dict(routes=labels,lights=headcount,transfer=shore['steps'],landings=docks,functions=len(rows),commands=sum(v.count('\n') for v in rows.values()),callbacks=callbacks,sha=digest(sorted(rows.items())))
    return rows,callbacks,proof
def assemble(folder):
    data,paths,scripts,callbacks,menu=prefix(folder)
    rows,cb,water=guide(folder,paths)
    fresh,book=ashore(paths,data['route-key'])
    assert len(set(scripts)|set(rows)|set(fresh))==len(scripts)+len(rows)+len(fresh)
    scripts.update(rows);scripts.update(fresh)
    callbacks+=cb
    assert len(callbacks)==len(set(callbacks))==42
    menu+=[say(txt('  湖上行舟    ','gold','ymy:sail'),txt('福海、凤麟洲与祠南诸洲   ›','aqua','ymy:sail')),
       say(txt('  六处接岸    ','gold','ymy:ashore'),txt('109 段新路与水岸图证    ›','aqua','ymy:ashore'))]
    seen=set();stack=['sail','ashore']
    while stack:
        k=stack.pop()
        if k in seen:continue
        seen.add(k)
        if k not in rows and k not in fresh:continue
        cmd=scripts[k]
        todo=set(re.findall(r'function ymy:([a-z0-9_\/]+)',cmd))
        if 'schedule function ywalk:pulse' in cmd:todo.add('/'.join(k.split('/')[:2])+'/step')
        stack.extend(todo-seen)
    assert (set(rows)|set(fresh))<=seen,sorted((set(rows)|set(fresh))-seen)[:12]
    data.update(sail=water,ashore=book)
    return data,paths,scripts,callbacks,menu
def main():
    guard()
    trial=sys.argv[1]=='test'
    folder=O if trial else AUDIT
    if not trial:assert folder.name=='audit75'and WORLD.parent.name=='edition75'
    records,paths,scripts,callbacks,links=assemble(folder)
    if not trial:
        for k,v in records.items():assert json.loads(js(v))==read(O/(k+'.json')),k
        home=WORLD/'datapacks/three_gardens/data/ymy/functions'
        menu=home/'menu.mcfunction'
        assert menu.is_file()and (home/'geo/r1990.mcfunction').is_file()
        for j,(k,s)in enumerate(scripts.items()):
            if j%100==0:guard()
            f=home/(k+'.mcfunction')
            assert f.resolve().is_relative_to(home)
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_text(s,encoding='utf8',newline='\n')
        existing=[ln for ln in menu.read_text('utf8').splitlines()if not any('/function ymy:'+n in ln for n in ('circuit','lanes','crossing','peach','visits','edges','sail','ashore'))]
        menu.write_text('\n'.join(existing+links)+'\n',encoding='utf8',newline='\n')
        g.pulses.extend(callbacks)
        # 路标收束时提示对应实测站位。启动只发送导航文字。
        ids={str(n*2):k for k,n in records['sail']['landings'].items()}
        ids['54']='barge'
        raw=g.put
        def add(key,commands):
            if key.startswith('finish/')and key.split('/')[1] in ids:
                commands=commands+[call('shore/'+ids[key.split('/')[1]])]
            raw(key,commands)
        g.put=add
        g.install(paths)
        g.put=raw
    for k,s in records.items():
        if trial and k in ('route-key','short','long'):continue
        if trial and k not in ('sail','ashore'):assert json.loads(js(s))==read(O/(k+'.json')),k
        else:(folder/(k+'.json')).write_text(js(s),'utf8')
    print('PASS',len(scripts),len(callbacks),len(links),records['ashore']['pages'],records['ashore']['clicks'],records['sail']['lights'],records['sail']['commands'],records['sail']['sha'],records['ashore']['sha'])
if __name__=='__main__':main()
