"""绮春园影壁外横河的短跨、成府村西侧官用房院和夹巷。
图上间格、墙界、门位与修缮色分见第4册样100-3。屋高、铺面和室内均为工作复原。
所有坐标相对现有三园，Y 为脚面。已知图界外不延长河也不加末道闸。
"""
from collections import Counter,defaultdict
import numpy as np
from blockstates import NAME,sid
from voxel import B
from scipy import ndimage
# 以样100-3横河、短支及其东界为锚，兼顾旧河岸。南北开口落在两道旧岸之间。
WATER=sid('water')
BRICK='stone_bricks';CUT='polished_andesite';STONE='andesite';DARK='deepslate_tiles';RIDGE='polished_deepslate'
CAP='deepslate_tile_slab';SLAB='stone_brick_slab';TOP='stone_brick_slab[type=top]'
MUD='packed_mud';WOOD='stripped_spruce_log';TIM='dark_oak_log';WOODX='stripped_spruce_log[axis=x]';WOODZ='stripped_spruce_log[axis=z]'
WALL='white_terracotta';FRAME='dark_oak_planks';PALE='smooth_stone'
GRASS='grass_block'
def soft(name):
 return name in ('fern','grass','poppy','lily_of_the_valley','dandelion','white_tulip','oxeye_daisy','blue_orchid','cornflower','azure_bluet','pink_petals','allium','tall_grass')
def tree(name):
 return name.endswith(('_leaves','_wood','_log'))
def stepfill(b,x,y,z,n):
 b.fill(x,y,z,x,n,z,BRICK)
def crossing(b,col):
 # 从东折桥南下，落在自然地堤的三个坎口，依草坡口做三宽半级，不铺轴路。
 for z in (3490,3512,3521,3728):
    center,H=(3714,66)if z==3728 else(3733,68)
    for x in range(center-1,center+2):
        assert NAME[col(x,z)(H-1)]==GRASS and (not col(x,z)(H)or soft(NAME[col(x,z)(H)]))
        b.set(x,H-1,z,MUD if z!=3728 else STONE)
        b.set(x,H,z,'mud_brick_slab'if z!=3728 else 'andesite_slab')
 # 七格盖面，落脚净五，留净口十一格。不向河床放柱基，不挖掉岸上原桥。
 for z in range(3524,3553):
    k=abs(z-3538)
    for x in range(3731,3738):
        j=abs(x-3734);wall=j==3
        pre=col(x,z);assert (pre(65)==WATER)==(k<=9),(x,z)
        if k>=11:
            if k==14 and j==3:continue
            if k==14 and z>3538:continue
            assert NAME[pre(67)] in ('air','dirt','grass_block','grass','fern','moss_block','coarse_dirt','andesite','gravel','tuff'),(x,z,NAME[pre(67)])
            assert pre(66)!=WATER
            b.set(x,67,z,STONE if j<3 else BRICK)
            if k<=12:b.set(x,66,z,BRICK if j>=2 or k==11 else STONE)
            if pre(68) and soft(NAME[pre(68)]):b.set(x,68,z,'air')
            if k==11 and wall:b.set(x,68,z,CUT)
            continue
        if k==10:
            b.set(x,66,z,BRICK);b.set(x,67,z,BRICK);b.set(x,68,z,SLAB)
        elif k>=8:
            b.set(x,67,z,TOP if k==8 else BRICK)
            b.set(x,68,z,BRICK if wall else CUT if k==9 else STONE)
            if k==9:b.set(x,66,z,TOP)
        elif k>=6:
            b.set(x,68,z,BRICK);b.set(x,69,z,SLAB)
        else:
            if k>3:b.set(x,68,z,TOP)
            b.set(x,69,z,BRICK if wall else CUT if j==2 else 'stone')
        if wall:
            # 低石沿随坡起落，南北照应两岸微张的桥口。
            deck=68 if k>=8 else 69
            b.set(x,deck,z,BRICK)
            if k in (0,5,10):
                b.set(x,deck+1,z,CUT);b.set(x,deck+2,z,'polished_andesite_slab')
            elif k in (6,7):b.set(x,deck+1,z,'polished_andesite_slab')
            else:b.set(x,deck+1,z,SLAB)
 for z in (3526,3527,3528,3548,3549,3550):
    for x in (3730,3738):
        assert col(x,z)(65)!=WATER
        b.set(x,66,z,BRICK);b.set(x,67,z,STONE)
        if abs(z-3538)==10:b.set(x,68,z,BRICK);b.set(x,69,z,SLAB)

def level(z):
 # 小院分台，保留从旧横河的高岸到南侧低田的三级退坡。
 return 68 if z<=3602 else 67 if z<=3643 else 66
def terrain(b,col,oldtrees):
 # 先清楚院墙与坡脚占用的树冠、树根和旧草面。成片树冠整体判断，避免只切掉半棵。
 grades={}
 for z in range(3553,3766):
    for x in range(3714,3866):
        dx=max(3723-x,x-3857,0)
        if z>=3726 and x<3818:dx=max(0,(3815 if z<=3749 else min(3819,3815+z-3749))-x)
        dist=max(dx,3555-z,z-3754,0)
        if z>3725:dist=min(dist,max(z-3725,3723-x,x-3857))
        if 3638<=z<=3725:dist=min(dist,max(0,3719-x,x-3730))
        if 3726<=z<=3765:dist=min(dist,max(0,abs(x-3721)-1,z-3760))
        if 3553<=z<=3570 and 3719<=x<=3732:dist=min(dist,1)
        if dist>5 or (x<=3720 and 3571<=z<=3601):continue
        p=col(x,z)
        if p(65)==WATER:
            assert (x<=3715 and z>3726) or(x<=3718 and z<3570),('房地邻水',x,z)
            continue
        y0=next((y for y in range(69,61,-1)if NAME[p(y)]in ('grass_block','stone','mossy_cobblestone','cobblestone','moss_block','coarse_dirt','rooted_dirt','gravel','andesite','tuff','sand','podzol','dirt')),None)
        if y0 is None:raise ValueError((x,z,'缺地基'))
        h=level(z)-1
        # 东西半院群在南，民房界内不抹掉未受影响的原有岗地。
        if 3728<=x<=3806 and 3563<=z<=3608:
            ridge1=1-((x-3765)/42)**2-((z-3581)/19)**2
            ridge2=1-((x-3751)/22)**2-((z-3596)/14)**2
            dist=max(dist,round(11*max(ridge1,ridge2)))
        if dist>5:continue
        hi=round(h+(y0-h)*min(dist/5,1))
        if dist>=2 and hi==y0:continue
        grades[x,z]=(y0,hi,dist)
 # 与地面冲突的乔木连同其枝叶，分株时先按木质相连，再按叶到最近木部的距离分割。
 x0,z0,x1,z1=3696,3538,3882,3780
 y0,y1=63,98
 woods,leaves=oldtrees(x0,z0,x1,z1,y0,y1)
 ids,n=ndimage.label(woods,np.ones((3,3,3),bool))
 ground=np.zeros((z1-z0+1,x1-x0+1),bool)
 near=ground.copy()
 for (x,z),(_,_,d) in grades.items():
    ground[z-z0,x-x0]=True
    if d<=1:near[z-z0,x-x0]=True
 targets=np.unique(ids[ground,:]);targets=targets[targets!=0]
 drop=np.isin(ids,targets)
 if np.any(drop):
    # 对非本次占用的树干不截干、不断根。
    assert not np.any(drop[[0,-1]]) and not np.any(drop[:,[0,-1]])
    ix=ndimage.distance_transform_edt(~woods,return_distances=False,return_indices=True)
    vacant=drop|(leaves&(drop[tuple(ix)]|near[:,:,None]))
    for dz,dx,dy in zip(*np.nonzero(vacant)):
        b.set(x0+int(dx),y0+int(dy),z0+int(dz),'air')
 b.cleared={p for p,m in b.blocks.items()if m=='air'}
 for (x,z),(y,h,d) in grades.items():
    for j in range(y+1,72):
        item=NAME[col(x,z)(j)]
        if soft(item):b.set(x,j,z,'air')
        elif item!='air'and not tree(item):raise ValueError(('既有非自然物',x,j,z,item))
    if y<h:b.fill(x,y,z,x,h-1,z,'dirt')
    if y>h:b.fill(x,h+1,z,x,y,z,'air')
    if y!=h:b.set(x,h,z,GRASS)
 return len(grades),len(targets)

class Houses:
 def __init__(self,b):
    self.b=b
    self.gates=[];self.blocks=[];self.divisions=[]
    self.vacant=set()
 def line(self,*points,low=False):
    b=self.b
    for (x,z),(u,v)in zip(points,points[1:]):
        assert u==x or z==v
        self.divisions.append([x,z,u,v,low])
        for X in range(min(x,u),max(x,u)+1):
            for Z in range(min(z,v),max(z,v)+1):
                h=level(Z)
                b.set(X,h-1,Z,STONE)
                if low:
                    b.set(X,h,Z,SLAB)
                    continue
                b.set(X,h,Z,BRICK);b.fill(X,h+1,Z,X,h+3,Z,WALL)
                b.set(X,h+4,Z,DARK);b.set(X,h+5,Z,CAP)
                for r in (-1,1):
                    p=X+r*(u==x),Z+r*(z==v)
                    if not b.get(p[0],h+4,p[1]):b.set(p[0],h+4,p[1],CAP)
 def door(self,x,z,axis='x',w=3):
    b=self.b;h=level(z);r=w//2
    self.gates.append([x,h,z,axis,w])
    # 轴指墙的走向。梁下三格以上，门侧包砖，上做小硬山帽。
    def put(u,a,v,m):
        X,Z=(x+u,z+v)if axis=='x'else(x+v,z+u)
        b.set(X,h+a,Z,m)
    for i in range(-r-1,r+2):
        put(i,-1,0,CUT)
        if abs(i)>r:
            put(i,0,0,BRICK)
            for j in range(1,4):put(i,j,0,WOOD)
        else:
            for j in range(4):put(i,j,0,'air')
        put(i,4,0,WOODX if axis=='x'else WOODZ)
        put(i,5,0,RIDGE);put(i,6,0,CAP)
        for d in (-1,1):
            put(i,4,d,DARK);put(i,5,d,CAP)
            if abs(i)<=r:
                put(i,-1,d,STONE)
                for j in range(4):put(i,j,d,'air')
 def path(self,*points,w=3,inside=True):
    # 不连续铺砌御道。房门之间用三格夯土，偏巷收窄。
    for (x,z),(X,Z)in zip(points,points[1:]):
        assert X==x or Z==z
        for i in range(min(x,X),max(x,X)+1):
            for j in range(min(z,Z),max(z,Z)+1):
                for k in range(-(w//2),w//2+1):
                    u,v=i+k*(X==x),j+k*(Z==z)
                    h=level(v)
                    mat=MUD if (u*7+v*17)%13>2 else ('coarse_dirt'if k else 'gravel')
                    if inside and abs(k)==w//2 and (u*3+v*5)%12==0:mat='andesite'
                    self.b.set(u,h-1,v,mat)
 def slope(self,x,z,r):
    assert level(z)==level(z+1)+1
    for i in range(-r,r+1):
        self.b.set(x+i,level(z)-2,z+1,STONE)
        self.b.set(x+i,level(z)-1,z+1,SLAB)
 def room(self,label,x,z,face,bays,w=0,d=7,form=0,back=False,red=False):
    # 坐标取柱列中心，长边沿檐。保留底样偶数间；门偏居其中一格。
    b=self.b
    if not w:w=bays*5+1
    if w%2==0:w+=1
    assert w>0 and d in (5,7,9)and w>=bays*3+1
    a=w//2;c=d//2;h=level(z);f=h+1;H=6 if w>=21 and d>=7 else 5
    e=f+H;doorway=(bays-1)//2
    vec={'s':(0,1),'n':(0,-1),'e':(1,0),'w':(-1,0)}[face]
    dx,dz=vec
    def pt(i,j):return (x+i*dz+j*dx,z-i*dx+j*dz)
    def p(i,y,j,m):
        X,Z=pt(i,j);b.set(X,y,Z,m)
    def fill(i,y,j,u,Y,v,m):
        X,Z=pt(i,j);xx,zz=pt(u,v)
        b.fill(X,y,Z,xx,Y,zz,m)
    cols=[round(-a+i*2*a/bays)for i in range(bays+1)]
    assert min(q-r for q,r in zip(cols[1:],cols))>=3
    y1,y2=pt(-a,-c)[1],pt(a,c)[1]
    assert level(y1)==level(y2)==h,(label,z,y1,y2)
    r=(cols[doorway]+cols[doorway+1])//2
    left=max(cols[doorway]+1,r-1);right=min(cols[doorway+1]-1,r+1)
    front=pt(r,c);tread=pt(r,c+1)
    self.blocks.append(dict(label=label,center=[x,f,z],n=bays,wide=w,deep=d,face=face,columns=[pt(i,c)for i in cols],door=[front[0],f,front[1]],step=[tread[0],h+.5,tread[1]],red=red))
    beam=WOODX if dz else WOODZ;tie=WOODZ if dz else WOODX
    foot={(X,Z)for i in range(-a,a+1)for j in range(-c,c+1)for X,Z in [pt(i,j)]}
    assert not foot&self.vacant,('墙脚重合',label,list(foot&self.vacant)[:4])
    self.vacant.update(foot)
    for i in range(-a,a+1):
        for j in (c+1,-c-1):
            xx,zz=pt(i,j)
            if (xx,zz)not in self.vacant and level(zz)==h:
                p(i,h-1,j,STONE if (i+form)%7 else CUT)
    fill(-a,f,-c,a,e+1,c,'air')
    fill(-a,h,-c,a,h,c,BRICK)
    fill(1-a,h,1-c,a-1,h,c-1,'spruce_planks'if form==1 else STONE)
    for end in (-a,a):
        fill(end,f,-c,end,f,c,BRICK)
        fill(end,f+1,-c,end,e-1,c,WALL)
        fill(end,e-1,-c,end,e-1,c,tie)
    for j in (-c,c):
        if j>0 or back:
            for i in range(left,right+1):
                p(i,h,j,PALE);p(i,h,j+(1 if j>0 else -1),SLAB)
        for i in cols:
            p(i,f,j,CUT);fill(i,f+1,j,i,e-2,j,WOOD)
        for order,(u,v)in enumerate(zip(cols,cols[1:])):
            if order==doorway and (j>0 or back):
                for i in range(u+1,v):
                    if left<=i<=right:
                        fill(i,f,j,i,f+2,j,'air');continue
                    fill(i,f,j,i,f+2,j,FRAME)
                fill(u+1,f+3,j,v-1,e-2,j,FRAME)
            elif j<0:
                fill(u+1,f,j,v-1,f,j,BRICK)
                fill(u+1,f+1,j,v-1,e-2,j,WALL)
                if (order+form)%2==1:p((u+v)//2,e-3,j,'light_gray_stained_glass')
            else:
                fill(u+1,f,j,v-1,f,j,BRICK)
                fill(u+1,f+1,j,v-1,f+2,j,'white_stained_glass_pane')
                if v-u>=5:fill((u+v)//2,f+1,j,(u+v)//2,f+2,j,WOOD)
                fill(u+1,f+3,j,v-1,e-2,j,beam)
        fill(-a,e-1,j,a,e-1,j,beam)
    for k in cols:fill(k,e-1,-c-1,k,e-1,c+1,tie)
    # 小式灰瓦硬山。檐口薄一层，脊上扣瓦，山墙垒到坡底。
    for j in range(-c-1,c+2):
        dy=c+1-abs(j)
        top=e+dy//2
        for i in range(-a,a+1):
            verge=abs(i)==a
            m=(RIDGE if verge else DARK)
            if top>e:
                p(i,top-1,j,m)
                if verge and top>=e+2:fill(i,e,j,i,top-2,j,WALL)
            p(i,top,j,m if dy%2 else CAP)
            if j==0:p(i,top,j,RIDGE);p(i,top+1,j,CAP)
            if not dy and i not in cols:p(i,e-1,j,'dark_oak_slab[type=top]')
    # 不指认具体库物。只给一侧矮床、案几、隔架。主间与偏门保持贯通。
    if w>=11:
        fill(-a+1,f,1-c,-a+2,f,c-1,'spruce_slab')
        fill(a-2,f,1-c,a-1,f,1-c,'dark_oak_planks')
        if form in (0,2):
            fill(a-2,f+1,1-c,a-1,f+1,1-c,'spruce_slab')
            if c>=3:fill(a-1,f,2-c,a-1,f,1,'stripped_spruce_log[axis=z]'if dz else 'stripped_spruce_log[axis=x]')
        elif c>=3:
            fill(a-2,f,1,a-1,f,1,'dark_oak_slab[type=top]')
            p(a-2,f,0,'spruce_slab')
        if w>=21:
            for q0 in (cols[1],cols[-2]):
                if abs(q0-r)>3:fill(q0,f,1-c,q0,f+2,0,'spruce_planks')
        # 檩下灯位，室内光源不悬空。
        for i0 in ({cols[1],cols[-2]}if bays>=5 else {cols[1]}):
            p(i0,e-2,0,'lantern[hanging=true]')

 def plot(self):
    b=self.b;edge=self.line;opening=self.door;house=self.room;path=self.path
    # 开敞院内为素土。阶前窄边用散石，间道留局部草面。
    for xa,za,xb,zb in [(3822,3562,3854,3603),(3822,3608,3854,3641),(3822,3645,3854,3716),(3822,3729,3854,3752),
        (3784,3609,3819,3635),(3726,3658,3811,3716),(3732,3621,3764,3627)]:
        for z in range(za,zb+1):
            for x in range(xa,xb+1):
                mix=(x*239+z*71+(x//4)*(z//3))%71
                m='coarse_dirt' if mix<8 else 'gravel' if mix<10 else MUD
                if mix<38 or xa+3<x<xb-3 and za+3<z<zb-2:b.set(x,level(z)-1,z,m)
    # 各院之间留带。横河与官房之间只有窄岸，不外推宫前石路。
    path((3734,3553),(3734,3554),(3815,3554),(3815,3601),(3779,3601),(3779,3640),(3816,3640),(3816,3721),(3722,3721))
    path((3720,3640),(3815,3640))
    path((3720,3640),(3720,3721),(3722,3721))
    path((3720,3554),(3734,3554))
    path((3720,3569),(3723,3569),w=1)
    path((3720,3554),(3720,3569),w=1)
    path((3816,3721),(3816,3745),(3820,3745))
    for u,v,r in [(3779,3602,2),(3816,3643,2),(3720,3643,2)]:self.slope(u,v,r)
    # 西北的折界。淡线两横仅概括房排，不把浅痕坐实名目和实测开间。
    edge((3723,3557),(3810,3557),(3810,3599),(3775,3599),(3775,3637),(3723,3637),(3723,3557))
    opening(3723,3569,'z');opening(3734,3637)
    path((3729,3614),(3729,3633),(3734,3633),(3734,3637),w=1)
    house('折界内北列',3748,3618,'s',7,35,5)
    house('折界内南列',3748,3630,'n',7,35,5)
    # 东列从北至南逐院放样。横跨的两端不接柜房和御路。
    edge((3820,3557),(3856,3557),(3856,3754),(3820,3754),(3820,3557))
    for z in (3606,3642,3668,3694,3719,3726):
        edge((3820,z),(3856,z))
    for z in (3578,3620,3653,3678,3702,3738):
        opening(3820,z,'z')
        path((3816,z),(3836,z),w=1)
    opening(3826,3557)
    path((3815,3554),(3826,3554),(3826,3556),w=1)
    path((3826,3557),(3826,3562),(3837,3562),(3837,3567),w=1)
    # 东列首院北三间、相对厢房、倒座和东南短折。
    house('东列首院北房',3837,3569,'s',3,19,7,0,True)
    house('东列首院西厢',3825,3586,'e',3,11,5)
    house('东列首院东厢',3850,3586,'w',3,11,5)
    house('东列首院倒座',3837,3599,'n',3,17,5)
    house('首院东南折房',3852,3598,'w',2,9,5)
    # 次院北五间，配东西各三间，南三格。
    house('东列次院北房',3838,3613,'s',5,25,7)
    house('东列次院西厢',3825,3629,'e',3,13,5)
    house('东列次院东厢',3850,3629,'w',3,13,5)
    house('东列次院倒座',3838,3638,'n',3,15,5)
    for n,north,side in [(3,3649,3660),(4,3673,3686),(5,3698,3710),(6,3732,3746)]:
        q='东列第'+str(n)+'院'
        house(q+'北房',3838,north,'s',3,15,5 if n in (3,5)else 7,1,False,n==5)
        house(q+'西房',3825,side,'e',3,11,5,1,False,n>=5)
        house(q+'东房',3850,side,'w',3,11,5,1,False,n>=5)
        edge((3825,side-5),(3829,side-5),(3829,north+2),(3831,north+2))
        # 由西边墙门再进一层短墙。檐间不以墙体封死，小门位为通道推拟。
        opening(3829,{3:3653,4:3678,5:3702,6:3738}[n],'z',3)
        edge((3850,side-5),(3847,side-5),(3847,north+2),(3845,north+2))
    # 朱绘修缮小院。证据是院落位置，未按朱黑之分给墙面着色。
    edge((3820,3606),(3783,3606),(3783,3637),(3820,3637))
    opening(3801,3637)
    house('折界内侧修缮院北房',3801,3614,'s',3,17,7,0,False,True)
    for x,n,face in [(3788,'西','e'),(3814,'东','w')]:
        house('修缮院'+n+'房',x,3629,face,3,13,5,0,False,True)
    # 西南田界南侧四院。北夹带单独保留，南两门接界内东西通道。
    edge((3725,3645),(3812,3645),(3812,3717),(3725,3717),(3725,3645))
    edge((3725,3656),(3812,3656));edge((3776,3656),(3776,3717));edge((3725,3689),(3812,3689))
    opening(3765,3645);self.slope(3765,3643,2);opening(3768,3656);opening(3781,3656)
    opening(3725,3670,'z');opening(3812,3668,'z')
    opening(3776,3669,'z');opening(3776,3699,'z')
    opening(3733,3717);opening(3794,3717);opening(3812,3700,'z')
    # 西北一排五间，西厢中断处留开口，南排略偏西。北墙偏东另列短房。
    house('西片北院正排',3749,3663,'s',5,29,7,2)
    house('西片北院南排',3749,3685,'n',5,29,7,2)
    house('西片北院西房',3729,3679,'e',3,13,5,2)
    house('西片北院西北短屋',3729,3661,'e',2,9,5,2)
    house('西片北院东房',3772,3677,'w',3,13,5,2)
    # 五格横屋分中三间与两端窄间。东厢分南北两排相接。
    house('西片东北院北排',3795,3663,'s',5,25,5)
    house('西片东北院西厢',3780,3678,'e',3,13,5)
    house('西片东北院东厢北段',3806,3673,'w',2,9,7)
    house('西片东北院东厢南段',3807,3683,'w',3,11,5)
    # 西南七间，南门前一字照壁。东南院南界向北折回一小段。
    house('西南七间房',3750,3695,'s',7,41,5,1)
    house('七间院西厢',3729,3708,'e',3,13,5,1)
    house('七间院东厢',3771,3708,'w',3,13,5,1)
    house('七间院倒座',3750,3714,'n',3,17,5,1,True)
    edge((3747,3708),(3753,3708))
    house('西片东南院北房',3795,3696,'s',3,17,7,1)
    house('西片东南院西厢',3781,3707,'e',3,13,5,1)
    house('西片东南院东厢',3807,3707,'w',3,13,5,1)
    edge((3791,3717),(3791,3712),(3798,3712))
    # 短沟东端抵界，门西留肩，不打通为新河。长线延至图纸的可读范围。
    path((3733,3717),(3733,3721),w=1)
    path((3794,3717),(3794,3721),w=1)
    path((3765,3640),(3765,3643),w=1)
    path((3801,3637),(3801,3640),w=1)
    path((3720,3670),(3725,3670),w=1)
    path((3812,3668),(3816,3668),w=1)
    path((3812,3700),(3816,3700),w=1)
    edge((3721,3760),(3721,3726),(3814,3726),low=True)
    edge((3818,3726),(3820,3726),low=True)
    b.fill(3815,65,3726,3817,65,3726,STONE)

def plan(A,low,ox=0,oz=0):
 assert 0<=ox<=3696 and 0<=oz<=3470 and A.shape[0]+oz>=3782 and A.shape[2]+ox>=3884 and low<=60
 def col(x,z):
    a=A[z-oz,:,x-ox]
    return lambda y:int(a[y-low])
 def oldtrees(x,z,X,Z,y,Y):
    q=A[z-oz:Z-oz+1,y-low:Y-low+1,x-ox:X-ox+1].transpose(0,2,1)
    woody=np.array([n.endswith(('_wood','_log'))for n in NAME],bool)
    leafy=np.array([n.endswith('_leaves')for n in NAME],bool)
    return woody[q],leafy[q]
 b=B()
 counts=terrain(b,col,oldtrees)
 cleared=b.cleared
 crossing(b,col)
 houses=Houses(b);houses.plot()
 cells={}
 allowable={'air','stone','mossy_cobblestone','cobblestone','grass_block','dirt','gravel','moss_block','andesite','coarse_dirt','podzol','tuff','sand','rooted_dirt'}
 for (x,y,z),s in b.blocks.items():
    old=col(x,z)(y);cur=sid(s)
    if old==cur:continue
    assert NAME[old] in allowable or tree(NAME[old])or soft(NAME[old]),('覆盖既有',x,y,z,NAME[old])
    assert not tree(NAME[old])or (x,y,z)in cleared,(x,y,z,NAME[old],s)
    cells[x,y,z]=cur
 return cells,dict(terrain=counts,rooms=houses.blocks,doors=houses.gates,lines=houses.divisions)
def apply(A,low,ox=0,oz=0,book=None):
 cells,meta=plan(A,low,ox,oz)
 for (x,y,z),v in cells.items():A[z-oz,y-low,x-ox]=v
 if book is not None:book.update(meta)
 return len(cells)
