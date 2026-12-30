"""West wall: project the registered building centers into the measured map mosaic."""
from pathlib import Path
import math,shutil,json,hashlib
from PIL import Image
import numpy as np
from anvil import read_chunk,decode_chunk,WORLD
from compose import check
from mural import STOPS
from blockstates import sid
def attach(d,fun,folder,out,edition):
    cards=d['objects']
    q=cards[29]
    assert q['name']=='西山墙大观图' and q['parent']==3 and q.get('photo')
    world=edition/WORLD
    info=json.loads((folder/'大观图图号.json').read_text('utf8'))
    assert info['frames']==108 and info['size']==[2304,768]and info['first']==138 and info['last']==245
    dest=out/'大观图';dest.mkdir(exist_ok=True)
    result=dict(obj=30,pixels=info['size'],hash=info['rawColorsSha256'],stops=[],anchors=[],views=[])
    for p in ['西壁大观图.png','daguan0.webp','daguan1.webp','daguan2.webp','wood.webp']:
        check()
        o=dest/p;shutil.copyfile(folder/p,o)
        assert o.read_bytes()==(folder/p).read_bytes()
        with Image.open(o)as im:
            im.load()
            assert im.size==((2304,768) if p.endswith('png') else (1256,676) if p.startswith('wood')else (1488,836))
        result['views'].append('大观图/'+p)
    for key,name,(x,y,z),aim,caption in STOPS:
        first=(fun/(key+'.mcfunction')).read_text('utf8').splitlines()[0]
        assert first.startswith(f'tp @s {x+.5} {y} {z+.5} ')
        result['stops'].append(dict(name=name,cmd='/function ymy:'+key,tp='/'+first,note=caption))
    # Same orthographic screen coordinates and scale as mural_source.py.
    angle=math.radians(25.7)
    for i in (1,27,116,243,269,342,440,472,578,592,534,763):
        check()
        r=cards[i-1]
        assert i==r['id'] and r['place'] and r['photo'] and r['cmd']
        x,z=r['xz']
        a=decode_chunk(read_chunk(world,x//16,z//16))[z%16,:,x%16]
        hits=np.flatnonzero(~np.isin(a,[sid('air'),sid('light'),sid('cave_air'),sid('void_air')]))
        y=int(hits[-1])-64
        px=.5+(x+.5-1948)/3350
        py=.5+((z+.5-1464)*math.sin(angle)-(y+.5-73)*math.cos(angle))*3/3350
        assert .005<px<.995 and .005<py<.995,(i,px,py)
        result['anchors'].append(dict(id=i,height=y,u=round(px,6),v=round(py,6)))
    d['mural']=result
    print('大观图定位',[(cards[p['id']-1]['name'],p['height'],p['u'],p['v'])for p in result['anchors']])
