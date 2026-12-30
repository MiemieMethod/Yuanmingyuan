"""Painted southern dial of the three-storey clock tower at Ciyun Puhu.
The silk and watercolour show different hands. Only the silk pose is drawn.
The actual clock mechanism, exact numerals and the time shown are unknown.
"""
from PIL import Image,ImageDraw,ImageFont
import math,sys,hashlib
import numpy as np
from pathlib import Path
from mapitems import palette
from compose import check
W,H=896,640
def dial():
    # Direct map pigments. The middle storey looks south: west is to the viewer's left.
    board=Image.new('L',(W,H),57);d=ImageDraw.Draw(board)
    cx,cy=447.5,320
    def ring(r,color,width=1):
        d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=color,width=width)
    def polar(a,r):
        t=math.radians(a)
        return round(cx+math.sin(t)*r),round(cy-math.cos(t)*r)
    def bead(t,r,k,c):
        x,y=polar(t,r)
        d.ellipse((x-k,y-k,x+k,y+k),fill=c)
    for i,(col,w) in enumerate([(106,6),(241,14),(240,3),(146,2)]):
        n=sum([6,14,3,2][:i])
        d.rectangle((n,0,W-1-n,H-1),outline=col,width=w)
    for r,c,k in [(309,240,7),(304,107,8),(299,137,12),(296,242,4),(291,105,5),
                  (287,175,4),(281,105,2),(268,105,3),(264,107,3),(258,240,2),
                  (177,107,4),(172,240,2),(166,105,2),(153,240,1),(145,105,3),(140,241,2)]:
        ring(r,c,k)
    for j in range(60):
        t=6*j
        if j%5==0:
            d.line([polar(t,268),polar(t,282)],175,5)
            bead(t,274,3,107)
        else:bead(t,275,2,105)
    for j,s in enumerate(['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']):
        a=30*j
        letter=Image.new('L',(430,160),0)
        md=ImageDraw.Draw(letter)
        md.fontmode='1'
        md.text((215,80),s,font=ImageFont.truetype('C:/Windows/Fonts/timesbd.ttf',117),anchor='mm',fill=255)
        letter=letter.crop(letter.getbbox())
        glyph=letter.resize((min(102,round(67*letter.width/letter.height*.77)),67),Image.Resampling.NEAREST)
        glyph=glyph.rotate(-a,expand=True,resample=Image.Resampling.NEAREST)
        x,y=polar(a,216)
        board.paste(175,(x-glyph.width//2,y-glyph.height//2,x-glyph.width//2+glyph.width,y-glyph.height//2+glyph.height),glyph)
    # The original hand is broad near its centre. Do not infer a second time-indicating hand.
    a=226
    def pt(r,k=0):
        t=math.radians(a)
        return round(cx+math.sin(t)*r+math.cos(t)*k),round(cy-math.cos(t)*r+math.sin(t)*k)
    def mirror(shape,color):
        d.polygon([pt(r,k)for r,k in shape]+[pt(r,-k) for r,k in shape[::-1]],fill=color)
    mirror([(1,14),(42,13),(83,10),(100,18),(135,17),(156,10),(178,0)],175)
    mirror([(33,4),(80,3),(119,8),(153,0)],107)
    for r,c in [(35,175),(27,107),(18,175),(10,137),(6,242)]:
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c)
    d.ellipse((cx-5,cy-5,cx-1,cy-1),fill=58)
    a=np.asarray(board,dtype=np.uint8)
    assert a.shape==(640,896) and a.min()>=4 and a.max()<248
    return a
def embed(out,plan,maps):
    a=dial();rgb=palette()
    Image.fromarray(rgb[a]).save(out/'刻漏钟盘.png')
    first=plan['last']+1
    assert first==plan['first']+len(maps)
    plan['letterFrames']=len(maps)
    plan['dial']={'first':first,'last':first+34,'count':35,'size':[896,640],'facing':'south','centre':[1334,84,1481],
      'sha256':hashlib.sha256(a.tobytes()).hexdigest(),
      'source':'资料22绢本第七景。资料59文件页47水粉有异。资料5页145、146参照楼层与铜风鸟。罗马刻度细节、读数与设色不确，针向左下取绢本。静态展示。'}
    plan['panels']=[]
    for r in range(5):
        check()
        plan['panels'].append(dict(no=-1,text='刻漏钟盘',p=[1334,86-r,1481],side='south',sid=0,tiles=7,
          base=None,first=first+7*r))
        row=a[r*128:r*128+128]
        for j in range(7):maps.append(row[:,j*128:j*128+128].copy())
    plan['frames']+=35;plan['last']+=35
if __name__=='__main__':
    out=Path('tmp/dial21')
    out.mkdir(exist_ok=True)
    embed(out,dict(first=246,last=245,frames=0),[])
