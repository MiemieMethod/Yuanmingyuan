"""Hydraulic and landing checks against the combined gardens."""
from walk import *
import cv2,math,collections
from hydro import water_mask
from scipy.ndimage import label
from voxel import P
def plane(A,y):
    return A[:,y-LOW,:]
def slice_diag(folder,windows):
    for x0,z0,x1,z1 in windows:
        a=region_box(x0,z0,x1,z1,folder)
        print(x0,z0,'surface: ~ water, . earth, X wall, s dressed stone, = bridge')
        for i,r in enumerate(a):
            row=''
            for j in range(x1-x0):
                q=r[:,j]
                n=NAME[q[68-LOW]]
                cap=NAME[q[77-LOW]]
                wet=q[65-LOW]==WATER
                c=('X' if cap in ('stone_bricks','polished_deepslate_slab') else '=' if any(s in n for s in ('wood','planks','stairs','log'))else 's'if n not in ('air','grass_block','coarse_dirt','gravel','clay','moss_block','dirt','rooted_dirt','stone','dirt_path','sand') else '.')
                row+='~' if wet and c=='.' else c.lower() if wet else c.upper()
            print(f'{z0+i:04} '+row)
def components(A):
    water=plane(A,65)==WATER
    n,lbl,stats,ctrs=cv2.connectedComponentsWithStats(water.astype('u1'),connectivity=4)
    waterlist=[]
    for x,z in [(2670,1780),(5109,799),(2450,2550),(3462,3405),(3399,852),(805,1750),(3744,1603)]:
        i=lbl[z,x]
        waterlist.append([x,z,int(i),int(stats[i,4])if i else 0])
    print('Y=65 water',water.sum(),'groups',n-1,'biggest',sorted(stats[1:,4].tolist(),reverse=True)[:10],'local IDs',waterlist)
    del lbl
    view=~water[1140:1410,2520:2890]
    n,lbl,stats,_=cv2.connectedComponentsWithStats(view.astype('u1'),connectivity=4)
    print('三岛',[(int(lbl[z-1140,x-2520]),int(stats[lbl[z-1140,x-2520],4]))for x,z in [(2640,1232),(2708,1296),(2800,1312)]])
    return water
def leaks(A):
    # Report only cells with a source fluid that could fall or enter an unoccupied neighbor.
    wet=np.array([n=='water' or attr.get('waterlogged')=='true' for n,attr in zip(NAME,PROP)],bool)
    passable=(PASS & ~mask(lambda n:n.endswith(('_sign','_banner')) or n in {'ladder','light'})) | PLANT
    passable[wet]=False
    passable[sid('lily_pad')]=False
    hits=[];individual=[]
    for y in range(55,130):
        if (y-55)%8==0:check()
        a=A[:,y-LOW,:]
        if not np.any(a):continue
        sources=wet[a]
        if not sources.any():continue
        q=passable[a]
        bad_side=q.copy()
        bad_side.fill(False)
        bad_side[1:]|=q[:-1];bad_side[:-1]|=q[1:]
        bad_side[:,1:]|=q[:,:-1];bad_side[:,:-1]|=q[:,1:]
        bad_floor=passable[plane(A,y-1)]
        unsafe=sources&(bad_side|bad_floor)
        if unsafe.any():
            z,x=np.nonzero(unsafe)
            for u,v in zip(x,z):
                individual.append([int(u),int(y),int(v),string(int(a[v,u]),True),bool(bad_floor[v,u])])
            hits.append([y,len(z),int((bad_floor & sources).sum())])
    print('leaks',hits,individual[:10])
    return individual
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='slice':
        slice_diag(CACHE/'grid',[(5091,787,5113,810),(3449,3392,3479,3415),(3392,841,3406,867)])
    else:
        q=read_grid()
        components(q)
        spots=leaks(q)
        jsonout(CACHE/'waterchecks.json',spots)
