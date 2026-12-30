"""按 34 个游戏站位和 8 个取景位绘制前后门、夹道和两侧方塔。"""
from baroqueeyes import *
from view import render
from PIL import Image
import os,sys
def run():
    f=json.loads((work/'sight.json').read_text('utf8'))
    assert len(f)==34 and [a['side'] for a in f]==[0]*17+[1]*17
    fields=(53,40,33,34,34,25,25,23,28,39,17,21,43,24,44,56,98)
    for i,t in enumerate(f):t['fov']=fields[i%17]
    for k,key in enumerate(('e','w')):
        s=1-k*2;x=4204.5+s*41;b=4204.5+s*49
        for code,title,eye,aim,deg,note in [
         ('view','门前仰看',[x-s*5.6,74.45,668.2],[x,80.62,684.5],51,'沿十级石阶向上看。冠心的贝壳下有一对大卷，券心下又有一对向内收的小卷。'),
         ('above','两门与弧道',[x-s*12.85,118.6,672.5],[x+s*3.5,73.65,695.6],64,'前门斜对池岸，背后石路拐向南墙的夹门。夹门另一侧通往泽兰堂。两道门之间高低有别。'),
         ('inside','穿夹门回望',[b-s*2.1,75.72,722.1],[b,76.17,708.5],86,'从泽兰堂方向向北，看到向内开的两扇门。门背的竖带、横枋和侧面由前面做法补出。'),
         ('pool','隔池辨位',[4204.5+s*37,95.6,648.2],[4204.5+s*32.1,76.4,687.5],57,'由池岸上空向南斜看，前门和方塔分列在御座外侧。此处用游戏透视，画面没有按铜版变形。')]:
            f.append(dict(key=key+'_'+code,title=title,side=k,eye=eye,aim=aim,fov=deg,note=note))
    dst=work/'album';dst.mkdir(exist_ok=True)
    quick='quick'in sys.argv
    if quick:dst=work/'check';dst.mkdir(exist_ok=True)
    for i in [*range(34,42),*range(34)]:
        t=f[i];t['files']={}
        if quick and i not in (36,37,40,41):continue
        t['modes']=['java','plain','eve']
        for mode in (['java'] if quick else t['modes']):
            check()
            plain=mode=='plain';dark=mode=='eve'
            os.environ['YMY_ENTITIES']='0' if plain else '1'
            os.environ['YMY_SCREEN_STUDY']=''
            light=((-1 if t['side'] else 1)*.51,.625,-.724)
            if t['key'].endswith('inside') or t['key'].endswith('leaves'):light=(.429,.59,.757)
            file=dst/(t['key']+'-'+mode+'.webp')
            res=(1480,1480) if i in (34,38) else (1440,960)
            if quick:res=tuple(round(q/3)for q in res)
            if not quick and 'resume' in sys.argv and file.is_file() and t['key']not in sys.argv:
                with Image.open(file)as im:assert im.size==res;im.load()
            else:
                render(file,t['eye'],t['aim'],*res,ss=1 if quick else 2,radius=202 if i>=34 else 127,threads=8,
                   fov=t['fov'],sun=light if not dark else (-.63,.27,-.72),night=.63 if dark else .024,
                   fog=.00024 if not dark else .00047,folder=CACHE/('grid' if plain else 'lettergrid'))
                with Image.open(file)as im:assert im.size==res;im.load()
            t['files'][mode]=hashlib.sha256(file.read_bytes()).hexdigest()
            print(i,t['key'],mode,file.stat().st_size,flush=True)
    if not quick:
        save(work/'frames.json',f)
        print('PASS Baroque',len(f),sum(len(r['modes']) for r in f))
if __name__=='__main__':run()
