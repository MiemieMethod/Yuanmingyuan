"""整园连通检查辨认贴墙木扇。另从本次交付回读台口、角门、内门和水槽。"""
from volume import *
import walk,json
from walkshape import Walkable,corners,catalog
from itertools import product

def paths():
    lib=walk.ctypes.CDLL(str(tmp/'inspect47.dll'))
    p=walk.p;f=walk.path_rules()
    size=0
    for facing,dy,half,(dx,dz),flip in product(('north','south','east','west'),(0,1),('bottom','top'),((1,0),(-1,0),(0,1),(0,-1)),(False,True)):
        g=np.zeros((5,19,5),dtype='u2')
        start=(2,69,2)
        end=(2+dx,69,2+dz)
        for x,y,z in (start,end):g[z,68-60,x]=sid('stone')
        value=sid('spruce_trapdoor[half='+half+',facing='+facing+',open=true]')
        g[2,9+dy,2]=value
        b=Walkable(g,0,0,60)
        ok=b.step(start,dx,dz)==end
        assert ok==(b.step(end,-dx,-dz)==start)
        goals=np.array([end,start]if flip else[start,end],'u4')
        cells=np.zeros(2,'u4')
        heights=np.zeros((5,5),'u1')
        labels=np.zeros((5,5),'u4')
        counts=np.zeros(100,'u4')
        n=lib.paths(p(g),5,19,5,60,p(f),p(goals),2,p(cells),p(labels),p(heights),p(counts),100,1)
        assert all(cells)and bool(cells[0]==cells[1])==ok and n==2-int(ok),(facing,dy,half,dx,dz,flip,ok,cells,n)
        size+=1
    return size

def run(src=None,tag=None):
    count=paths()
    boxes=[];tests=[]
    def cut(*bounds):
        x,y,z,X,Y,Z=bounds
        if src:g=Volume(*bounds,src,tag).grid
        else:g=region_box(x,z,X,Z,CACHE/'lettergrid')[:,y-LOW:Y-LOW,:].copy()
        boxes.append(dict(bounds=bounds,sha=hashlib.sha256(g.tobytes()).hexdigest()))
        w=Walkable(g,x,z,y)
        def val(u,v,b):return g[b-z,v-y,u-x]
        return w,val
    def checkpath(w,p,kind):
        route=w.line(p)
        assert w.reverse(route)
        tests.append(dict(k=kind,p=corners(route),length=len(route)-1))
    w,val=cut(1974,61,2275,2046,100,2316)
    # 两处南门均沿 z=2303 留净中缝，两侧木扇相向打开。北门仍为两格。
    for u,v,end in ((1988,2284,2285),(1988,2302,2304),(2008,2302,2304)):
        if end-v==2:
            assert all(NAME[val(u,y,v+1)]=='air' for y in (69,70,71))
            checkpath(w,[(u-1,69,v+1),(u+1,69,v+1)],'如意馆门心')
        for off,z in enumerate((v,end)):
            for y in (69,70,71):
                value=val(u,y,z)
                assert NAME[value]=='spruce_trapdoor' and PROP[value]['open']=='true'
                a=catalog()[value]
                assert len(a)==1 and a[0][5]-a[0][2]==.1875
                assert PROP[value]['facing']==('south'if off==0 else 'north')
            checkpath(w,[(u-1,69,z),(u+1,69,z)],'如意馆')
    start=(2021,70,2288);finish=(1992,69,2305)
    route=w.between(start,finish)
    assert route and w.reverse(route)
    tests.append(dict(k='两库',p=corners(route),length=len(route)-1))
    for u in (3808,3880):
        w,val=cut(u-6,60,3298,u+7,94,3312)
        for d in range(-2,3):
            for z in range(3302,3307):
                assert all(NAME[val(u+d,y,z)]=='air'for y in range(69,76-abs(d)))
                if 3303<=z<=3305:assert NAME[val(u+d,76,z)]!='air'
            checkpath(w,[(u+d,69,3301),(u+d,69,3308)],'绮春园')
    for u,d in ((1574,-1),(1602,1)):
        w,val=cut(u-4,60,1516,u+5,86,1525)
        assert NAME[val(u,65,1520)]=='water'
        for y in (66,67):
            assert NAME[val(u,y,1520)]=='air'and NAME[val(u+d,y,1520)]=='spruce_planks'
        assert NAME[val(u,68,1520)]!='air'
    data=dict(height=1.8,width=.6,cases=count,boxes=boxes,tests=tests)
    output=json.dumps(data,ensure_ascii=False,indent=1)
    if src:assert output==(audit/'gatepass.json').read_text('utf8')
    (audit/('gatepass-zip.json' if src else 'gatepass.json')).write_text(output,'utf8')
    print('PASS threshold',count,len(tests),len(route)-1,len(boxes),hashlib.sha256(output.encode('utf8')).hexdigest())
if __name__=='__main__':run(*sys.argv[1:])
