"""门内所有可动杆件须与同扇主框相接。先验实际转轴厚度，再验平面多边形接触。"""
from ironwork import *
import shapely
def networks(rows,side=0,verbose=True):
    a=[row for row in rows if row[0]==side]
    solids=np.asarray([ship.corner(*row[-3:])for row in a])
    extent=solids[:,:,0]
    mi,ma=extent.min(axis=1),extent.max(axis=1)
    poly=shapely.convex_hull(shapely.multipoints(solids[:,:,1:]))
    edges=shapely.STRtree(poly).query(poly,predicate='intersects').T
    graph=[set()for r in a]
    for i,j in edges:
        if i!=j and min(ma[i],ma[j])-max(mi[i],mi[j])>0:
            graph[i].add(int(j))
    todo=set(range(len(a)));components=[]
    while todo:
        k=min(todo);part={k};todo.remove(k);queue=[k]
        while queue:
            s=queue.pop()
            for j in graph[s]:
                if j in todo:todo.remove(j);part.add(j);queue.append(j)
        components.append(sorted(part))
    components.sort(key=lambda l:-len(l))
    if verbose:
        print('components',list(map(len,components)))
        for subset in components[1:]:
            c=solids[subset]
            lo=c.min(axis=(0,1));hi=c.max(axis=(0,1))
            print(subset[:4],a[subset[0]][1], np.round([23+(lo[2]-.014)/2.359*171,613-(hi[1]-.107)*571/7.786,23+(hi[2]-.014)/2.359*171,613-(lo[1]-.107)*571/7.786],1))
    return components,graph
if __name__=='__main__':
    rows=design()
    for side in [0,1]:
        comps,j=networks(rows,side,side==0)
        print(side,len(comps),len(j),sum(len(k)for k in j)//2)
