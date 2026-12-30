"""祠南的大小两洲分开。只接大洲东侧两层土唇，依然留水，不加桩桥。"""
from blockstates import NAME,string,sid
def apply(A,low,x0=0,z0=0):
    ks=[(2843,66,358,'grass_block','andesite'),
        (2841,67,358,'grass_block','coarse_dirt'),
        (2841,67,359,'grass_block','coarse_dirt'),
        (2843,67,358,'air','andesite_slab'),
        (2843,67,359,'air','mossy_cobblestone_slab'),
        (2841,68,358,'grass','stone_slab'),
        (2841,68,359,'air','andesite_slab'),
        (2842,68,358,'air','grass')]
    done=[]
    for x,y,z,was,now in ks:
        c=A[z-z0,:,x-x0]
        assert c[y-low]==sid(was) and NAME[c[65-low]]!='water',(x,y,z,string(c[y-low]))
        done.append([x,y,z,string(c[y-low]),string(sid(now))])
    for x,y,z,was,now in done:A[z-z0,y-low,x-x0]=sid(now)
    return done
