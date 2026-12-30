"""西池水钟。只由玩家启动。按拍触发、无 tick 标签、无强制加载，不改世界时间。"""
from zodiacpost import *
import jets,tour,zipfile,re
from tour import text,visible,file,jsonstr
from pathlib import Path
from functools import lru_cache
dataroot='datapacks/three_gardens/data/'
where='3873.5 74.5 648.5'
near='@a[distance=..80]'
ns='yzodiac:'
tints=('aqua','yellow')
def button(title,path,color='aqua'):
    a=text('  '+title+'  ',color,path)
    if ':'in path:a['clickEvent']['value']='/function '+path
    return a
def note(s,col='gray'):return visible([text(s,col)])
def short(k):return f'look/{k+1:02d}'
def look(k):return ns+short(k)
def select(S):
    def see(k):return button(jets.label(k),look(k),tints[k%2])
    links=[visible([see(k)for k in row])for row in ([11,9,7,5,3,1],[10,8,6,4,2,0])]
    menu=[note('海晏堂西池　·　近看十二像','gold'),note('面向东，左北右南。下表由外向中轴，北列在上。','white'),
        *links,note('落脚在座前石沿。请站定观看，退一步就是水池。'),
        visible([button('西南岸','geo/g0788','green'),button('水钟','zodiac','gold'),button('西面铜版','copper/n10')])]
    out={'seats':menu}
    for k,row in enumerate(S):
        a=animals[k];cm=a['measuredCm']
        size=('据图录校高 %g 厘米'%cm['height']+('，长 %g 厘米'%cm['length']if cm['length']else'')+'。')if cm['height']else'首部尺度取版画比例推拟。'
        pos=' '.join('%g'%u if u<1000 else '%.3f'%u for u in row['foot'])
        cmds=[f"tp @s {pos} {row['yaw']} {row['pitch']}",
            note(jets.label(k)+'　·　'+a['row']+'列第'+str(a['indexFromAxis'])+'座','gold'),
            note(a['posture'],'white'),note(a['hand'],'white'),note(size+'衣纹和用色为推拟。'),
            visible([button('上一座',look((k-1)%12)),button('本口短喷',jets.page(k),'gold'),button('下一座',look((k+1)%12)),button('全列',ns+'seats','yellow'),button('回岸','geo/g0788','green')])]
        out[short(k)]=cmds
    return out
def particle(k,j,p):
    ink='0.32 0.79 1.0 1.45'if (k+j)%3 else'0.83 0.955 1.0 1.28'
    return 'particle minecraft:dust '+ink+' '+' '.join('%.4f'%x for x in p)+' 0 0 0 0 1 force '+near
def commands(g):
    out={};names=[];timeline=[]
    # 各口起涌，稳定一段，随后由嘴边向池心逐段收束。午时齐喷作为末尾另演。
    for k in range(13):
        total=12 if k<12 else 16
        t=jets.label(k)if k<12 else'正午同喷 · 推演'
        for j in range(total):
            name=f'pulse/{k+1:02d}_{j:02d}'
            signs=[k]if k<12 else range(12)
            names.append(name);timeline.append([name,4*(len(names)-1),t])
            body=[]
            if j==0:
                body.append('title '+near+' actionbar '+jsonstr(text(t,'gold')))
            for z in signs:
                arc=g['arcs'][z]
                duration=20*arc['duration']
                a=(j*4-(total-1)*4+duration)/duration
                b=(j*4+4)/duration
                points=list(jets.flow(z))
                for r,q in enumerate(points):
                    frac=r/(len(points)-1)
                    if a-.00001<=frac<=b+.00001:
                        body.append(particle(z,j+r,q))
                if b>=1 and a<=1:
                    end=' '.join('%.4f'%x for x in arc['end'])
                    body.append('particle minecraft:splash '+end+' 0.088 0.037 0.088 0.04 3 force '+near)
            out['line/'+name[6:]]=body
    scoped='execute in minecraft:overworld positioned '+where
    play=scoped+' if entity '+near+' run function '+ns
    for i,name in enumerate(names):
        seq=[play+'line/'+name[6:]]
        if i<len(names)-1:seq+=['schedule function '+ns+names[i+1]+' 4t replace']
        else:seq+=['schedule function '+ns+'done 4t replace']
        out[name]=seq
    out['done']=[scoped+' run title '+near+' actionbar '+jsonstr(text('海晏堂　·　演示完毕','aqua'))]
    out['clear']=['schedule clear '+ns+name for name in names[1:]+['done',names[0]]]
    out['stop']=['function '+ns+'clear',note('本轮演示已停。可从水钟菜单复看。','aqua')]
    for name,first,title in [('cycle',names[0],'十二时辰轮喷，末演正午齐喷'),('noon',names[-16],'正午齐喷推演')]:
        out[name]=[scoped+' unless entity @s[distance=..80] run '+note('请先到海晏堂西岸，点击水钟再试。','yellow'),
          scoped+' if entity @s[distance=..80] run function '+ns+'start/'+name]
        out['start/'+name]=['function '+ns+'clear','function '+ns+first,
          visible([text(title+'　','aqua'),button('中止',ns+'stop','red'),button('水钟','zodiac','gold')])]
    # 主演示和结束均不改动常设实体。只有点击收起或恢复才改变版画定格水弧的可见距离。
    for name,value,title in [('hide','0.0','已收起版画中的马口水弧。'),('ink','1.14','已恢复铜版第十幅的马口水弧。')]:
        pick='@e[type=minecraft:block_display,tag=ymy_zodiac43_part10,distance=..35]'
        scoped2=scoped+' if entity @s[distance=..80]'
        out[name]=[scoped+' unless entity @s[distance=..80] run '+note('请先到海晏堂西岸。','yellow'),
          scoped2+' as '+pick+' run data merge entity @s {view_range:'+value+'f}',
          scoped2+' if entity '+pick+' run '+visible([text(title,'white'),button('复原',ns+'ink','yellow'),button('水钟','zodiac','aqua')]),
          scoped2+' unless entity '+pick+' run '+note('请靠近水池，等座像显示后再点。','yellow')]
    return out,timeline
def run(src=None,tag=None):
    check()
    g=json.loads(model.read_text('utf8'))
    vol=Volume(3861,68,621,3895,79,676,src,tag)
    views=stations(g,vol)
    assert views==json.loads((directory/'stations.json').read_text('utf8'))
    show,track=commands(g)
    show.update(select(views))
    def path(key):return dataroot+key.replace(':','/functions/')+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src);keys=set(z.namelist())
        exists=lambda key:tag+'/'+path(key)in keys
        read=lambda key:z.read(tag+'/'+path(key)).decode('utf8').splitlines()
        only={w[len(tag+'/'+dataroot+'yzodiac/functions/'):-11]for w in keys if w.startswith(tag+'/'+dataroot+'yzodiac/functions/')and w.endswith('.mcfunction')}
    else:
        root=folder/(dataroot+'ymy/functions')
        jets.files(root)
        exists=lambda key:(folder/path(key)).is_file()
        read=lambda key:(folder/path(key)).read_text('utf8').splitlines()
        for k,program in show.items():file(folder/path(ns+k),program)
        here=folder/(dataroot+'yzodiac/functions')
        only={str(f.relative_to(here).as_posix())[:-11]for f in here.rglob('*.mcfunction')}
    assert only==set(show)
    pages=['ymy:'+jets.page(j)for j in range(12)]
    action=visible([button('看十二像',ns+'seats','yellow'),button('十二时轮喷',ns+'cycle','aqua'),button('演正午',ns+'noon','gold'),button('停演',ns+'stop','red')])
    link=visible([button('海晏堂水钟','zodiac','gold'),button('十二像近观',ns+'seats'),button('第十幅','copper/n10','yellow')])
    more={'ymy:zodiac':[action,visible([button('收起马口定格',ns+'hide','gray'),button('恢复马口定格',ns+'ink','yellow')]),
        note('演示约 32 秒，池畔可见。定格开关会保留，复原请点恢复。')],
        'ymy:menu':[link],'ymy:geo/g0788':[action,link],'ymy:s078':[action,link],
        'ymy:geo/g0787':[link],'ymy:geo/g0789':[link],'ymy:geo/g1290':[link]}
    for k,key in enumerate(pages):
        more[key]=[visible([button('近看'+jets.label(k),look(k),'yellow'),button('近观全列',ns+'seats')])]
    for key,lines in more.items():
        a=read(key)
        if not src:file(folder/path(key),[s for s in a if s not in lines]+lines)
        assert all(read(key).count(s)==1 for s in lines)
    whole={ns+k:v for k,v in show.items()}
    for key,lines in whole.items():assert read(key)==lines
    whole.update(more)
    trajectories=[]
    for i,key in enumerate(pages):
        q=read(key)
        a=list(jets.jet(i))
        assert q[:len(a)]==a
        p=np.array([line.split('minecraft:dust ')[1].split()[4:7] for line in a],float)
        assert abs(p[0]-v(g['arcs'][i]['start'])).max()<.00051
        assert abs(p[-1]-v(g['arcs'][i]['end'])).max()<.00051
        trajectories.extend(a)
    assert len(trajectories)==588 and read('ymy:zodiac/all')[:588]==trajectories
    edges=defaultdict(list)
    count=0
    for k,program in whole.items():
        for s in program:
            assert len(s.encode())<32767
            for dst in re.findall(r'function ([a-z]+:[a-z0-9_\/]+)',s):
                assert exists(dst),(k,dst)
                edges[k].append(dst);count+=1
    seen=set(more);pending=list(seen)
    while pending:
        for k in edges[pending.pop()]:
            if k not in seen:pending.append(k);seen.add(k)
    assert set(whole)<=seen,set(whole)-seen
    assert len(track)==160
    for index,(name,t,title)in enumerate(track):
        assert t==4*index and show[name][-1]=='schedule function '+ns+(track[index+1][0]if index<len(track)-1 else'done')+' 4t replace'
        assert 'schedule clear '+ns+name in show['clear']
    assert set(s for seq in show.values()for s in seq if 'data merge' in s)=={show['hide'][1],show['ink'][1]}
    assert all(not re.search(r'(?:^| )(?:kill|forceload|summon|setblock|fill|time|weather|gamemode|scoreboard) ',s)for seq in show.values()for s in seq)
    report=dict(commands=len(show),links=count,timeline=track,ticks=4*len(track),views=views,counts=[len(list(jets.flow(i)))for i in range(12)],
        points=sum(s.startswith('particle ') for program in show.values() for s in program),staticPieces=sum(row[1]==10 for row in g['rows']))
    if src:
        z.close()
        assert report==json.loads((directory/'show.json').read_text('utf8'))
    keep(directory/('show-zip.json'if src else'show.json'),report)
    print('PASS Haiyan commands','zip'if src else'world',len(show),count,report['ticks'],report['points'])
if __name__=='__main__':run(*sys.argv[1:])
