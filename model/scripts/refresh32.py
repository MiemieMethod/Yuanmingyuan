from edition import *
target=base/'output'/'第三十二轮三园戏台'
fname='圆明三园·Java 1.20.1.zip'
back=Path('output/v32')
was='204bb60007ce23511c6da378484e15911bb9e9fa1a8cb19c359b957a982a9b73'
store=tmp/'early42'
d,g,a,ok,pl,V=checked('42')
assert sha(target/fname)==sha(back/fname)==was
assert target.resolve()==target and tmp.resolve()==tmp and back.resolve()==back
store.mkdir(exist_ok=True)
new=store/'校正总目.zip'
if not new.exists():archive(g,new,'Yuanmingyuan_1860_v32')
with zipfile.ZipFile(target/fname)as z,zipfile.ZipFile(new)as b:
    assert z.namelist()==b.namelist()
    diff=[]
    for i,j in zip(z.infolist(),b.infolist()):
        if i.CRC!=j.CRC or i.file_size!=j.file_size:
            assert i.filename.endswith('/data/ymy/functions/menu.mcfunction')
            u=z.read(i).decode().splitlines()
            v=b.read(j).decode().splitlines()
            assert v[:-1]==u and '/function ymy:maze"'in v[-1]
            diff.append(i.filename)
    assert len(diff)==1
checksum=sha(new)
guard()
for i,parent in enumerate([target,back]):
    p=parent/fname
    assert p.resolve()==p and sha(p)==was
    if i==0:copy(p,store/'待复核总目.zip')
    t=parent/'校正总目.part'
    copy(new,t)
    os.replace(t,p)
    assert sha(p)==checksum
p=target/'校核资料/原版验证.txt'
b=p.read_text('utf-8-sig')
before=next(t for t in b.splitlines()if t.startswith('PASS version='))
assert 'instructions=371056 'in before and 'instructions=371057 'in ok
p.write_text(b.replace(before,ok),'utf-8-sig')
p=back/'说明与校验.txt'
b=p.read_text('utf-8')
assert was in b
p.write_text(b.replace(was,checksum),'utf-8')
print('PASS patched menu',diff,checksum)
