from pathlib import Path
from mural import STOPS
from view import render,check
import os
folder=Path('tmp/map'+os.environ['YMY_BUILD'][5:])
for i,(key,name,(x,y,z),aim,caption) in enumerate(STOPS):
    check()
    eye=(x+.5,y+1.62,z+.5)
    if not i:
        os.environ['YMY_ENTITIES']='0'
        render(folder/'wood.webp',eye,aim,1256,676,ss=2,fov=87,threads=9,radius=92)
        os.environ['YMY_ENTITIES']='1'
    render(folder/('daguan%d.webp'%i),eye,aim,1488,836,ss=3,fov=(87,82,82)[i],threads=10,radius=92)
    print(key,folder)
