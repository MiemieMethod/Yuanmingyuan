"""文源阁。三层架位图与两帧原书影，按玩家手里实收的 128 方图逐色比对。"""
from wen import *
from volume import folder,Volume
from mapitems import palette as inks, table,encode,give
import cv2,io,zipfile,gzip,nbtlib as nb
from nbtlib import Compound as C,Int as I,List as L,ByteArray,String as S,Byte
from PIL import Image,ImageFont,ImageDraw
def load(p):return json.loads(p.read_text('utf8'))
def background():
    return Image.new('RGB',(128,128),'#eddfc2')
def rule(out):
    pen=ImageDraw.Draw(out)
    pen.rectangle((1,1,126,126),outline='#784538')
    pen.rectangle((3,3,124,124),outline='#b48d67')
    return pen
def leaf(key):
    src=Image.open(reference/(key+'.png')).convert('RGB')
    a=background()
    rule(a)
    src.thumbnail((116,116),Image.Resampling.LANCZOS)
    a.paste(src,((128-src.width)//2,(128-src.height)//2))
    return a
def plan(at,l):
    a=background()
    pen=rule(a)
    def label(x,y,s,col='#43241d',size=12):
        ft=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',size)
        pen.text((x,y),s,col,font=ft,anchor='mm',stroke_width=0)
    hue=['#116e70','#b33522','#fbfaf0','#39323c']
    def loc(x,z):return 17+2*(x-1454),30+2*(z-733)
    def fill(x,z,col):
        u,v=loc(x,z)
        pen.rectangle((u,v,u+1,v+1),fill=col)
    y=levels[l]
    for z in range(731,761):
        for x in range(1452,1502):
            up=at(x,y+1,z);under=at(x,y-1,z);here=at(x,y,z)
            col='#dfcaa4'
            if under=='air':col='#785d4a'
            if here.endswith('_stairs')or up.endswith('_stairs'):col='#cf8217'
            elif here not in ('air','light','water')and not here.endswith('_button'):col='#9c7552'
            if up not in ('air','light','water','barrier') and not up.endswith(('_button','_stairs','_carpet')):
                col='#51372a'if 'log'in up or 'planks'in up else '#8d6349'
            if x in (1455,1456)and 745<=z<=752:col='#d9921c' if z%2 else '#f5bf4f'
            fill(x,z,col)
    counts=[0]*4
    for s in shelves():
        if s['level']!=l:continue
        counts[s['dep']]+=1
        x,_,z=s['anchor'];x=int(x)
        for k in (z-1,z):fill(x,k,hue[s['dep']])
        u,v=loc(x,z)
        pen.point((u+(2 if s['face']==1 else -1),v),'#361b16')
    for d in desks():
        if d['level']==l:
            x,_,z=map(int,d['center']);fill(x,z,hue[d['dep']])
    if not l:
        pen.rectangle((*loc(1476,740),*loc(1481,742)),fill='#862b1c')
    label(62,13,'文源阁  '+levelNames[l]+'  '+str(sum(counts))+'架',size=11)
    pen.polygon([(116,23),(112,33),(116,31),(120,33)],fill='#953d25')
    pen.line((116,31,116,37),fill='#953d25',width=1)
    for i,k in enumerate(counts):
        x=8+i*29
        pen.rectangle((x,91,x+24,94),fill=hue[i],outline='#715941')
        label(x+12,101,names[i]+str(k),size=10)
    label(64,115,'金色标梯  ·  排架推拟',col='#793621',size=10)
    return a
def sheets(at,first):
    colors=inks();look=table(colors)
    for i,k in enumerate(['lower','loft','upper','cover','stamp']):
        a=plan(at,i)if i<3 else leaf(k)
        title='文源阁 · '+(levelNames[i]+'排架'if i<3 else '史部红封' if i==3 else '钤印局部')
        note='上北下南，金色标西梯。分层推拟。'if i<3 else '资料571，第129页书影 · 地图限色'
        bits=look[tuple((np.array(a,dtype='u1')>>3).transpose(2,0,1))]
        assert bits.shape==(128,128)and bits.min()>=4
        yield dict(id=i+first,key=k,title=title,note=note,command=give(first+i,title,note),digest=hashlib.sha256(bits.tobytes()).hexdigest()),bits
def tag(bits):
    return encode(dict(dimension=S('minecraft:overworld'),xCenter=I(1478),zCenter=I(746),scale=Byte(0),trackingPosition=Byte(0),
        unlimitedTracking=Byte(0),locked=Byte(1),colors=ByteArray(bits.flatten().view('i1')),banners=L[C](),frames=L[C]()))
def run(src=None,prefix=None):
    check()
    if src=='test':
        a=load_region(2,1,CACHE/'lettergrid')
        at=lambda x,y,z:NAME[int(a[z%512,y-LOW,x%512])]
        first=0
    else:
        v=Volume(1452,68,731,1502,96,761,src,prefix)
        at=v.block
        first=load(wdir.parent/'maze/world.json')['last']+1
        if src:
            zipdata=zipfile.ZipFile(src)
            read=lambda f:zipdata.read(prefix+'/'+f)
        else:
            assert not (folder/'session.lock').exists()
            read=lambda f:(folder/f).read_bytes()
        def block(f):return nb.File.parse(io.BytesIO(gzip.decompress(read(f))))['data']
        idx='data/idcounts.dat'
        count=int(block(idx)['map'])
        assert count in (first-1,first+4) and (not src or count==first+4)
    rows=[]
    for r,bits in sheets(at,first):
        if not src or src=='test':
            Image.fromarray(inks()[bits]).resize((768,768),Image.Resampling.NEAREST).save(wdir/('map-'+r['key']+'.png'))
        if src=='test':continue
        p='data/map_'+str(r['id'])+'.dat'
        if not src and not (folder/p).exists():tag(bits).save(folder/p)
        data=block(p)
        assert tag(bits)['data']==data and hashlib.sha256(np.array(data['colors']).tobytes()).hexdigest()==r['digest']
        rows.append(r)
    if src=='test':return
    report=dict(first=first,last=first+4,items=rows)
    if src:
        zipdata.close()
        assert report==load(wdir/'maps.json')
    else:
        if count==first-1:encode(dict(map=I(first+4))).save(folder/idx)
        assert int(block(idx)['map'])==first+4
    save(wdir/('maps-zip.json'if src else 'maps.json'),report)
    print('PASS Wen locked maps',first,first+4,len(rows))
if __name__=='__main__':run(*sys.argv[1:])
