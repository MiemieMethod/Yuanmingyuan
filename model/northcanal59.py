"""火前西洋楼后渠和两侧夹道。横断处取过水暗口，远瀛观旧北门、旧高桥不重建。"""
from blockstates import sid,NAME
VEGETATION=set('grass tall_grass fern large_fern dead_bush brown_mushroom red_mushroom poppy dandelion allium azure_bluet cornflower oxeye_daisy peony rose_bush lilac sunflower moss_carpet pink_petals vine brown_mushroom_block red_mushroom_block mushroom_stem snow lily_of_the_valley'.split())
def apply(A,low,blocks=None):
    from collections import Counter
    logs=Counter()
    def get(x,y,z):return NAME[A[z,y-low,x]]
    def p(x,y,z,k):
        v=sid(k);prev=int(A[z,y-low,x])
        if blocks is not None:blocks[x,y,z]=v
        if prev!=v:
            assert not NAME[prev].endswith(('_wall_sign','_sign','_banner')),(x,y,z,k)
            logs['改列中方块变化']+=1
            A[z,y-low,x]=v
    def band(x,z,h,H,k):
        for y in range(h,H+1):p(x,y,z,k)
    def clear(x,z,h=69,H=71):
        for y in range(h,H+1):
            a=get(x,y,z)
            if a=='air':continue
            if a not in VEGETATION and not a.endswith(('_leaves','_log')):raise AssertionError((x,y,z,a))
            p(x,y,z,'air')
    def invert(x,z,depth=2,top=65):
        bottom=top-depth
        f=(x//2*17+z//3*11+(x*z+z)%7)%15
        band(x,z,61,bottom-1,'stone' if f==8 else 'dirt')
        p(x,bottom,z,'gravel' if f<4 else 'clay' if f<7 else 'dirt' if f<13 else 'andesite')
        band(x,z,bottom+1,top,'water')
    def portal(x,z,w,across,reach):
        # 墙心、翼石与两面眉石从底到楣一起做。保留墙体原高度，不设无据的闸房。
        for s in range(-reach,reach+1):
            for h in range(-w-1,w+2):
                u,v=(x+s,z+h)if across else (x+h,z+s)
                if abs(h)<=w:
                    invert(u,v)
                    band(u,v,66,68,'air')
                    if abs(s)<=2:
                        shoulder=abs(h)==w
                        if shoulder:p(u,67,v,'stone_brick_stairs[half=top,facing='+(
                            ('north'if h<0 else'south')if across else ('west'if h<0 else'east'))+']')
                        p(u,68,v,'polished_andesite' if abs(s)==2 else 'stone_bricks')
                    if abs(s)<=1:
                        p(u,69,v,'smooth_stone'if s else 'stone_bricks')
                    if abs(s)==1:
                        p(u,70,v,'chiseled_stone_bricks'if h==0 else 'stone_bricks')
                else:
                    band(u,v,62,66,'stone_bricks'if (s*h)%4 else'andesite')
                    if abs(s)<=2:
                        band(u,v,67,69,'polished_andesite')
                        p(u,70,v,'stone_bricks')
                    else:
                        p(u,67,v,'andesite')
                        p(u,68,v,'polished_andesite' if abs(s)==3 else 'moss_block')
            logs['墙闸净水柱']+=2*w+1
    # 588 卷首13的进水口、Y001和图91相向方口。第二口后沿阵沟到横沟，再折向东。
    portal(3558,119,2,False,4)
    portal(3566,236,2,False,4)
    portal(5104,575,3,True,4)
    # 阵外原为堵头。亭旁旧路在西岸 x=3563 来回，不移脚位。
    for z in range(241,251):
        for x in range(3565,3569):
            invert(x,z)
            band(x,z,66,68,'air')
            clear(x,z,69,70)
    # 内沟断画处用低盖板。远瀛观不恢复早期两门、门外桥或穿越北墙的御路。
    def cover(x,z,w,span,across,record):
        for i in range(-w,w+1):
            for j in range(-span-2,span+3):
                u,v=(x+i,z+j)if across else(x+j,z+i)
                if abs(j)<=span:
                    invert(u,v)
                    p(u,66,v,'air')
                    p(u,67,v,('stone_bricks'if abs(i)==w else 'polished_andesite') if j%4==0 or abs(i)==w else 'air')
                elif abs(j)==span+1:
                    band(u,v,63,66,'stone_bricks')
                    p(u,67,v,'polished_andesite')
                else:
                    band(u,v,65,67,'dirt')
                p(u,68,v,'smooth_stone'if abs(i)==w else'andesite' if (i+j)%5 else'polished_andesite')
                clear(u,v)
        logs[record]=(w*2+1,span*2+1)
    # 两条南北水线下穿夹道，过水处两面明口，中间梁下有空。
    cover(3558,142,2,4,False,'万花阵北夹道过水')
    cover(4204,491,3,5,True,'远瀛观北口')
    cover(4722,568,3,5,True,'方河背后横断')
    cover(5094,575,3,5,True,'东夹道过水')
    # 图91螺蛳牌楼北：一边为尖嘴，一边为贴墙出头的双墨线。图59另见东向窄槽。
    # 保留原槽顶高，墙外一处暗槽落两级。仅表现接水关系，不作流量和历史水位判断。
    for z in range(570,590):
        surface=65 if z<=582 else 66 if z<=585 else 67
        for x in range(4602,4608):
            edge=x in (4602,4607)or(z>=578 and x in (4603,4606))
            if edge:
                if x in (4603,4606)or z<578:
                    band(x,z,63,67,'andesite' if z%3 else 'stone_bricks')
                    p(x,68,z,'polished_andesite' if z>=582 else 'moss_block')
                continue
            # 端面从两格逐排展到四格，贴墙两列各一次。
            invert(x,z,2,surface)
            band(x,z,surface+1,68,'air')
            if z>=580:
                p(x,68,z,'polished_andesite'if z in (580,589) else 'smooth_stone'if z==588 else 'stone_bricks')
            logs['方河侧槽口']+=1
    # 沟东回段。西界墙与外墙之间的夹道须循北岸右转。原斜路隔水相接处留盖。
    # 两岸在 x=3576 前后原本是一段低路肩。下留涵孔，中层走人，上接墙头。
    for z in range(550,566):
        for x in range(3574,3583):
            if 553<=z<=558:
                invert(x,z)
                p(x,66,z,'air')
                p(x,67,z,'stone_bricks' if x in (3574,3582)else 'air')
            # 迎水面保留两道边梁。北端四列旧土下的浅水死缝纳入原岸的驳脚。
            elif 551<=z<=559 or (z==550 and x>=3579):
                band(x,z,63,67,'andesite')
            else:
                band(x,z,66,67,'andesite'if z==560 else 'dirt')
            p(x,68,z,'polished_andesite' if x in (3574,3582)else 'andesite' if (x+z)%3 else'stone_bricks')
    # 白墙两翼在南、北侧收口，门洞骑过束水口。保留旧两端的压顶标高。
    for z in range(552,565):
        if 555<=z<=559:continue
        band(3576,z,69,70,'cut_sandstone')
        band(3576,z,71,75,'smooth_sandstone')
        p(3576,76,z,'polished_diorite')
        p(3576,77,z,'smooth_sandstone_slab')
    for z in range(554,561):
        for x in range(3575,3578):
            if z in (554,560):
                p(x,69,z,'polished_andesite')
                band(x,z,70,73,'cut_sandstone')
            elif z in (555,559):
                p(x,73,z,'smooth_sandstone_stairs[half=top,facing='+('north' if z==555 else 'south')+']')
            p(x,74,z,'smooth_sandstone')
            p(x,75,z,'polished_diorite_slab')
        p(3576,75,z,'cut_sandstone')
        p(3576,76,z,'polished_diorite')
        p(3576,77,z,'smooth_sandstone_slab')
    # 万花阵东北板桥东岸。水头向东错一格，草坡转角不能突然塌低。
    assert get(3573,65,357)!='water'
    clear(3573,357)
    p(3573,67,357,'dirt')
    p(3573,68,357,'coarse_dirt')
    # 图91的东北水头对准横渠，斜穿迷阵的旧底图在此断成两截。东端改接北夹道转角，
    # 西端贴南岸三行铺土，接万花阵南桥原石面。墙口以西只两列，不压沟水。
    for z in range(540,550):
        for x in range(3580 if z>542 else 3581,3583 if z>542 else 3585):
            if get(x,65,z)=='water':raise AssertionError((x,z,'夹道水面'))
            clear(x,z)
            band(x,z,66,67,'dirt')
            p(x,68,z,'andesite'if z>546 else'gravel'if x==3582 else'coarse_dirt')
    for z in range(568,571):
        for x in range(3506,3576):
            clear(x,z)
            if get(x,65,z)=='water':raise AssertionError((x,z,'贴岸水面'))
            if get(x,67,z)=='air':p(x,67,z,'dirt')
            p(x,68,z,'gravel' if z==569 else 'coarse_dirt')
    for z in (566,567,568):
        for x in (3574,3575):
            clear(x,z)
            band(x,z,66,67,'dirt')
            p(x,68,z,'andesite')
    logs['南桥通北夹道路']+=1
    # 七孔以东保留旧桥低石两岸踏步，不由新墙基将踏脚抬高。
    for z in (780,781,814):
        x=5118
        assert get(x,68,z)in ('grass_block','air','coarse_dirt')
        p(x,68,z,'air')
    def plain_gate(cx,cz,L,R,roof,material='white_terracotta'):
        # 单墙角门。中三格可对行，垂花、抱鼓和匾记无据，依夹道板门做收起的两扇。
        assert L<=cx-4 and R>=cx+4
        for x in range(L,R+1):
            if abs(x-cx)<2:
                band(x,cz,69,72,'air')
            else:
                p(x,68,cz,'andesite')
                p(x,69,cz,'stone_bricks')
                band(x,cz,70,roof-2,material)
                p(x,roof-1,cz,'deepslate_tiles')
                p(x,roof,cz,'deepslate_tile_slab')
            p(x,68,cz,'polished_andesite'if abs(x-cx)<=2 else 'andesite')
        for x in range(cx-4,cx+5):
            for k in (-1,0,1):
                z=cz+k
                if abs(x-cx)==2:
                    p(x,68,z,'andesite')
                    p(x,69,z,'smooth_stone')
                    band(x,z,70,72,'stripped_dark_oak_log' if k else 'mangrove_planks')
                elif abs(x-cx)<=1:
                    p(x,68,z,'smooth_stone'if k==0 else 'stone_bricks')
                    if k!=0:clear(x,z)
                elif abs(x-cx)==3 and k<0:
                    p(x,69,z,'polished_andesite')
                    band(x,z,70,72,'mangrove_planks')
                    p(x,71,z,'dark_oak_log[axis=x]')
                p(x,73,z,'dark_oak_log[axis=x]')
                p(x,74,z,'deepslate_tiles'if k else 'deepslate_bricks')
            for k in (-1,1):
                p(x,74,cz+2*k,'deepslate_tile_stairs[facing='+('north'if k>0 else'south')+']')
            p(x,75,cz,'polished_deepslate_slab')
        for x in (cx-1,cx+1):
            for k in (-1,1):
                p(x,72,cz+k,'dark_oak_stairs[half=top,facing='+('east' if x>cx else 'west')+']')
        logs['角门']+=1
    # 图91西夹道北端正中有一小横框，故宫Y001黑框内分格。以小门表其存在。
    # 北回墙西翼接至门东头，不再与旧斜线交错。
    for z in range(214,236):
        p(3424,68,z,'andesite')
        p(3424,69,z,'stone_bricks')
        band(3424,z,70,75,'andesite' if (z+1)%3 else 'stone')
        p(3424,76,z,'polished_diorite')
        p(3424,77,z,'smooth_stone_slab')
    plain_gate(3419,214,3414,3424,76,'light_gray_terracotta')
    # 图90北排三组用房之间并不处处画门。北路东头随墙设小板门属推拟。
    plain_gate(3368,214,3364,3372,74)
    # 蕊珠宫北一孔闸有两墙。中跨止于夹道，保留闸和阵沟之间的水。
    # 南端两级向下接旧水腹边低岸，不将已登记的低岸回抬至常地坪。
    for z in range(375,402):
        for x in range(3415,3420):
            end=z in (375,401)
            tread=66 if z in (396,397) else 67 if z in (395,398) else 68
            if 380<=z<=396:
                assert get(x,65,z)=='water',(x,z,get(x,65,z))
                if tread==68:
                    p(x,66,z,'air')
                    p(x,67,z,'dark_oak_log[axis=z]'if x in (3415,3417,3419) else 'air')
                elif tread==67:p(x,66,z,'air')
            elif z!=397:
                band(x,z,65,tread-1,'andesite' if z in (379,398)else 'dirt')
            clear(x,z,69,72)
            if z!=397:
                band(x,z,tread+1,68,'air')
                p(x,tread,z,('polished_andesite'if x in (3415,3419)else'spruce_planks')if 380<=z<=396 else ('grass_block' if end and x!=3417 else 'stone_bricks'))
            if x in (3415,3419)and 380<=z<=394:
                p(x,tread+1,z,'stone_bricks'if z in(380,387,394) else'polished_andesite_slab')
    # 两墙与闸外窄跨接近处留原踏脚的宽度。岸路沿台阶绕至桥侧，墙高逐段收至石栏。
    for start,sign,x in ((779,1,5119),(817,-1,5118)):
        for j in range(1,5):
            z=start+sign*j
            u=x+1 if sign==-1 and j>=2 else x
            if sign<0 and z<=814:break
            if sign>0 and z>=782:break
            # 旧岸望孔的逐级踏面在 X=5118，退一列收作望柱。
            if u==5118:u=5119
            if get(u,68,z)=='air':continue
            band(u,z,69,72-j,'stone_bricks')
            p(u,73-j,z,'polished_deepslate_slab')
    # 图91与展2右下角双墙直抵南垣，横框设一重随墙小门。门扇、开宽、材色属推拟。
    plain_gate(5088,2216,5078,5100,76,'light_gray_terracotta')
    p(5100,76,2216,'deepslate_brick_slab')
    # 故宫Y001与样986、图208对望的两笔位置相同。北笔至山脚收尖。
    # 窄槽止在山下，不穿越全山去接荷池；墙南沿用图中干岸，三格石盖供人绕行。
    for z in range(2203,2222):
        width=0 if z==2203 else 1 if z<2207 else 2 if z<2212 else 1 if z<2219 else 2 if z==2219 else 3
        for k in range(-width,width+1):
            x=4979+k
            invert(x,z,2 if z>=2206 and abs(k)<2 else 1)
            if z<=2212 or z>=2220:
                band(x,z,66,68,'air')
                clear(x,z)
            elif z<=2217:
                p(x,66,z,'air')
                p(x,67,z,'air' if not k else ('stone_brick_stairs[half=top,facing='+('west' if k<0 else 'east')+']'))
                p(x,68,z,'polished_andesite')
            else:
                p(x,66,z,'air')
                p(x,67,z,'stone_bricks' if z==2218 else 'air')
                p(x,68,z,'polished_andesite'if z==2219 else'andesite')
        if 2212<=z<=2218:
            for k in (-2,2):
                x=4979+k
                if z==2212:continue
                band(x,z,63,67,'stone_bricks')
                p(x,68,z,'polished_andesite')
        if z in (2213,2217):
            for k in range(-2,3):
                p(4979+k,69,z,'chiseled_stone_bricks'if k==0 else'polished_andesite')
    logs['如园南口']=(4979,2215)
    return dict(logs)
