"""样1081外轮廓配准，取水路中线的最近距离。供观图，非实测复原。"""
from lanplate import ROOT,work,save,check,sha
import numpy as np,json
from shapely import LineString,Point,box
from shapely.ops import unary_union
from PIL import Image,ImageDraw
def fit():
    check();meta=json.loads((ROOT/'data/lan48/stream.json').read_text('utf8'))
    a=json.loads((work/'anim.json').read_text('utf8'))
    q=np.array(meta['trace'],float)
    e=np.array(meta['edges'],float)
    u,v,w,h=e[[6,7],0].mean(),e[[0,1],1].mean(),e[[2,3],0].mean(),e[[4,5],1].mean()
    center=np.array([(u+w)*.5,(v+h)*.5])
    scale=np.array([(w-u)/16,(h-v)/16])
    org=np.array(meta['center'])
    convert=lambda p:(p-center)/scale+org
    pix=lambda p:(p-org)*scale+center
    rows=np.array(a['rows'])
    pos=rows[:,[2,4]]
    path=LineString(pos)
    poly=unary_union([box(x,z,x+1,z+1)for x,z in a['wet']])
    dist=[];error=[];stations=[]
    for point in convert(q):
        pt=Point(point);s=path.project(pt);near=path.interpolate(s)
        dist.append(pt.distance(near));error.append(pt.distance(poly));stations.append(s)
    d=np.array(dist);o=np.array(error)
    assert len(q)==46 and min(np.diff(stations))>0
    idx=np.argmax(d)
    print('PASS path alignment',len(q),center,scale,'p50,mean,max',np.median(d),d.mean(),d.max(),'at',idx,'outside',np.sum(o>1e-4),o.max())
    print('most',[(int(j),q[j].astype(int).tolist(),round(d[j],3),round(o[j],3))for j in np.argsort(-d)[:6]])
    ob=dict(meta=meta,center=center.tolist(),scale=scale.tolist(),model=pix(pos).round(3).tolist(),bank=pix(np.array(poly.exterior.coords)).round(3).tolist(),distances=d.round(6).tolist(),shore=o.round(6).tolist(),along=np.round(stations,6).tolist(),maximum=int(idx),outside=int(np.sum(o>1.e-4)),mean=float(d.mean()),median=float(np.median(d)))
    save(work/'register-section.json',ob)
    paper=work/'detail.webp'
    if paper.exists():
        img=Image.open(paper).convert('RGBA')
        mark=Image.new('RGBA',img.size)
        pen=ImageDraw.Draw(mark)
        pen.polygon([tuple(t)for t in ob['bank']],fill=(28,176,169,90))
        pen.line([tuple(t)for t in ob['model']],fill=(110,255,250,255),width=6,joint='curve')
        for x,y in q:pen.ellipse((x-6,y-6,x+6,y+6),fill=(252,213,108,255))
        Image.alpha_composite(img,mark).convert('RGB').crop((135,207,857,928)).save(work/'alignment.webp',quality=97)
if __name__=='__main__':fit()
