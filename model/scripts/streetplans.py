"""卷三图59与铜版二十，保留扫描原图的测线坐标。"""
from volume import *
import pymupdf as fitz
import json,html
from urllib.parse import unquote,urlparse
from PIL import Image
from paintstreet import work
def read(p):return json.loads(p.read_text('utf-8-sig'))
def crop(id,page):
    check()
    href=read(tmp/('edition'+n)/'文献依据/cited.json')[str(id)]['href']
    path=Path(unquote(urlparse(href).path[1:]))
    assert href.startswith('file:///') and path.is_file()
    with fitz.open(path)as doc:
        rid=doc[page-1].get_images()[0][0]
        data=doc.extract_image(rid)['image']
        image=Image.open(io.BytesIO(data)).convert('RGB')
        return image,dict(href=href+'#page='+str(page),file=path.name,dimensions=image.size,picture=hashlib.sha256(data).hexdigest(),xref=rid)
def measure():
    work.mkdir(parents=True,exist_ok=True)
    s=work/'study'
    s.mkdir(exist_ok=True)
    drawing,a=crop(3,108)
    assert drawing.size==(2640,3296)
    # 此处转正后上方为东，左侧为北，量距沿用原始像素。
    box=(1240,775,2578,2195)
    plan=drawing.crop(box).transpose(Image.Transpose.ROTATE_90)
    plan.save(s/'图五十九.png',optimize=True)
    gray=np.asarray(plan.convert('L'))
    assert gray.shape==(1338,1420)
    def take(limit):
        ink=gray<limit
        def center(axis,i,j,a,b):
            q=ink if axis=='y' else ink.T
            scores=q[i:j+1,a:b+1].sum(1)
            valid=np.flatnonzero(scores>=.60*scores.max())+i
            return float(valid.mean())
        u=[];v=[]
        for x in range(426,946):
            yy=np.flatnonzero(ink[219:245,x])+219
            if 0<len(yy)<8:u.append(x);v.append(float(yy.mean()))
        u=np.array(u);v=np.array(v)
        for _ in range(2):
            sel=np.abs(np.polyval(np.polyfit(u,v,1),u)-v)<2
            u,v=u[sel],v[sel]
        A,B=map(float,np.polyfit(u,v,1))
        span=[center('x',419,432,198,225),center('x',948,964,198,225)]
        ext=[center('x',55,74,266,537),center('x',1320,1336,266,537)]
        dx=51.2/(span[1]-span[0]);dz=121.6/(ext[1]-ext[0])
        pair=[]
        for (p,q),nominal,anchor in [((132,213),[218,301,369,438,505,575],[5058,598]),((1177,1261),[233,317,384,453,518,594],[5058,698])]:
            lines=[center('y',j-3,j+3,p+3,q-3) for j in nominal]
            cross=[center('x',j-6,j+6,266,537) for j in (p,q)]
            mid=sum(cross)*.5
            xx=[5075+(A*mid+B-y)*dx for y in lines]
            coord=[(xx[0]+xx[-1])*.5,648+(mid-sum(ext)*.5)*dz]
            assert all(abs(i-j)<1.5 for i,j in zip(coord,anchor))
            pair.append(dict(lines=lines,ends=cross,xz=coord,anchor=anchor,west=xx[-1],east=xx[0],width=xx[0]-xx[-1],depth=(cross[-1]-cross[0])*dz))
        return dict(limit=limit,slope=A,bias=B,samples=len(u),wall=span,outside=ext,dx=dx,dz=dz,houses=pair)
    cases=[take(i)for i in (106,116,126,136,146)]
    assert max(h['dx']for h in cases)-min(h['dx']for h in cases)<.003
    engraved,b=crop(200,23)
    assert engraved.size==(8000,4773)
    for title,r in [('坡上楼',(3080,1760,3580,2100)),('山村',(2960,1590,5060,2460)),('画街全幅',(0,0,*engraved.size))]:
        pic=engraved.crop(r)
        pic.thumbnail((2000,1230))
        pic.save(s/(title+'.webp'),quality=97,method=5)
    proof=dict(plan=a,copper=b,crop=box,thresholds=cases)
    (work/'图五十九量距.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),'utf8')
    print('PASS Two Rows',[(v['samples'],[np.round(j['xz'],3).tolist() for j in v['houses']]) for v in cases])
if __name__=='__main__':measure()
