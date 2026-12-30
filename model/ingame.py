"""Visitor guide, evidence, water routes and regional map picker. All functions run on explicit clicks."""
import sys,math,json,re,csv
from pathlib import Path
import numpy as np
import tour,evidence,navigate,jets
from compose import check,region_box
from tour import text,visible,file,jsonstr
from anvil import WORLD,LOW
from blockstates import STAND,PASS,WATER,NAME
from stage import ROOT,CACHE
from mapitems import items
def sight_link(n):return f's{n:03}'
def page(kind,n):return f'{kind}/n{n:03}'
def pick(s,cmd,c='aqua'):
    return text('  '+s+'  ',c,cmd)
def link(n):return f'maps/m{n:03}'
def heading(s):return visible([text('  ──  ','dark_gray'),text(s,'gold'),text('  ──','dark_gray')])
def menu(dst,points):
    target=dst/'menu.mcfunction'
    lines=target.read_text('utf8').splitlines()
    lines[0]=visible([text('圆 明 三 园    ','gold'),text(str(len(points))+' 站   ','white'),pick('取书','book','yellow'),pick('图号表','chart','aqua')])
    lines.append(visible([pick('图册','atlas'),pick('舟游','boat'),pick('四十景','forty','green'),pick('时刻','time','yellow'),pick('地物','geo','green')]))
    lines.append(visible([pick('西洋楼铜版','copper','yellow'),pick('生肖水法','zodiac','aqua')]))
    file(target,lines)
    file(dst/'time.mcfunction',[heading('选择观景时刻'),visible([pick('清晨','time/morning'),pick('日中','time/day','yellow'),pick('夕照','time/gold','gold'),pick('月夜','time/night')]),
        visible([text('只在点选后调整全园时间。','gray'),pick('恢复入园时刻','time/start','white'),pick('总目','menu')])])
    for k,name,n in [('morning','清晨',700),('day','日中',6000),('gold','夕照',11850),('night','月夜',15500),('start','入园时刻',3800)]:
        file(dst/'time'/(k+'.mcfunction'),[f'time set {n}',visible([text('已选'+name,'gold'),pick('再选','time'),pick('总目','menu')])])
    variants=evidence.table()
    by={p['name']:p['no'] for p in points}
    if '安澜园·四宜书屋'in by:
        assert variants[27]['view']==28
        variants[27]['no']=by['安澜园·四宜书屋']
    file(dst/'forty.mcfunction',[heading('依乾隆九年绢本次序'),visible([text('参观焚前格局。题画早于园内晚期改建。','gray')])]+[
            visible([pick('第'+str(i*10+1)+'至'+str((i+1)*10)+'景',f'forty/p{i+1}','gold'),text(variants[i*10]['title']+' 至 '+variants[i*10+9]['title'],'white')])for i in range(4)]+[visible([pick('总目','menu')])])
    for j in range(4):
        pats=[heading('四十景  ·  卷'+str(j+1))]
        for i in range(0,10,2):
            pairs=variants[10*j+i:10*j+i+2];row=[]
            for q in pairs:
                row.append(pick(str(q['view']).zfill(2)+' '+q['title']+('（北）'if q['view']==28 else ''),sight_link(q['no']),'white'))
            pats.append(visible(row))
        pats.append(visible([pick('四十景','forty','gold'),pick('续览',f'forty/p{(j+1)%4+1}'),pick('总目','menu')]))
        file(dst/f'forty/p{j+1}.mcfunction',pats)
def scenes(dst,points,cards,works):
    for p in points:
        n=p['no']
        if n not in cards:continue
        card=cards[n]
        loc=card.get('parent',n)
        first,last=(1,105)if n<=105 else(106,len(points))
        prev=last if n==first else n-1
        nxt=first if n==last else n+1
        key=sight_link(n);dest=dst/(key+'.mcfunction')
        lines=dest.read_text('utf8').splitlines()[:2]
        lines.append(visible([pick('‹',sight_link(prev)),text(card['title'].split('·')[0],'gold'),pick('›',sight_link(nxt)),
            pick('看点',page('see',n),'yellow'),pick('依据',page('why',n),'green'),pick('景图',link(loc)),pick('总目','menu','white')]))
        file(dest,lines)
        title=f"{n:03}  {p['name']}"
        lines=[heading(title),visible([text(card['look'],'white')]),
               visible([pick('本景依据',page('why',n),'green'),pick('领景图',link(loc)),pick('回此景',key,'yellow'),pick('分区',f"p{p['page']}"),pick('总目','menu','white')])]
        file(dst/(page('see',n)+'.mcfunction'),lines)
        lines=[heading(title),visible([text(card['choice'],'white')])]
        for i,pno,desc in card['refs'][:2]:
            w=works[i];title=w['title']
            if len(title)>18:title=title[:17]+'…'
            lines.append(visible([text('  '+title+('  第'+str(pno)+'页'if pno else '')+'  ','gray'),text(desc,'dark_aqua')]))
        tabs=[pick('看点',page('see',n),'yellow'),pick('领景图',link(loc)),pick('回此景',key,'gold')]
        if 'variant'in card:
            j=card['variant']['view']
            tabs.append(pick('图咏 '+str(j),f'forty/p{(j-1)//10+1}','green'))
        lines.append(visible(tabs+[pick('总目','menu','white')]))
        file(dst/(page('why',n)+'.mcfunction'),lines)
def waterways(dst,routes,landings):
    assert len(routes)==len(landings)==6
    lines=[heading('循水看三园'),visible([text('到岸后可领木船和水路图。朱点为停望处，行舟由你掌舵。','gray')])]
    for j,line in enumerate(routes):
        k=j+1
        w=line['name']
        land=landings[j];assert land['name']==w
        x,y,z=land['feet']
        u,v,t=land['water']
        assert v==66 and abs(u-x)+abs(t-z)==2
        grid=region_box(x-3,z-3,x+4,z+4)
        assert STAND[grid[3,y-1-LOW,3]]and PASS[grid[3,y-LOW,3]]and PASS[grid[3,y+1-LOW,3]],land
        assert grid[t-z+3,v-1-LOW,u-x+3]==WATER and not grid[t-z+3,v-LOW:v-LOW+3,u-x+3].any(),land
        pitch=round(math.degrees(math.atan2(y+1.62-65.88,2)))
        dock=f'boat/d{k}';description=f'boat/r{k}'
        lines.append(visible([text(f' {k:02}  ','dark_aqua'),text(w,'gold',description),pick('登岸处',dock,'white'),pick('水路图',link(112+j))]))
        pts=line['stops']
        stop_lines=[visible([text('  '+str(b+1)+'  '+name+'  ','white'),text('X '+str(a)+'   Z '+str(c),'gray')])for b,(name,a,_,c)in enumerate(pts)]
        file(dst/(description+'.mcfunction'),[heading(w),visible([text(line['intro'],'white')])]+stop_lines+
            [visible([pick('到岸',dock,'yellow'),pick('取船','boat/take','green'),pick('水路图',link(112+j)),pick('显航标',f'boat/light{k:02}','yellow'),pick('舟游','boat')])])
        file(dst/(dock+'.mcfunction'),[f"tp @s {x+.5} {y} {z+.5} {land['yaw']} {pitch}",
            heading(w),visible([text(land['note'],'white')]),
            visible([pick('取木船','boat/take','yellow'),pick('水路图',link(112+j)),pick('沿途景物',description,'green'),pick('其他水路','boat')])])
    lines.append(visible([pick('三园接航','boat/across','green'),pick('近岸水路','boat/near','gold'),pick('取一艘木船','boat/take','yellow'),pick('图册','atlas'),pick('总目','menu','white')]))
    file(dst/'boat.mcfunction',lines)
    file(dst/'boat/take.mcfunction',['give @s minecraft:spruce_boat 1',visible([text('在水面使用木船，空手右键登船。按潜行键下船。','gray'),pick('舟游','boat')])])
def verify_links(dst):
    import copperbook
    copper_run=copperbook.permitted(CACHE/'tablets/copper.json')
    paths={p.relative_to(dst).as_posix()[:-11]:p for p in dst.rglob('*.mcfunction')}
    assert 'menu'in paths
    moon_run={}
    if 'moon' in paths:
        import sys
        sys.path.insert(0,str(ROOT/'scripts'))
        try:
            from moonriver import menus,work,get,trails
            voyage=get(work/'water.json')
            moon_run=menus([dict(row,id=voyage['first']+j)for j,row in enumerate(get(trails))])
            assert set(moon_run)=={n for n in paths if n=='moon'or n.startswith('moon/')}
            for k,seq in moon_run.items():
                assert paths[k].read_text('utf8').splitlines()==seq,k
        finally:
            sys.path.pop(0)
    circuit_link={}
    if 'circuit' in paths:
        from scripts import circuit62 as ck
        leg,callbacks,stats=ck.build(ck.course(ck.AUDIT,True))
        assert set(leg)=={n for n in paths if n=='circuit' or n.startswith('circuit/')}
        assert paths['menu'].read_text('utf8').splitlines().count(ck.entry())==1
        pulse=(dst.parents[1]/'ywalk/functions/pulse.mcfunction').read_text('utf8').splitlines()
        assert [s for s in pulse if 'run function ymy:circuit/' in s]==callbacks
        for n,body in leg.items():
            assert paths[n].read_bytes()==body.encode('utf8'),n
            hops=set(re.findall(r'function ymy:([a-z0-9_/]+)',body))
            if 'schedule function ywalk:pulse 1t replace' in body:
                dest=n.split('/')[1]
                expected='circuit/'+dest+'/step'
                assert sum(cb.endswith('function ymy:'+expected)for cb in callbacks)==1
                hops.add(expected)
            assert hops<=paths.keys(),n
            circuit_link[n]=hops
        assert len(leg)==4851
    if 'through' in paths:
        if 'court69' in paths:
            from scripts import court69 as cx
        elif 'court68' in paths:
            from scripts import court68 as cx
        elif 'watergate' in paths:
            from scripts import watergate67 as cx
        else:
            from scripts import through66 as cx
        reports,observed,scripts,chs,entries=cx.assemble(cx.AUDIT)
        groups={'circuit','crossing','lanes','peach','edges','visits','sail','ashore','through','encounters'}
        more=0
        if 'watergate' in paths:
            groups.update(('watergate','first67'))
            more=reports['watergate']['functions']
            assert more==51 and reports['watergate']['directions']==254
        if 'court68' in paths:
            groups.add('court68')
            assert reports['court68']['functions']==84 and reports['court68']['directions']==420
            more+=reports['court68']['functions']
        if 'court69' in paths:
            groups.add('court69')
            assert reports['court69']['directions']==264 and reports['court69']['functions']>48
            more+=reports['court69']['functions']
        assert len(observed)==(2433 if 'court69' in paths else 2301 if 'court68' in paths else 2091 if more else 1964) and len(scripts)==7482+1193+reports['encounters']['pages']+1+more and len(chs)==48
        actual={k for k in paths if k.split('/')[0] in groups}
        assert set(scripts)==actual
        menu=paths['menu'].read_text('utf8').splitlines()
        assert all(menu.count(l)==1 for l in entries)
        assert [l for l in pulse if any('run function ymy:'+code+'/'in l for code in ('crossing','circuit','peach','edges','sail','through'))]==chs
        for n,body in scripts.items():
            if n in circuit_link:continue
            assert paths[n].read_bytes()==body.encode('utf8'),n
            assert all(len(line.encode('utf8'))<32767 for line in body.splitlines())
            hops=set(re.findall(r'function ymy:([a-z0-9_/]+)',body))
            if 'schedule function ywalk:pulse 1t replace' in body:
                expected='/'.join(n.split('/')[:2])+'/step'
                assert sum(cb.endswith('function ymy:'+expected)for cb in chs)==1
                hops.add(expected)
            for other in set(re.findall(r'function ywalk:([a-z0-9_/]+)',body)):
                assert (dst.parents[1]/'ywalk/functions'/(other+'.mcfunction')).is_file()
            assert hops<=paths.keys(),n
            circuit_link[n]=hops
    elif 'sail' in paths:
        from scripts import sail65 as cx
        reports,observed,scripts,chs,entries=cx.assemble(cx.AUDIT)
        assert len(scripts)==7482 and len(chs)==42
        actual={k for k in paths if k.split('/')[0] in {'circuit','crossing','lanes','peach','edges','visits','sail','ashore'}}
        assert set(scripts)==actual
        menu=paths['menu'].read_text('utf8').splitlines()
        assert all(menu.count(l)==1 for l in entries)
        assert [l for l in pulse if any('run function ymy:'+code+'/'in l for code in ('crossing','circuit','peach','edges','sail'))]==chs
        for n,body in scripts.items():
            if n in circuit_link:continue
            assert paths[n].read_bytes()==body.encode('utf8'),n
            assert all(len(line.encode('utf8'))<32767 for line in body.splitlines())
            hops=set(re.findall(r'function ymy:([a-z0-9_/]+)',body))
            if 'schedule function ywalk:pulse 1t replace' in body:
                expected='/'.join(n.split('/')[:2])+'/step'
                assert sum(cb.endswith('function ymy:'+expected)for cb in chs)==1
                hops.add(expected)
            for other in set(re.findall(r'function ywalk:([a-z0-9_/]+)',body)):
                assert (dst.parents[1]/'ywalk/functions'/(other+'.mcfunction')).is_file()
            assert hops<=paths.keys(),n
            circuit_link[n]=hops
    elif 'peach' in paths:
        from scripts import peach64 as cx
        reports,observed,scripts,chs,entries=cx.assemble(cx.AUDIT)
        assert len(scripts)==7002 and len(chs)==26
        actual={k for k in paths if k.split('/')[0] in {'circuit','crossing','lanes','peach','edges','visits'}}
        assert set(scripts)==actual
        menu=paths['menu'].read_text('utf8').splitlines()
        assert all(menu.count(l)==1 for l in entries)
        assert [l for l in pulse if any('run function ymy:'+code+'/'in l for code in ('crossing','circuit','peach','edges'))]==chs
        for n,body in scripts.items():
            if n in circuit_link:continue
            assert paths[n].read_bytes()==body.encode('utf8'),n
            assert all(len(line.encode('utf8'))<32767 for line in body.splitlines())
            hops=set(re.findall(r'function ymy:([a-z0-9_/]+)',body))
            if 'schedule function ywalk:pulse 1t replace' in body:
                expected='/'.join(n.split('/')[:2])+'/step'
                assert sum(cb.endswith('function ymy:'+expected)for cb in chs)==1
                hops.add(expected)
            for other in set(re.findall(r'function ywalk:([a-z0-9_/]+)',body)):
                assert (dst.parents[1]/'ywalk/functions'/(other+'.mcfunction')).is_file()
            assert hops<=paths.keys(),n
            circuit_link[n]=hops
    elif 'crossing' in paths:
        from scripts import crossing63 as cx
        reports,observed,scripts,chs,entries=cx.assemble(cx.AUDIT)
        assert len(scripts)==6521 and len(chs)==14
        actual={k for k in paths if k.split('/')[0] in {'circuit','crossing','lanes'}}
        assert set(scripts)==actual
        menu=paths['menu'].read_text('utf8').splitlines()
        assert all(menu.count(l)==1 for l in entries)
        assert [l for l in pulse if 'run function ymy:crossing/' in l or 'run function ymy:circuit/'in l]==chs
        for n,body in scripts.items():
            if n in circuit_link:continue
            assert paths[n].read_bytes()==body.encode('utf8'),n
            assert all(len(line.encode('utf8'))<32767 for line in body.splitlines())
            hops=set(re.findall(r'function ymy:([a-z0-9_/]+)',body))
            if 'schedule function ywalk:pulse 1t replace' in body:
                expected='crossing/'+n.split('/')[1]+'/step'
                assert sum(cb.endswith('function ymy:'+expected)for cb in chs)==1
                hops.add(expected)
            for other in set(re.findall(r'function ywalk:([a-z0-9_/]+)',body)):
                assert (dst.parents[1]/'ywalk/functions'/(other+'.mcfunction')).is_file()
            assert hops<=paths.keys(),n
            circuit_link[n]=hops
    graph={n:set()for n in paths}
    for n,p in paths.items():
        if n in circuit_link:
            graph[n].update(circuit_link[n])
            continue
        for cmd in p.read_text('utf8').splitlines():
            assert len(cmd.encode('utf8'))<32767,(n,len(cmd))
            assert cmd.split(' ',1)[0]in {'tp','give','time','title','tellraw'}or navigate.valid(cmd)or cmd in jets.permitted()or cmd in copper_run.get(n,()) or cmd in moon_run.get(n,()),cmd[:60]
            for m in re.findall(r'/function ymy:([a-z0-9_/]+)',cmd):
                assert m in paths,(n,m)
                graph[n].add(m)
    seen={'menu'};todo=['menu']
    while todo:
        other=graph[todo.pop()]-seen
        todo.extend(other)
        seen.update(other)
    assert seen==set(paths),sorted(set(paths)-seen)[:12]
    print('游戏菜单可达',len(seen),'函数',sum(len(x)for x in graph.values()),'条边')
def run(dest,mapfolder,redraw=False):
    check()
    dest=Path(dest);world=dest/WORLD
    pts=tour.prepare()
    assert [tuple(p[k]for k in ('no','name','x','y','z'))for p in pts]==[tuple(p[k]for k in ('no','name','x','y','z'))for p in evidence.readfile(dest/'visits.json')]
    cards,works=evidence.save(dest/'文献依据',pts)
    routes=evidence.readfile(ROOT/'notes/boat.json')
    land=evidence.readfile(ROOT/'notes/embark.json')
    links=evidence.readfile(ROOT/'notes/connectors.json')
    tour.guide(pts,dest)
    tour.pack(world,pts)
    import shore
    near=shore.load(ROOT/'tmp'/('audit'+CACHE.name.removeprefix('stage')),routes,links)
    if redraw or not (world/f'data/map_{125+len(near)}.dat').exists():items(world,pts,mapfolder,routes+links+near)
    dst=world/'datapacks/three_gardens/data/ymy/functions'
    menu(dst,pts)
    scenes(dst,pts,cards,works)
    waterways(dst,routes,land)
    navigate.files(dst,routes,links,near)
    shore.files(dst,near)
    import landmarks
    reg=evidence.readfile(ROOT/'tmp'/('audit'+CACHE.name.removeprefix('stage'))/'register.json')
    places=[dict(p,parent=cards[p['no']].get('parent',p['no']))for p in pts]
    landmarks.listing(dst,places,reg,works)
    from plate_index import plate_index
    plate_index(dst,places,reg)
    jets.files(dst)
    if CACHE.name.removeprefix('stage').isdigit() and int(CACHE.name.removeprefix('stage'))>=70:
        from scripts.quay60 import articles
        articles('install')
    if CACHE.name.removeprefix('stage').isdigit() and int(CACHE.name.removeprefix('stage'))>=71:
        from scripts.westline61 import install
        install(dst)
    verify_links(dst)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),'redraw'in sys.argv)
