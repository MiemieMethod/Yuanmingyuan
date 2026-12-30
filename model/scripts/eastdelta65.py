"""含晖园、东溪一局部，两版水面同窗对照。分离体另列。"""
from lineplate65 import *
from scipy import ndimage as nd
from collections import Counter
tag=read(sub/'含晖园内外水格.json');x,z,X,Z=tag['box'];lut=np.array([v=='water'for v in NAME],np.bool_)
def sample(path):
 checkSRC(path)
 b=c.region_box(x,z,X,Z,path)[:,65-c.LOW,:].copy()
 k,n=nd.label(lut[b]);key=k[2699-z,2194-x]
 assert key and key==k[2838-z,2192-x]
 return b,k==key
r0,f0=sample(old);r1,f1=sample(cur)
wet0=lut[r0];wet1=lut[r1];surf=[int(f0.sum()),int(f1.sum())]
assert surf[0]==read(tmp/'audit74/east-delta64.json')['area'][1]==182468 and surf[1]>0
AA=(wet0!=wet1);BB=(f0!=f1)
a0,s=nd.label(AA|BB,np.ones((3,3)))
pts=[]
for v,u in zip(*np.nonzero(a0)):
 pts.append([int(u+x),int(v+z),NAME[r0[v,u]],NAME[r1[v,u]],int(f0[v,u]),int(f1[v,u]),int(a0[v,u])])
areas=[]
for i,b in enumerate(nd.find_objects(a0),1):
 j,k=b
 a1=a0[b]==i
 areas.append(dict(group=i,xz=[k.start+x,j.start+z,k.stop+x-1,j.stop+z-1],change=int(a1.sum()),new=int(((~wet0[b])&wet1[b]&a1).sum()),lost=int((wet0[b]&(~wet1[b])&a1).sum()),connected=int(((~f0[b])&f1[b]&a1).sum()),split=int((f0[b]&(~f1[b])&a1).sum())))
s1=sum(v['new']for v in areas);s2=sum(v['lost']for v in areas)
assert s1-s2==int(wet1.sum())-int(wet0.sum())
assert sum(v['connected']-v['split']for v in areas)==surf[1]-surf[0]
print('PASS',len(pts),s,s1,s2,int((AA!=BB).sum()),'area',surf,'Y65',int(wet0.sum()),int(wet1.sum()),flush=True)
print(sorted(areas,key=lambda r:-r['change'])[:6])
write(a/'east-delta65.json',dict(sha=links['archives'],measure='含晖园两水口所在 Y65 四邻连通体。统计截在所列窗口内，右下界不含。变化片以八邻分组。',box=tag['box'],area=surf,wet=[int(wet0.sum()),int(wet1.sum())],added=s1,retired=s2,blocks=areas,fields=['X','Z','64 版','65 版','旧版属该水体','本版属该水体','片号'],points=pts))
