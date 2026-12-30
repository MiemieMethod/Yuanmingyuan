"""四宜书屋小灰棚。故宫书00004168小框与样091-5分期。用旧墙为背，不改旧口。"""
def yards():
    # x1,z1,x2,z2，敞口方向。北外列八间另见 _siyi_north_sheds。
    return (
        (2933,2625,2936,2629,'n'),(3032,2625,3035,2629,'n'),
        (2938,2650,2941,2654,'e'),(3027,2650,3030,2654,'w'),
        (2938,2690,2941,2693,'n'),(2938,2695,2941,2698,'e'),
        (2947,2695,2950,2698,'w'),(3018,2695,3021,2698,'e'),
        (3027,2688,3030,2693,'pass'),(3027,2695,3030,2698,'w'),
        (3032,2696,3036,2699,'e'))
def blocks():
    # 两道穿堂签正对南北短框。东间北口在样091-5另见朱添，按故宫画样作较晚状态。
    for c in (2948,3019):
        for x in range(c-1,c+2):
            yield x,69,2621,0,13998
            yield x,70,2623,6538,0
            yield x,71,2623,16,0
            for y in (72,73):
                yield x,y,2623,11439 if x==c else 5946,0
            yield x,74,2623,9216,148
    # 四壁中借旧墙的部位。墙帽半片处保留原有瓦口。
    for x0,z0,x1,z1,face in yards():
        for z in range(z0,z1+1):
            for x in range(x0,x1+1):
                side=face in ('e','w')
                cut=(z in (z0,z1)) if side else (x in (x0,x1))
                t={'n':z-z0,'e':x1-x,'w':x-x0,'pass':z-z0}[face]
                post=cut and t in (0,x1-x0 if side else z1-z0)
                # 东值房北柱对齐原门框，不封两山，旧走法仍能从檐下穿。
                if post:
                    yield x,69,z,0,11165
                    for h in (70,71):yield x,h,z,0,163
                elif face!='pass' and not side and (z==z1 or cut and x not in (2936,2938,3030,3032)):
                    yield x,69,z,0,6538
                    yield x,70,z,0,16
                    yield x,71,z,0,16
                elif side and cut and z not in (2650,2695,2696):
                    yield x,69,z,0,6538
                    yield x,70,z,0,16
                    yield x,71,z,0,16
                # 低檩与穿枋，前檐下留足三格。屋面向院内落水。
                yield x,72,z,0,(150 if side else 148) if not cut or t==0 else (148 if side else 150)
                cap=x in (2936,2938,2950,3018,3030,3032) or z in (2650,2693,2695,2696) and (z!=2696 or x>=3032)
                if not cap:
                    yield x,73,z,0,23358 if t==0 else 23274
                    if t>=(3 if face=='pass' else 2):yield x,74,z,0,23358

def apply(A,low,ox=0,oz=0):
    """原址校验全部通过后再写。局部试验用 ox, oz，合稿默认零。"""
    edits={}
    for x,y,z,a,b in blocks():
        k=(z-oz,y-low,x-ox)
        if k in edits or a==b or not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R206 range',x,y,z))
        edits[k]=(a,b)
    if all(int(A[k])==b for k,(a,b) in edits.items()):
        return 0
    for k,(a,b) in edits.items():
        if int(A[k])!=a:
            raise ValueError(('R206 anchor',k[2]+ox,k[1]+low,k[0]+oz,int(A[k]),a))
    for k,(a,b) in edits.items():
        A[k]=b
    return len(edits)
