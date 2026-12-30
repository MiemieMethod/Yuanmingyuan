"""按道路原有表面接坡。四邻均限半格，保持已登记的落脚处、已有踏跺、建筑和水面。"""
from pathlib import Path
import json
import numpy as np
from blockstates import NAME,sid
from stage import CACHE
root=Path(__file__).resolve().parent
D=root/'data/relief60'
def guard():
    if (root/'PAUSE').exists():raise InterruptedError()
def apricot():
    line=[(1019,1642),(1026,1642),(1037,1641),(1047,1642),(1061,1642),(1066,1643),(1071,1645),(1074,1647),(1075,1650),(1080,1651),(1082,1653),(1082,1657),(1082,1660),(1083,1660)]
    seq={}
    for (x,z),(a,c) in zip(line,line[1:]):
        n=max(abs(a-x),abs(c-z))
        for i in range(n+1):
            h=round(x+(a-x)*i/n);v=round(z+(c-z)*i/n)
            for j in (-1,0,1):
                dx,dz=(0,j)if abs(a-x)>=abs(c-z)else(j,0)
                u=h+dx;r=v+dz
                if (u,r)in seq and j:continue
                ht=69 if u>=1078 and r<=1655 else 68
                half=(u==1077 or r==1656 and u>=1080)
                seq[u,r]=(ht,j,half)
    return seq

def flagstones(A,low):
    """杏花春馆池北接东桥。在现有坡面过肩，不动树干、不碰水面与建筑。线路、材质为游戏推拟。"""
    changes=[]
    soft={'air','grass','fern','white_tulip','oxeye_daisy','dandelion','blue_orchid'}
    for (x,z),(y,j,half)in apricot().items():
        if x==1083 and z>=1659:
            assert NAME[A[z,y-low,x]]=='polished_andesite'
            continue
        old=NAME[A[z,y-low,x]]
        assert old in ('grass_block','dirt','gravel','coarse_dirt','moss_block'),(x,z,old)
        for i in range(1,4):
            n=NAME[A[z,y+i-low,x]]
            if n!='air':
                assert n in soft or i==1 and half and n=='grass_block',(x,z,i,n)
                if not(i==1 and half):changes.append((x,y+i,z,0))
        pick=(x*47+z*31+x*z*11)%23
        if j:
            top='coarse_dirt' if pick<6 else 'packed_mud'if pick<13 else 'gravel'if pick<18 else 'andesite'
        else:
            top='andesite'if pick<11 else 'stone' if pick<18 else 'polished_andesite'
        if half:top='stone'
        changes.append((x,y,z,sid(top)))
        if half:changes.append((x,y+1,z,sid('andesite_slab')))
    for x,y,z,n in changes:A[z,y-low,x]=n
    return len(changes)

def envelope(u,a,b):
    """沿铺面每条边传播上界，同时约束岔口的所有支路。"""
    for _ in range(40):
        A=u[a];B=u[b];d=A-B
        l=d>1;r=d< -1
        if not np.any(l|r):return u
        np.minimum.at(u,a[l],B[l]+1)
        np.minimum.at(u,b[r],A[r]+1)
    raise ValueError('坡面约束未收敛')
def edges(road,addr):
    width=road.shape[1]
    u=np.zeros(road.size+width,'i4')-1
    u[addr]=np.arange(len(addr))
    sets=[]
    for d in (1,width):
        q=u[addr+d]
        take=q>=0
        if d==1:take&=addr%width!=width-1
        sets.append(np.stack([np.nonzero(take)[0],q[take]]).astype('i4'))
    return np.hstack(sets)
def adapt(A,low,cache=CACHE,report=True):
    guard()
    with np.load(cache/'regrade.npz')as f:
        lanes=f['lanes'];road=lanes>0
        assert not np.any(f['wet'][road])
        grade=f['after'][road].astype('i4')
    with np.load(D/'road-reserve.npz')as f:locked=f['lock'][road]!=0
    z,x=np.nonzero(road);W=road.shape[1]
    loc=z*W+x;lo=grade-low
    assert min(lo)>=1 and max(lo)+4<A.shape[1]
    block=lambda h:A[z,lo+h,x]
    old=block(0);one=block(1);two=block(2);three=block(3)
    leaves=np.array([n.endswith('_leaves')for n in NAME])
    paving={'stone':'stone_slab','smooth_stone':'smooth_stone_slab','andesite':'andesite_slab',
            'polished_andesite':'polished_andesite_slab','stone_bricks':'stone_brick_slab',
            'coarse_dirt':'mud_brick_slab','dirt_path':'mud_brick_slab','packed_mud':'mud_brick_slab','gravel':'andesite_slab'}
    slabs=np.array([sid(paving[n])if n in paving else 0 for n in NAME],dtype='u2')
    step=np.array([n.endswith('_slab')for n in NAME])
    # 已登记的半砖步道实际可立于设计面上下半格，其余按铺面标高。
    original=((grade+1)*2).astype('i2')+step[one].astype('i2')-step[old].astype('i2')
    okay=~locked&(slabs[old]!=0)&((one==0)|leaves[one])&((two==0)|leaves[two])
    hatches=(slabs[old]==0)&~step[old]
    if np.any(hatches):
        i=np.nonzero(hatches)[0][0];raise ValueError(('园路有新构筑',x[i],z[i],NAME[old[i]]))
    a,b=edges(road,loc)
    cap=okay.astype('i2')
    # 花神庙东岸短房南侧的转角。两块尖肩比内弯高两格，削一整格，不填岸也不侵水。
    special=((x==1104)&(z==974))|((x==1105)&(z==973))
    if np.any(special):
        assert np.all(okay[special]) and np.all(grade[special]==68) and np.all(old[special]==sid('smooth_stone'))
        cap[special]=2
    floor=-envelope(-original+cap,a,b)
    roof=envelope(original+cap,a,b)
    bad=np.nonzero(floor>roof)[0]
    if len(bad):raise ValueError(('园路高差须复测',len(bad),[(int(x[i]),int(z[i]))for i in bad[:10]]))
    target=np.maximum(floor,envelope(original.copy(),a,b))
    diff=target-original
    assert np.all(np.abs(diff)<=cap)
    assert np.all(np.abs(target[a]-target[b])<=1)
    assert not np.any(locked&(diff!=0)) and not np.any((diff!=0)&~okay)
    down=diff==-1;up=diff==1;trim=diff==-2
    assert np.all((diff==0)|down|up|trim)
    # 实际坡面每一列须留足 1.8 格净高，升阶靠近低树冠时还需预留半级。
    # 只剪侵入碰撞范围的叶块。树干、屋顶、门墙、吊饰及盖板都不能借此打开。
    peak=target.copy()
    np.maximum.at(peak,b,target[a]);np.maximum.at(peak,a,target[b])
    need3=peak>2*(grade+1)
    c1=leaves[one]&~locked
    c2=leaves[two]&~locked
    c3=leaves[three]&need3&~locked
    assert np.all((one==0)|step[one]|c1)
    assert np.all((two==0)|c2)
    assert np.all(~need3|(three==0)|c3)
    assert np.all(block(-1)[diff!=0]==sid('dirt'))
    for k,cut in enumerate((c1,c2,c3),start=1):A[z[cut],lo[cut]+k,x[cut]]=0
    A[z[trim],lo[trim]-1,x[trim]]=old[trim]
    A[z[trim],lo[trim],x[trim]]=0
    A[z[down],lo[down],x[down]]=slabs[old[down]]
    # 草径遇到上覆石板会自行变土，在升阶处先以夯土补齐实底。
    path=up&(old==sid('dirt_path'))
    A[z[path],lo[path],x[path]]=sid('packed_mud')
    A[z[up],lo[up]+1,x[up]]=slabs[old[up]]
    # 未改铺面中，仅草径和半砖不是设计整面。
    before=original.astype('i4')*16-2*(old==sid('dirt_path'))
    after=target.astype('i4')*16-2*((old==sid('dirt_path'))&(target==original))
    # 草径表面低一分，接半砖时高差达9/16。只在已核过的低端换夯土，脚高从15/16到整格。
    borders=np.nonzero(np.abs(after[a]-after[b])>16)[0]
    heel=np.unique(np.where(after[a[borders]]>after[b[borders]],b[borders],a[borders]))
    approved=json.loads((D/'pathshoe63.json').read_bytes())
    # 宫门东栅折墙和山脚三间横房换位。仅准这一小窗内的土路随坡改级，记录前后坐标。
    real={(int(x[j]),int(grade[j]),int(z[j]))for j in heel}
    known=set(map(tuple,approved))
    record={'old':sorted(known-real),'new':sorted(real-known)}
    (cache/'margin63.json').write_text(json.dumps(record,indent=1),'utf8')
    assert real==known,(len(heel),len(approved),sorted(real^known)[:12])
    assert np.all((old[heel]==sid('dirt_path'))&(diff[heel]==0))
    assert np.all(A[z[heel],lo[heel],x[heel]]==sid('dirt_path'))
    assert np.all(A[z[heel],lo[heel]+1,x[heel]]==0)
    assert int(locked[heel].sum())==9
    A[z[heel],lo[heel],x[heel]]=sid('packed_mud')
    after[heel]+=2
    from westspan63 import checkgrade
    shoulderCount=checkgrade(loc,after,locked)
    assert (np.abs(after[a]-after[b])<=16).all()
    info=dict(road=len(loc),edges=len(a),raised=int(up.sum()),lowered=int(down.sum()),cut=int(trim.sum()),packed=int(path.sum()),
              trees=int((c1|c2|c3).sum()),leaves=int(c1.sum()+c2.sum()+c3.sum()),locked=int(locked.sum()),oldGaps=int(np.count_nonzero(np.abs(before[a]-before[b])>19)),
              oldWorst=int(np.max(np.abs(before[a]-before[b]))),newWorst=int(np.max(np.abs(after[a]-after[b]))),units=32,westShore=shoulderCount,heel=int(len(heel)),heelEdges=int(len(borders)),heelRewalk=int(locked[heel].sum()))
    print('园路坡脚',info,flush=True)
    if report:
        guard()
        np.savez_compressed(cache/'path-grade.npz',address=loc.astype('i4'),before=before.astype('u2'),after=after.astype('u2'),
                            material=old,canopy=(c1.astype('u1')+c2.astype('u1')*2+c3.astype('u1')*4),locked=locked,edges=np.vstack([a,b]))
        (cache/'path-grade.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n','utf8')
    return info
