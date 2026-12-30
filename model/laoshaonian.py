"""据《圆明园的故事》页186记述，在翠交轩东壁布置题意新作。"""
from pathlib import Path
import json,hashlib,base64
import numpy as np
from PIL import Image
from mapitems import palette
from stage import ROOT
def sha(a):return hashlib.sha256(a.tobytes()).hexdigest()
def get_image():
    data=json.loads((ROOT/'data/laoshaonian.json').read_text('utf8'))
    raw=base64.b64decode(data.pop('colors'),validate=True)
    assert len(raw)==384*256 and data['size']==[384,256]
    ids=np.frombuffer(raw,dtype=np.uint8).reshape(256,384)
    assert ids.min()>=4 and ids.max()<len(palette())
    return data,ids
def embed(out,plan,maps):
    data,ids=get_image()
    n=plan['last']+1
    assert n==plan['first']+len(maps)
    data.update(first=n,last=n+5,count=6,side='west',columns=3,rows=2,topLeft=[4221,91,858],sha=sha(ids))
    Image.fromarray(palette()[ids]).save(out/'翠交轩东壁老少年.png')
    for j in range(6):
        row,col=divmod(j,3)
        # 面东观画。左手向北，右手向南，正面为西。
        z=858+col;y=91-row
        plan['panels'].append(dict(no=-19,text='翠交轩东壁《老少年》题意新绘',p=[4221,y,z],side='west',sid=0,tiles=1,base='smooth_sandstone',first=n+j))
        maps.append(ids[row*128:row*128+128,col*128:col*128+128])
    assert np.array_equal(np.block([maps[-6:-3],maps[-3:]]),ids)
    plan['last']+=6;plan['frames']+=6
    plan['amaranth']=data
    (out/'翠交轩东壁.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf-8')
    print('翠交轩东壁',n,n+5,data['sha'],flush=True)
