"""花神庙至武陵，双向行舟与陆路接驳。光点位于真水面上方，按全局浮点坐标取位。"""
from pathlib import Path
import json,re,sys,math
import waymarks as g
from waymarks import guard,idx,time,line,txt,say,pt,bar,dust,js
from walkroute import WORLD,AUDIT,ROOT,read
sys.path.append(str(ROOT/'scripts'))
import crossing63 as prior
from crossing63 import digest

def pin(p):
    x,y,z=p
    return f'{x:.3f} {y:.3f} {z:.3f}'
def near(p,d):
    return f'execute positioned {pin(p)} if entity @s[distance=..{d}] run '
def go(name):return 'function ymy:peach/'+name
def button(s,name='',color='aqua',hint=None):
    return txt('  '+s+'  ',color,'ymy:peach'+('/'+name if name else ''),hint)
def both(title,route,back=False,desc=None):
    return txt('  '+title+'  ','yellow'if not back else'green','go/'+str(route*2-1+int(back)),desc)
def world(f):
    return ['execute unless dimension minecraft:overworld run '+say(txt('请先回到主世界。','yellow')),
     'execute if dimension minecraft:overworld run '+go(f)]
def samples(ctrl):
    points=[];nodes=[]
    for a,b in zip(ctrl,ctrl[1:]):
        nodes.append(len(points))
        l=math.dist(a,b);n=math.ceil(l/1.7)
        assert a[1]==b[1]==66 and l>1.5
        points.extend([round(x+(y-x)*j/n,4) for x,y in zip(a,b)]for j in range(n))
    points.append(ctrl[-1])
    nodes.append(len(points)-1)
    return points,nodes
def light(pts,i,nodes):
    x,h,z=pts[i];h+=.43
    if i==len(pts)-1:return [dust(x,h+k*.22,z,g.green,1.5) for k in range(5)]
    if i%3 and i not in nodes:return [dust(x,h,z,g.gold,1.24)]
    p=pts[i];q=pts[i+1]
    dx,dz=[(q[j]-p[j])/math.dist(p,q) for j in [0,2]]
    # 以航向为轴，箭尖朝下一标，最大半幅小于半格。
    return [dust(x+(.36-.285*abs(a))*dx+a*.174*dz,h,z+(.36-.285*abs(a))*dz-a*.174*dx,g.cyan,1.13)for a in (0,-1,1,-2,2)]

def embark(folder,paths):
    track=read(folder/'wu-trial.json')['water']
    shore=track['shore'];ctrl=track['controls'];points,nodes=samples(ctrl)
    assert len(ctrl)==39 and track['length']==715.533 and track['width']>=3 and min(map(int,track['air']))>=4
    assert track['columns']==3373 and ctrl[0]==shore[0]['center'] and ctrl[-1]==shore[1]['center']
    assert paths[1747]['paths'][0][-1]==shore[0]['feet'] and paths[116]['paths'][0][-7:]==track['west'] and paths[116]['paths'][0][-1]==shore[1]['feet']
    assert paths[432]['paths'][0][-1]==paths[1747]['paths'][0][0] and paths[1746]['paths'][0][-1]==paths[1167]['paths'][0][0]
    assert all(max(abs(p[j]-q[j])for j in (0,2))<=1.701 for p,q in zip(points,points[1:]))
    assert all(math.dist(p,q)>24 for p in points[:1]for q in points[-1:])
    rows={};callbacks=[];modes={}
    def put(s,ops):
        k='peach'+('/'+s if s else '')
        assert ops and k not in rows and re.fullmatch(r'[a-z0-9_/]+',k)
        assert all(0<len(a.encode())<32767 and '\n'not in a for a in ops)
        rows[k]='\n'.join(ops)+'\n'
    take=txt('  取木船  ','green','ymy:boat/take','放船和划行都由你操作')
    stop=txt('  收起  ','gray','stop')
    visit=txt('  本卷新路  ','yellow','ymy:visits')
    put('',[say(txt('武陵春色  ·  一水穿山','gold'),txt('   行舟约 716 格，沿途自行掌舵。','white')),
      say(button('花神庙放舟','south','yellow'),button('北溪回舟','north'),take),
      say(txt('将到水阶。若已在船上，请先离船。接驳与航标是游览安排。')),
      say(txt('从水面接着划　','white'),button('去桃花洞','south/resume'),button('回花神庙','north/resume','yellow'),stop),
      say(txt('上船前　'),both('普济桥入庙',433),both('南门下水阶',1748),both('返回庙里',1748,True)),
      say(txt('上岸后　'),both('从北溪穿洞回池西',117,True),both('从池西到北溪',117)),
      say(txt('登山去　'),both('越石脊看东湾',1747),both('亭下临水',1168),both('回石脊',1747,True)),
      say(txt('看依据　'),txt('花神庙　','green','ymy:geo/r0353'),txt('桃花洞　','aqua','ymy:geo/r0274'),txt('小亭　','green','ymy:geo/r1606'),visit,txt('  总目  ','gold','ymy:menu'))])
    labels=('花神庙西水阶','桃花洞北溪')
    turns=[{1:'出水阶向左，转往东行',7:'沿北岸向东，近岸减速',9:'向右转南',13:'顺水向南，过桥前对准中线',19:'循水向西南',21:'转向西，随南岸行船',26:'靠近东口，收桨减速',28:'向西直穿石洞',30:'出洞即向右，绕石向北',33:'沿溪东北行，过小弯减速',36:'近水阶，向左收船'},
     {37:'离岸向右，缓缓掉向南面',35:'贴中线向西南，近石减速',33:'向左转东，洞口在前方',31:'对准青标，向东直穿石洞',28:'出东口，沿岸偏东北行',23:'沿岸东行，前方转向北',21:'减速向左转北',17:'直过桥孔，循水向北',14:'转弯前减速',12:'转向西北',9:'贴北岸向西',7:'前方渐转西南',3:'近水阶，减速向北'}]
    for k,key in enumerate(('south','north')):
        guard()
        s=shore[k];start,end=labels[k],labels[1-k]
        sig=-6401-k;rev=bool(k);pts=points[::-1]if rev else points
        ix=[len(points)-1-j for j in nodes]if rev else nodes
        assert [pts[j] for j in ix]==ctrl
        lead=key+'/';face=('南','东')[k];endface=('西','北')[k]
        put(key,world(lead+'start'))
        put(lead+'resume',world(lead+'here'))
        put(lead+'start',[f"tp @s {pt(s['feet'])} {s['yaw']} {s['pitch']}",
           say(txt(start+'  →  '+end,'gold')),say(txt('面向'+face+'，保持视角，手持木船对准水面放船，再登船。','white')),
           say(txt(('先向左转东，再向南绕过山嘴。洞内往西，出洞右转向北。','先向右转南，再向左转东穿洞。出洞沿水道北行。')[k])),
           go(lead+'here')])
        put(lead+'here',[*g.setup,f'scoreboard players set @s {line} {sig}',f'scoreboard players set @s {idx} -1',f'scoreboard players set @s {time} 900',
           'schedule function ywalk:pulse 1t replace',
           say(txt('  金点随水  ','gold'),txt('青箭示向  ','aqua'),txt('绿柱靠岸  ','green'),txt('仅自己可见，三分钟后熄灭。')),
           say(take,button('就地续亮',lead+'resume','yellow'),button('行舟图'),stop)])
        nextline=both('上岸后从北溪回池西',117,True) if not k else both('上岸后进花神庙',1748,True)
        put(lead+'end',[*g.clean,bar('抵达'+end+'，向'+endface+'靠岸','green'),
           say(txt('抵达'+end+'。','gold'),txt('朝'+endface+'面的石阶靠拢，停稳再离船。','white')),
           say(nextline,button('另选一程'),txt('  总目','gold','ymy:menu'))])
        callbacks.append(f'execute as @a[scores={{{line}={sig},{time}=1..}}] at @s if dimension minecraft:overworld run '+go(lead+'step'))
        steps=[]
        for a in range(0,len(pts),12):
            z=min(len(pts),a+12);center=pts[(a+z)//2]
            parts=[];tag=lead+'shine/'+str(a//12)
            for i in range(a,z):
                assert math.dist(pts[i],center)<11
                parts.extend(near(pts[i],14)+op for op in light(pts,i,ix))
            put(tag,parts);steps.append(near(center,26)+go(tag))
        signs=[]
        for j,hint in turns[k].items():
            p=ctrl[j];i=ix[j];radius=min(6.0,round(min(math.dist(p,x) for x in [pts[-1],pts[0]])*.61,1))
            assert radius>1
            steps.append(near(p,radius)+bar(hint,'aqua'))
            signs.append([j,i,hint,radius])
        # 终点检测落在水阶与靠岸格，先熄灯后给出走法。中途不改玩家位置与载具。
        steps.append(near(pts[-1],2.1)+go(lead+'end'))
        steps.append(f'execute if score @s {line} matches {sig} positioned {pt(shore[1-k]["feet"])} if entity @s[distance=..1.28] run '+go(lead+'end'))
        put(lead+'step',steps)
        assert [j[1] for j in signs]==sorted(j[1]for j in signs)
        modes[key]=dict(token=sig,shore=s,fromName=start,toName=end,signs=signs,indices=ix,sha=digest(pts))
    assert len(callbacks)==len(set(callbacks))==2
    assert all(('tp @s 'not in r or k.endswith('/start'))and 'setblock 'not in r and 'summon 'not in r for k,r in rows.items())
    for k,v in rows.items():
        for cmd in v.splitlines():
            if 'tellraw @s 'in cmd:json.loads(cmd.split('tellraw @s ',1)[1])
            if 'actionbar 'in cmd:json.loads(cmd.split('actionbar ',1)[1])
            if 'particle 'in cmd:assert cmd.endswith('force @s')
            for ns,name in re.findall(r'function ([a-z0-9_]+):([a-z0-9_/]+)',cmd):
                if ns=='ymy' and name.startswith('peach'):assert name in rows,(k,name)
    data=dict(modes=modes,positions=points,functions=len(rows),commands=sum(v.count('\n') for v in rows.values()),lights=len(points),callbacks=callbacks,hash=digest(sorted(rows.items())))
    print('PEACH',data['functions'],data['commands'],data['lights'],data['hash'])
    return rows,callbacks,data

shelves={'play':'戏台与场口','wuling':'武陵春色','palace':'宫门与前湖','lake':'九洲湖岸','west':'西路山房','fuhai':'福海','europe':'西洋楼','north':'北路山水','changchun':'长春园','qichun':'绮春园','timber':'殿内与阶廊','passage':'墙路与关口','hydro':'桥闸与水岸'}
def arrange(k,i):
    if i in (1662,1737,1740,1741,1742,1752):return 'play'
    by_key={'wuling':'wuling','wharf':'wuling','cloudsix':'lake','reedbend':'lake','dockwing':'passage','hallgarden':'qichun','gapwall':'hydro','westreach':'hydro','wellbank':'lake','177outsidepassage':'passage'}
    return by_key.get(k,re.sub(r'^\d+','',k))
def visits(rows,keys):
    out={};groups={k:[]for k in shelves}
    for k,i in keys.items():
        tag=arrange(k,i);groups[tag].append(i)
    assert sorted(sum(groups.values(),[]))==list(range(1658,len(rows)+1))
    def go(title,s,col='aqua',hint=None):return txt(' '+title+' ',col,'ymy:visits'+('/'+s if s else''),hint)
    def put(s,ops):
        k='visits'+('/'+s if s else'')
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
            top.append(say(go('全部地段','','gold'),txt('  收起路标  ','gray','stop'),button('一水穿山')))
            put(pg(n//5),top)
    home=[say(txt('桃花洞与三园戏台 · '+str(len(keys))+' 段   ','gold'),txt('按地段选路，去回可分选。'))]
    for j in range(0,len(parts),3):home.append(say(*parts[j:j+3]))
    home.append(say(txt('环路第 2,144 步  ','aqua','ymy:edges/lane'),txt('从墙门过桥看西沟树石  ','yellow','ymy:edges/maze'),txt('看图证','green','ymy:geo/r1958')))
    home.append(say(button('一水穿山'),txt('  全部步行   ','yellow','menu'),txt('  总目','gold','ymy:menu')))
    put('',home)
    found=[]
    for k,s in out.items():
        for body in s.splitlines():
            assert body.startswith('tellraw @s ')and len(body.encode())<32767
            json.loads(body.split(' @s ',1)[1])
            for ns,name in re.findall(r'function ([a-z0-9_]+):([a-z0-9_/]+)',body):
                if ns=='ymy'and name.startswith('visits'):assert name in out
                if ns=='ywalk'and name.startswith('go/'):found.append(int(name[3:]))
    assert sorted(found)==list(range(3315,len(rows)*2+1))
    return out,dict(groups=groups,pages=len(out)-1,index=jump,clicks=len(found),sha=digest(sorted(out.items())))

def edges(folder,paths):
    # 玩家选择时启用。过墙先后、到岸方向沿用实格核对的次序。
    data=read(folder/'spurs-trial.json')
    assert data==read(folder/'spurs-stage.json')==read(folder/'spurs-signed.json')
    cards=read(folder/'ground/register.json')
    assert [v['steps'] for v in data.values()]==[74,113,156,187,337]
    out={};cb=[];stop=txt('  收起  ','gray','stop')
    def put(k,ops):
        name='edges'+('/'+k if k else '')
        assert name not in out and re.fullmatch('[a-z0-9_/]+',name)
        assert all(0<len(op.encode())<32767 and '\n'not in op for op in ops)
        out[name]='\n'.join(ops)+'\n'
    def jump(s,key='',color='aqua',hint=None):
        return txt('  '+s+'  ',color,'ymy:edges'+('/'+key if key else ''),hint)
    def on(k):return 'function ymy:edges/'+k
    def view(s,n):
        assert cards[n-1].get('place')
        return txt(' '+s+' ','green',f'ymy:geo/g{n:04d}',cards[n-1]['note'])
    def page(n):return txt(' 图证 ','gray',f'ymy:geo/r{n:04d}',cards[n-1]['name'])
    home=[say(txt('过墙、过水、穿房  ','gold'),txt('五段往返走法。选方向到起点，选地名看实景。'))]
    records={}
    for j,(slug,r)in enumerate(data.items()):
        guard()
        n=r['steps'];l,m=r['ends']
        x,y=r['ids']
        home.append(say(txt(f'{r["name"]}   ','white',f'ymy:geo/r{y:04d}',r['note']),txt(f'{n} 步','gold'),
          jump('去',slug,'yellow',l+' → '+m),jump('回',slug+'_back','aqua',m+' → '+l)))
        for k in (0,1):
            pts=r['points'] if not k else r['points'][::-1]
            assert n==len(pts)-1 and pts[0]!=pts[-1]
            label=slug+('_back'if k else'')
            start,end=r['ends'][k],r['ends'][1-k]
            dest=r['ids'][1-k]
            token=-6411-2*j-k
            before=label+'/'
            rev=slug+(''if k else'_back')
            def world0(p):
                return ['execute unless dimension minecraft:overworld run '+say(txt('请先回到主世界。','yellow')),
                    'execute if dimension minecraft:overworld run '+on(before+p)]
            put(label,world0('begin'));put(before+'light',world0('here'))
            put(before+'begin',[f'tp @s {pt(pts[0])} {g.yaw(*pts[:2])} 11',
                say(txt(start+'  →  '+end,'gold'),txt(f'    {n} 步')),
                say(txt(r['note'] if not k else '循青箭反向走回'+end+'。沿线折角跟金点转向。','white')),on(before+'here')])
            put(before+'here',[*g.setup,f'scoreboard players set @s {line} {token}',f'scoreboard players set @s {idx} -1',
                f'scoreboard players set @s {time} 900','schedule function ywalk:pulse 1t replace',
                say(jump('续亮',before+'light','aqua','回到线上再亮三分钟'),jump('反向',rev,'yellow'),jump('换线'),page(dest),stop)])
            ending=[jump('返程',rev,'yellow'),jump('换线'),page(dest),stop]
            cam=cards[dest-1]['place']
            where=cam[:3]==pts[-1]
            if where:ending.insert(0,view('转身看实景',dest))
            if slug=='maze'and k:ending.insert(0,txt('  沿夹道北上  ','green','ymy:crossing/wall/resume'))
            put(before+'end',[*g.clean,bar('抵达'+end,'green'),say(txt('已到'+end+'。','gold'),*ending)])
            cb.append(f'execute as @a[scores={{{line}={token},{time}=1..}}] at @s if dimension minecraft:overworld run '+on(before+'step'))
            scan=[];show=[];seen=[]
            for a in range(0,n+1,12):
                b=min(a+12,n+1);tag=str(a//12);mid=pts[(a+b)//2]
                ls=[];gs=[]
                for i in range(a,b):
                    p=pts[i]
                    assert math.dist(p,mid)<8
                    # 同一脚位取自身。不到邻格时仍可续接因横移造成的短暂偏离。
                    ls.append(g.pos(p,.94)+f'scoreboard players set @s {idx} {i}')
                    prefix=f'execute if score @s {idx} matches {max(0,i-9)}..{min(n,i+2)} positioned {pt(p)} if entity @s[distance=..11] run '
                    gs.extend(prefix+op for op in g.arrow(pts,i,[]))
                    seen.append(i)
                put(before+'seek/'+tag,ls);put(before+'p/'+tag,gs)
                scan.append(g.pos(mid,9)+on(before+'seek/'+tag))
                show.append(f'execute if score @s {idx} matches {max(0,a-9)}..{min(n,b+1)} run '+on(before+'p/'+tag))
            put(before+'step',scan+show+[g.pos(pts[-1],.94)+on(before+'end')])
            assert seen==list(range(n+1))
            records[label]=dict(token=token,steps=n,fromXYZ=pts[0],toXYZ=pts[-1],ends=[start,end],pose=where,sha=digest(pts))
    home.extend([say(txt('东墙水口  '),view('东北闸',1769),view('东南闸',1770),view('北段双孔',1578),view('南段双孔',1579)),
        say(txt('近看  '),view('松风萝月横屋',1771),view('西沟树石',1958),view('清夏斋细水口',1979),view('水关横墙',1957)),
        say(jump('夹道第 2,144 步','lane','yellow'),txt('  两垣过水  ','aqua','ymy:crossing'),jump('方外观与外河','open'),stop)])
    put('',home)
    put('open',[say(txt('方外观与园外河道','gold')),
        say(view('西弯小桥',1229),view('西汊北口',1779),view('东汊北口',1780),page(1779)),
        say(both('由西汊到东汊',1278),both('由东汊到西汊',1278,True)),
        say(view('高水闸西来水',1961),view('高水闸东南来水',1962),view('弓河石涵',1865)),
        say(view('远瀛观西北角',1977),view('远瀛观东北角',1978),view('东七孔闸',739)),
        say(txt('两水头相对，可推断过墙。闸洞尺度与岸上走法仍有推拟。')),
        say(jump('五段接驳'),txt('  外河环路  ','yellow','ymy:circuit'),txt('  总目  ','gold','ymy:menu'))])
    pt0=data['maze']['points'][0]
    assert pt0==paths[1364]['paths'][0][808]==[3412,69,464]
    put('lane',['execute unless dimension minecraft:overworld run '+say(txt('请先回到主世界。','yellow')),
                'execute if dimension minecraft:overworld run '+on('stand')])
    put('stand',[f'tp @s {pt(pt0)} -166.5 3',say(txt('万花阵西夹道  ·  长春园顺行环路第 2,144 步','gold')),
        say(txt('西沟树石在墙后。转身向南找墙门，过桥后沿东岸向北回看。','white')),
        say(jump('过桥去看','maze','yellow'),view('直接到东岸',1958),txt('  沿夹道向北  ','aqua','ymy:crossing/wall/resume'),jump('换线'))])
    for k,v in out.items():
        for op in v.splitlines():
            for namespace,name in re.findall(r'function ([a-z0-9_]+):([a-z0-9_/]+)',op):
                if namespace=='ymy'and name.startswith('edges'):assert name in out
            if 'tellraw @s 'in op:json.loads(op.split('tellraw @s ',1)[1])
            if 'particle 'in op:assert op.endswith('force @s')
    assert len(set(cb))==10 and sum(m['steps'] for m in records.values())==1734
    return out,cb,dict(modes=records,functions=len(out),commands=sum(v.count('\n') for v in out.values()),callbacks=cb,hash=digest(sorted(out.items())))

def assemble(folder):
    observed=prior.routes(folder)
    assert len(observed)==1756
    orig=ROOT/'tmp/trial73/check'
    keys=read(orig/'route-key.json')
    currents=prior.course(observed,keys)
    assert currents==read(ROOT/'tmp/field73/west/ways.json')
    rows,cb,sm=prior.build(currents)
    proof=prior.test(currents,rows,cb,sm)
    trips,guide=prior.lanes(observed[:1657],keys)
    old=prior.oldloops(observed)
    r0,cb0,sm0=prior.earlier.build(old)
    c0=prior.earlier.test(old,r0,cb0,sm0)
    origin=ROOT/'tmp/trial74/check'if folder==AUDIT else folder
    current=read(origin/'route-key.json')
    r1,cb1,paddle=embark(origin,observed)
    fresh,catalog=visits(observed,current)
    r2,cb2,edge=edges(origin,observed)
    lines=[prior.earlier.entry(),prior.entry(),say(txt('  过墙过水    ','gold','ymy:edges'),txt('五段接驳，含晖园两闸与夹岸横屋  ›','aqua','ymy:edges')),say(txt('  两垣与横河  ','gold','ymy:lanes'),txt('111 段分区旧路  ›','aqua','ymy:lanes')),
        say(txt('  一水穿山    ','gold','ymy:peach'),txt('从花神庙放舟过桃花洞   ›','aqua','ymy:peach')),
        say(txt('  桃花洞与三园戏台  ','gold','ymy:visits'),txt('99 段新路，查走法与图证   ›','aqua','ymy:visits'))]
    scripts={**r0,**rows,**trips,**r1,**fresh,**r2}
    assert len(scripts)==sum(map(len,[r0,rows,trips,r1,fresh,r2]))
    assert len(cb+cb0+cb1+cb2)==len(set(cb+cb0+cb1+cb2))==26
    records={'crossing':proof,'lanes':guide,'circuit':c0,'long':old['long'],'short':old['short'],'lane-key':keys,'route-key':current,'visits':catalog,'peach':paddle,'edges':edge}
    for k in ['crossing','lanes','circuit','short','long']:assert json.loads(js(records[k]))==read(orig/(k+'.json')),k
    for k in ['short','long']:
        v=read(origin/(k+'.json'));base=records[k]
        for field in base:
            if field!='markers':assert base[field]==v[field]
        hit=[2144,1958,'万花阵西沟墙内树石']
        assert v['markers']==base['markers'] and hit not in v['markers']
        assert v['points'][2144]==[3412,69,464] and read(origin/'ground/register.json')[1957]['place'][:3]==[3438,69,456]
        records[k]=v
    return records,observed,scripts,cb0+cb+cb1+cb2,lines
def main():
    guard()
    trial=sys.argv[1]=='test'
    folder=(ROOT/'tmp'/sys.argv[2]/'check') if trial else AUDIT
    if trial:assert folder.parent.name in ('trial74',)
    else:assert folder.name=='audit74'and WORLD.parent.name=='edition74'
    records,paths,scripts,callbacks,links=assemble(folder)
    if not trial:
        expect=ROOT/'tmp/trial74/check'
        for k,v in records.items():assert json.loads(g.js(v))==read(expect/(k+'.json')),k
        home=WORLD/'datapacks/three_gardens/data/ymy/functions'
        menu=home/'menu.mcfunction'
        assert menu.is_file()and (home/'geo/r0771.mcfunction').is_file()
        for num,(k,s)in enumerate(scripts.items()):
            if num%100==0:guard()
            f=home/(k+'.mcfunction')
            assert f.resolve().is_relative_to(home)
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_text(s,encoding='utf8',newline='\n')
        existing=[ln for ln in menu.read_text('utf8').splitlines()if not any('/function ymy:'+n in ln for n in ('circuit','lanes','crossing','peach','visits','edges'))]
        menu.write_text('\n'.join(existing+links)+'\n',encoding='utf8',newline='\n')
        g.pulses.extend(callbacks)
        g.install(paths)
    for k,s in records.items():
        if trial and k in ('route-key','short','long'):continue
        (folder/(k+'.json')).write_text(g.js(s),encoding='utf8')
    print('checked',len(scripts),'functions',len(callbacks),'switches',len(links),'menu lines',records['visits']['pages'],'new sections',records['visits']['clicks']//2,flush=True)
if __name__=='__main__':main()
