"""第46版专核。保留三次生成摘要，复核局部施工有没有改乱远处草木。"""
from urnbase import *
import numpy as np
old=ROOT/'tmp/stage55/grid'
run=ROOT/'tmp/plantOld56'
back=run/'repeat'
fl=set('grass fern dandelion poppy white_tulip oxeye_daisy blue_orchid lily_of_the_valley'.split())
def name(i):return NAME[i].split('[')[0]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def group(a):
 if a in fl:return '矮草花'
 if a.endswith(('_log','_wood','_leaves')):return '树木'
 if a in ['sugar_cane','bamboo','lily_pad']:return '水生与竹'
 if a in ['dirt_path','coarse_dirt','grass_block','dirt','sand','gravel','podzol','rooted_dirt','moss_block']:return '地表'
 if a=='air':return '空格'
 return a
def main():
 assert CACHE.name=='stage56'
 buf=work.parent/'植栽与格差.json'
 stages=[run/'wild',CACHE]
 expect=[{tuple(o['tile']):o['count'] for o in json.loads((p/'diff.json').read_text('utf8'))['diffs']} for p in stages]
 counts=[Counter(),Counter(),Counter()];tiles=[];tot=Counter();proof={}
 files=sorted(old.glob('*.deflate'))
 assert len(files)==88
 for f in files+[old/k for k in ['zones.json','plaques.json','visits.json','model.json']]:
    check()
    h=digest(f);assert h==digest(back/f.name)==digest(run/'grid'/f.name)
    proof[f.name]=h
 for f in files:
    check()
    t=tuple(map(int,f.stem.split('-')))
    vals=[digest(p/'grid'/f.name) for p in stages]
    if all(v==proof[f.name]for v in vals):
        assert not any(d.get(t)for d in expect)
        continue
    a,b,c=[load_region(*t,p).ravel() for p in (old,run/'wild/grid',CACHE/'grid')]
    row=[]
    for i,(x,y)in enumerate([(a,b),(a,c),(b,c)]):
        u=np.flatnonzero(x!=y)
        if i<2:assert len(u)==expect[i].get(t,0)
        v=x[u].astype('i8')*65536+y[u]
        tally=Counter()
        for pair,j in zip(*np.unique(v,return_counts=True)):
            l,r=group(name(pair//65536)),group(name(pair%65536))
            tally[l+'→'+r]+=int(j)
        counts[i].update(tally)
        row.append([len(u),tally['矮草花→矮草花']])
        if i==2:
            tot['复位至上版']+=int((a[u]==c[u]).sum())
            tot['新增差别']+=int((a[u]==b[u]).sum())
            tot['两次方案均变更']+=int(((a[u]!=b[u])&(a[u]!=c[u])).sum())
    tiles.append([f.stem,row,vals])
 n=[sum(d.values())for d in counts];k=[sum(int(r[i][0]>0)for _,r,_ in tiles)for i in range(3)]
 print(n,k,tot,[r['矮草花→矮草花']for r in counts],counts[-1].most_common(45))
 assert n[:2]==[388780,100912] and k[:2]==[84,29] and sum(tot.values())==n[2] and n[0]-tot['复位至上版']+tot['新增差别']==n[1]
 assert counts[1]['矮草花→矮草花']==0
 ok={'空格','矮草花','水生与竹','树木'}
 assert all(set(t.split('→'))<=ok for t in counts[2]),[t for t in counts[2]if not set(t.split('→'))<=ok][:15]
 save(buf,{'范围':'Archivox 方块层。以上一版第45版为基，试建与定稿仅改变植栽取样。并未统计另附于游戏的展示实体。','次序':['上版到试建','上版到定稿','试建到定稿'],'变化格数':n,'涉及区域':k,'矮草花互换':[r['矮草花→矮草花']for r in counts],'试建到定稿':tot,'变化种类':counts[2],'区域字段':['区号','三组［格数，矮草花互换］','试建及定稿的SHA256'],'区域':tiles,'第45版原稿及两次复算相同的文件':proof,'定位表':digest(ROOT/'data/flora45.npz')})
 print('PASS',buf.name)
if __name__=='__main__':main()
