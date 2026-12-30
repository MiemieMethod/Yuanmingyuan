"""三张地盘给出的相对尺度互校。所有切片都重读原件。"""
from moonstone import *
from PIL import Image
import pymupdf as fitz
from pathlib import Path
import csv
root=Path('references').resolve()
target=work/'paper'
pages={
    'plan':(0,218,16,(4619,1179,1450,1030)),
    'offset':(0,192,16,(5258,930,1042,844)),
    'stream':(0,214,16,(4785,1302,1271,1106)),
    'base':(152,128,3,(366,298,994,718)),
    'paint':(59,33,3,(412,1467,723,426)),
    'text':(152,126,3,(49,1395,786,302))
}
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def measure(key,title,caption,marks,gallery,right,water,r):
    # 左西、右上、右下。由墨线中心手取，误差带只作观察读数微调的敏感性，不作统计置信区间。
    (x0,y0),(x1,y1),(x2,y2)=marks
    spread=y2-y1
    dx=(x1+x2)/2-x0
    total=gallery-x0
    def ran(d):return [round((d-2*r)/(spread+2*r),3),round((d+2*r)/(spread-2*r),3)]
    body=dict(key=key,title=title,note=caption,stations=marks,rail=gallery,yRail=right,water=water,r=r,
         heights=spread,west=dx,base=total,ratio=round(dx/spread,3),spanRatio=round(total/spread,3),bounds=ran(dx),spanBounds=ran(total))
    return body
def main():
    check();target.mkdir(exist_ok=True,parents=True)
    Image.MAX_IMAGE_PIXELS=360000000
    with (ROOT/'atlas/卷册校验.csv').open('r',encoding='utf-8-sig')as f:reg={int(r[0]):r for r in csv.reader(f)if r[0].isdigit()}
    inputs={}
    def source(j):
        row=reg[j];p=root/row[2]
        if j not in inputs:
            assert p.stat().st_size==int(row[3])and sha(p).lower()==row[4].lower(),p
            inputs[j]=dict(title=row[1],file=row[2],href=p.as_uri(),sha=row[4])
        return p
    crops={}
    for key,(j,page,scale,(x,y,w,h))in pages.items():
        check()
        with fitz.open(source(j))as d:
            p=d[page-1]
            assert not p.rotation
            # 在页坐标上多取微小边缘，再精确截取，防止分数、边界向下取整错一行。
            buf=p.get_pixmap(matrix=fitz.Matrix(scale,scale),clip=fitz.Rect((x-2)/scale,(y-2)/scale,(x+w+2)/scale,(y+h+2)/scale),colorspace=fitz.csRGB)
            im=Image.frombytes('RGB',(buf.width,buf.height),buf.samples)
            assert buf.x<=x and buf.y<=y and x+w<=buf.x+buf.width and y+h<=buf.y+buf.height
            img=im.crop((x-buf.x,y-buf.y,x-buf.x+w,y-buf.y+h))
            assert np.asarray(img.convert('L')).std()>10.
            img.save(target/(key+'.png'))
            crops[key]=dict(book=j,page=page,zoom=scale,rect=[x,y,w,h],dims=[w,h],sha=sha(target/(key+'.png')))
    with Image.open(source(44))as f:
        assert f.size==(23967,13649)
        for key,(x,y,w,h),size in [('silk',(12310,8235,830,505),None),('scroll',(11200,6740,4700,2720),(1645,952))]:
            img=f.crop((x,y,x+w,y+h))
            if size:img=img.resize(size,Image.Resampling.LANCZOS)
            out=target/(key+'.png');img.save(out)
            crops[key]=dict(book=44,page=0,zoom=1,rect=[x,y,w,h],dims=list(img.size),sha=sha(out))
    fits=[
        measure('plan','样 1203　咸丰末年','图90。以这一幅定晚期平面。岸线内有三点，直廊北折入小方亭，南边接三间屋。',[[558,574],[614,534],[611,609]],854,[428,744],[[476,573],[933,428],[929,768]],5),
        measure('offset','样 1704　贴改总图','岸边和廊的位置作旁证。图上有多次贴改，东侧两点附近另有墨痕，不以它断代。',[[539,317],[567,285],[572,332]],907,[128,432],[[428,315],[969,124],[981,502]],5),
        measure('stream','样 1196　道光水道图','图88。廊的中段宽出一块，图中的旧榭与晚期细廊分开列。线位与后图有出入。',[[487,531],[514,479],[508,585]],658,[419,618],[[375,532]],6)
    ]
    current=measure('built','当前模型','图中的塔点与模型落点分别量取。直廊两端的转折都可步行。',[[x+.5,z+.5]for x,z in towers],2992.5,[476.5,524.5],[[3004.5,476.5],[3008.5,536.5]],0)
    assert current['ratio']==.75 and current['spanRatio']==5.5
    doc=dict(sources=inputs,crops=crops,fits=fits,current=current,reportedHeight=2.4,scale=.5,remarks=[
       'PDF 页序从 1 开始，切片使用矩阵倍率，原点取页面左上。JPG 切片使用原图像素。rect 是左上角横纵像素及宽高。',
       '量取三个墨点和廊轴的近似中心。用东侧两点在纵向的图上间距作分母。分子分别为西点至东侧两点平均横坐标的差、西点到廊轴的横距。',
       '各中心的手量读数按 r 像素向两边试移，列最宽的商值范围。它只反映读数变化，不包括原画变形、异期或底图测设误差。'])
    (work/'读图.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
    print('PASS eight original plates',len(crops),len(inputs),[(m['key'],m['ratio'],m['spanRatio'])for m in fits])
if __name__=='__main__':main()
