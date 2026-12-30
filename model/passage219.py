"""松风萝月夹岸东界。样097-2、086-4及展品三示细线。
在斜墙与南坞北檐间取一列墙。两条现行路保持敞口，端点、墙高和坡踏推拟。
"""
LABEL219='松风萝月夹岸东界'
CASES219=tuple(('enclosure',LABEL219,3121,z)for z in (2149,2180,2211))
BANK219=((3120,69,2189),(3122,69,2200),(3120,69,2220))
GAPS219=((2148,2156),(2193,2197))

def section219(z):
    if z==2225:
        return 67,73
    if z<=2142 or 2183<=z<=2200 or 2218<=z:
        ground=68
    elif z<=2158 or 2176<=z<=2182 or z in (2201,2202,2203) or 2210<=z<=2217:
        ground=69
    elif 2163<=z<=2167 or z in (2206,2207):
        ground=71
    else:
        ground=70
    # 树枝下收低，南端止于旧坞檐。随山收升一格。
    top=74
    if z<=2137 or 2143<=z<=2158 or 2173<=z<=2182 or 2203<=z<=2217:top=75
    if 2159<=z<=2172:top=76
    return ground,top

def blocks219():
    for z in range(2134,2226):
        if any(i<=z<=j for i,j in GAPS219):
            continue
        base,top=section219(z)
        surface={2134:6,2157:1,2158:22388,2184:11,2185:11,2200:11}.get(z,9)
        for y in range(base,top+1):
            old=surface if y==base else (
                {(2134,74):11124,(2160,71):2005,(2206,72):2005,(2217,70):2077}.get((z,y),0))
            if y==top and z!=2225:
                val=22863
            elif y in (base,top-1) or z in (2147,2157,2192,2198) or z==2225 and y==73:
                val=6538
            else:
                val=7 if y==base+1 else 6
            yield 3121,y,z,old,val
        if z!=2225:
            yield 3121,top+1,z,0,23769
    for x,y,z in BANK219:
        yield x,y,z,0,13998

DELTA219=tuple(blocks219())

def apply(A,LOW,X=0,Z=0):
    def pos(x,y,z):
        k=z-Z,y-LOW,x-X
        if not all(0<=i<n for i,n in zip(k,A.shape)):
            raise ValueError(('夹岸东界越界',x,y,z))
        return k
    for z,y,v in [(2133,74,6538),(2133,75,22863),(2225,74,148),
                  (2225,75,23358),(2226,71,163),(2226,73,163),
                  (2152,69,118),(2195,68,6)]:
        if int(A[pos(3121,y,z)])!=v:
            raise ValueError(('斜墙、旧坞或道路有变',z,y,v))
    todo=[]
    for x,y,z,b,v in DELTA219:
        k=pos(x,y,z)
        t=int(A[k])
        if t==b:todo.append((k,v))
        elif t!=v:raise ValueError(('东界异态',x,y,z,t,b))
    if todo and len(todo)!=len(DELTA219):raise ValueError('东界混合前态')
    for k,v in todo:A[k]=v
    return len(todo)
