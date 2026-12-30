"""交付包原位回读。实体角点与原版方块分存，南北池各有一套局部坐标。"""
from fountainsave import *
from fountaincmd import bounds as walkbox
from collections import defaultdict
import view,base64
def get(f):return json.loads(f.read_text('utf8'))
def abc(t):return hashlib.sha256(t).hexdigest()
def make_scene(src,prefix):
    check()
    g=get(model);assert g==assemble()
    info=get(work/'world.json')
    v=Volume(*g['bounds'],src,prefix)
    assert v.sha==info['blocks']['sha256']
    with zipfile.ZipFile(src)as z:
        data=z.read(prefix+'/entities/r.6.1.mca')
    details=proof(data,g,True);assert details==info['detail']
    _,entities=read(data,1)
    assert len(entities)==len(g['rows'])==9213
    code=struct.Struct('<10f4Bf')
    blocks=[bytearray(),bytearray()]
    qty=[Counter(),Counter()]
    mesh=[];peak=0
    def record(side,p,h,q,tint,group,progress):
        assert min(h)>0 and 0<=progress<=1 and group<=28 and len(q)==4
        kind=210+group if group in (9,10,19,20,21) else group
        blocks[side].extend(code.pack(*p,*h,*q,*tint,kind,float(progress)))
        qty[side][group]+=1
    for i,(anchor,layer,m,p,d,q)in enumerate(g['rows']):
        e=entities[ident(i)]
        assert list(e['Pos'])==g['anchors'][anchor] and str(e['block_state']['Name'])=='minecraft:'+palette[m][0]
        transform=e['transformation']
        pos,h,quat=[np.array(transform[k],dtype=float)for k in ('translation','scale','left_rotation')]
        peak=max(peak,float(np.max(np.abs(ship.corner(pos,h,quat)-ship.corner(p,d,q)))))
        half=h*.5;rot=Rotation.from_quat(quat).as_matrix()
        center=pos+rot@half+V(anchors[anchor])-V(anchors[anchor//2*2])
        phase=0.
        radius=np.linalg.norm(center[[0,2]])
        y=center[1]
        if layer==9:phase=np.clip((y-1.67)/21.83,0,1)
        if layer==10:phase=np.clip(radius/(13.6 if center[0]<0 else 11.7),0,1)
        if layer==19:phase=np.clip((radius-1.257),0,1)
        if layer==20:phase=np.clip((radius-.63)/1.104,0,1)
        if layer==21:phase=np.clip((radius-.047)/.421,0,1)
        record(anchor//2,center,half,quat,list(bytes.fromhex(palette[m][1])),layer,phase)
        mesh.append([anchor,layer,m,*center,*half,*quat])
    assert peak<.000012
    # 北池外的四组望柱落在铺地上。铺地在独立看件内隐藏，地表可在场景相册查询。
    pal,boxes=view.geometry(np.unique(v.grid));geo=defaultdict(list)
    for i,*row in boxes:geo[int(i)].append(row)
    for k in [0,1]:
        center=V(anchors[k*2])
        cells=([ (x,68,z)for x in range(3500,3503)for z in range(768,772)]if k==0 else
            [(x,y,z)for x in range(3495,3506)for z in range(643,654)for y in range(69,72)])
        for x,y,z in cells:
            i=v.val(x,y,z);name=NAME[i]
            if name in ('air','barrier','cave_air'):continue
            tone=[round(f)for f in pal[i,:3]]
            pieces=geo.get(i,[(0,0,0,1,1,1)])
            group=27 if name in ('prismarine_bricks','waxed_weathered_cut_copper','sea_lantern')else 26
            if name=='water':
                group=28;pieces=[[0,0,0,1,8/9,1]];tone=[93,161,159]
            for piece in pieces:
                a,b=np.reshape(piece,(2,3))
                where=V([x,y,z])-center+(a+b)/2
                record(k,where,(b-a)/2,[0,0,0,1],tone,group,0.)
    assert qty[0][26]==12 and qty[1][28]==60
    np.save(work/'readback.npy',np.array(mesh,float),allow_pickle=False)
    formats={}
    for j,key in enumerate(['south','north']):
        s=blocks[j]
        assert len(s)==sum(qty[j].values())*48
        formats[key]=dict(n=len(s)//48,counts=dict(qty[j]),digest=abc(s),data=base64.b64encode(s).decode('ascii'))
    data=dict(mesh=formats,labels=g['groups']+['池石','池底','水面'],streams=g['streams'],features=g['features'],
        origins=[anchors[0],anchors[2]],sha=details['sha'],checked=len(entities)*8,error=peak,raw=abc((work/'readback.npy').read_bytes()))
    save(work/'scene.json',data)
    print('PASS Xieqiqu scene',len(entities),[row['n']for row in formats.values()],data['checked'],peak,details['sha'])
if __name__=='__main__':make_scene(*sys.argv[1:])
