"""Published read-only review copy of the first vanilla-checked joined edition."""
from pathlib import Path
import zipfile,json,re,hashlib,shutil
base=Path(__file__).resolve().parents[1]
def guard():
    if (base/'PAUSE').exists(): raise InterruptedError()
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
src=base/'tmp/edition03'
save=src/'圆明三园·复原游览'
dst=base/'output/第二轮校验版'
temp=base/'tmp/partial03'
guard()
assert not dst.exists()
temp.mkdir(parents=True,exist_ok=True)
info=json.loads((src/'圆明园三园.voxelsite.json').read_text('utf8'))
results=json.loads((src/'independent.json').read_text('utf8'))
assert info['compounds']==results['entities']==2839 and info['samples']==5960
assert sha(src/'圆明园三园.voxelsite')==info['sha256']
raw=(base/'tmp/vanilla03.log').read_text('utf8')
line=next(r for r in raw.splitlines() if r.startswith('PASS '))
assert 'chunks=86990' in line and 'signs=89' in line
(temp/'原版组件验证.txt').write_text('在只读副本中调用 Java 1.20.1 原版类库校验，未启动服务器或客户端。\n'+line+'\n',encoding='utf-8-sig')
for file in ['圆明园三园.voxelsite','圆明园三园.voxelsite.json','游览坐标.csv']:
    shutil.copy2(src/file,temp/file)
shutil.copy2(base/'atlas/四十景异本对照.csv',temp)
shutil.copy2(src/'independent.json',temp/'逐区块复读.json')
shutil.copy2(base/'data/Archivox-LICENSE',temp/'Archivox-LICENSE.txt')
shutil.copy2(base/'data/Archivox-NOTICE.md',temp)
zipname=temp/'圆明三园·Java 1.20.1.zip'
with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as f:
    for p in sorted(save.rglob('*')):
        guard()
        if p.is_file():f.write(p,'Yuanmingyuan_1860_v2/'+p.relative_to(save).as_posix())
with zipfile.ZipFile(zipname)as f:
    for entry in f.infolist():
        guard()
        assert entry.filename.startswith('Yuanmingyuan_1860_v2/')and '..'not in entry.filename
        p=save/entry.filename.split('/',1)[1]
        assert f.read(entry)==p.read_bytes()
    assert sum(1 for n in f.namelist()if n.endswith('.mca'))==88
(temp/'先读我.txt').write_text("""圆明三园  |  第二轮校验版

从大宫门入园
解压 Java 压缩包，把含 level.dat 的 Yuanmingyuan_1860_v2 整个文件夹放进所用 1.20.1 实例的 saves 目录，按单人游戏方式打开。支持原版，不需要模组。请给这个存档保留独立目录。已开创造、和平与指令，白昼及天气固定，随机刻和火焰蔓延关闭。起点在圆明园大宫门外，面向北。
在聊天框输入 /function ymy:menu 选景，/function ymy:book 取书。可直接用 /function ymy:s003 看正大光明，/function ymy:s020 看万方安和，/function ymy:s057 前往蓬岛瑶台，/function ymy:s078 前往海晏堂。坐标表列出平面图的 105 景及 53 个补充点。书中部分长景名有缩写。

校核方法
Java 版的数据版本为 3465。原版 1.20.1 类库读入所有区域、区块与方块调色板，实例化区块中的方块实体并解析数据包命令。另一套独立读取器将方块逐格对比合成数据。校验记录同目录提供。还没有在游戏里实际加载游览。后续版本会继续修订。

在 Archivox 中检查
同目录的 .voxelsite 为 298 个可编辑单元的完整独立总装档案。使用原先“圆明园三园”的场地编号、北向与基底。它保留了题额和方块实体。原有场地的桌面实时提交单独进行，进度和本文件不同。软件导入遇同一编号会建立分支。请保留原场地。游览菜单和书册是 Java 存档独有的数据包。

年代与尺度
据资料能判断的最晚焚前格局复原。底图为乾嘉中叶的三园平面图，尽量以道光、咸丰实录互校。题画与样式房方案不能等同于同时实测。每米约两格，东为 X 正向，南为 Z 正向。画册所缺年代或尺寸不明处按参考图推定，颜色、室内器用、树木、水花及部分舟船为艺术配置。喷泉以玻璃方块表现。《圆明园的故事》所给 PDF 从第 227 页起残损，缺失内容未据以复原。更多取舍见项目 notes 及 atlas。
""",encoding='utf-8-sig')
(temp/'SHA256.txt').write_text('\n'.join(sha(p)+'  '+p.name for p in sorted(temp.iterdir())if p.is_file()and p.name!='SHA256.txt')+'\n',encoding='utf8')
guard()
assert temp.resolve().parent==(base/'tmp').resolve()and dst.resolve().parent==(base/'output').resolve()and not dst.exists()
temp.rename(dst)
print('verified',[(p.name,p.stat().st_size)for p in dst.iterdir()if p.stat().st_size>200000])
