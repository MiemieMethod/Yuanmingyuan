"""Plan view of the actual block grid. Coordinates are exactly north-up, 1 px per block.
The architecture layer hides tree crowns, loose branches and decorative plants, not structures.
Cartographic colours and relief shading are purpose-designed here.
"""
from collections import defaultdict
from pathlib import Path
import cv2,sys,time,os,json,math
import numpy as np
from numba import njit
from concurrent.futures import ThreadPoolExecutor
from stage import W,L,CACHE,ROOT
from compose import load_region,check
from blockstates import *
from anvil import LOW
from view import tint
cv2.setNumThreads(5)
IGNORE=PLANT|LEAVES|mask(lambda n:n.endswith(('_leaves','_log','_wood'))and not n.startswith('stripped_')or n in ('lily_pad','bamboo_sapling','azalea','flowering_azalea','vine','mangrove_roots'))
HIDE=IGNORE.copy()
HIDE[SPAN['wheat']]=False
@njit(nogil=True,cache=True)
def surfaces(a,hide,liquid):
    # 0 surface state, 1 elevation, 2 architecture state, 3 elevation, 4 water depth
    out=np.empty((512,512,5),np.uint16)
    for z in range(512):
        for x in range(512):
            j=a.shape[1]-1
            while j>0 and (a[z,j,x]==AIR or a[z,j,x]==CAVE_AIR or a[z,j,x]==VOID_AIR):j-=1
            out[z,x,0]=a[z,j,x];out[z,x,1]=j+LOW
            while j>0 and (a[z,j,x]==AIR or a[z,j,x]==CAVE_AIR or a[z,j,x]==VOID_AIR or hide[a[z,j,x]]):j-=1
            out[z,x,2]=a[z,j,x];out[z,x,3]=j+LOW
            y=j
            while y>0 and liquid[a[z,y,x]]:y-=1
            out[z,x,4]=j-y
    return out
def gather(grid,dest):
    canvas=np.empty((L,W,5),np.uint16)
    def task(k):
        check()
        x,z=k%11,k//11
        frame=surfaces(load_region(x,z,grid),HIDE,LIQUID)
        canvas[z*512:(z+1)*512,x*512:(x+1)*512]=frame
    task(0)
    with ThreadPoolExecutor(8)as ex:list(ex.map(task,range(1,88)))
    check()
    np.savez_compressed(dest/'surface.npz',detail=canvas)
    return canvas
INK={
 'water':'6da9a8','grass_block':'a3b777','dirt_path':'ddc798','coarse_dirt':'c4a681','dirt':'a5805b','podzol':'866645',
 'gravel':'b3aa98','sand':'eeddb4','sandstone':'e6d1a2','clay':'9caba6','moss_block':'7d9d65','grass':'a1b774','fern':'899f67',
 'oak_leaves':'507853','spruce_leaves':'335e4b','dark_oak_leaves':'3e6349','cherry_leaves':'d9aa9f','azalea_leaves':'678c56',
 'birch_leaves':'829956','flowering_azalea_leaves':'8a995c','wheat':'ceb468','farmland':'a98c55','tuff':'8b8c7a',
 'deepslate_tiles':'364855','polished_deepslate':'3f4f57','blackstone':'484448','deepslate_bricks':'48545c',
 'dark_prismarine':'126559','gold_block':'e2a942','red_terracotta':'a74a2d','smooth_stone':'cecab8','polished_andesite':'b3b3a6',
 'diorite':'d0ccbd','stone':'a5a496','stone_bricks':'a19e94','chiseled_stone_bricks':'8c8f89','polished_diorite':'dfdcd0',
 'red_nether_bricks':'7f3042','smooth_quartz':'fbf0d3','andesite':'9c9c8f','polished_blackstone':'313d48',
 'lily_pad':'5f8656','bamboo':'78934a','sugar_cane':'a2b477','mangrove_planks':'a1452d','cherry_planks':'dc9682'}
def colors():
    table=np.zeros((N,3),'u1')
    for k,j in SPAN.items():
        base=k
        for suffix in ['_stairs','_slab','_wall']:
            if k.endswith(suffix):
                v=k[:-len(suffix)]
                base=v if v in INK else v+'s'
        s=INK[base]if base in INK else tint(k)
        table[j]=tuple(bytes.fromhex(s))
    return table
@njit(nogil=True,cache=True)
def shadows(y):
    # Oblique sun from the upper left. Exponential penumbra on the leeward face.
    L,W=y.shape
    shade=np.empty((L,W),'f4')
    for z in range(L):
        for x in range(W):
            if x==0 or z==0:shade[z,x]=0.;continue
            prev=shade[z-1,x-1]+y[z-1,x-1]-1.20
            shade[z,x]=max(0.,prev-y[z,x])
    return shade
def colorize(canvas,mode,paper=False):
    ids=canvas[:,:,mode*2].copy()
    h=canvas[:,:,mode*2+1].astype('f')
    d=canvas[:,:,4].astype('f')
    material=colors()
    rgb=material[ids]
    water=LIQUID[ids]
    if mode:rgb=np.clip(rgb.astype('f')*.87+np.array([30,30,26],dtype='f'),0,255).astype('u1')
    shadow=shadows(h)
    contact=cv2.GaussianBlur(shadow,(3,3),.67)
    occlusion=(1.-1./(1.+contact*.75))*.35
    shade=1.-occlusion
    # A slope towards the sun is lighter. Use short and broad gradients for stepped terrain.
    for sigma,weight in [(0.87,.172),(4.2,.122)]:
        b=cv2.GaussianBlur(h,(0,0),sigma)
        v=cv2.Sobel(b,cv2.CV_32F,1,0,ksize=3,scale=.115)+cv2.Sobel(b,cv2.CV_32F,0,1,ksize=3,scale=.115)
        shade+=weight*v/(1.+np.abs(v)*.73)
    shade=np.clip(shade,.52,1.25)
    shade[water]=1.-occlusion[water]*.65
    # Determine water tint from measured bed depth, with a fine paper-like shoreline.
    fade=cv2.GaussianBlur(d,(0,0),2)
    fade=np.minimum(fade*.076+np.clip(d*.035,0,.29),1.)
    shallow=(139,190,176) if not mode else (156,198,185)
    deep=(47,125,136) if not mode else (66,147,152)
    for j in range(3):
        channel=rgb[:,:,j]
        channel[water]=(shallow[j]+(deep[j]-shallow[j])*fade[water]).astype('u1')
    # Derived shoreline stroke only in the architectural plan.
    if mode:
        line=cv2.dilate(water.astype('u1'),np.ones((3,3),'u1')).astype(bool)&~water
        shade[line]*=.78
    out=rgb.astype('f')*shade[:,:,None]
    if paper:out=out*.91+np.array([22,20,16],dtype='f')
    return np.clip(out,0,255).astype('u1')
def save(rgb,path,params=()):
    path.write_bytes(cv2.imencode(path.suffix,rgb[:,:,::-1],list(params))[1].tobytes())
def run(dest,grid=CACHE/'grid'):
    check()
    dest=Path(dest);dest.mkdir(exist_ok=True,parents=True)
    st=time.perf_counter()
    src=dest/'surface.npz'
    a=np.load(src)['detail']if src.is_file()else gather(grid,dest)
    print('取样',a.shape,round(time.perf_counter()-st,2),flush=True)
    for k,name in enumerate(('林木','形胜')):
        check()
        rgb=colorize(a,k,True)
        save(rgb,dest/(name+'.webp'),[cv2.IMWRITE_WEBP_QUALITY,93])
        save(cv2.resize(rgb,(1408,1024),interpolation=cv2.INTER_AREA),dest/(name+'.jpg'),[cv2.IMWRITE_JPEG_QUALITY,95])
        print(name,round(time.perf_counter()-st,2),flush=True)
if __name__=='__main__':run(Path(sys.argv[1]))
