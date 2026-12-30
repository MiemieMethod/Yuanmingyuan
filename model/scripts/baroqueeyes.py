"""两条门径中的停留站位。从游戏坐标校验通路、脚下支承、碰撞及首交。"""
from baroque import *
from volume import Volume
import screeneyes as se,hunteyes as he,baroquefit as bf
from walkshape import Walkable,corners
bounds=[4139,60,654,4270,98,736]
entries=[
 ("low","柱脚",53,0,"看两墩石脚的五道收放。最下层向门洞与外沿挑出，脚下平台与末级石阶相接。"),
 ("leaf","叶穗",51,2,"外侧长带有两组相向的叶穗，细梗上点出小菱形。内侧窄带也有相应纹样。"),
 ("loop","扣环",51,3,"细看中央竖带的两个长框。收角处有短卷相扣，柱头下端收作小环。"),
 ("ledge","柱头",45,4,"三列壁柱各有小卷托头，其上向外逐层挑出。侧面延续口线，背面纹样从简。"),
 ("arch","双卷",47,6,"券面两条宽带在中间向下反卷。站在券前可以看见第二道夹门的上枋。"),
 ("small","券贝",40,6,"两卷上方还露出一枚小扇贝。贝肋有起伏，左右的短卷与上缘相接。"),
 ("niche","侧龛",45,7,"拱肩的上口成圆弧，扇贝一大一小相向，外框由宽往窄收。"),
 ("lace","斜格",41,8,"看两侧斜边小框。铜版能辨出格内交叉的线，实际进深和小格的尺寸推定。"),
 ("drip","垂片3",45,10,"檐下中间六片，两侧各六片沿弯檐垂下。每片中央另有花蒂和一滴叶尖。"),
 ("cornice","檐心",38,9,"檐心微垂，到两边转角处抬高。浅色线之下是一排短竖纹。"),
 ("rinceau","叶卷",19,11,"檐脊边有连续小卷，叶尖向高处翻起。迎面容易被檐遮住，可以换到斜侧看。"),
 ("crown","冠心",30,13,"正中贝壳上方有一对高卷。沿着贝壳下缘往外看，两翼短卷交叠。"),
 ("rear","后山花",77,14,"铜版只露出后方的起伏轮廓。此处把较远的山花放在南墙上，正中装饰和完整高度据可见部分推补。"),
 ("scroll","后山卷",78,14,"透过前门能见另一层翻卷和墙檐。两侧形制相参，中央被遮住。"),
 ("panel","夹门额",81,18,"额心在原图中被前门遮住，留素面，不题字。石色和框饰按邻近风格推拟。"),
 ("beam","夹门枋",83,17,"进门先看高台上的上枋。铜版透过前券只见一部分，门洞高度依图估计。"),
 ("leaves","外开扇",92,20,"转身向门后看上下两格。铜版中双扇近于合拢，这里向内打开方便通行。")
]
def routes(v):
    w=Walkable(v.grid,bounds[0],bounds[2],bounds[1]);out=[]
    records=json.loads((work.parent/'walk-all.json').read_text('utf8'))
    for k,j in enumerate([724,725]):
        rec=records[j-1]
        assert rec['no']==j
        p=[tuple(t)for t in rec['paths'][0]]
        assert list(reversed(p))==[tuple(t)for t in rec['paths'][1]]and len(set(p))==len(p) and len(p)==[133,149][k]
        assert w.reverse(p)
        for direction in (p,p[::-1]):
            for (x,y,z),q in zip(direction,direction[1:]):
                assert w.step((x,y,z),q[0]-x,q[2]-z)==q
                assert v.block(x,int(y-.25),z) not in ('grass_block','dirt','water','air','barrier')
        assert all(abs(a[1]-b[1])<=.5 for a,b in zip(p,p[1:]))
        assert sum(a[1]>b[1]for a,b in zip(p,p[1:]))==14
        assert sum(a[1]<b[1]for a,b in zip(p,p[1:]))==14
        assert p[58]==(OX+(1-2*k)*GX,DECK,DZ)
        assert p[90]==(OX+(1-2*k)*BX,TOP,BZ)
        out.append(dict(no=j,side=k,path=p,steps=len(p)-1,corners=corners(p),stops=[0,35,40,56,58,76,86,90,94,len(p)-1]))
    return out
def sight(v,both,test=False):
    he.bounds=bounds
    w=Walkable(v.grid,bounds[0],bounds[2],bounds[1]);img=he.clear(v.grid)
    H=se.whole()
    d=H[-1][se.keys.index('baroque')]
    assert d==json.loads(model.read_text('utf8')) and len(d['rows'])==9862
    F=d['features'];s=[]
    for k,rec in enumerate(both):
        side='ew'[k];path=rec['path']
        for i,(word,title,station,group,note)in enumerate(entries):
            typ=k if i<12 else k+2
            name=labels[typ];key=side+'_'+word;goal=name+title;aim=F[goal]
            if word=='low':aim=tidy(V(aim)+Y*.06)
            if word=='rear':aim=tidy(V(aim)-Y*.14)
            if word=='rinceau':
                # 从两路前端看向靠御座那一边的翘尾，在全体实物首交上选定。
                f=Facade();f.place(k)
                aim=tidy(f.world([(1-2*k)*6.052485,10.684356,1.589]))
            foot=path[station];x,y,z=foot
            room=next((h-t for t,h in w.at(x,z)if t==y),0.)
            e,p,q=he.pose(foot,aim)
            vis=he.visibility(img,e,aim)
            floor=v.block(x,int(y-.25),z)
            yaw,pitch=np.deg2rad([p,q])
            axis=V([-sin(yaw)*cos(pitch),-sin(pitch),cos(yaw)*cos(pitch)])
            tip=V(e)+axis*np.linalg.norm(V(aim)-e)
            r=se.solve(V(e),tip,H)
            ok=(room>=1.8 and floor not in ('air','water','barrier')and vis==27 and
                 r.get('model')=='baroque'and r.get('part')==name and r.get('item')==groups[group]and r['n']>=22 and abs(r['err'])<.48)
            if test:print(ok,key,station,x,y,z,vis,floor,r.get('item'),r['n'],r['err'])
            else:assert ok,(key,foot,vis,floor,room,r)
            s.append(dict(key=key,title=title,side=k,building=typ,name=name,foot=foot,aim=aim,eye=e,source=goal,floor=floor,clear=vis,
               walk=rec['no'],station=station,group=group,yaw=p,pitch=q,note=note,target=r,cmd='/function ygates:at/'+key))
    return s
if __name__=='__main__':
    v=Volume(*bounds)
    both=routes(v)
    test='test'in sys.argv
    q=sight(v,both,test)
    if not test:
        save(work/'sight.json',q);save(work/'path.json',both)
        print('PASS baroque poses',len(q),min(t['target']['n']for t in q),[p['steps']for p in both])
