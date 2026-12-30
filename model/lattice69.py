"""槛窗上缘加薄木披檐，高窗的两端随木色装透棂。每列都从实有的槛窗和梁枋判定。"""
import numpy as np
from pathlib import Path
import json,hashlib
from collections import Counter
from blockstates import NAME,PROP,sid
def panes(A,low,check):
    out=[]
    key=np.array([n in ('white_stained_glass_pane','light_gray_stained_glass_pane') for n in NAME])
    for j in range(8):
        check()
        for i in range(11):
            sub=A[j*512:j*512+512,71-low:102-low,i*512:i*512+512]
            z,y,x=np.nonzero(key[sub])
            out.append(np.column_stack((x+i*512,y+71,z+j*512)))
    return np.concatenate(out).astype('i4')

def table(f):return np.asarray([f(s,p) for s,p in zip(NAME,PROP)])
def family(s,p):
    if s.endswith(('_planks','_log','_wood','_stem','_hyphae')):
        return next((j for j,k in enumerate(('spruce','dark_oak','mangrove','crimson','warped','oak'),1)if k in s),0)
    return 0
def apply(A,low,cache,check,p=None):
    if p is None:p=panes(A,low,check)
    x,y,z=p.T
    p=p[(x>12)&(z>12)&(x<5619)&(z<4083)&~((x>=3360)&(x<5090)&(z>=506)&(z<=941))]
    timber=table(family)
    transverse=table(lambda n,q:0 if not n.endswith('_glass_pane')or q.get('waterlogged')!='false' else (1 if q['east']==q['west']=='true'and q['north']==q['south']=='false'else 2 if q['north']==q['south']=='true'and q['east']==q['west']=='false'else 0))
    simple=table(lambda n,q:n in ('air','cave_air'))
    unsafe=table(lambda n,q:n.endswith(('_gate','_plate','_button','trapdoor','door','torch','sign','ladder','lantern','wire','lever','banner','carpet'))or n in ('water','chain','barrier','redstone_block','flower_pot'))
    wood=('','spruce','dark_oak','mangrove','crimson','warped','oak')
    cases=[];occ=set();stats=Counter();span=Counter();directions=Counter()
    for i in (0,1):
        check()
        x,y,z=p.T
        def get(a,h,b):return A[z+b,y+h-low,x+a]
        pane=get(0,0,0)
        use=(transverse[pane]==i+1)&(timber[get(0,1,0)]!=0)&(get(0,-1,0)==pane)
        selected=p[use]
        if not len(selected):continue
        x,y,z=selected.T
        pane=get(0,0,0)
        beam=timber[get(0,1,0)]
        deep=(pane==get(0,-2,0))
        # 以两侧房进深和天空露出量定外侧，四邻和两侧视线都须留白。整樘取同一侧。
        fwd=[]
        for sign in (1,-1):
            dx,dz=sign*i,sign*(1-i)
            open0=np.logical_and.reduce([simple[get(dx,h,dz)]for h in (-2,-1,0,1)])
            for a,b,c in [(1,0,0),(-1,0,0),(0,1,0),(0,0,1),(0,0,-1),(0,-1,0)]:
                for j in [0,1]:open0&=~unsafe[get(dx+a,b+j,dz+c)]
            sky=np.sum([simple[get(dx*k,h,dz*k)]for k in [3,5,8]for h in [0,1,2,3,4,6,8,10,12]],axis=0)
            fwd.append((open0,sky))
        u=(z if i else x);v=(x if i else z)
        order=np.lexsort((u,v,y,beam))
        cut=np.nonzero((np.diff(u[order])!=1)|(np.diff(v[order])!=0)|(np.diff(beam[order])!=0)|(np.diff(y[order])!=0))[0]+1
        for run in np.split(order,cut):
            if len(run)<2 or len(run)>16:continue
            score=[float(a[1][run].mean())for a in fwd]
            side=int(score[0]<score[1])
            if score[side]<14 or abs(score[0]-score[1])<2 or not fwd[side][0][run].all():continue
            j=int(run[0]);sign=1-2*side;dx,dz=sign*i,sign*(1-i)
            face=(('south','north'),('east','west'))[i][side]
            color=wood[int(beam[j])];spec=lambda k,s:sid(k+'_trapdoor[facing='+face+',half='+s+']')
            cover=spec(color,'bottom,open=false,powered=false,waterlogged=false')
            grate=spec('mangrove' if color in ('crimson','mangrove','dark_oak')else 'oak','top,open=true,powered=false,waterlogged=false')
            shapes=[]
            for k in run:
                a,h,b=int(x[k])+dx,int(y[k]),int(z[k])+dz
                shapes.append((a,h+1,b,0,cover,1))
                if len(run)>=3 and deep[run].all() and k in (run[0],run[-1]):
                    shapes.append((a,h,b,0,grate,2))
            if any((a,h,b)in occ for a,h,b,*_ in shapes):continue
            span[len(run)]+=1;directions[face]+=1
            for a,h,b,before,end,kind in shapes:
                occ.add((a,h,b));stats['透棂'if kind==2 else'披檐']+=1
                cases.append([a,h,b,before,end,kind])
    check()
    data=np.asarray(sorted(cases),dtype='<u2')
    edits=data[:,:5].copy()
    x,y,z,before,after=edits.T
    assert (A[z,y-low,x]==before).all() and len(occ)==len(edits)
    A[z,y-low,x]=after
    assert np.array_equal(A[z,y-low,x],after)
    report=dict(verified=len(edits),sha256=hashlib.sha256(edits.tobytes()).hexdigest(),窗格=len(p),樘数=sum(span.values()),出檐=directions,分项=stats,连开=span)
    np.savez_compressed(Path(cache)/'lattice69.npz',edits=edits,meta=data[:,5:])
    (Path(cache)/'lattice69.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    return report
