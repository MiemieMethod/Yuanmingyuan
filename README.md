# 圆明三园复原

从圆明园大宫门向北走，沿前朝中轴穿过正大光明殿，再顺九洲湖岸入园。也可以从下方的景名查起，先看图据，再到 Minecraft 里找同一个位置。

[进入三园漫游](https://miemiemethod.github.io/Yuanmingyuan/)　·　[全园复核](https://miemiemethod.github.io/Yuanmingyuan/全园复核.html)　·　[浏览发行版本](https://github.com/MiemieMethod/Yuanmingyuan/releases)　·　[复查方法](docs/复查.md)

## 怎样游览

初次游览推荐 [下载第 70 版轻装存档](https://github.com/MiemieMethod/Yuanmingyuan/releases/download/v70/Yuanmingyuan_Java_1.20.1_v70_compact.zip)，使用 **Minecraft Java 版 1.20.1**。它保留整幅地形、建筑、展示实体、地图画和全部双向引导。分文件原版留作研究与复查，载入时需要更多内存。见[两版对照与实机测试](docs/轻装版.md)。

解压一次，把含有 `level.dat` 的 `Yuanmingyuan_1860_v70_compact` 文件夹放入当前实例的 `saves`。请保留 `datapacks/three_gardens.zip` 的压缩状态。请另存已有的同名世界，避免覆盖自己的修改。

- `/function ymy:menu` 打开总目。
- `/function ymy:geo/g0001` 到大宫门阶前，`/function ymy:geo/r0001` 查建造取舍。
- `/function ymy:court69` 查看沿用的第 69 版选线。输入 `/function ywalk:go/3925` 从明春门循夹道向北，或以 `/function ywalk:go/4695` 穿过绿油门、铁门。
- `/function ywalk:menu` 选择步行路线。途中输入 `/function ywalk:stop` 结束指引。

指令需要游戏内的命令权限。总装文件供 [Archivox](https://github.com/ariamather/Archivox) 使用。两种文件各有用途，Java 存档含游戏内导览、地图画和展示实体，单独导入即可。

## 观水法的白石取光

在观水法与大水法之间转身，可以比较两侧白石的受光。两座券门、五扇石屏及相邻石件原来从台基内部采光，部分光影下会呈深黄褐色。第 70 版的两种 Java 存档现按露天条件给这些构件取光，保留铜鹤、陈设与丝织物的原色。实际明暗仍随时辰和光影变化。

这次只调整 15 组共 28,589 个方块展示实体的亮度记录。实体位置、旋转、比例、材质和通行空间不变。三组实体的生成代码见[石屏](model/scripts/screensave.py)、[券门](model/scripts/baroquesave.py)和[方塔](model/scripts/obelisksave.py)。下载地址不变，更新前请另存已有游玩进度。

## 第 70 版地面修订

在上下天光楼后看山脚入水，沿万方安和东堤过石桥，再到山高水长看平川和汊口。修订了整地留下的方角、直落的土壁和局部空坪。两种存档、总装和导览底图已同步。旧下载与新下载同名，更新前请保留自己玩过的世界。

[拖动对比三处岸线](https://miemiemethod.github.io/Yuanmingyuan/岸线复核.html)　·　[地表修订记录](docs/岸线.md)

## 第 70 版屋面

站在大宫门侧面，可以看到瓦垄从前坡翻过卷顶。到慎德堂和如园延清堂，再比较三卷不同的高低和转折。安佑宫等有正脊的建筑保留脊饰。步行路线和景点坐标保持不变。

[三处同机位对照](docs/屋面.md)　·　[26 处屋面考订](catalog/屋面考订.csv)　·　[分型与筛选记录](catalog/屋面分型.csv)

## 版本和依据

第 70 版共登记 2,396 项地物，2,360 项设有到访点。已建 724 项，概括 1,636 项，异期 36 项。收录 2,433 条双向步行路线。

复原目标为 1860 年焚毁前的圆明园、长春园和绮春园。图档的年代和表现方法有差别。样式房绘图、清代图像、地形与遗址调查用于互证。图上隔墙相对的路口或水口会结合其他材料核查。相邻景物可能取自不同阶段，门扇、步级、墙厚、结构收头与陈设常需推拟。阅读时请把“表现”和“依据”分开看。前者指建造状态，后者记录史料支持程度。

| 想查什么 | 从哪里开始 |
| --- | --- |
| 某一处的位置、命令、依据和推拟 | [建筑与地物索引](catalog/建筑与地物索引.csv) |
| 资料名称、文件页序与定位依据 | [地物资料定位](catalog/地物资料定位.csv) |
| 主景与资料的关系 | [逐景资料定位](catalog/逐景资料定位.csv) |
| 位置、朝向与俯仰 | [游览坐标](catalog/游览坐标.csv) |
| 场景、地势及合成顺序 | [合成器](model/compose.py) · [分区](model/zones) · [地势](model/earth.py) |
| 步行碰撞与引导 | [碰撞形状](model/walkshape.py) · [路线](model/walkroute.py) |
| 发布数据和复查边界 | [复查说明](docs/复查.md) |
| 第 69 版地物、路线与推拟 | [456 项对照](catalog/本版地物改订.csv) · [132 条新增路线](catalog/一百三十二线.csv) · [原留白](catalog/原留白二十处.csv) |
| 全园核验与静态模型 | [复核总表](catalog/全园复核摘要.csv) · [重建脚本](tools/rebuild.py) |

## 本地查阅

安装 Python 3.11 或更高版本后，在项目根目录运行。以下两项只使用标准库。

```sh
python tools/explore.py 查 正觉寺
python tools/explore.py 核
```

要从源码重建并核对静态模型，可使用 Python 3.12 按[构建说明](docs/复查.md)生成网格。

欢迎通过 Issues 提交更正。带上地物号、游戏版本、坐标和可复查的卷页或公开链接，便于判断图纸异期、地物重名和游戏内遮挡。请勿在议题中上传未获许可的书籍、录像或个人资料。

## 使用许可

原创程序代码采用 [MIT](LICENSE)。原创地图与原创图文采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans)。再使用时请注明作者、项目与版本，附许可链接，注明是否改动。改编内容须以相同方式共享，非商业使用。第三方内容保留原有权利。详见[署名与范围](NOTICE.md)。

这是社区复原项目，与 Mojang、Microsoft 和各馆藏机构无隶属关系。
