"""样038-1西来水北岸。仅在草顶加土，保持西沟和横水、过口和既有步位。"""
import numpy as np

NAME = "西来水短口北岸低岗"
# 由图中西来水短口向北，弧带绕西沟小水头，末梢在斜股以西。
# (X，Z，半宽，草顶Y)。西端在画幅内收坡，不跨到地界外。
BROW = (
    (5,3496,6,62), (17,3495,14,67), (29,3497,18,69),
    (42,3494,16,69), (53,3496,15,70), (64,3501,13,69),
    (69,3513,13,69), (78,3534,16,70),
    (94,3549,14,69), (105,3555,16,70),
    (117,3566,14,71), (124,3578,12,70),
    (132,3588,11,69), (145,3594,12,70),
    (155,3601,10,70), (161,3606,9,69), (172,3613,5,66))
CENTER = (117,3566)
HERBS = (2005,2006,2075,2077,2078,2083,2085,2088)
# 只在草面相差一格且原线上无人踏用处添半级，保留原树根。
STEPS = ((132,68,3594),(138,69,3594),(141,70,3594),(146,70,3591),
         (125,70,3583),(120,71,3574),(115,71,3560),(103,70,3558),
         (94,69,3543),(85,68,3537))
CASES = [('enclosure',NAME,x,z) for x,z in (
    (15,3485),(15,3516),(46,3485),(46,3516),(77,3485),(77,3516),
    (77,3547),(108,3547),(108,3578),(139,3578),(139,3609),(170,3609))]

def bank(view):
    z,x=np.mgrid[3470:3625,0:187]
    top=np.full(x.shape,62.)
    for (u,v,r,h),(t,w,s,k) in zip(BROW,BROW[1:]):
        dx,dz=t-u,w-v
        a=np.clip(((x-u)*dx+(z-v)*dz)/(dx*dx+dz*dz),0,1)
        q=np.hypot(x-u-a*dx,z-v-a*dz)/(r+(s-r)*a)
        top=np.maximum(top,62+np.maximum(0,1-q**1.65)*(h-62+(k-h)*a))
    # 路过窄处留低鞍。2089 路与其两旁各退一列。
    lock=((abs(x-72)<=1)&(z<=3525))|((abs(z-3524)<=1)&(x>=71)&(x<=88))
    lock|=((abs(x-87)<=1)&(z>=3523))|((abs(x-84)<=1)&(z<=3488))
    lock|=((abs(z-3487)<=1)&(x>=71)&(x<=85))
    lock|=((x<=83)&(z>=3552)) | (x<=5)
    ground=view==9
    y=ground.argmax(1)+60
    occupied=(np.arange(60,86)[None,:,None]>y[:,None,:])&~np.isin(view,(0,*HERBS))
    head=np.where(occupied.any(1),occupied.argmax(1)+57,84)
    proposed=np.rint(top+.23*np.cos(x*.42-z*.19)+.11*np.sin(z*.47)).astype(int)
    proposed=np.where((ground.sum(1)==1)&~lock,np.minimum(proposed,head),y)
    cap=np.maximum(proposed,y)
    for line in (cap,cap[::-1],cap.T,cap.T[::-1]):
        for j in range(1,len(line)):
            np.minimum(line[j],line[j-1]+1,out=line[j])
    for j,i in zip(*np.where(cap>y)):
        a,b=int(y[j,i])-60,int(cap[j,i])-60
        plant=int(view[j,a+1,i])
        if plant not in (0,*HERBS) or np.any(view[j,a+2:b+2,i]):
            raise ValueError(('西来水坡面占位',i,j+3470))
        view[j,a:b,i]=10
        view[j,b:b+2,i]=(9,plant)

def apply(A,low,ox=0,oz=0):
    if ox!=0 or oz>3470 or low>60 or A.shape[2]<187 or A.shape[0]+oz<3625 or A.shape[1]+low<86:
        raise ValueError("西来水短口需含西界的局部窗")
    region=A[3470-oz:3625-oz,60-low:86-low,-ox:187-ox]
    original=region.copy()
    bank(region)
    count=0
    for x,y,z in STEPS:
        if A[z-oz,y-low,x-ox]==13998:
            continue
        if tuple(A[z-oz,y-low-1:y-low+1,x-ox])!=(9,0):
            raise ValueError(('散石位置已变',x,y,z))
        A[z-oz,y-low-1:y-low+1,x-ox]=(10,13998)
        if not (3470<=z<3625 and x<187):
            count+=2
    return count+int(np.count_nonzero(region!=original))
