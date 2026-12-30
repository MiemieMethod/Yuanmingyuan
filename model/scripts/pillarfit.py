"""复核四座华表的逐件连接、透孔面积和两条对角线对称性。"""
from pillars import *
from collections import defaultdict
from rotundafit import diffs
import cv2
def fit():
    check()
    result=[]
    data=repeat()
    assert json.loads(model.read_text('utf8'))==data
    for site in range(4):
        check()
        rows=[row[1:]for row in data['rows']if row[0]==site]
        c,h,r=[],[],[]
        n=len(rows)
        for a,m,p,s,q in rows:
            mat=ship.matrix(q)
            c.append(p+mat@(np.array(s)/2))
            h.append(np.array(s)/2)
            r.append(mat.T)
        # 四处平石都单独在 pillarSave 中逐格读验
        c.append([0,-.5,0]);h.append([3,.5,3]);r.append(np.eye(3))
        c=np.asarray(c);h=np.asarray(h);r=np.asarray(r)
        ext=(np.abs(r)*h[:,:,None]).sum(1)
        low=c-ext;high=c+ext
        a,b=np.where(np.all(np.minimum(high[:n,None],high[None])-np.maximum(low[:n,None],low[None])>=-2.e-5,axis=2))
        a,b=a[a<b],b[a<b]
        gap=diffs(a,b,c,h,r)
        direct=defaultdict(set)
        for i,j in zip(a[gap<=2.e-5],b[gap<=2.e-5]):
            direct[i].add(j);direct[j].add(i)
        visited=set()
        def flood(start):
            todo=[start];gather=set()
            while todo:
                t=todo.pop()
                if t not in visited:
                    visited.add(t);gather.add(t);todo.extend(direct[t])
            return gather
        linked=flood(n)
        missed=[]
        for i in range(n):
            if i not in visited:
                grp=sorted(flood(i))
                missed.append([len(grp),i,rows[i][:2],np.round(c[i],4).tolist()])
        if missed:print('missed',len(missed),[m for m in missed[:25]])
        assert not missed
        bounds=[]
        for idx in range(len(nameset)):
            which=np.array([i for i,row in enumerate(rows)if row[0]==idx])
            box=[low[which].min(0),high[which].max(0)]
            bounds.append(np.round(box,6).tolist())
        # 垂直正投影，只取两端与柱身，三层云气也纳入遮挡。每格四百像素，取面积大于 0.004 平方格的孔。
        res=400
        screen=np.zeros((4*res,6*res),np.uint8)
        for i,(g,m,p,s,q)in enumerate(rows):
            if low[i,1]>13.5 or high[i,1]<9.5:continue
            xy=ship.corner(p,s,q)[:,:2]
            hull=cv2.convexHull(np.rint((xy-[0.,13.5])*[res*pillars[site][2],-res]+[3*res,0]).astype('i4'))
            cv2.fillConvexPoly(screen,hull,255)
        _,cc,stat,center=cv2.connectedComponentsWithStats(255-screen,connectivity=4)
        holes=[]
        for lab,(x,y,w,H,area)in enumerate(stat):
            if lab and area>.004*res**2 and x>0 and y>0 and x+w<6*res and y+H<4*res:
                holes.append(np.round([center[lab][0]/res-3,13.5-center[lab][1]/res,w/res,H/res,area/res**2],4).tolist())
        if not site:cv2.imwrite(str(work/'openings.png'),screen)
        print('Contact',names[site],len(linked)-1,len(direct[n]),'eyes',holes)
        stat=dict(parts=n,checked=len(gap),contact=int((gap<=2.e-5).sum()),attached=len(direct[n]),reached=len(linked)-1,
            bounds=bounds,groups=nameset,numbers=[sum(1 for row in rows if row[0]==i)for i in range(len(nameset))],holes=holes)
        assert any(q[0]>1.2 and q[4]>.065 for q in holes)
        if site:assert stat['holes']==result[0]['holes']
        result.append(stat)
    (work/'fit.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':fit()
