"""Build the collision and component libraries on Windows with 64-bit MinGW."""
from pathlib import Path
import subprocess,hashlib
folder=Path(__file__).resolve().parent
root=folder.parent
dest=root/'tmp/walklib'
dest.mkdir(exist_ok=True,parents=True)
for name in ('footnet','roadnet'):
    assert not(root/'PAUSE').exists()
    source=folder/f'{name}.cpp';target=dest/f'{name}.dll'
    flags=['g++','-std=c++20','-O3','-static','-shared']
    stamp=dest/(name+'.sha256')
    key=hashlib.sha256(source.read_bytes()+' '.join(flags).encode()).hexdigest()
    if not (stamp.exists() and stamp.read_text()==key and target.exists()):
        temp=dest/(name+'-pending.dll')
        subprocess.run([*flags,str(source),'-o',str(temp)],check=True)
        temp.replace(target)
        stamp.write_text(key,'ascii')
    print('PASS',name,key)
