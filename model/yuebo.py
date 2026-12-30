"""福海篷舟。资料5页279图250。东首西艄，局部原点为 X2744 Z1381。"""
def covered_boat(put):
    # 头宽四尺七寸，尾宽五尺四寸，按每尺0.32米暂折3.008格、3.456格。
    # 尺度正交换算见 notes/boats34.md。首至艄22格，最宽5格。舵叶另计。
    # 平面图头尾均近平直，腰线鼓出。尾端另以两道立边各增3/16。
    oak='dark_oak_planks'
    for i in range(-11,11):
        spread=1 if i<=-8 or i>=7 else 2
        for j in range(-spread,spread+1):
            edge=abs(j)==spread
            face='north' if j>0 else 'south'
            if -9<=i<=8 and not edge:put(i,64,j,oak)
            if -10<=i<=9:
                put(i,65,j,'dark_oak_stairs[half=top,facing='+face+']' if edge else 'spruce_planks')
            # 露板外缘高于水面一格，舱内下沉。尾部逐级抬升。
            if edge:
                put(i,66,j,'stripped_spruce_log[axis=x]')
                if i<=-9:put(i,67,j,'mangrove_planks')
                elif i==-8:put(i,67,j,'spruce_stairs[facing=west]')
                elif i>=9:put(i,67,j,'spruce_slab')
                elif i< -4 or i>6:put(i,67,j,'dark_oak_trapdoor')
            elif -3<=i<=5 and j==0:put(i,65,j,'birch_planks')
            else:
                put(i,66,j,'spruce_planks')
                if i<=-10:put(i,67,j,'dark_oak_planks')
                if i==-9:put(i,67,j,'spruce_stairs[facing=west]')
        if i<=-8:
            for s in (-1,1):
                for y in (66,67):
                    put(i,y,s*2,'spruce_trapdoor[half=top,open=true,facing='+('south'if s==1 else'north')+']')
    # 前踏步与后出舱踏。后踏为通行推拟。
    for i,d in [(-4,'west'),(6,'east')]:put(i,66,0,'spruce_stairs[facing='+d+']')
    # 长盖板的木缝与提手另作可读细部。船首的方盖不妨碍从船头向西入舱。
    for i in (7,8,-7,-6,-5):put(i,66,0,'oak_planks'if i%2 else 'spruce_planks')
    for j in (-1,1):
        for i in (-5,-4):
            put(i,66,j,'stripped_dark_oak_log[axis=z]')
    # 船艄的中舵。舵把留作横置；舵叶在水线以下向西伸出。
    for y in range(65,68):put(-11,y,0,'stripped_dark_oak_log')
    for i in (-14,-13,-12):
        put(i,65,0,oak)
        put(i,66,0,'dark_oak_slab' if i==-14 else 'dark_oak_planks')
    put(-12,67,0,'dark_oak_slab')
    # 舵柄伸向船头。以竖栅柱和窄木栅表示舵首，铜箍、细横柄另加。
    put(-11,68,0,'dark_oak_fence')
    put(-10,68,0,'dark_oak_fence_gate[facing=north]')
    # 舱柱两长一短，沿船首到船尾依次二、三、三格。顶板留给上覆的三道弧篷。
    axes=(-3,0,3,5)
    for i in range(-3,6):
        for j in (-1,1):
            put(i,66,j,'dark_oak_planks')
            if i in axes:
                for y in range(67,70):put(i,y,j,'stripped_mangrove_log')
            else:
                put(i,67,j,'mangrove_fence')
                for y in (68,69):put(i,y,j,'white_stained_glass_pane')
        for j in (-1,0,1):
            put(i,70,j,'spruce_trapdoor' if i in axes else 'cut_sandstone_slab')
        if i in axes:put(i,69,0,'stripped_mangrove_log[axis=z]')
    # 全宽三格。弧篷、槛下花栏与提手另用展示实体贴合底模。
    # 把中央舱道连续留空。
    for i in range(-3,6):
        put(i,66,0,'air')
        put(i,67,0,'air')
        put(i,68,0,'air')
