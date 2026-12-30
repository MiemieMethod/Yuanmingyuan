"""从已验的 Java 导出版格网与展示实体取景。"""
from feather import *
from view import render
import os
frames=[
('front',(1504.5,71.83,965.5),(1509.5,71.78,964.5),66,0,0),
('west',(1499.5,71.62,964.5),(1509.5,72.,964.5),54,0,0),
('frame',(1506.5,71.62,962.5),(1509.5,70.73,964.5),39,3,0),
('yellow',(1507.5,71.62,965.5),(1509.5,72.05,964.5),75,69,0),
('back',(1511.5,71.62,966.5),(1506.5,71.65,963.2),87,25,0),
('base',(1507.1,70.78,965.61),(1509.5,70.64,964.5),40,8,0),
('night',(1504.5,71.62,965.5),(1509.5,71.88,964.5),63,3,.71),
('garden',(1492.5,70.62,944.5),(1503.5,74.73,964.5),82,0,0),
('lan',(1502.5,70.62,980.5),(1519.5,71.6,978.5),64,0,0),
('feng',(1403.5,70.62,1010.5),(1394.5,74,991.5),72,0,0),
('rear',(1394.5,71.62,1008.5),(1394.5,72.1,979.5),80,0,0),
('flag',(1506.5,71.62,964.5),(1509.5,73.17,964.5),32,2,0),
('plans',(1541,115,1024),(1498,72,966),52,0,0),
('screen',(1502.5,71.62,964.5),(1496.5,72.,964.5),76,0,0),
('water',(1514.5,69.,951.5),(1511.4,68.4,959),79,0,0),
('axis',(1505.5,71.62,964.5),(1509.5,71.78,964.5),75,0,0)]
if __name__=='__main__':
    root=fanDir/'scene'
    root.mkdir(exist_ok=True)
    for key,eye,target,fov,pose,night in frames:
        if sys.argv[1:]and key not in sys.argv[1:]:continue
        check()
        os.environ['YMY_FAN_POSE']=str(pose)
        dest=root/(key+'.webp')
        render(dest,eye,target,1512,1008,ss=3 if key in ('front','base','flag','yellow','axis','frame')else 2,fov=fov,radius=205 if key not in ('garden','plans','feng','lan')else 400,threads=8,folder=CACHE/'lettergrid',night=night)
        print(key,dest.stat().st_size,flush=True)
    assert len(list(root.glob('*.webp')))==len(frames)
    save(fanDir/'scenes.json',frames)
    print('PASS Fan photos',len(frames))
