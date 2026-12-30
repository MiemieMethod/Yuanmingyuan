"""沿画街逐步取景，同一坐标分别绘制图版、方块底墙与斜阳。"""
import os,sys,json,math
from volume import CACHE,audit,n,check
import view
work=audit/'street'
def stations():
    return [(i,4969+min(i,89)+max(0,i-109),69,648-min(20,max(0,i-89))) for i in range(112)]
def bearing(i,x,y,z):
    eye=(x+.5,y+1.62,z+.5)
    t=min(1.,max(0.,(i-62)/28))
    m=t*t*(3-2*t)
    goal=(5075,76.5,631)
    theta=math.atan2(goal[2]-eye[2],goal[0]-eye[0])*m
    phi=math.radians(4.5)*(1-m)+m*math.atan2(goal[1]-eye[1],math.hypot(goal[2]-eye[2],goal[0]-eye[0]))
    target=(eye[0]+24*math.cos(theta),eye[1]+24*math.tan(phi),eye[2]+24*math.sin(theta))
    return dict(eye=eye,aim=target,yaw=round(math.degrees(theta)-90,3),pitch=round(-math.degrees(phi),3))
def shoot(i,x,y,z,mode):
    check()
    cam=bearing(i,x,y,z)
    os.environ['YMY_ENTITIES']='0' if mode=='wall' else '1'
    path=work/mode/('%03d.webp'%i)
    path.parent.mkdir(parents=True,exist_ok=True)
    view.render(path,cam['eye'],cam['aim'],w=1280,h=720,ss=2,fov=79,threads=9,radius=142,folder=CACHE/'lettergrid',night=.86 if mode=='dusk' else 0.,fog=.00029)
    print(mode,i,x,z,cam['yaw'],cam['pitch'],path.stat().st_size,flush=True)
if __name__=='__main__':
    check()
    for mode in sys.argv[1].split(','):
        assert mode in ('day','wall','dusk')
        for row in stations():
            if len(sys.argv)==2 or str(row[0])in sys.argv[2:]:shoot(*row,mode)
