"""两道夹水闸与环翠门外东溪，限定 Y65 明暗水同面贯通，导出旧版逐格对读。"""
from lineplate61 import *
from scipy import ndimage as nd
from collections import deque
import io
bx,bz,ex,ez=2064,2470,2992,3230
sites=[(2708,2640),(2810,2584),(2866,2534),(2908,2585),(2908,2670),(2908,2785),(2807,2807),(2737,2884),(2761,2980),(2735,3050),(2728,3080),(2728,3120),(2808,3160),(2670,3027),(2691,3035),(2700,3039),(2685,3037),(2691,3045),(2714,3056),(2226,2682),(2194,2699),(2192,2838),(2216,2850),(2320,2660)]
tagged=read(a/'register.json')
stamps=['ab11d8e8e7e9119bf44d0c16c1340e7477d895f15cdd475753d50ab34c6adcb8',read(tmp/'audit69/步行网络/Java复读.json')['zip'],links['archives'][1]]
def readgrid(k):
    grid=(tmp/'audit68/步行网络/存档复读',tmp/'audit69/步行网络/存档复读',cur)[k]
    chk=read(grid.parent/'Java复读.json')
    assert chk['zip']==stamps[k] and chk['different']==0
    for r in chk['rows']:
        if bx//512<=r['x']<=(ex-1)//512 and bz//512<=r['z']<=(ez-1)//512:
            assert sha(grid/f"{r['x']}-{r['z']}.deflate")==r['sha']
    c.check()
    return c.region_box(bx,bz,ex,ez,grid)[:,60-c.LOW:82-c.LOW].copy()
def walk(m,a,b):
    x,z=a;u,v=b
    assert m[z-bz,x-bx] and m[v-bz,u-bx],(a,b)
    p=deque([a]);seen={a:None}
    while p:
        k=p.popleft()
        if k==b:break
        x,z=k
        for h,j in [(1,0),(-1,0),(0,1),(0,-1)]:
            y,l=x+h,z+j
            if bx<=y<ex and bz<=l<ez and (y,l) not in seen and m[l-bz,y-bx]:
                seen[y,l]=k;p.append((y,l))
    assert b in seen,(a,b)
    path=[b]
    while path[-1]!=a:path.append(seen[path[-1]])
    return list(reversed(path))
def result():
    v0=readgrid(0);vm=readgrid(1);v=readgrid(2)
    def column(x,z):return [[NAME[i] for i in d[z-bz,:,x-bx]]for d in [v0,v]]
    lut=np.asarray([NAME[i]=='water' for i in range(len(NAME))],dtype=np.bool_)
    air=np.asarray([NAME[i] in ('air','cave_air','void_air') for i in range(len(NAME))],dtype=np.bool_)
    reads=lut[v0[:,5]],lut[v[:,5]]
    m0,m=reads
    patches,total=nd.label(m)
    index=lambda x,z:int(patches[z-bz,x-bx])
    key=index(2194,2699)
    assert key and all(index(*s)==key for s in sites[:-1])
    assert index(2320,2660)==0
    assert all(index(y,2660)==key for y in list(range(2310,2320))+list(range(2321,2331)))
    rows=[(2692,3031),(2692,3032)]+[(2691,z)for z in range(3032,3051)]
    assert len(rows)==21 and [pt for pt in rows if index(*pt)!=key]==[(2691,3040)]
    assert all(column(*pt)[1][15:17]==['polished_deepslate','deepslate_brick_slab']for pt in rows)
    assert not index(2691,3040)
    assert column(2691,3040)[1][5]==column(2320,2660)[1][5]=='stone_bricks'
    assert column(2737,2884)[1][6:9]==['air']*3 and column(2737,2884)[1][9]=='polished_andesite'
    f=(2140,2667,2250,2873)
    clip=lambda water:water[f[1]-bz:f[3]-bz,f[0]-bx:f[2]-bx].copy()
    def local(wet):
        comps,k=nd.label(wet)
        lab=[int(comps[z-f[1],x-f[0]])for x,z in ((2226,2682),(2171,2740),(2216,2850))]
        assert min(lab)>0
        return len(set(lab))
    n=clip(m);mm=lut[vm[:,5]];sep=[local(clip(m0)),local(clip(mm)),local(n)]
    for x,z in [(2194,2699),(2192,2838)]:
        y=n.copy();y[z-2-f[1]:z+3-f[1],x-f[0]]=False;sep.append(local(y))
        assert all(column(x,q)[1][4:6]==['water','water']for q in range(z-2,z+3))
    print('local',sep,flush=True);assert sep[0]==3 and sep[1:]==[1,1,2,2]
    report=[]
    buf=io.StringIO(newline='')
    csvf=csv.writer(buf,lineterminator='\r\n')
    csvf.writerow(['水路','步序','X','Y','Z','水深','底面块','首层遮挡Y','遮挡种类','第58版同格','第59版同格','第61版同格'])
    def route(title,p,ids):
        full=[];part=[];path=[]
        for x,y in zip(p,p[1:]):
            h=walk(m,x,y)
            path+=h[int(bool(path)):]
            part.append(len(h)-1)
        assert path[0]==p[0] and path[-1]==p[-1]
        assert all(abs(x-u)+abs(y-v)==1 for (x,y),(u,v)in zip(path,path[1:]))
        was=mid=0
        for j,(x,z)in enumerate(path):
            r0,r=column(x,z)
            assert r[5]=='water'
            low=next((k for k in range(4,-1,-1) if r[k]!='water'),-1)
            ceil=next((k for k in range(6,22) if r[k]not in ('air','void_air','cave_air','lily_pad','water')),None)
            dep=5-low
            if r0[5]!='water':was+=1
            r1=NAME[vm[z-bz,5,x-bx]]
            mid+=int(r1!='water')
            full.append([x,z,dep,ceil+60 if ceil!=None else None,r[ceil]if ceil!=None else '',r0[5],r1])
            csvf.writerow([title,j,x,65,z,dep,r[low] if low>=0 else 'Y60以下',ceil+60 if ceil!=None else '',r[ceil]if ceil!=None else '',r0[5],r1,r[5]])
        print(title,len(path)-1,was,part,flush=True)
        report.append(dict(title=title,n=len(path)-1,old=was,v59=mid,via=p,lengths=part,ids=ids,pts=full))
    route('环翠门外东溪',sites[:13],[935,1576,909])
    route('东墙南水口 · 北孔',sites[13:16],[1579])
    route('东墙南水口 · 南孔',sites[16:19],[1579])
    route('西爽村南墙 · 西孔',[(2320,2650),(2315,2660),(2315,2669)],[1578])
    route('西爽村南墙 · 东孔',[(2320,2650),(2325,2660),(2325,2669)],[1578])
    route('西夹墙两处东折',[(2226,2682),(2194,2699),(2171,2699),(2171,2770),(2171,2838),(2192,2838),(2216,2850)],[1769,1577,1770])
    route('两闸经南池接东溪',[(2226,2682),(2194,2699),(2171,2699),(2171,2770),(2171,2838),(2192,2838),(2216,2850),(2670,3027),(2691,3035),(2728,3080)],[1769,1770,1581,1579,909])
    assert report[0]['lengths']==[158,106,93,85,115,123,147,120,96,37,40,120]
    assert [o['n'] for o in report[:3]]==[1240,42,48]
    assert all(not o['old']for o in report[:5])
    assert report[5]['n']==270 and report[5]['old']==74
    sample=np.asarray([[s[0],65,s[1]]for s in report[5]['pts']],dtype='<i4')
    assert hashlib.sha256(sample.tobytes()).hexdigest()==list(links['walkWater']['lengths'].values())[3]['sha256']
    assert [p[:2] for p in report[6]['pts'][:271]]==[p[:2] for p in report[5]['pts']]
    assert len({tuple(x[:2])for x in report[-1]['pts']})==len(report[-1]['pts'])
    print('第59版同格未见水',[i['v59'] for i in report],flush=True)
    refs=sorted(set(i for r in report for i in r['ids'])|{915,916,912,907,914})
    spots={k:dict(name=tagged[k-1]['name'],xz=tagged[k-1]['xz'],geo=tagged[k-1]['place'][:3])for k in refs}
    file=sub/'含晖园内外水格.csv';file.write_bytes(buf.getvalue().encode('utf-8-sig'))
    total=np.count_nonzero(patches==key)
    keep=dict(archives=stamps,box=[bx,bz,ex,ez],area=int(total),localbox=f,separation=sep,routes=[{k:v for k,v in o.items()if k!='pts'}for o in report],spots=spots,csv=sha(file))
    write(sub/'含晖园内外水格.json',keep)
    print('rows',sum(1+r['n'] for r in report),total)
    return [v0,vm,v],[m0,mm,m],report,keep
def pack(img):
    buffer=io.BytesIO();img.save(buffer,'PNG',optimize=True)
    return 'data:image/png;base64,'+base64.b64encode(buffer.getvalue()).decode('ascii')
def color(palette,g):
    return Image.fromarray(np.asarray(palette,dtype=np.uint8)[np.clip(g,0,len(palette)-1)])
def make():
    grids,wets,paths,manifest=result()
    palette=((244,236,213),(39,112,125),(169,103,50),(83,135,85))
    maps=[]
    tab=read(sub/'岸线图层.json')
    for entry in tab['maps']:
        src=sub/entry['file'];assert sha(src)==entry['sha']
        with Image.open(src)as canvas:maps.append(pack(canvas.crop((bx,bz,ex,ez)).convert("RGB")))
    samples=[]
    x0,z0,x1,z1=manifest['localbox'];sl=np.s_[z0-bz:z1-bz,x0-bx:x1-bx]
    for i in range(5):
        m=wets[min(2,i)][sl].copy()
        if i>=3:
            x,z=[(2194,2699),(2192,2838)][i-3]
            m[z-2-z0:z+3-z0,x-x0]=False
        l,n=nd.label(m)
        pins=[l[z-z0,x-x0]for x,z in [(2171,2740),(2226,2682),(2216,2850)]]
        assert len(set(pins))==manifest['separation'][i]
        relabel=np.zeros(l.shape,dtype=np.uint8)
        for j,label in reversed(list(enumerate(pins))):relabel[l==label]=j+1
        samples.append(pack(color(palette,relabel)))
    rows=[]
    for title,x,z,axis,r,sel in [('环翠门东桥',2737,2884,0,23,1576),('东墙南水口',2691,3040,1,16,1579),('西爽村南水口',2320,2660,0,16,1578),('西夹墙东北闸',2194,2699,1,9,1769),('西夹墙东南闸',2192,2838,1,9,1770)]:
        pts=[]
        for d in range(-r,r+1):
            i,j=(x,z+d)if axis else(x+d,z)
            if sel==1579 and j<=3031:i+=1
            pts.append([i,j,[[NAME[b]for b in g[j-bz,:,i-bx]]for g in grids]])
            if sel==1579 and j==3032:pts.insert(-1,[i+1,j,[[NAME[b]for b in g[j-bz,:,i+1-bx]]for g in grids]])
        rows.append(dict(title=title,x=x,z=z,axis=axis,span=r,code=sel,cells=pts))
    for row in rows:
        print(row['title'],sum(p[2][2][5]=='water' for p in row['cells']))
    f=read(a/'linepack-water.json')
    assert all(x[:2]==[u[0],u[2]] for x,u in zip(paths[5]['pts'],f['lines'][3]['pts']))
    return dict(**manifest,paths=paths,samples=samples,pic=maps,rows=rows)
if __name__=='__main__':
    v=make()
    write(a/'east-check.json',v)
    tmp=read(a/'east-check.json')
    f=root/'web/eastbank61.html'
    view=f.read_text('utf8')
    assert view.count('__DATA__')==1
    d=sub/'含晖园内外水路.html';c.check()
    d.write_text(view.replace('__DATA__',json.dumps(tmp,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')),'utf8',newline='\n')
    print('PASS east',v['area'],sha(d),sha(a/'east-check.json'))
