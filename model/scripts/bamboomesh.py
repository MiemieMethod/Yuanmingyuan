"""从 Java 交付存档提取五亭、两岸与主阁，按每座、每件保留朝向和方块状态解出的尺寸。"""
from bamboogold import *
import struct,json,zipfile
from volume import Volume
from collections import defaultdict
import bamboosave,view
from blockstates import NAME
def pack(src,tag):
    check()
    with zipfile.ZipFile(src)as arc:
        buf=arc.read(tag+'/entities/r.7.1.mca')
        old,seen=bamboosave.read(buf,1)
        assert len(seen)==3944
    design=repeat()
    pieces=[]
    for index,(site,layer,m,p,s,q)in enumerate(design['rows']):
        ident=uid(index)
        entity=seen[ident]
        assert bamboosave.raw(entity)==bamboosave.raw(bamboosave.make(index,design['rows'][index]))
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
            if key=='tower':
                assert all(v.block(3736,y,1253)=='air' for y in (87,88,98,99))
                checks.update(floors=[76,87,98],steps=['east','west'])
            if key=='east':
                assert all(v.block(x,y,1244)=='air'for x in range(3784,3797)for y in (81,82))
                checks.update(centre=3790,offset=54)
            if key=='court':
                assert detail==3944
                assert all(v.block(x,y,z-r)=='air'for x,z,r,_ in wings for y in (70,71))
                checks.update(front=[[x,z-r]for x,z,r,t in wings])
        assert len(out)==24*sum(counts.values())
        (work/(key+'.bin')).write_bytes(out)
        report[key]=dict(title=title,org=org,n=len(out)//24,parts=detail,layers=dict(counts),source=checks,
            digest=hashlib.sha256(out).hexdigest())
        print(key,title,report[key]['n'],detail,flush=True)
    scene('court','五亭四廊',[3740.5,69.,677.5],[3693,68,650,3788,95,705],full=True)
    scene('middle','中亭',[3740.5,69.,696.5],[3734,68,690,3747,94,703],one=0)
    scene('side','东次亭',[3754.5,69.,689.5],[3748,68,683,3761,94,696],one=1)
    scene('endw','西端亭',[3702.5,69.,681.5],[3695,68,674,3710,95,689],one=4)
    scene('screen','全部北扇',[3740.5,69.,683.5],full=True)
    scene('tower','主阁三层',[3736.5,76.,1244.5],[3716,75,1223,3757,132,1266])
    scene('east','半月台与东屋',[3790.5,76.,1244.5],[3766,74,1223,3811,112,1266])
    scene('jetty','北殿与码头',[3736.5,69.,1182.5],[3706,65,1143,3767,108,1218])
    scene('flow','流香渚',[3490.5,69.,1244.5],[3464,65,1211,3519,102,1267])
    (work/'rooms.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print('PASS Bamboo models',len(report),sum(q['n']for q in report.values()))
if __name__=='__main__':pack(*sys.argv[1:])
