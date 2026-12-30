"""按四幅局部固定台脚和顶珠，试算器腹、盖沿的等分。背面排法属推定。"""
from urn import *
import csv
from math import asin
def read(p):return json.loads(p.read_text('utf8'))
def run():
    check();p=read(reference/'vernier.json');papers=read(work/'sources.json')
    rows=[];trials=[];f=read(model)['features']
    for n,d in [(3,3),(4,4),(5,5),(4,5),(5,4),(5,39)]:
        rec=[];offset=[]
        for i,key in enumerate(p['keys']):
            sign=1-2*(i%2);base=next(b for b in papers if b['key']==key)
            x0,y0,x1,y1=base['rect']
            assert base['sizes']==[x1-x0,y1-y0]
            u,top,bottom,front,edge,rise=p['frames'][i]
            A=atan2(edge,front);H=asin(rise/front)
            s=(bottom-top)/(11.5*cos(H)+2.5*sin(H)*cos(A))
            for feat,r,h,points in p['points']:
                k={'束花':'束花','短面':'盖面','侧吻':'长吻'}[feat]
                for j,(x,y)in enumerate(zip(points[i][::2],points[i][1::2])):
                    a=(-1)**j*(2 if k=='长吻'else 1)*pi/(d if k=='盖面'else n)
                    hh=h
                    if d==39:
                        if k=='盖面':a=(-1)**j*pi*39/180
                        hh+=.125 if k=='束花'else .0625
                    theta=a-A
                    xx=u+sign*r*s*sin(theta)
                    yy=top+s*((11.5-hh)*cos(H)+r*sin(H)*cos(theta))
                    err=hypot(x-xx,y-yy)
                    if(n,d)==(5,39):
                        q=sign*(-1)**j
                        who=labels[i%2]+k+str((2 if q>0 else 3) if k=='长吻'else (1 if q>0 else 3))
                        M=V(f[who]);G=V(anchors[i%2])+[0,.1,0]+B@turn(sign*a)@V([0,hh,r])
                        assert np.linalg.norm(M-G)<.000001,(who,M,G)
                    assert 0<=x<x1-x0 and 0<=y<y1-y0
                    rec.append([n,4 if d==39 else d,round(abs(a)*180/pi,2),hh,base['book'],base['page'],labels[i%2],feat,['内','外'][j],x0+x,y0+y,round(x0+xx,3),round(y0+yy,3),round(err,3)])
                    offset.append(err)
        e=V(offset)
        assert len(e)==20
        score=[round(float(np.sqrt(np.mean(v*v))),3)for v in [e[:10],e[10:],e]]
        trials.append(dict(body=n,lid=4 if d==39 else d,paired=d==39,front=39 if d==39 else 180/d,rms=score,max=round(float(e.max()),3)))
        rows.extend(rec)
    print(trials)
    assert all(min(trials,key=lambda r:r['rms'][j])==trials[-1]for j in [0,1,2])
    assert trials[-1]['rms'][2]<trials[0]['rms'][2]*.6
    save(work/'trial.json',trials)
    with (work/'双器绕腹试排.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['腹部分数','盖沿分数','与正面夹角（度）','相对高度（格）','资料号','文件内页序（单图为0）','方位','细节','向内或向外','原图列','原图行','投影列','投影行','相距像素'])
        w.writerows(rows)
    print('PASS Urn trial',len(rows),trials[-1]['rms'])
if __name__=='__main__':run()
