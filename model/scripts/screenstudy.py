"""观水法三种图像。照片另以每扇内框校平，不扩大证据覆盖。"""
from screenlens import *
import csv,re
# 资料 571 文件页 134 旧影，坐标起算于原图 (170,1410)。
corners=[[[224,365],[368,379],[353,829],[197,821]],[[681,417],[812,424],[799,847],[664,840]],[[1103,435],[1284,440],[1282,854],[1098,850]],[[1571,441],[1701,436],[1706,860],[1574,864]],[[2008,424],[2150,414],[2168,857],[2017,855]]]
def old():
    p=getfile('panels')
    out=work/'profiles'
    for i,t in enumerate(p):
        w,h=t['size'];f=t['scale']
        axis=np.array([[f,0,w*.5],[0,-f,h*.5+f*8.055],[0,0,1.]])
        M=hom(corners[i]);P=axis@M
        assert t['corners']==corners[i] and t['used']==t['source']=='gamb'
        assert np.max(abs(P-V(t['warp'])))<.00000000001
        scan=rect('gamb',P,w,h)
        file=out/f'old{i}.webp'
        scan.save(file,quality=98,method=5)
        t['historic']=dict(sha=sha(file),warp=np.round(P,12).tolist(),corners=corners[i])
        t['az']=round(90-atan((i-2)*8*.03)*180/pi,5)
        t['focus']=tidy(V(plane(i)[0])+plane(i)[1]@V([0,8.055,1.5]))
    save(work/'studies.json',p)
    with (work/'五屏校点.csv').open('w',encoding='utf-8-sig',newline='')as f:
        wr=csv.writer(f)
        wr.writerow(['扇','局部','资料号','文件内页序','图证原像素X','图证原像素Y','校平后横像素','校平后纵像素','回读正射横像素','回读正射纵像素','世界X','世界Y','世界Z','坐标传递差（格）','点组','正射首件编号','图像像素首件编号','取整至像素中心距离（格）','较衬板凸出（格）','解释'])
        for t in p:
            d=next(a for a in getfile('sources')if a['key']==t['source'])
            for point in t['points']:
                u,v=point['plate']
                wr.writerow([t['title'],point['label'],d['book'],d['page'],u+d['rect'][0],v+d['rect'][1],*point['ref'],*point['model'],*point['world'],point['gap'],
                   '主点' if point['major'] else '细部',point['index']+1,point['pixelIndex']+1,point['delta'],point['projection'],
                   '此处为建模控制点。回读坐标核验数据传递。像素中心与射线取样位置不同，边界处可能落在相邻构件上。出挑高度为推拟。'])
    with (work/'御座与石屏机位.csv').open('w',encoding='utf-8-sig',newline='')as f:
        wr=csv.writer(f);wr.writerow(['站点','指令','脚位X','脚位Y','脚位Z','实际朝向','俯仰角','站立眼高Y','地面材料','固定格净线数','首见部位','首见细部','25线中同件命中','展示件序号','瞄准X','瞄准Y','瞄准Z'])
        for a in getfile('sightlines'):
            t=a['target'];x,y,z=a['foot']
            wr.writerow([a['title'],a['cmd'],x+.5,y,z+.5,a['yaw'],a['pitch'],a['eye'][1],a['floor'],a['clear'],t['part'],t['item'],t['n'],t['idx']+1,*a['aim']])
    print('PASS profile scan',len(p),sum(len(a['points'])for a in p),max(pt['gap']for a in p for pt in a['points']))
if __name__=='__main__':old()
