from pathlib import Path
import csv,os,hashlib
import pymupdf as fitz
import numpy as np
D=Path(__file__).resolve().parent
catalog=list(csv.DictReader(open('atlas/卷册校验.csv',encoding='utf-8-sig')))
def original(i,p):
    path=Path('references').resolve()/catalog[i]['档案']
    print(path.name,p)
    with fitz.open(path)as doc:
        page=doc[p-1];px=fitz.Pixmap(doc,page.get_images()[0][0])
        print('pdf source',px.width,px.height,px.n)
        return np.frombuffer(px.samples,dtype=np.uint8).reshape(px.height,px.width,px.n)[:,:,:3].mean(2)
# Blocks calibrated on embedded scan. Pixel axes increase east and south.
def score(a,b,axis=0,span=2,cutoff=.24):
 x,y,X,Y=b
 rect=np.maximum(235.-a[y:Y,x:X],0.)
 v=rect.mean(1-axis)
 peaks=sorted((round(t,1),i)for i,t in enumerate(v)if t>cutoff*v.max() and t>=max(v[max(i-span,0):i+span+1]))
 peaks=[((x if axis else y)+i,k)for k,i in sorted(peaks,key=lambda p:p[1])]
 print(b,'x' if axis else 'y',peaks)

a=original(0,220)
for b in [(785,2027,836,2053),(860,2143,890,2160),(857,2076,881,2122),(846,2157,863,2188),(874,2165,898,2200),(780,2191,839,2216),(782,2142,836,2168)]:
 for i in (0,1):score(a,b,i,2,.31)

score(a,(707,1559,872,1582),1,3,.47)
score(a,(805,1490,814,1746),0,3,.32)
score(a,(728,1484,885,1750),0,3,.32)
a=original(152,172)
