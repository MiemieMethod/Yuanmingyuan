"""全园首处离地的低墙、附柱和桥头承石。范围逐件复核，只补实测的一层干缝。"""
import numpy as np
from blockstates import sid,NAME
# 名、西、北、东、南、空层、上层、补材、断面计数
BEDS=[
 ('膳房墙',4101,3381,4131,3381,69,'white_terracotta','stone_bricks',31),
 ('奶茶院墙',4158,3375,4182,3375,69,'white_terracotta','stone_bricks',25),
 ('东二所',4000,2887,4000,2891,69,'white_terracotta','stone_bricks',5),
 ('蔡常在院',3940,2964,3940,2968,69,'white_terracotta','stone_bricks',5),
 ('武圣祠东院',2841,189,2851,189,69,'white_terracotta','stone_bricks',11),
 ('如园西院',4682,2159,4682,2188,69,'stone_bricks','cobblestone',30),
 ('安澜园墙西',2345,405,2347,405,69,'andesite','stone_bricks',3),
 ('安澜园墙东',2352,405,2360,405,70,'andesite','stone_bricks',9),
 ('澄素楼侧柱',153,232,200,257,69,'polished_andesite','stone_bricks',5),
 ('吉祥所山坳独间柱',1628,2283,1643,2300,69,'smooth_stone','stone_bricks',1),
 ('方外观北墙附柱',3690,581,3785,581,69,'polished_diorite smooth_quartz_stairs','polished_diorite',15),
 ('方外观两山',3715,611,3765,611,69,'cut_sandstone','polished_diorite',4),
 ('如园西桥干岸承石',4682,2292,4708,2300,69,'polished_andesite stone_bricks smooth_stone','stone_bricks',63),
 ('涵秋馆高池压顶',3676,2387,3692,2404,75,'smooth_stone','andesite',49),
 ('云岑亭山石承阶',1503,1595,1521,1611,73,'smooth_stone','andesite',7)]
def apply(A,low):
    out={};ed=[]
    for n,x,z,X,Z,h,types,m,count in BEDS:
        a=A[z:Z+1,:,x:X+1];i=h-low
        mask=(a[:,i-1,:]!=sid('air'))&(a[:,i,:]==sid('air'))&(a[:,i+1,:]!=sid('air'))
        assert not np.any(mask&(a[:,65-low,:]==sid('water'))),n
        assert not np.any(mask&(a[:,i-1,:]==sid('water'))),n
        hits={NAME[j]for j in np.unique(a[:,i+1,:][mask])}
        assert hits<=set(types.split()),(n,hits)
        out[n]=int(mask.sum())
        assert out[n]==count,(n,out[n],count)
        ed.append((a[:,i,:],mask,sid(m)))
    for slab,mask,material in ed:slab[mask]=material
    return (sum(out.values()),out)

def roof(A,low):
    # 旧木件仍留在原高度。短梁上补木垫，吊梁由两端悬挂，不向地面加柱。
    pads=[(x,75,z,78,'spruce_log') for z,xs in ((1980,(680,690,700)),(1968,(684,695)),(2006,(690,))) for x in xs]
    pads += [(x,76,1941,79,'spruce_log') for x in (680,690,700)]
    pads += [(x,76,396,79,'spruce_planks') for x in (411,416)]
    pads += [(x,73,z,76,'dark_oak_log') for x,z in ((1206,1211),(1234,1207),(1189,1192),(1229,1181),(1207,1176))]
    pads += [(x,74,z,78,'dark_oak_log') for x in (1987,2017) for z in (1269,1281)]
    pads += [(x,75,605,80,'dark_oak_log') for x in (1943,1957)]
    changed=0
    def hook(x,y,z,h,m):
        a=A[z,:,x]
        assert NAME[a[y-low]]==m and NAME[a[h-low]] in ('spruce_log','spruce_planks','deepslate_tiles'),(x,y,z,h)
        r=a[y+1-low:h-low]
        assert np.all(r==sid('air'))
        r[:]=sid('chain[axis=y]' if len(r)>1 else m)
        return len(r)
    assert len(pads)==22
    for x,y,z,h,m in pads:
        assert NAME[A[z,y-low,x]]=='lantern',(x,y,z)
        changed+=hook(x,y+1,z,h,m)
    assert NAME[A[1446,73-low,1984]]=='lantern'
    for x in (1982,1986):changed+=hook(x,74,1446,77,'dark_oak_log')
    assert changed==34
    # 夹道西侧削低原坡时，蕨根须随地表落一格。
    if NAME[A[539,72-low,3639]]=='fern':
        assert [NAME[v]for v in A[539,70-low:72-low,3639]]==['grass_block','air']
        A[539,71-low:73-low,3639]=[sid('fern'),sid('air')]
    # 路肩与方河侧槽覆石占去的五株地被，就近移到等高原草地。
    for x,y,z,base,flora,u,v in TRANSPLANTS:
        s=A[z,y-low,x]
        if NAME[s]=='air':continue
        assert NAME[A[z,y-1-low,x]]==base and NAME[s]==flora,(x,y,z,NAME[s])
        assert NAME[A[v,y-1-low,u]]=='grass_block' and not A[v,y-low,u],(u,v)
        A[v,y-low,u]=s
        A[z,y-low,x]=sid('air')
    return changed

TRANSPLANTS=[[523,70,660,"gravel","grass",523,659],
             [4603,69,582,"polished_andesite","dandelion",4602,581],
             [4604,69,582,"stone_bricks","grass",4602,583],
             [4605,69,582,"stone_bricks","fern",4607,582],
             [4606,69,584,"polished_andesite","white_tulip",4607,584]]

