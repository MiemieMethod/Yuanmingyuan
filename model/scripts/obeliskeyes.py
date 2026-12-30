"""观水法方塔与盆树的站位。北望与南望相反，东西按园中固定方位标示。"""
from obelisk import *
from volume import Volume
import screeneyes as se,hunteyes as he,screenfit,obeliskfit
from walkshape import Walkable,corners
bounds=[4166,62,645,4243,98,706]
def sight(v,debug=False):
    he.bounds=bounds
    w=Walkable(v.grid,bounds[0],bounds[2],bounds[1])
    img=he.clear(v.grid)
    H=se.whole();d=H[-1][se.keys.index('obelisk')]
    assert d==json.loads(model.read_text('utf8'))and len(d['rows'])==9422
    F=d['features'];U=obeliskfit.matrix(d);S=screenfit.matrix(H[-1][0])
    extra=[obeliskfit.matrix(H[-1][se.keys.index('urn')])]
    out=[];routes=[]
    for k,x0 in enumerate(centers):
        prefix='ew'[k]
        sign=(1,-1)[k]
        for i,(name,title,spot,dx,dz,note,group) in enumerate(json.loads((reference/'views.json').read_text('utf8'))):
            key=prefix+'_'+name
            if k and spot=='东前爪':spot='西前爪'
            x=x0-sign*dx;z=OZ+dz
            y=69
            foot=[x,y,z];goal=labels[k]+spot
            aim=list(F[goal])
            if name=='claw':aim=tidy(V(aim)+[-.397*sign,.26,.166])  # 趾尖贴着座面，仰看时取它上方的趾节。
            room=next((h-t for t,h in w.at(x,z)if t==y),0.)
            e,p,q=he.pose(foot,aim)
            vis=he.visibility(img,e,aim)
            floor=v.block(x,y-1,z)
            yaw,pitch=np.deg2rad([p,q])
            axis=V([-sin(yaw)*cos(pitch),-sin(pitch),cos(yaw)*cos(pitch)])
            aimed=V(e)+axis*np.linalg.norm(V(aim)-e)
            r=se.solve(V(e),aimed,H)
            bad=[]
            for M in [U,S,*extra]:bad+=obeliskfit.passage(M,[{'paths':[[foot]]}])[1] if z>=676 else []
            ok=(room>=1.8 and floor not in ('air','water','barrier') and vis==27 and not bad and
                r.get('model')=='obelisk'and r.get('part')==labels[k] and r.get('item')==groups[group]and r['n']>=24 and abs(r['err'])<.78)
            if debug:
                print(ok,key,x,z,vis,floor,round(room,3),len(bad),r.get('item'),r['n'],r['err'])
            else:assert ok,(key,foot,vis,floor,room,bad[:2],r)
            out.append(dict(key=key,title=title,side=k,name=labels[k],foot=foot,aim=aim,eye=e,source=goal,floor=floor,clear=vis,group=group,
                      yaw=p,pitch=q,note=note,target=r,cmd='/function yobel:at/'+key))
    return out
def pathway(v,items):
    w=Walkable(v.grid,bounds[0],bounds[2],bounds[1])
    pairs=['e_lip','e_claw','e_waist','e_front','e_cap','w_cap','w_front','w_waist','w_claw','w_lip']
    foot={q['key']:tuple(q['foot'])for q in items}
    path=[foot[pairs[0]]];stops=[0]
    via=[[(4232,69,686)],[(4230,69,684)],[],[(4229,69,674)],[],[(4179,69,674)],[],[(4178,69,684)],[(4176,69,686)]]
    for key,between in zip(pairs[1:],via,strict=True):
        t=w.line([path[-1],*between,foot[key]])
        assert t and w.reverse(t),(path[-1],foot[key])
        path.extend(t[1:]);stops.append(len(path)-1)
    assert w.reverse(path) and len(set(path))==len(path)
    for name,read in [('urn',obeliskfit.matrix),('obelisk',obeliskfit.matrix),('screen',screenfit.matrix)]:
        D=read(json.loads((tab/(name+'.json')).read_text('utf8')))
        count,bad=obeliskfit.passage(D,[dict(paths=[path,path[::-1]])])
        assert not bad,(name,len(bad),bad[:8])
    return dict(stations=pairs,steps=len(path)-1,corners=corners(path),path=path,index=stops)
if __name__=='__main__':
    result=sight(Volume(*bounds),'test'in sys.argv)
    if 'test'not in sys.argv:
        route=pathway(Volume(*bounds),result);save(work/'path.json',route);print(route['steps'],route['corners'])
        save(work/'sight.json',result);print('PASS obelisk poses',len(result),min(q['target']['n']for q in result))
