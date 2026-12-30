"""逐角检验转轴、羽面和低杆。按原版块形与展示实体的实际八角做分离轴测试。"""
from feather import *
from rotundafit import diffs
from walkshape import catalog
from collections import defaultdict
from scipy.spatial.transform import Slerp
import itertools,sys
def scene():
    a=load_region(2,1,CACHE/'lettergrid')
    rows=[]
    for z,y,x in itertools.product(range(962,967),range(69,76),range(1505,1513)):
        i=int(a[z%512,y-LOW,x%512])
        if NAME[i]in {'barrier','water','cave_air','air','light'}:continue
        for box in catalog()[i]:
            lo,hi=arr(box).reshape(2,3)
            rows.append([-1,-1,arr([x,y,z])+lo-anchor,hi-lo,[0,0,0,1]])
    return rows
def contact(rows,real,links,errors=False):
    n=len(rows);full=rows+real
    rot=Rotation.from_quat(arr([q[-1]for q in full])).as_matrix()
    r=rot.transpose((0,2,1))
    h=arr([q[3]for q in full])*.5
    c=arr([q[2]for q in full])+np.einsum('ijk,ik->ij',rot,h)
    m=(np.abs(r)*h[:,:,None]).sum(1)
    low=c-m;high=c+m
    a,b=np.where(np.all(np.minimum(high[:n,None],high[None])-np.maximum(low[:n,None],low[None])>=-3e-5,axis=2))
    a,b=a[a<b],b[a<b]
    gap=diffs(a,b,c,h,r)
    touch=defaultdict(set);collisions=[];contacts=set()
    for i,j,s in zip(a[gap<=3e-5],b[gap<=3e-5],gap[gap<=3e-5]):
        h1,h2=full[i][0],full[j][0]
        if h2==-1:contacts.add(i)
        elif links[i]!=links[j] and links[i]+links[j]>1 and s<-.0001:
            collisions.append((int(i),int(j),h1,h2,round(float(s),5)))
        touch[i].add(j);touch[j].add(i)
    todo=list(contacts);connected=set()
    while todo:
        i=todo.pop()
        if i not in connected:
            connected.add(i)
            todo.extend(touch[i]-connected)
    loose=set(range(n))-connected
    if loose and errors:print('loose',[(int(i),rows[i][:2],tidy(c[i]))for i in sorted(loose)[:10]])
    if collisions and errors:print('pin',collisions[:3])
    def scope(which):
        z=[q for q,(layer,*_)in enumerate(rows)if layer in which];return [tidy(low[z].min(0)),tidy(high[z].max(0))]
    return dict(ground=len(contacts),anchored=n-len(loose),collisions=collisions,bounds=scope(groupset),fan=scope((5,6,7)),leg=scope((3,)))
groupset=set(range(11))
def subframe(g,phi,u):
    # Java 左旋作球面差值，平移作线性差值。右旋保留构件本身的角度。
    p,q=drive(phi),drive(phi+360/turn)
    delta=[(Slerp([0.,1.],Rotation.from_matrix([a,d]))(u).as_matrix(),(1-u)*b+u*e)for(a,b),(d,e)in zip(p,q)]
    out=[]
    for(j,m,v,s,w),k in zip(g['local'],g['links']):
        B,t=delta[k]
        x=(1-u)*(p[k][0]@arr(v)+p[k][1])+u*(q[k][0]@arr(v)+q[k][1])
        out.append([j,m,tidy(x),s,quat(B@ship.matrix(w))])
    return out
def run():
    check()
    g=build()
    bare='--bare'in sys.argv
    if bare:ground=[[-1,-1,[-4,-1,-2],[8,1,4],[0,0,0,1]]]
    else:
        ground=scene()
        assert g==json.loads(model.read_text('utf8'))
        assert measure(g)==lattice.read_text('ascii')
    first=contact(g['geometry'],ground,g['links'],True)
    print('base',first,flush=True)
    if '--first'in sys.argv:return
    rows=[];worst=0;pinErr=0;last=None
    for i in range(phaseCount):
        if i%6==0:check()
        deg=i*360/phaseCount
        assert abs(np.linalg.norm(pin(deg)-tail(deg))-L)<1e-8
        raw=state(g,deg)
        ideal=contact(raw,ground,g['links'],i<2)
        actual=ideal
        if i%3:
            sub=subframe(g,(i//3)*15,(i%3)/3)
            worst=max(worst,float(np.linalg.norm(arr([v[2]for v in raw])-arr([v[2]for v in sub]),axis=1).max()))
            actual=contact(sub,ground,g['links'],i<2)
        a,b=pin(15*(i//3)),pin(15*(1+i//3))
        pinErr=max(pinErr,float(np.linalg.norm(pin(deg)-(a+(b-a)*(i%3)/3))))
        for step in (ideal,actual):
            assert step['anchored']==len(raw)and not step['collisions'],(i,step)
            assert step['ground']==first['ground'] and step['bounds'][0][1]==0
        rows.append(dict(phase=i,rot=deg,center=tidy(pin(deg)),handle=tidy(tail(deg)),box=ideal['bounds'],link=actual['anchored']))
        last=actual
    h,w=first['bounds'][1][1],first['fan'][1][2]-first['fan'][0][2]
    assert 3.51<h<3.59 and 2.77<w<2.88 and abs(H-2.0352)<1e-6
    assert worst<.018 and pinErr<.001
    summary=dict(states=phaseCount,pieces=len(g['local']),fastened=first['anchored'],ground=first['ground'],approxError=worst,pinError=pinErr,
                 ideal=first,wingSpan=w,tip=h,center=H,rodY=rodY,clear=not bare,poses=rows)
    if not bare:save(fanDir/'fit.json',summary)
    print('PASS Feather fit',len(rows),len(g['geometry']),w,h,H,'peak interpolation',round(worst,6),'pin',round(pinErr,6))
if __name__=='__main__':run()
