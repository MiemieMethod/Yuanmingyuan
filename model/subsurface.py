"""核实各分区低于基准地面且要求留空的方块。水面与地井用途分开检查。"""
from pathlib import Path
import numpy as np,cv2,sys,json,os,collections
from stage import W,L,CACHE,ROOT,ZONES,arrays
from blockstates import NAME,PROP,AIR,PASS,STAND,STAIR,WATER,sid
from compose import check,jsonout,LOW,region_box
from walk import read_grid
CAVE=sid("cave_air")
def survey():
    A=read_grid()
    rows=[];steps=[]
    from qinan205 import layout, HALF
    proposed={p for p,change in layout().items() if change==('air',HALF)}
    assert proposed=={(x,66+j,1814+2*j)for j in range(3)for x in (2825,2828,2831)}
    # 广育宫北阶为落水露阶。复核九块后补半踏及头顶实空，按新踏面验净空。
    for u,h,v in sorted(proposed):
        assert int(A[v,h-LOW,u])==sid(HALF)and NAME[A[v,h-1-LOW,u]]=='smooth_stone'
        assert all(A[v,y-LOW,u] in (AIR,CAVE)for y in range(h+1,h+4))
        steps.append(dict(x=u,y=h,z=v,top=h+.5,block=HALF,clearTo=h+4))
    from walkshape import Walkable
    w=Walkable(A[1808:1826,60-LOW:85-LOW,2820:2837],2820,1808,60)
    lanes=[]
    for u in (2825,2828,2831):
        path=[(u,66+j*.5,1813+j)for j in range(7)]
        assert w.line(path)==path and w.line(path[::-1])==path[::-1]
        lanes.append(path)
    # 南横沟新短跨把既有预留空层的最高一格改为石铺面。沟口仍有两格净高。
    import gong226
    decks={};banks=[]
    for _,title,c,z0 in gong226.CASES[:2]:
        part=[]
        for u in range(c-3,c+4):
            for v in range(z0-2,z0+3):
                st=sid('polished_andesite' if abs(u-c)==3 else 'smooth_stone' if abs(u-c)%2==0 else 'andesite')
                if st!=int(A[v,68-LOW,u]):raise ValueError((u,v,st,int(A[v,68-LOW,u])))
                assert int(A[v,65-LOW,u])==WATER and all(A[v,j-LOW,u]==AIR for j in (66,67,69,70))
                decks[u,68,v]=st
                part.append((u,68,v,NAME[st]))
            path=[(u,69,v) for v in range(z0-3,z0+4)]
            w=Walkable(A[z0-5:z0+6,60-LOW:85-LOW,c-5:c+6],c-5,z0-5,60)
            assert w.line(path)==path and w.line(path[::-1])==path[::-1]
        banks.append(dict(name=title,deck=part,water=65,clear=[66,67],paths=7))
    assert len(decks)==70
    for area in ('enclosure',*ZONES):
        check()
        x,y,z,k=arrays(area)
        s=((k==AIR)|(k==CAVE))&(y<=68)
        if area=='palace':
            near=s&(z>=2849)&(z<=2853)&(y==68)
            ii=[i for i in np.flatnonzero(near)if (int(x[i]),68,int(z[i]))in decks]
            assert len(ii)==70 and all(int(k[i])==AIR for i in ii)
            s[ii]=False
        if area=='fuhai':
            near=s&(x>=2825)&(x<=2831)&(z>=1814)&(z<=1818)
            ii=[i for i in np.flatnonzero(near)if (int(x[i]),int(y[i]),int(z[i]))in proposed]
            assert len(ii)==len(steps)and all(int(k[i])==AIR for i in ii)
            s[ii]=False
        x,y,z,k=[it[s] for it in (x,y,z,k)]
        if not len(x):continue
        mid=A[z,y-LOW,x]
        pix=np.zeros((L,W),'u1');pix[z,x]=1
        count,b=cv2.connectedComponents(cv2.dilate(pix,np.ones((3,3),'u1')),connectivity=8)
        sel=b[z,x]
        for i in range(1,count):
            t=sel==i
            u=x[t];v=z[t];y0=y[t];source=k[t];g=mid[t]
            if not len(u):continue
            material=collections.Counter(NAME[h]for h in g)
            lo=[int(h.min())for h in (u,y0,v)]
            hi=[int(h.max())for h in (u,y0,v)]
            air=int(((g==AIR)|(g==CAVE)).sum())
            rows.append(dict(area=area,lo=lo,hi=hi,count=len(u),cave=int((source==CAVE).sum()),air=air,actual=dict(material.most_common()),y=dict(sorted(collections.Counter(int(h)for h in y0).items()))))
        print(area,len(x),'cave',int((k==CAVE).sum()),'groups',count-1,'match',int(((mid==AIR)|(mid==CAVE)).sum()),flush=True)
    outf=Path("tmp")/("audit"+CACHE.name.removeprefix("stage"))
    outf.mkdir(exist_ok=True)
    rows.sort(key=lambda v:-v['count'])
    jsonout(outf/'宫门两翼南横沟复读.json',banks)
    jsonout(outf/'subsurface.json',rows)
    jsonout(outf/'广育宫北阶净空.json',dict(steps=steps,walks=lanes,stillAir=sum(q['air']for q in rows),note='广育宫水阶补足九块半踏，另验实底、双向通行和阶上三格净空。'))
    print('广育宫补踏',len(steps),'净空',sum(q['air']for q in rows),'桥面',len(decks),'原始检查总格',len(decks)+len(steps)+sum(q['count']for q in rows))
    assert all(t['count']==t['air'] for t in rows),[t for t in rows if t['count']!=t['air']]
    return rows
if __name__=='__main__':survey()
