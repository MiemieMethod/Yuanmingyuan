"""五处断面从已发布存档复读。保留朝向、上下半砖和楼梯凹口。"""
from lineextract65 import *
from PIL import ImageDraw,ImageFont
import io
out=sub
Z=tmp/'trial75/check'
m=read(Z/'waterfront-game.json')
historic=tmp/'audit71/步行网络/存档复读'
histmeta=read(historic.parent/'Java复读.json')
assert histmeta['different']==0 and histmeta['zip']==read(tmp/'audit72/前湖石岸与长春园环路/两版水位校验.json')['archives'][0]
for v in histmeta['rows']:
 assert sha(historic/f"{v['x']}-{v['z']}.deflate")==v['sha']
for path in (old,cur):checkSRC(path)
old63=tmp/'audit73/步行网络/存档复读'
check63=read(old63.parent/'Java复读.json')
assert check63['zip']==read(tmp/'audit74/桃花洞与三园戏台/两版水位校验.json')['archives'][0]and check63['different']==0
for v in check63['rows']:assert sha(old63/f"{v['x']}-{v['z']}.deflate")==v['sha']
before=tmp/'audit72/步行网络/存档复读'
priorMeta=read(before.parent/'Java复读.json')
assert priorMeta['different']==0 and priorMeta['zip']==read(tmp/'audit73/两垣过水与横河院落/两版水位校验.json')['archives'][0]
for pair in priorMeta['rows']:
 assert sha(before/f"{pair['x']}-{pair['z']}.deflate")==pair['sha']
col={'dirt':'#ba9c77','coarse_dirt':'#946b4c','grass_block':'#a99468','packed_mud':'#795540','sand':'#e0c889','stone':'#938d83','andesite':'#838d83','tuff':'#63766b','mossy_cobblestone':'#79836b','clay':'#bcb3a6','gravel':'#a5a08f','polished_andesite':'#66797b','stone_bricks':'#495e5c','smooth_stone':'#aaaca0','white_terracotta':'#e4c3a8','deepslate_tiles':'#384346','deepslate_tile_slab':'#384346','water':'#4496a6','chiseled_stone_bricks':'#394e51','cobblestone':'#868878','andesite_slab':'#818782','andesite_stairs':'#818782','polished_andesite_stairs':'#66797b'}
pine='#163c34';cinn='#a43823';gold='#eab74b';dark='#194c49';teal='#176173';black='#455c53';gray='#cbc9b8';bg='#f7f4e9';white='#fffdf7'
col.update(stone_brick_slab='#536461',smooth_stone_slab='#abb1ad',deepslate_brick_slab='#3d4e50',polished_andesite_slab='#677d78',light_gray_terracotta='#cebc9e',lily_pad='#628760')
w0=1920
@lru_cache(None)
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc'if b else'msyh.ttc'),n)
def text(x,y,s,n=23,fill=pine,side='lm',bold=False):
    f=font(n,bold)
    b=draw.textbbox((x,y),s,font=f,anchor=side)
    assert 0<=b[0] and b[2]<w0 and 0<=b[1] and b[3]<=im.height,(s,b)
    draw.text((x,y),s,font=f,fill=fill,anchor=side)
def line(x,y,u,v,fill=gray,n=2):draw.line((x,y,u,v),fill,n)
def header(k,name,where,subtitle,high=1390):
    global im,draw
    im=Image.new('RGB',(w0,high),bg);draw=ImageDraw.Draw(im)
    text(72,58,'圆明三园   /   第六十五版     ·     水陆剖面      '+k,24,cinn,bold=True)
    text(1848,58,'JAVA    1.20.1       /       方块复读',22,black,'rm')
    line(72,96,1848,96)
    text(72,158,name,49,pine,bold=True)
    text(1848,165,where,26,teal,'rm')
    text(72,231,subtitle,27,black)
def footer(t,s):
    y=im.height-154
    line(72,y,1848,y)
    text(72,y+50,t,25,pine,bold=True)
    text(72,y+101,s,23,black)
def legend(y):
    for x,k,label in [(132,'water','水'),(277,'dirt','土'),(425,'clay','黏土'),(614,'gravel','沙砾'),(804,'sand','沙'),(968,'andesite','安山岩'),(1195,'polished_andesite','磨制安山岩'),(1470,'stone_bricks','石砖')]:
        draw.rectangle((x,y-12,x+24,y+12),fill=col[k]);text(x+39,y,label,21,black)
    text(1846,y,'每列一格',21,teal,'rm')
def strip(grid,coords,lo,hi):
    return [[int(stack(grid,x,z)[y-c.LOW])for y in range(lo,hi+1)] for x,z in coords]
def grid(A,x,y,lo,hi,sw,sh,axis,start,ticks):
    for v in range(lo,hi+1):
        b=y+(hi-v)*sh
        if v%3==0 or v==65:text(x-17,b+sh*.5,'Y'+str(v),18,teal if v==65 else black,'rm',v==65)
        for i,row in enumerate(A):
            k=row[v-lo];n=NAME[k];p=PROP[k];left=x+i*sw
            u=left+sw-2;end=b+sh-2
            if n in ('air','cave_air'):continue
            if n in ('grass','fern'):
                for a1 in (-5,5):line(left+sw//2,end,left+sw//2+a1,b+sh//2,'#729060',3)
                continue
            clr=col[n]
            if n.endswith('_stairs'):
                assert p['facing']in ('south','north') and axis=='Z'and p['shape']=='straight'
                e,f=(b,b+sh//2-1) if p['half']=='top'else (b+sh//2,end)
                draw.rectangle((left,e,u,f),clr)
                a1,a2=(left,left+sw//2-1)if p['facing']=='north'else(left+sw//2,u)
                draw.rectangle((a1,b,a2,end),clr)
            elif n.endswith('_slab'):
                assert p['type']in ('top','bottom')
                draw.rectangle((left,b if p['type']=='top'else b+sh//2,u,end if p['type']=='bottom'else b+sh//2-1),clr)
            else:draw.rectangle((left,b,u,end),clr)
            if n=='water' and (v==hi or NAME[row[v+1-lo]]!='water'):line(left,b+2,u,b+2,'#b9efe8')
            if n=='grass_block':line(left,b+2,u,b+2,'#689065',6)
    edge=y+(hi-lo+1)*sh
    line(x,edge,x+len(A)*sw,edge)
    for i in ticks:
        at=x+(i-start+.5)*sw
        line(at,edge,at,edge+9)
        text(at,edge+28,axis+str(i),18,black,'mm')
def bracket(x,y,start,sw,u,v,caption,ink=cinn):
    left=x+(u-start)*sw;right=x+(v-start+1)*sw-2
    line(left,y,right,y,ink,3);line(left,y,left,y+12,ink,3);line(right,y,right,y+12,ink,3)
    text((left+right)/2,y-25,caption,23,ink,'mm',True)
def label(y,s,n):
    text(72,y,s,29,cinn,bold=True);text(266,y,n,24,pine,bold=True)
def writeout(name):
    c.check();p=sub/(name+'.png');im.save(p,optimize=True)
    preview=im.copy();preview.thumbnail((960,895),Image.Resampling.LANCZOS);preview.save(tmp/('field75/'+name+'.webp'),quality=95)
    return {p.name:sha(p)}
def savecols(title,pts,lo,hi,groups):
    p=sub/(title+'.csv')
    with p.open('w',encoding='utf-8-sig',newline='')as f:
        q=csv.writer(f,lineterminator='\n')
        q.writerow(['版次','列序','X','Z','Y','方块','状态'])
        for edition,A in groups:
            for i,((x,z),col1)in enumerate(zip(pts,A)):
                for j,k in enumerate(col1):q.writerow([edition,i,x,z,lo+j,NAME[k],','.join(f'{l}={r}'for l,r in PROP[k].items())])
            assert len(A)==len(pts)and all(len(s)==hi-lo+1 for s in A)
    return {p.name:sha(p)}
def drawboth(kind):
    if kind=='quay':
        lo,hi,sw,sh,axis,start=60,70,32,25,'Z',2200
        pts=[(1304,z)for z in range(start,2253)];ticks=[2200,2205,2210,2213,2220,2227,2232,2240,2247,2252]
        header('01','前湖石嘴与院前水面','北    →    南       /       X 1304','沿九洲清晏中轴向南看。殿前齐阶在北边院内，图中贴水的几级叠石另属岸线。')
        captions=['原来的两格水留在石嘴前，南面被岸土和路带挡住。','第 62 版起撤去中间的高地和石路，水从石嘴前接到前湖。']
        title='前湖石嘴南北剖面'
        foot=['同一条剖线，Z2213 至 Z2239 的 27 格已恢复水面。整个修整区保留了 317 处岸石，新增 5,435 列水。','据样 010-3、样 011-3 与故宫书 00005462、00004140 校岸形。临水石嘴取宽十三格，石级和水深为推拟。']
    else:
        lo,hi,sw,sh,axis,start=62,75,39,21,'X',1070
        pts=[(x,2535)for x in range(start,1113)];ticks=[1070,1075,1079,1084,1090,1098,1105,1112]
        header('02','宫前横沟的两处水口','西    →    东       /       Z 2535','横沟近宫墙时先穿过土路，隔一段短沟再从墙下过水。左为路下新口，右为墙下原口。')
        captions=['原有土路把沟水分成两截，东侧的宫墙下已经通水。','第 62 版起路下改作覆石。原路面与墙头保留，横沟在水面高度连通。']
        title='南垣横沟两水口剖面'
        foot=['X1075 至 X1084 的四排水列重新相接，共 40 列。东侧 X1105 处的旧涵保持原状。','据样 098-3、样 1203 和故宫书 00005462 定相邻水口。石盖、孔宽和构造为推拟，未定原闸名称。']
    arrays=[strip(k,pts,lo,hi)for k in (historic,cur)]
    assert strip(old,pts,lo,hi)==strip(old63,pts,lo,hi)==strip(before,pts,lo,hi)==arrays[1]
    same=lambda y:[a[y-lo]==b[y-lo]for a,b in zip(*arrays)]
    wet=lambda a:[i+start for i,row in enumerate(a)if NAME[row[65-lo]]=='water']
    assert set(wet(arrays[0]))<=set(wet(arrays[1]))
    if kind=='quay':
        assert wet(arrays[0])==[2211,2212]+list(range(2240,2253)) and wet(arrays[1])==list(range(2211,2253))
        assert arrays[0][:11]==arrays[1][:11]
    else:
        assert sorted(set(wet(arrays[1]))-set(wet(arrays[0])))==list(range(1075,1085))
        assert wet(arrays[1])==list(range(1070,1113))and all(all(same(y))for y in range(68,hi+1))
        assert arrays[1][35]==arrays[0][35]
    for j,A in enumerate(arrays):
        l=307+j*437;label(l,'第 %s 版'%(61+j*3),captions[j])
        y=l+79;left=127
        if kind=='quay':
            bracket(left,y-7,start,sw,2206,2210,'岸石',dark)
            bracket(left,y-7,start,sw,2213,2239,'路带隔水'if not j else'复通的 27 格',cinn if not j else teal)
            bracket(left,y-7,start,sw,2240,2252,'前湖',teal)
        else:
            bracket(left,y+58,start,sw,1075,1084,'土路' if not j else'路下石盖')
            bracket(left,y-8,start,sw,1102,1108,'宫墙下旧口',dark)
        grid(A,left,y,lo,hi,sw,sh,axis,start,ticks)
    legend(1187);footer(*foot)
    return {**writeout(title),**savecols(title+'逐格',pts,lo,hi,[(61,arrays[0]),(62,arrays[1]),(63,arrays[1]),(64,arrays[1]),(65,arrays[1])])}
def gate():
    header('03','谐奇趣西夹道怎样跨过五孔闸','北    ←    闸面    ←    南       /       X 3396','从明春门往北，南岸转向东接上西肩，上三级过闸再下三级。脚下是横向过水的五个闸孔。',1470)
    pts=[(3396,z) for z in range(831,875)]
    lo,hi,sw,sh=61,74,38,32
    A=strip(cur,pts,lo,hi)
    gate=read(sub/'西洋楼五孔闸过水复核.json')
    assert gate['zip']==links['archives'][1]
    assert [p[1]for p,q in zip(pts,A) if NAME[q[65-lo]]=='water']==[j for a,b in gate['Z']for j in range(a,b+1)]
    rows=read(auditfile)['journeys']['grand']['trail'][1336:2505]
    assert rows[424][:3]==[3395,69,831]and rows[381][:3]==[3395,69,872]
    assert max(v[5]for v in rows[1:])==.5
    assert all(v[0]==3396 for v in rows[382:421])
    assert [i for i in range(382,421)if rows[i][5]]==[387,388,389,416,417,418]
    x0,y0=126,371
    label(303,'闸身纵剖','自北向南展开，图中箭头指向北岸。')
    grid(A,x0,y0,lo,hi,sw,sh,'Z',831,[831,836,841,845,849,855,859,863,868,874])
    def coord(z,y):return x0+(z-831)*sw,y0+(hi-y+1)*sh-8
    chain=[coord(873,69),coord(868,69)]
    for x in range(867,864,-1):
        y=69+(868-x)
        chain.extend([coord(x+.5,y-.5),coord(x,y)])
    chain.append(coord(839,72))
    for x in range(838,835,-1):
        y=72-(839-x)
        chain.extend([coord(x+.5,y+.5),coord(x,y)])
    chain.append(coord(834,69))
    draw.line(chain,fill=cinn,width=6,joint='curve')
    for zz,yy in [(870,69),(859,72),(846,72),(835,69)]:
        x,y=coord(zz,yy);draw.polygon([(x-15,y),(x+8,y-10),(x+8,y+10)],fill=cinn)
    for i,(left,right)in enumerate(gate['Z']):
        mid=x0+((left+right+1)/2-831)*sw;y=y0+(hi-65+.5)*sh
        text(mid,y,'一二三四五'[i],19,white,'mm',True)
    text(245,478,'北岸下阶',23,dark,'mm',True)
    text(938,379,'西肩脚高 72',24,cinn,'mm',True)
    text(1680,479,'南岸登阶',23,dark,'mm',True)
    legend(905);line(72,952,1848,952)
    label(1002,'过闸平面','第 1365 线，南岸第 376 步至北岸第 424 步。朝北走时从右往左读。')
    def xy(x,z):return round(137+(z-828)*31),round(1181+(x-3394)*19)
    for z in range(830,876):
        for x in range(3389,3400):
            u,v=xy(x,z)
            wet=mat(cur,x,65,z)=='water'
            c1=('#b4d9d7'if wet else '#b7c3a8')if not (3395<=x<=3398 and 837<=z<=867)else('#508e9b'if wet else'#92968e')
            draw.rectangle((u-15,v-9,u+14,v+8),fill=c1)
    loc=[xy(t[0],t[2])for t in rows[376:425]]
    draw.line(loc,fill=white,width=12,joint='curve');draw.line(loc,fill=cinn,width=6,joint='curve')
    for i in (376,398,424):
        u,v=loc[i-376];draw.ellipse((u-10,v-10,u+10,v+10),fill=gold,outline=cinn,width=3)
    text(1817,1101,'南岸向东六格',20,cinn,'rm',True)
    text(206,1091,'北岸接路',23,pine,'lm',True);text(206,1133,'3395   69   831',20,black)
    text(907,1101,'北  ←',22,pine,'mm',True)
    text(1844,1258,'东 ↓',20,black,'rm')
    footer('闸上通路由明春门直达万花阵北折角，共 1,168 步。五孔在 Y65 贯通，孔宽自北至南依次为 3、3、7、3、3 格。','第 62 至 65 版均可通行。闸面收分、石阶与墙脚做法为推拟。平面底色只区分闸身和有无水层，不表示屋顶。')
    title='西夹道五孔闸通行剖面'
    return {**writeout(title),**savecols(title+'逐格',pts,lo,hi,[(65,A)])}
auditfile=a/'环路脚位65.json'
def wy():
    header('04','西垣过水，墙内墙外各有一条路','谐奇趣以西     /     库房北侧','同一处先沿墙看河口，再沿河看断面。上两图向右为南，下图向右为东。半砖按实际摆放方向画出。',2100)
    lo,hi=61,79
    pts=[(3364,z) for z in range(831,875)]
    A=strip(before,pts,lo,hi);B=strip(cur,pts,lo,hi)
    assert B==strip(old,pts,lo,hi)==strip(old63,pts,lo,hi)
    proof=read(Z/'westseal-exported.json')
    assert [p[:2] for p in proof['unjoinedBefore']]==[['outer',42],['inside',28]]
    assert proof['water'][0]==list(range(840,863))
    assert sum(proof['heightBins'].values())==322
    assert all(a[:5]==b[:5]for a,b in zip(A,B))
    assert [z for (x,z),b in zip(pts,B) if NAME[b[65-lo]]=='water']==list(range(840,863))
    for no,arr,ver,description in [(0,A,62,'两岸墙脚相对，水上缺了中段。墙外石路与夹道内的窄肩都在这里中断。'),(1,B,65,'西垣跨过二十三格宽的水面。上接墙帽，下留单跨，水中不添墩。')]:
        y=354+no*517
        label(y-49,'第 '+str(ver)+' 版',description+'     /     X 3364')
        grid(arr,126,y,lo,hi,38,20,'Z',831,[831,835,840,845,851,857,862,867,874])
        if no==0:
            bracket(126,y+152,831,38,840,862,'原缺口',cinn)
        else:
            left=126+9*38
            line(left,y+13*20+7,left+23*38-2,y+13*20+7,'#bcfcfb',4)
    label(1347,'横切河心','沿 Z 851 看西垣两侧。金线和圆点标出两条路的落脚面，脚高均为 Y72。')
    pts2=[(x,851)for x in range(3353,3371)]
    arr=strip(cur,pts2,lo,hi);prior=strip(before,pts2,lo,hi)
    assert arr==strip(old,pts2,lo,hi)==strip(old63,pts2,lo,hi)
    assert all(n[:5]==m[:5]for n,m in zip(arr,prior))
    paths=read(a/'walk-all.json')
    assert paths[1654]['paths'][0][428]==paths[1655]['paths'][0][0]==[3359,72,851]
    assert paths[1656]['paths'][0][49]==[3366,72,851]
    x0,y0=134,1395;sw=92;sh=23
    grid(arr,x0,y0,lo,hi,sw,sh,'X',3353,[3353,3355,3359,3362,3364,3366,3368,3370])
    def xp(u):return x0+(u-3353)*sw+sw//2
    floor=y0+(hi+1-72)*sh
    for xx,cm,ix in [(3359,'库外石路',3359),(3366,'墙内窄肩',3367)]:
        assert NAME[arr[xx-3353][71-lo]]!='air' and all(NAME[arr[xx-3353][v-lo]]=='air'for v in range(72,76))
        cx=xp(xx)
        line(cx-42,floor,cx+42,floor,gold,7)
        draw.ellipse((cx-10,floor-10,cx+10,floor+10),fill=gold,outline=cinn,width=3)
        line(cx,floor-14,cx,floor-60,cinn,2)
        text(cx+27*(ix-xx),floor-83,cm,24,cinn,'mm',True)
    text(xp(3364),y0+12,'西垣',23,pine,'mm',True)
    line(72,1920,1848,1920)
    text(72,1962,'样 1203 与故宫书 00005462 可对照两墙和水道的交会。东边五孔闸有题签，西垣的孔式、石券和双侧踏步依地形推拟。',24,pine,bold=True)
    text(72,2016,'第 1655 线第 428 步在外路，第 1657 线第 49 步在窄肩。过水段下方 322 列保持原河床，水面上净高 2 至 4.5 格。',24,black)
    title='西垣两路与过水剖面'
    return {**writeout(title),**savecols(title+'沿墙逐格',pts,lo,hi,[(62,A),(63,B),(64,B),(65,B)]),**savecols(title+'横切逐格',pts2,lo,hi,[(62,prior),(63,arr),(64,arr),(65,arr)])}
files={**drawboth('quay'),**drawboth('south'),**gate(),**wy()}
write(sub/'前湖与两处穿水剖面.json',dict(archives=links['archives'],historic61=histmeta['zip'],historic62=priorMeta['zip'],files=files,stats=m,sections=[['X',1304,2200,2252],['Z',2535,1070,1112],['X',3396,831,874],['X',3364,831,874],['Z',851,3353,3370]]))
print('PASS sections',len(files),sum((sub/p).stat().st_size for p in files))
