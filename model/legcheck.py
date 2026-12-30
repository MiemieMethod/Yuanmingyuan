"""查验岸边支线、慢靠船位、放船视线与登岸踏步。"""
import os, argparse
import json
import math
from pathlib import Path
import sys
import zlib

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE
from boatcheck import (AIR, WATER, GROUND, WIDTH, LENGTH, TILE, LOW, DIRECTIONS,
                       RADIUS, check_pause, safe, read_json)
from connectorcheck import CAP, REQUIRED, measure, contact, turn
from blockstates import string, sid

def require(ok, message):
    if not ok:
        raise ValueError(message)

def water(p, integer=False):
    x,y,z = p
    require(y==66 and 1<=x<WIDTH-1 and 1<=z<LENGTH-1 and
            (not integer or type(x) is type(z) is int), f'水面坐标错误 {p}')
    return (x,z)

def triples(r):
    yield from r['points']
    for tag in ('launch','landing'):
        a = r.get(tag)
        if not a:
            continue
        if a.get('feet'):
            yield a['feet']
        yield a['water']
        for k in ('approach','run','walk','shoreWalk'):
            yield from a.get(k,[])

class Region:
    """Read only the relevant boxes. A tile is streamed once for all routes."""
    def __init__(self,r):
        xyz=list(triples(r))
        a,_,b=map(min,zip(*xyz))
        u,_,v=map(max,zip(*xyz))
        require(0<=a<=u<WIDTH and 0<=b<=v<LENGTH,'坐标超出世界')
        self.x=max(0,math.floor(a)-CAP-2)
        self.z=max(0,math.floor(b)-CAP-2)
        self.X=min(WIDTH,math.ceil(u)+CAP+2)
        self.Z=min(LENGTH,math.ceil(v)+CAP+2)
        self.g=np.empty((self.Z-self.z,28,self.X-self.x),'<u2')

    def prepare(self):
        g=self.g
        f=(g[:,1]==WATER).astype('u1')
        for j in (2,3,4):
            f[g[:,j]!=AIR] |= 1<<(j-1)
        f[g[:,0]==WATER] |= 16
        f[g[:,2]==sid('lily_pad')] |= 32
        self.f=f
        self.h=safe(f,3,1,1)

    def block(self,x,y,z):
        require(self.x<=x<self.X and self.z<=z<self.Z and 64<=y<=91,
                f'方块在校核区外 {(x,y,z)}')
        return int(self.g[z-self.z,y-64,x-self.x])

    def segment(self,p,q):
        require(p!=q,f'重复折点 {p}')
        a,b=(p[0]-self.x,p[1]-self.z),(q[0]-self.x,q[1]-self.z)
        res=measure(self.f,self.h,a,b)
        lim=res['limit']
        if lim and 'xyz' in lim:
            x,y,z=lim['xyz']
            lim['xyz']=[x+self.x,y,z+self.z]
            lim['block']=string(self.block(*lim['xyz']),True)
        # For the hull itself also compute the headroom and shallowest water.
        # Slice long oblique lines to avoid allocating a whole-lake mesh.
        n=max(1,math.ceil(math.dist(a,b)/64))
        ceiling=26
        for j in range(n):
            c,d=[tuple(e+(s-e)*k/n for e,s in zip(a,b)) for k in (j,j+1)]
            x0,z0=map(lambda k:max(0,math.floor(k-RADIUS)),map(min,zip(c,d)))
            x1,z1=map(lambda k:math.ceil(k+RADIUS),map(max,zip(c,d)))
            z,x=np.mgrid[z0:z1,x0:x1]
            mask=contact(a,b,x,z)<=RADIUS+1.e-9
            air=self.g[z[mask],2:,x[mask]]==AIR
            if air.size:
                ceiling=min(ceiling,int(np.logical_and.accumulate(air,axis=1).sum(axis=1).min()))
        res['headroom']=ceiling
        res['ok']=bool(res['ok'] and ceiling>=3)
        return res

def fill(grid,regions):
    tiles={}
    for c in regions:
        for i in range(c.x//TILE,(c.X-1)//TILE+1):
            for j in range(c.z//TILE,(c.Z-1)//TILE+1):
                tiles.setdefault((i,j),[]).append(c)
    for (i,j),group in sorted(tiles.items()):
        check_pause()
        path=grid/f'{i}-{j}.deflate'
        a=np.frombuffer(zlib.decompress(path.read_bytes()),'<u2').reshape(TILE,-1,TILE)
        require(a.shape[1]>=92-LOW,f'{path} 高度不足')
        x,z=i*TILE,j*TILE
        for c in group:
            p,q=max(x,c.x),max(z,c.z)
            u,v=min(x+TILE,c.X),min(z+TILE,c.Z)
            c.g[q-c.z:v-c.z,:,p-c.x:u-c.x]=a[q-z:v-z,64-LOW:92-LOW,p-x:u-x]
        del a
    for c in regions:
        c.prepare()
    return len(tiles)

def run(c,points):
    pts=[water(p)for p in points]
    parts=[]
    for k,(p,q) in enumerate(zip(pts,pts[1:])):
        check_pause()
        parts.append(dict(segment=k+1,start=points[k],end=points[k+1],
                          bend=turn(pts[k-1],p,q)if k else 0,**c.segment(p,q)))
    require(parts,'折线需要两个不同的点')
    narrow=min(parts,key=lambda s:s['radius'])
    return dict(passed=all(s['ok']for s in parts),
                length=round(sum(math.dist(p,q)for p,q in zip(pts,pts[1:])),3),
                minimum=narrow,width=round(2*narrow['radius'],6),
                minAir=min(s['headroom']for s in parts),maxTurn=max(s['bend']for s in parts),
                oneDeep=[s['segment']for s in parts if s['shallow']],segments=parts)

def stand(c,p,full=False,next_foot=None):
    x,y,z=p
    block=c.block(x,y-1,z)
    name=string(block,True)
    good=bool(GROUND[block])
    # 上层半级通往低岸。放船点本身仍须为整面，后退一步或岸路可踩石阶。
    if not good and name=='polished_andesite_stairs[facing=west]' and next_foot is not None:
        from walkshape import Walkable
        w=Walkable(c.g,c.x,c.z,64)
        p1=tuple(p);p2=tuple(next_foot);dx=p2[0]-x;dz=p2[2]-z
        require((dx,dz)==(1,0) and p2[1]==y-1,f'岸阶方向不符 {p}')
        require(w.step(p1,dx,dz)==p2 and w.step(p2,-dx,-dz)==p1,f'岸阶不能双向通行 {p}')
        good=True
    # 靠御舟南舷的外踏是上半木板，后退一级为北向石英梯。另读脚面和双向台阶。
    if full and not good and (x,y,z) in [(2515,67,1499),(2515,68,1498)]:
        from walkshape import Walkable
        expected={(2515,67,1499):'dark_oak_slab[type=top]',(2515,68,1498):'quartz_stairs'}
        w=Walkable(c.g,c.x,c.z,64)
        p1=(2515,67,1499);p2=(2515,68,1498)
        good=bool(name==expected[x,y,z] and w.step(p1,0,-1)==p2 and w.step(p2,0,1)==p1)
    if not full:
        good |= name in ('dark_prismarine','stone_brick_stairs[facing=west]','quartz_stairs','smooth_quartz',
                         'dark_oak_slab[type=top]','spruce_slab[type=top]')
    require(good,f'{p} 无可靠立足面，脚下为 {name}')
    for yy in range(y,y+(4 if full else 2)):
        b=c.block(x,yy,z)
        require(b==AIR,f'{p} 净空受阻 {(x,yy,z)} {string(b,True)}')
    return name

def steps(c,walk):
    blocks=[]
    for j,p in enumerate(walk):
        x,y,z=p
        blocks.append(stand(c,p,next_foot=walk[j+1] if j+1<len(walk) else None))
        if j:
            u,v,w=walk[j-1]
            require(abs(x-u)+abs(w-z)==1 and abs(y-v)<=1,f'踏步不连续 {walk[j-1]} 到 {p}')
            for a,b in ((u,w),(x,z)):
                require(c.block(a,max(v,y)+1,b)==AIR,f'升降受阻 {p}')
    return blocks

def launch(c,r):
    a=r.get('launch')
    if not a:
        require(r.get('parent') is not None,'独立线路缺放船点')
        return None
    x,y,z=a['feet']
    u,v=water(a['water'],True)
    require(y in (67,68) and
        any((u,v,a['yaw'],a['direction'])==(x+2*i,z+2*j,k,s) for i,j,k,s in DIRECTIONS),
        '放船方向或高度不符')
    floor=stand(c,a['feet'],True)
    rear=(x+(x-u)//2,z+(z-v)//2)
    for yy in (y,y+1,y-1):
        try:
            stand(c,[rear[0],yy,rear[1]],True,a['feet'])
            break
        except ValueError:
            pass
    else:
        raise ValueError(f'{a["feet"]} 后方无落脚余地')
    for i in range(u-1,u+2):
        for j in range(v-1,v+2):
            for k in range(65,69):
                b=c.block(i,k,j)
                require(b==(WATER if k==65 else AIR),f'放船区受阻 {(i,k,j)} {string(b,True)}')
    pitch=a['pitch']
    rise=y+1.62-65.9
    distance=rise/math.tan(math.radians(pitch))
    reach=math.hypot(distance,rise)
    require(1.5<distance<2.5 and reach<5,'放船俯角或距离不符')
    # Traverse every voxel crossed by the actual rounded yaw/pitch.
    origin=np.array([x+.5,y+1.62,z+.5])
    d=np.array([(u-x)*distance/2,-rise,(v-z)*distance/2])
    cuts={0.,1.}
    for p,q in zip(origin,d):
        if q:
            for j in range(math.floor(min(p,p+q))+1,math.ceil(max(p,p+q))):
                cuts.add((j-p)/q)
    times=sorted(cuts)
    for s,t in zip(times,times[1:]):
        pos=tuple(map(math.floor,origin+(s+t)*d/2))
        require(c.block(*pos)==(WATER if pos==(u,65,v) else AIR),f'瞄准被挡 {pos}')
    path=a['run']
    idx={'start':0,'end':-1}[a['at']]
    require(path[0]==[u+.5,66,v+.5] and path[-1]==r['points'][idx],'放船接线端点错位')
    if a.get('shoreWalk'):
        require(a['shoreWalk'][-1]==a['feet'],'码头步道终点错误')
        steps(c,a['shoreWalk'])
    return dict(floor=floor,feet=a['feet'],reach=round(reach,3),water=a['water'],**run(c,path))

def land(c,r):
    a=r['landing']
    path=a['approach']
    require(a['end']==r['points'][-1]==path[0] and path[-1]==a['water'],'靠岸引线端点错位')
    walk=a['walk']
    if a['canLand']:
        require(walk and a['feet'] in walk,'登岸点不在步道上')
        x,y,z=walk[0]
        require(y in (66,67) and math.dist((x+.5,z+.5),water(a['water']))<=1.7,
                '首级离水面过高或过远')
    else:
        require(not walk and a['feet'] is None,'停望点不得声明可上岸')
    result=run(c,path) if len(path)>1 else dict(passed=True,length=0)
    return dict(canLand=a['canLand'],end=a['end'],water=a['water'],feet=a['feet'],
                floors=steps(c,walk),**result)

def validate(r,parents):
    require(r['name'] and r['intro'] and r['refs'] and r['landing']['note'],'说明或证据缺失')
    pts=r['points']
    require(len(pts)>1 and r['stops'][0][1:]==pts[0] and r['stops'][-1][1:]==pts[-1],
            '停望点未覆盖首尾')
    for p in pts:
        water(p,True)
    at=0
    for label,*p in r['stops']:
        require(label,'停望点缺名称')
        at=pts.index(p,at)+1
    parent=r['parent']
    if parent:
        require(parent!=r['name'] and r['parentPoint'] in pts and
                r['parentPoint'] in parents[parent]['points'],f'与 {parent} 无共同接点')
    else:
        require(r['parentPoint'] is None,'孤立路线接点异常')

def audit(grid,file,standard=True):
    check_pause()
    require((grid/'model.json').is_file(),f'未发现完整缓存 {grid}/model.json')
    read_json(grid/'model.json')
    legs=read_json(file)
    require(legs and (len(legs)>=11 or not standard),'分支条数有误')
    require(len({r['name']for r in legs})==len(legs),'分支重名')
    parents={r['name']:r for f in ('boat','connectors')
             for r in read_json(ROOT/'notes'/(f+'.json'))}
    parents.update({r['name']:r for r in legs})
    regions=[Region(r)for r in legs]
    count=fill(grid,regions)
    report=dict(grid=str(grid),data=str(file),tiles=count,boatRadius=RADIUS,
        requiredHalfWidth=REQUIRED,requiredAir=3,radiusCap=CAP,airCap=26,routes=[])
    for r,c in zip(legs,regions):
        check_pause()
        a=dict(name=r['name'],parent=r.get('parent'),errors=[])
        for key,fn in [('data',lambda:validate(r,parents)),('route',lambda:run(c,r['points'])),
                       ('launch',lambda:launch(c,r)),('landing',lambda:land(c,r))]:
            try:
                s=fn()
                if s is not None:
                    a[key]=s
                    if not s['passed']:
                        for seg in s['segments']:
                            if not seg['ok']:
                                a['errors'].append(dict(section=key,segment=seg['segment'],
                                     at=seg['limit'],radius=seg['radius'],air=seg['headroom']))
            except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError) as ex:
                a['errors'].append(dict(section=key,message=str(ex)))
        a['passed']=not a['errors']
        report['routes'].append(a)
        print('PASS' if a['passed'] else 'FAIL',a['name'],
              a.get('route',{}).get('width'),a['errors'][:2])
    report['passed']=all(r['passed']for r in report['routes'])
    return report

def main():
    check_pause()
    parser=argparse.ArgumentParser()
    fallback=ROOT/'tmp'/os.environ.get('YMY_BUILD','stage11')/'grid'
    parser.add_argument('grid',nargs='?',type=Path,default=fallback)
    parser.add_argument('out',nargs='?',type=Path,default=ROOT/'tmp'/fallback.parent.name.replace('stage','audit'))
    parser.add_argument('--legs',type=Path,default=ROOT/'notes'/'shortlegs.json')
    args=parser.parse_args()
    require(not args.out.resolve().is_relative_to(args.grid.resolve()),'输出目录不得在冻结缓存内')
    try:
        data=audit(args.grid,args.legs,args.legs.resolve()==(ROOT/'notes'/'shortlegs.json').resolve())
        code=0 if data['passed'] else 1
    except Exception as e:
        data=dict(grid=str(args.grid),data=str(args.legs),passed=False,error=type(e).__name__+': '+str(e))
        print(data['error'],file=sys.stderr)
        code=2
    check_pause()
    args.out.mkdir(parents=True,exist_ok=True)
    path=args.out/'shortlegs.json'
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    return code

if __name__=='__main__':
    raise SystemExit(main())
