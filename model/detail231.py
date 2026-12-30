"""万花阵。仅改南起两段外弧栏及六处失接的转缝，平面转折依第五幅离散。"""
NAME='阵心圆亭'
def cases(ox=0,oz=0):
    return [('europe',NAME,3500-ox,478-oz)]
def edits():
    out=[]
    for side in (-1,1):
        def put(u,z,y,k,h):out.append((3500+u*side,y,478+z,k,h))
        # 起步端、第一转、第二转。原来只角接的基石均接落到底。
        for u,v,t in ((4,11,70),(6,10,70),(10,6,71)):
            for y in range(69,t):
                put(u,v,y,0,537 if y==t-1 else 5)
            put(u,v,t,0,9096)
        put(6,10,71,0,13986)
        # 透雕简作隔花开孔，半板保留上沿。原有瓶钮、扶梯和石座不移。
        east=side==1
        put(4,10,70,11472 if east else 11487,13984)
        put(6,9,71,11472 if east else 11487,9096)
        for a in range(7,10):
            put(a,16-a,71,11479 if east else 11464,13984)
            if a<9:put(a,15-a,71,11468 if east else 11483,9096)
        put(10,5,71,11480,9096)
    return out

def apply(A,low,ox=0,oz=0):
    todo=[]
    for x,y,z,k,h in edits():
        pos=z-oz,y-low,x-ox
        val=int(A[pos])
        if val==k:todo.append((pos,h))
        elif val!=h:raise ValueError((NAME,x,y,z,k,val,h))
    for pos,h in todo:A[pos]=h
    return len(todo)
