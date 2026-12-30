"""五亭四廊、长桥与阁上游。每个落点均来自 Anvil 双向巡检通过的轨迹。"""
from bamboogold import *
from tour import visible,text,file,jsonstr
from ingame import pick,heading
from pathlib import Path
import zipfile,re,math
data='datapacks/three_gardens/data/'
sites=[
('桥前望池',262,3740,640,[3740.5,75.3,695.5],'朝南看。左手为东端亭，右手为西端亭，中央建筑最靠后。'),
('西端亭',262,3702,671,[3702.5,73.8,676.1],'后排两扇在门洞中间，两侧各留窄口。'),
('折廊内',262,3711,683,[3715.2,72.25,687.2],'从西端亭东行，廊身随池岸折回。'),
('次亭六角',271,3726,679,[3726.5,73.7,685.],'看左右肩上两枚六方镜心。朱木为骨，竹股、玻璃和贝片颜色推拟。'),
('中亭三花',271,3740,682,[3740.5,73.45,692.],'两侧各三圆花，门口上缘中高、两侧下垂。檐前无可释的匾额。'),
('近看贝心',272,3740,687,[3743.45,72.5,691.85],'向左看东侧三枚圆花。贝片嵌在竹轮里，挑出厚度按格网推拟。'),
('亭里回望',262,3740,696,[3740.5,72.8,641.],'从中亭回望方外观，留意圆池和两个花坛。'),
('东端卷纹',262,3778,671,[3778.5,73.8,676.1],'最外一座高于次亭。抬头看横披与腰窗。'),
('流香渚',275,3528,1244,[3490.5,74.,1244.5],'在桥上向西回看岸亭。北岸下两级踏步是放船处。'),
('西桥入湖',275,3578,1244,[3736.5,88.,1244.5],'长桥见于咸丰八年图档研究，桥洞、栏色与铺地推拟。'),
('西面重檐亭',275,3654,1244,[3683.5,82.,1244.5],'岛上方亭和对岸的流香渚同时保留，各有自己的踏步。'),
('北埠石阶',279,3727,1147,[3728.5,69.,1151.5],'先向东移一格，沿缓阶向南行五格，再向西一格回到原登陆线。'),
('北配殿',269,3736,1175,[3736.5,81.,1200.5],'按后期图取南北两殿，早期环廊不在本处重叠。'),
('东屋看碑',269,3783,1244,[3784.5,83.02,1236.5],'两幅图都在阁东画出矩形屋。屋、碑和石坡的相对高度只能推定。'),
('阁外半月台',269,3765,1244,[3790.5,84.5,1244.5],'向东登磴，正对三间屋明间。两侧叠石并未与正中的阶石混铺。'),
('二楼西栏',277,3727,1244,[3575.,74.,1244.5],'二楼向西，望见重檐方亭的屋顶，长桥藏在下方。两跑楼梯的位置依通行推定。'),
('三层眺南湖',278,3736,1253,[3736.5,76.8,1335.5],'越过檐脊向南望湖。近处屋顶挡住抱台，绕到西栏可以看对岸。'),
('东埠回望',280,3828,1249,[3791.,84.,1241.],'朝西看半月台东阶。入屋后可穿到主阁，沿环道向左可以去南码头。')]
walknames=[(262,'五亭四廊'),(271,'池畔三门'),(272,'中亭南北'),(273,'廊门绕后'),(274,'流香渚放船'),(275,'长桥入岛'),(279,'北埠七步'),(269,'登临三楼'),(276,'纵贯两埠'),(277,'二楼环行'),(278,'三楼环行'),(280,'下东码头')]
def build():
    ans={}
    routes=json.loads((work.parent/'walk-all.json').read_text('utf8'))
    assert 'PASS' in (ROOT/'tmp'/('walkanvil'+CACHE.name[5:]+'.log')).read_text('utf-8-sig')
    def tag(s,key,color='aqua'):
        d=text('  '+s+'  ',color);d['clickEvent']=dict(action='run_command',value='/function '+key)
        return d
    def walk(s,num,color='aqua'):return tag(s,'ywalk:go/'+str(num),color)
    def hint(s,color='gray'):return visible([text('  '+s,color)])
    menu=[heading('长春园  ·  五亭与一阁'),hint('上两行看铜版里的竹亭，后三行从流香渚上岛。','white')]
    info=[]
    for j,(label,k,x,z,goal,caption)in enumerate(sites):
        path=routes[k-1]['paths'][0];q=[p for p in path if p[0]==x and p[2]==z];assert len(q)==1,(label,k,x,z)
        x,y,z=q[0];origin=[x+.5,y+1.62,z+.5]
        u,v,w=np.asarray(goal)-origin
        yaw=round(math.degrees(math.atan2(-u,w)),3);pitch=round(math.degrees(math.atan2(-v,math.hypot(u,w))),3)
        idx=j+1;next=idx%len(sites)+1
        action=[f'tp @s {x+.5} {y} {z+.5} {yaw} {pitch}',heading(f'{idx:02}  {label}'),hint(caption,'white'),
                visible([pick('下一站','bamboo/p'+str(next),'yellow'),pick('各站','bamboo'),pick('走全程','bamboo/paths'),tag('收路标','ywalk:stop','gray')])]
        ans['bamboo/p'+str(idx)]=action
        info.append(dict(label=label,route=k,step=path.index(q[0]),feet=q[0],aim=goal,eye=origin,yaw=yaw,pitch=pitch,caption=caption))
    for j in [0,4,8,11,14]:
        count={0:4,4:4,8:3,11:3,14:4}[j]
        menu.append(visible([pick(sites[t][0],'bamboo/p'+str(t+1),'aqua' if t%2 else'yellow')for t in range(j,j+count)]))
    menu.extend([visible([pick('双向走法','bamboo/paths','gold'),pick('竹亭图证','geo/r0786'),pick('主阁图证','geo/r0663')]),
        visible([pick('总目','menu','white'),tag('收路标','ywalk:stop','gray')])])
    ans['bamboo']=menu
    ways=[heading('两岸  ·  双向路标')]
    for i,name in walknames:
        ways.append(visible([text('  '+name,'gold'),walk('去程',2*i-1),walk('回程',2*i,'green'),text(' '+str(routes[i-1]['steps'])+' 步','gray')]))
    ways.extend([hint('西岸可选桥和船。走桥径直向东，行舟请自北面靠岸。'),
        visible([pick('放船','boat/embark12'),pick('水程','boat/b12'),pick('领船','boat/take'),pick('各站','bamboo'),pick('总目','menu')])])
    ans['bamboo/paths']=ways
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
    def walk(s,num,color='aqua'):
        part=text('  '+s+'  ',color)
        part['clickEvent']=dict(action='run_command',value='/function ywalk:go/'+str(num))
        return part
    def attach(names,items):
        line=visible(items)
        for k in names:
            p=path(k);old=read(p)
            if not source:file(folder/p,[t for t in old if t!=line]+[line])
            assert read(p).count(line)==1
    attach(['menu','s077','s065'],[pick('五竹亭','bamboo','gold'),pick('海岳开襟','bamboo/p9'),pick('十二条步道','bamboo/paths')])
    attach(['geo/g0784','geo/g0786','geo/g1162'],[pick('五亭北面','bamboo/p1','gold'),pick('门头看竹编','bamboo/p5'),walk('穿廊',523)])
    attach(['geo/g%04d'%i for i in range(663,673)], [pick('流香渚','bamboo/p9','gold'),pick('三层看湖','bamboo/p17'),walk('上三层',537)])
    attach(['boat/b12','boat/pier12'],[walk('免跳离船',557,'gold'),walk('登主阁',537),walk('到南埠',551)])
    attach(['boat/embark12'],[walk('步行上桥',549,'gold'),pick('领船','boat/take'),pick('北埠走法','boat/pier12')])
    assert read(path('boat/embark12'))[0]=='tp @s 3507.5 67 1215.5 -90 54'
    assert read(path('boat/pier12'))[0].startswith('tp @s 3727.5 69 1152.5')
    assert '先向东移一格'in ''.join(read(path('boat/b12')))
    report=dict(entries=18,stops=info,walks=walknames,functions=len(commands))
    if source:
        z.close()
        assert json.loads(json.dumps(report))==json.loads((work/'stops.json').read_text('utf8'))
    (work/('stops-zip.json' if source else 'stops.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print('PASS bamboo tour','zip' if source else 'world',len(info),len(commands),len(walknames))
if __name__=='__main__':run(*sys.argv[1:])
