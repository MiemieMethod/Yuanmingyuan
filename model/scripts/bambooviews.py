"""五竹亭与海岳开襟的十八处步行点及近景。站位实取两地存档路径。"""
from bamboogold import *
import os,view
out=work/'scene'
def draw(key,eye,aim,w,h,angle,mode='java',radius=160,night=0,sun=(.552,.941,.484)):
    check()
    dst=out/(key+'.webp')
    before=os.environ.get('YMY_BAMBOO','1')
    os.environ['YMY_BAMBOO']='1'if mode=='java'else '0'
    target={'java':CACHE/'lettergrid','site':CACHE/'grid','old':CACHE.parent/'stage40/grid'}[mode]
    try:view.render(dst,eye,aim,w=w,h=h,ss=2,fov=angle,sun=sun,radius=radius,threads=12,folder=target,night=night)
    finally:os.environ['YMY_BAMBOO']=before
    print('done',key,dst.stat().st_size,flush=True)
def paint():
    check()
    out.mkdir(exist_ok=True,parents=True)
    row=[]
    def one(key,title,u,v,deg,w,h,note,src='j',dusk=True,sun=(.4,.715,-.875)):
        h1=dict(key=key,title=title,eye=u,aim=v,width=w,height=h,deg=deg,note=note,variants=[])
        for m in ['java']+(['site']if 's'in src else[])+(['old']if'o'in src else[])+(['dusk']if dusk else[]):
            name=key+'-'+m
            draw(name,u,v,w,h,deg,'java'if m=='dusk'else m,595 if key in ('air-isle','air-axis')else 326 if key.startswith('air')or key in ('s10','s16','s17','s18')else 154,.79 if m=='dusk'else 0,sun)
            h1['variants'].append(m)
        row.append(h1)
    one('plate','竹亭北面',[3740.5,78.6,644.2],[3740.5,76.24,696],117,2480,945,'从方外观南面隔池向南望。铜版左手为东。前后两道檐线、两内廊急折与外廊窄门可在这里合看。','jso')
    one('middle','中亭花心',[3740.5,72.92,681.6],[3740.5,72.98,692.],55,1492,1376,'门内净宽三格。三圆成列，挂落两肩下卷，中间向上挑。竹节间距借图上柱高折算。','jso')
    one('six','六角镜与横披',[3754.5,74,673.2],[3754.5,74.31,685.],56,1484,1380,'镜心两面收尖，双燕尾的下缘并不照搬中亭弧线。中段小花用石英与海晶石表现。','js')
    one('waist','重檐之间',[3740.5,79.36,681.6],[3740.5,78.77,693.],48,1640,800,'中亭腰檐间的直棂后退一格，卷花居中。两檐的滴水、竹梢逐件布置。','js',False)
    one('ribbon','廊扇上下两列',[3715.2,72.06,676.1],[3710.2,72.1,681.],74,1568,1072,'沿西侧长廊看折线。大环在上，每扇槛下另收两个小圆。按方块宽度缩并原图扇数。','js',False)
    one('air-five','两桥与五亭',[3757.,167.,610.],[3740.,68.,662.],69,1780,1148,'从北回看五座亭的轴线和前后。中亭至方外观为八十八格。两侧各一长廊、一短廊。','jo',False)
    one('air-isle','四码头与两圈圆台',[3825.,307.,1438.],[3719.,74.,1244.],64,1838,1312,'从东南向西北看。西接长桥，东侧半月台抬高。两道圆栏之间保留环行位置。','jo',True,(.555,.99,.325))
    one('air-axis','西岸与长桥',[3566.,313.,1554.],[3632.,69.,1244.],62,1896,925,'流香渚在西岸。桥取咸丰时的跨水关系，西桥头里的一亭与岸亭分列。','jo',False,(-.552,.95,.688))
    one('east-plan','半月台三间',[3834.5,118.,1264.],[3789.,80.,1244.5],56,1576,1080,'两个晚期平面都把东侧小屋画在主阁以东。南北分三间，门洞贯穿东西。屋与石台同高仍属假设。','jo',True,(.734,.85,.478))
    one('south','林渊锦镜与主阁',[3702.5,91.2,1361.5],[3736.5,87.,1244.],58,1664,1112,'从南侧隔水看南殿、主阁、四面抱厦和平座。早期环廊与两殿属于不同阶段。','jo',True,(.248,.927,.968))
    for j,t in enumerate(json.loads((work/'stops.json').read_text('utf8'))['stops']):
        w,h=(1460,1064)if j not in (11,13)else(1212,1428)
        f=[98,98,87,90,63,64,75,98,68,46,63,76,71,63,66,64,82,85][j]
        mode='js'if j in (0,1,3,4,5,7)else'jo' if j in (8,10,11,13,14,17)else'j'
        one('s'+str(j+1),t['label'],t['eye'],t['aim'],f,w,h,t['caption'],mode,j in (0,2,4,7,9,11,13,15,16,17),(.545,.749,-.79) if j<8 else (.466,.875,.578))
    (work/'views.json').write_text(json.dumps(row,ensure_ascii=False,indent=1),'utf8')
    print('PASS bamboo views',len(row),sum(len(d['variants'])for d in row))
if __name__=='__main__':paint()
