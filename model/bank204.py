"""藻园北西垣临汊山口。只分开横屋东侧误接的两段坡脚，过水和垣脚不动。"""
import numpy as np

NAME = '藻园北西垣临汊山口'
POINT = (141,2156)
# 内坡中心点、地表上层和中心带半宽。接北来岗的南转与南岗的北头。
AXIS = ((98,2128,69,2),(110,2128,69,4),(118,2133,70,4),
        (122,2141,70,4),(125,2149,70,4),(133,2154,70,3),
        (143,2158,70,4),(154,2160,69,3),(161,2162,69,2),(170,2163,69,1))
HERB=(2005,2006,2075,2077,2078,2083,2085,2088)
STONES=((111,70,2133),(115,70,2129),(149,70,2160),(149,70,2158),(172,69,2163),(174,69,2162))
CASES=[('enclosure',NAME,x,z)for z in (2129,2160) for x in (112,143,174) if z==2160 or x!=174]

def sculpt(A,low,ox=0,oz=0):
    # 按折线分段内插槽线与坡宽，距山口越远削减越少。两侧与原坡合坡。
    B=A[2114-oz:2180-oz,62-low:78-low,95-ox:181-ox]
    if B.shape!=(66,16,86):raise ValueError(B.shape)
    if (B[:,-1,:]==9).any():raise ValueError('顶层异常')
    z,x=np.mgrid[2114:2180,95:181]
    h=77-(B[:,::-1,:]==9).argmax(1)
    h[~(B==9).any(1)]=62
    aim=h.astype(float)
    for (a,b,y,w),(c,d,u,t) in zip(AXIS,AXIS[1:]):
        v=np.clip(((x-a)*(c-a)+(z-b)*(d-b))/((c-a)**2+(d-b)**2),0,1)
        r=np.hypot(x-a-(c-a)*v,z-b-(d-b)*v)
        aim=np.minimum(aim,y+(u-y)*v+np.maximum(r-w-(t-w)*v,0)*.38)
    ht=np.maximum(h-4,np.rint(aim).astype(int))
    ht[(x<=99)|(z<=2120)|(x>=171)]=h[(x<=99)|(z<=2120)|(x>=171)]
    # 保留原树、树下土托，末端不进入驳岸。控制与外缘接缝最多一级。
    j,i=np.where(h>65)
    fixed=~np.isin(B[j,h[j,i]-61,i],(0,)+HERB)
    ht[j[fixed],i[fixed]]=h[j[fixed],i[fixed]]
    for l in range(6):
        p=np.pad(ht,1,mode='edge')
        t=np.maximum.reduce([p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]])
        ht=np.minimum(h,np.maximum(ht,t-1))
    changes={}
    for j,i in zip(*np.where(ht<h)):
        old=int(h[j,i]);new=int(ht[j,i])
        col=B[j,:,i]
        plant=int(col[old-61])
        assert plant in (0,)+HERB
        for yy in range(new-2,old+2):
            src=int(col[yy-62])
            dst=10 if yy<new else 9 if yy==new else plant if yy==new+1 else 0
            if src!=dst:
                assert src in (0,1,9,10)+HERB,(int(x[j,i]),yy,int(z[j,i]),src)
                changes[int(x[j,i]),yy,int(z[j,i])]=(src,dst)
    # 只在原坡陡落处垫六个下半石，沟沿最后两块均留在原水面之外。
    for cx,cy,cz in STONES:
        for Y,base,after in ((cy-1,9,10),(cy,0,13998)):
            key=(cx,Y,cz)
            v=int(A[cz-oz,Y-low,cx-ox])
            if v==after and key not in changes:continue
            if changes.get(key,(v,v))[1]!=base:raise ValueError((key,v))
            changes[key]=(v,after)
    return changes

def apply(A,low,ox=0,oz=0):
    changes=sculpt(A,low,ox,oz)
    if len(changes) not in (0,6492):
        raise ValueError((NAME,'校验原坡与草木',len(changes)))
    for (x,y,z),(src,dst) in changes.items():
        A[z-oz,y-low,x-ox]=dst
    return len(changes)
