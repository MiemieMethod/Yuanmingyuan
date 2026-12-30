"""逐格检查压缩包里的东、西夹道，包括两端台阶下的第一格。"""
from baroqueeyes import *
from walkshape import catalog
from collections import Counter
import zipfile,hashlib
def launch(src,tag):
    check()
    v=Volume(*bounds,src,tag)
    p=json.loads((work/'programzip.json').read_text('utf8'))
    assert p['region']==json.loads(json.dumps(v.report()))
    assert p['route']==json.loads(json.dumps(routes(v)))
    result=[]
    with zipfile.ZipFile(src)as z:
        for k,path in enumerate(p['route']):
            turns=[];q=path['path']
            for j,i in enumerate([1447+2*k,1448+2*k]):
                a='datapacks/three_gardens/data/ywalk/functions/'
                t=z.read(tag+'/'+a+'go/'+str(i)+'.mcfunction').decode()
                assert 'run function ywalk:begin/'+str(i)in t
                tp=z.read(tag+'/'+a+'begin/'+str(i)+'.mcfunction').decode()
                x,y,b=q[-1 if j else 0]
                assert 'tp @s '+str(x+.5)+' '+str(y)+' '+str(b+.5)+' ' in tp
                assert '泽兰堂' in tp and str(path['steps'])+' 格'in tp
                turns.append('/function ywalk:go/'+str(i))
            solids=[];states=[]
            for i,(x,y,b) in enumerate(q):
                yy=int(y-.25)
                code=v.val(x,yy,b);name=NAME[code]
                assert name not in ('grass_block','dirt','water','air','barrier')
                assert any(abs(c[4]+yy-y)<.000001 for c in catalog()[code]),(i,name,x,yy,b,catalog()[code])
                solids.append(name);states.append(string(code))
            tail={s:solids[96:].count(s) for s in set(solids[96:])}
            print(k,len(q),Counter(solids),tail,flush=True)
            result.append(dict(steps=path['steps'],solids=solids,states=states,counts=Counter(solids),go=turns))
    save(work/'supports.json',result)
    print('PASS Baroque footsteps',sum(len(t['solids'])for t in result))
if __name__=='__main__':launch(*sys.argv[1:])
