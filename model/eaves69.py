"""檐下梁柱细部。就现场网格核定柱头、檐桁、挑头、屋盖和净空，不动既有构件。"""
from pathlib import Path
import hashlib,json
import numpy as np
import blockstates as bs

ROOT=Path(bs.__file__).resolve().parent
def _guard(check):
    if any((p/'PAUSE').exists()for p in (ROOT,ROOT.parent,Path('.'))):
        raise InterruptedError('PAUSE')
    if check is not None:check()

def _test(pred):
    return np.array([bool(pred(n,p or {}))for n,p in zip(bs.NAME,bs.PROP)])

# 立柱和梁枋按纹向辨别，整柱最少两格，柱头须由另一材料收束。
STOCK=_test(lambda n,p:n.endswith(('_log','_wood','_hyphae')) or n in
          ('crimson_stem','warped_stem','stripped_warped_stem','stripped_crimson_stem',
           'stripped_bamboo_block','bamboo_block'))
POST=(STOCK&_test(lambda n,p:p.get('axis')=='y'))|bs.mask(lambda n:n in (
       'red_terracotta','red_concrete','red_nether_bricks','brown_terracotta'))
BAR=STOCK&~POST
BOARD=bs.mask(lambda n:n.endswith('_planks'))
PAINT=bs.mask(lambda n:n in ('cyan_terracotta','dark_prismarine','prismarine_bricks',
                 'blue_terracotta','green_terracotta','light_blue_terracotta','chiseled_sandstone',
                 'stripped_warped_hyphae','cyan_concrete','prismarine','blue_concrete'))
HEAD=(BAR|BOARD|PAINT|POST)&bs.SOLID
RADIUS=4
DH=np.arange(-5,8,dtype='i4')
D=np.arange(-RADIUS,RADIUS+1,dtype='i4')

def _collect(A,low,check):
    pts=[]
    height=A.shape[1]
    for z0 in range(0,A.shape[0],512):
        for x0 in range(0,A.shape[2],512):
            _guard(check)
            B=A[z0:z0+512,:,x0:x0+512]
            # 逐片先筛立柱再取邻格，避免全图展开。
            start=max(5,71-low)
            v=B[:,start-1:height-8]
            z,y,x=np.nonzero((v!=0)&(v==B[:,start-2:height-9])&(v!=B[:,start:height-7]))
            y+=start
            p=B[z,y-1,x]
            c=B[z,y,x]
            ok=COLUMNS[p]&HEAD[c]&(x+x0>=RADIUS)&(x+x0<A.shape[2]-RADIUS)&(
                 z+z0>=RADIUS)&(z+z0<A.shape[0]-RADIUS)
            pts.append(np.column_stack((x[ok]+x0,y[ok]+low,z[ok]+z0)).astype('i4'))
    return np.vstack(pts) if pts else np.empty((0,3),'i4')

def _gather(A,low,pts):
    x,y,z=pts.T
    return A[(z[:,None]+D)[:,:,None,None],(y[:,None]-low+DH)[:,None,:,None],
             (x[:,None]+D)[:,None,None,:]]

# 只承认现有木构和有屋面证据的外檐。木柱与横梁以现场材质和纹向判别。
COLUMNS=POST&bs.mask(lambda n:n in ('red_terracotta','red_concrete','mangrove_log',
           'stripped_mangrove_log','stripped_spruce_log','stripped_oak_log','stripped_warped_stem',
           'stripped_dark_oak_log','stripped_dark_oak_wood','stripped_mangrove_wood','stripped_spruce_wood',
           'stripped_birch_log','stripped_jungle_log','stripped_acacia_log','dark_oak_log','spruce_log'))
BEAM=BAR|BOARD|PAINT
AXIS=[_test(lambda n,p:p.get('axis')==i)&BAR for i in ('x','z')]
TILES=bs.mask(lambda n:n in ('deepslate_tiles','deepslate_bricks','polished_deepslate',
         'dark_prismarine','prismarine_bricks','cut_sandstone','smooth_sandstone','warped_planks',
         'polished_blackstone_bricks','polished_blackstone') or
          any(n==a+b for a in ('deepslate_tile','deepslate_brick','polished_deepslate',
              'dark_prismarine','prismarine_brick','cut_sandstone','smooth_sandstone',
              'warped','polished_blackstone_brick','polished_blackstone') for b in ('_slab','_stairs')))
TILES&=_test(lambda n,p:p.get('waterlogged')!='true' and p.get('half')!='top')
TOPSTEP=bs.STAIR&_test(lambda n,p:p.get('half')=='top' and p.get('shape')=='straight')
FACING=('west','east','north','south')
FACE=np.array([FACING.index(p.get('facing')) if p and p.get('facing') in FACING else -1 for p in bs.PROP],'i1')
DIR=((-1,0),(1,0),(0,-1),(0,1))
def _palettes(post,cap):
    # 柱色、栱身、薄托。素木用原木色，青绿设色只附在已有彩画的斗口。
    wood=np.full(len(post),'dark_oak',dtype='U20')
    wood[bs.mask(lambda n:n.startswith('stripped_spruce') or n=='spruce_log')[post]]='spruce'
    wood[bs.mask(lambda n:n=='stripped_oak_log')[post]]='oak'
    wood[bs.mask(lambda n:n in ('red_terracotta','stripped_mangrove_log','mangrove_log'))[post]]='mangrove'
    wood[post==bs.sid('stripped_warped_stem')]='spruce'
    painted=PAINT[cap]
    body=np.where(painted,'dark_prismarine',wood)
    body[cap==bs.sid('chiseled_sandstone')]='warped'
    tail=np.where(painted,'warped',wood)
    # 暗红柱上已有青料时，外挑仍取原深木色。
    end=np.where(painted,np.where(wood=='spruce','spruce','dark_oak'),wood)
    def states(mat,step):
        kinds,ix=np.unique(mat,return_inverse=True)
        if not step:return np.array([bs.sid(m+'_slab[type=top]')for m in kinds],dtype='u2')[ix]
        return np.array([[bs.sid(m+'_stairs[facing='+f+',half=top]')for f in FACING] for m in kinds],dtype='u2')[ix]
    trap=np.array([[bs.sid(m+'_trapdoor[facing='+f+',half=top,open=false]')for f in FACING]
          for m in ('dark_oak','spruce','mangrove')],dtype='u2')
    plates=trap[np.where(wood=='spruce',1,np.where(wood=='mangrove',2,0))]
    return states(body,True),states(tail,False),states(end,True),states(end,False),plates

class Field:
    def __init__(self,P,B):
        self.B=B
        self.x,self.y,self.z=P.T
        self.p=P
        self.n=len(P)
        self.post=self.at(0,-1,0)
        self.cap=self.at(0,0,0)
        self.ready=COLUMNS[self.post]&HEAD[self.cap]
        # 每个投影取檐上临空的最上一层，排除内部色枋与室内吊顶。
        seats=TILES[B[:,:,6:12,:]]&(B[:,:,7:13,:]==0)
        self.height=np.max(seats*np.arange(1,7,dtype='i1')[None,None,:,None],axis=2)
        self.body,self.tail,self.end,self.tip,self.plate=_palettes(self.post,self.cap)
    def at(self,x,y,z):
        return self.B[:,4+z,5+y,4+x]
    def plane(self,d):
        # d 指向院外。u 沿立面按世界正向，v 由柱轴向檐外。
        dx,dz=DIR[d]
        ux,uz=abs(dz),abs(dx)
        def off(u,v):return u*ux+v*dx,u*uz+v*dz
        def cell(u,y,v):
            x,z=off(u,v)
            return self.at(x,y,z)
        def roof(u,v):
            x,z=off(u,v)
            return self.height[:,z+4,x+4]
        def face(v):
            return np.array([roof(u,v)>0 for u in (-1,0,1)],'i1').sum(axis=0)
        # 柱上与柱外要有同一片瓦，排除仅出现彩梁的室内位置。
        primary=np.zeros(self.n,bool)
        for v in (-1,0,1,2):
            for h in (1,2,3,4,5,6,7):
                primary|=(TILES&~BEAM)[cell(0,h,v)]
        sky=np.zeros(self.n,bool)
        for v in (3,4):
            sky|=np.logical_and.reduce([(cell(0,h,v)==0)|bs.LEAVES[cell(0,h,v)]for h in (4,5,6,7)])
        # 重檐上层可能遮住柱顶。同色外坡明确外降且宽及三排的深檐，须另有整列实梁。
        deep=(face(1)>=2)&(face(2)>=2)&(face(3)>=2)&(roof(0,1)>=4)&(
                  roof(0,4)<roof(0,1))&PAINT[self.cap]&BAR[cell(0,1,0)]&(
                  cell(0,1,3)==0)&(cell(0,0,3)==0)
        outer=(face(1)>=2)&(roof(0,1)>0)
        beyond=(face(3)<=1)|(face(4)==0)
        interior=(face(0)>=2)&((face(-1)>=2)|(face(-2)>=2))
        openair=((cell(0,0,2)==0)&(cell(0,-1,2)==0))|((cell(0,0,3)==0)&(cell(0,-1,3)==0))
        framed=(BAR[self.cap]|BOARD[self.cap]|PAINT[self.cap])&self.ready
        normal=interior&outer&beyond&sky
        overhang=outer&sky&(face(2)>=2)&(face(3)>=2)&(roof(0,1)>roof(0,3))&(
                  (face(-1)>=2)|(face(-2)>=2))&BEAM[self.cap]
        qualify=framed&primary&openair&(normal|deep|overhang)
        # 立面两向都有檐枋且至少一向是延续的顺纹梁或成排彩画，剔除孤柱和墙顶。
        def run(y,v=0):
            l,r=cell(-1,y,v),cell(1,y,v)
            li,ri=cell(-2,y,v),cell(2,y,v)
            return (BEAM[l]&BEAM[r]&BEAM[li]&BEAM[ri]&
              (AXIS[int(uz)][l]|AXIS[int(uz)][r]|((l==r)&(PAINT[l]|BOARD[l]))))
        a=run(0)
        b=run(1)
        c=run(2)
        cross=BAR[cell(0,0,-1)]|BAR[cell(0,1,-1)]|BAR[cell(0,2,-1)]|BAR[self.cap]|BAR[cell(0,1,0)]
        # 原斗心和第二跳已经一阶高过一阶时，不再往枋间塞第三层栱。
        formed=TOPSTEP[cell(0,0,1)]&TOPSTEP[cell(0,1,2)]
        ok=qualify&(a|b|c)&(cross|PAINT[self.cap])&~formed
        return ok,cell,roof,run,off

# 分类后成组裁决，同根檐柱上的两片雀替不得只补一边。
TYPES=('柱头雀替','雀替尾托','既有栱尾','外枋短挑','檐桁露端','挑头横栱','露端薄板','贴梁压板')
class Plan:
    def __init__(self,a):
        self.parts=[]
        self.a=a
        self.count=0
        self.seen=np.zeros((4,a.n),bool)
    def add(self,mask,kind,d,pack):
        ids=np.flatnonzero(mask)
        if not len(ids):return
        groups=np.arange(len(ids))+self.count
        self.count+=len(ids)
        for dx,dy,dz,state in pack:
            self.parts.append(np.column_stack((groups,kind+0*ids,ids,d+0*ids,dx+0*ids,
                              dy+0*ids,dz+0*ids,state[ids])).astype('i4'))
    def build(self,check):
        a=self.a
        for d in range(4):
            _guard(check)
            ok,t,roof,run,offset=a.plane(d)
            self.seen[d]=ok
            ax=2 if d<2 else 0
            def toward(u):return ax+int(u<0)
            def pack(u,y,v,state):
                dx,dz=offset(u,v)
                return dx,y,dz,state
            def both(test):return test(-1)&test(1)
            # 额枋或檐桁下的一对斜肩。倒阶的整背向柱，顶面与上枋相接。
            for h in (1,0,2):
                y=h-1
                stock=t(0,y,0)
                span=ok&run(h)&(BEAM|POST)[stock]&bs.SOLID[stock]
                span&=both(lambda s:(t(2*s,y,0)==0)&(t(2*s,y-1,0)==0))
                span&=both(lambda s:(t(s,y,1)==0)|(t(s,y-1,1)==0))
                # 视线上避免在通长檐枋腹部连续堆栱。
                gap=both(lambda s:(t(s,y,0)==0))
                arms=span&gap
                self.add(arms,1,d,[pack(s,y,0,a.body[:,toward(s)])for s in (-1,1)])
                old=span&both(lambda s:TOPSTEP[t(s,y,0)]&(FACE[t(s,y,0)]==toward(s)))
                # 长开间才出第二跳薄托。两侧留中空，不与隔壁立柱抹成一线。
                broad=span&both(lambda s:(t(3*s,y,0)==0)&(t(3*s,y-1,0)==0)&
                                      ~POST[t(4*s,y-1,0)]&BEAM[t(3*s,h,0)])
                for kind,m in ((2,arms),(3,old)):
                    self.add(broad&m,kind,d,[pack(2*s,y,0,a.tail)for s in (-1,1)])
            # 出檐端头。只接本身具有木构支点的柱头或外挑梁。
            for v in (1,2):
                for y in (0,-1,1):
                    back=t(0,y,v-1)
                    top=t(0,y+1,v)
                    along=t(0,y,0)
                    strong=(BEAM|POST)[back]&bs.SOLID[back]&(BEAM|POST)[along]
                    front=(t(0,y,v+1)==0)&(t(0,y-1,v+1)==0)
                    vacant=(t(0,y,v)==0)&(t(0,y-1,v)==0)
                    reach=ok&strong&front&vacant&(roof(0,v)>0)&(roof(0,v)>=y+1)
                    # 栱下短挑向内咬住柱头，不能以门扇、上半砖或墙作背。
                    nose=reach&BEAM[top]&bs.SOLID[top]&((y<1)|BAR[back]|BAR[top])
                    # 素木横枋和直柱相交、枋下仅余一档时，贴顶薄木板代替深挑。
                    thin=nose&(v==1)&(y==-1)&BAR[top]&POST[back]
                    self.add(thin,8,d,[pack(0,y,v,a.plate[:,d])])
                    # 暖白雕花斗口沿用浅色木端。
                    pale=bs.sid('birch_stairs[facing='+FACING[d^1]+',half=top]')
                    color=np.where(back==bs.sid('chiseled_sandstone'),pale,a.end[:,d^1])
                    self.add(nose&~thin,4,d,[pack(0,y,v,color)])
                    # 木枋外端直承底半瓦或整瓦。必须是同一排连续檐口。
                    direct=reach&(roof(0,v)==y+1)&TILES[top]&~BEAM[top]&(
                           bs.SOLID[top]|(bs.SLAB[top]&BOTTOM[top]))&BAR[back]
                    direct&=(y>=0)&both(lambda s:(roof(s,v)>0)&(t(s,y,v)==0))
                    self.add(direct,5,d,[pack(0,y,v,a.end[:,d^1])])
            # 外挑头若已成一实斗，在通长外檐梁下补一对短横栱。
            for h in (1,2):
                y=h-1
                seat=t(0,y,1)
                wing=ok&run(h,1)&BEAM[seat]&bs.SOLID[seat]&BEAM[t(0,y,0)]
                wing&=both(lambda s:(t(s,y,1)==0)&(t(s,y,2)==0)&(t(2*s,y,1)==0))
                self.add(wing,6,d,[pack(s,y,1,a.body[:,toward(s)])for s in (-1,1)])
                # 侧枋有实木背、上有一列檐板，外侧留空时可贴一对薄板。
                land=ok&run(h,1)&BAR[t(0,h,1)]&BEAM[t(0,y,0)]&(
                      TOPSTEP[seat]|BEAM[seat])
                land&=both(lambda s:BAR[t(s,y,0)]&(t(s,y,1)==0)&(t(s,y,2)==0))
                self.add(land,7,d,[pack(s,y,1,a.tip)for s in (-1,1)])
        return np.vstack(self.parts)if self.parts else np.empty((0,8),'i4')

BOTTOM=_test(lambda n,p:p.get('type')=='bottom' and p.get('waterlogged')!='true')
SENSITIVE=(bs.BE_MASK|bs.LIQUID|bs.WALL|bs.PANE|bs.FENCE|bs.GATE|bs.LEAVES|bs.PLANT|
          _test(lambda n,p:p.get('waterlogged')=='true' or n.endswith(('_trapdoor','_door',
          '_sign','_button','_torch','_banner','_candle','_carpet','_rail','_bed',
          '_head','_skull','_pressure_plate','_sapling'))or 'glass' in n or 'redstone' in n or
          n in ('lantern','chain','bookshelf','chiseled_bookshelf','soul_lantern','light','barrier','ladder','iron_bars','vine',
          'glowstone','sea_lantern','shroomlight','torch','lever','bell','rail','scaffolding',
          'tripwire','tripwire_hook','repeater','comparator','flower_pot','end_rod','cobweb')))
def _protect(a,q):
    group,kind,idx,d,dx,dy,dz,new=q.T
    B=a.B
    r=4+dz
    h=5+dy
    c=4+dx
    def val(u,y,v):
        return B[idx,r+v,h+y,c+u]
    # 目标必须为空，且其下连续三格均为空，不把已有台阶、栏上、门框和登临面当成檐下。
    filled=val(0,0,0)!=0
    low=(val(0,-1,0)!=0)|(val(0,-2,0)!=0)|(val(0,-3,0)!=0)
    top=val(0,1,0)
    support=(BEAM[top]&bs.SOLID[top])|((kind==5)&TILES[top]&(bs.SOLID[top]|(bs.SLAB[top]&BOTTOM[top])))
    close=np.zeros(len(idx),bool)
    for u in (-1,0,1):
        for v in (-1,0,1):
            for y in (-1,0,1):
                close|=SENSITIVE[val(u,y,v)]
    # 窗扇、机关及水面额外留缝。木压板始终贴全柱和横梁，周边无触发器。
    fen=bs.PANE|bs.mask(lambda n:'glass'in n or n.endswith(('_door','_trapdoor','_banner','_sign')))
    for u,v in DIR:
        close|=fen[val(u,-2,v)]|bs.LIQUID[val(u,-2,v)]|bs.LIQUID[val(u,-3,v)]
    trip=bs.mask(lambda n:n.endswith(('_pressure_plate','_button','_rail')) or 'redstone' in n or
                 n in ('repeater','comparator','lever','observer','target','daylight_detector','tripwire_hook'))
    hinges=np.flatnonzero(kind==8)
    if len(hinges):
        j=hinges
        for u in range(-2,3):
            for v in range(-2,3):
                for y in range(-2,3):
                    close[j]|=trip[B[idx[j],r[j]+v,h[j]+y,c[j]+u]]
    # 两厢有旧梯时绝不插新梯。
    stairs=np.zeros(len(idx),bool)
    for u,v in DIR:
        stairs|=bs.STAIR[val(u,0,v)]
    return {'occupied':filled,'headroom':low,'seat':~support,'fixture':close,'existingStair':stairs&bs.STAIR[new]}

def _resolve(a,q,reject,check):
    """先排已有固定物，再排新增件之间的干涉。每组全部落位或全部保留原状。"""
    if not len(q):return q,{}
    mask=np.logical_or.reduce(list(reject.values()))
    reorder=np.argsort(q[:,0],kind="stable")
    q=q[reorder]
    mask=mask[reorder]
    g,k,i,d,dx,dy,dz,m=q.T
    X=a.x[i]+dx
    Y=a.y[i]+dy
    Z=a.z[i]+dz
    # 宽度由网格索引表示，不拼接状态号或地物编号。
    keys=(Z.astype('i8')<<32)+(X.astype('i8')<<16)+Y
    offsets=(-(1<<16),1<<16,-(1<<32),1<<32)
    bad=np.zeros(int(g.max())+1,bool)
    bad[g[mask]]=True
    valid=~bad[g]
    # 两柱开间过窄时两端都不伸长，不能按遍历先后来分长短。
    crowded=set()
    for role in ((1,),(2,3),(6,7)):
        parent={}
        active=np.flatnonzero(valid&np.isin(k,role))
        for j in active:
            s=int(keys[j])
            for shift in (0,)+offsets:
                r=parent.get(s+shift)
                if r is not None and i[r]!=i[j]:
                    crowded.add(g[j]);crowded.add(g[r])
            parent[s]=j
    if crowded:bad[list(crowded)]=True
    used={}
    shoulders={}
    heads=set()
    chosen=np.zeros(len(q),bool)
    limits=np.zeros(a.n,'i1')
    start=np.r_[0,np.flatnonzero(np.diff(g))+1,len(q)]
    priority=np.array([0,1,5,6,2,3,4,4,2])
    order=np.argsort(priority[k[start[:-1]]],kind='stable')
    for index,group in enumerate(order):
        if index%2048==0:_guard(check)
        if bad[group]:continue
        j,end=start[group:group+2]
        post,kind,face=int(i[j]),int(k[j]),int(d[j])
        if limits[post]+end-j>5:continue
        if kind in (1,3,6,7) and post in shoulders:continue
        if kind==2 and shoulders.get(post)!=(face,int(dy[j]),1):continue
        if kind in (4,5,8) and post in heads:continue
        clear=True
        for r in range(j,end):
            s=int(keys[r])
            if any(s+v in used for v in range(-3,4)):
                clear=False;break
            for off in offsets:
                other=used.get(s+off)
                if other is None:continue
                # 只让同一柱头的第二跳薄托贴第一跳，不连邻柱，不与别的梯拼角。
                if not (kind==2 and k[other]==1 and i[other]==post):
                    clear=False;break
        if not clear:continue
        for r in range(j,end):
            used[int(keys[r])]=r
        chosen[j:end]=True
        if kind in (1,3,6,7):shoulders[post]=(face,int(dy[j]),kind)
        if kind in (4,5,8):heads.add(post)
        limits[post]+=end-j
    guards=dict(attempts=int(len(q)),groups=int(len(start)-1),crowdedGroups=len(crowded),
            reasons={k:int(v.sum())for k,v in reject.items()},
            protectedGroups=int(bad.sum()),skipped=int((~chosen).sum()))
    return q[chosen],guards

def _digest(q):
    return hashlib.sha256(np.ascontiguousarray(q,dtype='<u2').tobytes()).hexdigest()

def _design(P,B,check):
    _guard(check)
    a=Field(P,B)
    plan=Plan(a)
    candidates=plan.build(check)
    reject=_protect(a,candidates)
    q,guards=_resolve(a,candidates,reject,check)
    group,k,i,d,dx,dy,dz,new=q.T
    x,y,z=a.x[i]+dx,a.y[i]+dy,a.z[i]+dz
    for state in np.unique(new):
        props=bs.PROP[state]
        if bs.sid(bs.string(state))!=state or props.get('waterlogged')!='false':raise ValueError('状态回读')
        plate=bs.NAME[state].endswith('_trapdoor') and props.get('half')=='top' and (
               props.get('open')=='false' and props.get('powered')=='false')
        if not (TOPSTEP[state] or (bs.SLAB[state] and props.get('type')=='top') or plate):
            raise ValueError('非上半托')
    if np.any(B[i,dz+4,5+dy,dx+4]!=0):raise AssertionError('非空')
    order=np.lexsort((x,y,z))
    edits=np.column_stack((x,y,z,np.zeros_like(x),new))[order].astype('<u2')
    if len(edits)>1 and np.any(np.all(edits[:-1,:3]==edits[1:,:3],axis=1)):
        raise AssertionError('重格')
    meta=np.column_stack((k,a.x[i],a.y[i],a.z[i],d,group))[order].astype('<u4')
    total=int(len(edits))
    unique,counts=np.unique(i,return_counts=True)
    def freq(a):
        return {bs.string(j,True):int(n)for j,n in zip(*np.unique(a,return_counts=True))}
    count=lambda m:int(np.count_nonzero(m))
    report=dict(count=total,sha256=_digest(edits),anchors=len(P),framed=count(plan.seen.any(axis=0)),
            posts=len(unique),groups=len(np.unique(group)),stairs=count(bs.STAIR[new]),slabs=count(bs.SLAB[new]),plates=count(k==8),
            cellsByPost={str(j):int(n)for j,n in zip(*np.unique(counts,return_counts=True))},
            types={name:count(k==j)for j,name in enumerate(TYPES,1)},
            directions={n:count(d==j)for j,n in enumerate(FACING)},
            materials=freq(new),postMaterials=freq(a.post[unique]),guards=guards,
            format=dict(edits=['x','y','z','old','new'],meta=['kind','columnX','capY','columnZ','outward','group']))
    return edits,meta,report

def apply(A,low,cache,check):
    """屋面完工后调用一次。按当前 A 原位添加，输出本次读回的实际变化。"""
    if A.dtype!=np.uint16 or len(A.shape)!=3 or not A.flags.writeable or int(low)!=48:
        raise ValueError('需要可写 uint16 [z,y-48,x]')
    _guard(check)
    P=_collect(A,low,check)
    _guard(check)
    B=_gather(A,low,P)
    edits,meta,report=_design(P,B,check)
    del P,B
    _guard(check)
    x,y,z,old,new=edits.T.astype('i4')
    pos=z,y-int(low),x
    orig=A[pos]
    if not np.array_equal(orig,old):raise AssertionError('预检后格位发生变化')
    out=Path(cache) if cache is not None else Path(__file__).resolve().parent
    out.mkdir(exist_ok=True,parents=True)
    _guard(check)
    A[pos]=new
    actual=np.column_stack((x,y,z,orig,A[pos])).astype('<u2')
    if not np.array_equal(edits,actual):raise AssertionError('实写不符')
    report['verified']=len(actual)
    report['regions']=np.bincount(z//512*((A.shape[2]+511)//512)+x//512,
                  minlength=((A.shape[0]+511)//512)*((A.shape[2]+511)//512)).reshape(
                  ((A.shape[0]+511)//512,-1)).tolist()
    _guard(check)
    np.savez_compressed(out/'eaves69.npz',edits=actual,meta=meta)
    (out/'eaves69.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    return report

def revert(A,low,cache,check=None):
    """用本次输出原位回退，适用于尚未叠加后续施工的同一网格。先全查，后统一回退。"""
    _guard(check)
    if A.dtype!=np.uint16 or len(A.shape)!=3 or int(low)!=48 or not A.flags.writeable:
        raise ValueError('需要可写 uint16 [z,y-48,x]')
    folder=Path(cache) if cache is not None else Path(__file__).resolve().parent
    report=json.loads((folder/'eaves69.json').read_bytes())
    with np.load(folder/'eaves69.npz',allow_pickle=False)as data:
        edits=data['edits']
    if edits.dtype!=np.dtype('<u2') or edits.shape!=(report['verified'],5) or _digest(edits)!=report['sha256']:
        raise ValueError('核对本批次差分及摘要')
    x,y,z,old,new=edits.T.astype('i4')
    if np.any((x>=A.shape[2])|(z>=A.shape[0])|(y<low)|(y>=low+A.shape[1])|(old!=0)|(new==0)):
        raise ValueError('差分越界或来源不符')
    pos=z,y-int(low),x
    if not np.array_equal(A[pos],new):
        raise ValueError('有格位已改变，不作部分回退')
    _guard(check)
    A[pos]=old
    if not np.array_equal(A[pos],old):raise AssertionError('回退读回不一致')
    return dict(restored=len(edits),sha256=report['sha256'])

