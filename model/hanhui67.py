"""含晖园。以样086-4、097-2及588文件101的相互位置判读卷首细线。
东门在马道口以南，门东是夹溪短桥。城关在南墙，另有西运料门。
墙身沿已合成土面铺设。高度、石作、门屋尺度、桥制和具体脚位均是复原暂值。
"""
import numpy as np
import cv2
X,Z=2694,2884
# 西爽村南接、夹道北墙、东横房以东的折墙、南城关和运料门南角已有各自的建筑。
# 相接处仅补相邻一列。城关东端取踏跺的北侧，留出登关位置。
RINGS={
 '含晖园楼西北墙':[(2298,2660),(2344,2660),(2407,2663),(2450,2663)],
 '含晖园东北折墙':[(2682,2670),(2705,2670),(2705,2722),(2702,2770),(2694,2852),(2694,2878)],
 '含晖园东墙水口':[(2694,2890),(2694,2962),(2692,3010),(2691,3054)],
 '含晖园南墙东段':[(2691,3054),(2664,3052),(2653,3049),(2632,3045),(2614,3040),(2508,3043),(2407,3045),(2395,3045)],
 '含晖园南墙西段':[(2357,3048),(2328,3048),(2328,3110)],
 '含晖园西夹内墙':[(2194,2662),(2194,2722),(2192,2798),(2192,2846),(2192,2882),(2145,2902),(2126,2909),(2106,2913)],
 '含晖园西夹外墙':[(2194,2691),(2156,2691),(2156,2760),(2155,2822),(2155,2846),(2192,2846)]}
def lines():
    from enclosure import _joint66
    return [(k,_joint66(v))for k,v in RINGS.items()]
def avoid(g):
    q=g['firm'][2640:3130,2080:2725]
    keep=np.ones_like(q)
    for _,v in lines():cv2.polylines(keep,[np.int32(v)-np.int32([2080,2640])],False,0,2)
    q[:]=np.minimum(q,cv2.distanceTransform(keep,cv2.DIST_L2,5))
def horses(terr,occ,plane,wet,paths,boundary):
    """样097-2。马道两端的山口、左侧长岗和南岸山脚。只取图中走向；各山并无实测高程。"""
    x,z,X,Z=2190,2664,2706,2868
    s=np.s_[z:Z,x:X]
    layer=terr[s]
    a,b=np.ogrid[z:Z,x:X]
    # 松散山嘴与回抱的几段小冈。保留西墙和山脚之间的狭道。
    mounds=[
     (13,4.8,[(2212,2723),(2236,2720),(2260,2722),(2272,2728),(2275,2738)]),
     (13,5.3,[(2270,2752),(2275,2759),(2276,2767)]),
     (13,6.2,[(2211,2737),(2210,2760),(2211,2775),(2217,2798),(2216,2814)]),
     (15,5.1,[(2235,2818),(2246,2817),(2257,2820)]),
     (13,5.9,[(2261,2819),(2271,2812),(2279,2798)]),
     (13,6.8,[(2681,2689),(2684,2716),(2683,2744),(2678,2761)]),
     (14,6.5,[(2656,2798),(2659,2810),(2664,2826),(2668,2857)])]
    ridge=np.zeros_like(layer)
    for span,h,pts in mounds:
        d=np.ones(layer.shape,'u1')
        cv2.polylines(d,[np.int32(pts)-np.int32([x,z])],False,0,1)
        l=np.clip(1-cv2.distanceTransform(d,cv2.DIST_L2,5)/span,0,1)
        ridge=np.maximum(ridge,h*l*l*(3-2*l))
    inside=(occ[s]==0)&(plane[s]==0)&~wet[s]&(paths[s]==0)&(boundary[s]==0)
    clear=cv2.distanceTransform(inside.astype('u1'),cv2.DIST_L2,5)
    frame=np.minimum.reduce(np.broadcast_arrays(b-x,X-b-1,a-z,Z-a-1))
    k=np.clip(np.minimum(frame/16,clear/8),0,1)
    # 原有南池岸整条主脊在马道南面，轮廓有凹折。保留脊顶和二次小山。
    ends=np.maximum(np.clip((2324-b)/43,0,1),np.clip((b-2607)/45,0,1))
    field=np.clip((2808-a)/21,0,1)*np.clip((a-2706)/32,0,1)
    low=np.maximum(ends*.84,field)
    w=low*k
    interior=(layer*(1-w)+(68+ridge)*w)
    influence=68+ridge*np.minimum(1,k*1.24)
    planned=np.maximum(interior,influence)
    shoulder=(np.abs(a-2780)<=22)&(b>=2280)&(b<=2644)
    planned[shoulder]=np.minimum(planned[shoulder],np.broadcast_to(68+np.maximum(0,np.abs(a-2780)-6)*.51,planned.shape)[shoulder])
    use=inside&(frame>1)&(layer>=68)
    layer[use]=planned[use]
    print('马道口山势',int((ridge>0).sum()),int(shoulder.sum()),flush=True)

def portico(b):
    from partition66 import port,road
    x,z=X,Z
    # 588文件101小框两条进深柱线。南北山墙坐在园墙上，不另立脱墙牌坊。
    # 西短房在夹水折角外侧。北横河西头与狭沟间有旱地，据此在内侧单墙留小门，不动外墙。
    port(b,2194,2669,68,2)
    road(b,[(2157,2677,68),(2176,2677,68),(2184,2669,68),(2191,2669,68)],3)
    road(b,[(2197,2669,68),(2201,2665,68),(2213,2665,68)],3)
    landing(b)
    rooms(b)
    south_return(b)
    port(b,x,z,69,4,True)
    for s in (-1,1):
        for d in (-3,3):
            b.fill(x+d,70,z+6*s,x+d,76,z+6*s,'stripped_dark_oak_log')
            b.set(x+d,70,z+6*s,'polished_andesite')
        for h in (71,72,73,74):b.fill(x-2,h,z+4*s,x+2,h,z+4*s,'mangrove_planks')
        for j in (2,3,4):
            b.set(x+j,70,z+s*3,'dark_oak_planks')
            b.fill(x+j,71,z+s*3,x+j,74,z+s*3,'mangrove_planks')
            b.set(x+j,75,z+s*3,'dark_oak_log[axis=x]')
            if j!=2:
                for h in (71,73):b.set(x+j,h,z+s*3,'stripped_mangrove_log[axis=x]')
        b.set(x+2,72,z+s*3,'chiseled_sandstone')
    # 额名见570文件183。悬额方向取东面，题字、装饰与门色为推拟。
    b.fill(x+3,75,z-2,x+3,75,z+2,'dark_oak_log[axis=z]')
    b.plaque(x+4,75,z,'環翠門',facing="east")
    for d in (-2,2):b.set(x+3,75,z+d,'chiseled_sandstone')
    road(b,[(2657,2781,68),(2657,2794,68),(2657,2802,69),(2662,2814,69),
        (2665,2824,68),(2669,2837,68),(2674,2851,69),(2677,2862,69),(2674,2874,69),
        (2674,2884,69),(2689,2884,69)],3)
    road(b,[(2699,2884,69),(2708,2884,69),(2717,2884,68),(2724,2884,68)],5,'stone_bricks')
    # 夹河有行舟路线。两头各两段浅阶，明水底与桥面分离，中央梁底净留三格。
    b.water(2727,2880,2746,2888)
    for i in range(26):
        u=2724+i; d=min(i,25-i)
        if d<3:b.land(u,2881,u,2887,68)
        deck=68+int(d>=2)+int(d>=5)
        for v in range(2881,2888):
            edge=abs(v-2884)==3
            if d<3:b.fill(u,66,v,u,68,v,'stone_bricks')
            elif d<=5:b.set(u,68,v,'polished_andesite')
            if d>=5:b.set(u,69,v,'polished_andesite')
            if d==7:
                b.set(u,68,v,'stone_brick_slab[type=top]')
                if edge:
                    b.fill(u,60,v,u,65,v,'stone_bricks')
                    b.fill(u,66,v,u,68,v,'smooth_stone')
            if d in (2,5) and not edge:
                b.set(u,deck,v,'stone_brick_stairs[facing='+('east' if i<12 else 'west')+']')
            else:
                b.set(u,deck,v,'smooth_stone' if d>=2 else 'polished_andesite')
            if not edge or d<2:continue
            if d in (3,7,12):
                b.set(u,deck+1,v,'andesite')
                b.set(u,deck+2,v,'smooth_stone_slab')
            else:b.set(u,deck+1,v,'stone_brick_wall')
    # 东山夹道上坡后回折到云漪馆西。保留溪两侧的堆山，不以道路高程裁整山体。
    road(b,[(2749,2884,68),(2756,2884,68),(2767,2884,71),(2776,2885,72),
        (2782,2891,73),(2796,2900,72),(2818,2905,71),(2840,2910,70),
        (2855,2915,69),(2866,2924,68),(2881,2924,68)],3)

def ponds(wet):
    """588文件101，样097-2。西夹水、楼北横河、招凉榭北池是三处水。
    岛东北伸入北池，西北沿水过短桥。按已落位的榭和运料门取两岸控制点。
    """
    from partition66 import _shape
    # 北池在西夹墙内侧起。旧长桥的水面来自分区的 water()，已一并收回。
    _shape(wet,[(2095,2840),(2246,2814),(2300,2830),(2316,2862),(2220,2901),
                (2171,2928),(2093,2942)],0)
    _shape(wet,[(2093,2932),(2121,2914),(2170,2926),(2164,2978),
                (2150,2991),(2095,2991)],0)
    _shape(wet,[(2209,2843),(2234,2841),(2264,2845),(2302,2847),(2329,2848),
       (2364,2857),(2364,2867),(2310,2865),(2294,2863),(2270,2878),
       (2241,2897),(2223,2903),(2196,2909),(2167,2909),(2143,2916),
       (2137,2922),(2137,2930),(2125,2938),(2118,2956),(2114,2967),
       (2108,2990),(2099,3005),(2096,2985),(2100,2960),(2106,2948),
       (2115,2938),(2120,2920),(2144,2908),(2174,2898),(2198,2895),
       (2203,2882),(2203,2852)],1)
    # 西北是短口，不要让北池穿出墙外。榭与运料门房之间留干燥的步道。
    _shape(wet,[(2104,2913),(2158,2883),(2180,2853),(2197,2849),(2196,2892),
                (2187,2898),(2169,2901),(2150,2908),(2123,2916),(2108,2932)],0)
    # 东北舌与北岸隔一条水缝。东面短桥两边的岸脚渐次收回原水线。
    _shape(wet,[(2280,2865),(2292,2861),(2305,2861),(2317,2865),
                (2282,2894),(2250,2905),(2244,2898),(2262,2887)],0)
    _shape(wet,[(2209,2943),(2229,2944),(2237,2951),(2242,2957),
                (2242,2963),(2238,2975),(2223,2988),(2207,2983)],0)
    _shape(wet,[(2254,2957),(2260,2948),(2291,2949),(2306,2957),(2306,2980),
       (2268,2983),(2260,2977),(2254,2964)],0)
    # 狭沟上、下端均收口，横河的西头在夹墙东侧。
    _shape(wet,[(2151,2662),(2200,2662),(2205,2683),(2192,2731),
       (2194,2810),(2191,2848),(2149,2848)],0)
    _shape(wet,[(2165,2700),(2179,2696),(2181,2710),(2180,2755),(2178,2795),
        (2179,2829),(2176,2839),(2167,2837),(2162,2824),(2162,2755),(2163,2710)],1)
    # 小尺度岸线磨圆，不在旧建筑下改变标高。
    for xa,za,xb,zb in [(2152,2696,2190,2845),(2094,2815,2320,2989)]:
        p=wet[za:zb,xa:xb]
        p[:]=cv2.GaussianBlur(p.astype('f'),(9,9),2.0)>.5

def rooms(b):
    """招凉榭东岸。四座小房在南界转角内，另一座在城关东南、南墙外。"""
    from timber import hall,_Frame
    from partition66 import road
    for x,z,w,facing,work in ((2286,3018,15,'s',0),(2286,3094,15,'e',1),
            (2313,3094,15,'w',2),(2429,3079,13,'e',3),(2313,3066,13,'w',4)):
        r=w//2;t=_Frame(b,x,z,facing)
        a,c=t.pt(-r-2,-6);u,v=t.pt(r+2,6)
        b.land(min(a,u),min(c,v),max(a,u),max(c,v),68)
        hall(b,x,69,z,w,7,bays=3,h=6,style='service',base=1,overhang=2,
            roof='gable',tile='gray',facing=facing,interior=False)
        # 南面额不定。后门下槛收成实窗；不凭小矩形就认作穿堂。
        t.f(-1,70,-3,1,70,-3,'stone_bricks')
        t.f(-1,71,-3,1,72,-3,'white_stained_glass_pane')
        t.f(-1,73,-3,1,73,-3,t.beam('stripped_spruce_log'))
        # 按可居、可储两种排法配置边间。门框及中间通道留空。
        for s in (-1,1):
            u=r*s
            t.s(u-s,70,-2,'dark_oak_planks')
            if work==1 and s<0:
                t.s(u-s,71,-2,'spruce_trapdoor[half=bottom,facing=south]')
                t.s(u-2*s,70,-2,'crafting_table')
            if work==0 or (work in (2,3) and s>0):
                t.f(u-s,70,-1,u-3*s,70,1,'spruce_slab[type=top]')
                t.f(u-s,71,0,u-2*s,71,0,'green_carpet' if work!=2 else 'cyan_carpet')
                t.s(u-s,71,-2,'flower_pot')
            else:
                t.f(u-s,70,0,u-s,72,1,'spruce_planks')
                for h in (70,72):t.s(u-2*s,h,0,'spruce_slab')
                t.s(u-2*s,70,2,'dark_oak_planks')
                t.s(u-2*s,71,2,'lantern')
        for h in (-1,1):
            t.s(h,70,4,'polished_andesite_slab')
        t.f(-2,68,5,2,68,6,'andesite')
    road(b,[(2286,3024,68),(2286,3032,68),(2292,3037,68),(2306,3037,68),(2310,3037,68)],3)
    road(b,[(2305,3037,68),(2305,3048,68),(2299,3066,68),(2299,3086,68),(2299,3096,68)],3)
    road(b,[(2292,3094,68),(2307,3094,68)],3)
    road(b,[(2299,3066,68),(2307,3066,68)],3)
    road(b,[(2435,3079,68),(2440,3079,68),(2447,3074,68),(2447,3066,68)],3)

def south_return(b):
    # 文件101、样086-4。南墙另分一条短墙折向南，再从小房北山侧收头。
    # 图上未作门扇记号。把沿墙留路处暂作仅供行人的墙门，不立文字牌额。
    from partition66 import port
    def pier(x,z):
        b.land(x,z,x,z,68)
        b.set(x,68,z,'stone_bricks')
        b.fill(x,69,z,x,70,z,'andesite')
        b.fill(x,71,z,x,73,z,'white_terracotta')
        b.set(x,74,z,'polished_deepslate')
        b.set(x,75,z,'deepslate_tile_slab')
    for z in range(3046,3058):pier(2412,z)
    for x in range(2413,2433):pier(x,3057)
    for z in (3058,3070,3071,3072):pier(2432,z)
    port(b,2432,3064,68,3)
    for z in (3071,3072):
        b.set(2432,74,z,'dark_oak_log[axis=z]')
        b.set(2432,75,z,'deepslate_tiles')

def landing(b):
    from partition66 import road,_cross
    # 图中东北、东、西北三个窄颈。短桥明示，木石、栏杆和基础分法为推拟。
    _cross(b,2293,2844,19,'z',2,True)
    _cross(b,2240,2960,16,'x',2,True)
    _cross(b,2117,2925,22,'x',2,True)
    road(b,[(2293,2844,68),(2293,2835,68),(2290,2821,69),
        (2281,2807,69),(2268,2792,68),(2253,2792,68)],3)
    road(b,[(2293,2863,68),(2280,2878,69),(2262,2894,70),(2240,2908,69),
            (2225,2913,69),(2218,2916,68),(2213,2926,68),(2210,2945,68),
            (2210,2952,68)],3)
    road(b,[(2210,2960,68),(2224,2960,68),(2240,2960,68)],3)
    road(b,[(2256,2960,68),(2272,2960,68),(2289,2967,69),(2298,2980,69),
        (2301,2999,69),(2303,3013,68),(2307,3030,68),(2313,3047,68)],3)
    road(b,[(2100,2941,68),(2101,2934,68),(2108,2925,68),(2117,2925,68)],3)
    road(b,[(2139,2925,68),(2146,2932,68),(2155,2941,68),(2159,2952,68),(2166,2952,68)],3)

