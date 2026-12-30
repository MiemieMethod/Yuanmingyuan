from stage import CACHE
from view import render
from pathlib import Path
from walkroute import guard,AUDIT
import sys
output=AUDIT/'九洲桥岸'
output.mkdir(exist_ok=True)
shots=[[1134,104,2160,1119,69,2182,68],[1118.5,67.8,2182.5,1127,68.1,2180,85],[1533,92,2067,1515,67,2030,65],[700,91,1701,662,70,1667,52],[655,68,1671,665,69,1667,75],[4748,88,2157,4769,70,2193,55],[4764.5,69.62,2184.5,4769,72,2195,76],[3100,94,767,3059,68,790,54],[1087.5,70.62,2176.5,1087.5,70.5,2165,68],[1553,73,2010,1544,69,2020,67],[2907,84,514,2882,72,502,65],[1506,84,1017,1513,68,987,58]]
for i,a in enumerate(shots):
    guard()
    if len(sys.argv)>1 and str(i+1) not in sys.argv:continue
    dst=output/('实景-%02d.png'%(i+1))
    render(dst,tuple(a[:3]),tuple(a[3:6]),1280,720,ss=2,threads=8,fov=a[-1],radius=540,folder=CACHE/'lettergrid')
    print(i,dst,flush=True)
