"""R159 如园南墙外北汊石盖西脚。studyK，接 foot61 与 song153 之后。"""
# X、Z、新铺编号。仅原岸 Y68 草面。靠石盖两列续踏，西端随原土路。
PATCH=((4968,2218,11),(4971,2218,11),(4972,2218,118),
       (4973,2218,11),(4974,2218,6542),(4975,2218,6),(4976,2218,6),
       (4973,2219,11),(4975,2219,6),(4976,2219,6))
def apply(A,low,ox=0,oz=0):
    """A 为 Z、Y-low、X。全组检查后方写入，返回实改格数。"""
    if not (0<=4966-ox<4983-ox<A.shape[2] and 0<=2215-oz<2220-oz<A.shape[0] and 0<=65-low<76-low<A.shape[1]):
        raise ValueError('R159 窗口未含完整西接及定位点')
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    for x,y,z,s in ((4966,68,2219,6542),(4977,68,2218,7),(4977,68,2219,7),
                    (4979,68,2218,6),(4983,68,2219,6),(4979,74,2215,9230),
                    (4979,65,2215,80),(4979,65,2219,80),(4976,65,2220,80)):
        if get(x,y,z)!=s:raise ValueError(('R159 岸脚、墙或水口已变',x,y,z))
    old=[]
    for x,z,v in PATCH:
        c=tuple(get(x,y,z)for y in range(65,72))
        if c[:3]!=(10,10,10) or c[3] not in (9,v) or any(c[4:]):
            raise ValueError(('R159 请复核西接',x,z,c))
        if c[3]==9:old.append((x,z,v))
    if old and len(old)!=len(PATCH):raise ValueError('R159 西接已有局部改动，交汇合')
    for x,z,v in old:A[z-oz,68-low,x-ox]=v
    return len(old)
