"""绿满轩北岛。样097-2与086-4均有两口，东口未题桥材。只写冻结格。"""

def blocks():
    # 西北木桥。只在桥底补托板木，不改面板、两排桩、栏杆、石口和通水高度下两格。
    for z in range(3105,3124):
        for x in range(2445,2452):
            if x in (2445,2451) and z==3116:
                continue
            if z in (3105,3116,3123):
                yield x,68,z,0,162
            elif x in (2445,2448,2451):
                yield x,68,z,0,164

    # 双亭与桥头之间有一勾石笔。顺原坡过渡，不把贴岸石列当作山洞或新房。
    for x,z,k in ((2444,3132,13998),(2444,3133,13968),(2444,3135,13998),
                  (2443,3136,13968),(2443,3137,13998),(2443,3138,13968),
                  (2443,3139,13998),(2443,3140,13968)):
        yield x,68,z,0,k
    for x,z,k,c in ((2445,3131,13998,20940),(2445,3132,13968,6),
                    (2445,3133,13998,20940),(2445,3135,13968,6),
                    (2444,3136,13998,6),(2444,3137,13968,20940),
                    (2444,3138,13998,20940),(2444,3139,13998,6)):
        yield x,68,z,9,c
        yield x,69,z,0,k

    # 东北汊。d=x-z 由岛向岸递增，w=x+z-5644。错缝相接，避免边木仅角接。
    # 六道排木落在现状河床，水下只置换桩位原水格。尺寸、排数、边护与踏木推拟。
    depths={-576:(2,1),-564:(3,2),-552:(3,3),-540:(3,3),-528:(2,2),-516:(1,1)}
    # 两岸都收在原水陆分界上。最外沿削去离水的角，不盖住可走浅岸。
    for d in range(-581,-512):
        for w in range(-4+(d%2),5,2):
            x,z=(5644+w+d)//2,(5644+w-d)//2
            if d==-581 and w>0 or d==-580 and w==4 or d==-514 and w==-4 or d==-513 and w<0:
                continue
            outer=abs(w)>=3
            pair=d in depths and abs(w)==4
            # 岛端、山端起步由67.5渐升至70。仅斜桥中段设低护，不挤占坡肩。
            h=min(140,135+max(0,(d+580)//2),135+max(0,(-d-513)//2))
            y=(h-1)//2
            if pair:
                for k in range(66-depths[d][int(w>0)],y-1):
                    yield x,k,z,80 if k<=65 else 0,163
            if outer or d in depths or d-1 in depths or abs(w)<=1 or h<140:
                yield x,y-1,z,0,162 if d in depths or d-1 in depths or d%2 else 164
            guard=outer and -576<=d<=-516
            yield x,y,z,0,163 if pair else 21 if guard else 11060 if h%2 else 21 if outer else 16
            if guard:
                if pair:
                    yield x,y+1,z,0,163
                    yield x,y+2,z,0,11060
                else:
                    yield x,y+1,z,0,11060
    # 岸上不切坡。每道高差只在低的一侧铺半级踏石，留出沿水走法。
    for x,y,z,old in ((2526,68,3118,0),(2527,68,3118,0),(2528,67,3115,0),(2529,67,3115,0),
                       (2567,67,3077,0),(2567,67,3078,0),(2568,68,3075,0),(2568,67,3077,2006),
                       (2567,69,3073,0),(2569,69,3074,0),
                       (2554,69,3062,0),(2555,69,3062,0),(2556,69,3062,0)):
        yield x,y,z,old,13998

def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R194 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R194 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)
