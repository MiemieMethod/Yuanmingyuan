"""泽兰堂西次间。清代茶器类品的可撤陈列，使用 Java 1.20.1 的 block_display。
坐标以面南的访客为准，向右为正 u（西），向里为正 v（南），y 为相对于地面的高度。
器物造型只见图案和照片，不作原配断言。
"""
import json, math, sys, hashlib, zipfile
import numpy as np
from pathlib import Path
from stage import CACHE,ROOT
from anvil import WORLD
from compose import check
from math import pi,sin,cos
n=CACHE.name.removeprefix('stage')
out=ROOT/'tmp'/('edition'+n)/WORLD
work=ROOT/'tmp'/('audit'+n)/'tea'
work.mkdir(exist_ok=True,parents=True)
P=np.array([4204.5,74.,744.23])
# 模型用色兼作无贴图离线图录的材质色样
samples={
 'plank':('dark_oak_planks','4c3325'),'leg':('stripped_dark_oak_wood','352221'),
 'edge':('brown_terracotta','583731'),'huang':('stripped_spruce_wood','885936'),
 'rim':('stripped_mangrove_wood','853f30'),'coffer':('nether_bricks','321c24'),
 'box':('polished_blackstone','27252b'),'carve':('black_terracotta','281b1b'),
 'iron':('polished_deepslate','48434a'),'soot':('black_concrete','141216'),
 'glint':('light_gray_terracotta','978479'),'wire':('exposed_cut_copper','96724f'),
 'gold':('raw_gold_block','c99439'),'bamboo':('orange_terracotta','bb542e'),
 'amber':('terracotta','ae663e'),'woven':('red_terracotta','963d24'),
 'reed':('stripped_acacia_wood','cb7148'),'lid':('gray_terracotta','4b362f'),
 'porcelain':('calcite','e4ded2'),'azure':('blue_terracotta','42456e'),
 'white':('smooth_quartz','faf4e6'),'pale':('smooth_sandstone','dbc28d'),
 'alloy':('iron_block','d8d5c7'),'cloth':('yellow_terracotta','c58e37'),
 'pad':('gray_wool','494248'),'ink':('deepslate_tiles','1b1b22')}
groups=['束腰木案','紫檀茶橱','主竹炉','小竹炉','圆匣与提梁','双联小罐','花口托盏','炭盘与火箸','方匣与长柄勺']
about=[
 '陈列用木案。照片没有展示家具全形，案腿、束腰和挂牙由本次设计。',
 '依照片安排两层茶橱，上层分格，下层留空。抽屉、杯盏、隔板及铜件仅据能辨的轮廓配色。',
 '竹编外沿围着炉心，坐在深色方座上。炉口内收，口沿用深色环收束。',
 '按照片右前方位置放置，矮方托下露四足。口沿中央留凹，斜放提梁。',
 '深色盖面和编织圆身分开表现。上方提梁留透孔，花纹简化为几何折枝。',
 '双联圆身，两盖并置。小块浅色面代表照片上的纸签，未拟字。',
 '前方分设两片花瓣状浅托，托心各有浅色长条。原签细字不可辨。',
 '依照片左前的浅盘示意，长细工具暂作火箸，另用曲折条带代表软套。',
 '右后的小方器与长柄器按照片相邻放置，功用和材料不详。']
pieces=[]
def init(g):
    global grp
    grp=g
def rotation(ax):
    a=ax/np.linalg.norm(ax)
    if a[1]<-0.99999999:return np.array([1.,0.,0.,0.])
    r=np.array([a[2],0.,-a[0],1+a[1]])
    return r/np.linalg.norm(r)
def rot(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def xyz(u,v,y):return np.array([-u,y,v],float)
def add(m,c,sc,q):
    sc=np.array(sc)
    assert min(sc)>0 and m in samples
    R=rot(q)
    p=c-R@(sc*.5)
    tup=lambda a:[round(float(x),6)for x in a]
    pieces.append([grp,m,tup(p),tup(sc),tup(q)])
def box(m,u,v,y,w,d,h,angle=0):
    # 高度 y 为底，长、深与高均为游戏格数
    add(m,xyz(u,v,y+.5*h),[w,h,d],np.array([0.,sin(angle/2),0.,cos(angle/2)]))
def rod(m,p,t,w,d=None):
    p=xyz(*p);t=xyz(*t)
    add(m,(p+t)/2,[w,np.linalg.norm(t-p),d or w],rotation(t-p))
def roundbox(m,x,z,y,w,d,h):
    # 十字叠压切角，仅中心片露顶。与侧片留微小高差，避免重面的闪烁。
    box(m,x,z,y,w*.76,d,h)
    box(m,x,z,y+.00045,w,d*.73,h-.0009)
def clipring(m,x,z,y,r,h,w,steps=8):
    for j in range(steps):
        a=2*pi*j/steps
        box(m,x+sin(a)*r,z-cos(a)*r,y,2*r*math.tan(pi/steps)+w*.33,w,h,a)
def beads(m,x,z,y,r,s,k):
    for j in range(k):
        a=2*pi*j/k
        box(m,x+sin(a)*r,z-cos(a)*r,y,s,s,s,a)
def frame(m,x,z,y,w,d,h,t):
    for i in (-1,1):
        box(m,x,z+i*(d-t)/2,y,w,t,h)
        box(m,x+i*(w-t)/2,z,y,t,d-2*t,h)
def table():
    init(0)
    box('plank',0,0,.713,2.128,1.192,.072)
    box('leg',0,0,.785,2.160,1.224,.031)
    box('edge',0,0,.816,2.084,1.148,.005)
    box('carve',0,0,.663,1.995,1.104,.050)
    for i in (-1,1):
        for k in (-1,1):
            x=.923*i;z=.488*k
            box('leg',x,z,.054,.105,.105,.61)
            box('plank',x,z,.038,.126,.126,.062)
            box('carve',x,z,.005,.134,.134,.033)
            box('edge',x,z,.11,.107,.107,.018)
            rod('leg',(x,z,.415),(x-.205*i,z,.637),.038)
            rod('leg',(x,z,.46),(x,z-.145*k,.62),.034)
            box('edge',x-.15*i,z,.553,.128,.043,.052)
        box('leg',0,.49*i,.592,1.746,.065,.071)
        box('leg',.925*i,0,.592,.065,.87,.071)
        box('plank',.923*i,0,.17,.052,.92,.048)
        box('edge',0,.522*i,.61,1.751,.007,.008)
        box('rim',0,.598*i,.747,2.102,.008,.008)
        for k in (-1,1):
            box('wire',.976*i,.488*k,.578,.005,.053,.042)
            box('wire',.924*i,.541*k,.578,.056,.005,.042)
def cabinet():
    init(1)
    X=.026;Z=.369;f=.822
    for dy in (0,.361,.777):
        box('carve',X,Z,f+dy,.87,.368,.031)
        box('edge',X,Z-.183,f+dy+.021,.868,.006,.007)
    for a in (-.396,.396,-.063):
        for b in (-.154,.154):
            box('leg',X+a,Z+b,f+.031,.032,.037,.746)
    for a in (-.35,.355,-.154):
        box('carve',X+a,Z+.146,f+.398,.042,.023,.377)
    # 侧格的牙条与上缘透棂
    for b in (f+.298,f+.718):
        box('carve',X,Z-.149,b,.774,.023,.024)
        for a in (-.365,-.295,-.225,-.155,-.085,.005,.075,.145,.215,.285,.355):
            box('leg',X+a,Z-.15,b+.022,.014,.014,.038)
    for a in (-.34,-.105,.001,.335):
        k=1 if a in (-.34,.001)else -1
        rod('leg',(X+a-.021*k,Z-.15,f+.219),(X+a+.045*k,Z-.15,f+.30),.016)
    box('leg',X-.024,Z+.028,f+.392,.034,.291,.375)
    box('leg',X+.173,Z+.028,f+.392,.026,.291,.375)
    for j in range(3):
        h=f+.402+j*.074
        box('coffer',X+.075,Z-.015,h,.159,.305,.066)
        box('edge',X+.075,Z-.166,h+.01,.138,.005,.042)
        box('gold',X+.075,Z-.173,h+.027,.018,.013,.013)
    box('coffer',X+.075,Z-.025,f+.637,.149,.303,.108)
    box('iron',X+.075,Z-.177,f+.657,.078,.008,.081)
    box('wire',X+.075,Z-.184,f+.691,.015,.009,.017)
    # 斜倚的细编片
    for i in range(9):
        a=X-.329+i*.029
        rod(['amber','woven','reed'][i%3],(a,Z-.01,f+.555),(a-.047,Z+.038,f+.751),.025,.042)
    for dy in (.555,.748):
        box('leg',X-.213-(.047 if dy>.6 else 0), Z+(.04 if dy>.6 else -.013),f+dy,.287,.054,.014)
    # 上层青花盖盏
    x=X-.292;z=Z-.091
    roundbox('azure',x,z,f+.393,.108,.101,.028)
    roundbox('porcelain',x,z,f+.415,.143,.157,.052)
    roundbox('azure',x,z,f+.464,.165,.164,.014)
    roundbox('white',x,z,f+.48,.151,.149,.018)
    roundbox('box',x,z,f+.499,.131,.136,.025)
    box('lid',x,z,f+.523,.047,.045,.023)
    for u in (-2,-1,0,1,2):
        box('azure',x+u*.025,z-.079,f+.43,.011,.004,.021)
    x=X+.296
    roundbox('amber',x,Z,f+.394,.144,.185,.19)
    roundbox('woven',x,Z,f+.584,.154,.188,.026)
    roundbox('rim',x,Z,f+.612,.142,.181,.024)
    box('wire',x,Z,f+.636,.038,.054,.022)
    # 下层右间盖碗
    roundbox('leg',x-.023,Z-.07,f+.035,.163,.158,.026)
    roundbox('carve',x-.023,Z-.07,f+.054,.199,.19,.079)
    roundbox('edge',x-.023,Z-.07,f+.13,.212,.201,.017)
    roundbox('leg',x-.023,Z-.07,f+.147,.178,.175,.028)
    roundbox('carve',x-.023,Z-.07,f+.175,.12,.12,.021)
    box('edge',x-.023,Z-.07,f+.19,.043,.043,.033)
def brazier(small=False):
    init(3 if small else 2)
    x,z,s=(.68,-.23,.82) if small else (-.112,-.008,1.)
    y=.821
    for i in (-1,1):
        for k in (-1,1):
            box('carve',x+i*.157*s,z+k*.154*s,y,.032*s,.032*s,(.167 if small else .244)*s)
            box('wire',x+i*.157*s,z+k*.154*s,y+(.165 if small else .242)*s,.033*s,.033*s,.009)
    if not small:
        roundbox('carve',x,z,y+.015,.365,.358,.026)
        box('box',x,z,y+.041,.325,.319,.163)
        box('leg',x,z-.16,y+.046,.298,.01,.148)
        box('carve',x,z-.169,y+.08,.102,.013,.088)
        box('soot',x,z-.177,y+.092,.074,.009,.052)
        box('wire',x,z-.182,y+.133,.017,.009,.006)
        h=y+.204
    else:
        box('leg',x,z,y+.04,.278,.276,.063)
        box('edge',x,z-.137,y+.043,.235,.007,.05)
        box('wire',x,z-.143,y+.056,.043,.008,.021)
        h=y+.103
    box('leg',x,z,h,.35*s,.35*s,.018)
    box('rim',x,z,h+.018,.312*s,.311*s,.008)
    h+=.026
    for plus,w,hh,m in [(0,.255,.038,'lid'),(.038,.276,.107,'woven'),(.145,.268,.035,'amber'),(.180,.247,.021,'lid')]:
        roundbox(m,x,z,h+plus*s,w*s,w*s,hh*s)
    # 编身收口，斜色窄片强调竹筋
    for j in range(6):
        f=(j-2.5)*.033*s
        box('reed'if j%2 else'bamboo',x+f,z-.138*s,h+.045*s,.018*s,.006*s,.096*s)
    roundbox('soot',x,z,h+.201*s,.209*s,.209*s,.012*s)
    clipring('edge',x,z,h+.204*s,.093*s,.021*s,.038*s)
    box('soot',x,z-.105*s,h+.21*s,.054*s,.06*s,.022*s)
    rod('wire' if small else 'lid',(x-.112*s,z+.005,h+.209*s),(x-.077*s,z,h+.248*s),.013*s)
    rod('lid',(x-.077*s,z,h+.248*s),(x+.062*s,z,h+.244*s),.014*s)
def accessories():
    y=.821
    init(4)
    x=-.735;z=.112
    roundbox('box',x,z,y,.395,.39,.016)
    roundbox('bamboo',x,z,y+.014,.406,.4,.088)
    for j in range(-4,5):
        box('reed'if j%2 else 'woven',x+j*.034,z-.2,y+.016,.017,.006,.081)
    roundbox('leg',x,z,y+.102,.421,.418,.012)
    roundbox('coffer',x,z,y+.114,.402,.404,.011)
    clipring('edge',x,z,y+.125,.125,.008,.021,8)
    for i in (-1,1):
        rod('carve',(x+.12*i,z,y+.125),(x+.08*i,z,y+.207),.013)
        rod('carve',(x+.08*i,z,y+.207),(x+.033*i,z,y+.247),.012)
        rod('leg',(x+.064*i,z,y+.144),(x+.027*i,z,y+.197),.016)
        rod('leg',(x+.027*i,z,y+.197),(x,z,y+.16),.011)
        box('wire',x+i*.119,z,y+.125,.032,.042,.015)
    box('carve',x,z,y+.241,.069,.016,.012)
    rod('wire',(x-.144,z-.003,y+.129),(-1.006,-.112,y+.009),.009)
    init(5)
    for j in (-1,1):
        u=.142+.069*j;v=-.325
        roundbox('box',u,v,y,.152,.176,.126)
        roundbox('ink',u,v,y+.126,.148,.17,.016)
        roundbox('carve',u,v,y+.142,.127,.153,.012)
        if j>0:box('pale',u,v,y+.154,.069,.052,.003,.05)
        else:roundbox('lid',u,v,y+.154,.05,.047,.006)
    init(6)
    for i in (-1,1):
        u=.146+i*.136;v=-.497
        roundbox('ink',u,v,y,.162,.125,.015)
        for j in range(5):
            a=2*pi*(j+.5)/5
            box('carve',u+.071*sin(a),v-.053*cos(a),y+.009,.102,.034,.024,a)
        roundbox('lid',u,v,y+.015,.115,.086,.007)
        box('pale',u,v,y+.022,.066,.043,.003,.25*i)
    init(7)
    x=-.652;z=-.327
    box('huang',x,z,y,.50,.35,.018)
    frame('wire',x,z,y+.018,.50,.35,.073,.012)
    box('cloth',x,z-.175,y+.023,.461,.005,.060)
    box('leg',x,z,y+.018,.46,.308,.009)
    for i in (-1,1):
        rod('gold',(x-.206,z-.111+i*.014,y+.028),(x-.081,z+.111+i*.014,y+.056),.009)
    rod('amber',(x-.06,z-.084,y+.039),(x+.173,z+.095,y+.053),.018)
    rod('cloth',(x+.169,z+.096,y+.058),(x+.128,z+.051,y+.085),.046)
    rod('cloth',(x+.128,z+.051,y+.085),(x+.086,z+.005,y+.052),.045)
    box('pad',x-.187,z-.101,y+.028,.05,.04,.011)
    init(8)
    x=.778;z=.384
    box('edge',x,z,y,.3,.276,.022)
    frame('huang',x,z,y+.022,.30,.276,.105,.018)
    roundbox('carve',x,z,y+.023,.236,.226,.097)
    clipring('lid',x,z,y+.12,.114,.02,.025)
    box('wire',x,z-.141,y+.044,.057,.012,.036)
    rod('alloy',(x-.022,z-.218,y+.046),(x-.05,z+.024,y+.238),.018)
    rod('carve',(x-.05,z+.024,y+.238),(x-.064,z+.135,y+.342),.024)
    rod('wire',(x-.02,z-.223,y+.046),(x-.012,z-.258,y+.039),.078,.084)
    # 另见小勺与浅器，靠方匣的左前方错开
    x=.496;z=.082
    roundbox('box',x,z,y,.208,.167,.041)
    roundbox('iron',x,z,y+.038,.188,.149,.007)
    clipring('ink',x,z,y+.04,.079,.026,.021)
    rod('wire',(x-.068,z+.033,y+.056),(x-.17,z+.127,y+.084),.02)
    rod('pale',(x-.153,z+.11,y+.08),(x-.231,z+.173,y+.108),.028)
def geom():
    pieces.clear()
    table();cabinet();brazier();brazier(True);accessories()
    assert len(pieces)==len(set(json.dumps(t)for t in pieces)) and 140<len(pieces)<360
    corners=np.array([[x,y,z]for z in [0,1]for y in [0,1]for x in [0,1]])
    limits=[]
    for j,(k,m,p,s,q)in enumerate(pieces):
        assert abs(np.dot(q,q)-1)<3e-6
        R=rot(q)
        pts=p+np.dot(corners*np.array(s),R.T)
        assert np.all(pts>=[-1.081,-.0001,-.614]) and np.all(pts<=[1.081,1.67,.614]),(j,k,m,pts)
        limits.extend(pts.tolist())
    a=np.array(limits)
    return dict(groups=groups,description=about,materials=samples,origin=P.tolist(),pieces=pieces,
        extent=np.round([P+a.min(0),P+a.max(0)],6).tolist(),counts=[sum(1 for q in pieces if q[0]==k) for k in range(9)])
TAG='ymy_zelan_tea_01a2a8aa'
POS='4204.5 74 744.23'
def floats(x):
    def v(t):
        r=f'{t:.6f}'.rstrip('0').rstrip('.')
        return ('0'if r in ('-0','')else r)+'f'
    return '['+','.join(map(v,x))+']'
def summon(t):
    k,m,p,s,q=t
    ident='minecraft:'+samples[m][0]
    transform='{translation:'+floats(p)+',scale:'+floats(s)+',left_rotation:'+floats(q)+',right_rotation:[0f,0f,0f,1f]}'
    return ('summon minecraft:block_display '+POS+' {Tags:["'+TAG+'","ymytea_'+str(k)+'"],block_state:{Name:"'+ident+
            '"},transformation:'+transform+',width:2.28f,height:1.74f,view_range:0.24f,shadow_radius:0f,shadow_strength:0f}')
def talk(*args):
    line=['']
    for arg in args:
        if isinstance(arg,str):line.append(dict(text=arg,color='gray'));continue
        t,color,*click=arg
        item=dict(text=t,color=color)
        if click:
            key=click[0] if ':'in click[0] else 'ymytea:'+click[0]
            item['clickEvent']=dict(action='run_command',value='/function '+key)
            item['hoverEvent']=dict(action='show_text',contents=dict(text=click[1] if len(click)>1 else t.strip(),color='gold'))
        line.append(item)
    return 'tellraw @s '+json.dumps(line,ensure_ascii=False,separators=(',',':'))
def code():
    # 每一条陈列命令限本人在场、木地面与旧架尚在的原房间。
    player='@s[type=minecraft:player,x=4204.5,y=74,z=744.23,distance=..5]'
    near='execute if entity '+player
    guard=near+' if block 4204 73 744 minecraft:spruce_planks if block 4204 74 745 minecraft:bamboo_mosaic if block 4204 75 745 minecraft:flower_pot'
    disp='@e[type=minecraft:block_display,tag='+TAG+',x=4204.5,y=74,z=744.23,distance=..0.035]'
    clean=near+' run kill '+disp
    menu=talk(('  西次间  ','aqua','visit','到泽兰堂茶案前，待屋内加载完成再点摆案'),('摆案  ','yellow','set','展开全部器物，仅在本间生效'),('简陈  ','green','small','仅摆小竹炉、木案与托盏'),('收案  ','gray','clear','收去本案的展示实体'))
    help=talk(('  看茶具  ','gold','info'),('看东壁画  ','aqua','art'),('出北台  ','green','ymy:geo/g1214'),('回总览','gray','ymy:menu'))
    note=talk('  先到西次间。站稳，待花盆出现后点「摆案」。若画面变慢，可用「简陈」。')
    advise='execute unless entity '+player+' run '+talk('  陈设只在西次间操作。',('前往  ','aqua','visit'))
    checks=[near+' unless block 4204 75 745 minecraft:flower_pot run '+talk('  请等房间载入。若原有花盆已移动，可收案，摆案需保留原陈设。'),advise]
    m=dict(menu=[talk(('  泽兰堂　·　南山茶事','gold')),note,menu,help],
        visit=['tp @s 4204.5 74 742.5 0 14',note,menu,help],
        info=[talk(('  竹炉与紫檀茶具','gold')),
              talk('  堂中陈设见资料 152 文件页 186。次页清代茶具照片为类品参照，陈设位置及器物尺度均推拟。'),
              talk('  木橱下望，居中为竹炉，右侧一具略小。近处花口小托向内与双联罐相对。摆案由同一世界的游客共赏。'),
              menu,help],
        art=['tp @s 4215.5 88 859.5 -90 -13',
             talk(('  翠交轩东壁　·　老少年','gold')),talk('  据资料 152 页 186 所记徐扬画题名，另绘雁来红。请从红叶向右看深浅两色的叶背。'),
             talk(('  到轩外  ','aqua','ymy:geo/g0748'),('下山看石额  ','green','ymy:geo/g0749'),('回茶案  ','gold','visit'))],
        clear=[clean,advise,near+' run '+talk('  已收本案陈设。'),menu,help])
    for key,sets in [('set',range(9)),('small',(0,3,6))]:
        rows=[p for p in pieces if p[0]in sets]
        m[key]=[clean,*checks]+[guard+' run '+summon(p)for p in rows]+[
              guard+' if entity '+disp+' run '+talk('  已展出'+('整套茶具。'if key=='set'else'木案、小竹炉与托盏。')),menu,help]
    return m
def attach():
    header=talk(('  南山茶事  ','gold','menu','到泽兰堂摆案，或在翠交轩看画'),('西次间  ','aqua','visit'),('轩内画  ','green','art'))
    return {k:header for k in ('menu','s071','geo/g0744','geo/g0748','geo/g1235','geo/g1236','scroll')}
def hashrows(t):
    return hashlib.sha256(json.dumps(t,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def install():
    check()
    g=geom();m=code()
    base=out/'datapacks/three_gardens/data'
    dst=base/'ymytea/functions'
    dst.mkdir(exist_ok=True,parents=True)
    for name,lines in m.items():
        assert all(len(i.encode('utf8'))<1200 and '\n' not in i for i in lines)
        check()
        (dst/(name+'.mcfunction')).write_text('\n'.join(lines)+'\n','utf8',newline='\n')
    for name,txt in attach().items():
        path=base/'ymy/functions'/(name+'.mcfunction')
        lines=path.read_text('utf8').splitlines()
        lines=[t for t in lines if '/function ymytea:menu' not in t]
        path.write_text('\n'.join([*lines,txt])+'\n','utf8',newline='\n')
    report=dict(pieces=len(pieces),small=sum(g['counts'][i]for i in [0,3,6]),
                hashes=[hashrows(g),hashrows(m)],counts=g['counts'],origin=g['origin'],extent=g['extent'])
    for file,value in [('scene',g),('report',report)]:
        (work/(file+'.json')).write_text(json.dumps(value,ensure_ascii=False,separators=(',',':')),'utf-8')
    print('茶具与木案',report)
if __name__=='__main__':
    if 'install'in sys.argv:install()
    else:print('器物实测',geom()['counts'],len(pieces))
