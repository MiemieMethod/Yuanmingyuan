"""从 Java 区块回读重建十六图前门立面。带纵深的平行投影，只以顶、槛两点定框。"""
import csv,ctypes
from baroquemesh import *
from cascadelens import shoot
from obelisklens import save_image
def perspective(M,lens,w,h,samples,lobes):
    check()
    buf=np.zeros((h,w,4),'u1')
    depth=np.full((h,w),-1,'i4')
    lib=ctypes.CDLL(str(ROOT/'tmp/glass_baroque57.dll'))
    par=np.ascontiguousarray(lens,'d');assert len(par)==10
    ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
    assert M.ndim==2 and M.shape[1]==18
    lib.project57.restype=None
    lib.project57(ptr(M),len(M),w,h,ptr(par),ptr(buf),ptr(depth),samples,lobes)
    assert int(depth.max())<len(M)
    return buf,depth
def data():
    src=work/'readback.npy'
    assert abc(src.read_bytes())==get(work/'mesh.json')['raw']
    a=np.load(src,allow_pickle=False);assert a.shape==(16616,14)
    n,k,g,m=a[:,:4].astype(int).T
    c,h=a[:,4:7],a[:,7:10];R=Rotation.from_quat(a[:,10:14]).as_matrix().transpose(0,2,1)
    colors=V([list(bytes.fromhex(shades[j][1]))for j in m])
    return n,k,g,m,c,h,R,colors
def presets():
    return [
      ('main','台上斜门',-16,8,[0,7.24,0],14.97,16.65,-1,0,0),
      ('elev','正面',0,0,[0,7.28,0],14.15,16.08,-1,0,0),
      ('side','门洞进深',-63,16,[0,7.16,.03],14.19,17.04,5,0,0),
      ('back','回看门背',163,5,[0,7.2,0],14.34,16.52,15,0,0),
      ('foot','柱脚与花穗',-12,3,[-3.264,3.101,1.648],4.9,7.05,2,0,0),
      ('knot','长框扣环',14,3,[-3.284,3.057,1.628],2.22,3.1,3,0,0),
      ('capital','托卷柱头',-23,-9,[-3.229,5.847,1.74],4.18,2.68,4,0,0),
      ('scroll','券头双卷',-8,-4,[0,7.889,1.69],5.41,3.52,6,0,0),
      ('shell','两肩贝饰',12,-3,[3.414,7.486,1.61],3.64,3.54,7,0,0),
      ('lace','斜锦格',-8,2,[1.858,9.414,1.422],2.65,1.84,8,0,0),
      ('drip','檐下垂片',4,-6,[0,11.091,1.872],6.21,3.38,10,0,0),
      ('corner','卷叶檐角',23,13,[4.34,11.17,1.862],5,3.64,11,0,0),
      ('crown','冠顶贝壳',-9,4,[0,13.167,1.659],5.64,3.51,13,0,0),
      ('split','分层观察',-17,11,[0,7.29,0],16.38,27.85,-1,1.97,0),
      ('door','夹门与双扇',-24,5,[0,6.01,0],14.25,13.79,-1,0,1),
      ('gable','半圆山花',10,3,[0,10.716,1],9.03,3.833,14,0,1),
      ('hinge','门背开扇',147,16,[0,2.906,-1.19],7.4,7.62,20,0,1),
      ('turn','两门之间',-41,39,[0,2.16,-11],39.5,47.3,-1,0,2),
      ('road','弧道与树篱',14,64,[0,2.1,-5],54.83,61.51,-1,0,2),
      ('return','端面四片',-83,-6,[-6.05,9.416,0],5.1,3.617,10,0,0),
      ('join','正侧交接',-46,-8,[-5.28,9.655,.716],5.88,4.196,10,0,0),
      ('garden','东西全局',0,69,[0,3,0],128.9,57.8,-1,0,3)]
def run():
    check()
    a,b,g,m,c,h,r,colors=data()
    folder=work/'profiles';folder.mkdir(exist_ok=True)
    model0=get(model);features=model0['features']
    points=get(reference/'points.json');papers=get(work/'sources.json')
    layers=np.array([0,1,1,1,2,3,3,3,3,4,4,4,5,5,4,1,1,2,3,1,1,0,0,0,0,0],int)
    bases=[B.T@(V(o)+Y*.1-origin)for o in anchors]
    slope=atan2(3,4)
    def shot(key,mask,angle,pitch,focus,scale,offset,w,height,lift=0,quality=2,distance=0):
        idx=a[mask];C=c[mask].copy()
        if lift:C[:,1]+=(layers[g[mask]]-2.5)*lift
        M=np.ascontiguousarray(np.column_stack([C,h[mask],r[mask].reshape((-1,9)),colors[mask]*.765]),'d')
        A=np.radians(angle);H=np.radians(pitch)
        lens=[A+pi/2,H,0.,139.,scale,*offset,*focus]
        if distance:lens[3]=distance
        im,hit=(perspective if distance else shoot)(M,lens,w,height,quality,4)
        assert np.count_nonzero(hit>=0)>.023*w*height,(key,int((hit>=0).sum()))
        digest=save_image(folder/(key+'.webp'),im)
        return dict(key=key,angle=angle,pitch=pitch,focus=list(focus),width=w,height=height,
                    scale=scale,offset=offset,visible=int((hit>=0).sum()),items=int(len(np.unique(hit[hit>=0]))),sha=digest),hit,idx
    rows=[];scenes=[];table=[]
    calibration=get(reference/'camera.json')
    f=calibration['solution'][0]*calibration['solution'][1]
    assert 5693<f<5695
    for name in ['urn','obelisk']:
        assert (work.parent/name/('双器量读.csv'if name=='urn'else'方塔量读.csv')).is_file()
    # 对读的基准，核实取自两套量读表的十组原图坐标，未用洋门装饰点求焦距。
    t=0
    for name,label,idx0 in [('urn','双器',[1,6,17]),('obelisk','方塔',[1,2,6,9,12,13,14])]:
        src=work.parent/name/(label+'量读.csv')
        records=list(csv.reader(src.open(encoding='utf-8-sig')))[1:]
        for j in idx0:
            left,right=records[j-1],records[j-1+len(records)//2]
            cp=calibration['tower'][t];t+=1
            assert np.allclose(cp[4:7],[(float(left[6])+float(right[6]))/2,(float(left[7])+float(right[7]))/2,(float(right[6])-float(left[6]))/2])
    assert t==10
    for k,side in enumerate(['east','west']):
        art=next(t for t in papers if t['key']==side)
        w,height=art['sizes']
        assert art['book']==200 and art['page']==19 and [w,height]==[[1090,1210],[1040,1210]][k]
        # 以券洞侧壁投影对比门身进深估斜角，檐线和门槛的平均斜率估俯角。
        # 不套用三维变形。光轴大体平行门面法线，略偏向侧壁可见一侧。
        s=1-2*k;mat=turn(s*slope)
        axis,top,bottom,depth_px,total_px,rise=[[582.5,74,1136,73,715,67],[494,89,1140,77,702,68]][k]
        az=np.arcsin(depth_px/(3.05*74))
        A=s*(slope-az);H=np.arcsin((rise/total_px)/np.tan(az))
        scale=(bottom-top)/(14.467*cos(H))
        ox,oy=axis,bottom
        focus=bases[k]+mat@V([0,0,1.729])
        item,hit,idx=shot('overlay'+str(k),b==k,np.degrees(A),np.degrees(H),focus,scale,[ox,oy],w,height,quality=3)
        # 使用塔、器十对控制点估计的焦距，局部正前方为画面主点横坐标，视点沿门面法线偏转。
        scale2=(bottom-top)/14.467
        distance=f/scale2
        high=distance*sin(H)
        horizon=bottom-high*scale2
        window,mask2,idx2=shot('perspective'+str(k),b==k,np.degrees(A),0,focus+Y*high,f,[ox,horizon],w,height,quality=3,distance=distance)
        window.update(heightAbove=high,eye=distance,f=f,horizon=horizon)
        item['perspective']=window
        item.update(side=k,frame=[axis,top,bottom,depth_px,total_px,rise],oblique=np.degrees(az),rect=art['rect'],source=side,points=[])
        ux=V([cos(A),0,-sin(A)])
        uy=V([-sin(A)*sin(H),cos(H),-cos(A)*sin(H)])
        for i,line in enumerate(points):
            name=line[0];group=int(line[4]);u,v=line[5+2*k:7+2*k]
            category,note=line[-2:];local=line[1:4]
            if category=='回檐' and k:local=[-local[0],*local[1:]]
            G=bases[k]+mat@V(local);P=origin+B@G;Q=G-focus
            X=ox+scale*(ux@Q);Y0=oy-scale*(uy@Q)
            assert 0<=X<w and 0<=Y0<height
            near=int(hit[int(Y0),int(X)])
            j=int(idx[near])if near>=0 else -1
            nearest=groups[int(g[j])]if j>=0 else '边缘'
            error=round(hypot(X-u,Y0-v),3)
            first=groups[group] if i!=1 else '门槛中点'
            depth=distance-V([sin(A),0,cos(A)])@Q
            x2=ox+f*(ux@Q)/depth;y2=horizon+f*(high-Q[1])/depth
            assert 0<x2<w and 0<y2<height
            error2=round(hypot(x2-u,y2-v),3)
            n2=int(mask2[int(y2),int(x2)])
            j2=int(idx2[n2])if n2>=0 else -1
            g2=groups[int(g[j2])]if j2>=0 else '边缘'
            item['points'].append(dict(id=i,label=name,group=group,category=category,local=local,source=[u,v],
                    project=[round(X,3),round(Y0,3)],point=tidy(P),offset=error,first=j,nearest=nearest,project2=[round(x2,3),round(y2,3)],offset2=error2,first2=j2,nearest2=g2,note=note))
            table.append([labels[k],i+1,name,category,first,200,19,art['rect'][0]+u,art['rect'][1]+v,u,v,round(X,3),round(Y0,3),
                          error,j,nearest,*tidy(P),*local,note,round(x2,3),round(y2,3),error2,j2,g2])
        residual=V([t['offset']for t in item['points'][2:]])
        item.update(median=round(float(np.median(residual)),2),maximum=round(float(residual.max()),2))
        res2=V([t['offset2'] for t in item['points'][2:]])
        window.update(median=round(float(np.median(res2)),2),maximum=round(float(res2.max()),2))
        scenes.append(item)
        print(side,round(np.degrees(A),3),round(np.degrees(H),3),round(scale,3),[round(j['offset'],1)for j in item['points']],flush=True)
    save(work/'overlay.json',scenes)
    with (work/'洋门量读.csv').open('w',encoding='utf-8-sig',newline='')as f:
        wri=csv.writer(f);wri.writerow(['方位','点序','细节','部位','预期构件','资料号','页序','原图横像素','原图纵像素','局部横像素','局部纵像素',
            '投影横像素','投影纵像素','投影间距（像素）','图中首件编号','图中首件层','世界X','世界Y','世界Z','面向门右','相对高','向外','说明','透视横像素','透视纵像素','透视间距（像素）','透视首件编号','透视首件层'])
        wri.writerows(table)
    if 'overlay' in sys.argv:return
    for key,name,angle,dip,focus,ww,hh,lit,lift,part in presets():
        check()
        w,height=(1040,1440)if hh>ww else (1344,928)
        if part==3:w,height=1830,852
        for k in (range(2)if part!=3 else range(1)):
            s=1-2*k;mat=turn(s*slope)if part==0 else I
            pos=bases[k+2]if part==1 else bases[k]if part!=3 else V([0.,0.,0.])
            F=pos+mat@V([focus[0]*s,*focus[1:]])
            if part==2:F[1]=focus[1]
            mask=(b==part*2+k)if part<2 else(b%2==k)if part==2 else(np.ones(len(g),bool))
            deg=s*(angle+(np.degrees(slope)if part==0 else 0))
            row,_,_=shot(key+str(k),mask,deg,dip,F,min(w/ww,height/hh),[w*.5,height*.5],w,height,lift,2)
            row.update(title=name,group=lit,lift=lift,span=[ww,hh],side=k,zone=part,kind=key)
            rows.append(row)
            print(row['key'],row['visible'],row['items'],flush=True)
    save(work/'profiles.json',rows)
    save(work/'levels.json',dict(levels=layers.tolist(),bases=[tidy(p) for p in bases]))
    print('PASS Baroque profiles',len(rows),len(table),len(scenes))
if __name__=='__main__':run()