"""西沟南口以东、高水闸以西。只补样038-1、098-3两图重合的横岗和既有两低口的干肩。"""
import numpy as np

NAME = "高水闸西北折岗"
WEST = "藻园外西沟南口与汇前横水"

# 近北端退收，未跨斜路接 G1876。X,Z,半宽,草顶Y。不是实测高程。
RIDGE = (
    (155,3294, 8,62), (163,3317,17,69), (172,3329,20,70),
    (184,3335,18,69), (201,3337,15,68), (219,3340,18,69),
    (240,3350,21,70), (260,3352,19,69), (280,3349,16,68),
    (300,3354,14,69), (321,3358,16,68), (347,3369,18,70),
    (364,3370,15,69), (380,3363,13,68), (392,3362,7,64),
)
HERB = (2005,2006,2075,2077,2078,2083,2085,2088)
SHOES = ([(x,z) for x in (94,104) for z in range(3442,3447)]
         + [(x,z) for z in (3661,3679) for x in (373,377)])
# 两口之间依草坡衔接，平地无铺装。坐标为下半砖本格。
STEPS = ((61,67,3629),(87,67,3565),(87,68,3538),
         (113,68,3371),(113,67,3335),(126,66,3331),(145,65,3331),
         (155,65,3331),(157,66,3331),(159,67,3331),(162,68,3331),
         (165,69,3331),(171,70,3331),(177,70,3330),(186,69,3330),
         (212,69,3340),(234,70,3350),(250,70,3350),(269,69,3350),
         (296,69,3354),(304,69,3352),(338,69,3360),(341,70,3369),
         (355,70,3369),(372,69,3369),(388,68,3366),(391,68,3366))
CENTER = (240,3350)
CASES = [('enclosure',NAME,x,z) for x,z in (
    (114,3337),(114,3368),(145,3306),(145,3337),(176,3306),(176,3337),
    (207,3337),(207,3368),(238,3337),(238,3368),(269,3337),(269,3368),
    (300,3337),(300,3368),(331,3337),(331,3368),(362,3368),(393,3368))]
CASES += [('enclosure',WEST,x,z) for x,z in (
    (61,3629),(87,3552),(99,3444),(375,3670))]

def fold(view):
    # 用线段间的最近点插值，圆转折处，低处留鞍。向相邻树根、枝下净空收坡。
    z,x = np.mgrid[3291:3402,130:403]
    roof = np.full_like(z,62,dtype=float)
    for (u,v,r,h),(w,t,s,k) in zip(RIDGE,RIDGE[1:]):
        dx,dz=w-u,t-v
        q=np.clip(((x-u)*dx+(z-v)*dz)/(dx*dx+dz*dz),0,1)
        rad=np.hypot(x-u-dx*q,z-v-dz*q)/(r+q*(s-r))
        roof=np.maximum(roof,62+(h+q*(k-h)-62)*np.maximum(0,1-rad**1.65))
    noise=.24*np.sin(.26*x+.22*z)+.17*np.sin(.13*x-.42*z)
    limit=np.rint(roof+noise).astype(int)
    limit=np.minimum(limit,62+(z-3291)//3)
    ground=view==9
    h=ground.argmax(1)+60
    block=(np.arange(60,86)[None,:,None]>h[:,None,:]) & ~np.isin(view,(0,*HERB))
    ceiling=np.where(block.any(1),block.argmax(1)+60-3,84)
    limit=np.minimum(limit, np.where(ground.sum(1)==1,ceiling,59))
    # 距树根逐级降下，保留原树干与冠幅。只降拟添部分，既有坡面当作下限。
    cap=np.maximum(h,limit)
    for d in (cap,cap[::-1],cap.T,cap.T[::-1]):
        for j in range(1,len(d)):
            np.minimum(d[j],d[j-1]+1,out=d[j])
    for j,i in zip(*np.where(cap>h)):
        y=int(h[j,i])-60; target=int(cap[j,i])-60
        herb=int(view[j,y+1,i])
        if herb not in (0,*HERB) or np.any(view[j,y+2:target+2,i]):
            raise ValueError(('西北折岗占位',i+130,j+3291))
        view[j,y:target,i]=10
        view[j,target,i]=9
        view[j,target+1,i]=herb

def apply(A,low,ox=0,oz=0):
    region=A[3291-oz:3402-oz,60-low:86-low,130-ox:403-ox]
    src=region.copy()
    fold(region)
    total=0
    # 西沟南口和汇前横水的临水干肩，后者退原中路，只落两缘梁头。
    for x,z in SHOES:
        foot=A[z-oz,65-low:68-low,x-ox]
        if tuple(foot) not in ((10,6,6),(6,6,6)):
            raise ValueError(('口肩改动',x,z))
        if foot[0]==10:
            foot[0]=6
            total+=1
    for x,y,z in STEPS:
        b=A[z-oz,y-low,x-ox]
        if b==0 and A[z-oz,y-1-low,x-ox]==9:
            A[z-oz,y-1-low,x-ox]=10
            A[z-oz,y-low,x-ox]=13998
            if z>=3402 or x<130:
                total+=2
        elif b!=13998:
            raise ValueError(('坡脚占位',x,y,z))
    return total+int(np.count_nonzero(src!=region))
