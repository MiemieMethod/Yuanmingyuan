"""同一刻本内，两爪分开看。足端中心、雕饰外包络与石枋中心均列读数。"""
import json,hashlib,csv,itertools,math
from pathlib import Path
from obeliskbase import ROOT,work,check
import numpy as np
from scipy.spatial.transform import Rotation
def read(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def study():
    check()
    raw=work/'readback.npy'
    assert sha(raw)==read(work/'mesh.json')['raw']
    points=read(work/'overlay.json')
    V=np.load(raw,allow_pickle=False)
    assert V.shape==(9452,14)
    old=read(ROOT/'data/baroque57/camera.json')
    scale,depth,horizon,eye=old['solution']
    mid=np.mean([p[4] for p in old['tower']])
    assert len(old['tower'])==10 and not any('爪'in p[0]for p in old['tower'])
    def perspective(p):
        u,y,z=p['point']
        sc=scale/(1+(z-694.5)/depth)
        return np.array([mid-(u-4204.5)*sc,horizon+sc*(eye-y)])
    out=[]
    for k,camera in enumerate(points):
        s=camera['scale']
        a,h=np.deg2rad([camera['angle'],camera['pitch']])
        ca,sa,ch,sh=math.cos(a),math.sin(a),math.cos(h),math.sin(h)
        mat=np.array([[ca,0,-sa],[sa*sh,-ch,ca*sh]])
        focus=np.array(camera['focus'])
        def project(c):return camera['offset']+(c-focus)@mat.T*s
        p,q,foot=camera['points'][9:12]
        assert [pt['label']for pt in [p,q,foot]]==['向门前爪','向屏前爪','足下石枋']
        D=np.subtract(foot['project'],foot['source'])
        for i,t in enumerate([p,q]):
            # 局部横轴向西递增。东塔向门端为负，向屏端为正。
            sign=(k*2-1)*(1-2*i)
            xsel=sign*(V[:,4]-focus[0])
            ix=(V[:,1]==k)&(V[:,2]==5)&(V[:,6]>0)&(xsel>0)
            selected=V[ix]
            assert len(selected)>5
            vertices=np.array(list(itertools.product((-1,1),repeat=3)),float)
            rot=Rotation.from_quat(selected[:,10:14]).as_matrix()
            B=(vertices[None,:,:]*selected[:,None,7:10])@rot.transpose(0,2,1)+selected[:,None,4:7]
            C=B.reshape(-1,3)
            assert np.all(C[:,1]>=4.99999)
            J=project(C[C[:,1]<=5.31])
            n=np.argmax(sign*J[:,0])
            X=t['project'][0];xi=J[n,0]
            foot_xy=np.array(foot['source'])
            U=np.array(t['source'])
            G=perspective(t)-camera['rect'][:2]
            out.append(dict(name=['东塔','西塔'][k],kind=t['label'],src=t['source'],center=t['project'],adj=(np.array(t['project'])-D).tolist(),
                    profile=G.tolist(),distance=t['offset'],relative=np.linalg.norm(np.subtract(t['project'],U)-D),perspective=np.linalg.norm(G-U),box=J[n].tolist(),
                    paperSide=float(sign*(U[0]-foot_xy[0])),modelSide=float(sign*(X-foot['project'][0])),
                    modelEdge=float(sign*(xi-foot['project'][0])),n=len(selected)))
        r=out[-2:]
        print('CLAW',k,sum(t['paperSide']for t in r),sum(t['modelSide']for t in r),sum(t['modelEdge']for t in r),[(t['kind'],round(t['relative'],3),round(t['perspective'],3),t['n']) for t in r])
    file=work/'方塔前爪与座枋.csv'
    with file.open('w',encoding='utf-8-sig',newline='')as target:
        t=csv.writer(target)
        t.writerow('方位 部位 资料号 文件页 原刻X 原刻Y 整塔投影X 整塔投影Y 依座枋复位X 依座枋复位Y 正面透视X 正面透视Y 整塔投影距离 局部距离 透视距离 爪尖投影边缘X 爪尖投影边缘Y 原刻横距 模型中心横距 模型外缘横距 前爪构件数'.split())
        for v in out:
            t.writerow([v['name'],v['kind'],200,19,*[round(float(x),4)for x in (*v['src'],*v['center'],*v['adj'],*v['profile'],v['distance'],v['relative'],v['perspective'],*v['box'],v['paperSide'],v['modelSide'],v['modelEdge'])],v['n']])
    print('PASS Foot 4',sha(file))
    return out
if __name__=='__main__':study()
