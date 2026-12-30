from fountain import *
from volume import Volume
from walkshape import Walkable
import laneyes
from math import hypot,degrees
bounds=[3450,61,615,3552,99,804]
def visibility(img,eye,aim):
    # 借用同一套原版碰撞形状。只查固定建筑，去掉透明屏障、喷束与水格。
    laneyes.bounds=bounds
    laneyes.X,laneyes.Y,laneyes.Z=bounds[:3]
    a=V(aim)
    goals=a+np.array([[x*.046,y*.058,z*.046]for x in range(-1,2) for y in range(-1,2) for z in range(-1,2)])
    return int(laneyes.visible(img,eye,goals).sum())
def clear(grid):
    img=grid.copy()
    for i in np.unique(img):
        if NAME[i]in ('barrier','water','ice','blue_ice')or 'glass'in NAME[i]:img[img==i]=sid('air')
    return img
def pose(foot,aim):
    x,y,z=foot;eye=V([x+.5,y+1.62,z+.5])
    u=V(aim)-eye
    yaw=-degrees(atan2(u[0],u[2]))
    pitch=-degrees(atan2(u[1],hypot(u[0],u[2])))
    return tidy(eye),round(yaw,2),round(pitch,2)
def rows(v,spots,debug=False):
    w=Walkable(v.grid,bounds[0],bounds[2],bounds[1])
    img=clear(v.grid)
    stuff=[]
    for key,title,foot,aim,note in spots:
        x,y,z=foot
        floor=v.block(x,int(y-.25),z)
        room=next((b-t for t,b in w.at(x,z)if abs(t-y)<.00001),None)
        e,p,q=pose(foot,aim)
        vis=visibility(img,e,aim)
        if debug:print(key,vis,floor,room,round(np.linalg.norm(V(aim)-e),2))
        else:
            assert vis>=19 and room is not None and room>=1.8,(key,vis,room)
            assert floor not in ('air','water','barrier') and y*2==int(y*2)
        stuff.append(dict(key=key,title=title,foot=foot,eye=e,aim=aim,yaw=p,pitch=q,note=note,clear=vis,
            floor=floor,group=('s' if z>720 else'n'),cmd='/function yxie:at/'+key))
    return stuff
if __name__=='__main__':
    v=Volume(*bounds);g=clear(v.grid)
    spots=json.loads((reference/'spots.json').read_text('utf8'))
    rows(v,spots,True)
    if 'scan'in sys.argv:
        w=Walkable(v.grid,bounds[0],bounds[2],bounds[1])
        for z in range(765,788):
            seen=[]
            for x in range(3519,3538):
                q=w.at(x,z)
                if not q:continue
                y=q[0][0]
                if y not in [69,69.5]:continue
                floor=v.block(x,int(y-.25),z)
                if floor in ('water','air','barrier'):continue
                e=V([x+.5,y+1.62,z+.5]);a=spots[2][3]
                if visibility(g,e,a)==27:seen.append((x,y,floor))
            if seen:print(z,seen[:2])
