"""廓然大公与双鹤斋。逐点同向对比旧、新两版及从山路读额。"""
from volume import *
from PIL import Image
import view,json,math
out=audit/'crane'
out.mkdir(exist_ok=True)
photos=out/'photos'
def frame(name,eye,target,w=1536,h=864,zoom=70,ortho=0,night=0.,ss=2,source=None):
    check()
    f=photos/(name+'.webp')
    view.render(f,eye,target,w=w,h=h,ss=ss,ortho=ortho,fov=zoom,radius=290 if ortho else 250,threads=11,folder=(source or CACHE)/'lettergrid',night=night,fog=0 if ortho else .00038)
    print(name,eye,target,f.stat().st_size,flush=True)
def pair():
    # 第25轮正式交付的旧山和本轮，两版保留同样的观察点与像幅。
    for k,where in [('前',tmp/'stage35'),('今',CACHE)]:
        frame('北山'+k,(2158,215,540.001),(2158,68,540),w=2224,h=1024,ortho=278,source=where)
        frame('池岸'+k,(2105,161,783),(2150,72,586),w=1856,h=1024,ortho=290,source=where)
    frame('全园',(2158,223,655.001),(2158,69,655),w=1520,h=2080,ortho=304)
def detail():
    views=json.loads((CACHE/'tablets/views.json').read_text('utf8'))
    for v in views:
        if v['text']not in ['湛存齋','靜嘉軒','影山樓','峭蒨居','綺吟堂','丹梯','啟秀亭']:continue
        if 'more'in sys.argv:continue
        x,y,z,yaw,pitch=v['view']['place']
        dx,dy,dz=v['p']
        dest=(dx+(.032 if v['side']=='east'else .5),dy+.5,dz+(.032 if v['side']=='south'else .5))
        eye=(x+.5,y+1.62,z+.5)
        zoom=max(67,min(87,math.degrees(math.atan2(5.6,math.dist(dest,eye)))*2))
        for key,j in [('日',0.),('暮',.88)]:
            frame(str(v['no'])+key,eye,dest,zoom=zoom,night=j)
    walk=json.loads((audit/'walk-all.json').read_text('utf8'))
    tabs=[]
    existing={r['name']:r for r in json.loads((out/'views.json').read_text('utf8'))}if 'more'in sys.argv else {}
    def shot(q,idx,title,target,explain,zoom=76):
        pts=walk[q-1]['paths'][0]
        it=min(range(len(pts)),key=lambda i:math.dist(pts[i],idx)) if isinstance(idx,list) else idx
        p=pts[it];x,y,z=p
        eye=(x+.5,y+1.62,z+.5)
        a,b,c=np.subtract(target,eye)
        yaw,pitch=round(-math.degrees(math.atan2(a,c)),2),round(-math.degrees(math.atan2(b,math.hypot(a,c))),2)
        if title not in existing:frame(title,eye,target,w=1440,h=810,zoom=zoom)
        tabs.append(dict(name=title,route=q,step=it,feet=p,yaw=yaw,pitch=pitch,note=explain))
    shot(110,0,'绮吟堂南',(2232.5,73.5,698),'从南面进堂。明间的门朝向曲墙圆洞，堂后接爬山廊。')
    shot(110,[2247,74,653],'北穿采芝径',(2248.5,76,636.5),'循室内中轴北穿，隔着开间看山脚。')
    shot(110,[2252,75,613],'夹石入洞',(2252.5,76,601),'两列山石在头顶错压成洞，向北可见一片亮处。')
    shot(110,[2213,75,560],'上丹梯',(2213.5,80,547.5),'南阶通六方亭。上层匾背用五格黑石，亭名从右向左读。')
    shot(110,[2157,72,536],'东望丹梯',(2213.5,81,547.5),'站在山脊向东看，石脊之间露出亭檐。',52)
    shot(110,[2157,72,536],'西望启秀',(2122.5,80,539.5),'在同一点向西转，寻找启秀亭的侧檐。',54)
    shot(110,[2152,69,539],'南穿西洞',(2152.5,70.9,550.5),'西洞在启秀东南。南出洞口再转西，沿亭南磴道登临。')
    shot(110,[2122,69,556],'启秀南阶',(2122.5,78,539.5),'石阶在上端收窄。拟将黑漆金字匾挂在南面。')
    shot(110,[2122,75,539],'墙外小亭',(2081.5,81.5,512.5),'由启秀亭望向西北。垣外亭的题额未定。',55)
    shot(142,0,'湛存斋东',(2070.5,74,672.5),'近水一侧收进门楣，南北廊继续可行。')
    shot(142,37,'静嘉轩檐下',(2088.5,70.4,645),'从檐下向东看，浅色栏板外是池面。岸阶和栏板参考了烫样与旧照。')
    shot(142,100,'影山楼外',(2078.5,77.5,612.5),'从池西北仰看楼上。书中另有西垣外之说。')
    shot(142,[2125,69,600],'妙远轩正面',(2125,73,580.5),'北岸中部改为敞厅，两边作短栏。未借其他匾名补题。')
    shot(142,[2176,69,614],'峭蒨居池畔',(2176.5,73,606.5),'从池畔向北回望，额下的穿堂通往北廊。')
    shot(143,0,'北垣圆光门',(2208.5,71,519.5),'向北下阶穿墙，这处门暂按旱门处理。')
    shot(143,[2160,69,511],'垣外夹岸',(2122,71.5,510.5),'沿岸向西，左手是北墙，右手是内河。河、墙和水关分别读图。')
    shot(143,[2082,69,525],'无额六方亭',(2081.5,80,512.5),'沿弧垣转西北，登这座较小的六方亭。')
    shot(153,[2074,70,605],'楼内折梯',(2068,73.5,604.5),'在影山楼后檐折返登楼，木梯只作可通行的推拟。',85)
    shot(153,86,'上檐东窗',(2167,70,649.5),'从楼上东窗望池，近处是槛栏与檐口。',72)
    shot(110,[2252,74,605],'东洞腹',(2252.5,75.8,588.5),'沿中心线向北看。石梁在中线覆五格，最低处离脚面四格。两口露天，偏洞叠法推拟。')
    shot(110,[2152,70,547],'西洞腹',(2152.5,71,566.5),'沿中心线向南看。西洞上覆七格，洞中顺地势下一阶。')
    shot(154,15,'沿岸东行',(2126,71,600.5),'背后是影山楼。由池边转向东，再向北走到妙远轩。')
    shot(154,67,'回望敞厅',(2125.5,72.5,588.5),'走出北面，转身看敞厅的柱列。')
    shot(155,7,'抱厦向西',(2174.5,72,604.5),'从东边抱厦向西，穿过开间后转南。')
    shot(155,33,'额下穿堂',(2176.5,73.8,609.5),'走至石阶外，转身看穿堂和上方的匾。',87)
    tabs.sort(key=lambda s:(s['route'],s['step']))
    (out/'views.json').write_text(json.dumps(tabs,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
    os.environ['YMY_ENTITIES']='1'
    if len(sys.argv)<2 or 'pair'in sys.argv:pair()
    if len(sys.argv)<2 or 'detail'in sys.argv or 'more'in sys.argv:detail()
