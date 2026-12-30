"""据本机书画册原卷裁取。留底稿编号、文件页、未缩放裁切边界、量点、图像校验值。"""
from bamboogold import *
from rotundabase import raw
from PIL import Image
from functools import lru_cache
from scipy.optimize import least_squares
def fit():
    table=json.loads((ROOT/'data/bamboo41.json').read_text('utf8'))
    for key,x,z,r in [('original',[0,23,47],[88,86,80],[5,5,7]),('candidate',[0,14,38],[88,81,73],[4,4,5])]:
        dots=[]
        for i,(l,u,y,*_)in enumerate(table['observed']):
            k=abs(i-2);mid=x[k]*np.sign(i-2)
            for d,j in ((-1,l),(1,u)):dots.append((mid+r[k]*d,z[k]-r[k],j,y))
        def diff(p):
            a,b,c,f,h=p
            return [a+f*x/(z+c)-u for x,z,u,v in dots]+[b+f*h/(z+c)-v for x,z,u,v in dots]
        m=least_squares(diff,[970,165,-10,1100,11],bounds=([920,-500,-67,80,.25],[1000,330,200,9000,38]))
        d=np.sqrt(np.mean(m.fun**2))
        assert abs(d-table[key]['RMS'])<.0001
        print('Fit',key,d)
    assert [v['modelX']for v in table['candidate']['rows']]==[3778,3754,3740,3726,3702]
    return table
@lru_cache(2)
def page(i,p):return raw(i,p)
def build():
    check()
    out=work/'paper'
    out.mkdir(exist_ok=True)
    rows=[]
    def row(key,title,i,p,rect,cite,note,pair,points=None,size=1660):
        check()
        a=page(i,p)
        assert not rect or (0<=rect[0]<rect[2]<=a.width and 0<=rect[1]<rect[3]<=a.height)
        b=a.crop(rect) if rect else a.copy()
        pre=[b.width,b.height]
        if key=='ten':b=b.resize((1940,445),Image.Resampling.LANCZOS)
        else:b.thumbnail((size,size),Image.Resampling.LANCZOS)
        name=key+'.webp'
        b.save(out/name,quality=97,method=5)
        rows.append(dict(key=key,title=title,id=i,page=p,cite=cite,note=note,pair=pair,width=b.width,height=b.height,
        rect=rect,readSize=pre,points=points,file=name,sha256=hashlib.sha256((out/name).read_bytes()).hexdigest()))
    fit()
    copper='《西洋楼透视图铜版画》第九幅'
    row('ten','同一画面里的十个柱脚',200,12,[455,2390,7610,4030],copper,'画面左东右西。图像缩至 1940 × 445，手量每亭两个北面柱脚。可切换拟合点，比对两版的列位。','plate')
    row('north','池前与五亭全景',200,12,None,copper,'左右端亭向前包，中亭退后。视线越过花坛和泉池。这里不能确定咸丰末年各道水束是否仍能同时工作。','plate',size=2320)
    row('rosette','中亭的三枚圆花',200,12,[3480,2650,4630,3780],copper,'柱距和曲线门头以裁片内四根柱为准。两旁各有三轮，门额没有能辨认的匾字。腰窗正中保留一组卷花。','middle')
    row('second','六角镜心与横披',200,12,[2660,2580,3569,3960],copper,'次亭正面左右两扇各有一枚六角心。门头中央较平，两肩向下卷，和中亭的弧口不同。','six')
    row('terminal','西端亭两扇',200,12,[6310,2130,7550,4100],copper,'正门之后可见双扇，两旁有通口。画面能看到西端的内侧面。东端后扇按对称推拟。','s2')
    row('west','长廊上的两列环纹',200,12,[4890,2950,6700,4120],copper,'上排大环、槛下小轮。折处留窄口。模型按每扇的可用宽度缩并，不据画面直接数定廊间。','ribbon')
    row('back','从竹亭一侧看方外观',200,11,None,'《西洋楼透视图铜版画》第八幅','从南向北看两道石桥、桥前花栏与回梯。反向画面帮助核定中轴。','s7')
    row('color','填彩同版',202,9,None,'《圆明园西洋楼铜版画》填彩本','异本显示红柱和浅色扇心。不是独立的一次测绘。游戏材料只是色彩近似，不能据此认定晚期原色。','plate')
    row('move','竹亭迁址与材料',570,151,[156,249,1644,1582],'《昔日的夏宫圆明园》','据此书及资料 152 文件页 216 的相近叙述，取乾隆三十五年迁址后方外观以南的位置。木枋作骨，外见竹、彩玻璃和贝壳。','s1')
    row('plan','五亭平面',3,95,[1055,2400,1506,2750],'《样式房图档研究》四，图 47 西段','以池心为轴。按北上南下的图向，此处左西右东，和铜版左右相反。五点是手读符号中心，纸面模糊处有数像素偏差。','air-five',[[159,269,'西端'],[216,289,'西次'],[248,306,'中亭'],[279,289,'东次'],[336,269,'东端']])
    row('scale','地盘附尺',3,96,[675,1645,1355,2195],'《样式房图档研究》四，图 47 东段','两个相邻文件页共同组成图 47。原图的 0 至 100 米约 468 像素，以一米两格取 2.34 像素一格。不在铜版套用这把尺。','air-five')
    row('axis','方外观与西洋楼带状布局',4,201,[0,1445,1936,2603],'《中国皇家园林》图 2-2B-61','对读五亭与方外观的轴线，和东西方向长廊间的位置。五个方形符号表示亭身。','air-five')
    row('base','长春园全图准底',0,220,[433,1362,1051,1837],'《样式房图档研究》一，图 91','图中有南北殿、四面抱台、四隅弯曲石线和东西小屋。研究者定在道光十五年以后、咸丰八年以前。西桥按较晚的记载另加。','air-isle',[[376,239,'轴'],[436,239,'东屋'],[312,239,'西亭']])
    row('compare','前后两期的岛上平面',4,333,[144,96,1827,1079],'《中国皇家园林》图 4-3-7','左图环廊与联屋属前期。采用右图的南北两殿和东西小屋。两幅图都在四个正向留出抱台。','air-isle')
    row('eastern','东侧小屋的间数',4,333,[1304,311,1799,782],'图 4-3-7 后期图东段','原图主轴横向约 1435，东屋约 1628。按 216 像素折 60 格，相差约 53.6 格。与图 91 的约 53.3 格相近，模型取 54 格。','east-plan',[[131,201,'主轴'],[324,201,'东屋']])
    row('jetty','流香渚的方亭与踏步',3,111,[630,2679,1458,3296],'《样式房图档研究》四，样 077-1','岸亭不与岛西重檐亭相混。图边露出方台、方亭和四向踏步。邻图局部只用于取比例。','s9')
    row('story','两岸的屋、碑与四码头',570,123,[86,201,1705,1913],'《昔日的夏宫圆明园》海岳开襟条','对照两圈圆台、四码头、东岸叠石和西面重檐亭。东侧矩形屋基和白碑在同一台上的布置仍有不确定性。','s14')
    row('paint','三层阁与浅色平座',152,176,[0,552,2032,2018],'《圆明园的故事》所收复原画','朱柱、浅色缘板和三层四出抱厦参照复原画，画面没有给出楼梯位置，东上西转属于通行设计。','south')
    (work/'paper.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),'utf8')
    print('PASS plate',len(rows))
if __name__=='__main__':build()
