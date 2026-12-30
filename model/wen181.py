"""汇芳书院东池分水冈。样036-1和样1203定山水分界，起伏及石步推拟。"""

# Z、西水边、东水边、分水脊、顶层 Y。两端收回原山，东北留原东汊。
RIBS = (
    (419,876,892,884,69), (423,872,901,885,70),
    (428,876,898,886,71), (435,874,896,886,73),
    (442,877,895,884,71), (447,879,896,887,70),
    (453,876,895,884,72), (460,877,894,887,73),
    (465,880,894,889,71), (470,885,895,891,69),
    (475,887,898,893,70), (480,889,904,898,71),
    (486,890,912,902,73), (492,895,916,904,72),
    (496,901,918,911,71), (500,903,921,914,70),
    (504,908,924,916,69), (508,911,923,916,68),
    (512,912,921,917,67), (515,913,919,917,67),
)


def ridge():
    from math import sin, cos
    rows={}
    for p,q in zip(RIBS,RIBS[1:]):
        for z in range(p[0],q[0]+1):
            lo,hi,mid,top=[a+(b-a)*(z-p[0])/(q[0]-p[0]) for a,b in zip(p[1:],q[1:])]
            for x in range(round(lo),round(hi)+1):
                edge=min(x-round(lo),round(hi)-x)
                side=(mid-lo if x<=mid else hi-mid)
                pct=max(0,1-abs(x-mid)/side)
                swell=.37*sin(.68*x+.24*z)+.27*cos(.77*z-.37*x)
                y=66+round((top-66)*pct**.86+swell)
                y=min(round(top)+1,66+edge,max(66,y))
                if z>=501 and x>=919:y=min(y,67)
                if z>=505 and x>=920:y=66
                rows[x,z]=int(y)
    return rows


def plan(at):
    # 此处只填旧合片多出的水，未改原水位。滩底每进一格最多升一层。
    from collections import deque
    land=ridge()
    out={}
    def set_if(x,y,z,new,ok):
        val=at(x,y,z)
        if val!=new:
            if val not in ok:raise ValueError(('wen181',x,y,z,val,new))
            out[x,y,z]=new
    rock=('tuff','andesite','stone')
    turf=('grass_block','moss_block','gravel','coarse_dirt')
    def kind(x,z):
        return (x*21+z*57+x*z*5+x*x*7+z*z*13)%97
    for (x,z),h in land.items():
        if at(x,65,z)=='water':
            for y in range(65,55,-1):
                if at(x,y,z)!='water':break
                set_if(x,y,z,'dirt' if y>=64 else 'stone',('water',))
        else:
            if z>=505:continue
            if 424<=z<=504:raise ValueError(('wen181 ridge',x,z))
            if at(x,h+1,z) not in ('air','grass','fern'):continue
        k=kind(x,z)
        peak=((x-886)**2+(z-436)**2<17 or (x-883)**2+(z-458)**2<21 or
              (x-900)**2+(z-486)**2<23 or (x-912)**2+(z-498)**2<12)
        for y in range(66,h+1):
            orig=at(x,y,z)
            if orig not in ('dirt','grass','fern','air',*turf,'stone','andesite','tuff'):
                raise ValueError(('wen181 hard',x,y,z,orig))
            if orig!='air' and (y==h or orig in rock) and orig not in ('grass','fern'):continue
            m='dirt'
            if h==66 or peak or (h==67 and k<45):
                m=rock[(k+y)%3] if peak or k<49 else ('gravel','moss_block','coarse_dirt')[k%3]
            elif y==h:
                m='grass_block' if k>22 else ('moss_block','coarse_dirt','grass_block')[k%3]
            if y<h and m in ('moss_block','coarse_dirt'):m='dirt'
            set_if(x,y,z,m,('dirt','grass','air','fern',*turf,'stone','andesite','tuff'))
        if h>=68 and not peak and k in (8,55,61,77,90,92) and at(x,h+1,z)=='air':
            set_if(x,h+1,z,'fern' if k<60 else 'grass',('air',))
    dist=dict.fromkeys(land,0)
    q=deque(land)
    while q:
        x,z=q.popleft()
        if dist[x,z]>=7:continue
        for pt in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if pt in dist or at(pt[0],65,pt[1])!='water':continue
            dist[pt]=dist[x,z]+1
            q.append(pt)
    for (x,z),d in dist.items():
        if not d:continue
        depth=max(1,d-1)
        top=65-depth
        for y in range(top,54,-1):
            if at(x,y,z)!='water':break
            kind0=kind(x,z)
            m=('gravel','clay','dirt','stone','gravel','sand','clay')[kind0%7] if y==top else 'dirt'
            set_if(x,y,z,m,('water',))
    # 只在疏脊上露石半级。山背不设墙、栏或通长甬道。
    for x,y,z in ((884,70,423),(884,71,429),(884,72,431),(884,72,440),
                  (884,71,443),(890,70,458),(890,70,470),(893,70,477),
                  (895,71,479),(910,71,497),(913,70,500),(916,69,507),
                  (916,68,509),(916,67,512),(916,67,513),(916,68,515)):
        under=out.get((x,y-1,z),at(x,y-1,z))
        if under in turf:
            out[x,y-1,z]=rock[(x+z)%3]
        out[x,y,z]=('andesite_slab','mossy_cobblestone_slab','stone_slab')[(x+z)%3]

    # 水洞西脚。原 X854 在 Z565/566 间骤落九层。顺岸收住，水中悬石保留。
    for x,z,h in ((854,566,72),(853,567,71),(852,567,72),(851,567,70),
                  (854,567,69),(854,568,68),(853,568,68),(852,568,68),
                  (851,568,69),(853,569,66),(852,569,67),(851,569,67),
                  (850,569,67),(851,570,67),(851,571,66),(851,572,66)):
        for y in range(65,h+1):
            set_if(x,y,z,rock[(kind(x,z)+y//2)%3],('dirt','air',*turf))
    # 点路从山背退下南坡。借已在的半石做踏步，只接原有整级。
    for x,y,z in ((840,71,564),(841,70,566),(842,69,566),(843,69,566)):
        set_if(x,y,z,'andesite' if x%2 else 'tuff',('air',))
    for x in (842,843,844):
        set_if(x,68,566,'stone',('grass_block',))
    set_if(845,67,569,'tuff',('grass_block',))
    for x,y,z in ((842,70,566),(844,69,566),(845,68,569),(851,67,571)):
        set_if(x,y,z,'andesite_slab',('air',))
    return out

def sig(A,low,ox,oz):
    # 只锁计入本次局部调整的两段。含周边一圈水床、未动的树和旧石级。
    from hashlib import sha256
    h=sha256()
    for x,z,u,v,y,r in ((865,412,931,522,55,75),(838,563,855,573,64,74)):
        if x<ox or z<oz or u>=ox+A.shape[2] or v>=oz+A.shape[0] or y<low or r>=low+A.shape[1]:
            raise ValueError('wen181 bounds')
        h.update(A[z-oz:v-oz+1,y-low:r-low+1,x-ox:u-ox+1].astype('<u2',copy=False).tobytes())
    return h.hexdigest()

def receipt(rows):
    from hashlib import sha256
    return sha256(repr(sorted(rows)).encode('utf8')).hexdigest()


def apply(A,low,ox=0,oz=0,book=None):
    from blockstates import NAME, sid, string
    if sig(A,low,ox,oz)=='671c0ef78640a9acf4727fa530411f99b2931a5ba77ab860749e5d95b5ce6d11':
        return 0
    def idx(x,y,z):
        return z-oz,y-low,x-ox
    raw=plan(lambda x,y,z:NAME[int(A[idx(x,y,z)])])
    rows=[(x,y,z,int(A[idx(x,y,z)]),int(sid(kind))) for (x,y,z),kind in raw.items()]
    # 只按实际改格的完整状态核对，窗口内其他批次不相交的修改不影响首次落地。
    checksum=receipt([(x,y,z,string(i),string(j))for x,y,z,i,j in rows])
    if checksum!='d0d795c4c3039db98b073cb32459287e90a55283ff95d5f77b1107e5600d2bdc':
        raise ValueError(('问津分水冈或西石脚需与原格复核',len(rows),checksum))
    for x,y,z,i,j in rows:
        A[idx(x,y,z)]=j
        if book is not None:
            book.append([x,y,z,j])
    return len(rows)
