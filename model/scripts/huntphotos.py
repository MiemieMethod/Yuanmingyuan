"""鹿犬池十五处落脚与九处高视、侧视。同一相机核对原版细件与总装整格。"""
from hunt import *
from view import render
from hunteyes import rows,bounds,Volume
from PIL import Image
import os
def frames():
    points=rows(Volume(*bounds),json.loads((reference/'spots.json').read_text('utf8')))
    specs=[]
    widths=[97,122,66,44,43,86,39,46,48,50,46,71,39,101,96]
    for pt,width in zip(points,widths):
        tag=pt['key']
        specs.append(dict(key=tag,title=pt['title'],eye=pt['eye'],aim=pt['aim'],fov=width,note=pt['note'],cmd=tag,kind=pt['group'],actual=True))
    def add(key,title,e,a,w,kind,note,cmd):
        specs.append(dict(key=key,title=title,eye=e,aim=a,fov=w,note=note,cmd=cmd,kind=kind,actual=False))
    add('plate','铜版取向',[4204.5,107.8,705.5],[4204.5,79,616.2],110,'t','从南向北对中轴看两塔、叠瀑和背后的远瀛观。画师能同时照顾近池和远楼，这里的透视由单一机位决定。','wall')
    add('height','十三座俯看',[4204.5,149.,632.6],[4204.5,69,626.5],68,'p','池南缘内凹，两端收圆。图七十三中的小矩形分成前后几排，石鱼在它们以北。','pool')
    add('rack','双角分流',[4194.2,81.35,639.47],[4204.5,80.74,628.55],55,'p','从西南侧看八条水束如何从角尖分出。朝前的角枝偏低，另两枝向后挑高，分叉细节取意铜版。','stag')
    add('breast','侧看鹿胸',[4213.3,74.2,636.15],[4204.53,76.65,628.4],79,'p','铜鹿面朝观水法。十犬向鹿身喷水，鹿嘴处留空。贴近胸腹的水花掠过铜色表面。','stag')
    add('rush','犬首与颈圈',[4193.32,72.8,640.1],[4189.77,73.65,635.574],47,'p','金色颈圈与垂耳分开。口鼻上扬，水束离口后抬升，接触鹿身便止。颈圈用色及纹饰推拟。','west')
    add('wings','五犬错列',[4183.8,84.8,645.4],[4192.26,71.4,630.6],75,'p','由西南角向下看，前后错开的五只犬跨在水上石座。伸腿、屈腿和卷尾改变了侧影。','west')
    add('curl','颈背与尾环',[4232.2,72.7,640.45],[4232.6,72.98,630.54],71,'p','靠东的长颈兽与对岸成双。石座上的尾部蜷成一圈，身体向池心展开。两兽的物种未定。','eastbank')
    add('scale','鳃盖与尾孔',[4241.74,71.16,613.35],[4239.12,70.53,611.67],56,'f','俯看石鱼背鳞和盘尾。实物长一百二十六厘米，按每米两格折算为二点五二格。纹路和空隙为近似。','eastfish')
    add('fan','塔顶八向',[4240.4,103.2,672.23],[4265.5,84.45,644.4],91,'t','水塔各十三层。塔顶八向喷水依铜版概括。池底另列八大管、八十小管，数目见资料一五二与五七〇。','easttower')
    return specs
def run():
    f=frames()
    assert len({r['key']for r in f})==24
    out=work/'album'
    out.mkdir(exist_ok=True)
    preview='quick'in sys.argv
    for j,r in enumerate(f):
        if set(sys.argv[1:])-{'quick'} and r['key']not in sys.argv:continue
        for mode in (['quick']if preview else['java','plain','eve']):
            check()
            x=mode=='plain'
            os.environ['YMY_ENTITIES']='0' if x else '1'
            dst=(ROOT/'tmp/hunt50' if preview else out)/(r['key']+'-'+mode+'.webp')
            dark=mode=='eve'
            s=(-.57,.83,.58)if r['key'].startswith('west')or r['key']=='rack'else(.55,.89,.53)
            if r['kind']=='f':s=(.62,.64,-.68)if r['key']=='westfish'else(-.62,.64,-.68)
            res=(760,475)if preview else(1680,1050)
            render(dst,r['eye'],r['aim'],*res,ss=1 if preview else 2,radius=242 if r['actual'] else 318,
                fov=r['fov'],sun=s if not dark else (-.77,.29,-.46),night=.765 if dark else 0.,
                fog=.00029 if not dark else .00064,folder=CACHE/('grid'if x else'lettergrid'))
            with Image.open(dst)as img:assert img.size==res
            print(j,r['key'],mode,dst.stat().st_size,flush=True)
    if not preview:
        save(work/'frames.json',f)
        print('PASS Dashuifa views',len(f))
if __name__=='__main__':run()
