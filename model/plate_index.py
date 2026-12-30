"""Crosswalk the printed plate numbers to actual physical objects and visit stations."""
from stage import ROOT
from tour import file,text,visible
from evidence import readfile

def plate_index(dst,places,reg):
    records=readfile(ROOT/'data/图2-2B-1.json')
    assert [e['key'] for e in records]==list(range(1,130))
    def card(k):return f'chart/n{k:03d}'
    def link(label,command,color='aqua'):return text(' '+label+' ',color,command)
    def save(name,lines):
        assert lines and all(line.startswith('tellraw @s ') for line in lines)
        file(dst/(name+'.mcfunction'),lines)
    # Start a new sheet at each park. Ordinary numbers stay in the pre-existing menu.
    sheets=[]
    for name in ('圆明园','长春园','绮春园'):
        part=[e for e in records if e['zone']==name]
        assert part
        sheets.extend(part[j:j+10]for j in range(0,len(part),10))
    assert sum(sheets,[])==records
    def index(j):return f'chart/p{j+1:02d}'
    def interval(s):return f"{s[0]['key']:03d}–{s[-1]['key']:03d}"
    start=[visible([text('圆明三园总平面图   ','gold'),link('总目','menu')]),
           visible([text('《中国皇家园林》图 2-2B-1   文件第 170 页','white')]),
           visible([text('先选图号范围，再选旧名。图号与游览站号分列。','gray')])]
    for name in ('圆明园','长春园','绮春园'):
        links=[link(interval(s),index(j),'aqua'if j%2==0 else 'green')for j,s in enumerate(sheets)if s[0]['zone']==name]
        for j in range(0,len(links),3):
            start.append(visible([text((name if not j else '　　　')+'  ','yellow'),*links[j:j+3]]))
    start.append(visible([link('图055 安澜园',card(55)),link('图117 绮春园',card(117)),text(' 同名书屋','gray')]))
    start.append(visible([link('西洋楼 · 铜版二十幅对景','copper','gold')]))
    copper_index(dst,reg)
    save('chart',start)
    for j,sheet in enumerate(sheets):
        body=[visible([text(sheet[0]['zone']+'  图 '+interval(sheet),'gold'),link('图号表','chart')])]
        for e in sheet:
            k=e['key']
            p=places[e['station']-1]
            assert p['no']==e['station']
            body.append(visible([link(f"{k:03d}  {e['name']}",card(k),'yellow'if k%2 else 'white'),
                                 text('  ·  ','dark_gray'),link(f"{p['no']:03d}站",'s%03d'%p['no'])]))
            lines=[visible([text(f"图 {k:03d}   {e['name']}    ",'gold'),text(e['zone'],'yellow')])]
            if e.get('alias'):lines.append(visible([text('另见  '+e['alias'],'gray')]))
            if e.get('notice'):lines.append(visible([text(e['notice'],'white')]))
            lines.append(visible([link(f"{p['no']:03d}站  {p['name']}",'s%03d'%p['no'],'green'),
                                  text('  游览站','gray')]))
            for i in e['ids']:
                g=reg[i-1]
                assert g['id']==i and g.get('place') and g['status']in ('已建','概括')
                lines.append(visible([link(f"G{i:04d} {g['name']}",f'geo/g{i:04d}'),
                                      text(g['status'],'white'if g['status']=='已建'else 'gray'),
                                      link('依据',f'geo/r{i:04d}','yellow')]))
            nav=[link('同页',index(j)),link('图号表','chart','yellow'),link('总目','menu')]
            if k>1:nav.insert(0,link('上一号',card(k-1),'white'))
            if k<len(records):nav.append(link('下一号',card(k+1),'white'))
            save(card(k),lines+[visible(nav)])
        nav=[link('图号表','chart','yellow'),link('总目','menu')]
        if j:nav.insert(0,link('上页',index(j-1)))
        if j+1<len(sheets):nav.append(link('下页',index(j+1)))
        save(index(j),body+[visible(nav)])
    print('总图对读',len(records),'个原图编号',sum(len(i['ids'])for i in records),'组地物关联')

def copper_index(dst,reg):
    rows=readfile(ROOT/'notes/copper.alternate.json')
    assert [q['key'] for q in rows]==list(range(1,21))
    def card(k):return f'copper/n{k:02d}'
    def link(label,command,color='aqua'):return text(' '+label+' ',color,command)
    start=[visible([text('西洋楼   铜版对景   ','gold'),link('图号表','chart'),link('总目','menu')]),
        visible([text('画题循原册。点开可看原页序和附近落脚处。','gray')])]
    for i in range(0,len(rows),2):
        items=[]
        for e in rows[i:i+2]:
            k=e['key']
            items.append(link(f"{k:02d} {e['title']}",card(k),'aqua' if k%2 else 'yellow'))
        start.append(visible(items))
    file(dst/'copper.mcfunction',start)
    for e in rows:
        k=e['key']
        lines=[visible([text(f"第 {k} 幅   {e['title']}",'gold')]),
               visible([text(e['caption'].split('　',1)[-1],'white')]),
               visible([text(f"卷199、200 文件页{k+3}。黑白本、填彩本页{k}。",'gray')]),
               visible([text('散图  '+ '、'.join(str(item)for item,p,_ in e['refs']if not p),'gray')]),
               visible([text('选择附近看点。仿图视角请见离线导览。','green')])]
        for i in e['ids']:
            g=reg[i-1]
            assert g['id']==i and g.get('place')
            lines.append(visible([link(f"G{i:04d} {g['name']}",f'geo/g{i:04d}'),
                                text(g['status'],'white'),link('依据',f'geo/r{i:04d}','yellow')]))
        lines.append(visible([link('上一幅',card(k-1 or 20),'white'),link('二十幅','copper','gold'),
                              link('主景',f"s{e['no']:03d}"),link('下一幅',card(k%20+1),'white')]))
        if 10<=k<=13:lines.insert(-1,visible([link('海晏堂 · 点选生肖看水法','zodiac','aqua')]))
        file(dst/(card(k)+'.mcfunction'),lines)
    print('铜版对景',len(rows),'幅',sum(len(e['refs']) for e in rows),'处对读')
