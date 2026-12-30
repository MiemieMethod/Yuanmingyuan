"""斜门与夹道。压缩包内逐件回读，地坪、弧道及树篱读实际方块碰撞形状。"""
from baroquesave import *
from walkshape import catalog
import numpy as np
from scipy.spatial.transform import Rotation
def get(f):return json.loads(f.read_text('utf8'))
def abc(b):return hashlib.sha256(b).hexdigest()
origin=V([OX+.5,69.,696.5])
extra=[['grass_block','7c9450'],['spruce_leaves','365344'],['spruce_log','61503d'],['dirt','8b7351'],['smooth_stone','bab9ae'],['cobblestone','827c71'],['polished_andesite','9b9a92'],['andesite','979285'],['smooth_quartz_slab','e8e5db'],['polished_diorite_slab','b6b6ae'],['cut_sandstone_slab','d5c295']]
shades=palette+extra+[['spruce_fence','61503d']]
def fence_boxes(state):
    # 碰撞用的篱高一格半。近景中单列细干，横木按四个连接属性逐边绘制。
    from blockstates import PROP
    connected=PROP[state]
    a,b=6/16,10/16
    lo,hi=7/16,9/16
    boxes=[(a,0,a,b,1,b)]
    for y in (6/16,12/16):
        for key,box in zip(('north','east','south','west'),((lo,0,hi,a),(b,lo,1,hi),(lo,b,hi,1),(0,lo,a,hi))):
            assert connected[key] in ('true','false'),(key,connected)
            if connected[key]=='true':
                x,z,X,Z=box
                boxes.append((x,y,z,X,y+3/16,Z))
    return boxes
def emit(d,v,entities):
    pack=struct.Struct('<10f4Bf')
    raw=bytearray()
    counts=Counter();parts=Counter();meta=[]
    peak=0;packed=0;n=len(d['rows'])
    def put(c,h,q,g,b,m):
        rgb=list(bytes.fromhex(shades[m][1]))
        raw.extend(pack.pack(*c,*h,*q,*rgb,g,float(b)))
        counts[g]+=1;parts[b]+=1
        meta.append([len(meta),b,g,m,*c,*h,*q])
    for i,(j,k,m,p,size,q)in enumerate(d['rows']):
        e=entities[ident(i)]
        assert list(e['Pos'])==d['anchors'][j]and str(e['block_state']['Name'])=='minecraft:'+palette[m][0]
        assert str(e['Tags'][2])==NS+'_part'+str(k)and abs(float(e['view_range'])-ranges[j])<.000001
        record=e['transformation']
        x,h,quat=[np.array(record[c],float)for c in ('translation','scale','left_rotation')]
        ref=V(e['Pos'])-origin;corners=ship.corner(x,h,quat)+ref
        peak=max(peak,float(abs(corners-(ship.corner(p,size,q)+ref)).max()))
        A=Rotation.from_quat(quat).as_matrix()
        c=B.T@(x+ref+A@(h*.5));R=B.T@A
        put(c,h*.5,Rotation.from_matrix(R).as_quat(),k,j,m)
        r=pack.unpack_from(raw,len(raw)-pack.size)
        z=V(r[:3]);half=V(r[3:6]);angle=V(r[6:10])
        lo=z-Rotation.from_quat(angle).as_matrix()@half
        packed=max(packed,float(abs(ship.corner(lo,half*2,angle)@B.T-corners).max()))
    assert max(packed,peak)<.000006 and len(meta)==9862
    import voxel
    from zones.baroque57 import works
    a=voxel.B();works(a)
    from zones.europe import gs_inner_gates,gs_verges
    # 弧阶前的石肩与门后短径跟随总装 viewing_path 的第二道工序。
    gs_inner_gates(a)
    # 与观水法总装取同一中心和朝向。只叠加门侧的石缝与短干，不把水法其他构件重复取入。
    from types import SimpleNamespace
    before=dict(a.blocks)
    gs_verges(SimpleNamespace(get=lambda u,y,v:a.get(4204-u,y,696-v),
                              col=lambda u,y,v,t,value:a.fill(4204-u,y,696-v,4204-u,t,696-v,value),
                              set=lambda u,y,v,value:a.set(4204-u,y,696-v,value)))
    changes=Counter((y,NAME[sid(value)]) for (x,y,z),value in a.blocks.items() if before.get((x,y,z))!=value)
    print('观水法弧路校准',changes,flush=True)
    assert sum(changes.values())==224 and changes[74,'spruce_fence']==20
    assert sum(changes[y,'dirt'] for y in (69,70,71))==58
    assert sum(changes[y,'grass_block'] for y in (70,71,72))==38
    skip=set(footprint());visible={};source=Counter()
    # 省略临近水法的独立模型；本图以两座前门、两段夹道和南墙两门为限。
    for (x,y,z),value in sorted(a.blocks.items()):
        if not 665<=z<718 or abs(x-OX)>60 or y<68 or (x,y,z)in skip or not sid(value)or NAME[sid(value)]=='air':continue
        actual=v.val(x,y,z)
        assert NAME[actual]==NAME[sid(value)],(x,y,z,NAME[actual],value)
        visible[x,y,z]=actual
    for (x,y,z),actual in visible.items():
        name=NAME[actual]
        if y<80 and all((x+i,y+j,z+k)in visible and not NAME[visible[x+i,y+j,z+k]].endswith(('_slab','_leaves','_fence'))for i,j,k in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]):continue
        key=4+(0 if x>=OX else 1)
        if name in ('spruce_leaves','spruce_log','spruce_fence'):layer=23
        elif z>=708 and y>71:layer=24
        elif name in ('grass_block','dirt','smooth_sandstone'):layer=25
        elif y==68:layer=22
        else:layer=21
        mid=next(i for i,r in enumerate(shades)if r[0]==name)
        parts0=fence_boxes(actual) if name=='spruce_fence' else catalog()[actual]
        assert len(parts0)==1 or name=='spruce_fence',(x,y,z,name,parts0)
        source[name]+=len(parts0)
        for box in parts0:
            x0,y0,z0,x1,y1,z1=box
            q=V([x+x0,y+y0,z+z0]);u=V([x+x1,y+y1,z+z1])
            put(B.T@((q+u)*.5-origin),(u-q)*.5,[0,0,0,1],layer,key,mid)
    assert len(raw)==48*len(meta) and sum(source.values())==len(meta)-9862
    assert len(counts)==26 and len(parts)==6
    assert source['spruce_fence']>=20 and (source['spruce_fence']-20)%2==0
    print('篱脚细干和横木',source['spruce_fence'],flush=True)
    (work/'arch.bin').write_bytes(raw)
    return dict(n=len(meta),origin=origin.tolist(),sha=abc(raw),groups=[counts[i]for i in range(26)],
               parts=[parts[i]for i in range(6)],step=dict(source),maxCorner=peak,maxTransfer=packed),meta
def build(src,prefix):
    check();d=get(model);assert d==assemble()
    info=get(work/'world.json')
    v=Volume(*d['bounds'],src,prefix)
    assert v.sha==info['blocks']['sha256']
    with zipfile.ZipFile(src)as z:data=z.read(prefix+'/entities/'+vol(1))
    details=proof(data,d,True);assert details==info['detail']
    _,entities=read(data,1)
    mesh,coords=emit(d,v,entities)
    coords=np.asarray(coords,dtype='d')
    assert np.array_equal(coords[:,0],np.arange(mesh['n']))
    np.save(work/'readback.npy',coords,allow_pickle=False)
    out=dict(mesh=mesh,units=groups+['台阶与平台','弧形石路','树篱与短干','南墙','护坡'],parts=labels+['东侧地面','西侧地面'],sha=details['sha'],checked=len(entities)*8,
        raw=abc((work/'readback.npy').read_bytes()),source=abc(data),error=mesh['maxTransfer'])
    save(work/'mesh.json',out)
    print('PASS Baroque mesh',out['checked'],out['error'],mesh['n'],mesh['parts'])
if __name__=='__main__':build(*sys.argv[1:])
