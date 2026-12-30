"""沿六线从实际站位看舞台前后。发行存档已逐区复读，视点取脚高以上 1.61 格。"""
from lineplate64 import *
from concurrent.futures import ThreadPoolExecutor
import os
os.environ['YMY_ENTITIES']='0'
import view
c.load_region=lru_cache(18)(c.load_region)
record=checkSRC(cur)
folder=tmp/'field74/stage'
folder.mkdir(exist_ok=True)
marks=read(root/'data/relief60/stagecams64.json')
paths=read(a/'walk-all.json')
def draw(key):
 c.check()
 cam=marks[key];line,num=map(int,key.split('/'));feet=paths[line-1]['paths'][0][num]
 eye=np.asarray(feet)+[.5,1.61,.5];assert np.max(np.abs(eye-cam[:3]))<1e-6
 f=folder/f'{line}-{num}.webp'
 view.render(f,cam[:3],cam[3:6],1280,720,ss=2,fov=cam[6],radius=228,threads=3,folder=cur)
 return key,dict(file=f.name,sha=sha(f),cam=cam,feet=feet)
with ThreadPoolExecutor(4)as pool:saved=dict(pool.map(draw,marks))
assert len(saved)==42
write(sub/'看戏机位.json',dict(zip=record['zip'],pictures=saved))
print('PASS stage views',len(saved))
