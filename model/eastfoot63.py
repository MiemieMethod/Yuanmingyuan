"""绮春园东栅折墙以东，横房西边上坡和东边土路交会。"""
from blockstates import sid,NAME
def apply(A,low,ox=0,oz=0):
    def state(x,y,z):return NAME[int(A[z-oz,y-low,x-ox])]
    n=0
    for z in range(3313,3317):
        assert state(3986,69,z)=='packed_mud' and state(3989,68,z)in ('gravel','coarse_dirt')
        assert state(3990,69,z)in ('andesite_slab','mud_brick_slab')
        for x in (3987,3988):
            assert state(x,68,z)=='grass_block'and state(x,69,z)=='air',(x,z)
            A[z-oz,68-low,x-ox]=sid('coarse_dirt'if z in (3313,3316)else 'dirt')
            A[z-oz,69-low,x-ox]=sid(('packed_mud'if x==3987 else 'andesite_slab')if z in (3314,3315)else ('mud_brick_slab'if x==3987 else 'air'))
            n+=1+(x==3987 or z in (3314,3315))
    return n
