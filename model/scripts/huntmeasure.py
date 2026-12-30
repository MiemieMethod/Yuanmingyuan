"""复量十三座。标记墨心、上层定位、整格原点和水下基座，分别说明偏差。"""
from hunt import *
from huntmesh import get
from volume import Volume
from scipy.ndimage import label
from zones.europe import _DASHUI_A as A,_DASHUI_B as B,_DASHUI_N as N,_DASHUI_S as S
import csv,math
def make(src,tag):
    check()
    scene=get(work/'scene.json')
    fit=get(work/'fit.json')
    hot=get(work/'zip.json')
    assert hot==get(work/'world.json') and scene['sha']==hot['detail']['sha']
    v=Volume(*hot['bounds'],src,tag)
    assert v.report()['sha256']==hot['blocks']['sha256']
    def cellsX(t,b):
        return np.array([[u,j]for u in range(1-len(t),len(t))for j in range(t[abs(u)],b[abs(u)]+1)],int)
    rim,cells=cellsX(N,S),cellsX(A,B)
    spec=[]
    for key,t,b in [('outer',N,S),('inner',A,B)]:
        target=V(plan[key])
        exact=np.column_stack([t,b])
        error=abs(target-exact)
        assert error.max()<=.50001
        spec.append(dict(key=key,lo=t,hi=b,sample=len(t),columns=2*len(t)-1,mean=float(error.mean()),worst=float(error.max())))
    bed=np.zeros((85,45),'u1');water=[];materials=Counter()
    for u,z in cells:
        name=v.block(4204+int(u),68,626+int(z))
        if name=='water':water.append([int(u),int(z)])
        else:bed[u+42,z+21]=1;materials[name]+=1
    assert len(cells)==2020 and len(water)==1855 and water==scene['water']
    mask,n=label(bed)
    assert n==13 and int(bed.sum())==165
    def xy(m):return (V(m)-plan['center'])@V(plan['matrix']).T*plan['scale']
    def back(m):return V(m)/plan['scale']@V(plan['matrix'])+plan['center']
    raw=[plan['deer']]+plan['W']+plan['E']
    order=[0,1,2,3,4,5,11,6,7,8,9,10,12]
    names=['中鹿','西犬一','西犬二','西犬三','西犬四','西犬五','西端兽','东犬一','东犬二','东犬三','东犬四','东犬五','东端兽']
    prev=[[0,0]]+[[k*x,z]for k in (-1,1)for x,z in [[8,7],[16,10],[24,8],[31,2],[27,-5],[35,-2]]]
    rows=[]
    used=set()
    for i,key in enumerate(order):
        a=raw[i];p=xy(a)
        assert np.max(abs(back(p)-a))<.00001
        b=V(scene['anchors'][key])[[0,2]]-D[[0,2]]
        c=np.rint(b).astype(int)
        r=int(mask[c[0]+42,c[1]+21])
        assert r>0 and r not in used
        used.add(r)
        pts=np.argwhere(mask==r)-[42,21]
        assert len(pts)==(15 if key in (0,11,12)else 12)
        center=pts.mean(axis=0)
        assert np.max(abs(center-c))<=.50001
        q=V(prev[i])
        errs=V([np.linalg.norm(t-p)for t in (b,c,center,q)])
        if i:
            assert abs(errs[0]-fit['after'][i-1])<1.e-7 and abs(errs[3]-fit['before'][i-1])<1.e-7
        rows.append(dict(key=key,name=names[i],ink=tidy(a),local=tidy(p),java=tidy(b),grid=tidy(c),
                    lower=tidy(center),box=[pts.min(0).tolist(),pts.max(0).tolist()],size=len(pts),old=tidy(q),err=tidy(errs)))
    angle=math.degrees(math.atan2(plan['matrix'][0][1],plan['matrix'][0][0]))
    errs=V([r['err']for r in rows[1:]])
    info=dict(rows=rows,level=68,angle=angle,scale=plan['scale'],rim=len(rim),pool=len(cells),
        water=len(water),stone=int(bed.sum()),materials=dict(materials),stats=spec,
        outsideMean=tidy(errs.mean(0)),outsideMax=tidy(errs.max(0)),deer=rows[0]['err'][0])
    save(work/'registration.json',info)
    with (work/'座心对照.csv').open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f)
        columns=['座名','地样横像素','地样纵像素','图上折格 X','图上折格 Z','Java 锚点 X','Java 锚点 Z','总装起点 X','总装起点 Z',
            '水下石基中点 X','水下石基中点 Z','旧布置 X','旧布置 Z','锚点偏差','整格偏差','石基偏差','旧版偏差','石基格数']
        w.writerow(columns)
        for p in rows:
            w.writerow([p['name'],*[f'{x:.5f}'for k in ('ink','local','java','grid','lower','old','err')for x in p[k]],p['size']])
    print('PASS Dashuifa registration',len(rows),len(rim),len(cells),len(water),int(bed.sum()),info['outsideMean'],info['deer'])
if __name__=='__main__':make(*sys.argv[1:])
