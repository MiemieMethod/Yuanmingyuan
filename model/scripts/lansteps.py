"""从 ZIP 读取中心线之间的踏面与顶空，不以中心脚高差判断能否行走。"""
from lanplate import work,save,check
from walkshape import Walkable,HIGH,EPS,UP
from volume import Volume
import sys,json
def main(src,tag):
    check()
    routes=json.loads((work.parent/'walk-all.json').read_text('utf8'))
    v=Volume(1664,60,1260,1762,119,1437,src,tag)
    w=Walkable(v.grid,1664,1260,60)
    paths=[];stairs=[];worst=0;head=9999;num=0
    for id in [443,92]:
        pair=[]
        for direction,steps in enumerate(routes[id-1]['paths']):
            contacts=[]
            for i,(a,b)in enumerate(zip(steps,steps[1:])):
                x,h,z=a
                u,k,t=b
                dx,dz=u-x,t-z
                assert w.step(tuple(a),dx,dz)==tuple(b)
                seq=w.track(min(x,u),min(z,t),abs(dz))
                if dx+dz<0:seq=seq[::-1]
                heights=[h];over=9999;clearance=9999
                for poses in seq:
                    # 全部约束同时成立，不能有两条可达而未指明的重叠脚面。
                    area=[(p,q)for p,q in poses if abs(p-h)<=UP and max(p,h)+HIGH<=min(q,over)+EPS]
                    assert len(area)==1,(i,id,a,b,area)
                    p,q=area[0];num+=1
                    clearance=min(clearance,min(q,over)-max(h,p))
                    if p!=h:heights.append(p)
                    worst=max(worst,abs(p-h))
                    over=q;h=p
                assert h==k and clearance>=1.8-EPS and len(heights)<=3
                head=min(head,clearance)
                if len(heights)>2:
                    stairs.append([id,direction,i,a,b,heights])
                    assert abs(heights[0]-heights[2])==1 and abs(heights[0]-heights[1])==.5
                contacts.append(heights)
            pair.append(contacts)
        assert pair[0]==[q[::-1]for q in pair[1][::-1]]
        paths.append(pair)
    assert len(stairs)==26 and worst<=.5
    save(work/'risers.json',dict(paths=paths,stairs=stairs,grid=v.report(),intervals=num,maximum=worst,head=head))
    print('PASS Lanting steps zip',len(stairs),sum(len(p)for r in paths for p in r),num,worst,head)
if __name__=='__main__':main(*sys.argv[1:])
