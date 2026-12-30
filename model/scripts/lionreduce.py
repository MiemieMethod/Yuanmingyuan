"""藏在实心部件之内的方块才删。以正交盒解析证明，不依赖相机可见性。"""
from lionlens import *
def refine(g,mode,depth):
    piles={'parts':list(range(14)),'assemblies':[0,0,0,0,1,1,1,2,3,4,4,4,5,6],'all':[0]*4+[1]*10}
    arr=[]
    for b in range(2):
        v=mesh(g,b)[:,:15].copy()
        groups=np.array([piles[mode][x[1]]for x in g['rows']if x[0]==b],dtype='i4')
        assert v.shape[0]==len(groups)
        mask=np.zeros(len(v),'i4')
        lib=ctypes.CDLL(str(ROOT/'tmp'/'cover47.dll'))
        ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
        k=lib.cover47(ptr(v),ptr(groups),len(v),depth,ptr(mask))
        assert int(mask.max())==k==np.count_nonzero(mask)
        arr.extend(mask.tolist())
    return dict(fingerprint=fingerprint(g['rows']),budget=depth,scheme=mode,piles=piles[mode],guard=0.000032,order=arr)
if __name__=='__main__':
    g=assemble(raw=True)
    for mode in (['assemblies']if 'write' in sys.argv else ['parts','assemblies','all']):
        c=refine(g,mode,13)
        print(mode,len(c['order']),sum(k!=0 for k in c['order']),Counter(q[1]for q,k in zip(g['rows'],c['order'])if k),flush=True)
        if 'write' in sys.argv:save(reference/'reduce.json',c)
