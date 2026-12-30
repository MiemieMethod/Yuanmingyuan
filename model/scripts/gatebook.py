"""玩家主动开合铁花门。无常驻时钟。只在本门所属的一个区块内控制两组展示件。"""
from ironsave import NS,control,labels,world,anchors,work,check,rows,model
import json,math,re,sys,hashlib,zipfile
from collections import Counter
home=world/'datapacks/three_gardens/data'
root=home/'ygate/functions'
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def item(text,color='gray',action=None):
    o=dict(text=text,color=color)
    if action:
        o['clickEvent']=dict(action='run_command',value='/function '+action)
        o['hoverEvent']=dict(action='show_text',contents=dict(text='点击　'+text.strip(),color='gold'))
    return o
def say(*parts):return 'tellraw @s '+dump(['',*parts])
def call(k):return 'function ygate:'+k
def inform(t):return say(item('  养雀笼　','gold'),item(t))
pose=[round(45*(1-math.cos(math.pi*i/16)),3)for i in range(17)]
assert pose[0]==0 and pose[-1]==90
co='3590.68 69 648.5'
location='execute in minecraft:overworld positioned '+co+' '
holder='@e[type=minecraft:block_display,tag='+control+',distance=..0.05,limit=1]'
def tagged(*s):return holder[:-1]+''.join(',tag='+q for q in s)+']'
moving=NS+'_moving'
latched=NS+'_barrier'
closing=NS+'_closing'
opening=NS+'_opening'
def aim(side):return '@e[type=minecraft:block_display,tag='+labels[side]+',distance=..3]'
def angles(deg):
    return [f'tp {aim(side)} {anchors[side][0]} 69 {anchors[side][2]} {str((1-side*2)*deg if deg else 0)} 0' for side in [0,1]]
def mot(k,add=True):return f'tag {holder} '+('add 'if add else'remove ')+k
bar='3590 69 645 3590 76 651'
unlock='execute if entity '+tagged(latched)+' run fill '+bar+' minecraft:air replace minecraft:barrier'
lock='fill '+bar+' minecraft:barrier replace minecraft:air'
empty=' '.join('if block %s %s %s minecraft:air'%(x,y,z)for x in range(3588,3591)for y in range(69,77)for z in range(645,652))
area='@e[type=!minecraft:block_display,type=!minecraft:item_frame,type=!minecraft:marker,x=3587,y=68,z=644,dx=4,dy=9,dz=8]'
local='execute at @s if dimension minecraft:overworld positioned '+co+' if entity @s[type=minecraft:player,distance=..64] '
def make():
    f={}
    f['menu']=[
        say(item('  养雀笼　','gold'),item('铜版第六、七幅均画合扇。开向穿堂按过人净空推拟。')),
        say(item('  东面看铁花　','yellow','ygate:visit'),item('西面看扇网　','yellow','ygate:west'),item('图证　','aqua','ymy:geo/r0772')),
        say(item('  合门　','gold','ygate:close'),item('开门　','green','ygate:open'),item('恢复全开　','aqua','ygate:reset'),item('三园总目','gray','ymy:menu')),
        inform('请先到穿堂外操作。合门后会挡住中轴，再开门即可通行。重载中断时点恢复全开。')]
    f['visit']=['execute in minecraft:overworld run tp @s 3604.5 69 648.5 90 -11.7',call('menu')]
    f['west']=['execute in minecraft:overworld run tp @s 3553.5 69 648.5 -90 -16.8',call('menu')]
    for key in ['close','open','reset']:
        f[key]=[
          'execute at @s unless dimension minecraft:overworld run '+inform('请先回到主世界。'),
          'execute at @s if dimension minecraft:overworld positioned '+co+' unless entity @s[type=minecraft:player,distance=..64] run '+inform('请先到养雀笼门前。'),
          local+'unless entity '+holder+' run '+inform('请等门前区块加载。'),
          local+'if entity '+holder+' run '+call('local/'+key)]
    def when(k,t):return 'execute if entity '+tagged(*k)+' run '+t
    def signal(op):return when([moving],inform('门扇正在转动。若重载后停在半途，请点恢复全开。'))
    idle='!'+moving
    f['local/close']=[signal('close'),when([idle,latched],inform('门扇已合。')),when([idle,'!'+latched],call('safe'))]
    f['safe']=['execute unless entity '+area+' '+empty+' if entity '+aim(0)+' if entity '+aim(1)+' run '+call('lock'),
            when([idle],inform('门洞或回转范围未清空，或门扇未就位。退到门外再试。'))]
    f['lock']=[lock,mot(latched),mot(moving),mot(closing),inform('合扇。可看上格瓶花、下格卷叶和中央两排带花。'),call('drive/c01')]
    f['local/open']=[signal('open'),when([idle,'!'+latched],inform('门扇已开。')),when([idle,latched],call('unlock'))]
    f['unlock']=[mot(moving),mot(opening),inform('向穿堂收扇，稍候通行。'),call('drive/o01')]
    # 恢复与重新合门在同一刻触发时，旧帧不能跳回新的一轮。
    cancel=['schedule clear ygate:next/'+d+('%02d'%j) for d in 'co' for j in range(2,17)]
    f['local/reset']=[*angles(90),unlock,*cancel,*[mot(t,False)for t in [latched,moving,opening,closing]],inform('已回到全开位置。')]
    for key,tag in [('c',closing),('o',opening)]:
        for i in range(1,17):
            name=key+('%02d'%i)
            lines=angles(pose[i]if key=='o'else pose[16-i])
            if i<16:
                lines+=['schedule function ygate:next/'+key+('%02d'%(i+1))+' 2t replace']
            else:
                if key=='o':lines+=[unlock,mot(latched,False)]
                lines+=[mot(tag,False),mot(moving,False)]
            f['drive/'+name]=lines
            if i>1:f['next/'+name]=[location+'if entity '+tagged(moving,tag)+' run '+call('drive/'+name)]
    return f
def body(lines):return ('\n'.join(lines)+'\n').encode('utf8')
def digest(p):return hashlib.sha256(p).hexdigest()
def install():
    check()
    assert '/function ymy:scroll' in (home/'ymy/functions/menu.mcfunction').read_text('utf8')
    f=make()
    for key,lines in f.items():
        check()
        path=root/(key+'.mcfunction');path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(body(lines))
    for link,txt in [('menu',say(item('  养雀笼铁花门  ','gold','ygate:visit'),item('看双扇　','gray'),item('开合','aqua','ygate:menu'))),
          ('geo/g0772',say(item('  看东面　','gold','ygate:visit'),item('开合铁花门','aqua','ygate:menu')))]:
        p=home/('ymy/functions/'+link+'.mcfunction')
        before=[x for x in p.read_text('utf8').splitlines()if 'ygate:'not in x]
        p.write_bytes(body(before+[txt]))
    assert len(list(root.rglob('*.mcfunction')))==len(f)
def audit(source=None,prefix=None):
    check()
    f=make()
    if source:z=zipfile.ZipFile(source)
    def read(k):
        path=k+'.mcfunction'
        return z.read(prefix+'/datapacks/three_gardens/data/'+path) if source else (home/path).read_bytes()
    try:
        actual={k:read('ygate/functions/'+k)for k in f}
        for key,b in actual.items():
            assert b==body(f[key])
            for dest in re.findall(r'function ygate:([a-z0-9_/]+)',b.decode('utf8')):assert dest in actual
            for dst in re.findall(r'function ymy:([a-z0-9_/]+)',b.decode('utf8')):assert read('ymy/functions/'+dst)
        for j in ('menu','geo/g0772'):assert b'ygate:visit'in read('ymy/functions/'+j)
        assert all('schedule function ' not in l for k,v in f.items()if not k.startswith('drive/')for l in v)
        assert all('fill 'not in l or l in [unlock,lock]for v in f.values()for l in v)
        assert f['safe'][0].count('if block ')==168 and 'unless entity '+area in f['safe'][0]
        assert not any('force' in l or 'kill ' in l or 'summon 'in l for v in f.values()for l in v)
        assert f['local/reset'][:3]==angles(90)+[unlock]
        assert sorted(s.split(':')[-1] for s in f['local/reset'] if s.startswith('schedule clear'))==sorted(k for k in f if k.startswith('next/'))
        for c,text in [('c',closing),('o',opening)]:
            for i in range(1,17):
                j=c+('%02d'%i)
                batch=f['drive/'+j]
                assert batch[:2]==angles(pose[i]if c=='o'else pose[16-i])
                if i>1:
                    assert tagged(moving,text)in f['next/'+j][0]
                    assert f['drive/'+c+('%02d'%(i-1))][-1]=='schedule function ygate:next/'+j+' 2t replace'
            assert mot(moving,False)==f['drive/'+j][-1]
        proof=dict(functions=len(f),commands=sum(map(len,f.values())),poses=pose,intervalTicks=2,volume=bar,emptyChecks=168,
            sha=digest(b''.join(actual[k]for k in sorted(actual))))
        if source:assert proof==json.loads((work/'play.json').read_text('utf8'))
        (work/('play-zip.json'if source else'play.json')).write_text(dump(proof),'utf8')
        print('PASS Gate commands','zip'if source else'world',proof)
    finally:
        if source:z.close()
if __name__=='__main__':
    if sys.argv[1]=='install':install();audit()
    if sys.argv[1]=='zip':audit(*sys.argv[2:])
