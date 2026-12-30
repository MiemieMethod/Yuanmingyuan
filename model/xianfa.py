"""湖东线法画的尽端长墙。保留原色方块背衬与尖顶。图案自北向南，面向西。"""
import hashlib,sys,json,subprocess,os
import numpy as np
from PIL import Image
from compose import check,region_box
from stage import ROOT,CACHE
from blockstates import NAME
from anvil import LOW
from mapitems import palette
n=CACHE.name.removeprefix('stage')
work=ROOT/'tmp'/('audit'+n)/'xianfa'
def sha(b):return hashlib.sha256(b).hexdigest()
PANELS=[
    ('山脊三层楼',623,81,11,8,3,5,3),
    ('相接二层楼',634,78,4,5,2,3,3),
    ('下坡横楼',638,76,7,4,2,5,1)
]
def artwork():
    check()
    work.mkdir(parents=True,exist_ok=True)
    subprocess.run(['java','-Djava.awt.headless=true','-Dfile.encoding=UTF-8',str(ROOT/'scripts/Hillside.java'),str(ROOT/'data/map-id-colors.csv'),str(work)],check=True,cwd=ROOT)
def embed(out,plan,maps):
    art=out/'画街'
    art.mkdir(exist_ok=True)
    initial=plan['last']+1
    assert initial==plan['first']+len(maps) and plan['bookcases']['last']+1==initial
    artwork()
    info=[];seen=set()
    grid=region_box(5072,623,5077,645,CACHE/'grid')
    bits=palette()
    for i,(text,z,y,w,h,levels,faces,ends)in enumerate(PANELS):
        check()
        color=np.fromfile(work/f'plate{i}.bin',dtype=np.uint8).reshape(h*128,w*128)
        assert color.min()>=4 and color.max()<248
        png=work/f'plate{i}.png'
        rgb=bits[color]
        assert np.array_equal(rgb,np.asarray(Image.open(png)))
        name=f'{i+1} {text}.png'
        (art/name).write_bytes(png.read_bytes())
        first=initial+len(seen)
        for j in range(w*h):
            r,c=divmod(j,w)
            pos=[5074,y-r,z+c];key=tuple(pos)
            assert key not in seen;seen.add(key)
            q=grid[z+c-623,y-r-LOW]
            assert not np.any(q[:3]) and q[3]!=0
            base=NAME[q[3]]
            assert base in {'cut_sandstone','gray_terracotta','dark_oak_planks','smooth_sandstone','white_terracotta','mossy_cobblestone','moss_block','tuff','andesite'}
            plan['panels'].append(dict(no=-52-i,text='湖东线法画 · '+text,p=pos,side='west',sid=0,tiles=1,base=base,first=first+j))
            maps.append(color[r*128:r*128+128,c*128:c*128+128].copy())
        pile=np.stack(maps[-w*h:])
        assert np.array_equal(pile.reshape(h,w,128,128).transpose(0,2,1,3).reshape(h*128,w*128),color)
        info.append(dict(title=text,file=name,first=first,last=first+w*h-1,count=w*h,origin=[5074,y,z],columns=w,rows=h,
            floor=levels,bays=faces,sideBays=ends,side='west',sha=sha(color.tobytes()),mapsSha=sha(pile.tobytes())))
    count=len(seen);assert count==136
    data=dict(first=initial,count=count,last=initial+count-1,images=info,sha=sha(np.stack(maps[-count:]).tobytes()),
        caption='资料200第23页，铜版第二十幅。取山坡小楼的五轴、三层、侧面三窗和相邻低屋，远处右缘并作横楼。屋面和尖顶留在方块层。分幅、设色和具体落位推拟。')
    plan['last']+=count;plan['frames']+=count;plan['streetscape']=data
    (art/'墙面.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
    print('线法画',initial,plan['last'],count,data['sha'],flush=True)
