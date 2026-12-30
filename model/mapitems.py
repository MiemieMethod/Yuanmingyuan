"""Locked, game-native map items. No entities are added to the gardens.
Map 0 is a reduced overview without location tracking. The other maps use exact integer scales.
"""
from pathlib import Path
import math,json,csv
import cv2,numpy as np
import nbtlib
from nbtlib import Compound as C, String as S, List as L, Int as I, Byte, ByteArray
from anvil import VERSION
from stage import ROOT,W,L as LENGTH
from compose import check
from parkmap import colorize,save
from tour import file,jsonstr,visible,text
def palette():
    # Packed map IDs as obtained from the public MapColor function in the installed verifier.
    f=ROOT/'tmp/vanilla/palette.csv'
    if not f.exists():f=ROOT/'data/map-id-colors.csv'
    rows=np.loadtxt(f,delimiter=',',dtype='u1')
    assert len(rows)==248 and np.array_equal(rows[:,0],np.arange(248))
    return rows[:,1:].copy()
def tolab(rgb):
    return cv2.cvtColor(np.ascontiguousarray(rgb.reshape(-1,1,3)),cv2.COLOR_RGB2LAB).reshape(-1,3).astype(np.float32)
def table(inks):
    rgb=np.indices((32,32,32),dtype='u1').reshape(3,-1).T*8+4
    values=tolab(inks)[4:]
    query=tolab(rgb)
    values[:,0]*=.81;query[:,0]*=.81
    match=np.empty(len(query),'u1')
    for x in range(0,len(query),1024):
        cross=query[x:x+1024,None,:]-values[None,:,:]
        match[x:x+1024]=4+np.argmin(np.sum(cross*cross,axis=2),axis=1)
    return match.reshape((32,)*3)
def sample(rgb,x,z,span):
    p=span//2;ox=x-p;oz=z-p
    out=np.empty((span,span,3),'u1');out[:]=(187,196,136)
    u,v=max(ox,0),max(oz,0)
    U,V=min(ox+span,W),min(oz+span,LENGTH)
    out[v-oz:V-oz,u-ox:U-ox]=rgb[v:V,u:U]
    return cv2.resize(out,(128,128),interpolation=cv2.INTER_AREA)
def encode(data):
    # nbtlib writes the same signed binary byte array used by MapItemSavedData.
    return nbtlib.File({'DataVersion':I(VERSION),'data':C(data)},gzipped=True)
def quote(obj):return "'"+jsonstr(obj).replace("\\","\\\\").replace("'","\\'")+"'"
def give(n,name,note):
    title=quote({'text':name,'color':'gold','italic':False})
    lore=quote({'text':note,'color':'gray','italic':False})
    nbt='{map:'+str(n)+',display:{Name:'+title+',Lore:['+lore+']}}'
    record=nbtlib.parse_nbt(nbt)
    assert int(record['map'])==n
    return 'give @s minecraft:filled_map'+nbt+' 1'
def items(world,book,dir_,routes):
    check()
    folder=world/'data';folder.mkdir(exist_ok=True)
    dest=world/'datapacks/three_gardens/data/ymy/functions'
    out=Path(dir_)
    art=np.load(out/'surface.npz')['detail']
    # The two projection layers use the exact grid, with a small amount of tree colour for orientation.
    a=colorize(art,1)
    b=colorize(art,0)
    rgb=cv2.addWeighted(a,.78,b,.22,0)
    del a,b
    pal=palette()
    lut=table(pal)
    meta=[]
    sheets=[]
    def chart(name,x,z,scale,tracked=True,path=None):
        check()
        n=len(meta)
        k=1<<scale
        if not tracked:k=46
        span=128*k
        img=sample(rgb,x,z,span)
        # Emphasise low-contrast buildings at this 128-square resolution.
        soft=cv2.GaussianBlur(img,(3,3),.86)
        img=cv2.addWeighted(img,1.35,soft,-.35,0)
        if not tracked:
            img[:18]=(226,215,176);img[-18:]=(226,215,176)
            cv2.line(img,(5,12),(122,12),(146,113,72),1)
            cv2.line(img,(5,115),(122,115),(146,113,72),1)
            cv2.putText(img,'YUANMING  1860',(9,9),cv2.FONT_HERSHEY_PLAIN,.64,(66,71,63),1)
            cv2.putText(img,'N',(113,10),cv2.FONT_HERSHEY_PLAIN,.73,(95,64,42),1)
            cv2.line(img,(118,14),(118,17),(100,64,44),1)
            cv2.line(img,(12,121),(32,121),(71,64,54),1)
            cv2.line(img,(12,119),(12,122),(71,64,54),1)
            cv2.line(img,(32,119),(32,122),(71,64,54),1)
            cv2.putText(img,'920',(37,124),cv2.FONT_HERSHEY_PLAIN,.54,(66,71,63),1)
        if path is not None:
            xy=np.array([[math.floor((u-x)/k+64),math.floor((v-z)/k+64)] for u,_,v in path['points']],dtype='i4')
            assert xy.min()>=1 and xy.max()<=126,(name,xy.min(),xy.max())
            cv2.polylines(img,[xy],False,(78,57,40),2)
            cv2.polylines(img,[xy],False,(255,216,117),1)
            for _,u,_,v in path['stops']:
                pos=math.floor((u-x)/k+64),math.floor((v-z)/k+64)
                cv2.circle(img,pos,1,(172,49,34),-1)
            cv2.circle(img,tuple(xy[0]),2,(255,255,225),-1)
            cv2.circle(img,tuple(xy[0]),1,(172,49,34),-1)
        ids=lut[tuple((img>>3).transpose(2,0,1))]
        assert ids.shape==(128,128)and ids.min()>=4 and ids.max()<248
        tag=encode(dict(dimension=S('minecraft:overworld'),xCenter=I(x),zCenter=I(z),scale=Byte(scale),
                        trackingPosition=Byte(tracked),unlimitedTracking=Byte(0),locked=Byte(1),
                        colors=ByteArray(ids.flatten().view('i1')),banners=L[C](),frames=L[C]()))
        tag.save(folder/f'map_{n}.dat')
        note=('上北下南 · 图宽 '+str(span)+' 格' if tracked else '上北下南 · 全园缩绘，无定位')+(' · 朱点为水上停望处' if path else '')
        file(dest/f'maps/m{n:03}.mcfunction',[give(n,name,note),visible([text(name+'  ','gold'),text(note,'gray')])])
        meta.append(dict(id=n,name=name,x=x,z=z,scale=scale,track=tracked,width=span))
        sheets.append(pal[ids])
        return n
    chart('圆明三园全图',W//2,LENGTH//2,4,False)
    for s in book[:105]:
        n=s['no'];scale=3 if n in {18,26,28,29,34,41,45,47,57,59,65,66,73,78,82,87}else 2
        assert n==chart(f"{n:03} · {s['name']}",s['x'],s['z'],scale)
    regions=[('西北 · 山村与田畴',1024,1024),('北部 · 福海与西洋楼',3072,1024),('东北 · 长春园',5120,1024),
             ('西南 · 宫门与前湖',1024,3072),('南部 · 绮春园',3072,3072),('东南 · 湖岸与郊野',5120,3072)]
    for title,x,z in regions:chart(title,x,z,4)
    for j,line in enumerate(routes):
        coords=np.array(line['points'])[:,[0,2]]
        x,z=((coords.max(axis=0)+coords.min(axis=0))//2).tolist()
        scale=max(1,min(4,math.ceil(math.log2((np.ptp(coords,axis=0).max()+28)/120))))
        if j>=14 and np.ptp(coords,axis=0).max()<=94:scale=0
        chart(('舟游 · 'if j<6 else f'接航 {j-5:02} · 'if j<14 else f'近岸 {j-13:02} · ')+line['name'],x,z,scale,True,line)
    encode(dict(map=I(len(meta)-1))).save(folder/'idcounts.dat')
    (out/'maps.json').write_text(jsonstr(meta),encoding='utf8')
    index=[visible([text('‹ 总目   ','yellow','menu'),text('三园图册   ','gold'),text('领取全图','aqua','maps/m000')]),
           visible([text('以下六幅均有位置指示。各景详图可在传送后点击「景图」。','gray')])]
    for j in range(3):
        index.append(visible([text('  '+regions[n][0]+'   ','white',f'maps/m{106+n:03}')for n in (j,j+3)]))
    if routes:index.append(visible([text('  舟游水路图  ›','aqua','boat'),text('   三园接航  ›','green','boat/across'),text('   近岸水路  ›','gold','boat/near')]))
    file(dest/'atlas.mcfunction',index)
    tiles=[]
    for n in [0,1,3,11,20,28,45,49,57,65,69,74,78,87,103,112,113,114,115,116,117,118,121,124,125,126,127,128,129,130,131,132,133,134,135]:
        if n<len(sheets):tiles.append(np.pad(sheets[n],((2,2),(2,2),(0,0)),constant_values=242))
    while len(tiles)%5:tiles.append(np.zeros_like(tiles[0]))
    contact=np.vstack([np.hstack(tiles[j:j+5])for j in range(0,len(tiles),5)])
    save(cv2.resize(contact,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST),out/'游戏地图样张.png')
    print('原版地图',len(meta),'幅')
    return meta
