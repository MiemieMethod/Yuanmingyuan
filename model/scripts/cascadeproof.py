"""铜犬、铜鹿和喷水的遮挡也需追到玩家站位，射线只测目标之前的相交。"""
from cascadelens import *
from cascadesave import folder
import csv
from collections import Counter
def main():
    check()
    hub=work.parent/'hunt'
    data=json.loads((hub/'scene.json').read_text('utf8'))
    assert sha(hub/'readback.npy')==data['raw']
    hunter=np.load(hub/'readback.npy',allow_pickle=False)
    assert hunter.shape==(8298,13)
    c,h,r,_,g,lv=readback()
    H=len(c)
    c=np.vstack([c+origin,hunter[:,3:6]+V(data['origin'])])
    h=np.vstack([h,hunter[:,6:9]])
    r=np.concatenate((r,Rotation.from_quat(hunter[:,9:13]).as_matrix().transpose(0,2,1)))
    kind=np.r_[np.where(g<12,0,1),np.where(hunter[:,0]<15,2,3)]
    idx=np.arange(len(c))
    def hit(o,aim):
        delta=V([[x*.121,y*.175,z*.105]for x in range(-2,3)for y in range(-2,3)for z in [0]])
        v=V(aim)+delta-V(o)
        start=np.einsum('ijk,ik->ij',r,V(o)-c)
        d=np.einsum('ijk,lk->ilj',r,v)
        e0=(-h-start)[:,None,:];e1=(h-start)[:,None,:]
        d=np.where(np.abs(d)<1.e-13,1.e-13,d)
        t0=e0/d;t1=e1/d
        near=np.maximum(0.,np.minimum(t0,t1).max(axis=2))
        far=np.minimum(.9999,np.maximum(t0,t1).min(axis=2))
        see=near<far
        dist=np.where(see,near,2.)
        candidate=np.argmin(dist,axis=0)
        first=np.where(np.min(dist,axis=0)<1.,kind[candidate],4)
        output=[int(np.sum(first==j))for j in range(5)]
        return dict(centermost=int(first[12]),nearest=output,blocked=int(np.count_nonzero((first==2)|(first==3))),
                    water=int(np.count_nonzero((first==1)|(first==3))))
    old=hit([4192.5,70.62,648.5],[4204.5,71.91,616.98])
    survey=[]
    for p in get('sightlines'):
        sight=hit(p['eye'],p['aim'])
        f=work/'album'
        def pix(mode):
            with Image.open(f/(p['key']+'-'+mode+'.webp'))as img:return np.asarray(img.convert('RGB'),dtype='int16')
        diff=np.max(abs(pix('java')-pix('dry')),axis=2)
        assert diff.shape==(1050,1680)
        survey.append(dict(key=p['key'],name=p['title'],clear=p['clear'],changed=int((diff>31).sum()),**sight))
        if p['key']=='water':
            assert old['nearest'][2]>=20 and sight['nearest'][2]==0 and sight['centermost']!=2,(old,sight)
    assert len(survey)==15 and all(a['clear']==27 for a in survey)
    save(work/'visibility.json',dict(old=old,views=survey))
    print('PASS visibility',old,[(v['key'],v['centermost'],v['blocked'])for v in survey],flush=True)
    with (work/'正面校点.csv').open('w',encoding='utf-8-sig',newline='')as f:
        wr=csv.writer(f);wr.writerow(['位置','原图裁幅横像素','原图裁幅纵像素','模型正射横像素','模型正射纵像素','对位差像素','正面全水首见构件序号','收水首见构件序号'])
        a,b=get('profiles')[:2]
        for row in get('fit')['marks']:
            k=row['label'];wr.writerow([k,*row['source'],*row['model'],row['px'],dict(a['tags'])[k]+1,dict(b['tags'])[k]+1])
    d=json.loads(model.read_text('utf8'))
    with (work/'落点与水束.csv').open('w',encoding='utf-8-sig',newline='')as f:
        wr=csv.writer(f);wr.writerow(['起始处','束序','接水处','起X','起Y','起Z','落X','落Y','落Z','性质'])
        for a in d['streams']:
            i=a['i']
            wr.writerow(['狮口'if not i else str(i)+'级',a['j']+1,str(i+1)+'级'if i<7 else'池水',*a['points'][0],*a['points'][-1],'水股数、级高和前伸量均为造型选择'])
if __name__=='__main__':main()
