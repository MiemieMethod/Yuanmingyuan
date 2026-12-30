"""支线游船。沿用本版水位，停船的船心坐标与码头的方块坐标分别存储。"""
from pathlib import Path
import json, math
from stage import ROOT
from tour import visible,file,text
from compose import check
def load(checkdir,tours,links):
    def read(p):return json.loads(Path(p).read_text('utf-8'))
    rows=read(ROOT/'notes/shortlegs.json')
    audit=read(checkdir/'shortlegs.json')
    assert len(rows)==len(audit['routes']) and len(rows)>=11 and audit['passed']
    parents={r['name']:(i+1,r) for i,r in enumerate(tours+links+rows)}
    for k,(q,t)in enumerate(zip(rows,audit['routes']),1):
        check()
        assert q['name']==t['name']and t['passed']
        if q['parent']:
            no,prev=parents[q['parent']]
            assert q['parentPoint']in prev['points'] and q['parentPoint']in q['points']
            q.update(fork=no)
        m=t['route']
        q.update(no=14+k,branch=True,leg=k,length=round(m['length']),width=m['width'],
            reserve=m['minimum']['reserve'],bottleneck=m['minimum']['limit'],height=m['minAir'],
            cmd=f'/function ymy:boat/b{k}',map=f'/function ymy:maps/m{125+k:03}',
            light=f'/function ymy:boat/light{14+k:02}')
        if q.get('launch'):
            a=q['launch']
            x,y,z=a['feet']
            q.update(launchCmd=f'/function ymy:boat/embark{k}',
                     launchTp=f"tp @s {x+.5} {y} {z+.5} {a['yaw']} {a['pitch']}")
        a=q['landing']
        if a['canLand']:
            x,y,z=a['feet']
            u,_,v=a['water']
            yaw=round(math.degrees(math.atan2(x+.5-u,v-z-.5)),1)
            q.update(landingCmd=f'/function ymy:boat/pier{k}',landingTp=f"tp @s {x+.5} {y} {z+.5} {yaw} 10")
    return rows
def ref(n):
    return f'boat/r{n}' if n<=6 else f'boat/c{n-6}' if n<=14 else f'boat/b{n-14}'
def files(dst,rows):
    from ingame import link,heading,pick
    lines=[heading(f'近岸水路  ·  {len(rows)} 线'),visible([text('各线可分别游览。点线名看折点、泊处和来路。','gray')])]
    for r in rows:
        check()
        k=r['leg'];cmd=f'boat/b{k}';chart=link(125+k)
        boat=f'boat/embark{k}';land=f'boat/pier{k}';light=f'boat/light{14+k:02}'
        a=r.get('launch');b=r['landing'];title=f"{k:02}　{r['name']}"
        tools=[pick('领图',chart),pick('显航标',light,'yellow')]
        lines.append(visible([pick(title,cmd,'gold')]+tools))
        page=[heading(title),visible([text(r['intro'],'white')])]
        if 'fork'in r:
            u,_,v=r['parentPoint']
            page.append(visible([text(f'接线处　X {u}　Z {v}　','gray'),pick(r['parent'],ref(r['fork']),'aqua')]))
        for name,x,_,z in r['stops']:
            page.append(visible([text('  '+name+'　','white'),text(f'X {x}　Z {z}','gray')]))
        stations=[]
        if a:
            direction='返程放船'if a['at']=='end'else '起点放船'
            stations.append(pick(direction,boat,'green'))
            x,_,z=a['water']
            file(dst/(boat+'.mcfunction'),[r['launchTp'],heading(r['name']+' · '+direction),
                 visible([text(a['note'],'white')]),visible([text(f'瞄准水面　X {x}　Z {z}','gray')]),
                 visible([pick('取木船','boat/take','green'),*tools,pick('水程',cmd,'gold'),pick('近岸水路','boat/near','white')])])
        if b['canLand']:
            stations.append(pick('抵达岸边',land,'yellow'))
            file(dst/(land+'.mcfunction'),[r['landingTp'],heading(r['name']+' · 靠岸处'),
                visible([text('现面向来船方向。行舟时可按下述路线登岸。'+b['note'],'white')]),
                visible([pick('水程',cmd,'gold'),*tools,pick('近岸水路','boat/near','white')])])
        page.append(visible([text(b['note'],'gray')]))
        page.append(visible([*stations,*tools,pick('近岸水路','boat/near','white')]))
        file(dst/(cmd+'.mcfunction'),page)
    lines+=[visible([text('上下船请先停稳。航标只在本人附近短暂出现。','gray')]),
            visible([pick('园内六线','boat','gold'),pick('接航八段','boat/across','green'),pick('取船','boat/take','yellow'),pick('总目','menu','white')])]
    file(dst/'boat/near.mcfunction',lines)
