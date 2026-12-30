"""复测北垣下的脚路、水关、三处外河桥与清音阁两座看楼的视线，读取已合成格网。"""
from pathlib import Path
import math,json,os
import numpy as np
from compose import region_box,LOW,CACHE,check,jsonout
import blockstates as bs
from backstage import walk_leg
from stage import ROOT

def grid(x,z,a,c):
    data=region_box(x,z,a,c)
    def get(X,Y,Z):
        if not x<=X<a or not z<=Z<c:raise ValueError((X,Y,Z))
        return data[Z-z,Y-LOW,X-x]
    return get

def check_tracks():
    g=grid(2220,78,3016,343)
    result=[]
    for p in json.loads((ROOT/'notes/北墙下的行路.json').read_text('utf8')):
        check()
        pts=[tuple(c) for c in p['points']]
        lengths=[];both=[]
        for a in (pts,pts[::-1]):
            seg=[walk_leg(g,u,v,4) for u,v in zip(a,a[1:])]
            assert all(seg),(p['name'],[(u,v)for u,v,line in zip(a,a[1:],seg) if not line])
            lengths.append([len(x)-1 for x in seg])
            both.append([a[0]]+[q for t in seg for q in t[1:]])
        assert lengths[0]==lengths[1][::-1]
        result.append(dict(p,steps=sum(lengths[0]),byLeg=lengths[0],paths=both))
    print('北墙下',len(result),'条',sum(len(r['byLeg'])for r in result),'段',sum(r['steps']for r in result),'单向格步')
    return result

def river():
    crossed=[]
    for x,z,u,v in [(8,590,16,602),(8,2504,16,2516),(1968,38,1984,58)]:
        g=grid(x,z,u+1,v+1)
        ends=[(i,j) for i in range(x,u+1) for j in range(z,v+1)
              if (j in (z,v) if x==8 else i in (x,u) and (j<47 or j>49))]
        assert all(g(i,65,j)==bs.WATER for i,j in ends),ends
        crossed.append(dict(box=[x,z,u,v],ends=ends))
    assert sum(len(s['ends']) for s in crossed)==72
    g=grid(2244,395,2300,472)
    from village_gate import _line
    approach=((405,2282),(410,2278),(414,2276),(418,2274),(421,2273),
              (422,2272),(437,2272),(440,2271),(446,2268),(454,2264))
    for z in range(405,455):
        x=_line(approach,z)
        for i in range(x-2,x+3):
            assert g(i,65,z)==bs.WATER and all(g(i,y,z)==bs.AIR for y in range(66,69)),(x,z)
    def height(x,z):
        assert g(x,65,z)==bs.WATER
        return next(y-66 for y in range(66,90) if g(x,y,z)!=bs.AIR)
    arch=[[height(x,z)for x in range(2268,2277)] for z in range(427,430)]
    assert min(map(min,arch))>=8,arch
    print('外河桥头',72,'东南水关',arch[1])
    return dict(outer=crossed,villageArch=arch,centreline=approach)

def theatre():
    g=grid(1887,1305,1980,1356)
    # 每面三处。下口过梁底高度 Y68.75，墙内外上下两层空气在孔内相连。
    # 外侧 Y69.25 高的水平开口可通大院。无须在外部另凿坑或透井。
    vents=[]
    for side,d in ((1915,1),(1950,-1)):
        for start,end in ((1321,1323),(1332,1335),(1343,1345)):
            for z in range(start,end+1):
                for col in range(4):
                    k=g(side+col*d,68,z)
                    assert bs.SLAB[k] and bs.PROP[k]['type']=='bottom',(side,col,z,bs.NAME[k])
                assert bs.PASS[g(side+d*4,68,z)],(side,z)
            for z in range(start+1,end):
                assert all(bs.PASS[g(side+col*d,69,z)]for col in range(-1,4)),(side,z)
            vents.append(dict(x=side,z=[start,end],insideY=68.75,outerY=69.25))
    print('气眼',len(vents),'处，外口半砖',sum(v['z'][1]-v['z'][0]+1 for v in vents),'格')
    # 将上、下半砖分开；透明玻璃透光。按每格十点采样，以整格保守估计其他构件。
    # 结果是视线比较，不是开间定尺。演员取台面上 1.55 格，仅采样前台。
    traces=[]
    targets=np.array([[i+.5,72.55,z+.5]for z in range(1321,1338)for i in range(1920,1946)])
    assert len(targets)==442
    from compose import region_box as box
    board=box(1887,1305,1980,1356)
    glass=bs.mask(lambda n:'glass' in n)
    bottom=bs.mask(lambda n:False)
    top=bottom.copy()
    for i in np.flatnonzero(bs.SLAB):
        bottom[i]=bs.PROP[i]['type']=='bottom'
        top[i]=bs.PROP[i]['type']=='top'
    for x in [1894,1970]:
        for z in range(1314,1351,4):
            check()
            origin=np.array([x+.5,71.6,z+.5])
            rays=targets-origin
            steps=np.ceil(np.linalg.norm(rays,axis=1)*10).astype(int)
            j=np.arange(1,steps.max())
            t=np.minimum(j[None,:]/steps[:,None],1)
            X,Y,Z=(origin[:,None,None]+rays.T[:,:,None]*t).reshape(3,len(targets),-1)
            ix,iy,iz=X.astype(int),Y.astype(int),Z.astype(int)
            s=board[iz-1305,iy-LOW,ix-1887]
            empty=bs.PASS[s]|glass[s]|(bottom[s]&((Y-iy)>.5))|(top[s]&((Y-iy)<.5))|(t==1)
            visible=empty.all(axis=1)
            traces.append(dict(x=x,z=z,visible=int(visible.sum()),rows=[int(v)for v in visible.reshape(17,26).sum(axis=1)]))
    print('清音阁两侧各十席，样点 442',[(q['x'],q['z'],q['visible'])for q in traces if q['visible']>=370])
    return dict(vents=vents,stage=[1920,1321,1945,1337],targets=len(targets),actorHeight=72.55,audienceHeight=71.6,results=traces)

if __name__=='__main__':
    check()
    data=dict(routes=check_tracks(),crossings=river(),theatre=theatre())
    out=CACHE.with_name(CACHE.name.replace('stage','audit'))
    jsonout(out/'northwalk.json',data)
