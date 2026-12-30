from cascade import *
from PIL import Image
import ctypes
def shoot(M,lens,w,h,samples=1,lobes=4):
    check()
    buf=np.zeros((h,w,4),'u1')
    depth=np.full((h,w),-1,'i4')
    lib=ctypes.CDLL(str(ROOT/'tmp/glass_cascade52.dll'))
    par=np.ascontiguousarray(lens,'d');assert len(par)==10
    ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
    assert M.ndim==2 and M.shape[1]==18
    lib.project52.restype=None
    lib.project52(ptr(M),len(M),w,h,ptr(par),ptr(buf),ptr(depth),samples,lobes)
    assert int(depth.max())<len(M)
    return buf,depth
def get(k):return json.loads((work/(k+'.json')).read_text('utf8'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def readback():
    source=work/'readback.npy'
    assert sha(source)==get('mesh')['raw']
    t=np.load(source,allow_pickle=False)
    assert t.shape==(7954,16)
    idx,b,g,m=t[:,:4].astype(int).T
    c,h=t[:,4:7],t[:,7:10]
    r=Rotation.from_quat(t[:,10:14]).as_matrix().transpose(0,2,1)
    colors=np.array([list(bytes.fromhex(palette[n][1]))for n in m])
    return c,h,r,colors,g,t[:,14].astype(int)
def main():
    c,h,r,colors,g,lv=readback()
    dest=work/'profiles';dest.mkdir(exist_ok=True)
    spec=[]
    def plate(key,az,tilt,center,span,w,hgt,hide=(),ref=False,bg=(23,44,50,255),level=0):
        check()
        p=~np.isin(g,hide)
        if level:p&=(lv==0)|(lv>=level)
        M=np.ascontiguousarray(np.column_stack([c[p],h[p],r[p].reshape((-1,9)),colors[p]*.773]),'d')
        lens=[az*pi/180,tilt*pi/180,0.,110.,hgt/span,w*.5,hgt*.5,*center]
        if ref:lens[4:7]=[scale,672.5,676.]
        im,idp=shoot(M,lens,w,hgt,3 if ref else 2,4)
        a=Image.alpha_composite(Image.new('RGBA',(w,hgt),bg),Image.fromarray(im)).convert('RGB')
        file=dest/(key+'.webp')
        a.save(file,quality=96,method=5)
        item=dict(key=key,lens=lens,size=[w,hgt],sha=sha(file),seen=int((idp>=0).sum()),rows=int(p.sum()),hidden=list(hide))
        if ref:
            piece=np.full_like(idp,-1)
            use=idp>=0;piece[use]=np.flatnonzero(p)[idp[use]]
            item['tags']=[[v['label'],int(piece[round(v['model'][1]),round(v['model'][0])])]for v in get('fit')['marks']]
            item['visible']=sorted(set(g[piece[use]].tolist()))
        spec.append(item)
        print(key,a.size,round((idp>=0).sum()/idp.size,3),flush=True)
    dry=range(12,16)
    for k,hidden in [('align',()),('alignDry',dry)]:plate(k,90,0,[0,20.5,0],1404/scale,1310,1404,hidden,True,(222,216,196,255))
    plate('whole',108,8.3,[0,18.9,2.63],42.4,1310,1210)
    plate('west',53,14,[-11.08,16.73,1.481],32.76,926,1384,dry)
    plate('pendant',91,0,[0,29.62,0],19.75,1240,1408,dry)
    plate('mask',102,7,[0,20.4,.122],3.45,1310,890,dry)
    plate('lion',71,7,[0,20.18,.297],3.47,1240,890)
    plate('fan',123,14,[10.089,7.95,3.233],9.055,1060,784,dry)
    plate('seven',126,17,[0,10.311,5.72],24.177,971,1134)
    plate('dry',126,17,[0,10.311,5.72],24.177,971,1134,dry)
    plate('slice',167,0,[0,10.877,6.02],23.993,1216,1072,[i for i in range(10)])
    plate('fall',90,90,[0,0,6.233],18.47,1184,990,[i for i in range(10)])
    assert min(a['seen']for a in spec)>5000
    save(work/'profiles.json',spec)
if __name__=='__main__':main()