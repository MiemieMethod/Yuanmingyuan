"""G1771。延续斜墙与台内现有砖脚一皮，保留柱下原石与两道门槛下铺设。"""
CASES201=(('enclosure','松风萝月西北夹岸横屋',3076,2192),)


def plan201():
    for z in range(2187,2198):
        for x in range(3061,3092):
            if x not in (3061,3091) and z not in (2187,2197):
                continue
            if 3073<=x<=3079 or (z==2187 and x in (3071,3072)):
                continue
            was={(3091,2196):11,(3091,2197):22388}.get((x,z),9)
            yield x,68,z,was,6538


def apply(A,low,ox=0,oz=0):
    """先验两端接头、正身砖脚及原土。已全部匹配后态则不再写入。"""
    def at(x,y,z):
        key=z-oz,y-low,x-ox
        if not all(0<=v<n for v,n in zip(key,A.shape)):
            raise ValueError(('passage201越界',x,y,z))
        return key
    for x in (3060,3092):
        if any(A[at(x,y,2192)]!=v for y,v in ((68,6538),(74,6538),(75,22863),(76,23769))):
            raise ValueError(('passage201原斜墙接头变化',x))
    todo=[]
    done=0
    for x,y,z,b,v in plan201():
        key=at(x,y,z)
        if A[at(x,69,z)]!=6538 or A[at(x,67,z)]!=10 or A[at(x,70,z)] not in (6,6538):
            raise ValueError(('passage201台基变化',x,z))
        w=int(A[key])
        if w==b:
            todo.append((key,v))
        elif w==v:
            done+=1
        else:
            raise ValueError(('passage201前态',x,y,z,w,b))
    if todo and done:
        raise ValueError('passage201混合前态')
    for key,v in todo:
        A[key]=v
    return len(todo)
