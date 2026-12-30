"""按游戏实测站位画方塔与盆树，另留两张建筑关系图。"""
from obeliskeyes import *
from view import render
from PIL import Image
import os
def run():
    f=json.loads((work/'sight.json').read_text('utf8'))
    assert len(f)==24 and [a['side'] for a in f]==[0]*12+[1]*12
    fields=(91,94,44,39,36,56,32,28,37,52,40,62)
    for i,t in enumerate(f):
        t['fov']=fields[i%12];t['modes']=['java']
        if i%12 in (0,1,2,4,6,8,11):t['modes'].append('eve')
        if i%12 in (0,1,4,6,11):t['modes'].append('plain')
    f.extend([dict(key='court',title='隔阶相望',eye=[4204.5,78.4,638.5],aim=[4204.5,75,685],fov=73,note='由北望南，东塔在左，西塔在右。画面中央沿轴线依次是台阶、御座和五扇石屏。',modes=['java','plain','eve']),
              dict(key='high',title='两翼与洋门',eye=[4204.5,123.4,664.5],aim=[4204.5,70.5,688],fov=85,note='从北侧俯看。石屏两端外侧各有一座方塔，塔心相隔五十格。再向外才是通往泽兰堂的洋门。',modes=['java','plain','eve'])])
    dst=work/'album';dst.mkdir(exist_ok=True)
    quick='quick'in sys.argv
    if quick:dst=work/'check';dst.mkdir(exist_ok=True)
    for i,t in enumerate(f):
        if quick and i not in (0,1,4,6,8,9,11,24,25):continue
        t['files']={}
        for mode in (['java'] if quick else t['modes']):
            check()
            plain=mode=='plain';dark=mode=='eve'
            os.environ['YMY_ENTITIES']='0' if plain else '1'
            os.environ['YMY_SCREEN_STUDY']=''
            light=(-.525,.63,-.715)if t.get('side')==1 else(.487,.64,-.749)
            if i%12 in(11,)and i<24:light=(.535,.585,.693)
            file=dst/(t['key']+'-'+mode+'.webp')
            res=(720,450) if quick else (1440,900)
            if ('--front' in sys.argv and i not in (0,12)) or ('--ribbons' in sys.argv and i not in (1,13)):
                with Image.open(file)as im:assert im.size==res;im.load()
                t['files'][mode]=hashlib.sha256(file.read_bytes()).hexdigest()
                continue
            render(file,t['eye'],t['aim'],*res,ss=1 if quick else 2,radius=180 if i>=24 else 124,
                fov=t['fov'],sun=light if not dark else (-.66,.258,-.66),night=.68 if dark else .029,
                fog=.00026 if not dark else .00048,folder=CACHE/('grid' if plain else 'lettergrid'))
            with Image.open(file)as im:assert im.size==res;im.load()
            t['files'][mode]=hashlib.sha256(file.read_bytes()).hexdigest()
            print(i,t['key'],mode,file.stat().st_size,flush=True)
    if not quick:
        save(work/'frames.json',f)
        print('PASS Obelisk',len(f),sum(len(r['modes']) for r in f))
if __name__=='__main__':run()
