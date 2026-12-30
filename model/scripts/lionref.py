"""按资料号、PDF 页序和裁框提取铜狮校核底图。不调色，不补线。"""
from pathlib import Path
import pymupdf as f, os,sys,json,hashlib,io
from PIL import Image
root=Path.cwd()
assert (root/'data').is_dir()
dest=root/'data/lion47'
library=Path('references').resolve()
index={0:'013深*/*1.pdf',1:'013深*/*2.pdf',569:'数字再现圆明园_13335402.pdf',570:'昔日的夏宫圆明园*11542195.pdf',571:'谁收藏了圆明园_13360777.pdf'}
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    dest.mkdir(parents=True,exist_ok=True)
    dims=json.loads((dest/'specs.json').read_text('utf8'))
    files={};result=[]
    for k,r,p,w,rect,mag,title,label,note in dims:
        if (root/'PAUSE').exists():raise InterruptedError()
        if r not in files:
            path,=library.glob(index[r])
            with path.open('rb')as fin:h=hashlib.file_digest(fin,'sha256').hexdigest()
            files[r]=(path,h)
        path,digest=files[r]
        with f.open(path)as pdf:
            a=pdf[p-1]
            scale=w/a.rect.width
            clip=f.Rect([q/scale for q in rect])
            assert a.rect.contains(clip)
            image=a.get_pixmap(matrix=f.Matrix(scale*mag,scale*mag),clip=clip,alpha=False)
            data=image.tobytes('png')
        out=dest/(k+'.png')
        if out.exists():assert sha(out.read_bytes())==sha(data)
        else:out.write_bytes(data)
        s=Image.open(io.BytesIO(data)).size
        result.append(dict(key=k,ref=r,page=p,book=title,title=label,note=note,rect=rect,width=w,scale=mag,size=s,path=path.relative_to(library).as_posix(),source=digest,hash=sha(data)))
        print(k,r,p,s,len(data))
    text=json.dumps(result,ensure_ascii=False,indent=1)
    out=dest/'refs.json'
    if out.exists():assert out.read_text('utf8')==text
    else:out.write_text(text,'utf8')
if __name__=='__main__':main()
