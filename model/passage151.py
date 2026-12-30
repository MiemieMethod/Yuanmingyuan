"""正觉寺外东支下横跨、西南外沟斜横跨。东支从岸外半级起步，桥下容旧船线。西北岸干坡另放两级踏石。
接第60版 G1815–1821 实格。无墙门、无闸名、无延伸路面。
"""
def shape():
    # 东支。图中两头放脚而腰收窄。避免改水和承岸之外的地表。
    east={}
    for x in range(3694,3712):
        k=min(x-3694,3711-x)
        d=2 if k<=2 else 1
        for z in range(3508-d,3508+d+1):
            east[x,z]=(k,abs(z-3508)==d)
    # 西南斜带。按两岸格界收头，保留原来斜水的方向与宽度。
    west={}
    for x in range(2969,2987):
        for z in range(x+738,x+743):
            k=min(x+z-6680,6710-x-z)
            if k>=0:west[x,z]=(k,abs(z-x-740)==2)
    return east,west

def apply(A,low,ox=0,oz=0,sid=None,book=None):
    if sid is None:
        from blockstates import sid
    air,water,grey,stone,rough,dressed,step,lip=map(sid,(
        'air','water','stone_bricks','stone','andesite','polished_andesite',
        'stone_brick_slab','stone_brick_slab[type=top]'))
    if water!=80 or air!=0:raise ValueError('核水、空气码')
    if ox>2966 or oz>3506 or low>61 or A.shape[2]+ox<=3711 or A.shape[0]+oz<=3726 or A.shape[1]+low<=71:
        raise ValueError('请提供两段全窗')
    todo={}
    def get(x,y,z):return int(A[z-oz,y-low,x-ox])
    def fail(x,y,z,why):raise ValueError(('正觉寺沟上两横跨',why,x,y,z,get(x,y,z)))
    def put(x,y,z,v):
        if y not in (66,67,68,69):fail(x,y,z,'高度')
        if get(x,y,z)!=v:todo[x,y,z]=v
    for order,part in enumerate(shape()):
        for (x,z),(k,edge) in sorted(part.items()):
            if any(get(x,y,z)!=air for y in (69,70,71)):fail(x,69,z,'上方')
            top=tuple(get(x,y,z) for y in (66,67,68))
            if k==0:
                # 岸线上的单排半级。只允许实格已有岸土及两处已核植物。
                if get(x,65,z) not in (10,11) or get(x,64,z)!=10:fail(x,65,z,'承土')
                if (x,z)==(3694,3509):
                    if top not in ((5799,5799,5799),(0,0,0)):fail(x,66,z,'岸草')
                    put(x,68,z,air)
                elif top[0]not in (6,9,11,118,20940) or top[1:]not in ((0,0),(2005,0)):
                    fail(x,66,z,'岸脚')
                put(x,66,z,grey)
                put(x,67,z,step if order else dressed)
            else:
                if get(x,65,z)!=water:fail(x,65,z,'水线')
                y=64
                while y>=62 and get(x,y,z)==water:y-=1
                if y not in (62,63,64) or get(x,y,z)not in (1,10,112,118,5798):fail(x,y,z,'旧床')
                if top!=(0,0,0)and not ((x,z)==(3696,3507) and top==(7271,0,0)):
                    fail(x,66,z,'水上异物')
                if not order:
                    # 东支水路的旧船线斜穿中孔。画样只据平面，立面按通船需要分级试拟。
                    # 两翼各宽三格，中央净十格，水上留足三格净高。挑石逐层收进。
                    if k<=2:put(x,66,z,lip)
                    if k<=3:put(x,67,z,rough if edge else grey if k<3 else lip)
                    if k<=3:put(x,68,z,step if k==1 else rough if edge else dressed)
                    if k>=3:put(x,69,z,step if k==3 else rough if edge else stone)
                    continue
                # 上半挑石沿两端收脚；水面 Y65 上保留至少半格。
                if k<=(2 if order==0 else 3):put(x,66,z,lip)
                put(x,67,z,rough if edge else dressed if k==1 else stone)
    # 两岸各用一级落地，不往岸内续铺石道。
    for x in (3693,3712):
        for z in range(3507,3510):
            if get(x,66,z) not in (sid('grass_block'),sid('gravel')) or any(get(x,h,z) for h in range(67,71)):
                fail(x,67,z,'第一步')
            put(x,67,z,step)
    # 西北干坡回到正觉寺外石路。旧岸有两级整格落差，分两处各下半级，不另辟通长铺路。
    for a,x0,y in [(6669,2966,68),(6676,2967,67)]:
        for x in range(x0,x0+3):
            z=a-x
            if get(x,y-1,z) not in (sid('grass_block'),sid('moss_block')) or any(get(x,h,z)!=air for h in range(y,y+3)):
                fail(x,y,z,'天然坡肩')
            if get(x,65,z)==water:fail(x,65,z,'离水')
            put(x,y,z,sid('andesite_slab'))
    for (x,y,z),v in sorted(todo.items()):
        A[z-oz,y-low,x-ox]=v
        if book is not None:book.append([x,y,z,int(v)])
    return len(todo)
