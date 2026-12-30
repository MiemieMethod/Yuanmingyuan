from tabletour import out,check,read,target,sys,np,Path
from view import render
import os,math
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
dest=out/'portraits'
def expose(d):
    check()
    idx=d['no']
    eye=np.array(d['view']['place'][:3])+[.5,1.62,.5]
    dis=d['view']['distance']
    fov=min(79,max(17,math.degrees(math.atan2(d['tiles']*1.28,dis))*2.18))
    if d['text'] in ('佳氣迎人','對溪山'):fov=61
    stem=f'{idx:03}'
    render(dest/(stem+'.webp'),eye,target(d),w=1056,h=594,ss=2,fov=fov,radius=max(112,int(3.7*dis)),threads=6)
    return idx
def shoot():
    check()
    dest.mkdir(exist_ok=True)
    rows=read(out/'views.json')
    if len(sys.argv)>1:rows=[d for d in rows if str(d['no'])in sys.argv[1:]]
    with ProcessPoolExecutor(4)as ex:
        for k,idx in enumerate(ex.map(expose,rows)):
            if k%30==0 or k+1==len(rows):print(k+1,len(rows),idx,flush=True)
    check()
    proof(rows)
def proof(rows):
    (out/'proof').mkdir(exist_ok=True)
    for j in range(0,len(rows),36):
        b=Image.new('RGB',(1296,6*124),(30,25,23))
        from PIL import ImageDraw
        for k,d in enumerate(rows[j:j+36]):
            q=d['no']
            f=dest/f'{q:03}.webp'
            with Image.open(f)as im:
                assert im.size==(1056,594)
                im.load()
                x=k%6*216;y=k//6*124
                b.paste(im.resize((214,120),Image.Resampling.LANCZOS),(x,y))
                ImageDraw.Draw(b).text((x+2,y+2),str(q),fill='white',stroke_fill='black',stroke_width=2)
        b.save(out/'proof'/f'plates{j//36:02}.jpg',quality=91)
if __name__=='__main__':shoot()
