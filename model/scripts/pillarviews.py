"""展册同位图。含十四处步行站位、细模及分区总装，旧稿为第29版的原样。"""
from pillars import *
import os,view
out=work/'scene'
def draw(key,eye,aim,w,h,angle,mode='java',radius=160,night=0,sun=(.552,.941,.484)):
    check()
    dst=out/(key+'.webp')
    before=os.environ.get('YMY_COLUMNS','1')
    os.environ['YMY_COLUMNS']='1'if mode=='java'else '0'
    target={'java':CACHE/'lettergrid','site':CACHE/'grid','old':CACHE.parent/'stage39/grid'}[mode]
    try:view.render(dst,eye,aim,w=w,h=h,ss=2,fov=angle,sun=sun,radius=radius,threads=12,folder=target,night=night)
    finally:os.environ['YMY_COLUMNS']=before
    print('done',key,dst.stat().st_size,flush=True)
def paint():
    check()
    out.mkdir(exist_ok=True,parents=True)
    row=[]
    def one(key,title,u,v,deg,w,h,note,src='j',dusk=True,sun=(-.57,.89,.41)):
        h1=dict(key=key,title=title,eye=u,aim=v,width=w,height=h,deg=deg,note=note,variants=[])
        for m in ['java']+(['site']if 's'in src else[])+(['old']if'o'in src else[])+(['dusk']if dusk else[]):
            name=key+'-'+m
            draw(name,u,v,w,h,deg,'java'if m=='dusk'else m,294 if key.startswith('air')else 136,.79 if m=='dusk'else 0,sun)
            h1['variants'].append(m)
        row.append(h1)
    one('whole','西北柱立面',[303.,76.3,906.1],[303.,77.,887.],49,970,1520,'实柱心在两格之间。中心通高十六格，座高二点四八格。','js')
    one('air-south','松间四柱',[354.,196,998],[340.5,71,929],58,1640,1174,'较前稿横向收二十八格，纵向加十六格。两排不再沿用牌坊立面的图上投影。','jso')
    one('air-north','两桥三坊',[374,164,856],[339.5,72,741],58,1664,1120,'远近两组三桥隔着三座木坊和琉璃券门。','jo')
    one('air-temple','门内双亭',[340.5,157,652],[340.5,75,540],69,1664,1080,'西、东两碑亭对着正殿前月台。大门、配殿、燎亭分列。','jo')
    one('animal','承盘与顶兽',[303.1,84.14,892.9],[303,83.82,887.],39,1328,1138,'石兽抬首，足间留空。向内踞坐、尾卷与耳形推拟。','js',False)
    one('cloud','透云与龙首',[303.,80.15,893.],[303.,80.10,887.],52,1536,1112,'大端下孔比上孔略宽。此处用原照校轮廓，孔数、卷尾和纹路仍由模型补足。','js',False)
    one('back','反面斜纹',[300.6,76.3,879.],[303.,76.8,887.],61,1110,1400,'同一根柱从背面看，龙身仍沿同一方向上行。','js',False,(.33,.98,-.62))
    one('plinth','莲瓣和束腰',[306.4,71.31,892.1],[303.,70.27,887.],51,1512,1016,'上下枋外出，两道莲瓣夹束腰。石座周边不加移存后的护栏。','js',False)
    one('innereast','碑北看东窗',[401.46,71.62,534.43],[405.,73.3,535.3],94,1150,1390,'贴碑北沿，由西向东看内槅与檐下栏柱。','jo')
    one('turnwest','西亭檐下',[281.5,71.62,539.5],[281.5,73.,531.5],79,1180,1170,'内槅与檐柱相隔一格环道。仰看黄檐下收进的方木。','jo')
    for j,t in enumerate(json.loads((work/'stops.json').read_text('utf8'))['stops']):
        w,h=(1096,1434)if j in (1,2,3,13)else(1440,1048)
        f=[85,69,55,49,49,72,88,87,65,80,75,93,75,110][j]
        mode='js'if j<5 else'jo'if j in [5,7,8,9,10,12]else'j'
        one('s'+str(j+1),t['label'],t['eye'],t['aim'],f,w,h,t['caption'],mode,j in [3,5,7,9,10,11,12,13])
    (work/'views.json').write_text(json.dumps(row,ensure_ascii=False,indent=1),'utf8')
    print('PASS columns views',len(row),sum(len(d['variants'])for d in row))
if __name__=='__main__':paint()
