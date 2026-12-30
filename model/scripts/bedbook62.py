"""在相同坐标复读两版 Java 存档。保留分区与逐区校验值，不用表面相似性决定拆除。"""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import numpy as np
import json,hashlib,base64,csv
import walkroute as w, compose as c
from blockstates import NAME, string
water=np.array([v in ('water','seagrass','tall_seagrass','kelp','kelp_plant','bubble_column') for v in NAME])
assert w.v=='72'
root=w.ROOT;tmp=root/'tmp';out=w.AUDIT/'前湖石岸与长春园环路'
def sha(p):
    with p.open('rb')as q:return hashlib.file_digest(q,'sha256').hexdigest()
read=lambda p:json.loads(p.read_bytes())
s=read(out/'两版全域水底.json')
assert s['sha']==sha(out/'存档人工水底逐列.csv')
sites=read(w.AUDIT/'register.json')
def rows(fn):
    with (out/fn).open(encoding='utf-8-sig',newline='')as f:return list(csv.reader(f))[1:]
proof=read(root/'data/relief60/paddle62.json')
paddle={(p['x'],p['z']):p for p in proof['paddles']}
with (out/'船桨和水底.csv').open('w',encoding='utf-8-sig',newline='')as o:
    a=csv.writer(o);a.writerow(['X','Z','桨层Y','桨下河床Y','河床材料','相接木件数','至水面以上的木件 X Y Z'])
    for (x,z),p in sorted(paddle.items()):
        a.writerow([x,z,64,p['bed'],p['mat'],len(p['path']),' → '.join(' '.join(map(str,t[:3]))for t in p['path'])])
# 范围按逐列清册圈定。若帆阶和闸底以位置和相接构造复核，不能只凭材质定性。
groups=[
['westpile','上下天光 · 曲桥旧桩','旧桩',190,'s82a',13,[1165,1666,1256,1677],'图记晚期已拆桥。十三处端纹齐河床，向下接土，向上仍有一至两格水。两座翼亭均不复架。','资料 1 第 151、154–155 页记发掘木桩，资料 0 第 205、207 页交代拆桥。用云杉端木表现旧木，落点和数量只作示意。'],
['eastpile','坦坦荡荡 · 鱼池旧台','旧桩',194,'s82b',6,[1033,1845,1040,1850],'东池沙底留六个端面，桩位顺旧台的断列关系试排。端面 Y62，上覆三格水。桥孔保持原宽。','资料 1 第 198 页图 103 与发掘文字可证旧址。未见逐桩测点和高程。'],
['gong','弓河 · 东端低涵','涵底',1865,'red-lock',1,[1484,2540,1484,2540],'砖砌西口底、盖和两侧原样保留，仅在常水面让出水口。涵路从墙根下向东，折南后与外水相接。图中只圈出先接砌砖的一列，涵路共四十个水格。','故宫书 00004140 与样 043-2、1196 可比对两岸水头。低涵和盖石的具体形式为推拟。'],
['platform','同乐园 · 平台两翼','还水',291,'da',8,[1928,1224,1936,1227],'两排旧砖自第六十版起已清理，仍保留上面的梁。现在水面之下多一格水，下面是四格黏土、两格沙砾和两格石。','资料 2 第 176 页可辨正阶与两侧小阶。格数按两版存档实测。'],
['moon','上下天光 · 码头末石','换材',190,'qe',2,[1219,1677,1229,1677],'沿用上版两侧露出的末石。两列各在第六十版改过 Y64、Y65 两个方块，Y63 以下砖基仍承托石阶。两列在水面高处均为实块，不计入水底总数。','资料 1 第 156、158、163 页。实物照片可核两侧垂带，九级与十二踩的读法并存。'],
['pond','坦坦荡荡 · 西石东沙','池底',193,'',4330,[934,1833,999,1925],'西池按厚石板或石条铺底，向东过渡到沙底。靠近分界的几小段仍属这片铺面。模型取平滑石，不能据格数反推原石尺寸。','资料 1 第 191、194、195 页。参看鱼池西部石作、东部沙层及木桩遗迹。'],
['intake','西蓄水楼 · 内岸','取水处',1092,'p11a',256,[3414,584,3431,606],'墙内的砌底连着取水处。文献提到北侧进水与后改人力上水。内阶高差、铺底材料和尺度按模型布置。','资料 3 第 120 页、资料 152 第 212 页。不可从铜版外墙推定池内砌法。'],
['northpool','海晏堂 · 北八角池','池底',794,'p01a',61,[4008,604,4016,612],'浅水池内圈单独收边。池外圆井、台顶锡海和喷泉各有边界。这一组只标北面低池的接水面。','故宫 Y014 图 10 及相关地盘。八角轮廓据图，水下铺料为推拟。'],
['southpool','海晏堂 · 南八角池','池底',795,'p01b',61,[4008,684,4016,692],'南面池底和池沿相接，两边引水口仍独立。与北池用同样材质表达，两池在这张图上各自计数。','故宫 Y014 图 11。由立面与地盘相互核对，水下厚度从简。'],
['weststeps','方河 · 西岸入水阶','踏跺',811,'p51a',169,[4677,635,4685,661],'宽踏步从岸上逐级入水。水中所见是踏面与足台。半砖占格以剖面为准，图中省去台阶的内角轮廓。','资料 3 第 107、108 页，参照两岸阶形。阶脚厚度与转角石料推拟。'],
['eaststeps','方河 · 东岸入水阶','踏跺',811,'p51b',183,[4947,635,4955,661],'东阶两角向岸上回折。它和西阶的下水口相对，池底的展开宽度随两处台脚而有差别。','资料 3 第 107、108 页。两岸站位共用西阶，东岸按本图坐标定位。'],
['ruofan','若帆之阁 · 南台阶','踏跺',1011,'',22,[2365,242,2375,243],'每排十一列，两侧为平石，中间七列为石砖阶。这里是南面踏跺最下面两级，阶下接砖基。','资料 2 第 218、220 页定位楼阁。七级与水下两级是模型处理，尚无逐级实测。'],
['north','含晖园 · 东北闸','涵底',1769,'g1769',45,[2190,2697,2198,2701],'横河西梢经第一道墙口进入夹墙水带。九列长、五列宽的砌底对应闸孔，西侧外垣仍连续。','故宫 Y001 与资料 588 第 101 页可辨水头相对。孔宽、铺材及木闸做法推拟。'],
['south','含晖园 · 东南闸','涵底',1770,'g1770',45,[2188,2836,2196,2840],'狭水在南端折向东，接入招凉榭北池。涵底保留两层水深，剖面可对照墙脚过水口。','故宫 Y001 与资料 588 第 101 页。两座闸均由水头对位推定。'],
['boat','福海 · 大船与随舟','舟桨',592,'',11,[2475,1467,2540,1503],'从水面向下先遇见木桨。沿相邻木件能追到露出水面的船身。桨下仍有水，向下才到原河床。','按存档的六面相邻关系核查。木件外形与停船位置属于游赏示意。'],
['reed','福海 · 东岸小舟','舟桨',569,'',1,[3156,995,3156,995],'单个云杉木半砖与旁边船身相接，桨下仍是水，河床在更低处。本项地物链接定位到附近岸上。','逐格追到水面以上的木件，并向下复核自然底。船位不作史料定位。']]
cells={}
for row in rows('存档人工水底逐列.csv'):
    x,z,y,h=map(int,row[:4]);assert (x,z)not in cells
    cells[x,z]=[y,h,*row[4:7],int(row[7])]
assert len(cells)==5204 and len(paddle)==12
extra={(int(r[0]),int(r[1])) for r in read(out/'两版水位校验.json')['historicRepairs']}
moon={(1219,1677),(1229,1677)}
assert not extra & cells.keys() and not moon & cells.keys()
allpts=set(cells)|extra|moon
regions=[]
for side in [71,72]:
    p=tmp/f'audit{side}/步行网络'
    h=read(p/'Java复读.json')
    assert h['zip']==s['zips'][side-71] and h['different']==0 and h['regions']==88
    for rec in h['rows']:
        c.check()
        assert sha(p/'存档复读'/('{}-{}.deflate'.format(rec['x'],rec['z'])))==rec['sha']
    regions.append(p/'存档复读')
c.load_region=lru_cache(8)(c.load_region)
def b64(a):return base64.b64encode(a.tobytes()).decode()
Y=55;T=74;bank={};labels=[]
def sid2(n):
    nm=string(int(n))
    if nm not in bank:
        bank[nm]=len(labels);labels.append(nm)
    return bank[nm]
def encode(A):
    keys,rev=np.unique(A,return_inverse=True)
    return b64(np.array([sid2(t)for t in keys],dtype='<u2')[rev.flatten()])
cases=[];checked=set();summary=[]
for key,name,kind,num,tag,n,rect,caption,spec in groups:
    c.check()
    l,t,r,b=rect;pts=[p for p in allpts if l<=p[0]<=r and t<=p[1]<=b and not (key=='westpile'and p in moon)]
    assert not checked.intersection(pts)and len(pts)==n,(key,len(pts))
    checked.update(pts)
    pad=12 if n<100 else 9
    x=l-pad;z=t-pad;X=r+pad;Z=b+pad
    if key=='pond':X=1065
    if key=='boat':z-=4;Z+=4
    A,B=[c.region_box(x,z,X+1,Z+1,d)[:,Y-c.LOW:T-c.LOW+1,:].transpose(0,2,1)for d in regions]
    assert A.shape==B.shape==(Z-z+1,X-x+1,T-Y+1)
    g=sites[num-1];assert g['place']and g['id']==num
    tiles=[]
    for u,v in sorted(pts,key=lambda k:(k[1],k[0])):
        a,o=A[v-z,u-x],B[v-z,u-x];w0=X-x+1
        p={}
        if (u,v)in extra:
            assert NAME[a[64-Y]]=='water'and NAME[o[64-Y]]=='water'and NAME[o[63-Y]] in ('clay','stone','gravel')
            p=dict(y=64,bed=63)
        elif (u,v)in moon:
            assert all(NAME[a[y-Y]]=='stone'and NAME[o[y-Y]]=='stone'for y in [64,65])
            p=dict(y=65,bed=65)
        else:
            y,h,first,second,top,cover=cells[u,v]
            assert NAME[o[y-Y]]==first and NAME[o[y-Y-1]]==second and NAME[o[66-Y]]==top
            assert y==65-h and water[o[y-Y+1:66-Y]].all() and cover==int((o[66-Y:69-Y]>0).any())
            p=dict(y=y,bed=y)
            if key=='gong':assert NAME[a[65-Y]]==NAME[o[65-Y]]=='water' and NAME[o[64-Y]]==NAME[o[66-Y]]=='stone_bricks'
            if kind=='旧桩':
                assert NAME[a[y-Y]]in ('dirt','sand','clay','gravel','stone') and first=='spruce_log'
                assert next(p[3] for p in s['detail'] if p[:3]==[u,v,y])==NAME[a[y-Y]]
                assert water[a[y-Y+1:66-Y]].all() and NAME[o[y-Y-1]]in ('dirt','sandstone')
            if (u,v)in paddle:
                item=paddle[u,v];bed=item['bed']
                assert string(a[y-Y]).replace('waterlogged=false','waterlogged=true')==string(o[y-Y]) and 'waterlogged=true' in string(o[y-Y])
                assert NAME[o[bed-Y]]==item['mat'] and water[o[bed+1-Y:y-Y]].all()
                assert item['path'][0][:3]==[u,y,v] and item['path'][-1][1]>=66
                for j,coord in enumerate(item['path']):
                    ax,ay,az,mat=coord
                    if j:assert sum(abs(b-a)for a,b in zip(coord[:3],item['path'][j-1][:3]))==1
                    assert string(B[az-z,ax-x,ay-Y])==mat
                p.update(bed=bed,trail=[i[:3]for i in item['path']])
        p.update(x=u,z=v,i=(v-z)*w0+u-x)
        tiles.append(p)
    record=dict(key=key,title=name,type=kind,num=num,tag=tag,n=n,rect=rect,x=x,z=z,w=X-x+1,h=Z-z+1,note=caption,source=spec,
        site=g['name'],place=g['place'][:3],tiles=tiles,layers=[encode(A),encode(B)])
    cases.append(record)
    summary.append([key,name,kind,n,*rect,num,g['name'],caption,spec])
assert checked==allpts and sum(a['n']for a in cases if a['type']not in ('还水','换材','舟桨','旧桩'))==5173
with (out/'水下构件分区.csv').open('w',encoding='utf-8-sig',newline='')as o:
    a=csv.writer(o);a.writerow(['分区','地点','归类','列数','西X','北Z','东X','南Z','附近地物','站名','现场判读','资料和限制']);a.writerows(summary)
data=dict(Y=Y,T=T,names=labels,cases=cases,zips=s['zips'])
if __import__('sys').argv[1:]==['check']:
    print('PASS',len(cases),len(cells),len(checked),labels);raise SystemExit
tpl=(root/'web/bedbook62.html').read_text('utf8')
assert tpl.count('__BED__')==1
path=out/'河床与水下构件.html'
path.write_text(tpl.replace('__BED__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')),encoding='utf8',newline='\n')
audit=dict(source=s['zips'],artificial=5204,bed=5173,piles=19,wood=12,removed=0,restoredEarlier=8,steps=2,shape=[Y,T],cases=summary,uniqueStates=len(labels),files={f.name:sha(f)for f in (path,out/'水下构件分区.csv',out/'船桨和水底.csv')})
(out/'水下构件查验.json').write_text(json.dumps(audit,ensure_ascii=False,indent=1),encoding='utf8')
print('PASS wet index',len(cases),len(cells),len(checked),path.stat().st_size,sha(path))
