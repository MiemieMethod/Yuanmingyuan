"""逐扇校平旧照，正射复读实体，保留铜版与首版细部作旁证。"""
from screenmesh import *
from cascadelens import shoot
from PIL import Image
def getfile(n):return get(work/(n+'.json'))
def sha(f):return abc(f.read_bytes())
def readback():
    source=work/'readback.npy'
    assert sha(source)==getfile('mesh')['raw']
    t=np.load(source,allow_pickle=False)
    assert t.shape==(14303 if int(CACHE.name[5:])>=70 else 14289 if (CACHE/'tablets/urn.json').exists()else 14431,14)
    idx,b,g,m=t[:,:4].astype(int).T
    c,h=t[:,4:7],t[:,7:10]
    r=Rotation.from_quat(t[:,10:14]).as_matrix().transpose(0,2,1)
    colors=np.array([list(bytes.fromhex(shades[n][1]))for n in m])
    return c,h,r,colors,g,b
def hom(corners):
    # 取各扇内框四角，左上、右上、右下、左下。
    c=[];v=[]
    for (x,y),(u,w) in zip(corners,[[-2.066,13.475],[2.066,13.475],[2.066,2.635],[-2.066,2.635]]):
        c.extend([[x,y,1,0,0,0,-x*u,-y*u],[0,0,0,x,y,1,-x*w,-y*w]]);v.extend([u,w])
    return np.r_[np.linalg.solve(c,v),1].reshape(3,3)
def apply(M,p):
    t=M@V([*p,1]);return t[:2]/t[2]
def rect(d,M,w,h):
    p=work/'plates'/(d+'.webp')
    rec=next(t for t in getfile('sources')if t['key']==d)
    assert rec['web']==sha(p)and rec['sizes']==[rec['rect'][j+2]-rec['rect'][j]for j in range(2)]
    im=Image.open(p).convert('RGB')
    t=np.linalg.inv(M);t/=t[2,2]
    return im.transform((w,h),Image.Transform.PERSPECTIVE,t.ravel()[:8],resample=Image.Resampling.BICUBIC)
def main():
    c,h,r,colors,g,b=readback()
    dest=work/'profiles';dest.mkdir(exist_ok=True)
    spec=[];study=[]
    def plate(key,az,tilt,center,span,w,hgt,P=(),change=None,quality=2,bg=(27,45,49,255)):
        check()
        p=np.isin(b,P)if P else np.ones(len(b),'?')
        C=c[p];R=r[p]
        if change is not None:
            O,A=change;C=(C-O)@A;R=R@A
        M=np.ascontiguousarray(np.column_stack([C,h[p],R.reshape((-1,9)),colors[p]*.735]),'d')
        lens=[az*pi/180,tilt*pi/180,0.,110.,hgt/span,w*.5,hgt*.5,*center]
        im,idp=shoot(M,lens,w,hgt,quality,4)
        a=Image.alpha_composite(Image.new('RGBA',(w,hgt),bg),Image.fromarray(im)).convert('RGB')
        file=dest/(key+'.webp')
        a.save(file,quality=96,method=5)
        item=dict(key=key,lens=lens,size=[w,hgt],sha=sha(file),seen=int((idp>=0).sum()),rows=int(p.sum()),parts=list(P))
        spec.append(item)
        print(key,a.size,round((idp>=0).sum()/idp.size,3),flush=True)
        return np.where(idp<0,-1,np.flatnonzero(p)[idp])
    d=get(model)
    W,H=496,1302;scale=H/10.84
    axis=np.array([[scale,0,W*.5],[0,-scale,H*.5+scale*8.055],[0,0,1.]])
    prev=Path('data/screen54')
    earlier=get(prev/'prior.json')
    for k,rec in enumerate(d['reliefs']):
        assert k==rec['side']==earlier[k]['side'] and rec['ref']=='gamb'
        # 铜版与中扇另裁影像仍作比对图。原位取点取自五块独立校平的甘博旧影。
        other=earlier[k]['source'];corner2=earlier[k]['corners']
        m2=axis@hom(corner2)
        img=dest/f'ref{k}.webp'
        rect(other,m2,W,H).save(img,quality=98,method=5)
        prior=prev/f'prev{k}.webp'
        assert sha(prior)==earlier[k]['sha']
        (dest/prior.name).write_bytes(prior.read_bytes())
        corners=rec['corners'];M=hom(corners);matrix=axis@M
        assert np.max(abs(M-V(rec['transform'])))<.00000000001
        O,A=plane(k);O=V(O)
        ind=plate('stone'+str(k),90,0,[0,8.055,0],10.84,W,H,[k],(O,A),3)
        L=np.flatnonzero(b==k)
        C=(c[L]-O)@A;R=r[L]@A
        # 在解码后的 OBB 上求每条平行视线最先遇到的实体表面。额外记录距衬板的出挑。
        D=R[:,:,2]
        def cast(x,y):
            start=(R@(V([x,y,0])-C)[...,None]).squeeze(-1)
            along=abs(D)>1.e-10
            mask=np.all(along|(abs(start)<=h[L]+.00000007),axis=1)
            frac=np.where(along,D,1.)
            a=(h[L]-start)/frac;e=(-h[L]-start)/frac
            lo=np.max(np.where(along,np.minimum(a,e),-np.inf),axis=1)
            hi=np.min(np.where(along,np.maximum(a,e),np.inf),axis=1)
            hit=mask&(lo<=hi+.00000004)
            assert hit.any()
            i=int(np.argmax(np.where(hit,hi,-np.inf)))
            return int(L[i]),float(hi[i])
        points=[]
        for num,(name,uv,control)in enumerate(rec['anchors']+rec['detail']):
            major=num<len(rec['anchors'])
            q=apply(M,uv);raw=apply(matrix,uv)
            expected=A.T@(B.T@(V(control)-origin)-O)
            gap=float(np.linalg.norm(q-expected[:2]))
            assert gap<.000002
            x,y=np.floor(raw).astype(int)
            j,edge=cast(*q)
            assert b[j]==k
            if g[j]!=[6,7,8,7,6][k]:
                raise AssertionError((k,name,uv,j,int(g[j]),raw,edge))
            # 精确射线与正射图像的最近像素各自独立复查。边缘像素可能切到相邻构件。
            ix=int(ind[y,x]);assert ix>=0 and b[ix]==k and g[ix] in (6,7,8),(k,name,x,y,ix,g[ix])
            dot=V([*q,edge]);world=origin+B@(O+A@dot)
            local=A.T@(B.T@(world-origin)-O)
            assert np.max(abs(dot-local))<.00000001
            assert edge>1.46 and edge<2.2
            label='下束交点' if k in (0,4) and name=='长管交点' else name
            # 不将铜版与旧影里难以确认为同一件的器物相减。
            pos=apply(axis,local[:2])
            points.append(dict(label=label,major=major,plate=uv,model=tidy(pos),ref=tidy(raw),
                       world=tidy(world),gap=round(gap,8),projection=round(edge-1.46,6),
                       index=j,group=int(g[j]),pixelIndex=ix,delta=round(np.linalg.norm(raw-[x+.5,y+.5])/scale,7)))
        assert len(points)==[10,13,10,13,10][k]
        study.append(dict(key=k,title=labels[k],source='gamb',used=rec['ref'],corners=corners,warp=np.round(matrix,12).tolist(),
                     compare=dict(source=other,corners=corner2,warp=np.round(m2,12).tolist()),
                     prev=earlier[k]['sha'],sha=sha(img),points=points,size=[W,H],scale=scale,sourceCount=int(np.sum(b==k)),
                     relief=int(np.sum((b==k)&np.isin(g,[6,7,8])))))
    assert sum(len(q['points'])for q in study)==56
    assert sum(x['major']for q in study for x in q['points'])==19
    save(work/'panels.json',study)
    if 'test'in sys.argv:return
    plate('all',90,0,[0,10.9,1.5],26.56,1824,1056)
    plate('sides',90,0,[0,11.65,1.5],25.84,1824,1056,list(range(5)))
    plate('seat',90,0,[0,6.85,8],14.82,1418,1296,list(range(7,13)))
    plate('arm',65,12,[-4.175,3.04,9.6],5.83,1240,966,[9,10,12])
    plate('leaf',103,8,[0,1.246,10.576],3.39,1280,713,[9,10,12])
    plate('rail',76,10,[-11.31,2.445,6.344],7.72,1360,851,[5])
    plate('bird',72,7,[-4.437,8.451,7.09],9.319,973,1220,[7])
    plate('silk',110,29,[0,11.58,6.01],5.085,1378,869,[7,8,10,11])
    plate('roof',81,6,[0,19.919,1.62],8.812,1378,892,[1,2,3])
    plate('profile',10,12,[1,9.14,4.131],26.24,1024,1240)
    plate('plan',90,90,[0,0,6.03],24.41,1824,968)
    assert min(q['seen']for q in spec)>3500
    save(work/'profiles.json',spec)
if __name__=='__main__':main()
