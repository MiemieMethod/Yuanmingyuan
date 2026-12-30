"""将原版展示实体的局部坐标送到 view.cpp。和方块在同一条射线上比较遮挡。"""
from functools import lru_cache
import numpy as np,math,json,os
from pathlib import Path
def rot(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def yaw(deg):
    a=math.radians(deg)
    return np.array([[math.cos(a),0.,-math.sin(a)],[0.,1.,0.],[math.sin(a),0.,math.cos(a)]])
def color(x):return list(bytes.fromhex(x))
@lru_cache(36)
def mesh(file,mtime,angle):
    a=json.loads(file.read_text('utf8'))
    rows=[]
    if 'geometry'in a:
        for g,m,p,s,q in a['geometry']:
            r=rot(q);h=np.array(s)*.5
            rows.append([*(np.array(a['origin'])+p+r@h),*h,*r.T.ravel(),*color(a['blocks'][m][1])])
    else:
        rr=[yaw(0)]*len(a['anchors']) if len(a['anchors'])>=4 else [yaw(angle),yaw(-angle),yaw(0)]
        for side,g,m,p,s,q in a['rows']:
            b=rr[side];r=b@rot(q);h=np.array(s)*.5
            rows.append([*(a['anchors'][side]+b@np.array(p)+r@h),*h,*r.T.ravel(),*color(a['colors'][m][1])])
    arr=np.array(rows,dtype='d')
    assert arr.shape[1]==18 and np.isfinite(arr).all()
    return arr
def details(name,x0,z0,x1,z1,low,root):
    a=[]
    if not name.startswith('stage') or not name[5:].isdigit()or int(name[5:])<37:return None
    tmp=root/'tmp'
    def add(file,angle=0):
        if file.is_file():a.append(mesh(file,file.stat().st_mtime_ns,angle))
    if x1>2728 and x0<2758 and z1>1375 and z0<1388:
        add(tmp/('audit'+name[5:])/'ship/scene.json')
    if x1>2902 and x0<2919 and z1>496 and z0<517 and os.environ.get('YMY_MOONS','1')!='0':
        add(tmp/name/'tablets/moons.json')
    if x1>298 and x0<383 and z1>882 and z0<963 and os.environ.get('YMY_COLUMNS','1')!='0':
        add(tmp/name/'tablets/columns.json')
    if x1>3496 and x0<3505 and z1>476 and z0<488 and os.environ.get('YMY_MAZE','1')!='0':
        add(tmp/name/'tablets/rotunda.json')
    if x1>3692 and x0<3790 and z1>672 and z0<697 and os.environ.get('YMY_BAMBOO','1')!='0':
        add(tmp/name/'tablets/bamboo.json')
    if x1>1276 and x0<1317 and z1>2685 and z0<2695 and os.environ.get('YMY_LION','1')!='0':
        add(tmp/name/'tablets/lion.json')
    if x1>3485 and x0<3518 and z1>637 and z0<779 and os.environ.get('YMY_FOUNTAIN','1')!='0':
        add(tmp/name/'tablets/fountain.json')
    if x1>4164 and x0<4246 and z1>608 and z0<641 and os.environ.get('YMY_HUNT','1')!='0':
        add(tmp/name/'tablets/hunt.json')
    if z1>628 and z0<661 and any(x1>x-16 and x0<x+16 for x in (4143,4265)) and os.environ.get('YMY_SPIRES','1')!='0':
        variant=os.environ.get('YMY_SPIRE_STUDY','')
        if variant:
            assert variant in ('dry','small','big','flower','spill')
            f=tmp/('audit'+name[5:])/'spires'/('draw-'+variant+'.json')
            assert f.is_file()
            add(f)
        else:add(tmp/name/'tablets/spires.json')
    if z1>598 and z0<622 and x1>4184 and x0<4225 and os.environ.get('YMY_CASCADE','1')!='0':
        variant=os.environ.get('YMY_CASCADE_STUDY','')
        if variant:
            assert variant in ('dry','lip','mouth','falls')
            f=tmp/('audit'+name[5:])/'cascade'/('draw-'+variant+'.json')
            assert f.is_file()
            add(f)
        else:add(tmp/name/'tablets/cascade.json')
    if x1>4178 and x0<4231 and z1>676 and z0<703 and os.environ.get('YMY_SCREEN','1')!='0':
        variant=os.environ.get('YMY_SCREEN_STUDY','')
        if variant:
            assert variant in ('wall','chair','cloth','bare')
            f=tmp/('audit'+name[5:])/'screen'/('draw-'+variant+'.json')
            assert f.is_file()
            add(f)
        else:add(tmp/name/'tablets/screen.json')
    if z1>679 and z0<688 and any(x1>x-4 and x0<x+5 for x in (4187,4221)) and os.environ.get('YMY_URN','1')!='0':
        add(tmp/name/'tablets/urn.json')
    if z1>690 and z0<699 and any(x1>x-5 and x0<x+6 for x in (4179,4229)) and os.environ.get('YMY_OBELISK','1')!='0' and (tmp/name/'tablets/obelisk.json').is_file():
        add(tmp/name/'tablets/obelisk.json')
    if z1>676 and z0<713 and any(x1>l and x0<h for l,h in [(4149,4171),(4237,4260)]) and os.environ.get('YMY_BAROQUE','1')!='0':
        add(tmp/name/'tablets/baroque.json')
    if x1>1458 and x0<1498 and z1>735 and z0<775 and os.environ.get('YMY_WEN','1')!='0':
        partial=os.environ.get('YMY_WEN_DRAW')
        if partial is None:add(tmp/name/'tablets/wen.json')
        else:add(tmp/('audit'+name[5:])/'wen'/('draw'+partial+'.json'))
    if x1>1505 and x0<1513 and z1>961 and z0<968 and os.environ.get('YMY_FAN','1')!='0':
        pose=os.environ.get('YMY_FAN_POSE')
        if pose is None:add(tmp/name/'tablets/feather.json')
        else:
            assert 0<=int(pose)<72
            add(tmp/('audit'+name[5:])/'fan/pose'/('%02d.json'%int(pose)))
    if x1>3861 and x0<3894 and z1>622 and z0<674 and os.environ.get('YMY_ZODIAC','1')!='0':
        add(tmp/name/'tablets/zodiac.json')
    if x1>3587 and x0<3592 and z1>644 and z0<653:
        angle=float(os.environ.get('YMY_GATE_ANGLE','90'))
        if angle>=0:add(tmp/name/'tablets/iron.json',angle)
    if os.environ.get('YMY_CHAIR') and x1>1926 and x0<1940 and z1>1326 and z0<1338:
        phase=int(os.environ['YMY_CHAIR'])
        assert phase in range(4)
        add(tmp/('audit'+name[5:])/'theatre'/('seat%d.json'%phase))
    if not a:return None
    rows=np.concatenate(a)
    centers=rows[:,:3]
    centers-=[x0,low,z0]
    return np.ascontiguousarray(rows[(centers[:,0]>=0)&(centers[:,0]<x1-x0)&(centers[:,2]>=0)&(centers[:,2]<z1-z0)])
