"""从 Java 交付存档提取九个实模型，按每座、每件保留朝向和方块状态解出的尺寸。"""
from pillars import *
import struct,json,zipfile
from volume import Volume
from collections import defaultdict
import pillarsave,view
from blockstates import NAME
def pack(src,tag):
    check()
    with zipfile.ZipFile(src)as arc:
        buf=arc.read(tag+'/entities/r.0.1.mca')
        old,seen=pillarsave.read(buf,1)
        assert len(seen)==4540
    design=repeat()
    pieces=[]
    for index,(site,layer,m,p,s,q)in enumerate(design['rows']):
        ident=uid(index)
        entity=seen[ident]
        assert pillarsave.raw(entity)==pillarsave.raw(pillarsave.make(index,design['rows'][index]))
        o=np.array(entity['Pos'],dtype=float)
        shape=entity['transformation']
        u=np.array(shape['translation'],dtype=float)
        q=np.array(shape['left_rotation'],dtype=float)
        h=np.array(shape['scale'],dtype=float)*.5
        p=o+u+ship.matrix(q)@h
        rgb=bytes.fromhex(palette[m][1])
        pieces.append((site,p,h,q,rgb,layer))
    fmt=struct.Struct('<3h3H4h4B')
    report={}
    def scene(key,title,org,limits=None,one=-1,full=False):
        check()
        out=bytearray()
        counts=Counter()
        def write(p,h,q,col,layer):
            rel=np.asarray(p)-org
            if np.max(np.abs(rel))>=63.999:raise ValueError(rel)
            out.extend(fmt.pack(*(round(v*512)for v in rel),*(max(1,round(v*8192))for v in h),
                *(round(v*32000)for v in q),*(round(v)for v in col),layer))
            counts[layer]+=1
        detail=0;checks={}
        if one>=0 or full:
            for j,*row in pieces:
                if full or j==one:
                    write(*row);detail+=1
        if limits:
            v=Volume(*limits,src,tag)
            g=v.grid
            checks=v.report()
            pal,boxes=view.geometry(np.unique(g))
            geo=defaultdict(list)
            for i,*line in boxes:geo[int(i)].append(line)
            skip={'air','cave_air','void_air','barrier','light','structure_void'}
            # 展示窗口边沿可能切过树冠。只在离线切片中剔除没有任何格子接地的边缘碎块。
            import scipy.ndimage as nd
            solid=np.array([q not in skip for q in NAME])[g]
            ids,num=nd.label(solid)
            stay=set(np.unique(ids[:,0,:]))-{0}
            border=set(np.r_[ids[0].ravel(),ids[-1].ravel(),ids[:,:,0].ravel(),ids[:,:,-1].ravel()])-{0}
            ignore=border-stay
            valid=solid&(~np.isin(ids,list(ignore)))
            checks['clippedFringe']=int((valid!=solid).sum())
            for dz,dy,dx in np.argwhere(valid):
                ID=int(g[dz,dy,dx]);n=NAME[ID]
                if n in skip:continue
                base=np.array([dx,dy,dz])+limits[:3]
                # 围合地盘只取表层。外台剖切时梁下内部保留。
                if base[1]<68 and dy+1<g.shape[1]and NAME[g[dz,dy+1,dx]]not in skip:continue
                for l in geo.get(ID,[(0,0,0,1,1,1)]):
                    a,b=np.asarray(l).reshape(2,3)
                    if np.any(a>=b):continue
                    write(base+(a+b)*.5,(b-a)*.5,[0.,0.,0.,1.],pal[ID,:3],10+int(base[1])-limits[1])
            if key in ('west','east'):
                x,y,z=np.floor(org).astype('i')
                assert v.cells([x-7,73,z-7,x+8,74,z+8],'mangrove_fence')==23
                assert v.cells([x-7,73,z-7,x+8,74,z+8],'stripped_mangrove_log')==16
                assert v.cells([x-2,70,z-1,x+3,71,z+2],'polished_diorite')==15
                assert all(v.block(x+i,j,z+4)=='air'for i in [-1,0,1]for j in range(70,76))
                assert v.cells([x-2,69,z+8,x+3,70,z+9],'quartz_stairs')==5
                assert all(v.block(x+i,73,z+j)=='stripped_mangrove_log'for i in range(-6,7)for j in range(-6,7)if sorted([abs(i),abs(j)])in [[2,6],[2,4]])
                checks.update(red=23,outerPosts=8,innerPosts=8,steps=5,opening=3)
        assert len(out)==24*sum(counts.values())
        (work/(key+'.bin')).write_bytes(out)
        report[key]=dict(title=title,org=org,n=len(out)//24,stone=detail,layers=dict(counts),source=checks,
            digest=hashlib.sha256(out).hexdigest())
        print(key,title,report[key]['n'],detail,flush=True)
    for i,key in enumerate(['nw','ne','sw','se']):scene(key,names[i]+'柱',origins[i],one=i)
    for x,key in [(276,'west'),(404,'east')]:
        scene(key,('西'if key=='west'else'东')+'碑亭',[x+.5,69.,536.5],[x-8,68,526,x+9,97,547])
    scene('court','四柱与三坊',[340.5,69.,922.5],[285,68,870,396,111,976],full=True)
    scene('doors','石麒麟与券门',[340.5,69.,704.5],[294,68,688,387,101,722])
    scene('wood','三座木牌坊',[340.5,69.,741.5],[294,68,715,387,98,771])
    (work/'rooms.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print('PASS Anyou models',len(report),sum(q['n']for q in report.values()))
if __name__=='__main__':pack(*sys.argv[1:])
