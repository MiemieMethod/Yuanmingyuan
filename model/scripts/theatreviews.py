import sys,os,json
from cloudchair import *
import view
def paint_one(key,eye,target,angle=81,phase=None,width=624,height=350,ss=1,prefix='test',day=0,sun=(.55,.92,-.34),radius=160,old=False):
    check()
    directory=work/prefix
    directory.mkdir(exist_ok=True,parents=True)
    if phase is not None:os.environ['YMY_CHAIR']=str(phase)
    else:os.environ.pop('YMY_CHAIR',None)
    targetfolder=CACHE/'lettergrid' if not old else CACHE.parent/'stage41/grid'
    file=directory/(str(key)+'.webp')
    view.render(file,eye,target,w=width,h=height,threads=10,ss=ss,folder=targetfolder,fov=angle,night=day,sun=sun,radius=radius)
    print(key,file.stat().st_size,flush=True)
def spots():
    route=json.loads((audit/'walk-all.json').read_text('utf8'))
    out=[]
    for i,(name,r,x,z,aim,msg,*phase) in enumerate(json.loads((ROOT/'data/playhouse42.json').read_text('utf8'))):
        path=route[r-1]['paths'][0]
        foot=[p for p in path if p[0]==x and p[2]==z and (i!=5 or p[1]==88)]
        assert len(foot)==1,(name,foot)
        x,y,z=foot[0]
        eye=[x+.5,y+1.62,z+.5]
        dx,dy,dz=np.array(aim)-eye
        assert dx or dz
        yaw=round(float(np.degrees(np.arctan2(-dx,dz))),3)
        pitch=round(float(np.degrees(np.arctan2(-dy,np.hypot(dx,dz)))),3)
        out.append(dict(label=name,route=r,step=path.index(foot[0]),feet=foot[0],eye=eye,aim=aim,caption=msg,phase=phase[0]if phase else None,yaw=yaw,pitch=pitch))
    return out
if __name__=='__main__':
    for i,q in enumerate(spots(),1):
        if len(sys.argv)>1 and str(i)not in sys.argv[1:]:continue
        paint_one(i,q['eye'],q['aim'],79,q['phase'])
    if len(sys.argv)<2:
        paint_one('25',[1932.5,72.6,1330.8],[1932.5,72.55,1334.5],60,3,1000,760,2)
        paint_one('26',[1929.6,89.96,1337.36],[1932.5,90.5,1333.5],83,0,1000,740,2)
        paint_one('27',[1933.9,90.7,1325.1],[1932.5,89.55,1328.5],78,0,1000,740,2)
