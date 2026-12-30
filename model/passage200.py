"""大北门北河桥四肩和门内两座三间房的墙脚。原位加托，不碰通行层。"""
CASES200=(('enclosure','大北门前院与跨河桥',1976,48),
          ('enclosure','大北门内西值房',1909,135),
          ('enclosure','大北门内东侧房',2043,135))


def plan200():
    # 官河桥。两岸栏柱下的外出边石，顺里侧同层承石各收三格。
    for x in (1969,1983):
        for z in (37,38,39,57,58,59):
            yield x,69,z,0,11165
    # 只在正身老墙下接一皮，后檐与两山连续。前檐不碰木门槛下的五格。
    for c in (1909,2043):
        for z in range(131,140):
            for d in range(-10,11):
                if z==131 or abs(d)==10 or (z==139 and abs(d)>=3):
                    yield c+d,68,z,9,6538


def apply(A,low,ox=0,oz=0):
    """按 studyP 命中原状后一次写入。完整重放返回零，局部叠写报错。"""
    def at(x,y,z):
        key=z-oz,y-low,x-ox
        if not all(0<=v<n for v,n in zip(key,A.shape)):
            raise ValueError(('passage200越界',x,y,z))
        return key
    todo=[]
    done=0
    for x,y,z,b,v in plan200():
        key=at(x,y,z)
        w=int(A[key])
        if y==69:
            dx=1 if x<1976 else -1
            if (int(A[at(x,70,z)])!=7 or int(A[at(x+dx,69,z)])!=11165
                or int(A[at(x,65,z)])!=80 or any(A[at(x,i,z)] for i in (66,67,68))):
                raise ValueError(('passage200栏肩或水位改变',x,z))
        elif int(A[at(x,69,z)])!=6538 or int(A[at(x,67,z)]) in (0,80):
            raise ValueError(('passage200房脚改变',x,z))
        if w==b:
            todo.append((key,v))
        elif w==v:
            done+=1
        else:
            raise ValueError(('passage200前态',x,y,z,w,b))
    if todo and done:
        raise ValueError('passage200混合前态')
    for key,v in todo:
        A[key]=v
    return len(todo)
