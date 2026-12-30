"""同帧读两版发行 ZIP。按方块视图比较地基、水面和铺装。"""
import os,sys
from pathlib import Path
import json,hashlib
from PIL import Image
root=Path(__file__).resolve().parents[1]
tmp=root/'tmp'
os.environ['YMY_ENTITIES']='0'
from view import render
import compose
from functools import lru_cache
import view
compose.load_region=lru_cache(24)(compose.load_region)
def read(p):return json.loads(p.read_bytes())
def digest(b):return hashlib.sha256(b).hexdigest()
v=int(sys.argv[1]);key=v-10
cams=read(root/'data/relief60/river-cameras64.json')
cams={k:x for k,x in cams.items()if k not in read(root/'data/relief60/river-cameras65.json')}
sub=tmp/f'audit{v}/六处接岸与湖上行舟'
out=tmp/'field75/旧线'
out.mkdir(exist_ok=True,parents=True)
side=int(sys.argv[2])
assert v==75 and len(cams)==268
assert side in (v-1,v)
src=tmp/f'audit{side}/步行网络'
base=src/'存档复读'
meta=read(src/'Java复读.json')
assert meta['different']==0 and meta['tag']==f'Yuanmingyuan_1860_v{side-10}' and meta['regions']==len(meta['rows'])==88
for row in meta['rows']:
    compose.check()
    assert digest((base/('{}-{}.deflate'.format(row['x'],row['z']))).read_bytes())==row['sha']
previous=out/f'机位{side-10}.json'
old=read(previous) if previous.exists() else {}
result={}
import shutil
from concurrent.futures import ThreadPoolExecutor
prior=tmp/'audit74/桃花洞与三园戏台'
cached=read(prior/'机位64.json')if side==74 else {}
# 上一版的大图在旧版正式卷内，核对内嵌图的散列后才采用相同机位。
import base64,re
priorfile=root/'output/第六十四轮桃花洞与三园戏台/校核资料/桃花洞与三园戏台.html'
if cached and priorfile.is_file():
    index=read(tmp/'旧机位中间件去重64.json')['files']
    wanted={}
    for k,camera in cams.items():
        if k not in cached or cached[k]['camera']!=camera or cached[k]['zip']!=meta['zip']:continue
        path=out/f'{k}-{side}.webp'
        oldpath=prior/f'帧/{k}-{side}.webp'
        if path.exists() or oldpath.is_file():continue
        ref=index[oldpath.relative_to(tmp).as_posix()]
        assert ref['sha']==cached[k]['sha256']
        wanted.setdefault(ref['webpIndex'],[]).append((path,ref['sha']))
    if wanted:
        html=priorfile.read_bytes()
        assert digest(html)=='7b27c69c0290b47d0fa078259fd722b8191dcf1c9745103fb6ad03bb7ad8d027'
        for no,m in enumerate(re.finditer(rb'data:image/webp;base64,([A-Za-z0-9+/=]+)',html)):
            if no not in wanted:continue
            compose.check()
            payload=base64.b64decode(m[1],validate=True)
            for path,sha in wanted.pop(no):
                assert digest(payload)==sha and path.resolve().parent==out
                with path.open('xb')as f:f.write(payload)
        assert not wanted
        del html
def make_frame(job):
    k,camera=job
    compose.check()
    path=out/f'{k}-{side}.webp'
    reach=760 if (camera[1]>120 or k in ('both','turn','g1474','east','g1577','g1750','g1731','p72c','p72d','p75d','p76a','p77d','p77a','p77b','p77c')) else 340
    oldframe=prior/f'帧/{k}-{side}.webp'
    cachedk=k
    if not path.exists() and cachedk in cached and oldframe.is_file():
        op=cached[cachedk]
        if op['camera']==camera and op['reach']==reach and op['zip']==meta['zip']and digest(oldframe.read_bytes())==op['sha256']:
            shutil.copyfile(oldframe,path)
    if (not path.exists() or 'renew' in sys.argv or (k in old and (old[k]['camera']!=camera or old[k].get('reach')!=reach or old[k]['zip']!=meta['zip'] or old[k]['sha256']!=digest(path.read_bytes())))):
        render(path,camera[:3],camera[3:6],1600,900,ss=2,fov=camera[6],radius=reach,threads=4,folder=base)
    with Image.open(path)as img:assert img.size==(1600,900);img.load()
    rec=dict(camera=camera,reach=reach,zip=meta['zip'],sha256=digest(path.read_bytes()),bytes=path.stat().st_size)
    return k,rec
with ThreadPoolExecutor(7) as pool:
    for k,rec in pool.map(make_frame,cams.items()):
        result[k]=rec;print(side,k,rec['bytes'],flush=True)
assert len(result)==268
(out/f'机位{side-10}.json').write_text(json.dumps(result,indent=1,ensure_ascii=False),'utf8')
print('PASS ZIP comparison',key,len(result),meta['chunks'],meta['zip'])
