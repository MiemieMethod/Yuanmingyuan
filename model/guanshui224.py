"""观水法。折屏与斜门白石、门肩两翼回篱。仅用于 studyQ 合稿末段。"""
from math import sqrt
from hashlib import sha256
from struct import pack

X=4204
MID='观水法御座与石屏'
EAST='观水法东洋门'
WEST='观水法西洋门'
SIDES='观水法门侧树篱'
RAIL='观水法御座花叶石栏'
PANES=((MID,4189,690),(MID,4220,690),(WEST,4163,684),(EAST,4245,684),
       (SIDES,4142,677),(SIDES,4266,677),(RAIL,4204,690))

# 半屏至门的导线有三个约束：屏背拱顶、门心、门面切向。非单一整椭圆。
TILT=3/4
K=1/(TILT*41/13-1)
B=13/(1-K); A_RADIUS=41/sqrt(1-K*K)
def line(u):
    u=abs(u)
    if u<=41:
        return 697-B+B*sqrt(1-(u/A_RADIUS)**2)
    if u>77:raise ValueError(u)
    if u<=46: a,b,h,j,m,n=41,46,684,680,-TILT,-.69
    elif u<=56: a,b,h,j,m,n=46,56,680,677.20,-.69,-.12
    elif u<=66: a,b,h,j,m,n=56,66,677.20,676.5,-.12,-.060
    else:a,b,h,j,m,n=66,77,676.5,674.7,-.060,-.55
    t=(u-a)/(b-a)
    return (1-t)**2*((1+2*t)*h+t*(b-a)*m)+t*t*((3-2*t)*j+(t-1)*(b-a)*n)

# 只处理同形的石材状态，保留台面行走层与铜、木、织物、玻璃。
PALE={536:9096,537:11167,11166:11167,9216:11167,
      13978:13984,13980:13986,11102:13986}
PALE.update({s:s+80 for s in range(13382,13462,2)})
PALE.update({s:s+648 for s in range(17259,17583)})
def masonry(i,x,y,z,b):
    u=abs(x-X)
    rail=8<=u<=14 and ((z==689 and y>=69) or (z==688 and y>=71) or (u==8 and 690<=z<=692 and y>=69)) and y<=75
    if i==6:return PALE.get(b,b) if rail else b
    if rail:return b
    if i<2:
        if u>21 or y<70 or y>93:return b
        arc=696-round(6*(min(u,20)/20)**2)
        # 框面与柱角按原五扇实际折线取外包；避开座背、鹤架、花盆。
        frame=696-round(6*(min(16,8*round(u/8))/20)**2)
        low=min(arc-2,frame-3) if u<=19 else arc-2
        if y<=71:low=arc-1
        if not low<=z<=arc+2 or (u>=20 and z>=693):return b
        if b==537 and y==87:return 5
    else:
        a=abs(4*(u-41)-3*(z-684))
        v=abs(-3*(u-41)-4*(z-684))
        if 74<=y<=88 and a<=32 and v<=12:pass
        elif 69<=y<=73 and ((a<=31 and v<=16) or (a<=21 and v<=67)):
            if b not in (537,11166,11102):return b
            # 踏鼻两肩同形换材，保留三条旧线共用的中央铺带和底下连续座石。
            if a<=3:return b
            surface=74 if v<=16 else 74-.5*(1+int(v/5-3.33))
            if y<int(surface)-2:return b
        else:return b
    return PALE.get(b,b)

def hedge(x,y,z,b):
    u=abs(x-X)
    if not (47<=u<=77 and 674<=z<=681):return b
    c=round(line(u))
    if u==77:
        if y==69:
            if x>X and z==675 and b==0:return 11455
            if z>=677 and b in (11440,11455):return 0
        if 70<=y<=79 and b in (0,290):
            return 290 if abs(z-c)<=1 and y<=78+(z==c) else 0
        return b
    h=73-max(0,(abs(z-680)-1)//2)
    trunk=not u%2 and z==c
    if y==h and b in (9,10):return 10 if trunk else 9
    if y<=h or y>81 or b not in (0,134,290):return b
    if trunk and y<=78:return 134
    return 290 if abs(z-c)<=1 and h+2<=y<=80+(z==c) else 0

STAMP='49c5b3b92a9a647bf2e62b46085826389fd95c7d035cfbb075b5dca4e488924f'
def plan(grid,low,ox=0,oz=0):
    groups=[]; digest=sha256()
    for i,(label,px,pz) in enumerate(PANES):
        rows=[]
        for x in range(px-15,px+16):
            for z in range(pz-15,pz+16):
                for y in range(69,94 if i<2 else 89 if i<4 else 82):
                    b=int(grid[z-oz,y-low,x-ox])
                    v=masonry(i,x,y,z,b) if i<4 or i==6 else hedge(x,y,z,b)
                    if v!=b:
                        row=[x,y,z,b,v]
                        rows.append(row);digest.update(pack('<5H',*row))
        groups.append(rows)
    if STAMP and digest.hexdigest()!=STAMP:
        raise ValueError('R224 与冻结实格有差异，请核对合稿次序，不覆盖异动')
    return groups,digest.hexdigest()

def install(grid,low,lay62,book,ox=0,oz=0):
    # 各窗单独登记，窗口交叉处不会把别组的改格重记到本组。
    groups,_=plan(grid,low,ox,oz)
    for (label,px,pz),rows in zip(PANES,groups):
        def paint():
            for x,y,z,b,v in rows:
                grid[z-oz,y-low,x-ox]=v
        lay62([('europe',label,px-ox,pz-oz)],paint)
        # 原 lay62 只取 Y60..87。上部压顶、券顶逐窗续在同一项。
        assert book[-1][1]==label
        book[-1][2].extend([x-ox,y,z-oz,b,v] for x,y,z,b,v in rows if y>=88)
    return sum(map(len,groups))

# 可独立接在微缩导出的材质选择后。作用域显式限定，默认不改铜。
DISPLAY={
    '799':['石屏','屏框','柱与垂花','檐下花带','顶饰','八座瓶头','边扇浮雕','次扇浮雕','中扇浮雕','折栏','柱头花球'],
    '1105':['折栏','柱头花球','石带'],
    '1403':['券身','壁柱','券肩','双卷','垂片','冠心扇贝','石脚'],
    '1404':['券身','壁柱','券肩','双卷','垂片','冠心扇贝','石脚']}
REMAP={'cut_sandstone':'smooth_quartz','smooth_sandstone':'smooth_quartz',
       'white_terracotta':'smooth_quartz','sandstone':'smooth_quartz',
       'chiseled_sandstone':'chiseled_quartz_block','sandstone_wall':'diorite_wall',
       'cut_sandstone_slab':'smooth_quartz_slab','smooth_sandstone_slab':'smooth_quartz_slab',
       'smooth_sandstone_stairs':'smooth_quartz_stairs','sandstone_stairs':'smooth_quartz_stairs',
       'sandstone_slab':'smooth_quartz_slab'}
def display224(gid,part,state,*,stone_proxy=False):
    """Single minecraft:block_state object, forward all other fields unchanged."""
    if part not in DISPLAY.get(str(gid).lstrip('G'),()):return state
    name=state['Name']
    ns,sep,b=name.rpartition(':')
    if ns and ns!='minecraft':return state
    new=REMAP.get(b)
    if stone_proxy and b in ('copper_block','waxed_copper_block','exposed_copper',
                            'cut_copper','waxed_exposed_copper','waxed_cut_copper',
                            'exposed_cut_copper','waxed_exposed_cut_copper'):
        new='smooth_quartz'
    if new is None:return state
    return {**state,'Name':ns+sep+new}
