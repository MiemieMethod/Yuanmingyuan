from routebase import *
from blockstates import sid,PROP
from walkshape import catalog,closed_floor
import numpy as np
import ctypes as c
import time,os,sys,zlib,concurrent.futures,hashlib
B=59
D=cache/'图块'
D.mkdir(exist_ok=True,parents=True)
grid=compose.CACHE/'lettergrid'
WIDTH,DEPTH=w.W,w.L
ct=c.c_int;ptr=c.c_void_p
def speed():
    dll=c.CDLL(str(lib/'footnet.dll'))
    dll.init.argtypes=[ct,ptr,ptr,ptr];dll.init.restype=None
    dll.scan.argtypes=[ct,ct,ptr,ptr,ptr,c.c_uint];dll.scan.restype=ct
    a=catalog()
    idx=np.zeros(len(a)+1,'i4')
    idx[1:]=np.cumsum([len(q)for q in a])
    boxes=np.asarray([v for q in a for v in q],dtype='f8')
    flag=np.array([int(closed_floor(i))+(2 if n=='water'else 4 if n=='piston_head'else 0)for i,n in enumerate(NAME)],'u1')
    assert idx[-1]==len(boxes)
    dll.init(len(a),idx.ctypes.data,boxes.ctypes.data,flag.ctypes.data)
    return dll
def run(dll,x,z,W,H):
    # force a one-column border. Out of map supplies air.
    a=compose.region_box(x-1,z-1,x+W+1,z+H+1,grid)
    a=np.ascontiguousarray(a[:,60-compose.LOW:119-compose.LOW].transpose(0,2,1))
    f=np.empty((H,W),'u1')
    o=np.empty((W*H*7,3),'u2')
    size=dll.scan(W,H,a.ctypes.data,f.ctypes.data,o.ctypes.data,len(o))
    assert size>0 or size==0 and not f.any(),(x,z,size)
    assert size==int(f.sum())
    return f,o[:size]
def pack(dll,key):
    compose.check()
    x,z=key
    f,o=run(dll,x*512,z*512,512,512)
    file=D/f't{x}-{z}.z'
    file.write_bytes(zlib.compress(f.tobytes()+o.tobytes(),3))
    return len(o),file.stat().st_size
def get(x,z):
    src=zlib.decompress((D/f't{x}-{z}.z').read_bytes())
    return np.frombuffer(src,'u1',512*512).reshape(512,512),np.frombuffer(src,'u2',offset=512*512).reshape(-1,3)
def index(n):
    q=np.zeros(n.size+1,dtype='u4')
    np.cumsum(n,out=q[1:],dtype='u4')
    return q
def combine():
    S=np.empty((DEPTH,WIDTH),'u1')
    parts=[]
    for z in range(DEPTH//512):
        ps=[get(x,z)for x in range(WIDTH//512)]
        S[z*512:z*512+512]=np.hstack([f for f,o in ps])
        starts=[index(np.sum(f,axis=1))for f,o in ps]
        parts.append(np.vstack([o[a[i]:a[i+1]]for i in range(512)for a,(f,o)in zip(starts,ps)]))
    P=np.vstack(parts)
    I=index(S)
    assert I[-1]==len(P)
    return I,P
DIRS=[(1,0),(0,1),(-1,0),(0,-1)]
def test(dll,x,z,W=63,H=63):
    n,o=run(dll,x,z,W,H)
    g=w.Walkable(compose.region_box(x-3,z-3,x+W+4,z+H+4,grid)[:,60-compose.LOW:119-compose.LOW],x-3,z-3,60)
    i=index(n)
    ok=0
    for a in range(W*H):
        X=x+a%W;Z=z+a//W
        actual=g.at(X,Z)
        r=o[i[a]:i[a+1]]
        assert [v/32 for v in r[:,0]]==[t for t,c in actual],(X,Z,actual,r)
        for k,(v,m,c)in enumerate(r):
            p=(X,v/32,Z)
            for j,(dx,dz)in enumerate(DIRS):
                q=g.step(p,dx,dz)
                if q and g.step(q,-dx,-dz)!=p:q=None
                u=(int(c)>>(4*j))&15
                if u:q2=(X+dx,g.at(X+dx,Z+dz)[u-1][0],Z+dz)
                else:q2=None
                assert q==q2,(p,dx,dz,q,q2,c,g.at(X,Z))
                ok+=1
    print('verified',x,z,len(o),ok,flush=True)
def main():
    start=time.time()
    dll=speed()
    if 'test'in sys.argv:
        for x,z in [(1472,941),(1269,2481),(3248,1898),(4719,794),(2061,2512),(2655,3047)]:test(dll,x,z)
    if 'tiles'in sys.argv:
        work=[(x,z)for z in range(DEPTH//512)for x in range(WIDTH//512)]
        N=0;B=0
        compose.load_region=lru_cache(38)(compose.load_region.__wrapped__)
        with concurrent.futures.ThreadPoolExecutor(7)as pool:
            for i,(n,b)in enumerate(pool.map(lambda key:pack(dll,key),work)):
                N+=n;B+=b
                if i%11==10:print(round(time.time()-start,2),'tiles',i+1,N,B,flush=True)
        print('PASS packed',N,B)
    if 'combine'in sys.argv:
        I,P=combine()
        print('PASS nodes',len(P),np.bincount(np.diff(I).astype('i4')),hashlib.sha256(P.tobytes()).hexdigest())
        print('surface',Counter(NAME[int(i)]for i in P[:30000,1]).most_common(15))
if __name__=='__main__':main()
