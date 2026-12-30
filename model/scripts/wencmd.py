"""文源阁。按层与四部查架，逐架抽函，逐项核对原版命令。"""
from wen import *
from volume import folder,Volume
from tour import text,visible,file,jsonstr
from feathercmd import button,line,vector,dataroot
import zipfile,re
from math import atan2,hypot,degrees
label='ywen:'
period=72
ticks=10
def field(value):return ' '.join(map(str,value))
def relocate(foot,target):
    x,y,z=foot
    dx,dy,dz=np.array(target)-[x+.5,y+1.62,z+.5]
    yaw=round(-degrees(atan2(dx,dz)),2);pitch=round(-degrees(atan2(dy,hypot(dx,dz))),2)
    return 'tp @s '+field([x+.5,y,z+.5,yaw,pitch])
def motions(g,s,state,proof):
    out=[]
    for j in s['pull']:
        b,layer,m,p,d,q=g['rows'][j]
        assert b+1==s['no']
        pos=p.copy()
        if state==0:pos[0]+=s['face']*advance
        t='{translation:'+vector(pos)+',left_rotation:'+vector(q)+',scale:'+vector(d)+',right_rotation:[0f,0f,0f,1f]}'
        out.append('data merge entity '+str(ident(j))+' {start_interpolation:0,interpolation_duration:'+str(ticks)+',transformation:'+t+'}')
        proof.append(' '.join([str(2*b+state),str(ident(j)),*('%.8f'%v for v in ship.corner(pos,d,q).ravel())]))
    assert len(out)==26
    return out
def program(g,fit,info):
    out={};more={};proof=[]
    def tip(label_,key,color='aqua'):return button(label_,label+key,color)
    sheets=info['items']
    for m in sheets:out['map/'+m['key']]=[m['command']]
    pages=visible([tip('红封图','map/cover','red'),tip('印迹图','map/stamp','gold'),button('藏书目','wen','green')])
    out['read']=[relocate(fit['reading'][-1],[1478.76,72.12,740.92]),line('案上红封、印迹取自史部残本书影。摊卷、笔砚与案位均属陈设推拟。','white'),
       line('点下方图名领取手持图。地图已限色，建议先留两格物品栏。'),pages,
       visible([tip('读红封','cover'),tip('看钤印','mark'),button('图证','geo/r1311','yellow')])]
    for k,foot,aim in [('cover',[1479,71,739],[1479.39,72.13,740.64]),('mark',[1478,71,739],[1478.54,72.12,741.12])]:
        out[k]=[relocate(foot,aim),line('原件书影见资料571第129页。模糊处照影留缺。','gold'),pages]
    menu=[line('文源阁　·　经史子集一百零三架','gold'),line('点部名选架，点图名领取本层排架图。层次与架号为游览推拟。','white')]
    names4=['经','史','子','集']
    colors4=['aqua','red','white','gray']
    for level,book in enumerate(levelNames):
        items=[tip(book+'图','map/'+sheets[level]['key'],'yellow')]
        for d,ch in enumerate(names4):
            pool=[s for s in g['seats']if s['level']==level and s['dep']==d]
            key=f'aisle/{level+1}{d+1}'
            items.append(tip(ch+str(len(pool)),key,colors4[d]))
            title=book+'　·　'+ch+'部'
            names_=[tip(ch+' '+str(s['num']).zfill(2),'look/%03d'%s['no'],'yellow'if j%2==0 else 'aqua')for j,s in enumerate(pool)]
            out[key]=[line(title+'　选架落脚','gold'),line('号次只用于找路。到架前等书架显出，再点抽函。','white')]+[visible(names_[i:i+5])for i in range(0,len(pool),5)]+[visible([button('四部总目','wen','green'),tip('明间阅书案','read')])]
        menu.append(visible(items))
    menu.extend([visible([tip('明间阅书案','read','gold'),tip('就近看经架','look/001'),button('图证','geo/r1311','yellow')]),
                 visible([button('从碑亭登阁','ywalk:go/745'),button('下楼回碑亭','ywalk:go/746','green'),button('总目','menu')]),
                 line('书衣取资料571所记。其余各书所记色别存异。')])
    terrace=visible([tip('西鹿','deer','gold'),tip('双耳鼎','ding','yellow'),tip('看东侧两座','east'),button('四部总目','wen','green')])
    for k,feet,aim in [('deer',[1475,71,773],[1468.5,74.16,771.6]),('ding',[1472,71,768],[1468.5,73.32,765.5]),('east',[1493,71,769],[1484.5,73.93,769.5])]:
        out[k]=[relocate(feet,aim),line('文源阁前月台　·　铜鹿与铜鼎各一对','gold'),
            line('数量见资料152第100页。体姿、朝向、器形、表面和位置推拟。','white'),terrace]
    menu.insert(-2,visible([tip('月台观鹿','deer','gold'),tip('近看铜鼎','ding','yellow'),button('看月台图证','geo/r0340')]))
    more['ymy:wen']=menu
    for s,t in zip(g['seats'],fit['trips']):
        no=s['no'];assert no==t['no']
        n='%03d'%no;aisle='aisle/'+str(s['level']+1)+str(s['dep']+1)
        at=levelNames[s['level']]+'　·　'+names4[s['dep']]+'部游览架 '+str(s['num']).zfill(2)
        nav=visible([tip('抽函','draw/'+n,'gold'),tip('收回','back/'+n,'white'),tip('同部换架',aisle),button('四部总目','wen','green')])
        out['look/'+n]=[relocate(t['eye'],t['aim']),line(at,'gold'),line('下格木夹、绸带与书衣一同抽出，稍后自动收回。动作是演示。','white'),nav]
        here='execute in minecraft:overworld positioned '+field(s['anchor'])+' '
        stack='@e[type=minecraft:block_display,tag=ymy_wen46_case'+str(no)+',distance=..0.15,limit=1]'
        player='@s[distance=..6]'
        for mode,where in [('draw','open'),('back','close')]:
            out[mode+'/'+n]=[here+'unless entity '+player+' run '+line('请在架前操作。','yellow'),
               here+'if entity '+player+' unless entity '+stack+' run '+line('请等书架载入后再试。','yellow'),
               here+'if entity '+player+' if entity '+stack+' run function '+label+where+'/'+n]
        out['open/'+n]=['function '+label+'extend/'+n,'schedule function '+label+'auto/'+n+' '+str(period)+'t replace']
        out['close/'+n]=['schedule clear '+label+'auto/'+n,'function '+label+'retract/'+n]
        out['auto/'+n]=[here+'if entity '+stack+' run function '+label+'retract/'+n]
        for j,path in enumerate(('extend','retract')):out[path+'/'+n]=motions(g,s,j,proof)
    link=visible([button('文源阁四部藏书','wen','gold'),tip('明间阅书案','read'),tip('到架前','look/001','yellow')])
    for key in ('menu','s030','geo/g0333','geo/g0339','geo/g0340','geo/g1309','geo/g1310','geo/g1311'):
        more['ymy:'+key]=[link]
    return out,more,'\n'.join(proof)+'\n'
def run(src=None,prefix=None):
    check()
    g=json.loads(model.read_text('utf8'));assert g==assemble()
    fit=json.loads((wdir/'fit.json').read_text('utf8'))
    info=json.loads((wdir/'maps.json').read_text('utf8'))
    v=Volume(*g['bounds'],src,prefix)
    for spot in [t['eye']for t in fit['trips']]+[[1478,71,739],[1479,71,739],[1475,71,773],[1472,71,768],[1493,71,769]]:
        x,y,z=spot
        assert v.block(x,y,z)=='air'and v.block(x,y+1,z)=='air',spot
    out,more,proof=program(g,fit,info)
    def key(k):
        nm,s=k.split(':',1)
        return dataroot+nm+'/functions/'+s+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src)
        names=set(z.namelist())
        start=prefix+'/'+dataroot+'ywen/functions/'
        read=lambda k:z.read(prefix+'/'+key(k)).decode('utf8').splitlines()
        paths={f[len(start):-11]for f in names if f.startswith(start)and f.endswith('.mcfunction')}
        exists=lambda k:prefix+'/'+key(k)in names
    else:
        assert not(folder/'session.lock').exists()
        root=folder/(dataroot+'ywen/functions')
        for k,t in out.items():file(folder/key(label+k),t)
        read=lambda k:(folder/key(k)).read_text('utf8').splitlines()
        exists=lambda k:(folder/key(k)).is_file()
        paths={str(f.relative_to(root).as_posix())[:-11]for f in root.rglob('*.mcfunction')}
    assert paths==set(out)
    for k,lines in more.items():
        own=k=='ymy:wen'
        if not src:
            prior=[]if own else [q for q in read(k)if '/function ymy:wen"'not in q]
            file(folder/key(k),prior+lines)
        assert all(read(k).count(q)==1 for q in lines),k
        if own:assert read(k)==lines
    count=0;commands=[]
    for k in sorted(out):
        lines=read(label+k)
        assert lines==out[k]
        for s in lines:
            assert not re.search(r'\b(?:forceload|fill|kill|summon|setblock|clone|gamerule)\b',s)
            for hit in re.findall(r'(?:function |schedule clear )([\w:./]+)',s):
                assert exists(hit),(k,hit)
            if s.startswith('data merge entity '):count+=1
            commands.append(k+' '+s+'\n')
    for lines in more.values():
        for s in lines:
            for hit in re.findall(r'/function ([\w:./]+)',s):
                assert exists(hit),hit
    assert count==103*2*26
    if src:z.close()
    details=dict(hash=hashlib.sha256(''.join(commands).encode()).hexdigest(),commands=len(commands),
         functions=len(out),operations=count,targets=2678,groups=103,ticks=ticks,period=period,
         expected=hashlib.sha256(proof.encode('ascii')).hexdigest())
    origin=wdir/'poses.tsv'
    if src:
        assert details==json.loads((wdir/'program.json').read_text('utf8'))
        assert origin.read_text('ascii')==proof
    else:origin.write_text(proof,'ascii',newline='\n')
    save(wdir/('playzip.json'if src else'program.json'),details)
    print('PASS Wen commands','zip' if src else 'world',len(out),len(commands),count,details['hash'])
if __name__=='__main__':run(*sys.argv[1:])
