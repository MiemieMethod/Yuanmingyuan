from mazepath import *
from rotundabase import raw
import shutil,base64
from pathlib import Path
target=CACHE.parent/('guide'+CACHE.name[5:])
out=target/'万花阵'
assets=ROOT/'web'
props=[
'南面两根主柱之间，花板在下、透栏在上。券肩的卷草、上部三朵饰花和穹顶宝珠按第五幅铜版放样。',
'拾级向北，正面栏杆和花板截住中路。西翼向左，东翼向右，绕到背面方能入亭。',
'中间一朵团花，两旁菱格与卷叶在原版地图上分成五列三排。两侧深浅略异，保留版画墨线。',
'细看四攒栏杆，左右两耳回卷，留空处能看到亭内。出檐与栏厚为补形。',
'从亭内向南望，栏杆背面未另贴花纹。北面开口接环阶，栏外可看南折墙。',
'两侧小柱承接弧券，券肩反卷。额枋上三组贝叶状饰件的间距按画面取样。',
'前坡沿正面排十九道小瓦垄。在铜版近处按可见瓦口估排，转角及背坡没有沿用这一计数。',
'上亭小柱的柱脚及柱头收在穹顶，顶珠的颜色与柱盘厚度有推拟。',
'东阶向北渐升，人在主柱之外。出挑南阶为共同入口。',
'从北面看圆台。旧稿可直接登阶，新稿在外缘收圆，先从南面上台，再沿任一侧转来。',
'地样的南伸阶宽约五格半、进深四格多。两侧窄带随圆弧逐步升高。',
'从跨渠桥北望。门墩、两门之间的纵向铺缝与首道弧墙互相遮挡。',
'从台前看腰果池和北楼，临水转折处按地样定位置。',
'沿阵门中线向北，圆亭、腰果池、北楼与冈亭依次出现。',
'看南面小坡、穹面压条和上亭之间的交接。背坡颜色与进深不以透视图定实。',
'台外西翼从柱外向北抬升。西阶和东阶通向同一个入口。',
'回看花园门北面。铜版第四幅提供反向参照。']
copper='资料 200 · 文件页 8 · 第五幅'
plan='资料 3 · 文件页 131 · 图 79'
pairs=[
('南立面','copper',copper,'画面下部是伸出圆台的南阶，沿台两侧都能看见踏步。亭后还有北楼，屋脊线有重叠。','face','保留八柱开间与穹顶，重点描出近处的主柱、花栏、双线券与小亭。'),
('圆台与南阶','circle',plan,'量圆台外径约 322 像素，展开约 22 格。南阶约 80 × 64 像素。','circuit','正交外径约 21 格。踏面五格宽，伸出四格。环阶在台北合流。'),
('环阶收头','trial221','资料 5 · 文件页 255 · 图 221','西南墙线和环阶比较清楚。上部有残缺，与图 79 可能同源。','north','从亭北看台外缘。撤去旧版另开的北直梯，保留台上的北向入口。'),
('花板正面','seat',copper,'外边框在中央下弯，花心左右的菱格明暗和线迹不同。','relief','沿上下边各取三点校正弧形，按比例留边，以 640 × 384 个地图像素拼合。'),
('另一本印样','proof','资料 159 · 第五幅单张','用同一局部对齐资料 200。两本属于同版图像，不把重印本计作独立的营造资料。','relief','按版面浅深取石灰色阶，色号来自 Java 地图调色板。花板为平面图，框边做出浅凸。'),
('四攒透栏','railarch',copper,'从次柱之间可辨四个栏杆单元。每攒上部有束腰，下部向两侧翻出一对卷耳。','rail','对照四条中心线，镂空处可以看透。没有把整张铜版粘在柱间。'),
('券肩卷叶','railarch',copper,'半圆券内外有窄边，两肩向里卷。券下是细次柱，主柱靠外。','arch','弧圈用短石条拼出，三朵饰件夹在上下两道额线之间。'),
('前坡瓦口','crest',copper,'前坡瓦垄向下排开，小穹面下有成对的托卷。','roof','按画中瓦口疏密估排十九垄。压条、瓦当、穹脚以浅色相间。'),
('穹顶小亭','crest',copper,'穹顶上层可见小柱、托座与顶珠。外侧横向长脊属于后景。','crown','座下罩面和柱间留出透空，顶珠尺寸按主穹的宽度取近似值。'),
('踏跺与柱外阶','stair',copper,'东西两面花板和正面纹样有别。踏步在外栏与亭座夹道内转入后侧。','east','从东南看两侧台阶的相对位置。斜面雕刻仍以方块概括。'),
('南桥与两墩','southern',copper,'注意两侧门墩的转肩和桥面铺缝。几处资料对桥面材料的表达不完全相同。','bridge','保留木面和石肩。正中纵带在门内遇横缝换向。'),
('从阵内回望','back','资料 200 · 文件页 7 · 第四幅','从北向南回望花园门，能看到券门和墙面之间的关系。','garden','在阵内换一个方向看门与渠桥。此处只作方位对照。'),
('腰果池','poolplan',plan,'圆台以北，水边折向两翼，台面另有边墙。','pool','游线从西侧上台，沿池肩回中路。'),
('四门与阵道','sample',plan,'地样有多处贴签，南北门在中轴上，东西两门分设两侧。','over','导览按区块实走重算。下方可叠看图样和方块轮廓。')]
def render():
    check()
    out.mkdir(exist_ok=True)
    tree=get(work/'connections.json');graph=get(work/'graph.json');views=get(work/'views.json')
    assert len(views)==len(props)==17 and len(tree['table'])==graph['total']
    room=get(work/'room.json');arr=(work/'room.bin').read_bytes()
    assert digest(arr)==room['digest']
    data=dict(**tree,views=views,tests=graph['tests'],props=props,pairs=pairs,model=base64.b64encode(arr).decode())
    def copy(f,g):shutil.copy2(f,g);assert g.read_bytes()==f.read_bytes()
    for folder in ['paper','scene']:
        for f in (work/folder).glob('*.webp'):copy(f,out/f.name)
    copy(work/'map.png',out/'map.png')
    copy(assets/'maze-room.js',out/'立体.js')
    copy(assets/'maze-guide.js',out/'导览.js')
    (out/'底本.js').write_text('const MAZE='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n','utf8')
    page=(assets/'万花阵.html').read_text('utf8')
    # 本地 HTML 导入 WebGL 图像不能依赖文件域同源。将花板嵌入，其他图件仍可直接单独读图。
    page=page.replace('src="万花阵/map.png"','src="data:image/png;base64,'+base64.b64encode((out/'map.png').read_bytes()).decode()+'"')
    (target/'万花阵.html').write_text(page,'utf8')
    p=target/'三园漫游.html'
    page=p.read_text('utf8')
    if '万花阵.html'not in page:
        key='<a class="on-foot" href="三潭印月.html">三潭舟行</a>'
        assert page.count(key)==1
        p.write_text(page.replace(key,key+' <a class="on-foot" href="万花阵.html">万花阵</a>'),'utf8')
    p=target/'atlas.js';js=p.read_text('utf8')
    if 'function mazeLink('not in js:
        link="""function mazeLink(n){
 if(![76,154].includes(+n))return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="万花阵.html"><span>万花阵</span><b>从四门入亭，叠看地样与复原</b><span>打开 ↗</span></a>'
}
"""
        key='function moonsLink(n){'
        assert js.count(key)==1;js=js.replace(key,link+key)
        for arg in ['q.parent','p.no']:
            old='$'+'{moonsLink('+arg+')}'
            assert js.count(old)==1
            js=js.replace(old,'$'+'{mazeLink('+arg+')}\n '+old)
        p.write_text(js,'utf8')
    assert js.count('$'+'{mazeLink(')==2 and js.count('万花阵.html')==1
    for v in views:
        for k,flag in [('',None),('-coarse','c'),('-dusk','d'),('-old','a')]:
            if flag and flag not in v[7]:continue
            assert (out/(v[0]+k+'.webp')).exists()
    for row in pairs:
        assert (out/(row[1]+'.webp')).is_file()and row[4]in [v[0]for v in views]
    print('PASS Maze guide',len(views),len(pairs),len(data['tests']),len(data['routes']),len(list(out.iterdir())))
if __name__=='__main__':render()
