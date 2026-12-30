"""味腴楼原位陈书。尺度按藏品比照，架面为另绘的锁定地图，不复制原版游戏图块。"""
import json,hashlib,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from shulou import shelves,mount
from mapitems import palette
from stage import ROOT,CACHE
from compose import check
from functools import lru_cache
NAMES='一二三四五六七八九十'
DEPT='經史子集'
def sha(a):return hashlib.sha256(a.tobytes()).hexdigest()
def heading(g,k):return g+'部第'+NAMES[k-1]+'架'
@lru_cache(4)
def font(h):return ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',h)
def glyph(d,x,y,t,h,ink,limit):
    f=font(h)
    assert f.getmask(t).getbbox() and bytes(f.getmask(t))!=bytes(f.getmask('\U0010ffff')),t
    bb=f.getbbox(t);w,v=bb[2]-bb[0],bb[3]-bb[1]
    assert w<=limit and v<=h+4
    d.text((x-bb[0]-w//2,y-bb[1]-v//2),t,font=f,fill=ink)
def lettering(im,row,cx,y,advance,h,ink=10):
    out=Image.new('L',im.size,0);d=ImageDraw.Draw(out)
    for j,t in enumerate(row):glyph(d,round(cx+((len(row)-1)/2-j)*advance),y,t,h,255,advance+2)
    layer=np.asarray(out);p=np.array(im);p[layer>=62]=161;p[layer>=153]=ink
    im.paste(Image.fromarray(p))
def layout(i):
    # 《国朝宫史续编》卷六十三。按经史子集384、640、384、592函折置为2000木函。
    # 案中所记为宫中另一部。此处仅借其数作陈列假设。四部最后一架的空位无实证。
    if i!=31:return [4]*16
    return [0]*12+[4]*4
def art(i,g,no):
    """每格128像素。函正面约34.4×13厘米，转译为88×33像素。
    书架总面宽三格，通高五格。每层四摞，摞间留缝。"""
    check()
    im=Image.new('L',(384,640),206)
    d=ImageDraw.Draw(im)
    def rect(x,y,W,H,color):d.rectangle((x,y,x+W-1,y+H-1),fill=color)
    def frame(x,y,W,H,color):d.rectangle((x,y,x+W-1,y+H-1),outline=color)
    rnd=np.random.default_rng(1700+i)
    def wood(x,y,w,h,dark,face,grain):
        rect(x,y,w,h,dark);rect(x+1,y+1,w-2,h-2,face)
        for _ in range(max(w,h)//7):
            j=int(rnd.integers(2,min(w,h)-1));u=int(rnd.integers(1,max(2,max(w,h)-4)))
            v=min(max(w,h)-u-1,int(rnd.integers(4,27)))
            if v<1:continue
            if w>h:rect(x+u,y+j,v,1,grain)
            else:rect(x+j,y+u,1,v,grain)
    # 上枋。金字自右向左，部号与书名分开。
    wood(0,0,384,42,207,173,194)
    frame(5,4,374,34,161);frame(7,6,370,30,195)
    rect(142,4,2,34,161)
    for X in (11,138,148,373):
        for y in (8,33):rect(X-1,y-1,3,3,9)
    # 立柱与托脚。层板用深色窄木口。
    for u in (1,371):
        wood(u,41,12,592,207,193,194)
        rect(u+2,41,1,575,41)
        for y in [44,184,324,464,604]:
            rect(u,y,12,7,161);rect(u+3,y+1,6,4,52);rect(u+5,y+2,2,2,10)
    wood(0,602,384,21,207,193,194)
    frame(4,605,376,13,139)
    for x in (1,349):
        wood(x,620,34,20,207,192,194)
        rect(x+2,635,30,3,105)
        for k in range(5):rect((x+34 if x==1 else x-4*k-4),620+k*2,22-4*k,2,194)
    for index,count in enumerate(layout(i)):
        row,col=divmod(index,4)
        left=13+col*90;top=42+row*140
        # 竖向木理在空格后背连续，标明书架还有空位。
        wood(left,top,90,133,207,204,172)
        for t in range(count):
            x=left+1;y=top+100-33*t
            # 紫檀函色参照同书别本，横向束带与五金为艺术加工。
            face=int(rnd.choice([192,193,173,194,173]))
            wood(x,y,88,32,207,face,195)
            rect(x+1,y+1,86,2,104)
            rect(x+1,y+28,86,2,172)
            rect(x+1,y+10,86,1,206)
            for t0 in (2,80):
                rect(x+t0,y+2,6,5,161)
                rect(x+t0+2,y+4,2,2,53)
                rect(x+t0,y+25,6,4,139)
            rect(x+12,y+3,2,26,174);rect(x+73,y+3,2,26,174)
            # 只做签形，不伪造每函原题及藏书玺印。
            rect(x+25,y+13,38,12,205)
            rect(x+26,y+13,36,11,241)
            rect(x+28,y+14,32,8,9)
            rect(x+28,y+14,3,8,(221,201,161,45)[DEPT.index(g)])
            rect(x+40,y+6,8,7,53);rect(x+42,y+7,4,6,9)
            rect(x+43,y+9,2,3,195)
        if col==3:
            wood(12,top+133,360,7,207,193,194)
            rect(13,top+134,358,1,41)
    lettering(im,'欽定四庫全書薈要',260,21,27,25)
    lettering(im,heading(g,no),75,21,24,22)
    out=np.asarray(im)
    assert out.shape==(640,384)and out.min()>=4 and out.max()<=247
    return out
def meta(folder):
    from collections import Counter
    folder.mkdir(parents=True,exist_ok=True)
    info=[];amount=Counter()
    for i,g,num,x,f,z,side in shelves():
        ids=art(i,g,num)
        stem=f'{i+1:02}'+heading(g,num)+'.png'
        Image.fromarray(palette()[ids]).save(folder/stem)
        count=sum(layout(i));amount[g]+=count
        info.append(dict(no=i+1,dept=g,serial=num,name=heading(g,num),front=side,back=[x,f,z],boxes=count,positions=layout(i),sha256=sha(ids),file=stem))
        yield i,g,num,x,f,z,side,ids,info[-1]
    assert len(info)==32 and list(amount.values())==[384,640,384,592]
def embed(out,plan,maps):
    start=plan['last']+1
    assert start==plan['first']+len(maps)
    info=[];samples=set()
    for i,g,num,x,f,z,side,colors,d in meta(out/'霞蔚楼'):
        d['first']=start+i*15;info.append(d)
        for j in range(15):
            r,c=divmod(j,3)
            u,v=mount(x,z,side,c-1);p=[u,f+4-r,v]
            assert tuple(p)not in samples;samples.add(tuple(p))
            n=d['first']+j
            plan['panels'].append(dict(no=-20-i,text='霞蔚楼 · '+heading(g,num),p=p,side=side,sid=0,tiles=1,base=('dark_oak_planks' if r==4 else 'bookshelf'),first=n))
            maps.append(colors[r*128:r*128+128,c*128:c*128+128].copy())
        assert np.array_equal(np.block([maps[j:j+3]if j!=-3 else maps[-3:] for j in range(-15,0,3)]),colors)
    count=len(samples)
    assert count==480 and len(info)==32 and sum(row['boxes']for row in info)==2000
    data=dict(first=start,last=start+count-1,count=count,images=info,sha=sha(np.stack(maps[-count:])))
    plan['last']+=count;plan['frames']+=count;plan['bookcases']=data
    (out/'四部归架.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
    print('霞蔚楼 32 架，木函 2000，图幅',count,data['sha'],flush=True)
if __name__=='__main__':
    out=ROOT/'tmp'/('audit'+CACHE.name[5:])/'rackviews'
    for i,g,num,x,f,z,side,colors,item in meta(out):
        print(item['file'],item['boxes'])
