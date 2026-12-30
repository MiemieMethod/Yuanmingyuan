"""Combine page-verified historical references and actual final game viewpoints."""
from pathlib import Path
from collections import Counter
import json,csv,sys,math,re
from stage import ROOT,ZONES,CACHE
from concordance import table,crosslinks
import tour
BASE=Path('references').resolve()
def readfile(p):
    return json.loads(Path(p).read_text('utf-8-sig'))
def library():
    with (Path(__file__).resolve().parent/'atlas/卷册校验.csv').open(encoding='utf-8-sig')as f:rows=list(csv.DictReader(f))
    assert len(rows)==1441
    supp={s['no']:s for s in json.loads((Path(__file__).resolve().parent/'data/supplements60.json').read_text('utf8'))}
    works=[]
    for i,r in enumerate(rows):
        assert int(r["序号"])==i
        path=BASE/r["档案"]
        assert path.is_file()and path.stat().st_size==int(r['文件字节']),i
        n=int(r['PDF页数或图数']or 0)if path.suffix.lower()=='.pdf'else 0
        short={0:'样式房图档研究 · 一',1:'样式房图档研究 · 二',2:'样式房图档研究 · 三',3:'样式房图档研究 · 四',
               4:'中国皇家园林',5:'乾隆御品圆明园',58:'四十景图咏 · 绢本',59:'四十景画谱 · 水粉',152:'圆明园的故事',
               207:'御制圆明园图咏 · 光绪石印',568:'御制圆明园诗 · 四卷',569:'数字再现圆明园',570:'昔日的夏宫圆明园',571:'谁收藏了圆明园',572:'逝去的仙境圆明园'}.get(i,path.stem)
        if i in supp:
            assert Path(supp[i]['relative']).as_posix()==Path(r['档案']).as_posix()
            short=supp[i]['title']
        if 16<=i<=55:short='绢本原幅 · '+short
        if 60<=i<=149:short='四十景画谱 · 合册第'+str(i-59)+'页'
        if 208<=i<=563:short='御制图咏 · 合册第'+str(i-207)+'页'
        works.append(dict(no=i,file=r['档案'],href=path.as_uri(),title=short,pages=n))
    return works
def checkref(t,library):
    assert isinstance(t,list)and len(t)==3,t
    i,p,why=t
    assert type(i)is int and 0<=i<len(library) and type(p)is int and p>=0 and isinstance(why,str)and why.strip(),t
    w=library[i]
    if w['pages']:assert 1<=p<=w['pages'],t
    else:assert p==0,t
    if i==152:assert p<227,t
    return t
def load_cards(book=None,strict=True):
    if book is None:book=tour.prepare()
    lib=library()
    by={s['no']:s for s in book}
    cards={}
    for key in ZONES:
        f=ROOT/'notes'/f'{key}.guide.json'
        if not f.exists() and not strict:continue
        for c in readfile(f):
            n=c['no'];assert n not in cards and 1<=n<=105,n
            assert c['title']==by[n]['name'],(n,c['title'],by[n]['name'])
            assert c['strength']in ('强','中','弱')
            assert -180<=c['yaw']<=180 and c['refs']and c['look']and c['choice']
            for t in c['refs']:checkref(t,lib)
            c['region']=key
            cards[n]=c
    if strict:assert set(cards)==set(range(1,106)),sorted(set(range(1,106))-set(cards))
    by_name={p['name']:p['no']for p in book[105:]}
    for f in sorted((ROOT/'notes').glob('*.extra.json')):
        for c in readfile(f):
            n=by_name[c['title']]
            assert n not in cards and 1<=c['parent']<=105
            assert c['strength']in ('强','中','弱')and c['refs']and c['look']and c['choice'],(f,c)
            assert -180<=c['yaw']<=180 and -90<=c.get('pitch',0)<=90
            for t in c['refs']:checkref(t,lib)
            c.update(region=f.name.split('.')[0],no=n)
            cards[n]=c
    for item in table():
        n=item['no']
        if item['view']==28 and by_name.get('安澜园·四宜书屋')in cards:
            n=by_name['安澜园·四宜书屋']
        if n in cards:
            row=cards[n]
            row['variant']=dict(view=item['view'],title=item['title'],remark=item['remark'],refs=[checkref(k,lib)for k in crosslinks(item)])
    return cards,lib
def save(dest,pts):
    dest=Path(dest);dest.mkdir(exist_ok=True,parents=True)
    cards,lib=load_cards(pts)
    used=Counter();levels=Counter()
    with (dest/'逐景资料定位.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow(['景号','景名','组别','复原依据','资料号','文件页序','原卷相对路径','引文位置或用途','校核范围'])
        for n,r in sorted(cards.items()):
            levels[r['strength']]+=1
            for k,series in enumerate((r['refs'],r.get('variant',{}).get('refs',[]))):
                for i,p,why in series:
                    used[i]+=1
                    w.writerow([n,r['title'],pts[n-1]['group'],r['strength'],i,p or '',lib[i]['file'],why,'异本查阅'if k else '本景采用'])
    (dest/'cards.json').write_text(json.dumps(cards,ensure_ascii=False),encoding='utf8')
    (dest/'cited.json').write_text(json.dumps({i:lib[i]for i in sorted(used)},ensure_ascii=False),encoding='utf8')
    print(len(cards),'景',sum(len(q['refs'])for q in cards.values()),'处定位',len(used),'个原件或分册',sum(used.values()),'含异本',dict(levels))
    print('校正视角',[(p['no'],p['yaw'],cards[p['no']]['yaw'])for p in pts if p['no']in cards and p['yaw']!=cards[p['no']]['yaw']])
    return cards,lib
if __name__=='__main__':save(Path(sys.argv[1]),tour.prepare())
