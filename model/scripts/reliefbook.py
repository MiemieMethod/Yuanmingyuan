"""生成带原始断面、可拖动地形图、逐步接路测线的离线页，插入图册。"""
from walkroute import ROOT,AUDIT,CACHE,read,guard
from pathlib import Path
import numpy as np, base64, json,io
from PIL import Image
n=CACHE.name[5:]
home=CACHE.parent/('guide'+n)
home.mkdir(exist_ok=True)
out=AUDIT/'地势'
out.mkdir(exist_ok=True)
def png(a):
    f=io.BytesIO()
    Image.fromarray(a).save(f,'PNG',compress_level=7)
    return base64.b64encode(f.getvalue()).decode('ascii')
def mini(v):
    return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def load():
    guard()
    g=np.load(CACHE/'regrade.npz')
    b,a,wet,garden,protected,roads=[g[k] for k in ['before','after','wet','garden','protected','lanes']]
    mask=(garden>0)
    h,w=a.shape
    data=read(CACHE/'terrain-difference.json')
    count=lambda x:int(np.count_nonzero(x))
    assert a.shape==b.shape and count((a!=b)&protected)==0 and count(a>b)==data['raised']and count(a<b)==data['cut']
    assert not np.any((a!=b)&~mask)
    flags=(wet*1+mask*2+(roads>0)*4+protected*8).astype('uint8')
    pixel=png(np.stack([a[::2,::2],b[::2,::2],flags[::2,::2]],axis=2))
    register=read(AUDIT/'register.json')
    routes=read(AUDIT/'walk-all.json')
    ledger=read(AUDIT/'bridge-approaches.json')
    for k in ['grid','lettergrid','Anvil']:
        proof=read(AUDIT/('bridge-'+k+'.json'))
        assert all(proof[f]==v for f,v in ledger['summary'].items())
    huts=[r for r in register if r.get('place') and r['status']in ('已建','概括')and r['xz']]
    coords=np.array([r['xz']for r in huts],dtype=np.float32)
    for t in ledger['links']:
        x,_,z=t['path'][len(t['path'])//2]
        i=t['bridge']
        t['label']=register[i-1]['name'] if i else huts[int(np.argmin(np.sum((coords-[x,z])**2,axis=1)))]['name']+'附近'
        assert len(t['path'])-1==t['steps']
    # 横断面读完整栅格。图像每两格抽样，不让抽稀影响折线。
    sections=[]
    for title,begin,end,ref,body in [
        ('西北入园',(129,181),(3029,1883),'586 · 110–111 页','从紫碧山房近旁高坡向东南斜切。先看大范围的坡降，再看河道两侧反复起伏的山脊。'),
        ('福海两岸',(2714,666),(2906,1896),'586 · 111 页','过北岸低山，横越福海至南岸。水面统一在方块顶面 Y 66，湖心小岛单独起伏。'),
        ('长春园南北',(4294,568),(4470,2141),'586 · 122–123 页','由北缘向宫门方向，外圈岗地包住园心。内层散丘缓低，图 5-14 用于判断分布。'),
        ('绮春园东西',(2430,2821),(4098,2550),'586 · 126–128 页','跨越若干旧园的水道和小岛。部分院墙分隔园地，溪水在墙与桥下贯通。'),
        ('西山至后湖',(232,1554),(1922,1630),'585 · 92 页、586 · 111 页','看大块抬地如何临水收坡。1933 年形势图中的墨虚线参照样式雷图补订，未作为第二份实测。'),
        ('廓然大公',(2097,676),(2292,588),'2 · 图 95、97，样 1702','横过池岸、采芝径和北面的山地。这里是置入建筑与局部叠石前的土坡，石洞净空另在游线中核查。')]:
        x,z=begin;X,Z=end
        length=round(np.hypot(X-x,Z-z))
        xx=np.rint(np.linspace(x,X,length+1)).astype(int)
        zz=np.rint(np.linspace(z,Z,length+1)).astype(int)
        ix=(zz,xx)
        assert mask[ix].all(),(title,int(np.sum(~mask[ix])))
        vals=np.stack([a[ix]+1,b[ix]+1,flags[ix]],axis=1)
        sections.append(dict(title=title,begin=begin,end=end,ref=ref,body=body,length=length,values=vals.tolist()))
    dots=[[x,z,register[i-1]['name'],i] for i in [408,501,193,550,995,692,112,301,1,455] for x,z in [register[i-1]['xz']]]
    physical=read(AUDIT/'pond/world.json')
    summary=dict(before=data['whole']['before'],after=data['whole']['after'],total=data['whole']['columns'],raised=data['raised'],cut=data['cut'],bridges=ledger['summary'],lanes=read(CACHE/'approach-work.json'),pond={k:physical[k]for k in ('pads','fish','schools','counts')},fixedChanged=data['fixedChanged'])
    subjects=[r for r in routes if r['no']in (232,235,338,436,657,794,801)or 802<=r['no']]
    tour=[dict(no=t['no'],name=t['name'],ends=t['ends'],steps=t['steps'],pos=t['paths'][0][0])for t in subjects]
    bridges=ledger["crossings"]
    exact={tuple(map(tuple,t['paths'][0])):t['no'] for t in routes}
    for i,rec in enumerate(bridges):
        rec['i']=i+1
        rec['note']=register[rec['g']-1]['note']
        rec['route']=exact.get(tuple(map(tuple,rec['path'])))
        assert len(rec['path'])==len(rec['layers'])==rec['steps']+1
        assert rec['wet']==[i for i,col in enumerate(rec['layers'])if 'water'in col[:6]]
    assert sum(1 for r in bridges if r['route'])>=19
    facts=dict(w=w,h=h,scale=2,summary=summary,sections=sections,dots=dots,links=ledger['links'],tours=tour,crossings=bridges)
    (out/'三园断面.json').write_text(mini(facts),'utf8')
    facts['image']='data:image/png;base64,'+pixel
    return facts
def main():
    facts=load()
    facts['plates']=[[2,"书院西南斜桥","斜桥穿过水口，西南端接山脚石阶。两幅岸线之间，木梁下已补回 172 列水面。","桥下通水与岸线","1334",25,866],[6,"从水上看梁底","两侧石脚留在岸边，梁下见连续水面。桥宽、梁材和水深依地形推拟。可交换方向，看另一岸石阶。","桥下通水与岸线","1334",25,866],[10,"从山脚登桥","由西南端跨过散置的石阶，踏上斜铺木桥。沿斜线逐步走，廊屋在桥头树后出现。","桥下通水与岸线","1334",25,866],[12,"木栏的转折","从斜桥西北侧俯视。两侧桥栏随木梁错步，石肩处收头。阶数和桥栏做法保留推拟。","桥下通水与岸线","1334",25,866],[3,"万花阵南横沟","主轴西边的三格小桥无栏。南端石肩与岸路之间有高差，从桥面下两级后再接岸。","横沟与石肩","1036",12,859],[11,"过板桥看南岸","从沟北沿木板南行，低路在两段踏步之间。位置按地盘图折算，石阶数量取决于方块高差。","横沟与石肩","1036",12,859],[9,"漾月漪澜石桥","过桥北行，折西可入湛虚翠轩。桥额取东题漾月、西题漪澜，桥孔数未明。","石桥与门墙","1022",11,844],[1,"金鳌玉蝀桥","从水面上方辨认连续桥孔。选择过桥线，沿桥脊读台阶和水面之间的高度。券腹和石色按方格表现。","长桥与水面","305",23,0],[4,"法源楼东偏院","静室在南墙里面。从墙外看院门、山脚与房屋的相对位置。屋高、瓦色和院内陈设有推拟。","院墙与山脚","1452",-1,837],[5,"从墙外找南门","山脚让出墙基。门洞落在院南偏东，路线从静室往外穿过南门，转到亭边。","院墙与山脚","1452",-1,837],[7,"买卖街转角楼","俯视屋山与相邻白墙的交界。转角两段各有收头，两者之间先留窄巷，再接向外面的屋列。","墙端与巷道","1291",-1,0],[8,"走进转角窄巷","从巷口回望，墙与楼山之间保持一格通行净宽。此处只确认巷道可过，实际历史净宽仍待考。","墙端与巷道","1291",-1,0]]
    facts['plates']=[[13,"九洲西南三孔高平桥","从茹古涵今一岸过桥。画样水口约合 29 格，中线下见水 30 列，长引坡另计。","木桥与水口","159",1,849],[14,"从水上看柏桩","梁下望向并列的木桩。遗址有柏木桩，模型用云杉代替。木板和栏杆细部推拟。","水面与桥脚","159",1,849],[21,"西南桥岸上石踏","三格宽石踏随坡脚南移两格。过半级后沿石道向北，至西北园路。","起坡与接路","159",1,904],[15,"东北角桥","由泉石自娱东夹路上桥，过木桩后转向镂月开云。桥向依晚图，两岸之间保留通水。","九洲东侧","161",3,891],[22,"东岸半级踏口","从桥面下降到园路。两岸不等高，半级踏石按东岸路面放置。","桥头与坡脚","161",3,905],[16,"北船坞东口","船坞东口原图可见南北窄道。桥跨水面，桥上木梁、板栏与坡脚用石推拟。","山高水长","1455",-1,900],[17,"船坞桥下","从梁下看船坞与对岸。原水域上方保留净空，岸石随两端引路收坡。","梁底与对岸","1455",-1,900],[18,"池南三间榭","小池南岸的榭在院墙之内。沿西岸低路到榭前，池形、柱网和门槛做法分开取证。","如园","1456",-1,901],[19,"从低岸抬头看榭","石阶之间七格低岸，向东转入明间。坐槛、柱式和檐下细节推拟。","阶前与柱间","1456",-1,901],[20,"福海北岸口桥","西北侧沿原石踏下坡，再登北路。桥头转折依岸线，砾石路与踏口按脚面衔接。","低坡与园路","574",-1,903],[23,"从东岸看二仙洞","由滩边看两处洞口。从南洞外石踏起身，循山背向北，不走苇滩。石面折线和洞内高度推拟。","福海山岸","487",-1,873],[24,"水木明瑟南溪","从池北院出门折向田埂。过溪后从东侧踏口转南，沿东岸走到高处。","板桥与溪岸","1009",10,887]]+facts['plates']
    facts['photo']={}
    for i,*_ in facts['plates']:
        root,index=('九洲桥岸',i-12) if i>12 else ('桥涵与院墙',i)
        with Image.open(AUDIT/root/('实景-%02d.png'%index))as src:
            assert src.size==(1280,720)
            with io.BytesIO()as dst:
                src.convert('RGB').save(dst,format='WEBP',quality=91,method=5)
                facts['photo']['p'+str(i)]='data:image/webp;base64,'+base64.b64encode(dst.getvalue()).decode('ascii')
    assert len(facts['photo'])==24 and all(t[-1]==0 or any(y['no']==t[-1]for y in facts['tours'])for t in facts['plates'])
    html=(ROOT/'web/relief.html').read_text('utf8')
    js=(ROOT/'web/relief.js').read_text('utf8')
    page=html.replace('/*__DATA__*/',mini(facts)).replace('/*__SCRIPT__*/',js)
    assert '/*__'not in page
    (home/'三园地势.html').write_text(page,'utf8')
    print('地势图',len(page),len(facts['sections']),len(facts['links']),facts['summary']['total'],flush=True)
if __name__=='__main__':main()
