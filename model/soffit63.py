"""西北山方亭补檩椽托角，横河南岸撤下旧树截冠后游离的两片叶。"""
from blockstates import sid,NAME
from collections import Counter
def design():
    # 木望板压在原瓦下，随四角升起。檐口、瓦面和穿台沟一律不动。
    work={}
    for dz in range(-4,5):
        for dx in range(-4,5):
            x=122+dx;z=198+dz;d=max(abs(dx),abs(dz))
            a=min(abs(dx),abs(dz));h=88-d+int(a>=4)
            arm='x' if abs(dx)>=abs(dz)else'z'
            support='dark_oak_log[axis='+arm+']'if a in (0,d)else 'spruce_planks'
            if not d:support='stripped_dark_oak_log'
            work[x,h-1,z]=support
            if d==3:
                work[x,83,z]='dark_oak_log[axis='+('z'if abs(dx)==d else'x')+']'
            if d==4 and a==4:work[x,83,z]='dark_prismarine'
    work[122,86,198]='stripped_dark_oak_log'
    return work
def apply(A,low,ox=0,oz=0,book=None):
    def num(x,y,z):return int(A[z-oz,y-low,x-ox])
    detail=design()
    assert len(detail)==110
    moves=[]
    for (x,y,z),kind in detail.items():
        old=num(x,y,z)
        assert not old or NAME[old].endswith('_leaves'),(x,y,z,NAME[old])
        moves.append([x,y,z,old,sid(kind)])
    for y in (67,68):
        old=num(3862,y,3727)
        assert NAME[old]=='oak_leaves'
        for i,k in [(0,1),(0,-1),(1,0),(-1,0)]:assert not num(3862+i,y,3727+k)
        moves.append([3862,y,3727,old,0])
    assert not num(3862,66,3727)and not num(3862,69,3727)
    for x,y,z,old,new in moves:A[z-oz,y-low,x-ox]=new
    if book is not None:book.extend(moves)
    return dict(work=len(detail),original=Counter(NAME[t[3]]for t in moves))
if __name__=='__main__':
    from grounds import *
    from scipy.ndimage import label
    class Regions:
        def __init__(self):
            self.b=box(115,191,129,205,'trial73/buffer');self.leaf=box(3858,3724,3865,3730,'trial73/buffer')
        def logical(self,p):
            z,y,x=p
            return (self.b,(z-191,y,x-115))if z<250 else(self.leaf,(z-3724,y,x-3858))
        def __getitem__(self,p):
            g,k=self.logical(p);return g[k]
        def __setitem__(self,p,v):
            g,k=self.logical(p);g[k]=v
    boxset=Regions();b=boxset.b;before=b.copy();book=[]
    print(apply(boxset,48,book=book))
    forms={'deepslate_tile_stairs','dark_oak_log','dark_oak_slab','spruce_planks','deepslate_tiles','stripped_dark_oak_log','deepslate_tile_slab','dark_prismarine','chiseled_stone_bricks','spruce_trapdoor','deepslate_tile_wall'}
    wood=np.array([v in forms for v in NAME])
    for a in (before,b):
        field=wood[a[2:-2,77-48:90-48,2:-2]]
        regions,num=label(field)
        print(num,Counter(regions.ravel()).most_common(15))
    assert num==1 and np.count_nonzero(field)==359
    (I/'roof63-planned.json').write_text(json.dumps(book,separators=(',',':')),'utf8')
    print('PASS')
