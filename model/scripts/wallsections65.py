"""自包含的山势平面与墙线剖面，模型高程来自地表底图，剖面来自发行档。"""
from pathlib import Path
import json,hashlib,base64
import compose as c
from stage import CACHE
root=c.ROOT
audit=root/'tmp/audit75'
doc=audit/'六处接岸与湖上行舟'
assert CACHE==root/'tmp/stage75'
read=lambda path:json.loads(path.read_bytes())
sha=lambda file:hashlib.sha256(file.read_bytes()).hexdigest()
hills=read(doc/'图录588山地核对.json')
walls=read(doc/'墙线与水关校验.json')
images=read(doc/'图证位置.json')
assert hills['sources']==images['source']and hills['sources'][1]==walls['zip']
assert sha(audit/'wallsections.json')==walls['hash']
assert hills['dataSha']==sha(audit/'raised-game.npz')
data=read(audit/'wallsections.json')
data['maps']=[]
for idx,t in enumerate(('height','extra')):
    f=audit/f'terrace-{t}.webp'
    assert sha(f)==hills['images'][idx]
    data['maps'].append('data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode('ascii'))
reg=read(audit/'register.json')
data['places']=[]
keys=set()
for s in images['lenses']:
    no=s['near']
    if no in keys:continue
    keys.add(no);obj=reg[no-1]
    assert obj['place'][:3]==s['stand']and obj['id']==no and obj['name']==s['name']
    x,z=obj['xz']
    data['places'].append(dict(id=no,x=x,z=z,name=s['name'],key=s['key']))
assert len(keys)>=105 and {156,1874,1769,1770,1779,1780,1877,1878,1916}<=keys
data['stands']=[dict(id=g['id'],x=g['place'][0],z=g['place'][2],name=g['name'])for g in reg if g.get('place')]
assert len(data['stands'])==1935
assert hills['raised']==1424823 and hills['material']['stone_bricks']==1625 and hills['soils']==1421755
assert len(hills['untopped'])==691 and hills['regraded']['loweredDry']==635
assert hills['material']['fern']==1 and hills['stacks']==2622
assert walls['minOverlap']==2 and walls['points']==19433 and walls['unique']==18923
assert sha(doc/'夹道与水口降坡.csv')==hills['regraded']['sha']
notes=[
'紫碧山房以北补出内垣。园墙夹道的存在有图可据，模型中墙脚与门院的净距随现状调整。',
'大北门西翼沿北界向东舒展，顺应旧门桥。外垣与园内山脚间留出夹道。',
'穿过大北门东夹道小门，外垣沿北界向东，至西洋楼区向南折。小门的具体做法为推拟。',
'万花阵后山外的北垣，夹道向东再转南。X3558、Z119 是进水口，水在墙下，能从这里循沟一直通到七孔闸。',
'远看方河以东的外墙，向南不随岸线来回弯折。北渠在 X5104、Z575 横穿门墙，向东折过北汊桥，与南汊的水在更东处相接。',
'方河以南的北端在 X5084、Z716 与旧砂岩墙相接。此处可对照平滑砂岩与石墙的换料。',
'长春园东墙从七孔闸南行，经过夹道，在大东门北止住。与东墙水道接近处以现状水面避让。',
'大东门南段在东南隅内转，夹道随边界折回。闸、门、转角分开校读。',
'东楼门折角至秀清村门一带按勘察复出两道墙。第 1360 线沿两墙之间东行，从西扇进院。长沟另在南墙之外。',
'秀清村门向东续到两园相交处。横沟从南面贴墙经过，南岸另有一线。',
'太平村西侧随园界曲折南去，南端折向村口，留出门座。位置由多图与旧地物共同校定。',
'太平村西北侧沿横沟向东。窄水、西渠在墙下留有孔口，水面能沿四邻相连。',
'南门以东折入夹院，避开门座、横房和小径。细线可证有墙，墙厚与墙帽仍属推拟。',
'侧门以北从南门东垣分出，在西爽村北贴近旧门院。',
'侧门以南折向西爽村宫门。西南一带仍需与不同时期的添改图比对。',
'西爽村北夹院的长边，向东折到横房北。这里格局随地盘推排，墙高未见确尺。',
'北夹院内的短折墙。这里以细线和两端现有房屋定位，未据单张图追加题名。',
'西渠西岸随水向南，与船坞错开。图上横屋在水口偏南，不应把明间当成水口。',
'绮春园西北墙沿沟向东。西渠船坞旁短屋另有一段纵剖，选松风萝月正脊可看明间和两头的接墙。',
'松风萝月以北沿沟南侧向东。南北两墙与横沟并行。',
'绮春园东墙按单墙处理。东南折角、两道过水闸与临水屋舍在本页可查。',
'烟雨楼岛东桥迎会心处后山门。墙身顺坡收放，门旁两列补齐砖脚、灰墙及压顶，保留通口。',
'春泽斋西侧沿山嘴走向向南收束，石脚随地形升降，避免拉成等高直线。',
'生冬室河桶附近的短折墙。到旧墙收住，水面处查看挑梁与岸脚。',
'四宜书屋西南垣经山脊至翠潋水关。墙线与匾额分据样式雷图和额记，具体屋面推拟。',
'故宫 Y007 的红签标随墙大角门。门心在 X3021、Z2788，净口三格。向东十九格到桥面西端，起量处推拟。',
'南山经湛清轩一带至正觉寺，经过临水门户。坡面高程只代表当前模型。']
notes.extend([
'楼西北的墙沿西爽村南口转入楼后的夹道。墙脚在横河处留孔，地面、沟底和檐线分别处理。',
'从东北角向南，东侧山嘴与马道分列。沿墙转到环翠门北侧，墙头接门座。',
'从环翠门南端沿东墙下行，南池东南角在墙脚过水。此处保留水路，未增设第二座门。',
'沿南池南岸向西接南城关，墙外略留走道。图上两条起伏的山带与墙线分开。',
'城关西侧贴山而行，转向南角两排房。沿墙给房门留出出入的余地。',
'这道内墙向南依次在 Z2699、Z2838 让出两处水口。北接楼后横河，南通招凉榭北池，闸门尺寸和槽材仍属推定。',
'沿西夹道的外墙走，墙东是狭水。水带两头分别通过内墙的闸口向东接水，外墙没有对着两孔另凿缺口。',
'环翠门移到马道口以南。七格门洞上面有过梁，两侧墙头接门座。门额对应和屋面均待考。'])
notes+=[
 "天宇空明北横墙从末柱接向分园墙。小门在 X3368、Z214，南通东沟。旧路穿墙的 X3363 处不另设门，东面万花阵角门另走夹道。",
 "从小香幢后墙向东，在石峰外转北。墙帽分段升降，北端接云林石室一带的后垣。折角位置按现有山石推定。",
 "从如意门南翼折至东三间一侧，在东岸外绕成三折，给人行和河尾留地。样001-2、样1203均有此处单墙，折距随地形。故宫河道图中相对的水头是下一步查证之处，当前墙下尚未打通。",
 "从西南门东的小口向南。墙在横沟收岸处不断，土埂下留水，暗沟可否过水是模型推配。",
 "曲尺院的南界有两处短记，暂配三格门口。剖面末列重回起点，可以在两道短垣接头复核收边。",
 "两处大围地中的北围。近西北角的第一列在末尾重复，便于查看闭合。没有把其中的空地推作满院署房。",
 "南围与北围间保留长巷。两条平行横线分属前后两围，端点转向不同，依样图分别搭接。",
 "河上券和岸上角门同在一条墙线。券正中五列从 Y74 起券，东侧三格是陆门。纵剖中 Y70 至 Y73 之间留空处仍有上承。"
]
notes.append('从东山墙向西顺屋脊剖开。明间南北通行，端墙搭在山面上。中间的连续层主要是屋内梁枋，不能把它读作一堵实体墙。')
notes += ['过五孔闸西肩后看左手一列墙。墙从 X3400、Z685 斜向西南，在 X3364、Z839 接住水口西侧墙头，随即沿单跨接往南岸。图上可辨两垣，收分斜率依地势推定。','东列在西角楼后沿岸收回。X3404、Z819 留通往石钟的支路，石框上有过梁。出闸北行循正路可直接到万花阵，不必穿框。']
notes[9:10]=['沿横沟北岸从绿油门折向茜园。门柱上接过梁，院内步道穿门而行。删去先前误接在两墙之间的一线。','横沟的南岸属绮春园。与北岸各循本园墙线，沿岸通路和两处水口须分别核查。']
notes[38]='弓河东端两岸水头在墙下相对。模型留四十格水路向东折南接横沟，水面上仍为实墙。石涵净宽、顶盖和转弯为推拟，不能行舟。'
notes[42]='南围与北围之间保留长巷。临街一侧有两处退进，另有一座朱框横屋。X971 与 X763 两门明间各留三格穿行。相邻两列最少相接两层的地方在屋脊和过梁。'
notes.append('南围西院纵隔在 X787，两端接住 Z2773、Z2852 的横墙。隔墙高低与墙帽属推拟，取向参照故宫书00005462。')
assert len(data['sections'])==len(notes)==48
assert walls['lines'][42]['contacts']=={'4':758,'6':12,'2':40}
assert sha(doc/'48段墙身逐列.csv')==walls['wallCSV']
assert [a[0]for a in data['sections']]==[r['name'] for r in walls['lines']]
data['notes']=notes
html=(root/'web/wallsections65.html').read_text('utf8')
assert html.count('__MEASURED__')==1
page=html.replace('__MEASURED__',json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c'))
out=doc/'墙线与山势.html'
c.check()
out.write_text(page,encoding='utf-8',newline='\n')
print('PASS wallsections',len(notes),len(keys),sum(len(q[1])for q in data['sections']),out.stat().st_size,sha(out))
