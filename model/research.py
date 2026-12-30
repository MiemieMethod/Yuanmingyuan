"""Local analysis helpers. Temporary OCR is used to locate an image, never as proof of a dimension."""
import os,sys, csv, time
from pathlib import Path
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_MAX_THREADS'):os.environ[key]='1'
from sources import ROOT,SRC,fitz
import numpy as np
from concurrent.futures import ProcessPoolExecutor,as_completed
from functools import lru_cache
D=list(csv.DictReader((ROOT/'atlas'/'资料目录.csv').open(encoding='utf-8-sig')))
OUT=ROOT/'tmp'/'read'
OUT.mkdir(parents=True,exist_ok=True)
@lru_cache(6)
def pdf(i):return fitz.open(str(SRC/D[i]['档案']))
def pages(i,pg,w=1200):
    page=pdf(i)[pg-1]
    s=w/page.rect.width
    return page.get_pixmap(matrix=fitz.Matrix(s,s),alpha=False)
def present(i,pg,w=1200):
    pix=pages(i,pg,w)
    pix.save(str(OUT/f'{i}-{pg}.jpg'),jpg_quality=93)
def sheet(i,pg0,count=20,ncol=5,w=300,h=375):
    k=pdf(i)
    board=fitz.open()
    pg=board.new_page(width=w*ncol,height=h*((count+ncol-1)//ncol))
    for j in range(count):
        p=pg0+j
        if p>len(k):break
        x,y=j%ncol*w,j//ncol*h
        try:
            page=k[p-1]; sc=min((w-6)/page.rect.width,(h-20)/page.rect.height)
            pix=page.get_pixmap(matrix=fitz.Matrix(sc,sc),alpha=False)
            pg.insert_image(fitz.Rect(x+3,y+16,x+w-3,y+h-3),pixmap=pix)
        except Exception as err: print(i,p,err)
        pg.insert_text((x+5,y+13),f'#{i}   /   {p}',fontsize=12,color=(0.65,.12,.1))
    pg.get_pixmap().save(str(OUT/f'sheet-{i}-{pg0}.jpg'),jpg_quality=90)
    board.close()
def init():
    global OCR
    import cv2
    cv2.setNumThreads(1)
    from rapidocr_onnxruntime import RapidOCR
    OCR=RapidOCR(intra_op_num_threads=1,inter_op_num_threads=1,use_cls=False,det_limit_side_len=880,rec_batch_num=8)
def recognize(batch):
    i,a,b=batch
    elapsed=time.perf_counter()
    dst=OUT/str(i)
    dst.mkdir(parents=True,exist_ok=True)
    for p in range(a,b):
        if (ROOT/'PAUSE').exists():return 'PAUSE'
        loc=dst/f'{p:04d}.txt'
        if loc.exists():continue
        try:
            page=pdf(i)[p-1]
            t=page.get_text().strip()
            if len(t)<90:
                pix=pages(i,p,1200)
                img=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,3)
                r,ms=OCR(img[:,:,::-1].copy(),use_cls=False)
                t='\n'.join(s for _,s,score in r or [] if score>.57)
            loc.write_text(t,encoding='utf-8')
        except Exception as err:print('error',batch,p,err,flush=True)
    return (i,a,b,round(time.perf_counter()-elapsed,1))
def scan():
    order=[0,1,2,3,569,572,570,4,5,6,152,571]
    jobs=[(i,1,min(21,int(D[i]['页数'])+1)) for i in order]
    jobs.extend((i,p,min(p+12,int(D[i]['页数'])+1)) for p in range(21,410,12) for i in order if int(D[i]['页数'])>=p)
    with ProcessPoolExecutor(12,initializer=init) as ex:
        todo={ex.submit(recognize,j):j for j in jobs}
        for future in as_completed(todo):
            r=future.result()
            if r=='PAUSE':
                for f in todo:f.cancel()
                break
            print(r,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='ocr':scan()
    elif sys.argv[1]=='sheet':sheet(*map(int,sys.argv[2:]))
    elif sys.argv[1]=='show':present(*map(int,sys.argv[2:]))
