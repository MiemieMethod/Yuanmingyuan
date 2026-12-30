"""从已交付的坐标、校录和文献表编排便于查阅的分景记录与题额索引。"""
from pathlib import Path
import csv,io,json,sys,collections,re
from edition import get,guard,base,tmp,write
def build(n,folder):
    guard()
    dest=base/'output'/folder
    a=dest/'校核资料'
    current=tmp/('edition'+n)
    folder=current/'文献依据'
    cards=get(folder/'cards.json')
    labels=get(a/'plaque.json')
    pts=get(a/'visits.json')
    index=get(a/'register.json')
    test=get(current/'guidecheck.json')
    assert len(pts)==len(cards)==test['places']
    assert len(index)==test['objects']
    group=collections.defaultdict(list)
    extra=collections.defaultdict(list)
    works=collections.defaultdict(list)
    heading={p['no']:p['name'] for p in pts}
    for q in index:group[q['parent']].append(q)
    for c in cards.values():
        if 'parent'in c:extra[c['parent']].append(c['no'])
    def refs(links,k):
        items=[]
        for i,p,why in links:
            if p:items.append(f'资料 {i} · 第{p}页（{why}）')
            else:items.append(f'资料 {i}（{why}）')
            works[i].append((p,k,why))
        return '、'.join(items)
    summary=['# 圆明三园分景校录','',
        f'本卷收录主景 105 处，另选游览点 {len(pts)-105} 处，建筑、院落、地貌和水工等 {len(index)} 项。按游览编号排列。以 G 开头的编号对应《建筑与地物索引》。',
        '', '资料号见同目录《卷册校验.csv》，按文件页序计数。依据强弱仅指该条说明可核对的范围。外观、室内和材料还原保留了文字说明中的限制。站位用脚底坐标，移动至方块中心。图咏顺序对应早年作品，和焚毁前的园貌有时间差。','',
        '## 分区目录','']
    before=None
    for p in pts:
        if p['group']!=before:
            a0=p['no'];a1=max(v['no']for v in pts if v['group']==p['group'])
            s=f"{a0:03}–{a1:03}　{p['group']}"
            summary+=['- '+s]
            before=p['group']
    previous=None
    for p in pts:
        guard()
        j=p['no'];c=cards[str(j)];hh=p['group']
        assert c['title']==p['name']
        if hh!=previous:
            summary+=['',f'## {hh}',''];previous=hh
        summary+=[f"### {j:03}　{p['name']}",'',f"X {p['x']}　Y {p['y']}　Z {p['z']}  ·  `/function ymy:s{j:03}`",'',
            c['look'],'',f"**复原依据{c['strength']}**　{c['choice']}",'',
            refs(c['refs'],str(j).zfill(3)),'']
        if 'variant'in c:
            v=c['variant']
            summary+=[f"**四十景第 {v['view']} 景《{v['title']}》**　{v['remark']}",'',refs(v['refs'],f"{j:03} 图咏"),'']
        if 'parent'in c:
            m=c['parent']
            summary+=[f"所属主景　{m:03} {heading[m]}",'']
        if j in extra:
            summary+=['补充游览点　'+'、'.join(f'{h:03} {heading[h]}'for h in extra[j]),'']
        if j in group:
            for q in group[j]:
                key=f"G{q['id']:04}"
                label=f"**{key}　{q['name']}**　{q['kind']} · {q['status']} · 依据{q['basis']}"
                if q.get('place'):
                    xyz=q['place']
                    label+=f"　到访 X {xyz[0]}　Y {xyz[1]}　Z {xyz[2]}"
                summary+=[label,'',q['note'],'',refs(q['refs'],key),'']
    for v in get(base/'notes/copper.alternate.json'):
        refs(v['refs'],"铜版第%02d幅"%v['key'])
    assert len(works)==test['cited']and sum(map(len,works.values()))==test['refs']
    write(a/'分景校录.md','\n'.join(summary)+'\n')
    def table(filename,header,rows):
        body=io.StringIO()
        output=csv.writer(body,lineterminator='\n')
        output.writerow(header)
        output.writerows(rows)
        write(a/filename,body.getvalue())
    assert len(labels)==get(a/'summary.json')['labels']
    if (a/'原签位置.json').exists():
        orig=get(a/'原签位置.json')
        bill=get(a/'匾额/tablets.json')
        assert all(row in orig for row in labels)
        assert len(orig)==bill['existing']==len(labels)+bill['passed']
        assert all(orig[row['no']-1][:3]==row['p'] and ''.join(orig[row['no']-1][3])==row['text'] for row in bill['tablets'])
        labels=orig
    table('题字方块.csv',['序号','X','Y','Z','第一行','第二行','第三行','第四行'],([i,x,y,z,*lines]for i,(x,y,z,lines)in enumerate(labels,1)))
    table('原卷反查.csv',['资料号','文件页序','对应景号或地物号','定位内容'],([i,p or '',k,why]for i in sorted(works)for p,k,why in sorted(works[i])))
    plates=get(base/'notes/copper.alternate.json')
    assert len(plates)==test['copperViews']==20
    def printrows():
        for v in plates:
            i=v['key']
            refs={a:b for a,b,_ in v['refs']}
            loc='、'.join(str(a)for a in sorted(refs) if not refs[a])
            assert refs[199]==refs[200]==i+3 and refs[201]==refs[202]==i
            for j in v['ids']:
                feature=index[j-1]
                assert feature['id']==j and feature.get('place')
                yield [i,v['title'],v['no'],f'G{j:04d}',feature['name'],feature['status'],refs[199],refs[201],loc,v['caption'].split('　',1)[-1],*v['eye'],*v['target'],v['fov'],f'/function ymy:copper/n{i:02d}',f'/function ymy:geo/g{j:04d}']
    table('西洋楼铜版二十幅对景.csv',['幅次','合订本书签原题','站号','地物号','附近地物','建造状态','卷199和200文件页','卷201和202文件页','单张图的资料号','画面观察','仿图眼位X','仿图眼位Y','仿图眼位Z','朝向目标X','朝向目标Y','朝向目标Z','水平视角','游戏查图指令','附近地物到访指令'],printrows())
    plate=get(base/'data/图2-2B-1.json')
    assert [e['key'] for e in plate]==list(range(1,130))
    def crosswalk():
        for e in plate:
            for i in e['ids']:
                q=index[i-1]
                assert q['id']==i and q.get('place'),q
                yield [e['key'],e['zone'],e['name'],e['station'],heading[e['station']],f'G{i:04d}',q['name'],q['status'],q['basis'],*q['xz'],*q['place'][:3],e.get('alias',''),e.get('notice',''),f'/function ymy:geo/g{i:04d}',f"/function ymy:s{e['station']:03d}",f"/function ymy:chart/n{e['key']:03d}",'资料4《中国皇家园林》文件第170页，图2-2B-1']
    table('总图129号对照.csv',['图号','图分区','原图题名','站号','站名','地物号','地物名称','建造状态','依据等级','地物X','地物Z','到访X','到访Y','到访Z','别称及其他写法','辨名定位说明','地物指令','游览站指令','游戏内图号索引','图源'],crosswalk())
    print('分景校录',len(pts),len(index),'题牌',len(labels),'资料',len(works),'引用',sum(map(len,works.values())))
if __name__=='__main__':build(*sys.argv[1:])
