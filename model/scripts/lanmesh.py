"""取交付区块作兰亭剖视。浮杯的位移和四元数直接从 mcfunction 的 NBT 解出。"""
from laneyes import *
from volume import Volume
from collections import defaultdict,Counter
import view,struct,zipfile,nbtlib
def pull(f):return json.loads((work/(f+'.json')).read_text('utf8'))
def make(src=None,tag=None):
    check()
    params=pull('anim')
    facts=pull('play'if pilot else'playzip')
    binary=(work/'poses.bin').read_bytes()
    assert sha(binary)==facts['geometry']['positions']
    assert len(binary)==len(params['parts'])*len(params['rows'])*7*4
    assert len(params['parts'])==63 and len(params['rows'])==247
    poses=np.frombuffer(binary,'<f4').reshape(247,63,7)
    if pilot:g=grid()
    else:
        v=Volume(*bounds,src,tag)
        g=v.grid
        assert json.loads(json.dumps(v.report(),allow_nan=False))==facts['region']
    data=bytearray();materials48=Counter()
    # 观测的是地表至屋脊，保留槽底及下游短段。裁去区域边缘无关的林木和路面。
    low,high=65,88
    x0,z0=1711,1273
    x1,z1=1742,1316
    pal,boxes=view.geometry(np.unique(g))
    geo=defaultdict(list)
    for sid,*row in boxes:geo[int(sid)].append(row)
    avoid={'air','cave_air','structure_void','void_air','light','barrier'}
    def flags(k,x,y,z):
        n=NAME[k];v=int(pal[k,3])
        if k==WATER:return 1 if y==69 and (x,z)in wet else 2
        if (x,z)in board and y==70:return 3
        if x in range(1723,1726)and z==1293 and y in range(71,75):return 4
        if v&4:return 5
        if v&64:return 6
        if v&128:return 7
        if v&16:return 8
        if v&8:return 9
        if n in ('smooth_stone','polished_andesite','andesite','stone','diorite'):return 10
        return 11
    wet=set(map(tuple,params['wet']));board=set(map(tuple,params['boards']))
    solid=np.array([q not in avoid and q!='water'for q in NAME])[g]
    valid=np.array([q not in avoid for q in NAME])[g]
    fmt=struct.Struct('<3h3H4B')
    for dz,dy,dx in np.argwhere(valid):
        x=int(X+dx);y=int(Y+dy);z=int(Z+dz)
        if x<x0 or x>=x1 or z<z0 or z>=z1 or y<low or y>=high:continue
        k=g[dz,dy,dx];n=NAME[k];kind=flags(k,x,y,z)
        if y<68 and n in ('dirt','stone','deepslate','gravel','tuff','grass_block')and x0<x<x1-1 and z0<z<z1-1 and y>low:
            if solid[dz,dy+1,dx]and all(solid[dz+v,dy,dx+u]for u,v in [(1,0),(-1,0),(0,1),(0,-1)]):continue
        col=[round(c)for c in pal[k,:3]]
        shape=geo.get(k,[(0,0,0,1,1,1)])
        if kind in (1,2):shape=[[0,0,0,1,8/9,1]]
        if kind==3:shape=[[0,0,0,1,3/16,1]]
        for row in shape:
            a,b=np.array(row).reshape(2,3)
            if np.any(a>=b):continue
            center=[x,y,z]+(a+b)*.5-origin
            data.extend(fmt.pack(*(int(round(s*1024))for s in center),*(int(round(s*4096))for s in b-a),*col,kind))
            materials48[kind]+=1
    assert len(data)==sum(materials48.values())*16 and materials48[1]==155 and materials48[3]==5 and materials48[4]==12
    assert np.max(np.linalg.norm(poses[:,:,:3],axis=2))<24
    (work/'site.bin').write_bytes(data)
    # 正北在图上方。逐格核对五枚跨槽木板和源格，不按书图另描替代。
    facts=dict(boxes=sum(materials48.values()),keys=materials48,upper=high,lower=low,
          extent=[x0,z0,x1,z1],origin=origin.tolist(),sha=sha(data),motion=sha(binary))
    save(work/'mesh.json',facts)
    print('PASS Lanting mesh',facts['boxes'],len(params['parts']),len(params['rows']),facts['sha'])
if __name__=='__main__':make(*sys.argv[1:])
