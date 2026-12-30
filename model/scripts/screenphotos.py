"""观水法。保留游戏机位并加入独立的测绘与近拍视角，分层图不改变工程。"""
from screeneyes import *
from view import render
from PIL import Image
import os
variants={'wall':list(range(7)),'chair':list(range(7,12)),'bare':[0,1,2,3,4,5,6,9,10],'cloth':list(range(11))}
def previews(d):
    for k,show in variants.items():
        p={a:d[a]for a in ('anchors','colors')}
        p['rows']=[r for r in d['rows'] if r[0]in show]
        save(work/('draw-'+k+'.json'),p)
def frames():
    out=[]
    widths=[78,34,25,34,49,39,75,51,58,59,37,44,33,36,35,80,26,28,34,34]
    for t,w in zip(eyes(Volume(*bounds)),widths,strict=True):
        out.append(dict(**t,fov=w,actual=True,near=t['key']))
    def add(k,title,eye,aim,fov,note,near,ortho=0):
        out.append(dict(key=k,title=title,eye=eye,aim=aim,fov=fov,note=note,near=near,ortho=ortho,group='detail',cmd='/function yscreen:at/'+near,actual=False))
    add('facade','五扇与石座',[4204.5,82,652],[4204.5,82,695],65,'把视线摆平，看两翼石屏回抱的弧度。俯仰、偏角和透视深度均收起，便于数檐顶。','front',47.2)
    add('stair','从阶前望去',[4204.5,74.2,661.27],[4204.5,80,694],73,'由北向南回看，靠背遮住中扇的大半浮雕。用“只留石屏”对读旧影里的圆饰。','front')
    add('chair','双鹤与黄毯',[4204.5,76.559,671.286],[4204.5,77.296,693],69.5,'鹤足各栖在扶手后侧。中轴的花叶向上翻，顺着靠背勾出一对卷端。','heart')
    add('shoulder','从东侧上台',[4211.86,73.583,680.532],[4205.291,74.79,688.8],65,'从侧面看清座足和扶手的前后进深。座面黄毯是能落脚的原版方块。','mouth')
    add('balcony','花球石栏',[4218.1,74.12,682.25],[4215.4,72.58,689.43],61,'东段转角有两重花球。栏心花叶据遗存照片比刻，转角背面作对称推补。','rail')
    add('wingtip','鹤翼与肩羽',[4195.742,80.451,679.8],[4199.683,78.862,689.32],44,'两片长翼从颈根向上抬起，短羽沿肩分排，铜面氧化程度为艺术处理。','wing')
    add('beak','喙间的铜杆',[4211.32,83.509,683.8],[4207.669,82.579,690.15],42,'喙端斜接横杆，黄绸的外沿搭在杆上。檐边挂饰的截面用三片薄玻璃交叠。','bird')
    add('canopy','一段黄绸',[4199.836,86.581,686.22],[4204.47,82.559,690.07],51,'从斜上方找椅背和横杆间的黄色窄带。绸面有略微的下垂，挑出深度依文字与全座比例推定。','silk')
    add('crestline','五组顶花',[4191.533,92.376,669.24],[4207.185,90.743,694.156],46,'顺着一层层檐线望过去，可见相邻两扇的折角、顶花透孔和瓶脚。','cornice')
    add('zenith','座后留身处',[4200.41,94.601,681.368],[4204.842,73.438,689.209],62,'俯看御座与折栏内的通道。由扶手侧面绕过去，就能看到在正面被遮住的屏心。','carve')
    add('court','望向远瀛观',[4176.303,118.64,733.442],[4204.5,78.5,634.5],77,'由石屏背后向北看。鹿犬池、两侧水塔和高处大水法依次与远瀛观对位。','seat')
    add('cross','自北回望',[4238.77,103.487,602.52],[4204.5,74.933,680.2],76,'从大水法东侧回望，石屏向北张开，藏在高墙前的御座正对长轴。','front')
    return out
def run():
    f=frames();assert len({r['key']for r in f})==32
    d=json.loads(model.read_text('utf8'));previews(d)
    quick='quick'in sys.argv
    dst=work/('preview'if quick else'album');dst.mkdir(exist_ok=True)
    partial=set(sys.argv[1:])-{'quick'}
    for i,r in enumerate(f):
        k=r['key']
        if partial and k not in partial:continue
        modes=['java','eve']
        if i<12 or k in ['court','cross','facade','stair','chair','balcony','shoulder','zenith','crestline','seat']:modes.append('plain')
        if k in ['facade','stair','chair','zenith','front','heart','shoulder']:modes+=list(variants)
        if k in ['carve','east','cap','west','cornice','balcony']:modes+=['wall']
        if k in ['wing','bird','wingtip','beak','canopy']:modes+=['chair','cloth']
        if quick:modes=['java']+(['wall']if k in ['stair','facade']else[])
        r['modes']=modes
        for mode in modes:
            check()
            x=mode=='plain';dark=mode=='eve'
            os.environ['YMY_ENTITIES']='0'if x else'1'
            os.environ['YMY_SCREEN_STUDY']=mode if mode in variants else ''
            light=(.563,.847,-.648)
            if k in ['court','seat','falls','crest','etower','wtower']:light=(-.53,.796,.619)
            if k in ['east','beak','cap','shoulder','foot']:light=(-.676,.561,-.596)
            file=dst/(k+'-'+mode+'.webp')
            res=(816,510)if quick else(1760,1100)
            render(file,r['eye'],r['aim'],*res,ss=1 if quick else 2,radius=226 if k in ('seat','front','court','cross')else 144,
                fov=r['fov'],ortho=r.get('ortho',0),sun=light if not dark else (-.77,.284,-.55),night=.73 if dark else .043,
                fog=.00028 if not dark else .00046,folder=CACHE/('grid'if x else'lettergrid'))
            with Image.open(file)as img:assert img.size==res
            print(i,k,mode,file.stat().st_size,flush=True)
    if not quick and not partial:
        save(work/'frames.json',f)
        print('PASS Screen',len(f),sum(len(r['modes'])for r in f))
if __name__=='__main__':run()
