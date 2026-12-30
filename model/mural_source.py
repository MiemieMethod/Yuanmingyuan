from pathlib import Path
import math,os,view,sys
n=sys.argv[1]
assert os.environ['YMY_BUILD']=='stage'+n
x,z,width,theta=1948,1464,3350,25.7
a=math.radians(theta)
view.check()
P=Path('tmp/map'+n)/'上苑全景.png'
view.render(P,(x,73+2500*math.sin(a),z+2500*math.cos(a)),(x,73,z),w=2304,h=768,ss=3,ortho=width,fog=.000007,radius=2000,threads=12)
print('projected',P,P.stat().st_size)
