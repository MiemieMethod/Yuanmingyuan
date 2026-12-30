"""游览增补。由发行文件反查水岸、路面与导览命令。"""
from pathlib import Path
import csv,numpy as np,sys,hashlib,base64,json,io,math,zipfile,bisect,collections
from PIL import Image
from itertools import pairwise
import compose as c
from stage import CACHE
from walkshape import Walkable
from blockstates import NAME
root=c.ROOT;t=root/'tmp';assert CACHE==t/'stage75'
a=t/'audit75';sub=a/'六处接岸与湖上行舟';f=t/'trial75/check';plate=t/'field75'
world=root/'output/第六十五轮六处接岸与湖上行舟/圆明三园·Java 1.20.1.zip'
check=c.check
rd=lambda p:json.loads(p.read_bytes())
sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
u=a/'步行网络';grid=u/'存档复读'
sig=rd(u/'Java复读.json');assert sig['zip']==sh(world)=='b9c5330cd3f18d198b51fd747bd1b89a7988372be62314fc5a3be0e377c61e59' and sig['different']==0
for q in sig['rows']:
 check();assert sh(grid/f"{q['x']}-{q['z']}.deflate")==q['sha']
assert len(sig['rows'])==88
trace=rd(a/'walk-all.json')
named=rd(a/'register.json')
s=rd(a/'sail.json');sail=rd(f/'sail-game.json');sp=rd(f/'transfer-game.json')
assert all(sail==rd(f/('sail-'+tag+'.json')) and sp==rd(f/('transfer-'+tag+'.json')) for tag in ['trial','stage','signed'])
assert s['lights']==4048 and s['sha']=='904e560ea15ad3cd619ff5eb8a4916e88729d16124a244756ef64c4b93d7b604'
ports=sail['ports']
m=rd(sub/'岸线图层.json')
assert m['stamp']==sig['zip']
views=rd(sub/'机位65.json')
def view(k):
 p=sub/'帧'/f'{k}-75.webp';assert views[k]['sha256']==sh(p)and views[k]['zip']==sig['zip']
 with Image.open(p)as im:
    im.thumbnail((900,506),Image.Resampling.LANCZOS)
    b=io.BytesIO();im.save(b,'WEBP',quality=91)
    return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def maps(bounds):
 x,z,X,Z=bounds
 result=[]
 for e in m['maps']:
    p=sub/e['file'];assert sh(p)==e['sha']
    with Image.open(p)as im:
        assert im.size==(5632,4096)
        pic=im.crop(bounds)
        b=io.BytesIO();pic.save(b,'WEBP',lossless=True,method=4)
        result.append('data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode())
 return dict(x=x,z=z,w=X-x,h=Z-z,tiles=result)
def T(i):
 row=trace[i-1];assert row['no']==i and row['steps']==len(row['paths'][0])-1 and row['paths'][0]==row['paths'][1][::-1] and not any(row['jumps'])
 return row['paths'][0]
def cmdseal(zf,names):
 values={}
 for name in names:
    check()
    b=zf.read('Yuanmingyuan_1860_v65/datapacks/three_gardens/data/'+name.replace(':','/functions/')+'.mcfunction')
    assert b.strip()
    values[name]=hashlib.sha256(b).hexdigest()
 return values
def encode(q):return json.dumps(q,separators=(',',':'),ensure_ascii=False)
def sha(q):return hashlib.sha256(encode(q).encode('utf8')).hexdigest()
def save(p,d):
 check();assert p.parent in (sub,f,a)
 p.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8',newline='\n')
def spine():
 west=rd(f/'west-ways.json')
 proof=rd(f/'crossing.json')['routes']
 zone=c.region_box(3328,90,3541,1268,grid)
 field=Walkable(zone[:,57-c.LOW:101-c.LOW,:],3328,90,57)
 linepack=rd(a/'linepack-land.json')
 assert linepack['zip'][1]==sig['zip']
 legs={r['number']:r for r in linepack['lines']}
 assert len(legs)==442
 out={};raw={};coverage=set();records=[]
 plan={
 'outer':('西垣外石路',[(1655,0,428),(1656,0,438),(1263,319,440),(1834,1,343)],1329,3359,'沿库房东侧绕出，顺西垣外岸上坡。过河后沿直汊东岸北行，在蕊珠宫门夹院转入夹道。'),
 'inside':('西垣内窄肩',[(1365,0,376),(1657,0,98),(1365,424,909),(1834,1,343)],1301,3366,'从两座门屋之间走到南堍，向西转，紧贴过水墙东侧上行。在北岸向东折回夹道。'),
 'wall':('东垣五孔闸',[(1365,0,909),(1834,1,343)],1251,3396,'从明春门直行，在南岸的分岔处留在东路。过五孔闸后顺夹道走，绕过北端隔墙再向东。')}
 for key,(name,guide,num,axis,note)in plan.items():
    check();path=[];lookup=[];marks={};facets=[]
    for i,j,k in guide:
        section=T(i)[j:k+1];pts=legs[i]['pts'][j:k+1]
        assert [v[:3]for v in pts]==section and (not path or section[0]==path[-1])
        for n,point in enumerate(section):
            if n==0 and path:continue
            path.append(point);lookup.append([i,n+j])
            facets.append([pts[n][3],pts[n][5],pts[n][6]])
    assert len(path)==len(set(map(tuple,path)))==num+1
    assert path[0]==[3394,69,1244]and path[-1]==[3517,70,142]
    assert min(p[0]for p in facets if p[0]is not None)>=1.8 and max(p[2]for p in facets)<=.6
    westpoints=west[key]
    assert len(westpoints)-1==proof[key]['pace']
    shared=next((n for n in range(len(westpoints))if path[n]!=westpoints[n]),len(westpoints))
    print(key,num,'共用至',shared-1,flush=True)
    assert path[:shared]==westpoints[:shared]and shared>880
    ix=path.index([axis,72,851]);j=path.index([3417,69,368])
    assert ix<shared and [p for p in path if p[-1]==851]==[[axis,72,851]]
    assert path[j:]==T(1834)[1:] and path[-130]==[3428,69,166]
    def at(n,txt,pic):marks[n]=[n,txt,pic]
    for n,txt in proof[key]['marks']:
        if n<shared:
            at(n,txt,'red-gate' if not n else 'span-canal' if '汊'in txt else 'span-doors'if n>=800 else 'span-stores' if key=='outer'else 'span-inside'if key=='inside'else 'q-westG')
    at(0,'明春门院心','red-gate')
    for p in marks.values():
        if '蕊珠宫门'in p[1]:p[2]='span-doors'
    at(ix,'过水中点',{'outer':'span-road','inside':'span-inside','wall':'q-westG'}[key])
    marks.pop(j-20,None);at(j-19,'蕊珠宫北水腹','g1777');at(j,'西夹道北行','n1834a')
    at(j+155,'万花阵角门','g1775');at(j+213,'隔墙北折','n1834b');at(j+236,'转向北垣','span-crest')
    at(num,'北垣路口','q-mazeN1')
    for d in [path,path[::-1]]:
        for p,q in pairwise(d):
            x,y,z=p;X,Y,Z=q
            assert abs(X-x)+abs(Z-z)==1 and field.step(tuple(p),X-x,Z-z)==tuple(q),(key,p,q)
    for n,(x,y,z) in enumerate(path):
        assert field.at(x,z) and any(abs(v-y)<1e-6 for v,h in field.at(x,z))
        floor=NAME[int(zone[z-90,math.ceil(y)-1-c.LOW,x-3328])]
        assert floor not in ('air','water','void_air','cave_air')
        coverage.add((x,y,z));records.append([key,n,x,y,z,floor,*lookup[n],facets[n][0],facets[n][1]])
    marks=[marks[k]for k in sorted(marks)]
    out[key]=dict(key=key,name=name,note=note,n=num,joins=guide,marks=marks,steps=path,index=lookup,space=facets,water=ix,merge=j,original=shared-1)
    raw[key]=dict(n=num,moves=2*num,corner=path[-130],merge=j,water=ix,axis=axis,prior=shared-1,sha=sha(path),minHeadroom=min(t[0]for t in facets if t[0] is not None),positions=guide)
 crossing=[]
 for z in range(840,863):
    for x in range(3355,3369):
        assert NAME[zone[z-90,65-c.LOW,x-3328]]=='water'
        crossing.append((x,65,z))
    assert NAME[zone[z-90,75-c.LOW,3364-3328]]=='light_gray_terracotta'
 assert len(crossing)==322
 assert all(v['steps'][-343:]==out['outer']['steps'][-343:]for v in out.values())
 names=['ymy:crossing','ymy:ashore','ywalk:go/3667','ywalk:go/3668']
 for k,v in out.items():
    names+=['ymy:crossing/'+k+'/at/'+str(n) for n in [0,v['water']]]
 with zipfile.ZipFile(world)as zf:commands=cmdseal(zf,names)
 file=sub/'明春门至北垣三线逐步.csv'
 with file.open('w',encoding='utf-8-sig',newline='')as h:
    writer=csv.writer(h,lineterminator='\n')
    writer.writerow(['支路','正向步次','X','脚面Y','Z','承脚材质','原线','原线步次','中心净高，上界外留空','地下有水'])
    writer.writerows(records)
 mark=dict(source=sh(world),rows=raw,coverage=len(coverage),walks=2*sum(v['n'] for v in out.values()),water=len(crossing),commands=commands,csv=sh(file))
 save(sub/'三路接续核对.json',mark)
 save(f/'spine65.json',out)
 print('PASS WALK',mark['coverage'],mark['walks'],mark['csv'],flush=True)
 return out

def harbour():
 assert s['landings']==sp['depart'] and sp['steps']==167 and len(sp['path'])==168
 assert sp['path'][0]==ports['aisle']['feet'] and sp['path'][-1]==ports['peng']['feet']
 for k,v in ports.items():
    i=sp['depart'][k]
    assert v['feet']in T(i)
    assert v['water'][1]==66 and v['feet'][::2]==[n-2*d for n,d in zip(v['water'][::2],v['step'])]
 assert sail['count']==len(sail['routes'])==14 and sail['turn']<54 and sail['air']>=3
 names=['ymy:sail','ymy:ashore','ymy:sail/east/resume','ymy:sail/porch/resume']
 for k in ports:names.append('ymy:sail/shore/'+k)
 data={};export=[];points=[]
 for v in sail['routes']:
    k=v['key'];b=s['routes'][k];src=v['origin'];dst=v['dest']
    names.extend(['ymy:sail/'+k,'ymy:sail/'+k+'/resume'])
    assert b['src']==src and b['dst']==dst and v['passed'] and v['launch']['feet']==ports[src]['feet']and v['landing']['feet']==ports[dst]['feet']
    seg=v['segments'];p=v['controls']
    assert len(seg)+1==len(p)
    beg,end=p[0],p[-1];pt1=ports[src];pt2=ports[dst]
    for pt,bank,delta in [(beg,pt1,2),(end,pt2,1.6)]:
        assert math.isclose(math.dist([x+.5 for x in bank['feet'][::2]],pt[::2]),delta,abs_tol=1e-5)
    ds=[0];turns={tuple(x['position']):x['hint'] for x in b['hints']}
    marks=[[0,pt1['name']+'放船','berth-'+src]]
    for n,(l,r)in enumerate(pairwise(p)):
        c.check()
        g=seg[n]
        assert g['ok']and g['start']==l and g['end']==r and l[1]==r[1]==66
        ds.append(ds[-1]+math.dist(l,r))
        label=turns.get(tuple(r),'顺灯线前行') if n+1<len(p)-1 else '靠岸'
        points.append([k,src,dst,n+1,*l,*r,round(ds[-2],4),round(ds[-1],4),round(g['radius']*2,6),g['headroom'],round(g['bend'],4),label])
        if label not in ('顺灯线前行','靠岸'):
            marks.append([n+1,label,'pier-'+src if ds[-1]<v['length']/2 else 'pier-'+dst])
    assert abs(ds[-1]-v['length'])<.001 and abs(ds[-1]-b['length'])<.001
    marks.append([len(ds)-1,'靠'+pt2['name'],'berth-'+dst])
    area='sea' if src in ('peng','sail','barge','lake')else'jade' if src in ('house','phoenix','square')else'island'
    data[k]=dict(key=k,name=v['title'],n=ds[-1],di=ds,steps=p,marks=marks,seg=seg,start=src,end=dst,area=area,length=b['length'],channel=v['channel'],air=v['minAir'],lights=b['points'])
    export.append(dict(k=k,steps=sha(p),segments=sha(seg),origin=src,destination=dst,markers=b['points'],length=v['length']))
 assert len(data)==14 and abs(sum(d['n'] for d in data.values())-sail['length'])<.002
 assert data['mirror']['end']==data['lotus_r']['end']=='aisle'and data['mirror_r']['start']==data['lotus']['start']=='peng'
 assert sum(v['lights'] for v in data.values())==4048
 for k,src,dst in [('east','aisle','peng'),('porch','peng','aisle')]:
    p=sp['path'][::1 if src=='aisle'else -1]
    marks=[[0,ports[src]['name'],'berth-'+src],[42,'正阶向北','pier-aisle'],[85,'沿廊过东侧','pier-peng'],[167,ports[dst]['name'],'berth-'+dst]]
    if k=='porch':marks=[marks[0],[82,'从东侧入院','pier-peng'],[125,'从院中南下','pier-aisle'],marks[-1]]
    data[k]=dict(key=k,start=src,end=dst,name=ports[src]['name']+'→'+ports[dst]['name'],n=167,steps=p,marks=marks,area='sea')
 with zipfile.ZipFile(world)as zf:commands=cmdseal(zf,names)
 file=sub/'七程往返水线.csv'
 with file.open('w',encoding='utf-8-sig',newline='')as h:
    writer=csv.writer(h,lineterminator='\n')
    writer.writerow(['水程','起埠','终埠','段','起X','起Y','起Z','止X','止Y','止Z','起累计格','止累计格','扫掠直径','净空检验高度','入段转角','段末提示'])
    writer.writerows(points)
 mark=dict(source=sh(world),routes=export,commands=commands,segments=len(points),lights=4048,shore=sp['depart'],transfer=sha(sp['path']),csv=sh(file))
 save(sub/'湖上行舟核对.json',mark)
 save(f/'harbour65.json',data)
 print('PASS SAIL',len(data),len(points),mark['csv'],flush=True)
 return data
def build(which,rows,charts):
 check()
 sea=which=='湖上行舟'
 path=sub/(which+'.html')
 marks=set(q[2]for p in rows.values()for q in p['marks'])
 if sea:marks.update('pier-'+k for k in ports)
 else:marks.update(('span-arch','span-water','span-span','span-two','span-foot'))
 for k,v in rows.items():
    q=charts[v.get('area','west')]
    assert all(q['x']<=x<q['x']+q['w']and q['z']<=z<q['z']+q['h']for x,y,z in v['steps'])
 data=dict(sea=sea,rows=rows,ports=ports if sea else {},links=s['landings'] if sea else {},zip=sig['zip'],charts=charts,images={k:view(k)for k in sorted(marks)})
 file=root/'web'/'navigation65.html'
 code=file.read_text('utf8')
 assert code.count('__NAVDATA__')==1
 key='sail'if sea else 'wall'
 text=code.replace('__NAVDATA__',encode(data)).replace('__TITLE__',which).replace('__KEY__',key)
 path.write_text(text,'utf8',newline='\n')
 save(a/('navigation-'+key+'.json'),dict(sha=sh(path),template=sh(file),photos=sorted(marks),charts=list(charts),routes=list(rows),zip=sig['zip'],file=path.name))
 print('PASS BOOK',which,sh(path),path.stat().st_size,flush=True)
if __name__=='__main__':
 args=sys.argv[1:]
 if 'spine'in args or 'page'in args:land=spine()
 if 'harbour'in args or 'page'in args:sea=harbour()
 if 'page'in args:
    build('夹道三路连走',land,dict(west=maps((3190,24,3702,1376))))
    build('湖上行舟',sea,dict(sea=maps((2080,528,3104,1712)),jade=maps((3224,2260,4248,3396)),island=maps((2664,212,3056,512))))
