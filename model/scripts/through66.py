"""明春门至万花阵北垣。三条独立步线，点选一处才传送，沿途仅给方向。"""
import sys
from pathlib import Path
_here=Path(__file__).resolve()
_base=next(u for u in _here.parents if (u/'walkroute.py').exists() and (u/'scripts/sail65.py').exists())
sys.path[:0]=[str(_base),str(_base/'scripts')]
import os,hashlib,zipfile,re,sys,json,math
import waymarks as g
from waymarks import txt,say,pos,pt,arrow,bar,yaw,line,idx,time,guard
from walkroute import ROOT,WORLD,AUDIT,read,clean
sys.path.append(str(ROOT/'scripts'))
import sail65 as old
from sail65 import btn,call
from crossing63 import digest
from waymarks import js
O=ROOT/'tmp/trial75/check'
P=ROOT/('tmp/loft76/check' if 'bench' in sys.argv else 'tmp/trial76/check')
spine=read(O/'spine65.json')
modes={k:(q['name'],q['n'])for k,q in spine.items()}
assert list(modes)==['outer','inside','wall'] and [q[1]for q in modes.values()]==[1329,1301,1251]
directions=[(s+('_back'if j else''),s,bool(j),-6601-i*2-j)for i,s in enumerate(modes)for j in (0,1)]
group=24
slice_size=384
def oriented(row,back):
    points=row['steps']
    labels=[(i,n)for i,n,_ in row['marks']]
    if back:
        points=points[::-1];labels=[(len(points)-1-i,n)for i,n in labels[::-1]]
    assert labels[0][0]==0 and labels[-1][0]==len(points)-1
    return points,labels[:-1]
def last_label(pts):
    assert pts[-1] in ([3517,70,142],[3394,69,1244])
    return '北垣路口'if pts[-1][2]==142 else '明春门院心'
def routes(paths):
    water={'outer':(3359,72,851),'inside':(3366,72,851),'wall':(3396,None,851)}
    union=set()
    for key,row in spine.items():
        pts=[]
        for j,lo,hi in row['joins']:
            part=paths[j-1]['paths'][0][lo:hi+1]
            if pts and pts[-1]==part[0]:part=part[1:]
            pts.extend(part)
        assert pts==row['steps']and len(pts)==row['n']+1 and len({tuple(p)for p in pts})==len(pts)
        assert all(abs(x-X)+abs(z-Z)==1 and abs(y-Y)<=1 for (x,y,z),(X,Y,Z)in zip(pts,pts[1:]))
        assert pts[-343:]==spine['wall']['steps'][-343:]
        p=pts[next(i for i,n,_ in row['marks']if n=='过水中点')]
        assert all(b is None or a==b for a,b in zip(p,water[key]))
        union.update(map(tuple,pts))
    assert len(union)==2214
    return spine
def pick(title,path,color='aqua'):
    return txt('  '+title+'  ',color,'ymy:through'+('/'+path if path else ''))
def action(key):return 'function ymy:through/'+key
def overworld(path):
    return ['execute unless dimension minecraft:overworld run '+say(txt('请先回到主世界。','yellow')),'execute if dimension minecraft:overworld run '+action(path)]
def entry():
    return say(pick('明春门到万花阵北垣   三路直通  ›','','yellow'))
def build(data):
    rows={};callbacks=[];summary={}
    def put(key,ops):
        assert key not in rows and re.fullmatch('[a-z0-9_/]+',key)
        assert ops and all(0<len(s.encode())<32767 and '\n'not in s for s in ops)
        rows[key]='\n'.join(ops)+'\n'
    stop=txt('  收起路标  ','gray','ywalk:stop')
    home=[say(txt('明春门至万花阵北垣','gold'),txt('   三路过河，西垣两侧的跨水做法为推拟。'))]
    for route,(title,n)in modes.items():
        a,b='向北','向南'
        home.append(say(txt('  '+title+'   ','green'),txt(f'{n:,} 步   ','white'),pick(a,route),pick(b,route+'_back','yellow')))
    home+=[say(txt('  直接到  '),pick('西垣外','outer/at/428','gold'),pick('墙内窄肩','inside/at/425'),pick('五孔闸面','wall/at/403','yellow')),
           say(txt('  原有五路  ','green','ymy:crossing'),txt('  沿途短路  ','aqua','ymy:encounters'),stop,txt('  总目','gold','ymy:menu'))]
    put('through',home)
    for name,route,back,token in directions:
        guard()
        pts,st=oriented(data[route],back);n=len(pts)-1;key='through/'+name
        endname=last_label(pts)
        closed=pts[0]==pts[-1]
        labels=st+[(n,endname)]
        prefix=modes[route][0]+' · '+(('反向' if back else '正向')if closed else ('向南'if back else'向北'))
        navigation=[pick('起点出发',name+'/at/0','green'),pick('就地续亮',name+'/resume'),pick('换走法','','yellow'),stop]
        buttons=[say(txt(prefix+'   '+format(n,',')+' 步','gold')),say(txt(spine[route]['note'] if not back else '沿原路南返，过水后回到明春门。')),say(*navigation),say(txt('点选下列位置，从那里走到'+endname+'。'))]
        for j in range(1,len(st),4):
            buttons.append(say(*[pick(s,name+'/at/'+str(i),'yellow' if k%2==0 else 'aqua') for k,(i,s) in enumerate(st[j:j+4])]))
        put(key,buttons)
        def start_guide():
            return [f'scoreboard players set @s {line} {token}',
               f'scoreboard players set @s {time} 900','schedule function ywalk:pulse 1t replace',
               say(txt('  离开步线后，回到路上点续亮即可。')),
               say(pick('续亮',name+'/resume'),pick('位置与方向',name,'yellow'),stop)]
        for index,title in st:
            tag=name+'/at/'+str(index);jump=name+'/from/'+str(index)
            put('through/'+tag,overworld(jump))
            put('through/'+jump,[f'tp @s {pt(pts[index])} {yaw(*pts[index:index+2])} 10',*g.setup,
              f'scoreboard players set @s {idx} {index}',
              say(txt(title,'gold'),txt(f'   第 {index:,} 步，余 {n-index:,} 步。','white')),*start_guide()])
        put(key+'/resume',overworld(name+'/nearby'))
        put(key+'/restart',start_guide())
        put(key+'/end',[*g.clean,bar('抵达'+endname,'green'),say(txt('抵达'+endname+'。','gold'),pick('另选走法',''),txt('  看图证  ','yellow','ymy:geo/r0771'))])
        callbacks.append(f'execute as @a[scores={{{line}={token},{time}=1..}}] at @s if dimension minecraft:overworld run '+action(name+'/step'))
        # 回到邻近脚位时重拾进度。闭环的第一格和最后一格相同，回到起点时重新出发。
        nearby=[*g.setup,*g.clean,f'scoreboard players set @s {idx} -1']
        locate=[];show=[]
        for base in range(0,n+1,slice_size):
            guard();end=min(n+1,base+slice_size)
            posnum=str(base//slice_size)
            locate.append(f'execute if score @s {idx} matches {max(0,base-9)}..{end-1} run '+action(name+'/seek/'+posnum))
            show.append(f'execute if score @s {idx} matches {max(0,base-10)}..{min(n,end+1)} run '+action(name+'/beam/'+posnum))
            lock=[];beam=[]
            for a in range(base,end,group):
                b=min(a+group,end)
                label=str(a//group);center=pts[(a+b)//2]
                seek=[];light=[];local=[]
                lo=max(0,a-9)
                for i in range(a,b):
                    p=pts[i]
                    if i<n or not closed:local.append(pos(p,0.94)+f'scoreboard players set @s {idx} {i}')
                    if i:
                        pre=f'execute if score @s {idx} matches {max(0,i-9)}..{i-1} positioned {pt(p)} if entity @s[distance=..0.94] run '
                        seek+=[pre+f'scoreboard players set @s {time} 900',pre+f'scoreboard players set @s {idx} {i}']
                    pre=f'execute if score @s {idx} matches {max(0,i-10)}..{min(n,i+2)} positioned {pt(p)} if entity @s[distance=..11] run '
                    light.extend(pre+u for u in arrow(pts,i,()))
                if local:
                    nearby.append(pos(center,21)+action(name+'/local/'+label))
                    put(key+'/local/'+label,local)
                if seek:
                    lock.append(f'execute if score @s {idx} matches {lo}..{b-1} run '+action(name+'/scan/'+label))
                    put(key+'/scan/'+label,seek)
                beam.append(f'execute if score @s {idx} matches {max(0,a-10)}..{min(n,b+1)} run '+action(name+'/p/'+label))
                put(key+'/p/'+label,light)
            put(key+'/seek/'+posnum,lock);put(key+'/beam/'+posnum,beam)
        nearby+=[f'execute if score @s {idx} matches -1 run '+say(txt('不在这条步线上。回到原处或点选一个位置。','yellow'),pick('沿线位置',name)),
             f'execute if score @s {idx} matches 0.. run '+action(name+'/restart')]
        put(key+'/nearby',nearby)
        for (j,title),(k,dest)in zip(labels,labels[1:]):
            caption=['',txt(title+'  ','gold'),dict(score=dict(name='@s',objective=idx),color='white'),txt(f' / {n}  →  {dest}','aqua')]
            show.append(f'execute if score @s {idx} matches {j}..{k-1} run title @s actionbar '+g.js(caption))
        put(key+'/step',locate+show+[f'execute if score @s {idx} matches {n} run '+action(name+'/end')])
        summary[name]=dict(pace=n,marks=st,routeID=token,path=digest(pts))
    return rows,callbacks,summary

def test(data,rows,callbacks,summary):
    # 从命令正文复核每个分组、每步的来向、到达、就地续亮和传送。
    assert len(callbacks)==6 and len(set(callbacks))==6
    other=set()
    for k,body in rows.items():
        guard()
        for ns,key in re.findall(r'function ([a-z0-9_]+):([a-z0-9_/]+)',body):
            if ns=='ymy' and key.startswith('through'):assert key in rows,(k,key)
            else:other.add((ns,key))
        for value in body.splitlines():
            if 'actionbar ' in value or value.startswith('tellraw '):
                json.loads(value.split('actionbar ',1)[1] if 'actionbar ' in value else value.split(' @s ',1)[1])
    assert other=={('ywalk','stop'),('ywalk','pulse'),('ymy','menu'),('ymy','geo/r0771'),('ymy','crossing'),('ymy','encounters')},other
    results=[]
    for name,route,back,token in directions:
        pts,st=oriented(data[route],back);n=len(pts)-1
        key='through/'+name
        assert min(x for x,t in st)==0 and len(st)==len(set(x for x,t in st))
        assert len(st)+1==dict(outer=12,wall=11,inside=11)[route],(route,st)
        assert st==sorted(st) and all(x<n for x,t in st)
        assert any(f'{line}={token},'in s and s.endswith(key+'/step')for s in callbacks)
        for i,title in st:
            assert pt(pts[i]) in rows[key+'/from/'+str(i)].splitlines()[0]
            assert f"{idx} {i}\n" in rows[key+'/from/'+str(i)]
            assert f'{key}/at/{i}"'in rows[key]
        ranges=lambda body,op:[(int(a),int(b),int(k)) for a,b,k in re.findall(r'matches (\d+)\.\.(\d+) run function ymy:through/'+name+'/'+op+r'/(\d+)',body)]
        def subset(body,op):
            index={}
            for a,b,k in ranges(body,op):
                assert k not in index;index[k]=(a,b)
            return index
        seg=subset(rows[key+'/step'],'seek')
        beam=subset(rows[key+'/step'],'beam')
        scan={};paint={}
        for i in seg:
            scan.update(subset(rows[key+'/seek/'+str(i)],'scan'))
            paint.update(subset(rows[key+'/beam/'+str(i)],'p'))
        localpoints={}
        for k,b in rows.items():
            if k.startswith(key+'/local/'):
                for s in b.splitlines():
                    j=int(s.split()[-1])
                    assert j not in localpoints and s==pos(pts[j],.94)+f'scoreboard players set @s {idx} {j}'
                    localpoints[j]=pts[j]
        expect=n+int(pts[0]!=pts[-1])
        assert len(localpoints)==expect
        assert len({tuple(p[::2])for p in localpoints.values()})==expect
        assert len([s for s in rows[key+'/step'].splitlines() if 'actionbar' in s])==len(st)
        for i in range(n+1):
            if i%1024==0:guard()
            z=i//group;b=i//slice_size
            for u in [paint[z],beam[b]]:
                assert u[0]<=i<=u[1] and u[0]<=max(0,i-10)
            if i:
                for u in [seg[b],scan[z]]:assert u[0]<=max(0,i-9) and i-1<=u[1]
                run=f'execute if score @s {idx} matches {max(0,i-9)}..{i-1} positioned {pt(pts[i])} if entity @s[distance=..0.94] run '
                assert run+f'scoreboard players set @s {time} 900\n'+run+f'scoreboard players set @s {idx} {i}\n' in rows[key+'/scan/'+str(z)]
            assert f'positioned {pt(pts[i])} if entity @s[distance=..11] run particle 'in rows[key+'/p/'+str(z)]
        assert f'{idx} matches {n} run '+action(name+'/end') in rows[key+'/step']
        results.append(n)
    assert sum(results)==7762
    stats=dict(routes=summary,functions=len(rows),commands=sum(z.count('\n')for z in rows.values()),steps=sum(results),launches=sum(len(v['marks']) for v in summary.values()),callbacks=callbacks,hash=digest(sorted(rows.items())))
    print('PASS',stats['functions'],stats['commands'],stats['steps'],stats['launches'],stats['hash'],flush=True)
    return stats
# 新增路线按地段分列。两端直接引用当前 ywalk 编号。
shelves={'decks':'门洞与两岸','palace':'宫门与前湖','lake':'九洲湖岸','west':'西路山房','fuhai':'福海','europe':'西洋楼','north':'北路山水','changchun':'长春园','qichun':'绮春园','timber':'殿内与阶廊','passage':'墙路与关口','hydro':'桥闸与水岸'}
def arrange(k,i):
    if k in ['eastdoor','moonroad','backwing','doorhill','cavebend','northwings','fouryards','templepass']:return 'decks'
    if k.endswith('passage'):return 'passage'
    return re.sub(r'^\d+','',k)
def encounters(rows,keys):
    out={};groups={k:[]for k in shelves}
    for k,i in keys.items():
        tag=arrange(k,i);groups[tag].append(i)
    assert sorted(sum(groups.values(),[]))==list(range(1866,len(rows)+1))
    def go(title,s,col='aqua',hint=None):return txt(' '+title+' ',col,'ymy:encounters'+('/'+s if s else''),hint)
    def put(s,ops):
        k='encounters'+('/'+s if s else'')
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
    home=[say(txt('墙门接路与山水复核 · '+str(len(keys))+' 段   ','gold'),txt('按地段选路，去回可分选。'))]
    for j in range(0,len(parts),3):home.append(say(*parts[j:j+3]))
    home.append(say(txt('  三路过河，直达北垣  ','yellow','ymy:through'),txt('  六处接岸  ','aqua','ymy:ashore')))
    home.append(say(btn('行舟图'),txt('  全部步行   ','yellow','menu'),txt('  总目','gold','ymy:menu')))
    put('',home)
    found=[]
    for k,s in out.items():
        for body in s.splitlines():
            assert body.startswith('tellraw @s ')and len(body.encode())<32767
            json.loads(body.split(' @s ',1)[1])
            for ns,name in re.findall(r'function ([a-z0-9_]+):([a-z0-9_/]+)',body):
                if ns=='ymy'and name.startswith('encounters'):assert name in out
                if ns=='ywalk'and name.startswith('go/'):found.append(int(name[3:]))
    assert sorted(found)==sorted(list(range(3731,len(rows)*2+1)))
    return out,dict(groups=groups,pages=len(out)-1,index=jump,clicks=len(found),sha=digest(sorted(out.items())))

def assemble(folder):
    data,prior,scripts,callbacks,menu=old.assemble(O)
    for k,v in data.items():assert json.loads(js(v))==read(O/(k+'.json')),k
    assert len(prior)==1865 and len(scripts)==7482 and len(callbacks)==42
    paths=read(P/('all-'+str(read(P/'count.json'))+'.json'))
    assert paths[:1865]==prior and all(not any(v['jumps'])for v in paths)
    if folder!=P:assert read(folder/'walk-all.json')==paths
    data['ashore-key']=data.pop('route-key')
    data['route-key']=read(P/'route-key.json')
    lanes=routes(paths)
    rows,cb,summary=build(lanes)
    data['through']=test(lanes,rows,cb,summary)
    fresh,book=encounters(paths,data['route-key'])
    assert len(set(scripts)|set(rows)|set(fresh))==len(scripts)+len(rows)+len(fresh)
    scripts.update(rows);scripts.update(fresh)
    callbacks+=cb
    assert len(callbacks)==len(set(callbacks))==48
    menu=[entry(),say(txt('  墙门与山水    ','gold','ymy:encounters'),txt(str(len(paths)-1865)+' 条步行线与沿途图证  ›','aqua','ymy:encounters'))]+menu
    data.update(encounters=book)
    return data,paths,scripts,callbacks,menu
def main():
    guard()
    trial=sys.argv[1]in ('test','bench')
    folder=P if trial else AUDIT
    if not trial:assert folder.name=='audit76'and WORLD.parent.name=='edition76'
    records,paths,scripts,callbacks,links=assemble(folder)
    if not trial:
        for k,v in records.items():assert json.loads(js(v))==read(P/(k+'.json')),k
        home=WORLD/'datapacks/three_gardens/data/ymy/functions'
        menu=home/'menu.mcfunction'
        assert menu.is_file()and (home/'geo/r1990.mcfunction').is_file()
        for j,(k,s)in enumerate(scripts.items()):
            if j%100==0:guard()
            f=home/(k+'.mcfunction')
            assert f.resolve().is_relative_to(home)
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_text(s,encoding='utf8',newline='\n')
        existing=[ln for ln in menu.read_text('utf8').splitlines()if not any('/function ymy:'+n in ln for n in ('circuit','lanes','crossing','peach','visits','edges','sail','ashore','through','encounters'))]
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
        if 'bench'in sys.argv and k in ('short','long'):continue
        if trial and k in ('route-key','short','long'):assert json.loads(js(s))==read(P/(k+'.json')),k
        else:(folder/(k+'.json')).write_text(js(s),'utf8')
    print('PASS',len(scripts),len(callbacks),len(links),records['encounters']['pages'],records['encounters']['clicks'],records['encounters']['sha'])
if __name__=='__main__':main()
