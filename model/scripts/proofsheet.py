"""Build contact proofs for block renderer outputs."""
from pathlib import Path
import numpy as np,cv2,json,sys
base=Path(sys.argv[1]); w=int(sys.argv[2])if len(sys.argv)>2 else 304;h=round(w*.625)
def dec(p):
    return cv2.imdecode(np.fromfile(p,'uint8'),1)
def save(p,im):
    cv2.imencode('.jpg',im,[1,94])[1].tofile(p)
lookup={int(f.stem):f for f in base.glob('*.webp')if f.stem.isnumeric()}
ids=sorted(lookup)
for part in range(0,len(ids),20):
    if Path('PAUSE').exists():break
    sl=ids[part:part+20]
    rows=(len(sl)+3)//4
    tile=np.full((rows*(h+3),4*(w+3),3),23,'uint8')
    for j,i in enumerate(sl):
        a=cv2.resize(dec(lookup[i]),(w,h),interpolation=cv2.INTER_AREA)
        cv2.rectangle(a,(0,0),(38,20),(26,26,26),-1)
        cv2.putText(a,f'{i:03}',(4,15),cv2.FONT_HERSHEY_SIMPLEX,.49,(230,233,255),1,cv2.LINE_AA)
        y=j//4*(h+3);x=j%4*(w+3);tile[y:y+h,x:x+w]=a
    save(base/f'proof{1+part//20}.jpg',tile)
