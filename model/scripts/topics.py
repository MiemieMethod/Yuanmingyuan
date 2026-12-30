"""将整园导览过长的横排入口收在一个键盘、触屏都可打开的目录。"""
from stage import ROOT,CACHE
from compose import check
import re,shutil
from html import escape
def run():
    check()
    dest=ROOT/'tmp'/('guide'+CACHE.name[5:])
    p=dest/'三园漫游.html'
    groups=[
      ('入园与行路',[
        ('三园地势','对照六条山水断面，查看桥下水面与两岸接路','地物/0550'),
        ('本版校订','比对前版近景，查增订卷页与步线','地物/0193'),
        ('三园寻路图','选两处地物或点地图，沿方块查找步行路线','地物/1458'),
        ('三园步行','看脚位和双向路标','图册/001'),
        ('三园八线','从八条短线开始','图册/003'),
        ('三段步行','细看桥头、洞门与台阶','图册/027'),
        ('泽兰堂北台','对照样 076-3，逐段看东西阶的高差','地物/1214'),
        ('万花阵','看亭、认路，试走花阵','地物/0782'),
        ('三潭印月','对照塔孔，沿水路看三塔','地物/0486'),
        ('福海舟样','转看舱室与舵','地物/0594'),
        ('存疑八景','查看尚难定案之处','图册/057')]),
      ('戏楼、宫苑与水法',[
        ('洋门与夹道','转看四座门，沿两道弧形石路到泽兰堂','洋门与夹道/机位/e_view-java'),
        ('方塔与盆树','分看爪承、素圈与三层剪叶，核对塔与门的距离','方塔与盆树/机位/e_front-java'),
        ('阶前双器','转看兽足与盘沿，核对两器图证','阶前双器/机位/court-java'),
        ('观水法','拆看五扇石屏，登御座看水','观水法/画面/stair-java'),
        ('水帘','逐级看水，叠读龛壁和铜版','水帘/画面/lion-java'),
        ('双塔','转看大水法方塔，逐管试水，量读塔脚','双塔/画面/main-java'),
        ('大水法','转看鹿犬，叠看十三座，沿两塔寻找石鱼','大水法/图册/wings-java'),
        ('谐奇趣','转看翻尾石鱼，叠看铜版，穿楼到北池','谐奇趣/图册/body-java'),
        ('兰亭','放杯过曲水，翻看双面碑和地盘','兰亭/图册/garden-day'),
        ('大宫门','从月台看双狮，与原书旧照叠看','大宫门/hero'),
        ('文源阁','登三层书楼，按四部查架抽函','文源阁/over'),
        ('水木明瑟','拨动曲拐，对读翎毛扇立面','水木明瑟/front'),
        ('戏场复尺','按原样读柱距，比较前后两版','戏场复尺/s11-java'),
        ('三园戏台','剖看三层戏楼，试演云椅','三园戏台/景/entire-dusk'),
        ('海晏堂水钟','转看十二座像，试演轮喷','海晏堂水钟/景/high'),
        ('五竹亭','竹饰、柱脚与海岳开襟','地物/0786'),
        ('四华表','立柱和双碑亭的雕饰','地物/0391'),
        ('养雀笼铁花门','看旋转门扇与花纹','地物/0772'),
        ('西水车房','看轮轴、石槽与提水用具','地物/0793')]),
      ('书画与器用',[
        ('资料回查','按书名、景名与原件号回查','图册/002'),
        ('双本对读','并看四十景的不同画本','图册/015'),
        ('匾额图录','查原字、出处与檐下站位','地物/0086'),
        ('双鹤斋七额','在廊院间找七处匾额','地物/0441'),
        ('四部归架','看霞蔚楼书格与书函','地物/1244'),
        ('湖东线法画','读画墙里的街巷','地物/0815'),
        ('南山茶事','细看泽兰堂茶具','地物/1236')])]
    t=p.read_text('utf8')
    if '<!-- topics -->'in t:t=t.split('<!-- topics -->')[0]+'</body></html>\n'
    if 'href="三园寻路图.html"' not in t:
        at='<a class="on-foot" href="三园步行.html">'
        assert t.count(at)==1
        t=t.replace(at,'<a class="on-foot" href="三园寻路图.html">寻路</a> '+at)
    known=set()
    chunks=[]
    for title,rows in groups:
        part='<section><h3>'+title+'</h3>'
        for name,note,preview in rows:
            assert (dest/(name+'.html')).exists()and (dest/(preview+'.webp')).exists(),(name,preview)
            known.add(name)
            part+='<a href="'+escape(name)+'.html"><img alt="" loading="lazy" src="'+escape(preview)+'.webp"><span><b>'+name+'</b><small>'+note+'</small></span></a>'
        chunks.append(part+'</section>')
    htmls={f.stem for f in dest.glob('*.html')}-{'三园漫游'}
    assert htmls==known,(htmls-known,known-htmls)
    assert set(re.findall(r'class="on-foot" href="([^"]+).html"',t))<=known
    assert '<button id="manual">'in t
    body='<dialog id="topicList" aria-labelledby="topicTitle"><div class="topicTop"><h2 id="topicTitle">三园专题</h2><button type="button" autofocus id="topicClose">关闭 ×</button></div><div class="topicGrid">'+''.join(chunks)+'</div></dialog>'
    if 'id="topicOpen"'not in t:
        t=t.replace('<button id="manual">','<button type="button" id="topicOpen" aria-haspopup="dialog" aria-controls="topicList">专题<span>导览</span></button><button id="manual">')
        t=t.replace('</head>','<link rel="stylesheet" href="专题.css">\n</head>')
    t=t.replace('</body>','<!-- topics -->'+body+'<script src="专题.js"></script></body>')
    assert t.count('id="topicOpen"')==t.count('id="topicList"')==1
    for ext in ('js','css'):shutil.copyfile(ROOT/('web/topics.'+ext),dest/('专题.'+ext))
    p.write_text(t,'utf8')
    sheet=dest/'atlas.js'
    script=sheet.read_text('utf8')
    if 'function lanLink(n)'not in script:
        at='function muralLink(n=0) {'
        assert script.count(at)==1
        fn="""function lanLink(n){
 if(+n!==25)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="兰亭.html"><span>坐石临流</span><b>放杯穿亭，读两面碑</b>'+icon('next')+'</a>'
}
"""
        script=script.replace(at,fn+at)
        for field in ['p.no','q.parent']:
            tag='${gateLink('+field+')}'
            assert script.count(tag)==1
            script=script.replace(tag,'${lanLink('+field+')}\n '+tag)
        sheet.write_text(script,'utf8')
    assert script.count('${lanLink(')==2 and script.count('兰亭.html')==1
    if 'function xieLink(n)' not in script:
        at='function lanLink(n)'
        assert script.count(at)==1
        fn="""function xieLink(n){
 if(![74,155,156].includes(+n))return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="谐奇趣.html"><span>谐奇趣</span><b>看石鱼和三层水法，穿楼到另一池</b>'+icon('next')+'</a>'
}
"""
        script=script.replace(at,fn+at)
        for field in ['p.no','q.parent']:
            tag='${lanLink('+field+')}'
            assert script.count(tag)==1
            script=script.replace(tag,'${xieLink('+field+')}\n '+tag)
        sheet.write_text(script,'utf8')
    assert script.count('${xieLink(')==2 and script.count('谐奇趣.html')==1
    if 'function huntLink(n)' not in script:
        at='function xieLink(n)'
        assert script.count(at)==1
        fn="""function huntLink(n){
 if(![79,80,159].includes(+n))return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="大水法.html"><span>大水法</span><b>对照鹿犬池地样，绕到两端寻石鱼</b>'+icon('next')+'</a>'
}
"""
        script=script.replace(at,fn+at)
        for field in ['p.no','q.parent']:
            tag='${xieLink('+field+')}'
            assert script.count(tag)==1
            script=script.replace(tag,'${huntLink('+field+')}\n '+tag)
        sheet.write_text(script,'utf8')
    assert script.count('${huntLink(')==2 and script.count('大水法.html')==1
    if 'function spireLink(n)' not in script:
        at='function huntLink(n)'
        assert script.count(at)==1
        fn="""function spireLink(n){
 if(![79,80,159].includes(+n))return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="双塔.html"><span>大水法双塔</span><b>两鱼相向，逐管看水，按平面量塔脚</b>'+icon('next')+'</a>'
}
"""
        script=script.replace(at,fn+at)
        for field in ['p.no','q.parent']:
            tag='${huntLink('+field+')}'
            assert script.count(tag)==1
            script=script.replace(tag,'${spireLink('+field+')}\n '+tag)
        sheet.write_text(script,'utf8')
    assert script.count('${spireLink(')==2 and script.count('双塔.html')==1
    if 'function cascadeLink(n)' not in script:
        at='function spireLink(n)'
        assert script.count(at)==1
        fn="""function cascadeLink(n){
 if(![79,80,159].includes(+n))return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="水帘.html"><span>七级水帘</span><b>从狮口数到末盘，把龛壁叠回铜版</b>'+icon('next')+'</a>'
}
"""
        script=script.replace(at,fn+at)
        for field in ['p.no','q.parent']:
            tag='${spireLink('+field+')}'
            assert script.count(tag)==1
            script=script.replace(tag,'${cascadeLink('+field+')}\n '+tag)
        sheet.write_text(script,'utf8')
    assert script.count('${cascadeLink(')==2 and script.count('水帘.html')==1
    if 'function screenLink(n)' not in script:
        at='function cascadeLink(n)'
        assert script.count(at)==1
        fn="""function screenLink(n){
 if(![79,80,159].includes(+n))return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="观水法.html"><span>观水法</span><b>拆看石屏和双鹤，站上御座眺望四处水景</b>'+icon('next')+'</a>'
}
"""
        script=script.replace(at,fn+at)
        for field in ['p.no','q.parent']:
            tag='${cascadeLink('+field+')}'
            assert script.count(tag)==1
            script=script.replace(tag,'${screenLink('+field+')}\n '+tag)
        sheet.write_text(script,'utf8')
    assert script.count('${screenLink(')==2 and script.count('观水法.html')==1
    if 'function urnLink(n)' not in script:
        at='function screenLink(n)'
        assert script.count(at)==1
        fn="""function urnLink(n){
 if(![79,159].includes(+n))return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="阶前双器.html"><span>阶前双器</span><b>转看兽足盖器，量读铜版的 34 处细部</b>'+icon('next')+'</a>'
}
"""
        script=script.replace(at,fn+at)
        for field in ['p.no','q.parent']:
            tag='${screenLink('+field+')}'
            assert script.count(tag)==1
            script=script.replace(tag,'${urnLink('+field+')}\n '+tag)
        sheet.write_text(script,'utf8')
    assert script.count('${urnLink(')==2 and script.count('阶前双器.html')==1
    if 'function obeliskLink(n)' not in script:
        at='function urnLink(n)'
        assert script.count(at)==1
        fn="""function obeliskLink(n){
 if(![79,159].includes(+n))return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="方塔与盆树.html"><span>方塔与盆树</span><b>看两塔四盆如何同台，对读 54 处细节</b>'+icon('next')+'</a>'
}
"""
        script=script.replace(at,fn+at)
        for field in ['p.no','q.parent']:
            tag='${urnLink('+field+')}'
            assert script.count(tag)==1
            script=script.replace(tag,'${obeliskLink('+field+')}\n '+tag)
        sheet.write_text(script,'utf8')
    assert script.count('${obeliskLink(')==2 and script.count('方塔与盆树.html')==1
    if 'function baroqueLink(n)' not in script:
        at='function obeliskLink(n)'
        assert script.count(at)==1
        fn="""function baroqueLink(n){
 if(![71,79,159].includes(+n))return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="洋门与夹道.html"><span>洋门与夹道</span><b>沿斜门走向泽兰堂，对读双卷和弧阶</b>'+icon('next')+'</a>'
}
"""
        script=script.replace(at,fn+at)
        for field in ['p.no','q.parent']:
            tag='${obeliskLink('+field+')}'
            assert script.count(tag)==1
            script=script.replace(tag,'${baroqueLink('+field+')}\n '+tag)
        sheet.write_text(script,'utf8')
    assert script.count('${baroqueLink(')==2 and script.count('洋门与夹道.html')==1
    if 'function northStepsLink(n)' not in script:
        at='function baroqueLink(n)'
        assert script.count(at)==1
        fn="""function northStepsLink(n){
 if(+n!==71)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="泽兰堂北台.html"><span>泽兰堂北台</span><b>沿样图墨线数踏面，核对东西阶与弧栏</b>'+icon('next')+'</a>'
}
"""
        script=script.replace(at,fn+at)
        for field in ['p.no','q.parent']:
            tag='${baroqueLink('+field+')}'
            assert script.count(tag)==1
            script=script.replace(tag,'${northStepsLink('+field+')}\n '+tag)
        sheet.write_text(script,'utf8')
    assert script.count('${northStepsLink(')==2 and script.count('泽兰堂北台.html')==1
    print('PASS Topics',len(groups),len(known),len(htmls))
if __name__=='__main__':run()
