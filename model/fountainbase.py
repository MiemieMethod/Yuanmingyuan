"""谐奇趣中心喷物。组装件保留有形喷束，Java 抽掉指定占位，水和石池保持原位。"""
from featherbase import ROOT,CACHE,LOW,load_region,string,NAME,sid,zlib,check,save
from pathlib import Path
from collections import Counter
import hashlib,json
tab=CACHE/'tablets'
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'fountain'
model=tab/'fountain.json'
proofile=tab/'fountain-lattice.tsv'
reference=ROOT/'data'/'fountain49'
manifest=reference/'occupancy.json'
def cells():return json.loads(manifest.read_text('utf8'))
def select(grid):
    def peek(x,y,z):
        assert x//512==6 and z//512==1
        return string(grid[z%512,y-LOW,x%512])
    chosen={}
    def apply(p,new='air'):
        x,y,z=p
        assert p not in chosen
        prev=peek(x,y,z)
        assert prev not in ('air','water','barrier')and 'waterlogged=true'not in prev
        chosen[p]=[x,y,z,prev,new]
    # 南池座 3×4 的十二石块全留，仰口、卷尾与鳍改以实体表达。
    for x in range(3500,3503):
        for z in range(768,772):
            assert peek(x,68,z)=='polished_diorite'
            for y in [69,70]:
                k=peek(x,y,z)
                if k=='air':continue
                assert 'sandstone'in k or k.startswith('polished_blackstone_button[')
                apply((x,y,z),'barrier'if x==3501 and (y==69 or z==771)else'air')
    assert len(chosen)==16
    # 主喷和成对侧落接原专管。其他群喷与其支线不动。
    jet={(3501,y,771) for y in range(71,93)}
    for v in [-12,12]:
        for k in range(36):
            t=k/35.
            jet.add((3500+round(1+(v-1)*t),round(92-23*t+12*t*(1.-t)),720+round(51+4*t)))
    assert Counter(peek(*p)for p in jet)=={'light_blue_stained_glass':73,'white_stained_glass':2}
    for p in sorted(jet):apply(p)
    for x in [3488,3512]:assert peek(x,68,775).startswith('water[')
    # 北池石脚留到水面。保留全部六十个水格、八个落点与四肩石岸。
    north=Counter()
    for x in range(3493,3508):
        for z in range(641,656):
            r=max(abs(x-3500),abs(z-648))
            if r<=4:
                if peek(x,70,z).startswith('water['):north['water']+=1
            for y in range(69,80):
                b=peek(x,y,z).split('[')[0]
                if b=='air':continue
                p=x,y,z
                if r<=2 and y>=71:
                    north['core']+=1
                    apply(p,'barrier' if r==0 and y<=72 else 'air')
                    if b=='white_stained_glass':assert peek(x,70,z).startswith('water[')
                if r>=6 and b in ('sandstone_wall','quartz_pillar','chiseled_quartz_block','iron_bars','chain','birch_button'):
                    north[b]+=1
                    apply(p,'barrier'if b=='quartz_pillar'else 'air')
    assert north==dict(core=60+16+5,water=60,sandstone_wall=12,quartz_pillar=12,chiseled_quartz_block=12,iron_bars=16,chain=8,birch_button=8),north
    return [chosen[p] for p in sorted(chosen)]
def prepare():
    check()
    folder=CACHE/'lettergrid'
    master=load_region(6,1,CACHE/'grid')
    rows=select(master)
    assert rows==cells()
    a=load_region(6,1,folder).copy()
    old=a.copy()
    for x,y,z,was,end in rows:
        p=z%512,y-LOW,x%512
        assert a[p]in (master[p],sid(end)),(x,y,z,was,string(a[p]))
        a[p]=sid(end)
    num=int((a!=old).sum())
    assert num in [0,len(rows)]
    if num:
        tmp=folder/'fountain.part'
        tmp.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(tmp.read_bytes())==a.tobytes()
        check();tmp.replace(folder/'6-1.deflate')
    work.mkdir(parents=True,exist_ok=True)
    save(work/'换格记录.json',rows)
    print('PASS Xieqiqu bases',len(rows),num,dict(Counter(q[-1]for q in rows)))
if __name__=='__main__':prepare()
