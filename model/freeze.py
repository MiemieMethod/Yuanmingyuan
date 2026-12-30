"""Save a reproducible record of the building code attached to each frozen grid."""
import sys, zipfile, hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parent
dest=root/'tmp'/('stage'+sys.argv[1])
dest.mkdir(exist_ok=True,parents=True)
out=dest/'build-sources.zip'
files=list(sorted([*root.glob('*.py'),*root.glob('*.cpp'),*root.glob('*.ts'),*root.glob('*.md'),*root.glob('zones/*.py'),*root.glob('data/*'),*root.glob('data/zodiac43/*'),*root.glob('data/seats44/*'),*root.glob('data/fan45/*'),*root.glob('data/wen46/*'),*root.glob('data/lion47/*'),*root.glob('data/lan48/*'),*root.glob('data/fountain49/*'),*root.glob('data/hunt50/*'),*root.glob('data/spire51/*'),*root.glob('data/cascade52/*'),*root.glob('data/screen53/*'),*root.glob('data/screen54/*'),*root.glob('data/urn55/*'),*root.glob('data/obelisk56/*'),*root.glob('data/baroque57/*'),*root.glob('data/returns58/*'),*root.glob('data/returns58/v47/*'),*root.glob('data/ribbon59/*'),*root.glob('data/relief60/*'),*root.glob('notes/*.json'),*root.glob('notes/*.md'),*root.glob('scripts/*'),*root.glob('web/*')]))
def digest(data):return hashlib.sha256(data).hexdigest()
if len(sys.argv)==2:
    manifest={}
    with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=8)as z:
        for f in files:
            if not f.is_file() or f.name in {'resume2.py','resume_source.py'}:continue
            if (root/'PAUSE').exists():raise InterruptedError('暂停')
            name=f.relative_to(root).as_posix()
            body=f.read_bytes()
            manifest[name]=digest(body);z.writestr(name,body)
    (dest/'sources.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
    print(len(manifest),'files')
else:
    manifest=json.loads((dest/'sources.json').read_text('utf8'))
    print('变动',[(k)for k,v in manifest.items()if not (root/k).is_file()or digest((root/k).read_bytes())!=v])
