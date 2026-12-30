"""Protect actual bank footings without filling water beside a low span."""
import numpy as np
def narrow(w):
    # No periodic wrapping at map edges.
    p=np.zeros_like(w)
    p[1:-1,:]|=w[:-2,:]&w[2:,:]
    p[:,1:-1]|=w[:,:-2]&w[:,2:]
    return p&~w
def separate(water,canal,seed,built,widen,record=None):
    """Returns the dry-footprint map. Only original water with no land order is eligible."""
    pad=widen(seed,2)
    local=pad&water&~canal
    line=(water&~pad)|canal
    base=widen(seed&~canal,2)
    under=local&~built
    spare=under&~base
    out=line|spare
    check=under
    edit=[]
    # 各岸一并消去自动铺土的孤尖。原岸、水中有桩基和明确点土处不变。
    # Limit the search to the original 2-cell automatic spread. Two passes include
    # a shoulder which is uncovered only after its neighbour is restored.
    for i in range(2):
        spur=narrow(out)&check
        edit.append(int(spur.sum()))
        out|=spur
    regained=out&~line
    assert not (regained&(built|~water|canal)).any()
    assert np.array_equal((water&~(pad&~regained))|canal,out)
    if record is not None:record(dict(gained=regained,before=line,after=out,native=water,custom=canal,built=built,excess=spare,shrink=np.array(edit),pad=local))
    return pad&~regained
