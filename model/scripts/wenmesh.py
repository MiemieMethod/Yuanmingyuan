"""从交付压缩包读取书架、书案、铜器、抽函动作和室内方块，转作离线查阅。"""
from wensave import *
from walkshape import Walkable
import re
def rd(x):return json.loads(x.read_text('utf8'))
def localfloor(v):
    x0,y0,z0,X,Y,Z=v.bounds
    w=Walkable(v.grid,x0,z0,y0)
    plans=[]
    for ix,y in enumerate(levels):
        cells=[]
        for z in range(731,761):
            line=''
            for x in range(1452,1502):
                low=v.block(x,y-1,z);body=v.block(x,y,z);up=v.block(x,y+1,z)
                air=('air','light','cave_air')
                if body.endswith('_stairs')or up.endswith('_stairs')or low.endswith('_stairs'):kind='t'
                elif low in air and body in air and up in air:kind='o'
                elif body=='barrier':kind='d'
                elif body.endswith(('log','wood')):kind='c'
                elif 'glass'in up or 'trapdoor'in up:kind='g'
                elif body.endswith(('wall','fence')):kind='r'
                elif up not in air and not up.endswith(('button','carpet','lantern','torch','sign')):kind='w'
                elif any(abs(t-y)<1e-6 for t,cap in w.at(x,z)):kind='p'
                elif body not in air:kind='b'
                else:kind='v'
                line+=kind
            assert len(line)==50
            cells.append(line)
        assert len(cells)==30
        plans.append(cells)
    fit=rd(wdir/'fit.json')
    for t in fit['trips']:
        for x,y,z in t['trace']:
            assert plans[levels.index(y)][z-731][x-1452]in 'ptgcr',(t['no'],x,y,z,plans[levels.index(y)][z-731][x-1452])
    return plans
def convert(g,entities,fetch):
    frame=[];delta={};loss=0;hits=0
    for s in g['seats']:
        for phase,folder_ in enumerate(('extend','retract')):
            lines=fetch(folder_+'/%03d'%s['no'])
            assert len(lines)==26
            for i,cmd in zip(s['pull'],lines):
                token=cmd.split(' ',4)
                assert token[:4]==['data','merge','entity',str(ident(i))]
                tr=nb.parse_nbt(token[4])['transformation']
                b,a,m,p,h,q=g['rows'][i]
                pos=np.array(p)
                if phase==0:pos[0]+=s['face']*advance
                t,H,Q=[np.array(tr[k],dtype='f')for k in ('translation','scale','left_rotation')]
                err=float(np.max(np.abs(ship.corner(t,H,Q)-ship.corner(pos,h,q))))
                loss=max(loss,err);hits+=8
                assert err<2.e-6
                if phase==0:
                    delta[i]=round(float(t[0]-entities[ident(i)]['transformation']['translation'][0]),7)
                    assert abs(delta[i]-s['face']*advance)<1.e-6
    assert len(delta)==2678 and hits==42848
    for i,(anchor,layer,m,p,h,q)in enumerate(g['rows']):
        e=entities[ident(i)];tr=e['transformation']
        assert list(e['Pos'])==g['anchors'][anchor] and str(e['block_state']['Name'])=='minecraft:'+palette[m][0]
        center,half,rot=[np.array(tr[k],dtype=float)for k in ('translation','scale','left_rotation')]
        half*=.5;center+=Rotation.from_quat(rot).apply(half)
        frame.append([anchor,layer,m,*tidy(center),*tidy(half),*tidy(rot),delta.get(i,0.)])
    return frame,hits,loss
def run(src,prefix=''):
    check()
    g=rd(model);assert g==assemble()
    if src=='test':
        assert CACHE.name=='stage460'
        a=load_region(2,1,CACHE/'lettergrid')
        v=Volume.__new__(Volume);v.bounds=g['bounds']
        x,y,z,X,Y,Z=v.bounds
        v.grid=a[z%512:Z%512,y-LOW:Y-LOW,x%512:X%512]
        entities={ident(i):make(i,row,g)for i,row in enumerate(g['rows'])}
        root=wdir/'datapacks/three_gardens/data/ywen/functions'
        rows,hits,loss=convert(g,entities,lambda path:(root/(path+'.mcfunction')).read_text('utf8').splitlines())
        details={'sha':'test'}
    else:
        assert rd(wdir/'program.json')==rd(wdir/'playzip.json')
        info=rd(wdir/'world.json');assert info==rd(wdir/'zip.json')
        v=Volume(*g['bounds'],src,prefix)
        assert v.sha==info['blocks']['sha256']
        with zipfile.ZipFile(src)as z:
            rawdata=z.read(prefix+'/entities/r.2.1.mca')
            from marsh import check_lotus_pass
            rawdata=check_lotus_pass(rawdata)
            details=proof(rawdata,g,True);assert details==info['detail']
            _,entities=read(rawdata,1)
            root=prefix+'/datapacks/three_gardens/data/ywen/functions/'
            rows,hits,loss=convert(g,entities,lambda path:z.read(root+path+'.mcfunction').decode('utf8').splitlines())
    plans=localfloor(v)
    compact={k:g[k]for k in ('anchors','groups','colors','tables','tabletop','ornament','seats')}
    doc=dict(**compact,plans=plans,rows=rows,fit=rd(wdir/'fit.json'),sha=details['sha'],checked=hits,error=loss)
    save(wdir/'shape.json',doc)
    print('PASS Wen mesh',len(rows),hits,len(plans),loss,details['sha'])
if __name__=='__main__':run(*sys.argv[1:])
