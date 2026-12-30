"""按本轮 Anvil 取可见格包围盒。供离线查看器逐件立体复核，既不加载第三方库也不联网。"""
from mazepath import *
from rotunda import origin,blocks,template,ship
import numpy as np,view,struct,base64
from blockstates import NAME,PROP
def pack():
    check()
    v=Volume(3429,62,314,3572,107,575)
    assert v.sha==get(work/'graph.json')['volume']['sha256']
    g=v.grid
    pal,boxes=view.geometry(np.unique(g))
    boxesBy=defaultdict(list)
    for i,*line in boxes:boxesBy[int(i)].append(line)
    # 只排除完全封闭的内块。树冠及玻璃保留为实色示意。
    clear=np.asarray([name in ('air','cave_air','void_air','barrier','light','structure_void')for name in NAME])[g]
    special=np.array([int(k)in boxesBy or NAME[k].endswith('wall')for k in range(len(NAME))])
    holes=clear|special[g]
    margin=np.zeros_like(clear)
    for axis in range(3):
        for k in (-1,1):margin|=np.roll(holes,k,axis)
    show=~clear & (margin|holes)
    show[:,0:2,:]=False
    format=struct.Struct('<3h3H4h4B')
    assert format.size==24
    out=bytearray()
    seen=Counter()
    def block(center,half,q,col,style):
        a,b,c=center
        row=format.pack(round((a-3500)*128),round((b-69)*128),round((c-448)*128),*[max(1,round(h*4096))for h in half],
             *[round(v*32000)for v in q],*[round(v)for v in col],style)
        out.extend(row)
    # 使用 HIDE 碰撞面描述，保留半砖、踏步、柱、栏杆、树与花板。粗细颜色走同一张调色表。
    for dz,dy,dx in np.argwhere(show):
        n=g[dz,dy,dx]
        name=NAME[n]
        flags=int(pal[n,3])
        opt=1 if flags&8 else 2 if flags&16 else 3 if flags&4 else 4 if flags&1 else 5 if flags&128 else 0
        x,y,z=dx+3429,dy+62,dz+314
        target=[x,y,z]
        for line in boxesBy.get(int(n),[(0,0,0,1,1,1)]):
            a,b=np.asarray(line).reshape((2,3))
            if any(b<=a):continue
            block(target+(a+b)*.5,(b-a)*.5,[0,0,0,1],pal[n,:3],opt)
            seen[name]+=1
    rough=len(out)//24
    for j,m,p,s,q in template()['geometry']:
        center=np.array(origin)+p+ship.matrix(q)@(np.array(s)*.5)
        block(center,np.array(s)*.5,q,bytes.fromhex(blocks[m][1]),7)
    block((3500.5,71.5,486.048),(2.5,1.5,.006),[0,0,0,1],(250,246,221),8)
    assert len(out)==24*(rough+1086+1)
    (work/'room.bin').write_bytes(out)
    info=dict(rough=rough,pieces=1086,sheet=1,count=len(out)//24,bytes=len(out),digest=digest(out),
        bounds=v.bounds,blocks=len(seen),source=v.sha)
    dump(work/'room.json',info)
    print('PASS 3D export',info)
if __name__=='__main__':pack()
