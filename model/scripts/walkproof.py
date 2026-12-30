from pathlib import Path
import numpy as np,cv2,json,sys
base=Path('tmp')/('landmark'+sys.argv[1])
rows=json.loads((Path('tmp')/('edition'+sys.argv[1])/'walks.json').read_text('utf8'))
for b in range(2):
    tile=np.full((4*215,3*344,3),22,'uint8')
    for j,r in enumerate(rows[b*4:b*4+4]):
        for k,it in enumerate(r['steps']):
            assert not Path('PAUSE').exists()
            n=it['id'];src=base/f'{n:04}.webp'
            pic=cv2.imdecode(np.fromfile(src,'uint8'),1)
            a=cv2.resize(pic,(340,212),interpolation=cv2.INTER_AREA)
            cv2.rectangle(a,(0,0),(48,20),(26,26,26),-1)
            cv2.putText(a,f'{n:04}',(4,15),cv2.FONT_HERSHEY_SIMPLEX,.5,(230,233,255),1,cv2.LINE_AA)
            y=j*215;x=k*344;tile[y:y+212,x:x+340]=a
    cv2.imencode('.jpg',tile,[cv2.IMWRITE_JPEG_QUALITY,93])[1].tofile(base/f'visitset{b}.jpg')
