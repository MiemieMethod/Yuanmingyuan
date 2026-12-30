"""Convert the two user-supplied Qing painting cycles into portable Java map cards.
No comparison image substitutes for the late-Qing building model."""
from pathlib import Path
import numpy as np
import cv2, json, sys, os, hashlib, csv, io
from PIL import Image, ImageDraw, ImageFont
from compose import check
from mapitems import palette,table,give,encode
from stage import ROOT,CACHE
from concordance import table as index
from boards import read,dump
from anvil import WORLD
from nbtlib import Byte,ByteArray,Int as I,Compound as C,List as L,String as S
import nbtlib as nb
cv2.setNumThreads(1)
src=ROOT/'tmp'/'albums22'
sha=lambda b:hashlib.sha256(b).hexdigest()
def readleaf(num,leaf):
    from research import pages
    p=pages(num,leaf,1880 if num==58 else 1180)
    return np.frombuffer(p.samples,dtype='u1').reshape(p.height,p.width,3)
def painting(rgb,name):
    h,w,_=rgb.shape
    if name=='绢本':
        # Paintings are on the right-hand leaf of every opening. Keep the seals within the leaf.
        left,top,right,bottom=.502,.127,.956,.936
    else:
        # Preserve the painted border, with a slim margin beyond it.
        left,top,right,bottom=.076,.053,.924,.936
    roi=rgb[round(top*h):round(bottom*h),round(left*w):round(right*w)]
    side=max(roi.shape[:2]);a,b=roi.shape[:2]
    # Extend only the neutral paper outside the boundaries, without stretching either original.
    frame=np.empty((side,side,3),'u1')
    frame[:]=[226,213,182]if name=='绢本'else[223,214,198]
    y=(side-a)//2;x=(side-b)//2
    frame[y:y+a,x:x+b]=roi
    return cv2.resize(frame,(128,128),interpolation=cv2.INTER_AREA)

def paint():
    check()
    source=[]
    meta=[]
    for item in index():
        check()
        k=item['view']
        st=128 if k==28 else item['no']
        for num,name,leaf in [(58,'绢本',item['silk']),(59,'水粉',item['gouache'])]:
            pic=readleaf(num,leaf)
            a=painting(pic,name)
            assert a.shape==(128,128,3)
            assert not any(np.array_equal(a,x)for x in source)
            source.append(a)
            meta.append(dict(view=k,title=item['title'],station=st,book=num,name=name,leaf=leaf,side='右幅'if num==58 else '画心',order=k if num==58 else item['order'],original=sha(a.tobytes())))
        if k%5==0:print('读图',k,flush=True)
    np.save(src/'source.npy',np.stack(source),allow_pickle=False)
    dump(src/'leaf.json',meta)
    color()
def color():
    check()
    raw=np.load(src/'source.npy',allow_pickle=False)
    p=palette()
    legal=Image.new('P',(16,16))
    pal=(np.concatenate([p[4:],np.repeat(p[4:5],12,0)]).ravel()).tolist()
    legal.putpalette(pal)
    coded=[];samples=[]
    for i,im in enumerate(raw):
        check()
        # Reduce fine features at map scale, then use only the game's actual MapColor entries.
        edge=cv2.GaussianBlur(im,(5,5),.9)
        rgb=np.clip(im.astype('f')*1.38-edge.astype('f')*.38,0,255).astype('u1')
        paint=Image.fromarray(rgb,'RGB').quantize(palette=legal,dither=Image.Dither.FLOYDSTEINBERG)
        a=np.minimum(np.asarray(paint).astype('i4'),243)
        a=np.where(np.asarray(paint)>243,4,a+4).astype('u1')
        coded.append(a)
        samples.append(Image.fromarray(p[a]))
    tiles=np.stack(coded)
    assert tiles.shape==(80,128,128)and tiles.min()>=4 and tiles.max()<248
    np.save(src/'maps.npy',tiles,allow_pickle=False)
    for half in range(2):
        sample=Image.new('RGB',(1096,750),'#302b25')
        f=ImageFont.truetype("C:/Windows/Fonts/simkai.ttf",16)
        for j in range(20):
            k=j+half*20;u=(k%4)*274;v=(j//4)*150
            for offset in range(2):sample.paste(samples[k*2+offset],(u+5+130*offset,v))
            ImageDraw.Draw(sample).text((u+6,v+129),f"{k+1:02}  "+index()[k]['title'],font=f,fill='#f8e9be')
        sample.save(src/f'画额{half}.png')
    print('原版地图',len(tiles),sha(tiles.tobytes()),'平均通道偏差',np.abs(p[tiles].astype('i2')-raw).mean(),flush=True)
if __name__=='__main__'and sys.argv[1]=='paint':paint()
if __name__=='__main__'and sys.argv[1]=='color':color()


def install():
    from ingame import verify_links,pick,heading
    from tour import visible,text,file
    check()
    n=CACHE.name.removeprefix('stage')
    shelf=CACHE/'tablets'
    world=ROOT/'tmp'/('edition'+n)/WORLD
    cal=world/'data'
    info=read(shelf/'installed.json')
    start=info['maps']
    dst=world/'datapacks/three_gardens/data/ymy/functions'
    assert (dst/'dial.mcfunction').exists()
    assert nb.load(cal/'idcounts.dat')['data']['map'] in (start-1,start+79)
    lines=read(src/'leaf.json')
    images=np.load(src/'maps.npy',allow_pickle=False)
    assert len(lines)==80 and len(images)==80 and len(set(x['station']for x in lines))==40
    def save(key,words):
        check()
        file(dst/(key+'.mcfunction'),words)
    def add(key,word):
        path=dst/(key+'.mcfunction')
        words=path.read_text('utf8').splitlines()
        if word not in words:save(key,words+[word])
    manifest=io.StringIO()
    wr=csv.writer(manifest,lineterminator='\n')
    wr.writerow(['图咏序','景名','本子','资料号','文件页','该册画序','取画','站点','地图号','选择指令','领画指令','原版色号 SHA-256'])
    for i,(d,pic) in enumerate(zip(lines,images)):
        check()
        id=start+i
        packed=encode(dict(dimension=S('minecraft:overworld'),xCenter=I(0),zCenter=I(0),scale=Byte(0),trackingPosition=Byte(0),unlimitedTracking=Byte(0),locked=Byte(1),colors=ByteArray(pic.flatten().view('i1')),banners=L[C](),frames=L[C]()))
        fn=cal/f'map_{id}.dat'
        if fn.exists():
            old=nb.load(fn)['data']
            assert old['colors'].tobytes()==pic.tobytes()
        else:packed.save(fn)
        k=d['view']
        assert k==i//2+1 and d['book']==58+i%2
        key=f'album/n{k:02}'
        select='album/'+('s'if d['book']==58 else 'w')+f'{k:02}'
        station=f"s{d['station']:03}"
        title=f"{k:02}  {d['title']} · {d['name']}"
        detail=f"资料 {d['book']} 文件页 {d['leaf']}   第 {d['order']} 幅"
        d.update(map=id,sha=sha(pic.tobytes()),item=select,entry=key)
        wr.writerow([k,d['title'],d['name'],d['book'],d['leaf'],d['order'],d['side'],d['station'],id,'/function ymy:'+key,'/function ymy:'+select,d['sha']])
        save(select,[give(id,title,detail),visible([text(title,'yellow'),pick('看两本',key),pick('去实景',station,'green')])])
    check()
    encode(dict(map=I(start+79))).save(cal/'idcounts.dat')
    assert nb.load(cal/'idcounts.dat')['data']['map']==start+79
    assert len(list(cal.glob('map_*.dat')))==start+80
    (shelf/'四十景对读.csv').write_text(manifest.getvalue(),'utf-8-sig')
    dump(shelf/'albums.json',dict(start=start,last=start+79,amount=80,sha=sha(images.tobytes()),items=lines))
    for i in range(0,80,2):
        s,w=lines[i:i+2]
        k=s['view'];page=(k-1)//10+1
        station=f"s{s['station']:03}"
        key=s['entry']
        assert w['station']==s['station'] and s['title']==w['title']
        q=[heading(f"{k:02}   {s['title']}   ·   两本对读")]
        for d in (s,w):
            q.append(visible([pick('领'+d['name'],d['item'],'yellow'),text(f"  第 {d['order']} 幅   资料 {d['book']} 文件页 {d['leaf']}",'white')]))
        if k==7:q.append(visible([text('对看钟面指针。绢本针尖指向左下。','white'),pick('看钟楼','dial','gold')]))
        if k==5:q.append(visible([text('正殿南侧的池形见早年画本，存档依较晚地盘作石地。','white'),pick('查池址','geo/r0173','gold')]))
        if k==28:q.append(visible([text('到福海以北的安澜园。绮春园另有同名景。','white'),pick('同名异处','s097','gold')]))
        q.append(visible([text('画本早于存档格局。地图各占一格，按需领取。','gray')]))
        q.append(visible([pick('去实景',station,'green'),pick('上景',f'album/n{(k-2)%40+1:02}'),pick('下景',f'album/n{k%40+1:02}'),pick('本卷',f'album/p{page}'),pick('卷首','album','gold')]))
        save(key,q)
        add(station,visible([pick('对读图咏',key,'gold'),text(f"  {k:02}  "+s['title']+'   绢本与水粉本','gray')]))
    root=[heading('圆明园四十景   ·   两本对读'),visible([text('循绢本画序。选择景名后可领画，也可仅到实景。','white')])]
    for j in range(4):
        page=f'album/p{j+1}'
        d=lines[20*j:20*(j+1):2]
        root.append(visible([pick(f'{10*j+1:02} 至 {10*j+10:02}',page),text(d[0]['title']+' 至 '+d[-1]['title'],'white')]))
        q=[heading(f'两本对读   {j+1} / 4')]
        for pair in range(0,10,2):
            q.append(visible([pick(f"{it['view']:02}  {it['title']}",it['entry'],'yellow' if h==0 else 'white')for h,it in enumerate(d[pair:pair+2])]))
        q.append(visible([pick('上卷',f'album/p{(j-1)%4+1}'),pick('下卷',f'album/p{(j+1)%4+1}'),pick('卷首','album','gold'),pick('总目','menu')]))
        save(page,q)
    root.append(visible([pick('走四十景','forty','green'),pick('总目','menu')]))
    save('album',root)
    for topic in ['menu','forty','atlas']:
        add(topic,visible([pick('两本对读','album','gold'),text('绢本四十幅 · 水粉四十幅','gray')]))
    verify_links(dst)
    print('双册已安装',start,start+79,sha(images.tobytes()),flush=True)
if __name__=='__main__'and sys.argv[1]=='install':install()
