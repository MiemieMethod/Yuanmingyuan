"""回读交付包的浮点石件，验七段搭接并给出正投影累计外轮廓。"""
from moonstone import *
import shapely as sh
from zipfile import ZipFile
import moonsave
from pathlib import Path
def read(f):return json.loads(f.read_text('utf8'))
def round5(x):return round(float(x),5)
def inspect(n,chips,records,shape):
    rows=[];groups=[]
    for i,(k,g,m,*_)in enumerate(shape['rows']):
        if k!=n:continue
        e=records[uid(i)];t=e['transformation']
        p=np.asarray(t['translation'],float);s=np.asarray(t['scale'],float);q=np.asarray(t['left_rotation'],float)
        assert list(e['Pos'])==origins[n] and q[0]==q[2]==0 and all(s>0)
        assert list(t['right_rotation'])==[0,0,0,1]
        rows.append(ship.corner(p,s,q));groups.append(g)
    solid=np.stack(rows);gr=np.array(groups)
    assert len(rows)==354
    low=solid[:,:,1].min(axis=1);high=solid[:,:,1].max(axis=1)
    hull=sh.convex_hull(sh.multipoints(solid[:,:,[0,2]]))
    a,b=sh.STRtree(hull).query(hull,predicate='intersects')
    dh=np.minimum(high[a],high[b])-np.maximum(low[a],low[b])
    pick=(a<b)&(dh>1e-6)
    a,b,dh=a[pick],b[pick],dh[pick]
    areas=sh.area(sh.intersection(hull[a],hull[b]))
    # 单纯点接触或棱接触不计。只收交叠体积大于阈值的石条。
    keep=areas*dh>1e-9
    a,b,dh,areas=a[keep],b[keep],dh[keep],areas[keep]
    assert max(abs(gr[a]-gr[b]))==1
    edges=[set()for _ in solid]
    for i,j in zip(a,b):edges[i].add(int(j));edges[j].add(int(i))
    def reach(starter,sub):
        opened=list(starter);done=set(opened)
        while opened:
            i=opened.pop()
            for j in edges[i]:
                if j not in done and j in sub:done.add(j);opened.append(j)
        return done
    base={int(i)for i in np.where(low<0.)[0]if sh.area(sh.intersection(hull[i],sh.box(-.5,-.5,.5,.5)))>1e-3}
    assert base
    rest=set(range(len(rows)))-reach(base,set(range(len(rows))))
    if rest:print('isolated',n,len(rest),[(i,groups[i],low[i],high[i])for i in list(rest)[:8]])
    assert not rest
    layers=[];links=[]
    projected=np.max(abs(solid[:,:,0]),axis=1)*2
    extent=np.max(np.linalg.norm(solid[:,:,[0,2]],axis=2),axis=1)*2
    for i,title in enumerate(tags):
        take=gr==i
        subset=set(map(int,np.where(take)[0]))
        assert reach([min(subset)],subset)==subset
        lo=max(0.,low[take].min());hi=high[take].max();w=projected[take].max()
        L,U,D=shape['source']['normal'][i]
        artistic=[d[i]for d in shape['source']['points']]
        # 三个塔影中的墨线可见外幅，投影取正面沿 X 的跨度，数值不是遗物实测。
        widths=[round5((r-l)/h*total)for(l,r,bottom,top),h in zip(artistic,shape['source']['heights'])]
        layers.append(dict(label=title,parts=len(subset),low=round5(lo),high=round5(hi),span=round5(w),diameter=round5(extent[take].max()),nominal=round5(D*total/153),painted=widths,delta=round5(w-D*total/153)))
        if i>0:
            pair=(gr[a]==i-1)&(gr[b]==i)
            assert np.any(pair),(i,title)
            links.append(dict(pair=[tags[i-1],tags[i]],positiveVolumePairs=int(pair.sum()),maxDepth=round5(np.max(dh[pair])),maxArea=round5(np.max(areas[pair]))))
    # 正投影阶梯线精确取自每一对相邻高程事件间的最外点。
    order=sorted(set([0.,total,*[float(h)for h in np.r_[high,low]if h>0 and h<total]]))
    half=[]
    for x,y in zip(order,order[1:]):
        cut=(x+y)/2;sl=(low<cut)&(high>cut)
        assert any(sl)or total-x<1e-6
        if not any(sl):continue
        w=round5(projected[sl].max()/2)
        if half and half[-1][2]==w:half[-1][1]=round5(y)
        else:half.append([round5(x),round5(y),w])
    assert layers[-1]['high']==total and len(links)==6
    report=dict(parts=len(rows),corners=len(rows)*8,baseParts=len(base),connected=354-len(rest),numberOfPairs=len(a),
        layers=layers,connections=links,overallHeight=round5(max(high)),outline=half)
    if not n:chips['shape']=report
    else:assert chips['shape']==report
    print('PASS support',n,len(rows),len(a),len(half),[r['positiveVolumePairs']for r in links])
def prove(src,tag):
    check()
    report=read(work/'zip.json')
    g=read(model)
    assert report==read(work/'world.json')and g==repeat()
    records={};out={'origins':origins,'names':name,'validation':'交付的 Java 存档中，读取每座塔的平移、缩放和水平旋转。两件须有三维正体积相叠，最低一层须穿过水面并与中心底脚水平相交。'}
    with ZipFile(src,'r')as archive:
        for z in (0,1):
            check()
            path=moonsave.vol(z);raw=archive.read(tag+'/entities/'+path)
            assert hashlib.sha256(raw).hexdigest()==report['regions'][path]['digest']
            _,items=moonsave.read(raw,z);records.update(items)
    assert len(records)==1062
    for n in range(3):inspect(n,out,records,g)
    (work/'塔身搭接.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
    print('PASS Three stone bodies',len(records),len(records)*8)
if __name__=='__main__':prove(*sys.argv[1:])
