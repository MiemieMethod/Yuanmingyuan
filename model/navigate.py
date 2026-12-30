"""Manually invoked particles for the current route. Never alter blocks or start a tick loop."""
import math,re
from tour import file,visible,text
from compose import check
from stage import ROOT
import json
DASH=re.compile(r'execute positioned (\d{1,4}\.\d{3}) 66\.300 (\d{1,4}\.\d{3}) if entity @s\[distance=\.\.72\] run particle minecraft:dust (?:1 0\.72 0\.20 1\.25|0\.20 0\.94 1 1\.65) ~ ~ ~ 0 0 0 0 1 force @s')
def valid(line):
    m=DASH.fullmatch(line)
    return bool(m and 0<=float(m[1])<5632 and 0<=float(m[2])<4096)
def trail(row,coast=False):
    coords=row['points']
    stops={tuple(t[1:])for t in row['stops']}
    offset=0 if coast else .5
    for a,b in zip(coords,coords[1:]):
        span=math.dist(a,b)
        segments=max(1,math.ceil(span/2.45))
        for j in range(segments):
            x=a[0]+(b[0]-a[0])*j/segments+offset
            z=a[2]+(b[2]-a[2])*j/segments+offset
            rgb='0.20 0.94 1 1.65'if j==0 and tuple(a)in stops else'1 0.72 0.20 1.25'
            s=f'execute positioned {x:.3f} 66.300 {z:.3f} if entity @s[distance=..72] run particle minecraft:dust {rgb} ~ ~ ~ 0 0 0 0 1 force @s'
            assert valid(s)
            yield s
    if coords[-1]!=coords[0]:
        x,_,z=coords[-1]
        yield f'execute positioned {x+offset:.3f} 66.300 {z+offset:.3f} if entity @s[distance=..72] run particle minecraft:dust 0.20 0.94 1 1.65 ~ ~ ~ 0 0 0 0 1 force @s'
def files(dst,tours,links,near):
    from shore import ref
    from ingame import pick,heading,link
    assert len(tours)==6 and len(links)==8
    assert all(a['points'][-1]==b['points'][0]for a,b in zip(links,links[1:]))
    for j,row in enumerate([*tours,*links,*near]):
        check()
        cmd=f'boat/light{j+1:02}'
        desc=ref(j+1)
        lines=list(trail(row,j>=6))
        if row.get('branch'):
            for pts in [row.get('launch',{}).get('run',[]),row['landing']['approach']]:
                if len(pts)>1:lines.extend(trail(dict(points=pts,stops=[]),True))
        assert 0<len(lines)<1800
        lines.append(visible([text('近处金点示航向，青点示停望处。','gray'),pick('再标一次',cmd,'yellow'),pick('回到水程',desc,'aqua')]))
        file(dst/(cmd+'.mcfunction'),lines)
    lines=[heading('三园接航'),visible([text('按序分八段，起于天然图画西北，向东绕行入绮春园。','white')]),
           visible([text('点段名看沿程坐标。航标仅在手动点选时短暂出现。','gray')])]
    for j,line in enumerate(links):
        k=j+1; route_name=f'boat/c{k}';light=f'boat/light{k+6:02}'
        title=f"{k:02}　{line['name']}"
        lines.append(visible([pick(title,route_name,'gold'),pick('领图',link(118+j),'aqua'),pick('显航标',light,'yellow')]))
        path=[heading(title),visible([text(line['intro'],'white')])]
        for i,(name,x,y,z) in enumerate(line['stops']):
            path.append(visible([text(f' {i+1}  {name}  ','gold'if '停转'in name else'white'),text(f'X {x}　Z {z}','gray')]))
        next_link=f'boat/c{k+1}'if k<8 else'boat/r6'
        last_link=f'boat/c{k-1}'if k>1 else'boat/r1'
        path.append(visible([pick('前段',last_link,'aqua'),pick('领水图',link(118+j)),pick('标示近处',light,'yellow'),pick('下段',next_link,'green'),pick('接航总图','boat/across','white')]))
        file(dst/(route_name+'.mcfunction'),path)
    lines+=[visible([text('按现有水面选路。窄处慢行，急转口先停稳再转向。','gray')]),
            visible([pick('后湖登船处','boat/d1','green'),pick('取木船','boat/take','yellow'),pick('园内六线','boat'),pick('近岸水路','boat/near','gold'),pick('总目','menu','white')])]
    file(dst/'boat/across.mcfunction',lines)
