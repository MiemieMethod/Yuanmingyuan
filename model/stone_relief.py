"""Project three surviving reliefs onto Minecraft Java 1.20.1 MapColor IDs.
Input is the user's book, volume 152 / file page 70, legends 1 and 2, and volume 570 / file page 126.
No inferred signature or seal. All coordinates are PDF points at zero rotation.
"""
from research import pdf,fitz
from mapitems import palette
import numpy as np, cv2
from pathlib import Path
QUAD={
 '翠照': [[52,129.5],[279,129.5],[282.5,230],[48.5,230]],
 '綺交': [[369.82,106.64],[526.66,149.41],[527.85,216.84],[371.6,182.38]]
}
GREYS=np.array([117,87,84,47,85,236,86,91,237,27,45,238,15,88,46,24,89,35,12,25,90,26,13,32,14,33,34],dtype=np.uint8)
def puxiang(tiles=5,returncheck=False):
    """普香界。570 文件页126图，签注2002年摄。沿三字左上至右下取样，右起。
    五张地图保持原有编号，中央约三格半为石额，石质、外框按模型取色。
    """
    assert tiles==5
    p=pdf(570)[125]
    r=p.rect.width/1000
    assert abs(r-.595276)<.0005 and p.rotation==0
    pix=p.get_pixmap(matrix=fitz.Matrix(7,7),clip=fitz.Rect(642*r,465*r,821*r,526*r),
                     colorspace=fitz.csGRAY,alpha=False)
    gray=np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width).astype('f')
    # 匾首、下沿有轻微透视倾斜，取横枋上下线为控制。两边在影中，从三字间距推估。
    control=np.array([[654,476.45],[813,481.25],[813,516.75],[654,512.75]],'f')
    src=control*(r*7)-np.array([pix.x,pix.y],'f')
    dst=np.array([[93,12],[546,12],[546,115],[93,115]],'f')
    m=cv2.getPerspectiveTransform(src,dst)
    t=cv2.warpPerspective(gray,m,(640,128),flags=cv2.INTER_CUBIC)
    blur=lambda a,v:cv2.GaussianBlur(a,(0,0),v)
    # 石面中部受光，界字偏暗。只校平缓变的亮度，保留原字缺笔、磨损。
    y,x=np.indices(t.shape)
    area=(np.abs(y-63.5)<52)&(np.abs(x-319.5)<227)
    # 先裁去上方阴影线，再以反射外推供背景估计，避免明亮框线造成虚横画。
    sm=blur(t[np.clip(y,22,108),x],1.22)
    kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,21))
    ground=blur(cv2.morphologyEx(sm,cv2.MORPH_CLOSE,kernel),5)
    scale=lambda a:np.clip(a,0,1)
    mask=np.minimum.reduce([abs(x-i) for i in [199,323,443]])
    glyph=scale((36-mask)/5)*scale((46-abs(y-65.5))/6)
    shade=np.clip((ground-sm)*np.where(x<250,2.95,2.32)-9,-2,152)*glyph
    # 大块笔划附近保留二阶边缘。去除石面脱离笔画的暗斑，不补写字形。
    n,label,stat,_=cv2.connectedComponentsWithStats((shade>31).astype('u1'))
    keep=(stat[:,cv2.CC_STAT_AREA]>55)
    keep[0]=False
    shade*=scale(blur(cv2.dilate(keep[label].astype('f'),np.ones((5,5),'u1')),1.25)*1.38)
    grain=blur(np.random.default_rng(126).normal(size=t.shape),1.4)*9.
    stamp=127.+grain
    u=x-319.5;v=y-63.5
    rim=np.maximum(abs(u)-226,abs(v)-51)
    stamp[rim<9]=76
    sel=(rim>=0)&(rim<7)
    stamp[sel]=(157+np.clip(-v*.46-u*.07,-28,27)+grain)[sel]
    stamp[area]=(193.+grain-shade)[area]
    lum=palette()[GREYS,0].astype(np.float32)
    enc=GREYS[np.abs(stamp[...,None]-lum).argmin(axis=2)]
    return enc if not returncheck else (enc,t)

def project(text,tiles=3,returncheck=False):
    if text=="普香界":return puxiang(tiles,returncheck)
    assert tiles==3
    p=pdf(152)[69]
    assert abs(p.rect.width-595.276)<.1 and p.rotation==0
    pixels=p.get_pixmap(matrix=fitz.Matrix(4,4),clip=fitz.Rect(36,92,536,253),colorspace=fitz.csGRAY,alpha=False)
    raw=np.frombuffer(pixels.samples,dtype='u1').reshape(pixels.height,pixels.width).astype(np.float32)
    a=np.array(QUAD[text],np.float32)*4-np.array([pixels.x,pixels.y],np.float32)
    w=tiles*128;h=128
    # A two-block-wide cartouche with bare ashlar showing on either side.
    left,top,right,bottom=57.5,11.5,325.5,115.5
    b=np.array([[left,top],[right,top],[right,bottom],[left,bottom]],np.float32)
    trans=cv2.getPerspectiveTransform(a,b)
    tablet=cv2.warpPerspective(raw,trans,(w,h),flags=cv2.INTER_CUBIC)
    def smooth(a,q):return cv2.GaussianBlur(a,(0,0),q)
    t=smooth(tablet,.82)
    y,x=np.indices((h,w))
    # Reserve the centre, including nearly all of each inscription, for photographed relief.
    # Only a low-frequency illumination trend is removed. No OCR input is involved.
    cx=191.5;cy=63.5
    u=(x-cx)/140;v=(y-cy)/59
    def rim(u,v,n):return (abs(u)**n+abs(v)**n)**(1./n)
    r=rim(u,v,2.52)
    thumb=smooth(t,5.5);gain=2.4 if text=='翠照' else 3.35
    shadow=(t-thumb)*gain
    base=153.+np.clip((thumb-105)*.044,-4,4)
    stone=base+shadow
    n=smooth(np.random.default_rng(167).normal(size=r.shape),.8)*5.6
    stamp=128.+n
    edge=np.clip((y-cy)/23+(x-cx)/84,-2,2)
    stamp[r<1.]=75+n[r<1.]
    stamp[r<.972]=(152-18*edge+n)[r<.972]
    stamp[r<.928]=(153+n)[r<.928]
    field=rim(u/.777,(v-.011)/.59,2.43)
    if text=='綺交':field=rim((u+.015)/.77,(v-.048)/.60,2.48)
    # Keep photographed strokes clear of the surrounding earth and the lower lip.
    # Weight the two glyphs independently; there is a substantial blank between them.
    scale=lambda a:np.clip(a,0.,1.)
    if text=='翠照':
        glyph=scale((23-np.minimum(abs(x-151.5),abs(x-230.0)))/4)*scale((26-abs(y-63.1))/3.2)
    else:
        glyph=scale((22.5-np.minimum(abs(x-152.),abs(x-229.)))/4)*scale((24.6-abs(y-63.1))/3.8)
    # Suppress undirected grain, retain the two edges of each relief stroke.
    glyph=smooth(glyph,1.65)
    detail=scale((np.abs(shadow)-7)/41)
    f=scale((.964-field)/.119)*(.11+.89*glyph)*(.32+.68*detail)
    stamp=stamp*(1-f)+stone*f
    sel=(field>.957)&(field<1.028)
    stamp[sel]=(136-32*edge+n)[sel]
    sel=(field>=1.028)&(field<1.055);stamp[sel]=(140+16*edge+n)[sel]
    grey=palette()[GREYS,0].astype(np.float32)
    enc=GREYS[np.abs(stamp[...,None]-grey).argmin(axis=2)]
    return enc if not returncheck else (enc,tablet)
if __name__=='__main__':
    from PIL import Image
    import sys
    out=Path(sys.argv[1])
    codes=np.concatenate([project(c)for c in QUAD])
    print('MapColor',codes.shape,len(np.unique(codes)),int(codes.min()),int(codes.max()))
    Image.fromarray(palette()[codes]).resize((1152,768),Image.Resampling.NEAREST).save(out)
