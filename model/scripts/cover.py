"""以当次世界网格重绘 64 格存档封面，允许另传六个相机坐标与视野角。"""
from pathlib import Path
from stage import CACHE
from view import render
from anvil import WORLD
import sys
n=CACHE.name.removeprefix('stage')
dest=CACHE.parent/('edition'+n)/WORLD/'icon.png'
args=[float(c) for c in sys.argv[1:]]or[4043.5,117,863.5,4018.5,79,793.5,47]
assert len(args)==7
render(dest,tuple(args[:3]),tuple(args[3:6]),64,64,ss=8,threads=6,fov=args[-1],radius=480,folder=CACHE/'lettergrid')
print(dest,args)
