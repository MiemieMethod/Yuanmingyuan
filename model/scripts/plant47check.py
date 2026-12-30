"""第47版格差、花坛和柱脚支承。可在冷存试稿仍在临时目录时重演。"""
from baroquebase import *
import numpy as np, csv
def digest(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def audit():
    check()
    parent=ROOT/'tmp/gates57';dst=work.parent
    folders=[ROOT/'tmp/stage56/grid',parent/'preD/grid',parent/'preE/grid',CACHE/'grid']
    labels=['46版','弧道初稿','花坛复位','石托定稿']
    support=[list(csv.DictReader((p/'unstable.csv').open(encoding='utf-8-sig')))for p in (parent/'preD2/audit57',parent/'preE/audit57',dst)]
    assert list(map(len,support))==[8,0,0]
    files=sorted(folders[0].glob('*.deflate'));assert len(files)==88
    expected={tuple(e['tile']):e['count']for e in json.loads((CACHE/'diff.json').read_text('utf8'))['diffs']}
    counts=[0]*5;areas=[0]*5;geometry=[];tiles=[];flower=0
    herbs=set('grass fern dandelion poppy white_tulip allium azure_bluet blue_orchid oxeye_daisy lily_of_the_valley pink_tulip'.split())
    touch=[]
    for file in files:
        check()
        key=tuple(map(int,file.stem.split('-')))
        hashes=[digest(p/file.name)for p in folders]
        if len(set(hashes))==1:
            assert key not in expected
            tiles.append([file.stem,[0]*5,hashes]);continue
        A,B,C,D=[load_region(*key,p)for p in folders]
        row=[]
        for i,(U,V)in enumerate([(A,B),(A,C),(A,D),(B,C),(C,D)]):
            q=U!=V
            total=int(q.sum());counts[i]+=total;areas[i]+=int(total>0)
            row.append(total)
            if i==2:
                assert total==expected.get(key,0)
                r=U[q].astype('i8')*65536+V[q]
                for n,t in zip(*np.unique(r,return_counts=True)):
                    if NAME[n//65536]in herbs and NAME[n%65536]in herbs:flower+=int(t)
            if i>=3 and total:
                assert key==(8,1)
                z,y,x=np.nonzero(q)
                bbox=[int(x.min())+4096,int(y.min())+LOW,int(z.min())+512,int(x.max())+4096,int(y.max())+LOW,int(z.max())+512]
                geometry.append([labels[i-2],labels[i-1],bbox,total])
                if i==3:assert bbox[1]==bbox[4]==68 and 655<=bbox[2]<=bbox[5]<=679
                if i==4:
                    assert total==26
                    for a,b,c in zip(x,y,z):
                        touch.append([int(a)+4096,int(b)+LOW,int(c)+512,string(U[c,b,a]),string(V[c,b,a])])
        tiles.append([file.stem,row,hashes])
    flowers=[]
    old=load_region(8,1,folders[0]);d=load_region(8,1,folders[-1])
    for r in support[0]:
        x,y,z=map(int,[r['x'],r['y'],r['z']])
        flowerpos=z%512,y-LOW,x%512
        assert NAME[old[flowerpos]]==NAME[d[flowerpos]]=='white_tulip' and NAME[d[z%512,y-1-LOW,x%512]]=='grass_block'
        flowers.append([x,y,z])
    for x in [4188,4220]:
        assert NAME[d[664%512,69-LOW,x%512]]=='flowering_azalea_leaves'
        assert NAME[d[664%512,68-LOW,x%512]]=='grass_block'
    print('counts',counts,areas,'flower',flower,geometry,flush=True)
    assert counts[:3]==[65142,64982,64998]and areas==[28,28,28,1,1] and flower==0
    assert len(touch)==26
    data={'顺序':labels,'区域校验':tiles,'次序':['46版到弧道初稿','46版到花坛复位','46版到石托定稿','弧道初稿到花坛复位','花坛复位到石托定稿'],
          '变化格数':counts,'涉及区域':areas,'矮草花互换':flower,'原版放置失败':list(map(len,support)),'石托逐格':touch,'白郁金香':flowers,
          '调整边界':geometry,'题额相等':digest(folders[0]/'plaques.json')==digest(folders[-1]/'plaques.json')}
    assert data['题额相等']
    save(dst/'植栽与格差.json',data)
    print('PASS plant and support',counts,areas)
if __name__=='__main__':audit()
