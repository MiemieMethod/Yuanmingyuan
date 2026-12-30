"""Total assembly QA. Covers every voxel including unit seams; emits diagnostics only."""
from compose import CACHE,ROOT,W,L,load_region,check,jsonout,region_box
from blockstates import *
from anvil import LOW,HIGH,NY
from concurrent.futures import ThreadPoolExecutor
from collections import Counter,defaultdict
from PIL import Image,ImageDraw,ImageFont
import numpy as np, ctypes, os, sys, time
p=lambda v:ctypes.c_void_p(v.ctypes.data)
def rules():
    fl=np.zeros(N,'u1')
    fl[(np.arange(N)!=0)&~LIQUID]=1
    fl[[CAVE_AIR,VOID_AIR]]=0
    fl[sid('lily_pad')]=0
    fl[STAND]|=2
    fl[PASS&~LIQUID]|=4
    fl[mask(lambda n:n in ('ladder','scaffolding','vine','weeping_vines','twisting_vines'))]|=8
    # A person can open a timber door or a gate manually. Never consider an iron door passable by hand.
    fl[mask(lambda n:(n.endswith('_door') and n!='iron_door') or n.endswith('_fence_gate'))]|=4
    for i in np.flatnonzero(SLAB):
        if PROP[i].get('type')=='bottom':fl[i]|=16
    fl[sid('lily_pad')]=0
    # flower pots and mature bamboo have collision. Tiny blooms at ankle height do not.
    i=mask(lambda n:n.startswith('potted_') or n in ['bamboo','sweet_berry_bush'])
    fl[i]&=251
    return fl
def read_grid(folder=CACHE/'grid'):
    A=np.empty((L,NY,W),'<u2')
    def part(uv):
        x,z=uv;check()
        A[512*z:512*(z+1),:,512*x:512*(x+1)]=load_region(x,z,folder)
    with ThreadPoolExecutor(8) as ex:list(ex.map(part,[(x,z)for x in range(W//512) for z in range(L//512)]))
    return A
def support(A,threads=16):
    check()
    lib=ctypes.CDLL(str(ROOT/'tmp'/'inspect.dll'))
    rec=np.empty((500000,10),'u4')
    detail=np.empty(4000000,'u4')
    f=rules()
    d,h,w=A.shape
    assert A.flags.c_contiguous and A.dtype=='u2'
    count=lib.clusters(p(A),w,h,d,LOW,p(f),p(rec),len(rec),p(detail),len(detail),threads)
    if not 0<=count<len(rec):raise ValueError(count)
    rec=rec[:count]
    total=rec[:,0].sum()
    assert total<=len(detail),total
    return rec,detail[:total]
def decode(src,w=W):
    q=src//128
    return q%w,(src%128)+55,q//w
def review(A,report,threads=16):
    rec,src=support(A,threads)
    x,y,z=decode(src,A.shape[2])
    states=A[z,y-LOW,x]
    np.savez_compressed(report/'suspended.npz',records=rec,codes=src,states=states)
    print('悬空',len(rec),'组',len(src),'格',Counter(NAME[v] for v in states).most_common(16),flush=True)
    worst=np.argsort(-rec[:,0].astype(int))[:250]
    obj=[]
    for i in worst:
        n,a,b,c,u,v,w,t,f,_=map(int,rec[i])
        types=Counter(NAME[v] for v in states[t:t+n]).most_common(5)
        obj.append(dict(n=n,box=[a,b,c,u,v,w],material=types))
    jsonout(report/'suspended.json',obj)
    print(obj[:4],flush=True)
    return rec,src
def path_rules():
    f=rules()
    for i,(name,prop) in enumerate(zip(NAME,PROP)):
        if name.endswith('_trapdoor') and prop.get('open')=='true' and prop.get('waterlogged','false')=='false':
            # 侧立的活板门贴在朝向的反侧。0.6 格宽的身体沿中线可以通过，不能横穿扇页。
            side={'east':1,'west':2,'south':3,'north':4}[prop['facing']]
            assert int(f[i])<32
            f[i]=1|4|(side<<5)
    return f
def walk(A,folder,report,threads=16):
    check()
    lib=ctypes.CDLL(str(ROOT/'tmp'/'inspect47.dll'))
    marks=json.loads((folder/'visits.json').read_text(encoding='utf8'))
    xyz=np.array([q[1:4] for q in marks],'u4')
    components=np.zeros(len(xyz),'u4')
    grid=np.zeros((L,W),'u4')
    height=np.zeros((L,W),'u1')
    counts=np.zeros(3000000,'u4')
    f=path_rules()
    count=lib.paths(p(A),W,NY,L,LOW,p(f),p(xyz),len(xyz),p(components),p(grid),p(height),p(counts),len(counts),threads)
    if not 0<count<len(counts):raise ValueError(count)
    counts=counts[:count+1]
    np.savez_compressed(report/'paths.npz',counts=counts,height=height,grid=grid,components=components)
    distinct=Counter(map(int,components))
    rows=[dict(section=i,blocks=int(counts[i]),names=[marks[j][0] for j in np.flatnonzero(components==i)]) for i,_ in distinct.most_common()]
    jsonout(report/'paths.json',rows)
    print('行走',count,'连通域',counts.sum(),'站位',len(marks),'游览点分在',len(rows),'片',[(i,k,int(counts[i]))for i,k in distinct.most_common(8)],flush=True)
    print([(r['names'][:3],r['blocks']) for r in rows[1:]],flush=True)
    palette=np.full((len(counts),3),[146,153,144],'u1')
    palette[0]=[36,68,77]
    for j,(i,n) in enumerate(distinct.most_common()):
        if not i:continue
        palette[i]=[218,231,196] if not j else ([255,163,66],[208,103,123],[157,167,227],[246,221,137],[145,210,188],[222,142,242])[j%6]
    img=Image.fromarray(palette[grid])
    draw=ImageDraw.Draw(img)
    for j,pt in enumerate(marks):
        name,u,_,v=pt[:4]
        draw.ellipse([u-9,v-9,u+9,v+9],fill='#FFF7ED' if int(components[j])==distinct.most_common()[0][0] else '#F33F32',outline='#173433',width=2)
    img.save(report/'paths.png')
def main():
    src=Path(sys.argv[1]) if len(sys.argv)>1 else CACHE/'grid'
    dst=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'tmp'/'audit01'
    dst.mkdir(exist_ok=True,parents=True)
    t=time.monotonic()
    A=read_grid(src)
    print('读取完成',time.monotonic()-t,flush=True)
    if 'walk-only' not in sys.argv:review(A,dst)
    print('连通性完成',time.monotonic()-t,flush=True)
    if 'support-only' not in sys.argv:walk(A,src,dst)
    print('身体碰撞近似检查完成',time.monotonic()-t,flush=True)
if __name__=='__main__':main()
