from theatreviews import *
def all_scenes():
    check()
    views=[]
    book=spots()
    def one(k,title,eye,aim,width,height,fov,message,phase=None,old=False,dusk=False,ch=0,compare=False,front=False):
        check()
        variants=['java']
        if old:variants.append('old')
        if dusk:variants.append('dusk')
        if phase!=None:variants.append('bare')
        if compare:variants.extend(['second','third'])
        for kind in variants:
            chair=phase if kind in ['java','dusk'] else (1 if kind=='second'else 2 if kind=='third'else None)
            paint_one(k+'-'+kind,eye,aim,fov,chair,width,height,2,'scene',.88 if kind=='dusk'else 0,(.6,.84,-.6) if not front else(-.42,.85,.59),250,kind=='old')
        views.append(dict(key=k,title=title,eye=eye,aim=aim,width=width,height=height,deg=fov,note=message,phase=phase,variants=variants,ch=ch))
    for i,s in enumerate(book,1):
        ch=0 if i<=9 or i in(25,26)else 1 if i<=14 else 2 if i<=19 or i==27 else 3
        one('s'+str(i),s['label'],s['eye'],s['aim'],1536,913,84 if i==2 else 79,s['caption'],s['phase'],i in (8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,26,27,28),i in (1,2,3,5,6,7,8,9,11,12,14,15,18,20,21,24),ch,i==1,i in (1,2,9,11,12,15))
    one('entire','一院三层',[1913.,106.,1288.],[1933.,86.,1331.],1856,1344,73,'清音阁朝北。楼板逐层向内收，福台只占上部，夹在一层与二层之间的仙楼靠近后半部。',dusk=True)
    one('seat','悬绳下的云椅',[1930.88,72.9,1330.4],[1932.5,72.57,1334.5],1356,1464,46,'资料 5 记细绳上端合一，云兜或云椅随长绳升降。此处展示空椅。卷云边、软垫、分色和绳的股数为推拟。',phase=3,dusk=True)
    one('brass','铜轴与滑车',[1929.64,89.85,1337.36],[1932.5,90.5,1333.5],1432,1012,76,'井架在福台中井四角立木。短链是总装的索路标志，空椅演示加上轮圈和棕色长绳。',phase=0)
    one('bar','北轴绕绳',[1933.9,90.7,1325.1],[1932.5,89.55,1328.5],1356,907,79,'轴端支座与把柄可辨。绳圈数和缠绕位置都作示意，未推算载重。',phase=0)
    one('fly','台后两楼',[1932.5,136.5,1375.5],[1932.5,78.1,1367.5],2000,1333,77,'看两座楼的屋面和中间天沟，前排九开间，近戏台的一排五开间。',old=True,front=True)
    one('tray','两卷与月台',[4323.5,98.,1459.5],[4296.5,77.5,1410.5],1800,1288,76,'从两进穿堂上方北望。五开间的双卷移至戏台背后，南边腾出露天月台。',old=True,ch=1,front=True)
    one('lake','展诗应律全院',[3460.5,143.5,2394.5],[3425.,71.4,2467.5],1856,1354,75,'斜看正殿与临湖月台，院南戏台，西侧穿堂，东侧吟玉轩。正殿与戏台在一条南北线上。',old=True,ch=2)
    one('garden','慎德堂前卷',[1178.5,108.5,2132.5],[1224.5,76.4,2079.5],1856,1332,71,'由西南看五间三卷的慎德堂。戏场在前卷之内，进门前看不到台口。',ch=3,front=True)
    save(work/'views.json',views)
    print('PASS Theatre scenes',len(views),sum(len(c['variants'])for c in views))
if __name__=='__main__':all_scenes()
