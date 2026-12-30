"""Relate each failure observed in the official BlockState.canSurvive check to the source district."""
import csv,sys,json
from pathlib import Path
from collections import defaultdict,Counter
from stage import CACHE,arrays,ZONES
from compose import load_region,check
from blockstates import *
from anvil import LOW
def describe(outdir):
    with (outdir/'unstable.csv').open()as f:
        bad=[tuple(int(row[k])for k in ['x','y','z','state'])for row in csv.DictReader(f)]
    mask={x+5632*(z+4096*y):(x,y,z,i)for x,y,z,i in bad}
    groups=defaultdict(list)
    for k in ['enclosure',*ZONES]:
        check()
        x,y,z,i=arrays(k)
        codes=x.astype('i8')+5632*(z.astype('i8')+4096*y.astype('i8'))
        sel=np.isin(codes,list(mask),kind='sort')
        for u in codes[sel]:
            if u in mask:groups[k].append(mask.pop(u))
    groups['grove']=list(mask.values())
    byregion=defaultdict(list)
    for k,rows in groups.items():
        for x,y,z,i in rows:byregion[x//512,z//512].append((k,x,y,z,i))
    out=defaultdict(list)
    for (rx,rz),rows in sorted(byregion.items()):
        region=load_region(rx,rz)
        for k,x,y,z,i in rows:
            j=y-LOW
            col=region[z%512,j-2:j+3,x%512]
            assert col[2]==i
            out[k].append([x,y,z,*(string(int(a),True)for a in col)])
    for k,rows in out.items():
        counts=Counter((v[5],v[4])for v in rows)
        print(k,len(rows),counts.most_common(9))
        print([v for v in rows if v[5]!='sugar_cane'][:4])
    (outdir/'placement.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':describe(Path(sys.argv[1]))
