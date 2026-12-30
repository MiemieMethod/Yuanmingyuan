"""按五条实走路径复核门槛和跨度，制备上北的屋面总平面。"""
from ironwork import *
import view
def plan():
    tracks=json.loads((work.parent/'walk-all.json').read_text('utf8'))
    ways=[]
    for no in [161,171,172,173,174]:
        t=tracks[no-1]
        D=t['paths'][0]
        assert t['no']==no and t['steps']==len(D)-1 and D==t['paths'][1][::-1]and not any(t['jumps'])
        assert all(3510<=x<3690 and 585<=z<711 for x,y,z in D)
        cross=[i for i,(x,y,z)in enumerate(D)if x==3590 and 645<=z<=651]
        assert cross=={161:[106],172:[90]}.get(no,[])
        t['cross']=cross
        del t['paths'][1]
        ways.append(t)
    dest=work/'photos'/'区位.webp'
    os.environ['YMY_GATE_ANGLE']='90'
    view.render(dest,[3600,216,648.001],[3600,69,648],1980,1386,ortho=180,ss=2,fog=0.,radius=235,threads=12,folder=CACHE/'lettergrid')
    (work/'五路.json').write_text(json.dumps(ways,ensure_ascii=False,separators=(',',':')),'utf8')
    print('PASS 5 tracks',sum(t['steps']for t in ways))
if __name__=='__main__':plan()
