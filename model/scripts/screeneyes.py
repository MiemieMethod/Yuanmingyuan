"""逐机位核对地面、站姿、实体净空和第一件可见物。"""
from screen import *
from volume import Volume
from walkshape import Walkable
import sys,hunteyes,screenfit
from functools import lru_cache
bounds=[4121,61,588,4289,115,708]
keys=['screen','hunt','cascade','spires']+(['urn']if int(CACHE.name[5:])>=55 else[])+(['obelisk']if int(CACHE.name[5:])>=56 else[])+(['baroque']if int(CACHE.name[5:])>=57 else[])
def whole():
    models=[json.loads((tab/(k+'.json')).read_text('utf8'))for k in keys]
    rows=[];anchors=[];desc=[]
    for k,d in enumerate(models):
        offset=len(anchors);anchors+=d['anchors']
        for i,(b,g,m,p,s,q)in enumerate(d['rows']):
            rows.append([offset+b,g,m,p,s,q]);desc.append([k,b,g,i])
    # 每组的姿态均取方块展示实体中保存的单精度值。
    b,g,m,p,s,q=map(np.array,zip(*rows))
    h=s.astype('f4').astype('d')/2
    A=Rotation.from_quat(q.astype('f4').astype('d')).as_matrix()
    c=np.array(anchors)[b]+p.astype('f4').astype('d')+(A@h[...,None]).squeeze(-1)
    return c,h,A.transpose(0,2,1),np.linalg.norm(h,axis=1),desc,models
def solve(a,q,H):
    c,h,r,L,desc,models=H
    u=unit(V(q)-a)
    v=unit(np.cross(u,Y));w=np.cross(v,u)
    # 瞄准点周围 0.16 格见方的 25 道射线，球面初筛后按 3 轴切片求首交。
    D=V(q)-a+np.array([v*i*.04+w*j*.04 for i in range(-2,3)for j in range(-2,3)])
    D/=np.linalg.norm(D,axis=1)[:,None]
    d=c-a
    t=np.einsum('ij,j->i',d,u)
    dist=np.linalg.norm(V(q)-a)
    j=np.flatnonzero((np.linalg.norm(d-t[:,None]*u,axis=1)<=L+.2*(1+abs(t)/dist))&(t+L>=0)&(t<dist+L+3))
    R=r[j];P=np.einsum('ijk,ik->ij',R,d[j])
    U=np.einsum('ijk,lk->ilj',R,D)
    U[abs(U)<1e-12]=1e-12
    low=(P-h[j])[:,None,:]/U;high=(P+h[j])[:,None,:]/U
    near=np.maximum(0,np.min([low,high],axis=0).max(2))
    far=np.max([low,high],axis=0).min(2)
    near[far<near]=np.inf
    first=near.argmin(0);depth=near.min(0)
    def result(i):
        if depth[i]==np.inf:return [-1,-1,-1,None]
        k,b,g,num=desc[j[first[i]]]
        return [k,b,g,num]
    k,b,g,num=result(12)
    if k<0:return dict(part='空',n=0,err=999)
    support=sum(result(i)[:2]==[k,b]for i in range(25))
    return dict(part=models[k]['names'][b],item=models[k]['groups'][g],model=keys[k],idx=int(num),n=support,err=round(float(dist-depth[12]),5))
def eyes(v,debug=False):
    src=json.loads((reference/'spots.json').read_text('utf8'))
    hunteyes.bounds=bounds
    w=Walkable(v.grid,bounds[0],bounds[2],bounds[1])
    img=hunteyes.clear(v.grid)
    H=whole();M=screenfit.matrix(H[-1][0])
    result=[]
    for i,(k,title,foot,aim,note)in enumerate(src):
        x,y,z=foot;floor=v.block(x,int(y-.01),z)
        room=next((b-t for t,b in w.at(x,z)if abs(t-y)<.00001),0.)
        e,p,q=hunteyes.pose(foot,aim)
        vis=hunteyes.visibility(img,e,aim)
        bad=[]
        if z>=676:_,bad=screenfit.passage(M,[{'paths':[[foot]]}])
        # 以游戏命令保留两位小数后的射向再验一次，避免只对未舍入的目标点成立。
        ya,pi0=np.deg2rad([p,q])
        axis=V([-sin(ya)*cos(pi0),-sin(pi0),cos(ya)*cos(pi0)])
        aimed=V(e)+axis*np.linalg.norm(V(aim)-e)
        r=solve(V(e),aimed,H)
        if debug:
            print(k,foot,vis,floor,room,len(bad),r['part'],r.get('item'),r['n'],r['err'],list(w.at(x,z))[:3]if not room else'')
        else:
            assert room>=1.8 and floor not in ('air','water','barrier')and not bad,(k,room,floor,bad)
            assert vis==27 and r['n']>=12 and abs(r['err'])<1.5,(k,r,vis)
            if i>=14:assert floor=='yellow_carpet'and y==73.0625
        result.append(dict(key=k,title=title,foot=foot,eye=e,aim=aim,yaw=p,pitch=q,note=note,clear=vis,
                 floor=floor,target=r,group=['wall','seat','crane','water'][i//5],cmd='/function yscreen:at/'+k))
    return result
if __name__=='__main__':
    d=eyes(Volume(*bounds),'test'in sys.argv)
    if 'test' not in sys.argv:
        save(work/'sightlines.json',d)
        print('PASS screen eyes',len(d),min(q['clear']for q in d),min(q['target']['n']for q in d))
