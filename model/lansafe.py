"""浮杯的连续净空。用端点和旋转插值弦误差给出整个时间段的界。"""
from lanmotion import *
def proof(poly,rows,pcs,values,boards):
    from itertools import product
    pos,scale,q=values
    ticks=rows[:,0].astype(int)
    assert len(rows)==len(pos)==len(q) and len(pcs)==len(scale)
    assert np.array_equal(ticks,rows[:,0])and ticks[0]==0 and 0<np.min(np.diff(ticks))<=np.max(np.diff(ticks))<=4
    Q=q.astype(float)
    Q/=np.linalg.norm(Q,axis=-1)[:,:,None]
    dot=(Q[:-1]*Q[1:]).sum(axis=-1)
    assert (dot>.97).all()
    theta=2*np.arccos(np.clip(dot,-1,1))
    m=Rotation.from_quat(Q.reshape(-1,4)).as_matrix().reshape(*q.shape[:2],3,3)
    corners=np.array(list(product([0.,1.],repeat=3)))
    pts=origin+pos[:,:,None,:]+(scale[:,None,:]*corners[None,:,:])@m.transpose(0,1,3,2)
    offset=pts-rows[:,None,None,2:5]
    radius=np.linalg.norm(offset[:,:,:,[0,2]],axis=-1)
    r0=float(np.max(radius))
    # 旋转对角界。对平移插值出的中心弦，点弧到弦最远不超过 ||p|| φ²/8。
    # 同轴归一化线性插值（微角回退）与四元数最短弧之差亦预留数值冗余。
    error=float(np.max((theta**2/8)*np.linalg.norm(scale,axis=-1)))
    padding=.0001
    r=r0+error+padding
    minY=float(pts[:,:,:,1].min()-error-padding)
    maxY=float(pts[:,:,:,1].max()+error+padding)
    entire=sh.LineString(rows[:,[2,4]])
    assert poly.contains(entire) and entire.is_simple
    waterGap=float(sh.distance(entire,poly.boundary))
    wall=waterGap-r
    clearance=70-maxY
    hits=[]
    for x,z in boards:
        geom=sh.box(x,z,x+1,z+1)
        d=float(sh.distance(entire,geom))
        if d<=r:hits.append([x,z,float(d)])
    # 每组三处踏板均有穿越，整条杯路不触岸、不触渠底，不触踏板。
    assert wall>.05 and minY>69.5 and clearance>.01
    assert len(hits)>=3 and {z for x,z,d in hits}=={1300,1304,1307}
    info=dict(poses=len(q),parts=len(scale),endTick=int(ticks[-1]),maxYawStep=float(theta.max()),
        cornerCount=int(np.prod(pts.shape[:-1])),rotationAllowance=error,floatAllowance=padding,
        endpointRadius=r0,chordToBank=waterGap,minimumBank=wall,minimumBridge=clearance,
        bottomBound=minY,topBound=maxY,crossings=hits)
    print('PASS continuous drift',info['cornerCount'],'corners','wall',round(wall,6),'bridge',round(clearance,6),'boards',len(hits))
    return info
def fast():
    data=json.loads((work/'anim.json').read_text('utf8'))
    poly=sh.unary_union([sh.box(x,z,x+1,z+1)for x,z in data['wet']])
    rows=np.array(data['rows']);pcs=data['parts']
    v=[a.astype('f')for a in matrix(rows,pcs)]
    return proof(poly,rows,pcs,v,data['boards'])
if __name__=='__main__':print(fast())
