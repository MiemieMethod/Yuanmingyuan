"""两垣过水。三条单程、两条环行与新增分段。只响应本人的选择。"""
from pathlib import Path
import os,hashlib,zipfile,re,sys,json,math
import waymarks as g
from waymarks import txt,say,pos,pt,arrow,bar,yaw,line,idx,time,guard
from walkroute import ROOT,WORLD,AUDIT,read,clean
sys.path.append(str(ROOT/'scripts'))
import circuit62 as earlier
modes={'outer':('库外石路',1246),'wall':('夹道主路',1168),'inside':('墙内窄肩',1218),'short':('两岸小环',146),'long':('两门大环',1654)}
directions=[(s+('_back'if j else''),s,bool(j),-6301-i*2-j)for i,s in enumerate(modes)for j in (0,1)]
group=24
slice_size=384
labels=[
 (3394,1244,'明春门'),(3360,1140,'库房东路'),(3359,851,'西垣外石路'),(3369,652,'直汊东岸'),(3365,498,'南墙檐下'),
 (3390,872,'南岸岔路'),(3366,851,'西垣窄肩'),(3396,851,'五孔闸肩'),(3395,831,'北岸接路'),(3412,484,'蕊珠宫门'),
 (3417,388,'蕊珠宫北沟'),(3419,214,'万花阵角门'),(3420,128,'万花阵北角')]
def oriented(data,back):
    points=data[::-1]if back else data
    names={(x,z):n for x,z,n in labels}
    marks=[(j,names[x,z])for j,(x,y,z)in enumerate(points)if (x,z)in names]
    assert marks[0][0]==0 and marks[-1][0]==len(points)-1
    return points,marks[:-1]
def digest(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def course(rows,keys):
    def walk(n):
        i=n if isinstance(n,int)else keys[n]
        rec=rows[i-1]
        assert rec['no']==i and not any(rec['jumps'])
        return rec['paths'][0]
    wall=walk(1365)
    outer=walk('west.stores');ext=walk('west.ruizhu');det=walk('west.inner')
    assert outer[-1]==ext[0]==[3359,72,851] and outer[0]==wall[0] and ext[-1]==wall[788]
    assert det[0]==wall[376] and det[-1]==wall[424] and det[49]==[3366,72,851]
    long=outer+ext[1:];short=wall[376:425]
    paths=dict(outer=long+wall[789:],wall=wall,inside=wall[:376]+det+wall[425:],short=det+short[-2::-1],long=long+wall[787::-1])
    assert set(paths)==set(modes)
    for s,pts in paths.items():
        assert len(pts)==modes[s][1]+1 and len(pts)-len({(x,z)for x,y,z in pts})==int(s in ('long','short'))
        assert all(abs(p[0]-q[0])+abs(p[2]-q[2])==1 for p,q in zip(pts,pts[1:]))
        assert (pts[0]==pts[-1])==(s in ('long','short'))
        if s not in ('long','short'):assert pts[-1]==[3420,69,128]
    return paths
def last_label(pts):
    x,y,z=pts[-1]
    return next(n for a,b,n in labels if (a,b)==(x,z))
def routes(folder):
    names=[p for p in folder.glob('all-*.json')if re.fullmatch(r'all-\d+.json',p.name)]
    if folder==AUDIT:return read(folder/'walk-all.json')
    assert len(names)==1,names
    return read(names[0])
def oldloops(rows):
    ref=ROOT/'tmp/trial72/check'
    out=earlier.course(ref,False)
    for mode,r in out.items():
        built=[]
        for q in r['legs']:
            points=rows[q['route']-1]['paths'][0];i=q['begin'];j=q['end']
            seg=points[i:j+1]if i<j else points[j:i+1][::-1]
            if built:assert built[-1]==seg[0]
            built+=seg[1:]if built else seg
        assert r['points']==built
    return out
def pick(title,path,color='aqua'):
    return txt('  '+title+'  ',color,'ymy:crossing'+('/'+path if path else ''))
def action(key):return 'function ymy:crossing/'+key
def overworld(path):
    return ['execute unless dimension minecraft:overworld run '+say(txt('请先回到主世界。','yellow')),'execute if dimension minecraft:overworld run '+action(path)]
def entry():
    return say(pick('两垣过水   明春门与万花阵之间的五种走法  ›','','yellow'))
def build(data):
    rows={};callbacks=[];summary={}
    def put(key,ops):
        assert key not in rows and re.fullmatch('[a-z0-9_/]+',key)
        assert ops and all(0<len(s.encode())<32767 and '\n'not in s for s in ops)
        rows[key]='\n'.join(ops)+'\n'
    stop=txt('  收起路标  ','gray','ywalk:stop')
    home=[say(txt('明春门与万花阵 · 两垣过水','gold'),txt('   西垣接续、券形与走法推拟。'))]
    for route,(title,n)in modes.items():
        a,b={'long':('库外去','东闸去'),'short':('窄肩去','东闸去')}.get(route,('向北','向南'))
        home.append(say(txt('  '+title+'   ','green'),txt(f'{n:,} 步   ','white'),pick(a,route),pick(b,route+'_back','yellow')))
    home+=[say(txt('  直接到  '),pick('西垣外','outer/at/428','gold'),pick('墙内窄肩','short/at/49'),pick('五孔闸面','wall/at/403','yellow')),
           say(txt('  长春园环行  ','green','ymy:circuit'),txt('  新增走法  ','aqua','ymy:lanes'),stop,txt('  总目','gold','ymy:menu'))]
    put('crossing',home)
    for name,route,back,token in directions:
        guard()
        pts,st=oriented(data[route],back);n=len(pts)-1;key='crossing/'+name
        endname=last_label(pts)
        closed=pts[0]==pts[-1]
        labels=st+[(n,endname)]
        prefix=modes[route][0]+' · '+(('反向' if back else '正向')if closed else ('向南'if back else'向北'))
        navigation=[pick('起点出发',name+'/at/0','green'),pick('就地续亮',name+'/resume'),pick('换走法','','yellow'),stop]
        buttons=[say(txt(prefix+'   '+format(n,',')+' 步','gold')),say(*navigation),say(txt('点选下列位置，从那里走到'+endname+'。'))]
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
            put('crossing/'+tag,overworld(jump))
            put('crossing/'+jump,[f'tp @s {pt(pts[index])} {yaw(*pts[index:index+2])} 10',*g.setup,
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
    assert len(callbacks)==10 and len(set(callbacks))==10
    other=set()
    for k,body in rows.items():
        guard()
        for ns,key in re.findall(r'function ([a-z0-9_]+):([a-z0-9_/]+)',body):
            if ns=='ymy' and key.startswith('crossing'):assert key in rows,(k,key)
            else:other.add((ns,key))
        for value in body.splitlines():
            if 'actionbar ' in value or value.startswith('tellraw '):
                json.loads(value.split('actionbar ',1)[1] if 'actionbar ' in value else value.split(' @s ',1)[1])
    assert other=={('ywalk','stop'),('ywalk','pulse'),('ymy','menu'),('ymy','geo/r0771'),('ymy','circuit'),('ymy','lanes')},other
    results=[]
    for name,route,back,token in directions:
        pts,st=oriented(data[route],back);n=len(pts)-1
        key='crossing/'+name
        assert min(x for x,t in st)==0 and len(st)==len(set(x for x,t in st))
        assert len(st)+1==dict(outer=9,wall=8,inside=8,long=10,short=5)[route],(route,st)
        assert st==sorted(st) and all(x<n for x,t in st)
        assert any(f'{line}={token},'in s and s.endswith(key+'/step')for s in callbacks)
        for i,title in st:
            assert pt(pts[i]) in rows[key+'/from/'+str(i)].splitlines()[0]
            assert f"{idx} {i}\n" in rows[key+'/from/'+str(i)]
            assert f'{key}/at/{i}"'in rows[key]
        ranges=lambda body,op:[(int(a),int(b),int(k)) for a,b,k in re.findall(r'matches (\d+)\.\.(\d+) run function ymy:crossing/'+name+'/'+op+r'/(\d+)',body)]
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
    assert sum(results)==10864
    stats=dict(routes=summary,functions=len(rows),commands=sum(z.count('\n')for z in rows.values()),steps=sum(results),launches=sum(len(v['marks']) for v in summary.values()),callbacks=callbacks,hash=digest(sorted(rows.items())))
    print('PASS',stats['functions'],stats['commands'],stats['steps'],stats['launches'],stats['hash'],flush=True)
    return stats
# 新增路线按地段分列。两端直接引用当前 ywalk 编号。
shelves={'wall':'两垣过水','court':'他他房','canal':'东墙与二孔闸','passage':'门巷与短桥','hydro':'水关与沟岸','europe':'西洋楼','qichun':'绮春园','palace':'宫前与前湖','timber':'楼梯与内檐','west':'西路山房','lake':'书院与湖岸','north':'北路山水','fuhai':'福海','changchun':'长春园'}
def arrange(tag):
    if tag.startswith('west.'):return 'wall'
    if tag.startswith('court.'):return 'court'
    if tag.startswith('east.'):return 'canal'
    if tag=='templeOuter':return 'hydro'
    if tag=='168b':return 'passage'
    return re.sub('^\\d+','',tag)
def lanes(rows,keys):
    out={};groups={k:[]for k in shelves}
    for k,i in keys.items():
        tag=arrange(k);groups[tag].append(i)
    assert sorted(sum(groups.values(),[]))==list(range(1547,len(rows)+1))
    def go(title,s,col='aqua',hint=None):return txt(' '+title+' ',col,'ymy:lanes'+('/'+s if s else''),hint)
    def put(s,ops):
        k='lanes'+('/'+s if s else'')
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
            top.append(say(go('全部地段','','gold'),txt('  收起路标  ','gray','stop'),pick('两垣过水','')))
            put(pg(n//5),top)
    home=[say(txt('三园新路 · '+str(len(keys))+' 段   ','gold'),txt('按地段选路，去回可分选。'))]
    for j in range(0,len(parts),3):home.append(say(*parts[j:j+3]))
    home.append(say(pick('两垣过水',''),txt('  三园步行   ','yellow','menu'),txt('  总目','gold','ymy:menu')))
    put('',home)
    found=[]
    for k,s in out.items():
        for body in s.splitlines():
            assert body.startswith('tellraw @s ')and len(body.encode())<32767
            json.loads(body.split(' @s ',1)[1])
            for ns,name in re.findall(r'function ([a-z0-9_]+):([a-z0-9_/]+)',body):
                if ns=='ymy'and name.startswith('lanes'):assert name in out
                if ns=='ywalk'and name.startswith('go/'):found.append(int(name[3:]))
    assert sorted(found)==list(range(3093,len(rows)*2+1))
    return out,dict(groups=groups,pages=len(out)-1,index=jump,clicks=len(found),sha=digest(sorted(out.items())))
def lane_entry(n):
    return say(txt('  三园新路   ','gold','ymy:lanes'),txt(f'{n} 段，按地段选路，查正反两种走法   ›','aqua','ymy:lanes'))
def assemble(folder):
    observed=routes(folder)
    origin=(ROOT/'tmp/trial73/check')if folder==AUDIT else folder
    keys=read(origin/'route-key.json')
    currents=course(observed,keys)
    assert currents==read(ROOT/'tmp/field73/west/ways.json')
    rows,cb,sm=build(currents)
    proof=test(currents,rows,cb,sm)
    trips,guide=lanes(observed,keys)
    old=oldloops(observed)
    r0,cb0,sm0=earlier.build(old)
    c0=earlier.test(old,r0,cb0,sm0)
    assert c0['hash']==read(ROOT/'tmp/trial72/check/circuit.json')['hash']
    lines=[earlier.entry(),entry(),lane_entry(len(keys))]
    assert not(set(r0)&set(rows)or set(rows)&set(trips))
    assert len(cb+cb0)==len(set(cb+cb0))==14
    records={'crossing':proof,'lanes':guide,'circuit':c0,'long':old['long'],'short':old['short'],'route-key':keys}
    return records,observed,{**r0,**rows,**trips},cb0+cb,lines
def main():
    guard()
    trial=sys.argv[1]=='test'
    folder=(ROOT/'tmp'/sys.argv[2]/'check') if trial else AUDIT
    if trial:assert folder.parent.name in ('loft73','peak73','trial73')
    else:assert folder.name=='audit73'and WORLD.parent.name=='edition73'
    records,paths,scripts,callbacks,links=assemble(folder)
    if not trial:
        expect=ROOT/'tmp/trial73/check'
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
        existing=[ln for ln in menu.read_text('utf8').splitlines()if not any('/function ymy:'+n in ln for n in ('circuit','lanes','crossing'))]
        menu.write_text('\n'.join(existing+links)+'\n',encoding='utf8',newline='\n')
        g.pulses.extend(callbacks)
        g.install(paths)
    for k,s in records.items():
        if trial and k=='route-key':continue
        (folder/(k+'.json')).write_text(g.js(s),encoding='utf8')
    print('checked',len(scripts),'functions',len(callbacks),'switches',len(links),'menu lines',records['lanes']['pages'],'new sections',records['lanes']['clicks']//2,flush=True)
if __name__=='__main__':main()
