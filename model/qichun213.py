"""第84、85景。样图两道墙外的御河便跨及寝宫两口。木作、踏石、栏高可撤换。"""
CASES=[('qichun','御河西墙外便桥',3766,3254),
       ('qichun','御河东墙外便桥',3922,3254),
       ('qichun','寝宫东北汊桥',4061,2723),
       ('qichun','寝宫东北汊桥',4061,2700),
       ('qichun','寝宫东北汊桥',4061,2750),
       ('qichun','寝宫东汊斜桥',4103,2872),
       ('qichun','寝宫东汊斜桥',4120,2870),
       ('qichun','寝宫东汊斜桥',4085,2870)]


def rail(x,y,z,axis,post):
    yield x,y,z,0,163 if post else axis
    if post:
        yield x,y+1,z,0,11060


def side213(x,z):
    # 借原驳岸安枕。桥面高半步进、半步出，中间直通三列。
    for j in range(-2,3):
        u=x+j
        for k in range(-9,10):
            v=z+k
            if abs(k)==9:
                if abs(j)<2:
                    yield u,69,v,0,13998
                continue
            if abs(k)<=6 and ((x==3766 and -6+(j+2)//2<=k<=4+(j+2)//2)
                              or (x==3922 and -5-(j+1)//2<=k<=5-(j+1)//2)):
                # 斜岸逐排止梁，水面以上两格均空。
                yield u,68,v,0,150 if j%2==0 else 148
            yield u,69,v,0,11165 if abs(k)==8 else 148 if abs(j)==2 else 16
            if abs(j)==2 and abs(k)<8:
                yield from rail(u,70,v,150,abs(k)in(7,4,0))


def north213(x,z):
    # 北岸略低。上游不放水中柱，睡莲仍在原层。
    plants={(-2,-14):2006,(2,-14):2075}
    for j in range(-2,3):
        u=x+j
        for k in range(-15,16):
            v=z+k
            if abs(k)>=14:
                if k!=15:
                    yield u,67,v,plants.get((j,k),0),6538
                yield u,68,v,0,11165 if k==-15 else 7
            else:
                yield u,68,v,0,150 if j%2==0 else 148
            if k==-15:
                continue
            yield u,69,v,0,(11060 if k==-14 and abs(j)<2 else
                           11165 if k>=14 else 148 if abs(j)==2 else 16)
            if abs(j)==2:
                yield from rail(u,70,v,150,abs(k)in (14,10,5,0))


def northshoe213(x,z):
    for i in range(x-1,x+2):
        yield i,67,2707,2006 if i==x else 0,6538
        yield i,68,2707,0,11165
        yield i,68,2706,0,7


def southshoe213(x,z):
    for i in range(x-1,x+2):
        yield i,68,2739,0,6538
        yield i,69,2739,0,11165
        yield i,70,2741,0,13998


def diagonal213(x,z):
    # 沿西南至东北方向横过主汊，错缝外角加并头，避免仅对角相触。
    for u in range(4090,4117):
        shift=max(-2,min(2,(u-x+2)//5))
        for j in range(-2,3):
            v=z+j-shift
            if u==4116:
                if j==-2:
                    yield u,67,v,0,7
                continue
            if u in (4090,4115):
                if j in (-1,0,1):
                    if u==4090 or j<1:
                        yield u,67,v,0,7
                    yield u,68,v,0,13998
                continue
            end=u in (4091,4092,4114)
            yield u,67,v,0,6538 if end else (148 if j%2==0 else 150)
            yield u,68,v,0,11165 if u in (4091,4114) else 150 if abs(j)==2 else 16
            if abs(j)==2:
                yield from rail(u,69,v,148,u in (4096,4101,4106,4111,4114) or (u==4092 and j==-2))
    for u in (4096,4101,4106,4111):
        v=z+2-(u-x+2)//5+1
        yield u,67,v,0,150
        yield u,68,v,0,21
        yield u,69,v,0,21
        yield u-1,67,v-5,0,150
        yield u-1,68,v-5,0,21
        yield u-1,69,v-5,0,21


def eastshoe213(x,z):
    yield x-1,68,z,0,13998
    yield x-1,68,z-1,0,13998


def westshoe213(x,z):
    # 山脚原地两次降整格，补散踏，东去取斜桥。
    yield x,69,z-2,0,13998
    yield x,68,z+3,0,13998
    yield x+4,67,z+5,0,7


def apply(A, low, ox=0, oz=0, which=None):
    changes=[]
    for j,fn in enumerate((side213,side213,north213,northshoe213,southshoe213,diagonal213,eastshoe213,westshoe213)):
        if which is not None and j!=which:
            continue
        for x,y,z,o,n in fn(*CASES[j][-2:]):
            p=z-oz,y-low,x-ox
            assert 0<=p[0]<A.shape[0] and 0<=p[1]<A.shape[1] and 0<=p[2]<A.shape[2]
            v=int(A[p])
            if v==n:
                continue
            if v!=o:
                raise ValueError(('qichun213',CASES[j][1],x,y,z,v,o,n))
            changes.append((p,n))
    for p,n in changes:
        A[p]=n
    return len(changes)

