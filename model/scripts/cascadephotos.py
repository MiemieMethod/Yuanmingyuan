"""同机位四读。站位直接来自游戏命令，近拍只用作比对，不列成可踏足的地面。"""
from cascadeeyes import *
from view import render
from PIL import Image
import os
variants={'dry':[],'mouth':[12],'lip':[13],'falls':[14,15]}
def previews(d):
    for k,water in variants.items():
        p={a:d[a]for a in ('anchors','colors')}
        p['rows']=[r for r in d['rows'] if r[1]<12 or r[1] in water]
        save(work/('draw-'+k+'.json'),p)
def frames():
    out=[]
    for t,w in zip(eyes(Volume(*bounds)),[77,14,22,16,16,24,37,20,77,36,68,53,23,23,72],strict=True):
        out.append(dict(**t,fov=w,actual=True,near=t['key']))
    def add(k,title,eye,aim,fov,note,near):
        out.append(dict(key=k,title=title,eye=eye,aim=aim,fov=fov,note=note,near=near,group='detail',cmd='/function ycascade:at/'+near,actual=False))
    add('main','铜版画的正面',[4204.5,88.6,661.1],[4204.5,88.57,605.5],62,'保持水平看上下两道卷端、柱花和壁心。远瀛观在背后，正面图未必如实画出远近遮挡。','court')
    add('pan','三处水法落在一线',[4221.8,112.64,726.298],[4204.5,79.452,634.5],87,'近处是双塔，鹿犬池在中间，石壁和狮首在远处。三组开关彼此独立。','court')
    add('lion','狮面与铜管',[4206.15,89.87,610.05],[4204.5,89.35,605.61],49,'额下斜眉合到鼻梁，耳后鬣毛卷起。吐水的管材与口型是推拟，不能从这幅画确定原物材质。','mouth')
    add('roll','卷首之内',[4217.1,94.14,621.36],[4209.14,94.25,607.41],33,'外圈缠枝退在后面，端花留在前，接卷的小花穗顺着龛口向下。','petal')
    add('crown','双卷托贝',[4204.19,103.16,620.12],[4204.5,103.9,606.35],41,'七瓣外扇、三枚内瓣和下端一双向内卷的圆口。背面形制未明。','crest')
    add('neck','长颈瓶与承托',[4183.73,96.25,619.961],[4189.5,96.13,606.47],58,'细看柱上一层小托、两道瓶足和瓶身贴花。柱上高瓶和侧边的小盆树在画中形态不同。','west')
    add('carve','下座反卷',[4220.16,78.41,622.335],[4215.86,77.06,609.101],62,'双反卷收在一朵花上方，石扇向底部摊开。前方可见鹿角喷出的细线。','low')
    add('fall','从狮口到池心',[4216.614,79.32,628.819],[4204.5,79.26,610.877],76,'斜看七级盘心逐层向池中伸出。水落到下一层才再次翻出。底盘前端直接落到池面。','profile')
    add('side','由东望西',[4228.02,80.64,618.877],[4204.5,79.634,611.12],74,'从东侧看各盘前伸和回转的宽度。这一方向缺少等高的原图，进深按承托与水面位置推定。','profile')
    add('bottom','水花与水面',[4198.81,71.177,624.258],[4203.9,70.984,616.951],55,'末盘中部比两角更靠前。水束末段落点一一核到原池水格。','water')
    add('high','正俯视叠盘',[4204.5,110.83,619.91],[4204.5,76.117,610.651],49,'上窄下宽的七道弧线顺着中轴展开。试试只留下盘口，从上向下数。','lip')
    add('back','北面素石',[4185.851,92.75,568.02],[4204.5,87.609,604.109],66,'由北向南看两根柱背和拱墙。背面的压条、石缝及厚度作了克制的推演，未添加没有依据的饰像。','rear')
    return out
def run():
    f=frames()
    assert len({r['key']for r in f})==27
    d=json.loads(model.read_text('utf8'));previews(d)
    quick='quick'in sys.argv
    dst=work/('preview'if quick else'album');dst.mkdir(exist_ok=True)
    partial=set(sys.argv[1:])-{'quick'}
    for i,r in enumerate(f):
        k=r['key']
        if partial and k not in partial:continue
        modes=['java','dry','plain','eve']+(['mouth','lip','falls']if k in ['court','main','lion','fall','side','high','profile','bottom']else[])
        if quick:modes=['java']+(['dry']if k in ['lion','fall','main','profile']else[])
        r['modes']=modes
        for mode in modes:
            check()
            x=mode=='plain';dark=mode=='eve'
            os.environ['YMY_ENTITIES']='0'if x else'1'
            os.environ['YMY_CASCADE_STUDY']=mode if mode in variants else ''
            light=(-.53,.796,.619)
            if k in ['back']:light=(.47,.62,-.78)
            if k in ['roll','carve','side','profile','fall']:light=(.664,.571,.616)
            file=dst/(k+'-'+mode+'.webp')
            res=(820,512)if quick else(1680,1050)
            render(file,r['eye'],r['aim'],*res,ss=1 if quick else 2,radius=246 if k in ('main','pan','side','high')else 170,
                fov=r['fov'],sun=light if not dark else (-.77,.29,-.46),night=.77 if dark else .08,
                fog=.00032 if not dark else .00059,folder=CACHE/('grid'if x else'lettergrid'))
            with Image.open(file)as img:assert img.size==res
            print(i,k,mode,file.stat().st_size,flush=True)
    if not quick and not partial:
        save(work/'frames.json',f)
        print('PASS Cascade',len(f),sum(len(r['modes'])for r in f))
if __name__=='__main__':run()
