"""用交付回读矩阵作图解和遮挡检查。观察束为瞄准点周围的二十七条线段。"""
from spires import *
from lionlens import shoot,eye
from PIL import Image
import csv
def get(k):return json.loads((work/(k+'.json')).read_text('utf8'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
    check()
    source=work/'readback.npy';mesh=get('mesh')
    assert sha(source)==mesh['raw']
    t=np.load(source,allow_pickle=False)
    assert t.shape==(8242,16)
    idx,b,g,m=t[:,:4].astype(int).T
    c,h=t[:,4:7],t[:,7:10]
    r=Rotation.from_quat(t[:,10:14]).as_matrix().transpose(0,2,1)
    colors=np.array([list(bytes.fromhex(palette[n][1])) for n in m])
    dest=work/'profiles';dest.mkdir(exist_ok=True)
    spec=[]
    def plate(key,az,tilt,center,span,dist,w,hgt,hide=(),z=0):
        check()
        p=(b//6==z)&~np.isin(g,hide)
        M=np.ascontiguousarray(np.column_stack([c[p],h[p],r[p].reshape((-1,9)),colors[p]*.795]),'d')
        im,idp=shoot(M,eye(az,tilt,center,span,w,hgt,dist),w,hgt,2,4)
        a=Image.alpha_composite(Image.new('RGBA',(w,hgt),(24,48,52,255)),Image.fromarray(im)).convert('RGB')
        file=dest/(key+'.webp')
        a.save(file,quality=95)
        spec.append(dict(key=key,eye=[az,tilt,center,span,dist],side=z,size=[w,hgt],sha=sha(file),
                        seen=int((idp>=0).sum()),rows=int(p.sum()),hidden=list(hide)))
        print(key,a.size,round((idp>=0).sum()/idp.size,3),flush=True)
    shell=range(10,17)
    for j,k in enumerate('we'):
        plate(k+'full',119 if not j else 61,8,[0,14.48,0],36,118,1210,1190,(),j)
        plate(k+'dry',117 if not j else 63,4,[0,14.29,0],32.3,141,714,1480,shell,j)
        plate(k+'fish',92 if not j else 88,6,[0,3.65,3.2],6.35,24,1080,748,shell,j)
    plate('flower',106,-3,[0,26.3,0],7,35,716,718,range(12,17))
    plate('tile',117,8,[0,14.16,.2],9.32,48,872,930,shell)
    plate('mouth',136,13,[3.1,5.0,3.1],4.93,20,940,842,shell)
    plate('lotus',124,4,[13.0,1.63,.1],4.3,10,1150,864,range(12,17))
    assert min(a['seen']for a in spec)>5000
    save(work/'profiles.json',spec)
    # 相对于池心的有向包围盒，先转换线段起点和方向，再求 t 的交集。只记瞄准点以前的水。
    delta=np.array([[x*.046,y*.058,z*.046]for x in range(-1,2) for y in range(-1,2) for z in range(-1,2)])
    survey=[]
    for pos in get('sightlines'):
        k=pos['key']
        a=int(k[0]=='e')
        use=(g>=12)&(b//6==a)
        origin=V(anchors[a*6])
        o=V(pos['eye'])-origin;v=V(pos['aim'])+delta-V(pos['eye'])
        start=np.einsum('ijk,ik->ij',r[use],o-c[use])
        d=np.einsum('ijk,lk->ilj',r[use],v)
        e0=(-h[use]-start)[:,None,:];e1=(h[use]-start)[:,None,:]
        d=np.where(np.abs(d)<1.e-13,1.e-13,d)
        t0=e0/d;t1=e1/d
        near=np.maximum(0.,np.minimum(t0,t1).max(axis=2))
        far=np.minimum(.994,np.maximum(t0,t1).min(axis=2))
        see=near<far;assert see.shape==(576,27),see.shape
        cover=[int(see[g[use]==part].any(axis=0).sum())for part in range(12,17)]
        f=work/'album'
        def pix(mode):
            with Image.open(f/(k+'-'+mode+'.webp'))as img:
                return np.asarray(img.convert('RGB'),dtype='int16')
        diff=np.max(abs(pix('java')-pix('dry')),axis=2)
        assert diff.shape==(1050,1680)
        survey.append(dict(key=k,fixed=pos['clear'],clear=int((~see.any(axis=0)).sum()),cover=cover,
              center=bool(see[:,13].any()),changed=int((diff>31).sum()),mid=int((diff[499:551,814:866]>31).sum())))
    save(work/'viewshed.json',survey)
    with (work/'管口复核.csv').open('w',encoding='utf-8-sig',newline='')as f:
        wr=csv.writer(f);wr.writerow(['池','序号','管列','脚心X','脚心Z','口高Y','直束终点Y','直束净高','实体数','依据'])
        for a,entry in enumerate(mesh['sides']):
            for q in entry['pipes']:
                wr.writerow(['西东'[a],q['id'],{8:'大管',32:'小管内圈',48:'小管外圈'}[q['ring']],q['foot'][0],q['foot'][2],q['mouth'][1],q['head'][1],round(q['head'][1]-q['mouth'][1],3),q['amount'],'数量按每池试读，点位及高度为推排'])
    print('PASS spire lenses',len(spec),len(survey),[s['key']for s in survey if s['center']])
if __name__=='__main__':main()
