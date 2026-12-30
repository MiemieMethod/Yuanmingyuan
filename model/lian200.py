"""澄虚榭。只在冻结成品上收两翼窗格、青帘和临水短折面，不动低廊门与水面。"""
CASES = [('fuhai','澄虚榭',2205,1640),
         ('fuhai','含清晖',2214,1673),
         ('fuhai','涵妙识',2214,1607)]


def strip(block, faces):
    return block+'['+','.join(k+'='+('true' if k in faces else 'false')
                              for k in ('east','north','south','waterlogged','west'))+']'


def slab(wood):
    return wood+'_slab[type=top,waterlogged=false]'


PANE = 'white_stained_glass_pane'
FENCE = 'oak_fence'
BLUE = 'blue_terracotta'
POST = 'stripped_spruce_log[axis=y]'
TRIM = 'polished_diorite'


def layout():
    changes = {}
    def put(x,y,z,old,new):
        assert (x,y,z) not in changes
        if old!=new:
            changes[x,y,z] = old,new

    def roll(x,y,z,u,v,length,bind):
        # 檐下横卷。槅窗高低不变，深色短束和青色半卷都有上承面。
        for j in range(length):
            put(x+u*j,y,z+v*j,'air',slab('dark_oak' if j in bind else 'warped'))

    # 正榭临台次间。明间不动，留原匾与正阶。
    for z in (1630,1645):
        roll(2205,76,z,0,1,6,(1,4))

    # 两翼内檐三间，南外檐只取画里能见的东二间，西头旧门不封。
    for z,side,first in ((1610,1,2207),(1670,-1,2207),(1678,1,2213)):
        for mid in range(first,2220,6):
            for dx in range(-2,3):
                x=mid+dx
                # 原位低廊的端柱和青枋分别靠住第一间两处窗角。
                for y in (73,74,75):
                    branch=('south' if side==1 else 'north',) if x==2205 or (x==2206 and y==75) else ()
                    both=('east','west')+branch
                    if y==74:
                        old=strip(FENCE,both)
                    elif abs(dx)==1:
                        old=strip(PANE,branch)
                    else:
                        old=strip(FENCE,({-2:('west',),0:(),2:('east',)}[dx])+branch)
                    if y==75:
                        new=strip(FENCE,both)
                    elif dx==0:
                        new=POST
                    else:
                        new=strip(PANE if y==73 else FENCE,both)
                    put(x,y,z,old,new)
            # 接廊末柱和低一层的枋不让位，只在余下的开间落帘卷。
            a=max(2207,mid-2)
            for x in range(a,mid+3):
                put(x,76,z+side,BLUE,'stripped_oak_log[axis=x]')
            roll(a,75,z+side,1,0,mid+3-a,(1,3) if a==mid-2 else ())

    for side in (-1,1):
        c=1640+34*side
        # 东山七格横卷压在原横披外侧。保留双横枨、四片下扇透口和山尖。
        for j in range(-3,4):
            put(2223,76,c+j,BLUE,'stripped_oak_log[axis=z]')
        roll(2223,75,c-3,0,1,7,(1,5))
        # 前台退到翼基的短折面，两端浅石和上下横带包住暖色杂石心。
        for x,stone in zip(range(2225,2228),('granite','terracotta','dripstone_block')[::side]):
            put(x,67,1640+side*22,TRIM,stone)
    return changes


def apply(A,low,x0=0,z0=0,resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    edits=[]
    for (x,y,z),(before,after) in layout().items():
        idx=(z-z0,y-low,x-x0)
        if int(A[idx])!=resolve(before):
            raise ValueError(('R200 澄虚榭原格不符',x,y,z,before,int(A[idx])))
        edits.append((idx,resolve(after)))
    for idx,new in edits:
        A[idx]=new
    return len(edits)
