"""走到大宫门前。十处真实落脚，双向环看。"""
from lion import *
from volume import folder,Volume
from tour import text,visible,file,jsonstr
from feathercmd import button,line,vector,dataroot
import zipfile,re
from math import atan2,hypot,degrees
label='ylion:'
def field(value):return ' '.join(map(str,value))
def relocate(foot,target):
    x,y,z=foot
    dx,dy,dz=np.array(target)-[x+.5,y+1.62,z+.5]
    yaw=round(-degrees(atan2(dx,dz)),2);pitch=round(-degrees(atan2(dy,hypot(dx,dz))),2)
    return 'tp @s '+field([x+.5,y,z+.5,yaw,pitch])
def program(g,spots):
    out={};more={}
    def tip(name,key,c='aqua'):return button(name,label+key,c)
    stops=visible([tip('东狮按球','east','gold'),tip('西狮抚幼','west','yellow'),tip('旧照方向','relic','aqua'),button('双狮总目','lion','green')])
    menu=[line('圆明园大宫门  ·  月台双狮','gold'),
       line('由南向北看宫门，东在右，西在左。点一处落脚，等铜狮显出后近看。','white')]
    for half in [spots[:4],spots[4:7],spots[7:]]:
        menu.append(visible([tip(t[1],t[0],'gold' if j==0 else 'yellow' if j==1 else 'aqua')for j,t in enumerate(half)]))
    menu+=[visible([button('向北穿门','ywalk:go/851','gold'),button('由东狮绕回南路','ywalk:go/852'),button('狮座图证','geo/r0002','yellow'),button('总目','menu','green')]),
        line('按旧照刻画东狮。东西分配、背面纹饰与铜座尺寸皆属推拟。')]
    more['ymy:lion']=menu
    for k,(tag,title,foot,aim,note)in enumerate(spots):
        nxt=spots[(k+1)%len(spots)]
        prev=spots[k-1]
        out[tag]=[relocate(foot,aim),line('大宫门  ·  '+title,'gold'),line(note,'white'),
             visible([tip('前一处  '+prev[1],prev[0]),tip('下一处  '+nxt[1],nxt[0],'yellow'),button('双狮总目','lion','green')])]
    for key in ('menu','s001','geo/g0001','geo/g0002','geo/g0008','geo/g0010'):
        more['ymy:'+key]=[stops]
    return out,more
def run(src=None,prefix=None):
    check()
    g=json.loads(model.read_text('utf8'));assert g==assemble()
    spots=json.loads((reference/'spots.json').read_text('utf8'))
    assert len(spots)==10 and len({t[0] for t in spots})==len(spots)
    v=Volume(*g['bounds'],src,prefix)
    floors=[]
    for tag,name,foot,aim,note in spots:
        x,y,z=foot
        assert v.block(x,y,z)=='air'and v.block(x,y+1,z)=='air',foot
        floor=v.block(x,y-1,z)
        assert floor in ('polished_diorite','smooth_stone','andesite','polished_andesite'),(tag,floor)
        floors.append([tag,foot,floor])
    out,more=program(g,spots)
    def key(k):
        nm,s=k.split(':',1)
        return dataroot+nm+'/functions/'+s+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src)
        names=set(z.namelist())
        start=prefix+'/'+dataroot+'ylion/functions/'
        read=lambda k:z.read(prefix+'/'+key(k)).decode('utf8').splitlines()
        paths={f[len(start):-11]for f in names if f.startswith(start)and f.endswith('.mcfunction')}
        exists=lambda k:prefix+'/'+key(k)in names
    else:
        assert not(folder/'session.lock').exists()
        root=folder/(dataroot+'ylion/functions')
        for k,t in out.items():file(folder/key(label+k),t)
        read=lambda k:(folder/key(k)).read_text('utf8').splitlines()
        exists=lambda k:(folder/key(k)).is_file()
        paths={str(f.relative_to(root).as_posix())[:-11]for f in root.rglob('*.mcfunction')}
    assert paths==set(out)
    for k,lines in more.items():
        own=k=='ymy:lion'
        if not src:
            prior=[]if own else [q for q in read(k)if '/function ymy:lion"'not in q]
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
            if s.startswith('tp @s '):count+=1
            commands.append(k+' '+s+'\n')
    for lines in more.values():
        for s in lines:
            for hit in re.findall(r'/function ([\w:./]+)',s):
                assert exists(hit),hit
    assert count==len(spots)
    if src:z.close()
    details=dict(hash=hashlib.sha256(''.join(commands).encode()).hexdigest(),commands=len(commands),functions=len(out),floors=floors)
    if src:assert details==json.loads((work/'program.json').read_text('utf8'))
    save(work/('playzip.json'if src else'program.json'),details)
    print('PASS Gate lion commands','zip' if src else 'world',len(out),len(commands),count,details['hash'])
if __name__=='__main__':run(*sys.argv[1:])
