"""只在本人点击问路时查脚格。四门入亭及反向路标从同一份步行表读出。"""
from mazepath import *
from tour import visible,text,file,jsonstr
from ingame import pick,heading
import re
BASE='datapacks/three_gardens/data/'
def tag(s,link,c='aqua'):
    a=text(s,c);a['clickEvent']=dict(action='run_command',value='/function '+link)
    return a
def w(s,k,c='aqua'):return tag('  '+s+'  ','ywalk:go/'+str(k),c)
def m(s,key,c='aqua'):return tag('  '+s+'  ','ymaze:'+key,c)
def emit(s,c='gray'):return visible([text('  '+s,c)])
def compile(tree):
    nodes=tree['table'];places=tree['routes']
    commands={}
    def put(ns,name,lines):
        key=ns+':'+name
        assert key not in commands and len(lines)>0 and max(map(lambda l:len(l.encode()),lines))<32000
        commands[key]=lines
    def add(name,lines):put('ymaze',name,lines)
    def both(s,t):
        # 输入是点击者，真正执行时重新取当前维度和位置
        add(s,['execute as @s at @s if dimension minecraft:overworld run function ymaze:'+t,
            'execute as @s at @s unless dimension minecraft:overworld run '+emit('请先回主世界。','yellow')])
    def link():return visible([m('就地问路','hint','gold'),pick('换门','maze'),tag('  收路标  ','ywalk:stop','gray')])
    menu=[heading('万花阵  ·  四门入亭'),
        emit('入阵不亮路标。想找路就原地问一次。','white'),emit('「随路标」从门前重新出发，「出阵」从亭心出发。')]
    for j,(label,name)in enumerate(zip('snwe','南北西东')):
        way=places[j]
        assert way['id']==73+j
        num=145+2*j
        menu.append(visible([m(name+'门入阵',label,'gold'),w('随路标',num),w('出阵',num+1,'green'),text(str(way['length'])+' 步','gray')]))
        both(label,'start/'+label)
        path=way['points'];x,y,z=path[0];u,_,v=path[1]
        # 面向门内，首步不预告该往哪一侧折。
        yaw={'s':180,'n':0,'w':-90,'e':90}[label]
        add('start/'+label,['execute if entity @s[scores={ym16_time=1..}] run function ywalk:stop',
          f'tp @s {x+.5} {y} {z+.5} {yaw} 1',emit(name+'门入阵　沿矮墙找阵心亭。','gold'),
          emit('走到亭心再点问路，便知是否到达。'),link()])
    menu.extend([link(),visible([w('西环阶',479),w('东环阶',481),w('南桥到北林',459)]),
        visible([w('板桥',483),w('腰果池',485),w('上冈',487),pick('亭图证','geo/r0778','green'),pick('总目','menu')])])
    put('ymy','maze',menu)
    both('hint','point')
    goals=['ym29_x','ym29_y','ym29_z','ym29_way']
    start=['scoreboard objectives add '+g+' dummy'for g in goals]
    start+=['execute store result score @s '+g+' run data get entity @s Pos['+str(j)+'] '+('16'if j==1 else '1') for j,g in enumerate(goals[:3])]
    start+=['scoreboard players set @s ym29_way -1']
    bands=defaultdict(list)
    for x,y,z,dist,d,*near in nodes:
        assert d==4 or nodes[near[d]][3]+1==dist
        f=int(math.floor(16*y))
        bands[z].append((x,f-9,f+9,d))
    verify={}
    grouped={}
    pieces=0
    bound=0
    def match(lo,hi):return str(lo)if lo==hi else str(lo)+'..'+str(hi)
    # 将同一排的直路合并，按 Z 坐标分组。上下重叠的北楼分别验脚面高度。
    for z,entries in sorted(bands.items()):
        row=[]
        entries.sort(key=lambda t:t[1:]+(t[0],))
        for x,lo,hi,d in entries:
            if row and row[-1][1]+1==x and row[-1][2:]==[lo,hi,d]:
                row[-1][1]=x
            else:row.append([x,x,lo,hi,d])
        grouped[z]=row
        pieces+=len(row);bound=max(bound,len(row))
        seq=[]
        for x,X,y,Y,d in row:
            seq.append(f'execute if score @s ym29_x matches {match(x,X)} if score @s ym29_y matches {match(y,Y)} run scoreboard players set @s ym29_way {d}')
            for u in range(x,X+1):
                for h in range(y,Y+1):
                    index=(u,h,z)
                    assert index not in verify
                    verify[index]=d
        add('row/'+str(z),seq)
    allz=sorted(bands)
    for a in range(0,len(allz),14):
        part=allz[a:a+14]
        section='band/'+str(a//14)
        start.append(f'execute if score @s ym29_z matches {part[0]}..{part[-1]} run function ymaze:{section}')
        add(section,[f'execute if score @s ym29_z matches {z} run function ymaze:row/{z}'for z in part])
    for j,(dx,dz)in enumerate(D):
        name=['北','东','南','西'][j]
        direction=['Z 减小','X 增大','Z 增大','X 减小'][j]
        out=['title @s actionbar '+jsonstr(text('向'+name+'   '+direction,'gold'))]
        # particle 坐标在玩家本人脚边，粒子自行消散。
        for u,v in [(.18,0),(.39,0),(.60,0),(.81,0),(1.02,0),(.805,.168),(.805,-.168),(.582,.334),(.582,-.334)]:
            xx,zz=u*dx+v*dz,u*dz-v*dx
            out.append(f'particle minecraft:dust 0.12 0.94 0.79 1.32 ~{xx:.3f} ~0.58 ~{zz:.3f} 0 0 0 0 1 force @s')
        out.append(visible([text('  向'+name+'一步　','gold'),text(direction+'  ','white'),m('再问','hint'),pick('四门','maze')]))
        add('compass/'+str(j),out)
        start.append('execute if score @s ym29_way matches '+str(j)+' run function ymaze:compass/'+str(j))
    start.append('execute if score @s ym29_way matches 4 run '+visible([text('  已到亭心　','gold'),text('向南看花栏，向北出亭。','white'),pick('选门出阵','maze')]))
    start.append('execute if score @s ym29_way matches -1 run '+visible([text('  请站到阵内平路或台阶中央再试。','yellow'),m('再问','hint'),pick('选门','maze')]))
    start.extend('scoreboard players reset @s '+g for g in goals)
    add('point',start)
    assert len(verify)==len(nodes)*19
    for x,y,z,dist,d,*near in nodes:assert verify[(x,int(y*16),z)]==d
    report=dict(reachable=len(nodes),bands=math.ceil(len(allz)/14),rowCount=len(grouped),spans=pieces,maximum=bound,checked=len(verify),
      commands=sum(map(len,commands.values())),functions=len(commands),digest=digest(jsonstr(commands).encode()))
    return commands,report
def run(src=None,tag=None):
    check()
    tree=get(work/'connections.json')
    commands,report=compile(tree)
    def pathname(name):
        k,p=name.split(':')
        return BASE+k+'/functions/'+p+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src)
        read=lambda p:z.read(tag+'/'+p).decode('utf8').splitlines()
        exists=lambda p:tag+'/'+p in z.namelist()
    else:
        read=lambda p:(folder/p).read_text('utf8').splitlines()
        exists=lambda p:(folder/p).is_file()
    for n,seq in commands.items():
        if not src:file(folder/pathname(n),seq)
        assert seq==read(pathname(n)),(n,seq[:1])
    # 从三个不同入口及附近地物卡打开四门选择。无常驻函数，没有定时命令。
    jump=visible([pick('万花阵　','maze','gold'),m('就地问路','hint'),w('南桥穿阵',459)])
    entries=['menu','s076','s154','geo/g0778','geo/g0777','geo/g0779','geo/g0781','geo/g0782']
    for k in entries:
        p=pathname('ymy:'+k)
        body=read(p)
        if not src:file(folder/p,[q for q in body if q!=jump]+[jump])
        assert read(p).count(jump)==1
    calls=defaultdict(set)
    seen={'ymy:maze'};todo=list(seen)
    for n,seq in commands.items():
        for line in seq:
            assert 'schedule ' not in line and '@a'not in line
            for t in re.findall(r'function ([a-z_]+:[a-z0-9_/]+)',line):
                if t in commands:calls[n].add(t)
                else:assert t.startswith(('ywalk:','ymy:'))and exists(pathname(t)),(n,t)
    while todo:
        for e in calls[todo.pop()]-seen:seen.add(e);todo.append(e)
    assert set(commands)==seen
    report['links']=sum(map(len,calls.values()))
    if src:
        z.close()
        assert report==get(work/'hint.json')
    print('PASS Maze hint','zip' if src else 'world',report)
    dump(work/('hint-zip.json' if src else 'hint.json'),report)
if __name__=='__main__':run(*sys.argv[1:])
