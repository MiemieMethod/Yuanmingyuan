"""由御座前分往东西两门。可点看门上细节、沿旧路引导或反向查步。"""
from baroqueeyes import *
from volume import folder
from tour import text,visible,file
from feathercmd import line,button,dataroot
from huntcmd import field
import zipfile,re
domain='ygates:'
def jump(s,title='',color='aqua'):
    return button(title or s['title'],domain+'at/'+s['key'],color)
def gate(k):
    return ['execute unless dimension minecraft:overworld run '+line('请先回到主世界。','yellow'),
            'execute if dimension minecraft:overworld run function '+domain+k]
def ret():
    return visible([button('洋门目录','baroque','gold'),button('借望远镜','yscreen:glass','green'),button('石屏','screen'),button('方塔','obelisk'),button('三园','menu','white')])
def trail(k):
    d='东西'[k];t='ew'[k]
    return visible([button('亮出'+d+'线',domain+'trail/'+t,'yellow'),button('从御座前走','ywalk:go/'+str(1447+2*k)),button('从泽兰堂走','ywalk:go/'+str(1448+2*k),'green')])
def make(spots,paths):
    out={};more={}
    menu=[line('观水法  ·  过洋门到泽兰堂','gold'),line('面向御座，左手往东。循弧路上十级，穿两道门到堂北月台。点部位可在原地看。','white')]
    for k,path in enumerate(paths):
        side='ew'[k];short='东西'[k]
        group=spots[k*17:k*17+17]
        menu.append(line(short+'线  '+str(path['steps'])+' 步     '+group[0]['name']+'  →  '+group[-1]['name'],'gold'))
        for j in (0,6,12):menu.append(visible([jump(s)for s in group[j:j+6]]))
        menu.append(trail(k))
        out['trail/'+side]=gate('draw/'+side)
        centre=field([4204.5+25*(1-2*k),71,697.5]);prefix='execute positioned '+centre+' '
        entity='@s[type=minecraft:player,distance=..45]'
        r=[prefix+'unless entity '+entity+' run '+line('请先到'+short+'洋门附近，或从御座前出发。','yellow')]
        for m,(x,y,z)in enumerate(path['path']):
            tint='1 0.68 0.13 1.26' if m in path['stops']else ('0.23 0.83 0.96 0.94'if not k else'0.45 0.92 0.54 0.94')
            assert np.linalg.norm(V([x+.5,y,z+.5])-V([4204.5+25*(1-2*k),71,697.5]))<45
            r.append(prefix+'if entity '+entity+' run particle minecraft:dust '+tint+' '+field([x+.5,round(y+.13,2),z+.5])+' 0.04 0.018 0.04 0 3 force @s')
        out['draw/'+side]=r+[trail(k)]
        for i,t in enumerate(group):
            key=t['key'];x,y,z=t['foot'];other=spots[17*(1-k)+i]
            out['at/'+key]=gate('see/'+key)
            body=['tp @s '+field([x+.5,y,z+.5,t['yaw'],t['pitch']]),
                  line(t['name']+'  ·  '+t['title']+'     '+str(t['station'])+' / '+str(path['steps'])+' 步','gold'),
                  line(t['note'],'white'),
                  visible([jump(group[(i-1)%17],'前一处'),jump(group[(i+1)%17],'后一处','yellow'),jump(other,other['name']+'同处','green')]),
                  trail(k),ret()]
            out['see/'+key]=body
    menu+=[line('夹门双扇为通行而开启。门背、南墙山花及坡长有推拟。两路金点为转折，亮线可重复点看。'),ret()]
    more['ymy:baroque']=menu
    for key in ['menu','s159','geo/g0799','geo/g1214']+['geo/g'+str(i)for i in range(1403,1409)]:
        more['ymy:'+key]=[visible([button('洋门与夹道','baroque','gold'),jump(spots[4],'东券'),jump(spots[21],'西券','green')])]
    return out,more
def run(src=None,prefix=None):
    check();v=Volume(*bounds,src,prefix)
    path=routes(v);spots=sight(v,path)
    assert len(spots)==34 and min(t['target']['n']for t in spots)==25
    for name,o in [('sight',spots),('path',path)]:
        assert json.loads((work/(name+'.json')).read_text('utf8'))==json.loads(json.dumps(o,allow_nan=False))
    out,more=make(spots,path)
    def key(k):
        u,w=k.split(':',1)
        return dataroot+u+'/functions/'+w+'.mcfunction'
    if src:
        z=zipfile.ZipFile(src);names=set(z.namelist());start=prefix+'/'+dataroot+'ygates/functions/'
        read=lambda k:z.read(prefix+'/'+key(k)).decode('utf8').splitlines()
        paths={f[len(start):-11]for f in names if f.startswith(start)and f.endswith('.mcfunction')}
        exists=lambda k:prefix+'/'+key(k)in names
    else:
        assert not(folder/'session.lock').exists()
        root=folder/(dataroot+'ygates/functions')
        for k,t in out.items():file(folder/key(domain+k),t)
        read=lambda k:(folder/key(k)).read_text('utf8').splitlines()
        exists=lambda k:(folder/key(k)).is_file()
        paths={f.relative_to(root).as_posix()[:-11]for f in root.rglob('*.mcfunction')}
    assert paths==set(out)
    for k,lines in more.items():
        own=k=='ymy:baroque'
        if not src:
            prior=[]if own else[q for q in read(k)if '/function ymy:baroque"'not in q]
            file(folder/key(k),prior+lines)
        assert all(read(k).count(q)==1 for q in lines),k
        if own:assert read(k)==lines
    counts=Counter();cmd=[];links=set()
    for k,rows in sorted({**{domain+k:q for k,q in out.items()},**more}.items()):
        if k.startswith(domain):assert read(k)==rows
        for t in rows:
            assert not re.search(r'\b(?:schedule|forceload|kill|fill|setblock|clone|gamerule|scoreboard|summon|time)\b',t)
            for dest in re.findall(r'function ([\w:./]+)',t):
                assert exists(dest),dest
                links.add(dest)
            if ' run particle 'in t:assert t.endswith(' force @s')and 'distance=..45' in t and k in ('ygates:draw/e','ygates:draw/w')
            counts[t.split()[0]]+=1;cmd.append(k+' '+t+'\n')
    assert counts['tp']==34 and len(out)==72 and all(domain+k in links for k in out)
    if src:
        assert any('/function ymy:baroque"'in t for t in read('ymy:s159'))
        z.close()
    a=dict(hash=hashlib.sha256(''.join(cmd).encode()).hexdigest(),commands=len(cmd),functions=len(out),
           counts=dict(counts),stations=spots,region=v.report(),route=path,links=len(links))
    if src:assert json.loads(json.dumps(a,allow_nan=False))==json.loads((work/'program.json').read_text('utf8'))
    save(work/('programzip.json'if src else'program.json'),a)
    print('PASS Baroque commands','zip'if src else'world',len(out),len(cmd),len(links),dict(counts),a['hash'])
if __name__=='__main__':run(*sys.argv[1:])
