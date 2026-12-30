from footnet import *
from collections import defaultdict,Counter
from itertools import chain
from functools import cached_property
station=w.read(w.AUDIT/'register.json')
routes=w.read(w.AUDIT/'walk-all.json')
route_by_id={r['no']:r for r in routes}
DIRS=[(1,0),(0,1),(-1,0),(0,-1)]
places={q['id']:tuple(q['place'][:3])for q in station if q.get('place')}
out1=cache
out1.mkdir(exist_ok=True)
def weight(n):
    if n.endswith(('_leaves','_wall','_fence','_gate','_door','_log','_stem','_hyphae','_sapling','_pane','_glass','_bed','_head','_candle','_button','_pressure_plate','_anvil','_shulker_box')):return 255
    if n in ('barrier','farmland','bamboo','lantern','sea_lantern','glass','cactus','mangrove_roots','muddy_mangrove_roots','lily_pad','iron_bars','hay_block','bookshelf','flower_pot','chest','lectern','cauldron','daylight_detector','hopper','enchanting_table','end_rod','bell','anvil','carved_pumpkin','scaffolding','grindstone','chain','composter','barrel','torch','bell','snow_block','mud','pointed_dripstone'):
        return 255
    if n in ('stone_bricks','polished_andesite','smooth_stone','dirt_path','packed_mud','polished_diorite'):return 6
    if n in ('stone','andesite','gravel','diorite','coarse_dirt'):return 9
    if n.endswith(('_stairs','_slab','_planks','_carpet')):return 8
    if n in ('sand','grass_block','moss_block','dirt','podzol','tuff','clay','rooted_dirt','mossy_cobblestone','cobblestone','granite'):return 24
    return 28
def save(path,q):
    path.write_text(json.dumps(q,ensure_ascii=False,separators=(',',':')),'utf8')
class Graph:
    def __init__(self):
        self.i,self.p=combine()
        self.N=len(self.p)
        self.dll=c.CDLL(str(lib/'roadnet.dll'))
        self.gargs=[WIDTH,DEPTH,self.i.ctypes.data,self.p.ctypes.data]
        self.gtypes=[ct,ct,ptr,ptr]
        self.d=defaultdict(set)
        self.vec={}
        self.rnodes={}
        self.badEdges=[]
        self.assess()
    @cached_property
    def xz(self):return np.repeat(np.arange(WIDTH*DEPTH,dtype='u4'),np.diff(self.i).astype('i4'))
    def decode(self,i):
        s=int(self.xz[i])
        return (s%WIDTH,w.clean(int(self.p[i][0])/32),s//WIDTH)
    def node(self,t):
        x,y,z=t;l=int(z*WIDTH+x);a=int(self.i[l]);h=round(y*32)
        for i in range(a,int(self.i[l+1])):
            if self.p[i,0]==h:return i
        return None
    def pair(self,a,b):
        x,y,z=a;t,u,v=b;k=DIRS.index((t-x,v-z))
        i=self.vec[a];j=self.vec[b]
        m=(int(self.p[i,2])>>(4*k))&15
        return (m and int(self.i[v*WIDTH+t])+m-1==j)
    def assess(self):
        for r in routes:
            for path in r['paths']:
                last=None
                for p in path:
                    a=tuple(p)
                    if a not in self.vec:self.vec[a]=self.node(a)
                    assert self.vec[a]!=None,('missing',a,r['no'])
                    n=self.vec[a];self.d[n].add(r['no'])
                    if last and not self.pair(last,a):self.badEdges.append([r['no'],last,a])
                    last=a
        self.rnodes={i:self.node(v)for i,v in places.items()}
        self.rmissing={i:v for i,v in self.rnodes.items()if v==None}
        assert not self.rmissing,self.rmissing
        self.tag=np.zeros(len(self.p),'u1')
        self.tag[list(self.d)]=1;self.tag[list(self.rnodes.values())]|=2
    def costs(self,mode='walk'):
        wt=np.array(list(map(weight,NAME)),dtype='u1')
        x=wt[self.p[:,1]]
        x[self.tag>0]=np.minimum(x[self.tag>0],28)
        if mode=='free':x[:]=8
        if mode=='paved':x[(x>=20)&(self.tag==0)]=255
        return x
    def components(self,mode='walk',cost=None):
        if cost is None:cost=self.costs(mode)
        q=self.dll.sets
        q.argtypes=self.gtypes+[ptr]*3;q.restype=ct
        assert cost.flags['C_CONTIGUOUS']
        sets=np.empty(len(self.p),'u4');counts=np.empty_like(sets)
        edges=q(*self.gargs,cost.ctypes.data,sets.ctypes.data,counts.ctypes.data)
        assert edges>0
        if mode=='lanes':return sets,counts,None
        near=defaultdict(set);sides=defaultdict(set)
        for i,g in self.d.items():near[int(sets[i])]|=g
        for g,i in self.rnodes.items():sides[int(sets[i])].add(g)
        blocks={k:dict(k=k,station=sorted(sides[k]),routes=sorted(near[k]),count=int(counts[k]))for k in set(near)|set(sides)}
        ordered=sorted(blocks.values(),key=lambda v:(len(v['routes']),len(v['station']),v['count']),reverse=True)
        save(out1/(mode+'.json'),ordered)
        print(mode,edges,'components',len(blocks),'top',[(len(p['routes']),len(p['station']),p['count'])for p in ordered[:6]],'station-only',sum(not p['routes']for p in ordered),'direct',sum(i in self.d for i in self.rnodes.values()),flush=True)
        return sets,counts,blocks
def main():
    g=Graph()
    print('V',g.N,'registered',len(g.d),len(places),'missing',len(g.badEdges),g.badEdges[:3])
    assert not g.badEdges,g.badEdges[:6]
    save(out1/'level-jumps.json',g.badEdges)
    for mode in ('free','walk','paved'):
        g.components(mode)
if __name__=='__main__':main()
