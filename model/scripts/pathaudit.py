"""逐页核查导览内实际引用的本地文件和各分册目录。"""
from pathlib import Path
import sys,csv,io,re,json,os
from urllib.parse import urlsplit,unquote
from html.parser import HTMLParser
from edition import guard,base,tmp,sha
class Nav(HTMLParser):
    def __init__(self,file):
        super().__init__();self.file=file;self.links=[];self.ids=set()
    def handle_starttag(self,name,attrs):
        a=dict(attrs)
        if 'id'in a:self.ids.add(a['id'])
        for k in ('href','src','poster'):
            if not a.get(k):continue
            loc=a[k]
            if loc.startswith(('#','data:','blob:','javascript:','mailto:')):continue
            u=urlsplit(loc)
            if u.scheme or u.netloc:continue
            if not u.path:continue
            self.links.append((name,k,loc,unquote(u.path)))
def scan(folder):
    guard()
    rows=[];missing=[];index={};cross=set()
    for f in sorted(folder.glob('*.html')):
        guard()
        n=Nav(f)
        n.feed(f.read_text('utf-8-sig'));n.close()
        index[f.name]=n.ids
        for a,k,loc,ref in n.links:
            dest=Path(os.path.normpath(str(f.parent/ref)))
            known={'../校核资料/泽兰堂校勘.md':'notes/zelan31.md','../校核资料/海晏堂水钟.md':'notes/zodiac43.md'}
            if ref in known:
                source=base/known[ref]
                if folder.parent==tmp:dest=source
                elif not dest.is_file()or sha(dest)!=sha(source):missing.append((f.name,loc,'与原稿不符'));continue
                rows.append([f.name,a,k,loc,ref,dest.stat().st_size])
                continue
            if not dest.is_relative_to(folder):missing.append((f.name,loc,'外部'));continue
            if not dest.is_file():missing.append((f.name,loc,'缺少'));continue
            if dest.suffix=='.html'and f.name=='三园漫游.html':cross.add(dest.name)
            rows.append([f.name,a,k,loc,dest.relative_to(folder).as_posix(),dest.stat().st_size])
    missing+=list(('三园漫游.html',p,'无入口')for p in sorted(set(index)-{'三园漫游.html'}-cross))
    print('checked',len(index),len(cross),len(rows),'missing',len(missing),missing[:12])
    assert not missing
    s=io.StringIO(newline='')
    w=csv.writer(s,lineterminator='\n')
    w.writerow(['网页','元素','属性','原链接','本地目标','大小（字节）']);w.writerows(rows)
    return len(index),len(rows),s.getvalue().encode('utf-8-sig')
if __name__=='__main__':
    n=sys.argv[1];folder=tmp/('guide'+n)
    if len(sys.argv)>2:folder=base/'output'/sys.argv[2]/'导览'
    pages,links,data=scan(folder)
    p=tmp/('audit'+n)/'离线链接.csv'
    if len(sys.argv)>2:assert p.read_bytes()==data
    else:p.write_bytes(data)
    print('PASS Local paths',pages,links,sha(p))
