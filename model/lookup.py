"""Locate original evidence. OCR from vertical manuscript pages is only a locator, not a transcript."""
from research import *
import re,unicodedata
CORPUS=[0,1,2,3,569,572,5,571,570,4,6,152,150,207,568,58,59,199,200,201,202]
def more():
    order=[58,59,150,207,568,199,200,201,202]
    jobs=[(i,p,min(p+14,int(D[i]['页数'])+1)) for p in range(1,1600,14) for i in order if int(D[i]['页数'])>=p]
    with ProcessPoolExecutor(8,initializer=init) as ex:
        todo={ex.submit(recognize,j):j for j in jobs}
        for future in as_completed(todo):
            r=future.result()
            if r=='PAUSE':
                for f in todo:f.cancel()
                break
            print(r,flush=True)
def find(expr,order=CORPUS,pad=40,maxout=50):
    n=0
    for i in order:
        for f in sorted((OUT/str(i)).glob('*.txt')):
            t=unicodedata.normalize("NFKC",f.read_text(encoding='utf8'))
            t=re.sub(r'\s+', '',t)
            matches=list(re.finditer(expr,t))
            if matches:
                for m in matches[:2]:
                    yield i,int(f.stem),t[max(0,m.start()-pad):m.end()+pad]
                    n+=1
                    if n>=maxout:return
if __name__=='__main__':
    if sys.argv[1]=='more':more()
    else:
        for i,k,t in find(sys.argv[1], [int(i)for i in sys.argv[2:]]or CORPUS):
            print(f'{i} · {k}  {t}')
