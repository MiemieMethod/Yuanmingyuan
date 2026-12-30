"""兰亭碑两面。只取北面诗拓与南面图拓，避免把同页相片中的游客、檐影和破损当作原刻。"""
from pathlib import Path
from PIL import Image,ImageDraw
from mapitems import palette
import json,numpy as np,hashlib,cv2,sys,os
from stage import ROOT,CACHE

pilot=CACHE.name=='stage480'
assets=ROOT/('tmp/lan48' if pilot else 'data/lan48')
work=ROOT/'tmp'/('audit'+CACHE.name.removeprefix('stage'))/'lan'
work.mkdir(parents=True,exist_ok=True)
def sha(data):return hashlib.sha256(data).hexdigest()
def save(f,d):f.write_text(json.dumps(d,ensure_ascii=False,indent=1,allow_nan=False),'utf8')
def check():
    if (ROOT/'PAUSE').exists(): raise InterruptedError()
rects={'south':(1409,1701,2516,2609),'north':(1409,554,2514,1406)}
def blur(a,sigma):
    return cv2.GaussianBlur(a,(0,0),sigma,borderType=cv2.BORDER_REFLECT)
def grey(a):
    return cv2.cvtColor(a,cv2.COLOR_RGB2GRAY).astype('f')
def small(a,w,h):
    return cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
def quant(gray):
    colors=palette()
    ids=np.where((np.ptp(colors,axis=1)==0)&(colors[:,0]>=25))[0]
    vals=colors[ids,0].astype('f')
    best=ids[np.argmin(abs(gray[...,None]-vals),axis=2)]
    assert np.all((best>=4)&(best<=247))
    return best.astype('u1')
def cloud(gray):
    # 北面下枋。五枚如意的中心线依书影记录。后两枚污渍重，取前部清晰轮廓补齐。
    high=8
    mask=Image.new('L',(384*high,512*high),0)
    draw=ImageDraw.Draw(mask)
    draw.rounded_rectangle((37*high,321*high,350*high,375*high),radius=6*high,outline=240,width=9)
    # 手读最左一枚可辨轮廓。上下内外两道线对称近似。
    outer=[(0,-13),(4,-12),(7,-10),(12,-9),(16,-5),(19,0),(19,5),(17,9),(13,12),(8,13),(4,12),(2,10),(2,7),(4,5),(7,5),(8,7),(7,8),(6,8)]
    inner=[(0,-9),(4,-8),(6,-6),(10,-5),(14,-2),(15,2),(14,5),(11,8),(10,5),(9,3),(6,2),(3,2),(0,4)]
    for pos in (251,397,541,696,831):
        cx=round((pos-69)*384*high/938)
        for sign in (-1,1):
            for group in [outer,inner]:
                draw.line([(cx+sign*x*high,(348+y)*high)for x,y in group],fill=246,width=11,joint='curve')
    m=np.asarray(mask.resize((384,512),Image.Resampling.LANCZOS),dtype='f')/255
    gray+=40*np.roll(m,1,axis=0)-89*m
def canvas(key,raw):
    a=grey(raw)
    # 将强弱不匀的拓墨分成底色与小尺度信号。保留原图缺损，不合成不可读的文字或人物。
    width=378
    ht=int(round(width*len(a)/a.shape[1]))
    a=cv2.resize(a,(width*3,ht*3),interpolation=cv2.INTER_LANCZOS4)
    coarse=blur(a,18)
    mid=blur(a,1.1)
    delta=np.maximum(0,mid-coarse)
    bright=np.maximum(0,a-mid)
    roughness=blur((mid-coarse)**2,13)**.5
    stroke=delta*np.clip(39/(roughness+11),.76,2.05)+bright*.58
    border=small(a,width,ht)
    detail=small(stroke,width,ht)
    base=small(coarse,width,ht)
    focus=1.45 if key=='south' else 1.42
    gray=48+base*.27+focus*detail+np.maximum(0,border-125)*.31
    # 用原采样保留四周回纹以及细字边缘。颜色为对拓本关系的转译。
    bw=12 if key=='south' else 13
    edges=np.minimum.outer(np.minimum(np.arange(ht),np.arange(ht)[::-1]),np.minimum(np.arange(width),np.arange(width)[::-1]))<bw
    gray[edges]=border[edges]*.86+23
    gray=np.clip(gray+.25*(gray-blur(gray,1.5)),33,232)
    screen=np.full((512,384),176.,'f')
    top=36 if key=='south' else 22
    screen[:top+ht+4,:]=92
    screen[top-2:top+ht+2,1:-1]=126.
    screen[top:top+ht,3:-3]=gray
    screen[0:top-2,:]=81
    if key=='north':cloud(screen)
    else:
        # 照片中的长条题头。框内难辨，不添题字。
        pts=np.array([[116,22],[124,14],[260,14],[268,22],[260,30],[124,30]],'i4')
        cv2.polylines(screen,[pts],True,142.,1)
    return quant(screen),dict(height=ht,width=width,top=top,offset=3,rect=list(rects[key]),upright=True,
       region=sha(raw.tobytes()),rms=float(np.std(gray)),levels=len(np.unique(quant(gray))))
def build(dest):
    check();dest.mkdir(parents=True,exist_ok=True)
    report={};arrays={}
    pal=palette()
    for k in ('south','north'):
        im=np.asarray(Image.open(assets/('stela-'+k+'.png')).convert('RGB'))
        x,y,X,Y=rects[k]
        assert im.shape==(Y-y,X-x,3)
        g,meta=canvas(k,im)
        assert g.shape==(512,384)
        meta.update(codes=sha(g.tobytes()),colors=sha(pal[g].tobytes()))
        report[k]=meta;arrays[k]=g
        Image.fromarray(pal[g]).save(dest/(k+'-map.png'))
    return report,arrays
def embed(out,plan,maps):
    check()
    report,arr=build(work)
    first=plan['last']+1
    assert first==plan['first']+len(maps)
    assert first==plan['streetscape']['last']+1
    for t,(s,title,Z) in enumerate([('south','兰亭屏南 · 修禊图',1294),('north','兰亭屏北 · 四诗',1292)]):
        for j,y in enumerate(range(74,70,-1)):
            start=plan['first']+len(maps)
            plan['panels'].append(dict(no=-56-t,text=title,p=[1724,y,Z],side=s,sid=0,tiles=3,base='polished_diorite' if y==71 else 'smooth_stone',first=start))
            for i in range(3):
                tile=arr[s][j*128:j*128+128,i*128:i*128+128].copy()
                maps.append(tile)
    seq=np.stack(maps[-24:])
    assert seq.shape==(24,128,128)
    data=dict(first=first,last=first+23,count=24,sha=sha(seq.tobytes()),faces=report)
    plan['last']+=24
    plan['frames']+=24
    plan['stela']=data
    save(work/'stela.json',data)
    print('PASS Lanting maps',first,first+23,data['sha'],flush=True)
