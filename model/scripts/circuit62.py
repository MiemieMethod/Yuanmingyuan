"""长春园环路。与三园步行共用玩家计时、收起和进度，每次只亮脚边的路。"""
from pathlib import Path
import os,hashlib,zipfile,re,sys,json,math
import waymarks as g
from waymarks import txt,say,pos,pt,arrow,bar,yaw,line,idx,time,guard
from walkroute import ROOT,WORLD,AUDIT,read,clean

# 仅引用经过实地复读的整条原路或两处共同脚位之间的一段。
directions=[('grand','long',False,-6201),('grand_back','long',True,-6202),('near','short',False,-6203),('near_back','short',True,-6204)]
group=24
slice_size=384
def looks():
    return [(0,'茜园门院'),(528,'绿油门南折角'),(736,'绿油门'),(1336,'明春门'),(1760,'五孔闸北岸'),(2380,'万花阵北角门'),(2504,'西墙北折角'),(4741,'北渠东口'),(4980,'七孔闸'),(5677,'大东门'),(6756,'如园南墙外'),(6986,'西沟桥西头')]
def stops(route):
    n=route['distance']
    a=looks()
    if n==9654:a+=[(7024,'过街楼西券'),(7309,'外沟东岸'),(7631,'东桥'),(7706,'中桥'),(7784,'西桥')]
    else:a+=[(7140,'挡众木东口')]
    return a+[(n-1016,'影壁前丁字口'),(n-918,'长春园大宫门'),(n-575,'板桥南堍'),(n-51,'静碧堂前')]
def oriented(data,back):
    n=data['distance']
    if not back:return data['points'],stops(data)
    return data['points'][::-1],sorted([((n-i)%n,x)for i,x in stops(data)])
def digest(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def course(folder,check=False):
    data={n:read(folder/(n+'.json'))for n in ('long','short')}
    rows=read(folder/('all-1546.json'if folder.parent.name=='trial72'else 'walk-all.json'))if check else []
    for mode,r in data.items():
        pts=r['points'];n=r['distance']
        assert n+1==len(pts) and pts[0]==pts[n] and len({(p[0],p[2])for p in pts})==n
        assert digest(pts)==r['hash'] and pts[1760]==[3395,69,831]
        assert n==(9654 if mode=='long'else 8246)
        assert pts[0]==[3902,69,2054] and pts[n-918]==[4442,71,2194]
        assert all(abs(a[0]-b[0])+abs(a[2]-b[2])==1 for a,b in zip(pts,pts[1:]))
        if check:
            built=[]
            for q in r['legs']:
                samples=rows[q['route']-1]['paths'][0];i=q['begin'];j=q['end']
                subset=samples[i:j+1] if i<j else samples[j:i+1][::-1]
                if built:assert built[-1]==subset[0]
                assert max(0,len(built)-1)==q['fromStep']
                built+=subset[1:] if built else subset
                assert len(built)-1==q['toStep']
            assert built==pts
    return data
def pick(title,path,color='aqua'):
    return txt('  '+title+'  ',color,'ymy:circuit'+('/'+path if path else ''))
def action(key):return 'function ymy:circuit/'+key
def overworld(path):
    return ['execute unless dimension minecraft:overworld run '+say(txt('请先回到主世界。','yellow')),'execute if dimension minecraft:overworld run '+action(path)]
def entry():
    return say(pick('长春园环行   五孔闸、两侧夹道与宫门外三桥  ›','','yellow'))
def build(data):
    rows={};callbacks=[];summary={}
    def put(key,ops):
        assert key not in rows and re.fullmatch('[a-z0-9_/]+',key)
        assert ops and all(0<len(s.encode())<32767 and '\n'not in s for s in ops)
        rows[key]='\n'.join(ops)+'\n'
    stop=txt('  收起路标  ','gray','ywalk:stop')
    put('circuit',[
      say(txt('长春园  ·  沿夹墙环行','gold')),
      say(txt('从茜园门院出发，循金点与青箭回到门院。','white')),
      say(txt('  取道影壁南三桥   9,654 步','green'),pick('先走夹道','grand'),pick('先走大宫门','grand_back','yellow')),
      say(txt('  取道挡众木东口   8,246 步','green'),pick('先走夹道','near'),pick('先走大宫门','near_back','yellow')),
      say(txt('先走夹道时，第 1,760 步是五孔闸北岸。')),
      say(txt('板桥至静碧堂循草岸走。两处墙口和走法有推定。')),
      say(txt('  五孔闸  ','yellow','ymy:westline'),txt('  三园步行  ','aqua','ywalk:menu'),stop,txt('  总目','gold','ymy:menu'))])
    for name,route,back,token in directions:
        guard()
        pts,st=oriented(data[route],back);n=len(pts)-1;key='circuit/'+name
        labels=st+[(n,'茜园门院')]
        prefix=('三桥' if route=='long'else '东栅')+'环路 · '+('先走大宫门' if back else '先走夹道')
        navigation=[pick('起点出发',name+'/at/0','green'),pick('就地续亮',name+'/resume'),pick('换走法','','yellow'),stop]
        buttons=[say(txt(prefix+'   '+format(n,',')+' 步','gold')),say(*navigation),say(txt('下列位置可直接到达，从所选位置走到茜园门院。'))]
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
            put('circuit/'+tag,overworld(jump))
            put('circuit/'+jump,[f'tp @s {pt(pts[index])} {yaw(*pts[index:index+2])} 10',*g.setup,
              f'scoreboard players set @s {idx} {index}',
              say(txt(title,'gold'),txt(f'   第 {index:,} 步，余 {n-index:,} 步。','white')),*start_guide()])
        put(key+'/resume',overworld(name+'/nearby'))
        put(key+'/restart',start_guide())
        put(key+'/end',[*g.clean,bar('已回到茜园门院','green'),say(txt('抵达茜园门院。','gold'),pick('另选走法',''),txt('  看图证  ','yellow','ymy:geo/r0619'))])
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
                    if i<n:local.append(pos(p,0.94)+f'scoreboard players set @s {idx} {i}')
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
    assert len(callbacks)==4 and len(set(callbacks))==4
    other=set()
    for k,body in rows.items():
        guard()
        for ns,key in re.findall(r'function ([a-z0-9_]+):([a-z0-9_/]+)',body):
            if ns=='ymy' and key.startswith('circuit'):assert key in rows,(k,key)
            else:other.add((ns,key))
        for value in body.splitlines():
            if 'actionbar ' in value or value.startswith('tellraw '):
                json.loads(value.split('actionbar ',1)[1] if 'actionbar ' in value else value.split(' @s ',1)[1])
    assert other=={('ywalk','menu'),('ywalk','stop'),('ywalk','pulse'),('ymy','menu'),('ymy','geo/r0619'),('ymy','westline')},other
    results=[]
    for name,route,back,token in directions:
        pts,st=oriented(data[route],back);n=len(pts)-1
        key='circuit/'+name
        assert min(x for x,t in st)==0 and len(st)==len(set(x for x,t in st))
        assert len(st)==(21 if route=='long' else 17)
        assert st==sorted(st) and all(x<n for x,t in st)
        assert any(f'{line}={token},'in s and s.endswith(key+'/step')for s in callbacks)
        for i,title in st:
            assert pt(pts[i]) in rows[key+'/from/'+str(i)].splitlines()[0]
            assert f"{idx} {i}\n" in rows[key+'/from/'+str(i)]
            assert f'{key}/at/{i}"'in rows[key]
        ranges=lambda body,op:[(int(a),int(b),int(k)) for a,b,k in re.findall(r'matches (\d+)\.\.(\d+) run function ymy:circuit/'+name+'/'+op+r'/(\d+)',body)]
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
        assert len(localpoints)==n
        assert len({tuple(p[::2])for p in localpoints.values()})==n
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
    assert sum(results)==35800
    stats=dict(routes=summary,functions=len(rows),commands=sum(z.count('\n')for z in rows.values()),steps=sum(results),launches=sum(len(v['marks']) for v in summary.values()),callbacks=callbacks,hash=digest(sorted(rows.items())))
    print('PASS',stats['functions'],stats['commands'],stats['steps'],stats['launches'],stats['hash'],flush=True)
    return stats
def install():
    check=sys.argv[1]=='test'
    folder=(Path(sys.argv[2]).resolve()if len(sys.argv)>2 else ROOT/'tmp/probe72/check')if check else AUDIT
    data=course(folder,folder.parent.name!='probe72' or not check)
    rows,callbacks,summary=build(data)
    report=test(data,rows,callbacks,summary)
    guard()
    if not check:
        home=WORLD/'datapacks/three_gardens/data/ymy/functions'
        menu=home/'menu.mcfunction'
        assert menu.is_file() and (home/'geo/r0619.mcfunction').is_file()
        for i,(k,s)in enumerate(rows.items()):
            if i%200==0:guard()
            target=home/(k+'.mcfunction')
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(s,encoding='utf8',newline='\n')
        prev=[l for l in menu.read_text('utf8').splitlines()if '/function ymy:circuit' not in l]
        menu.write_text('\n'.join(prev+[entry()])+'\n',encoding='utf8',newline='\n')
        g.pulses.extend(callbacks)
        g.install(read(AUDIT/'walk-all.json'))
    (folder/'circuit.json').write_text(g.js(report),encoding='utf8')
if __name__=='__main__':
    guard();install()
