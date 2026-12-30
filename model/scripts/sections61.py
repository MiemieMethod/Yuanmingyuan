"""全璧堂两处山凹、弓河墙下涵的两版逐列断面。"""
from pathlib import Path
from collections import Counter
import json,html,sys,csv,hashlib
import numpy as np
import compose as c
from blockstates import NAME,PROP
from PIL import Image,ImageDraw,ImageFont
import io
root=c.ROOT;tmp=root/'tmp';dest=tmp/'audit71/西洋楼夹道与园外水陆'
read=lambda p:json.loads(p.read_bytes())
archives=read(dest/'两版水位校验.json')['archives']
folders=[tmp/f'audit{v}/步行网络/存档复读' for v in (70,71)]
def check(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for i,f in enumerate(folders):
 r=read(f.parent/'Java复读.json')
 assert archives[i]==r['zip'] and r['different']==0
 for u in r['rows']:assert check(f/('%d-%d.deflate'%(u['x'],u['z'])))==u['sha']
def sample(path,low,high):
 xs,zs=zip(*path)
 result=[]
 for f in folders:
    A=c.region_box(min(xs),min(zs),max(xs)+1,max(zs)+1,f)
    rows=[[NAME[j]for j in A[z-min(zs),low-c.LOW:high+1-c.LOW,x-min(xs)]]for x,z in path]
    result.append(rows)
 return result
colors={
 'water':'#4B9CA9','grass_block':'#87a677','dirt':'#ac8b64','coarse_dirt':'#a27954','clay':'#b7b19c','stone':'#8b918f',
 'cobblestone':'#6A7B79','gravel':'#a69f8d','white_terracotta':'#e4cfb3','deepslate_tile_slab':'#365065','deepslate_tiles':'#365065',
 'stone_bricks':'#68797e','andesite':'#a6a9a0','polished_andesite':'#646e73','andesite_slab':'#8D9282','tuff':'#8f948b','mossy_cobblestone':'#728c71',
 'air':'#f7f5ed','fern':'#d4ddc2','oak_leaves':'#91a978','lily_pad':'#8c9c69','sand':'#e0c592'}
ink='#153d3d';note='#556861';spot='#ab4b32';bg='#faf8f1';bar='#d7d2bc';blue='#1f6b7c'
shape=Image.new('RGB',(1920,1350),bg)
d=ImageDraw.Draw(shape)
from functools import lru_cache
@lru_cache(None)
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if b else 'msyh.ttc'),n)
def text(x,y,t,size=23,clr=ink,anc='la',b=False):
 d.text((x,y),t,anchor=anc,font=font(size,b),fill=clr)
def hair(x,y,u,v,color=bar,l=2):d.line((x,y,u,v),color,l)
def title(k,s,t,minor):
 text(72,39,'圆明园三园     /     第六十一轮     ·     水陆剖面     /     '+k,23,spot,b=True)
 text(1848,39,'MINECRAFT    JAVA   1.20.1       ◇       60  →  61',22,note,'ra')
 hair(72,92,1848,92)
 text(72,118,s,52,ink,b=True);text(72,202,t,27,note)
 text(1848,142,minor,27,spot,'ra')
def grid(x,y,cols,lo,hi,size,vstep):
 for z in range(lo,hi+1):
    Y=y+(hi-z)*vstep
    if z==65 or (z!=66 and z%3==0):
        text(x-21,Y+vstep*.5,'Y'+str(z),18,blue if z==65 else note,'rm')
    for i,m in enumerate(cols):
        k=m[z-lo];X=x+i*size
        if k in ('air','oak_leaves','fern'):continue
        d.rectangle([X,Y,X+size-2,Y+vstep-2],colors[k])
        if k=='grass_block':d.rectangle([X,Y,X+size-2,Y+6],'#658750')
        if k=='water':hair(X,Y+2,X+size-2,Y+2,'#b8e5df')
        if k in ('andesite_slab','deepslate_tile_slab'):d.rectangle([X,Y,X+size-2,Y+vstep//2-2],bg)
 hair(x,y+vstep*(hi-lo+1),x+size*len(cols),y+vstep*(hi-lo+1))
def footer(label,desc):
 hair(72,1198,1848,1198)
 text(72,1228,label,23,ink,b=True)
 text(72,1274,desc,21,note)
def output(name):
 c.check();shape.save(dest/(name+'.png'),optimize=True)
path=[(x,2540)for x in range(1483,1502)]+[(1501,z)for z in range(2541,2553)]+[(x,2552)for x in range(1502,1511)]
assert len(path)==len(set(path))==40 and all(abs(x-u)+abs(z-v)==1 for (x,z),(u,v)in zip(path,path[1:]))
cols=sample(path,62,75)
assert [a[3] for a in cols[0]].count('water')==2
assert all(a[3]=='water'for a in cols[1])
assert all(a[4]in ('polished_andesite','andesite','stone_bricks')and a[2]in ('stone','stone_bricks')for a in cols[1][1:-1])
assert cols[1][13][9:13]==['white_terracotta']*3+['deepslate_tiles']
assert all(a[4]=='air' for a in [cols[1][0],cols[1][-1]])
title('一','弓河东端，水从哪里穿墙','沿水路展开。自西向东穿过纵墙，先向南折，再往东接读书舍南沟。图中蓝色为水，墙身跨在水口上。','G1865    /    墙下水口')
for j,(lab,y) in enumerate([('第六十轮    两个水头之间尚有 38 格实料',320),('第六十一轮    开低涵，接通两端明水',761)]):
 text(72,y-41,lab,25,ink,b=True)
 text(1848,y-41,'逐格断面    /    高度按图幅压缩',20,note,'ra')
 grid(152,y+12,cols[j],62,75,42,23)
 for i,label in [(0,'弓河'),(13,'纵墙'),(18,'南折'),(30,'东折'),(39,'横沟')]:
    x=152+i*42+20
    hair(x,y+334,x,y+346,spot,3)
    text(x,y+350,label,20,spot,'ma',True)
    if j:text(x,y+378,'X%d  Z%d'%path[i],18,note,'ma')
 if j:
    for i in [13,18,30]:
        x=152+i*42;d.rectangle((x,y+12+10*23,x+40,y+12+11*23-2),outline='#fff2a0',width=4)
footer('图据   故宫书 00004140、样 043-2 与样 1196。同一河工的底样、呈样合并看待。','两侧水头与纵界相对。低涵高宽各一格，转折、盖石和衬底属推拟。仅供水流衔接，不供步行或通船。索引站位在西端，另可走第 1433 线观察东口。')
output('弓河东端穿墙剖面')
shape.paste(bg,(0,0,1920,1350));d=ImageDraw.Draw(shape)
title('二','全璧堂东湾，水边的两处浅凹','两道剖面从北向南切过坡脚。虚线是旧地表，实色是现坡。树冠不计入地表。水位、低岸和岭背保持原高。','两凹    /    岭背与水岸')
report=read(dest/'图录588山地核对.json')
bx=c.region_box(1000,1330,1066,1381,folders[0]);bn=c.region_box(1000,1330,1066,1381,folders[1])
yy=np.argwhere(bx!=bn)
assert len(yy)==105 and yy[:,1].min()>=69-c.LOW and np.array_equal(bx[:,:69-c.LOW],bn[:,:69-c.LOW])
sets=[{(1000+int(x),1330+int(z))for z,h,x in yy if (1000+int(x)<1032)==west}for west in (True,False)]
assert [len(c)for c in sets]==[36,36]
profile=[]
for j,p in enumerate(report['bays']):
 u=p['x'];start=p['z0'];assert u==[1018,1047][j]
 row=[(u,z)for z in range(start,start+len(p['after']))]
 both=sample(row,62,76)
 y=330+j*437;x0=157;step=57
 z0,z1=[start+next(i for i,h in enumerate(p[side]) if h>=71) for side in ('before','after')]
 assert (z0,z1)==[(1364,1366),(1360,1362)][j]
 for i,k in enumerate(('before','after')):
    for m,(x,z)in enumerate(row):
        h=p[k][m]
        assert both[i][m][h-62]not in ('air','water','oak_leaves','fern')
        profile.append([x,z,60+i,h,*both[i][m]])
 cap=72 if j else 73
 text(72,y-49,('西凹'if not j else '东凹')+'   /   X '+str(u),27,ink,b=True)
 text(1848,y-47,'首达 Y71 的位置    Z%d → Z%d'%(z0,z1),24,spot,'ra',True)
 grid(x0,y,both[1],62,76,step,22)
 for m,(h0,h1)in enumerate(zip(p['before'],p['after'])):
    X=x0+step*m;Y=y+(76-h0)*22
    for u0 in [1,17,33,49]:hair(X+u0,Y-2,X+u0+8,Y-2,spot,3)
    if m and p['before'][m-1]!=h0:hair(X,Y-2,X,y+(76-p['before'][m-1])*22-2,spot,2)
    if h0!=h1:
        d.rectangle([X+1,Y+1,X+step-2,Y+(h0-h1)*22-1],fill='#f1dfca')
        if h0-h1>=1:text(X+step*.5,Y+11,'−'+str(h0-h1),17,spot,'mm',True)
    if m%4==0:text(X+step*.5,y+340,'Z'+str(start+m),18,note,'ma')
 text(x0+step*14.5,y+365,'北    ←    水湾至坡后    →    南',18,note,'ma')
footer('图据   样 1203 和故宫书 00005462 均可辨岸线向山脚浅入两次。坡脚上层各收 36 列，共调整 105 格。','两版本均从 Java 压缩包复读。高度标的是地表方块的 Y 坐标。图上标注的减少量只计这两条剖面，凹口深度与分格为游戏内拟定。')
output('全璧堂东湾坡脚剖面')
with (dest/'弓河东端涵路逐格.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['正向序','X','水格Y','Z','60版同格','61版同格','底','盖','墙线所在列'])
 for i,(x,z)in enumerate(path):w.writerow([i,x,65,z,cols[0][i][3],cols[1][i][3],cols[1][i][2],cols[1][i][4],int(i==13)])
with (dest/'全璧堂湾南逐层.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['X','Z','版本','地表方块Y',*['Y%d'%i for i in range(62,77)]]);w.writerows(profile)
files=['弓河东端穿墙剖面.png','全璧堂东湾坡脚剖面.png','弓河东端涵路逐格.csv','全璧堂湾南逐层.csv']
report=dict(archive=archives,steps=len(path)-1,between=38,wall=[1496,65,2540],profile=116,cut=105,ground=72,sha={k:check(dest/k) for k in files})
(dest/'弓河与东湾.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
print('PASS',report)
