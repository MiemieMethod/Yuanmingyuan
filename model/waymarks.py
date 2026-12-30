"""Java 1.20.1 玩家自选步行指路。与三园数据包合装。无常驻 tick、load 或实体。"""
from walkroute import guard,WORLD,AUDIT,DEST,read
import re,json,math,hashlib,sys
from pathlib import Path
import nbtlib as nbt
def js(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def txt(s,color='gray',link=None,hover=None):
    p={'text':s,'color':color}
    if link:
        p['clickEvent']={'action':'run_command','value':'/function '+(link if ':'in link else 'ywalk:'+link)}
        p['hoverEvent']={'action':'show_text','contents':{'text':hover or s.strip(),'color':'gold'}}
    return p
def say(*t):
    return 'tellraw @s '+js(['',*t])
def bar(t,color='gold'):
    return 'title @s actionbar '+js(txt(t,color))
def pt(p):
    return f'{p[0]+.5} {p[1]} {p[2]+.5}'
def pos(p,d):
    return f'execute positioned {pt(p)} if entity @s[distance=..{d}] run '
def yaw(a,b):
    return int(math.degrees(math.atan2(a[0]-b[0],b[2]-a[2])))
def call(k):
    return 'function ywalk:'+k
def dust(x,y,z,c,size=1.2):
    return f'particle minecraft:dust {c} {size} {x:.2f} {y:.3f} {z:.2f} 0 0 0 0 1 force @s'
gold,green,cyan,red='1 0.73 0.13','0.16 1 0.58','0.05 0.88 1','1 0.21 0.05'
line,time,idx='ym16_line','ym16_time','ym16_at'
pack={}
def put(k,cmd):
    assert k not in pack and re.fullmatch('[a-z0-9_/]+',k)
    assert cmd and all(len(a.encode())<32767 and '\n'not in a for a in cmd)
    pack[k]='\n'.join(cmd)+'\n'
def menu(p):
    return 'menu' if p==1 else 'menu/'+str(p)
def onworld(k):
    return ['execute unless dimension minecraft:overworld run '+say(txt('请先回到主世界。','yellow')),'execute if dimension minecraft:overworld run '+call(k)]
objs=[line,time,idx]
setup=['scoreboard objectives add '+v+' dummy'for v in objs]
clean=['scoreboard players reset @s '+v for v in objs]
put('stop',clean+[bar('已收起路标','gray')])
put('timeout',clean+[say(txt('  路标已熄。可点上条消息里的“续亮”。  '),txt('重选','gold','menu'))])
pulses=['execute as @a[scores={'+time+'=1..}] at @s unless dimension minecraft:overworld run '+call('stop')]
def arrow(path,i,jumps):
    p=path[i]
    x,y,z=p[0]+.5,p[1]+.19,p[2]+.5
    if i in jumps:
        return [dust(x,y+h*.25,z,red,1.42) for h in range(4)]
    if i==len(path)-1:
        return [dust(x,y+h*.25,z,green,1.38) for h in range(5)]
    q=path[i+1]
    dx,dz=q[0]-p[0],q[2]-p[2]
    turning=i>0 and (dx!=p[0]-path[i-1][0]or dz!=p[2]-path[i-1][2])
    if turning and i>1 and i+2<len(path):
        # 连续锯齿转角的箭头取局部方向，避免在弧廊上每格出现一个直角。
        a,b=path[i-2],path[i+2]
        u,v=b[0]-a[0],b[2]-a[2]
        if max(abs(u),abs(v))<=3 and (u*u+v*v)>=8 and a[1]==b[1] and abs(u)==abs(v):
            turning=False
            dx,dz=u/math.hypot(u,v),v/math.hypot(u,v)
    if not turning and i%5:return [dust(x,y,z,gold,.95)]
    return [dust(x+(.25-.16*abs(l))*dx+.135*l*dz,y+.03,z+(.25-.16*abs(l))*dz-.135*l*dx,cyan,.83)for l in (0,1,-1,2,-2)]
def walk(r,k,page):
    j=r['no']
    key=str(2*j-1+k)
    opposite=str(2*j-k)
    path=r['paths'][k]
    n=len(path)-1
    jumps=r['jumps'][k]
    a,b=r['ends'][k],r['ends'][1-k]
    start,finish=r['ids'][k],r['ids'][1-k]
    top=f'{r["name"]}　{a} → {b}'
    put('go/'+key,onworld('begin/'+key))
    gate=[]
    if any(3588<=x<=3590 and 645<=z<=651 and 69<=y<77 for x,y,z in path):
        if (WORLD/'datapacks/three_gardens/data/ygate/functions/open.mcfunction').exists():
            gate=[say(txt('  铁扇合拢时，走到门前点　'),txt('开门　','green','ygate:open'),txt('看门扇　','gold','ygate:menu'),txt('恢复全开','aqua','ygate:reset'))]
    put('begin/'+key,[f'tp @s {pt(path[0])} {yaw(*path[:2])} 12',
      say(txt('  '+top,'gold'),txt(f'　{n} 格')),say(txt(r['tips'][k],'white')),say(txt(r['note'])),
      *gate,*setup,f'scoreboard players set @s {idx} 0',call('renew/'+key)])
    put('light/'+key,onworld('restart/'+key))
    put('restart/'+key,[*setup, f'execute unless score @s {line} matches {key} run scoreboard players set @s {idx} 0',call('renew/'+key)])
    put('renew/'+key,[f'scoreboard players set @s {line} {key}',f'scoreboard players set @s {time} 900',
      'schedule function ywalk:pulse 1t replace',say(txt('  续亮　','aqua','light/'+key,'就地再亮三分钟'),txt('回起点　','yellow','go/'+key),txt('收起　','gray','stop'),txt('图证　','green',f'ymy:geo/r{finish:04d}','读终点相关地物的资料卡'),txt('选路','gold',menu(page))),
      bar('循金点和青箭前行，绿柱处到达。'+('红柱前跳一级。' if jumps else ''))])
    pier=[]
    if j==199 and k==0 and (WORLD/'datapacks/three_gardens/data/ymy/functions/moon/r1.mcfunction').is_file():
        assert tuple(path[-1])==(2983,67,529)
        pier=[say(txt('  脚下就是第一程船埠　'),txt('看划法　','green','ymy:moon/r1'),txt('领航图　','aqua','ymy:moon/m1'),txt('对准水面　','gold','ymy:moon/d1'),txt('三程水路','yellow','ymy:moon'))]
    put('finish/'+key,[*clean,bar(f'抵达{b} · {n} 格','green'),
      say(txt(f'  已到{b}　','green'),txt('返程　','aqua','go/'+opposite),txt('图证　','yellow',f'ymy:geo/r{finish:04d}'),txt('选路　','yellow',menu(page)),txt('三园总目','gold','ymy:menu')),*pier])
    pulses.append(f'execute as @a[scores={{{line}={key},{time}=1..}}] at @s if dimension minecraft:overworld run '+call('show/'+key))
    # 每批只处理空间上相邻的一小段。站回原路任一点即可重新拾取进度。
    scan,show=[],[]
    for s in range(0,n+1,8):
        u=min(s+8,n+1)
        nearest=[]
        sparks=[]
        for i in range(s,u):
            p=path[i]
            nearest.append(pos(p,1.65)+f'scoreboard players set @s {idx} {i}')
            # 楼梯上不显远处另一层的标记。转角处只露出将要走到的几个标记。
            first=max(0,i-9)
            last=min(n,i+2)
            while first<i and abs(path[first][1]-p[1])>4:first+=1
            pre=f'execute if score @s {idx} matches {first}..{last} positioned {pt(p)} if entity @s[distance=..11] run '
            sparks.extend(pre+t for t in arrow(path,i,jumps))
        group=key+'/'+str(s//8)
        put('find/'+group,nearest)
        put('p/'+group,sparks)
        mid=path[(s+u-1)//2]
        scan.append(pos(mid,8)+call('find/'+group))
        show.append(f'execute if score @s {idx} matches {max(0,s-9)}..{min(u+1,n)} run '+call('p/'+group))
    for r0,i in enumerate(jumps):
        compass='西'if path[i+1][0]<path[i][0] else '东'
        show.append(pos(path[i],1.15)+bar(f'桥头第{r0+1}级 · 向{compass}跳上一级','red'))
    show.append(pos(path[-1],1.23)+call('finish/'+key))
    put('show/'+key,scan+show)
def install(rows):
    count=len(rows)
    per=5
    pages=math.ceil(count/per)
    for page in range(1,pages+1):
        guard()
        commands=[say(txt(f'  三园步行　{page} / {pages}　','gold'),txt('点起点出发，点地名查图证'))]
        for r in rows[(page-1)*per:page*per]:
            j=r['no']
            name=r['name']
            a,b=r['ends']
            commands.append(say(txt(f' {j:02} {name}  ','white',f'ymy:geo/r{r["ids"][0]:04d}',r['note']),
              txt(a+' → ','yellow','go/'+str(j*2-1),r['tips'][0]),txt('← '+b,'aqua','go/'+str(j*2),r['tips'][1]),txt(f'  {r["steps"]}格')))
            for k in (0,1):walk(r,k,page)
        commands.append(say(txt('  金点沿路　','gold'),txt('青箭示向　','aqua'),*([txt('红柱处跳　','red')] if any(any(r['jumps']) for r in rows) else []),txt('绿柱到达','green')))
        # 一行只显示邻页。另列每二十页的起始步线，减少长串页码挤走上方的解说。
        left=max(1,min(page-3,pages-6))
        def link(i,label):
            start=(i-1)*per
            tip=f'第 {i} 页　{start+1}–{min(count,start+per)} 段　'+rows[start]['name']
            return txt(label,'gold'if i==page else 'aqua',menu(i),tip)
        window=range(left,min(pages,left+6)+1)
        commands.append(say(link(1,' 首页 '),*(link(i,f' {i} ')for i in window),link(pages,' 末页 ')))
        idxs=range(1,pages+1,20)
        commands.append(say(txt(' 按段跳转　'),*(link(i,f' {(i-1)*per+1} ')for i in idxs)))
        commands.append(say(link(max(1,page-10),' ‹ 十页 '),link(min(pages,page+10),' 十页 ›　'),
            txt(' 收起　','gray','stop'),txt('总目','yellow','ymy:menu')))
        put(menu(page),commands)
    pulses.extend(['scoreboard players remove @a[scores={'+time+'=1..}] '+time+' 1',
          'execute as @a[scores={'+time+'=0}] run '+call('timeout'),
          'execute if entity @a[scores={'+time+'=1..}] run schedule function ywalk:pulse 4t replace'])
    put('pulse',pulses)
    dst=WORLD/'datapacks/three_gardens/data'
    home=dst/'ymy/functions/menu.mcfunction'
    new=say(txt('  三园步行  ','gold','ywalk:menu',f'{count} 段步行，去程和回程可单独选择'),txt(f'{count} 段双向路标　'),txt('收起','gray','ywalk:stop'))
    prev=[l for l in home.read_text('utf8').splitlines()if '/function ywalk:menu' not in l]
    codes='\n'.join(prev+[new])+'\n'
    for k,body in [('main',codes),*pack.items()]:
        guard()
        for ns,key in re.findall(r'function (ywalk|ymy):([a-z0-9_/]+)',body):
            if ns=='ywalk':assert key in pack,(k,key)
            else:assert (dst/f'ymy/functions/{key}.mcfunction').is_file(),(k,key)
    for j,(k,body) in enumerate(pack.items()):
        if j%128==0:guard()
        p=dst/f'ywalk/functions/{k}.mcfunction'
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(body,encoding='utf8',newline='\n')
    home.write_text(codes,encoding='utf8',newline='\n')
    assert len(list((dst/'ywalk/functions').rglob('*.mcfunction')))==len(pack)
    assert not list((dst/'ywalk').rglob('tick.json'))
    title='圆明园三园 · '+sys.argv[1]
    level=nbt.load(WORLD/'level.dat')
    level['Data']['LevelName']=nbt.String(title)
    level.save()
    assert str(nbt.load(WORLD/'level.dat')['Data']['LevelName'])==title
    report=dict(title=title,routes=count,directions=2*count,pages=pages,functions=len(pack),
       commands=sum(a.count('\n') for a in pack.values()),durationSeconds=180,
       hash=hashlib.sha256(js(sorted(pack.items())).encode()).hexdigest())
    (AUDIT/'waymarks.json').write_text(js(report),encoding='utf8')
    print(report)
if __name__=='__main__':
    guard()
    install(read(AUDIT/'walk-all.json'))
