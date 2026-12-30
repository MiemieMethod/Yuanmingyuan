"""北楼门前院外北河石桥。补展肩下断开的两皮砖脚和一皮面石，不改栏、路及水。"""
CASES211=(('enclosure','大北门前院与跨河桥',1976,34),
          ('enclosure','大北门前院与跨河桥',1976,62))

def _shoulders211():
    # 半宽从 8 到 13。按图73已有的两堍外廓，接入较窄的旧基。
    for dz in (-1,1):
        for dx in (-1,1):
            for r in range(12,18):
                w=r-4
                for i in range(w if r<=13 else w-1,w+1):
                    x,z=1976+dx*i,48+dz*r
                    yield x,65,z,10,6538
                    yield x,66,z,10,6538
                    if r not in (12,14) or i!=w:
                        yield x,67,z,10,7

DELTA211=tuple(_shoulders211())

def apply(A,LOW,X=0,Z=0):
    def slot(x,y,z):
        k=z-Z,y-LOW,x-X
        if not all(0<=j<n for j,n in zip(k,A.shape)):
            raise ValueError(('passage211边界',x,y,z))
        return k
    pending=[]
    for x,y,z,b,v in DELTA211:
        k=slot(x,y,z)
        if y==65:
            r=abs(z-48)
            if (int(A[slot(x,68,z)])!=(7 if r==17 else 6538) or
                int(A[slot(x,64,z)])!=10 or
                (r in (12,14) and abs(x-1976)==r-4 and int(A[slot(x,67,z)])!=7)):
                raise ValueError(('passage211堍脚或堍面改变',x,z))
        t=int(A[k])
        if t==b:
            pending.append((k,v))
        elif t!=v:
            raise ValueError(('passage211原状',x,y,z,b,t))
    if pending and len(pending)!=len(DELTA211):
        raise ValueError('passage211混合前态')
    for k,v in pending:
        A[k]=v
    return len(pending)
