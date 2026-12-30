"""把最终 Java 存档中的舞楼、座房、台底取成逐格可剖的展示模型。"""
from cloudchair import *
from collections import defaultdict
import struct,view
from scipy.ndimage import label
import blockstates as bs
def checked_display(source,tag):
    # 先验收整张命令表。再直接读压缩包的 summon 参数取网格，移动时的变换按缓存命令逐帧验算过。
    check()
    expected=commands(design())['local/play']
    with zipfile.ZipFile(source)as z:
        lines=z.read(tag+'/'+data+'ystage/functions/local/play.mcfunction').decode().splitlines()
        assert lines==expected
    objs=[]
    for i,line in enumerate(lines[1:-2]):
        q=nbtlib.parse_nbt(line[line.index('{'):])
        t=q['transformation']
        g,m,*_=designs[i]
        assert str(q['block_state']['Name'])=='minecraft:'+palette[m][0]
        h=np.asarray(t['scale'],float)/2
        u=np.asarray(t['left_rotation'],float)
        p=np.array(origin)+np.asarray(t['translation'],float)+ship.matrix(u)@h
        objs.append((p,h,u,bytes.fromhex(palette[m][1]),g))
    assert len(objs)==len(designs)
    return objs
designs=design()
def make(src,tag):
    check()
    parts=checked_display(src,tag)
    fmt=struct.Struct('<3h3H4h4B')
    info={}
    def fix(k,title,org,bounds,insert=False,mask=False):
        out=bytearray()
        counts=Counter()
        def put(p,h,rgb,q,group):
            rel=np.array(p)-org
            assert max(abs(rel))<63.999 and min(h)>0 and max(h)<7.99,(k,rel,h)
            out.extend(fmt.pack(*(round(v*512)for v in rel),*(max(1,round(v*8192))for v in h),
                *(round(v*32000)for v in q),*(round(v)for v in rgb),group))
            counts[group]+=1
        if insert:
            assert org==origin
            for p,h,q,rgb,layer in parts:
                # 最长尺度超过 16 时只会出现在放到寿台的状态，顶点随样值伸缩。
                put(p,h,rgb,q,layer)
        report={}
        if bounds:
            vol=Volume(*bounds,src,tag)
            report=vol.report()
            pal,boxes=view.geometry(np.unique(vol.grid))
            geo=defaultdict(list)
            for sid,*line in boxes:geo[int(sid)].append(line)
            invalid={'air','cave_air','void_air','light','structure_void','barrier'}
            # 外线边缘仅去除粘在截面上的孤立枝叶。保留戏台地板和井底全部结构。
            g=vol.grid
            solid=np.array([q not in invalid for q in bs.NAME])[g]
            valid=solid.copy()
            if mask:
                ids,_=label(solid)
                floor=set(np.unique(ids[:,0,:]))
                edge=set(np.r_[ids[0].ravel(),ids[-1].ravel(),ids[:,:,0].ravel(),ids[:,:,-1].ravel()])
                valid&=~np.isin(ids,list(edge-floor-{0}))
            report['fringe']=int((solid!=valid).sum())
            for z,y,x in np.argwhere(valid):
                id=int(g[z,y,x]);name=bs.NAME[id]
                base=np.array([int(x),int(y),int(z)])+bounds[:3]
                if base[1]<68 and name in ('dirt','stone','deepslate','gravel') and y+1<g.shape[1] and g[z,y+1,x]==id:
                    if x>0 and x+1<g.shape[2] and z>0 and z+1<g.shape[0] and all(solid[z+u,y,x+v]for u,v in [(1,0),(-1,0),(0,1),(0,-1)]):continue
                for row in geo.get(id,[(0,0,0,1,1,1)]):
                    a,b=np.array(row).reshape(2,3)
                    if np.any(a>=b):continue
                    put(base+(a+b)*.5,(b-a)*.5,pal[id,:3],[0,0,0,1],int(10+y))
            if k=='shaft':
                assert vol.block(1932,91,1334)=='waxed_cut_copper'
                assert vol.block(1932,70,1334)=='spruce_trapdoor'
                assert all(vol.cells([1929,y,1330,1937,y+1,1338],'air')==64 for y in (79,87))
                report.update(upper=[80,88],low=71,spans=[8,8],seat=origin)
            if k=='both':
                assert vol.cells([1907,78,1370,1959,79,1371],'smooth_stone_slab')==52
                assert vol.cells([1907,77,1370,1959,78,1371],'dark_oak_log')==9
                for x in (1910,1914,1921,1928,1932,1936,1943,1950,1955):
                    assert vol.cells([x,77,1368,x+1,78,1373],'dark_oak_log')==5
                report.update(length=52,joists=9,drain=1370,pillarPitch=6)
            if k=='court':
                assert vol.block(4296,65,1393)=='cave_air'
                assert all(vol.block(4296,y,1386)=='air'for y in(71,79))
                report.update(tiers=[71,79],pit=65)
        assert sum(counts.values())*24==len(out)
        (work/(k+'.bin')).write_bytes(out)
        info[k]=dict(title=title,org=org,n=sum(counts.values()),parts=sum(v for j,v in counts.items()if j<10),levels=counts,digest=sha(out),source=report)
        print('Theatre',k,len(out)//24,info[k]['parts'],flush=True)
    fix('shaft','清音阁 · 中井纵剖',origin,[1923,64,1325,1943,96,1343],True)
    fix('whole','清音阁 · 三台一楼',origin,[1913,64,1314,1953,114,1353],True)
    fix('gear','福台 · 铜轴与云椅',origin,None,True)
    fix('both','清音阁 · 双楼与天沟',[1932.5,70.,1370.5],[1896,68,1345,1970,102,1397],False,True)
    fix('court','乐奏均天 · 双层与地井',[4296.5,69.,1400.5],[4275,63,1379,4318,105,1441])
    fix('double','乐奏均天 · 对殿',[4296.5,69.,1387.5],[4270,68,1324,4323,108,1447],False,True)
    fix('opera','庆乐升平 · 台口与扮戏房',[3420.5,69.,2478.5],[3397,68,2460,3444,104,2500],False,True)
    fix('window','展诗应律 · 北殿与吟玉轩',[3443.5,69.,2450.5],[3385,68,2426,3482,101,2485],False,True)
    fix('front','慎德堂 · 演戏前卷',[1224.5,71.,2076.5],[1198,68,2064,1251,100,2091],False,True)
    fix('house','慎德堂 · 五间三卷',[1224.5,71.,2064.5],[1192,68,2034,1257,105,2095],False,True)
    save(work/'rooms.json',info)
    print('PASS Theatre models',len(info),sum(r['n']for r in info.values()),len(parts))
if __name__=='__main__':make(*sys.argv[1:])
