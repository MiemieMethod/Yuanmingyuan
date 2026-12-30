"""绮春园东、西路界墙。先算河床、山岭，取落地面，再随坡砌墙。
图册588文件100–102、样086-4、样091-5与咸丰五年添砌墙准底的题录。
沿岸短跨、砌体孔数与标高为转译，逐段核水，孔下不填料。"""
import numpy as np,cv2
from collections import Counter
from blockstates import NAME, WATER, AIR, sid
from voxel import B

def paths():
    from enclosure import DIVIDE66,_joint66
    from hanhui67 import lines
    return [(name,_joint66(line))for name,line in DIVIDE66.items()]+lines()

def _shape(wet,pts,on):
    x,z=map(min,zip(*pts));X,Z=map(max,zip(*pts))
    a=wet[z:Z+1,x:X+1]
    q=a.astype('u1')
    cv2.fillPoly(q,[np.int32(pts)-np.int32([x,z])],int(on))
    a[:]=q>0

def _isle(wet):
    # 旧线图把两道岸之间漏出的白区当成陆地。核对588图12、101北岛外侧无第二个狭长岛。
    _shape(wet,[(2972,2235),(3033,2235),(3052,2271),(3077,2342),(3093,2364),
                 (3110,2401),(3093,2417),(3067,2416),(3015,2398),(2982,2370),
                 (3004,2333),(3005,2307)],1)
    _shape(wet,[(2964,2240),(2985,2242),(2999,2252),(3023,2287),
                 (3036,2307),(3043,2332),(3039,2344),(3027,2350),
                 (3014,2347),(2995,2338),(2970,2333),(2958,2282)],0)
    # 岛南山嘴向东北挑出，外汊顺着夹岸方向入南口。
    _shape(wet,[(2969,2397),(2993,2380),(3007,2370),(3025,2366),(3043,2369),(3056,2376),
                 (3069,2390),(3090,2402),(3105,2405),(3084,2435),(3020,2440)],0)
    # 西湖的两股水相连；留出横向和纵向各一条过水。
    _shape(wet,[(3055,2364),(3057,2348),(3079,2320),(3103,2376),(3119,2403),
                (3102,2424),(3098,2440),(3087,2434),(3097,2413),(3098,2404),(3074,2394)],1)
    _shape(wet,[(2990,2356),(3015,2353),(3039,2345),(3052,2325),(3068,2357),
                (3065,2372),(3026,2363),(2998,2367)],1)

def _temple_water(wet):
    # 单桥正对正觉寺的轴线。样086-4、097-2、151和588的图版三均作双池缩颈，东端转入东河。
    # 旧自动线把北岸横切成一条扁沟，西首还余有三角陆斑。
    _shape(wet,[(3182,3012),(3391,3006),(3412,3041),(3438,3082),
                (3370,3090),(3193,3089),(3190,3065)],0)
    _shape(wet,[(3203,3044),(3221,3041),(3231,3035),(3256,3022),(3270,3020),(3282,3021),
                (3299,3029),(3309,3035),(3323,3035),(3336,3029),(3351,3025),(3368,3027),
                (3387,3038),(3397,3048),(3409,3052),(3427,3053),(3451,3060),
                (3451,3066),(3425,3065),(3406,3061),(3393,3060),(3376,3069),
                (3364,3074),(3348,3074),(3331,3069),(3323,3067),(3309,3067),(3294,3074),
                (3279,3077),(3261,3075),(3245,3071),(3226,3061),(3217,3057),(3206,3057)],1)
    _shape(wet,[(3157,3023),(3182,3029),(3195,3037),(3205,3043),(3214,3045),(3214,3056),
                (3200,3056),(3196,3065),(3198,3076),(3191,3078),(3171,3067),(3164,3057),
                (3149,3056)],1)
    # 西南缘依岛尖与东埠弧线收回。水下不留双三角薄地。
    _shape(wet,[(3154,3053),(3171,3058),(3184,3065),(3198,3073),(3203,3076),(3203,3087),
                (3199,3091),(3194,3092),(3171,3084),(3168,3064)],1)
    # 东嘴与东侧汊口分开，山足南缘留沟。水面上游宽，下游弯。
    _shape(wet,[(3356,3075),(3380,3069),(3395,3061),(3413,3062),(3436,3069),(3444,3084),
                (3446,3103),(3428,3103),(3387,3094)],0)
    _shape(wet,[(3390,3054),(3405,3053),(3454,3057),(3454,3065),(3403,3061),(3390,3058)],1)
    # 北首随水关抱弯，短房紧邻斜坡，依纸图修成陆地。门西留临水狭道。
    _shape(wet,[(3154,2862),(3168,2867),(3175,2880),(3179,2896),(3178,2910),(3172,2947),
                (3166,2987),(3167,3008),(3178,3024),(3186,3026),(3196,3025),(3204,3026),(3213,3032),
                (3219,3033),(3214,2897),(3180,2857)],0)
    # 墙口以下顺流，清理触岸的旧窄岸，让水连续到原湖。
    _shape(wet,[(3132,2857),(3140,2857),(3154,2862),(3168,2867),(3175,2880),(3179,2896),
                (3178,2910),(3172,2947),(3166,2987),(3148,2987),(3101,2939),(3126,2898)],1)

def tip(wet):
    _isle(wet)
    _temple_water(wet)
    # 改准底在会心处南侧画出细长山嘴，东西汊在嘴下方才合水。
    # 山嘴南面止在过水口西端，绝不堵住东西水道。
    a=wet[2340:2410,3064:3156]
    q=a.astype('u1')
    cv2.fillPoly(q,[np.array([(3093,2344),(3102,2344),(3112,2362),(3120,2378),
        (3125,2386),(3126,2393),(3120,2399),(3115,2394),(3104,2376),(3096,2353)],'i4')-np.int32([3064,2340])],0)
    a[:]=q>0
    # 山南入湖口。151的两弯在灰阶底图上只隔数像素，旧描线留下四格土堵。
    # 样086-4和卷首分界线下均有水；沟心与南北两弯衔接。
    wet[2845:2866,3132:3141]=True

    # 依石券中宽收束岸肩，桥面以下的旧自动补岸不再多出矩形半岛。
    a=wet[2768:2810,3042:3096];q=a.astype('u1')
    for z in range(2771,2807):
        r=3+round(max(0,abs(z-2788)-5)*.95)
        q[z-2768,:3066-3042-r]=0
        q[z-2768,3066-3042+r+1:]=0
        q[z-2768,3063-3042:3070-3042]=1
    a[:]=q>0

def avoid(ground):
    # 不改变土山。只在树木布置时把墙顶、山脊门楼、拱桥范围视作障碍。
    g=ground['firm']
    from hanhui67 import avoid as protect_west
    protect_west(ground)
    sub=g[2110:3140,2910:3272]
    a=np.ones_like(sub)
    for name,line in paths():
        cv2.polylines(a,[np.int32(line)-np.int32([2910,2110])],False,0,2)
    sub[:]=np.minimum(sub,cv2.distanceTransform(a,cv2.DIST_L2,5))

def road(b,pairs,w=3,stone='andesite'):
    from enclosure import _joint66
    # 取离路心最近一列作铺面。逐边校半级，避免斜路两段叠在一起形成整级。
    hmap={}
    for (x,z,h),(X,Z,H)in zip(pairs,pairs[1:]):
        line=_joint66([(x,z),(X,Z)])
        for j,(u,v)in enumerate(line):
            y=round(h*2+2*(H-h)*j/(len(line)-1))
            a=w//2 if z!=Z else 0
            e=w//2 if x!=X else 0
            for i in range(-a,a+1):
                for k in range(-e,e+1):
                    pt=(u+i,v+k)
                    target=(i*i+k*k,y)
                    if target<hmap.get(pt,(99,0)):hmap[pt]=target
    ys={c:t[1]for c,t in hmap.items()}
    for j in range(8):
        reshaped=ys.copy()
        for (u,v),h in ys.items():
            for p in ((u-1,v),(u+1,v),(u,v+1),(u,v-1)):
                if p in ys:reshaped[u,v]=min(reshaped[u,v],ys[p]+1)
        if reshaped==ys:break
        ys=reshaped
    else:raise ValueError('路坡半级未收敛')
    for (u,v),h in ys.items():
        y,half=divmod(h,2)
        b.land(u,v,u,v,y)
        b.set(u,y,v,stone if (u+v)%11 else 'polished_andesite')
        if half:b.set(u,y+1,v,'stone_brick_slab' if stone=='stone_bricks' else 'andesite_slab')

def port(b,x,z,y,r,house=False):
    """墙心南北向，门道向东。两扇开贴在东面。"""
    from timber import _Frame,_roof
    h=5  # 门楣底自台明起净高四格
    d=2 if house else 1
    t=_Frame(b,x,z,'e')
    t.f(-r-2,y,-d-2,r+2,y,d+2,'andesite')
    b.land(x-d-2,z-r-2,x+d+2,z+r+2,y)
    for u in range(-r-2,r+3):
        for j in range(-d,d+1):
            if abs(u)<r:
                t.s(u,y,j,'stone_bricks' if abs(j)==d else 'polished_andesite')
                t.f(u,y+1,j,u,y+h-1,j,'air')
            if abs(u)==r:
                t.s(u,y+1,j,'polished_andesite')
                t.f(u,y+2,j,u,y+h,j,'stripped_dark_oak_log' if abs(j)==d else 'mangrove_planks')
                if j>=0:t.s(u,y+3,j,t.beam('stripped_dark_oak_log',1))
                t.s(u,y+h+1,j,t.beam('dark_oak_log',1))
            elif abs(u)>r:
                t.f(u,y+1,j,u,y+2,j,'stone_bricks')
                t.f(u,y+3,j,u,y+h+1,j,'white_terracotta')
                t.s(u,y+h+1,j,t.beam('dark_oak_log',1))
        for j in (-d,0,d):t.s(u,y+h,j,t.beam('stripped_mangrove_log'))
        if abs(u)<r:t.f(u,y+h+1,-d,u,y+h+1,d,'spruce_planks')
    for s in (-1,1):
        for j in (-d,d):
            t.s(r*s,y+h,j,t.beam('dark_oak_log'))
            t.s(r*s,y+h+1,j+(1 if j>0 else -1),t.stairs('dark_oak',2 if j>0 else 0,True))
            t.s((r-1)*s,y+h-1,j,t.stairs('dark_oak',3 if s<0 else 1,True))
        if house:
            t.s((r+1)*s,y+2,d+1,'andesite_wall')
            t.s((r+1)*s,y+1,d+1,'polished_andesite')
            t.s(s*(r-1),y+h+1,d+1,'stripped_dark_oak_log')
    _roof(t,y+h+2,2*r+5,d*2+1,2 if house else 1,'gable','gray','service',(-r-2,-r,r,r+2))

def _cross(b,x,z,n,axis,r=2,timber=False):
    # 两端石踏，中跨承梁在面下一格。翼墙止在原岸，不向桥底铺砖。
    def p(i,j=0):
        return (x+i,z+j) if axis=='x'else(x+j,z+i)
    def s(i,j,h,m):
        a,c=p(i,j);b.set(a,h,c,m)
    def f(i,j,h,H,m):
        a,c=p(i,j);b.fill(a,h,c,a,H,c,m)
    x1,z1=p(3,-r-1);x2,z2=p(n-3,r+1)
    b.water(x1,z1,x2,z2)
    for i in range(n+1):
        d=min(i,n-i)
        if d<3:
            u,v=p(i,-r);U,V=p(i,r)
            b.land(u,v,U,V,68)
        for j in range(-r,r+1):
            if d<3:f(i,j,66,68,'stone_bricks')
            else:
                s(i,j,68,('stripped_spruce_log[axis='+axis+']')if timber else 'polished_andesite')
            if d<2:
                s(i,j,68,'polished_andesite');continue
            if d==2 and abs(j)<r:
                fac=('east' if i==2 else 'west')if axis=='x'else('south' if i==2 else 'north')
                s(i,j,69,'stone_brick_stairs[facing='+fac+']')
            else:s(i,j,69,'spruce_planks'if timber else 'smooth_stone')
            if abs(j)<r:continue
            if timber:
                s(i,j,70,'dark_oak_fence')
                if d in (3,10):
                    s(i,j,70,'stripped_dark_oak_log')
                    s(i,j,71,'dark_oak_slab')
            else:
                s(i,j,70,'stone_brick_wall')
                if d in (3,9):
                    s(i,j,70,'andesite');s(i,j,71,'smooth_stone_slab')
            if (timber and d==10) or (not timber and d==9):
                f(i,j,60,65,'stone_bricks')
                f(i,j,66,67,'stripped_spruce_log'if timber else 'smooth_stone')
                for k in range(-r,r+1):
                    s(i,k,67,('stripped_dark_oak_log[axis='+('x'if axis=='z'else'z')+']')if timber else 'stone_brick_slab[type=top]')

def _isle_houses(b):
    # 北岛。样097-2画一列山，山脚凸出小框，东南有方形小亭。后图改成屋和小框；
    # 图68仍见大、小不同的深色屋身。不能据此添一道环岛院墙。
    from timber import pavilion,hall
    b.land(2870,2290,2892,2307,70)
    hall(b,2881,71,2298,17,9,bays=3,h=6,roof='gable',style='garden',base=1,
         overhang=2,facing='s',interior=False)
    b.fill(2879,70,2304,2883,70,2307,'andesite')
    b.fill(2880,71,2303,2882,71,2303,'stone_brick_stairs[facing=north]')
    for side in (-1,1):
        x=2881+side*6
        b.fill(x-1,72,2296,x+1,72,2296,'dark_oak_slab')
        b.set(x,75,2297,'lantern[hanging=true]')
        b.fill(x,76,2295,x,76,2301,'stripped_dark_oak_log[axis=z]')
    pavilion(b,2917,70,2308,9,sides=4,base=1,h=6)
    b.land(2911,2302,2923,2314,69)
    for s in (-1,1):
        b.fill(2917+4*s,70,2307,2917+4*s,70,2309,
            'stone_bricks')
        b.fill(2917+4*s,71,2307,2917+4*s,73,2309,'air')
        b.fill(2917+3*s,71,2307,2917+3*s,73,2309,'air')
        b.fill(2917+5*s,70,2307,2917+5*s,70,2309,
            'stone_brick_stairs[facing='+('east' if s<0 else 'west')+']')
    road(b,[(2881,2307,70),(2881,2310,70),(2897,2311,70),(2907,2308,69),(2912,2308,69)])
    road(b,[(2922,2308,69),(2930,2308,69),(2936,2303,68),(2951,2303,68)])
    road(b,[(2930,2308,69),(2930,2316,68),(2921,2316,68)])

def _rain(b):
    # 588文件101喜雨山房北面，两座桥分指东面夹岸、西南山嘴。
    # 文件12也画两条浅带，灰图151定岸线。门位在两桥之外，取便于入山口处，非题签。
    _cross(b,3036,2314,42,'x',2,True)
    _cross(b,3025,2347,22,'z',2)
    port(b,3084,2314,69,2)
    # 南侧门垛出檐两列与外墙错一格。墙脚折到砖垛，过门道仍按原宽。
    b.fill(3086,70,2317,3086,71,2318,'stone_bricks')
    b.fill(3086,72,2317,3086,74,2318,'white_terracotta')
    b.fill(3086,75,2317,3086,75,2318,'polished_andesite')
    road(b,[(2984,2303,69),(2993,2308,70),(3005,2314,70),(3018,2314,69),(3030,2314,68),(3035,2314,68)])
    road(b,[(3025,2314,68.5),(3025,2323,69),(3025,2336,69),(3025,2346,68)])
    road(b,[(3079,2314,68),(3082,2314,69),(3090,2314,69),(3092,2308,69),
             (3091,2301,68),(3086,2295,68),(3086,2285,68)])
    road(b,[(3025,2370,68),(3024,2376,68),(3016,2385,70),(3008,2392,70),(2994,2393,69),(2982,2394,68),
             (2966,2400,68),(2942,2398,68),(2936,2400,68)])

def _angle_house(b):
    # 地盘图小房按西北向东南斜列。以下u、v 是沿对角横梁、进深的半格坐标。
    # 依三段定四道柱。门向西南，在近湖一侧留三级短台。
    x,z=3179,2875
    for dx in range(-14,15):
        for dz in range(-14,15):
            u=dx+dz;v=dz-dx;a=x+dx;c=z+dz
            if abs(u)<=14 and abs(v)<=7:
                b.land(a,c,a,c,68)
                b.set(a,68,c,'stone_bricks')
                b.set(a,69,c,'polished_andesite')
            if abs(u)<12 and abs(v)<5:
                b.set(a,69,c,'spruce_planks')
            if abs(u)<=12 and abs(v)<=5:
                door=abs(u)<=2 and v>=4
                column=abs(u) in (4,12) and abs(v)==4
                if column:
                    b.set(a,70,c,'polished_andesite')
                    b.fill(a,71,c,a,75,c,'stripped_spruce_log')
                elif (abs(v)>=4 or abs(u)>=11) and not door:
                    b.set(a,70,c,'stone_bricks')
                    b.fill(a,71,c,a,74,c,'white_terracotta' if v<4 else 'spruce_planks')
                    if v>=4 and 5<=abs(u)<=10:
                        b.fill(a,72,c,a,73,c,'white_stained_glass')
                if abs(v)>=4 or abs(u)>=11:
                    b.set(a,75,c,'dark_oak_planks')
                if abs(v)<5 and abs(u)==4:
                    b.set(a,75,c,'stripped_spruce_log')
            if abs(u)<=13 and abs(v)<=4:
                b.fill(a,76,c,a,76+(4-abs(v))//3,c,'spruce_planks')
            if abs(u)<=15 and abs(v)<=8:
                y=76+(8-abs(v))//3
                if abs(v)==5:b.set(a,76,c,'dark_oak_planks')
                if abs(v)==2 and abs(u)<=13:b.set(a,77,c,'spruce_planks')
                b.set(a,y,c,'deepslate_tiles')
                if abs(v)in(1,4,7):b.set(a,y+1,c,'deepslate_tile_slab')
                if abs(v)==0:b.set(a,y+1,c,'polished_deepslate')
            if abs(u)<=4 and 8<=v<=10:
                b.land(a,c,a,c,68);b.set(a,68,c,'andesite')
                if v<=9:b.set(a,69,c,'stone_brick_slab')

def _temple(b):
    from enclosure import _wusheng67_house
    # 588图版3所示三处小屋、湖岸路口。门向地形、层数、房前踏步和用途未注。
    _angle_house(b)
    port(b,3206,2984,74,3)
    for x,z,cols,doors in [(3190,3011,(-8,-3,3,8),{1}),(3197,3138,(-6,0,6),{0}),
                           (3197,3164,(-8,-3,3,8),{1})]:
        b.land(x-6,z+cols[0],x+5,z+cols[-1],68)
        _wusheng67_house(b,x,z,'w',cols,3,doors)
    # 南侧两段合一院。中央低门略退，内里与沿山踏道留步。
    port(b,3199,3150,68,3)
    for j in (3145,3155):
        b.fill(3199,68,j,3199,73,j,'white_terracotta')
        b.set(3199,74,j,'deepslate_tile_slab')
    # 岛桥东的门外，踏步向南收成一条小径，延续寺西山道，不再由高坎硬跨。
    road(b,[(3209,3084,68),(3209,3098,68),(3205,3100,68)])
    road(b,[(3181,3150,68),(3191,3150,68),(3208,3150,68)])
    road(b,[(3190,3136,68),(3190,3164,68),(3176,3164,68)])
    road(b,[(3190,3136,68),(3189,3136,68)])
    road(b,[(3190,3164,68),(3191,3164,68)])
    road(b,[(3183,3011,68),(3184,3011,68)])
    road(b,[(3194,2984,74),(3200,2984,74),(3216,2984,74),(3231,2993,73),
            (3259,2999,71),(3283,2992,69),(3315,2988,68)])
    road(b,[(3194,2984,74),(3184,2996,70),(3181,3006,68),(3181,3012,68),(3186,3022,68),(3199,3026,70),(3204,3032,70)])
    road(b,[(3173,2881,68),(3183,2892,68),(3186,2917,69),(3186,2940,70),
            (3187,2955,71),(3194,2972,74),(3194,2984,74)])
    # 北部水关的石额载于571号图册52、53页。墙身随地势在合成时接上。
    b.water(3132,2849,3140,2859)
    for x in range(3130,3143):
        d=abs(x-3136)
        for z in (2852,2853,2855,2856):
            if d>=5:
                b.fill(x,62,z,x,70,z,'stone_bricks')
                b.fill(x,66,z,x,69,z,'andesite')
            elif d>=3:b.fill(x,70-(d-2),z,x,70,z,'polished_andesite')
            else:b.set(x,70,z,'smooth_stone')
            if z in (2853,2855):
                b.fill(x,71,z,x,73,z,'andesite')
                if d<=3:b.set(x,72,z,'calcite')
                b.set(x,74,z,'deepslate_brick_slab')
            if z in (2852,2856) and d<=4:
                b.set(x,71,z,'stone_brick_slab')
                if d<=3:b.set(x,73,z,'polished_andesite_slab[type=top]')
    b.plaque(3136,72,2856,'翠瀲',wood='birch')

def east_ramps(b):
    # 旧园路在陡坡外收头，先按合成地面读数，再做狭窄石径和台脚。
    # 北亭东南避开老树，南、北两面都能下山；沿旧山路可到两闸间的三座建筑。
    road(b,[(4137,2967,75),(4135,2979,72),(4135,2985,72),(4142,2991,69),
            (4152,2991,69),(4158,2993,68),(4163,2993,68)])
    road(b,[(4137,2951,75),(4137,2944,73),(4144,2941,72),(4152,2940,71),(4161,2934,69)])
    # 西屋前仅两格，双半砖把旧地坪与台上第一踏连接起来。
    road(b,[(4104,3035,69),(4105,3035,68.5),(4107,3035,68.5),(4108,3035,69)])
    # 南方亭，北出上旧路，南出绕水湾到东岸纵屋的西门。
    road(b,[(4244,3162,68),(4251,3164,69),(4251,3166,70)])
    road(b,[(4251,3181,70),(4252,3190,69),(4255,3200,70),(4257,3225,70),(4257,3238,69),
           (4256,3246,68),(4256,3249,68),(4257,3249,68)])
    road(b,[(4256,3249,68),(4258,3259,68),(4260,3269,68),(4249,3294,68)])

def arch(b):
    """四宜书屋大角门外石券。桥面取53×9格，单券中心净孔七格。
    局部券脸与叠涩按格成弧，0.5米一格；横向水流在桥肩下另留两侧敞口。
    """
    from hanhui67 import portico
    portico(b)
    east_ramps(b)
    _isle_houses(b)
    _rain(b)
    _temple(b)
    x,z=3066,2788
    # 小河两弯之间，收水面于中跨，券脚以下照原岸坡。前后岸线渐收成弧。
    for i in range(-26,27):
        u=x+i
        n=abs(i)
        # 桥身通高约十格，顶段平，坡肩匀落五级。
        h=69+min(5,(26-n+1)//4)
        if n>=17:b.land(u,z-4,u,z+4,68)
        if n>=15:
            b.fill(u,63,z-4,u,h-1,z+4,'stone_bricks')
        elif n>=4:
            # 埋在券肩里的折角收进两级。翼面不做外伸到水底的矩形直墙。
            bottom=65 if n>6 else (68 if n==4 else 67 if n==5 else 66)
            b.fill(u,bottom,z-4,u,h-1,z+4,'stone_bricks')
        else:
            bottom=[73,73,72,71][n]
            b.fill(u,bottom,z-4,u,h-1,z+4,'polished_andesite')
            b.water(u,z-6,u,z+6)
        for j in range(-4,5):
            # 一边上行，石阶的高半向着桥心。中线通行，望柱只置边带。
            stair=n>=7 and n<=23 and (27-n)%4==0
            tread='smooth_stone' if abs(j)==3 or n==0 else 'stone_bricks' if abs(j)==4 else 'polished_andesite'
            if stair and abs(j)<=3:tread='stone_brick_stairs[facing='+('east' if i<0 else 'west')+']'
            b.set(u,h,z+j,tread)
        for s in (-1,1):
            v=z+s*4
            if n<=3:
                b.set(u,bottom,v,'smooth_stone')
                if n>=2:b.set(u,bottom-1,v,'smooth_stone_slab[type=top]')
            elif n==4:b.fill(u,65,v,u,70,v,'polished_andesite')
            if n!=26:
                post=n in (0,5,10,15,20,25)
                b.set(u,h+1,v,'smooth_stone' if post else 'stone_brick_wall')
                if post:b.set(u,h+2,v,'smooth_stone_slab')
    # 循山口向西，沿石踏回宫门外甬路，留井边支路。东头顺坡到去敷春堂的旧南路。
    # 书00004168 朱签。净口四尺有余，高六尺五寸，折成三格和四格。
    # 以旧墙轴到桥面西端量三丈，石券中线和两山交点保持不动。
    port(b,3021,2788,69,2,True)
    road(b,[(2986,2734,68),(2998,2734,68),(3012,2744,69),(3016,2761,71),
            (3017,2772,70),(3016,2783,69),(3016,2788,69),(3039,2788,69)],5)
    # 从西侧入门，预留原台明至铺地的整段迎面。向北出支线观察券腹。
    b.land(3011,2786,3016,2790,69)
    b.fill(3011,69,2786,3016,69,2790,'andesite')
    b.fill(3011,69,2788,3016,69,2788,'polished_andesite')
    # 门扇贴两壁敞开。门楣下四格净空。
    for sign in (-1,1):
        zpost=2788+sign*2
        b.fill(3022,70,zpost,3023,73,zpost,'dark_oak_planks')
        for u in (3022,3023):
            for v in (70,73):b.set(u,v,zpost,'stripped_dark_oak_log[axis=x]')
    # 朱签另记两边短墙。门框外先接两段平墙帽，再接随山升降的墙身。
    road(b,[(3093,2788,69),(3101,2788,69),(3110,2794,71),(3140,2798,71),
            (3164,2805,73),(3192,2806,72),(3240,2796,70),(3286,2790,69),
            (3308,2788,68),(3308,2784,68)],3,'stone_bricks')
    for u,U in [(3035,3039),(3093,3097)]:
        b.land(u,2785,U,2791,69)
        b.fill(u,69,2785,U,69,2791,'polished_andesite')
        for j in (-1,1):
            v=2788+j*3
            a=u-1 if U==3039 else U+1
            if a<3040:continue
            b.land(a,2788+2*j,a,v,68)
            b.set(a,69,v,'stone_brick_slab')
            if a>3092:b.set(a,69,2788+j*2,'stone_brick_slab')
    port(b,3212,3081,68,4)

def walls(A,g,low):
    # 臺面、桥头、山口的柱脚先于院墙。到既有墙止住，不向门厅里加墙。
    from stage import CACHE
    from siteio import jsonout
    from math import ceil
    h=g['height'];wet=g['wet']
    result=[];state=B();done=set();clash=[]
    def roofed(x,z):
        if x==2694 and 2878<=z<=2890:return True
        if x==2194 and 2665<=z<=2673:return True
        return ((3080<=x<=3088 and 2310<=z<=2318) or (x==3021 and 2784<=z<=2792) or (3205<=x<=3208 and 2979<=z<=2989) or (x==3212 and 3075<=z<=3087))
    def mat(x,y,z):
        k=(x+(y&1))//2*57881+(z//2)*14011+y*12391
        return ('andesite','stone','tuff','stone','cobblestone','andesite','stone','stone_bricks')[(k^(k>>9)^(k>>4))%8]
    allpoints=paths()
    bases={}
    for label,row in allpoints:
        for x,z in row:
            s=int(h[z,x])
            if wet[z,x]:s=68
            bases[x,z]=s
    # 拨檐砖压高低两头，墙帽按缓阶落。两槽水之间以桥墩承梁，下面不铺底板。
    for label,row in allpoints:
        line=np.asarray(row)
        xx,zz=line.T
        wet0=wet[zz,xx]
        heads=[]
        for i,(x,z)in enumerate(row):
            top=max(bases[p] for p in row[max(i-2,0):i+3])
            # 添墙高八尺五寸，取五格半至瓦脊，山口处按短墙分段落地。
            heads.append(top+(4 if label=='四宜书屋东添垣'else 6))
        for j in range(len(row)-2,-1,-1):heads[j]=max(heads[j],heads[j+1]-1)
        for j in range(1,len(row)):heads[j]=max(heads[j],heads[j-1]-1)
        ranges=[];bridging={}
        sides=np.diff(np.r_[0,np.uint8(wet0).astype('i4'),0])
        for start,last in zip(np.where(sides==1)[0],np.where(sides==-1)[0]):
            n=int(last-start)
            # 图档只能确定穿墙处。中间补柱数量随净长推定，不据格数倒推原闸孔数。
            divisions=max(1,round(n/13));indices={start-1,last}
            for k in range(1,divisions):indices.add(start+round((n-1)*k/divisions))
            ranges.append([row[start],row[last-1],n,divisions])
            for j in range(start,last):
                d=min(abs(k-j)for k in indices)
                bridging[j]=d
        new=[]
        for i,(x,z)in enumerate(row):
            if (x,z)in done:continue
            done.add((x,z))
            if roofed(x,z):continue
            if label=='夹岸南段'and z<=2197:continue
            if label=='生冬室河桶'and z>=2568:continue
            if label in ('四宜书屋西南垣','四宜书屋东添垣')and z<=2708:continue
            if label=='南山至正觉寺' and x==3248 and z>=3112:continue
            y0=int(h[z,x]);top=heads[i]
            if i in bridging:
                d=bridging[i]
                y0=y0 if d==0 else (67 if d==1 else 68 if d==2 else 69 if d==3 else 70)
                for y in range(y0,71):state.set(x,y,z,'polished_andesite' if y==y0 or y==70 else 'stone_bricks')
                floor=71
            else:
                floor=y0+1
                state.set(x,y0,z,'stone_bricks')
            for y in range(floor,top):state.set(x,y,z,'polished_andesite' if y==floor else mat(x,y,z))
            state.set(x,top,z,'stone_bricks')
            state.set(x,top+1,z,'polished_deepslate')
            state.set(x,top+2,z,'deepslate_brick_slab')
            for a,c in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
                if (a,c)not in bases and state.get(a,top,c)==None:
                    state.set(a,top,c,'stone_brick_slab[type=top]')
            new.append([x,z,y0,top,int(i in bridging)])
        result.append(dict(label=label,count=len(new),wet=ranges,cells=new))
    cover=Counter()
    soils={'dirt','stone','smooth_stone','andesite','tuff','coarse_dirt','gravel','clay','grass_block','moss_block','sand','dirt_path','water','cave_air','air','rooted_dirt','packed_mud','cobblestone','mossy_cobblestone'}
    # 墙端与后成的角门同缝；相接的实墙优先留旧檐。树冠可退让，不能切断树干、压掉门扇。
    for (x,y,z),m in state.blocks.items():
        prev=NAME[int(A[z,y-low,x])].split('[')[0]
        if prev not in soils and not prev.endswith(('_leaves','_sapling','_tulip')) and prev not in ('fern','tall_grass','large_fern','grass','poppy','dandelion','allium','blue_orchid','azure_bluet','oxeye_daisy','lily_pad','sugar_cane','seagrass'):
            if (x,z)not in bases and 'slab' in m:continue
            if prev=='stone_bricks' and y==int(h[z,x]) and not wet[z,x]:continue
            if (3088<=x<=3091 and 2197<=z<=2200) or (x==3031 and z==2567) or (x in (2937,3056)and z==2709) or (3246<=x<=3248 and z==3112):continue
            if (x,y,z,prev)==(2450,73,2663,'deepslate_tile_slab'):continue
            if prev=='stone_bricks' and y==69 and (x,z)in ((2328,3110),(2194,2662),(2106,2913)):continue
            clash.append((x,y,z,prev))
            continue
        cover[prev]+=1
        A[z,y-low,x]=sid(m)
    report=dict(walls=result,covered=cover,clash=clash)
    jsonout(CACHE/'division-66.json',report)
    print('界墙复核',[(s['label'],s['count'],s['wet'])for s in result],len(clash),clash[:3],flush=True)
    return len(done)
