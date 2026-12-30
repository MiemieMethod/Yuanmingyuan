"""逐条件拆读游戏包的开关。条件不全时应只发一条消息，演示中失去观众或水景即断开。"""
from screencmd import *
def check_file(src,prefix):
    check()
    z=zipfile.ZipFile(src)
    def read(k):
        return z.read(prefix+'/'+dataroot+'yscreen/functions/'+k+'.mcfunction').decode('utf8').splitlines()
    data=json.loads((work/'programzip.json').read_text('utf-8-sig'))
    controls=list(rows())
    assert len(controls)==17 and len(set(s for l,p,s,r in controls))==17
    watch=[];marks=[];probe=[]
    for label,p,sel,live in controls:
        watch+=['positioned '+field(p)+' if loaded ~ ~ ~ ','if entity '+sel[:-1]+',limit=1] ']
    near='execute if dimension minecraft:overworld '+where+'if entity '+me+' '
    clear=read('clear')
    assert clear==['schedule clear '+tick(i)for i in range(1,steps)]
    totals={'ng':0,'go':0,'stop':0}
    for op in ['play','dry','wet','stop']:
        f=read(op)
        assert f[0].startswith('execute unless dimension minecraft:overworld run tellraw @s ')
        assert f[1].startswith(near.replace('if entity','unless entity')+'run tellraw @s ')
        guards=watch if op!='stop'else []
        assert len(f)==len(guards)+3
        for i,g in enumerate(guards):
            pattern=near+''.join(guards[:i])+g.replace('if ','unless ')+'run tellraw @s '
            assert f[2+i].startswith(pattern),(op,i)
            assert controls[i//2][0] in f[2+i]
            totals['ng']+=1
        assert f[-1]==near+''.join(guards)+'run function '+domain+'do/'+op
        body=read('do/'+op)
        assert body[0]=='function '+domain+'clear'
        styles=[s for s in body if 'data merge' in s]
        assert len(styles)==len(guards)//2
        for i,s in enumerate(styles):
            _,p,sel,live=controls[i]
            setting='{view_range:'+str(0. if op=='dry' else live)+'f}'
            assert s=='execute positioned '+field(p)+' as '+sel+' unless data entity @s '+setting+' run data merge entity @s '+setting
        assert (('function '+tick(0))in body)==(op=='play')
        totals['go'if guards else'stop']+=1
    parts=[]
    for i in range(steps):
        timer=read('t%03d'%i);cmd=read('p%03d'%i)
        expected='execute in minecraft:overworld '+where+'if entity '+viewer+' '+''.join(watch)+'run function '+domain+'p%03d'%i
        assert timer==[expected]
        if i<steps-1:assert cmd.pop()=='schedule function '+tick(i+1)+' '+str(period)+'t replace'
        assert all(s.startswith('particle minecraft:')and s.endswith(' force '+viewer)for s in cmd)
        parts.append(len(cmd))
    assert sum(parts)==data['counts']['particle']
    rows5=[]
    for name,i,j in zip(['鹿犬池','七级水帘','东塔','西塔','四处齐开'],[0,35,70,90,110],[35,70,90,110,150]):
        rows5.append(dict(name=name,start=i/5,end=j/5,frames=j-i,lines=sum(parts[i:j])))
    report=dict(checks=totals,groups=len(controls),timers=len(clear),peak=max(parts),program=rows5,functions=data['functions'],stamp=data['hash'])
    save(work/'control.json',report)
    print('PASS Screen control',report)
if __name__=='__main__':check_file(*sys.argv[1:])
