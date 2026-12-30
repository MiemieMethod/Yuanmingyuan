"""从实际归档读取数字，并由核验通过的命令生成入园说明。"""
from edition import *
from collections import Counter
import nbtlib as nb
n,title,tag=sys.argv[1:4]
folder=base/'output'/title
checks=folder/'校核资料'
e=tmp/('edition'+n)
a=tmp/('audit'+n)
g=e/'圆明三园·复原游览'
l=nb.load(g/'level.dat')['Data']
q=get(checks/'总装回读.json')
data=get(checks/'导览验证.json')
paths=get(a/'walk-packed.json')
directions=get(a/'waymarks.json')
installed=get(tmp/('stage'+n)/'tablets/installed.json')
points=get(a/'register.json')
counts=Counter(r['status']for r in points)
v=get(e/'independent.json')
text=(checks/'压缩包原版验证.txt').read_text('utf-8-sig')
s=next(s for s in text.splitlines()if s.startswith('PASS version='))
state=dict(x.split('=')for x in s.split()[1:])
def count(key):return f"{int(state[key]):,}"
assert sha(folder/'圆明园三园.voxelsite')==q['sha256']
assert paths['paths']==directions['routes']*2 and paths['steps']>0
assert data['places']==len(get(e/'visits.json'))
assert len(points)==data['objects']
assert l['allowCommands']==1 and l['GameType']==1
assert str(l['LevelName'])==directions['title']
assert int(state['chunks'])==v['chunks']
assert len(get(tmp/('stage'+n)/'tablets/tablets.json')['tablets'])==installed['count'] if 'count'in installed else True
plates=len(get(tmp/('stage'+n)/'tablets/tablets.json')['tablets'])
codebook=folder/'导览/三园步行.html'
assert codebook.exists()
start=', '.join(str(int(l['Spawn'+dim]))for dim in 'XYZ')
file=folder/'圆明三园·Java 1.20.1.zip'
assert file.exists()
extra=sys.argv[4] if len(sys.argv)>4 else ''
features=Path(extra).read_text('utf-8-sig').strip() if extra else ''
body=f"""圆明园三园　·　{title}
Minecraft Java 版 1.20.1　　Archivox 离线总装　　实景与图档导览

一　从大宫门进园

解压「圆明三园·Java 1.20.1.zip」。将其中的 {tag} 文件夹放入 Java 版 1.20.1 所用游戏目录的 saves 里。确认能直接找到 saves/{tag}/level.dat。若有重名存档，请保留旧档，给新文件夹另取名。
在单人游戏中进入「{l['LevelName']}」。出生点 X、Y、Z 为 {start}。北为负 Z，东为正 X。平面以一米约两格重建，柱网、斜墙、瓦顶和曲线有方块取整误差。
世界已包含原版数据包，默认创造模式、和平难度，已开启指令。按 T 打开聊天栏，输入 /function ymy:menu，再打开聊天栏点击文字。远距离传送后请等区块与光照加载。

二　本轮入园路线

{features}

三　从脚边走到画里

/function ymy:baroque　打开观水法洋门目录。/function ygates:at/e_arch 看东洋门双卷，/function ygates:at/w_rear 看西夹门山花。/function ygates:trail/e 显示东线，/function ygates:trail/w 显示西线。在「导览/洋门与夹道.html」对读第 47、48 版的垂片，或在「导览/泽兰堂北台.html」逐步比对南北高差和踏面分隔。
/function ymy:obelisk　进方塔与盆树目录。/function yobel:at/e_lip 到东塔外盆，/function yobel:trail 点亮 84 格走线。/function yobel:at/w_lip 到西塔外盆。打开「导览/方塔与盆树.html」能分层查看并与铜版对读。
/function ymy:urn　进入阶前双器目录。点两边相同的部位可对照东西两器。/function yurn:at/e_front 到步线起点，/function yurn:trail 在近处点亮一次步线。转到「导览/阶前双器.html」可分层看器、查量读点或翻原图。
/function ymy:screen　进观水法。/function yscreen:at/seat 到御座，/function yscreen:glass 取望远镜。待鹿犬池、两座喷水塔和七级水帘都载入后，/function yscreen:play 全开并演示 30 秒，/function yscreen:stop 停止水花，/function yscreen:dry 全收，/function yscreen:wet 全开。四处开关由附近玩家共用。
/function ymy:cascade　看大水法七级水帘。先选池岸视点，/function ycascade:dry 收帘看石盘，/function ycascade:mouth 只看狮口，/function ycascade:lip 只看盘口，/function ycascade:falls 只看水帘与落点，/function ycascade:play 试水 30 秒。/function ycascade:wet 全开。紧邻的鹿犬与双塔各自控制。
/function ymy:spires　看东西十三层喷水塔。先点西塔或东塔的站位。用 /function yspire:dry 收水看石雕，/function yspire:small 看八十小管，/function yspire:big 看八大管，/function yspire:flower 看顶花，/function yspire:spill 看逐层溢水。用 /function yspire:wet 全开，/function yspire:play 演示水花约 30 秒。两池分别开关，同池玩家共享。管数按每池试排。
/function ymy:hunt　到大水法鹿犬池。到池边后可用 /function yhunt:dry 收水，/function yhunt:horn 只看鹿角水，/function yhunt:dog 只看犬口水，/function yhunt:play 演示 30 秒。远离池心后会停止演示。/function ywalk:go/563 沿鹿犬池看两座喷水塔，/function ywalk:go/1033 绕到墙根看石鱼。
/function ymy:xie　到谐奇趣。选「正看鱼口」或「北池南口」，待精细构件出现后演示水花。两池各有独立控制。/function ywalk:go/977 沿南池西岸登楼，走上层去北池。再用 /function ywalk:go/979 穿过阶下门，从下层回到南岸。
/function ymy:lan　打开兰亭。先选「修禊图」「屏北四诗」或溪边站位。靠近亭子待区块载入，再点「全程放杯」或「此处慢看」。同一世界共用一杯，/function ylan:stop 可收杯。
/function ymy:lion　看宫门月台双狮。点东狮看球，点西狮看幼狮，或用 /function ylion:relic 从旧照方向仰看。用 /function ywalk:go/851 绕西狮入门，从东狮背后绕回，反向用 /function ywalk:go/852。
/function ymy:wen　到文源阁。按楼层点经史子集，再选架号，等书架出现后抽函。到 /function ywen:read 看红封与印迹，点图名领手持图。去 /function ywen:deer 从月台看铜鹿。
/function ymy:fan　到水木明瑟看翎毛扇。先点「明间望扇」，等扇架出现。用 /function yfan:play 演四转，用 /function yfan:stop 停并回正。
/function ymy:measure　对照清音阁、乐奏均天、庆乐升平的三组间距，各有两个观察点和一条双向步道。

/function ywalk:menu　打开 {directions['routes']} 段步行导览。点起点传送出发，点地名看图证。沿金点和青箭前行，绿柱为终点。上层与下层分别按脚底高度选取。每次亮三分钟，可就地续亮。
/function ywalk:stop　收起个人路标。没有人点亮路线时不运行常驻指路任务。
/function ymy:walk　八条短游，每条三个停靠点，附建造依据。
/function ymy:boat　查原有的 {data['routes']} 段通航水路。另有 /function ymy:moon 三段三潭舟路，配三张锁定水路图。御舟模型固定在水上，可走入舱内。另乘普通游戏小船巡游。
/function ymy:geo　查建筑和地物。以 /function ymy:geo/r0754 查昙霏阁资料卡，用 /function ymy:geo/g0754 到现场。
/function ymy:tablet　查 {plates} 处题额。/function ymy:album 领四十景两套手持画本，/function ymy:daguan 看正大光明殿西山墙大观图。
/function ymy:scroll　到泽兰堂翻阅西洋楼铜版图。/function ymy:copper　对看西洋楼二十景。/function ymy:zodiac 看十二生肖水法。
/function ymy:book　领园册。/function ymy:atlas 领舆图。/function ymy:time 选时刻。

四　实景与材料

打开「导览/资料回查.html」可搜资料号、书名、画题和景名。点页码到 R 盘原卷，点景名到对应游览站或地物。单页与合订本、影印分卷与合册可互查。校核资料还包含「资料取用与卷页.csv」。

打开「导览/三园漫游.html」。在「导览/本版校订.html」按编号、景名或卷页查本版改动，按「步线」可直接查看新增和改道的走法。逐页变动另见「校核资料/增订卷页.csv」。保留整份导览文件夹和子目录。收录 {data['places']} 站、{data['photos']} 个取景画面、{data['panoramas']} 处全景、{data['detailPhotos']} 个地物近景和 {data['routes']} 条水路。「导览/观水法.html」可拆开五扇石屏，分组查看旧影与存档的 56 个落点。点「对照第43版」查看两次造型。也能叠读铜版和旧影、转看双鹤与御座、沿御道环视水法。「导览/水帘.html」可转看从存档读回的 7,954 个部件，依次查看七道落水，叠读原铜版的 19 个定位点。第 2、4 级的分界，盘体进深及水流参数均属推定。「导览/双塔.html」可旋看东西两座水塔、逐查 176 支喷管、核对七格方心及同一位置收水前后的视线。「导览/大水法.html」可转看十五件雕像、核图七十三的十三座、逐束看水线与落点，或循去程和回程寻找石鱼。「导览/谐奇趣.html」可分别拆看两池的 9,213 处细件，与石鱼照片、铜版原图叠看，逐步核对穿楼路线。「导览/兰亭.html」可旋看静态亭身、随杯穿过踏板、放大碑拓、对照样图与走线。「导览/大宫门.html」可旋看双狮、叠看旧照、比较尺数并沿月台步道查脚位。「导览/文源阁.html」可查阅书架、红封和印记。「导览/水木明瑟.html」可拨动扇轴、叠读立面并复核七项尺寸。「导览/戏场复尺.html」可拖动比较柱位，核对原图和两版存档剖面。「导览/海晏堂水钟.html」可转看十二座像、演示轮喷、对读版画与图录。「导览/三园戏台.html」可拆看戏楼、试演云椅、对读图纸并随脚位查看分层平面。「导览/五竹亭.html」可在铜版原图叠看十个柱脚、拆看竹饰，也可按楼层剖看海岳开襟。「导览/四华表.html」可逐层剖看双碑亭，拆看华表纹饰。「导览/万花阵.html」可自由行阵、查看原图和封口复核结果。另有「导览/三潭印月.html」，可循三条新水路，切换航图与鸟瞰。总图可检索地名、地物编号或底图标号。另有「导览/三园步行.html」供逐格看路线、高度和转折，点击地物编号可回到图档定位。离线图像按存档方块和装饰数据渲染，光照及材质与实际客户端会有差别。
图档索引对应 R 盘原目录「书画集子：圆明园画册集」，PDF 均以文件的页序计。清点 {data['sources']} 份原件、分册与节选，本轮导览直接引用 {data['cited']} 份，标注 {data['refs']:,} 处。573 号为《大美圆明园》，574 号为影片，以片头起计时。575 至 584 号为古建筑书选页，原书页码见对应书签。585 至 587 号为样式雷研究史、格局详解及勒鲁日图集。588 号《圓明園：清代皇家園居文化》卷首图据以核对地物，书中图样和说明用于区分年代。原资料移动后绝对路径链接需同步更换。资料 152《圆明园的故事》文件第 227 页有残损，228 至 296 页未能从该本读取。目录清点和逐页可读性检查不能证明每幅图都能复原毁前原貌。
现有 {len(points):,} 条建筑和地物记录。已建 {counts['已建']}，概括 {counts['概括']}，留白 {counts['留白']}，异期 {counts['异期']}。前两类可到访，后两类只留资料卡。分类依据见「建筑与地物索引.csv」与「地物资料定位.csv」。未确认位置、仅有早年图像或同治拟建的内容不自动列入 1860 年实体。推拟的色彩、室内器用、台阶和植物另见各景说明。

五　导入 Archivox

用支持总装导入的 Archivox 打开「圆明园三园.voxelsite」。档案内部修订号为 {q['siteRev']}，共 {q['units']} 个单元、{q['cells']:,} 个非空方块。导入遇到已有同标识的总装时，保留原工程并在导入的副本内查看。档案保留现场第 {q['prior']['siteRev']} 版七单元的重组记录，用于对照来路。这里提供独立总装文件，未覆盖桌面工程的历史库。
编辑整体和分区可用 Archivox。游戏内游览、地图题额、画本、展示框、篷舟细件、养雀笼活动铁花门、三潭石塔细件与航图、八面亭花板及细件、安佑宫四柱雕件、五竹亭北扇、清音阁云椅试演、海晏堂十二座像和手动轮喷、水木明瑟翎毛扇细件与演示、文源阁抽函、案上书影、铜器细部与手持图、大宫门铜狮细作、兰亭图诗双面碑和曲水流觞、谐奇趣两池细件及水花、大水法鹿犬、卷尾兽、石鱼及十八束水、两翼水塔的石雕细件与分组水线、万花阵问路、水法指令和世界设置以配套 Java 存档为准。用总装另行导出游戏世界不会自动附带这些内容。

六　核验范围

从最终 ZIP 以 Java 1.20.1 原版类库复读 {count('regions')} 个区域文件、{count('chunks')} 个区块、{count('maps')} 份地图数据及 {count('functions')} 个函数中的 {count('instructions')} 条指令。复核额面、钟盘、四方彩绘、多宝塔龛饰、铜版展架、东壁花卉、霞蔚楼书架、湖东线法画、八面亭南座花板、兰亭碑正反两面及西壁大观图的挂点、朝向、展示框标识与图像色号。核验记录随「校核资料」保存。
步行按玩家宽 0.6、高 1.8 格的站姿，在方块中心间扫描原版静态碰撞体。普通上阶和落差按 0.6 格限值判定。西堤桥头已加石阶，所有导览线都可直接步行。已从成品 ZIP 的 {paths['chunks']} 个区块复核 {paths['paths']} 个方向、{paths['steps']:,} 个相邻步。没有在客户端实走，多人推挤、操作时机、船只惯性和后续方块更新仍需实机观察。
程序源码快照和校验值见「校核资料」。源码保留建设时各批记录，图档、渲染缓存及本机测试环境另存。各批记录中的相对图链需配合原工作目录。使用游戏存档和导览无需运行源码。
"""
with zipfile.ZipFile(file)as z:
    entries=set(z.namelist())
    for key in re.findall(r'/function ((?:ymy|ywalk|ymytea|ymaze|ygate|ystage|yzodiac|yfan|ywen|ylion|ylan|yxie|yhunt|yspire|ycascade|ygates|yobel|yurn|yscreen):[a-z0-9_/]+)',body):
        ns,k=key.split(':')
        assert tag+'/datapacks/three_gardens/data/'+ns+'/functions/'+k+'.mcfunction'in entries,key
write(folder/'先读我.txt',body)
print('OK',title,len(body))
