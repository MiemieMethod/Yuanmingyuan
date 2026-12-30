"""同一件交付模型向两张实物照和北池铜版投影。保留手工标注和残差。"""
from fountainmesh import *
from fountainref import photo
from PIL import Image
from fishcamera import mesh,solve,render,view as project
from lionlens import shoot
from math import asin
def bytesOf(row):
    a=base64.b64decode(row['data'])
    assert abc(a)==row['digest']
    return np.frombuffer(a,'<f4').reshape(-1,12),np.frombuffer(a,'u1').reshape(-1,48)
def compare():
    check()
    doc=get(work/'scene.json')
    mat=np.load(work/'readback.npy')
    assert abc((work/'readback.npy').read_bytes())==doc['raw']
    fish=mat[mat[:,0]==0]
    assert len(fish)==3372
    _,_,_,_,_,keys=stone.realize()
    T=turn(pi/2).T;off=[0,0,keys['口心'][0]/50]
    O=((fish[:,3:6]-off)@T.T)*50
    S=fish[:,6:9]*100;A=T@Rotation.from_quat(fish[:,9:13]).as_matrix()
    m=fish[:,2].astype(int)
    P=stone.vertices(O,S,A).reshape(-1,3)
    M=mesh(m,O,S,A,stone.hues)
    results=[]
    for i,t in enumerate(stone.ref['sets']):
        sol=solve(t,P,keys)
        im,idx,ref=render(t,sol,M,3,6)
        h,w=idx.shape
        assert sol['silhouetteIoU']>=[.926,.875][i]
        assert max(x['distance'] for x in sol['points']if x['control'])<[4.1,15.1][i]
        dest=photo/(t['key']+'-model.webp')
        Image.fromarray(im).save(dest,'WEBP',quality=96,method=5)
        sol.update(key=t['key'],title=t['title'],w=w,h=h,outline=t['outline'],sha=abc(dest.read_bytes()))
        results.append(sol)
        print(t['key'],w,h,sol['silhouetteIoU'],round(max(p['distance']for p in sol['points']),2),flush=True)
    # 先用未贴雕饰的11格砌体外宽定比例，水平中心按水柱。不拿鱼、塔、花口去作二次拟合。
    ctrl=dict(axis=885,datum=738,span=[317,1473],dy=[620,856],units=11,depth=300.)
    scale=(1473-317)/11
    angle=asin((856-620)/(1473-317))
    lens=[-pi/2,angle,0.,300.,300.*scale,885.,738.,0.,2.5,0.]
    F,B=bytesOf(doc['mesh']['north'])
    k=B[:,43].astype(int);k[k>=210]-=210
    mask=(k!=28)&(k!=27)&(k!=26)
    a=Rotation.from_quat(F[:,6:10]).as_matrix()
    color=B[:,40:43].astype(float)*.795
    color[k==26]*=.86
    raw=np.column_stack([F[:,:6],a.transpose(0,2,1).reshape(-1,9),color])
    w,h=Image.open(photo/'bowl.webp').size
    img,ix=shoot(np.ascontiguousarray(raw),lens,w,h,2,4)
    dst=photo/'bowl-model.webp'
    Image.fromarray(img).save(dst,'WEBP',quality=96,method=5)
    # 画中左右按向南看。小塔前后位置配对不能从单幅画唯一确定，此处按水平次序列出。
    base=V(anchors[2]);points=[]
    q=[*lens[:4],scale,*lens[5:7]]
    def feature(name,p,actual,group):
        uv=project(q,np.array([V(p)-[0.,2.5,0.]])+V([82.5,43.5,0.]))[0]
        points.append(dict(k=name,actual=actual,found=tidy(uv),group=group,control=False,distance=float(np.linalg.norm(uv-actual))))
    v=doc['features']
    for label,r,u,x,y in [('下盘',1.415,4.016,727,1027),('中盘',.821,5.81,799,969),('冠盘',.654,6.884,818,951)]:
        py={'下盘':566,'中盘':388,'冠盘':275}[label]
        for i,(sign,pos)in enumerate([(1,x),(-1,y)]):
            feature(label+['左缘','右缘'][i],[r*sign,u,0],[pos,py],label)
    feature('东侧鱼口',V(v['fishes'][1])-base,[759,482],'鱼口')
    feature('西侧鱼口',V(v['fishes'][3])-base,[1011,474],'鱼口')
    feature('近鱼口',V(v['fishes'][2])-base,[882,517],'鱼口')
    for i,(point,pt)in enumerate(zip(sorted(v['towers'],key=lambda p:(-round(p[0],3),p[2])),[(827,329),(854,323),(911,323),(939,330)])):
        feature('小塔'+str(i+1),V(point)-base,pt,'小塔')
    feature('花口',[0.,7.493,0.],[885,214],'顶花')
    v=dict(key='bowl',title='北池铜版',w=w,h=h,lens=lens,parameters=ctrl,points=points,sha=abc(dst.read_bytes()))
    results.append(v)
    save(work/'align.json',results)
    print('PASS Xieqiqu comparison',len(points),[(p['k'],round(p['distance'],1))for p in points])
if __name__=='__main__':compare()
