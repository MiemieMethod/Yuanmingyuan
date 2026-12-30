"""第十六图方塔、盆树的逐点对读。以塔身下口的正侧边定向，珠顶和台面定高。"""
import csv
from obeliskmesh import *
from cascadelens import shoot
from PIL import Image
def sha(f):return abc(f.read_bytes())
def data():
    src=work/'readback.npy'
    assert sha(src)==get(work/'mesh.json')['raw']
    a=np.load(src,allow_pickle=False);assert a.shape==(9452,14)
    n,k,g,m=a[:,:4].astype(int).T
    c,h=a[:,4:7],a[:,7:10];R=Rotation.from_quat(a[:,10:14]).as_matrix().transpose(0,2,1)
    colors=V([list(bytes.fromhex(shades[j][1]))for j in m])
    return n,k,g,m,c,h,R,colors
def presets():
    return [
        ('east','东塔全台',17,4,[0,6.75,0],12.21,15.35,-1,0,0),
        ('west','西塔全台',-16,4,[0,6.75,0],12.21,15.35,-1,0,1),
        ('frieze','台前花带',5,5,[1,1.31,1.62],9.7,3.8,2,0,0),
        ('waist','束腰卷叶',14,3,[0,4.143,1.222],5.43,3.14,4,0,0),
        ('toes','爪承透空',-6,2,[1.03,5.451,1.43],2.21,1.63,5,0,1),
        ('bands','下段交带',9,6,[0,7.323,1.29],3.91,2.6,9,0,0),
        ('circle','正侧素圈',43,6.1,[.38,9.058,.38],4.21,2.595,8,0,0),
        ('heart','双卷垂饰',-4,8,[0,10.78,.673],3.814,2.726,10,0,1),
        ('sphere','球下回纹',-16,6,[0,12.38,0],3.535,2.415,11,0,1),
        ('planter','盆与卷座',27,8,[-4.05,4.411,.243],3.12,3.876,14,0,0),
        ('tiers','三层叶簇',-5,8,[4.05,7.39,0],2.758,5.166,19,0,1),
        ('separate','拆开看',22,12,[0,6.84,0],13.51,20.27,-1,1.125,0)]
def save_image(file,im):
    im=Image.fromarray(im).convert('RGBA')
    p=Image.new('RGB',im.size,'#ece5d8');p.paste(im,(0,0),im)
    p.save(file,'WEBP',method=5,quality=97)
    return sha(file)
def run():
    check()
    a,b,g,m,c,h,r,colors=data()
    folder=work/'profiles';folder.mkdir(exist_ok=True)
    pos=get(model);features=pos['features']
    points=get(reference/'points.json');papers=get(work/'sources.json')
    layers=np.array([0,0,0,1,1,2,3,3,3,3,3,4,4,1,1,1,2,2,2,2,2,0],int)
    def shot(key,part,angle,pitch,focus,scale,offset,w,height,lift=0,quality=2):
        mask=((b%2==part) if part>=0 else np.ones(len(g),bool))
        idx=a[mask];C=c[mask].copy();C[:,1]+=(layers[g[mask]]-2)*lift
        M=np.ascontiguousarray(np.column_stack([C,h[mask],r[mask].reshape((-1,9)),colors[mask]*.755]),'d')
        A=np.radians(angle);H=np.radians(pitch)
        lens=[A+pi/2,H,0.,120.,scale,*offset,*focus]
        im,hit=shoot(M,lens,w,height,quality,5)
        assert np.count_nonzero(hit>=0)>.042*w*height
        digest=save_image(folder/(key+'.webp'),im)
        return dict(key=key,side=part,angle=angle,pitch=pitch,focus=focus,width=w,height=height,
                    scale=scale,offset=offset,visible=int((hit>=0).sum()),items=int(len(np.unique(hit[hit>=0]))),sha=digest),hit,idx
    rows=[];scenes=[];table=[]
    for k,side in enumerate(['east','west']):
        art=next(t for t in papers if t['key']==side)
        w,height=art['sizes']
        assert art['book']==200 and art['page']==19 and [w,height]==[[1030,1210],[1030,1210]][k]
        # 正面向西为横轴正向。取塔身下口的外轮廓，俯角用座下前后缘的可见高差估计。
        axis,top,bottom,front,edge,rise=[[500,150,851,201,59,12],[497,156,850,180,63,12]][k]
        A=atan2(edge,front)*(1-2*k)
        H=np.arcsin(rise/front)
        scale=(bottom-top)/(10.5*cos(H)+1.806*sin(H)*cos(A))
        ox,oy=axis,top+13.5*scale*cos(H)
        focus=[(k*2-1)*25,0,0]
        item,hit,idx=shot('overlay'+str(k),k,np.degrees(A),np.degrees(H),focus,scale,[ox,oy],w,height,quality=3)
        item.update(frame=[axis,top,bottom,front,edge,rise],rect=art['rect'],source=side,points=[])
        ux=V([cos(A),0,-sin(A)])
        uy=V([-sin(A)*sin(H),cos(H),-cos(A)*sin(H)])
        for i,line in enumerate(points):
            name=line[0];feat=labels[k]+line[k+1];u,v=line[k+3]
            P=V(features[feat]);Q=B.T@(P-origin)-V(focus)
            X=ox+scale*(ux@Q);Y=oy-scale*(uy@Q)
            assert 0<=X<w and 0<=Y<height
            near=int(hit[int(Y),int(X)])
            j=int(idx[near]) if near>=0 else -1
            group=pos['groups'][int(g[j])]if j>=0 and g[j]<21 else '边缘'
            error=round(hypot(X-u,Y-v),3)
            item['points'].append(dict(id=i,label=name,feature=feat,source=[u,v],project=[round(X,3),round(Y,3)],point=P.tolist(),
                offset=error,first=j,nearest=group,note=line[-1]))
            table.append([labels[k],i+1,name,feat,200,19,art['rect'][0]+u,art['rect'][1]+v,u,v,round(X,3),round(Y,3),
                          error,j,group,*P.tolist(),line[-1]])
        scenes.append(item)
        print(side,round(np.degrees(A),3),round(np.degrees(H),3),round(scale,3),[round(j['offset'],1)for j in item['points']],flush=True)
    from obeliskribbon import check_ribbons
    diff=check_ribbons(ROOT/'data/ribbon59',work,scenes,c,b,g,m,get(work/'mesh.json')['raw'])
    assert all(pair['anchor']['offset']<8 and pair['prev']['offset']>65 for pair in diff['tours'])
    save(work/'overlay.json',scenes)
    with (work/'方塔量读.csv').open('w',encoding='utf-8-sig',newline='')as f:
        wri=csv.writer(f);wri.writerow(['方位','点序','细节','模型锚点','资料号','页序','原图横像素','原图纵像素','局部横像素','局部纵像素',
            '投影横像素','投影纵像素','投影间距（像素）','图中首件编号','图中首件层','世界X','世界Y','世界Z','说明'])
        wri.writerows(table)
    for key,name,angle,dip,focus,ww,hh,lit,lift,part in presets():
        check()
        focus[0]+=25*(part*2-1)
        w,height=(1040,1440)if hh>ww else (1248,883)
        row,_,_=shot(key,part,angle,dip,focus,min(w/ww,height/hh),[w*.5,height*.5],w,height,lift,2)
        row.update(title=name,group=lit,lift=lift,span=[ww,hh])
        rows.append(row)
        print(key,row['visible'],row['items'],flush=True)
    save(work/'profiles.json',rows)
    print('PASS Obelisk profiles',len(rows),len(table),len(scenes))
if __name__=='__main__':run()
