from stage import CACHE
from view import render
from pathlib import Path
from walkroute import guard,AUDIT
import sys
output=AUDIT/'桥涵与院墙'
output.mkdir(exist_ok=True)
shots=[[1914,106,1946,1930,75,1876,58],[705,89,577,665,68,560,54],[3463,84,577,3449,68,559,46],[603,96,1410,551,73,1348,66],[570,74,1375,584,70,1364,71],[654,67.1,552,668,66,564,62],[1886,90,1243,1882,69,1258,70],[1883.5,70.6,1260.2,1883.5,70.6,1251.5,65],[2555,77,278,2558,71,251,58],[651,71.6,575,666,70,560,63],[3449.5,71,552,3449.5,69,563,74],[650,80,554,669,68,565,71]]
for i,a in enumerate(shots):
    guard()
    if len(sys.argv)>1 and str(i+1) not in sys.argv:continue
    dst=output/('实景-%02d.png'%(i+1))
    render(dst,tuple(a[:3]),tuple(a[3:6]),1280,720,ss=2,threads=8,fov=a[-1],radius=540,folder=CACHE/'lettergrid')
    print(i,dst,flush=True)
