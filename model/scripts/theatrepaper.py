from cloudchair import *
from rotundabase import raw
from PIL import Image
import csv
def run():
    plan=json.loads((ROOT/'data/theatre-cards.json').read_text('utf8'))
    cards=[]
    out=work/'paper'
    out.mkdir(exist_ok=True,parents=True)
    for k,title,ch,idx,p,box,rot,cite,cap,pair,room in plan:
        check()
        im=raw(idx,p)
        w,h=im.size
        x,y,X,Y=box
        assert 0<=x<X<=w and 0<=y<Y<=h,(k,im.size)
        im=im.crop(box)
        if rot:im=im.rotate(rot,expand=True)
        f=out/(k+'.webp')
        im.save(f,quality=94,method=4)
        cards.append(dict(key=k,title=title,ch=ch,id=idx,page=p,rect=box,turn=rot,cite=cite,note=cap,pair=pair,room=room,file=f.name,width=im.width,height=im.height,original=[w,h],sha256=sha(f.read_bytes())))
        print(k,im.size)
    save(work/'paper.json',cards)
    print('PASS Theatre sources',len(cards),len(set((k['id'],k['page'])for k in cards)))
if __name__=='__main__':run()
