"""阶前双器。与御座菜单互通。只在玩家主动点击时定位或画出一次步线。"""
from urneyes import *
from volume import folder
from tour import text,visible,file
from feathercmd import line,button,dataroot
from huntcmd import field
import zipfile,re
domain='yurn:'
def jump(r,name=None,shade='aqua'):
    return button(name or r['title'],domain+'at/'+r['key'],shade)
def nav():
    return visible([button('双器目录','urn','gold'),button('石屏','screen','aqua'),button('方塔','obelisk','green'),button('取望远镜','yscreen:glass','yellow'),button('总目','menu','white')])
def showpath():
    return visible([button('显示脚下步线','yurn:trail','yellow'),button('起点','yurn:at/e_front','aqua'),button('终点','yurn:at/w_front','aqua')])
def gate(key):
    return ['execute unless dimension minecraft:overworld run '+line('请先回到主世界。','yellow'),
            'execute if dimension minecraft:overworld run function '+domain+key]
def make(spots,path):
    out={};more={}
    menu=[line('观水法  ·  阶前兽足盖器','gold'),line('由北往南看，铜版左边是东器。点下方部位到原处看，两边都能看同一细节。','white')]
    by={q['key']:q for q in spots}
    for k in range(2):
        menu.append(line(labels[k],'yellow'))
        for j in (0,6):
            a=k*12+j;menu.append(visible([jump(s)for s in spots[a:a+6]]))
    menu+=[line('沿阶前走 84 步，从东座转向西座。淡蓝是走线，金点是停步处。可反复点亮。','gray'),showpath(),nav()]
    more['ymy:urn']=menu
    for k in ['menu','s159','geo/g1183','geo/g1184']:
        more['ymy:'+k]=[visible([button('阶前双器','urn','gold'),jump(spots[0],'东器','aqua'),jump(spots[12],'西器','aqua')])]
    for j,t in enumerate(spots):
        key=t['key'];x,y,z=t['foot'];base=t['side']*12
        prv=spots[base+(j-1)%12];nxt=spots[base+(j+1)%12];other=spots[(j+12)%24]
        out['at/'+key]=gate('see/'+key)
        lines=['tp @s '+field([x+.5,y,z+.5,t['yaw'],t['pitch']]),
            line(t['name']+'  ·  '+t['title'],'gold'),line(t['note'],'white'),
            visible([jump(prv,'上处  '+prv['title']),jump(nxt,'下处  '+nxt['title'],'yellow'),
                     jump(other,other['name']+'  '+other['title'],'green')])]
        if key in path['stations']:
            i=path['stations'].index(key)
            lines+=[line('步线  '+str(path['index'][i])+' / 84 步','gray'),showpath()]
        lines.append(nav())
        out['see/'+key]=lines
    out['trail']=gate('draw')
    centre='positioned 4204.5 69 676.5 '
    near='@s[type=minecraft:player,distance=..38]'
    cmd=['execute '+centre+'unless entity '+near+' run '+line('请先走到阶前两器附近。','yellow')]
    for j,(x,y,z)in enumerate(path['path']):
        assert np.linalg.norm(V([4204.5,69,676.5])-V([x+.5,y,z+.5]))<38
        tint='1 0.7 0.13 1.35' if j in path['index']else'0.23 0.83 0.96 0.96'
        cmd.append('execute '+centre+'if entity '+near+' run particle minecraft:dust '+tint+' '+field([x+.5,y+.134,z+.5])+' 0.04 0.018 0.04 0 3 force @s')
    cmd.append(showpath());out['draw']=cmd
    return out,more
def run(src=None,prefix=None):
    check();v=Volume(*bounds,src,prefix)
    spots=sight(v);assert len(spots)==24 and len(set(z['key']for z in spots))==24
    path=pathway(v,spots);assert len(path['path'])==85 and path['index']==[0,12,21,42,63,72,84]
    for name,o in [('sight',spots),('path',path)]:
        assert json.loads((work/(name+'.json')).read_text('utf8'))==json.loads(json.dumps(o,allow_nan=False))
    out,more=make(spots,path)
    def key(k):
        u,w=k.split(':',1)
        return dataroot+u+'/functions/'+w+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src);names=set(z.namelist());start=prefix+'/'+dataroot+'yurn/functions/'
        read=lambda k:z.read(prefix+'/'+key(k)).decode('utf8').splitlines()
        paths={f[len(start):-11]for f in names if f.startswith(start)and f.endswith('.mcfunction')}
        exists=lambda k:prefix+'/'+key(k)in names
    else:
        assert not(folder/'session.lock').exists()
        root=folder/(dataroot+'yurn/functions')
        for k,t in out.items():file(folder/key(domain+k),t)
        read=lambda k:(folder/key(k)).read_text('utf8').splitlines()
        exists=lambda k:(folder/key(k)).is_file()
        paths={f.relative_to(root).as_posix()[:-11]for f in root.rglob('*.mcfunction')}
    assert paths==set(out)
    for k,lines in more.items():
        own=k=='ymy:urn'
        if not src:
            prior=[]if own else[q for q in read(k)if '/function ymy:urn"'not in q]
            file(folder/key(k),prior+lines)
        assert all(read(k).count(q)==1 for q in lines),k
        if own:assert read(k)==lines
    counts=Counter();cmd=[];links=set()
    for k,rows in sorted({**{domain+k:q for k,q in out.items()},**more}.items()):
        if k.startswith(domain):assert read(k)==rows
        for t in rows:
            assert not re.search(r'\b(?:schedule|forceload|kill|fill|setblock|clone|gamerule|scoreboard|summon|time)\b',t)
            for dest in re.findall(r'function ([\w:./]+)',t):
                if src or dest not in ['ymy:screen','yscreen:glass','ymy:obelisk']:assert exists(dest),dest
                links.add(dest)
            if ' run particle 'in t:assert t.endswith(' force @s')and 'distance=..38' in t and k=='yurn:draw'
            counts[t.split()[0]]+=1;cmd.append(k+' '+t+'\n')
    assert counts['tp']==24 and len(out)==50 and all(domain+k in links for k in out)
    if src:
        assert any('/function ymy:urn"'in t for t in read('ymy:screen'))
        z.close()
    a=dict(hash=hashlib.sha256(''.join(cmd).encode()).hexdigest(),commands=len(cmd),functions=len(out),
           counts=dict(counts),stations=spots,region=v.report(),route=path,links=len(links))
    if src:assert json.loads(json.dumps(a,allow_nan=False))==json.loads((work/'program.json').read_text('utf8'))
    save(work/('programzip.json'if src else'program.json'),a)
    print('PASS Urn commands','zip'if src else'world',len(out),len(cmd),len(links),dict(counts),a['hash'])
if __name__=='__main__':run(*sys.argv[1:])
