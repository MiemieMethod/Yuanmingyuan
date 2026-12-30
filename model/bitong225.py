"""R225 两处隔水桥。只增木石及四枚着床桩。only=2/3 分别落位或撤换。"""
CASES=[('lake','书院东北斜桥',1641,1450),('west','村庄房东北短桥',1759,1374)]
# 端排下垫至既有干岸，不掘底。基底数字是首空高度减 66。
END={1438:'2233344',1439:'1122333',1440:'1112233',1460:'4333221',1461:'5444332',
     1364:'22222',1365:'11111',1366:'11111',1367:'11111',1381:'22111'}
PILES=((1640,1447,64),(1645,1447,64),(1636,1454,65),(1639,1454,64))


def span(b,n):
    # 折行处双边收齐，顺梁错缝面接。碧三只用板厚，不伸桩。
    first,last,w,h=(1438,1461,3,71) if n==2 else (1364,1381,2,69)
    rails=set()
    posts=set()
    for z in range(first,last+1):
        c=1649-round((z-first)*16/23) if n==2 else 1760-round((z-first)*2/17)
        for x in range(c-w,c+w+1):
            side=abs(x-c)
            if z in END:
                for y in range(66+int(END[z][x-c+w]),h-1):
                    b[x,y,z]=6538
                if 66+int(END[z][x-c+w])>=h:continue
            elif n==2:
                if z in (1447,1454):b[x,h-2,z]=148
                elif side>=w-1:b[x,h-2,z]=150
            b[x,h-1,z]=11165 if z in (first,last) else 21 if side==w else 16
        if first<z<last:
            for x in (c-w,c+w):
                rails.add((x,z))
                if z in (first+1,last-1,1447,1454,1372):
                    posts.add((x,z))
            if z>first+1 and c!=prev:
                rails.update(((c+w,z-1),(prev-w,z)))
        prev=c
    for x,z in rails:
        b[x,h,z]=178 if (x,z) in posts else 11616-sum(
            mask for i,j,mask in ((1,0,16),(0,-1,8),(0,1,4),(-1,0,1)) if (x+i,z+j) in rails)
    if n==2:
        for x,z,y0 in PILES:
            for y in range(y0,69):b[x,y,z]=178
        for x in range(1648,1652):b[x,70,1437]=11165
        b[1648,69,1437]=6538
        for x in (1632,1633,1634):b[x,70,1462]=11165
        b[1653,70,1438]=11165
        for z in (1437,1438):
            b[1659,70,z]=b[1661,69,z]=13672
        # 南坡只在天然整级前嵌入踏步，沿低坎越肩。
        for z,h in ((1464,71),(1467,72),(1480,73)):
            b[1633,h,z]=13652
        for z,h in ((1483,73),(1486,72)):
            b[1633,h,z]=13632
        for z,h in ((1488,71),(1491,70),(1493,69)):
            b[1631,h,z]=13632
    else:
        for z in range(1361,1364):
            for x in (1759,1760,1761):b[x,68,z]=11165
        for x in range(1757,1761):b[x,68,1382]=11165
        b[1760,67,1382]=6538
        for x in range(1758,1761):b[x,68,1383]=11165


def edits225(only=None):
    if only not in (None,2,3):raise ValueError(only)
    b={}
    for n in (2,3):
        if only in (None,n):span(b,n)
    for (x,y,z),k in sorted(b.items()):
        yield x,y,z,80 if y<=65 else 0,k


def apply(A,low,ox=0,oz=0,*,undo=False,only=None):
    pending=[]
    for x,y,z,old,new in edits225(only):
        k=z-oz,y-low,x-ox
        if not all(0<=v<n for v,n in zip(k,A.shape)):
            raise ValueError(('R225 window',x,y,z))
        if undo:old,new=new,old
        if int(A[k])!=old:
            raise ValueError(('R225 anchor',x,y,z,int(A[k]),old))
        pending.append((k,new))
    for k,new in pending:A[k]=new
    return len(pending)


def capture(lay62,fresh62,work):
    # 第一窗以桥身与两端为界，另两窗只取东西坡接步。合成一个实物。
    area,name=CASES[0][:2]
    windows=[CASES[0],(area,name,1672,1438),(area,name,1633,1481),CASES[1]]
    first=len(fresh62)
    n=lay62(windows,work)
    rows=fresh62[first:]
    if len(rows)!=4 or sum(len(v[2])for v in rows)!=n:
        raise ValueError('R225 lay62 capture')
    fresh62[first:first+3]=[[area,name,rows[0][2]+rows[1][2]+rows[2][2]]]
    return n
