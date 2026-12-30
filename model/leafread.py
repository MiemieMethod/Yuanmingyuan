"""Read a rectangular viewport on a source PDF in the local research workspace."""
from research import pdf,present,fitz,ROOT,OUT
import json,sys,re
def window(i,p,tag,u,v,U,V,width,reference_width=1250):
    assert re.fullmatch('[a-z0-9_-]+',tag)
    page=pdf(i)[p-1]
    k=page.rect.width/reference_width
    area=fitz.Rect(u*k,v*k,U*k,V*k)&page.rect
    scale=width/area.width
    page.get_pixmap(clip=area,matrix=fitz.Matrix(scale,scale),alpha=False).save(str(OUT/f'{tag}.jpg'),jpg_quality=97)
def show(rows):
    for r in rows:
        if (ROOT/'PAUSE').exists():break
        if len(r)==3:present(*r)
        else:window(*r)
if __name__=='__main__':show(json.loads(sys.argv[1]))
