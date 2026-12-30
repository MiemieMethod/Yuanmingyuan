"""三园外墙、园际夹墙和门道。平面控制点用图 7.43 像素，在 098-3、图89上复核。
形制和高度并无完整测绘，按图册尺度、院墙与门座比较推拟。"""
from voxel import P
from timber import gate,hall
import perimeter, zaoyuan, chunhe, ruofan, liumeng, cangmi
from math import hypot
from random import Random
# 各园围合范围。边界不等于每一条墙的中心线。
YMY=[(72,911),(72,311),(545,317),(558,316),(571,318),(918.25,323),(925,317),(963,318),(962,419),(914,420),(911,794),(596,791),(594,923),(72,911)]
CCY=[(910,795),(914,336),(963,338),(962,419),(1073,421),(1075,405),(1150,406),(1151,424),(1340,428),(1331,842),(1243,842),(1233,929),(1103,930),(1097,802)]
QCY=[(576,1062),(601,955),(638,954),(650,910),(756,909),(764,839),(822,839),(832,802),(1082,805),(1113,983),(1124,1066),(1135,1067),(1143,1130),(1121,1135),(1052,1142),(1000,1145),(965,1140),(869,1150),(786,1226),(642,1221),(645,1066)]
# 朱强三山五园工作室图（588，文件10–13）下的单墙，按151、样086-4、097-2的折势落位。
# 坐标是配准后的模型格。东岸不设无据的穿墙门。南折避开宫门外四局与内侧三间横房。
Q_EAST66=[(3916,2076),(4048,2076),(4056,2080),(4059,2116),(4065,2168),
 (4072,2183),(4089,2194),(4120,2206),(4137,2222),(4143,2249),
 (4138,2320),(4134,2404),(4130,2528),(4133,2580),(4144,2652),
 (4150,2700),(4162,2812),(4170,2884),(4173,2912),(4173,2932),
 (4178,2996),(4186,3052),(4189,3085),(4189,3116),(4193,3137),
 (4268,3141),(4274,3220),(4279,3314),(4155,3324),(4040,3334),
 # 样100-3、088-1。由宫门栅东向东，转南再东，直房在墙外，小横排在墙内。
 (4009,3346),(3979,3346),(3979,3304),(3924,3304)]
# 先以588卷首确认单、复；勘察第12–16段、098-3和准底各图复核折点与夹道。
# 两垣间距随既有门院退让。山门水关贴合原墙，不改变沿用的端点。
PAIRS66={
 '紫碧山房北内垣':[(112,135),(320,116),(667,99)],
 '大北门以西外垣':[(112,92),(318,78),(670,76),(1508,91),(1760,93),(1903,89),(1932,89)],
 '大北门以东外垣':[(2020,89),(2110,95),(2341,98),(3213,111),(3444,116)],
 '万花阵北外垣':[(3444,116),(3596,120),(3592,524)],
 '方河东外垣':[(5104,564),(5104,601),(5119,779)],
 '方河以南内垣':[(5084,716),(5100,779)],
 '七孔闸南至门外垣':[(5118,817),(5116,835),(5111,1325),(5113,1402),(5124,1443)],
 '大东门南外垣':[(5119,1529),(5117,1536),(5112,1580),(5109,1960),(5100,2195),(5100,2216),(5076,2216)],
 '东楼门北折外垣':[(2214,2073),(2290,2073),(2540,2065),(2820,2056),(3020,2049),(3166,2048)],
 '秀清村门东南连垣':[(3403,2048),(3600,2051),(3790,2055),(3888,2056)],
 '太平村西南界':[(2192,2148),(2191,2240),(2189,2350),(2184,2538),(2184,2578),(2255,2587)],
 '太平村西北界':[(2192,2140),(2192,2116),(2197,2109),(2208,2105),(2290,2105),(2530,2099),(2770,2090),(2789,2090),(2982,2080),(3016,2080),(3050,2068),(3166,2067),(3173,2067)],
 '太平村南门东':[(2265,2587),(2270,2587),(2270,2559),(2307,2559)],
 '太平村侧门':[(2270,2587),(2270,2635)],
 '西爽村南接':[(2270,2649),(2270,2660),(2293,2660)],
 '西爽村北夹院':[(2290,2559),(2290,2502),(2323,2502)],
 '北夹院小折':[(2290,2534),(2311,2534)],
 '西渠西岸':[(2982,2080),(2989,2102),(2980,2140),(2983,2176),(2981,2211)],
 '绮春园西北山墙':[(3173,2067),(3171,2076),(3112,2143),(3105,2155),(3097,2155),(3089,2170),(3076,2186)],
 '松风萝月北垣':[(3195,2067),(3252,2070),(3496,2077),(3690,2077),(3818,2076),(3888,2076)],
}
DIVIDE66={
 '夹岸南段':[(3091,2196),(3077,2226),(3074,2280),(3084,2314),(3091,2332),(3102,2355),(3110,2375),(3120,2392)],
 '春泽斋西山嘴':[(3120,2392),(3141,2392),(3144,2396),(3130,2423),(3115,2445),(3100,2475),(3095,2498),(3095,2531),(3098,2537),(3098,2542)],
 '生冬室河桶':[(3098,2542),(3046,2542),(3031,2551),(3031,2568)],
 '四宜书屋西南垣':[(2937,2708),(2932,2732),(2929,2754),(2929,2782),(2939,2797),(2946,2821),(2952,2835),(2974,2843),
              (3003,2846),(3027,2841),(3041,2834),(3053,2835),(3077,2847),(3090,2852),(3115,2854),(3163,2854)],
 '四宜书屋东添垣':[(3056,2708),(3055,2736),(3049,2751),(3039,2761),(3025,2767),(3021,2773),(3021,2807),(3030,2820),(3041,2834)],
 '南山至正觉寺':[(3163,2854),(3184,2860),(3194,2873),(3205,2901),(3207,2945),
               (3206,2984),(3212,3011),(3212,3070),(3212,3092),(3225,3106),(3248,3112),(3248,3120)]
}

def _joint66(p):
    pts=[]
    for x,z,h in segments(_pixel66(p)):
        if pts:
            if pts[-1]==(x,z):continue
            a,c=pts[-1]
            if a!=x and c!=z:pts.append((a,z)if h else(x,c))
        pts.append((x,z))
    return pts
Q_SLUICES66=[(4173,2922,2),(4189,3100,5)]
def _pixel66(a):return [(64+x/4,288+z/4)for x,z in a]
# 一条分界线只书写一次，以免两组檐瓦相交。
WALLS=[
 [(72,911),(72,311),(94,311),(546,317),(549,316),(567,316),(570,317.25),(918.25,323),(946,326),(949,339),(963,340),(962,419),(1075,421),(1076,406),(1150,407),(1151,424),(1340,429),(1336,648),(1336,778),(1333,837),(1333,842),(1325,842),(1240,841),(1225,834),(1223,827),(1194.5,828)],
 [(1154.5,828),(1106,828),(1100,824),(1099,806),(1094,801),(955,798),(912,796),(597,792),(594,922),(407,919)],
 [(367,918),(148,913),(82,911),(72,911)],
 [(918.25,323),(914,402),(914,478),(912.5,599),(911.5,749),(911,796)],
 _pixel66(Q_EAST66),
 [(1005,1114),(1000,1137),(971,1135),(921,1140),(916,1136)],
 [(875,1136),(871,1145),(848,1157),(781,1224),(644,1218),(646,1066),(579,1062),(580,1018),(597,965),(599,953),(637,953),(643,916),(647,910),(707,910),(754,910),(757,893),(761,839),(809.25,840.75)],
 [(1005,1114),(1045,1114)]
]
# 59 以后，WALLS[0] 中间两段仅供原纹理序列推进，不再是竣工墙线。
# 落在东北街心的南折旧垣退去，万花阵山后内线由西洋楼负责。东七孔闸北侧收角从横塞改平行。
def omit59(x,z):
    return (3417<x<=3596 and z<524)or(x>=5098 and 565<=z<=778)
def built_segments59():
    # 校核 / 整地用。先北垣至两园分界，再由万花阵东南转角沿北墙至方河东北。
    p=WALLS[0]
    yield p[:p.index((918.25,323))+1]
    yield p[p.index((962,419)):p.index((1340,429))+1]
    yield [(1339,482.75),*p[p.index((1336,648)):]]
    yield from WALLS[1:]

# 另行建屋的宫门所在墙段留缺口。折点位置精度小于建筑开间。
OPENINGS=[(1025,1114,19,9),(893,1121,15,8)]
# 门屋与水关。资料未明的边门以朴素灰瓦门座处理。
GATES=[
 ('大北门',558,316,'n',47),('西北门',72,437,'w',19),('藻园门',72,915.5,'w',15),
 ('西南门',216,914.5,'s',17),('福园门',556.75,921.75,'s',15),
 ('明春门',912.5,599,'e',45),('秀清村门',860,795.25,'s',23),('东楼门',596.25,824,'e',23),
 ('蕊珠宫门',914,409,'e',17),('长春园大东门',1336,659.5,'e',55),
 ('绿油门',911.5,748,'e',27),('茜园门',1039.5,799.75,'s',17),
 ('西爽村宫门',631.5,948.5,'w',15),
 ('运料门',579.25,1048,'w',13),
 ('绮春园南夹门',724,1221,'s',15)]
def segments(pts):
    for (u,v),(U,V) in zip(pts,pts[1:]):
        x,z=P(u,v); X,Z=P(U,V)
        n=max(abs(X-x),abs(Z-z))
        hori=abs(X-x)>=abs(Z-z)
        for i in range(n+1):
            yield (x+round(i*(X-x)/n),z+round(i*(Z-z)/n),hori)

# 水关位置由图 7·43 水线与园墙交点控制。剖面依园中砖石券口推定。
# along_z 表示水流沿 Z 方向穿过东西向园墙。宽度为以中心为准的半宽。
WATERGATES=((5101,799,False,8),(3462,3404,True,3),(3399,852,False,11),(332,2500,True,7),(3404,388,False,3))
MULTI={(5101,799):[(-8,-8),(-6,-6),(-4,-4),(-2,2),(4,4),(6,6),(8,8)],
       (3399,852):[(-11,-9),(-7,-5),(-3,3),(5,7),(9,11)]}
def watergate(b,x,z,along_z,r):
    if (x,z) in MULTI:
        sluice(b,x,z,MULTI[x,z])
        return
    if (x,z)==(3404,388):b.water(3394,385,3430,391)
    def pos(j,k):
        return (x+j,z+k)if along_z else(x+k,z+j)
    # 洞底保持完整净水，两侧立石墩，券顶接连续的墙身。
    b.water(*pos(-r,-9),*pos(r,9))
    for j in range(-r-1,r+2):
        bearing=abs(j)>r
        rise=round((1-(j/(r+1))**2)**.5*3)
        soffit=67+rise
        for k in range(-3,4):
            u,v=pos(j,k)
            if bearing:
                b.fill(u,61,v,u,69,v,'stone_bricks')
                b.set(u,70,v,'polished_andesite')
                b.set(u,71,v,'chiseled_stone_bricks'if abs(k)==3 else 'stone_bricks')
            else:
                b.fill(u,soffit,v,u,71,v,'polished_andesite' if abs(k)==3 else 'stone_bricks')
                if abs(k)==3:
                    b.set(u,soffit,v,'chiseled_stone_bricks' if j==0 else 'stone_bricks')
                    b.set(u,72,v,'stone_brick_slab')
                if j!=0 and abs(j)>=r-1:
                    f=(('east'if j>0 else'west') if along_z else('south'if j>0 else'north'))
                    b.set(u,soffit-1,v,'stone_brick_stairs[facing='+f+',half=top]')
            if abs(k)<=2:b.set(u,72,v,'stone_bricks')
    # Short stone wing walls stop at water level before the bank opens.
    for side in (-1,1):
        for sign in (-1,1):
            for k in range(4,7):
                u,v=pos(side*(r+1+(k==6)),sign*k)
                cap=70-(k-3)
                b.fill(u,61,v,u,cap,v,'stone_bricks')
                b.set(u,cap+1,v,'smooth_stone_slab')

def sluice(b,x,z,holes):
    """卷六 38 页。开口数有记载，闸墩尺度按原河床和方块通行宽度分配。"""
    r=holes[-1][-1]; middle=len(holes)//2
    b.water(x-10,z-r,x+10,z+r)
    for j in range(-r-1,r+2):
        n=next((q for q,(p,h) in enumerate(holes) if p<=j<=h),None)
        v=z+j
        if n is None:
            b.fill(x-3,60,v,x+3,71,v,'stone_bricks')
            for sign in (-1,1):
                u=x+sign*3
                b.fill(u,64,v,u,68,v,'polished_andesite')
                b.set(u,69,v,'chiseled_stone_bricks')
                b.set(u,70,v,'smooth_stone')
                if abs(j)>r:
                    b.fill(u+sign,61,v,u+sign,68,v,'stone_bricks')
                    b.set(u+sign,69,v,'smooth_stone_slab')
        else:
            a,c=holes[n]
            soffit=69+(a<j<c) if n==middle else 67+(a<j<c)
            b.fill(x-3,soffit,v,x+3,71,v,'stone_bricks')
            for sign in (-1,1):
                u=x+sign*3
                b.set(u,soffit,v,'chiseled_stone_bricks' if j==(a+c)//2 else 'polished_andesite')
                if n!=middle:b.set(u,70,v,'polished_andesite')
        b.fill(x-3,71,v,x+3,71,v,'smooth_stone')
        b.fill(x-2,72,v,x+2,72,v,'stone_bricks')
        for sign in (-1,1):b.set(x+3*sign,72,v,'stone_brick_slab')
    for sign in (-1,1):
        for j in (-1,1):
            b.fill(x+4*sign,61,z+(r+1)*j,x+7*sign,67,z+(r+2)*j,'stone_bricks')
            b.fill(x+5*sign,68,z+(r+1)*j,x+7*sign,68,z+(r+2)*j,'smooth_stone_slab')

def _zao_reading(b):
    """样1203藻园西院。书屋前留庭，回廊在西北折进。贮清书屋以《日下旧闻考》方位为据。"""
    from timber import gallery
    # 旧横廊直抵中门，将其东段收在西山墙外，空出面向旷然堂的三间。
    # 只取横廊本身的轮廓，保留贮清书屋的北侧临竹台阶、南侧门额和挑檐。
    from voxel import B
    run=B()
    gallery(run,117,69,2378,146,2378)
    for p,m in run.blocks.items():
        x,y,z=p
        if x>127 and b.get(*p)==m:
            b.set(x,y,z,'air')
    # 卷152第70页第三图。方形柱础压边石，条石横到廊心。转折取其关系，不套用照片透视量尺。
    gallery(b,127,69,2378,127,2360)
    gallery(b,127,69,2360,134,2360)
    for z in (2360,2366,2372,2378):
        b.fill(125,69,z,129,69,z,'smooth_stone')
        for x in (125,129):
            b.set(x,69,z,'polished_andesite')
    for x in (125,129):
        b.fill(x,69,2360,x,69,2378,'polished_andesite')
    for z in (2358,2362):
        b.fill(127,69,z,134,69,z,'polished_andesite')
    b.fill(134,69,2358,134,69,2362,'smooth_stone')
    # 西端收进半开间门套。北门和书屋齐平，转折处不可留柱压住廊心。
    b.fill(133,69,2361,135,69,2363,'polished_andesite')
    b.fill(133,70,2360,135,73,2363,'air')
    b.fill(133,74,2362,135,74,2363,'dark_oak_log[axis=x]')
    for x in (132,136):
        b.fill(x,70,2363,x,74,2363,'stripped_dark_oak_log')
        b.fill(x,70,2362,x,73,2362,'stripped_mangrove_log')
        b.set(x,70,2362,'polished_andesite')
        b.set(x,74,2362,'dark_prismarine')
    b.fill(133,75,2361,135,75,2362,'dark_oak_log[axis=x]')
    # 南北端铺面接院路。西廊向内留出看竹的一段坐槛。
    for a,c in ((2378,2380),(2358,2360)):
        b.fill(131,68,a,140,68,c,'andesite')
    b.fill(140,68,2375,148,68,2381,'andesite')
    b.fill(141,69,2375,147,69,2375,'stone_brick_stairs[facing=north]')
    b.fill(142,69,2361,146,69,2361,'stone_brick_stairs[facing=south]')
    b.fill(125,70,2367,125,70,2371,'spruce_planks')
    b.fill(126,70,2367,126,70,2371,'spruce_slab')
    b.fill(125,71,2367,125,71,2371,'dark_oak_fence')
    for z in (2367,2371):
        b.set(125,70,z,'dark_oak_planks')
    # 回廊转角处补齐柱础和石条收边。廊心一线青砖，有别于露天院路。
    for x,z in ((125,2360),(125,2366),(125,2372),(129,2366),(129,2372),(134,2358)):
        b.set(x,69,z,'smooth_stone')
        b.set(x,70,z,'polished_andesite')
        b.fill(x,71,z,x,72,z,'stripped_mangrove_log')
        b.set(x,73,z,'dark_prismarine')
    b.fill(127,69,2360,127,69,2378,'stone_bricks')
    b.fill(126,69,2379,129,69,2380,'polished_andesite')
    b.fill(127,70,2378,127,72,2380,'air')
    b.fill(126,69,2381,128,69,2381,'stone_brick_stairs[facing=north]')
    b.fill(128,69,2358,133,69,2358,'polished_andesite')
    b.fill(130,69,2357,132,69,2357,'stone_brick_stairs[facing=south]')
    # 面院红棂。按近人画中两侧下槛较深、窗格连缀的立面关系补，未见装修原档。
    for centre in (135,153):
        for x in range(centre-3,centre+4):
            k=abs(x-centre)
            if k==3:
                b.fill(x,70,2371,x,74,2371,'stripped_mangrove_log')
                continue
            b.fill(x,70,2371,x,71,2371,'dark_oak_planks')
            b.fill(x,72,2371,x,73,2371,'white_stained_glass_pane' if k!=1 else 'mangrove_fence')
            b.set(x,74,2371,'mangrove_planks')
            if k<=1:
                b.set(x,73,2372,'mangrove_trapdoor[facing=south,half=top]')
        for x in (centre-2,centre+2):
            b.set(x,72,2372,'mangrove_trapdoor[open=true,facing=south,half=bottom]')
            b.set(x,73,2372,'mangrove_trapdoor[open=true,facing=south,half=bottom]')
    # 南面明间前开三格。原门额从前廊中露出。
    for x in (140,148):
        b.fill(x,70,2371,x,74,2371,'stripped_mangrove_log')
        b.fill(x,70,2373,x,74,2373,'stripped_mangrove_log')
        b.set(x,70,2373,'polished_andesite')
        b.fill(x,75,2363,x,75,2373,'dark_oak_log[axis=z]')
    b.fill(143,70,2371,145,73,2371,'air')
    for x in (141,142,146,147):
        b.set(x,70,2371,'mangrove_planks')
        b.fill(x,71,2371,x,73,2371,'mangrove_fence')
        b.set(x,74,2371,'dark_oak_planks')
    # 两次间分读写与暂憩，书架移离北窗。所有家具只表用途。
    b.fill(132,70,2364,156,74,2370,'air')
    for x in (140,148):
        b.fill(x,74,2364,x,74,2370,'dark_oak_log[axis=z]')
        for j in (2364,2370):
            b.fill(x,70,j,x,73,j,'stripped_dark_oak_log')
            b.set(x,73,j+(1 if j==2364 else -1),
                  'spruce_stairs[facing='+('north' if j==2364 else 'south')+',half=top]')
    # 室内次梁下露出撑头，周边收入木板顶，明间贯通，保持书案上空亮度。
    for x0,x1 in ((132,139),(141,147),(149,156)):
        b.fill(x0,75,2364,x1,75,2370,'stripped_spruce_log[axis=z]')
        b.fill(x0,75,2367,x1,75,2367,'dark_oak_log[axis=x]')
        for x in (x0,x1):
            side='west' if x==x0 else 'east'
            b.set(x,74,2367,'spruce_stairs[half=top,facing='+side+']')
    b.fill(141,74,2371,147,74,2371,'dark_oak_log[axis=x]')
    # 西次间槛下。转向西北门的通道留在榻和壁架之间。
    b.fill(133,70,2369,138,70,2370,'spruce_planks')
    b.fill(134,71,2369,137,71,2370,'light_gray_carpet')
    b.set(133,71,2370,'dark_oak_slab')
    b.set(138,71,2370,'dark_oak_slab')
    b.fill(135,70,2368,136,70,2368,'dark_oak_slab')
    b.fill(135,71,2369,136,71,2369,'spruce_slab')
    for x in (137,139):
        b.fill(x,70,2364,x,73,2364,'stripped_spruce_log')
    b.fill(138,70,2364,138,72,2364,'bookshelf')
    b.set(138,73,2364,'dark_oak_slab')
    # 东次间两组壁柜夹山墙小窗。书案下有膝部净空，南侧看向前院。
    for z in (2364,2368):
        b.fill(156,70,z,156,72,z+2,'bookshelf')
        for j in (z,z+2):
            b.fill(156,70,j,156,72,j,'stripped_spruce_log')
        b.fill(156,73,z,156,73,z+2,'dark_oak_slab')
    b.fill(150,70,2364,154,70,2364,'dark_oak_planks')
    b.fill(150,71,2364,154,71,2364,'spruce_slab')
    b.set(151,71,2364,'potted_bamboo')
    b.fill(150,70,2368,154,70,2368,'dark_oak_slab[type=top]')
    for x in (150,154):
        b.set(x,70,2368,'dark_oak_planks')
    b.set(150,71,2368,'lantern')
    b.set(154,71,2368,'polished_blackstone_pressure_plate')
    b.set(152,70,2367,'spruce_stairs[facing=north]')
    b.set(149,70,2365,'lectern[facing=south]')
    b.fill(153,71,2364,154,71,2364,'dark_oak_planks')
    b.set(153,72,2364,'dark_oak_trapdoor[half=bottom,facing=north]')
    b.set(154,72,2364,'dark_oak_trapdoor[half=bottom,facing=north]')
    b.fill(149,75,2365,155,75,2365,'spruce_log[axis=x]')
    b.fill(133,75,2368,139,75,2368,'spruce_log[axis=x]')


def _southwest_leaf(b,x,z):
    """西南门。样1203门位，明善清查提及门扇。门扇靠北收，墙色和分格推拟。"""
    # 原门身各柱线不动。两面踏跺对齐当心，阶前留整格平地。
    for v,face in ((-5,'south'),(5,'north')):
        b.fill(x-5,69,z+v,x-4,69,z+v,'air')
        b.fill(x-3,69,z+v,x+3,69,z+v,'stone_brick_stairs[facing='+face+']')
    b.fill(x-1,69,z-4,x+1,69,z+4,'smooth_stone')
    b.fill(x-7,74,z,x+7,74,z,'dark_oak_log[axis=x]')
    for q in (-1,1):
        a,c=sorted((x+q*3,x+q*7))
        b.fill(a,70,z,c,70,z,'stone_bricks')
        b.fill(a,71,z,c,73,z,'red_terracotta')
        b.fill(x+5*q,70,z,x+5*q,73,z,'stripped_mangrove_log')
        b.fill(x+2*q,70,z-2,x+2*q,73,z,'mangrove_planks')
        b.fill(x+2*q,70,z-1,x+2*q,70,z,'polished_andesite')
        b.set(x+2*q,72,z+1,'dark_oak_button[face=wall,facing=south]')
        b.fill(x+2*q,74,z-2,x+2*q,74,z-1,'dark_oak_log[axis=z]')


def _meng_drum144(A,low,ox,oz,sid):
    """G1541 原圈内的团城比定。样1203定轮廓，绢本月地云居定形象，不署楼名。"""
    from math import atan2, tau
    if not (ox<=227 and oz<=1101 and 259<ox+A.shape[2] and 1133<oz+A.shape[0]):
        return
    def cell(x,y,z):
        return z-oz,y-low,x-ox
    air,grass,ring=map(sid,('air','grass_block','coarse_dirt'))
    # 仅在原土圈上方作局部覆建。坡面不削，水、树、旧题牌若变先复核。
    ground={}
    for u in range(-16,17):
        for v in range(-16,17):
            if u*u+v*v>272:continue
            x,z=243+u,1117+v
            h=next((h for h in (72,71,70) if A[cell(x,h,z)] in (ring,grass)),None)
            if h is None or any(A[cell(x,y,z)]!=air for y in range(h+1,96)):
                raise ValueError(('刘猛庙东南圆址有异',x,z))
            ground[u,v]=h
    if sum(A[cell(243+u,h,1117+v)]==ring for (u,v),h in ground.items())!=128:
        raise ValueError('刘猛庙圆记边线有变')
    def put(x,y,z,mat):
        A[cell(x,y,z)]=sid(mat)
    def post(x,y,z,h,mat):
        for k in range(y,h+1):put(x,k,z,mat)
    # 土芯包砖，收分两级。台面与雉堞的格数不作实测。
    rim={(u,v) for u,v in ground if u*u+v*v<=233}
    for (u,v),h in ground.items():
        x,z=243+u,1117+v
        rr=u*u+v*v
        for y in range(h+1,82):
            radius=16.5 if y<=74 else 15.5 if y<=78 else 14.5 if y<=80 else 15.27
            if rr>radius*radius:continue
            if y==81:mat='polished_andesite' if rr>=191 else 'stone'
            elif rr<(radius-2.1)**2:mat='packed_mud'
            elif y==h+1:mat='andesite'
            else:mat='stone_bricks' if (3*u+5*v+7*y)%23 else 'stone'
            put(x,y,z,mat)
        if (u,v) in rim and any((u+i,v+j) not in rim for i,j in ((1,0),(0,1),(-1,0),(0,-1))):
            put(x,82,z,'stone_bricks')
            if abs(20*atan2(v,u)/tau-round(20*atan2(v,u)/tau))<.30:
                put(x,83,z,'stone_bricks')
    # 画面仅显一券。借原西坡三处露石入台，券内升到台面，不穿至东岸。
    for x in range(227,241):
        y=72+max(0,x-231)
        for v in range(-3,4):
            z=1117+v
            if abs(v)==3 or (x>=231 and abs(v)==2):
                post(x,72,z,81 if x>=229 else (77 if x==228 else 75),'stone_bricks')
                if x>=234 and abs(v)==2:put(x,82,z,'polished_andesite_slab')
                continue
            if x<231:put(x,71,z,'polished_andesite')
            ceil=min(82,y+(6,5,4)[abs(v)]+int(x>=231)) if x<=233 else 82
            for j in range(y,ceil):put(x,j,z,'air')
            if ceil<82:
                put(x,ceil,z,'polished_andesite' if x==227 else 'stone_bricks')
                if v:
                    face='south' if v>0 else 'north'
                    put(x,ceil-1,z,'stone_brick_stairs[facing='+face+',half=top]')
                for j in range(ceil+1,min(82,75+(x-227)*4,ceil+3)):put(x,j,z,'stone_bricks')
            if x>=231:put(x,y,z,'stone_brick_stairs[facing=east]')
        if x>=231:
            for v in (-1,0,1):post(x,72,1117+v,y-1,'stone_bricks')
    # 早画两座小灰顶。台内开口相向，木骨、槛窗和瓦脊为概括，无题额。
    for side in (-1,1):
        z0=1117+8*side
        for dx in range(-3,4):
            x=245+dx
            for dz in range(-2,3):
                z=z0+dz
                put(x,81,z,'smooth_stone')
                if abs(dx)==3 or abs(dz)==2:
                    if abs(dx)==3 and abs(dz)==2:post(x,82,z,85,'stripped_dark_oak_log')
                    elif dz==-2*side and abs(dx)<=1:
                        put(x,85,z,'dark_oak_planks')
                    else:
                        put(x,82,z,'stone_bricks')
                        pane=('spruce_fence[east=true,west=true]' if dx==0 else
                              'spruce_fence[north=true,south=true]' if abs(dx)==3 and dz==0
                              else 'white_terracotta')
                        post(x,83,z,84,pane)
                        put(x,85,z,'dark_oak_planks')
                if abs(dx)==3 and abs(dz)<2:
                    post(x,86,z,87-abs(dz),'white_terracotta')
        for dx in range(-4,5):
            x=245+dx
            for dz in range(-3,4):
                z=z0+dz
                y=87-abs(dz)//2
                put(x,y-1,z,'dark_oak_planks')
                put(x,y,z,'deepslate_tile_slab' if abs(dz)%2 else 'deepslate_tiles')
            put(x,88,z0,'polished_deepslate_slab')
    # 旗竿、两间小屋只取绢本可辨部分。素色小旗为早期一瞬，无字。
    put(246,82,1117,'polished_andesite')
    post(246,83,1117,94,'dark_oak_fence')
    for y in (92,93):put(246,y,1117,'dark_oak_fence[west=true]')
    for x in range(243,246):
        for y in (92,93):put(x,y,1117,'yellow_wool')


def _meng_bond180(A,low,ox,oz,sid):
    """只收 G1541 原台西券、垛墙及屋脊、旗横材。沿用早画比定，不作晚图楼名。"""
    if not (ox<=227 and oz<=1101 and 259<ox+A.shape[2] and 1133<oz+A.shape[0]):
        return
    def put(x,y,z,mat):
        A[z-oz,y-low,x-ox]=sid(mat)
    wall='stone_bricks'
    face='polished_andesite'
    # 券面两侧压住拱脚，填实面券与压顶下的空缝。保持五格券口、三列内踏。
    for v in range(-3,4):
        z=1117+v
        k=abs(v)
        for y in range(78 if k==3 else 79,81):
            put(228,y,z,wall)
        if k==3:
            for y in range(72,77):
                put(227,y,z,face)
        else:
            put(227,78,z,face if k<2 else wall)
            if k:
                # 五格拱跨逐半层收为四、三、二格，到顶封合。内外券同截面。
                for x in range(227,231):
                    put(x,77-k,z,'air')
                    unit='polished_andesite' if x==227 else 'stone_brick'
                    put(x,78-k,z,unit+'_stairs[half=top,facing='+('south' if v>0 else 'north')+']')
                if k==2:
                    put(227,77,z,face)
    # 券顶半格合龙，向里至原梯起步处。厚度与石料按格推拟。
    for x in range(227,231):
        put(x,77,1117,'polished_andesite_slab[type=top]' if x==227 else 'stone_brick_slab[type=top]')
    # 绢本垛口之下有连续弧线。内补阶角，外檐下砌一皮叠涩，绝不外扩原圈。
    for u in range(-15,16):
        for v in range(-15,16):
            r=u*u+v*v
            if r>233:
                continue
            x,z=243+u,1117+v
            if r>210 and x>228:
                direction=('west' if u>0 else 'east') if abs(u)>=abs(v) else ('north' if v>0 else 'south')
                put(x,80,z,'stone_brick_stairs[half=top,facing='+direction+']')
            if (abs(u)+1)**2+(abs(v)+1)**2>233 and (abs(u)+1)**2+v*v<=233 and u*u+(abs(v)+1)**2<=233:
                put(x,82,z,wall)
    # 远景两屋屋脊两端略高。只点脊头。旗面用原色原位，补杆背面露出的横材。
    for z in (1109,1125):
        for x in (241,249):
            put(x,88,z,'polished_deepslate')
    for x in (246,247):
        put(x,93,1117,'dark_oak_fence[east=true,west=true]')
    put(248,93,1117,'dark_oak_fence[west=true]')


def _meng_foot144(A,low,ox,oz,sid):
    """样1203及书00005462。刘猛庙两垣依山收脚，保留南门、门外短壁及东南素圆。"""
    if not (ox<=167 and oz<=1020 and 218<ox+A.shape[2] and 1117<oz+A.shape[0]):
        return
    def cell(x,y,z):
        return z-oz,y-low,x-ox
    air,brick,cap,tile,step=map(sid,('air','stone_bricks','deepslate_tile_slab',
                                     'deepslate_tiles','andesite_slab'))
    # 原墙头由高递低，最末三格埋入坡脚。西、北仍以山为界，不围成方院。
    for x,z,dx,dz in ((171,1074,-1,0),(213,1024,0,-1)):
        toe=[(x+dx*j,z+dz*j) for j in (1,2,3)]
        if (A[cell(x,69,z)]==brick and A[cell(x,70,z)]==tile and
            A[cell(x+dx*4,69,z+dz*4)] in (sid('tuff'),sid('grass_block')) and
            all(A[cell(u,68,v)] in (sid('tuff'),sid('grass_block')) and
                A[cell(u,69,v)]==air and A[cell(u,70,v)]==air for u,v in toe)):
            for j,(u,v) in enumerate(toe):
                A[cell(u,69,v)]=brick if j<2 else sid('andesite')
                if j<2:A[cell(u,70,v)]=cap
    # 东垣披瓦压窄了南垣脊，补一格脊和相邻外角的滴水。
    if A[cell(212,74,1074)]==cap and A[cell(213,74,1074)]==tile:
        A[cell(212,74,1074)]=tile
        if A[cell(214,74,1075)]==air:A[cell(214,74,1075)]=cap
    # 原观察石东趾与既有三处露石旁的半步。仅作游览落脚，不引为原有石阶。
    for x,y,z,base in ((204,69,1111,'stone'),(204,69,1112,'moss_block'),
                       (214,69,1116,'grass_block'),(216,70,1116,'grass_block'),
                       (218,71,1116,'grass_block')):
        if A[cell(x,y-1,z)]==sid(base) and all(A[cell(x,t,z)]==air for t in range(y,y+3)):
            A[cell(x,y,z)]=step if z!=1112 else sid('cobblestone_slab')


def _west_rows124(b):
    """样1203西垣南列。北列归入西区横岗北屋。弯河西按晚图三间，东西进深、东向门阶推拟。"""
    for x,z,l,d in ((89,1377,8,3),):
        # 借既有垣脚路，台身只占屋基，西山坡和南北两头顺地收。
        b.land(x-7,z-l-2,x+5,z+l+2,69)
        b.land(x-6,z-l-1,x+1,z+l+1,70)
        b.land(x-4,z-l,x-3,z+l,71)
        b.land(x+6,z-3,102,z+3,69)
        b.fill(x-3,70,z-l,x+3,70,z+l,'cobblestone')
        b.fill(x-3,71,z-l,x+3,71,z+l,'stone_bricks')
        b.fill(x-2,71,z-l+1,x+2,71,z+l-1,'spruce_planks')
        b.fill(x-3,72,z-l,x+3,76,z+l,'air')
        for a in (-3,3):
            b.fill(x+a,72,z-l,x+a,75,z+l,'light_gray_terracotta')
            b.fill(x+a,76,z-l-1,x+a,76,z+l+1,'dark_oak_log[axis=z]')
            for k in (-l,-d,d,l):
                b.set(x+a,72,z+k,'polished_andesite')
                b.fill(x+a,73,z+k,x+a,75,z+k,'stripped_dark_oak_log')
        for k in (-l,-d,d,l):
            b.fill(x-4,76,z+k,x+4,76,z+k,'dark_oak_log[axis=x]')
            if abs(k)==l:
                b.fill(x-2,72,z+k,x+2,75,z+k,'light_gray_terracotta')
                b.fill(x-2,72,z+k,x+2,72,z+k,'stone_bricks')
            else:
                b.set(x,75,z+k,'lantern[hanging=true]')
        for side in (-1,1):
            k=z+side*((l+d)//2)
            b.fill(x+3,72,k-1,x+3,72,k+1,'spruce_planks')
            b.fill(x+3,73,k-1,x+3,74,k+1,'dark_oak_fence')
            b.fill(x+3,75,k-1,x+3,75,k+1,'spruce_log[axis=z]')
            b.fill(x+3,72,z+side*2,x+3,75,z+side*2,'dark_oak_planks')
            b.fill(x-2,72,k-1,x-2,72,k+1,'spruce_slab[type=top]')
        b.fill(x+3,75,z-1,x+3,75,z+1,'dark_oak_log[axis=z]')
        b.fill(x+3,72,z-1,x+3,74,z+1,'air')
        b.fill(x+4,70,z-1,x+4,70,z+1,'stone_bricks')
        b.fill(x+4,71,z-1,x+4,71,z+1,'stone_brick_stairs[facing=west]')
        b.fill(x+5,70,z-1,x+5,70,z+1,'stone_brick_stairs[facing=west]')
        # 双坡灰瓦，硬山收梢。沿路不伸出附廊。
        for a in range(-4,5):
            h=79-abs(a)//2
            if h>77:
                for k in (-l,l):
                    b.fill(x+a,77,z+k,x+a,h-1,z+k,'light_gray_terracotta')
            tile='deepslate_tile_slab' if abs(a)%2 else 'deepslate_tiles'
            b.fill(x+a,h,z-l-1,x+a,h,z+l+1,tile)
        b.fill(x,80,z-l-1,x,80,z+l+1,'polished_deepslate_slab')

    # 庙外西坡：旧路贴东三处整级，借零星露石到圈边。不是定名的登台踏跺。
    b.land(212,1116,214,1118,68)
    b.land(215,1116,216,1118,69)
    b.land(217,1116,218,1118,70)
    b.land(219,1116,223,1118,71)
    for x,h in ((214,69),(216,70),(218,71)):
        b.set(x,h,1117,'andesite_slab')

    # 庙外空心圆只表达平面轮廓，不定性质。各段随 studyE 的草坡原高嵌土，不砌台。
    for dz,spans in enumerate((
        ((-5, 5, 69),),
        ((-8, -6, 69), (-5, 5, 70), (6, 8, 69)),
        ((-10, -8, 69), (-7, -6, 70), (-5, 5, 71), (6, 7, 70), (8, 10, 69)),
        ((-11, -10, 69), (-9, -8, 70), (-7, -5, 71), (-4, 1, 72), (2, 6, 71), (7, 9, 70), (10, 11, 69)),
        ((-12, -12, 69), (-11, -10, 70), (-9, -8, 71), (-7, 1, 72), (2, 6, 71), (7, 11, 70), (12, 12, 69)),
        ((-13, -13, 69), (-12, -11, 70), (-10, -10, 71), (-9, 1, 72), (2, 6, 71), (7, 12, 70), (13, 13, 69)),
        ((-14, -14, 69), (-13, -13, 70), (-12, -11, 71), (-10, 1, 72), (2, 6, 71), (7, 13, 70), (14, 14, 69)),
        ((-15, -15, 69), (-14, -14, 70), (-13, -11, 71), (-10, 1, 72), (2, 6, 71), (7, 14, 70), (15, 15, 69)),
        ((-16, -16, 69), (-15, -14, 70), (-13, -10, 71), (-9, 0, 72), (1, 5, 71), (6, 15, 70), (16, 16, 69)),
        ((-17, -16, 69), (-15, -15, 70), (-14, -9, 71), (-8, -1, 72), (0, 5, 71), (6, 15, 70), (16, 17, 69)),
        ((-17, -17, 69), (-16, -16, 70), (-15, -7, 71), (-6, -3, 72), (-2, 5, 71), (6, 16, 70), (17, 17, 69)),
        ((-18, -17, 69), (-16, -16, 70), (-15, -6, 71), (-5, -4, 72), (-3, 5, 71), (6, 16, 70), (17, 18, 69)),
        ((-18, -18, 69), (-17, -17, 70), (-16, 5, 71), (6, 17, 70), (18, 18, 69)),
        ((-18, -18, 69), (-17, -17, 70), (-16, 5, 71), (6, 17, 70), (18, 18, 69)),
        ((-19, -19, 69), (-18, -18, 70), (-17, 5, 71), (6, 18, 70), (19, 19, 69)),
        ((-19, -19, 69), (-18, -18, 70), (-17, 4, 71), (5, 18, 70), (19, 19, 69)),
        ((-19, -19, 69), (-18, -18, 70), (-17, 4, 71), (5, 18, 70), (19, 19, 69)),
        ((-19, 4, 71), (5, 14, 70), (15, 15, 71), (16, 18, 70), (19, 19, 69)),
        ((-19, 3, 71), (4, 13, 70), (14, 15, 71), (16, 18, 70), (19, 19, 69)),
        ((-19, 3, 71), (4, 13, 70), (14, 16, 71), (17, 18, 70), (19, 19, 69)),
        ((-19, 3, 71), (4, 12, 70), (13, 16, 71), (17, 18, 70), (19, 19, 69)),
        ((-19, 3, 71), (4, 12, 70), (13, 16, 71), (17, 18, 70), (19, 19, 69)),
        ((-19, -19, 69), (-18, -18, 70), (-17, 3, 71), (4, 11, 70), (12, 16, 71), (17, 18, 70), (19, 19, 69)),
        ((-19, -19, 69), (-18, -18, 70), (-17, 2, 71), (3, 11, 70), (12, 17, 71), (18, 18, 70), (19, 19, 69)),
        ((-19, -19, 69), (-18, -18, 70), (-17, 0, 71), (1, 11, 70), (12, 17, 71), (18, 18, 70), (19, 19, 69)),
        ((-18, -18, 69), (-17, -17, 70), (-16, -1, 71), (0, 11, 70), (12, 16, 71), (17, 17, 70), (18, 18, 69)),
        ((-18, -18, 69), (-17, -17, 70), (-16, -2, 71), (-1, 10, 70), (11, 16, 71), (17, 17, 70), (18, 18, 69)),
        ((-18, -17, 69), (-16, -16, 70), (-15, -3, 71), (-2, 10, 70), (11, 15, 71), (16, 16, 70), (17, 18, 69)),
        ((-17, -17, 69), (-16, -16, 70), (-15, -4, 71), (-3, 7, 70), (8, 15, 71), (16, 16, 70), (17, 17, 69)),
        ((-17, -16, 69), (-15, -15, 70), (-14, -14, 71), (-13, -13, 72), (-12, -6, 71), (-5, 6, 70), (7, 14, 71), (15, 15, 70), (16, 17, 69)),
        ((-16, -16, 69), (-15, -14, 70), (-13, -13, 71), (-12, -12, 72), (-11, -6, 71), (-5, 4, 70), (5, 11, 71), (12, 12, 72), (13, 13, 71), (14, 15, 70), (16, 16, 69)),
        ((-15, -15, 69), (-14, -14, 70), (-13, -7, 71), (-6, 3, 70), (4, 9, 71), (10, 11, 72), (12, 13, 71), (14, 14, 70), (15, 15, 69)),
        ((-14, -14, 69), (-13, -13, 70), (-12, -7, 71), (-6, 2, 70), (3, 8, 71), (9, 10, 72), (11, 12, 71), (13, 13, 70), (14, 14, 69)),
        ((-13, -13, 69), (-12, -11, 70), (-10, -7, 71), (-6, 0, 70), (1, 6, 71), (7, 9, 72), (10, 10, 71), (11, 12, 70), (13, 13, 69)),
        ((-12, -12, 69), (-11, -10, 70), (-9, -7, 71), (-6, -1, 70), (0, 4, 71), (5, 7, 72), (8, 9, 71), (10, 11, 70), (12, 12, 69)),
        ((-11, -10, 69), (-9, -8, 70), (-7, -7, 71), (-6, -2, 70), (-1, 3, 71), (4, 4, 72), (5, 7, 71), (8, 9, 70), (10, 11, 69)),
        ((-10, -8, 69), (-7, -3, 70), (-2, 5, 71), (6, 7, 70), (8, 10, 69)),
        ((-8, -6, 69), (-5, 5, 70), (6, 8, 69)),
        ((-5, 5, 69),),
    ),-19):
        for left,right,y in spans:
            b.land(243+left,1117+dz,243+right,1117+dz,y)
            for dx in range(left,right+1):
                if 15.25**2 <= dx*dx + dz*dz <= 16.75**2:
                    b.set(243+dx,y,1117+dz,'coarse_dirt')


def build(b):
    rng=Random(527819)
    gaps=[(*P(u,v),w,d)for u,v,w,d in OPENINGS]
    # GATES 同时供 earth 定门外来路。保留既有东西向来路，门与墙缺按样图在转角前北三十四格。
    sites=[(n,579.25,1053.5,f,w) if n=='运料门' else (n,u,v,f,w) for n,u,v,f,w in GATES]
    for name,u,v,f,w in sites:
        gaps.append((*P(u,v),w//2 if f in 'ns' else 12,12 if f in 'ns' else w//2))
    # 夹水处保持孔道，墙脚用石条，避免过水时被木构截断。
    holes=[(648,1125,8,8),(818,840,8,8)]
    tunnels=[(*P(u,v),w,d)for u,v,w,d in holes]
    tunnels.extend((x,z,r+1 if az else 4,4 if az else r+1)for x,z,az,r in WATERGATES)
    def near(x,z,g):return any(abs(x-a)<=w and abs(z-c)<=h for a,c,w,h in g)
    for j,path in enumerate(WALLS):
        if j==4:
            _q_east_wall66(b)
            # 其余墙段沿用原先的纹理序列。
            before=[(1091,804),(1101,861),(1105,949),(1112,963),(1117,1063),(1133,1068),(1142,1114),(1133,1127),(1092,1131),(1050,1134),(1045,1114)]
            for x,z,hori in segments(before):
                if not near(x,z,gaps+[(4204,2888,12,7)]):rng.random()
            continue
        for x,z,hori in segments(path):
            if near(x,z,gaps):continue
            dx,dz=(0,1) if hori else (1,0)
            through=near(x,z,tunnels)
            Q='stone_bricks' if rng.random()>.06 else 'andesite'
            # 样 001-2 在弓河南北均无第二道堵在两罩门前的总墙。
            # 这段采用宫区高精度墙和转角，并保留首尾两侧既有墙心。
            if 1107<=x<=1485 and 2517<=z<=2527:continue
            if j==0 and ((112<x<667 and z<116) or omit59(x,z)):continue
            for i in range(-2,3):
                u,v=x+dx*i,z+dz*i
                if not through:
                    b.fill(u,68,v,u,69,v,Q)
                    if abs(i)<2:b.set(u,70,v,'polished_andesite')
                if abs(i)<2:
                    b.fill(u,71,v,u,76,v,'red_terracotta' if j!=3 else 'light_gray_terracotta')
                    b.set(u,77,v,'stone_bricks')
                    b.set(u,78,v,'deepslate_tiles')
                else:
                    b.set(u,77,v,'polished_deepslate_slab[type=top]')
                if i==0:b.set(u,79,v,'deepslate_brick_slab')
    for params in WATERGATES:watergate(b,*params)
    for num,(name,u,v,f,w) in enumerate(sites):
        x,z=P(u,v)
        if name in perimeter.CUSTOM:continue
        if name=='运料门':
            _yunliao_gate(b,x,z)
            continue
        vertical=f in 'ew'
        a,c=(9,w//2+3) if vertical else (w//2+3,9)
        b.land(x-a,z-c,x+a,z+c)
        b.fill(x-a,68,z-c,x+a,68,z+c,'polished_andesite')
        gate(b,x,69,z,w=w,d=11 if w>17 else 7,facing=f,style='palace')
        if name=='西南门':_southwest_leaf(b,x,z)
    # 与绮春园首门两侧既有角门同轴。总墙预留五格宽券口，不把角门留空当作拆墙。
    for center in (3808,3880):
        for offset in range(-2,3):
            x=center+offset
            b.fill(x,69,3302,x,75-abs(offset),3306,'air')
    perimeter.build(b)
    zaoyuan.build(b)
    _zao_reading(b)
    chunhe.build(b)
    ruofan.build(b)
    _rf65_gates(b)
    _ruofan_path137(b)
    _rf65_shore(b)
    _rf65_crown(b)
    _rf83(b)
    _rf94(b)
    _ruofan_north163(b)
    _east95(b)
    _throat104(b)
    _saddle109(b)
    _shunmutian121(b)
    _zibi_west121(b)
    _ruofan_east_joint116(b)
    _rf158_joints(b)
    _temple_isles126(b)
    _wusheng53(b)
    _wusheng67(b)
    _wusheng82(b)
    _wusheng89(b)
    liumeng.build(b)
    _west_rows124(b)
    cangmi.build(b)
    _north_shore76(b)
    _pass105(b)
    b.mark('北远山村东南水关',2266,67,413)
    protect_west_crossings(b)
    protect_north_crossing(b)
    _north_platform(b)
    _north_guard_rooms(b)
    _north_chambers(b)
    _north_bank(b)
    _north_court(b)
    _north_inner_stone(b)
    _north_east_duty(b)
    _north_forehall(b)
    _north51_returns(b)
    _north51_coping(b)
    _north70_west_room(b)
    _north70_upper(b)
    _north81_south(b)
    _north97(b)
    _east_gate_bridge(b)
    _east_gate_throat(b)
    _east_gate_crossing(b)
    _zao_inlet(b)
    _zao_berth(b)
    _zao_water_gallery(b)
    _zao_xijia_bridge(b)
    _zao_xijia_study(b)
    _chunhe_spans(b)
    _chunhe_court(b)
    _chunhe_south(b)
    _chunhe_returns(b)
    _chunhe_two_ends(b)
    _chunhe_lattice(b)
    _east_forecourt_rooms(b)
    _east_forecourt_lions(b)
    _zao_north_landing(b)
    _zao_gallery_bearing(b)
    _east_lock_returns(b)
    _east_channel_toe(b)
    _east_outfall55(b)
    _east_tail69(b)
    _east_sluice85(b)
    _east_lip102(b)
    _east_bridge_wings(b)
    _east_tower60(b)
    _east_court60(b)
    _east_bridge60(b)
    _east_beyond139(b)
    _east_gate_returns72(b)
    _east_leaf84(b)
    _east_lion_seats93(b)
    _east_room_returns93(b)
    _southwest_rows73(b)
    _northwest_two_rows(b)
    _northwest_water_bridge(b)
    _northwest_frames61(b)
    _northwest_sides61(b)
    _northwest_court61(b)
    _northwest_deck61(b)
    _northwest_bend61(b)
    _northwest_bridge77(b)
    _northwest_gate77(b)
    _northwest_front77(b)
    _northwest_inner100(b)
    _northwest_south_bank114(b)
    _northwest_returns120(b)
    _link106(b)
    _north_river_splay(b)
    _north101(b)
    _north_stone_feet117(b)
    _rui_crossing(b)
    _rui_neck(b)
    _rui_side_row(b)
    _rui_west_shore92(b)
    _rui_footway92(b)
    _mingchun_outfall(b)
    _zao_waist_step(b)
    _zao_berth_return(b)
    _zao_back_room(b)
    _zao_southeast_chamber(b)
    _zao_terrace_link(b)
    _zao_loft_stair(b)
    _zao_porch_sills(b)
    _zao_west_pair(b)
    _zao_double_court(b)
    _zao_inlet_cheeks(b)
    _zao_inlet_west_lip113(b)
    _zao_horse_lane(b)
    _zao_gate54(b)
    _zao_quay54(b)
    _zao_inlet_porch59(b)
    _zao_islet59(b)
    _zao_pool_elbow128(b)
    _zao_kuangran59(b)
    _zao_berth68(b)
    _zao_opposite68(b)
    _zao_hooves68(b)
    _zao_bank68(b)
    _zao_east_row71(b)
    _zao_western74(b)
    _zao_fork79(b)
    _zao_court_gate88(b)
    _zao_west_bank91(b)
    _zao_south_row91(b)
    _zao_court_divides125(b)
    _zao_east_approach136(b)
    _zao_south96(b)
    _zao_shore112(b)
    _zao_north_return123(b)
    _zao_toe170(b)
    _zao_rims184(b)
    _zao_gate_south143(b)
    _zao_thresholds176(b)
    _garden_link56(b)
    _grain57(b)
    _grain66_masonry(b)
    _grain66_ditch(b)
    _fuyuan_outer133(b)
    _grain80(b)
    _grain90(b)
    _grain172(b)
    _south_approach110(b)
    _qian_north62(b)
    _qian_court62(b)
    _qian_south62(b)
    _qian_bridge62(b)
    _q_east_houses66(b)
    _ccy_three66(b)
    _ming_walls63(b)
    _ming_seats63(b)
    _ming_flanks135(b)
    _ming_bank63(b)
    _ming_return75(b)
    _ming_piers86(b)
    _turn107(b)
    _bank108(b)
    _green_returns127(b)
    _green_seams173(b)
    _outer_south131(b)
    _high_sluice134(b)
    _chunhe_yard64(b)
    _chunhe_flanks64(b)
    _chunhe_pass64(b)
    _chunhe_pair64(b)
    _chunhe_bank87(b)
    _chunhe98(b)
    _chunhe99(b)
    _zao_outer_heads132(b)
    _chunhe_hinge111(b)
    _long_walls66(b)
    _north_channel66(b)
    _south_range_west129(b)
    import partition66
    partition66.arch(b)
    _waist_doors59(b)
    _north_join138(b)
    _north_approach147(b)
    _north_cheeks155(b)

def _north_cheeks155(b):
    """大北门前院折肩。样098-3的斜段有两笔，按同一道墙的宽座表达。
    墙心、原墙帽、夹道口和腰门一律不移。根石、短压沿及两头收分系推拟。
    """
    # 原直墙在小门两侧各有三格砖根，腰门前后也已接地。补齐两者之间的草底。
    for x0,x1 in ((1943,1964),(1988,2008)):
        b.fill(x0,68,75,x1,68,75,'stone_bricks')
    for z in range(76,87):
        for x in (2018-z,1932+z):
            b.fill(x,68,z,x+1,68,z,'stone_bricks')
    for x in (1932,2019,2020):
        b.set(x,68,87,'stone_bricks')
    for x in (1932,2020):
        b.set(x,68,88,'stone_bricks')

    # 斜肩内外各出一层，在旧瓦口投影内。东折比西折迟一格转直，随原折线收头。
    def lip(x,z,tip=False):
        b.set(x,68,z,'stone_bricks')
        b.set(x,69,z,'polished_andesite')
        if not tip:
            b.set(x,70,z,'smooth_stone_slab')
    for z in range(76,86):
        for x in (2018-z,1932+z):
            lip(x-1,z)
            lip(x+2,z)
    for x,z in ((1934,86),(2017,86),(2020,86),(2018,87)):
        lip(x,z)
    for x,z in ((1942,75),(2009,75),(1933,87),(2019,88)):
        lip(x,z,True)


def _north_approach147(b):
    """大北门。桥北按现有桥轴收成土路，两腰门只接踏口，不通铺前院。"""
    # 图71、73与故宫书00005462可校过河方向。图外走向和铺法不详。
    # 接 perimeter._north 的 Z12 石边，至北图界仍留出九格。保留原地面高度。
    for z in range(12):
        half = 6 if z >= 9 else 5 if z >= 5 else 4
        for dx in range(-half, half+1):
            x = 1976+dx
            k = (x*17+z*23+(x*z)%17)%21
            if z >= 10:
                paving = 'stone_bricks' if abs(dx)==6 else 'polished_andesite'
            elif z==9:
                paving = 'andesite' if abs(dx)==6 else 'smooth_stone'
            elif abs(dx)==half:
                paving = 'gravel' if k<8 else 'coarse_dirt'
            elif z>=7 and k<7:
                paving = 'andesite'
            else:
                paving = 'packed_mud' if k<12 else 'coarse_dirt' if k<18 else 'gravel'
            b.set(x,68,z,paving)
            b.set(x,69,z,'air')

    # 旧夹道止在 X1926、2026。对着各自三格净口接原石级，另一侧短收到院土。
    for x in (1932,2020):
        for sign in (-1,1):
            for z in (98,99,100):
                b.set(x+3*sign,68,z,'smooth_stone')
                b.set(x+4*sign,68,z,'polished_andesite' if z==99 else 'andesite')
                b.set(x+5*sign,68,z,'packed_mud' if z==99 else 'coarse_dirt')
    # 东侧旧小门向南接东腰门外踏口。北边碎石入土，不另凿西侧对应门。
    for x in range(2023,2026):
        for z in (85,94):
            b.set(x,68,z,'smooth_stone')
        for z in (84,95,96,97):
            b.set(x,68,z,'packed_mud' if x==2024 else 'gravel' if z in (95,96) else 'coarse_dirt')

def _waist_doors59(b):
    """图71、73、88、90与故宫三园地盘河道全图。前院东西短框、藻园二门之间北短框。
    短框落在夹道轴上。类比同一张样098-3的西北门两腰门，取开启状态，扇向与净宽推拟。
    """
    # 两翼原座五格宽，前后石级保留。立扇沿两帮向院内展开，外翼原上台阶不动。
    for x,d in ((1932,1),(2020,-1)):
        for i in (-1,0,1):
            b.fill(x+i,70,98,x+i,73,100,'air')
        for side in (-1,1):
            z=99+side*2
            for u in (x,x+d):
                b.fill(u,70,z,u,73,z,'mangrove_planks')
                b.set(u,73,z,'stripped_dark_oak_log[axis=x]')
            b.set(x+d,72,z-side,'polished_blackstone_button[face=wall,facing='+('north'if side==1 else 'south')+']')
    # 藻园北框三格净道，扇轴立在朝夹院一侧，屋檐与墙心的间距保留。
    for z in range(2486,2496):
        b.fill(52,68,z,54,68,z,'smooth_stone'if z in (2487,2493)else 'andesite')
        b.fill(52,69,z,54,73,z,'air')
    for z in range(2487,2494):
        b.fill(52,74,z,54,74,z,'dark_oak_planks')
        for x in (51,55):
            b.set(x,69,z,'stone_bricks')
            b.fill(x,70,z,x,73,z,'stone_bricks' if 2487<z<2493 else 'stripped_dark_oak_log')
    for z in (2487,2493):
        b.fill(50,74,z,56,74,z,'dark_oak_log[axis=x]')
    for x in (51,55):
        b.fill(x,69,2491,x,69,2494,'polished_andesite')
        b.fill(x,70,2492,x,73,2493,'mangrove_planks')
        b.set(x,72,2494,'polished_blackstone_button[face=wall,facing=south]')


def _south_range_west129(b):
    """样1203、故宫书00005462。山高水长南排北端，山脚夹道与旧分墙间的上下两院。
    院中横列与两厢分开，山侧保留原路。檐深、门口及两院高差随既有路、墙概括。
    """
    brick='stone_bricks'
    edge='polished_andesite'
    post='stripped_spruce_log'
    paper='white_stained_glass_pane'
    plaster='white_terracotta'
    dark='dark_oak_planks'
    stone='smooth_stone'
    slate='deepslate_tiles'
    cap='deepslate_tile_slab'
    # 院址原为自动起坡，顺高处作后院。只收两侧台边，不平整马道、山脊和巷路。
    # 东面 X708 起为原院脚，西路止 X673，南路始 Z2023。
    b.land(676,1927,707,1973,71)
    b.land(676,1974,707,2016,70)
    b.land(676,2017,707,2018,69)
    b.land(676,2019,703,2022,68)

    def footing(x,z,y):
        # 靠外的矮石坎只受院基，不在地下立砖柱。
        b.fill(x,69,z,x,y,z,brick)
        b.set(x,y,z,edge)

    for z in range(1927,2019):
        y=71 if z<1974 else 70 if z<=2016 else 69
        for x in (676,707):
            footing(x,z,y)
    for x in range(677,707):
        footing(x,1927,71)
    # 两侧为散水，东山至旧墙之间留出檐沟。阶位只在两排房的空处。
    for lo,hi,y in ((1935,1973,71),(1974,2016,70)):
        b.fill(704,y,lo,706,y,hi,edge)
        for z in range(lo,hi+1,4):
            b.set(706,y,z,stone)
    b.fill(707,72,1937,707,72,1973,'spruce_fence')
    b.fill(707,71,1974,707,71,2016,'spruce_fence')
    b.fill(704,71,1974,706,71,1974,'stone_brick_stairs[facing=north]')
    b.fill(677,71,1974,703,71,1974,brick)
    b.fill(677,70,2015,706,70,2016,edge)
    b.fill(677,69,2017,706,69,2018,edge)
    b.fill(677,70,2017,706,70,2017,'stone_brick_stairs[facing=north]')
    b.fill(677,69,2019,703,69,2019,'stone_brick_stairs[facing=north]')
    b.set(707,69,2018,'stone_brick_stairs[facing=west]')
    b.fill(688,68,2020,692,68,2022,edge)
    # 西侧墙脚顺巷渐低。南墙止于早已有的 X704 砖脚，旧门墙与路面均不劈开。
    def screen(x,z,y,along):
        b.set(x,y,z,brick)
        b.fill(x,y+1,z,x,y+3,z,plaster)
        b.set(x,y+4,z,slate)
        b.set(x,y+5,z,cap)
        for side in (-1,1):
            a=x if along else x+side
            c=z+side if along else z
            if b.get(a,y+4,c) is None:
                b.set(a,y+4,c,cap)

    for z in range(1927,2021):
        y=72 if z<1974 else 71 if z<=2016 else 70 if z<=2018 else 69
        screen(676,z,y,False)
    # 北小退后贴山，东端沿后檐折向原分墙。不加跨山门楼。
    for x in range(676,708):
        screen(x,1927,72,True)
    for z in range(1928,1937):
        screen(707,z,72,False)
    for x in range(708,712):
        b.fill(x,69,1936,x,72,1936,brick if x==708 else plaster)
        b.set(x,69,1936,brick)
        if x<711:b.set(x,73,1936,cap)
    for x in (*range(676,688),*range(693,704)):
        screen(x,2020,69,True)
    # 晚图南墙中间断线，按小院便门，门下与横巷同高。
    for x in (687,693):
        b.set(x,69,2020,stone)
        b.fill(x,70,2020,x,73,2020,post)
        b.set(x,69,2021,'stone_brick_slab')
    b.fill(687,73,2020,693,73,2020,'dark_oak_log[axis=x]')
    for u in (-1,1):
        b.fill(686,74,2020+u,694,74,2020+u,'deepslate_tile_stairs[facing='+('north' if u==1 else 'south')+']')
        b.set(690+u*2,72,2020,'dark_oak_stairs[facing='+('east' if u<0 else 'west')+',half=top]')
    b.fill(686,74,2020,694,74,2020,slate)
    b.fill(686,75,2020,694,75,2020,cap)

    def row(x,z,face,cols,r,y,openings,high=False):
        # y 为地坪上第一格。房台再上半步两次。背墙实砌，门只朝自己一面院。
        dx,dz={'s':(0,1),'n':(0,-1),'e':(1,0),'w':(-1,0)}[face]
        ux,uz=abs(dz),abs(dx)
        axis='x' if ux else 'z'
        other='z' if ux else 'x'
        beam='stripped_dark_oak_log[axis='+axis+']'
        cross='spruce_log[axis='+other+']'
        lo,hi=cols[0],cols[-1]
        e=y+(5 if high else 4)
        def at(k,t,j,v):
            b.set(x+k*ux+j*dx,t,z+k*uz+j*dz,v)
        def line(k,t,j,p,h,q,v):
            b.fill(x+k*ux+j*dx,t,z+k*uz+j*dz,x+p*ux+q*dx,h,z+p*uz+q*dz,v)
        line(lo,y,-r,hi,y,r,brick)
        line(lo+1,y,-r+1,hi-1,y,r-1,'spruce_planks')
        for j in (-r,r):
            line(lo,e,j,hi,e,j,beam)
            for k in cols:
                at(k,y,j,stone)
                line(k,y+1,j,k,e-1,j,post)
        for k in (lo,hi):
            line(k,y+1,-r+1,k,e-1,r-1,plaster)
            line(k,y+1,-r+1,k,y+1,r-1,brick)
            line(k,e,-r,k,e,r,cross)
        for k in cols[1:-1]:
            line(k,e,-r+1,k,e,r-1,cross)
        for n,(a,c) in enumerate(zip(cols,cols[1:])):
            m=(a+c)//2
            line(a+1,y+1,-r,c-1,e-1,-r,plaster)
            line(a+1,y+1,-r,c-1,y+1,-r,brick)
            line(a+1,e-1,r,c-1,e-1,r,dark)
            for k in range(a+1,c):
                if n in openings and k in (m,m+1):
                    at(k,y,r+1,'stone_brick_stairs[facing='+{'s':'north','n':'south','w':'east','e':'west'}[face]+']')
                    at(k,y,r,edge)
                    continue
                at(k,y+1,r,brick)
                jamb=(n in openings or k==m and c-a>=5)
                line(k,y+2,r,k,e-2,r,post if jamb else paper)
            if n in openings:
                at(m,e,0,cross)
                at(m,e-1,0,'lantern[hanging=true]')
        # 硬山灰瓦，简化檐口与垂脊。次屋较低，转角各留泄水处。
        for j in range(-r-1,r+2):
            a=r+1-abs(j)
            level=e+1+a//2
            if j==0 or a%2==1:
                mat=slate
            else:
                toward=({(0,1):'north',(0,-1):'south',(1,0):'west',(-1,0):'east'}[(dx,dz)] if j>0 else
                        {(0,1):'south',(0,-1):'north',(1,0):'east',(-1,0):'west'}[(dx,dz)])
                mat='deepslate_tile_stairs[facing='+toward+']'
            line(lo,level,j,hi,level,j,mat)
            if level>e+1:
                line(lo+1,level-1,j,hi-1,level-1,j,'spruce_planks')
            if abs(j)==r+1:
                line(lo,e,j,hi,e,j,'spruce_slab[type=top]')
            elif abs(j)<r:
                for k in (lo,hi):
                    if level>e+1:line(k,e+1,j,k,level-1,j,plaster)
            if j==0:
                line(lo,level+1,j,hi,level+1,j,cap)
            for k in (lo,hi):
                at(k,level,j,slate)
                if j==0:at(k,level+1,j,'polished_deepslate')

    long=(-12,-8,-3,3,8,12)
    three=(-6,-2,2,6)
    pair=(-4,0,4)
    # 北组。外排比前排偏东。中间两组小格以西厢折间和东厢概括。
    row(695,1931,'s',(-10,-6,-2,2,6,10),2,72,(2,))
    row(690,1941,'s',long,3,72,(0,2,4),True)
    row(680,1955,'e',three,2,72,(2,))
    row(686,1953,'s',(-2,2),2,72,(0,))
    row(700,1955,'w',three,2,72,(1,))
    row(690,1968,'n',long,3,72,(1,3))
    # 南组。东西两端收在短房，院间东侧留行路，旧夹墙西道另行。
    row(690,1980,'s',long,3,71,(0,2,4),True)
    row(680,1991,'e',pair,2,71,(0,))
    row(700,1991,'w',pair,2,71,(1,))
    row(690,2006,'n',(-7,-3,3,7),4,71,(1,),True)
    for x in (680,700):
        row(x,2009,'s',(-2,2),2,71,(0,))

    # 院心石道与散水。南房不凿后门，由东侧绕入。
    for x,z,u,v,y in ((688,1945,692,1964,71),(683,1962,706,1963,71),
                      (703,1935,706,1937,71),(694,1935,703,1936,71),
                      (688,1984,692,2001,70),(683,1996,706,1998,70),
                      (688,1985,706,1986,70),(703,1998,706,2015,70),(686,2013,694,2015,70)):
        b.fill(x,y,z,u,y,v,edge)


def _yunliao_gate(b,x,z):
    """含晖园西南运料门。样086-4、097-2与未毁前侧照。旧照不证实屏门和题额。"""
    # 留原十三格墙缺的两道边缝，门身两山各多包两格。西向，门内小径北接旧路。
    ash='polished_andesite'
    grey='stone_bricks'
    pale='smooth_stone'
    dark='dark_oak_planks'
    wood='stripped_dark_oak_log'
    beam='stripped_dark_oak_log[axis=z]'
    brown='stripped_mangrove_log'
    b.land(x-10,z-9,x+11,z+9)
    b.land(2045,3038,2051,3065)
    b.land(2072,3039,2076,3074)
    # 两折接门路，西侧循墙脚至门，东侧由池沿收向门与内南短屋。
    for a,d,w,l in ((2046,2050,3038,3064),(x-15,x+16,z-3,z+3),(2072,2076,3040,3074),
                    (2074,2081,3039,3041),(2074,2083,3073,3076)):
        for u in range(a,d+1):
            for v in range(w,l+1):
                b.set(u,68,v,('gravel' if (u*3+v)%5==0 else 'packed_mud') if u<x-10 or u>x+10 or v<z-4 or v>z+4 else ash)
    b.fill(2045,68,3038,2050,68,3042,'andesite')
    for u in (x-11,x+11):
        b.fill(u,68,z-4,u,68,z+4,grey)
    for u in range(x-10,x+11):
        for v in range(z-6,z+7):
            b.set(u,68,v,ash if abs(v-z) in (3,5) else grey if abs(v-z)==6 else 'andesite')
    b.fill(x-6,66,z-8,x+6,68,z+8,grey)
    b.fill(x-6,69,z-8,x+6,69,z+8,ash)
    # 门道内通铺，外沿一道踏步，不设阻断运料的高槛。山面压入墙根。
    for i in range(-5,6):
        b.fill(x+i,69,z-4,x+i,69,z+4,pale if i%4==0 else 'andesite')
    for sign in (-1,1):
        side=x+sign*7
        b.fill(side,69,z-4,side,69,z+4,'polished_andesite_stairs[facing='+('east'if sign<0 else 'west')+']')
        for h in (-1,1):
            b.fill(side,69,z+5*h,side,69,z+6*h,grey)
            b.set(side,70,z+5*h,'polished_andesite_slab')
        for k in (6,7,8):
            # 两道山墙，明间贯通。顶段横带与压檐砖只取照片可辨的层次。
            v=z+sign*k
            b.fill(x-5,70,v,x+5,71,v,grey)
            b.fill(x-5,72,v,x+5,76,v,'light_gray_terracotta')
            b.fill(x-5,77,v,x+5,77,v,ash)
            b.fill(x-5,78,v,x+5,78,v,grey)
            for face in (-1,1):
                # 两山脚的勒脚比粉墙略出，下承门台，上口退收。
                b.set(x+6*face,70,v,grey)
                b.set(x+6*face,71,v,'polished_andesite_slab')
                b.fill(x+6*face,77,v,x+6*face,78,v,ash if k==8 else grey)
            for i in range(-5,6):
                top=82-abs(i)*2//3
                b.fill(x+i,79,v,x+i,top,v,'stone_bricks' if k==8 else 'light_gray_terracotta')
                if k==8:b.set(x+i,top,v,ash)
        # 遮在山墙内侧的檐柱与中柱、门枕和抱框。
        v=z+sign*5
        for i in (-5,0,5):
            b.fill(x+i,70,v,x+i,71,v,ash if not i else grey)
            b.fill(x+i,72,v,x+i,77,v,brown if i else wood)
        b.fill(x-5,77,v,x+5,77,v,'stripped_spruce_log[axis=x]')
        b.fill(x-5,71,v+sign,x+5,71,v+sign,ash)
        for i in (-5,5):
            b.set(x+i,70,v,pale)
            b.set(x+i,76,v,wood)
            b.set(x+i,77,v,beam)
        # 明善奏报所列未焚诸门的板扇。按焚前常开状态向内贴边，背面三穿带。
        leaf=z+sign*4
        b.fill(x,70,leaf,x+4,76,leaf,'mangrove_planks')
        b.fill(x,70,leaf,x,76,leaf,brown)
        b.fill(x+4,70,leaf,x+4,76,leaf,brown)
        for j in (71,73,75):
            b.fill(x+1,j,leaf,x+3,j,leaf,'stripped_mangrove_log[axis=x]')
        for i in (-1,0,1):
            b.set(x+i,69,leaf,ash)
        b.set(x-1,70,leaf,'polished_andesite_slab')
        b.set(x+1,70,v,pale)
        face='north' if sign>0 else 'south'
        for j in (71,75):
            b.fill(x+1,j,z+3*sign,x+3,j,z+3*sign,'dark_oak_trapdoor[open=true,facing='+face+']')
        b.set(x+3,73,z+3*sign,'polished_blackstone_button[face=wall,facing='+face+']')
    for i in (-5,0,5):
        b.fill(x+i,78,z-6,x+i,78,z+6,beam)
        b.fill(x+i,77,z-4,x+i,77,z+4,dark)
        b.fill(x+i,79,z-4,x+i,79,z+4,beam)
    for h in (-1,1):
        for k in (-5,5):
            b.set(x+6*h,77,z+k,'dark_oak_stairs[half=top,facing='+('east'if h<0 else 'west')+']')
        for k in (-4,4):
            b.set(x+5*h,76,z+k,'dark_oak_stairs[half=top,facing='+('north' if k<0 else 'south')+']')
        # 低出檐、分层山尖、素脊。照片没有给出瓦饰细目。
        b.fill(x+6*h,78,z-5,x+6*h,78,z+5,beam)
        b.fill(x+7*h,78,z-8,x+7*h,78,z+8,'deepslate_tile_slab[type=top]')
        for i in range(1,7):
            u=x+i*h
            roof=83-(2*i+1)//3
            b.fill(u,roof-1,z-5,u,roof-1,z+5,beam)
            for k in (-1,1):b.fill(u,roof-1,z+6*k,u,roof-1,z+7*k,grey)
            b.fill(u,roof,z-8,u,roof,z+8,'deepslate_tile_stairs[facing='+('east'if h<0 else 'west')+']' if i%3!=2 else 'deepslate_tiles')
            for v in (z-8,z+8):
                if roof>79:b.fill(u,79,v,u,roof-1,v,'light_gray_terracotta')
                b.set(u,roof,v,'deepslate_bricks')
    b.fill(x,80,z-7,x,82,z+7,beam)
    for k in (-1,1):
        b.fill(x-5,79,z+8*k,x+5,79,z+8*k,grey)
        b.fill(x-5,78,z+8*k,x+5,78,z+8*k,pale)
        b.fill(x,79,z+5*k,x,79,z+7*k,grey)
    b.fill(x,83,z-8,x,83,z+8,'deepslate_bricks')
    b.fill(x,84,z-8,x,84,z+8,'deepslate_brick_slab')
    for k in (-1,1):
        b.set(x,84,z+8*k,'deepslate_bricks')
        b.fill(x-4,78,z+9*k,x+4,78,z+9*k,'stone_brick_slab[type=top]')
        b.fill(x+3,78,z+3*k,x+3,79,z+3*k,'stripped_spruce_log')
        b.set(x+3,77,z+3*k,'lantern[hanging=true]')
    _yunliao_south_room(b)
    _hanhui_west122(b)


def _hanhui_west122(b):
    """含晖园运料门西角。仅替换本段旧墙，不改变全园边界折线、开门表与用种顺序。"""
    # 样097-2、086-4和588图的西北回折。保留原墙心南北两个接点。
    for x,z,_ in segments(((580,1018),(597,965))):
        if 2796<z<2920:
            for i in range(-2,3):
                for y in range(68,80):
                    b.blocks.pop((x+i,y,z),None)
    spine=([(2064,z) for z in range(2914,2920)] +
           [(x,2914) for x in range(2065,2105)] +
           [(2104,z) for z in range(2797,2914)])
    # 阴阳角按同一墙心距离收瓦，两折都不开口。只在池头落差处加一皮墙脚。
    ring={}
    for x,z in spine:
        for i in range(-2,3):
            for j in range(-2,3):
                p=x+i,z+j
                if 2796<p[1]<2920:ring[p]=min(ring.get(p,3),max(abs(i),abs(j)))
    for (x,z),r in ring.items():
        b.fill(x,67 if x>=2103 and z>=2911 else 68,z,x,69,z,'stone_bricks' if (x+3*z)%17 else 'andesite')
        if r==2:
            b.set(x,77,z,'polished_deepslate_slab[type=top]')
        else:
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,76,z,'red_terracotta')
            b.set(x,77,z,'stone_bricks')
            b.set(x,78,z,'deepslate_tiles')
            if r==0:b.set(x,79,z,'deepslate_brick_slab')

    def room(x,z,outer):
        # 局部 a 沿脊、d 朝前。内横屋向南，外短座向东，面阔与开口均推拟。
        half=9 if outer else 11
        y=68 if outer else 69
        along,across=('z','x') if outer else ('x','z')
        beam='stripped_spruce_log[axis='+along+']'
        tie='stripped_dark_oak_log[axis='+across+']'
        front,back=('east','west') if outer else ('south','north')
        def box(a,c,t,e,f,g,m):
            if outer:b.fill(x+t,y+c,z+a,x+g,y+f,z+e,m)
            else:b.fill(x+a,y+c,z+t,x+e,y+f,z+g,m)
        def dot(a,c,t,m):box(a,c,t,a,c,t,m)
        box(-half,-2 if outer else -1,-5,half,0,5,'stone_bricks')
        box(1-half,0,-4,half-1,0,4,'polished_andesite')
        box(-half,0,5,half,0,5,'smooth_stone')
        box(-3,-1,6,3,-1,6,'stone_bricks')
        box(-2,0,6,2,0,6,'polished_andesite_stairs[facing='+back+']')
        for a in (-3,3):dot(a,0,6,'polished_andesite')
        # 抱框和朝院小格窗。门扇退在内侧，留五格中口。后墙为低槛高窗。
        box(-half,1,-4,half,5,-4,'light_gray_terracotta')
        box(-half,1,-4,half,1,-4,'stone_bricks')
        for side in (-1,1):
            a=half*side
            box(a,1,-4,a,5,4,'stone_bricks')
            box(a,2,-3,a,5,3,'light_gray_terracotta')
            for i in range(4,half-1):
                u=i*side
                dot(u,1,4,'stone_bricks')
                dot(u,2,4,beam)
                box(u,3,4,u,5,4,'spruce_fence' if i!=(half+2)//2 else 'stripped_spruce_log')
                if 4<=i<=half-3:dot(u,4,-4,'dark_oak_fence')
            box(3*side,1,2,3*side,4,3,'dark_oak_planks')
            box(3*side,5,2,3*side,5,4,tie)
            for t in (-4,4):
                for u in (3*side,(half-1)*side):
                    dot(u,1,t,'polished_andesite')
                    box(u,2,t,u,5,t,'stripped_spruce_log')
                    dot(u,5,t+(-1 if t<0 else 1),tie)
            if not outer:box(5*side,1,-3,8*side,1,-3,'spruce_slab')
        for a in (-half+1,-3,3,half-1):box(a,6,-5,a,6,5,tie)
        for side in (-1,1):
            box(-half,6,4*side,half,6,4*side,beam)
            box(-half,6,6*side,half,6,6*side,'deepslate_tile_slab[type=top]')
            for j in range(1,6):
                t=side*j
                h=(10,10,9,8,8,7)[j]
                box(-half,h-1,t,half,h-1,t,beam)
                mat='deepslate_tile_stairs[facing='+(back if side>0 else front)+']'
                box(-half,h,t,half,h,t,mat if j!=3 else 'deepslate_tiles')
                for a in (-half,half):
                    box(a,6,t,a,h-1,t,'stone_bricks')
                    dot(a,h,t,'deepslate_bricks')
            a=side*half
            box(a,6,0,a,9,0,'stone_bricks')
            dot(3*side,5,0,'lantern[hanging=true]')
        box(-half,9,0,half,9,0,beam)
        box(-half,10,0,half,10,0,'deepslate_bricks')
        box(-half,11,0,half,11,0,'deepslate_tile_slab')

    room(2023,3108,True)
    # 顺门外坡脚，低处承台，高处接草坡，不垫平全院。
    b.fill(2030,67,3106,2030,67,3110,'andesite')
    b.fill(2033,68,3099,2033,68,3101,'stone_brick_stairs[facing=east]')
    b.fill(2032,67,3099,2032,67,3101,'andesite')
    b.fill(2034,68,3099,2034,68,3101,'andesite')

    room(2087,2933,False)
    # 两样曲线一自西山南下，一由东北角东挑。低矮收头只表平面，不拟门、洞。
    def tail(path):
        for (x,z),(u,v) in zip(path,path[1:]):
            for i in range(min(x,u),max(x,u)+1):
                for j in range(min(z,v),max(z,v)+1):
                    b.fill(i,67,j,i,69,j,'stone_bricks')
                    b.fill(i,70,j,i,72,j,'light_gray_terracotta')
                    b.set(i,73,j,'deepslate_tiles')
                    b.set(i,74,j,'deepslate_tile_slab')
    tail([(2076,2938),(2076,2946),(2075,2946),(2075,2949),(2073,2949),(2073,2951),
          (2071,2951),(2071,2953),(2069,2953),(2069,2958),(2070,2958),(2070,2960),
          (2074,2960),(2074,2959),(2075,2959),(2075,2956),(2073,2956),(2073,2957)])
    tail([(2099,2929),(2105,2929),(2105,2926),(2103,2926),(2103,2927)])
    # 咸丰分布图门内偏北的小横框。只拟落地的敞棚，留出旧路及东侧临水土肩。
    for x in (2068,2071,2077,2079):
        for z in (3048,3051):
            b.set(x,69,z,'polished_andesite')
            b.fill(x,70,z,x,73,z,'stripped_dark_oak_log')
        b.fill(x,74,3048,x,74,3051,'stripped_spruce_log[axis=z]')
    for z,v in ((3048,3047),(3051,3052)):
        b.fill(2068,73,z,2079,73,z,'stripped_dark_oak_log[axis=x]')
        b.fill(2067,74,v,2080,74,v,'deepslate_tile_slab[type=top]')
    for z,h in ((3048,75),(3049,76),(3050,76),(3051,75)):
        b.fill(2067,h-1,z,2080,h-1,z,'stripped_spruce_log[axis=x]')
        b.fill(2067,h,z,2080,h,z,'deepslate_tile_stairs[facing='+('south' if z<3050 else 'north')+']')
        for x in (2067,2080):b.set(x,h,z,'deepslate_bricks')
    b.fill(2067,77,3049,2080,77,3050,'deepslate_tile_slab')
    for x in (2071,2077):b.set(x,73,3049,'lantern[hanging=true]')


def _yunliao_south_room(b):
    """运料门内西南隅。两期地样共见短屋一座。北向及三间属推拟，不定用途。"""
    # 墙角与池西岸之间留出南绕和北来两径。北面落一踏，远离池中招凉榭。
    x,z=2081,3085
    grey='stone_bricks'
    ash='polished_andesite'
    wood='stripped_spruce_log'
    beam='stripped_spruce_log[axis=x]'
    b.land(x-12,z-7,x+12,z+6)
    b.fill(x-12,68,z-5,x+12,68,z+5,grey)
    b.fill(x-11,69,z-5,x+11,69,z+5,grey)
    b.fill(x-10,69,z-4,x+10,69,z+4,'polished_andesite')
    b.fill(x-10,69,z-5,x+10,69,z-5,'smooth_stone')
    b.fill(x-3,69,z-6,x+3,69,z-6,'polished_andesite_stairs[facing=south]')
    b.fill(x-9,68,z-8,x+9,68,z-6,'andesite')
    b.fill(x-3,68,z-9,x+3,68,z-7,'packed_mud')
    for s in (-1,1):
        b.set(x+s*4,69,z-6,grey)
        b.fill(x+s*11,70,z-4,x+s*11,75,z+4,grey)
        for j in range(-4,5):
            if abs(j)<4:b.fill(x+s*11,72,z+j,x+s*11,74,z+j,'light_gray_terracotta')
        b.fill(x+s*3,70,z-4,x+s*3,75,z-4,wood)
        # 两侧靠窗设低槛。内侧深色柱梁、外侧竖格，正中不放桌案。
        for u in range(4,10):
            i=x+s*u
            b.fill(i,70,z-4,i,71,z-4,grey)
            b.set(i,71,z-4,'spruce_planks')
            b.fill(i,72,z-4,i,74,z-4,'spruce_fence' if u!=7 else wood)
            b.set(i,75,z-4,beam)
        b.fill(x+3*s,70,z-3,x+3*s,74,z-2,'spruce_planks')
        b.fill(x+3*s,75,z-4,x+3*s,75,z-2,'stripped_spruce_log[axis=z]')
        b.fill(x+s*4,71,z-3,x+s*9,71,z-3,'dark_oak_slab[type=top]')
    b.fill(x-10,70,z+4,x+10,71,z+4,grey)
    b.fill(x-10,72,z+4,x+10,75,z+4,'light_gray_terracotta')
    b.fill(x-2,75,z-4,x+2,75,z-4,'dark_oak_planks')
    for i in (-10,-3,3,10):
        for j in (-4,4):
            b.set(x+i,70,z+j,ash)
            b.fill(x+i,71,z+j,x+i,75,z+j,wood)
        b.fill(x+i,76,z-5,x+i,76,z+5,'stripped_dark_oak_log[axis=z]')
    for s in (-1,1):
        b.fill(x-10,76,z+4*s,x+10,76,z+4*s,beam)
        b.fill(x-11,76,z+6*s,x+11,76,z+6*s,'deepslate_tile_slab[type=top]')
        for j in range(1,6):
            v=z+s*j
            h=80-(j*3+1)//4
            b.fill(x-11,h-1,v,x+11,h-1,v,beam)
            b.fill(x-11,h,v,x+11,h,v,'deepslate_tile_stairs[facing='+('south' if s<0 else 'north')+']' if j!=2 else 'deepslate_tiles')
            for i in (-11,11):
                if h>76:b.fill(x+i,76,v,x+i,h-1,v,grey)
                b.set(x+i,h,v,'deepslate_bricks')
    b.fill(x-11,79,z,x+11,79,z,beam)
    b.fill(x-11,80,z,x+11,80,z,'deepslate_bricks')
    b.fill(x-11,81,z,x+11,81,z,'deepslate_tile_slab')
    for i in (-11,11):b.fill(x+i,76,z,x+i,79,z,grey)
    for i in (-3,3):
        b.set(x+i,75,z,'lantern[hanging=true]')
        for k in (-1,1):
            b.set(x+i,75,z+k*5,'spruce_stairs[half=top,facing='+('south' if k<0 else 'north')+']')


def _zao_outer_heads132(b):
    """藻园门外。样098-3、1203和故宫书00005462。只收西岸水嘴和桥头坡脚。
    最西格收土。图上相望的另两股水在图域外，白隙不擅作穿堤的闸涵。
    """
    # 以桥轴配准。北股两侧渐展，南股北肩短、南肩斜收。水口在西界内压缩。
    for z,top,bottom in ((2452,(2,2,3,4,5,6,8),(2,3,3,4,5,6,8)),
                         (2536,(2,2,2,2,3,4,6),(2,2,3,4,4,5,7))):
        for x,(a,c) in enumerate(zip(top,bottom),1):
            b.water(x,z-a,x,z+c)
            for j in (z-a-1,z+c+1):
                if (j+2*x)%5<2:
                    b.set(x,66,j,('gravel','coarse_dirt','andesite')[(j+x)%3])
        # 留一格干岸，嘴尖低、外圈高。
        for sign,rim in ((-1,top),(1,bottom)):
            for x,j in enumerate((2,)+rim):
                for d in (1,2,3):
                    q=z+sign*(j+d)
                    b.land(x,q,x,q,66 if d==1 or x>=6 else 67)
        b.land(0,z-3,0,z+3,66)
    # 第三处对西边院角。先有南延的西沟，才在本岸接短嘴，避开已嵌岸石。
    if any(x<=8 and u>=16 and z<=2581<=v for x,z,u,v in b.waters):
        b.water(1,2580,7,2582)
        b.water(2,2579,5,2579)
        b.water(3,2583,5,2583)
        b.land(0,2579,0,2583,66)
        b.land(1,2579,1,2579,66)
        b.land(1,2583,2,2583,66)
        b.land(0,2578,1,2578,67)
        b.land(2,2578,5,2578,66)
        b.land(2,2577,5,2577,67)
        b.land(0,2584,2,2584,67)
        b.land(3,2584,5,2584,66)
        b.land(3,2585,5,2585,67)
        b.land(6,2579,6,2579,66)

    # 故宫河图赭路直抵桥头，图73交岸略撇。坡宽、踏面和散石均为概括。
    # 桥础、栏端、桥身、原路及门前夹院原位保留。
    # 对着桥的原土肩仅维持天然的两级等高带，不沿河通铺一条臆测的石道。
    for lo,hi,u,v in ((2457,2496,2461,2496),(2524,2532,2524,2529)):
        b.land(0,lo,3,hi,67)
        b.land(4,u,7,v,66)
    for lo,hi in ((2497,2501),(2519,2523)):
        b.land(0,lo,4,hi,67)
        b.land(5,lo,7,hi,66)
    for x,z,u,v in ((4,2460,5,2460),(4,2530,4,2530),(5,2528,6,2529),
                    (1,2446,2,2446),(0,2542,2,2542)):
        b.land(x,z,u,v,67)
    for side in (-1,1):
        def row(d):return 2510+side*d
        for d in range(5,11):
            z=row(d)
            # 西来路沿地图边缘张开，再降至原有低岸。
            right=4 if d==5 else 3 if d<8 else 2
            y=68 if d<=8 else 67
            b.land(0,z,right,z,y)
            for x in range(right+1):
                if d==8:v='andesite_slab'
                elif d==5:v='stone_bricks' if x==right else 'andesite'
                elif x==right:v='andesite' if d<8 else 'gravel'
                else:v=('gravel','coarse_dirt','andesite','gravel')[(x+z)%4]
                b.set(x,y,z,v)
        for d in (6,7,8):
            b.land(4,row(d),6,row(d),67)
            b.land(7,row(d),7,row(d),66)
        b.land(3,row(8),3,row(8),67)
        # 桥东贴门外原有高地张肩。东侧低滩和旧坡留原状。
        b.set(22,68,row(5),'andesite')


def protect_west_crossings(b):
    # 图73、图90。西外河沿西墙南北贯通，西北门桥与藻园门桥下明水接回原河。
    # 西桥由 x7..17 明确保留，前后两端各 z 一排被整地压住。
    # 只取桥外原湿带 x8..16，避免拓宽紧邻桥台的 x7、17。
    for z in (590, 602, 2504, 2516):
        b.water(8, z, 16, z)

def protect_north_crossing(b):
    # 图71、73。大北门外河在桥前拱起，桥两侧原湿带 z38..58。
    # 中央 z47..49 仍通，逐侧只恢复已被整地压住的两小段。
    for x in (1968, 1984):
        b.water(x, 38, x, 46)
        b.water(x, 50, x, 58)


def _north_platform(b):
    """大北门高台。样045-1北缘、样1203及绢本鱼跃鸢飞右上，保留原门轴与门外双狮。"""
    from timber import _Frame, _roof
    x = 1976
    # 原门身宽47、深15。撤其通层门廊和内梯，墙身接缝与前院不动。
    b.fill(x-24,69,102,x+24,79,122,'air')
    b.fill(x-26,80,102,x+26,98,122,'air')
    b.fill(x-24,68,103,x+24,78,121,'stone_bricks')
    b.fill(x-24,79,103,x+24,79,121,'smooth_stone')
    for j in (-1,1):
        z = 112+9*j
        b.fill(x-24,70,z,x+24,76,z,'red_terracotta')
        b.fill(x-24,77,z,x+24,77,z,'polished_andesite')
        b.fill(x-24,78,z,x+24,78,z,'smooth_stone')
        # 绢本栏下另有出挑的白石沿，断面就格网退收一层。
        lip = 'north' if j>0 else 'south'
        b.fill(x-24,79,z+j,x+24,79,z+j,'polished_andesite_stairs[half=top,facing='+lip+']')
        # 三道门只开中间三间，石包角、承枋和回收的门扇均属推拟。
        for u in (-24,-15,15,24):
            b.fill(x+u,69,z,x+u,76,z,'polished_andesite')
        for c,r in ((x,4),(x-10,3),(x+10,3)):
            b.fill(c-r-1,76,z,c+r+1,76,z,'dark_oak_log[axis=x]')
            b.fill(c-r-1,75,z,c-r-1,69,z,'smooth_stone')
            b.fill(c+r+1,75,z,c+r+1,69,z,'smooth_stone')
    for c,r in ((x,4),(x-10,3),(x+10,3)):
        b.fill(c-r,69,103,c+r,75,121,'air')
        b.fill(c-r,68,103,c+r,68,121,'polished_andesite')
        for z in (103,109,116,121):
            b.fill(c-r,68,z,c+r,68,z,'smooth_stone')
            b.fill(c-r,76,z,c+r,76,z,'dark_oak_log[axis=x]')
        for side in (-1,1):
            u = c+r*side
            b.fill(u,69,109,u,75,112+(r-3),'stripped_mangrove_log')
            b.fill(u,69,109,u,69,112+(r-3),'polished_andesite')
            b.fill(u,75,109,u,75,112+(r-3),'dark_oak_log[axis=z]')
            for y in (70,73):
                b.fill(u,y,109,u,y,112+(r-3),'mangrove_planks')
            b.set(u,72,113+(r-3),'polished_blackstone_button[face=wall,facing=south]')
            for z in (104,120):
                face = 'east' if side>0 else 'west'
                b.set(u,75,z,'dark_oak_stairs[half=top,facing='+face+']')
            # 灯位靠洞侧，上有承木，避开中道。
            b.set(u,75,116,'lantern[hanging=true]')
    _north_steps(b,x)
    # 样045-1五间带两端窄带及南向廊。柱外留出周走的台沿，南廊接阶。
    cols = (-19,-12,-4,4,12,19)
    for u in (-23,23):
        b.fill(x+u,80,105,x+u,86,105,'stripped_mangrove_log')
        b.fill(x+u,80,119,x+u,86,119,'stripped_mangrove_log')
        b.fill(x+u,86,104,x+u,86,120,'dark_oak_log[axis=z]')
        b.fill(x+u,87,105,x+u,87,119,'dark_prismarine')
    # 图71、73、90 前后细带，取两面各三格柱距，中间八格。
    b.fill(x-19,79,108,x+19,79,116,'spruce_planks')
    for z in (105,119):
        j = -1 if z==105 else 1
        b.fill(x-23,86,z,x+23,86,z,'dark_oak_log[axis=x]')
        b.fill(x-23,85,z,x+23,85,z,'warped_planks')
        b.fill(x-23,87,z,x+23,87,z,'dark_prismarine')
        # 檐下木色檐枋与青色横带相叠，柱头收成挑梁。
        b.fill(x-23,87,z+2*j,x+23,87,z+2*j,'oak_slab[type=top]')
        b.fill(x-23,80,z+2*j,x+23,80,z+2*j,'spruce_fence')
        for u in (*cols,-23,23):
            p = x+u
            b.fill(p,80,z,p,86,z,'stripped_mangrove_log')
            b.set(p,80,z,'polished_andesite')
            b.set(p,80,z+2*j,'stripped_dark_oak_log')
            b.set(p,81,z+2*j,'dark_oak_slab')
            b.set(p,85,z,'dark_prismarine')
            b.fill(p,86,z,p,86,z+2*j,'dark_oak_log[axis=z]')
            b.set(p,85,z+j,'warped_planks')
            b.fill(p-1,87,z+2*j,p+1,87,z+2*j,'stripped_spruce_log[axis=x]')
        # 台上南向五间，次梢间有槛窗。图中额色可见，未据此题字。
        t = 116 if j==1 else 108
        b.fill(x-19,85,t,x+19,85,t,'dark_oak_log[axis=x]')
        b.fill(x-19,86,t,x+19,86,t,'cyan_terracotta')
        for u in cols:
            b.fill(x+u,80,t,x+u,85,t,'stripped_dark_oak_log')
        for l,r in zip(cols,cols[1:]):
            for u in range(l+1,r):
                p = x+u
                if l<0<r:
                    if abs(u)>1:
                        b.fill(p,80,t,p,84,t,'spruce_planks')
                        if abs(u)==2:
                            b.fill(p,82,t,p,83,t,'birch_fence')
                    else:
                        b.set(p,84,t,'spruce_fence')
                    continue
                b.set(p,80,t,'stripped_spruce_log')
                b.set(p,81,t,'stripped_oak_log[axis=x]')
                b.set(p,84,t,'spruce_fence')
                mid = abs(u*2-l-r)<=1
                b.set(p,82,t,'stripped_spruce_log' if mid else 'white_stained_glass_pane')
                b.set(p,83,t,'stripped_spruce_log' if mid else 'birch_fence')
        for u in (-8,8):
            b.set(x+u,84,z,'lantern[hanging=true]')
    for u in (-24,24):
        b.fill(x+u,80,103,x+u,80,117,'spruce_fence')
        b.set(x+u,80,121,'stripped_dark_oak_log')
        b.set(x+u,81,121,'dark_oak_slab')
    for u in cols:
        b.fill(x+u,87,104,x+u,87,120,'dark_oak_log[axis=z]')
    for u in (-19,19):
        b.fill(x+u,80,109,x+u,85,115,'light_gray_terracotta')
        b.fill(x+u,86,109,x+u,86,115,'dark_oak_log[axis=z]')
        for z in (110,114):
            b.fill(x+u,80,z,x+u,85,z,'stripped_spruce_log')
    # 南北两面都有借光的槛窗，室内仅留两道挂灯。器物陈设无据，暂不定用途。
    for u in (-12,12):
        b.set(x+u,86,112,'chain')
        b.set(x+u,85,112,'lantern[hanging=true]')
    _roof(_Frame(b,x,112,'s'),88,47,15,3,'xie','gray','palace',cols)


def _north_steps(b,x):
    """样045-1。两道长阶沿墙内侧升向台南廊，各有十一升，踏面和出入转折按格网。"""
    for side in (-1,1):
        face = 'west' if side>0 else 'east'
        def at(d):
            return x+d*side
        # 北垣东、西折角深浅不一。原墙的压顶瓦与外面保留，内墙脚收齐。
        # 图90门外前院两道引墙原在 z112 止，和北垣脚之间缺一格。
        # x2020 原可由墙脚横穿至院外。以原墙同式补闭，保留 z113 上方出檐。
        b.fill(at(44),70,113,at(44),74,113,'red_terracotta')
        b.set(at(44),75,113,'deepslate_tiles')
        b.set(at(44),76,113,'deepslate_tile_slab')
        b.fill(at(25),69,118,at(42),82,122,'air')
        b.fill(at(25),68,118,at(46),68,121,'stone_bricks')
        b.fill(at(43),68,119,at(46),68,122,'polished_andesite')
        y = 68
        for d in range(42,24,-1):
            rise = d in (42,41,39,38,36,35,33,32,30,29,27)
            y += int(rise)
            p = at(d)
            # 墙根与梯座相接。避免斜收的大墙和踏步之间形成深缝。
            b.fill(p,68,117,p,y-1,121,'stone_bricks')
            b.fill(p,y,118,p,y,120,'stone_brick_stairs[facing='+face+']' if rise else 'polished_andesite')
            for z in (117,121):
                b.fill(p,y,z,p,y+1,z,'stone_bricks')
                b.set(p,y+2,z,'smooth_stone_slab')
            b.fill(p,69,121,p,y,121,'red_terracotta')
            b.set(p,69,121,'stone_bricks')
            # 前段原墙在阶后的内侧转折，不留露天落井。
            for z in range(114,117):
                for h in range(68,y+1):
                    if b.get(p,h,z) in (None,'air'):
                        b.set(p,h,z,'polished_andesite' if h==y else 'stone_bricks')
        for d in (25,43):
            for z in (117,121):
                if d==43 and z==121:
                    continue
                h = 79 if d==25 else 68
                b.fill(at(d),h+1,z,at(d),h+2,z,'smooth_stone')
                b.set(at(d),h+3,z,'smooth_stone_slab')


def _north_guard_rooms(b):
    """东、西值房各三间。样045-1西端耳房、样1203东端小格，附房不占主屋开间。"""
    for side in (-1,1):
        c = 1976 + 67*side
        def at(t):
            return c+t*side
        # 原三间面南，北面补槛墙与格窗。旧穿堂后檐的踏步位置收为条石勒脚。
        b.fill(c-3,70,131,c+3,70,131,'stone_bricks')
        b.fill(c-3,71,131,c+3,73,131,'stripped_spruce_log')
        for u in (-2,-1,1,2):
            b.fill(c+u,71,131,c+u,72,131,'white_stained_glass_pane')
        b.fill(c-4,69,129,c+4,69,129,'air')
        for t in (-3,3):
            b.fill(c+t,70,139,c+t,73,139,'dark_oak_log')
            b.fill(c+t,70,138,c+t,72,138,'spruce_planks')
        # 靠北墙一侧只取简单案面、板凳，留出原陈设与门前通路。
        b.fill(at(-7),70,132,at(-4),70,132,'spruce_slab[type=top]')
        for i in (-7,-4):
            b.set(at(i),70,132,'stripped_spruce_log')
        b.fill(at(-6),70,134,at(-5),70,134,'dark_oak_slab')
        b.fill(c-2,73,139,c+2,73,139,'spruce_fence')
        # 耳房向外贴山，后檐齐主房，前檐退两格。正面另开一扇宽门。
        b.fill(at(11),68,130,at(18),68,140,'polished_andesite')
        b.fill(at(11),69,130,at(18),74,139,'air')
        b.fill(at(11),69,131,at(17),69,137,'stone_bricks')
        b.fill(at(11),69,132,at(16),69,136,'andesite')
        for z in (131,137):
            b.fill(at(11),70,z,at(17),72,z,'stripped_spruce_log')
            b.fill(at(11),73,z,at(17),73,z,'dark_oak_log[axis=x]')
        b.fill(at(17),70,132,at(17),73,136,'light_gray_terracotta')
        b.fill(at(17),73,131,at(17),73,137,'dark_oak_log[axis=z]')
        for t in (11,14,17):
            for z in (131,137):
                b.fill(at(t),70,z,at(t),72,z,'dark_oak_log')
        b.fill(at(12),70,137,at(13),72,137,'air')
        b.fill(at(12),69,138,at(13),69,138,'stone_brick_stairs[facing=north]')
        b.fill(at(15),71,137,at(16),72,137,'white_stained_glass_pane')
        b.fill(at(17),71,133,at(17),72,135,'white_stained_glass_pane')
        b.fill(at(14),70,132,at(16),70,132,'spruce_slab')
        for z in (132,136):
            b.fill(at(11),73,z,at(17),73,z,'dark_oak_log[axis=x]')
        for j in (-1,1):
            facing = 'north' if j==1 else 'south'
            for d in (1,2,3,4):
                z = 134+j*d
                y = 74+(4-d)//2
                b.fill(at(11),y,z,at(18),y,z,'deepslate_tile_stairs[facing='+facing+']'
                       if d%2==0 else 'deepslate_tiles')
                if y>74:
                    b.fill(at(11),74,z,at(17),74,z,'spruce_planks')
        b.fill(at(11),74,134,at(17),74,134,'dark_oak_log[axis=x]')
        b.fill(at(11),75,134,at(18),75,134,'deepslate_tiles')
        b.fill(at(11),76,134,at(18),76,134,'polished_deepslate_slab')


def _north_chambers(b):
    """北楼门内檐、台身与值房。室外取绢本色带，光源及细木构造从简。"""
    # 栏上有额色，字不可读。青枋下收短托，明间留通道，外柱至槛窗之间不落柱。
    cols = (-23,-19,-12,-4,4,12,19,23)
    for d in (-1,1):
        z = 112+7*d
        wall = 112+4*d
        for u in cols:
            x = 1976+u
            for j in (-1,1):
                if abs(u+j) < 23:
                    b.set(x+j,84,z,'warped_stairs[half=top,facing='+('west' if j==1 else 'east')+']')
            b.fill(x,86,z-d,x,86,wall+d,'stripped_spruce_log[axis=z]')
            b.set(x,85,z-d,'dark_oak_stairs[half=top,facing='+('south' if d==1 else 'north')+']')
            if abs(u)==23:
                continue
            b.set(x,85,wall+d,'dark_oak_stairs[half=top,facing='+('north' if d==1 else 'south')+']')
            b.set(x,84,z+d,'stripped_oak_log[axis=z]')
        # 明间门扇启向室内，靠两旁收起。门槛嵌平，不妨前后穿行。
        b.fill(1975,79,wall,1977,79,wall,'dark_oak_log[axis=x]')
        for x in (1974,1978):
            b.fill(x,80,wall-d,x,81,wall-d,'stripped_spruce_log')
            b.fill(x,82,wall-d,x,83,wall-d,'birch_fence')
            b.set(x,84,wall-d,'spruce_planks')
        # 第二十五景右上，台沿下及西阶下可见大块赭黄乱石。只改内侧露明面。
        for i in range(16,43):
            x = 1976+i*d
            for y in range(70,80):
                if b.get(x,y,121)!='red_terracotta':
                    continue
                a = (i+(y//3)%2)//3
                k = (a*3+(y+a%3)//3*5)%9
                b.set(x,y,121,('sandstone','smooth_sandstone','packed_mud',
                               'cut_sandstone','sandstone','terracotta',
                               'smooth_sandstone','sandstone','dripstone_block')[k])
        # 西值房按样045-1，东房仅比照。次间提高采光口，明间门扇贴内柱。
        c = 1976+67*d
        for j in (-1,1):
            for i in range(4,10):
                x = c+i*j
                b.set(x,73,139,'stripped_spruce_log[axis=x]')
                if i in (4,7):
                    b.fill(x,71,139,x,72,139,'stripped_dark_oak_log')
                else:
                    b.set(x,72,139,'oak_fence')
                    b.set(x,71,139,'white_stained_glass_pane')
            x = c+2*j
            b.fill(x,70,137,x,72,138,'stripped_spruce_log')
            b.fill(x,71,137,x,71,138,'spruce_fence')
            b.set(c+3*j,70,139,'polished_andesite')
        b.fill(c-2,69,139,c+2,69,139,'stripped_dark_oak_log[axis=x]')
        # 乾隆五十九年西值房与游廊同列的修单提到连檐和瓦口。
        # 西值房以连续半板承瓦下缘，两头见短挑木。清单未分项，不据此推到东房。
        if d==-1:
            for j in (-1,1):
                outer,inner = 135+6*j,135+5*j
                b.fill(c-10,74,outer,c+10,74,outer,'spruce_slab[type=top]')
                for t in (-10,-4,4,10):
                    b.set(c+t,74,outer,'stripped_spruce_log[axis=z]')
                for t in (-7,0,7):
                    b.set(c+t,74,inner,'oak_slab[type=top]')
        # 耳房低一层檐，短梁下照明，灯位在门线以外。
        b.set(c+14*d,72,136,'lantern[hanging=true]')
        b.fill(c+12*d,69,137,c+13*d,69,137,'stripped_spruce_log[axis=x]')
        b.fill(c+15*d,72,137,c+16*d,72,137,'oak_fence')


def _north_bank(b):
    """样098-3北河过桥。将两端略向岸上放宽，河中原净跨、接岸水线及步级纵坡不变。"""
    x = 1976
    for sign in (-1,1):
        f = 'north' if sign>0 else 'south'
        for side in (-1,1):
            for j,w in enumerate((9,8,7,6)):
                z = 48+sign*(17-j)
                y = 68+min(j,2)
                p = x+side*w
                b.fill(x+side*6,65,z,p,y-1,z,'stone_bricks')
                b.fill(x+side*6,y,z,p,y,z,'stone_brick_stairs[facing='+f+']' if j in (1,2) else 'smooth_stone')
                b.fill(x+side*6,y+1,z,p,73,z,'air')
                b.set(p,y,z,'polished_andesite')
                b.set(p,y+1,z,'smooth_stone' if j==0 else 'andesite_wall')
                if j==0:
                    b.set(p,y+2,z,'smooth_stone_slab')
                if j:
                    # 向岸侧回折一格，使栏墙面接。
                    b.set(p,y,z+sign,'polished_andesite')
                    b.set(p,y+1,z+sign,'andesite_wall')
            # 台身侧面顺原草坡收进。仅至原岸最后的旱格，不在河中放桩。
            for step in (12,13,14):
                z = 48+step*sign
                b.fill(x+7*side,65,z,x+7*side,67,z,'stone_bricks')
                b.set(x+7*side,67,z,'polished_andesite')
                if step>12:
                    b.fill(x+8*side,65,z,x+8*side,66,z,'stone_bricks')
                    b.set(x+8*side,67,z,'stone_brick_slab')
        # 原桥顶石下的植土剖面收到两角石柱间。保留柱头及水位线上原有刻石。
        z = 48+12*sign
        b.fill(x-5,65,z,x+5,68,z,'stone_bricks')
        b.fill(x-5,66,z,x+5,66,z,'polished_andesite')


def _north_court(b):
    """图71、73、90。前院东西引墙中段的短矩形，先放置整座，末次按同图短框开启两扇。"""
    z = 99
    for x in (1932,2020):
        # 两侧保留通长墙基，门占墙心。板扇合缝在中，颜色及门枕均为示意。
        b.fill(x-1,68,z-3,x+1,68,z+3,'stone_bricks')
        b.fill(x-1,69,z-3,x+1,69,z+3,'polished_andesite')
        b.fill(x,70,z-2,x,73,z+2,'stripped_mangrove_log')
        b.fill(x,70,z,x,73,z,'stripped_dark_oak_log')
        for j in (-1,1):
            u = x+j
            for k in (-3,3):
                b.fill(u,70,z+k,u,73,z+k,'stripped_dark_oak_log')
                b.fill(x,70,z+k,x,74,z+k,'stone_bricks')
                b.set(u,70,z+k,'smooth_stone')
            b.fill(u,74,z-3,u,74,z+3,'dark_oak_log[axis=z]')
            b.fill(u,75,z-4,u,75,z+4,'deepslate_tiles')
            facing = 'west' if j==1 else 'east'
            b.fill(x+2*j,75,z-4,x+2*j,75,z+4,'deepslate_tile_stairs[facing='+facing+']')
            for k in (-1,1):
                b.set(u,71,z+k,'polished_blackstone_button[face=wall,facing='+('east' if j==1 else 'west')+']')
                b.set(u,73,z+2*k,'dark_oak_stairs[half=top,facing='+('south' if k==1 else 'north')+']')
            # 两翼门枕脚下压石，临草地各降一阶。
            b.fill(x+2*j,68,z-3,x+2*j,68,z+3,'stone_bricks')
            b.fill(x+2*j,69,z-2,x+2*j,69,z+2,'polished_andesite_stairs[facing='+facing+']')
            for dz in (-3,3):
                b.set(x+2*j,69,z+dz,'smooth_stone_slab')
                b.set(u,69,z+dz,'smooth_stone')
        b.fill(x,74,z-2,x,74,z+2,'dark_oak_log[axis=z]')
        b.fill(x,76,z-4,x,76,z+4,'polished_deepslate_slab')


def _north_inner_stone(b):
    """北楼门内北垣。绢本第二十五景，西蹬道以西仍是赭色大石与浅压口，东端近楼亦可辨。"""
    # 只替内侧露明的一皮，不改墙线、外面及原脊。东房后的一段依西侧比照。
    # 以错缝色块近似画上的不规则石缝，石色及收止位置均为转译。
    stones=('sandstone','terracotta','cut_sandstone','dripstone_block',
            'smooth_sandstone','terracotta','sandstone','light_gray_terracotta',
            'cut_sandstone','terracotta','smooth_sandstone')
    # 画上约两层错列大石，手排接缝转折。地面向上第 1 至 6 皮。
    joints=((0,4,9,12,17,21,25,29,34,38),
            (0,5,9,13,17,21,26,30,34,38),
            (1,5,8,13,16,22,25,30,35,39),
            (2,6,10,15,19,24,29,33,36,40),
            (1,6,10,14,19,24,28,33,37,39),
            (2,5,11,14,19,23,28,34,37,40))
    # 东引墙和大墙相接，原来内转的狭缝向上探到压顶。
    b.fill(2019,70,113,2019,76,113,'red_terracotta')
    for start,end in ((1870,1943),(2009,2065)):
        for x in range(start,end+1):
            z=next((t for t in range(119,111,-1) if b.get(x,73,t)=='red_terracotta'),None)
            if z is None:
                continue
            for y,row in enumerate(joints,71):
                if b.get(x,y,z)!='red_terracotta':
                    continue
                # 沿东西两边相邻石面错开长缝。阶脚填石以内保持原状。
                i=(x-1870)%41
                j=sum(k<=i for k in row)+(x-1870)//41*10
                b.set(x,y,z,stones[(j+(3 if y>=74 else 0))%len(stones)])
            if b.get(x,77,z)=='stone_bricks':
                b.set(x,77,z,'polished_andesite')
            if b.get(x,77,z+1)=='polished_deepslate_slab[type=top]':
                b.set(x,77,z+1,'smooth_stone_slab[type=top]')


def _north_east_duty(b):
    """大北门内东值房。图31与样1203东屋三间，外端进深较短。檐下工艺、门窗和照明从简。"""
    stone='polished_andesite'
    ash='stone_bricks'
    timber='stripped_spruce_log'
    post='stripped_dark_oak_log'
    tie='dark_oak_log[axis=z]'
    beam='stripped_spruce_log[axis=x]'
    # 样1203 三跨约 8/6/7，按现有主屋二十格作 7/6/7。两条梁轴与槛柱一并校回。
    for side in (-1,1):
        prev=2043+4*side
        now=2043+3*side
        for z in (131,139):
            b.set(prev,70,z,ash)
            b.set(prev,71,z,'white_stained_glass_pane')
            b.set(prev,72,z,'oak_fence')
            b.set(prev,73,z,beam)
            b.set(prev,74,z,'dark_oak_log[axis=x]')
            b.set(now,70,z,stone)
            b.fill(now,71,z,now,73,z,post)
        b.fill(prev,74,132,prev,74,138,'air')
        for z in (133,135,137):
            b.set(prev,75,z,'air')
            b.set(now,75,z,tie if z!=135 else timber)
        b.fill(prev,76,134,prev,76,136,'air')
        b.fill(now,76,134,now,76,136,tie)
        b.fill(now,74,131,now,74,139,tie)
        b.set(prev,73,135,'air')
        b.set(now,73,135,'lantern[hanging=true]')
    for j in (-1,1):
        outer=135+j*5
        b.fill(2034,74,outer,2052,74,outer,beam)
        for x in (2033,2040,2046,2053):
            b.set(x,73,outer,'dark_oak_stairs[half=top,facing='+('north' if j>0 else 'south')+']')
            b.set(x,74,outer,tie)
        for x in (2039,2047):
            b.set(x,73,outer,'air')
        # 东值房自身的梁轴外伸到瓦下，檐板只收在原瓦沿以内。
        # 细部从简，不将乾隆五十九年西值房等处的修单移作东屋记录。
        edge=135+j*6
        b.fill(2033,74,edge,2053,74,edge,'spruce_slab[type=top]')
        for x in (2033,2040,2046,2053):
            b.set(x,74,edge,tie)
    # 东屋后窗，内间低槛。南面保留原扇和门路。
    for x in (2034,2035,2037,2038,2048,2049,2051,2052):
        b.set(x,72,131,'spruce_fence')
    for x in (2036,2050):
        b.fill(x,71,131,x,72,131,timber)
    for x in (2034,2037,2048,2051):
        b.fill(x,70,138,x+1,70,138,'spruce_slab[type=top]')
    # 与主身共山。由 X2053 量至 X2063。北檐齐，前口退二格，保持南门和屋后夹道。
    # 侧面不另作出挑，以山墙齐台边收瓦，不占东山外草地。
    b.fill(2054,68,130,2063,68,139,stone)
    b.fill(2054,69,131,2063,69,137,ash)
    b.fill(2054,69,132,2062,69,136,'andesite')
    b.fill(2054,70,131,2063,73,137,'air')
    for z in (131,137):
        b.fill(2054,70,z,2063,70,z,ash)
        b.fill(2054,71,z,2063,72,z,'white_terracotta')
        b.fill(2054,73,z,2063,73,z,beam)
        # 样1203，短屋两端间只读出一条中线。用一架通梁示意，不添实隔墙。
        for x in (2054,2059,2063):
            b.set(x,70,z,stone)
            b.fill(x,71,z,x,72,z,post if x in (2054,2063) else timber)
    b.fill(2063,70,132,2063,70,136,ash)
    b.fill(2063,71,132,2063,72,136,'light_gray_terracotta')
    b.fill(2063,73,131,2063,73,137,tie)
    for z in range(133,136):
        b.set(2063,71,z,'white_stained_glass_pane')
        b.set(2063,72,z,'spruce_fence')
    # 门边短梃止于南面。中线只指示分架，不把短屋定作两个房间。
    b.set(2057,70,137,stone)
    b.fill(2057,71,137,2057,72,137,timber)
    for x in (2058,2060,2061,2062):
        b.set(x,71,137,'white_stained_glass_pane')
        b.set(x,72,137,'oak_fence')
    b.fill(2055,70,137,2056,72,137,'air')
    b.fill(2055,69,137,2056,69,137,'stripped_dark_oak_log[axis=x]')
    b.fill(2055,69,138,2056,69,138,'stone_brick_stairs[facing=north]')
    for x in (2054,2057):
        b.set(x,69,138,stone)
        b.set(x,70,138,'polished_andesite_slab')
    # 东端梁随进深搭到前后檐枋。窗下低台、旧案及一盏照明均不指认为档载室内陈设。
    b.fill(2058,70,136,2062,70,136,'spruce_slab')
    b.fill(2057,70,132,2059,70,132,'spruce_slab[type=top]')
    for x in (2057,2059):
        b.set(x,70,132,'stripped_spruce_log')
    for x in (2054,2059):
        b.fill(x,73,131,x,73,137,tie)
    b.set(2059,72,136,'lantern[hanging=true]')
    for s in (-1,1):
        for d in range(1,5):
            z=134+d*s
            y=74+(4-d)//2
            if y==75:b.fill(2054,74,z,2063,74,z,'spruce_planks')
            tile='deepslate_tile_stairs[facing='+('north' if s>0 else 'south')+']'
            b.fill(2054,y,z,2063,y,z,tile if not d%2 else 'deepslate_tiles')
        b.fill(2054,73,134+4*s,2063,73,134+4*s,'spruce_slab[type=top]')
        for x in (2054,2059,2063):
            b.set(x,73,134+4*s,tie)
    b.fill(2054,74,134,2063,74,134,'dark_oak_log[axis=x]')
    b.fill(2054,75,134,2063,75,134,'deepslate_tiles')
    b.fill(2054,76,134,2063,76,134,'polished_deepslate_slab')


def _north_forehall(b):
    """样098-3北桥南端前门。中段宽，两端窄，明间中部有横画。只取三段柱位，不另加门额。"""
    c=1976
    wood='stripped_mangrove_log'
    column='stripped_dark_oak_log'
    stone='polished_andesite'
    # 不动桥头、引墙及脊线。原前后柱压在通用小门的窄开间上，改为三、八、三。
    b.fill(1969,70,71,1983,75,79,'air')
    for x in (1973,1979):
        b.fill(x,76,74,x,76,76,'air')
        for z in (70,80):b.set(x,75,z,'air')
    for side in (-1,1):
        mid=c+4*side
        outer=c+7*side
        # 素色山墙，檐下两窄带收口。门枕与收扇明示在进深中部，启闭方式为推拟。
        b.fill(outer,70,72,outer,70,78,'stone_bricks')
        b.fill(outer,71,72,outer,74,78,'white_terracotta')
        b.fill(outer,75,71,outer,75,79,'stripped_mangrove_log[axis=z]')
        b.fill(mid,75,71,mid,75,79,'dark_oak_log[axis=z]')
        b.fill(mid,76,74,mid,76,76,'stripped_mangrove_log[axis=z]')
        b.fill(mid,70,75,outer,70,75,stone)
        b.fill(mid,71,75,outer,74,75,wood)
        b.fill(mid,74,75,outer,74,75,'stripped_dark_oak_log[axis=x]')
        b.fill(mid,70,75,mid,73,78,'mangrove_planks')
        b.fill(mid,70,75,mid,73,75,column)
        b.fill(mid,70,78,mid,73,78,wood)
        for y in (70,73):
            b.fill(mid,y,76,mid,y,77,'stripped_mangrove_log[axis=z]')
        b.set(mid,70,74,'smooth_stone')
        b.fill(mid,74,74,mid,74,78,'stripped_dark_oak_log[axis=z]')
    b.fill(1972,69,75,1980,69,75,'smooth_stone')
    b.fill(1972,74,75,1980,74,75,'dark_oak_log[axis=x]')
    for sign in (-1,1):
        z=75+sign*4
        face='north' if sign>0 else 'south'
        b.fill(c-3,69,z+sign,c+3,69,z+sign,'stone_brick_stairs[facing='+face+']')
        b.fill(c-7,74,z,c+7,74,z,'stripped_mangrove_log[axis=x]')
        b.fill(c-3,74,z,c+3,74,z,'cyan_terracotta')
        b.fill(c-7,75,z,c+7,75,z,'warped_planks')
        for side in (-1,1):
            # 两侧短段各留二格槛窗，中心净七格与石阶对正。
            for k in (5,6):
                u=c+k*side
                b.set(u,70,z,'smooth_stone')
                b.set(u,71,z,'mangrove_planks')
                b.set(u,72,z,'white_stained_glass_pane')
                b.set(u,73,z,'mangrove_fence')
            for k in (4,7):
                u=c+k*side
                b.set(u,70,z,'polished_diorite')
                b.fill(u,71,z,u,73,z,wood)
                b.set(u,74,z,'stripped_dark_oak_log[axis=z]')
                b.set(u,75,z,'dark_prismarine')
                b.set(u,75,z+sign,'dark_oak_stairs[half=top,facing='+face+']')
            b.set(c+4*side,69,z+sign,stone)
            b.set(c+4*side,70,z+sign,'polished_andesite_slab')
            b.set(c+4*side,74,z-sign,'stripped_dark_oak_log[axis=z]')
            b.set(c+5*side,74,z-sign,'stripped_dark_oak_log[axis=z]')
            b.set(c+5*side,73,z-sign,'lantern[hanging=true]')
            b.set(c+3*side,73,z,'dark_oak_stairs[half=top,facing='+('east' if side>0 else 'west')+']')


def _east_gate_bridge(b):
    """图71、91。长春园大东门前桥，两端放脚，护台至原水线。"""
    x,z = 5164,1486
    # 主跨 X5154..5173，水面上四格不动。贴岸的土坎与旧桥梁底间原有一格空槽。
    # 两岸差一格，依实际岸线接台，不把桥身或水路推向中线。
    for left,right,lip in ((5148,5153,5153),(5174,5180,5174)):
        b.fill(left,61,z-6,right,69,z+6,'stone_bricks')
        b.fill(lip,66,z-6,lip,66,z+6,'polished_andesite')
        b.fill(lip,69,z-6,lip,69,z+6,'smooth_stone')
        for side in (-1,1):
            r = z+6*side
            b.fill(left,68,r,right,68,r,'polished_andesite')
            b.fill(lip,65,r,lip,68,r,'polished_andesite')
            # 既有两个桥脚的刻石仍在原位。
            b.set(5149 if lip<x else 5179,66,r,'chiseled_stone_bricks')
    # 图91的中段收窄，两端外展。下承石座，三升与原路及中路踏步齐，不新增桥墩。
    for sign in (-1,1):
        face = 'east' if sign<0 else 'west'
        for j,w in enumerate((10,9,8,7,7,6)):
            u = x+sign*(22-j)
            top = 68+min(3,j)
            floor = 'stone_brick_stairs[facing='+face+']' if j in (1,2,3) else 'smooth_stone'
            for side in (-1,1):
                r,p = z+6*side,z+w*side
                b.fill(u,61,r,u,top-1,p,'stone_bricks')
                b.fill(u,top,r,u,top,p,floor)
                b.fill(u,top+1,r,u,73,p,'air')
                b.set(u,top,p,'polished_andesite')
                b.set(u,top+1,p,'andesite_wall')
                if j in (0,5):
                    b.set(u,top+1,p,'smooth_stone')
                    b.set(u,top+2,p,'smooth_stone_slab')
                if j in (1,2,3,5):
                    # 斜收部位随石座进一格，让栏板相接。
                    b.set(u+sign,top,p,'polished_andesite')
                    b.set(u+sign,top+1,p,'andesite_wall')
    # 东桥头外侧两道自然土坎。顺原坡嵌踏石接低岸，不设临水平台或码头。
    for sign in (-1,1):
        edge,outer = z+sign*10,z+sign*11
        b.land(5174,edge,5176,outer,66)
        b.land(5177,edge,5180,outer,67)
        b.land(5181,edge,5182,outer,68)
        for p,y in ((5176,67),(5180,68)):
            b.fill(p,64,edge,p,y-1,outer,'andesite')
            b.fill(p,y,edge,p,y,outer,'andesite_stairs[facing=east]')
    # 原鉴赏点沿现有低岸至南踏石。锁定原岸高，避免自动整地封住第一级。
    b.land(5173,1497,5173,1504,66)


def _east_gate_throat(b):
    """样式房图档一册图71、91。保留原七孔及其水线，收分两面券脸与四处闸肩。"""
    x,z = 5101,799
    for side in (-1,1):
        u = x+3*side
        face = 'west' if side>0 else 'east'
        # 图上的长腰与收肩只定平面。石沿、分缝和浅挑的券脸依尺度推拟。
        b.fill(u+side,71,z-9,u+side,71,z+9,
               'polished_andesite_stairs[half=top,facing='+face+']')
        for j in (-1,1):
            for d in (4,6,8):
                v = z+j*d
                # 六小口仅削去临水门楣外下角，喉部仍是原来的单孔，保持水位以上净空。
                b.set(u,67,v,'stone_brick_stairs[half=top,facing='+face+']')
                b.set(u,68,v,'chiseled_stone_bricks')
                b.set(u,69,v,'stone_bricks')
            for d in (3,5,7,9):
                v = z+j*d
                b.set(u,66,v,'smooth_stone')
                b.set(u,69,v,'polished_andesite')
                b.set(u,70,v,'smooth_stone')
            # 原两端翼墙由高向低分三层收脚，沿旧墩座止于干岸，不外占水口。
            for k,h in ((4,70),(5,69),(6,68),(7,67)):
                p = x+side*k
                v = z+j*9
                b.fill(p,66,v,p,h,v,'stone_bricks')
                b.set(p,h,v,'polished_andesite')
                b.set(p,h+1,v,'smooth_stone_slab' if k>4 else
                      'polished_andesite_stairs[half=top,facing='+face+']')
                if k<7:
                    b.fill(p,67,v+j,p,h-1,v+j,'stone_bricks')
                    b.set(p,h,v+j,'smooth_stone_slab')
            b.set(u,69,z+j*2,'smooth_stone')
            b.set(u,70,z+j,'smooth_stone')
        b.set(u,70,z,'chiseled_stone_bricks')


def _east_gate_crossing(b):
    """图91东垣两线同过水。外窄跨据平面推置，不定名，不另立闸。"""
    x = 5113
    # 取两轮廓轴距约水宽六成。跨越 Z787..807，连岸只用干地。
    # 梁底抬离七孔外侧的视线，中段不设水下支墩。两边矮沿中段放低。
    for v in range(787,808):
        b.fill(x-2,72,v,x+2,72,v,'smooth_stone')
        b.fill(x-1,72,v,x+1,72,v,'stone_bricks')
        for i in (-1,1):
            u = x+2*i
            if v in (787,792,802,807):
                b.set(u,73,v,'polished_andesite')
                b.set(u,74,v,'smooth_stone_slab')
            else:
                b.set(u,73,v,'smooth_stone_slab' if 792<v<802 else 'andesite_wall')
        d = abs(v-797)
        if d>=9:
            f = 'north' if v<797 else 'south'
            b.fill(x-2,71,v,x+2,71,v,'stone_bricks' if d==10 else
                   'stone_brick_stairs[half=top,facing='+f+']')
            # 靠闸一侧加一层承托，外侧给岸边仰望闸脸留空。
            if d==10:
                b.fill(x-2,70,v,x,70,v,'stone_brick_stairs[half=top,facing='+f+']')
    for sign in (-1,1):
        v = 786 if sign<0 else 808
        face = 'south' if sign<0 else 'north'
        for j,w in enumerate((2,2,3,3,4,4,4,1)):
            z = v+sign*j
            top = 72-min(4,max(0,j-1))
            b.fill(x-w,61,z,x+w,top-1,z,'stone_bricks')
            b.fill(x-w,top,z,x+w,top,z,'stone_brick_stairs[facing='+face+']'
                   if 1<=j<=4 else 'polished_andesite')
            b.fill(x-w,top+1,z,x+w,74,z,'air')
            if not j:
                b.fill(x-w,66,z,x+w,66,z,'polished_andesite')
                b.fill(x-w,70,z,x+w,70,z,'smooth_stone')
            if j>=6:
                continue
            for i in (-1,1):
                p = x+i*w
                b.set(p,top,z,'polished_andesite')
                b.set(p,top+1,z,'andesite_wall')
                if j in (2,4):
                    b.set(p-i,top,z,'polished_andesite')
                    b.set(p-i,top+1,z,'andesite_wall')
                if j==5:
                    b.set(p,top+1,z,'smooth_stone')
                    b.set(p,top+2,z,'smooth_stone_slab')
        # 短护脚与两侧坡岸收住，给原东侧岸路留两级侧踏。
        for i in (-1,1):
            b.land(x+3*i,v,x+4*i,v,67)
            b.fill(x+3*i,61,v,x+4*i,67,v,'stone_bricks')
            b.set(x+3*i,68,v,'smooth_stone_slab')
        z = v+6*sign
        # 只给现有干岸定坡。自动整地会把东侧上下两级的土面都抬到踏步顶。
        b.land(x+5,v,x+5,z,67)
        b.land(x+6,v,x+9,z,66)
        for j in (4,5,6):
            p = x+j
            y = 67 if j>=5 else 68
            b.fill(p,64,z,p,y-1,z,'stone_bricks')
            b.set(p,y,z,'smooth_stone' if j==5 else 'stone_brick_stairs[facing=west]')


def _zao_inlet(b):
    """图70、90。藻园门东进水口，北入园。高水闸是墙外上游另一处。"""
    x,z = 332,2500
    # 不另增孔、栅或闸楼。券脸沿原来十五格水线起拱，保留原券腹和边孔净高。
    for side in (-1,1):
        face = 'north' if side>0 else 'south'
        v = z+3*side
        for i in range(-7,8):
            u = x+i
            r = abs(i)
            h = 70 if r<=4 else 69 if r<=6 else 68
            b.set(u,h,v,'chiseled_stone_bricks' if not i else 'smooth_stone')
            if h<70:
                b.fill(u,h+1,v,u,70,v,'polished_andesite')
            b.set(u,71,v,'stone_bricks')
            b.set(u,72,v,'smooth_stone_slab')
            if r in (0,4,7):
                b.set(u,71,v,'polished_andesite')
            # 短挑上沿只在券顶外一格，墙芯和券腹之间无新挂件。
            b.set(u,71,v+side,'polished_andesite_stairs[facing='+face+',half=top]')
        for sign in (-1,1):
            u = x+8*sign
            b.fill(u,65,v,u,69,v,'smooth_stone')
            b.set(u,70,v,'chiseled_stone_bricks')
            b.set(u,71,v,'polished_andesite')
            # 两端抱岸，外摆一格收脚。只在收束口两侧已有实岸上补砌。
            for d,off,top in ((4,8,70),(5,8,69),(6,8,68),(6,9,68),(7,9,67),(8,9,67)):
                p,q = x+off*sign,z+d*side
                b.fill(p,61,q,p,top-1,q,'stone_bricks')
                b.set(p,66,q,'polished_andesite')
                b.set(p,top,q,'smooth_stone')
                b.set(p,top+1,q,'smooth_stone_slab')
            b.set(u,70,v+side,'polished_andesite')
    # 只顺北岸原有的两级土坎嵌踏石。原落脚地在 X343 Z2487，不添临水码头。
    # 保留北、西两面原土坡临水的一层矮岸，避免局部整地后落脚点下陷。
    b.land(342,2486,344,2491,66)
    b.land(341,2487,341,2490,66)
    b.land(345,2486,345,2491,67)
    b.land(342,2492,344,2494,67)
    for q,y in ((2491,67),(2494,68)):
        b.fill(342,64,q,344,y-1,q,'andesite')
        b.fill(342,y,q,344,y,q,'andesite_stairs[facing=south]')


def _zao_berth(b):
    """沿图90西院狭带复核既有坞位。船坞有记载，棚形与登岸方向仍是推拟。"""
    # 西岸石级原止于廊地下一格。两侧各接一踏，保留中央横向通往书屋的空地。
    for z,face in ((2320,'south'),(2360,'north'),(2376,'south')):
        b.fill(164,68,z,166,68,z,'smooth_stone')
        b.fill(164,69,z,166,69,z,'stone_brick_stairs[facing='+face+']')
    b.fill(164,68,2372,168,68,2375,'andesite')
    for z in (2372,2375):
        b.fill(164,68,z,168,68,z,'smooth_stone')
    # 原三登岸阶均不动。东岸再升一格接底廊，避让 Z2373 柱础。
    for z in (2371,2372,2374,2375,2376):
        b.set(182,69,z,'stone_brick_stairs[facing=east]')
    b.set(182,69,2373,'polished_andesite')
    # 直驳岸在水线上下连砌。面石收边顺原台基，两侧均不向水面出挑。
    for u,s in ((170,-1),(181,1)):
        for start,end in ((2318,2370),(2377,2393),(2399,2405)):
            b.fill(u,66,start,u,66,end,'polished_andesite')
            b.fill(u,68,start,u,68,end,'smooth_stone')
        for z in (2370,2377):
            b.fill(u,66,z,u,68,z,'smooth_stone')
            b.set(u,68,z,'polished_andesite')
        # 沿用四榀三间棚，梁下加承木，两排柱脚与纵向边木相接。
        post = u+s
        # 坞口砌石折返至头榀柱下，止于原土岸，保持北汊断面。
        b.fill(post,65,2318,post,67,2319,'stone_bricks')
        b.fill(post,66,2318,post,66,2319,'polished_andesite')
        f = 'west' if s<0 else 'east'
        for z in (2320,2327,2334,2341):
            b.fill(u,66,z,u,68,z,'polished_andesite')
            b.set(post,69,z,'smooth_stone')
            b.set(post,74,z,'stripped_dark_oak_log')
            b.set(u,74,z,'dark_oak_stairs[half=top,facing='+f+']')
            b.fill(u,75,z,u-s,75,z,'stripped_spruce_log[axis=x]')
            b.set(u-2*s,75,z,'spruce_stairs[half=top,facing='+f+']')
            for step in (-1,1):
                q = z+step
                if 2320<=q<=2341:
                    face = 'south' if step<0 else 'north'
                    b.set(post,74,q,'spruce_stairs[half=top,facing='+face+']')
        # 南端折栈的穿梁仍在 Y68，踏板下留原有的水与净高。
        for z in (2394,2398):
            b.fill(u,66,z,u,67,z,'polished_andesite')
            b.set(u,68,z,'stripped_dark_oak_log[axis=x]')
            b.set(u,69,z,'stripped_spruce_log[axis=z]')
    for x in (171,180):
        b.fill(x,69,2395,x,69,2397,'stripped_spruce_log[axis=z]')


def _zao_water_gallery(b):
    """图90及张宝成藻园复原图。东面朱框分隔浅壁，西面保留临水开口。"""
    # 旧船棚的东坡瓦越过复廊西柱进到了上层地板。仅取回侵入室内的瓦与檐头。
    for z in range(2320,2346):
        for y in range(77,80):
            old = b.get(184,y,z) or ''
            if old.startswith(('deepslate_tile','polished_deepslate','dark_oak_stairs')):
                b.set(184,y,z,'air')
        if (b.get(183,78,z) or '').startswith('deepslate_tile'):
            b.set(183,78,z,'air')
    # 顺现状的六格一间分段，不删柱，不改南侧半间与楼梯、粉墙交界。
    for i in range(14):
        z = 2319+6*i
        if i==9:
            continue
        # 上层外向一面按画中连续浅色窗面与朱色横带。白玻璃拟透光窗心。
        b.fill(191,77,z+1,191,77,z+5,'mangrove_planks')
        b.fill(191,78,z+1,191,80,z+5,'white_stained_glass')
        for j in (1,5):
            b.fill(191,78,z+j,191,80,z+j,'white_terracotta')
        b.fill(191,80,z+2,191,80,z+4,'white_terracotta')
        b.fill(192,76,z,192,76,z+5,'stripped_mangrove_log[axis=z]')
        b.fill(192,81,z+1,192,81,z+5,'dark_oak_slab[type=top]')
        if i not in (0,5,7,8,12,13):
            b.fill(191,70,z+1,191,70,z+5,'mangrove_planks')
            b.fill(191,71,z+1,191,73,z+5,'white_stained_glass')
            for j in (1,5):
                b.fill(191,71,z+j,191,73,z+j,'white_terracotta')
        # 梁下短托依柱线内收。下层楼梯上方与中楼相接的一间不添构件。
        if i not in (3,4,13):
            for x,face in ((184,'west'),(190,'east')):
                b.set(x,74,z,'mangrove_stairs[half=top,facing='+face+']')
                b.set(x,81,z,'mangrove_stairs[half=top,facing='+face+']')
    # 上层梯井外沿原先没有收口。南北保留梯首、梯尾，两旁栏杆顺高侧补齐。
    b.fill(190,77,2340,190,77,2343,'mangrove_fence')


def _zao_xijia_bridge(b):
    """藻园东池。保留旧折桥线和桥心到访点，仅在原水线内恢复桥下过水。"""
    # 图90只定东池屋、东岸及窄口关系。石栏、柱跨、桥的走向按本园旧稿。
    # 桥板曾在自动整地时把东池一段压干。按 add_water 原汊内缘退让空格，
    # 原有两排墩脚不落入水面矩形。西侧留出书屋南台和弧形矶岸。
    # 西南窄汊亦被岸脚整地抹平。按原掩码把水边绕过邻屋挑沿，
    # 两格在其东端面石下，止于原柱脚之外，不向墙、柱或房基下另开孔。
    b.water(230,2409,233,2409)
    b.water(231,2410,234,2410)
    b.water(233,2411,236,2411)
    b.water(235,2412,236,2413)
    b.water(263,2414,269,2418)
    b.water(271,2414,277,2418)
    for x in (262,270):
        b.water(x,2415,x,2417)
    b.water(260,2412,277,2412)
    b.water(259,2413,277,2413)
    b.water(258,2414,261,2414)
    b.water(256,2415,261,2415)
    b.water(255,2416,261,2418)
    b.water(249,2419,277,2420)
    # 两头实砌，桥下各对旧墩以横枋承板。盖梁止于 Y68，下留水道。
    for x0,x1 in ((249,254),(278,282)):
        b.fill(x0,65,2414,x1,68,2418,'stone_bricks')
        for z in (2414,2418):
            b.fill(x0,66,z,x1,66,z,'polished_andesite')
            b.fill(x0,68,z,x1,68,z,'smooth_stone')
    for x in (254,262,270,278):
        b.fill(x,68,2414,x,68,2418,'polished_andesite')
        for z in (2414,2418):
            b.fill(x,65,z,x,66,z,'smooth_stone')
            b.set(x,67,z,'stone_bricks')
            b.set(x,69,z,'polished_andesite')
            b.set(x,70,z,'smooth_stone')
            for dx,direction in ((-1,'east'),(1,'west')):
                if 254<x+dx<278:
                    b.set(x+dx,68,z,'polished_andesite_stairs[half=top,facing='+direction+']')
    # 向池面的端头分出檐沿和压顶，不虚开第二个券口。
    b.fill(250,68,2418,252,68,2418,'stone_bricks')
    for x in (249,253):
        b.fill(x,66,2418,x,68,2418,'polished_andesite')
    # 南岸看书屋的原视线越过桥头，正中不抬高栏板，西折一端作低槛。
    b.fill(249,70,2416,249,70,2418,'smooth_stone_slab')
    for x in (246,254):
        b.fill(x,65,2410,x,68,2413,'stone_bricks')
        b.fill(x,68,2410,x,68,2413,'polished_andesite')
    # 东岸石路与折桥相差一格。各降一踏，直行接岸，原岸廊不动。
    for z,face in ((2413,'south'),(2419,'north')):
        b.fill(284,69,z,288,69,z,'stone_brick_stairs[facing='+face+']')
    # 接南岸低矶，只用路旁旧干岸。下设窄石脚，不让地形算法外扩吞掉邻水。
    b.fill(281,64,2428,281,67,2429,'andesite')
    b.fill(281,68,2428,281,68,2429,'andesite_stairs[facing=east]')


def _zao_xijia_study(b):
    """夕佳书屋。园册记堂东池上，以旧三间格局译出浅窗朱框，室内陈设推拟。"""
    # 石基收于原台明之内，在四角旧石脚之间连续收边，不加宽岛岸。
    for x in (239,261):
        b.fill(x,65,2397,x,68,2409,'stone_bricks')
        b.fill(x,67,2397,x,67,2409,'polished_andesite')
    for z in (2397,2409):
        b.fill(239,65,z,261,68,z,'stone_bricks')
        b.fill(239,67,z,261,67,z,'polished_andesite')
        for x in (239,246,254,261):
            b.fill(x,66,z,x,68,z,'smooth_stone')
    # 东山墙外原土坎。照旧岸的折线收成石矶，外沿维持相邻低岸，
    # 不把台基地坪伸到水上。石色和叠置取意于张宝成图，非出土石样。
    b.fill(262,64,2397,262,67,2409,'stone_bricks')
    b.fill(262,68,2397,262,68,2409,'andesite')
    b.land(263,2397,263,2409,67)
    b.land(264,2400,264,2402,67)
    for x,lo,hi,body,cap in ((263,2397,2399,'andesite','tuff'),
                             (263,2400,2403,'stone','andesite'),
                             (264,2400,2402,'tuff','stone'),
                             (263,2404,2406,'andesite','tuff'),
                             (263,2407,2409,'stone','andesite')):
        b.fill(x,65,lo,x,66,hi,body)
        b.fill(x,67,lo,x,67,hi,cap)
    # 东南角顺岛缘后退两折，在临桥的小凹处留下原来的草坡。
    b.fill(262,64,2410,262,68,2410,'andesite')
    b.land(261,2411,261,2411,67)
    b.fill(261,65,2411,261,67,2411,'tuff')
    # 原三间，明间通南北。南面檐廊保持开敞，门额、托板和六盏灯均在旧位。
    for z in (2398,2406,2408):
        for x in (240,246,254,260):
            b.fill(x,71,z,x,73,z,'stripped_mangrove_log')
            b.set(x,74,z,'mangrove_planks')
    for z in (2398,2406):
        for mid in (243,257):
            for x in range(mid-2,mid+3):
                b.set(x,70,z,'polished_andesite')
                b.set(x,71,z,'mangrove_planks')
                if abs(x-mid)==2:
                    b.fill(x,72,z,x,73,z,'white_terracotta')
                else:
                    b.set(x,72,z,'white_stained_glass_pane')
                    b.set(x,73,z,'mangrove_fence')
        for x in (247,248,252,253):
            if x in (248,252):
                b.fill(x,70,z,x,73,z,'stripped_mangrove_log')
            else:
                b.set(x,70,z,'mangrove_planks')
                b.fill(x,71,z,x,72,z,'white_stained_glass_pane')
                b.set(x,73,z,'mangrove_fence')
        b.fill(249,74,z,251,74,z,'stripped_dark_oak_log[axis=x]')
        b.fill(249,69,z,251,69,z,'stripped_spruce_log[axis=x]')
    for x in (240,260):
        b.fill(x,71,2403,x,73,2403,'stripped_mangrove_log')
    # 西次间书橱原遮住山墙窗，分置于与明间交接的两段，取明而不截断过道。
    b.fill(241,70,2399,241,72,2403,'air')
    for x in (246,254):
        b.fill(x,69,2399,x,69,2405,'stripped_spruce_log[axis=z]')
        for lo,hi in ((2399,2400),(2404,2405)):
            b.fill(x,70,lo,x,70,hi,'dark_oak_planks')
            b.fill(x,73,lo,x,73,hi,'dark_oak_slab')
            if x==246:
                b.fill(x,71,lo,x,72,hi,'bookshelf')
            else:
                b.fill(x,71,lo,x,72,hi,'dark_oak_fence')
    # 西间保留原案和坐具。东窗下添一张窄案，案前空出读写与通行的余地。
    b.set(243,70,2403,'dark_oak_stairs[half=top,facing=west]')
    b.set(245,70,2403,'dark_oak_stairs[half=top,facing=east]')
    b.set(259,70,2400,'spruce_stairs[half=top,facing=north]')
    b.fill(259,70,2401,259,70,2403,'dark_oak_slab[type=top]')
    b.set(259,70,2404,'spruce_stairs[half=top,facing=south]')
    b.set(257,70,2402,'spruce_stairs[facing=west]')
    b.set(259,71,2401,'flower_pot')
    b.set(259,71,2403,'white_carpet')


def _chunhe_spans(b):
    """道光二十年两图同书高板桥。西汊木桥中段再抬一级，保留原六排桩、两头登桥处及水道。"""
    piers = (2023, 2029, 2054, 2067, 2079, 2085)
    for x in range(2022, 2087):
        d = abs(x-2054)
        y = 71 + (d <= 17)
        rise = d == 17
        towards = 'east' if x < 2054 else 'west'
        # 抬高中段用露枋和托木承板，中跨原净空不减。中段顺梁一起提级，原横枕仍压在桩排上。
        for z in (1967,1975):
            b.fill(x, 72, z, x, 73, z, 'air')
        if y>71 and x not in piers:
            for z in (1967,1969,1973,1975):
                b.set(x,69,z,'air')
        if x in piers:
            b.fill(x, 70, 1967, x, y-1, 1975, 'stripped_dark_oak_log[axis=z]')
        elif y > 71:
            for z in (1967, 1969, 1973, 1975):
                b.fill(x, 70, z, x, y-2, z, 'dark_oak_log[axis=x]')
            for xp in piers:
                if abs(x-xp)==1:
                    for z in (1968, 1974):
                        b.set(x, y-2, z, 'dark_oak_stairs[half=top,facing='+('east' if x<xp else 'west')+']')
        if x not in piers:
            b.fill(x, y-1, 1967, x, y-1, 1975, 'stripped_spruce_log[axis=z]' if d%4==0 else 'dark_oak_planks')
        if d==32 or rise:
            mat='spruce_stairs[facing='+towards+']'
        else:
            mat='spruce_planks' if d%6 else 'stripped_spruce_log[axis=z]'
        b.fill(x,y,1968,x,y,1974,mat)
        for z in (1967,1975):
            # 边枋随坡，在折点和中间露出望柱。榫头同下层横枕对位。
            b.set(x,y,z,'stripped_dark_oak_log[axis=x]')
            if d in (0,6,12,17,23,29):
                b.set(x,y+1,z,'stripped_dark_oak_log')
                b.set(x,y+2,z,'spruce_slab')
            else:
                b.set(x,y+1,z,'spruce_fence')
            if x in piers:
                b.set(x,y-1,z,'stripped_spruce_log[axis=z]')
    for x in piers:
        for z in (1968,1974):
            b.set(x,66,z,'polished_andesite')
            b.set(x,67,z,'stripped_dark_oak_log')
            b.set(x,68,z,'stripped_dark_oak_wood')
    # 北桥桥心循关口。原中心净跨不添墩，岸肩端部挑一道叠涩，石栏两端收在踏跺旁。
    for s in (-1,1):
        for d in range(8,12):
            z=1892+s*d
            face='north' if s<0 else 'south'
            mat={8:'smooth_stone_slab[type=top]',9:'stone_brick_stairs[half=top,facing='+face+']'}.get(d,'stone_bricks')
            b.fill(2153,69,z,2159,69,z,mat)
        z=1892+s*12
        b.fill(2153,69,z,2159,69,z,'stone_bricks')
        for x in (2152,2160):
            b.set(x,67,z,'polished_andesite')
            b.set(x,70,z,'chiseled_stone_bricks')
    for x in (2152,2160):
        for j in range(-17,18):
            y=68+min(3,17-abs(j))
            z=1892+j
            if abs(j)<=11:
                b.set(x,70,z,'stone_bricks' if j%5 else 'polished_andesite')
            if abs(j)==17 or j%5==0:
                b.set(x,y+1,z,'polished_andesite')
                b.set(x,y+2,z,'smooth_stone_slab')
            else:
                b.set(x,y+1,z,'stone_brick_wall')
        inside=2153 if x<2156 else 2159
        b.fill(inside,71,1879,inside,71,1905,'polished_andesite')
    for z in (1875,1879,1905,1909):
        y=68 if z in (1875,1909) else 71
        b.fill(2153,y,z,2159,y,z,'polished_andesite')

    # 《圆明园匾额略节》由样式房一册 PDF 202 页注一转引，仅证晚期城关石刻。
    # 题于度桥折北的迎面，方向、边框和层高推定。不在北面再题旧名。
    b.fill(2153,77,1930,2159,77,1930,'polished_andesite')
    b.fill(2155,77,1930,2157,77,1930,'smooth_stone')
    for x in (2154,2158):
        b.set(x,77,1931,'polished_andesite')
        b.set(x,76,1931,'polished_andesite_slab[type=top]')
    b.fill(2154,78,1931,2158,78,1931,'smooth_stone_slab')
    b.plaque(2156,77,1931,'春和鎮',facing='south',wood='birch')


def _chunhe_court(b):
    """关西折列与关东相对的房列。只作通行和装修，门扇取开启状，不定铺名和用途。"""
    from timber import _Frame
    # 北岸原登记点标高不能随软岸抬高。两步随坡走向北檐，不向水上拓台。
    b.land(2121,1902,2130,1908,67)
    b.land(2123,1902,2128,1904,66)
    for z in range(1904,1918):
        x=2124 if z<=1908 else 2125 if z<=1911 else 2127
        y=66 if z<1905 else 67 if z<1909 else 68
        mat='stone_brick_stairs[facing=south]' if z in (1905,1909) else 'andesite'
        b.fill(x-1,y,z,x+1,y,z,mat)
        if z in (1905,1909):
            b.fill(x-1,y-1,z,x+1,y-1,z,'stone_bricks')
    # 斜接处让出两列连续的踏面，避免沿台阶踏空。
    b.fill(2126,68,1911,2127,68,1911,'andesite')
    b.fill(2125,68,1912,2126,68,1912,'andesite')

    # 街口石条随墙拐进，两边檐下均可回到关前旧路。
    for x,z,X,Z in ((2126,1931,2128,1936),(2112,1933,2127,1935),
                    (2112,1933,2114,1948),(2112,1950,2113,1959),
                    (2188,1933,2190,1941),(2190,1937,2200,1939),
                    (2189,1941,2191,1944),(2169,1943,2171,1944),
                    (2178,1943,2179,1944),(2178,1956,2194,1957),
                    (2190,1956,2191,1958)):
        b.fill(x,68,z,X,68,Z,'andesite')
    # 两屋山墙相向，旧台明各探出一格，只剩一格可通。收回无柱的外沿，原地转街。
    b.fill(2094,68,1951,2112,68,1953,'andesite')
    for z,start in ((1951,2100),(1953,2102)):
        b.fill(start,69,z,2110,69,z,'air')
        b.fill(start,68,z,2110,68,z,'polished_andesite')
    b.fill(2138,68,1926,2138,68,1936,'andesite')
    b.fill(2211,68,1927,2211,68,1939,'andesite')
    b.fill(2208,68,1927,2210,68,1927,'andesite')
    b.fill(2208,68,1919,2208,68,1926,'andesite')
    # 东院两座南房之间有一道窄隙，垫阶使山口来路可以绕屋过，不必穿室。
    for x in (2178,2179):
        b.set(x,69,1945,'stone_brick_stairs[facing=south]')
        b.set(x,69,1955,'stone_brick_stairs[facing=north]')
    b.fill(2179,69,1946,2179,69,1954,'polished_andesite')
    for x,z,X,Z in ((2105,1925,2105,1932),(2106,1924,2116,1924),
                    (2173,1925,2173,1933),(2174,1933,2181,1933)):
        b.fill(x,69,z,X,69,Z,'polished_andesite')
    for x,z in ((2105,1924),(2173,1933),(2181,1933)):
        b.fill(x,69,z,x,72,z,'stone_bricks')
        b.set(x,73,z,'polished_deepslate')
    # 西端小屋原转墙的瓦边伸到了室内，将压在门洞上的瓦和室内的残脊收回。
    b.fill(2103,73,1959,2103,73,1961,'spruce_planks')
    b.fill(2103,74,1960,2105,74,1960,'air')
    b.set(2103,74,1960,'dark_oak_log[axis=z]')
    b.fill(2104,73,1959,2105,73,1961,'air')

    def open_pair(t,d,r,high):
        # 门边企口、开到柱内侧的板扇及横带，正中仍净三格或以上。
        for s in (-1,1):
            for end in (-1,1):
                u=s*r;v=end*d
                t.f(u,70,v,u,high,v,'stripped_dark_oak_log')
                t.f(u,70,v-end,u,high-1,v-end,'spruce_planks')
                t.s(u,71,v-end,t.beam('stripped_dark_oak_log',1))
                t.s(u,high,v-end,t.beam('stripped_spruce_log',1))
    def frame(t,posts,d,top):
        for u in posts:
            t.f(u,top,-d+1,u,top,d-1,t.beam('stripped_spruce_log',1))
            for v in (-d+1,d-1):
                t.s(u,top-1,v,t.stairs('dark_oak',0 if v>0 else 2,True))
    for x,z,posts in ((2127,1924,(-9,-3,3,9)),(2189,1926,(-11,-7,-3,3,7,11))):
        t=_Frame(b,x,z,'s')
        frame(t,posts[1:-1],4,75)
        open_pair(t,4,2,73)
        for s in (-1,1):
            for u,w in zip(posts,posts[1:]):
                if u<0<w:continue
                t.f(u+1,71,4*s,w-1,71,4*s,'stripped_spruce_log[axis=x]')
                if w-u==6:
                    t.f(u+3,72,4*s,u+3,73,4*s,'stripped_dark_oak_log')
                t.f(u+1,70,5*s,w-1,70,5*s,'smooth_stone_slab[type=top]')
        # 进深处设木隔扇，次间从中线相通。不仿集市堆放物品。
        for u in (-3,3):
            for s in (-1,1):
                t.f(u,70,3*s,u,73,3*s,'stripped_spruce_log')
                t.f(u,70,2*s,u,71,2*s,'dark_oak_planks')
                t.f(u,72,2*s,u,73,2*s,'spruce_fence')
            t.f(u,74,-3,u,74,3,t.beam('stripped_dark_oak_log',1))
    for x,z,side,d,r in ((2105,1942,'e',4,2),(2106,1958,'e',3,3),(2170,1950,'n',3,2),
                         (2190,1950,'n',3,3),(2205,1938,'w',3,2),(2214,1919,'w',3,1)):
        t=_Frame(b,x,z,side)
        # 东北端短屋明间本窄，门扇不再向里挤占。
        if r>1:open_pair(t,d,r,72)
        frame(t,(-(r+1),r+1),d,74)
        if side in ('e','w'):
            t.f(-r,74,0,r,74,0,t.beam('dark_oak_log'))
            t.s(0,73,0,'lantern[hanging=true]')
            if z in (1942,1938):
                for u in (-6,6):
                    t.f(u,70,-1,u,70,1,'spruce_slab')
            elif z==1919:
                t.f(-4,70,-1,-4,70,1,'spruce_slab')


def _chunhe_returns(b):
    """关东院。样1704和样1203，北房西两格退北，东三格仍临院。转屋接缝和门窗为拟。"""
    # 原总进深八格，收回南面二格，整个西段北挪，东段的前后门不动。
    # 北边仍在原整地内。南侧退处留旧台明作檐前小步道，衔接折墙。
    ash='stone_bricks'
    post='stripped_mangrove_log'
    beam='dark_oak_log[axis=z]'
    plate='stripped_spruce_log[axis=x]'
    b.fill(2178,70,1921,2185,81,1931,'air')
    b.fill(2177,69,1919,2186,69,1920,'smooth_stone')
    b.fill(2178,69,1920,2185,69,1928,ash)
    b.fill(2179,69,1921,2185,69,1927,'spruce_planks')
    b.fill(2178,69,1929,2185,69,1929,'polished_andesite')
    b.fill(2178,69,1930,2185,69,1930,'smooth_stone')
    # 共山原隔扇两侧留三格穿行，山花补至旧脊，避免错动后露出半片椽底。
    for x in (2178,2186):
        edge=(x==2178)
        if edge:
            b.fill(x,70,1921,x,70,1927,ash)
            b.fill(x,71,1921,x,73,1927,'white_terracotta')
        else:
            b.fill(x,70,1921,x,73,1921,'white_terracotta')
            b.fill(x,70,1922,x,73,1922,'stripped_mangrove_log')
            b.fill(x,73,1923,x,73,1927,beam)
            b.fill(x,76,1923,x,76,1929,'dark_oak_planks')
            b.fill(x,77,1924,x,77,1928,'dark_oak_planks')
            b.fill(x,78,1925,x,78,1927,'spruce_planks')
            b.set(x,79,1926,beam)
            b.fill(x,71,1929,x,72,1929,'stripped_spruce_log')
        b.fill(x,74,1920,x,74,1928,beam)
        b.fill(x,75,1921,x,75,1927,'spruce_planks')
        b.fill(x,76,1923,x,76,1925,'spruce_planks')
    for x in (2178,2182,2186):
        b.fill(x,74,1920,x,74,1928,beam)
        b.fill(x,75,1922,x,75,1926,beam)
        b.set(x,76,1924,'stripped_spruce_log')
    # 两跨。朝院的一开一槛，后面留两扇。参同乐园准样的棂、边及槛窗关系。
    for z,front in ((1920,False),(1928,True)):
        s=1 if front else -1
        for x in (2178,2182,2186):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,73,z,post)
            b.set(x,74,z,'dark_prismarine')
            b.set(x,74,z+s,'dark_oak_stairs[half=top,facing='+('north' if front else 'south')+']')
        for base in (2178,2182):
            b.fill(base+1,73,z,base+3,73,z,plate)
            b.fill(base+1,74,z,base+3,74,z,'dark_oak_log[axis=x]')
            if front and base==2182:
                b.fill(2183,69,z,2185,69,z,'stripped_dark_oak_log[axis=x]')
                for u in (2183,2185):
                    b.fill(u,70,z-1,u,72,z-1,'spruce_planks')
                    b.set(u,71,z-1,'stripped_dark_oak_log[axis=z]')
                continue
            b.fill(base+1,70,z,base+3,70,z,ash)
            b.fill(base+1,71,z,base+3,71,z,'white_stained_glass_pane')
            b.fill(base+1,72,z,base+3,72,z,'mangrove_fence')
            b.fill(base+2,71,z,base+2,72,z,'stripped_spruce_log')
    # 低屋占两间，梁端齐原山。保留东三间旧脊与东围墙。
    for z in range(1919,1930):
        d=abs(z-1924)
        y=75+(5-d)//2
        face='north' if z>1924 else 'south'
        b.fill(2178,y,z,2185,y,z,'deepslate_tile_stairs[facing='+face+']' if d%2 else 'deepslate_tiles')
        if d in (2,4):
            b.fill(2178,y+1,z,2185,y+1,z,'deepslate_tile_slab')
        if d in (2,4) or not d:
            b.fill(2178,y-1,z,2185,y-1,z,'dark_oak_log[axis=x]')
        if d==0:
            b.fill(2178,y+1,z,2185,y+1,z,'polished_deepslate')
            b.set(2178,y+2,z,'polished_deepslate_slab')
        if z<=1920:
            b.set(2186,y,z,'deepslate_tiles')
    # 东侧主屋向西收山。逐列顺原瓦面收边，避免山花穿出坡瓦。
    for z in range(1921,1932):
        d=abs(z-1926)
        y=79-(d+1)//2
        if d==5:
            b.set(2186,76,z,'deepslate_tile_slab')
        else:
            b.set(2186,y,z,'deepslate_tiles')
            if d in (0,3):b.set(2186,y+1,z,'deepslate_tile_slab')
    b.fill(2179,70,1922,2179,70,1926,'spruce_slab')
    b.fill(2182,70,1921,2182,72,1921,'stripped_spruce_log')
    b.set(2182,73,1924,'lantern[hanging=true]')
    b.fill(2182,69,1932,2184,69,1932,'stone_brick_stairs[facing=north]')
    b.fill(2182,68,1933,2184,68,1937,'andesite')
    # 主屋新露的西山南段。山面取石脚、小抹灰，敞口处不添通向邻房的门。
    b.fill(2186,70,1929,2186,70,1929,ash)
    b.set(2186,73,1929,post)
    b.set(2186,74,1929,beam)


def _chunhe_two_ends(b):
    """图74与图90，西末及东北小屋各见一道短横线。作两跨，留原入口，未别定店名。"""
    post='stripped_spruce_log'
    sill='polished_andesite'
    beam='dark_oak_log[axis=x]'
    # 西南端的间线以早样为主，晚样稍糊。东北一列中央线偏北，南跨较宽。
    # 旧的东、西向进门线 Z1958、1919 及关西夹巷 Z1951..53 均仍可通。
    for west,x,z0,mid,z1 in ((True,2106,1954,1959,1962),(False,2214,1913,1918,1925)):
        opening=(1956,1958) if west else (1919,1920)
        for z in range(z0+1,z1):
            for s in (-1,1):
                eye=x+3*s
                # 旧扇周边拆空，保留后部窗下坐凳，转墙压入山脚一段照旧。
                b.fill(eye,70,z,eye,73,z,'air')
                if not(west and z>=1960 and s<0):
                    b.fill(x+2*s,70,z,x+2*s,73,z,'air')
                b.set(eye,73,z,'stripped_spruce_log[axis=z]')
                b.set(eye,74,z,'dark_oak_log[axis=z]')
                b.set(x+2*s,74,z,'air')
                b.set(x+s,74,z,'air')
                if z==mid:
                    b.set(eye,70,z,sill)
                    b.fill(eye,71,z,eye,73,z,post)
                elif opening[0]<=z<=opening[1]:
                    b.set(eye,69,z,'stripped_dark_oak_log[axis=z]')
                    b.set(eye,73,z,'stripped_dark_oak_log[axis=z]')
                else:
                    b.set(eye,70,z,'stone_bricks')
                    if (west and z==1955) or (not west and z==1921):
                        b.fill(eye,71,z,eye,72,z,'stripped_dark_oak_log')
                    else:
                        b.set(eye,71,z,'white_stained_glass_pane')
                        b.set(eye,72,z,'spruce_fence')
                # 内檐连续枋与原坡瓦之间收口。两头短屋不借他处牌额。
                e=x+s*4
                b.set(e,74,z,'spruce_slab[type=top]')
                if z==mid:
                    b.set(e,74,z,'dark_oak_stairs[half=top,facing='+('west' if s>0 else 'east')+']')
            b.set(x,74,z,'dark_oak_log[axis=z]')
        for u in (mid,z0,z1):
            b.fill(x-3,74,u,x+3,74,u,beam)
        b.fill(x-2,75,mid,x+2,75,mid,'stripped_spruce_log[axis=x]')
        b.set(x,76,mid,'dark_oak_log[axis=y]')
        # 隔扇只收两端，内留三格横向走口。不开虚构的铺面、货摊。
        for s in (-1,1):
            u=x+2*s
            b.fill(u,70,mid,u,71,mid,'dark_oak_planks')
            b.set(u,72,mid,'spruce_fence')
            b.set(u,73,mid,beam)
            door=x+5*s
            for z in range(z0+1,z1):
                if west and s<0 and z>=1960:
                    continue
                if opening[0]<=z<=opening[1]:
                    b.set(door,69,z,'stone_brick_stairs[facing='+('west' if s>0 else 'east')+']')
                elif west or z==1918:
                    b.set(door,69,z,'smooth_stone')
            for z in (opening[0]-1,opening[1]+1):
                b.set(x+4*s,69,z,sill)
                b.set(x+4*s,70,z,'polished_andesite_slab')
            b.fill(x+4*s,69,opening[0],x+4*s,69,opening[1],sill)
        # 新附梁不下探旧路线。两间均从外部可辨柱位，较窄一跨不另开门。
        b.fill(x-1,73,mid,x+1,73,mid,'stripped_spruce_log[axis=x]')
        if west:
            # 西后口与原折墙相距仅三格。沿墙向北下台，保留夹巷三列净宽。
            b.fill(2101,69,1955,2101,69,1959,'polished_andesite')
            b.set(2101,69,1960,'stone_bricks')
            b.set(2101,69,1954,'stone_brick_stairs[facing=south]')
            b.fill(x-1,70,1961,x+1,70,1961,'spruce_slab')
        else:
            b.fill(x-1,70,1915,x+1,70,1915,'spruce_slab')
        b.set(x,73,(1958 if west else 1919),'lantern[hanging=true]')


def _chunhe_lattice(b):
    """保留城关题刻与通行。小城关渊镜的上扇下板只作同园做法比照。"""
    # 关西蹬道紧贴北墙。原墙披瓦压在北侧阶上，折口处改以墙心收边。
    # 仅就现有台明补转向踏步，北墙和关楼西口不另开门。两头可分列上下。
    b.fill(2139,73,1925,2142,73,1925,'air')
    for i in range(4):
        b.set(2139+i,70+i,1924,'stone_bricks')
    b.set(2137,69,1929,'stone_brick_stairs[facing=north]')
    b.set(2137,69,1926,'stone_brick_stairs[facing=south]')
    b.set(2137,69,1925,'air')
    b.set(2137,68,1925,'polished_andesite')
    b.set(2138,68,1925,'polished_andesite')
    b.set(2151,78,1928,'stone_brick_stairs[facing=north]')
    # 六扇按一扇一格，以中缝置木。腰下为裙板，腰上透光，不移植同乐园招牌。
    for z in (1921,1927):
        for x in range(2153,2160):
            if x==2156:
                b.fill(x,79,z,x,82,z,'stripped_dark_oak_log')
            else:
                b.set(x,79,z,'mangrove_planks')
                b.set(x,80,z,'white_stained_glass_pane')
                b.set(x,81,z,'mangrove_fence')
                b.set(x,82,z,'mangrove_fence')
        b.fill(2153,83,z,2159,83,z,'stripped_dark_oak_log[axis=x]')
        for u in (2152,2160):
            b.set(u,83,z,'stripped_mangrove_log')
    # 南岗下九间取现有柱网，檐下枋在柱头断开，三处入口让出原踏步。
    axes=(2230,2236,2243,2249,2255,2263,2269,2275,2282,2288)
    for s in (-1,1):
        edge=1992+4*s
        for x in axes:
            b.set(x,70,edge,'polished_andesite')
            b.fill(x,71,edge,x,73,edge,'stripped_spruce_log')
            b.set(x,74,edge,'dark_oak_log[axis=z]')
        for k,(x,u) in enumerate(zip(axes,axes[1:])):
            doorway=(k==4 or (s>0 and k in (1,7)))
            wood='stripped_dark_oak_log[axis=x]' if doorway else 'stripped_spruce_log[axis=x]'
            b.fill(x+1,73,edge,u-1,73,edge,wood)
            b.fill(x+1,74,edge+s,u-1,74,edge+s,'spruce_log[axis=x]')
            if s==1 and not doorway:
                # 窗分立梃。临岗一侧保留上部实板，室内靠檐处设窄槛。
                for i in (x+1,u-1):
                    b.fill(i,71,edge,i,72,edge,'stripped_spruce_log')
                b.fill(x+1,70,edge-1,u-1,70,edge-1,'spruce_slab')
    # 两端回折墙压在弯岗坡脚，保留长短差，近坡处只提高实砌下脚。
    for x,z0 in ((2229,1978),(2289,1982)):
        for j in range(1,4 if x==2229 else 2):
            b.set(x,71,z0+j,'stone_bricks')
        b.set(x,72,z0,'polished_andesite')
        b.set(x,72,z0+1,'stone_bricks')


def _chunhe_south(b):
    """样1704和样1203均见南岗下长房九格。沿既有柱心落木隔断，开门及内部分组为推定。"""
    posts=(2230,2236,2243,2249,2255,2263,2269,2275,2282,2288)
    # 两侧从山墙折北。西段长，东头压在山脚即收，不将整道山岗误读成外墙。
    for x,start in ((2229,1978),(2289,1982)):
        for z in range(start,1989):
            b.set(x,68,z,'stone_bricks')
            b.fill(x,69,z,x,70,z,'stone_bricks')
            b.fill(x,71,z,x,72,z,'white_terracotta')
            b.set(x,73,z,'deepslate_tiles')
            b.set(x,74,z,'deepslate_tile_slab')
            for s in (-1,1):
                if z<1987 or (x==2229)==(s<0):
                    b.set(x+s,73,z,'deepslate_tile_stairs[facing='+('east' if s<0 else 'west')+']')
        for z in (start,1988):
            b.fill(x,70,z,x,72,z,'stone_bricks')
            b.set(x,74,z,'polished_deepslate')
    # 三处开门接檐下，仍可穿过中央一间到北面。两边门偏一格以就奇数门口。
    for bay,(x,u) in enumerate(zip(posts,posts[1:])):
        center=(x+u)//2
        for z in (1988,1996):
            front=z==1996
            if bay==4 or front and bay in (1,7):
                # 左右门枕与折进室内的板扇。保持中间净宽三格。
                if bay==7:center=2279
                for i in range(x+1,u):
                    r=abs(i-center)
                    if r<=1:
                        b.fill(i,70,z,i,72,z,'air')
                        b.set(i,69,z,'polished_andesite')
                    elif r==2:
                        b.fill(i,70,z,i,72,z,'stripped_dark_oak_log')
                        v=z-1 if front else z+1
                        b.fill(i,70,v,i,72,v,'spruce_planks')
                        b.set(i,71,v,'stripped_dark_oak_log[axis=z]')
                    else:
                        b.set(i,70,z,'stone_bricks')
                        b.fill(i,71,z,i,72,z,'spruce_planks')
                b.fill(center-2,73,z,center+2,73,z,'stripped_dark_oak_log[axis=x]')
                if front:
                    b.fill(center-2,69,1997,center+2,69,1997,'smooth_stone')
                    b.fill(center-2,69,1998,center+2,69,1998,'stone_brick_stairs[facing=north]')
                    b.fill(center-1,68,1999,center+1,68,2003,'andesite')
            else:
                # 窗下槛、竖棂和上屉。山背以小窗为主，南面开高窗。
                b.fill(x+1,70,z,u-1,70,z,'polished_andesite' if front else 'stone_bricks')
                for i in range(x+1,u):
                    if i==center:
                        b.fill(i,71,z,i,72,z,'stripped_dark_oak_log')
                    else:
                        b.set(i,71,z,'white_stained_glass_pane')
                        b.set(i,72,z,'spruce_fence' if front else 'spruce_planks')
                if front:
                    b.fill(x+1,70,z+1,u-1,70,z+1,'spruce_slab')
        # 仅在木构旧柱线上识别各间，不作九套有名目的房间。
        if x!=posts[0]:
            b.fill(x,69,1989,x,69,1995,'andesite')
            for s in (-1,1):
                z=1992+3*s
                b.set(x,73,z,'dark_oak_stairs[half=top,facing='+('south' if s>0 else 'north')+']')
    for x in (2249,2269):
        for s in (-1,1):
            b.fill(x,70,1992+2*s,x,73,1992+2*s,'stripped_spruce_log')
            b.fill(x,70,1992+3*s,x,71,1992+3*s,'spruce_planks')
            b.set(x,72,1992+3*s,'spruce_fence')
        b.fill(x,73,1990,x,73,1994,'stripped_dark_oak_log[axis=z]')
    for x in (2239,2259,2279):
        b.fill(x,74,1990,x,74,1994,'stripped_spruce_log[axis=z]')
        b.set(x,73,1992,'lantern[hanging=true]')
    for x in (2232,2286):
        b.fill(x,70,1990,x,70,1994,'spruce_slab')
        for z in (1990,1994):
            b.set(x,70,z,'dark_oak_slab')
    for x in (2245,2271):
        b.fill(x,70,1989,x+2,70,1989,'spruce_slab')


def _east_forecourt_rooms(b):
    """长春园全图准底图91。保持后墙和近水东山，各按三间墨线放柱。南房近线仅东梢明，通廊系推拟。"""
    from timber import _Frame, _roof
    # 局部坐标正向院内，南房 u 向西。两房后柱 v=-6，后墙再退一格。
    # 以楼身 54/73 校尺，后墙至廊柱分别约 13、16 格。屋面按两山和两檐中点另定。
    for z,face,cols,front in ((1450,'s',(-10,-4,3,10),6),(1522,'n',(-10,-3,3,9),9)):
        t=_Frame(b,5117,z,face)
        a,l,r,c=cols
        leaf=front-3
        # 只收去 perimeter 生成的旧屋，原后墙、腰门、院地和水线均不动。
        for u in range(-12,13):
            for v in range(-6,7):
                x,q=t.pt(u,v)
                for y in range(69,81):
                    if b.get(x,y,q):b.set(x,y,q,'air')
        # 台明仅压在旧干地内。前柱和两山落砖，东端不向引河展脚。
        t.f(a,68,-6,c,68,-6,'stone_bricks')
        t.f(a-1,68,-5,c+1,68,front+1,'stone_bricks')
        t.f(l,68,front+2,r,68,front+2,'stone_bricks')
        t.f(a,69,-6,c,69,front,'stone_bricks')
        t.f(a+1,69,-5,c-1,69,leaf-1,'smooth_stone')
        t.f(a,69,leaf+1,c,69,front,'andesite')
        t.f(a-1,69,front+1,c+1,69,front+1,'polished_andesite')
        t.f(l+1,69,front+2,r-1,69,front+2,t.stairs('stone_brick',2))
        for u in (l,r):
            t.s(u,69,front+2,t.stairs('polished_andesite',2))
        for end,side in ((a,-1),(c,1)):
            u=end+side
            t.f(u,69,-5,u,69,leaf,'polished_andesite')
            t.f(u,69,leaf+1,u,69,front-1,t.stairs('stone_brick',1 if side>0 else 3))
            t.s(u,69,front,'polished_andesite')
            t.f(end,70,-5,end,70,leaf,'stone_bricks')
            t.f(end,71,-5,end,74,leaf,'white_terracotta')
            t.f(end,71,(leaf-6)//2,end,74,(leaf-6)//2,'stripped_spruce_log')
        t.f(a,70,-6,c,70,-6,'stone_bricks')
        t.f(a,71,-6,c,74,-6,'white_terracotta')
        # 里外石础齐轴。柱间的连枋随各跨伸缩，廊不设栏。前后檐梁下做短挑。
        for u in cols:
            for v in (-6,leaf,front):
                t.s(u,70,v,'polished_andesite')
                t.f(u,71,v,u,74,v,'stripped_spruce_log')
            t.f(u,75,-6,u,75,front,t.beam('dark_oak_log',1))
            t.s(u,74,front-1,t.stairs('dark_oak',0,True))
            t.s(u,74,leaf+1,t.stairs('dark_oak',2,True))
            t.s(u,75,front+1,t.stairs('dark_oak',2,True))
        for v in (-6,leaf,front):
            t.f(a,75,v,c,75,v,t.beam('dark_oak_log'))
            for i,j in zip(cols,cols[1:]):
                t.f(i+1,74,v,j-1,74,v,t.beam('stripped_spruce_log'))
                if v==front:
                    t.s(i+1,73,v,t.stairs('dark_oak',1,True))
                    t.s(j-1,73,v,t.stairs('dark_oak',3,True))
        # 槛下压砖，木槛、纱心及上屉分置。奇数留中挺，偶数两扇于跨心合缝。
        for i,j in ((a,l),(r,c)):
            t.f(i+1,70,leaf,j-1,70,leaf,'stone_bricks')
            t.f(i+1,71,leaf,j-1,71,leaf,t.beam('stripped_spruce_log'))
            t.f(i+1,72,leaf,j-1,72,leaf,'white_stained_glass_pane')
            t.f(i+1,73,leaf,j-1,73,leaf,'dark_oak_fence')
            if (j-i)%2==0:
                t.f((i+j)//2,72,leaf,(i+j)//2,73,leaf,'stripped_dark_oak_log')
            else:
                for u in (i+2,j-2):
                    t.f(u,72,leaf,u,73,leaf,'stripped_dark_oak_log')
        # 正中开扇、后壁短隔和坐凳保留，不将两房坐实为有专名的衙署。
        for end,u,side in ((a,l,1),(c,r,-1)):
            jamb=u+side
            t.f(jamb,70,leaf,jamb,73,leaf,'stripped_dark_oak_log')
            t.f(jamb,70,leaf-2,jamb,73,leaf-1,'spruce_planks')
            for y in (70,73):
                t.f(jamb,y,leaf-2,jamb,y,leaf-1,t.beam('stripped_dark_oak_log',1))
            t.s(jamb,71,leaf+1,'dark_oak_button[face=wall,facing='+t.dirs[0]+']')
            t.f(u,70,-5,u,71,-3,'spruce_planks')
            t.f(u,72,-5,u,73,-3,'spruce_fence')
            t.f(u,70,-2,u,74,-2,'stripped_spruce_log')
            t.f(u,74,-5,u,74,leaf-1,t.beam('stripped_dark_oak_log',1))
            t.f(end+side,70,-3,end+side,70,1,'spruce_slab')
            for v in (-3,1):t.s(end+side,70,v,'dark_oak_slab')
            t.s(u,73,(leaf-3)//2,'lantern[hanging=true]')
        t.f(l+2,69,leaf,r-2,69,leaf,'polished_andesite')
        t.f(l+2,73,leaf,r-2,73,leaf,'spruce_fence')
        # 按真实梁头放正脊，后坡只搭原墙瓦口。
        du=a+(c-a)//2
        dv=-7+(front+7)//2
        roof=_Frame(b,*t.pt(du,dv),face)
        _roof(roof,76,c-a+1,front+8,1,'gable','gray','service',tuple(u-du for u in cols))


def _east_forecourt_lions(b):
    """大东门二狮。#571 页45至47。保留两座中点，六格总高含两重石座。"""
    for sign in (-1,1):
        z=1486+14*sign
        for x in range(5104,5111):
            for k in range(z-2,z+3):
                for y in range(69,77):
                    if b.get(x,y,k):b.set(x,y,k,'air')
        # 旧址照与迁置照下座均有三凹。中一格向下镂空，左右向内收，保留四角实足。
        b.fill(5105,68,z-2,5109,68,z+2,'stone_bricks')
        b.fill(5105,69,z-2,5109,69,z+2,'smooth_stone')
        for i in (-1,1):
            for j in (-1,1):
                b.set(5107+i,69,z+2*j,'polished_andesite_stairs[half=top,facing='+('north' if j>0 else 'south')+']')
                b.set(5107+2*j,69,z+i,'polished_andesite_stairs[half=top,facing='+('west' if j>0 else 'east')+']')
            b.set(5107,69,z+2*i,'smooth_stone_slab[type=top]')
            b.set(5107+2*i,69,z,'smooth_stone_slab[type=top]')
        # 上座正面宽约下座的三分之二，长向托到两爪。正侧垂角用剔地深纹处理。
        b.fill(5106,70,z-1,5109,70,z+1,'smooth_stone')
        for u in (5106,5109):b.set(u,70,z,'chiseled_stone_bricks')
        for i in (-1,1):b.set(5107,70,z+i,'chiseled_stone_bricks')
        # 短后肢、前腿和额鬣。侧视留出腿腹间隙，鬣毛与石色用深浅两灰代雕刻。
        b.fill(5106,71,z-1,5106,71,z+1,'smooth_stone')
        b.fill(5107,72,z-1,5108,73,z+1,'smooth_stone')
        for i in (-1,1):
            b.set(5106,72,z+i,'polished_andesite_stairs[facing=east]')
            b.set(5107,73,z+i,'chiseled_stone_bricks')
            b.set(5107,73,z+2*i,'stone_brick_stairs[facing='+('north' if i>0 else 'south')+']')
            b.set(5107,72,z+2*i,'polished_andesite_stairs[half=top,facing='+('north' if i>0 else 'south')+']')
            b.set(5107,74,z+i,'polished_andesite_slab')
            b.set(5108,74,z+i,'stone_brick_stairs[facing=west]')
            b.set(5109,73,z+i,'polished_blackstone_button[face=wall,facing=east]')
        b.set(5106,72,z,'smooth_stone')
        b.set(5106,73,z,'stone_brick_stairs[facing=east]')
        b.set(5107,74,z,'chiseled_stone_bricks')
        b.set(5108,74,z,'smooth_stone')
        b.set(5108,72,z,'chiseled_stone_bricks')
        # 旧址侧影可透过腹下看到对面亮处。胸前缀饰挂在胸口下，不再靠整块腹柱支承。
        b.set(5107,71,z,'air')
        b.set(5108,71,z,'stone_button[face=ceiling,facing=east]')
        b.set(5109,72,z,'smooth_stone_slab')
        b.set(5109,73,z,'polished_andesite_slab')
        # 旧照可见一爪悬高，两尊爪下不同。移置后的照片不作原南北次序依据。
        b.set(5108,71,z-sign,'smooth_stone')
        b.set(5109,71,z-sign,'smooth_stone_slab')
        b.set(5108,72,z+sign,'polished_andesite_stairs[facing=west,half=top]')
        if sign<0:
            b.set(5108,71,z+sign,'stone_brick_stairs[facing=west]')
            b.set(5109,71,z+sign,'stone_brick_slab')
        else:
            b.set(5108,71,z+sign,'chiseled_stone_bricks')
            b.set(5109,71,z+sign,'andesite_wall')


def _zao_north_landing(b):
    """藻园北汊西岸。样1196见直汊，样1203见两列屋。按现有船棚下停望点对正中跨，试作内收水阶。"""
    # 船棚中间一跨 Z2327–2334 与西廊 Z2327–2333 共有五格。水阶全退在旧岸内。
    for j in range(4):
        x,y=170-j,66+j
        b.fill(x,65,2328,x,y-1,2332,'stone_bricks')
        b.fill(x,y,2328,x,y,2332,'stone_brick_stairs[facing=west]')
        if y<68:
            b.fill(x,y+1,2328,x,68,2332,'cave_air')
    # 原柱和卸船口两侧石沿。北柱在2327，南侧廊柱和棚柱错一格，收边不挪柱。
    for z in (2327,2333):
        b.fill(167,68,z,170,68,z,'polished_andesite')
        b.set(167,69,z,'smooth_stone')
        b.set(170,67,z,'polished_andesite')
        b.fill(168,66,z,169,67,z,'stone_bricks')
    b.fill(166,69,2328,166,69,2332,'smooth_stone')
    b.set(169,68,2327,'stone_bricks')


def _zao_gallery_bearing(b):
    """藻园东复廊，按图90长屋原柱列收梁。临水檐口、斜撑、透窗和转角属推拟。"""
    # 临水一格挑沿。船棚与楼板交接止于北段，不在旧棚坡面另覆梁板。
    beam='stripped_dark_oak_log[axis=x]'
    rail='stripped_mangrove_log[axis=z]'
    b.fill(182,76,2345,182,76,2405,rail)
    for z in range(2349,2404,6):
        b.set(182,75,z,beam)
        b.set(182,74,z,'dark_oak_stairs[facing=east,half=top]')
        b.set(181,75,z,'mangrove_stairs[facing=east,half=top]')
        for j in (-1,1):
            f='south' if j<0 else 'north'
            b.set(182,75,z+j,'dark_oak_stairs[facing='+f+',half=top]')
    # 上下两层沿水一面。下层只收檐下轮廓，坐槛不堵进出，东面既有窗轴照旧。
    for z in range(2319,2403,6):
        for j in (-1,1):
            k=z+3+2*j
            f='north' if j<0 else 'south'
            b.set(183,73,k,'mangrove_stairs[facing='+f+',half=top]')
        b.fill(183,74,z+1,183,74,z+5,rail)
        if z>=2349:
            # 槛窗与明间间隔。下承横枋，上留透空。与原栏、窗分段一致。
            if z in (2355,2379,2385):
                b.fill(183,70,z+1,183,70,z+5,'dark_oak_slab')
                for j in (1,5):
                    b.set(183,70,z+j,'mangrove_stairs[facing=west]')
            if z in (2361,2379,2397):
                b.fill(183,81,z+1,183,81,z+5,rail)
                b.fill(183,80,z+1,183,80,z+5,'dark_oak_fence')
                for j in (1,5):
                    b.set(183,80,z+j,'stripped_mangrove_log')
                    b.set(183,79,z+j,'mangrove_stairs[facing='+('north' if j==1 else 'south')+',half=top]')
            else:
                b.fill(183,78,z+2,183,79,z+4,'dark_oak_fence')
                b.fill(183,80,z+2,183,80,z+4,'stripped_spruce_log[axis=z]')
    # 北端水面从楼上可见，挡头栏上收一线。避开梯首、梯井和南楼墙体。
    b.fill(184,81,2319,190,81,2319,'stripped_mangrove_log[axis=x]')
    b.fill(184,80,2319,190,80,2319,'dark_oak_fence')
    for x,f in ((184,'west'),(190,'east')):
        b.set(x,80,2319,'stripped_dark_oak_log')
        b.set(x,79,2319,'mangrove_stairs[facing='+f+',half=top]')
    # 南头折栈保留原梁底、折角净宽与原灯。桥板两端用横板收缝。
    for x in (169,181):
        b.fill(x,69,2395,x,69,2397,'stripped_spruce_log[axis=z]')
    # 中楼接头半间的两端只在廊内加短托，留正面通道。
    for x,f in ((184,'west'),(190,'east')):
        for y in (74,81):b.set(x,y,2403,'dark_oak_stairs[facing='+f+',half=top]')


def _east_lock_returns(b):
    """图91东墙水口。闸身收腰，两端在干岸放脚，外跨和七道孔不动。"""
    for s in (-1, 1):
        face = 'south' if s < 0 else 'north'
        for j in range(3):
            z = 799 + s*(10+j)
            y = 71-j
            # 墙轴在闸南偏西一格，原墙身和脚线照留。石台压住旧翼墙背后的断缝。
            for side in (-1, 1):
                for k in range(2, 5+j):
                    x = 5101+side*k
                    if x == 5099 or (x == 5098 and z == 811):
                        continue
                    if k == 2:
                        b.fill(x,64,z,x,69,z,'stone_bricks')
                        b.set(x,70,z,'polished_andesite')
                        b.set(x,71,z,'smooth_stone' if j == 0 else 'stone_brick_slab')
                        continue
                    # 低脚从紧贴水面的墩向岸上张开。保留旧墙脚地面判定。
                    bottom = 68 if x == 5098 or (x == 5097 and z == 811) else 64
                    b.fill(x,bottom,z,x,y-1,z,'stone_bricks')
                    if k <= 4:
                        b.set(x,y,z,'polished_andesite_stairs[facing='+face+']')
                    else:
                        b.set(x,y,z,'smooth_stone_slab' if k == j+4 else 'polished_andesite')
            # 园墙略偏西。东侧原墙脚同闸石之间不留一条向上敞开的夹缝。
            if z == 811:
                b.fill(5102,68,z,5102,69,z,'stone_bricks')
            b.set(5102,70,z,'polished_andesite')
            b.set(5102,71,z,'smooth_stone' if j == 0 else 'stone_brick_slab')
            # 闸西南墙身折回。用侧向踏石接高一格的原墙脚。
            if z == 811:
                b.set(5097,69,z,'polished_andesite')
                b.set(5096,69,z,'polished_andesite_stairs[facing=east]')


def _east_channel_toe(b):
    """东侧窄跨北脚与内闸之间，顺现有引渠干地折接。南脚已有石护岸。"""
    # 新台肩会把两处干地围成落差一格的浅坑。顺接原岸高，不在水面上铺台。
    b.land(5106,783,5108,785,68)
    b.land(5105,813,5107,814,68)
    # 北岸在此错开两格。图91可据两跨间岸线相接，石作、衬砌深度和梁托为模型取舍。
    for x,z in ((5108,787),(5108,788),(5109,788),(5109,787),(5110,787),(5111,787)):
        b.fill(x,64,z,x,67,z,'stone_bricks')
        b.set(x,66,z,'polished_andesite')
        if x != 5111:
            b.set(x,68,z,'smooth_stone_slab')
    # 原梁托下唯一干脚为土，托底空一格。只在本格做实，东邻 X5112 已是水面。
    b.set(5111,68,787,'stone_bricks')
    b.set(5111,69,787,'smooth_stone')


def _east_bridge_wings(b):
    """图91门桥。两端至岸的放脚沿两折线渐收，不伸墩入河。"""
    widths = (10,10,10,9,9,8,8,8,7,7,6,6)
    for side in (-1,1):
        face = 'east' if side < 0 else 'west'
        for j,w in enumerate(widths):
            x = 5164+side*(22-j)
            top = 68+min(3,j)
            stair = 1 <= j <= 3
            surface = 'stone_brick_stairs[facing='+face+']' if stair else 'smooth_stone'
            for s in (-1,1):
                # 窄腰下仍是原来整幅水面。Y69 以上只退去两头原先过早折入的栏石。
                for k in range(6,w+1):
                    z = 1486+s*k
                    if k > 6:
                        b.fill(x,64,z,x,top-1,z,'stone_bricks')
                        if top > 69:
                            b.set(x,69,z,'polished_andesite')
                    b.set(x,top,z,surface)
                    b.fill(x,top+1,z,x,73,z,'air')
                # 折角处两段栏石共用一角，收分的台基与压边同线。
                r = widths[j+1] if j+1<len(widths) else w
                for k in range(r,w+1):
                    z = 1486+s*k
                    b.set(x,top,z,'polished_andesite')
                    if j in (0,4,8) and k == w:
                        b.set(x,top+1,z,'smooth_stone')
                        b.set(x,top+2,z,'smooth_stone_slab')
                    elif stair:
                        b.set(x,top+1,z,'polished_andesite_stairs[facing='+face+']')
                    else:
                        b.set(x,top+1,z,'andesite_wall')
        # 两岸原路宽度不同。路缘顺接至桥脚，不改门楼中路、狮座或东侧低岸的踏步。
        for j in range(1,4):
            x = 5164+side*(22+j)
            for s in (-1,1):
                for k in range(7 if side>0 else 8,11-j):
                    z = 1486+s*k
                    b.fill(x,66,z,x,67,z,'stone_bricks')
                    b.set(x,68,z,'stone_bricks' if k == 10-j else 'polished_andesite')


def _northwest_two_rows(b):
    """样1704、样1203。西北门内北侧两列短屋，南列西端让出入院的窄口。"""
    from timber import _Frame, _roof
    # 仅撤原单列小屋。西端 X73 在 Y74 以下还搭着门院墙瓦，保留原墙头。
    b.fill(74,69,567,95,80,579,'air')
    b.fill(73,75,567,73,80,579,'air')
    b.land(72,550,95,561,68)
    # 面阔按柱间分别转译。后排西端窄格只用短隔标出，不指为独立值房。
    for rear,z,cols in ((False,573,(78,83,89,95)), (True,556,(73,76,81,86,91,95))):
        left,right = cols[0],cols[-1]
        a,c = z-4,z+4
        door = (82,85) if rear else (84,88)
        b.fill(left-1,68,a-1,right,68,c+1,'stone_bricks')
        b.fill(left,69,a,right,69,c,'stone_bricks')
        b.fill(left+1,69,a+1,right-1,69,c-1,'andesite')
        for x in (left,right):
            b.fill(x,70,a+1,x,73,c-1,'light_gray_terracotta')
            b.fill(x,70,a+1,x,70,c-1,'stone_bricks')
            b.fill(x,74,a,x,74,c,'dark_oak_log[axis=z]')
        for v,sign in ((a,-1),(c,1)):
            b.fill(left,74,v,right,74,v,'dark_oak_log[axis=x]')
            b.fill(left+1,75,v,right-1,75,v,'spruce_planks')
            b.fill(left,74,v+sign,right,74,v+sign,'stripped_spruce_log[axis=x]')
            for l,r in zip(cols,cols[1:]):
                u,w = l+1,r-1
                b.fill(u,73,v,w,73,v,'spruce_fence')
                if (u,w)==door and (v==c or not rear):
                    face = 'north' if sign>0 else 'south'
                    b.fill(u,69,v+sign,w,69,v+sign,'stone_brick_stairs[facing='+face+']')
                    continue
                b.fill(u,70,v,w,70,v,'stone_bricks')
                b.fill(u,71,v,w,72,v,'white_stained_glass_pane')
                b.fill(u,73,v,w,73,v,'stripped_spruce_log[axis=x]')
                if w-u>=3:
                    b.fill((u+w)//2,71,v,(u+w)//2,72,v,'spruce_fence')
                if w-u==1:
                    b.fill(u,71,v,w,73,v,'spruce_planks')
            for x in cols:
                b.set(x,69,v,'polished_andesite')
                b.fill(x,70,v,x,73,v,'dark_oak_log')
                b.set(x,73,v+sign,'dark_oak_stairs[half=top,facing='+('north' if sign>0 else 'south')+']')
        for x in cols:
            b.fill(x,75,a,x,75,c,'dark_oak_log[axis=z]')
        # 同一院落用素灰硬山。檩下敞见横架，矮凳与灯不借用原屋内炉具来推断房屋职能。
        b.fill(left+1,75,z,right-1,75,z,'stripped_spruce_log[axis=x]')
        for x in cols[1:-1]:
            b.set(x,76,z,'dark_oak_log')
        for x in (cols[-2],cols[1] if not rear else cols[2]):
            b.set(x,74,z,'lantern[hanging=true]')
        mid=(left+right)//2
        _roof(_Frame(b,mid,z,'s'),76,right-left+1,9,1,'gable','gray','service',[x-mid for x in cols])
        for x in (left+1,right-1):
            b.fill(x,70,z-1,x,70,z+1,'spruce_slab')
        if rear:
            b.fill(76,70,a+1,76,73,a+2,'stripped_dark_oak_log')
            b.fill(76,70,c-2,76,73,c-1,'stripped_dark_oak_log')
            b.fill(76,73,z-1,76,73,z+1,'dark_oak_log[axis=z]')
    # 图中两排之间留白。屋西窄道沿西墙脚入院，前屋明间亦可直穿。
    for x,lo,hi in ((72,560,575),(95,561,568)):
        b.fill(x,68,lo,x,69,hi,'stone_bricks')
        b.fill(x,70,lo,x,72,hi,'white_terracotta')
        b.fill(x,73,lo,x,73,hi,'deepslate_tiles')
        b.fill(x,74,lo,x,74,hi,'deepslate_tile_slab')
    b.fill(73,68,562,75,68,579,'stone_bricks')
    b.fill(76,68,563,85,68,565,'stone_bricks')
    b.fill(82,68,561,85,68,566,'polished_andesite')
    b.fill(84,68,566,88,68,568,'polished_andesite')
    b.fill(84,68,578,88,68,580,'polished_andesite')

def _northwest_water_bridge(b):
    """图71、73的西北门桥。按两岸干脚放宽，不改桥心水层和门屋中线。"""
    widths=(7,7,6,5,4)
    for side in (-1,1):
        face='east' if side<0 else 'west'
        toe=12+6*side
        # 在两枚原角石之间补成一段实台，止于 X6、18。桥下 X7..17 无落墩。
        b.fill(toe,64,593,toe,68,599,'stone_bricks')
        b.fill(toe,66,593,toe,66,599,'polished_andesite')
        for j,w in enumerate(widths):
            x=12+side*(10-j)
            top=68+int(j!=0)
            r=widths[min(j+1,4)]
            for s in (-1,1):
                for i in range(4,w+1):
                    z=596+s*i
                    if i>4:
                        b.fill(x,64,z,x,top-1,z,'stone_bricks')
                        b.set(x,66,z,'polished_andesite')
                    floor='stone_brick_stairs[facing='+face+']' if j==1 else 'smooth_stone'
                    b.set(x,top,z,floor)
                    b.fill(x,top+1,z,x,71,z,'air')
                    if i>=r:
                        b.set(x,top,z,'polished_andesite')
                        if j==0:
                            b.set(x,top+1,z,'smooth_stone')
                            b.set(x,top+2,z,'smooth_stone_slab')
                        else:
                            b.set(x,top+1,z,'andesite_wall')
    # 门桥东脚贴近西北门台。双侧低岸各顺原高差嵌两格踏石，避开桥翅、原门前阶。
    for s in (-1,1):
        lo,hi = sorted((596+s*18,596+s*8))
        b.land(17,lo,18,hi,66)
        b.land(19,lo,19,hi,67)
        lo,hi = sorted((596+s*18,596+s*10))
        b.land(20,lo,20,hi,67)
        for i in range(8,13):
            b.set(19,67,596+s*i,'polished_andesite')
            b.fill(17,65,596+s*i,18,66,596+s*i,'stone_bricks')
        for i in (8,9):
            z=596+s*i
            b.fill(20,65,z,20,67,z,'stone_bricks')
            b.set(20,68,z,'andesite_stairs[facing=east]')
        # 原东岸高一级的转角收向翼墙，X17 止于两处干岸，不压水面。
        for i in (6,7):
            z=596+s*i
            b.land(17,z,18,z,67)
            b.fill(17,65,z,18,67,z,'stone_bricks')
            b.fill(19,66,z,19,68,z,'stone_bricks')
        b.set(20,68,596+s*7,'polished_andesite')
        b.fill(18,65,596+s*5,18,67,596+s*5,'stone_bricks')
        for i in (5,6,7):
            z=596+s*i
            b.fill(23,67,z,25,67,z,'stone_bricks')
            b.fill(23,68,z,25,68,z,'stone_bricks' if i==7 else 'polished_andesite')
        b.fill(1,67,596+s*5,1,67,596+s*6,'stone_bricks')
        b.fill(1,68,596+s*5,1,68,596+s*6,'stone_bricks')


def _north_river_splay(b):
    """样098-3。门外官河桥脚展至旱岸，保留原二升及大北门前院。"""
    x=1976
    widths=(11,10,9,8,7,6)
    for side in (-1,1):
        face='north' if side>0 else 'south'
        for j,w in enumerate(widths):
            z=48+side*(17-j)
            y=68+min(2,j)
            r=max(6,w-1)
            for s in (-1,1):
                for i in range(6,w+1):
                    u=x+s*i
                    if i>6:
                        b.fill(u,64,z,u,y-1,z,'stone_bricks')
                        b.set(u,67,z,'polished_andesite')
                    floor='stone_brick_stairs[facing='+face+']' if j in (1,2) else 'smooth_stone'
                    b.set(u,y,z,floor)
                    b.fill(u,y+1,z,u,73,z,'air')
                    if i>=r:
                        b.set(u,y,z,'polished_andesite')
                        if j in (0,3) and i==w:
                            b.set(u,y+1,z,'smooth_stone')
                            b.set(u,y+2,z,'smooth_stone_slab')
                        elif j in (1,2):
                            b.set(u,y+1,z,'polished_andesite_stairs[facing='+face+']')
                        else:
                            b.set(u,y+1,z,'andesite_wall')
        # 桥与原门座之间余地甚短，铺地渐收至原路径，在 Z69 截止。
        for j in range(1,5):
            z=48+side*(17+j)
            for s in (-1,1):
                for i in range(7,12-j):
                    u=x+s*i
                    b.fill(u,66,z,u,67,z,'stone_bricks')
                    b.set(u,68,z,'stone_bricks' if i==11-j else 'polished_andesite')


def _rui_crossing(b):
    """样1203及长春园全图准底。两堵纵墙间有短横墙合院，西小门对东墙过沟口。"""
    # 原模型17格五间门楼跨过夹院西边的大部。收成小门，中央仍通原轴。
    # 原门院地坪和两墙位置不改。保留万花阵的过沟桥，桥心比门心偏北七格。
    b.fill(3395,69,473,3405,81,495,'air')
    for k in (-1,1):
        for d in range(6,12):
            z = 484+k*d
            b.fill(3398,69,z,3402,69,z,'stone_bricks')
            b.fill(3399,70,z,3401,70,z,'polished_andesite')
            b.fill(3399,71,z,3401,76,z,'light_gray_terracotta')
            b.fill(3399,77,z,3401,77,z,'stone_bricks')
            b.fill(3399,78,z,3401,78,z,'deepslate_tiles')
            b.set(3400,79,z,'deepslate_brick_slab')
            for x in (3398,3402):
                b.set(x,77,z,'polished_deepslate_slab[type=top]')
    gate(b,3400,69,484,w=11,d=7,facing='e',style='palace')
    # 两侧收起的板扇、门枕、窗棂只表现门的构造。无题额，一条门道。
    for d in (-1,1):
        z=484+d*2
        b.fill(3398,70,z,3401,73,z,'stripped_mangrove_log')
        for y in (70,72):
            b.fill(3398,y,z,3401,y,z,'mangrove_planks')
        b.fill(3398,74,z,3401,74,z,'dark_oak_log[axis=x]')
        b.set(3402,72,z,'polished_blackstone_button[face=wall,facing=east]')
        for x in (3397,3403):
            w=484+d*5
            b.set(x,70,w,'polished_andesite')
            b.fill(x,71,w-d,x,72,w-2*d,'stripped_spruce_log')
            b.fill(x,72,w-d,x,72,w-2*d,'spruce_fence')
            b.fill(x,73,w-d,x,73,w-2*d,'dark_oak_log[axis=z]')
    b.fill(3400,69,483,3400,69,485,'dark_oak_log[axis=z]')
    # 夹院南北短画在两图均可见，暂用小门连通夹道，保持旧走线。
    for z in (467,497):
        b.fill(3402,67,z,3423,69,z,'stone_bricks')
        b.fill(3402,70,z,3423,73,z,'light_gray_terracotta')
        b.fill(3402,74,z,3423,74,z,'deepslate_tiles')
        b.fill(3402,75,z,3423,75,z,'deepslate_brick_slab')
        for j in (-1,1):
            b.fill(3402,74,z+j,3423,74,z+j,'polished_deepslate_slab[type=top]')
        b.fill(3411,69,z,3413,72,z,'air')
        b.fill(3410,67,z-1,3414,68,z+1,'polished_andesite')
        b.fill(3411,68,z,3413,68,z,'smooth_stone')
        for s in (-1,1):
            x=3412+s*2
            b.fill(x,69,z-1,x,69,z+1,'smooth_stone')
            b.fill(x,70,z-1,x,73,z+1,'stripped_dark_oak_log')
            b.fill(x-s,72,z-1,x-s,72,z+1,'dark_oak_stairs[half=top,facing='+('east' if s==1 else 'west')+']')
        for j in (-1,0,1):
            b.fill(3409,73,z+j,3415,73,z+j,'dark_oak_log[axis=x]')
            b.fill(3408,74,z+j,3416,74,z+j,'deepslate_tiles')
        for j in (-1,1):
            face='north' if j>0 else 'south'
            b.fill(3408,74,z+2*j,3416,74,z+2*j,'deepslate_tile_stairs[facing='+face+']')
        b.fill(3408,75,z,3416,75,z,'polished_deepslate')
        b.fill(3408,76,z,3416,76,z,'polished_deepslate_slab')
        inside=z+(1 if z<484 else -1)
        b.set(3409,72,inside,'lantern[hanging=true]')
    # 东口立柱止在 X3421，东墙桥栏与桥板均由万花阵原件负责。局部转折铺方砖。
    b.fill(3406,68,482,3419,68,486,'stone_bricks')
    b.fill(3410,68,475,3421,68,479,'stone_bricks')
    b.fill(3410,68,469,3414,68,495,'polished_andesite')
    b.fill(3411,68,469,3413,68,495,'stone_bricks')
    for z in (477,484):
        b.fill(3410,68,z-1,3414,68,z+1,'smooth_stone')
    b.fill(3415,68,476,3421,68,478,'smooth_stone')
    b.fill(3406,68,483,3409,68,485,'smooth_stone')
    for z in (474,480):
        b.fill(3420,67,z,3421,69,z,'polished_andesite')
        b.fill(3421,70,z,3421,73,z,'stripped_dark_oak_log')
        b.set(3420,70,z,'smooth_stone_slab')
        b.fill(3422,73,z,3423,73,z,'dark_oak_log[axis=x]')
    b.fill(3421,73,474,3421,73,480,'dark_oak_log[axis=z]')
    b.fill(3420,74,473,3422,74,481,'deepslate_tiles')
    b.fill(3421,75,473,3422,75,481,'deepslate_brick_slab')
    b.fill(3419,74,473,3419,74,481,'deepslate_tile_stairs[facing=east]')


def _rui_side_row(b):
    """样1704、1196与1203。西门以北另有贴分墙的纵向窄座，隔道与宫内横屋相望。"""
    # 南山止于夹院北横墙，北山收在总墙转折。三格按七、六、七转译。
    # 图上无屋名、门窗或陈设。借墙为后背，西出檐，中开一口，两次间各通明间。
    # X3393 留给原有南北步道，东墙及其压顶均不凿。
    posts=(447,454,460,467)
    b.fill(3394,67,447,3397,67,467,'stone_bricks')
    b.fill(3394,68,447,3397,68,467,'polished_andesite')
    b.fill(3395,68,448,3397,68,466,'stone_bricks')
    b.fill(3394,69,447,3397,73,467,'air')
    for z in (447,467):
        b.fill(3394,69,z,3398,69,z,'polished_andesite')
        b.fill(3394,70,z,3398,74,z,'light_gray_terracotta')
    for z in posts:
        for x in (3394,3398):
            b.set(x,69,z,'smooth_stone')
            b.fill(x,70,z,x,73,z,'stripped_dark_oak_log')
        b.fill(3393,73,z,3398,73,z,'dark_oak_log[axis=x]')
        b.set(3393,72,z,'dark_oak_stairs[facing=east,half=top]')
    for z in (454,460):
        # 室内仅作短隔扇，留两格通道。未按三格各设一门。
        b.fill(3397,69,z,3397,72,z,'stripped_spruce_log')
        b.fill(3395,72,z,3396,72,z,'spruce_log[axis=x]')
    for z in (448,461):
        b.fill(3394,69,z,3394,69,z+5,'light_gray_terracotta')
        b.fill(3394,70,z,3394,70,z+5,'spruce_log[axis=z]')
        b.fill(3394,71,z,3394,72,z+5,'spruce_fence')
        for u in (z,z+5):
            b.fill(3394,70,u,3394,72,u,'stripped_spruce_log')
        b.fill(3393,72,z+1,3393,72,z+4,'spruce_slab[type=top]')
    for z in (455,459):
        b.fill(3394,69,z,3394,72,z,'stripped_spruce_log')
        b.fill(3395,69,z,3395,71,z,'spruce_planks')
        b.set(3394,69,z,'smooth_stone')
    b.fill(3394,72,456,3394,72,458,'dark_oak_log[axis=z]')
    b.fill(3394,68,456,3394,68,458,'smooth_stone')
    for x in (3394,3398):
        b.fill(x,73,446,x,73,468,'dark_oak_log[axis=z]')
    # 后檐抵旧墙，最高处仍低于墙脊。只给明间和两侧灯下留可辨照度。
    b.fill(3393,74,446,3398,74,468,'spruce_planks')
    b.fill(3392,74,446,3392,74,468,'deepslate_tile_stairs[facing=east]')
    b.fill(3393,75,446,3393,75,468,'deepslate_tile_stairs[facing=east]')
    b.fill(3394,75,446,3397,75,468,'deepslate_tiles')
    b.fill(3394,76,446,3394,76,468,'deepslate_tile_stairs[facing=east]')
    b.fill(3395,76,446,3396,76,468,'deepslate_tiles')
    b.fill(3397,76,446,3397,76,468,'deepslate_tile_stairs[facing=west]')
    b.fill(3398,75,446,3398,75,468,'deepslate_tile_stairs[facing=west]')
    b.fill(3395,77,446,3396,77,468,'polished_deepslate_slab')
    for z in (450,457,464):
        b.set(3396,73,z,'lantern[hanging=true]')
    # 水腹北肩。原低条石折一格接向东口，地形在石后突起整级。
    # 顺原干岸找平，借两段踏步消化一格落差，不动岸唇及水体、券孔和东侧导涵。
    for x in range(3411,3421):
        edge=379 if x>=3415 else 380
        b.fill(x,64,376,x,66,edge-1,'stone_bricks')
        b.fill(x,67,376,x,67,edge-1,'polished_andesite')
        b.fill(x,68,376,x,68,edge-1,'cave_air')
        if x in (3412,3413,3417,3418,3419):
            b.set(x,67,edge-1,'stone_brick_stairs[facing=north]')
    # 夹道短跨北桥台。只在五格桥宽内承台，桥西旧低岸仍留空。
    b.fill(3415,68,376,3419,68,378,'stone_bricks')
    # 堤后接北向高处。坡顶放在原有高地一段，留东侧看券位置。
    b.fill(3411,65,373,3413,67,375,'stone_bricks')
    b.fill(3411,68,373,3413,68,374,'polished_andesite')
    b.fill(3411,68,375,3413,68,375,'stone_brick_stairs[facing=north]')


def _rui_neck(b):
    """宫北一空。两墙之间有一小水腹，沟前另有短涵。岸肩与条石步脚就原高程。"""
    # 一孔四隅。收束处原末块与上一级仅角接，在干肩内侧收齐，不伸入水面。
    for d in (-1,1):
        z=388+4*d
        for t in (-1,1):
            x=3404+3*t
            b.set(x,69,z,'polished_andesite')
            b.set(x,70,z,'smooth_stone')
            b.fill(x,72,z-d,x,72,z-7*d,'polished_andesite_slab')
            # 券肩与分墙原交界留缝处，承住冠石。
            b.set(x,72,z,'chiseled_stone_bricks')
            b.set(x,73,z,'smooth_stone_slab')
            b.set(x+t,69,z,'polished_andesite')
            b.set(x+t,70,z,'smooth_stone_slab')
            x=3404+5*t
            b.set(x,68,z,'polished_andesite')
            b.set(x,69,z,'smooth_stone_slab')
            b.set(x+t,67,z+d,'polished_andesite')
            b.set(x+t,68,z+d,'smooth_stone_slab')
            # 旧翼墙最外块只与前一块对角相接。水线上退半级，接住水上折角。
            b.set(x+t,67,z,'polished_andesite_stairs[half=top,facing='+('west' if t>0 else 'east')+']')
        # 水腹的南北坡脚以原有干岸为界，水到岸的两条线略有偏斜。
        for x in range(3411,3421):
            v=(379 if x>=3415 else 380) if d<0 else 397
            b.fill(x,64,v,x,65,v,'stone_bricks')
            b.set(x,66,v,'smooth_stone' if x%4 else 'polished_andesite')
            if d<0 and 3415<=x<=3419:
                b.set(x,67,v,'andesite')
                b.set(x,68,v,'stone_bricks')
            else:
                b.fill(x,67,v,x,68,v,'cave_air')
    # 原水口站点朝南是一处整格高差。在坡顶切级，连通门西小径。
    b.fill(3392,68,403,3394,68,403,'stone_brick_stairs[facing=south]')
    b.fill(3392,68,404,3394,68,404,'polished_andesite')
    b.fill(3390,67,401,3394,67,402,'polished_andesite')
    b.fill(3390,68,401,3394,68,402,'cave_air')
    # 南侧临水坡两级引向夹道，依原高程，不沿夹道另造水渠。
    for z in range(398,407):
        y=66 if z<401 else 67 if z<405 else 68
        b.fill(3411,y,z,3414,y,z,'stone_brick_stairs[facing=south]' if z in (401,405) else 'polished_andesite')
        if y<68:
            b.fill(3411,y+1,z,3414,68,z,'cave_air')
        b.fill(3411,64,z,3414,y-1,z,'stone_bricks')


def _mingchun_outfall(b):
    """图69、第一幅铜版和旧影。五券正面与回折的临水栏，实心钟门另由西洋楼制作。"""
    # 沿用五空原墩和中线宽度。侧洞原中心仅两格高，两肩更低。
    # 水面以上两格全部实通，三格小券的肩石退半级。中孔最窄处仍留三格，轴线四格。
    # 旧展脚底为实砌，但以下六列底图仍计入湿区距离场。维持其原分布，防阶肩挤动东侧池底。
    b.water(3404,839,3405,839)
    b.water(3405,840,3407,840)
    b.water(3405,864,3405,864)
    for lo,hi in MULTI[3399,852]:
        m=(lo+hi)//2
        for off in range(lo,hi+1):
            z=852+off
            d=abs(off-m)
            middle=m==0
            level=(70 if d<3 else 69) if middle else 69
            for x in range(3396,3403):
                if not middle:
                    # 解开模板旧侧券的低位石楣。其下是已锁定的连续水源。
                    b.fill(x,67,z,x,68,z,'cave_air')
                if not middle and d:
                    b.set(x,68,z,'polished_andesite_stairs[half=top,facing='+('south' if off>m else 'north')+']')
                b.set(x,level,z,'stone_bricks')
                if x==3396:
                    b.set(x,level,z,'chiseled_stone_bricks' if not d else 'polished_andesite')
            for x in (3402,3403,3404):
                if not middle and d:
                    b.set(x,68,z,'polished_diorite_stairs[half=top,facing='+('south' if off>m else 'north')+']')
                if middle and d==3:
                    b.set(x,69,z,'polished_diorite')
                elif middle and d==2:
                    b.set(x,69,z,'polished_diorite_stairs[half=top,facing='+('south' if off>m else 'north')+']')
                b.fill(x,level,z,x,70,z,'smooth_sandstone')
                b.set(x,level,z,'chiseled_sandstone' if not d else 'polished_diorite')
    # 四个分水墩鼻只自原墩面向池上挑，水下不加桩。铜版图的前券有窄柱和拱心石。
    for off in (-12,-8,-4,4,8,12):
        z=852+off
        b.fill(3402,66,z,3402,70,z,'polished_andesite')
        if abs(off)<12:
            b.set(3403,66,z,'polished_andesite_stairs[half=top,facing=west]')
        b.fill(3403,67,z,3403,70,z,'smooth_stone')
        b.set(3404,67,z,'polished_diorite_stairs[half=top,facing=west]')
        b.fill(3404,68,z,3404,69,z,'cut_sandstone')
        b.set(3404,70,z,'chiseled_sandstone')
        b.set(3405,69,z,'polished_diorite_stairs[half=top,facing=west]')
        if abs(off)<12:
            b.set(3404,66,z,'polished_andesite_stairs[half=top,facing=west]')
            b.set(3404,67,z,'polished_andesite')
            b.set(3405,67,z,'polished_diorite_stairs[half=top,facing=west]')
            b.set(3405,68,z,'quartz_pillar')
            b.set(3405,69,z,'cut_sandstone')
    # 过水在下，石栏沿东侧桥面连续，不把背面钟门当穿堂。
    b.fill(3403,71,840,3406,71,864,'polished_diorite')
    b.fill(3403,72,840,3403,72,864,'smooth_sandstone')
    b.fill(3405,70,840,3405,70,864,'smooth_stone')
    b.fill(3406,70,840,3406,70,864,'polished_diorite_stairs[half=top,facing=west]')
    b.fill(3406,72,840,3406,72,864,'birch_fence')
    # 故宫样986页边立面可辨数个券心突石。四小券前口收窄半级，留出两格水上净高。
    for z in (842,846,858,862):
        b.set(3405,69,z,'chiseled_sandstone')
        b.set(3406,70,z,'cut_sandstone')
        for s in (-1,1):
            b.set(3405,69,z+s,'polished_diorite_stairs[half=top,facing='+('south' if s==1 else 'north')+']')
    b.set(3406,70,852,'chiseled_sandstone')
    for z in (844,848,856,860):
        b.set(3406,70,z,'polished_diorite')
    for off in (-12,-8,-4,0,4,8,12):
        z=852+off
        b.set(3406,72,z,'chiseled_sandstone')
        b.set(3406,73,z,'smooth_sandstone_slab')
    for j in (-1,1):
        # 原岸石两行。台端折回一层，随后顺墙下三步。阶宽以既有干岸为限。
        z=852+13*j
        face='north' if j>0 else 'south'
        b.fill(3403,69,z,3406,70,z,'stone_bricks')
        b.fill(3403,71,z,3406,71,z,'polished_diorite')
        b.fill(3404,69,z-j,3406,70,z-j,'stone_bricks')
        b.fill(3405,72,z+j,3406,72,z+j,'sandstone_wall')
        b.fill(3405,71,z+j,3406,71,z+j,'polished_diorite_stairs[half=top,facing='+face+']')
        b.set(3406,72,z,'sandstone_wall')
        b.set(3405,72,z+j,'cut_sandstone')
        b.set(3405,73,z+j,'smooth_sandstone_slab')
        for k in (1,2,3):
            u=z+j*k
            y=72-k
            b.fill(3403,64,u,3403,y-1,u,'stone_bricks')
            b.set(3403,y,u,'polished_diorite_stairs[facing='+face+']')
            if k<3:
                b.set(3404,y,u,'polished_diorite_stairs[facing='+face+']')
                if k==1:
                    b.set(3404,y-1,u,'polished_andesite_stairs[half=top,facing=west]')
                    b.set(3405,y-1,u,'polished_andesite_stairs[half=top,facing=west]')


def _zao_waist_step(b):
    """样1203夹道北口。门额、屋顶、券脸、原七格净道均留旧位。"""
    # 上下两处横铺把券内和夹道接在一起，条石通缝交错。门名与门扇数无从细定。
    for z in range(2487,2502):
        half=3 if 2492<=z<=2496 else 4 if 2490<=z<=2498 else 5
        for i in range(-half,half+1):
            m='polished_andesite' if abs(i)==half or z in (2487,2491,2497,2501) else 'smooth_stone'
            if 2492<=z<=2496 and abs(i)<3:
                m='stone_bricks' if z in (2492,2496) else 'andesite'
            b.set(136+i,68,z,m)
    # 门内石座与靠墙收起的板扇只是构造推拟。板在券北，留通行宽度。
    for s in (-1,1):
        x=136+4*s
        b.fill(x,69,2489,x,69,2491,'smooth_stone')
        b.set(x+s,69,2490,'polished_andesite_stairs[facing=south]')
        b.fill(x,70,2489,x,73,2491,'stripped_mangrove_log')
        for y in (70,72):
            b.fill(x,y,2489,x,y,2491,'mangrove_planks')
        b.fill(x+s,70,2491,x+s,73,2491,'polished_andesite')
        b.fill(x,70,2489,x,73,2489,'stripped_dark_oak_log')
        b.set(x,71,2488,'polished_blackstone_button[face=wall,facing=north]')
        # 南面只收券脚，不再添一道门。
        b.set(x,69,2498,'smooth_stone_slab')
        b.set(x+s,69,2498,'polished_andesite_stairs[facing=north]')


def _zao_berth_return(b):
    """西汊北端的驳脚、复廊北阶和南端接楼。两岸顺原岸收，保留全部航道和泊点。"""
    # 样043-3、样1196和样1203。由宽口收成一条直汊，东侧岸比西肩退后。
    for x,z0,z1,cap in [(168,2312,2317,68),(185,2316,2316,67),(185,2317,2317,68),(186,2314,2316,67),(186,2317,2317,68)]:
        b.fill(x,64,z0,x,cap-1,z1,'stone_bricks')
        b.fill(x,66,z0,x,66,z1,'polished_andesite')
        b.fill(x,cap,z0,x,cap,z1,'smooth_stone')
        if cap<68:b.fill(x,68,z0,x,68,z1,'cave_air')
    for x in (169,170,181,182,183,184):
        b.fill(x,64,2318,x,67,2318,'stone_bricks')
        b.set(x,66,2318,'polished_andesite')
        b.set(x,68,2318,'smooth_stone')
    # 顺原有北口踏步折到东侧土岸。旧版 Y67 到 69 两级是整方土坎。
    for z in range(2313,2318):
        y=66 if z==2313 else 67 if z<2316 else 68
        b.fill(187,64,z,189,y-1,z,'stone_bricks')
        b.fill(187,y,z,189,y,z,'stone_brick_stairs[facing=south]' if z in (2314,2316) else 'polished_andesite')
        if y<68:b.fill(187,y+1,z,189,68,z,'cave_air')
    # 转折与原岸齐平。只收干岸余土，使阶下的落脚石不被突出两格的土坎夹断。
    b.fill(188,64,2311,189,65,2312,'stone_bricks')
    b.fill(188,66,2311,189,66,2312,'smooth_stone')
    b.fill(188,67,2311,189,68,2312,'cave_air')
    b.fill(190,64,2311,190,66,2315,'stone_bricks')
    b.fill(190,67,2311,190,67,2315,'polished_andesite')
    b.fill(190,68,2311,190,68,2315,'cave_air')
    b.fill(190,64,2316,190,67,2317,'stone_bricks')
    b.fill(190,68,2316,190,68,2317,'smooth_stone')
    for x in (186,190):
        b.set(x,67,2315,'polished_andesite')
        b.set(x,68,2317,'smooth_stone')
    b.fill(185,68,2318,190,68,2318,'polished_andesite')
    for x in (186,190):
        b.set(x,69,2317,'smooth_stone_slab')
    # 止于坞棚柱顶。两头檐下做纵向托座，横梁中段不压低。两侧敞开供石阶泊船。
    for x in (169,182):
        for z,side in ((2320,1),(2341,-1)):
            f='north' if side>0 else 'south'
            b.fill(x,74,z,x,74,z+side,'stripped_dark_oak_log[axis=z]')
            b.set(x,73,z+side,'dark_oak_stairs[facing='+f+',half=top]')
            b.set(x,74,z+2*side,'spruce_stairs[facing='+f+',half=top]')
        for z in (2327,2334):
            b.set(x,70,z,'polished_andesite')
            b.set(x,71,z,'stripped_dark_oak_log')
    # 样1704、1203狭带南端横接。折栈以板缝和两道边木区分岸廊与桥心，不侵梁下。
    for x in (170,181):
        b.fill(x,69,2395,x,69,2397,'polished_andesite')
    for z in (2394,2398):
        b.fill(171,69,z,180,69,z,'stripped_dark_oak_log[axis=x]')
        for x in (172,179):
            b.set(x,70,z,'stripped_spruce_log')
            b.set(x,71,z,'spruce_slab')
    # 原上层最后一榀柱脚被通长栏覆盖。复位柱础，留 X184..186 三格接入楼中。
    for x in (183,191):
        b.set(x,77,2406,'smooth_stone')
        b.fill(x,78,2406,x,81,2406,'stripped_mangrove_log')
    for x,f in ((183,'west'),(187,'east')):
        b.set(x,77,2408,'polished_andesite')
        b.fill(x,78,2408,x,80,2408,'stripped_mangrove_log')
        b.fill(x,81,2406,x,81,2408,'dark_oak_log[axis=z]')
        b.set(x,80,2407,'dark_oak_stairs[half=top,facing=south]')
        b.set(x+(-1 if x==187 else 1),80,2408,'mangrove_stairs[half=top,facing='+f+']')
    b.fill(182,81,2408,188,81,2408,'dark_oak_log[axis=x]')
    b.set(187,77,2406,'polished_andesite')
    b.fill(187,78,2406,187,80,2406,'stripped_mangrove_log')
    b.fill(188,78,2406,190,79,2406,'dark_oak_fence')
    b.fill(188,80,2406,190,80,2406,'stripped_spruce_log[axis=x]')
    b.fill(187,81,2406,191,81,2406,'stripped_mangrove_log[axis=x]')
    # 下层只在檐下收束，不挡原上楼线和沿岸明间。
    b.fill(183,74,2406,191,74,2406,'stripped_mangrove_log[axis=x]')
    for x,f in ((184,'west'),(190,'east')):
        b.set(x,73,2406,'mangrove_stairs[facing='+f+',half=top]')
    b.set(187,73,2406,'lantern[hanging=true]')
    b.set(189,80,2403,'lantern[hanging=true]')
    b.set(189,81,2403,'dark_oak_log[axis=x]')
    _zao_dock_feet178(b)


def _zao_dock_feet178(b):
    """藻园直汊。样1203及书00005462只取两岸和收口。沿用原推拟棚与水阶，修其接合。"""
    # 头榀前两折肩，上保原压边，下以同厚砌体转折，勿以泥角相接。
    for x in (168,185):
        b.set(x,64,2318,'cobblestone')
        b.set(x,65,2318,'andesite')
        b.set(x,66,2318,'polished_andesite')
    b.set(185,67,2318,'stone_bricks')
    # 头端两砖根原与整段直岸同深。随相邻土岸退脚，保留一层埋石，不掏柱下。
    for x in (170,181):
        b.set(x,60,2318,'stone')
        b.fill(x,61,2318,x,62,2318,'dirt')
        b.set(x,63,2318,'cobblestone')
    # 北口向南收、两岸对阶各自入水。只在原满砖中做临水倒角，上托面石，不向水面占格。
    for z,xs in ((2312,(168,)),(2314,(186,)),(2316,(185,)),(2318,(170,181)),
                 (2371,(172,179)),(2376,(172,179))):
        for x in xs:
            b.set(x,64,z,'andesite')
            f='west' if x==168 else 'north' if z==2376 else 'south'
            b.set(x,65,z,'andesite_stairs[half=top,facing='+f+',waterlogged=true]')
    # 跨水棚第三道脊下短柱原在横梁南一格，与两侧承木一并归轴。二三榀接到上枋两端。
    for y,xs in ((77,(172,173,176,179,180)),(78,range(174,179))):
        for x in xs:
            b.set(x,y,2335,'air')
            b.set(x,y,2334,'stripped_mangrove_log' if x==176 else 'dark_oak_log[axis=x]')
    for z in (2327,2334):
        for x in (174,178):
            b.set(x,77,z,'dark_oak_log[axis=x]')
    # 南北山面封板下承短枋。北封板退一格，以挑木咬合头梁，不降梁底。
    for z in (2321,2341):
        b.fill(173,77,z,179,77,z,'dark_oak_log[axis=x]')
    for x in (173,176,179):
        b.set(x,76,2321,'stripped_spruce_log[axis=z]')


def _zao_back_room(b):
    """样1704、1203同见北横屋三间，临小后院。屋名沿本区西北的比定，不改题字。"""
    from timber import hall
    # 只撤旧五间构件所在的范围。既有题板与题字仍在原处。
    for x in range(129,162):
        for z in range(2302,2317):
            if z==2315 and 143<=x<=147 or z==2316 and x==145:
                b.fill(x,69,z,x,74,z,'air')
                b.fill(x,76,z,x,80,z,'air')
            else:b.fill(x,69,z,x,80,z,'air')
    # 主屋沿用南向和进深。柱轴 134、141、149、156。
    hall(b,145,69,2309,23,11,3,style='study',base=1,roof='juan_xie',h=7,overhang=2,interior=False)
    b.fill(144,75,2315,146,75,2315,'dark_oak_planks')
    # 次间收束槛窗。后檐两端设靠墙榻、文案，明间可对穿。
    for x in (134,141,149,156):
        for z in (2304,2312,2314):
            b.set(x,70,z,'polished_andesite')
        for sign in (-1,1):
            if 134<x+sign<156:
                b.set(x+sign,73,2314,'dark_oak_stairs[half=top,facing='+('west' if sign==1 else 'east')+']')
    for a in (135,150):
        for z in (2304,2312):
            b.fill(a,70,z,a+5,70,z,'spruce_planks')
            b.fill(a,71,z,a+5,73,z,'white_stained_glass_pane')
            for x in (a+2,a+3):
                b.fill(x,71,z,x,73,z,'stripped_spruce_log')
            b.fill(a,73,z,a+5,73,z,'dark_oak_fence')
    b.fill(135,70,2306,135,70,2310,'spruce_planks')
    b.fill(136,70,2306,136,70,2310,'spruce_slab')
    b.fill(135,71,2306,135,71,2310,'spruce_trapdoor[facing=east,open=true]')
    for z in (2306,2310):
        b.set(136,70,z,'spruce_stairs[facing='+('north' if z==2306 else 'south')+']')
    b.fill(151,70,2306,154,70,2306,'dark_oak_slab[type=top]')
    for x in (151,154):b.set(x,70,2306,'dark_oak_stairs[half=top,facing='+('west' if x==151 else 'east')+']')
    b.set(151,71,2306,'potted_bamboo')
    b.set(153,71,2306,'polished_blackstone_pressure_plate')
    b.set(153,70,2308,'spruce_stairs[facing=south]')
    for z in (2307,2311):
        b.fill(155,70,z,155,73,z,'stripped_dark_oak_log')
    b.fill(155,70,2308,155,72,2310,'bookshelf')
    b.fill(155,73,2308,155,73,2310,'dark_oak_slab')
    for x in (138,152):
        b.fill(x-3,75,2309,x+3,75,2309,'dark_oak_log[axis=x]')
        b.set(x,74,2309,'lantern[hanging=true]')
    # 图90北边尚有一道窄院。墙顶圆口参照张宝成复原画，缩至不侵东侧来水的位置。
    b.land(134,2296,156,2301,68)
    for x in (134,156):
        b.fill(x,64,2296,x,69,2303,'stone_bricks')
        b.fill(x,70,2296,x,73,2303,'white_terracotta')
        b.fill(x,74,2296,x,74,2303,'deepslate_tiles')
        b.fill(x,75,2296,x,75,2303,'polished_deepslate_slab')
    for x in range(134,157):
        j=abs(x-145)
        b.fill(x,64,2296,x,68,2296,'stone_bricks')
        height=77 if j<=3 else 76 if j==4 else 75 if j==5 else 74
        for y in range(69,height):
            r=j*j+(y-72)**2
            if r<=10:continue
            b.set(x,y,2296,'smooth_stone' if r<=17 else 'stone_bricks' if y==69 else 'white_terracotta')
        b.set(x,height,2296,'deepslate_tiles')
        b.set(x,height+1,2296,'polished_deepslate_slab')
    for x in (134,156):
        b.set(x,75,2296,'deepslate_tiles')
        b.set(x,76,2296,'polished_deepslate_slab')
    # 后院石路接在北檐踏跺之前。
    b.fill(143,68,2296,147,68,2301,'andesite')
    b.fill(144,68,2296,146,68,2301,'polished_andesite')
    b.fill(144,68,2295,146,68,2295,'smooth_stone')


def _zao_east_approach136(b):
    """池南东屋。晚图定屋与院界，沿原门枋、附廊开间接南院，侧阶与栏板推拟。"""
    # 南口在原两柱 X289、293 之间。踏道落在旧铺地上，石边与柱齐。
    b.fill(290,69,2444,292,69,2444,'stone_brick_stairs[facing=north]')
    for x in (289,293):
        b.set(x,69,2444,'smooth_stone_slab')

    # 东山后夹路从原石路尽头折进短枋下。北端止在附廊北开间，不续画通池的路。
    for z in range(2432,2449):
        if z in (2432,2448):
            stone='stone_bricks'
        elif z in (2433,2435,2442,2444):
            stone='polished_andesite'
        elif z==2443:
            stone='smooth_stone'
        else:
            stone='andesite'
        b.fill(295,68,z,296,68,z,stone)
    # X294 的北端已有矮墙。两侧顺原台明脚收边，保持两格通行宽度。
    b.fill(294,68,2431,294,68,2441,'stone_bricks')
    b.fill(294,69,2433,294,69,2435,'stone_brick_stairs[facing=west]')
    for z in (2432,2436):
        b.set(294,69,z,'smooth_stone_slab')
    b.fill(293,70,2438,293,70,2442,'mangrove_fence')

    # 原短枋两面出挑。用抱头梁承檐，沿墙侧收住，不向门洞加落柱。
    for z,face in ((2442,'south'),(2444,'north')):
        for x in (294,297):
            b.set(x,72,z,'dark_oak_stairs[half=top,facing='+face+']')
            b.set(x,73,z,'dark_oak_log[axis=z]')
        b.fill(295,73,z,296,73,z,'stripped_dark_oak_log[axis=x]')
        b.fill(294,74,z,297,74,z,'deepslate_tile_stairs[facing='+face+']')
    # 廊檐原半瓦在门披之上，交接的一格用实瓦托住。
    b.set(294,74,2442,'deepslate_tiles')
    # 东院墙在此由高变低。下段脊瓦误入高墙末列半砖，保留两面披瓦和下部瓦带。
    b.set(298,74,2448,'white_terracotta')


def _zao_southeast_chamber(b):
    """东南小院。样1203池南见两横屋，东头叠层仅取张宝成复原画所示的敞阁，不移旧题。"""
    from timber import _Frame, _roof
    red='stripped_mangrove_log'
    timber='dark_oak_log[axis=x]'
    tie='dark_oak_log[axis=z]'
    pale='white_terracotta'
    # 东廊斜接处原瓦面同高。留廊下通道与柱列，收回旧馆顶及两角卷瓦。
    b.fill(272,76,2430,292,81,2442,'air')
    for z in range(2430,2443):
        b.set(291,76,z,'polished_deepslate')
        b.set(292,76,z,'deepslate_tile_slab')
        b.set(290,76,z,'deepslate_tile_slab')
    # 雀替和檐枋止于东廊西排。地面保留原三间柱网及坐具。
    for x in (274,279,285,290):
        for z in (2432,2440):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,74,z,red)
        b.fill(x,75,2431,x,75,2441,tie)
        b.fill(x,76,2431,x,76,2441,tie)
    for z in (2432,2440):
        b.fill(274,75,z,290,75,z,timber)
        for x in (275,286):
            b.fill(x,70,z,x+3,70,z,'stone_bricks')
            b.fill(x,71,z,x+3,72,z,pale)
            b.fill(x+1,71,z,x+2,72,z,'white_stained_glass_pane')
            b.fill(x,73,z,x+3,73,z,'mangrove_fence')
            b.fill(x,74,z,x+3,74,z,'stripped_mangrove_log[axis=x]')
    b.fill(274,75,2431,290,75,2431,timber)
    b.fill(274,75,2441,290,75,2441,timber)
    b.fill(281,75,2441,283,75,2441,'dark_oak_planks')
    # 楼面西端接平廊，北侧三面见水景。东侧收在既有东围廊之前。
    b.fill(274,76,2431,289,76,2441,'spruce_planks')
    for z in (2431,2441):
        b.fill(274,76,z,289,76,z,'stripped_dark_oak_log[axis=x]')
        b.fill(274,77,z,289,77,z,'mangrove_fence')
    for x in (274,289):
        b.fill(x,76,2431,x,76,2441,'stripped_dark_oak_log[axis=z]')
        b.fill(x,77,2431,x,77,2441,'mangrove_fence')
    cols=(275,279,285,289)
    for x in cols:
        b.fill(x,81,2431,x,81,2441,tie)
        b.fill(x,82,2433,x,82,2439,tie)
        for z in (2432,2440):
            b.set(x,77,z,'polished_andesite')
            b.fill(x,78,z,x,81,z,red)
            b.set(x,81,z+(-1 if z<2436 else 1),'dark_prismarine')
    for z in (2432,2440):
        b.fill(275,81,z,289,81,z,timber)
        for x,u in zip(cols,cols[1:]):
            b.fill(x+1,80,z,u-1,80,z,'stripped_mangrove_log[axis=x]')
            for s,facing in ((x+1,'west'),(u-1,'east')):
                b.set(s,79,z,'mangrove_stairs[half=top,facing='+facing+']')
        # 上层以敞槛代窗墙。前后二次间仅置下板，明间对看，护栏在外一格。
        for x in (276,286):
            b.fill(x,77,z,x+2,77,z,'mangrove_planks')
            b.fill(x,78,z,x+2,78,z,'mangrove_fence')
    for x in (275,289):
        b.fill(x,77,2433,x,77,2439,'mangrove_planks')
        b.fill(x,78,2433,x,80,2439,pale)
        b.fill(x,78,2434,x,79,2436,'mangrove_fence')
        for z in (2433,2437):
            b.fill(x,78,z,x,80,z,red)
    # 依画中东端起翘屋面作小歇山，不把此上层定作第二座有名的楼。
    _roof(_Frame(b,282,2436,'s'),82,15,9,2,'xie','gray','garden',[-7,-3,3,7])
    for z in (2433,2439):
        b.fill(276,81,z,288,81,z,'stripped_spruce_log[axis=x]')
    for x in (279,285):
        b.set(x,80,2436,'lantern[hanging=true]')
    # 两扇贴山，两侧均留到廊口的走道。
    for z in (2434,2437):
        b.fill(288,77,z,288,77,z,'spruce_stairs[facing=east]')
    b.fill(288,77,2435,288,77,2436,'spruce_slab')


def _zao_terrace_link(b):
    """图90两屋南缘连线，按复原画下架朱柱、上设平廊；柱距和楼面标高取现有台基与楼层。"""
    post='stripped_mangrove_log'
    beam='dark_oak_log[axis=x]'
    tie='stripped_dark_oak_log[axis=z]'
    # 收去原纵脊和碰到两山的瓦头。接入同一标高，沿现有廊基分三空。
    b.fill(258,70,2437,273,79,2441,'air')
    for z in (2436,2442):
        b.fill(259,74,z,273,78,z,'air')
        b.fill(259,75,z,273,75,z,'dark_oak_slab[type=top]')
    for z in range(2437,2442):
        b.fill(257,69,z,274,69,z,'spruce_planks')
        b.fill(257,76,z,275,76,z,'spruce_planks')
    for z in (2437,2441):
        b.fill(258,69,z,273,69,z,'stone_bricks')
        b.fill(258,74,z,273,74,z,'stripped_mangrove_log[axis=x]')
        b.fill(257,75,z,274,75,z,beam)
        b.fill(257,76,z,275,76,z,'stripped_dark_oak_log[axis=x]')
        b.fill(258,77,z,274,77,z,'mangrove_fence')
        for x in (258,263,268,273):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,74,z,post)
            b.fill(x,75,2437,x,75,2441,tie)
            b.set(x,77,z,post)
            for u,face in ((x-1,'east'),(x+1,'west')):
                if 258<u<273:b.set(u,73,z,'dark_oak_stairs[half=top,facing='+face+']')
        for x in (259,269):
            b.fill(x,70,z,x+3,70,z,'mangrove_fence')
        b.fill(264,69,z,267,69,z,'stripped_dark_oak_log[axis=x]')
    for x in (260,265,271):
        b.fill(x,75,2437,x,75,2441,tie)
        b.set(x,74,2439,'lantern[hanging=true]')
    # 两头穿山，南北柱间以过梁承旧枋。西楼旧折梯在 Z2432..2436，仍从室内上下。
    for x in (257,274):
        for y in (70,77):
            for z in (2437,2441):
                b.set(x,y,z,'polished_andesite')
                b.fill(x,y+1,z,x,y+4,z,post)
            b.fill(x,y,2438,x,y+3,2440,'air')
            b.fill(x,y-1,2438,x,y-1,2440,'stripped_spruce_log[axis=z]')
            b.fill(x,y+4,2437,x,y+4,2441,tie)
    # 入口处留直走及转入内室两格。旧阁东山下不另开园墙。
    b.fill(258,77,2438,258,80,2440,'air')
    b.fill(275,77,2438,275,79,2439,'air')
    b.fill(275,80,2438,275,80,2439,tie)
    b.fill(275,70,2438,275,73,2439,'air')
    b.fill(274,70,2440,274,73,2440,post)
    b.fill(274,77,2440,274,80,2440,post)
    for y in (70,77):
        b.fill(257,y+3,2438,257,y+3,2440,tie)
        b.fill(274,y+3,2438,274,y+3,2439,tie)
    # 下层中空可由南庭拾级入廊，北下至沿池一侧旧地坪。
    for z,f in ((2436,'south'),(2442,'north')):
        b.fill(264,69,z,267,69,z,'stone_brick_stairs[facing='+f+']')
        for x in (263,268):b.set(x,69,z,'polished_andesite')


def _zao_loft_stair(b):
    """西楼南面斜阶参照近人复原画，逐步转到西山短台。保持堂中通路和原室内梯。"""
    beam='stripped_dark_oak_log[axis=x]'
    tie='dark_oak_log[axis=z]'
    red='stripped_mangrove_log'
    # 平台踏面一格，接南端两列楼梯，西面护栏接南边坡栏。
    for x in (239,240):
        for z in ((2446,) if x==239 else (2441,2446)):
            b.set(x,69,z,'stone_bricks')
            b.fill(x,70,z,x,75,z,red)
    b.fill(239,75,2440,240,75,2446,tie)
    b.fill(239,75,2441,241,75,2441,beam)
    b.set(239,74,2441,'dark_oak_stairs[facing=east,half=top]')
    b.fill(239,74,2446,240,74,2446,beam)
    b.fill(239,76,2440,240,76,2446,'spruce_planks')
    b.fill(239,77,2440,239,77,2446,'mangrove_fence')
    b.fill(239,77,2439,240,77,2439,'mangrove_fence')
    b.fill(239,76,2439,240,76,2439,beam)
    b.fill(240,77,2440,240,78,2443,'air')
    b.fill(241,77,2442,241,77,2443,'mangrove_fence')
    b.fill(239,77,2446,240,77,2446,'mangrove_fence')
    for x in (239,240):
        for z in (2439,2446):b.set(x,77,z,red)
    for i in range(8):
        x=241+i
        y=76-i
        b.fill(x,y,2444,x,y,2445,'spruce_stairs[facing=west]')
        if y>69:b.fill(x,y-1,2444,x,y-1,2445,tie)
        for z in (2443,2446):
            if i>=6 and z==2443:continue
            b.set(x,y,z,'stripped_dark_oak_log[axis=z]')
            b.set(x,y+1,z,'mangrove_stairs[facing=west]')
            if i in (0,3,6):
                b.set(x,69,z,'polished_andesite')
                if y>70:b.fill(x,70,z,x,y-1,z,red)
    # 临池外柱收槛，窗在坐槛之上，二层明间仍能平视北水。
    for y in (70,77):
        for x0 in (242,253):
            b.fill(x0,y,2431,x0+3,y,2431,'mangrove_planks')
            b.fill(x0,y+1,2431,x0+3,y+2,2431,'white_stained_glass_pane')
            b.fill(x0,y+3,2431,x0+3,y+3,2431,'mangrove_fence')
            for u in (x0,x0+3):
                b.fill(u,y+1,2431,u,y+2,2431,red)
        b.fill(242,y,2432,245,y,2432,'spruce_slab')
    for x in (241,246,252,257):
        b.set(x,77,2430,'stripped_mangrove_log')
        b.set(x,77,2442,'stripped_mangrove_log')
        # 北檐两盏悬灯的吊点用整木横枋，避免只挂在倒阶的半面上。
        b.set(x,81,2430,beam if x in (246,252) else 'dark_oak_stairs[facing=south,half=top]')
    b.fill(246,82,2430,252,82,2430,beam)
    b.fill(246,81,2431,252,81,2431,'stripped_mangrove_log[axis=x]')


def _zao_porch_sills(b):
    """西北横屋前檐、临水廊两间和石额底脚。作法从简，不占明间、折栈、上下船口。"""
    # 后院三间旧柱线不变。明间门扇向里贴柱收起，门内仍容五格直过。
    for x in (142,148):
        b.fill(x,70,2312,x,73,2312,'stripped_mangrove_log')
        b.fill(x,70,2311,x,70,2311,'mangrove_planks')
        b.fill(x,71,2311,x,72,2311,'mangrove_fence')
        b.fill(x,73,2311,x,73,2311,'stripped_mangrove_log[axis=z]')
    b.fill(143,73,2312,147,73,2312,'dark_oak_fence')
    for x in (135,150):
        # 次间槛内透光，外廊朱坐槛止在明间两边。
        for u in (x+2,x+3):
            b.fill(u,71,2312,u,72,2312,'stripped_mangrove_log')
        b.fill(x,73,2312,x+5,73,2312,'mangrove_fence')
        b.fill(x,70,2314,x+5,70,2314,'mangrove_slab')
        for u in (x,x+5):
            b.set(u,70,2314,'mangrove_stairs[facing='+('west' if u==x else 'east')+']')
    # 上下廊内宽不减。西面仅在两处临空柱间低槛，栈南头让出一格。
    for z in (2361,2397):
        b.fill(183,70,z+(1 if z==2361 else 2),183,70,z+5,'mangrove_fence')
        for j in (1,5):
            b.set(183,77,z+j,'mangrove_planks')
            b.set(183,78,z+j,'stripped_mangrove_log')
        b.fill(183,77,z+2,183,77,z+4,'mangrove_fence')
    _zao_stone_tablets177(b)


def _zao_stone_tablets177(b):
    """藻园东北两石额。南面约五比二，按实物照片取形。原门、次序与收券为推拟。"""
    for x in (221,263):
        # 保留 Y77 中间三石和南侧原字牌。端沿退半格，座下各出一短足。
        b.fill(x-1,76,2377,x+1,76,2377,'polished_andesite_stairs[facing=north]')
        for s in (-1,1):
            u=x+2*s
            toward='east' if s<0 else 'west'
            b.set(u,77,2377,'polished_andesite_stairs[facing='+toward+']')
            b.set(u,76,2377,'polished_andesite')
            b.set(u,75,2377,'polished_andesite_slab[type=top]')
            # 旧券肩的石带在转折处只斜接。沿三层墙厚收口，不改脚路与腰部净宽。
            for z in range(2375,2378):
                b.set(x+4*s,76,z,'smooth_stone')
                b.fill(x+5*s,71,z,x+5*s,74,z,'smooth_stone')


def _zao_west_pair(b):
    """图73、88、90西端两重门。晚图西屋轮廓宽于东屋，东门和桥头沿旧。"""
    from timber import _Frame, _hall
    # 西门撤原小门屋。保留西桥和南北侧墙，不挖动路基。
    b.fill(25,69,2500,39,84,2520,'air')
    _hall(_Frame(b,32,2510,'w'),69,21,11,3,1,'xie','gray','service',1,7,2,False,True)
    post='stripped_spruce_log'
    tie='dark_oak_log[axis=z]'
    beam='stripped_dark_oak_log[axis=x]'
    # 从门簪下直看另一道门，横木皆在通道以上。门扇贴边收，门扇形制仅示意。
    for x,r,k in ((32,5,4),(74,3,3)):
        for t in (-1,1):
            u=x+r*t
            for z in (2510-k,2510+k):
                b.set(u,70,z,'polished_andesite')
                b.fill(u,71,z,u,74,z,post)
            b.fill(u,74,2511-k,u,74,2509+k,tie)
            for w,face in ((2511-k,'north'),(2509+k,'south')):
                b.set(u,73,w,'dark_oak_stairs[half=top,facing='+face+']')
            b.fill(u+t,69,2511-k,u+t,69,2509+k,'smooth_stone')
            b.fill(u+2*t,69,2511-k,u+2*t,69,2509+k,'stone_brick_stairs[facing='+('east' if t==-1 else 'west')+']')
        # 封板不占明间，两端侧室从中道拐入，收扇贴柱。
        for side in (-1,1):
            z=2510+side*k
            b.fill(x-r,69,z,x+r,69,z,'polished_andesite')
            b.fill(x-r,74,z,x+r,74,z,beam)
            b.fill(x-r+1,70,z,x-1,73,z,'dark_oak_planks')
            b.fill(x-r+1,70,z,x-r+1,73,z,post)
            b.fill(x-1,70,z,x-1,73,z,post)
            b.fill(x-r+1,72,z,x-1,72,z,beam)
            if r==5:
                b.fill(x+3,70,z,x+4,70,z,'stone_bricks')
                b.fill(x+3,71,z,x+4,72,z,'dark_oak_fence')
                b.fill(x+3,73,z,x+4,73,z,beam)
            b.fill(x,70,z,x+2,73,z,'air')
        for u in (x-r+1,x+r-1):
            b.fill(u,75,2509,u,75,2511,tie)
            b.set(u,74,2510,'lantern[hanging=true]')
    # 外门两侧按柱分间收窗，内外框同轴。两次间不指定职役和器用。
    for x in (27,37):
        for z in (2501,2515):
            b.fill(x,70,z,x,70,z+4,'stone_bricks')
            b.fill(x,71,z,x,72,z+4,'white_stained_glass_pane')
            b.fill(x,71,z+2,x,72,z+2,post)
            b.fill(x,73,z,x,73,z+4,'dark_oak_fence')
            b.fill(x,74,z,x,74,z+4,tie)


def _zao_double_court(b):
    """样1203两门间北垣短凸与南面第二道横线。北口在墙体合拢后统一按门洞处理，不另挂门额。"""
    # 北墙从 X48 到 58 顶出三格。先砌遮蔽面与两肩压石，不指为水闸门。
    b.fill(48,68,2487,58,69,2490,'stone_bricks')
    b.fill(48,70,2487,58,70,2490,'polished_andesite')
    b.fill(48,71,2487,58,74,2490,'red_terracotta')
    for x in (48,58):
        b.fill(x,71,2487,x,74,2490,'stone_bricks')
        b.set(x,70,2487,'smooth_stone')
    b.fill(49,71,2487,57,71,2487,'stone_bricks')
    b.fill(49,72,2487,57,73,2487,'light_gray_terracotta')
    b.fill(47,75,2486,59,75,2490,'deepslate_tiles')
    b.fill(47,76,2487,59,76,2490,'deepslate_tile_slab')
    b.fill(47,75,2486,59,75,2486,'deepslate_tile_stairs[facing=south]')
    # 样1203门南两纵线仍随两门轴。西边跟外门，不再跟东偏九格的马栏。
    # 南端仍止于旧马栏北侧。保留横隔小口的推拟，不在外墙另开口。
    b.fill(41,69,2533,41,70,2546,'air')
    for x in (32,74):
        b.fill(x,69,2533,x,69,2546,'stone_bricks')
        b.fill(x,70,2533,x,72,2546,'light_gray_terracotta')
        b.fill(x-1,73,2533,x+1,73,2546,'deepslate_tile_slab')
        b.fill(x,74,2533,x,74,2546,'deepslate_tile_slab')
    b.fill(32,69,2547,74,69,2547,'stone_bricks')
    b.fill(32,70,2547,74,72,2547,'light_gray_terracotta')
    b.fill(31,73,2546,75,73,2548,'deepslate_tile_slab')
    b.fill(32,73,2547,74,73,2547,'deepslate_tiles')
    b.fill(32,74,2547,74,74,2547,'deepslate_tile_slab')
    # 两角让侧墙实瓦接足横墙，北头接高墙披檐。
    for x in (32,74):
        b.fill(x,73,2533,x,73,2546,'deepslate_tiles')
        b.set(x,74,2533,'deepslate_tiles')
    b.fill(50,69,2531,56,74,2533,'air')
    b.fill(49,68,2530,57,68,2534,'polished_andesite')
    b.fill(51,68,2531,55,68,2533,'smooth_stone')
    for x in (50,56):
        b.fill(x,69,2531,x,73,2533,'stone_bricks')
        b.fill(x,70,2532,x,73,2532,'stripped_spruce_log')
        for z in (2530,2534):b.set(x,69,z,'smooth_stone_slab')
    b.fill(50,74,2531,56,74,2533,'stone_bricks')
    b.fill(50,73,2532,56,73,2532,'dark_oak_log[axis=x]')
    for z in (2531,2533):
        b.fill(50,73,z,56,73,z,'stripped_spruce_log[axis=x]')
        for x,dr in ((51,'west'),(55,'east')):
            b.set(x,72,z,'dark_oak_stairs[facing='+dr+',half=top]')
    for z in (2530,2534):
        b.fill(49,74,z,57,74,z,'deepslate_tile_slab[type=top]')
        b.fill(49,75,z,57,75,z,'deepslate_tile_stairs[facing='+('north' if z>2532 else 'south')+']')
    b.fill(49,75,2531,57,75,2533,'deepslate_tiles')
    b.fill(49,76,2531,57,76,2533,'deepslate_tile_slab')
    b.fill(49,76,2532,57,76,2532,'polished_deepslate')


def _zao_gate_south143(b):
    """样1203与故宫书00005462横墙门南三段屋。保留早图对门及旧马棚，不移签定名。"""
    # 横券下的五格石路在两段铺头间改作土路，不挖门槛，不变脚高。
    for z in range(2515,2527):
        for x in range(134,139):
            edge=x in (134,138)
            state='andesite' if z in (2515,2526) else (
                'gravel' if (x+2*z)%5 < (2 if edge else 1) else 'coarse_dirt')
            b.set(x,68,z,state)
    # 厩界仍用旧木栏。压实两处接墙端及两南角，不把栏门另开到夹墙。
    for x,z in ((41,2548),(145,2533),(41,2575),(145,2575)):
        b.set(x,69,z,'andesite')
        b.fill(x,70,z,x,71,z,'stripped_spruce_log')
    # 门南偏西短屋北凸，另两座东西并列，隔旧栏与干岸小路。分间、开向按图格概括。
    for x,z,width,depth,bays in ((126,2549,17,5,3),(165,2547,17,7,3),(196,2550,29,7,5)):
        r=width//2+1
        hall(b,x,69,z,width,depth,bays,style='service',facing='n',base=1,
             h=6,roof='gable',tile='gray',overhang=2,interior=False)
        # 后两屋南侧仅在台基下收住一层高差。距横渠尚留自然坡，不从背门踏空。
        if x!=126:
            b.fill(x-r,68,z,x+r,68,z+4,'stone_bricks')
            b.fill(x-2,69,z+5,x+2,69,z+5,'air')
            b.fill(x-2,70,z+3,x+2,70,z+3,'stone_bricks')
            b.fill(x-2,71,z+3,x+2,72,z+3,'white_stained_glass_pane')
            b.fill(x,71,z+3,x,72,z+3,'spruce_planks')
        # 游戏夜间识路。灯置在次间脊下，不代指灯具形制。
        for u in (x-5,x+5):
            b.set(u,75,z,'lantern[hanging=true]')
    # 西屋中格向北出一短抱厦，柱落在旧马栏以东，阶脚让开通往两棚的旧路。
    b.fill(123,69,2545,129,69,2545,'andesite')
    b.fill(124,69,2544,128,69,2544,'stone_brick_stairs[facing=south]')
    for x in (123,129):
        b.set(x,70,2545,'smooth_stone')
        b.fill(x,71,2545,x,73,2545,'stripped_spruce_log')
        b.fill(x,74,2545,x,74,2547,'dark_oak_log[axis=z]')
        b.set(x,69,2544,'smooth_stone')
    b.fill(123,74,2545,129,74,2545,'dark_oak_log[axis=x]')
    for dx in range(-4,5):
        y=75+(4-abs(dx))//2
        x=126+dx
        if y>75:b.fill(x,75,2545,x,y-1,2547,'spruce_planks')
        b.fill(x,y,2544,x,y,2547,'deepslate_tiles')
        if dx%2:
            b.fill(x,y+1,2544,x,y+1,2547,'deepslate_tile_slab')
    b.fill(126,77,2544,126,77,2548,'polished_deepslate')
    b.fill(126,78,2544,126,78,2548,'polished_deepslate_slab')
    # 贴北檐折进，旧南门外仍留一条通向马栏的东西向地带。
    for z in range(2535,2544):
        lo,hi=(134,138) if z<2540 else (125,138 if z<2543 else 136)
        for x in range(lo,hi+1):
            b.set(x,68,z,'gravel' if (x+z*3)%7==0 else 'coarse_dirt')
    b.fill(124,68,2543,128,68,2543,'andesite')
    _zao_rows151(b)
    _zao_yard_edges181(b)


def _zao_rows151(b):
    """书00005462、样1203：东长排偏南。只依图定错落；开向沿前案，扇、阶、土径推拟。"""
    # 旧栏东已有南北通路。依现地由路东缘引出，逐段南折，不动原路、栏墙或临渠低地。
    for z in range(2542,2578):
        for x in (151,152):
            if x==152 and z%9 not in (0,1,2,5):
                continue
            b.set(x,68,z,'gravel' if (x+z)%11==0 else 'coarse_dirt')
            b.set(x,69,z,'air')
    for x in range(151,199):
        z=2540+max(0,min(3,x-175))
        for k in (0,1):
            b.set(x,68,z+k,'gravel' if (x+2*k)%7==0 else 'coarse_dirt')
            b.set(x,69,z+k,'air')
    for c,z in ((165,2547),(196,2550)):
        # 散水止于阶前，石脚承门柱。两步各半格，由两旁旧石阶包边。
        b.fill(c-3,68,z-6,c+3,68,z-6,'andesite')
        b.fill(c-2,68,z-5,c+2,68,z-5,'stone_bricks')
        b.fill(c-1,69,z-5,c+1,69,z-5,'stone_brick_slab[type=bottom]')
        b.fill(c-1,69,z-4,c+1,69,z-4,'smooth_stone')
        for d in (-1,1):
            b.fill(c+3*d,68,z-4,c+3*d,68,z-3,'stone_bricks')
            # 五格明间内，扇退向两侧，居中三格通行；后窗保留窗台。
            x=c+2*d
            b.fill(x,70,z-3,x,72,z-3,'stripped_spruce_log')
            b.fill(x,70,z-2,x,72,z-2,'spruce_trapdoor[open=true,facing='+('west' if d<0 else 'east')+']')
        b.fill(c-2,73,z-3,c+2,73,z-3,'stripped_spruce_log[axis=x]')
    # 两屋夹缝的旧坡低一格。只在三处干地垫散石，低处仍向南敞开，不挡渠口。
    for x,z in ((176,2552),(177,2551),(180,2555)):
        b.set(x,68,z,'andesite_slab[type=bottom]')


def _zao_yard_edges181(b):
    """样1203、书00005462的北凸小屋与门南旧圈分做。棚、槽、门扇细部按既有柱网推拟。"""
    # 西栏、南栏和东回头。低栏顺原柱线间设柱脚，横墙挑瓦下补接头，不在山脚开口。
    for x,z in ((41,2548),(145,2533)):
        b.set(x,72,z,'stripped_spruce_log[axis=z]')
    posts=[(41,z) for z in (2555,2562,2569)]
    posts.extend((145,z) for z in (2541,2549,2557,2565,2570))
    posts.extend((x,2575) for x in (49,55,60,68,73,79,84,90,95,103,108,114,122,130,138))
    for x,z in posts:
        b.set(x,69,z,'andesite')
        b.fill(x,70,z,x,71,z,'stripped_spruce_log')
    for c in (64,99):
        # 后檐沿六轴出挑，枋背实接下半瓦，后巷不增落地柱。
        b.fill(c-14,74,2571,c+14,74,2571,'spruce_slab[type=top]')
        for dx in (-15,-9,-4,4,9,15):
            x=c+dx
            b.fill(x,74,2570,x,74,2571,'dark_oak_log[axis=z]')
        # 纵槽北端立挡板，贴南边。保留原半阶、饮水桶、草束及两侧马道。
        for dx in (-14,-8,3,8,14):
            b.set(c+dx,69,2551,'spruce_trapdoor[open=true,facing=north]')
    # 北凸短屋另依小框中格，补山面悬瓦下的木板和两边挑头，不向棚栏牵接新墙。
    for x in (123,129):
        b.set(x,74,2544,'dark_oak_stairs[half=top,facing=south]')
        b.fill(x,74,2552,x,74,2553,'dark_oak_log[axis=z]')
    b.fill(124,75,2544,128,75,2544,'spruce_planks')
    b.set(126,76,2544,'spruce_planks')
    b.fill(124,74,2553,128,74,2553,'spruce_slab[type=top]')
    # 顺明间两侧枋下设短隔，中横过道不堵。南北门各向内收一对扇。
    for x,side in ((123,'east'),(129,'west')):
        for z in (2548,2550):
            b.fill(x,70,z,x,73,z,'spruce_planks')
            b.fill(x,71,z,x,72,z,'spruce_fence')
            u=x+1 if side=='east' else x-1
            b.fill(u,70,z,u,72,z,'spruce_trapdoor[open=true,facing='+side+']')
    # 只在原两面台阶下做踏实的土脚，北阶外已有散水。坡脚以南不延铺。
    for z in (2544,2553):
        b.fill(124,68,z,128,68,z,'stone_bricks')
    for x in range(124,129):
        b.set(x,68,2554,'gravel' if x in (124,127) else 'coarse_dirt')
        if x in (125,126,128):
            b.set(x,68,2555,'coarse_dirt')


def _zao_inlet_cheeks(b):
    """043-2、样1196进水闸外撇，内口短收。只展石脚，仍走十五格旧水线。"""
    # 绝不向券腹伸出栅、闸板或悬灯。东侧三列石阶仍向南上岸。
    for sign in (-1,1):
        x=332+8*sign
        slab='smooth_stone_slab'
        # 内北两侧，原收口到两列肩，立缝按进水方向平接。
        for span in (7,8):
            z=2500-span
            b.fill(x,66,z,x,67,z,'stone_bricks')
            b.set(x,67,z,'polished_andesite')
        b.fill(x,66,2491,x+sign,66,2491,'stone_bricks')
        b.fill(x,67,2491,x+sign,67,2491,'smooth_stone')
        for side in (-1,1):
            # 旧券外八格石帮留在原位，外贴一层斜收的压石。
            u=x+sign
            b.set(u,69,2500+4*side,'polished_andesite')
            b.set(u,70,2500+4*side,'smooth_stone')
            b.set(u,71,2500+4*side,slab)
            b.set(u,69,2500+5*side,'smooth_stone')
            b.set(u,70,2500+5*side,slab)
            b.set(x,70,2500+5*side,'stone_brick_stairs[facing='+('north' if side==1 else 'south')+']')
            b.set(x,69,2500+6*side,'smooth_stone_slab')
        # 南口原一格撇脚改为三格，石嘴放在干岸，水上留空。外端落入原土坡。
        for dz,offset,height in ((7,8,67),(8,8,67),(9,8,67),(9,9,67),(9,10,67),(9,11,67),(10,10,67),(10,11,67)):
            p=332+offset*sign
            b.fill(p,66,2500+dz,p,height,2500+dz,'stone_bricks')
            b.set(p,height,2500+dz,'smooth_stone')
        for dz,offset,h in ((6,10,69),(7,10,69),(7,11,68),(8,10,69),(8,11,68)):
            p=332+offset*sign
            b.fill(p,67,2500+dz,p,h,2500+dz,'stone_bricks')
            b.set(p,h,2500+dz,slab if h==69 else 'smooth_stone')
        b.set(x+sign,68,2507,'smooth_stone')
        b.set(x+sign,68,2508,'polished_andesite')
        b.set(x+3*sign,67,2510,'polished_andesite')
        # 夯土地形会顶到压石上。明挖只及贴齐干岸的最上一层，不削水下的底床。
        for dz,offset in ((-7,8),(-8,8),(-9,8),(-9,9),(7,8),(8,8),(9,8),(9,9),(9,10),(9,11),(10,10),(10,11)):
            p=332+sign*offset
            b.fill(p,64,2500+dz,p,65,2500+dz,'stone_bricks')
            b.set(p,68,2500+dz,'polished_andesite' if dz in (7,8) else 'cave_air')
        for dz in (-5,-4,4,5):
            b.set(x+sign,68,2500+dz,'stone_bricks')
        # 券缝与翼墙分段收头，券心和净空保持原值。
        for z in (2497,2503):
            for i in (2,4,6):
                p=332+i*sign
                y=70 if i<6 else 69
                b.set(p,y,z,'polished_andesite')
                b.set(p,71,z,'smooth_stone')
            b.set(x,67,z,'polished_andesite')
            b.set(x,69,z,'smooth_stone')


def _zao_inlet_west_lip113(b):
    """样1704、1196、1203南墙进水口西岸外撇。两列收脚及侧落半级依旧石帮拟。"""
    # 仅利用既有干岸压石上方的留空。西接墙外路，东端仍能下到 X324 原低唇。
    for x in (321,322,323):
        if b.get(x,67,2509)!='smooth_stone' or b.get(x,68,2509)!='cave_air':
            raise ValueError('藻园闸外西帮压石已变，请复核收脚')
        b.set(x,68,2509,'polished_andesite_stairs[facing=north]' if x<323 else 'polished_andesite_slab')


def _zao_horse_lane(b):
    """不据后出文字添房定名。只归置旧马圈两个当间的既有料槽，保留净路入檐下。"""
    for x in (64,99):
        # 将正挡北口的料槽沿东隔栏纵置，原两边各一格的行缝合成通道。
        b.fill(x-1,69,2552,x+1,69,2553,'air')
        b.fill(x+2,69,2552,x+2,69,2554,'spruce_stairs[facing=east]')
        b.set(x+2,69,2555,'water_cauldron[level=3]')
        b.set(x+2,69,2556,'hay_block')
        # 入屋原五格台阶留旧。明间通道两侧收短立木，转身后可沿檐内看隔栏。
        for side in (-1,1):
            p=x+3*side
            b.fill(p,69,2559,p,69,2560,'andesite')
            b.fill(p,70,2559,p,73,2559,'stripped_spruce_log')
            b.fill(p,74,2559,p,74,2561,'dark_oak_log[axis=z]')
        b.fill(x-3,74,2559,x+3,74,2559,'dark_oak_log[axis=x]')
        b.fill(x-2,73,2559,x+2,73,2559,'stripped_spruce_log[axis=x]')


def _north51_returns(b):
    """门外两引墙中段。样098-3明确向外突，样1203仍留短画。先做墙外收头，内侧门扇最后开启。"""
    for x,d in ((1932,-1),(2020,1)):
        p=x+d
        q=x+2*d
        # 七格旧座两端各收出两格。贴墙层十一格，外口九格，齐原檐投影，外居三列含墙线。
        b.fill(x,68,94,p,68,104,'stone_bricks')
        b.fill(q,68,95,q,68,103,'stone_bricks')
        for z,k in ((94,1),(104,-1)):
            b.fill(x,69,z,p,69,z,'stone_bricks')
            b.fill(p,70,z,p,73,z,'stone_bricks')
            b.set(p,74,z,'polished_andesite')
            b.fill(p,69,z+k,q,69,z+k,'smooth_stone')
            b.fill(p,70,z+k,q,70,z+k,'smooth_stone')
            b.fill(p,71,z+k,p,73,z+k,'stone_bricks')
            b.fill(q,71,z+k,q,73,z+k,'stripped_dark_oak_log')
            b.set(q,73,z+2*k,'dark_oak_stairs[half=top,facing='+('north' if k==1 else 'south')+']')
            b.fill(p,74,z+k,q,74,z+k,'dark_oak_log[axis=x]')
        # 旧阶嵌在两肩间，矮帽接原墙瓦，不能据此认定额名和进出功能。
        b.fill(q,74,96,q,74,102,'dark_oak_log[axis=z]')
        b.fill(p,75,94,p,75,104,'deepslate_tiles')
        b.fill(p,76,94,p,76,104,'polished_deepslate_slab')


def _north51_coping(b):
    """《鱼跃鸢飞》里高台西头的浅色斜沿接平口。东阶参西，留原有三列踏步。"""
    for d in (-1,1):
        face='east' if d<0 else 'west'
        # 读取真正的踏面位置，仅在台边作连续条石。两级之间上半格接下一条平沿。
        def top(i):
            x=1976+i*d
            return next(y for y in range(79,67,-1) if b.get(x,y,119) not in ('air',None))
        for i in range(42,25,-1):
            x=1976+i*d
            h=top(i)
            up=top(i-1)>h
            for z in (117,121):
                b.set(x,h+1,z,'polished_andesite')
                b.set(x,h+2,z,'polished_diorite_stairs[facing='+face+']' if up else 'smooth_stone_slab')
        # 上端接楼台短石，不竖孤立高墩。西、东各一处，收头和压沿同高。
        x=1976+25*d
        for z in (117,121):
            b.set(x,80,z,'smooth_stone')
            b.set(x,81,z,'smooth_stone_slab')
            b.set(x,82,z,'air')
        # 样045-1两道阶线收在同一端。旧南侧少一格石脚，西阶北端压在草块上。
        toe=1976+43*d
        for z in (117,121):
            b.set(toe,68,z,'stone_bricks')
            b.fill(toe,69,z,toe,70,z,'smooth_stone')
            b.set(toe,71,z,'smooth_stone_slab')
    # 东阶北列末端遇斜转大墙，旧墙座两块都比落脚地整高一格。
    # 阶外不拆砌体，沿原台基收为半级，接现有的南向小平台。
    b.fill(2021,69,118,2022,69,118,'stone_brick_slab')


def _wusheng53_row(b,x,z,face,cols,opened):
    """样1203小屋。按给出的柱线落地，不让偶数开间的通门切去正中实柱。"""
    from timber import _Frame, _roof
    t=_Frame(b,x,z,face)
    a,c=cols[0],cols[-1]
    # 两侧留过墙角的路。明台不越后墙，不在院墙下另开后门。
    t.f(a,68,-4,c,68,4,'stone_bricks')
    t.f(a,69,-4,c,69,4,'polished_andesite')
    t.f(a+1,69,-2,c-1,69,2,'spruce_planks')
    for end in (a,c):
        t.f(end,70,-3,end,70,3,'stone_bricks')
        t.f(end,71,-2,end,74,2,'white_terracotta')
        t.f(end,71,0,end,74,0,'stripped_spruce_log')
    t.f(a,70,-3,c,70,-3,'stone_bricks')
    t.f(a,71,-3,c,74,-3,'white_terracotta')
    for u in cols:
        for v in (-3,3):
            t.s(u,70,v,'polished_andesite')
            t.f(u,71,v,u,74,v,'stripped_spruce_log')
        t.f(u,75,-3,u,75,3,t.beam('dark_oak_log',1))
        t.s(u,74,4,t.stairs('dark_oak',2,True))
    for i,(l,r) in enumerate(zip(cols,cols[1:])):
        t.f(l+1,74,-3,r-1,74,-3,t.beam('stripped_dark_oak_log'))
        t.f(l+1,74,3,r-1,74,3,t.beam('stripped_dark_oak_log'))
        t.f(l+1,73,3,r-1,73,3,'dark_oak_fence')
        if i==opened:
            j=1 if r-l<=4 else 2
            left,right=l+j,r-j
            t.f(left,69,3,right,69,3,t.beam('dark_oak_log'))
            t.f(left-1,68,5,right+1,68,5,'stone_bricks')
            t.f(left,69,5,right,69,5,t.stairs('stone_brick',2))
            for u in (left-1,right+1):
                t.s(u,69,5,t.stairs('polished_andesite',2))
                if u not in (l,r):
                    t.f(u,70,3,u,73,3,'stripped_dark_oak_log')
                t.f(u,70,1,u,72,2,'spruce_planks')
                t.s(u,72,1,'stripped_dark_oak_log')
        else:
            t.f(l+1,70,3,r-1,70,3,'stone_bricks')
            t.f(l+1,71,3,r-1,71,3,t.beam('stripped_spruce_log'))
            t.f(l+1,72,3,r-1,72,3,'white_stained_glass_pane')
            if (r-l)%2==0:t.f((l+r)//2,72,3,(l+r)//2,73,3,'stripped_dark_oak_log')
    for v in (-3,3):t.f(a,75,v,c,75,v,t.beam('dark_oak_log'))
    # 灯只落在承梁下。低矮短隔止于后檐，室内各间仍可互通。
    for u in cols[1:-1]:
        t.f(u,70,-2,u,71,-1,'spruce_planks')
        t.f(u,72,-2,u,73,-1,'spruce_fence')
        t.f(u,74,-2,u,74,1,t.beam('dark_oak_log',1))
        t.s(u,73,0,'lantern[hanging=true]')
    _roof(t,76,c-a+1,7,1,'gable','gray','service',cols)


def _temple_isles126(b):
    """样1704、1196、1203。祠在河北，祠南大洲有北出一间的横屋。小洲不设桥。"""
    # 只沿原水尖开两支汊。按原有高程自然成岸，绕开北岸原树石及东边水关。
    def creek(nodes):
        for (x,z,w),(u,v,r) in zip(nodes,nodes[1:]):
            d=max(abs(u-x),abs(v-z))
            for i in range(d+1):
                a=x+round((u-x)*i/d)
                c=z+round((v-z)*i/d)
                m=w+round((r-w)*i/d)
                b.water(a-m,c-m,a+m,c+m)
    creek([(2840,289,3),(2869,282,5),(2891,282,4),(2913,289,4),
           (2934,290,4),(2955,295,5),(2970,301,6)])
    creek([(2848,379,6),(2852,356,5),(2863,333,4),(2888,311,5),
           (2918,309,4),(2940,312,4),(2958,322,5),(2972,331,6)])

    # 祠西独汀与小方记由北区统一生成，三屋与直桥之间留一片清水。

    # 大洲横列三格，背后明间凸出。抱厦与正身共用一条通路，交角瓦面取主屋。
    from voxel import B
    h=B()
    hall(h,2809,69,327,25,11,3,base=1,h=7,style='garden',roof='juan_xie',overhang=2,interior=False)
    n=B()
    hall(n,2809,69,318,9,9,1,base=1,h=6,style='garden',roof='juan_xie',overhang=2,interior=False)
    for p,v in n.blocks.items():
        if p[2]<322:
            b.set(*p,v)
    for (x,y,z),v in h.blocks.items():
        if 2804<=x<=2814 and z<322 and y<=75:
            continue
        b.set(x,y,z,v)
    # 主屋北檐从披檐上过，穿堂口两边仍立柱。东西两次间南望水道。
    for z in (320,321,322):
        b.fill(2806,69,z,2812,69,z,'spruce_planks')
        b.fill(2806,70,z,2812,74,z,'air')
        for x in (2805,2813):
            b.set(x,69,z,'polished_andesite')
            b.fill(x,70,z,x,74,z,'stripped_mangrove_log')
            b.set(x,75,z,'dark_oak_log[axis=z]')
    b.fill(2805,75,322,2813,75,322,'dark_oak_log[axis=x]')
    for x in (2800,2818):
        b.fill(x-1,70,327,x+1,70,327,'spruce_slab')
        b.fill(x-1,70,325,x+1,70,325,'dark_oak_slab[type=top]')
    b.land(2795,320,2823,334,68)
    b.land(2803,312,2815,322,68)

    # 小洲北两格、东南一格，取样1203，不叠早图其余小记。
    hall(b,2892,69,334,15,7,2,h=5,style='service',roof='juan_xie',base=1,overhang=2,interior=False)
    hall(b,2911,69,344,9,7,1,h=5,style='garden',roof='juan_xie',base=1,overhang=2,interior=False)
    b.land(2883,329,2901,339,68)
    b.land(2906,339,2916,349,68)
    # 东南短屋前原地势急落两格。阶前石沿向西折回屋侧，不向水中延伸。
    b.land(2903,339,2905,349,68)
    b.land(2889,340,2904,341,68)
    for x in range(2903,2916):
        b.set(x,67,350,'andesite')
        b.set(x,68,350,'polished_andesite' if 2907<=x<=2914 else 'stone')
    b.land(2903,350,2915,350,68)
    for z in range(341,350):
        b.set(2904,68,z,'andesite')
    for x in range(2894,2905):
        b.set(x,68,340,'andesite')
    # 二间正中补柱，两扇开口分让。东南小屋临水一面不添出挑平台。
    for z in (331,337):
        b.set(2892,70,z,'polished_andesite')
        b.fill(2892,71,z,2892,74,z,'stripped_dark_oak_log')

    # 北直跨与西南斜跨取两版河道图的窄颈。用两端石座托短木梁，
    # 材质和栏高推拟，锁住水中桥面下旧河格，不下水柱。
    def cross(north):
        start,stop=(264,302) if north else (357,401)
        for z in range(start,stop+1):
            a=2772 if north else 2740-min(12,max(0,(z-360)//3))
            t=min(z-start,stop-z)
            face='south' if z-start<stop-z else 'north'
            for x in range(a-3,a+4):
                if north:
                    wet=(271,271,272,272,273,273,275)[x-a+3]<=z<=294
                else:
                    wet=(364 if x<=2738 else 365 if x<=2741 else 366)<=z<=395
                if wet:
                    b.water(x,z,x,z)
                elif t<3:
                    b.land(x,z,x,z,68)
                    b.set(x,68,z,'stone_bricks')
                if t<2:
                    if t:
                        b.set(x,69,z,'stone_bricks')
                    b.set(x,69+t,z,'stone_brick_stairs[facing='+face+']')
                else:
                    b.set(x,70,z,'spruce_planks' if abs(x-a)<3 else 'dark_oak_log[axis=z]')
                    if abs(x-a) in (2,3) or t<=4:
                        b.set(x,69,z,'stripped_spruce_log[axis=z]')
                    if not wet and t<=4:
                        b.fill(x,66,z,x,68,z,'stone_bricks')
            if t<2:
                continue
            for x in (a-3,a+3):
                b.set(x,71,z,'dark_oak_fence')
                if t==2 or (z-start)%6==3:
                    b.set(x,71,z,'stripped_dark_oak_log')
                    b.set(x,72,z,'dark_oak_slab')
        # 斜折处栏角两格相接，折内保持四格以上净宽。
        if not north:
            for z in range(363,397,3):
                a=2740-(z-360)//3
                b.set(a+4,70,z,'dark_oak_log[axis=x]')
                b.set(a+4,71,z,'dark_oak_fence')
                b.set(a-3,70,z-1,'dark_oak_log[axis=x]')
                b.set(a-3,71,z-1,'dark_oak_fence')
    cross(True)
    cross(False)
    # 试建水边逐行核出的原水格。桥栏拐角、桥台侧缘和短屋阶外不得随墙脚外扩铺土。
    for z,left,right in ((269,2767,2767),(270,2767,2768),(271,2767,2768),
                         (274,2776,2776),(275,2776,2776),(294,2767,2768),(294,2776,2777),
                         (351,2909,2917),(352,2908,2915),
                         (363,2734,2735),(364,2734,2735),(365,2735,2735),(366,2742,2744),
                         (395,2723,2725)):
        b.water(left,z,right,z)
    for x,z in ((2734,368),(2741,369),(2733,371),(2740,372),(2739,375),
                (2728,386),(2735,387),(2727,389),(2734,390),(2726,392),(2733,393)):
        b.water(x,z,x,z)
    # 院门外由旧河路折入。窄径保留北岸隆起与洲前缓坡，不作满铺台地。
    def tread(x,z,level=68,stair=None):
        stone=('andesite','stone','andesite','gravel','stone_bricks')[(x+3*z)%5]
        b.set(x,level,z,stone)
        if stair:
            b.set(x,level+1,z,'andesite_stairs[facing='+stair+']')
    for z in range(223,264):
        for x in range(2771,2774):
            tread(x,z,69 if 228<=z<=243 else 68,'south' if z==227 else 'north' if z==244 else None)
    for z in range(303,309):
        for x in range(2771,2774):
            tread(x,z)
    for x in range(2771,2811):
        for z in range(306,309):
            tread(x,z)
    for z in (*range(309,313),*range(334,347)):
        for x in range(2808,2811):
            tread(x,z)
    for x in range(2739,2811):
        for z in range(345,348):
            tread(x,z)
    for z in range(348,357):
        for x in range(2739,2742):
            tread(x,z)
    for x in range(2727,2730):
        tread(x,402)


def _wusheng53(b):
    """图88关帝庙题签、图90样1203与北门旧记。保留三间原殿、外匾、夹杆石与临河走线。"""
    from voxel import B
    from timber import wall
    # 仅撤去旧三屋由 hall 写入的实体。逐格核原值，保留转角上后来盖到的构件。
    old=B()
    for x,z,w,n in ((2789,173,13,3),(2870,174,13,3),(2909,193,9,1)):
        hall(old,x,69,z,w,7,n,roof='gable',style='service',facing='w',base=1,h=6,
             overhang=1,interior=w>=13)
    main=B()
    hall(main,2778,69,161,19,13,3,roof='xie',style='temple',base=2,h=9,interior=False)
    for pt,block in old.blocks.items():
        if block!='air' and b.get(*pt)==block:
            b.set(*pt,main.blocks.get(pt,'air'))
    # 原东庑的山墙截入三间殿东南角。东退三格让出完整檐柱，后檐留到夹墙。
    _wusheng53_row(b,2792,172,'w',(-6,-2,2,6),1)
    # 东庑前沿与殿台共用三格，让正殿的石座包过转角，保存原有收边。
    for z in (166,167,168):
        b.set(2788,69,z,main.blocks[2788,69,z])
    # 最东小院的旧屋后阶伸进了院墙脚。按邻段恢复墙下七块连续灰砖。
    b.fill(2914,69,190,2914,69,196,'stone_bricks')
    # 西小间。据乾隆八年花瓶供纸金花，黄花单瓶代色，瓶数、脚凳与案座形状为模型取舍。
    b.fill(2760,68,157,2764,68,166,'stone_bricks')
    b.fill(2761,71,159,2763,71,159,'air')
    b.fill(2760,70,159,2764,70,159,'dark_oak_planks')
    b.set(2761,70,159,'dark_oak_stairs[facing=west,half=top]')
    b.set(2763,70,159,'dark_oak_stairs[facing=east,half=top]')
    b.set(2762,71,159,'potted_dandelion')
    # 利用旧屋脊枋下空位照清花案，灯位只作行走照明。
    b.set(2762,75,161,'lantern[hanging=true]')
    b.fill(2760,73,158,2764,73,158,'stripped_dark_oak_log[axis=x]')
    for k in (2760,2764):b.fill(k,71,158,k,72,158,'stripped_spruce_log')
    # 东院南墙。原门压在图中两小格上。门向东移，短房靠墙朝北，保留西侧过院口。
    b.fill(2842,73,187,2850,75,191,'air')
    wall(b,2841,69,189,2858,189,5,'white')
    b.fill(2859,69,189,2861,74,189,'air')
    ruofan._small_gate(b,2860,189)
    b.fill(2845,68,190,2847,68,195,'grass_block')
    b.fill(2845,68,196,2861,68,198,'polished_andesite')
    b.fill(2859,68,176,2861,68,195,'polished_andesite')
    b.fill(2843,68,176,2859,68,177,'polished_andesite')
    _wusheng53_row(b,2846,185,'n',(-5,0,5),0)
    _wusheng53_row(b,2870,174,'w',(-6,0,6),0)
    _wusheng183_corner(b)


def _wusheng183_corner(b):
    """武圣祠东南别院。样1203、书00005462均见东短排收在南墙根。两间朝向及开扇推配。"""
    from voxel import B

    # 西北角的三间已与两面墙合。撤掉穿进室内的旧墙瓦舌，外墙亦收在山面。
    for z in (177,179):
        for x in range(2881,2896):
            if b.get(x,73,z)=='deepslate_tile_slab':
                b.set(x,73,z,'air')
    for x in (2879,2881):
        for z in range(179,184):
            if b.get(x,73,z)=='deepslate_tile_slab':
                b.set(x,73,z,'air')
    b.fill(2880,68,178,2896,68,178,'stone_bricks')
    for x in (2880,2885,2891,2896):
        b.fill(x,68,179,x,68,184,'stone_bricks')

    # 东南两间的后柱、南山分别兼作院东墙和南墙。屋面挑出一格，台明止在墙内。
    # 老墙的两侧滴水只退到交接处，不把这两排瓦带留在窗内。
    for x in (2913,2915):
        b.fill(x,73,191,x,73,199,'air')
    for z in (198,200):
        b.fill(2908,73,z,2914,73,z,'air')
    # 小屋向墙角归位后，原台北缘和西侧阶前露出，按相邻地皮收口。
    b.fill(2904,68,189,2913,68,190,'grass_block')
    b.fill(2905,68,195,2906,68,197,'grass_block')
    corner=B()
    _wusheng53_row(corner,2911,195,'w',(-4,0,4),0)
    for (x,y,z),m in corner.blocks.items():
        if y>=76 or (x<=2914 and z<=199):
            b.set(x,y,z,m)
    # 两道墙的抱角在屋内落柱。上方接檩，隔断上的灯由正梁下悬。
    b.set(2911,73,195,'lantern[hanging=true]')
    for z in (191,195,199):
        b.set(2915,75,z,'dark_oak_stairs[facing=west,half=top]')
        b.set(2907,75,z,'dark_oak_log[axis=x]')
    b.fill(2904,68,190,2905,68,191,'coarse_dirt')
    b.fill(2904,68,192,2905,68,194,'andesite')
    # 只沿本院墙脚垫砖。靠南门延用三格原路，两侧门枕、收扇避开通口。
    for x in (2880,2914):
        b.fill(x,68,178,x,68,199,'stone_bricks')
    b.fill(2897,68,178,2914,68,178,'stone_bricks')
    for lo,hi in ((2880,2892),(2896,2914)):
        b.fill(lo,68,199,hi,68,199,'stone_bricks')
    for x in (2892,2896):
        b.fill(x,68,197,x,68,200,'stone_bricks')
        b.fill(x,69,197,x,69,198,'polished_andesite')
        b.set(x,69,200,'polished_andesite')
        b.fill(x,70,197,x,72,198,'spruce_planks')
        b.fill(x,71,197,x,71,198,'stripped_dark_oak_log[axis=z]')
        b.set(x,72,200,'spruce_stairs[half=top,facing=north]')
        for z in (198,200):
            b.set(x,73,z,'dark_oak_stairs[half=top,facing='+('south]' if z==198 else 'north]'))
    # 北房西二、东三各自收山。只给两屋间抵内墙的一段垫勒脚，不向北垣穿门。
    b.fill(2811,68,144,2816,68,144,'stone_bricks')


def _zao_gate54(b):
    """横墙门座朝院内收窄。厚薄据排架098-3、043-2、样1203，檐面、叠券的做法推拟。"""
    # 保留七格净道、原门板和门外脚石。两侧短座上架木枋，不添第二道门。
    for side in (-1,1):
        x=136+5*side
        edge='west' if side<0 else 'east'
        b.fill(x,69,2489,x,69,2490,'polished_andesite')
        b.fill(x,70,2489,x,72,2490,'stone_bricks')
        b.set(x,73,2490,'polished_andesite')
        b.set(x,73,2489,'smooth_stone')
        b.fill(x,74,2489,x,74,2491,'polished_andesite')
        b.fill(x-side,74,2489,x-side,74,2491,'stripped_dark_oak_log[axis=z]')
        b.set(x-2*side,74,2489,'dark_oak_stairs[facing='+edge+',half=top]')
        b.set(x-side,74,2488,'dark_oak_stairs[facing=south,half=top]')
        # 南面券脚从原座向上收。券身七、五、三格的内缘不动。
        b.fill(x-side,70,2497,x-side,72,2497,'smooth_stone')
        b.fill(x,70,2497,x,72,2497,'polished_andesite')
        b.set(x,73,2497,'polished_andesite_stairs[facing='+('east' if side<0 else 'west')+']')
        b.set(x-side,73,2497,'polished_andesite')
        b.set(x-2*side,73,2497,'smooth_stone')
        b.set(x-2*side,74,2497,'polished_andesite')
        b.set(x-3*side,74,2497,'smooth_stone')
        b.set(x-3*side,75,2497,'polished_andesite')
    b.fill(135,75,2497,137,75,2497,'smooth_stone')
    b.set(136,75,2497,'chiseled_stone_bricks')
    b.fill(131,75,2489,141,75,2489,'stripped_dark_oak_log[axis=x]')
    b.fill(131,75,2490,141,75,2491,'dark_oak_planks')
    for x in range(130,143):
        b.set(x,75,2488,'deepslate_tile_slab[type=top]')
        b.set(x,76,2489,'deepslate_tile_stairs[facing=south]')
        b.set(x,76,2490,'deepslate_tiles')
        b.set(x,76,2491,'deepslate_tiles')
        b.set(x,77,2490,'deepslate_tile_slab')
        if x in (130,142):
            b.fill(x,75,2489,x,75,2491,'polished_deepslate_slab[type=top]')


def _zao_quay54(b):
    """样1203直汊西岸南列。按五格读柱网，第一间落到卸船坪。阶和檐的构造推拟。"""
    # 不伸入 X169 以东的泊岸踏步。第一跨地坪低一级，向南就旧阶上廊。
    b.fill(161,68,2370,167,68,2376,'stone_bricks')
    b.fill(162,68,2371,166,68,2375,'andesite')
    b.fill(161,68,2370,167,68,2370,'polished_andesite')
    # 只在柱间起步，东侧留 X167 平转，六码头阶列都能入坪。
    b.fill(162,69,2376,166,69,2376,'stone_brick_stairs[facing=south]')
    b.fill(161,69,2377,162,69,2402,'stone_bricks')
    b.fill(161,69,2377,161,69,2402,'polished_andesite')
    # 旧院中横向铺地正对的开间增西阶，桥头一间留敞。
    b.fill(160,69,2390,160,69,2394,'stone_brick_stairs[facing=east]')
    for z in (2389,2395):
        b.set(160,69,z,'polished_andesite')
    # 沿岸旧东柱和三处吊灯仍留原位。西柱退两格，西侧净开间与东岸相近。
    for z in (2370,2377,2383,2389,2396,2402):
        if z!=2370:
            b.fill(163,70,z,163,73,z,'air')
            b.set(164,73,z,'air')
        for x,side in ((161,1),(167,-1)):
            if x==167 and z==2396:continue
            y=69 if z==2370 else 70
            b.set(x,y,z,'smooth_stone')
            b.fill(x,y+1,z,x,72,z,'stripped_mangrove_log')
            b.set(x,73,z,'dark_prismarine')
            d='west' if side==1 else 'east'
            b.set(x+side,73,z,'dark_oak_stairs[facing='+d+',half=top]')
            for dz in (-1,1):
                if 2370<z+dz<2402:
                    d='north' if dz>0 else 'south'
                    b.set(x,73,z+dz,'dark_oak_stairs[facing='+d+',half=top]')
        b.fill(161,74,z,167,74,z,'stripped_dark_oak_log[axis=x]')
    for x in (161,167):
        b.fill(x,74,2370,x,74,2402,'stripped_dark_oak_log[axis=z]')
    b.set(164,73,2370,'lantern[hanging=true]')
    # 以纵脊接横桥廊。留桥头开口及原有承梁，旁跨不设隔扇。
    for z in range(2370,2403):
        for side in (-1,1):
            d='east' if side<0 else 'west'
            x=164+4*side
            b.set(x,75,z,'deepslate_tile_slab')
            b.set(x-side,75,z,'deepslate_tile_stairs[facing='+d+']')
            b.fill(x-3*side,75,z,x-2*side,75,z,'deepslate_tiles')
            b.set(x-2*side,76,z,'deepslate_tile_slab')
            b.set(x-3*side,76,z,'deepslate_tile_stairs[facing='+d+']')
        b.set(164,75,z,'deepslate_tiles')
        b.set(164,76,z,'polished_deepslate')
        b.set(164,77,z,'polished_deepslate_slab')
        if abs(z-2396)<=2:
            b.fill(165,75,z,168,75,z,'deepslate_tiles')
            if z==2396:
                b.fill(165,76,z,168,76,z,'polished_deepslate')
                b.fill(167,74,z,168,74,z,'stripped_dark_oak_log[axis=x]')
            elif abs(z-2396)==1:
                b.fill(166,76,z,168,76,z,'deepslate_tile_slab')
    for z in (2370,2402):
        b.fill(160,74,z,168,74,z,'stripped_dark_oak_log[axis=x]')
        b.fill(163,77,z,165,77,z,'polished_deepslate_slab')


def _east_outfall55(b):
    """图91。东窄跨的两端在过水段就展宽。保留墙闸、外跨两条轴线，材质与竖向均推拟。"""
    # 旧阶脚九格宽，顶面只剩五格。短岸上先接一道实座再收腰，不把放脚误作另一个闸孔。
    for s,h in ((-1,786),(1,808)):
        face='south' if s<0 else 'north'
        shore='north' if s<0 else 'south'
        for side in (-1,1):
            # 外折的四级石坡全落在原干岸，中央三列踏步位置不变。
            for j in range(5):
                v=h+s*j
                y=72-max(0,j-1)
                for k in range(2,5):
                    x=5113+side*k
                    b.fill(x,64,v,x,y-1,v,'stone_bricks')
                    b.set(x,66,v,'polished_andesite')
                    b.fill(x,y+1,v,x,74,v,'air')
                    if k==4:
                        b.set(x,y,v,'polished_andesite')
                        b.set(x,y+1,v,'andesite_wall')
                        if j==0:
                            b.set(x,70,v,'smooth_stone')
                            b.set(x,73,v,'polished_andesite')
                            b.set(x,74,v,'smooth_stone_slab')
                    elif not j:
                        b.set(x,70,v,'smooth_stone')
                        b.set(x,y,v,'stone_bricks')
                    else:
                        b.set(x,y,v,'stone_brick_stairs[facing='+face+']')
            # 空中收分只作梁肩与挑托。水面上的半砖梁托最低在 Y70，不下水墩。
            for j,w in ((1,4),(2,3),(3,3)):
                v=h-s*j
                for k in range(2,w+1):
                    x=5113+side*k
                    if k>2:
                        b.set(x,71,v,'stone_bricks' if j==1 else
                              'stone_brick_stairs[half=top,facing='+shore+']')
                    b.set(x,72,v,'smooth_stone' if k==w else 'stone_bricks')
                    b.set(x,73,v,'andesite_wall' if k==w else 'air')
                    if j==1:
                        b.set(x,74,v,'air')
                # 石沿在换宽处用短横石接齐，桥台头与悬檐相接。
                if j in (1,3):
                    x=5113+side*(w-1)
                    b.set(x,73,v,'polished_andesite')
                    # 转角只留一格素压石，G739 从北端能越过内边看墙身。
            # 两列下承，首段纵置，梁头上收，中央水道全留。
            x=5113+side*2
            b.set(x,70,h-s,'stone_brick_stairs[half=top,facing='+shore+']')
            b.set(x,71,h-2*s,'smooth_stone')
            b.set(x,71,h-3*s,'stone_brick_stairs[half=top,facing='+shore+']')
    # 借原肩下的干地把低岸接到两段石脚。北肩中间原有一格草面凹窝。
    for z0,z1 in ((785,786),(812,813)):
        b.fill(5105,68,z0,5108,68,z1,'andesite')
    for z0,z1 in ((787,789),(809,811)):
        for x in (5107,5108):
            for v in range(z0,z1+1):
                if x==5107 and v in (787,811):continue
                b.fill(x,64,v,x,67,v,'stone_bricks')
                b.set(x,66,v,'polished_andesite')
                b.set(x,68,v,'smooth_stone' if x==5108 else 'polished_andesite')
    # 墙闸两脸。只在六道间墩上收出石托。梁底、七条水口及顶路踏面均不动。
    for side in (-1,1):
        x=5101+4*side
        f='east' if side<0 else 'west'
        for v in (792,794,796,802,804,806):
            b.set(x,70,v,'polished_andesite_stairs[half=top,facing='+f+']')
            b.set(x,71,v,'smooth_stone')
            b.set(x-side,68,v,'stone_bricks')
            b.set(x-side,67,v,'smooth_stone')


def _garden_link56(b):
    """绿油门南夹道与秀清村门。样1203、长春园全图准底，沿已落两座门轴复原。
    并墙改回直角相接的两道墙，夹道露天。其余园界不拆，南门外的沟不另切水。
    """
    from timber import _Frame
    grey='stone_bricks'
    ash='polished_andesite'
    cap='deepslate_tiles'
    lip='deepslate_tile_slab'
    wood='stripped_dark_oak_log'
    # 南腰门外原有一道封头。只开通其东半，将共用的灰墙接为夹道内壁。
    b.fill(3392,69,1861,3402,75,1863,'air')
    for x in range(3389,3392):
        b.fill(x,69,1862,x,69,1862,grey)
        b.set(x,70,1862,ash)
        b.fill(x,71,1862,x,76,1862,'light_gray_terracotta')
    # 两垣转直角。旧墙横过通路的一段让出，红墙东端咬住新转墙，内角仍封严。
    b.fill(3392,69,2029,3402,79,2036,'air')
    for x in (3390,3391):
        b.fill(x,69,2032,x,70,2032,grey)
        b.fill(x,71,2032,x,76,2032,'red_terracotta')
        b.set(x,77,2032,grey)
        b.set(x,78,2032,cap)
        b.set(x,79,2032,lip)
    # 红墙在 X3403 处中心线已到 Z2033，补合墙芯，末端瓦口落在红墙上。
    for z in (2032,2033,2034):
        b.fill(3403,68,z,3403,69,z,grey)
        b.set(3403,70,z,ash)
        b.fill(3403,71,z,3403,76,z,'red_terracotta')
        b.set(3403,77,z,grey)
        b.set(3403,78,z,cap)
    b.set(3403,79,2033,lip)
    # 原有的两小段袖墙在旧横线以南三格，改与二门共线。保留两边南北夹墙。
    for i in (-1,1):
        x=3184+i*11
        b.fill(x+i,69,2050,x+7*i,74,2052,'air')
        b.fill(x,70,2051,x,74,2051,'red_terracotta')
    def flank(x,z,dx,dz):
        b.fill(x,68,z,x,69,z,grey)
        b.set(x,70,z,ash)
        b.fill(x,71,z,x,74,z,'white_terracotta')
        b.set(x,75,z,cap)
        b.set(x,76,z,lip)
        for k in (-1,1):
            if b.get(x+k*dx,75,z+k*dz) in (None,'air'):
                b.set(x+k*dx,75,z+k*dz,lip)
    for z in range(1862,2049):
        if 2032<=z<=2034:continue
        flank(3403,z,1,0)
    for x in range(3166,3403):
        if x in (3173,3195):continue
        flank(x,2048,0,1)
    # 夹道外垣转角、与旧白墙的收头。不把外檐半砖留在墙心。
    for z in (1862,2048):
        b.set(3403,75,z,cap)
        b.set(3403,76,z,lip)
    b.set(3404,75,2049,lip)
    b.set(3403,75,2049,lip)
    b.set(3404,75,1861,lip)
    b.set(3402,75,1862,lip)
    for z in (2032,2033,2034):
        b.set(3402,77,z,'polished_deepslate_slab[type=top]')
    # 中道跟随现有墙线，西向门前平铺。地面分心和两侧收边属推拟。
    def path(x,z,u,v):
        b.fill(x,68,z,u,68,v,'andesite')
        if u-x>v-z:b.fill(x,68,z+1,u,68,v-1,ash)
        else:b.fill(x+1,68,z,u-1,68,v,ash)
    path(3388,1844,3392,1858)
    path(3388,1856,3399,1860)
    path(3395,1856,3399,2041)
    path(3188,2037,3399,2041)
    path(3170,2037,3180,2041)
    for x,z in ((3390,1858),(3397,1858),(3397,2039)):
        b.fill(x-1,68,z-1,x+1,68,z+1,ash)
    # 绿油门南腰门的石枕和两扇靠边开启的门板，仍能循门心出南夹道。
    b.fill(3387,68,1852,3393,68,1854,ash)
    for side in (-1,1):
        post=3390+3*side
        b.fill(post,69,1852,post,69,1854,'smooth_stone')
        station=3390+2*side
        b.fill(station,69,1853,station,73,1854,'warped_planks')
        for y in (70,72):
            b.fill(station,y,1853,station,y,1854,'stripped_warped_stem[axis=z]')
        b.set(station,73,1852,'dark_oak_stairs[half=top,facing='+('east' if side>0 else 'west')+']')
        b.set(station,71,1855,'stone_button[facing=south,face=wall]')
        b.set(3390+side,73,1852,'lantern[hanging=true]')
    # 准底与样1203均画北院东西向两处小矩形和正中一道横隔。作随墙门，
    # 样1203北院两侧短框对列。沿已接通的南夹道将两侧门扇靠柱收起，开法推拟。
    def leaf(x,z,heading,half,closed=False):
        t=_Frame(b,x,z,heading)
        roof=75 if half==4 else 74
        t.f(-half+1,69,0,half-1,76,0,'air')
        t.f(-half-1,75,-1,half+1,75,1,'air')
        t.f(-half,68,-1,half,68,1,ash)
        for s in (-1,1):
            u=s*half
            t.f(u,69,-1,u,69,1,'smooth_stone')
            t.f(u,70,0,u,roof-1,0,grey)
            for d in (-1,1):
                t.f(u,70,d,u,roof-1,d,wood)
                t.s(u,roof-1,2*d,t.stairs('dark_oak',2 if d>0 else 0,True))
                t.s(u-s,roof-1,d,t.stairs('dark_oak',3 if s>0 else 1,True))
            t.s(u-s,69,0,grey)
            t.f(u-s,70,0,u-s,roof-1,0,'stripped_spruce_log')
            t.f(u,roof,-2,u,roof,2,t.beam(wood,1))
            if not closed:
                t.f(u-s,69,1,u-s,roof-2,half-1,'dark_oak_planks')
                for y in (70,roof-3):
                    t.f(u-s,y,1,u-s,y,half-1,t.beam('stripped_spruce_log',1))
                t.s(u-s,69,half-1,ash)
        if closed:
            t.f(2-half,69,0,half-2,roof-1,0,'dark_oak_planks')
            for y in (70,roof-2):t.f(2-half,y,0,half-2,y,0,t.beam('stripped_spruce_log'))
            for u in (-1,1):t.s(u,71,-1,'polished_blackstone_button[face=wall,facing=east]')
        # 门楣、两檐的枋及筒瓦坡。灯挂两侧，只在三门内留照明。
        for v in (-1,0,1):t.f(-half-1,roof,v,half+1,roof,v,t.beam(wood))
        for d in (-1,1):
            t.f(-half-1,roof+1,2*d,half+1,roof+1,2*d,t.stairs('deepslate_tile',2 if d>0 else 0))
            t.f(-half-1,roof+1,d,half+1,roof+1,d,cap)
        t.f(-half-1,roof+1,0,half+1,roof+1,0,cap)
        t.f(-half-1,roof+2,0,half+1,roof+2,0,'polished_deepslate_slab')
        if not closed:
            for u in (-half+2,half-2):
                t.s(u,roof-1,-1,'lantern[hanging=true]')
    leaf(3184,2048,'s',4)
    leaf(3195,2039,'e',3)
    leaf(3173,2039,'w',3)


def south139(A,low,ox=0,oz=0,sid=None):
    """东楼门北折石路至秀清村门西侧扇。仅在成品层接两段存路，不碰横沟及村界。"""
    if sid is None:
        from blockstates import sid
    _meng_foot144(A,low,ox,oz,sid)
    _meng_drum144(A,low,ox,oz,sid)
    _meng_bond180(A,low,ox,oz,sid)
    # 样1203、样043-2与图91定两端。原迹未定铺法，中间取三格土路，微折避树。
    trace=[(2214,2045),(2297,2045),(2312,2043),(2389,2043),(2405,2046),(2414,2046),
           (2416,2048),(2435,2052),(2465,2052),(2520,2050),(2585,2049),(2692,2049),
           (2738,2044),(2816,2042),(2843,2038),(2860,2038),(2930,2039),(3170,2039)]
    air,grass,dirt,coarse,gravel,rock,ash,base,slab=map(sid,('air','grass_block','dirt',
        'coarse_dirt','gravel','andesite','polished_andesite','stone_bricks','andesite_slab'))
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    # 仅承认冻结版草面和原有的单格草花。新树、砌石、旧路和水岸均不清。
    flora={2005,2006,2075,2077,2078,2083,2085,2088}
    if (air,grass,dirt,rock,ash,base)!=(0,9,10,6,7,6538):
        raise ValueError('南夹道方块表有变')
    for x,z,stone in ((2214,2045,rock),(3170,2039,ash),(3173,2039,ash)):
        for j in range(z-1,z+2):
            if get(x,68,j)!=stone or any(get(x,y,j)!=air for y in (69,70,71)):
                raise ValueError(('南夹道石路或西扇未接',x,j))
    edits=[]
    count=herbs=0
    prev=2045
    for (l,c),(r,d) in zip(trace,trace[1:]):
        for x in range(l+1,min(3170,r+1)):
            z=c+round((d-c)*(x-l)/(r-l))
            # 在折向处把前一列宽度带过一格，避免对角缩颈。
            for j in range(min(z,prev)-1,max(z,prev)+2):
                h=67 if 2231<=x<=2414 else 68
                y=67 if (x,j) in ((2415,2045),(2415,2046),(2416,2046)) else h
                f=get(x,y+1,j)
                if (get(x,y,j)!=grass or get(x,y-1,j)!=dirt or (f!=air and f not in flora)
                    or any(get(x,k,j)!=air for k in range(y+2,h+4))):
                    raise ValueError(('南夹道土面或树石须重校',x,j))
                if f!=air:
                    edits.append((x,y+1,j,air))
                    herbs+=1
                if y<h:edits.append((x,y,j,dirt))
                if x in (2231,2414):
                    edits.extend(((x,h,j,base),(x,h+1,j,slab)))
                else:
                    # 门外石面略展。坡上以素土为主，路心间杂小砾。
                    k=(x*7+j*13+x*j%11+(x//5)*3)%31
                    mat=rock if x<2220 or x>=3165 or k==30 else (
                        gravel if k<(10 if j==z else 5) else coarse)
                    edits.append((x,h,j,mat))
                count+=1
            prev=z
    if count!=2891:raise ValueError('南夹道路幅失配')
    for x,y,z,v in edits:A[z-oz,y-low,x-ox]=v
    # 全园合成时在同一后处理阶段落东溪的小段横墙。独立试算南路不跨区写入。
    if ox<=3292 and oz<=1813 and ox+A.shape[2]>3336 and oz+A.shape[0]>1822:
        _east_shoulder141(A,low,ox,oz,sid)
    return count,herbs


def _grain57(b):
    """东运粮与福园门。图73、86、88、90画两墙夹一条纵路，东楼门横跨其上。"""
    from timber import _Frame, _roof, _brackets

    def seat(x,z,u,v):
        b.fill(x,68,z,u,68,v,'stone_bricks')
        b.fill(x+1,68,z+1,u-1,68,v-1,'polished_andesite')

    def lamp(x,y,z):
        b.set(x,y+1,z,'dark_oak_planks')
        b.set(x,y,z,'lantern[hanging=true]')

    def panel(x,z,u,v,y,h,light=True):
        # 窗下木槛，窗上留横披。上部构造、格扇与开合皆属复原选择。
        along='x' if x!=u else 'z'
        b.fill(x,y,z,u,y,v,'stone_bricks' if y==69 else 'mangrove_planks')
        b.fill(x,y+1,z,u,y+1,v,'dark_oak_log[axis='+along+']')
        b.fill(x,h-1,z,u,h-1,v,'stripped_mangrove_log[axis='+along+']')
        if not light:
            b.fill(x,y+2,z,u,h-2,v,'white_terracotta')
            return
        for i in range(u-x+v-z+1):
            a=x+i*(x!=u);c=z+i*(z!=v)
            mat='stripped_mangrove_log' if i in (0,u-x+v-z) else (
                'dark_oak_log' if i==(u-x+v-z)//2 else 'white_stained_glass_pane')
            b.fill(a,y+2,c,a,h-2,c,mat)

    def post(x,z,y,h):
        b.set(x,y,z,'polished_andesite' if y==69 else 'dark_oak_planks')
        b.fill(x,y+1,z,x,h-2,z,'stripped_mangrove_log')
        b.set(x,h-1,z,'dark_prismarine')

    def leaf(x,z,u,v,y,h):
        # 顺墙敞开的厚板扇。无券石或铺首实样，不立券额。
        b.fill(x,y,z,u,h,v,'mangrove_planks')
        for t in (y+1,h-1):
            b.fill(x,t,z,u,t,v,'stripped_dark_oak_log[axis='+('z' if z!=v else 'x')+']')

    # 留出原来的外墙西端、春和镇来路和东西向铺石，只收去原整座大进深楼。
    # 清空限原楼包围盒。原墙在 z2133..2155 预留缺口，另补紧贴两山的六行。
    b.fill(2126,69,2130,2156,97,2158,'air')
    for z in (2130,2131,2132,2156,2157,2158):
        b.fill(2127,69,z,2131,69,z,'stone_bricks')
        b.fill(2128,70,z,2130,70,z,'polished_andesite')
        b.fill(2128,71,z,2130,76,z,'red_terracotta')
        b.fill(2127,77,z,2131,77,z,'polished_deepslate_slab[type=top]')
        b.fill(2128,77,z,2130,77,z,'stone_bricks')
        b.fill(2128,78,z,2130,78,z,'deepslate_tiles')
        b.set(2129,79,z,'deepslate_brick_slab')

    # 样1203东夹墙略向西偏。北段回向东，与厚墙相隔一条夹道。南端另有小门。
    def east(z):
        return 2162-round((z-2016)*12/520)
    def screen(x,z,dx,dz):
        b.fill(x-dx,68,z-dz,x+dx,69,z+dz,'stone_bricks')
        b.set(x,70,z,'polished_andesite')
        b.fill(x,71,z,x,75,z,'red_terracotta')
        b.fill(x-dx,76,z-dz,x+dx,76,z+dz,'polished_deepslate_slab[type=top]')
        b.set(x,76,z,'deepslate_tiles')
        b.set(x,77,z,'deepslate_tile_slab')
    for z in range(2073,2537):
        if 2133<=z<=2155:continue
        screen(east(z),z,1,0)
        if east(z)!=east(z-1):
            b.fill(east(z-1),70,z,east(z-1),75,z,'red_terracotta')
            b.set(east(z-1),76,z,'deepslate_tiles')
            b.set(east(z-1),77,z,'deepslate_tile_slab')
    for x in (*range(2122,2130),*range(2141,2150)):
        screen(x,2536,0,1)
    # 夹道铺面跟墙心作等幅的缓移。只复原门间的来路，不延伸为岸外码头。
    for z in range(2049,2547):
        x=2141 if z<=2190 else 2141-round(min(1,(z-2190)/330)*6)
        b.fill(x-3,68,z,x+3,68,z,'andesite')
        for d in (-3,3):b.set(x+d,68,z,'stone_bricks')
    seat(2126,2530,2144,2542)
    _grain_south80(b)

    # 图90双端三间，夹腰三格。两座横楼的端墙相距36，面阔7、8、7。
    # 楼下东西正通，夹道从腰间正格横过，未将楼座臆作石券或仓廒。
    seat(2122,2132,2130,2156)
    seat(2152,2132,2160,2156)
    seat(2128,2139,2154,2149)
    b.fill(2120,68,2141,2162,68,2147,'polished_andesite')
    b.fill(2138,68,2138,2144,68,2150,'polished_andesite')
    cols=(2129,2137,2145,2153)
    rows=(2133,2140,2148,2155)
    b.fill(2129,76,2139,2153,76,2149,'spruce_planks')
    for z,d in ((2140,-1),(2148,1)):
        for y,h in ((69,75),(77,82)):
            b.fill(2129,h,z,2153,h,z,'dark_oak_log[axis=x]')
            for x in cols:
                post(x,z,y,h)
                b.set(x,h-1,z+d,'chiseled_sandstone')
                b.set(x,h,z+d,'dark_oak_log[axis=z]')
            for x,u in zip(cols,cols[1:]):
                if y==77:
                    b.fill(x+1,77,z,u-1,77,z,'mangrove_fence')
                    b.fill(x+1,81,z,u-1,81,z,'stripped_mangrove_log[axis=x]')
                for i in (x+1,u-1):
                    direction='west' if i==x+1 else 'east'
                    b.set(i,h-1,z,'dark_oak_stairs[half=top,facing='+direction+']')
        b.fill(2130,76,z+d,2152,76,z+d,'stripped_dark_oak_log[axis=x]')
    for x in cols:
        b.fill(x,75,2140,x,75,2148,'dark_oak_log[axis=z]')
        b.fill(x,82,2140,x,82,2148,'dark_oak_log[axis=z]')
    for x in (2133,2149):
        b.fill(x,75,2140,x,75,2148,'stripped_spruce_log[axis=z]')
        lamp(x,74,2144)
        b.fill(x,82,2140,x,82,2148,'stripped_spruce_log[axis=z]')
        lamp(x,81,2144)
    _roof(_Frame(b,2141,2144,'s'),83,25,9,2,'ying','gray','garden',[-12,-4,4,12])

    for c in (2126,2156):
        lo,hi=c-3,c+3
        t=_Frame(b,c,2144,'e')
        sign=-1 if c==2126 else 1
        b.fill(lo,76,2133,hi,76,2155,'spruce_planks')
        for y,h in ((69,75),(77,84)):
            for z in rows:
                b.fill(lo,h,z,hi,h,z,'dark_oak_log[axis=x]')
            for z in (2133,2155):
                panel(lo+1,z,hi-1,z,y,h,False)
            for x in (lo,hi):
                b.fill(x,h,2133,x,h,2155,'dark_oak_log[axis=z]')
                for z in rows:post(x,z,y,h)
                for z in (2134,2149):
                    panel(x,z,x,z+5,y,h)
                if x in (2123,2159):
                    if y==77:panel(x,2141,x,2147,y,h)
                    else:b.fill(x,74,2141,x,74,2147,'stripped_mangrove_log[axis=z]')
                elif y==77:
                    b.fill(x,82,2141,x,83,2147,'dark_oak_planks')
                else:
                    # 门扇向梢间内柱回折，留出通梯的两格。
                    for z in (2141,2147):leaf(c,z,x,z,69,73)
                    b.fill(x,74,2141,x,74,2147,'stripped_mangrove_log[axis=z]')
                for z in (2133,2140,2148,2155):
                    s=1 if x==hi else -1
                    b.set(x+s,h,z,'dark_oak_log[axis=x]')
                    b.set(x+s,h-1,z,'dark_prismarine')
                    if y==69 and x in (2123,2159):
                        b.set(x+s,76,z,'polished_deepslate_slab')
            for r in (2137,2144,2151):
                b.fill(lo+1,h,r,hi-1,h,r,'dark_oak_log[axis=x]')
        for i in (-1,1):
            _brackets(t,[-11,-4,4,11],i*3,i,77,84,'garden',2)
        _roof(t,85,23,7,2,'xie','gray','garden',[-11,-4,4,11])
        # 向过门开扇。梯占一梢间，另一梢间仅设木槛，不指定用途。
        for z in (2140,2148):
            b.fill(lo+1,74,z,hi-1,74,z,'stripped_mangrove_log[axis=x]')
            b.fill(lo+1,82,z,hi-1,83,z,'stripped_mangrove_log[axis=x]')
        z=2144+4*sign
        b.fill(c,69,z,c,73,z,'stripped_mangrove_log')
        b.fill(c-sign,69,z,c-sign*2,73,z,'mangrove_planks')
        b.fill(c+sign,77,z,c+sign*2,81,z,'mangrove_planks')
        b.fill(c,77,z,c,81,z,'stripped_mangrove_log')
        z=2144-4*sign
        for x in (c-2,c+2):
            b.fill(x,69,z,x,73,z,'stripped_mangrove_log')
            b.fill(x,77,z,x,81,z,'stripped_mangrove_log')
        for y in (74,83):lamp(c,y,2144-7*sign)
        lamp(c,83,2144)
        # 各以四步折返四步。仅撤上层踏步和回头板所需的楼面，不穿正中过梁。
        def zz(i):return 2144+i*sign
        a,u=c+sign,c+2*sign
        k,v=c-sign,c-2*sign
        b.fill(lo+1,75,zz(6),hi-1,76,zz(10),'air')
        b.fill(lo+1,72,zz(10),hi-1,72,zz(10),'spruce_planks')
        # 转梯平台上各挑一盏。照明只为夜间认梯。
        lamp(c,76,zz(10))
        for x in (lo+1,hi-1):
            b.fill(x,69,zz(10),x,71,zz(10),'dark_oak_log')
        for i in range(4):
            for x,x1,d,j,base in ((a,u,sign,6+i,69+i),(k,v,-sign,9-i,73+i)):
                direction='south' if d>0 else 'north'
                b.fill(x,base,zz(j),x1,base,zz(j),'spruce_stairs[facing='+direction+']')
                if i or d!=sign:b.fill(x,base-1,zz(j),x1,base-1,zz(j),'dark_oak_planks')
            b.fill(c,69,zz(6+i),c,76-i,zz(6+i),'dark_oak_log' if i in (0,3) else 'spruce_planks')
            b.set(c,77-i,zz(6+i),'dark_oak_fence')
        b.fill(a,77,zz(5),u,77,zz(5),'mangrove_fence')
        b.fill(c,77,zz(5),c,77,zz(5),'dark_oak_log')
        b.fill(c,78,zz(5),c,81,zz(5),'stripped_mangrove_log')

    # 图72、73福园一小格，图86、88作“福元门”。收原三间为一间，夹墙收脚。
    b.fill(1962,69,2529,1980,86,2541,'air')
    seat(1964,2531,1978,2539)
    for s in (-1,1):
        x=1971+s*5
        b.fill(x,69,2533,1971+s*9,69,2537,'stone_bricks')
        b.fill(x,70,2534,1971+s*9,70,2536,'polished_andesite')
        b.fill(x,71,2534,1971+s*9,76,2536,'red_terracotta')
        b.fill(x,77,2533,1971+s*9,77,2537,'polished_deepslate_slab[type=top]')
        b.fill(x,77,2534,1971+s*9,77,2536,'stone_bricks')
        b.fill(x,78,2534,1971+s*9,78,2536,'deepslate_tiles')
        b.fill(x,79,2535,1971+s*9,79,2535,'deepslate_brick_slab')
        # 图73、86、88门座的宽框向南伸。北侧的小框只取作进深较短的内阶。
        b.fill(x,69,2535,x,75,2539,'stone_bricks')
        b.fill(x-s,69,2536,x-s,70,2538,'polished_andesite')
        for z in (2535,2539):
            post(x,z,70,76)
            b.fill(x-s,70,z,x-s,75,z,'stripped_mangrove_log')
        leaf(x-2*s,2536,x-2*s,2538,70,74)
        b.fill(1968,69,2535+s*5,1974,69,2535+s*5,
               'polished_andesite_stairs[facing='+('north' if s>0 else 'south')+']')
    b.fill(1965,69,2534,1977,69,2539,'smooth_stone')
    b.fill(1967,69,2531,1975,69,2533,'smooth_stone')
    b.fill(1968,69,2531,1974,69,2539,'polished_andesite')
    for z in (2535,2539):
        b.fill(1966,76,z,1976,76,z,'dark_oak_log[axis=x]')
        b.fill(1967,75,z,1975,75,z,'stripped_mangrove_log[axis=x]')
        for x in (1967,1975):
            b.set(x,74,z,'dark_prismarine')
    b.fill(1966,76,2537,1976,76,2537,'dark_oak_log[axis=x]')
    lamp(1971,75,2537)
    t=_Frame(b,1971,2537,'s')
    for i in (-1,1):_brackets(t,[-5,5],i*2,i,70,76,'garden',2)
    _roof(t,77,11,5,2,'xie','gray','garden',[-5,5])


def _zao_inlet_porch59(b):
    """藻园东池西北折屋。样1704、1203同见横列，西端回折。榭名依方位暂系。"""
    from timber import _Frame, _roof
    # 旧亭台、石脚和南北踏步仍用。只撤旧四角攒尖与立柱，不清池边或复廊。
    for x in range(203,220):
        for z in range(2381,2398):
            for y in range(70,85):
                if (x,y,z)!=(211,75,2396) and b.get(x,y,z) not in (None,'air'):
                    b.set(x,y,z,'air')
    # 北面横三格，向南两短格，第二短格止于陆侧。东南余台留露天。
    edge='smooth_stone'
    post='stripped_mangrove_log'
    log='dark_oak_log'
    def frame(x,z,high=75):
        b.set(x,70,z,edge)
        b.fill(x,71,z,x,high-2,z,post)
        b.set(x,high-1,z,'dark_prismarine')
    b.fill(200,69,2382,203,69,2396,'stone_bricks')
    b.fill(199,69,2382,199,69,2396,edge)
    b.fill(199,69,2382,204,69,2382,edge)
    b.fill(199,69,2396,204,69,2396,edge)
    # 水边竖向收帮入土，台北朝旧夹道。短折廊西侧另留横穿口。
    for x in range(199,204):
        for z in range(2394,2397):
            b.fill(x,64,z,x,67,z,'stone_bricks')
            b.set(x,68,z,'polished_andesite')
    b.fill(198,69,2390,198,69,2392,'stone_brick_stairs[facing=east]')
    b.fill(200,69,2384,217,69,2388,'spruce_planks')
    b.fill(201,69,2389,205,69,2395,'spruce_planks')
    b.fill(200,69,2390,206,69,2392,'dark_oak_planks')
    for x in (200,206,212,218):
        for z in (2383,2389):
            frame(x,z)
            b.fill(x,75,2383,x,75,2389,log+'[axis=z]')
        b.fill(x,69,2383,x,69,2389,'stripped_spruce_log[axis=z]')
    for z in (2383,2389):
        b.fill(200,75,z,218,75,z,log+'[axis=x]')
        b.fill(201,74,z,217,74,z,'mangrove_planks')
        for x in (200,206,212,218):
            b.set(x,74,z,'dark_prismarine')
    # 夹道一面设矮墙漏棂，面水两间不设整扇。北向保留原台阶和去石额的路。
    for x in (201,213):
        b.fill(x,70,2383,x+4,70,2383,'stone_bricks')
        b.fill(x,71,2383,x+4,73,2383,'white_terracotta')
        b.fill(x+1,71,2383,x+3,72,2383,'spruce_fence')
        b.fill(x,71,2384,x+4,71,2384,'mangrove_slab[type=top]')
        b.fill(x,70,2384,x+4,70,2384,'mangrove_planks')
    b.fill(200,70,2384,200,73,2388,'white_terracotta')
    b.fill(200,71,2385,200,72,2387,'dark_oak_fence')
    b.fill(218,70,2384,218,70,2388,'mangrove_fence')
    b.fill(217,70,2384,217,70,2388,'spruce_slab')
    b.fill(213,70,2389,217,70,2389,'mangrove_fence')
    b.fill(200,75,2386,218,75,2386,'dark_oak_log[axis=x]')
    for x in (203,215):
        b.set(x,74,2386,'lantern[hanging=true]')
    # 南折步廊两跨比正间低一层梁，西山开口对岸路。东侧收槛，南端看池。
    for x in (200,206):
        for z in (2393,2396):
            frame(x,z,74)
            b.fill(200,74,z,206,74,z,log+'[axis=x]')
        b.fill(x,74,2389,x,74,2396,log+'[axis=z]')
        b.fill(x,70,2394,x,70,2395,'mangrove_fence')
    b.fill(201,70,2396,205,70,2396,'mangrove_fence')
    b.fill(201,70,2395,204,70,2395,'spruce_slab')
    b.fill(202,74,2393,204,74,2393,'dark_oak_planks')
    b.set(203,73,2393,'lantern[hanging=true]')
    _roof(_Frame(b,203,2393,'e'),75,7,7,1,'juan','gray','garden',[-3,0,3])
    _roof(_Frame(b,209,2386,'s'),76,19,7,2,'juan_xie','gray','garden',[-9,-3,3,9])
    # 旧南阶的两石脚、入口及承额枋维持原址。只留一道出檐护住阶头，
    # 短檐西端在折廊上收头，阶北露天。此处分层与接檐均为模型处理。
    for x in (205,217):
        frame(x,2395)
        b.fill(x,75,2394,x,75,2396,'dark_oak_log[axis=z]')
        b.set(x,74,2396,'dark_oak_stairs[facing=north,half=top]')
    b.fill(205,75,2395,217,75,2395,'dark_oak_log[axis=x]')
    b.fill(209,75,2395,213,75,2395,'dark_oak_planks')
    for z in (2394,2396):
        b.fill(206,76,z,218,76,z,'deepslate_tile_slab')
    b.fill(206,76,2395,218,76,2395,'deepslate_tiles')
    b.fill(207,77,2395,218,77,2395,'polished_deepslate_slab')
    for x in (207,215):
        b.set(x,74,2395,'lantern[hanging=true]')
    # 石台收边对准旧阶。留出阶头三格，削低坐槛以便向东看渚上书屋。
    for z in (2390,2393,2396):
        b.set(218,70,z,post)
        b.set(218,71,z,'dark_oak_slab')
    b.fill(218,70,2391,218,70,2392,'mangrove_fence')
    b.fill(218,70,2394,218,70,2395,'mangrove_fence')
    for x,u in ((207,209),(213,216)):
        b.fill(x,70,2396,u,70,2396,'mangrove_fence')
        b.fill(x,70,2395,u,70,2395,'spruce_slab')
    for z in (2391,2394):b.set(217,70,z,'spruce_slab')


def _zao_islet59(b):
    """夕佳书屋东山外。只在原有台基上回转，保留桥、北阶、岸与岛间的水。"""
    # 两期图上都有屋身东北短折，向东的长线不一致。不从这里续画第二座桥。
    for z in (2397,2403,2409):
        b.set(262,69,z,'smooth_stone')
        b.set(262,70,z,'stripped_mangrove_log')
        b.set(262,71,z,'dark_oak_slab')
    for z in (2398,2404):
        b.fill(262,69,z,262,69,z+4,'polished_andesite')
        b.fill(262,70,z,262,70,z+4,'mangrove_fence')
    # 由北阶向东在 Z2397 收头。北侧不向池内加宽，沿东山留足一格。
    b.fill(255,69,2397,261,69,2397,'polished_andesite')
    b.fill(261,69,2398,261,69,2409,'polished_andesite')
    # 朱框、浅壁与较窄的侧窗只借复原画外观。保持案前过人，避免东窗整壁封死。
    for z in (2399,2405):
        b.fill(260,71,z,260,74,z,'stripped_mangrove_log')
    for z in (2401,2404):
        b.fill(260,71,z,260,71,z+1 if z==2401 else z,'mangrove_planks')
        b.fill(260,73,z,260,73,z+1 if z==2401 else z,'mangrove_fence')
    b.set(260,72,2401,'white_stained_glass_pane')
    b.fill(260,74,2400,260,74,2404,'stripped_mangrove_log[axis=z]')
    for z in (2398,2406):
        b.fill(260,75,z,262,75,z,'dark_oak_log[axis=x]')
        b.set(261,74,z,'dark_oak_stairs[half=top,facing=west]')
    # 正面两梢间的朱槛不横截檐下通路。中门旧阶及墙牌皆照旧。
    for x in (241,255):
        b.fill(x,70,2408,x+4,70,2408,'mangrove_slab')
        for u in (x,x+4):
            b.set(u,70,2408,'mangrove_stairs[facing='+('west' if u==x else 'east')+']')
        b.fill(x,74,2408,x+4,74,2408,'stripped_mangrove_log[axis=x]')
        b.fill(x,73,2408,x+4,73,2408,'mangrove_fence')
    for x in (248,252):
        b.fill(x,70,2405,x,70,2405,'mangrove_planks')
        b.fill(x,71,2405,x,72,2405,'mangrove_fence')
        b.set(x,73,2405,'stripped_mangrove_log[axis=z]')


def _zao_pool_elbow128(b):
    """样1704、1203的池间三格东北折头。仅收一折，不延长细线跨水。
    直汊另在西边。下廊在南端贴楼接平，不改原上层门窗与折梯。
    """
    # 复廊南尽间与中楼台明之间。相邻三格原已通，补东半段同层地板。
    b.fill(187,69,2407,190,69,2407,'stripped_spruce_log[axis=x]')
    b.fill(191,69,2407,192,69,2407,'polished_andesite')
    b.fill(193,69,2405,193,69,2407,'stone_brick_stairs[facing=west]')
    # 借山柱与台明收住夹口，东侧阶下仍是原岸。上枋不穿旧楼板。
    b.fill(191,74,2407,192,74,2407,'stripped_mangrove_log[axis=x]')
    b.fill(191,75,2407,192,75,2407,'dark_oak_log[axis=x]')
    b.set(192,73,2407,'dark_oak_stairs[facing=west,half=top]')

    post='stripped_mangrove_log'
    beam='dark_oak_log[axis=x]'
    cross='dark_oak_log[axis=z]'
    rail='mangrove_fence'
    slab='deepslate_tile_slab'
    tile='deepslate_tiles'
    # 贴东北角北檐挑出，步面高原北檐一格。六格抱岸枕木仅落在旧干地。
    b.fill(257,69,2396,262,69,2396,beam)
    b.set(257,69,2395,cross)
    b.fill(257,70,2393,265,70,2396,'spruce_planks')
    b.fill(262,70,2391,265,70,2392,'spruce_planks')
    for z in (2393,2396):
        b.fill(257,70,z,265,70,z,'stripped_dark_oak_log[axis=x]')
    for x in (257,261,262,265):
        b.fill(x,70,2391 if x>=262 else 2393,x,70,2396,'stripped_dark_oak_log[axis=z]')
    b.fill(258,70,2396,260,70,2396,'spruce_stairs[facing=north]')
    # 西开三格接原檐，东端临水折北，外面收槛。池面不立柱，不填台。
    for a,d,z in ((258,261,2393),(263,264,2391),(261,264,2396)):
        b.fill(a,71,z,d,71,z,rail)
    b.fill(257,71,2394,257,71,2395,rail)
    b.fill(265,71,2392,265,71,2395,rail)
    b.set(262,71,2392,rail)
    for x,z in ((257,2393),(257,2396),(262,2393),(262,2391),(265,2391),(265,2396),(261,2396)):
        b.fill(x,71,z,x,73,z,post)
        b.set(x,74,z,'dark_prismarine')
    for z in (2393,2396):
        b.fill(257,74,z,265,74,z,beam)
    b.fill(262,74,2391,265,74,2391,beam)
    for x in (257,261,262,265):
        b.fill(x,74,2391 if x>=262 else 2393,x,74,2396,cross)
    # 借旧北檐两端的通枋反挑。两榀拉枋向北伸出，折段两头由立木收住。
    for x in (257,261,262):
        b.set(x,74,2397,cross)
        b.set(x,75,2397,'stripped_spruce_log[axis=z]')
    b.set(262,74,2398,'dark_oak_stairs[facing=north,half=top]')
    b.set(264,73,2396,'stripped_mangrove_log[axis=x]')
    b.set(263,73,2396,'mangrove_stairs[facing=east,half=top]')
    for x,d in ((258,'west'),(261,'east'),(263,'west'),(264,'east')):
        z=2393 if x<262 else 2391
        b.set(x,73,z,'mangrove_stairs[facing='+d+',half=top]')
    for x,z in ((257,2394),(265,2392),(265,2395)):
        b.set(x,73,z,'dark_oak_stairs[facing='+('south' if z==2395 else 'north')+',half=top]')
    # 干岸枕木会触发模型补岸。只标回底图中本为水的十二格，保留原岸与水下剖面。
    for z,a,c in ((2393,257,257),(2394,259,262),(2395,261,264),
                  (2396,263,264),(2397,264,264)):
        b.water(a,z,c,z)
    # 两段低卷棚在转角交接。靠旧屋的一坡收进其北檐下，原翘角保留。
    for x in range(256,267):
        if x>=260:b.set(x,75,2392,slab)
        b.set(x,75,2393,'deepslate_tile_stairs[facing=south]')
        b.fill(x,75,2394,x,75,2395,tile)
        b.fill(x,76,2394,x,76,2395,slab)
        b.set(x,75,2396,'deepslate_tile_stairs[facing=north]')
    for z in range(2390,2395):
        b.set(262,75,z,'deepslate_tile_stairs[facing=east]')
        b.fill(263,75,z,264,75,z,tile)
        b.fill(263,76,z,264,76,z,slab)
        b.set(265,75,z,'deepslate_tile_stairs[facing=west]')
        b.set(266,75,z,slab)
    for x in (262,265):
        b.set(x,75,2390,tile)
        b.set(x,76,2390,'polished_deepslate_slab')
    b.set(259,74,2394,'lantern[hanging=true]')


def _zao_kuangran59(b):
    """旷然堂五楹。前院环线到门屋两山为止，通廊口及木作据地盘、复原画推拟。"""
    # 西廊落差与东廊错柱分别处理。东路在柱西侧转身，不裁去相邻屋的山柱。
    b.fill(128,70,2422,130,70,2422,'stone_brick_stairs[facing=north]')
    b.set(169,70,2422,'stone_brick_stairs[facing=north]')
    b.fill(169,70,2423,170,70,2423,'air')
    # 院南小门原两侧为整片山墙，廊地却已齐阶。保留角柱、外山上半、正面门扇。
    for x in (142,154):
        b.fill(x,70,2439,x,73,2441,'air')
        b.fill(x,74,2438,x,74,2442,'dark_oak_log[axis=z]')
        b.fill(x,69,2439,x,69,2441,'stripped_spruce_log[axis=z]')
        for z in (2438,2442):
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,73,z,'stripped_mangrove_log')
    # 前院廊外侧低朱槛、内侧留空，靠柱处设望板，四正通口均不加横槛。
    for x in (127,172):
        for z in range(2425,2440):
            if z in (2429,2434):continue
            b.set(x,70,z,'mangrove_fence')
        for z in ((2423,2429,2434) if x==127 else (2424,2429,2434)):
            b.fill(x,73,z+1,x,73,z+3,'stripped_mangrove_log[axis=z]')
    for x,u in ((130,140),(156,169)):
        for i in range(x,u+1):
            if i not in (135,163):b.set(i,70,2442,'mangrove_fence')
        b.fill(x,73,2442,u,73,2442,'stripped_mangrove_log[axis=x]')
    # 正堂分五间，明间前门保留中间五格通路，四次梢间分朱格和下槛。
    for x in (145,151):
        b.set(x,71,2416,'mangrove_planks')
        b.fill(x,72,2416,x,74,2416,'mangrove_fence')
        b.set(x,75,2416,'stripped_mangrove_log[axis=z]')
    for lo,hi in ((129,135),(137,142),(154,159),(161,167)):
        b.fill(lo,72,2417,hi,72,2417,'mangrove_planks')
        b.fill(lo,75,2417,hi,75,2417,'mangrove_fence')
        b.fill(lo,76,2417,hi,76,2417,'stripped_mangrove_log[axis=x]')
        for x in (lo+1,hi-1):
            b.fill(x,73,2417,x,74,2417,'stripped_mangrove_log')
        b.fill(lo,76,2420,hi,76,2420,'stripped_mangrove_log[axis=x]')
    # 中阶两侧各按原柱列收头，不碰中间额位。
    for x in (136,143,153,160):
        b.fill(x,77,2419,x,77,2421,'dark_oak_log[axis=z]')
        b.set(x,76,2421,'dark_oak_stairs[half=bottom,facing=north]' if x in (136,160) else 'dark_oak_stairs[half=top,facing=north]')
    _zao_returns189(b)


def _zao_returns189(b):
    """藻园西院廊槛回角、东池西北折屋。接续既有柱格，阶、托木及收檐为工艺推拟。"""
    # G225 一侧的廊口在柱、槛间，原地差一整级。西边原土径、北墙头下的小径照留。
    b.set(126,68,2424,'andesite')
    b.set(126,69,2424,'polished_andesite_slab')
    # G222 西廊与门屋西段的外角。两旧檐柱 (127,2440)、(129,2442) 均不移。
    b.fill(127,68,2441,128,68,2442,'andesite')
    b.fill(127,69,2441,128,69,2442,'stone_bricks')
    b.set(127,70,2442,'smooth_stone')
    b.fill(127,71,2442,127,72,2442,'stripped_mangrove_log[axis=y]')
    b.set(127,73,2442,'dark_prismarine')
    for x,z,axis in ((127,2441,'z'),(128,2442,'x')):
        b.set(x,70,z,'mangrove_fence')
        b.set(x,73,z,'stripped_mangrove_log[axis='+axis+']')
        b.set(x,74,z,'dark_oak_log[axis='+axis+']')
    b.set(127,74,2442,'dark_oak_log[axis=z]')
    b.fill(127,75,2441,128,75,2442,'deepslate_tiles')
    b.set(128,76,2441,'deepslate_tile_slab')
    b.fill(126,75,2441,126,75,2443,'deepslate_tile_slab')
    b.fill(127,75,2443,128,75,2443,'deepslate_tile_slab')
    # G227 西折廊的三格横穿口。托木贴住柱枋，垂带只压陆侧已铺砖的两肩。
    for z,d in ((2389,'north'),(2393,'south')):
        b.fill(199,68,z,200,68,z,'polished_andesite')
        b.set(198,69,z,'polished_andesite_slab')
        b.set(200,73,z+(1 if d=='north' else -1),'mangrove_stairs[half=top,facing='+d+']')
    # 西折南柱和东南角栏柱，台沿下原有厚石层。只换台内顶层土芯，不动水下及挑木。
    for x in (206,218):
        b.set(x,68,2396,'polished_andesite')


def _east_tower60(b):
    """大东门。样式房一册图71、72、91。台基不移，两层同分七间，中间三路落阶。"""
    from timber import _Frame
    t=_Frame(b,5088,1486,'e')
    # 图91全长73像素，南北对折，距外山约9.5、19、29.5像素。
    # 以既有两山为界，两侧次间外柱各外移一格。保留中路、层高和楼梯位置。
    log='stripped_mangrove_log'
    red='mangrove_planks'
    for f in (71,79):
        for side in (-1,1):
            t.f(12*side,f+6,-6,12*side,f+6,6,'air')
            t.f(13*side,f+6,-6,13*side,f+6,6,t.beam(log,1))
            v=side*7
            # 由新柱承担挑枋。原来内缩一格的短挑和梁头一并移走。
            for s in (-1,1):
                t.f(11*s,f+5,8*side,14*s,f+6,8*side,'air')
                t.s(12*s,f+6,9*side,'air')
                # 仅复位柱上的挑件，不重画已经盖瓦的通檐枋。
                t.s(13*s,f+5,8*side,'chiseled_sandstone')
                t.s(13*s,f+6,8*side,'cyan_terracotta')
                for d in (-1,1):
                    t.s(13*s+d,f+6,8*side,t.stairs('dark_prismarine',1 if d>0 else 3,True))
                t.s(13*s,f+6,9*side,t.stairs('dark_oak',2 if side>0 else 0,True))
            for s in (-1,1):
                # 旧模型每翼第二跨上留窗格、下面三格全空。补成落槛窗，通行只在正中三间。
                t.f(12*s,f,v,12*s,f+4,v,'air')
                t.s(13*s,f,v,'smooth_quartz')
                t.f(13*s,f+1,v,13*s,f+4,v,'red_terracotta')
                for start in (14,21):
                    t.f(s*start,f,v,s*(start+5),f,v,'stone_bricks' if f==71 else red)
                    t.f(s*start,f+1,v,s*(start+5),f+1,v,t.beam(log))
                    t.f(s*start,f+2,v,s*(start+5),f+3,v,'white_stained_glass_pane')
                    t.f(s*start,f+4,v,s*(start+5),f+4,v,'mangrove_fence')
                    for j in (start+1,start+4):
                        t.f(s*j,f+2,v,s*j,f+4,v,log)
                # 两道副门上置短横枋，楼上同处改成凭栏开口，仍能隔着引河向东看。
                t.f(6*s,f+4,v,12*s,f+4,v,t.beam(log))
                if f==79:
                    t.f(6*s,79,v,12*s,79,v,t.beam(log))
                    for j in (6,12):
                        t.f(j*s,80,v,j*s,82,v,red)
                    t.f(7*s,83,v,11*s,83,v,'mangrove_fence')
                    t.f(4*s,79,v,4*s,83,v,log)
                    t.f(4*s,80,6*side,4*s,82,6*side,'mangrove_fence')
                    t.s(4*s,79,6*side,red)
                    t.s(4*s,83,6*side,log)
                for u in (5,13,20):
                    t.s(u*s,f+5,6*side,t.stairs('dark_oak',2 if side<0 else 0,True))
            # 前后阶头同高。中路、副路以平石收口，横向通行处不另设高槛。
            if f==71:
                t.f(-3,70,v,3,70,v,'smooth_stone')
                for s in (-1,1):
                    t.f(7*s,70,v,11*s,70,v,'smooth_stone')
    # 只在东口收扇。五格次门、七格中门与踏道同心，背侧门道不重复设扇。
    for s in (-1,1):
        for u,depth in ((4,4),(6,3),(12,3)):
            i=u*s
            t.f(i,71,8-depth,i,74,7,red)
            t.f(i,71,8-depth,i,71,7,t.beam(log,1))
            t.f(i,74,8-depth,i,74,7,t.beam(log,1))
            t.f(i,72,8-depth,i,73,8-depth,'stripped_dark_oak_log')
            t.s(i,75,7,log)
    # 模板按整数向下取整，旧北副阶偏向中路一格。调到新开口正中。
    for side in (-1,1):
        for j in (9,10):
            v=side*j
            t.f(6,69,v,11,70,v,'air')
            t.f(7,69,v,11,79-j,v,'smooth_stone')
            t.f(8,79-j,v,10,79-j,v,t.stairs('stone_brick',2 if side>0 else 0))
    # 北端原有两格宽楼梯贴山而上，楼板缺口两边添护木，东面留落脚。
    # 旧踏步抬脚时最窄处仅两格。楼口往西让一格，护木同退。
    b.fill(5086,78,1460,5086,78,1461,'air')
    b.fill(5085,79,1460,5085,79,1462,'dark_oak_fence')
    b.fill(5086,79,1462,5090,79,1462,'dark_oak_fence')
    for x,z in ((5085,1462),(5090,1462)):
        b.set(x,79,z,log)
        b.set(x,80,z,'dark_oak_slab')
    # 楼上两道横梁之间压短枋。吊灯不落在门口视轴或梯首上。
    for z in (1473,1499):
        for x in (5084,5092):
            b.set(x,84,z,'lantern[hanging=true]')
            b.set(x,76,z,'lantern[hanging=true]')


def _east_court60(b):
    """图91南房后部 v1959 另见墨线，v1962 后墙不动。只表横架，不判为后廊或整道隔墙。"""
    tie='stripped_dark_oak_log'
    for x in (5114,5120):
        # 原有两段短隔贴后墙。收头处落柱，柱后留一格转身，保持中间透通。
        b.fill(x,70,1527,x,73,1527,'air')
        b.set(x,70,1526,'polished_andesite')
        b.fill(x,71,1526,x,74,1526,'stripped_spruce_log')
    for lo,hi in ((5108,5114),(5114,5120),(5120,5127)):
        b.fill(lo+1,69,1526,hi-1,69,1526,'polished_andesite')
        b.fill(lo+1,74,1526,hi-1,74,1526,tie+'[axis=x]')
        for x in (lo+1,hi-1):
            b.set(x,73,1526,'dark_oak_stairs[facing='+('west' if x==lo+1 else 'east')+',half=top]')
    # 两屋分格不同，窗内侧的槛板、压边随各间收头，侧面仍可横走前廊。
    for cols,z,step in (((5107,5113,5120,5127),1453,1),((5108,5114,5120,5127),1516,-1)):
        for lo,hi in (cols[:2],cols[2:]):
            b.fill(lo+1,71,z-step,hi-1,71,z-step,'spruce_slab[type=top]')
            for x in (lo+1,hi-1):
                b.set(x,70,z-step,'dark_oak_stairs[facing='+('south' if step>0 else 'north')+',half=top]')
            b.fill(lo+1,74,z+step,hi-1,74,z+step,tie+'[axis=x]')
            b.fill(lo+1,69,z+3*step,hi-1,69,z+3*step,'polished_andesite')
        for x in cols:
            b.set(x,70,z+3*step,'smooth_stone')
            b.set(x,74,z+2*step,'dark_oak_stairs[facing='+('south' if step<0 else 'north')+',half=top]')
            b.set(x,74,z+4*step,'dark_oak_stairs[facing='+('north' if step<0 else 'south')+',half=top]')
        # 后墙与门前墙保持原位。北房前檐复线较明，只加通长压条，不拉长进深。
        if step>0:
            for lo,hi in zip(cols,cols[1:]):
                b.fill(lo+1,69,z+2,hi-1,69,z+2,'smooth_stone')


def _east_beyond139(b):
    """图七一、七二、九一及故宫书00005462。只接大东门引河桥外堤，远处大石桥另计。"""
    # 桥东南低岸旁原有一条高出两格的土棱。留原贴水踏面，削去棱顶一层，
    # 依现岸承接两次高差。岸石、松土和退台均为适应模型坡面的处理。
    # 与旧桥头一致，给踏面指定干地标高。Y68 的空气指令不会退土。
    b.land(5174,1498,5175,1504,67)
    b.land(5176,1498,5178,1499,67)
    for z in range(1498,1505):
        if z>=1500:
            b.set(5175,67,z,'gravel' if z in (1501,1503) else 'grass_block')
        if z>=1503:
            b.set(5174,67,z,'andesite_stairs[facing=east]')
        else:
            b.set(5174,67,z,('andesite','gravel','grass_block','andesite','coarse_dirt')[z-1498])
    # 上一级错向桥头，不将坡面铺平。低台顺着岸脚转向。
    for z in (1498,1499):
        for x,m in enumerate(('andesite','gravel','coarse_dirt','andesite'),5175):
            b.set(x,67,z,m if z==1499 else ('gravel' if x==5178 else 'coarse_dirt'))
        b.set(5179,68,z,'andesite_stairs[facing=east]')
    # 北岸自原低台向北抬一步，折东接桥头外沿，旧踏面不动。
    b.land(5175,1474,5175,1474,67)
    b.set(5175,67,1474,'andesite_stairs[facing=north]')
    b.set(5176,68,1474,'andesite_stairs[facing=east]')

    # 东引道在原路幅内由铺石转散土。图上只取两桥相对的方向，不推远路宽度。
    for x in range(5201,5213):
        span=(6,6,5,5,5,5,4,4,4,3,3,3)[x-5201]
        for offset in range(-6,7):
            k=abs(offset)
            if x>=5210 and k>=5214-x+(offset>0) and (x+offset)%3!=1:
                mat='grass_block'
            elif k>span:
                mat='coarse_dirt' if k==span+1 and (x+offset)%3 else 'grass_block'
            elif k==span:
                mat='andesite' if x<5207 else 'coarse_dirt'
            elif x<5206+(4-k)//2+(offset>0):
                continue
            elif x<5210 and (x+offset)%3:
                mat='andesite'
            elif k<2 and x>=5210:
                mat='packed_mud'
            else:
                mat='gravel' if (x+offset*2)%5<3 else 'coarse_dirt'
            b.set(x,68,1486+offset,mat)


def _east_bridge60(b):
    """图91门桥两端沿岸放宽，西端略收。保留原台脚、水面和通路，台外余石降成收边。"""
    # 以两帮线心量，中间约15、门侧约25、东侧约27。台脚未随上层移位。
    widths=(9,9,9,8,8,8,7,7,7,6,6)
    was=(10,10,10,9,9,8,8,8,7,7,6)
    for j,w in enumerate(widths[:-1]):
        x=5142+j
        y=68+min(3,j)
        for s in (-1,1):
            for k in range(6,was[j]+1):
                z=1486+s*k
                b.fill(x,y+1,z,x,73,z,'air')
                if k>w:
                    b.set(x,y,z,'polished_andesite_slab')
                elif k>=widths[j+1]:
                    b.set(x,y,z,'polished_andesite')
                    if j in (0,4,8) and k==w:
                        b.set(x,y+1,z,'smooth_stone')
                        b.set(x,y+2,z,'smooth_stone_slab')
                    elif 1<=j<=3:
                        b.set(x,y+1,z,'polished_andesite_stairs[facing=east]')
                    else:
                        b.set(x,y+1,z,'andesite_wall')
                elif 1<=j<=3:
                    b.set(x,y,z,'stone_brick_stairs[facing=east]')
                else:
                    b.set(x,y,z,'smooth_stone')


def _northwest_frames61(b):
    """样098-3西北门内外两道，明间阔于次间。按两山净轴归一化，不外推绝对丈尺。"""
    across='stripped_mangrove_log[axis=z]'
    tie='stripped_mangrove_log[axis=x]'
    red='mangrove_planks'
    for x,w,d in ((32,5,1),(72,4,-1)):
        for side in (-1,1):
            old=596+3*side
            z=596+w*side
            # 抽换原分间梁及脊下短柱。只动木作所在格，保持两山和原瓦面。
            b.fill(x-3,75,old,x+3,75,old,'air')
            b.fill(x-4,75,z,x+4,75,z,tie)
            for a,h in ((-2,76),(2,76),(-1,77),(1,77),(0,76),(0,77)):
                b.set(x+a,h,old,'air')
                b.set(x+a,h,z,'red_terracotta' if not a else tie)
            for face in (-1,1):
                p=x+4*face
                b.fill(p,70,596+side,p,73,596+side*8,'air')
                b.fill(p,75,596+side,p,75,596+side*8,across)
                # 挑头与灯随柱走，翼间缩为矮槛夹扇。灯下不落门槛。
                b.set(p+2*face,75,old,'air')
                b.set(p+face,74,old,'air')
                b.set(p+face,73,old,'air')
                b.fill(p+face,75,596+side,p+face,75,596+8*side,'air')
                b.set(p,70,z,'smooth_quartz')
                b.fill(p,71,z,p,73,z,'red_terracotta')
                b.set(p,75,z,tie)
                b.set(p+face,74,z,'chiseled_sandstone')
                b.set(p+face,75,z,'cyan_terracotta')
                for j in (-1,1):
                    b.set(p+face,75,z+j,'dark_prismarine_stairs[half=top,facing='+('north' if j<0 else 'south')+']')
                b.set(p+2*face,75,z,'dark_oak_stairs[half=top,facing='+('east' if face<0 else 'west')+']')
                b.set(p+face,73,z,'lantern[hanging=true]')
                for i in range(w+1,9):
                    v=596+side*i
                    b.set(p,70,v,'stone_bricks')
                    b.set(p,71,v,across)
                    b.set(p,72,v,'white_stained_glass_pane')
                    b.set(p,73,v,'mangrove_fence')
                b.set(p,72,596+7*side,red)
                b.set(p,73,596+7*side,red)
                # 西门台阶加宽到七格，内门保留五格，与收扇后通过的净宽相同。
                for i in range(3,w-1):
                    b.set(p+2*face,69,596+side*i,'stone_brick_stairs[facing='+('east' if face<0 else 'west')+']')
                for i in range(1,w-1):
                    b.set(p+face,69,596+side*i,'smooth_stone')
            # 图73门内短纵画取在进深中部。留五、七格中路。扇向与颜色推定。
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,74,z,'stripped_dark_oak_log')
            v=z-side
            for i in range(w-1):
                u=x+d*i
                b.fill(u,70,v,u,73,v,red)
                b.set(u,70,v,tie)
                b.set(u,73,v,tie)
                if i==w-2:
                    b.fill(u,71,v,u,72,v,'stripped_dark_oak_log')
            b.set(x,74,v,'dark_oak_stairs[facing='+('south' if side<0 else 'north')+',half=top]')
        b.fill(x,74,596-w+2,x,74,596+w-2,across)
        for i in range(2-w,w-1):
            b.set(x,69,596+i,'smooth_stone')


def _northwest_sides61(b):
    """图71、73、90夹院横墙中段各有短框。按晚图向院内收，南北两组门扇开启供游览。"""
    beam='stripped_dark_oak_log[axis=x]'
    for sign in (-1,1):
        z=596+20*sign
        # 外垣高于内夹墙。收回嵌进高墙的内墙檐片，门屋本身的整瓦侧檐保留。
        b.fill(31,74,596+10*sign,33,75,z+sign,'red_terracotta')
        b.fill(31,76,596+11*sign,33,76,596+11*sign,'red_terracotta')
        # 不加房进深，沿原墙约十二格宽，向内两步设短檐。
        for x in range(46,59):
            b.fill(x,68,z+sign,x,68,z-3*sign,'stone_bricks' if x in (46,58) else 'polished_andesite')
            b.set(x,74,z+sign,'air')
            b.set(x,74,z-sign,'air')
            b.set(x,75,z,'air')
            b.fill(x,74,z,x,74,z-2*sign,'dark_oak_planks')
            b.set(x,75,z-sign,'deepslate_tiles')
            b.set(x,76,z-sign,'deepslate_tile_slab')
            b.set(x,75,z,'deepslate_tile_stairs[facing='+('south' if sign<0 else 'north')+']')
            b.set(x,75,z-2*sign,'deepslate_tile_stairs[facing='+('north' if sign<0 else 'south')+']')
            for j in (1,-3):
                b.set(x,74,z+j*sign,'deepslate_tile_slab[type=top]')
        for x in (46,49,55,58):
            b.set(x,69,z-2*sign,'polished_andesite')
            b.fill(x,70,z-2*sign,x,73,z-2*sign,'stripped_dark_oak_log')
            b.fill(x,74,z,x,74,z-2*sign,'dark_oak_log[axis=z]')
        for x in (46,58):
            b.fill(x,69,z-sign,x,73,z-sign,'red_terracotta')
            b.fill(x,75,z,x,75,z-2*sign,'deepslate_bricks')
        b.fill(47,73,z-2*sign,57,73,z-2*sign,beam)
        b.fill(49,73,z,55,73,z,beam)
        b.fill(50,69,z,54,72,z,'air')
        for x in (49,55):
            b.fill(x,69,z,x,72,z,'stripped_dark_oak_log')
            b.set(x,69,z,'smooth_stone')
            u=50 if x==49 else 54
            b.fill(u,69,z,u,72,z-2*sign,'mangrove_planks')
            b.fill(u,69,z,u,69,z-2*sign,'stripped_mangrove_log[axis=z]')
            b.fill(u,72,z,u,72,z-2*sign,'stripped_mangrove_log[axis=z]')
        for x in (48,56):
            b.set(x,72,z-2*sign,'dark_oak_stairs[half=top,facing='+('east' if x==48 else 'west')+']')
        # 红墙不另题额。中路铺砖在门内收头。
        b.fill(51,68,z-4*sign,53,68,z-6*sign,'stone_bricks')


def _northwest_court61(b):
    """样1704、1203两列北屋后，另有通长横线与东折。围出墙脚夹道，不添第三排房。"""
    # 后檐距墙六格。北侧地势有一级升降，石脚埋到原土，东头不占X96的路。
    for x in range(72,96):
        b.fill(x,68,546,x,69,546,'stone_bricks')
        b.fill(x,70,546,x,72,546,'white_terracotta')
        b.set(x,73,546,'deepslate_tiles')
        b.set(x,74,546,'deepslate_tile_slab')
        b.set(x,73,545,'deepslate_tile_slab[type=top]')
        if x not in (72,95):
            b.set(x,73,547,'deepslate_tile_slab[type=top]')
    for x in (72,95):
        for z in range(547,552):
            b.fill(x,68,z,x,69,z,'stone_bricks')
            b.fill(x,70,z,x,72,z,'white_terracotta')
            b.set(x,73,z,'deepslate_tiles')
            b.set(x,74,z,'deepslate_tile_slab')
        b.set(x,69,551,'polished_andesite')
        b.set(x,73,551,'stripped_spruce_log[axis=z]')
    b.fill(72,68,552,72,69,559,'stone_bricks')
    b.fill(72,70,552,72,72,559,'white_terracotta')
    b.fill(72,73,552,72,73,559,'deepslate_tiles')
    b.fill(72,74,552,72,74,559,'deepslate_tile_slab')
    # 窄段不命名作值房。按两格宽小过道处理，梯石不与前排错动。
    for z,t,face in ((552,551,'south'),(560,561,'north')):
        b.fill(74,70,z,75,72,z,'air')
        b.fill(74,73,z,75,73,z,'stripped_dark_oak_log[axis=x]')
        b.fill(74,69,t,75,69,t,'stone_brick_stairs[facing='+face+']')
    b.fill(74,70,555,74,70,557,'air')
    b.fill(74,69,552,75,69,560,'polished_andesite')
    b.fill(74,68,549,93,68,549,'stone_bricks')
    b.fill(74,68,550,75,68,550,'stone_bricks')
    b.fill(76,70,554,76,70,558,'polished_andesite')
    b.fill(76,71,555,76,72,557,'spruce_fence')
    # 退进西山留下的狭口与南排前檐相接，不引申为另有门楼。
    b.fill(73,68,576,77,68,577,'polished_andesite')
    for x in (73,77):
        b.set(x,69,577,'polished_andesite')
        b.fill(x,70,577,x,73,577,'stripped_spruce_log')
    b.fill(73,73,577,77,73,577,'stripped_dark_oak_log[axis=x]')
    b.fill(73,74,577,77,74,577,'deepslate_tiles')
    b.fill(73,75,577,77,75,577,'deepslate_tile_slab')
    for z in (576,578):
        b.fill(73,74,z,77,74,z,'deepslate_tile_slab[type=top]')
    for x in (74,76):
        b.set(x,72,577,'spruce_stairs[half=top,facing='+('west' if x==74 else 'east')+']')
    # 三间的西山退入。两排院内各按原柱间配下槛、压边与承架，不移正中脚线。
    for z,cols,door in ((560,(76,81,86,91,95),81),(577,(78,83,89,95),83)):
        for l,r in zip(cols,cols[1:]):
            if l==door:
                b.fill(l+1,69,z,r-1,69,z,'smooth_stone')
                continue
            b.fill(l+1,70,z,r-1,70,z,'stripped_spruce_log[axis=x]')
            b.fill(l+1,71,z-1,r-1,71,z-1,'spruce_slab[type=top]')
            for x in (l+1,r-1):
                b.set(x,70,z-1,'dark_oak_stairs[facing=south,half=top]')
            b.fill(l+1,73,z,r-1,73,z,'spruce_fence')
        for x in cols:
            b.fill(x,74,z-1,x,74,z-7,'stripped_dark_oak_log[axis=z]')
            for t in (z-1,z-7):
                b.set(x,73,t,'dark_oak_stairs[half=top,facing='+('south' if t==z-1 else 'north')+']')
        # 恢复原来梁下的吊灯。灯钩上有整根横木。
        for x in (cols[1],cols[-2]):
            b.set(x,73,z-4,'lantern[hanging=true]')


def _northwest_deck61(b):
    """图73桥颈两横界、两岸放脚。木铺板与木栏是展示推定，不更改台脚或水层。"""
    # 北侧低岸在 Z577 有一道单格草坎。从原岸脚走半级，绕过草坎，避免整地将坎挤到北邻。
    b.fill(17,67,578,18,67,578,'andesite_slab')
    # 保留两岸石踏道与翼栏。在X6和18之间横铺板，石枕间以边梁收住。
    for x in range(7,18):
        b.fill(x,69,593,x,69,599,'stripped_spruce_log[axis=z]' if x in (7,17) else 'spruce_planks')
        for z in (592,600):
            b.set(x,69,z,'stripped_dark_oak_log[axis=x]')
            if x in (7,12,17):
                b.set(x,70,z,'stripped_dark_oak_log')
                b.set(x,71,z,'dark_oak_slab')
            else:
                b.set(x,70,z,'spruce_fence')
    for x in (6,18):
        b.fill(x,69,593,x,69,599,'polished_andesite')
        b.fill(x,68,592,x,68,600,'stone_bricks')


def _northwest_bend61(b):
    """图73与图90。北外河西弯以东另有一处南北过河，与西北门正面东西向的桥分开。"""
    # 原横、纵墙相压时，外角少一个墙身和四格墙脚，内沿石条也被檐片截断。
    b.fill(30,68,90,31,69,91,'stone_bricks')
    b.set(31,70,91,'polished_andesite')
    b.fill(31,71,91,31,76,91,'red_terracotta')
    for x,z in ((31,91),(32,94),(33,94)):
        b.set(x,77,z,'stone_bricks')
        b.set(x,78,z,'deepslate_tiles')
    b.fill(30,77,90,31,77,90,'polished_deepslate_slab[type=top]')
    b.set(30,77,91,'polished_deepslate_slab[type=top]')
    # 旧图位置离墙角有差，偏向咸丰末位置并退到弯后直段。两岸窄桥留平顺出入。
    # 石脚止于干岸。两道横界之间不推定有墩，不在水上低层落块。
    for z in range(38,72):
        j=min(z-38,71-z)
        w=(5,5,5,4,4,3)[min(j,5)]
        slope='south' if z<=54 else 'north'
        top=68+min(2,max(0,j-2))
        for x in range(46-w,47+w):
            d=abs(x-46)
            if j<=5:
                b.fill(x,66,z,x,top-1,z,'stone_bricks')
                b.set(x,67,z,'polished_andesite')
                if d>=w or (j in (2,4) and d==w-1):
                    b.set(x,top,z,'polished_andesite')
                    b.set(x,top+1,z,'andesite_wall')
                elif j in (3,4):
                    b.set(x,top,z,'stone_brick_stairs[facing='+slope+']')
                else:
                    b.set(x,top,z,'smooth_stone' if j<5 else 'polished_andesite')
            elif d==3:
                b.set(x,70,z,'stripped_dark_oak_log[axis=z]')
                b.set(x,71,z,'spruce_fence')
            else:
                b.set(x,70,z,'stripped_spruce_log[axis=x]' if z in (44,65) else 'spruce_planks')
        for side in (-1,1):
            x=46+w*side
            if j in (0,5):
                b.set(x,top+1,z,'smooth_stone')
                b.set(x,top+2,z,'smooth_stone_slab')
            if j in (10,15):
                b.set(x,71,z,'stripped_dark_oak_log')
                b.set(x,72,z,'dark_oak_slab')


def _qian_north62(b):
    """图38样067-1及图91。以蒨园东南墙门为准。西北垂花门在别处。"""
    # 轴距 16，次间各四。保留原台和灰瓦顶。调整栿、榫头、檐柱和中缝后再安两扇。
    x,z=3902,2047
    post='stripped_mangrove_log'
    long=post+'[axis=x]'
    cross='dark_oak_log[axis=z]'
    short='stripped_dark_oak_log[axis=x]'
    for s in (-1,1):
        a=x+s*4
        b.fill(x+3*s,75,z-2,x+3*s,75,z+2,'air')
        b.fill(x+3*s,76,z-1,x+3*s,76,z+1,'air')
        b.fill(a,76,z-1,a,76,z+1,cross)
        b.fill(a,75,z-3,a,75,z+3,cross)
        b.set(a,76,z,post)
        b.set(a,70,z,'polished_andesite')
        b.fill(a,71,z,a,74,z,post)
        # 明间在进深中线上有横断。只表现门框和推开的板扇，扇向推定。
        p=x+s*3
        b.fill(p,70,z,p,73,z+2,'mangrove_planks')
        b.fill(p,70,z,p,70,z+2,cross)
        b.fill(p,73,z,p,73,z+2,cross)
        b.fill(p,71,z+2,p,72,z+2,post)
        b.set(p,74,z+1,'dark_oak_stairs[half=top,facing=north]')
        # 主墙与夹道墙不同高，低瓦在外垣前止住。
        for j in range(9,16):
            u=x+s*j
            c=2047 if u<=3911 else 2048
            b.fill(u,71,c-1,u,75,c+1,'red_terracotta')
            b.fill(u,70,c-1,u,70,c+1,'polished_andesite')
            if j>=11:b.fill(u,76,c-1,u,76,c+1,'red_terracotta')
        for j in (-1,1):
            v=z+3*j
            face='south' if j<0 else 'north'
            b.fill(x+s,70,v,x+7*s,73,v,'air')
            b.fill(x+s,74,v,x+7*s,74,v,'cyan_terracotta')
            b.fill(x+s,75,v,x+3*s,75,v,'dark_oak_log[axis=x]')
            b.fill(x+5*s,75,v,x+7*s,75,v,'dark_oak_log[axis=x]')
            b.fill(x+2*s,73,v+j,x+5*s,75,v+j,'air')
            b.fill(x+2*s,75,v+2*j,x+4*s,75,v+2*j,'air')
            # 外侧次间下槛上棂。门侧用板，采光口留在两边。
            b.set(a,70,v,'smooth_stone')
            b.fill(a,71,v,a,73,v,post)
            b.set(a,74,v,'stripped_dark_oak_log')
            for k in (5,6,7):
                u=x+s*k
                b.set(u,70,v,'stone_bricks')
                b.set(u,71,v,long)
                b.set(u,72,v,post if k==6 else 'white_stained_glass_pane')
                b.set(u,73,v,'dark_oak_fence')
            b.set(a,75,v+j,'cyan_terracotta')
            b.set(a,74,v+j,'dark_oak_planks')
            b.set(a,73,v+j,'lantern[hanging=true]')
            b.set(a,75,v+2*j,'dark_oak_stairs[half=top,facing='+face+']')
            for k in (-1,1):
                b.set(a+k,75,v+j,'dark_oak_stairs[half=top,facing='+('east' if k<0 else 'west')+']')
            b.fill(x,74,v,x+s*2,74,v,'blue_terracotta')
            b.fill(x,69,v,x+s*2,69,v,'polished_andesite')
    b.fill(x-4,74,z,x+4,74,z,short)
    for j in (-1,1):
        b.fill(x-2,69,z+j,x+2,69,z+j,'smooth_stone')
    b.fill(x-2,69,z,x+2,69,z,'polished_andesite')


def _qian_court62(b):
    """图91与图93。桥分前后两道墙门。撤去旧北岸小门，桥南另起，在河段两端留过水口。"""
    # 仅撤原夹墙南回头、零散短墙和第二门屋。原铺路与陆地约束在 Y68，不能误撤。
    for x in range(3884,3921):
        for z in range(2058,2075):
            for y in range(69,82):
                b.blocks.pop((x,y,z),None)
    # 原墙在主墙脚下 Y70 仍有露白小段。靠地过渡用石条，檐不入主墙。
    def pier(x,z,h,axis):
        b.fill(x,68,z,x,69,z,'stone_bricks')
        b.fill(x,70,z,x,h-1,z,'white_terracotta')
        b.set(x,h,z,'deepslate_tiles')
        b.set(x,h+1,z,'deepslate_tile_slab')
        for j in (-1,1):
            u,v=(x+j,z)if axis=='z' else (x,z+j)
            b.set(u,h,v,'deepslate_tile_slab[type=top]')
    for s in (-1,1):
        u=3902+s*14
        for z in range(2051,2076):
            pier(u,z,74,'z')
        # 两侧短框贴墙而设，仅作墙龛式木隔，不借它们另开通往主园的门。
        start=2051 if s<0 else 2057
        for z in range(start,start+7):
            p=u-s
            b.set(p,68,z,'stone_bricks')
            b.set(p,69,z,'polished_andesite')
            b.set(p,70,z,'stripped_spruce_log[axis=z]')
            if z in (start,start+6):
                b.fill(p,70,z,p,73,z,'stripped_dark_oak_log')
            else:
                b.set(p,71,z,'spruce_trapdoor[half=bottom,open=true,facing='+('east' if s<0 else 'west')+']')
                b.set(p,72,z,'spruce_fence')
            b.set(p,73,z,'stripped_dark_oak_log[axis=z]')
            b.set(u-2*s,74,z,'deepslate_tile_slab')
        for d in range(8,15):pier(3902+d*s,2076,74,'x')
        for z in (2075,2076):
            b.set(u,74,z,'deepslate_tiles')
        b.set(u-s,74,2076,'deepslate_tiles')
        # 平面上夹墙的两纵画到水边，河上是否架墙券无剖面。落在干岸收石台。
        for z in range(2077,2081):
            u=3902+8*s
            cap=73-(z-2077)
            b.fill(u,64,z,u,cap-1,z,'stone_bricks')
            b.set(u,cap,z,'polished_andesite')
            b.set(u,cap+1,z,'stone_brick_slab')
        b.fill(3902+5*s,68,2076,3902+7*s,68,2078,'stone_bricks')
    # 东夹院的外墙南折再回，内底见一短框。只归作小门，不认作值房或铺面。
    for z in range(2050,2061):pier(3924,z,73,'z')
    for x in range(3917,3925):pier(x,2061,73,'x')
    for x,z in ((3917,2061),(3924,2061),(3924,2060),(3923,2061)):
        b.set(x,73,z,'deepslate_tiles')
    b.fill(3917,68,2050,3923,68,2060,'grass_block')
    b.fill(3919,68,2056,3921,68,2063,'andesite')
    for x in range(3918,3923):
        b.fill(x,73,2060,x,73,2062,'dark_oak_planks')
        b.set(x,74,2061,'deepslate_tiles')
        b.set(x,75,2061,'deepslate_tile_slab')
        b.set(x,74,2060,'deepslate_tile_stairs[facing=south]')
        b.set(x,74,2062,'deepslate_tile_stairs[facing=north]')
        if x in (3918,3922):
            b.set(x,69,2061,'polished_andesite')
            b.fill(x,70,2061,x,72,2061,'stripped_dark_oak_log')
        else:
            b.fill(x,69,2061,x,71,2061,'air')
            b.set(x,72,2061,'stripped_spruce_log[axis=x]')
    for x in (3919,3921):
        b.fill(x,69,2060,x,71,2061,'spruce_planks')
    # 夹院短墙的南端让开河槽。石脚外缘可绕过去，不在东夹墙另开门。
    for u,v in ((3909,2081),(3910,2081),(3911,2081),(3911,2080),(3911,2079)):
        b.fill(u,64,v,u,67,v,'stone_bricks')
        b.set(u,68,v,'polished_andesite')
    # 门前十字路与夹院中路分开，地面顺原高程。
    for x in (3898,3906):
        b.fill(x,68,2053,x,68,2077,'stone_bricks')
    for z in (2055,2065,2075):
        b.fill(3899,68,z,3905,68,z,'andesite')


def _q_east_wall66(b):
    """单墙不断，闸孔从梁下过。虎皮石墙、高度与墙帽取一般园墙类例；无精确实测立面。"""
    rough=('stone','andesite','stone','tuff','stone','andesite','stone_bricks','stone','andesite','cobblestone','tuff','andesite')
    # 以形心的三列并集合角，转弯处没有内角空洞，也不让两处滴水互相盖住。
    center=set()
    for x,z,_ in segments(WALLS[4]):
        center.add((x,z))
    def expand(p):
        return {(x+i,z+j) for x,z in p for i in (-1,0,1)for j in (-1,0,1)}
    body=expand(center)
    outer=expand(body)
    def deck(x,z):
        return any(abs(z-Z)<=2*n+1 and abs(x-X)<=6 for X,Z,n in Q_SLUICES66)
    for x,z in sorted(body):
        if not deck(x,z):
            b.fill(x,68,z,x,69,z,'andesite' if (3*x+z)%5 else 'stone_bricks')
        for y in range(70,74):
            h=((x+(y%3))//2)*187+((z-y%2)//2)*577+y*631
            c=rough[(h^(h//73))%len(rough)]
            b.set(x,y,z,c)
        b.set(x,74,z,'stone_bricks')
        b.set(x,75,z,'polished_deepslate'if (x,z)in center else 'polished_deepslate_slab')
        if (x,z)in center:b.set(x,76,z,'deepslate_brick_slab')
    for x,z in sorted(outer-body):
        b.set(x,74,z,'stone_brick_slab[type=top]')
    for x,z,n in Q_SLUICES66:
        # 水面65。每孔净宽三格，孔中不另置板门。梁底68，水面上净空两格。
        # 墙心从梁石上通过。两道闸只数孔，不套用别处砖券形状。
        r=n*2
        b.water(x-9,z-r+1,x+9,z+r-1)
        for u in range(x-4,x+5):
            b.fill(u,68,z-r-1,u,68,z+r+1,'polished_andesite' if (u-x)%2 else 'stone_bricks')
            if abs(x-u)<=2:b.fill(u,69,z-r-1,u,69,z+r+1,'smooth_stone')
            elif abs(x-u)==3:b.fill(u,69,z-r-1,u,69,z+r+1,'stone_brick_slab')
        for j in range(n+1):
            v=z-r+j*4
            for u in range(x-4,x+5):
                b.fill(u,60,v,u,67,v,'stone_bricks')
                if j in (0,n):
                    a=v+(-1 if j==0 else 1)
                    b.fill(u,60,a,u,67,a,'andesite')
                if abs(u-x) in (2,4):b.fill(u,63,v,u,67,v,'polished_andesite')
            for s in (-1,1):
                # 迎水分流，背水收尖，无漂浮压顶、无含水楼梯。
                k=x+s*5
                b.fill(k,60,v,k,65,v,'andesite')
                b.set(k,66,v,'stone_brick_slab')
                if j in (0,n):
                    side=(-1 if j==0 else 1)
                    b.fill(k,60,v+side,k,67,v+side,'stone_bricks')
                    b.set(k,68,v+side,'polished_andesite')
                    for l in range(1,4):
                        u=k+s*l
                        a=v+side*(1+l//2)
                        b.fill(u,60,a,u,66,a,'stone_bricks')
                        b.set(u,67,a,'andesite')
        # 混色止于闸的腰线。隐去木闸启落等不知的设备。
        for s in (-1,1):
            v=z+s*(r+1)
            b.fill(x-2,69,v,x+2,70,v,'polished_andesite')
            b.fill(x-3,69,v,x+3,69,v,'stone_bricks')

def _long_walls66(b):
    """勘察所见的虎皮石、拨檐砖、青灰两坡为园墙常例。临正门原有的瓦面保留。"""
    rng=Random(194074)
    fill=('stone','andesite','tuff','andesite','stone','cobblestone','stone','stone','andesite','stone_bricks')
    def stone(x,y,z):
        h=((x+(y%2))//2)*19577+(z//2)*13357+y*11027
        return fill[(h^(h>>13)^(h>>4))%len(fill)]
    def strip(name,p):
        spine=set()
        prev=None
        for x,z,h in segments(_pixel66(p)):
            if prev and x!=prev[0]and z!=prev[1]:
                spine.add((prev[0],z)if h else(x,prev[1]))
            spine.add((x,z));prev=x,z
        for x,z in sorted(spine):
            if ((x,z)==p[0]or(x,z)==p[-1])and b.get(x,71,z) not in (None,'air'):continue
            if name=='大北门以东外垣' and 2021<=x<=2027:continue
            if name=='太平村西北界' and (2772<=x<=2784 or 2999<=x<=3009):continue
            if name=='绮春园西北山墙' and 3099<=x<=3103:continue
            # 嵌在较高的园墙脚下时续实，保留原有上檐。
            if (b.get(x,71,z)not in (None,'air')and b.get(x,75,z)not in (None,'air')):continue
            b.fill(x,67,z,x,69,z,'andesite'if rng.randrange(5)else'stone_bricks')
            b.set(x,70,z,'polished_andesite' if (x+z)%11==2 else stone(x,70,z))
            for y in (71,72,73):b.set(x,y,z,stone(x,y,z))
            b.set(x,74,z,'stone_bricks')
            b.set(x,75,z,'polished_deepslate')
            b.set(x,76,z,'deepslate_brick_slab')
        for x,z in sorted(spine):
            for i,j in ((1,0),(-1,0),(0,-1),(0,1)):
                u,v=x+i,z+j
                if (u,v)in spine or b.get(u,74,v)not in (None,'air'):continue
                if x==2024 and z<100:continue
                if b.get(x,74,z) not in (None,'air'):
                    b.set(u,74,v,'stone_brick_slab[type=top]')
                if b.get(u,68,v) in (None,'air')and b.get(x,68,z) not in (None,'air')and not (u>5117 and v>=1528):
                    b.set(u,68,v,'andesite')
    for k,p in PAIRS66.items():strip(k,p)
    # 既有外桥到东侧引墙有一条贴墙旧步线。夹道口按北门附属小门类比，
    # 并无实测记录，不另挂历史名称或作左右门的对称复制。
    b.land(2022,86,2027,94)
    for u in range(2021,2029):
        if u==2021:continue
        b.fill(u,68,88,u,68,92,'stone_bricks')
        b.set(u,74,89,'spruce_log[axis=x]')
        b.fill(u,75,88,u,75,90,'deepslate_tiles')
        b.set(u,76,89,'deepslate_bricks')
        b.set(u,77,89,'deepslate_brick_slab')
        for s in (-1,1):
            b.set(u,75,89+s*2,'deepslate_tile_slab')
            b.set(u,74,89+s,'dark_oak_planks')
    for u in (2022,2026):
        b.set(u,69,89,'polished_andesite')
        b.fill(u,70,89,u,73,89,'stripped_dark_oak_log')
        b.fill(u,69,90,u,72,90,'mangrove_planks')
        b.fill(u,74,88,u,74,90,'dark_oak_log[axis=z]')
    for u in (2021,2027):
        if b.get(u,70,89)in (None,'air'):
            b.fill(u,68,89,u,73,89,'andesite')
        if b.get(u,74,89)in (None,'air'):b.set(u,74,89,'stone_bricks')
    # 门东墙首处原与门框仅相触一角，添一列实墙心嵌到门框后的下檐。
    b.fill(2027,68,90,2027,70,90,'andesite')
    b.fill(2027,71,90,2027,73,90,'tuff')
    b.set(2027,74,90,'stone_bricks')
    b.fill(2022,73,89,2026,73,89,'stripped_dark_oak_log[axis=x]')
    b.fill(2023,68,86,2025,68,93,'polished_andesite')
    # 仅换普通长段以往重复的朱色面层。保留门屋、角院、闸梁与各段专门的雕饰和瓦口。
    def ordinary(x,z,h):
        if b.get(x,79,z)!='deepslate_brick_slab':return
        for i in range(-1,2):
            u,v=x+(0 if h else i),z+(i if h else 0)
            if not all(b.get(u,j,v)=='red_terracotta'for j in range(71,77)):continue
            for j in range(71,77):b.set(u,j,v,stone(u,j,v))
    for x,z,h in segments(WALLS[0]):
        if omit59(x,z):continue
        if (x==32 and 122<z<2436 and not 535<z<653)or(z<150 and 666<x<3370 and not 1845<x<2107)or(3520<x<5104 and z<580)or(x>5060 and 564<=z<=2200 and not 1420<z<1552 and not 748<z<850):
            ordinary(x,z,h)
    for z in (*range(140,532),*range(630,2450)):
        for y in range(70,74):
            if b.get(72,y,z)=='red_terracotta':b.set(72,y,z,stone(72,y,z))
    for x,z,h in segments(WALLS[1]):
        if 2215<=x<=3163 and z<2048 or 3433<=x<=3865 and z<2050:ordinary(x,z,h)


def _dock66(b):
    """图册588文件101黄签船坞。样1309摹图同区题船坞，早图与改准底水形有变。
    依坞南北长框、两岸成列小格，直口通水，两端不加落地门坎；柱距、脊式和板岸为推拟。
    """
    from timber import _Frame,_roof
    x,z=2999,2182
    t=_Frame(b,x,z,'w')
    cols=(-20,-12,-4,4,12,20)
    # 顺水看，下层两道石岸之间是净水，上层木缘内收，夏日停船可由东侧踏石登岸。
    b.water(2993,2161,3005,2202)
    for u in range(-20,21):
        for s in (-1,1):
            t.f(u,64,7*s,u,66,7*s,'stone_bricks')
            t.s(u,67,s*7,'polished_andesite')
            t.f(u,68,s*6,u,68,s*11,'spruce_planks')
            t.s(u,68,s*6,t.beam('dark_oak_log'))
            t.s(u,68,s*11,t.beam('stripped_spruce_log'))
            for j in (7,11):
                t.s(u,76,j*s,t.beam('dark_oak_log'))
            if u in cols:
                for j in (7,11):
                    t.s(u,69,j*s,'polished_andesite')
                    t.f(u,70,j*s,u,75,j*s,'stripped_spruce_log')
                    t.s(u,76,j*s,'dark_oak_log')
            elif abs(u)<18 and not (s==-1 and -5<=u<=5):
                # 挡雨一面用木裙与横窗，里檐柱之间留空供临水。
                t.f(u,69,11*s,u,70,11*s,'spruce_planks')
                t.s(u,71,11*s,t.beam('stripped_spruce_log'))
                t.f(u,72,11*s,u,73,11*s,'spruce_fence')
                t.s(u,74,11*s,t.beam('dark_oak_log'))
                t.s(u,75,11*s,'spruce_planks')
            if u in (-16,0,16):
                t.s(u,69,s*6,'dark_oak_fence')
                t.s(u,70,s*6,'dark_oak_slab')
        if u in cols:
            t.f(u,77,-11,u,77,11,t.beam('dark_oak_log',1))
            for j in (-5,5):
                t.s(u,76,j,t.stairs('dark_oak',0 if j>0 else 2,True))
            for j in (-6,6):
                t.s(u,76,j,t.beam('stripped_spruce_log',1))
            for j in (-9,9):t.s(u,76,j,'lantern[hanging=true]')
    _roof(t,78,41,23,2,'gable','gray','service',cols)
    for u in (2986,3012):
        b.land(u-2,2162,u+1,2198)
        b.fill(u-1,68,2162,u+1,68,2198,'andesite')
    # 东岸阶及北面值房路。山路到桁下转向水面，中间一跨为拍岸出入口。
    b.fill(3009,68,2180,3020,68,2184,'polished_andesite')
    b.land(3012,2180,3020,2184)
    for v in (2161,2203):
        for u in (2988,3010):
            # 柱脚处作岸石，收在水口侧面。
            b.fill(u-1,64,v,u+1,67,v,'stone_bricks')
            b.fill(u-1,68,v,u+1,68,v,'polished_andesite')


def _taiping66(b):
    """588文件101的西爽村宫门小院，与卷3图99样101-7对读。
    西侧门座为三间，侧院两列依图读三、二，夹院北房三间，东墙以东纵排五间。
    """
    def row(x,z,n,f,r=3):
        cols={5:(-13,-8,-3,3,8,13),3:(-8,-3,3,8),2:(-6,0,6)}[n]
        m=cols[-1]
        a,d=(m,r+2)if f in 'ns'else (r+2,m)
        b.land(x-a,z-d,x+a,z+d)
        _wusheng67_house(b,x,z,f,cols,r,{n//2} if n!=2 else {0})
    row(2298,2505,3,'s')
    row(2296,2527,2,'n')
    row(2295,2576,3,'s')
    # 图588文件101横房在折墙内角和河弯之间，门前留出贴西岸走的窄路。
    row(2157,2669,3,'s',2)
    from partition66 import road
    road(b,[(2157,2674,68),(2157,2677,68),(2148,2682,68),(2147,2697,68),
            (2144,2711,68),(2145,2725,68)])
    # 上口窄院由东侧进入，门内留路。贴东墙的短门不重复充作一座殿。
    for z in range(2511,2524):
        b.fill(2307,68,z,2309,68,z,'andesite')
    b.fill(2293,68,2514,2312,68,2516,'stone_bricks')
    b.fill(2292,68,2509,2299,68,2523,'andesite')
    b.fill(2282,68,2582,2297,68,2584,'andesite')
    b.fill(2282,68,2583,2284,68,2643,'andesite')
    b.fill(2262,68,2641,2286,68,2643,'andesite')
    b.fill(2284,68,2615,2312,68,2617,'andesite')
    b.fill(2309,68,2615,2311,68,2647,'andesite')
    b.fill(2304,68,2645,2311,68,2647,'andesite')
    for z in range(2633,2660):
        # 东墙顺五间后檐推进，不在后檐里露一列高瓦脊。
        for x in range(2290,2298):
            if x>2296 and b.get(x,72,z)!='red_terracotta':continue
            for y in range(70,80):
                if b.get(x,y,z)in ('red_terracotta','deepslate_tiles','polished_deepslate_slab[type=top]','deepslate_brick_slab','stone_bricks'):
                    b.blocks.pop((x,y,z),None)
            if x<2297 and b.get(x,69,z)in ('andesite','stone_bricks'):b.blocks.pop((x,69,z),None)
        # 后檐封实，墙梁坐在屋面下。向院一侧不添门。
        b.fill(2297,70,z,2297,74,z,'white_terracotta')
        b.set(2297,75,z,'dark_oak_log[axis=z]')
    for z in (2632,2660):
        b.fill(2294,69,z,2297,74,z,'white_terracotta')
        b.fill(2294,75,z,2297,75,z,'deepslate_tiles')
    row(2300,2646,5,'e')
    for z in (2616,2515):
        x=2299 if z==2616 else 2316
        # 界内两窄口见图中短框，无门额可考。套色、阴阳门扇及门槛推拟。
        for i in range(-4,5):
            for j in range(-2,3):
                if abs(j)<=1:b.fill(x+i,69,z+j,x+i,73,z+j,'air')
                if abs(j)==2 and abs(i)<=2:
                    b.fill(x+i,69,z+j,x+i,71,z+j,'polished_andesite')
                    b.fill(x+i,72,z+j,x+i,74,z+j,'stone_bricks')
            b.fill(x+i,68,z-1,x+i,68,z+1,'smooth_stone' if abs(i)==3 else 'polished_andesite')
            if abs(i)<=2:b.fill(x+i,74,z-1,x+i,74,z+1,'stripped_spruce_log[axis=z]')
        for i in (-2,2):
            for s in (-1,1):b.fill(x+i,70,z+2*s,x+i,73,z+2*s,'stripped_dark_oak_log')
    # 南门三列，原夹门模型已移至图签处。门前后与窄路共用石面。
    b.fill(2259,68,2640,2283,68,2644,'polished_andesite')
    b.fill(2260,68,2638,2260,68,2646,'stone_bricks')


def songfeng134(A,low,ox=0,oz=0,sid=None):
    """夹岸五间横屋。第58版两道旧墙在分区叠合与山脚铺路后收山，不在地形阶段挪分区。"""
    if sid is None:
        from blockstates import sid
    _zao_west_foot145(A,low,ox,oz,sid)
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def put(x,y,z,i):A[z-oz,y-low,x-ox]=i
    brick,stone,base,head,cap,lip,soil=map(sid,(
        'stone_bricks','andesite','polished_andesite','polished_deepslate',
        'deepslate_brick_slab','stone_brick_slab[type=top]','grass_block'))
    def cross(x,z):return ((x-1,z),(x+1,z),(x,z-1),(x,z+1))
    # 旧线逐行给出西端，东端接上行。南段取 division-66 第一道墙的前41柱。
    def rows(east,z0,west):
        for z,x in enumerate(west,z0):
            for u in range(east,x-1,-1):yield u,z
            east=x
    north=list(rows(3090,2169,[3089,3088,3087,3087,3086,3085,3084,3083,3083,
                              3082,3081,3080,3079,3078,3078,3077,3076,3076]))
    south=list(rows(3090,2198,[3090,3089,3089,3088,3088,3087,3087,3086,3086,3085,
                              3085,3084,3084,3084,3083,3083,3082,3082,3081,3081,
                              3080,3080,3079,3079,3078,3078,3077,3077]))
    if not all(get(x,69,2185)==get(3073,69,2185)!=0 for x in range(3073,3080)):
        raise ValueError('夹岸北阶有异，复核')
    old=[]
    for x,z in north+south:
        foot=68+int(2205<=z<=2218 and (x,z)!=(3080,2218))
        if 2207<=z<=2214 and (x,z)!=(3082,2214):foot=70
        top=next((h for h in (74,75,76) if get(x,h,z)==brick and get(x,h+1,z)==head),None)
        if z==2198 and get(x,74,z)==brick:top=74  # 原檐下雀替已覆盖墙脊
        if top is None or (z not in (2185,2186,2198,2199) and get(x,top+2,z)!=cap):
            raise ValueError(('夹岸旧墙有异，复核',x,z))
        old.append((x,z,foot,top))
    # 只收墙件。北阶、台沿、两檐和东南雀替原位保留。
    for x,z,foot,top in old:
        for a,b in cross(x,z):
            if b>=2169 and get(a,top,b)==lip:put(a,top,b,0)
        bottom={2185:70,2186:73}.get(z,foot+1)
        end={2185:75,2186:75,2198:74,2199:75}.get(z,top+2)
        for y in range(bottom,end+1):put(x,y,z,0)
        if z==2198:put(x,69,z,stone)
        elif z in (2199,2201) or (x==3078 and z in (2222,2224)):put(x,68,z,brick)
        elif z==2200 or (x,z)==(3078,2223):put(x,68,z,stone)
        elif z not in (2185,2186):put(x,foot,z,soil)
    # 连接计算在前，南檐最东窗随相邻直窗取消向南的玻璃短枝。
    put(3090,72,2197,get(3089,72,2197))
    # 转角须面接。东北墙抵东山，西山向南循岸折出，留出南阶及会心处支路。
    def chain(points):
        x,z=points[0]
        yield x,z
        for a,b in points[1:]:
            assert x==a or z==b
            while x!=a or z!=b:
                x+=(a>x)-(a<x)
                z+=(b>z)-(b<z)
                yield x,z
    east=list(chain([(3090,2169),(3090,2184),(3092,2184),
                     (3092,2185),(3093,2185),(3093,2192),(3092,2192)]))
    west=list(chain([(3060,2192),(3059,2192),(3059,2199),(3060,2199),(3060,2200),
                     (3069,2200),(3069,2201),(3073,2201),(3073,2209),(3074,2209),
                     (3074,2220),(3075,2220),(3075,2222),(3076,2222),(3076,2224),
                     (3077,2224),(3077,2225)]))
    for x in (3061,3091):
        if not get(x,71,2192) or any(get(x,y,2192)!=get(x,y,2191) for y in range(71,75)):
            raise ValueError(('夹岸山窗有异，复核',x))
        for y in range(71,75):put(x,y,2192,brick)  # 只将接头一列山窗实砌至梁底
    for x,z in east+west:
        if any(get(x,y,z) for y in range(71,77)):
            raise ValueError(('夹岸新墙与现物冲突',x,z))
        for y,i in enumerate((brick,stone if x in (3060,3092) and z==2192 else base,
                              stone,brick,stone,stone,brick,head,cap),68):
            put(x,y,z,i)
    for x,z in east+west:
        for a,b in cross(x,z):
            if 3060<=a<=3092 and 2185<=b<=2199:continue
            if not get(a,74,b):put(a,74,b,lip)
    # 两山外的补路各接原有半级路端。北阶前承接船坞斜路，南阶下原有丁字铺面。
    def pave(x,z,i):
        if any(get(x,y,z) for y in range(71,74)):
            raise ValueError(('夹岸路上有构件',x,z))
        put(x,68,z,i)
        put(x,69,z,0)
        put(x,70,z,0)
    for z in range(2182,2185):
        for x in range(3056,3080):
            if z==2182 and x in (3068,3069,3070):continue
            pave(x,z,stone if (z==2183 and 3057<=x<3079) or (z==2184 and x in (3057,3076)) else brick)
    for z in range(2185,2198):
        for x in range(3056,3059):pave(x,z,stone if x==3057 else brick)
    for z in range(2186,2199):
        for x in range(3094,3097):pave(x,z,stone if x==3095 else brick)
    for x in (3073,3074,3075):pave(x,2200,brick)
    return {'撤墙柱':len(old),'东山':len(east),'西山':len(west),'明间中线':(3076,2192)}

def _taiping_sides150(b):
    """样098-3与展品3两短框。沿原门座收两梢，不把光绪署院的分隔前置。"""
    for x,z,n,south in ((2192,2144,4,False),(2260,2587,5,True)):
        def put(i,j,y,m):
            u,v=(x+i,z+j) if south else (x+j,z+i)
            b.set(u,y,v,m)
        # 保留原来通行的中格和短墙，上接两端檐梁；梁柱、梢间和铺地依门座推拟。
        beam='dark_oak_log[axis='+('z' if south else 'x')+']'
        ridge='stripped_dark_oak_log[axis='+('x' if south else 'z')+']'
        for i in range(1-n,n):
            put(i,0,76,ridge)
            if abs(i)>2:
                for j in range(-2,3):
                    put(i,j,75,'spruce_planks')
        for i in (-n,n):
            for s in (-1,1):
                put(i,2*s,69,'polished_andesite')
                for y in range(70,74):
                    put(i,2*s,y,'stripped_spruce_log')
                for y in range(69,74):
                    put(i,s,y,'andesite' if y<=70 else 'white_terracotta')
                for j in (s,2*s):
                    put(i,j,75,beam)
        # 西口东侧、南口两侧既有门坪止于土路前两行。只续接表面，不动坡高。
        for j in ((-6,-5,5,6) if south else (8,9)):
            for i in (-1,0,1):
                put(i,j,68,'andesite' if abs(j) in (5,8) else 'packed_mud')
    # 西爽村门外三间横房东山贴墙。样101-7及展品3均收至东线。
    # 折墙自2577已与屋身咬合；只补北半段砖脚上方的死缝，止于原墙檐下。
    b.fill(2304,70,2573,2304,70,2576,'polished_andesite')
    b.fill(2304,71,2573,2304,75,2576,'red_terracotta')
    b.fill(2304,76,2573,2304,76,2576,'stone_bricks')
    # 西向宫门前石坪与老路差一列，北端接旧路弯，保留两侧草地。
    b.fill(2258,68,2640,2258,68,2644,'andesite')
    b.fill(2258,68,2637,2258,68,2639,'packed_mud')


def _north_channel66(b):
    """太平村与绮春园的北界。样1309摹图、098-3、1203、086-4和卷首大图并读。
    南北门不是夹河两头。横沟连通东西，凳板下只留通水小口，未据此给船定净宽。
    两夹道内的过水方式为推拟，不在水底铺石排砖，也不在门下加闸扇。
    """
    # 两垣南侧的水带。窄处依门院控制宽度，经过原路不另抬阶。
    thread=[(2214,2091,4),(2290,2091,4),(2510,2083,4),(2756,2074,4),
            (2818,2074,4),(2986,2065,4),(3016,2065,4),(3070,2059,3),
            (3164,2059,3),(3212,2059,3),(3420,2061,3),(3620,2064,4),
            (3806,2066,3),(3927,2067,3)]
    pond={}
    for (a,c,r),(u,v,s) in zip(thread,thread[1:]):
        for x in range(a,u+1):
            t=(x-a)/(u-a)
            z=c+round(t*(v-c))
            k=r+round(t*(s-r))
            pond[x]=z-k,z+k
    last=None
    for x,(z,Z) in pond.items():
        if last and last[1]==z and last[3]==Z:last[2]=x
        else:
            if last:b.water(*last)
            last=[x,z,x,Z]
    b.water(*last)
    # 横沟在门院下仍接通，四面墙根跨砌。石梁上面就是两道夹垣之间的暗跨。
    for a,d,u,v,z,w in ((3173,3195,3179,3189,2059,3),(3888,3916,3897,3907,2067,3)):
        for x in range(a-2,d+3):
            lo,hi=pond[x]
            for j in range(lo,hi+1):
                # 宽度在两段内恒定。脚下保持原地面标高，梁下不落柱。
                assert lo==z-w and hi==z+w
                if x in (a,d) or x in range(u,v+1):
                    b.fill(x,66,j,x,67,j,'cave_air')
                    if j in (lo,hi):b.set(x,67,j,'polished_andesite_slab[type=top]')
                    b.set(x,68,j,'polished_andesite' if u<x<v else 'stone_bricks')
                else:
                    for h in range(66,69):b.blocks.pop((x,h,j),None)
            for j in (lo-1,hi+1):
                if x in (a,d)or u<=x<=v:
                    b.fill(x,64,j,x,67,j,'stone_bricks')
                    b.set(x,68,j,'polished_andesite')
            if x in (u,v):
                for j in range(lo-2,hi+3):
                    b.set(x,69,j,'smooth_stone_slab'if j in (lo-2,hi+2)else'polished_andesite')
                    if j in (lo,hi):b.set(x,70,j,'smooth_stone_slab')
        # 夹墙里有可看水面的狭井。两头沿岸加矮石，不在水里立假柱。
        for l,r in ((a+1,u-1),(v+1,d-1)):
            for j in (z-w-1,z+w+1):
                b.fill(l,68,j,r,68,j,'stone_bricks')
                b.fill(l,69,j,r,69,j,'polished_andesite_slab')
    # 西渠与太平村窄水。把图中宽水口收作砌石排梁，开口位置由岸形决定。
    for cx,cz,lo,hi,Z,lip in ((2778,2090,2772,2784,2108,2071),(3004,2080,2999,3009,2102,2062)):
        # 水面一格不减。收肩在水面上两格，不把扁口处理为可走的桥洞。
        b.water(lo,lip,hi,Z-6)
        for j in range(Z-6,Z+1):
            if cx==2778:b.water(2772-(j>=Z-2),j,2784+(j>=Z-3),j)
            else:b.water(2999-round((j-Z+6)*.5),j,3009-round((j-Z+6)*.5),j)
        for x in range(lo-1,hi+2):
            k=min(abs(x-lo),abs(x-hi))
            for j in range(cz-1,cz+2):
                if lo<=x<=hi:
                    b.fill(x,66,j,x,67,j,'cave_air')
                    if not k:b.set(x,67,j,'smooth_stone_slab[type=top]')
                    b.set(x,68,j,'polished_andesite' if j!=cz else 'stone_bricks')
                else:
                    b.fill(x,63,j,x,67,j,'andesite')
                    b.set(x,68,j,'polished_andesite')
            b.fill(x,69,cz,x,70,cz,'stone_bricks')
            b.fill(x,71,cz,x,73,cz,'andesite' if x%4 else 'tuff')
            b.set(x,74,cz,'stone_bricks')
            b.set(x,75,cz,'polished_deepslate')
            b.set(x,76,cz,'deepslate_brick_slab')
            for s in (-1,1):
                b.set(x,74,cz+s,'stone_brick_slab[type=top]')
                b.set(x,69,cz+s,'polished_andesite_slab')
    # 船坞顺水，旧模型贴南端试作的斜券已撤。借门外沟口通水，不跨南端再压一堵墙。
    _dock66(b)
    _taiping66(b)
    # 太平村两道短框在东楼门对岸和南折处，样098-3与1309摹图都画出。
    # 西侧围墙转角照后图收进，南端夹墙的通口转向西宫门，灰瓦门座仅为推拟。
    def wicket(x,z,along_z,n,depth=1):
        def p(i,j):
            return (x+i,z+j)if along_z else (x+j,z+i)
        def f(i,j,y,Y,block):
            a,c=p(i,j)
            b.fill(a,y,c,a,Y,c,block)
        def q(i,j,h,m):f(i,j,h,h,m)
        u,v=p(-n,-depth-2)
        a,c=p(n,depth+2)
        b.land(u,v,a,c)
        axis='x'if along_z else 'z'
        normal='z'if along_z else 'x'
        for i in range(-n,n+1):
            for j in range(-depth-2,depth+3):
                q(i,j,68,'polished_andesite' if abs(i)<=1 else 'andesite')
                if abs(i)<2:f(i,j,69,73,'air')
            for j in range(-depth,depth+1):
                if abs(i)==2 and j in (-depth,depth,0):
                    q(i,j,69,'polished_andesite')
                    f(i,j,70,73,'stripped_spruce_log')
                elif abs(i)==2:
                    f(i,j,69,73,'dark_oak_planks')
                elif abs(i)>2 and not j:
                    f(i,j,69,70,'andesite')
                    f(i,j,71,74,'white_terracotta')
                if abs(j)==depth or not j:
                    q(i,j,74,'stripped_dark_oak_log[axis='+axis+']')
                if abs(i)==2:q(i,j,75,'dark_oak_log[axis='+normal+']')
                elif abs(i)<3:q(i,j,75,'spruce_planks')
            if abs(i)<=2:
                q(i,0,73,'stripped_dark_oak_log[axis='+axis+']')
            if abs(i)==2:
                for j in range(1,depth+1):
                    f(i,j,70,72,'mangrove_planks')
                    q(i,j,71,'stripped_dark_oak_log[axis='+normal+']')
        for i in range(-n-1,n+2):
            for j in range(-depth-2,depth+3):
                h=76+depth//2-abs(j)//2
                q(i,j,h,'deepslate_tiles' if abs(j)%2==0 else 'deepslate_tile_slab')
                if abs(j)%2==1:q(i,j,h-1,'deepslate_tiles')
                if j==0:q(i,j,h+1,'deepslate_brick_slab')
    wicket(2192,2144,False,4,2)
    wicket(2260,2587,True,5,2)
    _taiping_sides150(b)
    # 门至夹岸屋的斜线顺山路北沿而下。山脊中的通口为步行推拟，不挂匾。
    wicket(3101,2155,True,3)
    b.land(3100,2143,3102,2163)
    b.land(3101,2162,3106,2164)
    b.fill(3100,68,2143,3102,68,2163,'andesite')
    b.fill(3102,68,2162,3106,68,2164,'andesite')
    # 588与151均有南门外的相向短框，未见题签。参照园内浅进深灰瓦屋，不命衙署。
    for u,s in ((3170,1),(3202,-1)):
        b.land(u-5,2082,u+5,2100)
        _wusheng67_house(b,u,2091,'e' if s>0 else 'w',(-8,-3,3,8),3,{1})
        b.fill(u+6*s,68,2090,u+11*s,68,2092,'andesite')
        for j in (-6,6):
            # 靠后檐的矮榻和边几。局部推拟，不在并排房里复用陈设题名。
            b.fill(u-s,70,2091+j-1,u-s,70,2091+j+1,'spruce_slab')
            b.set(u+s,70,2091+j,'dark_oak_stairs[half=top,facing='+('west'if s==1 else'east')+']')
    # 两道窄路向南顺山脚分开，接在夹岸值房外，物理台阶在新格网复走后判定。
    b.land(3176,2083,3196,2093)
    b.fill(3180,68,2090,3196,68,2092,'andesite')
    for x in range(3182,3187):b.fill(x,68,2079,x,68,2091,'polished_andesite')


def _ccy_three66(b):
    """588[10–13]、151 均见三排横向体，样图91可辨5、5、3。未题名不认作朝房。
    从南面共用的窄院进屋。丁字形土路由宫区西侧环山的东南缺口进入。
    """
    for x,bays in ((4211,5),(4252,5),(4289,3)):
        h=3*bays
        # 横房尽端换山墙，屋脊相互分离，山尖间留步行净距。
        b.land(x-h-2,2080,x+h+2,2094,68)
        hall(b,x,69,2087,2*h+1,11,bays=bays,base=1,h=7,overhang=2,
             roof='gable',style='service',interior=False)
        for j in range(bays+1):
            u=x-h+6*j
            b.fill(u,75,2082,u,75,2092,'stripped_spruce_log[axis=z]')
            for s in (-1,1):
                v=2087+5*s
                b.set(u,70,v,'polished_andesite')
                b.fill(u,71,v,u,75,v,'stripped_dark_oak_log')
                if j==bays:continue
                a=u+3
                b.fill(a-2,74,v,a+2,74,v,'dark_oak_log[axis=x]')
                b.fill(a-2,75,v,a+2,75,v,'spruce_planks')
                if s==1 and a==x:
                    b.fill(x-2,70,v,x+2,73,v,'air')
                    for k in (-1,1):
                        b.fill(x+2*k,70,v,x+2*k,73,v,'stripped_spruce_log')
                        b.fill(x+2*k,70,v-2,x+2*k,73,v-1,'spruce_planks')
                        b.set(x+2*k,73,v+1,'dark_oak_stairs[half=top,facing=north]')
                    b.fill(x-2,69,v,x+2,69,v+1,'polished_andesite')
                else:
                    b.fill(a-2,70,v,a+2,71,v,'white_terracotta')
                    b.fill(a-2,71,v,a+2,71,v,'stripped_spruce_log[axis=x]')
                    for i in range(-2,3):
                        b.fill(a+i,72,v,a+i,73,v,'spruce_fence'if i%2==0 else'stripped_oak_log')
                if s==-1 and a!=x:
                    b.fill(a-1,70,v+2,a+1,70,v+2,'spruce_slab')
                    for side in (-1,1):
                        b.set(a+side,70,v+2,'dark_oak_planks')
                if s==1:
                    b.fill(a-2,69,v+1,a+2,69,v+1,'polished_andesite')
        b.fill(x-2,68,2095,x+2,68,2102,'andesite')
        b.fill(x-1,69,2094,x+1,69,2094,'stone_brick_slab')
        b.fill(x-2,75,2087,x+2,75,2087,'dark_oak_log[axis=x]')
        b.set(x,74,2087,'lantern[hanging=true]')
        # 北面原型堂屋的通门在这里收为槛窗。落地的通道只留南口。
        b.fill(x-1,70,2082,x+1,71,2082,'spruce_planks')
        b.fill(x-1,69,2080,x+1,69,2080,'air')

def _q_east_houses66(b):
    """按新图灰色体及样097-2、086-4交叉确认位置。方框取方亭、短长框作小屋，均不杜撰名称。"""
    from timber import pavilion
    def step(x,z,h):
        b.land(x-6,z-7,x+6,z+7,h)
        pavilion(b,x,h+1,z,9,sides=4,base=1,h=6)
        for k in (-1,1):
            b.fill(x-1,h,z+6*k,x+1,h,z+7*k,'andesite')
            b.fill(x+4*k,h+1,z-1,x+4*k,h+1,z+1,'spruce_slab')
    def room(x,z,h,west=True):
        # 两开间，临山的一侧开扇；靠墙的一边保留山墙及背墙与周围园墙相独立。
        s=-1 if west else 1
        b.land(x-5,z-7,x+5,z+7,h)
        hall(b,x,h+1,z,11,7,bays=2,h=6,style='service',roof='gable',overhang=2,
             base=1,facing='w'if west else'e',interior=False)
        for side in (-1,1):
            u=x+side*3
            b.fill(u,h+2,z-5,u,h+6,z+5,'white_terracotta')
            b.fill(u,h+2,z-5,u,h+2,z+5,'stone_bricks')
            for j in (-5,0,5):
                b.fill(u,h+2,z+j,u,h+6,z+j,'stripped_dark_oak_log')
            for j in (-2,2):
                if side==s and j<0:
                    b.fill(u,h+2,z-3,u,h+4,z-2,'air')
                    b.fill(u,h+5,z-4,u,h+5,z-1,'spruce_log[axis=z]')
                    b.fill(x+4*s,h+1,z-3,x+4*s,h+1,z-2,'polished_andesite')
                    b.fill(x+5*s,h+1,z-3,x+5*s,h+1,z-2,'stone_brick_slab')
                else:
                    b.fill(u,h+3,z+j-1,u,h+4,z+j+1,'spruce_fence')
                    b.fill(u,h+2,z+j-1,u,h+2,z+j+1,'stripped_spruce_log[axis=z]')
                    b.fill(u,h+5,z+j-1,u,h+5,z+j+1,'spruce_log[axis=z]')
            b.fill(u,h+6,z-5,u,h+6,z+5,'dark_oak_log[axis=z]')
        # 一轻一重的梁下设色仅示意，不将另处实测彩画搬到无名屋。
        b.fill(x-2,h+6,z,x+2,h+6,z,'dark_oak_log[axis=x]')
        b.fill(x-1,h+2,z+3,x+1,h+2,z+3,'spruce_slab')
        for a in (-1,1):b.set(x+a,h+2,z+3,'dark_oak_planks')
        b.set(x,h+5,z,'lantern[hanging=true]')
    # 岛中北段一方框、东墙根一长框、西坡一长框。早图南端另两处小框，晚图未显，不硬合为连廊。
    step(4137,2959,75)
    room(4169,2995,68)
    room(4098,3037,69,False)
    # 五孔以南伸入湖中的小岬、南折近角以及东岸尽头的三点，在588和样式雷图可互校。
    room(4158,3148,68)
    step(4251,3174,70)
    room(4263,3251,68)
    # 心镜轩东南岸相对的两点。中间一方形，沿西南岸一短长框。
    step(4088,3216,68)
    hall(b,4065,69,3263,11,7,bays=3,roof='juan_xie',base=1,style='garden',overhang=2,h=6,interior=False)
    b.land(4058,3257,4072,3269)
    for s in (-1,1):
        b.fill(4065+s*3,70,3264,4065+s*3,70,3262,'spruce_slab')
        b.fill(4065+s*3,75,3260,4065+s*3,75,3266,'dark_oak_log[axis=z]')
        b.set(4065+s*3,74,3263,'lantern[hanging=true]')

def _qian_south62(b):
    """样097-2、086-4及图91，南岸小门。避开现有浩然亭的山脚，沿干岸收进。"""
    # 按两岸门宽之比取十一格。南门只一处通口，后檐短，内侧抱柱露明。
    x,z=3902,2120
    # 东山墙临河，在原旱地向下接实，防止地形处理把东岸再拓入水内。
    b.fill(x+5,64,z-3,x+5,67,z+2,'stone_bricks')
    for u in range(x-5,x+6):
        b.fill(u,68,z-3,u,68,z+2,'stone_bricks' if abs(u-x)>3 else 'andesite')
        for j in (-1,1):
            a=z+2*j
            if abs(u-x)==5:
                b.fill(u,69,z-2,u,69,z+2,'stone_bricks')
                b.fill(u,70,z-2,u,73,z+2,'white_terracotta')
                b.fill(u,74,z-2,u,74,z+2,'dark_oak_log[axis=z]')
            elif abs(u-x)==3:
                b.set(u,69,a,'polished_andesite')
                b.fill(u,70,a,u,73,a,'stripped_mangrove_log')
                b.fill(u,74,z-2,u,74,z+2,'stripped_dark_oak_log[axis=z]')
                b.set(u,75,z,'dark_oak_log')
                b.set(u,73,a+j,'dark_oak_stairs[half=top,facing='+('north' if j>0 else 'south')+']')
                b.set(u,74,a+j,'stripped_dark_oak_log[axis=z]')
            elif abs(u-x)==4:
                b.fill(u,69,a,u,70,a,'stone_bricks')
                b.set(u,71,a,'stripped_mangrove_log[axis=x]')
                b.set(u,72,a,'spruce_fence')
            if abs(u-x)!=3:
                b.set(u,74,a,'dark_oak_log[axis=x]')
                b.set(u,73,a,'stripped_mangrove_log[axis=x]')
            if abs(u-x)!=3:b.set(u,74,z+j*3,'dark_oak_planks')
            b.set(u,74,z+j*4,'deepslate_tile_slab[type=top]')
            b.set(u,75,z+j*3,'deepslate_tile_slab')
            b.set(u,75,z+j*2,'deepslate_tiles')
            b.set(u,75,z+j,'deepslate_tiles')
            b.set(u,76,z+j,'deepslate_tile_stairs[facing='+('north' if j>0 else 'south')+']')
        b.set(u,76,z,'deepslate_tiles')
        b.set(u,77,z,'deepslate_brick_slab')
        b.set(u,74,z,'stripped_dark_oak_log[axis=x]')
        if abs(u-x)!=3:b.set(u,75,z,'spruce_planks')
        if abs(u-x)==5:
            b.fill(u,75,z-3,u,75,z+3,'deepslate_bricks')
            b.set(u,77,z,'polished_deepslate')
        if abs(u-x)<=2:
            b.fill(u,68,z-2,u,68,z+2,'smooth_stone')
            b.set(u,68,z,'polished_andesite')
    for s in (-1,1):
        u=x+3*s
        b.set(u,69,z,'polished_andesite')
        b.fill(u,70,z,u,73,z,'stripped_dark_oak_log')
        a=x+4*s
        b.fill(a,69,z,a,72,z,'mangrove_planks')
        b.fill(a,73,z-1,a,73,z+1,'stripped_spruce_log[axis=z]')
        for j in (-1,1):
            b.set(u,73,z+j,'dark_oak_stairs[half=top,facing='+('north' if j>0 else 'south')+']')
            b.set(a,73,z+3*j,'lantern[hanging=true]')
            b.set(a,74,z+3*j,'dark_oak_planks')
        # 开扇折在柱后，三格净口与旧步线对齐。
        b.fill(x+2*s,69,z-1,x+2*s,72,z,'mangrove_planks')
        b.fill(x+2*s,69,z-1,x+2*s,69,z,'stripped_mangrove_log[axis=z]')
        b.fill(x+2*s,72,z-1,x+2*s,72,z,'stripped_mangrove_log[axis=z]')
    b.fill(x-2,73,z,x+2,73,z,'stripped_mangrove_log[axis=x]')
    # 图91、93南墙两头。左接山脚，右邻岸石，在现地只收短肘，不能穿到亭后山上。
    for u in (3895,3896,3908):
        reach=3 if u==3908 else (2 if u==3895 else 0)
        for i in range(reach+1):
            v=z-i
            h=73-i
            b.fill(u,64,v,u,69,v,'stone_bricks')
            b.set(u,69,v,'polished_andesite')
            if h>70:b.fill(u,70,v,u,h-1,v,'white_terracotta')
            b.set(u,h,v,'deepslate_tiles')
            b.set(u,h+1,v,'deepslate_tile_slab')
    for u in (3895,3896,3908):
        b.set(u,73,z+1,'deepslate_tile_slab[type=top]')
    # 东侧零进深临水，岸脚止在 3908 一线。西桥头留出原折径。


def _qian_bridge62(b):
    """图91、92、93中，夹河在两门之间。石桥不沿用院内三孔平桥的孔数。"""
    x=3902
    # 原桥脚外扩挡住的两条单列，止于底图已有河面。其余岸线不变。
    b.water(3896,2083,3896,2104)
    b.water(3908,2084,3908,2111)
    # 西侧岸石观桥点和高岸差一格。用一块半高岸石过渡，属步行适配，不设水阶、埠头。
    # 顺着西北到东南的等高线留住原站脚，免得自动整地把半级踏石围成凹槽。
    b.land(3880,2097,3883,2098,66)
    b.land(3879,2099,3883,2102,67)
    b.land(3884,2100,3885,2103,67)
    b.land(3886,2100,3887,2104,67)
    b.set(3881,67,2100,'andesite')
    b.set(3881,68,2103,'andesite_slab')
    for i,v in ((3881,2101),(3882,2100),(3882,2102),(3884,2102),(3884,2103)):
        b.set(i,67,v,'andesite' if v%2==0 else 'tuff')
    # 桥台均止于既有干脚。在桥面以下用叠涩收头，中央不落墩。
    for s in (-1,1):
        z=2097+s*15
        for a in range(-4,5):
            u=x+a
            b.fill(u,64,z,u,68,z,'stone_bricks')
            b.set(u,66,z,'polished_andesite')
            b.set(u,68,z,'polished_andesite')
            b.set(u,69,z,'stone_bricks')
            b.set(u,68,z-s,'polished_andesite')
            b.set(u,68,z-2*s,'stone_brick_stairs[half=top,facing='+('north' if s<0 else 'south')+']')
        # 踏道两旁压边，过门两侧各留出肩。西侧先遇山，东侧先遇水。
        for u in (3897,3907):
            for j in range(5):
                v=z+s*j
                b.fill(u,64,v,u,67,v,'stone_bricks')
                b.set(u,66,v,'polished_andesite')
                b.set(u,68,v,'polished_andesite' if j in (0,4) else 'stone_bricks')
                if j<4:
                    b.set(u,69,v,'polished_andesite')
                    b.set(u,70,v,'stone_brick_slab')
            b.set(u,69,z+4*s,'stone_brick_slab')
        for z0 in (2081,2113):
            u=x+s*4
            b.set(u,69,z0,'polished_andesite')
        for z0 in range(2081,2114):
            u=x+s*4
            b.set(u,70,z0,'polished_andesite')
            if (z0-2097)%5==0:
                b.set(u,71,z0,'smooth_stone')
                b.set(u,72,z0,'smooth_stone_slab')
            else:
                b.set(u,71,z0,'stone_brick_wall')
            if 2083<=z0<=2111:b.set(u,69,z0,'stone_bricks')
            b.set(x+s*3,70,z0,'andesite')
    for v in (2082,2097,2112):
        b.fill(3899,70,v,3905,70,v,'polished_andesite')


def _east_shoulder141(A,low,ox=0,oz=0,sid=None):
    """别有洞天东北桥东堍至山口。仅沿冻结坡面续单墙，不改溪、桥或两园长垣。
    秀清村南路 T0063、样1203、书00005462。桥东及两冈之间的短笔按小门概括。
    嘉道河图在更北另有方框，晚图未见，不在这里题名或重建。
    """
    if sid is None:
        from blockstates import sid
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    brick,stone,foot,wash,cap,lip,ridge,wood,tie,half,rise=map(sid,(
        'stone_bricks','andesite','polished_andesite','white_terracotta',
        'deepslate_tiles','deepslate_tile_slab','deepslate_brick_slab',
        'stripped_dark_oak_log','dark_oak_log[axis=x]','andesite_slab',
        'andesite_stairs[facing=north]'))
    # 南坡有两至三格局部起伏。等地形合成后落脚，避免屋基工序抹去原来的山脚。
    soil={sid(v) for v in ('dirt','grass_block','moss_block','coarse_dirt','gravel','stone','tuff')}
    clear={sid(v) for v in ('air','grass','fern','dandelion','white_tulip','poppy',
                            'blue_orchid','lily_of_the_valley','oxeye_daisy')}
    if get(3292,69,1820)!=sid('polished_diorite') or get(3336,77,1816)!=cap:
        raise ValueError('东堍望柱或既有横墙已移')
    edit={}
    def put(x,y,z,v):
        edit[x,y,z]=v
    def base(x,z,h,v):
        # 只替换表土，低脚垫到第一层实土。
        k=h-1
        while k>=67 and get(x,k,z) in clear:
            put(x,k,z,stone)
            k-=1
        if k<67 or get(x,k,z) not in soil:
            raise ValueError(('横墙根有异物',x,k,z))
        put(x,h,z,v)

    # 东堍北角起，顺南麓错三格，上接既有横墙。收分和瓦作随山口旧段。
    walls={}
    for a,b,z in ((3292,3302,1819),(3302,3306,1818),(3306,3310,1817),(3310,3335,1816)):
        for x in range(a,b+1):
            if 3294<=x<=3298 or 3319<=x<=3323:
                continue
            walls[x,z]=75 if x<=3301 else 76 if x<=3310 else 77
    for (x,z),t in walls.items():
        base(x,z,68,brick)
        for y in range(69,t):
            put(x,y,z,brick if y<=t-5 else wash)
        put(x,t,z,cap)
        put(x,t+1,z,ridge)
        for j in (-1,1):
            if (x,z+j) not in walls:
                put(x,t,z+j,lip)

    # 两处短笔各留三格过口。只作随墙槛框、小瓦披檐，不用北面旧方框推成亭楼。
    for c,z,y in ((3296,1819,70),(3321,1816,71)):
        for dx in (-2,2):
            x=c+dx
            base(x,z,y-1,brick)
            put(x,y,z,foot)
            for k in (1,2,3):
                put(x,y+k,z,wood)
            for j in (-1,1):
                base(x,z+j,y-1,stone)
                put(x,y,z+j,foot)
        for dx in range(-2,3):
            x=c+dx
            put(x,y+4,z,tie)
            put(x,y+5,z,cap)
            put(x,y+6,z,ridge)
            for j,side in ((-1,'south'),(1,'north')):
                put(x,y+4,z+j,tie)
                put(x,y+5,z+j,sid('deepslate_tile_stairs[facing='+side+']'))
                put(x,y+4,z+2*j,lip)
    # 从旧桥北角进，在墙后走原坡横台，再下山隙。步石只接相邻整级。
    for x in range(3295,3298):
        for z in range(1814,1823):
            h=68 if z>1820 else 69 if z>1816 else 70
            base(x,z,h,rise if z in (1816,1820) else foot if z==1819 else stone)
    # 旧坡一株蕨原生于草土上，换作石踏后不留空挂的草叶。
    if get(3297,70,1817)==sid('fern'):
        put(3297,70,1817,sid('air'))
    base(3297,1813,71,half)
    for x in range(3320,3323):
        for z in range(1814,1820):
            h=71 if z==1814 else 70 if z<=1817 else 69
            base(x,z,h,rise if z in (1814,1817,1819) else foot if z==1816 else stone)
    for x in (3329,3334):
        base(x,1820,69,half)
    allowed=clear|soil
    for x,y,z in edit:
        if get(x,y,z) not in allowed:
            raise ValueError(('东堍既有构件',x,y,z))
    for (x,y,z),v in edit.items():
        A[z-oz,y-low,x-ox]=v
    return len(edit)


def _green_seams173(b):
    """绿油门。补齐东西门屋的山面梁、墙顶和四处内翼墙交头，不移原瓦沿。"""
    for x in (3377,3403):
        for sign in (-1,1):
            z=1840+8*sign
            # 园墙瓦口穿入山墙，承梁处按两侧白墙收齐。梁沿用原两边的横木。
            b.fill(x-1,74,z,x+1,74,z,'white_terracotta')
            b.set(x,75,z,'dark_oak_log[axis=x]')
            # 伸出山面的两排屋瓦下，半片改满瓦，最外侧挑檐照旧。
            for k in (1,2):
                b.set(x,75,z+k*sign,'deepslate_tiles')
    # 两列内翼的顶脊在腰墙挑口各少一格，只收原墙心，不并入门屋。
    for x in (3383,3397):
        for z in (1828,1852):
            b.set(x,74,z,'deepslate_tiles')
            b.set(x,75,z,'deepslate_tile_slab')
    # 长夹道北端首排，_ming_walls63 原设满瓦被腰墙半脊覆盖。补回两格承脊。
    for x in (3376,3412):
        b.set(x,76,1274,'deepslate_tiles')


def _green_returns127(b):
    """绿油门。T0063 与样1203 的山口横界，样043-2、1196、1203 的内分线。
    短框按随墙小门概括，不以题签另穿两园长垣。"""
    grey='stone_bricks'
    stone='polished_andesite'
    wash='white_terracotta'
    cap='deepslate_tiles'
    lip='deepslate_tile_slab'
    wood='stripped_dark_oak_log'
    # 横界起于原山脊，走到西垣外皮即止。沿旧土肩逐级退台，不平整石山。
    z=1816
    for x in range(3336,3377):
        if 3347<=x<=3357:
            continue
        base=(72 if x<=3337 else 71 if x<=3342 else 70 if x<=3346 or 3358<=x<=3361
              else 71 if 3362<=x<=3364 else 70 if 3365<=x<=3368 else 69)
        top=77 if x<=3338 else 76 if x<=3343 else 75 if x<=3352 else 74
        # 试建山肩未随墙脚抬高，按最低天然土面收一层垫石，上段保留各级压顶。
        b.fill(x,68,z,x,base+1,z,grey)
        b.fill(x,base+2,z,x,top-1,z,wash)
        b.set(x,top,z,cap)
        b.set(x,top+1,z,'deepslate_brick_slab')
        for j in (-1,1):
            b.set(x,top,z+j,lip)
    for z0 in range(1812,1821):
        for xx in range(3348,3357):
            b.set(xx,68,z0,'stone_bricks'if z0==1816 else 'andesite'if xx in (3348,3356)else'gravel')
    b.fill(3357,68,1815,3357,69,1820,grey)
    b.fill(3347,68,1815,3347,68,1820,grey)
    # 短框在横墙东段，两间屋东北。随试建九格石路对中，保留九列旧坡和全部收边。
    # 不在园垣开门，门身收在横墙上。两侧木扇向南贴柱，内外短枋承檐。
    for side in (-1,1):
        x=3352+5*side
        if side<0:
            b.set(x,69,z,grey)
        b.set(x,70,z,stone)
        b.fill(x,71,z,x,75,z,wood)
        for j in range(1,5):
            if side<0:
                b.set(x,69,z+j,grey)
            b.fill(x,70,z+j,x,74,z+j,'dark_oak_planks')
            for y in (71,72,73):
                b.set(x,y,z+j,'stripped_spruce_log')
        # 门侧压木与石枕都在原石路外侧。
        b.set(x,70,z-1,stone)
        if side<0:
            b.set(x,69,z-1,grey)
        b.fill(x,75,z-1,x,75,z+1,'dark_oak_log[axis=z]')
        b.set(x-side,74,z,'dark_oak_stairs[facing='+('east' if side>0 else 'west')+',half=top]')
        b.set(x+side,75,z,cap)
    b.fill(3348,75,z,3356,75,z,'dark_oak_log[axis=x]')
    for side in (-1,1):
        b.fill(3347,75,z+side,3357,75,z+side,'stripped_dark_oak_log[axis=x]')
        b.fill(3346,76,z+side,3358,76,z+side,'deepslate_tile_stairs[facing='+('south' if side<0 else 'north')+']')
        b.fill(3346,75,z+2*side,3358,75,z+2*side,lip)
    b.fill(3346,76,z,3358,76,z,cap)
    b.fill(3346,77,z,3358,77,z,'polished_deepslate_slab')
    # 旧主路东缘和西门踏前之间仍隔两格草皮，只接同高的六格。
    b.fill(3354,68,1839,3355,68,1841,'andesite')
    # 两排翼墙随原门屋内檐。靠南北腰墙落地，向明间收至石阶旁，保留檐下窄巷。
    # 不复制一座门楼。留中路五格和原有三格门心，两垣、腰门和台阶不动。
    for x in (3383,3397):
        for sign in (-1,1):
            # 旧门阶横走落差整格，四个巷口贴阶各加半块，中心阶与过门脚位不改。
            b.set(3382 if x<3390 else 3398,69,1840+3*sign,'polished_andesite_slab')
            for d in range(3,13):
                j=1840+sign*d
                b.set(x,69,j,grey)
                b.set(x,70,j,stone)
                b.fill(x,71,j,x,73,j,wash)
                if d==3:
                    b.fill(x,71,j,x,73,j,wood)
                elif d in (6,7):
                    b.set(x,72,j,'dark_oak_fence')
                if d!=12:
                    b.set(x,74,j,cap)
                    b.set(x,75,j,lip)
                    if 4<=d<=10:
                        b.set(x+(1 if x<3390 else -1),74,j,lip)


def _ming_walls63(b):
    """样1203、营造学社准底、样1196。明春门两侧是延伸到水口的两道园墙。"""
    # 先撤本区旧腰门、尖尾与向北一段合并墙。原道路、门屋、挂匾不在清理范围。
    def remove(x0,z0,x1,z1,top):
        for z in range(z0,z1+1):
            for x in range(x0,x1+1):
                for y in range(68,top+1):
                    b.blocks.pop((x,y,z),None)
    # 合墙折点悬出的两片旧脊瓦。只撤这两格瓦，不扩大到路基。
    for x in (3389,3390):
        v=b.get(x,74,1205)
        if v and v.startswith('deepslate_tile_slab'):b.blocks.pop((x,74,1205))
    remove(3391,1016,3401,1205,79)
    remove(3374,1206,3414,1226,79)
    remove(3374,1262,3414,1282,79)
    remove(3389,1283,3398,1298,79)

    # 两墙北端依原闸与库房净地压缩。东墙在旧合墙上渐分，避免墙后再留一道死墙。
    def strip(x,z,u,v):
        last=x
        for q in range(z,v+1):
            i=x+round((u-x)*(q-z)/(v-z))
            for j in range(min(last,i),max(last,i)+1):
                b.fill(j,68,q,j,69,q,'stone_bricks')
                b.set(j,70,q,'polished_andesite')
                b.fill(j,71,q,j,75,q,'light_gray_terracotta')
                b.set(j,76,q,'deepslate_tiles')
                b.set(j,77,q,'deepslate_brick_slab')
            b.set(min(last,i)-1,76,q,'deepslate_tile_slab')
            b.set(max(last,i)+1,76,q,'deepslate_tile_slab')
            last=i
    strip(3364,866,3376,1214)
    strip(3397,1016,3412,1214)
    # R103。样1196、1203和长春园全图准底均见两垣延至绿油门。
    # 去掉旧合墙与北封头，不拆 Z1827 腰门及两翼。门旁题签不足以另立铁门。
    remove(3388,1299,3396,1818,79)
    remove(3377,1817,3403,1817,74)
    remove(3378,1818,3402,1818,75)
    for x in range(3379,3402):
        b.blocks.pop((x,74,1819),None)
    # 现有两端墙心距 36、26 格。随两门院原有墙角缓收，折格处叠砌。
    strip(3376,1274,3377,1816)
    strip(3412,1274,3403,1816)
    for x in (3376,3412):
        b.set(x,76,1274,'deepslate_tiles')
    for x in (3377,3403):
        # 压低一层接入门院白墙，山面留完整瓦口。
        b.fill(x,68,1817,x,69,1818,'stone_bricks')
        b.fill(x,70,1817,x,74,1817,'white_terracotta')
        b.set(x,75,1817,'deepslate_tiles')
        b.set(x,76,1817,'deepslate_brick_slab')
        for s in (-1,1):
            b.set(x+s,75,1817,'deepslate_tile_stairs[facing=north]')
            b.set(x+s,74,1818,'deepslate_tile_stairs[facing=north]')
    # 夹道不满铺。五格土石步线沿用北段质地，铺法、阈石和路宽均为推拟。
    lane=Random(1030577)
    for z in range(1274,1836):
        axis=3394-round(4*(z-1274)/553)
        for i in range(-2,3):
            choices=('tuff','andesite','coarse_dirt','stone','andesite') if abs(i)==2 else (
                'packed_mud','stone','andesite','andesite','andesite','andesite','tuff')
            b.set(axis+i,68,z,lane.choice(choices))
    b.fill(3392,68,1274,3396,68,1274,'andesite')
    b.fill(3388,68,1826,3392,68,1828,'polished_andesite')
    b.fill(3389,68,1827,3391,68,1827,'smooth_stone')
    for j in (-1,1):
        z=1244+j*27
        for x in (3376,3412):
            # 腰门改位后，沿两侧墙各接回门屋短翼。到旧墙第一排为止。
            a,c=sorted((z+3*j,z-9*j))
            b.fill(x,68,a,x,69,c,'stone_bricks')
            b.fill(x,70,a,x,74,c,'white_terracotta')
            b.fill(x,75,a,x,75,c,'deepslate_tiles')
            b.fill(x,76,a,x,76,c,'deepslate_tile_slab')
            b.set(x,77,z+3*j,'deepslate_brick_slab')
        # 与围墙齐口的腰门，依两图短框留明间，折板方向为推拟。
        for s in (-1,1):
            for d in range(4,18):
                x=3394+s*d
                b.fill(x,68,z,x,69,z,'stone_bricks')
                b.fill(x,70,z,x,74,z,'white_terracotta')
                b.set(x,75,z,'deepslate_tiles')
                b.set(x,76,z,'deepslate_tile_slab')
                for t in (-1,1):
                    b.set(x,75,z+t,'deepslate_tile_slab')
            x=3394+3*s
            b.fill(x,68,z-1,x,70,z+1,'polished_andesite')
            b.fill(x,71,z-1,x,74,z+1,'stripped_dark_oak_log')
            b.fill(x-s,69,z,x-s,72,z+2*j,'mangrove_planks')
            b.set(x-s,71,z+3*j,'dark_oak_button[face=wall,facing='+('south'if j>0 else 'north')+']')
            b.fill(x-s,73,z,x-s,73,z+2*j,'dark_oak_planks')
        for d in (-1,0,1):
            b.fill(3391,74,z+d,3397,74,z+d,'stripped_dark_oak_log[axis=x]')
        b.fill(3390,75,z-1,3398,75,z+1,'deepslate_tiles')
        for s in (-1,1):
            b.fill(3390,75,z+2*s,3398,75,z+2*s,'deepslate_tile_stairs[facing='+('north' if s>0 else 'south')+']')
        b.fill(3390,76,z,3398,76,z,'polished_deepslate')
        b.fill(3392,68,z-1,3396,68,z+1,'polished_andesite')
        b.fill(3393,68,z,3395,68,z,'smooth_stone')
    # 北段夹道直抵闸西一带，路面宽、铺法随踏步转折取定。
    b.fill(3391,68,1209,3397,68,1214,'andesite')
    b.fill(3388,68,1209,3394,68,1213,'andesite')
    b.fill(3388,68,873,3392,68,1212,'andesite')
    # 窄道直铺，路心按土石混铺处理，边缘不画标线。
    rng=Random(630576)
    for z in range(874,1209):
        for x in range(3388,3393):
            stones=('tuff','andesite','coarse_dirt','stone','andesite') if x in (3388,3392) else ('packed_mud','stone','andesite','andesite','andesite','andesite','tuff')
            b.set(x,68,z,rng.choice(stones))
    b.fill(3389,68,870,3396,68,874,'andesite')
    b.fill(3394,68,868,3396,68,874,'polished_andesite')
    b.fill(3392,68,1215,3396,68,1215,'andesite')
    b.fill(3392,68,1273,3396,68,1273,'andesite')


def _ming_seats63(b):
    """图90、91取两座，摹其明间比例。样077-1两外侧各成对的条带今化作低阶。"""
    z=1244
    for sign in (-1,1):
        q=3394+sign*18
        # 现柱中宽十八，原三段各六。以晚图加宽明间，梁和旧柱一起转移。
        for s in (-1,1):
            a=z+3*s
            c=z+5*s
            for x in range(q-6,q+7):
                for y in range(70,78):
                    state=b.get(x,y,a)
                    if y>=76 and (not state or 'deepslate' in state):continue
                    if state is not None:b.set(x,y,c,state)
                    # 移梁只移木作。旧梁背面依相邻同坡瓦层收缝，保留旧檐面。
                    backing=b.get(x,y,z) if y>=76 else None
                    if backing:b.set(x,y,a,backing)
                    else:b.blocks.pop((x,y,a),None)
            for d in (-1,1):
                x=q+d*4
                # 次间收作槛墙小格窗，保留端柱、外檐挑头与明间正额。
                b.fill(x,70,z+6*s,x,70,z+8*s,'stone_bricks')
                b.fill(x,71,z+6*s,x,71,z+8*s,'mangrove_planks')
                b.fill(x,72,z+6*s,x,73,z+8*s,'mangrove_fence')
                b.fill(x,72,z+7*s,x,73,z+7*s,'stripped_mangrove_log')
                b.fill(x,74,z+6*s,x,74,z+8*s,'cyan_terracotta')
                b.set(x,70,c,'smooth_quartz')
                b.fill(x,71,c,x,74,c,'stripped_mangrove_log')
                b.set(x,75,c,'stripped_mangrove_log[axis=x]')
                b.fill(x,74,z+2*s,x,74,z+4*s,'cyan_terracotta')
                b.fill(x,75,z+2*s,x,75,z+4*s,'stripped_mangrove_log[axis=z]')
                b.set(x+d,74,c,'chiseled_sandstone')
                b.set(x+d,75,c,'cyan_terracotta')
                b.set(x+d,75,z+4*s,'dark_prismarine_stairs[half=top,facing='+('south'if s>0 else 'north')+']')
                b.set(x+2*d,75,c,'dark_oak_stairs[half=top,facing='+('east'if d<0 else 'west')+']')
                b.set(x+d,73,c,'lantern[hanging=true]')
            b.fill(q-3,75,c,q+3,75,c,'stripped_mangrove_log[axis=x]')
            b.fill(q-1,77,c,q+1,77,c,'stripped_mangrove_log[axis=x]')
            b.fill(q,76,c,q,76,c,'red_terracotta')
            # 不据铁门之名移来铁扇。两重板扇在门道内折向夹院，铁件只作点缀。
            jamb=q+sign*2
            end=jamb-sign*4
            b.set(jamb,70,c,'polished_diorite')
            b.fill(jamb,71,c,jamb,74,c,'stripped_dark_oak_log')
            b.fill(jamb,70,z+4*s,end,73,z+4*s,'mangrove_planks')
            b.fill(jamb,74,z+4*s,end,74,z+4*s,'dark_oak_planks')
            b.fill(end,70,z+4*s,end,73,z+4*s,'stripped_mangrove_log')
            # 在门背补上下横带，露出木扇内折的一面。
            for y in (70,73):
                b.fill(jamb-sign,y,z+4*s,end+sign,y,z+4*s,'stripped_mangrove_log[axis=x]')
            for d in (1,3):
                b.set(jamb-sign*d,72,z+3*s,'polished_blackstone_button[face=wall,facing='+('north'if s>0 else 'south')+']')
            b.fill(q-3,69,z+4*s,q+3,69,z+4*s,'polished_diorite')
        b.fill(q+sign*2,75,z-5,q+sign*2,75,z+5,'stripped_dark_oak_log[axis=z]')
        b.fill(q+sign*2,69,z-3,q+sign*2,69,z+3,'smooth_stone')
        for d in (-1,1):
            b.fill(q+6*d,69,z-3,q+6*d,69,z+3,'stone_brick_stairs[facing='+('west' if d>0 else 'east')+']')
        # 踏道带的重复横线不作清代实测步数。现门台高一格，分两级，就中接路。
        for s in (-1,1):
            for k in range(4,15):
                v=z+s*k
                for d in (6,7,8,9):
                    x=q+d*sign
                    b.set(x,68,v,'polished_andesite' if d in (6,9) or k%3==0 else 'stone_bricks')
                    if k<=6:
                        b.set(x,69,v,'polished_diorite' if d in (6,9) else 'polished_andesite')
                    elif k<=10:
                        b.set(x,69,v,'smooth_stone_slab' if d in (6,9) else 'stone_brick_slab')
                    if k==4 and d==9:b.set(x,70,v,'polished_diorite_slab')
        b.fill(q+6*sign,69,z-3,q+9*sign,69,z+3,'polished_andesite')
        b.fill(q+10*sign,69,z-3,q+10*sign,69,z+3,'polished_andesite_stairs[facing='+('east' if sign<0 else 'west')+']')
    # 夹院两腰门间恢复连续地面，不把旧图中间的网格通铺为有顶大殿。
    b.fill(3392,68,1219,3396,68,1269,'andesite')
    b.fill(3383,68,1241,3405,68,1247,'polished_andesite')
    b.fill(3391,68,1241,3397,68,1247,'smooth_stone')


def _ming_flanks135(b):
    """样1203与故宫书00005462。西门南、东门北各一短座，按两格附屋概括，不题名。"""
    for sign, ridge, middle in ((-1,3372,1264),(1,3416,1224)):
        # 檐下落在既有门坪内，背墙各离旧墙一格。门近原阶，远间设窗。
        front=ridge+2*sign
        rear=ridge-2*sign
        for d in range(-5,6):
            z=middle+d*sign
            b.fill(rear,68,z,front,68,z,'stone_bricks')
            if abs(d)<5:
                b.fill(ridge-1,68,z,ridge+1,68,z,'polished_andesite' if d==0 else 'andesite')
            b.fill(rear,69,z,rear,72,z,'white_terracotta')
            b.set(rear,69,z,'stone_bricks')
            if abs(d)==5:
                b.fill(rear,69,z,front,69,z,'stone_bricks')
                b.fill(rear,70,z,front,72,z,'white_terracotta')
                b.set(ridge,72,z,'chiseled_stone_bricks')
            if d in (-5,0,5):
                for x in (front,rear):
                    b.set(x,69,z,'polished_diorite')
                    b.fill(x,70,z,x,72,z,'stripped_dark_oak_log')
                b.fill(rear,73,z,front,73,z,'stripped_spruce_log[axis=x]')
            elif d<0:
                b.set(front,69,z,'stone_bricks')
                b.set(front,70,z,'dark_oak_planks')
                b.fill(front,71,z,front,72,z,'spruce_fence' if d in (-3,-2) else 'stripped_spruce_log')
            elif d in (1,4):
                b.fill(front,69,z,front,72,z,'stripped_spruce_log')
                b.fill(front-sign,69,z,front-sign,72,z,'dark_oak_planks')
            else:
                b.set(front,68,z,'smooth_stone')
                b.set(front,72,z,'stripped_dark_oak_log[axis=z]')
            if d>=1:
                b.set(front+sign,68,z,'polished_andesite' if 1<d<4 else 'andesite')
        # 低檐两坡，不借用原墙帽，不在门阶上加铺。室内檩下留一盏灯。
        for x in (front,rear):
            b.fill(x,73,middle-5,x,73,middle+5,'stripped_dark_oak_log[axis=z]')
        b.fill(ridge,74,middle-5,ridge,74,middle+5,'stripped_spruce_log[axis=z]')
        b.set(ridge,73,middle+2*sign,'lantern[hanging=true]')
        for side in (-1,1):
            direction='east' if side<0 else 'west'
            for z in range(middle-5,middle+6):
                b.set(ridge+side,74,z,'deepslate_tiles')
                b.set(ridge+2*side,74,z,'deepslate_tile_slab')
                b.set(ridge+3*side,73,z,'deepslate_tile_stairs[facing='+direction+']')
                if (z-middle)%5==0:
                    b.set(ridge+3*side,72,z,'dark_oak_stairs[half=top,facing='+direction+']')
        b.fill(ridge,75,middle-5,ridge,75,middle+5,'deepslate_tiles')
        b.fill(ridge,76,middle-5,ridge,76,middle+5,'deepslate_brick_slab')
        for z in (middle-5,middle+5):
            b.fill(ridge-1,73,z,ridge+1,73,z,'stone_bricks')
            b.set(ridge,74,z,'stone_bricks')
            b.set(ridge,76,z,'polished_deepslate')


def _ming_bank63(b):
    """图91西口收腮、图90闸间水段，样986收口。只做干岸及西面肩道，东侧石钟式墙仍封实。"""
    # 台阶上到五券本身，既有四墩、券腹、东面栏板及水源都不动。
    for z in range(840,865):
        b.fill(3396,71,z,3397,71,z,'polished_andesite')
        b.fill(3396,72,z,3397,72,z,'air')
        b.set(3395,71,z,'stone_brick_stairs[facing=east,half=top]')
        b.set(3395,72,z,'smooth_stone_slab')
        if z in (840,844,848,856,860,864):
            b.set(3395,71,z,'chiseled_stone_bricks')
            b.set(3395,72,z,'polished_diorite')
    for j in (-1,1):
        face='north' if j>0 else 'south'
        for i in range(1,4):
            z=852+(12+i)*j
            y=72-i
            b.fill(3396,67,z,3397,y-1,z,'stone_bricks')
            b.fill(3396,y,z,3397,y,z,'polished_andesite_stairs[facing='+face+']')
            b.fill(3395,67,z,3395,y,z,'polished_diorite')
            b.set(3395,y+1,z,'smooth_stone_slab')
        b.fill(3394,68,852+16*j,3396,68,852+18*j,'polished_andesite')
        # R115 两头皆西低东高，向西下接原低道，横移半级可转上券面。
        b.set(3397,69,852+16*j,'polished_andesite_stairs[facing=east]')
        # 先落在两岸实地。岸石到水面的退让沿原岸逐格取，不把西阔口也做成五券。
        for x in range(3364,3392):
            v=(839 if x<3387 else 838) if j<0 else (863 if x<3389 else 864)
            b.fill(x,64,v,x,66,v,'stone_bricks')
            b.set(x,67,v,'polished_andesite')
            b.set(x,68,v,'smooth_stone' if x%5==0 else 'polished_andesite')
            if x<3380:
                # 折角收向西墙端，留原水上方通透。石尾贴地收，不补未定的过沟板。
                r=min(4,(3380-x)//2)
                b.fill(x,64,v+j,x,67,v+j*(r+1),'stone_bricks')
                b.fill(x,68,v+j,x,68,v+j*(r+1),'stone_bricks')
                # 西墙南段压脚落在条石尾端。只接实墙芯，墙旁余石仍为半级。
                b.set(x,69,v+j*(r+1),'stone_bricks' if j>0 and x==3364 else 'smooth_stone_slab')
        b.fill(3392,68,852+13*j,3394,68,852+13*j,'polished_andesite')
        for x in (3392,3393,3394):
            z=852+12*j
            b.fill(x,64,z,x,67,z,'stone_bricks')
            b.set(x,68,z,'polished_andesite')
    # 北岸登记点保留在原地的脚面68，踏一步接上闸顶北端。
    b.fill(3387,64,834,3392,67,835,'stone_bricks')
    b.fill(3387,67,834,3392,67,835,'polished_andesite')
    b.set(3387,67,834,'cobblestone')
    b.fill(3387,68,834,3392,68,835,'cave_air')
    b.fill(3393,67,834,3393,67,835,'stone_bricks')
    b.fill(3393,68,834,3393,68,835,'polished_andesite_stairs[facing=east]')
    b.fill(3363,64,866,3365,69,867,'stone_bricks')
    b.fill(3363,70,866,3365,70,866,'polished_andesite')


def _chunhe_yard64(b):
    """样1203岗南长房西侧长折线、样1704两端短界。房列与小院分界相衔，随地起墙。"""
    # #0 p218 u282..316 v2196，折至 v2229。山线在南而墙线在北，分开收。
    # X2229 已有 Z1978..1988。靠石坡只接窄墙，不推平两座旧岗或在山顶另设关楼。
    def crest(x,z,cap,axis):
        floor=68
        while floor<76 and b.get(x,floor+1,z) in ('grass_block','andesite','dirt','tuff'):
            floor+=1
        for y in range(69,cap):
            if y<floor:continue
            b.set(x,y,z,'stone_bricks' if y<=floor+1 else ('polished_andesite' if y==floor+2 else 'white_terracotta'))
        b.set(x,cap,z,'deepslate_tiles')
        b.set(x,cap+1,z,'deepslate_tile_slab')
        for d in (-1,1):
            if axis==0:i,k,face=x,z+d,('north' if d>0 else 'south')
            else:i,k,face=x+d,z,('west' if d>0 else 'east')
            if b.get(i,cap,k) in (None,'air'):
                b.set(i,cap,k,'deepslate_tile_stairs[facing='+face+']')
    for x in range(2201,2230):
        cap=73 if x<=2219 else 74 if x<=2222 else 75 if x<=2225 else 76 if x<=2227 else 77
        crest(x,1955,cap,0)
    for z in range(1956,1978):
        cap=77 if z<=1973 else 76 if z<=1975 else 75
        crest(2229,z,cap,1)
    for x,z,h in ((2201,1955,73),(2229,1955,77),(2229,1977,75)):
        b.set(x,h+1,z,'polished_deepslate')
    # 原东列屋南山、南屋东山与短横墙围出转角。开一处横墙小门，外面仍沿新墙折东。
    # 晚图有短凸框，具体门向和出入口为推拟。铺地落在原来路之外。
    b.fill(2202,68,1948,2208,68,1954,'andesite')
    b.fill(2204,68,1948,2206,68,1953,'polished_andesite')
    b.fill(2209,68,1953,2211,68,1953,'andesite')
    for x in (2203,2207):
        b.set(x,69,1951,'polished_andesite')
        b.fill(x,70,1951,x,72,1951,'stripped_dark_oak_log')
        b.set(x,73,1951,'stripped_spruce_log[axis=x]')
        b.fill(x,69,1950,x,71,1950,'spruce_planks')
        b.set(x,72,1950,'dark_oak_log[axis=z]')
    b.fill(2204,69,1951,2206,71,1951,'air')
    b.fill(2204,72,1951,2206,72,1951,'stripped_dark_oak_log[axis=x]')
    b.fill(2204,73,1951,2206,73,1951,'deepslate_tiles')
    b.fill(2203,74,1951,2207,74,1951,'polished_deepslate_slab')
    for j in (-1,1):
        b.fill(2202,73,1951+j,2208,73,1951+j,'deepslate_tile_stairs[facing='+('north' if j>0 else 'south')+']')
    # 通门收窄于原山面之内，山柱上枋不动，东列向南下台，南屋向东下台。
    b.fill(2204,70,1944,2206,70,1944,'air')
    b.fill(2204,70,1946,2206,72,1946,'air')
    b.fill(2204,69,1947,2206,69,1947,'stone_brick_stairs[facing=north]')
    b.fill(2203,73,1946,2207,73,1946,'dark_oak_log[axis=x]')
    for x in (2203,2207):
        b.set(x,70,1946,'polished_andesite')
        b.fill(x,71,1946,x,72,1946,'stripped_spruce_log')
        b.fill(x,70,1945,x,72,1945,'spruce_planks')
    b.fill(2200,70,1948,2200,72,1950,'air')
    b.fill(2201,69,1948,2201,69,1950,'stone_brick_stairs[facing=west]')
    b.fill(2200,73,1947,2200,73,1951,'dark_oak_log[axis=z]')
    for z in (1947,1951):
        b.set(2200,70,z,'polished_andesite')
        b.fill(2200,71,z,2200,72,z,'stripped_spruce_log')
    # 南两组各三间，两门仍通山口。照原纵梁分侧室，不把前版的示意桌炕当原陈设。
    for q,r in ((2170,3),(2190,4)):
        b.fill(q-6,70,1949,q-4,71,1951,'air')
        b.fill(q+3,70,1950,q+5,71,1950,'air')
        for j in (-1,1):
            x=q+j*r
            b.fill(x,73,1947,x,73,1953,'dark_oak_log[axis=z]')
            for k in (-1,1):
                z=1950+2*k
                b.fill(x,70,z,x,72,z,'stripped_spruce_log')
                b.set(x,70,z,'polished_andesite')
            b.fill(x,69,1949,x,69,1951,'stripped_spruce_log[axis=z]')
        b.fill(q-r+1,74,1950,q+r-1,74,1950,'dark_oak_log[axis=x]')
        b.set(q,73,1950,'lantern[hanging=true]')


def _chunhe_flanks64(b):
    """#0 页192西纵屋中间十字，页218内线薄。保留原有穿堂，进深内作两侧间和一条柱内走道。"""
    # 两道格心在 X2105、Z1942。横向只在梁底和铺地提示，东半可自小巷穿过山面。
    for j in (-1,1):
        b.fill(2104,70,1942+6*j,2106,70,1942+6*j,'air')
        for k in range(2,8):
            z=1942+j*k
            b.set(2105,70,z,'spruce_planks')
            if k in (2,5,7):
                b.fill(2105,70,z,2105,72,z,'stripped_spruce_log')
            else:
                b.set(2105,71,z,'spruce_planks')
                b.set(2105,72,z,'spruce_fence')
            b.set(2105,73,z,'stripped_dark_oak_log[axis=z]')
        z=1942+j*8
        b.fill(2106,70,z,2108,72,z,'air')
        b.fill(2105,73,z,2109,73,z,'stripped_dark_oak_log[axis=x]')
        b.fill(2105,70,z,2105,72,z,'stripped_spruce_log')
        # 南口阶嵌于山面，保全三格宽的原转街。北口在转墙以东。
        if j>0:b.fill(2106,69,z,2108,69,z,'stone_brick_stairs[facing=north]')
        else:
            b.fill(2106,69,z,2108,69,z,'polished_andesite')
            b.fill(2106,69,z-1,2108,69,z-1,'stone_brick_stairs[facing=south]')
            b.fill(2106,68,z-3,2108,68,z-2,'andesite')
        for x in (2106,2108):
            b.set(x,72,z,'stripped_spruce_log[axis=x]')
        # 各分间临横屋或短巷，西室保留边槛，上窗下板。
        b.fill(2102,70,1942+j*7,2104,70,1942+j*7,'spruce_slab')
        # 原东门两侧通高折扇各入室一格，改收至门柱，免在侧向通廊中突然缩口。
        b.fill(2108,70,1942+2*j,2108,72,1942+2*j,'air')
        b.set(2108,73,1942+2*j,'stripped_spruce_log[axis=x]')
        for x in (2101,2109):
            b.fill(x,71,1942+6*j,x,72,1942+6*j,'stripped_spruce_log')
            b.set(x,73,1942+3*j,'stripped_spruce_log')
    for z in range(1935,1950):
        b.set(2107,69,z,'smooth_stone' if z in (1939,1945) else 'polished_andesite')
    b.fill(2101,69,1941,2109,69,1943,'stripped_spruce_log[axis=x]')
    b.fill(2102,74,1942,2108,74,1942,'stripped_dark_oak_log[axis=x]')
    # 关西水汊以东、折岗以南另有南北对房。样1704北座前一窄带，样1203仍可见。
    # 借旧门前石台出一进浅廊，穿梁不挑至外路。门间落在原柱网，地面留过巷。
    b.fill(2102,69,1992,2118,69,1995,'andesite')
    for x in (2102,2107,2113,2118):
        b.set(x,70,1995,'polished_andesite')
        b.fill(x,71,1995,x,73,1995,'stripped_spruce_log')
        b.fill(x,74,1992,x,74,1995,'dark_oak_log[axis=z]')
        b.set(x,73,1994,'dark_oak_stairs[facing=south,half=top]')
        b.set(x,73,1996,'dark_oak_stairs[facing=north,half=top]')
        b.set(x,73,1991,'stripped_spruce_log')
    for x in range(2102,2119):
        if x not in (2102,2107,2113,2118):
            b.set(x,73,1995,'stripped_spruce_log[axis=x]')
            b.set(x,74,1995,'spruce_planks')
        b.set(x,69,1995,'polished_andesite')
        b.set(x,69,1992,'polished_andesite')
        # 原前檐在75，平接后随坡两次落半格。两端随封檐转下。
        end=x in (2102,2118)
        b.set(x,75,1992,'polished_deepslate' if end else 'deepslate_tiles')
        b.set(x,75,1993,'polished_deepslate_slab' if end else 'deepslate_tile_slab')
        b.set(x,74,1993,'spruce_planks' if x not in (2102,2107,2113,2118) else 'dark_oak_log[axis=z]')
        b.set(x,74,1994,'polished_deepslate' if end else 'deepslate_tiles')
        b.set(x,75,1994,'deepslate_tile_slab')
        if x in (2102,2118):b.set(x,75,1995,'polished_deepslate_slab')
        b.set(x,74,1996,'polished_deepslate_slab' if end else 'deepslate_tile_slab')
    for x in (2104,2116):
        b.set(x,74,1993,'dark_oak_log[axis=z]')
        b.set(x,73,1993,'lantern[hanging=true]')
    b.fill(2108,69,1996,2112,69,1996,'stone_brick_stairs[facing=north]')
    b.fill(2101,69,1993,2101,69,1994,'stone_brick_stairs[facing=east]')
    b.fill(2119,69,1993,2119,69,1994,'stone_brick_stairs[facing=west]')
    # 旧北房后口顶住土岗，改作高窗。两屋仍各向院内开，南房保留南向过道。
    b.fill(2108,69,1985,2112,70,1985,'stone_bricks')
    for x in range(2108,2113):
        b.set(x,71,1985,'stripped_spruce_log[axis=x]')
        b.set(x,72,1985,'spruce_fence' if x!=2110 else 'stripped_spruce_log')
    for z in (1988,2006):
        b.fill(2104,70,z-1,2106,71,z+1,'air')
        b.fill(2113,70,z,2115,71,z,'air')
        for x in (2107,2113):
            b.fill(x,73,z-3,x,73,z+3,'stripped_spruce_log[axis=z]')
            for i in (-1,1):
                b.fill(x,70,z+2*i,x,72,z+2*i,'stripped_spruce_log')
                b.set(x,72,z+i,'spruce_fence')
        b.fill(2108,74,z,2112,74,z,'dark_oak_log[axis=x]')
        b.set(2110,73,z,'lantern[hanging=true]')
        for u in (2104,2116):
            b.fill(u-1,70,z-2,u+1,70,z-2,'spruce_slab')
    b.fill(2109,68,1997,2111,68,2000,'andesite')


def _chunhe_pass64(b):
    """岗下横屋十轴九间。柱间通隔置于轴上，三处南门与中央北口均保留。"""
    axes=(2230,2236,2243,2249,2255,2263,2269,2275,2282,2288)
    # 山墙外有空地的一头开侧扇。踏步落在院内，避开墙转角及主街。
    for z in (1991,1992,1993):
        b.fill(2230,70,z,2230,72,z,'air')
        b.set(2232,70,z,'air')
        b.set(2230,69,z,'polished_andesite')
        b.set(2228,69,z,'stone_brick_stairs[facing=east]')
        b.fill(2225,68,z,2228,68,z,'andesite')
    for z in (1990,1994):
        b.set(2230,70,z,'polished_andesite')
        b.fill(2230,71,z,2230,72,z,'stripped_spruce_log')
        b.fill(2231,70,z,2232,72,z,'spruce_planks')
        b.set(2232,72,z,'stripped_dark_oak_log')
    b.fill(2230,73,1990,2230,73,1994,'dark_oak_log[axis=z]')
    # 减少原来每间同一做法。旧三段分界用整扇，三组次间用半扇，窗下接短槛。
    # 进深八格，中间三格为全长可走。宽窄以现有门枕和柱位为约束，不增原图以外的房列。
    for x in axes[1:-1]:
        strong=x in (2249,2269)
        b.fill(x,73,1989,x,73,1995,'dark_oak_log[axis=z]' if strong else 'stripped_spruce_log[axis=z]')
        b.fill(x,69,1991,x,69,1993,'stripped_spruce_log[axis=z]')
        for j in (-1,1):
            q=1992+2*j
            b.set(x,70,q,'polished_andesite')
            b.fill(x,71,q,x,72,q,'stripped_dark_oak_log' if strong else 'stripped_spruce_log')
            b.set(x,70,q+j,'dark_oak_planks' if strong else 'spruce_planks')
            b.set(x,71,q+j,'spruce_planks' if strong else 'spruce_fence')
            b.set(x,72,q+j,'spruce_fence')
            if strong:
                b.set(x,72,q-j,'dark_oak_stairs[half=top,facing='+('south' if j>0 else 'north')+']')
    for x in (2239,2259,2279):
        for j in (-1,1):
            for s in (-1,1):
                if s<0 and x!=2259:continue
                u=x+2*j
                b.set(u,70,1992+4*s,'polished_andesite')
                b.fill(u,71,1992+4*s,u,72,1992+4*s,'stripped_dark_oak_log')
                b.fill(u,70,1992+s*2,u,71,1992+s*3,'spruce_planks')
                b.fill(u,72,1992+s*2,u,72,1992+s*3,'stripped_spruce_log[axis=z]')
                b.set(u,71,1992+s*2,'stripped_spruce_log')
        b.fill(x-2,73,1996,x+2,73,1996,'dark_oak_log[axis=x]')
    # 标明门前石脚，与柱中对正。旧通行踏步不抬标高。
    for x in axes[1:-1]:
        b.set(x,69,1997,'polished_andesite')
        b.set(x,74,1997,'dark_oak_log[axis=z]')
        b.set(x,73,1997,'dark_oak_stairs[facing=north,half=top]')


def _chunhe_pair64(b):
    """样1704、样1203。西汊与南折墙夹地，折岗以南另两座短横屋。只取三间体量。"""
    # 样1203两座的内分线相对（原页列178、184），外角略错。按原夹道内宽同取十二格。
    # 面向相对，台阶各守三格。隔岗间小框在晚图无相应屋界，不添建。
    x,d=2104,2
    for r,t,z,out in ((2099,2110,2076,1),(2098,2109,2086,-1)):
        j=z+out*d
        b.fill(r,69,z-d,t,69,z+d,'stone_bricks')
        b.fill(r+1,69,z-d+1,t-1,69,z+d-1,'spruce_planks')
        b.fill(x-1,69,j,x+1,69,j,'polished_andesite')
        b.fill(x-1,69,j+out,x+1,69,j+out,'stone_brick_stairs[facing='+('north' if out>0 else 'south')+']')
        for i in (r,t):
            b.fill(i,70,z-d,i,70,z+d,'polished_andesite')
            b.fill(i,71,z-d,i,74,z+d,'light_gray_terracotta')
            b.fill(i,73,z-d,i,73,z+d,'stripped_spruce_log[axis=z]')
        # 依各屋外轮廓作一进，不从横线推定多院。次间以短槛扇分开，明间朝内。
        for l in (-1,1):
            k=z+l*d
            b.fill(r,73,k,t,73,k,'dark_oak_log[axis=x]')
            for i in range(r+1,t):
                if k==j and abs(i-x)<=1:continue
                b.set(i,70,k,'spruce_planks' if k==j else 'stone_bricks')
                b.set(i,71,k,'birch_fence' if k==j else 'light_gray_terracotta')
                b.set(i,72,k,'spruce_fence' if k!=j else 'birch_fence')
            for i in (r,x-2,x+2,t):
                b.set(i,70,k,'polished_andesite')
                b.fill(i,71,k,i,73,k,'stripped_spruce_log')
                b.set(i,73,k+l,'dark_oak_stairs[facing='+('north' if l>0 else 'south')+',half=top]')
        for i in (x-2,x+2):
            b.fill(i,73,z-d+1,i,73,z+d-1,'dark_oak_log[axis=z]')
            b.fill(i,70,z-d+1,i,72,z-d+1,'stripped_spruce_log')
            b.fill(i,70,z+d-1,i,72,z+d-1,'stripped_spruce_log')
        # 两端短枋出挑，槛窗收在柱脚之间，檐底留明间。木色与扇式是模型表达。
        for i in (r,x-2,x+2,t):
            b.set(i,73,j+out,'stripped_dark_oak_log[axis=z]')
            b.set(i,72,j+out,'dark_oak_stairs[facing='+('north' if out>0 else 'south')+',half=top]')
        for i in range(r+1,t):
            if abs(i-x)!=2:
                b.set(i,73,j+out,'spruce_slab[type=top]')
        # 两屋同一檐高，脊随进深，山墙封至瓦底。保持两侧原有石路净空。
        b.fill(r,74,z-d,t,74,z+d,'spruce_planks')
        b.fill(x-2,74,z,x+2,74,z,'stripped_dark_oak_log[axis=x]')
        b.set(x,73,z,'lantern[hanging=true]')
        for k in range(-d-1,d+2):
            h=74+(d+2-abs(k))//2
            tile='deepslate_tile_slab' if (d+2-abs(k))%2 else 'deepslate_tiles'
            if h>75:
                for i in (r,t):b.fill(i,75,z+k,i,h-1,z+k,'stone_bricks')
            if h>74:b.fill(r+1,h-1,z+k,t-1,h-1,z+k,'spruce_planks')
            if k==0:
                b.fill(r,h,z,t,h,z,'polished_deepslate')
                b.fill(r+1,h+1,z,t-1,h+1,z,'polished_deepslate_slab')
            else:b.fill(r,h,z+k,t,h,z+k,tile)
            for i in (r,t):
                b.set(i,h,z+k,'polished_deepslate_slab' if tile.endswith('_slab') and k!=0 else 'polished_deepslate')
                if k==0:b.set(i,h+1,z,'polished_deepslate')


def _ruofan_path137(b):
    """样032-1亭南短划分向西南和曲廊。依原山势折降，保留亭东南下层石径。"""
    # 北板门内的旧路到 Z185 便止。借平地绕石脚，走到西阶，最后六格让原石鼻。
    for z in range(186,214):
        x0=2309 if 193<=z<=198 else 2308 if z<208 else 2307
        for x in (x0,x0+1):
            t=(x*3+z*7+x*z)%11
            b.set(x,68,z,'andesite' if t<5 else 'gravel' if t<7 else 'coarse_dirt')

    # 踏面顺原石骨，不动亭柱和抱厦。高程为方块级，石磴数、石料和宽度为推拟。
    def tread(x,y,z,face=None,top=0):
        if top>y:
            b.fill(x,y+1,z,x,top,z,'air')
        if face:
            b.set(x,y,z,'andesite_stairs[facing='+face+']')
        else:
            b.set(x,y,z,'polished_andesite' if (x+z)%3 else 'andesite')

    # 原亭口三块向北的灰砖阶不动。下一级分流，斜向两支落在原坡脚与折廊。
    for x in range(2323,2326):
        tread(x,76,222,'north',77)
        if x<2325:
            tread(x,75,223,top=77 if x==2323 else 76)
            tread(x,75,224,top=76 if x==2323 else 75)

    # 西南股绕过中间的石脊。上限取冻结稿原石顶，不清空整片。
    for z,tops in ((223,(73,75,75,76,77)),(224,(73,73,75,75,76))):
        for x,top in enumerate(tops,2318):
            if x<2320:
                tread(x,72,z,top=top)
            else:
                tread(x,73+x-2320,z,'east',top)
    for x,tops in ((2318,(72,71,72,70)),(2319,(72,72,71,70))):
        for z,top in enumerate(tops,225):
            tread(x,72-(z-225),z,'north',top)
    b.set(2319,69,229,'air')

    # 东股借原石顶。坡下低路留空，挑石从两侧咬入，不往路中补柱。
    for z,tops in ((223,(76,75,74,75,75,75,74)),(224,(75,75,75,74,75,74,73))):
        for x,top in enumerate(tops,2325):
            if x<=2326:
                tread(x,75-(x-2325),z,'west',top)
            else:
                tread(x,73,z,top=top)
                b.set(x,72,z,'tuff' if x in (2327,2331) else 'andesite_slab[type=top]')
    for x,top in enumerate((73,74,73),2332):
        tread(x,73-(x-2332),224,'west',top)
    # 两级整方台沿分作四个半阶。向东借现有柱间开口入廊，原柱脚不移。
    for x in (2335,2336):
        tread(x,70,224,'south',72 if x==2335 else 70)
        tread(x,69,223,'south')
    b.set(2332,72,223,'andesite')
    for x,t in ((2333,72),(2334,71)):
        b.fill(x,69,223,x,t-1,223,'tuff')
        b.set(x,t,223,'andesite')
    b.set(2334,73,223,'air')
    for z in (221,222):
        b.set(2334,73,z,'air')


def _rf65_gates(b):
    """样032-1 只绘西部。北板扉、南门楼仍循原门心，南收肩就图中折线。"""
    # 板门向院内折，横穿带、轴脚在扇侧；留原墙、头枋和三格过道。
    for d in (-1,1):
        z=132+2*d
        b.set(2306,69,z,'polished_andesite')
        b.fill(2306,70,z,2306,72,z,'dark_oak_log')
        b.set(2305,69,z+d,'stone_brick_stairs[facing=east]')
        b.set(2307,69,z+d,'stone_brick_stairs[facing=west]')
        for y in (70,72):
            b.set(2305,y,z,'dark_oak_trapdoor[open=true,facing=west]')
            b.set(2308,y,z,'stripped_dark_oak_log[axis=x]')
        b.fill(2305,73,z+d,2307,73,z+d,'stripped_spruce_log[axis=x]')
        for x in (2305,2307):
            b.set(x,74,z+d,'deepslate_tile_slab')
    # 中段进深约七，两端收三。出檐仍用旧门楼，不再按夹室门窗开两旁。
    b.fill(2303,69,219,2309,75,231,'air')
    b.fill(2303,69,222,2309,69,228,'polished_andesite')
    for x in (2302,2310):
        b.fill(x,69,223,x,69,227,'stone_brick_stairs[facing='+('east'if x<2306 else 'west')+']')
    for d in (-1,1):
        for k,w in ((4,3),(5,3),(6,2),(7,2),(8,1)):
            z=225+d*k
            h=75 if k<=6 else 74 if k==7 else 73
            b.fill(2306-w,69,z,2306+w,70,z,'stone_bricks')
            b.fill(2306-w,71,z,2306+w,h-1,z,'white_terracotta')
            b.fill(2306-w,h,z,2306+w,h,z,'dark_oak_log[axis=x]'if k<7 else 'deepslate_tiles')
            if k>=7:b.fill(2306-w,h+1,z,2306+w,h+1,z,'deepslate_tile_slab')
        j=225+d*4
        for x in (2303,2309):
            b.set(x,70,j,'smooth_stone')
            b.fill(x,71,j,x,75,j,'stripped_mangrove_log')
            b.set(x,74,j-d,'spruce_stairs[half=top,facing='+('north'if d<0 else 'south')+']')
        # 门扇在穿堂内侧，贴边留五格。两端檩下收枋，门口不配匾。
        b.fill(2305,70,j-d,2308,73,j-d,'dark_oak_planks')
        for y in (70,73):b.fill(2305,y,j-d,2308,y,j-d,'stripped_dark_oak_log[axis=x]')
        b.set(2305,70,j-d,'polished_andesite')
        b.fill(2305,71,j-d,2305,74,j-d,'dark_oak_log')
        b.fill(2303,75,j-d,2309,75,j-d,'stripped_spruce_log[axis=x]')
        for u in (-1,1):
            b.fill(2306+3*u,75,j,2306+4*u,75,j,'dark_oak_log[axis=x]')
    for x in (2303,2305,2309):
        b.fill(x,75,221,x,75,229,'dark_oak_log[axis=z]')
    b.fill(2306,76,221,2306,76,229,'stripped_spruce_log[axis=z]')
    b.set(2306,75,225,'lantern[hanging=true]')


def _rf65_shore(b):
    """样1704、1203上下两列柱线对应。以山堂为准，把南屋移到其正南。不配匾。"""
    from voxel import B
    # 只撤去旧 hall 的自有点。岸石、道路和台地由原区继续掌管。
    old=B()
    hall(old,2411,69,225,21,11,3,roof='juan_xie',style='garden',base=2,h=7)
    ruofan._plant(old,2440,226,12,'willow',8318)
    for p,s in old.blocks.items():
        if b.get(*p)==s:b.blocks.pop(p)
    # 原柳为分区补植，树冠与校正后的东山相穿。同岸东让十格。
    ruofan._plant(b,2450,226,12,'willow',8318)
    # 屋后贴坡，不沿用通式背面第二道踏跺。随山石收墙脚，山体不削为平地。
    for x in range(2416,2439):
        for z in range(219,232):
            for y in range(71,77):
                if b.get(x,y,z) in ruofan.ROCKS+('grass_block','dirt','stone'):b.set(x,y,z,'air')
    house=B()
    hall(house,2427,69,225,21,11,3,roof='juan_xie',style='garden',base=2,h=7,interior=False)
    for (x,y,z),s in house.blocks.items():
        if y<=70 and z<219:continue
        b.set(x,y,z,s)
    # 两处实际墙脚均按六、八、六落轴。北间原会直对土岗，作高窗。南檐压槛，明间折扇。
    for x in range(2424,2431):
        b.fill(x,71,220,x,72,220,'stone_bricks')
        b.set(x,73,220,'stripped_spruce_log[axis=x]')
        b.set(x,74,220,'white_stained_glass_pane' if x%2==0 else 'stripped_spruce_log')
    for x in (2417,2423,2431,2437):
        b.fill(x,76,228,x,76,230,'dark_oak_log[axis=z]')
        b.set(x,75,229,'warped_stairs[half=top,facing=south]')
        b.set(x,70,231,'polished_andesite')
    for x in (2420,2434):
        for t in range(x-2,x+3):
            b.set(t,71,228,'stone_bricks')
            b.set(t,72,228,'stripped_mangrove_log[axis=x]')
            b.fill(t,73,228,t,74,228,'white_stained_glass_pane' if (t-x)%2==0 else 'stripped_mangrove_log')
            b.set(t,75,230,'spruce_slab[type=top]')
        b.fill(x-2,71,230,x+2,71,230,'spruce_slab')
        b.set(x,76,229,'dark_oak_log[axis=z]')
        b.set(x,75,229,'lantern[hanging=true]')
    for d in (-1,1):
        u=2427+3*d
        b.fill(u,71,227,u,74,228,'stripped_mangrove_log')
        b.fill(u,71,226,u,72,226,'mangrove_planks')
        b.fill(u,73,226,u,74,226,'spruce_fence')
        b.set(u,75,228,'dark_oak_log[axis=x]')
        b.fill(2427+4*d,75,220,2427+4*d,75,228,'stripped_spruce_log[axis=z]')
        for z in (222,227):
            b.set(2427+4*d,74,z,'spruce_stairs[half=top,facing='+('north'if z==222 else 'south')+']')
        # 东次间向南望水，西次间接路。窗下短凳不作职掌或陈设考定。
        b.fill(2427+5*d,71,221,2427+8*d,71,221,'spruce_slab')
    b.fill(2425,75,228,2429,75,228,'stripped_mangrove_log[axis=x]')
    # 把旧导览的抵达点收作西阶上平台，仍可从 X2411 贴石阶上到旧脚面。
    b.fill(2410,69,224,2416,69,229,'stone_bricks')
    b.fill(2410,70,224,2416,70,229,'polished_andesite')
    b.fill(2410,69,230,2412,69,230,'stone_bricks')
    b.fill(2410,70,230,2412,70,230,'stone_brick_stairs[facing=north]')
    b.fill(2410,69,231,2412,69,231,'stone_brick_stairs[facing=north]')
    b.fill(2414,71,229,2416,71,229,'smooth_stone_slab')
    b.fill(2417,71,224,2417,74,226,'air')
    b.fill(2417,75,223,2417,75,227,'dark_oak_log[axis=z]')
    for z in (223,227):
        b.set(2417,71,z,'smooth_stone')
        b.fill(2417,72,z,2417,74,z,'stripped_mangrove_log')
    # 收住陆地松散石脚，留开原溪水和水上净空。接西路和南阶，不外挑入水。
    for x in range(2410,2431):
        for z in range(235,238):
            if x>=2414:b.set(x,68,z,'polished_andesite' if z==236 else 'andesite')
        if x>=2424:
            b.set(x,68,234,'smooth_stone')
    b.fill(2410,68,232,2412,68,234,'polished_andesite')
    # 晚图南屋东北角先向东出短折，再北抵横廊，是单线。取矮墙，不补一条有顶廊。
    # 依石上原势递减。廊脚前一段抵住石台，不透穿横廊，不作门洞。
    for z in range(196,221):
        cap=next(h for k,h in ((199,85),(203,84),(206,83),(209,82),(212,81),(215,80),(217,79),(218,78),(219,77),(220,76))if z<=k)
        x=2444
        floor=68
        while floor<cap-1 and b.get(x,floor+1,z) in ruofan.ROCKS+('grass_block','dirt','stone'):floor+=1
        for y in range(floor,cap):
            b.set(x,y,z,'stone_bricks' if y<=floor+1 else 'white_terracotta')
        b.set(x,cap,z,'deepslate_tiles')
        b.set(x,cap+1,z,'deepslate_tile_slab')
        for j in (-1,1):
            if b.get(x+j,cap,z)in (None,'air'):
                b.set(x+j,cap,z,'deepslate_tile_stairs[facing='+('east' if j<0 else 'west')+']')
    for x in range(2438,2444):
        for y in range(69,76):
            if b.get(x,y,220)in (None,'air','grass_block'):
                b.set(x,y,220,'stone_bricks' if y<=72 else 'white_terracotta')
        for z in (219,220,221):
            if b.get(x,76,z)in (None,'air'):
                b.set(x,76,z,'deepslate_tiles'if z==220 else 'deepslate_tile_stairs[facing='+('south'if z==219 else 'north')+']')
        if b.get(x,77,220)in (None,'air'):b.set(x,77,220,'deepslate_tile_slab')


    _rf184_creek_steps(b)


def _rf184_creek_steps(b):
    """样1203临溪横屋。西侧留通，东山折墙接原墙脊。石作木作用现有台阶与开口拟合。"""
    # 原屋檐底用了顶半砖。只在柱头线上补足承托，保留柱间阴影及四角原有梁头。
    for x in (2423,2431):
        for z in (220,230):
            b.set(x,77,z,'dark_oak_log[axis=z]')
    for x in (2417,2437):
        for z in (223,227):
            b.set(x,77,z,'dark_oak_log[axis=x]')
    b.set(2438,77,220,'deepslate_tiles')
    # 东山下原有折墙，北段的侧瓦占到横段脊下。补成实角，接住两面瓦。
    b.set(2443,76,220,'deepslate_tiles')
    # 保留双窗与石槛。外挑枋下用短托，窗下只做内挑木板，不占山外一格台面。
    for z in range(223,228):
        b.set(2438,75,z,'stripped_spruce_log[axis=z]')
        if z in (223,227):
            b.set(2438,74,z,'spruce_stairs[half=top,facing=west]')
            b.set(2437,71,z,'smooth_stone')
        else:
            b.set(2436,71,z,'spruce_slab[type=top]')
    # 西口原三格净宽。上枋两端托回门边，不抬过门石或在西路补墙。
    for z,side in ((224,'north'),(226,'south')):
        b.set(2417,74,z,'spruce_stairs[half=top,facing='+side+']')
    # 西台边收阶，中央三列保留。两侧边石落在原坡上，与西口旧台面咬合。
    for x in (2409,2413):
        b.set(x,68,230,'stone_bricks')
        b.fill(x,69,230,x,70,230,'smooth_stone')
        b.set(x,69,231,'smooth_stone')
        b.set(x,70,231,'smooth_stone_slab')
        b.set(x,71,230,'smooth_stone_slab')
    b.fill(2409,68,229,2409,69,229,'stone_bricks')
    b.set(2409,70,229,'polished_andesite')
    # 南阶东西帮石原直接压草，换实脚和斜收压面。阶前只接东南两格宽的浅洼。
    for x in (2423,2431):
        b.fill(x,68,232,x,68,233,'stone_bricks')
        b.set(x,71,232,'smooth_stone_slab')
        b.set(x,70,233,'smooth_stone_slab')
        b.set(x,68,234,'polished_andesite')
    # 中段贴岸，西南和东北各随地势折出两格，仍低于两头整石半级。
    for z,x0 in ((235,2434),(236,2432),(237,2432),(238,2431)):
        for x in (x0,x0+1):
            b.set(x,68,z,'stone_slab' if z in (235,238) else 'andesite_slab')


def _rf65_crown(b):
    """样1203耕云堂北廊一线。两坡已在后装台基南侧到顶，各补短回折接既有山面。"""
    # 旧南台栏在 Z195，石台只到194。挑出一格承栏，斜撑收在原石壁，留眺望位。
    b.fill(2414,87,195,2440,87,195,'dark_oak_log[axis=x]')
    for x in (2417,2420,2423,2427,2431,2434,2437):
        b.set(x,86,195,'spruce_stairs[half=top,facing=north]')
    for d in (-1,1):
        mid=2427+d*12
        inner=mid-2*d
        outer=mid+2*d
        # 到顶前一级的斜梁仍用原作。回折处外柱与廊头共用，内柱退到转身位以北。
        for x,z in ((outer,185),(outer,188),(inner,188),(inner,191)):
            b.set(x,88,z,'polished_andesite')
            b.fill(x,89,z,x,92,z,'stripped_spruce_log')
            b.set(x,91,z+1,'spruce_stairs[half=top,facing=north]')
            b.set(x,91,z-1,'spruce_stairs[half=top,facing=south]')
        b.fill(inner,88,195,inner,92,195,'stripped_spruce_log')
        b.set(inner,91,194,'spruce_stairs[half=top,facing=south]')
        # 两面旧山栏止于 Z183。把短栏转至外廊柱，以免在登顶转身处直落陡坡。
        b.fill(outer-d,88,184,outer,88,184,'spruce_fence')
        for z in (186,187,189,190):b.set(outer,88,z,'spruce_fence')
        for z in (185,188,191,195):
            b.fill(mid-2,92,z,mid+2,92,z,'dark_oak_log[axis=x]')
            for j in (-1,1):
                b.set(mid+j,91,z,'spruce_stairs[half=top,facing='+('east'if j>0 else 'west')+']')
        for x in (inner,outer):
            b.fill(x,92,185,x,92,195,'stripped_spruce_log[axis=z]')
        for z in range(185,197):
            for k in range(-3,4):
                x=mid+k
                if z>=190 and k*d>=2:continue
                y=93+int(abs(k)<=1)
                # 先下坡至两檐。堂原来的滴水及斜面在上，交接不切断。
                if b.get(x,93,z)in(None,'air'):
                    b.set(x,93,z,'dark_oak_planks'if abs(k)<=1 else 'deepslate_tile_stairs[facing='+('east'if k<0 else 'west')+']')
                if y==94 and b.get(x,y,z)in(None,'air'):
                    b.set(x,y,z,'deepslate_tiles'if k==0 else 'deepslate_tile_slab')
            if z>=189:b.set(mid,95,z,'deepslate_tile_slab')
        # 灯与路错开，南檐下不封横道。南界原槛留作观望。
        b.set(mid-d,92,189,'stripped_spruce_log[axis=z]')
        b.set(mid-d,91,189,'lantern[hanging=true]')
        # 两次间外檐做短挂落，避开明间、原匾与背后廊灯。深度和纹样推拟。
        for z in (171,185):
            for j in (5,9):
                x=2427+j*d
                b.set(x,93,z,'stripped_spruce_log')
                b.set(x,92,z,'dark_oak_fence')
                b.set(x,91,z,'spruce_slab[type=top]')
            for j in (6,7,8):
                x=2427+j*d
                b.set(x,93,z,'stripped_dark_oak_log[axis=x]')
                b.set(x,92,z,'spruce_fence' if j!=7 else 'spruce_slab[type=top]')


def _grain66_masonry(b):
    """样098-3、043-2、1196、1203均将东楼门的西墙接在西端外柱线上。"""
    # 旧稿接西楼内柱，西端伸出墙外六格。北留街口原点，南在接近两所处归并原墙。
    # 在写入层平移三格墙身、五格墙脚及瓦顶。只取原墙的实际层，不动楼前石道或邻近屋脚。
    last=2132
    for z in range(2024,2385):
        if 2133<=z<=2155:continue
        old=next(i for i in range(2121,2135)if b.get(i,79,z)=='deepslate_brick_slab')
        x=2123+round(9*max(0,2126-z)/102)
        if old!=x:
            moving=[]
            for y in range(68,80):
                w=2 if y in (68,69,77)else 0 if y==79 else 1
                for j in range(-w,w+1):
                    moving.append((x+j,y,b.blocks.pop((old+j,y,z))))
            for i,y,s in moving:b.set(i,y,z,s)
        if x!=last:b.set(last,79,z,'deepslate_brick_slab')
        last=x

    # 西厚东薄的原墙身保留，东侧单墙仅在接楼处逐次放脚。楼山与墙脚间不另开便门。
    for d in (-1,1):
        g=2144+11*d
        for i in range(1,5):
            z=g+i*d
            b.fill(2157,68,z,2161,69,z,'stone_bricks')
            for x in (2158,2160):
                b.set(x,70,z,'polished_andesite')
                if i<4:b.fill(x,71,z,x,75,z,'red_terracotta')
            if i<4:
                b.fill(2157,76,z,2161,76,z,'polished_deepslate_slab[type=top]')
                b.fill(2158,76,z,2160,76,z,'stone_bricks')
                b.fill(2158,77,z,2160,77,z,'deepslate_tiles')
                b.set(2159,78,z,'deepslate_tile_slab')

    # 上下分间不增减。梢间与明间的槛下补石束腰，门轴藏在敞扇中，阶旁照旧留空。
    for c,outer,inner in ((2126,2123,2129),(2156,2159,2153)):
        s=1 if outer>c else -1
        for j in (-1,1):
            z=2144+3*j
            b.set(inner,69,z,'polished_andesite')
            b.fill(inner,70,z,inner,73,z,'dark_oak_log')
            b.set(c,69,z,'stripped_dark_oak_log')
            b.fill(c,73,z,inner,73,z,'stripped_spruce_log[axis=x]')
            b.set(outer,73,z,'dark_oak_stairs[half=top,facing='+('south'if j>0 else 'north')+']')
            b.fill(outer+s,69,2144+j*4,outer+s,69,2144+j*10,'smooth_stone_slab')
            for k in (4,11):
                u=2144+j*k
                b.set(outer+s,69,u,'polished_andesite')
                b.set(outer+s,70,u,'stone_brick_stairs[facing='+('west'if s>0 else 'east')+']')
            # 上层窗过梁下补横披，山面插枋。所见是柱网，木作细节为静态推演。
            for x in (inner,outer):
                b.fill(x,81,2144+5*j,x,81,2144+10*j,'stripped_dark_oak_log[axis=z]')
                for k in (6,9):
                    b.set(x,82,2144+k*j,'white_stained_glass_pane')
        b.fill(outer,81,2141,outer,81,2147,'stripped_dark_oak_log[axis=z]')
        for z in (2142,2143,2145,2146):
            b.set(outer,82,z,'white_stained_glass_pane')
        # 梯下顺坡短木托承回板。保持回头板上灯和两行原梯。
        z=2144+10*s
        b.fill(c-1,71,z,c+1,71,z,'dark_oak_log[axis=x]')
        b.fill(c-1,70,z,c+1,70,z,'spruce_slab[type=top]')
    # 三跨腰廊每跨双出短枋。不开新扇，不遮平交路与二层视线。
    for z,d in ((2140,-1),(2148,1)):
        for x in (2137,2145):
            b.set(x,69,z+d,'polished_andesite')
            for y in (73,80):
                b.set(x,y,z+d,'spruce_stairs[half=top,facing='+('north'if d>0 else 'south')+']')
                for j in (-1,1):
                    b.set(x+j,y+1,z+d,'dark_oak_stairs[half=top,facing='+('east'if j<0 else 'west')+']')
        for x in (2133,2141,2149):
            b.fill(x-2,82,z+d,x+2,82,z+d,'stripped_dark_oak_log[axis=x]')
            b.set(x,81,z+d,'spruce_slab[type=top]')
            b.set(x,75,z+d,'dark_oak_log[axis=z]')
    # 福园门一间，抱框、门枕、槛下横披均落在原边线，过道仍为五列。
    for d in (-1,1):
        x=1971+d*3
        b.set(x,70,2538,'smooth_stone')
        b.fill(x,71,2538,x,74,2538,'dark_oak_log')
        for z in (2535,2539):
            b.set(x,70,z,'polished_andesite')
            b.set(x,74,z,'spruce_stairs[half=top,facing='+('west'if d<0 else 'east')+']')
            b.set(x+d,70,z,'stone_bricks')
        for z in (2534,2540):
            b.set(x+d,70,z,'stone_brick_slab')


def _fuyuan_outer133(b):
    """样1203两幅外沟、样1704和故宫书00005462的门外路。西头隔墙留岸。
    宫区横沟逐排交接，延伸段随南垣微斜。岸高、碎石、曲率与接路处推拟。
    """
    # 书00004140的弓河东端与外沟之间有纵界。早图通南池的支口不移入晚景。
    # 东端和宫区已有的楔尖互合，旧水面不得覆盖。岸外的低地交给地层工序。
    cuts = (1537,1581,1625,1669,1713,1757,1801)
    for j in range(-3,4):
        a = 1510 + abs(j)
        for i,u in enumerate((*cuts,1861+abs(j))):
            z = 2552+i+j
            b.water(a,z,u,z)
            a = u+1

    # 坡脚一至二格，碎石零星出露。将干岸缓坡延至天然土面，避免水头外翻一圈高脊。
    for x in range(1503,1513):
        for k in range(-9,10):
            j = abs(k)+1510-x
            if 1<=j<=7:
                b.land(x,2552+k,x,2552+k,66 if j<=2 else 67)
    for d in (-1,1):
        a = 1513
        for i,u in enumerate((*cuts,1856)):
            z = 2552+i
            b.land(a,z+d*4,u,z+d*5,66)
            b.land(a,z+d*6,u,z+d*9,67)
            for x in range(a,u+1):
                m = (x*29+z*41+x*x//17+d*x) % 47
                if m<13:
                    b.set(x,66,z+d*(4+m%2),('gravel','andesite','tuff','coarse_dirt')[m%4])
            a = u+1
        # 收回一格低肩，和旧沟前的自然土坡相差至多一级。
        b.land(1857,2559+d*4,1857,2559+d*4,66)
        b.land(1857,2559+d*5,1857,2559+d*8,67)

    # 收接门外已铺的五格来路，南行到池南折院以东再回西。两弯的半径按原地
    # 余地取。原路北缘前两排只顺土面，免占地投影收去旧路石。土砾与石肩概括。
    def road(x,z,edge):
        v = (x*13+z*17+x*z%31)%19
        if z<=2584 or z>=2901:
            t = 'andesite' if edge else ('stone' if v<7 else 'smooth_stone')
        elif edge:
            t = 'coarse_dirt' if v<9 else 'gravel' if v<16 else 'andesite'
        else:
            t = 'packed_mud' if v<11 else 'gravel' if v<16 else 'coarse_dirt'
        b.set(x,68,z,t)
    for z in range(2578,2851):
        for j in range(-2,3):
            road(1971+j,z,abs(j)==2)
    for x in range(1901,1928):
        for j in range(-2,3):
            road(x,2894+j,abs(j)==2)
    for cx,cz,r,d in ((1927,2850,44,1),(1901,2904,10,-1)):
        for i in range(1,r+3):
            for j in range(1 if d>0 else 2,r+3):
                m = i*i + j*j
                if (r-2.5)**2 <= m < (r+2.5)**2:
                    road(cx+d*i,cz+d*j,m<(r-1.5)**2 or m>=(r+1.5)**2)
    b.land(1889,2903,1893,2904,68)


def _grain66_ditch(b):
    """图71–73、90、91。只补东楼门外及福园门外所见一段。两头待邻段续接。"""
    from math import isqrt
    # 样1203东楼以东另跨沟。地盘有敷色差别，取夹道外的一道，不在夹道中排水。
    # 连续水面交给地形层，桥两头留土岸。不接未定位的暗管、渡口。
    spans=[]
    def row(x,z,u):
        if spans and spans[-1][0]==x and spans[-1][2]==u and spans[-1][3]==z-1:
            spans[-1][3]=z
        else:spans.append([x,z,u,z])
    # 北折的圆心 (2198,2110)，在门外立面前留一段顺直沟。
    for z in range(2087,2111):
        j=2110-z
        west=2198-isqrt(23*23-j*j)
        east=2198-isqrt(15*15-j*j)if j<15 else 2214
        if j>=15:east+=min(3,j-15,23-j)
        row(west,z,east)
    for z in range(2111,2541):
        x=2179-round(10*min(1,max(0,(z-2166)/358)))
        w=4 if z<2470 else 3
        row(x-w,z,x+w)
    # 东南弯由外墙以东转向西，横过两门前。南沟北岸避开旧第414线。
    for z in range(2541,2563):
        j=z-2541
        east=2151+isqrt(21*21-j*j)
        west=2151+isqrt(15*15-j*j)if j<15 else 2022-min(3,j-15,21-j)
        row(west,z,east)
    for rect in spans:b.water(*rect)
    # 过沟的“长”沿通行方向，“宽”顺水。只取短平跨，支座以外不连砌整条驳岸。
    def crossing(x,z,along_x,r,w,flared):
        def point(i,j):
            return (x+i,z+j) if along_x else (x+j,z+i)
        def stone(i,j,y,h,m):
            u,v=point(i,j)
            b.fill(u,y,v,u,h,v,m)
        for i in range(-r-3,r+4):
            k=abs(i)
            wing=w+(min(k-r,2)if flared and k>r else 0)
            for j in range(-wing,wing+1):
                if k>r:
                    stone(i,j,64 if k==r+1 else 66,67,'stone_bricks')
                else:
                    # 水面顶为 Y66，梁下净两格，肩部收半格。低位净空不能用普通 air 挖。
                    stone(i,j,66,67,'cave_air')
                    if k==r:stone(i,j,67,67,'smooth_stone_slab[type=top]')
                m='smooth_stone'if abs(j)==wing else ('stone_bricks'if k==r+1 or abs(j)==wing-1 else 'polished_andesite')
                stone(i,j,68,68,m)
                if abs(j)==wing and (not flared or k<=r):
                    stone(i,j,69,69,'polished_andesite_slab' if k!=r+1 else 'smooth_stone')
            if k==r+1:
                for d in (-1,1):
                    for j in range(wing+1,wing+4):
                        stone(i,j*d,64,67,'stone_bricks')
                        stone(i,j*d,68,68,'andesite')
        # 桥头展脚只作近门接路，不在对岸补门房。
    crossing(2179,2144,True,4,5,False)
    crossing(1971,2559,False,3,4,True)
    crossing(2135,2559,False,3,3,False)
    # 两座南门间既有贴墙便道，以及从门槛到沟桥的路面。
    for x,z0 in ((1971,2541),(2135,2545)):
        for z in range(z0,2578):
            if 2553<=z<=2565:continue
            w=3 if z<2566 else 2
            b.fill(x-w,68,z,x+w,68,z,'andesite')
            for i in (-w,w):b.set(x+i,68,z,'stone_bricks')
    # 过沟东入太平村。小门与北折横河在 _north_channel66 中补。
    b.fill(2194,68,2141,2199,68,2147,'andesite')
    # 路肩随地面生成，仅定土面标高，不在草地上增铺横街。
    b.land(1978,2547,1981,2555)
    b.land(1971,2547,2135,2547)
    b.land(1971,2573,2135,2573)
    # 书00005462，样1704、1203。两院之间出南墙，两岸都有沿墙的行路。
    # 门北联通横道和二所南路，向东保留通往东侧排房的侧巷。木构不动。
    b.land(1967,2496,1975,2530)
    b.fill(1968,68,2497,1974,68,2529,'andesite')
    b.fill(1967,68,2497,1967,68,2529,'stone_bricks')
    b.fill(1975,68,2497,1975,68,2529,'stone_bricks')
    for x in (2055,2056,2057):
        b.fill(x,68,2496,x,68,2520,'andesite')
    b.fill(2048,68,2519,2055,68,2520,'polished_andesite')
    # 北沿窄路，南沿土路，门桥和顺沟路之间不能留下草缝。
    for z in (2546,2547,2548):
        b.fill(1975,68,z,2131,68,z,'gravel'if z!=2547 else'andesite')
    for z in (2572,2573,2574):
        b.fill(1974,68,z,2132,68,z,'coarse_dirt'if z!=2573 else'gravel')


def _wusheng67_house(b,x,z,face,cols,r,doors,flush=False):
    """武圣祠附屋按本处墨格落柱。列房后檐不通院外，门槛与台阶分开投置。"""
    from timber import _Frame,_roof
    t=_Frame(b,x,z,face)
    a,c=cols[0],cols[-1]
    # 沿墙的浅进深房不出后阶。朝院侧出一格石沿，东跨院短房既有踏步落在前柱线上。
    front=r if flush else r+1
    # 全部槛窗均依同一道木槛出沿，间内不添加虚构用途的陈设。
    t.f(a,68,-r,c,68,front,'stone_bricks')
    t.f(a,69,-r,c,69,front,'polished_andesite')
    t.f(a+1,69,1-r,c-1,69,r-1,'spruce_planks')
    for u in (a,c):
        t.f(u,70,-r,u,70,r,'stone_bricks')
        t.f(u,71,1-r,u,74,r-1,'white_terracotta')
        t.f(u,71,0,u,74,0,'stripped_spruce_log')
    t.f(a,70,-r,c,70,-r,'stone_bricks')
    t.f(a,71,-r,c,74,-r,'white_terracotta')
    for v in (-r,r):
        t.f(a,75,v,c,75,v,t.beam('dark_oak_log'))
    for u in cols:
        for v in (-r,r):
            t.s(u,70,v,'polished_andesite')
            t.f(u,71,v,u,74,v,'stripped_spruce_log')
        t.f(u,75,-r,u,75,r,t.beam('dark_oak_log',1))
        t.s(u,74,r+1,t.stairs('dark_oak',2,True))
        if a<u<c:
            # 上端束木，檐内半隔顺后墙落地，前半进深仍相通。
            t.f(u,70,1-r,u,71,-2,'spruce_planks')
            t.f(u,72,1-r,u,73,-2,'spruce_fence')
            t.f(u,74,1-r,u,74,r-1,t.beam('dark_oak_log',1))
    for i,(l,h) in enumerate(zip(cols,cols[1:])):
        t.f(l+1,74,-r,h-1,74,-r,t.beam('stripped_spruce_log'))
        t.f(l+1,74,r,h-1,74,r,t.beam('stripped_dark_oak_log'))
        t.f(l+1,73,r,h-1,73,r,'dark_oak_fence')
        m=(l+h)//2
        if i not in doors:
            t.f(l+1,70,r,h-1,70,r,'stone_bricks')
            t.f(l+1,71,r,h-1,71,r,t.beam('stripped_spruce_log'))
            t.f(l+1,72,r,h-1,72,r,'white_stained_glass_pane')
            if h-l>=5:t.f(m,72,r,m,73,r,'stripped_dark_oak_log')
            t.f(l+1,71,r+1,h-1,71,r+1,'dark_oak_slab[type=top]')
            continue
        # 敞扇贴靠门内，净口保留三列。门洞及槅扇式样推拟。
        lo,hi=m-1,m+1
        for u in range(l+1,h):
            if not lo<=u<=hi:t.f(u,70,r,u,73,r,'stripped_dark_oak_log')
        for j in (lo-1,hi+1):
            t.f(j,70,r-2,j,72,r-1,'spruce_planks')
            t.f(j,71,r-2,j,71,r-1,t.beam('stripped_dark_oak_log',1))
        step=front if flush else front+1
        t.f(lo,69,r-1,hi,69,r-1,t.beam('dark_oak_log'))
        t.f(l+1,68,step,h-1,68,step,'stone_bricks')
        t.f(lo,69,step,hi,69,step,t.stairs('stone_brick',2))
        for j in (lo-1,hi+1):
            if flush and j in (l,h):continue
            t.s(j,68,step,'stone_bricks')
            t.s(j,69,step,t.stairs('polished_andesite',2))
        t.f(m,75,-r,m,75,r,t.beam('dark_oak_log',1))
        t.f(m-1,74,-1,m+1,74,-1,t.beam('dark_oak_log'))
        t.s(m,73,-1,'lantern[hanging=true]')
    _roof(t,76,c-a+1,2*r+1,1,'gable','gray','service',cols)



def _wusheng67(b):
    """样1203曲水北岸。按两段北房、东跨院山墙、两间南屋与西庑的相对进深修配。"""
    from timber import _Frame,wall
    from voxel import B
    # 只收回四个旧房座，保留晚置的树木、门额、石杆座和通行铺面。
    old=B()
    for x,z,w,d,n,f in ((2761,174,9,5,1,'e'),(2814,149,29,9,5,'s'),(2857,156,25,11,5,'s')):
        hall(old,x,69,z,w,d,n,roof='gable',style='service',facing=f,base=1,h=6,overhang=1,interior=w>=13)
    _wusheng53_row(old,2846,185,'n',(-5,0,5),0)
    for (x,y,z),m in old.blocks.items():
        if m!='air' and y>68 and b.get(x,y,z)==m:
            b.set(x,y,z,'air')

    # 旧北房中间的后阶切穿北墙，西庑亦有七格后阶截断红墙脚。
    # 用独立白墙、红墙断面补回，规避旧模板为已撤销的台阶所记的避墙区。
    trim=B()
    wall(trim,2798,69,144,2834,144,5,'white')
    wall(trim,2757,69,169,2757,186,5,'red')
    for p,m in trim.blocks.items():b.set(*p,m)

    # 西小间与西庑分开。西庑取图中上下两格，前后檐柱 X2764/2758，正门向院。
    _wusheng67_house(b,2761,178,'e',(-6,0,6),3,(1,))
    # 祠西小一间原有花瓶与后屏原位保留。收回被屏遮死的外阶，南檐中缝敞开。
    b.fill(2760,69,155,2764,69,155,'air')
    b.fill(2760,70,157,2764,70,157,'stone_bricks')
    b.fill(2760,71,157,2764,72,157,'white_terracotta')
    b.fill(2760,73,157,2764,73,157,'dark_oak_log[axis=x]')
    b.fill(2761,69,165,2763,69,165,'dark_oak_log[axis=x]')
    b.fill(2761,74,165,2763,74,165,'dark_oak_log[axis=x]')
    for u in (2760,2764):
        b.set(u,70,165,'polished_andesite')
        b.fill(u,71,165,u,73,165,'stripped_dark_oak_log')
        b.fill(u,70,163,u,72,164,'spruce_planks')
        b.fill(u,71,163,u,71,164,'dark_oak_log[axis=z]')
        b.set(u,73,166,'dark_oak_stairs[half=top,facing=north]')
    # 南向小屋的后屏不可当成后门。供案上只作纸金花颜色示意，不添加塑像。

    # 北垣下 u1172..1186 与1195..1212之间空一段。两小座各自起脊，留过道至墙根。
    _wusheng67_house(b,2804,148,'s',(-6,0,6),3,(1,))
    _wusheng67_house(b,2824,148,'s',(-7,-3,3,7),3,(1,))
    b.fill(2806,68,159,2815,68,161,'polished_andesite')
    b.fill(2806,68,154,2808,68,160,'andesite')
    b.fill(2823,68,154,2825,68,160,'andesite')
    for u in (2807,2824):b.set(u,68,154,'polished_andesite')

    # 图上西山与分院墙共线，北排外退。沿原 X2840 的墙把北端房座收回五格。
    # 东跨院中线留开，不作殿宇或另一祠。原路仍可由 X2857 转入。
    _wusheng67_house(b,2852,157,'s',(-12,-8,-1,4,8,12),4,(2,))
    # 旧引道向东偏四格。收回断头铺面，保留南侧过院点与内屋终点。
    b.fill(2856,68,163,2858,68,172,'coarse_dirt')
    b.fill(2852,68,164,2854,68,174,'andesite')
    b.fill(2852,68,173,2858,68,175,'polished_andesite')
    # 贴南墙短房前推两格。用原东间台阶的位置作柱间踏道，不动两侧过院门。
    _wusheng67_house(b,2846,184,'n',(-5,0,5),4,(0,),True)
    # 东院两重过门，轴线、三格净口均保留。门枕和敞扇只落在洞外侧。
    for x,z,face in ((2797,180,'e'),(2840,175,'e'),(2860,189,'s'),(2778,199,'s')):
        t=_Frame(b,x,z,face)
        for u in (-2,2):
            t.f(u,68,-2,u,68,1,'stone_bricks')
            for v in (-1,1):
                t.s(u,69,v,'polished_andesite')
                t.s(u,73,v,t.stairs('dark_oak',0 if v<0 else 2,True))
            t.f(u,70,-2,u,72,-1,'spruce_planks')
            t.f(u,71,-2,u,71,-1,t.beam('stripped_dark_oak_log',1))
            t.s(u,69,-2,'stone_bricks')
            t.s(u,72,1,t.stairs('spruce',2,True))
        t.f(-2,73,0,2,73,0,t.beam('dark_oak_log'))


def _zao_west_foot145(A,low,ox,oz,sid):
    """藻园直汊西廊与池西北折榭。只在成品面内换阶，避免重新压平池岸。"""
    if not (ox<=161 and oz<=2342 and ox+A.shape[2]>213 and oz+A.shape[0]>2399):
        return
    def cell(x,y,z):
        return z-oz,y-low,x-ox
    # 西院横路正抵第四开间。两面均在原台明内退一级，留足廊外干岸。
    edits=[]
    for z in range(2342,2345):
        edits.append((161,69,z,'polished_andesite','stone_brick_stairs[facing=east]'))
        edits.append((167,69,z,'stone_bricks','stone_brick_stairs[facing=west]'))
    # 南槛下原三格旧阶只在中间落土。补下一级，东西各半踏相接，阶止于土舌。
    for x in range(210,213):
        edits.append((x,67,2398,'dirt' if x==211 else 'grass_block','andesite'))
        edits.append((x,68,2398,'grass_block' if x==211 else 'air','stone_brick_stairs[facing=north]'))
    for x in (209,213):
        edits.append((x,68,2398,'air','andesite_slab'))
    for x,y,z,old,new in edits:
        if A[cell(x,y,z)] not in (sid(old),sid(new)):
            raise ValueError(('藻园廊岸原面失配',x,y,z))
    for x,y,z,old,new in edits:
        A[cell(x,y,z)]=sid(new)


def _zao_berth68(b):
    """样1203直汊北段。西侧前后两列进深相仿，沿旧岸保留北列六间及坞头登舟口。"""
    posts=(2321,2327,2334,2340,2346,2353,2359)
    # 西柱从163收至161，与南段同宽。东柱线 X167 紧靠水阶，旧柱与石踏道全部保留。
    b.fill(161,68,2321,166,68,2359,'stone_bricks')
    b.fill(161,69,2321,163,69,2359,'stone_bricks')
    b.fill(161,69,2321,161,69,2359,'polished_andesite')
    b.fill(163,74,2321,163,74,2359,'air')
    for x in (161,167):
        b.fill(x,74,2321,x,74,2359,'stripped_dark_oak_log[axis=z]')
    for z in posts:
        b.fill(163,70,z,163,73,z,'air')
        b.set(164,73,z,'air')
        b.set(161,70,z,'smooth_stone')
        b.fill(161,71,z,161,72,z,'stripped_mangrove_log')
        b.set(161,73,z,'dark_prismarine')
        b.set(162,73,z,'dark_oak_stairs[facing=west,half=top]')
        b.fill(161,74,z,167,74,z,'stripped_dark_oak_log[axis=x]')
        if z not in (2321,2359):
            b.set(165,73,z,'air')
            b.set(164,73,z,'lantern[hanging=true]')
        for k,face in ((-1,'south'),(1,'north')):
            if 2321<z+k<2359:
                for x in (161,167):
                    b.set(x,73,z+k,'dark_oak_stairs[facing='+face+',half=top]')
    # 西檐坡与南列同法，收在 X160..168。坞棚北口跨水的屋架不降高。
    for z in range(2321,2360):
        b.fill(163,75,z,165,75,z,'deepslate_tiles')
        for d,f in ((-1,'east'),(1,'west')):
            b.set(164+4*d,75,z,'deepslate_tile_slab')
            b.set(164+3*d,75,z,'deepslate_tile_stairs[facing='+f+']')
            b.set(164+2*d,75,z,'deepslate_tiles')
            b.set(164+2*d,76,z,'deepslate_tile_slab')
            b.set(164+d,76,z,'deepslate_tile_stairs[facing='+f+']')
        b.set(164,76,z,'polished_deepslate')
        b.set(164,77,z,'polished_deepslate_slab')
    # 西院向水阶敞开，北端靠原有码头。端间的柱脚统归在新檐线下。
    for z,f in ((2320,'south'),(2360,'north')):
        b.fill(161,68,z,163,68,z,'stone_bricks')
        b.fill(162,69,z,163,69,z,'stone_brick_stairs[facing='+f+']')
        b.set(161,69,z,'polished_andesite')
    # 西侧第一处下水阶与院中铺面相对，留三格直穿。石沿贴陆地，不向水中添桩。
    b.fill(160,68,2329,160,68,2331,'stone_bricks')
    b.fill(160,69,2329,160,69,2331,'stone_brick_stairs[facing=east]')
    for z in (2328,2332):
        b.set(160,68,z,'stone_bricks')
        b.set(160,69,z,'polished_andesite')



def _zao_opposite68(b):
    """图90直汊东侧。北六格照旧，中二格，南五格正对西岸，南楼收头仍留短跨。"""
    axes=(2355,2363,2370,2377,2383,2389,2396,2402)
    tie='stripped_dark_oak_log[axis=x]'
    rail='stripped_mangrove_log[axis=z]'
    # 拆旧格缝上的横梁与托。保留楼板及通长檐枋，梯井与阁墙不动。
    for z in range(2361,2404,6):
        for y in (75,82):
            for x in range(184,191):
                if (b.get(x,y,z) or '').startswith('stripped_dark_oak_log'):
                    b.set(x,y,z,'air')
            for x in (184,190):
                if '_stairs' in (b.get(x,y-1,z) or ''):
                    b.set(x,y-1,z,'air')
            if (b.get(187,y-1,z) or '').startswith('lantern'):
                b.set(187,y-1,z,'air')
        b.set(181,75,z,'air')
        b.set(182,74,z,'air')
        b.fill(182,75,z-1,182,75,z+1,'air')
    for l,r in zip(axes,axes[1:]+(2406,)):
        for z in range(l+1,r):
            side=z in (l+1,r-1)
            # 中腰一格对水阶，桥头另一格不立当中柱。下层沿坐槛，楼上间以敞槛。
            b.fill(183,70,z,183,73,z,'air')
            b.set(183,74,z,rail)
            if l in (2355,2377,2383):
                b.set(183,70,z,'mangrove_stairs[facing=west]' if side else 'dark_oak_slab')
            elif l==2363 or 2399<=z<=2401:
                b.set(183,70,z,'mangrove_fence')
            if side:
                b.set(183,73,z,'mangrove_stairs[facing='+('north' if z==l+1 else 'south')+',half=top]')
            b.set(183,77,z,'mangrove_fence')
            if l in (2363,2383,2396):
                b.fill(183,78,z,183,80,z,'stripped_mangrove_log' if side else 'air')
                if not side:
                    b.set(183,80,z,'dark_oak_fence')
            else:
                b.fill(183,78,z,183,79,z,'white_terracotta' if side else 'dark_oak_fence')
                b.set(183,80,z,'stripped_spruce_log[axis=z]')
            b.set(183,81,z,rail)
            # 东侧院墙在2376穿入。瓦头与封檐收住，不以门窗覆盖旧墙。
            if z!=2376:
                b.fill(191,70,z,191,73,z,'air')
                if l in (2355,2377,2383):
                    b.set(191,70,z,'mangrove_planks')
                    b.fill(191,71,z,191,73,z,'white_terracotta' if side else 'white_stained_glass')
                b.set(191,74,z,'cyan_terracotta')
                if z!=2375:
                    b.set(191,77,z,'mangrove_planks')
                    b.fill(191,78,z,191,79,z,'white_terracotta' if side else 'white_stained_glass')
                else:
                    b.set(191,79,z,'dark_oak_fence')
            b.set(191,80,z,'white_terracotta')
            b.set(191,81,z,'cyan_terracotta')
            b.set(192,81,z,'dark_oak_slab[type=top]')
            if z!=2376:
                b.set(192,76,z,rail)
    for z in axes:
        for x,face in ((183,'west'),(191,'east')):
            u=184 if x==183 else 190
            for y in (70,77):
                if x==183 and y==70 and z==2396:
                    b.fill(x,70,z,x,73,z,'air')
                    continue
                b.set(x,y,z,'polished_deepslate' if (x,y,z)==(191,77,2377) else 'smooth_stone')
                b.fill(x,y+1,z,x,y+4,z,'stripped_mangrove_log')
                b.set(u,y+4,z,'mangrove_stairs[half=top,facing='+face+']')
        for y in (75,82):
            b.fill(183,y,z,191,y,z,tie)
            if z in (2363,2383,2396):
                b.set(187,y-1,z,'lantern[hanging=true]')
        b.set(192,76,z,rail)
        b.set(192,81,z,'dark_oak_stairs[facing=west,half=top]')
        b.set(181,75,z,'mangrove_stairs[facing=east,half=top]')
        b.set(182,75,z,tie)
        b.set(182,74,z,'dark_oak_stairs[facing=east,half=top]')
        for d,f in ((-1,'south'),(1,'north')):
            b.set(182,75,z+d,'dark_oak_stairs[facing='+f+',half=top]')
    # 接南楼的旧吊灯枕木由相邻横梁挑出一格，仍挂在原灯位。
    b.set(189,82,2403,'stripped_dark_oak_log[axis=z]')
    b.fill(183,74,2394,183,74,2398,'stripped_dark_oak_log[axis=z]')
    for z,f in ((2394,'north'),(2398,'south')):
        b.set(183,70,z,'smooth_stone')
        b.fill(183,71,z,183,73,z,'stripped_mangrove_log')
        b.set(183,73,z+(1 if z<2396 else -1),'dark_oak_stairs[facing='+f+',half=top]')
    # 水阶六列并列。东面按原有上阶补至回墙北一格，保留旧道。
    b.set(182,69,2373,'stone_brick_stairs[facing=east]')
    b.fill(193,69,2373,193,69,2375,'stone_brick_stairs[facing=west]')


def _zao_hooves68(b):
    """马圈身份据门西南的记述暂比。取既有五间房身的实柱线校正前栏，不另拟房列。"""
    for x in (64,99):
        # 正身明间柱心距八格，前栏旧距六格，斜错一格。改作柱、枋、隔栏对齐。
        for d in (-1,1):
            near=x+3*d
            axis=x+4*d
            b.fill(near,69,2551,near,70,2558,'air')
            b.set(near,71,2551,'air')
            b.fill(near,70,2559,near,72,2560,'air')
            b.set(near,69,2559,'stone_brick_stairs[facing=south]')
            b.set(near,74,2560,'air')
            b.fill(axis,69,2551,axis,70,2558,'dark_oak_fence')
            b.set(axis,69,2551,'andesite')
            b.fill(axis,70,2551,axis,71,2551,'stripped_spruce_log')
            b.fill(axis,69,2559,axis,69,2560,'andesite')
            b.fill(axis,70,2559,axis,73,2559,'stripped_spruce_log')
            b.set(axis,70,2560,'dark_oak_fence')
            b.fill(axis,74,2559,axis,74,2561,'dark_oak_log[axis=z]')
            # 挡槽边木与原桶、草束位置配合。后退一步能从檐下看完整面阔。
            b.set(axis,73,2560,'spruce_stairs[facing=north,half=top]')
            b.set(near,73,2560,'spruce_stairs[facing='+('west' if d<0 else 'east')+',half=top]')
        b.fill(x-4,74,2559,x+4,74,2559,'dark_oak_log[axis=x]')
        b.fill(x-3,73,2559,x+3,73,2559,'stripped_spruce_log[axis=x]')
        b.fill(x-4,68,2559,x+4,68,2561,'stone_bricks')
        # 原纵向槽仍贴东栏，随栏外移一格，留整道而不在槽后夹一条单格死缝。
        b.fill(x+2,69,2552,x+2,69,2556,'air')
        b.fill(x+3,69,2552,x+3,69,2554,'spruce_stairs[facing=east]')
        b.set(x+3,69,2555,'water_cauldron[level=3]')
        b.set(x+3,69,2556,'hay_block')
        b.fill(x-3,68,2551,x+2,68,2558,'coarse_dirt')
        for u in (x-15,x-9,x+9,x+15):
            b.set(u,69,2551,'andesite')
            b.fill(u,70,2551,u,71,2551,'stripped_spruce_log')
        # 檐下照明为游戏取舍，藏在梁后，不代指灯具种类。
        b.fill(x-2,74,2562,x+2,74,2562,'dark_oak_log[axis=x]')
        b.set(x,74,2561,'dark_oak_log[axis=z]')
        b.set(x,73,2562,'lantern[hanging=true]')


def _zao_thresholds176(b):
    """藻园横墙内券及门西南旧拟马圈。南门循样098-3旧位，样1203不据签补券。
    檐下承接、土肩散石和栏内蹄迹为格网推拟。保留原门脚、两棚分间及后置槽阶。
    """
    for x in (132,140):
        # 北口挑头上原为上半板，贴柱轴处下落半格。南口借侧墩托出短梁头。
        b.set(x,75,2488,'deepslate_tiles')
        b.set(x,74,2533,'dark_oak_log[axis=z]')

    # 旧坡南北两头已有低石。两侧错开顺地露脚，横过坡肩也能分半级走。
    for x,z in ((81,2538),(81,2539),(88,2539),(88,2540)):
        b.set(x,69,z,'mossy_cobblestone_slab')

    for c in (64,99):
        # 端柱和次间柱出短枋，接明间檐枋。每格都贴到原挑檐，不动柱间的净口。
        for d in (-1,1):
            for i in range(5,16):
                x=c+d*i
                if i in (9,15):
                    b.fill(x,74,2559,x,74,2560,'dark_oak_log[axis=z]')
                else:
                    b.set(x,74,2559,'spruce_slab[type=top]')
            b.set(c+d*3,74,2560,'spruce_planks')
        # 槽旁原草地只在半阶前局部见土，不连成横街。Z2559 由 ma149 另核原草脚。
        for t in (c-12,c-7,c+6,c+11):
            for z in range(2553,2559):
                for x in (t,t+1):
                    if z>=2557 or (x+z)%3==0 or (z==2555 and x==t):
                        b.set(x,68,z,'coarse_dirt')


def _zao_bank68(b):
    """图73、88、90。券门北侧窄座与南面抱脚各落砖基，进水闸墙外按原岸不等出脚。"""
    for d in (-1,1):
        x=136+5*d
        b.fill(x,67,2489,x,67,2497,'stone_bricks')
        b.fill(x-d,67,2489,x-d,67,2497,'stone_bricks')
        b.fill(x,68,2489,x,68,2491,'polished_andesite')
        b.set(x,68,2497,'polished_andesite')
        # 南座下沿一层出脚，收在原七格券口之外。门扇、内券和墙中间的净道保留。
        b.fill(x-d,68,2498,x,68,2498,'polished_andesite')
        b.fill(x-d,69,2498,x,69,2498,'smooth_stone_slab')
    # 墙外西侧斜出，东岸短接向东的支河。石材和高低随旧岸拟，水体不进退。
    for z,lo,hi in ((2510,320,320),(2511,319,320),(2512,318,319),(2513,318,318),
                      (2510,341,341),(2511,342,342),(2512,342,342)):
        b.fill(lo,64,z,hi,66,z,'stone_bricks')
        b.fill(lo,67,z,hi,67,z,'smooth_stone' if z<2512 else 'polished_andesite')
        b.fill(lo,68,z,hi,68,z,'cave_air')


def _east_tail69(b):
    """图91，长春园东墙双跨。干岸分层收脚，七个水孔、墙线、桥腰与水面原位。"""
    # 墙闸两头在岸上外展约一阶宽。补齐旧阶旁的反坡，西南折墙下从外列落地。
    # 分级、石种为模型表达，地盘上未标每蹬尺寸。
    for side in (-1, 1):
        high = 790 if side < 0 else 808
        face = 'south' if side < 0 else 'north'
        for x in (5096, 5106):
            b.set(x,70,high,'polished_andesite')
            b.set(x,71,high,'smooth_stone')
            for j in (1, 2, 3):
                z = high + side*j
                b.fill(x,64,z,x,71-j,z,'stone_bricks')
                b.set(x,66,z,'andesite')
                b.set(x,72-j,z,'polished_andesite_stairs[facing='+face+']')
        # 西翼台帮依次收低。外沿现有水面到此为止，不在水中补脚。
        for j in (1, 2, 3):
            z = high + side*j
            b.fill(5095,64,z,5095,70-j,z,'stone_bricks')
            b.set(5095,71-j,z,'smooth_stone_slab')
        b.set(5095,69,high,'polished_andesite')
        b.set(5095,70,high,'smooth_stone_slab')

    # 外跨东头。北岸的紧转在更外侧，南岸贴桥脚就回折。
    # 只在五列干岸分出高岸、低脚，向外汊折行。低石顶比静水高半格。
    # 两端既有外路踏步在 Z780、814，均保留。
    for x in range(5118,5123):
        n = (787,787,787,786,786)[x-5118]
        s = (808,809,810,811,813)[x-5118]
        for z in (*range(786,788), *range(808,s+1)):
            b.fill(x,64,z,x,65,z,'stone_bricks')
            if z == 787:
                b.set(x,68,z,'cave_air')
            low = z > n if z < 800 else z < s
            if low:
                b.set(x,66,z,'polished_andesite_slab' if (z in (787,808) or x == 5122) else 'stone_brick_slab')
                b.set(x,67,z,'cave_air')
            else:
                b.set(x,66,z,'polished_andesite')
                if x == 5118 or (z == n and x < 5121):
                    b.set(x,67,z,'smooth_stone')
                elif z == 786 and x in (5119,5120):
                    b.set(x,67,z,'stone_brick_stairs[facing=south]')
    # 桥后台基接路。北接平段，南端在贴脚处就退下一级。
    for z in (*range(781,786), *range(809,814)):
        b.fill(5118,64,z,5118,65,z,'stone_bricks')
        b.set(5118,66,z,'andesite')
        if z in (781,785,809,813):
            b.set(5118,67,z,'polished_andesite_stairs[facing=west]')
        else:
            b.set(5118,67,z,'polished_andesite')


def _north70_west_room(b):
    """样045-1，西值房主身外边和两道内分线。保留明间门净宽、房基、耳房和瓦面。"""
    # 图内 u1346、1410、1480、1555，取主身二十格。东缝比旧梁架向西一格。
    # 以原支承做法移动内梁及梁上短木，不拉伸瓦顶，不改通路和地坪。
    for z in range(132,139):
        b.set(1913,74,z,'air')
    for y,zs in ((75,(133,135,137)),(76,(134,135,136))):
        for z in zs:
            b.set(1912,y,z,b.get(1913,y,z))
            b.set(1913,y,z,'air')
    b.set(1913,73,135,'air')
    b.set(1912,73,135,'lantern[hanging=true]')
    for x in (1905,1912):
        b.fill(x,74,131,x,74,139,'dark_oak_log[axis=z]')
        for z in (131,139):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,73,z,'stripped_dark_oak_log')
    for d in (-1,1):
        z,under,edge=135+4*d,135+5*d,135+6*d
        b.set(1913,74,z,'dark_oak_log[axis=x]')
        b.set(1913,73,z,'stripped_spruce_log[axis=x]')
        b.set(1913,70,z,'stone_bricks')
        b.set(1913,71,z,'white_stained_glass_pane')
        b.set(1913,72,z,'oak_fence')
        # 乾隆五十九年西值房和游廊合列的挑换修项有椽望、连檐、瓦口。
        # 仅表出檐下可见的一排木头和望板，节距取模型，东西柱线处接前后梁。
        face='north' if d>0 else 'south'
        for x in range(1899,1920):
            joint=x in (1899,1905,1912,1919)
            if joint:
                b.set(x,73,under,'dark_oak_stairs[half=top,facing='+face+']')
                b.set(x,74,under,'stripped_spruce_log[axis=z]')
                b.set(x,74,edge,'stripped_spruce_log[axis=z]')
            else:
                if x==1913:
                    b.set(x,73,under,'air')
                b.set(x,74,under,'oak_slab[type=top]' if x%2 else 'spruce_slab[type=top]')
                b.set(x,74,edge,'spruce_slab[type=top]')
        # 缝下短托各朝柱头，檐口不留旧轴。
        for x in (1899,1905,1912,1919):
            for j in (-1,1):
                if 1899<x+j<1919:
                    b.set(x+j,74,under,'dark_oak_stairs[half=top,facing='+('west' if j>0 else 'east')+']')


def _north70_upper(b):
    """《鱼跃鸢飞》右上。仅据南面所见分出浅柱、青枋、深色横面和檐下短木。"""
    x=1976
    posts=(-23,-19,-12,-4,4,12,19,23)
    for u in posts:
        p=x+u
        b.fill(p,81,119,p,84,119,'stripped_oak_log')
        b.set(p,80,119,'polished_diorite')
        b.set(p,85,119,'dark_prismarine')
        # 浅色柱脚与柱前深色栏杆分开。南廊原环路仍完整留在中间。
        b.set(p,80,121,'stripped_dark_oak_log')
    for u in range(-23,24):
        p=x+u
        if u not in posts:
            b.set(p,80,121,'dark_oak_fence')
        # 画面上瓦下先见细密的黄、褐短段，下面另起青色横带。
        # 以格网疏化，柱头原挑木和照明不变。
        if u not in posts:
            b.set(p,87,120,'stripped_oak_log[axis=z]' if u%2==0 else 'spruce_slab[type=top]')
        b.set(p,87,121,'stripped_oak_log[axis=z]' if u%2==0 else 'dark_oak_slab[type=top]')
        b.set(p,86,119,'stripped_spruce_log[axis=x]')
    # 正中横面只取深蓝一带，不定匾名，不写臆拟文字。
    b.fill(1975,84,119,1977,84,119,'blue_terracotta')
    # 四间槛窗，暖色板心之上为浅色分扇。次间单梃、梢间双梃。
    for l,r in ((-19,-12),(-12,-4),(4,12),(12,19)):
        for u in range(l+1,r):
            p=x+u
            centre=abs(2*u-l-r)<=1
            b.set(p,80,116,'stripped_oak_log')
            b.set(p,81,116,'stripped_spruce_log[axis=x]')
            b.set(p,82,116,'stripped_spruce_log' if centre else 'white_stained_glass_pane')
            b.set(p,83,116,'stripped_spruce_log' if centre else 'birch_fence')
            b.set(p,84,116,'stripped_spruce_log[axis=x]' if centre else 'oak_fence')


def _zao_rims184(b):
    """样1704、1203折榭横三格与东列中框。依现有柱距收旧踏步，托木、石帮为推拟。"""
    # 北间两边槛墙止于 X205/213。台前随 X206、212 两柱收边，不随南面旧亭轴。
    b.fill(207,69,2381,211,69,2381,'stone_brick_stairs[facing=south]')
    for x in (206,212):
        b.set(x,69,2381,'polished_andesite_slab')
        b.set(x,68,2383,'stone_bricks')
    for x,side in ((207,'west'),(211,'east')):
        b.set(x,73,2383,'mangrove_stairs[half=top,facing='+side+']')
    # 中屋临池一面，两山柱之间净七格。加长托木，保留下方整间敞面与原西阶。
    for z,d,side in ((2396,1,'north'),(2404,-1,'south')):
        b.set(287,74,z+d,'stripped_mangrove_log[axis=z]')
        for j,h in ((1,73),(2,74)):
            b.set(287,h,z+j*d,'mangrove_stairs[half=top,facing='+side+']')
    # 背檐夹窗的既有立梃上抵顺枋，底下保留槛墙。
    b.set(293,74,2400,'stripped_mangrove_log')


def _zao_toe170(b):
    """藻园东池东列。样1704、1203、故宫书00005462核北二格、中框与南三格。
    北端收砌和两处错接沿用原廊柱线。石脚、踏面和檐下散水为就地推拟。
    """
    stone,edge='stone_bricks','polished_andesite'
    # 北列开口 X289..291。旧直廊余台向东偏一格，顺两山对称收头。
    # 退在北墙以内，东端半石缓接斜墙和廊角的一格转弯。
    b.fill(287,68,2380,293,68,2380,stone)
    for x in (287,288,292,293):
        b.set(x,69,2380,edge if x in (288,292) else 'polished_andesite_slab')
    b.fill(289,69,2380,291,69,2380,'stone_brick_stairs[facing=south]')
    b.fill(287,68,2379,293,68,2379,'andesite')
    b.fill(289,68,2379,291,68,2379,edge)
    # 两个露天短接段原有石面，下层补齐两端台明之间的草缝。低槛一西一东不动。
    for a in (2392,2405):
        b.fill(289,68,a,293,68,a+3,stone)
    # 北段与中框间朝东背巷收阶，南段原阶朝西。保留原巷，不在东墙开洞。
    b.fill(294,68,2392,294,68,2395,stone)
    b.fill(294,69,2393,294,69,2394,'stone_brick_stairs[facing=west]')
    for z in (2392,2395):
        b.set(294,69,z,edge)
    b.fill(295,68,2392,295,68,2395,'andesite')
    # 只贴北二格及中屋背檐下一列，东侧仍是草地，未据河图短墨凿水。
    b.fill(294,68,2380,294,68,2391,'andesite')
    b.fill(294,68,2396,294,68,2403,'andesite')


def _zao_east_row71(b):
    """藻园东池。样1704与1203均分三段，北二、中央近方、南三。只还原外轮廓，三处不署名。"""
    from timber import _Frame, _roof
    from voxel import B
    # 撤去旧直廊中与图上分段不合的梁柱和同高通脊。保留原桥头、东墙及馆侧短廊。
    for x in range(288,295):
        for z in range(2380,2430):
            for h in range(70,77):
                if b.get(x,h,z) not in (None,'air'):
                    b.set(x,h,z,'air')
    ash='polished_andesite'
    pale='white_terracotta'
    stone='stone_bricks'
    red='stripped_mangrove_log'
    tie='dark_oak_log[axis=x]'
    beam='dark_oak_log[axis=z]'
    def section(x,axes,level):
        # 局部柱线按纵深折算，岸路仍留在 X285，北廊让出东北角的斜墙。
        r=x+6
        a,u=axes[0],axes[-1]
        m=(a+u)//2
        b.fill(x,68,a,r,68,u,stone)
        b.fill(x,69,a,r,69,u,'smooth_stone')
        b.fill(x+1,69,a+1,r-1,69,u-1,stone)
        for j in (x,r):
            b.fill(j,69,a,j,69,u,ash)
            b.fill(j,level-1,a,j,level-1,u,beam)
            b.fill(j,level-2,a,j,level-2,u,'stripped_mangrove_log[axis=z]')
            for z in axes:
                b.set(j,70,z,'smooth_stone')
                b.fill(j,71,z,j,level-3,z,red)
                b.set(j,level-2,z,'dark_prismarine')
                for q,d in ((-1,'south'),(1,'north')):
                    if a<z+q<u:
                        b.set(j,level-3,z+q,'mangrove_stairs[half=top,facing='+d+']')
        for z in axes:
            b.fill(x,level-1,z,r,level-1,z,tie)
            for j,d in ((x+1,'west'),(r-1,'east')):
                b.set(j,level-2,z,'dark_oak_stairs[half=top,facing='+d+']')
            b.fill(x+1,69,z,r-1,69,z,'stripped_spruce_log[axis=x]')
        # 每段尽头的两山露出收口。中央方格不据两侧墨点隔作两间。
        for z in (a,u):
            for j in (x+1,r-1):
                b.set(j,70,z,stone)
                b.fill(j,71,z,j,level-3,z,pale)
            b.fill(x+2,level-2,z,r-2,level-2,z,'stripped_spruce_log[axis=x]')
        # 原图只分格，背檐槛墙、漏棂与临湖敞面参考近人复原画并作通行处理。
        for v,t in zip(axes,axes[1:]):
            b.fill(r,70,v+1,r,70,t-1,stone)
            b.fill(r,71,v+1,r,level-3,t-1,pale)
            b.fill(r,71,v+2,r,level-4,t-2,'mangrove_fence')
            if t-v>=7:
                b.fill(r,71,(v+t)//2,r,level-4,(v+t)//2,red)
            b.fill(r-1,70,v+1,r-1,70,t-1,'spruce_slab')
        # 南段三格中间接既有石桥。屋面采用小灰瓦卷棚，不套大殿尺度。
        roof=B()
        _roof(_Frame(roof,x+3,m,'w'),level,u-a+1,7,1,'juan','gray','garden',[v-m for v in axes])
        for p,k in roof.blocks.items():
            if p[0]==294 and p[2]<=2381 and p[1]>=77:
                continue  # 保留外墙原压瓦
            b.set(*p,k)
        for z in axes[1:-1] or (m,):
            b.fill(x+1,level-1,z,r-1,level-1,z,tie)
            b.set(x+3,level-2,z,'lantern[hanging=true]')
    section(287,(2381,2386,2391),76)
    section(287,(2396,2404),77)
    section(288,(2409,2414,2419,2424),76)
    # 南北两个开敞间隔，西短线在北、东短线在南，仍留低槛和可走的原石路。
    for j,v,t in ((287,2392,2395),(294,2405,2408),(294,2425,2429)):
        b.fill(j,68,v,j,69,t,stone)
        b.fill(j,70,v,j,70,t,pale)
        b.fill(j,71,v,j,71,t,'deepslate_tile_slab')
        for z in (v,t):
            b.set(j,70,z,ash)
            b.set(j,71,z,'polished_deepslate')
    for x,v,t in ((288,2392,2395),(289,2405,2408),(289,2425,2429)):
        b.fill(x,69,v,293,69,t,ash)
        b.fill(290,69,v,292,69,t,stone)
    for z in (2404,2430):
        b.fill(294,68,z,294,69,z,stone)
        b.set(294,70,z,ash)
        b.set(294,71,z,'deepslate_tile_slab')
    # 面池次格低槛。前廊北头、西阶、桥口和南头留穿行处。
    for x,a,u in ((287,2386,2391),(288,2409,2414),(288,2419,2424)):
        b.fill(x,70,a+1,x,70,u-1,'mangrove_fence')
        b.fill(x+1,70,a+1,x+1,70,u-1,'spruce_slab')
    for a,u in ((2382,2385),(2398,2400)):
        b.fill(286,69,a,286,69,u,'stone_brick_stairs[facing=east]')
    for z in (2397,2401):
        b.set(286,69,z,ash)
    for z in (2397,2401,2403):
        b.set(287,70,z,'mangrove_fence')
    b.set(287,70,2402,'mangrove_fence')
    # 中间方框靠池的一侧，取图上横线向岸收口。脚下只动陆地，水线和旧桥都不前移。
    # 不能据线定为埠头，故在已有高差上收一小段岸石，不设船位。
    for z in range(2396,2403):
        b.fill(280,64,z,281,66,z,'andesite')
        b.set(280,67,z,ash if 2398<=z<=2400 else 'tuff')
        b.set(281,67,z,stone)
        b.set(281,68,z,'stone_brick_stairs[facing=east]' if 2398<=z<=2400 else 'andesite')
    # 紧贴低岸的自动地面会高出一格。仅清出岸石上方已有旱地的五个脚位。
    b.fill(280,68,2397,280,68,2401,'cave_air')
    for z in (2396,2402):
        b.set(280,68,z,'andesite_slab')
    b.fill(287,69,2398,287,69,2400,'stripped_dark_oak_log[axis=z]')
    b.fill(288,69,2415,288,69,2418,ash)
    for v,t in ((2406,2407),(2426,2428)):
        b.fill(288,69,v,288,69,t,'stone_brick_stairs[facing=east]')
    # 南端保留怀新馆原来的东附廊，收旧通脊的北口。
    for x in (289,293):
        b.set(x,73,2430,'dark_prismarine')
    b.fill(289,74,2430,293,74,2430,tie)


def _east_gate_returns72(b):
    """图71、91。门外两短墙各留一道外凸小门。北南深度分别量，不改变大东门和引桥。"""
    ash='polished_andesite'
    brick='stone_bricks'
    cap='deepslate_tile_slab'
    post='stripped_dark_oak_log'
    lintel=post+'[axis=x]'
    # 墙座 X5088。图91前后界向外各折一小格，北侧离西墙略远，南侧进深略大。
    for side,c,z,depth,bend in ((-1,5097,1443,2,5106),(1,5095,1529,4,5104)):
        def row(k):
            return z+side*k
        # 撤旧平门的门帮、檩枋与平顶。左右原墙不重砌，挪开旧抱框的位置补实。
        for x in range(5092,5101):
            for t in range(-2,3):
                for y in range(69,77):
                    if b.get(x,y,row(t)) not in (None,'air'):
                        b.set(x,y,row(t),'air')
            if abs(x-c)>3:
                b.set(x,69,z,brick)
                b.fill(x,70,z,x,74,z,'red_terracotta')
                b.set(x,75,z,'deepslate_tiles')
                b.set(x,76,z,cap)
        # 脚面与夹院齐平。门内留原五格净道，木扉贴两帮收，不在夹道横立槛石。
        for t in range(-2,depth+2):
            j=row(t)
            b.fill(c-3,68,j,c+3,68,j,brick)
            b.fill(c-2,68,j,c+2,68,j,ash if t in (0,depth) else 'andesite')
        for x in (c-3,c+3):
            for t in range(depth+1):
                j=row(t)
                b.set(x,69,j,'smooth_stone')
                if t in (0,depth):
                    b.fill(x,70,j,x,73,j,post)
                else:
                    b.fill(x,70,j,x,73,j,'mangrove_planks')
                    b.set(x,70,j,'stripped_mangrove_log[axis=z]')
                    b.set(x,73,j,'stripped_mangrove_log[axis=z]')
            b.fill(x,74,min(z,row(depth)),x,74,max(z,row(depth)),post+'[axis=z]')
        for t in (0,depth):
            j=row(t)
            b.fill(c-3,74,j,c+3,74,j,lintel)
            b.fill(c-2,73,j,c+2,73,j,'stripped_spruce_log[axis=x]')
            for s in (-1,1):
                face='west' if s<0 else 'east'
                b.set(c+s*2,72,j,'dark_oak_stairs[facing='+face+',half=top]')
                b.set(c+s*3,74,j,'dark_prismarine')
                if t:
                    b.set(c+s*4,74,j,'dark_oak_stairs[facing='+('east' if s<0 else 'west')+',half=top]')
                else:
                    b.set(c+s*4,74,j,lintel)  # 接横墙处封实，避免从枋尾望穿墙顶
        # 顺图上出凸方向做两坡，沿墙一面坡脚略入院。瓦色、柱头及檐下照明推拟。
        mid=depth//2
        for t in range(-1,depth+2):
            j=row(t)
            dist=abs(t-mid)
            y=76+mid-dist
            face='north' if (mid-t)*side<0 else 'south'
            if 0<t<depth:
                b.fill(c-2,74,j,c+2,74,j,'spruce_planks')
            if 0<=t<=depth:
                b.fill(c-3,75,j,c+3,y-1,j,'dark_oak_planks')
            b.fill(c-4,y,j,c+4,y,j,'deepslate_tile_stairs[facing='+face+']' if dist else 'deepslate_tiles')
            if not dist:
                b.fill(c-4,y+1,j,c+4,y+1,j,'polished_deepslate_slab')
                b.set(c,73,j,'lantern[hanging=true]')
            for x in (c-4,c+4):
                if 0<=t<=depth:b.fill(x,75,j,x,y-1,j,'polished_deepslate')
                if not dist:b.set(x,y+1,j,'polished_deepslate')
        # 两道同向纵线之间，靠河的一道在门院处内折。只作门旁压脚，远段止于地面。
        for t in range(1,depth+1):
            j=row(t)
            b.fill(bend,67,j,bend,68,j,brick)
            if t==depth:
                b.set(bend,69,j,'polished_andesite_slab')
            else:
                top=68+depth-t
                if top>69:b.fill(bend,69,j,bend,top-1,j,brick)
                b.set(bend,top,j,ash)
                b.set(bend,top+1,j,'smooth_stone_slab')
        # 横墙两端石座随门槛接齐。旧屋山墙、后柱、园垣主墙均不移。
        for x in range(5091,bend+1):
            if abs(x-c)>=3:
                b.set(x,68,z,ash)
        for s in (-1,1):
            x=c+3*s
            for j in (row(-1),row(depth+1)):
                b.set(x,69,j,'polished_andesite_stairs[facing='+('north' if j>row(mid) else 'south')+']')
    # 两尊上座侧面短边凹入，角足与垂尖承托保留。#571 第46、47页。
    # 低座与地面间有通长薄沿，做在地平处。不加高总身，不改爪下物及左右顺序。
    for z in (1472,1500):
        for k in range(-3,4):
            b.fill(5104,68,z+k,5110,68,z+k,ash)
            if abs(k)<=2:b.fill(5105,68,z+k,5109,68,z+k,'smooth_stone')
        for d in (-1,1):
            face='north' if d>0 else 'south'
            b.set(5108,70,z+d,'polished_andesite_stairs[facing='+face+',half=top]')
            b.set(5107,70,z+d,'chiseled_stone_bricks')


def _southwest_rows73(b):
    """西南门。图90样1203以西南门心及进水闸为横向基准。
    门外两排分别按原图分格。门内窄格解释为相向夹屋，职掌、立面和地坪推拟。
    不指名水闸门，不移动旧门、围垣、水口或外河。
    """
    def row(posts, front, depth, sign, side=False):
        # u 顺开间，v 自前檐向后。小屋不改已成的城门挑檐。
        def at(u,y,v):
            return (front+sign*v,y,u) if side else (u,y,front+sign*v)
        def line(u,y,v,w,h,d,block):
            b.fill(*at(u,y,v),*at(w,h,d),block)
        def dot(u,y,v,block):
            b.set(*at(u,y,v),block)
        inward,outward=('east','west') if side else ('south','north')
        if sign<0:inward,outward=outward,inward
        along='z' if side else 'x'
        across='x' if side else 'z'
        beam='dark_oak_log[axis='+along+']'
        tie='spruce_log[axis='+across+']'
        L,p,q,R=posts
        mid=(p+q)//2
        ridge=depth//2
        # 素石散水，墙脚收在门台外。两排横屋成巷，山面不添门。
        line(L,68,0,R,68,depth,'polished_andesite' if side else 'stone_bricks')
        line(L,69,0,R,69,depth,'polished_andesite')
        line(L+1,69,1,R-1,69,depth-1,'spruce_planks')
        for u in (L,R):
            line(u,70,1,u,74,depth-1,'light_gray_terracotta')
            line(u,70,1,u,70,depth-1,'stone_bricks')
        line(L,70,depth,R,74,depth,'white_terracotta')
        line(L,70,depth,R,70,depth,'stone_bricks')
        for u in posts:
            for v in (0,depth):
                dot(u,70,v,'smooth_stone')
                line(u,71,v,u,74,v,'stripped_spruce_log')
            line(u,75,-1,u,75,depth+1,tie)
            line(u,76,ridge,u,76+ridge//2,ridge,'stripped_spruce_log')
        for v in (0,depth):
            line(L,75,v,R,75,v,beam)
        # 次间下槛、木棂，外檐中间留道，门扇收在两侧，不添匾。
        for l,r in ((L,p),(q,R)):
            line(l+1,70,0,r-1,70,0,'stone_bricks')
            line(l+1,71,0,r-1,71,0,'spruce_planks')
            line(l+1,74,0,r-1,74,0,beam)
            for u in range(l+1,r):
                if (u-l)%3==0:
                    line(u,72,0,u,73,0,'stripped_dark_oak_log')
                else:
                    dot(u,72,0,'white_stained_glass_pane')
                    dot(u,73,0,'spruce_fence')
            if not side:
                # 山侧的隔扇偏向后檐，留过人宽度。
                col=p if l==L else q
                line(col,70,depth-2,col,74,depth-1,'spruce_planks')
                line(col,70,depth-3,col,74,depth-3,'stripped_spruce_log')
                line(col,72,depth-2,col,73,depth-1,'spruce_fence')
                for u in (l+2,r-2):
                    dot(u,73,depth,'white_stained_glass_pane')
        if side:
            # 窄间北扇贴柱收至柱内，不吞去一整列净宽。
            line(p,70,1,p,73,1,'dark_oak_planks')
        for u in ((q-1,) if side else (p+1,q-1)):
            line(u,70,0,u,73,1,'dark_oak_planks')
            dot(u,72,-1,'dark_oak_button[face=wall,facing='+outward+']')
        line(p+1,74,0,q-1,74,0,beam)
        line(p+1,69,-1,q-1,69,-1,'stone_brick_stairs[facing='+inward+']')
        for u in (p,q):
            dot(u,69,-1,'stone_bricks')
        for u in (L,p,q,R):
            dot(u,74,-1,'spruce_stairs[facing='+inward+',half=top]')
        # 下檐伸一格，硬山逐皮收分。纵向屋列压低檐口，避开大门两角。
        for v in range(-1,depth+2):
            rise=(min(v,depth-v)+1)//2
            h=76+rise
            for u in (L,R):
                if h>76:line(u,76,v,u,h-1,v,'stone_bricks')
            if 0<=v<=depth:
                line(L+1,h-1,v,R-1,h-1,v,beam if h>76 else 'dark_oak_planks')
            mat='deepslate_tiles' if min(v,depth-v)%2==0 else 'deepslate_tile_slab'
            if v==ridge:mat='polished_deepslate'
            line(L,h,v,R,h,v,mat)
            for u in (L,R):
                dot(u,h,v,'polished_deepslate' if mat!='deepslate_tile_slab' else 'polished_deepslate_slab')
            if v==ridge:
                line(L,h+1,v,R,h+1,v,'polished_deepslate_slab')
                for u in (L,R):dot(u,h+1,v,'deepslate_bricks')
        # 檐下短枋托住出挑的瓦头。门内夹屋灯在后，临河两排挑至巷口。
        for v in (-1,depth+1):
            for l,r in zip(posts,posts[1:]):
                line(l+1,75,v,r-1,75,v,beam if l==p and v<0 else 'dark_oak_slab[type=top]')
        line(p,75,2,q,75,2,beam)
        dot(mid,74,2 if side else -1,'lantern[hanging=true]')

    # 门内纵列。南端落在旧门台北侧，柱脚、瓦头均不挤压原门洞。
    row((2487,2491,2496,2500),599,6,-1,True)
    row((2488,2491,2496,2500),617,6,1,True)
    # 图上北列间距约7、9、9，南列约8、7、12。沿外河北岸取整。
    b.fill(565,68,2545,591,68,2551,'andesite')
    b.fill(566,68,2546,590,68,2550,'stone_bricks')
    b.fill(566,68,2548,590,68,2548,'smooth_stone')
    row((566,573,581,590),2544,10,-1)
    row((566,573,580,590),2552,8,1)


def _zao_western74(b):
    """藻园。样1704、样1203的西纵列与内侧短框。读间架，不据此给西列定名。
    横廊两端和书屋明间不动。近人图供西列墙色、檐下开敞程度参考。
    """
    post='stripped_mangrove_log'
    across='dark_oak_log[axis=x]'
    along='dark_oak_log[axis=z]'
    shoe='smooth_stone'
    edge='polished_andesite'
    lamp='lantern[hanging=true]'
    # 旧西廊按等距铺十跨。两图西列均读十道横线。
    # 以样1203首末线2648、2715内插，不挤占2321、2378的横向廊心。
    frames=(2320,2325,2334,2339,2346,2354,2363,2370,2376,2381)
    for z in (2326,2332,2338,2344,2350,2357,2369,2375):
        for x in (114,118):
            b.fill(x,70,z,x,73,z,'air')
        b.fill(115,73,z,117,74,z,'air')
    for x in (114,118):
        b.fill(x,69,2320,x,69,2381,edge)
    for z in frames:
        b.fill(114,69,z,118,69,z,shoe)
        b.fill(115,74,z,117,74,z,across)
        for x,k,face in ((114,115,'west'),(118,117,'east')):
            b.set(x,70,z,edge)
            b.fill(x,71,z,x,72,z,post)
            b.set(x,73,z,'dark_prismarine')
            b.set(k,73,z,'dark_oak_stairs[facing='+face+',half=top]')
        if z in (2325,2339,2354,2370):
            b.set(116,73,z,lamp)
        elif z in (2346,2363):
            b.set(116,73,z,'air')
    # 白墙在西，东檐向竹院。短窗、隔扇与坐槛只示意，横巷与两端不设门槛。
    for k,(p,q) in enumerate(zip(frames,frames[1:])):
        c=(p+q)//2
        b.fill(114,70,p+1,114,70,q-1,'stone_bricks')
        b.fill(114,71,p+1,114,72,q-1,'white_terracotta')
        b.fill(114,73,p+1,114,73,q-1,along)
        if k in (1,3,4,5,6,8):
            b.fill(114,71,c-1,114,72,c+1,'mangrove_fence')
            for z in (c-2,c+2):
                if p<z<q:b.fill(114,71,z,114,72,z,post)
        if k in (0,3,6,8):continue
        b.fill(118,70,p+1,118,70,q-1,'mangrove_planks')
        b.fill(118,73,p+1,118,73,q-1,'stripped_mangrove_log[axis=z]')
        if k in (1,5):
            b.fill(118,71,p+1,118,72,q-1,'white_stained_glass_pane')
            for z in (p+2,c,q-2):
                b.fill(118,71,z,118,72,z,post)
        else:
            b.fill(118,71,p+1,118,71,q-1,'mangrove_fence')
    # 东侧横路落步。此路原来对着一根柱子。
    b.fill(119,69,2342,119,69,2344,'stone_brick_stairs[facing=west]')
    b.fill(118,69,2342,118,69,2344,shoe)

    # 图90书屋西北内侧小框，图74同处有折角。只在双线间起一短间。
    # 上下单线衔接的作法不详，沿原路错两次步，保留两段露天和一线竹根。
    b.fill(126,69,2346,130,69,2353,edge)
    b.fill(127,69,2347,129,69,2352,'stone_bricks')
    for z,t,face in ((2346,2345,'south'),(2353,2354,'north')):
        b.fill(126,69,z,130,69,z,shoe)
        b.fill(127,69,t,129,69,t,'stone_brick_stairs[facing='+face+']')
        b.fill(126,74,z,130,74,z,across)
        for x in (126,130):
            b.set(x,70,z,edge)
            b.fill(x,71,z,x,73,z,post)
            b.set(x,73,t,'dark_oak_stairs[half=top,facing='+face+']')
            b.set(x,74,t,along)
    for x in (126,130):
        b.fill(x,74,2347,x,74,2352,along)
        # 短间隔竹对望，只留低槛。梁端短木承出檐，面内不设窗墙。
        b.fill(x,70,2347,x,70,2352,'mangrove_fence')
        b.fill(x,73,2347,x,73,2352,'dark_oak_log[axis=z]')
        for z,face in ((2347,'north'),(2352,'south')):
            b.set(x,72,z,'dark_oak_stairs[facing='+face+',half=top]')
        for z in (2346,2353):
            b.set(x,73,z,'dark_prismarine')
            b.set(125 if x==126 else 131,74,z,'dark_oak_stairs[half=top,facing='+('east' if x==126 else 'west')+']')
    for x in range(125,132):
        rise=3-abs(x-128)
        top=75+rise//2
        b.fill(x,top,2345,x,top,2354,'deepslate_tiles' if rise%2 else 'deepslate_tile_slab')
        if top>75:b.fill(x,75,2345,x,75,2354,'dark_oak_planks')
    b.fill(128,77,2345,128,77,2354,'polished_deepslate_slab')
    b.fill(126,74,2350,130,74,2350,across)
    b.set(128,73,2350,lamp)
    # 北端沿横路进亭，南端接书屋回折处的旧三格宽踏道。
    for z in (2355,2356):
        l=127+(z-2355)
        b.fill(l,68,z,132,68,z,'stone_bricks')
        b.fill(l+1,68,z,131,68,z,'andesite')
    # 照柱础照片的方础及条石关系处理内折。拐角横向通行，保留缺柱的廊心。
    for z in (2360,2366,2372):
        b.fill(125,69,z,129,69,z,shoe)
        for x in ((125,) if z==2360 else (125,129)):
            b.set(x,70,z,edge)
            b.set(x,73,z,'dark_prismarine')
            b.set(x,74,z,along)
        if z!=2360:
            for x,face in ((124,'east'),(130,'west')):
                b.set(x,74,z,'dark_oak_stairs[half=top,facing='+face+']')
    for z in (2363,2369,2375):
        b.fill(125,69,z,129,69,z,edge)
        b.set(127,69,z,'stone_bricks')

    # 贮清书屋前檐，原通用柱 x139/149 与装修柱 x140/148 叠列。
    # 正列按图90内分线和现状贯通梁定 9、8、9。侧门、书案与明间均保留。
    for x,u in ((140,139),(148,149)):
        for z in (2363,2371,2373):
            b.set(x,69,z,shoe)
            b.set(x,70,z,edge)
            b.fill(x,71,z,x,74,z,post)
        b.fill(u,70,2373,u,73,2373,'air')
        b.set(u,74,2373,'dark_prismarine')
        for z in (2363,2371):
            b.set(u,70,z,'stone_bricks')
            b.set(u,71,z,'spruce_planks')
            b.fill(u,72,z,u,73,z,'mangrove_fence')
        b.fill(x,75,2363,x,75,2373,along)
        for z,face in ((2362,'south'),(2374,'north')):
            b.set(u,73,z,'air')
            b.set(u,74,z,'air')
            b.set(u,75,z,'dark_oak_stairs[half=top,facing='+face+']')
            b.set(x,75,z,'dark_prismarine')
            b.set(x,74,z,'dark_oak_planks')
            b.set(x,73,z,lamp)


def _ming_return75(b):
    """东面券栏及落岸折脚。只顺已定池线覆面，不改五孔、钟门与原踏跺。"""
    # 横向压顶接六段镂栏。铜版左缘仅截到三口，五口齐做券心浅突据金勋绘图参补。
    # 用挑石、嵌面表示，无给排水装置。旁券比中券低一级，原孔过水断面全留。
    for z in range(840,865):
        panel=(z-840)%4==0
        b.set(3406,73,z,'cut_sandstone' if panel else 'smooth_sandstone_slab')
        if panel:
            b.set(3406,71,z,'smooth_sandstone')
    for z in (842,846,852,858,862):
        b.set(3406,70,z,'chiseled_sandstone')
        b.set(3407,70,z,'smooth_sandstone_stairs[half=top,facing=west]')
        if z!=852:
            b.set(3406,69,z,'cut_sandstone_slab[type=top]')
            for i,facing in ((-1,'north'),(1,'south')):
                b.fill(3405,69,z+i,3406,69,z+i,'polished_diorite')
                b.fill(3405,68,z+i,3406,68,z+i,'polished_diorite_stairs[half=top,facing='+facing+']')
    # 对正两侧小券的墩身，束柱上承挑檐。中孔两肩以下沿用原有退让。
    for z in (844,848,856,860):
        b.fill(3403,66,z,3405,66,z,'polished_andesite')
        b.set(3405,67,z,'polished_diorite')
        b.set(3405,69,z,'quartz_pillar')
        b.set(3406,70,z,'cut_sandstone')
    # 位于原来的湿区。石皮从水面上起，背咬旧台。不让自动地基或护岸算法向池底填方。
    for z,x,x1 in (
        (833,3407,3408),(834,3407,3410),(835,3406,3411),(836,3405,3411),
        (837,3404,3411),(838,3404,3411),(839,3406,3411),(840,3408,3409),
        (864,3406,3406),(865,3404,3408),(866,3404,3409),(867,3404,3410),
        (868,3404,3410),(869,3404,3410),(870,3406,3410),(871,3408,3408)):
        b.water(x,z,x1,z)
    for side,face in ((-1,'south'),(1,'north')):
        end=852+side*12
        # 旧阶下有四格空隙，高台下有半格横缝。外侧连续壁身托住折栏。
        b.fill(3403,68,end+side,3406,68,end+side,'polished_andesite')
        b.fill(3405,68,end,3406,68,end,'polished_andesite')
        b.fill(3404,66,end+2*side,3406,69,end+2*side,'stone_bricks')
        b.fill(3404,66,end+3*side,3404,69,end+3*side,'polished_andesite')
        b.fill(3404,70,end+2*side,3406,70,end+2*side,'polished_andesite')
        # 对照遗址斜压顶及两折平面。向外一级一级放脚，留出贴西侧原有的上下路。
        for x,k,h in ((3406,0,72),(3406,1,72),(3406,2,72),(3405,3,71),
                      (3406,3,71),(3407,3,71),(3407,4,71),(3408,4,71),(3408,5,70)):
            z=end+k*side
            b.fill(x,66,z,x,67,z,'polished_andesite')
            b.fill(x,68,z,x,h-2,z,'smooth_sandstone')
            b.set(x,h-1,z,'polished_diorite')
            if k in (0,2):
                b.fill(x,67,z,x,69,z,'quartz_pillar')
                b.set(x,70,z,'cut_sandstone')
                b.set(x,72,z,'chiseled_sandstone')
                if k==2:b.set(x,73,z,'smooth_sandstone_slab')
            elif k==1:
                b.set(x,72,z,'birch_fence')
                b.set(x,73,z,'smooth_sandstone_slab')
            else:
                b.set(x,h,z,'smooth_sandstone_stairs[facing='+face+']' if k!=4 else 'cut_sandstone_slab')
    # 第一幅版画与另幅设色图仅支持北端叠石，近栏高、向池面散开。南侧不镜造。
    for x,z,h,cap in (
        (3405,836,67,'stone_slab'),(3406,836,67,'andesite'),(3406,835,67,'andesite_stairs[facing=east]'),
        (3407,839,68,'andesite_stairs[facing=north]'),(3407,838,70,'stone_stairs[facing=west]'),
        (3407,836,69,'andesite'),(3407,835,68,'stone_stairs[facing=south]'),
        (3408,839,67,'stone_slab'),(3408,838,69,'andesite_stairs[facing=west]'),
        (3408,837,70,'andesite'),(3409,838,68,'stone_stairs[facing=north]'),
        (3409,837,69,'stone_stairs[facing=west]'),(3409,836,68,'andesite_slab'),
        (3409,835,67,'stone_stairs[facing=west]'),(3410,837,67,'andesite_slab'),
        (3410,838,66,'stone_stairs[facing=west]'),(3411,837,66,'stone_slab')):
        for y in range(66,h):
            b.set(x,y,z,('tuff','andesite','stone')[(x-z+y)%3])
        b.set(x,h,z,cap)


def _north_shore76(b):
    """福海北岸。样1704、1203两版对读，台外阶与山口路均不动。"""
    cross='dark_oak_log[axis=x]'
    tie='dark_oak_log[axis=z]'
    red='stripped_mangrove_log'
    blue='cyan_terracotta'
    post='smooth_stone'
    def lower(x,z,top):
        b.set(x,70,z,post)
        b.fill(x,71,z,x,top-1,z,red)
        b.set(x,top,z,blue)
    def near_brace(x,y,z,side):
        b.set(x,y,z,blue)
        b.set(x,y-1,z,f'dark_oak_stairs[half=top,facing={side}]')
        for d,turn in ((-1,'east'),(1,'west')):
            b.set(x+d,y,z,f'dark_oak_stairs[half=top,facing={turn}]')
    def light(x,y,z):
        b.set(x,y+1,z,'dark_oak_planks')
        b.set(x,y,z,'lantern[hanging=true]')

    # 南轩。两版前沿均有内外两道横线。保留旧台四边与三间面阔，
    # 前后檐柱各移到原压边石上。内槛前仍留旧坐凳，柱内得一条通路。
    for z in (692,702):
        b.fill(2870,70,z,2888,73,z,'air')
        b.fill(2870,74,z,2888,74,z,'air')
    b.fill(2869,70,702,2889,73,702,'air')
    b.fill(2869,74,691,2889,74,691,cross)
    b.fill(2869,74,703,2889,74,703,cross)
    for z in (691,703):
        b.fill(2869,73,z,2889,73,z,blue)
        for x in (2869,2875,2883,2889):
            lower(x,z,73)
            b.fill(x,74,691,x,74,703,tie)
        b.fill(2878,73,z,2880,73,z,'dark_prismarine')
    for side in (-1,1):
        def col(n):return 2879+n*side
        # 门楣同翼廊收头。两端梢间通口对准旧步线，院窗避开角柱。
        b.set(col(10),70,692,'stone_bricks')
        b.fill(col(10),71,692,col(10),73,692,'white_terracotta')
        lower(col(8),691,73)
        b.fill(col(8),73,691,col(9),73,691,'dark_prismarine')
        b.fill(col(5),70,691,col(7),70,691,'stone_bricks')
        b.fill(col(5),71,691,col(7),72,691,'white_stained_glass_pane')
        b.fill(col(6),71,691,col(6),72,691,'stripped_dark_oak_log')
        # 小窗分扇，榻下的通长木槛沿用旧高度。窗上留棂，不附题额。
        b.fill(col(7),71,700,col(7),72,700,'stripped_dark_oak_log')
        for i in (5,9):
            b.set(col(i),72,700,'dark_oak_fence')
        for x in (col(4),col(10)):
            near_brace(x,74,704,'north')
        near_brace(col(4),74,690,'south')
        # 后檐中柱与角柱间留置原廊头的瓦顶；短枋承接过门。
        b.fill(col(8),74,691,col(8),74,692,tie)
        b.set(col(9),73,692,'dark_oak_slab[type=top]')
        light(col(5),73,701)
        b.fill(col(6),74,691,col(6),74,693,tie)
        light(col(6),73,693)

    # 后楼。三间檐柱与楼座原位。两道内挑梁旧在柱里一格，
    # 今对下檐柱和阶侧石。旧外挑副梁收在横枋上，楼板及匾全留。
    for side in (-1,1):
        a=2879+3*side
        c=a+side
        b.set(a,78,678,'dark_prismarine')
        b.set(a,79,678,'spruce_log[axis=x]')
        b.fill(a,77,679,a,79,681,'air')
        b.fill(c,78,678,c,79,681,tie)
        b.set(c,77,679,'dark_oak_stairs[half=top,facing=north]')
        b.set(c+side,79,679,cross)
        light(c+side,77,679)
    b.fill(2869,79,681,2889,79,681,cross)
    for x in (2871,2875,2883,2887):
        b.set(x,78,681,'dark_oak_stairs[half=top,facing=north]')

    # 山前第二屋。两图均分五格，居中一格与紧邻者宽度相近。
    # 只移内侧两榀，各进一格。保留山门、第五间东侧小格及旧阶全宽。
    for side in (-1,1):
        old,new=2984+4*side,2984+3*side
        for z in (719,727,729):
            lower(new,z,75)
            if z==729:
                b.fill(old,70,z,old,74,z,'air')
                continue
            # 槛墙上两扇窗，明间开口五格。旧窗心随次间回正。
            for d in range(4,9):
                x=2984+d*side
                b.set(x,70,z,'stone_bricks')
                b.set(x,71,z,'spruce_planks')
                if d==6:
                    b.fill(x,72,z,x,74,z,'stripped_dark_oak_log')
                else:
                    b.fill(x,72,z,x,73,z,'white_stained_glass_pane')
                    b.set(x,74,z,'dark_oak_fence')
        for z in range(719,730):
            b.set(old,76,z,cross if z in (719,727,729) else 'air')
            b.set(new,76,z,tie)
        for z in (721,722,726,727):
            b.set(old,77,z,'air')
            b.set(new,77,z,tie)
        for z in (723,725):
            b.set(old,78,z,'air')
            b.set(new,78,z,tie)
        b.fill(old,77,724,old,78,724,'air')
        b.fill(new,77,724,new,78,724,red)
        b.set(old,75,724,'air')
        b.set(new,75,724,'lantern[hanging=true]')
        for z,facing in ((718,'south'),(730,'north')):
            b.set(old,75,z,'air')
            b.set(old+side,76,z,'air')
            near_brace(new,76,z,facing)


def _northwest_bridge77(b):
    """样098-3西北门桥，两横界内桥腰约为两岸距的十二比四十三。"""
    # 原石岸、展脚和两道石枕不移。桥身栏心距六格，桥耳向岸各放四格。
    for side in (-1,1):
        outer=596+4*side
        inner=596+3*side
        b.fill(7,69,outer,17,71,outer,'air')
        b.fill(7,69,inner,17,69,inner,'stripped_dark_oak_log[axis=x]')
        b.fill(7,70,inner,17,70,inner,'spruce_fence')
        for x in (7,12,17):
            # 木横枕出头，上立三对原栏柱。枕端造法随旧模型，只据图校两栏间宽。
            b.fill(x,69,inner,x,69,outer,'stripped_spruce_log[axis=z]')
            b.set(x,70,inner,'stripped_dark_oak_log')
            b.set(x,71,inner,'dark_oak_slab')
        for end in (-1,1):
            # 中枕两边斜收，保留从原东岸观桥的横木轮廓。仅为木作表现。
            b.set(12+end,69,outer,'spruce_stairs[half=top,facing='+('east' if end<0 else 'west')+']')
            # 收腰即到石木接缝。横枕上折一格，石肩不伸入河槽。
            x=12+6*end
            b.set(x,70,inner,'polished_andesite')
            b.set(x,71,inner,'smooth_stone_slab')
            b.set(x,70,outer,'andesite_wall')
            b.set(12+7*end,69,outer,'polished_andesite')
            b.set(12+8*end,69,outer,'smooth_stone')
            b.set(12+9*end,69,outer,'stone_brick_stairs[facing='+('east' if end<0 else 'west')+']')


def _northwest_south_bank114(b):
    """图73与图90。西北门桥东脚以南，河与外垣间的干岸不中断。
    留原岸宽和桥台，接回南侧旧石面。踏石、朝向与高差是通行处理。
    """
    # 上一段止于 Z614。只收这道横埂，不往河里补土。保留 X17 贴岸绕脚。
    b.land(17,615,20,616,67)
    # 贴水两列低一格。依北肩既有处理嵌半石，低滩可折回桥脚。
    b.fill(17,67,615,18,67,615,'andesite_slab')
    b.set(19,67,615,'andesite')
    b.set(20,67,615,'gravel')
    for x,material in enumerate(('cobblestone','gravel','cobblestone','stone'),17):
        b.set(x,67,616,material)
    # 原观桥位仍在 X19 的圆石上，向东一步顺坡回到沿墙高岸。
    b.set(20,68,616,'andesite_stairs[facing=east]')


def _northwest_returns120(b):
    """样1203两条横墙间的外垣。只收两山，不改夹道、门桥及内门。"""
    # 西垣调查第15段与普通大墙做法。墙身以错缝灰石表现，拨檐一层，
    # 灰顶沿原脊高，不挪墙心。短墙在 X34 的檐下收头，保留原来的横墙瓦头。
    stones=('andesite','cobblestone','andesite','stone','cobblestone','tuff','andesite')
    for side in (-1,1):
        for i in range(10,21):
            z=596+side*i
            for x in (31,32,33):
                for y in range(71,76 if i==10 else 77):
                    k=i+(y&1)+side*x
                    b.set(x,y,z,stones[(k//2+3*y+(k%5==0))%len(stones)])
            b.set(32,70,z,'polished_andesite')
            if i==20:
                b.set(33,70,z,'polished_andesite')
            if i==10:
                continue
            for x in (30,34):
                b.set(x,77,z,'stone_brick_slab[type=top]')
            b.set(31,78,z,'stone_stairs[facing=east]')
            b.set(33,78,z,'stone_stairs[facing=west]')
            b.set(32,78,z,'stone')
            b.set(32,79,z,'stone_slab')

        # 勘察报告西北门条所引乾隆五十七年修项为悬山。原脊止在山墙内一格，
        # 原墙顶又高过山墙瓦端。沿现有门顶坡线过山一格，博缝收在出挑端。
        for i in (8,9,10):
            z=596+side*i
            tip=i==10
            if i==8:
                b.set(32,82,z,'air')
            if tip:
                b.set(32,82,z,'polished_deepslate_stairs[facing='+('south' if side<0 else 'north')+']')
            if i!=8:
                b.set(32,77,z,'stripped_mangrove_log[axis=x]' if not tip else 'stone_bricks')
                b.set(32,78,z,'stripped_mangrove_log[axis=z]')
                b.set(32,79,z,'deepslate_tiles')
                b.set(32,80,z,'polished_deepslate')
            b.set(32,81,z,'polished_deepslate' if tip else 'deepslate_tile_slab')
            for d in (-1,1):
                if i!=8:
                    b.set(32+d,77,z,'stone_bricks' if tip else 'red_terracotta')
                    b.set(32+d,78,z,'deepslate_tiles')
                    b.set(32+2*d,77,z,'deepslate_tiles')
                # 端部短脊沿用原朝向，坡中两行瓦同旧屋面相接。
                for j in (1,2,3):
                    b.set(32+j*d,80-j,z,'polished_deepslate' if tip else 'deepslate_tile_slab')
                if i==8:
                    b.set(32+3*d,77,z,'deepslate_tiles')


def _northwest_gate77(b):
    """图71与73外门进深约面阔的一半稍强。只伸外门前后两排至旧台边。"""
    along='stripped_mangrove_log[axis=z]'
    tie='stripped_mangrove_log[axis=x]'
    # 内外两门扇、阶口净宽依旧。西外门进深十，内门八，墙轴不动。
    for face in (-1,1):
        old=32+4*face
        x=old+face
        f='west' if face<0 else 'east'
        b.fill(old,70,588,old,75,604,'air')
        b.fill(x,70,587,x,75,605,'air')
        b.fill(x,74,587,x,74,605,'cyan_terracotta')
        b.fill(x,75,587,x,75,605,along)
        b.fill(x,74,595,x,74,597,'blue_terracotta')
        for s in (-1,1):
            g,z=596+s*9,596+s*5
            b.set(old,70,g,'stone_bricks')
            b.fill(old,71,g,old,74,g,'white_terracotta')
            for v in (g,z):
                b.set(x,69,v,'polished_andesite')
                b.set(x,70,v,'smooth_quartz')
                b.fill(x,71,v,x,73,v,'red_terracotta')
                b.fill(old,75,v,x,75,v,tie)
                # 原挑头外端止于瓦口。前后在柱中线下设一短替木。
                b.set(x+face,75,v,'cyan_terracotta')
                b.set(x+face,74,v,'chiseled_sandstone')
                b.set(old,74,v,'dark_oak_stairs[half=top,facing='+f+']')
                for j in (-1,1):
                    if abs(v+j-596)<=9:
                        b.set(x+face,75,v+j,'dark_prismarine_stairs[half=top,facing='+('north' if j<0 else 'south')+']')
            b.set(x+face,73,z,'lantern[hanging=true]')
            for j in (6,7,8):
                v=596+j*s
                b.set(x,70,v,'stone_bricks')
                b.set(x,71,v,along)
                b.set(x,72,v,'mangrove_planks' if j==7 else 'white_stained_glass_pane')
                b.set(x,73,v,'mangrove_planks' if j==7 else 'mangrove_fence')
            # 两门进深中部的短纵线均止于分间。保留两扇收向夹院的旧方向，
            # 上部只作抱框、门楣与柱身交接，不加额名或钉数。
            for mid,half in ((32,5),(72,4)):
                v=596+s*half
                b.set(mid+face,74,v,'stripped_dark_oak_log[axis=x]')
                b.set(mid+2*face,74,v,'dark_oak_stairs[half=top,facing='+('east' if face<0 else 'west')+']')
                b.set(mid+face,73,v,'dark_oak_stairs[half=top,facing='+('east' if face<0 else 'west')+']')
                b.set(mid+face,70,v,'polished_andesite')
                b.set(mid+face,74,v-s,'stripped_dark_oak_log[axis=z]')


def _northwest_front77(b):
    """样1203，横墙北面三格前屋南沿与墙相接。前后檐各退一格，旧台阶不动。"""
    beam='dark_oak_log[axis=x]'
    plate='stripped_spruce_log[axis=x]'
    cols=(78,83,89,95)
    for s in (-1,1):
        z=573+s*3
        old=z+s
        face='north' if s<0 else 'south'
        inside='south' if s<0 else 'north'
        # 保留屋脊、瓦面和原抬梁，前后各露一格台沿，檐下缩进至柱心。
        b.fill(78,70,old,95,73,old,'air')
        b.fill(78,70,z,95,73,z,'air')
        b.fill(78,69,old,95,69,old,'stone_bricks')
        b.fill(84,69,old,88,69,old,'smooth_stone')
        b.fill(78,74,z,95,74,z,beam)
        b.fill(78,74,old,95,74,old,plate)
        b.fill(79,75,z,94,75,z,'spruce_planks')
        b.fill(84,73,z,88,73,z,'spruce_fence')
        b.fill(84,69,z,88,69,z,'smooth_stone')
        for x in cols:
            b.set(x,69,z,'polished_andesite')
            b.fill(x,70,z,x,73,z,'dark_oak_log')
            b.set(x,75,z,'dark_oak_log[axis=z]')
            b.set(x,74,old,'stripped_dark_oak_log[axis=z]')
            b.set(x,73,old,'dark_oak_stairs[half=top,facing='+inside+']')
            # 两山靠墙用实木封口，明间露出短替木。
            b.set(x,73,z-s,'dark_oak_log[axis=z]' if x in (78,95) else 'dark_oak_stairs[half=top,facing='+face+']')
        for l,r in ((79,82),(90,94)):
            b.fill(l,70,z,r,70,z,plate if s>0 else 'stone_bricks')
            b.fill(l,71,z,r,72,z,'white_stained_glass_pane')
            b.fill(l,73,z,r,73,z,'spruce_fence' if s>0 else plate)
            centre=(l+r)//2
            b.fill(centre,71,z,centre,72,z,'stripped_spruce_log')
            if s>0:
                b.fill(l,71,z-1,r,71,z-1,'spruce_slab[type=bottom]')
                for x in (l,r):
                    b.set(x,70,z-1,'dark_oak_stairs[half=top,facing=south]')
    # 东界回折留到后檐。西山小口与短墙共线，保留 X74 至 76 通道。
    b.fill(95,70,569,95,72,569,'white_terracotta')
    b.set(95,73,569,'deepslate_tiles')
    b.fill(73,69,577,77,75,577,'air')
    b.fill(73,74,578,77,74,578,'air')
    b.fill(73,74,575,77,74,575,'deepslate_tile_slab[type=top]')
    b.fill(73,74,577,77,74,577,'deepslate_tile_slab[type=top]')
    b.fill(73,74,576,77,74,576,'deepslate_tiles')
    b.fill(73,75,576,77,75,576,'deepslate_tile_slab')
    b.fill(73,73,576,77,73,576,'stripped_dark_oak_log[axis=x]')
    for x in (73,77):
        b.set(x,69,576,'polished_andesite')
        b.fill(x,70,576,x,72,576,'stripped_spruce_log')
    for x in (74,76):
        b.set(x,72,576,'spruce_stairs[half=top,facing='+('west' if x==74 else 'east')+']')


def _zao_fork79(b):
    """样1203西院直汊。两岸北六间就旧柱，水阶以外只顺干岸收口。坞及棚仍为拟位。"""
    # 西岸贴柱的窄带在直驳岸和廊下之间。北接原来水口，南止第六间。
    # 北水阶两条侧石及阶下五列完全留旧，不动泊岸。石料与铺法为转译。
    for lo,hi in ((2318,2326),(2334,2359)):
        b.fill(168,67,lo,168,67,hi,'stone_bricks')
        b.fill(168,68,lo,168,68,hi,'smooth_stone')
        b.fill(169,67,lo,169,67,hi,'stone_bricks')
        b.fill(167,68,max(2321,lo),167,68,hi,'stone_bricks')
    for z in (2321,2334,2340,2346,2353,2359):
        b.set(168,68,z,'polished_andesite')
    # 东廊北端外向朱框浅壁参张宝成复原画。沿旧下层槛窗收第一间，
    # 北面仍由七列石阶临汊，东面原来有阶的一间仍贯通。
    b.fill(191,70,2320,191,70,2324,'mangrove_planks')
    b.fill(191,71,2320,191,73,2324,'white_stained_glass')
    for z in (2320,2324):
        b.fill(191,71,z,191,73,z,'white_terracotta')
    # 两层柱线在北阶两角，原来下层柱础坐在木地板上，下面是草土。
    # 顺第一个开间的边石向下接一层，端础下不再露板头，内侧木地板不换。
    for x in (183,191):
        b.fill(x,68,2319,x,68,2325,'stone_bricks')
        for z in (2319,2325):
            b.set(x,69,z,'polished_andesite')
    # 坞棚东北卷角原穿入复廊北栏，退至棚柱 X182。两柱间横梁、楼栏与托木不动。
    b.fill(183,77,2318,183,78,2318,'air')
    b.fill(184,78,2318,184,79,2318,'air')
    b.set(184,78,2319,'air')
    # 复廊北山面原比端梁向南退一格。整片山面移到梁上，原处随相邻瓦坡续回。
    # 不在北栏上另立山墙，不降低廊口净高。
    for x in range(181,194):
        for y in range(83,90):
            end=b.get(x,y,2320)
            run=b.get(x,y,2321)
            if end:
                b.set(x,y,2319,end)
            if end!=run:
                b.set(x,y,2320,run or 'air')


def _grain_south80(b):
    """夹道南口。样043-2中两道来墙间，门座约三分之一宽。"""
    from timber import _Frame, _roof, _brackets
    # 两道墙心隔30格。样098-3及043-2均分三格，窄梢只作实隔，不作屋用。
    t=_Frame(b,2135,2536,'s')
    cols=[-5,-3,3,5]
    b.fill(2129,69,2532,2141,69,2540,'smooth_stone')
    b.fill(2133,69,2532,2137,69,2540,'polished_andesite')
    for x in range(-2,3):
        for z in range(-4,5):t.protect(x,z,69,72)
    for d in (-1,1):
        z=2536+3*d
        side='south' if d<0 else 'north'
        b.fill(2133,69,z+2*d,2137,69,z+2*d,'stone_brick_stairs[facing='+side+']')
        b.fill(2130,75,z,2140,75,z,'dark_oak_log[axis=x]')
        b.fill(2133,74,z,2137,74,z,'stripped_mangrove_log[axis=x]')
        b.fill(2134,74,z,2136,74,z,'stripped_dark_oak_log[axis=x]')
        for i in (-1,1):
            x=2135+4*i
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,73,z,'mangrove_planks')
            b.set(x,74,z,'dark_oak_log[axis=x]')
            b.set(x,70,z+d,'stone_brick_slab')
            b.set(x-i,69,z+2*d,'stone_brick_stairs[facing='+side+']')
            b.set(x-2*i,73,z,'dark_oak_stairs[half=top,facing='+('east' if i>0 else 'west')+']')
        for i in cols:
            x=2135+i
            b.set(x,70,z,'smooth_stone')
            b.fill(x,71,z,x,73,z,'stripped_mangrove_log')
            b.set(x,74,z,'dark_oak_planks')
        _brackets(t,cols,3*d,d,70,76,'garden',2)
    for d in (-1,1):
        x=2135+5*d
        b.fill(x,70,2534,x,74,2538,'stone_bricks')
        b.fill(x,71,2534,x,73,2538,'red_terracotta')
        b.fill(x-d,70,2534,x-d,74,2538,'stone_bricks')
        x=2135+3*d
        # 明间留足五格通行。启扇、抱框和阶侧压石为模型推拟。
        b.fill(x,70,2534,x,73,2538,'mangrove_planks')
        b.fill(x,71,2534,x,71,2538,'stripped_dark_oak_log[axis=z]')
        b.fill(x,74,2534,x,74,2538,'stripped_mangrove_log[axis=z]')
        b.set(x,70,2537,'polished_andesite')
        b.fill(x,71,2537,x,74,2537,'dark_oak_log')
    for i in cols:
        b.fill(2135+i,75,2533,2135+i,75,2539,'dark_oak_log[axis=z]')
    _roof(t,76,11,7,2,'xie','gray','garden',cols)


def _grain80(b):
    """东西楼明间走车，梢间接墙。门座与福园门沿原铺道收脚，过沟线不动。"""
    # 四个收墙处保留厚薄不同的来墙，紧贴端柱收进一格，槛墙下不再通作木墙脚。
    # 楼面与转梯不动。砖石勒脚、托枋和门内梁架细部均为推拟，未作砖券。
    for c,d in ((2126,-1),(2156,1)):
        outer=c+3*d
        inner=c-3*d
        for j in (-1,1):
            end=2144+11*j
            b.fill(c-2,70,end,c+2,70,end,'polished_andesite')
            b.fill(c-2,71,end,c+2,71,end,'stone_bricks')
            for y in (74,83):
                b.fill(c-2,y,end,c+2,y,end,'stripped_dark_oak_log[axis=x]')
            b.fill(c-2,76,end,c+2,76,end,'dark_oak_log[axis=x]')
            for x in (outer,inner):
                b.set(x,70,end,'smooth_stone')
                b.set(x,76,end,'dark_oak_planks')
            for x in (outer+2*d,outer-2*d):
                # 端头落在既有五格墙基上，叠涩收头不进楼梯平台。
                b.set(x,70,end+j,'polished_andesite')
                b.set(x,71,end+j,'stone_brick_stairs[facing='+('west' if x>outer else 'east')+']')
            for k in (4,11):
                z=2144+k*j
                x=inner-d
                b.set(x,69,z,'polished_andesite')
                b.set(x,70,z,'stone_brick_stairs[facing='+('east' if d>0 else 'west')+']')
            b.fill(inner-d,69,2144+5*j,inner-d,69,2144+10*j,'stone_brick_slab')
            # 梯间门洞两旁托木，保留五格中轴，外侧厚墙不穿窗。
            for x in (inner,outer):
                b.fill(x,76,2140,x,76,2148,'dark_oak_log[axis=z]')
            if j==d:
                b.set(c+2*d,73,2144+4*j,'dark_oak_stairs[half=top,facing='+('west' if d<0 else 'east')+']')
        # 门洞顶两道穿枋，避让折梯及其隔断。
        for x in (c-2,c+2):
            b.fill(x,75,2141,x,75,2147,'stripped_spruce_log[axis=z]')
    # 福园门北收细台，南向门屋。两端正中踏步在原位，中心高差不变。
    for d in (-1,1):
        x=1971+4*d
        b.set(x,69,2530,'stone_brick_stairs[facing=south]')
        b.set(x,69,2540,'polished_andesite')
        b.fill(x,70,2531,x,70,2533,'smooth_stone_slab')
        b.set(x,70,2534,'polished_andesite')
        # 靠墙一侧，两盏檐灯避开墙心移到内枋。灯只为游戏行走照明。
        b.set(x-d,75,2534,'dark_oak_log[axis=z]')
        b.set(x-d,74,2534,'dark_oak_planks')
        b.set(x-d,73,2534,'lantern[hanging=true]')
        b.set(x+d,69,2540,'smooth_stone_slab')
        b.fill(x,71,2536,x,74,2538,'red_terracotta')
        for z in (2535,2539):
            b.set(x+d,70,z,'smooth_stone')
            b.set(x-d,74,z,'dark_oak_stairs[half=top,facing='+('west' if d<0 else 'east')+']')

def _south_approach110(b):
    """样098-3福园门外收腰，两头展脚。夹道南口守样097-2的直口。
    沿干岸上旧桥肩，踏步、收边与用材推拟。两桥梁身和沟底不动。
    """
    for d in (-1, 1):
        z = 2559 + 4*d
        for side in (-1, 1):
            # 仅西跨把临水一排的翼石退入干地两排，端面与重算后的土面相平。
            tip = 1971 + 8*side
            for j in (1, 2):
                b.set(tip-side, 68, z+d*j, 'stone_bricks' if j == 1 else 'polished_andesite')
                b.set(tip, 68, z+d*j, 'smooth_stone')
            b.set(1971+6*side, 68, z+d, 'polished_andesite')
            # 北岸第414线在东北角折回，至X1981均为脚高69的平地，低一级在更东。
            toe = 1982 if d < 0 and side > 0 else tip+side
            b.set(toe, 68, z, 'andesite_slab')
            # 东跨只收护缘末端与侧向踏口。不展宽直口，保留下面的承石。
            b.set(2135+3*side, 69, z, 'smooth_stone_slab')
            b.set(2135+7*side, 68, z, 'andesite_slab')


def _north81_south(b):
    """《鱼跃鸢飞》右上，台上明间浅格、深梃与下部横档。只改南面。"""
    # 每侧一扇留在原面，一扇向内收。画中只见正面格线，开度为游览推拟。
    # 原嵌平门槛和中央三格通道不动，室内两扇不伸入北半部。
    for d in (-1,1):
        x=1976+3*d
        b.set(x,80,116,'oak_planks')
        b.set(x,81,116,'stripped_dark_oak_log[axis=x]')
        b.fill(x,82,116,x,83,116,'birch_fence')
        b.set(x,84,116,'stripped_spruce_log[axis=x]')
        j=1976+2*d
        # 转轴收成细木，不用整格暗柱吞掉格心。
        b.fill(j,80,114,j,84,114,'stripped_spruce_log')
        b.set(j,81,114,'stripped_dark_oak_log')
        b.set(j,80,116,'stripped_oak_log')
        b.set(j,81,116,'stripped_dark_oak_log')
        b.fill(j,82,116,j,83,116,'oak_fence')
        b.set(j,84,116,'stripped_spruce_log[axis=x]')
        b.set(j,80,115,'oak_planks')
        b.set(j,81,115,'stripped_dark_oak_log[axis=z]')
        b.fill(j,82,115,j,83,115,'birch_fence')
        b.set(j,84,115,'stripped_spruce_log[axis=z]')
    b.fill(1975,84,116,1977,84,116,'stripped_spruce_log[axis=x]')
    # 栏下出沿上浅下深，灰带厚于上缘。只换南面两皮的色材，不改踏面或栏线。
    b.fill(1952,79,122,2000,79,122,'polished_diorite_stairs[half=top,facing=north]')
    b.fill(1952,79,121,2000,79,121,'polished_diorite')
    b.fill(1952,78,121,2000,78,121,'polished_andesite')


def _wusheng82(b):
    """北门关帝庙。图31、样1203，按正殿西侧两浅格排架，仅西一小间表示土地庙花供。"""
    # 西墙在 X2757，瓦挑至 X2758。原小屋七格脊顶与正殿西檐等高而不相交。
    for x in range(2758,2767):
        for z in range(155,167):
            for y in range(70,79):
                if x==2758 and y==73:continue
                if b.get(x,y,z) not in (None,'air'):b.set(x,y,z,'air')
    b.fill(2759,79,161,2765,79,161,'air')

    # 西浅屋两格共脊。保留旧台南阶及 X2767 沿山墙进后的通路。
    # 两格各取四格面阔。北面取齐正殿座后缘，前柱在殿檐柱后七格。
    b.fill(2758,69,154,2766,69,161,'polished_andesite')
    b.fill(2759,69,155,2765,69,159,'spruce_planks')
    b.fill(2759,69,162,2765,69,166,'andesite')
    b.fill(2760,69,161,2764,69,166,'polished_andesite')
    b.fill(2759,69,160,2761,69,160,'dark_oak_log[axis=x]')
    for x in (2758,2766):
        b.fill(x,69,162,x,69,166,'air')
        b.fill(x,70,155,x,70,159,'stone_bricks')
        b.fill(x,71,155,x,74,159,'white_terracotta')
        b.fill(x,75,155,x,75,159,'dark_oak_log[axis=z]')
        b.fill(x,76,156,x,76,158,'white_terracotta')
    b.fill(2759,70,154,2765,70,154,'stone_bricks')
    b.fill(2759,71,154,2765,73,154,'white_terracotta')
    for z in (154,160):
        b.fill(2758,74,z,2766,74,z,'dark_oak_log[axis=x]')
        for x in (2758,2762,2766):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,73,z,'stripped_spruce_log')
            b.set(x,74,z+(-1 if z==154 else 1),'dark_oak_stairs[half=top,facing='+('south' if z==154 else 'north')+']')
    for x in (2758,2762,2766):
        b.fill(x,74,155,x,74,159,'dark_oak_log[axis=z]')
    b.fill(2762,70,155,2762,72,156,'stripped_spruce_log')
    b.fill(2762,73,155,2762,73,159,'stripped_dark_oak_log[axis=z]')
    # 只作后半隔，东格不设神位。门向、槛窗及小案推拟。
    b.fill(2759,73,160,2761,73,160,'stripped_spruce_log[axis=x]')
    for x in (2758,2762):
        b.fill(x,71,158,x,72,159,'spruce_planks')
        b.fill(x,71,158,x,71,159,'stripped_dark_oak_log[axis=z]')
    b.fill(2763,70,160,2765,70,160,'stone_bricks')
    b.fill(2763,71,160,2765,71,160,'stripped_spruce_log[axis=x]')
    b.fill(2763,72,160,2765,72,160,'white_stained_glass_pane')
    b.fill(2763,73,160,2765,73,160,'dark_oak_fence')
    b.fill(2763,71,161,2765,71,161,'dark_oak_slab[type=top]')
    b.fill(2764,72,160,2764,73,160,'stripped_dark_oak_log')
    b.fill(2759,70,155,2761,72,155,'red_terracotta')
    b.fill(2759,73,155,2761,73,155,'dark_oak_log[axis=x]')
    b.set(2759,70,156,'dark_oak_stairs[facing=west,half=top]')
    b.set(2760,70,156,'dark_oak_planks')
    b.set(2761,70,156,'dark_oak_stairs[facing=east,half=top]')
    # 乾隆八年令土地庙花瓶供纸金花。一瓶作识别，陶色为方块代材。
    b.set(2760,71,156,'terracotta')
    b.set(2760,72,156,'potted_dandelion')
    b.fill(2759,74,158,2761,74,158,'dark_oak_log[axis=x]')
    b.set(2760,73,158,'lantern[hanging=true]')
    # 西山贴红墙，东山与正殿之间出檐一格，瓦口下仍能行走。
    for dz in range(-4,5):
        h=75+(4-abs(dz))//2
        b.fill(2758,h,157+dz,2767,h,157+dz,'deepslate_tiles')
        if abs(dz)%2:
            b.fill(2758,h+1,157+dz,2767,h+1,157+dz,'deepslate_tile_slab')
        for x in (2758,2767):
            b.set(x,h,157+dz,'polished_deepslate')
    b.fill(2758,78,157,2767,78,157,'deepslate_tile_slab')

    # 正殿北面旧阶只通向紧贴实屏的假门。图90有南浅檐而无可辨的北凸台，按背屏收口。
    b.fill(2775,69,152,2781,69,152,'air')
    b.fill(2775,69,153,2781,70,153,'air')
    b.fill(2776,71,155,2780,71,155,'stone_bricks')
    b.fill(2776,72,155,2780,75,155,'white_terracotta')
    b.fill(2776,76,155,2780,76,155,'stripped_mangrove_log[axis=x]')
    # 明间扇沿两柱内侧收起，中央三格净通，案南通道不落扇。次间槛窗分层，共用南向浅廊。
    b.fill(2776,76,164,2780,76,164,'dark_oak_log[axis=x]')
    for x,face in ((2776,'east'),(2780,'west')):
        leaf='[half=bottom,open=true,facing='+face+']'
        for y in range(71,76):
            b.fill(x,y,163,x,y,164,('mangrove_trapdoor' if y in (71,73,74) else 'dark_oak_trapdoor')+leaf)
    for x in (2772,2784):
        b.fill(x-2,72,164,x+2,72,164,'stripped_mangrove_log[axis=x]')
        b.fill(x-2,72,165,x+2,72,165,'dark_oak_slab[type=top]')
        b.fill(x,73,164,x,76,164,'stripped_mangrove_log')
        for dx in (-2,-1,1,2):
            b.set(x+dx,75,164,'mangrove_fence')
            b.set(x+dx,76,164,'stripped_dark_oak_log[axis=x]')
    b.fill(2776,70,164,2780,70,164,'dark_oak_log[axis=x]')

def _rf83(b):
    """耕云堂北廊与两山。依样1203横廊及现有柱列收框，不把若帆之阁的隔扇移入堂内。"""
    # 北廊回转处，山栏与坐凳端栏各隔一格。顺台沿合口，仍保留 Z172、173 两路。
    for x in (2415,2439):
        b.set(x,88,170,'spruce_fence')

    # 两山的顺檐枋本应在同一标高。原上部在东山落了两遍，西山跨中断开。
    b.fill(2416,94,172,2416,94,184,'dark_oak_log[axis=z]')
    # 将三间北檐、前檐的四条梁线分别系向内柱。灯仍留在原木座下。
    for x in (2417,2423,2431,2437):
        for z in (172,183):
            b.fill(x,94,z,x,94,z+1,'dark_oak_log[axis=z]')
    for d in (-1,1):
        post=2427+d*10
        face='east' if d<0 else 'west'
        # 原山花下沿高至 Y96，山柱到 Y94 即断。垫入卧木，堂内两缝照旧上接短柱。
        b.fill(post,95,174,post,95,182,'spruce_log[axis=z]')
        for z in (174,182):
            b.set(2427+d*4,95,z,'stripped_dark_oak_log')
        # 横挑与内侧柱头相齐，退阶承托。挑头止于原屋滴水下，不另加落地柱。
        for z in (174,178,182):
            b.fill(post+2*d,94,z,post+4*d,94,z,'stripped_spruce_log[axis=x]')
            b.set(post+d,93,z,'stripped_dark_oak_log[axis=x]')
            b.set(post+2*d,93,z,'spruce_stairs[half=top,facing='+face+']')
            b.set(post+d,92,z,'dark_oak_stairs[half=top,facing='+face+']')
        # 北角回身处短挑。南角原有爬山廊瓦脊，留其原样。
        b.set(post+2*d,94,171,'stripped_spruce_log[axis=x]')
        b.set(post+2*d,93,171,'spruce_stairs[half=top,facing='+face+']')

        # 既有脊下短柱脚与下梁隔空一层。随两缝梁架补齐，檐下用短雀替形示分间。
        # 取大木作定例的构件类别作比，不能据此确定本堂有罩，故不立屏门或截断榻前。
        line=2427+d*4
        b.fill(line,94,175,line,94,181,'stripped_spruce_log[axis=z]')
        for side in (-1,1):
            z=178+side*3
            fine='north' if side<0 else 'south'
            b.set(line,92,z,'stripped_dark_oak_log[axis=z]')
            b.set(line,91,z,'spruce_stairs[half=top,facing='+fine+']')
            b.set(line,92,z-side,'spruce_stairs[half=top,facing='+fine+']')
            b.set(line,93,178+side*5,'dark_oak_stairs[half=top,facing='+('south' if side<0 else 'north')+']')


def _east_leaf84(b):
    """大东门。图91定两端收分，《大木作定例》供板扇及直梯做法比较。"""
    # 顶枋下，明间比两侧次间多一格。收扇同宽、同轴，只让当心两扇上抹贴枋。
    # 上下枢均在门框所在竖线上，不向净口添门簪或横槛。展扇方向为推定。
    for sign in (-1, 1):
        for offset in (4, 6, 12):
            z = 1486 + sign * offset
            top = 75 if offset == 4 else 74
            b.fill(5095,72,z,5095,top-1,z,'stripped_mangrove_log')
            if offset == 4:
                b.set(5092,74,z,'stripped_dark_oak_log')
                b.fill(5093,74,z,5094,74,z,'mangrove_planks')
                b.fill(5092,75,z,5095,75,z,'stripped_mangrove_log[axis=x]')
            b.set(5096,71,z,'polished_andesite_stairs[facing=west]')
            b.set(5096,top+1,z,'dark_oak_stairs[half=top,facing=west]')

    # 旧北梯有楼口栏，梯段向室内无护。贴踏板南侧加斜带，伸入楼口护木下。
    # 楼梯方位和扶手均推拟。保留两条实走梯线和上层转身宽度。
    for i in range(7):
        x, h = 5083+i, 71+i
        if i:
            b.set(x,h-1,1462,'dark_oak_stairs[half=top,facing=west]')
        b.set(x,h,1462,'stripped_dark_oak_log[axis=x]')
        if h+1 < 78:
            b.set(x,h+1,1462,'spruce_fence')
        if h+2 < 78:
            b.set(x,h+2,1462,'dark_oak_stairs[facing=east]')
    b.set(5083,71,1462,'polished_andesite')
    b.fill(5083,72,1462,5083,73,1462,'stripped_spruce_log')
    b.set(5083,74,1462,'dark_oak_slab')

    # 图91逐列取南北帮线距离。西首第一折至第三级，东首第二折及入窄腰处各迟收。
    # 不移桥头及栏帽，不伸入水面。新石脚仅在东岸原干地上闭合。
    for sign in (-1, 1):
        z = 1486 + 8*sign
        b.set(5144,70,z,'stone_brick_stairs[facing=east]')
        b.set(5144,71,z,'air')
        b.set(5145,71,z+sign,'polished_andesite')
        b.set(5145,72,z+sign,'polished_andesite_stairs[facing=east]')
        b.set(5182,71,z,'smooth_stone')
        b.set(5182,72,z,'air')
        b.set(5177,71,z-2*sign,'smooth_stone')
        b.set(5177,72,z-2*sign,'air')
        b.set(5176,71,z-2*sign,'smooth_stone')
        b.set(5176,72,z-2*sign,'air')
        for x,k in ((5181,9),(5175,7),(5176,7)):
            v = 1486 + k*sign
            b.fill(x,64,v,x,70,v,'stone_bricks')
            b.set(x,71,v,'polished_andesite')
            b.set(x,72,v,'andesite_wall')


def _east_sluice85(b):
    """图91内跨西帮展出约两格。以既有旱岸承石收脚，阶数、分缝和石材为推拟。"""
    for side, end in ((-1, 790), (1, 808)):
        face = 'south' if side < 0 else 'north'
        # 原西帮腰线在5097。两肩各续至5095，填实首蹬下相隔半格的上下两片石。
        b.set(5095,70,end,'polished_andesite')
        b.set(5095,71,end,'smooth_stone')
        for k in (1, 2, 3):
            z = end + side*k
            b.fill(5095,68,z,5095,71-k,z,'stone_bricks')
            b.set(5095,72-k,z,'polished_andesite_stairs[facing='+face+']')
        # 低帮在旧基内收脚。石面朝水保留半格压顶，顺坡回折。
        for k in (0, 1):
            z = end + side*k
            h = 69-k
            b.set(5094, h, z, 'polished_andesite')
            b.set(5094, h+1, z, 'smooth_stone_slab')
        b.set(5094, 68, end, 'stone_bricks')


def _ming_piers86(b):
    """明春门北五券临池面。按样986四条墩轴收束上檐，保留旧墩脚及行舟断面。"""
    # 铜版第一幅及遗址照见束柱顶端向外挑，接连贯横带。格内两道细柱合为一束。
    # 倒阶背靠旧柱，向东挑半级承住上方条石。下部让出原有水路。
    for z in (844,848,856,860):
        b.set(3406,69,z,'quartz_stairs[half=top,facing=west]')
    # 侧券两肩已经出至临池面。中券两侧只砌到 x3404，补末两列接缝。
    # 墩旁整石、次一层倒阶，衔接暗段原弧线。中间三格不动。
    for i,facing in ((-1,'north'),(1,'south')):
        b.fill(3405,69,852+3*i,3406,69,852+3*i,'polished_diorite')
        b.fill(3405,69,852+2*i,3406,69,852+2*i,'polished_diorite_stairs[half=top,facing='+facing+']')
    # 栏下横带以薄石连贯，两头接到原斜墙起坡。券心上方用倒阶接挑石，保留五处原券心。
    for z in range(838,867):
        if z in (838,842,846,852,858,862,866):
            b.set(3407,71,z,'smooth_sandstone_stairs[half=top,facing=west]')
        else:
            b.set(3407,71,z,'smooth_sandstone_slab[type=top]')


def _chunhe_bank87(b):
    """折岗外另见一纵框。样1704、1203均有四道横界，内园河道样示其在汊东。"""
    # 按三跨低屋概括。东向近夹地，西向留短窗，不把贴岸线解释成水门或码头。
    s,n=2144,2131
    west,east=2048,2054
    axes=(n,2135,2140,s)
    b.fill(west,69,n,east,69,s,'stone_bricks')
    b.fill(west+1,69,n+1,east-1,69,s-1,'spruce_planks')
    b.fill(east,69,2136,east,69,2139,'polished_andesite')
    b.fill(east+1,69,2136,east+1,69,2139,'stone_brick_stairs[facing=west]')
    for z in (n,s):
        b.fill(west,70,z,east,70,z,'polished_andesite')
        b.fill(west,71,z,east,72,z,'light_gray_terracotta')
        b.fill(west,73,z,east,73,z,'stripped_dark_oak_log[axis=x]')
    for x,side in ((west,'east'),(east,'west')):
        b.fill(x,73,n,x,73,s,'dark_oak_log[axis=z]')
        out=x+(-1 if x==west else 1)
        for z in range(n,s+1):
            if z in axes:
                b.set(x,70,z,'polished_andesite')
                b.fill(x,71,z,x,73,z,'stripped_spruce_log')
                b.set(out,73,z,'dark_oak_stairs[facing='+side+',half=top]')
            elif x==west:
                b.set(x,70,z,'stone_bricks')
                b.set(x,71,z,'light_gray_terracotta')
                b.set(x,72,z,'spruce_fence' if z in (2133,2137,2138,2142) else 'light_gray_terracotta')
            elif not 2136<=z<=2139:
                b.set(x,70,z,'spruce_planks')
                b.fill(x,71,z,x,72,z,'birch_fence')
    # 中分线仅取作一列承枋，不封成两个独立院落。明间可以横看两间山墙。
    for z in axes:
        b.fill(west,73,z,east,73,z,'stripped_dark_oak_log[axis=x]')
        b.set(2051,70,z,'polished_andesite')
        b.fill(2051,71,z,2051,73,z,'stripped_spruce_log')
    b.fill(2051,73,n,2051,73,s,'dark_oak_log[axis=z]')
    b.fill(west,74,n,east,74,s,'spruce_planks')
    b.fill(2053,74,n,2053,74,s,'stripped_spruce_log[axis=z]')
    for z in (2133,2142):b.set(2053,73,z,'lantern[hanging=true]')
    for x in range(west-1,east+2):
        rise=min(x-west+1,east+1-x)
        h=74+rise//2
        if h>74:b.fill(x,74,n,x,h-1,s,'spruce_planks')
        b.fill(x,h,n,x,h,s,'deepslate_tiles' if rise%2 else 'deepslate_tile_slab')
        if rise==4:
            b.fill(x,h,n,x,h,s,'polished_deepslate')
            b.fill(x,h+1,n,x,h+1,s,'polished_deepslate_slab')
        for z in (n,s):
            if h>74:b.fill(x,74,z,x,h-1,z,'stone_bricks')
            b.set(x,h,z,'polished_deepslate' if rise%2 or rise==4 else 'polished_deepslate_slab')
            if rise==4:b.set(x,h+1,z,'polished_deepslate')


def _zao_court_gate88(b):
    """图73两门同轴，南座向北出脚。图90签下不清，限于校正已有南腰门，不续画夹墙。"""
    # 北券 X136。旧腰门东柱 X137 与墙头 X139 之间漏出一格。改为同轴五格通道。
    for z in range(2530,2535):
        for x in range(130,143):
            for y in range(69,77):
                if b.get(x,y,z):
                    b.set(x,y,z,'air')
    # 墙根及前后口均平接旧院面。门座方向据图，石料、扇板与做法推拟。
    b.fill(130,68,2527,142,68,2534,'stone_bricks')
    b.fill(131,68,2527,141,68,2534,'polished_andesite')
    b.fill(134,68,2527,138,68,2534,'smooth_stone')
    for z in (2528,2532):
        b.fill(134,68,z,138,68,z,'andesite')
    for side in (-1,1):
        jamb=136+3*side
        wall=136+4*side
        end=136+5*side
        cap=136+6*side
        b.fill(cap,69,2532,cap,72,2532,'stone_bricks')
        b.set(cap,73,2532,'deepslate_tiles')
        b.fill(cap,73,2531,cap,73,2531,'deepslate_tile_slab')
        b.set(cap,73,2533,'deepslate_tile_slab')
        b.set(cap,74,2532,'deepslate_tile_slab')
        for x in (wall,end):
            b.fill(x,69,2528,x,69,2532,'polished_andesite')
            b.fill(x,70,2528,x,72,2532,'stone_bricks')
            b.fill(x,73,2528,x,73,2532,'smooth_stone')
            b.fill(x,74,2528,x,74,2532,'stone_bricks')
        # 门扇向夹地收起，不在中间另加槛或栅栏。
        b.fill(jamb,69,2528,jamb,69,2532,'polished_andesite')
        b.fill(jamb,70,2529,jamb,73,2531,'dark_oak_planks')
        b.fill(jamb,74,2528,jamb,74,2532,'stripped_spruce_log[axis=z]')
        for z in (2528,2532):
            b.fill(jamb,70,z,jamb,73,z,'stripped_dark_oak_log')
            b.set(jamb-side,73,z,'spruce_stairs[facing='+('west' if side<0 else 'east')+',half=top]')
        for z in (2527,2533):
            b.set(jamb,69,z,'smooth_stone_slab')
            b.set(wall,69,z,'polished_andesite')
            b.set(wall,70,z,'smooth_stone_slab')
            b.set(end,69,z,'smooth_stone_slab')
            b.set(jamb,74,z,'dark_oak_stairs[facing='+('south' if z<2530 else 'north')+',half=top]')
        b.set(wall,74,2527,'dark_oak_log[axis=z]')
        b.set(wall,73,2527,'lantern[hanging=true]')
    # 脊在墙北两格。墙帽止于山面，出檐下两灯仅供游戏照明。
    for z in range(2528,2533):
        b.fill(133,74,z,139,74,z,'stripped_dark_oak_log[axis=x]' if z in (2528,2532) else 'spruce_planks')
        b.fill(130,75,z,142,75,z,'deepslate_tiles')
        if 2529<=z<=2531:
            b.fill(130,76,z,142,76,z,'deepslate_tile_slab')
    for z,d in ((2527,'south'),(2533,'north')):
        b.fill(130,75,z,142,75,z,'deepslate_tile_stairs[facing='+d+']')
    b.fill(130,76,2530,142,76,2530,'polished_deepslate')
    b.fill(131,77,2530,141,77,2530,'polished_deepslate_slab')


def _wusheng89(b):
    """样1704叠图与样1203。祠东庑南端移到西庑南山一线，东院短墙接南排。"""
    from voxel import B
    from timber import _Frame, _roof
    # 撤东庑本身，保留夹墙、夹门、后来补的门枕和正殿台角。
    old=B()
    _wusheng53_row(old,2792,172,'w',(-6,-2,2,6),1)
    main=B()
    hall(main,2778,69,161,19,13,3,roof='xie',style='temple',base=2,h=9,interior=False)
    for p,m in old.blocks.items():
        x,y,z=p
        if b.get(*p)!=m:
            continue
        floor='stone_bricks' if x>=2796 else 'andesite'
        b.set(*p,main.blocks.get(p,floor if y==68 else 'air'))
    # 东西两翼下端齐，夹道门的原脚位在南跨内。图不记启扇，保留旧路作穿堂。
    t=_Frame(b,2792,177,'w')
    b.fill(2788,68,171,2795,68,184,'stone_bricks')
    b.fill(2788,69,171,2795,69,177,'polished_andesite')
    b.fill(2790,69,172,2794,69,176,'spruce_planks')
    b.fill(2789,69,172,2789,69,174,'dark_oak_log[axis=z]')
    b.fill(2787,68,171,2787,68,176,'stone_bricks')
    for z in range(171,177):
        b.set(2787,69,z,('stone_brick' if 172<=z<=174 else 'polished_andesite')+'_stairs[facing=east]')
    for z in (171,177,184):
        b.fill(2789,70,z,2795,70,z,'stone_bricks')
        b.fill(2790,71,z,2794,74,z,'white_terracotta')
        b.fill(2792,71,z,2792,74,z,'stripped_spruce_log')
        b.fill(2789,75,z,2795,75,z,'dark_oak_log[axis=x]')
        if z==184:
            b.fill(2789,69,z,2795,69,z,'stone_bricks')
        for x in (2789,2795):
            b.set(x,69,z,'polished_andesite')
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,74,z,'stripped_spruce_log')
        b.set(2788,74,z,'dark_oak_stairs[half=top,facing=east]')
    for x in (2789,2795):
        b.fill(x,75,171,x,75,184,'dark_oak_log[axis=z]')
        b.fill(x,74,172,x,74,176,'stripped_dark_oak_log[axis=z]')
        b.fill(x,74,178,x,74,183,'stripped_dark_oak_log[axis=z]')
    b.fill(2795,70,172,2795,70,176,'stone_bricks')
    b.fill(2795,71,172,2795,73,176,'white_terracotta')
    # 北间开口偏向正殿，在原有踏步上留三格，门边一窄槛。两山均不另开门。
    b.fill(2789,73,172,2789,73,174,'dark_oak_fence')
    b.fill(2789,70,175,2789,73,175,'stripped_dark_oak_log')
    b.fill(2790,70,175,2791,72,175,'spruce_planks')
    b.fill(2790,71,175,2791,71,175,'stripped_dark_oak_log[axis=x]')
    b.set(2789,70,176,'stone_bricks')
    b.set(2789,71,176,'stripped_spruce_log[axis=z]')
    b.set(2789,72,176,'white_stained_glass_pane')
    b.set(2789,73,176,'dark_oak_fence')
    b.set(2788,71,176,'dark_oak_slab[type=top]')
    for z in (174,180):
        b.fill(2790,74,z,2794,74,z,'dark_oak_log[axis=x]')
        b.set(2793,73,z,'lantern[hanging=true]')
    # 南间向夹门保持院地标高。后抱框只收在旧门两边，不重叠铺设门扇。
    b.fill(2788,68,179,2795,68,181,'polished_andesite')
    b.fill(2789,68,180,2795,68,180,'smooth_stone')
    b.fill(2789,69,183,2795,69,183,'smooth_stone_slab')
    b.fill(2795,69,183,2795,73,183,'stone_bricks')
    b.fill(2789,73,178,2789,73,183,'dark_oak_fence')
    for z in (178,183):
        b.set(2789,72,z,'dark_oak_stairs[half=top,facing='+('north' if z==178 else 'south')+']')
    _roof(t,76,14,7,1,'gable','gray','service',(-6,0,7))
    # 图31、图90南排东山向东接夹墙，明显在外墙以内。按轻线作一段矮墙。
    # X2836 是既有折向东跨院的通路，留净三格。墙高、压顶与过口位置均推拟。
    b.fill(2824,68,180,2839,68,180,'stone_bricks')
    for x in (*range(2824,2835),2838,2839):
        b.set(x,69,180,'stone_bricks')
        b.fill(x,70,180,x,71,180,'white_terracotta')
        b.set(x,72,180,'deepslate_tiles')
        if x not in (2824,2839):
            b.set(x,73,180,'deepslate_tile_slab')
    for x in (2834,2838):
        b.fill(x,69,180,x,72,180,'polished_andesite')
        b.set(x,73,180,'smooth_stone_slab')
    b.fill(2835,68,180,2837,68,180,'polished_andesite')
    # 折回东山墙下的台石。避免矮墙同原角柱仅以对角相接。
    b.fill(2824,70,179,2824,71,179,'white_terracotta')
    b.set(2824,72,179,'deepslate_tiles')


def _grain172(b):
    """东楼门至夹道南口。只收墙身折缝，门座、石路、桥沟不动。"""
    # 参照同墙北段 _grain66_masonry 在折行续前一排的脊，底下已有满瓦。
    for x,z in ((2123,2428),(2122,2472),(2121,2515)):
        b.set(x,79,z,'deepslate_brick_slab')
    # 西南折角，横墙挑檐压进纵墙的两格换回通长的整砖，墙外挑檐照旧。
    for x in (2119,2120):
        b.set(x,77,2534,'stone_bricks')
    # 东薄墙折点有两格墙身。回折的第二格也照直段续上勒脚。
    for x,z in ((2159,2168),(2158,2212),(2157,2255),(2156,2298),(2155,2341),
                (2154,2385),(2153,2428),(2152,2472),(2151,2515)):
        b.set(x,70,z,'polished_andesite')
    # 南口檐头叠写在横墙上，原两层下半瓦中间悬空半格。仅把脊下换回满瓦。
    for x in (2128,2142):
        b.set(x,76,2536,'deepslate_tiles')


def _grain90(b):
    """图86、88、90。东内墙先向东折，夹道绕过折角，北面的厚墙继续向东。"""
    # 沟北岸已有 Z2087。样1203近处相差约17像素，按楼宽36/43取14格。
    # 此处至 X2214，向东由 _long_walls66 接筑，夹沟与西渠在 _north_channel66 中处理。
    z=2073
    for x in range(2161,2215):
        b.fill(x,68,z-1,x,69,z+1,'stone_bricks')
        b.set(x,70,z,'polished_andesite')
        b.fill(x,71,z,x,75,z,'red_terracotta')
        b.set(x,76,z-1,'polished_deepslate_slab[type=top]')
        if x>2161:
            b.set(x,76,z+1,'polished_deepslate_slab[type=top]')
        b.set(x,76,z,'deepslate_tiles')
        b.set(x,77,z,'deepslate_tile_slab')
    # 短边的压檐翻入直角，保留南来的原瓦脊和柱脚。
    for j in (z-1,z):
        b.fill(2160,68,j,2160,69,j,'stone_bricks')
        b.set(2160,76,j,'polished_deepslate_slab[type=top]')
    # 夹墙有折向，地盘未画车辙。沿用两边各一格路肩、中间五格的门下走法。
    # 横路只接到本段末，留北墙原基，在转角作两格斜抹，不另立门额。
    for x in range(2138,2215):
        for j in range(2042,2049):
            if x+j<4182:
                continue
            edge=(j==2042 or x+j==4182 or x==2138 or (j==2048 and x>=2144))
            b.set(x,68,j,'stone_bricks' if edge else 'andesite')
    b.set(2144,68,2048,'andesite')
    b.set(2145,68,2049,'stone_bricks')
    b.set(2144,68,2049,'andesite')
    b.set(2144,68,2050,'stone_bricks')


def _zao_west_bank91(b):
    """样043-2、1196。闸北西肩由窄喉向西折，东侧原水阶与闸身不动。"""
    # 只在原来干的八列收岸。贴土的石带比转角压石低半格，不横跨水线。
    for x in range(317,323):
        for z in (2491,2492):
            b.fill(x,64,z,x,66,z,'stone_bricks')
            b.set(x,67,z,'smooth_stone' if z==2491 else 'polished_andesite')
            b.set(x,68,z,'cave_air')
    for x,z in ((316,2491),(315,2491),(316,2490),(315,2490)):
        b.fill(x,64,z,x,66,z,'stone_bricks')
        b.set(x,67,z,'smooth_stone_slab')
        b.set(x,68,z,'cave_air')
    # 两道短肩以旧岸标高为准。墙脚干路转落一格，收在西帮内侧。
    for x in range(317,323):
        b.fill(x,64,2493,x,67,2493,'stone_bricks')
        b.set(x,68,2493,'polished_andesite_stairs[facing=south]' if 318<=x<=320 else 'polished_andesite')
        b.fill(x,64,2494,x,67,2494,'stone_bricks')
        b.set(x,68,2494,'smooth_stone')
    for x,z in ((322,2492),(321,2492)):
        b.set(x,68,z,'smooth_stone_slab')


def _zao_court_divides125(b):
    """藻园两池之间及东池南院。样1704、043-2、1196、1203。只接院内短垣。"""
    # 下碱随原南房一带的墙脚。挨木檐处由原檐收顶，不换柱础。
    def panel(x,z,h=73,cap=True):
        b.set(x,69,z,'stone_bricks')
        b.fill(x,70,z,x,h-1,z,'white_terracotta')
        b.set(x,h,z,'deepslate_tiles')
        if cap:
            b.set(x,h+1,z,'deepslate_tile_slab')

    # 河图上的深色短段未题名。按旧石路在隔墙留通口，瓦披、抱框为推拟。
    def opening(x,a,d):
        for z in (a,d):
            b.set(x,69,z,'polished_andesite')
            b.fill(x,70,z,x,73,z,'stripped_dark_oak_log')
            b.fill(x-1,74,z,x+1,74,z,'dark_oak_log[axis=x]')
        b.fill(x,74,a,x,74,d,'dark_oak_log[axis=z]')
        b.fill(x,75,a-1,x,75,d+1,'deepslate_tiles')
        b.fill(x,76,a-1,x,76,d+1,'deepslate_tile_slab')
        for s,face in ((-1,'east'),(1,'west')):
            b.fill(x+s,75,a-1,x+s,75,d+1,'deepslate_tile_stairs[facing='+face+']')
            for z in (a,d):
                b.set(x+s,73,z,'dark_oak_stairs[half=top,facing='+face+']')
                b.set(x+s,75,z,'deepslate_tiles')

    # 西隔墙从横廊柱背下至岗脚。末端退到 Z2458 让开坡路，不穿山接外垣。
    b.fill(192,70,2422,192,73,2422,'white_terracotta')
    for z in range(2423,2459):
        if z<2445 or z>2451:
            panel(192,z,74-(z>=2455)-(z>=2458))
    for z in (2430,2438):
        b.fill(192,71,z-1,192,72,z+1,'dark_oak_fence')
        b.fill(192,70,z-1,192,70,z+1,'polished_andesite')
    opening(192,2445,2451)
    for x,z,v in ((191,2457,'andesite_slab'),(193,2458,'cobblestone_slab')):
        b.set(x,69,z,v)

    # 七间南房西墙已有南段。接到北列西山，兼让出沿屋转入的那一股通行。
    for z in range(2441,2459):
        if z<2445 or z>2455:
            panel(234,z)
    for x in range(235,240):
        panel(x,2441,cap=x!=239)
    opening(234,2445,2455)
    # 怀新馆东山与院界间保留侧行，两端夹柱托短枋，不凿外墙。
    for x in (294,297):
        b.set(x,69,2443,'stone_bricks')
        b.fill(x,70,2443,x,72,2443,'stripped_dark_oak_log')
    b.fill(294,73,2443,297,73,2443,'dark_oak_log[axis=x]')
    b.fill(294,74,2443,297,74,2443,'deepslate_tiles')
    b.fill(295,75,2443,297,75,2443,'deepslate_tile_slab')


def _zao_south_row91(b):
    """样1704与1203。进水闸内西北院南列七格，背齐墙线，东留宽隙。"""
    from voxel import B
    # 与既有生成式逐格相认，不清空整片院子。保留原竹、旧地、两厢及西路。
    old=B()
    hall(old,267,69,2457,47,9,7,style='service',base=1,h=6,facing='n',overhang=2)
    if any(b.get(*p)!=v for p,v in old.blocks.items()):
        raise ValueError('藻园闸西北院旧南房有异，请复核套接范围')
    for p in old.blocks:
        b.blocks.pop(p)
    # 院宽62，图上房列占46/65与43/58，取44格轴距。前脸向院。
    # 留住原横向走法，改由室内后通道过两山。临外墙不再照搬通用后阶。
    row=B()
    hall(row,264,69,2463,45,9,7,style='service',base=1,h=6,facing='n',overhang=2,interior=False)
    for (x,y,z),v in row.blocks.items():
        if (z>2467 and y<75) or (x,z)==(241,2458):
            continue
        b.set(x,y,z,v)
    axes=(242,248,254,260,268,274,280,286)
    for x in range(242,287):
        # 南面墙带不设门。压顶在两山下方收住，以通长木枋承檐。
        b.set(x,70,2467,'stone_bricks')
        b.fill(x,71,2467,x,73,2467,'white_terracotta')
        b.set(x,74,2467,'dark_oak_log[axis=x]')
        b.blocks.pop((x,73,2468),None)
        for z in (2460,2461,2462,2463,2464,2465,2466):
            b.set(x,69,z,'polished_andesite' if z in (2460,2465) else 'stone_bricks')
    for x in axes:
        b.set(x,70,2467,'andesite')
        b.fill(x,71,2467,x,73,2467,'stripped_spruce_log')
        b.fill(x,74,2459,x,74,2467,'dark_oak_log[axis=z]')
        b.set(x,73,2459,'stripped_spruce_log')
        if x not in (242,286):
            b.fill(x,73,2461,x,73,2464,'spruce_slab[type=top]')
    for x in (242,286):
        s=-1 if x==242 else 1
        for z in (2462,2466):
            b.set(x,70,z,'andesite')
            b.fill(x,71,z,x,73,z,'stripped_spruce_log')
        b.fill(x,70,2463,x,72,2465,'air')
        b.fill(x,73,2463,x,73,2465,'dark_oak_log[axis=z]')
        b.fill(x+s,69,2463,x+s,69,2465,'polished_andesite')
        b.fill(x+2*s,69,2463,x+2*s,69,2465,'stone_brick_stairs[facing='+('east' if s<0 else 'west')+']')
    for x in (251,277):
        b.fill(x-1,70,2459,x+1,72,2459,'air')
        b.fill(x-1,69,2457,x+1,69,2457,'stone_brick_stairs[facing=south]')
        for j in (x-2,x+2):
            b.fill(j,70,2459,j,72,2459,'spruce_planks')
    # 沿用本区的窗色与灯，隔断、窗棂、侧出都是游览表达，图上没有值役或陈设题记。
    for x in (245,257,271,283):
        b.fill(x-2,72,2459,x+2,72,2459,'white_stained_glass_pane')
        b.fill(x,71,2459,x,72,2459,'spruce_planks')
        b.fill(x-2,70,2459,x+2,70,2459,'polished_andesite')
    for x in (248,260,268,280):
        b.fill(x,70,2460,x,70,2461,'spruce_planks')
        b.fill(x,71,2460,x,72,2461,'spruce_fence')
    for x in (248,260,268,280):
        b.set(x,73,2465,'lantern[hanging=true]')
    for x in (254,274):
        b.set(x,73,2458,'lantern[hanging=true]')


def _rui_west_shore92(b):
    """蕊珠宫北一空。样1196、1203的西来水收口。只接干岸，不占水格。"""
    # 上游两岸各到原有水唇，东端顺岸抬半级。坡脚与步面材料均为表达。
    # 西岸水面在 Y65，北从 Z381 起，南到 Z396 止。Y64 的基础也标出干岸边界。
    for edge,sign,face in ((380,-1,'north'),(397,1,'south')):
        for x in range(3390,3399):
            b.fill(x,64,edge,x,65,edge,'stone_bricks')
            b.set(x,66,edge,'smooth_stone' if x%4 else 'polished_andesite')
            b.fill(x,67,edge,x,68,edge,'cave_air')
            if x>=3397:
                b.set(x,67,edge,'stone_brick_stairs[facing=east]' if x==3397 else 'polished_andesite')
        # 北侧二格缓地再升，南侧就旧坡顶切下突坎，往南接 Z401 旧石坪。
        for i in (1,2,3):
            z=edge+sign*i
            for x in range(3390,3395):
                b.fill(x,64,z,x,66,z,'stone_bricks')
                b.fill(x,67,z,x,68,z,'cave_air')
                if i==(3 if sign<0 else 1):
                    b.set(x,67,z,'stone_brick_stairs[facing='+face+']')
                elif sign>0:
                    b.set(x,67,z,'polished_andesite')
                else:
                    b.set(x,66,z,'andesite')
        # 高岸与低肩的转角，以半级石缘收住侧土。旧翼北端与岸隔水，不能照南侧填平。
        for x in range(3395,3399):
            z=edge+sign
            b.fill(x,64,z,x,66,z,'stone_bricks')
            b.set(x,67,z,'andesite' if x>3395 else 'polished_andesite')
            b.set(x,68,z,'cave_air')
        b.fill(3399,64,edge,3399,66,edge,'stone_bricks')
        b.set(3399,67,edge,'polished_andesite')
        b.set(3399,68,edge,'stone_brick_stairs[facing=east]' if sign<0 else 'cave_air')
    # 沿实际干岸南北错开一格，南岸回头四格依翼石，北岸三格依墙止。
    for x,start,end in ((3399,393,396),(3400,380,383)):
        for z in range(start,end+1):
            b.fill(x,64,z,x,65,z,'stone_bricks')
            b.set(x,66,z,'polished_andesite')
            b.set(x,67,z,'stone_bricks')
            b.set(x,68,z,'stone_brick_stairs[facing=north]' if z==396 else 'smooth_stone')
    b.fill(3390,64,376,3394,66,376,'stone_bricks')
    b.fill(3390,67,376,3394,67,376,'polished_andesite')
    b.fill(3390,68,376,3394,68,376,'cave_air')


def _rui_footway92(b):
    """样1704与样1203在宫墙北、引水南画曲折地界。仅起东梢，留贴墙三间前的窄隙。"""
    # 界线与河沿分开。高程和质地不详，只作低缓的土脚，西面融入旧林地。
    # 以几段不等宽的横断面表现折入与回伸，不复原成通长挡墙。
    for z,left,right in (
            (414,3384,3385),(415,3383,3386),(416,3382,3387),(417,3381,3387),
            (418,3380,3387),(419,3381,3386),(420,3380,3386),(421,3380,3387),
            (422,3379,3388),(423,3380,3389),(424,3381,3389),(425,3382,3390),
            (426,3382,3390),(427,3381,3390),(428,3381,3389),(429,3382,3388),
            (430,3383,3387),(431,3384,3387),(432,3384,3386),(433,3384,3385)):
        for x in range(left,right+1):
            h=70 if left+2<=x<=right-2 and (415<=z<=418 or 423<=z<=430) else 69
            if h==70:
                b.set(x,69,z,'dirt')
            b.set(x,h,z,'grass_block')
        if z in (416,422,426,429,431):
            b.set(right,69,z,'andesite' if z%2 else 'mossy_cobblestone')
            b.set(right+1,69,z,'mossy_cobblestone_slab' if z%2 else 'stone_slab')
        if z in (414,419,421,425,428,432):
            b.set(left,70,z,'fern')
    # 坡顶向南接明间，檐下就柱脚换铺，仍与门外旧地坪同高。开门方向沿用旧稿。
    for z in range(405,473):
        if 446<=z<=468:
            b.set(3392,68,z,'andesite')
            b.set(3393,68,z,'smooth_stone' if z in (447,454,460,467) else 'polished_andesite')
        else:
            for x in (3392,3393):
                b.set(x,68,z,'andesite' if (x+z*z+2*z)%13==0 or z in (405,445,469,472) else 'coarse_dirt')
    b.fill(3391,68,456,3393,68,458,'stone_bricks')
    b.fill(3391,68,457,3393,68,457,'smooth_stone')


def _east_lion_seats93(b):
    """大东门外两狮。旧址照与迁置后正、侧照同见上座退入，下座前脸三凹。"""
    # 保持狮身、上座、后沿、爪下物和通高。下座只向门外出一格，仍落在原铺石内。
    # 正脸两端的倒阶向中间留脚，明暗交替。横排三块都朝西会在外口下部连成一槽。
    for z in (1472,1500):
        b.fill(5110,68,z-2,5110,68,z+2,'smooth_stone')
        b.fill(5109,69,z-2,5110,69,z+2,'smooth_stone')
        b.set(5110,69,z,'smooth_stone_slab[type=top]')
        for sign in (-1,1):
            inward='north' if sign>0 else 'south'
            b.set(5110,69,z+sign,'polished_andesite_stairs[half=top,facing='+inward+']')
            side=z+2*sign
            # 侧面两端落脚。中部退入半格，长边较正面多一格，前后转角有实足。
            b.set(5106,69,side,'polished_andesite_stairs[half=top,facing=east]')
            b.fill(5107,69,side,5108,69,side,'smooth_stone_slab[type=top]')
            b.set(5109,69,side,'polished_andesite_stairs[half=top,facing=west]')
            # 上座两侧角竖边仍在，正面在垂尖两侧局部剔进。
            b.set(5109,70,z+sign,'polished_andesite_stairs[half=top,facing='+('south' if sign>0 else 'north')+']')


def _east_room_returns93(b):
    """图71、图91。两短屋背后横墙与沿河纵线相接。就墙脚转折，不跨引河。"""
    # 小门及旧门帮石不挪。补齐横墙下的断带，外侧压一列散水，近岸先收口。
    # 北边保留老路与树脚，南边较深，顺原门前多收三格。只作贴地折回，不延筑高墙。
    for z,side,bend,first,depth in ((1443,-1,5106,5107,2),(1529,1,5104,5108,4)):
        for x in range(bend+1,5128):
            b.set(x,68,z,'polished_andesite')
            if x<=5120:
                b.set(x,68,z+side,'smooth_stone' if x in (first,5120) else 'stone_bricks')
        if side>0:
            for d in range(depth+1,8):
                b.set(bend,68,z+d,'polished_andesite' if d<7 else 'andesite')
            for x in range(5094,5097):
                b.set(x,68,z+6,'stone_bricks')
                b.set(x,68,z+7,'andesite')


def _ruofan_north163(b):
    """样032-2-1北立面，画左为东。借早式补下檐，不动晚图的楼间折廊。"""
    # 安止楼北廊。西间的山石先成，后来只铺了木地板，石尖仍穿入栏内。
    # 仅处理柱轴以内、板面以上的叠石。柱外山脚和楼上西抱厦都在范围外。
    for x in range(2337,2343):
        for z in range(203,208):
            for y in range(71,75):
                if b.get(x,y,z) in ruofan.ROCKS:
                    b.set(x,y,z,'air')
        b.set(x,71,203,'spruce_slab')
    # 安止东间是透栏，西间一条低板。两跨挂落分别止于中柱。
    for x in (2338,2341,2345,2348):
        b.set(x,75,203,'spruce_slab[type=top]')
    # 若帆之阁下檐坐凳。正中低板两头各留两格，通向旧台明。
    # 开口不作上下楼的楼梯。最东两柱之间仍让出原侧路。
    for left,right in ((2358,2359),(2361,2365),(2367,2373),(2375,2379)):
        for x in range(left,right+1):
            b.set(x,71,213,'air' if 2369<=x<=2371 else 'spruce_slab')
            if left<x<right:
                b.set(x,75,213,'dark_oak_slab[type=top]')
    # 西北角小跨和各间两端的短托在老枋下收住。
    for x in (2358,2361,2367,2375):
        b.set(x,75,213,'dark_oak_stairs[half=top,facing=west]')
    for x in (2359,2365,2373,2379):
        b.set(x,75,213,'dark_oak_stairs[half=top,facing=east]')
    # 碧澜亭北折廊西侧，保留柱线外山脚，仅退净压在木地板上的三格。
    for y,z in ((71,227),(72,227),(71,228)):
        if b.get(2336,y,z) in ('mossy_cobblestone','grass_block','gray_terracotta'):
            b.set(2336,y,z,'air')

def _rf94(b):
    """样032-2-1 北立面及二层图，样032-1 核对接跨。仅及两座楼上的北面。"""
    # 安止楼下有北廊，楼上两间直至北窗。撤掉从下层进深复制来的第二排窗和断续窗楣。
    # 西抱厦、两山立柱及两开间的中缝仍按原位。北面每间三扇，内侧不再隔出廊道。
    for x in (2340,2341,2342,2344,2345,2349):
        b.fill(x,78,206,x,81,206,'air')
    for x in (2337,2344):
        b.fill(x,82,206,x+5,82,206,'air')
    # 贴柱立槛窗的上下分格。跨空四扇在原图中较矮，无此横分，不混作六扇。
    for z,panels in ((203,(2338,2340,2342,2344,2346,2348)),(213,(2359,2361,2363,2365))):
        for x in panels:
            b.set(x,80,z,'spruce_trapdoor[half=bottom,facing=south]')
    # 西端接安止楼的过梁上少两格，按东端同高收头。两楼交界处不添落地柱。
    b.fill(2350,82,213,2350,82,215,'spruce_log[axis=z]')
    # 早样主阁北面柱头有出挑，安止楼无。循原挑头接至瓦下，角部让开跨廊和梯口。
    # 只取层次和所在柱线，不定踩数，天然木色。两端的短托向柱心归并。
    for x in (2357,2360,2366,2374,2380,2383):
        b.fill(x,84,212,x,84,213,'stripped_spruce_log[axis=z]')
        for dx,face in ((-1,'east'),(1,'west')):
            if 2357<=x+dx<=2383:
                b.set(x+dx,84,212,'dark_oak_stairs[half=top,facing='+face+']')


def _east95(b):
    """湛虚翠轩。按四面不糊纸的窗棂、过桥折西和临水前阶，校正轩内外通行。"""
    # 西北接廊的清空带误及北窗下半截。对照东北次间的原柱、窗框和窗下槛逐格补回。
    # 明间仍开 X2516 至 2520，旧折廊在 Z213、214 两格间通行。
    for x in range(2507,2516):
        for y in range(71,75):
            b.set(x,y,215,b.get(5036-x,y,215))

    # 四面施通透木棂。两山原有两格净宽的小间被双边框填死，保留两旁的绿柱。
    # 用连栅示透空，并不据诗句确定格心花纹。明间门与两山中门不加栅。
    for z in (215,225):
        for x in (2509,2510,2511,2512,2524,2525,2526,2527):
            b.fill(x,72,z,x,75,z,'mangrove_fence')
    for x in (2507,2529):
        for z in (216,217,223,224):
            b.fill(x,72,z,x,75,z,'mangrove_fence')

    # 原配景花案和坐具占住两山门中线。案移北窗下，坐具退至南窗内，二者之间留通路。
    for d in (-1,1):
        i=2518+6*d
        b.fill(i,71,218,i,71,222,'air')
        b.set(i,72,220,'air')
        b.fill(i+2*d,71,218,i+2*d,71,222,'air')
        j=i+d
        b.fill(j-1,71,217,j+1,71,217,'dark_oak_slab[type=top]')
        for k,face in ((-1,'west'),(1,'east')):
            b.set(j+k,71,217,'dark_oak_stairs[facing='+face+',half=top]')
        b.set(j,72,217,'potted_azure_bluet')
        b.fill(j-1,71,223,j+1,71,223,'spruce_stairs[facing=south]')

        # 两盏梁下灯仅用作夜游照明，离开门轴，不据此定旧日陈设。
        b.set(j,76,218,'lantern[hanging=true]')

    # 旧水阶最上方留了一排整石，末步过高。顺五排既有梯面裁台边，水中一级不动。
    b.fill(2515,70,229,2521,70,229,'stone_brick_stairs[facing=north]')


def _zao_south96(b):
    """藻园直汊东列南折。样1704、1203均画短连屋三格，东接较阔的三格。"""
    from voxel import B
    # 旧模套五间，校作三间。限于原房架，旧台基、床脚、南阶和水面一律不挖。
    # 保留原水下墩列，门槛下用通长枕承接三间上架，不从墩的数量推定面阔。
    old,new=B(),B()
    for house,count in ((old,5),(new,3)):
        hall(house,220,69,2417,27,11,count,style='garden',base=1,h=7,roof='juan_xie',overhang=2)
    for p in sorted(old.blocks.keys() | new.blocks.keys()):
        x,y,z=p
        if y>=70 and old.get(*p)!=new.get(*p) and b.get(*p)==old.get(*p):
            b.set(x,y,z,new.get(*p) or 'air')
    post='stripped_mangrove_log'
    beam='dark_oak_log[axis=x]'
    rail='stripped_mangrove_log[axis=x]'
    for z in (2412,2420,2422):
        b.fill(207,69,z,233,69,z,'stripped_dark_oak_log[axis=x]')
    # 两山原为窗墙，短廊两头止在实墙上。留西端 Z2415、2418 原柱和门侧落柱。
    # 道向取图中平接，穿山口净宽、门框与廊内坐槛为推拟。
    for x in (192,207):
        for z in (2415,2418):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,73,z,post)
        b.fill(x,70,2416,x,73,2417,'air')
        b.fill(x,74,2415,x,74,2418,'stripped_dark_oak_log[axis=z]')
        b.fill(x,69,2416,x,69,2417,'polished_andesite')
    # 原西窗下的一桌二凳让至北窗，两端仍可由室内绕行。
    for y in (70,71):
        b.set(209,y,2414,b.get(209,y,2417) or 'air')
    b.fill(209,70,2416,209,71,2418,'air')
    b.set(208,70,2414,'spruce_stairs[facing=west]')
    b.set(210,70,2414,'spruce_stairs[facing=east]')
    b.fill(202,70,2419,205,70,2419,'mangrove_fence')
    b.fill(193,70,2419,194,70,2419,'mangrove_fence')
    b.fill(196,70,2415,200,70,2415,'mangrove_fence')
    b.fill(202,70,2418,205,70,2418,'spruce_slab')
    # 贴岸的短廊北口与南庭各出一侧阶。廊中保留 Z2416、2417，不接二层。
    b.fill(202,69,2415,204,69,2415,'stone_brick_stairs[facing=south]')
    b.fill(197,69,2419,199,69,2419,'stone_brick_stairs[facing=north]')
    for x in (195,201):
        b.fill(x,69,2416,x,69,2418,'stripped_spruce_log[axis=z]')
    # 东屋檐下取朱色坐槛，明间正对池湾。北阶原落在岸弯，最东一级下方悬水。
    # 沿既有干岸向西让，原来尽端改作临池栏，侧出看水。留一格沿檐通路。
    b.fill(218,69,2410,222,69,2410,'stripped_dark_oak_log[axis=x]')
    b.fill(218,70,2410,222,70,2410,'mangrove_fence')
    for x in (218,222):b.set(x,70,2410,'stripped_mangrove_log')
    b.fill(211,69,2411,213,69,2411,'stone_brick_stairs[facing=south]')
    for x in (207,215,225,233):
        b.set(x,70,2411,'stripped_mangrove_log')
        b.set(x,71,2411,'dark_oak_slab')
    for a,u in ((208,210),(214,214),(216,217),(223,224),(226,232)):
        b.fill(a,70,2411,u,70,2411,'mangrove_fence')
    for a,u in ((208,214),(226,232)):
        b.fill(a,70,2422,u,70,2422,'mangrove_fence')
        b.fill(a,70,2421,u,70,2421,'spruce_slab')
        b.fill(a,74,2422,u,74,2422,rail)
        # 次间下裙与上框，明间不设虚拟店号或额。
        for z in (2412,2420):
            b.fill(a,71,z,u,71,z,'mangrove_planks')
            b.fill(a,72,z,u,73,z,'mangrove_fence')
            for x in (a,a+3,u):
                b.fill(x,71,z,x,73,z,post)
            b.fill(a,74,z,u,74,z,rail)
    for x in (216,224):
        for z in (2412,2420):
            b.fill(x,70,z,x,73,z,post)
    # 北次间开口与岸阶对正。循干岸西折，在短廊北阶处回接。
    b.fill(211,70,2412,213,73,2412,'air')
    for x in (210,214):
        b.set(x,70,2412,'polished_andesite')
        b.fill(x,71,2412,x,73,2412,post)
    b.fill(211,74,2412,213,74,2412,beam)
    # 西北折屋正对复廊的一跨。廊板比岸路高一格，东西各半步收放，留四格干路。
    b.fill(193,69,2390,193,69,2392,'stone_brick_stairs[facing=west]')
    for z in (2390,2392):
        b.fill(194,68,z,197,68,z,'polished_andesite')
    # 两边台外只包现有干地。汊口水线、台底水格与石墩均不改。
    for z,a,u in ((2396,204,218),(2397,202,206),(2397,210,212),
                  (2410,207,221),(2410,223,230)):
        for x in range(a,u+1):
            b.set(x,66,z,'stone_bricks')
            b.set(x,67,z,'andesite' if (x+z)%3 else 'tuff')
    b.fill(210,68,2397,212,68,2397,'polished_andesite')
    b.fill(211,68,2411,213,68,2411,'polished_andesite')


def _zao_shore112(b):
    """样1203西直汊南端与东池南列分治。石阶、托口及屋下通水为模型处理。"""
    # 西列末段原在北端落阶，南端柱间五格与横列前地也差一层。
    # 反向照北端旧阶收脚，向东只续到横岸，不跨汊，不移折栈。
    b.fill(161,68,2403,167,68,2403,'stone_bricks')
    b.fill(162,69,2403,166,69,2403,'stone_brick_stairs[facing=north]')
    b.fill(162,68,2404,168,68,2404,'andesite')
    b.fill(163,68,2405,168,68,2405,'stone_bricks')
    b.fill(168,68,2406,182,68,2406,'smooth_stone')
    b.fill(170,66,2406,181,66,2406,'polished_andesite')
    # 东池南岸。西处紧贴旧墩，包好土鼻，外挑一格只承坐槛。
    # 东处借 X232 原端墩及两侧托口承檐，撤去墩旁一格自动补土。
    # 原有檐板、步线及水下墩不改。池内局部相通，不向南池开口。
    # 旧包岸止在 Y67，坐槛下的土顶外露。顺已有石带压口，
    # 在近墩两侧转过檐角。Z2409 低草坡不向池中加宽。
    b.fill(218,68,2410,221,68,2410,'andesite')
    for x,z in ((222,2411),(230,2411),(232,2411),(233,2412),(234,2412)):
        b.set(x,66,z,'stone_bricks')
        b.set(x,67,z,'andesite')
        b.set(x,68,z,'polished_andesite')
    b.set(222,68,2410,'dark_oak_stairs[facing=south,half=top]')
    b.water(231,2411,231,2411)
    b.set(231,68,2411,'polished_andesite_stairs[facing=east,half=top]')
    b.set(233,68,2411,'polished_andesite_stairs[facing=west,half=top]')


def _zao_north_return123(b):
    """藻园直汊西岸。样043-2、1196的北横界，参样1704、1203及卷首图。
    旧西墙压顶止于123，北屋前檐两侧按单线收至坞西廊柱。折角、瓦色和踏步推拟。
    """
    west = ([(124,2310),(125,2310),(125,2311)]
            + [(x,2312) for x in range(125,134)])
    east = ([(x,2312) for x in range(157,168)]
            + [(167,z) for z in range(2313,2321)])
    # 两山保留端柱、檐下台明。东头沿岸石内缘回南，不入水，不接对岸。
    for x,z in west + east:
        if x not in (133,157):
            b.set(x,69,z,'stone_bricks')
        b.fill(x,70,z,x,73,z,'white_terracotta')
        b.set(x,74,z,'deepslate_tiles')
        b.set(x,75,z,'deepslate_tile_slab')
    # 横廊东口砖沿原为整级，照西列旧阶落半步，廊柱和院中南北直路不动。
    b.fill(144,69,2320,144,69,2322,'stone_brick_stairs[facing=west]')


def _north97(b):
    """大北门台上两端的回廊、西值房耳房和台下南面。保留三路通行与原台阶。"""
    # 样098-3 的两道横线过山面至外框。样045-1 两头有窄带。
    # 与原柱网交圈，端面按 3、8、3 分段。柱形和短托比照原南廊。
    for d in (-1, 1):
        x = 1976 + 23*d
        for z in (108, 116):
            b.set(x,80,z,'polished_diorite')
            b.fill(x,81,z,x,84,z,'stripped_oak_log')
            b.set(x,85,z,'dark_prismarine')
            b.fill(x-d,86,z,x-3*d,86,z,'dark_oak_log[axis=x]')
            b.fill(x-d,85,z,x-3*d,85,z,'warped_planks')
            for dx,face in ((1,'east' if d>0 else 'west'), (3,'west' if d>0 else 'east')):
                b.set(x-dx*d,84,z,'dark_oak_stairs[half=top,facing='+face+']')
            for j,face in ((1,'north'),(-1,'south')):
                b.set(x,85,z+j,'warped_stairs[half=top,facing='+face+']')
    # 绢本南面灰沿下，浅竖面之间可见三段暖色。下半段被山遮住。
    # 借原洞肩上延，浅面窄于洞肩，余宽收深。只变材色，不另起券线。
    for x in (1962,1971,1981,1990):
        b.fill(x,70,121,x,76,121,'polished_diorite')
    for left,right in ((1963,1969),(1972,1980),(1983,1989)):
        b.fill(left,76,121,right,76,121,'stripped_spruce_log[axis=x]')
    for x in (1970,1982):
        b.fill(x,70,121,x,76,121,'stripped_dark_oak_log')
    # 图57样045-1西耳房两山有厚度，内无贯通中缝。北面通作一间，
    # 南面原窗与门之间仅留门梃。低檐下两端承梁，原灯、凳、踏步均不移。
    for x in (1892,1898):
        for z in (131,137):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,72,z,'stripped_dark_oak_log')
        b.fill(x,73,130,x,73,138,'dark_oak_log[axis=z]')
    b.fill(1893,70,131,1897,70,131,'stone_bricks')
    b.fill(1893,71,131,1897,72,131,'light_gray_terracotta')
    b.fill(1893,70,137,1894,70,137,'stone_bricks')
    b.fill(1895,70,137,1895,72,137,'stripped_spruce_log')
    for z in (130,138):
        b.fill(1893,73,z,1897,73,z,'spruce_slab[type=top]')


def _chunhe98(b):
    """样1203关西短框。西端接折墙，东隔单线接原横屋。仅推一座浅屋，不接成长排。"""
    # 原界伸至 X2119，穿过 X2118 山面，在室内露出一格墙和两端的瓦口。
    # 样1203墙止横屋，不另分间。只收室内的余头，保留墙外与柱网。
    b.fill(2119,70,1924,2119,74,1924,'air')
    for z in (1923,1925):
        b.set(2119,73,z,'air')
    # 取西列现有两端作约束，短框柱中距七乘五，屋后沿原北界，向内巷取口。
    w,e,n,s=2105,2112,1924,1929
    b.fill(w,69,n,e,69,s,'stone_bricks')
    b.fill(w+1,69,n+1,e-1,69,s-1,'spruce_planks')
    b.fill(w,70,n,e,72,n,'light_gray_terracotta')
    b.fill(w,70,n,w,73,s,'light_gray_terracotta')
    b.fill(e,70,n,e,73,s,'light_gray_terracotta')
    b.fill(w,70,n,e,70,n,'polished_andesite')
    # 屋盖替换院墙的内侧瓦口，外角原墙垛保留。东头五格墙身、纵屋北口两格平巷照旧。
    b.fill(w+1,73,n+1,e-1,73,s-1,'air')
    for x in (w,e):
        b.fill(x,70,n,x,70,s,'polished_andesite')
        b.fill(x,73,n,x,73,s,'stripped_dark_oak_log[axis=z]')
    for z in (n,s):
        b.fill(w,73,z,e,73,z,'stripped_spruce_log[axis=x]')
        for x in (w,w+2,e-2,e):
            b.set(x,70,z,'polished_andesite')
            b.fill(x,71,z,x,73,z,'stripped_spruce_log')
        for x in (w+1,e-1):
            if z==s:
                b.set(x,70,z,'spruce_planks')
                b.fill(x,71,z,x,72,z,'birch_fence')
    for x in (w+2,e-2):
        b.fill(x,73,n-1,x,73,s+1,'dark_oak_log[axis=z]')
        b.set(x,72,s+1,'dark_oak_stairs[facing=north,half=top]')
    b.fill(w+3,69,s,e-3,69,s,'polished_andesite')
    b.fill(w+3,69,s+1,e-3,69,s+1,'stone_brick_stairs[facing=north]')
    # 小屋灰瓦低于原三间，单脊偏北半格。檐底补木枋，两山砌至坡底。檐式、槛窗和照明均推拟。
    for z in range(n-1,s+2):
        r=min(z-(n-1),s+1-z)
        for x in range(w,e+1):
            edge=x==w or x==e
            tile='polished_deepslate' if edge else 'deepslate_tiles'
            half='polished_deepslate_slab' if edge else 'deepslate_tile_slab'
            if r==0:
                if x not in (w+2,e-2):
                    b.set(x,73,z,'stripped_spruce_log[axis=x]' if edge else 'spruce_slab[type=top]')
                b.set(x,74,z,half)
            else:
                b.set(x,74,z,tile if r==1 else ('stone_bricks' if edge else 'spruce_planks'))
                if r>1:b.set(x,75,z,half if r==2 else tile)
    b.fill(w,76,n+2,e,76,n+2,'polished_deepslate_slab')
    b.fill(w+1,74,n+2,e-1,74,n+2,'stripped_dark_oak_log[axis=x]')
    b.set(w+3,73,n+2,'lantern[hanging=true]')


def _chunhe99(b):
    """关北小桥入岸。样1704、1196、1203均见两边到岸，借原桥石肩收住土芯。
    以下只换实格。贴水砌面、压顶和踏头两侧铺石为推拟，原河宽与桥腹照旧。
    """
    for face, land in ((1880, -1), (1904, 1)):
        b.fill(2153, 65, face, 2159, 65, face, 'andesite')
        b.fill(2153, 66, face, 2159, 67, face, 'stone_bricks')
        b.fill(2153, 68, face, 2159, 68, face, 'polished_andesite')
        for side in (-1, 1):
            edge = 2156 + 4*side
            # 石面沿两山回抱到旧桥脚。护面止于原桥肩，岸嘴不动。
            for z in (face+land, face+2*land):
                b.fill(edge, 66, z, edge, 67, z, 'stone_bricks')
                b.set(edge, 68, z, 'polished_andesite')
            # 原五格道在末两步放至七格，与第一蹬同宽，路心和阶顶不动。
            for step in (6, 7):
                b.set(edge-side, 68, face+step*land, 'andesite' if step == 7 else 'polished_andesite')


def _chunhe_hinge111(b):
    """春和镇东墙归山，南岗两坡与墙下长房。只收原土岗切口，不动槽口、桥坡或山脊。"""
    # 样1704、1196、1203的关东界线均至东院。留北房台明及原夹巷。
    b.set(2176,69,1924,'stone_bricks')
    for x in (2176,2177):
        b.fill(x,70,1924,x,72,1924,'white_terracotta')
        b.set(x,73,1924,'deepslate_tiles')
        b.set(x,74,1924,'deepslate_tile_slab')
        for z in (1923,1925):
            b.set(x,73,z,'deepslate_tile_slab')
    b.set(2177,70,1924,'stone_bricks')

    # 西折墙沿坡自北落向九间西山。陡落两格的瓦头分两段收，保留旧柱脚。
    b.set(2229,73,1978,'polished_andesite')
    b.set(2229,74,1978,'deepslate_tiles')
    b.set(2229,75,1978,'deepslate_tile_slab')
    for x,face in ((2228,'east'),(2230,'west')):
        b.set(x,73,1978,'air')
        b.set(x,74,1978,'deepslate_tile_stairs[facing='+face+']')

    # 53版岗口铺石止于 Z1984，西山石踏起自 Z1991。就草面转向，避开折墙和旧踏头。
    for z in range(1985,1991):
        for x in (2224,2225):
            b.set(x,68,z,'polished_andesite' if (x+2*z)%5==0 else 'andesite')
    b.set(2224,68,1991,'andesite')

    # 岗口为曲线，原山体从三段直线裁断。按原地表逐列缩放坡脚，旧峰、树根不移。
    earth=('grass_block','andesite','dirt','tuff')
    def rise(x,z):
        h=0
        while h<10 and b.get(x,69+h,z) in earth:
            h+=1
        return h

    def foot(x,z,h):
        old=rise(x,z)
        if h<=0 or h==old:
            return
        if any(b.get(x,y,z) not in (None,)+earth for y in range(69,69+max(h,old))):
            return
        if old==0:
            b.land(x,z,x,z)
        for y in range(69+h,69+old):
            b.set(x,y,z,'air')
        for y in range(69,68+h):
            b.set(x,y,z,'dirt')
        b.set(x,68+h,z,'andesite' if h>1 and (2*x+z)%7==0 else 'grass_block')

    # 关南正对的山嘴。只在土层上退锋，朝北最多放三格草坡。
    for x in range(2126,2155):
        lip=3 if 2141<=x<=2149 else 2 if 2138<=x<=2151 else 1 if 2136<=x<=2153 or 2127<=x<=2130 else 0
        h=rise(x,1957)
        for z in range(1957-lip,1963):
            cap=z-1956+lip
            foot(x,z,min(cap,rise(x,z) if z>=1957 else h-1957+z))
    # 折墙下原方缺与南侧临路截面。以两排旧坡的高差为限，留墙后空带和总装铺路。
    for x in range(2209,2222):
        h=rise(x,1962)
        for dz in range(1,5):
            foot(x,1962-dz,h-dz)
    # 壁脚外原立面与东侧岩坡相交，顺山嘴收窄，贴墙保留最后一格。
    foot(2225,1956,1)
    for x in range(2222,2226):
        for z in range(1957,1960):
            foot(x,z,min(rise(x,z),z-1956+int(x>=2224)))
    for x in range(2203,2229):
        h=rise(x,1979)
        for dz in (1,2):
            foot(x,1979+dz,h-dz)


def _northwest_inner100(b):
    """样098-3、样1203。两道门各居一条纵界。补内界到北折，南到藻园北夹道。
    只取西段。现有门座、后屋西山与南北夹墙为接点，不重画门洞和后排房。
    """
    eave='deepslate_tile_slab[type=top]'
    def bay(x,z,dx,dz,foot=True):
        if foot:b.fill(x,68,z,x,69,z,'stone_bricks')
        b.fill(x,70,z,x,73,z,'red_terracotta')
        b.set(x,74,z,'deepslate_tiles')
        b.set(x,75,z,'deepslate_tile_slab')
        for side in (-1,1):
            b.set(x+side*dx,74,z+side*dz,eave)

    # 外墙北角 X32 Z92。晚图内界折点在其东南。止于本段，接长向东须另核北垣。
    # 北房后墙的瓦檐在 Z546 降一级。
    for z in range(135,546):
        bay(72,z,1,0)
    for x in range(73,113):
        bay(x,135,0,1)
    b.set(72,74,134,eave)
    b.set(71,74,134,eave)
    for z in range(617,2477):
        bay(72,z,1,0)
    # 留出已导览的两条脚线及余宽。只作通路，不推定旧有门名、门楼或开扇。
    # 晚图此处纵界贯通，五格过路位置只续同一檐脊和承托，不增门座。
    b.fill(72,73,2477,72,73,2481,'stone_bricks')
    b.fill(71,74,2477,73,74,2481,eave)
    b.fill(72,74,2477,72,74,2481,'deepslate_tiles')
    b.fill(72,75,2477,72,75,2481,'deepslate_tile_slab')
    for z in range(2482,2491):
        bay(72,z,1,0,foot=z!=2490)  # 南端最后一列沿用旧墙脚。
    # 两道短门间原来铺到檐下即止。留原东西甬道，两段接回。
    for lo,hi in ((583,590),(602,609)):
        b.fill(51,68,lo,53,68,hi,'stone_bricks')
    # 门洞后直抵夹道的垫地，两侧不拓成新路。
    b.fill(51,68,618,53,68,621,'stone_bricks')
    # 西北门桥枕与放脚之间原有土、砾露头，迎水石面收至原桥脚内，不落水中桩。
    for z in (591,601):
        b.fill(6,65,z,6,66,z,'stone_bricks')
        b.set(6,67,z,'polished_andesite')
        b.set(18,68,z,'polished_andesite')

    # 登记点以南原有一格覆土，低岸退平。登记点向东另接上岸一级，不动原阶。
    b.land(19,576,19,577,67)
    b.set(19,67,576,'mossy_cobblestone')
    b.set(20,68,576,'andesite_stairs[facing=east]')
    # 西岸从贴水一侧翻上桥翅背面。横阶折西，止于原桥石脚外，地图 X0 仍照旧岸。
    for s in (-1,1):
        z=596+8*s
        b.set(4,68,z,'polished_andesite')
        b.set(5,68,z,'andesite_stairs[facing=west]')
        # 沿迎水脚收两层。X7 在两端是干地，过了 Z590 / Z602 就回到水中，不能延长。
        b.land(6,z,7,z,67)
        b.land(4,z+s,7,z+2*s,67)
        for i in range(6,9):
            j=596+i*s
            b.fill(6,65,j,7,66,j,'stone_bricks')
            b.fill(6,67,j,7,67,j,'polished_andesite' if i==8 else 'andesite')
        b.fill(4,68,z-s,5,68,z-s,'stone_bricks')
    # 西路旧北端轴压到内界。沿东侧通至北路，贴原路方向渐合。
    # 接路位置、宽度和铺面为通行处理，不据墙图断定砖石做法。
    face=('andesite','smooth_stone','stone','polished_andesite','stone','andesite','stone_bricks')
    for z in range(157,245):
        for x in range(76,108 if z<=163 else 83):
            b.set(x,68,z,face[(x*19+z*31+x*z%29)%len(face)])
    # 随旧七格路面中心渐向东，顺坡只整已有道路的心部。末段在北房东山外。
    for z in range(245,591):
        x=72+round(min(z-152,340)*28/340)
        b.land(x-3,z,x+3,z,68)
    # 避免旧北端在墙西只剩一条孤立的碎砖线。
    b.fill(68,68,152,68,68,157,'grass_block')


def _north_join138(b):
    """北楼门外。沿旧狮座收边，短框肩部接原引墙，不改中路或夹道。"""
    for side in (-1,1):
        # 乾隆四十七年记狮一对。保留石狮原位、蹲身和爪下旧件，须弥座收分推拟。
        c=1976+12*side
        for u in range(-3,4):
            for v in range(-4,4):
                edge=abs(u)==3 or v==-4
                b.set(c+u,68,95+v,'andesite' if edge else 'stone_bricks')
        # 座底和甬道间留出平石面，两头随座收，不向外推整条甬道。
        b.fill(c-4*side,68,92,c-4*side,68,98,'polished_andesite')
        for u in range(-2,3):
            for v in range(-3,4):
                if abs(u)<2 and abs(v)<3:
                    continue
                x,z=c+u,95+v
                if abs(u)==2 and abs(v)==3:
                    b.set(x,69,z,'polished_andesite_slab')
                    b.set(x,71,z,'polished_andesite_slab[type=top]')
                    continue
                if abs(u)==2:
                    face='east' if u<0 else 'west'
                else:
                    face='south' if v<0 else 'north'
                b.set(x,69,z,'polished_andesite_stairs[facing='+face+']')
                b.set(x,71,z,'polished_andesite_stairs[facing='+face+',half=top]')

        # 样098-3与故宫全图的两翼短框向外凸。内侧只做封檐、山肩及收脚，
        # 保留已开腰门，七格门面两侧各收一格，外肩仍长十一格。保留夹道侧旧踏面。
        x=1976+44*side
        p=x-side
        q=x-2*side
        for a,t in ((89,93),(105,112)):
            b.fill(x,68,a,x,68,t,'stone_bricks')
        b.fill(q,74,97,q,74,101,'dark_oak_slab[type=top]')
        for z,d,face in ((95,1,'north'),(103,-1,'south')):
            b.set(p,68,z,'stone_bricks')
            b.fill(p,69,z,p,70,z,'polished_andesite')
            b.fill(p,71,z,p,73,z,'stone_bricks')
            b.fill(p,74,z,q,74,z,'dark_oak_log[axis=x]')
            b.set(q,74,z+d,'dark_oak_stairs[half=top,facing='+face+']')
            b.set(q,68,z,'andesite')
            b.set(q,69,z,'smooth_stone_slab')

        # 桥南小门两山原浅色边石直坐草皮。压脚沿旧墙根各接三格，不挪桥阶。
        edge=1976+8*side
        b.fill(edge,68,71,edge,68,79,'stone_bricks')
        b.fill(edge+side,68,75,edge+3*side,68,75,'stone_bricks')
        for z,d in ((71,1),(79,-1)):
            b.set(edge,69,z,'polished_andesite')
            b.set(edge,69,z+d,'smooth_stone')
            b.set(edge,70,z+d,'smooth_stone_slab')
        b.fill(edge,69,73,edge,69,77,'stone_bricks')


def _north_stone_feet117(b):
    """样098-3。桥腰两边线距约16像素，近岸约32至35。只展开原石桥两头的旱脚。"""
    for d in (-1,1):
        face='south' if d<0 else 'north'
        for side in (-1,1):
            # r 从桥心向外量。两升仍在第15、16格，临水第11格及以内不动。
            for r,first in ((12,7),(13,7),(14,7),(15,8),(16,9),(17,10)):
                z=48+d*r
                w=r-4
                h=68+min(2,17-r)
                stepped=r in (15,16)
                for i in range(first,w+1):
                    x=1976+side*i
                    if i==w and r in (12,14):
                        b.set(x,67,z,'polished_andesite')
                    if h>68:
                        b.fill(x,68,z,x,h-1,z,'stone_bricks')
                    # 折线每转一格，栏头在同一排搭接。退回踏面的旧栏和旧帽同时收净。
                    edge=i>=w-1
                    tread='stone_brick_stairs[facing='+face+']' if stepped else 'smooth_stone'
                    b.set(x,h,z,'polished_andesite' if edge else tread)
                    if not edge:
                        b.set(x,h+1,z,'air')
                        if r in (14,17):b.set(x,h+2,z,'air')
                    elif i==w and r in (14,17):
                        b.set(x,h+1,z,'smooth_stone')
                        b.set(x,h+2,z,'smooth_stone_slab')
                    else:
                        b.set(x,h+1,z,'polished_andesite_stairs[facing='+face+']' if stepped else 'andesite_wall')
            # 贴原有平岸收回甬路，止于小门阶外。不延长踏跺，不覆临水坡。
            for r,w in ((18,12),(19,11),(20,9)):
                for i in range(28-r,w+1):
                    b.set(1976+side*i,68,48+d*r,'stone_bricks' if i==w else 'polished_andesite')


def _north101(b):
    """图71、73。北门石桥两肩向水面展开，保留窄腰、原水线和两升。"""
    x=1976
    for d in (-1,1):
        # 两岸旱脚已有至水面的条石，旧上口夹草。把栏脚的收分移到水上。
        # 距中线 17..9 的半宽 11、10、9、8、8、7、7、7、7，余宽六。
        for side in (-1,1):
            for r,w in ((13,8),(12,7),(11,7),(10,7),(9,7)):
                z=48+d*r
                for i in range(6,w+1):
                    u=x+i*side
                    # 只在旱脚砌到底。水面上外挑一格压边，下方留空，避免整地程序挤占原河道。
                    if i>6 and r>=12:
                        b.set(u,67,z,'polished_andesite')
                        b.fill(u,68,z,u,69,z,'stone_bricks')
                    # 折角多做一格横石，使两段栏板面接。收头柱由旧直段移到折线上。
                    rail=i==w or (i==w-1 and r in (13,9))
                    b.set(u,70,z,'polished_andesite' if rail else 'smooth_stone')
                    post=i==w and r==10
                    b.set(u,71,z,'smooth_stone' if post else 'andesite_wall' if rail else 'air')
                    b.set(u,72,z,'smooth_stone_slab' if post else 'air')
        # 石桥无剖面尺。肩下保留原净高，中段只退半格作券腹阴面，河床不加墩。
        face='north' if d<0 else 'south'
        b.fill(x-6,69,48+d*8,x+6,69,48+d*8,'stone_brick_stairs[half=top,facing='+face+']')
    b.fill(x-6,69,41,x+6,69,55,'smooth_stone_slab[type=top]')
    # 两头在原展脚内合铺。北端并入来路，南端收回小门，不把窄边砖横切过中道。
    for z in range(27,31):
        for d in (-1,1):
            b.set(x+6*d,68,z,'polished_andesite')
    b.fill(x-6,68,66,x+6,68,67,'polished_andesite')


def _east_lip102(b):
    """图91外跨东沿。北岸从展脚旁缓退，南岸更早向南折。标高与石种据格网拟合。"""
    # 旧石帮在两端都直落一格半。保留北端上阶、南端低岸，顺原桥脚各接上半阶。
    b.set(5119,67,787,'smooth_stone_slab')
    b.set(5120,67,787,'cave_air')
    b.set(5120,67,786,'polished_andesite_slab')
    b.set(5118,67,808,'smooth_stone_slab')
    b.set(5119,66,808,'polished_andesite')
    # 只换临水外露的一皮。内砌、桥台及河床原位，不从岸边伸入旧水线。
    for x,z in ((5121,787),(5122,787),(5120,808),(5121,808),(5122,808)):
        b.set(x,65,z,'andesite')
    for z in (786,809,810):
        b.set(5122,65,z,'stone')
    for z in (811,812,813):
        b.set(5122,65,z,'tuff')


def _throat104(b):
    """若帆之阁东。山石外的门墙止于坡肩，北面与园垣脱开，不据匾目给爽籁居定位。"""
    # 样1203东石与北埂之间见空。旧门墙向北穿出坡脚，在平地上多伸了23格。
    # 以旧山第一次抵到墙身的 Z188 为坡脚，北端山石回护至 Z192，门轴不变。
    for z in range(165,192):
        for x in (2547,2549):
            if b.get(x,73,z)=='deepslate_tile_slab':
                b.set(x,73,z,'air')
        b.fill(2548,69,z,2548,74,z,'air')
        # 按土山目标面补回两处山皮。其余列维持墙撤去后的自然坡面。
        if z in (173,174):
            b.set(2548,69,z,'grass_block')
    # 原石在墙底已被通长石座截断。顺邻石接回四列，墙头收进山石，瓦垄下留实托。
    for z,cap,rock in ((188,69,'mossy_cobblestone'),(189,70,'andesite'),
                       (190,70,'tuff'),(191,72,'cobblestone')):
        b.fill(2548,69,z,2548,cap,z,rock)
    b.set(2548,73,191,'andesite_slab')
    b.set(2547,73,192,'andesite')
    b.set(2547,73,193,'tuff')
    b.set(2548,72,192,'stone_bricks')
    b.set(2548,71,192,'andesite')
    b.set(2548,70,192,'stone_bricks')
    b.set(2549,69,191,'mossy_cobblestone')
    b.fill(2549,69,192,2549,70,192,'tuff')
    b.set(2549,71,192,'andesite_slab')


def _pass105(b):
    """福海北岸东折第三屋。样1203西端短框，北线偏在西山外，南侧仍让岸路。"""
    beam='dark_oak_log[axis=x]'
    tie='dark_oak_log[axis=z]'
    tile='deepslate_tiles'
    lip='deepslate_tile_slab'
    # 北廊末柱原落在侧口中心。归并紧贴原山柱的重柱，留东面原屋山柱。
    b.fill(3005,70,748,3009,74,752,'air')
    b.fill(3005,69,748,3009,69,752,'stone_bricks')
    b.fill(3005,69,750,3009,69,750,'smooth_stone')
    for z in (748,752):
        b.fill(3005,69,z,3009,69,z,'smooth_stone')
        b.set(3005,70,z,'smooth_stone')
        b.fill(3005,71,z,3005,72,z,'stripped_mangrove_log')
        b.set(3005,73,z,'dark_prismarine')
        b.fill(3005,74,z,3009,74,z,beam)
        for x,side in ((3006,'west'),(3009,'east')):
            b.set(x,73,z,f'dark_oak_stairs[half=top,facing={side}]')
    # 短檐咬入北廊末榀，原屋上层、北廊脊线及廊上通路均不动。
    b.fill(3005,74,749,3005,74,751,tie)
    b.fill(3006,74,746,3006,74,748,tie)
    b.fill(3005,74,750,3009,74,750,beam)
    b.fill(3005,75,748,3009,75,752,tile)
    b.fill(3004,75,747,3004,75,753,lip)
    b.fill(3005,75,753,3008,75,753,lip)
    b.fill(3005,76,749,3008,76,751,lip)
    b.fill(3005,76,750,3009,76,750,'polished_deepslate')
    b.set(3004,76,750,lip)
    b.set(3006,74,751,tie)
    b.set(3006,73,751,'lantern[hanging=true]')
    b.fill(3006,70,752,3009,70,752,'dark_oak_slab')
    # 西侧沿用岸路地坪。上口在西山中线，旧路东肩向外借一格，正反皆可走。
    b.fill(3004,69,749,3004,69,750,'stone_brick_stairs[facing=east]')
    for z in (749,750,752):
        x=2999 if z<752 else 3001
        b.set(x,68,z,'polished_andesite')
        b.set(x+1,68,z,'andesite')

    # 末屋前旧石路止于草坡。循等高的陆地收为土径，只到北岸口桥西端枕木外。
    # 样1196、1203定两端关系，宽度、弯位和土色均推拟。桥木与桥身不在此处落块。
    for z in range(775,798):
        mid=3049+min(7,(z-775)*7//16)
        for d in (-1,0,1):
            x=mid+d
            if z==775 and d<=0:
                continue
            mat='packed_mud' if d==0 else 'coarse_dirt'
            if (x+3*z)%7==0 or (abs(d) and (2*x+z)%5==0):
                mat='gravel'
            if z<=777 and abs(d)==0:
                mat='andesite'
            b.set(x,68,z,mat)
            b.set(x,69,z,'air')

    # 末屋东南还有一条高路。原坡顶未动，坡脚两格铺成半级，北边留平道。
    for z in (768,769,770):
        b.set(3051,68,z,'andesite' if z==769 else 'polished_andesite')
        b.set(3052,68,z,'packed_mud' if z!=770 else 'coarse_dirt')
        if z>768:
            b.set(3053,68,z,'stone_bricks')
            b.set(3053,69,z,'stone_brick_slab')


def _link106(b):
    """图73两头分量展脚。图90沿渠两排房的两道端线只收低脚。
    沿用西北折角的晚图位置，桥头之外的短径、踏步和铺装属通行推拟。
    """
    # 只改两头原地面，保留原坡级、梁端和护岸。北岸线较窄，南岸再放一格。
    # 外沿和内沿分列，折处须面接，不能只在斜角点接。
    for z, outer, inner in ((38, 7, 7), (39, 7, 6), (40, 6, 4),
                            (69, 6, 4), (70, 7, 6), (71, 8, 7)):
        for side in (-1, 1):
            for d in range(4, outer+1):
                x = 46 + d*side
                if d < inner:
                    b.set(x, 68, z, 'smooth_stone')
                    if d == 5:
                        b.set(x, 69, z, 'air')
                        if z in (38, 71):
                            b.set(x, 70, z, 'air')
                else:
                    b.set(x, 68, z, 'polished_andesite')
                    if z in (38, 71) and d == outer:
                        b.set(x, 69, z, 'smooth_stone')
                        b.set(x, 70, z, 'smooth_stone_slab')
                    else:
                        b.set(x, 69, z, 'andesite_wall')
    # 岸上以砾土渐接，北岸西来的一格高差拆成两半步。南岸顺墙折西，墙身无门。
    def tread(x, y, z, edge=False):
        k = (3*x + 7*z + x*z) % 7
        mat = ('coarse_dirt', 'gravel', 'coarse_dirt') if edge else ('gravel', 'andesite', 'gravel', 'stone', 'andesite')
        b.set(x, y, z, mat[k % len(mat)])
        b.set(x, y+1, z, 'air')
    for x in range(28, 31):
        for z in range(40, 44):
            tread(x, 67, z, x == 30 or (x != 29 and z == 43))
        b.set(x, 68, 39, 'stone_brick_stairs[facing=north]')
        tread(x, 68, 38)
    for x in range(28, 51):
        for z in range(35, 38):
            if z == 35 and x in (28, 49, 50):
                continue
            tread(x, 68, z, z != 36 or x >= 49)
    for z in range(72, 83):
        half = max(1, 5 - (z-72))
        for x in range(46-half, 47+half):
            tread(x, 68, z, abs(x-46) == half)
    for x in range(35, 46):
        for z in range(80, 83):
            if x <= 36 and z == 80:
                continue
            tread(x, 68, z, z != 81 or x == 35)
    # 西南门内夹屋南山紧邻大墙。只在坡脚做散水和贴墙矮基，不截去穿行净宽。
    for x, end, sign in ((593, 2504, 1), (623, 2505, -1)):
        for z in range(2501, end):
            b.set(x, 68, z, 'stone_bricks')
            b.set(x, 69, z, 'stone_brick_slab')
            # 东侧墙脚先向内折一格，X620 Z2504 沿用原脚石。
            for j in range(1, 3 if z == 2504 else 4):
                b.set(x+j*sign, 68, z, 'polished_andesite' if z == 2501 else 'andesite')
                b.set(x+j*sign, 69, z, 'air')
    # 两排屋之间的短线没有可读的门簪或门扇。齐檐脚回收，不封东西两头。
    for x in (566, 590):
        for z in (2545, 2551):
            b.set(x, 69, z, 'stone_bricks')
            b.set(x, 70, z, 'light_gray_terracotta')
            b.set(x, 71, z, 'polished_andesite_slab')
        b.fill(x, 68, 2546, x, 68, 2550, 'polished_andesite')
    # 避开旧路边石，夹巷接至门外石道，补齐门台内外两段和两侧明间的短接。
    for x in range(560, 565):
        for z in range(2547, 2550):
            tread(x, 68, z, z != 2548 or x == 560)
    for x in range(592, 605):
        for z in range(2546, 2551):
            if x < 596 or x >= 603:
                b.set(x, 68, z, 'smooth_stone' if z == 2548 else 'andesite')
            else:
                tread(x, 68, z, z in (2546, 2550))
    for x in range(604, 613):
        for z in (2495, 2496, 2516, 2517):
            b.set(x, 68, z, 'smooth_stone' if x == 608 else 'polished_andesite' if abs(x-608) >= 4 else 'stone_bricks')
    for side in (-1, 1):
        for d in range(5, 8):
            x = 608 + d*side
            for z in range(2492, 2495):
                b.set(x, 68, z, 'smooth_stone' if z == 2493 else 'andesite')
                b.set(x, 69, z, 'air')


def _turn107(b):
    """绿油门以南至秀清村门。样1196、样1203和长春园准底均见西墙直下后折西。
    沿用两门轴及原路。开扇作靠柱收起的静态示意，方向、木色与石枕推拟。
    """
    brick='stone_bricks'
    ash='polished_andesite'
    tile='deepslate_tiles'
    lip='deepslate_tile_slab'
    # 仅退掉本区横封、旧合墙和红墙长出的尾段。撤位交还地表，原甬道不删。
    for z in range(1861,2035):
        start=3378 if z<=1863 else (3385 if z<2030 else 3379)
        end=3393 if z<2030 else 3402
        for x in range(start,end+1):
            if 3395<=x<=3399:continue
            for y in range(68,80):
                if x==3402 and y>=75:continue  # 东外墙及红墙向夹道一侧的檐口
                if b.get(x,y,z) not in (None,'air'):
                    b.blocks.pop((x,y,z),None)
    # 沿用东侧路心。原南腰门外铺面在旧封头处顺延三格，与东侧一路平接。
    b.fill(3388,68,1860,3395,68,1863,'andesite')
    b.fill(3389,68,1860,3395,68,1862,ash)
    # 西内墙与西门屋、北段同线。灰墙以石脚压入坡面，接白墙瓦头逐层升起。
    x=3377
    for z in range(1854,2031):
        b.set(x,68,z,brick)
        if z<1862:continue
        b.set(x,69,z,brick)
        b.set(x,70,z,ash)
        h=75 if z==1862 else 76
        b.fill(x,71,z,x,h-1,z,'light_gray_terracotta')
        b.set(x,h,z,tile)
        b.set(x,h+1,z,'deepslate_brick_slab')
        for i in (-1,1):
            b.set(x+i,h,z,lip)
            if z==1862:
                b.set(x+i,74,z,'deepslate_tile_stairs[facing=south]')
                b.set(x+i,75,z,tile)
    # 红垣转头收至 X3378，角上按原厚墙压瓦。南口与门院横隔相距仍为十六格。
    for z in (2030,2031,2032,2033,2034):
        b.fill(3379,68,z,3379,69,z,brick)
        b.set(3379,77,z,'polished_deepslate_slab[type=top]')
    for i in (-1,0,1):
        u=x+i
        b.fill(u,68,2030,u,69,2030,brick)
        b.set(u,70,2030,ash)
        b.fill(u,71,2030,u,76,2030,'red_terracotta')
        b.set(u,77,2030,brick)
        b.set(u,78,2030,tile)
    b.fill(x,79,2030,x,79,2032,'deepslate_brick_slab')
    b.set(x,78,2029,'deepslate_tile_stairs[facing=south]')
    # 靠门柱收扇。北腰门保留五格净口，翼柱外两扇与南腰门相对。
    for s in (-1,1):
        u=3390+3*s
        b.fill(u,68,1824,u,68,1828,ash)
        b.fill(u,69,1826,u,69,1828,'smooth_stone')
        b.fill(u,69,1824,u,73,1825,'warped_planks')
        for y in (69,73):
            b.fill(u,y,1824,u,y,1825,'stripped_dark_oak_log[axis=z]')
        b.fill(u,71,1824,u,71,1825,'stripped_warped_stem[axis=z]')
        b.set(u,71,1823,'stone_button[facing=north,face=wall]')
        b.set(u,73,1829,'dark_oak_stairs[half=top,facing=north]')
        # 秀清村南北两门靠院一面各从原柱线落扇。柱间明口和两次间仍可走。
        for margin,hinge,direction,reach in ((4,2033,-1,3),(3,2064,1,2)):
            u=3184+s*margin
            tip=hinge+direction*reach
            start=hinge+direction
            b.fill(u,70,start,u,73,tip,'mangrove_planks')
            b.fill(u,70,start,u,70,tip,'stripped_dark_oak_log[axis=z]')
            b.fill(u,73,start,u,73,tip,'stripped_spruce_log[axis=z]')
            b.set(u,74,start,'dark_oak_stairs[half=top,facing='+('south' if direction<0 else 'north')+']')
            b.set(u,71,tip+direction,'polished_blackstone_button[face=wall,facing='+('north' if direction<0 else 'south')+']')


def _inflow134(watercourse):
    """样038-1，北上读。回沟在高水闸北，西来水在闸南。纵沟南头另有短断。
    与原南段共算一层土岸，以免原来两个尖端的收坡块滞留在新水面下面。
    """
    # 原宽河过桥后先接东回沟。旧尖顶只向南续出，不削窄旧水。
    watercourse([(3488,431,9),(3496,431,9),(3505,431,12),(3527,432,14),
                 (3548,433,16),(3562,435,19),(3581,437,25),(3600,440,34),
                 (3617,444,45),(3636,451,56),(3659,459,68),(3685,470,87),
                 (3700,477,99),(3724,485,114),(3742,491,125),(3758,494,132),
                 (3771,493,137),(3784,493,136),(3796,490,131),(3806,467,102),
                 (3825,450,74),(3836,444,51),(3843,439,33),(3847,437,12),(3848,436,1)])
    # 沿东南收束，止在图示下一水面以前，不引入远处园池。
    watercourse([(521,3782,27),(550,3780,23),(572,3779,21),(590,3782,19),
                 (611,3788,15),(624,3795,10),(634,3803,5),(637,3807,1)],True)
    # 西河从斜路西跨南下。汇入西来水之前，先向西探出一个小水头。
    watercourse([(3337,76,4),(3364,85,4),(3397,96,4),(3424,99,4),
                 (3450,99,4),(3469,102,6),(3482,105,10),(3494,108,16),
                 (3504,111,18),(3514,115,16),(3530,123,14),(3549,138,13),
                 (3570,155,13),(3588,174,14),(3604,190,14),(3621,205,17),
                 (3639,216,21),(3652,225,25)])
    watercourse([(81,3508,1),(85,3508,6),(91,3507,9),(99,3506,12),
                 (105,3505,14),(110,3505,17)],True)
    # 二孔闸来的水自西入汇。旧样在两股水接合以东另见短断，不给它套闸名。
    watercourse([(83,3657,1),(92,3655,9),(112,3651,15),(134,3648,18),
                 (153,3647,16),(177,3648,13),(191,3649,10),(201,3646,11),
                 (220,3648,15),(241,3651,17),(257,3656,16),(292,3661,14),
                 (327,3666,12),(351,3669,10),(372,3670,8),(379,3670,8),
                 (396,3670,12),(410,3671,16)],True)


def _high_sluice134(b):
    """藻园外高水闸。取来水图所绘束腰及收分，不指作水闸门，不推定扉数。"""
    # 两岸张开的短翼在水线以外。格高为水面以上推算，沿用全园水位。
    for d in (-1,1):
        for t in range(-11,12):
            r=abs(t)
            # Z3480..3487 原岸渐合，南口略缓。取原岸第一列干地。
            if t<-3:
                n=3491+t-3443
                x=425+round(6*n/45)+d*(15+round(-5*n/45))
            elif t>4:
                x=431+d*(10+round((t-5)/3))
            else:x=431+d*10
            z=3491+t
            upper=70 if r<=3 else 69 if r<=6 else 68 if r<=8 else 67
            for a in (x,x+d):
                b.fill(a,64,z,a,upper-1,z,'stone_bricks' if r<7 else 'andesite')
                b.set(a,upper,z,'polished_andesite' if r in (1,5,8,11) else 'smooth_stone')
            if r==9:
                b.land(min(x,x+d),z,max(x,x+d),z,67)
            if r==0:
                b.fill(x,65,z,x,69,z,'polished_basalt[axis=y]')
            if r<=2:
                b.fill(x+2*d,67,z,x+2*d,68,z,'andesite')
                b.set(x+2*d,69,z,'smooth_stone')
                b.set(x+2*d,70,z,'smooth_stone_slab[type=bottom]')
                b.set(x+3*d,69,z,'smooth_stone')
                b.set(x+4*d,69,z,'smooth_stone_slab[type=bottom]')
            if r==3:
                b.fill(x,70,z,x,72,z,'polished_andesite')
                b.set(x,71,z,'chiseled_stone_bricks')
                b.set(x,73,z,'smooth_stone_slab[type=bottom]')
    # 闸肩上承木梁。下出石挑不落柱，槽口以深浅石色区分，不加闸楼、绞盘或落扇。
    for x in range(422,441):
        r=abs(x-431)
        for z in (3489,3491,3493):
            b.set(x,69,z,'dark_oak_log[axis=x]')
            if r>=8:b.set(x,68,z,'polished_andesite')
            if r==9:b.set(x,67,z,'smooth_stone')
        for z in range(3488,3495):
            b.set(x,70,z,'spruce_planks' if abs(z-3491)<3 else 'dark_oak_log[axis=x]')
        for z in (3488,3494):
            b.set(x,71,z,'stripped_dark_oak_log[axis=y]' if r in (3,7) else 'dark_oak_slab[type=bottom]')
    # 两条不题名的短断作低覆水口，中央不落柱，覆面外不续造道路。
    for u,v,half,across in ((99,3444,4,False),(375,3670,8,True)):
        for i in range(-half-3,half+4):
            for j in range(-2,3):
                x,z=(u+j,v+i) if across else (u+i,v+j)
                if abs(i)>half:
                    b.fill(x,66,z,x,67,z,'andesite')
                elif j in (-2,0,2):
                    b.set(x,67,z,'dark_oak_log[axis='+('z' if across else 'x')+']')
                b.set(x,68,z,'coarse_dirt' if abs(j)<2 else 'andesite')
        # 两跨的进深只取到岸上原有等高处，收窄土头，避免一级陡落。
        for d in (-1,1):
            for j in (-3,3):
                i=d*(half+1)
                x,z=(u+j,v+i) if across else (u+i,v+j)
                b.land(x,z,x,z,67)
                b.set(x,67,z,'andesite')
            for i in range(half+4,half+11):
                for j in (-1,0,1):
                    x,z=(u+j,v+i*d) if across else (u+i*d,v+j)
                    b.land(x,z,x,z,68)
    # 只做样038-1南列缓阜，东端在闸西回钩，西端离沟。
    import math
    def crest(a,c,rx,rz,h):
        return h*max(0,1-((x-a)/rx)**2-((z-c)/rz)**2)
    for z in range(3410,3601):
        start,prev=101,0
        for x in range(101,400):
            h=max(crest(166,3489,23,60,3.6),crest(193,3517,38,29,3.0),
                  crest(226,3537,55,24,3.6),crest(280,3541,47,26,3.1),
                  crest(325,3549,52,30,4.3),crest(364,3528,28,31,2.7),
                  crest(376,3495,16,36,2.9))
            y=round(h*(1+.07*math.sin(x*.24+z*.18)+.045*math.sin(x*.45-z*.21)))
            if y!=prev:
                if prev:b.land(start,z,x-1,z,68+prev)
                start,prev=x,y


def _outer_south131(b):
    """西南门外。样1203横渠双断与南支，故宫书00005462苑外斜路，卷首水系图回水。
    限南墙外，门东小口、墙脚涵、东沟和贴墙短房均沿原作。短断不署水闸门。
    """
    wet=set()
    def band(x,z,u,v):
        b.water(x,z,u,v)
        wet.update((i,j) for j in range(z,v+1) for i in range(x,u+1))
    def watercourse(nodes,across=False):
        # 节点依次为行号、中心、半水宽。横走的末湾按列取断面。
        for (z,x,r),(v,u,s) in zip(nodes,nodes[1:]):
            for j in range(z,v):
                t=(j-z)/(v-z)
                p=x+round((u-x)*t)
                d=r+round((s-r)*t)
                if across:band(j,p-d,j,p+d)
                else:band(p-d,j,p+d,j)
    # 沿用既有探入园外的三处水头。西沟在边缘稍内收，宽河保持进水轴，折沟在院西。
    watercourse([(2555,12,4),(2826,13,4),(3012,14,4),(3075,19,4),(3141,33,4),
                 (3212,53,5),(3248,53,5),(3292,69,4),(3337,76,4),(3346,77,0)])
    watercourse([(2645,356,20),(2708,358,20),(2800,369,18),(2912,378,17),
                 (3033,392,16),(3106,392,16),(3163,397,17),(3250,407,19),
                 (3328,412,21),(3370,417,20),(3443,425,14),(3488,431,9),(3504,433,1)])
    watercourse([(2581,596,4),(2701,595,4),(2802,593,4),(2900,596,5),(2932,596,5),
                 (3018,604,4),(3114,611,5),(3177,610,5),(3248,600,5),(3299,583,4),
                 (3335,556,5),(3340,549,4)])
    watercourse([(425,3354,5),(469,3358,5),(509,3355,5),(536,3347,5),
                 (553,3337,5),(558,3333,4)],True)
    # 原横沟在此为十一格水面，向南折在短断以西。只保护旧水，不对齐拉直北岸。
    band(609,2571,609,2582)
    band(610,2572,630,2582)
    # G1599原东沟过路的九格水线。门东夹道以外才接斜路。
    band(692,2878,700,2890)
    _inflow134(watercourse)

    # 岸面最多三格回到原地势。两处延长口只接旧圆头外侧，不覆旧岸及东院。
    edge={}
    for x,z in wet:
        if x>=650 or (x>=609 and z<=2582):continue
        for i,j in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            for d in (1,2,3):
                a,c=x+i*d,z+j*d
                if c<(2556 if a<120 else 2646 if a<470 else 2582):continue
                if (a,c) in wet:break
                edge[a,c]=min(edge.get((a,c),68),65+d)
    # 收拾斜岸凹角，前两圈按邻格降级。北端旧水口原土面较低，错开首级。
    for (x,z),h in list(edge.items()):
        if h==66:
            for a,c in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
                if edge.get((a,c))==68:edge[a,c]=67
    for i in (5,6,18,19):edge[i,2555]=67
    for i in (7,17):edge[i,2555]=66
    for i in (5,19):edge[i,2556]=67
    for (x,z),h in sorted(edge.items()):
        b.land(x,z,x,z,h)
        v=(x*23+z*17+x*z)%19
        if h==66 and v<7:b.set(x,h,z,('gravel','tuff','coarse_dirt','andesite','moss_block')[v%5])
        elif h==67 and v<3:b.set(x,h,z,'coarse_dirt')

    # 三园河道全图的赭色路跨四水。保留东墙南端，过其南侧接既有西弯道。
    # 西端止于图域，路色趋淡。避开既有东沟岸面与旧路铺块。
    turns=[(4,3232),(25,3235),(66,3235),(96,3217),(139,3204),(202,3191),(251,3168),
           (306,3147),(336,3118),(349,3094),(360,3080),(425,3080),(450,3049),
           (478,3024),(523,2991),(557,2960),(582,2915),(610,2915),(639,2909),
           (663,2907),(686,2884),(706,2884),(716,2876),(724,2867),(727,2867)]
    def earth(x,z):
        v=((x*97)^(z*337)^(x*z//8))%23
        return 'gravel' if v<4 else 'coarse_dirt' if v<12 else 'packed_mud'
    # 西沟距图界甚近。外坡从水口外反斜回图界，路尾顺原野降低到六十三。
    for x in range(5):
        b.land(x,2601,x,3312,63+x)
        for z in range(3313,3325):b.land(x,z,x,z,63+max(x,(z-3312)//3))
        for z in range(2589,2601):b.land(x,z,x,z,63+max(x,(2601-z)//3))
    def apron(x,z):
        return 63+min(x,5,(x+1)//4+max(0,abs(z-3233)-5)//4)
    for z in range(3212,3255):
        for x in range(19):
            b.land(x,z,x,z,apron(x,z))
    road=set()
    for (x,z),(u,v) in zip(turns,turns[1:]):
        n=max(abs(u-x),abs(v-z))
        for j in range(n+1):
            a=x+round((u-x)*j/n)
            c=z+round((v-z)*j/n)
            r=min(3,1+a//9)
            road.update((a+i,c+k) for i in range(-r,r+1) for k in range(-r,r+1) if i*i+k*k<=r*r+1)
    for x,z in sorted(road):
        if 689<=x<=703 or x>=727 or (x>=725 and z<2867) or (x,z) in wet:continue
        if 366<=x<=418 and abs(z-3080)<=3:continue
        b.set(x,apron(x,z) if x<19 else 68,z,earth(x,z))
    # 在西端土路每换一级处垫半石，两侧仍留自然土坡。
    for x in range(1,20):
        for z in range(3232,3235):
            y=apron(x,z)
            b.set(x,y,z,earth(x,z))
            if x%4==2:b.set(x,y+1,z,'andesite_slab[type=bottom]')
    # 宽河桥上提两格。两道排桩夹出十九格明水，横枋在桩顶，不在河床铺底。
    for x in range(366,419):
        j=abs(x-392)
        for z in range(3077,3084):
            k=abs(z-3080)
            if j>=17:
                b.fill(x,66,z,x,68,z,'andesite' if j==17 else 'dirt')
                b.set(x,68,z,earth(x,z))
                if j<=24:b.set(x,69,z,'andesite_slab[type=bottom]' if j>=23 else 'andesite')
                if j<=20:b.set(x,70,z,'spruce_slab[type=bottom]' if j>=19 else 'spruce_planks')
            else:
                if k in (0,2):b.set(x,69,z,'spruce_log[axis=x]')
                b.set(x,70,z,'spruce_planks' if k!=3 else 'dark_oak_log[axis=x]')
                if j==10:
                    b.set(x,68,z,'dark_oak_log[axis=z]')
                    if k in (0,2):b.fill(x,62,z,x,67,z,'spruce_log[axis=y]')
            if k==3 and j<=18:
                b.set(x,71,z,'dark_oak_log[axis=y]' if j in (18,15,10,5,0) else 'spruce_slab[type=bottom]')
    # 两端见短框，作低木跨。中间院西一道仅路水相交，压低作覆土过沟。
    for x0,z0,width in ((53,3235,5),(596,2915,5),(696,2884,4)):
        for x in range(x0-width-2,x0+width+3):
            for z in range(z0-3,z0+4):
                k=abs(z-z0)
                if abs(x-x0)<=width:
                    if x0==596:b.set(x,67,z,'andesite')
                    elif k in (0,2):b.set(x,67,z,'spruce_log[axis=x]')
                elif x0!=696 or abs(x-x0)==width+1:
                    b.set(x,67,z,'andesite')
                b.set(x,68,z,earth(x,z) if x0==596 else 'spruce_planks' if k!=3 else 'dark_oak_log[axis=x]')
                if k==3 and x0!=596:
                    b.set(x,69,z,'dark_oak_log[axis=y]' if abs(x-x0)==width+1 else 'spruce_slab[type=bottom]')
    # 西南门前短断与墙脚收口分立。低覆土跨下旧沟照通，不另挂闸具。
    for x in range(616,623):
        for z in range(2567,2588):
            if 2572<=z<=2582:b.set(x,67,z,'andesite')
            elif 2570<=z<=2584:b.fill(x,66,z,x,67,z,'andesite')
            b.set(x,68,z,'coarse_dirt' if x in (616,622) else earth(x,z))
    # 旧路中轴止于 608,2555，短口略偏东，尽头只作一小段转肩。
    for z in range(2556,2567):
        a=608+round(11*(z-2556)/10)
        for x in range(a-2,a+3):b.set(x,68,z,earth(x,z))
    # 稳住西侧窄沟东唇的草肩，不把院外草地铺成新官道。
    for z in range(2588,2913):
        x=619-min(8,(z-2588)//2)
        b.land(x-1,z,x+1,z,68)


def _bank108(b):
    """藻园进水闸外东肩。样043-2、1196及1203东岸由直转横，收在原干岸。"""
    # 旧石嘴止于342,2512，转处三处土包高出一格。向东两列回收，不加水中支点。
    for x,z in ((344,2509),(344,2510),(343,2511)):
        b.set(x,68,z,'cave_air')
    for x,z,cap in (
        (344,2509,'andesite'),(344,2510,'gravel'),
        (343,2511,'polished_andesite'),(343,2512,'smooth_stone'),
        (344,2511,'andesite'),(344,2512,'polished_andesite'),
        (343,2513,'polished_andesite'),(344,2513,'andesite')):
        b.set(x,66,z,'stone' if x==344 else 'andesite')
        b.set(x,67,z,cap)
    # 转角最后半层收进横渠北岸。旧岸以下全留，绝不向水面写入。
    b.set(345,66,2513,'stone')
    b.set(345,67,2513,'andesite_slab')
    # R119 样1203进水口东折。三块旧石的基土止于石底，免回填盖过半阶。
    # 限原干岸，不以高位清空块触发水边自动补土。
    b.land(343,2513,345,2513,66)
    for z in (2511,2512):
        b.set(345,66,z,'andesite')
        b.set(345,67,z,'polished_andesite_stairs[facing=west]')
        # 合并总地形后干岸有覆土。沿两级踏石和西端石肩留出两格宽的净空。
        b.fill(343,68,z,362,68,z,'cave_air')
        b.fill(346,67,z,357+(z-2511),67,z,'cave_air')
        for x in range(346,358+(z-2511)):
            if x in ((346,347,348,349,350,354,355,356) if z==2511 else (347,348,349,355,356,357)):
                b.set(x,66,z,'grass_block')
        for x in range(359+(z-2511),363):
            b.set(x,67,z,'grass_block')
        # 只顺原坡折铺两道踏石。下道错一格，干滩中段保留土砾。
        b.set(358+(z-2511),67,z,'andesite_stairs[facing=east]')
        b.set(363,68,z,'andesite_stairs[facing=east]')
    # 踏石只在两端露头，接脚用邻滩原有的砾土，留下中间草带。
    for x,y,z,material in (
        (346,66,2512,'gravel'),(347,66,2511,'coarse_dirt'),
        (357,66,2511,'andesite'),(358,66,2512,'coarse_dirt'),
        (359,67,2511,'gravel'),(360,67,2512,'andesite'),
        (361,67,2512,'coarse_dirt'),(362,67,2511,'gravel'),
        (362,67,2512,'andesite')):
        b.set(x,y,z,material)


def _rf158_joints(b):
    """若帆之阁东院。样1203核房廊相接，木作依既有柱网收头，南屋、短厅均不题名。"""
    # _high 的末架被 _east 的厅基清掉。留厅基、上层瓦与三格过道，按原廊脚重接。
    for z in (191,195):
        b.set(2464,76,z,'spruce_fence')
        b.set(2464,80,z,'dark_oak_log[axis=x]')
        b.set(2465,76,z,'smooth_stone')
        for y in range(77,80):
            b.set(2465,y,z,'stripped_dark_oak_log')
        for x in (2464,2465):
            b.set(x,81,z,'deepslate_tile_slab')
            b.set(x,81,190 if z==191 else 196,'deepslate_tiles')
        # 两山顺枋均接到横梁下。短托向廊柱收，不落新门扇。
        for x,side in ((2466,'west'),(2480,'east')):
            b.set(x,80,z,'dark_oak_log[axis=x]')
            b.set(x,79,z,'spruce_stairs[half=top,facing='+side+']')
    for z in range(190,197):
        b.set(2465,80,z,'stripped_spruce_log[axis=z]')

    # 溪北横屋东山原有双窗。保留中梃、玻璃、石槛、东北角柱与折墙。
    for z in (223,227):
        for y in range(72,75):
            b.set(2437,y,z,'stripped_mangrove_log')
    for z in range(223,228):
        b.set(2437,75,z,'stripped_spruce_log[axis=z]')

    # 轩东短阶两旁已有门柱，承檐挑头止在阶前。墙门脊下搭在四道短梁上。
    for z in (218,222):
        for x in (2530,2531):
            b.set(x,77,z,'dark_oak_log[axis=x]')
        b.set(2531,78,z,'spruce_log[axis=x]')
        b.set(2530,76,z,'spruce_stairs[half=top,facing=west]')
    for z in range(208,217):
        b.set(2548,76,z,'dark_oak_log[axis=z]')
    for z,side in ((211,'north'),(213,'south')):
        for x in (2546,2550):
            b.set(x,73,z,'spruce_stairs[half=top,facing='+side+']')


def _ruofan_east_joint116(b):
    """样1203，东短厅向轩北转折。收去两套廊架相叠的当道柱，不动厅、轩柱网。"""
    # 爬山廊走 Z192..194，南折廊走 X2500..2502。把后者的西头柱归到栏尾与山石相接的内角。
    for y in range(71,75):
        b.set(2499,y,195,b.get(2499,y,193))
        b.set(2499,y,193,'air')
    # 原顺枋向北接到檐枋。两面短托头收在原梁下，台面、屋脊和檐高不变。
    b.set(2499,75,192,'dark_oak_log[axis=z]')
    b.set(2499,74,194,'spruce_stairs[half=top,facing=south]')
    b.set(2500,74,195,'spruce_stairs[half=top,facing=west]')


def _saddle109(b):
    """湛虚翠轩门后，北埂南侧留一处低鞍。只整理重算地面后横在草径上的两排土脊。"""
    # 样1203与图6-22只定北埂、东石和溪口次序。保留埂身，不立新门，不贯通铺路。
    # 两端同为脚面69，中央三列归到旧土面。两边土脊各收半层，沿斜坡错一格。
    for x,z,bed in ((2542,169,'coarse_dirt'),(2543,169,'gravel'),
                    (2543,170,'coarse_dirt'),(2544,170,'gravel')):
        b.set(x,68,z,bed)
        b.set(x,69,z,'cave_air')
    for x,z in ((2541,169),(2545,170)):
        b.set(x,68,z,'andesite')
        b.set(x,69,z,'andesite_slab')
    # 总装后主路至西侧草径均为脚高69。保留两列路沿，弯道南面的坡口另接三列半级。
    for z in (179,180):
        b.set(2556,68,z,'andesite')
        b.set(2556,69,z,'air')


def _shunmutian121(b):
    """样1203，紫碧山房东、汇芳书院北。图心是顺木天，平桥东西对渡。"""
    cx,cz=748,316
    def put(i,y,j,mat):
        b.set(cx+i,y,cz+j,mat)
    def post(i,j,start,end,mat):
        b.fill(cx+i,start,cz+j,cx+i,end,cz+j,mat)
    def turns(i,j):
        return ((i,j),(-j,i),(-i,-j),(j,-i))
    def ring(i,j,r,k):
        return max(abs(i),abs(j))<=r and abs(i)+abs(j)<=r+k
    def border(i,j,r,k):
        return ring(i,j,r,k) and not ring(i,j,r-1,k-1)
    # 干心随样图补足四面下阶的落脚。按行放坡，保留原北汊、南汊，西田东田均不移。
    shore={}
    for j in range(-23,24):
        half=6 if abs(j)==23 else 9 if abs(j)==22 else min(23,32-abs(j),round(23.5*(1-(j/22.)**2)**.40))
        shore[j]=half
        b.land(cx-half,cz+j,cx+half,cz+j,68)
        for i in range(-half,half+1):
            a,t=max(abs(i),abs(j)),min(abs(i),abs(j))
            h=(3*i+11*j+i*j)%17
            lip=abs(i)==half or abs(j)==23 or (abs(j)>=15 and abs(i)>=half-1)
            post(i,j,61,65,'stone' if lip else 'dirt')
            post(i,j,66,67,('mossy_cobblestone' if h<4 else 'andesite') if lip else 'dirt')
            put(i,68,j,('gravel' if h<7 else 'tuff') if lip else 'grass_block')
            post(i,j,69,90,'air')
            if t<=3 or border(i,j,17,7) or border(i,j,16,7):
                put(i,68,j,'andesite' if h<6 else 'stone')
            if border(i,j,19,8) and t>4:
                put(i,69,j,'stone_bricks')
                put(i,70,j,'polished_andesite_slab')
            if ring(i,j,13,5):
                post(i,j,69,71,'stone_bricks')
                if border(i,j,13,5):
                    put(i,69,j,'polished_andesite')
                    put(i,71,j,'andesite')
                put(i,72,j,'smooth_stone' if border(i,j,13,5) else
                    'polished_andesite' if border(i,j,8,3) or border(i,j,4,2) else 'stone')
            elif t<=4 and a<=21:
                # 四面各八道半级，宽七格。两边垂带同坡。
                rise=22-a
                y=68+rise//2
                if y>68:post(i,j,69,y,'stone_bricks')
                put(i,y,j,'polished_andesite' if t==4 else 'smooth_stone')
                if t==4 or rise%2:
                    put(i,y+1,j,('polished_andesite' if rise%2 else 'polished_andesite_slab') if t==4 else 'smooth_stone_slab')
    # 只圈定原水中的两格护边，避免低台把岸线自动外扩成一圈土肩。
    for j in range(-25,26):
        if j in shore:
            for sign in (-1,1):
                out=max(shore.get(j+k,0) for k in range(-2,3))+2
                b.water(cx+sign*(shore[j]+1),cz+j,cx+sign*out,cz+j)
        else:
            width=shore[23 if j>0 else -23]+2 if abs(j)==25 else shore[22 if j>0 else -22]+2
            b.water(cx-width,cz+j,cx+width,cz+j)
    # 八个支角柱和十六个方柱，明间宽。旧影能辨檐下彩枋与上层窗棂，内柱、格心、灯位推拟。
    outside=[p for u in ((11,5),(11,-5),(11,3),(11,-3),(10,6),(6,10)) for p in turns(*u)]
    inside=[p for k in (3,-3) for p in turns(8,k)]
    for i,j in outside+inside:
        inner=(i,j) in inside
        put(i,73,j,'chiseled_stone_bricks' if inner or min(abs(i),abs(j))==5 else 'polished_andesite')
        post(i,j,74,85 if inner else 79,'stripped_mangrove_log' if inner or min(abs(i),abs(j))==5 else 'mangrove_planks')
    for i in range(-14,15):
        for j in range(-14,15):
            a,t=max(abs(i),abs(j)),min(abs(i),abs(j))
            if not ring(i,j,14,6):continue
            if border(i,j,11,5):
                put(i,79,j,'dark_oak_planks' if (i,j) in outside else 'cyan_terracotta')
                put(i,80,j,'dark_prismarine')
            if (a==11 and t in (2,4)) or (a,t)==(9,7):
                put(i,78,j,'dark_oak_fence')
            if border(i,j,8,3):
                post(i,j,80,83,'dark_oak_planks')
                put(i,84,j,'dark_prismarine')
                put(i,85,j,'stripped_mangrove_log' if (i,j) in inside else 'dark_oak_fence')
                put(i,86,j,'warped_planks' if t%3 else 'dark_prismarine')
                put(i,87,j,'dark_oak_planks')
            if ring(i,j,8,3):
                put(i,87,j,'dark_prismarine' if border(i,j,6,2) or border(i,j,8,3) else 'spruce_planks')
            # 两道瓦坡各以八条垂脊分面。坡底用整木承接半瓦，逐角起翘。
            d=max(a,(a+t)*.70710678)
            rib=abs(t-.41421356*a)<.54
            for r,k,y0 in ((14,6,81),(10,4,88)):
                if not ring(i,j,r,k) or (r==14 and ring(i,j,8,3)):continue
                q=max(0,r-d)
                lift=round(2*(q*(.23 if r==14 else .27)+q*q*(.045 if r==14 else .038)))
                if rib:lift+=1+(q<1.5)
                y=y0+lift//2
                post(i,j,y0,y,'spruce_planks' if (i+j)%2 else 'dark_oak_planks')
                mat='polished_blackstone' if rib else 'deepslate_tiles'
                put(i,y,j,mat)
                if lift%2:put(i,y+1,j,'polished_blackstone_slab' if rib else 'deepslate_tile_slab')
            if border(i,j,14,6):
                put(i,80,j,'dark_oak_slab[type=top]' if (i+j)%2 else 'spruce_slab[type=top]')
            if border(i,j,10,4):
                put(i,87,j,'dark_oak_slab[type=top]')
    for i,j in outside:
        for u,v in turns(1,0):
            put(i+u,80,j+v,'dark_prismarine')
        put(i,80,j,'stripped_dark_oak_log')
    # 旧影两檐间见横格，上下槛之间留窄棂，檐下各面明间出一道格心。
    for a in range(-2,3):
        for i,j in turns(11,a):
            put(i,79,j,'dark_oak_fence')
        for i,j in turns(8,a):
            put(i,86,j,'dark_oak_fence')
            put(i,84,j,'stripped_dark_oak_log[axis=x]' if abs(j)==8 else 'stripped_dark_oak_log[axis=z]')
    for i,j in turns(5,5):
        put(i,86,j,'dark_oak_fence')
        put(i,85,j,'lantern[hanging=true]')
    for i,j in turns(9,0):
        put(i,80,j,'dark_oak_planks')
        put(i,79,j,'lantern[hanging=true]')
    for i,j in turns(1,0):
        put(i,95,j,'polished_blackstone_slab')
    for y,cap in enumerate(('polished_blackstone','chiseled_stone_bricks','polished_blackstone_wall','gold_block','polished_blackstone_wall'),95):
        put(0,y,0,cap)

    # 样1203与1196同示东西平跨和西端南北短跨，石梁分段及桥边压条仅取构造示意。
    # 每列原水单独锁定，避免低桥板参与总装的补岸。下穿水路居中，不在水中加整列墙。
    def cross(east,axis,half,lo,hi,head,tail,ends,seats):
        def pos(l,t):return (l,axis+t) if east else (axis+t,l)
        for t in range(-half,half+1):
            a,c=ends[t+half]
            b.water(*pos(a,t),*pos(c,t))
            for l in range(lo,hi+1):
                x,z=pos(l,t)
                if not east and l>c:
                    continue
                if not east and l>=337:
                    # 南岸旧石路脚高67。末四格在水面以上收两级，不立横墙。
                    if l>=339:b.set(x,66,z,'stone_brick_slab[type=top]')
                    if l<339:b.set(x,67,z,'stone_brick_slab[type=top]')
                    if l==337:b.set(x,68,z,'smooth_stone_slab')
                    if l==339:b.set(x,67,z,'smooth_stone_slab')
                    if abs(t)==half:
                        b.set(x,68 if l<=338 else 67,z,'polished_andesite' if l%2 and l!=341 else 'polished_andesite_slab')
                    continue
                dry=l<a or l>c
                rail=abs(t)==half and head<=l<=tail
                if dry:
                    b.fill(x,65,z,x,67,z,'andesite' if l in (a-1,c+1) else 'dirt')
                elif l in seats:
                    if abs(t)<=half-2:b.fill(x,61,z,x,66,z,'stone')
                    b.set(x,67,z,'polished_andesite')
                elif l in (a,c):
                    b.set(x,67,z,'polished_andesite_slab[type=top]')
                b.set(x,68,z,'polished_andesite' if rail or l in (head,tail) else
                      'stone' if l in seats or dry else 'smooth_stone')
                b.fill(x,69,z,x,74,z,'air')
                if rail:
                    b.set(x,69,z,'stone_bricks' if l in (head,tail) or l in seats else 'stone_brick_slab')
                    if l in (head,tail):b.set(x,70,z,'polished_andesite_slab')
    cross(True,cz,3,699,725,703,724,[(703,724)]*2+[(704,724)]*5,(710,718))
    cross(True,cz,3,771,813,772,806,[(772,801),(772,803),(772,804)]+[(772,805)]*4,(778,785,792,799))
    cross(False,310,2,310,341,320,336,[(321,340)]*2+[(321,341)]*3,(327,335))
    # 锚定落桥处沿岸原面。低案只用下盘原有路格，向东西不加一级门槛。
    for x in range(306,315):
        b.land(x,341 if x<310 else 342,x,343,66)
    # 锁桥旁两格原水，以免转角外扩。限定在试装原水域，不引入新水口。
    for z in (311,312,320,321):
        b.water(703 if z<313 else 704,z,724,z)
        b.water(772,z,801 if z<313 else 805,z)
    for x in (306,307,313,314):
        b.water(x,321 if x==307 else 322,x,340 if x<310 else 341)


def _zibi_west121(b):
    """样1203、1704的西头隔墙三屋。西首屋后短段原位保留，续墙另见溪南补段。"""
    # 依旧岗坡逐段收分，根入山脚。在临溪宫门之南，旧图未能坐实门位，保持墙身连续。
    for x in range(100,186):
        h=69 if x<108 else 70 if x<115 or x>177 else 71
        b.land(x,392,x,392,h)
        b.fill(x,69,392,x,h+1,392,'andesite')
        b.fill(x,h+2,392,x,h+4,392,'white_terracotta')
        b.set(x,h+5,392,'stone_bricks')
        b.set(x,h+6,392,'deepslate_tile_slab')
    def room(cx,z,cols,front):
        a,c=cx+cols[0],cx+cols[-1]
        # 山脚屋共用一道台明。北列朝溪，南列向南，门窗分格是按短线密度推定。
        for x in range(a-1,c+2):
            for j in range(-5,6):
                b.land(x,z+j,x,z+j,71)
                b.fill(x,69,z+j,x,71,z+j,'andesite' if x in (a-1,c+1) or abs(j)==5 else 'dirt')
                b.set(x,72,z+j,'stone_bricks' if abs(j)==5 or x in (a-1,c+1) else 'andesite')
                b.fill(x,73,z+j,x,83,z+j,'air')
        for i in range(a,c+1):
            for j in (-4,4):
                v=z+j*front
                if i-cx in cols:
                    b.fill(i,73,v,i,78,v,'stripped_dark_oak_log')
                elif j<0:
                    b.fill(i,73,v,i,77,v,'white_terracotta')
                    b.set(i,73,v,'stone_bricks')
                elif abs(i-cx)>1:
                    b.fill(i,73,v,i,74,v,'stone_bricks')
                    b.fill(i,75,v,i,76,v,'spruce_fence')
                    b.set(i,77,v,'stripped_spruce_log[axis=x]')
                else:
                    b.set(i,77,v,'dark_oak_planks')
                b.set(i,78,v,'dark_oak_log[axis=x]')
        for x in (a,c):
            b.fill(x,73,z-3,x,78,z+3,'white_terracotta')
            b.fill(x,73,z-3,x,73,z+3,'stone_bricks')
            for j in range(-3,4):b.fill(x,78,z+j,x,80-abs(j)//2,z+j,'andesite')
        for i in cols:
            b.fill(cx+i,78,z-4,cx+i,78,z+4,'spruce_log[axis=z]')
        for j in range(-6,7):
            y=81-abs(j)//2
            b.fill(a-1,y,z+j,c+1,y,z+j,'deepslate_tiles')
            if abs(j)%2==0:b.fill(a-1,y+1,z+j,c+1,y+1,z+j,'deepslate_tile_slab')
            if abs(j)==6:b.fill(a-1,y-1,z+j,c+1,y-1,z+j,'spruce_slab[type=top]')
        b.fill(a-1,82,z,c+1,82,z,'polished_blackstone_slab')
        for x in (a-1,c+1):b.set(x,82,z,'polished_blackstone')
        b.fill(cx,78,z+3*front,cx,78,z+4*front,'dark_oak_log[axis=z]')
        b.set(cx,77,z+3*front,'lantern[hanging=true]')
        for i in range(-2,3):
            for j in range(6,10):
                v=z+front*j
                b.land(cx+i,v,cx+i,v,71)
                b.fill(cx+i,69,v,cx+i,71,v,'stone')
                b.fill(cx+i,72,v,cx+i,75,v,'air')
                if j==6:b.set(cx+i,72,v,'stone_brick_slab')
                if j in (6,7) and abs(i)==2:b.set(cx+i,72,v,'polished_andesite')
    room(115,381,(-10,-6,-2,2,6,10),-1)
    room(149,381,(-10,-6,-2,2,6,10),-1)
    room(120,410,(-8,-3,3,8),1)

    _zibi_bank130(b)


def _zibi_bank130(b):
    """溪南岗脚到安佑宫外河折弯。样1203、书00005462。用原坡作墙座，不在溪中筑复墙。"""
    edge='polished_andesite'
    grey='stone_bricks'
    tile='deepslate_tiles'
    lip='deepslate_tile_slab'
    lime='white_terracotta'
    post='stripped_spruce_log'
    # 西头到旧垣内檐下。X88–96 为原纵路，东侧让出旧观测点的斜视线，不加门楼。
    # 北面是南溪和山脚。东面止于墙南河身下折处，书院一段另管。
    for lo,hi,top in ((73,87,69),(186,190,70),(191,193,71),(194,202,72),
                      (203,205,71),(206,225,70),(226,285,69),(286,301,70),
                      (302,318,69),(319,323,70),(324,326,71),(327,331,72),
                      (332,350,73),(351,382,72),(383,409,71),(410,610,70)):
        # top 是墙边旧地上第一格。石脚落到土中，切勿把低脚下方留成空洞。
        b.land(lo,392,hi,392,68)
        for x in range(lo,hi+1):
            for y in range(69,top+2):
                b.set(x,y,392,('andesite','tuff','cobblestone','andesite','stone')[(x*3+y*7)%5])
            b.fill(x,top+2,392,x,top+4,392,lime)
            if x!=73:
                b.set(x,top+5,392,grey)
                b.set(x,top+6,392,lip)
    # 墙南小框。北面紧贴墙身，南向二格按样1203的中划。保留与水线之间的岸脚。
    b.land(408,393,420,400,71)
    b.fill(408,71,393,420,71,400,edge)
    b.fill(409,72,393,419,72,399,grey)
    b.fill(410,72,394,418,72,398,'spruce_planks')
    for x in (409,419):
        b.fill(x,73,394,x,73,398,grey)
        b.fill(x,74,394,x,77,398,lime)
    for z in (393,399):
        b.fill(409,77,z,419,77,z,'dark_oak_log[axis=x]')
        b.fill(409,76,z,419,76,z,'dark_oak_planks')
        for x in (409,414,419):
            b.set(x,72,z,'smooth_stone')
            b.fill(x,73,z,x,76,z,post)
            b.fill(x,77,394,x,77,398,'spruce_log[axis=z]')
        for x in (410,411,412,413,415,416,417,418):
            if z==399 and x in (415,416,417):continue
            b.set(x,73,z,grey)
            b.fill(x,74,z,x,75,z,lime if z==393 else 'white_stained_glass_pane')
    for x in (411,416):
        b.set(x,77,396,'spruce_planks')
        b.set(x,76,396,'lantern[hanging=true]')
    for i in range(-4,5):
        z=396+i
        y=80-abs(i)//2
        if abs(i)==4:b.fill(409,77,z,419,77,z,'spruce_slab[type=top]')
        if y>78:b.fill(409,y-1,z,419,y-1,z,'spruce_planks')
        if y>79:
            for x in (409,419):b.set(x,78,z,lime)
        mat=tile if not i or i%2 else 'deepslate_tile_stairs[facing='+('north' if i>0 else 'south')+']'
        b.fill(409,y,z,419,y,z,mat)
        for x in (409,419):b.set(x,y,z,tile)
    b.fill(408,81,396,420,81,396,lip)
    # 岸坡从屋前向东折。阶只到原来高地，水边保留泥石过渡。
    b.land(410,401,422,401,70)
    b.fill(415,72,400,417,72,400,'stone_brick_stairs[facing=north]')
    b.fill(415,71,401,416,71,401,'stone_brick_stairs[facing=north]')
    b.set(417,71,401,edge)
    b.land(415,402,416,402,69)
    b.land(415,403,416,404,68)
    b.fill(415,70,402,416,70,402,'stone_brick_stairs[facing=north]')
    b.fill(415,69,403,416,69,403,'stone_brick_stairs[facing=north]')
    b.set(418,71,401,'stone_brick_stairs[facing=west]')
    b.land(423,401,441,401,70)
    b.land(442,401,451,401,69)
    b.set(442,70,401,'stone_slab')
    # 三屋的旧附坡在山水重算后成单列土脊。侧阶只托原前踏，不动木构和原有台明。
    for x0,z0,way in ((112,372,-1),(152,372,1),(117,418,-1)):
        for n in range(3):
            x=x0+n*way
            for z in (z0,z0+1):
                b.land(x,z,x,z,68)
                if n<2:b.fill(x,69,z,x,70-n,z,'andesite')
                b.set(x,71-n,z,'stone_brick_stairs[facing='+('east' if way==-1 else 'west')+']')
    # 石脚分别顺接到横坡。原两列门前的草汀不作连续砖道。
    b.land(97,371,164,371,68)
    b.land(100,418,114,418,68)
    # 临水旧案 Z353 凸成三格高的薄片，收回原低地。山嘴外露石顺实际坡向。
    b.land(247,353,265,353,68)
    for x,z,h in ((240,356,70),(241,356,70),(242,356,69),(241,357,70),(242,357,70),
                  (243,357,69),(244,357,69),(246,359,69),(247,359,69),(248,359,69)):
        b.land(x,z,x,z,68)
        b.fill(x,69,z,x,h,z,'andesite' if (x+z)%3 else 'tuff')
        if (x,z) in ((241,356),(243,357),(246,359)):b.set(x,h+1,z,'andesite_slab')
    # 桥南绕过岗东，屋前原坡仅四道整级。沿两条相邻等高线分别留半步。
    for z,lower,east in ((373,222,257),(374,224,256)):
        for x,u,y in ((164,169,68),(170,175,69),(176,lower-1,70),
                      (lower,east-1,69),(east,265,68)):
            b.land(x,z,u,z,y)
        for x,y in ((169,69),(175,70),(lower,70),(east,69)):
            b.set(x,y,z,'andesite_slab' if x%2 else 'stone_slab')
    # 保留原有山肩。依 studyH 高程逐级叠到实测草面，防止新墙和路侧的自动退坡切掉旧岗脚。
    # 每项为地面方块高、西、北、东、南。只取露出平地的部分，后列的内圈高一级。
    for y,x,z,u,v in (
        (69,164,369,260,369),(69,164,370,259,370),(69,164,378,265,379),(69,169,371,258,371),
        (69,170,372,257,372),(69,170,375,265,377),(69,186,385,215,388),(69,186,396,210,396),
        (69,188,389,215,389),(69,188,395,210,395),(69,189,390,215,391),(69,189,393,215,393),
        (69,189,394,210,394),(69,319,386,407,391),(69,319,393,407,400),(69,319,401,341,401),
        (69,348,401,407,401),(69,407,402,407,402),(70,176,369,254,369),(70,176,370,217,370),
        (70,176,371,220,371),(70,176,372,221,372),(70,176,375,224,375),(70,176,376,225,376),
        (70,186,385,215,386),(70,189,387,212,387),(70,190,377,226,377),(70,190,388,206,388),
        (70,191,389,205,391),(70,191,393,205,395),(70,193,378,228,378),(70,195,379,228,379),
        (70,198,396,199,396),(70,222,370,253,370),(70,242,371,252,371),(70,243,372,251,372),
        (70,319,399,407,399),(70,321,398,407,398),(70,322,397,407,397),(70,323,396,407,396),
        (70,324,391,401,391),(70,324,393,407,395),(70,325,390,392,390),(70,326,389,370,389),
        (70,329,388,357,388),(70,330,387,349,387),(70,351,400,407,400),(70,373,389,374,389),
        (71,191,386,199,386),(71,192,387,200,387),(71,193,388,201,388),(71,193,389,202,391),
        (71,195,393,195,393),(71,198,393,202,393),(71,204,375,205,375),(71,204,376,206,376),
        (71,204,377,208,377),(71,204,378,209,378),(71,205,379,209,379),(71,243,369,250,369),
        (71,244,370,249,370),(71,325,398,330,398),(71,326,393,396,393),(71,326,394,402,394),
        (71,326,395,407,397),(71,329,391,369,391),(71,331,390,355,390),(71,332,389,348,389),
        (71,349,398,362,398),(71,366,398,407,398),(72,195,389,197,389),(72,329,394,360,394),
        (72,329,395,359,395),(72,329,396,358,396),(72,331,393,353,393),(72,367,394,368,394),
        (72,380,395,381,395),(72,384,396,398,396),(72,389,395,389,395),(72,394,397,407,397),
    ):
        b.land(x,z,u,v,y)
    # 原桥南下的干地和南屋前的岸头都沿旧高程，折处留出脚位。
    b.land(264,371,313,371,68)
    b.land(313,353,313,370,68)
    b.land(164,372,164,372,68)
    b.land(264,372,264,372,68)
    b.land(451,395,451,400,69)
    b.land(452,395,610,395,69)
