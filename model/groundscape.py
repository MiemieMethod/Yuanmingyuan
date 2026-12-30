"""将水系、连续低冈及建筑所需的平地放到同一地形上。高度为推拟。
平面资料 151、576 页 8 至 11、579 页 2 至 4、581 页 1 至 4。
园内岗阜高差参 581 页 1 的约十米；原地表、院基与宫墙来自分区。
"""
from pathlib import Path
import json
import numpy as np
import cv2
from voxel import P
from stage import CACHE,ROOT
D=Path(__file__).resolve().parent/'data/relief60'

def ramp(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def distance(m):
    return cv2.distanceTransform(np.asarray(m,'uint8'),cv2.DIST_L2,5)
def banks(shape):
    ridge=np.zeros(shape,'f')
    rows=json.loads((D/'shoulders.json').read_text('utf8'))
    for name,book,riseWidth,lift,trace in rows:
        if (ROOT/'PAUSE').exists():raise InterruptedError()
        pts=np.array([P(*c)for c in trace],'i')
        x,z=np.maximum(0,np.min(pts,0)-riseWidth-1)
        X,Z=np.minimum(shape[::-1],np.max(pts,0)+riseWidth+2)
        core=np.ones((Z-z,X-x),'u1')
        cv2.polylines(core,[(pts-[x,z]).astype('i')],False,0,1,cv2.LINE_8)
        d=distance(core)
        v=lift*ramp(1-d/riseWidth)
        # 低坡在岔脊间相接。走向交会时高度取高侧，坡脚圆接。
        q=ridge[z:Z,x:X]
        vmax=np.maximum(q,v)
        s=np.minimum(q,v)
        q[:]=vmax+np.minimum(.56,s*.14)*ramp(1-(vmax-s)/2.7)
    return ridge
def links(shape):
    rows=json.loads((D/'approaches.json').read_text('utf8'))
    road=np.zeros(shape,'u1')
    for r in rows:
        if r.get("hand"):continue
        # 每步均为正交相邻的立足点，不用对角上的两块草角算连通。
        # 铺面中线与脚步可在道路宽度内错开。南大桥和西河桥外循半级绕开柱脚和土台角。
        line=np.array(r.get('paving',r['line']),np.int32)
        assert np.all(np.abs(np.diff(line,axis=0)).sum(axis=1)==1)
        w=r['width']
        if not r['n'] and min(r['ends'])>=7 and r['rise']<1 and r['steps']<11:w=5
        cv2.polylines(road,[line],False,6 if r['hard'] else 3,w-1,cv2.LINE_8)
    return road
def fieldways(A,low):
    """对照图示田埂、山口与水岸安排便道。只换干岸上等高的草土表皮，保留树、庄稼、水圳和已铺台阶。"""
    from blockstates import sid,NAME
    from collections import Counter
    rows=json.loads((D/'fieldways.json').read_text('utf8'))
    # 线长按实地绕行取。图上没有给出材质与确切宽度，依丘麓、田边、院内三类分别取材。
    with np.load(CACHE/'regrade.npz')as p:
        h=p['after'];wet=p['wet'];lane=p['lanes']
    with np.load(CACHE/'bank-fringe.npz')as p:
        shape=p['built']
    colors={'岸':['packed_mud']*5+['coarse_dirt']*2+['gravel']*2,
            '田':['coarse_dirt']*6+['packed_mud']*2+['gravel'],
            '院':['andesite']*6+['gravel']*2+['polished_andesite']}
    patch={};info=[]
    dry={'grass_block','moss_block','dirt','rooted_dirt'}
    # 只将既有山坡便道中心孤立的一格野花草移到同高草地，保留每一株和原来的地面高度。
    herbs={'grass','fern','dandelion','poppy','blue_orchid','white_tulip','oxeye_daisy','lily_of_the_valley'}
    field=set()
    def flower(x,y,z):
        plant=NAME[A[z,y+1-low,x]]
        if plant not in herbs:return False
        for dist in range(2,9):
            rim=[(i,j) for i in range(-dist,dist+1)for j in range(-dist,dist+1)
                 if max(abs(i),abs(j))==dist and i*i+j*j<=72]
            for dz,dx in sorted(rim,key=lambda p:p[0]*p[0]+p[1]*p[1]):
                a,c=x+dx,z+dz
                if (a,c)in field or wet[c,a]or shape[c,a]or lane[c,a]or h[c,a]!=y:continue
                if NAME[A[c,y-low,a]]!='grass_block' or A[c,y-low+1,a]or A[c,y-low+2,a]:continue
                A[c,y-low+1,a]=A[z,y-low+1,x]
                A[z,y-low+1,x]=sid('air')
                moved.append([int(x),int(z),int(y),int(a),int(c),plant])
                return True
        return False
    for name,ref,size,trace,palette in rows:
        for (x,z),(u,v)in zip(trace,trace[1:]):
            m=max(abs(u-x),abs(v-z))
            for j in range(m+1):
                xx=x+round((u-x)*j/m);zz=z+round((v-z)*j/m)
                for a in range(xx-size-1,xx+size+2):
                    for c in range(zz-size-1,zz+size+2):field.add((a,c))
    moved=[]
    for no,(name,ref,size,trace,palette) in enumerate(rows,1):
        points=np.array(trace,'i4')
        a,b=points.min(0)-4;c,d=points.max(0)+5
        art=np.zeros((d-b,c-a),'uint8')
        cv2.polylines(art,[(points-[a,b]).astype('i4')],False,1,2*size,cv2.LINE_8)
        iz,ix=np.nonzero(art)
        hold=Counter();pave=Counter()
        for u,v in zip(ix,iz):
            x=a+int(u);z=b+int(v);y=int(h[z,x])
            if (x,z)in patch:continue
            if wet[z,x] or shape[z,x] or lane[z,x] or not 66<=y<=74:
                hold['范围']+=1;continue
            prev=NAME[A[z,y-low,x]];top=NAME[A[z,y+1-low,x]]
            if prev not in dry:hold[prev]+=1;continue
            if NAME[A[z,y-1-low,x]]not in ('dirt','stone','tuff','andesite','coarse_dirt','grass_block'):
                hold['底土']+=1;continue
            if A[z,y+2-low,x] or top!='air' and (no not in (1,2,6,8,12,14,18,24,26)or not flower(x,y,z)):
                hold['上覆'+top]+=1;continue
            lut=colors[palette];ix0=(int(x)*10193+int(z)*7043+int(x)*int(z)*13)
            new=lut[(ix0^(ix0>>7))%len(lut)]
            A[z,y-low,x]=sid(new)
            patch[int(x),int(z)]=[int(x),y,int(z),prev,new,no]
            pave[new]+=1
        info.append([no,name,ref,palette,sum(pave.values()),dict(hold)])
    proof=dict(segments=info,plants=moved,columns=list(patch.values()))
    (CACHE/'fieldways-audit.json').write_text(json.dumps(proof,ensure_ascii=False,separators=(',',':')),'utf8')
    return len(rows),len(patch),len(moved),Counter(q[3]for q in patch.values())

def tread(A,low):
    """据双向碰撞检测实测中心地面。局部半砖与石踏只许覆盖已逐列登记的铺面。"""
    from blockstates import sid,NAME
    seq=json.loads((D/'steps.json').read_text('utf8'))
    edits=[]
    for x,z,h,v,patch,edge in seq:
        for y,old,new in patch:
            found=int(A[z,y-low,x])
            if found!=old:raise ValueError(('桥路地面变动，须复核',x,y,z,NAME[found],NAME[old],NAME[new]))
            edits.append((x,y,z,new))
    # 四宜书屋横廊东段第三开间。地样未标细部踏步，顺廊面将两面各接三级宽一蹬。
    for x,face in ((2509,'east'),(2515,'west')):
        for z in range(439,442):
            assert NAME[A[z,68-low,x]] in ('grass_block','stone','stone_bricks','andesite','smooth_stone','polished_andesite')
            assert not A[z,69-low,x] and not A[z,70-low,x]
            edits.append((x,68,z,sid('andesite')))
            edits.append((x,69,z,sid('stone_brick_stairs[facing='+face+']')))
    # 福海南横屋，原站位在 Y70。石踏后铺，保留原坡面和东西高差。
    assert NAME[A[1938,68-low,3288]]in ('grass_block','coarse_dirt','stone','moss_block','dirt')
    assert NAME[A[1938,69-low,3288]]in ('air','grass')
    assert all(NAME[A[1938,69-low,x]]in ('grass_block','coarse_dirt','stone','moss_block','dirt')for x in (3289,3290))
    edits.append((3288,69,1938,sid('andesite_slab')))
    # 濂溪乐处两道沿岸便阶。阶脚原有草土高于旧设踏面，依实际标高铺在最外一层。
    for xx,yy,zz,face in ((948,67,851,'east'),(952,68,851,'east'),(940,68,905,'west'),(942,67,905,'west')):
        for j in range(zz-1,zz+2):
            assert NAME[A[j,yy-low,xx]]in ('grass_block','gravel','coarse_dirt','stone','andesite','dirt','tuff','moss_block'),(xx,yy,j,NAME[A[j,yy-low,xx]])
            assert NAME[A[j,yy+1-low,xx]]in ('air','grass'),(xx,yy,j,NAME[A[j,yy+1-low,xx]])
            edits.append((xx,yy,j,sid('andesite_stairs[facing='+face+']')))
    assert len(set((x,y,z)for x,y,z,i in edits))==len(edits)
    for x,y,z,new in edits:A[z,y-low,x]=new
    # 新岸两处坡口。两列并行，保持前后净空与下面的土基。
    for x,y,z in [(2582,67,730),(2583,67,730),(2581,68,734),(2581,68,735)]:
        assert NAME[A[z,y-low,x]] in ('coarse_dirt','packed_mud','gravel'),(x,y,z,NAME[A[z,y-low,x]])
        assert not A[z,y+1-low,x] and not A[z,y+2-low,x]
        A[z,y-low,x]=sid('andesite_slab')
    from roadgrade import adapt,flagstones
    adapt(A,low)
    print("杏花东桥接山脚",flagstones(A,low),flush=True)
    print('山脚和畦路',fieldways(A,low),flush=True)
    # 依据已验步的原岸和土路落差铺两到三格宽半砖踏步，避开已有整级与挂牌脚位。
    # 如园南墙外夹道跨横沟。北岸原干地让出两格净空，顺梁下走，不剪梁、不拆墙。
    rows=json.loads((D/'ru-bank67.json').read_text('utf8'))
    assert len(rows)==57
    for x,z,soil,face in rows:
        assert 4719<=x<=4737 and 2246<=z<=2248
        assert [NAME[s] for s in A[z,67-low:70-low,x]]==['dirt',soil,'air'],(x,z,soil,face)
        A[z,67-low,x]=sid(face)
        A[z,68-low,x]=sid('air')
    shoulders=json.loads((D/'shoulders67.json').read_text('utf8'))
    seen=set()
    for edge in shoulders:
        for x,y,z,material,plant,cap in edge['steps']:
            assert (x,z)not in seen and cap in ('andesite_slab','stone_brick_slab')
            actual=[NAME[k] for k in A[z,y-1-low:y+3-low,x]]
            assert actual==[material,plant,'air','air'],(edge['place'],x,y,z,material,actual)
            seen.add((x,z))
            A[z,y-low,x]=sid(cap)
    print('门前与桥岸短踏',len(shoulders),len(seen),flush=True)
    # 新接岸路仅在实测的坡脚施踏。元光门岸边保留浅坳，二级接天然石。
    wave=[]
    for x,z,sub in ((1777,2275,'tuff'),(1779,2275,'stone'),(1778,2276,'grass_block'),(1779,2276,'grass_block')):
        wave.append((x,68,z,sub,'andesite_slab'))
    wave.extend([(3296,68,535,'grass_block','grass_block')])
    wave.extend((3380,69,z,'grass_block','andesite_slab') for z in range(619,622))
    wave.extend((x,68,z,'grass_block','andesite_slab') for x in (3339,3342) for z in (267,268))
    wave.extend((2688,69,z,'grass_block','stone_brick_slab') for z in (2882,2886))
    for x,y,z,sub,cap in wave:
        actual=[NAME[k] for k in A[z,y-1-low:y+3-low,x]]
        assert actual==[sub,'air','air','air'],('五十八轮桥岸',x,y,z,actual)
        if cap=='grass_block':A[z,y-1-low,x]=sid('dirt')
        A[z,y-low,x]=sid(cap)
    print('五十八轮岸路',len(wave),flush=True)
    # 五十八轮。分开记录山脚踏石、岸坡连阶和叠石与旧路重叠处的收面。
    # 只在地表原高、原种类与两格净空均吻合时落方块。
    for name in ('shoulders68','climbs68','shoulders69','shoulders70'):
        edges=json.loads((D/(name+'.json')).read_text('utf8'))
        cnt=0
        for rec in edges:
            for x,y,z,sub,plant,cap in rec['steps']:
                assert (x,z)not in seen and (cap in ('andesite_slab','stone_brick_slab') or (name=='shoulders70' and cap in ('stone_slab','polished_andesite_slab')) or cap in ['andesite_stairs[facing='+s+']' for s in ('east','west','south','north')])
                found=[NAME[k]for k in A[z,y-1-low:y+3-low,x]]
                assert found==[sub,plant,'air','air'],(name,rec['g'],x,y,z,found,sub,plant)
                if sub=='grass_block' and 'stairs' in cap:A[z,y-1-low,x]=sid('dirt')
                seen.add((x,z));cnt+=1
                A[z,y-low,x]=sid(cap)
        print(name,len(edges),cnt,flush=True)
    # 日天琳宇西前楼叠石西端侵入西河桥东岸小径。其余山石不动，只削低石脚半格。
    assert [NAME[k]for k in A[986,68-low:72-low,592]]==['grass_block','andesite','air','air']
    A[986,68-low,592]=sid('andesite')
    A[986,69-low,592]=sid('andesite_slab')
    return len(edits)

def apply_links(g,paths,wet,occ,foot,field,pasture,boundary):
    paving=links(paths.shape)
    link=paving>0
    # 不替换院内手铺甬路，不动墙基、水边石脚、建筑踏跺、耕作地。
    keep=wet|(occ!=0)|(foot!=0)|(field!=0)|(pasture!=0)|(boundary!=0)|(paths!=0)
    # 水关在整园合成末尾安放，通用占地数据不含它。以逐格岸脚保护其独立坡道。
    from village_gate import _geometry as village_geometry
    x,y,z=np.array(list(village_geometry().blocks),'i4').T
    keep[z,x]=True
    paving[keep]=0
    use=paving!=0
    paths[use]=paving[use]
    g['joins']=paving
    g['lane']=np.minimum(g['lane'],distance(~link).astype('i4')).astype('u1')
    g['rock'][use]=False
    y,x=np.nonzero(use)
    report=dict(whole=int(link.sum()),new=len(x),held=int(np.sum(keep&link)),water=int(np.sum(use&wet)),withinBuilding=int(np.sum(use&(foot!=0))))
    print('接岸路',report,flush=True)
    (CACHE/'approach-work.json').write_text(json.dumps(report,ensure_ascii=False),'utf8')
    np.savez_compressed(CACHE/'patch.npz',x=x.astype('u2'),z=y.astype('u2'),h=g['height'][y,x],p=paving[y,x])

def east_gardens(terr,offset,paths,anchors,zone,exclusion,inland,route):
    # 586 第122–123页，长春园外环南低北高，中心山丘小而分散。
    # 第126–128页，绮春园多园并入，以水面为联络，缓丘尺度随各小园。
    from enclosure import CCY,QCY
    for name,loop in (('长春',CCY),('绮春',QCY)):
        ring=np.array([P(*p)for p in loop],'i')
        x,z=ring.min(0);u,v=ring.max(0)+1
        x-=2;z-=2;u+=2;v+=2
        layer=np.s_[z:v,x:u]
        frame=np.zeros((v-z,u-x),'u1')
        cv2.fillPoly(frame,[(ring-[x,z]).astype('i4')],1)
        Y,X=np.ogrid[z:v,x:u];Y=Y.astype('f');X=X.astype('f')
        origin=terr[layer]+offset[layer]
        frameRamp=ramp(distance(frame)/27)
        bank=ramp((route[layer]-2.5)/22)*ramp((inland[layer]-3)/20)
        pathRamp=ramp((distance(paths[layer]==0)+.4)/17)
        keep=~(zone[layer]&~anchors[layer]&~exclusion[layer])
        if name=='长春':
            north=ramp((1990-Y)/1170.)
            middle=np.exp(-.77*(((X-4240)/526.)**4+((Y-1350)/431.)**4))
            strength=1.025+.05*north-middle*.42-(1-north)*.17
            broad=1.78*north-.22-.58*middle
        else:
            strength=.80+.085*np.sin((X-2250)/152)*np.cos((Y-2150)/165)
            # 水从西北来而向东出，按分岛保留高低帮，不令谷地形成贯穿全园的长脊。
            broad=.45*ramp((3580-X)/1266.)+.32*np.cos((Y-2100)/140.)
        move=(np.maximum(0,origin-68)*(strength-1)+broad*bank*pathRamp)*frameRamp
        move[keep]=0
        offset[layer]+=move

def historic_relief(terr,oldoffset,paths,anchors,zone,exclusion,inland,n,route):
    # 《圆明园格局详解》文件 110–113 页，图 5-1 转引高程及水流分析。
    # 园界控制加局部岸线配准。色带只给缓变相对量，不把数码图当成同期实测。
    with np.load(D/'basin.npz')as f:
        r=f['rise'].astype('f')/20
        b=f['cover'].astype('f')/253
    H,W=r.shape[0]*4,r.shape[1]*4
    layer=np.s_[:H,:W]
    high=cv2.resize(r,(W,H),interpolation=cv2.INTER_CUBIC)
    weight=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)
    # 主园界收口。长春园、绮春园在图幅外，仍以分图和两园所述地势为依据。
    edge=np.array([P(*p)for p in [(72,311),(546,317),(918.25,323),(914,402),(914,478),(912.5,599),(911.5,749),(911,796),(597,792),(594,922),(407,919),(148,913),(82,911),(72,911)]],'i4')
    scope=np.zeros((H,W),'u1');cv2.fillPoly(scope,[edge],1)
    ok=(scope>0)&zone[layer]&~exclusion[layer]&~anchors[layer]
    lane=distance(paths[layer]==0)
    # 人行与沟岸处留低口，陆上高地不因屋面投影或树木被识别成山。
    base=np.maximum(0,high-.86)
    relative=np.maximum(0,base*2.02)*np.clip(1+.064*n[layer],.90,1.075)
    relative+=np.clip(high-.8,-.7,.38)
    gain=ramp((route[layer]-1.9)/27.0)*ramp((inland[layer]-3.)/23)*ramp((lane+.65)/17.5)
    # 俯观图对河岸偏移常有十数格。将相邻坡肩及前版的细起伏并入，峰脊以色带为主。
    previous=terr[layer]+oldoffset[layer]
    target=68+relative*gain
    q=.80*np.clip(weight*1.55,0,1)*ramp(distance(scope)/16)*ramp((inland[layer]-3)/13)*ramp((route[layer]-2)/19)
    q[~ok]=0
    adjusted=(target-previous)*q
    oldoffset[layer]+=adjusted
    return int(np.count_nonzero(q>.35))

def mapped588(terr,q,route,zone,wet,exclusion,inland,paths,n,field):
    """图录588卷首，先确立土山和叠石的延伸。只在干地且可连起的范围加高。
    测高资料不足处以图上的山腹宽度起伏。细线和暖红色石块分开读。
    """
    with np.load(D/'relief588.npz')as data:
        plans=data['relief'].astype('f')*.05
        stacks=data['stone']
        keep=data['lines']!=0
    # 北岛西山。样097-2缩入山湾，588图版3将山体贴纸加深，卷首图保留山脚建筑。
    # 分叉的双脊随地形收向水口，切去高于山脚小屋地板的部分。
    box=np.s_[2248:2312,2830:2931]
    zz,xx=np.ogrid[2248:2312,2830:2931]
    m0=7.5*np.exp(-((xx-2874)/29)**2-((zz-2279+.15*(xx-2874))/14)**2)
    m1=5.6*np.exp(-((xx-2856)/17)**2-((zz-2294+.25*(xx-2856))/15)**2)
    plans[box]=np.maximum(plans[box],np.maximum(m0,m1))
    safe=np.minimum(np.minimum(route,distance(~keep)),np.minimum(inland,distance(paths==0)))
    permitted=zone&~exclusion&~field&(safe>2.5)&~wet&(plans>.28)
    # 高差非从插图硬读。小山依山宽度逐渐收至脚下；旧制的主峰、桥头和园门台地优先。
    inner=np.minimum(np.maximum(0,(safe-2.5)*.45),plans*np.clip(1+n*.096,.81,1.17))
    proposed=68+inner
    delta=np.maximum(proposed-q,0)
    delta=np.minimum(delta,np.maximum(safe-2.5,0)*.39)
    changes=np.where(permitted,delta,0)
    q+=changes
    print('卷首图 土山与叠石',int((changes>=.5).sum()),int(((changes>=.5)&stacks).sum()),round(float(changes.max()),2),flush=True)
    return keep

def shape_ground(terr,wet,garden,firm,inland,paths,farmland,plane,occ,boundary,n,profile):
    old=np.rint(terr).astype('uint8')
    # 锚定已验证的桥口、交接路、游览点及门台。对两侧土坡缓放而非刻出直槽。
    with np.load(D/'anchors.npz')as s:anchors=s['path'].astype(bool)
    anchors|=links(terr.shape)>0
    exclusion=(plane>0)|farmland|(boundary>0)|(occ>0)
    z,x=np.ogrid[:terr.shape[0],:terr.shape[1]]
    zone=(garden==1)&~wet
    paved=paths>0
    fixed=exclusion|wet|anchors|~zone
    # 西北来水，东向出水。这里仅加缓和的干地起伏，水面标高仍由各洞口净空控制。
    # 不是清代测高点。平面按米约二格，间距使用方块。
    drift=2.0-2.68*x.astype('f')/4930.0-1.45*z.astype('f')/3410.0
    # 北部田畦和西北水口为低平地，全园天然底势的振幅低于人工山岗。
    drift-=1.25*np.exp(-((x-989.)/940.)**2-((z-181.)/253.)**2).astype('f')
    drift-=.54*np.exp(-((x-1704.)/403.)**2-((z-874.)/395.)**2).astype('f')
    drift=np.clip(drift,-1.32,1.72)
    bd=banks(terr.shape)
    route=distance(~(anchors|exclusion|~zone))
    lane=distance(~paved)
    bank=ramp(np.maximum(0,inland-4)/24)*ramp(np.maximum(0,route-2)/24)
    drift*=bank
    existing=np.maximum(0.,terr-68.)
    # 连续山腰在旧尖脊下逐渐退出。既有院基、河床、水闸完全不参与。
    body=bd*np.clip(.96+.076*n,.83,1.075)
    belt=bank*np.maximum(body*.31,body-existing*.62)
    belt*=ramp((lane+1)/21)
    # 山口两帮较缓；宽地平缓过渡，保留一层可行坡面。
    offset=np.where(paved,drift*.58,drift)+belt
    east_gardens(terr,offset,paths,anchors,zone,exclusion,inland,route)
    mapped=historic_relief(terr,offset,paths,anchors,zone,exclusion,inland,n,route)
    offset=np.minimum(np.maximum(0,route-3)*.46,np.maximum(-np.maximum(0,route-3)*.48,offset))
    offset[fixed]=0
    # 多次小范围切坡。仅重塑这次变动波及的地面，原挡墙、踏步与岸脚不压低。
    q=terr+offset
    before588=q.copy()
    keep588=mapped588(terr,q,route,zone,wet,exclusion,inland,paths,n,farmland)
    chosen=zone&~exclusion&(route>3)&(inland>3)
    q[chosen]=np.clip(q[chosen],66,88)
    kernel=cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3))
    for _ in range(5):
        lo=cv2.erode(q,kernel)
        q[chosen]=np.minimum(q[chosen],lo[chosen]+.96)
    # 以同样的切坡方式计算未加新图的对照，不改已能行走的原路线及锚点。
    before588[chosen]=np.clip(before588[chosen],66,88)
    for _ in range(5):
        lo=cv2.erode(before588,kernel)
        before588[chosen]=np.minimum(before588[chosen],lo[chosen]+.96)
    q[keep588]=before588[keep588]
    expected=terr.copy()
    expected[chosen]=before588[chosen]
    terr[chosen]=q[chosen]
    delta588=np.rint(terr)-np.rint(expected)
    assert delta588.min()>=0 and not np.any(delta588[fixed|keep588|paved|wet])
    ix,iz=np.where(delta588>0)
    np.savez_compressed(CACHE/'raised588.npz',row=ix.astype('u2'),col=iz.astype('u2'),
                        old=np.rint(expected[ix,iz]).astype('u1'),new=np.rint(terr[ix,iz]).astype('u1'))
    assert np.array_equal(old[fixed],np.rint(terr[fixed]).astype('u1'))
    now=np.rint(terr).astype('u1')
    d=now.astype('i2')-old.astype('i2')
    valid=zone&~exclusion
    def desc(area):
        b=old[area];a=now[area]
        if a.size==0:return {}
        def line(t):
            return dict(median=float(np.median(t)),mean=round(float(np.mean(t)),4),flat=int(np.count_nonzero(t==68)),low=int(t.min()),high=int(t.max()),over72=int(np.sum(t>72)))
        return dict(columns=int(a.size),before=line(b),after=line(a))
    report=dict(mapped=mapped,whole=desc(zone),open=desc(valid),trails=desc(valid&paved),protected=int(np.sum(anchors)),raised=int(np.sum(d>0)),cut=int(np.sum(d<0)),peak=[int(d.min()),int(d.max())],fixedChanged=int(np.sum((d!=0)&fixed)),sectors=[])
    for name,box in [('西北',(80,300,558,660)),('西南',(80,660,596,927)),('福海',(558,356,914,795)),('长春',(914,421,1336,828)),('绮春',(595,835,1140,1215))]:
        i,k=P(*box[:2]);I,K=P(*box[2:])
        clip=np.zeros(zone.shape,bool);clip[k:K,i:I]=True
        report['sectors'].append([name,desc(clip&valid)])
    (CACHE/'terrain-difference.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    # 底图折线与后补院路互不代替。只拨回逐段核过的残铺，不重塑岸形、坡脚或构筑。
    repairs=json.loads((D/'lanes69.json').read_text('utf8'))
    oldlane=paths.copy()
    for name,r in repairs.items():
        x,z,oldp,newp=np.array(r['cells'],dtype='i4').T
        assert np.all(oldlane[z,x]==oldp) and np.array_equal(paths[z,x],oldp),('底路已经变更须复核',name)
        assert not np.any(wet[z,x]) and not np.any(anchors[z[newp>0],x[newp>0]]),name
        paths[z,x]=newp
    print('图上残铺、山脚接岸',int(np.sum(oldlane!=paths)),int(np.sum((oldlane!=0)&(paths==0))),int(np.sum((oldlane==0)&(paths!=0))),flush=True)
    np.savez_compressed(CACHE/'regrade.npz',before=old,after=now,anchors=anchors,protected=fixed,lanes=paths,ridges=bd.astype('f2'),wet=wet,garden=garden)
    return report
