"""Use the checked Minecraft function positions as the guide's fountain geometry."""
from pathlib import Path
import json,sys,shutil,re
def attach(data,folder):
    paths=[]
    for i in range(1,13):
        text=(folder/f'zodiac/h{i:02d}.mcfunction').read_text('utf-8')
        line=[]
        for v in text.splitlines():
            if ' run particle minecraft:dust 'not in v:continue
            v=v.split(' run particle minecraft:dust ',1)[1].split()
            assert v[-2:]==['force','@s'] and len(v)==14
            line.append([float(f)for f in v[4:7]])
        assert len(line)>30 and all(3863<x<3889 and 73<y<78 and 625<z<672 for x,y,z in line)
        paths.append(line)
    assert sum(map(len,paths))==588
    plate=data['copper'][9]
    assert plate['key']==10 and plate['no']==78 and plate['eye'][2]==plate['target'][2]
    data['jets']=paths
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    assert not(root/'PAUSE').exists() and re.fullmatch(r'\d+',sys.argv[1])
    n=sys.argv[1]
    dest=root/'tmp'/('guide'+n)
    p=dest/'舆图.js'
    data=json.loads(p.read_text('utf-8').removeprefix('window.GARDEN=').strip()[:-1])
    attach(data,root/'tmp'/('edition'+n)/'圆明三园·复原游览/datapacks/three_gardens/data/ymy/functions')
    js='window.GARDEN='+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('\u2028','\\u2028').replace('\u2029','\\u2029')+';\n'
    if (root/'PAUSE').exists():raise SystemExit(4)
    p.write_text(js,encoding='utf-8')
    for name in ('atlas.js','atlas.css'):shutil.copyfile(root/'web'/name,dest/name)
    print(len(data['jets']),'streams',sum(map(len,data['jets'])),'points')
