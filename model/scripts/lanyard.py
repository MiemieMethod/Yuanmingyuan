"""兰亭南院。两张地盘的图线量值，与交付区块实际柱线核对。"""
from lanplate import ROOT,work,save,sha,check
from sources import SRC
from volume import Volume
from PIL import Image
import pymupdf as f,numpy as np,sys,csv,io
def main(src,tag):
    check()
    grid=Volume(1694,67,1390,1746,88,1430,src,tag)
    def posts(z):return [x for x in range(1697,1745)if [grid.block(x,y,z) for y in range(70,75)]==['andesite','stripped_spruce_log','stripped_spruce_log','spruce_planks','dark_oak_log']]
    deck=posts(1395)
    assert deck==posts(1405)==[1710,1716,1724,1730],deck
    sides=posts(1408)
    assert sides==posts(1424)==[1700,1708,1732,1740],sides
    lines=[z for z in range(1407,1426)if set(sides)<=set(posts(z))]
    assert lines==[1408,1413,1419,1424]
    span=lambda a:(a[3]+a[2]-a[1]-a[0])/2
    width=deck[-1]-deck[0]
    assert span(sides)==32
    table=list(csv.DictReader((ROOT/'atlas/卷册校验.csv').open(encoding='utf-8-sig')))
    cards=[]
    with f.open(SRC/table[0]['档案'])as book:
        for num,label,w,box,panels in [
            (191,'样 1704',16200,[15420,9420,16200,10270],[(260,300,[(534,570),(578,616),(634,671),(683,720)]),(338,454,[(465,498),(519,547),(694,732),(749,778)])]),
            (217,'样 1203',21500,[20500,12360,21500,13260],[(280,336,[(550,581),(603,637),(643,668),(690,720)]),(369,510,[(470,511),(535,574),(710,746),(767,801)])])]:
            check()
            page=book[num-1]
            s=w/page.rect.width
            pic=page.get_pixmap(matrix=f.Matrix(s,s),clip=f.Rect([k/s for k in box]),alpha=False)
            assert list(pic.irect)==box
            im=Image.frombytes('RGB',(pic.width,pic.height),pic.samples)
            ref=work/f'yard{num}.webp'
            im.save(ref,quality=92)
            def extract(img):
                arr=np.asarray(img.convert('L'),float)
                pts=[];allpts=[]
                for j,k,marks in panels:
                    for delta in [-6,0,6]:
                        cut=arr[j+delta:k+delta,:].mean(axis=0)
                        for b in (4,6,8):
                            response=np.convolve(cut,np.ones(b)/b,mode='same')
                            points=[lo+int(response[lo:hi].argmin())for lo,hi in marks]
                            allpts.append(points)
                            if b==6 and delta==0:pts.append(points)
                results=[width*span(B)/(A[3]-A[0])for A in allpts[:9] for B in allpts[9:]]
                return pts,min(results),max(results)
            pts,lo,hi=extract(Image.open(ref))
            raw,ri,rj=extract(im)
            a,b=pts
            centers=[sum(b[:2])/2,sum(b[2:])/2]
            scale=width/(a[-1]-a[0])
            conversion=span(b)*scale
            print(label,pts,'raw',raw,'delta',conversion-span(sides),'range',min(lo,ri),max(hi,rj))
            assert abs(conversion-span(sides))<2 and abs(conversion-48)>14
            cards.append(dict(num=num,title=label,width=w,box=box,points=pts,raw=raw,parameters=panels,span=conversion,centers=centers,
                scale=scale,sensitivity=[min(lo,ri),max(hi,rj)],sha=sha(ref.read_bytes()),image=ref.name,rawRGB=sha(im.tobytes())))
    save(work/'yard.json',dict(plates=cards,grid=grid.report(),north=deck,sides=sides,step=lines,span=span(sides),width=width))
    print('PASS Lanting courtyard 2 20 32',grid.sha)
if __name__=='__main__':main(*sys.argv[1:])
