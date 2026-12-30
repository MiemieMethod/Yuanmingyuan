"""Match cells in each reported cluster to their original zone and material."""
from walk import *
from stage import arrays,ZONES
from PIL import Image
def match(folder):
    scan=np.load(folder/'suspended.npz')
    r,c,states=[scan[k] for k in ('records','codes','states')]
    oi=np.argsort(c)
    sorted_c=c[oi]
    owners=np.zeros(len(c),'u1')
    labels=['grove','enclosure',*ZONES]
    for n,name in enumerate(labels[1:],1):
        check()
        x,y,z,i=arrays(name)
        addr=((z.astype('u4')*W+x)*128+y-55).astype('u4')
        where=np.searchsorted(sorted_c,addr)
        v=where<len(c)
        loc=np.nonzero(v)[0]
        m=addr[loc]==sorted_c[where[loc]]
        src=loc[m]
        owners[oi[where[src]]]=n
    for j,name in enumerate(labels):
        rows=[]
        for a in r:
            k,x,y,z,u,v,w,start,s,head=map(int,a)
            if j not in owners[start:start+k]:continue
            group=Counter(NAME[t]for t in states[start:start+k])
            rows.append([x,y,z,u,v,w,k,dict(group.most_common(12))])
        rows.sort(key=lambda a:-a[6])
        jsonout(folder/(name+'.json'),rows)
        ctr=Counter(NAME[t]for t in states[owners==j])
        print(name,len(rows),int((owners==j).sum()),ctr.most_common(6),flush=True)
    with np.load(folder/'paths.npz')as walk:
        m=walk['grid'];palette=np.full((len(walk['counts']),3),[142,143,121],'u1')
        palette[0]=[29,62,87]
        palette[1:13]=[[218,231,196],[178,142,151],[252,171,66],[206,109,127],[157,167,227],[255,255,140],[210,85,66],[145,210,188],[222,142,242],[66,201,169],[246,222,160],[133,206,132]]
        rgb=palette[m]
        img=Image.fromarray(rgb)
        img.thumbnail((1408,1024))
        img.save(folder/'walks.png')
if __name__=='__main__':match(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'tmp'/'audit01')
