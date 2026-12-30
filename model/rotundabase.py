"""八面亭南栏、花板和拱券。调整 Java 细件底托，不回写 Archivox 粗网。"""
import csv,json,zlib
from pathlib import Path
import numpy as np
from moonbase import ROOT,CACHE,load_region,check,NAME,LOW,sid,AIR,string
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'maze'
tab=CACHE/'tablets'
def changes():
    for x in (3499,3501):
        for y in (70,71):
            yield x,y,485,'quartz_stairs','smooth_quartz'
    for i in range(-2,3):
        yield 3500+i,73,485,('sandstone_wall'if i%2 else 'birch_fence'),'barrier'
        if i%2==0:yield 3500+i,74,485,'smooth_quartz_slab','air'
    # 仅在券腹消除直角半砖。柱头与背侧石梁保留。没有步道会碰到这些高处屏障。
    for i in (-1,1):
        yield 3500+i*2,79,485,'smooth_quartz_slab','barrier'
        yield 3500+i*2,80,485,'cut_sandstone','barrier'
        yield 3500+i,80,485,'smooth_quartz_slab','barrier'
    # 仰看时旧版出挑的半砖会遮住弧券。收回南侧九块旧券和前面两道粗装饰，改用细石条。
    for i in (-3,-2,2,3):
        yield 3500+i,79,486,'smooth_quartz_slab','air'
    for i in range(-2,3):
        yield 3500+i,80,486,['chiseled_sandstone','smooth_quartz_slab','chiseled_quartz_block'][abs(i)],'air'
    for i in range(-3,4):
        yield 3500+i,81,486,['chiseled_quartz_block','smooth_quartz','smooth_quartz','cut_sandstone'][abs(i)],'air'
        yield 3500+i,82,486,'chiseled_quartz_block' if abs(i)==3 else 'smooth_quartz','air'
        yield 3500+i,82,487,'smooth_quartz_slab','air'
    yield 3500,95,478,'gold_block','barrier'
def patch():
    check()
    work.mkdir(exist_ok=True,parents=True)
    folder=CACHE/'lettergrid'
    base=load_region(6,0,CACHE/'grid')
    a=load_region(6,0,folder).copy()
    replace=[];c=0
    for x,y,z,expected,repl in changes():
        at=z%512,y-LOW,x%512
        before=base[at]
        to=sid(repl)
        assert NAME[before]==expected and a[at]in (before,to),(x,y,z,string(before),string(a[at]))
        if a[at]!=to:c+=1
        a[at]=to
        replace.append([x,y,z,string(before),string(to)])
    assert c in (0,31,len(replace)) and len(replace)==49
    if c:
        tmp=folder/'rotunda.tmp'
        tmp.write_bytes(zlib.compress(a.tobytes(),1))
        assert zlib.decompress(tmp.read_bytes())==a.tobytes()
        check()
        tmp.replace(folder/'6-0.deflate')
    (work/'南面替换.json').write_text(json.dumps(replace,ensure_ascii=False,indent=1),'utf8')
    print('PASS Rotunda base',len(replace),c)
def raw(n,page):
    import pymupdf as fitz,io
    from PIL import Image
    with (ROOT/'atlas/卷册校验.csv').open(encoding='utf-8-sig') as fp:
        p=Path('references').resolve()/next(t[2]for t in list(csv.reader(fp))[1:] if int(t[0])==n)
    if not page:return Image.open(p).convert('RGB')
    with fitz.open(p)as f:
        q=f[page-1].get_images()[0][0]
        return Image.open(io.BytesIO(f.extract_image(q)['image'])).convert('RGB')
if __name__=='__main__':patch()
