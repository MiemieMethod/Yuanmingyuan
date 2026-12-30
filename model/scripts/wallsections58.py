"""自包含的山势平面与墙线剖面，模型高程来自地表底图，剖面来自发行档。"""
from pathlib import Path
import json,hashlib,base64
import compose as c
from stage import CACHE
root=c.ROOT
audit=root/'tmp/audit68'
doc=audit/'随墙角门与苏堤桥廊'
assert CACHE==root/'tmp/stage68'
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
assert keys==set(range(1593,1676)) | {965,1092,1502,1503,1504,1540}
data['stands']=[dict(id=g['id'],x=g['place'][0],z=g['place'][2],name=g['name'])for g in reg if g.get('place')]
assert len(data['stands'])==1617
assert hills['raised']==1453662 and hills['material']['stone_bricks']==1431 and hills['soils']==1452229
assert hills['untopped']==[[2548,173,68,69,'dirt'],[2548,174,68,69,'dirt']]
notes=[
'紫碧山房以北补出内垣。园墙夹道的存在有图可据，模型中墙脚与门院的净距随现状调整。',
'大北门西翼沿北界向东舒展，顺应旧门桥。外垣与园内山脚间留出夹道。',
'穿过大北门东夹道小门，外垣沿北界向东，至西洋楼区向南折。小门的具体做法为推拟。',
'万花阵以北的内垣沿夹道折转，保留内外两线与东向短段。迎向旧墙的端头不再重复砌体。',
'方河以南的北端在 X5084、Z716 与旧砂岩墙相接。此处可对照平滑砂岩与新增石墙的换料。',
'长春园东墙从七孔闸南行，经过夹道，在大东门北止住。与东墙水道接近处以现状水面避让。',
'大东门南段在东南隅内转，夹道随边界折回。闸、门、转角分开校读。',
'东楼门折角至秀清村门一带按勘察复出两道墙。此段在横沟以北，门口不加横挡。',
'秀清村门向东续到两园相交处。横沟从南面贴墙经过，南岸另有一线。',
'太平村西侧随园界曲折南去，南端折向村口，留出门座。位置由多图与旧地物共同校定。',
'太平村西北侧沿横沟向东。窄水、西渠在墙下留有孔口，水面能沿四邻相连。',
'南门以东折入夹院，避开门座、横房和小径。细线可证有墙，墙厚与墙帽仍属推拟。',
'侧门以北从南门东垣分出，在西爽村北贴近旧门院。',
'侧门以南折向西爽村宫门。西南一带仍需与不同时期的添改图比对。',
'西爽村北夹院的长边，向东折到横房北。夹院格局参看第五十六版对照册。',
'北夹院内的短折墙。这里以细线和两端现有房屋定位，未据单张图追加题名。',
'西渠西岸随水向南，与船坞错开。看水道时也可在上一版对照册中查看船坞和北口。',
'绮春园西北墙下接松风萝月一带，山门以通行需要和图上折点综合安排。',
'松风萝月以北沿沟南侧向东。南北两墙与横沟并行。',
'绮春园东墙按单墙处理。东南折角、两道过水闸与临水屋舍在本页可查，上一版另有图证。',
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
'楼西的内墙沿狭水往南，南端折向池角，在运料门内横房一带收头。',
'西夹墙围着独立水带，内外墙间留水。便门位置依通行需要暂定，南北两端分别封口。',
'环翠门移到马道口以南。七格门洞上面有过梁，两侧墙头接门座。门额对应和屋面均待考。'])
notes+=[
 "北排横房的末柱与分园墙之间缺了五十格。依样1203的单线补齐，旧路曾在 X3363 穿过墙脚。未见足以在此开门的图证。",
 "从小香幢后墙向东，在石峰外转北。墙帽分段升降，北端接云林石室一带的后垣。折角位置按现有山石推定。",
 "从如意门南翼折至东三间一侧，在东岸外绕成三折，给人行和河尾留地。样001-2、样1203均有此处单墙，折距随地形。",
 "从西南门东的小口向南。墙在横沟收岸处不断，土埂下留水，暗沟可否过水是模型推配。",
 "曲尺院的南界有两处短记，暂配三格门口。剖面末列重回起点，可以在两道短垣接头复核收边。",
 "两处大围地中的北围。近西北角的第一列在末尾重复，便于查看闭合。没有把其中的空地推作满院署房。",
 "南围与北围间保留长巷。两条平行横线分属前后两围，端点转向不同，依样图分别搭接。",
 "河上券和岸上角门同在一条墙线。券正中五列从 Y74 起券，东侧三格是陆门。纵剖中 Y70 至 Y73 之间留空处仍有上承。"
]
assert len(data['sections'])==len(notes)==42
data['notes']=notes
html=(root/'web/wallsections58.html').read_text('utf8')
assert html.count('__MEASURED__')==1
page=html.replace('__MEASURED__',json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c'))
out=doc/'墙线与山势.html'
c.check()
out.write_text(page,encoding='utf-8',newline='\n')
print('PASS wallsections',len(notes),len(keys),sum(len(q[1])for q in data['sections']),out.stat().st_size,sha(out))
