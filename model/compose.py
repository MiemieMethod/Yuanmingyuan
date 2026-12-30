"""将各独立景区叠合成世界坐标网格，复核边界、门窗和游览点。
运行 python stage.py... 后再运行 python compose.py。
"""
from pathlib import Path
import os,json,sys,zlib,time,collections,functools,math
import numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from blockstates import *
from anvil import NY,LOW,HIGH
from earth import terrain,preview,dt,noise
from grove import place_trees,details
from stage import W,L,CACHE,ROOT,arrays,data,ZONES
from siteio import BASE,jsonout
from foundation import soil_profile
from voxel import P
def check():
    if (ROOT/'PAUSE').exists():raise InterruptedError('PAUSE')
def bed(g):
    """实体地基，面层由草土、园路、块石和水底分区构成。"""
    rng=np.random.default_rng(1790)
    h=g['height'];wet=g['wet'];inland=g['inland']
    surface=np.full_like(h,GRASS,'u2')
    rngmap=rng.integers(0,256,h.shape,'u1')
    def scatter(q,s):
        v=lut(s)
        surface[q]=v[rngmap[q]%len(v)]
    scatter(g['rock'],'tuff tuff andesite mossy_cobblestone stone andesite stone cobblestone moss_block tuff')
    scatter(wet,'clay clay gravel gravel gravel sand stone clay gravel clay dirt')
    scatter(wet&(h<=60),'clay clay stone gravel clay stone stone andesite')
    scatter((inland>=1)&(inland<4)&~wet&(rngmap<95),'gravel andesite moss_block coarse_dirt gravel tuff grass_block grass_block grass_block')
    scatter((g['shade']>153)&(rngmap%3==0)&~g['rock']&~wet&(g['garden']>0),'grass_block grass_block grass_block moss_block coarse_dirt')
    scatter((g['pasture']&~wet&(rngmap<33)),'coarse_dirt grass_block rooted_dirt grass_block')
    scatter((g['path']>0)&(g['path']<=5),'dirt_path dirt_path gravel packed_mud coarse_dirt dirt_path gravel')
    # 响水至船坞东口的山径，散铺砾土，保留每一原实测整级落脚面。
    scatter(g['path']==2,'packed_mud coarse_dirt gravel packed_mud packed_mud coarse_dirt')
    scatter(g['path']>5,'stone_bricks stone smooth_stone andesite stone polished_andesite smooth_stone')
    surface[(g['path']>=7)&(rngmap<68)]=sid('andesite')
    # 补路用整格铺地，免在高差边缘多出十六分之一格的门槛。保留手铺踏步。
    scatter(g['joins']==3,'packed_mud gravel coarse_dirt packed_mud gravel rooted_dirt coarse_dirt')
    scatter(g['joins']==6,'stone andesite andesite smooth_stone polished_andesite stone stone_bricks')
    out=np.zeros((L,NY,W),dtype='u2')
    # Fill each column in strips without materializing an additional world-size mask.
    for a in range(0,L,128):
        check()
        t=a+128
        slab=out[a:t]
        ht=h[a:t]
        water=wet[a:t]
        slab[:,:7,:]=STONE
        for y in range(55,int(ht.max())+1):
            layer=slab[:,y-LOW,:]
            layer[ht>y+2]=STONE
            layer[(ht>y)&(ht<=y+2)]=DIRT
            np.copyto(layer,surface[a:t],where=ht==y)
            if y<=65:layer[water&(ht<y)]=WATER
    soil_profile(out,g)
    return out
def farms(A,g):
    q=g['field']&(g['path']==0)&(g['inland']>=2)&~g['occ']
    q=cv2.erode(q.astype('u1'),np.ones((7,7),'u1')).astype(bool)
    z,x=np.nonzero(q)
    pathways=(x%49==0)|(z%65<2)
    canal=((x%9)==0)&~pathways
    arable=~(pathways|canal)
    A[z[canal],68-LOW,x[canal]]=WATER
    A[z[arable],68-LOW,x[arable]]=sid('farmland[moisture=7]')
    ripen=lut('wheat[age=6] wheat[age=7] wheat[age=4] wheat[age=5] wheat[age=7]')
    A[z[arable],69-LOW,x[arable]]=ripen[((x[arable]//49+z[arable]//65)%5)]
    A[z[pathways],68-LOW,x[pathways]]=sid('coarse_dirt')
    return int(x.size)
def overlap(A,zones):
    """Geometry-only overlap, excluding the terrain layer. Name both incoming and prior pieces."""
    idx=np.zeros((L,W),dtype='u2')
    packed={}
    reports=[]
    for no,n in enumerate(zones):
        x,y,z,i=arrays(n)
        built=i!=0
        footprint=np.zeros((L,W),'u1')
        footprint[z[built],x[built]]=1
        needs=idx[z,x]!=0
        keys=(z.astype('i8')*W+x)*NY+(y-LOW)
        if needs.any():
            for prev_id,prev in enumerate(zones[:no]):
                part=((idx[z,x]&(1<<prev_id))!=0)
                if not np.any(part):continue
                which=np.flatnonzero(part)
                kz=keys[part]
                other,other_i=packed[prev]
                see=footprint[(other//NY)//W,(other//NY)%W]!=0
                if not see.any():continue
                hit,ia,ib=np.intersect1d(kz,other[see],assume_unique=True,return_indices=True)
                if hit.size:
                    ia=which[ia]
                    dif=(i[ia]!=other_i[see][ib])&(y[ia]>=69)
                    k=ia[dif]
                    cells=collections.Counter((int(x[j]//48),int(z[j]//48)) for j in k)
                    reports.append(dict(early=prev,last=n,sameOrGround=int(len(ia)-len(k)),higher=int(len(k)),tiles=[[u*12+64,v*12+288,c]for (u,v),c in cells.most_common(18)]))
        idx[footprint!=0]|=1<<no
        packed[n]=keys,i
        # Non-air blocks are written once. An explicit air instruction only carves above the reference terrain (or indoor sunken rooms).
        put=built|(y>=69)
        if n=='lake':
            # 碧桐书院四格退土。保留两端闸口石楣下、池面上、闸板前的两格净空。
            sluice=((x==1574)|(x==1602))&(z==1520)&(y>=66)&(y<=67)&(i==AIR)
            assert int(sluice.sum()) in (0,4)
            put|=sluice
            # 万方安和十字亭西折回的换舟岸。按分区退土，不挤占原图水面和连续的岸石。
            pier=(((x>=764)&(x<=765)&(z>=1802)&(z<=1804)&((y==67)|(y==68)))|
                  ((x==766)&(z==1802)&(y==67))|((x==763)&(z==1804)&(y==68)))&(i==AIR)
            assert int(pier.sum()) in (0,13),('十字亭北岸',int(pier.sum()))
            assert np.all(np.isin(A[z[pier],y[pier]-LOW,x[pier]],[sid(v)for v in (
                'air','grass_block','moss_block','coarse_dirt','dirt','gravel','tuff','stone','andesite','cobblestone')]))
            put|=pier
        if n=='fuhai':
            # 夹山桥外四截岸石及半级收头，材料由分区给定。清理被自动地表重填的 Y68。
            bank=((((x>=3248)&(x<=3259))&((z==1819)|(z==1829)))|((z==1819)&(x>=3281)&(x<=3287))|((z==1829)&(x>=3283)&(x<=3287)))&(y==68)&(i==AIR)
            assert int(bank.sum())in (0,36)
            assert not np.any(A[z[bank],68-LOW,x[bank]]==WATER)
            put|=bank
        if n=='north':
            # 平湖秋月岸阶。铺装使地形抬高，只对明确指定的二十四个空气格退土。
            ramp=(x>=2461)&(x<=2463)&(((z>=757)&(z<=758)&(y==68))|((z>=759)&(z<=761)&(y>=67)&(y<=68)))&(i==AIR)
            assert int(ramp.sum())in (0,24)
            put|=ramp
            # 课农轩东村石台。原分区在两行下层石脚上留气，按干岸台阶退土。
            turn=(x>=2249)&(x<=2263)&(z>=363)&(z<=364)&(y==68)&(i==AIR)
            assert int(turn.sum()) in (0,30)
            assert not np.any(A[z[turn],68-LOW,x[turn]]==WATER)
            put|=turn
        if n=='west':
            # 田字房树下断续卧石，原土层在岸面上复埋两片 12+9 格。显式留空，不牵涉水面。
            shore=(((x>=1405)&(x<=1420)&(z==1237))|((x>=1444)&(x<=1454)&(z==1238)))&(y==68)&(i==AIR)
            assert int(shore.sum())in (0,21)
            put|=shore
        if n=='changchun':
            # 狮子林石洞北口与延景楼池西岸。只按原分区明确写出的空位退土，石阶与水线不动。
            mouth=((x>=4932)&(x<=4933)&(z>=792)&(z<=794))|((x==4916)&(z>=822)&(z<=825))
            put|=mouth&(y==68)&(i==AIR)
            # 狮子林清淑斋北，磴道东端收向藤架。仅放出五块岸石上指定的七格气口。
            tread_slot=(z==811)&(x>=4865)&(x<=4869)&((y==68)|((y==67)&(x>=4866)&(x<=4867)))&(i==AIR)
            assert int(tread_slot.sum()) in (0,7)
            side=A[z[tread_slot],y[tread_slot]-LOW,x[tread_slot]]
            assert np.all(np.isin(side,[sid(n)for n in ('grass_block','dirt','andesite','moss_block','air','stone','tuff','gravel')]))
            put|=tread_slot
            # 流香渚北岸的步行踏步与放船面。只退三格宽步道上方的后生成草皮。
            quay=(z>=1214)&(z<=1216)&(((x>=3501)&(x<=3504)&(y==68))|((x>=3505)&(x<=3507)&(y>=67)&(y<=68)))
            put|=quay&(i==AIR)
            # 如园西院斜池西侧下水石磴。只清除两个踏步上方的九格覆土，保留左、右护岸。
            step=(z>=2124)&(z<=2126)&(((x==4708)&(y==68))|((x==4709)&(y>=67)&(y<=68)))&(i==AIR)
            assert int(step.sum()) in (0,9)
            assert not np.any(A[z[step],y[step]-LOW,x[step]]==WATER)
            put|=step
        if n=='europe':
            # 花园门西小板桥南端三格宽低路，两组踏步之间只退六格草皮。
            apron=(x>=3448)&(x<=3450)&(z>=564)&(z<=565)&(y==68)&(i==AIR)
            assert int(apron.sum()) in (0,6)
            assert not np.any(A[z[apron],68-LOW,x[apron]]==WATER)
            put|=apron
        # 以分区踏步和临水削坡的显式留空为界，清除合成时补回的岸土。仅限干地。
        if n in ('enclosure','changchun','lake'):
            if n=='enclosure':
                lowpath=(x>=28)&(x<=30)&(z>=40)&(z<=43)&(y==68)
                qty=12
            elif n=='lake':
                lowpath=(x==672)&(z>=1650)&(z<=1651)&(y==68)
                qty=2
            else:
                lowpath=(x>=4763)&(x<=4765)&(z>=2180)&(z<=2186)&(y==68)
                lowpath|=(x>=4784)&(x<=4787)&(z>=2173)&(z<=2176)&(y>=67)&(y<=68)
                qty=28
            lowpath&=(i==AIR)
            assert int(lowpath.sum()) in (0,qty),(n,int(lowpath.sum()))
            assert not np.any(A[z[lowpath],y[lowpath]-LOW,x[lowpath]]==WATER)
            put|=lowpath
        A[z[put],y[put]-LOW,x[put]]=i[put]
    return reports
def foundations(A,g,zones):
    # Exposed solid bases whose supports meet a bank receive a retaining course.
    start=68-LOW
    bases=(g['foot']&~g['wet']) & (A[:,start-1,:]==0)
    if "lake" in zones:
        # 书院池面对的两处闸洞各有闸楣，向下补砌会堵住进水槽。
        for sx in (1574,1602):
            if A[1520,65-LOW,sx]==WATER and A[1520,66-LOW,sx]==AIR:
                assert A[1520,67-LOW,sx]==AIR and A[1520,68-LOW,sx]!=AIR
                bases[1520,sx]=False
    if bases.any():
        for y in range(start-1,59-LOW,-1):
            q=bases&(A[:,y,:]==0)
            A[:,y,:][q]=sid('stone_bricks')
            bases=q
    masonry=mask(lambda n:n.endswith(('_bricks','_concrete','_terracotta','_andesite','_diorite','_quartz','_sandstone'))
                 or n in ('stone','smooth_stone','andesite','diorite','tuff','cobblestone','mossy_cobblestone','quartz_block','dirt','granite','mud_bricks','calcite','sandstone','grass_block'))
    vertical=np.array([n.endswith(('_log','_wood','_stem'))and p.get('axis')=='y'for n,p in zip(NAME,PROP)],bool)
    for name in zones:
        x,y,z,i=arrays(name)
        q=(i!=0)&(y>=57)&(y<=67)&(g['wet'][z,x])
        if not q.any():continue
        x,y,z,i=x[q],y[q],z[q],i[q]
        # Piles touch the water. A horizontal deck, arch crown or boat bottom never implies solid support.
        # Only the bottom visible block of a pile or stone footing may continue to the bed.
        y=y.astype('i4')
        q=(masonry[i]|vertical[i])&((y<=65)|(~g['pond'][z,x]&masonry[i]&(g['inland'][z,x]==0)))
        q&=A[z,y-LOW,x]==i
        below=A[z,y-LOW-1,x]
        q&=(below==0)|(below==WATER)
        if name=='fuhai':
            # No piles beneath the imperial barge or the three other static vessels.
            for x0,z0,x1,z1 in [(2475,1473,2552,1503),(2724,1377,2758,1388),(3156,995,3166,1021),(2540,1457,2566,1467)]:
                q&=~((x>=x0)&(x<=x1)&(z>=z0)&(z<=z1))
        x,y,z,i=x[q],y[q],z[q],i[q]
        for j in range(66,55,-1):
            b=A[z,j-LOW,x]
            q=(j<y)&((b==0)|(b==WATER))
            A[z[q],j-LOW,x[q]]=i[q]
            keep=(j>=y)|q
            x,y,z,i=x[keep],y[keep],z[keep],i[keep]
def recalc(A,zones):
    from connections import repair
    tri=[]
    for n in zones:
        x,y,z,i=arrays(n)
        ok=(i!=0)
        tri.append((x[ok].astype('i4'),y[ok].astype('i4')-LOW,z[ok].astype('i4')))
    x,y,z=[np.concatenate(r) for r in zip(*tri)]
    stats=repair(A,x,y,z)
    # 新添的台基和踏跺下面原来有园路。土径方块遇上盖会自行变为泥土。
    on=y>0
    u,v,w=x[on],y[on],z[on]
    road=A[w,v-1,u]==sid('dirt_path')
    u,v,w=u[road],v[road],w[road]
    above=A[w,v,u]
    below=SOLID[above]|STAIR[above]|SLAB[above]
    A[w[below],v[below]-1,u[below]]=sid('dirt')
    stats['covered_dirt_paths']=int(np.count_nonzero(below))
    return stats
def valid(A,x,y,z):
    if not (0<=x<W and 0<=z<L and LOW<y<HIGH):return False
    foot=int(A[z,y-1-LOW,x]);i=int(A[z,y-LOW,x]);j=int(A[z,y+1-LOW,x])
    return STAND[foot] and PASS[i] and PASS[j] and i!=WATER and j!=WATER
def adjust(A,dots):
    result=[]
    for s,x,y,z in dots:
        point=(s,x,y,z)
        if valid(A,x,y,z):
            result.append([s,x,y,z,0]);continue
        choices=[]
        for r in (3,10,24,52):
            for v in range(z-r,z+r+1):
                for u in range(x-r,x+r+1):
                    if (u-x)**2+(v-z)**2>r*r:continue
                    for t in range(y-min(6,r+1),y+min(6,r+1)+1):
                        if valid(A,u,t,v):
                            cost=(u-x)**2+(v-z)**2+2.5*(t-y)**2
                            if t<67:cost+=1000
                            if A[v,t-LOW,u]!=0:cost+=.7
                            choices.append((cost,u,t,v))
            if choices:break
        if not choices:raise RuntimeError(('无法定位',point))
        _,u,t,v=min(choices)
        result.append([s,u,t,v,round(math.dist((x,y,z),(u,t,v)),2)])
    return result
def save_volume(A,folder):
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    def dump(key):
        check()
        x,z=key
        chunk=A[z*512:z*512+512,:,x*512:x*512+512]
        packed=zlib.compress(chunk.tobytes(order='C'),1)
        out=folder/f'{x}-{z}.deflate'
        out.write_bytes(packed)
        return len(packed)
    with ThreadPoolExecutor(8)as ex:
        return sum(ex.map(dump,[(x,z) for z in range(L//512) for x in range(W//512)]))
def load_region(rx,rz,folder=CACHE/'grid'):
    a=zlib.decompress((Path(folder)/f'{rx}-{rz}.deflate').read_bytes())
    return np.frombuffer(a,dtype='<u2').reshape(512,NY,512)
def region_box(x0,z0,x1,z1,folder=CACHE/'grid'):
    dest=np.zeros((z1-z0,NY,x1-x0),dtype='u2')
    for rz in range(z0//512,(z1-1)//512+1):
        for rx in range(x0//512,(x1-1)//512+1):
            if rx<0 or rz<0 or rx>=W//512 or rz>=L//512:continue
            u,v=rx*512,rz*512
            xa,za=max(x0,u),max(z0,v)
            xb,zb=min(x1,u+512),min(z1,v+512)
            dest[za-z0:zb-z0,:,xa-x0:xb-x0]=load_region(rx,rz,folder)[za-v:zb-v,:,xa-u:xb-u]
    return dest
def bow_channel135(A,ox=0,oz=0):
    """西如意门南、弓河西口。双岸在墙心正对，拟低石涵，不动西面另一路断。"""
    def get(x,y,z):return int(A[z-oz,y-LOW,x-ox])
    def put(x,y,z,i):A[z-oz,y-LOW,x-ox]=i
    brick,bed,beam,earth,plinth,wall,ridge=map(sid,('stone_bricks','andesite',
        'polished_andesite','dirt','cobblestone','white_terracotta','deepslate_tiles'))
    # 一次校完再写，避免其他批次改变岸线时按旧坐标掏空。
    for z in range(2533,2539):
        if (get(1099,65,z)!=WATER or get(1109,65,z)!=WATER or
            get(1099,66,z)!=AIR or get(1109,66,z)!=AIR or
            get(1099,64,z)in (AIR,WATER)or get(1109,64,z)in (AIR,WATER)):
            raise ValueError(('弓河西口水位或河床变动',z))
        if [get(1105,y,z)for y in range(68,75)]!=[plinth]*3+[wall]*3+[ridge]:
            raise ValueError(('西如意门南旧墙有异',z))
        for x in range(1100,1109):
            if any(get(x,y,z)!=(brick if x==1108 else earth)for y in range(63,66)):
                raise ValueError(('弓河西口地下已改',x,z))
            if x==1100:
                if get(x,67,z)!=AIR or get(x,66,z)in (AIR,WATER):
                    raise ValueError(('西岸浅肩已改',z))
            elif get(x,66,z)!=(brick if x==1108 else earth)or get(x,67,z)in (AIR,WATER):
                raise ValueError(('弓河西岸旧台已改',x,z))
    for z in range(2533,2539):
        jamb=z in (2533,2538)
        for x in range(1100,1109):
            if jamb:put(x,63,z,brick)
            put(x,64,z,brick if jamb else bed)
            put(x,65,z,brick if jamb else WATER)
            put(x,66,z,brick if jamb else AIR)
            # 两侧干肩原高，西端一列外露石梁顺接岸面。东岸旧砖沿留作出水口上楣。
            if x<1108:put(x,67,z,beam if x in (1100,1105)else (bed if x in (1101,1106,1107)else brick))
    return {'口心':(1105,2535.5),'并排通水':4,'新水格':36}

def pond_steps(A,ox=0,oz=0):
    # 映水兰香南池的低两级踏步在地层以下。只有这里可沿实岸收土，水侧不动。
    i=slice(1294-ox,1297-ox)
    j=slice(1180-oz,1183-oz)
    stair=sid('andesite_stairs[facing=north]')
    assert np.all(A[1177-oz,68-LOW,i]==stair) and np.all(A[1179-oz,67-LOW,i]==stair)
    A[1178-oz:1181-oz,68-LOW,i]=0
    A[j,67-LOW,i]=0
    A[j,66-LOW,i]=sid('andesite')
def dry_reed(A,ox=0,oz=0):
    # 濂溪乐处改岸后，这一丛甘蔗距最近的水面已隔了土坡。移去整株，岸坡和铺面照旧。
    y=65-LOW
    x,z=1071-ox,849-oz
    if NAME[A[z,y+1,x]]!='sugar_cane':return 0
    if any(A[z+j,y,x+i]==WATER for i,j in [(0,1),(0,-1),(1,0),(-1,0)]):return 0
    assert all(NAME[id_]=='sugar_cane' for id_ in A[z,y+1:y+4,x])
    assert A[z,y+4,x]==AIR
    A[z,y+1:y+4,x]=AIR
    return 3
def wenyuan_east136(A,ox=0,oz=0):
    """文源阁东墙内。只收底图粗线经院地与台脚叠压后余下的三片孤水。"""
    # 各段为首末 Z、最小最大 X。显式保留门前两格的独立边界。
    spans=((773,773,1520,1521),(774,774,1519,1521),(775,785,1518,1521),
           (786,786,1518,1519),(791,792,1517,1517),(800,800,1517,1517),
           (801,805,1516,1517),(806,806,1516,1519),(807,810,1516,1521),
           (811,812,1515,1521),(813,813,1518,1521),(814,814,1520,1521),
           (815,815,1521,1521))
    pts={(x,z)for a,b,l,r in spans for z in range(a,b+1)for x in range(l,r+1)}
    def get(x,y,z):return int(A[z-oz,y-LOW,x-ox])
    dirt,grass=sid('dirt'),sid('grass_block')
    soils={dirt,sid('stone'),sid('clay'),sid('sand'),sid('gravel')}
    # 先验孤立、水深、原床与上空。若别批扩了池岸、改成沟口或安放构件，整段停写。
    for x,z in sorted(pts):
        if (get(x,64,z)not in soils or get(x,65,z)!=WATER
            or any(get(x,y,z)!=AIR for y in range(66,71))):
            raise ValueError(('文源阁东岸旧格有异',x,z))
        for i,j in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if (i,j)not in pts and (get(i,65,j)in (WATER,AIR)or get(i,66,j)in (WATER,AIR)):
                raise ValueError(('文源阁东岸水界有异',i,j))
    for x,z in pts:
        A[z-oz,65-LOW:67-LOW,x-ox]=dirt
        A[z-oz,67-LOW,x-ox]=grass
    return len(pts)

def lotus_bank(A,ox=0,oz=0):
    # 濂溪乐处临水踏石。两踏之间和以下的自然坡在全园生成时会复埋下一级。只清理三格宽的夹土。
    s=slice(983-ox,986-ox)
    stair=sid('andesite_stairs[facing=north]')
    assert np.all(A[849-oz,68-LOW,s]==stair)and np.all(A[853-oz,67-LOW,s]==stair)
    assert np.all(A[857-oz,65-LOW,s]==WATER)
    edge=A[849-oz:858-oz,:,s]
    old=edge==WATER
    assert np.all(np.isin(A[850-oz:857-oz,68-LOW,s],[sid('air'),sid('grass_block'),sid('andesite')]))
    assert np.all(np.isin(A[854-oz:857-oz,67-LOW,s],[sid('air'),sid('dirt')]))
    A[850-oz:857-oz,68-LOW,s]=0
    A[850-oz:853-oz,67-LOW,s]=sid('grass_block')
    A[854-oz:857-oz,67-LOW,s]=0
    A[854-oz:856-oz,66-LOW,s]=sid('andesite')
    assert np.array_equal(edge==WATER,old)
def build(zones,folder=CACHE/'grid',plants=True):
    st=time.monotonic()
    def status(*args):print('%6.1fs'%(time.monotonic()-st),*args,flush=True);check()
    folder.mkdir(exist_ok=True,parents=True)
    g,m=terrain(zones)
    status('地形完成')
    preview(g,m,CACHE/'survey.png')
    A=bed(g)
    status('地基完成')
    count=farms(A,g)
    trees=small=0
    if plants:
        trees=place_trees(A,g)
        status('树木',trees)
        small=details(A,g)
        status('花草',small)
    reports=overlap(A,zones)
    jsonout(folder/'overlap.json',reports)
    status('分区相交',[(r['early'],r['last'],r['higher'])for r in reports])
    foundations(A,g,zones)
    if 'enclosure' in zones:
        import partition66
        status('四宜书屋西垣',partition66.walls(A,g,LOW))
    if 'lake' in zones:
        for sx in (1574,1602):
            if A[1520,65-LOW,sx]==WATER:
                assert np.all(A[1520,66-LOW:68-LOW,sx]==AIR)
    if 'enclosure' in zones and 'qichun' in zones:
        for center in (3808,3880):
            for i in range(-2,3):
                assert np.all(A[3302:3307,69-LOW:76-abs(i)-LOW,center+i]==AIR)
                assert np.all(A[3302:3307,68-LOW,center+i]!=AIR)
            assert np.all(A[3303:3306,76-LOW,center-2:center+3]!=AIR)
    if 'west' in zones:
        pond_steps(A)
        lotus_bank(A)
        if plants:status('离水甘蔗',dry_reed(A))
        status('文源阁东墙内收孤水',wenyuan_east136(A))
    status('基础完成')
    if 'raw' not in sys.argv:
        stats=recalc(A,zones)
        status('连接',stats)
    else:stats={}
    if 'palace' in zones:
        status('弓河西端墙下石涵',bow_channel135(A))
    # 村墙下的白石券沿现有岸线落位，先验旧岸及中流净空。保留地下原土层。
    watergate_labels=[]
    if 'enclosure' in zones:
        from village_gate import apply as apply_village_gate
        watergate_labels=apply_village_gate(A)
        status('村墙水关',watergate_labels)
        # 588文件101船坞、水面和西岸墙直接由围墙分区生成。取消旧的斜券后补。
    if 'enclosure' in zones and 'qichun' in zones:
        # 接岸与外路在合成后施工，记下实铺格供落点与验收复查。
        late60=[]
        import bend144
        status('正觉寺外横石路西南弯',bend144.apply(A,LOW,book=late60))
    if 'north' in zones and 'fuhai' in zones:
        from groundscape import tread
        status('接岸半级石踏',tread(A,LOW))
    if 'enclosure' in zones and 'qichun' in zones:
        import east143
        status('正觉寺门外横石路东段及两桥',east143.apply(A,LOW,book=late60))
        from hanhui_passage133 import apply as apply_hanhui_passage
        status('含晖园夹墙两水口',apply_hanhui_passage(A,LOW))
        import jue142
        status('正觉寺门外西偏沟桥与横石路',jue142.apply(A,LOW,book=late60))
    if 'enclosure' in zones and 'europe' in zones:
        import northcanal59
        canal_blocks={}
        status('西洋楼进水口、北渠、夹道',northcanal59.apply(A,LOW,canal_blocks))
        jsonout(CACHE/'canal59-real.json',[[x0,y0,z0,int(i)]for (x0,y0,z0),i in sorted(canal_blocks.items())])
    if 'enclosure' in zones and 'qichun' in zones:
        from enclosure import songfeng134
        status('松风萝月夹岸接山',songfeng134(A,LOW))
        import woyun141
        status('卧云轩西堤',woyun141.apply(A,LOW,book=late60))
        jsonout(CACHE/'southeast60-real.json',late60)
    if 'enclosure' in zones and 'europe' in zones:
        import alleys59
        status('夹道石踏',alleys59.under(A,LOW))
        import rim59
        status('西垣北垣至两园夹道',rim59.apply(A,LOW))
    if set(ZONES).issubset(zones) and 'enclosure'in zones:
        from enclosure import south139
        status('东楼门北折至秀清村门西扇',south139(A,LOW))
        import supports59
        status('墙脚柱脚与桥头干缝',supports59.apply(A,LOW))
        status('灯座上接檩条与吊梁',supports59.roof(A,LOW))
        import ming140
        status('五空闸西口南岸墙头',ming140.apply(A,LOW))
        import habitat60
        status('檐下、岸脚及墙角接路',habitat60.footings(A,LOW))
        if plants:
            status('夹道已核两格低枝',habitat60.prune(A,LOW))
        # 南垣园外、水关及五孔闸西夹道同在总图定位。每组都要在整地和植被之后核接。
        bank61=[]
        import south145
        status('河神庙南垣外横石路',south145.apply(A,LOW))
        import bend146
        status('扇面湖夹堤南折石路',bend146.apply(A,LOW))
        import north147
        status('翰林园西石板道和过水口',north147.apply(A,LOW,book=bank61))
        import gate148
        status('翰林园西门和门内过水',gate148.apply(A,LOW,book=bank61))
        import south149
        status('翰林园西墙南折与两水间短跨',south149.apply(A,LOW,book=bank61))
        import south150
        status('翰林园东墙门和窄水',south150.apply(A,LOW,book=bank61))
        import passage151
        status('正觉寺外两道横跨',passage151.apply(A,LOW,book=bank61))
        import south152
        status('宫门外西南纵沟与界口',south152.apply(A,LOW,book=bank61))
        import europe143
        status('东墙外北汊、南汊桥',europe143.apply(A,LOW))
        import fork61
        status('东渠南北汊和夹岸坡路',fork61.apply(A,LOW))
        import drains144
        status('方河北岸水头',drains144.apply(A,LOW))
        import culvert145
        status('远瀛观后北渠',culvert145.apply(A,LOW))
        import song144
        status('松风萝月西北夹岸横屋南水坞',song144.apply(A,LOW))
        import yunliao145
        status('运料门北座',yunliao145.apply(A,LOW))
        import xinan146
        status('西南门接路',xinan146.apply(A,LOW))
        import chunhe146
        status('春和镇南岗',chunhe146.apply(A,LOW,book=bank61))
        import gong147
        status('弓河东面墙脚',gong147.apply(A,LOW))
        import wu148
        status('山高水长北船坞',wu148.apply(A,LOW))
        import zao148
        status('藻园船坞',zao148.apply(A,LOW,book=bank61))
        import ma149
        status('藻园御马圈',ma149.apply(A,LOW))
        import minglink61
        status('五孔闸与万花阵西夹道',minglink61.apply(A,LOW))
        import foot61
        status('西角楼、蕊珠宫、大东门和横沟接路',foot61.apply(A,LOW))
        # 思永斋门外地形重算，恢复接原石阶的坡肩。兰亭桥头按未遮盖时的土径接回。
        def slope61():
            n=0
            for x,y,z,base,old in json.loads((Path(__file__).parent/'data/relief60/slope61.json').read_bytes()):
                assert int(A[z,y-LOW,x])==base,(x,y,z,base,int(A[z,y-LOW,x]))
                A[z,y-LOW,x]=old
                n+=1
            return n
        status('西弧墙坡肩及兰亭桥头',slope61())
        import hull61
        status('舟帮和桨片含水',hull61.apply(A,LOW))
        import song153
        status('松风萝月横屋通行复核',song153.audit(A,LOW)[0])
        jsonout(CACHE/'edge61-real.json',bank61)
        # 四宜书屋夹墙、绿油门、外河岸脚和侧路在前期水岸与坡脚处理后校合。
        bank62=[]
        fresh62=[]
        bank66=[]
        def lay62(cases,lay):
            # 只记录本次实有变化，登记时再从完工网格中剔除被覆盖的点。
            panes=[(zone,label,max(0,x-15),max(0,z-15),A[max(0,z-15):z+16,60-LOW:(101 if label in ('大虹桥西外河与便跨西堍','扇面湖东南外河南弯','挂甲屯东外河南段','扇面湖西片东南口','扇面湖东片南支与两水交汇','翰林园西南斜水过横路','翰林园北水带','翰林园西北水湾','翰林园两水间西北窄口','翰林园中部横水','翰林园东岸南北水口','翰林园南湖与南岸夹地','翰林园西南上跨','翰林园西南下跨','扇面湖东股入翰林园水口','澄怀园北墙内横冈', '北二所东面双丘', '澄怀园近光楼南临湖冈', '澄怀园中所西北小冈', '澄怀园中所东南斜冈', '澄怀园湖西南临水冈', '澄怀园东所东北小冈', '澄怀园东峰临湖曲冈', '澄怀园南湖东小洲', '澄怀园南湖夹地长冈', '澄怀园东南墙外长冈', '澄怀园北墙西折角口', '澄怀园北墙', '澄怀园东北折墙', '扇面湖堤路东头越冈', '澄怀园东南冈下路', '澄怀园北二所', '藤花书屋', '澄怀园北一所', '近光楼', '近光楼五间游廊', '澄怀园东北头所', '澄怀园东北二所', '澄怀园东北三所', '澄怀园前所实录馆', '澄怀园后所', '澄怀园看守房', '澄怀园看守南院', '澄怀园中一所', '澄怀园中二所', '食笋斋', '借春阴馆', '澄怀园三间老屋', '澄怀园东所', '澄怀园云坞', '乐泉西舫', '澄怀园西南一所', '澄怀园西南二所车轿房', '藤花书屋前藤架', '食笋斋竹径与隔墙', '借春阴馆檐角海棠', '澄怀园东北院井', '澄怀园中所院井', '澄怀园三株杨', '澄怀园见山台与药坡', '澄怀园洗砚池畔盘石', '东峰下乐泉与乐池', '乐池西岸栏口', '澄怀园北部横巷', '澄怀园两湖间步径', '澄怀园临南湖门外石沿') else 88)-LOW,max(0,x-15):x+16])for zone,label,x,z in cases]
            old=[view.copy() for _,_,_,_,view in panes]
            result=lay()
            for (zone,label,x0,z0,view),pre in zip(panes,old):
                dz,dy,dx=np.where(view!=pre)
                assert dx.size,label
                after=np.column_stack((dx+x0,dy+60,dz+z0,pre[dz,dy,dx],view[dz,dy,dx])).tolist()
                fresh62.append([zone,label,after])
            return result
        import zao150
        status('藻园西沟东坡',lay62([('enclosure', '藻园门外西沟东岸两段土岗', 94, 2598)],lambda:zao150.apply(A,LOW,book=bank62)))
        import tycourt165
        status('天宇空明池南小院及东冈横墙',lay62([('north', '天宇空明池南院东冈横墙', 3052, 418)],lambda:tycourt165.apply(A,LOW)))
        import xiu155
        status('绿油门与茜园门墙口',lay62([('enclosure', '绿油门南折角墙口', 3395, 2048), ('enclosure', '茜园门院西墙口', 3888, 2054)],lambda:xiu155.apply(A,LOW)))
        import court152
        status('正大光明西跨院南岸',lay62([('palace', '西跨院西南溪坡散石', 1104, 2450)],lambda:court152.apply(A,LOW)))
        import west151
        status('西北门桥南水头',lay62([('enclosure', '西北门桥南西岸两处水头', 5, 650), ('enclosure', '西垣外河中段西岸短水头', 5, 1625)],lambda:west151.apply(A,LOW,book=bank62)))
        import xifei156
        status('夕霏榭侧路退边',xifei156.apply(A,LOW))
        import zibi164
        status('紫碧南溪横墙、贴屋与短跨',lay62([('enclosure', '紫碧南溪横墙东折段', 684, 392)],lambda:zibi164.apply(A,LOW)))
        import lion152
        status('狮子林两关石岸',lay62([('changchun', '狮子林南水关外东弯石岸', 4899, 883)],lambda:lion152.apply(A,LOW,book=bank62)))
        import siyi157
        status('四宜书屋东北墙间旧铺',siyi157.apply(A,LOW))
        import qu153
        status('远瀛观北折渠石肩',qu153.apply(A,LOW,book=bank62))
        import passage158
        status('西栅外折桥与秀清村门南',passage158.apply(A,LOW))
        from zones.north import finish_west_rail166
        status('方楼西岸瓶栏与溪山西山面',lay62([('north', '溪山西山面短台', 1819, 391)],lambda:finish_west_rail166(A,LOW)))
        import zao154
        status('藻园进水闸东坡',zao154.apply(A,LOW,book=bank62))
        import passage159
        status('如园南垣外盖口接路',passage159.apply(A,LOW))
        import wenjin168
        status('问津西口岸脚和后冈东肩',wenjin168.apply(A,LOW,book=bank62))
        import zao155
        status('藻园东池南湾短汊',lay62([('enclosure', '藻园东池南湾西南短汊', 224, 2430)],lambda:zao155.apply(A,LOW,book=bank62)))
        import passage160
        status('绿油门东口山径',passage160.apply(A,LOW))
        from zones.qichun import qingxia_bank156
        status('清夏斋池南山脚',qingxia_bank156(A,LOW))
        import wan156
        status('万方安和北夹堤与西小桥',lay62([('lake', '万方安和北堤西小桥', 708, 1513), ('lake', '万方安和北夹堤叠石', 736, 1511)],lambda:wan156.apply(A,LOW,book=bank62)))
        import field167
        status('北田横河两方屋干岸收坡',field167.apply(A,LOW,book=bank62))
        import passage161
        status('长春园宫门南三桥',passage161.apply(A,LOW))
        from zones.qichun import chengxin_foot155
        status('澄心堂西北山脚',chengxin_foot155(A,LOW))
        import bed157
        status('上下天光水下遗桩与码头',bed157.apply(A,LOW,book=bank62))
        import passage162
        status('西南门东横沟路下水口',lay62([('palace', '南垣外横沟东端路下水口', 1079, 2535)],lambda:passage162.apply(A,LOW)))
        import zibi162
        status('紫碧山房西北响水',lay62([('north', '西池西北响水', 119, 214), ('north', '西北山方亭', 125, 201)],lambda:zibi162.apply(A,LOW)))
        from zones.qichun import rain_foot154
        status('喜雨山房东坳与南汊石脚',rain_foot154(A,LOW))
        jsonout(CACHE/'edge62-real.json',bank62)
        # 由实际步行断点反查的三处一级落差，仅在原草土上砌十处半踏。
        def shore62():
            steps=json.loads((Path(__file__).parent/'data/relief60/shore62.json').read_bytes())['steps']
            assert len(steps)==len({(x,z)for x,_,z,*_ in steps})==10
            for x,y,z,pre,base,top in steps:
                assert int(A[z,y-1-LOW,x])==pre and not A[z,y-LOW,x],(x,y,z,pre,int(A[z,y-1-LOW,x]),int(A[z,y-LOW,x]))
                A[z,y-1-LOW,x]=base
                A[z,y-LOW,x]=top
            return len(steps)
        status('流香渚、碧桐书院和横沟踏石',shore62())
        from zones.qichun import hande_returns149
        status('含德园水门两侧券脸',hande_returns149(A,LOW))
        # 东溪折廊西南石脚。坡脚石已代替草土，不留原处失根的草蕨。
        def east_bank_plants62():
            for x,y,z,base,what in [(3284, 67, 1906, 'mossy_cobblestone', 'grass'), (3278, 68, 1911, 'andesite', 'grass'), (3279, 68, 1913, 'andesite', 'fern')]:
                p=A[z,:,x]
                assert NAME[p[y-1-LOW]]==base and NAME[p[y-LOW]]==what,(x,y,z,NAME[p[y-1-LOW]],NAME[p[y-LOW]])
                p[y-LOW]=0
            return 3
        status('东溪石岸失根草蕨',east_bank_plants62())
        # 水工、山石及短路按同一试装底图分处复核，保留实际变化的位置。
        bank63=[]
        import fishwall170
        status('大北墙东段与墙南两值房',lay62([('enclosure','大北墙东段',2012,424)],lambda:fishwall170.apply(A,LOW,book=bank63)))
        import fanghe161
        status('方河南墙外曲折石带',lay62([('europe', '方河南墙外曲折石带', 4954, 749)],lambda:fanghe161.apply(A,LOW,book=bank63)))
        import street160
        status('西南门外横街南折院与狭巷',lay62([('palace', '西南门外横街南折院与狭巷', 750, 2904)],lambda:street160.apply(A,LOW)))
        import outlet159
        status('东墙外合流汊口',lay62([('enclosure', '东墙两汊桥外合流水道', 5408, 757)],lambda:outlet159.apply(A,LOW,book=bank63)))
        import passage164
        status('长春园西南墙外孤铺复草',passage164.apply(A,LOW))
        import bank171
        status('北远山村东南水关内缘与东冈横墙',lay62([('enclosure','水关东冈横墙',2332,429)],lambda:bank171.apply(A,LOW,book=bank63)))
        import ruyibase160
        status('如意桥地丁与装板石',ruyibase160.apply(A,LOW,book=bank63))
        import xie163
        status('谐奇趣东角楼临岗石',xie163.apply(A,LOW,book=bank63))
        import yuan162
        status('元光门与角门',yuan162.apply(A,LOW))
        import outer172
        status('舍卫城北濠两列排房与东长房附间',lay62([('west','舍卫城东长房附间',1933,743)],lambda:outer172.apply(A,LOW,book=bank63)))
        import southbank161
        status('成府村纵沟南段',southbank161.apply(A,LOW,book=bank63))
        import passage166
        status('蒨园门东房与墙路',passage166.apply(A,LOW))
        import passage167
        status('宫门东南横河三处短跨',lay62([('qichun', '宫门外东横河西跨', 4065, 3538), ('qichun', '宫门外东横河三孔闸', 4205, 3535), ('qichun', '宫门外东横河东跨', 4335, 3536)],lambda:passage167.apply(A,LOW,book=bank63)))
        import shui163
        status('水闸门邻近小构',shui163.apply(A,LOW))
        import bend164
        status('北门外渠弯内岸',bend164.apply(A,LOW,book=bank63))
        import bend174
        status('南溪横墙过书院东角至岗肩',lay62([('enclosure','书院北界东续墙及墙根短座',747,399)],lambda:bend174.apply(A,LOW,book=bank63)))
        import erkou162
        status('敷春堂东二孔闸翼石',erkou162.apply(A,LOW,book=bank63))
        import passage168
        status('太平村窄水北段横跨',lay62([('enclosure', '太平村窄水北段横跨', 2772, 2189)],lambda:passage168.apply(A,LOW,book=bank63)))
        import jueshui163
        status('正觉寺东南水关踏石',jueshui163.apply(A,LOW,book=bank63))
        import west165
        status('西蓄水楼南弯与冈脚',west165.apply(A,LOW,book=bank63))
        import passage169
        status('长春园大宫门前栅与月台',passage169.apply(A,LOW,book=bank63))
        import zaowan165
        status('藻园南湾临水院落',zaowan165.apply(A,LOW))
        import fan166
        status('东墙两汊桥及外侧接岸',fan166.apply(A,LOW,book=bank63))
        import yard173
        status('隔溪倒座外两贴墙小间及东院南界',lay62([('north','南岸后巷两处贴墙小间',2091,421)],lambda:yard173.apply(A,LOW,book=bank63)))
        import gou165
        status('西转角房墙外折沟与短支',gou165.apply(A,LOW,book=bank63))
        import outer166
        status('东夹道外北院与短沟岸',outer166.apply(A,LOW))
        import court167
        status('宫前西横沟南曲尺院',court167.apply(A,LOW))
        import bank166
        status('七孔闸东窄跨与低石',bank166.apply(A,LOW,book=bank63))
        import dock169
        status('平湖秋月吊桥翼栏与两岸浅沿',dock169.apply(A,LOW,book=bank63))
        import westspan63
        western={}
        status('西垣压水与库房旁石路',lay62([('enclosure','五空闸西垣过水处',3364,851)],lambda:westspan63.apply(A,LOW,book=western)))
        jsonout(CACHE/'westspan63-real.json',western)
        import sill63
        mended={}
        status('夹道门脚及灰土路',sill63.apply(A,LOW,book=mended))
        jsonout(CACHE/'sill63-real.json',mended)
        import eastfoot63
        status('东栅折墙内接岸土路',eastfoot63.apply(A,LOW))
        import sluices63
        status('绮春园东墙五孔闸外岸石踏',sluices63.apply(A,LOW))
        import tata63
        courts63={}
        status('横河短跨与他他房',lay62([('qichun', '绮春园西南横河窄跨', 3734, 3538), ('qichun', '成府村西北折界内房排', 3748, 3618), ('qichun', '他他房东列首院', 3837, 3569), ('qichun', '他他房东列五间院', 3838, 3613), ('qichun', '他他房东列第三院', 3838, 3649), ('qichun', '他他房东列第四院', 3838, 3673), ('qichun', '他他房东列南修缮院', 3838, 3698), ('qichun', '他他房东列末院', 3838, 3732), ('qichun', '他他房西偏修缮院', 3801, 3614), ('qichun', '他他房西片北院', 3749, 3663), ('qichun', '他他房西片东北院', 3795, 3663), ('qichun', '他他房七间院', 3750, 3695), ('qichun', '他他房西片东南院', 3795, 3696), ('qichun', '宫门外房院夹巷', 3783, 3626)],lambda:tata63.apply(A,LOW,book=courts63)))
        jsonout(CACHE/'courts63.json',courts63)
        import islet175
        status('祠南小洲东南短屋两翼岸脚',islet175.apply(A,LOW,book=bank63))
        import soffit63
        wood63=[]
        status('澄素楼西北方亭攒尖内作与横河南岸余叶',soffit63.apply(A,LOW,book=wood63))
        jsonout(CACHE/'soffit63-real.json',wood63)
        import yards176
        status('双鹤斋西院浅披与内门、东院折墙台脚',yards176.apply(A,LOW,book=bank63))
        bank64=[]
        import rui167
        status('蕊珠宫北一空翼脚与夹道岸肩',rui167.apply(A,LOW,book=bank64))
        import west168
        status('西跨院北屋后檐及坡脚',west168.apply(A,LOW))
        import westledge185
        status('西跨院两耳脊下与后檐台角',westledge185.apply(A,LOW))
        from zones.changchun import finish_liuxiang_landing168
        status('流香渚南内池短桥北堍',finish_liuxiang_landing168(A,LOW))
        import jixiang169
        status('吉祥所东背墙与长库台角',jixiang169.apply(A,LOW))
        import canopy178
        status('田字房西南井花枝离檐分杈',canopy178.apply(A,LOW,book=bank64))
        import qu168
        status('远瀛观后低盖南肩',qu168.apply(A,LOW,book=bank64))
        import passage173
        status('绿油门西北横门接路',passage173.apply(A,LOW))
        import eastframe170
        status('东夹道外北院东墙内短框',eastframe170.apply(A,LOW))
        from zones.fuhai import east_creek_north_171
        status('东溪石山北带收脚',east_creek_north_171(A,LOW))
        from zones.qichun import hande_sills159
        status('含德园门阶与两处临水墙脚',hande_sills159(A,LOW))
        import han169
        status('含晖园南汊石肩与合水',han169.apply(A,LOW,book=bank64))
        import ditch171
        status('万花阵西沟墙门及临岸树石',lay62([('europe', '万花阵西沟墙内树石', 3426, 446)],lambda:ditch171.apply(A,LOW,book=bank64)))
        from zones.north import field_mouth172
        status('南桥外田塍与田东沟南口',lay62([('north', '田东沟南口横渡', 1246, 580)],lambda:field_mouth172(A,LOW,book=bank64)))
        import fuyuan171
        status('福园西排院东折短墙及护脚',fuyuan171.apply(A,LOW))
        import passage175
        status('西南门斜路东沟端板与横街南折',passage175.apply(A,LOW))
        from zones.fuhai import bridge_spur_172
        status('东桥外山嘴露石',bridge_spur_172(A,LOW))
        import return172
        status('万花阵东回墙与沟口',return172.apply(A,LOW,book=bank64))
        import inlet170
        status('藻园外高水闸与两路来水',lay62([('enclosure', '高水闸西来水短口', 61, 3662), ('enclosure', '高水闸东南来水短口', 634, 3814)],lambda:inlet170.apply(A,LOW,book=bank64)))
        from zones.changchun import ru_crossing171
        status('如园横屋西踏、夹道与西沟桥脚',ru_crossing171(A,LOW))
        from zones.qichun import cx_watch160
        status('澄心堂东木桥外值房',lay62([('qichun', '澄心堂东木桥外值房', 3025, 3361)],lambda:cx_watch160(A,LOW)))
        import wing172
        status('顺山房外梢与东罩门内两间',wing172.apply(A,LOW))
        from zones.west import yunxiang173
        status('知过堂前廊与两岸山亭',lay62([('west', '云香清胜后山六方亭', 985, 705), ('west', '濂溪北汊山坳方亭', 1146, 681)],lambda:yunxiang173(A,LOW,book=bank64)))
        import moonbank173
        status('三潭南折廊与三塔南鞍口',lay62([('north', '三潭印月三塔南岗鞍口', 2930, 559)],lambda:moonbank173.apply(A,LOW)))
        from zones.qichun import west_court161
        status('西园山脚两格附屋与夹道',lay62([('qichun', '寝宫西园山脚值房', 3703, 2986), ('qichun', '寝宫西园山边小屋', 3699, 3011)],lambda:west_court161(A,LOW)))
        import passage176
        status('正觉寺门外丁字口收边与临岸地表',passage176.apply(A,LOW))
        import westpool171
        status('春泽斋西池西收岸',westpool171.apply(A,LOW,book=bank64))
        import bend173
        status('藻园进水闸外西岸弯脚',bend173.apply(A,LOW,book=bank64))
        import passage178
        status('两峰插云台西粉墙脚短折栏',passage178.apply(A,LOW))
        import ledge179
        status('丰乐轩南亭窗台与长洲西岸',ledge179.apply(A,LOW,book=bank64))
        import throne175
        status('正大光明殿柱肩、座屏和案肩',throne175.apply(A,LOW))
        import xi174
        status('西爽村南墙水口及横河低滩',xi174.apply(A,LOW,book=bank64))
        import passage179
        status('西渠角内横房东端附间',passage179.apply(A,LOW))
        from zones.qichun import south_crossings180
        status('大虹桥以西两处便跨及南岸界脚',lay62(
            [('qichun','南垣外横沟西便跨',2160,z) for z in (3779,3810,3841)]+
            [('qichun','南垣外横沟东便跨',2284,z) for z in (3779,3810,3841)]+
            [('qichun','西渠南垣外横沟桥',x,3871) for x in (*range(2043,2416,31),2483,2514,2545)]+
            [('qichun','西渠南垣外横沟桥',x,3902) for x in (2028,2384,2468)],lambda:south_crossings180(A,LOW)))
        import hanlin173
        status('翰林园西墙短折、夹岗与过岸散踏',lay62([('qichun', '翰林园西墙内临水两岗', 2006, 3460)],lambda:hanlin173.apply(A,LOW)))
        import chunhe172
        status('春和镇西汊对房西南岗脚',lay62([('enclosure', '春和镇西汊对房西南岗脚', 2078, 2103)],lambda:chunhe172.apply(A,LOW,book=bank64)))
        import ridge180
        status('春和镇南岗东坡、九间房东墙压脚',ridge180.apply(A,LOW,book=bank64))
        import songshore174
        status('松风萝月西山及小台岸石',songshore174.apply(A,LOW))
        from zones.qichun import cui_return162
        status('翠合轩错位与东宫门折廊',lay62([('qichun', '翠合轩', 3882, 2876), ('qichun', '寝宫东宫门', 3876, 2907), ('qichun', '凌虚阁西北套殿', 3851, 2884)],lambda:cui_return162(A,LOW)))
        import passage177
        status('绮春园大宫门两栅北端接墙脚',passage177.apply(A,LOW))
        import cuilian172
        status('翠潋水关石额及两侧石脚',cuilian172.apply(A,LOW,book=bank64))
        import eastfold174
        status('福园东排末山与横房短折',eastfold174.apply(A,LOW))
        import turn175
        status('远瀛观外垣两北角',lay62([('europe', '远瀛观外垣西北转角', 4048, 472), ('europe', '远瀛观外垣东北转角', 4344, 476)],lambda:turn175.apply(A,LOW,book=bank64)))
        from zones.qichun import jianbi_sills163
        status('鉴碧亭两埠肩岸石',lay62([('qichun', '鉴碧亭方岛驳岸', 3568, 3071), ('qichun', '鉴碧亭方岛驳岸', 3568, 3145)],lambda:jianbi_sills163(A,LOW)))
        import ting64
        status('寄情咸畅亭东接前池',lay62([('qichun','清夏斋前池西南细水口',2559,2644)],lambda:ting64.apply(A,LOW)))
        import field177
        status('北田横渡东北坡脚及方屋两冈',field177.apply(A,LOW,book=bank64))
        bank65=[]
        import westreturn176
        status('西夹道东院后檐与台边半踏',westreturn176.apply(A,LOW))
        import westhood187
        status('西夹道两院北沿三间与内转角前廊',westhood187.apply(A,LOW))
        from zones.qichun import yunyi_spur165
        status('云漪馆亭坡与内枋',lay62([('qichun', '云漪馆西南方亭', 2844, 2905), ('qichun', '云漪馆西南方亭', 2844, 2936)],lambda:yunyi_spur165(A,LOW)))
        import pool175
        status('藻园北池折岸与书屋北踏',pool175.apply(A,LOW,book=bank65))
        import passage180
        status('宫前西路南围分院及临街折界',lay62([('palace', '宫前西路南围西小院临街小座', 763, 2849), ('palace', '宫前西路南围中段退墙', 882, 2842), ('palace', '宫前西路南围东段临街横座', 971, 2846)],lambda:passage180.apply(A,LOW)))
        import court191
        status('武圣祠东夹道外墙与南门短座', lay62([('enclosure', '武圣祠东夹道外墙', 2880, 146),
                                             ('enclosure', '武圣祠东夹道外墙', 2880, 177)],
                                            lambda: court191.apply(A, LOW, book=bank65)))
        import courtend177
        status('东夹道外北院单披收头',courtend177.apply(A,LOW))
        import laneeaves186
        status('东夹道西四排与东南三排檐下接木',laneeaves186.apply(A,LOW))
        from zones.west import baopu178
        status('抱朴草堂西南岸亭、后围口与院东出檐',lay62([('west', '抱朴草堂南排西岸小亭', 1768, 1362)],lambda:baopu178(A,LOW,book=bank65)))
        from zones.qichun import west_canal_sill166
        status('西渠旁小殿落脚',lay62([('qichun', '绮春园西渠旁小殿', 2400, 3663)],lambda:west_canal_sill166(A,LOW)))
        from zones.qichun import canal_turn175
        status('西渠附间、两岸与小殿周廊',lay62([('qichun','西渠角内横房东附间',2348,3710),('qichun','绮春园西渠旁小殿',2379,3710),('qichun','绮春园西渠旁小殿',2400,3652),('qichun','绮春园西渠旁小殿',2400,3683)],lambda:canal_turn175(A,LOW)))
        import rill176
        status('西转角房折沟两端低岸',rill176.apply(A,LOW,book=bank65))
        import shoulder185
        status('西南门外横渠短跨和东墙涵两侧干岸',shoulder185.apply(A,LOW,book=bank66))
        import court178
        status('西横沟南折院西端及歧路',court178.apply(A,LOW))
        import eave190
        status('西横沟南曲尺院两口檐下与东臂回脚',eave190.apply(A,LOW))
        from zones.qichun import west_dike_watch167
        status('西堤值房槛窗与坡脚',lay62([('qichun', '别有洞天西堤三间房', 2654, 3070)],lambda:west_dike_watch167(A,LOW)))
        from zones.qichun import dyke_rooms178
        status('西堤北岸五间房与纵房北边门',lay62([('qichun','南湖西堤北岸五间值房',2641,3055),('qichun','西堤三间房北边门',2672,3056)],lambda:dyke_rooms178(A,LOW)))
        import elbow177
        status('东闸外窄跨两堍墙脚',elbow177.apply(A,LOW,book=bank65))
        import bank188
        status('西转角房单墙与挡众木间浅床及南坡',bank188.apply(A,LOW,book=bank66))
        import gables179
        status('东西夹道四门山脚与西南折垣',gables179.apply(A,LOW))
        from zones.qichun import north_arms168
        status('北岸横屋曲丘与五格敞厅',lay62([('qichun', '北岸临湖楼', 3401, 2143), ('qichun', '北岸临湖楼', 3432, 2143), ('qichun', '北岸东段敞厅', 3619, 2124), ('qichun', '北岸东段敞厅', 3650, 2124)],lambda:north_arms168(A,LOW)))
        from zones.qichun import north_gap179
        status('北岸东颈与三间纵屋',lay62([('qichun','北岸东口短跨',3702,2121),('qichun','北岸东口短跨',3730,2169),('qichun','北岸东口短跨',3730,2200),('qichun','北岸东口南岗三间纵屋',3773,2214)],lambda:north_gap179(A,LOW)))
        import lan178
        status('兰亭东汊及亭南石隙',lan178.apply(A,LOW,book=bank65))
        status('兰亭东汊东北方址',lay62([('west','兰亭东汊东北方址',1752,1288)],lambda:lan178.court(A,LOW,book=bank65)))
        import shoal190
        status('祠南洲西小汀南尖与对岸低滩',shoal190.apply(A,LOW,book=bank66))
        import creek190
        status('若帆溪北三间山花、折墙转角和浅洼踏口',creek190.apply(A,LOW,book=bank65))
        import rowfeet180
        status('西罩门外两列值房及檐台收边',rowfeet180.apply(A,LOW))
        from zones.qichun import yinyue_landings169
        status('印月桥端石与上下岸',lay62([('qichun', '印月桥', 3304, 2506), ('qichun', '印月桥', 3304, 2537), ('qichun', '印月桥', 3335, 2506)],lambda:yinyue_landings169(A,LOW)))
        from zones.qichun import outer_lane177
        status('惠济祠南夹门内外短排及石路',lay62([('qichun','惠济祠夹垣西侧墙外横房',2596,3744),('qichun','惠济祠夹垣东侧墙内短房',2633,3719),('qichun','惠济祠夹垣西侧墙外横房',2640,3753)],lambda:outer_lane177(A,LOW)))
        import lions179
        status('狮子林北溪转岸和水门东夹口',lions179.apply(A,LOW,book=bank65))
        from zones.changchun import lion_west_rock185
        status('清閟阁前池西石座',lay62([('changchun', '狮子林西池八角座立石', 4808, 795)],lambda:lion_west_rock185(A,LOW,book=bank66)))
        import pool184
        status('流香渚南内池短桥两堍托石和岸边踏步',pool184.apply(A,LOW,book=bank66))
        from zones.north import finish_anyou_shoulders182
        status('安佑宫西垣外三间屋南北肩坡',finish_anyou_shoulders182(A,LOW))
        import berth189
        status('藻园船坞西岸横阶收两肩',berth189.apply(A,LOW,book=bank66))
        import hande180
        status('含德园西河两口与桥堍干岸',hande180.apply(A,LOW,book=bank65))
        import westarc182
        status('东池西弧外夹地',lay62([('palace', '东池弯路西侧弧墙夹院', 1574, 2907)],lambda:westarc182.apply(A,LOW)))
        from zones.qichun import bend_foot174
        status('北岸折墙与临水小台',lay62([('qichun','松风萝月东山脚两房与折墙',3361,2116),('qichun','松风萝月东山脚两房与折墙',3392,2116),('qichun','北岸折墙西南临水小台',3307,2166)],lambda:bend_foot174(A,LOW)))
        import foldgate191
        status('东池折院南垣两门与西端折脚',foldgate191.apply(A,LOW))
        from zones.qichun import east_edges171
        status('东厅山面与低岸',lay62([('qichun', '北岸东段敞厅', 3636, 2124), ('qichun', '北岸东段敞厅', 3605, 2124)],lambda:east_edges171(A,LOW)))
        import xi189
        status('西峰秀色轩西踏跺与南冈接径',xi189.apply(A,LOW,book=bank66))
        import wen181
        status('眉月轩东池分水冈及问津西洞外石脚',lay62([('north', '眉月轩东池分水冈', 886, 435)],lambda:wen181.apply(A,LOW,book=bank65)))
        import passage195
        status('蕊珠宫西夹地北墙小门',lay62([('north', '蕊珠宫西夹地北墙小门', 3262, 440)],lambda:passage195.apply(A,LOW)))
        import qu182
        status('远瀛观后渠西北石肩及南岸半步',qu182.apply(A,LOW,book=bank65))
        import qu186
        status('远瀛观后渠干岸与方河北斜口',qu186.apply(A,LOW,book=bank66))
        from zones.qichun import qingxia_ends172
        status('清夏斋池南横房与两端散踏',lay62([('qichun', '清夏斋池南夹道横房', 2599, 2675), ('qichun', '清夏斋池南夹道横房', 2568, 2675), ('qichun', '清夏斋池南夹道横房', 2630, 2675)],lambda:qingxia_ends172(A,LOW)))
        import south187
        status('纵沟西界框低沿与土踏',south187.apply(A,LOW,book=bank66,west=True,east=False))
        import lanes183
        status('福园两所侧墙与外排巷交檐',lanes183.apply(A,LOW))
        import ends184
        status('吉祥所夹巷门楣与短房脊下承托',ends184.apply(A,LOW))
        from zones.qichun import opera_stairs173
        status('展诗应律横梯和月台',lay62([('qichun','展诗应律西穿堂',3378,2458),('qichun','北面临湖月台',3420,2418),('qichun','展诗应律',3420,2449),('qichun','看戏殿东三间横屋与折廊',3462,2435),('qichun','戏园东廊桥西五间横屋',3493,2440)],lambda:opera_stairs173(A,LOW)))
        import xi183
        status('春泽斋西池外山脚与旧水头',xi183.apply(A,LOW,book=bank66))
        import passage189
        status('绮春园宫门东南纵沟两跨',lay62([('qichun','宫门外东南纵沟北跨',4028,3470), ('qichun','宫门外东南纵沟南跨',4014,3505)],lambda:passage189.apply(A,LOW)))
        import passage190
        status('绿油门东冈下方形小构与横墙收瓦',lay62([('enclosure','绿油门东冈下方形小构',3411,1818)],lambda:passage190.apply(A,LOW)))
        import passage191
        status('西渠东岸北横屋东侧北短房',lay62([('qichun','西渠东岸北横屋东侧北短房',3094,2079)],lambda:passage191.apply(A,LOW,index=0)))
        status('西渠东岸北横屋东侧南短房',lay62([('qichun','西渠东岸北横屋东侧南短房',3089,2089)],lambda:passage191.apply(A,LOW,index=1)))
        status('西渠东岸北横屋西折短房',lay62([('qichun','西渠东岸北横屋西折短房',3062,2091)],lambda:passage191.apply(A,LOW,index=2)))
        status('成府村界外东支浅尾与两岸绕脚',south187.apply(A,LOW,book=bank66,west=False,east=True))
        import field188
        status('北田两方屋台脚与冈隙半踏',field188.apply(A,LOW,book=bank66))
        jsonout(CACHE/'edge65-real.json',bank65)
        jsonout(CACHE/'edge64-real.json',bank64)
        jsonout(CACHE/'edge63-real.json',bank63)
        from zones.qichun import qingxia_slope176
        status('池南横房夹墙接头及南冈散踏',lay62([('qichun','清夏斋池南夹道横房',2594,2662),('qichun','清夏斋池南夹道横房',2563,2662),('qichun','清夏斋池南夹道横房',2625,2662)],lambda:qingxia_slope176(A,LOW)))
        # 横河南岸房院外的夯土小路。铺土后清去原地的草。
        def south_bank_plants63():
            for x,y,z,base,what in [(3791, 68, 3553, 'packed_mud', 'grass')]:
                p=A[z,:,x]
                assert NAME[p[y-1-LOW]]==base and NAME[p[y-LOW]]==what,(x,y,z,NAME[p[y-1-LOW]],NAME[p[y-LOW]])
                p[y-LOW]=0
            return 1
        status('横河南岸夯土路余草',south_bank_plants63())
        import headland64
        wu64={}
        status('武陵东湾石径与岭背',headland64.apply(A,LOW,book=wu64))
        status('桃花洞东口青石与花神庙前舟路',headland64.passage(A,LOW,book=wu64))
        import pavilion64
        status('濂溪北汊方亭檐木与攒尖内圈',pavilion64.lay(A,LOW))
        assert pavilion64.inspect(A,LOW)==[(240,73,84)]
        import foothold64
        wu64['踏石']=foothold64.run(A,LOW)
        assert len(wu64['踏石'])==22
        jsonout(CACHE/'wu64.json',wu64)
        # 冈岸换石后，把祠南小洲一株草移上相邻草地。含德园外石脚隔断原有一株芦苇的根部水源。
        def bank_grass64():
            from blockstates import sid
            for x,y,z,base,before,after in [(2922, 67, 351, 'tuff', 'grass', 'air'), (2923, 67, 351, 'grass_block', 'air', 'grass'), (3131, 66, 2503, 'coarse_dirt', 'sugar_cane', 'air')]:
                p=A[z,:,x]
                assert NAME[p[y-1-LOW]]==base and NAME[p[y-LOW]]==before,(x,y,z)
                p[y-LOW]=sid(after)
            return 3
        status('祠南、含德园岸石余草',bank_grass64())
        import mercy187
        status('慈云普护东院南房前土冈',mercy187.apply(A,LOW))
        import paling179
        status('碧桐书院西山口篱障',paling179.apply(A,LOW))
        import berth178
        status('四宜书屋东船坞三舟与登舟板',berth178.apply(A,LOW))
        import skiff192
        status('四宜书屋坞内舱窗低篷与舟底净水',skiff192.apply(A,LOW))
        import hollow180
        status('两峰台东两间屋檐阶与山坳石脚',hollow180.apply(A,LOW))
        import shoulder188
        status('寿山西山口两坡与东肩石尾',shoulder188.apply(A,LOW))
        from zones.fuhai import hushan_saddles177
        status('临湖三间南山错口与河滩卧石',hushan_saddles177(A,LOW))
        from zones.west import baopu_joint190
        status('抱朴草堂门垣接山、横屋檐下与两阶',baopu_joint190(A,LOW))
        import passage183
        status('运料门外短屋平石与斜岔接脚',passage183.apply(A,LOW))
        import passage194
        status('绮春西渠折墙内短排及翰林园东门草坡散踏',lay62([('qichun','西渠西岸折墙内短排房',2322,3302)],lambda:passage194.apply(A,LOW)))
        import passage184
        status('如园东三间前滩中踏',passage184.apply(A,LOW))
        from zones.changchun import ru_street_foot184
        status('如园过街楼北台两踏与西桥东肩',ru_street_foot184(A,LOW))
        from zones.west import lan_west192
        status('隔水南院西界和厢外夹道',lan_west192(A,LOW))
        import passage185
        status('正觉寺东南桥脚半踏',passage185.apply(A,LOW))
        import passage187
        status('曲院风荷西夹院南梢隔顶收板',passage187.apply(A,LOW))
        from zones.west import lotus_returns188
        status('曲院西夹院明间、山头折界及西廊踏沿',lotus_returns188(A,LOW))
        import courtfoot189
        status('东夹道外北院单垣落脚与门肩',courtfoot189.apply(A,LOW))
        import passage186
        status('万花阵西夹道北角门收脊',passage186.apply(A,LOW))
        import weststep188
        status('谐奇趣西楼三孔内西肩半石',len(weststep188.apply(A,LOW)))
        import passage192
        status('万花阵北折隔墙接北垣',passage192.apply(A,LOW))
        import berths65
        quay65=berths65.apply(A,LOW)
        assert len(quay65)==33
        jsonout(CACHE/'berths65.json',quay65)
        status('藻园、蓬岛、村东桥、桃花洞、涌金桥和畅和堂接岸',len(quay65))
        from zones.west import sravasti_west189
        status('舍卫城西夹道柱梁、折界和屋背檐口',sravasti_west189(A,LOW))
        import dryfeet65
        dry65=dryfeet65.apply(A,LOW)
        assert len(dry65)==226
        jsonout(CACHE/'shaped65.json',dry65)
        status('万方安和、活画舫和望瀛洲按原岸落石',len(dry65))
        from zones.west import fengle_south187
        status('丰乐轩南山台岸与东折廊挑檐',fengle_south187(A,LOW))
        import grassbank65
        eastbank=grassbank65.apply(A,LOW)
        assert len(eastbank)==8
        jsonout(CACHE/'islet65.json',eastbank)
        status('武圣祠南洲东边自然石脚',len(eastbank))
        from zones.west import market_end185
        status('买卖街方砖至河沿',market_end185(A,LOW))
        import creek185
        status('别有洞天东溪两道石带西趾',creek185.apply(A,LOW))
        import passage188
        status('小有天园南廊与东折墙七柱收头',passage188.apply(A,LOW))
        import spur186
        status('广育宫西南坡屋抱石与南河岸脚',spur186.apply(A,LOW))
        import kiosk186
        status('方外观西亭前折岸与踏边',len(kiosk186.apply(A,LOW)))
        import yin187
        status('望瀛洲廊东低石与北汀土肩',yin187.apply(A,LOW))
        import hushan188
        status('临湖三间东山回肩与支河桥西卧石',hushan188.apply(A,LOW))
        import shoulder190
        status('接秀东山南冈回肩与旧石嘴间半步',shoulder190.apply(A,LOW))
        import passage193
        status('长春园东闸夹岸低叶与北排踏末',passage193.apply(A,LOW))
        from zones.west import peach_hill191
        status('洞南池西屋转角与山脚',peach_hill191(A,LOW))
        import jian193
        status('鉴园临溪小间、溪尾旱岸与转廊',jian193.apply(A,LOW))
        import dike192
        status('西堤北口斜桥交梁与两台石脚',dike192.apply(A,LOW))
        import ruofan186
        status('若帆堂东短厅、轩西踏跺与溪北坡脚',ruofan186.apply(A,LOW))
        import houtian192
        status('后天不老西山折墙内侧干面',houtian192.apply(A,LOW))
        import lake_neck191
        status('北颈西侧两簇池石',lay62([('lake','坦坦荡荡',977,1848)],lambda:lake_neck191.apply(A,LOW)))
        import yongri193
        status('永日堂西配殿南夹墙',lay62([('west','永日堂西配殿南夹墙',1984,1294)],lambda:yongri193.apply(A,LOW)))
        import fold193
        status('岩水澄华东部折廊方端',lay62([fold193.CASE],lambda:fold193.apply(A,LOW)))
        import yu192
        status('湛然书屋南院折廊',lay62([('changchun','湛然书屋南院折廊',4705,1619)],lambda:yu192.apply(A,LOW,'court')))
        status('泽兰堂南台肩栏和阶端',yu192.apply(A,LOW,'rail'))
        import banklane181
        status('大虹桥南夹路接东岔与两侧土肩',lay62([
            ('qichun','大虹桥南夹路与东岔',2365+31*i,3878+31*j)
            for j,cols in (
                (0, (2, 6, 7, 8, 9, 10, 11, 12)),
                (1, (1, 2, 3, 4)),
                (2, (0, 1, 2, 3, 4)),
                (3, (0, 1, 2, 3, 4)),
                (4, (0, 1, 2, 3, 4)),
                (5, (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)),
                (6, (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12)),
                (7, (0, 1, 2, 3, 4)),
            ) for i in cols],lambda:banklane181.apply(A,LOW)))
        import yuan_sills193
        status('远瀛观两附院门内短槛',lay62([
            ('europe', '西北附院', 4156, 523),
            ('europe', '东北附院', 4252, 523),
        ],lambda:yuan_sills193.apply(A,LOW)))
        import hanbank193
        status('安澜园敞厅南肩小构与两踏',lay62([('north','安澜园敞厅南肩小构',2418,532)],lambda:hanbank193.apply(A,LOW)))
        import hood191
        status('东罩门桥两边石承',lay62([('palace','东罩门前平桥',1393,2536)],lambda:hood191.apply(A,LOW)))
        import passage196
        status('南水坞西南角至夹岸折墙的横界',lay62([('enclosure', '南水坞西南角至夹岸折墙的横界', 3087, 2240)],lambda:passage196.apply(A,LOW)))
        import yuan193
        status('元光门西南岸横屋台脚、后墙和散踏',yuan193.apply(A,LOW))
        import lake_court192
        status('奉三东廊短阶与西配殿后院西界',lay62([('lake','中路两侧游廊',1335,2101),('lake','西配殿后小院',1384,2127)],lambda:lake_court192.apply(A,LOW)))
        import moat194
        status('舍卫城东濠岸肩与南角夹巷',lay62(moat194.cases(),lambda:moat194.apply(A,LOW)))
        import bays194
        for house194,case194 in bays194.CASES.items():
            status(case194[1]+'檩架',lay62([case194],lambda h=house194:bays194.apply(A,LOW,h)))
        import hearth182
        status('敷春堂檐口及东南所井门接脚',lay62([
            ('qichun',('敷春堂炉坑' if j<2 else '东南所井与影壁' if (i,j) in ((1,3),(4,5)) else '东南所常嫔院'),3845+31*i,2945+31*j)
            for j,cols in (
                (0, (0,)),
                (1, (0,)),
                (2, (3,)),
                (3, (1, 2)),
                (5, (4,)),
            ) for i in cols],lambda:hearth182.apply(A,LOW)))
        import fang_border194
        status('方外观交带与东汊干肩',lay62([
            ('europe', '方外观南桥东侧交带花圃与低石', 3761, 661),
            ('europe', '方外观东汊北口', 3801, 580),
        ],lambda:fang_border194.apply(A,LOW)))
        import arcwall194
        status('西峰秀色东院弧墙回接轩东及廊下石踏',lay62(arcwall194.PANES,lambda:arcwall194.apply(A,LOW)))
        import bank192
        status('弓河西口外两段干岸',lay62([('palace', '南垣外横沟东端路下水口', 1079, 2535), ('palace', '弓河西端墙下水口', 1105, 2535)],lambda:bank192.apply(A,LOW)))
        import passage197, pair197
        status('西垣弯河西三间',lay62([('enclosure', '西垣弯河西三间', 89, 1377)],lambda:passage197.apply(A,LOW)))
        status('西垣水口南两屋',lay62([('enclosure','西垣中段外河水口南纵屋',88,1877),('enclosure','西垣南段临汊横屋',81,2112)],lambda:pair197.apply(A,LOW)))
        import teacourt194
        status('清茶房与东夹道、东夹道东院南墙小门',teacourt194.apply(A,LOW))
        import lake_court193
        status('竹庭偏院北房东山外折界',lay62([('lake','竹庭东偏院',1703,1708)],lambda:lake_court193.apply(A,LOW)))
        import zaochi195
        status('藻园东池书屋南台与东列西阶收岸',lay62(zaochi195.cases(),lambda:zaochi195.apply(A,LOW)))
        import spur195
        for target195,case195 in spur195.CASES.items():
            status(case195[1],lay62([case195],lambda g=target195:spur195.apply(A,LOW,g)))
        import guanlan194
        status('观澜堂后卷槛窗、罩栏与床沿',lay62([('fuhai','观澜堂',3220,1640)],lambda:guanlan194.apply(A,LOW)))
        import ru194
        status('如园南墙外横屋接柱与过街楼台脚',ru194.apply(A,LOW))
        import weststage183
        status('戏园西穿堂双口、西北弧墙和廊外短列',lay62([
            ('qichun', '看戏殿西北弧墙小门', 3390, 2432),
            ('qichun', '展诗应律西穿堂', 3380, 2461),
            ('qichun', '西穿堂南接廊临水三格', 3375, 2492),
        ],lambda:weststage183.apply(A,LOW)))
        import fang_panels195
        status('方河院长垣双壁柱与叠涩',lay62(fang_panels195.cases(),lambda:fang_panels195.apply(A,LOW)))
        import taieaves195
        status('桥东登临台石趾、两间屋卷檐及山面',lay62(taieaves195.PANES,lambda:taieaves195.apply(A,LOW)))
        import bank193
        status('含德园宫门西南水门北面两处干翼',lay62([('qichun', '含德园宫门西南水门', 3051, 2542), ('qichun', '含德园宫门西南水门', 3092, 2542)],lambda:bank193.apply(A,LOW)))
        import passage198
        status('蕊珠宫东夹地北横墙',lay62([('enclosure','蕊珠宫东夹地北横墙',3367,440),('enclosure','蕊珠宫东夹地北横墙',3398,440)],lambda:passage198.apply(A,LOW)))
        import westpass195
        status('西配殿、西小院正房及倒座',westpass195.apply(A,LOW))
        import lake_court194
        status('万方安和值院南墙两角',lay62([('lake','万方安和值院南墙两角附构',846,1525)],lambda:lake_court194.apply(A,LOW)))
        import lianxi196
        status('云香清胜东山短屋南披外弧墙与半踏',lay62(lianxi196.cases(),lambda:lianxi196.apply(A,LOW)))
        import turn196
        status('别有洞天东溪折廊三转及两对中柱挑头',lay62([turn196.CASE],lambda:turn196.apply(A,LOW)))
        import hjframe195
        status('含经堂北穿堂窗顶与两层场门接枋',lay62([('changchun','东路北穿堂与耳房',4305,1448),('changchun','乐奏均天戏台',4296,1394)],lambda:hjframe195.apply(A,LOW)))
        import lion195
        status('狮子林横碧轩西廊转柱与东阶石岸',lion195.apply(A,LOW))
        import isle184
        status('凤麟洲西山小台、轩前双石、桥肩与东院收檐',lay62([
            ('qichun', '凤麟洲正殿西山小台', 3866, 2388),
            ('qichun', '绣漪轩', 3892, 2450),
            ('qichun', '凤麟洲岛间曲桥', 3962, 2425),
            ('qichun', '东岛值房及寿膳房', 3996, 2414),
        ],lambda:isle184.apply(A,LOW)))
        import yuan_elbows196
        status('远瀛观外垣两折南端包角',lay62(yuan_elbows196.cases(),lambda:yuan_elbows196.apply(A,LOW)))
        import court196
        status('课农轩东弯墙下散石、村舍内院及临溪小口',lay62(court196.PANES,lambda:court196.apply(A,LOW)))
        import cape194
        status('涌金桥南临水敞厅南阶接滩',lay62([('north', '涌金桥南临水敞厅', 3076, 632)],lambda:cape194.apply(A,LOW)))
        import passage199
        status('含晖楼前两翼小门与东南闸沿岸半级',lay62([('enclosure','含晖园夹墙水带东南闸口',2192,2838)]+[('qichun',name,x,z) for name,x,z in passage199.PORTS199],lambda:passage199.apply(A,LOW)))
        import fieldlane67
        status('绮春园外大虹桥东岔与纵沟第二跨',lay62(fieldlane67.windows(),lambda:fieldlane67.apply(A,LOW)))
        import crosscourt196
        status('宫前西垣对街方院与北门',lay62([('palace','宫前西垣对街方院与北门',1054,2983)],lambda:crosscourt196.apply(A,LOW)))
        import lake_foothill195
        status('碧桐西院墙脚与坡缘',lay62([('lake','书院西路小院',1546,1585),('lake','书院西路南垣前树石',1556,1607)],lambda:lake_foothill195.apply(A,LOW)))
        import lan197
        status('兰亭东汊岸上小冈及南院东北墙根',lay62(lan197.cases(),lambda:lan197.apply(A,LOW)))
        import toe197
        status('临湖屋西低岸收至西南堤桥东肩',lay62([toe197.CASE],lambda:toe197.apply(A,LOW)))
        import shen196
        status('慎德堂西梢仙楼收边与性存斋侧隔接梃',lay62([('lake','慎德堂西梢仙楼',1208,2050),('lake','性存斋',1172,2038)],lambda:shen196.apply(A,LOW)))
        import walls196
        status('思永斋两厢檐枋、东山墙收口与月洞退瓦',walls196.apply(A,LOW))
        import pond185
        status('清夏斋夹道台帮与东界南岸',lay62([
            ('qichun', '清夏斋池南夹道横房', 2599, 2670),
            ('qichun', '清夏斋东界临池墙脚', 2676, 2636),
            ('qichun', '清夏斋东界临池墙脚', 2676, 2667),
        ],lambda:pond185.apply(A,LOW)))
        import hai_windows197
        status('东西水车房圆饰横带与西房窗肩包角',lay62(hai_windows197.cases(),lambda:hai_windows197.apply(A,LOW)))
        import ridge197
        status('延赏亭后冈与问津西石径',lay62(ridge197.PANES,lambda:ridge197.apply(A,LOW)))
        import bend195
        status('长春园东闸外窄跨以东南折口收滩',lay62([('enclosure', '长春园东闸外窄跨', 5148, 814)],lambda:bend195.apply(A,LOW)))
        import passage200
        status('大北门桥肩承石与内值房墙脚',lay62(passage200.CASES200,lambda:passage200.apply(A,LOW)))
        import fangbank184
        status('方外观夹岸及圆井外北渠岸滩',lay62(fangbank184.CASES,lambda:fangbank184.apply(A,LOW)))
        import earwall197
        status('吉祥所东耳房',earwall197.apply(A,LOW))
        import chunhe196
        status('春和镇南岗折墙两披与山脚',lay62([('enclosure','春和镇南岗与墙下排房',2212,1963),('lake','春和镇排房西折墙附构',2243,1966)],lambda:chunhe196.apply(A,LOW)))
        import bao198
        status('抱朴草堂回垣、附屋南界及南排西脚',lay62(bao198.cases(),lambda:bao198.apply(A,LOW)))
        import lan198
        status('观澜堂北山脚小屋两端透栏与东壁洞窗',lay62([lan198.CASE],lambda:lan198.apply(A,LOW)))
        import xwpost197
        status('霞蔚楼两翼窗墙后檐承梁与南折梯旁后墙',lay62([('changchun','霞蔚楼',4310,1508),('changchun','霞蔚楼南折梯与上层书格',4312,1562)],lambda:xwpost197.apply(A,LOW)))
        import court197
        status('思永斋东南院折廊三处角柱、东屋两踏与后院阶肩',court197.apply(A,LOW))
        import canal186
        status('西渠小殿侧廊踏岸与东邻院脚',lay62([
            ('qichun', '绮春园西渠旁小殿', 2400, 3673),
            ('qichun', '河神庙西小院', 2452, 3667),
        ],lambda:canal186.apply(A,LOW)))
        import wan_span198
        status('方外观西弯近面券花与栏端',lay62([('europe',wan_span198.TITLE,3686,648)],lambda:wan_span198.apply(A,LOW)))
        import court198
        status('东夹院北房东小间',lay62(court198.PANES,lambda:court198.apply(A,LOW)))
        import lip196
        status('流香渚南内池东北横桥东堍两翼收坡',lay62([('changchun', '流香渚南内池东北横桥', 3567, 1542)],lambda:lip196.apply(A,LOW)))
        import passage201
        status('松风萝月西北夹岸横屋两山与檐墙下续砖脚',lay62(passage201.CASES201,lambda:passage201.apply(A,LOW)))
        import tianyuan185
        status('天宇空明东沟和蕊珠宫北闸两岸',lay62(tianyuan185.CASES,lambda:tianyuan185.apply(A,LOW)))
        import westgate198
        status('东池南折院西门',westgate198.apply(A,LOW))
        import langyin197
        status('朗吟阁短廊柱脚与北楼东檐',lay62([('lake','朗吟阁北五间楼',1576,1719),('lake','朗吟阁北五间楼',1576,1750),('lake','朗吟阁',1566,1781)],lambda:langyin197.apply(A,LOW)))
        import jing199
        status('水晶域西池石脚、引胜轩夹径和互妙楼南廊',lay62(jing199.cases(),lambda:jing199.apply(A,LOW)))
        import bay199
        status('御舟前卷三面敞口与回栏',lay62([bay199.CASE],lambda:bay199.apply(A,LOW)))
        import jien198
        status('纪恩堂周廊收框、南栏与镂月开云东踏道',lay62([('lake','纪恩堂',1625,2128),('lake','镂月开云',1656,2128)],lambda:jien198.apply(A,LOW)))
        import qian198
        status('蒨园西南小院短屋与折廊',lay62([('changchun','蒨园西南小院短屋与折廊',3716,2004)],lambda:qian198.apply(A,LOW)))
        import dykegate187
        status('西堤边门东檐与值房两路踏脚',lay62([
            ('qichun', '西堤三间房北边门', 2659, 3043),
            ('qichun', '别有洞天西堤三间房', 2659, 3074),
        ],lambda:dykegate187.apply(A,LOW)))
        import hai_trees199
        status('海晏堂北庭九株与两庭阶前树',lay62(hai_trees199.cases(),lambda:hai_trees199.apply(A,LOW)))
        import berth199
        status('大船坞船池',lay62(berth199.PANES,lambda:berth199.apply(A,LOW)))
        import sill197
        status('九洲三桥板下顺梁及西南桥西孔收岸',lay62([('lake', '西南三孔高平桥', 1120, 2182), ('lake', '西北棕亭桥', 1114, 2052), ('lake', '东北角桥', 1498, 2033), ('lake', '东北角桥', 1529, 2027)],lambda:sill197.apply(A,LOW)))
        import passage202
        status('藻园双门、内券门与西南门收墙补缝',lay62(passage202.CASES202,lambda:passage202.apply(A,LOW)))
        import foldseat199
        status('西路南围两座门脚与山墙',foldseat199.apply(A,LOW))
        import foldhill198
        status('折墙院西道土冈东脚',lay62([('lake','山高水长折墙院西道土冈东脚',651,2248),('lake','山高水长折墙院西道土冈东脚',651,2279)],lambda:foldhill198.apply(A,LOW)))
        import dong200
        status('桃花洞南池西壁折石与轩前绕行',lay62(dong200.cases(),lambda:dong200.apply(A,LOW)))
        import lian200
        status('澄虚榭接廊槅窗、两翼卷帘与前台折石',lay62(lian200.CASES,lambda:lian200.apply(A,LOW)))
        import tian199
        status('田字房东门、东窗与南窗尽间和三井角枋',lay62([('west','田字房',1408,1184),('west','田字房',1439,1184),('west','田字房',1408,1215),('west','田字房',1439,1215)],lambda:tian199.apply(A,LOW)))
        import gang199
        status('转香帆旧址两侧院门内折与阶肩',gang199.apply(A,LOW))
        import lakeslope188
        status('绮春北岸回丘、两屋山脚和小台散踏',lay62([
            ('qichun', '北岸折墙西南临水小台', 3307, 2166),
            ('qichun', '北岸临湖楼', 3430, 2156),
            ('qichun', '北岸临湖楼', 3461, 2156),
            ('qichun', '北岸东段敞厅', 3620, 2120),
            ('qichun', '北岸东段敞厅', 3651, 2120),
        ],lambda:lakeslope188.apply(A,LOW)))
        import qu200
        status('远瀛观北渠暗段两口接脚',lay62(qu200.cases(),lambda:qu200.apply(A,LOW)))
        import wusheng200
        status('武圣祠东跨院檐下及西山收墙',lay62(wusheng200.PANES,lambda:wusheng200.apply(A,LOW)))
        import bank198
        status('绮春园东南夹路短跨与西岸两级',lay62([('qichun', '宫门外夹路东沟短桥', 4302, 3336), ('qichun', '宫门外夹路东沟短桥', 4333, 3336), ('qichun', '宫门外夹路东沟短桥', 4364, 3336)],lambda:bank198.apply(A,LOW)))
        import passage203
        status('运料门外西侧折界与墙脚错级',lay62(passage203.CASES203,lambda:passage203.apply(A,LOW)))
        import anlan186
        status('安澜园后湾折桥和两院岸路',lay62(anlan186.CASES,lambda:anlan186.apply(A,LOW)))
        import porch200
        status('洞天深处东板桥南值房小屋收山',porch200.apply(A,LOW))
        import teafoot199
        status('茶房前排房西山外折石',lay62([('lake','茶房前排房西山外折石',1348,2188)],lambda:teafoot199.apply(A,LOW)))
        import jie201
        status('南街桥西折楼南二间，北阶南窗',lay62(jie201.cases(),lambda:jie201.apply(A,LOW)))
        import deng201
        status('别有洞天北院六方亭南磴夹石与山脚',lay62(deng201.CASES,lambda:deng201.apply(A,LOW)))
        import cx200
        status('澄心堂后廊柱础、罩顶横枋和北院两配殿纵枋',lay62([('qichun', '澄心堂后殿', 2828, 3363), ('qichun', '澄心堂后殿', 2859, 3363), ('qichun', '澄心堂东西配殿', 2780, 3308), ('qichun', '澄心堂东西配殿', 2908, 3308)],lambda:cx200.apply(A,LOW)))
        import northcourt200
        status('湛然书屋北庭西廊折台与阶肩',northcourt200.apply(A,LOW))
        import canalwing189
        status('西渠墙角内外横房檐枋、东附间低檐与阶脚',lay62([
            ('qichun', '西渠西南角墙内横房', 2331, 3706),
            ('qichun', '西渠角内横房东附间', 2362, 3706),
            ('qichun', '西渠西南角墙外横房', 2345, 3737),
        ],lambda:canalwing189.apply(A,LOW)))
        import picture201
        status('湖东线法画北五宽拱与转面',lay62(picture201.cases(),lambda:picture201.apply(A,LOW)))
        import zibi201
        status('澄素楼响水西来沟头与山肩盖石',lay62(zibi201.PANES,lambda:zibi201.apply(A,LOW)))
        import apron199
        status('上下天光月台双肩与西岸石脚',lay62([('lake', '上下天光', 1166, 1669), ('lake', '上下天光', 1198, 1669), ('lake', '上下天光', 1249, 1669)],lambda:apron199.apply(A,LOW)))
        import passage204
        status('绮春园宫门南栅抵座与壁外旧铺',lay62(passage204.CASES204,lambda:passage204.apply(A,LOW)))
        import kenong187
        status('课农轩抱厦南台梁下通水与东阶接路',lay62(kenong187.CASES,lambda:kenong187.apply(A,LOW)))
        import arc201
        status('东池弧墙夹院南线东出与弧内两口',arc201.apply(A,LOW))
        import arbour200
        status('慈云普护藤架东立石与阶旁卧石',lay62([('lake','慈云普护藤架东立石与阶旁卧石',1374,1612)],lambda:arbour200.apply(A,LOW)))
        import zhou202
        status('丰乐轩横廊双窗与北肘接枋',lay62(zhou202.cases(),lambda:zhou202.apply(A,LOW)))
        import shanjian202
        status('涵虚朗鉴东山腰方亭坡脚、坳口踏石',lay62(shanjian202.CASES,lambda:shanjian202.apply(A,LOW)))
        import ze201
        status('泽兰堂耳房北端分格、西次间罩顶及茶橱托肩',lay62([('changchun', '泽兰堂西耳房铜版展卷', 4180, 741), ('changchun', '泽兰堂紫檀茶具', 4211, 742)],lambda:ze201.apply(A,LOW)))
        import window201
        status('小有天园南廊画壁内折及窗前瀑脚',window201.apply(A,LOW))
        import eastneck190
        status('北岸东口短跨两岸梁座、沿溪坡脚与南岗纵屋檐下及南岗方址',lay62([
            ('qichun', '北岸东口短跨', 3733, 2168),
            ('qichun', '北岸东口短跨', 3733, 2199),
            ('qichun', '北岸东口南岗三间纵屋', 3772, 2210),
            ('qichun', '北岸东口南岗三间纵屋', 3772, 2241),
            ('qichun', '北岸东口南岗石丛与小方址', 3741, 2236),
            ('qichun', '北岸东口南岗石丛与小方址', 3755, 2267),
            ('qichun', '北岸东口南岗石丛与小方址', 3763, 2298),
        ],lambda:eastneck190.apply(A,LOW)))
        import intake202
        status('西蓄水楼北引水弯头东岸',lay62(intake202.cases(),lambda:intake202.apply(A,LOW)))
        import ting202
        status('祠南洲西小汀北弧及对岸坡脚',lay62(ting202.PANES,lambda:ting202.apply(A,LOW)))
        import outlet200
        status('寺北双池东口短跨与界墙岸脚',lay62([('enclosure', '湛清轩东岛桥墙门', 3212, 3050), ('qichun', '正觉寺北双池石桥', 3330, 3027), ('qichun', '正觉寺北双池石桥', 3326, 3073), ('qichun', '正觉寺北双池东口短跨', 3401, 3055)],lambda:outlet200.apply(A,LOW)))
        import passage205
        status('大东门两面侧阶内缘接石路',lay62(passage205.CASES205,lambda:passage205.apply(A,LOW)))
        import westlane202
        status('西夹道两座门、横口砖脚与西院南门瓦肩',westlane202.apply(A,LOW))
        import eastsuite201
        status('东套殿北平台窗台与檐边',lay62([('lake','九洲清晏东西套殿北平台房',1328,2021)],lambda:eastsuite201.apply(A,LOW,north=True)))
        status('东套殿南窗及两山折扇',lay62([('lake','九洲清晏东套殿',1328,2029)],lambda:eastsuite201.apply(A,LOW,north=False)))
        import qu203
        status('曲院风荷西北沿溪折廊',lay62(qu203.cases(),lambda:qu203.apply(A,LOW)))
        import nanping203
        status('东桥外临湖屋群西南山嘴',lay62(nanping203.CASES,lambda:nanping203.apply(A,LOW)))
        import zui202
        status('最上楼西山经柜、罗汉床与两梯门楣',lay62([('qichun', '最上楼', 3295, 3131), ('qichun', '最上楼', 3338, 3131)],lambda:zui202.apply(A,LOW)))
        import songshi202
        status('泽兰堂山庭东三间屋后及东南斜石',songshi202.apply(A,LOW))
        import rearcourt191
        status('东所后院住房两进门扇、廊内封护与共墙门脚',lay62([
            ('qichun', '东所后院住房', 3956, 2780),
            ('qichun', '东所后院住房', 3956, 2811),
            ('qichun', '东所后院住房', 3987, 2780),
        ],lambda:rearcourt191.apply(A,LOW)))
        import landing203
        status('万花阵北楼月台挑头与转角石框',lay62(landing203.cases(),lambda:landing203.apply(A,LOW)))
        import feicui203
        status('翡翠楼西折廊石栏与朱栏',lay62(feicui203.PANES,lambda:feicui203.apply(A,LOW)))
        import ridge201
        status('西沟南口干肩与高水闸西北折岗',lay62([('enclosure', '高水闸西北折岗', 114, 3337), ('enclosure', '高水闸西北折岗', 114, 3368), ('enclosure', '高水闸西北折岗', 145, 3306), ('enclosure', '高水闸西北折岗', 145, 3337), ('enclosure', '高水闸西北折岗', 176, 3306), ('enclosure', '高水闸西北折岗', 176, 3337), ('enclosure', '高水闸西北折岗', 207, 3337), ('enclosure', '高水闸西北折岗', 207, 3368), ('enclosure', '高水闸西北折岗', 238, 3337), ('enclosure', '高水闸西北折岗', 238, 3368), ('enclosure', '高水闸西北折岗', 269, 3337), ('enclosure', '高水闸西北折岗', 269, 3368), ('enclosure', '高水闸西北折岗', 300, 3337), ('enclosure', '高水闸西北折岗', 300, 3368), ('enclosure', '高水闸西北折岗', 331, 3337), ('enclosure', '高水闸西北折岗', 331, 3368), ('enclosure', '高水闸西北折岗', 362, 3368), ('enclosure', '高水闸西北折岗', 393, 3368), ('enclosure', '藻园外西沟南口与汇前横水', 61, 3629), ('enclosure', '藻园外西沟南口与汇前横水', 87, 3552), ('enclosure', '藻园外西沟南口与汇前横水', 99, 3444), ('enclosure', '藻园外西沟南口与汇前横水', 375, 3670)],lambda:ridge201.apply(A,LOW)))
        import passage206
        status('西南门外东沟木桥南水接狭院外',lay62(passage206.CASES206,lambda:passage206.apply(A,LOW)))
        import xifeng188
        status('含韵斋北廊退六座方石还洲南水面',lay62(xifeng188.CASES,lambda:xifeng188.apply(A,LOW)))
        import westcourt203
        status('西跨院两厢南山与西值房两列接檐',westcourt203.apply(A,LOW))
        import bambooreturn202
        status('后殿两梢北折',lay62([('lake','竹深荷静',1626,1720),('lake','竹深荷静',1654,1720)],lambda:bambooreturn202.apply(A,LOW,group=0)))
        status('过水廊两屋接梁',lay62([('lake','苏堤春晓桥廊',1742,1764),('lake','苏堤春晓桥廊',1786,1764)],lambda:bambooreturn202.apply(A,LOW,group=1)))
        import yin204
        status('寸碧亭东麓叠石、南池临水榭东廊下阶',lay62(yin204.cases(),lambda:yin204.apply(A,LOW)))
        import dongxi204
        status('东溪石山与折廊',lay62(dongxi204.CASES,lambda:dongxi204.apply(A,LOW)))
        import jiexiu203
        status('接秀山房双楼梯井收栏与南楼前后扇',lay62(jiexiu203.CASES,lambda:jiexiu203.apply(A,LOW)))
        import ruyard203
        status('如园东南夹院柱头、阶肩及过街楼北台两角',ruyard203.apply(A,LOW))
        import huipu192
        status('惠圃穿堂西廊上亮和南院墙口两端踏石',lay62([
            ('qichun', '惠圃', 3315, 2486),
            ('qichun', '惠圃南院门', 3346, 2493),
        ],lambda:huipu192.apply(A,LOW)))
        import lotus204
        status('五竹亭双坛瓶饰',lay62(lotus204.cases(),lambda:lotus204.apply(A,LOW)))
        import beilang204
        status('福海北岸东段折廊屋',lay62(beilang204.PANES,lambda:beilang204.apply(A,LOW)))
        import bank202
        status('西来水短口北岸低岗',lay62(bank202.CASES,lambda:bank202.apply(A,LOW)))
        import passage207
        status('西南门外东沟南折接扇面湖西岸',lay62(passage207.CASES207,lambda:passage207.apply(A,LOW)))
        import sidehalls204
        status('东夹道西院四排横房等既有房门接檩',sidehalls204.apply(A,LOW))
        import northfold203
        status('北折院西隔接坡',lay62([('lake','山高水长北五间外短房',593,1717)],lambda:northfold203.apply(A,LOW)))
        import bao205
        status('舍卫城南台东值房西附间',lay62(bao205.cases(),lambda:bao205.apply(A,LOW)))
        import qinan205
        status('夹镜鸣琴台角与东岸水阶',lay62(qinan205.CASES,lambda:qinan205.apply(A,LOW)))
        import yanshou204
        status('延寿寺东偏院北排西端短跨与南排东小屋',lay62(yanshou204.CASES,lambda:yanshou204.apply(A,LOW)))
        import hong204
        status('狮子林虹桥两面梯栏、清淑斋短座与前栏',lay62(hong204.CASES,lambda:hong204.apply(A,LOW)))
        import opera193
        status('展诗应律支摘窗、明间上亮与西穿堂柱脚',lay62([
            ('qichun', '展诗应律西穿堂', 3378, 2464),
            ('qichun', '展诗应律', 3420, 2440),
        ],lambda:opera193.apply(A,LOW)))
        import yuan205
        status('远瀛观夹路东口与西塔中口',lay62(yuan205.cases(),lambda:yuan205.apply(A,LOW)))
        import gengyun205
        status('耕云堂西山廊与石脚',gengyun205.install(A,LOW,lay62,fresh62))
        import bank203
        status('藻园门外西沟东岸纵墙',lay62(bank203.CASES,lambda:bank203.apply(A,LOW)))
        import passage208
        status('西爽村宫门东冈夹口',lay62(passage208.CASES208,lambda:passage208.apply(A,LOW)))
        import zhishi205
        status(zhishi205.NAME,lay62(zhishi205.CASES,lambda:zhishi205.apply(A,LOW)))
        import westnook204
        status('基福堂西廊外小院北夹院小间',lay62([('lake','基福堂西廊外小院北夹院小间',1129,2089)],lambda:westnook204.apply(A,LOW)))
        import ku206
        status('同乐园后楼两山与东西翼接墙',lay62(ku206.cases(),lambda:ku206.apply(A,LOW)))
        import yilan206
        status('贻兰庭北院山窗与南屋承托',lay62(yilan206.CASES,lambda:yilan206.apply(A,LOW)))
        import qingyin205
        status('清音阁仙楼上方横板与福台前檐提环板',lay62(qingyin205.CASES,lambda:qingyin205.apply(A,LOW)))
        import hai205
        status('海岳开襟石脚、圆台折栏和西桥坡栏',lay62(hai205.CASES,lambda:hai205.apply(A,LOW)))
        import lvman194
        status('绿满轩西北木桥梁枕及东北汊斜桥',lay62([
            ('qichun', '绿满轩西北木桥', 2448, 3114),
            ('qichun', '绿满轩西北木桥', 2445, 3145),
            ('qichun', '绿满轩东北汊斜桥', 2538, 3112),
            ('qichun', '绿满轩东北汊斜桥', 2559, 3081),
            ('qichun', '绿满轩东北汊斜桥', 2555, 3050),
        ],lambda:lvman194.apply(A,LOW)))
        import yin206
        status('海晏堂弧梯内槽承石',lay62(yin206.cases(),lambda:yin206.apply(A,LOW)))
        import xibei206
        status('西北垣外六方亭',lay62(xibei206.PANES,lambda:xibei206.apply(A,LOW)))
        import bank204
        status('藻园北西垣临汊山口',lay62(bank204.CASES,lambda:bank204.apply(A,LOW)))
        import passage209
        status('春和镇西桥两堍与西汊南弯岸屋干岸',lay62(passage209.CASES209,lambda:passage209.apply(A,LOW)))
        import yamen206
        status(yamen206.NAME,lay62(yamen206.CASES,lambda:yamen206.apply(A,LOW)))
        import tongwings205
        status('书院前宇两山',lay62([('lake','碧桐书院前宇西短屋与院墙',1575,1577),('lake','碧桐书院前宇东山小覆口',1606,1576)],lambda:tongwings205.apply(A,LOW)))
        import hang207
        status('北街东列临河转角短房',lay62(hang207.cases(),lambda:hang207.apply(A,LOW)))
        import ridge207
        status('河桥北窄院墙线与对屋院东侧坡脚',lay62(ridge207.CASES,lambda:ridge207.apply(A,LOW)))
        import tiaokan206
        status('北垣门外三间楼两檐承托与梯井边梁',lay62(tiaokan206.CASES,lambda:tiaokan206.apply(A,LOW)))
        import kan206
        status('看戏殿背廊东北接角与台东双短基',lay62(kan206.CASES,lambda:kan206.apply(A,LOW)))
        import xiyuan195
        status('寝宫西园北角门、西小院、横房隔线与山脚分间',lay62([
            ('qichun', '寝宫西路园居', 3696, 2833),
            ('qichun', '蔚藻堂西侧贴墙小房', 3721, 2860),
            ('qichun', '镜绿亭西三间房小院', 3701, 2929),
            ('qichun', '寝宫西园横房与隔墙', 3699, 2960),
            ('qichun', '寝宫西园山脚值房', 3701, 2991),
            ('qichun', '寝宫西园山脚值房', 3710, 3019),
        ],lambda:xiyuan195.apply(A,LOW)))
        import wan207
        status('方河东沟转角与南端收边',lay62(wan207.cases(),lambda:wan207.apply(A,LOW)))
        import zhou207
        status('长青洲',lay62(zhou207.PANES,lambda:zhou207.apply(A,LOW)))
        import crossing205
        status('清净地前山南溪双桥',lay62(crossing205.CASES,lambda:crossing205.apply(A,LOW)))
        import passage210
        status('绿油门东冈外折岸与临水短台',lay62(passage210.CASES210,lambda:passage210.apply(A,LOW)))
        import wenyuan189
        status('文源阁南山合池南石脚，接两台北阶',lay62(wenyuan189.CASES,lambda:wenyuan189.apply(A,LOW)))
        import wanru190
        status('如园南榭东冈与两池通水',lay62(wanru190.CASES,lambda:wanru190.apply(A,LOW)))
        import hengyuan191
        status('西南门外横街南两院与夹巷',lay62(hengyuan191.CASES,lambda:hengyuan191.apply(A,LOW)))
        import yuanguang207
        status(yuanguang207.NAME,lay62(yuanguang207.CASES,lambda:yuanguang207.apply(A,LOW)))
        import shuangyard206
        status('双佳斋井院横隔与平台栏',lay62(shuangyard206.COURT,lambda:shuangyard206.apply(A,LOW,phase=0)))
        status('双佳斋南夹格与阶沿',lay62(shuangyard206.RETURN,lambda:shuangyard206.apply(A,LOW,phase=1)))
        import feng208
        status('水木明瑟溪东二峰',lay62(feng208.cases(),lambda:feng208.apply(A,LOW)))
        import guangyu208
        status('广育宫下院角房门窗和西院台身',lay62(guangyu208.CASES,lambda:guangyu208.apply(A,LOW)))
        import fange207
        status('梵香楼上层明间与六间佛供',lay62(fange207.CASES,lambda:fange207.apply(A,LOW)))
        import zheng207
        status('正谊明道后卷与回廊',lay62(zheng207.CASES,lambda:zheng207.apply(A,LOW)))
        import fajie196
        status('庄严法界西壁小罩、北角内檐与前后殿五间北枋',lay62([
            ('qichun', '庄严法界', 3462, 2610),
            ('qichun', '庄严法界', 3507, 2610),
            ('qichun', '庄严法界', 3450, 2642),
            ('qichun', '得大自在', 3481, 2641),
            ('qichun', '得大自在', 3512, 2641),
            ('qichun', '法光无量', 3481, 2664),
            ('qichun', '法光无量', 3512, 2664),
        ],lambda:fajie196.apply(A,LOW)))
        import shiyu208
        status('大水法鱼侧雕带及观水法四盆前唇',lay62(shiyu208.cases(),lambda:shiyu208.apply(A,LOW)))
        import xishan208
        status('溪山岸院',lay62(xishan208.PANES,lambda:xishan208.apply(A,LOW)))
        import fork206
        status('西北折角外河西北斜汊',lay62(fork206.CASES,lambda:fork206.apply(A,LOW)))
        import passage211
        status('北楼门外北河石桥展肩下托',lay62(passage211.CASES211,lambda:passage211.apply(A,LOW)))
        import jingyuan208
        status(jingyuan208.NAME,lay62(jingyuan208.CASES,lambda:jingyuan208.apply(A,LOW)))
        import rugu207
        status('静通斋卷毡与竹香前殿东里间',lay62(rugu207.HALLS,lambda:rugu207.apply(A,LOW,phase=0)))
        status('竹香斋前院东夹道短覆间',lay62(rugu207.SIDE,lambda:rugu207.apply(A,LOW,phase=1)))
        import westbank209
        status('西河山脚两屋窄接与西排小门外阶',lay62(westbank209.cases(),lambda:westbank209.apply(A,LOW)))
        import yaping209
        status('东桥外东北横屋后山内趾',lay62(yaping209.CASES,lambda:yaping209.apply(A,LOW)))
        import dongyuan208
        status('法慧寺后殿东小院两间',lay62(dongyuan208.CASES,lambda:dongyuan208.apply(A,LOW)))
        import qing208
        status('晴望楼两肩斜廊及豁如室南廊小格',lay62(qing208.CASES,lambda:qing208.apply(A,LOW)))
        import juanzu209
        status('线法山西麓双柱卷脚及螺蛳牌楼两翼弧座铺边',lay62(juanzu209.cases(),lambda:juanzu209.apply(A,LOW)))
        import fanghu209
        status('紫霞楼东接哕鸾三间飞廊柱脚和梁下承托',lay62(fanghu209.PANES,lambda:fanghu209.apply(A,LOW)))
        import riverfit207
        status('北垣外田南横沟',lay62(riverfit207.CASES,lambda:riverfit207.apply(A,LOW)))
        import passage212
        status('柳岸南北桥北堍土径接石路',lay62(passage212.CASES212,lambda:passage212.apply(A,LOW)))
        import pingqiao209
        status(pingqiao209.NAME,lay62(pingqiao209.CASES,lambda:pingqiao209.apply(A,LOW)))
        import xing208
        for slot208, case208 in enumerate(xing208.CASES):
            status(case208[1],lay62([case208],lambda slot208=slot208:xing208.apply(A,LOW,phase=slot208)))
        import spring210
        status('桃花坞东院南墙与便门收两翼',lay62(spring210.cases(),lambda:spring210.apply(A,LOW)))
        import xishi210
        status('活画舫西首溪南叠石',lay62(xishi210.CASES,lambda:xishi210.apply(A,LOW)))
        import zelang209
        status('泽兰堂西廊北折与台身',lay62(zelang209.CASES,lambda:zelang209.apply(A,LOW)))
        import gang209
        status('转香帆旧址南冈两列坡石与岸脚',lay62(gang209.CASES,lambda:gang209.apply(A,LOW)))
        import yuanfoot210
        status('远瀛观后五间房两肩墙脚与前檐散水',lay62(yuanfoot210.cases(),lambda:yuanfoot210.apply(A,LOW)))
        import santan210
        status('三潭印月南岸卷棚两山、短柱下托和穿廊门楣',lay62(santan210.PANES,lambda:santan210.apply(A,LOW)))
        import bend208
        status('北垣外田南横沟东弯',lay62(bend208.CASES,lambda:bend208.apply(A,LOW)))
        import qianhu192
        status('扇面湖西转、南路及南支',lay62(qianhu192.CASES,lambda:qianhu192.apply(A,LOW)))
        import zhengjue197
        status('正觉寺西南斜墙内三间横房、旁门墙脚与北翼接檐',lay62([
            ('qichun', '山门两侧旁门', 3287, 3394),
            ('qichun', '山门两侧旁门', 3345, 3394),
            ('qichun', '东西六大金刚殿', 3264, 3154),
            ('qichun', '东西六大金刚殿', 3368, 3154),
            ('qichun', '正觉寺西南斜墙内三间横房', 3233, 3371),
        ],lambda:zhengjue197.apply(A,LOW)))
        import passage213
        status('宝相寺合翠平远收短槛复柱脚',lay62(passage213.CASES213,lambda:passage213.apply(A,LOW)))
        import zhongtian210
        status(zhongtian210.NAME,lay62(zhongtian210.CASES,lambda:zhongtian210.apply(A,LOW)))
        import dyke209
        for slot209, case209 in enumerate(dyke209.CASES):
            status(case209[1],lay62([case209],lambda slot209=slot209:dyke209.apply(A,LOW,phase=slot209)))
        import east211
        status('同乐园东院',lay62(east211.cases(),lambda:east211.apply(A,LOW)))
        import guanlan211
        status('观澜堂前后隔扇与支摘窗',lay62(guanlan211.CASES,lambda:guanlan211.apply(A,LOW)))
        import actor210
        status('扮戏房两卷承木与门上收头',lay62(actor210.CASES,lambda:actor210.apply(A,LOW)))
        import qing210
        status('蒨园东廊外山石与北岸',lay62(qing210.CASES,lambda:qing210.apply(A,LOW)))
        import canjing211
        status('湖东线法画南列山花、转面短券与前栅',lay62(canjing211.cases(),lambda:canjing211.apply(A,LOW)))
        import pinghu211
        status('平湖秋月三卷接缝与东北院瓦肩',lay62(pinghu211.PANES,lambda:pinghu211.apply(A,LOW)))
        import northmouth195
        status('大北门外斜水南口的过桥处',lay62(northmouth195.CASES,lambda:northmouth195.apply(A,LOW)))
        import passage214
        status('安佑宫内渠两翼小桥外侧北岸补栏',lay62(passage214.CASES214,lambda:passage214.apply(A,LOW)))
        import isle212
        status('濂溪乐处东院',lay62(isle212.cases(),lambda:isle212.apply(A,LOW)))
        import lan211
        status('淳化轩仙楼西梢间栏杆罩',lay62(lan211.CASES,lambda:lan211.apply(A,LOW)))
        import northbasin212
        status('海晏堂北庭八角池内帮、临井水面与栏耳',lay62(northbasin212.cases(),lambda:northbasin212.apply(A,LOW)))
        import bend210
        status('武圣祠北垣外两水交口与双跨',lay62(bend210.CASES,lambda:bend210.apply(A,LOW)))
        import nanturn193
        status('大虹桥以西横沟、南弯与两岸',lay62(nanturn193.CASES,lambda:nanturn193.apply(A,LOW)))
        import fenglin198
        status('凤麟洲东套殿北台、月门折墙与两岛短桥栏脚',lay62([
            ('qichun', '凤麟洲东套殿', 3936, 2381),
            ('qichun', '凤麟洲西岛月亮门', 3935, 2416),
            ('qichun', '凤麟洲岛间曲桥', 3966, 2425),
        ],lambda:fenglin198.apply(A,LOW)))
        import kumian211
        status(kumian211.NAME,lay62(kumian211.CASES,lambda:kumian211.apply(A,LOW)))
        import jia210
        for slot210, case210 in enumerate(jia210.CASES):
            status(case210[1],lay62([case210],lambda slot210=slot210:jia210.apply(A,LOW,phase=slot210)))
        import jing212
        status('镜中阁明间门楣、次间上槛及小阁南窗',lay62(jing212.CASES,lambda:jing212.apply(A,LOW)))
        import yu211
        status('狎鸥亭东折角与随安室西挑三间',lay62(yu211.CASES,lambda:yu211.apply(A,LOW)))
        import anlan212
        status('安澜园折栈翼房北接一间',lay62(anlan212.PANES,lambda:anlan212.apply(A,LOW)))
        import passage215
        status('长春园宫门内横墙两翼收铺与东朝房南沟',lay62(passage215.CASES215,lambda:passage215.apply(A,LOW)))
        import chun213
        status('春和镇关西北折短屋',lay62(chun213.cases(),lambda:chun213.apply(A,LOW)))
        import dou212
        status('多宝琉璃塔方层角栱与八方层檐间、座下出跳',dou212.record(A,LOW,lay62,fresh62))
        import southrow213
        status('万花阵南口两边墙头各四株剪树',lay62(southrow213.cases(),lambda:southrow213.apply(A,LOW)))
        import kenong213
        status('南岸横墙东段与临溪屋后低冈',lay62(kenong213.PANES,lambda:kenong213.apply(A,LOW)))
        import riverfit211
        status('前河沿两跨及东去外河',lay62(riverfit211.CASES,lambda:riverfit211.apply(A,LOW)))
        import fanflow194
        status('扇面湖两股斜水与过路口',lay62(fanflow194.CASES,lambda:fanflow194.apply(A,LOW)))
        import fuchun199
        status('内宫门收扇、敷春堂穿堂北口及后殿内檐',lay62([
            ('qichun', '内宫门', 3824, 3056),
            ('qichun', '敷春堂后殿', 3813, 2899),
            ('qichun', '敷春堂后殿', 3844, 2899),
            ('qichun', '敷春堂后殿', 3813, 2930),
            ('qichun', '敷春堂后殿', 3844, 2930),
            ('qichun', '敷春堂', 3813, 2961),
            ('qichun', '敷春堂', 3844, 2961),
        ],lambda:fuchun199.apply(A,LOW)))
        import taodian212
        status(taodian212.NAME,lay62(taodian212.CASES,lambda:taodian212.apply(A,LOW)))
        import rock211
        for slot211, case211 in enumerate(rock211.CASES):
            status(case211[1],lay62([case211],lambda slot211=slot211:rock211.apply(A,LOW,phase=slot211)))
        import hanxu213
        status('惠如春南扇、北游廊交接及石台瓶门',lay62(hanxu213.CASES,lambda:hanxu213.apply(A,LOW)))
        import sy212
        status('思永斋水庭北楼两墙与西两间短廊',lay62(sy212.CASES,lambda:sy212.apply(A,LOW)))
        import passage216
        status('绮春园二宫门前两方址及朝房廊端半级',lay62(passage216.CASES216,lambda:passage216.apply(A,LOW)))
        import jifuge213
        status(jifuge213.NAME,lay62(jifuge213.CASES,lambda:jifuge213.apply(A,LOW)))
        import spur212
        for slot212, case212 in enumerate(spur212.CASES):
            status(case212[1],lay62([case212],lambda slot212=slot212:spur212.apply(A,LOW,phase=slot212)))
        import putang214
        status('普福宫东夹院',lay62(putang214.cases(),lambda:putang214.apply(A,LOW)))
        import dengtai214
        status('澄虚榭登舟台两侧栏枋与阶口石心',lay62(dengtai214.CASES,lambda:dengtai214.apply(A,LOW)))
        import cheng213
        status('澄光阁北窗内檐与两梯上口',lay62(cheng213.CASES,lambda:cheng213.apply(A,LOW)))
        import aviary214
        status('养雀笼西洋库房西翼南窗两边竖带与檐角',lay62(aviary214.cases(),lambda:aviary214.apply(A,LOW)))
        import yichun214
        status('宜春殿外台两折石栏',lay62(yichun214.PANES,lambda:yichun214.apply(A,LOW)))
        import riverfit212
        status('前河沿东段外河与闸西岸湾',lay62(riverfit212.CASES,lambda:riverfit212.apply(A,LOW)))
        import passage217
        status('素心堂北抱厦两隅石接廊',lay62(passage217.CASES217,lambda:passage217.apply(A,LOW)))
        import qingxia200
        status('清夏斋西院墙门、东界、台肩、后山隔门与西北横墙门',lay62([
            ('qichun', '清夏斋后殿西北横墙门', 2565, 2539),
            ('qichun', '清夏斋后山东侧隔门', 2670, 2498),
            ('qichun', '清夏斋穿堂西院墙门', 2577, 2572),
            ('qichun', '清夏斋穿堂', 2631, 2572),
            ('qichun', '清夏斋前池及平台', 2604, 2621),
        ],lambda:qingxia200.apply(A,LOW)))
        import ry213
        status('如园延清堂北码头下水踏步',lay62(ry213.CASES,lambda:ry213.apply(A,LOW)))
        import fuchun214
        status(fuchun214.NAME,lay62(fuchun214.CASES,lambda:fuchun214.apply(A,LOW)))
        import return213
        for slot213, case213 in enumerate(return213.CASES):
            status(case213[1],lay62([case213],lambda slot213=slot213:return213.apply(A,LOW,phase=slot213)))
        import jingtian215
        status('澹泊宁静田字房',lay62(jingtian215.cases(),lambda:jingtian215.apply(A,LOW)))
        import qiaoyue215
        status('西板桥坡折两栏、桥东登临台直阶及西角',lay62(qiaoyue215.CASES,lambda:qiaoyue215.apply(A,LOW)))
        import ritian214
        status('日天琳宇穿堂楼廊枋与瑞应宫双幡',ritian214.record(A,LOW,lay62,fresh62))
        import jy214
        status('鉴园楼南与坞西叠石',lay62(jy214.CASES,lambda:jy214.apply(A,LOW)))
        import bottles215
        status('谐奇趣东弧廊内栏十九瓶',lay62(bottles215.cases(),lambda:bottles215.apply(A,LOW)))
        import hanyuan215
        status('涵远斋前院东篱门和两道篱顶',lay62(hanyuan215.PANES,lambda:hanyuan215.apply(A,LOW)))
        import riverfit213
        status('二河闸与闸外东北弯',lay62(riverfit213.CASES,lambda:riverfit213.apply(A,LOW)))
        import xiyuan218
        status('天宇空明西偏院两横一折',lay62(xiyuan218.CASES,lambda:xiyuan218.apply(A,LOW)))
        import qushui216
        status('坐石临流',lay62(qushui216.cases(),lambda:qushui216.apply(A,LOW)))
        import riverfit214
        status('北外河东段与南岸折界',lay62(riverfit214.CASES,lambda:riverfit214.apply(A,LOW)))
        import hanbedtop197
        status('澄怀园两湖水面和七处过水口',lay62(hanbedtop197.CASES,lambda:hanbedtop197.apply(A,LOW)))
        import tianxin201
        status('天心水面东汊北口小桥与石桥东岸接坡',lay62([
            ('qichun', '天心水面东汊北口小桥', 3568, 2836),
            ('qichun', '天心水面东南石拱桥', 3599, 2850),
        ],lambda:tianxin201.apply(A,LOW)))
        import songyuan215
        status(songyuan215.NAME,lay62(songyuan215.CASES,lambda:songyuan215.apply(A,LOW)))
        import fold214
        for slot214, case214 in enumerate(fold214.CASES):
            status(case214[1],lay62([case214],lambda slot214=slot214:fold214.apply(A,LOW,phase=slot214)))
        import qin216
        status('夹镜鸣琴南面两短跨及两角坐凳框',lay62(qin216.CASES,lambda:qin216.apply(A,LOW)))
        import anyou215
        status('安佑宫两端匣案与乐架旁小座',lay62(anyou215.CASES,lambda:anyou215.apply(A,LOW)))
        import dh215
        status('澹怀堂众乐亭廊庑',lay62(dh215.CASES,lambda:dh215.apply(A,LOW)))
        import wings216
        status('五竹亭东西长廊门肩与折台',lay62(wings216.cases(),lambda:wings216.apply(A,LOW)))
        import duojia216
        status('多稼如云东小殿西接廊、前檐及东院南短廊',lay62(duojia216.PANES,lambda:duojia216.apply(A,LOW)))
        import passage219
        status('松风萝月夹岸东界',lay62(passage219.CASES219,lambda:passage219.apply(A,LOW)))
        import lvyin216
        status(lvyin216.NAME,lay62(lvyin216.CASES,lambda:lvyin216.apply(A,LOW)))
        import zao215
        for slot215, case215 in enumerate(zao215.CASES):
            status(case215[1],lay62([case215],lambda slot215=slot215:zao215.apply(A,LOW,phase=slot215)))
        import zibi217
        status('紫碧山房东楼南短屋与折廊',lay62(zibi217.cases(),lambda:zibi217.apply(A,LOW)))
        import peidian217
        status('广育宫两配殿墙脚与瓦下收沿',peidian217.capture(A,LOW,lay62,fresh62))
        import ping216
        status('正大光明殿景泰蓝大瓶',lay62(ping216.CASES,lambda:ping216.apply(A,LOW)))
        import sl216
        status('狮子林占峰亭前后叠石与西岔',lay62(sl216.CASES,lambda:sl216.apply(A,LOW)))
        import mitres217
        status('山顶八角亭',mitres217.lay62(A,LOW,fresh62))
        import dongyuan217
        status('天宇空明清旷楼南横墙',lay62(dongyuan217.CASES,lambda:dongyuan217.apply(A,LOW)))
        import outlet215
        status('东墙外合水东北行及水北折界',lay62(outlet215.CASES,lambda:outlet215.apply(A,LOW)))
        import passage220
        status('长春园宫门第一进两侧角门与值院后界',lay62(passage220.CASES220,lambda:passage220.apply(A,LOW)))
        import shan217
        status('水木明瑟南檐两次间槛窗',lay62(shan217.CASES,lambda:shan217.apply(A,LOW)))
        import pendants218
        status('南面三券与花柱',lay62(pendants218.cases(),lambda:pendants218.apply(A,LOW)))
        import field216
        status('东门桥外两片曲折田塍和中围北口',lay62(field216.CASES,lambda:field216.apply(A,LOW)))
        import chengxi202
        status('澄心堂南阶夹石、抱厦台明及东套内檐',lay62([
            ('qichun', '澄心堂南抱厦', 2844, 3392),
            ('qichun', '澄心堂南阶至东套文石', 2844, 3423),
            ('qichun', '澄心堂两翼及北折敞轩', 2874, 3380),
            ('qichun', '澄心堂两翼及北折敞轩', 2905, 3380),
            ('qichun', '澄心堂两翼及北折敞轩', 2905, 3349),
            ('qichun', '澄心堂南阶至东套文石', 2875, 3411),
            ('qichun', '澄心堂南阶至东套文石', 2906, 3411),
            ('qichun', '澄心堂南阶至东套文石', 2936, 3380),
            ('qichun', '湛清轩', 3084, 3092),
        ],lambda:chengxi202.apply(A,LOW)))
        import yinyu203
        status('戏园东横屋与吟玉轩北山游廊东侧间',lay62([
            ('qichun', '看戏殿东三间横屋与折廊', 3464, 2429),
            ('qichun', '戏园东廊桥西五间横屋', 3495, 2429),
            ('qichun', '吟玉轩北山游廊东侧间', 3471, 2460),
        ],lambda:yinyu203.apply(A,LOW)))
        import gongtai217
        status(gongtai217.NAME,lay62(gongtai217.CASES,lambda:gongtai217.apply(A,LOW)))
        import deshu216
        for slot216, case216 in enumerate(deshu216.CASES):
            status(case216[1],lay62([case216],lambda slot216=slot216:deshu216.apply(A,LOW,phase=slot216)))
        import lotus218
        status('饮练长虹亭',lay62(lotus218.cases(),lambda:lotus218.apply(A,LOW)))
        import peng218
        status('蓬岛瑶台正殿南槛墙、北门旁扇及御座两侧透隔',lay62(peng218.CASES,lambda:peng218.apply(A,LOW)))
        import hy217
        status('海岳开襟西屋腰枋与四埠石边',lay62(hy217.CASES,lambda:hy217.apply(A,LOW)))
        import ruizhu218
        status('蕊珠宫小屋收墙和配殿南山面',lay62(ruizhu218.PANES,lambda:ruizhu218.apply(A,LOW)))
        import passage221
        status('大船坞北岸长房阶前与短墙脚',lay62(passage221.CASES221,lambda:passage221.apply(A,LOW)))
        import zhaomen218
        status(zhaomen218.NAME,lay62(zhaomen218.CASES,lambda:zhaomen218.apply(A,LOW)))
        import tongyuan217
        for slot217, case217 in enumerate(tongyuan217.CASES):
            status(case217[1],lay62([case217],lambda slot217=slot217:tongyuan217.apply(A,LOW,phase=slot217)))
        import spring219
        status('互妙楼东廊外水口叠石',lay62(spring219.cases(),lambda:spring219.apply(A,LOW)))
        import feng219
        status('两峰插云亭方盖、重檐格心及柱间挂落',feng219.place(A,LOW,lay62,fresh62))
        import field218
        status('含经堂北两区方圆花砖场边基',lay62(field218.CASES,lambda:field218.apply(A,LOW)))
        import towerlip219
        status('两塔鱼纹框上沿与角口',lay62(towerlip219.cases(),lambda:towerlip219.apply(A,LOW)))
        import caizhi219
        status('采芝径西崖跌泉',lay62(caizhi219.PANES,lambda:caizhi219.apply(A,LOW)))
        import field217
        status('大东门外两田南塍、方围南口与过街楼对街东界',lay62(field217.CASES,lambda:field217.apply(A,LOW)))
        import passage222
        status('大北门边洞转角与东耳房檐前石',lay62(passage222.CASES222,lambda:passage222.apply(A,LOW)))
        import westbay220
        status('北街西列背巷配房',lay62(westbay220.cases(),lambda:westbay220.apply(A,LOW)))
        import yanyu219
        status('爱山楼、翠交轩与两厢门窗上枋',yanyu219.record(A,LOW,lay62,fresh62))
        import yuntrim204
        status('云漪馆后山横垣与四格廊屋',lay62(yuntrim204.CASES,lambda:yuntrim204.apply(A,LOW)))
        import qy218
        status('蒨园门殿水台东岸与垂花门内枋',lay62(qy218.CASES,lambda:qy218.apply(A,LOW)))
        import qianchui219
        status(qianchui219.NAME,lay62(qianchui219.CASES,lambda:qianchui219.apply(A,LOW)))
        import shaomen218
        for slot218, case218 in enumerate(shaomen218.CASES):
            status(case218[1],lay62([case218],lambda slot218=slot218:shaomen218.apply(A,LOW,phase=slot218)))
        import lan220
        status('观澜堂后卷佛堂西界与南口夹间',lay62(lan220.CASES,lambda:lan220.apply(A,LOW)))
        import yl219
        status('玉玲珑馆后殿西转廊与朝晖亭弧墙两端',lay62(yl219.CASES,lambda:yl219.apply(A,LOW)))
        import fangtoe220
        status('方河西北角瓶栏下接岸石',lay62(fangtoe220.cases(),lambda:fangtoe220.apply(A,LOW)))
        import xiufeng220
        status('西峰秀色',lay62(xiufeng220.PANES,lambda:xiufeng220.apply(A,LOW)))
        import river218
        status('近春园北横河、东邻两汊及三处短跨',lay62(river218.CASES,lambda:river218.apply(A,LOW)))
        import passage223
        status('涌金桥券脚与南阶接石路',lay62(passage223.CASES223,lambda:passage223.apply(A,LOW)))
        import fuyuan220
        status(fuyuan220.NAME,lay62(fuyuan220.CASES,lambda:fuyuan220.apply(A,LOW)))
        import peach221
        for part221, case221 in enumerate(peach221.CASES):
            status(case221[1],lay62([case221],lambda:peach221.apply(A,LOW,part=part221)))
        import shecourt220
        status('舍卫城东路西垣中口挑檐',lay62(shecourt220.CASES,lambda:shecourt220.apply(A,LOW)))
        import fangflank221
        status('画街双坊兽座下收侧脚',lay62(fangflank221.cases(),lambda:fangflank221.apply(A,LOW)))
        import biyun221
        status('碧云楼东折廊台栏接集瑞亭',lay62(biyun221.PANES,lambda:biyun221.apply(A,LOW)))
        import hanhill198
        status('澄怀园内外十一段山冈与水洲',lay62(hanhill198.CASES,lambda:hanhill198.apply(A,LOW)))
        import hanwall199
        status('从运料门外折界补至澄怀园东墙',lay62(hanwall199.CASES,lambda:hanwall199.apply(A,LOW)))
        import hantrail200
        status('扇面湖夹堤越冈至澄怀园东墙',lay62(hantrail200.CASES,lambda:hantrail200.apply(A,LOW)))
        import hanbooktop201
        status('北二所和藤花书屋',lay62(hanbooktop201.CASES,lambda:hanbooktop201.apply(A,LOW)))
        import hanbeam202
        status('北一所、近光楼与五间游廊',lay62(hanbeam202.CASES,lambda:hanbeam202.apply(A,LOW)))
        import hanyard203
        status('东北三组住宅和中间夹院',lay62(hanyard203.CASES,lambda:hanyard203.apply(A,LOW)))
        import hanrecordtop204
        status('实录馆与前后两所',lay62(hanrecordtop204.CASES,lambda:hanrecordtop204.apply(A,LOW)))
        import hankeep205
        status('东墙内值房和偏院',lay62(hankeep205.CASES,lambda:hankeep205.apply(A,LOW)))
        import hanroomstop206
        status('中一所、中二所和三间老屋',lay62(hanroomstop206.CASES,lambda:hanroomstop206.apply(A,LOW)))
        import hancloud207
        status('东所、云坞与乐泉西舫',lay62(hancloud207.CASES,lambda:hancloud207.apply(A,LOW)))
        import hancart208
        status('西南两所和车轿房',lay62(hancart208.CASES,lambda:hancart208.apply(A,LOW)))
        import hangarden209
        status('庭园六丛竹、藤架、海棠与井栏',lay62(hangarden209.CASES,lambda:hangarden209.apply(A,LOW)))
        import hanstone210
        status('见山台、药坡与洗砚池',lay62(hanstone210.CASES,lambda:hanstone210.apply(A,LOW)))
        import hanpond211
        status('东峰下的乐泉、乐池与护栏',lay62(hanpond211.CASES,lambda:hanpond211.apply(A,LOW)))
        import hanlane212
        status('沿湖串连两岸与各院的行路',lay62(hanlane212.CASES,lambda:hanlane212.apply(A,LOW)))
        # 合稿新增的观水法、山冈与沉桥按实高记录，逐格匹配。
        def lay69(cases,lay):
            panes=[(zone,label,max(0,x-15),max(0,z-15),A[max(0,z-15):z+16,54-LOW:132-LOW,max(0,x-15):x+16])for zone,label,x,z in cases]
            old=[view.copy() for _,_,_,_,view in panes]
            result=lay()
            for (zone,label,x0,z0,view),pre in zip(panes,old):
                dz,dy,dx=np.where(view!=pre)
                assert dx.size,label
                after=np.column_stack((dx+x0,dy+54,dz+z0,pre[dz,dy,dx],view[dz,dy,dx])).tolist()
                fresh62.append([zone,label,after])
            return result
        import chang205
        status('畅和堂后两翼与宫门两折',lay69([
            ('qichun', '畅和堂东北折屋', 2534, 3311),
            ('qichun', '畅和堂西北屋后出檐', 2468, 3314),
            ('qichun', '松路花龛', 2468, 3444),
            ('qichun', '畅和堂东廊南折屋', 2540, 3445),
        ],lambda:chang205.apply(A,LOW)))
        import siyi206
        status('四宜书屋前院灰棚',lay69([
            ('qichun', '四宜书屋前殿两翼山外灰棚', 2930, 2625),
            ('qichun', '四宜书屋前殿两翼山外灰棚', 3038, 2625),
            ('qichun', '四宜书屋两翼横房', 2961, 2625),
            ('qichun', '四宜书屋两翼横房', 3007, 2625),
            ('qichun', '四宜书屋配殿背院灰棚', 2940, 2652),
            ('qichun', '四宜书屋配殿背院灰棚', 3029, 2652),
            ('qichun', '四宜书屋垂花门西夹院灰棚', 2944, 2695),
            ('qichun', '四宜书屋垂花门东夹院灰棚', 3015, 2695),
            ('qichun', '四宜书屋东跨院南角灰棚', 3046, 2698),
        ],lambda:siyi206.apply(A,LOW)))
        import qichun207
        status('含德园西南水门拟额、云溪亭北临水阁',lay69([
            ('qichun', '清澄秋爽旧水门', 3071, 2543),
            ('qichun', '栖云阁', 3377, 2484),
        ],lambda:qichun207.apply(A,LOW)))
        watergate_labels.extend(qichun207.labels())
        import qichun208
        for j208, case208 in enumerate(qichun208.CASES):
            status(case208[1],lay69([case208],lambda j=j208:qichun208.apply(A,LOW,which=j)))
        import pingxi219
        status('平安院西墙小门',lay69(pingxi219.CASES,lambda:pingxi219.apply(A,LOW)))
        import cui221
        status('纳翠楼南小间接折廊及楼梯口',lay69(cui221.CASES,lambda:cui221.apply(A,LOW)))
        import shejoin220
        status('东路北院三小门沿既成门口',lay69(shejoin220.CASES,lambda:shejoin220.apply(A,LOW)))
        import sy220
        status('思永斋前殿阶肩、两翼廊窗与静便趣门阶',lay69(sy220.CASES,lambda:sy220.apply(A,LOW)))
        import qichun209
        for j209, case209 in enumerate(qichun209.CASES):
            status(case209[1],lay69([case209],lambda j=j209:qichun209.apply(A,LOW,which=j)))
        import river219
        status('近春园与东邻南界门桥、横河及曲水西尾',lay69(river219.CASES,lambda:river219.apply(A,LOW)))
        import passage224
        status('宝莲航接廊补桩与东阶收口',lay69(passage224.CASES224,lambda:passage224.apply(A,LOW)))
        import shende221
        status(shende221.NAME,lay69(shende221.CASES,lambda:shende221.apply(A,LOW)))
        import erlang220
        status('五福堂西耳院廊口与南墙、五福堂东耳院廊口与南墙',lay69(erlang220.CASES,lambda:erlang220.apply(A,LOW)))
        import shanjie222
        status('南街西列尽端两座三间房',lay69(shanjie222.cases(),lambda:shanjie222.apply(A,LOW)))
        import yun222
        status('东山腰方亭台心与三面围石',lay69(yun222.CASES,lambda:yun222.apply(A,LOW)))
        import jigu221
        status('文源阁内额、屏联及旧书厨',lay69(jigu221.CASES,lambda:jigu221.apply(A,LOW)))
        watergate_labels.extend(jigu221.labels())
        import hy221
        status('海岳开襟平座角下、前后穿堂檐架及南殿补棂',lay69(hy221.CASES,lambda:hy221.apply(A,LOW)))
        import qichun210
        for j210, case210 in enumerate(qichun210.CASES):
            status(case210[1],lay69([case210],lambda j=j210:qichun210.apply(A,LOW,which=j)))
        import haiframe222
        status('海晏堂西池双座花框与翼饰',lay69(haiframe222.cases(),lambda:haiframe222.apply(A,LOW)))
        import zibi222
        status('紫碧山房东廊夹石磴道',lay69(zibi222.PANES,lambda:zibi222.apply(A,LOW)))
        import river220
        status('绮春园东墙外横沟中段接水与短跨',lay69(river220.CASES,lambda:river220.apply(A,LOW)))
        import passage225
        status('宫门内三平桥中轴补御河铺底石',lay69(passage225.CASES225,lambda:passage225.apply(A,LOW)))
        import jiuzhou222
        status(jiuzhou222.NAME,lay69(jiuzhou222.CASES,lambda:jiuzhou222.apply(A,LOW)))
        import wan221
        status('山高水长北船坞东口过水桥、十字亭西小桥、十字亭东三孔板桥',lay69(wan221.CASES,lambda:wan221.apply(A,LOW)))
        import yuejoin223
        status('清净地与月地云居南岗两桥为同物',lay69(yuejoin223.CASES,lambda:yuejoin223.apply(A,LOW)))
        import ping223
        status('平湖秋月北桥横枨与托木',lay69(ping223.CASES,lambda:ping223.apply(A,LOW)))
        import anyoujoin222
        status('安佑宫两小桥东、西岸栏依原白石北栏接续',lay69(anyoujoin222.CASES,lambda:anyoujoin222.apply(A,LOW)))
        import ruyu222
        status('如园至对街界北复道与狮子林阁前鱼箱',lay69(ruyu222.CASES,lambda:ruyu222.apply(A,LOW)))
        import qichun211
        for j211, case211 in enumerate(qichun211.CASES):
            status(case211[1],lay69([case211],lambda j=j211:qichun211.apply(A,LOW,which=j)))
        import yuanqiao223
        status('万花阵南偏西桥与东桥护肩',lay69(yuanqiao223.cases(),lambda:yuanqiao223.apply(A,LOW)))
        import fish223
        status('鱼跃鸢飞北桥朱边下浅沿',lay69(fish223.PANES,lambda:fish223.apply(A,LOW)))
        import songbridge221
        status('松风萝月东临湖楼背汊短桥',lay69(songbridge221.CASES,lambda:songbridge221.apply(A,LOW)))
        import passage226
        status('鉴碧亭方岛驳岸',lay69(passage226.CASES226,lambda:passage226.apply(A,LOW)))
        import offices223
        status(offices223.NAME,lay69(offices223.CASES,lambda:offices223.apply(A,LOW)))
        import chun222
        status('静知春事佳、自远轩',lay69(chun222.CASES,lambda:chun222.apply(A,LOW)))
        import lian224
        status('濂溪乐处西北外河斜桥',lay69(lian224.CASES,lambda:lian224.apply(A,LOW)))
        import qin224
        status('聚远楼上层与东坡小瀑（可撤换）',lay69(qin224.CASES,lambda:qin224.apply(A,LOW)))
        import ritian223
        status('日天琳宇西南斜桥及东水口',ritian223.capture(lay69,fresh62,lambda:ritian223.apply(A,LOW)))
        import tong223
        status('长春园澹1木栏盖板及含经堂三处桥口',lay69(tong223.CASES,lambda:tong223.apply(A,LOW)))
        import qichun212
        for j212, case212 in enumerate(qichun212.CASES):
            status(case212[1],lay69([case212],lambda j=j212:qichun212.apply(A,LOW,which=j)))
        import guanshui224
        status('观水法白石五屏与斜门回篱',guanshui224.install(A,LOW,lay69,fresh62))
        import wenjoin224
        status('问津西南斜桥与濂溪乐处西北斜桥同位',lay69(wenjoin224.CASES,lambda:wenjoin224.apply(A,LOW)))
        import song222
        status('东溪扇形廊屋与接秀旧院三处陈设',lay69(song222.CASES,lambda:song222.apply(A,LOW)))
        import passage227
        status('弓形内河桥址两侧铺底及桩脚砖基',lay69(passage227.CASES227,lambda:passage227.apply(A,LOW)))
        import mingyu224
        status(mingyu224.NAME,lay69(mingyu224.CASES,lambda:mingyu224.apply(A,LOW)))
        import xing223
        status('杏花春馆东南木桥、杏花春馆西北木桥、杏花春馆南河桥',lay69(xing223.CASES,lambda:xing223.apply(A,LOW)))
        import men225
        status('绿油门与铁门对座抱框及上槛',lay69(men225.CASES,lambda:men225.apply(A,LOW)))
        import wan225
        status('接秀南口桩肩、南屏东桥转角及秀清村曲桥短枋',lay69(wan225.CASES,lambda:wan225.apply(A,LOW)))
        import houwu224
        status('西跨院后小屋与东厢外另一列库房',houwu224.capture(lay69,fresh62,lambda:houwu224.apply(A,LOW)))
        import fold224
        status('法慧寺两口折板及玉玲珑馆北堤桥肩',lay69(fold224.CASES,lambda:fold224.apply(A,LOW)))
        import qichun213
        for j213, case213 in enumerate(qichun213.CASES):
            status(case213[1],lay69([case213],lambda j=j213:qichun213.apply(A,LOW,which=j)))
        import fangqiao225
        status('方湖北沟石桥两岸放脚',lay69(fangqiao225.cases(),lambda:fangqiao225.apply(A,LOW)))
        import sanzhai225
        status('堂南与湖岸三处题名陈设',lay69(sanzhai225.PANES,lambda:sanzhai225.apply(A,LOW)))
        import huixin223
        status('水坞南口桥依同稿',lay69(huixin223.CASES,lambda:huixin223.apply(A,LOW)))
        import passage228
        status('文源阁门前石桥两端外撇',lay69(passage228.CASES228,lambda:passage228.apply(A,LOW)))
        import dong225
        status(dong225.NAME,lay69(dong225.CASES,lambda:dong225.apply(A,LOW)))
        import tan224
        status('坦坦荡荡东南木板桥及六处旧桥纵梁',lay69(tan224.CASES,lambda:tan224.apply(A,LOW)))
        import cross226
        status('若帆石桥四端护脚和北田短渡两岸承梁',lay69(cross226.CASES,lambda:cross226.apply(A,LOW)))
        import qu226
        status('曲院风荷西堤横桥',lay69(qu226.CASES,lambda:qu226.apply(A,LOW)))
        import bitong225
        status('书院东北斜桥与村庄房东北短桥',bitong225.capture(lay69,fresh62,lambda:bitong225.apply(A,LOW)))
        import fold225
        status('思永斋西南折板及畅和堂两桥',lay69(fold225.CASES,lambda:fold225.apply(A,LOW)))
        import qichun214
        for j214, case214 in enumerate(qichun214.CASES):
            status(case214[1],lay69([case214],lambda j=j214:qichun214.apply(A,LOW,which=j)))
        import haoqiao226
        status('四宜书屋两园及浩然亭东垣外桥',lay69(haoqiao226.cases(),lambda:haoqiao226.apply(A,LOW)))
        import zimen226
        status('西池横墙、水栅连至山肩',lay69(zimen226.CASES,lambda:zimen226.apply(A,LOW)))
        import chun224
        status('天心水面殿南两汊短桥',lay69(chun224.CASES,lambda:chun224.apply(A,LOW)))
        import folojoin229
        status('月地云居西河木板桥补板下承木，接西偏院至刘猛将军庙',lay69(folojoin229.CASES,lambda:folojoin229.apply(A,LOW)))
        import qing226
        status(qing226.NAME,lay69(qing226.CASES,lambda:qing226.apply(A,LOW)))
        import petal225
        status('镂月开云花石与松院',lay69(petal225.CASES,lambda:petal225.apply(A,LOW)))
        import listen227
        status('万方仙楼西窗廊榻与引见楼两翼四缝槅扇',lay69(listen227.CASES,lambda:listen227.apply(A,LOW)))
        import yin227
        status('夹镜鸣琴横眉、南屏亭臂端枋与活画舫篷窗挑托',lay69(yin227.CASES,lambda:yin227.apply(A,LOW)))
        import ztimber226
        status('中和堂前穿廊、迎晖殿宝座和后殿西间围床按同组实格复走',lay69(ztimber226.CASES,lambda:ztimber226.apply(A,LOW)))
        import fold226
        status('延清堂台明与散水',lay69(fold226.CASES,lambda:fold226.apply(A,LOW)))
        import qichun215
        for j215, case215 in enumerate(qichun215.CASES):
            status(case215[1],lay69([case215],lambda j=j215:qichun215.apply(A,LOW,which=j)))
        import shuangbi227
        status('大水法两翼照南墙回折',shuangbi227.install(A,LOW,lay62))
        import lian227
        status('濂溪南岸廊庙与舫首',lay69(lian227.PANES,lambda:lian227.apply(A,LOW)))
        import zilink225
        status('暗渠与西响水不改出水位置',lay69(zilink225.CASES,lambda:zilink225.apply(A,LOW)))
        import doujoin230
        status('多稼如云后墙与新檐相接',lay69(doujoin230.CASES,lambda:doujoin230.apply(A,LOW)))
        import chao227
        status(chao227.NAME,lay69(chao227.CASES,lambda:chao227.apply(A,LOW)))
        import shade226
        status('随安室及东套殿与藤影花丛',lay69(shade226.CASES,lambda:shade226.apply(A,LOW)))
        import zao228
        status('藻园履吉斋、溜琴亭与书屋后方池',zao228.register(lay62,A,LOW))
        import mi228
        status('藏密楼南牖与观澜堂石帮短栏',lay69(mi228.CASES,lambda:mi228.apply(A,LOW)))
        import xichang227
        status('同乐园看楼后场与永日堂、抱朴草堂',xichang227.capture(lay69,fresh62,lambda:xichang227.apply(A,LOW)))
        import fold227
        status('东厢阅案、鹤安斋题面与鉴园阶脚',lay69(fold227.CASES,lambda:fold227.apply(A,LOW)))
        import qichun216
        for j216, case216 in enumerate(qichun216.CASES):
            status(case216[1],lay69([case216],lambda j=j216:qichun216.apply(A,LOW,which=j)))
        import returns228
        status('远瀛观',lay69(returns228.cases(),lambda:returns228.apply(A,LOW)))
        import beilu228
        status('小匡庐内券与北路庭圃、水轩',lay69(beilu228.PANES,lambda:beilu228.apply(A,LOW)))
        import gong226
        status('东西转角朝房南沟两处平跨及挂甲屯平安园茶楼',lay69(gong226.CASES,lambda:gong226.apply(A,LOW)))
        import feiyunjoin231
        status('飞云轩两山同位四幅按一组挂设',lay69(feiyunjoin231.CASES,lambda:feiyunjoin231.apply(A,LOW)))
        import qin228
        status(qin228.NAME,lay69(qin228.CASES,lambda:qin228.apply(A,LOW)))
        import study227
        status('养素书屋、御兰芬及素心堂',lay69(study227.CASES,lambda:study227.apply(A,LOW)))
        import hui229
        status('汇芳书院南窗几席和翠照轩阶松',hui229.register(lay62,A,LOW))
        import mei229
        status('畅襟楼五诗楣幅与澄虚榭内幔',lay69(mei229.CASES,lambda:mei229.apply(A,LOW)))
        import kuoran228
        status('廓然大公西斋、楼窗与绮吟堂',kuoran228.capture(lay69,fresh62,lambda:kuoran228.apply(A,LOW)))
        import fold228
        status('长春园补记 R228',lay69(fold228.CASES,lambda:fold228.apply(A,LOW)))
        import zqichun217
        status('中和堂前穿廊、迎晖殿宝座和后殿西间围床按同组实格复走',lay69(zqichun217.CASES,lambda:zqichun217.apply(A,LOW)))
        import eastedge229
        status('方河东端两岸树行与沿石',lay69(eastedge229.cases(),lambda:eastedge229.apply(A,LOW)))
        import tinghua229
        status('静香屋、课农轩与玉兰堂花木',lay69(tinghua229.PANES,lambda:tinghua229.apply(A,LOW)))
        import ruo227
        status('耕云堂溪前石栏泊阶、碧澜亭绨几与清旷楼庭竹',lay69(ruo227.CASES,lambda:ruo227.apply(A,LOW)))
        import passage232
        status('西廊花台和水法、阁藏双卷、小香幢佛供',lay69(passage232.CASES232,lambda:passage232.apply(A,LOW)))
        import shou229
        status(shou229.NAME,lay69(shou229.CASES,lambda:shou229.apply(A,LOW)))
        import court228
        status('同道堂及同道堂戏台',lay69(court228.CASES,lambda:court228.apply(A,LOW)))
        import fo230
        status('日天琳宇两前楼内额联板与主像',fo230.register(lay62,A,LOW))
        import qing230
        status('澄虚榭南翼书格与案卷',lay69(qing230.CASES,lambda:qing230.apply(A,LOW)))
        import backstage229
        status('同乐园五间楼北廊与舍卫城湛然室后檐',backstage229.capture(lay69,fresh62,lambda:backstage229.apply(A,LOW)))
        import fxljoin229
        status('六间佛格端部退入原柜，灯座旁的柜板和矮墙已落实，按六处旧座实样各嵌两格',lay69(fxljoin229.CASES,lambda:fxljoin229.apply(A,LOW)))
        import qichun218
        for j218, case218 in enumerate(qichun218.CASES):
            status(case218[1],lay69([case218],lambda j=j218:qichun218.apply(A,LOW,which=j)))
        import detail230
        status('西弧廊与西角楼',lay69(detail230.cases(),lambda:detail230.apply(A,LOW)))
        import neiyan230
        status('北三间与岚镜舫内檐',lay69(neiyan230.PANES,lambda:neiyan230.apply(A,LOW)))
        import fu228
        status('文源阁北池双口及绕碑亭伏沟',lay69(fu228.CASES,lambda:fu228.apply(A,LOW)))
        import passage233
        status('泉石自娱西梢南窗与东三间北窗两短座',lay69(passage233.CASES233,lambda:passage233.apply(A,LOW)))
        import ting230
        status(ting230.NAME,lay69(ting230.CASES,lambda:ting230.apply(A,LOW)))
        import suite229
        status('九洲清晏西套殿',lay69(suite229.CASES,lambda:suite229.apply(A,LOW)))
        import yan231
        status('晏安殿内额与东起第二间改样',yan231.register(lay62,A,LOW))
        import fu231
        status('西北方亭楼西墙贴落',lay69(fu231.CASES,lambda:fu231.apply(A,LOW)))
        import sits230
        status('同乐园正楼两层檐柱、侧槛与多宝阁门内收扇',sits230.capture(lay69,fresh62,lambda:sits230.apply(A,LOW)))
        import fold230
        status('长春园补记 R230',lay69(fold230.CASES,lambda:fold230.apply(A,LOW)))
        import qichun219
        for j219, case219 in enumerate(qichun219.CASES):
            status(case219[1],lay69([case219],lambda j=j219:qichun219.apply(A,LOW,which=j)))
        import detail231
        status('阵心圆亭',lay69(detail231.cases(),lambda:detail231.apply(A,LOW)))
        import cunju231
        status('北村宅院拾遗',lay69(cunju231.PANES,lambda:cunju231.apply(A,LOW)))
        import tian229
        status('田西伏沟',lay69(tian229.CASES,lambda:tian229.apply(A,LOW)))
        import passage234
        status('含经堂东牌楼甬道与南库折道',lay69(passage234.CASES234,lambda:passage234.apply(A,LOW)))
        import noyat231
        status(noyat231.NAME,lay69(noyat231.CASES,lambda:noyat231.apply(A,LOW)))
        import leaf230
        status('同道堂北平台房及同道堂扮戏房',lay69(leaf230.CASES,lambda:leaf230.apply(A,LOW)))
        import lotus232
        status('洛伽胜境下层原像、同乐园正楼西梢书格与花神庙旧松',lotus232.register(lay62,A,LOW))
        import fu232
        status('深柳卷帘、两处石作与东岸台肩',lay69(fu232.CASES,lambda:fu232.apply(A,LOW)))
        import close231
        status('西穿堂回栏、清音阁三额、文源阁柱联与安佑宫龛雕',lay69([close231.CASES[0],(*close231.CASES[1][:2],1932,1321),(*close231.CASES[2][:2],1478,752),close231.CASES[3]],lambda:close231.apply(A,LOW)))
        watergate_labels.extend(close231.labels())
        import fold231
        status('长春园补记 R231',lay69(fold231.CASES,lambda:fold231.apply(A,LOW)))
        import qichun220
        for j220, case220 in enumerate(qichun220.CASES):
            status(case220[1],lay69([case220],lambda j=j220:qichun220.apply(A,LOW,which=j)))
        import detail232
        status('海晏堂两水车房及锡海台下二十窗',lay69(detail232.cases(),lambda:detail232.apply(A,LOW)))
        import shuzhai232
        status('北面斋隔双匣、庵内供案与村北汲具',lay69(shuzhai232.PANES,lambda:shuzhai232.apply(A,LOW)))
        import lan230
        status('长岛钟亭、田字房西南桥北岸棚屋与水阶、近春园南横水西段和东邻西汊',lay69(lan230.CASES,lambda:lan230.apply(A,LOW)))
        import passage235
        status('线法山门础、六角亭接石与南垣门框',lay69(passage235.CASES235,lambda:passage235.apply(A,LOW)))
        jsonout(CACHE/'edge62-objects.json',fresh62)
        jsonout(CACHE/'edge66-real.json',bank66)
        import threshold66
        extra66=threshold66.apply(A,LOW)
        jsonout(CACHE/'extra66.json',extra66)
        status('墙门接路及草缝收肩',len(extra66),sum(map(len,extra66.values())))
        import finish69
        status('湖床、檐口与瓦陇',finish69.apply(A,LOW,CACHE,check))
    marks=adjust(A,m)
    jsonout(folder/'visits.json',marks)
    plaques=[v for name in zones for v in data(name).get('labels',[])]+watergate_labels
    order=ROOT/'data/plaques-order.json'
    if order.exists():
        seen={tuple(q[:3]):j for j,q in enumerate(json.loads(order.read_text('utf8')))}
        actual={tuple(q[:3]):q for q in plaques}
        # 故宫书00004168中含德园门三间南北列，仍承原匾号，改挂西面明间。
        old_hande,new_hande=(3144,74,2480),(3136,74,2476)
        if old_hande in seen and new_hande in actual:
            assert old_hande not in actual and new_hande not in seen
            assert ''.join(actual[new_hande][3])=='含德園'
            assert json.loads(order.read_text('utf8'))[seen[old_hande]][3]=='含德園'
            seen[new_hande]=seen.pop(old_hande)
        assert len(actual)==len(plaques) and seen.keys()<=actual.keys(),('旧匾位置变化',seen.keys()-actual.keys())
        plaques.sort(key=lambda q:seen.get(tuple(q[:3]),len(seen)))
    jsonout(folder/'plaques.json',plaques)
    jsonout(folder/'zones.json',[{k:v for k,v in data(name).items() if k in ('key','bounds','marks','count','filled','labels')} for name in zones])
    status('校核游览点',len(marks),[v for v in marks if v[4]>3])
    total=save_volume(A,folder)
    jsonout(folder/'model.json',dict(zones=zones,treeCount=trees,grassCount=small,farm=count,corrections=stats,bytes=total))
    status('缓存完成',total)
if __name__=='__main__':build(['enclosure',*ZONES],plants='bare' not in sys.argv)
