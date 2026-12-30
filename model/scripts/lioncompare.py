from lionlens import *
entries=[
      ('test',0,relic(),1036,1040),('male',0,eye(90,3,[0,2.52,0],5.92,870,980),870,980),
      ('female',1,eye(107,9,[0,2.52,0],5.95,870,980),870,980),
      ('rear',1,eye(-74,11,[0,2.51,0],6.12,870,980),870,980),
      ('ball',0,eye(41,12,[-.5,1.89,1.24],2.47,990,820,5),990,820),
      ('baby',1,eye(114,9,[.6,1.78,1.22],1.85,990,820,4),990,820),
      ('head',0,eye(63,-12,[0,4.12,.36],2.463,990,948,5),990,948)]

def proof():
    check()
    # 旧照选区、正反面、两处足下、头部。重新计算包络证明，另对七组射线复算投影。
    from lionreduce import refine
    from lioncamera import candidates,projection,ref,corners
    from liontrace import trace
    one=assemble(raw=True)
    two=assemble()
    assert two==json.loads(model.read_text('utf8'))
    assert refine(one,'assemblies',13)==json.loads((reference/'reduce.json').read_text('utf8'))
    lens=relic()
    attempts=candidates()
    assert attempts[0]['stats'][:7]==lens[:7]
    controls=np.vstack([corners(W,D,0),corners(W,D,.148),corners(WT,DT,.4665),corners(WT,DT,L),two['features'][0]['crown']])
    uv=projection(lens,controls)
    err=np.linalg.norm(uv-ref,axis=1)
    anchor=np.array(two['anchors'][0])
    az,tilt,roll,radius,focus,ox,oy=lens[:7]
    normal=np.array([math.cos(az)*math.cos(tilt),-math.sin(tilt),-math.sin(az)*math.cos(tilt)])
    target=anchor+np.array(lens[7:])
    camera=target-normal*radius
    shift=tidy([camera[0],camera[1]-1.62,camera[2],math.degrees(math.atan2(-normal[0],normal[2])),math.degrees(tilt)])
    shots=[]
    for k,b,view,w,h in entries:
        check()
        before,i=shoot(mesh(one,b),view,w,h,1,4)
        after,j=shoot(mesh(two,b),view,w,h,1,4)
        assert np.array_equal(before,after),k
        same=int(np.sum(i>=0))
        shots.append(dict(id=k,sample=[w,h],lens=tidy(view),hit=same,sha=hashlib.sha256(after.tobytes()).hexdigest()))
        print('matched',k,same,flush=True)
        if k=='test':
            measured=[]
            for y,l,r in trace:
                u,v=np.where(j[y]>=0)[0][[0,-1]]
                measured.append([int(q)for q in (y,l,r,u,v,u-l,v-r)])
            a=np.array(measured)[:,5:]
            edge=dict(lines=measured,absolute=float(np.abs(a).mean()),worst=int(np.abs(a).max()),rms=float(np.sqrt(np.mean(a*a))))
    assert len(shots)==7 and sum(t['hit']for t in shots)>3430000
    assert edge['absolute']<=4.1 and edge['worst']<=10
    # 耳、爪、球等为手工标记，不参与相机求解。对照片中不清楚的部位保留读数范围。
    src={'westTip':[365,895,10],'southTip':[787,899,11],'bell':[689,539,19],
        'ball':[636,694,16],'raised':[636,623,16],'eye-1':[630,234,15],
        'ear-1':[524,165,25],'nose':[704,278,17],'chin':[641,371,14]}
    single=[]
    for k,(x,y,d)in src.items():
        pos=two['features'][0][k]
        u,v=projection(lens,[pos])[0]
        single.append([k,x,y,d,*tidy([u,v,math.hypot(u-x,v-y)])])
    report=dict(image=[1036,1040],lens=lens,eye=tidy(camera),target=tidy(target),standing=shift,trials=attempts,checks=single,
        model=dict(xyz=controls.tolist(),uv=uv.tolist(),reference=ref.tolist(),error=err.tolist(),rms=float(np.sqrt(np.mean(err**2))),worst=float(err.max())),
        trace=edge,proof=shots,raw=len(one['rows']),count=len(two['rows']))
    assert report['model']['rms']<4.5
    save(work/'compare.json',report)
    print('camera',shift,'rms',report['model']['rms'],'peak',report['model']['worst'],'trace',edge['absolute'],flush=True)
    pic,ids=shoot(mesh(two,0),lens,1036,1040,6,8)
    Image.fromarray(pic).save(work/'east.webp',lossless=True,exact=True,method=5)
    assert np.array_equal(np.asarray(Image.open(work/'east.webp').convert('RGBA')),pic)
if __name__=='__main__':proof()
