"""三园山水与御路。所有折点以《圆明园平面图》原始图像素给出。
基础折线从平面图取得。本园另叠合586第111页相对高程，三园剖面仍属复原设计。
"""
from pathlib import Path
import cv2, numpy as np
from stage import W,L,arrays,data,CACHE,ZONES,zonefile
from voxel import P
from enclosure import YMY,CCY,QCY,WALLS,GATES
from hydro import water_mask
from foundation import coverage
from blockstates import *
cv2.setNumThreads(4)
# 轴线宽度（图像素）、拟定山脊相对平地的高度（方块）、控制点。断开山口和行船视线。
CRESTS=[
 # 图90藻园外缘山形，西侧窄岭和池后东北山腰。
 (5,12,[(95,831),(96,844),(91,863),(89,877),(90,891),(92,899)]),
 (6,10,[(132,843),(125,849),(121,859),(122,870)]),
 (5,8,[(131,850),(135,864),(133,875)]),
 (3,7,[(103,905),(117,906),(129,905),(138,906)]),
 # 西大墙内长垄、山高水长校场西界、月地云居夹峙
 (10,17,[(101,399),(100,466),(111,515),(109,572),(107,630),(106,689),(106,769),(107,830),(99,851)]),
 (9,11,[(122,502),(139,518),(160,508),(185,478),(196,431)]),
 (8,12,[(122,575),(142,569),(173,569),(186,581)]),
 (11,13,[(134,672),(163,671),(183,653),(202,656),(214,676),(195,692)]),
 (11,11,[(131,841),(129,790),(126,740),(132,692)]),
 (8,10,[(196,699),(186,716),(191,739),(187,767),(197,797),(199,845),(195,881)]),
 (10,10,[(236,772),(248,824),(244,872),(255,902)]),
 (8,9,[(273,851),(275,825),(279,804),(273,784)]),
 # 鸿慈永祜、日天琳宇、濂溪乐处、武陵春色
 (7,10,[(200,456),(210,439),(209,416)]),
 (7,9,[(216,467),(240,463),(261,449),(270,432)]),
 (8,14,[(186,487),(176,508),(178,533),(190,555)]),
 (6,12,[(190,550),(216,561),(239,557),(252,551)]),
 (7,13,[(250,575),(239,602),(235,639),(246,654)]),
 (8,10,[(302,559),(318,565),(330,590),(335,621),(324,644)]),
 (7,12,[(290,487),(285,511),(291,533),(314,543)]),
 (8,11,[(352,459),(365,480),(370,504),(358,532)]),
 (8,11,[(347,559),(342,583),(352,624),(359,640)]),
 (8,12,[(270,663),(292,650),(317,657),(337,652)]),
 # 后湖九洲间的屏障，寿山与各院局部小山由分区处理
 (7,10,[(332,717),(344,694),(338,669)]),
 (6,12,[(357,697),(350,681),(356,656),(380,654),(388,664)]),
 (6,13,[(394,657),(411,659),(423,677),(423,702)]),
 (6,12,[(435,658),(457,642),(476,656),(489,679)]),
 (6,7,[(316,746),(335,754),(336,770)]),
 (6,8,[(452,756),(459,772),(473,778),(489,765)]),
 (6,11,[(498,840),(506,813),(502,773),(508,746),(505,718),(499,688)]),
 (6,11,[(264,905),(289,903),(321,904),(343,889)]),
 (7,7,[(303,840),(327,843),(347,852)]),
 # 田舍、水木明瑟和买卖街边界
 (6,8,[(390,510),(403,502),(421,506)]),
 (7,9,[(401,537),(424,547),(442,549),(464,554)]),
 (7,8,[(465,477),(469,502),(468,530)]),
 (7,12,[(491,455),(488,485),(487,524),(495,538)]),
 (7,9,[(383,638),(407,638),(434,636),(466,639)]),
 (6,10,[(459,606),(463,579),(485,567)]),
 (5,8,[(516,694),(525,683),(550,679),(569,682)]),
 (6,9,[(517,817),(512,793),(512,763),(514,714)]),
 # 北远山村、三潭与福海北岸
 (6,9,[(492,395),(516,389),(548,392),(565,395)]),
 (6,8,[(578,396),(619,394),(637,391)]),
 (7,13,[(574,422),(582,456),(574,497),(580,534)]),
 (9,14,[(598,420),(623,425),(637,449),(631,477),(611,504)]),
 (8,11,[(653,402),(660,409),(659,433),(658,453)]),
 (7,12,[(689,454),(706,453),(719,464)]),
 (7,15,[(747,452),(771,447),(785,454),(809,458),(824,473)]),
 (6,10,[(778,398),(799,387),(835,391)]),
 (6,11,[(823,421),(827,443),(840,463)]),
 (9,13,[(886,504),(896,474),(900,453)]),
 # 环福海东西南水夹山，分脊控制开合、夹景
 (7,16,[(612,508),(605,528),(610,566),(601,595),(599,617)]),
 (8,13,[(604,621),(610,655),(595,671),(595,709),(601,737),(617,757)]),
 (8,13,[(620,754),(648,753),(674,758),(704,767),(724,764)]),
 (6,10,[(739,771),(762,766),(783,765),(802,756)]),
 (7,11,[(813,754),(840,745),(865,737),(873,709)]),
 (8,15,[(871,692),(883,666),(877,642),(889,614),(883,595)]),
 (7,11,[(887,593),(881,566),(877,535),(863,511)]),
 # 长春园的湖间分隔、岸线
 (7,14,[(937,511),(933,546),(930,588),(938,621),(933,663),(947,699),(936,736),(949,766)]),
 (6,9,[(965,506),(995,507),(1018,515),(1036,534)]),
 (6,11,[(1045,548),(1048,585),(1058,612),(1062,665),(1053,691)]),
 (6,12,[(1091,602),(1116,600),(1145,602),(1169,611)]),
 (6,11,[(1162,634),(1170,664),(1174,711),(1195,733)]),
 (7,12,[(1100,735),(1126,728),(1156,726)]),
 (6,12,[(1207,511),(1211,539),(1201,576),(1216,606)]),
 (7,13,[(1321,492),(1317,541),(1319,592),(1315,636)]),
 (8,10,[(1266,625),(1242,638),(1217,633),(1202,641)]),
 (7,11,[(1263,675),(1273,699),(1278,728),(1253,750)]),
 (7,11,[(1275,780),(1304,785),(1319,806)]),
 # 绮春园源出数园，叠山密度随水系而变
 (6,9,[(769,858),(782,836),(801,831),(808,855)]),
 (7,13,[(835,877),(824,861),(833,827),(851,816)]),
 (6,9,[(885,817),(913,816),(942,816),(956,821)]),
 (7,13,[(991,829),(1006,844),(1000,870),(1000,897),(991,914)]),
 # 588文件13和151。各道土山分开起伏，夹河东另有长春园门西夹地山包。
 (5,9,[(1060,819),(1068,818),(1071,823),(1070,828)]),
 (5,9,[(1085,840),(1090,850),(1091,868),(1090,881),(1088,895),(1088,910)]),
 (4,8,[(1071,927),(1075,938),(1076,947),(1076,957)]),
 (6,11,[(1107,808),(1109,802),(1116,799),(1129,798),(1139,800),(1144,805),(1145,815)]),
 (4,8,[(1107,806),(1107,814),(1109,820),(1113,822),(1123,821),(1133,822),(1137,821)]),
 (7,10,[(840,945),(840,969),(861,989),(889,984)]),
 (7,13,[(969,927),(967,960),(981,982),(968,1006)]),
 (7,11,[(972,1065),(977,1032),(1001,980),(1028,977),(1079,977)]),
 (5,8,[(1076,978),(1077,984),(1074,991)]),
 (5,9,[(1097,1022),(1099,1031),(1097,1041),(1095,1051),(1102,1053),(1104,1049)]),
 (5,9,[(1112,1077),(1118,1080),(1124,1087),(1125,1098)]),
 (4,7,[(1062,1114),(1080,1113),(1105,1114),(1121,1111),(1127,1109)]),
 (6,9,[(769,944),(757,967),(746,993),(755,1015),(752,1041)]),
 (7,11,[(823,933),(831,969),(819,998),(806,1019)]),
 (7,9,[(854,1017),(866,1034),(856,1052)]),
 (7,12,[(777,1208),(818,1166),(838,1154),(864,1135)]),
 (5,8,[(655,1180),(667,1169),(689,1174),(715,1164)]),
 (6,10,[(602,984),(628,990),(653,989),(688,994),(723,990)]),
 (5,8,[(659,917),(674,918),(690,932)])
]
# 确定尺度后按总图大路、图咏山口和院门绘出路网。小径于交接时加细。
WAYS=[
 (9,[(91,328),(547,334),(560,326),(580,334),(622,335),(634,328.5),(648,326),(665,325.25),(682,325.25),(712,329),(726,339),(744,343),(760,342),(783,341),(801,342),(822,337),(904,339)]),
 (7,[(82,326),(89,411),(89,583),(90,721),(85,879),(85,902),(98,907)]),
 (7,[(87,437),(114,438),(119,456),(143,463),(149,455)]),
 (8,[(88,898),(98,901),(119,905),(143,903),(224,903),(268,902),(328,909),(361,908)]),
 (7,[(587,824),(612,824),(614,871),(631,888),(635,920)]),
 (6,[(858,780),(860,795),(860,806),(866,812),(866,824)]),
 (5,[(1036,792),(1039.5,796),(1039.5,806),(1039.5,817),(1035,819)]),
 (7,[(417,910),(465,913),(499,914),(580,913),(586,851),(587,784),(617,783),(713,784),(774,786),(855,785),(902,788),(902,667),(904,606),(904,370)]),
 (9,[(110,353),(133,373),(171,380),(227,382),(269,381),(302,383),(341,384),(409,388),(478,391),(503,397),(554,397),(605,400),(653,399),(697,397),(755,397),(795,395),(838,394),(900,396)]),
 (6,[(149,474),(143,486),(179,490),(203,478),(241,477),(270,485),(285,478),(299,443),(321,443)]),
 (6,[(180,625),(207,631),(228,653),(237,695),(227,711),(218,739),(221,769),(221,861),(216,889),(216,926)]),
 (5,[(214,650),(250,643),(271,645),(294,644),(323,644),(341,644),(359,643),(382,644),(408,644),(436,640),(475,638),(518,646)]),
 (6,[(335,819),(331,804),(321,793),(298,787),(278,788),(275,758),(286,736),(290,734),(293,731),(295.5,727),(298,725)]),
 # 杏花春馆东口、南岸点路随样028-1另绘。去掉穿湖斜线截在两岸的碎段。
 (6,[(340,795),(344,781),(391,789),(431,787),(443,785),(457,788),(488,786),(503,770)]),
 (6,[(332,846),(359,844),(414,846),(443,850),(460,846),(491,837),(509,844),(529,844),(577,848)]),
 (7,[(478,857),(485,827),(489,806),(501,786),(502,739),(491,692),(486,670),(499,651),(517,640),(546,638),(568,641),(577,649)]),
 (7,[(323,548),(338,531),(355,542)]),
 # 样1081、1196、1203。北岸绕山根到稻香亭北口，东岸循岸到田东桥。
 # 不再把一条斜线穿过水面、田块和两片岸嘴。路宽、弯折依坡度推拟。
 (4,[(355,542),(359.5,543.5),(368,544),(377,544),(386,543.75),(392,544.75),(394.25,545.25),(394.25,547.5)]),
 (4,[(394.25,545.5),(396.25,543.5),(398.5,539),(401.5,536.25),(405.5,532.75),(408,532.75),(408,537)]),
 (4,[(490.25,580.5),(491.25,580.5),(492,577.25),(492.25,571.5),(492.75,566),(494,564.25),(497,562.75),(499,559.75),(500.25,557.25),(502.5,556),(507.5,556)]),
 (6,[(544,537),(542,553),(537,580),(542,590),(555,601)]),
 (5,[(358,381),(373,390),(386,414),(391,445),(421,448),(448,446),(483,451),(498,448),(534,447)]),
 (5,[(398,529),(422,511),(440,486),(438,452)]),
 (7,[(558,325),(558,359),(561,400),(561,418),(543,432)]),
 (5,[(570,548),(585,546),(600,556),(618,550),(625,523),(643,500),(671,475),(691,469),(718,469),(748,467),(770,464),(797,466),(827,479),(848,500)]),
 (5,[(612,545),(621,575),(612,607),(614,634),(615,667),(612,704),(608,726),(627,745),(664,747),(691,754),(726,758),(765,755),(795,752),(820,745),(857,726),(868,698),(875,663),(876,622),(875,592),(873,551),(863,519)]),
 (5,[(607,689),(597,697),(592,720),(581,755),(583,797)]),
 (6,[(867,673),(889,659),(899,606),(900,599),(936,599),(939,635)]),
 (6,[(901,407),(913,409),(925,407),(939,414),(951,423)]),
 (7,[(924,778),(952,781),(987,775),(1025,776),(1069,775),(1086,750),(1109,738),(1124,721),(1126,697)]),
 (5,[(924,758),(924,709),(935,689),(939,658),(937,596),(940,526),(941,502)]),
 (6,[(960,471),(971,487),(1003,492),(1043,502),(1093,490),(1134,489),(1177,482),(1226,479),(1264,479),(1313,480),(1325,506),(1322,640),(1316,682),(1321,734),(1315,787),(1309,833)]),
 (6,[(1173,826),(1175,856),(1175,878),(1204,891),(1221,919),(1195,920),(1171,920)]),
 (6,[(864,813),(910,811),(951,812),(998,813),(1014,811),(1028,807),(1033,807)]),
 (6,[(1026,1113),(1026,1154),(957,1158),(894,1162),(892,1125)]),
 # 东园靠墙留山脚。路止于闸前，水汊之间无图证桥，不穿水、不削主脊。
 (3,[(1045,809),(1052.5,809),(1060.5,810.5),(1071,810.5),(1074,813.5),(1075,822),
     (1077,831),(1081,837),(1093,843),(1096,854),(1095,883),(1094,902),
     (1093,920),(1095,937),(1099,959),(1102,981),(1104,1001),(1105,1012),(1105.5,1016)]),
 (3,[(1057,1117),(1069,1116),(1089,1114),(1107,1114),(1125,1112),(1127,1106),(1128,1100)]),
 (6,[(778,1214),(802,1193),(825,1168),(865,1142),(893,1136)]),
 # 南墙内外各自通到院口。南侧从城关踏道外绕行，不在榭南池上续画一条路。
 (5,[(659,1055),(670,1054),(719,1051),(734,1068),(734,1163),(714,1199)]),
 (3,[(637,1048),(641,1051),(644,1051)]),
 (5,[(620,966),(649,965),(684,969),(733,959)]),
 (5,[(744,955),(769,940),(797,929),(833,938),(851,936),(892,936),(918,937),(938,948)]),
 (5,[(754,908),(776,916),(812,908),(824,879),(815,855)]),
 # 样001-1 宫前石路北缘四十五丈，路心 Z=2961。两翼接至朝房南侧。
 (6,[(246,1027),(310,1028.25),(339.75,1028.25)]),
 (6,[(436.25,1028.25),(483,1028.25),(511,1018),(537,1015),(579,1028)]),
 # 南栅无通道。沿栅外东缘下至两片扇面湖间的堤道，不从照壁或水中穿行。
 (6,[(439,1028.25),(434,1066),(433.5,1085),(441.5,1100),(446.75,1108),(458,1124),(469,1140),(482.5,1160),(496,1180),(500,1187),(518,1194),(576,1197),(622,1192)]),
 (5,[(322,1200),(320,1134),(314,1030),(308,951),(314,916)]),
]
def points(pts):return np.asarray([P(u,v)for u,v in pts],np.int32)
def polyline(dst,pts,v,width=1):cv2.polylines(dst,[points(pts)],False,v,int(width),cv2.LINE_8)
def polygon(dst,pts,v):cv2.fillPoly(dst,[points(pts)],v)
def noise(seed,period,shape=(L,W)):
    rng=np.random.default_rng(seed)
    return cv2.resize(rng.standard_normal((max(2,shape[0]//period),max(2,shape[1]//period)),dtype=np.float32),(shape[1],shape[0]),interpolation=cv2.INTER_CUBIC)
def dt(a):return cv2.distanceTransform(np.asarray(a,np.uint8),cv2.DIST_L2,5)
def disk(n):return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n*2+1,)*2)
def widen(a,r):return cv2.dilate(np.asarray(a,np.uint8),disk(r)).astype(bool)
def ridges():
    out=np.zeros((L,W),'f')
    for width,ht,pts in CRESTS:
        p=points(pts)
        radius=int(width*7)
        x,z=np.maximum(p.min(0)-radius-1,0)
        X,Z=np.minimum(p.max(0)+radius+2,[W,L])
        zone=np.ones((Z-z,X-x),'u1')
        cv2.polylines(zone,[(p-[x,z]).astype('i4')],False,0,1)
        profile=np.maximum(0,1-(dt(zone)/radius)**1.65)**1.9
        np.maximum(out[z:Z,x:X],profile*ht,out=out[z:Z,x:X])
    return out
def _east_river66(wet):
    """分清夹河与园内水口。先撤旧图东夹门一侧的折笔，再按新图要点校两岸。
    茜园门东上端为夹墙内细渠，不穿已校的岸门，北部墙外水带比南段窄。
    """
    x,z=3900,2016
    target=wet[z:3440,x:4440]
    t=target.astype('u1')
    def poly(pts,v=1,w=None):
        p=np.asarray(pts,'i4')-(np.int32([x,z]))
        if w is None:cv2.fillPoly(t,[p],v)
        else:cv2.polylines(t,[p],False,v,w)
    poly([(4066,2055),(4244,2055),(4250,2508),(4245,2532),(4196,2538),
          (4198,2570),(4250,2583),(4266,3042),(4342,3105),(4297,3144),
          (4261,3122),(4232,3110),(4210,3095),(4189,2614),(4146,2556),
          (4112,2224),(4066,2120)],0)
    # 夹河北部弯肩。两处外水交汇的扩展面和狭长支渠均保留。
    poly([(3927,2067),(4046,2067),(4065,2070),(4073,2082),(4079,2138),(4083,2166),
          (4092,2184),(4120,2194),(4145,2206),(4158,2230)],1,5)
    poly([(4157,2223),(4159,2292),(4159,2430),(4165,2498),(4174,2528),
          (4194,2540),(4226,2545),(4229,2574),(4200,2596),(4187,2628),
          (4188,2660),(4194,2696),(4202,2754),(4212,2888),(4216,2985),
          (4222,3059),(4227,3082),(4243,3096),(4271,3101),(4297,3116),
          (4308,3142)],1,13)
    poly([(4164,2491),(4167,2515),(4178,2531),(4206,2538),(4236,2542),(4275,2546),
          (4275,2570),(4234,2574),(4214,2586),(4199,2606),(4194,2636),
          (4192,2661),(4181,2663),(4177,2640),(4169,2606),(4164,2567)])
    # 北窄南宽的夹河，二孔闸前有内凹的迎水岸，五孔闸前西岸骤转。
    poly([(4175,2606),(4186,2624),(4198,2672),(4208,2708),(4214,2787),(4222,2862),
          (4228,2930),(4234,3006),(4240,3058),(4249,3074),(4282,3092),(4301,3107),
          (4310,3139),(4298,3144),(4282,3120),(4268,3115),(4226,3112),(4211,3101),
          (4209,3085),(4203,3048),(4194,2956),(4188,2910),(4184,2814),
          (4174,2750),(4166,2656),(4163,2625)])
    # 两闸内水都通西汊。校正末端的梭形滩，不让海床抬成阻水的门槛。
    poly([(4136,2912),(4173,2918),(4183,2915),(4198,2909),(4201,2936),
          (4186,2929),(4173,2926),(4158,2926),(4146,2921)])
    poly([(4150,2913),(4164,2919),(4171,2922),(4186,2922),(4194,2922)],1,7)
    poly([(4168,3087),(4183,3090),(4195,3090),(4211,3086),(4225,3091),
          (4224,3107),(4216,3110),(4202,3111),(4187,3110),(4174,3118),(4164,3119)])
    # 收去原水面在五孔闸左下两侧的溢角，保留南端内湖间的窄汊。
    poly([(4175,3075),(4201,3071),(4201,3088),(4180,3088),(4167,3084)],0)
    poly([(4177,3112),(4209,3112),(4209,3140),(4177,3138)],0)
    # 南岬北岸与西汊的内凹线，消去先前把整块矩形当河面的折角。
    poly([(4130,3149),(4132,3136),(4138,3129),(4149,3124),
          (4162,3124),(4174,3121),(4182,3110),(4202,3113),(4193,3130),
          (4184,3139),(4143,3150),(4131,3158)],0)
    poly([(4166,3116),(4179,3113),(4183,3113),(4171,3122),(4154,3124)],1)
    target[:]=t>0

def _east_hill66(terr,wet,boundary):
    # 叠山围着三处小屋，方亭落山腰。仅在连片干地抬起局部台顶，保留内河、门洞和低墙。
    for x,z,r,s,h in ((4137,2959,6,7,75),(4098,3037,5,7,69),(4251,3174,6,7,70)):
        u,v=x-30,z-30
        box=np.s_[v:v+61,u:u+61]
        a=terr[box]
        Z,X=np.ogrid[-30:31,-30:31]
        d=np.hypot(np.maximum(0,abs(Z)-s),np.maximum(0,abs(X)-r))
        band=(~wet[box])&(boundary[box]==0)&(d<=19)
        a[band]=np.maximum(a[band],(h-.47*d)[band])
        a[d==0]=h

def shore_rocks62(name,x,y,z,i):
    import json
    # 只扣除本轮补入的石、阶、台边。房基、旧柱与桥桩仍按原法起坡。
    from groundscape import D
    rows=json.loads((D/'bank-stones62.json').read_bytes())[name]
    coords=np.asarray(rows,dtype=np.int32)
    left,low,bottom=coords.min(axis=0)
    right,high,top=coords.max(axis=0)
    mask=(x>=left)&(x<=right)&(y>=low)&(y<=high)&(z>=bottom)&(z<=top)&(i!=0)
    ids=np.nonzero(mask)[0];points=set(map(tuple,rows))
    mask[ids]=[(xx,yy,zz)in points for xx,yy,zz in zip(x[ids],y[ids],z[ids])]
    assert mask.sum()==len(points)==len(rows),(name,len(points),mask.sum())
    return mask

def terrace63(name,x,y,z,i):
    import json
    # 横屋近坡的地石、夹道边墙及厢房补件依原地形安放，避免再把它们整片算入地基。
    from groundscape import D
    rows=json.loads((D/'terrace63.json').read_bytes())[name]
    coords=np.asarray(rows,dtype=np.int32)
    left,low,bottom=coords.min(axis=0)
    right,high,top=coords.max(axis=0)
    mask=(x>=left)&(x<=right)&(y>=low)&(y<=high)&(z>=bottom)&(z<=top)&(i!=0)
    ids=np.nonzero(mask)[0];points=set(map(tuple,rows))
    mask[ids]=[(xx,yy,zz)in points for xx,yy,zz in zip(x[ids],y[ids],z[ids])]
    assert mask.sum()==len(points)==len(rows),(name,len(points),mask.sum())
    return mask

def skirts64(name,x,y,z,i):
    import json
    # 长春仙馆堤岸、慈云普护老山石、广育宫外山脚、静碧堂南山及别有洞天的桥肩按原地形接缝。
    from groundscape import D
    rows=json.loads((D/'skirts64.json').read_bytes())[name]
    coords=np.asarray(rows,dtype=np.int32)
    left,low,bottom=coords.min(axis=0)
    right,high,top=coords.max(axis=0)
    mask=(x>=left)&(x<=right)&(y>=low)&(y<=high)&(z>=bottom)&(z<=top)&(i!=0)
    ids=np.nonzero(mask)[0];points=set(map(tuple,rows))
    mask[ids]=[(xx,yy,zz)in points for xx,yy,zz in zip(x[ids],y[ids],z[ids])]
    assert mask.sum()==len(points)==len(rows),(name,len(points),mask.sum())
    return mask

def masks(zones):
    wet=water_mask()
    import outlet, zaoyuan
    outlet.add_water(wet)
    zaoyuan.add_water(wet)
    _east_river66(wet)
    # 夹河从东西两门下过，两支纵水止于横沟，不再让水隔墙探入北面的夹道。
    wet[2030:2106,2750:2810]=False
    wet[2030:2099,2975:3020]=False
    # 西渠在船坞中取直。坞南转向东南入水，西岸先入，东岸接回弧形湖岬。
    wet[2150:2204,2986:3013]=False
    window=wet[2140:2226,2979:3035]
    delta=window.astype('u1')
    cv2.fillPoly(delta,[np.int32([(2991,2144),(3002,2144),(3006,2156),(3005,2197),
        (3010,2201),(3021,2207),(3023,2216),(3011,2224),(3001,2219),(2995,2214),
        (2993,2206),(2993,2199),(2993,2161)])-np.int32([2979,2140])],1)
    window[:]=delta>0
    import partition66
    partition66.tip(wet)
    import hanhui67
    hanhui67.ponds(wet)
    occ=np.zeros((L,W),'u1')
    foot=occ.copy()
    plane=occ.copy()
    custom=occ.copy()
    piers=occ.copy()
    built=occ.copy()
    dots=[]
    for name in zones:
        m=data(name)
        for x,z,X,Z,y in m['land']:
            plane[max(z,0):Z+1,max(x,0):X+1]=y
        for x,z,X,Z in m['water']:
            custom[max(z,0):Z+1,max(x,0):X+1]=1
        x,y,z,i=arrays(name)
        occupied=i!=0
        if name=='fuhai':
            # 东溪横屋前的两片坡石顺冈叠放。将它们计作屋基会压平山脚和原有石踏。
            scatter=occupied&(x>=3265)&(x<=3292)&(z>=1932)&(z<=1947)
            assert scatter.sum()==135 and len(set(zip(x[scatter],z[scatter])))==38
            occupied &= ~scatter
        if name in ('enclosure','changchun','fuhai','north'):
            occupied &= ~shore_rocks62(name,x,y,z,i)
        if name in ('fuhai','enclosure','qichun','west'):
            occupied &= ~terrace63(name,x,y,z,i)
        if name in ('lake','fuhai','changchun'):
            occupied &= ~skirts64(name,x,y,z,i)
        occ[z[occupied],x[occupied]]=1
        core=occupied&(y>=68)&(y<=69)
        foot[z[core],x[core]]=1
        pier=occupied&(y<=64)
        piers[z[pier],x[pier]]=1
        low=occupied&(y<=72)
        built[z[low],x[low]]=1
        dots.extend(m['marks'])
    if "lake" in zones:
        # 池东水面改正后，按已登记三格铺面的实际标高压坡，半级另于路面工序铺上。
        from roadgrade import apricot
        for (x,z),(h,j,half)in apricot().items():
            if x!=1083 or z<1659:
                assert not custom[z,x]
                plane[z,x]=h
    if 'north' in zones and 'enclosure' in zones:
        # 安澜园北水小屿。只在这块范围内让分区逐排指定的土岸
        # 盖过早先整片水色。桥下、其余水汊及环屿水面各从原指定。
        patch=np.s_[273:286,2660:2683]
        mound=plane[patch]
        claim=(mound>=66)&(mound<=68)
        assert [int((mound==h).sum())for h in (66,67,68)]==[62,68,63]
        assert custom[patch][claim].all()
        custom[patch][claim]=0
    wetlands=custom.astype(bool)
    wet[(plane!=0)]=False
    # 塔基、门道以下填土。桥下与河中柱脚依据分区明确指定的水面优先保留。
    solidfoot=(foot>0)&(piers==0)
    # 水上低桥面的外扩范围会在跨板两侧制造悬空土带。只收回原水中由
    # 水面内的投影产生的补岸；不改分区点名的陆地、低层实体与岸桥端。
    from bankfringe import separate
    def documentary(d):
        np.savez_compressed(CACHE/'bank-fringe.npz',**d)
        print('低桥外缘还水',int(d['gained'].sum()),'其中收尖',d['shrink'].tolist(),flush=True)
    dryfeet=separate(wet,wetlands,solidfoot & (~wet | (dt(wet)<9)),built!=0,widen,documentary if len(zones)==9 else None)
    wet[dryfeet]=False
    wet[wetlands]=True
    if set(ZONES).issubset(zones) and 'enclosure' in zones:
        sx,sz,_,_,bank=shore60()
        assert not np.any(plane[sz[bank],sx[bank]]>0)
        wet[sz[bank],sx[bank]]=True
    garden=np.zeros_like(occ)
    for area in [YMY,CCY,QCY]:polygon(garden,area,1)
    polygon(garden,[(320,907),(450,907),(464,1022),(541,1080),(546,1196),(301,1202),(286,1090)],2)
    # 宫外扇面湖与三园外围渠道，接缝与园墙相邻处铺地到 68。
    boundary=np.zeros_like(occ)
    from enclosure import built_segments59
    for p in built_segments59():polyline(boundary,p,1,8)
    # 西北切换墙轴时把原位置的平地压线同时收回。
    boundary[86:116,116:661]=0
    from enclosure import PAIRS66
    for path in PAIRS66.values():
        cv2.polylines(boundary,[np.int32(path)],False,1,5)
    paths=np.zeros_like(occ)
    for width,pts in WAYS:polyline(paths,pts,width,width)
    # 太平村南角沿斜边过门。斜墙两侧各有一条山径，在偏南的一处小门相通。
    # 旧路径朝北直撞墙心并在纵水两岸断开。形状按样086-4的山脚及门屋推拟。
    for width,trace in [
        (5,[(2200,2144),(2200,2258),(2208,2332),(2264,2400),(2276,2460),(2276,2527),(2260,2553),(2260,2589),(2258,2620),(2258,2642),(2282,2642)]),
        (3,[(2282,2642),(2282,2616),(2299,2616),(2312,2616),(2314,2574),(2318,2538),(2322,2515),(2311,2515)]),
        (4,[(3089,2190),(3099,2177),(3129,2143),(3178,2090),(3184,2083)]),
        (3,[(3072,2087),(3072,2092),(3096,2100),(3126,2108),(3138,2102),(3158,2082)]),
        (3,[(3020,2182),(3056,2162),(3080,2143),(3101,2143),(3096,2100)]),
        (3,[(3020,2182),(3048,2199),(3075,2202)]),
        (3,[(3101,2143),(3101,2163),(3105,2163),(3112,2163)]),
        (3,[(3179,2090),(3206,2090)])]:
        cv2.polylines(paths,[np.int32(trace)],False,width,width)
    # 长春园大宫门西土山缺口至三座横房。横接坡下，不开墙门。
    polyline(paths,[(1116.75,813),(1136.25,813),(1140.25,814),(1143.25,817.75),
                    (1147,818.25),(1150.5,815),(1151.25,785),(1150.5,779)],3,3)
    # 岛上窄径与墙根、闸台、坡下屋相接。树石间的土路为步行推拟。
    polyline(paths,[(1105,1021),(1106,1025),(1105,1034),(1100,1037),(1093,1040),(1091,1047)],3,3)
    polyline(paths,[(1103,1075),(1105,1074),(1110,1074),(1120,1076),(1125.5,1080)],3,3)
    # 城门桥头和门内踏步。
    for _,u,v,f,w in GATES:
        if f in 'ns':polyline(paths,[(u,v-8),(u,v+8)],6,7)
        else:polyline(paths,[(u-8,v),(u+8,v)],6,7)
    field=np.zeros_like(occ)
    for p in outlet.RICE:polygon(field,p,1)
    for p in [[(143,345),(246,343),(250,370),(154,367)],[(326,343),(487,342),(451,358),(366,362),(325,373)],[(306,399),(392,398),(397,431),(374,440),(302,429)],[(359,419),(385,416),(390,446),(361,444)],[(398,413),(485,414),(486,452),(452,458),(396,451)],[(447,465),(475,468),(476,537),(448,541)],[(399,559),(472,555),(485,581),(447,600),(405,588)]]:
        polygon(field,p,1)
    pasture=np.zeros_like(occ)
    polygon(pasture,[(137,701),(166,692),(208,693),(208,861),(199,899),(156,899),(137,868)],1)
    field[(wet)|(occ>0)]=0
    paths[wet]=0
    protected=(occ!=0)|(plane>0)|(boundary>0)|(field>0)|(pasture!=0)
    flexible=(paths>0)&~widen(occ,2)
    paths[~flexible]=0
    # 四个接口收至三格桥面与石级。只准取紧邻木作的非建筑旱地。
    for x,z,X,Z in ((1320,1034,1322,1035),(1706,1169,1709,1171),(1375,994,1377,997),(1770,1071,1773,1073)):
        tie=np.s_[z:Z+1,x:X+1]
        out=(occ[tie]==0)&~wet[tie]
        paths[tie][out]=6
    for x,X in ((1095,1103),(1490,1498)):
        tie=np.s_[2958:2965,x:X]
        paths[tie][(occ[tie]==0)&~wet[tie]]=6
    return wet,occ,foot,plane,wetlands,garden,boundary,paths,field,pasture,protected,dots
def _ramps67(terr,occ,plane,wet,paths,boundary):
    """西桥石踏延至思永斋，接秀清村夹岸房。局部按原台阶标高收坡，不将整条山脊切平。"""
    strips=[
      # 一头接流香渚的桥东石坪，一头接工字殿西北阶。湖边狭处保留山体。
      (3,[(3585,1546,68),(3592,1551,68),(3600,1559,69),(3613,1572,69),
          (3625,1584,70),(3638,1585,70),(3657,1585,71),(3662,1585,71),
          (3676,1585,68),(3697,1585,68)]),
      # 秀清村门南横列房。沿既有步道落到松风萝月一线。
      (3,[(3194,2091,68),(3194,2100,68),(3208,2100,68),(3208,2139,68),(3212,2139,68)]),
      # 金鳌坊西南至单槽船坞。图上有堤，细路和纵坡按实地块面推拟。
      (3,[[1853,1881,68],[1853,1896,68],[1850,1920,68],[1849,1950,69],[1847,1978,69],[1843,2010,68],[1840,2038,68],[1837,2063,70],[1835,2086,72],[1837,2104,73],[1841,2120,73],[1847,2133,72],[1851,2144,72],[1856,2153,71],[1861,2166,69],[1860,2186,69]])]
    for width,pts in strips:
        X,Z=np.array(pts).T[:2]
        a,c=int(min(X))-12,int(min(Z))-12
        u,v=int(max(X))+13,int(max(Z))+13
        sl=np.s_[c:v,a:u]
        z,x=np.ogrid[c:v,a:u]
        buf=np.full((v-c,u-a),9999.0,'f');q=np.zeros_like(buf)
        for (i,j,h),(k,l,g)in zip(pts,pts[1:]):
            r=np.clip(((x-i)*(k-i)+(z-j)*(l-j))/((k-i)**2+(l-j)**2),0,1)
            d=np.hypot(x-(i+r*(k-i)),z-(j+r*(l-j)))
            keep=d<buf;q[keep]=(h+(g-h)*r)[keep];buf[keep]=d[keep]
        valid=(occ[sl]==0)&(plane[sl]==0)&~wet[sl]&(boundary[sl]==0)
        road=(buf<=width/2+.15)&valid
        # 只在桥前空地把新石道铺到旧石道相邻一列。既有桥、门与建筑不参与改坡。
        buffer=np.clip((8-buf)/6,0,1)
        if a>3400 or a<1900:
            ok=valid&(buf<8)
            terr[sl][ok]=(q*buffer+terr[sl]*(1.-buffer))[ok]
        else:
            road&=np.abs(terr[sl]-q)<=1.25
            terr[sl][road]=q[road]
        paths[sl][road]=np.maximum(3 if a<1900 else 6,paths[sl][road])
        print('缓坡接路',pts[0],int(road.sum()),flush=True)

def shore60():
    # 原低岸的岩脚标高与石性。仅保留经对读的低滩、短阶坡肩及被新压脚自动拓宽的旧水线。
    from groundscape import D
    import json
    raw=json.loads((D/'shore60.json').read_text('utf8'))
    samples=np.array([pt for line in raw.values()for pt in line],dtype=np.int32)
    x,z,h,r,w=samples.T
    assert len(x)==1242 and (w==1).sum()==109
    assert ((h<65)==(w==1)).all() and len(set(zip(x,z)))==len(x)
    return x,z,h,r.astype(bool),w.astype(bool)

def terrain(zones,report=True):
    wet,occ,foot,plane,pond,garden,boundary,paths,field,pasture,protected,marks=masks(zones)
    if report:print('Water',wet.sum(),'Buildings',occ.sum(),'Roads',np.count_nonzero(paths),'Fields',field.sum(),flush=True)
    firm=dt(~protected)
    inland=dt(~wet)
    depth=dt(wet)
    park=dt((garden==0)&~wet&~protected&(paths==0))
    profile=ridges()
    n=noise(740,63)*.65+noise(1720,27)*.32+noise(191,10)*.11
    lumps=np.minimum(firm/20,1)*np.minimum(inland/23,1)
    farmland=(field!=0)|(pasture!=0)
    # 衔接成台、整地带、山口与路面，保证围墙、阶下和门前为平地。
    terr=68-5*np.clip((park-8)/65,0,1)
    # Faint variations outside the walls soften the transition to the game's flat world.
    # Never raise the edges of the file above the adjoining continuation terrain.
    rim=np.minimum(np.arange(W),np.arange(W)[::-1])[None,:]
    edge=np.minimum(rim,np.minimum(np.arange(L),np.arange(L)[::-1])[:,None])
    fall=np.minimum(1,np.clip(edge-8,0,None)/72)*np.clip(park/82,0,1)
    terr+=(np.maximum(0,n+.21)*1.34*np.maximum(0,1-park/340)*fall).astype('f')
    terr-=np.maximum(0,2.45-inland*.23)*np.minimum(1,firm/4)
    ripple=np.clip(n*1.15+.42,-.58,1.9)*(garden==1)
    crest=np.maximum(0,profile*(1+n*.18)+ripple)
    terrace=np.minimum(np.minimum(crest*lumps,np.maximum(0,firm-2)*.49),inland*.5)
    pathdist=dt(paths==0)
    terr+=np.minimum(terrace,1.3+pathdist*.4)
    terr[farmland]=68
    terr[plane>0]=plane[plane>0]
    terr[(foot>0)&~wet]=68
    terr[(boundary>0)&~wet]=68
    _east_hill66(terr,wet,boundary)
    if 'west' in zones:
        # 刘猛将军庙西北三间旁，保持旧西大道的等高带。院侧两阶向山腰渐次抬起。
        sl=np.s_[920:947,89:139]
        zz,xx=np.ogrid[920:947,89:139]
        ramp=np.minimum(73,70+np.maximum(0,(xx-102)*.18))
        edges=np.maximum(0,np.maximum(94-xx,xx-132))+np.maximum(0,np.maximum(926-zz,zz-940))
        fall=np.maximum(0,np.maximum(933-zz,zz-934))*.48
        permitted=(plane[sl]==0)&~wet[sl]&(foot[sl]==0)&(boundary[sl]==0)
        target=np.maximum(70,ramp-fall)-.45*edges
        terr[sl][permitted]=np.maximum(terr[sl],target)[permitted]
    # 紫碧山房南溪短桥。只在南岸路带沿既有水边台地渐升。
    if 'enclosure' in zones:
        for z,left,right,a in ((341,302,309,302),(342,302,321,302),(343,302,321,302),(344,298,321,307),(345,302,321,310)):
            assert not np.any(wet[z,left:right+1])
            for x in range(left,right+1):
                t=67 if x<a else 66
                assert plane[z,x] in (0,t)
                terr[z,x]=t

    if 'changchun' in zones:
        # 露石不应触发堆土埋阶。沿旧有干岸依等高带留出近水低路，保留贴墙的高岸。
        for left,right,z,h in ((4780,4781,2191,67),(4782,4785,2191,66),
                               (4780,4781,2192,67),(4782,4787,2192,66),
                               (4781,4782,2193,67),(4783,4788,2193,66),
                               (4781,4784,2194,67),(4785,4788,2194,66),
                               (4781,4787,2195,67),
                               (4847,4855,2191,66),(4847,4853,2192,66),
                               (4854,4865,2192,67),(4847,4850,2193,66),
                               (4851,4860,2193,67),(4844,4859,2194,67)):
            assert not wet[z,left:right+1].any()
            terr[z,left:right+1]=h
    import hanhui67
    hanhui67.horses(terr,occ,plane,wet,paths,boundary)
    _ramps67(terr,occ,plane,wet,paths,boundary)
    # 坡道在初铺之后接入，植栽也须为这些坡道留出让路距离。
    pathdist=dt(paths==0)
    platform=coverage(0,0,W,L)&~wet
    terr[platform]=np.maximum(65,terr[platform])
    # 水陆一体实心地形，湖床向岸边自然抬升。
    floor=64-np.minimum(7,depth*.123)+n*.65
    floor[pond]=np.maximum(61,floor[pond])
    terr[wet]=np.clip(floor[wet],56,64)
    if 'palace' in zones:
        from houtian138 import apply as bend138
        reach=bend138(terr,wet,inland,plane,paths,foot,pond,occ)
        if report:print('后天不老北河 增水、退水、接床、收坡、原踏',reach,flush=True)
    from groundscape import shape_ground
    relief=shape_ground(terr,wet,garden,firm,inland,paths,farmland,plane,occ,boundary,n,profile)
    if report:print('地势升降',relief['raised'],relief['cut'],relief['peak'],flush=True)
    height=np.clip(np.rint(terr),49,127).astype(np.uint8)
    if 'fuhai' in zones:
        # 坡度求完后把岩石列交还植被避让表。避免在原石脚内栽树。
        xx,yy,zz,ii=arrays('fuhai')
        mask=(ii!=0)&(xx>=3265)&(xx<=3292)&(zz>=1932)&(zz<=1947)
        occ[zz[mask],xx[mask]]=1
        foot[zz[mask],xx[mask]]=1
    for name in ('enclosure','changchun','fuhai','north'):
        if name in zones:
            xx,yy,zz,ii=arrays(name)
            mask=shore_rocks62(name,xx,yy,zz,ii)
            assert not wet[zz[mask],xx[mask]].any(),name
            occ[zz[mask],xx[mask]]=1
            # 岩石已按原坡脚坐实，不标房基。只为高于岩面且离地的台边补脚。
            if name != 'fuhai':
                high=mask&(yy>=68)
                foot[zz[high],xx[high]]=1
    # 单体后添的檐口、阶石不改坡度。植树时仍避开已有屋身及石脚。
    for name in ('fuhai','enclosure','qichun','west'):
        if name not in zones:continue
        xx,yy,zz,ii=arrays(name)
        pad=terrace63(name,xx,yy,zz,ii)
        assert not wet[zz[pad],xx[pad]].any()
        occ[zz[pad],xx[pad]]=1
    # 山石不改地形基面。植被阶段依真实叠石轮廓避让。
    for name in ('lake','fuhai','changchun'):
        if name not in zones:continue
        xx,yy,zz,ii=arrays(name)
        mask=skirts64(name,xx,yy,zz,ii)
        assert not wet[zz[mask],xx[mask]].any()
        occ[zz[mask],xx[mask]]=1
    # 仅在靠岸和岩层外露处安排叠石；不在山头随机散布建筑。
    rock=(((profile>=6)&(n>.5))|((inland<=5)&(n<-.13)))&(firm>1)&~wet&(paths==0)&~farmland
    # 仅以图示叠石斑附加露石，不把全园土山置换为石山。
    from groundscape import D
    with np.load(D/'relief588.npz')as item:
        rock|=item['stone']&(firm>2)&~wet&(paths==0)&~farmland&(inland>1)&(item['lines']==0)
    if set(ZONES).issubset(zones) and 'enclosure' in zones:
        sx,sz,ht,stone,bank=shore60()
        assert np.array_equal(wet[sz,sx],bank)
        height[sz,sx]=ht
        rock[sz,sx]=stone
    shade=np.clip(n*38+128,0,255).astype('u1')
    ground=dict(wet=wet,occ=occ!=0,foot=foot!=0,plane=plane,pond=pond,garden=garden,path=paths,field=field!=0,pasture=pasture!=0,rock=rock,height=height,shade=shade,firm=np.minimum(255,firm).astype('u1'),inland=np.minimum(255,inland).astype('u1'),buffer=np.minimum(255,park).astype('u1'),lane=np.minimum(255,pathdist).astype('u1'))
    from groundscape import apply_links
    apply_links(ground,paths,wet,occ,foot,field,pasture,boundary)
    import partition66
    partition66.avoid(ground)
    if report:print('Heights',height.min(),height.max(),'Shore rocks',rock.sum(),'Marks',len(marks),flush=True)
    return ground,marks
def preview(g,marks,filename):
    from PIL import Image,ImageDraw,ImageFont
    wet=g['wet']
    ht=g['height'].astype('f')
    canvas=np.empty((L,W,3),'u1')
    canvas[:]=[216,210,176]
    canvas[g['garden']==1]=[164,184,135]
    canvas[g['field']]=[211,200,106]
    canvas[g['pasture']]=[199,193,132]
    canvas[g['rock']]=[126,137,131]
    canvas[g['path']>0]=[243,219,171]
    canvas[wet]=[67,141,157]
    canvas[g['occ']]=[111,39,29]
    blur=cv2.GaussianBlur(ht,(11,11),2)
    relief=np.clip(1+.28*cv2.Sobel(blur,cv2.CV_32F,1,0)+.22*cv2.Sobel(blur,cv2.CV_32F,0,1)+.025*(ht-68),.57,1.35)
    ar=np.clip(canvas*relief[:,:,None],0,255).astype('u1')
    img=Image.fromarray(cv2.resize(ar,(W//3,L//3),interpolation=cv2.INTER_AREA))
    draw=ImageDraw.Draw(img)
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15)
    for name,x,y,z in marks:draw.text((x//3,z//3),name,font=font,anchor='mm',fill='#221c19',stroke_width=2,stroke_fill='#fff5db')
    img.save(filename)
if __name__=='__main__':
    names=[n for n in ('enclosure',*ZONES)if zonefile(n).exists()]
    print(names,flush=True)
    g,m=terrain(names)
    preview(g,m,CACHE/'survey.png')
