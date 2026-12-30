"""将两条环路的每一步和 Java 实际存档逐格对齐。"""
from lineextract65 import *
from zipfile import ZipFile
from io import BytesIO
Z=tmp/'trial75/check'
game=root/'output/第六十五轮六处接岸与湖上行舟/圆明三园·Java 1.20.1.zip'
proof=read(Z/'circuit.json')
report=read(sub/'岸线图层.json')
doc=read(a/'linepack-land.json')
west=next(t for t in doc['lines']if t['number']==1365)
assert proof['launches']==76 and proof['steps']==35800
assert doc['zip'][1]==report['stamp']==links['archives'][1]=='b9c5330cd3f18d198b51fd747bd1b89a7988372be62314fc5a3be0e377c61e59'
def digest(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def check():
    checkSRC(cur)
    assert sha(game)==report['stamp']
    verified={};checks={};locked=0;unique=set()
    routes=read(a/'walk-all.json')
    with ZipFile(game)as archive:
        path='Yuanmingyuan_1860_v65/datapacks/three_gardens/data/ymy/functions/circuit/'
        fx=lambda s:archive.read(path+s+'.mcfunction').decode('utf8')
        for nm,tag in (('grand','long'),('near','short')):
            guide=read(Z/(tag+'.json'))
            pts=guide['points'];n=len(pts)-1
            assert pts[0]==pts[-1]and len(set(map(tuple,pts)))==n
            unique.update(map(tuple,pts))
            assert pts[1336:2505]==[t[:3]for t in west['pts']]
            assert pts[1760]==[3395,69,831]
            for seg in guide['legs']:
                route=routes[seg['route']-1]
                i,j=seg['begin'],seg['end']
                assert route['no']==seg['route']and not any(route['jumps'])
                assert pts[seg['fromStep']:seg['toStep']+1]==route['paths'][0][min(i,j):max(i,j)+1][::1 if j>i else -1]
            stepper=Sweep(cur)
            for b,arr in (('',pts),('_back',pts[::-1])):
                key=nm+b;v=proof['routes'][key]
                assert digest(arr)==v['path']and n==v['pace']
                for run in (arr[:n//2+1],arr[n//2:]):
                    assert not w.verify(stepper,list(map(tuple,run)),v['routeID'])
                for i,title in v['marks']:
                    tn=key+'/at/'+str(i);fr=key+'/from/'+str(i)
                    assert tn in fx(key)and fr in fx(tn)
                    a1=fx(fr)
                    assert title in a1 and a1.startswith('tp @s ')
                    x,y,z=map(float,a1.splitlines()[0].split()[2:5])
                    assert [x-.5,y,z-.5]==arr[i]
                    locked+=1
            detail=[];minheight=999;water=0;rise=0
            for i,(x,y,z)in enumerate(pts):
                if not i%160:c.check()
                top=next(m for v,m in stepper.at(x,z)if abs(y-v)<1e-6)
                cap=None if top>=9999 else round(top-y,4)
                if cap is not None:minheight=min(minheight,cap)
                g=math.ceil(y)-1
                base=mat(cur,x,g,z)
                iswater=int(np.any(stack(cur,x,z)[60-c.LOW:g-c.LOW]==sid('water')))
                water+=iswater
                inc=0;parts=0
                if i:
                    X,Y,V=pts[i-1]
                    assert abs(X-x)+abs(V-z)==1
                    steps=stepper.track(min(X,x),min(V,z),int(V!=z))
                    if X>x or V>z:steps=steps[::-1]
                    for col in steps:
                        delta,end,ceil=min(((v-Y,v,m)for v,m in col if abs(v-Y)<=ws.UP),key=lambda t:abs(t[0]))
                        if abs(delta)>ws.EPS:parts+=1;inc=max(inc,abs(delta))
                        Y=end
                    assert abs(y-Y)<1e-6
                if 1336<=i<=2504:
                    wp=west['pts'][i-1336]
                    assert (cap,iswater)==(wp[3],wp[5])
                    if i>1336:assert [round(inc,4),parts]==wp[6:8]
                rise=max(rise,inc)
                detail.append([*pts[i],cap,iswater,round(inc,4),base])
            assert minheight>=1.8 and rise<=ws.UP
            verified[nm]=dict(trail=detail,legs=guide['legs'])
            checks[nm]=dict(n=n,min=minheight,rise=rise,wet=water,sections=len(guide['legs']),sha=digest(pts))
            print(nm,checks[nm],flush=True)
    assert locked==proof['launches']
    book=dict(zip=report['stamp'],routes=proof['routes'],checks=checks,unique=len(unique),launches=locked,functions=proof['functions'],steps=proof['steps'])
    target=a/'环路脚位65.json'
    write(target,dict(**book,journeys=verified))
    write(sub/'长春园环路核验.json',dict(**book,walksha=sha(target)))
    print('PASS',locked,book['unique'],book['steps'],sha(target))
def main():
    if 'map'not in sys.argv:check()
    if 'steps'in sys.argv:return
    render()

def render():
    data=read(a/'环路脚位65.json')
    assert read(sub/'长春园环路核验.json')['walksha']==sha(a/'环路脚位65.json')
    assert data['zip']==report['stamp']
    # 闸下从西水面贯到东水面，不把闸孔中间的石垛误认作断水。
    rows=[];wet=[]
    for z in range(840,865):
        cells=[mat(cur,x,65,z)for x in range(3390,3413)]
        if all(k=='water'for k in cells):wet.append(z)
        rows.append([z,''.join('水' if item=='water'else '实'for item in cells)])
    spans=[]
    for z in wet:
        if not spans or spans[-1][-1]+1!=z:spans.append([z,z])
        else:spans[-1][1]=z
    assert spans==[[841,843],[845,847],[849,855],[857,859],[861,863]]
    gate=dict(X=[3390,3412],Y=65,Z=spans,rows=rows,columns=len(wet)*23)
    write(sub/'西洋楼五孔闸过水复核.json',dict(zip=report['stamp'],**gate))
    data['gate']=gate
    def photo(p):return 'data:image/webp;base64,'+base64.b64encode(p).decode('ascii')
    images=[];box=(3000,0,5500,2780)
    for m in report['maps']:
        file=sub/m['file'];assert sha(file)==m['sha']
        with Image.open(file)as f:
            assert f.size==(wid,h)
            stream=BytesIO();f.crop(box).save(stream,'WEBP',lossless=True,method=3)
            images.append(photo(stream.getvalue()))
    floats=[]
    q=read(sub/'机位65.json')
    faces={t['key']:t for t in read(sub/'图证位置.json')['lenses']}
    for i,k in [(0,'q-wall'),(528,'q-portal'),(1336,'red-gate'),(1712,'q-joint1'),(1738,'q-joint2'),(1760,'q-westG'),(1779,'red-split'),(1863,'red-both'),(2380,'red-maze'),(2504,'q-mazeN1'),(4741,'east'),(4980,'red-fork'),(6592,'g1785'),(6756,'g1786'),(7631,'q-bridgeE'),(7706,'q-bridge62'),(9079,'q-thirteen0'),(9603,'q-jing0'),(7140,'q-bar1')]:
        p=sub/('帧/'+k+'-75.webp')
        if k=='east':
            p=tmp/'field75/旧线/east-75.webp'
            q[k]=read(tmp/'field75/旧线/机位65.json')[k]
            faces[k]=next(v for v in read(sub/'旧线位置.json')['lenses']if v['key']==k)
        assert sha(p)==q[k]['sha256']and q[k]['zip']==report['stamp']
        with Image.open(p)as im:
            im.thumbnail((864,486),Image.Resampling.LANCZOS);b=BytesIO();im.save(b,'WEBP',quality=91)
        floats.append([i,k,faces[k]['title'],photo(b.getvalue())])
    data.update(maps=images,bounds=box,views=floats)
    tmpl=(root/'web/loopfolio65.html').read_text('utf8')
    assert tmpl.count('__LOOPS__')==1
    txt=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    p=sub/'长春园环路与五孔闸.html'
    c.check();p.write_text(tmpl.replace('__LOOPS__',txt),'utf8',newline='\n')
    print('PASS',p.name,len(spans),gate['columns'],p.stat().st_size,sha(p))
if __name__=='__main__':main()
