"""三园演戏处。选取已经按原版碰撞复核的脚位，验算视线、步道和闭环菜单。"""
from theatreviews import *
from tour import visible,text,file
from ingame import pick,heading
import re
walks=[[300,"正楼回庭"],[299,"正面登台"],[291,"西楼看戏"],[283,"两楼入井"],[292,"曲尺登台"],[78,"井底到福台"],[79,"仙楼四梯"],[293,"入看戏殿"],[294,"穿堂上场"],[289,"穿石隧道"],[295,"穿真门"],[296,"西门上台"],[290,"绕吟玉轩"],[297,"床上看戏"],[298,"窗间上场"],[288,"入履信书屋"]]
names=['清音阁','乐奏均天','展诗应律','慎德堂']
chapters=[[2,3,1,5,6,7,4,8,9,25,26],[10,11,12,13,14],[15,16,17,18,19,27],[20,21,22,23,24,28]]
paths=[[300,299,291,283,292,78,79],[293,294,289],[295,296,290],[297,298,288]]
brief=['台前看三层，台后进两楼。到寿台中央可以试演云椅。','殿在北，台在南。穿堂、月台与两卷扮戏房依次相接。','西穿堂向北去看戏，向南入后台。东面另有吟玉轩。','西梢演戏，东次观戏。两场门都从西山墙的支摘窗间开出。']
def button(s,cmd,c='aqua'):
    b=text('  '+s+'  ',c);b['clickEvent']=dict(action='run_command',value='/function '+cmd);return b
def link(i,label=None,c='aqua'):return pick(label or names[i],'theatre/c'+str(i+1),c)
def options():
    return visible([button('空椅试演','ystage:show','yellow'),button('撤下','ystage:stop'),button('说明','ystage:about','gray'),pick('到寿台','theatre/p1')])
def note(s):return visible([text('  '+s,'gray')])
def programs():
    book=spots()
    tracks=json.loads((audit/'walk-all.json').read_text('utf8'))
    assert sorted(j for c in chapters for j in c)==list(range(1,len(book)+1))
    assert [j for c in paths for j in c]==[j for j,name in walks]
    out={}
    allmenu=[heading('三园戏台　·　观众与后台')]
    for k,idx in enumerate(chapters):
        tint='yellow'if k%2==0 else'aqua'
        allmenu.append(visible([link(k,names[k],tint),pick('看台','theatre/p'+str(idx[0])),pick('步道','theatre/r'+str(k+1),'green')]))
        sub=[heading(names[k]+'　·　站位'),note(brief[k])]
        for j in range(0,len(idx),3):
            sub.append(visible([pick(book[i-1]['label'],'theatre/p'+str(i),'yellow'if i%2 else'aqua')for i in idx[j:j+3]]))
        if k==0:sub.append(options())
        sub.append(visible([pick('双向步道','theatre/r'+str(k+1),'green'),pick('换戏场','theatre'),pick('总目','menu')]))
        out['theatre/c'+str(k+1)]=sub
        buttons=[heading(names[k]+'　·　双向步道')]
        for j in paths[k]:
            no=2*j-1
            buttons.append(visible([text('  '+dict(walks)[j],'yellow'),button('去程','ywalk:go/'+str(no)),button('回程','ywalk:go/'+str(no+1),'green'),text(str(tracks[j-1]['steps'])+' 步','gray')]))
        buttons.append(visible([link(k),pick('换戏场','theatre'),button('收路标','ywalk:stop','gray')]))
        out['theatre/r'+str(k+1)]=buttons
        for j,i in enumerate(idx):
            row=book[i-1];x,y,z=row['feet']
            next=idx[(j+1)%len(idx)]
            cmds=[f"tp @s {x+.5} {y} {z+.5} {row['yaw']} {row['pitch']}",heading(row['label']),note(row['caption'])]
            if i in (1,5,6):cmds.extend([options(),note('本次空椅试演约二十三秒，可在三层间切换站位。椅形和速度推拟。'),visible([pick('福台','theatre/p6'),pick('禄台','theatre/p5'),pick('寿台','theatre/p1')])])
            cmds.append(visible([pick('下一站','theatre/p'+str(next),'yellow'),link(k),pick('步道','theatre/r'+str(k+1),'green'),pick('换戏场','theatre')]))
            out['theatre/p'+str(i)]=cmds
    if int(CACHE.name[5:])>=44:allmenu.append(visible([pick('戏场复尺','measure','gold'),text('在三处院落看新旧间距。','gray')]))
    allmenu.extend([options(),note('试演前请先到寿台。演示不移动玩家，不改变台板。'),visible([pick('总目','menu'),button('收路标','ywalk:stop','gray')])])
    out['theatre']=allmenu
    return book,out
def run(src=None,tag=None):
    check()
    stops,menu=programs()
    adder={}
    def include(keys,line):
        for k in keys:adder.setdefault(k,[]).append(visible(line))
    include(['menu'],[pick('三园戏台','theatre','gold'),pick('寿台看云椅','theatre/p1'),button('撤下云椅','ystage:stop','gray')])
    for j,(p,num) in enumerate([(26,[287,288,289,290,294,295,296,297,298,1202,1285]),(66,list(range(684,690))),(100,list(range(966,974))),(11,[127,128,129,1005])]):
        include(['s%03d'%p]+['geo/g%04d'%i for i in num],[link(j,names[j]+'站位','gold'),pick('看戏与上场','theatre/r'+str(j+1)),pick('三园戏台','theatre')])
    def home(k,ns='ymy'):return data+ns+'/functions/'+k+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src);allpaths=set(z.namelist())
        read=lambda f:z.read(tag+'/'+f).decode('utf8').splitlines()
        exists=lambda f:tag+'/'+f in allpaths
    else:
        read=lambda f:(folder/f).read_text('utf8').splitlines()
        exists=lambda f:(folder/f).exists()
    for name,lines in menu.items():
        if not src:file(folder/home(name),lines)
        assert read(home(name))==lines
    for name,lines in adder.items():
        old=read(home(name))
        if not src:file(folder/home(name),[s for s in old if s not in lines]+lines)
        here=read(home(name))
        assert all(here.count(t)==1 for t in lines)
    if not src and int(CACHE.name[5:])>=44:
        # 分站和测距菜单双向引用。先按当前分站坐标生成测距页，再核两侧链接。
        from gauge44 import verify as gauge_links
        gauge_links(stops=stops)
    count=0
    for fn,lines in list(menu.items())+list(adder.items())+list(commands(design()).items()):
        for line in lines:
            for ns,a in re.findall(r'/function ([a-z]+):([a-z0-9_/]+)',line):
                assert ns in ('ymy','ywalk','ystage') and exists(home(a,ns)),(fn,ns,a)
                count+=1
    track=json.loads((audit/'walk-all.json').read_text('utf8'))
    sr=sum(track[i-1]['steps']for i,_ in walks)
    out=dict(stops=stops,walks=walks,names=names,chapters=chapters,paths=paths,brief=brief,steps=sr,links=count,commands=len(menu))
    if src:
        z.close()
        assert out==json.loads((work/'stops.json').read_text('utf8'))
    save(work/('stops-zip.json' if src else'stops.json'),out)
    print('PASS Theatre stops','zip'if src else'world',len(stops),len(walks),sr,count,len(menu))
if __name__=='__main__':run(*sys.argv[1:])
