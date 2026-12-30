"""Colour a fresh orthographic render of our own Java blocks, in the native map palette."""
from pathlib import Path
import sys,numpy as np,cv2
from scipy.spatial import cKDTree
from PIL import Image
from mapitems import palette,tolab
from compose import check
def pigments(a,style):
    src=a.astype('f4')
    if not style:return a
    # Treat surfaces in the turquoise water range as blue-green wash. Keep stone and plant edges.
    r,g,b=src.transpose(2,0,1)
    water=(np.clip((g-r-20)/20,0,1)*np.clip((b-g+12)/10,0,1)*np.clip((150-r)/30,0,1))[:,:,None]
    foliage=(np.clip((g-b-6)/20,0,1)*np.clip((g-r+3)/18,0,1))[:,:,None]
    # Golden silk, brown-black ink and pale mineral greens. Distant roofs slightly lighter.
    v=np.linspace(1,0,len(a),dtype='f4')[:,None,None]
    silk=np.array([244,222,177],dtype='f4')
    ink=np.array([34,29,25],dtype='f4')
    k=.082+v**2*.142
    art=src*(1-k)+silk*k
    art+=foliage*np.array([5,-2,4],dtype='f4')
    glaze=np.array([139,177,162],dtype='f4')+(g[:,:,None]-156)*.8
    art=art*(1-water*.76)+glaze*water*.76
    if style>=2:
        lum=cv2.cvtColor(src,cv2.COLOR_RGB2GRAY)
        # Thin pigment at contour details. Do not emboss the horizon.
        spreads=cv2.GaussianBlur(lum,(5,5),.94)-lum
        art-=np.clip(spreads[:,:,None]*.62,-9,18)
        art=np.maximum(ink,art)
    return np.clip(art,0,255).astype('u1')
def quantize(image,pal,dither):
    lab=tolab(pal)[4:]
    lab[:,0]*=.98
    tree=cKDTree(lab)
    rows=[]
    # The diagonal of this threshold cell never coincides with 128-pixel sheet edges.
    rng=np.random.default_rng(1704)
    m=np.array([[0,2],[3,1]],dtype='f4')
    for _ in range(3):m=np.block([[m*4,m*4+2],[m*4+3,m*4+1]])
    rr=np.tile((m+.5)/256,(48,144))
    rr=(rr*.75+rng.random(rr.shape)*.25).astype('f4')
    for y in range(0,768,32):
        check()
        q=tolab(image[y:y+32])
        q[:,0]*=.98
        _,idx=tree.query(q,k=8,workers=3)
        u=idx[:,0]
        if dither:
            p=lab[u];err=q-p
            d=lab[idx[:,1:]]-p[:,None]
            sq=np.sum(d*d,axis=2)+.001
            amount=np.clip((d*err[:,None]).sum(2)/sq,0,.49)
            score=np.square(err[:,None]-d*amount[:,:,None]).sum(2)+sq*.085*amount*(1-amount)
            n=np.arange(len(q));t=np.argmin(score,axis=1)
            amount=amount[n,t]
            use=(amount*dither>rr[y:y+32].ravel())&(score[n,t]<np.sum(err*err,axis=1))
            u=np.where(use,idx[n,t+1],u)
        rows.append((4+u).astype('u1').reshape(-1,2304))
    return np.vstack(rows)
def main(n,styles):
    cv2.setNumThreads(3)
    d=Path('tmp/map'+n)
    src=np.array(Image.open(d/'上苑全景.png').convert('RGB'))
    assert src.shape==(768,2304,3)
    pal=palette()
    for i in styles:
        check()
        ids=quantize(pigments(src,i),pal,0 if not i else .88)
        assert ids.min()>=4 and ids.max()<=247
        np.save(d/('ink%d.npy'%i),ids)
        im=Image.fromarray(pal[ids])
        im.save(d/('ink%d.png'%i),compress_level=6)
        im.resize((1152,384),Image.Resampling.LANCZOS).save(d/('inspect%d.png'%i))
        print('Native map pigments',i,len(np.unique(ids)),flush=True)
if __name__=='__main__':main(sys.argv[1],list(map(int,sys.argv[2:])))
