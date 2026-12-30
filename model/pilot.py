"""Prepare a model of one retained Site plot after correcting the detailed palace tree geometry."""
from compose import *
from siteio import unit,difference,save_index
from voxel import B
from zones import palace
from walk import support
from collections import Counter
import json
def main():
    check()
    out=ROOT/'tmp'/'pilot'
    out.mkdir(exist_ok=True)
    plan=json.loads((ROOT/'tmp'/'edition01'/'units'/'site.json').read_text('utf8'))
    u=next(v for v in plan['units'] if v['id']=='g50211')
    x0,y0,z0=u['origin']
    pad=48
    x0-=pad;z0-=pad;n=256+2*pad
    A=region_box(x0,z0,x0+n,z0+n)
    B0= A.copy()
    scene=B()
    palace.build(scene)
    changes=Counter()
    # Update only the newly joined tree branches for this pilot. All other differences are captured on general release.
    for (x,y,z),state in scene.blocks.items():
        if not(x0<=x<x0+n and z0<=z<z0+n and 69<=y<106):continue
        i=sid(state)
        if NAME[i] not in ('spruce_log','cherry_log'):continue
        a=z-z0,y-LOW,x-x0
        old=A[a]
        if old==0 or LEAVES[old]:
            A[a]=i
            changes[NAME[old]]+=1
    r,c=support(A)
    failures=[]
    for num,x,y,z,X,Y,Z,*_ in r:
        if max(x,z)<n-pad and min(X,Z)>=pad:
            failures.append([int(num),x0+int(x),int(y),z0+int(z)])
    print('added branches',changes,'remaining',failures[:30])
    assert len(failures)==0,failures[:10]
    buf=A[pad:-pad,:,pad:-pad]
    res=unit(out,u['id'],u['name'],x0+pad,z0+pad,difference(buf))
    assert res[0]==u
    save_index(out,[res])
    print('actual changes',np.count_nonzero(B0[pad:-pad,:,pad:-pad]!=buf),res[1]['digest'])
if __name__=='__main__':main()
