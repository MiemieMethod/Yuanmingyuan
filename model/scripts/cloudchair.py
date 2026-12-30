"""清音阁的一次空椅试演。资料 5 文件第 183 页，资料 2 第 186 至 189 页。
只在本次函数明确调用时装设。椅形、花纹、绳长、运转速度和木轴缠法用于展示。
"""
from volume import *
from math import sin,cos,pi,atan2,acos
from collections import Counter
import shipdetail as ship,re,json
work=audit/'theatre'
origin=[1932.5,80.,1334.5]
data='datapacks/three_gardens/data/'
y0,y1=71.06,85.49
yhook=3.045
ytop=89.22
palette={'wood':['stripped_dark_oak_wood','49281b'],'light':['stripped_spruce_wood','805235'],
 'lac':['mangrove_planks','973a24'],'red':['red_terracotta','af492d'],'ink':['polished_blackstone','302629'],
 'blue':['warped_planks','206768'],'green':['oxidized_cut_copper','4f9881'],'cream':['bone_block','f0ddb4'],
 'gold':['gold_block','efb845'],'brass':['raw_gold_block','d5973c'],'copper':['waxed_cut_copper','bc6f46'],
 'linen':['stripped_birch_wood','d6b583'],'rope':['brown_mushroom_block','ac8563'],
 'cord':['stripped_oak_wood','bd8d59'],'seat':['crimson_planks','862d43'],'coal':['gray_terracotta','412e29']}
layers=['榫架','漆座','金边与卷云','四角软绳','悬绳','井架滑车','北轴与绕绳','转柄']
def rnd(a):return [round(float(x),7) for x in a]
def norm(a):return a/np.linalg.norm(a)
def design():
    parts=[]
    def cube(g,m,p,sz,q=(0,0,0,1)):
        p=np.asarray(p,dtype=float);s=np.asarray(sz,dtype=float)
        if g>=5:p[1]-=origin[1]
        assert m in palette and min(s)>0 and abs(float(np.linalg.norm(q))-1)<1e-6
        parts.append([g,m,rnd(p-ship.matrix(q)@(s*.5)),rnd(s),rnd(q)])
    def rod(g,m,a,b,w,h=0,extra=.014):
        a,b=np.array(a),np.array(b)
        d=b-a;dx,dy,dz=norm(d)
        q=norm(np.array([0,-dz,dy,1+dx])) if dx>-.99999999 else [0,0,1,0]
        cube(g,m,(a+b)*.5,[float(np.linalg.norm(d))+extra,w,h or w],q)
    def hoop(g,m,c,r,a,b,w,h,div=16):
        points=[np.array(c)+r*(np.array(a)*cos(i*2*pi/div)+np.array(b)*sin(i*2*pi/div)) for i in range(div)]
        for p,q in zip(points,points[1:]+points[:1]):rod(g,m,p,q,w,h,.009)
    def arc(g,m,c,r,u,v,count,w):
        x,y,z=c
        pp=[(x+r*cos(t),y+r*sin(t),z)for t in np.linspace(u,v,count+1)]
        for p,q in zip(pp,pp[1:]):rod(g,m,p,q,w,extra=.012)
    # 开口朝北。两根底枨，座屉、软垫、靠背与扶手。尺度和曲线不作原器实测。
    cube(0,'wood',[0,.226,0],[1.86,.18,1.39])
    cube(1,'lac',[0,.337,0],[1.94,.112,1.48])
    cube(2,'gold',[0,.402,0],[1.943,.026,1.486])
    cube(1,'seat',[0,.459,-.065],[1.48,.109,1.012])
    cube(1,'red',[0,.494,-.065],[1.36,.065,.95])
    for s in (-1,1):
        cube(0,'wood',[s*.625,.071,0],[.147,.142,1.53])
        for t in (-1,1):
            cube(2,'brass',[s*.625,.076,t*.702],[.159,.152,.103])
            y=.946 if t>0 else .67
            cube(1,'lac',[s*.83,y,t*.56],[.127,2*(y-.36),.122])
            cube(2,'gold',[s*.83,.515,t*.56],[.144,.062,.141])
            cube(2,'gold',[s*.83,y*2-.344,t*.56],[.156,.067,.15])
        rod(1,'lac',[s*.83,.953,-.686],[s*.83,1.168,.61],.12,.132)
        rod(2,'gold',[s*.83,.997,-.686],[s*.83,1.216,.61],.046,.14)
        for t in (-.26,.08,.35):cube(1,'blue',[s*.83,.731,t],[.082,.63+.265*t,.054])
        cube(1,'lac',[s*.716,1.035,.578],[.081,1.1,.086])
        cube(2,'gold',[s*.659,1.04,.548],[.031,1.08,.062])
        rod(1,'lac',[s*.88,1.596,.576],[s*.22,1.709,.576],.107,.097)
        rod(2,'gold',[s*.88,1.652,.576],[s*.22,1.765,.576],.039,.096)
        for side in (-1,1):
            # 绳脚从屉下到座边，避开两侧扶手，至上端四绳合一。
            heel=[s*.962,.282,side*.612]
            tip=[s*.97,1.678,side*.714]
            cube(2,'brass',heel,[.142,.14,.15])
            rod(3,'linen',heel,tip,.046)
            rod(3,'linen',tip,[s*.039,2.913,side*.038],.044)
            cube(3,'gold',tip,[.081,.12,.092])
            rod(3,'red',[s*.966,1.558,side*.703],tip,.063)
    cube(1,'wood',[0,1.00,.629],[1.438,1.122,.055])
    cube(1,'blue',[0,1.037,.578],[1.34,1.103,.087])
    cube(1,'green',[0,1.538,.57],[.734,.244,.085])
    cube(1,'lac',[0,1.723,.576],[.462,.114,.1])
    cube(2,'gold',[0,1.782,.576],[.48,.042,.115])
    for y in (.61,1.49):cube(2,'gold',[0,y,.524],[1.318,.04,.052])
    arc(2,'brass',(0,1.082,.515),.313,0,pi*2,16,.048)
    arc(2,'cream',(-.036,1.123,.476),.107,-.56,4.41,11,.044)
    for s in (-1,1):
        rod(2,'gold',[s*.043,1.021,.49],[s*.199,1.052,.49],.043)
        rod(2,'gold',[s*.121,.941,.49],[s*.26,.876,.49],.042)
        cube(2,'red',[s*.493,1.058,.485],[.071,.071,.064],[0,0,sin(pi/8),cos(pi/8)])
    rod(2,'cream',[-.236,1.02,.483],[.166,1.02,.483],.044)
    for s in (-1,1):
        # 正面牙板上的卷草向两侧收尾。
        for j in range(6):
            x=s*(.104+.146*j);v=.124+.051*sin(j*1.43)
            cube(1,'blue',[x,.319-v*.5,-.716],[.157,v,.066])
            cube(2,'gold',[x,.319-v,-.749],[.149,.026,.028])
    cube(2,'brass',[0,.214,-.725],[.19,.18,.078])
    cube(3,'cord',[0,2.923,0],[.14,.211,.144])
    for y in (2.852,2.91,2.97,3.022):cube(3,'red',[0,y,0],[.158,.026,.16])
    cube(4,'linen',[0,0,0],[.069,1,.069])
    # 福台上方铜芯与轴承。现有方块中的短链作为竖索引出点。
    ax=[1,0,0];up=[0,1,0];rz=[0,0,1]
    for s in (-1,1):
        rod(5,'light',[s*.168,90.22,-.298],[s*.168,91.20,-.34],.116)
        rod(5,'light',[s*.168,90.22,.298],[s*.168,91.20,.34],.116)
        cube(5,'wood',[s*.172,90.22,0],[.107,.214,.813])
        cube(5,'brass',[s*.257,90.22,0],[.124,.156,.154])
    cube(5,'copper',[0,90.22,0],[.588,.115,.122])
    hoop(5,'brass',[0,90.22,0],.37,up,rz,.083,.102)
    for i in range(4):
        a=i*pi/4;p=np.array([0,.356*cos(a),.356*sin(a)])
        rod(5,'copper',np.array([0,90.22,0])-p,np.array([0,90.22,0])+p,.043)
    cube(5,'copper',[0,89.231,0],[.182,.161,.179])
    cube(5,'gold',[0,89.149,0],[.125,.044,.123])
    # 北侧轴身在上台正面栏外。轴肩、绕绳和把手以读图所得位置示意。
    for j,x in enumerate([-.364,-.184,-.003,.178,.359]):
        hoop(6,'linen' if j!=2 else'cord',[x,89.5,-6],.707,up,rz,.095,.139)
    for x in (-.55,.55):
        hoop(6,'wood',[x,89.5,-6],.777,up,rz,.136,.122)
    # 给东侧的轴端添摇柄，柄轴连在铜色座上。四座三跨，不另造第四根轴。
    cube(6,'copper',[5.596,89.5,-6],[.377,.178,.178])
    cube(6,'brass',[5.769,89.5,-6],[.188,.261,.261])
    cube(7,'wood',[5.81,89.862,-6],[.105,.746,.096])
    cube(7,'copper',[5.813,90.222,-6],[.161,.147,.148])
    cube(7,'light',[6.116,90.222,-6],[.55,.093,.095])
    cube(7,'brass',[6.39,90.222,-6],[.077,.118,.117])
    return parts
def pos(g,m,p,s,q,y):
    p=np.array(p,float);s=np.array(s,float)
    if g<4:p[1]+=y-origin[1]
    if g==4:
        p[1]=y+yhook-origin[1]-.04
        s[1]=ytop-origin[1]-p[1]
    if g==7:
        axis=np.array([5.81,9.5,-6])
        t=(y-y1)/.707/2
        q=rnd([sin(t),0,0,cos(t)])
        p=axis+ship.matrix(q)@(p-axis)
    return [g,m,rnd(p),rnd(s),q]
def timing():
    # 台口前后各停一会。过井口采用连续的减速、停留和起步。
    cur=y1
    out=[]
    for end,count,hold in [(79.95,11,19),(y0,17,56),(79.95,17,19),(y1,11,0)]:
        for j in range(1,count+1):
            t=j/count
            out.append([round(cur+(end-cur)*(1-cos(pi*t))*.5,7),6,hold if j==count else 0])
        cur=end
    return out
def save(p,d):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
def record(rows):
    return dict(origin=origin,blocks=palette,layers=layers,geometry=rows,low=y0,high=y1,knot=yhook,top=ytop,clock=timing())
def raw(rows,y):return [pos(*t,y)for t in rows]
def nlist(v):return '['+','.join(format(float(x),'.7f').rstrip('0').rstrip('.')+'f'for x in v)+']'
def dump(v):return json.dumps(v,separators=(',',':'),ensure_ascii=False)
def part(i):return 'qc%03d'%i
key='ymy1860_qingyin'
centre=' '.join(map(str,origin))
zone='execute in minecraft:overworld positioned '+centre+' '
def ent(i=None):
    return '@e[type=minecraft:block_display,tag='+key+',distance=..0.25'+(',tag='+part(i)+',limit=1'if i is not None else '')+']'
def transforms(row,all=False):
    g,m,p,s,q=row
    tags=['translation:'+nlist(p)]
    if all or g==4:tags.append('scale:'+nlist(s))
    if all or g==7:tags.append('left_rotation:'+nlist(q))
    if all:tags.append('right_rotation:[0f,0f,0f,1f]')
    return '{'+','.join(tags)+'}'
def spawn(i,row):
    name=palette[row[1]][0]
    return ('summon minecraft:block_display ~ ~ ~ {Tags:['+key+','+part(i)+'],NoGravity:1b,Invulnerable:1b,Silent:1b,view_range:0.9f,width:0f,height:0f,shadow_radius:0f,shadow_strength:0f,'
            +'billboard:"fixed",block_state:{Name:"minecraft:'+name+'"},transformation:'+transforms(row,True)+'}')
def speak(t,options=()):
    return 'tellraw @s '+dump(['',dict(text='  清音阁　',color='gold'),dict(text=t,color='white')]+[dict(text='  ['+title+']',color='aqua',clickEvent=dict(action='run_command',value='/function '+cmd))for title,cmd in options])
def commands(rows):
    out={}
    seq=timing()
    dest=lambda i:'cue/%02d'%i
    later=lambda i,t:'schedule function ystage:'+dest(i)+' '+str(t)+'t replace'
    opt=[('试演','ystage:show'),('撤下','ystage:stop'),('看架','ymy:theatre/p6'),('各席','ymy:theatre')]
    out['about']=[speak('空椅演示由福台井架悬至寿台，再循原路升回。'),speak('椅形、色彩和速度为示意。人不随椅移动。请在清音阁附近操作。',opt)]
    out['show']=['execute unless entity @s[type=minecraft:player] run tellraw @s {"text":"请在清音阁附近使用。"}',
        zone+'unless entity @s[type=minecraft:player,distance=..106] run '+speak('请先到同乐园看台，等舞台出现后再点试演。',[('看台','ymy:theatre/p1')]),
        zone+'if entity @s[type=minecraft:player,distance=..106] unless loaded ~ ~ ~ run '+speak('等戏楼载入再开始。',opt[:1]),
        zone+'if entity @s[type=minecraft:player,distance=..106] if loaded ~ ~ ~ run function ystage:local/play']
    out['stop']=[zone+'unless loaded ~ ~ ~ run '+speak('戏楼还未载入。先到看台后再撤下。',[('看台','ymy:theatre/p1')]),
                 zone+'if loaded ~ ~ ~ run function ystage:local/tidy']
    out['local/tidy']=['function ystage:local/clear',speak('空椅和附加绳具已撤下。',opt[:1])]
    out['local/clear']=['schedule clear ystage:'+dest(i)for i in range(len(seq))]+['kill '+ent()]
    out['local/play']=['function ystage:local/clear']+[spawn(i,t)for i,t in enumerate(raw(rows,y1))]+[speak('由福台井架下放。演示按文献推拟。',opt[1:]),later(0,25)]
    for i,(y,d,h)in enumerate(seq):
        name='move/%02d'%i
        out[dest(i)]=[zone+'if entity '+ent(0)+' run function ystage:'+name]
        move=[]
        for j,t in enumerate(raw(rows,y)):
            if t[0]in(5,6):continue
            move.append('data merge entity '+ent(j)+' {interpolation_duration:'+str(d)+',start_interpolation:0,transformation:'+transforms(t)+'}')
        if i+1<len(seq):move.append(later(i+1,d+h))
        out[name]=move
    return out
def sha(buf):return hashlib.sha256(buf).hexdigest()
def audit_motion(v,rows):
    assert all(v.block(1932,y,1334)=='chain'for y in (89,90))
    assert v.block(1932,91,1334)=='waxed_cut_copper'
    # 连续运动仅沿垂线。整个椅体、四股绳及主绳都在全程净空内。
    assert v.cells([1931,71,1333,1934,89,1336],'air')==3*18*3
    assert all(v.cells([1929,y,1330,1937,y+1,1338],'air')==64 for y in (79,87))
    assert v.block(1932,70,1334)=='spruce_trapdoor'
    seq=timing()
    assert seq[-1][0]==y1 and min(t[0]for t in seq)==y0
    assert max(abs(a[0]-b[0])/.707 for a,b in zip(seq,seq[1:]))<pi/2
    m=[]
    # 按变换后八角验证净空，另查升降过程中绳头与索尾的连续覆盖。
    for y,_,_ in [[y1,0,0]]+seq:
        w=[];k=[]
        for g,material,p,s,q in raw(rows,y):
            assert all(val>0 for val in s) and abs(np.linalg.norm(q)-1)<1e-6
            corners=ship.corner(p,s,q)+np.array(origin)
            if g<4:w.extend(corners)
            elif g==4:k.extend(corners)
        a=np.min(w,axis=0);b=np.max(w,axis=0);rope=np.asarray(k)
        assert all(a>=[1931,71,1333]) and all(b<=[1934,89,1336]),(a,b)
        assert 0<=b[1]-rope[:,1].min()<=.08 and abs(rope[:,1].max()-ytop)<.0001
        assert abs(a[1]-y)<.0001
        m.append([rnd(a),rnd(b),round(float(np.ptp(rope[:,1])),6)])
    return dict(chair=m,clear=[1931,71,1333,1934,89,1336],apertures=[8,8],volume=v.report(),ticks=25+sum(s+h for y,s,h in seq),
                groups=dict(Counter(t[0]for t in rows)),parts=len(rows),frames=len(seq))
def run(source=None,tag=None):
    check()
    rows=design()
    geo=record(rows)
    ans=commands(rows)
    sub=data+'ystage/functions/'
    paths={sub+k+'.mcfunction':('\n'.join(v)+'\n').encode('utf8')for k,v in ans.items()}
    if source:
        with zipfile.ZipFile(source)as z:
            keys={p[len(tag)+1:]for p in z.namelist() if p.startswith(tag+'/'+sub)and p.endswith('.mcfunction')}
            assert keys==set(paths)
            for p,v in paths.items():assert z.read(tag+'/'+p)==v
    else:
        for p,v in paths.items():
            f=folder/p
            f.parent.mkdir(exist_ok=True,parents=True)
            f.write_bytes(v)
        assert len(list((folder/sub).rglob('*.mcfunction')))==len(paths)
        save(work/'chair.json',geo)
        for i,y in enumerate([y1,79.95,76.86,y0]):
            save(work/('seat%d.json'%i),record(raw(rows,y)))
    assert geo==json.loads((work/'chair.json').read_text('utf8'))
    # 独立解析最终命令中的方块、旋转和时间。安装、清除限定在同一组。
    for k,L in ans.items():
        for s in L:
            assert len(s.encode('utf8'))<32767
            for name in re.findall(r'function ystage:([a-z0-9_/]+)',s):assert name in ans
            if 'kill 'in s:assert s=='kill '+ent()
    start=ans['local/play'][1:-2]
    assert len(start)==len(rows)
    actual=[]
    for j,line in enumerate(start):
        e=nbtlib.parse_nbt(line[line.index('{'):])
        assert list(map(str,e['Tags']))==[key,part(j)]
        assert str(e['block_state']['Name'])=='minecraft:'+palette[rows[j][1]][0]
        actual.append(e['transformation'])
    for i,(y,d,hold)in enumerate([[y1,0,0]]+timing()):
        if i:
            seen=set()
            for s in ans['move/%02d'%(i-1)]:
                if s.startswith('schedule'):continue
                j=int(re.search('tag=qc([0-9]+)',s)[1])
                assert j not in seen
                seen.add(j)
                e=nbtlib.parse_nbt(s[s.index('{'):])
                assert int(e['interpolation_duration'])==d and int(e['start_interpolation'])==0
                actual[j].update(e['transformation'])
            assert seen=={j for j,r in enumerate(rows)if r[0]not in (5,6)}
        for j,(_,_,p,s,q) in enumerate(raw(rows,y)):
            for key1,expected in [('translation',p),('scale',s),('left_rotation',q),('right_rotation',[0,0,0,1])]:
                assert np.allclose(actual[j][key1],expected,atol=.000004,rtol=1e-7)
    vol=Volume(1924,68,1324,1942,96,1341,source,tag)
    check()
    summary=audit_motion(vol,rows)
    summary.update(files=len(paths),lines=sum(map(len,ans.values())),digest=sha(b''.join(paths[k]for k in sorted(paths))))
    if source:assert json.loads(dump(summary))==json.loads((work/'motion.json').read_text('utf8'))
    save(work/('motion-zip.json'if source else'motion.json'),summary)
    print('PASS Cloud chair','zip'if source else 'world',len(rows),summary['frames'],summary['ticks'],summary['files'],summary['lines'],summary['digest'])
if __name__=='__main__':run(*sys.argv[1:])
