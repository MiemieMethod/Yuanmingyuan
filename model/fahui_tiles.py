"""多宝塔方层龛饰。照样069-3-2的分格和老照片的券口画新的游戏图案。
正面五个额枋分格，两侧细斜格，中间龛背密排。颜色、衣褶和面相均为推拟。
"""
import hashlib,math,io
from pathlib import Path
import numpy as np
from PIL import Image
from mapitems import palette
from shenjiang import P,O,M,trace,qmap,cloud,lotus

ink='#241c23';bronze='#74402e';clay='#9e4c32';pale='#edcd92';ochre='#c77c3b'
amber='#dfaa50';shine='#ffecb1';jade='#3b7567';moss='#7ca28a';turq='#214b52';cool='#72bda9'
navy='#273646';wine='#5a2421';cinn='#ac3727';rose='#ce6341';flesh='#ffdd9b'

def rect(x,y,w,h,c,s='none',r=0,k=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{k}" fill="{c}" stroke="{s}" stroke-width="{r}"/>'

def both(pattern,axis=448):
    return pattern+M(pattern,2*axis,0,k=-1)

def rings(x,y,rs):
    return ''.join(O(x,y,r,c) for r,c in rs)

def figure():
    # 居中的莲座、头光、披帛、冠花、下垂璎珞。局部横坐标以龛中为零。
    d=rings(0,493,[(107,ink),(104,ochre),(99,pale),(94,turq),(91,jade),(80,amber),(76,clay)])
    for i in range(24):
        d+=M(P('M-8 -72 Q-8 -88 0 -91 Q9 -88 8 -72L0 -68Z',moss,shine,1.4),0,493,i*15)
    d+=P('M-121 698 Q-78 667 -94 621Q-124 534 -67 525Q-55 503 -49 475L32 460L51 509Q125 515 87 619Q82 683 119 696Z',jade,ink,5)
    d+=P('M-32 486Q-29 513 -58 531Q-47 575 0 576Q43 574 56 526Q27 512 29 486Z',flesh,bronze,3)
    d+=trace('M-23 514Q-4 521 22 514',ochre,3)
    d+=P('M-43 542 Q-31 571 5 576Q33 571 39 542L59 650L-53 650Z',cinn,bronze,4)
    # 外袍与垂下的衣领
    cloak=P('M-37 514Q-58 514 -68 535L-98 599Q-108 654 -76 663L-16 626Q-53 588 -37 514Z',turq,ink,4)
    cloak+=P('M-37 519Q-83 546 -72 595Q-68 622 -22 641Q-44 600 -25 541Z',jade,amber,4)
    cloak+=trace('M-56 547Q-76 590 -35 619M-92 622Q-83 650 -64 650',cool,4)
    cloak+=P('M-39 517 Q-41 596 -8 639L2 631Q-21 554 -25 521Z',pale,bronze,3)
    d+=both(cloak,0)
    d+=P('M-100 639Q-124 662 -99 679Q-56 693 -8 683Q26 675 89 685Q125 676 99 644Q85 626 40 634Q13 656 -38 640Q-84 625 -100 639Z',rose,ink,4)
    d+=P('M-80 658Q-28 622 61 658Q27 680 -36 688L-69 681L-31 660Z',cinn,amber,4)
    d+=trace('M-89 650Q-79 638 -32 654M-65 677Q-22 674 38 654M29 669Q45 683 78 666M47 647L83 651',shine,2.7)
    # 一手近胸，一手承在膝上，手势不可据此认定原像
    d+=P('M-58 604 Q-78 581 -70 563L-65 539Q-58 533 -58 552L-49 527Q-42 523 -43 537L-41 549Q-29 536 -25 542Q-17 546 -21 555L-32 589Q-42 601 -58 604Z',flesh,bronze,3)
    d+=trace('M-56 577Q-63 559 -47 555Q-32 561 -31 570M-37 557Q-42 538 -31 546',ochre,2.6)
    d+=P('M66 601Q49 627 -16 615Q-14 638 19 642Q68 638 77 622L72 599Z',flesh,bronze,3)
    d+=trace('M-5 625L24 629M57 609L61 632',ochre,3)
    for i in range(9):
        x=i*6-24;d+=O(x,562-x*x*.031,3.4,shine,bronze,.8)
    d+=rings(0,568,[(9,bronze),(7,amber),(4,jade)])
    # 发髻、面部、耳轮和宝冠
    d+=P('M-49 475 Q-60 396 0 402Q62 397 50 475Q43 498 34 506L-39 505Z',ink)
    for s in (-1,1):
        d+=O(s*42,469,11,amber,bronze,2)+O(s*42,486,7,pale,bronze,2)
    d+=P('M-39 450Q-39 413 0 416Q38 416 39 450L33 481Q20 504 0 506Q-21 504 -34 480Z',flesh,bronze,3)
    d+=both(trace('M-32 453Q-23 447 -9 451M-27 461Q-17 469 -9 463',bronze,2.5),0)
    d+=P('M1 458L-4 476L4 476',ochre,bronze,1.25)
    d+=trace('M-10 485Q0 489 10 485',cinn,2.6)+O(0,449,3.1,cinn)
    crown=P('M-42 448Q-51 420 -41 405L-27 417Q-31 396 -19 387L0 405L18 388Q30 395 27 417L44 405Q51 421 42 449Q0 436 -42 448Z',amber,bronze,4)
    d+=crown+O(0,417,16,turq,shine,3)+M(lotus(0,0,clay),0,417,k=.52,v=.52)
    for x in (-30,-17,0,17,30):d+=O(x,437+.006*x*x,3.5,shine,bronze,1.3)
    veil=trace('M-50 434Q-62 490 -53 502Q-48 532 -79 551',pale,4)+O(-78,552,5,amber,shine,1)
    d+=both(veil,0)
    # 莲瓣分两匝，顶缘压两端衣角。
    d+=rect(-118,694,236,38,ochre,bronze,4,6)
    for j in range(2):
        for k in range(-3,4):
            d+=M(P('M-16 0Q-16 -16 0 -24Q17 -16 16 0Q3 7 -16 0Z',pale if (j+k)%2 else amber,bronze,3)+trace('M0 -17L0 -3',ochre,2),k*32,721-21*j,0,1,-1 if not j else 1)
    return M(d,448,0)

def art():
    d=rect(0,0,896,768,bronze)
    for x0 in range(0,896,8):d+=rect(x0,0,4,768,'#8e4c2d')
    # 地盘图与图135均见五组上枋，中间三格覆盖蜂窝小龛。
    cols=[12,195,360,536,701,884]
    for i,(u,v) in enumerate(zip(cols,cols[1:])):
        d+=rect(u,9,v-u,88,ochre,ink,4)
        d+=rect(u+9,18,v-u-18,69,clay,pale,3,6)
        d+=rect(u+17,27,v-u-34,48,turq,amber,3,24)
        d+=M(lotus(0,0,cinn),(u+v)/2,51,k=.83,v=.83)
        for k in (-1,1):
            d+=M(cloud(amber,jade),(u+v)/2+39*k,56,k=k*.36,v=.42)
        d+=rect(u,94,v-u,12,pale,bronze,3)
    # 层层压边的两组竖向斜格。
    side=rect(10,106,181,571,amber,ink,4)
    for j in (0,1):
        x=18+j*87
        side+=rect(x,114,78,507,jade,bronze,5,11)
        side+=rect(x+6,121,66,492,'url(#diamond)',pale,3,11)
        for y in (170,583):side+=M(lotus(0,0,clay),x+39,y,k=.86,v=.86)
        side+=rect(x,629,78,43,clay,bronze,3)
        side+=M(cloud(pale,turq),x+39,659,k=.60,v=.55)
        side+=rect(x,679,78,76,jade,amber,5)
        side+=M(lotus(0,0,clay),x+39,716,k=1.15,v=1.15)
    side+=rect(194,107,23,648,ochre,bronze,3)
    side+=rect(200,107,9,648,pale)
    d+=both(side)
    d+=rect(219,107,458,535,'url(#hex)',pale,4)
    for i in range(3):
        b=trace('M-73 18 Q-61 4 -40 12Q-24 -11 0 -5Q27 -11 40 12Q65 4 73 18',bronze,12)
        b+=trace('M-73 18 Q-61 4 -40 12Q-24 -11 0 -5Q27 -11 40 12Q65 4 73 18',amber,6)
        d+=M(b,296+i*152,119)
        d+=M(lotus(0,0,'#79402b'),296+i*152,125,k=.71,v=.71)
    for i in (-1,1):
        x=448+i*184
        d+=rect(x-45,642,90,112,ochre,bronze,3)
        d+=M(lotus(0,0,jade),x,684,k=1.55,v=1.55)
        d+=rect(x-38,728,76,16,pale,bronze,3)
    # 下方中央拱券。内缘比图纸实测线稍厚，保证原版地图在三十格外仍可辨。
    for r,fill in ((170,ink),(165,amber),(159,bronze),(152,pale),(144,ochre),(137,turq),(133,ink)):
        d+=P(f'M{448-r} 758V481A{r} {r} 0 0 1 {448+r} 481V758Z',fill)
    for m in range(19):
        a=math.pi*m/18
        d+=O(448-150*math.cos(a),481-150*math.sin(a),4.6,shine,bronze,1.8)
    for x in (298,598):
        for y in range(498,750,22):d+=O(x,y,4.6,shine,bronze,1.8)
    d+=figure()
    d+=rect(290,746,316,19,amber,bronze,4)
    d+=rect(0,756,896,12,bronze,ink,2)
    # 素地与琉璃格心。每格坐像仅留金色小轮廓。
    cell=(P('M0 -28L24 -14V14L0 28L-24 14V-14Z',turq,bronze,4)+
          P('M0 -24L20 -12V12L0 24L-20 12V-12Z',jade,pale,2.8)+
          P('M-13 12V-4A13 13 0 0 1 13 -4V12Z',clay,amber,3)+
          O(0,-6,4.2,shine)+P('M-9 10Q-4 -9 0 1Q5 -9 9 10Z',amber,shine,1.4))
    diag=trace('M0 0L29 29M0 29L29 0',amber,4)+O(14.5,14.5,3.6,pale)
    cells=''.join(M(cell,x,y) for y in (0,42,84) for x in ((0,48) if y!=42 else (24,)))
    defs=('<pattern id="diamond" width="29" height="29" patternUnits="userSpaceOnUse">'+diag+'</pattern>'+
          '<pattern id="hex" x="208" y="103" width="48" height="84" patternUnits="userSpaceOnUse">'+rect(0,0,48,84,bronze)+cells+'</pattern>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="896" height="768" viewBox="0 0 896 768" stroke-linejoin="round" stroke-linecap="round">'
            '<defs>'+defs+'</defs>'+d+'</svg>')

def slender(tier):
    # 图135上部各面上有额枋、边窄心阔的斜格和小券。中层像的下部较长。
    h=640 if tier==1 else 512
    top=262 if tier==1 else 226
    foot=h-25
    d=rect(0,0,384,h,bronze)+rect(9,8,366,h-16,amber,pale,3)
    d+=rect(18,16,348,51,jade,bronze,4,11)
    d+=M(lotus(0,0),192,42,k=.94,v=.94)
    d+=M(cloud(amber,turq),110,48,k=.98,v=.71)+M(cloud(amber,turq),274,48,k=-.98,v=.71)
    for i,(u,w) in enumerate(((17,76),(94,196),(291,76))):
        d+=rect(u,78,w,h-102,'url(#tile)',bronze,5,15)
        d+=rect(u+6,86,w-12,h-119,'none',pale,3,12)
        if i!=1:
            for q in range(150,h-32,105):
                d+=M(lotus(0,0,clay),u+w//2,q,k=.95,v=.95)
        else:
            for y in (127,198):
                for x in (140,192,244):d+=M(lotus(0,0,cinn),x,y+(18 if x==192 else 0),k=.78,v=.75)
    for r,fill in ((107,bronze),(101,pale),(96,ochre),(90,turq),(85,ink)):
        ll=top+103
        d+=P(f'M{192-r} {foot}V{ll}A{r} {r} 0 0 1 {192+r} {ll}V{foot}Z',fill)
    sy=(foot-top-35)/365
    d+=M(figure(),192-.645*448,top+23-368*sy,k=.645,v=sy)
    d+=rect(0,h-22,384,22,bronze,ink,2)+rect(13,h-18,358,9,pale)
    grid=trace('M0 0L27 27M0 27L27 0',amber,3)+O(13.5,13.5,4,pale)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="384" height="{h}" viewBox="0 0 384 {h}" stroke-linejoin="round" stroke-linecap="round">'
            '<defs><pattern id="tile" width="27" height="27" patternUnits="userSpaceOnUse">'+rect(0,0,27,27,jade)+grid+'</pattern></defs>'+d+'</svg>')

def material(tier=0):
    import cairosvg
    w,h=((896,768),(384,640),(384,512))[tier]
    raw=cairosvg.svg2png(bytestring=(art() if not tier else slender(tier)).encode(),output_width=w*2,output_height=h*2)
    im=Image.open(io.BytesIO(raw)).convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
    a=np.asarray(im,dtype='u1')
    bits=qmap()[tuple((a>>3).transpose(2,0,1))]
    assert bits.shape==(h,w) and 4<=bits.min()<=bits.max()<248
    return bits

def embed(out,plan,maps):
    from zones.fahui import SHRINE,FILLS
    first=plan['last']+1
    assert first==plan['first']+len(maps)
    axes=[('south',0,1),('west',-1,0),('north',0,-1),('east',1,0)]
    sides=[];images=[]
    # 图档可读出的纵向分格仍按方块位置对齐。斜面不加悬空平面。
    for tier,(name,radius,y,rows)in enumerate((
        ('方层',5,80,[[FILLS[q] for q in row]for row in SHRINE]),
        ('八角层',4,93,[['cut_sandstone',mid,'cut_sandstone'] for mid in
          ['cut_red_sandstone','black_terracotta','yellow_terracotta','chiseled_sandstone','chiseled_red_sandstone']]),
        ('圆层',3,104,[['cut_sandstone',mid,'cut_sandstone'] for mid in
          ['cut_red_sandstone','black_terracotta','yellow_terracotta','chiseled_sandstone']]))):
        a=material(tier)
        w,h=len(rows[0]),len(rows)
        file='法慧寺多宝塔'+name+'龛面.png'
        Image.fromarray(palette()[a]).save(out/file)
        images.append(dict(tier=tier,file=file,size=[w*128,h*128],first=plan['last']+1,count=w*h*4,sha256=hashlib.sha256(a.tobytes()).hexdigest()))
        for j,(side,dx,dz) in enumerate(axes):
            sides.append(dict(side=side,x=3796+radius*dx,z=769+radius*dz,y=y,first=plan['last']+1))
            for r,row in enumerate(reversed(rows)):
                for k,base in enumerate(row):
                    u=3796+radius*dx+(k-w//2)*dz
                    v=769+radius*dz-(k-w//2)*dx
                    assert images[-1]['first']+w*h*j+w*r+k==plan['last']+1
                    plan['panels'].append(dict(no=-6-4*tier-j,text='法慧寺多宝塔'+name+'龛饰',p=[u,y-r,v],side=side,sid=0,
                              tiles=1,base=base,first=plan['last']+1))
                    maps.append(a[r*128:r*128+128,k*128:k*128+128].copy())
                    plan['frames']+=1
                    plan['last']+=1
    plan['shrines']=dict(first=first,last=plan['last'],sides=sides,count=plan['last']+1-first,images=images,
        source='资料3页55立面、资料5页157图135和资料570页125至126。方层密龛和斜格，八角层与圆层狭长券口依图。斜面用方块表示。菩萨面容、姿态、衣褶、设色与同层四幅复用为艺术推拟。')
if __name__=='__main__':
    out=Path('tmp/ftest29')
    out.mkdir(exist_ok=True,parents=True)
    plan=dict(first=246,last=245,frames=0,panels=[])
    maps=[]
    embed(out,plan,maps)
    print('PASS',len(maps),plan['shrines'])
