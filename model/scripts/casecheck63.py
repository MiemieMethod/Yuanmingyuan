"""从 Java 地图和区块中独立复核两座凹楼。批量抽色、按实体坐标复拼，检查路径与视角。"""
from volume import *
from walkshape import Walkable,catalog
from mapitems import palette
import gzip,math,json
from collections import Counter
from PIL import Image

library=CACHE/'tablets'
out=audit/'books'
out.mkdir(exist_ok=True)
shelf=json.loads((library/'四部归架.json').read_text('utf8'))
arch=len(sys.argv)>1
if arch:
    bookzip=zipfile.ZipFile(sys.argv[1])
    raw=lambda p:bookzip.read(sys.argv[2]+'/'+p)
else:raw=lambda p:(folder/p).read_bytes()
V=Volume(4128,60,1488,4336,106,1584,*sys.argv[1:])
# 门向和折角、供桌上的木塔、金塔、银塔。范围包含转梯与两塔间的灯。
for z,mat in [(1527,'stripped_dark_oak_log'),(1532,'gold_block'),(1537,'iron_block')]:
    assert V.block(4150,71,z)=='chiseled_sandstone'
    assert all(V.block(4150,y,z)==mat for y in (72,73))
    assert V.block(4148,75,z)=='chiseled_sandstone'
frames={}
for rz in [2,3]:
    data=raw(f'entities/r.8.{rz}.mca')
    for j in range(1024):
        p=int.from_bytes(data[j*4:j*4+3],'big')*4096
        if not p:continue
        cx=256+j%32;cz=32*rz+j//32
        if not (267<=cx<=269 and 93<=cz<=97):continue
        end=p+int.from_bytes(data[p:p+4],'big')+4
        assert data[p+4]==2
        doc=nbtlib.File.parse(io.BytesIO(zlib.decompress(data[p+5:end])))
        assert tuple(doc['Position'])==(cx,cz)
        for e in doc['Entities']:
            if str(e['id'])!='minecraft:item_frame':continue
            mid=int(e['Item']['tag']['map'])
            if not shelf['first']<=mid<=shelf['last']:continue
            key=tuple(int(e['Tile'+a]) for a in 'XYZ')
            assert key not in frames and key[0]//16==cx and key[2]//16==cz
            assert e['Fixed'] and e['Invisible'] and not e['ItemRotation'] and e['Invulnerable']
            frames[key]=(mid,int(e['Facing']))
assert len(frames)==480,len(frames)
A=Walkable(V.grid,4128,1488,60)
bounds=(4287,1498,4317,1566)
alltiles=[];bins=Counter();faces=Counter();poses=[]
def picture(i):
    tag=nbtlib.File.parse(io.BytesIO(gzip.decompress(raw(f'data/map_{i}.dat'))))['data']
    assert tag['locked'] and not tag['trackingPosition'] and int(tag['scale'])==0
    return np.asarray(tag['colors']).view('u1').reshape(128,128)
def intersects(block,low,a,c,cut):
    # 仅用原版碰撞表内的竖直木板薄片细分整格。其余方块仍按占满整格保守判断。
    if NAME[block]!='dark_oak_trapdoor' or PROP[block].get('open')!='true':return True
    assert len(catalog()[block])==1
    sh=catalog()[block][0]
    assert sh[1]==0 and sh[4]==1 and sorted((sh[3]-sh[0],sh[5]-sh[2]))==[.1875,1.]
    # 以 t 从眼到画面线性插值得截面。求与薄片重叠的六个半区间交集。
    left,right=0.,1.
    for m in range(3):
        for scale,lim in [(c[m]+cut[m]-a[m],low[m]+sh[m]-a[m]),(a[m]-c[m]+cut[m],a[m]-low[m]-sh[m+3])]:
            if scale>0:left=max(left,lim/scale)
            elif scale<0:right=min(right,lim/scale)
            elif lim>0:return False
        if left>right+1e-9:return False
    return True
def readable(p,q):
    # 眼睛至画面五点的保守净空，跳过仅与框相接的实木背板。
    a,b,c=p
    e=np.array([a+.5,b+1.62,c+.5])
    for u in np.linspace(0,1,90):
        key=np.floor(e*(1-u)+q*u).astype(int)
        uid=V.val(*key)
        if uid and intersects(uid,key,e,q,np.zeros(3)):return False
    return True
def unobstructed(v,centre,dx,dz):
    # 对整片书架做保守体素包围检查。沿法线每穿一格，截头锥取前后两面外接矩形。
    a=np.array([v[0]+.5,v[1]+1.62,v[2]+.5])
    normal=0 if dx else 2
    cut=np.array([1.499 if dz else 0.,2.499,1.499 if dx else 0.])
    ts=[0.,1.]
    left,right=sorted((a[normal],centre[normal]))
    for k in range(math.ceil(left),math.ceil(right)):ts.append((k-a[normal])/(centre[normal]-a[normal]))
    ts.sort()
    for s,t in zip(ts,ts[1:]):
        start=a*(1-s)+centre*s;end=a*(1-t)+centre*t
        lo=np.floor(np.minimum(start-cut*s,end-cut*t)+1e-7).astype(int)
        hi=np.ceil(np.maximum(start+cut*s,end+cut*t)-1e-7).astype(int)
        sl=V.cut(*lo,*hi)
        for k,j,i in np.argwhere(sl):
            if intersects(int(sl[k,j,i]),lo+[i,j,k],a,centre,cut):return False
    return True
def locate(x,y,z,dx,dz,yaw):
    centre=np.array([x+.5+.55*dx,y+2.5,z+.5+.55*dz])
    tests=[centre+np.array([dz*u,a,-dx*u])for u in (-1.46,1.46)for a in (-2.46,2.46)]+[centre]
    for offset in (0,-1,1,-2,2,-3,3,-4,4,-5,5):
        for depth in (6,5,7,8,9,4,3):
            v=(x+dx*depth+dz*offset,y,z+dz*depth-dx*offset)
            if not any(a==y and b-y>=2 for a,b in A.at(v[0],v[2])):continue
            if not unobstructed(v,centre,dx,dz) or not all(readable(v,t) for t in tests):continue
            eye=np.array([v[0]+.5,y+1.62,v[2]+.5])
            # 求五点视锥所需的最小竖直视场角，优先保证默认 70 度画面。
            D=centre-eye
            look=round(math.degrees(math.atan2(-D[0],D[2])),2)
            distances=[np.dot((p-eye)[::2],D[::2]/np.linalg.norm(D[::2])) for p in tests]
            angles=[math.degrees(math.atan2(p[1]-eye[1],h))for p,h in zip(tests,distances)]
            fov=max(angles)-min(angles)
            if fov>69:continue
            walk=A.between((4310,70,1532),v,bounds)
            if not walk or not A.reverse(walk):continue
            pitch=round(-(max(angles)+min(angles))*.5,2)
            return [*v,look,pitch],len(walk)-1,round(fov,2)
    raise ValueError((x,y,z,'无遮挡站位缺失'))
pal=palette()
for k,r in enumerate(shelf['images']):
    check()
    x,y,z=r['back'];face=r['front']
    dx,dz,idx,yaw={'west':(-1,0,4,-90),'north':(0,-1,2,0),'south':(0,1,3,180)}[face]
    pieces=[];faces[face]+=15
    for h in range(5):
        stripe=[]
        for j in range(-1,2):
            u=x+j*dz;v=z-j*dx;t=y+4-h
            key=u+dx,t,v+dz
            assert V.block(u,t,v)==('dark_oak_planks' if t==y else 'bookshelf') and not V.val(*key)
            m,s=frames.pop(key)
            assert s==idx and m==r['first']+h*3+j+1
            a=picture(m);stripe.append(a);alltiles.append(a)
        pieces.append(stripe)
    panel=np.block(pieces)
    assert hashlib.sha256(panel.tobytes()).hexdigest()==r['sha256']
    rgb=pal[panel]
    assert np.array_equal(rgb,np.asarray(Image.open(library/'霞蔚楼'/r['file'])))
    # 从回读的签条边线识别各摞几函，单独对照四部合数。
    acc=[]
    for layer in range(4):
        for group in range(4):
            count=0
            for d in range(4):
                a=142+140*layer-d*33;b=14+group*90
                if (panel[a+13,b+25]==205 and (panel[a+13,b+26:b+62]==241).all() and (panel[a+16,b+32:b+59]==9).all()):count+=1
            acc.append(count)
    assert acc==r['positions']and sum(acc)==r['boxes'],(k,acc)
    bins[r['dept']]+=sum(acc)
    pos,steps,fov=locate(x,y,z,dx,dz,yaw)
    poses.append(dict(no=k+1,pose=pos,steps=steps,minFov=fov))
    print(k+1,r['name'],pos,steps,sum(acc),flush=True)
assert len(poses)==32 and not frames and dict(faces)=={'west':360,'north':60,'south':60}
assert bins=={'經':384,'史':640,'子':384,'集':592}
assert hashlib.sha256(np.stack(alltiles).tobytes()).hexdigest()==shelf['sha']
rep=dict(**V.report(),faces=faces,boxes=bins,poses=poses,rays=160,fullPanels=32,first=shelf['first'],last=shelf['last'],shaMaps=shelf['sha'])
if arch:
    bookzip.close()
    assert json.loads((out/'readback.json').read_text('utf-8'))==json.loads(json.dumps(rep))
    (out/'zip.json').write_text(json.dumps(rep,ensure_ascii=False,indent=1),'utf8')
else:(out/'readback.json').write_text(json.dumps(rep,ensure_ascii=False,indent=1),'utf8')
print('PASS books',('zip' if arch else 'world'),V.report(),bins,faces,'32 stands 160 rays 480 frames')
