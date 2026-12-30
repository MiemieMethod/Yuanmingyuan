"""从 Java 原包回读鹿犬池。每只兽的定位、旋转、相位和底盘分别导出。"""
from huntsave import *
from blockstates import NAME
from zones.europe import _DASHUI_N,_DASHUI_S,_DASHUI_A,_DASHUI_B
import view,base64
def get(f):return json.loads(f.read_text('utf8'))
def abc(t):return hashlib.sha256(t).hexdigest()
def phases(g):
    # 喷柱按生成顺序分段，各束附水花。覆核每条主线与对应喷口、落点相接。
    mask=[]
    for s in g['streams']:
        j=15 if s['group']==15 else (16+5*int(s['side']==17)+s['seq'])
        n=s['n']
        for t in range(n):
            mask.append((s,j,(t+.5)/n,True))
            if t%3==1:mask.append((s,j,(t+.5)/n,False))
        mask.extend([(s,j,1.,False)]*(18 if j==15 else 7))
    assert len(mask)==904
    return iter(mask)
def make_scene(src,prefix):
    check()
    g=get(model);assert g==assemble()
    info=get(work/'world.json')
    v=Volume(*g['bounds'],src,prefix)
    assert v.sha==info['blocks']['sha256']
    with zipfile.ZipFile(src)as z:
        data=z.read(prefix+'/entities/'+vol(1))
    details=proof(data,g,True);assert details==info['detail']
    _,entities=read(data,1)
    assert len(entities)==len(g['rows'])==8298
    code=struct.Struct('<10f4Bf')
    blocks=bytearray();qty=Counter();mesh=[];peak=0
    water=phases(g)
    def record(p,h,q,tint,group,progress=0.):
        assert min(h)>0 and 0<=progress<=1 and group<=29 and len(q)==4
        kind=210+group if 15<=group<=25 else group
        blocks.extend(code.pack(*p,*h,*q,*tint,kind,float(progress)))
        qty[group]+=1
    groupsize=defaultdict(list)
    for i,(anchor,layer,m,p,d,q)in enumerate(g['rows']):
        e=entities[ident(i)]
        assert list(e['Pos'])==g['anchors'][anchor] and str(e['block_state']['Name'])=='minecraft:'+palette[m][0]
        transform=e['transformation']
        pos,h,quat=[np.array(transform[k],dtype=float)for k in ('translation','scale','left_rotation')]
        corners=ship.corner(pos,h,quat)
        peak=max(peak,float(np.max(np.abs(corners-ship.corner(p,d,q)))))
        half=h*.5;rot=Rotation.from_quat(quat).as_matrix()
        center=pos+rot@half+V(anchors[anchor])-D
        phase=0.;group=anchor
        if anchor>=15:
            stream,group,phase,head=next(water)
            assert anchor==stream['side']
            if head:
                a,b=V(stream['start']),V(stream['end'])
                expect=a+(b-a)*phase+Y*stream['power']*(phase*(1-phase)-.25/stream['n']**2)
                assert np.linalg.norm(center+D-expect)<.00002
        record(center,half,quat,list(bytes.fromhex(palette[m][1])),group,phase)
        groupsize[group].append(corners.reshape((-1,3))+V(anchors[anchor])-D)
        mesh.append([anchor,layer,m,*center,*half,*quat])
    assert peak<.000012 and next(water,None)==None and len(qty)==26
    limits=[]
    for i in range(26):
        a=np.vstack(groupsize[i])
        limits.append([tidy(a.min(axis=0)),tidy(a.max(axis=0))])
    # 提取与地样相接的石岸及水面。七道瀑布、背龛、侧塔不截断后冒充完整建筑。
    pal,boxes=view.geometry(np.unique(v.grid));geo=defaultdict(list)
    for i,*row in boxes:geo[int(i)].append(row)
    keep={}
    for dx in range(-42,43):
        a=abs(dx);x=4204+dx
        for dz in range(_DASHUI_N[a],_DASHUI_S[a]+1):
            z=626+dz
            waterbed=a<=40 and _DASHUI_A[a]<=dz<=_DASHUI_B[a]
            for y in range(67,71):
                b=v.block(x,y,z)
                if b in ('air','cave_air','barrier'):continue
                if b=='water' and y!=68:continue
                if waterbed and y>68 and b not in ['stone','andesite','andesite_slab','polished_diorite','polished_diorite_slab']:continue
                if y==70 and 'slab' not in b:continue
                keep[x,y,z]=28 if b=='water' else 27 if waterbed else 26
    # 两件盘尾石鱼立于墙根，特留承台在水池外。
    for k in (-1,1):
        for x in (4204+k*34,4204+k*35):
            for z in range(609,612):
                for y in (68,69):keep[x,y,z]=29
    grid=[]
    for (x,y,z),group in sorted(keep.items()):
        i=v.val(x,y,z);name=NAME[i]
        assert name not in ('air','barrier','cave_air')
        tone=[round(f)for f in pal[i,:3]]
        pieces=geo.get(i,[(0,0,0,1,1,1)])
        if name=='water':
            pieces=[[0,0,0,1,8/9,1]];tone=[93,161,159];grid.append([x-4204,z-626])
        for piece in pieces:
            a,b=np.reshape(piece,(2,3))
            where=V([x,y,z])-D+(a+b)/2
            record(where,(b-a)/2,[0,0,0,1],tone,group)
    assert qty[28]==len(grid)==1855 and qty[29]>=24
    assert len(blocks)==sum(qty.values())*48
    np.save(work/'readback.npy',np.array(mesh,float),allow_pickle=False)
    fmt=dict(n=len(blocks)//48,counts=dict(qty),digest=abc(blocks),data=base64.b64encode(blocks).decode('ascii'))
    data=dict(mesh=dict(pool=fmt),labels=labels,streams=g['streams'],features=g['features'],origin=tidy(D),
        anchors=g['anchors'],limits=limits,water=grid,sha=details['sha'],checked=len(entities)*8,error=peak,
        raw=abc((work/'readback.npy').read_bytes()))
    save(work/'scene.json',data)
    print('PASS Dashuifa scene',len(entities),fmt['n'],len(grid),data['checked'],peak,details['sha'])
if __name__=='__main__':make_scene(*sys.argv[1:])
