"""把卷草正面每一段的中点直接匹配到存档读回的展示实体。"""
import csv,hashlib,json,math
from pathlib import Path
import numpy as np
def at(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check_ribbons(source,dest,plots,centers,side,group,material,raw):
    spec=at(source/'ribbon.json')
    old=at(source/'anchors48.json')
    dx,dy=spec['offset'];assert [dx,dy]==[170,807]
    assert len(spec['lines'])==14 and sum(len(c)for label,c in spec['lines'])==124
    assert len(spec['nodes'])==len(spec['leaves'])==8
    tours=[];seen=set();out=[];total=[]
    for k in (0,1):
        v=plots[k];a=old[k]
        assert all(v[t]==a[t]for t in ('frame','rect','side','scale','focus','offset','angle','pitch'))
        assert sha(source/f'overlay48-{k}.webp')==a['sha']
        anchor=v['points'][26];before=a['points'][26]
        assert anchor['source']==before['source']
        # 中结在铜版上是一块有面积的斑纹，表中的中心读点与造型节点各自保留。
        sign=1-2*k
        A,H=map(math.radians,(v['angle'],v['pitch']))
        ca,sa,ch,sh=math.cos(A),math.sin(A),math.cos(H),math.sin(H)
        x0,y0=v['offset'];scale=v['scale'];f=np.asarray(v['focus'])
        def local(p):
            x,y=p[2*k:2*k+2]
            return [x+dx,y+dy]
        def adapt(p,j):
            u,y=local(p);z=1.712
            x=((u-x0)/scale+sa*z)/ca
            h=((y0-y)/scale+sh*(sa*x+ca*z))/ch
            r=x*sign-1
            if r>1.68:r=1.68+.739*(r-1.68)
            if h>1.68:h=1.68+.69*(h-1.68)
            return np.array([(r+1)*sign,h,1.711+.002*(j%4)])+f
        def projection(p):
            x,y,z=p-f
            return [round(x0+scale*(ca*x-sa*z),3),round(y0-scale*(ch*y-sh*(sa*x+ca*z)),3)]
        rows=[]
        for j,(label,path)in enumerate(spec['lines']):
            indices=np.flatnonzero((side==k)&(group==2)&(material==(0 if j%3 else 1)))
            lines=[];model=[];src=[];ids=[]
            for t,(p,q)in enumerate(zip(path,path[1:])):
                predicted=(adapt(p,j)+adapt(q,j))*.5
                dist=np.linalg.norm(centers[indices]-predicted,axis=1)
                n=int(indices[dist.argmin()]);gap=float(dist.min())
                assert gap<.000006 and n not in seen,(k,j,t,n,predicted,centers[n],gap)
                seen.add(n);ids.append(n);total.append(gap)
                midpoint=np.mean([local(p),local(q)],axis=0)
                u,s=projection(centers[n])
                rc=math.hypot(u-midpoint[0],s-midpoint[1])
                src.append(local(p));model.append([u,s]);lines.append(rc)
                out.append(['东西'[k]+'塔',j+1,label,t+1,n,200,19,midpoint[0]+v['rect'][0],midpoint[1]+v['rect'][1],*midpoint,u,s,round(rc,4),round(gap,9)])
            src.append(local(path[-1]))
            rows.append(dict(label=label,source=src,project=model,entities=ids,mean=round(float(np.mean(lines)),3),high=round(max(lines),3)))
        tours.append(dict(key=k,prev=before,anchor=anchor,nodes=[local(p)for p in spec['nodes']],lines=rows,
                          center=local(spec['nodes'][3]),old=a['sha'],now=v['sha']))
    assert len(seen)==220
    csvfile=dest/'花带逐段定位.csv'
    with csvfile.open('w',encoding='utf-8-sig',newline='')as file:
        table=csv.writer(file);table.writerow(['方位','线序','线名','段序','展示实体序号（从零计）','资料号','文件页','原图X','原图Y','局部X','局部Y','回读投影X','回读投影Y','线段中心与原图距离（像素）','实体中心与设计中心距离（格）'])
        table.writerows(out)
    record=dict(tours=tours,raw=raw,segments=len(seen),delta=max(total),csv=sha(csvfile))
    (dest/'花带对读.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf8')
    print('PASS Ribbon',len(seen),max(total),[(x['prev']['offset'],x['anchor']['offset'])for x in tours],flush=True)
    return record
