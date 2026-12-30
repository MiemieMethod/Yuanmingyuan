"""万花阵进入总装后的近景与同位对照，旧稿和当前粗格各自按自身数据作图。"""
from rotunda import *
import view,os
assets=work/'scene'
def draw(i,eye,aim,angle,w,h,mode='detail',night=0,sun=(.58,.75,.6),rad=136):
    key=i+{'detail':'','old':'-old','coarse':'-coarse'}[mode]+('-dusk'if night else '')
    check()
    out=assets/(key+'.webp')
    p=os.environ.get('YMY_MAZE','1')
    if mode!='detail':os.environ['YMY_MAZE']='0'
    root=CACHE/'lettergrid' if mode=='detail'else CACHE/'grid' if mode=='coarse'else CACHE.parent/'stage38/grid'
    try:
        view.render(out,eye,aim,w=w,h=h,ss=2,fov=angle,sun=sun,radius=rad,threads=10,folder=root,night=night)
    finally:os.environ['YMY_MAZE']=p
    print(key,out.stat().st_size)
views=[
('face','南面全景',[3500.5,79.5,509.7],[3500.5,82.26,483.7],57,1320,1680,'acd'),
('south','初登南阶',[3500.5,71.13,497.3],[3500.5,76.12,485.7],69,1120,1512,'acd'),
('relief','石座花板',[3500.5,71.55,490.2],[3500.5,71.55,486.],71,1536,922,'cd'),
('rail','花栏正反',[3501.65,74.7,490],[3500.54,73.89,485.8],74,1536,948,'cd'),
('inside','亭内回望',[3501.32,74.62,481.97],[3500.5,74.67,485.8],78,1536,948,'cd'),
('arch','拱券与额饰',[3498.5,79.46,493.3],[3500.5,80.65,485.8],74,1536,948,'cd'),
('roof','南坡排瓦',[3495.5,86.11,495],[3500.5,84.56,485.8],60,1536,948,'cd'),
('crown','穹顶与小柱',[3500.5,87.2,498.8],[3500.5,89.46,479.85],57,1456,1120,'cd'),
('east','转到东阶',[3517.3,77.7,491.2],[3501.3,76.2,480.],81,1536,1034,'ad'),
('north','收起北直梯',[3500.5,76.4,456.3],[3500.5,73.7,472.3],77,1536,978,'a'),
('circuit','圆台与南踏跺',[3495.1,111,493.9],[3500.5,71,478.8],51,1536,1240,'a'),
('bridge','由南桥望墩',[3500.5,70.62,558.3],[3500.5,72.9,543],75,1536,948,'ad'),
('pool','池畔与月台',[3494.1,72.6,439.3],[3500.5,73.8,418.5],82,1536,948,'d'),
('over','穿阵北行',[3523.3,185.6,552.9],[3500.5,70.6,441.3],68,1600,1180,'d'),
('dome','柱格与檐线',[3511.6,95.7,502.9],[3500.5,85.,482],54,1536,1220,'d'),
('west','西阶折角',[3492.5,72.62,479.5],[3492.5,74.,470.6],87,1536,948,'d'),
('garden','园门回望',[3498.2,74.1,536.9],[3500,72.9,564],60,1536,948,'d')]
def run():
    assets.mkdir(exist_ok=True)
    for tag,name,eye,aim,angle,w,h,modes in views:
        kw=dict(rad=247 if tag in ('over','face','pool','bridge','garden')else 156)
        if tag in ('north','garden','west'):kw['sun']=(-.55,.83,-.47)
        draw(tag,eye,aim,angle,w,h,**kw)
        if 'c'in modes:draw(tag,eye,aim,angle,w,h,mode='coarse',**kw)
        if 'a'in modes:draw(tag,eye,aim,angle,w,h,mode='old',**kw)
        if 'd'in modes:draw(tag,eye,aim,angle,w,h,night=.8,**kw)
    (work/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':run()
