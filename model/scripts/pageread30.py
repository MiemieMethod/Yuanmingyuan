"""Read local figure pages without altering source material."""
import sys,os
from pathlib import Path
sys.path.insert(0,'.')
from research import pdf,fitz
out=Path('tmp/research30')
out.mkdir(parents=True,exist_ok=True)
for spec in sys.argv[1:]:
    if Path("PAUSE").exists():raise InterruptedError
    args=spec.split(',')
    n,p,w=map(int,args[:3]);key='d%dp%dw%d'%(n,p,w)
    doc=pdf(n)
    page=doc[p-1]
    clip=page.rect
    if len(args)>3:
        x,y,r,b=map(float,args[3:7])
        # In pixels at normalised page width 1000
        clip=fitz.Rect(*(v*page.rect.width/1000 for v in (x,y,r,b)))&page.rect
        key=args[7]
    f=out/(key+'.png')
    if not f.exists():
        s=w/clip.width
        pix=page.get_pixmap(clip=clip,matrix=fitz.Matrix(s,s),alpha=False)
        pix.save(str(f))
    print(key,f.stat().st_size,flush=True)
