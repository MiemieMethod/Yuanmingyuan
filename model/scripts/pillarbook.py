"""十四个步行机位和两组完整走法。每个落点均来自 Anvil 双向巡检通过的轨迹。"""
from pillars import *
from tour import visible,text,file,jsonstr
from ingame import pick,heading
from pathlib import Path
import zipfile,re,math
data='datapacks/three_gardens/data/'
sites=[
('西南柱脚',255,306,958,[303.,70.3,958.],'先看八角上下枋与束腰。抬头看柱身斜向。'),
('东南云板',255,366,962,[378.,79.65,958.],'从西南看东南柱。横向的大云端朝坪内，朝向推拟。'),
('东北盘龙',255,374,904,[378.,77.48,887.],'看大云端下三道龙身。原照与移存照的斜向有别。'),
('西北柱全貌',245,306,908,[303.,77.,887.],'八角座上通身约八米，周长三百一十六厘米。'),
('仰看龙首',255,303,891,[303.,79.4,887.],'角、须、爪和每片鳞形都是近看补意。'),
('琉璃三坊',245,340,962,[340.5,79.,916.5],'横列三坊，两侧夹墙。可依次穿西坊、中坊和东坊。'),
('外三桥',245,340,835,[340.5,73.4,803.5],'过中桥到第二组木坊，此处可向两侧桥分行。'),
('南木坊',245,340,776,[340.5,77.,756.5],'南面一坊，东西两坊。中院可东西对穿。'),
('石麒麟',245,325,717,[318.,71.6,710.5],'两只石兽列在琉璃券门之前，身后为内桥。'),
('琉璃券门',245,340,729,[340.5,75.,704.5],'三券以外还有两道角门。穿西券可入内西桥。'),
('西碑亭南阶',245,276,566,[276.5,80.,536.5],'八方台，正南一道阶。看两层黄顶与檐下红槅。'),
('槅门与碑',256,275,541,[276.5,73.,536.5],'从槅门看西碑。史料提及满汉字，未补拟碑文。'),
('东碑亭重檐',257,404,566,[404.5,80.,536.5],'比较重檐与下层柱网，不设登楼层。'),
('东亭内环',256,407,535,[404.5,73.1,536.5],'站在东碑与红槅之间，向西看座首。沿南阶可出亭。')]
walknames=[(245,'南坊至西亭'),(255,'依次看四柱'),(256,'两亭内外环'),(257,'东北入东亭'),(258,'东西木坊'),(259,'西侧两桥'),(260,'两道角门'),(253,'长春园至北埠')]
def build():
    ans={}
    routes=json.loads((work.parent/'walk-all.json').read_text('utf8'))
    assert 'PASS' in (ROOT/'tmp'/('walkanvil'+CACHE.name[5:]+'.log')).read_text('utf-8-sig')
    def tag(s,key,color='aqua'):
        d=text('  '+s+'  ',color);d['clickEvent']=dict(action='run_command',value='/function '+key)
        return d
    def walk(s,num,color='aqua'):return tag(s,'ywalk:go/'+str(num),color)
    def hint(s,color='gray'):return visible([text('  '+s,color)])
    menu=[heading('安佑宫  ·  石作与坊桥'),hint('依次看石作，或沿双向路标走完全程。','white')]
    info=[]
    for j,(label,k,x,z,goal,caption)in enumerate(sites):
        path=routes[k-1]['paths'][0];q=[p for p in path if p[0]==x and p[2]==z];assert len(q)==1,(label,k,x,z)
        x,y,z=q[0];origin=[x+.5,y+1.62,z+.5]
        u,v,w=np.asarray(goal)-origin
        yaw=round(math.degrees(math.atan2(-u,w)),3);pitch=round(math.degrees(math.atan2(-v,math.hypot(u,w))),3)
        idx=j+1;next=idx%len(sites)+1
        action=[f'tp @s {x+.5} {y} {z+.5} {yaw} {pitch}',heading(f'{idx:02}  {label}'),hint(caption,'white'),
                visible([pick('下一站','column/p'+str(next),'yellow'),pick('各站','column'),pick('走全程','column/paths'),tag('收路标','ywalk:stop','gray')])]
        ans['column/p'+str(idx)]=action
        info.append(dict(label=label,route=k,step=path.index(q[0]),feet=q[0],aim=goal,eye=origin,yaw=yaw,pitch=pitch,caption=caption))
    for j in [0,4,7,10,12]:
        count={0:4,4:3,7:3,10:2,12:2}[j]
        menu.append(visible([pick(sites[t][0],'column/p'+str(t+1),'aqua' if t%2 else'yellow')for t in range(j,j+count)]))
    menu.extend([visible([pick('双向走法','column/paths','gold'),pick('四柱图证','geo/r0391'),pick('双碑图证','geo/r0378')]),
        visible([pick('总目','menu','white'),tag('收路标','ywalk:stop','gray')])])
    ans['column']=menu
    ways=[heading('安佑宫  ·  双向路标')]
    for i,name in walknames:
        ways.append(visible([text('  '+name,'gold'),walk('去程',2*i-1),walk('回程',2*i,'green'),text(' '+str(routes[i-1]['steps'])+' 步','gray')]))
    ways.extend([hint('另附的长春园一线止于众乐亭北码头。面北放船，直划约二十七格接线。'),
        visible([pick('北码头','boat/d5'),pick('舟游第五线','boat/r5'),pick('看柱','column'),pick('总目','menu')])])
    ans['column/paths']=ways
    return ans,info
def run(source=None,org=None):
    check()
    commands,info=build()
    def path(k):return data+'ymy/functions/'+k+'.mcfunction'
    if source:
        z=zipfile.ZipFile(source);allfiles=set(z.namelist())
        read=lambda p:z.read(org+'/'+p).decode('utf8').splitlines()
        exists=lambda p:org+'/'+p in allfiles
    else:
        read=lambda p:(folder/p).read_text('utf8').splitlines()
        exists=lambda p:(folder/p).is_file()
    for k,lines in commands.items():
        if not source:file(folder/path(k),lines)
        assert read(path(k))==lines
        for line in lines:
            for n,q in re.findall(r'function ([a-z]+):([a-z0-9_/]+)',line):
                if n=='ymy'and q in commands:continue
                assert n in ('ymy','ywalk')and exists(data+n+'/functions/'+q+'.mcfunction'),(n,q)
    line=visible([pick('安佑宫四华表','column','gold'),pick('双碑亭','column/p11'),pick('坊桥步道','column/paths')])
    for k in ['menu','s034']+['geo/g%04d'%i for i in [373,375,378,383,384,385,386,387,390,391]]:
        p=path(k);old=read(p)
        if not source:file(folder/p,[t for t in old if t!=line]+[line])
        assert read(p).count(line)==1
    # 长春园直接联到北码头，不把第五航路的函数或锁图改写。
    end=visible([pick('影壁至码头','column/paths','gold'),pick('从码头下水','boat/d5')])
    for k in ('geo/g0604','geo/g0597','geo/g1280'):
        p=path(k);old=read(p)
        if not source:file(folder/p,[t for t in old if t!=end]+[end])
        assert read(p).count(end)==1
    assert read(path('boat/d5'))[0]=='tp @s 4442.5 67 1905.5 180 54'
    report=dict(entries=15,stops=info,walks=walknames,functions=len(commands))
    if source:
        z.close()
        assert json.loads(json.dumps(report))==json.loads((work/'stops.json').read_text('utf8'))
    (work/('stops-zip.json' if source else 'stops.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print('PASS column tour','zip' if source else 'world',len(info),len(commands),len(walknames))
if __name__=='__main__':run(*sys.argv[1:])
