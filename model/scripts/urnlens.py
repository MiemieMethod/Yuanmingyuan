"""两张正面图与区块回读几何的量读。方座角点定朝向，钮顶与座脚定纵向，五官和蹄尖不参与取框。"""
import csv
from urnmesh import *
from cascadelens import shoot
from PIL import Image
def sha(f):return abc(f.read_bytes())
def data():
    src=work/'readback.npy'
    assert sha(src)==get(work/'mesh.json')['raw']
    a=np.load(src,allow_pickle=False);assert a.shape==(9876,14)
    n,k,g,m=a[:,:4].astype(int).T
    c,h=a[:,4:7],a[:,7:10];R=Rotation.from_quat(a[:,10:14]).as_matrix().transpose(0,2,1)
    colors=V([list(bytes.fromhex(shades[j][1]))for j in m])
    return n,k,g,m,c,h,R,colors
def presets():
    return [
        ('east','东器全貌',16,6.2,[0,5.5,0],7.0,13.65,-1,0,0),
        ('west','西器全貌',-16,6.2,[0,5.5,0],7.0,13.65,-1,0,1),
        ('plinth','叶结与开光',10,6,[0,2.5,1.6],6.6,5.26,2,0,0),
        ('garland','侧框垂花',90,2,[1.8,2.5,0],5.6,4.43,3,0,0),
        ('disk','盘沿垂珠',11,8,[0,4.98,.38],4.89,2.5,6,0,0),
        ('legs','三处落足',-27,9,[0,6.037,0],4.6,2.79,7,0,0),
        ('lower','腹底垂球',-32,-16,[0,6.425,0],4.58,2.82,9,0,0),
        ('horn','腹兽长吻',10,3,[0,7.984,1.645],3.18,2.35,11,0,0),
        ('swag','束花与垂璎',36,1,[0,8.09,.75],5.1,3.71,13,0,0),
        ('cheek','盖沿短面',39,2,[.735,9.918,.91],2.85,2.03,15,0,0),
        ('ball','莲瓣与顶珠',-18,10,[0,10.47,0],3.94,2.86,17,0,1),
        ('separate','分层看',17,5.8,[0,5.84,0],8.5,18.74,-1,1,0)]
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
    layers=np.array([0,0,0,0,0,1,1,2,2,3,3,3,3,3,3,4,4,4,0],int)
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
        assert art['book']==200 and art['page']==19 and [w,height]==[[780,1040],[800,1040]][k]
        # 正面向西为横轴正向。各自按台脚的投影收分取值，不假定两件宽度有别。
        axis,top,bottom,front,edge,rise=[[444,135,940,305,70,36],[435,135,935,309,76,38]][k]
        A=atan2(edge,front)*(1-2*k)
        H=np.arcsin(rise/front)
        scale=(bottom-top)/(11.5*cos(H)+2.5*sin(H)*cos(A))
        ox,oy=axis,top+11.5*scale*cos(H)
        focus=[(k*2-1)*17,0,0]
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
            group=pos['groups'][int(g[j])]if j>=0 and g[j]<18 else '边缘'
            error=round(hypot(X-u,Y-v),3)
            item['points'].append(dict(id=i,label=name,feature=feat,source=[u,v],project=[round(X,3),round(Y,3)],point=P.tolist(),
                offset=error,first=j,nearest=group,note=line[-1]))
            table.append([labels[k],i+1,name,feat,200,19,art['rect'][0]+u,art['rect'][1]+v,u,v,round(X,3),round(Y,3),
                          error,j,group,*P.tolist(),line[-1]])
        scenes.append(item)
        print(side,round(np.degrees(A),3),round(np.degrees(H),3),round(scale,3),[round(j['offset'],1)for j in item['points']],flush=True)
    save(work/'overlay.json',scenes)
    with (work/'双器量读.csv').open('w',encoding='utf-8-sig',newline='')as f:
        wri=csv.writer(f);wri.writerow(['方位','点序','细节','模型锚点','资料号','页序','原图横像素','原图纵像素','局部横像素','局部纵像素',
            '投影横像素','投影纵像素','投影间距（像素）','图中首件编号','图中首件层','世界X','世界Y','世界Z','说明'])
        wri.writerows(table)
    for key,name,angle,dip,focus,ww,hh,lit,lift,part in presets():
        check()
        focus[0]+=17*(part*2-1)
        w,height=(800,1392)if hh>ww else (1248,883)
        row,_,_=shot(key,part,angle,dip,focus,min(w/ww,height/hh),[w*.5,height*.5],w,height,lift,2)
        row.update(title=name,group=lit,lift=lift,span=[ww,hh])
        rows.append(row)
        print(key,row['visible'],row['items'],flush=True)
    save(work/'profiles.json',rows)
    print('PASS Urn profiles',len(rows),len(table),len(scenes))
if __name__=='__main__':run()
