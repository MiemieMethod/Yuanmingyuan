"""五孔闸西肩全线，向北转东过七孔闸，至如园东三间房。"""
from pathlib import Path
import json,sys,os,re,zipfile,hashlib
menu='datapacks/three_gardens/data/ymy/functions/'
def tell(s,color='gray'):
    return 'tellraw @s '+json.dumps(dict(text=s,color=color),ensure_ascii=False,separators=(',',':'))
def options(rows):
    return 'tellraw @s '+json.dumps(['']+[dict(text='  '+s+'  ',color=color,clickEvent=dict(action='run_command',value='/function ymy:'+key))for s,key,color in rows],ensure_ascii=False,separators=(',',':'))
def funcs():
    fn={}
    def new(k,lines):fn[menu+k+'.mcfunction']=('\n'.join(lines)+'\n').encode()
    loc=[
      ('mingchun','明春门',3394,69,1244,180,'向北穿腰门。出门左移四格，沿夹墙走到水边，右转登石阶。'),
      ('steps','闸南西肩',3396,69,872,180,'沿墙西踏步直行。过五孔闸，在北岸略向左移一格，沿灰土路北上。'),
      ('shore','北岸接路',3395,69,831,180,'面北，循土路向右缓折。过墙端沿两垣北行。右侧小口通往钟饰与回栏。'),
      ('maze','万花阵北角',3420,69,128,-90,'向东几步即向南折。穿北角门，过蕊珠宫北水口，沿西角楼外墙下行。'),
      ('corner','西角楼外',3406,69,797,27,'面南略向右。到岔口循右路下五孔闸西肩。左路只去看石钟和水口。'),
      ('stone','石钟北阶',3403,69,830,0,'朝南上阶到闸背。钟龛朝向前池，看正面请点「八处水口」中的谐奇趣石钟。去明春门沿西肩走。'),
      ('green','绿油门',3396,69,1840,90,'先沿门轴向西，遇夹道北转，穿明春门院心后继续向北。')]
    new('westline',[tell('谐奇趣西夹道  ·  从明春门到万花阵','gold'),
        tell('从明春门院心到北角全程 1168 步。闸上走西肩，两岸都有石阶。'),
        options([(s,'westline/'+k,'yellow' if i==0 else 'aqua')for i,(k,s,*_)in enumerate(loc[:4])]),
        options([(s,'westline/'+k,'green')for k,s,*_ in loc[4:]]+[('谐奇趣图','maps/m074','yellow')]),
        tell('据故宫三园河道图、样1203及长春园全图准底复核。墙线收分和北岸小口为推拟。'),
        options([('北渠与东夹道','westline/east','aqua'),('八处水口','westline/water','yellow'),('返回总目','menu','white')])])
    for k,s,x,y,z,yaw,note in loc:
        new('westline/'+k,[f'tp @s {x}.5 {y} {z}.5 {yaw} 11',tell(s,'gold'),tell(note),options([('夹道七处','westline','aqua'),('园中图册','atlas','yellow')])])
    east=[
      ('course','万花阵北口',3420,69,128,-90,'向东循墙北行，沿远瀛观后墙折向方河北，至东墙水口。'),
      ('northeast','北渠东口',5094,69,567,0,'过沟上石盖，向南沿夹道走，绕到七孔闸桥上。'),
      ('seven','七孔闸北',5107,69,751,0,'前方临水上阶，过闸南行。过大东门两座腰门后，继续循两垣南下。'),
      ('ru','如园北汊',4979,69,2219,90,'向西走。踏石过沟，转过屋角，贴墙至东三间房。'),
      ('end','东三间房',4832,69,2236,-90,'回程先往东行，到墙角沿沟岸绕向东北。过两座小桥，穿转角门。')]
    new('westline/east',[tell('从西墙到东墙  ·  北渠与如园','gold'),
        tell('自绿油门过万花阵，绕北渠，沿东夹道南下，全程 6026 步。'),
        options([(s,'westline/'+k,'yellow')for k,s,*_ in east[:3]]),
        options([(s,'westline/'+k,'green')for k,s,*_ in east[3:]]),
        options([('回西夹道','westline','aqua'),('返回总目','menu','white')])])
    for k,s,x,y,z,yaw,note in east:
        new('westline/'+k,[f'tp @s {x}.5 {y} {z}.5 {yaw} 11',tell(s,'gold'),tell(note),options([('沿夹道走','westline/east','aqua'),('回西夹道','westline','yellow')])])
    shores=[["stone","谐奇趣石钟",3443,67,869,113.55,-13.2,"在前池东南岸望向石钟。钟下是五孔闸，主路从墙背西肩过水。","附近地物  G770"],["dock","横屋南水坞",3141,69,2209,32.01,2.87,"沿岸向右看船坞的敞口。想从西北墙门穿过横屋，可走第1379线。","附近步线  #1254"],["north","东墙外北汊桥",5160,69,714,-112.25,6.17,"桥下明水通向西面的竖沟。请沿坡上的土路绕往南汊。","附近步线  #1376"],["south","东墙外南汊桥",5168,67,790,-59.53,2.15,"从南岸看桥下回水。两桥间留出一条夹岸路，走第1427线可看南桥。","附近步线  #1427"],["han2","含晖园东北闸",2205,69,2699,90,26.92,"低头看券下水面。夹墙水带由此折向东，经墙下的水口接到横河。","附近步线  #1267"],["han1","含晖园东南闸",2203,69,2837,83.66,26.78,"石盖下的水向西穿墙，转北进入夹墙水带。水口内侧的做法属推拟。","附近步线  #1267"],["gong2","弓河东口",1519,67,2557,119.05,13.75,"对岸两块盖石下有一道低涵。水从墙根折向这里，岸上只能看见涵口。","附近步线  #1433"],["bridge","正觉寺外横跨",3715,67,3489,30.07,2.92,"从北岸看南面桥孔。两端放宽，中段收窄，高度依游戏通船需要试拟。","附近步线  #1429"]]
    new('westline/water',[tell('沿水寻路  ·  八处水口','gold'),
        tell('可从岸上看闸孔、跨水台脚和围墙下的来水。'),
        *[options([(s,'westline/water/'+k,'aqua'if j%2 else 'yellow')for j,(k,s,*_)in enumerate(shores[i:i+2])])for i in range(0,8,2)],
        options([('回西夹道','westline','aqua'),('园中图册','atlas','yellow'),('总目','menu','white')])])
    for k,s,x,y,z,yaw,pitch,note,near in shores:
        new('westline/water/'+k,[f'tp @s {x}.5 {y} {z}.5 {yaw} {pitch}',tell(s+'    '+near,'gold'),tell(note),options([('八处水口','westline/water','yellow'),('回西夹道','westline','aqua')])])
    return fn

def button():
    return options([('西洋楼夹道   明春门、五孔闸与北渠  ›','westline','yellow')])
def install(dst):
    for f,buf in funcs().items():
        p=dst/f.removeprefix(menu)
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(buf)
    p=dst/'menu.mcfunction'
    t=p.read_text('utf8').splitlines()
    if t.count(button())==1:return
    assert button() not in t
    i=next(i for i,row in enumerate(t)if '/function ymy:zodiac"' in row)
    t.insert(i,button())
    p.write_text('\n'.join(t)+'\n',encoding='utf8',newline='\n')
def check(get):
    for k,buf in funcs().items():
        assert get(k)==buf,k
    assert get(menu+'menu.mcfunction').decode('utf8').splitlines().count(button())==1
    for s in ['maps/m074','atlas']:assert get(menu+s+'.mcfunction')
def places():
    out={}
    for k,buf in funcs().items():
        row=buf.decode('utf8').splitlines()[0].split()
        if row[0]=='tp' and '/water/' not in k:
            xyz=tuple(map(lambda a:int(float(a)),row[2:5]))
            out[Path(k).stem]=xyz
    return out
if __name__=='__main__':
    from stage import ROOT,CACHE
    from anvil import WORLD
    home=ROOT/'tmp'/('edition'+CACHE.name[5:])/WORLD
    if sys.argv[1]=='install':install(home/menu)
    if sys.argv[1]=='zip':
        with zipfile.ZipFile(ROOT/'output'/sys.argv[2]/'圆明三园·Java 1.20.1.zip')as z:check(lambda k:z.read(sys.argv[3]+'/'+k))
    else:check(lambda k:(home/k).read_bytes())
    print('PASS',len(funcs()),len(places()))
