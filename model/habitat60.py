"""只对两口外缘的原机械斑纹换底，原有深水、墩脚、闸槽与水宽均保持不变。"""
def delta_beds(cx,cz,sid):
    import numpy as np
    from scipy.ndimage import gaussian_filter
    # 含晖夹水原有浅底以砾、泥为多，夹少量砂、素石与土。近闸石粒稍多。
    # 两层场控制细砂带与斑状沉积，零散砾粒独立打散边缘。
    rand=np.random.default_rng(168400+cx*23+cz)
    def lens(a,b):
        v=gaussian_filter(rand.standard_normal((64,80)),(a,b))
        return (v-v.mean())/v.std()
    sediment=.79*lens(1.32,2.65)+.34*lens(2.65,5.2)+.49*rand.standard_normal((64,80))
    alt=lens(1.7,2.1)+.47*rand.standard_normal((64,80))
    rock,clay,gravel,sand,dirt=map(sid,['stone','clay','gravel','sand','dirt'])
    def floor(x,z):
        j=z-cz+32;i=x-cx+40
        assert 0<=j<64 and 0<=i<80 and abs(x-cx)>4
        q=sediment[j,i];r=alt[j,i]
        if q>1.26 or abs(x-cx)<=6 and q>.53:return rock
        if q>.05:return gravel
        if r<-.96:return sand
        if r>1.37:return dirt
        return clay
    return floor

def footings(A,low):
    # 分区檐口、岸石与门角改过以后，预留的退距会吞掉既有路面。仅在已核干地上接续原路。
    from groundscape import D
    from blockstates import NAME,sid
    from collections import Counter
    import json
    log=Counter()
    seen=set()
    for x,y,z,base,plant,old in json.loads((D/'paving60.json').read_text('utf8')):
        assert (x,z) not in seen and 65<y<96
        assert [NAME[b]for b in A[z,y-low:y+2-low,x]]==[base,plant],(x,y,z,base,plant,NAME[A[z,y-low,x]])
        assert base=='grass_block' and plant=='air'
        assert NAME[A[z,65-low,x]]!='water' and NAME[A[z,y+2-low,x]]=='air'
        # 跟随已经实测的脚面，不把半砖埋入新的岸肩。一格宽的低土径取整格夯土。
        mat={'dirt_path':'packed_mud','andesite_slab':'andesite','smooth_stone_slab':'smooth_stone'}.get(old,old)
        assert mat in ('andesite','stone','smooth_stone','polished_andesite','stone_bricks','coarse_dirt','packed_mud','gravel')
        assert NAME[A[z,y-1-low,x]] not in ('air','water')
        A[z,y-low,x]=sid(mat)
        seen.add((x,z))
        log[mat]+=1
    return len(seen),dict(log)

def prune(A,low):
    from blockstates import NAME,AIR
    # 两千余步的旧段中只有下列二十处叶底悬在格心两格处。保留枝干和道路以外的树冠。
    edits=[]
    for x,y,z,w,kind in [(58,75,2278,2278,'spruce'),(58,73,1951,1955,'spruce'),
                       (57,73,1275,1276,'flowering_azalea'),(51,72,212,215,'spruce'),
                       (51,74,156,163,'spruce')]:
        for p in range(z,w+1):
            v=NAME[A[p,y-low,x]]
            if v=='air':continue
            if v!=kind+'_leaves':raise ValueError(('低枝位置已变',x,y,p,v,kind))
            assert all(NAME[A[p,j-low,x]]in('air','grass','fern','cave_air')for j in (y-2,y-1))
            edits.append((x,y,p))
    for x,y,z in edits:A[z,y-low,x]=AIR
    return len(edits)
