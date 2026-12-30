"""从交付压缩包原位读回座像和池岸。中心、半长、旋转全部为 float32，逐顶点与存档比较。"""
from zodiacsave import *
from zodiacfit import measure
from zodiacpost import stations
import view,blockstates
from collections import defaultdict
import jets
ref=v([3876.5,72,648.5])
def digest(buf):return hashlib.sha256(buf).hexdigest()
def mesh(src,tag):
    check()
    g=get(model)
    with zipfile.ZipFile(src)as z:
        buf=z.read(tag+'/entities/r.7.1.mca')
        assert check_layer(buf,1,g)['parts']==5467
        old,new=read(buf,1)
        manuals=[]
        for i in range(12):
            q=z.read(tag+'/datapacks/three_gardens/data/ymy/functions/'+jets.page(i)+'.mcfunction').decode().splitlines()
            assert q[:len(list(jets.jet(i)))]==list(jets.jet(i))
            manuals.append([list(map(float,s.split('minecraft:dust ')[1].split()[4:7]))for s in q if 'minecraft:dust 'in s])
    assert sum(map(len,manuals))==588
    fmt=struct.Struct('<3f3f4f4Bf')
    packets=defaultdict(bytearray)
    def put(key,p,h,q,rgb,code,t=0):
        assert min(h)>0 and len(q)==4 and len(p)==3 and len(rgb)==3
        data=fmt.pack(*p,*h,*q,*(round(x)for x in rgb),code,t)
        packets[key].extend(data)
        return fmt.unpack(data)
    corners=0;error=0
    d=[[]for _ in range(12)]
    for i,row in enumerate(g['rows']):
        k,a,m,p,s,q=row
        entry=new[identity(i)]
        assert str(entry['block_state']['Name'])=='minecraft:'+palette[m][0]
        loc=np.asarray(entry['Pos'],float)
        assert np.array_equal(loc,origins[k])
        tf=entry['transformation']
        h=np.asarray(tf['scale'],float)/2
        r=np.asarray(tf['left_rotation'],float)
        corner=np.asarray(tf['translation'],float)
        center=corner+ship.matrix(r)@h
        rgb=bytes.fromhex(palette[m][1])
        pos=put('west',center+loc-ref,h,r,rgb,k*16+a)
        if a<=8:
            local=put(str(k),center,h,r,rgb,k*16+a)
            if 5<=a<=8:d[k].extend(ship.corner(corner,2*h,r))
            assert np.linalg.norm(v(local[:3])-center)<.000001
        lo=v(pos[:3])+ref-loc-ship.matrix(pos[6:10])@v(pos[3:6])
        geom=ship.corner(lo,v(pos[3:6])*2,pos[6:10])
        err=np.max(np.abs(geom-ship.corner(p,s,q)))
        assert err<.000006,(i,err)
        error=max(error,float(err))
        corners+=8
    for k,group in enumerate(d):
        dim=np.ptp(v(group)@rot(y=g['figures'][k]['azimuth']).T,axis=0)*50
        for key,j in [('height',1),('length',2)]:
            cm=animals[k]['measuredCm'][key]
            if cm:assert abs(cm-dim[j])<.0001
    region=(3857,67,621,3895,83,676)
    world=Volume(*region,src,tag)
    color,shapes=view.geometry(np.unique(world.grid))
    cat=defaultdict(list)
    for idx,*s in shapes:cat[int(idx)].append(s)
    skip={'barrier','light','air','cave_air','void_air','structure_void'}
    blocks=0
    for z,y,x in np.argwhere(world.grid!=0):
        a=int(world.grid[z,y,x]);name=blockstates.NAME[a]
        if name in skip:continue
        origin=v([x,y,z])+region[:3]-ref
        blocks+=1
        for shape in cat.get(a,[(0,0,0,1,1,1)]):
            lo,hi=v(shape).reshape(2,3)
            if np.any(lo>=hi):continue
            water=name in ('water','bubble_column')
            tint=[74,153,158]if water else color[a,:3]
            put('west',origin+(lo+hi)*.5,(hi-lo)*.5,[0,0,0,1],tint,201 if water else 200)
    count=len(packets['west'])//fmt.size-5467
    for k,pts in enumerate(manuals):
        for j,(p,s)in enumerate(zip(pts,pts[1:])):
            p,q=v(p),v(s)
            R=into(q-p)
            t=(j+.5)/(len(pts)-1)
            width=.046+.025*t
            put('west',(p+q)*.5-ref,[width,np.linalg.norm(p-q)*.51,width],Rotation.from_matrix(R).as_quat(),[116,216,255]if j%2 else[214,239,255],210+k,t)
    desc={}
    for key,raw in packets.items():
        f=directory/('mesh-'+key+'.bin')
        f.write_bytes(raw)
        desc[key]=dict(n=len(raw)//fmt.size,stride=fmt.size,sha=digest(raw))
        if key!='west':assert desc[key]['n']==sum(a==int(key) and t<=8 for a,t,*_ in g['rows'])
    assert desc['west']['n']==count+5467+576
    payload=dict(packets=desc,origin=ref.tolist(),world=world.report(),blocks=blocks,solids=count,corners=corners,error=round(error,10),rays=manuals)
    keep(directory/'mesh.json',payload)
    print('PASS zodiac mesh',len(desc),fmt.size,blocks,count,corners,error)
if __name__=='__main__':mesh(*sys.argv[1:])
