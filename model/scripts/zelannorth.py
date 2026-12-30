"""将样076-3两次揭示、回读 Anvil 的踏面与校验坐标写为离线图。"""
from baroqueref import *
from scipy.signal import find_peaks
import numpy as np,base64,sys
audit=work.parent
folder=ROOT/'tmp'/('guide'+CACHE.name[5:])
evidence=ROOT/'data/returns58'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def rc(x):return round(float(x),4)
def image_record(book,t):
    i=t['source'];page=t['page'];ref=t['xref']
    with pymupdf.open(SRC/book['档案'])as doc:
        assert any(row[0]==ref for row in doc[page-1].get_images())
        raw=doc.extract_image(ref)['image']
    assert sha(raw)==t['digest']
    img=Image.open(io.BytesIO(raw))
    assert list(img.size)==t['size']
    left,top,right,bottom=t['box'];mat=np.asarray(img.convert('L'))
    ys,ye=t['scan']
    profiles=(mat[ys:ye,left:right]<114).mean(axis=0)
    xs=find_peaks(profiles,distance=8,height=.48)[0]+left
    assert len(xs)==35 and xs[18]-xs[17]>=200,xs
    cols=[xs[:18][::-1],xs[18:]]
    k=abs(t['x'][1]-t['x'][0])/38
    mid=sum(t['x'])/2
    # 图上可见原稿微斜。相同规则拾取北边墨线，阈值与横向间距不随页码而变。
    a=[]
    for u in range(-8,9):
        i=round(u*k+mid);q=(mat[top:ys-29,i-1:i+2]<115).sum(axis=1)
        z=int(np.argmax(q>=2))+top;assert z>top and z<ys-45,(u,i,z)
        a.append([i,z])
    b=io.BytesIO()
    img.crop(tuple(t['box'])).save(b,'WEBP',lossless=True,method=4)
    photo='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
    stats=dict(**t,line=[q.tolist()for q in cols],arc=a,mid=mid,scale=k,shade=sha(b.getvalue()),
        runs=[rc(abs(int(d[0])-int(d[-1]))/k)for d in cols],
        depth=rc((t['bounds'][2]-t['bounds'][1])/k),bow=rc((a[8][1]-(a[0][1]+a[-1][1])/2)/k))
    return stats,photo
def main():
    check();folder.mkdir(exist_ok=True)
    src=read(evidence/'reads.json');assert len(src)==2
    table=list(csv.DictReader((ROOT/'atlas/卷册校验.csv').open(encoding='utf-8-sig')))
    sheets,plates=map(list,zip(*(image_record(table[3],q)for q in src)))
    assert all(v['source']==3 for v in sheets)
    actual=read(audit/'zelan.json')
    names=['西','东']
    lines=[['原书','文件页序','方向','从上向下次序','原图左界','原图右界','原图分格折格','踏面内端X','踏面外端X','面高Y','游戏图中起线','游戏图中止线','中心横差折格','踏面方块','所属方块X']]
    plans=[]
    for k,title in enumerate(names):
        st=actual['north'][title]
        assert st['bands']==17-k and len(st['traces'])==5
        sign=2*k-1;steps=[]
        for i,col in enumerate(st['traces'][1]):
            assert col['x']==4212+sign*(5+i) and col['z']==728
            assert all(all(t[i][p]==col[p]for p in ['y','block','props','x'])for t in st['traces'])
            split=col['block'].endswith('_stairs')
            assert split==(i in st['split'])
            for half in range(1+int(split)):
                edge=4.5+i+.5*half;end=edge+(.5 if split else 1)
                steps.append(dict(start=edge,stop=end,x=col['x'],h=col['y']-.5*half,mat=col['block'],part=half if split else None))
        assert len(steps)==17-k
        assert all(a['h']-b['h']in(0,.5)and a['stop']==b['start']for a,b in zip(steps,steps[1:]))
        assert steps[0]['h']==74 and steps[-1]['h']==69
        plans.append(steps)
        for t in sheets:
            for j,s in enumerate(steps):
                x,y=t['line'][k][j:j+2]
                low,high=s['start']*sign,s['stop']*sign
                px,py=[t['mid']+v*t['scale']for v in [low,high]]
                diff=(px+py-x-y)/(2*t['scale'])
                lines.append([3,t['page'],title,j+1,min(x,y),max(x,y),rc(abs(x-y)/t['scale']),4212+low,4212+high,s['h'],rc(px),rc(py),rc(diff),s['mat'],s['x']])
    assert len(lines)==67
    import zelangrade
    fit=zelangrade.report(sheets,audit)
    for steps,r in zip(plans,fit['records']):
        assert tuple(i for i,b in enumerate(s for s in steps if s['part']!=1)if b['part']==0)==r['best']
        assert [t['h']for t in steps if t['part']!=1]==[74-d/2 for d in r['levels']]
        assert r['new'][2][2] < .472 and r['new'][2][0]<r['original'][2][0]
    report=dict(fitting=fit,sources=sheets,anvil=actual['sha256'],north=actual['north'],arc=actual['arc'],plans=plans,edition=int(CACHE.name[5:])-10,measurements=len(lines)-1)
    with (audit/'北台读线.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(lines)
    report['csv']=sha((audit/'北台读线.csv').read_bytes())
    (audit/'北台换算.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
    print('samples',[(s['runs'],s['depth'],s['bow'])for s in sheets],flush=True)
    if 'measure' in sys.argv:return
    template=(ROOT/'web/zelannorth.html').read_text('utf8')
    doc=json.dumps(dict(**report,plates=plates),ensure_ascii=False,separators=(',',':'))
    assert template.count('/*PLATE*/')==1 and '</script'not in doc
    (folder/'北台读线.csv').write_bytes((audit/'北台读线.csv').read_bytes())
    (folder/'北阶分格比较.csv').write_bytes((audit/'北阶分格比较.csv').read_bytes())
    page=folder/'泽兰堂北台.html'
    page.write_text(template.replace('/*PLATE*/',doc),'utf8',newline='\n')
    print('PASS NorthApron',len(lines)-1,sha(page.read_bytes()),report['csv'])
if __name__=='__main__':main()
