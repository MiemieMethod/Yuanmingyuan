"""将导出版的方块和姿态投影到旧照相机或任意查验机位，保留单像素部件编号。"""
from lion import *
from lioncamera import match,projection
from lionfit import geom
from pathlib import Path
from PIL import Image
import ctypes,os,math
def mesh(g,b):
    rows=[q for q in g['rows']if q[0]==b]
    c,h,r,*_=geom(rows)
    color=[list(bytes.fromhex(g['colors'][v[2]][1]))for v in rows]
    return np.ascontiguousarray(np.column_stack([c,h,r.reshape((-1,9)),color]),'d')
def shoot(M,lens,w,h,samples=1,lobes=4):
    check()
    buf=np.zeros((h,w,4),'u1')
    depth=np.full((h,w),-1,'i4')
    lib=ctypes.CDLL(str(ROOT/'tmp/lens47.dll'))
    par=np.ascontiguousarray(lens,'d');assert len(par)==10
    ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
    assert M.ndim==2 and M.shape[1]==18
    lib.project47.restype=None
    lib.project47(ptr(M),len(M),w,h,ptr(par),ptr(buf),ptr(depth),samples,lobes)
    assert int(depth.max())<len(M)
    return buf,depth
def relic():
    return match(3.,3.9)['stats'][:7]+[0.,2.55,0.]
def eye(az,tilt,focus,span,width,height,dist=12):
    return [math.radians(az),math.radians(tilt),0.,dist,dist*height/span,width*.5,height*.5,*focus]
if __name__=='__main__':
    g=json.loads(model.read_text('utf8'))
    import math
    entries=[
      ('test',0,relic(),1036,1040),('male',0,eye(90,3,[0,2.52,0],5.92,870,980),870,980),
      ('female',1,eye(107,9,[0,2.52,0],5.95,870,980),870,980),
      ('rear',1,eye(-74,11,[0,2.51,0],6.12,870,980),870,980),
      ('ball',0,eye(41,12,[-.5,1.89,1.24],2.47,990,820,5),990,820),
      ('baby',1,eye(114,9,[.6,1.78,1.22],1.85,990,820,4),990,820),
      ('head',0,eye(63,-12,[0,4.12,.36],2.463,990,948,5),990,948)]
    for k,b,view,w,h in entries:
        if len(sys.argv)>1 and k not in sys.argv[1:]:continue
        pic,ids=shoot(mesh(g,b),view,w,h,1,4)
        work.mkdir(exist_ok=True,parents=True)
        # 素纸背景用于白底印本比对。
        pic[ids<0]=[245,242,230,255]
        Image.fromarray(pic[:,:,:3]).save(work/(k+'.webp'),quality=95)
        print(k,len(np.unique(ids)),int((ids>=0).sum()))
