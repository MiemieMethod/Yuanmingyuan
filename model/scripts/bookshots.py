"""Rendering of the 32 tested standing positions. No changes to game files."""
from volume import *
from PIL import Image
import json,math,view
P=audit/'books'
poses=json.loads((P/'readback.json').read_text('utf8'))['poses']
def shot(i):
    check()
    x,y,z,yaw,pitch=poses[i-1]['pose']
    yaw,pitch=map(math.radians,(yaw,pitch))
    eye=(x+.5,y+1.62,z+.5)
    target=(x+.5-math.sin(yaw)*6,y+1.62-math.tan(pitch)*6,z+.5+math.cos(yaw)*6)
    path=P/('近看%02d.webp'%i)
    view.render(path,eye,target,928,928,ss=2,radius=54,threads=8,fov=70,folder=CACHE/'lettergrid',fog=0.)
    with Image.open(path) as img:
        assert img.size==(928,928)
        img.verify()
    print(i,path.stat().st_size,flush=True)
for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else [1,8,32]+[i for i in range(2,32) if i!=8]):shot(i)
