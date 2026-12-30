"""studyP 局部后置。松风萝月夹岸南水坞西南横界。墙位据图，坡级及原路留口推拟。
坐标 X,Y,Z。仅换原表土、旧斜墙侧挑一片及空位，不切旧墙、坞柱、屋檐、石路。
"""
def plan():
    # X3076 为夹岸南段斜墙，X3098 为西南角柱，Z2240 取坞南排齐线。
    # 接西面较高的山脊墙，压顶逐落。东西两截分别收在现有三列路外。
    for x in range(3077,3098):
        if 3088<=x<=3090:
            continue
        base=(71 if x<=3078 else 70 if x<=3080 else 69 if x<=3084 or x>=3096 else 68)
        top=(79 if x<=3078 else 78 if x<=3080 else 77 if x<=3082 else 76 if x<=3084
             else 75 if x<=3094 else 74)
        for y in range(base,top+1):
            old=9 if y==base else 11124 if x==3077 and y==78 else 0
            val=22863 if y==top else 6538 if y in (base,top-1) or x in (3087,3091) else 7 if y==base+1 else 6
            yield x,y,2240,old,val
        # X3097 原檐压顶，沿用旧瓦。挑石向南，旧阶内侧不做出挑。
        if x<3097:
            yield x,top+1,2240,0,23769
        if 3078<=x<=3096:
            yield x,top-1,2241,0,11124
            if x<=3086:
                yield x,top-1,2239,0,11124

def apply(A,low,ox=0,oz=0):
    def pos(x,y,z):
        k=z-oz,y-low,x-ox
        if any(i<0 or i>=a for i,a in zip(k,A.shape)):
            raise ValueError(('坞角越界',x,y,z))
        return k
    guards=((3076,79,2240,22863),(3076,80,2240,23769),(3097,75,2240,23274),
            (3098,71,2240,163),(3098,74,2240,150),
            (3088,68,2240,6538),(3089,68,2240,6),(3090,68,2240,6538))
    for x,y,z,m in guards:
        if int(A[pos(x,y,z)])!=m:
            raise ValueError(('南坞端点或石路已变',x,y,z))
    pending=[]
    done=0
    for x,y,z,v,w in plan():
        k=pos(x,y,z)
        a=int(A[k])
        if a==w:done+=1
        elif a==v:pending.append((k,w))
        else:raise ValueError(('南坞西南横界前态',x,y,z,a,v))
    if done and pending:
        raise ValueError(('局部已做，须核差分',done,len(pending)))
    for k,w in pending:A[k]=w
    return len(pending)
