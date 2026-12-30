"""绮春园东湖。两端至岸用行走碰撞，湖面用木船接触宽度，分开验证。"""
from pathlib import Path
import os,sys,json,hashlib,math,zipfile
import numpy as np
import compose as c,walkroute as w,legcheck as leg
from stage import CACHE,ROOT
from anvil import WORLD
from blockstates import NAME,sid
from tour import file,text,visible
from ingame import heading,pick
read=lambda q:json.loads(q.read_bytes())
n=CACHE.name.removeprefix('stage')
assert n.isdigit() and int(n)>=70
a=CACHE.with_name('audit'+n)
e=CACHE.with_name('edition'+n)
fn='datapacks/three_gardens/data/ymy/functions/'
out=a/'东湖问渡'
out.mkdir(exist_ok=True)
def emit(k,r):
 s=json.dumps(r,ensure_ascii=False,separators=(',',':'),default=lambda o:o.item()).encode()
 (out/k).write_bytes(s)
 return hashlib.sha256(s).hexdigest()
def walk(grid,p,q,num):
 x,y,z=p;X,Y,Z=q
 l=min(x,X)-4;t=min(z,Z)-4
 F=w.Walkable(c.region_box(l,t,max(x,X)+5,max(z,Z)+5,grid)[:,60-c.LOW:119-c.LOW],l,t,60)
 rows=F.line([tuple(p),tuple(q)])
 assert F.reverse(rows) and len(set(rows))==len(rows)
 for way in rows,rows[::-1]:
    assert not w.verify(F,way,num)
 return rows
def measure(grid):
 reg=read(a/'register.json')
 for i,x,z in [(841,3824,2822),(989,3892,2462),(190,1219,1675)]:
    assert reg[i-1]['place'][:3]==[x,69,z]
 route=read(ROOT/'notes/shortlegs.json')[5]
 assert route['name']=='问月楼渡绣漪轩'and any('#570'in s and '170'in s for s in route['refs'])
 q=leg.Region(route)
 leg.fill(grid,[q])
 launch=leg.launch(q,route);land=leg.land(q,route)
 returnStart=dict(feet=[3892,67,2477],water=[3892,66,2479],pitch=54,yaw=0,direction='南',at='end',run=[[3892.5,66,2479.5],route['points'][-1]],shoreWalk=[[3892,67,z]for z in (2475,2476,2477)])
 back=leg.launch(q,dict(route,launch=returnStart))
 assert launch['passed'] and land['passed'] and back['passed']
 main=route['points']
 outward=route['launch']['run'][:-1]+main+route['landing']['approach'][1:]
 inward=returnStart['run'][:-1]+main[::-1]+[[3824.5,66,2727.5]]
 runs=[]
 for track in (outward,inward,main):
    row=leg.run(q,track)
    assert row['passed'] and row['minAir']>=3 and row['width']>=1.54,row
    runs.append(row)
 # 用两端放船用的水格中心连主航道。对整段折线与方块外缘做连续碰撞测试。
 align=inward[::-1]
 cols=set()
 for v1,v2 in zip(align,align[1:]):
    c.check()
    a0,b0=leg.water(v1),leg.water(v2)
    zz,xx=np.mgrid[math.floor(min(a0[1],b0[1]))-3:math.ceil(max(a0[1],b0[1]))+3,math.floor(min(a0[0],b0[0]))-3:math.ceil(max(a0[0],b0[0]))+3]
    ok=leg.contact(a0,b0,xx,zz)<1.5-1e-8
    cols.update((int(x),int(z))for x,z in zip(xx[ok],zz[ok]))
 for x,z in cols:
    assert [NAME[q.block(x,h,z)]for h in range(65,69)]==['water','air','air','air'],(x,z)
 shore=[walk(grid,[3824,69,2822],[3824,67,2729],841),walk(grid,[3892,67,2477],[3892,69,2462],989),walk(grid,[1219,69,1675],[1219,68,1677],190)]
 assert [len(v)-1 for v in shore]==[93,15,2]
 assert all(F[1]==67 for F in shore[0][-3:]+shore[1][:3])
 # 上下天光校改。西带是原指令所用放船点，东带只校验压面。
 b=c.region_box(1217,1674,1232,1682,grid)
 for x in (1219,1229):
    assert NAME[b[3,67-c.LOW,x-1217]]=='polished_diorite'
    assert NAME[b[2,68-c.LOW,x-1217]]=='quartz_slab'
    assert all(NAME[b[z-1674,k-c.LOW,u-1217]]==('water' if k==65 else'air')for z in (1678,1679,1680)for u in (x-1,x,x+1)for k in range(65,69))
 assert read(a/'boatcheck.json')['routes'][0]['embark']['measurement']['stepback']==[[1219,68,1677],[1219,68.5,1676],[1219,69,1675]]
 return dict(shore=shore,sweep=sorted(cols),tracks=[outward,inward,main],checks=runs,drop=[launch,back],land=land,refs=route['refs'])
def plans():
 menu=[
 heading('东湖问渡　问月楼与凤麟洲'),
 visible([text('据刘阳记述，太后一般从问月楼码头乘船，在绣漪轩前登岛。湖中折点按复原水面拟定。','gray')]),
 visible([text('一　','gold'),text('从楼南向北直穿明间，下北阶，沿甬路到木埠。全程 93 步。')]),
 visible([pick('到楼南','geo/g0841','yellow'),pick('到木埠','boat/embark6'),pick('取木船','boat/take','green')]),
 visible([text('二　','gold'),text('在第二格水上放船。先向北，出埠后向右偏约 17°，临岛转回正北。')]),
 visible([pick('领水路图','maps/m131'),pick('显航标','boat/light20','yellow'),pick('看沿途','boat/b6')]),
 visible([text('三　','gold'),text('停稳后朝北离船。从石阶边直走 15 步到绣漪轩前，循两廊访正殿。')]),
 visible([pick('到石埠','boat/pier6'),pick('到轩前','geo/g0989','yellow'),pick('到岛间桥','geo/g0991')]),
 visible([pick('返程放船','boat/wenyue_back','green'),pick('近岸水路','boat/near'),pick('总目','menu','white')])]
 reverse=[
 'tp @s 3892.5 67 2477.5 0 54',
 heading('从绣漪轩回问月楼'),
 visible([text('这是返程游线。面南朝第二格水面放船。出埠后向右偏约 17°，临岸转向正南。','white')]),
 visible([text('在木埠外停稳，向南离船。循木阶、甬路和楼内明间回到南面。','gray')]),
 visible([pick('取木船','boat/take','green'),pick('显航标','boat/light20','yellow'),pick('领水路图','maps/m131'),pick('东湖问渡','boat/wenyue')])]
 bridge=visible([pick('东湖问渡　从楼前到岛上','boat/wenyue','green')])
 return {'boat/wenyue':menu,'boat/wenyue_back':reverse}, {k:bridge for k in ['boat/b6','boat/embark6','boat/pier6','geo/g0841','geo/g0989','geo/g0991']}
def articles(where):
 p,move=plans()
 check=c.check
 if where=='install':
    for k,rows in p.items():
        check()
        file(e/WORLD/(fn+k+'.mcfunction'),rows)
    for k,row in move.items():
        check()
        path=e/WORLD/(fn+k+'.mcfunction')
        src=path.read_text('utf8').splitlines()
        if row not in src:file(path,src+[row])
 z=None
 if where=='game':
    z=zipfile.ZipFile(ROOT/'output'/sys.argv[2]/'圆明三园·Java 1.20.1.zip')
 def get(k):
    nm=fn+k+'.mcfunction'
    return (z.read(sys.argv[3]+'/'+nm)if z else (e/WORLD/nm).read_bytes()).decode('utf-8').splitlines()
 try:
    for k,r in p.items():assert get(k)==r
    for k,r in move.items():assert get(k).count(r)==1
    assert get('boat/embark6')[0]=='tp @s 3824.5 67 2729.5 180 54'
    assert get('geo/g0841')[0].startswith('tp @s 3824.5 69 2822.5 ')
    assert get('geo/g0989')[0].startswith('tp @s 3892.5 69 2462.5 ')
    assert get('boat/pier6')[0].startswith('tp @s 3892.5 67 2477.5 ')
    assert '/function ymy:maps/m131'in str(get('boat/b6'))
    assert len(get('boat/light20'))>95
    for k in ['boat/take','boat/light20','maps/m131','menu','boat/near']:assert get(k)
    emit(where+'-舟行.json',{k:get(k)for k in list(p)+list(move)})
 finally:
    if z:z.close()
if __name__=='__main__':
 mode=sys.argv[1]
 for target in (['stage','signed']if mode=='proof'else ['game']if mode=='game'else[]):
    grid={'stage':CACHE/'grid','signed':CACHE/'lettergrid','game':a/'步行网络/存档复读'}[target]
    q=measure(grid)
    sha=emit(target+'.json',q)
    assert sha==hashlib.sha256((out/'stage.json').read_bytes()).hexdigest()
    print('PASS',target,sha,len(q['sweep']),[(r['length'],r['width'],r['minAir'])for r in q['checks']])
 if mode in ('install','game','world'):
    articles(mode)
    print('PASS',mode,'东湖问渡')
