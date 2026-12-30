"""在已校对的存档方块上，以同机位比较原版细件与总装整格。"""
from fountain import *
from view import render
from PIL import Image
import os
def frames():
    points=json.loads((work/'program.json').read_text('utf8'))['stations']
    specs=[]
    widths=[77,13.5,15.0,23,58,32,69,61,76,49,43,57]
    for pt,width in zip(points,widths):
        tag=pt['key']
        specs.append(dict(key=tag,title=pt['title'],eye=pt['eye'],aim=pt['aim'],fov=width,note=pt['note'],cmd=tag,kind=pt['group'],actual=True))
    def add(key,title,e,a,w,kind,note,cmd):
        specs.append(dict(key=key,title=title,eye=e,aim=a,fov=w,note=note,cmd=cmd,kind=kind,actual=False))
    add('court','楼前两翼',[3539.5,104.5,830.5],[3500.5,78.8,743.5],69,'s','南岸河栏居前，楼下两道弧廊合抱水池。看台阶底部如何向外展开。','river')
    add('floral','池口与台阶',[3500.5,126.,776.6],[3500.5,69,772.5],71,'s','向下看石鱼和前池的南北轴线。池耳、外瓣和正南的凹口取自平面折线。','tail')
    add('body','翻尾鱼侧影',[3506.62,70.95,770.588],[3501.5,69.953,770.31],43.4,'s','从东侧能看到胸鳍下垂，下腹的最宽处连两侧鳍。水柱从鱼口中央穿出。','flank')
    add('fin','仰口与鳃盖',[3504.05,71.47,773.56],[3501.51,70.087,770.98],36.7,'s','口边向内收出一道暗线。眼眉、下唇与鳃的分界来自近照，纹理明暗为方块近似。','fish')
    add('north-high','北池与阶下门',[3500.5,80.89,605.0],[3500.5,73.07,648.5],30.4,'n','轴线和第二幅铜版同向。图上近似等高的望柱，按四个转角分列。','print')
    add('noble','方肩与垂花',[3488.5,77.41,634.4],[3500.5,73.92,648.5],63,'n','池口在四个主方向出圆瓣。方角外的三根望柱以垂花相接，正对四轴留空。','brace')
    add('stack','一鱼一塔',[3496.,74.,641.4],[3500.5,73.979,648.5],35.5,'n','下盘有四鱼压角。四座小塔立在中盘，水从冠盘外侧掠下。','lobe')
    add('petal','顶花与冠盘',[3502.86,77.055,644.16],[3500.5,75.721,648.5],34.56,'n','最上层花口上仰。两侧细水出自中盘小塔。顶部回落的四缕水用来表现铜版的主喷。','finial')
    add('arc','穿阶下门',[3500.5,71.441,680.5],[3500.5,75.83,703.5],71,'w','台阶之间有进楼的通门。旧照可校核门洞，室内行路由本次复原安排。','door')
    add('landing','上台回望',[3498.5,80.62,699.5],[3500.5,72.95,648.5],44,'w','从走过的平台回看北池。主楼北侧阶梯中分，水法在视野正中。','inner')
    return specs
def run():
    f=frames()
    assert len({r['key']for r in f})==22
    out=work/'album'
    out.mkdir(exist_ok=True)
    preview='quick'in sys.argv
    for j,r in enumerate(f):
        if len(sys.argv)>1 and 'quick'not in sys.argv and r['key']not in sys.argv:continue
        for mode in (['quick']if preview else['java','plain','eve']):
            check()
            x=mode=='plain'
            os.environ['YMY_ENTITIES']='0' if x else '1'
            dst=(ROOT/'tmp/fountain49' if preview else out)/(r['key']+'-'+mode+'.webp')
            dark=mode=='eve'
            s=(.57,.753,-.69)if r['kind']=='n'else(.625,.87,.512)
            res=(760,475)if preview else(1680,1050)
            render(dst,r['eye'],r['aim'],*res,ss=1 if preview else 2,radius=242 if r['actual'] else 318,
                fov=r['fov'],sun=s if not dark else (-.77,.29,-.46),night=.765 if dark else 0.,
                fog=.00029 if not dark else .00064,folder=CACHE/('grid'if x else'lettergrid'))
            with Image.open(dst)as img:assert img.size==res
            print(j,r['key'],mode,dst.stat().st_size,flush=True)
    if not preview:
        save(work/'frames.json',f)
        print('PASS Xieqiqu views',len(f))
if __name__=='__main__':run()
