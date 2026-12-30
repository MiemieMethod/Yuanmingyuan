"""藻园，取图90、两种文字记述和遗址图版。非同治重修样。"""
from math import hypot,cos,sin
from random import Random
from timber import gallery,gate,hall,pavilion,wall,_Frame,_roof,_grid
from perimeter import _road,_chain,stone_arch

def add_water(wet):
    """按原墙与水闸两点，将局部水汊并入总水面。坐标为方块 X、Z。"""
    import cv2, numpy as np
    a=wet.view('u1')
    def poly(seq,n=1):
        cv2.fillPoly(a,[np.array(seq,'i4')],n)
    # 西汊斜入船坞。东汊通过南垣，末端收束到单处石券。
    poly([(120,2190),(238,2190),(236,2412),(117,2411)],0)
    poly([(160,2186),(205,2186),(211,2198),(214,2215),(211,2236),(202,2263),(196,2288),
          (193,2301),(182,2320),(180,2408),(171,2408),(170,2319),(161,2304),(156,2290),
          (145,2274),(140,2260),(147,2232),(156,2209)])
    poly([(195,2208),(218,2203),(238,2198),(270,2192),(282,2181),(279,2174),(213,2175)],0)
    poly([(210,2194),(225,2187),(245,2185),(258,2173),(277,2176),(278,2186),(229,2199),(211,2213)],0)
    poly([(230,2183),(240,2183),(250,2200),(265,2219),(272,2244),(279,2279),(281,2298),(291,2331),
          (294,2365),(299,2416),(301,2445),(304,2486),(324,2493),(324,2508),(310,2519),(299,2520),
          (247,2473),(234,2377),(225,2249)],0)
    poly([(340,2487),(366,2478),(377,2509),(341,2513)],0)
    poly([(301,2397),(325,2436),(347,2450),(340,2489),(339,2496),(339,2508),(349,2524),(329,2534),
          (325,2514),(325,2493),(317,2473),(307,2454),(302,2433)])
    # 东部小池有渚。水岸按界线转折，东南两角留明廊。
    poly([(202,2395),(211,2385),(227,2381),(243,2380),(257,2389),(273,2388),(282,2394),
          (284,2404),(280,2414),(285,2421),(282,2428),(263,2426),(249,2424),(243,2432),
          (230,2433),(225,2420),(211,2418),(201,2415),(199,2405)])
    poly([(236,2399),(246,2393),(258,2394),(264,2400),(262,2410),(252,2417),(239,2413),(233,2408)],0)
    # 保持老河西岸至门下单孔连续；两岸近槽由墙脚另行整地。
    a[2491:2510,301:325]=0
    a[2491:2510,340:369]=0
    a[2491:2510,325:340]=1

def _ink(b,x,y,z,word,facing='south'):
    # 写于整板，牌文不作为原色、字体或原悬位置的断言。
    dx,dz={'south':(0,1),'north':(0,-1),'west':(-1,0),'east':(1,0)}[facing]
    b.fill(x-dz,y,z-dx,x+dz,y,z+dx,'dark_oak_planks')
    b.plaque(x+dx,y,z+dz,word,facing)

def _rock(b,x,z,h,seed):
    # 下收上出、侧有孔的灰色湖石。
    rr=Random(seed)
    for u in range(-h//2,h//2+1):
        for w in range(-h//3,h//3+1):
            a=hypot(u*1.4,w*1.9)
            if a>h*.65:continue
            n=round(h*(1.0-a/h)*rr.uniform(.65,1.1))
            if n<1:continue
            for j in range(n):
                if j==3 and abs(u-1)<=1 and h>=7 and abs(w)<h//3:continue
                if j==5 and u==-1 and h>=9:continue
                b.set(x+u,69+j,z+w,rr.choice(['tuff','andesite','stone','mossy_cobblestone','stone']))
            if rr.random()<.44:b.set(x+u,69+n,z+w,'andesite_slab')

def _window(b,x,z,h=69,ax='x',side=1):
    # 白粉墙作漏窗，砌出八角洞圈和木棂。
    t=_Frame(b,x,z,'s' if ax=='x' else 'e')
    for i in range(-3,4):
        for j in range(6):
            d=abs(i)+abs(j-2.5)
            if d>4.5:continue
            if d>=3.5 or abs(i)==3 or j in (0,5):s='polished_andesite'
            else:s='dark_oak_fence'
            t.s(i,h+j,0,s)

def _moon(b,x,z,word):
    for i in range(-6,7):
        for j in range(10):
            a=(i*.98)**2+(j-3.5)**2
            s='air' if a<=16 else 'smooth_stone' if a<=24 else 'white_terracotta'
            if j==0 and s!='air':s='stone_bricks'
            if j==9:s='deepslate_tiles'
            b.fill(x+i,69+j,z-1,x+i,69+j,z+1,s)
        for sign in (-1,1):
            b.set(x+i,78,z+2*sign,'polished_deepslate_slab')
        b.set(x+i,79,z,'polished_deepslate_slab')
    b.fill(x-2,77,z+1,x+2,77,z+1,'smooth_stone')
    b.plaque(x,77,z+2,word,'south','birch')

def _bamboo(b,x,z,h):
    # 庭院蜀葵、竹影以种植槽和实际分节竹呈现。
    b.fill(x-1,68,z-1,x+1,68,z+1,'moss_block')
    for i,j,q in [(-1,0,h),(0,-1,h-2),(1,1,h-1)]:
        for n in range(q):
            l='large' if n>=q-2 else 'small' if n==q-3 else 'none'
            b.set(x+i,69+n,z+j,'bamboo[age=1,leaves='+l+',stage='+('1' if n==q-1 else '0')+']')

def _shelf(b,x,y,z):
    # 靠墙书架、琴桌、砚和扶手座。中央常留贯通的明间。
    b.fill(x-3,y,z,x+3,y+2,z,'bookshelf')
    for u in (-4,0,4):
        b.fill(x+u,y,z,x+u,y+2,z,'stripped_spruce_log')
    b.fill(x-4,y+3,z,x+4,y+3,z,'dark_oak_slab')
    b.fill(x-2,y,z+3,x+2,y,z+3,'dark_oak_slab[type=top]')
    b.set(x-2,y+1,z+3,'potted_bamboo')
    b.set(x+1,y+1,z+3,'polished_blackstone_pressure_plate')
    b.set(x,y,z+4,'spruce_stairs[facing=south]')
    b.set(x+4,y,z+3,'lectern[facing=south]')


def _creek(b):
    """西院东缘的狭水直入两廊之间。上层复廊、船坞架式属推定。"""
    # 沿汊局部石驳岸和双边船道，北面向外河，南头收进楼脚。
    b.water(171,2305,180,2405)
    b.water(169,2296,184,2317)
    for x,s in ((170,-1),(181,1)):
        b.fill(x,60,2318,x,68,2407,'stone_bricks')
        b.fill(x+s,68,2318,x+s,68,2407,'smooth_stone')
        for z in range(2322,2394,10):
            b.set(x,66,z,'chiseled_stone_bricks')
        for q in range(5):
            b.fill(x+s*q,68,2367,x+s*q,68,2373,'smooth_stone')
        b.fill(x,61,2406,x+s*2,68,2407,'stone_bricks')
    b.fill(171,61,2406,180,68,2407,'stone_bricks')
    # 临水短阶。踏足 y67，可从两边登岸。
    for x in [170,181]:
        sign=1 if x==170 else -1
        for n in range(3):
            i=x+n*sign
            b.fill(i,61,2371,i,67-n,2376,'stone_bricks')
            b.fill(i,68-n,2371,i,68-n,2376,'stone_brick_stairs[facing='+('west' if sign>0 else 'east')+']')
    # 开敞的遮船棚。六根柱列在岸上，架梁不探入水面净空。
    for x in (169,182):
        for z in (2320,2327,2334,2341):
            b.fill(x,64,z,x,69,z,'stone_bricks')
            b.fill(x,70,z,x,75,z,'stripped_dark_oak_log')
            b.set(x,75,z,'cyan_terracotta')
            b.fill(169,76,z,182,76,z,'dark_oak_log[axis=x]')
        b.fill(x,75,2320,x,75,2341,'spruce_log[axis=z]')
    _roof(_Frame(b,176,2331,'e'),77,23,13,2,'juan_xie','gray','garden',_grid(-11,11,3))
    # 南头折回的木栈桥。
    b.fill(169,69,2394,183,69,2398,'spruce_planks')
    for q in (2394,2398):
        b.fill(171,70,q,180,70,q,'dark_oak_fence')
        b.fill(170,68,q,181,68,q,'dark_oak_log[axis=x]')
    for x in (170,181):
        b.set(x,70,2394,'stone_bricks')
        b.set(x,71,2394,'lantern')
    # 西岸廊通贮清书屋。东岸上层通往南楼。
    gallery(b,165,69,2321,165,2359,5)
    gallery(b,165,69,2377,165,2402,5)
    gallery(b,165,69,2396,169,2396,5)
    b.land(182,2317,194,2407)
    b.fill(182,69,2319,192,69,2406,'stone_bricks')
    b.fill(183,69,2319,191,69,2406,'spruce_planks')
    b.fill(182,76,2319,192,76,2406,'spruce_planks')
    for x in (183,191):
        for y in (70,77):
            b.fill(x,y+5,2319,x,y+5,2406,'stripped_dark_oak_log[axis=z]')
            b.fill(x,y+4,2319,x,y+4,2406,'cyan_terracotta')
            if y==77:b.fill(x,y,2319,x,y,2406,'mangrove_fence')
            for j,z in enumerate([2319,2325,2331,2337,2343,2349,2355,2361,2367,2373,2379,2385,2391,2397,2403,2406]):
                b.fill(x,y,z,x,y+4,z,'stripped_mangrove_log')
                b.set(x,y,z,'smooth_stone')
                b.fill(183,y+5,z,191,y+5,z,'stripped_dark_oak_log[axis=x]')
                if y==77 and j<14 and j%3!=1:
                    b.fill(x,y+1,z+1,x,y+3,z+5,'white_terracotta')
                    b.fill(x,y+1,z+2,x,y+2,z+4,'dark_oak_fence')
                if y==70 and j<14 and j not in (0,5,7,8,9,12,13):
                    b.fill(x,y,z+1,x,y,z+5,'spruce_slab')
    for z in (2325,2343,2361,2379,2397):
        for y in (74,81):b.set(187,y,z,'lantern[hanging=true]')
    for x in (183,191):b.fill(x,77,2319,x,77,2319,'stripped_mangrove_log')
    b.fill(184,77,2319,190,77,2319,'mangrove_fence')
    b.fill(183,77,2406,191,77,2406,'mangrove_fence')
    # 东侧楼梯入复廊，避开正中的敞道。
    for j in range(7):
        z=2346-j
        if j:b.fill(188,69+j,z,189,69+j,z,'spruce_planks')
        b.fill(188,70+j,z,189,70+j,z,'spruce_stairs[facing=north]')
        b.fill(188,71+j,z,189,74+j,z,'air')
    b.fill(187,77,2340,187,77,2343,'mangrove_fence')
    _roof(_Frame(b,187,2363,'e'),83,87,9,2,'gable','gray','garden',_grid(-43,43,15))
    # 两处由外院登廊的石级。
    for z in (2352,2370):
        b.fill(193,69,z-2,193,69,z+2,'stone_brick_stairs[facing=west]')
    b.fill(184,69,2318,190,69,2318,'stone_brick_stairs[facing=south]')

def _western(b):
    b.land(106,2301,169,2443)
    _road(b,144,2305,152,2446,'andesite')
    _road(b,131,2445,151,2450)
    _road(b,132,2445,140,2475)
    _road(b,113,2390,168,2394,'andesite')
    _road(b,118,2341,161,2345,'andesite')
    # 西小院围合与北端。后部院墙借廊为界，西侧开窗。
    _chain(b,[(123,2310),(111,2320),(111,2385),(122,2397),(125,2414)],6,'white')
    for z in (2331,2348,2365,2379):_window(b,111,z,69,'z')
    gallery(b,116,69,2320,116,2381)
    gallery(b,116,69,2321,144,2321)
    gallery(b,117,69,2378,146,2378)
    gallery(b,132,69,2321,132,2332)
    hall(b,145,69,2309,29,11,5,style='study',base=1,roof='juan_xie',h=7,overhang=2)
    _ink(b,145,75,2315,'湛碧軒')
    hall(b,144,69,2368,27,11,3,style='study',base=1,roof='juan_xie',h=7,overhang=2)
    _ink(b,144,75,2374,'貯清書屋')
    _shelf(b,151,70,2364)
    # 小轩西墙与北廊之间，后院藏书有书柜、条案，檐下留转角。
    pavilion(b,131,69,2334,11,4,base=1,h=6)
    _rock(b,154,2339,8,149)
    for x,z,h in [(138,2354,8),(123,2350,10),(124,2355,7),(156,2351,8),(124,2401,10),(136,2387,8)]:_bamboo(b,x,z,h)
    # 五楹旷然堂与东西夹廊，南门前院。
    gallery(b,129,69,2417,129,2440)
    gallery(b,129,69,2440,141,2440)
    gallery(b,155,69,2440,170,2440)
    gallery(b,170,69,2418,170,2440)
    gate(b,148,69,2440,w=13,d=7,facing='s',style='garden')
    hall(b,148,69,2414,41,13,5,style='garden',base=2,h=8,overhang=3)
    _ink(b,148,77,2421,'曠然堂')
    _shelf(b,137,71,2409)
    # 西南角轩。其名有文献依据，位置取堂西南的余地。
    hall(b,113,69,2433,19,9,3,style='study',base=1,h=6,roof='juan_xie',overhang=2)
    _ink(b,113,74,2438,'湛清華')
    _road(b,109,2440,115,2447,'andesite')
    _road(b,109,2445,134,2449,'andesite')
    _rock(b,162,2432,5,202)
    _bamboo(b,137,2432,7)
    b.mark('藻园·旷然堂',148,69,2434)
    b.mark('贮清书屋',144,69,2389)


def _eastern(b):
    # 中楼接南廊，北端接上层长廊。二层开朝北门洞、两面护栏。
    b.land(170,2407,201,2425)
    hall(b,181,69,2415,23,13,3,2,'xie','gray','garden','s',1,7,3,True)
    b.fill(184,76,2405,186,76,2410,'spruce_planks')
    b.fill(184,77,2405,186,80,2410,'air')
    for x in (183,187):b.fill(x,77,2405,x,77,2408,'mangrove_fence')
    b.fill(184,70,2404,186,73,2410,'air')
    b.fill(184,69,2404,186,69,2410,'spruce_planks')
    _road(b,185,2424,197,2449,'andesite')
    _road(b,151,2446,240,2450,'andesite')
    # 东池北垣，开两圆洞门。题额位置仅取「遗址东北」。
    _chain(b,[(191,2376),(215,2376)],9,'white')
    _chain(b,[(227,2376),(257,2376)],9,'white')
    _chain(b,[(269,2376),(293,2376),(298,2385),(298,2448)],9,'white')
    for x in (202,236,247,280):_window(b,x,2376,70)
    for x,s in [(221,'翠照'),(263,'綺交')]:
        _moon(b,x,2376,s)
        _road(b,x-2,2360,x+2,2380,'andesite')
    _road(b,197,2359,272,2363,'andesite')
    _road(b,196,2379,225,2382,'andesite')
    _road(b,263,2380,289,2384,'andesite')
    _road(b,193,2361,198,2405,'andesite')
    _road(b,282,2384,288,2442,'andesite')
    for x,z,h,q in [(206,2350,10,600),(233,2355,7,882),(251,2349,11,913),(273,2352,8,55),
                     (281,2364,9,208),(212,2369,6,52)]:_rock(b,x,z,h,q)
    for x,z in [(215,2352),(244,2354),(266,2347),(201,2371),(286,2368)]:_bamboo(b,x,z,9)
    # 小榭在池西北。夕佳书屋倚东池渚，西南面出挑水槛。
    b.land(202,2384,217,2391)
    pavilion(b,211,69,2389,13,4,base=1,h=7)
    _ink(b,211,75,2395,'靜瀾榭')
    for x in (205,217):
        for z in (2383,2395):b.fill(x,60,z,x,68,z,'stone_bricks')
    b.land(239,2396,260,2409)
    hall(b,250,69,2403,21,11,3,style='study',base=1,h=7,roof='juan_xie',overhang=2)
    _ink(b,250,75,2409,'夕佳書屋')
    for x in (239,261):
        for z in (2397,2409):b.fill(x,60,z,x,68,z,'stone_bricks')
    # 小石桥与敞廊向东岸折返，水面下留足支承。
    b.fill(246,69,2410,254,69,2415,'polished_andesite')
    b.fill(249,69,2414,288,69,2418,'smooth_stone')
    for z in (2414,2418):
        b.fill(253,70,z,283,70,z,'andesite_wall')
        for x in (254,262,270,278,282):
            b.fill(x,60,z,x,70,z,'stone_bricks')
            b.set(x,71,z,'smooth_stone_slab')
    b.fill(284,69,2413,289,69,2419,'polished_andesite')
    # 朱栏与长廊，东南楼馆间留一院，南侧为值房。
    gallery(b,291,69,2380,291,2443)
    gallery(b,190,69,2417,206,2417)
    hall(b,220,69,2417,27,11,5,style='garden',base=1,h=7,roof='juan_xie',overhang=2)
    for x in range(207,235,5):
        for z in (2412,2422):b.fill(x,61,z,x,68,z,'stone_bricks')
    b.water(208,2412,231,2417)
    b.water(217,2418,229,2420)
    _road(b,211,2424,226,2447,'andesite')
    _road(b,239,2442,294,2448,'andesite')
    _road(b,237,2443,243,2468,'andesite')
    b.land(239,2430,294,2468)
    hall(b,249,69,2436,17,11,3,2,style='garden',base=1,h=7,overhang=2)
    _ink(b,249,82,2442,'凝眺樓')
    hall(b,282,69,2436,17,9,3,style='study',base=1,h=7,roof='juan_xie',overhang=2)
    _ink(b,282,75,2441,'懷新館')
    gallery(b,258,69,2439,273,2439)
    hall(b,267,69,2457,47,9,7,style='service',base=1,h=6,facing='n',overhang=2)
    _chain(b,[(234,2459),(234,2467),(296,2467),(298,2448)],5,'white')
    pavilion(b,205,69,2438,13,6,h=7)
    _rock(b,228,2457,8,923)
    _rock(b,210,2459,7,813)
    # 两座透孔石的背脊靠山，细石保持六面相接。
    for x,z in [(249,2347),(280,2364)]:b.fill(x,69,z,x,74,z,'tuff')
    _bamboo(b,195,2456,9)
    _bamboo(b,240,2457,7)
    b.mark('藻园东池',276,70,2416)
    b.mark('藻园石匾',220,69,2382)
    b.mark('藻园船坞',175,70,2396)

def build(b):
    _creek(b)
    _western(b)
    _eastern(b)
