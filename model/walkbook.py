"""Voluntary three-stop itineraries. Coordinates are copied only from already checked sites."""
from pathlib import Path
from boards import read,dump
from anvil import WORLD
from stage import ROOT,CACHE
from compose import check
from ingame import visible,text,pick,heading,file,verify_links
import json,sys,re,csv,io
n=CACHE.name.removeprefix('stage')
temp=ROOT/'tmp'
out=temp/('edition'+n)
audit=temp/('audit'+n)
directory=out/WORLD/'datapacks/three_gardens/data/ymy/functions'
def save(key,lines):
    check()
    file(directory/(key+'.mcfunction'),lines)
def fetch(key):
    return (directory/(key+'.mcfunction')).read_text('utf8').splitlines()
def add(key,line):
    messages=fetch(key)
    if line not in messages:save(key,messages+[line])
def load():
    check()
    table={obj['id']:obj for obj in read(audit/'register.json')}
    rows=[]
    old=set()
    for name in ('palace','lake','west','north','fuhai','changchun','europe','qichun'):
        route=read(ROOT/'data/walk-eight.json')[len(rows)]
        assert len(route['steps'])==3 and route['title'] and route['intro'],route
        i=len(rows)+1
        route['no']=i
        route['key']=f'walk/r{i}'
        for j,it in enumerate(route['steps'],1):
            num=it['id']
            obj=table[num]
            assert obj['place'] and num not in old and obj['area']==name,(obj['name'],num)
            old.add(num)
            for t in ['look','source','limit']:
                assert len(it[t])>4 and not re.search(r'[\n\r\t]|/function',it[t]),it
            it.update(name=obj['name'],key=f'walk/r{i}_{j}',o=j,parent=obj['parent'],place=obj['place'])
        rows.append(route)
    return rows
def game():
    rows=load()
    allused=set()
    book=[heading('三园八线   ·   每线三站')]
    for i,route in enumerate(rows):
        if i%2==0:book.append(visible([pick(str(g['no'])+' '+g['title'],g['key'],'yellow'if j==0 else 'white')for j,g in enumerate(rows[i:i+2])]))
        title=route['title']
        seq=route['steps']
        actions=[heading(title),visible([text(route['intro'],'white')])]
        for j,it in enumerate(seq):
            stem=f"{it['id']:04}"
            name=it['name']
            actions.append(visible([pick(str(j+1)+'  '+name,it['key'],'aqua')]))
            cmd=fetch('geo/g'+stem)
            x,y,z,yaw,pitch=it['place']
            assert cmd[0].startswith('tp @s ')and cmd[1].startswith('title @s ')
            assert list(map(float,cmd[0].split()[2:]))==[x+.5,y,z+.5,yaw,pitch],(stem,cmd[0],it['place'])
            display=[*cmd[:2],heading(f"{j+1} / 3   "+name),visible([text(it['look'],'white')]),visible([text(it['source'],'gold')]),visible([text(it['limit'],'gray')])]
            link=[pick('图证','geo/r'+stem),pick('本线',route['key']),pick('八线','walk','yellow')]
            if j>0:link.insert(0,pick('上站',seq[j-1]['key']))
            if j<2:link.insert(0,pick('下站',seq[j+1]['key'],'green'))
            else:link.insert(0,pick('下一线',rows[(i+1)%len(rows)]['key'],'green'))
            save(it['key'],display+[visible(link)])
            add('geo/g'+stem,visible([pick('三站连看',route['key'],'gold'),text(title,'gray')]))
            if (i,it['parent']) not in allused:
                add(f"s{it['parent']:03}",visible([pick('三站连看',route['key'],'gold'),text(title,'gray')]))
                allused.add((i,it['parent']))
        actions.append(visible([pick('八线','walk','gold'),pick('总目','menu')]))
        save(route['key'],actions)
    book.append(visible([text('沿线点选到访。注有图档和推拟部分。','gray'),pick('总目','menu')]))
    save('walk',book)
    for name in ['menu','geo']:
        add(name,visible([pick('三园八线','walk','yellow'),text('三站连看，查图与入园。','gray')]))
    dump(out/'walks.json',rows)
    verify_links(directory)
    print('三园八线',len(rows),'到访',3*len(rows),flush=True)
if __name__=='__main__':game()
