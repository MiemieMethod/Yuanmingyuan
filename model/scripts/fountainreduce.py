"""只剔除整个体积被同组固体包住的构件。透明水束保留，分层后无空洞。"""
from fountain import *
import ctypes
def reduce(g,depth=15):
    b,k,m,p,s,q=map(np.array,zip(*g['rows']))
    h=s*.5
    A=Rotation.from_quat(q).as_matrix()
    c=p+(A@h[...,None]).squeeze(-1)
    data=np.ascontiguousarray(np.column_stack([c,h,A.transpose(0,2,1).reshape(-1,9)]),'d')
    classes=np.ascontiguousarray(k,'i4')
    wet=((b%2)==1)|np.isin(m,[24,25,26])
    classes[wet]=np.arange(np.sum(wet))+100
    mask=np.zeros(len(k),'i4')
    lib=ctypes.CDLL(str(ROOT/'tmp'/'cover47.dll'))
    ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
    n=lib.cover47(ptr(data),ptr(classes),len(k),depth,ptr(mask))
    assert int(mask.max())==n==np.count_nonzero(mask)
    assert not mask[wet].sum()
    return dict(source=fingerprint(g['rows']),order=mask.tolist(),depth=depth,guard=.000032,removed=n)
if __name__=='__main__':
    g=assemble(raw=True)
    rec=reduce(g)
    print(len(g['rows']),rec['removed'],Counter(v[1]for v,i in zip(g['rows'],rec['order'])if i))
    if 'write' in sys.argv:save(reference/'reduce.json',rec)
