"""从成品存档和三园地物簿编成可离线使用的单页寻路图。"""
from pathlib import Path
import sys,json,base64,hashlib,re,zipfile
root=Path.cwd()
v=int(sys.argv[1]);tmp=root/'tmp';path=tmp/f'audit{v}/步行网络';J=path/'Java'
guide=tmp/f'guide{v}'
def read(p):return json.loads(p.read_bytes())
def check():
    assert not(root/'PAUSE').exists() and not Path('./PAUSE').exists()
check()
B=read(J/'路签.json');R=read(J/'网格验证.json');P=read(J/'统计.json');dev=tmp/f'field{v}'
B['stats']=R;B['sides']=read(J/'近邻.json');B['names']=[t['name']for t in read(tmp/f'edition{v}/visits.json')[:105]]
B['chunks']=read(path/'Java复读.json')['chunks']
assert len(B['names'])==105 and len(B['sides'])*2==R['groups']*(R['groups']-1)
file=(J/'线路网.deflate').read_bytes()
assert hashlib.sha256(file).hexdigest()==R['sha256']
assert len(B['tracks'])==P['routes'] and len(B['rows'])==P['stations']
for r in B['rows']:
 assert r[2]in range(1,106) and (guide/f'地物/{r[0]:04d}.webp').exists(),r[:3]
pages=[root/'web/seekwalk.html',root/'web/walkfind.js']
assert (J/'抽走.json').is_file()
page=pages[0].read_text('utf8')
def enc(d):return base64.b64encode(d).decode('ascii')
raw=json.dumps(B,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
for k,q in dict(VERSION=str(v-10),SCENE=enc((tmp/f'map{v}/形胜.webp').read_bytes()),META=raw,WORKER=pages[1].read_text('utf8'),BINARY=enc(file)).items():
 token='__'+k+'__'
 assert token in page
 page=page.replace(token,q)
assert not re.findall(r'__\w+__',page)
assert page.count('</script>')==4
check()
dest=guide/'三园寻路图.html'
dest.write_bytes(page.encode('utf8'))
print('PASS',len(page),dest.stat().st_size,len(B['rows']),len(B['tracks']),R['sha256'],hashlib.sha256(dest.read_bytes()).hexdigest())
