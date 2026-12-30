"""绿油门东口接旧山径。studyK，原门院和夹道收毕后、adjust 前调用。"""
# Z1839..1841。西端续门前石面，东端收土。11126 与明春门阶侧半级同态。
# 每一列由北向南。原草面同高换材，仅 X3427、3434 在旧脚面上各加三块下半板。
_TOP=((6,6,6),(6,6,6),(6,6,6),(6,6,6),(118,6,118),(11,118,6542),
      (6542,118,11),(118,6,11),(6,6,6),(6,6,6),(118,11,118),(11,118,6542))
PATCH=tuple((x,69 if 3428<=x<=3433 else 68,z,9,v)
            for x,strip in enumerate(_TOP,3425) for z,v in enumerate(strip,1839))+tuple(
            (x,69,z,0,11126) for x in (3427,3434) for z in range(1839,1842))

def apply(A,low,ox=0,oz=0):
    """A[z-oz,y-low,x-ox]。校原岸、石铺、足下和头空，异版或半写时整组拒写。"""
    if not (0<=3424-ox<3437-ox<A.shape[2] and 0<=1839-oz<1841-oz<A.shape[0] and 0<=66-low<73-low<A.shape[1]):
        raise ValueError('R160 窗口未含完整山口')
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    for z in range(1839,1842):
        for x in range(3424,3438):
            crest=3428<=x<=3433
            bed=(1,10,10) if crest else (10,10)
            if tuple(get(x,y,z) for y in range(66,68+crest))!=bed or any(get(x,y,z) for y in range(69+(3427<=x<=3434),74)):
                raise ValueError(('R160 坡口或上空有变',x,z))
        if get(3424,68,z)!=6 or get(3437,68,z)!=(118 if z==1839 else 12372):
            raise ValueError(('R160 旧路端有变',z))
    state=tuple(get(x,y,z) for x,y,z,b,v in PATCH)
    if state==tuple(p[4] for p in PATCH):return 0
    if state!=tuple(p[3] for p in PATCH):raise ValueError('R160 旧草面有变，请核版')
    for x,y,z,b,v in PATCH:A[z-oz,y-low,x-ox]=v
    return len(PATCH)
