"""World thumbnails rendered directly from the block cache."""
from view import render
from pathlib import Path
import sys
import cv2,numpy as np
from compose import check
from stage import CACHE
def render_thumbs():
    shots=[('门',(1319,85,2718),(1296,76,2672),47),('殿',(1336,105,2492),(1296,77,2436),63),
           ('阁',(3834,121,1361),(3736,86,1244),40),('海',(3285,137,770),(3165,80,575),43),
           ('法',(3472,101,813),(3500,79,745),67),('御',(1296.5,73.8,2433),(1296.5,74,2415),68)]
    tiles=[]
    d=CACHE/'icons';d.mkdir(exist_ok=True)
    for t,a,b,v in shots:
        check()
        f=d/(t+'.png')
        render(f,a,b,w=64,h=64,ss=7,radius=340,threads=10,fov=v)
        data=cv2.imdecode(np.fromfile(f,'u1'),1);assert data.shape==(64,64,3)
        tiles.append(np.pad(data,((1,1),(1,1),(0,0)),constant_values=247))
    cv2.imencode('.png',cv2.resize(np.hstack(tiles),None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST))[1].tofile(d/'sample.png')
if __name__=='__main__':render_thumbs()
