"""同机位四读。站位直接来自游戏命令，近拍只用作比对，不列成可踏足的地面。"""
from spireeyes import *
from view import render
from PIL import Image
import os
variants={'dry':[],'small':[12],'big':[13],'flower':[14],'spill':[15,16]}
def previews(d):
    for k,water in variants.items():
        p={a:d[a]for a in ('anchors','colors')}
        p['rows']=[r for r in d['rows'] if r[1]<12 or r[1] in water]
        save(work/('draw-'+k+'.json'),p)
def frames():
    out=[]
    for t,w in zip(eyes(Volume(*bounds)),[84,38,45,40,45,41,95,40,85,45,44,51,52,65,50,100],strict=True):
        out.append(dict(**t,fov=w,actual=True,near=t['key']))
    def add(k,title,eye,aim,fov,note,near):
        out.append(dict(key=k,title=title,eye=eye,aim=aim,fov=fov,note=note,near=near,group=near[0],cmd='/function yspire:at/'+near,actual=False))
    add('pan','双塔夹一池',[4204.5,120.5,732.5],[4204.5,75.25,631.5],87,'南望北。中央在后的是鹿犬池，左右方池略靠前。近景池栏与两侧障墙围成一座露天水剧场。','wview')
    add('main','东南望西塔',[4180.5,75.1,687.5],[4143.5,82.86,644.5],58,'从池东南侧回望。座、十层斜格和顶部花口从下向上渐收。','wview')
    add('rays','八道弧水',[4250.3,102.8,661.6],[4265.5,94.55,644.5],51,'花口朝八方跌水，取版画中可辨的花束轮廓。分股数与落点是模拟值。','etier')
    add('ring','两圈小管与八大管',[4143.5,138.,644.501],[4143.5,69.,644.5],55,'向下看西池。八十小管分两圈布置，八大管成四轴四隅。池底图旁的管位可逐个查询。','wlow')
    add('west','向东的鱼',[4145.7,72.96,655.1],[4143.5,72.74,648.18],60,'西座南面的鱼向右，卷尾在左。下方水纹和斜出的叶尖随石框收边。','wfish')
    add('east','向西的鱼',[4263.3,72.96,655.1],[4265.5,72.74,648.18],60,'东座南面的鱼向左。两座相向的处理取自大水法正面铜版。','efish')
    add('crest','角兽与挑沿',[4153.35,77.18,653.35],[4147.21,74.76,648.21],42,'一束水从挑角下的小口向外飞出，再垂直坠入池中。细部形制参照铜版作补配。','wlip')
    add('drop','一层一层向下',[4257.8,88.1,655.3],[4263.9,85.6,646.1],44,'斜格嵌入各层，四隅在下层挑沿附近收束。逐层喷溢见记述，具体水道未定。','etier')
    add('pipe','低管口近看',[4161.56,72.54,647.34],[4157.5,70.1,646.5],63,'白色莲托作小管，红铜莲瓣作大管，便于辨识。铜版无法给出每一管的颜色。','wlow')
    add('side','东池后望',[4288.6,116,674.1],[4265.5,84,644.5],72,'看清塔身、弧水与直水的高差。左右池同时安装，各自独立试水。','eview')
    return out
def run():
    f=frames()
    assert len({r['key']for r in f})==26
    d=json.loads(model.read_text('utf8'));previews(d)
    quick='quick'in sys.argv
    dst=work/('preview'if quick else'album');dst.mkdir(exist_ok=True)
    partial=set(sys.argv[1:])-{'quick'}
    for i,r in enumerate(f):
        k=r['key']
        if partial and k not in partial:continue
        modes=['java','dry','plain','eve']+(['small','big','flower','spill']if k in ['wview','eview','main','side','ring']else[])
        if quick:modes=['java']+(['dry']if k in ['west','east','wfish','efish','pipe']else[])
        r['modes']=modes
        for mode in modes:
            check()
            x=mode=='plain';dark=mode=='eve'
            os.environ['YMY_ENTITIES']='0'if x else'1'
            os.environ['YMY_SPIRE_STUDY']=mode if mode in variants else ''
            light=(-.41,.51,-.72)if r['group']=='w' else(.54,.52,-.68)
            if k in ('wback','eback','erim'):light=(.43,.62,.74)
            if k in ('wview','eview','main','pan','side','ring','egate'):light=(-.47,.68,.43)
            if k in ('wview','main'):light=(.71,.61,.41)
            if k in ('wfish','west','efish','east','crest','pipe','drop'):light=(.67,.51,.42) if r['group']=='w'else(-.67,.51,.42)
            file=dst/(k+'-'+mode+'.webp')
            res=(820,512)if quick else(1680,1050)
            render(file,r['eye'],r['aim'],*res,ss=1 if quick else 2,radius=246 if k in ('main','pan','side','ring')else 170,
                fov=r['fov'],sun=light if not dark else (-.77,.29,-.46),night=.77 if dark else .08,
                fog=.00032 if not dark else .00059,folder=CACHE/('grid'if x else'lettergrid'))
            with Image.open(file)as img:assert img.size==res
            print(i,k,mode,file.stat().st_size,flush=True)
    if not quick and not partial:
        save(work/'frames.json',f)
        print('PASS Spires',len(f),sum(len(r['modes'])for r in f))
if __name__=='__main__':run()
