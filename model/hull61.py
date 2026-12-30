"""四处舟身吃水下的船帮、桨片。保持木料、舱内、碰撞盒、甲板不变。"""
from blockstates import NAME,PROP,WATER,setprop
import numpy as np
BOXES=((3156,995,3166,1018,32),(2734,1379,2753,1383,40),
       (2540,1457,2563,1467,32),(2475,1473,2540,1503,137))
def renew(A,low,box,ox=0,oz=0,book=None,readback=False):
    from walkshape import catalog
    x0,z0,x1,z1,count=box
    def at(x,y,z):return int(A[z-oz,y-low,x-ox])
    items=[]
    for y,types in ((64,('spruce_slab','dark_oak_slab')),(65,('dark_oak_stairs',))):
        for z in range(z0,z1+1):
            for x in range(x0,x1+1):
                old=at(x,y,z);name=NAME[old]
                if name not in types:continue
                left,right,back,front,under,top=[at(x+i,y+j,z+k)for i,j,k in ((-1,0,0),(1,0,0),(0,0,-1),(0,0,1),(0,-1,0),(0,1,0))]
                near=(left,right,back,front,under,top)
                if WATER not in near:continue
                props=PROP[old]
                assert props['waterlogged']==('true' if readback else 'false'),(x,y,z,props)
                assert all(NAME[t]not in ('air','cave_air','void_air')for t in near),(x,y,z)
                if y==64:
                    assert props['type']=='top' and under==WATER
                    assert NAME[top]in ('dark_oak_planks','spruce_planks','water')
                elif props['half']=='top':
                    face=dict(west=left,east=right,north=back,south=front)[props['facing']]
                    assert NAME[face]in ('spruce_planks','dark_oak_planks')and under==WATER
                else:
                    assert z==1488 and 2476<=x<=2478 and props['facing']=='east' and NAME[under]=='dark_oak_planks'
                dry=setprop(old,waterlogged='false');wet=setprop(old,waterlogged='true')
                assert dry!=wet and catalog()[dry]==catalog()[wet] and NAME[dry]==NAME[wet]
                items.append((x,y,z,dry,wet))
    assert len(items)==count,(box,len(items))
    if not readback:
        for x,y,z,dry,wet in items:A[z-oz,y-low,x-ox]=wet
    if book is not None:book.extend(items)
    return len(items)
def apply(A,low,book=None):
    return sum(renew(A,low,box,book=book) for box in BOXES)
