"""风扇只在选择演示后运行，不添常驻刻驱动，不强载区块，不挪动玩家方块。"""
from feather import *
from volume import folder,Volume
from tour import text,visible,file,jsonstr
import zipfile,re
from math import atan2,hypot,degrees
ns='yfan:'
dataroot='datapacks/three_gardens/data/'
here='execute in minecraft:overworld positioned 1509.5 70 964.5 '
near='@a[distance=..28]'
fan='@e[type=minecraft:block_display,tag=ymy_feather45,distance=..1,limit=1]'
me='@s[distance=..28]'
def button(label,path,col='aqua'):
    v=text('  '+label+'  ',col,path)
    if ':'in path:v['clickEvent']['value']='/function '+path
    return v
def line(s,col='gray'):return visible([text(s,col)])
def vector(a):return '['+','.join(('%.8f'%float(v)).rstrip('0').rstrip('.')+'f'for v in a)+']'
def pose(g,k,duration=ticks):
    out=[]
    for i,((j,m,p,s,q),link)in enumerate(zip(state(g,k*360/turn),g['links'])):
        if not link:continue
        # 使用 Mojang Transformation 的 T·L·S·R 顺序，不能把羽骨的局部方向留在非等比缩放之后。
        t='{translation:'+vector(p)+',left_rotation:'+vector(q)+',scale:'+vector(s)+',right_rotation:[0f,0f,0f,1f]}'
        out.append('data merge entity '+str(ident(i))+' {start_interpolation:0,interpolation_duration:'+str(duration)+',transformation:'+t+'}')
    return out
def spots(v):
    out=[]
    for label,x,z,target,note in [
      ('明间望扇',1504,964,[1509.5,71.80,964.5],'从西座前顺轴看双扇。侧移一格，低杆和顶珠就能错开。'),
      ('双弧束翎',1507,965,[1509.5,72.05,964.5],'看黄羽间的放射骨线，两道弧束将扇面收拢。羽片数量与色阶为推拟。'),
      ('低杆曲拐',1506,962,[1509.5,70.73,964.5],'看铜拐怎样从杆端小孔中穿过。外端沿横向往复，只示传动关系。'),
      ('板后看座',1511,966,[1504.5,71.65,964.5],'从板后看向西座与围屏。东南角木板可翻，合上再走。'),
      ('西座前',1499,964,[1509.5,71.88,964.5],'由座前隔明间望东扇。样030-1以座、屏、三板和圆记彼此校核。')]:
        foot=[x+.5,70,z+.5];eye=[x+.5,71.62,z+.5]
        for h in (70,71):assert v.block(x,h,z)in ('air','cave_air')
        assert v.block(x,69,z)=='stone_bricks'
        dx,dy,dz=arr(target)-eye
        out.append(dict(name=label,foot=foot,eye=eye,aim=target,note=note,
            yaw=round(-degrees(atan2(dx,dz)),2),pitch=round(-degrees(atan2(dy,hypot(dx,dz))),2)))
    return out
def program(g,views):
    out={};more={}
    cmds=visible([button('演四转',ns+'play','gold'),button('停并回正',ns+'stop','red'),button('手移一刻',ns+'turns','aqua')])
    labels=['正面','斜看','侧立','回转']
    for j in range(turn):
        out['pose/%02d'%j]=pose(g,j)
    out['reset']=pose(g,0,0)
    path=lambda i:'tick/%02d'%i
    total=turn*cycles
    out['clear']=['schedule clear '+ns+path(j)for j in range(total)]+['schedule clear '+ns+'end']
    for i in range(total):
        nextKey=path(i+1) if i+1<total else 'end'
        on=here+'if entity '+fan+' if entity '+near+' run '
        out[path(i)]=[on+'function '+ns+'pose/%02d'%((i+1)%turn),
             on+'schedule function '+ns+nextKey+' '+str(ticks)+'t replace',
             here+'if entity '+fan+' unless entity '+near+' run function '+ns+'reset']
    out['end']=[here+'if entity '+fan+' run function '+ns+'reset',
        here+'run title '+near+' actionbar '+jsonstr(text('水木明瑟　·　四转已毕','gold'))]
    def nearby(name,lines):
        out[name]=[here+'unless entity '+me+' run '+line('请先到水木明瑟东次间。','yellow'),
                   here+'if entity '+me+' unless entity '+fan+' run '+line('请等扇架载入后再试。','yellow'),
                   here+'if entity '+me+' if entity '+fan+' run function '+ns+'do/'+name]
        out['do/'+name]=['function '+ns+'clear']+lines
    nearby('play',['function '+ns+'reset','schedule function '+ns+path(0)+' 3t replace',
        line('低杆往复，曲拐带动立轴。四转约十四秒，速度仅为慢演。','aqua'),cmds])
    nearby('stop',['function '+ns+'reset',line('已停，扇面回正。','aqua')])
    dial=[]
    for j,label in enumerate(labels):
        k=3*j;key='set/'+str(j)
        nearby(key,['function '+ns+'reset','function '+ns+'pose/%02d'%k,line(label+'　·　'+str(k*15)+' 度','gold')])
        dial.append(button(str(k*15)+'° '+label,ns+key))
    out['turns']=[line('水木明瑟　·　停在一刻看曲拐','gold'),visible(dial),cmds]
    menu=[line('水木明瑟　·　水法翎毛扇','gold'),line('先选位置，再点演四转。各人共看同一架扇。','white')]
    aims=[]
    for j,v in enumerate(views):
        key='look/'+str(j+1)
        out[key]=['tp @s '+' '.join(str(q)for q in v['foot']+[v['yaw'],v['pitch']]),line(v['note'],'white'),cmds,
                  visible([button('换个站位','fan','yellow'),button('读原样','geo/r0343'),button('总目','menu')])]
        aims.append(button(v['name'],ns+key,'yellow'if j%2==0 else'aqua'))
    menu.extend([visible(aims[:3]),visible(aims[3:]),cmds,line('样007-18未署年。板下轮系及晚期是否仍用此扇未明。'),
      visible([button('丰乐轩往看','ywalk:go/685'),button('由溪西回望','ywalk:go/686','green'),button('图证','geo/r0343','gold')])])
    more['ymy:fan']=menu
    link=visible([button('水木明瑟翎毛扇','fan','gold'),button('看低杆',ns+'look/3'),button('演四转',ns+'play','aqua')])
    for key in ('menu','s031','geo/g0342','geo/g0343','geo/g0344','geo/g1010'):
        more['ymy:'+key]=[link]
    return out,more
def run(src=None,prefix=None):
    check()
    g=json.loads(model.read_text('utf8'));assert g==build()
    views=spots(Volume(1490,64,949,1525,86,985,src,prefix))
    out,more=program(g,views)
    def key(k):
        nm,s=k.split(':',1)
        return dataroot+nm+'/functions/'+s+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src)
        names=set(z.namelist())
        start=prefix+'/'+dataroot+'yfan/functions/'
        read=lambda k:z.read(prefix+'/'+key(k)).decode('utf8').splitlines()
        paths={f[len(start):-11]for f in names if f.startswith(start)and f.endswith('.mcfunction')}
        exists=lambda k:prefix+'/'+key(k)in names
    else:
        assert not(folder/'session.lock').exists()
        root=folder/(dataroot+'yfan/functions')
        for k,t in out.items():file(folder/key(ns+k),t)
        read=lambda k:(folder/key(k)).read_text('utf8').splitlines()
        exists=lambda k:(folder/key(k)).is_file()
        paths={str(f.relative_to(root).as_posix())[:-11]for f in root.rglob('*.mcfunction')}
    assert paths==set(out)
    for k,lines in more.items():
        own=k=='ymy:fan'
        if not src:
            prior=[]if own else [q for q in read(k)if '/function ymy:fan"'not in q]
            file(folder/key(k),prior+lines)
        assert all(read(k).count(q)==1 for q in lines),k
        if own:assert read(k)==lines
    count=0;commands=[]
    for k in sorted(out):
        lines=read(ns+k)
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
    assert count==(turn+1)*234
    assert len(set(out['clear']))==turn*cycles+1
    if src:z.close()
    details=dict(hash=hashlib.sha256(''.join(commands).encode()).hexdigest(),commands=len(commands),
         functions=len(out),operations=count,targets=234,views=views,period=ticks*turn,turns=cycles,ticks=ticks*turn*cycles+3)
    if src:assert details==json.loads((fanDir/'program.json').read_text('utf8'))
    else:
        proof=fanDir/'poses.tsv'
        with proof.open('w',encoding='ascii',newline='\n')as handle:
            for i in range(turn):
                for j,(layer,m,p,s,q) in enumerate(state(g,i*360/turn)):
                    if not g['links'][j]:continue
                    handle.write(' '.join([str(i),str(ident(j)),*('%.8f'%v for v in ship.corner(p,s,q).ravel())])+'\n')
    save(fanDir/('playzip.json'if src else'program.json'),details)
    print('PASS fan commands','zip' if src else 'world',len(out),len(commands),count,details['ticks'],details['hash'])
if __name__=='__main__':run(*sys.argv[1:])
