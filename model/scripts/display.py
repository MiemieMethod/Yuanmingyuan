"""为每个版本设置独立世界名，区块、规则、出生点保留原值。仅处理本地待发布的构建目录。"""
from pathlib import Path
import re,sys,os,nbtlib
root=Path(__file__).resolve().parents[1]
num=sys.argv[1]
assert re.fullmatch('[0-9]+',num) and not(root/'PAUSE').exists()
name=sys.argv[2]
assert name.startswith("圆明三园") and len(name)<=42
folder=root/'tmp'/('edition'+num)
p=folder/'圆明三园·复原游览'/'level.dat'
assert p.resolve().is_relative_to(folder.resolve())
a=nbtlib.load(p)
before=nbtlib.load(p)
data=a['Data']
print('原名',data['LevelName'])
assert int(data['DataVersion'])==3465 and str(data['LevelName']) in ('圆明三园  ·  长春与绮春',name)
data['LevelName']=nbtlib.String(name)
t=p.with_suffix('.next')
assert not t.exists()
a.save(t,gzipped=True)
b=nbtlib.load(t)
assert str(b['Data']['LevelName'])==name
b['Data']['LevelName']=before['Data']['LevelName']
assert b==before and not(root/'PAUSE').exists()
os.replace(t,p)
print('本版',nbtlib.load(p)['Data']['LevelName'])
