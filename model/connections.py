"""Resolve neighbour-dependent states after joining the districts, including region borders."""
import numpy as np
from blockstates import *
DIRS=('north','east','south','west')
DX=(0,1,0,-1);DZ=(-1,0,1,0)
BED=mask(lambda k:k.endswith('_bed'))
PAIR=mask(lambda k:k in {'peony','lilac','sunflower','rose_bush','tall_grass','large_fern'} or k.endswith('_door'))
LIGHT=mask(lambda k:k in {'lantern','soul_lantern'})
CLIFF=mask(lambda k:k in {'sand','gravel','red_sand','suspicious_gravel'} or k.endswith('_concrete_powder'))
def repair(A,x,y,z):
    stats={}
    items=A[z,y,x]
    def record(k,num):stats[k]=int(num)
    def pick(mask):
        q=np.nonzero(mask[items])[0]
        if not q.size:return tuple(a[:0]for a in [x,y,z,items])
        # A boundary cell may belong to both outgoing architectural buffers.
        code=(z[q].astype('i8')*A.shape[2]+x[q])*A.shape[1]+y[q]
        q=q[np.unique(code,return_index=True)[1]]
        return x[q],y[q],z[q],items[q]
    u,t,v,a=pick(WALL|FENCE|PANE)
    variants=np.zeros(len(a),np.uint16)
    walls=WALL[a];fences=FENCE[a];panes=PANE[a]
    for j in range(4):
        adj=A[v+DZ[j],t,u+DX[j]]
        conn=SOLID[adj]|(walls&(WALL[adj]|GATE[adj]|PANE[adj]))|(fences&(FENCE[adj]|GATE[adj]))|(panes&(WALL[adj]|PANE[adj]))
        variants|=conn.astype('u2')<<j
    variants|=SOLID[A[v,t+1,u]].astype('u2')<<4
    keys=(a.astype('i8')<<5)+variants
    unique,lookup=np.unique(keys,return_inverse=True)
    result=[]
    for key in unique:
        i=int(key>>5);q=int(key&15);top=bool(key&16)
        attrs={}
        if WALL[i]:
            attrs['up']='true' if q not in (5,10) or top else 'false'
            for j,d in enumerate(DIRS):
                attrs[d]=('tall' if top else 'low')if q&(1<<j) else 'none'
        else:
            for j,d in enumerate(DIRS):
                attrs[d]='true'if q&(1<<j)else 'false'
        result.append(setprop(i,**attrs))
    fresh=np.asarray(result,'u2')[lookup]
    A[v,t,u]=fresh
    record('joined_fence_pane_wall',np.count_nonzero(a!=fresh))
    # Preserve explicit stair corners. Compute missing shapes where two straight stairs meet.
    u,t,v,a=pick(STAIR)
    facing=np.full(N,-1,'i1')
    half=np.zeros(N,'u1')
    straight=np.zeros(N,bool)
    for i in np.flatnonzero(STAIR):
        facing[i]=DIRS.index(PROP[i]['facing'])
        half[i]=PROP[i]['half']=='top'
        straight[i]=PROP[i]['shape']=='straight'
    d=facing[a]
    def neighbour(d):return A[v+np.take(DZ,d%4),t,u+np.take(DX,d%4)]
    result=a.copy()
    change=0
    for outer in [True,False]:
        n=neighbour(d if outer else d+2)
        turn=(facing[n]-d)%4
        avoid=neighbour(facing[n]+(2 if outer else 0))
        q=straight[result]&STAIR[n]&(half[n]==half[a])&((turn==1)|(turn==3))&~((facing[avoid]==d)&(half[avoid]==half[a]))
        for r,side in ((1,'right'),(3,'left')):
            sel=q&(turn==r)
            uniq,rem=np.unique(a[sel],return_inverse=True)
            mapped=[setprop(int(i),shape=('outer_'if outer else'inner_')+side)for i in uniq]
            result[sel]=np.asarray(mapped,'u2')[rem]
            change+=int(sel.sum())
    A[v,t,u]=result
    record('stair_corners',change)
    orphan=filled=0
    u,t,v,a=pick(BED|PAIR)
    for X,Y,Z,k in zip(u,t,v,a):
        if A[Z,Y,X]!=k:continue
        p=PROP[k]
        if BED[k]:
            d=DIRS.index(p['facing'])
            f=1 if p['part']=='foot' else -1
            a1,h,a2=X+DX[d]*f,Y,Z+DZ[d]*f
            m=setprop(k,part='head' if f==1 else 'foot')
        else:
            lower=p['half']=='lower'
            a1,h,a2=X,Y+(1 if lower else -1),Z
            m=setprop(k,half='upper' if lower else 'lower')
        adj=int(A[a2,h,a1])
        if adj==m:continue
        if adj==0 and (h>Y or SOLID[A[a2,h-1,a1]]):
            A[a2,h,a1]=m;filled+=1
        else:
            A[Z,Y,X]=0;orphan+=1
    record('paired',filled)
    record('displaced_half_removed',orphan)
    u,t,v,a=pick(CLIFF)
    loose=(A[v,t-1,u]==0)|(A[v,t-1,u]==WATER)
    A[v[loose],t[loose],u[loose]]=sid('andesite')
    record('loose_gravel_secured',loose.sum())
    # A lantern attached to an air block can drop on the first neighbour update.
    u,t,v,a=pick(LIGHT)
    def support(k):return SOLID[k]|FENCE[k]|WALL[k]|SLAB[k]|STAIR[k]|(k==sid('chain'))
    hung=bools=np.array([PROP[i]['hanging']=='true'for i in a],bool)
    bottom=A[v,t-1,u]
    below=support(bottom)
    above=support(A[v,t+1,u])
    down=hung&~above&below
    up=~hung&~below&above
    for cond,val in [(up,'true'),(down,'false')]:
        A[v[cond],t[cond],u[cond]]=np.asarray([setprop(k,hanging=val)for k in a[cond]],'u2')
    record('lantern_orientation',(up|down).sum())
    missing=~below&~above
    linked=0
    for X,Y,Z in zip(u[missing],t[missing],v[missing]):
        for j in range(1,6):
            k=A[Z,Y+j,X]
            if k==0:continue
            if support(k):
                A[Z,Y+1:Y+j,X]=sid('chain')
                A[Z,Y,X]=setprop(A[Z,Y,X],hanging='true')
                linked+=1
            break
    record('chain_links',linked)
    record('unchecked_lanterns',missing.sum()-linked)
    return stats
