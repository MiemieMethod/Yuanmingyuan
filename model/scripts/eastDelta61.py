"""比邻两版复读栅格，查含晖园东部连通分量增减的全部位置。"""
from eastbank61 import *
from collections import Counter
import json
def one(g):
    m=read(g.parent/'Java复读.json');assert not m['different'] and m['zip']in links['archives']
    for i in m['rows']:
        if bx//512<=i['x']<=(ex-1)//512 and bz//512<=i['z']<=(ez-1)//512:
            assert sha(g/f"{i['x']}-{i['z']}.deflate")==i['sha']
    b=c.region_box(bx,bz,ex,ez,g)[:,65-c.LOW,:].copy()
    mask=np.asarray([NAME[i]=='water'for i in range(len(NAME))],dtype=np.bool_)[b]
    ids,_=nd.label(mask);sel=ids[2699-bz,2194-bx];assert sel>0
    return b,mask,ids==sel
if __name__=='__main__':
    x,m,q=one(old);y,n,u=one(cur)
    out={'sha':links['archives'],'area':[int(q.sum()),int(u.sum())],'points':[]}
    print('all',m.sum(),n.sum(),q.sum(),u.sum(),np.sum((u!=q)&(m==n)))
    assert not np.any((q!=u)&(m==n))
    changed=np.argwhere(q!=u)
    for iz,ix in changed:
        out['points'].append([int(ix+bx),int(iz+bz),NAME[x[iz,ix]],NAME[y[iz,ix]]])
    print(Counter((v[2],v[3])for v in out['points']))
    ids,_=nd.label(nd.maximum_filter((q!=u),size=7))
    for j,p in enumerate(nd.find_objects(ids),1):
        pos=np.argwhere((q!=u)&(ids==j));print(len(pos),int(pos[:,1].min())+bx,int(pos[:,0].min())+bz,int(pos[:,1].max())+bx,int(pos[:,0].max())+bz)
    assert out['area']==[183397,183339]
    write(a/'east-delta61.json',out)
