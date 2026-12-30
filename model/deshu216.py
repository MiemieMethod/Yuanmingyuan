"""R216 得树亭北口至前池南岸。仅在原洞与得树亭间补登山支径。"""
CASES = [('lake', '得树亭北坡登山石径', 1001, 1722)]
NAMES = {0:'air', 1:'stone', 9:'grass_block[snowy=false]'}


def plan():
    # 样028-1点路在洞前向东分出，斜趋亭北。折点、踏数按原亭与山足的高差推拟。
    # 各列仅填阶下空隙。沿用亭口 Z1726 旧阶，不覆洞身和前池岸路。
    out = {}
    def put(x,y,z,after,old=0):
        if (x,y,z) in out:
            raise ValueError(('R216 重格',x,y,z))
        out[x,y,z] = old,after

    def stone(x,y,z):
        return ('stone','andesite','cobblestone','tuff','andesite',
                'stone','mossy_cobblestone')[(3*x+z+2*(y//2)+x//2)%7]

    def stair(direction):
        return 'andesite_stairs[facing='+direction+',half=bottom,shape=straight,waterlogged=false]'

    # 记录下覆的旧表面。西面靠近洞肩，不碰已砌的石券。草顶先同高换为压脚石。
    def build(x,z,h,material=None):
        if z<=1722:
            top = 68
            grass = (x,z) not in ((999,1720),(1000,1720),(1004,1720),(997,1721),
                                  (1001,1721),(1001,1722),(1004,1721),(1005,1721),(1007,1722))
        elif z==1723:
            top = (69,68,70,69,70,70,72,71,72,70,71,71)[x-997]
            grass = x in (998,999,1002,1004,1007,1008)
        elif z==1724:
            top,grass = (72 if x==1002 else 73),False
        elif z==1725:
            top,grass = {1003:73,1004:75,1005:75,1006:72}[x],x==1006
        else:
            raise ValueError((x,z))
        if grass:
            put(x,top,z,stone(x,top,z),9)
        # 旧坡在两列升到 Y75，顶石北半收低半级，替成向南上的同层踏步。
        if top==h:
            assert z==1725 and x in (1004,1005)
            put(x,h,z,material,1)
            return
        assert top<h
        for y in range(top+1,h):
            put(x,y,z,stone(x,y,z))
        put(x,h,z,material or stone(x,h,z))

    for x in range(998,1001):
        for z in (1719,1720,1721):
            build(x,z,69+z-1719,stair('south'))
    for z in (1722,1723):
        for x in range(998,1006):
            if x in (1001,1002):
                build(x,z,72+x-1001,stair('east'))
            else:
                build(x,z,71 if x<=1000 else 73,('andesite','stone','polished_andesite')[(x+z)%3])
    for z in (1724,1725):
        for x in range(1003,1006):
            build(x,z,74+z-1724,stair('south'))

    # 贴着两转台边补蹬道的侧脚，由北低南高，石面参差收回原坡。
    for z,start,heights in (
        (1719,1002,(69,69)),
        (1720,1001,(69,70,71,70,69,69)),
        (1721,1001,(71,71,72,72,71,70,69)),
        (1722,1006,(72,71,70,69)),
        (1723,1006,(73,72)),
        (1724,1002,(74,)),
        (1724,1006,(74,)),
        (1725,1006,(75,)),
        (1720,997,(69,)),
        (1721,997,(71,)),
        (1722,997,(72,)),
        (1723,997,(72,))):
        for i,h in enumerate(heights):
            build(start+i,z,h)
    return out


OLD = {p:old for p,(old,_) in plan().items()}



def apply(A,low,ox=0,oz=0,sid=None,phase=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x,y,z),(oldcode,new) in plan().items():
        if phase is not None and phase!=0:
            continue
        q = z-oz,y-low,x-ox
        if not all(0<=i<n for i,n in zip(q,A.shape)):
            raise ValueError(('R216 超窗',x,y,z))
        old = NAMES[oldcode]
        v = int(A[q])
        if v==sid(new):
            continue
        if v!=sid(old):
            raise ValueError(('R216 旧格不合',x,y,z,v,old))
        todo.append((q,sid(new)))
    for q,state in todo:
        A[q]=state
    return len(todo)
