from hunt import *
from lionlens import shoot,eye
from PIL import Image
from fountainfit import comps
def raw_rows(g):
 b,k,m,p,s,q=map(np.array,zip(*g['rows']))
 A=Rotation.from_quat(q).as_matrix()
 c=p+V(g['anchors'])[b]+(A@(s*.5)[...,None]).squeeze(-1)
 return b,k,m,c,s*.5,A.transpose((0,2,1))
def hand(r,sides,center=None):
 b,k,m,c,h,rot=r
 test=np.isin(b,sides)
 c=c[test]-V(anchors[sides[0]] if center is None else center)
 color=[list(bytes.fromhex(palette[j][1]))for j in m[test]]
 return np.ascontiguousarray(np.column_stack([c,h[test],rot[test].reshape((-1,9)),np.array(color)*.745]),'d')
def shot(r,sides,az,tilt,focus,span,w,h,dist,samples=1,bg=(224,215,199)):
 M=hand(r,sides)
 arr,idx=shoot(M,eye(az,tilt,focus,span,w,h,dist),w,h,samples,4)
 return Image.alpha_composite(Image.new('RGBA',(w,h),bg+(255,)),Image.fromarray(arr)).convert('RGB')
def test(r):
 b,k,m,c,h,rot=r
 for j in np.unique(b):
    idx=np.nonzero(b==j)[0]
    N,lab,main,L,U=comps(c[idx],h[idx],rot[idx])
    print(j,len(idx),N, (L.min(axis=0)-V(anchors[j])).round(2).tolist(),(U.max(axis=0)-V(anchors[j])).round(2).tolist(),
          [(int(k[idx[q[0]]]),len(q),(c[idx[q[0]]]-V(anchors[j])).round(2).tolist())for u in range(N)if u!=main for q in [np.where(lab==u)[0]]][:7])
if __name__=='__main__':
 raw=assemble('final' not in sys.argv)
 r=raw_rows(raw)
 target=ROOT/'tmp'/'hunt50';target.mkdir(exist_ok=True)
 if 'mesh'in sys.argv:test(r)
 if 'deer' in sys.argv:
    a=Image.new('RGB',(1340,600))
    for j,az in enumerate([90,46,0]):a.paste(shot(r,[0],az,3,[0,6.58,.28],14.25,446,600,36,2),(j*446,0))
    a.save(target/'deer.png')
 if 'hound' in sys.argv:
    a=Image.new('RGB',(1440,670))
    for j,n in enumerate([1,2,3,4,5,7]):a.paste(shot(r,[n],(88 if n<6 else 90),6,[0,2.65,0],6.45,480,335,38,2),((j%3)*480,(j//3)*335))
    a.save(target/'hound.png')
 if 'beast' in sys.argv:
    a=Image.new('RGB',(1160,400))
    for j,az in enumerate([90,145]):a.paste(shot(r,[11],az,8,[0,3.,0],7.4,580,400,34,2),(j*580,0))
    a.save(target/'beast.png')
 if 'fish' in sys.argv:
    a=Image.new('RGB',(1200,420))
    for j,az in enumerate([90,12,126]):a.paste(shot(r,[14],az,22 if j<2 else 66,[0,.52,.051],3.25,400,420,8,3),(j*400,0))
    a.save(target/'fish.png')
 if 'all' in sys.argv:
    for j,az in enumerate([90,119,90]):
        a=shot(r,list(range(len(anchors))),az,[7,12,63][j],[0,9.4 if j!=2 else 2,1],30 if j<2 else 34,1584,626 if j!=2 else 776,86,2)
        a.save(target/('all'+str(j)+'.png'))
