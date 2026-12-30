"""从实际交付的区块中读回三角毯、狮座、双狮和月台，附上一路脚位。"""
from lionsave import *
from walkshape import Walkable
def rd(x):return json.loads(x.read_text('utf8'))
def pavement(v):
    x0,y0,z0,X,Y,Z=v.bounds
    w=Walkable(v.grid,x0,z0,y0)
    lines=[]
    for z in range(z0,Z):
        line=''
        for x in range(x0,X):
            def block(y):return v.block(x,y,z)
            a=block(68);b=block(69);c=block(70);d=block(71);e=block(72);f=block(73)
            if d=='barrier':j='L'
            elif z>=2685 and z<=2693 and min(abs(x-1280),abs(x-1312))<=2 and c!='air':j='s'
            elif any(t.endswith('_stairs') for t in (a,b,c,d)):j='t'
            elif any(t.endswith(('log','wood')) for t in (e,f)):j='c'
            elif any(t.endswith(('fence','wall','bars')) for t in (d,e,f)):j='r'
            elif e not in ('air','light') or f not in ('air','light'):j='w'
            elif any(abs(q-71)<.01 for q,top in w.at(x,z)):j='p'
            elif a=='polished_diorite':j='d'
            elif a=='polished_andesite':j='a'
            elif a in ('andesite','smooth_stone','stone_bricks','stone','gravel'):j='g'
            else:j='o'
            line+=j
        lines.append(line)
    assert Counter(''.join(lines))['L']==18
    return dict(x=x0,z=z0,lines=lines,w=X-x0,h=Z-z0)
def run(src,prefix=''):
    check()
    g=rd(model);assert g==assemble()
    if src=='test':
        assert CACHE.name=='stage470'
        v=Volume.__new__(Volume);v.bounds=g['bounds']
        x,y,z,X,Y,Z=v.bounds
        a=load_region(2,5,CACHE/'lettergrid')
        v.grid=a[z%512:Z%512,y-LOW:Y-LOW,x%512:X%512]
        entities={ident(i):make(i,row,g)for i,row in enumerate(g['rows'])}
        details={'sha':'test'}
    else:
        assert rd(work/'playzip.json')==rd(work/'program.json')
        info=rd(work/'world.json');assert info==rd(work/'zip.json')
        v=Volume(*g['bounds'],src,prefix)
        assert v.sha==info['blocks']['sha256']
        with zipfile.ZipFile(src)as z:
            data=z.read(prefix+'/entities/r.2.5.mca')
        details=proof(data,g,True);assert details==info['detail']
        _,entities=read(data,5)
    assert len(entities)==7355
    buf=[];loss=0
    for i,(anchor,layer,m,p,d,q)in enumerate(g['rows']):
        e=entities[ident(i)]
        assert list(e['Pos'])==g['anchors'][anchor] and str(e['block_state']['Name'])=='minecraft:'+palette[m][0]
        tr=e['transformation']
        pos,h,rot=[np.array(tr[k],dtype=float)for k in ('translation','scale','left_rotation')]
        loss=max(loss,float(np.max(np.abs(ship.corner(pos,h,rot)-ship.corner(p,d,q)))))
        half=h*.5;center=pos+Rotation.from_quat(rot).apply(half)
        buf.append([anchor,layer,m,*tidy(center),*tidy(half),*tidy(rot)])
    assert loss<2.e-6
    compact={k:g[k]for k in ('anchors','groups','colors','features')}
    doc=dict(**compact,plan=pavement(v),rows=buf,fit=rd(work/'fit.json'),sha=details['sha'],checked=len(buf)*8,error=loss)
    save(work/'shape.json',doc)
    print('PASS gate lions geometry',len(buf),doc['checked'],loss,details['sha'])
if __name__=='__main__':run(*sys.argv[1:])
