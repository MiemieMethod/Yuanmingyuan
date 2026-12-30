"""蕊珠宫东夹地北界。只用在 studyP 末层，Z440 随原墙轴，屋前留口。"""

NAME='蕊珠宫东夹地北横墙'
def plan():
    # Y69..75。顺地埋石脚，既有 X3399 旧墙裙沿用。
    for x in (*range(3365,3391),*range(3394,3400)):
        ground=(68 if x<=3368 or x>=3388 else 69 if x<=3371 or x>=3383 else
                70 if x<=3373 or x>=3379 else 71)
        for y in range(69,76):
            was=(11102 if x==3365 and y==74 else 6538 if x==3399 and y==69 else
                 10 if y<ground else 9 if y==ground else 0)
            want=6538 if y<=max(69,ground) else 9230 if y<=73 else 537 if y==74 else 11102
            if was!=want:yield x,y,440,was,want
        # 前后各出半片，邻原角已有一片的留旧。
        for z in (439,441):
            if x==3365 and z==441:continue
            yield x,74,z,0,11102

def apply(A,low,ox=0,oz=0):
    def at(x,y,z):
        key=z-oz,y-low,x-ox
        if not all(0<=k<n for k,n in zip(key,A.shape)):
            raise ValueError(('R198越界',x,y,z))
        return key
    guards=((3364,73,440,9230),(3364,74,440,537),(3365,74,441,11102),
            (3399,69,440,6538),(3400,73,440,9224),(3392,68,440,11),(3393,68,440,6))
    for x,y,z,t in guards:
        if int(A[at(x,y,z)])!=t:raise ValueError(('R198相邻旧物',x,y,z))
    for x in (3391,3392,3393):
        for y in range(69,74):
            if int(A[at(x,y,440)]):raise ValueError(('R198通口',x,y))
    todo=[];done=0
    for x,y,z,b,t in plan():
        key=at(x,y,z);v=int(A[key])
        if v==b:todo.append((key,t))
        elif v==t:done+=1
        else:raise ValueError(('R198前态不符',x,y,z,v,b))
    if done and todo:raise ValueError('R198不完整')
    for key,t in todo:A[key]=t
    return len(todo)
