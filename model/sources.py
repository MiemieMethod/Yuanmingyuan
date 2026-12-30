"""原始图档只读清点。运行 python sources.py 可重建索引。"""
from pathlib import Path
import json,zipfile, re, csv
from xml.etree import ElementTree
from PIL import Image
import pymupdf as fitz
Image.MAX_IMAGE_PIXELS=None
SRC=Path(r"references").resolve()
ROOT=Path(__file__).resolve().parent
def additions():
    return json.loads((ROOT/'data/supplements60.json').read_text('utf8'))
def ordered():
    tail=[SRC/t['relative']for t in additions()]
    assert len(tail)==len(set(tail)) and all(x.is_file()for x in tail)
    # 前573号以卷册首次登记的相对路径为准。新到书不能挤占既有的指图编号。
    with (ROOT/'atlas/卷册校验.csv').open(encoding='utf-8-sig')as f:
        old=[SRC/r[2]for r in csv.reader(f)if r[0].isdigit()and int(r[0])<573]
    if len(old)!=573 or len(set(old+tail))!=len(old)+len(tail) or not all(p.is_file()for p in old):raise ValueError('原册缺失或编号重复，请核对卷册校验表')
    return old+tail
def natural(p):return tuple(int(i) if i.isdigit() else i for i in re.split(r'(\d+)',str(p)))
def record(f):
    park='圆明园遗址公园·学术资料' in f.parts
    tag=('园方-'+f.parent.name+'-' if park else '')
    result={'档案':str(f.relative_to(SRC)),'字节':f.stat().st_size,'格式':f.suffix[1:].lower(),'页数':'','尺寸':'','备注':''}
    try:
        if f.suffix.lower()=='.pdf':
            with fitz.open(str(f)) as doc:
                result['页数']=len(doc)
                result['尺寸']='%.1f × %.1f pt' % (doc[0].rect.width,doc[0].rect.height)
                toc=doc.get_toc()
                if toc:
                    result['备注']=f'书签 {len(toc)} 条'
                    if len(doc)>5:
                        (ROOT/'atlas'/(tag+f.stem+'.toc.txt')).write_text('\n'.join(f'{pg:04} ' + '  '*(d-1)+t for d,t,pg in toc),encoding='utf8')
        elif f.suffix.lower()=='.mp4':
            import av
            with av.open(str(f))as a:
                video=a.streams.video[0]
                result['尺寸']=f'{video.width} × {video.height} px'
                result['备注']=f'{a.duration/1000000:.3f} 秒，按时分秒定位'
        elif f.suffix.lower()=='.txt':
            text=f.read_text(encoding='utf-8-sig')
            assert text.strip() and 'https://'in text
            result['备注']=f'文字 {len(text)} 字符，按原题名查著录'
        elif f.suffix.lower()=='.docx':
            with zipfile.ZipFile(f) as archive:
                doc=ElementTree.fromstring(archive.read('word/document.xml'))
                ps=[''.join(x.text or '' for x in p.iter() if x.tag.endswith('}t'))for p in doc.iter() if p.tag.endswith('}p')]
                (ROOT/'tmp'/(tag+('延清堂.txt' if park else 'docx-reference.txt'))).write_text('\n'.join(ps),encoding='utf8')
                result['备注']=f'段落 {len(ps)} 条'
        else:
            with Image.open(f) as im:
                result['尺寸']='%d × %d px' % im.size
                result['备注']=im.mode
    except Exception as err: result['备注']='异常 '+repr(err)
    return result
if __name__=='__main__':
    files=ordered()
    print(len(files),flush=True)
    with (ROOT/'atlas'/'资料目录.csv').open('w',encoding='utf-8-sig',newline='')as stream:
        for no,p in enumerate(files):
            r=record(p)
            if not no:
                writer=csv.DictWriter(stream,fieldnames=list(r.keys()))
                writer.writeheader()
            writer.writerow(r)
            if r['页数'] and r['页数']>2 or '异常' in r['备注'] or no%50==0: print(no,r['页数'],p.name,r['备注'],flush=True)
            stream.flush()
