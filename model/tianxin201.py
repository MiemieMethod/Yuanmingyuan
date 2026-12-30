"""天心水面东汊北口。样式房图与书00004168的第二处短横口，非南岛铁桥。
桥材、两岸踏数和栏高为推拟。末段合成，沿用原船道、水底和睡莲。
"""

def blocks():
    # 土岸原位止于3558和3579。沿坡下只补实缺，不切西南凸岸及东侧原石。
    oldgrass={(3557,67,2835):2006,(3554,68,2836):2006,
              (3579,67,2834):2006}
    for z in range(2834,2839):
        edge=z in (2834,2838)
        for x in range(3553,3584):
            i=min(x-3553,3583-x)
            if edge and i<2:
                continue
            # 两肩落地的石枕与横枋。保持原有草坡、石脚和纵向净水。
            if x==3578:  # 东岸前一格仍是水，横枋从岸侧伸出。
                yield x,70,z,0,150
            elif i<=5:
                if ((3556<=x<=3558 and z==2834) or
                    (3555<=x<=3558 and z==2835) or
                    (x==3558 and z==2836) or
                    (3579<=x<=3581 and (x,z)!=(3579,2837))):
                    yield x,67,z,oldgrass.get((x,67,z),0),6538
                if not (z==2838 and x<=3557) and (x,z)!=(3579,2837):
                    yield x,68,z,oldgrass.get((x,68,z),0),13998 if i==0 else 11165
                if i<2:
                    continue
                yield x,69,z,0,150 if i>=4 else (21 if i==3 or edge else 11060)
                if i>=4:
                    yield x,70,z,0,11060 if i==4 and not edge else 150
            else:
                # 三道顺梁间夹底板，踏面在两头各收半级。
                yield x,70,z,0,148 if z%2==0 else 21
                if not edge:
                    yield x,71,z,0,11060 if i==6 else 16
            if edge:
                # 阑干端部逐级收头，端柱与承梁以整面相接。
                h=70 if i<=3 else 71
                if i>5:
                    yield x,71,z,0,21
                    h=72
                post=i in (2,5,10,15)
                yield x,h,z,0,163 if post else 148
                if post:
                    yield x,h+1,z,0,11060
    # 旧石桥西侧观券处后面的两个自然落差，及东岸向南回石桥的短坡。
    for x,y in ((3556,67),(3554,68)):
        yield x,y,2839,0,13998
    for z in (2835,2836,2837):
        yield 3585,68,z,0,13998

def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R201 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R201 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)
