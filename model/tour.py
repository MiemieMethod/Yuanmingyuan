"""Versioned Java 1.20.1 visitor functions; all actions require the player's explicit command or click."""
from pathlib import Path
import csv, json, math
from stage import ROOT,CACHE
GROUPS=[
 ('宫门与前朝','圆明园大宫门 出入贤良门 正大光明 长春仙馆 勤政亲贤 保和太和 前垂天贶 洞天深处 如意馆'),
 ('前后湖与九洲','镂月开云 九洲清晏 天然图画 碧桐书院 慈云普护 上下天光 坦坦荡荡 茹古涵今 山高水长 杏花春馆 万方安和'),
 ('园西诸景','月地云居 武陵春色 映水兰香 澹泊宁静 坐石临流 同乐园 曲院风荷 买卖街 舍卫城 文源阁 水木明瑟 濂溪乐处 日天琳宇'),
 ('北远山村与北岸','鸿慈永祜 汇芳书院 紫碧山房 多稼如云 柳浪闻莺 西峰秀色 鱼跃鸢飞 北远山村 廓然大公 天宇空明 蕊珠宫 方壶胜境 三潭印月 大船坞 双峰插云 平湖秋月'),
 ('福海与蓬岛','澡身浴德 夹镜鸣琴 广育宫 南屏晚钟 别有洞天 接秀山房·观澜堂 涵虚朗鉴 蓬岛瑶台'),
 ('长春园','长春园大宫门 澹怀堂 蒨园 如园 鉴园 映清斋 思永斋 海岳开襟 含经堂 淳化轩 玉玲珑馆 狮子林 转香帆旧址 泽兰堂 宝相寺 法慧寺'),
 ('西洋楼','谐奇趣 养雀笼 万花阵·中心圆亭 方外观 海晏堂·十二生肖水法 观水法·御座 远瀛观 线法山 方河 线法墙·湖东线法画'),
 ('绮春园东南','绮春园大宫门 敷春堂 鉴碧亭 正觉寺 澄心堂 河神庙 畅和堂 绿满轩 招凉榭 绮春园·别有洞天 云漪馆'),
 ('绮春园北路','含晖楼 延寿寺 四宜书屋 生冬室 春泽斋 展诗应律 庄严法界 涵秋馆 凤麟洲 承露台 松风萝月')]
assert sum(len(ss.split())for _,ss in GROUPS)==105
YAW={18:90,46:0,48:0,49:0,50:-90,51:180,52:180,54:0,55:90,56:90,61:180,62:90,65:180,75:-90,78:-90,79:180,81:90,82:-90,83:90,94:0,105:0}
def jsonstr(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'))
def text(s,color='white',cmd=None):
    v=dict(text=s,color=color)
    if cmd:
        description=('前往 'if cmd.startswith('s')else '点击 ')+s.strip()
        v.update(clickEvent=dict(action='run_command',value='/function ymy:'+cmd),hoverEvent=dict(action='show_text',contents=dict(text=description,color='gold')))
    return v
def visible(parts):return 'tellraw @s '+jsonstr(['']+parts)
def file(dst,lines):
    p=Path(dst);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
def prepare(cache=CACHE/'grid'):
    allpts=json.loads((cache/'visits.json').read_text(encoding='utf-8'))
    lookup={row[0]:row[1:4]for row in allpts}
    assert len(lookup)==len(allpts),'重名游览点'
    directions={}
    for guide_file in (ROOT/'notes').glob('*.guide.json'):
        for row in json.loads(guide_file.read_text(encoding='utf-8-sig')):
            assert row['no'] not in directions and -180<=row['yaw']<=180
            directions[row['no']]=row
    curated=[]
    for page,(title,series) in enumerate(GROUPS,1):
        for key in series.split():
            if key not in lookup:
                raise KeyError((key,sorted(lookup)))
            n=len(curated)+1
            x,y,z=lookup.pop(key)
            curated.append(dict(no=n,page=page,name=key,group=title,x=x,y=y,z=z,yaw=directions.get(n,{}).get('yaw',YAW.get(n,180)),pitch=directions.get(n,{}).get('pitch',0)))
            if n in directions:assert directions[n]['title']==key,(n,key,directions[n]['title'])
    extra={}
    for f in sorted((ROOT/'notes').glob('*.extra.json')):
        for q in json.loads(f.read_text('utf-8-sig')):
            name=q['title']
            assert name not in extra and name in lookup and 1<=q["parent"]<=105,(f,name)
            assert -180<=q['yaw']<=180 and -90<=q.get('pitch',0)<=90
            extra[name]=q
    stable=json.loads((ROOT/'data/visit-order.json').read_text('utf8'))
    # Preserve all published station numbers, even as new finds enter earlier regions.
    for oldname,newname in [('福海东夹门','明春门'),('思顺堂','基福堂')]:
        if newname in stable and newname not in lookup and oldname in lookup:stable[stable.index(newname)]=oldname
    old=[k for k in stable if k in lookup]
    for key in old+[k for k in lookup if k not in old]:
        x,y,z=lookup[key]
        meta=extra.get(key,{})
        n=len(curated)+1
        curated.append(dict(no=n,page=10+(n-106)//14,name=key,group='另选游览点',x=x,y=y,z=z,yaw=meta.get('yaw',180),pitch=meta.get('pitch',0)))
    return curated
def pack(world,book):
    out=Path(world)/'datapacks'/'three_gardens'
    dest=out/'data'/'ymy'/'functions'
    file(out/'pack.mcmeta',[jsonstr({'pack':{'pack_format':15,'description':'圆明园三园 ｜ 105 景与补充游览点 · 输入 /function ymy:menu'}})])
    pages=max(r['page']for r in book)
    titles=[k for k,_ in GROUPS]+['另选游览点 '+str(n-9)for n in range(10,pages+1)]
    index=[visible([text('圆 明 三 园   ','gold'),text('总平面 105 景   ','aqua'),text('取导览书','yellow','book')])]
    pairs=[]
    for p,title in enumerate(titles,1):
        items=[s for s in book if s['page']==p]
        pairs.append([text(f" {items[0]['no']:03} ","dark_aqua"),text(title+'  ','white',f'p{p}')])
        lines=[visible([text('‹ 总目   ','yellow','menu'),text(title,'gold')])]
        for j in range(0,len(items),2):
            line=[]
            for s in items[j:j+2]:
                n=s['no'];key=f's{n:03}'
                line.extend([text(f' {n:03} ','dark_aqua'),text(s['name']+'  ','white',key)])
                action=['tp @s '+str(s['x']+.5)+' '+str(s['y'])+' '+str(s['z']+.5)+' '+str(s['yaw'])+' '+str(s.get('pitch',0)),
                        'title @s actionbar '+jsonstr(text(f"{n:03}   {s['name']}",'gold')),
                        visible([text('‹ 上一景  ','aqua',f's{(n-2)%len(book)+1:03}'),text(' 此页  ','yellow',f'p{p}'),text(' 总目  ','gold','menu'),text(' 下一景 ›','aqua',f's{n%len(book)+1:03}')])]
                file(dest/(key+'.mcfunction'),action)
            lines.append(visible(line))
        lines.append(visible([text('‹ 前一页   ','aqua',f'p{(p-2)%pages+1}'),text('  后一页 ›','aqua',f'p{p%pages+1}')]))
        file(dest/f'p{p}.mcfunction',lines)
    for j in range(0,len(pairs),2):
        index.append(visible(sum(pairs[j:j+2],[])))
    index.append(visible([text('回大宫门','yellow','s001'),text('    临福海','aqua','s057'),text('    西洋楼','green','s074')]))
    file(dest/'menu.mcfunction',index)
    # Optional hotbar book; never changes inventory unless ymy:book is explicitly run.
    file(dest/'book.mcfunction',[book_command(book,titles)])
    # Verify each clickable target and JSON component; no tick, scheduled or auto-run functions.
    own=['menu','book']+[f'p{p}' for p in range(1,pages+1)]+[f"s{s['no']:03}" for s in book]
    for name in own:
        f=dest/(name+'.mcfunction')
        for row in f.read_text('utf8').splitlines():
            if row.startswith('tellraw '):
                for item in json.loads(row[11:])[1:]:
                    if 'clickEvent'in item:assert (dest/(item['clickEvent']['value'].split(':')[-1]+'.mcfunction')).exists()
def book_command(book,titles=None):
    """Build, escape, parse and validate the nested Brigadier-SNBT-JSON visitor book."""
    from nbtlib import parse_nbt
    if titles is None:
        pages=max(r['page']for r in book)
        titles=[k for k,_ in GROUPS]+['另选游览点 '+str(n-9)for n in range(10,pages+1)]
    count=(len(titles)+7)//8
    def goto(label,n):
        return dict(text=label,color='dark_blue',clickEvent=dict(action='change_page',value=str(n)))
    listing=[]
    pgs=[]
    for j,title in enumerate(titles):
        sub=[s for s in book if s['page']==j+1]
        listing.append((title,sub[0]['no'],count+len(pgs)+1))
        for off in range(0,len(sub),9):
            arr=[text(title+(' 续' if off else '')+'\n\n','dark_red')]
            for s in sub[off:off+9]:
                arr.append(dict(text=f"{s['no']:03}  {s['name'].split('·')[0][:9]}\n",color='dark_aqua',
                    clickEvent=dict(action='run_command',value=f"/function ymy:s{s['no']:03}")))
            arr.append(goto('\n‹ 返回总目',1+j//8))
            pgs.append(arr)
    index=[]
    for j in range(count):
        arr=[text('圆明三园图引\n\n','dark_red')]
        for title,no,dest in listing[j*8:j*8+8]:arr.append(goto(f'{no:03}  {title}\n',dest))
        if j+1<count:arr.append(goto('\n续看总目 ›',j+2))
        else:arr.append(goto('\n‹ 返回首页',1))
        index.append(arr)
    raw=[jsonstr(['']+p) for p in index+pgs]
    # Backslashes in JSON line breaks must be quoted again for the SNBT reader.
    nbt=','.join("'"+q.replace("\\","\\\\").replace("'","\\'")+"'" for q in raw)
    target='{title:"圆明三园图引",author:"三园复原",pages:['+nbt+']}'
    result=parse_nbt(target)
    assert [str(t) for t in result['pages']]==raw
    linked=[]
    for q in raw:
        for obj in json.loads(q)[1:]:
            e=obj.get('clickEvent')
            if not e:continue
            if e['action']=='run_command':linked.append(int(e['value'].split(':s')[-1]))
            else:assert e['action']=='change_page'and 1<=int(e['value'])<=len(raw)
    assert sorted(linked)==list(range(1,len(book)+1))
    cmd='give @s minecraft:written_book'+target+' 1'
    assert len(cmd.encode('utf8'))<32767 and len(raw)<=100
    return cmd

def guide(book,out):
    out=Path(out)
    with (out/'游览坐标.csv').open('w',encoding='utf-8-sig',newline='')as f:
        v=csv.writer(f);v.writerow(['图号或游览序号','游览分组','景名','X','Y','Z','朝向','俯角','原版命令'])
        for a in book:v.writerow([a['no'],a['group'],a['name'],a['x'],a['y'],a['z'],a['yaw'],a.get('pitch',0),f"/tp @s {a['x']+.5} {a['y']} {a['z']+.5} {a['yaw']} {a.get('pitch',0)}"])
    (out/'visits.json').write_text(jsonstr(book),encoding='utf8')
if __name__=='__main__':
    points=prepare()
    pack(ROOT/'tmp'/'anvil-test',points)
    print(len(points),points[0],points[57],points[83],points[104])
