"""Download only the official 1.20.1 dedicated-server library and name index.
No client assets, server startup, network service or EULA setting. Never distribute these files.
"""
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlsplit
from zipfile import ZipFile
import json,hashlib,os
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'tmp'/'vanilla'
DEST.mkdir(parents=True,exist_ok=True)
def guard():
    if (ROOT/'PAUSE').exists():raise InterruptedError('暂停')
def request(url):
    guard()
    p=urlsplit(url)
    assert p.scheme=='https' and p.netloc in ('piston-meta.mojang.com','piston-data.mojang.com','launcher.mojang.com')
    with urlopen(url,timeout=40)as r:return r.read()
def meta(key,source):
    name=DEST/key
    raw=name.read_bytes()if name.exists()else request(source['url'])
    assert hashlib.sha1(raw).hexdigest()==source['sha1'],(key,len(raw),source['sha1'])
    if not name.exists():name.write_bytes(raw)
    return name
allversions=json.loads(request('https://piston-meta.mojang.com/mc/game/version_manifest_v2.json'))
ver=next(k for k in allversions['versions']if k['id']=='1.20.1')
info=json.loads(meta('version.json',ver).read_bytes())
for key in ('server_mappings','server'):
    print(key,info['downloads'][key]['size'],flush=True)
    meta('server.txt'if key=='server_mappings'else 'server.jar',info['downloads'][key])
cp=[]
with ZipFile(DEST/'server.jar')as jar:
    for folder in ('versions','libraries'):
        for record in jar.read(f'META-INF/{folder}.list').decode().splitlines():
            guard()
            if not record.strip():continue
            sha,name,filename=record.split('\t')
            assert filename.endswith('.jar')and '\\' not in filename
            content=jar.read(f'META-INF/{folder}/{filename}')
            assert hashlib.sha256(content).hexdigest()==sha
            file=(DEST/Path(filename).name).resolve()
            assert file.parent==DEST
            if file.exists():assert file.read_bytes()==content
            else:file.write_bytes(content)
            cp.append(str(file))
assert len(cp)==len(set(cp))
(DEST/'cp.txt').write_text(os.pathsep.join(cp),encoding='utf8')
print('official classes',len(cp))
