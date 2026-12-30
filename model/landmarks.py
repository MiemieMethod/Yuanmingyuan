"""按主景组织可点击的实物索引。只有明确选择到访时才移动玩家。"""
from collections import defaultdict
from pathlib import Path
import json,hashlib
from compose import check
from tour import file,text,visible,jsonstr

def pick(label,to,color='aqua',hint=None):
    item=text('  '+label+'  ',color,to)
    if hint:item['hoverEvent']['contents']['text']=hint
    return item

def listing(dst,points,entries,lib):
    check()
    subjects={p['no']:p for p in points if p['no']<=105}
    groups=defaultdict(list)
    for row in entries:
        groups[row['parent']].append(row)
    assert sorted(groups)==sorted(subjects)
    count=sum(bool(e.get('place'))for e in entries)
    assert count==sum(e['status']in('已建','概括')for e in entries)
    def band(j):return f'geo/b{j:02}'
    def inner(n,page=0):return f'geo/l{n:03}_{page:02}'
    def info(q):return f"geo/r{q['id']:04}"
    def step(q):return f"geo/g{q['id']:04}"
    def scene(n):return f's{n:03}'
    def put(name,rows):file(dst/(name+'.mcfunction'),rows)
    title=lambda s:visible([text('  '+s,'gold')])
    pages=defaultdict(list)
    for p in subjects.values():pages[p['page']].append(p)
    starts=sorted(pages)
    index=[title('园内地物  ·  '+str(len(entries))+' 项'),visible([text(f'{count} 处可到访。留白、异期只列依据。','white')])]
    for j in range(0,len(starts),2):
        index.append(visible([pick(str(i)+' '+pages[i][0]['group'],band(i),'aqua')for i in starts[j:j+2]]))
    index.append(visible([pick('总目','menu','white'),pick('四十景','forty','green'),pick('舟游','boat')]))
    put('geo',index)
    for j,pp in pages.items():
        links=[title(pp[0]['group']+' · 按景查找')]
        for i in range(0,len(pp),2):
            links.append(visible([pick(f"{p['no']:03} {p['name']}",inner(p['no']),'white',f"查阅本景 {len(groups[p['no']])} 条记录")for p in pp[i:i+2]]))
        links.append(visible([pick('地物目录','geo','gold'),pick('总目','menu')]))
        put(band(j),links)
    per=6
    shades={'已建':'green','概括':'aqua','留白':'gray','异期':'gray'}
    for n,pp in groups.items():
        check()
        p=subjects[n];j=p['page']
        npage=(len(pp)+per-1)//per
        for position in range(npage):
            parent=inner(n,position)
            lines=[title(p['name']+f'  ·  {position+1}/{npage}')]
            for row in pp[position*per:(position+1)*per]:
                label=row['name']
                if len(label)>17:label=label[:16]+'…'
                go=[pick(f"{row['id']:04}  {label}",info(row),'white',row['name']+' · 见资料与取舍')]
                if 'place'in row:
                    go.append(pick('到访',step(row),shades[row['status']],row['status']+' · 传送到附近落脚点'))
                else:go.append(text('  '+row['status'],'gray'))
                lines.append(visible(go))
            tabs=[pick('上级',band(j),'white'),pick('主景',scene(n),'yellow'),pick('目录','geo')]
            if position>0:tabs.append(pick('‹ 上一页',inner(n,position-1)))
            if position+1<npage:tabs.append(pick('下一页 ›',inner(n,position+1)))
            lines.append(visible(tabs))
            put(parent,lines)
        for k,row in enumerate(pp):
            detail=[title(f"{row['id']:04}   {row['name']}"),visible([text('  '+row['status']+'    ',shades[row['status']]),text('资料依据 '+row['basis'],'gray')]),visible([text(row['note'],'white')])]
            for i,page,why in row['refs'][:2]:
                short=lib[i]['title']
                if len(short)>13:short=short[:12]+'…'
                detail.append(visible([text('  '+short+(f'  第{page}页'if page else '')+'  ','gray'),text(why,'dark_aqua')]))
            tabs=[pick('本景地物',inner(n,k//per),'white'),pick('主景',scene(n),'yellow'),pick('目录','geo')]
            if 'place'in row:
                x,y,z,yaw,pitch=row['place']
                back=pick('回主景',scene(n),'yellow','传送到 '+p['name'])
                notes=[f'tp @s {x+.5} {y} {z+.5} {yaw} {pitch}',
                       'title @s actionbar '+jsonstr(text(row['name'],'gold')),
                       visible([pick(row['name'],info(row),'gold','查阅依据与取舍'),pick('同景',inner(n,k//per)),back,pick('总目','menu','white')])]
                if row.get('detached'):notes.append(visible([text('所在陆地与主要步行线分离。可点“回主景”离开。','gray')]))
                put(step(row),notes)
                tabs.insert(0,pick('到访',step(row),'green'))
            detail.append(visible(tabs))
            put(info(row),detail)
    for p in points:
        name=scene(p['no'])
        dest=dst/(name+'.mcfunction')
        lines=dest.read_text('utf8').splitlines()
        related=p['no']
        if related>105:
            # The parent is copied only from the corresponding evidence card.
            related=p['parent']
        lines.append(visible([pick('本景地物  '+str(len(groups[related]))+' 项',inner(related),'green'),pick('地物目录','geo','white')]))
        put(name,lines)
    print('地物目录',len(groups),'景',len(entries),'项',count,'个到访点',flush=True)
