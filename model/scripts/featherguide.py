"""水木明瑟。直接读取发行 ZIP 回解后的模型与动作，用本地原样作对照。"""
from feather import *
from PIL import Image
import shutil
n=CACHE.name[5:]
dest=ROOT/'tmp'/('guide'+n)
ds=dest/'水木明瑟'
info=ROOT/'data'/'fan45'
def rd(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
books={0:'《深藏记忆遗产中的圆明园　样式房图档研究》第一册',2:'《深藏记忆遗产中的圆明园　样式房图档研究》第三册',6:'《名家眼中的圆明园》',58:'《圆明园四十景图咏》乾隆九年绢本，唐岱、沈源合画'}
short=['风扇立面','原样全幅','板与围屏','三间平面','图说与尺寸','早期记工','绢本全景','庭前廊柱','跨溪屋','晚期地盘']
views=[
('front','明间东望','石地上铺三板。站在明间，先找东侧伸向自己的长杆，再沿它看到十字座。向北或向南挪开一步，两侧扇骨便会错开。',1,343),
('west','西座看扇','隔着明间回望。座、围屏和三块揭板都按平面上的相对关系放置。扇架略高于人，放在正中一板的圆记上。',5,343),
('frame','杆端与曲拐','俯看座边。长杆套住曲拐的偏心销，推拉之间改变下轴的转角。转入“曲拐”，慢放时可看孔与销怎样彼此约束。',3,343),
('yellow','双弧束翎','扇根外的两道线沿羽面弯过。记载给出黄色，图说给出长宽。远近两翼的骨数、包口与分色按画意补足。',2,343),
('back','板后回望','走到东次间的扇后，越过羽扇看西座和八字围屏。近侧的可揭板角用来示意检修，铰接方向没有明确记载。',4,342),
('base','十字座','横枨下留出一段狭窄空间，容得下小曲拐绕轴一周。铜架下的套座、榫头和暗红木色是按构造推拟。',3,343),
('night','灯下黄翎','入夜看明间内两翼的疏密。灯位与夜景配色取自本次复原，原样上没有夜间照明配置。',1,343),
('garden','北面檐额','从北侧接近跨溪水榭，望檐额、台阶和两边出廊。沿北廊进明间后，面向东次间看扇。','ywalk:go/686',342),
('lan','溪东双峰','在廊外回望溪东二峰。图中能辨高低与位置，石面孔隙、背面的叠砌依一格约半米的尺度安排。','ywalk:go/686',1010),
('feng','丰乐轩','第 343 路由丰乐轩檐下起步，沿廊过钓鱼矶，经池东岸到水木明瑟，再从溪西看石。','ywalk:go/685',344),
('rear','后檐通廊','从檐柱和外墙之间向北看。沿后檐走到横廊，在转角处辨认庭前回廊与池岸。','ywalk:go/685',344),
('flag','小旗与顶珠','立面顶端画出宝珠与垂饰，横枨两端各见一杆。旗面方向、颜色和卷端做法保留推拟，演示时与扇轴同转。',2,343),
('plans','溪上水榭','从东南俯视三间跨水的屋身。西侧接路，南面见桥。把此景和晚期地盘、跨溪屋图放在一起看，可辨彼此位置。','ywalk:go/686',342),
('screen','八字围屏','西次间坐处背后围屏向两边折出，前有小几。平面上的墨线给出位置，屏心图案和表面材料未能确定。',4,342),
('water','板下溪口','贴水看屋下的通道。关于溪水转扇，文字有据。现有图档缺少水下构造剖面，因此这里只见水面、板底与承托。',4,342),
('axis','顺轴对看','人眼低于扇根。正对转轴时，长杆在脚下缩成一截。退回明间，可同时看到顶珠、两旗与十字座。',1,343)]
def dimension(mesh):
    # x 为图右，原样纵坐标向下。这里的定位只适用于本页图版的固定裁切。
    import csv
    groups={}
    for g,m,*r in mesh['rows']:
        xyz=ship.corner(r[:3],r[3:6],r[6:10])
        groups.setdefault(g,[]).append(xyz)
    def bounds(*gs):
        v=np.vstack([s for g in gs for s in groups[g]])
        return v.min(0),v.max(0)
    def length(d,*gs):
        a,b=bounds(*gs)
        return float(b[d]-a[d])
    def level(g):
        a,b=bounds(g)
        return float((a[1]+b[1])/2)
    def centers(g):
        return [np.mean(p,axis=0)for p in groups[g]]
    root=max(abs(p[2])for p in centers(5))*2
    beam=next(p[1]for p in centers(8)if abs(abs(p[2])-.203)<1.e-5)
    low=level(3)
    table=[
      ('轴高','用扇轴定比例','v',1449,649,0,level(5),'axis','note',1,'据图说三尺一寸八分，暂按一尺 0.32 米换算。座底到扇根中心量得约 800 像素，用它对齐原样与模型。'),
      ('翼展','双翼的外缘','h',347,1450,649,length(2,6,7),'yellow','draft',2,'原样两侧羽缘约在横坐标 347 和 1450。按最外骨线量模型，落差含羽梗厚度。图说的五十八厘米指单扇扇面。'),
      ('扇根','两圆心之间','h',765,1028,649,root,'front','draft',2,'左右扇根各画一圆。横向量两圆心的间距，忽略两边笔线略有高低的差别。模型沿立轴对称布置。'),
      ('旗枨','横枨的中心线','v',1449,340,0,beam,'flag','draft',2,'从座底量到上方横枨。墨线左右不全平直，这里读取枨心。旗色、端花和顶珠垂饰的材质为推拟。'),
      ('通高','从座底量到珠尖','v',1449,54,0,bounds(10)[1][1],'flag','draft',1,'按本页节图顶珠上端约第 54 像素量取。珠尖与下方小穗有笔锋粗细，模型用小块逐层收顶。'),
      ('杆高','照图还是照文字','v',1449,1226,0,low,'base','note',3,'图上长杆中线距座底约 223 像素。图说明写离地一尺，游戏采用一尺。原样把杆向左画开，模型向西伸。'),
      ('座宽','十字足的外宽','h',640,1171,1385,length(2,0),'frame','draft',3,'按立面下方两端足的最外边读宽。右侧另绘十字形座平面，横纵两根交叠。模型保留座下四个着地点。')]
    records=[]
    for key,title,way,x0,x1,loc,size,pic,ref,stand,note in table:
        px=abs(x1-x0)
        units=px*(2.0352/800)
        records.append(dict(key=key,title=title,way=way,xy=[x0,x1,loc],px=px,units=round(units,6),size=round(float(size),6),delta=round(float(size)-units,6),pic=pic,ref=ref,stand=stand,note=note))
    assert abs(records[0]['size']-2.0352)<.000001 and abs(records[5]['size']-.64)<.000001
    save(fanDir/'measurements.json',records)
    with (fanDir/'立面复尺.csv').open('w',encoding='utf-8-sig',newline='')as fp:
        w=csv.writer(fp)
        w.writerow(['样007-18','方向','起点像素','终点像素','图距像素','折合格','存档格','存档减读图（格）','依据与取舍'])
        for x in records:
            w.writerow([x['key'],'竖' if x['way']=='v' else '横',*x['xy'][:2],x['px'],x['units'],x['size'],x['delta'],x['note']])
    return records
def main():
    check()
    ds.mkdir(exist_ok=True,parents=True)
    mesh=rd(fanDir/'shape.json')
    assert mesh['program']==rd(fanDir/'program.json')==rd(fanDir/'playzip.json')
    assert rd(fanDir/'world.json')==rd(fanDir/'zip.json')
    assert len(mesh['rows'])==314 and mesh['corners']==44928
    refs=rd(info/'refs.json')
    cameras=rd(fanDir/'scenes.json')
    assert len(views)==len(cameras)==16 and len(short)==len(refs)==10
    def photo(p):
        check()
        target=ds/p.name
        shutil.copyfile(p,target)
        assert sha(p)==sha(target)
        with Image.open(target)as im:
            im.load()
            return list(im.size)
    for i,a in enumerate(refs):
        key=a['key']
        p=info/(key+'.webp')
        assert sha(p)==a['hash']
        a.update(book=books[a['ref']],short=short[i],size=photo(p))
    assert refs[0]['size']==[1752,1476]
    shots=[]
    for (key,title,note,cmd,geo),cam in zip(views,cameras):
        assert key==cam[0],cam
        p=fanDir/'scene'/(key+'.webp')
        assert photo(p)==[1512,1008]
        shots.append(dict(key=key,title=title,note=note,cmd=('yfan:look/'+str(cmd)if isinstance(cmd,int)else cmd),geo=geo,cam=cam[1:]))
    walk=rd(fanDir.parent/'walk-all.json')[342]
    assert walk['no']==343 and walk['name']=='由丰乐轩后檐看黄羽扇'
    data=dict(model=mesh,measures=dimension(mesh),refs=refs,shots=shots,walk={k:walk[k]for k in ('name','steps','tips','note')})
    (ds/'存档.js').write_text('window.featherData='+json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n','utf8')
    src=ROOT/'web'
    mainfile=dest/'水木明瑟.html'
    shutil.copyfile(src/'feather.html',mainfile)
    mainfile.write_text(mainfile.read_text('utf8').replace('359 步',str(walk['steps'])+' 步'),'utf8')
    for suffix,out in [('.css','榭.css'),('.js','观扇.js'),('-gl.js','光影.js'),('-soft.js','投影.js')]:
        shutil.copyfile(src/('feather'+suffix),ds/out)
    entries={p.relative_to(dest).as_posix():sha(p)for p in [mainfile,*sorted(ds.glob('*'))]}
    assert len(entries)==32,len(entries)
    save(fanDir/'assets.json',entries)
    print('PASS fan guide',len(entries),len(shots),len(refs),sha(ds/'存档.js'),walk['steps'])
if __name__=='__main__':main()
